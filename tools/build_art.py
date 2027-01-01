"""Draw the static art of the profile README into assets/.

    python3 tools/build_art.py

The hero, one card for each project, one card for each step of the career, and
the kit. Each card is a header (mark, name, kicker, dates) over a small looping
scene. Change the data below, run the script again and commit what it writes.
Every period in a scene divides one short loop, so render_loops.py can close it without a jump.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from brand import (
    BG,
    CREAM,
    EDGE,
    GOLD,
    GOLD_DIM,
    MUTED,
    PANEL,
    RED,
    RED_BRIGHT,
    ROOT,
    card_back,
    card_edge,
    esc,
    mono_width,
    slab_title,
    finish,
    svg_open,
)

ASSETS = ROOT / "assets"
ICONS = json.loads((ROOT / "tools" / "icons.json").read_text())["icons"]
AMBER = "#d9822b"

# Marks, drawn on a 32 x 32 grid.

BOW = (
    f'<path fill="{RED}" d="M9.2 25.4 15 27.2v1.8l-5.8 1.8zM22.8 25.4 17 27.2v1.8l5.8 1.8z'
    'M15.2 26.6h1.6a.6.6 0 0 1 .6.6v1.8a.6.6 0 0 1-.6.6h-1.6a.6.6 0 0 1-.6-.6v-1.8a.6.6 0 0 1 .6-.6z"/>'
)

# The foal of juan-nano: its head is the mark, and the whole of it stands on the balcony of the scene.

FOAL_HEAD = (
    f'<path fill="{GOLD}" class="ear" d="M20.15 6.6L19.75 3.9L20.5 3.5L21.55 5.35L21.1 5.65ZM21.75 5.45L21.9 3.3L22.7 2.7L23.6 4.4L23.45 5.55Z"/>'
    f'<path fill="{GOLD}" d="M19.45 7.2L17.92 6.35L18.27 8.48L17.13 7.8L17.55 9.96L16.33 9.25L16.82 11.45L15.53 10.71L16.55 13.15Z"/>'
    f'<path fill="{GOLD}" stroke="{BG}" stroke-width=".36" d="M22.1 6.1L23.3 5.95L24.55 7.05L25.35 8.3L25.1 9.2L24.2 8.5L23.7 9.1L22.6 8Z"/>'
    f'<path class="eye" fill="{RED}" d="M22.6 9.7L24.9 10.9L24.35 11.75L22.8 11.1Z"/>'
    f'<path fill="{BG}" d="M26.7 12.1L27.4 12.35L26.95 12.95Z"/>'
)
FOAL_BOW = (
    f'<g transform="translate(21.3 15.1) rotate(-8)" fill="{RED}" stroke="{BG}">'
    '<path stroke-width=".7" stroke-linejoin="round" paint-order="stroke" d="M-2.6 -1.45L-0.3 -0.5L-0.3 0.5L-2.6 1.45ZM2.6 -1.45L0.3 -0.5L0.3 0.5L2.6 1.45Z"/>'
    '<rect x="-.72" y="-.72" width="1.44" height="1.44" rx=".28" stroke-width=".3"/></g>'
)
FOAL_ON_BALCONY = (
    f'<path fill="{GOLD}" class="tail" d="M7.1 15.1L5.6 13.3L3.6 13.1L2.4 14.6L1.3 15.1L2.7 15.7L2.5 16.9L4 16.2L4.8 15.3L6.4 16.9Z"/>'
    f'<path fill="{GOLD}" d="M6.9 15.9L8.6 14.2L11 13.9L15.2 14.5L17.3 13.2L18.7 10.2L20 7.4L21.3 6.2L23.1 6.1L24.5 7.2L26 9.5'
    'L27.9 11.6L28.3 12.9L27.7 14L26.4 14.3L24.9 13.5L23.6 13.6L22.7 14.4L22.9 16.6L22.1 18.9L19.4 20.3'
    'L12.5 19.7L8.5 19.2L6.9 17.8ZM6.75 17.4L10.85 17.4L9.55 20.4L8.45 22.4L8.83 26.3L7.65 26.3L7.1 22.3'
    'L7.3 20.8ZM7.53 26.65L8.87 26.65L9.35 28.1L7.3 28.1ZM9.85 17.4L13.95 17.4L12.65 20.4L11.55 22.4'
    'L11.93 26.3L10.75 26.3L10.2 22.3L10.4 20.8ZM10.63 26.65L11.97 26.65L12.45 28.1L10.4 28.1ZM16.15 17.4'
    'L19.05 17.4L18.33 22.2L18.1 26.3L17 26.3L16.83 22.2ZM16.83 26.65L18.17 26.65L18.65 28.1L16.6 28.1Z'
    'M19.25 17.4L22.15 17.4L21.43 22.2L21.2 26.3L20.1 26.3L19.93 22.2ZM19.93 26.65L21.27 26.65L21.75 28.1'
    'L19.7 28.1Z"/>'
    + FOAL_HEAD +
    f'<path fill="{BG}" d="M2.8 16.76H29.2V18.24H2.8ZM6.19 17.1h1.02V28.1h-1.02ZM9.29 17.1h1.02V28.1h-1.02ZM9.8 18.93L10.82 20.1'
    'L9.8 21.27L8.78 20.1ZM9.8 20.53L10.82 21.7L9.8 22.87L8.78 21.7ZM12.39 17.1h1.02V28.1h-1.02ZM15.49 17.1'
    'h1.02V28.1h-1.02ZM16 18.93L17.02 20.1L16 21.27L14.98 20.1ZM16 20.53L17.02 21.7L16 22.87L14.98 21.7Z'
    'M18.59 17.1h1.02V28.1h-1.02ZM21.69 17.1h1.02V28.1h-1.02ZM22.2 18.93L23.22 20.1L22.2 21.27L21.18 20.1Z'
    'M22.2 20.53L23.22 21.7L22.2 22.87L21.18 21.7ZM24.79 17.1h1.02V28.1h-1.02Z"/>'
    f'<path fill="{CREAM}" d="M6.53 17.1h0.34V28.1h-0.34ZM9.63 17.1h0.34V28.1h-0.34ZM9.8 19.38L10.38 20.1L9.8 20.82L9.22 20.1Z'
    'M9.8 20.98L10.38 21.7L9.8 22.42L9.22 21.7ZM12.73 17.1h0.34V28.1h-0.34ZM15.83 17.1h0.34V28.1h-0.34Z'
    'M16 19.38L16.58 20.1L16 20.82L15.42 20.1ZM16 20.98L16.58 21.7L16 22.42L15.42 21.7ZM18.93 17.1h0.34V28.1'
    'h-0.34ZM22.03 17.1h0.34V28.1h-0.34ZM22.2 19.38L22.78 20.1L22.2 20.82L21.62 20.1ZM22.2 20.98L22.78 21.7'
    'L22.2 22.42L21.62 21.7ZM25.13 17.1h0.34V28.1h-0.34ZM3.3 17.1h.75V28.1h-.75ZM27.95 17.1h.75V28.1h-.75Z"/>'
    f'<rect x="2.8" y="17.1" width="26.4" height=".8" rx=".4" fill="{CREAM}"/>'
    f'<rect x="2.2" y="28.1" width="27.6" height="1" fill="{CREAM}"/>'
    + FOAL_BOW
)

MARKS = {
    "hen": (
        f'<path fill="{RED}" d="M8.6 9.4 8 3.8l2.8 1.6L12.2.8l2.6 3.4L18 2l-.2 4.8 2.6.8-2 2.2z"/>'
        f'<path fill="{GOLD}" d="M6.4 10.4 12.6 7.6l7.4 1.2 3.4 3.4 6.2 2-5.8 1.8-.4 3.6-3.2 3.2-4.8 1.6'
        '-3.4-1-2.8 2.2-.4-3.4L5 22l1.2-3.4-3-1.6L5 14.8 3.4 12.6z"/>'
        f'<path id="eye" fill="{BG}" d="M14.2 11.8 19.4 13.2l-.9 1.5-3.9-1.2z"/>'
        f'<path fill="{RED}" d="M20.4 17.6l3.2.6-.6 3.8-1.8 1.2-1.4-2z"/>'
        f'<g transform="translate(-1.2 0)">{BOW}</g>'
    ),
    "wolf": (
        f'<path fill="{GOLD}" d="M8 1.6 12.7 7.4 16 6.5l3.3.9L24 1.6l1.5 7.6 2.9 4.3-3.6 1.2 1.1 2.9-4.2.2'
        '-2.5 4.6L16 24l-3.2-1.6-2.5-4.6-4.2-.2 1.1-2.9-3.6-1.2 2.9-4.3z"/>'
        f'<path fill="{BG}" d="M9.9 11.2 14.5 13.3l-1 1.3-3.1-1.2zM22.1 11.2 17.5 13.3l1 1.3 3.1-1.2z'
        'M14.3 20.6h3.4L16 22.7z"/>' + BOW
    ),
    "3ds": (
        f'<path fill="{GOLD}" d="M6.6 1h18.8a2 2 0 0 1 2 2v10.4H4.6V3a2 2 0 0 1 2-2z'
        'M4.6 16.6h22.8V29a2 2 0 0 1-2 2H6.6a2 2 0 0 1-2-2z"/>'
        f'<path fill="{BG}" d="M8 3.4h16v8H8zM10.4 18.4h11.2v8.6H10.4zM8.4 18.2a1.35 1.35 0 1 1 0 .01z'
        'M6.9 24h1v-1h1v1h1v1h-1v1h-1v-1h-1zM23.8 19.2a.7.7 0 1 1 0 .01zM23.8 22a.7.7 0 1 1 0 .01z'
        'M22.4 20.6a.7.7 0 1 1 0 .01zM25.2 20.6a.7.7 0 1 1 0 .01z"/>'
        f'<path fill="{RED}" d="M10.6 5.6 14.6 7.4l-.8 1.2-2.9-1.1zM21.4 5.6 17.4 7.4l.8 1.2 2.9-1.1z'
        'M10.4 13 15 14.3v1.5l-4.6 1.3zM21.6 13 17 14.3v1.5l4.6 1.3z'
        'M15.2 14h1.6a.5.5 0 0 1 .5.5v1.1a.5.5 0 0 1-.5.5h-1.6a.5.5 0 0 1-.5-.5v-1.1a.5.5 0 0 1 .5-.5z"/>'
    ),
    "metronome": (
        f'<path fill="{GOLD}" d="M12.4 3h7.2a1.6 1.6 0 0 1 1.56 1.24L26.9 28.6A2 2 0 0 1 24.95 31H7.05A2 2 0 0 1 5.1 28.6'
        'L10.84 4.24A1.6 1.6 0 0 1 12.4 3z"/>'
        f'<path fill="{BG}" d="M12.7 5.4h6.6L22.9 20.4H9.1zM9.2 28.4h13.6v.9H9.2z"/>'
        f'<g class="arm" transform="rotate(20 16 22)"><path stroke="{BG}" stroke-width="2.2" stroke-linecap="round" d="M16 20.4V1.6"/>'
        f'<path stroke="{CREAM}" stroke-width="1.1" stroke-linecap="round" d="M16 20.4V1.6"/>'
        f'<path fill="{CREAM}" stroke="{BG}" stroke-width=".55" d="M14 5h4l-.7 3.6h-2.6z"/></g>'
        f'<path fill="{GOLD}" d="M9.1 20.4h13.8l.5 2.2H8.6z"/>'
        f'<path fill="{RED}" d="M10.8 13.4 15.2 15.4l-.9 1.4-3.2-1.3zM21.2 13.4 16.8 15.4l.9 1.4 3.2-1.3z'
        'M10.2 22.5 15 23.9v1.5l-4.8 1.4zM21.8 22.5 17 23.9v1.5l4.8 1.4z'
        'M15.2 23.5h1.6a.5.5 0 0 1 .5.5v1.3a.5.5 0 0 1-.5.5h-1.6a.5.5 0 0 1-.5-.5V24a.5.5 0 0 1 .5-.5z"/>'
    ),
    "foal": (
        '<g transform="translate(-27.5 -3.5) scale(2)">'
        f'<path fill="{GOLD}" d="M17 13.9L17.3 13.2L18.7 10.2L20 7.4L21.3 6.2L23.1 6.1L24.5 7.2L26 9.5L27.9 11.6L28.3 12.9L27.7 14'
        'L26.4 14.3L24.9 13.5L23.6 13.6L22.7 14.4L22.8 15.6L21.2 17.2Z"/>'
        + FOAL_HEAD + FOAL_BOW + '</g>'
    ),
    "phone": (
        f'<path fill="{GOLD}" d="M7.4 3.6h4.4l2.2 6.2-3 2.2c1.6 3.6 4.4 6.4 8 8l2.2-3 6.2 2.2v4.4'
        'a3 3 0 0 1-3 3C13.4 27.6 4.4 18.6 4.4 6.6a3 3 0 0 1 3-3z"/>'
        f'<path fill="none" stroke="{RED}" stroke-width="2.2" stroke-linecap="round" d="M19 3.6a9.4 9.4 0 0 1 9.4 9.4'
        'M19 8.4a4.6 4.6 0 0 1 4.6 4.6"/>'
    ),
    "bot": (
        f'<path d="M16 3v4" stroke="{RED}" stroke-width="2"/><circle cx="16" cy="3" r="2.2" fill="{RED}"/>'
        f'<rect x="5" y="8" width="22" height="18" rx="4" fill="{GOLD}"/>'
        f'<rect x="2" y="14" width="3" height="7" rx="1" fill="{GOLD_DIM}"/><rect x="27" y="14" width="3" height="7" rx="1" fill="{GOLD_DIM}"/>'
        f'<path fill="{BG}" d="M9.4 13.4 14 15.2l-.8 1.3-3.2-1.1zM22.6 13.4 18 15.2l.8 1.3 3.2-1.1zM11 20.4h10v2H11z"/>'
    ),
    "cap": (
        f'<path fill="{GOLD_DIM}" d="M8 14v6.4c0 2.2 3.6 4.4 8 4.4s8-2.2 8-4.4V14l-8 3.6z"/>'
        f'<path fill="{GOLD}" d="M16 5 30.5 11.4 16 17.8 1.5 11.4z"/>'
        f'<path d="M27 13v8.4" stroke="{RED}" stroke-width="1.8"/><circle cx="27" cy="22.6" r="2" fill="{RED}"/>'
    ),
    "drone": (
        f'<path d="M7 9l18 14M25 9 7 23" stroke="{GOLD_DIM}" stroke-width="2.6"/>'
        f'<rect x="11" y="12" width="10" height="8" rx="2.4" fill="{GOLD}"/>'
        f'<circle cx="16" cy="16" r="1.6" fill="{RED}"/>'
        f'<g fill="{GOLD}"><ellipse cx="7" cy="9" rx="5.4" ry="1.6"/><ellipse cx="25" cy="9" rx="5.4" ry="1.6"/>'
        '<ellipse cx="7" cy="23" rx="5.4" ry="1.6"/><ellipse cx="25" cy="23" rx="5.4" ry="1.6"/></g>'
    ),
    "spark": (
        f'<path fill="{GOLD}" d="M13 2c.8 6.6 3.4 9.2 10 10-6.6.8-9.2 3.4-10 10-.8-6.6-3.4-9.2-10-10 6.6-.8 9.2-3.4 10-10z"/>'
        f'<path fill="{RED}" d="M24 18c.4 3.4 1.8 4.8 5.2 5.2-3.4.4-4.8 1.8-5.2 5.2-.4-3.4-1.8-4.8-5.2-5.2 3.4-.4 4.8-1.8 5.2-5.2z"/>'
    ),
    "sun": (
        f'<circle cx="16" cy="11" r="5" fill="{GOLD}"/>'
        f'<path stroke="{GOLD}" stroke-width="2" stroke-linecap="round" d="M16 2v2M16 18v2M7 11h2M23 11h2M9.6 4.6l1.4 1.4M21 16l1.4 1.4M22.4 4.6 21 6M11 16l-1.4 1.4"/>'
        f'<path fill="{GOLD_DIM}" d="M5 22h22l2.4 7H2.6z"/>'
        f'<path stroke="{BG}" stroke-width="1" d="M11.4 22l-1 7M20.6 22l1 7M3.8 25.6h24.4"/>'
        f'<path fill="{RED}" d="M14.4 17.4h3.2v4.6h-3.2z"/>'
    ),
}


def glide(name: str, points: list[tuple[float, float]], dur: float, delay: float = 0.0,
          at: list[float] | None = None) -> tuple[str, str]:
    """A dot that travels through points, as CSS: SMIL's animateMotion costs a layout each frame.

    Returns the keyframes and the style for the element. `at` gives the share of the loop at which
    each point is reached; by default the dot keeps one speed, as animateMotion does. The delay is
    a phase: the loop is already running when the image opens, with no dot parked at the origin.
    """
    if at is None:
        legs = [math.dist(a, b) for a, b in zip(points, points[1:])]
        total = sum(legs) or 1
        at, run = [0.0], 0.0
        for leg in legs:
            run += leg
            at.append(run / total)
    frames = "".join(f"{t * 100:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for t, (x, y) in zip(at, points))
    style = f"animation:{name} {dur}s linear infinite;animation-delay:-{delay % dur:.2f}s"
    return f"\n@keyframes {name}{{{frames}}}", style


def mark(name: str, x: float, y: float, scale: float, attrs: str = "") -> str:
    return f'<g transform="translate({x} {y}) scale({scale})"><g{attrs}>{MARKS[name]}</g></g>\n'


# The title card.

def hero() -> str:
    w, h = 1280, 440
    command = '$ git commit -m "in codice speramus"'
    typed = mono_width(command, 34)
    steps = len(command)
    css = f"""
