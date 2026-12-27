import os
import unittest
from unittest.mock import patch
import Assistant as app


class AssistantTests(unittest.TestCase):
    def test_commands(self):
        for name, data in app.commands.items():
            for phrase in data["variations"]:
                self.assertEqual(app.parse(phrase.upper())[0], name)
        self.assertEqual(app.parse("this weekend"), (None, ""))
        self.assertEqual(app.parse("play The End"), ("play", "The End"))

    @patch("Assistant.speak")
    @patch("Assistant.webbrowser.open")
    def test_browser(self, launch, speak):
        app.handle_query("search for tea & coffee")
        launch.assert_called_once_with("https://www.google.com/search?q=tea+%26+coffee")

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_key(self):
        self.assertIn("OPENWEATHER_API_KEY", app.get_weather("Delhi"))

    @patch("Assistant.speak")
    def test_exit(self, speak):
        self.assertFalse(app.handle_query("exit"))
        speak.assert_called_once_with("Goodbye!")

    @patch("Assistant.listen", side_effect=["hello", "../outside"])
    @patch("Assistant.speak")
    def test_note_path(self, speak, listen):
        with patch("builtins.open") as create:
            app.note()
            create.assert_not_called()
