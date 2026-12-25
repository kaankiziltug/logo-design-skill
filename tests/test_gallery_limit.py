"""The library gallery draws every logo that it counts."""
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import build_catalog

GALLERY = Path(build_catalog.GALLERY_PATH).read_text(encoding='utf-8')


class GalleryLimit(unittest.TestCase):
    def test_grid_is_drawn_from_every_matching_logo(self):
        for name, page in (('template', build_catalog.GALLERY_TEMPLATE), ('gallery.html', GALLERY)):
            with self.subTest(name):
                self.assertIn("$('grid').innerHTML = rows.map(", page)

    def test_gallery_is_built_from_the_current_template(self):
        before, after = build_catalog.GALLERY_TEMPLATE.split('__DATA__')
        self.assertTrue(GALLERY.startswith(before))
        self.assertTrue(GALLERY.endswith(after))

if __name__ == '__main__':
    unittest.main()
