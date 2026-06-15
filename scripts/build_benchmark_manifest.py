#!/usr/bin/env python3
"""Build the BIG_END 36-case benchmark manifest from midterm data and TeXample."""

from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MIDTERM_CASES = ROOT / "data" / "metadata" / "midterm_tikz_cases.json"
TARGET_DIR = ROOT / "benchmark" / "targets"
OUT_CASES = ROOT / "data" / "metadata" / "benchmark_cases.json"
OUT_TASKS = ROOT / "data" / "metadata" / "benchmark_tasks.jsonl"
OUT_STATS = ROOT / "data" / "metadata" / "dataset_stats.json"


USER_AGENT = "BIG_END_TikZ_Constraint_Benchmark/0.1"


NEW_CASES = [
    {
        "title": "Data flow diagram",
        "category": "flow/process",
        "visual_goal": "数据处理模块、输入输出和有向数据流构成的数据流图。",
        "tags": ["flow", "directed_edges", "process_nodes"],
    },
    {
        "title": "Fault tree",
        "category": "tree/hierarchy",
        "visual_goal": "以故障事件为根节点、逻辑门和叶子事件组成的层级树。",
        "tags": ["tree", "logic_gates", "hierarchy"],
    },
    {
        "title": "Finite impulse response filter",
        "category": "signal/block diagram",
        "visual_goal": "延迟单元、抽头、加法器和信号箭头组成的 FIR 滤波器框图。",
        "tags": ["signal_flow", "blocks", "arrows"],
    },
    {
        "title": "Free body diagrams",
        "category": "geometry/physics",
        "visual_goal": "刚体、受力箭头、角度和重力标注组成的物理受力图。",
        "tags": ["geometry", "arrows", "labels"],
    },
    {
        "title": "Kalman Filter System Model",
        "category": "control/system",
        "visual_goal": "状态估计、观测、反馈和噪声节点组成的卡尔曼滤波系统图。",
        "tags": ["control", "feedback", "blocks"],
    },
    {
        "title": "Mindmap",
        "category": "tree/hierarchy",
        "visual_goal": "中心主题向多层分支发散的思维导图。",
        "tags": ["mindmap", "radial_layout", "hierarchy"],
    },
    {
        "title": "Probability tree",
        "category": "tree/probability",
        "visual_goal": "分支概率、事件标签和叶子结果组成的概率树。",
        "tags": ["tree", "labels", "probability"],
    },
    {
        "title": "Prim’s algorithm",
        "category": "graph/algorithm",
        "visual_goal": "加权图中节点、边权和最小生成树高亮的算法示意。",
        "tags": ["graph", "weights", "highlight"],
    },
    {
        "title": "Scatterplot",
        "category": "plot/statistics",
        "visual_goal": "坐标轴、离散点和趋势分布构成的散点图。",
        "tags": ["plot", "axes", "points"],
    },
    {
        "title": "Scenario tree",
        "category": "tree/decision",
        "visual_goal": "多阶段情景节点和分支构成的决策/场景树。",
        "tags": ["tree", "multi_stage", "labels"],
    },
    {
        "title": "Logic diagram",
        "category": "circuit/logic",
        "visual_goal": "逻辑门、输入输出端口和连线组成的逻辑电路图。",
        "tags": ["logic", "circuit", "ports"],
    },
    {
        "title": "Periodic Table of Chemical Elements",
        "category": "dense text/grid",
        "visual_goal": "周期表网格、元素符号、颜色分区和密集文本标签。",
        "tags": ["grid", "dense_text", "color_regions"],
    },
    {
        "title": "Drawing angles using the PG 3.0 angles and quotes libraries",
        "category": "geometry/math",
        "visual_goal": "几何线段、角度弧线和角度标签组成的平面几何图。",
        "tags": ["geometry", "angles", "labels"],
    },
    {
        "title": "Control system principles",
        "category": "control/system",
        "visual_goal": "控制器、被控对象、反馈回路和信号箭头构成的控制系统框图。",
        "tags": ["control", "feedback", "blocks"],
    },
    {
        "title": "Block diagram line junctions",
        "category": "flow/block diagram",
        "visual_goal": "多个模块、折线连接和分叉汇合点组成的框图连线示例。",
        "tags": ["blocks", "junctions", "routing"],
    },
    {
        "title": "Pythagorean triangle with the squares of its sides and labels",
        "category": "geometry/math",
        "visual_goal": "直角三角形、三边正方形和面积/边长标签组成的几何证明图。",
        "tags": ["geometry", "polygons", "labels"],
    },
]


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            attrs_dict = dict(attrs)
            self._href = attrs_dict.get("href")
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href is not None:
            text = " ".join("".join(self._text).split())
            if text:
                self.items.append((text, urllib.parse.urljoin("https://texample.net/list/", self._href)))
            self._href = None
            self._text = []


class MetaImageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.image_url: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "meta":
            return
        attrs_dict = {key.lower(): value for key, value in attrs if key and value}
        prop = attrs_dict.get("property") or attrs_dict.get("name")
        if prop in {"og:image", "twitter:image"} and attrs_dict.get("content"):
            self.image_url = attrs_dict["content"]


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def download(url: str, path: Path) -> tuple[str, int]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest(), len(data)


def slug_from_url(url: str) -> str:
    return urllib.parse.urlparse(url).path.strip("/").split("/")[-1]


def normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold().replace("'", "’")


def find_texample_pages() -> dict[str, str]:
    parser = LinkParser()
    parser.feed(fetch_text("https://texample.net/list/"))
    return {normalize_title(title): url for title, url in parser.items}


def resolve_target_url(page_url: str) -> str | None:
    parser = MetaImageParser()
    parser.feed(fetch_text(page_url))
    if parser.image_url:
        return urllib.parse.urljoin(page_url, parser.image_url)
    slug = slug_from_url(page_url)
    return f"https://texample.net/files/{slug}.png"


def base_constraints(case_id: str, visual_goal: str, tags: list[str]) -> list[dict]:
    layers = [
        ("object", "保留目标图中的主要对象集合"),
        ("relation", "保留主要连接、层级或拓扑关系"),
        ("geometry", "保留关键相对位置、对齐关系和布局方向"),
        ("style", "保留主要颜色、线型、箭头或填充风格"),
        ("text", "保留关键标签、公式或编号文本"),
    ]
    constraints = []
    for index, (layer, desc) in enumerate(layers, start=1):
        constraints.append(
            {
                "id": f"{case_id}-C{index}",
                "layer": layer,
                "description": f"{desc}：{visual_goal}",
                "weight": 1.0,
                "required": True,
                "evidence": ";".join(tags),
            }
        )
    return constraints


def inherited_case(row: dict, index: int) -> dict:
    tags = [row["category"].replace(" ", "_"), "midterm_inherited"]
    case_id = row["id"]
    prompt = (
        "请根据参考图复刻一个可编译的 TikZ 图。要求保持主要对象、空间关系、"
        f"文本标签和视觉风格。图形目标：{row['visual_goal']}"
    )
    return {
        "case_id": case_id,
        "slug": row["slug"],
        "title": row["title"],
        "category": row["category"],
        "task_type": "image_to_tikz",
        "prompt": prompt,
        "source_url": row["page_url"],
        "target_url": row.get("target_url"),
        "target_path": f"benchmark/targets/{case_id}_{row['slug']}.png",
        "previous_tikz_path": f"benchmark/redraws/{case_id}_{row['slug']}.tex",
        "difficulty_tags": tags,
        "target_constraints": base_constraints(case_id, row["visual_goal"], tags),
        "unchanged_constraints": base_constraints(case_id, row["visual_goal"], tags)[:3],
        "metadata": {
            "split": "core",
            "source": "NLP_BIG_MID",
            "midterm_order": index,
            "license": "TeXample.net CC BY-SA 4.0; keep source URL attribution",
        },
    }


