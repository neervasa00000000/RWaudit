"""Visible words from a text layer. Callers must not write the strings out."""
from __future__ import annotations

from dataclasses import dataclass

import fitz


@dataclass
class Word:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    baseline: float
    size: float
    font: str

    def rect(self):
        return fitz.Rect(self.x0, self.y0, self.x1, self.y1)

    @property
    def width(self):
        return self.x1 - self.x0


_DICT = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
_RAW = fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES


def median_line_height(page):
    heights = []
    data = page.get_text("dict", flags=_DICT) or {}
    for block in data.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            box = line.get("bbox") or (0, 0, 0, 0)
            height = box[3] - box[1]
            if height > 0.5:
                heights.append(height)
    if not heights:
        return 12.0
    heights.sort()
    return float(heights[len(heights) // 2])


def page_words(page):
    raw = page.get_text("rawdict", flags=_RAW) or {}
    words = []
    for block in raw.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            direction = line.get("dir") or (1, 0)
            if abs(direction[0]) < 0.9:
                continue
            for span in line.get("spans", []):
                size = float(span.get("size") or 0.0)
                font = span.get("font") or ""
                origin = span.get("origin")
                if origin is not None:
                    baseline = float(origin[1])
                else:
                    baseline = float((span.get("bbox") or (0, 0, 0, 0))[3])
                chars = []

                def flush():
                    if not chars:
                        return
                    text = "".join(ch.get("c") or "" for ch in chars)
                    if not text.strip():
                        chars.clear()
                        return
                    words.append(
                        Word(
                            text=text,
                            x0=min(ch["bbox"][0] for ch in chars),
                            y0=min(ch["bbox"][1] for ch in chars),
                            x1=max(ch["bbox"][2] for ch in chars),
                            y1=max(ch["bbox"][3] for ch in chars),
                            baseline=baseline,
                            size=size,
                            font=font,
                        )
                    )
                    chars.clear()

                for ch in span.get("chars") or []:
                    text = ch.get("c") or ""
                    if text.isspace() or not text.strip():
                        flush()
                        continue
                    box = ch["bbox"]
                    if chars and size and box[0] - chars[-1]["bbox"][2] > 0.5 * size:
                        flush()
                    chars.append(ch)
                flush()
    return words


def overlaps_rect(word, rect, fraction=0.2):
    word_rect = word.rect()
    area = word_rect.get_area()
    if area <= 0:
        return False
    inter = word_rect & fitz.Rect(*rect)
    return inter.get_area() / area > fraction


def luminance(fill):
    if not fill:
        return 1.0
    values = list(fill[:3]) if len(fill) >= 3 else [fill[0], fill[0], fill[0]]
    if max(values) > 1:
        values = [v / 255.0 for v in values]
    red, green, blue = values
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue
