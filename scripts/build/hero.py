"""Header banner, typing terminal and footer."""
from __future__ import annotations

import random

from . import content, fonts
from .svg import Doc

WIDTH = 880


def _glows(doc: Doc, t: dict, height: int, radius: int = 22) -> None:
    doc.define(
        f'<clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="{radius}"/></clipPath>'
        f'<radialGradient id="gb"><stop offset="0" stop-color="{t["glow_blue"]}"/><stop offset="1" stop-color="{t["glow_blue"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="gg"><stop offset="0" stop-color="{t["glow_green"]}"/><stop offset="1" stop-color="{t["glow_green"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="gp"><stop offset="0" stop-color="{t["glow_purple"]}"/><stop offset="1" stop-color="{t["glow_purple"]}" stop-opacity="0"/></radialGradient>'
    )
    doc.style(
        "@keyframes drift1{to{transform:translate(60px,30px)}}"
        "@keyframes drift2{to{transform:translate(-70px,20px)}}"
        "@keyframes drift3{to{transform:translate(40px,-30px)}}"
        ".g1{animation:drift1 9s ease-in-out infinite alternate}"
        ".g2{animation:drift2 11s ease-in-out infinite alternate}"
        ".g3{animation:drift3 13s ease-in-out infinite alternate}"
    )
    doc.add(
        f'<g clip-path="url(#frame)"><rect width="{WIDTH}" height="{height}" fill="{t["bg"]}"/>'
        f'<ellipse class="g1" cx="180" cy="{height * 0.15:.0f}" rx="420" ry="{height * 0.9:.0f}" fill="url(#gb)"/>'
        f'<ellipse class="g2" cx="700" cy="{height * 0.35:.0f}" rx="380" ry="{height * 0.8:.0f}" fill="url(#gg)"/>'
        f'<ellipse class="g3" cx="440" cy="{height * 1.0:.0f}" rx="360" ry="{height * 0.6:.0f}" fill="url(#gp)"/>'
    )


def _particles(doc: Doc, t: dict, height: int, count: int = 26) -> None:
    rng = random.Random(7)
    doc.style("@keyframes twinkle{0%,100%{opacity:.15}50%{opacity:.85}}")
    for _ in range(count):
        x, y = rng.uniform(10, WIDTH - 10), rng.uniform(10, height - 10)
        r = rng.choice([0.8, 1.1, 1.5])
        delay, duration = rng.uniform(0, 5), rng.uniform(3, 6)
        doc.add(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{t["fg"]}" opacity=".2" '
            f'style="animation:twinkle {duration:.1f}s ease-in-out {delay:.1f}s infinite"/>'
        )


def _devices(doc: Doc, t: dict) -> None:
    """A browser window with a phone floating in front of it: mobile & web."""
    edge, card, faint = t["card_edge"], t["card"], t["faint"]
    doc.style(
        "@keyframes bob{50%{transform:translateY(-8px)}}"
        ".phone{animation:bob 5s ease-in-out infinite}"
        "@keyframes load{0%{width:0}60%,100%{width:120px}}"
        ".bar{animation:load 4s ease-in-out infinite}"
    )
    bx, by = 624, 178
    doc.add(
        f'<g opacity=".95"><rect x="{bx}" y="{by}" width="200" height="112" rx="12" fill="{card}" stroke="{edge}"/>'
        f'<circle cx="{bx + 16}" cy="{by + 15}" r="4" fill="#ff5f56"/><circle cx="{bx + 30}" cy="{by + 15}" r="4" fill="#ffbd2e"/>'
        f'<circle cx="{bx + 44}" cy="{by + 15}" r="4" fill="#27c840"/>'
        f'<line x1="{bx}" y1="{by + 30}" x2="{bx + 200}" y2="{by + 30}" stroke="{edge}"/>'
        f'<rect x="{bx + 18}" y="{by + 48}" width="110" height="12" rx="6" fill="{t["accent"]}" opacity=".85"/>'
        f'<rect x="{bx + 18}" y="{by + 70}" width="150" height="7" rx="3.5" fill="{faint}" opacity=".5"/>'
        f'<rect class="bar" x="{bx + 18}" y="{by + 88}" width="120" height="8" rx="4" fill="{t["amber"]}"/></g>'
    )
    px, py = 768, 150
    doc.add(
        f'<g class="phone"><rect x="{px}" y="{py}" width="86" height="168" rx="16" fill="{card}" stroke="{t["accent"]}" stroke-width="2"/>'
        f'<rect x="{px + 30}" y="{py + 8}" width="26" height="6" rx="3" fill="{edge}"/>'
        f'<rect x="{px + 10}" y="{py + 26}" width="66" height="40" rx="8" fill="{t["accent"]}" opacity=".9"/>'
        f'<rect x="{px + 10}" y="{py + 74}" width="66" height="8" rx="4" fill="{faint}" opacity=".5"/>'
        f'<rect x="{px + 10}" y="{py + 88}" width="46" height="8" rx="4" fill="{faint}" opacity=".5"/>'
        f'<rect x="{px + 10}" y="{py + 108}" width="30" height="30" rx="8" fill="{t["emerald"]}" opacity=".85"/>'
        f'<rect x="{px + 46}" y="{py + 108}" width="30" height="30" rx="8" fill="{t["purple"]}" opacity=".85"/>'
        f'<rect x="{px + 28}" y="{py + 152}" width="30" height="4" rx="2" fill="{edge}"/></g>'
    )


