# HB PILOT for macOS and iPadOS

A personal project by James Temple, continuing his 1981 FREDDIE PILOT editor and interpreter on Mac and iPad.

This repository is for the Mac and iPad apps. The cross-platform and embedded implementations remain at [HB PILOT upstream](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT). The preserved engines are pinned in `UPSTREAM_REVISION`.

## Version 2 on iPad and Apple Vision Pro

The Mac and iPad apps use the same interpreter, lessons and examples. On iPad, choose Stacked or Side by Side. Enter answers in the terminal and use Return or Send. The Mac supports dragging the divider. The iPad layouts use equal panes.

With Briefcase 0.4.8 and Xcode installed on Apple silicon, run `bash packaging/apple/build_ipad.sh` from the project root. This builds an arm64 simulator app for iPad only. The device family value is 2. Use the script again after regenerating the project.

On December 15, 2026, the iPad Pro 13-inch and visionOS 27.2 simulators both ran the 1981 greeting and the PILOT II odd squares example. An instrumented copy switched layouts, opened Reference and Archive and submitted a simulated terminal answer. Clean builds were installed and launched afterward. Physical touch, hardware keyboards and gaze input still need testing.

[View the iPad screenshot](docs/qa/HB-PILOT-2-iPad.png) or [see the compatible iPad window on Vision Pro](docs/qa/HB-PILOT-2-Vision.jpg).

## HB PILOT 3D

Working name for a possible version 3 with native spatial windows. Version 2 uses the iPad app in compatibility mode.

## Version 2 desktop studio

Drag the divider between Program and Terminal. The View menu offers Side by Side (Command-2), Stacked (Command-3) and Balance Panes (Command-4). The window remembers its frame; quitting normally saves the orientation and adjusted proportions for both layouts. Command-1 returns to the studio.

Choose the pilot_2027 example and click Run or Debug. PILOT II is an unofficial HB dialect. It extends HB PILOT with integer comparisons in IF and WHILE, an optional ELSE branch, and BREAK and CONTINUE for the innermost loop. Close blocks with ENDIF and ENDWHILE. Each command needs a colon. Conditions update the match flag like X. Blocks can nest up to 64 levels. The interpreter retains the program step limit and source line numbers.

```text
Z:N
WHILE:N<5
B:N
IF:N=3
T:Halfway!
ELSE:
T:Count ${N}
ENDIF:
ENDWHILE:
E:
```

## Earlier interpreters

Seven modes include PILOT II (Unofficial) and six earlier interpreters. These are FREDDIE PILOT (1981 Restoration), FREDDIE PILOT (1981 Repaired), FREDDIE PILOT 4.1, FREDDIE PILOT 4.2, FREDDIE PILOT 4.2 (Compatibility), and HB PILOT (Extended). The Compatibility edition executes source directly instead of emulating the 6502. Includes the historical 6502 editor, source editor, interactive terminal, examples that automatically select their intended execution mode, cancellation and The 1981 Archive: 29 historical source photographs with matching original transcriptions, navigation and zoom. Original transcription gaps remain documented upstream; this is not a claim of perfect original hardware emulation.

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

Version 2.0.0 is a development candidate for owner review, not an App Store release. Earlier simulator screenshots are illustrative; the final candidate requires fresh device and distribution qualification. The personal Apple edition is MIT-licensed, except photographs of original handwritten source listings (CC BY 4.0). Third-party dependencies retain their own licenses. See [NOTICE.md](NOTICE.md). A bundled dependency notice audit remains required before App Store distribution.

## Explore the language

Open **Reference** and choose **Load sample** beside any of eight lessons. Samples open in HB PILOT (Extended). Try the Loops lesson and choose **Debug**. The yellow line is the next instruction. **Step** executes one instruction. Watch the variables and match result below the source. **Continue** runs to completion or the next input request. **Stop** also works while paused.

The editor colors commands, labels, comments, numbers and variable substitutions for programs up to 60,000 UTF-16 code units. Debugging is available in modern mode only. The historical interpreters run normally.

