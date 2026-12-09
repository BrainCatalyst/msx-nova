#!/usr/bin/env python3
"""
Stage A: External Asset -> MSX Graphic DB (16-color TMS9918A transparent indexed PNG)
Supports:
  - Cropping from sprite sheets (grid col/row with optional margin/spacing, or pixel box)
  - Individual single-frame PNGs (no col/row required in manifest)
  - Resizing/fitting (nearest, pad, crop) to DB standard sizes (08x08, 10x10, 12x12, 16x16, 20x20, 24x24, 32x32, 64x64)
  - TMS9918A 16-color quantization (index 0 = Transparent, 1..15 = MSX1 standard palette)
  - Optional colorkey transparency (e.g. 0,0,0 for Urizen opaque-black background tiles)
  - Smart 1-bit MONO conversion (--mono-method auto|otsu|luma:N|invert|alpha)
  - Optional tinting / color remapping (e.g. for 1-bit sheets or c01/c02 variants)
  - Hardware constraint validation (mono / msx1 BG & Sprite / msx2) + optional MSX1 BG enforcement
  - Direct DB directory & naming convention output:
      msx_gfx_db/<theme>/<mode>/<size>/<category>_<name>_<act>_<dir>_<frame>[_<color>].png
  - Batch JSON manifest mode (--manifest)
"""

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import (
    TMS9918A_PALETTE,
    enforce_msx1_bg,
    quantize_rgba_to_indices,
    validate_constraints,
)
from png_codec import read_png_rgba, write_png_indexed16


def crop_rgba(
    pixels: List[List[Tuple[int, int, int, int]]], x: int, y: int, w: int, h: int
) -> List[List[Tuple[int, int, int, int]]]:
    src_h = len(pixels)
    src_w = len(pixels[0]) if src_h else 0
    out = []
    for dy in range(h):
        sy = y + dy
        row = []
        for dx in range(w):
            sx = x + dx
            if 0 <= sy < src_h and 0 <= sx < src_w:
                row.append(pixels[sy][sx])
            else:
                row.append((0, 0, 0, 0))
        out.append(row)
    return out


def crop_grid_rgba(
    pixels: List[List[Tuple[int, int, int, int]]],
    col: int,
    row: int,
    cols: int,
    rows: int,
    tw: int,
    th: int,
    margin: int = 0,
    spacing: int = 0,
) -> List[List[Tuple[int, int, int, int]]]:
    """Crop a (cols x rows) block of tiles from a grid sheet with optional margin and inter-tile spacing."""
    if spacing == 0:
        x0 = margin + col * tw
        y0 = margin + row * th
        return crop_rgba(pixels, x0, y0, cols * tw, rows * th)

    out: List[List[Tuple[int, int, int, int]]] = []
    for tr in range(rows):
        y0 = margin + (row + tr) * (th + spacing)
        tile_rows: List[List[Tuple[int, int, int, int]]] = [[] for _ in range(th)]
        for tc in range(cols):
            x0 = margin + (col + tc) * (tw + spacing)
            tile = crop_rgba(pixels, x0, y0, tw, th)
            for dy in range(th):
                tile_rows[dy].extend(tile[dy])
        out.extend(tile_rows)
    return out


