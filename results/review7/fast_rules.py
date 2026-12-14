"""Memoize pure rule extraction on the existing immutable drawing snapshot."""
from rwaudit import context
from rwaudit.detect import page_drawings
original_vertical=context.vertical_rules
original_horizontal=context.horizontal_rules
last=None
cached_v=[]
cached_h=[]
def refresh(page):
    global last,cached_v,cached_h
    drawings=page_drawings(page)
    if drawings is not last:
        cached_v=original_vertical(page);cached_h=original_horizontal(page);last=drawings
def vertical(page):refresh(page);return list(cached_v)
def horizontal(page):refresh(page);return list(cached_h)
def install():context.vertical_rules=vertical;context.horizontal_rules=horizontal

# Cache painted rectangle subpaths, preserving raw order and duplicates exactly.
from rwaudit import observe as observe_module
from rwaudit.textlayer import luminance
import fitz
original_anchor=observe_module.anchor_boxes
anchor_last=None
painted=[]
def anchor(page,rect):
    global anchor_last,painted
    drawings=page_drawings(page)
    if drawings is not anchor_last:
        painted=[]
        for d in drawings:
            if luminance(d.get('fill'))>.25:continue
            for item in d.get('items',[]):
                if item[0]!='re':continue
                b=fitz.Rect(item[1])
                if b.width>=3 and b.height>0:painted.append(tuple(b))
        anchor_last=drawings
    a=fitz.Rect(rect);point=(a.tl+a.br)/2
    return [{'kind':'vector','rect':b} for b in painted if fitz.Rect(b).contains(point)]
install_rules_only=install
def install():
    install_rules_only();observe_module.anchor_boxes=anchor
    import r7_common,run
    r7_common.anchor_boxes=anchor;run.anchor_boxes=anchor
