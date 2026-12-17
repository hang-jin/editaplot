from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

RUNTIME_SRC = Path(__file__).resolve().parents[1] / "runtime" / "src"
if str(RUNTIME_SRC) not in sys.path:
    sys.path.insert(0, str(RUNTIME_SRC))

from origin_sciplot.origin_backend import smoke_test as smoke_module  # noqa: E402
from origin_sciplot.origin_backend.capabilities import ConnectionMode, parse_origin_version  # noqa: E402
from origin_sciplot.origin_backend.safe_errors import (  # noqa: E402
    OriginDrawError,
    OriginEnvironmentError,
    OriginExportError,
)
from origin_sciplot.origin_backend.smoke_test import (  # noqa: E402
    READY_COMMAND,
    SMOKE_STAGES,
    run_origin_smoke,
)

PRIVATE_ORIGIN_PATH = "\\".join(
    (f"{chr(67)}:", "Users", "Somebody", "Private Origin")
)
PRIVATE_DETAIL = f"{PRIVATE_ORIGIN_PATH} HRESULT 0x80004005"
EXPECTED_ARTIFACTS = {
    "result.opju",
    "result.png",
    "result.pdf",
    "result.tif",
    "environment_report.json",
    "origin_verify_report.json",
    "compatibility-report.json",
}


class FakeEnvironment:
    def to_dict(self) -> dict[str, Any]:
        return {
            "origin_version": "10.15",
            "origin_version_raw": 10.150132,
            "origin_product": "2024b",
            "origin_compatibility_status": "verified",
            "originpro_version": "1.1.15",
            "originext_version": "1.2.5",
            "python_version": "3.10.11",
            "python_architecture_bits": 64,
            "connection_mode": "new_isolated",
            "session_ownership": "editaplot",
        }


class FakeAxis:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail

    @property
    def limits(self) -> tuple[float, float, float]:
        if self.fail:
            raise RuntimeError(PRIVATE_DETAIL)
        return (0.0, 10.0, 2.0)

    @property
    def scale(self) -> int:
        return 1


class FakeLayer:
    def __init__(self, fail_stage: str | None, events: list[Any]) -> None:
        self.fail_stage = fail_stage
        self.events = events

    def add_plot(self, sheet: Any, y: str, x: str, *, type: str) -> object:
        del sheet
        self.events.append(("add_plot", y, x, type))
        return object()

    def rescale(self) -> None:
        self.events.append("rescale")

    def axis(self, name: str) -> FakeAxis:
        self.events.append(("axis", name))
        return FakeAxis(fail=self.fail_stage == "readback" and name == "x")


class FakeGraph:
    def __init__(self, fail_stage: str | None, events: list[Any]) -> None:
        self.layer = FakeLayer(fail_stage, events)

    def __getitem__(self, index: int) -> FakeLayer:
        assert index == 0
        return self.layer


class FakeSheet:
    def __init__(self, events: list[Any]) -> None:
        self.events = events

    def from_list(
        self,
        column: int,
        data: list[float],
        *,
        lname: str,
        axis: str,
    ) -> None:
        self.events.append(("from_list", column, tuple(data), lname, axis))


class FakeBook:
    def __init__(self, events: list[Any]) -> None:
        self.sheet = FakeSheet(events)

    def __getitem__(self, index: int) -> FakeSheet:
        assert index == 0
        return self.sheet


