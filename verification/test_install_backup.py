import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import audit_project as audit
from install_backup import TEMPLATES, install


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        main = self.root / "launcher/src/main"
        main.mkdir(parents=True)
        self.file = main / "AndroidManifest.xml"
        self.res = main / "res"
        self.source = ('<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
                       '<!-- à -->\r\n<application android:label="Sample"><activity '
                       'android:name="Main"/></application></manifest>')
        self.file.write_bytes(self.source.encode())

    def test_round_trip(self):
        install(self.root)
        first = self.file.read_bytes()
        self.assertIn('<!-- à -->\r\n'.encode(), first)
        self.assertIn(b'<activity android:name="Main"/>', first)
        self.assertTrue(audit.android(self.file, self.res))
        install(self.root)
        self.assertEqual(self.file.read_bytes(), first)

    def test_preserve_other_policy(self):
        for attr in ("backupAgent", "fullBackupContent", "dataExtractionRules"):
            before = self.source.replace("android:label", "android:" + attr).encode()
            self.file.write_bytes(before)
            with self.assertRaises(ValueError):
                install(self.root)
            self.assertEqual(before, self.file.read_bytes())
            self.assertFalse(self.res.exists())

    def test_invalid_variant_rolls_back(self):
        variant = self.res / "xml-v31/vitqra_backup.xml"
        variant.parent.mkdir(parents=True)
        variant.write_text("<full-backup-content/>")
        with self.assertRaises(ValueError):
            install(self.root)
        self.assertEqual(self.file.read_bytes(), self.source.encode())
        self.assertFalse(list((self.res / "xml").glob("*.xml")))
        self.assertTrue(variant.exists())

    def test_keep_existing_exclusions(self):
        policy = self.res / "xml/vitqra_backup.xml"
        policy.parent.mkdir(parents=True)
        before = ('<full-backup-content><exclude domain="file" path="other"/>'
                  f'<exclude domain="sharedpref" path="{audit.PREF}"/></full-backup-content>')
        policy.write_text(before)
        install(self.root)
        self.assertEqual(before, policy.read_text())

    def test_missing_namespace(self):
        self.file.write_text("<manifest><application/></manifest>")
        with self.assertRaises(ET.ParseError):
            install(self.root)
        self.assertFalse(list(self.res.rglob("*.xml")))

    def test_linked_variant_directory(self):
        variant = self.res / "xml-v31"
        self.res.mkdir()
        variant.symlink_to(TEMPLATES, target_is_directory=True)
        self.check_link_rejected()

    def test_linked_variant_file(self):
        variant = self.res / "xml-v31/vitqra_extraction.xml"
        variant.parent.mkdir(parents=True)
        variant.symlink_to(TEMPLATES / variant.name)
        self.check_link_rejected()

    def check_link_rejected(self):
        with self.assertRaisesRegex(ValueError, "link"):
            install(self.root)
        self.assertEqual(self.file.read_bytes(), self.source.encode())
        self.assertFalse(list((self.res / "xml").glob("*.xml")))
