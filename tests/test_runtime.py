import unittest, queue, time
from hbpilot.runtime import Session, MODES
from hbpilot.examples import EXAMPLES, ROOT, example_source, example_mode

class RuntimeTests(unittest.TestCase):
    def execute(self, source, mode, answers=(), editor=False):
        session=Session(source, mode, editor)
        taps = iter([(120, 80), (220, 100)])
        session.thread.start()
        output=[]; inputs=iter(answers); deadline=time.monotonic()+5
        try:
            while time.monotonic()<deadline:
                kind,value=session.events.get(timeout=1)
                if kind=='output': output.append(value)
                elif kind=='input': session.inputs.put(next(inputs))
                elif kind=="touch":
                    point = next(taps, None)
                    if point is None:
                        session.cancelled.set()
                    else:
                        session.touches.put(point)
                elif kind=="tone": session.tone_done.set()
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

    def test_bundled_examples(self):
        cases = {
            "pilot_2027": ((), "9 squared is 81"),
            "1981": ((), "FREDDIE PILOT LIVES AGAIN!"),
            "adventure": (("NORTH",), "You discover a cabin."),
            "geography": (("DES MOINES",), "Correct!"),
            "guess": (tuple(str(n) for n in range(1, 11)), "Correct!"),
            "math_quiz": (("-1",), "The answer is"),
            "sound_garden": ((), "Flower planted at 220, 100."),
            "rainbow_chimes": ((), "A (440 Hz)"),
            "star_trails": ((), "Star 2 of 6"),
            "treasure_sonar": ((), "Find the hidden treasure"),
            "subroutines": ((), "Double five is 10."),
            "v42_quiz": (("42",), "CORRECT!"),
            "v42_strings": (("JAMES",), "HELLO JAMES!"),
            "vocabulary": (("HOLA", "GRACIAS"), "Correct!"),
            "welcome": (("JAMES", "YES"), "Welcome back!"),
        }
        self.assertEqual(set(cases), set(EXAMPLES))
        self.assertEqual(set(EXAMPLES), {p.stem for p in ROOT.glob("*.pilot")})
        for name, (answers, expected) in cases.items():
            with self.subTest(example=name):
                self.assertIn(expected, self.execute(
                    example_source(name), example_mode(name), answers))

    def test_historical_input_across_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                self.assertIn("THANKS", self.execute(
                    "T:NAME?\nA:\nT:THANKS\nE:", mode, ["JAMES"]))

    def test_v42_wrong_answer(self):
        for mode in MODES[3:5]:
            with self.subTest(mode=mode):
                self.assertIn("THE ANSWER IS 42", self.execute(
                    example_source("v42_quiz"), mode, ["41"]))
