#!/usr/bin/env python3
"""
Capsule Club UI — Die-Cut Vinyl Sticker Generator

Converts any transparent PNG (or solid-background illustration) into a crisp
512x512 Capsule Club die-cut vinyl sticker (.webp) with:
  - Optional automatic border-connected chroma-key matting + edge decontamination
  - Plump warm-cream (#fffaf2) kiss-cut vinyl border
  - Deep plum (#3d2470) Colorfigures ink rim
  - Anti-aliased outer contour ready for loadHoloSticker()

Dependencies:
  pip install pillow numpy

Usage:
  python3 tools/make-sticker.py input.png output.webp
  python3 tools/make-sticker.py input.png output.webp --chroma auto --size 512 --border 22
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image


def _edt_1d(f: np.ndarray) -> np.ndarray:
    """Exact 1D squared Euclidean distance transform (Felzenszwalb & Huttenlocher)."""
    n = f.shape[0]
    v = np.zeros(n, dtype=np.int32)
    z = np.empty(n + 1, dtype=np.float64)
    k = 0
    v[0] = 0
    z[0] = -np.inf
    z[1] = np.inf
    for q in range(1, n):
        fq = f[q]
        while True:
            vk = v[k]
            s = ((fq + q * q) - (f[vk] + vk * vk)) / (2.0 * (q - vk))
            if s <= z[k]:
                k -= 1
            else:
                break
        k += 1
        v[k] = q
        z[k] = s
        z[k + 1] = np.inf
    out = np.empty(n, dtype=np.float64)
    k = 0
    for q in range(n):
        while z[k + 1] < q:
            k += 1
        d = q - v[k]
        out[q] = d * d + f[v[k]]
    return out


def euclidean_distance_outside(mask: np.ndarray) -> np.ndarray:
    """Exact 2D Euclidean distance (in px) from True pixels in boolean `mask`."""
    try:
        from scipy.ndimage import distance_transform_edt
        return distance_transform_edt(~mask)
    except Exception:
        pass

    h, w = mask.shape
    inf = float(h * h + w * w + 1)
    grid = np.where(mask, 0.0, inf)
    tmp = np.empty_like(grid)
    for y in range(h):
        tmp[y] = _edt_1d(grid[y])
    out = np.empty_like(grid)
    for x in range(w):
        out[:, x] = _edt_1d(tmp[:, x])
    return np.sqrt(np.maximum(0.0, out))


def chroma_key_border_flood(rgba: np.ndarray, tol: float = 46.0) -> np.ndarray:
    """Remove a solid outer backdrop via border-connected flood fill + soft edge matte."""
    h, w, _ = rgba.shape
    rgb = rgba[:, :, :3].astype(np.float32)

    # Sample the 4 corners to estimate backdrop color
    corners = np.concatenate([
        rgb[:4, :4].reshape(-1, 3),
        rgb[:4, -4:].reshape(-1, 3),
        rgb[-4:, :4].reshape(-1, 3),
        rgb[-4:, -4:].reshape(-1, 3),
    ], axis=0)
    bg_col = np.median(corners, axis=0)
    dist = np.linalg.norm(rgb - bg_col[None, None, :], axis=2)

    visited = np.zeros((h, w), dtype=bool)
    bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    def seed(y: int, x: int) -> None:
        if not visited[y, x] and dist[y, x] <= tol:
            visited[y, x] = True
            bg[y, x] = True
            q.append((y, x))

    for x in range(w):
        seed(0, x)
        seed(h - 1, x)
    for y in range(h):
        seed(y, 0)
        seed(y, w - 1)

    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                visited[ny, nx] = True
                if dist[ny, nx] <= tol:
                    bg[ny, nx] = True
                    q.append((ny, nx))

    alpha = np.where(bg, 0.0, rgba[:, :, 3].astype(np.float32) / 255.0)

    # Soft feather & backdrop color decontamination on the 2px rim around foreground
    edge_dist = euclidean_distance_outside(bg)
    fringe = (edge_dist > 0.0) & (edge_dist <= 2.2) & (dist < tol * 1.45)
    if np.any(fringe):
        t = np.clip((dist[fringe] - tol * 0.72) / (tol * 0.73), 0.0, 1.0)
        alpha[fringe] *= t
        # Pull fringe color slightly away from bg_col to kill colored halos
        decontam = np.clip((rgb[fringe] - bg_col * (1.0 - t[:, None]) * 0.65) / np.maximum(0.35, t[:, None]), 0.0, 255.0)
        rgb[fringe] = decontam

    out = rgba.copy()
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return out


def make_sticker(
    src_path: Path,
    dst_path: Path,
    size: int = 512,
    border_px: float = 22.0,
    ink_px: float = 6.0,
    chroma: str = "auto",
    tol: float = 46.0,
    quality: int = 92,
) -> None:
    img = Image.open(src_path).convert("RGBA")
    arr = np.array(img)

    has_transparency = bool(np.any(arr[:, :, 3] < 245))
    if chroma == "always" or (chroma == "auto" and not has_transparency):
        arr = chroma_key_border_flood(arr, tol=tol)

    # Trim to tight non-transparent bounding box
    fg_mask = arr[:, :, 3] > 28
    if not np.any(fg_mask):
        raise ValueError(f"No opaque foreground pixels found in {src_path}")
    ys, xs = np.where(fg_mask)
    crop = Image.fromarray(arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")

    # Fit inside target canvas leaving room for kiss-cut border + ink rim + AA pad
    margin = int(np.ceil(border_px + ink_px + 8))
    max_inner = max(32, size - margin * 2)
    scale = min(max_inner / crop.width, max_inner / crop.height)
    new_w = max(1, int(round(crop.width * scale)))
    new_h = max(1, int(round(crop.height * scale)))
    crop = crop.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = (size - new_w) // 2
    oy = (size - new_h) // 2
    canvas.paste(crop, (ox, oy))

    fg = np.array(canvas, dtype=np.float32)
    fg_alpha = fg[:, :, 3] / 255.0
    solid = fg_alpha > 0.35

    dist = euclidean_distance_outside(solid)

    # Anti-aliased vinyl fill (#fffaf2) + outer plum ink rim (#3d2470)
    outer_r = border_px + ink_px
    outer_a = np.clip((outer_r + 0.75 - dist) / 1.5, 0.0, 1.0)
    cream_mix = np.clip((border_px + 0.65 - dist) / 1.3, 0.0, 1.0)

    ink_rgb = np.array([61.0, 36.0, 112.0], dtype=np.float32)    # #3d2470
    cream_rgb = np.array([255.0, 250.0, 242.0], dtype=np.float32) # #fffaf2

    base_rgb = ink_rgb * (1.0 - cream_mix[:, :, None]) + cream_rgb * cream_mix[:, :, None]

    # Composite subject artwork cleanly over the cream vinyl backing
    out_rgb = base_rgb * (1.0 - fg_alpha[:, :, None]) + fg[:, :, :3] * fg_alpha[:, :, None]
    out_a = np.maximum(outer_a, fg_alpha)

    result = np.zeros((size, size, 4), dtype=np.uint8)
    result[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    result[:, :, 3] = np.clip(out_a * 255.0, 0, 255).astype(np.uint8)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(result, "RGBA").save(dst_path, format="WEBP", quality=quality, method=6)
    kb = dst_path.stat().st_size / 1024.0
    print(f"Saved {dst_path} ({size}x{size}, {kb:.1f} KB)")


def main() -> None:
    p = argparse.ArgumentParser(description="Create a Capsule Club die-cut vinyl sticker (.webp).")
    p.add_argument("input", type=Path, help="Input PNG/JPG/WebP illustration")
    p.add_argument("output", type=Path, help="Output .webp sticker path")
    p.add_argument("--size", type=int, default=512, help="Square output size in px (default: 512)")
    p.add_argument("--border", type=float, default=22.0, help="Warm-cream vinyl border width in px (default: 22)")
    p.add_argument("--ink", type=float, default=6.0, help="Outer plum ink rim width in px (default: 6)")
    p.add_argument("--chroma", choices=("auto", "always", "none"), default="auto",
                   help="Solid-backdrop removal mode (default: auto)")
    p.add_argument("--tol", type=float, default=46.0, help="Chroma-key color tolerance (default: 46)")
    p.add_argument("--quality", type=int, default=92, help="WebP quality 1..100 (default: 92)")
    args = p.parse_args()

    make_sticker(
        src_path=args.input,
        dst_path=args.output,
        size=args.size,
        border_px=args.border,
        ink_px=args.ink,
        chroma=args.chroma,
        tol=args.tol,
        quality=args.quality,
    )


if __name__ == "__main__":
    main()
