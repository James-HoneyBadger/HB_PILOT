"""Add the app privacy resource and enforce the iPad-only device family."""
from pathlib import Path
import shutil
import sys

project = Path(sys.argv[1])
pbx = project / "project.pbxproj"
text = pbx.read_text()
text = text.replace('TARGETED_DEVICE_FAMILY = "1,2";', 'TARGETED_DEVICE_FAMILY = 2;')
manifest = Path(__file__).with_name("PrivacyInfo.xcprivacy")
shutil.copyfile(manifest, project.parent / "HBPILOT" / manifest.name)
if "PrivacyInfo.xcprivacy in Resources" not in text:
    changes = [
        ("/* Begin PBXBuildFile section */",
         "/* Begin PBXBuildFile section */\n\t\t600000000000000000100901 /* PrivacyInfo.xcprivacy in Resources */ = {isa = PBXBuildFile; fileRef = 610000000000000000100901 /* PrivacyInfo.xcprivacy */; };"),
        ("/* Begin PBXFileReference section */",
         "/* Begin PBXFileReference section */\n\t\t610000000000000000100901 /* PrivacyInfo.xcprivacy */ = {isa = PBXFileReference; lastKnownFileType = text.xml; path = PrivacyInfo.xcprivacy; sourceTree = \"<group>\"; };"),
        ("\t\t\t\t610000000000000000100100 /* app */,", "\t\t\t\t610000000000000000100100 /* app */,\n\t\t\t\t610000000000000000100901 /* PrivacyInfo.xcprivacy */,"),
        ("\t\t\t\t60A04BC728B35FD000DAA9E5 /* app in Resources */,", "\t\t\t\t60A04BC728B35FD000DAA9E5 /* app in Resources */,\n\t\t\t\t600000000000000000100901 /* PrivacyInfo.xcprivacy in Resources */,"),
    ]
    for old, new in changes:
        if text.count(old) != 1:
            raise SystemExit(f"Unexpected Briefcase project structure: {old}")
        text = text.replace(old, new)
    pbx.write_text(text)
