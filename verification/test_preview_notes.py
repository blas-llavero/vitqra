"""Offline localization contract only; the IMGUI interaction needs Unity."""
import json
from pathlib import Path
import re
import unittest


class PreviewNotes(unittest.TestCase):
    def test_unsaved_label_in_each_preview_locale(self):
        root = Path(__file__).resolve().parents[1] / "UnityStarter/Assets/VITQRA/Scripts"
        source = (root / "VitqraStrings.cs").read_text(encoding="utf-8")
        rows = re.findall(r'\{ "([a-z]+)", new\[\] \{ (.*?) \} \}', source)
        labels = {code: json.loads("[" + values + "]")[22] for code, values in rows}
        self.assertEqual(set(labels), set("en es ca zh hi fr de pt ar ja".split()))
        self.assertEqual(labels["en"], "Unsaved changes")
        self.assertEqual(labels["ca"], "Canvis sense desar")
        self.assertTrue(all(label.strip() for label in labels.values()))
        self.assertEqual(len(set(labels.values())), 10)
