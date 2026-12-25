"""The library gallery names every filter for screen readers."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import build_catalog

GALLERY = Path(build_catalog.GALLERY_PATH).read_text(encoding='utf-8')


class Controls(HTMLParser):
    """Collects the filters and whether each has a name: aria-label or a surrounding <label>."""

    def __init__(self):
        super().__init__()
        self.in_label, self.named, self.status = False, {}, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'label':
            self.in_label = True
        elif tag in ('input', 'select'):
            self.named[attrs['id']] = self.in_label or bool(attrs.get('aria-label'))
        elif attrs.get('id') == 'count':
            self.status = attrs.get('role')

    def handle_endtag(self, tag):
        if tag == 'label':
            self.in_label = False


class GalleryLabels(unittest.TestCase):
    def test_every_filter_has_a_name_and_the_count_is_announced(self):
        for name, page in (('template', build_catalog.GALLERY_TEMPLATE), ('gallery.html', GALLERY)):
            with self.subTest(name):
                controls = Controls()
                controls.feed(page.split('<script>')[0])
                self.assertEqual(len(controls.named), 8)
                self.assertEqual([i for i, named in controls.named.items() if not named], [])
                self.assertEqual(controls.status, 'status')


if __name__ == '__main__':
    unittest.main()
