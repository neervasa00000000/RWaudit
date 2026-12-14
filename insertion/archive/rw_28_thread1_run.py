"""Held-out data selection, insertion, local tools and reviewed fixes.

Run select/insert/tools/fix only after the sealed-protocol guard succeeds.
No threshold selection, calibration, or use of thread-1 outcomes to refill slots.
"""
import argparse
import collections
import io
import json
import multiprocessing
import random
import subprocess
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import fitz
import requests

from rw_thread1_common import *
import rw_03_slots as sampler
import rw_04_insert_synthetic as insertion
import rw_05_redact_tools as redaction
import rw_08_fix as fixrun
from rwaudit.detect import clear_drawings
from rwaudit.fix import fix_pdf
from rwaudit.leak import prior_table


def select():
    lock=guard();sampler.require_gate()
    assert not (WORK/'selection.json').exists(),'selection already exists: do not resample'
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=source_manifest()
    jsave(WORK/'source_manifest_before_zip_open.json',manifest)
    event('first_zip_open',prereg_sha256=lock['prereg_sha256'],source_manifest_sha256=digest(WORK/'source_manifest_before_zip_open.json'))
    rows=[];docs=[];errors=collections.Counter();budget=0;opened=0;stopped=False
    rng=random.Random(SEED)
    with zipfile.ZipFile(ARCHIVE) as archive:
        members=sorted(n for n in archive.namelist() if n.lower().endswith('.pdf'))
        order=list(enumerate(members));rng.shuffle(order)
        stop_reason='archive_pdf_exhausted'
        for doc_id,member in order:
            if opened>=400:stop_reason='source_document_ceiling';break
            if budget>=1200:stop_reason='slot_instance_ceiling';break
            opened+=1;docs.append({'doc_index':doc_id,'member':member})
            try:doc=fitz.open(stream=archive.read(member),filetype='pdf')
            except Exception:errors['pdf_open_failure']+=1;continue
            if doc.needs_pass or doc.is_encrypted:errors['encrypted']+=1;doc.close();continue
            pool=[]
            for page_id,page in enumerate(doc):
                if page.rotation not in (0,360):errors['rotated_page']+=1;continue
                try:
                    clear_drawings();found=sampler.page_candidates(page,page_id)
                    pool.extend(found)
                except Exception:errors['page_candidate_failure']+=1
            doc.close();rng.shuffle(pool);used=set();kept=0
            for row in pool:
                line=(row['page'],row['line_key'])
                if line in used:continue
                cost=2 if row['slot_type']=='T1' else 1
                if budget+cost>1200:stop_reason='next_context_exceeds_slot_ceiling';stopped=True;break
                made=dict(row,doc_index=doc_id,slot_id=len(rows),pair_id=len(rows))
                rows.append(made);used.add(line);kept+=1;budget+=cost
                if kept==3:break
            if opened%20==0:print(f'selected source PDFs {opened}; primary slots {len(rows)}; total reserved instances {budget}',flush=True)
            if stopped:break
    counts=collections.Counter(r['slot_type'] for r in rows)
    metadata=dict(split='thread1',source_documents_attempted=opened,primary_slots=len(rows),
        unrestricted_control_slots=counts['T1'],combined_slot_instances=budget,max_documents=400,max_instances=1200,
        stop_reason=stop_reason,archive_pdf_members=len(members),archive_sha256=rwlib.sha256_file(ARCHIVE),
        primary_type_counts=dict(counts),natural_weights={k:counts[k]/len(rows) for k in ('T1','T2','T3')},
        exclusions=dict(errors),budget_aud=0,execution='local_mac',prereg_sha256=lock['prereg_sha256'])
    assert opened<=400 and budget<=1200
    write(WORK/'candidates.csv',rows);write(WORK/'docs.csv',docs)
    jsave(WORK/'selection.json',metadata);jsave(OUT/'selection.json',metadata)
    jsave(OUT/'provenance.json',dict(protocol_lock=lock,source_sha256=manifest))
    print(json.dumps(metadata,indent=2),flush=True)


def init():
    global NAMES,PRIOR
    guard();NAMES,PRIOR=prior_table()
    # This is the same integer-advance formula, with a per-font in-memory cache.
    insertion.name_widths=widths


