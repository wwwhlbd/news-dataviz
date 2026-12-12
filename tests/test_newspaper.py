import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

from loop.build_loop import build_loop
from loop.data_source import DB_PATH, load_points
from loop.newspaper import _with_artwork, prepare_newspaper, validate_newspaper
from loop.palette import spec_scale
from loop.solve import SolveError


def points(values, unit):
    return [dict(seq=i, label=f"分项{i}", value=value, unit=unit)
            for i, value in enumerate(values, 1)]


class NewspaperTests(unittest.TestCase):
    def test_partial_top_five_uses_original_percentages(self):
        title, rows = load_points(DB_PATH, "heat_share_prov")
        spec = prepare_newspaper("heat_share_prov", title, rows, coverage="partial")
        self.assertEqual(spec.layout["template"], "bar")
        self.assertEqual(spec.scale.domain, [0, 1])
        elements = {element.id: element for element in spec.elements}
        self.assertEqual(elements["value_1"].text, "9%")
        self.assertAlmostEqual(elements["bar_1"].w_in / spec.scale.h_in, .09)
        validate_newspaper(spec)
        elements["bar_1"].w_in = .09 / .31 * spec.scale.h_in
        with self.assertRaisesRegex(ValueError, "Data mark"):
            validate_newspaper(spec)

    def test_bounds_and_mixed_units_preserve_original_text(self):
        title, rows = load_points(DB_PATH, "hn_heat_ratio")
        spec = prepare_newspaper("hn_heat_ratio", title, rows)
        self.assertEqual(spec.layout["template"], "table")
        text = {element.id: element.text for element in spec.elements if element.type == "text"}
        self.assertEqual(text["value_1"], "超10倍")
        self.assertEqual(text["value_2"], "266%")
        self.assertTrue(all(element.role != "bar" for element in spec.elements))
        validate_newspaper(spec)

    def test_signed_values_encode_direction_and_length(self):
        spec = prepare_newspaper("test", "带符号数据", points([712, 0, -8, -877], "指数"))
        elements = {element.id: element for element in spec.elements}
        zero = elements["grid_2"].x_in
        self.assertAlmostEqual(elements["bar_1"].x_in, zero)
        self.assertNotIn("bar_2", elements)
        for seq in (3, 4):
            self.assertAlmostEqual(elements[f"bar_{seq}"].x_in + elements[f"bar_{seq}"].w_in, zero)
        self.assertAlmostEqual(elements["bar_4"].w_in / elements["bar_3"].w_in, 877 / 8)
        validate_newspaper(spec)

    def test_complete_six_category_switches_template(self):
        spec = prepare_newspaper("test", "六项完整构成",
                                 points([25, 20, 20, 15, 10, 10], "%"), coverage="complete")
        self.assertEqual(spec.layout["template"], "bar")
        self.assertEqual(len([element for element in spec.elements if element.role == "bar"]), 6)
        validate_newspaper(spec)

    def test_shared_maximum_and_readback(self):
        first = prepare_newspaper("first", "第一组", points([118, 80], "%"), fixed_scale_max=3)
        second = prepare_newspaper("second", "第二组", points([142, 80], "%"), fixed_scale_max=3)
        first_bars = [element.h_in for element in first.elements if element.role == "liquid"]
        second_bars = [element.h_in for element in second.elements if element.role == "liquid"]
        self.assertEqual(first.scale.factor, second.scale.factor)
        self.assertAlmostEqual(first_bars[1], second_bars[1])
        self.assertGreater(second_bars[0], first_bars[0])
        with self.assertRaises(SolveError):
            prepare_newspaper("bad", "量程不足", points([118, 80], "%"), fixed_scale_max=1)

    def test_existing_age_chart_uses_correct_native_arc_from_entry_point(self):
        before = hashlib.sha256(Path(DB_PATH).read_bytes()).digest()
        with TemporaryDirectory() as temporary:
            result = build_loop(temporary, chart_key="dehum_age")
            sectors = [element for element in result["spec"].elements if element.role == "sector"]
            slide = Presentation(result["pptx"]).slides[0]
            shapes = {shape.name: shape for shape in slide.shapes}
            self.assertEqual(shapes["title"].text_frame.auto_size, MSO_AUTO_SIZE.NONE)
            self.assertEqual(result["spec"].layout["template"], "semicircle")
            self.assertEqual(len(sectors), 5)
            for sector in sectors:
                preset = shapes[sector.id]._element.spPr.find(qn("a:prstGeom"))
                encoded = [item.get("fmla") for item in preset.find(qn("a:avLst"))]
                angles = (sector.geometry["start_angle"], sector.geometry["end_angle"])
                expected = [f"val {round(angle * 60_000) % 21_600_000}" for angle in angles]
                self.assertEqual(encoded, expected)
        self.assertEqual(before, hashlib.sha256(Path(DB_PATH).read_bytes()).digest())

    def test_source_text_must_agree_with_geometry(self):
        rows = points([26.6], "%")
        rows[0]["display"] = "266%"
        with self.assertRaisesRegex(ValueError, "label and plotted value differ"):
            prepare_newspaper("mismatch", "数值不符", rows)
        rows[0]["display"] = "26.60％"
        spec = prepare_newspaper("exact", "保留原版小数位", rows)
        self.assertEqual(next(el.text for el in spec.elements if el.id == "value_1"), "26.60％")

    def test_cumulative_columns_and_complete_ring(self):
        columns = prepare_newspaper("columns", "累计贸易额",
                                    points([13.7, 18.7, 23.8], "万亿元"),
                                    coverage="series", chart_type="column")
        validate_newspaper(columns)
        column = next(el for el in columns.elements if el.id == "column_1")
        self.assertAlmostEqual(column.h_in / columns.scale.factor, 13.7)
        ring = prepare_newspaper("ring", "年龄构成",
                                 points([34.2, 25.3, 16.5, 13.4, 10.6], "%"),
                                 coverage="complete", chart_type="ring")
        validate_newspaper(ring)
        self.assertAlmostEqual(sum(el.geometry["theta"] for el in ring.elements
                                   if el.role == "sector"), 360)
        with self.assertRaisesRegex(ValueError, "covering 100%"):
            prepare_newspaper("partial", "前五", points([16, 10], "%"),
                              coverage="partial", chart_type="ring")

    def test_absolute_units_are_visible_in_exported_bars_and_columns(self):
        for kind, unit in (("bar", "亿G"), ("column", "亿元")):
            with self.subTest(kind=kind), TemporaryDirectory() as folder:
                rows = points([14701.1, 15806.0], unit)
                rows[1]["display"] = "15806.0"
                payload = dict(chart_key="units", title="电信业务", points=rows,
                               coverage="series", chart_type=kind)
                result = build_loop(folder, chart_input=payload)
                slide, = Presentation(result["pptx"]).slides
                shapes = {shape.name: shape for shape in slide.shapes}
                self.assertIn(unit, shapes["scale_note"].text)
                self.assertEqual(shapes["value_2"].text, "15806.0")

    def test_column_values_avoid_gridlines_in_both_directions(self):
        rows = points([7.4, 5.1, 0, -5.1, -8], "%")
        spec = prepare_newspaper("test", "实测边界值", rows, chart_type="column")
        marks = {element.id: element for element in spec.elements}
        validate_newspaper(spec)
        for seq in (1, 2, 4, 5):
            column, label = marks[f"column_{seq}"], marks[f"value_{seq}"]
            if rows[seq - 1]["value"] > 0:
                self.assertLess(label.y_in + label.h_in, column.y_in)
            else:
                self.assertGreater(label.y_in, column.y_in + column.h_in)
        marks["value_1"].y_in = marks["grid_4"].y_in
        with self.assertRaisesRegex(ValueError, "overlaps a gridline"):
            validate_newspaper(spec)

    def test_mirrored_bars_keep_common_scale_and_match_categories_by_name(self):
        left = points([16, 30, 0], "%")
        right = [{**row, "seq": i} for i, row in enumerate(reversed(points([23, 34, 100], "%")), 1)]
        series = [dict(title="左组成交量占比", points=left), dict(title="右组成交额占比", points=right)]
        with TemporaryDirectory() as folder:
            payload = dict(chart_key="mirrored", title="年龄占比", chart_type="mirrored_bar", series=series)
            result = build_loop(folder, chart_input=payload)
            spec = result["spec"]
            slide, = Presentation(result["pptx"]).slides
            shapes = {shape.name: shape for shape in slide.shapes}
            self.assertEqual(spec.scale.domain, [0, 1])
            self.assertEqual(shapes["right_value_1"].text, "23%")
            self.assertAlmostEqual(shapes["right_bar_1"].width / 914400 / spec.scale.factor, .23, places=5)
            self.assertAlmostEqual(shapes["left_bar_1"].width / 914400 / spec.scale.factor, .16, places=5)
            self.assertLess(shapes["left_bar_1"].left, shapes["right_bar_1"].left)
            self.assertEqual(shapes["right_value_3"].text, "100%")
            self.assertNotIn("left_bar_3", shapes)

    def test_mirrored_series_reject_different_categories_and_nonpercent_points(self):
        left = dict(title="左侧", points=points([16, 30], "%"))
        cases = (
            (points([34, 100], "万元"), "exact percentages"),
            (points([34, 101], "%"), "exact percentages"),
            (points([34], "%"), "identical category labels"),
        )
        for rows, expected in cases:
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(ValueError, expected):
                    prepare_newspaper("bad", "年龄占比", None, chart_type="mirrored_bar",
                                      series=[left, dict(title="右侧", points=rows)])

    def test_decorative_artwork_preserves_chart_font_scale(self):
        spec = prepare_newspaper("columns", "累计贸易额", points([13.7, 18.7], "万亿元"),
                                 coverage="series", chart_type="column")
        with TemporaryDirectory() as folder:
            image = Path(folder) / "icon.png"
            Image.new("RGBA", (24, 24)).save(image)
            art = {"path": str(image), "source_collection": "tabler-icons", "name": "ship"}
            enriched = _with_artwork(spec, art)
        self.assertEqual(spec_scale(enriched), spec_scale(spec))
        self.assertEqual(enriched.elements[:-2], spec.elements)


if __name__ == "__main__":
    unittest.main()
