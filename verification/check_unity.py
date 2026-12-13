"""Run the Editor fixtures in a disposable staged project and verify the log."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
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
    if not header or records[1:] != [f"VITQRA integration PASS {n}" for n in names] + [summary]:
        raise ValueError("Incomplete, failed, duplicate or unexpected Editor results")
    return dict(unity=header[1], target=header[2], passed=names, scope="editor_fixtures_only",
                clinical_release=False)


def run(unity, project, names):
    overlay = ROOT / "UnityStarter/Assets/VITQRA"
    for src in overlay.rglob("*"):
        if src.is_file() and src.suffix != ".meta":
            relative = src.relative_to(ROOT / "UnityStarter")
            if src.read_bytes() != (project / relative).read_bytes():
                raise ValueError(f"Stale staged source: {relative}")
    with tempfile.TemporaryDirectory() as temp:
        log = Path(temp) / "editor.log"
        result = subprocess.run([str(unity.resolve()), "-batchmode", "-nographics", "-quit",
                                 "-projectPath", str(project.resolve()), "-executeMethod",
                                 "Vitqra.VitqraIntegrationRunner.RunIsolatedBatch",
                                 "-logFile", str(log)], timeout=1800, stdout=subprocess.DEVNULL)
        try:
            report = validate(log.read_text(encoding="utf-8", errors="replace"), result.returncode, names)
        except (ValueError, OSError):
            if log.exists():
                for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
                    if line.startswith(("VITQRA integration FAIL ", "VITQRA integration stopped",
                                        "VITQRA integration summary:")):
                        print(line, file=sys.stderr)
            raise
    for file in ("manifest.json", "packages-lock.json"):
        report[file + "_sha256"] = hashlib.sha256((project / "Packages" / file).read_bytes()).hexdigest()
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unity", type=Path)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--inventory-only", action="store_true")
    args = parser.parse_args()
    try:
        suites = inventory()
        if args.inventory_only:
            print(f"{len(suites)} suite registrations checked. Unity was not run.")
        elif args.unity and args.project:
            print(json.dumps(run(args.unity, args.project, suites), indent=2))
        else:
            parser.error("Provide --unity and --project or use --inventory-only")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Verification failed: {error}")
