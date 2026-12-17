from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

RUNTIME_SRC = Path(__file__).resolve().parents[1] / "runtime" / "src"
if str(RUNTIME_SRC) not in sys.path:
    sys.path.insert(0, str(RUNTIME_SRC))

from origin_sciplot.origin_backend.smoke_test import SMOKE_STYLE  # noqa: E402
from origin_sciplot.origin_backend.verify_utils import (  # noqa: E402
    verify_page_and_layer,
)


class FakeGraphObject:
    def __init__(
        self,
        *,
        width_inches: float | None = None,
        height_inches: float | None = None,
    ) -> None:
        self.width_inches = width_inches
        self.height_inches = height_inches

    def GetWidth(self) -> float:
        if self.width_inches is not None:
            return self.width_inches
        return SMOKE_STYLE.page_width_cm / 2.54

    def GetHeight(self) -> float:
        if self.height_inches is not None:
            return self.height_inches
        return SMOKE_STYLE.page_height_cm / 2.54

    def PutWidth(self, _value: float) -> None:
        return None

    def PutHeight(self, _value: float) -> None:
        return None

    def LT_execute(self, _command: str) -> bool:
        return True


class FakeGraph:
    def __init__(
        self,
        *,
        width_inches: float | None = None,
        height_inches: float | None = None,
    ) -> None:
        self.obj = FakeGraphObject(
            width_inches=width_inches,
            height_inches=height_inches,
        )

    def activate(self) -> None:
        return None


class FakeLayerObject:
    def __init__(self, *, command_ok: bool | int = True) -> None:
        self.command_ok = command_ok
        self.commands: list[str] = []

    def LT_execute(self, command: str) -> bool | int:
        self.commands.append(command)
        return self.command_ok


class FakeLayer:
    """Simulate the Origin 2026b bridge symptom reported by a real user."""

    def __init__(
        self,
        *,
        command_ok: bool | int = True,
        bridge_overrides: dict[str, float] | None = None,
    ) -> None:
        self.obj = FakeLayerObject(command_ok=command_ok)
        self.bridge_values = {
            "unit": 1.0,
            "left": 70.06,
            "top": 6.0,
            "width": 78.0,
            "height": 80.0,
            "factor": 1.0,
        }
        self.bridge_values.update(bridge_overrides or {})

    def activate(self) -> None:
        return None

    def get_float(self, name: str) -> float:
        return self.bridge_values[name]

    def set_int(self, _name: str, _value: int) -> None:
        return None

    def set_float(self, _name: str, _value: float) -> None:
        return None


class FakeOrigin:
    def __init__(self, overrides: dict[str, float] | None = None) -> None:
        self.values = {
            "page.width": SMOKE_STYLE.page_width_cm / 2.54 * 600,
            "page.height": SMOKE_STYLE.page_height_cm / 2.54 * 600,
            "page.resx": 600.0,
            "page.resy": 600.0,
            "layer.unit": 1.0,
            "layer.left": 17.0,
            "layer.top": 6.0,
            "layer.width": 78.0,
            "layer.height": 80.0,
            "layer.factor": 1.0,
            # Official `layer -x` order: width, height, left, top.
            "v1": 78.0,
            "v2": 80.0,
            "v3": 17.0,
            "v4": 6.0,
        }
        self.values.update(overrides or {})

    def lt_float(self, expression: str) -> float:
        return self.values[expression]


def test_verify_page_and_layer_accepts_two_agreeing_labtalk_paths_when_bridge_is_stale() -> None:
    geometry = verify_page_and_layer(
        FakeGraph(),
        FakeLayer(),
        origin=FakeOrigin(),
        style=SMOKE_STYLE,
    )

    assert geometry["left_percent"] == pytest.approx(17.0)
    assert geometry["layer_unit"] == pytest.approx(1.0)
    assert geometry["bridge_left_percent"] == pytest.approx(70.06)
    assert geometry["bridge_geometry_consistent"] is False
    assert geometry["geometry_readback_source"] == "labtalk_crosscheck"


def test_verify_page_and_layer_keeps_correct_bridge_as_diagnostic() -> None:
    geometry = verify_page_and_layer(
        FakeGraph(),
        FakeLayer(bridge_overrides={"left": 17.0}),
        origin=FakeOrigin(),
        style=SMOKE_STYLE,
    )

    assert geometry["bridge_geometry_consistent"] is True
    assert geometry["geometry_readback_source"] == "labtalk_crosscheck"


def test_verify_page_and_layer_rejects_disagreeing_labtalk_paths() -> None:
    with pytest.raises(RuntimeError, match="LabTalk layer geometry paths disagree"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(),
            origin=FakeOrigin({"v3": 70.06}),
            style=SMOKE_STYLE,
        )


def test_verify_page_and_layer_rejects_non_percent_layer_unit() -> None:
    with pytest.raises(RuntimeError, match="unit verification failed"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(),
            origin=FakeOrigin({"layer.unit": 0.0}),
            style=SMOKE_STYLE,
        )


