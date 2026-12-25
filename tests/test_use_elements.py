"""Shapes placed with <use> are measured, coloured and exported like any other shape."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import svg_audit
import svglib

SVG = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 256 256">'
       '<defs><path id="p" d="M0 0H60V60H0Z"/>'
       '<symbol id="s" viewBox="0 0 10 20"><rect width="10" height="20"/></symbol>'
       '<g id="loop"><rect width="5" height="5"/><use href="#loop" x="9"/></g></defs>{}</svg>')
CASES = {
    'href, x and y': ('<use href="#p" x="20" y="30"/>', (20, 30, 80, 90)),
    'xlink:href and transform': ('<use xlink:href="#p" x="10" transform="scale(2)"/>', (20, 0, 140, 120)),
    'two copies': ('<use href="#p"/><use href="#p" x="100" y="100"/>', (0, 0, 160, 160)),
    'symbol fitted and centred': ('<use href="#s" x="50" y="50" width="100" height="100"/>', (75, 50, 125, 150)),
    'a reference to itself': ('<use href="#loop"/>', (0, 0, 5, 5)),
    'missing target': ('<use href="#nothing"/><rect width="8" height="8"/>', (0, 0, 8, 8)),
}


class UseElements(unittest.TestCase):
    def load(self, shapes):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, 'mark.svg')
            path.write_text(SVG.format(shapes), encoding='utf-8')
            return svglib.load_svg(str(path)) + (svg_audit.audit(str(path)),)

    def test_copies_are_part_of_the_bounding_box(self):
        for name, (shapes, want) in CASES.items():
            with self.subTest(name):
                _, root, _ = self.load(shapes)
                for a, b in zip(svglib.document_geometry(root)['bbox'], want):
                    self.assertAlmostEqual(a, b, places=6)

    def test_copies_take_the_paint_of_the_use_element(self):
        _, root, _ = self.load('<use href="#p" fill="#c00"/>')
        self.assertEqual([fill for _, _, fill in svglib.painted_shape_boxes(root)], ['#cc0000'])

    def test_audit_sees_a_copy_that_leaves_the_canvas(self):
        *_, info = self.load('<use href="#p" x="230"/>')
        self.assertIn('overflow', [f['code'] for f in info['findings']])

    def test_svg_text_is_not_changed(self):
        raw, _, _ = self.load('<use href="#p"/>')
        self.assertEqual(raw, SVG.format('<use href="#p"/>'))


if __name__ == '__main__':
    unittest.main()
