import unittest

from scripts.check_docs import INLINE_CODE_RE, LINK_RE


class DocumentationCheckerTests(unittest.TestCase):
    def test_ignores_markdown_links_inside_inline_code(self):
        tick = chr(96)
        line = tick + "[not a link](missing.md)" + tick + " and [real](README.md)"
        matches = list(LINK_RE.finditer(INLINE_CODE_RE.sub("", line)))
        self.assertEqual([match.group(1) for match in matches], ["README.md"])

    def test_ignores_multi_backtick_code_spans(self):
        tick = chr(96)
        line = tick * 2 + " " + tick + "[still code](missing.md)" + tick + " " + tick * 2 + " [real](PLAN.md)"
        matches = list(LINK_RE.finditer(INLINE_CODE_RE.sub("", line)))
        self.assertEqual([match.group(1) for match in matches], ["PLAN.md"])


if __name__ == "__main__":
    unittest.main()
