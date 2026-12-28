import unittest
from detection.analyzer import analyze_content, extract_urls

class AnalyzerTests(unittest.TestCase):
    def test_urgent_credential_message_scores(self):
        result = analyze_content(
            "URGENT account suspended. Verify your password and OTP immediately.",
            "message"
        )
        self.assertIn(result["risk"], {"Medium", "High"})
        self.assertGreater(result["score"], 0)

    def test_plain_text_returns_result(self):
        result = analyze_content("Hello, see you tomorrow.", "message")
        self.assertIn(result["risk"], {"Low", "Medium", "High"})
        self.assertIsInstance(result["indicators"], list)

    def test_url_extraction(self):
        self.assertEqual(extract_urls("Visit https://example.com now"), ["https://example.com"])

if __name__ == "__main__":
    unittest.main()
