"""Sample candidate slots from GovDocs1 thread 0. Geometry only; no token text is stored."""
from __future__ import annotations

import csv
import random
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import rwlib
from rwaudit.context import _classify, _style
from rwaudit.fonts import family_of
from rwaudit.textlayer import median_line_height, overlaps_rect, page_words

KEEP = ("Arial/Helvetica", "Times/Times New Roman", "Courier/Courier New")
SEED = rwlib.SEED
OUT = rwlib.DATA / "thread0_work"
MIN_WORDS = 50


def require_gate():
    import subprocess

    gate = rwlib.REPO / "experiments" / "v3" / "_import" / "scripts" / "gate_2010.py"
    proc = subprocess.run([sys.executable, str(gate)], cwd="/tmp", capture_output=True, text=True)
    line = (proc.stdout or "").strip().splitlines()
    text = line[-1] if line else ""
    print(text)
    if proc.returncode != 0 or "6.65431120912241" not in text or "5.281303013132832" not in text:
        raise SystemExit("gate failed")


def rules_of(page):
    vertical, horizontal = [], []
    for drawing in page.get_drawings():
        rect = drawing.get("rect")
        if rect is None:
            continue
        if rect.width <= 2.0 and rect.height >= 8.0:
            vertical.append(float(rect.x0))
        if rect.height <= 2.0 and rect.width >= 8.0:
            horizontal.append(float(rect.y0))
    return vertical, horizontal


def column_right(vertical, page, x1):
    rights = [x for x in vertical if x > x1 + 1.0]
    if rights:
        return min(rights)
    return float(page.rect.x1) - 72.0


def in_cell(vertical, horizontal, rect, line_height):
    x0, y0, x1, y1 = rect
    left = [x for x in vertical if x < x0 - 1.0]
    right = [x for x in vertical if x > x1 + 1.0]
    above = [y for y in horizontal if y < y0]
    below = [y for y in horizontal if y > y1]
    if not (left and right and above and below):
        return False
    return (min(right) - max(left) < 400.0) and (min(below) - max(above) < 4.0 * line_height)


def title_token(text):
    return (
        3 <= len(text) <= 14
        and text.isalpha()
        and text[0].isupper()
        and text[1:].islower()
    )


def page_candidates(page, page_index):
    if len(page.get_text("words") or []) < MIN_WORDS:
        return []
    line_height = median_line_height(page)
    words = page_words(page)
    if not words:
        return []
    vertical, horizontal = rules_of(page)
    from rwaudit.detect import vector_boxes

    boxes = [slot["rect"] for slot in vector_boxes(page, line_height)]
    words = [word for word in words if not any(overlaps_rect(word, box) for box in boxes)]
    lines = []
    for word in sorted(words, key=lambda item: (item.baseline, item.x0)):
        if lines and abs(word.baseline - lines[-1][0].baseline) <= 0.3 * line_height:
            lines[-1].append(word)
        else:
            lines.append([word])
    found = []
    for line in lines:
        line.sort(key=lambda item: item.x0)
        for index, word in enumerate(line):
            if not (8.0 <= word.size <= 14.0) or not title_token(word.text):
                continue
            family = family_of(word.font)
            if family not in KEEP:
                continue
            prev = line[index - 1] if index else None
            nxt = line[index + 1] if index + 1 < len(line) else None
            gap = None if nxt is None else nxt.x0 - word.x1
            rect = (word.x0, word.y0, word.x1, word.y1)
            kind = _classify(prev, gap, in_cell(vertical, horizontal, rect, line_height), word.size)
            obstacle = nxt.x0 if nxt is not None else column_right(vertical, page, word.x1)
            room = obstacle - word.x0
            neighbour = prev if prev is not None else nxt
            nfamily = family_of(neighbour.font) if neighbour is not None else family
            nstyle = _style(neighbour.font) if neighbour is not None else _style(word.font)
            found.append(
                {
                    "page": page_index,
                    "x0": round(word.x0, 3),
                    "y0": round(word.y0, 3),
                    "x1": round(word.x1, 3),
                    "y1": round(word.y1, 3),
                    "baseline": round(word.baseline, 3),
                    "font_size": round(word.size, 3),
                    "font_family": family,
                    "font_style": _style(word.font),
                    "neighbour_family": nfamily or family,
                    "neighbour_style": nstyle,
                    "slot_type": kind,
                    "room_pt": round(room, 3),
                    "line_key": round(word.baseline, 0),
                }
            )
    return found


def stratify(by_doc):
    rng = random.Random(SEED)
    docs = sorted(by_doc)
    rng.shuffle(docs)
    counts = {"T1": 0, "T2": 0, "T3": 0}
    chosen = []
    for doc_index in docs:
        groups = defaultdict(list)
        used_lines = set()
        for row in by_doc[doc_index]:
            groups[row["slot_type"]].append(row)
        for rows in groups.values():
            rng.shuffle(rows)
        for _ in range(3):
            available = [kind for kind, rows in groups.items() if rows]
            if not available:
                break
            available.sort(key=lambda kind: (counts[kind], rng.random()))
            row = None
            kind = None
            for candidate_kind in available:
                while groups[candidate_kind]:
                    candidate = groups[candidate_kind].pop()
                    key = (candidate["page"], candidate["line_key"])
                    if key in used_lines:
                        continue
                    row = candidate
                    kind = candidate_kind
                    used_lines.add(key)
                    break
                if row is not None:
                    break
            if row is None:
                break
            row["doc_index"] = doc_index
            chosen.append(row)
            counts[kind] += 1
    return chosen


def main():
    require_gate()
    OUT.mkdir(parents=True, exist_ok=True)
    by_doc = defaultdict(list)
    members = []
    opened = failed = 0
    with zipfile.ZipFile(rwlib.THREAD0) as archive:
        pdfs = sorted(name for name in archive.namelist() if name.lower().endswith(".pdf"))
        for doc_index, member in enumerate(pdfs):
            members.append((doc_index, member))
            try:
                doc = fitz.open(stream=archive.read(member), filetype="pdf")
            except Exception:
                failed += 1
                continue
            if doc.needs_pass or doc.is_encrypted:
                doc.close()
                failed += 1
                continue
            opened += 1
            try:
                for page_index, page in enumerate(doc):
                    if page.rotation not in (0, 360):
                        continue
                    by_doc[doc_index].extend(page_candidates(page, page_index))
            except Exception:
                failed += 1
            doc.close()
            if doc_index % 25 == 0:
                print(f"scanned {doc_index + 1} candidates {sum(len(v) for v in by_doc.values())}", flush=True)
    chosen = stratify(by_doc)
    fields = [
        "doc_index", "page", "x0", "y0", "x1", "y1", "baseline", "font_size",
        "font_family", "font_style", "neighbour_family", "neighbour_style",
        "slot_type", "room_pt", "line_key",
    ]
    with (OUT / "candidates.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(chosen)
    with (OUT / "docs.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["doc_index", "member"])
        writer.writerows(members)
    n_docs = len({row["doc_index"] for row in chosen})
    print(f"opened {opened} failed {failed} n_slots {len(chosen)} n_docs {n_docs}")
    for kind in ("T1", "T2", "T3"):
        n = sum(row["slot_type"] == kind for row in chosen)
        share = n / len(chosen) if chosen else 0
        print(f"{kind} {n} share {share:.4f}")


if __name__ == "__main__":
    main()
