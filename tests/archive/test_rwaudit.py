"""Ten synthetic PDFs, plus the Stirling padding-width check. No name strings are printed."""
from __future__ import annotations

import io
import json
import random
import sys
import urllib.request
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rwaudit.context import annotate
from rwaudit.detect import detect_page, vector_boxes
from rwaudit.fix import fix_pdf
from rwaudit.fonts import AdvanceModel, model_path
from rwaudit.leak import assess, candidate_has_index, prior_table
from rwaudit.stirling_width import formula_height, formula_width, record
from rwaudit.textlayer import median_line_height
from rwaudit.verify import count_leaks
from rwaudit.__main__ import scan
from rwaudit.detect import clear_drawings
from rwaudit.observe import anchor_boxes, observe
from rwaudit.score import rank_bin_attack, rank_attack

OUT = ROOT / "data_raw" / "partA"
RESULTS = ROOT / "results"
STIRLING = "http://127.0.0.1:8088"
REDACTOR = ROOT / "data_raw" / "tools" / "pdf-redactor" / "pdf_redactor.py"
SEED = 20261212

CARRIERS = ("file", "surname", "see", "today", "notes", "record", "later")
FONTS = {
    "Arial/Helvetica": ("LiberationSans-Regular.ttf", "LiberationSans"),
    "Times/Times New Roman": ("LiberationSerif-Regular.ttf", "LiberationSerif"),
    "Courier/Courier New": ("LiberationMono-Regular.ttf", "LiberationMono"),
}


def fail(message):
    raise AssertionError(message)


def choose_indexes(names, n):
    rng = random.Random(SEED)
    order = list(range(len(names)))
    rng.shuffle(order)
    chosen = []
    for index in order:
        name = names[index]
        if not (3 <= len(name) <= 14):
            continue
        low = name.lower()
        if any(low == word or low in word or word in low for word in CARRIERS):
            continue
        chosen.append(index)
        if len(chosen) == n:
            return chosen
    fail(f"only {len(chosen)} usable indexes")


def exact_hits(page, name):
    hits = []
    for rect in page.search_for(name):
        chars = []
        raw = page.get_text("rawdict") or {}
        for block in raw.get("blocks", []):
            if block.get("type", 0) != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    for char in span.get("chars") or []:
                        crect = fitz.Rect(char["bbox"])
                        if (crect & rect).get_area() > 0.8 * max(crect.get_area(), 1e-6):
                            chars.append(char.get("c") or "")
        if "".join(chars) == name:
            hits.append(rect)
    return hits


def layout(page, parts, fontfile, fontname, size=12):
    model = AdvanceModel(fontfile)
    space = model.width(" ", size)
    x = 72.0
    y = 140.0
    placed = []
    for index, part in enumerate(parts):
        page.insert_text((x, y), part, fontsize=size, fontfile=str(fontfile), fontname=fontname)
        width = model.width(part, size)
        placed.append((x, x + width))
        x += width
        if index != len(parts) - 1:
            x += space
    return placed


def new_page():
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    return doc, page


def save(doc, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path, deflate=False, garbage=0)
    doc.close()


def redact_pymupdf(src, dest, name):
    doc = fitz.open(src)
    page = doc[0]
    hits = exact_hits(page, name)
    if len(hits) != 1:
        doc.close()
        fail(f"pymupdf hit count {len(hits)}")
    page.add_redact_annot(hits[0], fill=(0, 0, 0))
    page.apply_redactions(images=0, graphics=0, text=0)
    save(doc, dest)


