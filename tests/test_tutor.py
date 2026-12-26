import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from utils.tutor_bot import (OfflineProvider, LiveProvider, TutorError, safe_resources,
                             validate_quiz, tutor_bot, generate_quiz_question)
from utils.fixtures import TOPICS


class OfflineTests(unittest.TestCase):
    def test_four_topics(self):
        for topic in TOPICS:
            with self.subTest(topic=topic):
                result = tutor_bot(topic, OfflineProvider())
                self.assertEqual(len(result.resources), 2)
                self.assertIn("Offline", result.mode)
                self.assertTrue(all(r.url.startswith("https://") for r in result.resources))

    def test_empty_and_long_input(self):
        for text in ("", "  ", "a" * 301):
            with self.subTest(text=text):
                with self.assertRaises(TutorError):
                    tutor_bot(text, OfflineProvider())

    def test_unknown_search(self):
        result = tutor_bot("astronomy", OfflineProvider())
        self.assertEqual(result.resources, ())

    def test_quiz_answer_and_explanation(self):
        quiz = generate_quiz_question("SQL", OfflineProvider())
        self.assertEqual(len(quiz.options), 4)
        self.assertTrue(quiz.check(quiz.correct_index))
        self.assertFalse(quiz.check((quiz.correct_index + 1) % 4))
        self.assertIn("INNER JOIN", quiz.explanation)
        with self.assertRaises(TutorError):
            quiz.check(-1)

    def test_unknown_quiz(self):
        with self.assertRaises(TutorError):
            generate_quiz_question("astronomy", OfflineProvider())

    def test_invalid_quiz_payload(self):
        for payload in ({}, {"question":"Q","options":["a","a","b","c"],"correct_index":0,"explanation":"e"},
                        {"question":"Q","options":["a","b","c","d"],"correct_index":4,"explanation":"e"}):
            with self.subTest(payload=payload), self.assertRaises(TutorError):
                validate_quiz(payload)

    def test_filter_links(self):
        result = safe_resources([
            {"title": "good", "link": "https://example.com/docs"},
            {"title": "duplicate", "link": "https://example.com/docs"},
            {"title": "bad", "link": "javascript:alert(1)"},
            {"title": "bad", "link": "http://example.com"},
            {"title": "bad", "link": "https://user:pass@example.com"},
            {"title": "", "link": "https://example.org"},
            {"title": None, "link": "https://example.org"},
        ])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].title, "good")


class MockedLiveTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.get = Mock()
        self.provider = LiveProvider(self.client, "test-key", "test-model", self.get)

    def respond(self, payload):
        self.client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))])

    def test_query_search_chain(self):
        self.respond({"query": "python list tutorial"})
        self.get.return_value.json.return_value = {
            "organic_results": [{"title": "Python docs", "link": "https://docs.python.org/3/tutorial/"}]}
        result = tutor_bot("How do lists work?", self.provider)
        self.assertEqual(result.query, "python list tutorial")
        self.assertEqual(len(result.resources), 1)
        self.client.chat.completions.create.assert_called_once()
        self.assertEqual(self.get.call_args.kwargs["params"]["q"], result.query)
        self.assertEqual(self.get.call_args.kwargs["timeout"], 15)

    def test_generated_quiz_schema(self):
        self.respond({"question":"What is a list?","options":["A","B","C","D"],
                      "correct_index":1,"explanation":"A list is mutable."})
        quiz = generate_quiz_question("Python", self.provider)
        self.assertTrue(quiz.check(1))
        self.assertEqual(self.get.call_count, 0)

    def test_bad_ai_response(self):
        self.client.chat.completions.create.side_effect = RuntimeError("secret could be in error")
        with self.assertRaisesRegex(TutorError, "AI provider unavailable") as err:
            tutor_bot("Python", self.provider)
        self.assertNotIn("secret", str(err.exception))
        self.get.assert_not_called()

    def test_search_failure_safe(self):
        self.respond({"query":"SQL docs"})
        self.get.side_effect = RuntimeError("test-key")
        with self.assertRaisesRegex(TutorError, "Search provider unavailable") as err:
            tutor_bot("SQL", self.provider)
        self.assertNotIn("test-key", str(err.exception))

    def test_live_requires_explicit_environment_toggle(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(TutorError, "disabled"):
                LiveProvider.from_env()
        with patch.dict(os.environ, {"SMARTTUTOR_ENABLE_LIVE": "1"}, clear=True):
            with self.assertRaisesRegex(TutorError, "Set OPENAI"):
                LiveProvider.from_env()

    def test_sdk_client_construction_no_network(self):
        with patch.dict(os.environ, {"SMARTTUTOR_ENABLE_LIVE":"1","OPENAI_API_KEY":"test-placeholder",
                                   "SERPAPI_API_KEY":"test-placeholder","OPENAI_MODEL":"test-model"}, clear=True):
            live = LiveProvider.from_env()
            self.assertTrue(callable(live.client.chat.completions.create))
            live.client.close()


if __name__ == "__main__":
    unittest.main()
