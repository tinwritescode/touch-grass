#!/usr/bin/env python3
"""Build assets/touch-grass-banner.svg.

Text is outlined to paths so the banner renders the same without the font installed.
Needs the Geist and Geist Mono fonts (https://vercel.com/font):

    uv run --with fonttools --with uharfbuzz scripts/build-banner.py [--fonts ~/Library/Fonts]
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "touch-grass-banner.svg"

W, H = 1200, 400
HORIZON = 318
SUN_X, SUN_Y = 872, 322


def text_path(font_file: Path, text: str, size: float, x: float, y: float, tracking: float = 0) -> str:
    """Shape `text` with HarfBuzz (kerning included) and return one SVG path `d`."""
    blob = hb.Blob.from_file_path(str(font_file))
    hb_font = hb.Font(hb.Face(blob))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf)

    font = TTFont(font_file)
    glyphs = font.getGlyphSet()
    order = font.getGlyphOrder()
    scale = size / font["head"].unitsPerEm

    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cursor = x
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ox = cursor + pos.x_offset * scale
        oy = y - pos.y_offset * scale
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (scale, 0, 0, -scale, ox, oy)))
        cursor += pos.x_advance * scale + tracking
    return pen.getCommands()


def blade(x: float, base: float, height: float, width: float, lean: float) -> str:
    tip_x, tip_y = x + lean, base - height
    mid_y = base - height * 0.55
    l, r = x - width / 2, x + width / 2
    return (
        f"M{l:.1f} {base:.1f}Q{l + lean * 0.35:.1f} {mid_y:.1f} {tip_x:.1f} {tip_y:.1f}"
        f"Q{r + lean * 0.35:.1f} {mid_y:.1f} {r:.1f} {base:.1f}Z"
    )


def far_ridge(rng: random.Random) -> str:
    """One silhouette with a fine serrated top: the distant meadow on the horizon."""
    pts = [f"M0 {H}", f"L0 {HORIZON + 6}"]
    x = 0.0
    while x < W:
        step = rng.uniform(2.5, 5.5)
        base = HORIZON + 6 + 4 * ((x / W) - 0.5) ** 2 * 8
        pts.append(f"L{x + step / 2:.1f} {base - rng.uniform(2, 9) - 6 * (1 + math.sin(x / 140)):.1f}")
        x += step
        pts.append(f"L{x:.1f} {base:.1f}")
    pts.append(f"L{W} {H}Z")
    return "".join(pts)


def blades(rng: random.Random, count: int, base_min: float, base_max: float,
           h_min: float, h_max: float, w_min: float, w_max: float, clear_left: float = 0) -> str:
    out = []
    for _ in range(count):
        x = rng.uniform(-10, W + 10)
        base = rng.uniform(base_min, base_max)
        depth = (base - base_min) / max(base_max - base_min, 1)
        height = (h_min + (h_max - h_min) * depth) * rng.uniform(0.55, 1.25)
        if x < clear_left:
            height *= 0.55  # keep the type block clear of tall blades
        out.append(blade(x, base, height, rng.uniform(w_min, w_max), rng.gauss(0.04, 0.14) * height))
    return "".join(out)


def build(fonts: Path) -> str:
    rng = random.Random(20261209)
    sans_semibold = fonts / "Geist-SemiBold.otf"
    sans_regular = fonts / "Geist-Regular.otf"
    mono = fonts / "GeistMono-Medium.otf"

    eyebrow = text_path(mono, "AGENT SKILLS FOR CLAUDE CODE, CODEX AND GEMINI", 15, 72, 108, tracking=1.8)
    title = text_path(sans_semibold, "touch-grass", 92, 66, 196, tracking=-3.2)
    tagline = text_path(sans_regular, "Start the agent. Walk away. Come back to a verified PR.", 23, 72, 244)

    ridge = far_ridge(rng)
    mid = blades(rng, 850, HORIZON + 4, H - 20, 10, 64, 0.9, 2.2)
    near_a = blades(rng, 100, H - 46, H + 6, 50, 150, 2.4, 4.6, clear_left=640)
    near_b = blades(rng, 100, H - 46, H + 6, 50, 150, 2.4, 4.6, clear_left=640)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">touch-grass</title>
<desc id="d">Agent skills for Claude Code, Codex and Gemini. Start the agent. Walk away. Come back to a verified PR.</desc>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="{HORIZON + 10}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#0a0e0c"/>
<stop offset=".5" stop-color="#121813"/>
<stop offset=".82" stop-color="#2a2619"/>
<stop offset="1" stop-color="#6b4722"/>
</linearGradient>
<radialGradient id="glow" cx="{SUN_X}" cy="{SUN_Y}" r="520" gradientTransform="matrix(1 0 0 .42 0 {SUN_Y * 0.58:.1f})" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#f5b860" stop-opacity=".62"/>
<stop offset=".35" stop-color="#d9873a" stop-opacity=".2"/>
<stop offset="1" stop-color="#d9873a" stop-opacity="0"/>
</radialGradient>
<radialGradient id="sun" cx=".5" cy=".38" r=".62">
<stop offset="0" stop-color="#fff2cf"/>
<stop offset=".6" stop-color="#ffd27e"/>
<stop offset="1" stop-color="#f4a548"/>
</radialGradient>
<radialGradient id="ridge" cx="{SUN_X}" cy="{SUN_Y}" r="640" gradientTransform="matrix(1 0 0 .3 0 {SUN_Y * 0.7:.1f})" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#6d6232"/>
<stop offset=".45" stop-color="#2c3120"/>
<stop offset="1" stop-color="#171d14"/>
</radialGradient>
<radialGradient id="rim" cx="{SUN_X}" cy="{SUN_Y}" r="560" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#8a7a3c"/>
<stop offset=".35" stop-color="#3a4226"/>
<stop offset="1" stop-color="#121811"/>
</radialGradient>
<linearGradient id="ground" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#1a2015"/>
<stop offset="1" stop-color="#080b08"/>
</linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<style>
.sway{{transform-box:fill-box;transform-origin:50% 100%;animation:sway 7s ease-in-out infinite}}
.sway.b{{animation-duration:9s;animation-delay:-3s}}
@keyframes sway{{0%,100%{{transform:skewX(0)}}50%{{transform:skewX(-2.2deg)}}}}
@media (prefers-reduced-motion:reduce){{.sway{{animation:none}}}}
</style>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<circle cx="{SUN_X}" cy="{SUN_Y}" r="44" fill="url(#sun)"/>
<path d="{ridge}" fill="url(#ridge)"/>
<rect y="{HORIZON + 10}" width="{W}" height="{H - HORIZON}" fill="url(#ground)" opacity=".85"/>
<path d="{mid}" fill="url(#rim)"/>
<path class="sway" d="{near_a}" fill="#0b0f0b"/>
<path class="sway b" d="{near_b}" fill="#0e130d"/>
<path d="{eyebrow}" fill="#d9a85e"/>
<path d="{title}" fill="#f4f0e6"/>
<path d="{tagline}" fill="#b4b5a6"/>
</g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fonts", type=Path, default=Path.home() / "Library" / "Fonts")
    args = parser.parse_args()
    OUT.write_text(build(args.fonts.expanduser()))
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
