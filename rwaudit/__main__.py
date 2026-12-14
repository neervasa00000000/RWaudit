"""Command line for rwaudit scan and rwaudit fix."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import fitz

from rwaudit.context import annotate
from rwaudit.detect import detect_page
from rwaudit.fix import SavedFixError, fix_pdf
from rwaudit.fonts import model_path
from rwaudit.leak import assess, space_width
from rwaudit.textlayer import median_line_height
from rwaudit.verify import main_verify


def _g2_width(slot, space):
    if slot["slot_type"] == "T3" and slot.get("next_x_pt") is not None and space:
        return float(slot["next_x_pt"] - slot["rect"][0] - space)
    return float(slot["rect"][2] - slot["rect"][0])


def _public(slot):
    rect = [round(v, 4) for v in slot["rect"]]
    return {
        "page": slot["page"],
        "kind": slot["kind"],
        "rect": rect,
        "slot_type": slot["slot_type"],
        "font_family": slot["font_family"],
        "font_size": slot["font_size"],
        "slack_right_pt": slot["slack_right_pt"],
        "g1": slot.get("g1"),
        "g2": slot.get("g2"),
    }


def scan(path, out, model, c_em, field_pt, include_gaps=False):
    doc = fitz.open(path)
    slots = []
    for page_index, page in enumerate(doc):
        line_height = median_line_height(page)
        found = annotate(page, detect_page(page, line_height, include_gaps=include_gaps), line_height)
        for slot in found:
            slot["page"] = page_index
            font = model_path(slot["font_family"], slot.get("font_style") or "Regular") if slot["font_family"] else None
            width = slot["rect"][2] - slot["rect"][0]
            if font is None:
                slot["g1"] = None
                slot["g2"] = None
            else:
                space = space_width(font, slot["font_size"])
                metrics = assess(
                    font,
                    slot["font_size"],
                    width,
                    slot["slot_type"],
                    g2_width_pt=_g2_width(slot, space),
                    model=model,
                    c_em=c_em,
                    field_pt=field_pt,
                    slack_pt=slot["slack_right_pt"],
                )
                slot["g1"] = metrics["g1"]
                slot["g2"] = metrics["g2"]
            slots.append(_public(slot))
    doc.close()
    payload = {"n_slots": len(slots), "slots": slots}
    Path(out).write_text(json.dumps(payload, indent=1) + "\n")
    print(f"slots {len(slots)}")
    return payload


def main(argv=None):
    parser = argparse.ArgumentParser(prog="rwaudit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    scan_p = sub.add_parser("scan")
    scan_p.add_argument("pdf")
    scan_p.add_argument("--names", required=True, choices=("census",))
    scan_p.add_argument("--out", required=True)
    scan_p.add_argument("--model", default="exact", choices=("exact", "class", "field"))
    scan_p.add_argument("--C-em", dest="c_em", type=float)
    scan_p.add_argument("--field-pt", dest="field_pt", type=float)
    scan_p.add_argument("--gaps", action="store_true", help="also treat a wide text gap as a slot")

    fix_p = sub.add_parser("fix")
    fix_p.add_argument("pdf")
    fix_p.add_argument("--policy", required=True, choices=("class", "field"))
    fix_p.add_argument("--C-em", dest="c_em", type=float)
    fix_p.add_argument("--field-pt", dest="field_pt", type=float)
    fix_p.add_argument("--out", required=True)
    fix_p.add_argument("--index-file", type=Path)
    fix_p.add_argument("--legacy-room-origin", action="store_true", help="old box-end room; default OFF")
    fix_p.add_argument("--check-outside", action="store_true", help="diagnostic outside-bar object comparison")

    verify_p = sub.add_parser("verify")
    verify_p.add_argument("pdf")
    verify_p.add_argument("--index-file", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.cmd == "scan":
        if args.names != "census":
            raise SystemExit("names must be census")
        scan(args.pdf, args.out, args.model, args.c_em, args.field_pt, include_gaps=args.gaps)
        return 0
    if args.cmd == "fix":
        try:
            totals = fix_pdf(args.pdf, Path(args.out), args.policy, c_em=args.c_em,
                             field_pt=args.field_pt, legacy_room_origin=args.legacy_room_origin,
                             check_outside=args.check_outside, index_file=args.index_file)
        except (SavedFixError, OSError, ValueError) as error:
            print(str(error), file=sys.stderr)
            return 1
        Path(args.out+".audit.json").write_text(json.dumps(totals,indent=2)+"\n")
        return 0
    if args.cmd == "verify":
        result = main_verify(args.pdf, args.index_file)
        return 0 if result["n_leaks"] == 0 else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
