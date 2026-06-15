#!/usr/bin/env python3
"""Analyze agreement between LLM constraint audits and human labels."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


TRUE_VALUES = {"true", "1", "yes", "y", "是", "对", "满足", "pass", "passed"}
FALSE_VALUES = {"false", "0", "no", "n", "否", "不", "不满足", "fail", "failed"}


def parse_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if not text:
        return None
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    return None


def read_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    labeled = []
    for row in rows:
        llm = parse_bool(row.get("llm_satisfied"))
        human = parse_bool(row.get("human_satisfied"))
        if llm is None or human is None:
            continue
        labeled.append((llm, human))
    n = len(labeled)
    if n == 0:
        return {
            "labeled": 0,
            "agreement": None,
            "cohen_kappa": None,
            "tp": 0,
            "tn": 0,
            "fp": 0,
            "fn": 0,
        }
    tp = sum(llm and human for llm, human in labeled)
    tn = sum((not llm) and (not human) for llm, human in labeled)
    fp = sum(llm and (not human) for llm, human in labeled)
    fn = sum((not llm) and human for llm, human in labeled)
    agreement = (tp + tn) / n
    llm_true = (tp + fp) / n
    llm_false = (tn + fn) / n
    human_true = (tp + fn) / n
    human_false = (tn + fp) / n
    expected = llm_true * human_true + llm_false * human_false
    kappa = None if expected == 1 else (agreement - expected) / (1 - expected)
    return {
        "labeled": n,
        "agreement": round(agreement, 4),
        "cohen_kappa": None if kappa is None else round(kappa, 4),
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
    }


def grouped_metrics(rows: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row.get(key, ""))].append(row)
    return {name: metrics(items) for name, items in sorted(groups.items())}


def markdown_report(summary: dict[str, Any]) -> str:
    lines = [
        "# Human Audit Agreement",
        "",
        "## Overall",
        "",
        "| Labeled | Agreement | Cohen's kappa | TP | TN | FP | FN |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    overall = summary["overall"]
    lines.append(
        f"| {overall['labeled']} | {overall['agreement']} | {overall['cohen_kappa']} | "
        f"{overall['tp']} | {overall['tn']} | {overall['fp']} | {overall['fn']} |"
    )
    for title, key in (("By Method", "by_method"), ("By Layer", "by_layer")):
        lines.extend(["", f"## {title}", "", "| Group | Labeled | Agreement | Kappa |", "|---|---:|---:|---:|"])
        for name, item in summary[key].items():
            lines.append(f"| {name} | {item['labeled']} | {item['agreement']} | {item['cohen_kappa']} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("sample_path", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()

    rows = read_rows(args.sample_path)
    summary = {
        "sample_path": str(args.sample_path),
        "total_rows": len(rows),
        "overall": metrics(rows),
        "by_method": grouped_metrics(rows, "method"),
        "by_layer": grouped_metrics(rows, "layer"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "human_audit_agreement.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (args.output_dir / "human_audit_agreement.md").write_text(
            markdown_report(summary),
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
