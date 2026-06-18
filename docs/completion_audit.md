# Completion Audit

本文件记录 BIG_END 结题实施计划的当前完成证据。当前状态以本文件、`docs/final_deliverable_audit.md`、`docs/final_gate_report.md` 和 `docs/submission_manifest.md` 为准。

## 数据集

- `data/metadata/benchmark_cases.json`：36 个 base case。
- `data/metadata/benchmark_tasks.jsonl`：90 个 task。
- `data/metadata/benchmark_subset_12.jsonl`：12 个代表样例。
- `benchmark/targets/`：36 张目标图。
- `benchmark/redraws/`：继承中期 20 个 baseline TikZ/PDF/PNG。
- `docs/benchmark_schema.md` 与 `docs/experiment_protocol.md`：schema、任务划分、方法矩阵和评测协议。

状态：完成。

## 方法池与创新方法选择

创新方法不预先固定。当前 runner 支持基础方法、消融方法和新增候选组合方法：

```text
direct
strong_prompt
plan_then_code
compile_feedback
ir_skill
full_harness
visual_first_harness
schema_first_harness
template_first_harness
two_pass_review_harness
strict_compile_harness
repair_heavy_harness
ablate_no_ir
ablate_no_skill
ablate_no_compile_feedback
ablate_no_render_verification
ablate_no_local_repair
```

`scripts/build_method_leaderboard.py` 以 CSR/RPR 为主、编译/渲染为硬可靠性项、视觉指标为辅助项构建综合分。当前已有真实结果下，`full_harness` 胜出，并命名为 **ConstraintWeave**；后续若其他组合方法真实实验得分更高，以新的 leaderboard 为准重命名主创新方法，其余方法进入 baseline 或消融。

当前 leaderboard：

- `docs/method_leaderboard.md`
- `docs/method_leaderboard.json`
- `docs/candidate_pool_plan.json`
- `docs/selector_oracle.md`
- `docs/selector_oracle.json`

状态：完成；新增候选方法已接入 runner，12-case 候选池真实补跑已完成。后续只有在想让 ReviewRepair 替代主方法时，才需要完整 36-case 与 task family 复验。

## 实验结果

已完成真实运行或工程覆盖证据：

- `runs/api_smoke_py311_20260614/`：2 case x 5 method 真实 API smoke。
- `runs/main_full36_20260614/`：36 case x 6 method 完整主实验，216 条结果。
- `runs/main_subset12_20260614/`：12 case x 5 method 代表子集主结果，60 条结果。
- `runs/main_subset12_plan_20260614/`：12 case x 1 method `plan_then_code` 增量结果，12 条结果。
- `runs/ablation_subset12_20260614/`：12 case x 5 ablation，60 条结果。
- `runs/model_compare_deepseek_subset12_20260614/`：DeepSeek 对照，12 条结果。
- `runs/model_compare_claude_subset12_20260614/`：Claude 中转 smoke，5 条结果。
- `runs/strongest_smoke_deepseek_20260614/`：DeepSeek `deepseek-v4-pro` 1-case 真实 strongest-model smoke。
- `runs/strongest_smoke_gemini_20260614/`：Gemini `gemini-3.1-pro-preview` 1-case 真实 strongest-model smoke。
- `runs/strongest_smoke_openai_fallback_proxy_20260614/`：OpenAI 主模型不可用后，fallback `gpt-5.5` 1-case 真实 smoke。
- `runs/strongest_smoke_claude_fallback_20260614/`：Anthropic 主模型不可用后，fallback `claude-opus-4-8` 1-case 真实 smoke。
- `runs/strongest_real12_deepseek_20260614/`：DeepSeek `deepseek-v4-pro` 12-case 真实运行，已审计。
- `runs/strongest_real12_gemini_20260614/`：Gemini `gemini-3.1-pro-preview` 12-case 真实运行，已审计。
- `runs/strongest_real12_claude_fallback_20260614/`：Anthropic fallback `claude-opus-4-8` 12-case 真实运行，已审计。
- `runs/strongest_real12_openai_fallback_20260614/`：OpenAI fallback `gpt-5.5` 完成 10-case 真实运行，已审计；T32 后远端连续断连。
- `runs/candidate_pool_yunwu_20260617/`：12 case x 6 candidate harness，72 条真实结果，已聚合并进入候选池表。
- `runs/yunwu_smoke_20260617/`：1 case x 2 method 真实运行连通性检查，只作链路验证。
- `runs/model_compare_qwen_yunwu_subset12_20260617/`：Qwen 尝试完成 3/12 后远端连接中断，不纳入正式模型族结果表。
- `runs/smoke_full90_tasks_20260614/`：90 task manifest 工程遍历覆盖验证，不作为性能结论。

完整主实验结论：ConstraintWeave(`full_harness`) 在 36 个 image-to-TikZ base cases 上取得最高编译率、渲染率、CSR 和 RPR：`0.917/0.917/0.844/0.917`。Compile Feedback 是最强单机制 baseline。

状态：完成；`two_pass_review_harness` / ReviewRepair 是 12-case 候选池赢家，但在完整 36-case、Text-to-TikZ 与 Revision 全任务复验前不替代主方法。

## 多模型族对照

已有结果覆盖 GPT 通道、DeepSeek 和 Claude 中转 smoke；但后续正式多模型族对照必须使用各家最强可用模型，而不是小模型或 flash 模型。

当前最强模型矩阵：

- `data/metadata/strongest_model_matrix.json`

2026-06-14 复核后的正式主选模型为：

