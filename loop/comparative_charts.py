"""Independent percentage rings and aligned bars/lines with distinct units."""
import math

from loop.container_chart import _polygon, _print_label
from loop.models import ElementSpec, PageSpec, Scale
from loop.newspaper import _PERCENT, _category_series_grid, _line_label_top, _line_ticks, _number, _rect, _text


def _sector_path(fraction):
    sweep = math.tau * fraction
    segments = max(4, math.ceil(120 * fraction))
    return [(.5, .5)] + [(.5 + .5 * math.sin(sweep * i / segments),
                         .5 - .5 * math.cos(sweep * i / segments)) for i in range(segments + 1)]


def progress_rings(key, title, points):
    if any(p["unit"] not in _PERCENT or p["relation"] != "exact" or not 0 <= p["value"] <= 1 for p in points):
        raise ValueError("Progress rings require exact individual percentages between 0% and 100%")
    columns = min(8, len(points))
    width = max(9.2, columns * 1.24 + .72)
    height = 1.17 + math.ceil(len(points) / columns) * 1.92
    width_per_ring = (width - .80) / columns
    size = min(1.28, width_per_ring - .16)
    surface, track, accent = "EDF6F9", "D8E7EC", "D98229"
    note = "每个圆环单独表示 0–100%。"
    items = [_rect("progress_background", "chart_background", 0, 0, width, height, surface),
             _print_label("title", "title", title, (.38, .20, width - .76, .46), 16.2),
             _print_label("scale_note", "label", note, (.39, .73, width - .78, .23), 9)]
    for i, point in enumerate(points):
        seq, fraction = point["seq"], point["value"]
        row, col = divmod(i, columns)
        count = min(columns, len(points) - row * columns)
        x = (width - count * width_per_ring) / 2 + (col + .5) * width_per_ring - size / 2
        y = 1.13 + row * 1.92
        items.append(ElementSpec(f"track_{seq}", "ellipse", "progress_track", x, y, size, size, fill=track))
        if fraction == 1:
            items.append(ElementSpec(f"progress_{seq}", "ellipse", "progress_value", x, y, size, size,
                                     fill=accent, binding=point))
        elif fraction:
            items.append(_polygon(f"progress_{seq}", "progress_value", _sector_path(fraction),
                                  (x, y, size, size), fill=accent, binding=point))
        rim = size * .113
        items.append(ElementSpec(f"center_{seq}", "ellipse", "progress_center", x + rim, y + rim,
                                 size - 2 * rim, size - 2 * rim, fill=surface))
        items.append(_print_label(f"value_{seq}", "value", point["display"], (x, y + size / 2 - .13, size, .28),
                                  14.2, point))
        items.append(_print_label(f"label_{seq}", "label", point["label"],
                                  (x + (size - width_per_ring) / 2, y + size + .12, width_per_ring, .30), 11))
    spec = PageSpec(width, height, key, title, Scale(1, 360, "fraction", factor=360, domain=[0, 1]),
                    items, layout=dict(template="progress_ring", native_subject=True))
    return spec, note


def _period_series(points):
    grid = _category_series_grid(points)
    if not grid:
        raise ValueError("Mixed trend requires at least two periods with one value per series")
    groups, names = grid
    if len(names) != 2 or any(point["relation"] != "exact" for point in points):
        raise ValueError("Mixed trend requires two complete exact series")
    rates = [name for name in names if all(group[name]["unit"] in _PERCENT for group in groups.values())]
    if len(rates) != 1:
        raise ValueError("Mixed trend requires one percentage series")
    rate = rates[0]
    volume = next(name for name in names if name != rate)
    units = {group[volume]["unit"] for group in groups.values()}
    if len(units) != 1 or units <= _PERCENT or any(group[volume]["value"] < 0 for group in groups.values()):
        raise ValueError("Mixed trend requires a nonnegative volume series in a distinct common unit")
    return groups, rate, volume, next(iter(units))


def _grid(items, name, ticks, left, plot_width, top, height, percent):
    lo, hi = ticks[0], ticks[-1]
    factor = height / (hi - lo)
    for i, tick in enumerate(ticks):
        y = top + (hi - tick) * factor
        color = "A99AB0" if not tick else "E2DDE5"
        items.append(_rect(f"{name}_grid_{i}", "axis", left, y, plot_width, .012, color))
        display = f"{_number(tick * 100)}%" if percent else _number(tick)
        items.append(_text(f"{name}_tick_{i}", "scale_note", display, .23, y - .107, left - .39, .24, "right"))
    return dict(domain=[lo, hi], factor=factor, top=top)


