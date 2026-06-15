# LLM Judge Protocol

后续遇到逐约束审计、视觉一致性审计或大批量样本复核时，默认使用 LLM judge，而不是阻塞在人工盲审上。人工标注只用于课程明确要求、最终抽检或 LLM judge 质量校准。

## 适用范围

- CSR/RPR 逐约束复核。
- 候选 TikZ 与目标图的视觉/结构一致性复核。
- 方法池实验中的快速 leaderboard 更新。
- 人工标注成本过高、但需要统一判定口径的增量实验。

## 默认流程

1. 从已完成 run 中抽样或全量导出审计样本。
2. 使用 `scripts/llm_judge_audit.py` 调用 OpenAI-compatible judge。
3. 保存 `judge_satisfied`、`judge_confidence`、`judge_rationale`、`judge_model` 和 `judge_provider`。
4. 需要复用原 agreement 分析脚本时，用 `--human-compatible-output` 生成兼容 CSV，但报告中必须写成 LLM judge，不写成人工标签。
5. 若最终结论依赖 judge，报告必须记录 judge 模型、provider、base URL 域名、prompt 版本和样本规模。

## 命令示例

```bash
export POLO_API_KEY="<runtime-only>"
export BIG_END_PROVIDER=polo
export BIG_END_BASE_URL=https://poloai.top
export BIG_END_API_PATH=/v1/chat/completions
export BIG_END_API_KEY_ENV=POLO_API_KEY
export BIG_END_MODEL="<judge-model>"

~/.codex/venvs/codex311/bin/python scripts/llm_judge_audit.py \
  --input docs/human_audit/subset12_20260614/human_audit_sample.csv \
  --output docs/llm_judge/subset12_20260614/llm_judge_labels.csv \
  --human-compatible-output docs/llm_judge/subset12_20260614/llm_judge_as_human_compatible.csv \
  --resume
```

Dry-run 验证：

```bash
~/.codex/venvs/codex311/bin/python scripts/llm_judge_audit.py \
  --dry-run \
  --limit 3 \
  --output /tmp/llm_judge_dry_run.csv
```

## 报告口径

- 可以写：`LLM judge agreement`、`judge-calibrated CSR`、`judge-labeled sample`。
- 不要写：`人工一致性`、`human audit`，除非确实由人工填写。
- 如果 judge 与原自动审计差异很大，应解释为“原自动审计偏乐观/偏保守”，不要只选择有利数字。

## 当前项目状态

`docs/human_audit/subset12_20260614/` 已经完成 80 条标签并生成 agreement 报告。后续新增实验默认走本协议的 LLM judge 路线，加快方法池搜索和组合方法筛选。
