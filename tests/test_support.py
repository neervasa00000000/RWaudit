"""Portable dependency adapter for the four original Review 7 regression bodies."""
import collections,csv,json,sys,tempfile,datetime
from pathlib import Path
import numpy as np
import fitz
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'insertion')]
import rwlib
from rwaudit.leak import prior_table,name_widths
from rwaudit.fonts import model_path
from rwaudit.fix import fix_page,remove_slot_boxes,class_target
from rwaudit.verify import compare_outside
from rwaudit.detect import clear_drawings,detect_page
from rwaudit.observe import anchor_boxes
from rwaudit.context import annotate,column_right
from rwaudit.textlayer import median_line_height
HERE=rwlib.RESULTS
POLICIES=['class_0.5em','class_1em','class_2em','field','class_0.5em_norel']
def load(p):
    with Path(p).open(newline='') as f:return list(csv.DictReader(f))
def save(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2)+'\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def widths(font,size):return name_widths(font,size)
def gt(split):
    if split!='thread0':raise ValueError('Regression adapter permits development inputs only')
    rows=load(rwlib.DATA/'thread0_work/groundtruth.csv')
    for r in rows:r['_doc']=int(r['doc_index'])
    return rows
def folder(r):return rwlib.DATA/'thread0_work/docs'/str(r['_doc'])
def rect_of(r):return fitz.Rect(*(float(r[k]) for k in ['x0','y0','x1','y1']))
def iou(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    ix0, iy0 = max(ax0, bx0), max(ay0, by0)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    inter = max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)
    union = max(0.0, ax1 - ax0) * max(0.0, ay1 - ay0) + max(0.0, bx1 - bx0) * max(0.0, by1 - by0) - inter
    if union <= 0:
        return 0.0
    return inter / union


_iou=iou
def match_detail(details, row):
    rect = (float(row["x0"]), float(row["y0"]), float(row["x1"]), float(row["y1"]))
    best, score = None, 0.0
    for item in details:
        if item.get("page") != int(row["page"]):
            continue
        value = _iou(tuple(item["page_rect"]), rect)
        if value > score:
            best, score = item, value
    return best if score >= 0.1 else None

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

