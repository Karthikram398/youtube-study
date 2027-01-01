from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import ocr


class TestOcr(unittest.TestCase):
    def test_timing(self):
        text = ocr.render(6.25, [(0, "A"), (3, "A"), (6, "B")], 3)
        self.assertIn("00:00:00.000 --> 00:00:06.000\nA", text)
        self.assertIn("00:00:06.000 --> 00:00:06.250\nB", text)
        self.assertEqual(ocr.clock(3600000), "01:00:00.000")

    def test_gap_and_markup(self):
        text = ocr.render(9, [(0, "<b>"), (3, ""), (6, "<b>")], 3)
        self.assertEqual(text.count("&lt;b&gt;"), 2)
        with self.assertRaises(ValueError):
            ocr.render(1, [(0, "")], 1)

    def test_no_overwrite_or_unsupported_input(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(ocr, "run") as runner:
            dest = Path(folder, "out.vtt")
            ocr.save(dest, "ok")
            with self.assertRaises(FileExistsError):
                ocr.save(dest, "new")
            self.assertEqual(dest.read_text(), "ok")
            with self.assertRaises(ValueError):
                ocr.scan(dest, 1)
            runner.assert_not_called()


if __name__ == '__main__':
    unittest.main()
