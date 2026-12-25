"""search_library --near-color finds logos that already use a colour."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import json
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import search_library
import svglib

CATALOG = [{'file': name, 'colors': colors, 'industry': industry, 'mark_type': 'abstract'} for name, colors, industry in (
    ('near.svg', ['#ffffff', '#148085'], 'retail'), ('same.svg', ['#0f7c80'], 'finance'),
    ('red.svg', ['#d0402b'], 'finance'), ('none.svg', [], 'finance'))]


class NearColor(unittest.TestCase):
    def search(self, *options):
        out = io.StringIO()
        with mock.patch.object(sys, 'argv', ['search_library.py', *options]), \
                mock.patch.object(search_library, 'load_catalog', lambda: CATALOG), redirect_stdout(out):
            search_library.main()
        return out.getvalue()

    def files(self, *options):
        return [r['file'] for r in json.loads(self.search('--format', 'json', *options))]

    def test_known_differences(self):
        self.assertAlmostEqual(svglib.color_distance('#000000', '#ffffff'), 100, delta=0.1)
        self.assertAlmostEqual(svglib.color_distance('#ff0000', '#00ff00'), 170.6, delta=0.5)

    def test_closest_colour_comes_first(self):
        self.assertEqual(self.files('--near-color', '#0F7C80'), ['same.svg', 'near.svg'])

    def test_combines_with_other_filters(self):
        self.assertEqual(self.files('--near-color', '#0F7C80', '--industry', 'finance'), ['same.svg'])
        self.assertEqual(self.files('--near-color', '#0F7C80', '--max-distance', '1'), ['same.svg'])

    def test_table_shows_the_matching_colour(self):
        self.assertIn('#148085 (distance', self.search('--near-color', 'rgb(15, 124, 128)'))

    def test_unknown_colour_is_an_error(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            self.search('--near-color', 'nope')

if __name__ == '__main__':
    unittest.main()
