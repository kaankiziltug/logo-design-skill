"""The palette table lists colour codes and only recommends pairs with enough contrast."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import palette_table

LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><path fill="#0F7C80"/><path fill="#ffd700"/></svg>'


class PaletteTable(unittest.TestCase):
    def run_script(self, *options):
        out = io.StringIO()
        with mock.patch.object(sys, 'argv', ['palette_table.py', *options]), redirect_stdout(out), redirect_stderr(io.StringIO()):
            palette_table.main()
        return out.getvalue().splitlines()

    def test_codes_of_a_named_colour(self):
        self.assertIn('| Harbor Teal | #0F7C80 | 15 124 128 | 182 79% 28% | … | … |',
                      self.run_script('--color', 'Harbor Teal=#0F7C80'))

    def test_pairs_are_sorted_and_judged_by_contrast(self):
        lines = self.run_script('--color', 'Teal=#0F7C80', '--color', 'Gold=#FFD700')
        pairs = [line for line in lines if ' + ' in line]
        self.assertEqual(pairs[0], '| Gold + Black | 14.9 : 1 | logo and all text |')
        self.assertIn('| Teal + Gold | 3.5 : 1 | logo and large text only |', pairs)
        self.assertEqual(pairs[-1], '| Gold + White | 1.4 : 1 | too little contrast |')

    def test_a_ratio_is_never_rounded_up_to_a_limit(self):
        row = [line for line in self.run_script('--color', 'Grey=#777777') if 'Grey + White' in line]
        self.assertEqual(row, ['| Grey + White | 4.4 : 1 | logo and large text only |'])

    def test_logo_colours_are_added_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            logo = Path(tmp, 'logo.svg')
            logo.write_text(LOGO, encoding='utf-8')
            lines = self.run_script(str(logo), '--color', 'Teal=#0f7c80')
        self.assertEqual([line.split(' | ')[1] for line in lines[2:4]], ['#0F7C80', '#FFD700'])

    def test_missing_or_wrong_colours_are_errors(self):
        for options in ((), ('--color', 'Teal=nope')):
            with self.subTest(options), self.assertRaises(SystemExit):
                self.run_script(*options)

if __name__ == '__main__':
    unittest.main()
