# Requirements Traceability Audit

本文件按原始结题要求逐项记录当前交付证据。结论只以当前工作区文件、脚本输出和最终门禁为准。

## 审计结论

当前 BIG_END 结题实施计划已经达到可提交状态：数据集、实验协议、benchmark、harness 工程、TikZ skill、报告、PPTX、复核流程、方法池选择和 strongest/fallback 多模型对照均已有可追踪交付物。最终门禁为 `complete`。

需要在答辩中明确的边界：

- **ConstraintWeave** 是当前真实实验 leaderboard 胜出的主创新方法。
- **ConstraintRouter** 只是后验 selector oracle 提示的未来无泄漏路由方向，不能写成当前可部署方法。
- strongest-model 表是当前环境下的 strongest/fallback 真实运行表，不能写成五家主模型全部直测完成。

## 原始要求到证据

| 原始要求 | 当前状态 | 关键证据 |
|---|---|---|
| 明确数据集怎么做 | 完成 | `data/metadata/benchmark_cases.json` 36 cases；`benchmark/targets/` 36 PNG；`benchmark/redraws/` 20 inherited redraw TeX；`docs/benchmark_schema.md`；`docs/experiment_protocol.md` |
| 明确实验怎么做 | 完成 | `docs/experiment_protocol.md`；`docs/api_experiment_runbook.md`；`scripts/run_benchmark.py`；`scripts/aggregate_runs.py`；`scripts/audit_constraints.py` |
| 完整 benchmark | 完成 | `data/metadata/benchmark_tasks.jsonl` 90 tasks；`data/metadata/benchmark_subset_12.jsonl` 12 representative cases；`runs/smoke_full90_tasks_20260614/aggregate.csv` 90 dry-run coverage rows |
| Harness 工程 | 完成 | `harness/`；`scripts/run_benchmark.py`；`scripts/build_result_tables.py`；`scripts/build_method_leaderboard.py`；`scripts/build_selector_oracle.py`；`scripts/llm_judge_audit.py` |
| TikZ skill，包含模板、workflow、agent 设定，尽量参考 TeXample list | 完成 | `skills/tikz-constraint-harness/SKILL.md`；36 pattern rows；417 TeXample catalog rows；12 local templates；`references/workflows.md`；`references/agent_roles.md` |
| 错误 taxonomy 和评价体系 | 完成 | `docs/benchmark_schema.md`；`docs/experiment_protocol.md`；`skills/tikz-constraint-harness/references/error_taxonomy_repair.md`；CSR/RPR/visual metrics in `harness/image_metrics.py` and report |
| 通过 harness 提升 metric，并解决问题 | 完成 | `runs/main_full36_20260614/aggregate.csv` 216 rows；`report/tables/main_full36_results.tex`；ConstraintWeave compile/render/CSR/RPR = `0.917/0.917/0.844/0.917` |
| 探针实验与根因分析 | 完成 | `docs/probe_analysis/probe_analysis.md`；`report/tables/probe_summary.tex`；`report/figures/probe_study_composite.png`；`report/figures/projection_gap_mechanism.png`；`report/main.tex` 已将根因落到自回归架构、分布式绑定和训练目标错配三层 |
| 创新方法不预设，最终指标最高者为创新方法 | 完成 | `docs/method_leaderboard.md`；`docs/method_leaderboard.json`；current winner is `full_harness`, named **ConstraintWeave** |
| 组合方法如果最好要命名 | 完成 | `report/main.tex` and `docs/project_handoff.md` name `full_harness` as **ConstraintWeave** |
| 其他方法作为对比和消融 | 完成 | `runs/main_full36_20260614/` 6-method main experiment；`runs/ablation_subset12_20260614/` 5 ablations；`report/tables/ablation_subset12_results.tex` |
| 后续人工审核改为 LLM judge | 完成 | `docs/llm_judge_protocol.md`；`scripts/llm_judge_audit.py`；human audit retained only as completed calibration sample |
| 多模型族对照用各家最强模型 | 尽当前通道完成 | `data/metadata/strongest_model_matrix.json`；`docs/strongest_model_smoke.md`；`docs/strongest_model_real.md`；Qwen and primary OpenAI/Anthropic availability caveats documented |
| PPT 使用 ppt-master 并积极使用图片资源 | 完成 | `slides/big_end_final_ppt_ppt169_20260614/` project；`images/image_prompts.json`；`images/image_sources.json`；generated/search images under `images/` |
| PPT 最终交付 PPT 格式 | 完成 | `slides/BIG_END_final_presentation.pptx` is stable final PPTX; final gate shows UI/package health passed; PPT package audit in `docs/final_deliverable_audit.md` |
| LaTeX 报告 | 完成 | `report/main.tex`；`report/main.pdf` compiled with XeLaTeX；PDF is 19 A4 pages |
| 项目交接文档持续维护 | 完成 | `docs/project_handoff.md`；`docs/completion_audit.md`；this traceability audit |

## 当前验证结果

最近一次最终验证命令：

```bash
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete
~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py --python ~/.codex/venvs/codex311/bin/python --require-complete
~/.codex/venvs/codex311/bin/python scripts/build_submission_manifest.py --require-complete
```

最近一次结果：

- final deliverable audit：`106/106` passed，status `complete`
- final gate：`5/5` passed，status `complete`
- submission manifest：`181/181` existing，status `complete`
- PDF：19 A4 pages；LaTeX log has no overfull boxes, undefined references, or citation errors; only local font-shape substitution warnings remain.
- PDF text scan：0 hits for delivery-risk token classes, including project-style limitation heading, temporary figure text, to-do markers and secret-like key patterns.

## 不作为当前完成声明的内容

以下内容属于后续扩展，不影响当前结题交付成立：

- 覆盖全部 revision/text-to-TikZ 任务的真实 API 大规模补跑。
- 在所有厂商主模型都可直连时重新跑完整 strongest-model direct-primary matrix。
- 将 selector oracle 工程化为无 outcome leakage 的 ConstraintRouter。
- 继续搜索更多候选组合方法并刷新 leaderboard。
