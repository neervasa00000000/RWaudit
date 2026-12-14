"""Widen a slot to a width class, or re-lay out a running line. Counts only."""
from __future__ import annotations

import math
import re
from pathlib import Path

import fitz

from rwaudit.context import _style, annotate
from rwaudit.detect import clear_drawings, detect_page
from rwaudit.fonts import AdvanceModel, family_of, model_path
from rwaudit.textlayer import luminance, median_line_height, overlaps_rect, page_words


def class_target(span_pt, class_pt, slack_pt):
    if class_pt <= 0:
        raise SystemExit("class width must be positive")
    rounded = math.ceil((span_pt / class_pt) - 1e-9) * class_pt
    if slack_pt + 0.2 < span_pt:
        return None, False
    if slack_pt < rounded - 1e-6:
        return float(slack_pt), True
    return float(rounded), False


def _line_tokens(words, baseline, line_height):
    row = [word for word in words if abs(word.baseline - baseline) <= 0.3 * line_height]
    row.sort(key=lambda word: word.x0)
    return [word.text for word in row]


_MODELS = {}


def _advance(path):
    key = str(path)
    cached = _MODELS.get(key)
    if cached is None:
        cached = AdvanceModel(path)
        _MODELS[key] = cached
    return cached


def _apply(page):
    # images=0 and graphics=0 together leave text on a page with more than one content stream.
    # graphics=1 is the value that removes that text. Images outside the rect stay.
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=1, text=fitz.PDF_REDACT_TEXT_REMOVE)


def remove_slot_boxes(page, rects):
    """Erase old dark drawing objects, including their stroke, without erasing text.

    A fill+stroke rectangle extends beyond get_drawings()['rect']. MuPDF uses
    the conservative PDF miter-limit bound (default 10), not just half a stroke.
    Redacting only that rectangle with REMOVE_IF_COVERED leaves the original path.
    Use a stroke-aware erasure rectangle and no replacement fill. Text removal and
    the single final bar are separate operations. No whole-page rasterization.
    """
    anchors = [fitz.Rect(rect) for rect in rects]
    removed = _remove_generated_rect_streams(page, anchors)
    pending = 0
    for drawing in page.get_drawings():
        box = drawing.get('rect')
        if box is None or box.is_empty or luminance(drawing.get('fill')) > .25:
            continue
        if not any((anchor + (-.05, -.05, .05, .05)).contains(box) for anchor in anchors):
            continue
        pad = 5 * float(drawing.get('width') or 0) + .05
        page.add_redact_annot(box + (-pad, -pad, pad, pad), fill=None, cross_out=False)
        removed += 1
        pending += 1
    if pending:
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                              text=fitz.PDF_REDACT_TEXT_NONE)
    clear_drawings()
    return removed


def _remove_generated_rect_streams(page, anchors):
    """Remove standalone black rectangle blocks emitted by apply_redactions.

    A source page can leave a very large inherited miter limit, so a geometric
    covered-redaction alone is insufficient. Only streams consisting ENTIRELY
    of these simple q/re/h/RG/rg/B/Q blocks are eligible. Text, arbitrary paths,
    inline images, clipping and XObjects are never parsed or rewritten here.
    Clone a changed stream to avoid changing another page sharing its xref.
    """
    number=rb'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
    nums=lambda n:rb'\s+'.join([number]*n)
    block=re.compile(rb'q\s+('+nums(4)+rb')\s+re\s+h\s+('+nums(3)+rb')\s+RG\s+('+nums(3)+rb')\s+rg\s+B\s+Q\s*')
    doc=page.parent;contents=page.get_contents();replaced=[];removed=0
    for xref in contents:
        data=doc.xref_stream(xref).strip();matches=list(block.finditer(data))
        if not matches or b''.join(m.group() for m in matches)!=data:
            replaced.append(xref);continue
        kept=[];changed=False
        for match in matches:
            x,y,w,h=map(float,match[1].split());color=tuple(map(float,match[3].split()))
            box=fitz.Rect(x,y,x+w,y+h)*page.transformation_matrix
            if luminance(color)<=.25 and any((a+(-.05,-.05,.05,.05)).contains(box) for a in anchors):
                removed+=1;changed=True
            else:kept.append(match.group())
        if changed:
            new=doc.get_new_xref();doc.update_object(new,'<<>>');doc.update_stream(new,b'\n'.join(kept));replaced.append(new)
        else:replaced.append(xref)
    if removed:
        doc.xref_set_key(page.xref,'Contents','['+' '.join(f'{x} 0 R' for x in replaced)+']')
    clear_drawings()
    return removed


