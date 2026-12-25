#!/usr/bin/env python3
"""Draw the clear-space diagram for the brand guidelines: the logo with its protected zone marked in units.

The unit comes from the logo, so the zone scales with it: the height of an element (give its id) or a length
in the SVG's own units. The distances are measured from the artwork, not from the edge of the viewBox.

Usage:
  python3 scripts/clear_space.py brand-horizontal.svg --unit-from dot -o clear-space.svg      # height of <... id="dot">
  python3 scripts/clear_space.py brand-symbol.svg --unit 48 --times 0.5 --label "½ dot" -o clear-space.svg

Turn it into a PNG with render_png.py. The script also prints the zone as a share of the logo's height, for the text of
the guidelines.
"""
import argparse
import html
import os
import re
import sys

sys.dont_write_bytecode = True  # keep the skill folder clean (no __pycache__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svglib  # noqa: E402


def element_height(root, element_id):
    """Height of the element with this id, in document units; None when it is missing or draws nothing."""
    parents = {c: p for p in root.iter() for c in p}
    target = next((el for el in root.iter() if el.get("id") == element_id), None)
    box = None
    for el, m in svglib.iter_shapes(root):
        node = el
        while node is not None and node is not target:
            node = parents.get(node)
        if target is not None and node is target:
            for sp in svglib.shape_to_subpaths(el):
                box = svglib.union_bbox(box, svglib.bbox_of([svglib.apply(m, p) for seg in sp
                                                             for p in svglib.segment_points(seg)]))
    return box[3] - box[1] if box else None


def diagram(path, root, zone, label="x", accent="#d6336c"):
    """SVG markup: the logo, its bounding box, the protected zone and one unit square in each corner."""
    vb = svglib.view_box(root)
    x0, y0, x1, y1 = svglib.document_geometry(root)["bbox"]
    line = max(x1 - x0, y1 - y0, zone) / 400
    pad = zone * 0.25 + 4 * line
    left, top = x0 - zone - pad, y0 - zone - pad
    width, height = x1 - x0 + 2 * (zone + pad), y1 - y0 + 2 * (zone + pad)
    r = lambda v: f"{round(v, 2):g}"
    rect = lambda x, y, w, h, extra: f'<rect x="{r(x)}" y="{r(y)}" width="{r(w)}" height="{r(h)}" {extra}/>'
    size = min(zone * 0.45, zone * 1.4 / max(1, len(label)))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{r(left)} {r(top)} {r(width)} {r(height)}" '
           f'width="{r(width)}" height="{r(height)}"><title>Clear space around the logo</title>',
           rect(left, top, width, height, 'fill="#ffffff"'),
           rect(x0 - zone, y0 - zone, x1 - x0 + 2 * zone, y1 - y0 + 2 * zone,
                f'fill="{accent}" fill-opacity="0.08" stroke="{accent}" stroke-width="{r(line)}" '
                f'stroke-dasharray="{r(line * 5)} {r(line * 4)}"'),
           rect(x0, y0, x1 - x0, y1 - y0, f'fill="#ffffff" stroke="{accent}" stroke-width="{r(line)}"')]
    for x in (x0 - zone, x1):
        for y in (y0 - zone, y1):
            out.append(rect(x, y, zone, zone, f'fill="{accent}" fill-opacity="0.16"'))
            out.append(f'<text x="{r(x + zone / 2)}" y="{r(y + zone / 2)}" font-family="system-ui, sans-serif" '
                       f'font-size="{r(size)}" fill="{accent}" text-anchor="middle" dominant-baseline="central">'
                       f'{html.escape(label)}</text>')
    out.append(f'<image x="{r(vb[0])}" y="{r(vb[1])}" width="{r(vb[2])}" height="{r(vb[3])}" '
               f'href="{svglib.svg_data_uri(path)}"/></svg>')
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("logo")
    unit = ap.add_mutually_exclusive_group(required=True)
    unit.add_argument("--unit-from", metavar="ID", help="use the height of the element with this id as the unit")
    unit.add_argument("--unit", type=float, help="length of the unit in the SVG's own units")
    ap.add_argument("--times", type=float, default=1.0, help="clear space in units (default 1)")
    ap.add_argument("--label", default="x", help="text in the corner squares (default x)")
    ap.add_argument("--accent", default="#d6336c", help="colour of the zone and the labels")
    ap.add_argument("-o", "--out", help="output SVG (default: <logo>-clear-space.svg)")
    a = ap.parse_args()

    _, root = svglib.load_svg(a.logo)
    accent = svglib.normalize_color(a.accent)
    if not accent:
        ap.error(f"--accent needs a colour such as '#d6336c', not '{a.accent}'")
    bbox = svglib.document_geometry(root)["bbox"]
    if not bbox or not svglib.view_box(root):
        ap.error(f"{a.logo} has no artwork or no viewBox")
    unit_size = element_height(root, a.unit_from) if a.unit_from else a.unit
    if not unit_size or unit_size * a.times <= 0:
        ap.error(f"no visible element with id '{a.unit_from}'" if a.unit_from else "the clear space must be larger than 0")
    zone = unit_size * a.times
    out = a.out or re.sub(r"\.svg$", "", a.logo, flags=re.I) + "-clear-space.svg"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(diagram(a.logo, root, zone, a.label, accent))
    print(f"wrote {out}")
    print(f"clear space: {zone:g} units on every side = {zone / (bbox[3] - bbox[1]) * 100:.0f}% of the logo's height")


if __name__ == "__main__":
    main()
