import unittest
from hbpilot.themes import THEMES, SYNTAX
from hbpilot.studio_tools import RGB


def luminance(rgb):
    def linear(n):
        n /= 255
        return n / 12.92 if n <= .04045 else ((n + .055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((.2126, .7152, .0722), rgb))


def rgb(value):
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


class ThemeTests(unittest.TestCase):
    def test_readable_palettes(self):
        for name, (workspace, bar, divider, editor, terminal, ink, terminal_ink, accent) in THEMES.items():
            with self.subTest(theme=name):
                self.assertGreaterEqual(contrast(rgb(workspace), rgb(ink)), 4.5)
                self.assertGreaterEqual(contrast(rgb(terminal), rgb(terminal_ink)), 4.5)
                for role, color in SYNTAX.get(name, RGB).items():
                    self.assertGreaterEqual(contrast(rgb(editor), color), 4.5, role)
