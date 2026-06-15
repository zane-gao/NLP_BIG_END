#!/usr/bin/env python3
"""Aggregate BIG_END benchmark run artifacts into CSV/JSON tables."""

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


def flatten_result(method: str, case_id: str, result: dict[str, Any]) -> dict[str, Any]:
    compile_info = result.get("compile") or {}
    render_info = result.get("render") or {}
    metrics = result.get("image_metrics") or {}
    return {
        "method": method,
        "case_id": case_id,
        "dry_run": result.get("dry_run"),
        "compile_pass": compile_info.get("compile_pass"),
        "render_pass": render_info.get("render_pass"),
        "image_metric_status": metrics.get("status"),
        "ssim": metrics.get("ssim"),
        "edge_iou": metrics.get("edge_iou"),
        "edge_chamfer_score": metrics.get("edge_chamfer_score"),
        "foreground_iou": metrics.get("foreground_iou"),
        "coverage_balance": metrics.get("coverage_balance"),
        "color_histogram": metrics.get("color_histogram"),
        "csr": result.get("csr") or (result.get("verification") or {}).get("csr"),
        "rpr": result.get("rpr") or (result.get("verification") or {}).get("rpr"),
        "repair_iters": result.get("repair_iters"),
        "model": (result.get("model") or {}).get("model"),
        "provider": (result.get("model") or {}).get("provider"),
        "created_at": result.get("created_at"),
    }


def aggregate(run_id: str) -> list[dict[str, Any]]:
    run_root = ROOT / "runs" / run_id
    if not run_root.exists():
        raise FileNotFoundError(run_root)
    rows: list[dict[str, Any]] = []
    for method_dir in sorted(path for path in run_root.iterdir() if path.is_dir()):
        for case_dir in sorted(path for path in method_dir.iterdir() if path.is_dir()):
            result_path = case_dir / "result.json"
            if not result_path.exists():
                continue
            result = json.loads(result_path.read_text(encoding="utf-8"))
            rows.append(flatten_result(method_dir.name, case_dir.name, result))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    args = parser.parse_args()

    rows = aggregate(args.run_id)
    out_dir = ROOT / "runs" / args.run_id
    json_path = out_dir / "aggregate.json"
    csv_path = out_dir / "aggregate.csv"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    else:
        csv_path.write_text("", encoding="utf-8")
    print(json.dumps({"run_id": args.run_id, "rows": len(rows), "json": str(json_path), "csv": str(csv_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