def redact_pdfredactor(src, dest, name):
    import importlib.util
    import re

    spec = importlib.util.spec_from_file_location("pdf_redactor", REDACTOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    options = module.RedactorOptions()
    options.content_filters = [(re.compile(re.escape(name)), lambda _match: "XXXXX")]
    options.input_stream = io.BytesIO(Path(src).read_bytes())
    options.output_stream = io.BytesIO()
    module.redactor(options)
    Path(dest).write_bytes(options.output_stream.getvalue())


def stirling_up():
    try:
        with urllib.request.urlopen(STIRLING + "/api/v1/info/status", timeout=5) as response:
            return response.status == 200
    except Exception:
        return False


def redact_stirling(src, dest, name, padding):
    import requests

    data = {
        "listOfText": name,
        "useRegex": "false",
        "wholeWordSearch": "true",
        "redactColor": "#000000",
        "customPadding": str(padding),
        "convertPDFToImage": "false",
    }
    with open(src, "rb") as handle:
        response = requests.post(
            STIRLING + "/api/v1/security/auto-redact",
            files={"fileInput": ("in.pdf", handle, "application/pdf")},
            data=data,
            timeout=180,
        )
    if response.status_code != 200 or not response.content.startswith(b"%PDF"):
        fail(f"stirling status {response.status_code}")
    Path(dest).write_bytes(response.content)


def parts_for(kind, name):
    if kind == "T1":
        return ["File 1001", name], 1
    if kind == "T2":
        return ["Surname:", name], 1
    if kind == "T3":
        return ["See", name, "today."], 1
    fail("kind")


def build_source(path, kind, name, family):
    filename, fontname = FONTS[family]
    fontfile = ROOT / "data_raw" / "fonts" / filename
    doc, page = new_page()
    parts, name_at = parts_for(kind, name)
    placed = layout(page, parts, fontfile, fontname)
    save(doc, path)
    return fontfile, placed[name_at]


def first_of_type(page, kind, slot_type=None):
    line_height = median_line_height(page)
    slots = annotate(page, detect_page(page, line_height, include_gaps=True), line_height)
    chosen = [slot for slot in slots if slot["kind"] == kind or kind is None]
    if slot_type is not None:
        typed = [slot for slot in chosen if slot["slot_type"] == slot_type]
        if typed:
            chosen = typed
    if not chosen:
        return slots, None
    chosen.sort(key=lambda slot: slot["rect"][2] - slot["rect"][0], reverse=True)
    return slots, chosen[0]


def test_formula():
    if formula_width(40.0, True) != 36.0:
        fail("width factor")
    if formula_width(40.0, False) != 40.0:
        fail("width identity")
    if formula_height(10.0, 0.0) == formula_height(10.0, 3.0):
        fail("padding did not change height")
    info = record()
    if info["padding_added_lines"] != [164, 165, 166] or info["width_applied_lines"] != [172, 173]:
        fail("source lines")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "stirling_width_source.json").write_text(json.dumps(info, indent=1) + "\n")


def test_channels():
    font = model_path("Arial/Helvetica")
    exact = assess(font, 12, 40, "T1", model="exact")
    field = assess(font, 12, 100, "T1", model="field", field_pt=100)
    both = assess(font, 12, 80, "T3", g2_width_pt=40, model="class", c_em=0.5, slack_pt=200)
    if exact["g1"]["bits"] <= 1:
        fail(f"exact bits {exact['g1']['bits']}")
    if abs(exact["g1"]["bits"] - exact["g1"]["expected_pointwise"]) > 1e-6:
        fail("pointwise")
    if field["g1"]["bits"] > 1e-6:
        fail(f"field bits {field['g1']['bits']}")
    if not (both["g2"]["bits"] > both["g1"]["bits"]):
        fail(f"g2 {both['g2']['bits']} g1 {both['g1']['bits']}")
    if not (0 <= exact["g1"]["share_lt_10"] <= 1):
        fail("share")


