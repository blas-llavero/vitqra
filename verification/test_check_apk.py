from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import check_apk


class ApkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.apk = Path(temp.name) / "fixture.apk"
        self.header = b"\x7fELF\x02\x01" + bytes(10) + b"\x03\x00\xb7\x00"
        self.files = dict.fromkeys(["AndroidManifest.xml", "classes.dex", "resources.arsc"], b"x")
        self.files["lib/arm64-v8a/libunity.so"] = self.header
        self.files["lib/arm64-v8a/libil2cpp.so"] = self.header
        self.cert = "ab" * 32
        self.signature = "Signer #1 certificate SHA-256 digest: " + self.cert + "\n"
        self.info = "package: name='com.blasllavero.vitqra' versionCode='1' versionName='fixture'"

    def check(self):
        with zipfile.ZipFile(self.apk, "w") as archive:
            for name, value in self.files.items():
                archive.writestr(name, value)
        with patch.object(check_apk, "run", side_effect=[self.signature, self.info]):
            return check_apk.inspect(self.apk, None, None, self.cert)

    def test_synthetic_layout(self):
        result = self.check()
        self.assertEqual(result["arm64_libraries"], 2)
        self.assertFalse(result["release_approved"])

    def test_missing_il2cpp(self):
        del self.files["lib/arm64-v8a/libil2cpp.so"]
        with self.assertRaises(ValueError):
            self.check()

    def test_mixed_abi(self):
        self.files["lib/x86/libother.so"] = self.header
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_header(self):
        self.files["lib/arm64-v8a/libunity.so"] = b"not an ELF"
        with self.assertRaises(ValueError):
            self.check()

    def test_reject_debug_split_and_wrong_id(self):
        original = self.info
        for info in (original + "\napplication-debuggable", original + " split='base'",
                     original.replace("vitqra", "other")):
            self.info = info
            with self.assertRaises(ValueError):
                self.check()

    def test_wrong_signer(self):
        self.cert = "cd" * 32
        with self.assertRaises(ValueError):
            self.check()
