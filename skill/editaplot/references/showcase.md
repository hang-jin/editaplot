# Showcase policy

Create demonstration data and figures that show capability without copying manuscript-specific
data, labels, conclusions, or private template assets.

## Rules

- Use neutral deterministic synthetic data and label it as teaching data.
- Include English and Chinese header examples.
- Cover sparse/dense, realistic small series counts, long labels, error definitions, and ambiguous cases.
- Keep the source table next to each gallery output.
- Generate gallery figures through the same Origin renderer used by customers.
- Run the isolated pre-render `origin-smoke` before a formal gallery render.
- Keep OPJU, PNG, PDF, TIF, plan, validation, and readback for every verified showcase entry.
- Do not use a Python-only mock image as evidence that an Origin route works.

## Current verified public gallery scope

Use the repository's `assets/gallery/gallery-manifest.json` for inventory and display counts.
The public guide uses one representative per template. The homepage features four different
views. Related modes remain available in the reviewed inventory without extra display slots.
Use `examples/gallery/` for the exact source of a displayed figure and
`runtime/templates/<template_id>/data_template.csv` for an input template. Replace prefilled rows and check units and signs.
A gallery image is evidence for its specific example only. Verify the current host and data
before making a new editable project.

## Publication examples

The December 2026 gallery was rendered from the same synthetic source files as the preceding
gallery. For every retained case the saved project was reopened in an independent Origin
session and its PNG matched the original export pixel for pixel. This covers the teaching
fixtures on the tested installation. Check new tables and final physical dimensions separately.

Where useful, show a reader two related examples and explain the choice. Use raw observations
to discuss spread, and use a forest plot for supplied estimates and limits. For XPS distinguish
a comparison of samples from fitted components. For SHAP distinguish an overlay with a
separate group column from aligned importance and distribution panels.

## Newly verified materials and dense-matrix cases

On the Origin 2024b baseline, DSC, NMR, FTIR/IR, XPS multi-spectrum comparison, multi-condition PL,
multi-sample UV–Vis, and the dense 30×30 heatmap have produced editable OPJU plus PNG/PDF/TIF and
passed programmatic readback, SHA-bound human visual QA, and the sanitized public-asset audit.

The public gallery displays only the real Origin-rendered 30×30 dense heatmap. It keeps the full
900-value matrix, hides cell numbers, thins only axis labels, and detaches the colorbar. The smaller
annotated matrix and 40×40 teaching case remain in the retained verification inventory for
regression and audit history, but they are not public-page showcase cards.

The all-in-one poster is an archived promotion asset. It is not embedded in the live bilingual
gallery and is not required to include every newly added verified case.

## 我已验证的三维双密度教学案例

我已经准备了一份原创、确定性的 mixed-wide 教学表：
`examples/gallery/density_ridgeline3d.csv`。四个带单位随访条件各自包含同行、同密度语义和单位的
实线/虚线预计算密度，并且每组只有一个上游提供的 `Focal X`；它只作为 Z=0 基线 locator。
生成器可以重复产生完全相同的数据，不会运行用户数据的 KDE、阈值或交点计算。

该案例已经完成真实 Origin OPJU、PNG/PDF/TIF、完整对象反读和与导出哈希绑定的人工视觉检查，
现登记在 `CASES`，进入公开 verified 路线与页面展示。公开图必须来自同一 Origin renderer；
我仍不会用 Python mock 图代替 Origin 成果。

Add experimental chart images only under an explicit experimental label.

Keep high-series-count cases in automated pressure tests, not in the public hero gallery.
