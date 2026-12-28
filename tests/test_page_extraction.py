import unittest
from unittest.mock import patch

from web_research.page import TextExtractor, validate_public_https_url


class PageExtractionTests(unittest.TestCase):
    def test_extracts_text_and_ignores_active_or_navigation_content(self):
        parser = TextExtractor()
        parser.feed("<title>Example</title><h1>Hello</h1><p>World</p><script>ignore me</script><nav>menu</nav>")
        title, text = parser.result()
        self.assertEqual(title, "Example")
        self.assertIn("Hello", text)
        self.assertIn("World", text)
        self.assertNotIn("ignore me", text)
        self.assertNotIn("menu", text)

    def test_rejects_non_https_and_private_literal_addresses(self):
        with self.assertRaises(ValueError):
            validate_public_https_url("http://example.com")
        with self.assertRaises(ValueError):
            validate_public_https_url("https://127.0.0.1/")

    def test_rejects_domains_resolving_to_private_addresses(self):
        record = (None, None, None, None, ("10.0.0.2", 443))
        with patch("web_research.page.socket.getaddrinfo", return_value=[record]):
            with self.assertRaises(ValueError):
                validate_public_https_url("https://example.test/")


if __name__ == "__main__":
    unittest.main()
