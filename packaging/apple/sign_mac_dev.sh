#!/bin/bash
# Run from the repository root after a clean Briefcase macOS build.
set -eu
id=${1:?Supply your Apple Development signing identity}
m="build/hbpilot/macos/app/HB PILOT.app"
test -d "$m/Contents/Frameworks/Python.framework"
cp packaging/apple/PrivacyInfo.xcprivacy "$m/Contents/Resources/"
runtime="$m/Contents/Frameworks/Python.framework/Versions/3.13/Resources"
test -d "$runtime"
cp packaging/apple/PythonRuntime.xcprivacy "$runtime/PrivacyInfo.xcprivacy"
find "$m/Contents" -type f \( -name '*.so' -o -name '*.dylib' \) -exec codesign -f -s "$id" --timestamp=none {} +
codesign -f -s "$id" --timestamp=none "$m/Contents/Frameworks/Python.framework"
codesign -f -s "$id" --timestamp=none --options runtime --entitlements packaging/apple/MacSandbox.plist "$m"
codesign --verify --deep --strict --verbose=1 "$m"
