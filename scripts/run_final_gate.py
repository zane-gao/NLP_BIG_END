#!/usr/bin/env python3
"""Run the final project gate checks and write a consolidated report."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_OUTPUT_JSON = Path("docs/final_gate_report.json")
DEFAULT_OUTPUT_MD = Path("docs/final_gate_report.md")


@dataclass
class GateResult:
    name: str
    status: str
    returncode: int
    command: str
    stdout: str
    stderr: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "returncode": self.returncode,
            "command": self.command,
            "stdout": self.stdout.strip(),
            "stderr": self.stderr.strip(),
        }


def run_cmd(name: str, cmd: list[str], cwd: Path, expected_codes: set[int] | None = None) -> GateResult:
    expected = expected_codes or {0}
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)
    status = "pass" if proc.returncode in expected else "fail"
    return GateResult(
        name=name,
        status=status,
        returncode=proc.returncode,
        command=" ".join(cmd),
        stdout=proc.stdout,
        stderr=proc.stderr,
    )


def check_ui(url: str) -> GateResult:
    try:
        health = urllib.request.urlopen(f"{url.rstrip('/')}/healthz", timeout=5).read().decode("utf-8")
        sample = urllib.request.urlopen(f"{url.rstrip('/')}/sample/1", timeout=5).read().decode("utf-8")
        ok = health == "ok\n" and "判定 Rubric" in sample and "finalize_human_audit.py" in sample
        stdout = json.dumps({"health": health.strip(), "sample_bytes": len(sample), "rubric": "判定 Rubric" in sample}, ensure_ascii=False)
        return GateResult("ui.health", "pass" if ok else "fail", 0 if ok else 1, f"GET {url}", stdout, "")
    except (OSError, urllib.error.URLError) as exc:
        return GateResult("ui.health", "fail", 1, f"GET {url}", "", f"{type(exc).__name__}: {exc}")


def markdown_report(results: list[GateResult], status: str) -> str:
    lines = [
        "# Final Gate Report",
        "",
        f"Overall status: **{status}**",
        "",
        "| Gate | Status | Return Code | Command |",
        "|---|---|---:|---|",
    ]
    for item in results:
        lines.append(f"| `{item.name}` | {item.status} | {item.returncode} | `{item.command}` |")
    lines.append("")
    lines.append("## Details")
    lines.append("")
    for item in results:
        lines.extend([f"### {item.name}", "", f"- status: `{item.status}`", f"- returncode: `{item.returncode}`", ""])
        if item.stdout.strip():
            lines.extend(["stdout:", "", "```text", item.stdout.strip()[-4000:], "```", ""])
        if item.stderr.strip():
            lines.extend(["stderr:", "", "```text", item.stderr.strip()[-4000:], "```", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run final BIG_END gate checks.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--ui-url", default="http://127.0.0.1:8765")
    parser.add_argument("--output-json", type=Path, default=DEFAULT_OUTPUT_JSON)
    parser.add_argument("--output-md", type=Path, default=DEFAULT_OUTPUT_MD)
    parser.add_argument("--require-complete", action="store_true", help="Exit non-zero if any gate fails.")
    args = parser.parse_args()

    root = args.root.resolve()
    py = args.python
    gates = [
        run_cmd("python.compile", [py, "-m", "py_compile", *[str(path) for path in sorted((root / "harness").glob("*.py"))], *[str(path) for path in sorted((root / "scripts").glob("*.py"))]], root),
        run_cmd("human.progress", [py, "scripts/check_human_audit_progress.py", "--audit-dir", "docs/human_audit/subset12_20260614", "--require-complete"], root),
        run_cmd("human.finalize", [py, "scripts/finalize_human_audit.py", "--audit-dir", "docs/human_audit/subset12_20260614", "--require-complete"], root),
        run_cmd("deliverables.audit", [py, "scripts/audit_final_deliverables.py", "--require-complete"], root),
        check_ui(args.ui_url),
    ]
    status = "complete" if all(item.status == "pass" for item in gates) else "incomplete"
    report = {
        "status": status,
        "summary": {
            "checks": len(gates),
            "passed": sum(1 for item in gates if item.status == "pass"),
            "failed": sum(1 for item in gates if item.status == "fail"),
        },
        "gates": [item.as_dict() for item in gates],
    }
    output_json = args.output_json if args.output_json.is_absolute() else root / args.output_json
    output_md = args.output_md if args.output_md.is_absolute() else root / args.output_md
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_md.write_text(markdown_report(gates, status), encoding="utf-8")
    print(json.dumps(report["summary"] | {"status": status}, ensure_ascii=False, indent=2))
    if args.require_complete and status != "complete":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
