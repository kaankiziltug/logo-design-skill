"""The social avatar must survive the circular crop of social platforms; no renderer required."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import math
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev
import svglib

NS = '{http://www.w3.org/2000/svg}'
MARKS = {
    'square': ('0 0 256 256', '<rect x="16" y="16" width="224" height="224"/>'),
    'circle': ('0 0 256 256', '<circle cx="128" cy="128" r="112"/>'),
    'off-centre triangle': ('0 0 256 256', '<path d="M10 20 L200 20 L10 240 Z"/>'),
    'wide lockup': ('0 0 900 256', '<g transform="translate(20 30)"><rect width="860" height="190"/></g>'),
}


def export(view_box, shape, *options):
    with tempfile.TemporaryDirectory() as tmp:
        master = Path(tmp, 'mark.svg')
        master.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}">{shape}</svg>', encoding='utf-8')
        with mock.patch.object(sys, 'argv', ['export_variants.py', str(master), *options]), redirect_stdout(io.StringIO()):
            ev.main()
        return ET.parse(Path(tmp, 'mark-social-avatar.svg')).getroot()


def reach(root):
    """Distance from the canvas centre to the furthest point of the mark; the crop circle has radius 128."""
    root.remove(root.find(NS + 'rect'))
    return max(math.hypot(x - 128, y - 128) for el, m in svglib.iter_shapes(root)
               for sp in svglib.shape_to_subpaths(el) for seg in sp
               for x, y in (svglib.apply(m, p) for p in svglib.segment_points(seg)))


class SocialAvatar(unittest.TestCase):
    def test_whole_mark_stays_inside_the_circle(self):
        for name, mark in MARKS.items():
            for offset in ('0', '-0.04'):
                with self.subTest(mark=name, offset=offset):
                    furthest = reach(export(*mark, f'--optical-offset={offset}'))
                    self.assertLessEqual(furthest, 0.8 * 128 + 0.5)
                    self.assertGreater(furthest, 0.6 * 128)

    def test_tile_covers_the_canvas_with_the_icon_colour(self):
        tile = export(*MARKS['square'], '--icon-bg', '#0F7C80').find(NS + 'rect')
        self.assertEqual((tile.get('width'), tile.get('height'), tile.get('rx'), tile.get('fill')),
                         ('256', '256', '0', '#0F7C80'))


if __name__ == '__main__':
    unittest.main()
