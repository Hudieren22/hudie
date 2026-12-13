"""python -m unittest -v。所有网络交互均由本地替身模拟。"""

import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import review
from tags import SAMPLE, normalize_tags, original


class TagsTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(normalize_tags(SAMPLE), ["AI", "Git", "中文"])

    def test_counterexample(self):
        self.assertEqual(original([" "]), [" "])
        self.assertEqual(normalize_tags([" "]), [])

    def test_empty(self):
        self.assertEqual(normalize_tags([]), [])
        self.assertEqual(normalize_tags(["", "  ", "\t", "\n"]), [])

    def test_keep_first_spelling_and_order(self):
        tags = [" Web ", "AI", "web", " Ai ", "Git"]
        self.assertEqual(normalize_tags(tags), ["Web", "AI", "Git"])

    def test_unicode(self):
        self.assertEqual(normalize_tags(["Straße", "STRASSE", " 代码 "]), ["Straße", "代码"])

    def test_preserve_internal_space(self):
        self.assertEqual(normalize_tags([" A I ", "AI"]), ["A I", "AI"])

    def test_no_mutation_and_idempotence(self):
        tags = SAMPLE.copy()
        once = normalize_tags(tags)
        self.assertEqual(tags, SAMPLE)
        self.assertEqual(normalize_tags(once), once)


def fake_response():
    return {
        "status": "completed",
        "output": [
            {"type": "reasoning"},
            {"type": "message", "content": [
                {"type": "output_text", "text": "反例"},
                {"type": "output_text", "text": "修复"},
            ]},
        ],
    }


class ReviewTests(unittest.TestCase):
    def test_default_preview_is_offline(self):
        with patch("review.HTTPSConnection") as connection, redirect_stdout(io.StringIO()) as out:
            self.assertEqual(review.main([]), 0)
            self.assertIn("离线预览", out.getvalue())
            connection.assert_not_called()

    def test_missing_key_or_model_fails_before_connecting(self):
        with patch.dict(os.environ, {}, clear=True), patch("review.HTTPSConnection") as connection:
            for args in (["--send"], ["--send", "--model", "demo"]):
                with self.subTest(args=args), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    review.main(args)
            connection.assert_not_called()

    def test_incomplete_or_empty_response(self):
        for status in ("incomplete", "completed"):
            with self.subTest(status=status), self.assertRaises(ValueError):
                review.read_text({"status": status, "output": []})

    @patch("review.HTTPSConnection")
    def test_mock_request_and_response(self, connection):
        client = connection.return_value
        response = io.BytesIO(json.dumps(fake_response()).encode())
        response.status = 200
        client.getresponse.return_value = response
        data = review.payload("demo")
        self.assertEqual(review.request_review(data, "test-only"), "反例\n修复")
        connection.assert_called_once_with("api.openai.com", timeout=60)
        self.assertEqual(client.request.call_args.args, ("POST", "/v1/responses"))
        sent = json.loads(client.request.call_args.kwargs["body"])
        self.assertEqual(sent, data)
        self.assertFalse(sent["store"])
        self.assertNotIn("test-only", str(sent))
        client.close.assert_called_once()

    @patch("review.HTTPSConnection")
    def test_http_error_closes_connection(self, connection):
        client = connection.return_value
        client.getresponse.return_value.status = 429
        with self.assertRaisesRegex(RuntimeError, "HTTP 429"):
            review.request_review(review.payload("demo"), "test-only")
        client.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
