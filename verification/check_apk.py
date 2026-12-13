"""Inspect a local Quest APK and compare its signer with an independently trusted digest."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile


def layout(archive):
    names = archive.namelist()
    if len(set(names)) != len(names):
        raise ValueError("Duplicate APK entries")
    required = {"AndroidManifest.xml", "classes.dex", "resources.arsc",
                "lib/arm64-v8a/libunity.so", "lib/arm64-v8a/libil2cpp.so"}
    if required.difference(names) or any(not archive.getinfo(n).file_size for n in required):
        raise ValueError("Missing or empty Unity IL2CPP player files")
    libraries = [n for n in names if n.startswith("lib/") and n.endswith(".so")]
    for name in libraries:
        if not re.fullmatch(r"lib/arm64-v8a/[^/]+\.so", name):
            raise ValueError("Expected ARM64 only")
        with archive.open(name) as stream:
            header = stream.read(20)
        if len(header) != 20 or header[:6] != b"\x7fELF\x02\x01" or header[16:20] != b"\x03\x00\xb7\x00":
            raise ValueError("Invalid ARM64 shared library header")
    if archive.testzip() is not None:
        raise ValueError("Failed APK integrity check")
    return len(libraries)


def run(tool, *args):
    result = subprocess.run([str(tool.resolve(strict=True)), *args], capture_output=True,
                            timeout=180, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(f"{tool.name} failed with status {result.returncode}")
    return result.stdout


def inspect(apk, signer, aapt, expected):
    digest = expected.replace(":", "").lower()
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Expected SHA-256 certificate fingerprint")
    with apk.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    signature = run(signer, "verify", "--print-certs", str(apk.resolve()))
    fingerprints = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]+)\s*$",
                              signature, re.MULTILINE)
    if [f.lower() for f in fingerprints] != [digest]:
        raise ValueError("Unexpected signing certificate")
    with zipfile.ZipFile(apk) as archive:
        count = layout(archive)
    info = run(aapt, "dump", "badging", str(apk.resolve()))
    package = re.search(r"^package: name='com\.blasllavero\.vitqra' versionCode='(\d+)' versionName='([^']+)'[^\n]*",
                        info, re.MULTILINE)
    if not package or " split=" in package[0] or "application-debuggable" in info:
        raise ValueError("Unexpected package, split or debuggable APK")
    with apk.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
            raise ValueError("APK changed during verification")
    return dict(apk_sha256=sha, certificate_sha256=digest, version_code=int(package[1]),
                version_name=package[2], arm64_libraries=count, release_approved=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--apksigner", type=Path, required=True)
    parser.add_argument("--aapt", type=Path, required=True)
    parser.add_argument("--certificate", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.apk, args.apksigner, args.aapt, args.certificate), indent=2))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"APK verification failed: {error}\n")
