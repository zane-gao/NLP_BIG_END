#!/usr/bin/env python3
"""Check progress and quality of blind human-audit labels."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_AUDIT_DIR = Path("docs/human_audit/subset12_20260614")
VALID_LABELS = {"true", "false"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def normalize_label(value: str) -> str:
    return value.strip().lower()


def group_counts(rows: list[dict[str, str]], field: str) -> dict[str, dict[str, int]]:
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        name = row.get(field, "") or "(missing)"
        label = normalize_label(row.get("human_satisfied", ""))
        if label in VALID_LABELS:
            groups[name]["labeled"] += 1
            groups[name][label] += 1
        elif label:
            groups[name]["invalid"] += 1
        else:
            groups[name]["unlabeled"] += 1
        groups[name]["total"] += 1
    return {name: dict(counts) for name, counts in sorted(groups.items())}


def summarize(rows: list[dict[str, str]]) -> dict[str, Any]:
    labels = Counter()
    unlabeled: list[str] = []
    invalid: list[dict[str, str]] = []
    notes_filled = 0
    labeled_notes_filled = 0

    for idx, row in enumerate(rows, start=1):
        label = normalize_label(row.get("human_satisfied", ""))
        sample_id = row.get("sample_id") or f"row-{idx}"
        has_note = bool(row.get("human_notes", "").strip())
        if has_note:
            notes_filled += 1
        if label in VALID_LABELS:
            labels[label] += 1
            if has_note:
                labeled_notes_filled += 1
        elif label:
            invalid.append({"sample_id": sample_id, "value": row.get("human_satisfied", "")})
        else:
            unlabeled.append(sample_id)

    total = len(rows)
    labeled = labels["true"] + labels["false"]
    return {
        "total": total,
        "labeled": labeled,
        "unlabeled": total - labeled - len(invalid),
        "invalid": len(invalid),
        "true": labels["true"],
        "false": labels["false"],
        "progress": round(labeled / total, 4) if total else 0,
        "notes_filled": notes_filled,
        "labeled_notes_filled": labeled_notes_filled,
        "labeled_note_rate": round(labeled_notes_filled / labeled, 4) if labeled else 0,
        "unlabeled_sample_ids": unlabeled[:30],
        "invalid_labels": invalid[:30],
        "by_method": group_counts(rows, "method"),
        "by_layer": group_counts(rows, "layer"),
        "by_constraint_kind": group_counts(rows, "constraint_kind"),
    }


def markdown_report(summary: dict[str, Any]) -> str:
    lines = [
        "# Human Audit Progress",
        "",
        "## Overall",
        "",
        "| Total | Labeled | Unlabeled | Invalid | True | False | Note Rate |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        (
            f"| {summary['total']} | {summary['labeled']} | {summary['unlabeled']} | "
            f"{summary['invalid']} | {summary['true']} | {summary['false']} | {summary['labeled_note_rate']} |"
        ),
        "",
    ]
    for title, key in (("By Method", "by_method"), ("By Layer", "by_layer"), ("By Constraint Kind", "by_constraint_kind")):
        lines.extend([f"## {title}", "", "| Group | Total | Labeled | Unlabeled | Invalid | True | False |", "|---|---:|---:|---:|---:|---:|---:|"])
        for name, counts in summary[key].items():
            lines.append(
                f"| {name} | {counts.get('total', 0)} | {counts.get('labeled', 0)} | "
                f"{counts.get('unlabeled', 0)} | {counts.get('invalid', 0)} | "
                f"{counts.get('true', 0)} | {counts.get('false', 0)} |"
            )
        lines.append("")
    if summary["unlabeled_sample_ids"]:
        lines.extend(["## First Unlabeled", ""])
        lines.extend(f"- `{sample_id}`" for sample_id in summary["unlabeled_sample_ids"])
        lines.append("")
    if summary["invalid_labels"]:
        lines.extend(["## Invalid Labels", ""])
        lines.extend(f"- `{item['sample_id']}`: `{item['value']}`" for item in summary["invalid_labels"])
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check blind human-audit labeling progress.")
    parser.add_argument("--audit-dir", type=Path, default=DEFAULT_AUDIT_DIR)
    parser.add_argument("--blind", type=Path, help="Blind audit CSV. Defaults to audit-dir/human_audit_blind.csv.")
    parser.add_argument("--output-json", type=Path, help="Progress JSON. Defaults to audit-dir/human_audit_progress.json.")
    parser.add_argument("--output-md", type=Path, help="Progress Markdown. Defaults to audit-dir/human_audit_progress.md.")
    parser.add_argument("--require-complete", action="store_true", help="Exit non-zero unless all labels are valid and complete.")
    parser.add_argument("--min-note-rate", type=float, default=0.0, help="Optional minimum note rate among labeled rows.")
    args = parser.parse_args()

    audit_dir = args.audit_dir
    blind_csv = args.blind or audit_dir / "human_audit_blind.csv"
    output_json = args.output_json or audit_dir / "human_audit_progress.json"
    output_md = args.output_md or audit_dir / "human_audit_progress.md"

    rows = read_csv(blind_csv)
    summary = summarize(rows)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_md.write_text(markdown_report(summary), encoding="utf-8")

    result = {
        "blind_csv": str(blind_csv),
        "output_json": str(output_json),
        "output_md": str(output_md),
        "total": summary["total"],
        "labeled": summary["labeled"],
        "unlabeled": summary["unlabeled"],
        "invalid": summary["invalid"],
        "labeled_note_rate": summary["labeled_note_rate"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    incomplete = summary["labeled"] != summary["total"] or summary["invalid"] != 0
    weak_notes = summary["labeled_note_rate"] < args.min_note_rate
    if args.require_complete and (incomplete or weak_notes):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
