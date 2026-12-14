"""Read a redaction box or a text gap at a known rectangle. Counts and geometry only."""
from __future__ import annotations

import fitz

from rwaudit.detect import gap_slots, vector_boxes, page_drawings
from rwaudit.textlayer import luminance, median_line_height, overlaps_rect, page_words


def _iou(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    ix0, iy0 = max(ax0, bx0), max(ay0, by0)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    inter = max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)
    area_a = max(0.0, ax1 - ax0) * max(0.0, ay1 - ay0)
    area_b = max(0.0, bx1 - bx0) * max(0.0, by1 - by0)
    union = area_a + area_b - inter
    if union <= 0:
        return 0.0
    return inter / union


def text_under(page, rect):
    count = 0
    raw = page.get_text("rawdict", flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES) or {}
    box = fitz.Rect(*rect)
    for block in raw.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                for char in span.get("chars") or []:
                    text = char.get("c") or ""
                    if text.isspace() or not text.strip():
                        continue
                    crect = fitz.Rect(char["bbox"])
                    if crect.get_area() <= 0:
                        continue
                    if (crect & box).get_area() / crect.get_area() > 0.2:
                        count += 1
    return count


def anchor_boxes(page, rect):
    """Raw dark drawing objects covering the anchor centre, without IoU filtering.

    Do not merge or deduplicate: hidden nested and identical rectangles count.
    A wide field can have arbitrarily small IoU with the original tight anchor.
    """
    anchor = fitz.Rect(rect)
    point = (anchor.tl + anchor.br) / 2
    hits=[]
    for drawing in page_drawings(page):
        if luminance(drawing.get('fill'))>.25:continue
        # A compound path's enclosing bbox is not itself a painted rectangle.
        # Inspect its actual rectangular subpaths rather than inventing a huge box.
        for item in drawing.get('items',[]):
            if item[0]!='re':continue
            box=fitz.Rect(item[1])
            if box.width>=3 and box.height>0 and box.contains(point):
                hits.append({'kind':'vector','rect':tuple(box)})
    return hits


def observe(page, rect, baseline, box_reader='tightest', *, cached_words=None, line_height=None, measure_text=True):
    if line_height is None:line_height = median_line_height(page)
    hits = anchor_boxes(page, rect)
    if hits:
        # Worst-case reader: a surviving inner box is exploitable even if covered.
        if box_reader not in ('tightest', 'widest'):
            raise ValueError('unknown box reader')
        choose = min if box_reader == 'tightest' else max
        best = choose(hits, key=lambda slot: (slot['rect'][2]-slot['rect'][0], -_iou(slot['rect'], rect)))
        box = best["rect"]
        return _pack(page, box, baseline, line_height, "vector", text_under(page, box) if measure_text else 0, cached_words)
    for slot in gap_slots(page, line_height):
        if _iou(slot["rect"], rect) >= 0.1 or _overlaps_x(slot["rect"], rect):
            if abs(((slot["rect"][1] + slot["rect"][3]) / 2) - (rect[1] + rect[3]) / 2) > 2.5 * line_height:
                continue
            return _pack(page, slot["rect"], baseline, line_height, "gap", 0, cached_words)
    words = [
        word
        for word in (page_words(page) if cached_words is None else cached_words)
        if abs(word.baseline - baseline) <= 0.3 * line_height and overlaps_rect(word, rect, 0.2)
    ]
    if words:
        word = max(words, key=lambda item: item.width)
        box = (word.x0, word.y0, word.x1, word.y1)
        return _pack(page, box, baseline, line_height, "placeholder", 0, cached_words)
    return {"kind": "none", "x0": None, "x1": None, "width": None, "next_x": None, "text_under": 0}


def _overlaps_x(box, rect):
    return min(box[2], rect[2]) - max(box[0], rect[0]) > 1.0


def _pack(page, box, baseline, line_height, kind, under, cached_words=None):
    words = page_words(page) if cached_words is None else cached_words
    visible = [word for word in words if not overlaps_rect(word, box, 0.2)]
    nxt = [
        word
        for word in visible
        if abs(word.baseline - baseline) <= 0.3 * line_height and word.x0 >= box[2] - 0.4
    ]
    nxt.sort(key=lambda word: word.x0)
    return {
        "kind": kind,
        "x0": float(box[0]),
        "x1": float(box[2]),
        "width": float(box[2] - box[0]),
        "next_x": None if not nxt else float(nxt[0].x0),
        "text_under": int(under),
        "page": page,
        "baseline": baseline,
        "line_height": line_height,
        "visible": visible,
    }
