"""Shared look of every SVG on the profile: colours, fonts and the card frame.

Standard library only, so the GitHub Action runs it without installing anything. With fontTools
and brotli installed, the inlined fonts are cut down to the characters each SVG draws.
"""

from __future__ import annotations

import base64
import io
import re
import xml.etree.ElementTree as ET
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

BG = "#0c0b09"
PANEL = "#151411"
EDGE = "#2b2924"
GOLD = "#f1c32d"
GOLD_DIM = "#8a6f1a"
RED = "#c2152f"
RED_BRIGHT = "#ff5a6e"
CREAM = "#efe7d6"
MUTED = "#a49e91"

MONO_ADVANCE = 0.6  # JetBrains Mono: every glyph is 0.6 em wide.

_FONT_FILES = {"Slab": "slab.woff2", "Sans": "sans.woff2", "Mono": "mono.woff2"}


def esc(text: str) -> str:
    return escape(text, quote=True)


def font_faces(*families: str, chars: str | None = None) -> str:
    """@font-face rules with the fonts inlined, since GitHub serves SVG as an image."""
    rules = []
    for family in families:
        data = base64.b64encode(_font_bytes(family, chars)).decode()
        weight = "100 900" if family != "Slab" else "400"
        rules.append(
            f"@font-face{{font-family:{family};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "\n".join(rules)


def _font_bytes(family: str, chars: str | None) -> bytes:
    """The font file, cut to `chars` when fontTools is there: every image decodes its own copy."""
    raw = (FONTS / _FONT_FILES[family]).read_bytes()
    if chars is None:
        return raw
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return raw
    font = TTFont(io.BytesIO(raw))
    options = subset.Options()
    options.flavor = "woff2"
    options.hinting = False
    options.desubroutinize = True
    options.layout_features = ["kern", "mark", "mkmk"]
    options.name_IDs = []
    options.notdef_outline = True
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=chars + " ")
    subsetter.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return out.getvalue()


_FONT_SLOT = re.compile(r"/\*fonts:([\w,]+)\*/")


def embed_fonts(svg: str) -> str:
    """Fill the font slot left by svg_open, with only the characters the SVG's text uses."""
    drawn = "".join(re.findall(r"<text\b[^>]*>(.*?)</text>", svg, flags=re.S))
    chars = "".join(sorted(set(unescape(re.sub(r"<[^>]+>", "", drawn)))))
    return _FONT_SLOT.sub(lambda m: font_faces(*m.group(1).split(","), chars=chars), svg, count=1)


# Merging static shapes.
#
# An SVG served as an image repaints every element on each frame while anything in it animates,
# still ones included: 800 static dots cost 3 to 4% of a phone's main thread, the same dots as one
# path half a percent. So runs of plain sibling shapes that paint alike become one path. A run only
# joins shapes with no class, id, style, transform or opacity, drawn one after another, so the
# stacking order and the animations are untouched.

_SVG_NS = "http://www.w3.org/2000/svg"
_PAINT = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "stroke-dasharray",
          "stroke-miterlimit"}
_GEOMETRY = {"rect": {"x", "y", "width", "height", "rx", "ry"}, "circle": {"cx", "cy", "r"},
             "ellipse": {"cx", "cy", "rx", "ry"}, "line": {"x1", "y1", "x2", "y2"},
             "polyline": {"points"}, "path": {"d"}}
_KEEP_INSIDE = {"defs", "clipPath", "mask", "pattern", "symbol", "linearGradient", "radialGradient",
                "filter", "text", "marker"}


def _num(v: str | None, default: float = 0.0) -> float:
    return float(v) if v not in (None, "") else default


def _fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".") or "0"


def _as_path(tag: str, a: dict) -> str | None:
    """The outline of a shape as path data, clockwise so filled shapes never punch holes."""
    if tag == "rect":
        x, y, w, h = _num(a.get("x")), _num(a.get("y")), _num(a.get("width")), _num(a.get("height"))
        rx = a.get("rx", a.get("ry"))
        ry = a.get("ry", a.get("rx"))
        rx, ry = min(_num(rx), w / 2), min(_num(ry), h / 2)
        if w <= 0 or h <= 0:
            return ""
        if rx <= 0 or ry <= 0:
            return f"M{_fmt(x)} {_fmt(y)}h{_fmt(w)}v{_fmt(h)}h{_fmt(-w)}z"
        f = _fmt
        return (f"M{f(x + rx)} {f(y)}h{f(w - 2 * rx)}a{f(rx)} {f(ry)} 0 0 1 {f(rx)} {f(ry)}"
                f"v{f(h - 2 * ry)}a{f(rx)} {f(ry)} 0 0 1 {f(-rx)} {f(ry)}h{f(2 * rx - w)}"
                f"a{f(rx)} {f(ry)} 0 0 1 {f(-rx)} {f(-ry)}v{f(2 * ry - h)}a{f(rx)} {f(ry)} 0 0 1 {f(rx)} {f(-ry)}z")
    if tag in ("circle", "ellipse"):
        cx, cy = _num(a.get("cx")), _num(a.get("cy"))
        rx = _num(a.get("r")) if tag == "circle" else _num(a.get("rx"))
        ry = _num(a.get("r")) if tag == "circle" else _num(a.get("ry"))
        if rx <= 0 or ry <= 0:
            return ""
        f = _fmt
        return (f"M{f(cx - rx)} {f(cy)}a{f(rx)} {f(ry)} 0 1 1 {f(2 * rx)} 0"
                f"a{f(rx)} {f(ry)} 0 1 1 {f(-2 * rx)} 0z")
    if tag == "line":
        return f"M{a.get('x1', '0')} {a.get('y1', '0')}L{a.get('x2', '0')} {a.get('y2', '0')}"
    if tag == "polyline":
        pts = a.get("points", "").replace(",", " ").split()
        if len(pts) < 4:
            return ""
        return "M" + " ".join(pts[:2]) + "L" + " ".join(pts[2:])
    if tag == "path":
        return a.get("d", "")
    return None


