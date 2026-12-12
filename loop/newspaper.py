"""Prepare source-faithful newspaper figures using the existing PNG/PPTX renderers."""

from dataclasses import replace
import json
import math
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from loop import palette
from loop.external_artwork import load_external_icon, package_external_icon
from loop.models import ElementSpec, PageSpec, Scale
from loop.scaffold import GOAL_STUB, build_pagespec
from loop.selector import _semicircle_max_slices
from loop.solve import validate_spec


_PERCENT = {"环比", "占比", "fraction"}
_SHARES = {"complete", "partial", "unknown"}
_COMPLETE_DB_CHARTS = {"dehum_age", "heat_age"}
_DISPLAY_NUMBER = re.compile(r"[+\-−]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:[eE][+\-]?\d+)?")


def db_coverage(chart_key, points):
    if all(point["unit"] == "占比" for point in points):
        return "complete" if chart_key in _COMPLETE_DB_CHARTS else "partial"
    return "comparison"


def _number(value):
    return f"{value:.12g}"


def _check_display(display, value, unit, relation, seq, *, shared_percent=False):
    original = display.strip()
    prefix = "超" if relation == "lower_bound" else ""
    suffix = "%" if unit in _PERCENT else unit
    if prefix and original.startswith(prefix):
        original = original.removeprefix(prefix).strip()
    elif prefix:
        raise ValueError(f"Source label lacks its lower-bound qualifier for seq {seq}")
    original = original.replace("％", "%").replace("，", ",")
    if original.endswith(suffix):
        original = original.removesuffix(suffix).strip()
    elif (unit in _PERCENT and not shared_percent) or unit == "倍":
        raise ValueError(f"Source label lacks its unit for seq {seq}")
    if not _DISPLAY_NUMBER.fullmatch(original):
        raise ValueError(f"Invalid source number for seq {seq}")
    number = float(original.replace("−", "-").replace(",", ""))
    expected = value * 100 if unit in _PERCENT else value
    if not math.isclose(number, expected, rel_tol=1e-10, abs_tol=1e-10):
        raise ValueError(f"Source label and plotted value differ for seq {seq}")


def _input_points(rows, *, shared_percent=False, keep_series=False):
    if not rows:
        raise ValueError("Provide at least one chart point")
    points = []
    seen = set()
    for original in rows:
        point = original.copy()
        seq, label, value, unit = (point[key] for key in ("seq", "label", "value", "unit"))
        if type(seq) is not int or seq <= 0 or seq in seen:
            raise ValueError(f"Each chart point needs a unique positive seq: {seq}")
        seen.add(seq)
        if not isinstance(label, str) or not label.strip() or not isinstance(unit, str) or not unit.strip():
            raise ValueError(f"Missing category or unit for seq {seq}")
        if type(value) not in (float, int) or not math.isfinite(value):
            raise ValueError(f"Invalid numeric value for seq {seq}")
        if unit in {"%", "％"}:
            value, unit = value / 100, "fraction"
        relation = point.get("relation", "lower_bound" if unit == "倍(超)" else "exact")
        if relation not in {"exact", "lower_bound"} or unit == "倍(超)" and relation != "lower_bound":
            raise ValueError(f"Invalid value relation for seq {seq}")
        if unit == "倍(超)":
            unit = "倍"
        display = (f"{_number(value * 100)}%" if unit in _PERCENT
                   else _number(value) + ("" if unit == "指数" else unit))
        if relation == "lower_bound":
            display = "超" + display
        display = point.get("display", display)
        if not isinstance(display, str) or not display.strip():
            raise ValueError(f"Invalid original label for seq {seq}")
        _check_display(display, value, unit, relation, seq, shared_percent=shared_percent)
        points.append(dict(seq=seq, label=label, value=value, unit=unit,
                           relation=relation, display=display))
        if keep_series:
            points[-1]["series"] = point.get("series", "")
    return sorted(points, key=lambda point: point["seq"])


def _text(element_id, role, value, x, y, w, h, align="left", binding=None):
    return ElementSpec(element_id, "text", role, x, y, w, h, text=value,
                       binding=binding, geometry={"align": align})


def _rect(element_id, role, x, y, w, h, color, binding=None):
    return ElementSpec(element_id, "rect", role, x, y, w, h, fill=color, binding=binding)


def _unit_note(note, points):
    units = {point["unit"] for point in points}
    if len(units) == 1 and not units <= _PERCENT:
        return f"{note} 单位：{points[0]['unit']}。"
    return note


