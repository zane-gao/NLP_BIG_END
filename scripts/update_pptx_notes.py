#!/usr/bin/env python3
"""Update speaker notes in an existing PPTX without touching slide visuals."""

from __future__ import annotations

import argparse
import html
import re
import shutil
import tempfile
import zipfile
from pathlib import Path


NOTES_BODY_RE = re.compile(
    r"(<p:sp><p:nvSpPr><p:cNvPr id=\"3\" name=\"Notes Placeholder 2\".*?<p:txBody>)"
    r".*?"
    r"(</p:txBody></p:sp>)",
    re.DOTALL,
)


def paragraph_xml(text: str) -> str:
    escaped = html.escape(text, quote=False)
    return (
        "<a:bodyPr/><a:lstStyle/>"
        "<a:p>"
        '<a:r><a:rPr lang="zh-CN" dirty="0"/>'
        f"<a:t>{escaped}</a:t>"
        "</a:r>"
        '<a:endParaRPr lang="zh-CN" dirty="0"/>'
        "</a:p>"
    )


def replace_note_xml(xml: bytes, text: str) -> bytes:
    source = xml.decode("utf-8", errors="ignore")
    replacement = r"\1" + paragraph_xml(text) + r"\2"
    updated, count = NOTES_BODY_RE.subn(replacement, source, count=1)
    if count != 1:
        raise RuntimeError("could not locate notes placeholder body")
    return updated.encode("utf-8")


def read_notes_file(path: Path) -> dict[int, str]:
    notes: dict[int, str] = {}
    current: int | None = None
    buf: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^##\s+Slide\s+(\d+)\s*$", line)
        if match:
            if current is not None:
                notes[current] = "\n".join(buf).strip()
            current = int(match.group(1))
            buf = []
        else:
            if current is not None:
                buf.append(line)
    if current is not None:
        notes[current] = "\n".join(buf).strip()
    return notes


def update_pptx(pptx: Path, notes_md: Path, output: Path) -> None:
    notes = read_notes_file(notes_md)
    if not notes:
        raise RuntimeError(f"no notes found in {notes_md}")

    with zipfile.ZipFile(pptx, "r") as zf:
        parts = {name: zf.read(name) for name in zf.namelist()}

    for slide_no, text in notes.items():
        part = f"ppt/notesSlides/notesSlide{slide_no}.xml"
        if part not in parts:
            raise RuntimeError(f"missing {part} in {pptx}")
        parts[part] = replace_note_xml(parts[part], text)

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pptx", dir=str(output.parent)) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for name in sorted(parts):
                zf.writestr(name, parts[name])
        shutil.move(str(tmp_path), output)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pptx", type=Path, required=True)
    parser.add_argument("--notes-md", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    update_pptx(args.pptx, args.notes_md, args.output)
    print(f"updated notes written: {args.output}")


if __name__ == "__main__":
    main()
