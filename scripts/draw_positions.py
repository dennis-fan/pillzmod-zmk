#!/usr/bin/env python3
"""Draw docs/positions.svg: every key position with its number and POS_ label,
taken from the shield's physical layout and config/kinesis_positions.h.

Thumb keys and pedals show their shape alias (LT_BIG_OUT ...) as the main
label and the stock legend underneath. Re-run after changing either file:

    python3 scripts/draw_positions.py
"""

import math
from html import escape

from dtsparse import ROOT, c_defines, physical_keys, resolve_int

defs = c_defines(ROOT / "config/kinesis_positions.h")
primary = {int(v): k[4:] for k, v in defs.items() if k.startswith("POS_") and v.isdigit()}
alias = {resolve_int(defs, v): k[4:] for k, v in defs.items() if k.startswith("POS_") and not v.isdigit()}

keys = physical_keys(ROOT / "module/boards/shields/pillzmod_pro/pillzmod_pro-layouts.dtsi")


def corners(w, h, x, y, r, rx, ry):
    """Key corners after rotating r/100 degrees (clockwise) around (rx, ry)."""
    a = math.radians(r / 100)
    return [(rx + (px - rx) * math.cos(a) - (py - ry) * math.sin(a),
             ry + (px - rx) * math.sin(a) + (py - ry) * math.cos(a))
            for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h))]


pts = [c for k in keys for c in corners(*k)]
X0, Y0 = min(p[0] for p in pts), min(p[1] for p in pts)

S = 0.62          # layout units (1u = 100) -> px
PAD = 2.5         # gap between keys, px
MARGIN = 20
TITLE = 46
W = (max(p[0] for p in pts) - X0) * S + 2 * MARGIN
H = (max(p[1] for p in pts) - Y0) * S + 2 * MARGIN + TITLE + 30

COL = {"key": ("#f4f4f5", "#a1a1aa", "#18181b"),
       "LT": ("#dbeafe", "#3b82f6", "#1e3a8a"),
       "RT": ("#dcfce7", "#22c55e", "#14532d"),
       "PED": ("#fef3c7", "#f59e0b", "#78350f")}

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" '
       f'viewBox="0 0 {W:.0f} {H:.0f}" font-family="Helvetica, Arial, sans-serif">',
       f'<rect width="100%" height="100%" fill="#ffffff"/>',
       f'<text x="{MARGIN}" y="{MARGIN + 18}" font-size="20" font-weight="bold" fill="#18181b">'
       f'Pillz Mod Pro key positions</text>',
       f'<text x="{MARGIN}" y="{MARGIN + 38}" font-size="12" fill="#52525b">'
       f'number = keymap position · label = POS_&lt;label&gt; in config/kinesis_positions.h · '
       f'IN = towards the middle, OUT = towards the edge</text>']

for i, (w, h, x, y, r, rx, ry) in enumerate(keys):
    px, py = MARGIN + (x - X0) * S + PAD, MARGIN + TITLE + (y - Y0) * S + PAD
    pw, ph = w * S - 2 * PAD, h * S - 2 * PAD
    name = alias.get(i)
    kind = name.split("_")[0] if name else "key"
    fill, stroke, ink = COL.get(kind, COL["key"])
    cx, cy = px + pw / 2, py + ph / 2
    rot = (f' transform="rotate({r / 100:g} {MARGIN + (rx - X0) * S:.1f} '
           f'{MARGIN + TITLE + (ry - Y0) * S:.1f})"' if r else "")
    out.append(f'<g{rot}>')
    out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="5" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    out.append(f'<text x="{px + 4:.1f}" y="{py + 11:.1f}" font-size="9" fill="{stroke}">{i}</text>')
    if name:
        main = name.split("_", 1)[1]          # LT_BIG_OUT -> BIG_OUT, PED_L -> L
        if kind == "PED":
            main = f"PED_{main}"
        out.append(f'<text x="{cx:.1f}" y="{cy + 2:.1f}" font-size="11" font-weight="bold" '
                   f'text-anchor="middle" fill="{ink}">{escape(main)}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy + 15:.1f}" font-size="8.5" text-anchor="middle" '
                   f'fill="{ink}" opacity="0.7">{escape(primary[i])}</text>')
    else:
        out.append(f'<text x="{cx:.1f}" y="{cy + 5:.1f}" font-size="12" font-weight="bold" '
                   f'text-anchor="middle" fill="{ink}">{escape(primary[i])}</text>')
    out.append('</g>')

ly = H - MARGIN
lx = MARGIN
for kind, text in (("LT", "left thumb: POS_LT_*"), ("RT", "right thumb: POS_RT_*"),
                   ("PED", "pedals: POS_PED_L/M/R")):
    fill, stroke, _ = COL[kind]
    out.append(f'<rect x="{lx}" y="{ly - 11}" width="14" height="14" rx="3" fill="{fill}" stroke="{stroke}"/>')
    out.append(f'<text x="{lx + 20}" y="{ly}" font-size="12" fill="#3f3f46">{text}</text>')
    lx += 190
out.append("</svg>")

dest = ROOT / "docs/positions.svg"
dest.write_text("\n".join(out) + "\n")
print(f"wrote {dest.relative_to(ROOT)} ({len(keys)} keys)")
