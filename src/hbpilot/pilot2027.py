"""Unofficial HB PILOT extensions. One instruction per original statement."""
from .multimedia import MultimediaMachine

BLOCKS = {"IF", "ELSE", "ENDIF", "WHILE", "ENDWHILE", "BREAK", "CONTINUE"}


def prepare(source):
    """Reuse existing comparison validation and preserve labels and line numbers."""
    lines = source.splitlines()
    commands, jumps, stack = {}, {}, []
    pc = -1
    for number, raw in enumerate(lines, 1):
        text = raw.strip()
        if not text or text.startswith(";"):
            continue
        prefix = ""
        if text.startswith("%"):
            label, sep, text = text.partition(":")
            prefix = label + sep
            text = text.strip()
            if not text:
                continue
        pc += 1
        op, sep, arg = text.partition(":")
        op = op.strip().upper()
        if op not in BLOCKS:
            continue

        def fail(message):
            raise ValueError(f"Line {number}: {message}")

        test = op in ("IF", "WHILE")
        if not sep or (not test and arg.strip()):
            fail(f"Use {op}:" + ("A<10" if test else ""))
        lines[number-1] = prefix + ("X:" + arg if test else "REM:")
        commands[pc] = op
        if test:
            if len(stack) >= 64:
                fail("Block nesting exceeds 64 levels")
            stack.append((op, pc, number, []))
        elif op == "ELSE":
            if not stack or stack[-1][0] != "IF":
                fail("ELSE requires an open IF")
            jumps[stack.pop()[1]] = pc + 1
            stack.append((op, pc, number, []))
        elif op == "ENDIF":
            if not stack or stack[-1][0] not in ("IF", "ELSE"):
                fail("ENDIF requires an open IF")
            jumps[stack.pop()[1]] = pc + 1
        elif op == "ENDWHILE":
            if not stack or stack[-1][0] != "WHILE":
                fail("ENDWHILE requires an open WHILE")
            _, start, _, exits = stack.pop()
            jumps[pc] = start
            jumps[start] = pc + 1
            for index in exits:
                jumps[index] = pc + 1
        else:
            loop = next((frame for frame in reversed(stack) if frame[0] == "WHILE"), None)
            if loop is None:
                fail(f"{op} requires an enclosing WHILE")
            if op == "BREAK":
                loop[3].append(pc)
            else:
                jumps[pc] = loop[1]
    if stack:
        op, _, line, _ = stack[-1]
        raise ValueError(f"Line {line}: unclosed {op} block")
    return "\n".join(lines), commands, jumps


class Pilot2027(MultimediaMachine):
    def __init__(self, source, *args):
        normalized, self.blocks, self.jumps = prepare(source)
        super().__init__(normalized, *args)

    def execute(self, op, arg):
        # The base machine advances the instruction pointer before dispatch.
        index = self.pc - 1
        block = self.blocks.get(index)
        if not block:
            return super().execute(op, arg)
        if block in ("IF", "WHILE"):
            super().execute("X", arg)
            if self.matched:
                return
        if index in self.jumps:
            self.pc = self.jumps[index]
