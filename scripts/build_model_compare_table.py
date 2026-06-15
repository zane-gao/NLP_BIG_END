#!/usr/bin/env python3
"""Build report-ready multi-model comparison tables from aggregate runs."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def parse_mapping(items: list[str]) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for item in items:
        if "=" not in item:
            raise ValueError(f"expected label=run_id, got {item!r}")
        label, run_id = item.split("=", 1)
        pairs.append((label.strip(), run_id.strip()))
    return pairs


def read_rows(run_id: str, method: str) -> list[dict[str, Any]]:
    path = ROOT / "runs" / run_id / "aggregate.json"
    if not path.exists():
        raise FileNotFoundError(path)
    rows = json.loads(path.read_text(encoding="utf-8"))
    return [row for row in rows if row.get("method") == method]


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


def summarize(label: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    models = sorted({str(row.get("model", "")) for row in rows if row.get("model")})
    providers = sorted({str(row.get("provider", "")) for row in rows if row.get("provider")})
    model = models[0] if len(models) == 1 else ",".join(models)
    return {
        "label": label,
        "model": model,
        "model_short": short_model_name(model),
        "provider": providers[0] if len(providers) == 1 else ",".join(providers),
        "n": len(rows),
        "compile": bool_rate(rows, "compile_pass"),
        "render": bool_rate(rows, "render_pass"),
        "csr": numeric_mean(rows, "csr"),
        "rpr": numeric_mean(rows, "rpr"),
        "ssim": numeric_mean(rows, "ssim"),
        "repair_iters": numeric_mean(rows, "repair_iters"),
    }


def fmt(value: float | None) -> str:
    return "--" if value is None else f"{value:.3f}"


def short_model_name(model: str) -> str:
    aliases = {
        "gpt-4o-mini": "gpt-4o-mini",
        "deepseek-v4-flash": "ds-v4-flash",
        "claude-sonnet-4-20250514": "claude-sonnet-4",
    }
    return aliases.get(model, model[:18] + "..." if len(model) > 21 else model)


def latex_table(rows: list[dict[str, Any]]) -> str:
    lines = [
        r"\begin{tabular}{llrrrrrrr}",
        r"\toprule",
        r"模型族 & 模型 & 样例数 & 编译率 & 渲染率 & CSR & RPR & SSIM & 修复轮次 \\",
        r"\midrule",
    ]
    for row in rows:
        cells = [
            row["label"],
            row["model_short"].replace("_", r"\_"),
            str(row["n"]),
            fmt(row["compile"]),
            fmt(row["render"]),
            fmt(row["csr"]),
            fmt(row["rpr"]),
            fmt(row["ssim"]),
            fmt(row["repair_iters"]),
        ]
        lines.append(" & ".join(cells) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def markdown_table(rows: list[dict[str, Any]]) -> str:
    lines = [
        "| Model Family | Model | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        cells = [
            row["label"],
            row["model"],
            str(row["n"]),
            fmt(row["compile"]),
            fmt(row["render"]),
            fmt(row["csr"]),
            fmt(row["rpr"]),
            fmt(row["ssim"]),
            fmt(row["repair_iters"]),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", nargs="+", required=True, help="label=run_id entries")
    parser.add_argument("--method", default="full_harness")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "report" / "tables")
    parser.add_argument("--prefix", default="model_compare")
    args = parser.parse_args()

    run_items = parse_mapping(args.runs)
    by_label: dict[str, list[dict[str, Any]]] = {}
    case_sets: dict[str, set[str]] = {}
    for label, run_id in run_items:
        rows = read_rows(run_id, args.method)
        by_label[label] = rows
        case_sets[label] = {str(row.get("case_id")) for row in rows}

    common_cases = set.intersection(*case_sets.values()) if case_sets else set()
    full_rows = [summarize(label, by_label[label]) for label, _ in run_items]
    common_rows = [
        summarize(label, [row for row in by_label[label] if str(row.get("case_id")) in common_cases])
        for label, _ in run_items
    ]

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / f"{args.prefix}_full.tex").write_text(latex_table(full_rows), encoding="utf-8")
    (args.output_dir / f"{args.prefix}_common.tex").write_text(latex_table(common_rows), encoding="utf-8")

    summary = [
        "# Multi-model Comparison",
        "",
        f"Method: `{args.method}`.",
        f"Common cases: {', '.join(sorted(common_cases)) if common_cases else 'none'}.",
        "",
        "## Per-run available cases",
        "",
        markdown_table(full_rows),
        "",
        "## Common-case subset",
        "",
        markdown_table(common_rows),
        "",
    ]
    (args.output_dir / f"{args.prefix}_summary.md").write_text("\n".join(summary), encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(args.output_dir),
                "prefix": args.prefix,
                "method": args.method,
                "runs": [{"label": label, "run_id": run_id, "n": len(by_label[label])} for label, run_id in run_items],
                "common_cases": sorted(common_cases),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
