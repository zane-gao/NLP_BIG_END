#!/usr/bin/env python3
"""Local Web UI for blind human audit labeling."""

from __future__ import annotations

import argparse
import csv
import html
import json
import mimetypes
import os
import re
import tempfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, unquote, urlparse


DEFAULT_CSV = Path("docs/human_audit/subset12_20260614/human_audit_blind.csv")
CASE_ID_RE = re.compile(r"^T\d{2}$")
VALID_LABELS = {"", "true", "false"}
RUBRIC_REL = Path("docs/human_audit/rubric.md")
LAYER_RUBRIC = {
    "object": [
        "关键对象类别和数量要能在候选图中识别。",
        "缺少关键节点、边、门、区域、坐标轴或几何元素时标 false。",
        "对象只在代码里出现但渲染不可见，也按证据不足标 false。",
    ],
    "relation": [
        "检查连接、包含、相邻、父子、流向、状态转移或依赖关系。",
        "连错对象、漏连关键边、方向反了或层级错了时标 false。",
        "关系只由文字暗示、图形结构没有体现时标 false。",
    ],
    "geometry": [
        "检查主要布局、相对位置、层次、对齐、角度和坐标趋势。",
        "上下/左右/内外关系错误，或关键结构不可辨认时标 false。",
        "轻微比例偏差可接受，但不能破坏读图语义。",
    ],
    "style": [
        "检查颜色、线型、箭头、填充、粗细、虚实、标记和高亮。",
        "样式差异改变类别区分或图形语义时标 false。",
        "目标明确要求的样式编码缺失时标 false。",
    ],
    "text": [
        "检查关键标签、公式、状态名、轴标题、图例项和节点文字。",
        "文本内容、变量、上下标、方向标签或类别名错误时标 false。",
        "文字重叠、裁切或过小导致不可读时标 false。",
    ],
}
GENERAL_RUBRIC = [
    "编译通过不等于约束满足。",
    "没有明确证据支持该约束时标 false。",
    "部分满足但缺失会改变语义、布局关系或可读性时标 false。",
]


def project_root_from_script() -> Path:
    return Path(__file__).resolve().parents[1]


def read_rows(csv_path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])
    return rows, fieldnames


def write_rows_atomic(csv_path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        newline="",
        encoding="utf-8",
        dir=csv_path.parent,
        delete=False,
        prefix=f".{csv_path.name}.",
        suffix=".tmp",
    ) as handle:
        tmp_path = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp_path, csv_path)


