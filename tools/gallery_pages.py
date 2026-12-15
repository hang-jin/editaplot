"""Build the bilingual guide and homepage selections from reviewed gallery records."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class Section:
    slug: str
    zh: str
    en: str
    hint_zh: str
    hint_en: str
    routes: tuple[str, ...]


# First two routes stay open. Put close alternatives in the expandable comparison.
SECTIONS = (
    Section(
        "spectra",
        "光谱与热分析",
        "Spectra and thermal analysis",
        "比较样品时共用横轴。展示分峰时，请另给背景、包络和各组分。",
        "Share the X axis across samples. Supply background, envelope and components for fitted peaks.",
        ("xrd", "uv_vis", "xps", "xps_compare", "pl", "ftir", "nmr", "xas", "dsc"),
    ),
    Section(
        "signals",
        "荧光与时序信号",
        "Fluorescence and signals",
        "用 G、S 坐标看寿命分布，用时间、频率和已计算的功率看时频变化。",
        "Use G and S coordinates for lifetime distributions or time, frequency and supplied power for maps.",
        ("flim_phasor", "time_frequency", "signal_stack", "event_raster"),
    ),
    Section(
        "groups",
        "分布与组间差异",
        "Distributions and uncertainty",
        "有单次观测就保留原始点。只有汇总值时，请标明误差列代表 SD、SEM 还是区间。",
        "Keep individual observations when available. For summaries, identify SD, SEM or interval bounds.",
        (
            "grouped_box",
            "forest",
            "raincloud",
            "violin",
            "histogram",
            "raw_summary",
            "bar",
            "horizontal_bar",
            "line_error",
        ),
    ),
    Section(
        "models",
        "模型评估与解释",
        "Model evaluation and interpretation",
        "用已计算的坐标或统计量评估模型。解释单个特征还需要逐样本的 SHAP 值。",
        "Use precomputed coordinates or metrics for evaluation and per-sample SHAP values for attribution.",
        (
            "diagnostic_curve",
            "confusion_matrix",
            "calibration_curve",
            "decision_curve",
            "bland_altman",
            "shap_dashboard",
            "shap_summary",
        ),
    ),
    Section(
        "flows",
        "组成与流向",
        "Composition and flow",
        "比较总量用绝对堆叠，比较占比先确认分母。追踪流向需要来源、去向和权重。",
        "Compare amounts or shares. Check the denominator. Flows need source, target and weight.",
        ("sankey", "percent_stacked_bar", "stacked_bar", "pie", "circular_network"),
    ),
    Section(
        "patterns",
        "关系、矩阵与趋势",
        "Relationships, matrices and trends",
        "成对测量用散点，第三个数值可编码为面积。矩阵请保留行列标签。",
        "Use paired values for scatter, a third for bubble size and labeled rows and columns for maps.",
        ("heatmap", "bubble", "scatter", "trend", "paired_trajectory", "radar"),
    ),
    Section(
        "electrochem",
        "电化学与三维曲线",
        "Electrochemistry and 3D curves",
        "请核对 CV 的电流与电流密度、EIS 的 Zimag 与 −Zimag。三维条件轴还需要单位。",
        "Check CV current vs. current density and EIS Zimag vs. −Zimag. Include units on 3D axes.",
        ("cv", "trajectory3d", "lsv", "eis", "density_ridgeline3d"),
    ),
)

FEATURED = ("xps", "shap_dashboard", "raincloud", "circular_network")
START = "<!-- gallery:start -->"
END = "<!-- gallery:end -->"

# Captions describe the supplied table, not operations inferred from it.
CAPTIONS = {
    "xrd": ("XRD 多谱线对比", "XRD diffraction patterns"),
    "xps_compare": ("XPS 多样品谱线对比", "XPS spectra by sample"),
    "xas": ("XAS 吸收谱对比", "XAS absorption spectra"),
    "nmr": ("¹⁹F NMR 核磁共振谱对比", "¹⁹F NMR spectra"),
    "dsc": ("DSC 多样品热流曲线", "DSC heat flow by sample"),
    "ftir": ("FTIR 红外光谱温度序列", "FTIR spectra by temperature"),
    "flim_phasor": ("FLIM 荧光寿命相量图", "FLIM phasor distribution"),
    "cv": ("CV 循环伏安曲线", "Cyclic voltammetry"),
    "eis": ("EIS Nyquist 阻抗图", "EIS Nyquist plot"),
    "lsv": ("LSV 线性扫描曲线", "Linear sweep voltammetry"),
    "time_frequency": ("时频图与已计算功率矩阵", "Precomputed time–frequency power"),
    "signal_stack": ("多通道信号与共同幅度尺", "Multichannel traces on a shared amplitude scale"),
    "event_raster": ("事件栅格与空试次", "Event raster including empty trials"),
    "grouped_box": ("分组箱线图与原始观测点", "Grouped boxplots with raw observations"),
    "forest": ("森林图与效应量置信区间", "Forest plot with confidence intervals"),
    "violin": ("小提琴图与分布对比", "Violin plots by group"),
    "histogram": ("固定分箱直方图", "Histogram with fixed bins"),
    "raw_summary": ("原始观测点与中位数", "Raw observations and medians"),
    "bar": ("分组柱状图与 SD 误差棒", "Grouped bars with SD error bars"),
    "horizontal_bar": ("长标签横向条形图", "Horizontal bars with long labels"),
    "diagnostic_curve": ("模型 ROC 曲线", "ROC curves"),
    "confusion_matrix": ("分类混淆矩阵", "Confusion matrix"),
    "calibration_curve": ("校准曲线与实际比例", "Calibration curve"),
    "decision_curve": ("DCA 决策曲线与净获益", "Decision curves and net benefit"),
    "bland_altman": ("Bland–Altman 一致性图", "Bland–Altman agreement plot"),
    "sankey": ("四阶段桑基图", "Four-stage Sankey diagram"),
    "percent_stacked_bar": ("百分比堆叠组成图", "Percentage composition"),
    "stacked_bar": ("绝对值堆叠组成图", "Stacked amounts"),
    "pie": ("少类别饼图", "Shares of a total"),
    "heatmap": ("30 × 30 高密度热力图", "30 × 30 heatmap"),
    "bubble": ("气泡图与样本量", "Bubble size by sample count"),
    "scatter": ("多组密集散点图", "Dense scatter by group"),
    "trend": ("多系列进展折线图", "Progress across stages"),
    "paired_trajectory": ("配对纵向轨迹", "Paired longitudinal trajectories"),
    "radar": ("多指标雷达图", "Radar chart across metrics"),
    "trajectory3d": ("三维多条件 Nyquist 轨迹", "3D Nyquist trajectories by position"),
    "xps": ("XPS 原始谱与已提供的分峰", "XPS with supplied fit components"),
    "shap_dashboard": ("SHAP 重要性、分组贡献与蜂群", "SHAP importance, groups and beeswarm"),
    "raincloud": ("雨云图与原始观测点", "Raincloud with raw observations"),
    "circular_network": ("多阶段有向加权环形网络图", "Directed networks across stages"),
    "shap_summary": ("SHAP 特征贡献汇总", "SHAP feature contribution summary"),
    "pl": ("TRPL 衰减与已有拟合", "TRPL decay with supplied fits"),
    "line_error": ("趋势折线图与 SD 误差棒", "Trends with SD error bars"),
    "uv_vis": ("UV–Vis 吸收谱与 Tauc 插图", "UV–Vis absorption with supplied Tauc inset"),
    "density_ridgeline3d": ("三维双密度与基线标记", "3D paired densities with baseline markers"),
}

Record = dict[str, object]


def enrich(records: list[Record], registry: dict[str, Record], root: Path) -> None:
    routes = [route for section in SECTIONS for route in section.routes]
    if len(routes) != len(set(routes)):
        raise ValueError("Repeated template in gallery sections")
    sections = {route: section for section in SECTIONS for route in section.routes}
    visible = [record for record in records if record["display_in_gallery"]]
    actual = Counter(str(registry[str(record["id"])]["template_id"]) for record in visible)
    if actual != Counter(routes):
        raise ValueError(
            f"Check gallery coverage: missing={Counter(routes) - actual}, extra={actual - Counter(routes)}"
        )
    if len({r["sha256"] for r in visible}) != len(visible):
        raise ValueError("Duplicate visible gallery image")
    for record in records:
        case = registry[str(record["id"])]
        route = str(case["template_id"])
        sample = str(case["data_file"])
        section = sections[route]
        if not (root / "runtime/templates" / route / "data_template.csv").is_file():
            raise ValueError(f"Missing input template for {route}")
        if Path(sample).name != sample or not (root / "examples/gallery" / sample).is_file():
            raise ValueError(f"Missing gallery sample for {route}")
        record.update(
            template_id=route, data_file=sample, group=section.slug, group_zh=section.zh, group_en=section.en
        )
        if record["display_in_gallery"] and route in CAPTIONS:
            record["title_zh"], record["title_en"] = CAPTIONS[route]


def cards(items: list[Record], lang: str, *, home: bool = False) -> str:
    prefix = "" if home else "../"
    label = "示例 CSV" if lang == "zh" else "Sample CSV"
    blank = "填写模板" if lang == "zh" else "Input template"
    lines = ["<table>"]
    for index, record in enumerate(items):
        if index % 2 == 0:
            lines.append("  <tr>")
        title = escape(str(record[f"title_{lang}"]))
        image = f"{prefix}assets/gallery/{record['id']}.png"
        span = 'colspan="2"' if index % 2 == 0 and index == len(items) - 1 else 'width="50%"'
        lines.extend(
            [
                f'    <td {span} align="center" valign="bottom">',
                f'      <a href="{image}"><img src="{image}" width="420" alt="{title}"></a><br>',
                f"      <strong>{title}</strong>",
            ]
        )
        if "template_id" in record:
            route = record["template_id"]
            data = f"{prefix}examples/gallery/{record['data_file']}"
            template = f"{prefix}runtime/templates/{route}/data_template.csv"
            lines.append(f'      <br><a href="{data}">{label}</a> · <a href="{template}">{blank}</a>')
        lines.append("    </td>")
        if index % 2 or index == len(items) - 1:
            lines.append("  </tr>")
    return "\n".join([*lines, "</table>"])


def pages(records: list[Record], lang: str, *, curated: bool = True) -> tuple[str, str]:
    zh = lang == "zh"
    visible = [r for r in records if r["display_in_gallery"]]
    if not curated:
        heading = "按问题选图" if zh else "A quick first-choice guide"
        return f"# {heading}\n\n{cards(visible, lang)}\n", ""
    by_route = {str(r["template_id"]): r for r in visible}
    count = len(visible)
    lines = [
        "# 按科研问题选图" if zh else "# Choose a figure by research question",
        (
            f"[回到首页](../README.md) · [English](gallery.en.md) · {count} 个模板"
            if zh
            else f"[Home](../README.en.md) · [中文](gallery.md) · {count} templates"
        ),
        (
            "点图放大。**示例 CSV** 是图中的数据。使用 **填写模板** 时，请替换预填行，核对单位和正负号。"
            if zh
            else "Open a figure or its **Sample CSV**. When using the **Input template**, "
            "replace prefilled rows and check units and signs. Expand each section for more views."
        ),
        (" · ".join(f"[{s.zh if zh else s.en}](#{s.slug})" for s in SECTIONS)),
        (
            "> 问 Codex「用 EditaPlot 按这张图展示我的表格。先核对列名和单位，等我确认再画。」"
            if zh
            else "> Try asking Codex “Use EditaPlot to show my table like this example. "
            "Check the columns, units and missing details first. Wait for confirmation before plotting.”"
        ),
    ]
    for section in SECTIONS:
        title = section.zh if zh else section.en
        items = [by_route[route] for route in section.routes]
        more = f"再看 {len(items) - 2} 张" if zh else f"See {len(items) - 2} more"
        lines.extend(
            [
                f'<a name="{section.slug}"></a>',
                f"## {title}",
                section.hint_zh if zh else section.hint_en,
                cards(items[:2], lang),
                f"<details>\n<summary>{more} · {title}</summary>",
                cards(items[2:], lang),
                "</details>",
            ]
        )
    lines.append(
        f"这 {count} 张图选自 {len(records)} 份验证资产。全部采用合成教学数据，由 Origin 2024b 实机生成，"
        "已检查 OPJU、PNG、PDF、TIF、对象反读与图面。示例不代表实验或临床结论。"
        if zh
        else f"These {count} examples come from {len(records)} assets. All use synthetic data "
        "rendered in Origin 2024b with OPJU, PNG, PDF, TIF, object readback and visual review. "
        "They make no experimental or clinical claims."
    )
    intro = (
        f"从 **{count} 个模板**中选了四种不同的画法。点图放大，或打开下方的表格，看看需要准备哪些列。"
        if zh
        else f"Four views from **{count} templates**. Open an image to zoom in or inspect its table below."
    )
    gallery = "docs/gallery.md" if zh else "docs/gallery.en.md"
    links = " · ".join(f"[{s.zh if zh else s.en}]({gallery}#{s.slug})" for s in SECTIONS)
    note = (
        "图由 **Origin 实机** 使用合成教学数据生成，不代表实验或临床结论。"
        if zh
        else "Rendered in **Origin** using synthetic teaching data. No experimental or clinical claims."
    )
    home = "\n\n".join(
        [START, intro, cards([by_route[k] for k in FEATURED], lang, home=True), note, links, END]
    )
    return "\n\n".join(lines) + "\n", home


def write_pages(root: Path, records: list[Record], *, curated: bool = True) -> None:
    (root / "docs").mkdir(exist_ok=True)
    for lang, suffix in (("zh", ""), ("en", ".en")):
        guide, home = pages(records, lang, curated=curated)
        (root / f"docs/gallery{suffix}.md").write_text(guide, encoding="utf-8", newline="\n")
        if curated:
            path = root / f"README{suffix}.md"
            text = path.read_text(encoding="utf-8")
            if text.count(START) != 1 or text.count(END) != 1 or text.index(START) >= text.index(END):
                raise ValueError(f"Expected one marked gallery in {path.name}")
            updated = text.split(START)[0] + home + text.split(END)[1]
            path.write_text(updated, encoding="utf-8", newline="\n")
