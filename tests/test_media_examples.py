import unittest
from hbpilot.runtime import MultimediaMachine
from hbpilot.examples import example_source


class MediaExamples(unittest.TestCase):
    def demo(self, name, taps):
        points = iter(taps)
        output, events = [], []
        machine = MultimediaMachine(example_source(name), output.append, input,
                                    lambda k, v: events.append((k, v)), lambda: next(points))
        machine.rng.seed(42)
        machine.run()
        self.assertLess(machine.media_count, 2000)
        return output, [v[0] for k,v in events if k == "tone"], [v for k,v in events if k == "graphics"]

    def test_keyboard(self):
        output, tones, _ = self.demo("rainbow_chimes", [(x,100) for x in (0,40,80,120,160,200,240,319)]*25)
        self.assertEqual(tones, [262,294,330,349,392,440,494,523]*25)
        self.assertIn("Concert complete!", output)

    def test_constellation(self):
        output, tones, shapes = self.demo("star_trails", [(40,90),(85,36),(140,78),(205,42),(275,123),(158,156)])
        self.assertIn(("LINE",275,123,158,156),shapes)
        self.assertIn(("LINE",158,156,40,90),shapes)
        self.assertIn("Constellation complete!", output)
        self.assertEqual(tones[:2],[630,792])

    def test_sonar(self):
        output, _, shapes = self.demo("treasure_sonar", [(0,0)]*12)
        self.assertIn("Out of clicks. Here it was!", output)
        _, left, top, _, _ = shapes[-4]
        x, y = left+12, top+8
        direction = 1 if x < 160 else -1
        output, tones, _ = self.demo("treasure_sonar", [(x+direction*d,y) for d in (130,70,30,0)])
        self.assertEqual(output[-4:], ["Cold.", "Warm.", "Hot!", "Treasure found in 4 clicks!"])
        self.assertLess(tones[0], tones[1])
        self.assertLess(tones[1], tones[2])
