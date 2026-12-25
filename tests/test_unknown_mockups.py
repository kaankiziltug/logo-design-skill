"""The presentation board says when it cannot use a mockup or an industry from the spec."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import presentation_board as pb


def pick(**spec):
    out = io.StringIO()
    with redirect_stdout(out):
        return pb.pick_mockups(spec), out.getvalue()


class UnknownMockups(unittest.TestCase):
    def test_unknown_mockup_is_named(self):
        chosen, out = pick(mockups=['cup', 'business_card'])
        self.assertEqual(chosen[0], 'cup')
        self.assertIn('business_card', out)

    def test_unknown_industry_is_named(self):
        chosen, out = pick(industry='Aerospace')
        self.assertEqual(chosen, pb.PRESETS['services'])
        self.assertIn('aerospace', out)

    def test_known_values_print_nothing(self):
        for spec in ({'mockups': ['cup']}, {'industry': 'Coffee'}, {'industry': 'cafe'}, {}):
            with self.subTest(spec):
                self.assertEqual(pick(**spec)[1], '')

if __name__ == '__main__':
    unittest.main()
