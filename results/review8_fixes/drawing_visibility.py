"""RAM-only visibility diagnostic for operator-verified added white rectangles.

Render non-text SVG nodes from the original/repaired pages at 144 dpi. No page
image, SVG, source text or original font is written. This is not a new gate.
"""
import argparse
import collections
import json
import inspect
import multiprocessing
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor, as_completed
import fitz
import numpy as np
from r8_common import HERE, REPO, require_private, load, write, save
from drawing_analysis import snapshot,key,outside

ET.register_namespace('','http://www.w3.org/2000/svg')
ET.register_namespace('xlink','http://www.w3.org/1999/xlink')


def nontext_svg(page):
    tree=ET.fromstring(page.get_svg_image(text_as_path=False))
    count=0
    for parent in tree.iter():
        for child in list(parent):
            if child.tag.rsplit('}',1)[-1]=='text':parent.remove(child);count+=1
    return ET.tostring(tree,encoding='utf-8'),count


def pixels(raw,clip):
    with fitz.open(stream=raw,filetype='svg') as doc:
        pix=doc[0].get_pixmap(matrix=fitz.Matrix(2,2),clip=clip,colorspace=fitz.csRGB,alpha=False)
        return np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3).copy(),pix.x,pix.y


def self_test():
    with fitz.open() as a:
        p=a.new_page(width=100,height=100);p.insert_text((10,40),'record',fontsize=12)
        raw,n=nontext_svg(p);image,_,_=pixels(raw,p.rect)
        assert n>0 and image.min()==255
        p.draw_rect((10,10,80,80),color=None,fill=(0,0,1));raw,_=nontext_svg(p);before,_,_=pixels(raw,p.rect)
        p.draw_rect((20,20,40,40),color=None,fill=(1,1,1));raw,_=nontext_svg(p);after,_,_=pixels(raw,p.rect)
        assert np.any(before!=after)
    save(HERE/'visibility_synthetic_test.json',dict(passed=True,text_only_page_cleared=True,known_white_on_blue_change_detected=True,images_exported=False))


