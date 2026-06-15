#!/usr/bin/env python3
"""Use an LLM judge to label constraint-level audit samples.

This is the preferred path for future audit rounds when manual labeling would
slow the experiment loop. The output deliberately uses ``judge_*`` columns so it
is not confused with the existing ``human_*`` audit fields.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.model_client import ModelConfig, chat_completion


DEFAULT_INPUT = Path("docs/human_audit/subset12_20260614/human_audit_sample.csv")
DEFAULT_OUTPUT = Path("docs/llm_judge/subset12_20260614/llm_judge_labels.csv")
SYSTEM_PROMPT = (
    "你是严格的 TikZ 逐约束评审员。给定约束描述和候选 TikZ 摘录，"
    "判断候选是否明确满足该约束。证据不足时判 false。只输出 JSON。"
)


def read_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def write_rows(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_json(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        stripped = stripped.removeprefix("json").strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start >= 0 and end >= start:
        stripped = stripped[start : end + 1]
    data = json.loads(stripped)
    if not isinstance(data, dict):
        raise ValueError("judge response is not a JSON object")
    return data


def build_messages(row: dict[str, str]) -> list[dict[str, Any]]:
    text = (
        "请判断候选 TikZ 是否满足当前单条约束。\n\n"
        f"sample_id: {row.get('sample_id', '')}\n"
        f"case_id: {row.get('case_id', '')}\n"
        f"method: {row.get('method', '')}\n"
        f"task_type: {row.get('task_type', '')}\n"
        f"case_title: {row.get('case_title', '')}\n"
        f"constraint_kind: {row.get('constraint_kind', '')}\n"
        f"layer: {row.get('layer', '')}\n"
        f"constraint_description: {row.get('constraint_description', '')}\n"
        f"compile_pass: {row.get('compile_pass', '')}\n"
        f"render_pass: {row.get('render_pass', '')}\n\n"
        "candidate_tex_excerpt:\n"
        f"```tex\n{row.get('candidate_tex_excerpt', '')}\n```\n\n"
        "判定规则：\n"
        "1. 候选没有明确实现约束时判 false。\n"
        "2. 编译通过不等于约束满足。\n"
        "3. 仅根据给定 excerpt 证据判断；证据不足判 false。\n"
        "4. 输出 JSON: {\"judge_satisfied\": true/false, \"judge_confidence\": 0-1, \"judge_rationale\": \"...\"}\n"
    )
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]


def judge_row(row: dict[str, str], config: ModelConfig) -> dict[str, str]:
    response = chat_completion(config, build_messages(row))
    content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
    parsed = parse_json(str(content))
    satisfied = bool(parsed.get("judge_satisfied"))
    confidence = parsed.get("judge_confidence", "")
    rationale = str(parsed.get("judge_rationale", "")).strip()
    out = dict(row)
    out["judge_satisfied"] = "true" if satisfied else "false"
    out["judge_confidence"] = str(confidence)
    out["judge_rationale"] = rationale
    out["judge_model"] = config.model
    out["judge_provider"] = config.provider
    return out


def to_human_compatible(rows: list[dict[str, str]], output: Path) -> None:
    converted = []
    fieldnames = list(rows[0].keys()) if rows else []
    for row in rows:
        item = dict(row)
        item["human_satisfied"] = item.get("judge_satisfied", "")
        item["human_notes"] = f"LLM judge: {item.get('judge_rationale', '')}".strip()
        converted.append(item)
    for field in ("human_satisfied", "human_notes"):
        if field not in fieldnames:
            fieldnames.append(field)
    write_rows(output, converted, fieldnames)


def main() -> int:
    parser = argparse.ArgumentParser(description="Label audit samples with an LLM judge.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--human-compatible-output", type=Path)
    args = parser.parse_args()

    rows, fields = read_rows(args.input)
    selected = rows[: args.limit] if args.limit else rows
    output_fields = list(fields)
    for field in ("judge_satisfied", "judge_confidence", "judge_rationale", "judge_model", "judge_provider"):
        if field not in output_fields:
            output_fields.append(field)
    existing: dict[str, dict[str, str]] = {}
    if args.resume and args.output.exists():
        prior, _ = read_rows(args.output)
        existing = {row.get("sample_id", ""): row for row in prior if row.get("sample_id")}

    if args.dry_run:
        judged = []
        for row in selected:
            item = dict(row)
            item["judge_satisfied"] = ""
            item["judge_confidence"] = ""
            item["judge_rationale"] = "dry run only"
            item["judge_model"] = ""
            item["judge_provider"] = ""
            judged.append(item)
    else:
        config = ModelConfig.from_env()
        judged = []
        for row in selected:
            sample_id = row.get("sample_id", "")
            if sample_id in existing and existing[sample_id].get("judge_satisfied"):
                judged.append(existing[sample_id])
                continue
            judged.append(judge_row(row, config))
            write_rows(args.output, judged, output_fields)

    write_rows(args.output, judged, output_fields)
    if args.human_compatible_output:
        to_human_compatible(judged, args.human_compatible_output)
    summary = {
        "input": str(args.input),
        "output": str(args.output),
        "rows": len(judged),
        "labeled": sum(1 for row in judged if row.get("judge_satisfied") in {"true", "false"}),
        "dry_run": args.dry_run,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
