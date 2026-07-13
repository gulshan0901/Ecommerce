import unittest

from pr_copilot.github_client import finding_fingerprint, parse_valid_right_lines
from pr_copilot.graph import dedupe_and_prioritize
from pr_copilot.models import Finding


def finding(severity="medium", title="Concrete issue"):
    return Finding(file="src/app.py", line=12, comment="This changed line introduces a concrete regression.", severity=severity, title=title, agent="security")


class DiffMappingTests(unittest.TestCase):
    def test_maps_context_and_added_lines_but_not_deleted_lines(self):
        patch = """@@ -10,4 +10,5 @@ def lookup():
 context
-old value
+new value
+another value
 tail
"""
        self.assertEqual(parse_valid_right_lines(patch), {10, 11, 12, 13})

    def test_maps_multiple_hunks(self):
        patch = "@@ -1 +1 @@\n-old\n+new\n@@ -20,0 +21,2 @@\n+one\n+two"
        self.assertEqual(parse_valid_right_lines(patch), {1, 21, 22})


class OrchestratorTests(unittest.TestCase):
    def test_deduplicates_and_keeps_higher_severity(self):
        output = dedupe_and_prioritize([finding("low"), finding("high")])
        self.assertEqual(len(output), 1)
        self.assertEqual(output[0].severity, "high")

    def test_fingerprint_is_stable(self):
        self.assertEqual(finding_fingerprint(finding()), finding_fingerprint(finding()))
        self.assertEqual(len(finding_fingerprint(finding())), 16)


if __name__ == "__main__":
    unittest.main()

