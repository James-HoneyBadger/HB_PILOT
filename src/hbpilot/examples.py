"""Bundled programs and their intended execution modes."""
from pathlib import Path
from .runtime import MODES

ROOT = Path(__file__).parent / "resources" / "examples"
EXAMPLES = {
    "pilot_2027": 6,
    "1981": 0,
    "adventure": 5,
    "geography": 5,
    "guess": 5,
    "math_quiz": 5,
    "rainbow_chimes": 5,
    "sound_garden": 5,
    "star_trails": 5,
    "subroutines": 5,
    "treasure_sonar": 5,
    "v42_quiz": 3,
    "v42_strings": 3,
    "vocabulary": 5,
    "welcome": 5,
}

def example_source(name):
    if name not in EXAMPLES:
        raise ValueError("Unknown bundled example")
    return (ROOT / (name + ".pilot")).read_bytes().decode("ascii")

def example_mode(name):
    return MODES[EXAMPLES[name]]
