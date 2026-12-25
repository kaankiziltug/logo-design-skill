"""The clear-space diagram measures its unit from the logo; no renderer required."""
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
import clear_space

NS = '{http://www.w3.org/2000/svg}'
LOGO = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200"><rect x="50" y="60" width="300" height="80"/>'
        '<g transform="scale(2)"><circle id="dot" cx="50" cy="50" r="10"/></g></svg>')


class ClearSpace(unittest.TestCase):
    def run_script(self, *options):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            logo = Path(tmp, 'logo.svg')
            logo.write_text(LOGO, encoding='utf-8')
            with mock.patch.object(sys, 'argv', ['clear_space.py', str(logo), *options]), \
                    redirect_stdout(out), redirect_stderr(io.StringIO()):
                clear_space.main()
            return ET.parse(Path(tmp, 'logo-clear-space.svg')).getroot(), out.getvalue()

    def zone(self, root):
        """x, y, width and height of the protected zone (the second rectangle)."""
        return [float(root.findall(NS + 'rect')[1].get(k)) for k in ('x', 'y', 'width', 'height')]

    def test_unit_is_the_height_of_the_element_after_its_transform(self):
        root, out = self.run_script('--unit-from', 'dot')
        self.assertEqual(self.zone(root), [10, 20, 380, 160])
        self.assertIn('40 units on every side = 50%', out)

    def test_zone_is_a_multiple_of_the_unit_around_the_artwork(self):
        root, _ = self.run_script('--unit', '20', '--times', '1.5')
        self.assertEqual(self.zone(root), [20, 30, 360, 140])

    def test_label_is_escaped_and_shown_in_every_corner(self):
        root, _ = self.run_script('--unit', '20', '--label', '<x>')
        self.assertEqual([t.text for t in root.findall(NS + 'text')], ['<x>'] * 4)

    def test_a_missing_element_is_an_error(self):
        with self.assertRaises(SystemExit):
            self.run_script('--unit-from', 'nothing')

if __name__ == '__main__':
    unittest.main()
