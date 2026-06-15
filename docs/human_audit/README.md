# Human Audit Protocol

本目录用于抽样复核 LLM 约束审计结果，目标是估计 CSR/RPR 自动审计的可靠性，而不是重新跑模型。

## 当前样本

- `subset12_20260614/human_audit_sample.csv`：从 `main_subset12_20260614` 与 `ablation_subset12_20260614` 中抽样 80 个可审计约束项。
- `subset12_20260614/human_audit_sample.jsonl`：同一内容的 JSONL 版本。
- `subset12_20260614/human_audit_blind.csv`：给人工标注者填写的盲标 CSV，隐藏 LLM 判断和理由。
- `subset12_20260614/human_audit_blind.jsonl`：同一盲标内容的 JSONL 版本。
- `subset12_20260614/human_audit_answer_key.csv/jsonl`：LLM 审计答案键，只用于回填分析，不发给标注者。
- `subset12_20260614/human_audit_blind_instructions.md`：盲标说明和回填命令。
- `subset12_20260614/human_audit_agreement.*`：80 条标签已完成后的 agreement 报告。
- `rubric.md`：人工逐约束判定标准，覆盖 object/relation/geometry/style/text 与 unchanged 约束。
- `QUICKSTART.md`：给人工标注者的最短操作流程。
- `scripts/serve_human_audit.py`：本地盲审 Web UI，便于逐条查看目标图、候选渲染图、TeX 摘录和完整 artifact，并把人工标签写回盲标 CSV。
- `scripts/start_human_audit.py`：推荐启动入口，先打印当前进度、标注 URL 和快捷键，再启动本地盲审 Web UI。
- `scripts/check_human_audit_progress.py`：盲审进度与质量检查脚本，输出总进度、true/false 分布、备注覆盖率，以及 method/layer/constraint kind 覆盖。
- `scripts/finalize_human_audit.py`：标注完成后的收口脚本，负责检查标签完整性、合并盲标、生成 labeled CSV/JSONL 和 agreement 报告。

抽样命令：

```bash
~/.codex/venvs/codex311/bin/python scripts/build_human_audit_sample.py \
  --runs main_subset12_20260614,ablation_subset12_20260614 \
  --cases data/metadata/benchmark_subset_12.jsonl \
  --sample-size 80 \
  --seed 20260614 \
  --output-dir docs/human_audit/subset12_20260614
```

## 人工标注规则

只填写两列：

- `human_satisfied`：填 `true` 或 `false`。
- `human_notes`：可选，写一句判断理由。

判断时以 `constraint_description` 和 `candidate_tex_excerpt` 为主；若需要查看完整 artifact，可按 `run_id/method/case_id` 到 `runs/` 下打开 `candidate.tex`、`candidate_iter_*.tex`、编译日志和渲染图。

判定原则：

- 代码没有明确实现该对象、关系、几何、样式或文本约束时，标 `false`。
- 编译通过不等于约束满足。
- 证据不足时标 `false`，并在 `human_notes` 写明缺失证据。
- 不修改 `llm_satisfied` 和 `llm_rationale`，它们是待比较对象。

## 本地 Web 标注入口

推荐用本地 UI 标注，避免直接编辑长 CSV：

```bash
cd /Users/zane/Desktop/NLP/HW/BIG_END
~/.codex/venvs/codex311/bin/python scripts/start_human_audit.py --port 8765
```

然后打开：

```text
http://127.0.0.1:8765/
```

说明：

- UI 默认读取并写回 `docs/human_audit/subset12_20260614/human_audit_blind.csv`。
- 每次保存会原子写回 CSV，并同步同名 `human_audit_blind.jsonl`。
- 页面只服务项目目录内 artifact，不能读取项目外路径。
- `/unlabeled` 会跳到下一个未标注样本；样本页的“保存并未标注”会保存当前标签后继续跳到下一个未标注样本。
- 样本页会根据当前 `layer` 显示简版判定 rubric，并提供完整 `rubric.md` 链接。
- 快捷键：`T` 标为 true，`F` 标为 false，`S` 保存并跳到下一个未标注，`J` 下一条，`K` 上一条。输入备注时快捷键自动暂停。
- 若端口被占用，可改用 `--port 8766`。

## 进度检查

标注过程中可随时运行：

```bash
~/.codex/venvs/codex311/bin/python scripts/check_human_audit_progress.py \
  --audit-dir docs/human_audit/subset12_20260614
```

输出：

- `human_audit_progress.json`
- `human_audit_progress.md`

严格检查可使用：

```bash
~/.codex/venvs/codex311/bin/python scripts/check_human_audit_progress.py \
  --audit-dir docs/human_audit/subset12_20260614 \
  --require-complete
```

该命令会在存在空标签或非法标签时失败。

## 一键收口

人工填完后运行：

```bash
~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py \
  --audit-dir docs/human_audit/subset12_20260614 \
  --require-complete
```

`--require-complete` 会在存在空标签或非法标签时返回非零退出码，防止误把未完成盲审写成最终结果。

输出：

- `human_audit_labeled.csv`
- `human_audit_labeled.jsonl`
- `human_audit_agreement.json`
- `human_audit_agreement.md`

底层分步命令如下，通常不需要手动运行：

```bash
~/.codex/venvs/codex311/bin/python scripts/merge_human_blind_audit.py \
  docs/human_audit/subset12_20260614/human_audit_sample.csv \
  docs/human_audit/subset12_20260614/human_audit_blind.csv \
  --output docs/human_audit/subset12_20260614/human_audit_labeled.csv

~/.codex/venvs/codex311/bin/python scripts/analyze_human_audit.py \
  docs/human_audit/subset12_20260614/human_audit_labeled.csv \
  --output-dir docs/human_audit/subset12_20260614
```

指标：

- Agreement：LLM 审计和人工标签一致比例。
- Cohen's kappa：扣除随机一致后的二分类一致性。
- TP/TN/FP/FN：以人工标签为参照，LLM 满足判断的混淆矩阵。

## 当前状态

工具链、盲标包、判定 rubric、本地 Web 标注入口、快捷键标注流程、进度检查脚本、回填脚本、分析脚本和一键收口脚本均已完成并验证；当前进度为 80/80，agreement 报告已生成。

后续新增审计默认走 `docs/llm_judge_protocol.md` 的 LLM judge 流程，避免把常规实验阻塞在人工标注上。只有课程明确要求或最终抽检时，再使用本目录的人工盲审 UI。