def _linear_or_table(key, title, points, kind, coverage, reason, percent, *, growth=False):
    width = 10.0
    plot_x, plot_width = 3.2, 5.35
    top, pitch = 1.68, 0.43
    plot_end = top + len(points) * pitch
    dark, light = palette.color("text"), "DCE3E9"
    items = [
        _rect("title_band", "title_band", 0.35, 0.31, 9.30, 0.66, "EBF0F4"),
        _text("title", "title", title, 0.52, 0.36, 8.98, 0.53),
        _text("scale_note", "scale_note", _unit_note(reason, points), 0.52, 1.05, 8.98, 0.36),
    ]
    scale = Scale(v_max=0, h_in=0, unit="")
    if kind == "table":
        items += [
            _text("category_heading", "label", "分项", 0.52, 1.42, 5.0, 0.25),
            _text("value_heading", "label", "原版数值", 6.88, 1.42, 2.6, 0.25, "right"),
        ]
    else:
        if coverage in _SHARES:
            lower, upper = 0.0, 1.0
            ticks = [i / 4 for i in range(5)]
        else:
            biggest = max(abs(point["value"]) for point in points)
            if biggest:
                step = 10 ** math.floor(math.log10(biggest))
                limit = math.ceil(biggest / step) * step
            else:
                limit = 1.0
            lower, upper = (-limit if any(point["value"] < 0 for point in points) else 0), limit
            ticks = [lower + (upper - lower) * i / 4 for i in range(5)]
        factor = plot_width / (upper - lower)
        zero = plot_x - lower * factor
        scale = Scale(v_max=upper, h_in=plot_width, unit="fraction" if growth and percent else points[0]["unit"],
                      factor=factor, domain=[lower, upper])
        for i, tick in enumerate(ticks):
            x_tick = zero + tick * factor
            is_zero = tick == 0
            items.append(_rect(f"grid_{i}", "axis", x_tick, top, 0.018 if is_zero else 0.009,
                               plot_end - top, dark if is_zero else light))
            display_tick = _number(tick * 100) + "%" if percent else _number(tick)
            items.append(_text(f"tick_{i}", "scale_note", display_tick, x_tick - 0.34,
                               plot_end + 0.02, 0.68, 0.29, "center"))
    for i, point in enumerate(points):
        seq, value = point["seq"], point["value"]
        y = top + i * pitch
        items.append(_text(f"label_{seq}", "label", point["label"], 0.52, y + 0.045,
                           5.9 if kind == "table" else 2.60, 0.34))
        items.append(_text(f"value_{seq}", "value", point["display"],
                           6.88 if kind == "table" else 8.70, y + 0.045,
                           2.60 if kind == "table" else 0.79, 0.34, "right", point))
        if kind == "table":
            items.append(_rect(f"row_rule_{seq}", "row_rule", 0.52, y + pitch,
                               8.96, 0.009, light))
        elif value:
            endpoint = zero + value * scale.factor
            items.append(_rect(f"bar_{seq}", "bar", min(zero, endpoint), y + 0.095,
                               abs(endpoint - zero), 0.24,
                               "BA6852" if value < 0 else "46778B", point))
        if growth and point["relation"] == "lower_bound":
            endpoint = zero + value * scale.factor
            for edge, rising in enumerate((False, True), 1):
                top_edge = y + (.155 if not rising else .215)
                items.append(ElementSpec(f"bound_{seq}_{edge}", "line", "lower_bound", endpoint, top_edge,
                                         .115, .060, fill="2B5566", binding=point,
                                         geometry=dict(rising=rising, weight_pt=1.5)))
    return PageSpec(width, plot_end + (0.40 if kind == "table" else 0.54), key, title,
                    scale, items, layout={"template": kind})


def _legacy_chart(key, title, points, kind, percent, fixed_scale_max):
    goal = dict(GOAL_STUB, chart_key=key, chart_type=kind)
    parameters = {"fixed_scale_max": fixed_scale_max} if fixed_scale_max is not None else None
    spec = build_pagespec(points, title, goal=goal, frame=True, param_overrides=parameters)
    lookup = {point["seq"]: point for point in points}
    sectors = {element.binding["seq"]: element for element in spec.elements
               if element.role == "sector"}
    swatches = []
    for element in spec.elements:
        if element.role == "scale_note":
            if kind == "semicircle":
                center_seq = int(spec.layout["param_overrides"].get("center_slice_id", points[0]["seq"]))
                center = lookup.get(center_seq, points[0])
                element.text = f"扇角对应原版占比，圆心标出{center['label']}一组。"
            else:
                unit = points[0]["unit"]
                tick = _number(spec.scale.v_max * 100) + "%" if percent else _number(spec.scale.v_max)
                if not percent and unit != "指数":
                    tick += unit
                element.text = f"液柱高度对应数值，满量程 {tick}。"
        if element.role in {"legend", "value"}:
            seq = element.binding["seq"]
            point = lookup[seq]
            element.text = point["display"]
            if element.role == "legend":
                element.text = f"{point['label']}  {point['display']}"
                swatches.append(_rect(f"legend_swatch_{seq}", "legend_swatch",
                                      element.x_in + 0.15, element.y_in + (element.h_in - 0.14) / 2,
                                      0.14, 0.14, sectors[seq].fill))
    validate_spec(spec)
    for element in spec.elements:
        if element.role == "legend":
            element.x_in += 0.44
            element.w_in -= 0.44
            element.geometry = {**(element.geometry or {}), "align": "left"}
    spec.elements.extend(swatches)
    return spec


def _column_label_top(endpoint, value, grid_rows):
    height, gap = 0.28, 0.035
    above = value >= 0
    y = endpoint - height - gap if above else endpoint + gap
    for line in sorted(grid_rows, reverse=above):
        if y < line + 0.012 + gap and y + height > line - gap:
            y = line - gap - height if above else line + 0.012 + gap
    return y


def _category_series_grid(points):
    """Recover the category and series columns from the newspaper input labels."""
    groups = {}
    series = {}
    for point in points:
        category, separator, name = point["label"].partition(" · ")
        if not separator or not category.strip() or not name.strip() or " · " in name:
            return None
        group = groups.setdefault(category, {})
        if name in group:
            return None
        group[name] = point
        series.setdefault(name, None)
    if len(groups) < 2 or not 2 <= len(series) <= len(palette.SECTOR_ROLES):
        return None
    if any(group.keys() != series.keys() for group in groups.values()):
        return None
    return groups, list(series)


