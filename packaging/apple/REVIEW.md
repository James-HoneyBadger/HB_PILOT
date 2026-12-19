# App Review preparation — HB PILOT

Developer: James Temple (personal Apple Developer membership).
Bundle identifier: com.jamestemple.hbpilot.
Platforms — macOS and iPadOS. Vision Pro runs the compatible iPad app; no native spatial features are claimed.

Reviewer notes: HB PILOT is an educational programming environment based on the author's original 1981 FREDDIE PILOT. All interpreters, example source and historical photographs ship with the app. Programs are editable. Modern programs execute within a restricted interpreter, and the historical engines emulate a 6502 using an in-memory address space. No PILOT instruction downloads native executables, invokes a shell, or imports arbitrary Python modules. Execution, graphics, input and output have resource limits.

Suggested demonstration: run the initial example; open Reference and load Loops; use Debug/Step/Continue; run Rainbow Chimes and click the canvas; save and reopen a program; browse the 1981 Archive.

Privacy policy: https://honeybadgeruniverse.com/apps/hb-pilot/privacy.html
Support: https://honeybadgeruniverse.com/apps/hb-pilot/support.html

Proposed App Privacy response: Data Not Collected, subject to final distribution-binary and dependency verification.

Required reason manifest: C617.1 (container file metadata), 3B52.1 (user-selected file metadata), CA92.1 (app-only preferences), 35F9.1 (elapsed-time timers), E174.1 (check space before saving and show a user-visible error). These are app-level reasons, not a blanket certification of every bundled runtime API. Audit the final signed archive, including the Python runtime, and inspect Xcode's privacy report before upload.

## Mac qualification

After a clean build, run `bash packaging/apple/sign_mac_dev.sh "Apple Development: James Temple (LEBAAPN4FK)"` for local testing. This copies the privacy manifest before signing.

Check the demonstration above on macOS, compare historical output against the original listings and inspect the photographs. Verify dependency notices, privacy report and store metadata before distribution signing. Validate the signed installer before upload.

## Embedded runtime manifests (2.0 build 5)

The Python 3.13 support framework imports file-metadata, elapsed-time and disk-space APIs; the app-specific runtime manifest declares the same corresponding reasons as the app, scoped to local interpreter resources, user-selected documents, timers and visible insufficient-space errors. The final distribution archive still needs its privacy report and required-reason usage review.

Python's iOS support converts the OpenSSL-linked `_ssl` and `_hashlib` native modules into frameworks. The runtime's support package contained no sidecar manifests. The packaging step now uses the unmodified OpenSSL 3.5.10 upstream manifest from https://github.com/openssl/openssl/blob/openssl-3.5.10/os-dep/Apple/PrivacyInfo.xcprivacy (Git blob 285dd5bebae800ebccb602b9b361c2d73053b3af; OpenSSL Apache-2.0 license), following CPython's XCPrivacy packaging change https://github.com/python/cpython/commit/195d13c85e17ab5cf6ac2a6de098bbf514cae207. It places the sidecars before conversion and code signing; it rejects an unexpected version or conflicting existing manifest. This does not enable networking or alter the interpreted language.
