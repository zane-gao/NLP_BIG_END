# BIG_END 项目交接

## 当前状态

结题工程主体已经完成：benchmark、harness、TikZ skill、报告、PPT、结果表、复核样本、final gate 和 submission manifest 均已落地。当前门禁通过，密钥不落盘。

当前主创新方法不是预设的 `full_harness` 名称，而是通过 leaderboard 从方法池中选择。已有真实结果下 `full_harness` 组合闭环得分最高，报告命名为 **ConstraintWeave**。若后续新增组合方法真实实验得分更高，以 `docs/method_leaderboard.md` 为准替换主方法名。

2026-06-14 后续修订已把“投影不稳定”的根因叙事下沉到三层：自回归解码难维护全局图约束、分布式表示/变量绑定干扰、token-level 训练目标与渲染语义错配。报告和 PPT 的探针页已同步采用这一叙事，最终呈现层不再暴露脚本名、run id、路径名或 API 地址。

## 核心交付

- `data/metadata/benchmark_cases.json`：36 个 base case。
- `data/metadata/benchmark_tasks.jsonl`：90 个 task。
- `data/metadata/benchmark_subset_12.jsonl`：12 个代表样例。
- `benchmark/targets/`：36 张目标图。
- `benchmark/redraws/`：继承中期 20 个 baseline TikZ/PDF/PNG。
- `harness/`：case loader、schema、prompting、retriever、render、image metrics、verifier、model client。
- `skills/tikz-constraint-harness/`：36 pattern、417 TeXample full catalog、12 个本地模板、workflow、agent roles、taxonomy/repair docs。
- `report/main.pdf`：结题报告。
- `report/figures/probe_study_composite.*`：诊断探针综合图。
- `report/figures/projection_gap_mechanism.*`：底层机制归因图。
- `docs/probe_analysis/`：探针分析源数据、表格和摘要。
- `slides/BIG_END_final_presentation.pptx`：最终稳定交付的 19 页可编辑 PowerPoint，已加入 ConstraintWeave 方法页、数据集 schema 页、多模型泛化页和放大失败案例页。
- `slides/big_end_final_ppt_ppt169_20260614/exports/big_end_final_ppt_20260614_043844.pptx`：ppt-master 带时间戳导出版。
- `docs/final_deliverable_audit.md`：最终交付审计。
- `docs/final_gate_report.md`：最终总门禁。
- `docs/submission_manifest.md`：提交清单。

## 已完成实验

- `runs/api_smoke_py311_20260614/`：2 case x 5 method 真实 API smoke。
- `runs/main_full36_20260614/`：36 case x 6 method 完整主实验，216 条结果。
- `runs/main_subset12_20260614/`：12 case x 5 method 代表子集主实验，60 条结果。
- `runs/main_subset12_plan_20260614/`：12 case x 1 method `plan_then_code` 增量结果。
- `runs/ablation_subset12_20260614/`：12 case x 5 ablation。
- `runs/model_compare_deepseek_subset12_20260614/`：DeepSeek 对照，12 条结果。
- `runs/model_compare_claude_subset12_20260614/`：Claude 中转 smoke，5 条结果。
- `runs/strongest_smoke_deepseek_20260614/`：DeepSeek `deepseek-v4-pro` 1-case 真实 strongest-model smoke。
- `runs/strongest_smoke_gemini_20260614/`：Gemini `gemini-3.1-pro-preview` 1-case 真实 strongest-model smoke。
- `runs/strongest_smoke_openai_fallback_proxy_20260614/`：OpenAI fallback `gpt-5.5` 1-case 真实 smoke。
- `runs/strongest_smoke_claude_fallback_20260614/`：Anthropic fallback `claude-opus-4-8` 1-case 真实 smoke。
- `runs/strongest_real12_deepseek_20260614/`：DeepSeek `deepseek-v4-pro` 12-case 真实运行，已审计。
- `runs/strongest_real12_gemini_20260614/`：Gemini `gemini-3.1-pro-preview` 12-case 真实运行，已审计。
- `runs/strongest_real12_claude_fallback_20260614/`：Anthropic fallback `claude-opus-4-8` 12-case 真实运行，已审计。
- `runs/strongest_real12_openai_fallback_20260614/`：OpenAI fallback `gpt-5.5` 完成 10-case 真实运行，已审计；T32 后远端连续断连。
- `runs/smoke_full90_tasks_20260614/`：90 task manifest dry-run 覆盖验证。

