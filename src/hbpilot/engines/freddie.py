"""Independent, intentionally bounded FREDDIE V4.2 source compatibility."""
import re
from pilot import Machine, PilotError, Instruction


class FreddieMachine(Machine):
    """Logical output (not KIM screen-control bytes); no emulator dependency."""
    def __init__(self, source, write=print, read=input, *, seed=165, max_steps=100000):
        if not 1 <= seed <= 255:
            raise PilotError('Seed must be 1..255')
        if not source.isascii():
            raise PilotError('V4.2 source must be ASCII')
        normalized = source.replace('\r\n','\n').replace('\r','\n')
        if len(normalized) + bool(normalized and not normalized.endswith('\n')) >= 1536:
            raise PilotError('V4.2 program exceeds text buffer')
        super().__init__('', write, read, max_steps=max_steps)
        self.seed = seed
        self.strings = {}
        self.remainder = 0
        # Split CR/LF only, so other raw BCD control bytes survive.
        for n, line in enumerate(normalized.split('\n'), 1):
            if not line:
                continue
            if line.startswith('%'):
                label, sep, rest = line[1:].partition(':')
                if not re.fullmatch('[A-Z]', label) or label in self.labels:
                    raise PilotError(f'Line {n}: invalid or duplicate V4.2 label')
                self.labels[label] = len(self.code)
                if not sep or not rest:
                    continue
                line = rest
            op, sep, arg = line.partition(':')
            if not sep or op not in 'T A M Y N J U R E B Z C X Q'.split():
                raise PilotError(f'Line {n}: unsupported V4.2 statement')
            self.code.append(Instruction(n, op, arg))

    @staticmethod
    def variable(name):
        if not re.fullmatch('[A-Z]', name):
            raise PilotError('V4.2 variable must be A-Z')
        return name

    def operand(self, value):
        if len(value) == 2 and value[0] == '\x1b':
            raw = ord(value[1])
            if raw >> 4 > 9 or raw & 15 > 9:
                raise PilotError('Invalid packed BCD literal')
            return (raw >> 4)*10+(raw & 15)
        return self.variables.get(self.variable(value), 0)

    def input_text(self, limit):
        try:
            value = self.read('Input: ')
        except EOFError as e:
            raise PilotError('End of input') from e
        if value is None:
            raise PilotError('Input cancelled')
        if not value.isascii():
            raise PilotError('V4.2 input must be ASCII')
        result = []
        for ch in value:
            if ch == '\r':
                break
            if ch == '\x08':
                if result:
                    result.pop()
            elif len(result) < limit:
                result.append(ch)
        return ''.join(result)

    def execute(self, op, arg):
        if op in ('Y','N'):
            inner, sep, rest = arg.partition(':')
            if not sep or inner not in ('T','J','B','U'):
                raise PilotError('V4.2 conditional supports T/J/B/U')
            if self.matched == (op == 'Y'):
                self.execute(inner, rest)
        elif op == 'T':
            out = []
            i = 0
            while i < len(arg):
                ch = arg[i]
                if ch in '#$':
                    name = self.variable(arg[i+1:i+2])
                    out.append(f'{self.variables.get(name,0):02}' if ch == '#' else self.strings.get(name,''))
                    i += 2
                else:
                    out.append(ch)
                    i += 1
            self.write(''.join(out))
        elif op == 'A':
            if not arg:
                self.answer = self.input_text(48)
            elif len(arg) == 2 and arg[0] == '$':
                name = self.variable(arg[1:])
                self.strings[name] = self.input_text(14)
            elif len(arg) == 2 and arg[0] == '#':
                name = self.variable(arg[1:])
                value = self.input_text(2)
                if not re.fullmatch('[0-9]{2}',value):
                    raise PilotError('Enter two decimal digits')
                self.variables[name] = int(value)
            else:
                raise PilotError('Use A:, A:#A or A:$A')
        elif op == 'M':
            # Nonempty comma-separated case-sensitive prefixes only.
            choices = arg.removesuffix(',').split(',')
            if not all(choices):
                raise PilotError('Empty match alternative is unqualified')
            self.matched = any(self.answer.startswith(c) for c in choices)
        elif op in ('B','Z'):
            name = self.variable(arg)
            self.variables[name] = 0 if op == 'Z' else (self.variables.get(name,0)+1)%100
        elif op == 'C':
            name, sep, expr = arg.partition('=')
            name = self.variable(name)
            if not sep:
                raise PilotError('Use C:A=B or C:A=B+C')
            m = re.fullmatch(r'([A-Z]|\x1b.)(?:([+\-*/])([A-Z]|\x1b.))?',expr,re.DOTALL)
            if not m:
                raise PilotError('Invalid V4.2 arithmetic')
            a = self.operand(m[1])
            if m[2]:
                b = self.operand(m[3])
                if m[2] == '/':
                    if b == 0:
                        raise PilotError('DIVISION BY ZERO')
                    a,self.remainder = divmod(a,b)
                elif m[2] == '+':
                    a += b
                elif m[2] == '-':
                    a -= b
                else:
                    a *= b
            self.variables[name] = a%100
        elif op == 'X':
            m = re.fullmatch(r'([A-Z])([=<>])([A-Z]|\x1b.)',arg,re.DOTALL)
            if not m:
                raise PilotError('Invalid V4.2 comparison')
            a,b = self.operand(m[1]),self.operand(m[3])
            self.matched = {'=':a==b,'<':a<b,'>':a>b}[m[2]]
        elif op == 'Q':
            if not re.fullmatch('[0-9]{2}',arg) or not 1<=int(arg)<=99:
                raise PilotError('INVALID Q BOUND')
            bound = int(arg)
            while True:
                self.seed = (self.seed >> 1) ^ (0xb8 if self.seed & 1 else 0)
                if self.seed <= bound:
                    self.variables['Z'] = self.seed-1
                    break
        elif op in ('J','U'):
            label = self.variable(arg)
            if op == 'U':
                if len(self.stack) >= 23:
                    raise PilotError('PILOT return stack overflow')
                self.stack.append(self.pc)
            self.jump(label)
        elif op == 'R':
            if not self.stack:
                raise PilotError('PILOT return without USE')
            self.pc = self.stack.pop()
        elif op == 'E':
            self.done = True
        else:
            raise PilotError(f'Unsupported V4.2 statement {op}')


def create_machine(source, write=print, read=input, *, mode='modern', seed=165, max_steps=100000):
    if mode == 'v42':
        return FreddieMachine(source, write, read, seed=seed, max_steps=max_steps)
    if mode not in ('modern','1981'):
        raise PilotError('Unknown language mode')
    return Machine(source, write, read, legacy=mode=='1981', max_steps=max_steps)
