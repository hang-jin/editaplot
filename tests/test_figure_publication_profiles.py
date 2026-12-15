"""Check links between scientific meaning, layout, preview and native gallery approval."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "runtime/src"), str(ROOT / "tools")]

from build_asset_provenance import review_record  # noqa: E402
from origin_sciplot.circular_network_layout import edge_label_centers  # noqa: E402
from origin_sciplot.origin_backend.categorical_renderer import _pie_legend_text  # noqa: E402
from origin_sciplot.scientific_preview import _build_scientific_preview_figure  # noqa: E402
from origin_sciplot.scientific_visual import (  # noqa: E402
    matrix_colors,
    matrix_limits,
    series_palette_colors,
)
from origin_sciplot.scientific_workflow import prepare_scientific  # noqa: E402
from origin_sciplot.semantic_analysis import propose_prepared_semantics  # noqa: E402

CASES = json.loads((ROOT / "assets/gallery/gallery-manifest.json").read_text(encoding="utf-8"))["cases"]


def case_for(route):
    record = next(r for r in CASES if r["display_in_gallery"] and r["template_id"] == route)
    return prepare_scientific(ROOT / "examples/gallery" / record["data_file"], route)


@pytest.mark.parametrize("route", ["ftir", "dsc", "pl", "nmr", "xps_compare", "xrd", "cv", "lsv", "xas"])
def test_spectral_legends_cannot_cover_peaks(route):
    prepared = case_for(route)
    spec = prepared.plot_spec
    style = spec.display_plan.figure_style
    assert style.open_axes and style.profile_name.endswith("-external-legend")
    figure = _build_scientific_preview_figure(prepared)
    canvas = FigureCanvasAgg(figure)
    canvas.draw()
    axis = figure.axes[0]
    assert not axis.spines["top"].get_visible()
    assert not axis.spines["right"].get_visible()
    legend = axis.get_legend().get_window_extent(canvas.get_renderer())
    assert legend.x0 > axis.get_window_extent().x1
    assert legend.x1 <= figure.bbox.x1
    assert prepared.source_sha256 == hashlib.sha256(Path(prepared.source_path).read_bytes()).hexdigest()


def test_matrix_scale_direction_and_center_are_semantic():
    assert matrix_limits("matrix_counts", 2, 71) == (0, 71)
    assert matrix_limits("matrix_signed", -1, 4) == (-4, 4)
    assert matrix_limits("matrix_signed", -4, 1) == (-4, 4)
    assert matrix_limits("matrix_counts", 0, 0) == (0, 0.5)
    assert matrix_colors("matrix_signed")[50] == "#F7F7F3"
    for key in ("matrix_ocean", "matrix_counts"):
        colors = matrix_colors(key)
        assert len(colors) == len(set(colors)) == 101
        rgb = np.array([list(bytes.fromhex(c[1:])) for c in colors]) / 255
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        assert np.all(np.diff(linear @ [0.2126, 0.7152, 0.0722]) < 0)


@pytest.mark.parametrize("route", ["heatmap", "confusion_matrix"])
def test_matrix_and_six_numeric_keys_share_the_exact_color_range(route):
    figure = _build_scientific_preview_figure(case_for(route))
    axis, scale = figure.axes
    image = axis.images[0]
    assert image.cmap.N == 101
    assert axis.get_position().x1 < scale.get_position().x0
    np.testing.assert_allclose(scale.get_yticks(), np.linspace(*image.get_clim(), 6))


def test_all_pie_categories_have_distinct_point_keys_and_colors():
    labels = ("A", "B", "C", "D", "E")
    assert _pie_legend_text(labels).splitlines() == [
        rf"\L(1,{i}) {name}" for i, name in enumerate(labels, 1)
    ]
    assert _pie_legend_text(("Sample 5%", "A\nB")).splitlines() == [r"\L(1,1) Sample 5％", r"\L(1,2) A B"]
    spec = case_for("pie").plot_spec
    assert len(set(series_palette_colors(spec.display_plan.figure_style.palette_name, 5))) == 5


def test_edge_labels_leave_curve_anchors_without_changing_coordinates():
    layout = case_for("circular_network").plot_spec.network_layout
    before = layout.to_dict()
    for panel in layout.panels:
        centers = edge_label_centers(panel)
        assert centers == edge_label_centers(panel)
        assert len(centers) == len(set(centers)) == len(panel.edges)
        for edge, (x, y) in zip(panel.edges, centers, strict=True):
            assert 0.09 <= np.hypot(x - edge.label_anchor.x, y - edge.label_anchor.y) <= 0.24
    assert layout.to_dict() == before


def test_calibration_counts_are_bound_secondary_evidence():
    prepared = case_for("calibration_curve")
    wrapped = SimpleNamespace(
        template_id=prepared.template_id, source_columns=prepared.source_columns,
        confidence=prepared.confidence, requires_confirmation=prepared.requires_confirmation,
        confirmation_reasons=prepared.confirmation_reasons, payload=prepared,
    )
    proposal = propose_prepared_semantics(wrapped).to_dict()
    counts = next(item for item in proposal["data_items"] if item["semantic_role"] == "count")
    assert counts["disposition"] == "render_secondary"
    assert any(counts["item_id"] in item["data_item_ids"] for item in proposal["figure_elements"])


def test_approval_is_not_reused_when_one_image_changes():
    manifest = json.loads((ROOT / "assets/provenance-manifest.json").read_text(encoding="utf-8"))
    review = manifest["human_review"]
    records = manifest["assets"]
    digest, day = review["asset_set_sha256"], review["reviewed_on"]
    assert review_record(records, digest, day) == review
    next(row for row in records if row["path"].startswith("assets/gallery/"))["sha256"] = "0" * 64
    changed = review_record(records, digest, day)
    assert changed["decision"] == "pending_author_review"
    assert changed["reviewed_on"] is None
