# 按科研问题选图

[回到首页](../README.md) · [English](gallery.en.md) · 45 个模板

点图放大。**示例 CSV** 是图中的数据。使用 **填写模板** 时，请替换预填行，核对单位和正负号。

[光谱与热分析](#spectra) · [荧光与时序信号](#signals) · [分布与组间差异](#groups) · [模型评估与解释](#models) · [组成与流向](#flows) · [关系、矩阵与趋势](#patterns) · [电化学与三维曲线](#electrochem)

> 问 Codex「用 EditaPlot 按这张图展示我的表格。先核对列名和单位，等我确认再画。」

<a name="spectra"></a>

## 光谱与热分析

比较样品时共用横轴。展示分峰时，请另给背景、包络和各组分。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/xrd-multi.png"><img src="../assets/gallery/xrd-multi.png" width="420" alt="XRD 多谱线对比"></a><br>
      <strong>XRD 多谱线对比</strong>
      <br><a href="../examples/gallery/xrd_multi.csv">示例 CSV</a> · <a href="../runtime/templates/xrd/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/uv-vis-tauc.png"><img src="../assets/gallery/uv-vis-tauc.png" width="420" alt="UV–Vis 吸收谱与 Tauc 插图"></a><br>
      <strong>UV–Vis 吸收谱与 Tauc 插图</strong>
      <br><a href="../examples/gallery/uv_vis_tauc.csv">示例 CSV</a> · <a href="../runtime/templates/uv_vis/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 7 张 · 光谱与热分析</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/xps-fit.png"><img src="../assets/gallery/xps-fit.png" width="420" alt="XPS 原始谱与已提供的分峰"></a><br>
      <strong>XPS 原始谱与已提供的分峰</strong>
      <br><a href="../examples/gallery/xps_fit.csv">示例 CSV</a> · <a href="../runtime/templates/xps/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/xps-comparison.png"><img src="../assets/gallery/xps-comparison.png" width="420" alt="XPS 多样品谱线对比"></a><br>
      <strong>XPS 多样品谱线对比</strong>
      <br><a href="../examples/gallery/xps_compare.csv">示例 CSV</a> · <a href="../runtime/templates/xps_compare/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/pl-trpl.png"><img src="../assets/gallery/pl-trpl.png" width="420" alt="TRPL 衰减与已有拟合"></a><br>
      <strong>TRPL 衰减与已有拟合</strong>
      <br><a href="../examples/gallery/pl_trpl.csv">示例 CSV</a> · <a href="../runtime/templates/pl/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/ftir-temperature-series.png"><img src="../assets/gallery/ftir-temperature-series.png" width="420" alt="FTIR 红外光谱温度序列"></a><br>
      <strong>FTIR 红外光谱温度序列</strong>
      <br><a href="../examples/gallery/ftir_temperature_series.csv">示例 CSV</a> · <a href="../runtime/templates/ftir/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/nmr-comparison.png"><img src="../assets/gallery/nmr-comparison.png" width="420" alt="¹⁹F NMR 核磁共振谱对比"></a><br>
      <strong>¹⁹F NMR 核磁共振谱对比</strong>
      <br><a href="../examples/gallery/nmr_comparison.csv">示例 CSV</a> · <a href="../runtime/templates/nmr/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/xas-profiles.png"><img src="../assets/gallery/xas-profiles.png" width="420" alt="XAS 吸收谱对比"></a><br>
      <strong>XAS 吸收谱对比</strong>
      <br><a href="../examples/gallery/xas_profiles.csv">示例 CSV</a> · <a href="../runtime/templates/xas/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="bottom">
      <a href="../assets/gallery/dsc-multi.png"><img src="../assets/gallery/dsc-multi.png" width="420" alt="DSC 多样品热流曲线"></a><br>
      <strong>DSC 多样品热流曲线</strong>
      <br><a href="../examples/gallery/dsc_multi.csv">示例 CSV</a> · <a href="../runtime/templates/dsc/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="signals"></a>

## 荧光与时序信号

用 G、S 坐标看寿命分布，用时间、频率和已计算的功率看时频变化。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/flim-phasor.png"><img src="../assets/gallery/flim-phasor.png" width="420" alt="FLIM 荧光寿命相量图"></a><br>
      <strong>FLIM 荧光寿命相量图</strong>
      <br><a href="../examples/gallery/flim_phasor.csv">示例 CSV</a> · <a href="../runtime/templates/flim_phasor/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/time-frequency.png"><img src="../assets/gallery/time-frequency.png" width="420" alt="时频图与已计算功率矩阵"></a><br>
      <strong>时频图与已计算功率矩阵</strong>
      <br><a href="../examples/gallery/time_frequency.csv">示例 CSV</a> · <a href="../runtime/templates/time_frequency/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 2 张 · 荧光与时序信号</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/signal-stack.png"><img src="../assets/gallery/signal-stack.png" width="420" alt="多通道信号与共同幅度尺"></a><br>
      <strong>多通道信号与共同幅度尺</strong>
      <br><a href="../examples/gallery/signal_stack.csv">示例 CSV</a> · <a href="../runtime/templates/signal_stack/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/event-raster.png"><img src="../assets/gallery/event-raster.png" width="420" alt="事件栅格与空试次"></a><br>
      <strong>事件栅格与空试次</strong>
      <br><a href="../examples/gallery/event_raster.csv">示例 CSV</a> · <a href="../runtime/templates/event_raster/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="groups"></a>

## 分布与组间差异

有单次观测就保留原始点。只有汇总值时，请标明误差列代表 SD、SEM 还是区间。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-grouped-box.png"><img src="../assets/gallery/medical-grouped-box.png" width="420" alt="分组箱线图与原始观测点"></a><br>
      <strong>分组箱线图与原始观测点</strong>
      <br><a href="../examples/gallery/grouped_box_medical.csv">示例 CSV</a> · <a href="../runtime/templates/grouped_box/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/forest-intervals.png"><img src="../assets/gallery/forest-intervals.png" width="420" alt="森林图与效应量置信区间"></a><br>
      <strong>森林图与效应量置信区间</strong>
      <br><a href="../examples/gallery/forest_intervals.csv">示例 CSV</a> · <a href="../runtime/templates/forest/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 7 张 · 分布与组间差异</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-raincloud.png"><img src="../assets/gallery/medical-raincloud.png" width="420" alt="雨云图与原始观测点"></a><br>
      <strong>雨云图与原始观测点</strong>
      <br><a href="../examples/gallery/medical_raincloud.csv">示例 CSV</a> · <a href="../runtime/templates/raincloud/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/violin-distributions.png"><img src="../assets/gallery/violin-distributions.png" width="420" alt="小提琴图与分布对比"></a><br>
      <strong>小提琴图与分布对比</strong>
      <br><a href="../examples/gallery/violin_distributions.csv">示例 CSV</a> · <a href="../runtime/templates/violin/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/histogram-frozen-bins.png"><img src="../assets/gallery/histogram-frozen-bins.png" width="420" alt="固定分箱直方图"></a><br>
      <strong>固定分箱直方图</strong>
      <br><a href="../examples/gallery/histogram_values.csv">示例 CSV</a> · <a href="../runtime/templates/histogram/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/raw-observations.png"><img src="../assets/gallery/raw-observations.png" width="420" alt="原始观测点与中位数"></a><br>
      <strong>原始观测点与中位数</strong>
      <br><a href="../examples/gallery/raw_observations.csv">示例 CSV</a> · <a href="../runtime/templates/raw_summary/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/bar-error-groups.png"><img src="../assets/gallery/bar-error-groups.png" width="420" alt="分组柱状图与 SD 误差棒"></a><br>
      <strong>分组柱状图与 SD 误差棒</strong>
      <br><a href="../examples/gallery/bar_grouped_error.csv">示例 CSV</a> · <a href="../runtime/templates/bar/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/horizontal-long-labels.png"><img src="../assets/gallery/horizontal-long-labels.png" width="420" alt="长标签横向条形图"></a><br>
      <strong>长标签横向条形图</strong>
      <br><a href="../examples/gallery/horizontal_long_labels.csv">示例 CSV</a> · <a href="../runtime/templates/horizontal_bar/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="bottom">
      <a href="../assets/gallery/line-error.png"><img src="../assets/gallery/line-error.png" width="420" alt="趋势折线图与 SD 误差棒"></a><br>
      <strong>趋势折线图与 SD 误差棒</strong>
      <br><a href="../examples/gallery/line_error.csv">示例 CSV</a> · <a href="../runtime/templates/line_error/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="models"></a>

## 模型评估与解释

用已计算的坐标或统计量评估模型。解释单个特征还需要逐样本的 SHAP 值。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-roc.png"><img src="../assets/gallery/medical-roc.png" width="420" alt="模型 ROC 曲线"></a><br>
      <strong>模型 ROC 曲线</strong>
      <br><a href="../examples/gallery/medical_roc.csv">示例 CSV</a> · <a href="../runtime/templates/diagnostic_curve/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-confusion.png"><img src="../assets/gallery/medical-confusion.png" width="420" alt="分类混淆矩阵"></a><br>
      <strong>分类混淆矩阵</strong>
      <br><a href="../examples/gallery/medical_confusion.csv">示例 CSV</a> · <a href="../runtime/templates/confusion_matrix/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 5 张 · 模型评估与解释</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-calibration.png"><img src="../assets/gallery/medical-calibration.png" width="420" alt="校准曲线与实际比例"></a><br>
      <strong>校准曲线与实际比例</strong>
      <br><a href="../examples/gallery/medical_calibration.csv">示例 CSV</a> · <a href="../runtime/templates/calibration_curve/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-decision.png"><img src="../assets/gallery/medical-decision.png" width="420" alt="DCA 决策曲线与净获益"></a><br>
      <strong>DCA 决策曲线与净获益</strong>
      <br><a href="../examples/gallery/medical_decision.csv">示例 CSV</a> · <a href="../runtime/templates/decision_curve/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-agreement.png"><img src="../assets/gallery/medical-agreement.png" width="420" alt="Bland–Altman 一致性图"></a><br>
      <strong>Bland–Altman 一致性图</strong>
      <br><a href="../examples/gallery/medical_bland_altman.csv">示例 CSV</a> · <a href="../runtime/templates/bland_altman/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/shap-dashboard-blue-red.png"><img src="../assets/gallery/shap-dashboard-blue-red.png" width="420" alt="SHAP 重要性、分组贡献与蜂群"></a><br>
      <strong>SHAP 重要性、分组贡献与蜂群</strong>
      <br><a href="../examples/gallery/shap_dashboard.csv">示例 CSV</a> · <a href="../runtime/templates/shap_dashboard/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="bottom">
      <a href="../assets/gallery/medical-shap.png"><img src="../assets/gallery/medical-shap.png" width="420" alt="SHAP 特征贡献汇总"></a><br>
      <strong>SHAP 特征贡献汇总</strong>
      <br><a href="../examples/gallery/medical_shap_summary.csv">示例 CSV</a> · <a href="../runtime/templates/shap_summary/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="flows"></a>

## 组成与流向

比较总量用绝对堆叠，比较占比先确认分母。追踪流向需要来源、去向和权重。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/sankey-flow.png"><img src="../assets/gallery/sankey-flow.png" width="420" alt="四阶段桑基图"></a><br>
      <strong>四阶段桑基图</strong>
      <br><a href="../examples/gallery/sankey_four_stage.csv">示例 CSV</a> · <a href="../runtime/templates/sankey/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/percent-composition.png"><img src="../assets/gallery/percent-composition.png" width="420" alt="百分比堆叠组成图"></a><br>
      <strong>百分比堆叠组成图</strong>
      <br><a href="../examples/gallery/percent_composition.csv">示例 CSV</a> · <a href="../runtime/templates/percent_stacked_bar/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 3 张 · 组成与流向</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/stacked-composition.png"><img src="../assets/gallery/stacked-composition.png" width="420" alt="绝对值堆叠组成图"></a><br>
      <strong>绝对值堆叠组成图</strong>
      <br><a href="../examples/gallery/stacked_composition.csv">示例 CSV</a> · <a href="../runtime/templates/stacked_bar/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/pie-five-parts.png"><img src="../assets/gallery/pie-five-parts.png" width="420" alt="少类别饼图"></a><br>
      <strong>少类别饼图</strong>
      <br><a href="../examples/gallery/pie_five_parts.csv">示例 CSV</a> · <a href="../runtime/templates/pie/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="bottom">
      <a href="../assets/gallery/circular-network.png"><img src="../assets/gallery/circular-network.png" width="420" alt="多阶段有向加权环形网络图"></a><br>
      <strong>多阶段有向加权环形网络图</strong>
      <br><a href="../examples/gallery/circular_network.csv">示例 CSV</a> · <a href="../runtime/templates/circular_network/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="patterns"></a>

## 关系、矩阵与趋势

成对测量用散点，第三个数值可编码为面积。矩阵请保留行列标签。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/heatmap-dense-30x30.png"><img src="../assets/gallery/heatmap-dense-30x30.png" width="420" alt="30 × 30 高密度热力图"></a><br>
      <strong>30 × 30 高密度热力图</strong>
      <br><a href="../examples/gallery/heatmap_dense_30x30.csv">示例 CSV</a> · <a href="../runtime/templates/heatmap/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/bubble-indexed-size.png"><img src="../assets/gallery/bubble-indexed-size.png" width="420" alt="气泡图与样本量"></a><br>
      <strong>气泡图与样本量</strong>
      <br><a href="../examples/gallery/bubble_indexed_size.csv">示例 CSV</a> · <a href="../runtime/templates/bubble/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 4 张 · 关系、矩阵与趋势</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/scatter-dense.png"><img src="../assets/gallery/scatter-dense.png" width="420" alt="多组密集散点图"></a><br>
      <strong>多组密集散点图</strong>
      <br><a href="../examples/gallery/scatter_dense.csv">示例 CSV</a> · <a href="../runtime/templates/scatter/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/trend-progression.png"><img src="../assets/gallery/trend-progression.png" width="420" alt="多系列进展折线图"></a><br>
      <strong>多系列进展折线图</strong>
      <br><a href="../examples/gallery/trend_progression.csv">示例 CSV</a> · <a href="../runtime/templates/trend/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/medical-longitudinal.png"><img src="../assets/gallery/medical-longitudinal.png" width="420" alt="配对纵向轨迹"></a><br>
      <strong>配对纵向轨迹</strong>
      <br><a href="../examples/gallery/medical_paired.csv">示例 CSV</a> · <a href="../runtime/templates/paired_trajectory/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/radar-multimetric.png"><img src="../assets/gallery/radar-multimetric.png" width="420" alt="多指标雷达图"></a><br>
      <strong>多指标雷达图</strong>
      <br><a href="../examples/gallery/radar_multimetric.csv">示例 CSV</a> · <a href="../runtime/templates/radar/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

<a name="electrochem"></a>

## 电化学与三维曲线

请核对 CV 的电流与电流密度、EIS 的 Zimag 与 −Zimag。三维条件轴还需要单位。

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/cv-cycles.png"><img src="../assets/gallery/cv-cycles.png" width="420" alt="CV 循环伏安曲线"></a><br>
      <strong>CV 循环伏安曲线</strong>
      <br><a href="../examples/gallery/cv_cycles.csv">示例 CSV</a> · <a href="../runtime/templates/cv/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/trajectory3d.png"><img src="../assets/gallery/trajectory3d.png" width="420" alt="三维多条件 Nyquist 轨迹"></a><br>
      <strong>三维多条件 Nyquist 轨迹</strong>
      <br><a href="../examples/gallery/trajectory3d.csv">示例 CSV</a> · <a href="../runtime/templates/trajectory3d/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

<details>
<summary>再看 3 张 · 电化学与三维曲线</summary>

<table>
  <tr>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/lsv-multi.png"><img src="../assets/gallery/lsv-multi.png" width="420" alt="LSV 线性扫描曲线"></a><br>
      <strong>LSV 线性扫描曲线</strong>
      <br><a href="../examples/gallery/lsv_multi.csv">示例 CSV</a> · <a href="../runtime/templates/lsv/data_template.csv">填写模板</a>
    </td>
    <td width="50%" align="center" valign="bottom">
      <a href="../assets/gallery/eis-nyquist.png"><img src="../assets/gallery/eis-nyquist.png" width="420" alt="EIS Nyquist 阻抗图"></a><br>
      <strong>EIS Nyquist 阻抗图</strong>
      <br><a href="../examples/gallery/eis_nyquist.csv">示例 CSV</a> · <a href="../runtime/templates/eis/data_template.csv">填写模板</a>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="bottom">
      <a href="../assets/gallery/density-ridgeline3d.png"><img src="../assets/gallery/density-ridgeline3d.png" width="420" alt="三维双密度与基线标记"></a><br>
      <strong>三维双密度与基线标记</strong>
      <br><a href="../examples/gallery/density_ridgeline3d.csv">示例 CSV</a> · <a href="../runtime/templates/density_ridgeline3d/data_template.csv">填写模板</a>
    </td>
  </tr>
</table>

</details>

这 45 张图选自 54 份验证资产。全部采用合成教学数据，由 Origin 2024b 实机生成，已检查 OPJU、PNG、PDF、TIF、对象反读与图面。示例不代表实验或临床结论。