def process(task):
    c=require_private();rows=task;h=rows[0]['doc_hash'];cache=HERE/'data_raw/visibility_v2_checkpoints'/(h+'.json')
    if cache.exists():return json.loads(cache.read_text())
    from rwaudit import observe
    import fast_rules
    fast_rules.install_rules_only();observe.anchor_boxes=fast_rules.anchor;c.anchor_boxes=fast_rules.anchor
    # Extract the unchanged decision phase, stopping before any PDF mutation.
    # The private bar mask can therefore be reconstructed without repairing a
    # second time. This does not replace or alter the production planner.
    from r8_common import tool
    body=inspect.getsource(tool.fix_page)
    marker='\n    if plans:\n        remove_slot_boxes'
    assert marker in body
    prefix=body.split(marker,1)[0].replace('def fix_page(','def plans_only(',1)
    namespace=dict(tool.__dict__)
    exec(prefix+'\n    return plans\n',namespace)
    plans_only=namespace['plans_only']
    result=[];page_ids=sorted({int(r['page']) for r in rows})
    with fitz.open(c.folder(rows[0])/'pymupdf.pdf') as source:
        base={pi:snapshot(source[pi]) for pi in page_ids};original_svg={}
        for variant in ['class_0.5em','class_1em','class_2em','field']:
            path=HERE/'data_raw/repaired'/h/(variant+'.pdf')
            if not path.exists():raise RuntimeError('Missing privately retained repaired PDF')
            count=collections.Counter();diffpixels=0;significant=0;outside_added=0
            with fitz.open(path) as repaired:
                details=[]
                for pi in page_ids:
                    plans=plans_only(source[pi],'field' if variant=='field' else 'class',
                                     c_em=None if variant=='field' else float(variant.split('_')[1][:-2]),
                                     field_pt=10000 if variant=='field' else None,include_image=False,
                                     details=[],legacy_room_origin=False)
                    for plan in plans:
                        details.append(dict(page=pi,page_rect=[round(v,3) for v in plan['slot']['rect']],
                                            action='fixed_inplace',new_width_pt=plan['target']))
                for pi in page_ids:
                    bars=[]
                    for d in details:
                        if d['page']!=pi or d['action'] not in ['fixed_inplace','relaid_out']:continue
                        x0,y0,x1,y1=d['page_rect'];bars.extend([fitz.Rect(x0,y0,x1,y1),fitz.Rect(x0,y0,x0+d['new_width_pt'],y1)])
                    final=snapshot(repaired[pi]);added=list((final[0]-base[pi][0]).elements())
                    changed=[final[1][k] for k in added if outside(final[1][k],bars)]
                    if not changed:continue
                    clip=fitz.Rect(changed[0]['rect'])
                    for d in changed[1:]:clip|=d['rect']
                    clip=(clip+(-1,-1,1,1))&source[pi].rect
                    if pi not in original_svg:original_svg[pi]=nontext_svg(source[pi])
                    first,n1=original_svg[pi];second,n2=nontext_svg(repaired[pi])
                    if n1==0 and source[pi].get_text().strip():
                        count['pages_unresolved_text_nodes']+=1;continue
                    a,x,y=pixels(first,clip);b,xx,yy=pixels(second,clip)
                    if a.shape!=b.shape or (x,y)!=(xx,yy):
                        count['pages_unresolved_canvas']+=1;continue
                    different=np.any(a!=b,axis=2)
                    strong=np.max(np.abs(a.astype(np.int16)-b.astype(np.int16)),axis=2)>=4
                    paint_region=np.zeros(different.shape,dtype=bool)
                    for draw in changed:
                        q=fitz.Rect(draw['rect'])+(-1,-1,1,1)
                        x0=max(0,int(np.floor(q.x0*2))-x);x1=min(a.shape[1],int(np.ceil(q.x1*2))-x)
                        y0=max(0,int(np.floor(q.y0*2))-y);y1=min(a.shape[0],int(np.ceil(q.y1*2))-y)
                        if x1>x0 and y1>y0:paint_region[y0:y1,x0:x1]=True
                    for bar in bars:
                        q=bar+(-1,-1,1,1)
                        x0=max(0,int(np.floor(q.x0*2))-x);x1=min(a.shape[1],int(np.ceil(q.x1*2))-x)
                        y0=max(0,int(np.floor(q.y0*2))-y);y1=min(a.shape[0],int(np.ceil(q.y1*2))-y)
                        if x1>x0 and y1>y0:
                            different[y0:y1,x0:x1]=False;strong[y0:y1,x0:x1]=False
                    changed_pixels=int(different.sum());diffpixels+=changed_pixels
                    significant+=int(strong.sum());outside_added+=int((strong&~paint_region).sum())
                    count['pages_compared']+=1;count['pages_with_visible_nontext_change']+=changed_pixels>0
            result.append(dict(doc_hash=h,variant=variant,**dict(count),changed_nontext_pixels=diffpixels,
                               significant_nontext_pixels=significant,significant_pixels_outside_added_paint=outside_added,
                               diagnostic='non-text SVG-node rendering; not a production gate'))
    save(cache,result);return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--limit',type=int);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    self_test();c=require_private();groups=collections.defaultdict(list)
    for r in c.gt():groups[r['_doc']].append(r)
    tasks=[rs for d,rs in sorted(groups.items())]
    if a.limit:tasks=tasks[:a.limit]
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        for n,value in enumerate(pool.map(process,tasks),1):
            rows.extend(value)
            print('Visibility document',n,'/',len(tasks),flush=True)
    if a.limit:
        write(HERE/'visibility_pilot.csv',rows);return
    fields=list(dict.fromkeys(k for r in rows for k in r));rows=[{k:r.get(k,0) for k in fields} for r in rows]
    write(HERE/'drawing_visibility_per_document.csv',rows,fields)
    summary=[]
    for variant in ['class_0.5em','class_1em','class_2em','field']:
        rs=[r for r in rows if r['variant']==variant];z=dict(variant=variant,n_files=len(rs))
        for k in ['pages_compared','pages_with_visible_nontext_change','pages_unresolved_text_nodes','pages_unresolved_canvas','changed_nontext_pixels']:
            z[k]=sum(r.get(k,0) for r in rs)
        z['files_with_visible_nontext_change']=sum(r.get('pages_with_visible_nontext_change',0)>0 for r in rs)
        summary.append(z)
    write(HERE/'drawing_visibility.csv',summary)


if __name__=='__main__':main()
