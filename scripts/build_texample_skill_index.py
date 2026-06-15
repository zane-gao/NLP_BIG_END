#!/usr/bin/env python3
"""Create the local TikZ skill pattern index from benchmark cases."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data" / "metadata" / "benchmark_cases.json"
INDEX_JSONL = ROOT / "skills" / "tikz-constraint-harness" / "references" / "texample_pattern_index.jsonl"
INDEX_MD = ROOT / "skills" / "tikz-constraint-harness" / "references" / "texample_patterns.md"


LAYER_TO_HINT = {
    "object": "先列对象清单，避免遗漏或幻觉节点。",
    "relation": "先确定连接表/层级表，再写 TikZ 边。",
    "geometry": "显式声明坐标系、相对定位和对齐基准。",
    "style": "把颜色、线型、箭头、填充集中到样式宏中。",
    "text": "文本和公式单独核对，必要时用节点名绑定标签。",
}


def pattern_summary(case: dict) -> dict:
    layers = [item["layer"] for item in case["target_constraints"]]
    hints = [LAYER_TO_HINT[layer] for layer in layers if layer in LAYER_TO_HINT]
    return {
        "case_id": case["case_id"],
        "title": case["title"],
        "category": case["category"],
        "source_url": case["source_url"],
        "target_path": case["target_path"],
        "tags": case["difficulty_tags"],
        "pattern": {
            "when_to_use": f"适合处理 {case['category']} 类 TikZ 生成、复刻或修订任务。",
            "visual_goal": case["prompt"].split("图形目标：")[-1],
            "constraint_layers": sorted(set(layers)),
            "workflow_hints": hints,
        },
        "license": case["metadata"].get("license", "TeXample.net CC BY-SA 4.0"),
    }


def main() -> int:
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    rows = [pattern_summary(case) for case in cases]
    INDEX_JSONL.parent.mkdir(parents=True, exist_ok=True)
    INDEX_JSONL.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )
    lines = [
        "# TeXample Pattern Index",
        "",
        "本索引从 benchmark case 派生，只保存图形模式、约束层和来源链接；不把 TeXample 全量源码当作无归属私有模板使用。",
        "",
    ]
    for row in rows:
        lines.extend(
            [
                f"## {row['case_id']} {row['title']}",
                f"- Category: {row['category']}",
                f"- Source: {row['source_url']}",
                f"- Tags: {', '.join(row['tags'])}",
                f"- Pattern: {row['pattern']['when_to_use']}",
                f"- Goal: {row['pattern']['visual_goal']}",
                f"- Hints: {' '.join(row['pattern']['workflow_hints'])}",
                "",
            ]
        )
    INDEX_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {INDEX_JSONL.relative_to(ROOT)} and {INDEX_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
