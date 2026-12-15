"""Native macOS terminal input with a protected transcript."""
from rubicon.objc import NSObject, objc_method, objc_property, NSRange, SEL


def utf16_length(text):
    return len(text.encode("utf-16-le")) // 2


class HBTerminalDelegate(NSObject):
    owner = objc_property(object, weak=True)

    @objc_method
    def textView_shouldChangeTextInRange_replacementString_(self, view, affected: NSRange, replacement) -> bool:
        app = self.owner
        return bool(app.input_waiting and affected.location >= utf16_length(app.input_prefix)
                    and replacement is not None and not any(c in str(replacement) for c in ("\n", "\r")))

    @objc_method
    def textView_doCommandBySelector_(self, view, selector: SEL) -> bool:
        app = self.owner
        if app.input_waiting and selector.name in (b"insertNewline:", b"insertNewlineIgnoringFieldEditor:"):
            app.send(None)
            return True
        return False


def attach_terminal(app):
    delegate = HBTerminalDelegate.alloc().init()
    delegate.owner = app
    app.terminal_delegate = delegate
    view = app.output._impl.native_text
    view.delegate = delegate
    view.allowsUndo = False
    view.richText = False


def focus_terminal(app):
    view = app.output._impl.native_text
    if view.window is not None:
        view.window.makeFirstResponder(view)
        view.setSelectedRange(NSRange(utf16_length(app.output.value), 0))
        view.scrollRangeToVisible(view.selectedRange)
