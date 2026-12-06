"""Link buttons and section titles."""
from __future__ import annotations

from . import fonts
from .svg import Doc



def button(t: dict, label: str, color_key: str, pulse: bool) -> str:
    size, height = 15, 42
    label_width = fonts.measure("josefin", 700, label, size)
    width = int(label_width + 74)
    color = t[color_key]
    doc = Doc(width, height, label)
    doc.add(f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="21" fill="{t["card"]}" stroke="{color}" stroke-opacity=".55" stroke-width="1.5"/>')
    if pulse:
        doc.style("@keyframes ring{0%{r:5;opacity:.7}100%{r:13;opacity:0}}.ring{animation:ring 1.8s ease-out infinite}")
        doc.add(f'<circle class="ring" cx="22" cy="21" r="5" fill="{color}"/>')
    doc.add(f'<circle cx="22" cy="21" r="5" fill="{color}"/>')
    doc.text(36, 26.5, label, weight=700, size=size, fill=t["fg"])
    doc.text(width - 18, 26, "↗", font="mono", size=14, fill=color, anchor="end")
    return doc.render()


def section_title(t: dict, number: str, title: str) -> str:
    width, height = 880, 64
    doc = Doc(width, height, title)
    doc.define(
        f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/>'
        f'<stop offset=".5" stop-color="{t["amber"]}" stop-opacity=".6"/><stop offset="1" stop-color="{t["amber"]}" stop-opacity="0"/></linearGradient>'
    )
    doc.text(2, 42, number, font="mono", size=14, fill=t["accent"])
    doc.text(34, 45, title, weight=700, size=32, fill=t["fg"])
    start = 34 + fonts.measure("josefin", 700, title, 32) + 20
    doc.style("@keyframes sweep{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
              f".line{{transform-origin:{start:.0f}px 0;animation:sweep 1.4s cubic-bezier(.2,.8,.2,1) .2s both}}")
    doc.add(f'<rect class="line" x="{start:.0f}" y="34" width="{width - start:.0f}" height="2" rx="1" fill="url(#fade)"/>')
    return doc.render()
