import argparse
import unittest

from onlinejudge_command.output_comparators import CompareMode
from onlinejudge_command.subcommand.generate_input import add_subparser, simple_match


class TestHackWhitespace(unittest.TestCase):
    def test_comparison(self):
        for actual, expected, default, spaces, tokens in [
            (b'1  2', b'1 2', False, True, True),
            (b'1 \r\n2\r\n', b'1\n2\n', False, True, True),
            (b'1\n2', b'1 2', False, False, True),
            (b'1\n', b'1', True, True, True),
            (b'1 3', b'1 2', False, False, False),
            (b'1', b'1 2', False, False, False),
            (b'', b'', True, True, True),
        ]:
            with self.subTest(actual=actual, expected=expected):
                self.assertEqual(simple_match(actual, expected), default)
                self.assertEqual(simple_match(actual, expected, compare_mode=CompareMode.IGNORE_SPACES), spaces)
                self.assertEqual(simple_match(actual, expected, compare_mode=CompareMode.IGNORE_SPACES_AND_NEWLINES), tokens)

    def test_non_utf8_output(self):
        self.assertTrue(simple_match(b'\xff  1', b'\xff 1', compare_mode=CompareMode.IGNORE_SPACES))
        self.assertTrue(simple_match(b'\xff\n1', b'\xff 1', compare_mode=CompareMode.IGNORE_SPACES_AND_NEWLINES))

    def test_flags(self):
        parser = argparse.ArgumentParser()
        add_subparser(parser.add_subparsers())
        for flags, mode in [
            ([], None),
            (['-S'], CompareMode.IGNORE_SPACES),
            (['-N'], CompareMode.IGNORE_SPACES_AND_NEWLINES),
            (['--ignore-spaces'], CompareMode.IGNORE_SPACES),
            (['--ignore-spaces-and-newlines'], CompareMode.IGNORE_SPACES_AND_NEWLINES),
        ]:
            with self.subTest(flags=flags):
                args = parser.parse_args(['g/i'] + flags + ['gen'])
                self.assertEqual(args.compare_mode, mode)
