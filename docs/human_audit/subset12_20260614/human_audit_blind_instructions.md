# Blind Human Audit Instructions

请标注 `human_audit_blind.csv`。这是盲标文件，已隐藏 LLM 判断和理由，避免锚定偏差。

## 只需要填写两列

- `human_satisfied`：只能填 `true` 或 `false`。
- `human_notes`：可选，写一句判断理由。

## 判断原则

- 以 `constraint_description` 和 `candidate_tex_excerpt` 为主要证据。
- 如果候选代码没有明确实现该对象、关系、几何、样式或文本约束，填 `false`。
- 编译通过不等于约束满足。
- 证据不足时填 `false`，并在 `human_notes` 写缺失证据。
- 不要查阅 `human_audit_answer_key.csv/jsonl`，答案键只用于分析脚本合并。

## 回填与分析

标注完成后运行：

```bash
~/.codex/venvs/codex311/bin/python scripts/merge_human_blind_audit.py \
  docs/human_audit/subset12_20260614/human_audit_sample.csv \
  docs/human_audit/subset12_20260614/human_audit_blind.csv \
  --output docs/human_audit/subset12_20260614/human_audit_labeled.csv

~/.codex/venvs/codex311/bin/python scripts/analyze_human_audit.py \
  docs/human_audit/subset12_20260614/human_audit_labeled.csv \
  --output-dir docs/human_audit/subset12_20260614
```
