import unittest
from hbpilot.runtime import MODES, Session
from hbpilot.validation import validate_source

class ValidationTests(unittest.TestCase):
    def test_extended_commands_rejected_by_every_historical_mode(self):
        for mode in range(5):
            for command in ("G:CLEAR", "S:NAME=TEXT", "S:TONE,440,100", "A:TOUCH,X,Y",
                            "Y:G:CLEAR", "N:S:TONE,440,100", "%A:G:CLEAR", "REM:COMMENT",
                            "A:NAME", "T:${NAME}", "C:N=2+3"):
                with self.subTest(mode=mode, command=command):
                    with self.assertRaisesRegex(ValueError, "Line 2"):
                        validate_source("T:HELLO\n"+command+"\nE:", mode)

    def test_preflight_checks_even_unreachable_commands(self):
        for mode in range(6):
            for command in ("W:BAD", "Y:NONSENSE:BAD", "J:Z", "E:BAD"):
                with self.subTest(mode=mode, command=command):
                    with self.assertRaisesRegex(ValueError, "Line 2"):
                        validate_source("E:\n"+command, mode)

    def test_version_specific_features(self):
        for mode in range(5):
            for command, earliest in (("C:A=B/C",2), ("Q:99",3), ("A:$A",3), ("T:$A",3)):
                with self.subTest(mode=mode, command=command):
                    if mode < earliest:
                        with self.assertRaises(ValueError):
                            validate_source(command, mode)
                    else:
                        validate_source(command, mode)

    def test_valid_extended_commands(self):
        validate_source("G:CLEAR\nY:G:LINE,1,2,3,4\nS:TONE,440,100\nA:TOUCH,X,Y\nE:",5)

    def test_session_rejects_before_output_or_input(self):
        for mode in MODES[:5]:
            for editor in (False, True) if mode in MODES[:4] else (False,):
                session=Session("T:DO NOT PRINT\nA:\nG:CLEAR\nE:", mode, editor)
                session.thread.start()
                try:
                    kind, message=session.events.get(timeout=2)
                    self.assertEqual(kind,"output")
                    self.assertIn(mode,message)
                    self.assertIn("Line 3",message)
                    self.assertIn("Unsupported statement",message)
                    self.assertEqual(session.events.get(timeout=2)[0],"done")
                finally:
                    session.cancelled.set()
                    session.thread.join(2)
