"""Frozen Review 7 reruns; atomic per-document numeric checkpoints, no PDFs exported."""
from r7_common import *
from score import score,refusal_context
from embedded import locate,insert_original,base14
from review5_extract import original_row
from rw_04_insert_synthetic import exact_hits
from concurrent.futures import ProcessPoolExecutor
import multiprocessing,argparse

def verify_rows(before,after,rs,details,variant,mode,track):
    names,_=prior_table();records=[]
    for item in details:
        if item['action'] not in ['fixed_inplace','relaid_out']:continue
        clear_drawings();hits=anchor_boxes(after[int(item['page'])],item['page_rect'])
        if len(hits)!=1 or abs(fitz.Rect(hits[0]['rect']).width-item['new_width_pt'])>.02:raise RuntimeError('saved single-bar postcondition failed')
    for r in rs:
        d=match_detail(details,r);group='unmatched' if d is None else 'fixed' if d['action'] in ['fixed_inplace','relaid_out'] else 'refused';p=after[int(r['page'])];rect=rect_of(r);clear_drawings();hits=anchor_boxes(p,rect);wordcheck=True
        if group=='fixed' and d['action']=='relaid_out':
            def tail(page,x):return [w.text for w in contexts(page_words(page),float(r['baseline']),median_line_height(page)) if w.x0>=x-.4]
            wordcheck=tail(before[int(r['page'])],rect.x1)==tail(p,rect.x0+d['new_width_pt'])
        records.append(dict(**identity(r),track=track,mode=mode,variant=variant,legacy_room_origin=mode=='legacy',group=group,one_bar=int(len(hits)==1),width_matches=int(bool(d and d['new_width_pt'] is not None and len(hits)==1 and abs(fitz.Rect(hits[0]['rect']).width-d['new_width_pt'])<=.02)),no_residual_glyphs=int(not any((q&rect).get_area()>.2 for q in exact_hits(p,names[int(r['name_index'])]))),unchanged_words=int(wordcheck),reason='' if d is None else d.get('reason',''),cap_pt=None if d is None else d['cap_pt'],old_width=rect.width,new_width=None if d is None else d['new_width_pt'],height=rect.height))
    outside=compare_outside(before,after,details)
    return records,dict(track=track,mode=mode,variant=variant,cohort=rs[0]['_cohort'],doc_hash=rs[0]['doc_hash'],legacy_room_origin=mode=='legacy',outside_passed=outside['passed'],**outside['changed_object_counts'],n_slots=len(rs))

def process_main(task):
    co,d,rs=task;cache=HERE/'cache'/(hid('checkpoint',f'main/{co}/{d}')+'.json')
    if cache.exists():return json.loads(cache.read_text())
    assert_sealed();src=folder(rs[0])/'pymupdf.pdf';records=[];checks=[];outside=[];saved=[]
    with fitz.open(src) as original:
        geometry_map={}
        for pi in sorted({int(r['page']) for r in rs}):geometry_map[pi]=geometry(original[pi])[0]
        for mode in ['legacy','fixed']:
            for variant in POLICIES:
                with fitz.open(src) as doc:
                    details=repair(doc,rs,variant,mode=='legacy');payload=serialize(doc,mode=='legacy')
                # True saved-file round trip in a temporary private processing directory.
                with tempfile.TemporaryDirectory(prefix='review7-verify-') as td:
                    p=Path(td)/'repaired.pdf';p.write_bytes(payload)
                    with fitz.open(p) as after:
                        vc,oc=verify_rows(original,after,rs,details,variant,mode,'main');checks.extend(vc);outside.append(oc)
                        for r in rs:
                            detail=match_detail(details,r);ref=refusal_context(original[int(r['page'])],r,geometry_map[int(r['page'])]);made,x=score(after[int(r['page'])],r,variant,detail,mode,refusal_geometry=ref);records.extend(made)
                saved.append(dict(mode=mode,variant=variant,legacy_room_origin=mode=='legacy',sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload)))
        for r in rs:
            made,x=score(original[int(r['page'])],r,'pymupdf',None,'fixed');records.extend(made)
    result=dict(scores=records,checks=checks,outside=outside,saved_files=saved);save(cache,result);return result

