#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
project="build/hbpilot/ios/xcode/HB PILOT.xcodeproj"
if [ -d "$project" ]; then briefcase update iOS --no-input; else briefcase create iOS --no-input; fi
sed -i '' 's/TARGETED_DEVICE_FAMILY = "1,2";/TARGETED_DEVICE_FAMILY = 2;/g' "$project/project.pbxproj"
PATH=/usr/bin:/bin:/usr/sbin:/sbin xcodebuild -project "$project" -scheme 'HB PILOT' -configuration Debug -destination 'generic/platform=iOS Simulator' -derivedDataPath "$PWD/build/pad" ARCHS=arm64 TARGETED_DEVICE_FAMILY=2 build