def _column_chart(key, title, points, percent, grouping=None):
    width, height = 10.0, 5.4
    left, plot_width, top, plot_height = 1.35, 8.12, 1.83, 2.69
    if grouping:
        groups, series = grouping
        colors = palette.sector_colors(len(series))
        value_chars = max(len(point["display"]) for point in points)
        category_chars = max(map(len, groups))
        legend_chars = max(map(len, series))
        cell_width = max(0.70, 0.12 * value_chars + 0.14)
        group_width = max(0.16 * category_chars + 0.30, cell_width * len(series) + 0.30)
        legend_width = max(1.12, 0.13 * legend_chars + 0.50)
        plot_width = max(plot_width, len(groups) * group_width, len(series) * legend_width)
        width = left + plot_width + 0.53
        top, height = 2.05, 5.70
    values = [point["value"] for point in points]
    extreme = max(map(abs, values)) or 1
    step = 10 ** math.floor(math.log10(extreme))
    upper = math.ceil(extreme / step) * step
    lower = -upper if min(values) < 0 else 0
    factor = plot_height / (upper - lower)
    zero = top + upper * factor
    note = "柱高按统一刻度绘制，负值从零轴向下。"
    items = [
        _text("title", "title", title, 0.52, 0.36, 8.98, 0.53),
        _text("scale_note", "scale_note", _unit_note(note, points), 0.52, 1.05, 8.98, 0.36),
    ]
    if grouping:
        for index, (name, color) in enumerate(zip(series, colors), 1):
            x = left + (index - 1) * legend_width
            items.append(_rect(f"series_swatch_{index}", "legend_swatch", x, 1.48, 0.15, 0.15, color))
            items.append(_text(f"series_name_{index}", "legend", name, x + 0.22, 1.43,
                               legend_width - 0.27, 0.25))
    grid_rows = []
    for i in range(5):
        tick = lower + (upper - lower) * i / 4
        y = zero - tick * factor
        grid_rows.append(y)
        items.append(_rect(f"grid_{i}", "axis", left, y, plot_width, 0.012,
                           palette.color("text" if tick == 0 else "neutral_light")))
        label = _number(tick * 100) + "%" if percent else _number(tick)
        items.append(_text(f"tick_{i}", "scale_note", label, 0.22, y - 0.13, 0.98, 0.26, "right"))
    if grouping:
        group_slot = plot_width / len(groups)
        slot = (group_slot - 0.30) / len(series)
        positions = []
        for i, (category, group) in enumerate(groups.items(), 1):
            x = left + (i - 1) * group_slot
            items.append(_text(f"group_label_{i}", "label", category, x, 5.13,
                               group_slot, 0.32, "center"))
            positions.extend((group[name], x + 0.15 + j * slot, colors[j])
                             for j, name in enumerate(series))
    else:
        slot = plot_width / len(points)
        positions = [(point, left + slot * i, palette.color("secondary" if point["value"] < 0 else "primary"))
                     for i, point in enumerate(points)]
    for point, x, color in positions:
        seq, value = point["seq"], point["value"]
        endpoint = zero - value * factor
        if value:
            items.append(_rect(f"column_{seq}", "bar", x + slot * 0.24,
                               min(zero, endpoint), slot * 0.52, abs(value) * factor, color, point))
        label_y = _column_label_top(endpoint, value, grid_rows)
        items.append(_text(f"value_{seq}", "value", point["display"], x, label_y,
                           slot, 0.28, "center", point))
        if not grouping:
            items.append(_text(f"label_{seq}", "label", point["label"], x, 4.93,
                               slot, 0.31, "center"))
    scale = Scale(upper, plot_height, points[0]["unit"], factor=factor, domain=[lower, upper])
    template = "grouped_column" if grouping else "column"
    return PageSpec(width, height, key, title, scale, items, layout={"template": template}), note


def _line_ticks(values):
    minimum, maximum = min(values), max(values)
    span = maximum - minimum
    padding = span * 0.10 if span else (abs(maximum) or 1) * 0.10
    lower = 0 if maximum > 0 and 0 <= minimum <= span else minimum - padding
    upper = 0 if minimum < 0 and -span <= maximum <= 0 else maximum + padding
    rough_step = (upper - lower) / 5
    if not math.isfinite(rough_step) or rough_step <= 0:
        raise ValueError("Line chart values do not fit a finite numeric scale")
    magnitude = 10.0 ** math.floor(math.log10(rough_step))
    if not magnitude:
        raise ValueError("Line chart scale underflows")
    step = next((multiplier * magnitude for multiplier in (1, 2, 2.5, 5)
                 if multiplier >= rough_step / magnitude), 10 * magnitude)
    first, last = math.floor(lower / step), math.ceil(upper / step)
    return [index * step for index in range(first, last + 1)]


def _line_text_width(label):
    return sum(0.086 if character.isascii() else 0.155 for character in label)


def _line_label_top(i, positions, display, slot, grid, minimum, maximum, *, marker_radius=0):
    height, gap = 0.28, 0.07 + marker_radius
    y = positions[i][1]
    fraction = min(0.49, (_line_text_width(display) / 2 + 0.05) / slot)
    neighbors = positions[max(0, i - 1):i] + positions[i + 1:i + 2]
    stroke = [y] + [y + (neighbor_y - y) * fraction for _, neighbor_y in neighbors]
    above, below = min(stroke) - gap - height, max(stroke) + gap
    for level in reversed(grid):
        if above < level + 0.025 and above + height > level - 0.025:
            above = level - 0.025 - height
    for level in grid:
        if below < level + 0.025 and below + height > level - 0.025:
            below = level + 0.025
    fitting = [top for top in (above, below) if minimum <= top and top + height <= maximum]
    if marker_radius and above in fitting:
        return above
    return min(fitting or (above, below), key=lambda top: abs(top + height / 2 - y))


