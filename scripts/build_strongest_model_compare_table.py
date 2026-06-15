#!/usr/bin/env python3
"""Build tables for the strongest-model family comparison plan/results."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PLAN = ROOT / "docs/strongest_model_compare_plan.json"
DEFAULT_OUT = ROOT / "report/tables"


def load_plan(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def best_completed_attempt(run: dict[str, Any]) -> dict[str, Any] | None:
    for attempt in run.get("attempts", []):
        if attempt.get("status") == "complete":
            return attempt
    return None


def aggregate_if_needed(run_id: str, python: str) -> None:
    aggregate = ROOT / "runs" / run_id / "aggregate.json"
    if aggregate.exists():
        return
    subprocess.run([python, "scripts/aggregate_runs.py", run_id], cwd=ROOT, check=True)


def summarize_run(run_id: str, method: str, python: str) -> dict[str, Any]:
    aggregate_if_needed(run_id, python)
    rows = json.loads((ROOT / "runs" / run_id / "aggregate.json").read_text(encoding="utf-8"))
    rows = [row for row in rows if row.get("method") == method and not row.get("dry_run")]
    if not rows:
        return {"n": 0}
    def rate(key: str) -> float:
        return sum(bool(row.get(key)) for row in rows) / len(rows)
    def avg(key: str) -> float | None:
        nums = [float(row[key]) for row in rows if row.get(key) not in {None, ""}]
        return sum(nums) / len(nums) if nums else None
    models = sorted({str(row.get("model", "")) for row in rows if row.get("model")})
    providers = sorted({str(row.get("provider", "")) for row in rows if row.get("provider")})
    return {
        "n": len(rows),
        "model_observed": ",".join(models),
        "provider_observed": ",".join(providers),
        "compile": rate("compile_pass"),
        "render": rate("render_pass"),
        "csr": avg("csr"),
        "rpr": avg("rpr"),
        "ssim": avg("ssim"),
    }


def fmt(value: Any) -> str:
    if value is None or value == "":
        return "--"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def escape_tex(value: str) -> str:
    return value.replace("_", r"\_")


def build_rows(plan: dict[str, Any], python: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    method = plan.get("method", "full_harness")
    for run in plan.get("runs", []):
        attempt = best_completed_attempt(run)
        row = {
            "family": run["family"],
            "target_model": run["model"],
            "fallback_model": run.get("fallback_model") or "",
            "status": run["status"],
            "run_id": "",
            "used_model": "",
            "n": 0,
            "compile": None,
            "render": None,
            "csr": None,
            "rpr": None,
            "ssim": None,
        }
        if attempt:
            row["run_id"] = attempt["run_id"]
            row["used_model"] = attempt["model"]
            summary = summarize_run(attempt["run_id"], method, python)
            row.update(summary)
        rows.append(row)
    return rows


def markdown(rows: list[dict[str, Any]], plan: dict[str, Any]) -> str:
    lines = [
        "# Strongest-model Family Comparison",
        "",
        f"Plan status: **{plan.get('status')}**. Method: `{plan.get('method')}`.",
        "",
        "| Family | Target strongest model | Used model | Status | N | Compile | Render | CSR | RPR | SSIM |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    row["family"],
                    row["target_model"],
                    row["used_model"] or "--",
                    row["status"],
                    str(row["n"]),
                    fmt(row["compile"]),
                    fmt(row["render"]),
                    fmt(row["csr"]),
                    fmt(row["rpr"]),
                    fmt(row["ssim"]),
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "说明：只有 `N > 0` 且非 dry-run 的行可作为真实性能；`blocked_missing_key`、`planned` 和 dry-run 只说明 runner/配置已准备。",
            "",
        ]
    )
    return "\n".join(lines)


def latex(rows: list[dict[str, Any]]) -> str:
    lines = [
        r"\begin{tabular}{lllrrrrr}",
        r"\toprule",
        r"模型族 & 目标最强模型 & 实际模型 & 样例数 & 编译率 & 渲染率 & CSR & RPR \\",
        r"\midrule",
    ]
    for row in rows:
        cells = [
            escape_tex(row["family"]),
            escape_tex(row["target_model"]),
            escape_tex(row["used_model"] or "--"),
            str(row["n"]),
            fmt(row["compile"]),
            fmt(row["render"]),
            fmt(row["csr"]),
            fmt(row["rpr"]),
        ]
        lines.append(" & ".join(cells) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build strongest-model comparison tables.")
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--prefix", default="strongest_model_compare")
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()

    plan = load_plan(args.plan)
    rows = build_rows(plan, args.python)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / f"{args.prefix}.json").write_text(
        json.dumps({"plan": str(args.plan), "rows": rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / f"{args.prefix}.md").write_text(markdown(rows, plan), encoding="utf-8")
    (args.output_dir / f"{args.prefix}.tex").write_text(latex(rows), encoding="utf-8")
    print(json.dumps({"rows": len(rows), "output_dir": str(args.output_dir)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