def test_box_replacement():
    """Nested duplicate old paths must be removed, including their stroke extents."""
    rect = fitz.Rect(72,100,102,112)
    source=OUT/'replacement_src.pdf'
    doc,page=new_page()
    page.insert_text((20,110),'File:',fontsize=12)
    page.draw_rect(rect,color=(0,0,0),fill=(0,0,0),width=1)
    page.draw_rect(rect,color=(0,0,0),fill=(0,0,0),width=2)
    page.draw_line((30,83),(200,83),color=(0,0,0),width=.6)
    save(doc,source)
    for label,policy,c_em,field,width in [('class','class',2,None,48),('same','class',.5,None,30),('field','field',None,72,72)]:
        target=OUT/f'replacement_{label}.pdf'
        totals=fix_pdf(source,target,policy,c_em=c_em,field_pt=field,include_image=False)
        if totals['fixed_inplace']!=1:fail('replacement action count')
        doc=fitz.open(target);page=doc[0];clear_drawings();boxes=anchor_boxes(page,rect)
        if len(boxes)!=1:fail(f'replacement {label} box count {len(boxes)}')
        if abs(fitz.Rect(boxes[0]['rect']).width-width)>.01:fail('replacement width')
        if not any(abs(x['rect'].y0-83)<.01 and x['rect'].width>160 for x in page.get_drawings()):fail('unrelated rule removed')
        doc.close()


def test_worst_reader_and_bins():
    import numpy as np
    doc,page=new_page();anchor=fitz.Rect(72,100,82,112)
    page.draw_rect(fitz.Rect(72,100,86,112),fill=(0,0,0),width=0)
    page.draw_rect(fitz.Rect(72,100,272,112),fill=(0,0,0),width=0)
    clear_drawings()
    if observe(page,anchor,110)['width']!=14:fail('reader did not choose inner box')
    if observe(page,anchor,110,box_reader='widest')['width']!=200:fail('wide field lost through IoU filter')
    doc.close()
    widths=np.array([13.,17.,23.,24.,25.,30.]);prior=np.array([.4,.2,.1,.1,.1,.1]);allowed=np.ones(6,dtype=bool)
    rng=lambda:np.random.default_rng(SEED)
    exact=rank_attack(widths,prior,allowed,24,0,rng())
    aware=rank_bin_attack(widths,prior,allowed,24,0,rng(),class_pt=12,cap_pt=100)
    capped=rank_bin_attack(widths,prior,allowed,20,0,rng(),class_pt=12,cap_pt=20)
    field=rank_bin_attack(widths,prior,allowed,20,0,rng(),cap_pt=20)
    if exact['truth_in_set'] or aware['n']!=4 or not aware['top1']:fail('class inverse mapping')
    if capped['n']!=2 or field['n']!=2:fail('capped/field candidate feasibility')
    residual=rank_bin_attack(widths,prior,allowed,47,0,rng(),cap_pt=47,
                             context_span_pt=60,cap_depends_on_span=True)
    capped_residual=rank_bin_attack(widths,prior,allowed,35,4,rng(),class_pt=12,cap_pt=35,
                                    context_span_pt=60,cap_depends_on_span=True)
    if residual['n']!=1 or not residual['top1'] or capped_residual['n']!=1 or not capped_residual['top1']:
        fail('remaining-room mapping was held at the true-name cap')


def test_inherited_miter_and_compound():
    source=OUT/'inherited_src.pdf';target=OUT/'inherited_fixed.pdf'
    rect=fitz.Rect(72,100,102,112);doc,page=new_page()
    page.insert_text((20,110),'File:',fontsize=12)
    shape=page.new_shape()
    shape.draw_rect((30,30,200,35));shape.draw_rect((30,160,200,165))
    shape.finish(color=None,fill=(0,0,0));shape.commit()
    first=page.get_contents()[0]
    doc.update_stream(first,b'1000 M\n'+doc.xref_stream(first))
    page.add_redact_annot(rect,fill=(0,0,0));page.apply_redactions(images=0,graphics=0,text=0)
    clear_drawings()
    if len(anchor_boxes(page,rect))!=1:fail('compound bbox counted as a painted box')
    save(doc,source)
    fix_pdf(source,target,'class',c_em=2,include_image=False)
    doc=fitz.open(target);page=doc[0];clear_drawings();hits=anchor_boxes(page,rect)
    if len(hits)!=1 or abs(fitz.Rect(hits[0]['rect']).width-48)>.01:fail('inherited miter left old rectangle')
    # Both real rectangles belonging to the unrelated compound drawing survive.
    rects=[fitz.Rect(item[1]) for drawing in page.get_drawings() for item in drawing['items'] if item[0]=='re']
    if not all(any(abs(b.y0-y)<.01 and abs(b.width-170)<.01 for b in rects) for y in (30,160)):
        fail('unrelated compound graphic changed')
    doc.close()


