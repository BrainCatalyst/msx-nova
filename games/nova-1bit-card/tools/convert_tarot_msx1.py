#!/usr/bin/env python3
"""
MSX1 (TMS9918A SCREEN 2) 1-bit Tarot Card Converter & Resolution Benchmark.
Converts image１.jpeg, image２.jpeg, image３.jpeg into MSX1 8x8 tile PGT binaries
at 48x72, 64x96, 80x120, and 96x144 px using Atkinson, Bayer 4x4, and
Floyd-Steinberg 1-bit dithering, plus renders true 256x192 MSX1 SCREEN 2 mockups.
Zero external Python packages required (uses macOS sips for JPEG decoding).
"""
import os
import struct
import subprocess
import tempfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_DIR = os.path.join(ROOT, "build")
OUT_BIN_DIR = os.path.join(BUILD_DIR, "msx1_cards")
os.makedirs(OUT_BIN_DIR, exist_ok=True)

INPUT_FILES = [
    ("card1", "image１.jpeg"),
    ("card2", "image２.jpeg"),
    ("card3", "image３.jpeg"),
]

SIZES = [
    (48, 72),   # 6x9 tiles  = 54 tiles  = 432 B
    (64, 96),   # 8x12 tiles = 96 tiles  = 768 B
    (80, 120),  # 10x15 tiles = 150 tiles = 1200 B
    (96, 144),  # 12x18 tiles = 216 tiles = 1728 B
]

# TMS9918A authentic RGB colors
COL_BG    = (0, 0, 0)
COL_WHITE = (248, 248, 248)
COL_RED   = (224, 64, 56)

def write_png(path, width, height, rgb_bytes):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))

