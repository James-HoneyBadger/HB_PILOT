import asyncio
import queue
from .studio_tools import LESSONS, highlight
from .dialects import RULES, capabilities, historical_lessons
from pathlib import Path
from .programs import program_path, save_source
import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from .runtime import Session, MODES, HISTORIC
from .media_view import paint, play_tone
from .archive_view import ArchiveView
from .examples import EXAMPLES, example_source, example_mode

import sys

PAD = sys.platform == "ios"
if PAD:
    from .pad_ui import PadStudio as Studio, attach_terminal, focus_terminal
else:
    from .mac_ui import MacStudio as Studio
    from .terminal_input import attach_terminal, focus_terminal

class PilotApp(Studio, toga.App):
    def startup(self):
        self.session = None
        self.source = toga.MultilineTextInput(value="T:HELLO FROM 1981\nT:FREDDIE PILOT LIVES AGAIN!\nE:", style=Pack(flex=1, font_family="monospace", font_size=16, color="#19354B", background_color="#FFFFFF"))
        self.output = toga.MultilineTextInput(readonly=True, style=Pack(flex=1, font_family="monospace", font_size=16, color="#124E46", background_color="#E7F4EF"))
        self.mode = toga.Selection(items=list(MODES), style=Pack(flex=1))
        self.mode.value = MODES[0]
        self.input_waiting = False
        self.input_prefix = ""
        attach_terminal(self)
        self.run_button = toga.Button("Run", on_press=self.run_program, style=Pack(width=68, height=44, background_color="#155D56", color="#FFFFFF"))
        self.editor_button = toga.Button("1981 Editor", on_press=self.run_editor, style=Pack(height=44))
        self.stop_button = toga.Button("Stop", on_press=self.stop, enabled=False, style=Pack(height=44))
        self.examples = toga.Button("Choose an example…", on_press=self.browse_examples, style=Pack(height=40))
        root = toga.Box(style=Pack(direction=COLUMN, margin=12, gap=8))
        self.status = toga.Label("Ready", style=Pack(font_weight="bold"))
        documents = Path.home() / "Documents" if PAD else self.paths.documents
        self.folder = documents / "HB PILOT"
        self.clean = self.source.value
        self.filename = toga.TextInput(placeholder="Program name", style=Pack(flex=1))
        self.saved = toga.Selection(items=self.program_names(), style=Pack(flex=1))
        self.open_button = toga.Button("Open", on_press=self.open_program, style=Pack(height=40))
        self.reference = toga.Button("Reference", on_press=self.show_reference)
        self.debug_button = toga.Button("Debug", on_press=self.debug_program)
        self.resume = toga.Button("Continue", enabled=False, on_press=self.continue_program)
        self.examples.style.flex = 1
        for button in (self.run_button, self.stop_button, self.editor_button, self.examples, self.open_button):
            button.style.height = 44 if PAD else 30
        def row(*items):
            return toga.Box(children=list(items), style=Pack(direction=ROW, gap=8, align_items="center"))

        archive = toga.Button("Archive", on_press=self.open_archive)
        if PAD:
            self.submit = toga.Button("Send", enabled=False, on_press=self.send)
            root.add(row(self.mode, self.run_button, self.stop_button, self.debug_button, self.resume))
            root.add(row(self.editor_button, self.reference, archive, self.submit))
            root.add(row(self.examples, self.saved, self.open_button, self.filename,
                         toga.Button("Save As…", on_press=self.save_program)))
        else:
            self.document_save_button = toga.Button("Save", on_press=self.save_document)
            root.add(row(toga.Button("Open…", on_press=self.open_document),
                         self.document_save_button,
                         self.mode, self.run_button, self.stop_button, self.debug_button,
                         self.resume))
            root.add(row(self.examples, self.editor_button, self.reference, archive))
        self.watch = toga.MultilineTextInput(readonly=True, style=Pack(height=54, font_family="monospace", font_size=14))
        self.editor_area = toga.Box(children=[self.source], style=Pack(direction=COLUMN, flex=1))
        self.canvas = toga.Canvas(on_press=self.canvas_click, style=Pack(width=320, height=200, background_color="white"))
        self.waiting_touch = False
        self.panel = toga.Box(children=[self.output], style=Pack(direction=ROW, flex=1, gap=10))
        self.program_pane = toga.Box(children=[
            row(toga.Label("Program", style=Pack(font_weight="bold", font_size=16, flex=1)),
                toga.Button("Side by Side", on_press=self.side_by_side),
                toga.Button("Stacked", on_press=self.stacked)),
            self.editor_area,
        ], style=Pack(direction=COLUMN, gap=6, margin_right=4))
        self.terminal_pane = toga.Box(children=[
            row(toga.Label("Terminal", style=Pack(font_weight="bold", font_size=16, flex=1)), self.status),
            self.panel,
        ], style=Pack(direction=COLUMN, gap=6, margin_left=4))
        panes = [self.program_pane, self.terminal_pane]
        if PAD:
            for pane in panes:
                pane.style.flex = 1
            self.split = toga.Box(children=panes, style=Pack(direction=COLUMN, gap=10, flex=1))
        else:
            self.split = toga.SplitContainer(content=panes, style=Pack(flex=1))
        root.add(self.split)
        self.studio = root
        self.install_menus()
        root.add(toga.Box(children=[toga.Label("Theme"), self.theme_picker,
            toga.Label("Copyright © 1981–2026 James Temple", style=Pack(flex=1, text_align="right"))],
            style=Pack(direction=ROW, gap=10, align_items="center")))
        self.main_window = toga.MainWindow(title="HB PILOT 2 — Studio", size=(1220, 780))
        self.install_window_menu()
        self.main_window.content = self.window_shell
        self.show_page(root)
        self.apply_theme(None)
        if not PAD:
            self.main_window._impl.native.setFrameAutosaveName("HB-PILOT-2-Studio")
            for widget, label in ((self.source, "PILOT source editor"),
                                  (self.output, "PILOT terminal"),
                                  (self.watch, "Debugger variables")):
                widget._impl.native_text.setAccessibilityLabel(label)
            self.mode._impl.native.setAccessibilityLabel("Interpreter mode")
            self.theme_picker._impl.native.setAccessibilityLabel("Studio theme")
            self.canvas._impl.native.setAccessibilityElement(True)
            self.canvas._impl.native.setAccessibilityRole("AXImage")
            self.canvas._impl.native.setAccessibilityLabel("PILOT graphics canvas")
        self.main_window.show()
        self.restore_layout()
        self.source.on_change = self.color_source if PAD else self.document_changed
        if not PAD:
            self.update_document_title()
        self.mode.on_change = self.mode_changed
        self.mode_changed(self.mode)

    def on_running(self):
        if not PAD:
            # The initial Cocoa layout completes asynchronously.
            asyncio.get_running_loop().call_later(.15, self.restore_pane_position)

    def mode_changed(self, widget, **kwargs):
        if self.session:
            return
        historical_editor, debugger = capabilities(self.mode.value)
        self.editor_button.enabled = historical_editor
        self.debug_button.enabled = debugger
        self.sync_commands()
        self.color_source(self.source)

    def color_source(self, widget, **kwargs):
        if not getattr(self, "_painting", False):
            self._painting = True
            try:
                highlight(widget, mode=self.mode.value, dark=self.dark_theme, theme=self.theme_picker.value)
            finally:
                self._painting = False

    def show_reference(self, widget):
        if not hasattr(self, "guide") or getattr(self, "guide_mode", None) != self.mode.value:
            self.guide_mode = self.mode.value
            lessons = LESSONS if self.guide_mode == MODES[5] else historical_lessons(self.guide_mode)
            rows = toga.Box(style=Pack(direction=COLUMN, gap=9))
            self.lessons = {}
            if self.guide_mode == MODES[6]:
                lessons = [
                    ("IF, ELSE, ENDIF", "Compare integers with =, !=, <, <=, > or >=. ELSE is optional.",
                     "C:SCORE=85\nIF:SCORE>=75\nT:Pass\nELSE:\nT:Try again\nENDIF:\nE:"),
                    ("WHILE, ENDWHILE", "Test before each pass. CONTINUE retests the nearest loop. BREAK leaves it.",
                     example_source("pilot_2027")),
                ] + LESSONS
            for index, (title, description, sample) in enumerate(lessons):
                button = toga.Button("Load sample", on_press=self.load_lesson, style=Pack(height=40))
                self.lessons[button] = (index, sample)
                rows.add(toga.Box(children=[
                    toga.Label(title, style=Pack(flex=1, font_weight="bold", font_size=16)), button
                ], style=Pack(direction=ROW, align_items="center")))
                rows.add(toga.MultilineTextInput(value=description + "\n\n" + sample, readonly=True,
                    style=Pack(font_family="monospace", font_size=15, height=24*(4+sample.count("\n"))+40)))
            header = toga.Box(children=[
                toga.Label(RULES[self.guide_mode][0], style=Pack(flex=1, font_weight="bold", font_size=21)),
                toga.Button("Back", on_press=self.open_studio, style=Pack(height=44))
            ], style=Pack(direction=ROW, align_items="center"))
            self.guide = toga.Box(children=[header, toga.ScrollContainer(content=rows, horizontal=False,
                style=Pack(flex=1))], style=Pack(direction=COLUMN, margin=16, gap=10))
        self.show_page(self.guide)

    async def load_lesson(self, widget):
        if not await self.prepare_replacement():
            return
        index, sample = self.lessons[widget]
        self.open_studio(widget)
        self.source.value = self.clean = sample
        self.filename.value = f"lesson_{index+1}"
        self.saved.value = "My Programs"
        self.mode.value = self.guide_mode
        self.mode_changed(self.mode)
        self.examples.text = "Choose an example…"
        self.status.text = "Run or Debug"
        if not PAD:
            self.reset_document()

    async def debug_program(self, widget):
        if self.session:
            self.release_pause("step")
        elif self.mode.value in MODES[5:]:
            await self.execute(False, debug=True)
        else:
            await self.main_window.dialog(toga.InfoDialog("Step debugger",
                "Choose HB PILOT (Extended) or PILOT-2027 to debug."))

    def continue_program(self, widget):
        self.release_pause("continue")

    def release_pause(self, action):
        if self.session and self.resume.enabled:
            self.debug_button.enabled = self.resume.enabled = False
            self.sync_commands()
            self.status.text = "Running"
            self.session.actions.put(action)

    def open_archive(self, widget):
        if not hasattr(self, "archive"):
            self.archive = ArchiveView(self.open_studio)
        self.show_page(self.archive.root)

    def open_studio(self, widget):
        self.show_page(self.studio)
        if self.input_waiting:
            self.schedule_terminal_focus()

    def program_names(self):
        return ["My Programs", *sorted(
            p.stem for p in self.folder.glob("*.pilot")
            if p.is_file() and not p.is_symlink() and not p.name.startswith(".")
        )]

    async def replace_ok(self):
        return self.source.value == self.clean or await self.main_window.dialog(
            toga.ConfirmDialog("Discard edits?", "Continue without saving your changes?")
        )

    async def prepare_replacement(self):
        # Keep browsing available even while the interpreter waits for input.
        if getattr(self, "_replacing_program", False):
            return False
        self._replacing_program = True
        try:
            if not await self.replace_ok():
                return False
            active = self.session
            if active:
                active.cancelled.set()
                # Let execute() finish its cleanup before changing the source.
                while self.session is active:
                    await asyncio.sleep(.03)
            return True
        finally:
            self._replacing_program = False

    def browse_examples(self, widget):
        if not hasattr(self, "browser"):
            self.example_buttons = {}
            rows = toga.Box(style=Pack(direction=COLUMN, gap=6))
            for name in EXAMPLES:
                button = toga.Button(name, on_press=self.load_example, style=Pack(height=48))
                self.example_buttons[name] = button
                rows.add(toga.Box(children=[
                    button,
                    toga.Label(example_mode(name), style=Pack(flex=1)),
                ], style=Pack(direction=ROW, gap=18, align_items="center")))
                button.style.width = 190
            header = toga.Box(children=[
                toga.Label("Choose an example", style=Pack(font_size=20, font_weight="bold", flex=1)),
                toga.Button("Cancel", on_press=self.open_studio, style=Pack(height=44)),
            ], style=Pack(direction=ROW, align_items="center"))
            self.browser = toga.Box(children=[
                header, toga.ScrollContainer(content=rows, horizontal=False, style=Pack(flex=1)),
            ], style=Pack(direction=COLUMN, margin=16, gap=10))
        self.show_page(self.browser)

    async def load_example(self, widget):
        name = widget.text
        if not await self.prepare_replacement():
            return
        self.source.value = example_source(name)
        self.clean = self.source.value
        self.mode.value = example_mode(name)
        self.mode_changed(self.mode)
        self.filename.value = name
        self.saved.value = "My Programs"
        self.examples.text = "Examples" if self.main_window.size.width < 640 else "Examples · " + name
        self.output.value = ""
        self.status.text = "Loaded " + name + " — Run or Debug"
        if not PAD:
            self.reset_document()
        self.open_studio(widget)

    def refresh_programs(self):
        self.saved.items = self.program_names()
        if PAD:
            # The UIKit picker caches its row count; after replacing the
            # ListSource, reload it before selecting the newly saved file.
            self.saved._impl.native_picker.reloadAllComponents()

    async def open_program(self, widget):
        if self.saved.value == "My Programs":
            self.refresh_programs()
            self.status.text = "Select a saved program"
            return
        try:
            path = program_path(self.folder, self.saved.value)
            source = path.read_text(encoding="utf-8-sig")
            if await self.prepare_replacement():
                self.output.value = ""
                self.examples.text = "Choose an example…"
                self.source.value = source
                self.clean = self.source.value
                self.filename.value = path.stem
                self.status.text = "Opened"
        except (OSError, ValueError) as error:
            await self.main_window.dialog(toga.ErrorDialog("Cannot open program", str(error)))

    async def save_program(self, widget):
        try:
            path = program_path(self.folder, self.filename.value)
            if path.stem == "My Programs":
                raise ValueError("Choose another name.")
            if path.exists() and not await self.main_window.dialog(
                toga.ConfirmDialog("Replace program?", f"Overwrite {path.name}?")
            ):
                return
            save_source(path, self.source.value)
            self.clean = self.source.value
            self.refresh_programs()
            self.saved.value = self.filename.value = path.stem
            self.status.text = "Saved"
        except (OSError, ValueError) as error:
            await self.main_window.dialog(toga.ErrorDialog("Cannot save program", str(error)))

    def set_input_waiting(self, waiting):
        if waiting:
            self.input_prefix = self.output.value
        self.input_waiting = waiting
        self.output.readonly = not waiting
        self.style_terminal_input()
        self.sync_commands()
        if waiting:
            self.schedule_terminal_focus()

    def schedule_terminal_focus(self):
        session = self.session
        asyncio.get_running_loop().call_later(.08, self.focus_waiting_terminal, session)

    def focus_waiting_terminal(self, session):
        if session is self.session and self.input_waiting and self.current_page is self.studio:
            focus_terminal(self)

    def send(self, widget):
        if self.session and self.input_waiting:
            text = self.output.value
            if not text.startswith(self.input_prefix):
                self.output.value = self.input_prefix
                return
            answer = text[len(self.input_prefix):]
            self.set_input_waiting(False)
            self.output.value = text + "\n"
            self.output.scroll_to_bottom()
            self.status.text = "Running"
            self.session.inputs.put(answer)

    def canvas_click(self, widget, x, y, **kwargs):
        if self.session and self.waiting_touch and not self.session.cancelled.is_set():
            self.waiting_touch = False
            self.session.touches.put((max(0, min(319, int(x))), max(0, min(199, int(y)))))
            self.status.text = "Running"

    async def sound(self, value):
        session = self.session
        try:
            player = play_tone(*value)
            try:
                deadline = asyncio.get_running_loop().time() + value[1] / 1000 + .5
                while player.isPlaying() and asyncio.get_running_loop().time() < deadline:
                    if session.cancelled.is_set():
                        break
                    await asyncio.sleep(.015)
            finally:
                player.stop()
        except Exception as exc:
            self.output.value += f"[Sound unavailable: {exc}]\n"
        finally:
            session.tone_done.set()

    def stop(self, widget):
        if self.session:
            self.session.cancelled.set()

    async def run_program(self, widget):
        await self.execute(False)

    async def run_editor(self, widget):
        await self.execute(True)

    async def execute(self, editor, debug=False):
        if self.session or getattr(self, "_replacing_program", False):
            return
        if editor and self.mode.value not in HISTORIC:
            self.output.value = "Choose a historical 6502 mode for the original editor."
            return
        if self.canvas in self.panel.children:
            self.panel.remove(self.canvas)
            self.panel.style.direction = ROW
            self.panel.style.flex = 1
        drawing = []
        self.output.value = ""
        self.session = Session(self.source.value, self.mode.value, editor, debug=debug)
        self.reference.enabled = self.debug_button.enabled = self.mode.enabled = False
        if debug:
            self.source.readonly = True
            self.debug_button.text = "Step"
            self.watch.value = ""
            self.editor_area.add(self.watch)
        # Open and Examples stay available as escape routes from execution.
        self.run_button.enabled = self.editor_button.enabled = False
        if not PAD:
            self.document_save_button.enabled = False
        self.stop_button.enabled = True
        self.sync_commands()
        self.status.text = "Running"
        self.session.thread.start()
        try:
            done = False
            while not done:
                chunks = []
                dirty = False
                for _ in range(2000):
                    try:
                        kind, value = self.session.events.get_nowait()
                    except queue.Empty:
                        break
                    if self.session.cancelled.is_set() and kind in ("touch", "tone", "graphics"):
                        continue
                    if kind in ("graphics", "touch"):
                        if self.canvas not in self.panel.children:
                            # The terminal pane can be much narrower than the window.
                            self.panel.style.direction = COLUMN
                            self.panel.add(self.canvas)
                        dirty = True
                        if kind == "touch":
                            self.waiting_touch = True
                            self.status.text = "Click the canvas"
                            chunks.append(value + "\n")
                            break
                        if value[0] == "CLEAR":
                            drawing.clear()
                        else:
                            drawing.append(value)
                    elif kind == "pause":
                        line, values, matched = value
                        self.watch.value = "Match: " + str(matched) + "    " + "    ".join(
                            f"{key} = {val}" for key, val in sorted(values.items()))
                        self.status.text = f"Paused · line {line}"
                        highlight(self.source, line, mode=self.mode.value, dark=self.dark_theme, theme=self.theme_picker.value)
                        self.debug_button.enabled = self.resume.enabled = True
                        self.sync_commands()
                        break
                    elif kind == "tone":
                        if dirty:
                            paint(self.canvas, drawing)
                            dirty = False
                        await self.sound(value)
                        break
                    elif kind == "output":
                        chunks.append(value.replace("\x0c", ""))
                    elif kind == "input":
                        chunks.append(value)
                        if not self.session.cancelled.is_set():
                            self.output.value = (self.output.value + "".join(chunks))[-100000:]
                            chunks.clear()
                            self.status.text = "INPUT REQUIRED — Type in terminal; Return to send"
                            self.set_input_waiting(True)
                        break
                    elif kind == "done":
                        done = True
                if dirty:
                    paint(self.canvas, drawing)
                if chunks:
                    if self.input_waiting and self.session.cancelled.is_set():
                        self.output.value = self.input_prefix
                        self.set_input_waiting(False)
                    self.output.value = (self.output.value + "".join(chunks))[-100000:]
                    self.output.scroll_to_bottom()
                await asyncio.sleep(.03)
        finally:
            self.session.cancelled.set()
            self.waiting_touch = False
            self.reference.enabled = self.debug_button.enabled = self.mode.enabled = True
            self.resume.enabled = False
            if debug:
                self.debug_button.text = "Debug"
                self.editor_area.remove(self.watch)
                self.source.readonly = False
                self.color_source(self.source)
            self.stop_button.enabled = False
            self.status.text = "Ready"
            self.session = None
            self.open_button.enabled = self.examples.enabled = True
            self.set_input_waiting(False)
            self.run_button.enabled = True
            if not PAD:
                self.document_save_button.enabled = True
            self.mode_changed(self.mode)

def main():
    return PilotApp("HB PILOT", "com.jamestemple.hbpilot")
