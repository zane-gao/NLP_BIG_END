# Human Audit Quickstart

本页是给标注者使用的最短流程。目标是完成 80 条逐约束盲审标签，用于验证自动 CSR/RPR 审计的可靠性。

## 1. 打开标注界面

如果本地服务没有启动，先运行：

```bash
cd /Users/zane/Desktop/NLP/HW/BIG_END
~/.codex/venvs/codex311/bin/python scripts/start_human_audit.py --port 8765
```

然后打开：

```text
http://127.0.0.1:8765/unlabeled
```

## 2. 标注规则

只判断当前页面显示的 `constraint_description` 是否被候选 TikZ 输出满足。

- 满足：标 `true`。
- 不满足、证据不足、对象不可见、关系/布局/样式/文本不明确：标 `false`。
- 编译通过不等于约束满足。
- `human_notes` 可选；建议对不满足项写一句原因。

完整判定标准见 `docs/human_audit/rubric.md`。

## 3. 快捷键

- `T`：标为 true。
- `F`：标为 false。
- `S`：保存并跳到下一个未标注项。
- `J`：下一条。
- `K`：上一条。

## 4. 查看进度

```bash
~/.codex/venvs/codex311/bin/python scripts/check_human_audit_progress.py \
  --audit-dir docs/human_audit/subset12_20260614
```

当前必须达到：

```text
total=80, labeled=80, unlabeled=0, invalid=0
```

## 5. 标完后收口

```bash
~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py \
  --audit-dir docs/human_audit/subset12_20260614 \
  --require-complete

~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete

~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py \
  --python ~/.codex/venvs/codex311/bin/python \
  --require-complete
```

三条命令全部通过后，才能在报告中写入人工一致性结果。
