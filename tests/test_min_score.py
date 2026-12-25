"""svg_audit --min-score turns the delivery rule (score of about 90, no FAIL) into an exit code."""
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/logo-design/scripts'))
import svg_audit

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><title>T</title>{}</svg>'
CLEAN = SVG.format('<rect x="32" y="32" width="192" height="192"/>')
LIVE_TEXT = SVG.format('<rect x="32" y="32" width="192" height="192"/><text>Hi</text>')


class MinScore(unittest.TestCase):
    def run_audit(self, *bodies, options=()):
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            files = []
            for i, body in enumerate(bodies):
                files.append(str(Path(tmp, f'{i}.svg')))
                Path(files[-1]).write_text(body, encoding='utf-8')
            with mock.patch.object(sys, 'argv', ['svg_audit.py', *files, *options]), redirect_stdout(out), redirect_stderr(err):
                return svg_audit.main(), out.getvalue(), err.getvalue()

    def test_clean_file_passes(self):
        self.assertEqual(self.run_audit(CLEAN, options=['--min-score', '90'])[0], 0)

    def test_low_score_names_the_file(self):
        code, _, err = self.run_audit(CLEAN, LIVE_TEXT, options=['--min-score', '90'])
        self.assertEqual(code, 1)
        self.assertIn('1.svg', err)
        self.assertNotIn('0.svg', err)

    def test_a_fail_is_never_accepted(self):
        self.assertEqual(self.run_audit(LIVE_TEXT, options=['--min-score', '10'])[0], 1)

    def test_json_output_stays_valid(self):
        code, out, _ = self.run_audit(LIVE_TEXT, options=['--min-score', '90', '--json'])
        self.assertEqual(code, 1)
        self.assertEqual(len(json.loads(out)), 1)

    def test_without_the_option_findings_do_not_change_the_exit_code(self):
        self.assertEqual(self.run_audit(LIVE_TEXT)[0], 0)

if __name__ == '__main__':
    unittest.main()
