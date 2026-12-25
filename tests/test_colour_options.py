"""Colour options add a missing # and refuse text that is not a colour; no renderer required."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants
import presentation_board
import preview_sheet

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><rect width="9" height="9"/></svg>'


class ColourOptions(unittest.TestCase):
    def run_script(self, script, spec_color=None, options=()):
        """Run a script on a small logo; return every text file it wrote, joined."""
        with tempfile.TemporaryDirectory() as tmp:
            logo, spec, out = Path(tmp, 'mark.svg'), Path(tmp, 'spec.json'), Path(tmp, 'out')
            out.mkdir()
            logo.write_text(SVG, encoding='utf-8')
            spec.write_text(json.dumps({'brand_color': spec_color, 'greyscale': False, 'concepts': [{'symbol': str(logo)}]}),
                            encoding='utf-8')
            args = {export_variants: [str(logo), '--only', 'app-icon', '--out-dir', str(out)],
                    preview_sheet: [str(logo), '-o', str(out / 'sheet.html')],
                    presentation_board: [str(spec), '-o', str(out / 'board.html')]}[script]
            with mock.patch.object(sys, 'argv', ['script', *args, *options]), \
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                script.main()
            return ''.join(p.read_text(encoding='utf-8') for p in out.iterdir())

    def test_missing_hash_is_added(self):
        self.assertIn('fill="#0F7C80"', self.run_script(export_variants, options=['--icon-bg', '0F7C80']))
        self.assertIn('background:#0F7C80', self.run_script(preview_sheet, options=['--brand-color', '0F7C80']))
        self.assertIn('background:#0F7C80', self.run_script(presentation_board, '0F7C80'))

    def test_text_that_is_not_a_colour_is_an_error(self):
        for bad in ('#0F7C8', '#GGGGGG', '0F7C801', 'red;x', '"><b>'):
            with self.subTest(bad):
                for script, spec_color, options in ((export_variants, None, ['--icon-bg', bad]),
                                                    (preview_sheet, None, ['--brand-color', bad]),
                                                    (presentation_board, bad, [])):
                    with self.assertRaises(SystemExit):
                        self.run_script(script, spec_color, options)

    def test_other_css_colours_and_keep_still_work(self):
        for value in ('teal', '#07c', '#0f7c80ff', 'rgb(15, 124, 128)', 'hsl(182 79% 28% / 50%)'):
            with self.subTest(value):
                self.assertIn(f'fill="{value}"', self.run_script(export_variants, options=['--icon-bg', value]))
        self.assertIn('<rect width="9" height="9"/>', self.run_script(export_variants, options=['--icon-fg', 'keep']))

if __name__ == '__main__':
    unittest.main()
