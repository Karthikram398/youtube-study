"""Offline converter tests. Run from the repository root with unittest discovery."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare as app

HERE = Path(__file__).parent
VTT = str(HERE / "captions.vtt")
SRT = str(HERE / "screen.srt")


class ConversionTests(unittest.TestCase):
    def test_expected_file(self):
        self.assertEqual(app.prepare("My study playlist", [["Cloud detail", VTT, SRT]]),
                         (HERE / "example.json").read_text().encode())

    def test_cross_video(self):
        data = json.loads(app.prepare("Study", [["Speech", VTT], ["Visual", "-", SRT]]))
        first, second = data["videos"]
        self.assertNotIn("screen", first["moments"][0])
        self.assertNotIn("caption", second["moments"][0])
        self.assertEqual(second["moments"][1]["screen"], "Exposure +0.4")

    def test_markup_and_unicode(self):
        text = "WEBVTT\r\n\r\ncue\r\n00:01.123 --> 00:02.000 align:left\r\n<b>Café</b> &amp;\r\n東京"
        self.assertEqual(list(app.cues(text)), [(1, "Café & 東京")])

    def test_duplicate_second(self):
        sample = "00:09.000 --> 00:09.100\nFirst\n\n00:09.300 --> 00:09.600\nSecond"
        with patch.object(app, "read_track", return_value=sample):
            data = json.loads(app.prepare("Test", [["Same second", VTT]]))
            self.assertEqual(data["videos"][0]["moments"],
                             [{"seconds": 9, "kind": "context", "caption": "First Second"}])

    def test_reject_bad_timing(self):
        for cue in ("00:60.100 --> 00:62.100", "00:02.000 --> 00:01.000",
                    "00:02.500 --> 00:02.500", "WEBVTT\n00:01.000 --> 00:02.000"):
            with self.assertRaises(ValueError):
                list(app.cues(cue + "\ntext"))

    def test_limits(self):
        for value in ("a"*151, "🦊"*76, "  ", "a\x00b"):
            with self.assertRaises(ValueError):
                app.clean(value, 150)
        for group in ([], [["Title", "-"]], [["Title", VTT]] * 101):
            with self.assertRaises(ValueError):
                app.prepare("test", group)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "output.json"
            target.write_bytes(b"untouched")
            with patch.object(app.sys, "argv", ["prepare.py", "--video", "Study", VTT,
                                                "--output", str(target)]), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                app.main()
            self.assertEqual(target.read_bytes(), b"untouched")


if __name__ == "__main__":
    unittest.main()
