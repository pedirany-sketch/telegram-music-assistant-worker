import os
import unittest
from unittest.mock import patch

from bot.config import Settings, is_admin, valid_audio_url


class SettingsTests(unittest.TestCase):
    def test_telegram_token_is_required(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "TELEGRAM_BOT_TOKEN is required"):
                Settings.from_env()

    def test_env_settings_and_admins(self):
        with patch.dict(os.environ, {
            "TELEGRAM_BOT_TOKEN": "placeholder-token",
            "OPENAI_MODEL": "test-model",
            "ADMIN_USER_IDS": "12, 34",
        }, clear=True):
            settings = Settings.from_env()
        self.assertEqual(settings.openai_model, "test-model")
        self.assertTrue(is_admin(settings, 12))
        self.assertFalse(is_admin(settings, 56))

    def test_empty_allowlist_denies_users(self):
        settings = Settings(telegram_token="placeholder")
        self.assertFalse(is_admin(settings, 56))
        self.assertFalse(is_admin(settings, None))


class AudioUrlTests(unittest.TestCase):
    def test_only_absolute_https_urls_are_accepted(self):
        self.assertTrue(valid_audio_url("https://cdn.example/audio.mp3"))
        self.assertFalse(valid_audio_url("http://cdn.example/audio.mp3"))
        self.assertFalse(valid_audio_url("https:///audio.mp3"))
        self.assertFalse(valid_audio_url("file-id"))


if __name__ == "__main__":
    unittest.main()
