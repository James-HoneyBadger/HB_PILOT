import unittest

from hbpilot.runtime import Session, MODES


class ExecutionBoundaryTests(unittest.TestCase):
    def run_source(self, source, mode=MODES[-1], answer=None):
        session = Session(source, mode)
        session.thread.start()
        output = []
        try:
            while True:
                kind, value = session.events.get(timeout=3)
                if kind == "output":
                    output.append(value)
                elif kind == "input" and answer is not None:
                    session.inputs.put(answer)
                elif kind == "done":
                    return "".join(output)
        finally:
            session.cancelled.set()
            session.thread.join(2)

    def test_no_python_expression_execution(self):
        result = self.run_source("C:N=__import__('os')")
        self.assertIn("[Error:", result)

    def test_no_shell_statement(self):
        self.assertIn("[Error:", self.run_source("SHELL:echo test"))

    def test_text_expansion_limit(self):
        source = "S:A=X\n" + "S:A=${A}${A}\n" * 17 + "E:"
        self.assertIn("Expanded text limit reached", self.run_source(source))

    def test_input_limit(self):
        self.assertIn("Terminal input limit reached", self.run_source("A:\nE:", answer="x" * 16385))

    def test_source_limit(self):
        self.assertIn("Program source limit reached", self.run_source("x" * 262145))

    def test_execution_limit(self):
        self.assertIn("Execution limit reached", self.run_source("%LOOP:J:LOOP"))

    def test_output_limit(self):
        self.assertIn("Terminal output limit reached", self.run_source("%LOOP:T:" + "x" * 8192 + "\nJ:LOOP"))
