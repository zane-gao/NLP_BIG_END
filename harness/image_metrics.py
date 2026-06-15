"""Visual similarity metrics for rendered TikZ candidates.

这些指标继承中期评测口径，用作视觉证据；最终结论仍以 CSR/RPR 和
constraint verifier 为主，避免把“像不像”误当成“约束是否满足”。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _missing_dependency(exc: ImportError) -> dict[str, Any]:
    return {
        "status": "skipped_missing_dependency",
        "error": str(exc),
        "hint": "Run in ai_net or use uv with pillow,numpy,scipy,scikit-image.",
    }


def compute_image_metrics(target_path: Path | None, candidate_path: Path | None, size: int = 512) -> dict[str, Any]:
    """Compute canvas-normalized visual metrics for a target/candidate pair."""

    if target_path is None or candidate_path is None:
        return {"status": "skipped_missing_image"}
    if not target_path.exists() or not candidate_path.exists():
        return {
            "status": "skipped_missing_image",
            "target_exists": target_path.exists(),
            "candidate_exists": candidate_path.exists(),
        }
    try:
        import numpy as np
        from PIL import Image
        from scipy.ndimage import distance_transform_edt
        from skimage.color import rgb2gray
        from skimage.feature import canny
        from skimage.metrics import structural_similarity
    except ImportError as exc:
        return _missing_dependency(exc)

    def image_to_canvas(path: Path) -> Any:
        with Image.open(path) as image:
            rgb = image.convert("RGB")
            rgb.thumbnail((size, size), Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (size, size), "white")
            offset = ((size - rgb.width) // 2, (size - rgb.height) // 2)
            canvas.paste(rgb, offset)
            return np.asarray(canvas).astype(np.float32) / 255.0

    def foreground_mask(image: Any) -> Any:
        return rgb2gray(image) < 0.985

    def mask_iou(left: Any, right: Any) -> float:
        union = np.logical_or(left, right).sum()
        if union == 0:
            return 1.0
        return float(np.logical_and(left, right).sum() / union)

    def edge_iou(left: Any, right: Any) -> float:
        left_edges = canny(rgb2gray(left), sigma=1.2)
        right_edges = canny(rgb2gray(right), sigma=1.2)
        union = np.logical_or(left_edges, right_edges).sum()
        if union == 0:
            return 1.0
        return float(np.logical_and(left_edges, right_edges).sum() / union)

    def edge_chamfer_distance(left: Any, right: Any) -> float:
        left_edges = canny(rgb2gray(left), sigma=1.2)
        right_edges = canny(rgb2gray(right), sigma=1.2)
        if not left_edges.any() and not right_edges.any():
            return 0.0
        if not left_edges.any() or not right_edges.any():
            return 1.0
        diagonal = float(np.hypot(*left_edges.shape))
        left_to_right = distance_transform_edt(~right_edges)[left_edges].mean()
        right_to_left = distance_transform_edt(~left_edges)[right_edges].mean()
        return float((left_to_right + right_to_left) / (2.0 * diagonal))

    def color_histogram_intersection(left: Any, right: Any, bins: int = 8) -> float:
        mask = np.logical_or(foreground_mask(left), foreground_mask(right))
        left_pixels = left[mask] if mask.any() else left.reshape(-1, 3)
        right_pixels = right[mask] if mask.any() else right.reshape(-1, 3)
        hist_left, _ = np.histogramdd(left_pixels, bins=bins, range=[(0, 1), (0, 1), (0, 1)])
        hist_right, _ = np.histogramdd(right_pixels, bins=bins, range=[(0, 1), (0, 1), (0, 1)])
        hist_left = hist_left / max(float(hist_left.sum()), 1.0)
        hist_right = hist_right / max(float(hist_right.sum()), 1.0)
        return float(np.minimum(hist_left, hist_right).sum())

    target = image_to_canvas(target_path)
    candidate = image_to_canvas(candidate_path)
    gray_target = rgb2gray(target)
    gray_candidate = rgb2gray(candidate)
    mse = float(np.mean((target - candidate) ** 2))
    chamfer = edge_chamfer_distance(target, candidate)
    target_fg = foreground_mask(target)
    candidate_fg = foreground_mask(candidate)
    target_coverage = float(target_fg.mean())
    candidate_coverage = float(candidate_fg.mean())
    coverage_balance = (
        1.0
        if max(target_coverage, candidate_coverage) == 0
        else float(min(target_coverage, candidate_coverage) / max(target_coverage, candidate_coverage))
    )
    return {
        "status": "ok",
        "ssim": round(float(structural_similarity(gray_target, gray_candidate, data_range=1.0)), 4),
        "mse": round(mse, 6),
        "mse_score": round(1.0 - min(mse * 4.0, 1.0), 4),
        "edge_iou": round(edge_iou(target, candidate), 4),
        "edge_chamfer": round(chamfer, 4),
        "edge_chamfer_score": round(1.0 / (1.0 + 35.0 * chamfer), 4),
        "foreground_iou": round(mask_iou(target_fg, candidate_fg), 4),
        "target_coverage": round(target_coverage, 4),
        "candidate_coverage": round(candidate_coverage, 4),
        "coverage_balance": round(coverage_balance, 4),
        "color_histogram": round(color_histogram_intersection(target, candidate), 4),
    }
