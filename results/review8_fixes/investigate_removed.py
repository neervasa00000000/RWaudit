"""Trace the two removed drawing records without exporting source operators/text."""
import collections
import hashlib
import inspect
import json
import fitz
from pypdf.generic import ContentStream,DecodedStreamObject
from r8_common import HERE,require_private,load,write,save,tool
from drawing_analysis import snapshot,outside,coordinate_values


def painting_paths(page):
    stream=DecodedStreamObject();stream.set_data(page.read_contents())
    matrix=fitz.Matrix(1,0,0,1,0,0);stack=[];path=[];point=None;first=None;stroke=(0.,0.,0.);fill=(0.,0.,0.);width=1.
    records=[]
    def pos(x,y):return tuple(fitz.Point(float(x),float(y))*matrix*page.transformation_matrix)
    for args,op in ContentStream(stream,None).operations:
        if op==b'q':stack.append((matrix,stroke,fill,width))
        elif op==b'Q':
            if stack:matrix,stroke,fill,width=stack.pop()
        elif op==b'cm':matrix=fitz.Matrix(*map(float,args))*matrix
        elif op==b'RG':stroke=tuple(map(float,args))
        elif op==b'rg':fill=tuple(map(float,args))
        elif op==b'G':stroke=(float(args[0]),)*3
        elif op==b'g':fill=(float(args[0]),)*3
        elif op==b'w':width=float(args[0])
        elif op==b'm':point=pos(*args);first=point
        elif op==b'l':
            nxt=pos(*args)
            if point is not None:path.append(('l',point,nxt))
            point=nxt
        elif op==b're':
            x,y,w,h=map(float,args);path.append(('re',pos(x,y),pos(x+w,y+h)))
        elif op==b'c':
            a=pos(*args[:2]);b=pos(*args[2:4]);d=pos(*args[4:6]);path.append(('c',point,a,b,d));point=d
        elif op==b'h':
            # Closing an axis-aligned rectangle need not appear as an extra
            # native segment; retain close-path evidence separately.
            if first is not None and point!=first:path.append(('close',point,first))
            point=first
        elif op in [b'S',b's',b'f',b'F',b'f*',b'B',b'B*',b'b',b'b*',b'n']:
            if path and op!=b'n':
                points=[p for item in path for p in item[1:] if p is not None]
                bbox=(min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points))
                records.append(dict(path=path,bbox=bbox,paint=op.decode(),stroke=stroke,fill=fill,width=width))
            path=[];point=None;first=None
    return records


def main():
    c=require_private();import fast_rules
    from rwaudit import observe
    fast_rules.install_rules_only();observe.anchor_boxes=fast_rules.anchor;c.anchor_boxes=fast_rules.anchor
    original={}
    for r in c.gt():original[r['doc_hash']]=r
    rows=[r for r in load(HERE/'drawing_per_document.csv') if int(r['removed_drawing'])]
    body=inspect.getsource(tool.fix_page);prefix=body.split('\n    if plans:\n        remove_slot_boxes',1)[0].replace('def fix_page(','def plans_only(',1)
    namespace=dict(tool.__dict__);exec(prefix+'\n    return plans\n',namespace);planner=namespace['plans_only']
    evidence=[]
    for row in rows:
        r=original[row['doc_hash']];variant=row['variant'];path=HERE/'data_raw/repaired'/r['doc_hash']/(variant+'.pdf')
        with fitz.open(c.folder(r)/'pymupdf.pdf') as before,fitz.open(path) as after,c.source_doc('thread1',r['_doc']) as original_doc:
            source_rows=[x for x in c.gt() if x['doc_hash']==r['doc_hash']]
            for pi in sorted({int(x['page']) for x in source_rows}):
                plans=planner(before[pi],'field' if variant=='field' else 'class',c_em=None if variant=='field' else .5,
                              field_pt=10000 if variant=='field' else None,include_image=False,details=[])
                bars=[]
                for plan in plans:
                    x0,y0,x1,y1=[round(v,3) for v in plan['slot']['rect']];bars.extend([fitz.Rect(x0,y0,x1,y1),fitz.Rect(x0,y0,x0+plan['target'],y1)])
                a=snapshot(before[pi]);b=snapshot(after[pi]);removed=[k for k in (a[0]-b[0]).elements() if outside(a[1][k],bars)]
                if not removed:continue
                left=painting_paths(before[pi]);right=painting_paths(after[pi]);native_original=snapshot(original_doc[pi])
                for key in removed:
                    draw=a[1][key];box=tuple(draw['rect'])
                    same_box=lambda p:max(abs(v-w) for v,w in zip(p['bbox'],box))<.002
                    source_paths=[p for p in left if same_box(p)];survivors=[p for p in right if same_box(p)]
                    width=float(draw.get('width') or 0)
                    extent=fitz.Rect(draw['rect'])+(-width/2,-width/2,width/2,width/2)
                    points=[]
                    for item in draw['items']:
                        for arg in item[1:]:
                            if isinstance(arg,fitz.Point):points.append(arg)
                    evidence.append(dict(doc_hash=r['doc_hash'],variant=variant,page=pi,
                                         drawing_type=draw['type'],stroke_color=str(draw.get('color')),fill_color=str(draw.get('fill')),
                                         native_path_items=len(draw['items']),native_path_operators=';'.join(x[0] for x in draw['items']),
                                         raw_source_matching_paints=len(source_paths),raw_saved_matching_paints=len(survivors),
                                         source_paint_operators=';'.join(p['paint'] for p in source_paths),
                                         source_path_operators=';'.join(item[0] for p in source_paths for item in p['path']),
                                         geometric_bbox_area=fitz.Rect(draw['rect']).get_area(),stroke_width=width,
                                         endpoints_inside_one_bar=bool(points) and any(all(b.contains(p) for p in points) for b in bars),
                                         stroke_extent_inside_one_bar=any(b.contains(extent) for b in bars),
                                         stroke_extent_intersects_bar=any((b&extent).get_area()>.001 for b in bars),
                                         exact_native_object_in_original_pdf=key in native_original[0],
                                         source_path_hash=c.hid('review8_drawing_path',repr(source_paths))))
    write(HERE/'removed_drawing_operator_evidence.csv',evidence)
    save(HERE/'removed_drawing_status.json',dict(passed=len(evidence)==2 and all(r['raw_source_matching_paints']>0 for r in evidence),
                                               objects=len(evidence),raw_operator_operands_exported=False,geometry_tolerance_pt=.002))
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':main()
