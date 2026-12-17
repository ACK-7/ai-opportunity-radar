import os
import unittest
from unittest.mock import Mock, patch

import radar


class RadarTests(unittest.TestCase):
    def test_build_digest_uses_gemini_endpoint_and_model(self):
        response = Mock()
        response.json.return_value = {
            "choices": [{"message": {"content": "One useful update"}}]
        }
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key", "GEMINI_MODEL": ""}), \
                patch.object(radar.requests, "post", return_value=response) as post:
            digest = radar.build_digest([{"title": "One", "link": "https://example.com"}])
        self.assertEqual(digest, "One useful update")
        self.assertEqual(post.call_args.args[0],
                         "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
        self.assertEqual(post.call_args.kwargs["json"]["model"], "gemini-3.5-flash-lite")
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], "Bearer test-key")

    def test_fetch_items_skips_failed_feed_and_duplicate_link(self):
        good_feed = b"""<rss version="2.0"><channel><title>Test</title>
        <item><title>One</title><link>https://example.com/one</link></item>
        <item><title>Again</title><link>https://example.com/one</link></item>
        </channel></rss>"""
        response = Mock(content=good_feed)
        response.raise_for_status.return_value = None
        with patch.object(radar, "RSS_FEEDS", [
            ("Broken", "https://example.com/broken"),
            ("Good", "https://example.com/feed"),
        ]), patch.object(radar.requests, "get", side_effect=[
            radar.requests.Timeout(), response
        ]):
            items = radar.fetch_recent_items()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["link"], "https://example.com/one")

    def test_telegram_send_uses_chat_id_and_plain_text(self):
        response = Mock(status_code=200)
        response.json.return_value = {"ok": True}
        with patch.dict(os.environ, {
            "TELEGRAM_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "12345",
        }), patch.object(radar.requests, "post", return_value=response) as post:
            radar.send_telegram_text("Hello")
        self.assertEqual(post.call_args.kwargs["json"], {
            "chat_id": "12345", "text": radar.HEADER + "Hello"
        })
        self.assertEqual(post.call_args.kwargs["timeout"], 30)

    def test_telegram_error_does_not_expose_token(self):
        response = Mock(status_code=400)
        response.json.return_value = {"ok": False, "description": "Bad Request: chat not found"}
        with patch.dict(os.environ, {
            "TELEGRAM_BOT_TOKEN": "private-token",
            "TELEGRAM_CHAT_ID": "12345",
        }), patch.object(radar.requests, "post", return_value=response):
            with self.assertRaises(RuntimeError) as error:
                radar.send_telegram_text("Hello")
        self.assertNotIn("private-token", str(error.exception))
        self.assertIn("chat not found", str(error.exception))

    def test_telegram_network_error_does_not_expose_token(self):
        with patch.dict(os.environ, {
            "TELEGRAM_BOT_TOKEN": "private-token",
            "TELEGRAM_CHAT_ID": "12345",
        }), patch.object(radar.requests, "post", side_effect=radar.requests.ConnectionError(
            "https://api.telegram.org/botprivate-token/sendMessage"
        )):
            with self.assertRaises(RuntimeError) as error:
                radar.send_telegram_text("Hello")
        self.assertNotIn("private-token", str(error.exception))


if __name__ == "__main__":
    unittest.main()
