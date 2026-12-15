import unittest
from hbpilot.dialects import RULES, capabilities, historical_lessons
from hbpilot.runtime import MODES, Session
from hbpilot.studio_tools import spans

class DialectTests(unittest.TestCase):
    def test_capabilities(self):
        self.assertEqual(set(RULES), set(MODES))
        for i, mode in enumerate(MODES):
            self.assertEqual(capabilities(mode), (i < 4, i >= 5))

    def test_historical_syntax_highlighting(self):
        source = 'G:CLEAR\nS:NAME=FREDDIE\nT:#A $B ${NAME}\n%L:E:'
        modern = list(spans(source, MODES[5]))
        old = list(spans(source, MODES[4]))
        self.assertIn(('command', 0, 2), modern)
        self.assertNotIn(('command', 0, 2), old)
        self.assertIn(('variable', source.index('#A'), 2), old)
        self.assertNotIn(('variable', source.index('${NAME}'), 7), old)

    def test_historical_reference_samples(self):
        for mode in MODES[:5]:
            for title, _, source in historical_lessons(mode):
                with self.subTest(mode=mode, title=title):
                    session = Session(source, mode)
                    session.inputs.put('YES')
                    session.thread.start()
                    try:
                        while True:
                            kind, value = session.events.get(timeout=4)
                            if kind == 'done':
                                break
                            if kind == 'output':
                                self.assertNotIn('[Error:', value)
                    finally:
                        session.cancelled.set()
                        session.thread.join(2)
