"""Slot type, local font, and right-hand slack. Overlapping words are dropped first."""
from __future__ import annotations

import fitz

from rwaudit.detect import page_drawings
from rwaudit.fonts import family_of
from rwaudit.textlayer import median_line_height, overlaps_rect, page_words


def vertical_rules(page):
    marks = []
    for drawing in page_drawings(page):
        rect = drawing.get("rect")
        if rect is not None and rect.width <= 2.0 and rect.height >= 8.0:
            marks.append(float(rect.x0))
        for item in drawing.get("items") or []:
            if not item or item[0] != "l":
                continue
            p1, p2 = item[1], item[2]
            if abs(p1.x - p2.x) <= 1.0 and abs(p1.y - p2.y) >= 8.0:
                marks.append(float(p1.x))
    return marks


def horizontal_rules(page):
    marks = []
    for drawing in page_drawings(page):
        rect = drawing.get("rect")
        if rect is not None and rect.height <= 2.0 and rect.width >= 8.0:
            marks.append(float(rect.y0))
    return marks


def column_right(page, rect):
    x1 = rect[2]
    rights = [x for x in vertical_rules(page) if x > x1 + 1.0]
    if rights:
        return min(rights)
    return float(page.rect.x1) - 72.0


def inside_rules(page, rect, line_height):
    x0, y0, x1, y1 = rect
    left = [x for x in vertical_rules(page) if x < x0 - 1.0]
    right = [x for x in vertical_rules(page) if x > x1 + 1.0]
    above = [y for y in horizontal_rules(page) if y < y0]
    below = [y for y in horizontal_rules(page) if y > y1]
    if not (left and right and above and below):
        return False
    return (min(right) - max(left) < 400.0) and (min(below) - max(above) < 4.0 * line_height)


def _same_line(word, baseline, line_height):
    return abs(word.baseline - baseline) <= 0.3 * line_height


def annotate(page, slots, line_height=None):
    if line_height is None:
        line_height = median_line_height(page)
    words = page_words(page)
    visible = [
        word
        for word in words
        if not any(overlaps_rect(word, slot["rect"]) for slot in slots)
    ]
    annotated = []
    for slot in slots:
        rect = slot["rect"]
        overlapping = [word for word in visible if word.y0 < rect[3] and word.y1 > rect[1]]
        if overlapping:
            baseline = float(sorted(overlapping, key=lambda word: abs((word.y0 + word.y1) / 2 - (rect[1] + rect[3]) / 2))[0].baseline)
        else:
            baseline = rect[3] - 0.2 * line_height
        line = [word for word in visible if _same_line(word, baseline, line_height)]
        previous = [word for word in line if word.x1 <= rect[0] + 1.0]
        following = [word for word in line if word.x0 >= rect[2] - 0.4]
        previous.sort(key=lambda word: word.x1)
        following.sort(key=lambda word: word.x0)
        prev = previous[-1] if previous else None
        nxt = following[0] if following else None
        nearest = None
        nearest_dist = None
        for word in line:
            if word.x1 < rect[0]:
                dist = rect[0] - word.x1
            elif word.x0 > rect[2]:
                dist = word.x0 - rect[2]
            else:
                dist = 0.0
            if nearest_dist is None or dist < nearest_dist:
                nearest = word
                nearest_dist = dist
        size = float(nearest.size) if nearest is not None else float(line_height)
        base = nearest.font if nearest is not None else ""
        if "+" in base:
            prefix, rest = base.split("+", 1)
            if len(prefix) == 6 and prefix.isalpha() and prefix.isupper():
                base = rest
        family = family_of(base) if base else None
        right_edge = column_right(page, rect)
        if nxt is not None:
            slack = nxt.x0 - rect[2]
            gap = nxt.x0 - rect[2]
        else:
            slack = right_edge - rect[2]
            gap = None
        # A gap slot is the missing token. The next glyph sits on its right edge,
        # so the edge gap is about zero and the line is running text unless a
        # label or a rule says otherwise. A box keeps the edge gap as measured.
        slot_type = _classify(prev, gap, inside_rules(page, rect, line_height), size)
        item = dict(slot)
        item.update(
            {
                "slot_type": slot_type,
                "font_family": family,
                "font_size": size,
                "font_style": _style(base),
                "slack_right_pt": float(slack),
                "column_right_pt": float(right_edge),
                "baseline": float(baseline if line else rect[3]),
                "gap_to_next_pt": None if gap is None else float(gap),
                "next_x_pt": None if nxt is None else float(nxt.x0),
            }
        )
        annotated.append(item)
    return annotated


def _style(base):
    folded = (base or "").lower()
    bold = "bold" in folded or "black" in folded
    italic = "italic" in folded or "oblique" in folded
    if bold and italic:
        return "BoldItalic"
    if bold:
        return "Bold"
    if italic:
        return "Italic"
    return "Regular"


def _classify(prev, gap, ruled, size):
    colon = prev is not None and prev.text.endswith(":")
    em = size if size else 12.0
    if gap is None and not colon and not ruled:
        return "T1"
    if colon or ruled or (gap is not None and gap >= 2.0 * em):
        return "T2"
    if gap is not None and gap <= 1.5 * em:
        return "T3"
    if gap is None:
        return "T1"
    return "T2"
