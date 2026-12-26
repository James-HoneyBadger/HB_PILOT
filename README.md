# HB PILOT for macOS

<!-- hbu-portfolio-badges -->
[![Apple build](https://github.com/James-HoneyBadger/HB_PILOT/actions/workflows/apple-build.yml/badge.svg?branch=main)](https://github.com/James-HoneyBadger/HB_PILOT/actions/workflows/apple-build.yml) [![License](https://img.shields.io/github/license/James-HoneyBadger/HB_PILOT)](https://github.com/James-HoneyBadger/HB_PILOT/blob/main/LICENSE)
<!-- /hbu-portfolio-badges -->

[Project Wiki](https://github.com/James-HoneyBadger/HB_PILOT/wiki)

A personal project by James Temple, continuing his 1981 FREDDIE PILOT editor and interpreter exclusively on macOS.

This repository is dedicated to the macOS app. The cross-platform and embedded implementations remain at [HB PILOT upstream](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT). The preserved engines are pinned in `UPSTREAM_REVISION`.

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
```

Version 1.0.0 is in preparation for App Store review. Mac App Store distribution, archive visual qualification and full compatibility qualification are outstanding. The personal Apple edition is MIT-licensed, except photographs of original handwritten source listings (CC BY 4.0). Third-party dependencies retain their own licenses. See [NOTICE.md](NOTICE.md). A bundled dependency notice audit remains required before App Store distribution.

## Explore the language

Open **Reference** and choose **Load sample** beside any of eight lessons. Samples open in HB PILOT modern. Try the Loops lesson and choose **Debug**. The yellow line is the next instruction. **Step** executes one instruction. Watch the variables and match result below the source. **Continue** runs to completion or the next input request. **Stop** also works while paused.

The editor colors commands, labels, comments, numbers and variable substitutions for programs up to 60,000 UTF-16 code units. Debugging is available in modern mode only. The historical interpreters run normally.

## Graphics, taps and tones

Choose an example and press **Run**. Each opens in **HB PILOT modern**. Tap or click the canvas when prompted.

| Example | What to try |
| --- | --- |
| rainbow_chimes | Play eight colored bars from low C to high C. Try C C G G A A G. |
| star_trails | Place six stars to form a constellation. Higher stars play higher notes. |
| treasure_sonar | Find the hidden chest in twelve taps. Blue, yellow and orange rings mark cold, warm and hot guesses. Higher pings mean you are closer. |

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

## Mac menus and appearance

Use **File** to start a program, open the selected saved program, save by name or browse examples. **Program** includes Run (⌘R), Stop (⌘.), Debug / Step (⌘D), Continue (⌘K) and the historical editor. Available commands depend on the current dialect and execution state.

Choose **Themes** or the selector at the bottom of the studio for HB Standard, Contemporary Classic, Green Screen, Amber or Sinclair. **View** adjusts text size. Both preferences are saved locally. Use **Help** for the language reference and archive, then **View → Return to Studio** (⌘1).

[App support](https://honeybadgeruniverse.com/apps/hb-pilot/support.html) · [Privacy policy](https://honeybadgeruniverse.com/apps/hb-pilot/privacy.html)

The personal Apple edition is distributed under [MIT](LICENSE), with separate historical photograph and third-party terms documented in [NOTICE.md](NOTICE.md).