def _line_steel_coil(point,x,y):
    seq=point["seq"]
    width,height=.48,.32
    x0,y0=x-width/2,y-height/2
    top=[(.5+.5*math.cos(a),.29+.29*math.sin(a))
         for a in (math.pi*i/18 for i in range(18,37))]
    bottom=[(.5+.5*math.cos(a),.71+.29*math.sin(a))
            for a in (math.pi*i/18 for i in range(19))]
    yield ElementSpec(f"steel_coil_{seq}","polygon","series_point",x0,y0,width,height,
                      fill="3D5055",binding=point,geometry={"vertices":top+bottom})
    for j,level in enumerate((.29,.43,.57)):
        front=[(.5-.46*math.cos(a),level+.27*math.sin(a))
               for a in (math.pi*i/18 for i in range(19))]
        lower=[(a,b+.038) for a,b in reversed(front)]
        yield ElementSpec(f"coil_wrap_{seq}_{j}","polygon","series_point",x0,y0,width,height,
                          fill="C3CDCB",binding=point,geometry={"vertices":front+lower})
    for j,(scale,color) in enumerate(((1,"AEBBBA"),(.83,"445B60"),(.67,"C3CBCA"),
                                     (.55,"566C70"),(.42,"273C43"))):
        w,h=width*scale,.176*scale
        yield ElementSpec(f"coil_face_{seq}_{j}","ellipse","series_point",x-w/2,y0+.103-h/2,
                          w,h,fill=color,binding=point)


def _line_chart(key, title, points, percent, marker=None):
    if len(points) < 2 or len({point["label"] for point in points}) != len(points):
        raise ValueError("A line chart needs at least two distinct ordered periods")
    ticks = _line_ticks([point["value"] for point in points])
    lower, upper = ticks[0], ticks[-1]
    tick_labels = [_number(tick * 100) + "%" if percent else _number(tick) for tick in ticks]
    top=1.91 if marker else 1.70
    left,plot_height=max(1.15,0.42+0.087*max(map(len,tick_labels))),2.95
    longest = max(_line_text_width(point[key]) for point in points for key in ("label", "display"))
    slot = max(0.83, longest + 0.16, 8.10 / len(points))
    plot_width = slot * len(points)
    width,height=left+plot_width+.42,5.59 if marker else 5.38
    factor = plot_height / (upper - lower)
    bottom = top + plot_height
    note = "单位：%" if percent else f"单位：{points[0]['unit']}"
    items = [
        _text("title", "title", title, 0.52, 0.36, width - 1.04, 0.53),
        _text("scale_note", "scale_note", note, 0.52, 1.09, width - 1.04, 0.30),
    ]
    grid_y = [top + (upper - tick) * factor for tick in ticks]
    for i, (tick, display, y) in enumerate(zip(ticks, tick_labels, grid_y, strict=True)):
        color = palette.color("neutral_strong" if tick == 0 else "neutral_light")
        items.append(_rect(f"grid_{i}", "axis", left, y, plot_width, 0.009, color))
        items.append(_text(f"tick_{i}", "scale_note", display, 0.18, y - 0.12, left - 0.31, 0.24, "right"))
    items.append(_rect("value_axis", "axis", left, top, 0.009, plot_height, palette.color("neutral_strong")))

    coordinates = [(left + (i + 0.5) * slot, top + (upper - point["value"]) * factor)
                   for i, point in enumerate(points)]
    color, diameter = "35778A", 0.115
    for i, ((start_x, start_y), (end_x, end_y)) in enumerate(zip(coordinates, coordinates[1:]), 1):
        items.append(ElementSpec(f"segment_{i}", "line", "series_line", start_x, min(start_y, end_y),
                                 end_x - start_x, abs(end_y - start_y), fill=color,
                                 geometry=dict(rising=end_y < start_y, weight_pt=1.9)))
    for i, (point, (x, y)) in enumerate(zip(points, coordinates, strict=True)):
        seq = point["seq"]
        items.append(ElementSpec(f"point_{seq}", "ellipse", "series_point", x - diameter / 2,
                                 y - diameter / 2, diameter, diameter, fill=color, binding=point))
        if marker=="steel_coil":
            items.extend(_line_steel_coil(point,x,y))
        label_top = _line_label_top(i, coordinates, point["display"], slot, list(reversed(grid_y)),
                                    1.42, bottom + 0.10, marker_radius=.16 if marker else 0)
        items.append(_text(f"value_{seq}", "value", point["display"], x - slot / 2, label_top,
                           slot, 0.28, "center", point))
        items.append(_text(f"label_{seq}", "label", point["label"], x - slot / 2, bottom + 0.13,
                           slot, 0.43, "center"))
    scale = Scale(upper, plot_height, points[0]["unit"], factor=factor, domain=[lower, upper])
    plot = dict(left_in=left, top_in=top, slot_in=slot, ticks=ticks)
    if marker:
        plot["marker"]=marker
    return PageSpec(width, height, key, title, scale, items, layout={"template": "line", "line_plot": plot}), note


