# EditaPlot 开发指引

EditaPlot 是本地 Codex Skill。用户提供表格和科研问题，确认方案后由本机 Origin 生成可编辑工程。维护现有产品，保留中英文入口和命令行兼容性。

## 接手与变更

1. 用 `git status -sb` 和 `git worktree list` 确认分支与在途改动。发布前核对远端目标。旧对话、计划和本地台账可提供线索，当前行为以源码、可复现实验和对应提交的检查结果为准。
2. 按任务选入口。用户交互约定在 `skill/editaplot/SKILL.md`，命令与参数在同目录的 `scripts/`。数据理解、预览和 Origin 适配在 `runtime/src/origin_sciplot/`，各模板的输入与执行约定在 `runtime/templates/`。先定位已有实现和相关测试，再决定修改范围。
3. 说明用户能观察到的改进与验收方法。复杂任务按可独立验证的部分推进，记录尚未验证的范围。避免将某个模型版本、个人电脑路径或临时任务清单写入通用提示词。

## 科学与产品边界

- 保持源文件只读。区分原始观测、已计算统计量与视觉编码。涉及单位、区间、拟合和组别的歧义应在冻结方案前澄清，不能凭图补造数据。
- 仅管理产品启动的 Origin 实例。遵守 `skill/editaplot/references/origin-safety.md`。离线测试、预览、真实绘图和保存后重开验证分别报告。
- 公共画廊使用已审查的合成数据和实机导出。核对 `tools/build_showcase.py`、画廊清单及模板状态，确保同一模板只展示一个代表案例。保留其他验证资产和来源记录。用 `python tools/sync_public_gallery.py --pages-only` 从已核准清单更新中英文页面，检查图片、样表和导航。
- 新公开素材须按 `CONTRIBUTING.md` 与 `docs/release-boundaries.md` 完成来源和人工复核。不要把自动测试或模型目检记作作者签核。

## 验证与发布

- 先运行相关的 `python -m pytest tests/...`，覆盖正常输入、失败路径和回归。运行时变更按需执行 `python tools/build_runtime_manifest.py` 并审查差异。新增素材另查 `ASSET_PROVENANCE.md`。
- 发布前按 `.github/workflows/tests.yml` 运行 Ruff 和全量 pytest。仅暂存本次改动，运行 `git diff --cached --check` 和 `python tools/verify_public_release.py`。严格审计读取 Git 索引，候选检查不能代替它。
- 发布时保留用户数据、参考图、OPJU、日志和本机路径在本地。核对 GitHub 目标提交和对应 Windows 检查，说明本次验证的平台、实机范围及剩余限制。
