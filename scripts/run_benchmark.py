#!/usr/bin/env python3
"""Run BIG_END TikZ benchmark methods.

The default dry-run mode writes artifacts without calling model APIs, so the
project can verify schema and run bookkeeping before spending tokens.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.case_loader import dump_json, load_cases
from harness.image_metrics import compute_image_metrics
from harness.model_client import ModelConfig, chat_completion
from harness.prompting import build_messages, extract_text, extract_tikz_document
from harness.render import compile_latex, render_pdf_to_png
from harness.skill_retriever import retrieve_patterns
from harness.verifier import verify_from_violation_ids


DEFAULT_CASES = ROOT / "data" / "metadata" / "benchmark_tasks.jsonl"
PATTERN_INDEXES = [
    ROOT / "skills" / "tikz-constraint-harness" / "references" / "texample_pattern_index.jsonl",
    ROOT / "skills" / "tikz-constraint-harness" / "references" / "texample_full_index.jsonl",
]
TEMPLATE_DIR = ROOT / "skills" / "tikz-constraint-harness" / "templates"
REPAIR_METHODS = {"compile_feedback", "full_harness", "ablate_no_render_verification"}
SKILL_METHODS = {
    "ir_skill",
    "full_harness",
    "visual_first_harness",
    "schema_first_harness",
    "template_first_harness",
    "two_pass_review_harness",
    "strict_compile_harness",
    "repair_heavy_harness",
    "ablate_no_ir",
    "ablate_no_compile_feedback",
    "ablate_no_render_verification",
    "ablate_no_local_repair",
}
REPAIR_METHODS.update(
    {
        "visual_first_harness",
        "schema_first_harness",
        "template_first_harness",
        "two_pass_review_harness",
        "strict_compile_harness",
        "repair_heavy_harness",
    }
)


def write_dry_run_artifacts(case, method: str, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    patterns = retrieve_patterns(case, PATTERN_INDEXES, template_dir=TEMPLATE_DIR) if method in SKILL_METHODS else []
    messages = build_messages(case, method=method, patterns=patterns)
    dump_json(output_dir / "prompt.json", {"messages": messages, "patterns": [item.__dict__ for item in patterns]})
    baseline = ROOT / "benchmark" / "redraws" / f"{case.case_id}_{case.slug}.tex"
    target_tex = output_dir / "candidate.tex"
    if baseline.exists():
        shutil.copyfile(baseline, target_tex)
        source = str(baseline.relative_to(ROOT))
    else:
        target_tex.write_text(
            "\\documentclass[tikz,border=4pt]{standalone}\n"
            "\\begin{document}\n"
            "\\begin{tikzpicture}\n"
            "\\node[draw, rounded corners] {Dry-run placeholder};\n"
            "\\end{tikzpicture}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
        source = "generated_placeholder"

    verification = verify_from_violation_ids(case, method=method)
    record = {
        "case_id": case.case_id,
        "method": method,
        "dry_run": True,
        "source": source,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "verification": verification.to_dict(),
    }
    dump_json(output_dir / "result.json", record)
    return record


def compile_render_score(tex_path: Path, case) -> dict:
    """Compile, render, and score one candidate while preserving failure details."""

    compile_result = compile_latex(tex_path)
    render_result = None
    image_metrics = {"status": "skipped_compile_failed"}
    if compile_result.compile_pass and compile_result.pdf_path:
        render_result = render_pdf_to_png(compile_result.pdf_path)
        if render_result.render_pass:
            image_metrics = compute_image_metrics(case.target_path, render_result.png_path)
        else:
            image_metrics = {"status": "skipped_render_failed", "error": render_result.error}
    return {
        "compile": compile_result.to_dict(),
        "render": None if render_result is None else render_result.to_dict(),
        "image_metrics": image_metrics,
    }


def repair_messages(messages: list[dict], response_text: str, compile_log: str) -> list[dict]:
    """Build one compile-feedback repair turn without hiding prior constraints."""

    clipped_log = compile_log[-6000:]
    return messages + [
        {"role": "assistant", "content": response_text},
        {
            "role": "user",
            "content": (
                "上一次 TikZ 编译失败。请只做必要的局部修复，保持所有对象、关系、"
                "几何、样式、文本和修订不变量，不要重写成无关图。\n\n"
                f"编译日志末尾：\n```text\n{clipped_log}\n```\n\n"
                "请重新输出完整可编译 LaTeX/TikZ 文档。"
            ),
        },
    ]


def write_api_run_artifacts(
    case,
    method: str,
    output_dir: Path,
    config: ModelConfig,
    include_image_url: bool,
    max_repair_iters: int,
) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    patterns = retrieve_patterns(case, PATTERN_INDEXES, template_dir=TEMPLATE_DIR) if method in SKILL_METHODS else []
    messages = build_messages(case, method=method, patterns=patterns, include_image_url=include_image_url)
    dump_json(output_dir / "prompt.json", {"messages": messages, "patterns": [item.__dict__ for item in patterns]})

    iterations = []
    current_messages = messages
    repair_budget = max_repair_iters if method in REPAIR_METHODS else 0
    final_tex_path = output_dir / "candidate.tex"
    final_text = ""
    final_scoring = {}
    for iteration in range(repair_budget + 1):
        response = chat_completion(config, current_messages)
        dump_json(output_dir / f"raw_response_iter_{iteration}.json", response)
        text = extract_text(response)
        final_text = text
        (output_dir / f"response_iter_{iteration}.md").write_text(text + "\n", encoding="utf-8")
        tex = extract_tikz_document(text)
        tex_path = output_dir / f"candidate_iter_{iteration}.tex"
        tex_path.write_text(tex, encoding="utf-8")
        scoring = compile_render_score(tex_path, case)
        final_scoring = scoring
        iterations.append(
            {
                "iteration": iteration,
                "compile_pass": scoring["compile"]["compile_pass"],
                "tex_path": str(tex_path),
                "latency_sec": response.get("_big_end_latency_sec"),
                "usage": response.get("usage"),
            }
        )
        if scoring["compile"]["compile_pass"] or iteration == repair_budget:
            shutil.copyfile(tex_path, final_tex_path)
            break
        log_path = Path(scoring["compile"]["log_path"])
        compile_log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        current_messages = repair_messages(current_messages, text, compile_log)

    record = {
        "case_id": case.case_id,
        "method": method,
        "dry_run": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": {
            "provider": config.provider,
            "base_url": config.base_url,
            "model": config.model,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "api_key_env": config.api_key_env,
        },
        "iterations": iterations,
        "repair_iters": max(0, len(iterations) - 1),
        "compile": final_scoring.get("compile"),
        "render": final_scoring.get("render"),
        "image_metrics": final_scoring.get("image_metrics"),
        "constraint_verification_status": "pending_manual_or_llm_audit",
        "csr": None,
        "rpr": None,
    }
    (output_dir / "response.md").write_text(final_text + "\n", encoding="utf-8")
    dump_json(output_dir / "result.json", record)
    return record


def method_summary(run_id: str, method: str, rows: list[dict], dry_run: bool) -> dict:
    return {
        "run_id": run_id,
        "method": method,
        "case_count": len(rows),
        "dry_run": dry_run,
        "compile_pass_rate": round(
            sum(row.get("compile", {}).get("compile_pass", False) for row in rows) / len(rows), 4
        )
        if rows and not dry_run
        else None,
        "render_pass_rate": round(
            sum((row.get("render") or {}).get("render_pass", False) for row in rows) / len(rows), 4
        )
        if rows and not dry_run
        else None,
        "average_csr": round(sum(row["verification"]["csr"] for row in rows) / len(rows), 4)
        if rows and dry_run
        else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--method", default="direct_midterm_baseline")
    parser.add_argument("--methods", help="comma-separated method list; overrides --method")
    parser.add_argument("--run-id", default=datetime.now().strftime("%Y%m%d_%H%M%S"))
    parser.add_argument("--limit", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true", help="do not call model APIs")
    parser.add_argument("--include-image-url", action="store_true", help="send target_url as OpenAI image_url content")
    parser.add_argument("--max-repair-iters", type=int, default=2)
    parser.add_argument("--case-ids", help="comma-separated case ids to run after manifest loading")
    parser.add_argument("--resume", action="store_true", help="skip cases whose result.json already exists")
    args = parser.parse_args()

    cases = load_cases(args.cases, root=ROOT)
    selected = cases[: args.limit] if args.limit else cases
    if args.case_ids:
        wanted = {item.strip() for item in args.case_ids.split(",") if item.strip()}
        selected = [case for case in selected if case.case_id in wanted]
    config = None if args.dry_run else ModelConfig.from_env()
    methods = [item.strip() for item in (args.methods or args.method).split(",") if item.strip()]
    summaries = []
    for method in methods:
        run_root = ROOT / "runs" / args.run_id / method
        rows = []
        for case in selected:
            output_dir = run_root / case.case_id
            result_path = output_dir / "result.json"
            if args.resume and result_path.exists():
                rows.append(json.loads(result_path.read_text(encoding="utf-8")))
                print(
                    json.dumps(
                        {"event": "skip_existing", "run_id": args.run_id, "method": method, "case_id": case.case_id},
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
            elif args.dry_run:
                print(
                    json.dumps(
                        {"event": "start", "run_id": args.run_id, "method": method, "case_id": case.case_id},
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
                rows.append(write_dry_run_artifacts(case, method, output_dir))
            else:
                print(
                    json.dumps(
                        {"event": "start", "run_id": args.run_id, "method": method, "case_id": case.case_id},
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
                rows.append(
                    write_api_run_artifacts(
                        case,
                        method,
                        output_dir,
                        config,
                        include_image_url=args.include_image_url,
                        max_repair_iters=args.max_repair_iters,
                    )
                )
            print(
                json.dumps(
                    {"event": "done", "run_id": args.run_id, "method": method, "case_id": case.case_id},
                    ensure_ascii=False,
                ),
                flush=True,
            )
        summary = method_summary(args.run_id, method, rows, dry_run=args.dry_run)
        dump_json(run_root / "summary.json", summary)
        summaries.append(summary)
    run_summary = {"run_id": args.run_id, "methods": summaries}
    dump_json(ROOT / "runs" / args.run_id / "summary.json", run_summary)
    print(json.dumps(run_summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
