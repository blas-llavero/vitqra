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
                report = check.run(root / "Unity", app, self.names)
                self.assertEqual(len(report["packages-lock.json_sha256"]), 64)
                staged.write_bytes(b"stale")
                with self.assertRaises(ValueError):
                    check.run(root / "Unity", app, self.names)
                process.assert_called_once()


if __name__ == "__main__":
    unittest.main()
