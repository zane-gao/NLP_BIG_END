# BIG_END

结题项目：**面向 TikZ 图形生成与复刻修订的约束腐化评测与 Harness 工程缓解机制研究**。

本项目承接开题阶段的 CLI Agent 长上下文记忆腐化问题，将研究对象收束到 TikZ 图形生成、复刻与修订这个可执行、可渲染、可自动评测的子场景。核心问题不是“模型会不会写 TikZ”，而是模型在把自然语言、参考图和历史修订状态投影到可执行图形程序时，是否会系统性丢失对象、关系、布局、文本和修订不变量。

## 当前已落地

- 继承中期 `NLP_BIG_MID` 的 20 个 TeXample 目标图、baseline TikZ 重绘和评测摘要。
- 从 TeXample list 新增解析 16 个图例，形成 36 个 base case。
- 生成 90 个 benchmark task：
  - 36 个 Image-to-TikZ 复刻任务
  - 18 个 Text-to-TikZ 文字生成任务
  - 36 个 TikZ Revision 两轮修订任务
- 建立 `harness/` Python 包、dry-run runner、benchmark manifest 构建脚本。
- 建立并扩充 `skills/tikz-constraint-harness/`：36 条 benchmark pattern、417 条 TeXample full catalog、12 个已编译验证的本地模板、工作流说明和多 agent 角色设定。
- `scripts/run_benchmark.py` 已支持多方法运行、compile-feedback 修复迭代、PDF 渲染、图像指标记录和 run 聚合。
- `runs/smoke_full90_tasks_20260614/` 已完成完整 90 task manifest 的 Full Harness dry-run 遍历和聚合验证；该 run 只作为工程覆盖证据，不作为性能结论。

## 目录结构

```text
BIG_END/
  data/metadata/                  # benchmark manifest、任务清单、统计、继承的中期摘要
  benchmark/targets/              # 36 个目标图
  benchmark/redraws/              # 中期 20 个 baseline TikZ/PDF/PNG
  harness/                        # 约束腐化 benchmark 与 harness Python 包
  scripts/                        # manifest、skill index、benchmark runner
  skills/tikz-constraint-harness/ # 本项目 TikZ skill
  docs/                           # 实验协议、文献、交接、报告/PPT 规划
  report/                         # 结题 LaTeX 报告
  slides/                         # PPT 设计与讲稿材料
  runs/                           # 实验运行产物，不提交
```

## 快速验证

```bash
python3 scripts/build_benchmark_manifest.py
python3 scripts/build_texample_skill_index.py
cd skills/tikz-constraint-harness && python3 scripts/build_texample_full_index.py && cd ../..
PYTHONPATH=. python3 scripts/run_benchmark.py --dry-run --limit 3 --methods direct,strong_prompt,full_harness --run-id smoke_methods
PYTHONPATH=. python3 scripts/aggregate_runs.py smoke_methods
python3 -m py_compile harness/*.py scripts/*.py
cd skills/tikz-constraint-harness && python3 scripts/validate_skill.py . --compile-templates && cd ../..
```

## 最终交付审计

当前结题交付物可用统一脚本审计：

```bash
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py
```

输出：

- `docs/final_deliverable_audit.json`
- `docs/final_deliverable_audit.md`

最终展示稿交付为可编辑 PowerPoint：

- `slides/BIG_END_final_presentation.pptx`

该文件是稳定提交路径；`slides/big_end_final_ppt_ppt169_20260614/exports/` 下保留带时间戳的 ppt-master 导出版本。

若需要把它作为最终门禁：

```bash
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete
```

截至当前状态，最终交付审计全部通过。80 条盲审标签已填写并生成 agreement 报告；后续新增复核默认使用 `docs/llm_judge_protocol.md` 中的 LLM judge 流程。

复核结果已收口；如需重算 agreement 或最终审计，可运行：

```bash
~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py --audit-dir docs/human_audit/subset12_20260614 --require-complete
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete
```

也可以直接运行总门禁；它会串行检查 Python 语法、人工盲审进度、人工盲审收口、最终交付审计和 UI 健康状态：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py \
  --python ~/.codex/venvs/codex311/bin/python \
  --require-complete
```

总门禁输出：

- `docs/final_gate_report.json`
- `docs/final_gate_report.md`

最终提交清单可用下面命令生成，包含核心交付物路径、大小和 SHA256：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_submission_manifest.py --require-complete
```

输出：

- `docs/submission_manifest.json`
- `docs/submission_manifest.md`

如需新增人工复核，给标注者的最短流程见 `docs/human_audit/QUICKSTART.md`；如需新增自动复核，默认使用 `docs/llm_judge_protocol.md`。

