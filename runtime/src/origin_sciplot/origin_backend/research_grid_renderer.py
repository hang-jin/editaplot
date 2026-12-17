"""Lossless native physical-grid marks; no session, export or scientific transforms.

Origin's ``Plot Heatmap from Matrix Data`` example supplies the matrix/PID105
route: https://docs.originlab.com/python/examples/graphing/ . The color-level
commands reuse the verified SHAP scatter scale and dashboard ``_apply_ramp``;
Spectrum1 positioning reuses the categorical heatmap's page-unit properties.

The caller owns the graph and final font/title/page/layer geometry contract.
Pure tests are not live Origin evidence: a new composition remains experimental
until its native readback, OPJU/PNG/PDF/TIF and visual QA all pass.
"""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from typing import Any

import numpy as np

from ..research_grid import PhysicalGrid
from .safe_errors import OriginDrawError
from .shap_dashboard_renderer import _apply_ramp
from .verify_utils import LAYER_GEOMETRY_TOLERANCE_PERCENT, verify_text_fonts, verify_text_sizes


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise OriginDrawError(message, code="physical_grid_readback_failed")


def _range(value: Sequence[float], label: str) -> tuple[float, float]:
    try:
        values = tuple(map(float, value))
    except (TypeError, ValueError, OverflowError) as exc:
        raise OriginDrawError(f"The {label} range must have two finite endpoints.") from exc
    _require(
        len(values) == 2 and all(map(math.isfinite, values)) and values[0] != values[1],
        f"The {label} range must have two distinct finite endpoints.",
    )
    return values[0], values[1]


def _matrix_values(grid: PhysicalGrid) -> np.ndarray:
    """Defend the public dataclass boundary without repairing or sorting it."""
    try:
        raw_arrays = [np.asarray(part) for part in (grid.x, grid.y, grid.values)]
        _require(
            all(array.dtype.kind in "iuf" for array in raw_arrays)
            and not any(
                isinstance(value, (bool, np.bool_))
                for part in (grid.x, grid.y, grid.values)
                for value in np.asarray(part, dtype=object).flat
            ),
            "Physical-grid coordinates and cells must be real measurements, not flags or complex values.",
        )
        x, y = np.asarray(grid.x, dtype=float), np.asarray(grid.y, dtype=float)
        values = np.asarray(grid.values, dtype=float)
        source_rows = np.asarray(grid.source_rows)
    except (TypeError, ValueError) as exc:
        raise OriginDrawError("The physical grid must be a finite rectangular matrix.") from exc
    for coordinates in (x, y):
        _require(
            coordinates.ndim == 1 and len(coordinates) >= 2 and bool(np.isfinite(coordinates).all()),
            "The physical grid needs at least two finite coordinates on each axis.",
        )
        with np.errstate(over="ignore", invalid="ignore"):
            steps = np.diff(coordinates)
        _require(
            bool(np.isfinite(steps).all())
            and bool(np.all(steps > 0) or np.all(steps < 0))
            and bool(np.allclose(steps, steps[0], rtol=1e-7, atol=abs(steps[0]) * 1e-10)),
            "Physical grid coordinates must remain uniformly spaced and monotone.",
        )
    _require(
        values.shape == (len(y), len(x)) and bool(np.isfinite(values).all()),
        "The physical grid must retain all finite source cell values.",
    )
    _require(
        source_rows.shape == values.shape
        and np.issubdtype(source_rows.dtype, np.integer)
        and bool((source_rows >= 0).all())
        and len(np.unique(source_rows)) == values.size,
        "The physical grid must retain unique source-row bindings for every cell.",
    )
    return values.copy()


