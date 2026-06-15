#!/usr/bin/env python3
"""Merge blind human labels back into the full audit sample."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("full_sample_csv", type=Path)
    parser.add_argument("blind_labeled_csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    full_rows = read_csv(args.full_sample_csv)
    blind_rows = read_csv(args.blind_labeled_csv)
    labels = {
        row["sample_id"]: {
            "human_satisfied": row.get("human_satisfied", ""),
            "human_notes": row.get("human_notes", ""),
        }
        for row in blind_rows
        if row.get("sample_id")
    }
    missing = []
    for row in full_rows:
        label = labels.get(row["sample_id"])
        if label is None:
            missing.append(row["sample_id"])
            continue
        row["human_satisfied"] = label["human_satisfied"]
        row["human_notes"] = label["human_notes"]
    write_csv(args.output, full_rows, list(full_rows[0].keys()) if full_rows else [])
    print(
        json.dumps(
            {
                "full_rows": len(full_rows),
                "blind_rows": len(blind_rows),
                "missing_labels": len(missing),
                "output": str(args.output),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
