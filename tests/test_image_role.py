"""Titled exports are announced as one named image; no renderer required."""
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"{}><rect width="192" height="192"/></svg>'


class ImageRole(unittest.TestCase):
    def test_title_brings_the_image_role(self):
        for out in (ev.set_title(SVG.format(''), 'Harbor'),
                    ev.square_wrap(SVG.format(''), ET.fromstring(SVG.format('')), title='Harbor')):
            with self.subTest(out):
                self.assertEqual(ET.fromstring(out).get('role'), 'img')

    def test_existing_role_is_kept(self):
        for role in (' role="img"', ' role="presentation"'):
            with self.subTest(role):
                self.assertEqual(ev.set_title(SVG.format(role), 'Harbor').count('role='), 1)

    def test_no_role_without_a_title(self):
        self.assertNotIn('role=', ev.square_wrap(SVG.format(''), ET.fromstring(SVG.format(''))))

if __name__ == '__main__':
    unittest.main()
