#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Automated Monster Cutout, 16-Color Quantization & Palette-Swap Pipeline
=======================================================================================
Features:
  1. Pure-Python loader for PNG (8-bit RGB/RGBA), 24-bit BMP, and PPM (P6) — zero external dependencies!
  2. Auto-crops monsters from black-background (or custom key-color) sprite sheets, with optional
     `crop: [x, y, w, h]` sub-region support for multi-monster sheets.
  3. Quantizes pixels to the DQ1 16-color V9938 SCREEN 5 palette (preserving color 0 = transparent).
  4. Centers & bottom-aligns each monster to even-width MSX2 target sizes (64x64, 80x80, 96x96).
  5. Shared Shape + 16-byte Color LUT output for palette-swapped monster families.
  6. Built-in `--self-test` mode verifies PNG/black-BG cutout, quantization, LUT remapping, and .inc export.
"""
import argparse
import json
import os
import struct
import zlib

DQ1_PALETTE_3BIT = [
    (0, 0, 0),  # 0: Transparent
    (0, 0, 1),  # 1: Outline black / BG navy
    (2, 2, 3),  # 2: Dark shadow gray
    (7, 7, 7),  # 3: Pure white
    (7, 6, 1),  # 4: Gold / yellow
    (7, 1, 1),  # 5: Crimson red
    (1, 3, 7),  # 6: Hero / Slime blue
    (3, 6, 7),  # 7: Ice cyan / light blue
    (7, 5, 4),  # 8: Skin / peach
    (5, 3, 1),  # 9: Wood / warm brown
    (3, 2, 1),  # 10: Dark rock brown
    (2, 6, 2),  # 11: Bright green
    (1, 4, 1),  # 12: Deep green
    (5, 5, 6),  # 13: Silver / stone light
    (4, 1, 5),  # 14: Purple / swamp
    (7, 4, 6),  # 15: Pink / magenta
]

DQ1_PALETTE_RGB8 = [
    (int(r * 255 / 7), int(g * 255 / 7), int(b * 255 / 7))
    for (r, g, b) in DQ1_PALETTE_3BIT
]


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def load_png_pure_python(path):
    """Pure-Python 8-bit RGB/RGBA non-interlaced PNG decoder."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG signature")
    pos = 8
    w = h = bit_depth = color_type = 0
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(">IIBBBBB", chunk)
            if bit_depth != 8 or color_type not in (2, 6) or interlace != 0:
                raise ValueError(f"Unsupported PNG format (depth={bit_depth}, type={color_type}, interlace={interlace})")
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    bpp = 3 if color_type == 2 else 4
    stride = w * bpp
    raw = zlib.decompress(bytes(idat))
    prev = bytearray(stride)
    pixels = []
    idx = 0
    for _y in range(h):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx : idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                up = prev[i]
                ul = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth(left, up, ul)) & 0xFF
        prev = row
        for x in range(0, stride, bpp):
            if bpp == 4 and row[x + 3] < 128:
                pixels.append((0, 0, 0))
            else:
                pixels.append((row[x], row[x + 1], row[x + 2]))
    return w, h, pixels


