#!/usr/bin/env python3
"""Merge recovered manual PPTX edits with a regenerated targeted-edit deck.

这个脚本用于一次特定但可复用的恢复场景：
- 以最新再生成的 19 页 PPTX 作为包结构容器，保留用户要求新增/替换的页面；
- 将 WPS 自动备份中的手动修改页移回未被本轮要求改动的页面；
- 同步 slide/notes 关系和硬编码页码，避免覆盖用户手动编辑。

它不重新排版、不解析 PowerPoint 对象，仅做 OpenXML 包级页替换。
"""

from __future__ import annotations

import argparse
import posixpath
import re
import shutil
import tempfile
import zipfile
from pathlib import Path


SLIDE_REL_RE = re.compile(r"ppt/slides/_rels/slide(\d+)\.xml\.rels$")


def read_zip(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path, "r") as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def write_zip(path: Path, parts: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(parts):
            zf.writestr(name, parts[name])


def update_page_number(xml: bytes, page: int, total: int = 19) -> bytes:
    text = xml.decode("utf-8", errors="ignore")
    text = re.sub(
        rb"\b\d{2}\s*/\s*\d{2}\b".decode(),
        f"{page:02d} / {total:02d}",
        text,
    )
    return text.encode("utf-8")


def rewrite_slide_rel_targets(xml: bytes, target_slide: int) -> bytes:
    text = xml.decode("utf-8", errors="ignore")
    text = re.sub(
        r'Target="\.\./notesSlides/notesSlide\d+\.xml"',
        f'Target="../notesSlides/notesSlide{target_slide}.xml"',
        text,
    )
    return text.encode("utf-8")


def rewrite_note_rel_targets(xml: bytes, target_slide: int) -> bytes:
    text = xml.decode("utf-8", errors="ignore")
    text = re.sub(
        r'Target="\.\./slides/slide\d+\.xml"',
        f'Target="../slides/slide{target_slide}.xml"',
        text,
    )
    return text.encode("utf-8")


def media_rename_for_manual_name(name: str) -> str:
    return "ppt/media/manual_" + name.rsplit("/", 1)[1]


def rewrite_manual_media_rels(xml: bytes) -> bytes:
    """Point manual slide relationships at copied manual_* media files."""
    text = xml.decode("utf-8", errors="ignore")

    def repl(match: re.Match[str]) -> str:
        prefix, filename = match.group(1), match.group(2)
        return f'{prefix}../media/manual_{filename}"'

    text = re.sub(r'(Target=")\.\./media/([^"]+)"', repl, text)
    return text.encode("utf-8")


def copy_slide(parts: dict[str, bytes], src_parts: dict[str, bytes], src: int, dst: int, *, manual: bool) -> None:
    """Copy slide, note, and relationship parts from src index to dst index."""
    slide_xml = update_page_number(src_parts[f"ppt/slides/slide{src}.xml"], dst)
    parts[f"ppt/slides/slide{dst}.xml"] = slide_xml

    slide_rels = src_parts.get(f"ppt/slides/_rels/slide{src}.xml.rels")
    if slide_rels is not None:
        slide_rels = rewrite_slide_rel_targets(slide_rels, dst)
        if manual:
            slide_rels = rewrite_manual_media_rels(slide_rels)
        parts[f"ppt/slides/_rels/slide{dst}.xml.rels"] = slide_rels

    note_xml_name = f"ppt/notesSlides/notesSlide{src}.xml"
    if note_xml_name in src_parts:
        parts[f"ppt/notesSlides/notesSlide{dst}.xml"] = src_parts[note_xml_name]

    note_rels_name = f"ppt/notesSlides/_rels/notesSlide{src}.xml.rels"
    if note_rels_name in src_parts:
        parts[f"ppt/notesSlides/_rels/notesSlide{dst}.xml.rels"] = rewrite_note_rel_targets(
            src_parts[note_rels_name],
            dst,
        )


def remove_unused_notes_master(parts: dict[str, bytes]) -> None:
    """Remove notes master parts copied from WPS rels if no note rel points to them.

    The regenerated container does not use a notes master. Keeping unused parts is
    usually harmless, but removing them keeps the package closer to the verified
    regenerated deck.
    """
    for name in list(parts):
        if name.startswith("ppt/notesMasters/"):
            parts.pop(name, None)


def ensure_notes_master_relationship(parts: dict[str, bytes]) -> None:
    """Register manual notes master in presentation relationships if needed."""
    if "ppt/notesMasters/notesMaster1.xml" not in parts:
        return
    rel_name = "ppt/_rels/presentation.xml.rels"
    text = parts[rel_name].decode("utf-8", errors="ignore")
    if "notesMasters/notesMaster1.xml" in text:
        parts[rel_name] = text.encode("utf-8")
        return
    ids = [int(x) for x in re.findall(r'Id="rId(\d+)"', text)]
    next_id = max(ids, default=0) + 1
    rel = (
        f'<Relationship Id="rId{next_id}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" '
        'Target="notesMasters/notesMaster1.xml"/>'
    )
    text = text.replace("</Relationships>", rel + "</Relationships>")
    parts[rel_name] = text.encode("utf-8")


def patch_content_types(parts: dict[str, bytes]) -> None:
    """Ensure slide/notes 1..19 overrides exist exactly once."""
    name = "[Content_Types].xml"
    text = parts[name].decode("utf-8", errors="ignore")
    if "ppt/notesMasters/notesMaster1.xml" in parts and "/ppt/notesMasters/notesMaster1.xml" not in text:
        text = text.replace(
            "</Types>",
            '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/></Types>',
        )
    for i in range(1, 20):
        slide_part = f"/ppt/slides/slide{i}.xml"
        note_part = f"/ppt/notesSlides/notesSlide{i}.xml"
        if slide_part not in text:
            text = text.replace(
                "</Types>",
                f'<Override PartName="{slide_part}" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>',
            )
        if note_part not in text:
            text = text.replace(
                "</Types>",
                f'<Override PartName="{note_part}" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/></Types>',
            )
    parts[name] = text.encode("utf-8")


def validate_basic(parts: dict[str, bytes]) -> None:
    missing: list[str] = []
    for i in range(1, 20):
        for prefix in ("ppt/slides/slide", "ppt/notesSlides/notesSlide"):
            part = f"{prefix}{i}.xml"
            if part not in parts:
                missing.append(part)
    if missing:
        raise RuntimeError("missing required parts: " + ", ".join(missing))

    rel_missing: list[str] = []
    for name, data in parts.items():
        if not name.endswith(".rels"):
            continue
        text = data.decode("utf-8", errors="ignore")
        if "/_rels/" in name:
            source_dir = name.split("/_rels/", 1)[0]
        elif name.startswith("_rels/"):
            source_dir = ""
        else:
            source_dir = Path(name).parent.as_posix()
        for rel_tag in re.findall(r"<Relationship\b[^>]+>", text):
            if 'TargetMode="External"' in rel_tag:
                continue
            target_match = re.search(r'Target="([^"]+)"', rel_tag)
            if not target_match:
                continue
            target = target_match.group(1)
            if "://" in target or target.startswith("/"):
                continue
            resolved = posixpath.normpath(posixpath.join(source_dir, target))
            if resolved not in parts:
                rel_missing.append(f"{name} -> {target}")
    if rel_missing:
        raise RuntimeError("unresolved relationship targets: " + "; ".join(rel_missing[:20]))


def merge(manual: Path, current: Path, output: Path) -> None:
    manual_parts = read_zip(manual)
    parts = read_zip(current)

    # Copy all manual media under unique names so manual slide rels can point to
    # the exact assets from the recovered manual deck without colliding with the
    # regenerated deck's media names.
    for name, data in manual_parts.items():
        if name.startswith("ppt/media/") and not name.endswith("/"):
            parts[media_rename_for_manual_name(name)] = data
        if name.startswith("ppt/notesMasters/"):
            parts[name] = data
        if name == "ppt/theme/theme2.xml":
            parts[name] = data

    # Keep requested regenerated pages: 5, 11, 17, 18.
    # Bring back manual pages for all other narrative positions.
    mapping = {
        1: 1,
        2: 2,
        3: 3,
        4: 4,
        6: 6,
        7: 7,
        8: 8,
        9: 9,
        10: 10,
        12: 11,
        13: 12,
        14: 13,
        15: 14,
        16: 15,
        19: 18,
    }
    for dst, src in mapping.items():
        copy_slide(parts, manual_parts, src, dst, manual=True)

    ensure_notes_master_relationship(parts)
    patch_content_types(parts)
    validate_basic(parts)

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pptx", dir=str(output.parent)) as tmp:
        tmp_path = Path(tmp.name)
    try:
        write_zip(tmp_path, parts)
        shutil.move(str(tmp_path), output)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manual", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    merge(args.manual, args.current, args.output)
    print(f"merged pptx written: {args.output}")


if __name__ == "__main__":
    main()
