# API 实验运行手册

本文件用于环境恢复后直接执行真实模型实验。真实 API key 只通过 shell 环境变量传入，不写入仓库、报告或 PPT。

## 1. 前置检查

必须先串行运行：

```bash
python3 --version
python3 -m py_compile harness/*.py scripts/*.py
cd skills/tikz-constraint-harness && python3 scripts/validate_skill.py . --compile-templates && cd ../..
PYTHONPATH=. python3 scripts/run_benchmark.py --dry-run --limit 2 --methods ir_skill,full_harness --run-id smoke_retriever_integration
PYTHONPATH=. python3 scripts/aggregate_runs.py smoke_retriever_integration
```

如果出现 `Too many open files (os error 24)`，停止运行实验，先释放后台进程/agent，再重试。

## 2. DeepSeek 官方 API

```bash
export DEEPSEEK_API_KEY="<runtime-only>"
export BIG_END_PROVIDER=deepseek
export BIG_END_BASE_URL=https://api.deepseek.com
export BIG_END_API_KEY_ENV=DEEPSEEK_API_KEY
export BIG_END_MODEL=deepseek-chat
```

说明：如果官方账号实际可用模型名不是 `deepseek-chat`，以 API 控制台/官方文档为准，但同一轮实验中模型名一旦确定不得更换。

## 3. Polo/NewAPI 中转

```bash
export POLO_API_KEY="<runtime-only>"
export BIG_END_PROVIDER=polo
export BIG_END_BASE_URL=https://poloai.top
export BIG_END_API_PATH=/v1/chat/completions
export BIG_END_API_KEY_ENV=POLO_API_KEY
export BIG_END_MODEL="<model-name>"
```

若中转站路径不是 `/v1/chat/completions`，只修改 `BIG_END_API_PATH`，不要改实验脚本。

PoloAPI 文档要点（2026-06-14 复查）：

- 通用开发配置是把官方 OpenAI base URL 替换为 `https://poloai.top`。
- 常见可用路径包括 `https://poloai.top/v1` 和 `https://poloai.top/v1/chat/completions`。
- 模型名必须从模型广场复制，不能手写近似名称。
- Claude 模型也可能支持原生 `v1/messages`，但本项目 runner 只走 OpenAI-compatible chat completions。

## 3b. 图像资产生成口径

`ppt-master` 使用到的封面/概念图提示词位于：

```text
slides/big_end_final_ppt_ppt169_20260614/images/image_prompts.json
```

报告主图和根因机制图的文字描述位于：

```text
docs/report_concept_image_prompts.md
```

当前用户已明确：`gpt-image-2` 通过 API 生图可能等待数十分钟，后续默认不再从 Codex 中调用图片 API。需要替换报告主图或根因机制图时，优先把 `docs/report_concept_image_prompts.md` 中的文字描述交给外部专业生图流程，生成后覆盖 `report/figures/paper_main_concept.png` 或 `report/figures/projection_gap_mechanism.png` 并重新编译报告。

下面命令仅作为可复现实验记录保留，不作为默认执行步骤：

```bash
export YUNWU_API_KEY="<runtime-only>"
export BIG_END_IMAGE_BASE_URL=https://yunwu.ai/v1
export BIG_END_IMAGE_API_PATH=/images/generations
export BIG_END_IMAGE_API_KEY_ENV=YUNWU_API_KEY
export BIG_END_IMAGE_MODEL=gpt-image-2-all
export BIG_END_IMAGE_SIZE=1024x1024
export BIG_END_IMAGE_QUALITY=low
export BIG_END_IMAGE_OUTPUT_FORMAT=png
export BIG_END_IMAGE_AUTH_SCHEME=raw

~/.codex/venvs/codex311/bin/python scripts/generate_report_concept_images_yunwu.py --only projection_gap_mechanism.png --overwrite
```

本仓库当前报告图成功口径为 `https://yunwu.ai/v1/images/generations`、`model=gpt-image-2-all`、`size=1024x1024`、`quality=low`、`output_format=png`，鉴权使用原始 key 作为 `Authorization` 头，不加 `Bearer` 前缀。脚本支持 `b64_json` 和 `url` 两类返回，不保存明文 key 或原始 base64 响应。

