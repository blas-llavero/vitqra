"""Run the Editor fixtures in a disposable staged project and verify the log."""
import argparse
import hashlib
import json
import os
import tarfile
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import prepare_unity_project as staging

EDITOR = Path("Assets/VITQRA/Editor")
RUNNER = EDITOR / "VitqraIntegrationRunner.cs"


def inventory():
    data = json.loads((ROOT / "verification/integration-v090/inventory.json").read_text())
    expected = data["existing_suites"] + ["EvidenceChain"]
    source = (ROOT / "UnityStarter" / RUNNER).read_text(encoding="utf-8")
    entries = re.findall(r'new Suite\("(\w+)",Vitqra(\w+)Checks\.Run\)', source)
    if len(set(expected)) != 35 or entries != [(name, name) for name in expected]:
        raise ValueError("Unexpected suite registration or order")
    for name in expected:
        path = ROOT / "UnityStarter" / EDITOR / f"Vitqra{name}Checks.cs"
        if not re.search(r"public\s+static\s+void\s+Run\s*\(\s*\)", path.read_text(encoding="utf-8")):
            raise ValueError(f"Missing Run method for {name}")
    return expected


def validate(log, code, names):
    if code != 0:
        raise ValueError(f"Unity exited with code {code}")
    records = [line.strip() for line in log.splitlines()
               if line.strip().startswith(("VITQRA_EDITOR ", "VITQRA integration "))]
    header = re.fullmatch(r"VITQRA_EDITOR unity=(\S+) target=(\S+)", records[0]) if records else None
    summary = (f"VITQRA integration summary: total={len(names)} passed={len(names)} "
               "failed=0 not_run=0 scope=editor_fixtures_only; clinical_release=blocked")
    if not header:
        raise ValueError("Missing or malformed VITQRA_EDITOR header")
    for index, name in enumerate(names, 1):
        if index >= len(records) or records[index] != f"VITQRA integration PASS {name}":
            raise ValueError(f"Expected PASS for suite {index}/{len(names)}: {name}")
    if records[len(names) + 1:] != [summary]:
        raise ValueError("Expected exactly one successful Editor summary after all suites")
    if header[1] != staging.EDITOR_VERSION:
        raise ValueError(f"Expected Unity {staging.EDITOR_VERSION}, got {header[1]}")
    return dict(unity=header[1], target=header[2], passed=names, scope="editor_fixtures_only",
                clinical_release=False)


def source_digest(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Expected a VITQRA source directory")
    entries = {}
    for path in directory.rglob("*"):
        if path.is_symlink():
            raise ValueError("Linked entries in the VITQRA overlay are unsupported")
        if path.is_file() and path.suffix != ".meta":
            key = path.relative_to(directory).as_posix()
            entries[key] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not entries:
        raise ValueError("Empty VITQRA source directory")
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def verify_sources(project, expected):
    if source_digest(project / "Assets/VITQRA") != expected:
        raise ValueError("Stale staged source or unexpected files in Assets/VITQRA")


def invoke(unity, project, method):
    with tempfile.TemporaryDirectory() as temp:
        log = Path(temp) / "editor.log"
        result = subprocess.run([str(unity.resolve()), "-batchmode", "-nographics", "-quit",
                                 "-projectPath", str(project.resolve()), "-executeMethod", method,
                                 "-logFile", str(log)], timeout=1800, stdout=subprocess.DEVNULL)
        if not log.is_file():
            raise ValueError(f"{method} exited with code {result.returncode} without a log")
        return log.read_text(encoding="utf-8", errors="replace"), result.returncode


def run(unity, project, names):
    version = project / "ProjectSettings/ProjectVersion.txt"
    lines = version.read_text(encoding="utf-8-sig").splitlines()
    declared = [line.partition(":")[2].strip() for line in lines if line.startswith("m_EditorVersion:")]
    if declared != [staging.EDITOR_VERSION]:
        raise ValueError(f"Expected Unity {staging.EDITOR_VERSION} in {version}, got {declared}. "
                         "Stage a fresh disposable project before verification.")
    digest = source_digest(ROOT / "UnityStarter/Assets/VITQRA")
    verify_sources(project, digest)
    log, code = invoke(unity, project, "Vitqra.VitqraIntegrationRunner.RunIsolatedBatch")
    try:
        report = validate(log, code, names)
    except ValueError:
        for line in log.splitlines():
            if line.startswith(("VITQRA integration FAIL ", "VITQRA integration stopped",
                                "VITQRA integration summary:")):
                print(line, file=sys.stderr)
        raise
    verify_sources(project, digest)
    report["overlay_sha256"] = digest
    for file in ("manifest.json", "packages-lock.json"):
        report[file + "_sha256"] = hashlib.sha256((project / "Packages" / file).read_bytes()).hexdigest()
    return report


def fresh_project(unity, project, archive, names):
    staging.create_project(project.absolute(), archive)
    print("Checking Unity import...", file=sys.stderr)
    log, code = invoke(unity, project, "Vitqra.Editor.VitqraBuildPreparation.VerifyBatch")
    markers = [line.strip() for line in log.splitlines() if line.strip().startswith("VITQRA_IMPORT_OK")]
    marker = re.fullmatch(r"VITQRA_IMPORT_OK unity=(\S+) target=(\S+)", markers[0]) if len(markers) == 1 else None
    if code or not marker or marker[1] != staging.EDITOR_VERSION:
        raise ValueError(f"Import failed or unexpected Unity version (exit {code})")
    print("Running Editor suites...", file=sys.stderr)
    report = run(unity, project, names)
    if (report["unity"], report["target"]) != marker.groups():
        raise ValueError("Editor version or target changed after import")
    report.update(import_verified=True, template_sha256=staging.TEMPLATE_SHA256)
    return report


def find_editor(path):
    if path is None and os.name == "nt":
        path = (Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Unity/Hub/Editor"
                / staging.EDITOR_VERSION / "Editor/Unity.exe")
    if path is None or not path.is_file():
        raise ValueError("Unity Editor unavailable. Specify its executable with --unity")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unity", type=Path)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--template-archive", type=Path,
                        help="Stage a new project from the official archive and verify import first")
    parser.add_argument("--inventory-only", action="store_true")
    args = parser.parse_args()
    try:
        suites = inventory()
        if args.inventory_only:
            print(f"{len(suites)} suite registrations checked. Unity was not run.")
        elif args.project and args.template_archive:
            print(json.dumps(fresh_project(find_editor(args.unity), args.project,
                                           args.template_archive, suites), indent=2))
        elif args.project:
            print(json.dumps(run(find_editor(args.unity), args.project, suites), indent=2))
        else:
            parser.error("Provide --unity and --project or use --inventory-only")
    except (OSError, ValueError, tarfile.TarError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Verification failed: {error}")