def insert_doc(task):
    doc_id,member,rows=task;result=[];assigned=[]
    cache=WORK/'insertion_cache'/f'{doc_id}.json'
    if cache.exists():
        prior=json.loads(cache.read_text());return prior['result'],prior['assigned']
    with zipfile.ZipFile(ARCHIVE) as archive:payload=archive.read(member)
    for cohort in COHORTS:
        selected=[r for r in rows if cohort=='primary' or r['slot_type']=='T1']
        if not selected:continue
        source=fitz.open(stream=payload,filetype='pdf');doc=fitz.open();doc.insert_pdf(source);source.close()
        statuses=[];kept=[]
        for row in selected:
            assigned_index=None
            if row['slot_type']=='T1':
                from rwaudit.fonts import model_path
                fp=model_path(row['font_family'],row['font_style'])
                ws,_=widths(fp,float(row['font_size']))
                rng=np.random.default_rng(SEED+(1000000000 if cohort=='unfit_t1' else 0)+doc_id*10007+int(float(row['x0'])*10))
                allowed=np.ones(len(NAMES),dtype=bool) if cohort=='unfit_t1' else ws<=float(row['room_pt'])+.05
                assigned_index=insertion.draw_name(rng,ws,PRIOR,allowed)
            try:
                status,info=insertion.place(doc[int(row['page'])],row,NAMES,PRIOR,
                    fit_rule=cohort=='primary',seed_offset=0 if cohort=='primary' else 1000000000,safe_remove=True)
            except Exception as exc:status='insertion_'+type(exc).__name__;info=None
            statuses.append(dict(cohort=cohort,slot_id=row['slot_id'],pair_id=row['pair_id'],doc_index=doc_id,
                                 slot_type=row['slot_type'],status=status,assignment_index=assigned_index if info is None else info['name_index'],
                                 overflow_nominal='' if info is None else info['overflow_nominal']))
            if cohort=='unfit_t1' and info is not None:assert int(info['name_index'])==assigned_index
            if info is not None:kept.append({**row,**info,'cohort':cohort})
        folder=WORK/cohort/'docs'/str(doc_id);folder.mkdir(parents=True,exist_ok=True)
        if kept:doc.save(folder/'inserted.pdf',garbage=1,deflate=True)
        doc.close();result.extend((cohort,r) for r in kept);assigned.extend(statuses)
    jsave(cache,{'result':result,'assigned':assigned})
    return result,assigned


def insert():
    guard();assert (WORK/'selection.json').exists()
    assert not (WORK/'primary/groundtruth.csv').exists(),'insertion already completed: do not redraw names'
    rows=load(WORK/'candidates.csv');members={int(r['doc_index']):r['member'] for r in load(WORK/'docs.csv')}
    by_doc=collections.defaultdict(list)
    for r in rows:by_doc[int(r['doc_index'])].append(r)
    kept={k:[] for k in COHORTS};statuses=[]
    tasks=[(i,members[i],by_doc[i]) for i in sorted(by_doc)]
    with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('spawn'),initializer=init) as pool:
        for i,(made,checks) in enumerate(pool.map(insert_doc,tasks)):
            for cohort,row in made:kept[cohort].append(row)
            statuses.extend(checks)
            if i%10==0:print(f'inserted source documents {i+1}/{len(tasks)}',flush=True)
    for cohort in COHORTS:
        for i,row in enumerate(kept[cohort]):row['slot_i']=i
        write(WORK/cohort/'groundtruth.csv',kept[cohort])
    write(WORK/'insertion_status.csv',statuses)
    jsave(OUT/'insertion_counts.json',dict(assigned_by_cohort={k:sum(r['cohort']==k for r in statuses) for k in COHORTS},
        inserted_by_cohort={k:len(v) for k,v in kept.items()},status_counts={k:dict(collections.Counter(r['status'] for r in statuses if r['cohort']==k)) for k in COHORTS},
        overflow_nominal={k:sum(str(r['overflow_nominal'])=='1' for r in statuses if r['cohort']==k) for k in COHORTS}))