def fix_page(page, policy, c_em=None, field_pt=None, include_image=True, details=None, legacy_room_origin=False, annotated_slots=None):
    clear_drawings()
    line_height = median_line_height(page)
    slots = (annotate(page, detect_page(page, line_height, include_image=include_image), line_height) if annotated_slots is None else [dict(s) for s in annotated_slots])
    words = page_words(page)
    visible = [
        word
        for word in words
        if not any(overlaps_rect(word, slot["rect"]) for slot in slots)
    ]
    plans = []
    counts = {
        "n_slots": len(slots),
        "fixed_inplace": 0,
        "relaid_out": 0,
        "needs_source_fix": 0,
        "field_box": 0,
        "relayout_match": 0,
        "relayout_mismatch": 0,
        "text_under_box": 0,
    }
    for slot in slots:
        slot["_legacy_room_origin"] = bool(legacy_room_origin)
        rect = slot["rect"]
        span = rect[2] - rect[0]
        if slot["slot_type"] == "T3":
            room = slot["column_right_pt"] - rect[0]
        else:
            room = (slot["slack_right_pt"] if legacy_room_origin else (slot["next_x_pt"] if slot.get("next_x_pt") is not None else slot["column_right_pt"]) - rect[0])
        slot["_room_pt"] = room
        if policy == "class":
            if c_em is None:
                raise SystemExit("class policy needs --C-em")
            target, field_flag = class_target(span, float(c_em) * float(slot["font_size"]), room)
        elif policy == "field":
            if field_pt is None:
                raise SystemExit("field policy needs --field-pt")
            field_flag = room < float(field_pt) - 1e-6
            if room + 0.2 < span:
                target = None
            else:
                target = float(room if not legacy_room_origin or field_flag else field_pt)
        else:
            raise SystemExit("unknown policy")
        baseline = slot["baseline"]
        before = _line_tokens(visible, baseline, line_height)
        if target is None:
            counts["needs_source_fix"] += 1
            if details is not None:
                details.append(_detail(slot, span, None, "needs_source_fix", False, room, c_em))
                details[-1]["reason"] = "room_too_short"
            continue
        shift = target - span
        right = [
            word
            for word in visible
            if abs(word.baseline - baseline) <= 0.3 * line_height and word.x0 >= rect[2] - 0.4
        ]
        right.sort(key=lambda word: word.x0)
        if slot["slot_type"] == "T3" and right:
            last = right[-1]
            if last.x1 + shift > slot["column_right_pt"] + 0.5:
                counts["needs_source_fix"] += 1
                if details is not None:
                    details.append(_detail(slot, span, None, "needs_source_fix", False, room, c_em))
                    details[-1]["reason"] = "line_overflow_after_relayout"
                continue
        if not legacy_room_origin and policy == "field" and slot["slot_type"] in ("T1","T2"):
            proposed=fitz.Rect(rect[0],rect[1],rect[0]+target,rect[3])
            if any((proposed & word.rect()).get_area()>.2 for word in words):
                counts["needs_source_fix"]+=1
                if details is not None:
                    details.append(_detail(slot,span,None,"needs_source_fix",False,room,c_em));details[-1]["reason"]="covered_visible_word"
                continue
        plans.append(
            {
                "slot": slot,
                "target": target,
                "shift": shift,
                "field_flag": field_flag,
                "right": right if slot["slot_type"] == "T3" else [],
                "before": before,
                "baseline": baseline,
            }
        )
    # A compound-path bbox need not be a painted box. Also do not widen one
    # slot across another slot's anchor and then claim both were safely fixed.
    from rwaudit.observe import anchor_boxes
    actual = [(other,anchor_boxes(page,other['rect'])) for other in slots]
    accepted=[]
    for plan in plans:
        old=fitz.Rect(plan['slot']['rect'])
        box=fitz.Rect(old.x0,old.y0,old.x0+plan['target'],old.y1)
        own=anchor_boxes(page,old)
        reason='no_rectangle_at_anchor' if not own else 'enclosing_rectangle' if any(not (old+(-.05,-.05,.05,.05)).contains(fitz.Rect(hit['rect'])) for hit in own) else ''
        ambiguous=bool(reason)
        for other,hits in actual:
            if other is plan['slot'] or not hits:continue
            anchor=fitz.Rect(other['rect']);point=(anchor.tl+anchor.br)/2
            if box.contains(point) and not old.contains(anchor):ambiguous=True;reason=reason or 'bar_covering_another_slot'
        if ambiguous:
            counts['needs_source_fix']+=1
            if details is not None:
                item=_detail(plan['slot'],old.width,None,'needs_source_fix',False,
                             plan['slot']['_room_pt'],c_em)
                item['reason']=reason
                details.append(item)
        else:accepted.append(plan)
    plans=accepted
    if plans:
        remove_slot_boxes(page, [plan['slot']['rect'] for plan in plans])
    for plan in plans:
        rect = plan["slot"]["rect"]
        box = fitz.Rect(rect[0], rect[1], rect[0] + plan["target"], rect[3])
        for word in plan["right"]:
            page.add_redact_annot(word.rect(), fill=(1, 1, 1))
        # Do not paint a replacement here: draw_rect below is the only new bar.
        page.add_redact_annot(box, fill=None, cross_out=False)
    if plans:
        _apply(page)
    for plan in plans:
        rect = plan["slot"]["rect"]
        box = fitz.Rect(rect[0], rect[1], rect[0] + plan["target"], rect[3])
        page.draw_rect(box, color=(0, 0, 0), fill=(0, 0, 0), width=0)
        family = plan["slot"]["font_family"]
        style = plan["slot"].get("font_style") or "Regular"
        fontfile = model_path(family, style) if family else None
        size = plan["slot"]["font_size"]
        cursor_extra = 0.0
        for word in plan["right"]:
            word_font = None
            if word.font:
                word_font = model_path(family_of(word.font) or family, _style(word.font))
            if word_font is None:
                word_font = fontfile
            if word_font is None:
                counts["needs_source_fix"] += 1
                continue
            word_size = word.size or size
            page.insert_text(
                (word.x0 + plan["shift"] + cursor_extra, word.baseline),
                word.text,
                fontsize=word_size,
                fontfile=str(word_font),
                fontname=word_font.stem,
            )
            # Keep later words from colliding if this face is wider than the ink we removed.
            if word.width:
                advance = _advance(word_font).width(word.text, word_size)
                if advance is not None and advance > word.width + 0.2:
                    cursor_extra += advance - word.width
        if plan["field_flag"]:
            counts["field_box"] += 1
        action = "relaid_out" if plan["slot"]["slot_type"] == "T3" and plan["right"] else "fixed_inplace"
        if details is not None:
            details.append(_detail(plan["slot"], rect[2] - rect[0], plan["target"], action, plan["field_flag"],
                                   plan['slot']['_room_pt'], c_em))
        if plan["slot"]["slot_type"] == "T3" and plan["right"]:
            counts["relaid_out"] += 1
            after_words = page_words(page)
            after_visible = [
                word
                for word in after_words
                if not overlaps_rect(word, (box.x0, box.y0, box.x1, box.y1))
            ]
            after = _line_tokens(after_visible, plan["baseline"], line_height)
            if after == plan["before"]:
                counts["relayout_match"] += 1
            else:
                counts["relayout_mismatch"] += 1
        else:
            counts["fixed_inplace"] += 1
    clear_drawings()
    counts["text_under_box"] = _text_under(page, line_height)
    return counts


