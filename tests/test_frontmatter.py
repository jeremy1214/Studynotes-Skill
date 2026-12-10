import sys
import unittest
from pathlib import Path

ROOT = str(Path(__file__).resolve().parent.parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from study_notes.frontmatter import (
    natural_sort_key,
    parse_frontmatter,
    render_frontmatter,
    sanitize_filename,
)


class TestFrontmatter(unittest.TestCase):
    def test_sanitize_filename_removes_windows_illegal_chars_and_trailing_dots(self):
        self.assertEqual(sanitize_filename('Ch05: BJT / Av? "test" ... '), "Ch05_ BJT _ Av_ _test_")
        self.assertEqual(sanitize_filename("...   "), "untitled")
        self.assertEqual(sanitize_filename("電子學 Ch05 小訊號"), "電子學 Ch05 小訊號")

    def test_natural_sort_key_orders_chapters_numerically(self):
        items = ["Ch10", "Ch2", "Ch1", "ch05"]
        self.assertEqual(sorted(items, key=natural_sort_key), ["Ch1", "Ch2", "ch05", "Ch10"])

    def test_parse_and_render_frontmatter_roundtrip_with_colons_quotes_bom_crlf(self):
        raw = (
            '\ufeff---\r\n'
            'title: "Ch05: BJT \\"Small-Signal\\""\r\n'
            'course: "電子學1"\r\n'
            'tags:\r\n'
            '  - "BJT"\r\n'
            '  - "小訊號"\r\n'
            '---\r\n'
            'Body line 1\r\n---\r\nBody line 2\r\n'
        )
        meta, body = parse_frontmatter(raw)
        self.assertEqual(meta["title"], 'Ch05: BJT "Small-Signal"')
        self.assertEqual(meta["course"], "電子學1")
        self.assertEqual(meta["tags"], ["BJT", "小訊號"])
        self.assertIn("---\nBody line 2", body)

        rendered = render_frontmatter(meta, body)
        self.assertFalse(rendered.startswith("\ufeff"))
        meta2, body2 = parse_frontmatter(rendered)
        self.assertEqual(meta2, meta)
        self.assertEqual(body2.strip(), body.strip())

    def test_parse_frontmatter_without_header_returns_empty_dict_and_full_body(self):
        meta, body = parse_frontmatter("# Just a heading\n\n---\nSection 2\n")
        self.assertEqual(meta, {})
        self.assertTrue(body.startswith("# Just a heading"))

    def test_sanitize_filename_guards_reserved_windows_names_and_control_chars(self):
        self.assertEqual(sanitize_filename("CON"), "_CON")
        self.assertEqual(sanitize_filename("nul"), "_nul")
        self.assertEqual(sanitize_filename("COM1"), "_COM1")
        self.assertEqual(sanitize_filename("Ch01\x00\x1fTest"), "Ch01_Test")

    def test_parse_frontmatter_handles_inline_yaml_lists(self):
        raw = '---\ntitle: "Test"\ntags: [BJT, "小訊號", \'Quiz 3\']\n---\nBody\n'
        meta, _ = parse_frontmatter(raw)
        self.assertEqual(meta["tags"], ["BJT", "小訊號", "Quiz 3"])


if __name__ == "__main__":
    unittest.main()
