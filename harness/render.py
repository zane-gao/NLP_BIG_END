"""Compile TikZ candidates and collect logs."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class CompileResult:
    compile_pass: bool
    returncode: int
    pdf_path: Path | None
    log_path: Path

    def to_dict(self) -> dict:
        return {
            "compile_pass": self.compile_pass,
            "returncode": self.returncode,
            "pdf_path": None if self.pdf_path is None else str(self.pdf_path),
            "log_path": str(self.log_path),
        }


@dataclass(frozen=True)
class RenderResult:
    render_pass: bool
    png_path: Path | None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "render_pass": self.render_pass,
            "png_path": None if self.png_path is None else str(self.png_path),
            "error": self.error,
        }


def compile_latex(tex_path: Path, timeout: int = 60) -> CompileResult:
    """Compile a standalone LaTeX/TikZ file with xelatex."""

    workdir = tex_path.parent
    log_path = tex_path.with_suffix(".compile.log")
    command = [
        "xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        tex_path.name,
    ]
    completed = subprocess.run(
        command,
        cwd=workdir,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout,
        check=False,
    )
    log_path.write_text(completed.stdout, encoding="utf-8", errors="replace")
    pdf_path = tex_path.with_suffix(".pdf")
    return CompileResult(
        compile_pass=completed.returncode == 0 and pdf_path.exists(),
        returncode=completed.returncode,
        pdf_path=pdf_path if pdf_path.exists() else None,
        log_path=log_path,
    )


def render_pdf_to_png(pdf_path: Path, scale: float = 2.0) -> RenderResult:
    """Render the first PDF page to PNG for visual metrics.

    PyMuPDF is imported lazily so the benchmark runner can still perform
    compile-only checks in minimal Python environments.
    """

    png_path = pdf_path.with_suffix(".png")
    try:
        import fitz  # type: ignore
    except ImportError as exc:
        return RenderResult(False, None, f"missing optional dependency PyMuPDF: {exc}")
    try:
        document = fitz.open(pdf_path)
        page = document[0]
        pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        pixmap.save(png_path)
        document.close()
        return RenderResult(True, png_path)
    except Exception as exc:  # noqa: BLE001 - keep failed artifacts inspectable.
        return RenderResult(False, None, f"render failed: {exc}")
