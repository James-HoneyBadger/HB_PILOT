# App Review preparation — HB PILOT

Developer: James Temple (personal Apple Developer membership).
Bundle identifier: com.jamestemple.hbpilot.
Intended platforms: iPadOS and macOS.

Reviewer notes: HB PILOT is an educational programming environment based on the author's original 1981 FREDDIE PILOT. All interpreters, example source and historical photographs ship with the app. Programs are editable. Modern programs execute within a restricted interpreter, and the historical engines emulate a 6502 using an in-memory address space. No PILOT instruction downloads native executables, invokes a shell, or imports arbitrary Python modules. Execution, graphics, input and output have resource limits.

Suggested demonstration: run the initial example; open Reference and load Loops; use Debug/Step/Continue; run Rainbow Chimes and tap the canvas; save and reopen a program; browse the 1981 Archive.

Privacy policy: https://github.com/James-HoneyBadger/HB_PILOT/blob/main/PRIVACY.md
Support: https://github.com/James-HoneyBadger/HB_PILOT/issues

Proposed App Privacy response: Data Not Collected, subject to final distribution-binary and dependency verification.

Required reason manifest: C617.1 (container file metadata), 35F9.1 (elapsed-time timers), E174.1 (check space before saving and show a user-visible error). These are app-level reasons, not a blanket certification of every bundled runtime API. Audit the final signed archive, including the Python runtime, and inspect Xcode's privacy report before upload.

After Briefcase creates or recreates the iOS project, run:
    .venv/bin/python packaging/apple/install_privacy.py
Then build and check PrivacyInfo.xcprivacy in the actual app bundle.

Outstanding: physical iPad interaction test; macOS interactive test; complete historical visual/compatibility coverage; final signed archives, privacy report, dependency and App Store metadata verification. Do not submit on the strength of simulator launch alone.
