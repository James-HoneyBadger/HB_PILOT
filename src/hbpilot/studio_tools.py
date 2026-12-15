"""Modern PILOT lessons and native text styling for Apple editors."""
import re
from .runtime import MODES
from .themes import SYNTAX

LESSONS = [
    ("T, S, E   ·   Text", "S stores text. T prints it, expanding variables. E ends the program.",
     "S:NAME=James\nT:Hello, ${NAME}!\nE:"),
    ("A, M, Y, N   ·   Answers", "A waits for input. M checks prefixes without regard to case. Y and N act on the match.",
     "T:Do you like music?\nA:REPLY\nM:YES,Y\nY:T:Try Rainbow Chimes!\nN:T:Try a quiz.\nE:"),
    ("C, Q, X   ·   Numbers", "Q picks an integer from zero up to the bound, exclusive. C calculates and X compares.",
     "Q:N=6\nC:N=N+1\nT:You rolled ${N}.\nX:N=6\nY:T:Six!\nE:"),
    ("B, Z, J   ·   Loops", "Z sets a variable to zero. B adds one. J jumps to a label beginning with %.",
     "Z:I\n%NEXT:B:I\nT:Count ${I}\nX:I<3\nY:J:NEXT\nE:"),
    ("U, R, REM   ·   Subroutines", "U calls a label and R returns to the next instruction. REM adds a comment.",
     "REM:Call twice\nU:HELLO\nU:HELLO\nE:\n%HELLO:T:Welcome!\nR:"),
    ("G   ·   Drawing", "The 320 by 200 canvas starts at the upper left. RECT takes width and height. CIRCLE takes a radius. Add FILL for solid shapes.",
     "G:CLEAR\nG:COLOR,BLUE\nG:RECT,10,10,300,180\nG:LINE,10,10,310,190\nG:COLOR,ORANGE\nG:FILLCIRCLE,160,100,40\nE:"),
    ("S:TONE   ·   Sound", "Play a frequency in hertz for a duration in milliseconds. Use 40–8000 Hz and 20–2000 ms.",
     "S:TONE,262,200\nS:TONE,330,200\nS:TONE,392,400\nE:"),
    ("A:TOUCH   ·   Click", "Wait for a point on the canvas. X increases to the right and Y increases downward.",
     "T:Click the canvas.\nA:TOUCH,X,Y\nG:COLOR,PURPLE\nG:FILLCIRCLE,X,Y,10\nT:Point ${X}, ${Y}\nE:"),
]

TOKEN = re.compile(r"(?im)^[ \t]*(?P<comment>;[^\n]*|REM:[^\n]*)|(?P<label>%\w+:)|(?P<command>\b(?:REM|[TAMYNJUREBZCXQSG]):)|(?P<variable>\$\{\w+\})|(?P<number>\b\d+\b)")
TOKEN_2027 = re.compile(TOKEN.pattern.replace("REM|", "IF|ELSE|ENDIF|WHILE|ENDWHILE|BREAK|CONTINUE|REM|"))
RGB = dict(base=(25,53,75), command=(0,93,161), variable=(141,44,115),
           number=(151,66,12), label=(91,58,165), comment=(42,112,81))


# Historical highlighting is deliberately conservative, not a parser or a
# claim that every original 6502 command has been qualified.
HISTORICAL_TOKEN = re.compile(r"(?m)^(?P<label>%[A-Z]:)|(?P<command>\b[TAMYNJUREBZCXQ]:)|(?P<variable>[#$][A-Z])|(?P<number>\b[0-9]+\b)")

def spans(text, mode=MODES[5]):
    # NSTextStorage measures offsets in UTF-16 code units.
    pos = units = 0
    token = TOKEN_2027 if mode == MODES[6] else TOKEN if mode == MODES[5] else HISTORICAL_TOKEN
    for match in token.finditer(text):
        start, end = match.span(match.lastgroup)
        units += len(text[pos:start].encode("utf-16-le")) // 2
        size = len(text[start:end].encode("utf-16-le")) // 2
        yield match.lastgroup, units, size
        pos, units = end, units + size


DARK_RGB = dict(base=(227,232,239), command=(137,199,255), variable=(250,169,222),
                number=(255,198,135), label=(205,185,255), comment=(156,215,180))


def highlight(widget, line=None, mode=MODES[5], dark=False, theme=None):
    from rubicon.objc import NSRange, ObjCClass
    impl = widget._impl
    import sys
    ios = sys.platform == "ios"
    view = impl.native if ios else impl.native_text
    color = ObjCClass("UIColor" if ios else "NSColor")
    storage = view.textStorage
    text = widget.value
    length = len(text.encode("utf-16-le")) // 2
    if not length or length > 60000:
        return
    colors = {k: color.colorWithRed(r/255, green=g/255, blue=b/255, alpha=1.0)
              for k, (r,g,b) in SYNTAX.get(theme, DARK_RGB if dark else RGB).items()}
    full = NSRange(0, length)
    active = None
    if line:
        lines = text.splitlines(keepends=True)
        start = len("".join(lines[:line-1]).encode("utf-16-le")) // 2
        active = NSRange(start, len(lines[line-1].encode("utf-16-le")) // 2)
    storage.beginEditing()
    try:
        storage.addAttribute("NSColor", value=colors["base"], range=full)
        storage.removeAttribute("NSBackgroundColor", range=full)
        for key, start, size in spans(text, mode):
            storage.addAttribute("NSColor", value=colors[key], range=NSRange(start, size))
        if active:
            yellow = (color.colorWithRed(.28, green=.36, blue=.46, alpha=1.0) if dark
                      else color.colorWithRed(1.0, green=.92, blue=.62, alpha=1.0))
            storage.addAttribute("NSBackgroundColor", value=yellow, range=active)
    finally:
        storage.endEditing()
    if active:
        view.scrollRangeToVisible(active)
