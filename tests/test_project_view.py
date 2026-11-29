import copy
import json
import unittest
from pathlib import Path
from navi_core.project_view import render, validate

class ProjectViewTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).parent / "fixtures/project-view.synthetic.json").read_text(encoding="utf-8"))
        self.allow = ["example/demo-recomp"]

    def test_deterministic_offline(self):
        a = render(self.s, self.allow)
        self.assertEqual(a, render(self.s, self.allow))
        self.assertIn("Unknown", a)
        self.assertIn("not schema, launcher or runtime verification", a)
        self.assertIn("<details>", a)
        self.assertNotIn("<script", a)
        self.assertNotIn("https://github.com/example", a)

    def test_allowlist_and_extra_private_field(self):
        with self.assertRaises(ValueError):
            validate(self.s, [])
        self.s["projects"][0]["private_notes"] = "secret"
        with self.assertRaises(ValueError):
            validate(self.s, self.allow)

    def test_reject_inconsistent_counts(self):
        self.s["projects"][0]["metrics"]["documented_verified"]["value"] = 99
        with self.assertRaises(ValueError):
            validate(self.s, self.allow)

    def test_reject_duplicate_and_bad_revision(self):
        self.s["projects"].append(copy.deepcopy(self.s["projects"][0]))
        with self.assertRaises(ValueError):
            validate(self.s, self.allow)
        self.s["projects"].pop()
        self.s["projects"][0]["launcher_revision"] = "bad"
        with self.assertRaises(ValueError):
            validate(self.s, self.allow)

    def test_reject_injected_repository(self):
        self.s["projects"][0]["repository"] = "example/<script>"
        with self.assertRaises(ValueError):
            render(self.s, ["example/<script>"])

if __name__ == "__main__":
    unittest.main()