def resize_rgba(
    pixels: List[List[Tuple[int, int, int, int]]],
    dst_w: int,
    dst_h: int,
    fit: str = "nearest",
) -> List[List[Tuple[int, int, int, int]]]:
    src_h = len(pixels)
    src_w = len(pixels[0]) if src_h else 0
    if src_w == dst_w and src_h == dst_h:
        return [row[:] for row in pixels]

    if fit == "nearest":
        out = []
        for y in range(dst_h):
            sy = min(src_h - 1, (y * src_h) // dst_h)
            row = []
            for x in range(dst_w):
                sx = min(src_w - 1, (x * src_w) // dst_w)
                row.append(pixels[sy][sx])
            out.append(row)
        return out

    if fit == "pad":
        ox = (dst_w - src_w) // 2
        oy = (dst_h - src_h) // 2
        out = [[(0, 0, 0, 0) for _ in range(dst_w)] for _ in range(dst_h)]
        for y in range(src_h):
            dy = y + oy
            if 0 <= dy < dst_h:
                for x in range(src_w):
                    dx = x + ox
                    if 0 <= dx < dst_w:
                        out[dy][dx] = pixels[y][x]
        return out

    if fit == "crop":
        return crop_rgba(pixels, 0, 0, dst_w, dst_h)

    raise ValueError(f"Unknown fit mode: {fit}")


def format_size_dir(w: int, h: int) -> str:
    return f"{w:02d}x{h:02d}"


def build_db_path(
    db_root: str,
    theme: str,
    mode: str,
    width: int,
    height: int,
    category: str,
    name: str,
    act: str,
    direction: str,
    frame: str,
    color_variant: Optional[str] = None,
) -> str:
    size_dir = format_size_dir(width, height)
    stem = f"{category}_{name}_{act}_{direction}_{frame}"
    if color_variant:
        stem += f"_{color_variant}"
    return os.path.join(db_root, theme, mode, size_dir, f"{stem}.png")


def ingest_single(
    src_path: str,
    out_path: str,
    mode: str = "msx2",
    target_size: Optional[Tuple[int, int]] = None,
    fit: str = "nearest",
    box: Optional[Tuple[int, int, int, int]] = None,
    grid_crop: Optional[Tuple[int, int, int, int, int, int]] = None,
    margin: int = 0,
    spacing: int = 0,
    colorkey: Optional[Tuple[int, int, int]] = None,
    fg_color: int = 15,
    tint_color: Optional[int] = None,
    enforce_bg: bool = False,
    flip_x: bool = False,
    mono_method: str = "auto",
) -> Dict[str, object]:
    w, h, pixels = read_png_rgba(src_path)
    if grid_crop is not None:
        col, row, cols, rows, tw, th = grid_crop
        pixels = crop_grid_rgba(
            pixels, col, row, cols, rows, tw, th, margin=margin, spacing=spacing
        )
    elif box is not None:
        bx, by, bw, bh = box
        pixels = crop_rgba(pixels, bx, by, bw, bh)

    if flip_x:
        pixels = [list(reversed(r)) for r in pixels]

    if target_size is not None:
        pixels = resize_rgba(pixels, target_size[0], target_size[1], fit=fit)

    indices = quantize_rgba_to_indices(
        pixels,
        mode=mode,
        fg_color=fg_color,
        tint_color=tint_color,
        colorkey=colorkey,
        mono_method=mono_method,
    )

    enforced_pixels = 0
    if mode == "msx1" and enforce_bg:
        indices, enforced_pixels = enforce_msx1_bg(indices)

    report = validate_constraints(indices, mode=mode)
    report["enforced_msx1_bg_pixels"] = enforced_pixels
    report["output"] = out_path

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    write_png_indexed16(out_path, indices, TMS9918A_PALETTE, transparent_index=0)
    return report


def run_manifest(manifest_path: str, base_dir: str) -> List[Dict[str, object]]:
    with open(manifest_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    db_root = os.path.join(base_dir, spec.get("db_root", "msx_gfx_db"))
    theme = spec["theme"]
    default_tile = spec.get("tile_size", [10, 10])
    default_margin = spec.get("margin", 0)
    default_spacing = spec.get("spacing", 0)
    default_colorkey = tuple(spec["colorkey"]) if spec.get("colorkey") else None
    default_mono_method = spec.get("mono_method", "auto")
    modes = spec.get("modes", ["mono", "msx1", "msx2"])

    reports = []
    for item in spec["entries"]:
        tw, th = item.get("tile_size", default_tile)
        margin = item.get("margin", default_margin)
        spacing = item.get("spacing", default_spacing)
        ck_raw = item.get("colorkey", default_colorkey)
        colorkey = tuple(ck_raw) if ck_raw is not None else None
        mono_method = item.get("mono_method", default_mono_method)

        grid_crop = None
        if "col" in item and "row" in item:
            col, row = item["col"], item["row"]
            cols = item.get("cols", 1)
            rows = item.get("rows", 1)
            grid_crop = (col, row, cols, rows, tw, th)
            default_size = [cols * tw, rows * th]
        else:
            default_size = None

        target_sizes = item.get("sizes", [default_size] if default_size else [None])
        fit = item.get("fit", "nearest")
        flip_x = item.get("flip_x", False)
        item_modes = item.get("modes", modes)

        for mode in item_modes:
            mode_src_rel = item.get("src_by_mode", {}).get(mode, item["src"])
            src_path = os.path.join(base_dir, mode_src_rel)
            fg_color = item.get("mono_fg", 15)
            tint = item.get("tint_by_mode", {}).get(mode, item.get("tint"))
            if mode == "mono":
                tint = None
            enforce_bg = item.get("enforce_msx1_bg", False)
            for sz in target_sizes:
                if sz is None:
                    sw, sh, _ = read_png_rgba(src_path)
                    dst_w, dst_h = sw, sh
                    target_sz_arg = None
                else:
                    dst_w, dst_h = sz[0], sz[1]
                    target_sz_arg = (dst_w, dst_h)
                out_path = build_db_path(
                    db_root=db_root,
                    theme=theme,
                    mode=mode,
                    width=dst_w,
                    height=dst_h,
                    category=item["category"],
                    name=item["name"],
                    act=item["act"],
                    direction=item["dir"],
                    frame=item["frame"],
                    color_variant=item.get("color"),
                )
                rep = ingest_single(
                    src_path=src_path,
                    out_path=out_path,
                    mode=mode,
                    target_size=target_sz_arg,
                    fit=fit,
                    grid_crop=grid_crop,
                    margin=margin,
                    spacing=spacing,
                    colorkey=colorkey,
                    fg_color=fg_color,
                    tint_color=tint,
                    enforce_bg=enforce_bg,
                    flip_x=flip_x,
                    mono_method=mono_method,
                )
                reports.append(rep)
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Stage A: Convert external PNG assets into MSX DB 16-color transparent PNGs."
    )
    parser.add_argument("--manifest", help="Batch JSON manifest file path")
    parser.add_argument("--src", help="Input PNG file path")
    parser.add_argument("--out", help="Output PNG file path (overrides DB path auto-generation)")
    parser.add_argument("--db-root", default="msx_gfx_db", help="DB root directory")
    parser.add_argument("--theme", default="dark_fantasy")
    parser.add_argument("--mode", choices=["mono", "msx1", "msx2"], default="msx2")
    parser.add_argument("--category", default="chr")
    parser.add_argument("--name", default="hero")
    parser.add_argument("--act", default="walk")
    parser.add_argument("--dir", dest="direction", default="d")
    parser.add_argument("--frame", default="01")
    parser.add_argument("--color", default=None, help="Optional color variant tag (e.g. c01)")
    parser.add_argument("--tile-size", default="10x10", help="Sprite sheet cell size WxH")
    parser.add_argument("--margin", type=int, default=0, help="Outer sheet border margin in px")
    parser.add_argument("--spacing", type=int, default=0, help="Spacing between tiles in px")
    parser.add_argument("--colorkey", default=None, help="RGB colorkey to treat as transparent (e.g. 0,0,0)")
    parser.add_argument(
        "--mono-method",
        default="auto",
        help="MONO binarization method: auto (default), otsu, luma:<0-255>, invert, alpha",
    )
    parser.add_argument("--crop", help="Grid crop: col,row[,cols,rows]")
    parser.add_argument("--box", help="Pixel box crop: x,y,w,h")
    parser.add_argument("--size", help="Target output size WxH (e.g. 10x10, 12x12, 16x16)")
    parser.add_argument("--fit", choices=["nearest", "pad", "crop"], default="nearest")
    parser.add_argument("--fg-color", type=int, default=15, help="Mono foreground TMS9918A index (1..15)")
    parser.add_argument("--tint", type=int, default=None, help="Force opaque pixels to TMS9918A index (1..15)")
    parser.add_argument("--enforce-msx1-bg", action="store_true", help="Auto-fix MSX1 8px 2-color BG violations")
    parser.add_argument("--flip-x", action="store_true", help="Horizontally flip the sprite")
    args = parser.parse_args()

    if args.manifest:
        base_dir = os.getcwd()
        reports = run_manifest(args.manifest, base_dir)
        ok_cnt = sum(1 for r in reports if r["ok"])
        warn_cnt = len(reports) - ok_cnt
        print(f"[Stage A] Processed {len(reports)} assets: OK={ok_cnt}, Warnings={warn_cnt}")
        for r in reports:
            rel = os.path.relpath(str(r["output"]), base_dir)
            status = "OK" if r["ok"] else "WARN"
            extra = f", fixed_bg_px={r['enforced_msx1_bg_pixels']}" if r.get("enforced_msx1_bg_pixels") else ""
            print(f"  [{status}] {rel} (colors={r['used_colors']}, spr_layers={r['msx1_spr_layers']}{extra})")
            for w in r["warnings"]:
                print(f"         -> {w}")
        return

    if not args.src:
        parser.error("Either --manifest or --src must be specified.")

    tw, th = map(int, args.tile_size.lower().split("x"))
    colorkey = tuple(map(int, args.colorkey.split(","))) if args.colorkey else None
    grid_crop = None
    if args.crop:
        parts = [int(p) for p in args.crop.split(",")]
        col, row = parts[0], parts[1]
        cols = parts[2] if len(parts) > 2 else 1
        rows = parts[3] if len(parts) > 3 else 1
        grid_crop = (col, row, cols, rows, tw, th)

    box = tuple(map(int, args.box.split(","))) if args.box else None
    target_size = tuple(map(int, args.size.lower().split("x"))) if args.size else None

    if args.out:
        out_path = args.out
    else:
        if target_size:
            ow, oh = target_size
        elif grid_crop:
            ow, oh = grid_crop[2] * tw, grid_crop[3] * th
        elif box:
            ow, oh = box[2], box[3]
        else:
            ow, oh, _ = read_png_rgba(args.src)
        out_path = build_db_path(
            args.db_root,
            args.theme,
            args.mode,
            ow,
            oh,
            args.category,
            args.name,
            args.act,
            args.direction,
            args.frame,
            args.color,
        )

    rep = ingest_single(
        src_path=args.src,
        out_path=out_path,
        mode=args.mode,
        target_size=target_size,
        fit=args.fit,
        box=box,
        grid_crop=grid_crop,
        margin=margin if "margin" in locals() else args.margin,
        spacing=args.spacing,
        colorkey=colorkey,
        fg_color=args.fg_color,
        tint_color=args.tint,
        enforce_bg=args.enforce_msx1_bg,
        flip_x=args.flip_x,
        mono_method=args.mono_method,
    )
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
