"""Lightweight constraint accounting for dry runs and human-audited runs."""

from __future__ import annotations

from .schema import TikzCase, VerificationResult


def verify_from_violation_ids(
    case: TikzCase,
    method: str,
    violated_ids: set[str] | None = None,
    unchanged_violated_ids: set[str] | None = None,
) -> VerificationResult:
    """Compute CSR/RPR from explicit violation lists.

    真实图形约束仍需要 OCR、图像分析或人工/LLM 评审来判定；这里先把
    “约束计分账本”做成稳定接口，避免后续每个实验脚本各算一套指标。
    """

    violated_ids = violated_ids or set()
    unchanged_violated_ids = unchanged_violated_ids or set()
    all_ids = [item.id for item in case.target_constraints]
    unchanged_ids = [item.id for item in case.unchanged_constraints]
    return VerificationResult(
        case_id=case.case_id,
        method=method,
        satisfied=[item for item in all_ids if item not in violated_ids],
        violated=[item for item in all_ids if item in violated_ids],
        unchanged_satisfied=[item for item in unchanged_ids if item not in unchanged_violated_ids],
        unchanged_violated=[item for item in unchanged_ids if item in unchanged_violated_ids],
    )
