"""Install account exclusions in an exported Unity launcher before Gradle runs."""
import argparse
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
from xml.parsers import expat

import audit_project as audit

TEMPLATES = Path(__file__).resolve().parents[1] / "packaging/android/res/xml"


def updated_manifest(path):
    root = audit.xml(path)
    if root.tag != "manifest" or len(root.findall("application")) != 1:
        raise ValueError("Expected one application in launcher manifest")
    app = root.find("application")
    if audit.ANDROID + "backupAgent" in app.attrib:
        raise ValueError("Custom backup agent requires review")
    missing = []
    for attr, name, _, _ in audit.RULES:
        ref = "@xml/" + name
        current = app.get(audit.ANDROID + attr)
        if current is None:
            missing.append(f' android:{attr}="{ref}"')
        elif current != ref:
            raise ValueError("Merge existing backup policy manually")
    raw = path.read_bytes()
    if not missing:
        return raw
    # Keep comments, original namespace declarations and tools merge markers intact.
    parser = expat.ParserCreate("UTF-8")
    offsets = []

    def start(name, attrs):
        if name == "application":
            offsets.append(parser.CurrentByteIndex + len(b"<application"))

    parser.StartElementHandler = start
    parser.Parse(raw, True)
    if len(offsets) != 1:
        raise ValueError("Ambiguous application element")
    pos = offsets[0]
    return raw[:pos] + "".join(missing).encode() + raw[pos:]


def install(export):
    main = export / "launcher/src/main"
    manifest = main / "AndroidManifest.xml"
    res = main / "res"
    if any(p.is_symlink() for p in (export / "launcher", main.parent, main, manifest, res, res / "xml")):
        raise ValueError("Unexpected symbolic link")
    original = manifest.read_bytes()
    updated = updated_manifest(manifest)
    needed = {}
    for _, name, _, _ in audit.RULES:
        target = res / "xml" / (name + ".xml")
        if target.is_symlink():
            raise ValueError("Unexpected resource link")
        if not target.exists():
            needed[target] = (TEMPLATES / target.name).read_bytes()
    created = []
    with tempfile.TemporaryDirectory(dir=main) as work:
        candidate = Path(work) / manifest.name
        candidate.write_bytes(updated)
        try:
            for path, data in needed.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    created.append(path)
                    stream.write(data)
            audit.android(candidate, res)
            if manifest.read_bytes() != original:
                raise ValueError("Manifest changed during installation")
            if updated != original:
                candidate.replace(manifest)
        except BaseException:
            for path in created:
                path.unlink(missing_ok=True)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    try:
        install(parser.parse_args().export)
    except (OSError, ValueError, ET.ParseError, expat.ExpatError) as error:
        parser.exit(1, f"Backup installation failed: {error}\n")
    print("Launcher XML verified. Check merged resources and device restore separately.")
