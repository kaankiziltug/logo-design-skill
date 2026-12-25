"""svg_audit reports neighbouring colours that merge in greyscale."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import svg_audit

RED, GREEN, DARK_GREEN = '#d0402b', '#3f8a3a', '#12401a'


def messages(*shapes):
    body = ''.join(f'<rect x="{x}" y="32" width="96" height="192" fill="{fill}"/>' for x, fill in shapes)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, 'mark.svg')
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">{body}</svg>', encoding='utf-8')
        return [f['message'] for f in svg_audit.audit(str(path))['findings'] if f['code'] == 'similar-value']


class SimilarValue(unittest.TestCase):
    def test_touching_red_and_green_of_equal_value_are_reported_once(self):
        found = messages((32, RED), (128, GREEN), (32, RED))
        self.assertEqual(len(found), 1)
        self.assertIn('1 pair(s)', found[0])
        self.assertIn(RED, found[0])
        self.assertIn(GREEN, found[0])

    def test_colours_with_different_values_pass(self):
        self.assertEqual(messages((32, RED), (128, DARK_GREEN)), [])

    def test_shapes_with_a_gap_between_them_pass(self):
        self.assertEqual(messages((16, RED), (144, GREEN)), [])

    def test_one_colour_in_two_shapes_passes(self):
        self.assertEqual(messages((32, RED), (128, RED)), [])


if __name__ == '__main__':
    unittest.main()
