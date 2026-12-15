"""The public gallery is browsable before installing analysis dependencies or starting Origin."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skill" / "editaplot" / "scripts"
MANIFEST = ROOT / "assets" / "gallery" / "gallery-manifest.json"


def _run(*args: str, cwd: Path, expected: int = 0) -> dict:
    result = subprocess.run(
        [sys.executable, "-S", str(SCRIPTS / "editaplot.py"), "gallery", *args],
        cwd=cwd,
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "EDITAPLOT_ENGINE_HOME": str(ROOT / "runtime")},
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == expected, result.stderr
    return json.loads(result.stderr if expected else result.stdout)


def test_gallery_only_lists_public_examples_with_local_paths(tmp_path: Path) -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    visible = {row["id"]: row for row in manifest["cases"] if row["display_in_gallery"]}
    payload = _run(cwd=tmp_path)
    assert payload["ok"] and payload["count"] == len(visible)
    assert {item["id"] for item in payload["cases"]} == set(visible)
    assert len({item["template_id"] for item in payload["cases"]}) == len(visible)
    for item in payload["cases"]:
        case = visible[item["id"]]
        assert Path(item["image_path"]) == MANIFEST.parent / f"{item['id']}.png"
        assert Path(item["data_path"]) == ROOT / "examples" / "gallery" / case["data_file"]
        directory = ROOT / "runtime/templates" / case["template_id"]
        assert Path(item["template_path"]) == directory / "data_template.csv"
        assert all(Path(item[key]).is_file() for key in ("image_path", "data_path", "template_path"))


def test_gallery_bilingual_search_and_exact_filters(tmp_path: Path) -> None:
    for text in ("热力图", "HEAT MAP", "ＨＥＡＴＭＡＰ"):
        matches = _run("--query", text, "--group", "patterns", cwd=tmp_path)
        assert "heatmap" in [row["template_id"] for row in matches["cases"]]
    for keyword, route in (
        ("箱线图", "grouped_box"),
        ("森林图", "forest"),
        ("校准曲线", "calibration_curve"),
    ):
        result = _run("--query", keyword, cwd=tmp_path)
        assert [item["template_id"] for item in result["cases"]] == [route]
    for keyword in ("30 × 30 高密度热力图", "30 × 30 heatmap"):
        assert _run("--query", keyword, cwd=tmp_path)["count"] == 1
    assert _run("--query", "×", cwd=tmp_path)["count"] == 0
    matched = _run("--template-id", "xps", cwd=tmp_path)
    assert [item["id"] for item in matched["cases"]] == ["xps-fit"]
    assert _run("--group", "signals", "--query", "xps", cwd=tmp_path)["cases"] == []


@pytest.fixture
def local_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "example repo"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    case = next(row for row in manifest["cases"] if row["id"] == "heatmap-dense-30x30")
    for relative in (
        "runtime/src/origin_sciplot/__init__.py",
        "runtime/src/origin_sciplot/workers/run_template_worker.py",
        "runtime/templates/heatmap/data_template.csv",
        f"examples/gallery/{case['data_file']}",
        f"assets/gallery/{case['id']}.png",
    ):
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    target = repo / MANIFEST.relative_to(ROOT)
    target.write_text(json.dumps({"cases": [case], "display_case_count": 1}), encoding="utf-8")
    return repo


@pytest.mark.parametrize("bad_value", ["../outside.csv", str(Path(ROOT.anchor) / "outside.csv"), None])
def test_gallery_rejects_invalid_sample_paths(local_repo: Path, bad_value: str | None) -> None:
    target = local_repo / MANIFEST.relative_to(ROOT)
    manifest = json.loads(target.read_text(encoding="utf-8"))
    manifest["cases"][0]["data_file"] = bad_value
    target.write_text(json.dumps(manifest), encoding="utf-8")
    response = _run("--engine-home", str(local_repo / "runtime"), cwd=local_repo, expected=2)
    assert response["error"]["code"] == "gallery_manifest_invalid"


def test_gallery_rejects_duplicate_templates(local_repo: Path) -> None:
    target = local_repo / MANIFEST.relative_to(ROOT)
    manifest = json.loads(target.read_text(encoding="utf-8"))
    manifest["cases"] *= 2
    manifest["display_case_count"] = 2
    target.write_text(json.dumps(manifest), encoding="utf-8")
    response = _run("--engine-home", str(local_repo / "runtime"), cwd=local_repo, expected=2)
    assert response["error"]["code"] == "gallery_manifest_invalid"


def test_gallery_reports_missing_sample(local_repo: Path) -> None:
    next((local_repo / "examples/gallery").glob("*.csv")).unlink()
    response = _run("--engine-home", str(local_repo / "runtime"), cwd=local_repo, expected=2)
    assert response["error"]["code"] == "gallery_asset_unavailable"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows launcher integration")
def test_installed_launcher_finds_gallery_from_local_config(tmp_path: Path, local_repo: Path) -> None:
    target = tmp_path / "installed copy"
    scripts = target / "scripts"
    scripts.mkdir(parents=True)
    for file in SCRIPTS.glob("*.py"):
        shutil.copyfile(file, scripts / file.name)
    launcher = target / "editaplot.cmd"
    shutil.copyfile(ROOT / launcher.name, launcher)
    config = {"engine_home": str(local_repo / "runtime")}
    (target / ".editaplot-local.json").write_text(json.dumps(config), encoding="utf-8")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "EDITAPLOT_PYTHON": sys.executable}
    env.pop("EDITAPLOT_ENGINE_HOME", None)
    result = subprocess.run(
        [str(launcher), "gallery", "--template-id", "heatmap"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    item = json.loads(result.stdout)["cases"][0]
    assert Path(item["image_path"]) == local_repo / "assets/gallery/heatmap-dense-30x30.png"
