"""Colour-vision simulation in the preview sheet; no renderer required."""
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import preview_sheet as ps
import svglib


def simulate(name, color):
    """The colour a browser shows: SVG filters work on linear RGB."""
    linear = [c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4
              for c in svglib.hex_to_rgb(color)]
    out = []
    for row in ps.COLOR_VISION[name][1]:
        v = min(1, max(0, sum(a * b for a, b in zip(row, linear))))
        out.append(round(255 * (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)))
    return out


def distance(name, a, b):
    return sum((x - y) ** 2 for x, y in zip(simulate(name, a), simulate(name, b))) ** 0.5


class ColorVision(unittest.TestCase):
    def test_white_grey_and_black_are_unchanged(self):
        for name in ps.COLOR_VISION:
            for color in ('#ffffff', '#808080', '#000000'):
                with self.subTest(name=name, color=color):
                    for got, want in zip(simulate(name, color), svglib.hex_to_rgb(color)):
                        self.assertAlmostEqual(got, want, delta=1)

    def test_red_and_green_come_close_only_without_red_or_green_cones(self):
        red, green = '#c0392b', '#6b7a1e'
        self.assertLess(distance('deuteranopia', red, green), 60)
        self.assertGreater(distance('tritanopia', red, green), 100)

    def test_every_view_in_the_sheet_has_its_filter(self):
        filters = ET.fromstring(ps.color_vision_filters())
        self.assertEqual([f.get('id') for f in filters], list(ps.COLOR_VISION))
        for f in filters:
            self.assertEqual(len(f[0].get('values').split()), 20)
        block = ps.concept_block('Harbor', 'data:,', 1, '#0F7C80', 0)
        for name in ps.COLOR_VISION:
            self.assertIn(f'filter:url(#{name})', block)


if __name__ == '__main__':
    unittest.main()
