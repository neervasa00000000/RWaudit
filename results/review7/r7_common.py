"""Review 7 local helpers. Public records contain hashes/numbers, never text."""
import sys,collections,datetime,json,hashlib,math,io,contextlib,tempfile,os
from pathlib import Path
import numpy as np
import fitz
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review6'))
import review6_common as prev
from review6_common import load,write,save,sha,hid,num,clean,utc,gt,folder,identity,numeric_model,baseline,result_row,empty,contexts,original_members,prior_table,model_path,widths,rank_attack,rank_candidates,SEED,WEIGHTS,rect_of,source_doc,matched_slot,geometry
from rwaudit.fix import fix_page,remove_slot_boxes,class_target
from rwaudit.detect import clear_drawings
from rwaudit.observe import observe,anchor_boxes
from rwaudit.context import annotate,column_right
from rwaudit.textlayer import page_words,median_line_height
from rwaudit.verify import compare_outside
from rw_08_fix import match_detail
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];R5=HERE.parent/'review5';R6=HERE.parent/'review6'
POLICIES=['class_0.5em','class_1em','class_2em','field','class_0.5em_norel']
SALTS={'pymupdf':0,'class_0.5em':11,'class_1em':12,'class_2em':13,'field':14,'class_0.5em_norel':900}

def aggregate(rows,groups=('track','mode','cohort','variant','attacker','group','channel','window')):
    rs=prev.aggregate(rows,groups)
    for r in rs:r['legacy_room_origin']=r.get('mode')=='legacy';r['weighting']='natural_type_weighted' if r['slot_type']=='weighted' else 'unweighted'
    return rs

def numeric(rs):
    for r in rs:
        for k in ['top1','top10','in_window','base_top1','base_top10','lift_top1','lift_top10','bits']:r[k]=clean(num(r.get(k)))
    return rs

def rng(r,v):return np.random.default_rng(20261212+r['_doc']*100003+r['_pair']*17+SALTS.get(v,14))

def assert_sealed():
    m=json.loads((HERE/'prereg_hashes.json').read_text());assert sha(ROOT/'PREREG.md')==m['after_sha256']
    for name,digest in m['code_hashes'].items():assert sha(ROOT/name)==digest,name
    return m

def serialize(doc,legacy):
    doc.set_metadata({'keywords':'rwaudit_legacy_room_origin='+str(bool(legacy)).lower(),'producer':'rwaudit review7'})
    return doc.tobytes(garbage=1,deflate=True)

def repair(doc,rows,variant,legacy):
    details=[];before_counts={};pages=sorted({int(r['page']) for r in rows});annotations={}
    # Saved exact-redacted input; one detector pass reused between policies.
    for pi in pages:
        p=doc[pi];h=median_line_height(p);clear_drawings();annotations[pi]=annotate(p,__import__('rwaudit.detect',fromlist=['detect_page']).detect_page(p,h,include_image=False),h)
    for pi in pages:
        p=doc[pi];n=len(details)
        if variant.endswith('norel'):
            for r in rows:
                if int(r['page'])!=pi:continue
                rect=rect_of(r);target,_=class_target(rect.width,.5*float(r['font_size']),max(float(r['room_pt']),rect.width));remove_slot_boxes(p,[rect]);p.draw_rect(fitz.Rect(rect.x0,rect.y0,rect.x0+target,rect.y1),color=(0,0,0),fill=(0,0,0),width=0)
                details.append(dict(page_rect=list(rect),slot_type=r['slot_type'],old_width_pt=rect.width,new_width_pt=target,action='fixed_inplace',reason='',cap_pt=max(float(r['room_pt']),rect.width),class_pt=.5*float(r['font_size']),legacy_room_origin=legacy,no_relayout=True))
        else:
            fix_page(p,'field' if variant=='field' else 'class',c_em=None if variant=='field' else float(variant.split('_')[1][:-2]),field_pt=10000 if variant=='field' else None,include_image=False,details=details,legacy_room_origin=legacy,annotated_slots=annotations[pi])
        for d in details[n:]:d['page']=pi
    return details
