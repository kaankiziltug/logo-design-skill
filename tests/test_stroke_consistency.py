"""svg_audit reports hairline strokes and stroke widths that almost match."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import svg_audit


def codes(body, view_box='0 0 256 256'):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, 'mark.svg')
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}">{body}</svg>', encoding='utf-8')
        return {f['code']: f['message'] for f in svg_audit.audit(str(path))['findings']}


def line(width, y=100):
    return f'<path d="M40 {y}H200" fill="none" stroke="#111" stroke-width="{width}"/>'


class StrokeConsistency(unittest.TestCase):
    def test_almost_equal_widths_are_reported(self):
        self.assertIn('15 / 16', codes(line(16) + line(15, 160))['near-miss-stroke'])

    def test_equal_or_clearly_different_widths_pass(self):
        self.assertNotIn('near-miss-stroke', codes(line(16) + line(16, 130) + line(24, 180)))

    def test_hairline_is_reported(self):
        self.assertIn('thin-stroke', codes(line(2)))
        self.assertNotIn('thin-stroke', codes(line(12)))

    def test_width_is_inherited_and_scaled(self):
        group = '<g stroke="#111" style="stroke-width:2" transform="scale({})"><path d="M10 20H60" fill="none"/></g>'
        self.assertNotIn('thin-stroke', codes(group.format(4)))
        self.assertIn('thin-stroke', codes(group.format(1)))
        self.assertIn('near-miss-stroke', codes(group.format(4) + line(8.4)))

    def test_width_without_a_stroke_is_ignored(self):
        self.assertNotIn('thin-stroke', codes('<rect width="99" height="99" stroke-width="1"/>'))

    def test_outline_in_the_colour_of_the_fill_is_not_a_hairline(self):
        shape = '<rect width="99" height="99" fill="#111" stroke="{}" stroke-width="1"/>'
        self.assertNotIn('thin-stroke', codes(shape.format('#111111')))
        self.assertIn('thin-stroke', codes(shape.format('#c00')))

if __name__ == '__main__':
    unittest.main()
