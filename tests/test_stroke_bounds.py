"""Strokes count towards the size of the artwork, so exports do not clip them."""
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev
import svg_audit
import svglib

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">{}</svg>'
LINE = '<path d="M50 100 H150" fill="none" stroke="#111" stroke-width="20"{}/>'
CASES = {
    'ring': ('<circle cx="128" cy="128" r="104" fill="none" stroke="#111" stroke-width="32"/>', (8, 8, 248, 248)),
    'butt cap': (LINE.format(''), (50, 90, 150, 110)),
    'round cap': (LINE.format(' stroke-linecap="round"'), (40, 90, 160, 110)),
    'square cap': (LINE.format(' stroke-linecap="square"'), (40, 90, 160, 110)),
    'inherited and scaled': ('<g stroke="#111" style="stroke-width:10" transform="scale(2)">'
                             '<rect x="20" y="20" width="60" height="60"/></g>', (30, 30, 170, 170)),
    'round join': ('<path d="M50 200 L100 100 L150 200" fill="none" stroke="#111" stroke-width="20" '
                   'stroke-linejoin="round" stroke-linecap="round"/>', (40, 90, 160, 210)),
    # a right-angled corner pointing up: the miter tip is half the width x sqrt(2) above it
    'miter join': ('<path d="M50 150 L100 100 L150 150" fill="none" stroke="#111" stroke-width="20"/>',
                   (42.93, 85.86, 157.07, 157.07)),
    'no stroke': ('<rect x="20" y="20" width="60" height="60" stroke="none" stroke-width="30"/>', (20, 20, 80, 80)),
}


class StrokeBounds(unittest.TestCase):
    def test_bounding_box_includes_the_stroke(self):
        for name, (shape, want) in CASES.items():
            with self.subTest(name):
                got = svglib.document_geometry(ET.fromstring(SVG.format(shape)))['bbox']
                for a, b in zip(got, want):
                    self.assertAlmostEqual(a, b, delta=0.05)

    def test_square_exports_keep_the_whole_ring_on_the_canvas(self):
        raw = SVG.format(CASES['ring'][0])
        out = ET.fromstring(ev.square_wrap(raw, ET.fromstring(raw), padding=0.02))
        self.assertGreaterEqual(min(svglib.document_geometry(out)['bbox']), 0)

    def test_audit_warns_when_a_stroke_leaves_the_canvas(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'ring.svg')
            path.write_text(SVG.format('<circle cx="128" cy="128" r="124" fill="none" stroke="#111" stroke-width="40"/>'),
                            encoding='utf-8')
            self.assertIn('overflow', [f['code'] for f in svg_audit.audit(str(path))['findings']])


if __name__ == '__main__':
    unittest.main()
