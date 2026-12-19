#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
project="build/hbpilot/ios/xcode/HB PILOT.xcodeproj"
if [ -d "$project" ]; then briefcase update iOS --no-input; else briefcase create iOS --no-input; fi
python packaging/apple/prepare_ipad_project.py "$project"
PATH=/usr/bin:/bin:/usr/sbin:/sbin xcodebuild -project "$project" -scheme 'HB PILOT' -configuration Debug -destination 'generic/platform=iOS Simulator' -derivedDataPath "$PWD/build/pad" ARCHS=arm64 TARGETED_DEVICE_FAMILY=2 build
