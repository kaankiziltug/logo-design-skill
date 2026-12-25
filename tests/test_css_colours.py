"""Every common way to write a colour is understood, so one-colour exports really have one colour."""
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import export_variants as ev
import svglib

COLOURS = {
    '#0f7c80': '#0f7c80', '#0F7': '#00ff77', '#0f7c80ff': '#0f7c80', '#0f78': '#00ff77',
    'teal': '#008080', 'Tomato': '#ff6347', 'rebeccapurple': '#663399', 'darkslategrey': '#2f4f4f',
    'rgb(15, 124, 128)': '#0f7c80', 'rgb(15 124 128)': '#0f7c80', 'rgba(15, 124, 128, 0.5)': '#0f7c80',
    'rgb(15 124 128 / 50%)': '#0f7c80', 'rgb(100%, 0%, 50%)': '#ff0080',
    'hsl(182, 79%, 28%)': '#0f7c80', 'hsl(182deg 79% 28%)': '#0f7c80', 'hsla(0, 100%, 50%, 1)': '#ff0000',
}
NOT_COLOURS = ('none', 'transparent', 'currentColor', 'inherit', 'url(#g)', 'freeze', 'rgb(var(--c))', '')


class CssColours(unittest.TestCase):
    def test_colours_are_normalised(self):
        for value, want in COLOURS.items():
            with self.subTest(value):
                got = svglib.normalize_color(value)
                self.assertIsNotNone(got)
                for a, b in zip(svglib.hex_to_rgb(got), svglib.hex_to_rgb(want)):
                    self.assertAlmostEqual(a, b, delta=1)

    def test_other_values_are_not_colours(self):
        for value in NOT_COLOURS:
            with self.subTest(value):
                self.assertIsNone(svglib.normalize_color(value))

    def test_one_colour_export_replaces_every_spelling(self):
        for value in COLOURS:
            for shape in (f'<path fill="{value}"/>', f"<path fill='{value}'/>", f'<path style="stroke:{value};x:y"/>',
                          f"<path style='fill:{value}'/>", f'<style>.a{{fill:{value}}}</style>'):
                with self.subTest(shape):
                    self.assertNotIn(value, ev.recolor(shape, 'BLACK'))
                    self.assertIn('BLACK', ev.recolor(shape, 'BLACK'))

    def test_one_colour_export_leaves_other_values(self):
        for shape in ('<path fill="none"/>', "<path fill='url(#g)'/>", '<animate fill="freeze"/>'):
            with self.subTest(shape):
                self.assertEqual(ev.recolor(shape, 'BLACK'), shape)


if __name__ == '__main__':
    unittest.main()
