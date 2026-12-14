import asyncio
import queue
import sys
from pathlib import Path
from .programs import program_path, save_source
import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from .runtime import Session, MODES, HISTORIC
from .media_view import paint, play_tone
from .archive_view import ArchiveView
from .examples import EXAMPLES, example_source, example_mode

class PilotApp(toga.App):
    def startup(self):
        self.session = None
        self.source = toga.MultilineTextInput(value="T:HELLO FROM 1981\nT:FREDDIE PILOT LIVES AGAIN!\nE:", style=Pack(flex=1, font_family="monospace", font_size=16, color="#19354B", background_color="#FFFFFF"))
        self.output = toga.MultilineTextInput(readonly=True, style=Pack(flex=1, font_family="monospace", font_size=16, color="#124E46", background_color="#E7F4EF"))
        self.mode = toga.Selection(items=list(MODES), style=Pack(flex=1))
        self.mode.value = MODES[0]
        self.answer = toga.TextInput(placeholder="Terminal input", style=Pack(flex=1), on_confirm=self.send)
        self.send_button = toga.Button("Send", on_press=self.send, enabled=False)
        self.run_button = toga.Button("Run", on_press=self.run_program, style=Pack(width=68, height=44, background_color="#155D56", color="#FFFFFF"))
        self.editor_button = toga.Button("1981 Editor", on_press=self.run_editor, style=Pack(height=44))
        self.stop_button = toga.Button("Stop", on_press=self.stop, enabled=False, style=Pack(height=44))
        self.examples = toga.Button("Choose an example…", on_press=self.browse_examples, style=Pack(height=40))
        root = toga.Box(style=Pack(direction=COLUMN, margin=16, gap=10))
        self.status = toga.Label("Ready", style=Pack(font_weight="bold"))
        root.add(toga.Box(children=[
            toga.Label("HB PILOT", style=Pack(font_size=23, font_weight="bold", flex=1)),
            toga.Button("1981 Archive · 29 pages", on_press=self.open_archive),
        ], style=Pack(direction=ROW, align_items="center")))
        root.add(toga.Box(children=[self.mode, self.run_button, self.editor_button, self.stop_button], style=Pack(direction=ROW, gap=16, align_items="center")))
        documents = Path.home() / "Documents" if sys.platform == "ios" else self.paths.documents
        self.folder = documents / "HB PILOT"
        self.clean = self.source.value
        self.filename = toga.TextInput(placeholder="Program name", style=Pack(flex=1))
        self.saved = toga.Selection(items=self.program_names(), style=Pack(flex=1))
        self.open_button = toga.Button("Open", on_press=self.open_program, style=Pack(height=40))
        root.add(self.examples)
        root.add(toga.Box(children=[
            self.saved, self.open_button, self.filename,
            toga.Button("Save As…", on_press=self.save_program, style=Pack(height=40)),
        ], style=Pack(direction=ROW, gap=12, align_items="center")))
        root.add(toga.Label("Program", style=Pack(font_weight="bold", font_size=16)))
        root.add(self.source)
        root.add(toga.Box(children=[toga.Label("Terminal", style=Pack(flex=1, font_weight="bold", font_size=16)), self.status], style=Pack(direction=ROW)))
        self.canvas = toga.Canvas(on_press=self.tap, style=Pack(width=320, height=200, background_color="white"))
        self.waiting_touch = False
        self.panel = toga.Box(children=[self.output], style=Pack(direction=ROW, flex=1, gap=10))
        root.add(self.panel)
        root.add(toga.Box(children=[self.answer, self.send_button], style=Pack(direction=ROW, gap=6)))
        root.add(toga.Label("James Temple  •  1981–2026"))
        self.main_window = toga.MainWindow(title="HB PILOT", size=(850, 700))
        self.studio = root
        self.main_window.content = root
        self.main_window.show()

    def open_archive(self, widget):
        if not hasattr(self, "archive"):
            self.archive = ArchiveView(self.open_studio)
        self.main_window.content = self.archive.root

    def open_studio(self, widget):
        self.main_window.content = self.studio

    def program_names(self):
        return ["My Programs", *sorted(
            p.stem for p in self.folder.glob("*.pilot")
            if p.is_file() and not p.is_symlink() and not p.name.startswith(".")
        )]

    async def replace_ok(self):
        return self.source.value == self.clean or await self.main_window.dialog(
            toga.ConfirmDialog("Discard edits?", "Continue without saving your changes?")
        )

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
        self.main_window.content = self.browser

    async def load_example(self, widget):
        name = widget.text
        if not await self.replace_ok():
            return
        self.source.value = example_source(name)
        self.clean = self.source.value
        self.mode.value = example_mode(name)
        self.filename.value = name
        self.saved.value = "My Programs"
        self.examples.text = "Examples · " + name
        self.status.text = "Loaded " + name
        self.open_studio(widget)

    async def open_program(self, widget):
        if self.saved.value == "My Programs":
            self.saved.items = self.program_names()
            self.status.text = "Select a saved program"
            return
        try:
            path = program_path(self.folder, self.saved.value)
            source = path.read_text(encoding="utf-8-sig")
            if await self.replace_ok():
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
            self.saved.items = self.program_names()
            self.saved.value = self.filename.value = path.stem
            self.status.text = "Saved"
        except (OSError, ValueError) as error:
            await self.main_window.dialog(toga.ErrorDialog("Cannot save program", str(error)))

    def send(self, widget):
        if self.session and self.send_button.enabled:
            self.session.inputs.put(self.answer.value)
            self.answer.value = ""
            self.status.text = "Running"
            self.send_button.enabled = False

    def tap(self, widget, x, y, **kwargs):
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

    async def execute(self, editor):
        if self.session:
            return
        if editor and self.mode.value not in HISTORIC:
            self.output.value = "Choose a historical 6502 mode for the original editor."
            return
        if self.canvas in self.panel.children:
            self.panel.remove(self.canvas)
        drawing = []
        self.output.value = ""
        self.session = Session(self.source.value, self.mode.value, editor)
        self.open_button.enabled = self.examples.enabled = False
        self.run_button.enabled = self.editor_button.enabled = False
        self.stop_button.enabled = True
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
                            self.panel.add(self.canvas)
                        dirty = True
                        if kind == "touch":
                            self.waiting_touch = True
                            self.status.text = "Tap the canvas"
                            chunks.append(value + "\n")
                            break
                        if value[0] == "CLEAR":
                            drawing.clear()
                        else:
                            drawing.append(value)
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
                        self.send_button.enabled = True
                        self.status.text = "Waiting for input"
                    elif kind == "done":
                        done = True
                if dirty:
                    paint(self.canvas, drawing)
                if chunks:
                    self.output.value = (self.output.value + "".join(chunks))[-100000:]
                await asyncio.sleep(.03)
        finally:
            self.session.cancelled.set()
            self.waiting_touch = False
            self.stop_button.enabled = False
            self.status.text = "Ready"
            self.session = None
            self.open_button.enabled = self.examples.enabled = True
            self.send_button.enabled = False
            self.run_button.enabled = self.editor_button.enabled = True

def main():
    return PilotApp("HB PILOT", "com.jamestemple.hbpilot")