## 4. API Smoke Test

先跑 2 个样例、5 个方法：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 2 \
  --methods direct,strong_prompt,compile_feedback,ir_skill,full_harness \
  --run-id api_smoke_YYYYMMDD \
  --max-repair-iters 2

PYTHONPATH=. python3 scripts/aggregate_runs.py api_smoke_YYYYMMDD
```

验收：

- 每个方法有 `summary.json`。
- 每个 case 有 `prompt.json`、`response_iter_0.md`、`candidate_iter_0.tex`、`result.json`。
- 能编译的 case 有 PDF/PNG 和 image metrics。
- `ir_skill/full_harness` 的 `prompt.json` 中应包含 `templates`、`texample_pattern_index.jsonl` 或 `texample_full_index.jsonl` 来源。

## 5. 主实验

API smoke 通过后运行 36 个 base case：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 36 \
  --methods direct,strong_prompt,plan_then_code,compile_feedback,ir_skill,full_harness \
  --run-id main_YYYYMMDD \
  --max-repair-iters 2

PYTHONPATH=. python3 scripts/aggregate_runs.py main_YYYYMMDD
```

若模型支持 OpenAI-compatible 多模态 `image_url`，额外跑一轮：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 36 \
  --methods direct,strong_prompt,plan_then_code,compile_feedback,ir_skill,full_harness \
  --run-id main_mm_YYYYMMDD \
  --max-repair-iters 2 \
  --include-image-url
```

报告中必须明确区分 text/pattern-only 设置和 multimodal 设置。

## 5b. 方法池搜索与创新方法选择

创新方法不预先固定。每轮可把候选方法加入方法池，统一跑相同样例和相同 judge，然后用 leaderboard 选择最高分方法作为主创新方法，其余方法进入 baseline/消融。

当前候选方法包括：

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
```

当前已有结果下，`full_harness` 在 composite score 上胜出，论文/报告命名为 **ConstraintWeave**。如果后续组合方法得分更高，以 `docs/method_leaderboard.md` 为准重新命名主方法。

生成 leaderboard：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_method_leaderboard.py \
  runs/main_full36_20260614/aggregate.csv \
  runs/main_subset12_20260614/aggregate.csv \
  runs/main_subset12_plan_20260614/aggregate.csv \
  runs/ablation_subset12_20260614/aggregate.csv
```

一条命令运行新增候选组合方法池：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_candidate_pool.py \
  --limit 12 \
  --execute \
  --audit \
  --refresh-leaderboard
```

说明：

- 默认候选方法为 `visual_first_harness,schema_first_harness,template_first_harness,two_pass_review_harness,strict_compile_harness,repair_heavy_harness`。
- 不加 `--execute` 只生成计划到 `docs/candidate_pool_plan.json`。
- 当前 shell 没有 API key 时只能生成计划或 dry-run，不能声称新增候选方法已有真实性能。

分析 selector/ensemble 的理论上界：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_selector_oracle.py \
  runs/main_subset12_20260614/aggregate.csv \
  runs/main_subset12_plan_20260614/aggregate.csv \
  runs/ablation_subset12_20260614/aggregate.csv \
  --scope-name subset12_main_plan_ablation
```

输出：

- `docs/selector_oracle.md`
- `docs/selector_oracle.json`
- `report/tables/selector_oracle.tex`

说明：

- 这是 post-hoc oracle upper bound，使用每个 case 的结果指标选择最优方法，不能写成无泄漏真实方法。
- 该上界用于判断是否值得继续实现非泄漏 selector。若后续实现基于编译、渲染、LLM judge 和自检信号的真实 selector，可命名为 **ConstraintRouter**；真实创新方法仍必须由无泄漏实验和 leaderboard 决定。

## 6. 消融实验

消融默认先跑 18 个代表样例。runner 侧方法名如下：

```text
ablate_no_ir
ablate_no_skill
ablate_no_compile_feedback
ablate_no_render_verification
ablate_no_local_repair
```

运行示例：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 18 \
  --methods full_harness,ablate_no_ir,ablate_no_skill,ablate_no_compile_feedback,ablate_no_render_verification,ablate_no_local_repair \
  --run-id ablation_YYYYMMDD \
  --max-repair-iters 2

PYTHONPATH=. python3 scripts/aggregate_runs.py ablation_YYYYMMDD
```

