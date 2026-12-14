# HB PILOT — Apple Edition

A personal project by James Temple, continuing his 1981 FREDDIE PILOT editor and interpreter on iPad and Mac.

This repository is dedicated to the Apple applications. The cross-platform and embedded implementations remain at [HB PILOT upstream](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT). The preserved engines are pinned in `UPSTREAM_REVISION`.

## Development preview

Six execution modes: restored 1981, reviewed 1981, V4.1, V4.2, V4.2 source compatibility, and modern HB PILOT. Includes the historical 6502 editor, source editor, interactive terminal, examples that automatically select their intended execution mode, cancellation and The 1981 Archive: 29 historical source photographs with matching original transcriptions, navigation and zoom. Original transcription gaps remain documented upstream; this is not a claim of perfect original hardware emulation.

## Launch on Mac

From the repository root, after building, use Finder or run

```sh
open "build/hbpilot/macos/app/HB PILOT.app"
```

This brings an existing instance forward. Quit older copies after saving any edits to see the latest build. Use Briefcase run for development logging.

## Build and test

Start in the repository root containing pyproject.toml. For an existing environment and project, rebuild with `.venv/bin/briefcase build macOS -u -r` to refresh code and dependencies.

```sh
python3 -m venv .venv
.venv/bin/pip install briefcase==0.4.8 toga-cocoa==0.5.7 py65==1.2.0
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
.venv/bin/briefcase create macOS
.venv/bin/briefcase build macOS
.venv/bin/briefcase create iOS
.venv/bin/briefcase build iOS
```

Version 0.1.0 is a development preview. App Store distribution, physical iPad testing, debugger, graphics, archive visual qualification and full compatibility qualification are outstanding. The personal Apple edition is MIT-licensed, except photographs of original handwritten source listings (CC BY 4.0). Third-party dependencies retain their own licenses. See [NOTICE.md](NOTICE.md). A bundled dependency notice audit remains required before App Store distribution.

## Graphics, taps and tones

Select **sound_garden**, press **Run**, then tap or click the scene. Each tap adds a flower and plays two notes based on its horizontal position. Wait for the notes to finish before tapping again. Press Stop to finish or plant up to 140 flowers per run. These commands are available in **HB PILOT modern** only.

The canvas is 320 by 200 points with (0, 0) at the top left. Coordinates increase rightward and downward. Numeric arguments accept expressions.

- `G:CLEAR` clears the drawing and resets the pen to black.
- `G:COLOR,BLUE` selects black, white, red, green, blue, yellow, orange, purple or gray.
- `G:LINE,x1,y1,x2,y2` draws between two points.
- `G:RECT,x,y,width,height` and `G:FILLRECT,x,y,width,height` use the top left corner.
- `G:CIRCLE,x,y,radius` and `G:FILLCIRCLE,x,y,radius` use the center.
- `A:TOUCH,X,Y` waits for one tap or click and stores its coordinates.
- `S:TONE,440,250` plays a quarter-second tone. Use 40–8000 Hz and 20–2000 milliseconds.

Stop interrupts a pending tap or tone. A run accepts up to 2,000 graphics and sound commands.
