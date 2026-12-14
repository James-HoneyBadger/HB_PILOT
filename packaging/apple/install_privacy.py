"""Install the tracked privacy manifest in Briefcase's generated iOS project."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[2]
project = root / "build/hbpilot/ios/xcode"
manifest = root / "packaging/apple/PrivacyInfo.xcprivacy"
pbx = project / "HB PILOT.xcodeproj/project.pbxproj"
source = pbx.read_text()
file_id = "A81000000000000000000001"
build_id = "A81000000000000000000002"
if file_id not in source:
    edits = [
        ("/* Begin PBXBuildFile section */", f"\n\t\t{build_id} /* PrivacyInfo.xcprivacy in Resources */ = {{isa = PBXBuildFile; fileRef = {file_id}; }};"),
        ("/* Begin PBXFileReference section */", f"\n\t\t{file_id} /* PrivacyInfo.xcprivacy */ = {{isa = PBXFileReference; lastKnownFileType = text.xml; path = PrivacyInfo.xcprivacy; sourceTree = \"<group>\"; }};"),
        ("610000000000000000100500 /* HBPILOT-Info.plist */,", f"\n\t\t\t\t{file_id} /* PrivacyInfo.xcprivacy */,"),
        ("600000000000000000100000 /* InfoPlist.strings in Resources */,", f"\n\t\t\t\t{build_id} /* PrivacyInfo.xcprivacy in Resources */,"),
    ]
    for marker, insert in edits:
        if source.count(marker) != 1:
            raise RuntimeError(f"Generated project changed: {marker}")
        source = source.replace(marker, marker + insert)
    pbx.write_text(source)
shutil.copyfile(manifest, project / "HBPILOT/PrivacyInfo.xcprivacy")
print("Privacy manifest installed in Xcode Resources")
