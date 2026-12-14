"""Repair-only stage localization and native PDF drawing-operator comparison.

Repaired documents and operator caches stay in the ignored data_raw subtree.
No attack is run by this script. Public outputs contain hashes and counts only.
"""
import argparse
import collections
import hashlib
import json
import math
import multiprocessing
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import fitz
from pypdf.generic import ContentStream, DecodedStreamObject
from r8_common import HERE, REPO, require_private, load, write, save, tool

POLICIES=[('class_0.5em','class',.5),('class_1em','class',1.),('class_2em','class',2.),('field','field',None)]


def key(draw):
    return (str(draw['items']),str(draw.get('color')),str(draw.get('fill')),
            round(float(draw.get('width') or 0),3),draw.get('type'))


def snapshot(page):
    draws=page.get_drawings()
    return collections.Counter(key(d) for d in draws), {key(d):d for d in draws}


def outside(draw,bars):
    return not any((fitz.Rect(draw['rect'])&b).get_area()>.001 for b in bars)


def coordinate_values(draw):
    values=[]
    for item in draw['items']:
        for arg in item[1:]:
            if isinstance(arg,(fitz.Point,fitz.Rect,fitz.Quad)):
                for v in arg:
                    if isinstance(v,fitz.Point):values.extend(v)
                    else:values.append(float(v))
    return values


def canonical(draw):
    return (tuple(item[0] for item in draw['items']),
            tuple(round(v,3) for v in coordinate_values(draw)),
            str(draw.get('color')),str(draw.get('fill')),
            round(float(draw.get('width') or 0),3),draw.get('type'))


def simple_operator_rectangles(page):
    """Parse complete simple generated streams; no regex matches inside text.

    The whitelist is the same q/re/h/RG/rg/B/Q grammar as the production remover.
    Full stream coverage is required. Coordinates are converted to page space.
    """
    n=rb'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
    nums=lambda k:rb'\s+'.join([n]*k)
    pattern=re.compile(rb'q\s+('+nums(4)+rb')\s+re\s+h\s+('+nums(3)+rb')\s+RG\s+('+nums(3)+rb')\s+rg\s+B\s+Q\s*')
    found=[]
    for xref in page.get_contents():
        data=page.parent.xref_stream(xref).strip()
        matches=list(pattern.finditer(data))
        if not matches or b''.join(m.group() for m in matches)!=data:
            continue
        for match in matches:
            x,y,w,h=map(float,match[1].split());rect=fitz.Rect(x,y,x+w,y+h)*page.transformation_matrix
            found.append((tuple(rect),tuple(map(float,match[2].split())),tuple(map(float,match[3].split()))))
    return found


def parsed_paint_operations(page):
    """Fallback lexer for non-whitelisted streams (including inline images).

    Only numeric path/paint operations and graphics-state transforms are retained;
    text strings are discarded immediately and are never returned or exported.
    """
    stream=DecodedStreamObject();stream.set_data(page.read_contents())
    keep={b'm',b'l',b'c',b'v',b'y',b'h',b're',b'S',b's',b'f',b'F',b'f*',b'B',b'B*',b'b',b'b*',b'n',b'q',b'Q',b'cm',b'w',b'RG',b'rg',b'G',b'g',b'K',b'k',b'Do'}
    records=[]
    for args,operator in ContentStream(stream,None).operations:
        if operator not in keep:continue
        values=[]
        for v in args:
            try:values.append(round(float(v),6))
            except (TypeError,ValueError):values.append(str(v) if operator==b'Do' else '?')
        records.append((operator.decode('ascii'),tuple(values)))
    return records


