#!/usr/bin/env python3
"""Audit final project deliverables against the implementation-plan scope."""

from __future__ import annotations

import argparse
import csv
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{10,}"),
    re.compile(r'"key"\s*:\s*"[^"]{16,}"', re.IGNORECASE),
    re.compile(r"(pexels|pixabay|api[_-]?key|access[_-]?token)\s*[:=]\s*[A-Za-z0-9_-]{16,}", re.IGNORECASE),
]
TEXT_SKIP_SUFFIXES = {
    ".aux",
    ".fdb_latexmk",
    ".fls",
    ".gz",
    ".jpeg",
    ".jpg",
    ".log",
    ".pdf",
    ".png",
    ".pptx",
    ".pyc",
    ".xdv",
    ".zip",
}


@dataclass
class Check:
    name: str
    status: str
    evidence: str
    required: bool = True

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "required": self.required,
            "evidence": self.evidence,
        }


def ok(name: str, evidence: str, required: bool = True) -> Check:
    return Check(name=name, status="pass", evidence=evidence, required=required)


def fail(name: str, evidence: str, required: bool = True) -> Check:
    return Check(name=name, status="fail", evidence=evidence, required=required)


def warn(name: str, evidence: str, required: bool = False) -> Check:
    return Check(name=name, status="warn", evidence=evidence, required=required)


def count_json_array(path: Path) -> int | None:
    if not path.is_file():
        return None
    return len(json.loads(path.read_text(encoding="utf-8")))


def count_jsonl(path: Path) -> int | None:
    if not path.is_file():
        return None
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def count_csv_rows(path: Path) -> int | None:
    if not path.is_file():
        return None
    with path.open(newline="", encoding="utf-8") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def latest_pptx(export_dir: Path) -> Path | None:
    files = sorted(export_dir.glob("*.pptx"), key=lambda item: item.stat().st_mtime)
    return files[-1] if files else None


def pptx_counts(path: Path) -> dict[str, int]:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
    return {
        "slides": sum(1 for name in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
        "notes": sum(1 for name in names if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name)),
        "media": sum(1 for name in names if name.startswith("ppt/media/") and not name.endswith("/")),
    }


def human_label_counts(path: Path) -> tuple[int, int, int]:
    if not path.is_file():
        return 0, 0, 0
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    labeled = sum(1 for row in rows if row.get("human_satisfied", "").strip().lower() in {"true", "false"})
    invalid = sum(
        1
        for row in rows
        if row.get("human_satisfied", "").strip()
        and row.get("human_satisfied", "").strip().lower() not in {"true", "false"}
    )
    return len(rows), labeled, invalid


def secret_hits(root: Path) -> list[str]:
    hits: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() in TEXT_SKIP_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            hits.append(path.relative_to(root).as_posix())
    return hits


def file_exists(path: Path, min_bytes: int = 1) -> bool:
    return path.is_file() and path.stat().st_size >= min_bytes


