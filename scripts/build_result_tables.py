#!/usr/bin/env python3
"""Build report-ready result tables from aggregate benchmark runs."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


DEFAULT_MAIN_METHODS = [
    "direct",
    "strong_prompt",
    "plan_then_code",
    "compile_feedback",
    "ir_skill",
    "full_harness",
]
DEFAULT_ABLATION_METHODS = [
    "full_harness",
    "ablate_no_ir",
    "ablate_no_skill",
    "ablate_no_compile_feedback",
    "ablate_no_render_verification",
    "ablate_no_local_repair",
]
DISPLAY_NAMES = {
    "direct": "Direct",
    "strong_prompt": "Strong Prompt",
    "plan_then_code": "Plan-then-Code",
    "compile_feedback": "Compile Feedback",
    "ir_skill": "IR + Skill",
    "full_harness": "ConstraintWeave",
    "ablate_no_ir": "w/o Constraint IR",
    "ablate_no_skill": "w/o Skill Retrieval",
    "ablate_no_compile_feedback": "w/o Compile Feedback",
    "ablate_no_render_verification": "w/o Render Verification",
    "ablate_no_local_repair": "w/o Local Repair",
}


def parse_list(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def read_aggregate(run_id: str) -> list[dict[str, Any]]:
    json_path = ROOT / "runs" / run_id / "aggregate.json"
    csv_path = ROOT / "runs" / run_id / "aggregate.csv"
    if json_path.exists():
        return json.loads(json_path.read_text(encoding="utf-8"))
    if not csv_path.exists():
        raise FileNotFoundError(f"missing aggregate for run {run_id}: {json_path} or {csv_path}")
    with csv_path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_runs(run_ids: list[str]) -> dict[str, dict[str, dict[str, Any]]]:
    """按 method/case_id 合并多轮结果；后面的 run 覆盖前面的同键结果。"""

    grouped: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for run_id in run_ids:
        for row in read_aggregate(run_id):
            method = str(row.get("method", "")).strip()
            case_id = str(row.get("case_id", "")).strip()
            if method and case_id:
                merged = dict(row)
                merged["_source_run_id"] = run_id
                grouped[method][case_id] = merged
    return grouped


def to_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def bool_rate(rows: list[dict[str, Any]], key: str) -> float | None:
    if not rows:
        return None
    return sum(str(row.get(key)).lower() == "true" or row.get(key) is True for row in rows) / len(rows)


def numeric_mean(rows: list[dict[str, Any]], key: str) -> float | None:
    values = [to_float(row.get(key)) for row in rows]
    numbers = [value for value in values if value is not None]
    return mean(numbers) if numbers else None


def summarize_method(method: str, rows_by_case: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows = list(rows_by_case.values())
    return {
        "method": method,
        "display": DISPLAY_NAMES.get(method, method),
        "n": len(rows),
        "compile": bool_rate(rows, "compile_pass"),
        "render": bool_rate(rows, "render_pass"),
        "csr": numeric_mean(rows, "csr"),
        "rpr": numeric_mean(rows, "rpr"),
        "ssim": numeric_mean(rows, "ssim"),
        "repair_iters": numeric_mean(rows, "repair_iters"),
        "source_runs": sorted({str(row.get("_source_run_id", "")) for row in rows if row.get("_source_run_id")}),
    }


def summarize_methods(
    grouped: dict[str, dict[str, dict[str, Any]]],
    methods: list[str],
    *,
    require_all: bool,
) -> tuple[list[dict[str, Any]], list[str]]:
    summaries: list[dict[str, Any]] = []
    missing: list[str] = []
    for method in methods:
        rows_by_case = grouped.get(method, {})
        if not rows_by_case:
            missing.append(method)
            if require_all:
                continue
            continue
        summaries.append(summarize_method(method, rows_by_case))
    return summaries, missing


def fmt(value: float | None) -> str:
    return "--" if value is None else f"{value:.3f}"


def latex_table(rows: list[dict[str, Any]], *, include_repair: bool) -> str:
    cols = "lrrrrrrr" if include_repair else "lrrrrrr"
    header = (
        "方法 & 样例数 & 编译率 & 渲染率 & CSR & RPR & SSIM & 修复轮次 \\\\"
        if include_repair
        else "方法 & 样例数 & 编译率 & 渲染率 & CSR & RPR & SSIM \\\\"
    )
    lines = [f"\\begin{{tabular}}{{{cols}}}", "\\toprule", header, "\\midrule"]
    for row in rows:
        cells = [
            row["display"],
            str(row["n"]),
            fmt(row["compile"]),
            fmt(row["render"]),
            fmt(row["csr"]),
            fmt(row["rpr"]),
            fmt(row["ssim"]),
        ]
        if include_repair:
            cells.append(fmt(row["repair_iters"]))
        lines.append(" & ".join(cells) + " \\\\")
    lines.extend(["\\bottomrule", "\\end{tabular}", ""])
    return "\n".join(lines)


def markdown_table(rows: list[dict[str, Any]], *, include_repair: bool) -> str:
    header = "| Method | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---:|"
    if not include_repair:
        header = "| Method | N | Compile | Render | CSR | RPR | SSIM |"
        sep = "|---|---:|---:|---:|---:|---:|---:|"
    lines = [header, sep]
    for row in rows:
        cells = [
            row["display"],
            str(row["n"]),
            fmt(row["compile"]),
            fmt(row["render"]),
            fmt(row["csr"]),
            fmt(row["rpr"]),
            fmt(row["ssim"]),
        ]
        if include_repair:
            cells.append(fmt(row["repair_iters"]))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_outputs(
    output_dir: Path,
    main_rows: list[dict[str, Any]],
    ablation_rows: list[dict[str, Any]],
    main_runs: list[str],
    ablation_runs: list[str],
    missing_main: list[str],
    missing_ablation: list[str],
    main_table_name: str,
    ablation_table_name: str,
    summary_name: str,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / main_table_name).write_text(
        latex_table(main_rows, include_repair=True), encoding="utf-8"
    )
    (output_dir / ablation_table_name).write_text(
        latex_table(ablation_rows, include_repair=False), encoding="utf-8"
    )
    summary_lines = [
        "# Result Summary",
        "",
        "## Main subset",
        "",
        f"Run ids: {', '.join(f'`{run}`' for run in main_runs)}.",
        "",
        markdown_table(main_rows, include_repair=True),
        "",
        "## Ablation subset",
        "",
        f"Run ids: {', '.join(f'`{run}`' for run in ablation_runs)}.",
        "",
        markdown_table(ablation_rows, include_repair=False),
        "",
        "All CSR/RPR values come from `scripts/audit_constraints.py`. Compiled samples are LLM-audited; compile-failed samples are deterministically counted as all target constraints violated.",
        "",
    ]
    if missing_main or missing_ablation:
        summary_lines.extend(
            [
                "## Missing Methods",
                "",
                f"- Main: {', '.join(missing_main) if missing_main else 'none'}",
                f"- Ablation: {', '.join(missing_ablation) if missing_ablation else 'none'}",
                "",
            ]
        )
    (output_dir / summary_name).write_text("\n".join(summary_lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--main-runs", required=True, help="comma-separated run ids for main table")
    parser.add_argument("--ablation-runs", required=True, help="comma-separated run ids for ablation table")
    parser.add_argument("--main-methods", default=",".join(DEFAULT_MAIN_METHODS))
    parser.add_argument("--ablation-methods", default=",".join(DEFAULT_ABLATION_METHODS))
    parser.add_argument("--output-dir", type=Path, default=ROOT / "report" / "tables")
    parser.add_argument("--main-table-name", default="main_subset12_results.tex")
    parser.add_argument("--ablation-table-name", default="ablation_subset12_results.tex")
    parser.add_argument("--summary-name", default="result_summary.md")
    parser.add_argument("--require-all", action="store_true", help="exit non-zero if requested methods are missing")
    args = parser.parse_args()

    main_runs = parse_list(args.main_runs)
    ablation_runs = parse_list(args.ablation_runs)
    main_grouped = load_runs(main_runs)
    # 消融表中的完整方法基线来自同一代表子集主实验；因此把主实验和消融 run 一起作为候选来源。
    ablation_grouped = load_runs(main_runs + ablation_runs)
    main_rows, missing_main = summarize_methods(
        main_grouped,
        parse_list(args.main_methods),
        require_all=args.require_all,
    )
    ablation_rows, missing_ablation = summarize_methods(
        ablation_grouped,
        parse_list(args.ablation_methods),
        require_all=args.require_all,
    )
    write_outputs(
        args.output_dir,
        main_rows,
        ablation_rows,
        main_runs,
        ablation_runs,
        missing_main,
        missing_ablation,
        args.main_table_name,
        args.ablation_table_name,
        args.summary_name,
    )
    status = {
        "output_dir": str(args.output_dir),
        "main_runs": main_runs,
        "ablation_runs": ablation_runs,
        "main_methods": [row["method"] for row in main_rows],
        "ablation_methods": [row["method"] for row in ablation_rows],
        "missing_main": missing_main,
        "missing_ablation": missing_ablation,
    }
    print(json.dumps(status, ensure_ascii=False))
    if args.require_all and (missing_main or missing_ablation):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
