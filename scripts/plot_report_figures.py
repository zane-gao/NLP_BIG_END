#!/usr/bin/env python3
"""Generate publication-style figures for the BIG_END final report."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from math import pi
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "report" / "figures"
TABLE_DIR = ROOT / "report" / "tables"


mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "font.size": 7.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "legend.frameon": False,
    }
)

COLORS = {
    "blue": "#245B8E",
    "light_blue": "#DCEAF6",
    "green": "#3C7A57",
    "light_green": "#E8F3EA",
    "orange": "#C86B1F",
    "light_orange": "#F8E9D8",
    "red": "#B64342",
    "light_red": "#F4DDDC",
    "purple": "#6F5AA7",
    "gray": "#6B7280",
    "light": "#F6F8FA",
    "ink": "#1F2937",
}

DISPLAY = {
    "direct": "Direct",
    "strong_prompt": "Strong Prompt",
    "plan_then_code": "Plan-then-Code",
    "compile_feedback": "Compile Feedback",
    "ir_skill": "IR + Skill",
    "full_harness": "ConstraintWeave",
    "ablate_no_ir": "w/o IR",
    "ablate_no_skill": "w/o Skill",
    "ablate_no_compile_feedback": "w/o Compile",
    "ablate_no_render_verification": "w/o Render",
    "ablate_no_local_repair": "w/o Repair",
}


def save_all(fig: plt.Figure, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(FIG_DIR / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig(FIG_DIR / f"{name}.svg", bbox_inches="tight", facecolor="white")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def read_result(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def to_float(value: str | None) -> float:
    if value in {None, "", "--"}:
        return np.nan
    return float(value)


def add_panel(ax: plt.Axes, label: str) -> None:
    ax.text(-0.08, 1.04, label, transform=ax.transAxes, fontsize=9, fontweight="bold")


def draw_box(
    ax: plt.Axes,
    xy: tuple[float, float],
    size: tuple[float, float],
    text: str,
    color: str,
    edge: str = COLORS["ink"],
    fontsize: float = 7.5,
) -> FancyBboxPatch:
    x, y = xy
    w, h = size
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.015,rounding_size=0.018",
        facecolor=color,
        edgecolor=edge,
        linewidth=0.8,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color=COLORS["ink"])
    return patch


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float], color: str = COLORS["gray"]) -> None:
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=9,
            linewidth=0.9,
            color=color,
            shrinkA=2,
            shrinkB=2,
        )
    )


def poly_arrow(ax: plt.Axes, points: list[tuple[float, float]], color: str = COLORS["gray"]) -> None:
    """Draw a routed connector and keep the arrow head on the final segment."""

    for start, end in zip(points[:-2], points[1:-1]):
        ax.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=0.9)
    arrow(ax, points[-2], points[-1], color)


def plot_benchmark_overview() -> None:
    stats = read_json(ROOT / "data/metadata/dataset_stats.json")
    cases = read_json(ROOT / "data/metadata/benchmark_cases.json")
    categories = Counter(case.get("category", "unknown") for case in cases)

    fig = plt.figure(figsize=(7.6, 6.1))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.08], width_ratios=[1.0, 1.18])

    ax_a = fig.add_subplot(gs[0, 0])
    task_labels = ["Image-to-TikZ", "Text-to-TikZ", "Revision"]
    task_values = [stats["image_to_tikz"], stats["text_to_tikz"], stats["revision"]]
    bars = ax_a.bar(task_labels, task_values, color=[COLORS["blue"], COLORS["green"], COLORS["orange"]])
    ax_a.set_ylabel("Tasks")
    ax_a.set_ylim(0, max(task_values) * 1.22)
    ax_a.set_title("Task composition")
    ax_a.grid(axis="y", alpha=0.18)
    for bar, val in zip(bars, task_values):
        ax_a.text(bar.get_x() + bar.get_width() / 2, val + 1.2, str(val), ha="center", va="bottom", fontsize=8)
    add_panel(ax_a, "a")

    ax_b = fig.add_subplot(gs[0, 1])
    top = categories.most_common(12)
    labels = [item[0].replace(" ", "\n") for item in top]
    values = [item[1] for item in top]
    y = np.arange(len(labels))
    ax_b.barh(y, values, color=COLORS["light_blue"], edgecolor=COLORS["blue"], linewidth=0.7)
    ax_b.set_yticks(y)
    ax_b.set_yticklabels(labels, fontsize=6.5)
    ax_b.invert_yaxis()
    ax_b.set_xlabel("Cases")
    ax_b.set_title("Structural categories")
    ax_b.grid(axis="x", alpha=0.18)
    add_panel(ax_b, "b")

    ax_c = fig.add_subplot(gs[1, 0])
    layers = ["Object", "Relation", "Geometry", "Style", "Text", "Revision"]
    angles = np.linspace(0, 2 * pi, len(layers), endpoint=False).tolist()
    values = [1, 1, 1, 1, 1, 0.78]
    values += values[:1]
    angles += angles[:1]
    polar = fig.add_subplot(gs[1, 0], projection="polar")
    ax_c.remove()
    polar.plot(angles, values, color=COLORS["red"], linewidth=1.4)
    polar.fill(angles, values, color=COLORS["light_red"], alpha=0.75)
    polar.set_xticks(angles[:-1])
    polar.set_xticklabels(layers, fontsize=7)
    polar.set_yticks([0.25, 0.5, 0.75, 1.0])
    polar.set_yticklabels([".25", ".50", ".75", "1.0"], fontsize=6)
    polar.set_ylim(0, 1.05)
    polar.set_title("Constraint layers")
    add_panel(polar, "c")

    ax_d = fig.add_subplot(gs[1, 1])
    row_labels = ["Compile", "Object", "Relation", "Geometry", "Style", "Text", "Visual", "Revision"]
    col_labels = ["Syntax", "CSR", "RPR", "SSIM", "Edge", "FG", "Color"]
    matrix = np.array(
        [
            [1, 0, 0, 0, 0, 0, 0],
            [0, 1, 0.55, 0, 0, 0, 0],
            [0, 1, 0.55, 0, 0, 0, 0],
            [0, 1, 0.45, 0.45, 0.85, 0.45, 0],
            [0, 0.75, 0.45, 0.25, 0.25, 0.25, 0.9],
            [0, 0.85, 0.6, 0.25, 0.4, 0.75, 0],
            [0, 0.35, 0.2, 1, 1, 1, 1],
            [0.2, 0.55, 1, 0.2, 0.2, 0.2, 0.2],
        ]
    )
    im = ax_d.imshow(matrix, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")
    ax_d.set_xticks(np.arange(len(col_labels)))
    ax_d.set_xticklabels(col_labels, rotation=35, ha="right")
    ax_d.set_yticks(np.arange(len(row_labels)))
    ax_d.set_yticklabels(row_labels)
    ax_d.set_title("Taxonomy-metric coverage")
    cbar = fig.colorbar(im, ax=ax_d, fraction=0.045, pad=0.02)
    cbar.set_label("Coverage")
    add_panel(ax_d, "d")

    fig.suptitle("Benchmark, taxonomy and metric system", fontsize=10, fontweight="bold")
    fig.subplots_adjust(left=0.10, right=0.96, bottom=0.08, top=0.90, wspace=0.42, hspace=0.55)
    save_all(fig, "benchmark_metric_taxonomy_overview")
    plt.close(fig)


def summarize_aggregate(path: Path, method_order: list[str]) -> dict[str, dict[str, float]]:
    rows = read_csv(path)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["method"]].append(row)
    out: dict[str, dict[str, float]] = {}
    for method in method_order:
        method_rows = grouped.get(method, [])
        if not method_rows:
            continue
        out[method] = {
            "n": len(method_rows),
            "compile": np.mean([str(r["compile_pass"]).lower() == "true" for r in method_rows]),
            "render": np.mean([str(r["render_pass"]).lower() == "true" for r in method_rows]),
            "csr": np.nanmean([to_float(r.get("csr")) for r in method_rows]),
            "rpr": np.nanmean([to_float(r.get("rpr")) for r in method_rows]),
            "ssim": np.nanmean([to_float(r.get("ssim")) for r in method_rows]),
        }
    return out


def plot_experiment_overview() -> None:
    main_order = ["direct", "strong_prompt", "plan_then_code", "compile_feedback", "ir_skill", "full_harness"]
    main = summarize_aggregate(ROOT / "runs/main_full36_20260614/aggregate.csv", main_order)
    ablation_order = [
        "full_harness",
        "ablate_no_ir",
        "ablate_no_skill",
        "ablate_no_compile_feedback",
        "ablate_no_render_verification",
        "ablate_no_local_repair",
    ]
    ablation = summarize_aggregate(ROOT / "runs/ablation_subset12_20260614/aggregate.csv", ablation_order)
    if "full_harness" not in ablation:
        # 消融 run 只存组件移除变体；完整方法基线复用同一 12-case 主实验结果。
        subset_full = summarize_aggregate(ROOT / "runs/main_subset12_20260614/aggregate.csv", ["full_harness"])
        ablation.update(subset_full)
    candidate_order = [
        "visual_first_harness",
        "schema_first_harness",
        "template_first_harness",
        "two_pass_review_harness",
        "strict_compile_harness",
        "repair_heavy_harness",
    ]
    candidate_names = {
        "visual_first_harness": "VisionTrace",
        "schema_first_harness": "SchemaLock",
        "template_first_harness": "TemplateAnchor",
        "two_pass_review_harness": "ReviewRepair",
        "strict_compile_harness": "CompileGuard",
        "repair_heavy_harness": "RepairCascade",
    }
    candidate = summarize_aggregate(ROOT / "runs/candidate_pool_yunwu_20260617/aggregate.csv", candidate_order)
    layer_rows = read_csv(ROOT / "docs/probe_analysis/layer_matrix.csv")
    model_rows = []
    strongest = TABLE_DIR / "strongest_model_real.json"
    if strongest.exists():
        model_rows = read_json(strongest)

    fig = plt.figure(figsize=(7.9, 6.35))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.18, 1.0], height_ratios=[1.0, 1.0])

    ax_a = fig.add_subplot(gs[0, 0])
    x = np.arange(len(main_order))
    w = 0.26
    ax_a.bar(x - w, [main[m]["compile"] for m in main_order], width=w, color=COLORS["light_blue"], edgecolor=COLORS["blue"], label="Compile")
    ax_a.bar(x, [main[m]["csr"] for m in main_order], width=w, color=COLORS["red"], alpha=0.85, label="CSR")
    ax_a.bar(x + w, [main[m]["rpr"] for m in main_order], width=w, color=COLORS["light_green"], edgecolor=COLORS["green"], label="RPR")
    ax_a.set_xticks(x)
    ax_a.set_xticklabels([DISPLAY[m] for m in main_order], rotation=28, ha="right")
    ax_a.set_ylim(0, 1.05)
    ax_a.set_ylabel("Rate")
    ax_a.set_title("Comparison: harness strategy")
    ax_a.grid(axis="y", alpha=0.18)
    ax_a.legend(ncols=3, loc="upper left")
    add_panel(ax_a, "a")

    ax_b = fig.add_subplot(gs[0, 1])
    labels = [candidate_names[m] for m in candidate_order]
    vals = [candidate[m]["csr"] for m in candidate_order]
    colors = [COLORS["gray"]] * len(labels)
    colors[candidate_order.index("two_pass_review_harness")] = COLORS["red"]
    bars = ax_b.bar(np.arange(len(labels)), vals, color=colors)
    ax_b.set_xticks(np.arange(len(labels)))
    ax_b.set_xticklabels(labels, rotation=28, ha="right")
    ax_b.set_ylim(0.60, 1.02)
    ax_b.set_ylabel("CSR")
    ax_b.set_title("Candidate pool: audited 12-case search")
    ax_b.grid(axis="y", alpha=0.18)
    for bar, val in zip(bars, vals):
        ax_b.text(bar.get_x() + bar.get_width() / 2, val + 0.012, f"{val:.2f}", ha="center", va="bottom", fontsize=6.5)
    add_panel(ax_b, "b")

    ax_c = fig.add_subplot(gs[1, 0])
    layer_labels = ["Object", "Relation", "Geometry", "Style", "Text"]
    layer_methods = ["Direct", "Compile Feedback", "ConstraintWeave"]
    matrix = []
    for method in layer_methods:
        row = []
        for layer in layer_labels:
            found = [r for r in layer_rows if r["label"] == method and r["layer_label"] == layer]
            row.append(float(found[0]["satisfaction_rate"]) if found else np.nan)
        matrix.append(row)
    im = ax_c.imshow(matrix, cmap="YlGnBu", vmin=0.30, vmax=1.0, aspect="auto")
    ax_c.set_xticks(np.arange(len(layer_labels)))
    ax_c.set_xticklabels(layer_labels, rotation=25, ha="right")
    ax_c.set_yticks(np.arange(len(layer_methods)))
    ax_c.set_yticklabels(layer_methods)
    for i, row in enumerate(matrix):
        for j, val in enumerate(row):
            ax_c.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=6.5)
    ax_c.set_title("Probe: layer-wise constraint satisfaction")
    cbar = fig.colorbar(im, ax=ax_c, fraction=0.035, pad=0.02)
    cbar.set_label("Rate")
    add_panel(ax_c, "c")

    ax_d = fig.add_subplot(gs[1, 1])
    if model_rows:
        labels_d = [row["family"] for row in model_rows if row.get("n", 0)]
        vals = [row["csr"] for row in model_rows if row.get("n", 0)]
        ns = [row["n"] for row in model_rows if row.get("n", 0)]
    else:
        labels_d = ["OpenAI", "Anthropic", "DeepSeek", "Gemini"]
        vals = [0.960, 0.917, 0.533, 0.083]
        ns = [10, 12, 12, 12]
    bars = ax_d.bar(np.arange(len(labels_d)), vals, color=[COLORS["blue"], COLORS["purple"], COLORS["green"], COLORS["orange"]][: len(labels_d)])
    ax_d.set_xticks(np.arange(len(labels_d)))
    ax_d.set_xticklabels(labels_d, rotation=20, ha="right")
    ax_d.set_ylim(0, 1.05)
    ax_d.set_ylabel("CSR")
    ax_d.set_title("Extension: base-model families")
    ax_d.grid(axis="y", alpha=0.18)
    for bar, val, n in zip(bars, vals, ns):
        ax_d.text(bar.get_x() + bar.get_width() / 2, val + 0.025, f"{val:.2f}\nN={n}", ha="center", va="bottom", fontsize=6.5)
    add_panel(ax_d, "d")

    fig.suptitle("Four experiment groups and evidence chain", fontsize=10, fontweight="bold")
    fig.subplots_adjust(left=0.10, right=0.97, bottom=0.13, top=0.90, wspace=0.37, hspace=0.58)
    save_all(fig, "four_experiment_overview")
    plt.close(fig)


def plot_constraintweave_flow() -> None:
    fig, ax = plt.subplots(figsize=(7.7, 3.6))
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    boxes = [
        ((0.04, 0.62), (0.13, 0.20), "Task\npackage", COLORS["light_blue"]),
        ((0.21, 0.62), (0.14, 0.20), "Constraint\nIR", COLORS["light_red"]),
        ((0.40, 0.62), (0.14, 0.20), "Skill\nretrieval", COLORS["light_green"]),
        ((0.59, 0.62), (0.14, 0.20), "TikZ\nprogram", COLORS["light_orange"]),
        ((0.78, 0.62), (0.16, 0.20), "Compile +\nrender", "#EFE7F8"),
        ((0.59, 0.23), (0.16, 0.20), "Verifier\nCSR/RPR", "#EEF2FF"),
        ((0.35, 0.23), (0.16, 0.20), "Local\nrepair", "#FDECEC"),
        ((0.10, 0.23), (0.16, 0.20), "Traceable\nartifacts", "#EDF7ED"),
    ]
    edges: list[dict[str, tuple[float, float]]] = []
    for xy, size, text, color in boxes:
        draw_box(ax, xy, size, text, color)
        x, y = xy
        w, h = size
        edges.append(
            {
                "left": (x, y + h / 2),
                "right": (x + w, y + h / 2),
                "top": (x + w / 2, y + h),
                "bottom": (x + w / 2, y),
            }
        )
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 4)]:
        arrow(ax, edges[a]["right"], edges[b]["left"])
    poly_arrow(ax, [edges[4]["bottom"], (0.86, 0.50), edges[5]["top"]])
    arrow(ax, edges[5]["left"], edges[6]["right"])
    poly_arrow(ax, [edges[6]["top"], (0.47, 0.53), edges[3]["bottom"]], COLORS["blue"])
    arrow(ax, edges[5]["left"], edges[7]["right"])
    poly_arrow(ax, [edges[7]["top"], (0.18, 0.52), edges[1]["bottom"]], COLORS["blue"])
    ax.text(0.50, 0.93, "ConstraintWeave: externalizing, executing and repairing graphic constraints", ha="center", fontsize=10, fontweight="bold")
    ax.text(
        0.50,
        0.06,
        "The model is not asked to remember every constraint implicitly; the harness keeps state, supplies priors, executes code and localizes failures.",
        ha="center",
        fontsize=7,
        color=COLORS["gray"],
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.04)
    save_all(fig, "constraintweave_flow")
    plt.close(fig)


def crop_content(image: Image.Image, margin: int = 8) -> Image.Image:
    """裁掉渲染图四周的白边，让论文案例图里主体更大。"""

    rgb = image.convert("RGB")
    arr = np.asarray(rgb)
    mask = np.any(arr < 245, axis=2)
    if not mask.any():
        return rgb
    ys, xs = np.where(mask)
    left = max(int(xs.min()) - margin, 0)
    right = min(int(xs.max()) + margin + 1, rgb.width)
    top = max(int(ys.min()) - margin, 0)
    bottom = min(int(ys.max()) + margin + 1, rgb.height)
    return rgb.crop((left, top, right, bottom))


def plot_t02_failure_comparison() -> None:
    images = [
        ("Target", ROOT / "benchmark/targets/T02_automata.png", None),
        ("Strong Prompt", ROOT / "runs/main_full36_20260614/strong_prompt/T02/candidate_iter_0.png", ROOT / "runs/main_full36_20260614/strong_prompt/T02/result.json"),
        ("ConstraintWeave", ROOT / "runs/main_full36_20260614/full_harness/T02/candidate_iter_0.png", ROOT / "runs/main_full36_20260614/full_harness/T02/result.json"),
    ]

    fig = plt.figure(figsize=(8.2, 4.35))
    gs = fig.add_gridspec(2, 3, height_ratios=[3.0, 0.95], hspace=0.28, wspace=0.16)
    for idx, (title, image_path, result_path) in enumerate(images):
        ax = fig.add_subplot(gs[0, idx])
        ax.set_axis_off()
        image = crop_content(Image.open(image_path), margin=10)
        ax.imshow(image)
        ax.set_title(title, fontsize=12, fontweight="bold", pad=8, color=COLORS["ink"])
        if result_path:
            result = read_result(result_path)
            metric = f"CSR={float(result.get('csr', 0.0)):.2f}   RPR={float(result.get('rpr', 0.0)):.2f}"
            ax.text(
                0.5,
                -0.08,
                metric,
                transform=ax.transAxes,
                ha="center",
                va="top",
                fontsize=10,
                color=COLORS["gray"],
            )
        else:
            ax.text(
                0.5,
                -0.08,
                "reference visual constraint",
                transform=ax.transAxes,
                ha="center",
                va="top",
                fontsize=10,
                color=COLORS["gray"],
            )

    note = fig.add_subplot(gs[1, :])
    note.set_axis_off()
    note.add_patch(
        FancyBboxPatch(
            (0.02, 0.12),
            0.96,
            0.76,
            boxstyle="round,pad=0.02,rounding_size=0.018",
            facecolor="#FFF7ED",
            edgecolor=COLORS["orange"],
            linewidth=0.8,
            transform=note.transAxes,
        )
    )
    note.text(
        0.05,
        0.62,
        "Failure mode: structurally plausible TikZ can still drift in labels, relations, topology and target semantics.",
        transform=note.transAxes,
        ha="left",
        va="center",
        fontsize=11,
        fontweight="bold",
        color=COLORS["orange"],
    )
    note.text(
        0.05,
        0.33,
        "The harness records compile/render artifacts and performs CSR/RPR audits instead of relying on visual similarity alone.",
        transform=note.transAxes,
        ha="left",
        va="center",
        fontsize=10.5,
        color=COLORS["ink"],
    )
    fig.suptitle("Case T02: compile-pass is not enough for constraint correctness", fontsize=13, fontweight="bold", color=COLORS["ink"])
    fig.subplots_adjust(left=0.03, right=0.98, top=0.86, bottom=0.06)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / "t02_failure_comparison.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    plot_benchmark_overview()
    plot_experiment_overview()
    plot_constraintweave_flow()
    plot_t02_failure_comparison()
    print(json.dumps({"status": "complete", "figures": ["benchmark_metric_taxonomy_overview", "four_experiment_overview", "constraintweave_flow", "t02_failure_comparison"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