class FakeOrigin:
    def __init__(self, fail_stage: str | None, events: list[Any]) -> None:
        self.fail_stage = fail_stage
        self.events = events

    def path(self, kind: str) -> str:
        self.events.append(("path", kind))
        if self.fail_stage == "read_program_path":
            raise RuntimeError(PRIVATE_DETAIL)
        return PRIVATE_ORIGIN_PATH

    def lt_exec(self, command: str) -> bool:
        self.events.append(("lt_exec", command))
        if self.fail_stage == "ready":
            raise RuntimeError(PRIVATE_DETAIL)
        return True

    def new_book(self, kind: str, name: str) -> FakeBook:
        self.events.append(("new_book", kind, name))
        if self.fail_stage == "create_book":
            raise RuntimeError(PRIVATE_DETAIL)
        return FakeBook(self.events)

    def new_graph(self, name: str, *, template: str) -> FakeGraph:
        self.events.append(("new_graph", name, template))
        if self.fail_stage == "create_graph":
            raise RuntimeError(PRIVATE_DETAIL)
        return FakeGraph(self.fail_stage, self.events)

    def save(self, path: str) -> bool:
        self.events.append(("save", Path(path).name))
        if self.fail_stage == "save_project":
            raise RuntimeError(PRIVATE_DETAIL)
        Path(path).write_bytes(b"editable-origin-project")
        return True


class FakeSessionContext:
    def __init__(
        self,
        *,
        keep_open: bool,
        connection_mode: ConnectionMode,
        fail_stage: str | None,
        events: list[Any],
    ) -> None:
        self.keep_open = keep_open
        self.connection_mode = connection_mode
        self.fail_stage = fail_stage
        self.events = events
        self.op = FakeOrigin(fail_stage, events)
        self.environment = FakeEnvironment()

    def __enter__(self) -> FakeSessionContext:
        self.events.append(
            ("session_enter", self.keep_open, self.connection_mode.value)
        )
        if self.fail_stage == "activate":
            try:
                raise RuntimeError(PRIVATE_DETAIL)
            except RuntimeError as cause:
                raise OriginEnvironmentError(
                    "Origin Automation connection failed",
                    code="origin_instance_start_failed",
                    stage="create_instance",
                ) from cause
        if self.fail_stage == "read_version":
            try:
                raise RuntimeError(PRIVATE_DETAIL)
            except RuntimeError as cause:
                raise OriginEnvironmentError(
                    "Origin version could not be read",
                    code="origin_version_read_failed",
                    stage="read_version",
                ) from cause
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        del exc, tb
        self.events.append(("session_exit", exc_type is None))
        if self.fail_stage == "cleanup":
            raise RuntimeError(PRIVATE_DETAIL)


class FakeSessionFactory:
    def __init__(self, fail_stage: str | None = None) -> None:
        self.fail_stage = fail_stage
        self.events: list[Any] = []

    def __call__(
        self,
        *,
        keep_open: bool,
        connection_mode: ConnectionMode,
    ) -> FakeSessionContext:
        self.events.append(
            ("session_factory", keep_open, connection_mode.value)
        )
        return FakeSessionContext(
            keep_open=keep_open,
            connection_mode=connection_mode,
            fail_stage=self.fail_stage,
            events=self.events,
        )


def _install_exporter(
    monkeypatch: pytest.MonkeyPatch,
    *,
    fail: bool = False,
) -> None:
    def fake_export(
        origin: Any,
        graph: Any,
        output_png: Path,
        output_pdf: Path,
        output_tif: Path,
    ) -> dict[str, bool]:
        del origin, graph
        if fail:
            raise RuntimeError(PRIVATE_DETAIL)
        output_png.write_bytes(b"png")
        output_pdf.write_bytes(b"pdf")
        output_tif.write_bytes(b"tif")
        return {"png": True, "pdf": True, "tif": True}

    monkeypatch.setattr(smoke_module, "export_graph", fake_export)

    def fake_style(origin: Any, *_args: Any) -> dict[str, Any]:
        if origin.fail_stage == "style_graph":
            raise RuntimeError(PRIVATE_DETAIL)
        return {
            "style_profile": {"font_family": "Arial"},
            "axis_style": {
                "font_code_expected": 1,
                "x.label.font": 1,
                "y.label.font": 1,
            },
            "legend_absent_after": True,
        }

    monkeypatch.setattr(smoke_module, "_style_smoke_graph", fake_style)


