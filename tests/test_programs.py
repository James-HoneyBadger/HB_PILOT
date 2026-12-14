import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from hbpilot.programs import program_path, save_source


class Programs(unittest.TestCase):
    def test_save_and_replace(self):
        with TemporaryDirectory() as root:
            path = program_path(Path(root) / "HB PILOT", "Quiz.pilot")
            self.assertEqual(path.name, "Quiz.pilot")
            for text in ("T:Hello café\nE:\n", "T:Again\nE:"):
                save_source(path, text)
                self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_invalid_names(self):
        for name in ("", ".pilot", "../test", "test/file", ".hidden"):
            with self.assertRaises(ValueError):
                program_path(Path("."), name)
