"""Check that inserted synthetic strings are absent from extracted text. Counts only."""
from __future__ import annotations

import json

import fitz

from rwaudit.leak import prior_table


def indexes_from(path):
    meta = json.loads(path.read_text())
    if isinstance(meta, dict):
        meta = meta.get("slots", meta.get("items", []))
    return [int(item["name_index"]) for item in meta]


def count_leaks(pdf_path, name_indexes):
    names, _prior = prior_table()
    doc = fitz.open(pdf_path)
    text = "\n".join(page.get_text("text") for page in doc)
    doc.close()
    leaks = 0
    checked = 0
    for index in name_indexes:
        if index < 0 or index >= len(names):
            continue
        checked += 1
        if names[index] in text:
            leaks += 1
    return {"n_checked": checked, "n_leaks": leaks}


def main_verify(pdf_path, index_file):
    result = count_leaks(pdf_path, indexes_from(index_file))
    print(f"verify_failures {result['n_leaks']} checked {result['n_checked']}")
    return result


def compare_outside(before, after, plans):
    """Counts-only object comparison outside bars. Diagnostic; never gates a fix.

    Whole objects intersecting a planned bar are excluded, not clipped. Text is
    normalized to glyph records so content-stream span splitting is immaterial.
    Planned T3 word movement is intentionally reported as an outside change.
    """
    from collections import Counter
    import hashlib
    bypage = {}
    for item in plans:
        if item['action'] not in ('fixed_inplace','relaid_out'):continue
        x0,y0,x1,y1=item['page_rect'];box=fitz.Rect(x0,y0,x0+item['new_width_pt'],y1)
        bypage.setdefault(int(item.get('page',0)),[]).extend([fitz.Rect(x0,y0,x1,y1),box])
    def objects(page,bars):
        outside=lambda r:not any((fitz.Rect(r)&b).get_area()>.001 for b in bars)
        record={'text':Counter(),'drawings':Counter(),'images':Counter()}
        for block in page.get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES).get('blocks',[]):
            for line in block.get('lines',[]):
                for span in line.get('spans',[]):
                    for char in span.get('chars',[]):
                        if outside(char['bbox']):record['text'][(char['c'],tuple(round(v,3) for v in char['bbox']),round(span['size'],3))]+=1
        for draw in page.get_drawings():
            if outside(draw['rect']):
                value=(str(draw['items']),str(draw.get('color')),str(draw.get('fill')),round(float(draw.get('width') or 0),3),draw.get('type'))
                record['drawings'][value]+=1
        for im in page.get_image_info(hashes=True):
            if outside(im['bbox']):record['images'][(tuple(round(v,3) for v in im['bbox']),im['digest'])]+=1
        return record
    result={};totals={k:0 for k in ['text','drawings','images']}
    for i in range(len(before)):
        a=objects(before[i],bypage.get(i,[]));b=objects(after[i],bypage.get(i,[]))
        for k in totals:totals[k]+=sum((a[k]-b[k]).values())+sum((b[k]-a[k]).values())
    return dict(passed=not any(totals.values()),changed_object_counts=totals,scope='outside old and planned new bars; intersecting objects excluded; intended T3 movement counts as change')
