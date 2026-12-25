"""--title replaces a title that has an id, which is how the SVG guide writes it; no renderer required."""
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev

NS = '{http://www.w3.org/2000/svg}'
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img" aria-labelledby="name">'
       '<title id="name">Draft 3</title><rect width="192" height="192"/></svg>')


class TitleId(unittest.TestCase):
    def test_new_title_is_the_only_one_and_labels_the_image(self):
        root = ET.fromstring(ev.set_title(SVG, 'Harbor logo'))
        titles = [(t.get('id'), t.text) for t in root.iter(NS + 'title')]
        self.assertEqual(titles, [(root.get('aria-labelledby'), 'Harbor logo')])

    def test_square_exports_hold_one_title(self):
        root = ET.fromstring(ev.square_wrap(SVG, ET.fromstring(SVG), title='Harbor logo'))
        self.assertEqual([t.text for t in root.iter(NS + 'title')], ['Harbor logo'])

    def test_no_id_is_added_without_aria_labelledby(self):
        root = ET.fromstring(ev.set_title(SVG.replace(' aria-labelledby="name"', ''), 'Harbor logo'))
        self.assertEqual([t.attrib for t in root.iter(NS + 'title')], [{}])

if __name__ == '__main__':
    unittest.main()
