from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from cli_example_audit import find


class LauncherTest(unittest.TestCase):
    def test_stale_example_in_message(self):
        self.assertEqual([1], find('print("Example: python cli.py run --fast")', 'python cli.py'))

    def test_migrated_command(self):
        self.assertEqual([], find('print("Example: acme run --fast")', 'python cli.py'))

    def test_comments_are_ignored(self):
        self.assertEqual([], find('# python cli.py run\npass', 'python cli.py'))

    def test_concatenated_literal(self):
        self.assertEqual([1], find('msg = ("Usage: python " "cli.py run")', 'python cli.py'))

    def test_partial_names_and_different_paths(self):
        for s in ('notpython cli.py', '/bin/python cli.py', 'python cli.py.bak', 'python foo/cli.py'):
            self.assertEqual([], find(repr(s), 'python cli.py'))

    def test_f_string(self):
        self.assertEqual([1], find('msg = f"Usage: python cli.py run {name}"', 'python cli.py'))

    def test_line_numbers_and_deduplication(self):
        source = 'pass\nmsg = "python cli.py a or python cli.py b"\nmsg = "python cli.py c"'
        self.assertEqual([2, 3], find(source, 'python cli.py'))

    def test_cli_rejects_parse_failure(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            src = Path(tmp) / 'broken.py'
            src.write_text('if True print("hi")', encoding='utf-8')
            result = subprocess.run([sys.executable, '-B', str(root / 'cli_example_audit.py'),
                                     '--old', 'python cli.py', '--new', 'acme', str(src)],
                                    capture_output=True, text=True)
            self.assertEqual(2, result.returncode)
            self.assertIn('could not audit', result.stderr)
