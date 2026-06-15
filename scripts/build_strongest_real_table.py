#!/usr/bin/env python3
"""Build strongest-model real-run comparison table from completed aggregates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "report/tables/strongest_model_real.json"
OUT_MD = ROOT / "report/tables/strongest_model_real.md"
OUT_TEX = ROOT / "report/tables/strongest_model_real.tex"
DOC_MD = ROOT / "docs/strongest_model_real.md"

ROWS = [
    {
        "family": "OpenAI",
        "target_model": "gpt-5.5-pro",
        "used_model": "gpt-5.5",
        "run_id": "strongest_real12_openai_fallback_20260614",
        "status": "fallback_partial",
        "note": "Primary gpt-5.5-pro was unavailable through the proxy; fallback gpt-5.5 completed 10/12 before repeated remote disconnects.",
    },
    {
        "family": "Anthropic",
        "target_model": "claude-fable-5",
        "used_model": "claude-opus-4-8",
        "run_id": "strongest_real12_claude_fallback_20260614",
        "status": "fallback_complete",
        "note": "Primary claude-fable-5 unavailable through proxy; fallback claude-opus-4-8 completed 12/12.",
    },
    {
        "family": "DeepSeek",
        "target_model": "deepseek-v4-pro",
        "used_model": "deepseek-v4-pro",
        "run_id": "strongest_real12_deepseek_20260614",
        "status": "complete",
        "note": "Official DeepSeek API completed 12/12.",
    },
    {
        "family": "Gemini",
        "target_model": "gemini-3.1-pro-preview",
        "used_model": "gemini-3.1-pro-preview",
        "run_id": "strongest_real12_gemini_20260614",
        "status": "complete",
        "note": "Polo proxy completed 12/12.",
    },
    {
        "family": "Qwen",
        "target_model": "qwen3.7-max",
        "used_model": "",
        "run_id": "",
        "status": "unavailable",
        "note": "Polo proxy returned model_not_found for qwen3.7-max and qwen3.7-plus; no DashScope key was available.",
    },
]


def load_summary(run_id: str) -> dict[str, Any]:
    if not run_id:
        return {"n": 0}
    path = ROOT / "runs" / run_id / "aggregate.json"
    if not path.is_file():
        return {"n": 0}
    rows = [row for row in json.loads(path.read_text(encoding="utf-8")) if not row.get("dry_run")]
    if not rows:
        return {"n": 0}
    def rate(key: str) -> float:
        return round(sum(1 for row in rows if row.get(key)) / len(rows), 4)
    def avg(key: str) -> float | None:
        values = [float(row[key]) for row in rows if row.get(key) not in {None, ""}]
        return round(sum(values) / len(values), 4) if values else None
    return {
        "n": len(rows),
        "compile": rate("compile_pass"),
        "render": rate("render_pass"),
        "csr": avg("csr"),
        "rpr": avg("rpr"),
        "ssim": avg("ssim"),
        "edge_iou": avg("edge_iou"),
        "foreground_iou": avg("foreground_iou"),
        "color_histogram": avg("color_histogram"),
    }


def fmt(value: Any) -> str:
    if value is None or value == "":
        return "--"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def tex_escape(value: str) -> str:
    return value.replace("_", r"\_")


def build_rows() -> list[dict[str, Any]]:
    return [{**row, **load_summary(row["run_id"])} for row in ROWS]


def markdown(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Strongest-model Real-run Comparison",
        "",
        "This table reports the strongest-model/fallback runs completed in the current environment. Rows with fallback or unavailable status are not direct primary-model measurements.",
        "",
        "| Family | Target | Used | Status | N | Compile | Render | CSR | RPR | SSIM | Note |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['family']} | `{row['target_model']}` | `{row['used_model'] or '--'}` | {row['status']} | "
            f"{row['n']} | {fmt(row.get('compile'))} | {fmt(row.get('render'))} | {fmt(row.get('csr'))} | "
            f"{fmt(row.get('rpr'))} | {fmt(row.get('ssim'))} | {row['note']} |"
        )
    lines.append("")
    return "\n".join(lines)


def latex(rows: list[dict[str, Any]]) -> str:
    lines = [
        r"\resizebox{\linewidth}{!}{%",
        r"\begin{tabular}{llllrrrrr}",
        r"\toprule",
        r"模型族 & 目标模型 & 实测模型 & 状态 & 样例数 & 编译率 & 渲染率 & CSR & RPR \\",
        r"\midrule",
    ]
    for row in rows:
        cells = [
            tex_escape(row["family"]),
            tex_escape(row["target_model"]),
            tex_escape(row["used_model"] or "--"),
            tex_escape(row["status"]),
            str(row["n"]),
            fmt(row.get("compile")),
            fmt(row.get("render")),
            fmt(row.get("csr")),
            fmt(row.get("rpr")),
        ]
        lines.append(" & ".join(cells) + r" \\")
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}%",
            r"}",
            "",
            r"\par\smallskip\noindent\footnotesize{注：fallback 行不是主模型直接成绩；Qwen 因当前缺少可用 DashScope key 且中转无通道，未完成真实运行。}",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    rows = build_rows()
    OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(markdown(rows), encoding="utf-8")
    OUT_TEX.write_text(latex(rows), encoding="utf-8")
    DOC_MD.write_text(markdown(rows), encoding="utf-8")
    print(json.dumps({"rows": len(rows), "real_rows": sum(1 for row in rows if row["n"] > 0)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
