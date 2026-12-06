"""Regenerate every image in ../assets.

    python3 scripts/build_assets.py

Needs fontTools (with brotli) and Pillow. Copy lives in scripts/build/content.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import cards, content, hero, snake, work  # noqa: E402
from build.svg import THEMES  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets"


def write(name: str, svg: str) -> None:
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    print(f"{path.stat().st_size / 1024:7.1f} KB  assets/{name}")


def main() -> None:
    for mode, theme in THEMES.items():
        write(f"header-{mode}.svg", hero.header(theme))
        write(f"footer-{mode}.svg", hero.footer(theme))
        for key, label, color, pulse in content.BUTTONS:
            write(f"buttons/{key}-{mode}.svg", cards.button(theme, label, color, pulse))
        for key, (number, title) in content.SECTIONS.items():
            write(f"sections/{key}-{mode}.svg", cards.section_title(theme, number, title))
        write(f"projects/sledi-{mode}.svg", work.featured(theme, content.FEATURED))
        for project in content.GRID:
            write(f"projects/{project['id']}-{mode}.svg", work.grid_card(theme, project))
        write(f"projects/sos-{mode}.svg", work.strip(theme, content.STRIP))
        write(f"snake-{mode}.svg", snake.snake(mode))
    write("terminal.svg", hero.terminal())


if __name__ == "__main__":
    main()
