from pathlib import Path
import unittest


class PackagedLegalTests(unittest.TestCase):
    def test_packaged_notices_match_repository(self):
        root = Path(__file__).resolve().parents[1]
        legal = root / 'src/hbpilot/resources/legal'
        for name in ('LICENSE', 'LICENSE-CC-BY-4.0', 'NOTICE.md'):
            with self.subTest(name=name):
                self.assertEqual((root / name).read_bytes(), (legal / name).read_bytes())
