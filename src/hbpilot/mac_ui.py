"""Mac menu commands and persistent editor preferences."""
from pathlib import Path
import toga
import shutil
from rubicon.objc import ObjCClass
from toga.style import Pack
from toga.style.pack import ROW, COLUMN
from .runtime import MODES
from .terminal_input import focus_terminal

from .themes import THEMES

class MacStudio:
    def restore_layout(self):
        self.layout_file = self.paths.config / "studio-layout-v2"
        self.pane_ratios = {"columns": .5, "stacked": .5}
        stacked = self.main_window.size.width < 1000
        try:
            lines = self.layout_file.read_text().splitlines()
            stacked = lines[0] == "stacked"
            for line in lines[1:]:
                key, value = line.split("=", 1)
                if key in self.pane_ratios:
                    ratio = float(value)
                    if .05 <= ratio <= .95:
                        self.pane_ratios[key] = ratio
        except (OSError, ValueError, IndexError):
            pass
        self.layout_stacked = None
        self.set_layout(stacked, remember=False)

    def restore_pane_position(self):
        # Toga applies its initial equal split after the native window has
        # been laid out. Restore the saved fraction after that pending pass.
        self.split._impl._split_proportion = None
        self.set_pane_ratio(self.pane_ratios["stacked" if self.layout_stacked else "columns"])

    def capture_pane_ratio(self):
        if getattr(self, "layout_stacked", None) is None:
            return
        native = self.split._impl.native
        size = native.bounds.size
        first = native.subviews.objectAtIndex(0).frame.size
        length = (size.height if self.layout_stacked else size.width) - native.dividerThickness
        if length > 0:
            ratio = (first.height if self.layout_stacked else first.width) / length
            if .05 <= ratio <= .95:
                self.pane_ratios["stacked" if self.layout_stacked else "columns"] = ratio

    def remember_layout(self):
        if not hasattr(self, "layout_file"):
            return
        self.capture_pane_ratio()
        try:
            self.layout_file.parent.mkdir(parents=True, exist_ok=True)
            self.layout_file.write_text(
                ("stacked" if self.layout_stacked else "columns") + "\n" +
                "\n".join(f"{key}={value:.6f}" for key, value in self.pane_ratios.items()) + "\n")
        except OSError:
            self.status.text = "Layout preference could not be saved"

    def set_layout(self, stacked, remember=True):
        self.open_studio(None)
        if self.layout_stacked != stacked:
            self.capture_pane_ratio()
            self.layout_stacked = stacked
            split = toga.SplitContainer
            self.split.direction = split.HORIZONTAL if stacked else split.VERTICAL
            self.set_pane_ratio(self.pane_ratios["stacked" if stacked else "columns"])
        if remember:
            self.remember_layout()

    def side_by_side(self, command):
        self.set_layout(False)

    def stacked(self, command):
        self.set_layout(True)

    def set_pane_ratio(self, ratio):
        native = self.split._impl.native
        size = native.bounds.size
        length = size.width if native.isVertical() else size.height
        if length:
            native.setPosition((length - native.dividerThickness) * ratio, ofDividerAtIndex=0)

    def balance(self, command):
        self.set_pane_ratio(.5)
        self.remember_layout()

    def install_window_menu(self):
        # The system menu bar is the primary Mac menu, not an imitation in the window.
        self.page_host = toga.Box(style=Pack(direction=COLUMN, flex=1))
        self.window_shell = toga.Box(children=[self.page_host],
                                     style=Pack(direction=COLUMN, flex=1))
        self.current_page = None
        self.document_path = None

    def show_page(self, page):
        if self.current_page is page:
            return
        if self.current_page is not None:
            self.page_host.remove(self.current_page)
        page.style.flex = 1
        self.page_host.add(page)
        self.current_page = page

    def document_changed(self, widget=None, **kwargs):
        self.color_source(self.source)
        self.update_document_title()

    def update_document_title(self):
        name = self.document_path.name if self.document_path else "Untitled"
        self.main_window.title = f"{name} — HB PILOT 2"
        native = self.main_window._impl.native
        # Let Cocoa expose the document's file location in the title bar.
        # Avoid replacing the represented URL on each editor keystroke.
        if getattr(self, "_represented_document", None) != self.document_path:
            native.representedURL = (
                ObjCClass("NSURL").fileURLWithPath(str(self.document_path))
                if self.document_path is not None else None
            )
            self._represented_document = self.document_path
        native.documentEdited = self.source.value != self.clean

    def reset_document(self):
        self.document_path = None
        self.update_document_title()

    async def on_exit(self):
        if not await self.replace_ok():
            return False
        self.remember_layout()
        if self.session:
            self.session.cancelled.set()
        return True

    async def open_document(self, command):
        self.open_studio(command)
        initial = self.document_path.parent if self.document_path else self.folder
        try:
            path = await self.main_window.dialog(toga.OpenFileDialog(
                "Open PILOT Program", initial_directory=initial if initial.is_dir() else None,
                file_types=["pilot"]))
            if path is None:
                return
            path = Path(path)
            source = path.read_text(encoding="utf-8-sig")
            if not await self.prepare_replacement():
                return
            self.document_path = path
            self.source.value = self.clean = source
            self.filename.value = path.stem
            self.examples.text = "Choose an example…"
            self.output.value = self.watch.value = ""
            self.status.text = "Opened " + path.name
            self.update_document_title()
            self.source.focus()
        except (OSError, ValueError) as error:
            await self.main_window.dialog(toga.ErrorDialog("Cannot open program", str(error)))

    async def save_document(self, command):
        if self.document_path is None:
            await self.save_document_as(command)
        else:
            await self.write_document(self.document_path)

    async def save_document_as(self, command):
        self.open_studio(command)
        hint = self.document_path or self.folder / (self.filename.value or "Untitled")
        if hint.suffix.lower() != ".pilot":
            hint = hint.with_suffix(".pilot")
        if not hint.parent.is_dir():
            hint = Path(hint.name)
        dialog = toga.SaveFileDialog(
            "Save PILOT Program As", suggested_filename=hint, file_types=["pilot"])
        # Toga 0.5.7's Cocoa save panel ignores file_types, unlike its open
        # panel. Constrain the actual NSSavePanel so the sandbox grants the
        # same .pilot pathname that the app will write and reopen.
        dialog._impl.native.allowedFileTypes = ["pilot"]
        dialog._impl.native.allowsOtherFileTypes = False
        path = await self.main_window.dialog(dialog)
        if path is not None:
            await self.write_document(Path(path))

    async def write_document(self, path):
        try:
            if path.is_symlink():
                raise ValueError("Choose a regular file.")
            source = self.source.value
            # Foundation performs an atomic write using the selected file's
            # sandbox grant. A manually-created sibling tempfile is not granted.
            if shutil.disk_usage(path.parent).free < len(source.encode("utf-8")) + 65536:
                raise OSError("Not enough free space to save this program.")
            text = ObjCClass("NSString").stringWithString(source)
            if not text.writeToFile(str(path), atomically=True, encoding=4, error=None):
                raise OSError("The selected location could not be written safely.")
            self.document_path = path
            self.clean = source
            self.filename.value = path.stem
            self.status.text = "Saved " + path.name
            self.update_document_title()
        except (OSError, ValueError) as error:
            await self.main_window.dialog(toga.ErrorDialog("Cannot save program", str(error)))

    def install_menus(self):
        self.prefs = self.paths.config / "appearance.txt"
        try:
            name, size = self.prefs.read_text().splitlines()
            self.font_size = max(12, min(32, int(size)))
        except (ValueError, OSError):
            name, self.font_size = "HB Standard", 16
        self.theme_picker = toga.Selection(items=list(THEMES), width=200)
        name = {"Slate": "Graphite", "Midnight Blue": "Deep Ocean"}.get(name, name)
        self.theme_picker.value = name if name in THEMES else "HB Standard"
        self.theme_picker.on_change = self.apply_theme
        group = toga.Group
        program = group("Program", order=31)
        themes = group("Themes", order=32)
        self.actions = {}
        def add(menu, title, fn, key=None, section=0):
            cmd = toga.Command(fn, title, group=menu, section=section,
                               order=len(self.actions),
                               shortcut=toga.Key.MOD_1 + key if key else None)
            self.actions[title] = cmd
            self.commands.add(cmd)

        add(group.FILE, "New Program", self.new_program, "n")
        add(group.FILE, "Open…", self.open_document, "o")
        add(group.FILE, "Save", self.save_document, "s")
        add(group.FILE, "Save As…", self.save_document_as, toga.Key.SHIFT + "s")
        add(group.FILE, "Choose Example…", self.browse_examples)
        add(group.VIEW, "Return to Studio", self.open_studio, "1")
        add(group.VIEW, "Side by Side", self.side_by_side, "2")
        add(group.VIEW, "Stacked", self.stacked, "3")
        add(group.VIEW, "Balance Panes", self.balance, "4")
        add(group.VIEW, "Focus Source Editor", lambda c: self.focus_editor(), toga.Key.SHIFT + "e")
        add(group.VIEW, "Focus Terminal Input", lambda c: self.focus_terminal(), toga.Key.SHIFT + "t")
        add(group.VIEW, "Larger Text", lambda c: self.resize_text(2), "=")
        add(group.VIEW, "Smaller Text", lambda c: self.resize_text(-2), "-")
        add(group.VIEW, "Actual Size", lambda c: self.resize_text(16-self.font_size), "0")
        add(program, "Run", self.from_studio(self.run_program), "r")
        add(program, "Stop", self.stop, ".")
        add(program, "Debug / Step", self.from_studio(self.debug_program), "d", 1)
        add(program, "Continue", self.continue_program, "k", 1)
        add(program, "1981 Editor", self.from_studio(self.run_editor), section=2)
        add(program, "Send Terminal Input", self.send, section=3)
        modes = group("Interpreter", order=33)
        for name in MODES:
            add(modes, name, self.choose_mode(name))
        for name in THEMES:
            add(themes, name, self.choose_theme(name))
        add(group.HELP, "Language Reference", self.show_reference)
        add(group.HELP, "1981 Archive", self.open_archive)

    def sync_commands(self):
        if not hasattr(self, "actions"):
            return
        for name, command in self.actions.items():
            if name in ("Stop", "Continue", "Debug / Step", "1981 Editor"):
                command.enabled = {"Stop": self.stop_button, "Continue": self.resume,
                    "Debug / Step": self.debug_button, "1981 Editor": self.editor_button}[name].enabled
            elif name == "Send Terminal Input":
                command.enabled = self.input_waiting
            elif name in MODES:
                command.enabled = not self.session
            elif name in ("New Program", "Open…", "Choose Example…"):
                command.enabled = True
            elif name in ("Save", "Save As…", "Language Reference", "1981 Archive", "Run"):
                command.enabled = not self.session

    def from_studio(self, action):
        async def invoke(command):
            self.open_studio(command)
            await action(command)
        return invoke

    async def new_program(self, command):
        if await self.prepare_replacement():
            self.open_studio(command)
            self.source.value = self.clean = ""
            self.filename.value = self.output.value = self.watch.value = ""
            self.saved.value = "My Programs"
            self.examples.text = "Choose an example…"
            self.status.text = "Ready"
            self.reset_document()
            self.source.focus()

    def focus_editor(self):
        self.open_studio(None)
        self.source.focus()

    def focus_terminal(self):
        self.open_studio(None)
        focus_terminal(self)

    def choose_mode(self, name):
        def select(command):
            if not self.session:
                self.open_studio(command)
                self.mode.value = name
                self.mode_changed(self.mode)
        return select

    def choose_theme(self, name):
        def select(command):
            self.theme_picker.value = name
            self.apply_theme(command)
        return select

    def resize_text(self, delta):
        self.font_size = min(32, max(12, self.font_size + delta))
        self.apply_theme(True)

    def style_terminal_input(self):
        _, _, _, _, _, ink, _, _ = THEMES[self.theme_picker.value]
        waiting = self.input_waiting
        dark = self.dark_theme
        self.status.style.color = ("#FFE39A" if dark else "#805400") if waiting else ink

    def apply_theme(self, sender, **kwargs):
        name = self.theme_picker.value
        workspace, bar, divider, paper, screen, ink, terminal_ink, accent = THEMES[name]
        dark = self.dark_theme = name in ("Graphite", "Deep Ocean")
        # Match native controls to the workspace, including popups and buttons.
        from rubicon.objc import ObjCClass
        appearance = ObjCClass("NSAppearance").appearanceNamed(
            "NSAppearanceNameDarkAqua" if dark else "NSAppearanceNameAqua")
        self.main_window._impl.native.appearance = appearance
        self.studio.style.background_color = workspace
        if hasattr(self, "window_shell"):
            self.window_shell.style.background_color = workspace
        self.run_button.style.background_color = accent
        def tint(box):
            for child in box.children:
                if isinstance(child, toga.Label):
                    child.style.color = ink
                elif isinstance(child, toga.Box):
                    tint(child)
        tint(self.studio)
        tint(self.program_pane)
        tint(self.terminal_pane)
        for widget in (self.source, self.output, self.watch):
            widget._impl.native_text.usesAdaptiveColorMappingForDarkAppearance = False
        self.source.style.background_color = paper
        self.source.style.color = ink
        if not self.session:
            self.color_source(self.source)
        for widget in (self.output, self.watch):
            widget.style.background_color = screen
            widget.style.color = terminal_ink
        from toga_cocoa.colors import native_color
        self.source._impl.native_text.insertionPointColor = native_color(self.source.style.color)
        self.output._impl.native_text.insertionPointColor = native_color(self.output.style.color)
        self.style_terminal_input()
        for widget in (self.source, self.output):
            widget.style.font_size = self.font_size
        self.watch.style.font_size = self.font_size - 2
        if sender is not None:
            try:
                self.prefs.parent.mkdir(parents=True, exist_ok=True)
                self.prefs.write_text(f"{name}\n{self.font_size}\n")
            except OSError:
                self.status.text = "Could not save appearance"
