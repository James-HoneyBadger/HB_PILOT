import asyncio
import queue
from pathlib import Path
import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from .runtime import Session, MODES, HISTORIC
from .archive_view import ArchiveView

class PilotApp(toga.App):
    def startup(self):
        self.session = None
        self.source = toga.MultilineTextInput(value="T:HELLO FROM 1981\nT:FREDDIE PILOT LIVES AGAIN!\nE:", style=Pack(flex=1))
        self.output = toga.MultilineTextInput(readonly=True, style=Pack(flex=1))
        self.mode = toga.Selection(items=list(MODES), style=Pack(flex=1))
        self.mode.value = MODES[0]
        self.answer = toga.TextInput(placeholder="Terminal input", style=Pack(flex=1), on_confirm=self.send)
        self.send_button = toga.Button("Send", on_press=self.send, enabled=False)
        self.run_button = toga.Button("Run", on_press=self.run_program)
        self.editor_button = toga.Button("1981 Editor", on_press=self.run_editor)
        self.stop_button = toga.Button("Stop", on_press=self.stop)
        self.examples = toga.Selection(items=sorted(p.stem for p in (Path(__file__).parent/"resources/examples").glob("*.pilot")), style=Pack(flex=1))
        root = toga.Box(style=Pack(direction=COLUMN, padding=12, gap=8))
        root.add(toga.Label("HB PILOT  •  1981–2026", style=Pack(font_size=20, font_weight="bold")))
        root.add(toga.Box(children=[self.mode, self.run_button, self.editor_button, self.stop_button], style=Pack(direction=ROW, gap=6)))
        root.add(toga.Box(children=[self.examples, toga.Button("Load example", on_press=self.load_example)], style=Pack(direction=ROW, gap=6)))
        root.add(toga.Button("The 1981 Archive", on_press=self.open_archive))
        root.add(toga.Label("Program"))
        root.add(self.source)
        root.add(toga.Label("Terminal"))
        root.add(self.output)
        root.add(toga.Box(children=[self.answer, self.send_button], style=Pack(direction=ROW, gap=6)))
        root.add(toga.Label("James (Freddie) Temple  •  Historical reconstruction"))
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

    def load_example(self, widget):
        path = Path(__file__).parent/"resources/examples"/(self.examples.value+".pilot")
        self.source.value = path.read_bytes().decode("ascii") if path.exists() else self.source.value

    def send(self, widget):
        if self.session and self.send_button.enabled:
            self.session.inputs.put(self.answer.value)
            self.answer.value = ""
            self.send_button.enabled = False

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
        self.output.value = ""
        self.session = Session(self.source.value, self.mode.value, editor)
        self.run_button.enabled = self.editor_button.enabled = False
        self.session.thread.start()
        try:
            done = False
            while not done:
                chunks = []
                for _ in range(2000):
                    try:
                        kind, value = self.session.events.get_nowait()
                    except queue.Empty:
                        break
                    if kind == "output":
                        chunks.append(value.replace("\x0c", ""))
                    elif kind == "input":
                        chunks.append(value)
                        self.send_button.enabled = True
                    elif kind == "done":
                        done = True
                if chunks:
                    self.output.value = (self.output.value + "".join(chunks))[-100000:]
                await asyncio.sleep(.03)
        finally:
            self.session.cancelled.set()
            self.session = None
            self.send_button.enabled = False
            self.run_button.enabled = self.editor_button.enabled = True

def main():
    return PilotApp("HB PILOT", "com.jamestemple.hbpilot")