def audit(root: Path) -> dict[str, Any]:
    checks: list[Check] = []

    cases = count_json_array(root / "data/metadata/benchmark_cases.json")
    tasks = count_jsonl(root / "data/metadata/benchmark_tasks.jsonl")
    subset = count_jsonl(root / "data/metadata/benchmark_subset_12.jsonl")
    targets = len(list((root / "benchmark/targets").glob("*.png")))
    redraw_tex = len(list((root / "benchmark/redraws").glob("*.tex")))
    checks.append(ok("dataset.base_cases", f"{cases} cases") if cases == 36 else fail("dataset.base_cases", f"expected 36, got {cases}"))
    checks.append(ok("dataset.tasks", f"{tasks} tasks") if tasks == 90 else fail("dataset.tasks", f"expected 90, got {tasks}"))
    checks.append(ok("dataset.subset12", f"{subset} representative cases") if subset == 12 else fail("dataset.subset12", f"expected 12, got {subset}"))
    checks.append(ok("dataset.targets", f"{targets} target PNG files") if targets == 36 else fail("dataset.targets", f"expected 36, got {targets}"))
    checks.append(ok("dataset.midterm_redraws", f"{redraw_tex} inherited redraw TeX files") if redraw_tex >= 20 else fail("dataset.midterm_redraws", f"expected >=20, got {redraw_tex}"))

    run_expectations = {
        "main_full36_20260614": 216,
        "main_subset12_20260614": 60,
        "main_subset12_plan_20260614": 12,
        "ablation_subset12_20260614": 60,
        "model_compare_deepseek_subset12_20260614": 12,
        "model_compare_claude_subset12_20260614": 5,
        "smoke_full90_tasks_20260614": 90,
    }
    for run_id, expected in run_expectations.items():
        count = count_csv_rows(root / "runs" / run_id / "aggregate.csv")
        status = ok if count == expected else fail
        checks.append(status(f"experiment.run.{run_id}", f"expected {expected} aggregate rows, got {count}"))

    table_files = [
        "main_full36_results.tex",
        "main_subset12_results.tex",
        "ablation_subset12_results.tex",
        "model_compare_subset12_common.tex",
        "model_compare_subset12_full.tex",
        "strongest_model_compare.tex",
        "strongest_model_real.tex",
        "strongest_model_smoke.tex",
        "selector_oracle.tex",
        "probe_summary.tex",
    ]
    for table in table_files:
        path = root / "report/tables" / table
        checks.append(ok(f"report.table.{table}", path.as_posix()) if file_exists(path) else fail(f"report.table.{table}", "missing"))

    required_scripts = [
        "run_benchmark.py",
        "aggregate_runs.py",
        "audit_constraints.py",
        "build_result_tables.py",
        "build_submission_manifest.py",
        "build_model_compare_table.py",
        "build_strongest_model_compare_table.py",
        "build_strongest_real_table.py",
        "build_strongest_smoke_table.py",
        "build_method_leaderboard.py",
        "build_selector_oracle.py",
        "build_human_audit_sample.py",
        "prepare_human_blind_audit.py",
        "merge_human_blind_audit.py",
        "analyze_human_audit.py",
        "llm_judge_audit.py",
        "check_human_audit_progress.py",
        "serve_human_audit.py",
        "start_human_audit.py",
        "finalize_human_audit.py",
        "run_final_gate.py",
        "run_candidate_pool.py",
        "run_strongest_model_compare.py",
        "generate_ppt_images_polo.py",
        "build_probe_analysis.py",
        "plot_probe_figures.py",
    ]
    for script in required_scripts:
        path = root / "scripts" / script
        checks.append(ok(f"harness.script.{script}", path.as_posix()) if file_exists(path) else fail(f"harness.script.{script}", "missing"))

    skill_root = root / "skills/tikz-constraint-harness"
    pattern_count = count_jsonl(skill_root / "references/texample_pattern_index.jsonl")
    full_count = count_jsonl(skill_root / "references/texample_full_index.jsonl")
    template_count = len(list((skill_root / "templates").glob("*.tex")))
    checks.append(ok("skill.pattern_index", f"{pattern_count} patterns") if pattern_count == 36 else fail("skill.pattern_index", f"expected 36, got {pattern_count}"))
    checks.append(ok("skill.full_catalog", f"{full_count} TeXample catalog rows") if full_count and full_count >= 400 else fail("skill.full_catalog", f"expected >=400, got {full_count}"))
    checks.append(ok("skill.templates", f"{template_count} templates") if template_count >= 12 else fail("skill.templates", f"expected >=12, got {template_count}"))
    for rel in ["SKILL.md", "references/workflows.md", "references/agent_roles.md", "references/error_taxonomy_repair.md"]:
        path = skill_root / rel
        checks.append(ok(f"skill.file.{rel}", path.as_posix()) if file_exists(path) else fail(f"skill.file.{rel}", "missing"))

    report_pdf = root / "report/main.pdf"
    report_tex = root / "report/main.tex"
    checks.append(ok("report.tex", report_tex.as_posix()) if file_exists(report_tex) else fail("report.tex", "missing"))
    checks.append(ok("report.pdf", f"{report_pdf.as_posix()} ({report_pdf.stat().st_size} bytes)") if file_exists(report_pdf, 1000) else fail("report.pdf", "missing or too small"))
    for figure in [
        "dataset_examples.png",
        "target_redraw_grid.png",
        "t02_failure_comparison.png",
        "probe_study_composite.png",
        "probe_study_composite.svg",
        "probe_study_composite.pdf",
        "probe_study_composite.tiff",
        "projection_gap_mechanism.png",
        "projection_gap_mechanism.svg",
        "projection_gap_mechanism.pdf",
        "projection_gap_mechanism.tiff",
    ]:
        path = root / "report/figures" / figure
        checks.append(ok(f"report.figure.{figure}", path.as_posix()) if file_exists(path, 1000) else fail(f"report.figure.{figure}", "missing or too small"))

    slides_root = root / "slides/big_end_final_ppt_ppt169_20260614"
    final_pptx = root / "slides/BIG_END_final_presentation.pptx"
    if final_pptx.is_file():
        counts = pptx_counts(final_pptx)
        if counts["slides"] == 19 and counts["notes"] == 19 and counts["media"] >= 6:
            checks.append(ok("ppt.final_pptx", f"{final_pptx.as_posix()} with {counts}"))
        else:
            checks.append(fail("ppt.final_pptx", f"{final_pptx.as_posix()} has {counts}"))
    else:
        checks.append(fail("ppt.final_pptx", "missing slides/BIG_END_final_presentation.pptx"))
    pptx = latest_pptx(slides_root / "exports")
    if pptx:
        counts = pptx_counts(pptx)
        if counts["slides"] == 19 and counts["notes"] == 19 and counts["media"] >= 6:
            checks.append(ok("ppt.export", f"{pptx.as_posix()} with {counts}"))
        else:
            checks.append(fail("ppt.export", f"{pptx.as_posix()} has {counts}"))
    else:
        checks.append(fail("ppt.export", "no exported pptx found"))
    svg_count = len(list((slides_root / "svg_output").glob("*.svg")))
    notes_count = len(list((slides_root / "notes").glob("*.md")))
    checks.append(ok("ppt.svg_pages", f"{svg_count} SVG pages") if svg_count == 19 else fail("ppt.svg_pages", f"expected 19, got {svg_count}"))
    checks.append(ok("ppt.notes", f"{notes_count} note files") if notes_count >= 19 else fail("ppt.notes", f"expected >=19, got {notes_count}"))

    blind_csv = root / "docs/human_audit/subset12_20260614/human_audit_blind.csv"
    total, labeled, invalid = human_label_counts(blind_csv)
    if total == 80 and labeled == 80 and invalid == 0:
        checks.append(ok("human_audit.labels", "80/80 labels complete"))
    else:
        checks.append(fail("human_audit.labels", f"{labeled}/{total} labels complete, invalid={invalid}"))
    for rel in [
        "docs/human_audit/subset12_20260614/human_audit_sample.csv",
        "docs/human_audit/subset12_20260614/human_audit_blind.csv",
        "docs/human_audit/subset12_20260614/human_audit_answer_key.csv",
        "docs/human_audit/subset12_20260614/human_audit_progress.json",
        "docs/human_audit/subset12_20260614/human_audit_progress.md",
        "docs/human_audit/subset12_20260614/human_audit_agreement.json",
        "docs/human_audit/subset12_20260614/human_audit_agreement.md",
        "docs/human_audit/rubric.md",
        "docs/human_audit/QUICKSTART.md",
        "docs/final_gate_report.json",
        "docs/final_gate_report.md",
        "docs/submission_manifest.json",
        "docs/submission_manifest.md",
    ]:
        path = root / rel
        checks.append(ok(f"human_audit.file.{Path(rel).name}", path.as_posix()) if file_exists(path) else fail(f"human_audit.file.{Path(rel).name}", "missing"))

    for rel in [
        "docs/benchmark_schema.md",
        "docs/experiment_protocol.md",
        "docs/api_experiment_runbook.md",
        "docs/api_runtime.md",
        "docs/llm_judge_protocol.md",
        "docs/method_leaderboard.md",
        "docs/selector_oracle.md",
        "docs/selector_oracle.json",
        "docs/candidate_pool_plan.json",
        "docs/strongest_model_compare_plan.json",
        "docs/strongest_model_real.md",
        "docs/strongest_model_smoke.md",
        "docs/requirements_traceability_audit.md",
        "docs/probe_analysis/probe_analysis.md",
        "docs/probe_analysis/probe_analysis.json",
        "docs/literature_review.md",
        "docs/project_handoff.md",
        "docs/completion_audit.md",
        "data/metadata/strongest_model_matrix.json",
    ]:
        path = root / rel
        checks.append(ok(f"docs.{Path(rel).name}", path.as_posix()) if file_exists(path) else fail(f"docs.{Path(rel).name}", "missing"))

    hits = secret_hits(root)
    checks.append(ok("security.secret_scan", "0 secret pattern hits") if not hits else fail("security.secret_scan", f"{len(hits)} files: {hits[:10]}"))

    required_failures = [check for check in checks if check.required and check.status == "fail"]
    warnings = [check for check in checks if check.status == "warn"]
    return {
        "status": "complete" if not required_failures else "incomplete",
        "summary": {
            "checks": len(checks),
            "passed": sum(1 for check in checks if check.status == "pass"),
            "failed": len(required_failures),
            "warnings": len(warnings),
        },
        "checks": [check.as_dict() for check in checks],
    }


def markdown_report(result: dict[str, Any]) -> str:
    lines = [
        "# Final Deliverable Audit",
        "",
        f"Overall status: **{result['status']}**",
        "",
        "| Check | Status | Required | Evidence |",
        "|---|---|---:|---|",
    ]
    for item in result["checks"]:
        lines.append(
            f"| `{item['name']}` | {item['status']} | {str(item['required']).lower()} | {item['evidence']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit BIG_END final deliverables.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-json", type=Path, default=Path("docs/final_deliverable_audit.json"))
    parser.add_argument("--output-md", type=Path, default=Path("docs/final_deliverable_audit.md"))
    parser.add_argument("--require-complete", action="store_true", help="Exit non-zero unless all required checks pass.")
    args = parser.parse_args()

    root = args.root.resolve()
    result = audit(root)
    output_json = args.output_json if args.output_json.is_absolute() else root / args.output_json
    output_md = args.output_md if args.output_md.is_absolute() else root / args.output_md
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_md.write_text(markdown_report(result), encoding="utf-8")
    print(json.dumps(result["summary"] | {"status": result["status"]}, ensure_ascii=False, indent=2))
    if args.require_complete and result["status"] != "complete":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
