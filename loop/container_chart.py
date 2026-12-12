"""Source-shaped containers whose editable fill is clipped at a data-derived level."""
import math

from loop.models import ElementSpec, PageSpec, Scale
from loop.newspaper import _PERCENT, _number, _rect, _text


def _curve(start, *segments):
    points = [start]
    for first, second, end in segments:
        for index in range(1, 13):
            t = index / 12
            points.append(tuple((1 - t)**3 * a + 3 * (1 - t)**2 * t * b
                                + 3 * (1 - t) * t**2 * c + t**3 * d
                                for a, b, c, d in zip(start, first, second, end, strict=True)))
        start = end
    return tuple(points)


RECTANGLE = ((0, 0), (1, 0), (1, 1), (0, 1))
DOME = _curve((0, 1), ((.09, .44), (.28, 0), (.5, 0)),
              ((.72, 0), (.91, .44), (1, 1)))
TROPHY = ((0, 0), (1, 0)) + _curve((1, 0), ((1, .52), (.78, .70), (.61, .88)),
                                   ((.59, .92), (.58, .98), (.58, 1)))[1:] + (
    (.42, 1),
) + _curve((.42, 1), ((.42, .98), (.41, .92), (.39, .88)),
           ((.22, .70), (0, .52), (0, 0)))[1:]
HEART = _curve((.5, .22), ((.44, .03), (.32, 0), (.23, 0)),
               ((.04, 0), (0, .16), (0, .34)), ((0, .59), (.31, .82), (.5, 1)),
               ((.69, .82), (1, .59), (1, .34)), ((1, .16), (.96, 0), (.77, 0)),
               ((.68, 0), (.56, .03), (.5, .22)))
SURFBOARD = _curve((.5, 0), ((.74, .06), (1, .33), (1, .60)),
                   ((1, .75), (.81, .94), (.65, 1)), ((.56, .96), (.53, .95), (.5, .95)),
                   ((.47, .95), (.44, .96), (.35, 1)), ((.19, .94), (0, .75), (0, .60)),
                   ((0, .33), (.26, .06), (.5, 0)))
TUBE = _curve((0, .12), ((0, 0), (1, 0), (1, .12)),
              ((1, .50), (1, .72), (1, .88)), ((1, 1.04), (0, 1.04), (0, .88)),
              ((0, .72), (0, .50), (0, .12)))
# Include actual end extrema so empty/full share exactly the same axial length.
TUBE = tuple((x, (y - min(p[1] for p in TUBE)) / (max(p[1] for p in TUBE) - min(p[1] for p in TUBE)))
             for x, y in TUBE)
LENS = ((.12, 0), (.88, 0), (.88, .37), (1, .43), (1, .62), (.88, .68),
        (.88, .94), (.81, 1), (.19, 1), (.12, .94), (.12, .68), (0, .62), (0, .43), (.12, .37))
PEN = ((.20, 0), (.80, 0), (.95, .045), (.95, .87), (.64, .965), (.5, 1),
       (.36, .965), (.05, .87), (.05, .045))

# Source appearance and proportions. The fill scale is set independently of the silhouette.
STYLES = {
    "dome": (DOME, .93, 1.53, "5B9CC8", "52778D"),
    "filmstrip": (RECTANGLE, 2.56, .43, "70A9C9", "52778D"),
    "lens": (LENS, 1.01, 1.51, "75B7D7", "4A6A89"),
    "tag": (RECTANGLE, .34, 1.46, "E2A327", "C79434"),
    "tube": (TUBE, .23, 1.65, "65A7CC", "547F9C"),
    "gold_grid": (RECTANGLE, .70, 1.63, "E1AD34", "C2BDB4"),
    "blue_grid": (RECTANGLE, .70, 1.63, "6B9CC5", "C2BDB4"),
    "orange_trophy": (TROPHY, .96, 1.40, "E7A05D", "A65F32"),
    "green_trophy": (TROPHY, .96, 1.40, "759547", "536E33"),
    "pen": (PEN, .29, 1.60, "6C94C1", "576D87"),
    "surfboard": (SURFBOARD, .63, 1.57, "61AFCA", "397D94"),
    "heart": (HEART, 1.02, 1.10, "C96859", "A94F43"),
}
EMPTY = "F1F5F6"


