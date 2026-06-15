#!/usr/bin/env python3
"""Estimate a per-case selector upper bound over completed method results.

This script deliberately reports an oracle upper bound, not a deployable method:
it chooses the best completed method for each case using post-hoc metrics.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any


DEFAULT_OUTPUT_JSON = Path("docs/selector_oracle.json")
DEFAULT_OUTPUT_MD = Path("docs/selector_oracle.md")
DEFAULT_OUTPUT_TEX = Path("report/tables/selector_oracle.tex")

METHOD_PRIORITY = [
    "full_harness",
    "compile_feedback",
    "plan_then_code",
    "ir_skill",
    "strong_prompt",
    "direct",
    "ablate_no_ir",
    "ablate_no_skill",
    "ablate_no_compile_feedback",
    "ablate_no_render_verification",
    "ablate_no_local_repair",
    "visual_first_harness",
    "schema_first_harness",
    "template_first_harness",
    "two_pass_review_harness",
    "strict_compile_harness",
    "repair_heavy_harness",
]


def parse_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    if math.isnan(number):
        return None
    return number


def parse_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "1", "yes"}:
        return True
    if text in {"false", "0", "no"}:
        return False
    return None


def read_rows(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["_source"] = path.as_posix()
    return rows


def mean(values: list[float | None]) -> float | None:
    numbers = [item for item in values if item is not None]
    if not numbers:
        return None
    return round(sum(numbers) / len(numbers), 4)


def rate(values: list[bool | None]) -> float | None:
    usable = [item for item in values if item is not None]
    if not usable:
        return None
    return round(sum(1 for item in usable if item) / len(usable), 4)


def visual_mean(row: dict[str, Any]) -> float:
    values = [
        parse_float(row.get("ssim")),
        parse_float(row.get("edge_iou")),
        parse_float(row.get("foreground_iou")),
        parse_float(row.get("color_histogram")),
    ]
    return mean(values) or 0.0


def row_score(row: dict[str, Any]) -> float:
    """Same project preference as the method leaderboard, applied per case."""

    csr = parse_float(row.get("csr")) or 0.0
    rpr = parse_float(row.get("rpr"))
    compile_pass = 1.0 if parse_bool(row.get("compile_pass")) else 0.0
    render_pass = 1.0 if parse_bool(row.get("render_pass")) else 0.0
    weighted = (
        0.34 * csr
        + 0.22 * (rpr if rpr is not None else csr)
        + 0.18 * compile_pass
        + 0.16 * render_pass
        + 0.10 * visual_mean(row)
    )
    return round(weighted, 6)


def aggregate_score(summary: dict[str, Any]) -> float:
    """Leaderboard-style score from aggregated metrics, not row-score average."""

    visual = mean(
        [
            summary.get("ssim"),
            summary.get("edge_iou"),
            summary.get("foreground_iou"),
            summary.get("color_histogram"),
        ]
    ) or 0.0
    weighted = (
        0.34 * (summary.get("csr") or 0.0)
        + 0.22 * (summary.get("rpr") if summary.get("rpr") is not None else summary.get("csr") or 0.0)
        + 0.18 * (summary.get("compile_rate") or 0.0)
        + 0.16 * (summary.get("render_rate") or 0.0)
        + 0.10 * visual
    )
    return round(weighted, 4)


def method_rank(method: str) -> int:
    try:
        return METHOD_PRIORITY.index(method)
    except ValueError:
        return len(METHOD_PRIORITY)


def best_row(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def key(row: dict[str, Any]) -> tuple[float, float, float, float, float, int, int]:
        score = row_score(row)
        csr = parse_float(row.get("csr")) or 0.0
        rpr = parse_float(row.get("rpr")) or csr
        compile_pass = 1.0 if parse_bool(row.get("compile_pass")) else 0.0
        render_pass = 1.0 if parse_bool(row.get("render_pass")) else 0.0
        repair_iters = parse_float(row.get("repair_iters"))
        repair_penalty = 9999 if repair_iters is None else int(repair_iters)
        return (score, csr, rpr, compile_pass, render_pass, -repair_penalty, -method_rank(str(row.get("method", ""))))

    return max(rows, key=key)


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    summary = {
        "n": len(rows),
        "compile_rate": rate([parse_bool(row.get("compile_pass")) for row in rows]),
        "render_rate": rate([parse_bool(row.get("render_pass")) for row in rows]),
        "csr": mean([parse_float(row.get("csr")) for row in rows]),
        "rpr": mean([parse_float(row.get("rpr")) for row in rows]),
        "ssim": mean([parse_float(row.get("ssim")) for row in rows]),
        "edge_iou": mean([parse_float(row.get("edge_iou")) for row in rows]),
        "foreground_iou": mean([parse_float(row.get("foreground_iou")) for row in rows]),
        "color_histogram": mean([parse_float(row.get("color_histogram")) for row in rows]),
    }
    summary["score"] = aggregate_score(summary) if rows else None
    return summary


def method_summaries(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get("method", ""))].append(row)
    result = []
    for method, method_rows in grouped.items():
        item = {"method": method, **summarize(method_rows)}
        result.append(item)
    return sorted(result, key=lambda item: (item["score"] or 0.0, item["csr"] or 0.0), reverse=True)


def build_oracle(paths: list[Path], scope_name: str) -> dict[str, Any]:
    all_rows: list[dict[str, Any]] = []
    sources = []
    for path in paths:
        rows = read_rows(path)
        sources.append({"path": path.as_posix(), "rows": len(rows)})
        for row in rows:
            if str(row.get("dry_run", "")).strip().lower() == "true":
                continue
            all_rows.append(row)

    by_case: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in all_rows:
        by_case[str(row.get("case_id"))].append(row)

    selected = []
    for case_id in sorted(by_case):
        choice = best_row(by_case[case_id])
        selected.append(
            {
                "case_id": case_id,
                "method": choice.get("method"),
                "source": choice.get("_source"),
                "score": row_score(choice),
                "compile_pass": parse_bool(choice.get("compile_pass")),
                "render_pass": parse_bool(choice.get("render_pass")),
                "csr": parse_float(choice.get("csr")),
                "rpr": parse_float(choice.get("rpr")),
                "ssim": parse_float(choice.get("ssim")),
                "edge_iou": parse_float(choice.get("edge_iou")),
                "foreground_iou": parse_float(choice.get("foreground_iou")),
                "color_histogram": parse_float(choice.get("color_histogram")),
                "repair_iters": parse_float(choice.get("repair_iters")),
            }
        )

    oracle_rows = [dict(item, dry_run=False) for item in selected]
    for row in oracle_rows:
        row["compile_pass"] = str(row["compile_pass"])
        row["render_pass"] = str(row["render_pass"])
    baseline = method_summaries(all_rows)
    oracle_summary = summarize(oracle_rows)
    best_method = baseline[0] if baseline else None
    gap = None
    if best_method and oracle_summary["score"] is not None and best_method["score"] is not None:
        gap = round(oracle_summary["score"] - best_method["score"], 4)

    method_counts: dict[str, int] = defaultdict(int)
    for item in selected:
        method_counts[str(item["method"])] += 1

    return {
        "status": "complete" if selected else "empty",
        "scope": scope_name,
        "kind": "oracle_upper_bound",
        "proposed_non_oracle_name": "ConstraintRouter",
        "leakage_warning": (
            "This is a post-hoc per-case oracle that uses outcome metrics. "
            "It is an analysis upper bound, not a deployable innovation method."
        ),
        "selection_rule": "per-case max of 0.34*CSR + 0.22*RPR + 0.18*Compile + 0.16*Render + 0.10*VisualMean",
        "sources": sources,
        "oracle_summary": oracle_summary,
        "best_single_method": best_method,
        "oracle_minus_best_single_score": gap,
        "selected_method_counts": dict(sorted(method_counts.items())),
        "selected_cases": selected,
        "single_method_summaries": baseline,
    }


def fmt(value: Any) -> str:
    if value is None or value == "":
        return "--"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def markdown(result: dict[str, Any]) -> str:
    oracle = result["oracle_summary"]
    best = result["best_single_method"] or {}
    lines = [
        "# Selector Oracle Upper Bound",
        "",
        f"Status: **{result['status']}**. Scope: `{result['scope']}`.",
        "",
        f"Kind: `{result['kind']}`. Proposed non-oracle method name: **{result['proposed_non_oracle_name']}**.",
        "",
        f"Leakage warning: {result['leakage_warning']}",
        "",
        f"Selection rule: `{result['selection_rule']}`",
        "",
        "## Sources",
        "",
        "| Aggregate CSV | Rows |",
        "|---|---:|",
    ]
    for source in result["sources"]:
        lines.append(f"| `{source['path']}` | {source['rows']} |")
    lines.extend(
        [
            "",
            "Reproduce:",
            "",
            "```bash",
            (
                "~/.codex/venvs/codex311/bin/python scripts/build_selector_oracle.py "
                + " ".join(source["path"] for source in result["sources"])
                + f" --scope-name {result['scope']}"
            ),
            "```",
            "",
            "## Summary",
            "",
            "| System | N | Score | Compile | Render | CSR | RPR | SSIM |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
            (
                f"| Oracle upper bound | {oracle['n']} | {fmt(oracle['score'])} | {fmt(oracle['compile_rate'])} | "
                f"{fmt(oracle['render_rate'])} | {fmt(oracle['csr'])} | {fmt(oracle['rpr'])} | {fmt(oracle['ssim'])} |"
            ),
        ]
    )
    if best:
        lines.append(
            f"| Best single method `{best['method']}` | {best['n']} | {fmt(best['score'])} | "
            f"{fmt(best['compile_rate'])} | {fmt(best['render_rate'])} | {fmt(best['csr'])} | "
            f"{fmt(best['rpr'])} | {fmt(best['ssim'])} |"
        )
    lines.extend(
        [
            "",
            f"Oracle minus best single score: `{fmt(result['oracle_minus_best_single_score'])}`.",
            "",
            "## Selected Method Counts",
            "",
            "| Method | Cases |",
            "|---|---:|",
        ]
    )
    for method, count in result["selected_method_counts"].items():
        lines.append(f"| `{method}` | {count} |")
    lines.extend(["", "## Per-case Selection", "", "| Case | Selected Method | Score | CSR | RPR | Compile | Render |", "|---|---|---:|---:|---:|---:|---:|"])
    for item in result["selected_cases"]:
        lines.append(
            f"| {item['case_id']} | `{item['method']}` | {fmt(item['score'])} | {fmt(item['csr'])} | "
            f"{fmt(item['rpr'])} | {item['compile_pass']} | {item['render_pass']} |"
        )
    lines.append("")
    return "\n".join(lines)


def latex(result: dict[str, Any]) -> str:
    oracle = result["oracle_summary"]
    best = result["best_single_method"] or {}
    lines = [
        r"\begin{tabular}{lrrrrrr}",
        r"\toprule",
        r"系统 & 样例数 & 综合分 & 编译率 & 渲染率 & CSR & RPR \\",
        r"\midrule",
        (
            "Oracle upper bound"
            + f" & {oracle['n']} & {fmt(oracle['score'])} & {fmt(oracle['compile_rate'])} & "
            + f"{fmt(oracle['render_rate'])} & {fmt(oracle['csr'])} & {fmt(oracle['rpr'])} \\\\"
        ),
    ]
    if best:
        method = str(best["method"]).replace("_", r"\_")
        lines.append(
            f"Best single ({method}) & {best['n']} & {fmt(best['score'])} & {fmt(best['compile_rate'])} & "
            f"{fmt(best['render_rate'])} & {fmt(best['csr'])} & {fmt(best['rpr'])} \\\\"
        )
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            "",
            r"\par\smallskip\noindent\footnotesize{注：Oracle upper bound 为后验逐样例上界，使用 outcome metrics 选最优结果，不能作为可部署方法；它只用于估计未来无泄漏 ConstraintRouter 的潜在空间。}",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build per-case selector oracle upper-bound analysis.")
    parser.add_argument("aggregates", nargs="+", type=Path, help="aggregate.csv files from a comparable case scope")
    parser.add_argument("--scope-name", default="subset12_methods_and_ablation")
    parser.add_argument("--output-json", type=Path, default=DEFAULT_OUTPUT_JSON)
    parser.add_argument("--output-md", type=Path, default=DEFAULT_OUTPUT_MD)
    parser.add_argument("--output-tex", type=Path, default=DEFAULT_OUTPUT_TEX)
    args = parser.parse_args()

    result = build_oracle(args.aggregates, args.scope_name)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_tex.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(markdown(result), encoding="utf-8")
    args.output_tex.write_text(latex(result), encoding="utf-8")
    print(
        json.dumps(
            {
                "status": result["status"],
                "cases": result["oracle_summary"]["n"],
                "oracle_score": result["oracle_summary"]["score"],
                "gap": result["oracle_minus_best_single_score"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
