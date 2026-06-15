"""Load benchmark cases from JSON or JSONL manifests."""

from __future__ import annotations

import json
from pathlib import Path

from .schema import TikzCase


def load_cases(path: Path, root: Path | None = None) -> list[TikzCase]:
    """Load cases from a project-relative JSON/JSONL manifest."""

    root = root or path.resolve().parents[2]
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if path.suffix == ".jsonl":
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        rows = json.loads(text)
    return [TikzCase.from_dict(row, root=root) for row in rows]


def dump_json(path: Path, data: object) -> None:
    """Write stable UTF-8 JSON for reproducible experiment artifacts."""

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