def clip_fill(vertices, axis, fraction):
    """Clip to y >= cutoff for a standing vessel, or x <= cutoff for film."""
    if fraction == 0:
        return []
    cutoff = fraction if axis == 0 else 1 - fraction
    direction = -1 if axis == 0 else 1
    output = []
    previous = vertices[-1]
    previous_inside = direction * (previous[axis] - cutoff) >= 0
    for vertex in vertices:
        inside = direction * (vertex[axis] - cutoff) >= 0
        if inside != previous_inside:
            amount = (cutoff - previous[axis]) / (vertex[axis] - previous[axis])
            crossing = tuple(a + (b - a) * amount for a, b in zip(previous, vertex, strict=True))
            output.append(crossing)
        if inside:
            output.append(vertex)
        previous, previous_inside = vertex, inside
    return output


def _polygon(name, role, vertices, box, fill=None, border=None, binding=None):
    x, y, w, h = box
    xs, ys = zip(*vertices)
    x0, y0 = min(xs), min(ys)
    dx, dy = max(xs) - x0, max(ys) - y0
    if dx <= 0 or dy <= 0:
        raise ValueError(f"Container polygon collapsed: {name}")
    points = [[(px - x0) / dx, (py - y0) / dy] for px, py in vertices]
    return ElementSpec(name, "polygon", role, x + x0 * w, y + y0 * h, dx * w, dy * h,
                       fill=fill, binding=binding, geometry=dict(vertices=points, border=border))


def _details(shape, seq, box, accent, border):
    x, y, w, h = box
    pieces = []
    if shape.endswith("_grid"):
        for column in (1, 2):
            pieces.append(_rect(f"grid_col_{seq}_{column}", "container_detail",
                                x + w * column / 3 - .014, y, .028, h, "FFFFFF"))
        for row in range(1, 14):
            pieces.append(_rect(f"grid_row_{seq}_{row}", "container_detail",
                                x, y + h * row / 14 - .010, w, .020, "FFFFFF"))
    elif shape == "filmstrip":
        pieces.append(_rect(f"reel_{seq}", "container_detail", x - .105, y - .065, .12, h + .13, border))
        for n in range(1, 10):
            pieces.append(_rect(f"film_cell_{seq}_{n}", "container_detail",
                                x + w * n / 10 - .006, y + .042, .012, h - .084, "FFFFFF"))
        for n in range(20):
            for edge, off in enumerate((.022, h - .045)):
                pieces.append(_rect(f"sprocket_{seq}_{edge}_{n}", "container_detail",
                                    x + w * (n + .32) / 20, y + off, .042, .023, border))
    elif shape.endswith("_trophy"):
        for side, off in enumerate((-.20, w - .05)):
            control = ((.96, .04), (.17, .04), (.26, .43), (.56, .78), (.99, .94))
            if side:
                control = tuple((1 - px, py) for px, py in control)
            handle = control + tuple(reversed(tuple((px, .08 + py * .91) for px, py in control)))
            pieces.append(_polygon(f"handle_{seq}_{side}", "container_detail", handle,
                                   (x + off, y + .08, .25, h * .58), fill=accent))
        pieces.append(_rect(f"trophy_foot_{seq}", "container_detail",
                            x + w * .29, y + h + .035, w * .42, .105, border))
    elif shape in {"tag", "tube"}:
        if shape == "tag":
            cy = y + .11
        else:
            return pieces
        pieces.append(ElementSpec(f"hole_{seq}", "ellipse", "container_detail",
                                  x + (w - .066) / 2, cy, .066, .066, border))
    elif shape in {"lens", "surfboard", "pen"}:
        if shape == "lens":
            for n, level in enumerate((.15, .45, .64, .86)):
                pieces.append(_rect(f"lens_band_{seq}_{n}", "container_detail",
                                    x + w * .15, y + h * level, w * .70, .016, border))
        else:
            pieces.append(_rect(f"spine_{seq}", "container_detail",
                                x + w * .5 - .007, y + .19, .014, h - .37, border))
    return pieces


def _normalizer(points, mode):
    units = {point["unit"] for point in points}
    if mode not in {"relative", "percent", "growth"}:
        raise ValueError(f"Unknown common container scale: {mode}")
    if not (len(units) == 1 or mode == "growth" and units <= _PERCENT | {"倍"}):
        raise ValueError("Container fill needs one comparable quantity; percent and multiples require explicit growth")
    if mode == "percent" and not units <= _PERCENT:
        raise ValueError("A fixed 100% fill requires percentage values")
    if mode == "growth" and not units <= _PERCENT | {"倍"}:
        raise ValueError("Growth fill supports percentages and growth multiples")
    chart_unit = "fraction" if units & _PERCENT else points[0]["unit"]
    return chart_unit