def test_verify_page_and_layer_rejects_non_finite_native_readback() -> None:
    with pytest.raises(RuntimeError, match="non-finite"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(),
            origin=FakeOrigin({"v4": math.nan}),
            style=SMOKE_STYLE,
        )


def test_verify_page_and_layer_rejects_non_finite_page_readback() -> None:
    with pytest.raises(RuntimeError, match="page.width"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(),
            origin=FakeOrigin({"page.width": math.nan}),
            style=SMOKE_STYLE,
        )


def test_native_page_dimensions_are_authoritative_when_com_width_is_stale() -> None:
    geometry = verify_page_and_layer(
        FakeGraph(width_inches=17.957 / 2.54), FakeLayer(),
        origin=FakeOrigin(), style=SMOKE_STYLE,
    )
    assert geometry["width_cm"] == pytest.approx(18.0)
    assert geometry["page_bridge_width_cm"] == pytest.approx(17.957)
    assert geometry["page_bridge_geometry_consistent"] is False
    assert geometry["page_geometry_readback_source"] == "labtalk_printer_dots"


@pytest.mark.parametrize("resolution", [0.0, -600.0, math.nan, math.inf])
def test_page_readback_never_guesses_a_printer_resolution(resolution: float) -> None:
    with pytest.raises(RuntimeError, match="page.resx"):
        verify_page_and_layer(FakeGraph(), FakeLayer(), origin=FakeOrigin({"page.resx": resolution}),
                              style=SMOKE_STYLE)


def test_real_native_size_mismatch_is_not_accepted_as_a_bridge_problem() -> None:
    with pytest.raises(RuntimeError, match="page width"):
        verify_page_and_layer(
            FakeGraph(), FakeLayer(), origin=FakeOrigin({"page.width": 17.95 / 2.54 * 600}),
            style=SMOKE_STYLE,
        )


def test_page_bridge_nan_is_only_diagnostic_when_native_units_are_complete() -> None:
    geometry = verify_page_and_layer(FakeGraph(width_inches=math.nan), FakeLayer(),
                                     origin=FakeOrigin(), style=SMOKE_STYLE)
    assert geometry["page_bridge_width_cm"] is None
    assert geometry["width_cm"] == pytest.approx(18.0)


def test_verify_page_and_layer_rejects_failed_layer_x_command() -> None:
    with pytest.raises(RuntimeError, match="layer -x"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(command_ok=False),
            origin=FakeOrigin(),
            style=SMOKE_STYLE,
        )


def test_verify_page_and_layer_rejects_integer_zero_command_result() -> None:
    with pytest.raises(RuntimeError, match="layer -x"):
        verify_page_and_layer(
            FakeGraph(),
            FakeLayer(command_ok=0),
            origin=FakeOrigin(),
            style=SMOKE_STYLE,
        )


def test_layer_x_mapping_uses_width_height_left_top_order() -> None:
    layer = FakeLayer()
    geometry = verify_page_and_layer(
        FakeGraph(), layer, origin=FakeOrigin(), style=SMOKE_STYLE
    )

    assert layer.obj.commands[0] == "v1=NA();v2=NA();v3=NA();v4=NA();layer -x;"
    assert geometry["layer_x_width_percent"] == pytest.approx(78.0)
    assert geometry["layer_x_height_percent"] == pytest.approx(80.0)
    assert geometry["layer_x_left_percent"] == pytest.approx(17.0)
    assert geometry["layer_x_top_percent"] == pytest.approx(6.0)


@pytest.mark.parametrize(
    ("widths", "corrected"),
    [([17.957, 17.957], True), ([17.957, 17.950], False), ([17.7, 17.7], False)],
)
def test_small_native_page_bias_requires_repeatable_measurements_and_final_readback(
    widths: list[float], corrected: bool,
) -> None:
    import re

    op = FakeOrigin({"page.width": 17.957 / 2.54 * 600})
    graph = FakeGraph()
    writes: list[float] = []

    def write(command: str) -> bool:
        width = float(command.split("page.width=(", 1)[1].split("/", 1)[0])
        writes.append(width)
        assert re.search(r"page\.height=\(12/2\.54\)\*page\.resy", command)
        observed = widths[len(writes) - 1] if len(writes) < 3 else width - 0.043
        op.values["page.width"] = observed / 2.54 * 600
        return True

    graph.obj.LT_execute = write
    if corrected:
        result = verify_page_and_layer(graph, FakeLayer(), origin=op, style=SMOKE_STYLE)
        assert result["width_cm"] == pytest.approx(18)
        assert result["page_write_compensation_cm"]["width_cm"] == pytest.approx(0.043)
        assert writes == pytest.approx([18, 18, 18.043])
    else:
        with pytest.raises(RuntimeError, match="page width"):
            verify_page_and_layer(graph, FakeLayer(), origin=op, style=SMOKE_STYLE)
        assert writes == [18, 18, 18]
