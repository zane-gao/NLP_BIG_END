#!/usr/bin/env python3
"""Create publication-style probe figures with matplotlib."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "probe_analysis" / "probe_analysis.json"
FIG_DIR = ROOT / "report" / "figures"


mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "font.size": 7,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "legend.frameon": False,
})

COLORS = {
    "direct": "#B4C0E4",
    "strong_prompt": "#7884B4",
    "plan_then_code": "#5B6FA6",
    "compile_feedback": "#0F4D92",
    "ir_skill": "#AADCA9",
    "full_harness": "#B64342",
    "ablate": "#D8D8D8",
    "accent": "#E8590C",
    "neutral": "#606060",
    "light": "#F6F8FA",
}


def save_all(fig: plt.Figure, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for suffix in ["svg", "pdf"]:
        fig.savefig(FIG_DIR / f"{name}.{suffix}", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(FIG_DIR / f"{name}.tiff", dpi=600, bbox_inches="tight", facecolor="white")


def add_panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(-0.08, 1.05, label, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")


def read_payload() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def bar_label(ax: plt.Axes, bars, fmt="{:.2f}", dy=0.015, fontsize=6) -> None:
    for bar in bars:
        val = bar.get_height()
        if np.isnan(val):
            continue
        ax.text(bar.get_x() + bar.get_width() / 2, val + dy, fmt.format(val), ha="center", va="bottom", fontsize=fontsize)


def plot_probe_composite(payload: dict) -> None:
    method_order = ["Direct", "Strong Prompt", "Plan-then-Code", "Compile Feedback", "IR + Skill", "ConstraintWeave"]
    main = {item["label"]: item for item in payload["main36_summary"]}
    gap = {item["label"]: item for item in payload["compile_pass_gap"]}
    layer_rows = payload["layer_matrix"]
    ablations = payload["ablation_probe"]

    fig = plt.figure(figsize=(7.9, 6.15))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], width_ratios=[1.15, 1.0])

    ax_a = fig.add_subplot(gs[0, 0])
    labels = ["Direct", "Strong Prompt", "Compile Feedback", "ConstraintWeave"]
    x = np.arange(len(labels))
    compile_vals = [main[l]["compile_rate"] for l in labels]
    csr_vals = [main[l]["csr"] for l in labels]
    w = 0.36
    b1 = ax_a.bar(x - w / 2, compile_vals, width=w, color="#B4C0E4", edgecolor="black", linewidth=0.5, label="Compile")
    b2 = ax_a.bar(x + w / 2, csr_vals, width=w, color=[COLORS["direct"], COLORS["strong_prompt"], COLORS["compile_feedback"], COLORS["full_harness"]], edgecolor="black", linewidth=0.5, label="CSR")
    ax_a.set_ylim(0, 1.05)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(labels, rotation=25, ha="right")
    ax_a.set_ylabel("Rate")
    ax_a.set_title("Compilation does not imply constraint satisfaction", fontsize=8)
    ax_a.legend(loc="upper left", ncols=2)
    ax_a.grid(axis="y", alpha=0.18)
    add_panel_label(ax_a, "a")

    ax_b = fig.add_subplot(gs[0, 1])
    labels_b = ["Direct", "Strong Prompt", "Plan-then-Code", "ConstraintWeave"]
    vals_b = [main[l]["csr"] for l in labels_b]
    colors_b = [COLORS["direct"], COLORS["strong_prompt"], COLORS["plan_then_code"], COLORS["full_harness"]]
    bars = ax_b.bar(np.arange(len(labels_b)), vals_b, color=colors_b, edgecolor="black", linewidth=0.5)
    ax_b.axhline(main["ConstraintWeave"]["csr"], color=COLORS["full_harness"], lw=1, ls="--", alpha=0.8)
    ax_b.set_ylim(0.45, 0.9)
    ax_b.set_xticks(np.arange(len(labels_b)))
    ax_b.set_xticklabels(labels_b, rotation=25, ha="right")
    ax_b.set_ylabel("CSR")
    ax_b.set_title("Prompt-only variants have a ceiling", fontsize=8)
    ax_b.grid(axis="y", alpha=0.18)
    bar_label(ax_b, bars, dy=0.01)
    add_panel_label(ax_b, "b")

    ax_c = fig.add_subplot(gs[1, 0])
    layer_labels = ["Object", "Relation", "Geometry", "Style", "Text"]
    layer_methods = ["Direct", "Compile Feedback", "ConstraintWeave"]
    mat = []
    for method in layer_methods:
        row = []
        for layer in layer_labels:
            found = [x for x in layer_rows if x["label"] == method and x["layer_label"] == layer]
            row.append(found[0]["satisfaction_rate"] if found else np.nan)
        mat.append(row)
    im = ax_c.imshow(mat, cmap="YlGnBu", vmin=0.45, vmax=1.0, aspect="auto")
    ax_c.set_xticks(np.arange(len(layer_labels)))
    ax_c.set_xticklabels(layer_labels, rotation=25, ha="right")
    ax_c.set_yticks(np.arange(len(layer_methods)))
    ax_c.set_yticklabels(layer_methods)
    for i in range(len(layer_methods)):
        for j in range(len(layer_labels)):
            val = mat[i][j]
            ax_c.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=6, color="black" if val > 0.72 else "white")
    ax_c.set_title("Layer-wise constraint failures remain after compilation", fontsize=8)
    cbar = fig.colorbar(im, ax=ax_c, fraction=0.035, pad=0.02)
    cbar.set_label("Satisfaction")
    add_panel_label(ax_c, "c")

    ax_d = fig.add_subplot(gs[1, 1])
    ab_labels = ["Full", "w/o Skill", "w/o Compile", "w/o Repair"]
    ab_map = {
        "Full": "ConstraintWeave",
        "w/o Skill": "w/o Skill Retrieval",
        "w/o Compile": "w/o Compile Feedback",
        "w/o Repair": "w/o Local Repair",
    }
    ab_data = {item["label"]: item for item in ablations}
    vals_d = [ab_data[ab_map[l]]["csr"] for l in ab_labels]
    bars = ax_d.bar(np.arange(len(ab_labels)), vals_d, color=[COLORS["full_harness"], "#CFCFCF", "#B8B8B8", "#A0A0A0"], edgecolor="black", linewidth=0.5)
    ax_d.set_ylim(0.35, 0.85)
    ax_d.set_xticks(np.arange(len(ab_labels)))
    ax_d.set_xticklabels(ab_labels, rotation=25, ha="right")
    ax_d.set_ylabel("CSR")
    ax_d.set_title("External state and feedback drive the gain", fontsize=8)
    ax_d.grid(axis="y", alpha=0.18)
    bar_label(ax_d, bars, dy=0.01)
    add_panel_label(ax_d, "d")

    fig.suptitle("Diagnostic probes: failures concentrate in constraint-to-program projection", fontsize=9, fontweight="bold")
    fig.subplots_adjust(left=0.10, right=0.96, bottom=0.13, top=0.90, wspace=0.38, hspace=0.55)
    save_all(fig, "probe_study_composite")
    plt.close(fig)


def plot_projection_gap_schematic() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    boxes = [
        (0.05, 0.62, 0.18, 0.20, "Task intent\\nvisual goal", "#E0F0F0"),
        (0.30, 0.62, 0.18, 0.20, "Implicit\\nconstraints", "#E0E0F0"),
        (0.55, 0.62, 0.18, 0.20, "TikZ token\\nprogram", "#F0E0D0"),
        (0.80, 0.62, 0.15, 0.20, "Rendered\\nfigure", "#E4CCD8"),
    ]
    for x, y, w, h, text, color in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, edgecolor="#272727", lw=0.8))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8, fontweight="bold")
    for x0, x1 in [(0.23, 0.30), (0.48, 0.55), (0.73, 0.80)]:
        ax.annotate("", xy=(x1, 0.72), xytext=(x0, 0.72), arrowprops=dict(arrowstyle="->", lw=1.2, color="#606060"))

    ax.text(0.515, 0.90, "Constraint-to-Program Projection Gap", ha="center", va="center", fontsize=10, fontweight="bold", color="#B64342")
    ax.annotate("", xy=(0.64, 0.60), xytext=(0.39, 0.60), arrowprops=dict(arrowstyle="<->", lw=1.4, color="#B64342", linestyle="--"))

    interventions = [
        (0.18, 0.27, "Constraint IR\\nexternal state"),
        (0.40, 0.22, "Skill retrieval\\nstructural prior"),
        (0.63, 0.27, "Compile/render\\nexecution feedback"),
        (0.80, 0.22, "Verifier + local repair\\nconstraint audit"),
    ]
    for x, y, text in interventions:
        ax.add_patch(plt.Circle((x, y), 0.055, facecolor="#FFFFFF", edgecolor="#0F4D92", lw=1.0))
        ax.text(x, y, text, ha="center", va="center", fontsize=6.2, color="#0F4D92")
        ax.annotate("", xy=(x, 0.60), xytext=(x, y + 0.06), arrowprops=dict(arrowstyle="->", lw=0.9, color="#0F4D92"))

    ax.text(
        0.5,
        0.06,
        "Mechanistic view: local token likelihood must be coupled with explicit state, binding checks and execution-grounded feedback.",
        ha="center",
        va="center",
        fontsize=7,
        color="#4D4D4D",
    )
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.04, top=0.96)
    save_all(fig, "projection_gap_mechanism_sketch")
    plt.close(fig)


def main() -> int:
    payload = read_payload()
    plot_probe_composite(payload)
    plot_projection_gap_schematic()
    print(json.dumps({"status": "complete", "figures": ["probe_study_composite", "projection_gap_mechanism_sketch"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
