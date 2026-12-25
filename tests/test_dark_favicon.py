"""favicon.svg can change colour in dark mode; no renderer required."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev
import render_png

NS = '{http://www.w3.org/2000/svg}'
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><rect width="128" height="256" fill="#14212b"/>'
       '<rect x="128" width="128" height="256" fill="#0f7c80"/></svg>')


class DarkFavicon(unittest.TestCase):
    def export(self, *options):
        """Return the SVG files written and the SVG text that each PNG was rendered from."""
        sources = {}

        def render(src, dst, w, h):
            sources[Path(dst).name] = Path(src).read_text(encoding='utf-8')
            Path(dst).write_bytes(b'\x89PNG\r\n\x1a\n' + bytes(8) + w.to_bytes(4, 'big') + h.to_bytes(4, 'big'))
            return 'fake'
        with tempfile.TemporaryDirectory() as tmp:
            master = Path(tmp, 'mark.svg')
            master.write_text(SVG, encoding='utf-8')
            with mock.patch.object(sys, 'argv', ['export_variants.py', str(master), '--web-icons', '--title', 'Harbor', *options]), \
                    mock.patch.object(render_png, 'render', render), redirect_stdout(io.StringIO()):
                ev.main()
            return {p.name: p.read_text(encoding='utf-8') for p in Path(tmp).glob('*.svg')}, sources

    def test_favicon_holds_a_light_and_a_dark_version(self):
        files, _ = self.export('--favicon-dark', '#7FD6D9')
        self.assertEqual(files['favicon.svg'], files['mark-favicon.svg'])
        root = ET.fromstring(files['favicon.svg'])
        self.assertEqual(root.find(NS + 'title').text, 'Harbor')
        self.assertIn('prefers-color-scheme:dark', root.find(NS + 'style').text)
        paint = {g.get('class'): {r.get('fill') for r in g.iter(NS + 'rect')} for g in root.findall(NS + 'g')}
        self.assertEqual(paint, {'light': {'#14212b', '#0f7c80'}, 'dark': {'#7fd6d9'}})

    def test_png_and_ico_files_use_the_light_version(self):
        _, sources = self.export('--favicon-dark', '#7FD6D9')
        self.assertNotIn('prefers-color-scheme', sources['favicon-32.png'])

    def test_default_favicon_is_unchanged(self):
        files, _ = self.export()
        self.assertEqual(files['favicon.svg'], ev.square_wrap(SVG, ET.fromstring(SVG), padding=0.02, title='Harbor'))

    def test_unknown_colour_is_an_error(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            self.export('--favicon-dark', 'nope')

if __name__ == '__main__':
    unittest.main()