def _ring_chart(key, title, points, *, solid=False):
    pitch = 0.46
    width, height, x, y, size = 10.0, max(5.6, 1.87 + len(points) * pitch), 0.72, 1.55, 3.6
    note = "扇区表示各项占比，整圈对应 100%。"
    items = [
        _text("title", "title", title, 0.52, 0.36, 8.98, 0.53),
        _text("scale_note", "scale_note", note, 0.52, 1.05, 8.98, 0.36),
    ]
    angle = -90.0
    colors = [*palette.sector_colors(), "9A6DB7"]
    if len(points) > len(colors):
        raise ValueError(f"A ring chart supports up to {len(colors)} distinct categories")
    for i, point in enumerate(points):
        seq, theta = point["seq"], point["value"] * 360
        color = colors[i]
        if theta:
            shape = "ellipse" if math.isclose(theta, 360) else "arc"
            items.append(ElementSpec(f"sector_{seq}", shape, "sector", x, y, size, size,
                                     fill=color, binding=point,
                                     geometry={"start_angle": angle, "end_angle": angle + theta,
                                               "theta": theta}))
        angle += theta
        legend_y = 1.75 + i * pitch
        items.append(_rect(f"legend_swatch_{seq}", "legend_swatch", 4.86, legend_y + 0.1,
                           0.16, 0.16, color))
        items.append(_text(f"legend_{seq}", "legend", f"{point['label']}  {point['display']}",
                           5.10, legend_y, 4.35, 0.36))
    if not solid:
        inset = size * 0.29
        items.append(ElementSpec("ring_hole", "ellipse", "ring_hole", x + inset, y + inset,
                                 size - 2 * inset, size - 2 * inset, fill=palette.color("surface")))
    return PageSpec(width, height, key, title, Scale(1, 360, "%"), items,
                    layout={"template": "ring"}), note


def _mirror_series(series):
    if not isinstance(series, list) or len(series) != 2:
        raise ValueError("A mirrored bar chart requires exactly two series")
    normalized = {}
    for side, entry in zip(("left", "right"), series, strict=True):
        if not isinstance(entry, dict) or not isinstance(entry.get("title"), str) or not entry["title"].strip():
            raise ValueError("Each mirrored series requires a title")
        if not isinstance(entry.get("points"), list):
            raise ValueError("Each mirrored series requires a list of points")
        points = _input_points(entry.get("points"))
        by_label = {point["label"]: point for point in points}
        if len(by_label) != len(points):
            raise ValueError("Each mirrored series requires unique category labels")
        if any(point["unit"] not in _PERCENT or not 0 <= point["value"] <= 1
               or point["relation"] != "exact" for point in points):
            raise ValueError("Mirrored bars require exact percentages between 0% and 100%")
        asset_id = entry.get("asset_id")
        if asset_id is not None and (not isinstance(asset_id, str) or not asset_id.strip()):
            raise ValueError("A mirrored series asset ID must be a nonempty string")
        normalized[side] = dict(title=entry["title"], points=points, asset_id=asset_id)
        if side == "left":
            order = list(by_label)
        else:
            if set(order) != set(by_label):
                raise ValueError("Mirrored series must have identical category labels")
            normalized[side]["points"] = [by_label[label] for label in order]
    return normalized


def _mirrored_chart(key, title, series, coverage):
    series = _mirror_series(series)
    width, plot_width, top, pitch = 12.0, 3.88, 2.08, 0.64
    origins = {"left": 0.72, "right": 11.28}
    colors = {"left": "44799A", "right": "418777"}
    categories = [point["label"] for point in series["left"]["points"]]
    note = "两侧共用 0–100% 量程，分别按各自的统计口径读数。"
    items = [
        _text("title", "title", title, 0.52, 0.25, 10.96, 0.54),
        _text("scale_note", "scale_note", note, 0.52, 0.88, 10.96, 0.34),
    ]
    for i, label in enumerate(categories, 1):
        y = top + (i - 1) * pitch
        items.append(_rect(f"category_band_{i}", "title_band", 4.76, y + 0.13, 2.48, 0.39, "EBF0F4"))
        items.append(_text(f"category_{i}", "label", label, 4.83, y + 0.15, 2.34, 0.35, "center"))
    for side, group in series.items():
        origin, direction = origins[side], 1 if side == "left" else -1
        inner = origin + plot_width * direction
        track_x = min(origin, inner)
        items.append(_text(f"{side}_title", "label", group["title"], track_x - 0.18,
                           1.29, plot_width + 0.36, 0.32, "center"))
        for i in range(5):
            x = origin + plot_width * (i / 4) * direction
            items.append(_text(f"{side}_tick_{i}", "scale_note", f"{25 * i}%", x - 0.33,
                               1.70, 0.66, 0.30, "center"))
        for i, point in enumerate(group["points"], 1):
            y = top + (i - 1) * pitch
            length = plot_width * point["value"]
            end = origin + length * direction
            items.append(_rect(f"{side}_track_{i}", "axis", track_x, y + 0.29,
                               plot_width, 0.085, "DFE7EB"))
            if length:
                items.append(_rect(f"{side}_bar_{i}", "bar", min(origin, end), y + 0.29,
                                   length, 0.085, colors[side], point))
            items.append(_text(f"{side}_value_{i}", "value", point["display"], end - 0.37,
                               y + 0.39, 0.74, 0.26, "center", point))
    height = top + len(categories) * pitch + 0.38
    info = dict(coverage=coverage, reason=note, series=series, chart_height_in=height,
                origins=origins, plot_top=top, row_pitch=pitch)
    return PageSpec(width, height, key, title, Scale(1, plot_width, "%", factor=plot_width, domain=[0, 1]),
                    items, layout={"template": "mirrored_bar", "newspaper": info})