def pdfredactor(src,dest,used):
    import importlib.util,re
    path=rwlib.DATA/'tools/pdf-redactor/pdf_redactor.py'
    spec=importlib.util.spec_from_file_location('pdf_redactor_local',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    with fitz.open(src) as doc:plain=doc.tobytes(deflate=False,garbage=1)
    options=module.RedactorOptions();options.content_filters=[(re.compile(re.escape(name)),lambda _m:'XXXXX') for name in used]
    options.input_stream=io.BytesIO(plain);options.output_stream=io.BytesIO();module.redactor(options)
    dest.write_bytes(options.output_stream.getvalue())


def tool_doc(task):
    cohort,doc_id,rows=task;folder=WORK/cohort/'docs'/str(doc_id);src=folder/'inserted.pdf';used=[NAMES[int(r['name_index'])] for r in rows];records=[]
    for tool in TOOLS:
        cached=folder/f'tool_{tool}_status.json'
        if cached.exists():records.append(json.loads(cached.read_text()));continue
        dest=folder/(tool+'.pdf');status='failure';attempts=0;error=''
        for attempt in range(2):
            attempts+=1
            try:
                if tool=='pymupdf':redaction.redact_pymupdf(src,dest,rows,NAMES)
                elif tool=='pdfredactor':pdfredactor(src,dest,used)
                else:
                    with src.open('rb') as f:
                        response=requests.post('http://127.0.0.1:8088/api/v1/security/auto-redact',files={'fileInput':('input.pdf',f,'application/pdf')},
                            data={'listOfText':'\n'.join(used),'useRegex':'false','wholeWordSearch':'true','redactColor':'#000000',
                                  'customPadding':'3' if tool.endswith('3') else '0','convertPDFToImage':'false'},timeout=180)
                    if response.status_code!=200 or not response.content.startswith(b'%PDF'):
                        error='http_'+str(response.status_code)
                        if response.status_code>=500 and attempt==0:continue
                        break
                    dest.write_bytes(response.content)
                with fitz.open(dest) as d:assert len(d)>0
                status='ok';break
            except requests.RequestException as exc:
                error=type(exc).__name__
                if attempt==0:continue
            except Exception as exc:error=type(exc).__name__;break
        record=dict(cohort=cohort,doc_index=doc_id,tool=tool,status=status,attempts=attempts,error=error,n_slots=len(rows))
        jsave(cached,record);records.append(record)
    jsave(folder/'tool_status.json',records)
    return records


def tasks_for_groundtruth():
    tasks=[]
    for cohort in COHORTS:
        grouped=collections.defaultdict(list)
        for row in groundtruth(cohort):grouped[int(row['doc_index'])].append(row)
        tasks.extend((cohort,i,grouped[i]) for i in sorted(grouped))
    return tasks


def tools():
    guard()
    response=requests.get('http://127.0.0.1:8088/api/v1/info/status',timeout=10);response.raise_for_status()
    tasks=tasks_for_groundtruth();records=[]
    # Two workers limit concurrent JVM load; each document remains local.
    with ProcessPoolExecutor(max_workers=2,mp_context=multiprocessing.get_context('spawn'),initializer=init) as pool:
        for i,made in enumerate(pool.map(tool_doc,tasks)):
            records.extend(made)
            if i%10==0:print(f'local tool document/cohort groups {i+1}/{len(tasks)}',flush=True)
    write(WORK/'tool_status.csv',records)
    jsave(OUT/'tool_failures.json',{k:dict(collections.Counter(r['status'] for r in records if r['tool']==k)) for k in TOOLS})


def fix_doc(task):
    cohort,doc_id,rows=task;folder=WORK/cohort/'docs'/str(doc_id);src=folder/'pymupdf.pdf';records=[]
    cached=folder/'fix_status.json'
    if cached.exists():return json.loads(cached.read_text())
    status={r['tool']:r['status'] for r in json.loads((folder/'tool_status.json').read_text())}
    for label,policy,c_em,field in POLICIES:
        details=[];record=dict(cohort=cohort,doc_index=doc_id,policy=label,status='tool_failure',n_slots=len(rows))
        if status['pymupdf']=='ok':
            try:
                totals=fix_pdf(src,folder/f'fix_{label}.pdf',policy,c_em=c_em,field_pt=field,pages=sorted({int(r['page']) for r in rows}),include_image=False,details=details)
                record.update(status='ok',totals=totals)
            except Exception as exc:record.update(status='fix_failure',error=type(exc).__name__)
        jsave(folder/f'fix_{label}_details.json',details);records.append(record)
    control=dict(cohort=cohort,doc_index=doc_id,policy='class_0.5em_norel',status='tool_failure',n_slots=len(rows))
    if status['pymupdf']=='ok':
        try:fixrun.norelayout(src,folder/'fix_class_0.5em_norel.pdf',rows);control['status']='ok'
        except Exception as exc:control.update(status='fix_failure',error=type(exc).__name__)
    records.append(control);jsave(folder/'fix_status.json',records);return records


def fix():
    guard();tasks=tasks_for_groundtruth();records=[]
    with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('spawn'),initializer=init) as pool:
        for i,made in enumerate(pool.map(fix_doc,tasks)):
            records.extend(made)
            if i%10==0:print(f'fixed document/cohort groups {i+1}/{len(tasks)}',flush=True)
    jsave(WORK/'fix_status.json',records)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['select','insert','tools','fix']);args=parser.parse_args()
    globals()[args.stage]()
