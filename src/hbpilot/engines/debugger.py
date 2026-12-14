"""GUI-independent debugger with cooperative, nonblocking input."""
from freddie import create_machine
from pilot import PilotError


class NeedInput(Exception):
    pass


class Debugger:
    def __init__(self, source, write, mode='modern', breakpoints=()):
        self.source = source
        self.write = write
        self.breakpoints = set(breakpoints)
        self.pending = None
        self.prompt = ''
        self.state = 'paused'
        self.error = ''
        self.machine = create_machine(source, write, self.read, mode=mode)
        self.skip_pc = None

    @property
    def line(self):
        m = self.machine
        return m.code[m.pc].line if not m.done and m.pc < len(m.code) else None

    def read(self, prompt):
        if self.pending is None:
            self.prompt = prompt
            raise NeedInput
        response, self.pending = self.pending, None
        return response

    def resume(self):
        if self.state == 'paused':
            self.state = 'running'
            self.skip_pc = self.machine.pc

    def pause(self):
        if self.state == 'running':
            self.state = 'paused'

    def submit(self, response):
        if self.state != 'waiting':
            return False
        self.pending = response
        self.state = self.after_input
        self.skip_pc = self.machine.pc
        return True

    def advance(self, single=False):
        if self.state not in ('running','paused'):
            return False
        if not single and self.state != 'running':
            return False
        m = self.machine
        if not single and self.line in self.breakpoints and m.pc != self.skip_pc:
            self.state = 'paused'
            return False
        self.skip_pc = None
        pc, steps = m.pc, m.steps
        try:
            m.step()
        except NeedInput:
            # All supported input instructions read before committing changes.
            m.pc, m.steps = pc, steps
            self.after_input = 'paused' if single else 'running'
            self.state = 'waiting'
            return False
        except (PilotError, RecursionError) as e:
            self.error = str(e)
            self.state = 'error'
            return False
        if m.done:
            self.state = 'finished'
        elif single:
            self.state = 'paused'
        return self.state == 'running'

    def start(self):
        self.state = 'running'
        self.skip_pc = None

    def tick(self, budget=40):
        for _ in range(budget):
            if not self.advance():
                break

    def step(self):
        if self.state == 'paused':
            self.advance(single=True)

    def finish_input_step(self):
        """Execute the pending input after a single-step wait."""
        if self.state == 'paused' and self.pending is not None:
            self.advance(single=True)

    def snapshot(self):
        m = self.machine
        values = {str(k):str(v) for k,v in m.variables.items()}
        values.update({'$'+k:v for k,v in getattr(m,'strings',{}).items()})
        stack = [m.code[pc].line if pc < len(m.code) else 'End' for pc in reversed(m.stack)]
        return values, stack
