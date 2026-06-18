#!/usr/bin/env python3
"""Generate AI concept images for the final report via an OpenAI-compatible image API."""

from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "report" / "figures"

PROMPTS = [
    {
        "filename": "paper_main_concept.png",
        "title": "Paper main concept image",
        "size": "1024x1024",
        "prompt": (
            "Use case: scientific-educational\n"
            "Asset type: academic paper main figure, clean bitmap concept art\n"
            "Primary request: Create a serious academic conceptual figure about TikZ figure generation as a two-dimensional constraint projection task.\n"
            "Subject: On the left, a reference scientific diagram and natural-language constraints; in the middle, a structured plane with nodes, edges, regions, labels and coordinate axes; on the right, an executable TikZ program and a rendered figure. Show a visible gap between the implicit constraints and the token program, then show an external harness bridge named ConstraintWeave repairing the gap.\n"
            "Style/medium: polished Nature/NeurIPS-style scientific visual, crisp vector-like shapes rendered as bitmap, white background, precise geometry, restrained blue red green palette.\n"
            "Composition/framing: 16:9 landscape, three-stage left-to-right pipeline, with a central highlighted bridge and subtle arrows. Leave margins suitable for insertion into a LaTeX paper.\n"
            "Text: Only include these exact short labels if text is rendered clearly: 'Constraints', 'Plane structure', 'TikZ program', 'Render', 'ConstraintWeave'. Avoid any other text.\n"
            "Constraints: no cartoons, no marketing style, no blurry text, no watermark, no logos, no dark background."
        ),
    },
    {
        "filename": "projection_gap_mechanism.png",
        "title": "Constraint-to-Program Projection Gap concept image",
        "size": "1024x1024",
        "prompt": (
            "Use case: scientific-educational\n"
            "Asset type: mechanism figure for an academic paper\n"
            "Primary request: Visualize the mechanism named Constraint-to-Program Projection Gap for TikZ generation as a publication-grade academic schematic.\n"
            "Subject: A balanced square academic diagram with four large stages across the upper half: task intent and visual constraints, implicit structured bindings, executable TikZ tokens, and rendered output. Show a visible red dashed discontinuity between the second and third stage to emphasize the projection gap. In the lower half, place four compact corrective mechanisms: explicit constraint state, structural retrieval prior, compile/render feedback, and verifier plus local repair, each connected upward with thin arrows.\n"
            "Style/medium: formal scientific illustration, crisp shapes, white background, restrained blue red green purple palette, clean alignment, no decorative background, no watermark.\n"
            "Composition/framing: square canvas, spacious margins, strong publication layout, high legibility, clear hierarchy.\n"
            "Text: keep text minimal and large; if legible labels can be rendered, use only short phrases such as 'Intent', 'Bindings', 'TikZ', 'Render', and 'Gap'. Avoid paragraphs, dense annotations, and tiny captions.\n"
            "Constraints: no cartoon style, no marketing graphics, no dark background, no logo, no tiny unreadable text."
        ),
    },
]


def endpoint(base_url: str, path: str) -> str:
    return f"{base_url.rstrip('/')}/{path.lstrip('/')}"


def auth_value(key: str, scheme: str) -> str:
    return f"Bearer {key}" if scheme == "bearer" else key


def request_image(url: str, key: str, payload: dict[str, Any], scheme: str) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Accept": "application/json",
            "Authorization": auth_value(key, scheme),
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.loads(response.read().decode("utf-8"))


def save_image(result: dict[str, Any], output_path: Path) -> str:
    data = result.get("data") or []
    if not data:
        raise RuntimeError("image response has no data")
    item = data[0]
    if item.get("b64_json"):
        output_path.write_bytes(base64.b64decode(item["b64_json"]))
        return "b64_json"
    if item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=180) as response:
            output_path.write_bytes(response.read())
        return "url"
    raise RuntimeError("image response has no b64_json or url")


def load_existing_manifest(manifest_path: Path) -> dict[str, dict[str, Any]]:
    if not manifest_path.exists():
        return {}
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}
    existing: dict[str, dict[str, Any]] = {}
    for item in payload.get("items", []):
        filename = item.get("filename")
        if filename:
            existing[str(filename)] = item
    return existing


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=os.environ.get("BIG_END_IMAGE_BASE_URL", "https://yunwu.ai/v1"))
    parser.add_argument("--api-path", default=os.environ.get("BIG_END_IMAGE_API_PATH", "/images/generations"))
    parser.add_argument("--api-key-env", default=os.environ.get("BIG_END_IMAGE_API_KEY_ENV", "YUNWU_API_KEY"))
    parser.add_argument("--model", default=os.environ.get("BIG_END_IMAGE_MODEL", "gpt-image-2-all"))
    parser.add_argument("--size", default=os.environ.get("BIG_END_IMAGE_SIZE", ""))
    parser.add_argument("--quality", default=os.environ.get("BIG_END_IMAGE_QUALITY", "low"))
    parser.add_argument("--output-format", default=os.environ.get("BIG_END_IMAGE_OUTPUT_FORMAT", "png"))
    parser.add_argument("--auth-scheme", choices=["raw", "bearer", "auto"], default=os.environ.get("BIG_END_IMAGE_AUTH_SCHEME", "raw"))
    parser.add_argument("--only", help="comma-separated filenames")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    key = os.environ.get(args.api_key_env)
    if not args.dry_run and not key:
        raise SystemExit(f"missing API key env: {args.api_key_env}")
    selected = PROMPTS
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        selected = [item for item in PROMPTS if item["filename"] in wanted]
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    url = endpoint(args.base_url, args.api_path)
    records = []
    for item in selected:
        output = FIG_DIR / item["filename"]
        payload = {
            "model": args.model,
            "prompt": item["prompt"],
            "size": args.size or item["size"],
            "quality": args.quality,
            "output_format": args.output_format,
        }
        record = {
            "filename": item["filename"],
            "title": item["title"],
            "output_path": str(output.relative_to(ROOT)),
            "model": args.model,
            "base_url": args.base_url,
            "api_path": args.api_path,
            "size": payload["size"],
            "quality": args.quality,
            "output_format": args.output_format,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        if output.exists() and not args.overwrite:
            record["status"] = "skipped_exists"
            records.append(record)
            print(json.dumps(record, ensure_ascii=False), flush=True)
            continue
        if args.dry_run:
            record["status"] = "dry_run"
            record["prompt_chars"] = len(item["prompt"])
            records.append(record)
            print(json.dumps(record, ensure_ascii=False), flush=True)
            continue
        schemes = ["bearer", "raw"] if args.auth_scheme == "auto" else [args.auth_scheme]
        last_error = ""
        for scheme in schemes:
            try:
                result = request_image(url, key or "", payload, scheme)
                source = save_image(result, output)
                record["status"] = "generated"
                record["auth_scheme"] = scheme
                record["response_source"] = source
                record["bytes"] = output.stat().st_size
                last_error = ""
                break
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="replace")
                last_error = f"HTTP {exc.code}: {body[:500]}"
            except Exception as exc:  # noqa: BLE001
                last_error = f"{type(exc).__name__}: {exc}"
        if last_error:
            record["status"] = "failed"
            record["error"] = last_error
        records.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)

    manifest = FIG_DIR / "report_concept_image_manifest.json"
    merged = load_existing_manifest(manifest)
    for record in records:
        merged[record["filename"]] = record
    manifest.write_text(json.dumps({"items": list(merged.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "complete", "items": len(records), "manifest": str(manifest.relative_to(ROOT))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
