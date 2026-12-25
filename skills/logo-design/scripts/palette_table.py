#!/usr/bin/env python3
"""Write the colour section of the brand guidelines: the codes of each colour, and which pairs have enough contrast.

Takes the colours from a logo SVG, from --color, or both, and prints Markdown for section 4 of
templates/brand-guidelines-template.md. White and black are always checked as backgrounds.

CMYK and Pantone stay open on purpose: a formula cannot predict how a colour prints. Fill them in from a printed
guide or a proof.

Usage:
  python3 scripts/palette_table.py brand-symbol.svg
  python3 scripts/palette_table.py --color "Harbor Teal=#0F7C80" --color "Sand=#F2E6D0" -o palette.md
"""
import argparse
import colorsys
import os
import sys

sys.dont_write_bytecode = True  # keep the skill folder clean (no __pycache__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svglib  # noqa: E402

USES = ((4.5, "logo and all text"), (3.0, "logo and large text only"))


def hsl(hx):
    h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in svglib.hex_to_rgb(hx)])
    return f"{h * 360:.0f} {s * 100:.0f}% {l * 100:.0f}%"


def markdown(palette):
    """palette: list of (name, '#rrggbb')."""
    cell = lambda text: text.replace("|", "\\|")
    out = ["| Name | HEX | RGB | HSL | CMYK | Pantone |", "|---|---|---|---|---|---|"]
    for name, hx in palette:
        out.append(f"| {cell(name)} | {hx.upper()} | {' '.join(map(str, svglib.hex_to_rgb(hx)))} | {hsl(hx)} | … | … |")
    grounds = palette + [(n, h) for n, h in (("White", "#ffffff"), ("Black", "#000000")) if h not in [p[1] for p in palette]]
    pairs = []
    for i, (name_a, a) in enumerate(grounds):
        for name_b, b in grounds[i + 1:]:
            if a in ("#ffffff", "#000000") and b in ("#ffffff", "#000000"):
                continue
            pairs.append((svglib.contrast_ratio(a, b), name_a, name_b))
    out += ["", "| Pair (either way round) | Contrast | Use for |", "|---|---|---|"]
    for ratio, name_a, name_b in sorted(pairs, key=lambda p: -p[0]):
        use = next((text for limit, text in USES if ratio >= limit), "too little contrast")
        out.append(f"| {cell(name_a)} + {cell(name_b)} | {int(ratio * 10) / 10:.1f} : 1 | {use} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("logo", nargs="?", help="SVG to take the colours from")
    ap.add_argument("--color", action="append", default=[], metavar="NAME=HEX", help="a named palette colour (repeatable)")
    ap.add_argument("-o", "--out", help="write the Markdown to a file instead of the console")
    a = ap.parse_args()

    palette = []
    for item in a.color:
        name, _, value = item.rpartition("=")
        hx = svglib.normalize_color(value)
        if not hx:
            ap.error(f"--color needs NAME=HEX such as 'Teal=#0F7C80', not '{item}'")
        palette.append((name.strip() or hx.upper(), hx))
    if a.logo:
        known = [hx for _, hx in palette]
        palette += [(hx.upper(), hx) for hx in svglib.collect_colors(svglib.load_svg(a.logo)[1]) if hx not in known]
    if not palette:
        ap.error("give a logo SVG or at least one --color")
    text = markdown(palette)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote {a.out}  ({len(palette)} colour(s))")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
