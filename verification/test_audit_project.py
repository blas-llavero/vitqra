"""Offline fixtures only. No account data, package downloads or device required."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import audit_project as audit

ROOT = Path(__file__).resolve().parents[1]


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.res = self.root / "res"
        shutil.copytree(ROOT / "packaging/android/res", self.res)
        self.manifest = self.root / "AndroidManifest.xml"
        self.manifest.write_text(
            '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
            '<application android:fullBackupContent="@xml/vitqra_backup" '
            'android:dataExtractionRules="@xml/vitqra_extraction"/></manifest>')
        folder = self.root / "Packages"
        folder.mkdir()
        self.direct = folder / "manifest.json"
        self.lock = folder / "packages-lock.json"
        self.direct.write_text('{"dependencies":{"example.a":"1.0.0"}}')
        self.rows = {"example.a": dict(version="1.0.0", source="registry", dependencies={"example.b":"2.0.0"}),
                     "example.b": dict(version="2.0.0", source="builtin", dependencies={})}
        self.save()

    def save(self):
        self.lock.write_text(json.dumps({"dependencies": self.rows}))

    def test_account_binding(self):
        java = ROOT / "UnityStarter/Assets/VITQRA/Android/VitqraChatAccount.java"
        self.assertIn('PREF="' + audit.PREF[:-4] + '"', java.read_text(encoding="utf-8"))
        self.assertTrue(audit.android(self.manifest, self.res))

    def test_each_exclusion_required(self):
        for _, name, _, sections in audit.RULES:
            path = self.res / "xml" / (name + ".xml")
            original = path.read_text()
            for index in range(len(sections)):
                parts = original.split(audit.PREF)
                parts[index] += "wrong"
                path.write_text(audit.PREF.join(parts))
                with self.assertRaises(ValueError):
                    audit.android(self.manifest, self.res)
                path.write_text(original)

    def test_qualified_override(self):
        folder = self.res / "xml-v31"
        folder.mkdir()
        (folder / "vitqra_extraction.xml").write_text("<data-extraction-rules/>")
        with self.assertRaises(ValueError):
            audit.android(self.manifest, self.res)

    def test_wrong_reference(self):
        self.manifest.write_text(self.manifest.read_text().replace("vitqra_backup", "other"))
        with self.assertRaises(ValueError):
            audit.android(self.manifest, self.res)

    def test_inventory(self):
        rows = audit.packages(self.root)["packages"]
        self.assertEqual([p["direct"] for p in rows], [True, False])
        self.assertEqual(rows[0]["dependencies"], ["example.b"])

    def test_sensitive_sources(self):
        self.rows["example.b"].update(source="git", version="https://private@example.invalid",
                                      url="private", hash="private")
        self.save()
        self.assertNotIn("private", json.dumps(audit.packages(self.root)))

    def test_missing_transitive(self):
        del self.rows["example.b"]
        self.save()
        with self.assertRaises(ValueError):
            audit.packages(self.root)

    def test_version_drift(self):
        self.rows["example.a"]["version"] = "1.1.0"
        self.save()
        with self.assertRaises(ValueError):
            audit.packages(self.root)

    def test_duplicate_dependency(self):
        self.direct.write_text('{"dependencies":{"example.a":"1.0.0","example.a":"1.0.0"}}')
        with self.assertRaises(ValueError):
            audit.packages(self.root)


if __name__ == "__main__":
    unittest.main()
