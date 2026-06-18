# BIG_END 项目交接

## 当前状态

结题工程主体已经完成：benchmark、harness、TikZ skill、报告、PPT、结果表、复核样本、final gate 和 submission manifest 均已落地。当前门禁通过，密钥不落盘。

当前报告主方法为 **ConstraintWeave**（原始 method id: `full_harness`），因为它完成了完整 36-case 主实验并在该主实验上胜出。2026-06-17 新增的 12-case 候选方法池中，`two_pass_review_harness` / **ReviewRepair Harness** 得分最高；它是后续扩展优先候选，但在完整 36-case、Text-to-TikZ 与 Revision 全任务复验前，不替代报告主方法。

2026-06-17 报告已按正式学术论文风格重构，主线升级为 TikZ 是跨语言、程序、几何、拓扑、视觉和文字渲染的二维约束投影任务，核心根因命名为 **Constraint-to-Program Projection Gap**。根因叙事落到三层：自回归解码难维护全局图约束、分布式表示/变量绑定干扰、token-level 训练目标与渲染语义错配。

## 核心交付

- `data/metadata/benchmark_cases.json`：36 个 base case。
- `data/metadata/benchmark_tasks.jsonl`：90 个 task。
- `data/metadata/benchmark_subset_12.jsonl`：12 个代表样例。
- `benchmark/targets/`：36 张目标图。
- `benchmark/redraws/`：继承中期 20 个 baseline TikZ/PDF/PNG。
- `harness/`：case loader、schema、prompting、retriever、render、image metrics、verifier、model client。
- `skills/tikz-constraint-harness/`：36 pattern、417 TeXample full catalog、12 个本地模板、workflow、agent roles、taxonomy/repair docs。
- `report/main.pdf`：结题报告。
- `report/figures/benchmark_metric_taxonomy_overview.*`：benchmark、错误 taxonomy 与 metric 体系总览图。
- `report/figures/four_experiment_overview.*`：四类实验证据链总览图。
- `report/figures/constraintweave_flow.*`：ConstraintWeave 方法流程图。
- `report/figures/paper_main_concept.png`：使用图像模型生成的论文主概念图。
- `report/figures/probe_study_composite.*`：诊断探针综合图。
- `report/figures/projection_gap_mechanism.*`：底层机制归因正式图；当前成功口径为 `https://yunwu.ai/v1/images/generations`、`size=1024x1024`、`quality=low`、原始 key 鉴权。后续默认不再从 Codex 中调用生图 API，替换图时优先使用 `docs/report_concept_image_prompts.md` 的文字描述交给外部生图流程；`plot_probe_figures.py` 另保留 `projection_gap_mechanism_sketch.*` 作为可编辑草图备份。
- `docs/report_concept_image_prompts.md`：报告主图和根因机制图的外部生图提示词。
- `report/tables/candidate_pool_yunwu_results.tex`：12-case 候选 harness 方法池真实审计结果表。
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
- `runs/yunwu_smoke_20260617/`：1 case x 2 method 真实运行连通性检查，结果只作链路验证。
- `runs/candidate_pool_yunwu_20260617/`：12 case x 6 candidate harness，72 条真实结果，已聚合并进入候选池表。
- `runs/model_compare_qwen_yunwu_subset12_20260617/`：Qwen 尝试完成 3/12 后远端连接中断；未进入正式模型族结果表。

完整 36 case 主实验中，ConstraintWeave(`full_harness`) 的编译率/渲染率/CSR/RPR 为 `0.917/0.917/0.844/0.917`，是报告正文的主方法结论。12-case 候选方法池中，ReviewRepair Harness 的编译率/渲染率/CSR/RPR/SSIM 为 `1.000/1.000/0.900/0.944/0.765`，是后续扩展优先方向。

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
  runs/ablation_subset12_20260614/aggregate.csv \
  runs/candidate_pool_yunwu_20260617/aggregate.csv
```

当前输出：

- `docs/method_leaderboard.md`
- `docs/method_leaderboard.json`

leaderboard 现在区分两层口径：

- `reported_primary_method`：报告主方法，当前为 `full_harness` / ConstraintWeave。
- `exploratory_candidate_winner`：12-case 候选池赢家，当前为 `two_pass_review_harness` / ReviewRepair Harness。

候选池一键运行入口：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_candidate_pool.py \
  --limit 12 \
  --execute \
  --audit \
  --refresh-leaderboard
```

候选池真实补跑已完成并聚合：

- `runs/candidate_pool_yunwu_20260617/aggregate.csv`
- `runs/candidate_pool_yunwu_20260617/aggregate.json`
- `report/tables/candidate_pool_yunwu_results.tex`

候选池结果可写成“12-case 探索性候选池发现”，不能直接写成完整 36-case 主方法替代结论。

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

当前已完成模型族真实运行表：

- `docs/strongest_model_real.md`
- `report/tables/strongest_model_real.{md,tex,json}`

结果：DeepSeek `deepseek-v4-pro`、Gemini `gemini-3.1-pro-preview` 和同族替代 `claude-opus-4-8` 完成 12/12；同族替代 `gpt-5.5` 完成 10/12；Qwen 只有 3/12 尝试结果，不纳入正式模型族性能表。OpenAI/Anthropic 的 substitute 行不能写成目标主模型直接成绩。