完整 36 case 主实验中，ConstraintWeave(`full_harness`) 的编译率/渲染率/CSR/RPR 为 `0.917/0.917/0.844/0.917`，为当前 leaderboard 最高。

## 方法池与命名

新增候选方法已接入 `harness/prompting.py` 与 `scripts/run_benchmark.py`：

```text
visual_first_harness
schema_first_harness
template_first_harness
two_pass_review_harness
strict_compile_harness
repair_heavy_harness
```

leaderboard：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_method_leaderboard.py \
  runs/main_full36_20260614/aggregate.csv \
  runs/main_subset12_20260614/aggregate.csv \
  runs/main_subset12_plan_20260614/aggregate.csv \
  runs/ablation_subset12_20260614/aggregate.csv
```

当前输出：

- `docs/method_leaderboard.md`
- `docs/method_leaderboard.json`

候选池一键运行入口：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_candidate_pool.py \
  --limit 12 \
  --execute \
  --audit \
  --refresh-leaderboard
```

当前已生成非执行计划 `docs/candidate_pool_plan.json`。由于当前 shell 没有 API key，新增候选组合方法只完成 dry-run/计划验证，不能写成真实指标。

方法池后验上界：

- `docs/selector_oracle.md`
- `docs/selector_oracle.json`
- `report/tables/selector_oracle.tex`

当前 scope 为 12 个代表样例主结果、`plan_then_code` 增量和消融结果。Oracle upper bound 综合分为 `0.9386`，最佳单方法 `plan_then_code` 为 `0.8385`，gap 为 `0.1001`。该 oracle 使用 outcome metrics 逐样例选择最优结果，有泄漏，只能作为分析上界；若后续实现无泄漏选择器，建议命名为 **ConstraintRouter**。

## 多模型族最强模型对照

后续正式多模型族对照必须使用各家最强可用模型，而不是小模型、flash 模型或临时 smoke 模型。

矩阵：

- `data/metadata/strongest_model_matrix.json`

当前矩阵主选模型：

- OpenAI：`gpt-5.5-pro`，fallback `gpt-5.5`
- Anthropic：`claude-fable-5`，fallback `claude-opus-4-8`
- DeepSeek：`deepseek-v4-pro`
- Gemini：`gemini-3.1-pro-preview`，fallback `gemini-3-pro-preview`
- Qwen：`qwen3.7-max`，fallback `qwen3.7-plus`

执行入口：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_strongest_model_compare.py \
  --method full_harness \
  --limit 12 \
  --execute
```

真实运行后生成表格：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_strongest_model_compare_table.py \
  --python ~/.codex/venvs/codex311/bin/python
```

当前已完成 1-case 真实 runtime smoke：

- `docs/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.{md,tex,json}`

通道状态：DeepSeek `deepseek-v4-pro` 与 Gemini `gemini-3.1-pro-preview` 可运行；OpenAI `gpt-5.5-pro` 与 Anthropic `claude-fable-5` 在当前中转配置下主模型不可用，但 fallback `gpt-5.5` 与 `claude-opus-4-8` 可运行；Qwen `qwen3.7-max/qwen3.7-plus` 当前中转不可用，且本 shell 没有 DashScope key。当前已完成 strongest/fallback 真实运行表，但不能写成“五家主模型均已直测”的完整性能结论。若某家最强模型在中转站不可用，必须记录 fallback 模型名、失败原因和完成样例数。

当前已完成 strongest/fallback 真实运行表：

- `docs/strongest_model_real.md`
- `report/tables/strongest_model_real.{md,tex,json}`

结果：DeepSeek `deepseek-v4-pro`、Gemini `gemini-3.1-pro-preview` 和 fallback `claude-opus-4-8` 完成 12/12；fallback `gpt-5.5` 完成 10/12 后远端连续断连；Qwen 因中转无通道且缺 DashScope key 未完成。OpenAI/Anthropic 主模型不可用行不能写成主模型直接成绩，只能写 fallback 结果。

## 复核与 LLM Judge

80 条复核样本已经完成并收口：

- `docs/human_audit/subset12_20260614/human_audit_labeled.csv`
- `docs/human_audit/subset12_20260614/human_audit_agreement.md`

