#!/usr/bin/env python3
"""通过 Polo/OpenAI-compatible 图片接口生成 PPT 位图资产。"""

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


DEFAULT_PROMPTS = Path("slides/big_end_final_ppt_ppt169_20260614/images/image_prompts.json")
DEFAULT_OUTPUT_DIR = Path("slides/big_end_final_ppt_ppt169_20260614/images")


def image_endpoint(base_url: str, api_path: str) -> str:
    return f"{base_url.rstrip('/')}/{api_path.lstrip('/')}"


def pick_size(item: dict[str, Any], fallback: str) -> str:
    """按 PPT 画幅选择 PoloAPI 支持的确定尺寸，避免显式传入 auto。"""

    if fallback:
        return fallback
    aspect_ratio = str(item.get("aspect_ratio", "")).strip()
    image_size = str(item.get("image_size", "")).lower()
    if aspect_ratio == "16:9" and "2k" in image_size:
        return "2048x1152"
    if aspect_ratio == "16:9":
        return "1536x1024"
    if aspect_ratio == "9:16":
        return "1024x1536"
    return "1024x1024"


def load_items(prompt_json: Path, only: set[str], limit: int | None) -> list[dict[str, Any]]:
    data = json.loads(prompt_json.read_text(encoding="utf-8"))
    items = data.get("items", [])
    if only:
        items = [item for item in items if item.get("filename") in only]
    if limit is not None:
        items = items[:limit]
    return items


def auth_header(api_key: str, scheme: str) -> str:
    return f"Bearer {api_key}" if scheme == "bearer" else api_key


def display_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def request_image(url: str, api_key: str, auth_scheme: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Accept": "application/json",
            "Authorization": auth_header(api_key, auth_scheme),
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"image API error {exc.code}: {error_body[:1000]}") from exc


def save_image(result: dict[str, Any], output_path: Path) -> str:
    data = result.get("data") or []
    if not data:
        raise RuntimeError("image API response has no data items")
    first = data[0]
    if first.get("b64_json"):
        output_path.write_bytes(base64.b64decode(first["b64_json"]))
        return "b64_json"
    if first.get("url"):
        with urllib.request.urlopen(first["url"], timeout=120) as response:
            output_path.write_bytes(response.read())
        return "url"
    raise RuntimeError("image API response has neither b64_json nor url")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate PPT image assets with PoloAPI image endpoint.")
    parser.add_argument("--prompt-json", type=Path, default=DEFAULT_PROMPTS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--base-url", default=os.environ.get("BIG_END_IMAGE_BASE_URL", "https://poloai.top"))
    parser.add_argument("--api-path", default=os.environ.get("BIG_END_IMAGE_API_PATH", "/v1/images/generations"))
    parser.add_argument("--api-key-env", default=os.environ.get("BIG_END_IMAGE_API_KEY_ENV", "POLO_IMAGE_API_KEY"))
    parser.add_argument("--model", default=os.environ.get("BIG_END_IMAGE_MODEL", "gpt-image-2"))
    parser.add_argument("--size", default=os.environ.get("BIG_END_IMAGE_SIZE", ""))
    parser.add_argument("--quality", default=os.environ.get("BIG_END_IMAGE_QUALITY", "high"))
    parser.add_argument("--output-format", default=os.environ.get("BIG_END_IMAGE_OUTPUT_FORMAT", "png"))
    parser.add_argument(
        "--auth-scheme",
        choices=["raw", "bearer"],
        default=os.environ.get("BIG_END_IMAGE_AUTH_SCHEME", "raw"),
        help="Polo image docs show raw Authorization; use bearer if your channel requires it.",
    )
    parser.add_argument("--only", help="comma-separated filenames from image_prompts.json")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    prompt_json = args.prompt_json.resolve()
    output_dir = args.output_dir.resolve()
    only = {item.strip() for item in (args.only or "").split(",") if item.strip()}
    items = load_items(prompt_json, only=only, limit=args.limit)
    api_key = os.environ.get(args.api_key_env) or os.environ.get("POLO_API_KEY")

    if not items:
        raise SystemExit("no image prompts selected")
    if not args.dry_run and not api_key:
        raise SystemExit(f"missing API key env: {args.api_key_env} (or POLO_API_KEY fallback)")

    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    url = image_endpoint(args.base_url, args.api_path)
    root = Path.cwd().resolve()
    for item in items:
        filename = item["filename"]
        output_path = output_dir / filename
        payload = {
            "model": args.model,
            "prompt": item["prompt"],
            "size": pick_size(item, args.size),
            "quality": args.quality,
            "output_format": args.output_format,
        }
        record = {
            "filename": filename,
            "output_path": display_path(output_path, root),
            "model": args.model,
            "base_url": args.base_url,
            "api_path": args.api_path,
            "size": payload["size"],
            "quality": args.quality,
            "output_format": args.output_format,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        if output_path.exists() and not args.overwrite:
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
        result = request_image(url, api_key=api_key or "", auth_scheme=args.auth_scheme, payload=payload)
        source = save_image(result, output_path)
        record["status"] = "generated"
        record["response_source"] = source
        record["bytes"] = output_path.stat().st_size
        records.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)

    manifest_path = output_dir / "polo_image_generation_manifest.json"
    manifest_path.write_text(json.dumps({"items": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {"status": "complete", "items": len(records), "manifest": display_path(manifest_path, root)},
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
