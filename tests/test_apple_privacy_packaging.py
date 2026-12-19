import pathlib
import plistlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "packaging/apple/prepare_ipad_project.py"
MANIFEST = SCRIPT.with_name("OpenSSL-3.5.10.xcprivacy")

class ApplePrivacyPackagingTests(unittest.TestCase):
    def test_exact_sidecars_and_runtime_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            project = base / "HB PILOT.xcodeproj"
            project.mkdir()
            (project / "project.pbxproj").write_text("PrivacyInfo.xcprivacy in Resources")
            (base / "HBPILOT").mkdir()
            support = base / "Support/Python.xcframework"
            folders = []
            frameworks = []
            for name, archs in [("ios-arm64", ["arm64"]), ("ios-arm64_x86_64-simulator", ["arm64", "x86_64"])]:
                folder = support / name / "Python.framework"
                folder.mkdir(parents=True)
                frameworks.append(folder)
                for arch in archs:
                    ext = folder.parent / ("lib-" + arch) / "python3.13/lib-dynload"
                    ext.mkdir(parents=True)
                    (ext / "_ssl.cpython-313.so").write_bytes(b"OpenSSL 3.5.10 1 Dec 2026")
                    (ext / "_hashlib.cpython-313.so").write_bytes(b"hashlib")
                    folders.append(ext)
            command = [sys.executable, str(SCRIPT), str(project)]
            subprocess.run(command, check=True, capture_output=True)
            subprocess.run(command, check=True, capture_output=True)
            for f in frameworks:
                self.assertEqual((f / "PrivacyInfo.xcprivacy").read_bytes(), SCRIPT.with_name("PythonRuntime.xcprivacy").read_bytes())
            for f in folders:
                for name in ("_ssl", "_hashlib"):
                    self.assertEqual((f / (name + ".xcprivacy")).read_bytes(), MANIFEST.read_bytes())
            vendor = plistlib.loads(MANIFEST.read_bytes())
            self.assertFalse(vendor["NSPrivacyTracking"])
            (folders[-1] / "_ssl.cpython-313.so").write_bytes(b"OpenSSL NEW")
            result = subprocess.run(command, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Review new OpenSSL version", result.stderr)
