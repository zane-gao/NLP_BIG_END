#!/usr/bin/env python3
"""Audit generated TikZ artifacts against benchmark constraints.

The auditor uses the same OpenAI-compatible runtime configuration as
``run_benchmark.py``. It writes reproducible audit artifacts next to each
case result and updates ``result.json`` with CSR/RPR.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.case_loader import dump_json, load_cases
from harness.model_client import ModelConfig, chat_completion
from harness.prompting import unchanged_lines
from harness.schema import TikzCase
from harness.verifier import verify_from_violation_ids


DEFAULT_CASES = ROOT / "data" / "metadata" / "benchmark_tasks.jsonl"


AUDIT_SYSTEM_PROMPT = (
    "你是 TikZ 图形约束审计员。你的任务是根据 benchmark 约束和候选 TikZ "
    "代码，逐项判断候选是否满足约束。你必须严格输出 JSON，不要输出解释性正文。"
)


def _read_text(path: Path | None, max_chars: int = 24000) -> str:
    if path is None or not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n% ... truncated by BIG_END audit_constraints.py ..."


def _constraint_payload(case: TikzCase) -> list[dict[str, Any]]:
    return [
        {
            "id": item.id,
            "layer": item.layer,
            "description": item.description,
            "required": item.required,
            "weight": item.weight,
        }
        for item in case.target_constraints
    ]


def _unchanged_payload(case: TikzCase) -> list[dict[str, Any]]:
    return [
        {
            "id": item.id,
            "layer": item.layer,
            "description": item.description,
            "required": item.required,
            "weight": item.weight,
        }
        for item in case.unchanged_constraints
    ]


def build_audit_messages(
    case: TikzCase,
    method: str,
    candidate_tex: str,
    include_image_url: bool,
) -> list[dict[str, Any]]:
    """Build a compact, structured audit prompt."""

    user_text = (
        "请审计下面候选 TikZ 是否满足 benchmark 约束。\n\n"
        "判定原则：\n"
        "1. 只要候选代码没有明确实现某项对象/关系/几何/样式/文本约束，就判为 false。\n"
        "2. 编译通过不等于约束满足；不要因为代码可编译就默认通过。\n"
        "3. 对修订任务，不变量约束必须判断是否被保持。\n"
        "4. 如果证据不足，宁可判为 false，并在 rationale 里说明缺失证据。\n"
        "5. 必须返回合法 JSON，布尔值用 true/false。\n\n"
        f"case_id: {case.case_id}\n"
        f"method: {method}\n"
        f"task_type: {case.task_type}\n"
        f"title: {case.title}\n"
        f"category: {case.category}\n"
        f"source_url: {case.source_url}\n"
        f"target_url: {case.target_url or ''}\n"
        f"user_prompt: {case.prompt}\n\n"
        "target_constraints JSON:\n"
        f"{json.dumps(_constraint_payload(case), ensure_ascii=False, indent=2)}\n\n"
        "unchanged_constraints JSON:\n"
        f"{json.dumps(_unchanged_payload(case), ensure_ascii=False, indent=2)}\n\n"
        "unchanged_constraints readable:\n"
        f"{unchanged_lines(case)}\n\n"
        "candidate_tikz:\n"
        f"```tex\n{candidate_tex}\n```\n\n"
        "输出 JSON schema:\n"
        "{\n"
        '  "constraint_results": [\n'
        '    {"id": "Txx-Cx", "satisfied": true, "rationale": "短理由"}\n'
        "  ],\n"
        '  "unchanged_results": [\n'
        '    {"id": "Txx-Cx", "satisfied": true, "rationale": "短理由"}\n'
        "  ],\n"
        '  "overall_notes": "一句话总结主要问题"\n'
        "}\n"
    )
    if include_image_url and case.target_url and case.task_type in {"image_to_tikz", "revision"}:
        user_content: str | list[dict[str, Any]] = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": case.target_url}},
        ]
    else:
        user_content = user_text
    return [{"role": "system", "content": AUDIT_SYSTEM_PROMPT}, {"role": "user", "content": user_content}]


def extract_response_text(response: dict[str, Any]) -> str:
    choices = response.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    content = message.get("content") or choices[0].get("text") or ""
    if isinstance(content, list):
        return "\n".join(str(item.get("text", item)) if isinstance(item, dict) else str(item) for item in content)
    return str(content)


def parse_json_object(text: str) -> dict[str, Any]:
    """Parse a JSON object from raw or fenced model output."""

    stripped = text.strip()
    fenced = re.findall(r"```(?:json)?\s*(.*?)```", stripped, flags=re.DOTALL | re.IGNORECASE)
    candidates = [item.strip() for item in fenced] + [stripped]
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    match = re.search(r"\{.*\}", stripped, flags=re.DOTALL)
    if match:
        parsed = json.loads(match.group(0))
        if isinstance(parsed, dict):
            return parsed
    raise ValueError("audit response did not contain a JSON object")


def normalize_results(
    raw_items: Any,
    expected_ids: set[str],
) -> tuple[list[dict[str, Any]], set[str], set[str]]:
    """Return normalized audit items plus satisfied/violated id sets."""

    normalized: list[dict[str, Any]] = []
    satisfied: set[str] = set()
    violated: set[str] = set()
    raw_list = raw_items if isinstance(raw_items, list) else []
    seen: set[str] = set()
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        item_id = str(item.get("id", "")).strip()
        if item_id not in expected_ids or item_id in seen:
            continue
        seen.add(item_id)
        is_satisfied = bool(item.get("satisfied"))
        rationale = str(item.get("rationale", "")).strip()
        normalized.append({"id": item_id, "satisfied": is_satisfied, "rationale": rationale})
        if is_satisfied:
            satisfied.add(item_id)
        else:
            violated.add(item_id)
    missing_ids = expected_ids - seen
    for item_id in sorted(missing_ids):
        normalized.append(
            {
                "id": item_id,
                "satisfied": False,
                "rationale": "auditor omitted this constraint; counted as violated",
            }
        )
        violated.add(item_id)
    return normalized, satisfied, violated


def update_result_with_verification(
    result_path: Path,
    case: TikzCase,
    method: str,
    audit_record: dict[str, Any],
    violated_ids: set[str],
    unchanged_violated_ids: set[str],
) -> dict[str, Any]:
    data = json.loads(result_path.read_text(encoding="utf-8"))
    verification = verify_from_violation_ids(
        case,
        method=method,
        violated_ids=violated_ids,
        unchanged_violated_ids=unchanged_violated_ids,
    ).to_dict()
    data["constraint_verification_status"] = audit_record["status"]
    data["constraint_audit"] = audit_record
    data["verification"] = verification
    data["csr"] = verification["csr"]
    data["rpr"] = verification["rpr"]
    result_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def mark_compile_failed(result_path: Path, case: TikzCase, method: str) -> dict[str, Any]:
    violated_ids = {item.id for item in case.target_constraints}
    unchanged_violated_ids = {item.id for item in case.unchanged_constraints}
    audit_record = {
        "status": "compile_failed_all_constraints_violated",
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "auditor": "deterministic_compile_fail_policy",
        "constraint_results": [
            {
                "id": item.id,
                "satisfied": False,
                "rationale": "candidate did not compile; counted as not satisfying target constraints",
            }
            for item in case.target_constraints
        ],
        "unchanged_results": [
            {
                "id": item.id,
                "satisfied": False,
                "rationale": "candidate did not compile; counted as not preserving invariants",
            }
            for item in case.unchanged_constraints
        ],
        "overall_notes": "compile failed; no rendered artifact available for constraint audit",
    }
    return update_result_with_verification(result_path, case, method, audit_record, violated_ids, unchanged_violated_ids)


def audit_one_case(
    result_path: Path,
    case: TikzCase,
    method: str,
    config: ModelConfig,
    include_image_url: bool,
    overwrite: bool,
) -> str:
    data = json.loads(result_path.read_text(encoding="utf-8"))
    if data.get("dry_run"):
        return "skipped_dry_run"
    if data.get("constraint_verification_status") in {
        "llm_audited",
        "llm_audited_with_image",
        "compile_failed_all_constraints_violated",
    } and not overwrite:
        return "skipped_existing"

    compile_info = data.get("compile") or {}
    if not compile_info.get("compile_pass"):
        mark_compile_failed(result_path, case, method)
        return "compile_failed_marked"

    candidate_path = result_path.parent / "candidate.tex"
    candidate_tex = _read_text(candidate_path)
    if not candidate_tex:
        final_iterations = data.get("iterations") or []
        if final_iterations:
            candidate_tex = _read_text(Path(final_iterations[-1].get("tex_path", "")))
    messages = build_audit_messages(case, method, candidate_tex, include_image_url=include_image_url)
    dump_json(result_path.parent / "audit_prompt.json", {"messages": messages})
    response = chat_completion(config, messages)
    dump_json(result_path.parent / "audit_raw_response.json", response)
    response_text = extract_response_text(response)
    (result_path.parent / "audit_response.md").write_text(response_text + "\n", encoding="utf-8")
    parsed = parse_json_object(response_text)

    target_ids = {item.id for item in case.target_constraints}
    unchanged_ids = {item.id for item in case.unchanged_constraints}
    constraint_results, _, violated_ids = normalize_results(parsed.get("constraint_results"), target_ids)
    unchanged_results, _, unchanged_violated_ids = normalize_results(parsed.get("unchanged_results"), unchanged_ids)
    audit_record = {
        "status": "llm_audited_with_image" if include_image_url else "llm_audited",
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "auditor": {
            "provider": config.provider,
            "base_url": config.base_url,
            "model": config.model,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "api_key_env": config.api_key_env,
        },
        "include_image_url": include_image_url,
        "constraint_results": constraint_results,
        "unchanged_results": unchanged_results,
        "overall_notes": str(parsed.get("overall_notes", "")).strip(),
    }
    update_result_with_verification(result_path, case, method, audit_record, violated_ids, unchanged_violated_ids)
    return "audited"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--methods", help="comma-separated methods to audit")
    parser.add_argument("--limit", type=int, help="limit cases in manifest order")
    parser.add_argument("--include-image-url", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    run_root = ROOT / "runs" / args.run_id
    if not run_root.exists():
        raise FileNotFoundError(run_root)
    cases = load_cases(args.cases, root=ROOT)
    if args.limit:
        cases = cases[: args.limit]
    case_map = {case.case_id: case for case in cases}
    methods = [item.strip() for item in args.methods.split(",")] if args.methods else None
    config = ModelConfig.from_env()

    counts: dict[str, int] = {}
    for method_dir in sorted(path for path in run_root.iterdir() if path.is_dir()):
        method = method_dir.name
        if methods is not None and method not in methods:
            continue
        for case_dir in sorted(path for path in method_dir.iterdir() if path.is_dir()):
            case = case_map.get(case_dir.name)
            result_path = case_dir / "result.json"
            if case is None or not result_path.exists():
                status = "skipped_missing_case_or_result"
            else:
                try:
                    status = audit_one_case(
                        result_path,
                        case,
                        method,
                        config,
                        include_image_url=args.include_image_url,
                        overwrite=args.overwrite,
                    )
                except Exception as exc:  # noqa: BLE001 - keep batch progress visible.
                    status = f"failed:{type(exc).__name__}:{exc}"
            counts[status] = counts.get(status, 0) + 1
            print(json.dumps({"method": method, "case_id": case_dir.name, "status": status}, ensure_ascii=False))
    print(json.dumps({"run_id": args.run_id, "counts": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
