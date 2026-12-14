"""Small, optional Apple-edition extensions to modern HB PILOT only."""
import re
from pilot import Machine, Instruction, PilotError

COLORS = {"BLACK", "WHITE", "RED", "GREEN", "BLUE", "YELLOW", "ORANGE", "PURPLE", "GRAY"}
SHAPES = {"LINE": 4, "RECT": 4, "FILLRECT": 4, "CIRCLE": 3, "FILLCIRCLE": 3}

class MultimediaMachine(Machine):
    def __init__(self, source, write, read, event, touch):
        # Preserve original parser, labels and line numbers. Only G is new.
        originals = {}
        lines = source.splitlines()
        for i, line in enumerate(lines, 1):
            m = re.fullmatch(r"(\s*(?:%[A-Za-z0-9_]+:\s*)?)[Gg]\s*:(.*)", line)
            if m:
                originals[i] = m[2].strip()
                lines[i-1] = m[1] + "REM:"
        super().__init__("\n".join(lines), write, read)
        self.code = [Instruction(ins.line, "G", originals[ins.line])
                     if ins.line in originals else ins for ins in self.code]
        self.event, self.touch = event, touch
        self.media_count = 0

    def expand(self, text):
        # Bound interpolation before allocating the joined result.
        parts = []
        size = 0
        pos = 0
        for match in re.finditer(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", text):
            literal = text[pos:match.start()]
            value = str(self.variables.get(match[1].upper(), ""))
            size += len(literal) + len(value)
            if size > 65536:
                raise PilotError("Expanded text limit reached")
            parts.extend((literal, value))
            pos = match.end()
        tail = text[pos:]
        if size + len(tail) > 65536:
            raise PilotError("Expanded text limit reached")
        parts.append(tail)
        return "".join(parts)

    def step(self):
        super().step()
        if len(self.variables) > 256:
            raise PilotError("Variable count limit reached")
        if sum(len(v) for v in self.variables.values() if isinstance(v, str)) > 1048576:
            raise PilotError("Stored text limit reached")

    def send_media(self, kind, value):
        self.media_count += 1
        if self.media_count > 2000:
            raise PilotError("Multimedia operation limit reached")
        self.event(kind, value)

    def execute(self, op, arg):
        # Preserve normal conditionals, including conditional multimedia.
        while op in ("Y", "N"):
            if self.matched != (op == "Y"):
                return
            op, sep, arg = arg.partition(":")
            if not sep:
                raise PilotError("Conditional requires a statement")
            op = op.strip().upper()
        parts = [x.strip() for x in arg.split(",")]
        command = parts[0].upper()
        if op == "G":
            if command == "CLEAR" and len(parts) == 1:
                self.send_media("graphics", ("CLEAR",))
            elif command == "COLOR" and len(parts) == 2 and parts[1].upper() in COLORS:
                self.send_media("graphics", ("COLOR", parts[1].upper()))
            elif command in SHAPES and len(parts) == SHAPES[command] + 1:
                args = tuple(self.expression(x) for x in parts[1:])
                if any(abs(x) > 4096 for x in args):
                    raise PilotError("Graphics coordinates must be within +/-4096")
                if command != "LINE" and any(x <= 0 for x in args[2:]):
                    raise PilotError("Shape dimensions must be positive")
                self.send_media("graphics", (command, *args))
            else:
                raise PilotError("Invalid G: graphics command")
        elif op == "S" and command == "TONE" and "=" not in arg:
            if len(parts) != 3:
                raise PilotError("Use S:TONE,frequency,milliseconds")
            hz, ms = (self.expression(x) for x in parts[1:])
            if not 40 <= hz <= 8000 or not 20 <= ms <= 2000:
                raise PilotError("Tone requires 40–8000 Hz and 20–2000 ms")
            self.send_media("tone", (hz, ms))
        elif op == "A" and command == "TOUCH" and len(parts) == 3:
            xname, yname = map(self.name, parts[1:])
            if xname == yname:
                raise PilotError("Touch needs two distinct variables")
            x, y = self.touch()
            self.variables[xname], self.variables[yname] = x, y
        else:
            super().execute(op, arg)
