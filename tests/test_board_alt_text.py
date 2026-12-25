"""Every image on the presentation board has a text alternative; no renderer required."""
from contextlib import redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import presentation_board as pb

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><rect width="9" height="9"/></svg>'


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.alts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.alts.append(dict(attrs).get('alt'))


class BoardAltText(unittest.TestCase):
    def alts(self, **spec):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'a.svg').write_text(SVG, encoding='utf-8')
            Path(tmp, 'spec.json').write_text(json.dumps({'brand': 'Smoke & "Co"', **spec}), encoding='utf-8')
            board = Path(tmp, 'board.html')
            with mock.patch.object(sys, 'argv', ['presentation_board.py', str(Path(tmp, 'spec.json')), '-o', str(board)]), \
                    redirect_stdout(io.StringIO()):
                pb.main()
            images = Images()
            images.feed(board.read_text(encoding='utf-8'))
            return images.alts

    def test_logo_is_named_and_the_rest_is_skipped(self):
        for i in range(0, len(pb.ALL_MOCKUPS), 6):
            alts = self.alts(mockups=pb.ALL_MOCKUPS[i:i + 6], concepts=[{'name': 'Tide', 'symbol': 'a.svg'}, {'symbol': 'a.svg'}])
            self.assertNotIn(None, alts)
            named = [alt for alt in alts if alt]
            self.assertEqual(named, ['Smoke & "Co" logo, Tide', 'Smoke & "Co" logo, Tide, on black',
                                     'Smoke & "Co" logo', 'Smoke & "Co" logo, on black'])

    def test_cover_of_a_final_board_is_named(self):
        self.assertEqual(self.alts(final=True, concepts=[{'symbol': 'a.svg'}])[0], 'Smoke & "Co" logo')

if __name__ == '__main__':
    unittest.main()