def prepare_newspaper(key, title, rows, *, coverage="comparison", fixed_scale_max=None,
                      chart_type=None, series=None, container=None, reference_style=None, line_marker=None):
    if coverage not in _SHARES | {"comparison", "series"}:
        raise ValueError(f"Unknown data coverage: {coverage}")
    if container is not None and chart_type != "container":
        raise ValueError("Container settings require a container chart")
    if line_marker is not None and (chart_type!="line" or reference_style or line_marker!="steel_coil"):
        raise ValueError("The steel coil marker requires a line chart without a reference layout override")
    if chart_type == "mirrored_bar":
        if rows or fixed_scale_max is not None:
            raise ValueError("A mirrored bar chart takes series and uses a shared 0–100% scale")
        return _mirrored_chart(key, title, series, coverage)
    if chart_type not in {None, "bar", "column", "ring", "pie", "line", "container", "progress_ring", "mixed_series", "growth_bar"}:
        raise ValueError(f"Unknown source chart type: {chart_type}")
    if series is not None:
        raise ValueError("Only the mirrored bar chart accepts series")
    percent_in_title = bool(re.search(r"[（(]\s*[%％]\s*[）)]", title))
    shared_percent = percent_in_title and bool(rows) and all(point["unit"] in _PERCENT | {"%", "％"} for point in rows)
    points = _input_points(rows, shared_percent=shared_percent, keep_series=bool(reference_style))
    if reference_style:
        if fixed_scale_max is not None or container is not None or series is not None:
            raise ValueError("A reference layout defines its own scale and point placement")
        from loop.newspaper_visual import build_reference
        return build_reference(key, title, points, reference_style, coverage)
    values = [point["value"] for point in points]
    units = {point["unit"] for point in points}
    percent = units <= _PERCENT
    has_bound = any(point["relation"] != "exact" for point in points)
    shared = fixed_scale_max is not None
    if shared and (type(fixed_scale_max) not in (int, float) or not math.isfinite(fixed_scale_max)
                   or fixed_scale_max <= 0):
        raise ValueError("The shared maximum must be a finite positive number")

    if coverage in _SHARES and (not percent or min(values) < 0 or max(values) > 1):
        raise ValueError("Share points must be percentages between 0% and 100%")
    full = coverage == "complete" and math.isclose(math.fsum(values), 1.0, abs_tol=1e-8)
    if chart_type in {"ring", "pie"} and (not full or has_bound):
        raise ValueError("A ring chart requires exact shares covering 100%")
    if chart_type == "line" and (has_bound or len(units) != 1):
        raise ValueError("A line chart requires exact values on one common unit")

    grouping = (_category_series_grid(points)
                if chart_type == "bar" and coverage == "series" and len(units) == 1 and not has_bound else None)
    growth = chart_type == "growth_bar"
    if growth:
        if not units <= _PERCENT | {"倍"} or coverage != "comparison":
            raise ValueError("Growth comparison needs rates or growth multiples with comparison coverage")
        percent = bool(units & _PERCENT)
        kind, reason = "bar", "增速按同一口径比较，1倍 = 100%。"
        if has_bound:
            reason += " 带箭头的端点表示所标下限。"
    elif chart_type in {"container", "progress_ring", "mixed_series"}:
        kind, reason = chart_type, ""
    elif grouping:
        kind, reason = "grouped_column", "同一类别内按系列并列比较。"
    elif has_bound or len(units) > 1:
        kind, reason = "table", "保留原版数值和限定词。统一统计口径后可使用同一刻度。"
    elif chart_type is not None:
        kind, reason = ("ring" if chart_type == "pie" else chart_type), "共同零轴，条长对应数值大小。"
        if kind == "bar" and coverage in _SHARES:
            reason = "按原版百分比绘制，量程 0–100%。"
    elif coverage in _SHARES:
        if full and 1 < len(points) <= _semicircle_max_slices():
            kind, reason = "semicircle", "完整构成"
        else:
            kind = "bar"
            reason = ("各项占原总体的百分比，量程 0–100%。"
                      if full else "按原版百分比绘制，量程 0–100%，不补录未列出的分项。")
    elif min(values) < 0 or len(points) > 8 or coverage == "series":
        kind, reason = "bar", "共同零轴，条长对应数值大小。"
    else:
        kind, reason = "thermometer", "同组共用刻度"
    if shared and kind != "thermometer":
        raise ValueError("A shared maximum applies only to same-unit, non-negative comparisons")
    if kind == "container":
        from loop.container_chart import build_container

        spec, reason = build_container(key, title, points, container)
    elif kind in {"progress_ring", "mixed_series"}:
        from loop.comparative_charts import mixed_trend, progress_rings

        build = progress_rings if kind == "progress_ring" else mixed_trend
        spec, reason = build(key, title, points)
    elif kind in {"semicircle", "thermometer"}:
        spec = _legacy_chart(key, title, points, kind, percent, fixed_scale_max)
    elif kind in {"column", "grouped_column"}:
        spec, reason = _column_chart(key, title, points, percent, grouping)
    elif kind == "line":
        spec, reason = _line_chart(key, title, points, percent, line_marker)
    elif kind == "ring":
        spec, reason = _ring_chart(key, title, points, solid=chart_type == "pie")
    else:
        spec = _linear_or_table(key, title, points, kind, coverage, reason, percent, growth=growth)
    spec.layout["newspaper"] = {
        "coverage": coverage, "reason": reason, "points": points, "shared_max": fixed_scale_max,
        "chart_height_in": spec.height_in,
    }
    return spec


