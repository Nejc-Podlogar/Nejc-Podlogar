"""Selected work: a featured card, a 2x2 grid of browser cards, and a wide strip.

Each SVG has a transparent margin baked in, so cards never touch on GitHub.
"""
from __future__ import annotations

from . import fonts
from .svg import Doc, image_data_uri

MARGIN = 12
ACCENT_BAND = 4  # px, thickness of the coloured line along each card's top
PHONE_W, PHONE_H = 124, 252


def _card_frame(doc: Doc, t: dict, width: int, height: int, accent: str, glow_x: float, glow_y: float) -> None:
    w, h = width - 2 * MARGIN, height - 2 * MARGIN
    doc.define(
        f'<clipPath id="card"><rect x="{MARGIN}" y="{MARGIN}" width="{w}" height="{h}" rx="22"/></clipPath>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{accent}" stop-opacity=".28"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
    )
    doc.style("@keyframes breathe{0%,100%{opacity:.7}50%{opacity:1}}.breathe{animation:breathe 6s ease-in-out infinite}")
    doc.add(f'<g clip-path="url(#card)"><rect x="{MARGIN}" y="{MARGIN}" width="{w}" height="{h}" fill="{t["card"]}"/>')
    doc.add(f'<ellipse class="breathe" cx="{glow_x}" cy="{glow_y}" rx="{w * 0.55:.0f}" ry="{h * 0.8:.0f}" fill="url(#glow)"/>')


def _close_frame(doc: Doc, t: dict, width: int, height: int, accent: str) -> None:
    w, h = width - 2 * MARGIN, height - 2 * MARGIN
    # Accent band across the full top edge; the card's rounded clip cuts it off at the corners.
    doc.add(f'<rect x="{MARGIN}" y="{MARGIN}" width="{w}" height="{ACCENT_BAND}" fill="{accent}"/>')
    doc.add("</g>")
    doc.add(f'<rect x="{MARGIN + 0.5}" y="{MARGIN + 0.5}" width="{w - 1}" height="{h - 1}" rx="22" fill="none" stroke="{t["card_edge"]}"/>')


def _chips(doc: Doc, t: dict, x: float, y: float, items: list[str]) -> None:
    for item in items:
        width = fonts.measure("mono", 400, item, 11.5) + 22
        doc.add(f'<rect x="{x:.0f}" y="{y}" width="{width:.0f}" height="26" rx="13" fill="{t["chip"]}" stroke="{t["chip_edge"]}"/>')
        doc.text(x + 11, y + 17.5, item, font="mono", size=11.5, fill=t["fg"])
        x += width + 8


def _pill(doc: Doc, x: float, y: float, label: str, fill: str, text: str) -> float:
    width = fonts.measure("josefin", 700, label, 15) + 50
    doc.add(f'<rect x="{x}" y="{y}" width="{width:.0f}" height="40" rx="20" fill="{fill}"/>')
    doc.text(x + 20, y + 26, label, weight=700, size=15, fill=text)
    doc.text(x + width - 18, y + 25.5, "↗", font="mono", size=14, fill=text, anchor="end")
    return width


def _lines(doc: Doc, t: dict, x: float, y: float, text: str, size: float, width: float, gap: float, limit: int = 3) -> float:
    for line in fonts.wrap("josefin", 400, text, size, width)[:limit]:
        doc.text(x, y, line, size=size, fill=t["muted"])
        y += gap
    return y


def _phone(doc: Doc, key: str, cx: float, cy: float, angle: float, shot: str, delay: float) -> None:
    x, y = cx - PHONE_W / 2, cy - PHONE_H / 2
    inset = 6
    doc.define(f'<clipPath id="screen{key}"><rect x="{x + inset}" y="{y + inset}" width="{PHONE_W - 2 * inset}" '
               f'height="{PHONE_H - 2 * inset}" rx="16"/></clipPath>')
    uri = image_data_uri(shot, (PHONE_W - 2 * inset) * 2, (PHONE_H - 2 * inset) * 2, quality=70)
    doc.add(
        f'<g transform="rotate({angle} {cx} {cy})"><g style="animation:float 6s ease-in-out {delay}s infinite">'
        f'<rect x="{x - 1}" y="{y + 10}" width="{PHONE_W + 2}" height="{PHONE_H}" rx="22" fill="#000" opacity=".35"/>'
        f'<rect x="{x}" y="{y}" width="{PHONE_W}" height="{PHONE_H}" rx="22" fill="#05070d" stroke="#2a3550" stroke-width="1.5"/>'
        f'<image href="{uri}" x="{x + inset}" y="{y + inset}" width="{PHONE_W - 2 * inset}" height="{PHONE_H - 2 * inset}" '
        f'clip-path="url(#screen{key})" preserveAspectRatio="xMidYMin slice"/>'
        f'<rect x="{cx - 16}" y="{y + 11}" width="32" height="8" rx="4" fill="#05070d"/></g></g>'
    )


