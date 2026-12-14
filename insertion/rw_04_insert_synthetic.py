"""Replace sampled tokens with census surnames. Strings stay in memory and in data_raw/."""
from __future__ import annotations

import csv
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import fitz
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import rwlib
from rwaudit.context import _style
from rwaudit.fonts import AdvanceModel, family_of, model_path
from rwaudit.leak import name_widths, prior_table
from rwaudit.textlayer import page_words

OUT = rwlib.DATA / "thread0_work"
MODELS = {}


def model_for(path):
    cached = MODELS.get(str(path))
    if cached is None:
        cached = AdvanceModel(path)
        MODELS[str(path)] = cached
    return cached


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


def exact_hits(page, name):
    """One rawdict pass. Returns glyph bounds of each exact char run equal to name."""
    raw = page.get_text("rawdict", flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES) or {}
    hits = []
    for block in raw.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            chars = []
            for span in line.get("spans", []):
                chars.extend(span.get("chars") or [])
            text = "".join(char.get("c") or "" for char in chars)
            start = 0
            while True:
                index = text.find(name, start)
                if index < 0:
                    break
                group = chars[index:index + len(name)]
                if len(group) == len(name):
                    boxes = [fitz.Rect(char["bbox"]) for char in group]
                    hits.append(fitz.Rect(
                        min(box.x0 for box in boxes),
                        min(box.y0 for box in boxes),
                        max(box.x1 for box in boxes),
                        max(box.y1 for box in boxes),
                    ))
                start = index + max(1, len(name))
    return hits


def read_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def draw_name(rng, widths, prior, allowed):
    idx = np.flatnonzero(allowed & np.isfinite(widths))
    if idx.size == 0:
        return None
    weight = prior[idx]
    weight = weight / weight.sum()
    return int(rng.choice(idx, p=weight))


def place(page, row, names, prior, *, fit_rule=True, seed_offset=0, safe_remove=False):
    words = page_words(page)
    target = (float(row["x0"]), float(row["y0"]), float(row["x1"]), float(row["y1"]))
    word = None
    best = 0.0
    for item in words:
        score = iou(target, (item.x0, item.y0, item.x1, item.y1))
        if score > best:
            best, word = score, item
    if word is None or best < 0.5:
        return "missing_word", None
    line = [
        item
        for item in words
        if abs(item.baseline - word.baseline) <= 0.3 * max(word.size, 8)
    ]
    line.sort(key=lambda item: item.x0)
    following = [item for item in line if item.x0 >= word.x1 - 0.4]
    fontfile = model_path(row["font_family"], row["font_style"])
    if fontfile is None:
        return "missing_font", None
    size = float(row["font_size"])
    widths, space = name_widths(fontfile, size)
    if space is None:
        return "missing_font", None
    restricted = fit_rule and row["slot_type"] in ("T1", "T2")
    room = float(row["room_pt"])
    allowed = np.ones(len(names), dtype=bool)
    if restricted:
        allowed = widths <= room + 0.05
    rng = np.random.default_rng(rwlib.SEED + seed_offset + int(row["doc_index"]) * 10007 + int(float(row["x0"]) * 10))
    chosen = None
    name_w = None
    for _ in range(5 if row['slot_type']=='T3' else 1):
        index = draw_name(rng, widths, prior, allowed)
        if index is None:
            return "no_fit", None
        width = float(widths[index])
        if row["slot_type"] == "T3" and following:
            anchor = word.x0 + width + space
            last = following[-1]
            last_font = model_path(family_of(last.font) or row["font_family"], _style(last.font))
            last_w = last.width
            if last_font is not None:
                last_model = model_for(last_font).width(last.text, last.size)
                if last_model is not None:
                    last_w = last_model
            end = anchor + (last.x0 - following[0].x0) + last_w
            if end > page.rect.x1 - 72.0 + 0.5:
                allowed[index] = False
                continue
        chosen = index
        name_w = width
        break
    if chosen is None:
        return "overflow", None
    if not fit_rule and word.x0+name_w>page.rect.x1:
        return 'off_page_unrestricted',None
    name = names[chosen]
    for item in [word, *following] if row["slot_type"] == "T3" else [word]:
        page.add_redact_annot(item.rect(), fill=(1, 1, 1))
    page.apply_redactions(images=0, graphics=1 if safe_remove else 0, text=0)
    if safe_remove and any(iou(target,tuple(hit))>.2 for hit in exact_hits(page,word.text)):
        return 'source_removal_failed',None
    page.insert_text(
        (word.x0, word.baseline),
        name,
        fontsize=size,
        fontfile=str(fontfile),
        fontname=fontfile.stem,
    )
    if row["slot_type"] == "T3" and following:
        anchor = word.x0 + name_w + space
        base = following[0].x0
        for item in following:
            item_font = model_path(family_of(item.font) or row["font_family"], _style(item.font))
            if item_font is None:
                item_font = fontfile
            page.insert_text(
                (anchor + (item.x0 - base), item.baseline),
                item.text,
                fontsize=item.size,
                fontfile=str(item_font),
                fontname=item_font.stem,
            )
    hits = exact_hits(page, name)
    if not hits:
        return "insert_miss", None
    hits.sort(key=lambda rect: abs(rect.x0 - word.x0) + abs(rect.y1 - word.baseline))
    rect = hits[0]
    return "ok", {
        "name_index": chosen,
        "model_width_pt": round(name_w, 4),
        "x0": round(rect.x0, 3),
        "y0": round(rect.y0, 3),
        "x1": round(rect.x1, 3),
        "y1": round(rect.y1, 3),
        "restricted": int(restricted),
        "overflow_nominal": int(name_w>room+.05),
    }


def main():
    names, prior = prior_table()
    rows = read_rows(OUT / "candidates.csv")
    with (OUT / "docs.csv").open(newline="") as handle:
        members = {int(row["doc_index"]): row["member"] for row in csv.DictReader(handle)}
    by_doc = defaultdict(list)
    for row in rows:
        by_doc[int(row["doc_index"])].append(row)
    kept = []
    skips = defaultdict(int)
    archive = zipfile.ZipFile(rwlib.THREAD0)
    for n_done, doc_index in enumerate(sorted(by_doc)):
        doc = fitz.open(stream=archive.read(members[doc_index]), filetype="pdf")
        for row in by_doc[doc_index]:
            status, info = place(doc[int(row["page"])], row, names, prior)
            if info is None:
                skips[status] += 1
                continue
            kept.append({**row, **info, "doc_index": doc_index})
        dest = OUT / "docs" / str(doc_index) / "inserted.pdf"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if any(int(item["doc_index"]) == doc_index for item in kept):
            doc.save(dest)
        doc.close()
        if n_done % 25 == 0:
            print(f"inserted_docs {n_done + 1} slots {len(kept)}", flush=True)
    archive.close()
    fields = [
        "doc_index", "page", "x0", "y0", "x1", "y1", "baseline", "font_size",
        "font_family", "font_style", "neighbour_family", "neighbour_style",
        "slot_type", "room_pt", "restricted", "name_index", "model_width_pt",
    ]
    with (OUT / "groundtruth.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(kept)
    with (OUT / "skips.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["reason", "n"])
        for key, value in sorted(skips.items()):
            writer.writerow([key, value])
    print(f"kept {len(kept)} skip {sum(skips.values())} " + " ".join(f"{k} {v}" for k, v in sorted(skips.items())))


if __name__ == "__main__":
    main()