.kicker{{font:500 21px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:6px}}
.line{{font:500 34px Mono,ui-monospace,monospace;fill:{CREAM}}}
.sub{{font:500 26px Sans,system-ui,sans-serif;fill:{MUTED}}}
.box{{transform-box:fill-box;transform-origin:center}}
#logo{{animation:arrive .6s cubic-bezier(.2,.8,.2,1) both}}
#kicker{{animation:rise .5s .25s ease-out both}}
#title{{animation:slam .32s .35s cubic-bezier(.3,1.6,.5,1) both}}
#rule{{transform-origin:left;transform-box:fill-box;animation:grow .5s .8s ease-out both}}
#cover{{animation:type 1.8s 1s steps({steps},end) both}}
#cursor{{animation:type 1.8s 1s steps({steps},end) both,blink 1s 2.8s steps(1) infinite}}
#cover,#cursor{{transform:translateX({typed:.1f}px)}}
#sub{{animation:rise .6s 3s ease-out both}}
#eye{{animation:glint 9s 3s infinite}}
@keyframes arrive{{from{{opacity:0;transform:scale(.86)}}}}
@keyframes slam{{from{{opacity:0;transform:scale(1.25)}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
@keyframes type{{from{{transform:translateX(0)}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(10px)}}}}
@keyframes glint{{0%,8%{{fill:{BG}}}2%,5%{{fill:{RED}}}}}"""
    out = svg_open(
        w, h,
        "Sergio de Iscar: full stack developer and AI engineer.",
        "A gold hen in profile with a red comb and a red bow tie. The name Sergio de Iscar in gold slab "
        "letters. The command git commit -m \"in codice speramus\" types itself out. "
        "Full stack developer and AI engineer.",
        css, ("Slab", "Mono", "Sans"),
    )
    out += card_back(w, h, texture=False)
    out += '<g clip-path="url(#card)">\n'
    out += mark("hen", 92, 92, 8, ' id="logo" class="box"')
    out += '<text id="kicker" class="kicker" x="404" y="104">FULL STACK DEVELOPER · AI ENGINEER</text>\n'
    out += '<g id="title" class="box">' + slab_title(400, 206, "SERGIO DE ISCAR", 84, shadow=7) + "</g>\n"
    out += f'<rect id="rule" x="402" y="234" width="110" height="6" fill="{RED}"/>\n'
    out += (
        f'<text class="line" x="400" y="298"><tspan fill="{RED}">$</tspan>'
        f'{esc(command[1:])}</text>\n'
    )
    out += f'<rect id="cover" x="400" y="264" width="{typed + 60:.0f}" height="46" fill="{BG}"/>\n'
    out += f'<rect id="cursor" x="400" y="268" width="19" height="38" fill="{GOLD}"/>\n'
    out += '<text id="sub" class="sub" x="400" y="354">AI agents, automation, and the software around them.</text>\n'
    out += f'<rect width="{w}" height="{h}" fill="url(#vignette)"/>'
    out += f'<rect width="{w}" height="{h}" filter="url(#grain)" opacity=".07"/>\n</g>\n'
    return out + card_edge(w, h)


# Scenes: 592 x 260, drawn in the card's lower panel. Each is (css, svg).

def pixel_hen(x: float, y: float, px: float) -> str:
    rows = ["....rr..", "...gggg.", "..ggkgoo", "g.gggg..", "gggggg..", ".ggggg..", "..o.o..."]
    cols = {"g": GOLD, "r": RED, "k": BG, "o": AMBER}
    out = []
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                out.append(f'<rect x="{x + i * px:.1f}" y="{y + j * px:.1f}" width="{px + .1:.1f}" height="{px + .1:.1f}" fill="{cols[c]}"/>')
    return "".join(out)


def scene_wolf():
    css = """
.b{opacity:0}
.b1{animation:b1 8s infinite}.b2{animation:b2 8s infinite}.b3{animation:b3 8s infinite}.b4{animation:b4 8s infinite}
@keyframes b1{0%,4%{opacity:0;transform:translateY(6px)}8%,90%{opacity:1;transform:none}96%,100%{opacity:0}}
@keyframes b2{0%,16%{opacity:0;transform:translateY(6px)}20%,90%{opacity:1;transform:none}96%,100%{opacity:0}}
@keyframes b3{0%,40%{opacity:0;transform:translateY(6px)}44%,90%{opacity:1;transform:none}96%,100%{opacity:0}}
@keyframes b4{0%,56%{opacity:0;transform:translateY(6px)}60%,90%{opacity:1;transform:none}96%,100%{opacity:0}}
.pulse{animation:pulse 1.6s ease-in-out infinite}
.wait{animation:wait 1s steps(1) infinite}
.work{transform-box:fill-box;transform-origin:left;animation:work 4s ease-in-out infinite}
.usage{transform-box:fill-box;transform-origin:left;animation:usage 8s ease-out infinite}
.caret{animation:wait 1s steps(1) infinite}
@keyframes pulse{50%{opacity:.3}}
@keyframes wait{50%{opacity:0}}
@keyframes work{0%{transform:scaleX(.05)}80%,100%{transform:scaleX(1)}}
@keyframes usage{0%{transform:scaleX(0)}70%,100%{transform:scaleX(1)}}"""
    s = []
    s.append(f'<rect x="44" y="26" width="108" height="208" rx="18" fill="{BG}" stroke="{MUTED}" stroke-width="3"/>')
    s.append(f'<rect x="84" y="36" width="28" height="5" rx="2.5" fill="{EDGE}"/>')
    s.append(f'<rect class="b b1" x="80" y="56" width="60" height="20" rx="8" fill="{GOLD}"/>')
    s.append(f'<g class="b b2"><rect x="56" y="86" width="76" height="40" rx="8" fill="{EDGE}"/>'
             f'<rect x="64" y="96" width="50" height="5" rx="2" fill="{MUTED}"/><rect x="64" y="108" width="36" height="5" rx="2" fill="{MUTED}"/></g>')
    s.append(f'<rect class="b b3" x="88" y="136" width="52" height="20" rx="8" fill="{GOLD}"/>')
    s.append(f'<g class="b b4"><rect x="56" y="166" width="84" height="52" rx="8" fill="{EDGE}"/>'
             f'<path d="M66 192l8 8 14-16" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    s.append(f'<path d="M160 130H244" stroke="{EDGE}" stroke-width="3" stroke-dasharray="6 6"/>')
    kf, up = glide("up", [(160, 124), (244, 124)], 1.6)
    css += kf
    kf, down = glide("down", [(244, 136), (160, 136)], 1.6, delay=.8)
    css += kf
    s.append(f'<circle r="5" fill="{GOLD}" style="{up}"/>')
    s.append(f'<circle r="5" fill="{RED_BRIGHT}" style="{down}"/>')
    s.append(f'<rect x="252" y="26" width="306" height="208" rx="12" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>')
    for i in range(4):
        y = 42 + i * 40
        s.append(f'<rect x="266" y="{y}" width="278" height="30" rx="7" fill="{PANEL}"/>')
        s.append(f'<rect x="306" y="{y + 11}" width="190" height="8" rx="4" fill="{EDGE}"/>')
    s.append(f'<circle class="pulse" cx="285" cy="57" r="7" fill="{GOLD}"/>')
    s.append(f'<rect class="work" x="306" y="53" width="190" height="8" rx="4" fill="{GOLD}"/>')
    s.append(f'<circle class="wait" cx="285" cy="97" r="7" fill="{RED_BRIGHT}"/>')
    s.append(f'<rect x="306" y="93" width="110" height="8" rx="4" fill="#5a1a22"/>')
    s.append(f'<rect x="508" y="89" width="14" height="14" rx="3" fill="{GOLD}"/><rect x="526" y="89" width="14" height="14" rx="3" fill="none" stroke="{RED}" stroke-width="2"/>')
    s.append(f'<path d="M278 137l5 5 9-10" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<rect x="306" y="133" width="190" height="8" rx="4" fill="{GOLD_DIM}"/>')
    s.append(f'<path d="M279 171l6 6-6 6" fill="none" stroke="{GOLD}" stroke-width="2.6"/>')
    s.append(f'<rect class="caret" x="292" y="180" width="10" height="3" fill="{GOLD}"/>')
    s.append(f'<rect x="306" y="173" width="60" height="8" rx="4" fill="{EDGE}"/>')
    s.append(f'<rect x="266" y="212" width="278" height="8" rx="4" fill="{PANEL}"/>')
    s.append(f'<rect class="usage" x="266" y="212" width="222" height="8" rx="4" fill="{GOLD}"/>')
    s.append(f'<rect x="488" y="206" width="3" height="20" fill="{RED}"/>')
    return css, "".join(s)


def scene_3ds():
    bars = []
    import random
    rnd = random.Random(3)
    heights = [rnd.randint(10, 44) for _ in range(20)]
    heights[7] = 60
    for k in range(2):
        for i, hgt in enumerate(heights):
            x = 400 + k * 120 + i * 6
            bars.append(f'<rect x="{x}" y="{230 - hgt}" width="4" height="{hgt}" fill="{RED if hgt > 50 else GOLD}"/>')
    css = """
.jump{animation:jump 1.2s cubic-bezier(.3,.7,.4,1) infinite}
.ground{animation:ground .6s linear infinite}
.frames{animation:frames 3s linear infinite}
.press{animation:press 1.2s steps(1) infinite}
.w1{animation:wave 1.5s infinite}.w2{animation:wave 1.5s .25s infinite}.w3{animation:wave 1.5s .5s infinite}
.cursor{animation:blink 1s steps(1) infinite}
@keyframes jump{0%,100%{transform:translateY(0)}45%{transform:translateY(-30px)}}
@keyframes ground{to{stroke-dashoffset:-14}}
@keyframes frames{to{transform:translateX(-120px)}}
@keyframes press{0%,15%{fill:#c2152f}16%,100%{fill:#0c0b09}}
@keyframes wave{0%,100%{opacity:.15}30%{opacity:1}}
@keyframes blink{50%{opacity:0}}"""
    s = []
    s.append(f'<rect x="30" y="58" width="176" height="112" rx="8" fill="{BG}" stroke="{MUTED}" stroke-width="3"/>')
    s.append(f'<path d="M18 176h200l-12 14H30z" fill="{EDGE}"/>')
    for i, wdt in enumerate([90, 124, 70, 112, 56]):
        s.append(f'<rect x="{46 + (12 if i in (1, 2) else 0)}" y="{74 + i * 17}" width="{wdt}" height="6" rx="3" fill="{GOLD if i == 3 else EDGE}"/>')
    s.append(f'<rect class="cursor" x="108" y="142" width="10" height="9" fill="{GOLD}"/>')
    s.append(f'<path class="w1" d="M262 120a10 10 0 0 1 0 20" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path class="w2" d="M266 108a22 22 0 0 1 0 44" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path class="w3" d="M270 96a34 34 0 0 1 0 68" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>')
    kf, beam = glide("beam", [(300, 130), (350, 130)], 1.2)
    css += kf
    s.append(f'<circle r="4" fill="{RED_BRIGHT}" style="{beam}"/>')
    s.append(f'<rect x="364" y="14" width="196" height="114" rx="10" fill="{GOLD}"/>')
    s.append(f'<rect x="378" y="26" width="168" height="90" fill="{BG}"/>')
    s.append(f'<path class="ground" d="M378 106H546" stroke="{GOLD_DIM}" stroke-width="3" stroke-dasharray="8 6"/>')
    s.append(f'<g class="jump">{pixel_hen(446, 76, 3.4)}</g>')
    s.append(f'<rect x="364" y="128" width="196" height="8" fill="{GOLD_DIM}"/>')
    s.append(f'<rect x="364" y="136" width="196" height="112" rx="10" fill="{GOLD}"/>')
    s.append('<clipPath id="bottom"><rect x="400" y="148" width="120" height="88"/></clipPath>')
    s.append(f'<rect x="400" y="148" width="120" height="88" fill="{BG}"/>')
    s.append(f'<g clip-path="url(#bottom)"><g class="frames">{"".join(bars)}</g>'
             f'<path d="M400 186H520" stroke="{RED_BRIGHT}" stroke-width="1.6" stroke-dasharray="4 3"/></g>')
    s.append(f'<circle cx="382" cy="160" r="8" fill="{BG}"/>')
    s.append(f'<path d="M378 196h4v-4h4v4h4v4h-4v4h-4v-4h-4z" fill="{BG}"/>')
    s.append(f'<circle cx="541" cy="184" r="4.6" fill="{BG}"/><circle cx="541" cy="202" r="4.6" fill="{BG}"/>'
             f'<circle cx="532" cy="193" r="4.6" fill="{BG}"/><circle class="press" cx="550" cy="193" r="4.6" fill="{BG}"/>')
    return css, "".join(s)


# Three questions about "Juan is a horse. He lives on a balcony.", and how sure juan-nano really is of
# each option, in the order of OPTIONS.

OPTIONS = ["YES", "NO", "?"]
EXAM = [
    (("Is there a horse", "on the balcony?"), (79.1, 4.1, 16.7)),
    (("Does Juan live", "in a stable?"), (2.7, 82.5, 14.8)),
    (("Is Juan", "brown?"), (1.2, 12.1, 86.7)),
]


def scene_juan():
    turn = 4
    loop = turn * len(EXAM)
    left, track_x, track_w, top, pitch = 250, 322, 176, 122, 43
    css = f"""
.ask{{font:600 23px Mono,ui-monospace,monospace;fill:{CREAM}}}
.option{{font:700 20px Mono,ui-monospace,monospace;fill:{MUTED};text-anchor:middle}}
.share{{font:600 17px Mono,ui-monospace,monospace;fill:{MUTED};text-anchor:end}}
.won{{fill:{BG}}}.sure{{fill:{CREAM}}}
.q{{opacity:0}}.q0{{opacity:1}}
.text{{animation:text {loop}s infinite}}
.bars{{transform-box:fill-box;transform-origin:left;animation:bars {loop}s infinite}}
.verdict{{animation:verdict {loop}s infinite}}
.juan .eye{{animation:glint {turn}s infinite}}
.juan .tail{{transform-box:fill-box;transform-origin:100% 40%;animation:flick {turn}s ease-in-out infinite}}
.juan .ear{{transform-box:fill-box;transform-origin:50% 100%;animation:twitch {loop / 2:g}s infinite}}
.thought{{animation:thought {turn}s ease-in infinite}}
@keyframes text{{0%{{opacity:0}}2%,32%{{opacity:1}}33.3%,100%{{opacity:0}}}}
@keyframes bars{{0%,11%{{opacity:1;transform:scaleX(0)}}16%,32%{{opacity:1;transform:none}}33.3%,100%{{opacity:0;transform:none}}}}
@keyframes verdict{{0%,15%{{opacity:0}}16.5%,32%{{opacity:1}}33.3%,100%{{opacity:0}}}}
@keyframes glint{{0%,24%,46%,100%{{fill:{RED}}}28%,40%{{fill:{CREAM}}}}}
@keyframes flick{{0%,40%,100%{{transform:none}}15%{{transform:rotate(9deg)}}28%{{transform:rotate(-6deg)}}}}
@keyframes twitch{{0%,6%,12%,100%{{transform:none}}3%,9%{{transform:rotate(-10deg)}}}}
@keyframes thought{{0%,8%{{opacity:0;transform:translate(244px,63px)}}11%{{opacity:1}}25%{{opacity:1;transform:translate(182px,97px)}}27%,100%{{opacity:0;transform:translate(182px,97px)}}}}"""
    s = [f'<g class="juan" transform="translate(8 22) scale(7.1)">{FOAL_ON_BALCONY}</g>',
         f'<rect x="{left}" y="22" width="322" height="82" rx="10" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>',
         f'<circle class="thought" r="5" fill="{GOLD}" opacity="0"/>']
    rows = [top + i * pitch for i in range(len(OPTIONS))]
    for y in rows:
        s.append(f'<rect x="{left}" y="{y}" width="58" height="32" rx="16" fill="none" stroke="{EDGE}" stroke-width="2.5"/>')
    for y in rows:
        s.append(f'<rect x="{track_x}" y="{y + 10}" width="{track_w}" height="12" rx="4" fill="{EDGE}"/>')
    for y, option in zip(rows, OPTIONS):
        s.append(f'<text class="option" x="{left + 29}" y="{y + 23}">{option}</text>')

    for n, (question, shares) in enumerate(EXAM):
        phase = f'style="animation-delay:{n * turn - loop if n else 0}s"'
        won = shares.index(max(shares))
        s.append(f'<g class="q q{n} text" {phase}><path d="M266 42l7 7-7 7" fill="none" stroke="{RED}" stroke-width="3.4"/>')
        s += [f'<text class="ask" x="286" y="{57 + i * 29}">{esc(line)}</text>' for i, line in enumerate(question)]
        s.append(f'</g><g class="q q{n} bars" {phase}>')
        for i, (y, share) in enumerate(zip(rows, shares)):
            s.append(f'<rect x="{track_x}" y="{y + 10}" width="{track_w * share / 100:.1f}" height="12" rx="4" '
                     f'fill="{GOLD if i == won else GOLD_DIM}"/>')
        s.append(f'</g><g class="q q{n} verdict" {phase}>')
        s.append(f'<rect x="{left}" y="{rows[won]}" width="58" height="32" rx="16" fill="{GOLD}"/>'
                 f'<text class="option won" x="{left + 29}" y="{rows[won] + 23}">{OPTIONS[won]}</text>')
        s += [f'<text class="share{" sure" if i == won else ""}" x="572" y="{y + 22}">{share}%</text>'
              for i, (y, share) in enumerate(zip(rows, shares))]
        s.append("</g>")
    return css, "".join(s)


# Five parts of a piece made with Levare, "Thirty Minutes Away": an icon on a 20 x 20 grid, and the
# loudness of the part along the piece, one digit for each forty-eighth of it.

SESSION = [
    ("M18.4 1.6l-2.2-.4-6.4 6.6c-1.6-1-3.4-.6-4 .8-.4 1.2-1.4 1.4-2.6 1.8-2.6 1-2.8 4.2-.6 6.4s5.4 2 6.4-.6"
     "c.4-1.2.6-2.2 1.8-2.6 1.4-.6 1.8-2.4.8-4l6.6-6.4z", "566677777666766788878778753330466049688899877850"),
    ("M1 4h18v12H1zM5 4v7h2.4V4zM10 4v7h2.4V4zM15 4v7h2.4V4z", "000000000000000988887787750000467880998888803900"),
    ("M0 9.6h11c3 0 5.2-1.8 6.4-4.8H19v12h-1.6c-1.2-3-3.4-4.8-6.4-4.8H0zM3.4 5h1.9v3.6H3.4zM6.6 5h1.9v3.6H6.6zM9.8 5h1.9v3.6H9.8z"
     "M3.4 13h8.3v2.4H3.4z", "000000000000000565766000000000000000088998704700"),
    ("M9.2 1h1.6v6c2.6 0 3.8 1.4 3.2 3.2-.4 1.2-.2 1.8.6 2.8 1.8 2.6.2 6-4.6 6s-6.4-3.4-4.6-6c.8-1 1-1.6.6-2.8"
     "C5.4 8.4 6.6 7 9.2 7z", "006667777677776888878778750000447878889899988980"),
    ("M10 4c5 0 8.6 1.2 8.6 3v7c0 1.8-3.6 3.2-8.6 3.2S1.4 15.8 1.4 14V7c0-1.8 3.6-3 8.6-3z"
     "M10 5.6c-3.8 0-6.4.7-6.4 1.5S6.2 8.6 10 8.6s6.4-.7 6.4-1.5S13.8 5.6 10 5.6z",
     "006676767767677779888877932222268777888889878000"),
]


def waveform(loudness: str, x: float, y: float, width: float) -> str:
    step = width / len(loudness)
    return "".join(f"M{x + (i + .5) * step:.1f} {y - 1 - int(level) * 1.3:.1f}v{2 + int(level) * 2.6:.1f}"
                   for i, level in enumerate(loudness))


def scene_levare():
    lines = [[(RED, 26), (CREAM, 44)], [(MUTED, 18), (GOLD, 60)], [(MUTED, 18), (GOLD, 36), (GOLD_DIM, 24)],
             [(MUTED, 18), (GOLD, 48)], [(RED, 32), (CREAM, 30)]]
    wave_x, wave_w, top, pitch = 368, 204, 40, 36
    css = f"""
.reading{{animation:reading 8s steps({len(lines)}) infinite}}
.beat .arm{{transform-origin:16px 22px;animation:swing 1.6s cubic-bezier(.45,0,.55,1) infinite}}
.played{{animation:played 8s linear infinite}}
.needle{{animation:needle 8s linear infinite}}
.level{{transform-box:fill-box;transform-origin:left;animation:level .8s ease-in-out infinite alternate}}
@keyframes reading{{to{{transform:translateY({len(lines) * 32}px)}}}}
@keyframes swing{{0%,100%{{transform:rotate(20deg)}}50%{{transform:rotate(-20deg)}}}}
@keyframes played{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes needle{{to{{transform:translateX({wave_w}px)}}}}
@keyframes level{{from{{transform:scaleX(.62)}}to{{transform:scaleX(.96)}}}}"""
    s = [f'<rect x="18" y="26" width="140" height="208" rx="12" fill="{BG}" stroke="{MUTED}" stroke-width="3"/>',
         f'<circle cx="34" cy="42" r="4" fill="{RED}"/><circle cx="48" cy="42" r="4" fill="{GOLD_DIM}"/><circle cx="62" cy="42" r="4" fill="{EDGE}"/>',
         f'<rect class="reading" x="26" y="58" width="124" height="26" rx="6" fill="{EDGE}"/>']
    for i, tokens in enumerate(lines):
        x = 34
        for colour, width in tokens:
            s.append(f'<rect x="{x}" y="{67 + i * 32}" width="{width}" height="8" rx="4" fill="{colour}"/>')
            x += width + 6

    s.append(f'<path d="M164 130H322" stroke="{EDGE}" stroke-width="3" stroke-dasharray="6 6"/>')
    for k, colour in enumerate((GOLD, RED_BRIGHT)):
        keyframes, style = glide(f"note{k}", [(168, 134), (214, 118), (288, 142), (316, 130)], 4, delay=k * 2)
        css += keyframes
        s.append(f'<path d="M-1 0a4.5 3.5 0 1 1-2-3V-17l11 3v5l-9-2.4z" fill="{colour}" style="{style}"/>')
    s.append(f'<g class="beat" transform="translate(180 50) scale(4.6)">{MARKS["metronome"]}</g>')

    waves = []
    for i, (icon, loudness) in enumerate(SESSION):
        y = top + i * pitch
        s.append(f'<path transform="translate(332 {y - 12}) scale(1.2)" d="{icon}" fill="{GOLD}" fill-rule="evenodd"/>')
        waves.append(waveform(loudness, wave_x, y, wave_w))
    stroke = f'd="{"".join(waves)}" fill="none" stroke-width="2.6" stroke-linecap="round"'
    s.append(f'<path {stroke} stroke="{GOLD_DIM}" opacity=".45"/><path class="played" {stroke} stroke="{GOLD}"/>')
    s.append(f'<path class="needle" d="M{wave_x} {top - 18}V{top + 4 * pitch + 18}" stroke="{RED_BRIGHT}" stroke-width="2.6"/>')
    s.append(f'<rect x="{wave_x}" y="222" width="{wave_w}" height="8" rx="4" fill="{BG}"/>')
    s.append(f'<rect class="level" x="{wave_x}" y="222" width="{wave_w}" height="8" rx="4" fill="{GOLD}"/>')
    s.append(f'<rect x="{wave_x + wave_w * .9:.0f}" y="216" width="3" height="20" fill="{RED}"/>')
    return css, "".join(s)


def scene_ringr():
    import random
    rnd = random.Random(7)
    css = """
.bar{transform-box:fill-box;transform-origin:center;animation:talk 1s ease-in-out infinite alternate}
.ring{transform-box:fill-box;transform-origin:center;animation:ring 2s ease-out infinite}
.ring2{animation-delay:1s}
.dot{animation:dot 1s infinite}
@keyframes talk{from{transform:scaleY(.15)}to{transform:scaleY(1)}}
@keyframes ring{from{transform:scale(1);opacity:.9}to{transform:scale(2.3);opacity:0}}
@keyframes dot{0%,100%{opacity:.2}50%{opacity:1}}"""
    s = [f'<circle cx="78" cy="130" r="50" fill="{BG}" stroke="{EDGE}" stroke-width="3"/>',
         f'<g transform="translate(50 102) scale(1.75)">{MARKS["phone"]}</g>']
    # Six phases, one animation each: a running animation repaints the whole card every frame.
    # Every bar is centred on y=130, so a group scales them about the same line one bar did.
    phases: list[list[str]] = [[] for _ in range(6)]
    for i in range(30):
        x = 150 + i * 9
        hgt = rnd.randint(18, 110)
        colour = RED if 12 <= i <= 15 else GOLD
        phases[(i * 4 + rnd.randint(0, 1)) % 6].append(
            f'<rect x="{x}" y="{130 - hgt / 2}" width="5" height="{hgt}" rx="2.5" fill="{colour}"/>')
    for k, bars in enumerate(phases):
        s.append(f'<g class="bar" style="animation-delay:-{k / 6:.2f}s">{"".join(bars)}</g>')
    s.append(f'<circle class="ring" cx="510" cy="130" r="26" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    s.append(f'<circle class="ring ring2" cx="510" cy="130" r="26" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    s.append(f'<g transform="translate(486 106) scale(1.5)">{MARKS["bot"]}</g>')
    for i in range(3):
        s.append(f'<circle class="dot" style="animation-delay:{i * .2:.1f}s" cx="{500 + i * 10}" cy="200" r="3" fill="{GOLD}"/>')
    return css, "".join(s)


def scene_autonomea():
    css = """
.b{opacity:0}
.b1{animation:b1 7s infinite}.b2{animation:b2 7s infinite}.b3{animation:b3 7s infinite}
.n1{animation:b1 7s infinite}.n2{animation:b2 7s infinite}.n3{animation:b3 7s infinite}.n4{animation:b4 7s infinite}
.tick{animation:b4 7s infinite}
@keyframes b1{0%,6%{opacity:0}10%,90%{opacity:1}96%,100%{opacity:0}}
@keyframes b2{0%,26%{opacity:0}30%,90%{opacity:1}96%,100%{opacity:0}}
@keyframes b3{0%,46%{opacity:0}50%,90%{opacity:1}96%,100%{opacity:0}}
@keyframes b4{0%,66%{opacity:0}70%,90%{opacity:1}96%,100%{opacity:0}}"""
    s = [f'<rect x="34" y="34" width="96" height="192" rx="16" fill="{BG}" stroke="{MUTED}" stroke-width="3"/>',
         f'<path d="M150 130H416" stroke="{EDGE}" stroke-width="3"/>']
    bubbles = {1: f'<rect x="64" y="58" width="56" height="20" rx="8" fill="#3fbf6e"/>',
               2: f'<rect x="44" y="90" width="66" height="34" rx="8" fill="{EDGE}"/>',
               3: f'<rect x="58" y="136" width="62" height="20" rx="8" fill="#3fbf6e"/>'}
    shapes = ['<circle cx="0" cy="0" r="9" fill="{c}"/>', '<path d="M0-11 11 0 0 11-11 0z" fill="{c}"/>',
              '<rect x="-9" y="-9" width="18" height="18" rx="3" fill="{c}"/>', '<path d="M0-10 10 9H-10z" fill="{c}"/>']
    for i in range(4):
        x = 180 + i * 72
        s.append(f'<rect x="{x - 24}" y="106" width="48" height="48" rx="10" fill="{BG}" stroke="{EDGE}" stroke-width="2.5"/>')
        s.append(f'<g transform="translate({x} 130)">{shapes[i].format(c=EDGE)}</g>')
        s.append(f'<g class="n{i + 1}">{bubbles.get(i + 1, "")}<g transform="translate({x} 130)"><rect x="-24" y="-24" width="48" height="48" rx="10" fill="none" stroke="{GOLD}" stroke-width="2.5"/>{shapes[i].format(c=GOLD)}</g></g>')
    kf, order = glide("order", [(134, 130), (134, 130), (436, 130), (436, 130)], 7, at=[0, .08, .7, 1])
    css += kf
    s.append(f'<circle r="5" fill="{GOLD}" style="{order}"/>')
    s.append(f'<circle cx="508" cy="130" r="48" fill="{BG}" stroke="{CREAM}" stroke-width="3"/>')
    s.append(f'<circle cx="508" cy="130" r="30" fill="none" stroke="{EDGE}" stroke-width="3"/>')
    s.append(f'<path d="M446 100v60M440 100v16a6 6 0 0 0 12 0v-16M570 100c-8 6-8 26 0 30v30" fill="none" stroke="{MUTED}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path class="tick" d="M494 130l10 10 18-20" fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return css, "".join(s)


def scene_racks():
    layers = [4, 6, 6, 3]
    xs = [90, 230, 370, 500]
    pos = [[(xs[li], 130 + (k - (n - 1) / 2) * 38) for k in range(n)] for li, n in enumerate(layers)]
    css = """
.e1{animation:e1 4s infinite}.e2{animation:e2 4s infinite}.e3{animation:e3 4s infinite}
.v0{animation:v0 4s infinite}.v1{animation:v1 4s infinite}.v2{animation:v2 4s infinite}.v3{animation:v3 4s infinite}
@keyframes e1{0%,5%{opacity:0}15%,30%{opacity:1}45%,100%{opacity:0}}
@keyframes e2{0%,28%{opacity:0}38%,53%{opacity:1}68%,100%{opacity:0}}
@keyframes e3{0%,51%{opacity:0}61%,76%{opacity:1}91%,100%{opacity:0}}
@keyframes v0{0%,100%{opacity:0}2%,25%{opacity:1}35%{opacity:0}}
@keyframes v1{0%,24%{opacity:0}30%,48%{opacity:1}58%,100%{opacity:0}}
@keyframes v2{0%,47%{opacity:0}53%,71%{opacity:1}81%,100%{opacity:0}}
@keyframes v3{0%,70%{opacity:0}76%,94%{opacity:1}100%{opacity:0}}"""
    s = []
    for li in range(3):
        base, hot = [], []
        for a in pos[li]:
            for b in pos[li + 1]:
                base.append(f'M{a[0]} {a[1]:.0f}L{b[0]} {b[1]:.0f}')
        d = "".join(base)
        s.append(f'<path d="{d}" stroke="{EDGE}" stroke-width="1.6"/>')
        s.append(f'<path class="e{li + 1}" d="{d}" stroke="{GOLD}" stroke-width="1.6" opacity="0"/>')
    for li, layer in enumerate(pos):
        lit = []
        for k, (x, y) in enumerate(layer):
            s.append(f'<circle cx="{x}" cy="{y:.0f}" r="12" fill="{BG}" stroke="{EDGE}" stroke-width="3"/>')
            hot = RED if (li == 3 and k == 1) else GOLD
            lit.append(f'<circle cx="{x}" cy="{y:.0f}" r="12" fill="{hot}"/>')
        s.append(f'<g class="v{li}" opacity="0">{"".join(lit)}</g>')
    return css, "".join(s)


def scene_ahyres():
    css = """
.rotor{animation:rotor .15s steps(2) infinite}
.wp{animation:wp 1.5s ease-in-out infinite}
.route{animation:route 1s linear infinite}
@keyframes rotor{50%{opacity:.35}}
@keyframes wp{50%{opacity:.35}}
@keyframes route{to{stroke-dashoffset:-14}}"""

    def iso(i, j, h):
        return 300 + (i - j) * 22, 78 + (i + j) * 8.5 - h

    def height(i, j):
        return 16 * math.sin(i * .7) * math.cos(j * .6) + 10 * math.sin((i + j) * .35)

    s = []
    n_i, n_j = 11, 9
    for j in range(n_j):
        pts = " ".join(f"{iso(i, j, height(i, j))[0]:.1f},{iso(i, j, height(i, j))[1]:.1f}" for i in range(n_i))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD_DIM}" stroke-width="1.4" opacity=".7"/>')
    for i in range(n_i):
        pts = " ".join(f"{iso(i, j, height(i, j))[0]:.1f},{iso(i, j, height(i, j))[1]:.1f}" for j in range(n_j))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD_DIM}" stroke-width="1.4" opacity=".7"/>')
    fence = [(2, 1), (8, 1), (8, 7), (2, 7)]
    s.append('<polygon points="' + " ".join(f"{iso(i, j, height(i, j))[0]:.1f},{iso(i, j, height(i, j))[1]:.1f}" for i, j in fence)
             + f'" fill="{RED}" fill-opacity=".08" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5"/>')
    wps = [(3, 2), (7, 2), (7, 6), (3, 6)]
    air = [iso(i, j, height(i, j) + 46) for i, j in wps]
    route = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in air) + "Z"
    marks = []
    for (i, j), (ax, ay) in zip(wps, air):
        gx, gy = iso(i, j, height(i, j))
        s.append(f'<path d="M{gx:.1f} {gy:.1f}V{ay:.1f}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="2 3"/>')
        marks.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="5" fill="{RED}"/>')
    s.append(f'<g class="wp">{"".join(marks)}</g>')
    s.append(f'<path class="route" d="{route}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-dasharray="8 6"/>')
    drone = (f'<g><path d="M-14-8 14 8M14-8-14 8" stroke="{GOLD_DIM}" stroke-width="3"/>'
             f'<rect x="-8" y="-6" width="16" height="12" rx="3" fill="{GOLD}"/><circle r="2.2" fill="{RED}"/>'
             f'<g class="rotor" fill="{CREAM}"><ellipse cx="-14" cy="-8" rx="9" ry="2.4"/><ellipse cx="14" cy="-8" rx="9" ry="2.4"/>'
             '<ellipse cx="-14" cy="8" rx="9" ry="2.4"/><ellipse cx="14" cy="8" rx="9" ry="2.4"/></g>'
             '</g>')
    kf, flight = glide("flight", air + [air[0]], 9)
    css += kf
    drone = drone.replace("<g>", f'<g style="{flight}">', 1)
    s.append(drone)
    return css, "".join(s)


def scene_seshat():
    css = """
.noise{animation:noise 9s infinite}.img{animation:img 9s infinite}
.tw{transform-box:fill-box;transform-origin:center;animation:tw 1.5s ease-in-out infinite}
@keyframes noise{0%{opacity:0}4%{opacity:1}14%{opacity:1}20%,100%{opacity:0}}
@keyframes img{0%,14%{opacity:0}22%,90%{opacity:1}97%,100%{opacity:0}}
@keyframes tw{50%{transform:scale(.4) rotate(45deg);opacity:.4}}"""
    s = ['<defs><filter id="static" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".35" numOctaves="2" seed="3"/>'
         '<feColorMatrix values="0 0 0 0 .95 0 0 0 0 .76 0 0 0 0 .18 0 0 0 1.4 -.3"/></filter></defs>']
    pics = [
        f'<circle cx="104" cy="44" r="14" fill="{GOLD}"/><path d="M0 100 40 52 66 80 92 58 150 100z" fill="{RED}"/>',
        f'<rect width="150" height="100" fill="{GOLD_DIM}"/><circle cx="75" cy="60" r="28" fill="{GOLD}"/><circle cx="75" cy="60" r="12" fill="{BG}"/>',
        f'<path d="M0 70h150v30H0z" fill="{EDGE}"/><path d="M30 70V30h30v40M80 70V16h36v54" fill="{GOLD}"/><circle cx="20" cy="20" r="8" fill="{RED}"/>',
        f'<path d="M0 0h150v100H0z" fill="{RED}"/><path d="M0 100C40 40 110 40 150 100z" fill="{GOLD}"/>',
        f'<path d="M75 14l14 30 32 4-24 22 6 32-28-16-28 16 6-32-24-22 32-4z" fill="{GOLD}"/>',
        f'<rect x="20" y="20" width="50" height="60" fill="{GOLD}"/><rect x="80" y="20" width="50" height="28" fill="{RED}"/><rect x="80" y="52" width="50" height="28" fill="{GOLD_DIM}"/>',
    ]
    for k, pic in enumerate(pics):
        x = 38 + (k % 3) * 176
        y = 20 + (k // 3) * 116
        delay = k * 1.1
        s.append(f'<clipPath id="fr{k}"><rect x="{x}" y="{y}" width="150" height="100" rx="8"/></clipPath>')
        s.append(f'<rect x="{x}" y="{y}" width="150" height="100" rx="8" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>')
        s.append(f'<g clip-path="url(#fr{k})"><rect class="noise" style="animation-delay:{delay:.1f}s" x="{x}" y="{y}" width="150" height="100" filter="url(#static)" opacity="0"/>'
                 f'<g class="img" style="animation-delay:{delay:.1f}s" opacity="0" transform="translate({x} {y})">{pic}</g></g>')
        s.append(f'<rect x="{x}" y="{y}" width="150" height="100" rx="8" fill="none" stroke="{EDGE}" stroke-width="2"/>')
    s.append(f'<path class="tw" d="M566 6c.6 5 2.6 7 7.6 7.6-5 .6-7 2.6-7.6 7.6-.6-5-2.6-7-7.6-7.6 5-.6 7-2.6 7.6-7.6z" fill="{GOLD}"/>')
    return css, "".join(s)


def scene_vives():
    hub = (296, 130)
    css = """
.ping{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}
.ping2{animation-delay:1s}
.wifi{animation:wifi 1.2s steps(1) infinite}
.lvl{transform-box:fill-box;transform-origin:bottom;animation:lvl 6s ease-in-out infinite}
.merc{transform-box:fill-box;transform-origin:bottom;animation:merc 3s ease-in-out infinite alternate}
.drip{animation:drip 1.5s ease-in infinite}
.bulb{animation:bulb 3s steps(1) infinite}
.fan{transform-origin:524px 130px;animation:spin 1s linear infinite}
.sun{transform-box:fill-box;transform-origin:center;animation:spin 6s linear infinite}
.led{animation:led .5s steps(1) infinite}
@keyframes ping{from{transform:scale(1);opacity:.8}to{transform:scale(2.6);opacity:0}}
@keyframes wifi{0%{opacity:.25}50%{opacity:1}}
@keyframes lvl{0%{transform:scaleY(.2)}80%,100%{transform:scaleY(1)}}
@keyframes merc{from{transform:scaleY(.35)}to{transform:scaleY(1)}}
@keyframes drip{0%{transform:translateY(0);opacity:1}80%{opacity:1}100%{transform:translateY(16px);opacity:0}}
@keyframes bulb{0%{fill:#2b2924}50%{fill:#f1c32d}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes led{50%{opacity:.2}}"""
    trace = "#1d1b17"
    s = [f'<g stroke="{trace}" stroke-width="3" fill="none">'
         '<path d="M0 30H120V60M592 34H470V70M0 232H140V200M592 228H450V196M200 0V40H250M392 0V36H340M210 260V222H256M382 260V226H336"/></g>',
         f'<g fill="{trace}"><circle cx="120" cy="60" r="5"/><circle cx="470" cy="70" r="5"/><circle cx="140" cy="200" r="5"/>'
         '<circle cx="450" cy="196" r="5"/><circle cx="250" cy="40" r="5"/><circle cx="340" cy="36" r="5"/><circle cx="256" cy="222" r="5"/><circle cx="336" cy="226" r="5"/></g>']
    devices = {
        "solar": (78, 48), "battery": (58, 130), "thermo": (78, 212),
        "fan": (514, 48), "bulb": (534, 130), "water": (514, 212),
    }
    devices["fan"] = (524, 130); devices["bulb"] = (514, 48)
    for name, (x, y) in devices.items():
        s.append(f'<path d="M{x} {y}L{hub[0]} {hub[1]}" stroke="{EDGE}" stroke-width="2.4" stroke-dasharray="6 6"/>')
    telemetry = ["solar", "battery", "thermo", "water"]
    commands = ["bulb", "fan", "water"]
    for k, name in enumerate(telemetry):
        x, y = devices[name]
        kf, style = glide(f"up{k}", [(x, y), hub], 2, delay=k * .5)
        css += kf
        s.append(f'<circle r="4.5" fill="{GOLD}" style="{style}"/>')
    for k, name in enumerate(commands):
        x, y = devices[name]
        kf, style = glide(f"down{k}", [hub, (x, y)], 2, delay=1 + k * .6)
        css += kf
        s.append(f'<circle r="4.5" fill="{RED_BRIGHT}" style="{style}"/>')
    s.append(f'<circle class="ping" cx="{hub[0]}" cy="{hub[1]}" r="40" fill="none" stroke="{GOLD}" stroke-width="2.4"/>')
    s.append(f'<circle class="ping ping2" cx="{hub[0]}" cy="{hub[1]}" r="40" fill="none" stroke="{GOLD}" stroke-width="2.4"/>')
    hx, hy = hub[0] - 38, hub[1] - 38
    pins = []
    for i in range(6):
        o = 10 + i * 11.2
        pins.append(f'<rect x="{hx + o:.1f}" y="{hy - 9}" width="5" height="9" fill="{GOLD_DIM}"/><rect x="{hx + o:.1f}" y="{hy + 76}" width="5" height="9" fill="{GOLD_DIM}"/>'
                    f'<rect x="{hx - 9}" y="{hy + o:.1f}" width="9" height="5" fill="{GOLD_DIM}"/><rect x="{hx + 76}" y="{hy + o:.1f}" width="9" height="5" fill="{GOLD_DIM}"/>')
    s.append("".join(pins))
    s.append(f'<rect x="{hx}" y="{hy}" width="76" height="76" rx="10" fill="{GOLD}"/>')
    s.append(f'<rect x="{hx + 16}" y="{hy + 16}" width="44" height="44" rx="6" fill="{BG}"/>')
    cx, cy = hub[0], hub[1] + 10
    s.append(f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="{GOLD}"/>')
    s.append(f'<path class="wifi" d="M{cx - 9} {cy - 7}a12 12 0 0 1 18 0" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path class="wifi" style="animation-delay:.3s" d="M{cx - 15} {cy - 13}a20 20 0 0 1 30 0" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<circle class="led" cx="{hx + 66}" cy="{hy + 10}" r="3" fill="{RED}"/>')

    def tile(x, y, body):
        return (f'<rect x="{x - 30}" y="{y - 30}" width="60" height="60" rx="12" fill="{PANEL}" stroke="{EDGE}" stroke-width="2.4"/>'
                f'<g transform="translate({x - 30} {y - 30})">{body}</g>')

    s.append(tile(*devices["solar"],
                  f'<circle class="sun" cx="44" cy="15" r="7" fill="{GOLD}"/>'
                  f'<path d="M10 30h30l6 18H4z" fill="{GOLD_DIM}"/><path d="M25 30v18M7 39h36" stroke="{BG}" stroke-width="2"/>'))
    s.append(tile(*devices["battery"],
                  f'<rect x="18" y="12" width="24" height="40" rx="4" fill="none" stroke="{CREAM}" stroke-width="3"/>'
                  f'<rect x="25" y="7" width="10" height="5" rx="1" fill="{CREAM}"/>'
                  f'<rect class="lvl" x="22" y="16" width="16" height="32" rx="2" fill="{GOLD}"/>'))
    s.append(tile(*devices["thermo"],
                  f'<rect x="25" y="8" width="10" height="34" rx="5" fill="none" stroke="{CREAM}" stroke-width="3"/>'
                  f'<circle cx="30" cy="46" r="8" fill="{RED}"/><rect class="merc" x="28" y="16" width="4" height="28" fill="{RED}"/>'))
    s.append(tile(*devices["water"],
                  f'<path d="M10 16h26v8H22v6h-6v-6h-6z" fill="{CREAM}"/>'
                  f'<path class="drip" d="M19 34c0 0-5 6-5 9a5 5 0 0 0 10 0c0-3-5-9-5-9z" fill="{GOLD}"/>'
                  f'<path d="M8 52h44" stroke="{GOLD_DIM}" stroke-width="3" stroke-linecap="round"/>'))
    s.append(tile(*devices["bulb"],
                  f'<circle class="bulb" cx="30" cy="25" r="13" fill="{EDGE}"/>'
                  f'<rect x="24" y="38" width="12" height="10" rx="2" fill="{CREAM}"/><path d="M24 43h12" stroke="{BG}" stroke-width="1.6"/>'))
    fx, fy = devices["fan"]
    blades = "".join(f'<path d="M{fx} {fy}q-4-16 6-20q8 6-6 20z" transform="rotate({a} {fx} {fy})" fill="{GOLD}"/>' for a in (0, 120, 240))
    s.append(f'<rect x="{fx - 30}" y="{fy - 30}" width="60" height="60" rx="12" fill="{PANEL}" stroke="{EDGE}" stroke-width="2.4"/>'
             f'<g class="fan">{blades}</g><circle cx="{fx}" cy="{fy}" r="4" fill="{RED}"/>')
    return css, "".join(s)


SCENES = {
    "wolf": scene_wolf, "3ds": scene_3ds, "juan": scene_juan, "levare": scene_levare,
    "ringr": scene_ringr, "autonomea": scene_autonomea, "racks": scene_racks,
    "ahyres": scene_ahyres, "seshat": scene_seshat, "vives": scene_vives,
}

# The cards. "live" draws a pulsing dot next to the status.

PROJECTS = [
    dict(file="mr-wolf", name="MR. WOLF", mark="wolf", scene="wolf", kicker="SELF-HOSTED · CLAUDE CODE", status="ACTIVE", live=True,
         alt="Mr. Wolf: a self-hosted control room for coding agents, driven from any browser."),
    dict(file="juan-nano", name="JUAN-NANO", mark="foal", scene="juan", kicker="DECISION MODEL · 0.6B ON A CPU", status="ACTIVE", live=True,
         alt="juan-nano: a 0.6B decision model in English and Spanish. It answers yes, no, a letter or a question mark, and how sure it is, on a laptop CPU."),
    dict(file="levare", name="LEVARE", mark="metronome", scene="levare", kicker="SKILL + CLI · MUSIC AS CODE", status="ACTIVE", live=True,
         alt="Levare: music written in code, played by real instruments. A Claude Code skill and CLI that composes, mixes and masters."),
    dict(file="rc3ds", name="RC3DS", mark="3ds", scene="3ds", kicker="CLI + MCP · NINTENDO 3DS", status="ACTIVE", live=True,
         alt="rc3ds: deploy, observe and test Nintendo 3DS homebrew on a real console, from a terminal or an AI agent."),
]

CAREER = [
    dict(file="ringr", name="RINGR", mark="phone", scene="ringr", kicker="DELIVERY ENGINEER", status="APR 2026 – NOW", live=True,
         alt="Ringr.ai: voice AI agents that handle phone calls for companies. Delivery engineer, April 2026 to now."),
    dict(file="autonomea", name="AUTONOMEA", mark="bot", scene="autonomea", kicker="LEAD DEV · AI ARCHITECT", status="APR–OCT 2025",
         alt="Autonomea: AI automation for the restaurant trade. Lead developer and AI solutions architect, April to October 2025."),
    dict(file="racks-academy", name="RACKS ACADEMY", mark="cap", scene="racks", kicker="AI SPECIALIST · URJC", status="2024–2025",
         alt="Racks Academy and Universidad Rey Juan Carlos: specialist in artificial intelligence, 2024 to 2025."),
    dict(file="ahyres", name="AHYRES", mark="drone", scene="ahyres", kicker="TECHNICAL PROGRAMMER", status="APR 2024 – MAY 2025",
         alt="Ahyres: drone fleet management on interactive 3D maps. Technical programmer, April 2024 to May 2025."),
    dict(file="seshatai", name="SESHATAI", mark="spark", scene="seshat", kicker="FOUNDER", status="JUN 2024 – FEB 2025",
         alt="SeshatAI: a SaaS that makes multimedia content with AI. Founder, June 2024 to February 2025."),
    dict(file="ies-luis-vives", name="IES LUIS VIVES", mark="sun", scene="vives", kicker="SMR · DAM · FP DEGREES", status="2020–2024",
         alt="IES Luis Vives: vocational degrees in microcomputer systems and networks (2020 to 2022) and multiplatform application development (2022 to 2024). Final project Virtual Origen, IoT energy for a solar home."),
]


def card(c: dict) -> str:
    w, h = 640, 420
    scene_css, scene_svg = SCENES[c["scene"]]()
    name_size = min(44, int(470 / (len(c["name"]) * 0.7)))
    css = f"""
.kicker{{font:500 15px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:3px}}
.status{{font:600 14px Mono,ui-monospace,monospace;letter-spacing:2px}}
#dot{{animation:pulse 2s ease-in-out infinite}}
@keyframes pulse{{50%{{opacity:.25}}}}
{scene_css}"""
    out = svg_open(w, h, c["name"].title(), c["alt"], css, ("Slab", "Mono"))
    out += card_back(w, h)
    out += mark(c["mark"], 32, 28, 2.4)
    out += slab_title(126, 78, c["name"], name_size, shadow=4)
    out += f'<text class="kicker" x="128" y="110">{esc(c["kicker"])}</text>\n'
    status_w = mono_width(c["status"], 14) + 2 * len(c["status"])
    sx = w - 36 - status_w
    colour = RED_BRIGHT if c.get("live") else GOLD
    if c.get("live"):
        out += f'<circle id="dot" cx="{sx - 14:.0f}" cy="105" r="5.5" fill="{RED_BRIGHT}"/>'
    out += f'<text class="status" x="{sx:.0f}" y="110" fill="{colour}">{esc(c["status"])}</text>\n'
    out += f'<g transform="translate(24 136)"><rect width="592" height="260" rx="14" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>'
    out += f'<clipPath id="stage"><rect width="592" height="260" rx="14"/></clipPath><g clip-path="url(#stage)">{scene_svg}</g></g>\n'
    return out + card_edge(w, h)


# The kit: logos, grouped by the kind of job.

KIT = [
    ("AGENTS & AI", [("claude", "Claude Code"), ("modelcontextprotocol", "MCP"), ("openai", "OpenAI"), ("googlegemini", "Gemini"),
                     ("n8n", "n8n"), ("ollama", "Ollama"), ("huggingface", "Hugging Face"), ("replicate", "Replicate"), ("elevenlabs", "ElevenLabs")]),
    ("BACKEND", [("python", "Python"), ("fastapi", "FastAPI"), ("nodedotjs", "Node.js"), ("graphql", "GraphQL"), ("springboot", "Spring Boot"),
                 ("mongodb", "MongoDB"), ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("firebase", "Firebase")]),
    ("FRONT & MOBILE", [("typescript", "TypeScript"), ("react", "React"), ("threedotjs", "Three.js"), ("cesium", "CesiumJS"),
                        ("flutter", "Flutter"), ("kotlin", "Kotlin"), ("jetpackcompose", "Compose")]),
    ("CLOUD & OPS", [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("amazonwebservices", "AWS"), ("googlecloud", "Google Cloud"),
                     ("cloudflare", "Cloudflare"), ("railway", "Railway"), ("githubactions", "Actions")]),
    ("HARDWARE & 3D", [("c", "C17"), ("ros", "ROS 2"), ("mqtt", "MQTT"), ("dji", "DJI Cloud"), ("espressif", "ESP8266"),
                       ("nintendo3ds", "3DS"), ("unity", "Unity"), ("blender", "Blender")]),
]


def _readable(hex_colour: str) -> str:
    """Brand colours too dark for a black tile turn cream."""
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return CREAM if lum < 70 else hex_colour


def kit() -> str:
    w = 1280
    tile, gap, left = 98, 10, 250
    rows_y, y = [], 150
    for _label, tools in KIT:
        rows_y.append(y)
        y += tile + 22
    h = y + 40
    css = f"""
.lead{{font:500 19px Sans,system-ui,sans-serif;fill:{MUTED}}}
.label{{font:600 14px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:3px}}
.name{{font:500 12.5px Mono,ui-monospace,monospace;fill:{CREAM}}}
.tile{{animation:pop .45s cubic-bezier(.3,1.5,.5,1) both}}
@keyframes pop{{from{{opacity:0;transform:translateY(10px)}}}}"""
    out = svg_open(w, h, "The kit", " ".join(f"{label.title()}: {', '.join(n for _, n in tools)}." for label, tools in KIT),
                   css, ("Slab", "Mono", "Sans"))
    out += card_back(w, h)
    out += slab_title(48, 82, "THE KIT", 46, shadow=4)
    out += '<text class="lead" x="48" y="116">The tools I use most, grouped by the kind of work.</text>\n'
    n = 0
    total = sum(len(t) for _, t in KIT)
    for (label, tools), y0 in zip(KIT, rows_y):
        out += f'<rect x="48" y="{y0 + tile / 2 - 3}" width="18" height="5" fill="{RED}"/>'
        out += f'<text class="label" x="78" y="{y0 + tile / 2 + 5}">{esc(label)}</text>\n'
        for k, (slug, name) in enumerate(tools):
            x = left + k * (tile + gap)
            icon = ICONS[slug]
            colour = _readable(icon["hex"])
            out += f'<g class="tile" style="animation-delay:{0.1 + n * 0.03:.2f}s">'
            out += f'<rect x="{x}" y="{y0}" width="{tile}" height="{tile}" rx="14" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>'
            out += f'<g transform="translate({x + tile / 2 - 20} {y0 + 16}) scale({40 / 24:.4f})"><path d="{icon["d"]}" fill="{colour}"/></g>'
            tx = x + tile / 2 - mono_width(name, 12.5) / 2
            out += f'<text class="name" x="{tx:.1f}" y="{y0 + tile - 14}">{esc(name)}</text></g>\n'
            n += 1
    return out + card_edge(w, h)


def write(path: Path, svg: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = finish(svg)
    path.write_text(svg, encoding="utf-8")
    print(f"{path.relative_to(ROOT)}  {len(svg) / 1024:.0f} KiB")


def main() -> None:
    write(ASSETS / "hero.svg", hero())
    for c in PROJECTS:
        write(ASSETS / "projects" / f"{c['file']}.svg", card(c))
    for c in CAREER:
        write(ASSETS / "career" / f"{c['file']}.svg", card(c))
    write(ASSETS / "kit.svg", kit())


if __name__ == "__main__":
    main()