def featured(t: dict, project: dict) -> str:
    width, height = 880, 446
    accent = t["purple"]
    doc = Doc(width, height, f'Featured: {project["title"]}. {project["tagline"]}')
    _card_frame(doc, t, width, height, accent, 700, 200)
    doc.style("@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}"
              "@keyframes pulse{50%{opacity:.25}}.pulse{animation:pulse 1.4s ease-in-out infinite}")

    left = MARGIN + 36
    star = "★ FEATURED"
    star_w = fonts.measure("monob", 700, star, 11) + 26
    doc.add(f'<rect x="{left}" y="48" width="{star_w:.0f}" height="26" rx="13" fill="{accent}"/>')
    doc.text(left + 13, 65.5, star, font="monob", size=11, fill="#ffffff")
    doc.add(f'<circle class="pulse" cx="{left + star_w + 18:.0f}" cy="61" r="4.5" fill="{t["amber"]}"/>')
    doc.text(left + star_w + 30, 65.5, project["status"], font="monob", size=11, fill=t["amber"], tracking=0.5)

    doc.text(left, 136, project["title"], weight=700, size=62, fill=t["fg"])
    y = _lines(doc, t, left, 172, project["tagline"], 17, 400, 25)
    y += 8
    for item in project["highlights"]:
        doc.text(left, y, "✓", font="monob", size=14, fill=t["emerald"])
        doc.text(left + 24, y, item, size=15.5, fill=t["fg"])
        y += 27
    _chips(doc, t, left, y - 2, project["stack"])
    cta_y = y + 44
    cta_w = _pill(doc, left, cta_y, project["cta"], accent, "#ffffff")
    doc.text(left + cta_w + 18, cta_y + 25, project["meta"], font="mono", size=12, fill=t["faint"])

    shots = project["shots"]
    _phone(doc, "a", 590, 236, -9, shots[0], 0.0)
    _phone(doc, "c", 772, 236, 9, shots[2], 1.2)
    _phone(doc, "b", 681, 220, 0, shots[1], 0.6)
    _close_frame(doc, t, width, height, accent)
    return doc.render()


def grid_card(t: dict, project: dict) -> str:
    width, height = 440, 452
    accent = t[project["accent"]]
    doc = Doc(width, height, f'{project["title"]}: {project["summary"]}')
    _card_frame(doc, t, width, height, accent, width / 2, 80)

    # Browser window with the site inside, slowly scrolling.
    bx, by, bw, bh = MARGIN + 26, MARGIN + 28, width - 2 * MARGIN - 52, 204
    bar = 26
    shot_h = bh - bar
    doc.define(f'<clipPath id="win"><rect x="{bx}" y="{by + bar}" width="{bw}" height="{shot_h}"/></clipPath>')
    doc.style("@keyframes scroll{0%,15%{transform:translateY(0)}55%,70%{transform:translateY(-26px)}100%{transform:translateY(0)}}"
              ".scroll{animation:scroll 9s ease-in-out infinite}")
    shadow = ".25" if t["bg"].startswith("#0") else ".06"
    doc.add(f'<rect x="{bx - 1}" y="{by + 8}" width="{bw + 2}" height="{bh}" rx="12" fill="#000" opacity="{shadow}"/>')
    doc.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{t["bg"]}" stroke="{t["card_edge"]}"/>')
    for index, colour in enumerate(("#ff5f56", "#ffbd2e", "#27c840")):
        doc.add(f'<circle cx="{bx + 16 + index * 13}" cy="{by + 13}" r="4" fill="{colour}"/>')
    url = project["url"]
    url_w = fonts.measure("mono", 400, url, 10.5) + 24
    doc.add(f'<rect x="{bx + bw / 2 - url_w / 2:.0f}" y="{by + 5}" width="{url_w:.0f}" height="16" rx="8" fill="{t["chip"]}"/>')
    doc.text(bx + bw / 2, by + 16.5, url, font="mono", size=10.5, fill=t["muted"], anchor="middle")
    uri = image_data_uri(project["shot"], bw * 2, (shot_h + 30) * 2)
    doc.add(f'<g clip-path="url(#win)"><image class="scroll" href="{uri}" x="{bx}" y="{by + bar}" width="{bw}" '
            f'height="{shot_h + 30}" preserveAspectRatio="xMidYMin slice"/></g>')
    doc.add(f'<rect x="{bx}" y="{by + bar - 0.5}" width="{bw}" height="1" fill="{t["card_edge"]}"/>')

    left = MARGIN + 26
    doc.text(width - MARGIN - 22, height - MARGIN - 20, project["index"], weight=700, size=88, fill=accent,
             anchor="end", extra='opacity=".09"')
    doc.add(f'<circle cx="{left + 4}" cy="{by + bh + 34}" r="4" fill="{accent}"/>')
    doc.text(left + 16, by + bh + 38, project["meta"], font="monob", size=10.5, fill=accent, tracking=0.6)
    doc.text(left, by + bh + 74, project["title"], weight=700, size=28, fill=t["fg"])
    y = _lines(doc, t, left, by + bh + 102, project["summary"], 15, width - 2 * MARGIN - 52, 22, limit=2)
    _chips(doc, t, left, height - MARGIN - 50, project["stack"])
    doc.text(width - MARGIN - 24, height - MARGIN - 31, "↗", font="mono", size=18, fill=accent, anchor="end")
    _close_frame(doc, t, width, height, accent)
    return doc.render()