def validate_newspaper(spec):
    """Check source labels and data encoding before exporting to either renderer."""
    info = spec.layout["newspaper"]
    elements = {element.id: element for element in spec.elements}
    if len(elements) != len(spec.elements):
        raise ValueError("Duplicate element IDs in newspaper figure")
    kind = spec.layout["template"]
    if kind == "reference_layout":
        from loop.newspaper_visual import validate_reference
        validate_reference(spec, elements, info["points"])
    if kind == "mirrored_bar":
        _validate_mirrored_bar(spec, elements, info)
    if kind == "line":
        _validate_line(spec, elements, info["points"])
    if kind == "container":
        from loop.container_chart import validate_container

        validate_container(spec, elements, info["points"])
    if kind in {"progress_ring", "mixed_series"}:
        from loop.comparative_charts import validate_mixed, validate_progress

        validate = validate_progress if kind == "progress_ring" else validate_mixed
        validate(spec, elements, info["points"])
    for point in info.get("points", ()):
        if kind == "reference_layout":
            break
        seq, value = point["seq"], point["value"]
        radial = kind in {"semicircle", "ring"}
        label = elements[f"legend_{seq}"] if radial else elements[f"value_{seq}"]
        expected = (f"{point['label']}  {point['display']}" if radial
                    else point["display"])
        if label.text != expected:
            raise ValueError(f"Source value label was changed for seq {seq}")
        if not radial and kind not in {"grouped_column", "mixed_series"} and elements[f"label_{seq}"].text != point["label"]:
            raise ValueError(f"Source category was changed for seq {seq}")
        if kind in {"table", "line", "container", "progress_ring", "mixed_series"}:
            continue
        if kind == "semicircle":
            length, target = elements[f"sector_{seq}"].geometry["theta"], 180 * value
        elif kind == "ring":
            sector = elements.get(f"sector_{seq}")
            length, target = (sector.geometry["theta"] if sector else 0), 360 * value
        elif kind == "thermometer":
            length, target = elements[f"liquid_{seq}"].h_in, value * spec.scale.factor
        elif kind in {"column", "grouped_column"}:
            column = elements.get(f"column_{seq}")
            length, target = (column.h_in if column else 0), abs(value) * spec.scale.factor
            if column:
                zero = elements["grid_2" if spec.scale.domain[0] < 0 else "grid_0"].y_in
                if not math.isclose(column.y_in - zero, min(0, -value * spec.scale.factor),
                                    abs_tol=1e-8):
                    raise ValueError(f"Wrong side of zero for seq {seq}")
            for i in range(5):
                grid = elements[f"grid_{i}"]
                if label.y_in < grid.y_in + grid.h_in and label.y_in + label.h_in > grid.y_in:
                    raise ValueError(f"Value label overlaps a gridline for seq {seq}")
        else:
            bar = elements.get(f"bar_{seq}")
            length, target = (bar.w_in if bar else 0), abs(value) * spec.scale.factor
            if bar:
                zero = elements["grid_2" if spec.scale.domain[0] < 0 else "grid_0"].x_in
                if not math.isclose(bar.x_in - zero, min(0, value * spec.scale.factor), abs_tol=1e-8):
                    raise ValueError(f"Wrong side of zero for seq {seq}")
        if not math.isclose(length, target, abs_tol=1e-8):
            raise ValueError(f"Data mark does not match source value for seq {seq}")
    for item in spec.elements:
        if (min(item.x_in, item.y_in, item.w_in, item.h_in) < -1e-8
                or item.x_in + item.w_in > spec.width_in + 1e-8
                or item.y_in + item.h_in > spec.height_in + 1e-8):
            raise ValueError(f"Element outside slide: {item.id}")


def _validate_line(spec, elements, points):
    plot = spec.layout["line_plot"]
    marks = {f"point_{point['seq']}" for point in points}
    segments = {f"segment_{i}" for i in range(1, len(points))}
    if {name for name in elements if name.startswith(("point_", "segment_"))} != marks | segments:
        raise ValueError("Line chart does not contain one point per period and one segment per adjacent pair")
    coordinates = []
    for i, point in enumerate(points):
        mark = elements[f"point_{point['seq']}"]
        expected = (plot["left_in"] + (i + 0.5) * plot["slot_in"],
                    plot["top_in"] + (spec.scale.domain[1] - point["value"]) * spec.scale.factor)
        actual = mark.x_in + mark.w_in / 2, mark.y_in + mark.h_in / 2
        if mark.type != "ellipse" or mark.binding != point or math.dist(actual, expected) > 1e-8:
            raise ValueError(f"Wrong position or value binding at period {point['label']}")
        if plot.get("marker")=="steel_coil":
            coil=elements.get(f"steel_coil_{point['seq']}")
            if (not coil or coil.binding!=point
                    or math.dist((coil.x_in+coil.w_in/2,coil.y_in+coil.h_in/2),expected)>1e-8):
                raise ValueError(f"Steel coil must be placed at its data point: {point['label']}")
        coordinates.append(expected)
    for i, (start, end) in enumerate(zip(coordinates, coordinates[1:]), 1):
        segment = elements[f"segment_{i}"]
        if segment.type != "line":
            raise ValueError(f"Invalid line segment {i}")
        actual_start, actual_end = segment.line_endpoints()
        if math.dist(actual_start, start) > 1e-8 or math.dist(actual_end, end) > 1e-8:
            raise ValueError(f"Segment {i} does not connect adjacent periods")


