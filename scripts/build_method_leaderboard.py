#!/usr/bin/env python3
"""Rank TikZ harness methods while preserving the report's evidence scope."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_OUTPUT_JSON = Path("docs/method_leaderboard.json")
DEFAULT_OUTPUT_MD = Path("docs/method_leaderboard.md")
REPORTED_PRIMARY_METHOD = "full_harness"
EXPLORATORY_METHODS = {
    "visual_first_harness",
    "schema_first_harness",
    "template_first_harness",
    "two_pass_review_harness",
    "strict_compile_harness",
    "repair_heavy_harness",
}

COMBINATION_METHOD_NAMES = {
    "full_harness": "ConstraintWeave",
    "visual_first_harness": "VisionTrace Harness",
    "schema_first_harness": "SchemaLock Harness",
    "template_first_harness": "TemplateAnchor Harness",
    "two_pass_review_harness": "ReviewRepair Harness",
    "strict_compile_harness": "CompileGuard Harness",
    "repair_heavy_harness": "RepairCascade Harness",
}

METHOD_NOTES = {
    "direct": "one-shot baseline",
    "strong_prompt": "prompt-only baseline",
    "plan_then_code": "explicit planning baseline",
    "compile_feedback": "compile-feedback baseline",
    "ir_skill": "IR plus skill retrieval baseline",
    "full_harness": "combined IR + skill + compile feedback + local repair",
    "visual_first_harness": "visual decomposition + skill retrieval + repair",
    "schema_first_harness": "intermediate graph schema + skill retrieval + repair",
    "template_first_harness": "template anchoring + skill retrieval + repair",
    "two_pass_review_harness": "self-review + local repair",
    "strict_compile_harness": "compile-conservative generation + repair",
    "repair_heavy_harness": "repair-oriented code structure + repair",
}


@dataclass
class MethodAggregate:
    method: str
    n: int
    compile_rate: float | None
    render_rate: float | None
    csr: float | None
    rpr: float | None
    ssim: float | None
    edge_iou: float | None
    foreground_iou: float | None
    color_histogram: float | None
    repair_iters: float | None
    composite_score: float
    proposed_name: str
    note: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "proposed_name": self.proposed_name,
            "note": self.note,
            "n": self.n,
            "compile_rate": self.compile_rate,
            "render_rate": self.render_rate,
            "csr": self.csr,
            "rpr": self.rpr,
            "ssim": self.ssim,
            "edge_iou": self.edge_iou,
            "foreground_iou": self.foreground_iou,
            "color_histogram": self.color_histogram,
            "repair_iters": self.repair_iters,
            "composite_score": self.composite_score,
        }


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


def read_aggregate(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def mean(values: list[float | None]) -> float | None:
    usable = [item for item in values if item is not None]
    if not usable:
        return None
    return round(sum(usable) / len(usable), 4)


def rate(values: list[bool | None]) -> float | None:
    usable = [item for item in values if item is not None]
    if not usable:
        return None
    return round(sum(1 for item in usable if item) / len(usable), 4)


def score(item: dict[str, Any]) -> float:
    """Composite selection score.

    CSR/RPR dominate because this project evaluates constraint corruption.
    Compile/render are treated as strong reliability terms. Visual metrics are
    secondary evidence for visually plausible TikZ reproduction.
    """

    csr = item.get("csr")
    rpr = item.get("rpr")
    compile_rate = item.get("compile_rate")
    render_rate = item.get("render_rate")
    ssim = item.get("ssim")
    edge_iou = item.get("edge_iou")
    foreground_iou = item.get("foreground_iou")
    color_histogram = item.get("color_histogram")
    visual = mean([ssim, edge_iou, foreground_iou, color_histogram]) or 0.0
    weighted = (
        0.34 * (csr or 0.0)
        + 0.22 * (rpr if rpr is not None else csr or 0.0)
        + 0.18 * (compile_rate or 0.0)
        + 0.16 * (render_rate or 0.0)
        + 0.10 * visual
    )
    return round(weighted, 4)


def aggregate_method(method: str, rows: list[dict[str, Any]]) -> MethodAggregate:
    data = {
        "method": method,
        "n": len(rows),
        "compile_rate": rate([parse_bool(row.get("compile_pass")) for row in rows]),
        "render_rate": rate([parse_bool(row.get("render_pass")) for row in rows]),
        "csr": mean([parse_float(row.get("csr")) for row in rows]),
        "rpr": mean([parse_float(row.get("rpr")) for row in rows]),
        "ssim": mean([parse_float(row.get("ssim")) for row in rows]),
        "edge_iou": mean([parse_float(row.get("edge_iou")) for row in rows]),
        "foreground_iou": mean([parse_float(row.get("foreground_iou")) for row in rows]),
        "color_histogram": mean([parse_float(row.get("color_histogram")) for row in rows]),
        "repair_iters": mean([parse_float(row.get("repair_iters")) for row in rows]),
    }
    data["composite_score"] = score(data)
    return MethodAggregate(
        proposed_name=COMBINATION_METHOD_NAMES.get(method, method),
        note=METHOD_NOTES.get(method, "candidate method"),
        **data,
    )


def build_leaderboard(paths: list[Path]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    sources = []
    for path in paths:
        rows = read_aggregate(path)
        sources.append({"path": str(path), "rows": len(rows)})
        for row in rows:
            if str(row.get("dry_run", "")).strip().lower() == "true":
                continue
            groups[row["method"]].append(row)
    methods = sorted(
        (aggregate_method(method, rows) for method, rows in groups.items()),
        key=lambda item: (item.composite_score, item.csr or 0.0, item.rpr or 0.0, item.compile_rate or 0.0),
        reverse=True,
    )
    winner = methods[0] if methods else None
    primary = next((item for item in methods if item.method == REPORTED_PRIMARY_METHOD), None)
    exploratory = [item for item in methods if item.method in EXPLORATORY_METHODS]
    exploratory_winner = exploratory[0] if exploratory else None
    return {
        "status": "complete" if winner else "empty",
        "selection_rule": "0.34*CSR + 0.22*RPR + 0.18*Compile + 0.16*Render + 0.10*VisualMean(SSIM,EdgeIoU,ForegroundIoU,ColorHist)",
        "sources": sources,
        "winner": None if winner is None else winner.as_dict(),
        "reported_primary_method": None if primary is None else primary.as_dict(),
        "exploratory_candidate_winner": None if exploratory_winner is None else exploratory_winner.as_dict(),
        "scope_note": (
            "ConstraintWeave remains the report's primary method because it has the complete 36-case main comparison. "
            "Exploratory candidate-pool methods are 12-case audited results and require full-task revalidation before replacing the primary method."
        ),
        "leaderboard": [item.as_dict() for item in methods],
    }


def markdown_report(result: dict[str, Any]) -> str:
    lines = ["# Method Leaderboard", "", f"Overall status: **{result['status']}**", ""]
    lines.append(f"Selection rule: `{result['selection_rule']}`")
    lines.append("")
    if result.get("reported_primary_method"):
        primary = result["reported_primary_method"]
        lines.extend(
            [
                "## Reported Primary Method",
                "",
                f"- Raw method id: `{primary['method']}`",
                f"- Report name: **{primary['proposed_name']}**",
                f"- Composite score over currently merged evidence: `{primary['composite_score']}`",
                f"- Scope: complete 36-case main comparison plus available representative-subset evidence.",
                "",
            ]
        )
    if result.get("exploratory_candidate_winner"):
        candidate = result["exploratory_candidate_winner"]
        lines.extend(
            [
                "## Exploratory Candidate-pool Winner",
                "",
                f"- Raw method id: `{candidate['method']}`",
                f"- Proposed method name: **{candidate['proposed_name']}**",
                f"- Composite score: `{candidate['composite_score']}`",
                f"- Scope: audited 12-case candidate-pool run; requires full 36-case and task family revalidation before replacing the primary method.",
                "",
                f"Scope note: {result['scope_note']}",
                "",
            ]
        )
    lines.extend(
        [
            "## Ranking",
            "",
            "| Rank | Method | Proposed Name | N | Score | Compile | Render | CSR | RPR | SSIM | Note |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for idx, item in enumerate(result["leaderboard"], start=1):
        lines.append(
            f"| {idx} | `{item['method']}` | {item['proposed_name']} | {item['n']} | "
            f"{item['composite_score']} | {item['compile_rate']} | {item['render_rate']} | "
            f"{item['csr']} | {item['rpr']} | {item['ssim']} | {item['note']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build method leaderboard and select the innovation method.")
    parser.add_argument("aggregates", nargs="+", type=Path, help="aggregate.csv files")
    parser.add_argument("--output-json", type=Path, default=DEFAULT_OUTPUT_JSON)
    parser.add_argument("--output-md", type=Path, default=DEFAULT_OUTPUT_MD)
    args = parser.parse_args()

    result = build_leaderboard(args.aggregates)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(markdown_report(result), encoding="utf-8")
    print(json.dumps({"status": result["status"], "winner": result["winner"]}, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