agreement：`0.3625`，Cohen's kappa：`0.0`，TP/TN/FP/FN：`0/29/51/0`。这说明原自动审计在该样本上偏乐观。后续新增复核默认走 LLM judge，不再把常规实验阻塞在人工标注上。

LLM judge 协议与脚本：

- `docs/llm_judge_protocol.md`
- `scripts/llm_judge_audit.py`

## 常用收口命令

```bash
~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py \
  --audit-dir docs/human_audit/subset12_20260614 \
  --require-complete

~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete

~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py \
  --python ~/.codex/venvs/codex311/bin/python \
  --require-complete

~/.codex/venvs/codex311/bin/python scripts/build_submission_manifest.py --require-complete
```

## PPT 手动修改保护与恢复

2026-06-14 晚间最终 PPT 曾由 SVG pipeline 再生成，随后确认用户在此之前已用 WPS 手动修改过 `slides/BIG_END_final_presentation.pptx`。为避免手动改动被覆盖，已从 WPS 自动备份恢复 22:37 版本，并以该手动版为基底保留未触及页面；同时移植本轮要求的四处 PPT 修改：

- 第 5 页：替换为 dataset schema 介绍与展示。
- 第 11 页：新增 ConstraintWeave 方法页。
- 第 17 页：替换为多模型族泛化结果。
- 第 18 页：替换为放大失败案例 target/redraw 主体页。

已保留的关键备份：

- `slides/recovery_manual_edits/BIG_END_final_presentation.manual_wps_20260614_223744.pptx`
- `slides/recovery_manual_edits/BIG_END_final_presentation.current_regen_20260614_225739.pptx`
- `slides/recovery_manual_edits/BIG_END_final_presentation.overwritten_regen_backup_20260614_2318.pptx`
- `slides/recovery_manual_edits/merged_preserve_manual_requested_edits.pptx`

合并脚本：

```bash
~/.codex/venvs/codex311/bin/python scripts/merge_manual_pptx_edits.py \
  --manual slides/recovery_manual_edits/BIG_END_final_presentation.manual_wps_20260614_223744.pptx \
  --current slides/recovery_manual_edits/BIG_END_final_presentation.current_regen_20260614_225739.pptx \
  --output slides/recovery_manual_edits/merged_preserve_manual_requested_edits.pptx
```

最终正式文件 `slides/BIG_END_final_presentation.pptx` 已替换为合并版。验证结果：PPTX 包扫描为 19 slides / 19 notes / 13 media / 0 empty media；要求关键词均存在，旧 TeXample list 页标题、旧 `xx / 18` 页码和工程 trace 均未命中；LibreOffice 可转 19 页 PDF；第 5、11、17、18、19 页已渲染抽查；`audit_final_deliverables.py --require-complete` 为 106/106，通过；`run_final_gate.py --require-complete` 为 5/5，通过；`build_submission_manifest.py --require-complete` 为 155/155，通过。

## PPT 口播稿增强

2026-06-15 对 `slides/BIG_END_final_presentation.pptx` 的备注口播稿做了逻辑增强，只更新 notes，不改 slide 画面。重点页为 1、2、3、5、6、7、14、15：

- 第 1 页：补了 TikZ 的一句话定义。
- 第 2 页：补了从 CLI 长上下文记忆腐化自然引到 TikZ 研究主题的口径。
- 第 3 页：补了相关工作、常见问题和研究空白。
- 第 5 页：补了数据集的三层 schema、构建方式和覆盖维度。
- 第 6 页：补了为什么要这样分维度、每个维度覆盖什么。
- 第 7 页：补了各层指标的详细定义，尤其是 Object Recall、Object Precision、Relation Accuracy、Spatial Accuracy、RPR。
- 第 14 页：补了根因三层解释，落到架构、表示、训练目标。
- 第 15 页：补了可复现闭环式贡献总结和后续边界。

对应的源备注文件已同步到 `slides/big_end_final_ppt_ppt169_20260614/notes/`，并重建了 `notes/total.md`，避免后续从源口径导出时回退。

## 注意事项

- API key 只通过运行时环境变量传入，不写入文件。
- 不要把 dry-run 的 CSR/RPR 当真实性能。
- 不要把 LLM judge 输出写成人工标签，除非明确标注是 judge-compatible output。
- TeXample 只作为来源索引、pattern 和模板先验，不把其源码当无归属私有素材。
