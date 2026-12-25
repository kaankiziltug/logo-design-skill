"""PDF export of the delivery variants; the backends are replaced, so no renderer is required."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev
import render_png

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 256"><rect width="900" height="256"/></svg>'


class PdfExport(unittest.TestCase):
    def export(self, backends):
        """Run the export with fake backends; return its output and the names of the PDF files."""
        with tempfile.TemporaryDirectory() as tmp:
            master = Path(tmp, 'mark.svg')
            master.write_text(SVG, encoding='utf-8')
            out = io.StringIO()
            with mock.patch.object(sys, 'argv', ['export_variants.py', str(master), '--only', 'black', 'white', '--pdf']), \
                    mock.patch.object(render_png, 'PDF_BACKENDS', backends), \
                    mock.patch.object(render_png, 'available_backends', lambda: [*backends, 'qlmanage']), \
                    redirect_stdout(out):
                ev.main()
            return out.getvalue(), sorted(p.name for p in Path(tmp).glob('*.pdf'))

    def test_every_variant_gets_a_pdf_the_size_of_its_viewbox(self):
        sizes = []

        def write(svg, pdf, w, h):
            sizes.append((w, h))
            Path(pdf).write_bytes(b'%PDF-1.4')
        _, files = self.export({'rsvg-convert': write})
        self.assertEqual(files, ['mark-black.pdf', 'mark-white.pdf'])
        self.assertEqual(sizes, [(900, 256)] * 2)

    def test_next_backend_is_used_when_one_fails(self):
        def fail(*_):
            raise RuntimeError
        _, files = self.export({'cairosvg': fail, 'chrome': lambda svg, pdf, w, h: Path(pdf).write_bytes(b'%PDF-1.4')})
        self.assertEqual(files, ['mark-black.pdf', 'mark-white.pdf'])

    def test_without_a_pdf_backend_the_script_says_so(self):
        out, files = self.export({})
        self.assertIn('PDF export skipped', out)
        self.assertEqual(files, [])


if __name__ == '__main__':
    unittest.main()
