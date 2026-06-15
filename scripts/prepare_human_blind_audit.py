#!/usr/bin/env python3
"""Prepare blind human-audit sheets and answer keys from audit samples."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


BLIND_FIELDS = [
    "sample_id",
    "run_id",
    "method",
    "case_id",
    "task_type",
    "case_title",
    "constraint_kind",
    "constraint_id",
    "layer",
    "constraint_description",
    "compile_pass",
    "render_pass",
    "candidate_tex_excerpt",
    "human_satisfied",
    "human_notes",
]

KEY_FIELDS = [
    "sample_id",
    "llm_satisfied",
    "llm_rationale",
    "audit_status",
]


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def write_jsonl(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.write_text(
        "".join(json.dumps({field: row.get(field, "") for field in fields}, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


def write_instructions(path: Path, sample_name: str) -> None:
    path.write_text(
        f"""# Blind Human Audit Instructions

请标注 `{sample_name}`。这是盲标文件，已隐藏 LLM 判断和理由，避免锚定偏差。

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
~/.codex/venvs/codex311/bin/python scripts/merge_human_blind_audit.py \\
  docs/human_audit/subset12_20260614/human_audit_sample.csv \\
  docs/human_audit/subset12_20260614/human_audit_blind.csv \\
  --output docs/human_audit/subset12_20260614/human_audit_labeled.csv

~/.codex/venvs/codex311/bin/python scripts/analyze_human_audit.py \\
  docs/human_audit/subset12_20260614/human_audit_labeled.csv \\
  --output-dir docs/human_audit/subset12_20260614
```
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("sample_csv", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()

    rows = read_csv(args.sample_csv)
    output_dir = args.output_dir or args.sample_csv.parent
    blind_csv = output_dir / "human_audit_blind.csv"
    blind_jsonl = output_dir / "human_audit_blind.jsonl"
    key_csv = output_dir / "human_audit_answer_key.csv"
    key_jsonl = output_dir / "human_audit_answer_key.jsonl"
    instructions = output_dir / "human_audit_blind_instructions.md"

    write_csv(blind_csv, rows, BLIND_FIELDS)
    write_jsonl(blind_jsonl, rows, BLIND_FIELDS)
    write_csv(key_csv, rows, KEY_FIELDS)
    write_jsonl(key_jsonl, rows, KEY_FIELDS)
    write_instructions(instructions, blind_csv.name)
    print(
        json.dumps(
            {
                "rows": len(rows),
                "blind_csv": str(blind_csv),
                "blind_jsonl": str(blind_jsonl),
                "answer_key_csv": str(key_csv),
                "instructions": str(instructions),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
