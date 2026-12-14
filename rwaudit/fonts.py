"""Model fonts and advance widths. Name strings stay with the caller."""
from __future__ import annotations

import sys
from pathlib import Path

_REALWORLD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REALWORLD / "scripts"))
import rwlib  # noqa: E402

FAMILY_MODEL = {
    "Arial/Helvetica": "LiberationSans",
    "Times/Times New Roman": "LiberationSerif",
    "Courier/Courier New": "LiberationMono",
}


def family_of(base):
    folded = base.lower().replace(" ", "").replace("-", "").replace("_", "")
    if "calibri" in folded or "carlito" in folded:
        return "Calibri"
    if "cambria" in folded or "caladea" in folded:
        return "Cambria"
    if "liberationmono" in folded or "courier" in folded:
        return "Courier/Courier New"
    if "liberationserif" in folded or "times" in folded:
        return "Times/Times New Roman"
    if "liberationsans" in folded or "arial" in folded or "helvetica" in folded:
        return "Arial/Helvetica"
    return None


def model_path(family, style="Regular"):
    stem = FAMILY_MODEL.get(family)
    if not stem:
        return None
    path = rwlib.FONTS / f"{stem}-{style}.ttf"
    return path if path.is_file() else None


class AdvanceModel:
    def __init__(self, path):
        from fontTools.ttLib import TTFont

        font = TTFont(path)
        self.upem = int(font["head"].unitsPerEm)
        cmap = font.getBestCmap() or {}
        hmtx = font["hmtx"]
        self.adv = {cp: hmtx[name][0] for cp, name in cmap.items()}
        font.close()

    def width(self, text, size):
        total = 0
        for ch in text:
            adv = self.adv.get(ord(ch))
            if adv is None:
                return None
            total += adv
        return total * float(size) / self.upem
