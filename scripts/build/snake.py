"""A decorative, randomly filled contribution-style grid with a snake eating it.

The squares are random (the README caption says so). Six standout "fruit"
cells stand for projects; eating one makes the snake grow. The snake's route
is simulated here (nearest square first, around its own body) and played back
with SMIL, which keeps running inside GitHub's <img> sandbox.
"""
from __future__ import annotations

import random
from collections import deque

from . import content
from .svg import Doc

COLS, ROWS = 52, 7
CELL, GAP = 13, 3.5
PITCH = CELL + GAP
PAD_X, PAD_TOP, PAD_BOTTOM = 11, 34, 12
STEP_SECONDS = 0.06
PAUSE_SECONDS = 2.0
START_LENGTH = 4
EMPTY_SHARE = 0.45
OFFSCREEN = 14  # cells walked outside the grid on entry and exit
SEED = 2026

# (column, row) of each project fruit, matching FRUIT_LABELS.
FRUIT_CELLS = [(4, 2), (13, 5), (22, 1), (31, 4), (40, 2), (48, 5)]
FRUIT_LABELS = ["Sledi", "Škrat za 1 dan", "Zlet 2025", "STtech", "S.O.S", "nejcpodlogar.dev"]

LEVELS = {
    "light": ["#eef2f7", "#bfdbfe", "#93c5fd", "#3b82f6", "#1d4ed8"],
    "dark": ["#161b2e", "#1e3a8a", "#2563eb", "#3b82f6", "#7aa2ff"],
}
SNAKE_COLOR = {"light": "#d97706", "dark": "#f59e0b"}
FRUIT_COLOR = {"light": "#7c3aed", "dark": "#a78bfa"}
LABEL_COLOR = {"light": "#475569", "dark": "#b3bed1"}

Cell = tuple[int, int]


def _grid(rng: random.Random) -> dict[Cell, int]:
    grid = {}
    for col in range(COLS):
        for row in range(ROWS):
            if rng.random() >= EMPTY_SHARE:
                grid[(col, row)] = rng.choices([1, 2, 3, 4], weights=[5, 4, 2, 1])[0]
    for cell in FRUIT_CELLS:
        grid.pop(cell, None)
    return grid


def _first_step(head: Cell, targets: set[Cell], blocked: set[Cell], rng: random.Random) -> Cell | None:
    """BFS to the nearest target; returns the first move on that route."""
    first: dict[Cell, Cell] = {head: head}
    queue = deque([head])
    while queue:
        cell = queue.popleft()
        if cell in targets:
            return first[cell]
        col, row = cell
        moves = [(col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)]
        rng.shuffle(moves)
        for nxt in moves:
            if nxt in first or nxt in blocked or not (0 <= nxt[0] < COLS and 0 <= nxt[1] < ROWS):
                continue
            first[nxt] = nxt if cell == head else first[cell]
            queue.append(nxt)
    return None


def _free_neighbour(head: Cell, blocked: set[Cell], rng: random.Random) -> Cell | None:
    """When the body walls off every target, wander one step and try again."""
    col, row = head
    moves = [(col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)]
    rng.shuffle(moves)
    return next((m for m in moves if m not in blocked and 0 <= m[0] < COLS and 0 <= m[1] < ROWS), None)


def _simulate(grid: dict[Cell, int], rng: random.Random) -> tuple[list[Cell], dict[Cell, int], list[int]]:
    """Returns the head route, the step each cell is eaten at, and the step each growth happens."""
    entry_row = 3
    route: list[Cell] = [(col, entry_row) for col in range(-OFFSCREEN, 0)]
    head = (0, entry_row)
    route.append(head)
    length = START_LENGTH
    remaining = set(grid) | set(FRUIT_CELLS)
    eaten_at: dict[Cell, int] = {}
    growth_steps: list[int] = []

    def eat(cell: Cell) -> None:
        nonlocal length
        if cell in remaining:
            remaining.discard(cell)
            eaten_at[cell] = len(route) - 1
            if cell in FRUIT_CELLS:
                length += 1
                growth_steps.append(len(route) - 1)

    def advance(targets: set[Cell]) -> bool:
        nonlocal head
        # The tail cell frees up on this same step, so it is not an obstacle.
        body = set(route[-length + 1:-1])
        step = _first_step(head, targets, body, rng) or _free_neighbour(head, body, rng)
        step = step or _first_step(head, targets, set(), rng)
        if step is None:
            return False
        head = step
        route.append(head)
        return True

    eat(head)
    while remaining and advance(remaining):
        eat(head)
    # Find a way to the right edge around the body, then leave along that row.
    right_edge = {(COLS - 1, row) for row in range(ROWS)}
    while head not in right_edge and advance(right_edge):
        pass
    col, row = head
    route.extend((c, row) for c in range(col + 1, COLS + OFFSCREEN + length))
    return route, eaten_at, growth_steps


def _centre(cell: Cell) -> tuple[float, float]:
    return PAD_X + cell[0] * PITCH + CELL / 2, PAD_TOP + cell[1] * PITCH + CELL / 2