def write_jsonl_shadow(csv_path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> Path:
    jsonl_path = csv_path.with_suffix(".jsonl")
    lines = []
    for row in rows:
        lines.append(json.dumps({field: row.get(field, "") for field in fieldnames}, ensure_ascii=False))
    jsonl_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return jsonl_path


def norm_label(value: str) -> str:
    normalized = value.strip().lower()
    if normalized not in VALID_LABELS:
        raise ValueError("human_satisfied must be true, false, or empty")
    return normalized


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def safe_project_path(project_root: Path, rel_path: str) -> Path:
    decoded = unquote(rel_path)
    candidate = (project_root / decoded).resolve()
    if not is_relative_to(candidate, project_root):
        raise ValueError("requested path escapes project root")
    if not candidate.is_file():
        raise FileNotFoundError(decoded)
    return candidate


def rel_to_root(path: Path, project_root: Path) -> str:
    return path.resolve().relative_to(project_root.resolve()).as_posix()


def find_target_image(project_root: Path, case_id: str) -> Path | None:
    if not CASE_ID_RE.match(case_id):
        return None
    matches = sorted((project_root / "benchmark" / "targets").glob(f"{case_id}_*.png"))
    return matches[0] if matches else None


def find_run_dir(project_root: Path, row: dict[str, str]) -> Path | None:
    run_id = row.get("run_id", "")
    method = row.get("method", "")
    case_id = row.get("case_id", "")
    if not run_id or not method or not CASE_ID_RE.match(case_id):
        return None
    candidate = (project_root / "runs" / run_id / method / case_id).resolve()
    if is_relative_to(candidate, project_root) and candidate.is_dir():
        return candidate
    return None


def run_artifacts(project_root: Path, row: dict[str, str]) -> dict[str, Any]:
    run_dir = find_run_dir(project_root, row)
    target = find_target_image(project_root, row.get("case_id", ""))
    images: list[Path] = []
    tex_files: list[Path] = []
    logs: list[Path] = []
    result_json: Path | None = None

    if run_dir:
        images = sorted(run_dir.glob("candidate_iter_*.png"))
        tex_files = sorted(run_dir.glob("candidate*.tex"))
        logs = sorted(run_dir.glob("*.log"))
        result = run_dir / "result.json"
        result_json = result if result.is_file() else None

    return {
        "target": target,
        "images": images,
        "tex_files": tex_files,
        "logs": logs,
        "result_json": result_json,
    }


def label_progress(rows: list[dict[str, str]]) -> tuple[int, int, int]:
    labeled = sum(1 for row in rows if row.get("human_satisfied", "").strip().lower() in {"true", "false"})
    true_count = sum(1 for row in rows if row.get("human_satisfied", "").strip().lower() == "true")
    false_count = sum(1 for row in rows if row.get("human_satisfied", "").strip().lower() == "false")
    return labeled, true_count, false_count


def first_unlabeled_index(rows: list[dict[str, str]]) -> int:
    for idx, row in enumerate(rows):
        if row.get("human_satisfied", "").strip().lower() not in {"true", "false"}:
            return idx
    return 0


def next_unlabeled_index(rows: list[dict[str, str]], start: int) -> int:
    if not rows:
        return 0
    total = len(rows)
    for offset in range(1, total + 1):
        idx = (start + offset) % total
        if rows[idx].get("human_satisfied", "").strip().lower() not in {"true", "false"}:
            return idx
    return min(start, total - 1)


def e(value: Any) -> str:
    return html.escape(str(value), quote=True)


def css() -> str:
    return """
    :root { color-scheme: light; --ink:#18212f; --muted:#607086; --line:#d9e1ea; --panel:#f6f8fb; --blue:#1f5fbf; }
    * { box-sizing: border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,"PingFang SC",sans-serif; color:var(--ink); background:#fff; }
    header { position:sticky; top:0; z-index:5; padding:14px 24px; border-bottom:1px solid var(--line); background:#fffffff2; backdrop-filter:blur(8px); }
    main { max-width:1220px; margin:0 auto; padding:20px 24px 44px; }
    a { color:var(--blue); text-decoration:none; }
    a:hover { text-decoration:underline; }
    .topbar { display:flex; align-items:center; justify-content:space-between; gap:16px; }
    .title { font-size:18px; font-weight:700; }
    .muted { color:var(--muted); }
    .grid { display:grid; grid-template-columns: minmax(0,1fr) 360px; gap:18px; align-items:start; }
    .section { border:1px solid var(--line); border-radius:8px; padding:16px; background:#fff; margin-bottom:16px; }
    .section h2 { font-size:15px; margin:0 0 12px; }
    .meta { display:grid; grid-template-columns:130px 1fr; gap:7px 12px; font-size:13px; }
    .pill { display:inline-block; padding:3px 8px; border-radius:999px; background:var(--panel); border:1px solid var(--line); font-size:12px; color:#334155; }
    .ok { color:#0f766e; font-weight:700; }
    .bad { color:#b42318; font-weight:700; }
    .constraint { font-size:18px; line-height:1.55; padding:14px; background:var(--panel); border:1px solid var(--line); border-radius:8px; }
    pre { white-space:pre-wrap; overflow:auto; max-height:360px; margin:0; padding:12px; background:#0f172a; color:#e5edf7; border-radius:8px; font-size:12px; line-height:1.45; }
    .images { display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:12px; }
    figure { margin:0; border:1px solid var(--line); border-radius:8px; overflow:hidden; background:#fff; }
    figcaption { padding:8px 10px; color:var(--muted); font-size:12px; border-bottom:1px solid var(--line); }
    figure img { display:block; width:100%; max-height:420px; object-fit:contain; background:#fff; }
    .nav { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
    button, .button { border:1px solid #174ea6; background:var(--blue); color:#fff; border-radius:6px; padding:9px 12px; font-size:14px; cursor:pointer; display:inline-block; }
    .button.secondary, button.secondary { background:#fff; color:var(--blue); }
    .button.warn { border-color:#b42318; color:#b42318; background:#fff; }
    textarea { width:100%; min-height:96px; padding:10px; border:1px solid var(--line); border-radius:6px; font:14px/1.4 inherit; resize:vertical; }
    .choice { display:flex; gap:10px; margin:10px 0 14px; }
    .choice label { flex:1; border:1px solid var(--line); border-radius:8px; padding:12px; cursor:pointer; }
    .choice input { margin-right:8px; }
    .sample-list { display:grid; grid-template-columns:repeat(auto-fill, minmax(54px, 1fr)); gap:6px; }
    .sample-list a { border:1px solid var(--line); border-radius:6px; padding:6px; text-align:center; color:var(--ink); font-size:12px; }
    .sample-list .current { border-color:var(--blue); box-shadow:0 0 0 1px var(--blue) inset; }
    .sample-list .done-true { background:#e6f4ef; }
    .sample-list .done-false { background:#fdebea; }
    .files { display:flex; flex-wrap:wrap; gap:8px; }
    .files a { border:1px solid var(--line); border-radius:6px; padding:5px 8px; font-size:12px; }
    .flash { margin:0 0 16px; padding:10px 12px; border-radius:8px; border:1px solid #b7e4cc; background:#edfdf3; color:#136c3b; }
    .kbd { display:inline-block; min-width:22px; padding:2px 6px; border:1px solid var(--line); border-bottom-width:2px; border-radius:5px; background:var(--panel); color:#334155; font-size:12px; text-align:center; }
    .rubric-list { margin:0; padding-left:18px; color:#334155; font-size:13px; line-height:1.45; }
    .rubric-list li { margin:0 0 6px; }
    @media (max-width: 920px) { .grid { grid-template-columns:1fr; } .images { grid-template-columns:1fr; } header { position:static; } }
    """


def page(title: str, body: str) -> bytes:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <style>{css()}</style>
</head>
<body>{body}</body>
</html>
""".encode("utf-8")


def asset_href(project_root: Path, path: Path) -> str:
    rel = quote(rel_to_root(path, project_root))
    return f"/asset?path={rel}"


def artifact_links(project_root: Path, paths: list[Path], empty: str) -> str:
    if not paths:
        return f'<span class="muted">{e(empty)}</span>'
    return '<div class="files">' + "".join(
        f'<a href="{asset_href(project_root, path)}" target="_blank">{e(path.name)}</a>' for path in paths
    ) + "</div>"


def render_rubric(project_root: Path, row: dict[str, str]) -> str:
    layer = row.get("layer", "").strip().lower()
    items = GENERAL_RUBRIC + LAYER_RUBRIC.get(layer, [])
    if row.get("constraint_kind", "").strip().lower() == "unchanged":
        items.append("这是 unchanged 约束：只判断旧不变量是否仍被保留。")
    rubric_path = project_root / RUBRIC_REL
    link = ""
    if rubric_path.is_file():
        link = f'<p><a href="{asset_href(project_root, rubric_path)}" target="_blank">打开完整 rubric</a></p>'
    return (
        f"<p><span class=\"pill\">{e(layer or 'unknown')}</span> <span class=\"pill\">{e(row.get('constraint_kind', ''))}</span></p>"
        f"<ul class=\"rubric-list\">{''.join(f'<li>{e(item)}</li>' for item in items)}</ul>"
        f"{link}"
    )


def render_index(project_root: Path, csv_path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> bytes:
    del fieldnames
    labeled, true_count, false_count = label_progress(rows)
    first = first_unlabeled_index(rows)
    items = []
    for idx, row in enumerate(rows):
        label = row.get("human_satisfied", "").strip().lower()
        klass = "done-true" if label == "true" else "done-false" if label == "false" else ""
        items.append(
            f'<a class="{klass}" href="/sample/{idx + 1}">{idx + 1}<br>{e(row.get("case_id", ""))}</a>'
        )
    body = f"""
<header>
  <div class="topbar">
    <div><div class="title">TikZ 约束盲审标注</div><div class="muted">{e(csv_path)}</div></div>
    <div class="nav">
      <a class="button" href="/sample/{first + 1}">继续未标注</a>
      <a class="button secondary" href="/unlabeled">跳到未标注</a>
    </div>
  </div>
</header>
<main>
  <section class="section">
    <h2>进度</h2>
    <p>已标注 <b>{labeled}</b> / {len(rows)}，true={true_count}，false={false_count}。</p>
    <p class="muted">保存会直接写回盲标 CSV，并同步同名 JSONL。完成后运行 finalize 脚本生成一致性分析。</p>
    <p><span class="kbd">T</span> 满足，<span class="kbd">F</span> 不满足，<span class="kbd">S</span> 保存并跳到下一个未标注，<span class="kbd">J</span>/<span class="kbd">K</span> 下一条/上一条。</p>
  </section>
  <section class="section">
    <h2>样本列表</h2>
    <div class="sample-list">{''.join(items)}</div>
  </section>
</main>
"""
    return page("Human Audit", body)


def render_sample(
    project_root: Path,
    csv_path: Path,
    rows: list[dict[str, str]],
    index: int,
    flash: str = "",
) -> bytes:
    if not rows:
        return page("Human Audit", "<main><p>CSV 中没有样本。</p></main>")
    index = max(0, min(index, len(rows) - 1))
    row = rows[index]
    labeled, true_count, false_count = label_progress(rows)
    artifacts = run_artifacts(project_root, row)
    label = row.get("human_satisfied", "").strip().lower()
    prev_idx = max(0, index - 1)
    next_idx = min(len(rows) - 1, index + 1)
    next_unlabeled_idx = next_unlabeled_index(rows, index)
    target = artifacts["target"]
    candidate_images = artifacts["images"]
    image_blocks = []
    if target:
        image_blocks.append(
            f'<figure><figcaption>目标图：{e(target.name)}</figcaption><img src="{asset_href(project_root, target)}" alt="target"></figure>'
        )
    else:
        image_blocks.append('<figure><figcaption>目标图</figcaption><div class="muted" style="padding:20px">未找到目标图</div></figure>')
    if candidate_images:
        image_blocks.append(
            f'<figure><figcaption>候选渲染：{e(candidate_images[-1].name)}</figcaption><img src="{asset_href(project_root, candidate_images[-1])}" alt="candidate"></figure>'
        )
    else:
        image_blocks.append('<figure><figcaption>候选渲染</figcaption><div class="muted" style="padding:20px">未找到渲染图</div></figure>')

    result_link = ""
    if artifacts["result_json"]:
        result_link = f'<a href="{asset_href(project_root, artifacts["result_json"])}" target="_blank">result.json</a>'

    flash_html = f'<div class="flash">{e(flash)}</div>' if flash else ""
    checked_true = "checked" if label == "true" else ""
    checked_false = "checked" if label == "false" else ""
    checked_empty = "checked" if label == "" else ""
    body = f"""
<header>
  <div class="topbar">
    <div><div class="title">TikZ 约束盲审标注</div><div class="muted">{e(csv_path)}</div></div>
    <div class="nav">
      <a class="button secondary" href="/">总览</a>
      <a class="button secondary" href="/unlabeled?after={index}">未标注</a>
      <a class="button secondary" href="/sample/{prev_idx + 1}">上一条</a>
      <a class="button secondary" href="/sample/{next_idx + 1}">下一条</a>
    </div>
  </div>
</header>
<main>
  {flash_html}
  <div class="grid">
    <div>
      <section class="section">
        <h2>样本 {index + 1} / {len(rows)}</h2>
        <div class="meta">
          <div class="muted">sample_id</div><div>{e(row.get("sample_id", ""))}</div>
          <div class="muted">run/method</div><div>{e(row.get("run_id", ""))} / <span class="pill">{e(row.get("method", ""))}</span></div>
          <div class="muted">case</div><div>{e(row.get("case_id", ""))} · {e(row.get("case_title", ""))}</div>
          <div class="muted">constraint</div><div>{e(row.get("constraint_id", ""))} · {e(row.get("constraint_kind", ""))} · {e(row.get("layer", ""))}</div>
          <div class="muted">compile/render</div><div>{format_bool(row.get("compile_pass", ""))} / {format_bool(row.get("render_pass", ""))}</div>
          <div class="muted">artifact</div><div>{result_link or '<span class="muted">无 result.json</span>'}</div>
        </div>
      </section>
      <section class="section">
        <h2>待判断约束</h2>
        <div class="constraint">{e(row.get("constraint_description", ""))}</div>
      </section>
      <section class="section">
        <h2>图像对照</h2>
        <div class="images">{''.join(image_blocks)}</div>
      </section>
      <section class="section">
        <h2>候选代码摘录</h2>
        <pre>{e(row.get("candidate_tex_excerpt", ""))}</pre>
      </section>
      <section class="section">
        <h2>完整文件</h2>
        <p class="muted">需要时打开完整 TeX、日志或其它 artifact 辅助判断。</p>
        <p>{artifact_links(project_root, artifacts["tex_files"], "未找到 TeX 文件")}</p>
        <p>{artifact_links(project_root, artifacts["logs"], "未找到日志文件")}</p>
      </section>
    </div>
    <aside>
      <section class="section">
        <h2>标注</h2>
        <form id="audit-form" method="post" action="/save">
          <input type="hidden" name="index" value="{index}">
          <input type="hidden" name="sample_id" value="{e(row.get("sample_id", ""))}">
          <div class="choice">
            <label><input id="label-true" type="radio" name="human_satisfied" value="true" {checked_true}>满足 true</label>
            <label><input id="label-false" type="radio" name="human_satisfied" value="false" {checked_false}>不满足 false</label>
          </div>
          <label class="muted"><input id="label-empty" type="radio" name="human_satisfied" value="" {checked_empty}> 暂不判断/清空标签</label>
          <p><textarea name="human_notes" placeholder="可选：一句判断理由">{e(row.get("human_notes", ""))}</textarea></p>
          <div class="nav">
            <button type="submit" name="go" value="next_unlabeled">保存并未标注</button>
            <button class="secondary" type="submit" name="go" value="next">保存并下一条</button>
            <button class="secondary" type="submit" name="go" value="stay">只保存</button>
          </div>
        </form>
      </section>
      <section class="section">
        <h2>判定 Rubric</h2>
        {render_rubric(project_root, row)}
      </section>
      <section class="section">
        <h2>快捷键</h2>
        <p><span class="kbd">T</span> 标为 true，<span class="kbd">F</span> 标为 false。</p>
        <p><span class="kbd">S</span> 保存并跳到下一个未标注，<span class="kbd">J</span> 下一条，<span class="kbd">K</span> 上一条。</p>
        <p class="muted">输入备注时快捷键自动暂停。</p>
      </section>
      <section class="section">
        <h2>进度</h2>
        <p>已标注 <b>{labeled}</b> / {len(rows)}</p>
        <p>true={true_count}，false={false_count}</p>
        <p>下一个未标注：<a href="/sample/{next_unlabeled_idx + 1}">#{next_unlabeled_idx + 1}</a></p>
        <div class="sample-list">{render_compact_sample_nav(rows, index)}</div>
      </section>
      <section class="section">
        <h2>完成后命令</h2>
        <pre>~/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py \\
  --audit-dir docs/human_audit/subset12_20260614 \\
  --require-complete

~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py \\
  --require-complete</pre>
      </section>
    </aside>
  </div>
</main>
<script>
(() => {{
  const form = document.getElementById('audit-form');
  const trueRadio = document.getElementById('label-true');
  const falseRadio = document.getElementById('label-false');
  const submitWith = (go) => {{
    const button = document.createElement('button');
    button.type = 'submit';
    button.name = 'go';
    button.value = go;
    button.hidden = true;
    form.appendChild(button);
    button.click();
  }};
  document.addEventListener('keydown', (event) => {{
    const tag = (event.target && event.target.tagName || '').toLowerCase();
    if (tag === 'textarea' || tag === 'input') return;
    if (event.key === 't' || event.key === 'T') {{
      trueRadio.checked = true;
      event.preventDefault();
    }} else if (event.key === 'f' || event.key === 'F') {{
      falseRadio.checked = true;
      event.preventDefault();
    }} else if (event.key === 's' || event.key === 'S') {{
      event.preventDefault();
      submitWith('next_unlabeled');
    }} else if (event.key === 'j' || event.key === 'J' || event.key === 'ArrowRight') {{
      window.location.href = '/sample/{next_idx + 1}';
      event.preventDefault();
    }} else if (event.key === 'k' || event.key === 'K' || event.key === 'ArrowLeft') {{
      window.location.href = '/sample/{prev_idx + 1}';
      event.preventDefault();
    }}
  }});
}})();
</script>
"""
    return page(f"Human Audit {index + 1}", body)


def render_compact_sample_nav(rows: list[dict[str, str]], current: int) -> str:
    items = []
    for idx, row in enumerate(rows):
        label = row.get("human_satisfied", "").strip().lower()
        classes = []
        if idx == current:
            classes.append("current")
        if label == "true":
            classes.append("done-true")
        elif label == "false":
            classes.append("done-false")
        items.append(f'<a class="{" ".join(classes)}" href="/sample/{idx + 1}">{idx + 1}</a>')
    return "".join(items)


def format_bool(value: str) -> str:
    if str(value).strip().lower() == "true":
        return '<span class="ok">True</span>'
    if str(value).strip().lower() == "false":
        return '<span class="bad">False</span>'
    return f'<span class="muted">{e(value)}</span>'


class HumanAuditHandler(BaseHTTPRequestHandler):
    server: "HumanAuditServer"

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"{self.address_string()} - {fmt % args}")

    def send_html(self, content: bytes, status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_text(self, text: str, status: HTTPStatus = HTTPStatus.OK) -> None:
        payload = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def redirect(self, location: str) -> None:
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", location)
        self.end_headers()

    def load(self) -> tuple[list[dict[str, str]], list[str]]:
        return read_rows(self.server.csv_path)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                rows, fieldnames = self.load()
                self.send_html(render_index(self.server.project_root, self.server.csv_path, rows, fieldnames))
                return
            if parsed.path == "/unlabeled":
                rows, _ = self.load()
                query = parse_qs(parsed.query)
                after = int(query.get("after", ["-1"])[0])
                self.redirect(f"/sample/{next_unlabeled_index(rows, after) + 1}")
                return
            if parsed.path.startswith("/sample/"):
                sample_no = int(parsed.path.rstrip("/").split("/")[-1])
                rows, _ = self.load()
                query = parse_qs(parsed.query)
                flash = query.get("flash", [""])[0]
                self.send_html(render_sample(self.server.project_root, self.server.csv_path, rows, sample_no - 1, flash))
                return
            if parsed.path == "/asset":
                query = parse_qs(parsed.query)
                rel_path = query.get("path", [""])[0]
                self.serve_asset(rel_path)
                return
            if parsed.path == "/healthz":
                self.send_text("ok\n")
                return
        except Exception as exc:  # noqa: BLE001
            self.send_html(page("Error", f"<main><pre>{e(type(exc).__name__)}: {e(exc)}</pre></main>"), HTTPStatus.BAD_REQUEST)
            return
        self.send_text("Not found\n", HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/save":
            self.send_text("Not found\n", HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        form = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
        try:
            index = int(form.get("index", ["0"])[0])
            sample_id = form.get("sample_id", [""])[0]
            label = norm_label(form.get("human_satisfied", [""])[0])
            notes = form.get("human_notes", [""])[0].strip()
            go = form.get("go", ["next"])[0]

            rows, fieldnames = self.load()
            if index < 0 or index >= len(rows):
                raise IndexError("sample index out of range")
            if rows[index].get("sample_id") != sample_id:
                raise ValueError("sample_id mismatch; reload the page and retry")
            if "human_satisfied" not in fieldnames or "human_notes" not in fieldnames:
                raise ValueError("CSV must include human_satisfied and human_notes fields")

            rows[index]["human_satisfied"] = label
            rows[index]["human_notes"] = notes
            write_rows_atomic(self.server.csv_path, rows, fieldnames)
            if self.server.sync_jsonl:
                write_jsonl_shadow(self.server.csv_path, rows, fieldnames)

            if go == "next":
                next_index = min(len(rows) - 1, index + 1)
            elif go == "next_unlabeled":
                next_index = next_unlabeled_index(rows, index)
            else:
                next_index = index
            self.redirect(f"/sample/{next_index + 1}?flash={quote('已保存')}")
        except Exception as exc:  # noqa: BLE001
            self.send_html(page("Save Error", f"<main><pre>{e(type(exc).__name__)}: {e(exc)}</pre></main>"), HTTPStatus.BAD_REQUEST)

    def serve_asset(self, rel_path: str) -> None:
        try:
            path = safe_project_path(self.server.project_root, rel_path)
        except FileNotFoundError:
            self.send_text("File not found\n", HTTPStatus.NOT_FOUND)
            return
        except ValueError as exc:
            self.send_text(str(exc) + "\n", HTTPStatus.FORBIDDEN)
            return
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class HumanAuditServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], handler: type[BaseHTTPRequestHandler], project_root: Path, csv_path: Path, sync_jsonl: bool) -> None:
        super().__init__(server_address, handler)
        self.project_root = project_root
        self.csv_path = csv_path
        self.sync_jsonl = sync_jsonl


def resolve_csv(project_root: Path, csv_arg: Path) -> Path:
    csv_path = csv_arg if csv_arg.is_absolute() else project_root / csv_arg
    return csv_path.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve a local blind human-audit labeling UI.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Blind audit CSV path.")
    parser.add_argument("--project-root", type=Path, default=project_root_from_script(), help="BIG_END project root.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host.")
    parser.add_argument("--port", type=int, default=8765, help="Bind port.")
    parser.add_argument("--no-jsonl-sync", action="store_true", help="Do not update the sibling JSONL shadow file on save.")
    args = parser.parse_args()

    project_root = args.project_root.resolve()
    csv_path = resolve_csv(project_root, args.csv)
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)
    if not is_relative_to(csv_path, project_root) and csv_path.parent != Path(tempfile.gettempdir()).resolve():
        print(f"Warning: CSV is outside project root: {csv_path}")

    rows, _ = read_rows(csv_path)
    labeled, _, _ = label_progress(rows)
    server = HumanAuditServer((args.host, args.port), HumanAuditHandler, project_root, csv_path, not args.no_jsonl_sync)
    url = f"http://{args.host}:{args.port}/"
    print(json.dumps({"url": url, "csv": str(csv_path), "rows": len(rows), "labeled": labeled}, ensure_ascii=False))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
