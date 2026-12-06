"""All copy used in the generated images. Edit here, then rebuild.

Mirrors the portfolio (src/messages/en.json and src/content/projects).
"""
from __future__ import annotations

SITE = "https://nejcpodlogar.dev"

HERO_TAG = "FULL-STACK WEB & MOBILE DEVELOPER @ RESULT"
HERO_PREFIX = "From idea to an app that's"
HERO_WORDS = ["useful", "delightful", "intuitive", "memorable", "performant", "robust", "secure"]
HERO_STACK = "Ljubljana, SI  ·  Flutter · React · TypeScript · Go · Java · PostgreSQL"

# Syntax colours for the developer.js terminal.
_KW, _NAME, _KEY, _STR, _PUN, _CMT = "#c792ea", "#7aa2ff", "#e2e8f0", "#34d399", "#94a3b8", "#64748b"


def _prop(key: str, value: str) -> list[tuple[str, str]]:
    return [("  ", _PUN), (key, _KEY), (": ", _PUN), (f"'{value}'", _STR), (",", _PUN)]


TERMINAL_LINES: list[list[tuple[str, str]]] = [
    [("const ", _KW), ("Nejc", _NAME), (" = {", _PUN)],
    _prop("role", "Full Stack Web & Mobile Developer"),
    _prop("location", "Ljubljana, Slovenia"),
    _prop("experience", "5+ years"),
    _prop("passion", "Useful and polished digital products"),
    _prop("currentFocus", "Flutter, React and AI"),
    _prop("buildingNow", "Sledi, a TV & movie tracker"),
    _prop("supports", "keepandroidopen.org"),
    [("};", _PUN), ("  // say hi → nejcpodlogar.dev", _CMT)],
]

# (id, label, accent key, pulsing dot?)
BUTTONS = [
    ("site", "nejcpodlogar.dev", "accent", False),
    ("linkedin", "LinkedIn", "accent", False),
    ("sledi", "Sledi · early access", "purple", False),
    ("cv", "Download CV", "amber", False),
    ("availability", "Open to freelance", "emerald", True),
]

SECTIONS = {
    "now": ("01", "Right now"),
    "work": ("02", "Selected work"),
    "stack": ("03", "Toolbox"),
    "career": ("04", "Snack break"),
}

# Selected work. `accent` is a theme colour key from svg.THEMES.
FEATURED = {
    "title": "Sledi",
    "status": "IN PROGRESS · EARLY ACCESS",
    "tagline": "An Android TV & movie tracker, built after TV Time shut down and took years of watch history with it.",
    "highlights": [
        "Imports your TV Time history on the device",
        "Fuzzy-matches every title against TMDB",
        "Postgres sync guarded by row-level security",
    ],
    "stack": ["React Native", "Expo", "Supabase", "PostgreSQL"],
    "cta": "getsledi.com",
    "meta": "2026 · built solo",
    "shots": ["sledi-calendar.webp", "sledi-home.webp", "sledi-search.webp"],
}

GRID = [
    {
        "id": "skrat", "index": "02", "title": "Škrat za 1 dan", "accent": "red",
        "meta": "2026 · FULL-STACK · VOLUNTEER", "url": "skratza1dan.si",
        "summary": "Site for a scout-run holiday gift drive. Sign-up opens and closes from the dates in the call.",
        "stack": ["Astro", "React", "TypeScript"], "shot": "skratza1dan-domov.webp",
    },
    {
        "id": "zlet", "index": "03", "title": "Zlet 2025 info", "accent": "amber",
        "meta": "2025 · FULL-STACK", "url": "zlet.si",
        "summary": "Info hub for the national scout jamboree, opened from printed QR codes on weak connections.",
        "stack": ["HTML", "CSS", "JavaScript"], "shot": "zlet_info_page.webp",
    },
    {
        "id": "sttech", "index": "04", "title": "STtech", "accent": "cyan",
        "meta": "2026 · WEB DEVELOPMENT · CLIENT", "url": "sttech.si",
        "summary": "B2B site for an industrial electrical company, from PLC programming to maintenance.",
        "stack": ["WordPress", "SEO"], "shot": "sttech-website-01.webp",
    },
    {
        "id": "portfolio", "index": "05", "title": "nejcpodlogar.dev", "accent": "accent",
        "meta": "2026 · DESIGN & BUILD", "url": "nejcpodlogar.dev",
        "summary": "My portfolio: bilingual EN/SL, MDX case studies, a generated PDF CV and a few hidden toys.",
        "stack": ["Next.js", "Three.js", "Tailwind"], "shot": "portfolio-home.png",
    },
]

STRIP = {
    "index": "06", "title": "Scouts S.O.S Manual", "accent": "emerald",
    "meta": "2025 · FULL-STACK · DIPLOMA PROJECT",
    "summary": "An app for learning Morse code, semaphore and orientation, the skills every scout needs in the field.",
    "stack": ["Flutter", "Express", "PostgreSQL"], "cta": "github",
}