def snake(mode: str) -> str:
    rng = random.Random(SEED)
    grid = _grid(rng)
    route, eaten_at, growth_steps = _simulate(grid, rng)

    width = round(PAD_X * 2 + COLS * PITCH - GAP)
    height = round(PAD_TOP + ROWS * PITCH - GAP + PAD_BOTTOM)
    doc = Doc(width, height, "Decorative grid of random squares with project fruit and a snake eating them. Not real activity.")
    levels, fruit, snake_colour = LEVELS[mode], FRUIT_COLOR[mode], SNAKE_COLOR[mode]

    steps = len(route) - 1
    cycle = steps * STEP_SECONDS + PAUSE_SECONDS
    refill = 0.985

    def at(step: int) -> float:
        return step * STEP_SECONDS / cycle

    def eaten_fill(cell: Cell, colour: str) -> str:
        return (f'<animate attributeName="fill" dur="{cycle:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                f'values="{colour};{levels[0]};{colour}" keyTimes="0;{at(eaten_at[cell]):.4f};{refill}"/>')

    for col in range(COLS):
        for row in range(ROWS):
            cell = (col, row)
            x, y = PAD_X + col * PITCH, PAD_TOP + row * PITCH
            rect = f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="3"'
            level = grid.get(cell, 0)
            if cell in FRUIT_CELLS or level == 0:
                doc.add(f'{rect} fill="{levels[0]}"/>')
            else:
                doc.add(f'{rect} fill="{levels[level]}">{eaten_fill(cell, levels[level])}</rect>')

    doc.style("@keyframes glow{0%,100%{opacity:.15}50%{opacity:.55}}")
    for index, cell in enumerate(FRUIT_CELLS):
        cx, cy = _centre(cell)
        eaten = at(eaten_at[cell])
        hide = (f'<animate attributeName="opacity" dur="{cycle:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                f'values="1;0;1" keyTimes="0;{eaten:.4f};{refill}"/>')
        doc.add(
            f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="{fruit}" style="animation:glow 1.8s ease-in-out {index * 0.3:.1f}s infinite"/>'
            f'<rect x="{cx - 7.5:.1f}" y="{cy - 7.5:.1f}" width="15" height="15" rx="4.5" fill="{fruit}"/>'
            f'<rect x="{cx - 2.5:.1f}" y="{cy - 2.5:.1f}" width="5" height="5" rx="1.5" fill="#fff" opacity=".85"/>{hide}</g>'
        )
        # Burst ring when the snake eats it.
        burst = f'dur="{cycle:.2f}s" repeatCount="indefinite" keyTimes="0;{eaten:.4f};{min(eaten + 0.02, 0.98):.4f};1"'
        doc.add(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="none" stroke="{fruit}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="6;6;22;22" {burst}/>'
            f'<animate attributeName="opacity" values="0;1;0;0" {burst}/></circle>'
        )
        # Label above the grid; dims once eaten.
        doc.add(f'<g><animate attributeName="opacity" dur="{cycle:.2f}s" repeatCount="indefinite" '
                f'calcMode="discrete" values="1;.35;1" keyTimes="0;{eaten:.4f};{refill}"/>')
        doc.text(cx, 18, FRUIT_LABELS[index], font="mono", size=10.5, fill=LABEL_COLOR[mode], anchor="middle")
        doc.add("</g>")
        doc.add(f'<rect x="{cx - 0.5:.1f}" y="23" width="1" height="{PAD_TOP - 26 + cell[1] * PITCH:.1f}" fill="{fruit}" opacity=".18"/>')

    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in map(_centre, route))
    max_length = START_LENGTH + len(FRUIT_CELLS)
    for segment in range(max_length - 1, -1, -1):
        size = CELL if segment == 0 else max(CELL - 1.5 - segment * 0.45, 7)
        opacity = 1 - segment * 0.07
        delay = segment * STEP_SECONDS
        # Segments past the starting length appear as the snake grows.
        if segment < START_LENGTH:
            grow = ""
        else:
            appears = growth_steps[segment - START_LENGTH] * STEP_SECONDS
            shown = (appears - delay) / cycle
            grow = (f'<animate attributeName="opacity" dur="{cycle:.2f}s" begin="{delay:.3f}s" repeatCount="indefinite" '
                    f'calcMode="discrete" values="0;{opacity:.2f};0" keyTimes="0;{max(shown, 0.001):.4f};{refill}"/>')
        doc.add(
            f'<rect x="{-size / 2:.1f}" y="{-size / 2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size / 2.6:.1f}" '
            f'fill="{snake_colour}" opacity="{opacity:.2f}" visibility="hidden">'
            f'<set attributeName="visibility" to="visible" begin="{delay:.3f}s"/>{grow}'
            f'<animateMotion path="{path}" dur="{cycle:.2f}s" begin="{delay:.3f}s" repeatCount="indefinite" '
            f'calcMode="linear" keyPoints="0;1;1" keyTimes="0;{steps * STEP_SECONDS / cycle:.4f};1"/></rect>'
        )
    return doc.render()
