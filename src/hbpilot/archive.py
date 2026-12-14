"""Offline archive of the surviving handwritten source, not an edited facsimile."""
from pathlib import Path

ROOT = Path(__file__).parent / "resources" / "archive"
ATTRIBUTION = ("FREDDIE PILOT handwritten source listings (1981), James (Freddie) Temple; "
               "photographed in 2026. CC BY 4.0. Images resized and JPEG recompressed for this app. "
               "Originals: github.com/HoneyBadgerUniverseLLC/HB_PILOT/tree/main/freddie/original/photos")

def page_title(number):
    if 1602 <= number <= 1612:
        return f"Editor V3.0 • Page {number-1601:02d} • July 27, 1981"
    if 1613 <= number <= 1630:
        return f"Interpreter V4.0 • Sheet {number-1612:02d} • August 22, 1981"
    raise ValueError("Unknown archive page")

def pages():
    return [(n, page_title(n)) for n in range(1602, 1631)]

def photo(number):
    page_title(number)
    return ROOT / "photos" / f"IMG_{number}.jpeg"

def transcription(number):
    page_title(number)
    rows = [line for line in (ROOT/"pages.txt").read_text().splitlines()
            if line.split() and line.split()[0] == str(number)]
    return "\n".join(rows) or "No transcription for this photograph."