def _validate_mirrored_bar(spec, elements, info):
    if spec.scale.domain != [0, 1] or spec.scale.factor != spec.scale.h_in:
        raise ValueError("Mirrored bars must share the 0–100% scale")
    for side, series in info["series"].items():
        origin = info["origins"][side]
        direction = 1 if side == "left" else -1
        for i, point in enumerate(series["points"], 1):
            prefix = f"{side}_"
            label, category = elements[f"{prefix}value_{i}"], elements[f"category_{i}"]
            if category.text != point["label"] or label.text != point["display"]:
                raise ValueError(f"Source category or value was changed for {side} row {i}")
            length = point["value"] * spec.scale.factor
            end = origin + direction * length
            bar_top = info["plot_top"] + (i - 1) * info["row_pitch"] + 0.29
            bar = elements.get(f"{prefix}bar_{i}")
            if bool(length) != bool(bar) or (bar and (
                not math.isclose(bar.w_in, length, abs_tol=1e-8)
                or not math.isclose(bar.x_in, min(origin, end), abs_tol=1e-8)
                or not math.isclose(bar.y_in, bar_top, abs_tol=1e-8)
            )):
                raise ValueError(f"Data bar does not match source value for {side} row {i}")
            icon = elements.get(f"{prefix}icon_{i}")
            expected_icon = bool(length and series["asset_id"])
            if expected_icon != bool(icon) or (icon and (
                not math.isclose(icon.x_in + icon.w_in / 2, end, abs_tol=1e-8)
                or not math.isclose(icon.y_in + icon.h_in, bar_top - 0.035, abs_tol=1e-8)
            )):
                raise ValueError(f"Icon is not anchored to the data endpoint for {side} row {i}")


def _with_artwork(spec, art):
    from loop.layout import fit_rect_in, image_size_in

    image_width, image_height = image_size_in(art["path"])
    dx, dy, width, height = fit_rect_in(0.50, 0.50, image_width / image_height)
    top = spec.height_in
    image = ElementSpec("library_icon", "image", "image", 0.43 + dx, top + 0.14 + dy,
                        width, height, image_path=art["path"])
    collection = ("Tabler Icons" if art["source_collection"] == "tabler-icons"
                  else art["source_collection"])
    caption = _text("library_credit", "scale_note", f"{art['name']} · {collection}（MIT）",
                    1.05, top + 0.10, spec.width_in - 1.45, 0.57)
    frame = spec.frame_bbox or [0, 0, spec.width_in, top]
    return replace(spec, height_in=top + 0.78, frame_bbox=frame,
                   elements=[*spec.elements, image, caption])


def _attach_mirrored_artwork(spec, assets, out_dir):
    from loop.layout import fit_rect_in, image_size_in

    info = spec.layout["newspaper"]
    for side, art in assets.items():
        path = package_external_icon(art["path"], art["sha256"], out_dir)
        w, h = image_size_in(path)
        _, _, width, height = fit_rect_in(0.24, 0.24, w / h)
        origin = info["origins"][side]
        direction = 1 if side == "left" else -1
        series = info["series"][side]
        series["artwork"] = {key: value for key, value in art.items() if key != "path"}
        for i, point in enumerate(series["points"], 1):
            if point["value"]:
                x = origin + direction * spec.scale.factor * point["value"]
                bar_top = info["plot_top"] + (i - 1) * info["row_pitch"] + 0.29
                spec.elements.append(ElementSpec(f"{side}_icon_{i}", "image", "image", x - width / 2,
                                                 bar_top - 0.035 - height, width, height, image_path=path))
    if assets:
        captions = [f"{group['title']} · {group['artwork']['source_collection']}（MIT）"
                    for group in info["series"].values() if "artwork" in group]
        spec.elements.append(_text("library_credit", "scale_note", " / ".join(captions), 0.52,
                                   spec.height_in - 0.31, 10.96, 0.25))


def render_newspaper(spec, out_dir):
    from loop.preview import render_preview
    from loop.render_page import render_pptx_page

    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    names = {"pagespec": "pagespec.json", "pptx": "loop1.pptx", "png": "preview.png"}
    with TemporaryDirectory(dir=target) as scratch:
        stage = Path(scratch)
        doc = stage / names["pagespec"]
        doc.write_text(json.dumps(spec.to_dict(), ensure_ascii=False, indent=2, allow_nan=False),
                       encoding="utf-8")
        disk_spec = PageSpec.from_dict(json.loads(doc.read_text(encoding="utf-8")))
        validate_newspaper(disk_spec)
        render_pptx_page(disk_spec, str(stage / names["pptx"]), native_chart=True)
        render_preview(disk_spec, str(stage / names["png"]))
        for name in names.values():
            os.replace(stage / name, target / name)
    return {key: str(target / name) for key, name in names.items()}


def build_newspaper(key, title, rows, out_dir, *, coverage="comparison", fixed_scale_max=None,
                    asset_root=None, asset_id=None, source=None, chart_type=None, series=None, container=None,
                    reference_style=None, line_marker=None):
    spec = prepare_newspaper(key, title, rows, coverage=coverage, fixed_scale_max=fixed_scale_max,
                             chart_type=chart_type, series=series, container=container, reference_style=reference_style,
                             line_marker=line_marker)
    if source:
        spec.layout["newspaper"]["source"] = source
    if chart_type == "mirrored_bar":
        if asset_id:
            raise ValueError("Set each mirrored series asset_id in the chart JSON")
        ids = {side: group["asset_id"] for side, group in spec.layout["newspaper"]["series"].items()
               if group["asset_id"]}
        if ids and not asset_root:
            raise ValueError("Embedding mirrored series icons requires the catalog root")
        assets = {side: load_external_icon(asset_root, key) for side, key in ids.items()}
        _attach_mirrored_artwork(spec, assets, out_dir)
    elif asset_id and not (line_marker or spec.layout.get("native_subject")
                           or spec.layout.get("container_plot", {}).get("native_subject")):
        if not asset_root:
            raise ValueError("Embedding an asset id requires the catalog root")
        art = load_external_icon(asset_root, asset_id)
        path = package_external_icon(art.pop("path"), art["sha256"], out_dir)
        spec.layout["newspaper"]["artwork"] = art.copy()
        art.update(path=path, name=Path(art["relative_path"]).stem)
        spec = _with_artwork(spec, art)
    return dict(render_newspaper(spec, out_dir), spec=spec)