def new_case(row: dict, case_id: str, page_url: str) -> dict:
    slug = slug_from_url(page_url)
    target_path = TARGET_DIR / f"{case_id}_{slug}.png"
    target_url = resolve_target_url(page_url)
    sha256 = None
    size = None
    if target_url:
        try:
            sha256, size = download(target_url, target_path)
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"warning: could not download {target_url}: {exc}")
    prompt = (
        "请根据参考图复刻一个可编译的 TikZ 图。要求显式保持对象、连线/层级、"
        f"几何布局、样式和文本标签。图形目标：{row['visual_goal']}"
    )
    return {
        "case_id": case_id,
        "slug": slug,
        "title": row["title"],
        "category": row["category"],
        "task_type": "image_to_tikz",
        "prompt": prompt,
        "source_url": page_url,
        "target_url": target_url,
        "target_path": f"benchmark/targets/{case_id}_{slug}.png",
        "difficulty_tags": row["tags"],
        "target_constraints": base_constraints(case_id, row["visual_goal"], row["tags"]),
        "unchanged_constraints": base_constraints(case_id, row["visual_goal"], row["tags"])[:3],
        "metadata": {
            "split": "extension",
            "source": "TeXample.net",
            "license": "TeXample.net CC BY-SA 4.0; keep source URL attribution",
            "target_sha256": sha256,
            "target_bytes": size,
        },
    }


def build_tasks(cases: list[dict]) -> list[dict]:
    tasks: list[dict] = []
    for case in cases:
        tasks.append(case)
    for case in cases[:18]:
        text_case = dict(case)
        text_case["case_id"] = f"{case['case_id']}-TXT"
        text_case["task_type"] = "text_to_tikz"
        text_case["target_path"] = None
        text_case["prompt"] = (
            "只根据文字需求生成 TikZ，不查看参考图。"
            + case["prompt"].split("图形目标：", 1)[-1]
        )
        text_case["metadata"] = {**case["metadata"], "split": "text_probe"}
        tasks.append(text_case)
    for case in cases[:18]:
        for turn, instruction in enumerate(
            [
                "在不改变整体布局和已有标签的前提下，高亮最重要的路径或主干结构。",
                "继续保持上一轮新增高亮，并把关键节点的标签改得更清晰。",
            ],
            start=1,
        ):
            rev_case = dict(case)
            rev_case["case_id"] = f"{case['case_id']}-REV{turn}"
            rev_case["task_type"] = "revision"
            rev_case["revision_instruction"] = instruction
            rev_case["prompt"] = f"请局部修订上一版 TikZ：{instruction}"
            rev_case["metadata"] = {**case["metadata"], "split": "revision_probe", "turn": turn}
            tasks.append(rev_case)
    return tasks


def main() -> int:
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    midterm = json.loads(MIDTERM_CASES.read_text(encoding="utf-8"))
    cases = [inherited_case(row, index) for index, row in enumerate(midterm, start=1)]
    page_map = find_texample_pages()
    for offset, row in enumerate(NEW_CASES, start=21):
        page_url = page_map.get(normalize_title(row["title"]))
        if not page_url:
            raise RuntimeError(f"TeXample page not found for {row['title']}")
        cases.append(new_case(row, f"T{offset:02d}", page_url))

    tasks = build_tasks(cases)
    OUT_CASES.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_TASKS.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in tasks),
        encoding="utf-8",
    )
    stats = {
        "base_cases": len(cases),
        "tasks": len(tasks),
        "image_to_tikz": sum(item["task_type"] == "image_to_tikz" for item in tasks),
        "text_to_tikz": sum(item["task_type"] == "text_to_tikz" for item in tasks),
        "revision": sum(item["task_type"] == "revision" for item in tasks),
        "source": "20 inherited from NLP_BIG_MID; 16 resolved from TeXample list",
    }
    OUT_STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