def build_physical_grid_layer(
    op: Any,
    graph: Any,
    layer: Any,
    grid: PhysicalGrid,
    *,
    value_label: str,
    palette_hex: Sequence[str],
    z_range: Sequence[float],
    x_range: Sequence[float] | None = None,
    y_range: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Add one native matrix to an empty caller-owned layer and verify its marks.

    Defaults expose full half-step cell edges in source-coordinate direction.
    Explicit XY limits may reverse display, but may not clip cells. Z limits
    must be finite, increasing and contain every supplied value (no saturation).
    No title/font/geometry success is claimed; the caller must apply and verify
    those using its existing style helpers *after* constructing all layers.
    """
    values = _matrix_values(grid)
    zmin, zmax = _range(z_range, "color")
    _require(
        zmin < zmax
        and math.isfinite(zmax - zmin)
        and zmin <= float(values.min())
        and zmax >= float(values.max()),
        "The color range must increase and contain every source value.",
    )
    colors = tuple(palette_hex)
    _require(len(colors) == 101, "The physical grid requires exactly 101 supplied HEX colors.")
    _require(
        all(isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in colors),
        "Every physical-grid color must be a six-digit HEX value.",
    )
    _require(isinstance(value_label, str) and bool(value_label.strip()), "A matrix value label is required.")
    edges = grid.cell_edges
    limits = {
        "x": _range(edges[:2] if x_range is None else x_range, "X"),
        "y": _range(edges[2:] if y_range is None else y_range, "Y"),
    }
    for axis, physical_edges in (("x", edges[:2]), ("y", edges[2:])):
        _require(
            min(limits[axis]) <= min(physical_edges) and max(limits[axis]) >= max(physical_edges),
            f"The {axis.upper()} range must contain the complete physical cell edges.",
        )
    _require(len(layer.plot_list()) == 0, "The physical grid requires an empty caller-owned layer.")
    matrix = op.new_sheet("m", "Physical Grid Matrix")
    _require(matrix is not None, "Origin could not create the physical-grid matrix.")
    matrix.from_np(values)
    matrix.set_label(0, value_label)
    matrix.xymap = grid.xymap
    actual_values = np.asarray(matrix.to_np2d(), dtype=float)
    actual_mapping = tuple(map(float, matrix.xymap))
    _require(np.array_equal(actual_values, values), "Origin matrix values failed exact readback.")
    _require(actual_mapping == grid.xymap, "Origin matrix xymap failed exact physical-coordinate readback.")
    graph.activate()
    layer.activate()
    plot = layer.add_mplot(matrix, 0, type=105)
    _require(plot is not None, "Origin could not create the native PID105 matrix heatmap.")
    _require(
        len(layer.plot_list()) == 1 and int(layer.get_int("plot.pid")) == 105,
        "Origin physical-grid plot count or native PID105 readback differs.",
    )
    layer.rescale("z")
    _require(
        bool(
            layer.obj.LT_execute(
                f"layer.cmap.zmin={zmin:.17g};layer.cmap.zmax={zmax:.17g};layer.cmap.type=1;"
                "layer.cmap.numMajorLevels=101;layer.cmap.numMinorLevels=0;"
                "layer.cmap.linkpal=0;layer.cmap.stretchpal=1;"
                "layer.cmap.flippal=0;layer.cmap.SetLevels(1);"
                "layer.cmap.updateScale();doc -uw;"
            )
        ),
        "Origin rejected the frozen physical-grid color range.",
    )
    color_state = _apply_ramp(op, layer, colors)
    expected_scale = {"numColors": 101, "numMinorLevels": 0, "linkpal": 0, "stretchpal": 1, "flippal": 0}
    actual_scale = {name: float(layer.get_float(f"cmap.{name}")) for name in expected_scale}
    linear_scale_type = float(layer.get_float("cmap.type"))
    _require(
        color_state["zmin"] == zmin and color_state["zmax"] == zmax and actual_scale == expected_scale,
        "Origin physical-grid color range or level configuration failed exact readback.",
    )
    _require(linear_scale_type in {0.0, 1.0}, "Origin physical-grid color scale must remain linear.")
    color_state.update(num_colors=101, level_state=actual_scale, linear_scale_type=linear_scale_type)
    for name, endpoints in limits.items():
        layer.axis(name).set_limits(*endpoints)
        # Proven numeric-label property; no worksheet/category binding is made.
        layer.set_int(f"{name}.label.type", 1)
        actual = tuple(float(layer.get_float(f"{name}.{prop}")) for prop in ("from", "to"))
        _require(actual == endpoints, f"Origin {name.upper()} physical axis limits failed exact readback.")
        _require(layer.get_int(f"{name}.label.type") == 1, "Origin retained a nonnumeric axis label type.")
    # Check again after native plot/scale updates, not only immediately after import.
    _require(np.array_equal(matrix.to_np2d(), values), "Origin plotting changed a source matrix cell.")
    _require(tuple(map(float, matrix.xymap)) == grid.xymap, "Origin plotting changed physical xymap.")
    return {
        "matrix": {
            "range": matrix.lt_range(),
            "xymap": list(actual_mapping),
            "cell_edges": list(edges),
            "x": list(grid.x),
            "y": list(grid.y),
            "values": actual_values.tolist(),
            "source_rows": [list(row) for row in grid.source_rows],
            "rows": values.shape[0],
            "columns": values.shape[1],
            "value_label": value_label,
            "source_values_exact": True,
            "physical_coordinates_exact": True,
        },
        "axes": {
            "x_range": list(limits["x"]),
            "y_range": list(limits["y"]),
            "axis_display_reversed": {name: ends[0] > ends[1] for name, ends in limits.items()},
            "reversed_relative_to_source": {
                name: (limits[name][1] - limits[name][0]) * (coordinates[-1] - coordinates[0]) < 0
                for name, coordinates in (("x", grid.x), ("y", grid.y))
            },
            "explicit_display_limits": {"x": x_range is not None, "y": y_range is not None},
        },
        "color_map": color_state,
        "plot_range": plot.lt_range(),
        "plot_type": 105,
        "editable_plot_count": 1,
        "styling_status": "caller_font_title_geometry_verification_required",
    }


def _grid_scale_labels(lower: float, upper: float) -> tuple[tuple[float, str], ...]:
    values = tuple(map(float, np.linspace(upper, lower, 6)))
    _require(
        all(a > b for a, b in zip(values[:-1], values[1:], strict=True)),
        "The color range needs six distinct tick values.",
    )
    for precision in range(3, 18):
        labels = tuple(f"{value:.{precision}g}" for value in values)
        if len(set(labels)) == len(values):
            return tuple(zip(values, labels, strict=True))
    raise OriginDrawError("The color range cannot be labelled without hiding numeric differences.")


def _read_scale_style(op: Any, expected: dict[str, float]) -> tuple[dict[str, float], list[str]]:
    # Spectrum1.labels.* are nested LabTalk properties. A generic object
    # GetNumProp call can return NaN for them even on a valid graph.
    # On a reopened 2024b graph, evaluating Spectrum1.title first can fail
    # in LT_evaluate. Query the label subtree before the title flag.
    ordered = dict.fromkeys(("labels.font", "labels.fsize", *expected))
    actual = {name: float(op.lt_float(f"spectrum1.{name}")) for name in ordered}
    mismatches = [name for name, value in expected.items() if actual[name] != value]
    if op.get_lt_str("spectrum1.labels.cusfmt") != " ":
        mismatches.append("labels.cusfmt")
    return actual, mismatches


def position_grid_colorbar(
    op: Any,
    graph: Any,
    layer: Any,
    *,
    region: Any,
    font_family: str,
    label_size_pt: float,
) -> dict[str, Any]:
    """Position a native color bar and six source-scale numeric text objects.

    Region width is reserved space, not an exact bar+label bounding-box width:
    Spectrum1 thickness depends on font height. Left/top/height remain frozen.
    The native custom-format blank suppresses unreliable automatic labels;
    six editable page-attached labels retain verified values, text and fonts.
    The caller supplies a separate value/unit title. No data or z levels change.
    """
    expected = {
        name: float(getattr(region, name))
        for name in ("left_percent", "top_percent", "width_percent", "height_percent")
    }
    _require(
        all(map(math.isfinite, expected.values()))
        and expected["left_percent"] >= 0
        and expected["top_percent"] >= 0
        and expected["width_percent"] > 0
        and expected["height_percent"] > 0
        and expected["left_percent"] + expected["width_percent"] <= 100
        and expected["top_percent"] + expected["height_percent"] <= 100,
        "The colorbar region must lie inside the page.",
    )
    _require(
        isinstance(font_family, str)
        and re.fullmatch(r"[A-Za-z][A-Za-z0-9 _-]*", font_family) is not None
        and math.isfinite(label_size_pt)
        and label_size_pt > 0,
        "The colorbar needs a safe font family and finite positive label size.",
    )
    graph.activate()
    layer.activate()
    spectrum = layer.label("Spectrum1")
    _require(spectrum is not None, "The physical-grid Spectrum1 object is missing.")
    _require(
        all(layer.label(f"PhysicalGridScaleValue{index}") is None for index in range(1, 7)),
        "The graph already contains color-scale value labels; preserve them and use a fresh layer.",
    )
    _require(float(layer.get_float("cmap.type")) in {0.0, 1.0}, "The color scale must be linear.")
    lower, upper = _range((layer.get_float("cmap.zmin"), layer.get_float("cmap.zmax")), "color")
    _require(lower < upper and math.isfinite(upper - lower), "The color scale must increase linearly.")
    ticks = _grid_scale_labels(lower, upper)
    style_command = (
        "spectrum1.title=0;spectrum1.show=1;spectrum1.attach=1;spectrum1.revorder=1;"
        "spectrum1.labels.autodisp=0;spectrum1.labels.show=0;"
        f"spectrum1.labels.fsize={label_size_pt:.17g};spectrum1.labels.bold=0;"
        f"spectrum1.labels.font=font({font_family});"
        "spectrum1.levels.major=3;spectrum1.levels.type=1;"
        f"spectrum1.levels.from={lower:.17g};spectrum1.levels.to={upper:.17g};"
        "spectrum1.levels.inc=0;spectrum1.levels.majorticks=6;spectrum1.levels.minorticks=0;"
        'spectrum1.labels.numdisp=6;spectrum1.labels.cusfmt$=" ";'
        "spectrum1.barthick=100;doc -uw;"
    )
    _require(bool(layer.obj.LT_execute(style_command)), "Origin rejected physical-grid colorbar styling.")
    # Ordinary Spectrum1 positions are reset by its native anchor on refresh.
    # Reuse the independently verified SHAP page-position Theme protocol.
    try:
        theme = spectrum.obj.GetTheme()
        dimension = theme.Dimension
        dimension.Units.SetIntValue(7)
        dimension.PosAlignment.SetIntValue(1)
        for name, value in (
            ("Left", expected["left_percent"]), ("Top", expected["top_percent"]),
            ("PosX", expected["left_percent"]), ("PosY", expected["top_percent"]),
            ("Height", expected["height_percent"]),
        ):
            getattr(dimension, name).SetDoubleValue(value)
        theme.Extends.HideHeadLevel.SetIntValue(1)
        theme.Extends.HideTailLevel.SetIntValue(1)
        spectrum.obj.PutTheme(theme)
        layer.obj.LT_execute("spectrum1.barthick=100;doc -uw;")
        actual_theme = spectrum.obj.GetTheme()
        _require(
            int(actual_theme.Dimension.Units.GetIntValue()) == 7
            and int(actual_theme.Dimension.PosAlignment.GetIntValue()) == 1
            and int(actual_theme.Extends.HideHeadLevel.GetIntValue()) == 1
            and int(actual_theme.Extends.HideTailLevel.GetIntValue()) == 1,
            "Origin physical-grid colorbar page anchor failed native readback.",
        )
    except (AttributeError, TypeError, ValueError, RuntimeError) as error:
        raise OriginDrawError("Origin physical-grid colorbar page anchor could not be verified.") from error
    font_code = float(op.lt_float(f"font({font_family})"))
    expected_style = {
        "title": 0,
        "show": 1,
        "attach": 1,
        "revorder": 1,
        "labels.autodisp": 0,
        "labels.show": 0,
        "labels.fsize": label_size_pt,
        "labels.bold": 0,
        "labels.font": font_code,
        "barthick": 100,
        "levels.major": 3, "levels.type": 1, "levels.from": lower, "levels.to": upper,
        "levels.inc": 0, "levels.majorticks": 6, "levels.minorticks": 0, "labels.numdisp": 6,
    }
    _require(math.isfinite(font_code) and font_code > 0, "Origin colorbar font is unavailable.")
    # Applying the native anchor theme may reinstate inherited label settings.
    # Restore the scale once before adding labels, then measure its final geometry.
    actual_style, mismatches = _read_scale_style(op, expected_style)
    reapplied = bool(mismatches)
    if reapplied:
        _require(bool(layer.obj.LT_execute(style_command)), "Origin rejected colorbar style restoration.")
        actual_style, mismatches = _read_scale_style(op, expected_style)
    _require(not mismatches, "Origin colorbar readback failed for " + ", ".join(mismatches) + ".")
    page_width, page_height = float(op.lt_float("page.width")), float(op.lt_float("page.height"))
    _require(
        all(math.isfinite(value) and value > 0 for value in (page_width, page_height)),
        "Origin colorbar page geometry is unavailable.",
    )
    geometry = {
        f"{name}_percent": float(op.lt_float(f"spectrum1.{name}")) / dimension * 100
        for name, dimension in (
            ("left", page_width),
            ("top", page_height),
            ("width", page_width),
            ("height", page_height),
        )
    }
    _require(
        all(
            math.isfinite(geometry[key]) and abs(geometry[key] - value) <= LAYER_GEOMETRY_TOLERANCE_PERCENT
            for key, value in expected.items() if key != "width_percent"
        )
        and math.isfinite(geometry["width_percent"])
        and 0 < geometry["width_percent"] <= expected["width_percent"],
        "Origin physical-grid colorbar geometry differs from the frozen region.",
    )
    from .evidence_renderer import _add_shap_page_label

    labels = []
    bar_right = geometry["left_percent"] + geometry["width_percent"]
    printer_dpi = float(op.lt_float("page.resx"))
    _require(
        math.isfinite(printer_dpi) and printer_dpi > 0,
        "Color labels require a finite positive page DPI.",
    )
    gap_units = label_size_pt / 72 * printer_dpi * 0.45
    for index, (value, text) in enumerate(ticks):
        name = f"PhysicalGridScaleValue{index + 1}"
        label, readback = _add_shap_page_label(
            op, graph, layer, name=name, text=text,
            center_x_percent=bar_right + 2.2,
            center_y_percent=expected["top_percent"] + expected["height_percent"] * index / 5,
            size_pt=label_size_pt, font_family=font_family, bold=False,
        )
        # Align the measured text box, not an estimated character count. A long
        # narrow-range label must be able to use a wider reserved column.
        label.set_float("left", bar_right / 100 * page_width + gap_units)
        op.lt_exec("doc -uw;")
        left = float(label.get_float("left")) / page_width * 100
        right = left + float(label.get_float("width")) / page_width * 100
        top, height = (float(label.get_float(key)) for key in ("top", "height"))
        _require(
            left > bar_right and right <= expected["left_percent"] + expected["width_percent"]
            and math.isclose(
                (top + height / 2) / page_height * 100,
                expected["top_percent"] + expected["height_percent"] * index / 5,
                rel_tol=0, abs_tol=LAYER_GEOMETRY_TOLERANCE_PERCENT,
            ),
            "The numeric color labels do not fit the reserved column; use a wider page gutter.",
        )
        _require(
            str(label.text) == text and label.get_int("attach") == 1,
            "Color-scale text changed on update.",
        )
        readback.update(verify_text_fonts(op, {name: label}, font_family))
        readback.update(verify_text_sizes({name: label}, {name: label_size_pt}))
        for key in ("left", "top", "width", "height"):
            readback[f"{name}.{key}"] = float(label.get_float(key))
        labels.append({"value": value, "text": text, "readback": readback})
    return {
        "geometry": geometry,
        "reserved_region": expected,
        "numeric_labels": labels,
        "label_size_pt": actual_style["labels.fsize"],
        "label_font_code": actual_style["labels.font"],
        "font_code_expected": font_code,
        "object_state": actual_style,
        "style_reapplied": reapplied,
    }


def verify_exported_heatmap_scale(
    op: Any, layer: Any, contract: dict[str, Any], ramp: dict[str, Any],
) -> dict[str, Any]:
    """Observe the saved/exported scale without repairing an already exported graph."""
    layer.activate()
    _, mismatches = _read_scale_style(op, contract["object_state"])
    _require(not mismatches, "Export changed colorbar properties " + ", ".join(mismatches) + ".")
    expected_codes = ramp["origin_codes"]
    _require(
        len(expected_codes) == 101 and float(layer.get_float("cmap.numColors")) == len(expected_codes)
        and float(layer.get_float("cmap.flippal")) == 0
        and float(op.lt_float("layer.cmap.zmin")) == ramp["zmin"]
        and float(op.lt_float("layer.cmap.zmax")) == ramp["zmax"]
        and all(
            float(op.lt_float(f"layer.cmap.color{i}")) == code
            for i, code in enumerate(expected_codes, 1)
        ),
        "Export changed the heatmap color order, levels or limits.",
    )
    width, height = (float(op.lt_float(f"page.{key}")) for key in ("width", "height"))
    _require(all(math.isfinite(v) and v > 0 for v in (width, height)), "Invalid exported page dimensions.")
    geometry = {
        key: float(op.lt_float(f"spectrum1.{key}"))
        for key in ("left", "top", "width", "height")
    }
    for key, actual in geometry.items():
        size = width if key in {"left", "width"} else height
        _require(
            math.isfinite(actual) and (actual > 0 if key in {"width", "height"} else actual >= 0)
            and abs(actual / size * 100 - contract["geometry"][key + "_percent"])
            <= LAYER_GEOMETRY_TOLERANCE_PERCENT,
            f"Export moved the colorbar ({key}).",
        )
    right = geometry["left"] + geometry["width"]
    region = contract["reserved_region"]
    limit = (region["left_percent"] + region["width_percent"]) * width / 100
    labels = contract["numeric_labels"]
    _require(len(labels) == 6, "Missing colorbar tick evidence.")
    previous_bottom = 0.0
    for index, expected in enumerate(labels):
        name = f"PhysicalGridScaleValue{index + 1}"
        label = layer.label(name)
        _require(label is not None and str(label.text) == expected["text"], f"Export changed {name}.")
        left, top, w, h, size, font = (
            float(label.get_float(key)) for key in ("left", "top", "width", "height", "fsize", "font")
        )
        center = geometry["top"] + geometry["height"] * index / 5
        _require(
            all(math.isfinite(v) for v in (left, top, w, h, size, font))
            and label.get_int("attach") == 1 and label.get_int("show") == 1
            and abs(size - contract["label_size_pt"]) <= 0.05 and font == contract["font_code_expected"]
            and right < left < left + w <= min(limit, width) and previous_bottom <= top < top + h <= height
            and abs(top + h / 2 - center) <= height * LAYER_GEOMETRY_TOLERANCE_PERCENT / 100,
            f"Export changed the font, visibility or position of {name}.",
        )
        previous_bottom = top + h
    return {"geometry": geometry, "verified_color_count": len(expected_codes), "verified_labels": len(labels)}
