from pathlib import Path
import hashlib
import json
import unittest


class PackagedLegalTests(unittest.TestCase):
    def test_packaged_notices_match_repository(self):
        root = Path(__file__).resolve().parents[1]
        legal = root / 'src/hbpilot/resources/legal'
        for name in ('LICENSE', 'LICENSE-CC-BY-4.0', 'NOTICE.md'):
            with self.subTest(name=name):
                self.assertEqual((root / name).read_bytes(), (legal / name).read_bytes())

    def test_runtime_notices_are_complete_and_pinned(self):
        runtime = Path(__file__).resolve().parents[1] / 'src/hbpilot/resources/legal/runtime'
        inventory = json.loads((runtime / 'inventory.json').read_text())
        required = ['BLAKE2-PublicDomain.txt', 'BZip2-1.0.8-LICENSE.txt', 'CC0-1.0.txt', 'CPython-3.13-HACL-LICENSE.txt', 'CPython-3.13.17-Expat-COPYING.txt', 'CPython-3.13.18-Expat-COPYING.txt', 'NCurses-6.5-COPYING.txt', 'OpenSSL-3.5.10-LICENSE.txt', 'OpenSSL-3.5.9-LICENSE.txt', 'OpenSSL-COPYRIGHT.txt', 'SQLite-3.50.4-PublicDomain.txt', 'XZ-5.2.3-COPYING.txt', 'XZ-5.6.4-COPYING.0BSD.txt', 'XZ-5.6.4-COPYING.txt', 'libffi-3.4.7-LICENSE.txt', 'mpdecimal-4.0.0-COPYRIGHT.txt', 'mpdecimal-4.0.1-COPYRIGHT.txt']
        self.assertEqual(sorted(inventory), required)
        self.assertEqual({p.name for p in runtime.iterdir()}, set(required) | {'inventory.json'})
        for name, entry in inventory.items():
            with self.subTest(name=name):
                self.assertIn(entry['platform'], ('macOS', 'iPadOS', 'both'))
                self.assertTrue(entry['source'].startswith('https://'))
                data = (runtime / name).read_bytes()
                self.assertGreater(len(data), 80)
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry['sha256'])
