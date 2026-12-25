"""export_variants does not ignore a variant it cannot write; no renderer required."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><rect width="9" height="9"/></svg>'


class UnknownVariants(unittest.TestCase):
    def export(self, *options):
        """Return the names of the files written, and the output."""
        self.err, out = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            master = Path(tmp, 'mark.svg')
            master.write_text(SVG, encoding='utf-8')
            with mock.patch.object(sys, 'argv', ['export_variants.py', str(master), *options]), \
                    redirect_stdout(out), redirect_stderr(self.err):
                ev.main()
            return sorted(p.stem[5:] for p in Path(tmp).glob('mark-*.svg')), out.getvalue()

    def test_a_misspelled_variant_is_an_error_that_lists_the_right_names(self):
        with self.assertRaises(SystemExit) as stop:
            self.export('--only', 'blakc')
        self.assertEqual(stop.exception.code, 2)
        self.assertIn('blakc', self.err.getvalue())
        self.assertIn('app-icon', self.err.getvalue())

    def test_mono_without_a_colour_says_what_is_missing(self):
        files, out = self.export('--only', 'black', 'mono')
        self.assertEqual(files, ['black'])
        self.assertIn('--mono', out)

    def test_known_variants_and_the_default_set_are_unchanged(self):
        self.assertEqual(self.export('--only', 'white', 'favicon')[0], ['favicon', 'white'])
        files, out = self.export()
        self.assertLessEqual({'app-icon', 'black', 'favicon', 'square', 'white'}, set(files))
        self.assertNotIn('note', out)

if __name__ == '__main__':
    unittest.main()