def mixed_trend(key, title, points):
    groups, rate, volume, unit = _period_series(points)
    left = 1.06
    slot = max(1.16, 8.55 / len(groups))
    plot_width = slot * len(groups)
    width, height = left + plot_width + .30, 5.68
    note = "两组数据各用自己的纵轴，共用年份。"
    items = [_text("title", "title", title, .38, .20, width - .76, .49),
             _text("scale_note", "scale_note", note, .39, .69, width - .78, .26),
             _text("series_rate", "legend", rate, .41, 1.05, .83, .24),
             _text("rate_unit", "legend", "（%）", 1.24, 1.05, 1.04, .24, "left"),
             _text("series_volume", "legend", volume, .41, 3.11, .83, .24),
             _text("volume_unit", "legend", f"（{unit}）", 1.24, 3.11, 1.04, .24, "left")]
    rate_ticks = _line_ticks([group[rate]["value"] for group in groups.values()])
    volume_high = _line_ticks([0, max(group[volume]["value"] for group in groups.values())])[-1]
    r = _grid(items, "rate", rate_ticks, left, plot_width, 1.41, 1.48, True)
    volume_ticks = [volume_high * i / 4 for i in range(5)]
    v = _grid(items, "volume", volume_ticks, left, plot_width, 3.55, 1.64, False)
    baseline = v["top"] + v["domain"][1] * v["factor"]
    rate_color, bar_color = "8568A5", "8463A4"
    positions = []
    for i, (period, group) in enumerate(groups.items(), 1):
        x = left + (i - .5) * slot
        volume_point, rate_point = group[volume], group[rate]
        seq = volume_point["seq"]
        bar_height = volume_point["value"] * v["factor"]
        if bar_height:
            items.append(_rect(f"bar_{seq}", "bar", x - .15 * slot, baseline - bar_height, .30 * slot,
                               bar_height, bar_color, volume_point))
        box = x - slot / 2, baseline - bar_height - .30, slot, .25
        items.append(_print_label(f"value_{seq}", "value", volume_point["display"], box, 10.7, volume_point))
        y = r["top"] + (r["domain"][1] - rate_point["value"]) * r["factor"]
        positions.append((x, y, rate_point))
        items.append(_text(f"period_{i}", "label", period, x - slot / 2, 5.32, slot, .26, "center"))
    for i, (a, b) in enumerate(zip(positions, positions[1:]), 1):
        x, y, _ = a
        end_x, end_y, _ = b
        items.append(ElementSpec(f"trend_{i}", "line", "series_line", x, min(y, end_y), end_x - x,
                                 abs(end_y - y), fill=rate_color,
                                 geometry=dict(rising=end_y < y, weight_pt=1.65)))
    coordinates = [(x, y) for x, y, _ in positions]
    for index, (x, y, point) in enumerate(positions):
        seq = point["seq"]
        items.append(ElementSpec(f"point_{seq}", "ellipse", "series_point", x - .06, y - .06, .12, .12,
                                 fill=rate_color, binding=point))
        value_top = _line_label_top(index, coordinates, point["display"], slot, (), 1.12, 2.98)
        items.append(_print_label(f"value_{seq}", "value", point["display"],
                                  (x - slot / 2, value_top, slot, .25), 10.7, point))
    layout = dict(template="mixed_series", mixed_trend=dict(periods=list(groups), rate=rate, volume=volume,
                  left=left, slot=slot, rate_plot=r, volume_plot=v))
    spec = PageSpec(width, height, key, title, Scale(v["domain"][1], 1.64, unit, factor=v["factor"],
                    domain=v["domain"]), items, layout=layout)
    return spec, note


def validate_progress(spec, elements, points):
    if spec.scale.domain != [0, 1]:
        raise ValueError("Each progress ring must use its own 0–100% scale")
    for point in points:
        seq, fraction = point["seq"], point["value"]
        ring = elements[f"track_{seq}"]
        fill = elements.get(f"progress_{seq}")
        if bool(fraction) != bool(fill) or (fill and fill.binding != point):
            raise ValueError(f"Progress mark binding differs for point {seq}")
        if fraction == 1:
            expected = [ring.x_in, ring.y_in, ring.w_in, ring.h_in]
            actual = [fill.x_in, fill.y_in, fill.w_in, fill.h_in]
            if fill.type != "ellipse" or actual != expected:
                raise ValueError(f"Full progress ring differs for point {seq}")
        if 0 < fraction < 1:
            expected = [(ring.x_in + x * ring.w_in, ring.y_in + y * ring.h_in) for x, y in _sector_path(fraction)]
            if fill.type != "polygon" or any(math.dist(p, q) > 1e-8
                                            for p, q in zip(fill.polygon_points(), expected, strict=True)):
                raise ValueError(f"Progress angle differs for point {seq}")


def validate_mixed(spec, elements, points):
    info = spec.layout["mixed_trend"]
    groups, rate, volume, unit = _period_series(points)
    if (info["periods"] != list(groups) or spec.scale.unit != unit
            or elements["series_rate"].text != rate or elements["rate_unit"].text != "（%）"
            or elements["series_volume"].text != volume or elements["volume_unit"].text != f"（{unit}）"):
        raise ValueError("Mixed plot series, periods or units differ from source")
    r, v = info["rate_plot"], info["volume_plot"]
    if v["domain"][0] != 0 or spec.scale.domain != v["domain"]:
        raise ValueError("The amount bars must start at zero")
    baseline = v["top"] + v["domain"][1] * v["factor"]
    centers = []
    for i, (period, group) in enumerate(groups.items(), 1):
        x = info["left"] + (i - .5) * info["slot"]
        if elements[f"period_{i}"].text != period:
            raise ValueError(f"Shared year label differs in period {i}")
        amount, growth = group[volume], group[rate]
        bar = elements.get(f"bar_{amount['seq']}")
        height = amount["value"] * v["factor"]
        if bool(height) != bool(bar) or (bar and
                (bar.binding != amount or not math.isclose(bar.h_in, height, abs_tol=1e-8)
                 or math.dist((bar.x_in + bar.w_in / 2, bar.y_in + bar.h_in), (x, baseline)) > 1e-8)):
            raise ValueError(f"Amount bar differs in period {i}")
        mark = elements[f"point_{growth['seq']}"]
        target = (x, r["top"] + (r["domain"][1] - growth["value"]) * r["factor"])
        if mark.binding != growth or math.dist((mark.x_in + mark.w_in / 2, mark.y_in + mark.h_in / 2), target) > 1e-8:
            raise ValueError(f"Growth point differs in period {i}")
        centers.append(target)
    for i, (a, b) in enumerate(zip(centers, centers[1:]), 1):
        start, end = elements[f"trend_{i}"].line_endpoints()
        if math.dist(start, a) > 1e-8 or math.dist(end, b) > 1e-8:
            raise ValueError(f"Trend segment {i} does not join adjacent years")