def _detail(slot, old_width, new_width, action, field_flag, room, c_em):
    rect = slot["rect"]
    height = rect[3] - rect[1]
    return {
        "page_rect": [round(v, 3) for v in rect],
        "slot_type": slot["slot_type"],
        "old_width_pt": float(old_width),
        "new_width_pt": None if new_width is None else float(new_width),
        "area_ratio": None if not new_width or old_width <= 0 else float(new_width / old_width),
        "old_area": float(old_width * height),
        "new_area": None if new_width is None else float(new_width * height),
        "action": action,
        "field_box": int(bool(field_flag)),
        "class_pt": None if c_em is None else float(c_em)*float(slot['font_size']),
        "cap_pt": float(room),
        "reason": "",
        "legacy_room_origin": bool(slot.get("_legacy_room_origin",False)),
    }


def _text_under(page, line_height):
    boxes = [fitz.Rect(*slot["rect"]) for slot in detect_page(page, line_height, include_image=False)]
    if not boxes:
        return 0
    count = 0
    raw = page.get_text("rawdict", flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES) or {}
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
                    for box in boxes:
                        inter = crect & box
                        if inter.get_area() / crect.get_area() > 0.2:
                            count += 1
                            break
    return count


class SavedFixError(RuntimeError):
    """A repair failed validation and was not published."""

    def __init__(self, check, totals):
        self.check = check
        self.totals = dict(totals)
        super().__init__(f"saved fix failed {check}; output not published")