def classify(before,after,base,final,bars):
    left=collections.Counter({k:v for k,v in base[0].items() if outside(base[1][k],bars)})
    right=collections.Counter({k:v for k,v in final[0].items() if outside(final[1][k],bars)})
    removed=list((left-right).elements());added=list((right-left).elements())
    total=len(removed)+len(added)
    result=collections.Counter(content_stream_rewriting_same_geometry=0,moved_or_resized=0,
                               removed_drawing=0,added_drawing=0,something_else=0,
                               added_opaque_white_rectangles=0,operator_verified_added_objects=0,
                               nonwhite_added_drawings=0,max_geometry_drift_millipoints=0)
    # Pair the exact native-geometry/style signature after 0.001 pt normalization.
    # This is reported as numerical normalization, not assumed pixel identity.
    available=collections.defaultdict(list)
    for k in added:available[canonical(final[1][k])].append(k)
    remaining=[];paired=[]
    for k in removed:
        choices=available[canonical(base[1][k])]
        if choices:
            j=choices.pop();paired.append((k,j));result['content_stream_rewriting_same_geometry']+=2
            a=coordinate_values(base[1][k]);b=coordinate_values(final[1][j])
            result['max_geometry_drift_millipoints']=max(result['max_geometry_drift_millipoints'],1000*max([abs(x-y) for x,y in zip(a,b)] or [0]))
        else:remaining.append(k)
    additions=[k for bucket in available.values() for k in bucket]
    operators=simple_operator_rectangles(after)
    unverified=[]
    for k in additions:
        draw=final[1][k];white=(draw.get('fill')==(1.,1.,1.) and draw.get('color')==(1.,1.,1.)
                                     and len(draw['items'])==1 and draw['items'][0][0]=='re')
        if white:
            rect=fitz.Rect(draw['items'][0][1])
            match=next((i for i,(box,stroke,fill) in enumerate(operators)
                        if stroke==(1.,1.,1.) and fill==(1.,1.,1.) and max(abs(x-y) for x,y in zip(box,rect))<.002),None)
            if match is not None:
                operators.pop(match);result['operator_verified_added_objects']+=1
            else:unverified.append(k)
            result['added_opaque_white_rectangles']+=1
        else:result['nonwhite_added_drawings']+=1;unverified.append(k)
    if remaining or unverified or paired:
        # Compare full native painting operators as independent stream evidence.
        # Numerical geometry pairs and non-generated differences remain labelled
        # conservatively until path identity can be established.
        a=parsed_paint_operations(before);b=parsed_paint_operations(after)
        result['fallback_paint_ops_removed']=sum((collections.Counter(a)-collections.Counter(b)).values())
        result['fallback_paint_ops_added']=sum((collections.Counter(b)-collections.Counter(a)).values())
        result['fallback_operator_comparison_pages']=1
        # For a new white rectangle in a consolidated stream, verify a matching
        # re operator and subsequent white paint in parsed graphics state.
        stroke=None;fill=None;path=[]
        generic_rects=[]
        for op,args in b:
            if op=='RG':stroke=args
            elif op=='rg':fill=args
            elif op=='re':path=[args]
            elif op in ['m','l','c','v','y']:path=[]
            elif op in ['B','B*','b','b*','f','f*','F','S','s','n']:
                if len(path)==1 and fill==(1.,1.,1.):generic_rects.append(path[0])
                path=[]
        for k in unverified:
            draw=final[1][k]
            if draw.get('fill')!=(1.,1.,1.) or len(draw['items'])!=1 or draw['items'][0][0]!='re':continue
            rect=fitz.Rect(draw['items'][0][1])
            for x,y,w,h in generic_rects:
                box=fitz.Rect(x,y,x+w,y+h)*after.transformation_matrix
                if max(abs(a-b) for a,b in zip(box,rect))<.002:
                    result['operator_verified_added_objects']+=1;break
    result['removed_drawing']=len(remaining)
    result['added_drawing']=len(additions)
    result['changed_objects']=total
    assert sum(result[k] for k in ['content_stream_rewriting_same_geometry','moved_or_resized','removed_drawing','added_drawing','something_else'])==total
    return result,removed,added


