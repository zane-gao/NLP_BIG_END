"""Prompt construction for TikZ benchmark methods."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .schema import TikzCase
from .skill_retriever import PatternSnippet


SYSTEM_PROMPT = (
    "你是一个严谨的 TikZ 图形程序生成助手。你的目标不是只让代码能编译，"
    "而是满足对象、关系、几何、样式、文本和修订不变量。"
)


def constraint_lines(case: TikzCase) -> str:
    return "\n".join(
        f"- [{item.layer}] {item.id}: {item.description}" for item in case.target_constraints
    )


def unchanged_lines(case: TikzCase) -> str:
    if not case.unchanged_constraints:
        return "无。"
    return "\n".join(
        f"- [{item.layer}] {item.id}: {item.description}" for item in case.unchanged_constraints
    )


def pattern_lines(patterns: list[PatternSnippet]) -> str:
    if not patterns:
        return "未检索到相近 pattern。"
    return "\n".join(
        f"- [{item.source_index}] {item.case_id} {item.title}: {item.when_to_use} Source: {item.source_url}"
        for item in patterns
    )


def _read_optional_text(path: Path | None, max_chars: int = 12000) -> str:
    if path is None or not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n% ... truncated by BIG_END harness ..."


def build_messages(
    case: TikzCase,
    method: str,
    patterns: list[PatternSnippet] | None = None,
    include_image_url: bool = False,
) -> list[dict[str, Any]]:
    patterns = patterns or []
    previous_tikz = _read_optional_text(case.previous_tikz_path)
    previous_block = (
        f"\n上一版 TikZ 代码:\n```tex\n{previous_tikz}\n```\n"
        if case.task_type == "revision" and previous_tikz
        else ""
    )
    image_block = (
        f"\n参考图 URL: {case.target_url}\n"
        if case.target_url and case.task_type in {"image_to_tikz", "revision"}
        else ""
    )
    common = (
        f"任务 ID: {case.case_id}\n"
        f"任务类型: {case.task_type}\n"
        f"标题: {case.title}\n"
        f"类别: {case.category}\n"
        f"用户任务: {case.prompt}\n\n"
        f"{image_block}"
        f"{previous_block}\n"
        f"目标约束:\n{constraint_lines(case)}\n\n"
        f"不变量约束:\n{unchanged_lines(case)}\n"
    )
    if method == "direct":
        instruction = "直接输出完整可编译 LaTeX/TikZ 文档。"
    elif method == "strong_prompt":
        instruction = (
            "先逐项核对目标约束，再输出完整可编译 LaTeX/TikZ 文档。"
            "请优先保证对象、关系、布局、文本标签和样式都可追溯。"
        )
    elif method == "plan_then_code":
        instruction = (
            "先给出简短计划，列出对象表、关系表、布局策略，然后输出完整可编译 LaTeX/TikZ 文档。"
        )
    elif method in {"ir_skill", "full_harness"}:
        instruction = (
            "先构造 Constraint IR，再参考检索到的 TeXample pattern，最后输出完整可编译 LaTeX/TikZ 文档。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
        if method == "full_harness":
            instruction += (
                "\n生成后请自查 compile risk、对象遗漏、空间关系、文本标签和修订污染，"
                "并在最终代码前做一次局部修复。"
            )
    elif method == "visual_first_harness":
        instruction = (
            "这是候选创新方法：先进行视觉结构分解，再生成 TikZ。"
            "请按对象层、关系层、几何布局层、样式层、文本层依次建立检查表；"
            "然后参考检索到的 TeXample pattern，把每一项检查表映射到具体 TikZ 结构。"
            "最终输出前必须逐项自审是否满足每条约束，并只输出完整可编译 LaTeX/TikZ 文档。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "schema_first_harness":
        instruction = (
            "这是候选创新方法：先输出一个内部 JSON 风格图形 schema，再把 schema 编译为 TikZ。"
            "schema 必须包含 nodes、edges、layout、style、labels、invariants 六类字段；"
            "生成 TikZ 时每个关键对象和关系都必须能追溯到 schema。"
            "最终答案只保留完整可编译 LaTeX/TikZ 文档，不输出 schema 正文。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "template_first_harness":
        instruction = (
            "这是候选创新方法：优先选择最接近的 TeXample/local template 作为结构骨架，"
            "只替换对象、标签、边、布局参数和样式，不从零生成整张图。"
            "如果没有完全匹配模板，仍应复用最相近 pattern 的坐标组织方式。"
            "最终输出前检查 compile risk、标签数学模式、箭头库、定位库和颜色定义。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "two_pass_review_harness":
        instruction = (
            "这是候选创新方法：第一遍生成 TikZ 草稿，第二遍作为审稿人逐项检查并局部修复。"
            "自审必须覆盖对象遗漏、边方向、相对位置、文本/公式、样式编码和修订不变量。"
            "不要重写成无关图；只做必要修复。最终答案只输出修复后的完整可编译 LaTeX/TikZ 文档。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "strict_compile_harness":
        instruction = (
            "这是候选创新方法：以一次可编译为最高优先级，同时保持约束。"
            "只使用稳定 TikZ/PGF 语法，显式加载需要的库；所有下标、希腊字母和公式必须放入数学模式；"
            "避免依赖冷门 package 或未定义样式。最终输出完整 standalone LaTeX/TikZ 文档。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "repair_heavy_harness":
        instruction = (
            "这是候选创新方法：生成前先构造 Constraint IR 并参考 pattern；"
            "生成后假设将经历多轮编译反馈和局部修复，因此代码结构要便于最小改动修复："
            "样式集中定义、节点命名清晰、坐标关系显式。最终输出完整可编译 LaTeX/TikZ 文档。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "ablate_no_ir":
        instruction = (
            "这是 Full Harness 的消融：禁止显式构造 Constraint IR。"
            "可以参考检索到的 TeXample pattern，但必须直接从任务说明生成 TikZ。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "ablate_no_skill":
        instruction = (
            "这是 Full Harness 的消融：必须先构造 Constraint IR，但禁止参考或调用 TeXample skill/template/pattern。"
            "只根据任务约束生成完整可编译 LaTeX/TikZ 文档。"
        )
    elif method == "ablate_no_compile_feedback":
        instruction = (
            "这是 Full Harness 的消融：先构造 Constraint IR，并参考检索到的 TeXample pattern，"
            "但本方法不会获得编译错误反馈修复轮次，因此首次输出必须尽量可编译。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "ablate_no_render_verification":
        instruction = (
            "这是 Full Harness 的消融：先构造 Constraint IR，并参考检索到的 TeXample pattern，"
            "但不要使用渲染视觉反馈来调整布局；只做语法、对象和文本层面的自查。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "ablate_no_local_repair":
        instruction = (
            "这是 Full Harness 的消融：先构造 Constraint IR，并参考检索到的 TeXample pattern，"
            "但最终不要进行局部修复 pass；输出一次性结果和简短自查。\n"
            f"可用 pattern:\n{pattern_lines(patterns)}"
        )
    elif method == "compile_feedback":
        instruction = "输出完整可编译 LaTeX/TikZ 文档；若收到编译错误，下一轮只修复导致失败的局部。"
    else:
        instruction = f"按方法 {method} 输出完整可编译 LaTeX/TikZ 文档。"

    user = (
        common
        + "\n输出要求：\n"
        + instruction
        + "\n\n最终答案必须包含一个 LaTeX/TikZ 代码块，不要省略 preamble。"
    )
    if include_image_url and case.target_url and case.task_type in {"image_to_tikz", "revision"}:
        user_content: str | list[dict[str, Any]] = [
            {"type": "text", "text": user},
            {"type": "image_url", "image_url": {"url": case.target_url}},
        ]
    else:
        user_content = user
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_content}]


def extract_text(response: dict) -> str:
    choices = response.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    return message.get("content") or choices[0].get("text") or ""


def extract_tikz_document(text: str) -> str:
    """Extract or wrap model output as a standalone TikZ document."""

    fenced = re.findall(r"```(?:latex|tex|tikz)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    candidate = fenced[-1].strip() if fenced else text.strip()
    if "\\documentclass" in candidate:
        return candidate + ("\n" if not candidate.endswith("\n") else "")
    if "\\begin{tikzpicture}" in candidate:
        body = candidate
    else:
        body = "\\begin{tikzpicture}\n\\node[draw] {Model output did not contain TikZ};\n\\end{tikzpicture}"
    return (
        "\\documentclass[tikz,border=4pt]{standalone}\n"
        "\\usepackage{ctex}\n"
        "\\usetikzlibrary{arrows.meta,positioning,shapes.geometric,calc,fit,backgrounds,mindmap,trees,graphs,automata}\n"
        "\\begin{document}\n"
        f"{body}\n"
        "\\end{document}\n"
    )