def load_jpeg_gray_resized(jpeg_path, w, h):
    """Use macOS sips to high-quality resize & convert JPEG to uncompressed BMP, then read grayscale."""
    with tempfile.NamedTemporaryFile(suffix=".bmp", delete=False) as tf:
        tmp_bmp = tf.name
    try:
        subprocess.run(
            ["sips", "-z", str(h), str(w), "-s", "format", "bmp", jpeg_path, "--out", tmp_bmp],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        with open(tmp_bmp, "rb") as f:
            data = f.read()
    finally:
        if os.path.exists(tmp_bmp):
            os.remove(tmp_bmp)

    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    bmp_w = struct.unpack_from("<i", data, 18)[0]
    bmp_h = struct.unpack_from("<i", data, 22)[0]
    bpp = struct.unpack_from("<H", data, 28)[0]
    top_down = bmp_h < 0
    bmp_h = abs(bmp_h)
    bytes_pp = bpp // 8
    row_stride = ((bmp_w * bytes_pp + 3) // 4) * 4

    gray = [[0.0] * bmp_w for _ in range(bmp_h)]
    for y in range(bmp_h):
        src_y = y if top_down else (bmp_h - 1 - y)
        row_start = pixel_offset + src_y * row_stride
        for x in range(bmp_w):
            p = row_start + x * bytes_pp
            b, g, r = data[p], data[p + 1], data[p + 2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            gray[y][x] = lum
    return gray, bmp_w, bmp_h

def enhance_contrast(gray, w, h, gamma=0.92):
    """Normalize & gently boost woodcut engraving contrast + mild unsharp mask."""
    vals = [gray[y][x] for y in range(h) for x in range(w)]
    lo = sorted(vals)[int(len(vals) * 0.03)]
    hi = sorted(vals)[int(len(vals) * 0.97)]
    span = max(hi - lo, 1.0)
    norm = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            v = max(0.0, min(1.0, (gray[y][x] - lo) / span))
            norm[y][x] = (v ** gamma) * 255.0
    # Light 3x3 unsharp mask to preserve crisp woodcut ink lines after downscale
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            c = norm[y][x]
            s = 0.0
            cnt = 0
            for dy in (-1, 0, 1):
                ny = y + dy
                if 0 <= ny < h:
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if 0 <= nx < w:
                            s += norm[ny][nx]
                            cnt += 1
            blur = s / cnt
            sharp = c + 0.45 * (c - blur)
            out[y][x] = max(0.0, min(255.0, sharp))
    return out

def dither_atkinson(gray, w, h, thresh=126.0):
    buf = [row[:] for row in gray]
    bits = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            old = buf[y][x]
            new = 255.0 if old >= thresh else 0.0
            bits[y][x] = 1 if new > 0 else 0
            err = (old - new) / 8.0
            for dx, dy in ((1,0),(2,0),(-1,1),(0,1),(1,1),(0,2)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    buf[ny][nx] += err
    return bits

def dither_floyd_steinberg(gray, w, h, thresh=128.0):
    buf = [row[:] for row in gray]
    bits = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            old = buf[y][x]
            new = 255.0 if old >= thresh else 0.0
            bits[y][x] = 1 if new > 0 else 0
            err = old - new
            for dx, dy, wt in ((1,0,7/16),(-1,1,3/16),(0,1,5/16),(1,1,1/16)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    buf[ny][nx] += err * wt
    return bits

BAYER4 = [
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
]

def dither_bayer(gray, w, h):
    bits = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            t = (BAYER4[y & 3][x & 3] + 0.5) * (255.0 / 16.0)
            bits[y][x] = 1 if gray[y][x] >= t else 0
    return bits

def encode_msx1_pgt(bits, w, h):
    """Pack 1-bit pixel matrix (w,h multiples of 8) into MSX1 SCREEN 2 PGT bytes (row-major tiles)."""
    tx_n, ty_n = w // 8, h // 8
    out = bytearray()
    for ty in range(ty_n):
        for tx in range(tx_n):
            for r in range(8):
                b = 0
                y = ty * 8 + r
                for c in range(8):
                    if bits[y][tx * 8 + c]:
                        b |= (0x80 >> c)
                out.append(b)
    return bytes(out)

def blit_bits(rgb, W, H, bits, w, h, ox, oy, scale=1, fg=COL_WHITE):
    for y in range(h):
        for x in range(w):
            if bits[y][x]:
                for sy in range(scale):
                    for sx in range(scale):
                        px = (ox + x) * scale + sx
                        py = (oy + y) * scale + sy
                        if 0 <= px < W and 0 <= py < H:
                            p = (py * W + px) * 3
                            rgb[p:p+3] = bytes(fg)

def draw_rect_outline(rgb, W, H, x0, y0, x1, y1, scale=1, col=COL_RED):
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            for sy in range(scale):
                for sx in range(scale):
                    px, py = x * scale + sx, y * scale + sy
                    if 0 <= px < W and 0 <= py < H:
                        p = (py * W + px) * 3
                        rgb[p:p+3] = bytes(col)
    for y in range(y0, y1 + 1):
        for x in (x0, x1):
            for sy in range(scale):
                for sx in range(scale):
                    px, py = x * scale + sx, y * scale + sy
                    if 0 <= px < W and 0 <= py < H:
                        p = (py * W + px) * 3
                        rgb[p:p+3] = bytes(col)

def main():
    results = {}  # (card_key, (w,h), algo) -> bits
    for key, fname in INPUT_FILES:
        src_path = os.path.join(ROOT, fname)
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"Missing input image: {src_path}")
        for (w, h) in SIZES:
            gray, bw, bh = load_jpeg_gray_resized(src_path, w, h)
            enh = enhance_contrast(gray, bw, bh)
            atk = dither_atkinson(enh, bw, bh)
            bay = dither_bayer(enh, bw, bh)
            fs  = dither_floyd_steinberg(enh, bw, bh)
            results[(key, (w, h), "atkinson")] = atk
            results[(key, (w, h), "bayer")]    = bay
            results[(key, (w, h), "floyd")]    = fs
            # Save MSX1 PGT binary (Atkinson = cleanest woodcut default)
            pgt = encode_msx1_pgt(atk, bw, bh)
            bin_path = os.path.join(OUT_BIN_DIR, f"{key}_{w}x{h}_atkinson.bin")
            with open(bin_path, "wb") as f:
                f.write(pgt)
            pgt_b = encode_msx1_pgt(bay, bw, bh)
            with open(os.path.join(OUT_BIN_DIR, f"{key}_{w}x{h}_bayer.bin"), "wb") as f:
                f.write(pgt_b)

    # 1. Size Comparison Sheet (Atkinson): 3 rows (cards) x 4 cols (48x72, 64x96, 80x120, 96x144)
    scale = 2
    col_x = [12, 76, 156, 252]
    sheet_w_px = 360
    sheet_h_px = 144 * 3 + 48
    W, H = sheet_w_px * scale, sheet_h_px * scale
    rgb = bytearray(W * H * 3)
    for r_idx, (key, _) in enumerate(INPUT_FILES):
        row_y = 12 + r_idx * 156
        for c_idx, (w, h) in enumerate(SIZES):
            oy = row_y + (144 - h) // 2
            ox = col_x[c_idx]
            blit_bits(rgb, W, H, results[(key, (w, h), "atkinson")], w, h, ox, oy, scale=scale)
            draw_rect_outline(rgb, W, H, ox - 2, oy - 2, ox + w + 1, oy + h + 1, scale=scale, col=COL_RED)
    comp_path = os.path.join(BUILD_DIR, "msx1_size_comparison.png")
    write_png(comp_path, W, H, rgb)

    # 2. Dither Algorithm Comparison at 64x96 (Atkinson vs Bayer vs Floyd-Steinberg)
    dw_px, dh_px = 64 * 3 + 48, 96 * 3 + 48
    Wd, Hd = dw_px * scale, dh_px * scale
    rgbd = bytearray(Wd * Hd * 3)
    for r_idx, (key, _) in enumerate(INPUT_FILES):
        oy = 12 + r_idx * 108
        for c_idx, algo in enumerate(("atkinson", "bayer", "floyd")):
            ox = 12 + c_idx * 76
            blit_bits(rgbd, Wd, Hd, results[(key, (64, 96), algo)], 64, 96, ox, oy, scale=scale)
            draw_rect_outline(rgbd, Wd, Hd, ox - 1, oy - 1, ox + 64, oy + 96, scale=scale, col=COL_RED)
    dither_path = os.path.join(BUILD_DIR, "msx1_dither_64x96_comparison.png")
    write_png(dither_path, Wd, Hd, rgbd)

    # 3. True 256x192 MSX1 SCREEN 2 Mockup (3 cards @ 64x96 side-by-side + HUD space)
    Wm, Hm = 256 * 2, 192 * 2
    rgbm = bytearray(Wm * Hm * 3)
    # Place 3 cards at x = 16, 96, 176 (8px tile-aligned!), y = 32 (4 tiles from top)
    for idx, (key, _) in enumerate(INPUT_FILES):
        ox = 16 + idx * 80
        oy = 32
        blit_bits(rgbm, Wm, Hm, results[(key, (64, 96), "atkinson")], 64, 96, ox, oy, scale=2)
        if idx == 1:
            # Red selection cursor frame on center card
            draw_rect_outline(rgbm, Wm, Hm, ox - 2, oy - 2, ox + 65, oy + 97, scale=2, col=COL_RED)
            draw_rect_outline(rgbm, Wm, Hm, ox - 3, oy - 3, ox + 66, oy + 98, scale=2, col=COL_RED)
    mock64_path = os.path.join(BUILD_DIR, "msx1_screen2_64x96_mockup.png")
    write_png(mock64_path, Wm, Hm, rgbm)

    # 4. True 256x192 MSX1 SCREEN 2 Mockup (2 cards @ 80x120 duel layout + bottom HUD space)
    rgbm2 = bytearray(Wm * Hm * 3)
    blit_bits(rgbm2, Wm, Hm, results[("card1", (80, 120), "atkinson")], 80, 120, 24, 24, scale=2)
    blit_bits(rgbm2, Wm, Hm, results[("card3", (80, 120), "atkinson")], 80, 120, 152, 24, scale=2)
    draw_rect_outline(rgbm2, Wm, Hm, 150, 22, 233, 145, scale=2, col=COL_RED)
    mock80_path = os.path.join(BUILD_DIR, "msx1_screen2_80x120_mockup.png")
    write_png(mock80_path, Wm, Hm, rgbm2)

    print("MSX1 conversion complete!")
    print("  PGT binaries:", OUT_BIN_DIR)
    print("  Size comparison (48x72 / 64x96 / 80x120 / 96x144):", comp_path)
    print("  Dither comparison @ 64x96 (Atkinson / Bayer / Floyd):", dither_path)
    print("  MSX1 256x192 64x96 mockup:", mock64_path)
    print("  MSX1 256x192 80x120 mockup:", mock80_path)

if __name__ == "__main__":
    main()
