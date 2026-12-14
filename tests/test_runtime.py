import unittest, queue, time
from hbpilot.runtime import Session, MODES

class RuntimeTests(unittest.TestCase):
    def execute(self, source, mode, answers=(), editor=False):
        session=Session(source, mode, editor)
        session.thread.start()
        output=[]; inputs=iter(answers); deadline=time.monotonic()+5
        try:
            while time.monotonic()<deadline:
                kind,value=session.events.get(timeout=1)
                if kind=='output': output.append(value)
                elif kind=='input': session.inputs.put(next(inputs))
                elif kind=='done': break
            else: self.fail('timeout')
        finally:
            session.cancelled.set(); session.thread.join(1)
        result=''.join(output)
        self.assertNotIn('[Error:',result)
        return result
    def test_all_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode): self.assertIn('HELLO',self.execute('T:HELLO\nE:',mode))
    def test_original_editor(self):
        self.assertIn('HELLO 1981',self.execute('',MODES[0],['IT:HELLO 1981','IE:','P'],True))
    def test_original_input(self):
        self.assertIn('THANKS',self.execute('T:NAME?\nA:\nT:THANKS\nE:',MODES[0],['JAMES']))
    def test_v42_bcd(self):
        for mode in MODES[3:5]:
            self.assertIn('CORRECT',self.execute('A:#A\nX:A=\x1bB\nY:T:CORRECT\nE:',mode,['42']))
    def test_modern(self):
        self.assertIn('14',self.execute('C:N=2*(3+4)\nT:${N}\nE:',MODES[5]))
    def test_cancel(self):
        s=Session('A:\nE:',MODES[0]); s.thread.start()
        s.cancelled.set(); s.thread.join(2); self.assertFalse(s.thread.is_alive())
