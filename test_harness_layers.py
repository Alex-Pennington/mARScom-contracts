import json
import tempfile
import unittest
from pathlib import Path

from check_harness import load, violations


class HarnessLayers(unittest.TestCase):
    policy = {
        "modules": {"tools/a_leg.py": "STEP", "tools/b_leg.py": "STEP", "tools/page.py": "PAGE",
                    "scripts/menu.sh": "MENU", "web/x.ts": "PAGE"},
        "sources": ["tools/*_leg.py"],
        "layers": {"MENU": {"may": ["STEP"], "change": ["emcon"]}, "STEP": {"may": ["PAGE"]}, "PAGE": {"may": []}},
        "published": [], "free_imports": ["node:"],
        "reach": {"database": {"pattern": r"\bimport sqlite3"}},
        "allowed_external_includes": {},
    }
    classes = {"emcon": "change", "status": "read"}

    def check(self, files, exceptions=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = {"tools/a_leg.py": "import page\n", "tools/b_leg.py": "", "tools/page.py": "",
                    "scripts/menu.sh": "python3 tools/a_leg.py\n", "web/x.ts": "import fs from 'node:fs';\n"}
            for name, text in {**base, **files}.items():
                (root / name).parent.mkdir(exist_ok=True)
                (root / name).write_text(text)
            policy = {**self.policy, "allowed_external_includes": exceptions or {}}
            return list(violations([root], policy, self.classes))

    def test_clean(self):
        self.assertEqual(self.check({}), [])

    def test_departures(self):
        step = ('"""import sqlite3 in a docstring is not a departure."""\n'
                'import b_leg, gale_rx\nimport sqlite3\nask({"cmd": "emcon"}); ask({"cmd": "status"})\n'
                'REMOTE = "import services\\n"\n')
        errors = "\n".join(self.check({"tools/a_leg.py": step, "web/x.ts": "// a comment\nimport a from '../src/testid';\n"}))
        for target in ("tools/b_leg.py", "program:gale_rx", "program:services", "reach:database", "change:emcon",
                       "program:src/testid"):
            self.assertIn("-> " + target, errors)
        self.assertEqual(errors.count("\n"), 5)

    def test_exception_and_ratchet(self):
        allowed = {"tools/a_leg.py": {"tools/b_leg.py": "reason"}}
        self.assertEqual(self.check({"tools/a_leg.py": "import b_leg\n"}, allowed), [])
        self.assertIn("obsolete exception", self.check({}, allowed)[0])

    def test_unregistered_file(self):
        self.assertIn("without a layer: tools/c_leg.py", self.check({"tools/c_leg.py": ""})[0])

    def test_policy(self):
        policy, classes = load()
        self.assertLessEqual(set(policy["modules"].values()), set(policy["layers"]))
        self.assertLessEqual(set(policy["allowed_external_includes"]), set(policy["modules"]))
        for targets in policy["allowed_external_includes"].values():
            self.assertTrue(all(reason.strip() for reason in targets.values()))
        self.assertEqual(classes["activity_counters"], "read")
        self.assertLessEqual(len((Path(__file__).parent / "v1/harness.md").read_text().splitlines()), 113)


if __name__ == "__main__":
    unittest.main()
