"""The delivery set includes the logo in full colour; no renderer required."""
from contextlib import redirect_stdout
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
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><title>Old</title>'
       '<rect width="128" height="256" fill="#0F7C80"/><rect x="128" width="128" height="256" fill="#FF6B4A"/></svg>')


class ColorVariant(unittest.TestCase):
    def export(self, *options):
        rendered = []
        with tempfile.TemporaryDirectory() as tmp:
            master = Path(tmp, 'mark.svg')
            master.write_text(SVG, encoding='utf-8')
            with mock.patch.object(sys, 'argv', ['export_variants.py', str(master), *options]), \
                    mock.patch.object(render_png, 'render', lambda src, dst, w, h: rendered.append(Path(dst).name) or 'fake'), \
                    redirect_stdout(io.StringIO()):
                ev.main()
            return {p.name: p.read_text(encoding='utf-8') for p in Path(tmp).glob('mark-*.svg')}, rendered

    def test_full_colour_file_keeps_the_paint_and_gets_the_title(self):
        files, _ = self.export('--title', 'Harbor logo')
        root = ET.fromstring(files['mark-color.svg'])
        self.assertEqual([t.text for t in root.iter(NS + 'title')], ['Harbor logo'])
        self.assertEqual([r.get('fill') for r in root.iter(NS + 'rect')], ['#0F7C80', '#FF6B4A'])

    def test_png_sizes_include_full_colour(self):
        _, rendered = self.export('--only', 'color', 'black', '--png', '512')
        self.assertEqual(rendered, ['mark-color-512.png', 'mark-black-512.png'])

if __name__ == '__main__':
    unittest.main()
