"""Candidate redaction slots: vector boxes, image boxes, and wide text gaps."""
from __future__ import annotations

import fitz
import numpy as np
import weakref

from rwaudit.textlayer import luminance, median_line_height, page_words

GAP_EM = 0.75
MIN_WIDTH_PT = 3.0
DARK = 64
FILL_RATIO = 0.95
KIND_RANK = {"vector": 0, "image": 1, "gap": 2}


def _height_ok(height, line_height):
    if line_height is None:
        return True
    return 0.6 * line_height <= height <= 2.0 * line_height


_DRAW_CACHE = {}


def page_drawings(page):
    key = id(page)
    hit = _DRAW_CACHE.get(key)
    if hit is None or hit[0]() is not page:
        drawings = page.get_drawings()
        _DRAW_CACHE.clear()
        hit = (weakref.ref(page), drawings)
        _DRAW_CACHE[key] = hit
    return hit[1]


def clear_drawings():
    _DRAW_CACHE.clear()


def vector_boxes(page, line_height):
    found = []
    for drawing in page_drawings(page):
        rect = drawing.get("rect")
        if rect is None or rect.width < MIN_WIDTH_PT:
            continue
        if luminance(drawing.get("fill")) > 0.25:
            continue
        if not _height_ok(rect.height, line_height):
            continue
        if rect.width > 0.9 * page.rect.width and rect.height > 0.9 * page.rect.height:
            continue
        found.append(_slot("vector", rect))
    return found


def image_boxes(page, line_height, dpi=150):
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY, alpha=False)
    dark = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width) < DARK
    if not dark.any():
        return []
    from scipy import ndimage

    labels, count = ndimage.label(dark)
    scale = 72.0 / dpi
    found = []
    for label in range(1, int(count) + 1):
        ys, xs = np.where(labels == label)
        if xs.size == 0:
            continue
        minx, maxx = int(xs.min()), int(xs.max())
        miny, maxy = int(ys.min()), int(ys.max())
        width = maxx - minx + 1
        height = maxy - miny + 1
        if xs.size / float(width * height) < FILL_RATIO:
            continue
        rect = fitz.Rect(minx * scale, miny * scale, (maxx + 1) * scale, (maxy + 1) * scale)
        if rect.width < MIN_WIDTH_PT or not _height_ok(rect.height, line_height):
            continue
        if rect.width > 0.9 * page.rect.width and rect.height > 0.9 * page.rect.height:
            continue
        found.append(_slot("image", rect))
    return found


def gap_slots(page, line_height):
    import bisect

    words = page_words(page)
    if not words:
        return []
    order = sorted(range(len(words)), key=lambda i: words[i].baseline)
    baselines = [words[i].baseline for i in order]
    unused = [True] * len(words)
    found = []
    for index, word in enumerate(words):
        if not unused[index]:
            continue
        tol = 0.3 * line_height
        lo = bisect.bisect_left(baselines, word.baseline - tol)
        hi = bisect.bisect_right(baselines, word.baseline + tol)
        line = []
        for pos in range(lo, hi):
            other_index = order[pos]
            if not unused[other_index]:
                continue
            other = words[other_index]
            if abs(other.baseline - word.baseline) <= tol:
                line.append(other)
                unused[other_index] = False
        line.sort(key=lambda item: item.x0)
        for left, right in zip(line, line[1:]):
            gap = right.x0 - left.x1
            size = left.size or right.size or line_height
            if gap < max(MIN_WIDTH_PT, GAP_EM * size):
                continue
            baseline = left.baseline
            rect = fitz.Rect(left.x1, baseline - 0.8 * line_height, right.x0, baseline + 0.2 * line_height)
            if rect.width < MIN_WIDTH_PT or not _height_ok(rect.height, line_height):
                continue
            found.append(_slot("gap", rect))
    return found


def _slot(kind, rect):
    return {
        "kind": kind,
        "rect": (float(rect.x0), float(rect.y0), float(rect.x1), float(rect.y1)),
    }


def _iou(a, b):
    ra = fitz.Rect(*a)
    rb = fitz.Rect(*b)
    inter = (ra & rb).get_area()
    union = ra.get_area() + rb.get_area() - inter
    if union <= 0:
        return 0.0
    return inter / union


def merge_slots(slots):
    merged = []
    for slot in slots:
        hit = None
        for other in merged:
            if _iou(slot["rect"], other["rect"]) >= 0.3:
                hit = other
                break
        if hit is None:
            merged.append(dict(slot))
            continue
        if KIND_RANK[slot["kind"]] < KIND_RANK[hit["kind"]]:
            hit["kind"] = slot["kind"]
            hit["rect"] = slot["rect"]
        elif slot["kind"] == hit["kind"]:
            ax0, ay0, ax1, ay1 = hit["rect"]
            bx0, by0, bx1, by1 = slot["rect"]
            hit["rect"] = (min(ax0, bx0), min(ay0, by0), max(ax1, bx1), max(ay1, by1))
    return merged


def detect_page(page, line_height=None, include_image=True, include_gaps=False):
    """Drawn boxes are the default. Pass include_gaps for a tool that leaves a hole instead of a box."""
    if line_height is None:
        line_height = median_line_height(page)
    slots = vector_boxes(page, line_height)
    if include_image:
        slots.extend(image_boxes(page, line_height))
    if include_gaps:
        slots.extend(gap_slots(page, line_height))
    return merge_slots(slots)
