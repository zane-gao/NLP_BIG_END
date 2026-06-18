#!/usr/bin/env python3
"""Build a checksum manifest for final submission artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_JSON = Path("docs/submission_manifest.json")
DEFAULT_MD = Path("docs/submission_manifest.md")


@dataclass
class Artifact:
    category: str
    path: str
    required: bool = True
    note: str = ""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def latest_file(pattern: str, root: Path) -> str | None:
    files = sorted(root.glob(pattern), key=lambda item: item.stat().st_mtime)
    return files[-1].relative_to(root).as_posix() if files else None


def add_existing_glob(items: list[Artifact], root: Path, category: str, pattern: str, required: bool = True, note: str = "") -> None:
    matches = sorted(root.glob(pattern))
    for path in matches:
        if path.is_file():
            items.append(Artifact(category, path.relative_to(root).as_posix(), required, note))


def default_artifacts(root: Path) -> list[Artifact]:
    latest_pptx = latest_file("slides/big_end_final_ppt_ppt169_20260614/exports/*.pptx", root)
    artifacts = [
        Artifact("overview", "README.md", note="Top-level project entry."),
        Artifact("report", "report/main.tex", note="LaTeX source."),
        Artifact("report", "report/main.pdf", note="Compiled final report."),
        Artifact("report", "report/figures/dataset_examples.png", note="Benchmark example figure."),
        Artifact("report", "report/figures/target_redraw_grid.png", note="Inherited midterm target/redraw comparison figure."),
        Artifact("report", "report/figures/t02_failure_comparison.png", note="Failure comparison figure."),
        Artifact("report", "report/figures/benchmark_metric_taxonomy_overview.png", note="Benchmark, taxonomy and metric overview figure."),
        Artifact("report", "report/figures/benchmark_metric_taxonomy_overview.svg", note="Editable benchmark, taxonomy and metric overview figure."),
        Artifact("report", "report/figures/benchmark_metric_taxonomy_overview.pdf", note="Vector benchmark, taxonomy and metric overview figure."),
        Artifact("report", "report/figures/four_experiment_overview.png", note="Four experiment groups overview figure."),
        Artifact("report", "report/figures/four_experiment_overview.svg", note="Editable four experiment groups overview figure."),
        Artifact("report", "report/figures/four_experiment_overview.pdf", note="Vector four experiment groups overview figure."),
        Artifact("report", "report/figures/constraintweave_flow.png", note="ConstraintWeave method flow figure."),
        Artifact("report", "report/figures/constraintweave_flow.svg", note="Editable ConstraintWeave method flow figure."),
        Artifact("report", "report/figures/constraintweave_flow.pdf", note="Vector ConstraintWeave method flow figure."),
        Artifact("report", "report/figures/paper_main_concept.png", note="AI-generated main concept figure."),
        Artifact("report", "report/figures/report_concept_image_manifest.json", note="Concept-image generation manifest without secrets."),
        Artifact("documentation", "docs/report_concept_image_prompts.md", note="Prompt descriptions for externally regenerating report concept figures."),
        Artifact("report", "report/figures/probe_study_composite.png", note="Probe-study composite figure."),
        Artifact("report", "report/figures/probe_study_composite.svg", note="Editable probe-study composite figure."),
        Artifact("report", "report/figures/probe_study_composite.pdf", note="Vector probe-study composite figure."),
        Artifact("report", "report/figures/probe_study_composite.tiff", note="High-resolution probe-study composite figure."),
        Artifact("report", "report/figures/projection_gap_mechanism.png", note="Root-cause mechanism schematic."),
        Artifact("report", "report/figures/projection_gap_mechanism.svg", note="Editable root-cause mechanism schematic."),
        Artifact("report", "report/figures/projection_gap_mechanism.pdf", note="Vector root-cause mechanism schematic."),
        Artifact("report", "report/figures/projection_gap_mechanism.tiff", note="High-resolution root-cause mechanism schematic."),
        Artifact("report", "docs/report_outline.md"),
        Artifact("slides", "slides/ppt_master_source.md"),
        Artifact("slides", "slides/final_ppt_outline.md"),
        Artifact("slides", "slides/BIG_END_final_presentation.pptx", note="Stable final editable PowerPoint delivery."),
        Artifact("slides", "slides/big_end_final_ppt_ppt169_20260614/design_spec.md"),
        Artifact("slides", "slides/big_end_final_ppt_ppt169_20260614/spec_lock.md"),
        Artifact("dataset", "data/metadata/benchmark_cases.json"),
        Artifact("dataset", "data/metadata/benchmark_tasks.jsonl"),
        Artifact("dataset", "data/metadata/benchmark_subset_12.jsonl"),
        Artifact("dataset", "data/metadata/dataset_stats.json"),
        Artifact("dataset", "data/metadata/strongest_model_matrix.json"),
        Artifact("documentation", "docs/benchmark_schema.md"),
        Artifact("documentation", "docs/experiment_protocol.md"),
        Artifact("documentation", "docs/api_experiment_runbook.md"),
        Artifact("documentation", "docs/api_runtime.md"),
        Artifact("documentation", "docs/llm_judge_protocol.md"),
        Artifact("documentation", "docs/method_leaderboard.md"),
        Artifact("documentation", "docs/selector_oracle.md"),
        Artifact("documentation", "docs/selector_oracle.json"),
        Artifact("documentation", "docs/probe_analysis/probe_analysis.md", note="Mechanism probe analysis summary."),
        Artifact("documentation", "docs/probe_analysis/probe_analysis.json", note="Mechanism probe analysis source data."),
        Artifact("documentation", "docs/candidate_pool_plan.json"),
        Artifact("documentation", "docs/strongest_model_compare_plan.json"),
        Artifact("documentation", "docs/strongest_model_real.md", note="Completed strongest-model/fallback real-run comparison."),
        Artifact("documentation", "docs/strongest_model_smoke.md", note="One-case runtime smoke for strongest-model matrix and fallback status."),
        Artifact("documentation", "docs/requirements_traceability_audit.md", note="Original requirement to evidence audit."),
        Artifact("documentation", "report/tables/strongest_model_compare.md", note="Strongest-model family comparison plan/result table."),
        Artifact("documentation", "report/tables/strongest_model_real.md", note="Strongest-model/fallback real-run table."),
        Artifact("documentation", "report/tables/strongest_model_smoke.md", note="Strongest-model runtime smoke table."),
        Artifact("documentation", "docs/literature_review.md"),
        Artifact("documentation", "docs/project_handoff.md"),
        Artifact("documentation", "docs/completion_audit.md"),
        Artifact("documentation", "docs/final_paper_review_audit.md", note="Final simulated peer-review and report audit."),
        Artifact("documentation", "docs/final_deliverable_audit.md"),
        Artifact("documentation", "docs/final_gate_report.md"),
        Artifact("human_audit", "docs/human_audit/README.md"),
        Artifact("human_audit", "docs/human_audit/QUICKSTART.md"),
        Artifact("human_audit", "docs/human_audit/rubric.md"),
        Artifact("human_audit", "docs/human_audit/subset12_20260614/human_audit_sample.csv"),
        Artifact("human_audit", "docs/human_audit/subset12_20260614/human_audit_blind.csv"),
        Artifact("human_audit", "docs/human_audit/subset12_20260614/human_audit_answer_key.csv"),
        Artifact("human_audit", "docs/human_audit/subset12_20260614/human_audit_progress.md"),
        Artifact("human_audit", "docs/human_audit/subset12_20260614/human_audit_agreement.md", note="80 labels completed; agreement report generated."),
        Artifact("skill", "skills/tikz-constraint-harness/SKILL.md"),
        Artifact("skill", "skills/tikz-constraint-harness/references/texample_pattern_index.jsonl"),
        Artifact("skill", "skills/tikz-constraint-harness/references/texample_full_index.jsonl"),
        Artifact("skill", "skills/tikz-constraint-harness/references/workflows.md"),
        Artifact("skill", "skills/tikz-constraint-harness/references/agent_roles.md"),
        Artifact("skill", "skills/tikz-constraint-harness/references/error_taxonomy_repair.md"),
        Artifact("gate", "docs/final_deliverable_audit.json"),
        Artifact("gate", "docs/final_gate_report.json"),
    ]
    if latest_pptx:
        artifacts.append(Artifact("slides", latest_pptx, note="Latest timestamped editable PPTX export."))
    add_existing_glob(artifacts, root, "report_table", "report/tables/*")
    for run_id in [
        "main_full36_20260614",
        "main_subset12_20260614",
        "main_subset12_plan_20260614",
        "ablation_subset12_20260614",
        "model_compare_deepseek_subset12_20260614",
        "model_compare_claude_subset12_20260614",
        "yunwu_smoke_20260617",
        "candidate_pool_yunwu_20260617",
        "model_compare_qwen_yunwu_subset12_20260617",
        "smoke_full90_tasks_20260614",
    ]:
        artifacts.append(Artifact("run", f"runs/{run_id}/aggregate.csv"))
        artifacts.append(Artifact("run", f"runs/{run_id}/aggregate.json"))
        summary = root / "runs" / run_id / "summary.json"
        if summary.exists():
            artifacts.append(Artifact("run", f"runs/{run_id}/summary.json"))
    add_existing_glob(artifacts, root, "harness", "harness/*.py")
    add_existing_glob(artifacts, root, "script", "scripts/*.py")
    add_existing_glob(artifacts, root, "skill_template", "skills/tikz-constraint-harness/templates/*.tex")
    return artifacts


def build_manifest(root: Path) -> dict[str, Any]:
    entries = []
    missing = []
    seen = set()
    for artifact in default_artifacts(root):
        if artifact.path in seen:
            continue
        seen.add(artifact.path)
        path = root / artifact.path
        if not path.is_file():
            missing.append(artifact.path)
            entries.append(
                {
                    "category": artifact.category,
                    "path": artifact.path,
                    "required": artifact.required,
                    "exists": False,
                    "note": artifact.note,
                }
            )
            continue
        entries.append(
            {
                "category": artifact.category,
                "path": artifact.path,
                "required": artifact.required,
                "exists": True,
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
                "note": artifact.note,
            }
        )
    return {
        "status": "complete" if not missing else "incomplete",
        "summary": {
            "artifacts": len(entries),
            "existing": sum(1 for item in entries if item.get("exists")),
            "missing": len(missing),
        },
        "missing": missing,
        "artifacts": entries,
    }


def markdown_report(manifest: dict[str, Any]) -> str:
    lines = [
        "# Submission Manifest",
        "",
        f"Overall status: **{manifest['status']}**",
        "",
        "| Category | Path | Bytes | SHA256 | Note |",
        "|---|---|---:|---|---|",
    ]
    for item in manifest["artifacts"]:
        sha = item.get("sha256", "")
        lines.append(
            f"| {item['category']} | `{item['path']}` | {item.get('bytes', '')} | "
            f"`{sha[:16]}` | {item.get('note', '')} |"
        )
    if manifest["missing"]:
        lines.extend(["", "## Missing", ""])
        lines.extend(f"- `{path}`" for path in manifest["missing"])
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build final submission manifest.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--output-md", type=Path, default=DEFAULT_MD)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    manifest = build_manifest(root)
    output_json = args.output_json if args.output_json.is_absolute() else root / args.output_json
    output_md = args.output_md if args.output_md.is_absolute() else root / args.output_md
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_md.write_text(markdown_report(manifest), encoding="utf-8")
    print(json.dumps(manifest["summary"] | {"status": manifest["status"]}, ensure_ascii=False, indent=2))
    if args.require_complete and manifest["status"] != "complete":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
