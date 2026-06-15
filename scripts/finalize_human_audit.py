#!/usr/bin/env python3
"""Finalize blind human-audit labels and generate agreement reports."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import analyze_human_audit


DEFAULT_DIR = Path("docs/human_audit/subset12_20260614")
TRUE_FALSE = {"true", "false"}


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def normalize_label(value: str) -> str:
    return value.strip().lower()


def label_status(rows: list[dict[str, str]]) -> dict[str, Any]:
    labeled = 0
    invalid: list[str] = []
    unlabeled: list[str] = []
    for idx, row in enumerate(rows, start=1):
        label = normalize_label(row.get("human_satisfied", ""))
        sample_id = row.get("sample_id") or f"row-{idx}"
        if label in TRUE_FALSE:
            labeled += 1
        elif label:
            invalid.append(sample_id)
        else:
            unlabeled.append(sample_id)
    return {
        "total": len(rows),
        "labeled": labeled,
        "unlabeled": len(unlabeled),
        "invalid": len(invalid),
        "unlabeled_sample_ids": unlabeled[:20],
        "invalid_sample_ids": invalid[:20],
    }


def merge_rows(full_rows: list[dict[str, str]], blind_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    labels = {
        row["sample_id"]: {
            "human_satisfied": normalize_label(row.get("human_satisfied", "")),
            "human_notes": row.get("human_notes", "").strip(),
        }
        for row in blind_rows
        if row.get("sample_id")
    }
    merged: list[dict[str, str]] = []
    missing: list[str] = []
    for row in full_rows:
        item = dict(row)
        label = labels.get(item.get("sample_id", ""))
        if label is None:
            missing.append(item.get("sample_id", ""))
        else:
            item["human_satisfied"] = label["human_satisfied"]
            item["human_notes"] = label["human_notes"]
        merged.append(item)
    if missing:
        preview = ", ".join(missing[:5])
        raise ValueError(f"blind CSV misses {len(missing)} sample_id values, e.g. {preview}")
    return merged


def write_jsonl(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.write_text(
        "".join(json.dumps({field: row.get(field, "") for field in fieldnames}, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge blind human labels and generate agreement reports.")
    parser.add_argument("--audit-dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--sample", type=Path, help="Full sample CSV. Defaults to audit-dir/human_audit_sample.csv.")
    parser.add_argument("--blind", type=Path, help="Blind labeled CSV. Defaults to audit-dir/human_audit_blind.csv.")
    parser.add_argument("--output", type=Path, help="Merged labeled CSV. Defaults to audit-dir/human_audit_labeled.csv.")
    parser.add_argument("--require-complete", action="store_true", help="Exit non-zero if any human labels are blank or invalid.")
    args = parser.parse_args()

    audit_dir = args.audit_dir
    sample_csv = args.sample or audit_dir / "human_audit_sample.csv"
    blind_csv = args.blind or audit_dir / "human_audit_blind.csv"
    output_csv = args.output or audit_dir / "human_audit_labeled.csv"

    full_rows, full_fields = read_csv(sample_csv)
    blind_rows, blind_fields = read_csv(blind_csv)
    for required in ("sample_id", "human_satisfied", "human_notes"):
        if required not in blind_fields:
            raise ValueError(f"blind CSV missing required field: {required}")
    status = label_status(blind_rows)
    if args.require_complete and (status["unlabeled"] or status["invalid"]):
        print(json.dumps({"status": status, "error": "human audit labels are incomplete"}, ensure_ascii=False, indent=2))
        return 2

    merged = merge_rows(full_rows, blind_rows)
    write_csv(output_csv, merged, full_fields)
    write_jsonl(output_csv.with_suffix(".jsonl"), merged, full_fields)

    summary = {
        "sample_path": str(output_csv),
        "total_rows": len(merged),
        "overall": analyze_human_audit.metrics(merged),
        "by_method": analyze_human_audit.grouped_metrics(merged, "method"),
        "by_layer": analyze_human_audit.grouped_metrics(merged, "layer"),
    }
    audit_dir.mkdir(parents=True, exist_ok=True)
    (audit_dir / "human_audit_agreement.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (audit_dir / "human_audit_agreement.md").write_text(
        analyze_human_audit.markdown_report(summary),
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "status": status,
                "merged_csv": str(output_csv),
                "merged_jsonl": str(output_csv.with_suffix(".jsonl")),
                "agreement_json": str(audit_dir / "human_audit_agreement.json"),
                "agreement_md": str(audit_dir / "human_audit_agreement.md"),
                "overall": summary["overall"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
