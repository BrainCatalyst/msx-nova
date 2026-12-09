#!/usr/bin/env python3
"""
Generate a zoomed side-by-side comparison preview sheet (PNG)
for visually verifying converted DB assets across modes (msx2 / msx1 / mono) on MSX dark background.
"""

import argparse
import os
import sys
from typing import List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import TMS9918A_PALETTE
from png_codec import read_png_indexed, write_png_rgba


def make_comparison_sheet(
    db_root: str,
    theme: str,
    size_dir: str,
    out_path: str,
    scale: int = 8,
    modes: Tuple[str, ...] = ("msx2", "msx1", "mono"),
) -> str:
    # Collect asset filenames from the first available mode
    filenames: List[str] = []
    for m in modes:
        d = os.path.join(db_root, theme, m, size_dir)
        if os.path.isdir(d):
            filenames = sorted(f for f in os.listdir(d) if f.lower().endswith(".png"))
            if filenames:
                break

    if not filenames:
        raise SystemExit(f"No PNG assets found under {db_root}/{theme}/*/{size_dir}")

    # Inspect tile dimensions from first file
    sample_path = os.path.join(db_root, theme, modes[0], size_dir, filenames[0])
    tw, th, _, _ = read_png_indexed(sample_path)

    pad = 8
    cell_w = tw * scale
    cell_h = th * scale
    cols = len(modes)
    rows = len(filenames)

    canvas_w = pad + cols * (cell_w + pad)
    canvas_h = pad + rows * (cell_h + pad)

    bg_outer = (24, 24, 32, 255)
    bg_cell_a = (8, 8, 16, 255)
    bg_cell_b = (16, 16, 26, 255)

    canvas = [[bg_outer for _ in range(canvas_w)] for _ in range(canvas_h)]

    for r_idx, fn in enumerate(filenames):
        cy = pad + r_idx * (cell_h + pad)
        for c_idx, mode in enumerate(modes):
            cx = pad + c_idx * (cell_w + pad)
            p = os.path.join(db_root, theme, mode, size_dir, fn)
            if not os.path.exists(p):
                continue
            w, h, indices, _ = read_png_indexed(p)
            for y in range(h):
                for x in range(w):
                    idx = indices[y][x]
                    if idx == 0:
                        rgba = bg_cell_a if ((x + y) % 2 == 0) else bg_cell_b
                    else:
                        r, g, b = TMS9918A_PALETTE[idx]
                        rgba = (r, g, b, 255)
                    for sy in range(scale):
                        row_px = canvas[cy + y * scale + sy]
                        base_x = cx + x * scale
                        for sx in range(scale):
                            row_px[base_x + sx] = rgba

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    write_png_rgba(out_path, canvas)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build zoomed comparison preview sheet from DB.")
    parser.add_argument("--db-root", default="msx_gfx_db")
    parser.add_argument("--theme", default="dark_fantasy")
    parser.add_argument("--size", default="10x10")
    parser.add_argument("--out", required=True)
    parser.add_argument("--scale", type=int, default=8)
    args = parser.parse_args()
    out = make_comparison_sheet(args.db_root, args.theme, args.size, args.out, scale=args.scale)
    print(f"[Preview] Generated {out}")


if __name__ == "__main__":
    main()
