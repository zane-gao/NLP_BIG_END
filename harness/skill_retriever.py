"""Simple local retriever over the TeXample-derived pattern index."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import re

from .schema import TikzCase


@dataclass(frozen=True)
class PatternSnippet:
    case_id: str
    title: str
    category: str
    source_url: str
    when_to_use: str
    score: int
    source_index: str = ""


def load_pattern_index(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        row["_source_index"] = path.name
        rows.append(row)
    return rows


def _terms(text: str) -> set[str]:
    return {item for item in re.split(r"[^A-Za-z0-9\u4e00-\u9fff]+", text.lower()) if item}


def _template_rows(template_dir: Path | None) -> list[dict]:
    if template_dir is None or not template_dir.exists():
        return []
    rows = []
    for path in sorted(template_dir.glob("*.tex")):
        title = path.stem.replace("_", " ")
        rows.append(
            {
                "case_id": f"TPL-{path.stem}",
                "title": title,
                "slug": path.stem,
                "category": "local_template",
                "source_url": str(path),
                "tags": path.stem.split("_"),
                "pattern": {
                    "when_to_use": f"Use local compiled template {path.name} as a starting point."
                },
                "_source_index": "templates",
            }
        )
    return rows


def retrieve_patterns(
    case: TikzCase,
    index_path: Path | list[Path],
    top_k: int = 5,
    template_dir: Path | None = None,
) -> list[PatternSnippet]:
    """Rank patterns by overlapping category/tag tokens."""

    paths = index_path if isinstance(index_path, list) else [index_path]
    rows = []
    for path in paths:
        rows.extend(load_pattern_index(path))
    rows.extend(_template_rows(template_dir))
    query_text = " ".join([case.category, case.title, case.slug, *case.difficulty_tags])
    query_terms = _terms(query_text)
    scored: list[PatternSnippet] = []
    for row in rows:
        row_text = " ".join(
            str(row.get(key, ""))
            for key in ["case_id", "title", "slug", "category", "source_url"]
        )
        row_text += " " + " ".join(str(tag) for tag in row.get("tags", []))
        if "pattern" in row:
            row_text += " " + json.dumps(row["pattern"], ensure_ascii=False)
        row_terms = _terms(row_text)
        score = len(query_terms & row_terms)
        if row.get("case_id") == case.case_id:
            score += 2
        if row.get("_source_index") == "templates" and score:
            score += 3
        if row.get("_source_index") == "texample_pattern_index.jsonl" and score:
            score += 1
        pattern = row.get("pattern", {})
        scored.append(
            PatternSnippet(
                case_id=row.get("case_id") or row.get("slug") or "unknown",
                title=row["title"],
                category=row["category"],
                source_url=row.get("source_url") or row.get("url") or "",
                when_to_use=pattern.get("when_to_use", ""),
                score=score,
                source_index=row.get("_source_index", ""),
            )
        )
    return sorted(scored, key=lambda item: (-item.score, item.case_id))[:top_k]
