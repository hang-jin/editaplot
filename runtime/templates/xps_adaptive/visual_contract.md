# XPS Adaptive Visual Contract

## Publication-Informed Audit Boundary

The adaptive XPS template keeps the source spectrum, supplied envelope and
component contributions visually distinct on a white page. The fixed C 1s
template has its own historical styling. For adaptive spectra, preview and
editable output share the same physical profile and role assignments.

- Use Arial with 20 pt axis titles, 17 pt tick labels and a regular 16 pt
  legend at the source page size of 22.31 × 16.82 cm. Check type again at
  the intended final print width.
- Use the bottom and left axes with 1.2 pt strokes. The plotting layer starts
  at 19.5% from the left and 4.5% from the top and spans 77% × 80% of the page.
  The left margin makes room for real count labels and the Y title.
- Display binding energy in the conventional XPS direction: high eV on the left, low eV on the right.
- Compute X and Y axis limits from the actual input data. Keep the source min/max
  unchanged in the analysis record, but add symmetric X display padding equal to
  the smaller of `0.25 × major step` and `3% × source span` (clamp a non-negative
  lower energy bound at zero). This prevents endpoint tick labels and traces from
  touching the page edge without changing the confirmed page/layer geometry.
- Show Y-axis real count coordinates with major ticks and scientific-format labels
  when the input is a scan/fitted spectrum. Do not inherit the fixed C 1s
  "Y labels hidden" rule for this adaptive template.
- Keep Y minor ticks hidden unless a later measured dataset requires them.
- Show X-axis numbers, major ticks, and minor ticks. Tick labels must sit on major ticks.
- Legend entries must come from the source CSV column names, not hard-coded C 1s chemistry labels.
- When the input provides an envelope and up to 300 observations, show every
  measured count as an editable open graphite circle. Use 5 pt up to 120 rows
  and 3.5 pt thereafter. Omit raw-area shading so the component fills remain
  legible. The supplied envelope uses a 2.4 pt red line, individual components
  1.65 pt outlines and a supplied background a 1.2 pt gray line.
- Denser spectra with a supplied fit retain all measurements as a 1.5 pt
  trace. Scans without an envelope use a 2.4 pt line. In these line modes,
  a pale gradient extends to the supplied background or plotted Y floor.
  The default fill transparency is 18%.
- An explicit physical line width requests continuous lines for the raw
  spectrum as well as the supplied curves, consistently in both renderers.
  Read back each requested width and color. For a point series, read back
  the circle shape, open interior, size and edge width.
- Variable component/series columns are drawn as separate colored editable Origin curves, using
  the registered component palette unless a confirmed exact series-to-color mapping is verified.
  Component line colors and component fill colors are intentionally separate:
  darker muted line colors identify each component, while paler related fill
  colors reduce visual mud where fitted peaks overlap. Each component uses an
  internal Origin-only fill baseline and applies a single Origin gradient fill
  to that baseline, with an opaque component line drawn on top. The baseline
  is the detected background column when present and the Y-axis floor otherwise.
  The source CSV is not changed.
- Origin fills follow the fixed `xps_c1s_fit` route: one visible upper curve and
  one invisible `*_FillBase` curve, `set_fill_area(..., type=9)`, `set -pfm 3`,
  `set -p2fm 3`, and `set -paaf 0`. For adaptive measured spectra, explicitly set
  both gradient starts to the target fill color (`set -pfb color`, `set -p2fb color`)
  and both gradient ends to white (`set -pff white`, `set -p2ff white`) so the upper
  side of the filled region keeps color and the lower side retreats toward white.
  The inverse command order makes the visual gradient appear reversed in Origin.
  Do not use
  `*_FillBand###` layered helper columns in this V1 template unless the user
  explicitly re-approves that route after visual inspection.
- Cosmetic style requests never alter the input table, detected column roles, component identity,
  high-to-low binding-energy direction, fill baseline semantics, or the single-region
  `set_fill_area(..., type=9)` / `-pfm 3` API route. Exact colors, widths, transparency, page/aspect,
  and legend settings are independent fields and count as applied only after Origin object readback.
- Residuals are optional. They are detected and preserved in the Origin worksheet,
  but they are not plotted on the main counts axis unless a dedicated residuals
  panel/template is added later.
- Success requires an editable non-empty OPJU, PNG/PDF/TIF exports, Origin readback
  of page/layer/axes/text sizes/visible line widths, and human visual inspection for
  clipping, wrong axes, wrong ticks, obscured data or anomalous lines. If the
  legend covers data, use the outside-right setting and verify its bounds.