def test_overlapping_fix_refusal():
    source=OUT/'overlap_src.pdf';target=OUT/'overlap_fixed.pdf'
    doc,page=new_page();page.insert_text((20,110),'File:',fontsize=12)
    anchors=[fitz.Rect(72,100,102,112),fitz.Rect(110,100,120,112)]
    for rect in anchors:page.draw_rect(rect,fill=(0,0,0),width=1)
    save(doc,source)
    totals=fix_pdf(source,target,'class',c_em=2,include_image=False)
    if totals['needs_source_fix']!=1 or totals['fixed_inplace']!=1:fail('overlapping proposals were not refused')
    doc=fitz.open(target);page=doc[0];clear_drawings()
    if any(len(anchor_boxes(page,rect))!=1 for rect in anchors):fail('overlap produced nested bars')
    doc.close()


def build_fixtures(names):
    indexes = choose_indexes(names, 10)
    plan = [
        ("t1_arial_pymupdf", "T1", "Arial/Helvetica", "pymupdf"),
        ("t2_times_pymupdf", "T2", "Times/Times New Roman", "pymupdf"),
        ("t3_courier_pymupdf", "T3", "Courier/Courier New", "pymupdf"),
        ("t1_times_stirling", "T1", "Times/Times New Roman", "stirling"),
        ("t2_courier_stirling", "T2", "Courier/Courier New", "stirling"),
        ("t3_arial_pymupdf", "T3", "Arial/Helvetica", "pymupdf"),
        ("t1_courier_pdfredactor", "T1", "Courier/Courier New", "pdfredactor"),
        ("t2_arial_pdfredactor", "T2", "Arial/Helvetica", "pdfredactor"),
        ("t3_times_pdfredactor", "T3", "Times/Times New Roman", "pdfredactor"),
        ("t3_arial_gap", "T3", "Arial/Helvetica", "gap"),
    ]
    meta = []
    for (stem, kind, family, tool), index in zip(plan, indexes):
        name = names[index]
        source = OUT / f"{stem}_src.pdf"
        dest = OUT / f"{stem}.pdf"
        fontfile, (_x0, x1) = build_source(source, kind, name, family)
        model_width = AdvanceModel(fontfile).width(name, 12)
        if tool == "pymupdf":
            redact_pymupdf(source, dest, name)
        elif tool == "pdfredactor":
            redact_pdfredactor(source, dest, name)
        elif tool == "stirling":
            redact_stirling(source, dest, name, 0)
        elif tool == "gap":
            doc = fitz.open(source)
            page = doc[0]
            hits = exact_hits(page, name)
            if len(hits) != 1:
                doc.close()
                fail(f"gap hit count {len(hits)}")
            page.add_redact_annot(hits[0], fill=(1, 1, 1))
            page.apply_redactions(images=0, graphics=0, text=0)
            save(doc, dest)
        else:
            fail("tool")
        meta.append(
            {
                "stem": stem,
                "kind": kind,
                "family": family,
                "tool": tool,
                "name_index": index,
                "model_width_pt": model_width,
                "pdf": str(dest),
            }
        )
    (OUT / "inserted_index.json").write_text(json.dumps(meta, indent=1) + "\n")
    return meta


