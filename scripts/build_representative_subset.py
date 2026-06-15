#!/usr/bin/env python3
"""Build a deterministic representative subset manifest for API experiments."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "data" / "metadata" / "benchmark_tasks.jsonl"
DEFAULT_OUTPUT = ROOT / "data" / "metadata" / "benchmark_subset_12.jsonl"

# 手工固定代表样例，覆盖图、流程、树、状态机、电路、数学、统计、
# 控制、密集网格和几何类型。顺序稳定，便于复现实验和报告表格。
REPRESENTATIVE_IDS = [
    "T01",  # layered graph
    "T04",  # flowchart
    "T08",  # state machine
    "T10",  # circuit diagram
    "T12",  # tree
    "T15",  # flow diagram
    "T18",  # statistical plot
    "T21",  # data-flow diagram
    "T25",  # control/system
    "T29",  # scatterplot
    "T32",  # dense text/grid
    "T36",  # geometry/math
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.source.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_id = {row["case_id"]: row for row in rows}
    missing = [case_id for case_id in REPRESENTATIVE_IDS if case_id not in by_id]
    if missing:
        raise KeyError(f"missing representative case ids: {missing}")
    selected = [by_id[case_id] for case_id in REPRESENTATIVE_IDS]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in selected) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"output": str(args.output), "case_count": len(selected), "case_ids": REPRESENTATIVE_IDS}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
