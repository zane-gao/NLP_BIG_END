#!/usr/bin/env python3
"""Build probe-study tables from audited benchmark results."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "probe_analysis"
TABLE_DIR = ROOT / "report" / "tables"

RUNS = {
    "main36": ROOT / "runs" / "main_full36_20260614",
    "subset12": ROOT / "runs" / "main_subset12_20260614",
    "plan12": ROOT / "runs" / "main_subset12_plan_20260614",
    "ablation12": ROOT / "runs" / "ablation_subset12_20260614",
}

METHOD_LABELS = {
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

METHOD_ORDER = [
    "direct",
    "strong_prompt",
    "plan_then_code",
    "compile_feedback",
    "ir_skill",
    "full_harness",
]

ABLATION_ORDER = [
    "full_harness",
    "ablate_no_ir",
    "ablate_no_skill",
    "ablate_no_compile_feedback",
    "ablate_no_render_verification",
    "ablate_no_local_repair",
]

LAYER_ORDER = ["object", "relation", "geometry", "style", "text"]
LAYER_LABELS = {
    "object": "Object",
    "relation": "Relation",
    "geometry": "Geometry",
    "style": "Style",
    "text": "Text",
}


def parse_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_bool(value: Any) -> bool | None:
    text = str(value).strip().lower()
    if text in {"true", "1", "yes"}:
        return True
    if text in {"false", "0", "no"}:
        return False
    return None


def mean(values: list[float | None]) -> float | None:
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return round(sum(vals) / len(vals), 4)


def rate(values: list[bool | None]) -> float | None:
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return round(sum(1 for v in vals if v) / len(vals), 4)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_case_layers() -> dict[str, dict[str, str]]:
    cases = json.loads((ROOT / "data" / "metadata" / "benchmark_cases.json").read_text(encoding="utf-8"))
    layers: dict[str, dict[str, str]] = {}
    for case in cases:
        layers[case["case_id"]] = {
            item["id"]: item["layer"]
            for item in case.get("target_constraints", [])
        }
    return layers


def row_summary(rows: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "compile_rate": rate([parse_bool(r.get("compile_pass")) for r in rows]),
        "render_rate": rate([parse_bool(r.get("render_pass")) for r in rows]),
        "csr": mean([parse_float(r.get("csr")) for r in rows]),
        "rpr": mean([parse_float(r.get("rpr")) for r in rows]),
        "ssim": mean([parse_float(r.get("ssim")) for r in rows]),
    }


def by_method(rows: list[dict[str, str]], method_order: list[str]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["method"]].append(row)
    result = []
    for method in method_order:
        if method in grouped:
            result.append({"method": method, "label": METHOD_LABELS.get(method, method), **row_summary(grouped[method])})
    return result


def compile_pass_gap(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["method"]].append(row)
    result = []
    for method in METHOD_ORDER:
        method_rows = grouped.get(method, [])
        passed = [r for r in method_rows if parse_bool(r.get("compile_pass")) is True]
        if not method_rows:
            continue
        item = {
            "method": method,
            "label": METHOD_LABELS.get(method, method),
            "all_n": len(method_rows),
            "compile_rate": rate([parse_bool(r.get("compile_pass")) for r in method_rows]),
            "all_csr": mean([parse_float(r.get("csr")) for r in method_rows]),
            "compile_pass_n": len(passed),
            "compile_pass_csr": mean([parse_float(r.get("csr")) for r in passed]),
            "compile_pass_rpr": mean([parse_float(r.get("rpr")) for r in passed]),
            "compile_pass_low_csr_rate": rate([(parse_float(r.get("csr")) or 0.0) < 0.8 for r in passed]) if passed else None,
        }
        result.append(item)
    return result


def layer_matrix(run_root: Path) -> list[dict[str, Any]]:
    case_layers = load_case_layers()
    counts: dict[tuple[str, str], list[bool]] = defaultdict(list)
    for result_path in run_root.glob("*/*/result.json"):
        method = result_path.parts[-3]
        data = json.loads(result_path.read_text(encoding="utf-8"))
        audit = data.get("constraint_audit") or {}
        case_id = data.get("case_id")
        for item in audit.get("constraint_results", []):
            layer = case_layers.get(case_id, {}).get(item.get("id"))
            if layer:
                counts[(method, layer)].append(bool(item.get("satisfied")))
    rows = []
    for method in METHOD_ORDER:
        for layer in LAYER_ORDER:
            vals = counts.get((method, layer), [])
            rows.append(
                {
                    "method": method,
                    "label": METHOD_LABELS.get(method, method),
                    "layer": layer,
                    "layer_label": LAYER_LABELS[layer],
                    "n": len(vals),
                    "satisfaction_rate": round(sum(vals) / len(vals), 4) if vals else None,
                }
            )
    return rows


def ablation_probe(subset_rows: list[dict[str, str]], ablation_rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    full_rows = [r for r in subset_rows if r["method"] == "full_harness"]
    full_item = {"method": "full_harness", "label": METHOD_LABELS["full_harness"], **row_summary(full_rows)}
    result = [full_item]
    result.extend(by_method(ablation_rows, ABLATION_ORDER[1:]))
    baseline_csr = full_item["csr"]
    for item in result:
        item["delta_csr_vs_full"] = round((item.get("csr") or 0.0) - (baseline_csr or 0.0), 4)
    return result


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def fmt(value: Any) -> str:
    if value is None or value == "":
        return "--"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def write_tex_table(path: Path, compile_gap: list[dict[str, Any]], ablations: list[dict[str, Any]]) -> None:
    lines = [
        r"\begin{tabular}{lrrrl}",
        r"\toprule",
        r"诊断对照 & 样例数 & 编译率 & CSR & 关键诊断量 \\",
        r"\midrule",
    ]
    for item in compile_gap:
        if item["method"] in {"direct", "strong_prompt", "compile_feedback", "full_harness"}:
            lines.append(
                f"{item['label']} & {item['all_n']} & {fmt(item['compile_rate'])} & {fmt(item['all_csr'])} & 编译后 CSR={fmt(item.get('compile_pass_csr'))} \\\\"
            )
    lines.append(r"\midrule")
    for item in ablations:
        if item["method"] in {"full_harness", "ablate_no_skill", "ablate_no_compile_feedback", "ablate_no_local_repair"}:
            lines.append(
                f"{item['label']} & {item['n']} & {fmt(item['compile_rate'])} & {fmt(item['csr'])} & $\\Delta$CSR={fmt(item['delta_csr_vs_full'])} \\\\"
            )
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def write_md(path: Path, payload: dict[str, Any]) -> None:
    lines = [
        "# Probe Analysis",
        "",
        "This document summarizes probe-study evidence used to support the mechanism discussion.",
        "",
        "## Key Findings",
        "",
        "- Compile success is not equivalent to constraint satisfaction.",
        "- Prompt-only variants have a limited ceiling on complete 36-case evaluation.",
        "- Compile feedback improves program validity but remains below the full constraint-aware harness.",
        "- Layer-wise constraint audit shows object/relation/geometry/style/text failures are measurable after compilation.",
        "- Ablations show skill retrieval, compile feedback, and local repair contribute to the final method.",
        "",
    ]
    lines.append("## Main Probe Summary")
    lines.extend(["", "| Method | N | Compile | CSR | Compile-pass CSR | Low CSR among compiled |", "|---|---:|---:|---:|---:|---:|"])
    for item in payload["compile_pass_gap"]:
        lines.append(
            f"| {item['label']} | {item['all_n']} | {fmt(item['compile_rate'])} | {fmt(item['all_csr'])} | "
            f"{fmt(item['compile_pass_csr'])} | {fmt(item['compile_pass_low_csr_rate'])} |"
        )
    lines.extend(["", "## Ablation Probe", "", "| Variant | N | Compile | CSR | RPR | Delta CSR |", "|---|---:|---:|---:|---:|---:|"])
    for item in payload["ablation_probe"]:
        lines.append(
            f"| {item['label']} | {item['n']} | {fmt(item['compile_rate'])} | {fmt(item['csr'])} | {fmt(item['rpr'])} | {fmt(item['delta_csr_vs_full'])} |"
        )
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    main36 = read_csv(RUNS["main36"] / "aggregate.csv")
    subset12 = read_csv(RUNS["subset12"] / "aggregate.csv")
    plan12 = read_csv(RUNS["plan12"] / "aggregate.csv")
    ablation12 = read_csv(RUNS["ablation12"] / "aggregate.csv")

    payload = {
        "main36_summary": by_method(main36, METHOD_ORDER),
        "subset12_summary": by_method(subset12 + plan12, METHOD_ORDER),
        "compile_pass_gap": compile_pass_gap(main36),
        "layer_matrix": layer_matrix(RUNS["main36"]),
        "ablation_probe": ablation_probe(subset12, ablation12),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "probe_analysis.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(OUT_DIR / "main36_summary.csv", payload["main36_summary"])
    write_csv(OUT_DIR / "compile_pass_gap.csv", payload["compile_pass_gap"])
    write_csv(OUT_DIR / "layer_matrix.csv", payload["layer_matrix"])
    write_csv(OUT_DIR / "ablation_probe.csv", payload["ablation_probe"])
    write_md(OUT_DIR / "probe_analysis.md", payload)
    write_tex_table(TABLE_DIR / "probe_summary.tex", payload["compile_pass_gap"], payload["ablation_probe"])
    print(json.dumps({"status": "complete", "outputs": 6}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