def header(t: dict) -> str:
    height = 320
    doc = Doc(WIDTH, height, "Nejc Podlogar. Full-stack web & mobile developer. From idea to an app that's useful.")
    _glows(doc, t, height)
    _particles(doc, t, height)
    _devices(doc, t)

    doc.style("@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}.pulse{animation:pulse 1.6s ease-in-out infinite}")
    doc.add(f'<circle class="pulse" cx="52" cy="66" r="5" fill="{t["emerald"]}"/>')
    doc.text(66, 71, content.HERO_TAG, weight=700, size=13, fill=t["muted"], tracking=2)
    name = "Nejc Podlogar"
    name_size = min(72.0, 72 * 540 / fonts.measure("josefin", 700, name, 72))
    doc.text(46, 152, name, weight=700, size=round(name_size, 1), fill=t["fg"])

    prefix = content.HERO_PREFIX
    size = 27
    prefix_width = fonts.measure("josefin", 400, prefix, size)
    doc.text(48, 205, prefix, size=size, fill=t["muted"])
    doc.define(
        f'<linearGradient id="word" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/>'
        f'<stop offset="1" stop-color="{t["amber"]}"/></linearGradient>'
    )
    words = content.HERO_WORDS
    step = 2.2
    cycle = step * len(words)
    share = 100 / len(words)
    doc.style(
        f"@keyframes word{{0%{{opacity:0;transform:translateY(14px)}}{share * 0.12:.2f}%{{opacity:1;transform:none}}"
        f"{share * 0.85:.2f}%{{opacity:1;transform:none}}{share:.2f}%{{opacity:0;transform:translateY(-14px)}}100%{{opacity:0}}}}"
        f".w{{opacity:0;animation:word {cycle:.1f}s ease-in-out infinite}}"
    )
    for index, word in enumerate(words):
        doc.text(
            48 + prefix_width + 9, 205, word, weight=700, size=size, fill="url(#word)",
            extra=f'class="w" style="animation-delay:{index * step:.1f}s"',
        )
    doc.text(48, 262, content.HERO_STACK, font="mono", size=13, fill=t["faint"])
    doc.add("</g>")
    doc.add(f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="22" fill="none" stroke="{t["card_edge"]}"/>')
    return doc.render()


def terminal() -> str:
    """The portfolio hero's developer.js card, typed out line by line."""
    lines = content.TERMINAL_LINES
    size, line_height, top, left = 15, 27, 78, 30
    char = fonts.measure("mono", 400, "M", size)
    height = top + line_height * len(lines) + 26
    bg = "#0f172a"
    doc = Doc(WIDTH, height, "developer.js: const Nejc = { role: 'Full Stack Web & Mobile Developer', ... }")
    doc.add(f'<rect width="{WIDTH}" height="{height}" rx="14" fill="{bg}"/>')
    doc.add(f'<path d="M0 14a14 14 0 0 1 14-14h{WIDTH - 28}a14 14 0 0 1 14 14v30H0z" fill="#1f2937"/>')
    for index, color in enumerate(("#ff5f56", "#ffbd2e", "#27c840")):
        doc.add(f'<circle cx="{24 + index * 18}" cy="22" r="5.5" fill="{color}"/>')
    doc.text(90, 27, "→  developer.js", font="mono", size=13, fill="#cbd5e1")
    doc.text(WIDTH - 24, 27, "click to open nejcpodlogar.dev ↗", font="mono", size=12, fill="#64748b", anchor="end")

    per_char, pause, start = 0.028, 0.22, 0.6
    clock = start
    doc.style("@keyframes on{0%,100%{opacity:1}}@keyframes blink{0%{opacity:1}50%{opacity:0}}")
    for index, segments in enumerate(lines):
        y = top + index * line_height
        doc.spans(left, y, segments, font="mono", size=size)
        length = sum(len(text) for text, _ in segments)
        duration = max(length, 1) * per_char
        reveal = length * char
        doc.style(
            f"@keyframes t{index}{{to{{transform:translateX({reveal:.1f}px)}}}}"
            f".c{index}{{animation:t{index} {duration:.2f}s steps({max(length, 1)}) {clock:.2f}s forwards}}"
        )
        is_last = index == len(lines) - 1
        # The caret rides on the left edge of the cover; it only shows while its
        # own line types, except the last one, which keeps blinking.
        caret_anim = (
            f"blink 1s step-end {clock:.2f}s infinite"
            if is_last
            else f"on {duration + pause:.2f}s linear {clock:.2f}s"
        )
        doc.add(
            f'<g class="c{index}"><rect x="{left}" y="{y - 15}" width="{WIDTH}" height="{line_height}" fill="{bg}"/>'
            f'<rect x="{left}" y="{y - 14}" width="2.5" height="19" fill="#7aa2ff" opacity="0" '
            f'style="animation:{caret_anim}"/></g>'
        )
        clock += duration + pause
    return doc.render()


def footer(t: dict) -> str:
    height = 150
    doc = Doc(WIDTH, height, "Strong mind. Strong body. Strong code. Supporting keepandroidopen.org")
    _glows(doc, t, height)
    _particles(doc, t, height, count=14)
    doc.define(
        f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/>'
        f'<stop offset="1" stop-color="{t["amber"]}"/></linearGradient>'
    )
    doc.style("@keyframes grow{0%{transform:scaleX(0)}40%,100%{transform:scaleX(1)}}"
              ".grow{transform-origin:440px 0;animation:grow 6s ease-in-out infinite alternate}")
    doc.text(WIDTH / 2, 66, "Strong mind  ·  Strong body  ·  Strong code", weight=700, size=27, fill=t["fg"], anchor="middle")
    doc.add(f'<rect class="grow" x="340" y="84" width="200" height="3" rx="1.5" fill="url(#ln)"/>')
    doc.text(WIDTH / 2, 118, "supporting keepandroidopen.org ↗", font="mono", size=13, fill=t["emerald"], anchor="middle")
    doc.add("</g>")
    doc.add(f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="22" fill="none" stroke="{t["card_edge"]}"/>')
    return doc.render()