当前实现说明：

- `ablate_no_ir`：保留 skill 检索，禁止显式 Constraint IR。
- `ablate_no_skill`：保留 Constraint IR，禁止 TeXample pattern/template。
- `ablate_no_compile_feedback`：保留 IR + skill，但不给编译错误反馈修复轮次。
- `ablate_no_render_verification`：保留 IR + skill + compile feedback，但不使用渲染视觉反馈调整。
- `ablate_no_local_repair`：保留 IR + skill，但输出一次性结果，不做局部修复 pass。

注意：当前 runner 的自动 repair 主要是 compile-feedback；constraint-level repair 接入后，应把 `ablate_no_render_verification` 和 `ablate_no_local_repair` 升级为真正的 verifier/repair 模块消融。

## 7. 结果表

主结果表字段：

```text
method, case_count, compile_pass_rate, render_pass_rate,
ssim, edge_iou, edge_chamfer_score, foreground_iou,
coverage_balance, color_histogram, csr, rpr, repair_iters
```

当前 `csr/rpr` 在真实约束审计接入前可能为空；报告不得把 dry-run 的 `csr=1.0` 当真实结果。

生成报告表时不要手工抄数值，使用：

```bash
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/build_result_tables.py \
  --main-runs main_subset12_20260614,main_subset12_plan_YYYYMMDD \
  --ablation-runs ablation_subset12_20260614 \
  --require-all
```

说明：

- `--main-runs` 可传多个 run，后面的 run 会覆盖相同 `method/case_id` 键，适合把 `plan_then_code` 这种增量方法合并进主表。
- `--ablation-runs` 会和 `--main-runs` 一起用于消融表，因此 `full_harness` 基线可复用主实验结果。
- 输出文件为 `report/tables/main_subset12_results.tex`、`report/tables/ablation_subset12_results.tex` 和 `report/tables/result_summary.md`。
- 当前 `main_subset12_20260614` 加 `main_subset12_plan_20260614` 已补齐 6 个正式方法，可用 `--require-all` 生成代表子集主结果表。

生成多模型族对照表时使用：

```bash
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/build_model_compare_table.py \
  --runs GPT=main_subset12_20260614 DeepSeek=model_compare_deepseek_subset12_YYYYMMDD Claude=model_compare_claude_subset12_YYYYMMDD \
  --method full_harness \
  --output-dir report/tables \
  --prefix model_compare_subset12
```

说明：

- 多模型表默认同时输出各 run 已完成样例表和共同 case 公平子集表。
- 如果某个中转模型不稳定，只报告已完成样例和共同 case，不要把未完成 run 写成完整结论。

最终多模型族对照应使用各家最强可用模型，而不是小模型或 flash 模型。当前矩阵位于：

```text
data/metadata/strongest_model_matrix.json
```

2026-06-14 复核后的主选模型为：

| 模型族 | 主选最强模型 | fallback | 运行约束 |
|---|---|---|---|
| OpenAI | `gpt-5.5-pro` | `gpt-5.5` | 不可退到 mini/nano；Pro 慢，runner 默认给更长 timeout。 |
| Anthropic | `claude-fable-5` | `claude-opus-4-8` | 通过 Polo/OpenAI-compatible 中转时必须确认模型广场实际暴露。 |
| DeepSeek | `deepseek-v4-pro` | 无 | 不使用 `deepseek-v4-flash` 或旧兼容别名作为正式最强对照。 |
| Gemini | `gemini-3.1-pro-preview` | `gemini-3-pro-preview` | 必须保持 Pro-tier，不可替换为 flash/lite。 |
| Qwen | `qwen3.7-max` | `qwen3.7-plus` | 以百炼账号/区域运行时可用性为准，fallback 必须显式记录。 |

