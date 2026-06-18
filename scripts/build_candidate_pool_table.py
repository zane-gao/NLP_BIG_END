#!/usr/bin/env python3
"""Build report table for audited candidate harness pool."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs" / "candidate_pool_yunwu_20260617" / "aggregate.csv"
OUT = ROOT / "report" / "tables" / "candidate_pool_yunwu_results.tex"

DISPLAY = {
    "visual_first_harness": "VisionTrace",
    "schema_first_harness": "SchemaLock",
    "template_first_harness": "TemplateAnchor",
    "two_pass_review_harness": "ReviewRepair",
    "strict_compile_harness": "CompileGuard",
    "repair_heavy_harness": "RepairCascade",
}
ORDER = [
    "visual_first_harness",
    "schema_first_harness",
    "template_first_harness",
    "two_pass_review_harness",
    "strict_compile_harness",
    "repair_heavy_harness",
]


def fmt(value: float) -> str:
    return f"{value:.3f}"


def main() -> int:
    rows = list(csv.DictReader(RUN.open(newline="", encoding="utf-8")))
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["method"]].append(row)
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"候选方法 & 编译率 & 渲染率 & CSR & RPR & SSIM \\",
        r"\midrule",
    ]
    for method in ORDER:
        method_rows = grouped[method]
        def rate(key: str) -> float:
            return sum(str(row.get(key)).lower() == "true" for row in method_rows) / len(method_rows)
        def avg(key: str) -> float:
            return mean(float(row[key]) for row in method_rows if row.get(key) not in {"", None})
        lines.append(
            " & ".join(
                [
                    DISPLAY[method],
                    fmt(rate("compile_pass")),
                    fmt(rate("render_pass")),
                    fmt(avg("csr")),
                    fmt(avg("rpr")),
                    fmt(avg("ssim")),
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
