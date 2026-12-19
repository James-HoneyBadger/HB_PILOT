"""Keep the native iPad program picker synchronized after saving."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from hbpilot.app import PilotApp


class PadProgramPickerTests(unittest.TestCase):
    def test_refresh_reloads_native_rows(self):
        picker = Mock()
        app = SimpleNamespace(
            saved=SimpleNamespace(items=["My Programs"],
                                  _impl=SimpleNamespace(native_picker=picker)),
            program_names=lambda: ["My Programs", "newly_saved"],
        )
        picker.reloadAllComponents.side_effect = lambda: self.assertEqual(
            app.saved.items, ["My Programs", "newly_saved"])
        with patch("hbpilot.app.PAD", True):
            PilotApp.refresh_programs(app)
        picker.reloadAllComponents.assert_called_once()
