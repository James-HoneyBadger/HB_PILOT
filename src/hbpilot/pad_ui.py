"""iPad workspace and UIKit terminal delegate."""
import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from rubicon.objc import NSObject, objc_method, objc_property, NSRange
from .themes import THEMES


class PadTerminal(NSObject):
    owner = objc_property(object, weak=True)

    @objc_method
    def textView_shouldChangeTextInRange_replacementText_(self, view, span: NSRange, replacement) -> bool:
        app = self.owner
        if not app.input_waiting:
            return False
        if str(replacement) == "\n":
            app.send(None)
            return False
        return (span.location >= len(app.input_prefix.encode("utf-16-le")) // 2
                and not any(c in str(replacement) for c in "\r\n"))


def attach_terminal(app):
    app.terminal_delegate = PadTerminal.alloc().init()
    app.terminal_delegate.owner = app
    app.output._impl.native.delegate = app.terminal_delegate
    for widget in (app.source, app.output):
        view = widget._impl.native
        view.autocorrectionType = 1
        view.autocapitalizationType = 0
        view.smartQuotesType = 1
        view.smartDashesType = 1


def focus_terminal(app):
    view = app.output._impl.native
    view.becomeFirstResponder()
    view.selectedRange = NSRange(len(app.output.value.encode("utf-16-le")) // 2, 0)
    view.scrollRangeToVisible(view.selectedRange)


class PadStudio:
    def install_menus(self):
        self.theme_picker = toga.Selection(items=list(THEMES), style=Pack(width=210))
        self.theme_picker.value = "HB Standard"
        self.theme_picker.on_change = self.apply_theme

    def install_window_menu(self):
        self.window_shell = toga.Box(style=Pack(direction=COLUMN, flex=1))
        self.current_page = None

    def show_page(self, page):
        if self.current_page is page:
            return
        if self.current_page is not None:
            self.window_shell.remove(self.current_page)
        page.style.flex = 1
        self.window_shell.add(page)
        self.current_page = page

    def side_by_side(self, widget):
        self.split.style.direction = ROW

    def stacked(self, widget):
        self.split.style.direction = COLUMN

    def restore_layout(self):
        if self.main_window.size.width >= 1000:
            self.side_by_side(None)
        else:
            self.stacked(None)

    def sync_commands(self):
        self.submit.enabled = self.input_waiting

    def style_terminal_input(self):
        self.status.style.color = THEMES[self.theme_picker.value][5]

    def apply_theme(self, widget, **kwargs):
        name = self.theme_picker.value
        self.dark_theme = name in ("Graphite", "Deep Ocean")
        work, _, _, paper, screen, ink, text, accent = THEMES[name]
        self.window_shell.style.background_color = work
        self.source.style.background_color = paper
        self.source.style.color = ink
        self.output.style.background_color = screen
        self.output.style.color = text
        self.run_button.style.background_color = accent
        def tint(box):
            for child in box.children:
                if isinstance(child, toga.Label):
                    child.style.color = ink
                elif isinstance(child, toga.Box):
                    tint(child)
        tint(self.studio)
        self.color_source(self.source)