def test_smoke_success_requires_complete_artifacts_and_readback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    factory = FakeSessionFactory()
    _install_exporter(monkeypatch)
    output_dir = tmp_path / "origin-smoke"

    result = run_origin_smoke(output_dir, session_factory=factory)

    assert result["status"] == "passed"
    assert {path.name for path in output_dir.iterdir()} == EXPECTED_ARTIFACTS
    for name in ("result.opju", "result.png", "result.pdf", "result.tif"):
        assert (output_dir / name).stat().st_size > 0

    verify = json.loads((output_dir / "origin_verify_report.json").read_text("utf-8"))
    assert set(verify["origin_axis_state"]) == {"x", "y"}
    assert verify["program_path_readback"] == {
        "detected": True,
        "value_included": False,
    }
    assert verify["origin_style_state"]["legend_absent_after"] is True
    assert verify["capability_probe"] == {
        "available_capabilities": [
            "axis_readback",
            "core_2d",
            "editable_opju",
            "pdf_export",
            "png_export",
            "text_readback",
            "tif_export",
        ],
        "unavailable_capabilities": [],
        "probe_complete": False,
    }

    compatibility = json.loads(
        (output_dir / "compatibility-report.json").read_text("utf-8")
    )
    assert compatibility["status"] == "passed"
    assert compatibility["capability_probe"] == verify["capability_probe"]
    assert [item["name"] for item in compatibility["stages"]] == list(SMOKE_STAGES)
    assert all(item["status"] == "passed" for item in compatibility["stages"])
    read_version = next(
        item for item in compatibility["stages"] if item["name"] == "read_version"
    )
    assert read_version["origin_version"] == "10.15"
    assert read_version["origin_version_raw"] == pytest.approx(10.150132)
    assert ("lt_exec", READY_COMMAND) in factory.events

    serialized_reports = " ".join(
        path.read_text("utf-8")
        for path in output_dir.glob("*.json")
    )
    assert PRIVATE_DETAIL not in serialized_reports
    assert "Somebody" not in serialized_reports