def process_embedded(task):
    d,rs=task;cache=HERE/'cache'/(hid('checkpoint',f'embedded/{d}')+'.json')
    if cache.exists():return json.loads(cache.read_text())
    assert_sealed();statuses=[];records=[];checks=[];outside=[];candidates=load(ROOT/'data_raw/thread1_work/candidates.csv')
    with source_doc('thread1',d) as source:
        source_bytes=source.tobytes(garbage=1,deflate=True)
        for r in rs:
            candidate=original_row(r,candidates);candidate=dict(candidate,name_index=r['name_index']);font,reason,target=locate(source[int(r['page'])],candidate);st=dict(**identity(r),family=r['font_family'],status=reason,feasible=int(font is not None),legacy_room_origin=False)
            if font is None:statuses.append(st);continue
            st.update(kerning_data=font.has_kerning,native_harfbuzz=font.native,font_program_hash=hid('font_program',font.digest))
            try:
                with fitz.open(stream=source_bytes,filetype='pdf') as inserted:
                    adjusted,status=insert_original(inserted,r,candidate,font,target);st['status']=status
                    if adjusted is None:statuses.append(st);continue
                    payload=serialize(inserted,False);st['rendered_advance']=adjusted['_rendered_advance'];spans=numeric_model(r)[0];sets={'liberation':spans,'base14':base14(r),'embedded_kern':font.candidate_widths(float(r['font_size']))}
                with fitz.open(stream=payload,filetype='pdf') as exact:
                    for variant in ['pymupdf']+POLICIES[:4]:
                        with fitz.open(stream=payload,filetype='pdf') as doc:
                            details=[] if variant=='pymupdf' else repair(doc,[adjusted],variant,False);data=serialize(doc,False)
                        with tempfile.TemporaryDirectory(prefix='review7-embedded-') as td:
                            p=Path(td)/'repaired.pdf';p.write_bytes(data)
                            with fitz.open(p) as after:
                                if variant!='pymupdf':
                                    vc,oc=verify_rows(exact,after,[adjusted],details,variant,'fixed','embedded');checks.extend(vc);outside.append(oc)
                                made,x=score(after[int(r['page'])],adjusted,variant,match_detail(details,adjusted),'fixed','embedded',sets);records.extend(made)
                statuses.append(st)
            finally:font.close()
    result=dict(scores=records,checks=checks,outside=outside,statuses=statuses);save(cache,result);return result

def main():
    p=argparse.ArgumentParser();p.add_argument('part',choices=['main','embedded']);args=p.parse_args();assert_sealed();groups=collections.defaultdict(list)
    for co in (['primary','unfit_t1'] if args.part=='main' else ['primary']):
        for r in gt('thread1',co):groups[(co,r['_doc'])].append(r)
    tasks=[(co,d,rs) if args.part=='main' else (d,rs) for (co,d),rs in sorted(groups.items())];out=collections.defaultdict(list);workers=3 if args.part=='main' else 1
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        for i,value in enumerate(pool.map(process_main if args.part=='main' else process_embedded,tasks)):
            for k,v in value.items():out[k].extend(v)
            print(args.part,'completed document/cohort',i+1,'/',len(tasks),flush=True)
    for k,v in out.items():write(HERE/f'{args.part}_{k}.csv',v)
    save(HERE/f'{args.part}_execution.json',dict(completed_utc=utc(),document_cohort_groups=len(tasks),legacy_room_origin='both' if args.part=='main' else False,workers=workers,checkpoint_files=len(tasks),spend_aud=0))
if __name__=='__main__':main()
