#!/usr/bin/env python3
"""Build human-review samples for constraint audit consistency checks."""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.case_loader import load_cases


DEFAULT_CASES = ROOT / "data" / "metadata" / "benchmark_tasks.jsonl"


def constraint_lookup(cases_path: Path) -> dict[str, dict[str, dict[str, Any]]]:
    lookup: dict[str, dict[str, dict[str, Any]]] = {}
    for case in load_cases(cases_path, root=ROOT):
        items: dict[str, dict[str, Any]] = {}
        for item in case.target_constraints:
            items[item.id] = {
                "constraint_kind": "target",
                "constraint_id": item.id,
                "layer": item.layer,
                "description": item.description,
                "case_title": case.title,
                "task_type": case.task_type,
                "prompt": case.prompt,
            }
        for item in case.unchanged_constraints:
            items[item.id] = {
                "constraint_kind": "unchanged",
                "constraint_id": item.id,
                "layer": item.layer,
                "description": item.description,
                "case_title": case.title,
                "task_type": case.task_type,
                "prompt": case.prompt,
            }
        lookup[case.case_id] = items
    return lookup


def result_paths(run_id: str, methods: set[str] | None) -> list[Path]:
    run_root = ROOT / "runs" / run_id
    if not run_root.exists():
        raise FileNotFoundError(run_root)
    paths: list[Path] = []
    for method_dir in sorted(path for path in run_root.iterdir() if path.is_dir()):
        if methods is not None and method_dir.name not in methods:
            continue
        paths.extend(sorted(method_dir.glob("*/result.json")))
    return paths


def read_candidate_excerpt(result_path: Path, max_chars: int) -> str:
    candidate = result_path.parent / "candidate.tex"
    if not candidate.exists():
        return ""
    text = candidate.read_text(encoding="utf-8", errors="replace")
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n% ... truncated by build_human_audit_sample.py ..."


def collect_items(
    run_ids: list[str],
    cases_path: Path,
    methods: set[str] | None,
    include_compile_failed: bool,
    candidate_excerpt_chars: int,
) -> list[dict[str, Any]]:
    lookup = constraint_lookup(cases_path)
    rows: list[dict[str, Any]] = []
    for run_id in run_ids:
        for result_path in result_paths(run_id, methods):
            result = json.loads(result_path.read_text(encoding="utf-8"))
            status = result.get("constraint_verification_status")
            if status == "compile_failed_all_constraints_violated" and not include_compile_failed:
                continue
            audit = result.get("constraint_audit") or {}
            if not audit:
                continue
            case_id = str(result.get("case_id") or result_path.parent.name)
            method = str(result.get("method") or result_path.parent.parent.name)
            case_constraints = lookup.get(case_id, {})
            candidate_excerpt = read_candidate_excerpt(result_path, candidate_excerpt_chars)
            for key, audit_items in (
                ("constraint_results", audit.get("constraint_results") or []),
                ("unchanged_results", audit.get("unchanged_results") or []),
            ):
                for item in audit_items:
                    if not isinstance(item, dict):
                        continue
                    constraint_id = str(item.get("id", "")).strip()
                    meta = case_constraints.get(constraint_id, {})
                    rows.append(
                        {
                            "sample_id": f"{run_id}::{method}::{case_id}::{constraint_id}",
                            "run_id": run_id,
                            "method": method,
                            "case_id": case_id,
                            "task_type": meta.get("task_type", ""),
                            "case_title": meta.get("case_title", ""),
                            "constraint_kind": meta.get(
                                "constraint_kind",
                                "unchanged" if key == "unchanged_results" else "target",
                            ),
                            "constraint_id": constraint_id,
                            "layer": meta.get("layer", ""),
                            "constraint_description": meta.get("description", ""),
                            "llm_satisfied": bool(item.get("satisfied")),
                            "llm_rationale": str(item.get("rationale", "")).strip(),
                            "audit_status": status,
                            "compile_pass": bool((result.get("compile") or {}).get("compile_pass")),
                            "render_pass": bool((result.get("render") or {}).get("render_pass")),
                            "candidate_tex_excerpt": candidate_excerpt,
                            "human_satisfied": "",
                            "human_notes": "",
                        }
                    )
    return rows


def stratified_sample(rows: list[dict[str, Any]], sample_size: int, seed: int) -> list[dict[str, Any]]:
    if sample_size <= 0 or sample_size >= len(rows):
        return rows
    rng = random.Random(seed)
    buckets: dict[tuple[str, str, bool], list[dict[str, Any]]] = {}
    for row in rows:
        key = (str(row["method"]), str(row["layer"]), bool(row["llm_satisfied"]))
        buckets.setdefault(key, []).append(row)

    selected: list[dict[str, Any]] = []
    bucket_items = list(buckets.values())
    for bucket in bucket_items:
        rng.shuffle(bucket)
        selected.append(bucket.pop())
        if len(selected) >= sample_size:
            return selected

    remaining = [row for bucket in bucket_items for row in bucket]
    rng.shuffle(remaining)
    selected.extend(remaining[: sample_size - len(selected)])
    return selected


def write_outputs(rows: list[dict[str, Any]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = output_dir / "human_audit_sample.jsonl"
    csv_path = output_dir / "human_audit_sample.csv"
    jsonl_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    else:
        csv_path.write_text("", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", required=True, help="comma-separated run ids")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--methods", help="comma-separated method filter")
    parser.add_argument("--sample-size", type=int, default=120)
    parser.add_argument("--seed", type=int, default=20260614)
    parser.add_argument("--include-compile-failed", action="store_true")
    parser.add_argument("--candidate-excerpt-chars", type=int, default=4000)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "docs" / "human_audit")
    args = parser.parse_args()

    run_ids = [item.strip() for item in args.runs.split(",") if item.strip()]
    methods = {item.strip() for item in args.methods.split(",") if item.strip()} if args.methods else None
    rows = collect_items(
        run_ids,
        args.cases,
        methods,
        include_compile_failed=args.include_compile_failed,
        candidate_excerpt_chars=args.candidate_excerpt_chars,
    )
    sample = stratified_sample(rows, sample_size=args.sample_size, seed=args.seed)
    write_outputs(sample, args.output_dir)
    status = {
        "runs": run_ids,
        "available_items": len(rows),
        "sampled_items": len(sample),
        "output_dir": str(args.output_dir),
        "include_compile_failed": args.include_compile_failed,
    }
    print(json.dumps(status, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
