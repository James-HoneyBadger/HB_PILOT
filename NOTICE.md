# Copyright and licensing

HB PILOT Apple Edition is a personal project by James Temple.

## Software and documentation — MIT

Copyright (c) 1981-2026 James Temple.

Original FREDDIE PILOT: 1981. Restoration and Apple edition: 2026.

The software, transcribed source code, examples and documentation in this personal repository are distributed under the MIT License in `LICENSE`, except for the historical photographs described below. This grant is made at the copyright owner's direction. The separate Honey Badger Universe LLC upstream repository retains its own licensing; previously granted GPL rights are not revoked. See `UPSTREAM_REVISION` for provenance.

## Photographs of handwritten source — CC BY 4.0

Photographs of the original handwritten FREDDIE PILOT source listings, if included in this repository or application, are licensed under Creative Commons Attribution 4.0 International (`LICENSE-CC-BY-4.0`, https://creativecommons.org/licenses/by/4.0/), not MIT. This exception applies to the photographic reproductions, not the underlying source code.

Suggested attribution: FREDDIE PILOT handwritten source listings (1981), by James Temple; photographed in 2026. CC BY 4.0. Source: https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/tree/main/freddie/original/photos. Indicate any changes to the photographs.

## Third-party components

Python, py65, Toga, Briefcase and their dependencies retain their respective licenses. Nothing here relicenses third-party material. Preserve applicable third-party copyright and license notices in distributed packages.

### Bundled Python native dependencies

The BeeWare Python-Apple-support 3.13-b19 support package uses the official
CPython 3.13.17 macOS binary (OpenSSL 3.5.9, NCurses 6.5, SQLite 3.50.4,
mpdecimal 4.0.1 and XZ/liblzma 5.2.3) and CPython 3.13.18 on iPadOS
(OpenSSL 3.5.10, libffi 3.4.7, mpdecimal 4.0.0, BZip2 1.0.8 and
XZ/liblzma 5.6.4). macOS links Apple's system libffi, libbz2, libedit
and zlib; iPadOS links Apple's system SQLite and zlib. Both Python
runtimes include Expat, HACL* and BLAKE2 implementations.

The independently licensed components retain their upstream licenses.
Their notices are provided in the packaged `resources/legal/runtime/`
directory, including the upstream source locations and SHA-256 digests
in `inventory.json`. Python's own LICENSE.txt and the wheel distributions'
license files remain with their installed packages. The XZ notice applies
to the liblzma library; GPL-licensed XZ command-line utilities and scripts
are not bundled. SQLite's macOS amalgamation is public-domain.

Runtime provenance:
https://github.com/beeware/Python-Apple-support/releases/tag/3.13-b19
and https://github.com/python/cpython/blob/v3.13.17/Mac/BuildScript/build-installer.py.