def test_fixtures(meta):
    for item in meta:
        doc = fitz.open(item["pdf"])
        page = doc[0]
        slots, slot = first_of_type(page, None, item["kind"])
        if item["tool"] == "pdfredactor":
            gaps = [row for row in slots if row["kind"] == "gap"]
            doc.close()
            if item["kind"] == "T3" and not gaps:
                fail(f"{item['stem']} no gap")
            leaks = count_leaks(item["pdf"], [item["name_index"]])
            if leaks["n_leaks"] != 0:
                fail(f"{item['stem']} leaks {leaks['n_leaks']}")
            continue
        if item["tool"] == "stirling" and slot is None:
            bare = vector_boxes(page, None)
            doc.close()
            if not bare:
                fail(f"{item['stem']} no box")
            continue
        if slot is None:
            doc.close()
            fail(f"{item['stem']} slots {len(slots)} missing {item['kind']}")
        if item["tool"] in ("pymupdf", "stirling") and slot["kind"] == "gap":
            doc.close()
            fail(f"{item['stem']} saw a gap")
        if item["tool"] == "gap" and slot["kind"] != "gap":
            doc.close()
            fail(f"{item['stem']} kind {slot['kind']}")
        if slot["font_family"] != item["family"]:
            doc.close()
            fail(f"{item['stem']} family {slot['font_family']}")
        if slot["slot_type"] != item["kind"]:
            doc.close()
            fail(f"{item['stem']} type {slot['slot_type']}")
        width = slot["rect"][2] - slot["rect"][0]
        font = model_path(item["family"])
        if item["tool"] == "pymupdf":
            if abs(width - item["model_width_pt"]) > 1.0:
                doc.close()
                fail(f"{item['stem']} width delta {abs(width - item['model_width_pt']):.4f}")
            if not candidate_has_index(font, slot["font_size"], width, item["name_index"], tol=1.0):
                doc.close()
                fail(f"{item['stem']} index outside 1pt")
        if item["tool"] == "gap":
            if width < 3:
                doc.close()
                fail(f"{item['stem']} gap width {width:.4f}")
        doc.close()
        leaks = count_leaks(item["pdf"], [item["name_index"]])
        if leaks["n_leaks"] != 0:
            fail(f"{item['stem']} leaks {leaks['n_leaks']}")


def test_scan_and_fix(meta):
    sample = next(item for item in meta if item["stem"] == "t3_arial_pymupdf")
    report = OUT / "scan_t3.json"
    scan(sample["pdf"], report, "exact", None, None)
    text = report.read_text()
    names, _prior = prior_table()
    secret = names[sample["name_index"]]
    if secret in text:
        fail("scan report contains an inserted string")
    payload = json.loads(text)
    if payload["n_slots"] < 1:
        fail("scan empty")
    fixed = OUT / "t3_arial_fixed.pdf"
    totals = fix_pdf(sample["pdf"], fixed, "class", c_em=0.5)
    if totals["relaid_out"] < 1:
        fail(f"relayout count {totals['relaid_out']}")
    if totals["relayout_mismatch"] != 0:
        fail(f"mismatch {totals['relayout_mismatch']}")
    if totals["text_under_box"] != 0:
        fail(f"text under box {totals['text_under_box']}")
    leaks = count_leaks(fixed, [sample["name_index"]])
    if leaks["n_leaks"] != 0:
        fail(f"fix leaks {leaks['n_leaks']}")

    field_src = next(item for item in meta if item["stem"] == "t2_times_pymupdf")
    field_out = OUT / "t2_times_field.pdf"
    field_totals = fix_pdf(field_src["pdf"], field_out, "field", field_pt=72)
    if field_totals["fixed_inplace"] < 1:
        fail(f"field inplace {field_totals['fixed_inplace']}")
    if field_totals["text_under_box"] != 0:
        fail(f"field text under {field_totals['text_under_box']}")

    tight = OUT / "t3_arial_tight_src.pdf"
    doc = fitz.open(sample["pdf"])
    page = doc[0]
    _slots, slot = first_of_type(page, None, "T3")
    if slot is None:
        doc.close()
        fail("tight source missing")
    rule_x = slot["rect"][2] + 8
    page.draw_line((rule_x, 80), (rule_x, 200), color=(0, 0, 0), width=0.6)
    save(doc, tight)
    tight_out = OUT / "t3_arial_tight.pdf"
    tight_totals = fix_pdf(tight, tight_out, "class", c_em=2.0)
    if tight_totals["needs_source_fix"] < 1:
        fail(f"needs_source_fix {tight_totals['needs_source_fix']}")