@pytest.mark.parametrize(
    ("failed_stage", "expected_error"),
    [
        ("activate", OriginEnvironmentError),
        ("read_version", OriginEnvironmentError),
        ("read_program_path", OriginEnvironmentError),
        ("ready", OriginEnvironmentError),
        ("create_book", OriginDrawError),
        ("create_graph", OriginDrawError),
        ("style_graph", OriginDrawError),
        ("save_project", OriginDrawError),
        ("export", OriginExportError),
        ("readback", OriginDrawError),
        ("cleanup", OriginEnvironmentError),
    ],
)
def test_each_smoke_stage_failure_is_structured_and_redacted(
    failed_stage: str,
    expected_error: type[Exception],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    factory = FakeSessionFactory(failed_stage)
    _install_exporter(monkeypatch, fail=failed_stage == "export")
    output_dir = tmp_path / failed_stage

    with pytest.raises(expected_error) as raised:
        run_origin_smoke(output_dir, session_factory=factory)

    assert PRIVATE_DETAIL not in str(raised.value)
    report_text = (output_dir / "compatibility-report.json").read_text("utf-8")
    assert PRIVATE_DETAIL not in report_text
    assert "Somebody" not in report_text
    assert "0x80004005" not in report_text

    report = json.loads(report_text)
    assert report["status"] == "failed"
    failed_records = [
        item for item in report["stages"] if item["status"] == "failed"
    ]
    assert [item["name"] for item in failed_records] == [failed_stage]
    assert report["privacy"] == {
        "raw_exception_included": False,
        "hresult_included": False,
        "program_path_included": False,
    }


def test_compatibility_report_preserves_redacted_activation_cleanup_diagnostics(
    tmp_path: Path,
) -> None:
    diagnostics = {
        "primary_activation_code": "origin_com_server_execution_failed",
        "primary_activation_stage": "create_instance",
        "cleanup_error_code": "origin_com_activation_access_denied",
        "cleanup_error_stage": "cleanup_partial_instance",
    }

    class CleanupFailureContext:
        def __enter__(self) -> None:
            raise OriginEnvironmentError(
                "Origin startup cleanup failed",
                code="origin_activation_cleanup_failed",
                stage="cleanup_partial_instance",
                diagnostics=diagnostics,
            )

        def __exit__(self, *_args: object) -> None:
            return None

    def factory(**_kwargs: object) -> CleanupFailureContext:
        return CleanupFailureContext()

    output_dir = tmp_path / "cleanup-diagnostics"
    with pytest.raises(OriginEnvironmentError) as raised:
        run_origin_smoke(output_dir, session_factory=factory)

    assert raised.value.diagnostics == diagnostics
    report_text = (output_dir / "compatibility-report.json").read_text("utf-8")
    report = json.loads(report_text)
    assert report["error"]["diagnostics"] == diagnostics
    assert "0x80080005" not in report_text
    assert "0x80070005" not in report_text
    assert "Private" not in report_text


def test_smoke_outputs_stay_inside_requested_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    factory = FakeSessionFactory()
    _install_exporter(monkeypatch)
    working_dir = tmp_path / "working"
    working_dir.mkdir()
    monkeypatch.chdir(working_dir)
    output_dir = tmp_path / "isolated" / "smoke"

    result = run_origin_smoke(output_dir, session_factory=factory)

    assert not any((working_dir / name).exists() for name in EXPECTED_ARTIFACTS)
    for key in (
        "opju",
        "png",
        "pdf",
        "tif",
        "environment_report",
        "origin_verify_report",
        "compatibility_report",
    ):
        assert Path(result[key]).resolve().parent == output_dir.resolve()


def test_smoke_output_permission_failure_is_structured(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output_dir = tmp_path / "blocked-smoke"
    original_mkdir = Path.mkdir

    def deny_target(path: Path, *args: object, **kwargs: object) -> None:
        if path == output_dir.resolve():
            raise PermissionError(13, "injected smoke output denial")
        original_mkdir(path, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", deny_target)

    with pytest.raises(OriginEnvironmentError) as raised:
        run_origin_smoke(output_dir)

    assert raised.value.code == "smoke_output_write_permission_denied"
    assert raised.value.stage == "prepare_output"
    assert "injected smoke output denial" not in str(raised.value)
    assert "another writable smoke directory" in str(raised.value)


def test_smoke_forwards_keep_open_and_uses_isolated_session(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    factory = FakeSessionFactory()
    _install_exporter(monkeypatch)

    run_origin_smoke(
        tmp_path / "keep-open",
        keep_open=True,
        session_factory=factory,
    )

    assert factory.events[0] == ("session_factory", True, "new_isolated")
    assert ("session_enter", True, "new_isolated") in factory.events
    assert ("session_exit", True) in factory.events


@pytest.mark.parametrize(
    ("check", "text_failed"),
    [
        ("axis_setup", False),
        ("title_setup", False),
        ("page_layer_readback", False),
        ("plot_width_readback", False),
        ("title_bounds", False),
        ("title_visibility", False),
        ("title_text_readback", True),
        ("title_size_readback", True),
        ("title_font_readback", True),
    ],
)
def test_style_failure_reports_only_the_observed_capability(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, check: str, text_failed: bool,
) -> None:
    factory = FakeSessionFactory()

    def fail(*_args: Any) -> None:
        with smoke_module._style_check(check):
            raise RuntimeError(PRIVATE_DETAIL)

    monkeypatch.setattr(smoke_module, "_style_smoke_graph", fail)
    with pytest.raises(OriginDrawError) as caught:
        run_origin_smoke(tmp_path / "smoke", session_factory=factory)
    raw = (tmp_path / "smoke" / "compatibility-report.json").read_text("utf-8")
    assert PRIVATE_DETAIL not in raw and "Somebody" not in raw and "0x80004005" not in raw
    report = json.loads(raw)
    assert caught.value.code == "origin_smoke_style_graph_failed"
    assert report["error"]["diagnostics"] == {"style_check": check}
    stages = {item["name"]: item for item in report["stages"]}
    assert stages["style_graph"]["style_check"] == check
    assert stages["save_project"]["status"] == stages["export"]["status"] == "pending"
    probe = report["capability_probe"]
    assert probe["available_capabilities"] == ["core_2d"]
    assert probe["unavailable_capabilities"] == (["text_readback"] if text_failed else [])


def test_unknown_style_failure_does_not_identify_an_unobserved_capability() -> None:
    with pytest.raises(OriginDrawError) as caught, smoke_module._style_check("private_name"):
        raise RuntimeError(PRIVATE_DETAIL)
    error = smoke_module._stable_stage_error("style_graph", caught.value)
    assert error.diagnostics == {}
    stages = smoke_module._new_stage_records()
    smoke_module._mark_failed(stages, "style_graph", error)
    assert not smoke_module._capability_probe_from_stages(stages).unavailable_capabilities


class TitleObject:
    def __init__(self) -> None:
        self.values = {"width": 12.0, "height": 5.0}
        self.text = ""

    def set_int(self, key: str, value: int) -> None:
        self.values[key] = value

    def set_float(self, key: str, value: float) -> None:
        self.values[key] = value

    def get_int(self, key: str) -> int:
        return int(self.values[key])

    def get_float(self, key: str) -> float:
        return self.values[key]


class TitleLayer:
    def __init__(self) -> None:
        self.obj = self
        self.titles = {"XB": TitleObject(), "YL": TitleObject()}
        self.refreshes = 0
        self.axis_values: dict[str, float] = {}

    def label(self, key: str) -> TitleObject | None:
        return self.titles.get(key)

    def axis(self, name: str) -> Any:
        return self

    def set_limits(self, *_args: float) -> None:
        pass

    def set_int(self, key: str, value: int) -> None:
        self.axis_values[key] = value

    def set_float(self, key: str, value: float) -> None:
        self.axis_values[key] = value

    def get_int(self, key: str) -> int:
        return int(self.axis_values[key])

    def get_float(self, key: str) -> float:
        return self.axis_values[key]

    def LT_execute(self, command: str) -> bool:
        if command == "doc -uw;":
            self.refreshes += 1
            return True
        # A bridge may return false even though the object setters have taken effect.
        return False

    def lt_float(self, expression: str) -> float:
        assert expression.startswith("font(")
        return 12.0


def test_font_assignment_uses_final_readback_even_if_command_returns_false() -> None:
    layer = TitleLayer()
    code = smoke_module._setup_smoke_axes(layer, layer)
    assert smoke_module._read_smoke_axes(layer, code)["x.label.color"] == 1
    layer.axis_values["x.label.color"] = 3
    with pytest.raises(RuntimeError, match="colour"):
        smoke_module._read_smoke_axes(layer, code)


def test_delayed_uppercase_titles_are_resolved_together_after_one_update(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    layer = TitleLayer()
    old = layer.titles["XB"]
    del layer.titles["YL"]

    def refresh(command: str) -> bool:
        assert command == "doc -uw;"
        layer.refreshes += 1
        layer.titles = {"XB": TitleObject(), "YL": TitleObject(), "YR": TitleObject()}
        return True

    monkeypatch.setattr(layer, "LT_execute", refresh)
    found = smoke_module.resolve_axis_titles(layer, right=True)
    assert found["x_title"] is layer.titles["XB"] and found["x_title"] is not old
    assert found["y2_title"] is layer.titles["YR"]
    assert layer.refreshes == 1


def test_absent_title_stops_after_one_refresh() -> None:
    layer = TitleLayer()
    del layer.titles["XB"]
    with pytest.raises(RuntimeError, match="axis titles"):
        smoke_module.resolve_axis_titles(layer)
    assert layer.refreshes == 1


@pytest.mark.parametrize(
    ("reset", "failure"),
    [
        ("once", None), ("always", "title_text_readback"), ("clip", "title_bounds"),
        ("font", "title_font_readback"), ("nan", "title_size_readback"), ("hidden", "title_visibility"),
    ],
)
def test_smoke_checks_live_title_objects_and_limits_reapplication(
    reset: str, failure: str | None, monkeypatch: pytest.MonkeyPatch,
) -> None:
    layer = TitleLayer()
    page = {
        "page_width_dots": 1200.0, "page_height_dots": 800.0,
        "left_percent": 17.0, "top_percent": 6.0, "width_percent": 78.0, "height_percent": 80.0,
    }

    def refresh(command: str) -> bool:
        if command != "doc -uw;":
            return False
        layer.refreshes += 1
        previous = layer.titles["XB"]
        fresh = TitleObject()
        fresh.values.update(previous.values)
        fresh.text = previous.text
        layer.titles["XB"] = fresh
        if reset == "always" or (reset == "once" and layer.refreshes == 1):
            fresh.text = PRIVATE_DETAIL
        elif reset == "clip":
            fresh.values["left"] = -1
        elif reset == "font":
            fresh.values["font"] = 44
        elif reset == "nan":
            fresh.values["fsize"] = float("nan")
        elif reset == "hidden":
            fresh.values["show"] = 0
        return True

    monkeypatch.setattr(layer, "LT_execute", refresh)
    monkeypatch.setattr(smoke_module, "verify_page_and_layer", lambda *_a, **_kw: page)
    if failure is None:
        result = smoke_module._style_and_verify_titles(layer, layer, layer, 12, page)
        assert result["title_reapplied"] is True
        assert result["title_objects"]["x_title"]["text"] == r"\b(Independent variable)"
    else:
        with pytest.raises(OriginDrawError) as caught:
            smoke_module._style_and_verify_titles(layer, layer, layer, 12, page)
        assert caught.value.diagnostics == {"style_check": failure}
    assert layer.refreshes == 2


@pytest.mark.parametrize("release", ["9.90", "9.95"])
def test_origin_2022_style_write_failure_keeps_version_and_leaves_text_unprobed(
    release: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    version = parse_origin_version(release)
    environment = FakeEnvironment().to_dict()
    environment.update(
        origin_version=release,
        origin_version_raw=version.raw_numeric,
        origin_product=version.product_label,
        origin_compatibility_status=version.compatibility_status,
    )
    monkeypatch.setattr(FakeEnvironment, "to_dict", lambda self: environment)
    monkeypatch.setattr(smoke_module, "_setup_smoke_page", lambda *_args: 0)

    def fail_setter(*_args: Any) -> None:
        raise RuntimeError(PRIVATE_DETAIL)

    monkeypatch.setattr(smoke_module, "_setup_smoke_axes", fail_setter)
    with pytest.raises(OriginDrawError):
        run_origin_smoke(tmp_path / "check", session_factory=FakeSessionFactory())

    report = json.loads((tmp_path / "check" / "compatibility-report.json").read_text("utf8"))
    stages = {step["name"]: step for step in report["stages"]}
    assert stages["read_version"]["origin_product"] == ("2022" if release == "9.90" else "2022b")
    assert not stages["read_version"]["blocks_render"]
    assert stages["create_graph"]["status"] == "passed"
    assert stages["style_graph"]["style_check"] == "axis_setup"
    assert report["capability_probe"]["unavailable_capabilities"] == []
    assert report["status"] == "failed"
    assert not report["artifacts"]["result.opju"]["generated"]
