import logging
import unittest

from cwm import parse_messages
from cwm._grouping import carve_group


class TestMatchSearchLogging(unittest.TestCase):
    def test_match_logs_searching_haystack_multiline(self):
        haystack = "line one\nline two"
        with self.assertLogs("cwm", level="INFO") as cm:
            parse_messages(haystack, r"(?s).+", [])
        joined = "\n".join(cm.output)
        self.assertIn("searching a match for line one\nline two", joined)
        self.assertTrue(all(record.levelno == logging.INFO for record in cm.records))

    def test_carve_group_logs_searching_haystack(self):
        atoms = ["A", "B"]
        patterns = [("id", r"NOPE")]
        with self.assertLogs("cwm", level="INFO") as cm:
            carve_group(atoms, patterns)
        joined = "\n".join(cm.output)
        self.assertIn("searching a match for A\nB", joined)
        self.assertTrue(all(record.levelno == logging.INFO for record in cm.records))