def _capacity(points, mode):
    largest = max(point["value"] for point in points)
    if largest < 0 or any(point["value"] < 0 for point in points):
        raise ValueError("Container levels must be non-negative")
    if mode == "percent":
        if largest > 1:
            raise ValueError("A fixed 100% container cannot show a value above 100%")
        return 1.0
    if not largest:
        return 1.0
    magnitude = 10.0 ** math.floor(math.log10(largest))
    for step in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12):
        candidate = step * magnitude
        if candidate >= largest and not (
            candidate == largest and any(p["value"] == largest and p["relation"] == "lower_bound" for p in points)
        ):
            return candidate
    raise ValueError("Values do not fit a shared container scale")


def _print_label(name, role, text, box, size, binding=None):
    label = _text(name, role, text, *box, "center", binding)
    halo = {"title": .68, "value": .84, "label": .40}[role]
    label.geometry["chart_label"] = dict(font_pt=size, color="3B3B34", halo="FFFFF6",
                                         halo_pt=halo, bold=True)
    return label


def _newspaper_trophy(key, title, points, settings, unit, maximum):
    headlines = settings.get("headline")
    if (settings["shape"] not in {"orange_trophy", "green_trophy"} or not isinstance(headlines, list)
            or len(headlines) not in {1, 2} or any(not isinstance(line, str) or not line.strip() for line in headlines)
            or len(points) > 8):
        raise ValueError("Newspaper trophy layout needs one or two headline lines and at most eight trophies")
    palette = {"orange_trophy": "F4B486", "green_trophy": "5D9204"}
    accent = palette[settings["shape"]]
    background, porcelain, rim = "C5DCB2", "FEFFF7", "B5C8A4"
    cup_y = .48 if len(headlines) == 1 else 1.05
    cup_height = 1.29
    width, height = .24 + max(5, len(points)) * 1.84, cup_y + 2.16
    slot = (width - .22) / len(points)
    cup_width = min(1.04, slot * .57)
    handle = ((-.35, .09), (-.07, .09), (-.07, .16), (-.25, .16)) + _curve(
        (-.25, .16), ((-.20, .38), (-.08, .52), (.13, .67)),
        ((-.11, .59), (-.29, .39), (-.35, .09)))[1:]
    stem = ((.33, 0), (.67, 0), (.71, .45), (.83, .65), (.93, .68),
            (.93, 1), (.07, 1), (.07, .68), (.17, .65), (.29, .45))
    items = [_rect("newspaper_background", "chart_background", 0, 0, width, height, background)]
    for index, headline in enumerate(headlines):
        name = "title" if index == len(headlines) - 1 else "source_headline"
        items.append(_print_label(name, "title", headline, (.14, .055 + index * .44, width - .28, .39), 16))
    for index, point in enumerate(points):
        seq = point["seq"]
        center = .11 + (index + .5) * slot
        box = (center - cup_width / 2, cup_y, cup_width, cup_height)
        fraction = point["value"] / maximum
        for side, contour in enumerate((handle, tuple((1 - x, y) for x, y in handle))):
            items.append(_polygon(f"handle_{seq}_{side}", "container_detail", contour, box,
                                  fill=porcelain, border=rim))
            shading = clip_fill(contour, 1, fraction)
            if shading and max(y for _, y in shading) > min(y for _, y in shading):
                items.append(_polygon(f"handle_tint_{seq}_{side}", "container_detail", shading, box, fill=accent))
        items.append(_polygon(f"container_{seq}", "container", TROPHY, box, fill=porcelain))
        if fraction:
            items.append(_polygon(f"fill_{seq}", "container_fill", clip_fill(TROPHY, 1, fraction),
                                  box, fill=accent, binding=point))
        items.append(_polygon(f"rim_{seq}", "container_outline", TROPHY, box, border=rim))
        items.append(_polygon(f"pedestal_{seq}", "container_detail", stem,
                              (center - .37, cup_y + cup_height + .055, .74, .30), fill=accent))
        label_y = cup_y + .48 + .88 * index / max(1, len(points) - 1)
        items.append(_print_label(f"value_{seq}", "value", point["display"],
                                  (center - slot / 2 + .04, label_y - .15, slot - .08, .30), 16.6, point))
        items.append(_print_label(f"label_{seq}", "label", point["label"],
                                  (center - slot / 2 + .04, cup_y + 1.72, slot - .08, .26), 12.5))
    scale = Scale(maximum, cup_height, unit, factor=cup_height / maximum, domain=[0, maximum])
    layout = dict(template="container", container_plot=dict(shape=settings["shape"], scale=settings.get("scale", "relative"),
                  axis=1, appearance="newspaper", native_subject=True))
    note = f"各奖杯共用 0–{_number(maximum)}{unit} 填充高度刻度。"
    return PageSpec(width, height, key, title, scale, items, layout=layout), note


