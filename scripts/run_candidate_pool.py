#!/usr/bin/env python3
"""Run candidate harness methods and refresh the method leaderboard."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "data/metadata/benchmark_subset_12.jsonl"
DEFAULT_METHODS = [
    "visual_first_harness",
    "schema_first_harness",
    "template_first_harness",
    "two_pass_review_harness",
    "strict_compile_harness",
    "repair_heavy_harness",
]
BASELINE_AGGREGATES = [
    ROOT / "runs/main_full36_20260614/aggregate.csv",
    ROOT / "runs/main_subset12_20260614/aggregate.csv",
    ROOT / "runs/main_subset12_plan_20260614/aggregate.csv",
    ROOT / "runs/ablation_subset12_20260614/aggregate.csv",
]
DEFAULT_PLAN = ROOT / "docs/candidate_pool_plan.json"


def run_cmd(cmd: list[str], execute: bool) -> dict[str, object]:
    if not execute:
        return {"command": " ".join(cmd), "status": "planned", "returncode": None, "stdout_tail": "", "stderr_tail": ""}
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    return {
        "command": " ".join(cmd),
        "status": "complete" if proc.returncode == 0 else "failed",
        "returncode": proc.returncode,
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-4000:],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run candidate method pool.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--methods", default=",".join(DEFAULT_METHODS))
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--run-id", default=f"candidate_pool_{datetime.now().strftime('%Y%m%d')}")
    parser.add_argument("--max-repair-iters", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true", help="Actually run benchmark commands.")
    parser.add_argument("--audit", action="store_true", help="Run constraint audit after benchmark.")
    parser.add_argument("--refresh-leaderboard", action="store_true")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--output", type=Path, default=DEFAULT_PLAN)
    args = parser.parse_args()

    run_cmdline = [
        args.python,
        "scripts/run_benchmark.py",
        "--cases",
        str(args.cases),
        "--limit",
        str(args.limit),
        "--methods",
        args.methods,
        "--run-id",
        args.run_id,
        "--max-repair-iters",
        str(args.max_repair_iters),
        "--resume",
    ]
    if args.dry_run:
        run_cmdline.append("--dry-run")
    steps = [{"name": "run_benchmark", **run_cmd(run_cmdline, args.execute)}]

    aggregate_cmd = [args.python, "scripts/aggregate_runs.py", args.run_id]
    if args.execute:
        steps.append({"name": "aggregate", **run_cmd(aggregate_cmd, True)})
    else:
        steps.append({"name": "aggregate", **run_cmd(aggregate_cmd, False)})

    if args.audit and not args.dry_run:
        audit_cmd = [
            args.python,
            "scripts/audit_constraints.py",
            args.run_id,
            "--cases",
            str(args.cases),
            "--methods",
            args.methods,
            "--limit",
            str(args.limit),
        ]
        steps.append({"name": "audit_constraints", **run_cmd(audit_cmd, args.execute)})
        if args.execute:
            steps.append({"name": "aggregate_after_audit", **run_cmd(aggregate_cmd, True)})

    candidate_aggregate = ROOT / f"runs/{args.run_id}/aggregate.csv"
    leaderboard_inputs = [str(path) for path in BASELINE_AGGREGATES]
    leaderboard_inputs.append(str(candidate_aggregate))
    leaderboard_cmd = [args.python, "scripts/build_method_leaderboard.py", *leaderboard_inputs]
    if args.refresh_leaderboard:
        steps.append({"name": "leaderboard", **run_cmd(leaderboard_cmd, args.execute)})
    else:
        steps.append({"name": "leaderboard", **run_cmd(leaderboard_cmd, False)})

    status = "complete" if all(step["status"] in {"complete", "planned"} for step in steps) else "incomplete"
    report = {
        "status": status,
        "run_id": args.run_id,
        "cases": str(args.cases),
        "methods": [item.strip() for item in args.methods.split(",") if item.strip()],
        "limit": args.limit,
        "dry_run": args.dry_run,
        "execute": args.execute,
        "audit": args.audit,
        "steps": steps,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "run_id": args.run_id, "steps": len(steps), "execute": args.execute}, ensure_ascii=False, indent=2))
    return 0 if status == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
