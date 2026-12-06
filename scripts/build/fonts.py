"""Font loading, measuring and embedding for the generated SVGs.

Every SVG embeds only the glyphs it actually uses, as base64 woff2, so the
images render in the right typeface even inside GitHub's <img> sandbox
(which blocks external font requests).
"""
from __future__ import annotations

import base64
import copy
import io
from functools import lru_cache
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
LATIN_EXT_RANGE = "U+0100-024F"

# family key -> (css family name, [(file, unicode-range or None)], variable?)
FAMILIES: dict[str, tuple[str, list[tuple[str, str | None]], bool]] = {
    "josefin": (
        "NP Josefin",
        [("JosefinSans-latin.woff2", None), ("JosefinSans-latin-ext.woff2", LATIN_EXT_RANGE)],
        True,
    ),
    "mono": (
        "NP Mono",
        [("JetBrainsMono-Regular.woff2", None)],
        False,
    ),
    "monob": (
        "NP Mono",
        [("JetBrainsMono-Bold.woff2", None)],
        False,
    ),
}

FALLBACKS = {
    "josefin": "'Josefin Sans', system-ui, sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace",
    "monob": "'JetBrains Mono', ui-monospace, monospace",
}


@lru_cache(maxsize=None)
def _load(file: str, weight: int) -> TTFont:
    font = TTFont(FONT_DIR / file)
    if "fvar" in font:
        font = instancer.instantiateVariableFont(font, {"wght": weight})
    return font


def css_family(key: str) -> str:
    return f"'{FAMILIES[key][0]}', {FALLBACKS[key]}"


def css_weight(key: str, weight: int) -> int:
    if key == "monob":
        return 700
    return weight


def _covered(font: TTFont, text: str) -> str:
    cmap = font.getBestCmap()
    return "".join(sorted({ch for ch in text if ord(ch) in cmap}))


def _subset_b64(file: str, weight: int, chars: str) -> str:
    font = copy.deepcopy(_load(file, weight))
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = []
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=chars)
    subsetter.subset(font)
    font.flavor = "woff2"
    buffer = io.BytesIO()
    font.save(buffer)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def font_face_css(key: str, weight: int, text: str) -> str:
    """@font-face rules covering `text` for one family/weight."""
    name, files, _ = FAMILIES[key]
    rules = []
    for file, unicode_range in files:
        chars = _covered(_load(file, weight), text)
        if not chars.strip():
            continue
        data = _subset_b64(file, weight, chars)
        range_rule = f"unicode-range:{unicode_range};" if unicode_range else ""
        rules.append(
            f"@font-face{{font-family:'{name}';font-weight:{css_weight(key, weight)};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');{range_rule}}}"
        )
    return "".join(rules)


def measure(key: str, weight: int, text: str, size: float, tracking: float = 0) -> float:
    """Advance width of `text` in px (no kerning; close enough for layout)."""
    _, files, _ = FAMILIES[key]
    total = 0.0
    for ch in text:
        for file, _ in files:
            font = _load(file, weight)
            glyph = font.getBestCmap().get(ord(ch))
            if glyph:
                units = font["head"].unitsPerEm
                total += font["hmtx"][glyph][0] * size / units
                break
        else:
            total += size * 0.5
    return total + tracking * max(len(text) - 1, 0)


def wrap(key: str, weight: int, text: str, size: float, width: float) -> list[str]:
    """Greedy word wrap to `width` px."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and measure(key, weight, candidate, size) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines
