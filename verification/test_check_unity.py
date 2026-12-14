"""Synthetic logs exercise the verifier without starting Unity."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import check_unity as check


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.names = check.inventory()
        self.header = "VITQRA_EDITOR unity=6000.3.29f1 target=Android"
        self.lines = [self.header] + ["VITQRA integration PASS " + n for n in self.names]
        self.lines.append("VITQRA integration summary: total=35 passed=35 failed=0 "
                          "not_run=0 scope=editor_fixtures_only; clinical_release=blocked")

    def test_complete(self):
        report = check.validate("\r\n".join(self.lines), 0, self.names)
        self.assertEqual(report["passed"], self.names)
        self.assertFalse(report["clinical_release"])

    def test_invalid_logs(self):
        for lines in ([], self.lines[1:], self.lines[:-1], self.lines * 2,
                      self.lines[:1] + self.lines[2:], self.lines[:2] + self.lines[1:],
                      self.lines[:1] + ["VITQRA integration FAIL Browser"] + self.lines[1:],
                      self.lines[:-1] + [self.lines[-1].replace("failed=0", "failed=1")]):
            with self.assertRaises(ValueError):
                check.validate("\n".join(lines), 0, self.names)

    def test_unpinned_editor_on_existing_project(self):
        # The --project path does not run the template import check.
        for version in ("6000.3.28f1", "6000.3.30f1", "6000.3.29f1-custom"):
            with self.subTest(version=version):
                log = "\n".join(self.lines).replace(check.staging.EDITOR_VERSION, version)
                with self.assertRaisesRegex(ValueError, "Expected Unity"):
                    check.validate(log, 0, self.names)

    def test_first_mismatch_diagnostic(self):
        for lines, expected in (
            ([], "header"),
            (self.lines[:2], f"suite 2/35: {self.names[1]}"),
            (self.lines[:2] + self.lines[1:], f"suite 2/35: {self.names[1]}"),
            (self.lines[:-1], "summary"),
            (self.lines + [self.lines[-1]], "summary"),
        ):
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, expected):
                check.validate("\n".join(lines), 0, self.names)

    def test_bad_exit(self):
        for code in (1, 2, -1):
            with self.assertRaises(ValueError):
                check.validate("\n".join(self.lines), code, self.names)

    @patch("check_unity.subprocess.run")
    def test_staged_project(self, process):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "UnityStarter" / check.RUNNER
            app = root / "project with spaces"
            staged = app / check.RUNNER
            for path in (source, staged):
                path.parent.mkdir(parents=True)
                path.write_bytes(b"fixture")
            version = app / "ProjectSettings/ProjectVersion.txt"
            version.parent.mkdir()
            (app / "Packages").mkdir()
            for file in ("manifest.json", "packages-lock.json"):
                (app / "Packages" / file).write_bytes(b"{}")

            def simulate(command, **kwargs):
                self.assertEqual(command[command.index("-projectPath") + 1], str(app.resolve()))
                self.assertIn("Vitqra.VitqraIntegrationRunner.RunIsolatedBatch", command)
                Path(command[-1]).write_text("\n".join(self.lines))
                return type("Exit", (), {"returncode": 0})

            process.side_effect = simulate
            with patch.object(check, "ROOT", root):
                pinned = f"m_EditorVersion: {check.staging.EDITOR_VERSION}\r\n"
                for declaration in ("", "m_EditorVersion: 6000.3.30f1", pinned * 2):
                    version.write_bytes(declaration.encode("utf-8-sig"))
                    with self.assertRaisesRegex(ValueError, "ProjectVersion.txt"):
                        check.run(root / "Unity", app, self.names)
                    process.assert_not_called()
                version.write_bytes(pinned.encode("utf-8-sig"))
                report = check.run(root / "Unity", app, self.names)
                self.assertEqual(len(report["packages-lock.json_sha256"]), 64)
                staged.write_bytes(b"stale")
                with self.assertRaises(ValueError):
                    check.run(root / "Unity", app, self.names)
                process.assert_called_once()



    def test_extra_source_and_metadata(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            directory = project / "Assets/VITQRA"
            directory.mkdir(parents=True)
            (directory / "Current.cs").write_text("current")
            digest = check.source_digest(directory)
            (directory / "Current.cs.meta").write_text("generated")
            check.verify_sources(project, digest)
            (directory / "Obsolete.cs").write_text("obsolete")
            with self.assertRaises(ValueError):
                check.verify_sources(project, digest)

    def test_archive_to_report(self):
        import io
        import tarfile
        import hashlib
        with TemporaryDirectory() as temp:
            base = Path(temp)
            archive = base / "template.tgz"
            project = base / "new project"
            with tarfile.open(archive, "w:gz") as tgz:
                for path, data in [("Assets/example.txt", b"sample"),
                                   ("ProjectSettings/ProjectSettings.asset", b"settings"),
                                   ("Packages/manifest.json", b'{"dependencies":{}}')]:
                    info = tarfile.TarInfo("package/ProjectData~/" + path)
                    info.size = len(data)
                    tgz.addfile(info, io.BytesIO(data))
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                check.fresh_project(base / "Unity", project, archive, self.names)
            self.assertFalse(project.exists())
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()

            def simulate(editor, app, method):
                if method == "Vitqra.Editor.VitqraBuildPreparation.VerifyBatch":
                    self.assertTrue((app / check.RUNNER).is_file())
                    (app / "Packages/packages-lock.json").write_text("{}")
                    return self.header.replace("VITQRA_EDITOR", "VITQRA_IMPORT_OK"), 0
                self.assertEqual(method, "Vitqra.VitqraIntegrationRunner.RunIsolatedBatch")
                return "\n".join(self.lines), 0

            with patch.object(check.staging, "TEMPLATE_SHA256", digest), \
                    patch.object(check, "invoke", side_effect=simulate) as invoke:
                report = check.fresh_project(base / "Unity", project, archive, self.names)
                self.assertTrue(report["import_verified"])
                self.assertEqual(report["template_sha256"], digest)
                self.assertEqual(report["passed"], self.names)
                with self.assertRaises(FileExistsError):
                    check.fresh_project(base / "Unity", project, archive, self.names)
                self.assertEqual(invoke.call_count, 2)

    @patch.object(check.staging, "create_project")
    def test_import_failure_stops_run(self, stage):
        marker = self.header.replace("VITQRA_EDITOR", "VITQRA_IMPORT_OK")
        for log, code in [(marker, 1), ("", 0), (marker + "\n" + marker, 0),
                          (marker.replace("6000.3.29f1", "6000.0.1f1"), 0)]:
            with patch.object(check, "invoke", return_value=(log, code)) as invoke:
                with self.assertRaisesRegex(ValueError, "Import failed"):
                    check.fresh_project(Path("Unity"), Path("project"), Path("archive"), self.names)
                invoke.assert_called_once()

    @patch.object(check.staging, "create_project")
    def test_inconsistent_target(self, stage):
        with patch.object(check, "invoke", return_value=(
                self.header.replace("VITQRA_EDITOR", "VITQRA_IMPORT_OK"), 0)), \
                patch.object(check, "run", return_value=dict(unity="6000.3.29f1", target="Other")):
            with self.assertRaisesRegex(ValueError, "target changed"):
                check.fresh_project(Path("Unity"), Path("project"), Path("archive"), self.names)


if __name__ == "__main__":
    unittest.main()