def widest_vector(path):
    doc = fitz.open(path)
    page = doc[0]
    boxes = vector_boxes(page, None)
    doc.close()
    if not boxes:
        return None
    widths = [box["rect"][2] - box["rect"][0] for box in boxes]
    return max(widths)


def test_stirling_padding(names):
    if not stirling_up():
        fail("stirling down")
    index = choose_indexes(names, 1)[0]
    name = names[index]
    source = OUT / "stirling_pad_src.pdf"
    fontfile, _placed = build_source(source, "T3", name, "Arial/Helvetica")
    text_width = AdvanceModel(fontfile).width(name, 12)
    pad0 = OUT / "stirling_pad0.pdf"
    pad3 = OUT / "stirling_pad3.pdf"
    redact_stirling(source, pad0, name, 0)
    redact_stirling(source, pad3, name, 3)
    w0 = widest_vector(pad0)
    w3 = widest_vector(pad3)
    if w0 is None or w3 is None:
        fail("stirling box missing")
    diff = abs(w0 - w3)
    if diff > 0.05:
        fail(f"pad width diff {diff:.4f}")
    ratio = w0 / text_width if text_width else None
    line = f"pad0_pt,{w0:.6f}\npad3_pt,{w3:.6f}\nabs_diff_pt,{diff:.6f}\ntext_width_pt,{text_width:.6f}\nratio,{ratio:.6f}\n"
    (RESULTS / "rw_partA_stirling.csv").write_text(line)
    meta_path = OUT / "inserted_index.json"
    meta = json.loads(meta_path.read_text()) if meta_path.is_file() else []
    meta.append({"stem": "stirling_pad", "name_index": index, "tool": "stirling"})
    meta_path.write_text(json.dumps(meta, indent=1) + "\n")


def test_gap_leak(meta):
    item = next(row for row in meta if row["tool"] == "gap")
    doc = fitz.open(item["pdf"])
    page = doc[0]
    _slots, slot = first_of_type(page, "gap", None)
    doc.close()
    if slot is None:
        fail("gap slot missing")
    width = slot["rect"][2] - slot["rect"][0]
    font = model_path(item["family"])
    metrics = assess(font, 12, width, "T3", g2_width_pt=width, model="exact")
    if metrics["g1"]["n_candidates"] < 1:
        fail("gap candidates 0")
    if not (metrics["g1"]["bits"] >= 0):
        fail("gap bits")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names, _prior = prior_table()
    steps = []

    def run(label, fn):
        try:
            fn()
        except Exception as exc:
            steps.append((label, f"fail {exc.__class__.__name__}: {exc}"))
            print(f"failed {label} {exc.__class__.__name__}: {exc}")
            return
        steps.append((label, "pass"))
        print(f"PASS {label}")

    run("formula", test_formula)
    run("channels", test_channels)
    run('box_replacement', test_box_replacement)
    run('worst_reader_bins', test_worst_reader_and_bins)
    run('inherited_miter_compound', test_inherited_miter_and_compound)
    run('overlapping_fix_refusal', test_overlapping_fix_refusal)
    meta = {"rows": None}

    def build():
        meta["rows"] = build_fixtures(names)

    run("fixtures", build)
    if meta["rows"] is not None:
        run("slot_types", lambda: test_fixtures(meta["rows"]))
        run("scan_fix", lambda: test_scan_and_fix(meta["rows"]))
        run("gap_leak", lambda: test_gap_leak(meta["rows"]))
    run("stirling_padding", lambda: test_stirling_padding(names))
    RESULTS.mkdir(parents=True, exist_ok=True)
    lines = ["test,status"]
    for label, status in steps:
        safe = status.replace(",", ";")
        lines.append(f"{label},{safe}")
    (RESULTS / "rw_partA_tests.csv").write_text("\n".join(lines) + "\n")
    failed = [label for label, status in steps if status != "pass"]
    print(f"passed {len(steps) - len(failed)} failed {len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