def _merge_key(el: ET.Element):
    tag = el.tag.split("}")[-1]
    if tag not in _GEOMETRY or len(el) or (el.text or "").strip():
        return None
    a = el.attrib
    if set(a) - _GEOMETRY[tag] - _PAINT:
        return None  # class, id, style, transform, opacity...: leave it alone
    paint = tuple(sorted((k, v) for k, v in a.items() if k in _PAINT))
    filled = a.get("fill", "black") != "none"
    if filled and tag in ("path", "polyline", "line"):
        return None  # their winding is unknown: joined, a filled one could cut a hole in another
    return paint


def _merge_children(parent: ET.Element) -> None:
    tag = parent.tag.split("}")[-1]
    for child in list(parent):
        _merge_children(child)
    if tag in _KEEP_INSIDE:
        return
    kids = list(parent)
    i = 0
    while i < len(kids):
        key = _merge_key(kids[i])
        j = i + 1
        if key is not None:
            while j < len(kids) and _merge_key(kids[j]) == key and not (kids[j - 1].tail or "").strip():
                j += 1
        if j - i > 1:
            d = "".join(_as_path(k.tag.split("}")[-1], k.attrib) or "" for k in kids[i:j])
            merged = ET.Element(f"{{{_SVG_NS}}}path", {"d": d, **dict(key)})
            merged.tail = kids[j - 1].tail
            at = list(parent).index(kids[i])
            for k in kids[i:j]:
                parent.remove(k)
            parent.insert(at, merged)
        i = j


def merge_static(svg: str) -> str:
    ET.register_namespace("", _SVG_NS)
    root = ET.fromstring(svg)
    _merge_children(root)
    return ET.tostring(root, encoding="unicode") + "\n"


def finish(svg: str) -> str:
    """Last pass before a file is written: shapes merged, then the fonts cut and inlined."""
    return embed_fonts(merge_static(svg))


def mono_width(text: str, size: float) -> float:
    return len(text) * size * MONO_ADVANCE


def svg_open(width: int, height: int, title: str, desc: str, css: str, families: tuple[str, ...]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n'
        f"<style>\n/*fonts:{','.join(families)}*/\ntext{{font-variant-ligatures:none}}\n{css}\n"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}\n</style>\n"
    )


def card_back(width: int, height: int, texture: bool = True) -> str:
    """Rounded black card with a vignette and film grain, clipped to its corners."""
    out = [
        "<defs>",
        '<radialGradient id="vignette" cx="50%" cy="45%" r="75%">'
        '<stop offset="55%" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="100%" stop-color="#000" stop-opacity=".55"/></radialGradient>',
        '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
        '<feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .5 0"/></filter>',
        f'<clipPath id="card"><rect width="{width}" height="{height}" rx="24"/></clipPath>',
        "</defs>",
        '<g clip-path="url(#card)">',
        f'<rect width="{width}" height="{height}" fill="{BG}"/>',
    ]
    if texture:
        out.append(f'<rect width="{width}" height="{height}" fill="url(#vignette)"/>')
        out.append(f'<rect width="{width}" height="{height}" filter="url(#grain)" opacity=".06"/>')
    out.append("</g>")
    return "\n".join(out) + "\n"


def card_edge(width: int, height: int) -> str:
    return (
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="23" '
        f'fill="none" stroke="{EDGE}" stroke-width="2"/>\n</svg>\n'
    )


def slab_title(x: float, y: float, text: str, size: int, shadow: int = 4, extra: str = "") -> str:
    """Gold slab lettering over a red offset shadow, the house title."""
    style = f'font-family:Slab,Georgia,serif;font-size:{size}px'
    return (
        f'<text x="{x + shadow}" y="{y + shadow}" fill="{RED}" style="{style}"{extra}>{esc(text)}</text>'
        f'<text x="{x}" y="{y}" fill="{GOLD}" style="{style}"{extra}>{esc(text)}</text>\n'
    )


CHECK = (
    '<path d="M-9 0l6 6 12-13" fill="none" stroke="' + GOLD + '" stroke-width="3" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)
