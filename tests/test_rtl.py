"""Right-to-left client text in the concept sheet and the presentation board; no renderer required."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import concept_sheet
import presentation_board
import svglib

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><circle cx="128" cy="128" r="96"/></svg>'
NS = '{http://www.w3.org/2000/svg}'


class RightToLeft(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.logo = self.dir / 'a.svg'
        self.logo.write_text(SVG, encoding='utf-8')

    def sheet(self, *args):
        argv = ['concept_sheet.py', str(self.logo), str(self.logo), '-o', str(self.dir / 'out.png'), *args]
        with mock.patch.object(sys, 'argv', argv), mock.patch.object(concept_sheet.render_png, 'render', return_value=None), \
                mock.patch('builtins.print'):
            concept_sheet.main()
        return ET.parse(self.dir / 'out.svg').getroot()

    def board(self, **spec):
        spec = {'mockups': ['business-card', 'social', 'terminal'], 'concepts': [{'name': 'A', 'symbol': 'a.svg'}], **spec}
        (self.dir / 'spec.json').write_text(json.dumps(spec), encoding='utf-8')
        out = self.dir / 'board.html'
        with mock.patch.object(sys, 'argv', ['presentation_board.py', str(self.dir / 'spec.json'), '-o', str(out)]), \
                mock.patch('builtins.print'):
            presentation_board.main()
        return out.read_text(encoding='utf-8')

    def test_direction_follows_the_first_letter(self):
        for text, want in (('مرسى', 'rtl'), ('הרבור', 'rtl'), ('24 مرسى', 'rtl'), ('Harbor مرسى', 'ltr'), ('東京', 'ltr'), ('', 'ltr')):
            with self.subTest(text=text):
                self.assertEqual(svglib.text_direction(text), want)

    def test_sheet_starts_from_the_right(self):
        cards = lambda root: [float(r.get('x')) for r in root.findall(NS + 'rect') if r.get('rx') == '18']
        ltr, rtl = self.sheet('--title', 'Harbor'), self.sheet('--title', 'مرسى')
        self.assertEqual(cards(rtl), cards(ltr)[::-1])
        title = rtl.find(NS + 'text')
        self.assertEqual((title.get('x'), title.get('direction')), ('1540', 'rtl'))
        self.assertIsNone(ltr.find(NS + 'text').get('direction'))
        self.assertEqual(cards(self.sheet('--title', 'مرسى', '--dir', 'ltr')), cards(ltr))

    def test_board_direction_and_handle(self):
        page = self.board(brand='مرسى', lang='ar', handle='marsa')
        self.assertIn("<html lang='ar' dir='rtl'>", page)
        self.assertIn('alex@marsa.com', page)
        self.assertIn('class="term" dir="ltr"', page)
        self.assertIn("<html lang='en' dir='ltr'>", self.board(brand='Harbor'))

    def test_board_without_latin_letters_keeps_a_valid_address(self):
        for brand in ('مرسى', '東京'):
            with self.subTest(brand=brand):
                self.assertIsNone(re.search(r'@[.< ]', self.board(brand=brand).split('</style>')[1]))


if __name__ == '__main__':
    unittest.main()
