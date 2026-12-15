import unittest
from hbpilot.runtime import Session, MODES
from hbpilot.validation import validate_source
from hbpilot.studio_tools import spans


class Pilot2027Tests(unittest.TestCase):
    def execute(self, source, debug=False):
        session = Session(source, MODES[6], debug=debug)
        result, lines = [], []
        session.thread.start()
        try:
            while True:
                kind, value = session.events.get(timeout=3)
                if kind == "pause":
                    lines.append(value[0])
                    session.actions.put("step")
                elif kind == "output":
                    result.append(value)
                elif kind == "done":
                    return "".join(result), lines
        finally:
            session.cancelled.set()
            session.thread.join(1)

    def test_nested_loops_and_branches(self):
        text, _ = self.execute("""Z:I
WHILE:I<3
B:I
Z:J
WHILE:J<4
B:J
IF:J=1
CONTINUE:
ELSE:
IF:J>2
BREAK:
ENDIF:
ENDIF:
T:${I},${J}
ENDWHILE:
ENDWHILE:
E:""")
        self.assertEqual(text, "1,2\n2,2\n3,2\n[END]\n")

    def test_debugger_lines_and_label(self):
        text, lines = self.execute("; ignored\n%START:if:1=2\nT:bad\nelse:\nT:yes\nendif:\nE:", True)
        self.assertEqual(lines, [2, 5, 6, 7])
        self.assertEqual(text, "yes\n[END]\n")

    def test_malformed_blocks_fail_before_output(self):
        for invalid in ("BREAK:", "CONTINUE:", "ENDIF:", "ELSE:", "WHILE:1=1",
                        "IF:2\nENDIF:", "IF:1=2\nELSE:\nELSE:\nENDIF:",
                        "WHILE:1=2\nENDIF:", "IF:1=2\nENDIF:no", "IF:1=2\n"*65):
            with self.subTest(invalid=invalid):
                text, _ = self.execute("T:unreachable\n" + invalid)
                self.assertNotIn("unreachable", text)
                self.assertIn("Line ", text)

    def test_old_dialects_stay_separate(self):
        for index in range(6):
            with self.assertRaises(ValueError):
                validate_source("IF:1=1\nENDIF:", index)
        self.assertIn(("command", 0, 6), list(spans("WHILE:1=1", MODES[6])))

    def test_limit(self):
        text, _ = self.execute("WHILE:1=1\nENDWHILE:")
        self.assertIn("Execution limit reached", text)
