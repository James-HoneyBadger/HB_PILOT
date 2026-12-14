import hashlib
import unittest
from hbpilot.archive import ROOT, pages, photo, transcription

class ArchiveTests(unittest.TestCase):
    def test_all_pages_present(self):
        self.assertEqual(len(pages()),29)
        for number,title in pages():
            with self.subTest(number=number):
                self.assertTrue(photo(number).is_file())
                self.assertTrue(transcription(number).startswith(str(number)))
    def test_hashes(self):
        for line in (ROOT/'SHA256SUMS').read_text().splitlines():
            digest,name=line.split()
            self.assertEqual(hashlib.sha256((ROOT/'photos'/name).read_bytes()).hexdigest(),digest)