def fix_pdf(src, dest, policy, c_em=None, field_pt=None, pages=None, include_image=True, details=None, legacy_room_origin=False, check_outside=False, index_file=None):
    dest = Path(dest)
    doc = fitz.open(src)
    totals = {
        "n_slots": 0,
        "fixed_inplace": 0,
        "relaid_out": 0,
        "needs_source_fix": 0,
        "field_box": 0,
        "relayout_match": 0,
        "relayout_mismatch": 0,
        "text_under_box": 0,
    }
    original=fitz.open(src) if check_outside else None
    tmp = dest.with_suffix(".pdf.tmp")
    published = False
    try:
        wanted = None if pages is None else set(pages)
        page_details = []
        checked_pages = []
        for index, page in enumerate(doc):
            if wanted is not None and index not in wanted:
                continue
            checked_pages.append(index)
            before = len(page_details)
            counts = fix_page(
                page, policy, c_em=c_em, field_pt=field_pt, include_image=include_image,
                details=page_details, legacy_room_origin=legacy_room_origin
            )
            for item in page_details[before:]:
                item["page"] = index
                if details is not None:
                    details.append(item)
            for key in totals:
                totals[key] += counts[key]
        dest.parent.mkdir(parents=True, exist_ok=True)
        # Retain the existing saved-file round trip and garbage-collection mode.
        meta = dict(doc.metadata)
        meta["keywords"] = (meta.get("keywords") or "") + "; rwaudit_legacy_room_origin=" + str(bool(legacy_room_origin)).lower()
        doc.set_metadata(meta)
        doc.save(tmp, deflate=True, garbage=1, clean=False)
        doc.close()
        from rwaudit.observe import anchor_boxes
        with fitz.open(tmp) as saved:
            clear_drawings()
            for item in page_details:
                if item['action'] not in ('fixed_inplace', 'relaid_out'):
                    continue
                hits = anchor_boxes(saved[int(item['page'])], item['page_rect'])
                if len(hits) != 1 or abs(fitz.Rect(hits[0]['rect']).width - item['new_width_pt']) > .02:
                    raise SavedFixError('single_box', totals)
            if totals['relayout_mismatch']:
                raise SavedFixError('relayout_mismatch', totals)
            if totals['text_under_box']:
                raise SavedFixError('text_under_box', totals)
            # Check reopened content as well as the existing in-memory count.
            totals['saved_text_under_box'] = sum(
                _text_under(saved[index], median_line_height(saved[index]))
                for index in checked_pages
            )
            if totals['saved_text_under_box']:
                raise SavedFixError('saved_text_under_box', totals)
            if check_outside:
                from rwaudit.verify import compare_outside
                totals['outside_bars'] = compare_outside(original, saved, page_details)
        if index_file is not None:
            from rwaudit.verify import main_verify
            checked = main_verify(tmp, Path(index_file))
            totals['verify_failures'] = checked['n_leaks']
            totals['verify_checked'] = checked['n_checked']
            if checked['n_leaks']:
                raise SavedFixError('inserted_name', totals)
        totals['legacy_room_origin'] = bool(legacy_room_origin)
        tmp.replace(dest)
        published = True
    finally:
        if not doc.is_closed:
            doc.close()
        if original is not None and not original.is_closed:
            original.close()
        if not published:
            tmp.unlink(missing_ok=True)
    print(
        f"fixed_inplace {totals['fixed_inplace']} relaid_out {totals['relaid_out']} "
        f"needs_source_fix {totals['needs_source_fix']} field_box {totals['field_box']} "
        f"relayout match {totals['relayout_match']} mismatch {totals['relayout_mismatch']}"
    )
    return totals
