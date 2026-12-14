import io
import unittest
import wave
from hbpilot.runtime import Session, MODES
from hbpilot.media_view import tone_bytes


class MediaTests(unittest.TestCase):
    def run_events(self, source, cancel=False):
        session = Session(source, MODES[5])
        session.thread.start()
        events = []
        try:
            while True:
                kind, value = session.events.get(timeout=2)
                events.append((kind, value))
                if kind == "done":
                    return events
                if kind in ("tone", "touch") and cancel:
                    session.cancelled.set()
                elif kind == "tone":
                    session.tone_done.set()
                elif kind == "touch":
                    session.touches.put((30, 50))
        finally:
            session.cancelled.set()
            session.thread.join(1)
            self.assertFalse(session.thread.is_alive())

    def test_coordinates_and_tone(self):
        events = self.run_events("A:TOUCH,X,Y\nG:LINE,X,Y,X+1,Y+1\nS:TONE,400+X,80\nE:")
        self.assertIn(("graphics", ("LINE", 30, 50, 31, 51)), events)
        self.assertIn(("tone", (430, 80)), events)

    def test_stop_while_waiting(self):
        for command in ("A:TOUCH,X,Y", "S:TONE,440,2000"):
            with self.subTest(command=command):
                self.assertIn("[Stopped]", str(self.run_events(command, True)))

    def test_invalid_commands(self):
        for command in ("G:CIRCLE,1,1,-1", "G:COLOR,BOGUS", "A:TOUCH,X,X",
                        "S:TONE,9000,50", "S:TONE,440,3000"):
            with self.subTest(command=command):
                self.assertIn("[Error:", str(self.run_events(command)))

    def test_wave_duration(self):
        with wave.open(io.BytesIO(tone_bytes(440, 250))) as sound:
            self.assertEqual(sound.getnframes(), sound.getframerate() // 4)
            self.assertEqual(sound.getnchannels(), 1)