def strip(t: dict, project: dict) -> str:
    """Wide card with S-O-S blinking in Morse code."""
    width, height = 880, 244
    accent = t[project["accent"]]
    doc = Doc(width, height, f'{project["title"]}: {project["summary"]}')
    _card_frame(doc, t, width, height, accent, 200, 100)

    panel_x, panel_y, panel_w, panel_h = MARGIN + 24, MARGIN + 24, 300, height - 2 * MARGIN - 48
    doc.add(f'<rect x="{panel_x}" y="{panel_y}" width="{panel_w}" height="{panel_h}" rx="16" fill="{t["bg"]}" stroke="{t["card_edge"]}"/>')
    symbols = [".", ".", ".", "-", "-", "-", ".", ".", "."]
    dot, dash, gap, letter_gap = 12, 34, 9, 18
    total = sum(dot if s == "." else dash for s in symbols) + gap * 6 + letter_gap * 2
    x = panel_x + (panel_w - total) / 2
    step = 0.32
    cycle = step * len(symbols) + 1.8
    lit = step / cycle * 100
    doc.style(f"@keyframes morse{{0%{{opacity:.15}}1%,{lit:.1f}%{{opacity:1}}{lit + 7:.1f}%,100%{{opacity:.15}}}}")
    for index, symbol in enumerate(symbols):
        if index in (3, 6):
            x += letter_gap - gap
        size = dot if symbol == "." else dash
        doc.add(f'<rect x="{x:.1f}" y="{panel_y + panel_h / 2 - 14}" width="{size}" height="12" rx="6" fill="{accent}" '
                f'style="opacity:.15;animation:morse {cycle:.2f}s linear {index * step:.2f}s infinite"/>')
        x += size + gap
    doc.text(panel_x + panel_w / 2, panel_y + panel_h / 2 + 26, "S    O    S", font="monob", size=12, fill=t["faint"], anchor="middle")

    left = panel_x + panel_w + 34
    doc.add(f'<circle cx="{left + 4}" cy="{MARGIN + 46}" r="4" fill="{accent}"/>')
    doc.text(left + 16, MARGIN + 50, project["meta"], font="monob", size=10.5, fill=accent, tracking=0.6)
    doc.text(left, MARGIN + 88, project["title"], weight=700, size=28, fill=t["fg"])
    _lines(doc, t, left, MARGIN + 116, project["summary"], 15, width - left - MARGIN - 40, 22, limit=2)
    _chips(doc, t, left, height - MARGIN - 52, project["stack"])
    doc.text(width - MARGIN - 70, height - MARGIN - 33, f'{project["cta"]} ↗', font="mono", size=12.5, fill=accent, anchor="end")
    doc.text(width - MARGIN - 22, height - MARGIN - 18, project["index"], weight=700, size=72, fill=accent,
             anchor="end", extra='opacity=".09"')
    _close_frame(doc, t, width, height, accent)
    return doc.render()
