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

# The bundled Python XCFramework has no runtime or OpenSSL extension
# manifests in the support package used by this release. Install the
# app-specific runtime declaration and the exact upstream OpenSSL manifest
# before Xcode embeds/signs the framework and converts the .so modules.
support = project.parent / "Support" / "Python.xcframework"
runtime_manifest = manifest.with_name("PythonRuntime.xcprivacy")
openssl_manifest = manifest.with_name("OpenSSL-3.5.10.xcprivacy")

def install_manifest(source, destination):
    if destination.exists():
        if destination.read_bytes() != source.read_bytes():
            raise SystemExit(f"Unexpected existing privacy manifest: {destination}")
        return
    shutil.copyfile(source, destination)

frameworks = sorted(support.glob("ios-*/Python.framework"))
if len(frameworks) != 2:
    raise SystemExit(f"Unexpected Python framework slices: {frameworks}")
for framework in frameworks:
    install_manifest(runtime_manifest, framework / "PrivacyInfo.xcprivacy")
    extensions = sorted(framework.parent.glob("lib-*/python3.13/lib-dynload"))
    if not extensions:
        raise SystemExit(f"Missing Python extension paths under {framework.parent}")
    for folder in extensions:
        for name in ("_ssl", "_hashlib"):
            binaries = list(folder.glob(name + ".*.so"))
            if len(binaries) != 1:
                raise SystemExit(f"Unexpected {name} binary: {binaries}")
            # The _ssl and _hashlib extensions are supplied by the same
            # XCFramework slice; _hashlib omits the OpenSSL version string
            # after linking. Use _ssl as the slice's version sentinel.
            if name == "_ssl" and b"OpenSSL 3.5.10 1 Dec 2026" not in binaries[0].read_bytes():
                raise SystemExit(f"Review new OpenSSL version: {binaries[0]}")
            install_manifest(openssl_manifest, folder / (name + ".xcprivacy"))
