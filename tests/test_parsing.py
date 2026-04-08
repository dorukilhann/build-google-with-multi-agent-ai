from __future__ import annotations

import unittest

from multi_agent_search.parsing import PageParser, normalize_url, tokenize, url_text


class ParsingTestCase(unittest.TestCase):
    def test_normalize_url_removes_default_port_and_fragment(self) -> None:
        self.assertEqual(
            normalize_url("HTTP://Example.com:80/docs/page#fragment"),
            "http://example.com/docs/page",
        )

    def test_normalize_url_preserves_query_and_custom_port(self) -> None:
        self.assertEqual(
            normalize_url("https://Example.com:8443/a?x=1&y=2"),
            "https://example.com:8443/a?x=1&y=2",
        )

    def test_normalize_url_rejects_blocked_schemes(self) -> None:
        self.assertIsNone(normalize_url("mailto:test@example.com"))
        self.assertIsNone(normalize_url("javascript:alert(1)"))

    def test_normalize_url_resolves_relative_links(self) -> None:
        self.assertEqual(
            normalize_url("../docs?q=1#top", "https://example.com/guide/start/"),
            "https://example.com/guide/docs?q=1",
        )

    def test_tokenize(self) -> None:
        self.assertEqual(tokenize("Alpha-beta's 2026!"), ["alpha", "beta's", "2026"])

    def test_url_text(self) -> None:
        self.assertEqual(
            url_text("https://example.com/docs/api-search?q=beta_docs"),
            "example.com  docs api search q beta docs",
        )

    def test_page_parser_extracts_title_text_and_links(self) -> None:
        parser = PageParser("https://example.com/root/")
        parser.feed(
            """
            <html>
              <head><title>Alpha Root</title><style>.x { color: red; }</style></head>
              <body>
                alpha <a href="/docs#frag">docs</a>
                <script>ignore me</script>
              </body>
            </html>
            """
        )
        self.assertEqual(parser.title, "Alpha Root")
        self.assertEqual(parser.text, "alpha docs")
        self.assertEqual(parser.links, ["https://example.com/docs"])


if __name__ == "__main__":
    unittest.main()
