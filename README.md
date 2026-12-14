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
