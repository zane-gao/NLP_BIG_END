#!/usr/bin/env python3
"""Run the selected harness method on each family's strongest available model."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MATRIX = ROOT / "data/metadata/strongest_model_matrix.json"
DEFAULT_CASES = ROOT / "data/metadata/benchmark_subset_12.jsonl"
DEFAULT_OUT = ROOT / "docs/strongest_model_compare_plan.json"


def load_matrix(path: Path) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def env_has_key(spec: dict[str, Any]) -> bool:
    return bool(os.environ.get(str(spec["api_key_env"])))


def configure_env(spec: dict[str, Any], model: str) -> dict[str, str]:
    env = os.environ.copy()
    env["BIG_END_PROVIDER"] = spec["provider"]
    env["BIG_END_BASE_URL"] = spec["base_url"]
    env["BIG_END_API_PATH"] = spec["api_path"]
    env["BIG_END_API_KEY_ENV"] = spec["api_key_env"]
    env["BIG_END_MODEL"] = model
    extra_body = dict(spec.get("extra_body") or {})
    timeout_sec = extra_body.pop("timeout_sec", None)
    if timeout_sec is not None:
        env["BIG_END_API_TIMEOUT_SEC"] = str(timeout_sec)
    if extra_body:
        env["BIG_END_EXTRA_BODY_JSON"] = json.dumps(extra_body, ensure_ascii=False)
    return env


def build_command(args: argparse.Namespace, run_id: str) -> list[str]:
    cmd = [
        args.python,
        "scripts/run_benchmark.py",
        "--cases",
        str(args.cases),
        "--limit",
        str(args.limit),
        "--methods",
        args.method,
        "--run-id",
        run_id,
        "--max-repair-iters",
        str(args.max_repair_iters),
        "--resume",
    ]
    if args.include_image_url:
        cmd.append("--include-image-url")
    if args.dry_run:
        cmd.append("--dry-run")
    return cmd


def aggregate_run(args: argparse.Namespace, run_id: str) -> dict[str, Any]:
    cmd = [args.python, "scripts/aggregate_runs.py", run_id]
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout_tail": proc.stdout[-2000:],
        "stderr_tail": proc.stderr[-2000:],
    }


def run_one_attempt(args: argparse.Namespace, spec: dict[str, Any], model: str, run_id: str) -> dict[str, Any]:
    cmd = build_command(args, run_id)
    if not args.execute:
        return {
            "model": model,
            "run_id": run_id,
            "status": "planned",
            "returncode": None,
            "command": " ".join(cmd),
            "stdout_tail": "",
            "stderr_tail": "",
            "aggregate": None,
        }

    proc = subprocess.run(cmd, cwd=ROOT, env=configure_env(spec, model), text=True, capture_output=True, check=False)
    status = "complete" if proc.returncode == 0 else "failed"
    aggregate = aggregate_run(args, run_id) if proc.returncode == 0 else None
    return {
        "model": model,
        "run_id": run_id,
        "status": status,
        "returncode": proc.returncode,
        "command": " ".join(cmd),
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-4000:],
        "aggregate": aggregate,
    }


def run_for_model(args: argparse.Namespace, spec: dict[str, Any]) -> dict[str, Any]:
    family_slug = spec["family"].lower().replace(" ", "_")
    run_id = args.run_id_template.format(
        family=family_slug,
        model=str(spec["model"]).replace("/", "_").replace(":", "_"),
        method=args.method,
        date=datetime.now().strftime("%Y%m%d"),
    )
    missing_key = args.execute and not args.dry_run and not env_has_key(spec)
    attempts: list[dict[str, Any]] = []
    status = "blocked_missing_key" if missing_key else "planned"
    if not missing_key:
        primary = run_one_attempt(args, spec, spec["model"], run_id)
        attempts.append(primary)
        status = primary["status"]
        fallback_model = spec.get("fallback_model")
        if args.execute and primary["status"] == "failed" and fallback_model:
            fallback_run_id = f"{run_id}_fallback_{str(fallback_model).replace('/', '_').replace(':', '_')}"
            fallback = run_one_attempt(args, spec, str(fallback_model), fallback_run_id)
            fallback["fallback_for"] = spec["model"]
            attempts.append(fallback)
            status = "complete_with_fallback" if fallback["status"] == "complete" else "failed"

    return {
        "family": spec["family"],
        "model": spec["model"],
        "fallback_model": spec.get("fallback_model"),
        "provider": spec["provider"],
        "base_url": spec["base_url"],
        "api_path": spec["api_path"],
        "api_key_env": spec["api_key_env"],
        "api_key_present": env_has_key(spec),
        "method": args.method,
        "run_id": run_id,
        "dry_run": args.dry_run,
        "status": status,
        "source_url": spec.get("source_url", ""),
        "source_checked_at": spec.get("source_checked_at", ""),
        "selection_policy": spec.get("selection_policy", ""),
        "runtime_validation": spec.get("runtime_validation", ""),
        "note": spec.get("note", ""),
        "attempts": attempts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run strongest-model family comparison.")
    parser.add_argument("--matrix", type=Path, default=DEFAULT_MATRIX)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--method", default="full_harness")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--max-repair-iters", type=int, default=2)
    parser.add_argument("--include-image-url", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true", help="Actually invoke run_benchmark; default only writes a plan.")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--run-id-template", default="strongest_{family}_{method}_{date}")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    specs = load_matrix(args.matrix)
    runs = [run_for_model(args, spec) for spec in specs]
    if args.execute:
        if any(item["status"] == "blocked_missing_key" for item in runs):
            status = "blocked_missing_key"
        elif all(item["status"] in {"complete", "complete_with_fallback"} for item in runs):
            status = "complete"
        else:
            status = "incomplete"
    else:
        status = "plan_ready" if all(item["status"] == "planned" for item in runs) else "incomplete"
    report = {
        "status": status,
        "matrix": str(args.matrix),
        "method": args.method,
        "cases": str(args.cases),
        "limit": args.limit,
        "execute": args.execute,
        "dry_run": args.dry_run,
        "blocked_missing_key": [item["family"] for item in runs if item["status"] == "blocked_missing_key"],
        "runs": runs,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "runs": len(runs), "execute": args.execute}, ensure_ascii=False, indent=2))
    return 0 if report["status"] in {"complete", "plan_ready", "blocked_missing_key"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