## 2026-06-17 报告出版级重构

本轮把 `report/main.tex` 从项目汇报式稿件重写为正式学术论文结构：

- 摘要、引言、相关工作、问题定义、Benchmark/Metric/Taxonomy、ConstraintWeave 方法、四类实验、案例分析、根因分析、训练范式展望、结论、参考文献。
- 删除项目交付式限制章节，正文不放缺少完整真实证据的实验成绩。
- 引入 `Constraint-to-Program Projection Gap`、Point-Line-Face TikZ 训练范式、Pointer-CAD 类比和 NeRF/神经场启发。
- 参考文献改为正式 `thebibliography`，补入 TikZ 生成、agent harness、evaluation harness、constraint following、Pointer-CAD、NeRF 等来源。

新增/更新脚本：

- `scripts/plot_report_figures.py`：生成 benchmark/metric/taxonomy 总览图、四类实验总览图、方法流程图。
- `scripts/build_candidate_pool_table.py`：从候选池真实 aggregate 生成报告表。
- `scripts/generate_report_concept_images_yunwu.py`：通过 OpenAI-compatible image API 生成论文概念图；只读取运行时环境变量，不写密钥。当前用户已要求后续默认不再从 Codex 调用该接口，优先使用 `docs/report_concept_image_prompts.md` 做外部生图。
- `scripts/build_method_leaderboard.py`：更新为区分报告主方法与探索性候选池赢家。

常用重建命令：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_candidate_pool_table.py
~/.codex/venvs/codex311/bin/python scripts/build_strongest_real_table.py
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/plot_report_figures.py
~/.codex/venvs/codex311/bin/python scripts/build_method_leaderboard.py \
  runs/main_full36_20260614/aggregate.csv \
  runs/main_subset12_20260614/aggregate.csv \
  runs/main_subset12_plan_20260614/aggregate.csv \
  runs/ablation_subset12_20260614/aggregate.csv \
  runs/candidate_pool_yunwu_20260617/aggregate.csv
python3 /Users/zane/.codex/plugins/cache/openai-bundled/latex/0.2.2/scripts/compile_latex.py \
  /Users/zane/Desktop/NLP/HW/BIG_END/report/main.tex --compiler texlive --engine xelatex --json
```

最终报告口径：

- `report/main.pdf` 为 19 页。
- 正式主方法：ConstraintWeave，完整 36-case 主实验 `0.917/0.917/0.844/0.917`。
- 探索性候选池发现：ReviewRepair Harness，12-case 候选池 `1.000/1.000/0.900/0.944`。
- Qwen 仅 3/12 运行尝试，不进入正式模型族结果表。
- 报告含两处可替换概念图：`paper_main_concept.png` 与 `projection_gap_mechanism.png`；若后续改图，使用 `docs/report_concept_image_prompts.md` 的文字描述生成后覆盖同名文件即可。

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

最终正式文件 `slides/BIG_END_final_presentation.pptx` 已替换为合并版。验证结果：PPTX 包扫描为 19 slides / 19 notes / 13 media / 0 empty media；要求关键词均存在，旧 TeXample list 页标题、旧 `xx / 18` 页码和工程 trace 均未命中；LibreOffice 可转 19 页 PDF；第 5、11、17、18、19 页已渲染抽查；`audit_final_deliverables.py --require-complete` 为 106/106，通过；`run_final_gate.py --require-complete` 为 5/5，通过；`build_submission_manifest.py --require-complete` 为 181/181，通过。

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

## 2026-06-18 报告版面微调

按用户反馈完成 `report/main.tex` 的版面与图表调整：

- 目录字号和行距已收窄为论文目录尺度，section 不再使用过大的 `\Large`。
- 正文图 1 改为 `report/figures/主图.png`。
- 原 `dataset_examples.png` 图已从正文删除；文件仍保留在交付清单中作为可追溯素材。
- ConstraintWeave 方法流程图改为正文内 TikZ 矢量图，节点、连线和注释使用固定宽度与避让折线，避免重叠或出界。
- 表 7 `report/tables/probe_summary.tex` 删除“样例数”列；生成逻辑同步更新在 `scripts/build_probe_analysis.py`。
- 表 8 `report/tables/strongest_model_real.tex` 删除“注、模型簇、目标模型、状态、样例数”相关内容，只保留实测模型和核心指标；生成逻辑同步更新在 `scripts/build_strongest_real_table.py`。
- T02 案例分析图 `report/figures/t02_failure_comparison.png` 用 `scripts/plot_report_figures.py` 重绘为大字版；删除原图 3 后它在当前 PDF 中编号为图 7，根因机制图为图 8。

本轮验证命令均已通过：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_probe_analysis.py
~/.codex/venvs/codex311/bin/python scripts/build_strongest_real_table.py
~/.codex/venvs/codex311/bin/python scripts/plot_report_figures.py
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex  # 在 report/ 下执行
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete
~/.codex/venvs/codex311/bin/python scripts/build_submission_manifest.py --require-complete
~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py --python ~/.codex/venvs/codex311/bin/python --require-complete
```

`report/main.pdf` 当前为 18 页；`run_final_gate.py` 为 `5/5 complete`，`build_submission_manifest.py` 为 `181/181 complete`。