规划或执行最强模型对照：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_strongest_model_compare.py \
  --method full_harness \
  --limit 12

~/.codex/venvs/codex311/bin/python scripts/run_strongest_model_compare.py \
  --method full_harness \
  --limit 12 \
  --execute
```

说明：

- `--execute` 才会真实调用 API；默认只写计划到 `docs/strongest_model_compare_plan.json`，状态为 `plan_ready`。
- `--execute` 时如果缺少任何必要 key，runner 会输出 `blocked_missing_key`，不会产生真实性能结论。
- 若某家最强模型在中转站不可用，必须记录 fallback 模型名、失败原因和完成样例数。
- 当前 shell 若没有 `OPENAI_API_KEY`、`DEEPSEEK_API_KEY`、`POLO_API_KEY`、`POLO_CLAUDE_API_KEY` 或 `DASHSCOPE_API_KEY`，只能生成计划和 dry-run，不能声称完成真实最强模型对照。

真实运行完成后生成正式对照表：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_strongest_model_compare_table.py \
  --python ~/.codex/venvs/codex311/bin/python
```

输出：

- `report/tables/strongest_model_compare.md`
- `report/tables/strongest_model_compare.tex`
- `report/tables/strongest_model_compare.json`

1-case 真实通道 smoke 已完成，可用下面命令重建表格：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_strongest_smoke_table.py
```

输出：

- `docs/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.tex`
- `report/tables/strongest_model_smoke.json`

当前 smoke 结论只用于通道验证：DeepSeek `deepseek-v4-pro` 和 Gemini `gemini-3.1-pro-preview` 可运行；OpenAI/Anthropic 主模型在当前中转不可用但 fallback 可运行；Qwen 当前中转不可用，且本 shell 没有 DashScope key。不要把 1-case smoke 写成完整性能比较。

当前 strongest/fallback 真实运行表可用下面命令重建：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_strongest_real_table.py
```

输出：

- `docs/strongest_model_real.md`
- `report/tables/strongest_model_real.md`
- `report/tables/strongest_model_real.tex`
- `report/tables/strongest_model_real.json`

当前真实运行结果：DeepSeek `deepseek-v4-pro`、Gemini `gemini-3.1-pro-preview` 和 fallback `claude-opus-4-8` 完成 12/12；fallback `gpt-5.5` 完成 10/12 后远端连续断连；Qwen 因缺 DashScope key 且中转无通道未完成。

## 8. 审计复核一致性

后续新增审计默认使用 LLM judge，不再把人工标注作为常规阻塞项。协议见：

```text
docs/llm_judge_protocol.md
```

LLM judge dry-run：

```bash
~/.codex/venvs/codex311/bin/python scripts/llm_judge_audit.py \
  --dry-run \
  --limit 3 \
  --output /tmp/llm_judge_dry_run.csv
```

生成人工复核样本：

```bash
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/build_human_audit_sample.py \
  --runs main_subset12_YYYYMMDD,ablation_subset12_YYYYMMDD \
  --cases data/metadata/benchmark_subset_12.jsonl \
  --sample-size 80 \
  --seed 20260614 \
  --output-dir docs/human_audit/subset12_YYYYMMDD
```

如课程或最终抽检要求人工标签，可启动本地盲审 UI，逐条填写 `human_satisfied` 和 `human_notes` 两列：

```bash
~/.codex/venvs/codex311/bin/python scripts/start_human_audit.py --port 8765
```

填写完成后用一键收口脚本合并盲标并计算一致性：

```bash
~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py \
  --audit-dir docs/human_audit/subset12_YYYYMMDD \
  --require-complete
```

`--require-complete` 会在仍有空标签或非法标签时失败，避免把未完成盲审误写成最终结果。当前 `docs/human_audit/subset12_20260614/` 已完成 80/80 标签并生成 agreement 报告。

## 9. 保密与复现

- 禁止提交 `.env`、API key、原始私密响应。
- 可提交脱敏 aggregate 表、图表和报告。
- 每次实验必须保留 `run_id`、provider、model、base URL 域名、temperature、max tokens。
