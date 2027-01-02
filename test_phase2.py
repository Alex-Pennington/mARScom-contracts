import json
import tempfile
import unittest
from pathlib import Path

from events import event_validator

from check import V, guide, match, ste_guide
from check_layers import violations
from stage import copy_pages


class PhaseTwo(unittest.TestCase):
    def test_event(self):
        validator = event_validator()
        row = dict(version=1, run_id="0"*32, trace_id="1"*32, clock_id="2"*32, attempt=1,
                   monotonic_ns=0, module="SIS", mode=None, event="management_type_1")
        evidence = json.loads((V.parent / "delivery.json").read_text())
        self.assertEqual(set(validator.schema["properties"]["event"]["enum"]), {e["event"] for e in evidence})
        for item in evidence:
            validator.validate(row | {"event": item["event"]})
        for change in [dict(module="unknown"), dict(mode="unlisted"), dict(event="delivered"),
                       dict(attempt=0), dict(monotonic_ns=-1), dict(payload="private")]:
            self.assertFalse(validator.is_valid(row | change))

    def test_layers(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir()
            (src / "core.h").touch()
            leaf = src / "sis.h"
            leaf.touch()
            adapter = Path(tmp) / "sis.py"
            adapter.write_text("import socket")
            policy = dict(modules={"sis.h": "SIS", "core.h": "QUEUE"},
                          allowed_external_includes={}, python_imports={"sis.py": ["socket"]})
            self.assertFalse(list(violations(src, policy)))
            for edge in ['"core.h"', '<core.h>', '"../../other/src/adapter.h"']:
                leaf.write_text(f'# include {edge}')
                self.assertTrue(list(violations(src, policy)))
            leaf.write_text("")
            adapter.write_text("from gale_rx import controller")
            self.assertTrue(list(violations(src, policy)))
            adapter.write_text("")
            (src / "unmapped.cpp").touch()
            self.assertTrue(list(violations(src, policy)))

    def test_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "MAIN.page"
            page.write_text("one")
            before = guide(root)
            page.write_text("two")
            with self.assertRaises(ValueError):
                match(guide(root), before, "edited")
            page.unlink()
            with self.assertRaises(ValueError):
                match(guide(root), before, "removed")

    def test_ste_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pin = root / "guide-ste.sha256"
            trees = [root / "apps", root / "web"]
            for tree in trees:
                tree.mkdir()
            self.assertEqual(ste_guide(pin, trees), 0)
            for tree in trees:
                (tree / "ste").mkdir()
                (tree / "ste/MAIN.page").write_text("card")
            with self.assertRaises(ValueError):
                ste_guide(pin, trees)
            pin.write_text(f"{guide(trees[0] / 'ste')['MAIN.page']}  MAIN.page\n")
            self.assertEqual(ste_guide(pin, trees), 1)
            (trees[1] / "ste/MAIN.page").write_text("other")
            with self.assertRaises(ValueError):
                ste_guide(pin, trees)
            (trees[1] / "ste/MAIN.page").unlink()
            with self.assertRaises(ValueError):
                ste_guide(pin, trees)

    def test_stage_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "source", Path(tmp) / "target"
            (source / "ste").mkdir(parents=True)
            target.mkdir()
            (source / "MAIN.page").write_text("en")
            (source / "ste/MAIN.page").write_text("ste")
            copy_pages(source, target)
            self.assertEqual((target / "ste/MAIN.page").read_text(), "ste")
            (source / "ste/MAIN.page").unlink()
            with self.assertRaises(ValueError):
                copy_pages(source, target)

    def test_api(self):
        api = json.loads((V / "core-api.json").read_text())
        reply = api["commands"]["status"]["reply"]
        self.assertIn("usage", reply["optional"])
        self.assertEqual(reply["fields"]["usage"], "Usage")
        self.assertEqual(api["types"]["Usage"]["fields"]["sources"], "UsageSource[]")
        self.assertEqual(api["types"]["UsageSource"]["fields"]["used"], "number")


if __name__ == "__main__":
    unittest.main()
