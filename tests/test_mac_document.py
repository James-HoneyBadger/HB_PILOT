"""Mac document lifecycle tests without opening dialogs or touching user files."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from hbpilot.mac_ui import MacStudio
class MacDocumentTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.studio = MacStudio()
        a = self.studio
        a.folder = self.folder
        a.document_path = None
        a.session = None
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

    async def test_native_represented_document_tracks_save_open_and_new(self):
        a = self.studio
        native = a.main_window._impl.native
        first = self.folder / "first #.pilot"
        second = self.folder / "second.pilot"
        await a.write_document(first)
        self.assertEqual(str(native.representedURL.path), str(first))
        original_url = native.representedURL
        a.source.value = "T:EDIT"
        a.update_document_title()
        self.assertIs(native.representedURL, original_url)
        self.assertTrue(native.documentEdited)
        await a.write_document(second)
        self.assertEqual(str(native.representedURL.path), str(second))
        a.main_window.dialog.return_value = first
        await a.open_document(None)
        self.assertEqual(str(native.representedURL.path), str(first))
        a.reset_document()
        self.assertIsNone(native.representedURL)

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

    async def test_failed_save_leaves_dirty_document(self):
        a = self.studio
        original = self.folder / "original.pilot"
        original.write_text("T:OLD")
        a.document_path = original
        a.main_window.dialog.reset_mock()
        link = self.folder / "link.pilot"
        link.symlink_to(original)
        with patch("hbpilot.mac_ui.toga.ErrorDialog"):
            await a.write_document(link)
        self.assertEqual(original.read_text(), "T:OLD")
        self.assertEqual(a.clean, "T:OLD")
        self.assertEqual(a.document_path, original)
        self.assertTrue(a.main_window.dialog.await_count)

    async def test_new_cancel_and_success(self):
        a = self.studio
        a.saved = SimpleNamespace(value="previous")
        a.prepare_replacement.return_value = False
        await a.new_program(None)
        self.assertEqual(a.source.value, "T:NEW")
        a.prepare_replacement.return_value = True
        await a.new_program(None)
        self.assertEqual(a.source.value, "")
        self.assertEqual(a.clean, "")
        self.assertFalse(a.main_window._impl.native.documentEdited)

    async def test_quit_cancels_running_program_only_if_approved(self):
        a = self.studio
        a.session = SimpleNamespace(cancelled=Mock())
        a.remember_layout = Mock()
        self.assertFalse(await a.on_exit())
        a.session.cancelled.set.assert_not_called()
        a.remember_layout.assert_not_called()
        a.replace_ok.return_value = True
        self.assertTrue(await a.on_exit())
        a.session.cancelled.set.assert_called_once()
        a.remember_layout.assert_called_once()

    async def test_restore_overrides_pending_equal_split(self):
        a = self.studio
        a.split = SimpleNamespace(_impl=SimpleNamespace(_split_proportion=.5))
        a.layout_stacked = False
        a.pane_ratios = {"columns": .625, "stacked": .42}
        a.set_pane_ratio = Mock()
        a.restore_pane_position()
        self.assertIsNone(a.split._impl._split_proportion)
        a.set_pane_ratio.assert_called_once_with(.625)
