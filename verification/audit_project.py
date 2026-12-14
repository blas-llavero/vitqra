"""Read-only local checks for Unity package metadata and Android account backup rules."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
PREF = "vitqra_chat_account_v1.xml"
RULES = [
    ("fullBackupContent", "vitqra_backup", "full-backup-content", [None]),
    ("dataExtractionRules", "vitqra_extraction", "data-extraction-rules",
     ["cloud-backup", "device-transfer"]),
]


def xml(path):
    raw = path.read_bytes()
    if len(raw) > 4_000_000 or b"<!DOCTYPE" in raw or b"\0" in raw:
        raise ValueError("Unsupported XML input")
    return ET.fromstring(raw.decode("utf-8-sig"))


def android(manifest, res):
    root = xml(manifest)
    if root.tag != "manifest" or len(root.findall("application")) != 1:
        raise ValueError("Expected one merged application")
    app = root.find("application")
    if app.get(ANDROID + "backupAgent"):
        raise ValueError("Custom backup agent requires manual review")
    for attr, name, tag, sections in RULES:
        if app.get(ANDROID + attr) != "@xml/" + name:
            raise ValueError("Unexpected or absent reference for " + attr)
        paths = sorted(res.glob("xml*/" + name + ".xml"))
        if res / "xml" / (name + ".xml") not in paths:
            raise ValueError("Missing default resource for " + attr)
        for path in paths:
            if path.parent.is_symlink() or path.is_symlink():
                raise ValueError("Unexpected backup resource link")
            rules = xml(path)
            if rules.tag != tag:
                raise ValueError("Unexpected root for " + attr)
            checks = list(sections)
            if rules.findall("cross-platform-transfer"):
                checks.append("cross-platform-transfer")
            for section in checks:
                nodes = [rules] if section is None else rules.findall(section)
                if len(nodes) != 1 or not any(
                    e.get("domain") == "sharedpref" and e.get("path") == PREF
                    for e in nodes[0].findall("exclude")
                ):
                    raise ValueError("Missing account exclusion in " + (section or tag))
    return "account_exclusions_present_in_supplied_xml"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def metadata(path):
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(obj, dict) or not isinstance(obj.get("dependencies"), dict) or not obj["dependencies"]:
        raise ValueError("Missing dependencies")
    return obj["dependencies"], hashlib.sha256(raw).hexdigest()


def packages(project):
    folder = project / "Packages"
    direct, manifest_sha = metadata(folder / "manifest.json")
    locked, lock_sha = metadata(folder / "packages-lock.json")
    if direct.keys() - locked.keys():
        raise ValueError("Direct dependency absent from lock")
    rows = []
    for name, entry in sorted(locked.items()):
        if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]*", name) or not isinstance(entry, dict):
            raise ValueError("Invalid locked package")
        edges = entry.get("dependencies")
        if not isinstance(edges, dict) or edges.keys() - locked.keys():
            raise ValueError("Invalid or unresolved package dependencies")
        source = entry.get("source")
        version = entry.get("version")
        if not isinstance(source, str) or not source or not isinstance(version, str) or not version:
            raise ValueError("Missing package source or version")
        if name in direct and (not isinstance(direct[name], str) or not direct[name]):
            raise ValueError("Invalid direct dependency")
        if source in ("registry", "builtin"):
            if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.+-]+)?", version):
                raise ValueError("Unexpected registry or built-in version")
            if name in direct and direct[name] != version:
                raise ValueError("Direct and locked versions differ")
        else:
            # Git and filesystem versions can contain credentials or personal paths.
            version = None
            if source not in ("git", "local", "embedded", "local-tarball"):
                source = "other"
        rows.append(dict(name=name, direct=name in direct, source=source, version=version,
                         dependencies=sorted(edges), license_review="pending"))
    return dict(manifest_sha256=manifest_sha, lock_sha256=lock_sha, packages=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--res", type=Path)
    args = parser.parse_args()
    if bool(args.manifest) != bool(args.res) or not (args.project or args.manifest):
        parser.error("Supply --project and/or both --manifest and --res")
    report = {"release_approved": False}
    try:
        if args.project:
            report["unity"] = packages(args.project)
        if args.manifest:
            report["android"] = android(args.manifest, args.res)
    except (OSError, UnicodeError, ET.ParseError, json.JSONDecodeError):
        sys.exit("Unable to read or parse local audit inputs")
    except ValueError as error:
        sys.exit(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