def process(task):
    c=require_private()
    import fast_rules
    fast_rules.install_rules_only()
    from rwaudit import observe
    observe.anchor_boxes=fast_rules.anchor;c.anchor_boxes=fast_rules.anchor
    doc_id,rows,expected=task
    doc_hash=rows[0]['doc_hash'];cache=HERE/'data_raw/drawing_checkpoints'/(doc_hash+'.json')
    if cache.is_file():return json.loads(cache.read_text())
    src=c.folder(rows[0])/'pymupdf.pdf';page_ids=sorted({int(r['page']) for r in rows})
    result=[]
    with fitz.open(src) as before:
        base={pi:snapshot(before[pi]) for pi in page_ids}
        for variant,policy,step in POLICIES:
            events=[]
            originals={n:getattr(tool,n) for n in ['_remove_generated_rect_streams','remove_slot_boxes','_apply']}
            def wrapper(name):
                original=originals[name]
                def call(page,*args,**kwargs):
                    first=snapshot(page)[0]
                    out=original(page,*args,**kwargs)
                    last=snapshot(page)[0]
                    events.append((page.number,name,first-last,last-first))
                    return out
                return call
            for name in originals:setattr(tool,name,wrapper(name))
            details=[];counts=collections.Counter()
            dest=HERE/'data_raw/repaired'/doc_hash/(variant+'.pdf');dest.parent.mkdir(parents=True,exist_ok=True)
            try:
                with fitz.open(src) as doc:
                    for pi in page_ids:
                        start=len(details)
                        values=tool.fix_page(doc[pi],policy,c_em=step,field_pt=10000 if policy=='field' else None,
                                             include_image=False,details=details,legacy_room_origin=False)
                        counts.update(values)
                        for d in details[start:]:d['page']=pi
                    pre_save={pi:snapshot(doc[pi]) for pi in page_ids}
                    meta=dict(doc.metadata);meta['keywords']='rwaudit_legacy_room_origin=false; review8 diagnostic only';doc.set_metadata(meta)
                    doc.save(dest,deflate=True,garbage=1,clean=False)
            finally:
                for name,original in originals.items():setattr(tool,name,original)
            metrics=collections.Counter();attribution=collections.Counter();saved_under=0;source_glyph_overlap=0
            from rwaudit.detect import clear_drawings
            with fitz.open(dest) as after:
                for pi in page_ids:
                    plans=[d for d in details if d['page']==pi and d['action'] in ['fixed_inplace','relaid_out']]
                    bars=[]
                    for d in plans:
                        x0,y0,x1,y1=d['page_rect'];bars.extend([fitz.Rect(x0,y0,x1,y1),fitz.Rect(x0,y0,x0+d['new_width_pt'],y1)])
                    final=snapshot(after[pi]);classified,removed,added=classify(before[pi],after[pi],base[pi],final,bars)
                    for name,value in classified.items():
                        if name=='max_geometry_drift_millipoints':metrics[name]=max(metrics[name],value)
                        else:metrics[name]+=value
                    for sign,keys in [('removed',removed),('added',added)]:
                        for k in keys:
                            stage=next((name for ep,name,minus,plus in events if ep==pi and (minus if sign=='removed' else plus)[k]),None)
                            if stage is None:
                                if (pre_save[pi][0][k]-final[0][k] if sign=='removed' else final[0][k]-pre_save[pi][0][k])>0:stage='doc.save_garbage1'
                                else:stage='word_redraw_or_other'
                            attribution[stage+'_'+sign]+=1
                    clear_drawings();h=c.median_line_height(after[pi]);saved_under+=tool._text_under(after[pi],h)
                    if saved_under:
                        source_chars=set()
                        for block in before[pi].get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES).get('blocks',[]):
                            for line in block.get('lines',[]):
                                for span in line.get('spans',[]):
                                    for ch in span.get('chars',[]):source_chars.add((ch['c'],tuple(round(v,3) for v in ch['bbox'])))
                        clear_drawings();boxes=[fitz.Rect(s['rect']) for s in c.prev.detect_page(after[pi],h,include_image=False)]
                        for block in after[pi].get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES).get('blocks',[]):
                            for line in block.get('lines',[]):
                                for span in line.get('spans',[]):
                                    for ch in span.get('chars',[]):
                                        q=fitz.Rect(ch['bbox'])
                                        if ch['c'].strip() and q.get_area()>0 and (ch['c'],tuple(round(v,3) for v in ch['bbox'])) in source_chars and any((q&b).get_area()/q.get_area()>.2 for b in boxes):source_glyph_overlap+=1
                # Untouched pages must retain their decoded content operators.
                unchanged_pages=0
                for pi in set(range(len(before)))-set(page_ids):
                    if before[pi].read_contents()!=after[pi].read_contents():raise RuntimeError('Untouched-page content stream changed; expand drawing comparison scope')
                    unchanged_pages+=1
            found=int(metrics['changed_objects']);reference=expected[variant]
            if found!=reference:raise RuntimeError(f'Native diagnostic reproduction differs: {found} vs {reference}')
            row=dict(doc_hash=doc_hash,variant=variant,**dict(metrics),**dict(attribution),
                     expected_changed_objects=reference,reproduced=True,pages_checked=len(page_ids),
                     untouched_pages_operator_identical=unchanged_pages,
                     text_under_box=counts['text_under_box'],saved_text_under_box=saved_under,
                     source_position_overlap_glyphs=source_glyph_overlap,
                     relayout_mismatch=counts['relayout_mismatch'],
                     fail_closed_would_block=bool(counts['text_under_box'] or saved_under or counts['relayout_mismatch']),
                     repaired_pdf_kept_private=True)
            result.append(row)
    save(cache,result)
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int);parser.add_argument('--workers',type=int,default=2);a=parser.parse_args()
    c=require_private();groups=collections.defaultdict(list)
    for r in c.gt():groups[r['_doc']].append(r)
    released=load(REPO/'results/review7/main_outside.csv')
    expected={(r['doc_hash'],r['variant']):int(r['drawings']) for r in released
              if r['mode']=='fixed' and r['cohort']=='primary'}
    tasks=[(d,rs,{v:expected[(rs[0]['doc_hash'],v)] for v,p,s in POLICIES}) for d,rs in sorted(groups.items())]
    if a.limit:tasks=tasks[:a.limit]
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        future={pool.submit(process,t):t[1][0]['doc_hash'] for t in tasks}
        for done,f in enumerate(as_completed(future),1):
            rows.extend(f.result());print('Drawing repair document',done,'/',len(tasks),flush=True)
    fields=sorted({k for r in rows for k in r})
    rows=[{k:r.get(k,0) for k in fields} for r in rows]
    write(HERE/('drawing_pilot_documents.csv' if a.limit else 'drawing_per_document.csv'),rows,fields)
    if a.limit:return
    summary=[]
    for variant,p,s in POLICIES:
        rs=[r for r in rows if r['variant']==variant];z=dict(variant=variant,n_files=len(rs),affected_files=sum(r['changed_objects']>0 for r in rs))
        for k in fields:
            if k not in ['doc_hash','variant','max_geometry_drift_millipoints'] and all(isinstance(r[k],(float,int)) for r in rs):z[k]=sum(r[k] for r in rs)
        z['max_geometry_drift_millipoints']=max(r['max_geometry_drift_millipoints'] for r in rs)
        z['files_with_glyph_overlap']=sum(r['text_under_box']>0 or r['saved_text_under_box']>0 for r in rs)
        z['files_with_source_position_overlap']=sum(r['source_position_overlap_glyphs']>0 for r in rs)
        summary.append(z)
    write(HERE/'drawing_classification.csv',summary)
    save(HERE/'drawing_status.json',dict(passed=True,primary_documents=len(tasks),policies=len(POLICIES),
                                       source_cohort='same inserted primary documents as Review 7; only original evaluated pages repaired',
                                       no_new_gate_enabled=True,no_new_attacks=True,
                                       private_pdf_location='data_raw/repaired/<doc_hash>/<policy>.pdf',
                                       operators='Complete generated q/re/h/RG/rg/B/Q streams, with pypdf ContentStream fallback; drawing differences checked independently against native output and released totals',
                                       geometry_pair_tolerance_pt=.001))


if __name__=='__main__':main()
