"""Preflight validation for the execution dialects; never executes user code."""
import re

HISTORICAL = set("TAMYNJUREBZCXQ")
EXTENDED = HISTORICAL | {"G", "S", "REM"}
VAR = r"[A-Z_][A-Z0-9_]*"
OPERAND = r"(?:[A-Z]|\x1b[\x00-\x7f])"


def validate_source(source, mode_index):
    if mode_index == 6:
        from .pilot2027 import prepare
        source, _, _ = prepare(source)
    modern = mode_index in (5, 6)
    if not modern:
        if not source.isascii():
            raise ValueError("Historical source must be ASCII")
        normalized = source.replace("\r\n", "\n").replace("\r", "\n")
        if len(normalized) + bool(normalized and not normalized.endswith("\n")) >= 1536:
            raise ValueError("Historical program exceeds 1536-byte text buffer")
    else:
        normalized = source
    labels, targets = set(), []
    def fail(n, msg):
        raise ValueError(f"Line {n}: {msg}")
    def variable(n, arg):
        pattern = r"[#$]?" + VAR if modern else "[A-Z]"
        if not re.fullmatch(pattern, arg.strip().upper() if modern else arg):
            fail(n, "Invalid variable name for this dialect")
    def expression(n, arg):
        # Syntax-only check: runtime still evaluates values and bounds.
        tokens = re.findall(r"[0-9]+|[A-Za-z_][A-Za-z0-9_]*|[^\s]", arg)
        expecting = True
        depth = 0
        if not tokens or len(tokens) > 256:
            fail(n, "Invalid arithmetic expression")
        for token in tokens:
            if expecting:
                if token in ("+", "-"):
                    continue
                if token == "(":
                    depth += 1
                elif re.fullmatch(r"[0-9]+|[A-Za-z_][A-Za-z0-9_]*", token):
                    expecting = False
                else:
                    fail(n, "Invalid arithmetic expression")
            elif token in ("+", "-", "*", "/"):
                expecting = True
            elif token == ")" and depth:
                depth -= 1
            else:
                fail(n, "Invalid arithmetic expression")
        if expecting or depth:
            fail(n, "Invalid arithmetic expression")
    def statement(n, text, conditional=False):
        op, sep, arg = text.partition(":")
        if modern:
            op = op.strip().upper()
        if not sep or op not in (EXTENDED if modern else HISTORICAL):
            fail(n, f"Unsupported statement {op!r} in selected dialect")
        if op in ("Y", "N"):
            inner = arg.partition(":")[0]
            if not modern and inner not in ("T", "J", "B", "U"):
                fail(n, "Historical conditional supports T:, J:, B: or U:")
            statement(n, arg, True)
        elif op in ("J", "U"):
            target = arg.strip().upper().lstrip("%") if modern else arg
            if not re.fullmatch(r"[A-Z0-9_]+" if modern else "[A-Z]", target):
                fail(n, "Invalid label reference")
            targets.append((n, target))
        elif op in ("E", "R"):
            if arg.strip():
                fail(n, f"{op}: does not accept an operand")
        elif op in ("B", "Z"):
            variable(n, arg)
        elif op == "A":
            if modern:
                parts = [x.strip() for x in arg.split(",")]
                if parts[0].upper() == "TOUCH" and len(parts) > 1:
                    if len(parts) != 3 or parts[1].upper() == parts[2].upper():
                        fail(n, "Use A:TOUCH,X,Y with distinct variables")
                    for part in parts[1:]:
                        variable(n, part)
                elif arg.strip():
                    variable(n, arg)
            elif arg and not re.fullmatch(r"#[A-Z]" if mode_index < 3 else r"[#$][A-Z]", arg):
                fail(n, "Invalid historical input operand")
        elif op == "T" and not modern:
            for marker in re.finditer(r"[#$]", arg):
                if not re.match("[A-Z]", arg[marker.end():]) or (marker[0] == "$" and mode_index < 3):
                    fail(n, "Unsupported historical text substitution")
        elif op == "M" and not modern:
            if not all(arg.removesuffix(",").split(",")):
                fail(n, "Empty historical match alternative")
        elif op in ("C", "Q", "S"):
            if not modern:
                if op == "Q":
                    if mode_index < 3:
                        fail(n, "Random generation is not qualified before V4.2")
                    if not re.fullmatch("[0-9]{2}", arg) or not 1 <= int(arg) <= 99:
                        fail(n, "Use Q:01 through Q:99")
                else:
                    operators = r"[+\-*/]" if mode_index >= 2 else r"[+\-*]"
                    if not re.fullmatch(r"[A-Z]=" + OPERAND + r"(?:" + operators + OPERAND + r")?", arg):
                        fail(n, "Invalid historical arithmetic for this version")
            else:
                parts = [x.strip() for x in arg.split(",")]
                if op == "S" and parts[0].upper() == "TONE" and "=" not in arg:
                    if len(parts) != 3:
                        fail(n, "Use S:TONE,frequency,milliseconds")
                    for part in parts[1:]:
                        expression(n, part)
                else:
                    name, sep, value = arg.partition("=")
                    if not sep:
                        fail(n, f"Use {op}:NAME=VALUE")
                    variable(n, name)
                    if op != "S":
                        expression(n, value)
        elif op == "X":
            if modern:
                match = re.fullmatch(r"\s*([^<>=!]+?)\s*(<=|>=|!=|=|<|>)\s*([^<>=!]+)\s*", arg)
                if not match:
                    fail(n, "Invalid comparison")
                expression(n, match[1]); expression(n, match[3])
            elif not re.fullmatch(r"[A-Z][=<>]" + OPERAND, arg):
                fail(n, "Invalid historical comparison")
        elif op == "G":
            parts = [x.strip() for x in arg.split(",")]
            command = parts[0].upper()
            sizes = {"LINE":4,"RECT":4,"FILLRECT":4,"CIRCLE":3,"FILLCIRCLE":3}
            if command == "CLEAR" and len(parts) == 1:
                return
            if command == "COLOR" and len(parts) == 2 and parts[1].upper() in {"BLACK","WHITE","RED","GREEN","BLUE","YELLOW","ORANGE","PURPLE","GRAY"}:
                return
            if command not in sizes or len(parts) != sizes[command]+1:
                fail(n, "Invalid G: graphics command")
            for part in parts[1:]:
                expression(n, part)
        if not modern and op in ("C", "X"):
            for literal in re.finditer(r"\x1b(.)", arg, re.DOTALL):
                raw = ord(literal[1])
                if raw >> 4 > 9 or raw & 15 > 9:
                    fail(n, "Invalid packed decimal literal")
    for n, raw in enumerate(normalized.splitlines() if modern else normalized.split("\n"), 1):
        text = raw.strip() if modern else raw
        if not text or (modern and text.startswith(";")):
            continue
        if text.startswith("%"):
            name, sep, text = text[1:].partition(":")
            if modern:
                name, text = name.strip().upper(), text.strip()
            if not re.fullmatch(r"[A-Z0-9_]+" if modern else "[A-Z]", name) or name in labels:
                fail(n, "Invalid or duplicate label")
            labels.add(name)
            if not text:
                continue
        statement(n, text)
    for n, target in targets:
        if target not in labels:
            fail(n, f"Unknown label {target}")
