#!/usr/bin/env python3
"""Start the blind human-audit UI with a concise operator handoff."""

from __future__ import annotations

import argparse
import socket
import subprocess
import sys
from pathlib import Path

from check_human_audit_progress import read_csv, summarize


DEFAULT_AUDIT_DIR = Path("docs/human_audit/subset12_20260614")


def port_is_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Start human-audit labeling UI.")
    parser.add_argument("--audit-dir", type=Path, default=DEFAULT_AUDIT_DIR)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()

    audit_dir = args.audit_dir
    blind_csv = audit_dir / "human_audit_blind.csv"
    rows = read_csv(blind_csv)
    summary = summarize(rows)
    url = f"http://127.0.0.1:{args.port}/unlabeled"

    print("Human audit UI", flush=True)
    print(f"- blind_csv: {blind_csv}", flush=True)
    print(
        f"- progress: labeled={summary['labeled']}/{summary['total']}, "
        f"unlabeled={summary['unlabeled']}, invalid={summary['invalid']}",
        flush=True,
    )
    print(f"- open: {url}", flush=True)
    print("- shortcuts: T=true, F=false, S=save-next, J=next, K=previous", flush=True)
    print("", flush=True)

    if port_is_open(args.port):
        print(f"Port {args.port} is already in use; an audit UI may already be running.", flush=True)
        print(f"Open {url}, or restart with --port {args.port + 1}.", flush=True)
        return 0

    cmd = [
        args.python,
        str(Path(__file__).with_name("serve_human_audit.py")),
        "--csv",
        str(blind_csv),
        "--port",
        str(args.port),
    ]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
