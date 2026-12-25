"""One-colour exports keep the paint inside a <mask>, which decides what is shown; no renderer required."""
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev

NS = '{http://www.w3.org/2000/svg}'
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"{root}><mask id="m"{mask}>'
       '<rect width="256" height="256" fill="white"/><circle cx="128" cy="128" r="50"{hole}/></mask>'
       '<rect width="256" height="256" fill="#0F7C80" mask="url(#m)"/></svg>')


def paint(svg):
    """Fill of the mask, of the two shapes in it, and of the visible shape."""
    root = ET.fromstring(svg)
    mask = root.find(NS + 'mask')
    return [mask.get('fill')] + [el.get('fill') for el in mask] + [root.find(NS + 'rect').get('fill')]


class MaskExports(unittest.TestCase):
    def test_only_the_visible_shape_changes_colour(self):
        svg = SVG.format(root='', mask='', hole=' fill="black"')
        for color in ('#000000', '#ffffff'):
            with self.subTest(color):
                self.assertEqual(paint(ev.recolor(svg, color))[1:], ['white', 'black', color])

    def test_a_mask_shape_without_a_fill_stays_as_it_was(self):
        self.assertEqual(paint(ev.recolor(SVG.format(root='', mask='', hole=''), '#ffffff'))[0], '#000000')
        self.assertEqual(paint(ev.recolor(SVG.format(root=' fill="#eee"', mask='', hole=''), '#000000'))[0], '#eee')
        self.assertEqual(paint(ev.recolor(SVG.format(root='', mask=' fill="gray"', hole=''), '#ffffff'))[0], 'gray')

    def test_shapes_after_an_empty_mask_change_colour(self):
        svg = '<svg><mask id="m"/><path fill="red"/><mask id="n"><path fill="white"/></mask><path fill="red"/></svg>'
        self.assertEqual(ev.recolor(svg, '#000000').count('fill="red"'), 0)
        self.assertIn('fill="white"', ev.recolor(svg, '#000000'))

if __name__ == '__main__':
    unittest.main()
