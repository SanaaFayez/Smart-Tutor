import os
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


class StreamlitTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"SMARTTUTOR_ENABLE_LIVE": "0"})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.at = AppTest.from_file(APP).run()
        self.assertFalse(self.at.exception)

    def test_offline_default(self):
        self.assertEqual(self.at.sidebar.radio[0].value, "Offline demo")
        self.assertIn("no AI or search API calls", self.at.info[0].value)

    def test_resource_workflow(self):
        self.at.text_input(key="question_input").set_value("Python lists").run()
        self.at.button(key="search_button").click().run()
        self.assertFalse(self.at.exception)
        self.assertIn("Python", self.at.code[0].value)
        self.assertTrue(any("Python Tutorial" in element.value for element in self.at.text))

    def test_input_validation(self):
        self.at.button(key="search_button").click().run()
        self.assertTrue(any("Enter an ICT question" in w.value for w in self.at.warning))

    def test_no_results(self):
        self.at.text_input(key="question_input").set_value("astronomy").run()
        self.at.button(key="search_button").click().run()
        self.assertTrue(any("No resources found" in w.value for w in self.at.warning))

    def test_quiz_feedback(self):
        self.at.text_input(key="quiz_topic").set_value("SQL").run()
        self.at.button(key="quiz_button").click().run()
        self.assertFalse(self.at.exception)
        self.at.radio(key="answer_option").set_value("INNER JOIN").run()
        self.at.button(key="check_answer").click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any("Correct!" in x.value for x in self.at.success))

    def test_quiz_wrong_answer(self):
        self.at.text_input(key="quiz_topic").set_value("Python").run()
        self.at.button(key="quiz_button").click().run()
        self.at.radio(key="answer_option").set_value("tuple").run()
        self.at.button(key="check_answer").click().run()
        self.assertTrue(any("Correct answer: list" in x.value for x in self.at.error))

    def test_quiz_unknown(self):
        self.at.text_input(key="quiz_topic").set_value("astronomy").run()
        self.at.button(key="quiz_button").click().run()
        self.assertTrue(any("Offline quizzes cover" in w.value for w in self.at.warning))