方法池会通过 `scripts/build_method_leaderboard.py` 排名；当前已有结果下组合方法 `full_harness` 胜出，报告命名为 **ConstraintWeave**。后续若新组合方法得分更高，以 leaderboard 输出为准。

方法池上界分析可用 `scripts/build_selector_oracle.py` 重算。当前 `docs/selector_oracle.md` 报告的是后验逐样例 oracle upper bound，只用于估计未来无泄漏 **ConstraintRouter** 的潜在空间，不能写成可部署创新方法。

多模型族正式对照必须使用各家最强可用模型，不再使用 smoke 阶段的小模型或 flash 模型。当前矩阵位于 `data/metadata/strongest_model_matrix.json`，主选为 `gpt-5.5-pro`、`claude-fable-5`、`deepseek-v4-pro`、`gemini-3.1-pro-preview`、`qwen3.7-max`。计划/执行入口：

```bash
~/.codex/venvs/codex311/bin/python scripts/run_strongest_model_compare.py --method full_harness --limit 12
~/.codex/venvs/codex311/bin/python scripts/run_strongest_model_compare.py --method full_harness --limit 12 --execute
~/.codex/venvs/codex311/bin/python scripts/build_strongest_model_compare_table.py --python ~/.codex/venvs/codex311/bin/python
```

已完成 1-case 真实运行 smoke，用于记录最强模型通道和 fallback 可用性：

- `docs/strongest_model_smoke.md`
- `report/tables/strongest_model_smoke.{md,tex,json}`

当前结果：`deepseek-v4-pro` 与 `gemini-3.1-pro-preview` 可真实运行；`gpt-5.5-pro` 和 `claude-fable-5` 当前中转主模型不可用，但 fallback `gpt-5.5` 与 `claude-opus-4-8` 可运行；`qwen3.7-max/qwen3.7-plus` 当前中转不可用，且本 shell 没有 DashScope key。

已完成 strongest/fallback 真实运行表：

- `docs/strongest_model_real.md`
- `report/tables/strongest_model_real.{md,tex,json}`

当前结果：`deepseek-v4-pro`、`gemini-3.1-pro-preview` 和 fallback `claude-opus-4-8` 完成 12/12；fallback `gpt-5.5` 完成 10/12 后远端连续断连；Qwen 仍因中转无通道且缺 DashScope key 未完成。

复核进度可随时检查：

```bash
~/.codex/venvs/codex311/bin/python scripts/check_human_audit_progress.py \
  --audit-dir docs/human_audit/subset12_20260614
```

## API 运行约定

真实 API key 不写入仓库。按 `.env.example` 在当前 shell 临时设置环境变量后，再启动非 dry-run 实验。所有报告只记录 provider、base URL、model、温度和运行时间，不记录明文 key。

真实实验建议先跑 2 个样例烟测：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 2 \
  --methods direct,strong_prompt,compile_feedback,ir_skill,full_harness \
  --run-id api_smoke_YYYYMMDD \
  --max-repair-iters 2
PYTHONPATH=. python3 scripts/aggregate_runs.py api_smoke_YYYYMMDD
```

如果所选模型支持 OpenAI-compatible `image_url` 多模态消息，可额外加 `--include-image-url`；否则任务会使用文字约束、TeXample 来源和 pattern 检索进行复刻。

PPT 位图资产可用 `yunwu.ai` 图片接口重生成；提示词位于 `slides/big_end_final_ppt_ppt169_20260614/images/image_prompts.json`：

当前用户已明确：`gpt-image-2` 可能等待很久，后续默认不再自动调用 API 生图；需要替换报告主图或根因机制图时，优先使用 `docs/report_concept_image_prompts.md` 中的文字描述交给外部生图流程。下面命令仅作为可复现实验记录保留。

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

默认模型为 `gpt-image-2-all`，接口为 `https://yunwu.ai/v1/images/generations`。本仓库当前报告图成功口径为 `size=1024x1024`、`quality=low`、`output_format=png`，鉴权使用原始 key 作为 `Authorization` 头，不加 OpenAI 风格鉴权前缀。

## 核心指标

- `CSR`：Constraint Satisfaction Rate，满足约束数 / 总约束数。
- `RPR`：Revision Preservation Rate，修订后仍保持的不变量约束数 / 不变量约束总数。
- `Compile Pass`：LaTeX/TikZ 是否成功编译。
- `Render Similarity`：SSIM、edge IoU、Chamfer、foreground IoU、color histogram 等视觉指标。
- `Cost`：调用次数、token、延迟、修复轮数。