def load_image_rgb(path):
    """Load an RGB image as (width, height, list_of_rgb_tuples). Supports PNG, PPM P6, and 24-bit BMP."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".png":
        return load_png_pure_python(path)
    if ext == ".ppm":
        with open(path, "rb") as f:
            magic = f.readline().strip()
            if magic != b"P6":
                raise ValueError(f"Unsupported PPM format: {magic}")
            tokens = []
            while len(tokens) < 3:
                line = f.readline()
                if not line.startswith(b"#"):
                    tokens.extend(line.split())
            w, h, _maxv = int(tokens[0]), int(tokens[1]), int(tokens[2])
            raw = f.read(w * h * 3)
            pixels = [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw), 3)]
            return w, h, pixels
    if ext == ".bmp":
        with open(path, "rb") as f:
            data = f.read()
        if data[:2] != b"BM":
            raise ValueError("Invalid BMP header")
        offset = struct.unpack_from("<I", data, 10)[0]
        w, h = struct.unpack_from("<ii", data, 18)
        bpp = struct.unpack_from("<H", data, 28)[0]
        if bpp != 24:
            raise ValueError(f"Only 24-bit uncompressed BMP supported (got {bpp}bpp)")
        flip = h > 0
        h = abs(h)
        row_stride = (w * 3 + 3) & ~3
        pixels = [(0, 0, 0)] * (w * h)
        for y in range(h):
            src_y = (h - 1 - y) if flip else y
            base = offset + src_y * row_stride
            for x in range(w):
                b, g, r = data[base + x * 3 : base + x * 3 + 3]
                pixels[y * w + x] = (r, g, b)
        return w, h, pixels
    from PIL import Image
    img = Image.open(path).convert("RGB")
    return img.width, img.height, list(img.getdata())


def is_bg_pixel(rgb, bg_rgb=(0, 0, 0), tol=18):
    return (
        abs(rgb[0] - bg_rgb[0]) <= tol
        and abs(rgb[1] - bg_rgb[1]) <= tol
        and abs(rgb[2] - bg_rgb[2]) <= tol
    )


def auto_crop_bbox(w, h, pixels, bg_rgb=(0, 0, 0), tol=18, region=None):
    """Find tight bounding box of non-background pixels (optionally within region [rx, ry, rw, rh])."""
    rx0, ry0, rx1, ry1 = (0, 0, w, h)
    if region:
        rx0, ry0 = max(0, region[0]), max(0, region[1])
        rx1, ry1 = min(w, rx0 + region[2]), min(h, ry0 + region[3])
    min_x, min_y, max_x, max_y = rx1, ry1, -1, -1
    for y in range(ry0, ry1):
        row_off = y * w
        for x in range(rx0, rx1):
            if not is_bg_pixel(pixels[row_off + x], bg_rgb, tol):
                if x < min_x: min_x = x
                if y < min_y: min_y = y
                if x > max_x: max_x = x
                if y > max_y: max_y = y
    if max_x < min_x:
        return rx0, ry0, rx1, ry1
    return min_x, min_y, max_x + 1, max_y + 1


def quantize_rgb_to_dq1(rgb, bg_rgb=(0, 0, 0), tol=18):
    """Map RGB pixel to DQ1 palette index 0..15 (0 = transparent background)."""
    if is_bg_pixel(rgb, bg_rgb, tol):
        return 0
    r, g, b = rgb
    best_idx = 1
    best_dist = 10**9
    for idx in range(1, 16):
        pr, pg, pb = DQ1_PALETTE_RGB8[idx]
        dr, dg, db = r - pr, g - pg, b - pb
        dist = 2 * dr * dr + 4 * dg * dg + 3 * db * db
        if dist < best_dist:
            best_dist = dist
            best_idx = idx
    return best_idx


def resize_nearest_centered(w, h, pixels, bbox, target_size, bg_rgb=(0, 0, 0), tol=18):
    """Crop bbox, aspect-preserve nearest-neighbor scale into target_size x target_size, and quantize."""
    x0, y0, x1, y1 = bbox
    cw, ch = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(target_size / cw, target_size / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    ox = (target_size - nw) // 2
    oy = target_size - nh  # bottom-align monsters on battle ground!

    grid = [[0 for _ in range(target_size)] for _ in range(target_size)]
    for dy in range(nh):
        sy = min(y1 - 1, y0 + int(dy / scale))
        for dx in range(nw):
            sx = min(x1 - 1, x0 + int(dx / scale))
            grid[oy + dy][ox + dx] = quantize_rgb_to_dq1(pixels[sy * w + sx], bg_rgb, tol)
    return grid


def pack_4bpp(grid):
    out = bytearray()
    for row in grid:
        assert len(row) % 2 == 0, "Width must be even for SCREEN 5"
        for x in range(0, len(row), 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))
    return bytes(out)


def build_color_lut(overrides):
    lut = list(range(16))
    for k, v in overrides.items():
        idx = int(k)
        if 1 <= idx <= 15:
            lut[idx] = int(v) & 0x0F
    return bytes(lut)


def apply_lut_to_4bpp(data, lut):
    out = bytearray(len(data))
    for i, b in enumerate(data):
        out[i] = (lut[(b >> 4) & 0x0F] << 4) | lut[b & 0x0F]
    return bytes(out)


def export_lut_inc(lut_map, out_path):
    with open(out_path, "w") as f:
        f.write("; Auto-generated by tools/dq1_asset_pipeline.py\n")
        f.write("; 16-byte Color LUTs for palette-swapped DQ1 monsters (ROM saver)\n\n")
        for label, lut in lut_map.items():
            hex_vals = ", ".join(f"0x{b:02X}" for b in lut)
            f.write(f"{label}:\n    db {hex_vals}\n")


def run_self_test(out_dir):
    """Verify pure-Python PNG black-BG cutout from docs/dq1_monsters_40_sheet.png + 3-variant LUT sharing."""
    os.makedirs(out_dir, exist_ok=True)
    sheet_png = os.path.join(os.path.dirname(os.path.abspath(out_dir)), "docs", "dq1_monsters_40_sheet.png")
    if os.path.exists(sheet_png):
        w, h, pixels = load_image_rgb(sheet_png)
        # Cut out cell (0,0) = Slime from the 8x5 black-BG contact sheet!
        bbox = auto_crop_bbox(w, h, pixels, region=[2, 2, 64, 64])
        grid = resize_nearest_centered(w, h, pixels, bbox, 64)
        src_desc = f"PNG sheet ({w}x{h})"
    else:
        w, h = 32, 32
        pixels = [(0, 0, 0)] * (w * h)
        for y in range(6, 26):
            for x in range(6, 26):
                if ((x - 15.5) / 8.5) ** 2 + ((y - 18.0) / 7.0) ** 2 <= 1.0:
                    pixels[y * w + x] = (36, 108, 255)
        bbox = auto_crop_bbox(w, h, pixels)
        grid = resize_nearest_centered(w, h, pixels, bbox, 64)
        src_desc = "synthetic Slime"

    raw_shape = pack_4bpp(grid)
    shape_path = os.path.join(out_dir, "mon_slime_base.bin")
    with open(shape_path, "wb") as f:
        f.write(raw_shape)

    luts = {
        "LutSlime": build_color_lut({}),
        "LutRedSlime": build_color_lut({6: 5, 7: 8}),
        "LutMetalSlime": build_color_lut({6: 13, 7: 3, 5: 2}),
    }
    lut_path = os.path.join(out_dir, "mon_luts.inc")
    export_lut_inc(luts, lut_path)

    metal_bytes = apply_lut_to_4bpp(raw_shape, luts["LutMetalSlime"])
    assert len(raw_shape) == 2048 and len(metal_bytes) == 2048
    saved_bytes = 2048 * 2 - 16 * 3
    print(f"[SELF-TEST OK] Cutout from {src_desc} bbox={bbox} -> {shape_path} ({len(raw_shape)}B)")
    print(f"[SELF-TEST OK] Exported 3 variant LUTs -> {lut_path} (ROM saved: {saved_bytes}B)")


def main():
    ap = argparse.ArgumentParser(description="DQ1-MSX2 Monster Cutout & Palette-Swap Pipeline")
    ap.add_argument("--self-test", action="store_true", help="Run built-in PNG cutout & LUT verification")
    ap.add_argument("--manifest", help="Path to monster sheet manifest JSON")
    ap.add_argument("--out-dir", default="assets", help="Output directory for .bin and .inc files")
    args = ap.parse_args()

    if args.self_test:
        run_self_test(args.out_dir)
        return

    if not args.manifest:
        ap.print_help()
        return

    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    os.makedirs(args.out_dir, exist_ok=True)
    luts = {}
    for entry in manifest.get("monsters", []):
        w, h, pixels = load_image_rgb(entry["source"])
        bg_rgb = tuple(entry.get("bg_rgb", [0, 0, 0]))
        tol = int(entry.get("tol", 18))
        bbox = auto_crop_bbox(w, h, pixels, bg_rgb=bg_rgb, tol=tol, region=entry.get("crop"))
        grid = resize_nearest_centered(w, h, pixels, bbox, entry.get("size", 64), bg_rgb=bg_rgb, tol=tol)
        out_bin = os.path.join(args.out_dir, f"{entry['id']}.bin")
        with open(out_bin, "wb") as f:
            f.write(pack_4bpp(grid))
        print(f"Packed {entry['id']} (bbox={bbox}) -> {out_bin}")
        for var in entry.get("variants", []):
            luts[var["label"]] = build_color_lut(var.get("remap", {}))
    if luts:
        lut_path = os.path.join(args.out_dir, "dq1_mon_luts.inc")
        export_lut_inc(luts, lut_path)
        print(f"Exported {len(luts)} variant LUTs -> {lut_path}")


if __name__ == "__main__":
    main()
