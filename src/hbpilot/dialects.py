"""Mode-specific guidance; preserved engines remain the execution authority."""
from .runtime import MODES, HISTORIC

RULES = {
    MODES[6]: (MODES[6], "Unofficial HB extension with structured conditions and loops."),
    MODES[0]: (MODES[0], 'Original editor V3.0 and interpreter V4.0. Uppercase ASCII, single-letter historical identifiers and a 1536-byte text area including the end marker. Not all recovered instructions or editor operations are qualified.'),
    MODES[1]: (MODES[1], 'Separate restoration repairs. Uppercase ASCII, single-letter identifiers, two-digit packed decimal, #A numeric output. Matching and conditional repairs are reconstructed; strings and random generation are not fully qualified.'),
    MODES[2]: (MODES[2], 'Reviewed 6502 dialect plus two-digit packed decimal division. Numeric input uses two digits. The quotient is stored in the chosen variable; remainder is at $19. Strings and random generation are not fully qualified.'),
    MODES[3]: (MODES[3], '6502 repair edition. Uppercase ASCII, A-Z identifiers, numeric values modulo 100, two-digit numeric input, strings up to 14 characters, plain answers up to 48 characters. Q:01 through Q:99 returns a value in #Z.'),
    MODES[4]: (MODES[4], 'Independent source interpreter, not a 6502 emulator. Uppercase ASCII commands, single-letter A-Z labels and variables; 1536-byte text buffer including end marker. Numeric values modulo 100. Q:nn returns in #Z. No historical terminal editor.'),
    MODES[5]: (MODES[5], 'Case-insensitive command names and labels, named variables and ${NAME} interpolation, integer expressions, string assignment, graphics and sound. Modern step debugger available.'),
}

def capabilities(mode):
    return mode in HISTORIC, mode in MODES[5:]

def historical_lessons(mode):
    title, rules = RULES[mode]
    lessons = [(title, rules, 'T:HELLO FROM 1981\nE:')]
    if mode in MODES[1:5]:
        lessons.append(('Matching and conditional text', 'Use uppercase ASCII, case-sensitive prefix alternatives and Y:T: or N:T: for conditional text.', 'T:DO YOU LIKE PILOT?\nA:\nM:YES,Y\nY:T:GOOD!\nN:T:TRY AGAIN.\nE:'))
    if mode in MODES[3:5]:
        lessons.append(('V4.2 strings and random numbers', 'A:$A accepts a string, T:$A displays it. Q:99 stores a value from 0 through 98 in #Z.', 'T:WHAT IS YOUR NAME?\nA:$A\nT:HELLO $A\nQ:99\nT:NUMBER #Z\nE:'))
    return lessons
