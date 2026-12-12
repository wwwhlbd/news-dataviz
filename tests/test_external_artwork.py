"""Regression coverage for placing a verified external catalog icon."""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from loop.build_loop import build_loop
from loop.compose import build_flow, compose_page
from loop.contract import load_layout
from loop.external_artwork import load_external_icon
from loop.layout import LayoutSpec
from loop.render import resolve_image_path
from scripts.build_illustrated_demo import COPY


class TestExternalArtwork(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        self.root = self.dir / "素材 #1"
        self.root.mkdir()
        self.png = self.root / "icon.png"
        Image.new("RGBA", (400, 400), (0, 0, 0, 255)).save(self.png)
        self.digest = sha256(self.png.read_bytes()).hexdigest()
        self.db = self.root / "assets.sqlite3"
        self.art_id = "ext-string-id"
        with closing(sqlite3.connect(self.db)) as con, con:
            con.execute(
                """CREATE TABLE assets (id TEXT PRIMARY KEY, category TEXT, relative_path TEXT,
                   sha256 TEXT, source_collection TEXT, source_url TEXT, source_version TEXT,
                   license_spdx TEXT, license_evidence TEXT)"""
            )
            con.execute(
                "INSERT INTO assets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (self.art_id, "图标", "icon.png", self.digest, "test-icons",
                 "https://example.test/icon", "1", "MIT", "MIT test fixture"),
            )

    def test_compose_preserves_the_layout_contract_and_packs_the_exact_image(self):
        before = self.db.read_bytes()
        result = compose_page(COPY, str(self.dir / "render"), asset_root=self.root,
                              artwork_by_chart={"heat_ratio_top5": self.art_id})
        self.png.unlink()
        layout = load_layout(result.outputs["pagelayout"]).layout
        external = next(img for img in layout.images
                        if img.name == "external_illustration_heat_ratio_top5")
        self.assertIsNone(external.block.asset_id)
        self.assertLessEqual(external.rect[3], LayoutSpec().max_image_height_in / 2 + 1e-6)
        self.assertEqual(
            sha256(Path(resolve_image_path(external.block.path)).read_bytes()).hexdigest(),
            self.digest,
        )
        slide = Presentation(result.outputs["pptx"]).slides[0]
        digests = {sha256(shape.image.blob).hexdigest() for shape in slide.shapes
                   if shape.shape_type == MSO_SHAPE_TYPE.PICTURE}
        self.assertIn(self.digest, digests)
        report = json.loads((self.dir / "render" / "flow.json").read_text(encoding="utf-8"))
        note = next(item for item in report["notes"] if item["kind"] == "external_artwork")
        self.assertEqual(note["asset"]["id"], self.art_id)
        self.assertEqual(note["asset"]["license_spdx"], "MIT")
        self.assertEqual(self.db.read_bytes(), before)

    def test_rejects_missing_id_and_modified_image(self):
        with self.assertRaisesRegex(ValueError, "找不到"):
            load_external_icon(self.root, "absent")
        self.png.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "校验失败"):
            load_external_icon(self.root, self.art_id)

    def test_mirrored_chart_keeps_icons_on_nonzero_data_endpoints(self):
        def point(seq, value):
            return dict(seq=seq, label=f"分项{seq}", value=value, unit="%")

        series = [
            dict(title="左侧", asset_id=self.art_id, points=[point(1, 16), point(2, 0)]),
            dict(title="右侧", asset_id=self.art_id, points=[point(2, 100), point(1, 23)]),
        ]
        result = build_loop(str(self.dir / "mirror"), asset_root=self.root,
                            chart_input=dict(chart_key="mirror", title="双侧占比",
                                             chart_type="mirrored_bar", series=series))
        slide, = Presentation(result["pptx"]).slides
        shapes = {shape.name: shape for shape in slide.shapes}
        self.assertNotIn("left_icon_2", shapes)
        for side, row in (("left", 1), ("right", 1), ("right", 2)):
            bar = shapes[f"{side}_bar_{row}"]
            icon = shapes[f"{side}_icon_{row}"]
            self.assertEqual(icon.shape_type, MSO_SHAPE_TYPE.PICTURE)
            self.assertEqual(sha256(icon.image.blob).hexdigest(), self.digest)
            self.assertLess(icon.top + icon.height, bar.top)
            tip = bar.left + bar.width if side == "left" else bar.left
            self.assertAlmostEqual(icon.left + icon.width / 2, tip, delta=2)

    def test_rejects_artwork_for_an_unmatched_chart(self):
        with self.assertRaisesRegex(ValueError, "unknown_chart"):
            build_flow(COPY, asset_root=self.root, artwork_by_chart={"unknown_chart": self.art_id})
