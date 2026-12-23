import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from zwcad_mechanical_mcp.__main__ import demo
from zwcad_mechanical_mcp.dxf import compare, load
from zwcad_mechanical_mcp.files import EXAMPLES, read
from zwcad_mechanical_mcp.local import catalog, live_summary
from zwcad_mechanical_mcp.review import Frame, Span, dimension_graph, plan, review_frames


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.before = load(EXAMPLES, "before.dxf")
        self.after = load(EXAMPLES, "after.dxf")

    def test_demo(self):
        result = demo()
        self.assertEqual(result["before"]["span"], "missing")
        self.assertEqual(result["after"]["span"], "direct")
        self.assertEqual(result["after"]["issues"], [])

    def test_inventory(self):
        self.assertEqual(self.before.objects["A2"]["parameters"], [{"slot": 5, "value": "Ra 1.6"}])
        self.assertEqual(self.before.objects["A1"]["letter"], "A")
        self.assertEqual(self.before.objects["D3"]["axis"], "y")
        self.assertEqual(self.before.inventory("line", 2, 1)["objects"][0]["handle"], "13")
        self.assertEqual(self.before.warnings, [])
        self.assertEqual(compare(self.after, self.before)["changes"][0]["change"], "removed")

    def test_chain_needs_permission(self):
        req = Span(axis="x", start=40, end=0)
        result = dimension_graph(self.after, [req])["results"][0]
        self.assertEqual(result["status"], "derived")
        self.assertEqual(result["handles"], ["D2", "D4"])
        self.assertFalse(result["covered"])
        req.allow_chain = True
        self.assertEqual(dimension_graph(self.after, [req])["uncovered"], 0)

    def test_view_layer_and_mismatches(self):
        req = Span(axis="x", start=0, end=32)
        for k, value in [("layer", "OTHER"), ("text", "32"), ("hidden", True),
                         ("measurement", 31), ("measurement", None)]:
            req.layer = "ANNOTATIONS"
            drawing = load(EXAMPLES, "after.dxf")
            drawing.objects["D4"][k] = value
            self.assertEqual(dimension_graph(drawing, [req])["uncovered"], 1)
        req.view = ((0, 15), (120, 90))
        self.assertEqual(dimension_graph(self.after, [req])["uncovered"], 1)

    def test_frame_rule(self):
        rule = Frame(handle="f1", code=2, value="0.02", datums=["B", "A"],
                     target=((10, 0), (20, 0)), inward=(0, -1))
        issues = review_frames(self.before, [rule, Frame(handle="F2")])["issues"]
        self.assertEqual({e["issue"] for e in issues}, {
            "mismatch_value", "mismatch_code", "mismatch_datums",
            "off_target", "wrong_direction", "frame_missing"
        })
        with self.assertRaises(ValueError):
            review_frames(self.before, [rule, rule])
        self.after.objects["A1"]["hidden"] = True
        self.assertEqual(review_frames(self.after, [])["issues"][0]["issue"], "unresolved_datum")

    def test_plan_rejects_reversal(self):
        with self.assertRaises(ValueError):
            plan((5, 6), (0, -1), (8, 4))
        with self.assertRaises(ValueError):
            plan((5, 6), (0, 0), (8, 4))
        candidate = plan((56, 20), (0, -1), (92, 28))
        self.assertEqual([list(p) for p in candidate["points"]], self.after.objects["F1"]["leaders"][0])

    def test_invalid_files_and_paper_space(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            dxf = root / "test.dxf"
            text = (EXAMPLES / "before.dxf").read_text(encoding="utf-8")
            for bad in [text.replace("EOF", ""), text.replace("A1", "F1"),
                        text + "0\nENDSEC\n", "0\n\x00\n", "0\nEOF\n"]:
                dxf.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load(root, dxf.name)
            dxf.write_text(text.replace("D3\n", "D3\n67\n1\n"), encoding="utf-8")
            self.assertNotIn("D3", load(root, dxf.name).objects)
            dxf.write_text(text.replace("ZwmLeader\n70\n3", "ZwmLeader\n70\n12"), encoding="utf-8")
            self.assertEqual(load(root, dxf.name).warnings[0]["issue"], "unsupported_schema")

    def test_workspace(self):
        for name in ["../demo.dxf", "x/../demo.dxf", ".private/a.dxf", "file.dwg", "file:stream.dxf",
                     "//host/file.dxf", "C:/file.dxf", "/file.dxf", "NUL.dxf", r"..\file.dxf"]:
            with self.assertRaises(ValueError):
                read(EXAMPLES, name, {".dxf"})

    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            try:
                (root / "link.dxf").symlink_to(EXAMPLES / "before.dxf")
            except OSError:
                self.skipTest("No symlink privileges")
            with self.assertRaises(ValueError):
                load(root, "link.dxf")

    def test_alias_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "aliases.pgp").write_text("P, *PROFILE\nP, *PRINT\n", encoding="utf-8")
            hit = catalog(root, ["aliases.pgp"], "profile", 10)
            self.assertTrue(hit["entries"][0]["conflict"])

    def test_live_guard_and_limit(self):
        file = EXAMPLES / "after.dxf"
        doc = SimpleNamespace(FullName=str(file), Path=str(file.parent))
        with self.assertRaises(ValueError):
            live_summary(doc, EXAMPLES / "before.dxf", 10)
        doc.ModelSpace = SimpleNamespace(Count=15, Item=lambda i: SimpleNamespace(ObjectName="Example"))
        self.assertEqual(live_summary(doc, file, 4), {
            "sampled": 4, "total": 15, "truncated": True, "types": {"Example": 4}
        })
