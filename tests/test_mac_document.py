"""Mac document lifecycle tests without opening dialogs or touching user files."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

try:
    from hbpilot.mac_ui import MacStudio
except ImportError:
    MacStudio = None


@unittest.skipIf(MacStudio is None, "desktop UI dependencies unavailable")
class MacDocumentTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        # ErrorDialog constructs native UI; use a stand-in for headless tests.
        dialog_patch = patch("hbpilot.mac_ui.toga.ErrorDialog")
        dialog_patch.start()
        self.addCleanup(dialog_patch.stop)
        self.studio = MacStudio()
        a = self.studio
        a.folder = self.folder
        a.document_path = None
        a.source = SimpleNamespace(value="T:NEW", focus=Mock())
        a.clean = "T:OLD"
        a.filename = SimpleNamespace(value="Untitled")
        a.examples = SimpleNamespace(text="Example")
        a.output = SimpleNamespace(value="previous output")
        a.watch = SimpleNamespace(value="")
        a.status = SimpleNamespace(text="")
        a.main_window = SimpleNamespace(title="", _impl=SimpleNamespace(
            native=SimpleNamespace(documentEdited=False)), dialog=AsyncMock())
        a.open_studio = Mock()
        a.prepare_replacement = AsyncMock(return_value=True)
        a.replace_ok = AsyncMock(return_value=False)

    async def test_save_and_edit(self):
        a = self.studio
        path = self.folder / "hello.pilot"
        await a.write_document(path)
        self.assertEqual(path.read_text(), "T:NEW")
        self.assertEqual(a.document_path, path)
        self.assertIn("hello.pilot", a.main_window.title)
        self.assertFalse(a.main_window._impl.native.documentEdited)
        a.source.value = "T:CHANGED"
        a.update_document_title()
        self.assertTrue(a.main_window._impl.native.documentEdited)
        await a.save_document(None)
        self.assertEqual(path.read_text(), "T:CHANGED")

    async def test_open_replacement_cancel(self):
        a = self.studio
        path = self.folder / "hello.pilot"
        path.write_text("T:OPEN")
        a.main_window.dialog.return_value = path
        a.prepare_replacement.return_value = False
        await a.open_document(None)
        self.assertEqual(a.source.value, "T:NEW")
        self.assertIsNone(a.document_path)
        a.prepare_replacement.return_value = True
        await a.open_document(None)
        self.assertEqual(a.source.value, "T:OPEN")
        self.assertEqual(a.document_path, path)
        self.assertFalse(a.main_window._impl.native.documentEdited)
        a.reset_document()
        self.assertIsNone(a.document_path)
        self.assertIn("Untitled", a.main_window.title)

    async def test_save_as_cancel_and_quit(self):
        a = self.studio
        a.main_window.dialog.return_value = None
        await a.save_document(None)
        self.assertEqual(list(self.folder.iterdir()), [])
        self.assertFalse(await a.on_exit())
        a.replace_ok.return_value = True
        self.assertTrue(await a.on_exit())


    async def test_unicode_and_empty_document(self):
        a = self.studio
        path = self.folder / "utf8.pilot"
        a.source.value = "T:héllo 🐝"
        await a.write_document(path)
        self.assertEqual(path.read_bytes(), a.source.value.encode("utf-8"))
        a.source.value = ""
        await a.save_document(None)
        self.assertEqual(path.read_bytes(), b"")

    async def test_failed_save_preserves_dirty_document(self):
        a = self.studio
        path = self.folder / "existing.pilot"
        path.write_text("T:OLD")
        with patch("hbpilot.mac_ui.save_mac_document", side_effect=OSError("denied")):
            await a.write_document(path)
        self.assertEqual(path.read_text(), "T:OLD")
        self.assertEqual(a.clean, "T:OLD")
        self.assertIsNone(a.document_path)
        a.main_window.dialog.assert_awaited_once()

    async def test_refuse_symbolic_link(self):
        a = self.studio
        target = self.folder / "original.pilot"
        target.write_text("T:OLD")
        link = self.folder / "linked.pilot"
        link.symlink_to(target)
        await a.write_document(link)
        self.assertEqual(target.read_text(), "T:OLD")
        self.assertIsNone(a.document_path)
        a.main_window.dialog.assert_awaited_once()
