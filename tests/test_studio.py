import unittest
from hbpilot.runtime import Session, MODES, MultimediaMachine
from hbpilot.studio_tools import LESSONS, spans


class StudioTests(unittest.TestCase):
    def start_debug(self, source):
        s = Session(source, MODES[5], debug=True)
        s.thread.start()
        self.addCleanup(s.thread.join, 2)
        self.addCleanup(s.cancelled.set)
        return s

    def test_step_input_and_continue(self):
        s = self.start_debug("A:NAME\nM:YES\nY:T:Right\nE:")
        self.assertEqual(s.events.get(timeout=2), ("pause", (1, {}, False)))
        s.actions.put("step")
        self.assertEqual(s.events.get(timeout=2)[0], "input")
        s.inputs.put("YES")
        self.assertEqual(s.events.get(timeout=2)[1][1]["NAME"], "YES")
        s.actions.put("step")
        self.assertTrue(s.events.get(timeout=2)[1][2])
        s.actions.put("continue")
        self.assertEqual(s.events.get(timeout=2), ("output", "Right\n"))
        s.thread.join(2)
        self.assertFalse(s.thread.is_alive())

    def test_cancel_pause(self):
        s = self.start_debug("T:Should not execute\nE:")
        self.assertEqual(s.events.get(timeout=2)[0], "pause")
        s.cancelled.set()
        s.thread.join(2)
        self.assertFalse(s.thread.is_alive())
        self.assertIn("Stopped", s.events.get(timeout=2)[1])

    def test_lessons(self):
        for title, _, sample in LESSONS:
            with self.subTest(title=title):
                m = MultimediaMachine(sample, lambda _: None, lambda _: "YES",
                                      lambda *_: None, lambda: (42, 55))
                m.run()
                self.assertTrue(m.done)

    def test_utf16(self):
        tokens = list(spans("T:🌻\n%L:C:X=1\nT:${X}\n; hello"))
        self.assertIn(("label", 5, 3), tokens)
        self.assertEqual([k for k, _, _ in tokens],
                         ["command","label","command","number","command","variable","comment"])