def build_container(key, title, points, settings):
    if not isinstance(settings, dict) or settings.get("shape") not in STYLES:
        raise ValueError("Choose a supported container silhouette")
    shape, mode = settings["shape"], settings.get("scale", "relative")
    vertices, body_width, body_height, accent, border = STYLES[shape]
    unit = _normalizer(points, mode)
    maximum = _capacity(points, mode)
    if settings.get("appearance") == "newspaper":
        return _newspaper_trophy(key, title, points, settings, unit, maximum)
    axis = 0 if shape == "filmstrip" else 1
    limit = 3 if shape in {"filmstrip", "heart"} else 10
    columns = min(limit, len(points))
    rows = math.ceil(len(points) / columns)
    card_width = max(1.08, body_width + .45)
    width = max(9.8, columns * card_width + .82)
    card_width = (width - .82) / columns
    pitch = body_height + 1.13
    height = 1.58 + rows * pitch + .22
    quantity = "长度" if axis == 0 else "高度"
    maximum_label = _number(maximum * 100) + "%" if unit == "fraction" else _number(maximum) + unit
    note = f"填充{quantity}共用 0–{maximum_label} 刻度。"
    if unit == "fraction" and any(point["unit"] == "倍" for point in points):
        note += " 同比增速 1倍 = 100%。"
    if any(point["relation"] == "lower_bound" for point in points):
        note += " “超”按所标下限填充。"
    items = [_text("title", "title", title, .51, .32, width - 1.02, .54),
             _text("scale_note", "scale_note", note, .51, 1.01, width - 1.02, .34)]
    for index, point in enumerate(points):
        seq = point["seq"]
        row, column = divmod(index, columns)
        occupied = min(columns, len(points) - row * columns)
        middle = (width - occupied * card_width) / 2 + (column + .5) * card_width
        y = 1.58 + row * pitch
        box = middle - body_width / 2, y + .39, body_width, body_height
        binding = point
        fraction = point["value"] / maximum
        items.append(_polygon(f"container_{seq}", "container", vertices, box, fill=EMPTY))
        if fraction:
            items.append(_polygon(f"fill_{seq}", "container_fill", clip_fill(vertices, axis, fraction),
                                  box, fill=accent, binding=binding))
        items.append(_polygon(f"rim_{seq}", "container_outline", vertices, box, border=border))
        items.extend(_details(shape, seq, box, accent, border))
        items.append(_text(f"value_{seq}", "value", point["display"], middle - card_width / 2, y,
                           card_width, .30, "center", binding))
        items.append(_text(f"label_{seq}", "label", point["label"], middle - card_width / 2 + .04,
                           y + body_height + .57, card_width - .08, .44, "center"))
    extent = body_width if axis == 0 else body_height
    scale = Scale(maximum, extent, unit, factor=extent / maximum, domain=[0, maximum])
    layout = dict(template="container", container_plot=dict(shape=shape, scale=mode, axis=axis))
    return PageSpec(width, height, key, title, scale, items, layout=layout), note


def validate_container(spec, elements, points):
    layout = spec.layout["container_plot"]
    mode, axis = layout["scale"], layout["axis"]
    check_unit, maximum = _normalizer(points, mode), _capacity(points, mode)
    if spec.scale.domain != [0, maximum] or spec.scale.unit != check_unit:
        raise ValueError("Container fill does not use a shared scale")
    for point in points:
        seq = point["seq"]
        carrier = elements[f"container_{seq}"]
        edge = elements[f"rim_{seq}"]
        if carrier.type != "polygon" or carrier.polygon_points() != edge.polygon_points():
            raise ValueError(f"Container outline differs from its fill region for seq {seq}")
        fill = elements.get(f"fill_{seq}")
        if not point["value"]:
            if fill is not None:
                raise ValueError(f"Zero value has a visible fill for seq {seq}")
            continue
        expected = clip_fill(carrier.geometry["vertices"], axis, point["value"] / maximum)
        wanted = [(carrier.x_in + x * carrier.w_in, carrier.y_in + y * carrier.h_in) for x, y in expected]
        if (fill is None or fill.type != "polygon" or fill.binding != point
                or len(wanted) != len(fill.geometry["vertices"])
                or any(math.dist(a, b) > 1e-8 for a, b in zip(wanted, fill.polygon_points(), strict=True))):
            raise ValueError(f"Fill is not clipped at the data cutoff for seq {seq}")
