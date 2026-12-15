"""Shared look of every SVG on the profile: colours, fonts and the card frame.

Standard library only, so the GitHub Action runs it without installing anything. With fontTools
and brotli installed, the inlined fonts are cut down to the characters each SVG draws.
"""

from __future__ import annotations

import base64
import io
import re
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
