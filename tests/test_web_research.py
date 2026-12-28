import unittest

from web_research.search import search_web


class WebResearchTests(unittest.TestCase):
    def test_returns_bounded_https_sources(self):
        def provider(query, limit):
            self.assertEqual(query, "latest science")
            self.assertEqual(limit, 3)
            return [
                {"title": " A source ", "href": "https://example.org/page", "body": "Useful   text"},
                {"title": "HTTP", "href": "http://bad.example", "body": "No"},
                {"title": "Duplicate host", "href": "https://example.org/other", "body": "Duplicate"},
                {"title": "Second", "href": "https://second.example/x", "body": "More"},
            ]
        result = search_web(" latest science ", 3, provider, include_pages=False)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["title"], "A source")
        self.assertEqual(result[0]["snippet"], "Useful text")
        self.assertTrue(all(x["url"].startswith("https://") for x in result))

    def test_rejects_invalid_query_and_limit(self):
        with self.assertRaises(ValueError):
            search_web(" ")
        with self.assertRaises(ValueError):
            search_web("ok", 0)

    def test_ignores_credentials_and_empty_snippets(self):
        result = search_web("query", provider=lambda q, n: [
            {"href": "https://user:pass@example.com", "body": "bad"},
            {"href": "https://empty.example", "body": "  "},
        ], include_pages=False)
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