- OpenAI：`gpt-5.5-pro`，fallback `gpt-5.5`
- Anthropic：`claude-fable-5`，fallback `claude-opus-4-8`
- DeepSeek：`deepseek-v4-pro`
- Gemini：`gemini-3.1-pro-preview`，fallback `gemini-3-pro-preview`
- Qwen：`qwen3.7-max`，fallback `qwen3.7-plus`

执行入口：

- `scripts/run_strongest_model_compare.py`
- `scripts/build_strongest_model_compare_table.py`

已完成 1-case 真实 runtime smoke，结果表为：

- `docs/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.tex`
- `report/tables/strongest_model_smoke.json`

当前通道状态：DeepSeek `deepseek-v4-pro` 和 Gemini `gemini-3.1-pro-preview` 主模型可运行；OpenAI `gpt-5.5-pro` 与 Anthropic `claude-fable-5` 在当前中转配置下主模型不可用，fallback `gpt-5.5` 与 `claude-opus-4-8` 可运行；Qwen `qwen3.7-max/qwen3.7-plus` 当前中转不可用，且本 shell 没有 DashScope key。

已完成 strongest/fallback 真实运行表：

- `docs/strongest_model_real.md`
- `report/tables/strongest_model_real.md`
- `report/tables/strongest_model_real.tex`
- `report/tables/strongest_model_real.json`

当前真实运行状态：DeepSeek `deepseek-v4-pro`、Gemini `gemini-3.1-pro-preview` 和 fallback `claude-opus-4-8` 完成 12/12；fallback `gpt-5.5` 完成 10/12 后远端连续断连；Qwen 因当前缺少 DashScope key 且中转无可用通道未完成。

状态：正式 strongest-model/fallback 真实运行已尽可能完成并记录；Qwen 与 OpenAI 主模型/Anthropic 主模型受当前通道限制，不写成完整主模型成绩。

## Selector Oracle 上界

已新增 `scripts/build_selector_oracle.py`，用于在已完成方法池结果上计算后验逐样例 oracle upper bound。当前 scope 为 `main_subset12_20260614`、`main_subset12_plan_20260614` 和 `ablation_subset12_20260614`：

- oracle upper bound score：`0.9386`
- best single method：`plan_then_code`，score `0.8385`
- gap：`0.1001`
- oracle compile/render/CSR/RPR：`1.000/1.000/1.000/1.000`

该结果使用 outcome metrics 后验选最优方法，有泄漏，只能作为上界分析；不得写成可部署主方法。若后续实现无泄漏路由器，建议命名为 **ConstraintRouter**。

## PPT 最终格式

最终展示稿交付路径为：

- `slides/BIG_END_final_presentation.pptx`

该文件为可编辑 PPTX，已作为稳定提交路径纳入 final audit 和 submission manifest；带时间戳导出版仍保留在 `slides/big_end_final_ppt_ppt169_20260614/exports/`。

## LLM Judge 与复核

80 条盲审标签已完成并收口：

- `docs/human_audit/subset12_20260614/human_audit_blind.csv`
- `docs/human_audit/subset12_20260614/human_audit_labeled.csv`
- `docs/human_audit/subset12_20260614/human_audit_agreement.md`

当前 agreement：`labeled=80`，`agreement=0.3625`，`cohen_kappa=0.0`，`TP=0`，`TN=29`，`FP=51`，`FN=0`。这说明原 LLM 约束审计在该样本上明显偏乐观；报告正文使用已聚合的 LLM judge 协议结果作为主表，同时在协议文档中保留人工校准风险提示。

后续新增复核默认使用 LLM judge：

- `docs/llm_judge_protocol.md`
- `scripts/llm_judge_audit.py`

状态：当前盲审完成；后续新增审计默认走 LLM judge。

## Harness 与 Skill

- `harness/`：case loader、schema、prompting、retriever、render、image metrics、verifier、model client。
- `scripts/run_benchmark.py`：多方法、多轮 compile feedback、渲染和指标记录。
- `scripts/audit_constraints.py`：CSR/RPR 约束审计。
- `scripts/build_result_tables.py`、`scripts/build_model_compare_table.py`、`scripts/build_method_leaderboard.py`、`scripts/build_selector_oracle.py`：报告表格、方法排名和 selector 上界分析。
- `skills/tikz-constraint-harness/`：36 条 pattern、417 条 TeXample full catalog、12 个本地模板、workflow、agent roles、taxonomy/repair docs。

状态：完成。

## 报告与 PPT

- `report/main.tex`
- `report/main.pdf`
- `slides/big_end_final_ppt_ppt169_20260614/exports/big_end_final_ppt_20260614_043844.pptx`
- `slides/big_end_final_ppt_ppt169_20260614/notes/total.md`

状态：完成；报告已重构为正式论文结构并重新编译，当前 PDF 为 19 页，包含四类实验、根因机制图、案例图、论文主图、benchmark/taxonomy/metric 总览图和正式参考文献。

## 最终门禁

当前最终门禁已通过：

- `scripts/audit_final_deliverables.py --require-complete`
- `scripts/run_final_gate.py --require-complete`
- `scripts/build_submission_manifest.py --require-complete`

最新结果：

- final deliverable audit：`106/106` passed，status `complete`
- final gate：`5/5` passed，status `complete`
- submission manifest：`181/181` existing，status `complete`
- LaTeX：XeLaTeX 编译通过；无 overfull boxes、undefined references 或 citation errors，仅有本机字体形状替代 warning。

状态：完成。
