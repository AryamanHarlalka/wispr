"""Privacy and local-secret guards (security pass 2026-12-14).

    PYTHONPATH=$PWD .venv/bin/python tests/test_privacy.py

Runs against a throwaway WISPR_HOME, never the real ~/.wispr.
"""
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_TMP = tempfile.mkdtemp()
os.chmod(_TMP, 0o755)
os.environ["WISPR_HOME"] = str(Path(_TMP) / "home")
os.environ.pop("WISPR_ASSISTANT_BUNDLE", None)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wispr import config, voice_engine, wake  # noqa: E402


class ConfigHomeIsPrivate(unittest.TestCase):
    def test_new_home_is_owner_only(self):
        config.ensure_home()
        mode = stat.S_IMODE(config.WISPR_HOME.stat().st_mode)
        self.assertEqual(mode & 0o077, 0, oct(mode))

    def test_existing_open_home_is_tightened(self):
        config.ensure_home()
        config.WISPR_HOME.chmod(0o755)
        config.ensure_home()
        self.assertEqual(stat.S_IMODE(config.WISPR_HOME.stat().st_mode), 0o700)


class NothingPersonalByDefault(unittest.TestCase):
    def test_no_overlay_unless_configured(self):
        self.assertEqual(config.assistant_bundle(), "")
        self.assertEqual(config.assistant_name(), "Assistant")

    def test_overlay_from_config(self):
        config.ensure_home()
        p = config.WISPR_HOME / "config.toml"
        p.write_text('[assistant]\nname = "Nova"\nbundle_id = "com.example.overlay"\n')
        try:
            self.assertEqual(config.assistant_bundle(), "com.example.overlay")
            self.assertEqual(config.assistant_name(), "Nova")
        finally:
            p.unlink()

    def test_wake_stays_off_without_overlay(self):
        with mock.patch.object(wake, "load_wake_config") as lw:
            wake.start(object())
            lw.assert_not_called()


class WakeLogsNoTranscripts(unittest.TestCase):
    def test_word_count_only(self):
        with mock.patch.object(wake, "DEBUG_FILE", Path(_TMP) / "absent"):
            out = wake._said("my bank pin is one two three four")
        self.assertNotIn("pin", out)
        self.assertEqual(out, "<8 words>")

    def test_text_only_in_debug(self):
        dbg = Path(_TMP) / "wake-debug"
        dbg.touch()
        with mock.patch.object(wake, "DEBUG_FILE", dbg):
            self.assertIn("hello", wake._said("hello there"))


class VoicedTokenStaysLocal(unittest.TestCase):
    def test_refuses_remote_url(self):
        with mock.patch.object(voice_engine, "URL", "http://example.com:8178"), \
                mock.patch.object(voice_engine, "_token", return_value="secret"), \
                mock.patch("urllib.request.urlopen") as op:
            with self.assertRaises(voice_engine.EngineUnavailable):
                voice_engine.set_vocabulary(["x"])
            op.assert_not_called()

    def test_loopback_ok(self):
        self.assertTrue(voice_engine._is_loopback("http://127.0.0.1:8178"))
        self.assertFalse(voice_engine._is_loopback("http://localhost.evil.test"))


if __name__ == "__main__":
    unittest.main()