## Dialect validation

Run and Debug check the entire source against the selected interpreter before any program output, including conditional branches and label references. Errors identify the dialect and source line. Graphics, sound, named variables and modern string assignments require HB PILOT (Extended). Historical modes use single-letter identifiers and packed decimal operands; division requires V4.1 or later, and string variables and random generation require V4.2. The original editor also checks its edited text at interpreter entry. Validation does not guarantee that every recovered 6502 instruction works correctly; runtime errors and historical limitations remain possible.

## Graphics, clicks and tones

Choose an example to load it immediately, then press **Run** or **Debug**. Each opens in **HB PILOT (Extended)**. When a program requests keyboard input, the terminal receives keyboard focus at the prompt; type directly in the terminal and press Return. Earlier output is protected from edits. Click the canvas when prompted. Stop cancels a running program. You can also choose another example, open a saved program, or start a new program without answering the current prompt; unsaved edits are protected by a confirmation dialog.

| Example | What to try |
| --- | --- |
| rainbow_chimes | Play eight colored bars from low C to high C. Try C C G G A A G. |
| star_trails | Place six stars to form a constellation. Higher stars play higher notes. |
| treasure_sonar | Find the hidden chest in twelve clicks. Blue, yellow and orange rings mark cold, warm and hot guesses. Higher pings mean you are closer. |

Select **sound_garden**, press **Run**, then click the scene. Each click adds a flower and plays two notes based on its horizontal position. Wait for the notes to finish before clicking again. Press Stop to finish or plant up to 140 flowers per run. These commands are available in **HB PILOT (Extended)** only.

The canvas is 320 by 200 points with (0, 0) at the top left. Coordinates increase rightward and downward. Numeric arguments accept expressions.

- `G:CLEAR` clears the drawing and resets the pen to black.
- `G:COLOR,BLUE` selects black, white, red, green, blue, yellow, orange, purple or gray.
- `G:LINE,x1,y1,x2,y2` draws between two points.
- `G:RECT,x,y,width,height` and `G:FILLRECT,x,y,width,height` use the top left corner.
- `G:CIRCLE,x,y,radius` and `G:FILLCIRCLE,x,y,radius` use the center.
- `A:TOUCH,X,Y` waits for one click and stores its coordinates.
- `S:TONE,440,250` plays a quarter-second tone. Use 40–8000 Hz and 20–2000 milliseconds.

Stop interrupts a pending click or tone. A run accepts up to 2,000 graphics and sound commands.

## Mac menus and appearance

On Mac, use the system menu bar: **File → New Program** (⌘N), **Open…** (⌘O), **Save** (⌘S), and **Save As…** (⇧⌘S). Native file dialogs let you choose a location for plain UTF-8 .pilot files. The window title identifies the current file, exposes its location through Cocoa's represented document URL, and the native edited indicator tracks unsaved changes. Use View → Focus Source Editor (⇧⌘E) or Focus Terminal Input (⇧⌘T) to move between the two panes without the mouse. Opening, replacing or quitting with unsaved edits asks before discarding them. Examples and lessons open as untitled documents. The iPad workspace continues to use its existing program selector. **Program** includes Run (⌘R), Stop (⌘.), Debug / Step (⌘D), Continue (⌘K) and the historical editor. Available commands depend on the current dialect and execution state.

Choose **Themes** or the selector at the bottom of the studio for HB Standard (cool white and teal), Contemporary Classic (warm ivory and parchment), Graphite (neutral charcoal with an amber terminal), or Deep Ocean (midnight navy with a cyan terminal). **View** adjusts text size. Both preferences are saved locally. Use **Help** for the language reference and archive, then **View → Return to Studio** (⌘1).

[App support](https://honeybadgeruniverse.com/apps/hb-pilot/support.html) · [Privacy policy](https://honeybadgeruniverse.com/apps/hb-pilot/privacy.html)
