import unittest

from cwm import Match, Needle, ParseResult, parse_messages


class ParserTests(unittest.TestCase):
    def test_precedence(self):
        needles = [Needle(i, "hit", "usual") for i in ("z", "a")]
        text = "12 hit"
        self.assertEqual(parse_messages(text, ".+", needles).matches, [Match("z", "hit")])
        self.assertEqual(parse_messages(text, ".+", needles, location_regex=r"(\d+)").matches,
                         [Match("a", text)])

    def test_grouped_ignore_and_whole(self):
        text = "1 A\n2 X\n1 B\nno location"
        needles = [Needle("x", "X", "usual"), Needle("whole", "location", "whole")]
        result = parse_messages(text, ".+", needles, location_regex=r"(\d+)",
                                ignored_regexes=[r"A\n1 B", "^"])
        self.assertEqual(result, ParseResult([Match("x", "2 X"), Match("whole", "location")], [], True))

    def test_fallback(self):
        self.assertEqual(parse_messages("a\nb\nc\nd", "missing", []).unmatched_messages, ["a\nb\nc"])
        result = parse_messages("a", "missing", [Needle("w", "a", "whole")])
        self.assertEqual(result.matches, [Match("w", "a")])
        self.assertEqual(parse_messages("a", "a", [], ignored_regexes=["a"]), ParseResult([], [], True))

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            parse_messages("", ".", [Needle("x", ".", mode) for mode in ("usual", "whole")])
