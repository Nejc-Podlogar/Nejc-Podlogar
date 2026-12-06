"""Tiny SVG document builder that tracks which glyphs each font needs."""
from __future__ import annotations

import base64
import io
from collections import defaultdict
from html import escape
from pathlib import Path

from PIL import Image

from . import fonts

# Colours lifted from the portfolio's globals.css (:root and .dark).
THEMES = {
    "dark": {
        "bg": "#0a1020",
        "card": "#0e1630",
        "card_edge": "#1c2846",
        "fg": "#e6edf7",
        "muted": "#b3bed1",
        "faint": "#6b7a96",
        "accent": "#7aa2ff",
        "amber": "#f59e0b",
        "emerald": "#34d399",
        "purple": "#a78bfa",
        "red": "#f87171",
        "cyan": "#22d3ee",
        "glow_blue": "rgba(59,130,246,0.30)",
        "glow_green": "rgba(16,185,129,0.22)",
        "glow_purple": "rgba(147,51,234,0.22)",
        "chip": "rgba(122,162,255,0.12)",
        "chip_edge": "rgba(122,162,255,0.28)",
    },
    "light": {
        "bg": "#f8fafc",
        "card": "#ffffff",
        "card_edge": "#e2e8f0",
        "fg": "#0f172a",
        "muted": "#475569",
        "faint": "#94a3b8",
        "accent": "#3b82f6",
        "amber": "#d97706",
        "emerald": "#059669",
        "purple": "#7c3aed",
        "red": "#dc2626",
        "cyan": "#0891b2",
        "glow_blue": "rgba(59,130,246,0.16)",
        "glow_green": "rgba(16,185,129,0.12)",
        "glow_purple": "rgba(147,51,234,0.10)",
        "chip": "rgba(59,130,246,0.08)",
        "chip_edge": "rgba(59,130,246,0.22)",
    },
}

IMAGE_DIR = Path(__file__).resolve().parent.parent / "images"


class Doc:
    def __init__(self, width: int, height: int, title: str):
        self.width = width
        self.height = height
        self.title = title
        self.parts: list[str] = []
        self.styles: list[str] = []
        self.defs: list[str] = []
        self.used: dict[tuple[str, int], str] = defaultdict(str)

    def add(self, markup: str) -> None:
        self.parts.append(markup)

    def style(self, css: str) -> None:
        self.styles.append(css)

    def define(self, markup: str) -> None:
        self.defs.append(markup)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        font: str = "josefin",
        weight: int = 400,
        size: float = 16,
        fill: str = "#000",
        anchor: str = "start",
        tracking: float = 0,
        extra: str = "",
    ) -> None:
        self.used[(font, weight)] += content
        spacing = f' letter-spacing="{tracking}"' if tracking else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(fonts.css_family(font))}" '
            f'font-weight="{fonts.css_weight(font, weight)}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{spacing} {extra}>{escape(content)}</text>'
        )

    def spans(self, x: float, y: float, segments: list[tuple[str, str]], *, font: str, size: float,
              weight: int = 400, extra: str = "") -> None:
        """One <text> made of coloured <tspan>s (used for syntax highlighting)."""
        self.used[(font, weight)] += "".join(content for content, _ in segments)
        inner = "".join(
            f'<tspan fill="{color}" xml:space="preserve">{escape(content)}</tspan>'
            for content, color in segments
        )
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(fonts.css_family(font))}" '
            f'font-weight="{fonts.css_weight(font, weight)}" font-size="{size}" '
            f'xml:space="preserve" {extra}>{inner}</text>'
        )

    def render(self) -> str:
        faces = "".join(
            fonts.font_face_css(font, weight, chars) for (font, weight), chars in self.used.items()
        )
        reduced = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" '
            f'role="img" aria-label="{escape(self.title)}">'
            f"<title>{escape(self.title)}</title>"
            f"<defs><style>{faces}{''.join(self.styles)}{reduced}</style>{''.join(self.defs)}</defs>"
            f"{''.join(self.parts)}</svg>"
        )


def image_data_uri(name: str, width: int, height: int, quality: int = 72) -> str:
    """Centre-crop an image to width x height and return a JPEG data URI."""
    image = Image.open(IMAGE_DIR / name).convert("RGB")
    target_ratio = width / height
    ratio = image.width / image.height
    if ratio > target_ratio:
        new_width = int(image.height * target_ratio)
        left = (image.width - new_width) // 2
        image = image.crop((left, 0, left + new_width, image.height))
    else:
        new_height = int(image.width / target_ratio)
        image = image.crop((0, 0, image.width, new_height))
    image = image.resize((width, height), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
