"""Run preserved engines in an isolated worker with cancellable terminal input."""
import queue
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "engines"))
from freddie import create_machine
from terminal import Terminal
from reviewed_terminal import Terminal as Reviewed
from v41 import Terminal as V41
from v42 import Terminal as V42
from .multimedia import MultimediaMachine
from .pilot2027 import Pilot2027
from .validation import validate_source

MODES = (
    "FREDDIE PILOT (1981 Restoration)",
    "FREDDIE PILOT (1981 Repaired)",
    "FREDDIE PILOT 4.1",
    "FREDDIE PILOT 4.2",
    "FREDDIE PILOT 4.2 (Compatibility)",
    "HB PILOT (Extended)",
    "PILOT-2027 (Unofficial)",
)
HISTORIC = dict(zip(MODES[:4], (Terminal, Reviewed, V41, V42)))

class Cancelled(Exception):
    pass

class Session:
    def __init__(self, source, mode, editor=False, debug=False):
        self.output_size = 0
        self.output_events = 0
        self.debug = debug and mode in MODES[5:]
        self.actions = queue.Queue()
        self.source, self.mode, self.editor = source, mode, editor
        self.events, self.inputs = queue.Queue(), queue.Queue()
        self.touches = queue.Queue()
        self.tone_done = threading.Event()
        self.cancelled = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def emit(self, text):
        if self.cancelled.is_set():
            raise Cancelled()
        self.output_size += len(text)
        self.output_events += 1
        if self.output_size > 1048576 or self.output_events > 100000:
            raise ValueError("Terminal output limit reached")
        self.events.put(("output", text))

    def read(self, prompt="Input: "):
        self.events.put(("input", prompt))
        while not self.cancelled.is_set():
            try:
                answer = self.inputs.get(timeout=.1)
                if len(answer) > 16384:
                    raise ValueError("Terminal input limit reached")
                return answer
            except queue.Empty:
                pass
        raise Cancelled()

    def media(self, kind, value):
        if self.cancelled.is_set():
            raise Cancelled()
        if kind == "tone":
            self.tone_done.clear()
        self.events.put((kind, value))
        if kind == "tone":
            while not self.tone_done.wait(.05):
                if self.cancelled.is_set():
                    raise Cancelled()

    def touch(self):
        self.events.put(("touch", "Click the graphics canvas."))
        while not self.cancelled.is_set():
            try:
                return self.touches.get(timeout=.1)
            except queue.Empty:
                pass
        raise Cancelled()

    def run(self):
        try:
            if self.mode not in MODES:
                raise ValueError("Unknown execution mode")
            if len(self.source) > 262144:
                raise ValueError("Program source limit reached")
            try:
                validate_source(self.source, MODES.index(self.mode))
            except ValueError as exc:
                raise ValueError(f"{self.mode}: {exc}") from exc
            if self.mode in HISTORIC:
                parent = HISTORIC[self.mode]
                owner = self
                class Interactive(parent):
                    def emit(self, text):
                        owner.emit(text)
                    def char(self):
                        while not self.keys:
                            self.keys.extend(owner.read("") + "\r")
                        return ord(self.keys.popleft()) & 127
                machine = Interactive(self.source, 0x200 if self.editor else 0x500)
                original_step = machine.cpu.step
                def cancellable_step():
                    if self.cancelled.is_set():
                        raise Cancelled()
                    # The original editor can change its in-memory program.
                    # Revalidate at the interpreter entry before executing it.
                    if self.editor and machine.cpu.pc == 0x500:
                        end = machine.mem[0xe2] + 256 * machine.mem[0xe3]
                        if not 0xa00 <= end < 0x1000:
                            raise ValueError("Invalid historical text buffer")
                        current = bytes(machine.mem[0xa00:end]).decode("ascii")
                        try:
                            validate_source(current, MODES.index(self.mode))
                        except ValueError as exc:
                            raise ValueError(f"{self.mode}: {exc}") from exc
                    return original_step()
                machine.cpu.step = cancellable_step
                status = machine.run(limit=2_000_000)
                self.emit("\n[" + status + "]\n")
            else:
                if self.mode in MODES[5:]:
                    engine = Pilot2027 if self.mode == MODES[6] else MultimediaMachine
                    machine = engine(self.source, lambda s: self.emit(s+"\n"), self.read, self.media, self.touch)
                else:
                    machine = create_machine(self.source, lambda s: self.emit(s+"\n"), self.read, mode="v42")
                while not machine.done:
                    if self.cancelled.is_set():
                        raise Cancelled()
                    if self.debug and machine.pc < len(machine.code):
                        line = machine.code[machine.pc].line
                        self.events.put(("pause", (line, machine.variables.copy(), machine.matched)))
                        while not self.cancelled.is_set():
                            try:
                                self.debug = self.actions.get(timeout=.05) == "step"
                                break
                            except queue.Empty:
                                pass
                        if self.cancelled.is_set():
                            raise Cancelled()
                    machine.step()
                self.emit("[END]\n")
        except Cancelled:
            self.events.put(("output", "\n[Stopped]\n"))
        except Exception as exc:
            self.events.put(("output", "\n[Error: "+str(exc)+"]\n"))
        finally:
            self.events.put(("done", ""))
