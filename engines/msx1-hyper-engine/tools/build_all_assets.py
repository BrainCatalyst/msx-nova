#!/usr/bin/env python3
"""
tools/build_all_assets.py
Zero-dependency MSX1 SCREEN 2 Asset Pipeline:
  1. Generates/loads PNG & JSON assets under assets/
  2. Strict 2-color-per-horizontal-line validator on preshifted BG sheets
  3. 1-dot horizontal preshift generator (8 phases) for PGT + CT
  4. Pseudo-3D 8-phase perspective PNT generator & 16x16->12x12/8x8 sprite scaler
  5. Exports compact C headers into include/generated/
"""

import argparse
import json
import os
import struct
import sys
import zlib

# TMS9918A 15-color + transparent palette (RGB)
MSX_PALETTE = [
    (0, 0, 0),       # 0: Transparent (mapped to backdrop)
    (0, 0, 0),       # 1: Black
    (33, 200, 66),   # 2: Medium Green
    (94, 220, 120),  # 3: Light Green
    (84, 85, 237),   # 4: Dark Blue
    (125, 118, 252), # 5: Light Blue
    (212, 82, 77),   # 6: Dark Red
    (66, 235, 245),  # 7: Cyan
    (252, 85, 84),   # 8: Medium Red
    (255, 121, 120), # 9: Light Red
    (212, 193, 84),  # 10: Dark Yellow
    (230, 206, 128), # 11: Light Yellow
    (33, 176, 59),   # 12: Dark Green
    (201, 91, 186),  # 13: Magenta
    (204, 204, 204), # 14: Gray
    (255, 255, 255), # 15: White
]

# ---------------------------------------------------------------------------
# Minimal Zero-Dependency PNG Reader / Writer
# ---------------------------------------------------------------------------

def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def write_png_rgb(path: str, width: int, height: int, pixels):
    """Write 24-bit RGB PNG. pixels is list of (r, g, b) tuples of len w*h."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0
        row_start = y * width
        for x in range(width):
            r, g, b = pixels[row_start + x]
            raw.extend((r & 0xFF, g & 0xFF, b & 0xFF))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(_png_chunk(b"IHDR", ihdr))
        f.write(_png_chunk(b"IDAT", idat))
        f.write(_png_chunk(b"IEND", b""))


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png_rgb(path: str):
    """Read PNG (color types 2=RGB, 6=RGBA, 3=Indexed) -> (w, h, [(r,g,b), ...])."""
    with open(path, "rb") as f:
        sig = f.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Not a valid PNG: {path}")
        width = height = bit_depth = color_type = 0
        plte = []
        idat_chunks = []
        while True:
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            length, tag = struct.unpack(">I4s", hdr)
            data = f.read(length)
            f.read(4)  # CRC
            if tag == b"IHDR":
                width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", data)
            elif tag == b"PLTE":
                for i in range(0, len(data), 3):
                    plte.append((data[i], data[i + 1], data[i + 2]))
            elif tag == b"IDAT":
                idat_chunks.append(data)
            elif tag == b"IEND":
                break

    if bit_depth != 8:
        raise ValueError(f"Unsupported bit_depth={bit_depth} in {path}")

    bpp = {2: 3, 6: 4, 3: 1}.get(color_type)
    if bpp is None:
        raise ValueError(f"Unsupported color_type={color_type} in {path}")

    raw = zlib.decompress(b"".join(idat_chunks))
    stride = width * bpp
    recon = bytearray(height * stride)
    pos = 0
    for y in range(height):
        flt = raw[pos]
        pos += 1
        row_out = y * stride
        for i in range(stride):
            x_byte = raw[pos + i]
            a = recon[row_out + i - bpp] if i >= bpp else 0
            b = recon[row_out - stride + i] if y > 0 else 0
            c = recon[row_out - stride + i - bpp] if (y > 0 and i >= bpp) else 0
            if flt == 0:
                val = x_byte
            elif flt == 1:
                val = (x_byte + a) & 0xFF
            elif flt == 2:
                val = (x_byte + b) & 0xFF
            elif flt == 3:
                val = (x_byte + ((a + b) >> 1)) & 0xFF
            elif flt == 4:
                val = (x_byte + _paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unsupported PNG filter {flt} in {path}")
            recon[row_out + i] = val
        pos += stride

    pixels = []
    if color_type == 2:
        for i in range(0, len(recon), 3):
            pixels.append((recon[i], recon[i + 1], recon[i + 2]))
    elif color_type == 6:
        for i in range(0, len(recon), 4):
            pixels.append((recon[i], recon[i + 1], recon[i + 2]))
    elif color_type == 3:
        for idx in recon:
            pixels.append(plte[idx] if idx < len(plte) else (0, 0, 0))
    return width, height, pixels


def nearest_msx_color(rgb) -> int:
    r, g, b = rgb
    best_i = 1
    best_d = 1 << 30
    for i in range(1, 16):
        pr, pg, pb = MSX_PALETTE[i]
        d = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
        if d < best_d:
            best_d = d
            best_i = i
    return best_i


# ---------------------------------------------------------------------------
# Strict 2-Color Horizontal Line Validator
# ---------------------------------------------------------------------------

def validate_strict_2color_horizontal(path: str):
    """
    Validates that every horizontal scanline (entire row) in the PNG
    contains at most 2 distinct RGB colors. Aborts build immediately on violation.
    """
    w, h, pixels = read_png_rgb(path)
    for y in range(h):
        row = pixels[y * w : (y + 1) * w]
        unique_colors = set(row)
        if len(unique_colors) > 2:
            print(
                f"STRICT 2-COLOR VALIDATION ERROR: {path} at Y={y} "
                f"has {len(unique_colors)} colors (max 2 allowed per horizontal line).",
                file=sys.stderr,
            )
            sys.exit(1)
    return w, h, pixels


# ---------------------------------------------------------------------------
# Default Pixel Art & JSON Asset Generators
# ---------------------------------------------------------------------------

def _make_canvas(w: int, h: int, bg_idx: int = 1):
    bg = MSX_PALETTE[bg_idx]
    return [bg] * (w * h)


def _put_8x8(canvas, cw, tx, ty, rows, fg_idx, bg_idx):
    fg = MSX_PALETTE[fg_idx]
    bg = MSX_PALETTE[bg_idx]
    for y in range(8):
        bits = rows[y]
        for x in range(8):
            c = fg if (bits & (0x80 >> x)) else bg
            canvas[(ty * 8 + y) * cw + (tx * 8 + x)] = c


def _put_8x8_multicolor(canvas, cw, tx, ty, pattern_rows, color_rows):
    for y in range(8):
        bits = pattern_rows[y]
        col = color_rows[y]
        fg = MSX_PALETTE[(col >> 4) & 0x0F]
        bg = MSX_PALETTE[col & 0x0F]
        for x in range(8):
            c = fg if (bits & (0x80 >> x)) else bg
            canvas[(ty * 8 + y) * cw + (tx * 8 + x)] = c


# Compact 8x8 ASCII bitmap font (32..95)
FONT_8X8_GLYPHS = {
    " ": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    "!": [0x18, 0x18, 0x18, 0x18, 0x18, 0x00, 0x18, 0x00],
    "-": [0x00, 0x00, 0x00, 0x7E, 0x00, 0x00, 0x00, 0x00],
    ".": [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x00],
    ":": [0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x00, 0x00],
    "/": [0x06, 0x0C, 0x18, 0x30, 0x60, 0x40, 0x00, 0x00],
    "[": [0x3C, 0x30, 0x30, 0x30, 0x30, 0x30, 0x3C, 0x00],
    "]": [0x3C, 0x0C, 0x0C, 0x0C, 0x0C, 0x0C, 0x3C, 0x00],
    "(": [0x0C, 0x18, 0x30, 0x30, 0x30, 0x18, 0x0C, 0x00],
    ")": [0x30, 0x18, 0x0C, 0x0C, 0x0C, 0x18, 0x30, 0x00],
    "+": [0x00, 0x18, 0x18, 0x7E, 0x18, 0x18, 0x00, 0x00],
    "*": [0x00, 0x66, 0x3C, 0xFF, 0x3C, 0x66, 0x00, 0x00],
    ">": [0x60, 0x30, 0x18, 0x0C, 0x18, 0x30, 0x60, 0x00],
    "0": [0x3C, 0x66, 0x6E, 0x76, 0x66, 0x66, 0x3C, 0x00],
    "1": [0x18, 0x38, 0x18, 0x18, 0x18, 0x18, 0x7E, 0x00],
    "2": [0x3C, 0x66, 0x06, 0x1C, 0x30, 0x60, 0x7E, 0x00],
    "3": [0x3C, 0x66, 0x06, 0x1C, 0x06, 0x66, 0x3C, 0x00],
    "4": [0x0C, 0x1C, 0x3C, 0x6C, 0x7E, 0x0C, 0x0C, 0x00],
    "5": [0x7E, 0x60, 0x7C, 0x06, 0x06, 0x66, 0x3C, 0x00],
    "6": [0x3C, 0x60, 0x7C, 0x66, 0x66, 0x66, 0x3C, 0x00],
    "7": [0x7E, 0x06, 0x0C, 0x18, 0x30, 0x30, 0x30, 0x00],
    "8": [0x3C, 0x66, 0x66, 0x3C, 0x66, 0x66, 0x3C, 0x00],
    "9": [0x3C, 0x66, 0x66, 0x3E, 0x06, 0x0C, 0x38, 0x00],
    "A": [0x18, 0x3C, 0x66, 0x7E, 0x66, 0x66, 0x66, 0x00],
    "B": [0x7C, 0x66, 0x66, 0x7C, 0x66, 0x66, 0x7C, 0x00],
    "C": [0x3C, 0x66, 0x60, 0x60, 0x60, 0x66, 0x3C, 0x00],
    "D": [0x78, 0x6C, 0x66, 0x66, 0x66, 0x6C, 0x78, 0x00],
    "E": [0x7E, 0x60, 0x60, 0x7C, 0x60, 0x60, 0x7E, 0x00],
    "F": [0x7E, 0x60, 0x60, 0x7C, 0x60, 0x60, 0x60, 0x00],
    "G": [0x3C, 0x66, 0x60, 0x6E, 0x66, 0x66, 0x3E, 0x00],
    "H": [0x66, 0x66, 0x66, 0x7E, 0x66, 0x66, 0x66, 0x00],
    "I": [0x3C, 0x18, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00],
    "J": [0x1E, 0x0C, 0x0C, 0x0C, 0x6C, 0x6C, 0x38, 0x00],
    "K": [0x66, 0x6C, 0x78, 0x70, 0x78, 0x6C, 0x66, 0x00],
    "L": [0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x7E, 0x00],
    "M": [0x63, 0x77, 0x7F, 0x6B, 0x63, 0x63, 0x63, 0x00],
    "N": [0x66, 0x76, 0x7E, 0x7E, 0x6E, 0x66, 0x66, 0x00],
    "O": [0x3C, 0x66, 0x66, 0x66, 0x66, 0x66, 0x3C, 0x00],
    "P": [0x7C, 0x66, 0x66, 0x7C, 0x60, 0x60, 0x60, 0x00],
    "Q": [0x3C, 0x66, 0x66, 0x66, 0x6A, 0x6C, 0x36, 0x00],
    "R": [0x7C, 0x66, 0x66, 0x7C, 0x6C, 0x66, 0x66, 0x00],
    "S": [0x3C, 0x66, 0x60, 0x3C, 0x06, 0x66, 0x3C, 0x00],
    "T": [0x7E, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x00],
    "U": [0x66, 0x66, 0x66, 0x66, 0x66, 0x66, 0x3C, 0x00],
    "V": [0x66, 0x66, 0x66, 0x66, 0x66, 0x3C, 0x18, 0x00],
    "W": [0x63, 0x63, 0x63, 0x6B, 0x7F, 0x77, 0x63, 0x00],
    "X": [0x66, 0x66, 0x3C, 0x18, 0x3C, 0x66, 0x66, 0x00],
    "Y": [0x66, 0x66, 0x66, 0x3C, 0x18, 0x18, 0x18, 0x00],
    "Z": [0x7E, 0x06, 0x0C, 0x18, 0x30, 0x60, 0x7E, 0x00],
    "c": [0x3C, 0x42, 0x99, 0xA1, 0xA1, 0x99, 0x42, 0x3C],  # coin icon
}


def ensure_default_assets(root: str):
    """Create all MASTER_SPEC.md assets if missing so the repo builds cleanly."""
    # 1. Common HUD Font (128x32 = 16x4 tiles = 64 ASCII chars 32..95)
    font_path = os.path.join(root, "assets/common/font_hud.png")
    if not os.path.exists(font_path):
        w, h = 128, 32
        c = _make_canvas(w, h, 1)
        for code in range(32, 96):
            ch = chr(code)
            glyph = FONT_8X8_GLYPHS.get(ch, FONT_8X8_GLYPHS[" "])
            tx = (code - 32) % 16
            ty = (code - 32) // 16
            _put_8x8(c, w, tx, ty, glyph, 15, 1)
        write_png_rgb(font_path, w, h, c)

    # 2. MODE 1: g1_sidescroll
    # tiles_bg.png: 16x8 tiles (128x64), STRICT 2 colors per horizontal scanline!
    # Row 0 (y=0..7): sky=5, fg=15 (cloud)
    # Row 1 (y=8..15): sky=5, fg=12 (hill/bush)
    # Row 2 (y=16..23): sky=5, fg=10 (question block)
    # Row 3 (y=24..31): sky=5, fg=6 (brick/ground)
    # Row 4 (y=32..39): sky=5, fg=2 (pipe)
    # Row 5 (y=40..47): sky=5, fg=11 (castle/flag)
    # Row 6 (y=48..55): sky=1, fg=4 (underground brick)
    # Row 7 (y=56..63): sky=5, fg=14 (stair/empty block)
    g1_bg = os.path.join(root, "assets/g1_sidescroll/tiles_bg.png")
    if not os.path.exists(g1_bg):
        w, h = 128, 64
        c = _make_canvas(w, h, 5)
        # Fill row 6 with black sky for underground
        for y in range(48, 56):
            for x in range(w):
                c[y * w + x] = MSX_PALETTE[1]
        patterns = [
            (0, 0, [0x00, 0x0E, 0x1F, 0x3F, 0x7F, 0xFF, 0x7E, 0x00], 15, 5), # Cloud L
            (1, 0, [0x1C, 0x3E, 0x7F, 0xFF, 0xFF, 0xFF, 0xFF, 0x00], 15, 5), # Cloud M
            (2, 0, [0x00, 0x70, 0xF8, 0xFC, 0xFE, 0xFF, 0x7E, 0x00], 15, 5), # Cloud R
            (0, 1, [0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF], 12, 5), # Hill
            (1, 1, [0x00, 0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0x7E, 0x00], 12, 5), # Bush
            (0, 2, [0x7E, 0x81, 0x99, 0xA5, 0x89, 0x99, 0x81, 0x7E], 10, 5), # ? Block
            (0, 3, [0xFF, 0x88, 0x88, 0xFF, 0xFF, 0x22, 0x22, 0xFF], 6, 5),  # Brick
            (1, 3, [0xFE, 0xFF, 0xFF, 0xEE, 0xFF, 0xFB, 0xFF, 0x7E], 6, 5),  # Ground
            (0, 4, [0xFF, 0xC3, 0xDF, 0xDF, 0xFF, 0x7E, 0x7E, 0x7E], 2, 5),  # Pipe top L
            (1, 4, [0xFF, 0xF3, 0xFB, 0xFB, 0xFF, 0x7E, 0x7E, 0x7E], 2, 5),  # Pipe body
            (0, 5, [0x18, 0x3C, 0x7E, 0xFF, 0x18, 0x18, 0x18, 0x18], 11, 5), # Flag/Pole
            (0, 6, [0xFF, 0x88, 0x88, 0xFF, 0xFF, 0x22, 0x22, 0xFF], 4, 1),  # UG Brick
            (0, 7, [0x7E, 0xFF, 0xC3, 0xC3, 0xC3, 0xC3, 0xFF, 0x7E], 14, 5), # Empty/Stair
        ]
        for tx, ty, pat, fg, bg in patterns:
            _put_8x8(c, w, tx, ty, pat, fg, bg)
        write_png_rgb(g1_bg, w, h, c)

    g1_en = os.path.join(root, "assets/g1_sidescroll/tiles_enemies.png")
    if not os.path.exists(g1_en):
        # 16x16 Goomba (ty=0..1, color 6) + 16x16 Koopa (ty=2..3, color 2)
        # Separated vertically so every horizontal scanline has <= 2 colors!
        w, h = 64, 32
        c = _make_canvas(w, h, 5)
        # Goomba frame 0 (tx=0..1, ty=0..1)
        _put_8x8(c, w, 0, 0, [0x03, 0x0F, 0x1F, 0x3B, 0x79, 0x7F, 0x7F, 0x3F], 6, 5)
        _put_8x8(c, w, 1, 0, [0xC0, 0xF0, 0xF8, 0xDC, 0x9E, 0xFE, 0xFE, 0xFC], 6, 5)
        _put_8x8(c, w, 0, 1, [0x0F, 0x0F, 0x07, 0x0F, 0x1F, 0x1F, 0x0E, 0x00], 6, 5)
        _put_8x8(c, w, 1, 1, [0xF0, 0xF0, 0xE0, 0xF0, 0xF8, 0xF8, 0x70, 0x00], 6, 5)
        # Koopa frame 0 (tx=0..1, ty=2..3)
        _put_8x8(c, w, 0, 2, [0x00, 0x07, 0x0F, 0x0D, 0x0F, 0x1F, 0x3F, 0x7F], 2, 5)
        _put_8x8(c, w, 1, 2, [0x00, 0x00, 0x80, 0xC0, 0xE0, 0xF0, 0xF8, 0xFC], 2, 5)
        _put_8x8(c, w, 0, 3, [0x7F, 0x3F, 0x1F, 0x1E, 0x1C, 0x3C, 0x38, 0x00], 2, 5)
        _put_8x8(c, w, 1, 3, [0xFC, 0xF8, 0xF0, 0x70, 0x38, 0x3C, 0x1C, 0x00], 2, 5)
        write_png_rgb(g1_en, w, h, c)

    g1_sp = os.path.join(root, "assets/g1_sidescroll/sprites.png")
    if not os.path.exists(g1_sp):
        w, h = 128, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x3C, 0x7E, 0x7E, 0x7C, 0x3C, 0x7E, 0x66, 0x66], 8, 1)
        write_png_rgb(g1_sp, w, h, c)

    g1_json = os.path.join(root, "assets/g1_sidescroll/world_1_1.json")
    if not os.path.exists(g1_json):
        # Full 212-tile World 1-1 layout + 16-tile underground bonus
        pipes = [
            {"x": 28, "h": 2, "warp": False},
            {"x": 38, "h": 3, "warp": False},
            {"x": 46, "h": 4, "warp": False},
            {"x": 57, "h": 4, "warp": True},
            {"x": 163, "h": 2, "exit": True},
            {"x": 179, "h": 2, "warp": False},
        ]
        gaps = [[69, 70], [86, 88], [153, 154]]
        blocks = [
            {"x": 16, "y": 9, "type": "q_coin"},
            {"x": 20, "y": 9, "type": "brick"},
            {"x": 21, "y": 9, "type": "q_power"},
            {"x": 22, "y": 9, "type": "brick"},
            {"x": 23, "y": 9, "type": "q_coin"},
            {"x": 24, "y": 9, "type": "brick"},
            {"x": 22, "y": 5, "type": "q_coin"},
            {"x": 64, "y": 8, "type": "hidden_1up"},
            {"x": 77, "y": 9, "type": "brick"},
            {"x": 78, "y": 9, "type": "q_power"},
            {"x": 79, "y": 9, "type": "brick"},
            {"x": 80, "y": 5, "type": "brick"},
            {"x": 91, "y": 5, "type": "brick"},
            {"x": 94, "y": 9, "type": "brick_10coin"},
            {"x": 100, "y": 9, "type": "brick"},
            {"x": 101, "y": 9, "type": "brick_star"},
            {"x": 106, "y": 9, "type": "q_coin"},
            {"x": 109, "y": 9, "type": "q_coin"},
            {"x": 109, "y": 5, "type": "q_power"},
            {"x": 112, "y": 9, "type": "q_coin"},
            {"x": 129, "y": 5, "type": "q_coin"},
            {"x": 130, "y": 5, "type": "q_coin"},
            {"x": 168, "y": 9, "type": "brick"},
            {"x": 169, "y": 9, "type": "brick"},
            {"x": 170, "y": 9, "type": "q_coin"},
            {"x": 171, "y": 9, "type": "brick"},
        ]
        enemies = [
            {"x": 22, "y": 13, "type": "goomba"},
            {"x": 40, "y": 13, "type": "goomba"},
            {"x": 51, "y": 13, "type": "goomba"},
            {"x": 52, "y": 13, "type": "goomba"},
            {"x": 80, "y": 5, "type": "goomba"},
            {"x": 82, "y": 5, "type": "goomba"},
            {"x": 97, "y": 13, "type": "goomba"},
            {"x": 98, "y": 13, "type": "goomba"},
            {"x": 107, "y": 13, "type": "koopa"},
            {"x": 114, "y": 13, "type": "goomba"},
            {"x": 115, "y": 13, "type": "goomba"},
            {"x": 124, "y": 13, "type": "goomba"},
            {"x": 125, "y": 13, "type": "goomba"},
            {"x": 128, "y": 13, "type": "goomba"},
            {"x": 129, "y": 13, "type": "goomba"},
            {"x": 174, "y": 13, "type": "goomba"},
            {"x": 175, "y": 13, "type": "goomba"},
        ]
        with open(g1_json, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "length_tiles": 212,
                    "underground_tiles": 16,
                    "goal_x": 198,
                    "castle_x": 204,
                    "pipes": pipes,
                    "gaps": gaps,
                    "blocks": blocks,
                    "enemies": enemies,
                },
                f,
                indent=2,
            )

    # 3. MODE 2: g2_vscroll
    g2_mnt = os.path.join(root, "assets/g2_vscroll/tiles_mountain.png")
    if not os.path.exists(g2_mnt):
        w, h = 64, 32
        c = _make_canvas(w, h, 1)
        # Ice block (multicolor 8x1), Hard ice, Conveyor, Unbreakable rock
        _put_8x8_multicolor(
            c, w, 0, 0,
            [0xFF, 0xFF, 0xBD, 0xFF, 0xDB, 0xFF, 0x7E, 0xFF],
            [0x31, 0x21, 0xC1, 0x21, 0x31, 0x21, 0xC1, 0x21],
        )
        _put_8x8_multicolor(
            c, w, 1, 0,
            [0xFF, 0xFF, 0xE7, 0xFF, 0xBD, 0xFF, 0xFF, 0xFF],
            [0x71, 0x51, 0x41, 0x51, 0x71, 0x51, 0x41, 0x41],
        )
        _put_8x8_multicolor(
            c, w, 2, 0,
            [0xFF, 0xAA, 0x55, 0xFF, 0xFF, 0xAA, 0x55, 0xFF],
            [0xE1, 0xB1, 0xA1, 0x61, 0xE1, 0xB1, 0xA1, 0x61],
        )
        write_png_rgb(g2_mnt, w, h, c)

    g2_dyn = os.path.join(root, "assets/g2_vscroll/tiles_dynamic.png")
    if not os.path.exists(g2_dyn):
        # STRICT 2 colors per horizontal line (stacked by tile row)!
        w, h = 64, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x00, 0x3C, 0x7E, 0xFF, 0xFF, 0x7E, 0x00, 0x00], 15, 1) # Cloud (ty=0)
        _put_8x8(c, w, 0, 1, [0x3C, 0x7E, 0xFF, 0xDF, 0xFF, 0x7E, 0x3C, 0x00], 7, 1)  # Topi  (ty=1)
        _put_8x8(c, w, 0, 2, [0xFF, 0xFF, 0xBD, 0xFF, 0xFF, 0xBD, 0xFF, 0xFF], 7, 1)  # Ice block repair (ty=2)
        write_png_rgb(g2_dyn, w, h, c)

    g2_sp = os.path.join(root, "assets/g2_vscroll/sprites.png")
    if not os.path.exists(g2_sp):
        w, h = 128, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x3C, 0x7E, 0xFF, 0xDB, 0x7E, 0x3C, 0x66, 0x66], 5, 1)
        write_png_rgb(g2_sp, w, h, c)

    g2_json = os.path.join(root, "assets/g2_vscroll/mountain_1.json")
    if not os.path.exists(g2_json):
        floors = []
        for fl in range(1, 9):
            ftype = "ice" if fl <= 2 else ("hard" if fl <= 4 else ("conveyor" if fl <= 6 else "rock"))
            floors.append({"floor": fl, "y_px": (fl - 1) * 40, "type": ftype})
        vegetables = [
            {"name": "eggplant", "score": 300, "x": 64, "y": 360},
            {"name": "carrot", "score": 500, "x": 160, "y": 390},
            {"name": "cabbage", "score": 800, "x": 96, "y": 420},
            {"name": "corn", "score": 1200, "x": 144, "y": 445},
            {"name": "turnip", "score": 1500, "x": 80, "y": 470},
            {"name": "tomato", "score": 2000, "x": 168, "y": 495},
            {"name": "watermelon", "score": 2500, "x": 112, "y": 515},
            {"name": "white_turnip", "score": 3000, "x": 128, "y": 535},
        ]
        with open(g2_json, "w", encoding="utf-8") as f:
            json.dump({"max_y": 560, "bonus_time_sec": 40, "floors": floors, "vegetables": vegetables}, f, indent=2)

    # 4. MODE 3: g3_pseudo3d
    g3_corr = os.path.join(root, "assets/g3_pseudo3d/corridor_base.png")
    if not os.path.exists(g3_corr):
        w, h = 64, 64
        c = _make_canvas(w, h, 1)
        for y in range(h):
            for x in range(w):
                if x % 8 == 0 or y % 8 == 0:
                    c[y * w + x] = MSX_PALETTE[4]
                elif (x // 8 + y // 8) % 2 == 0:
                    c[y * w + x] = MSX_PALETTE[5]
        write_png_rgb(g3_corr, w, h, c)

    g3_wall = os.path.join(root, "assets/g3_pseudo3d/wall_targets.png")
    if not os.path.exists(g3_wall):
        w, h = 64, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x3C, 0x7E, 0xFF, 0xE7, 0xE7, 0xFF, 0x7E, 0x3C], 8, 1)
        write_png_rgb(g3_wall, w, h, c)

    g3_sp = os.path.join(root, "assets/g3_pseudo3d/sprites_3d.png")
    if not os.path.exists(g3_sp):
        # 4 slots of 16x16 sprites (64x16)
        w, h = 64, 16
        c = _make_canvas(w, h, 1)
        for slot in range(4):
            ox = slot * 16
            col = [8, 15, 7, 10][slot]
            for y in range(16):
                for x in range(16):
                    if 2 <= x <= 13 and 2 <= y <= 13 and ((x - 8) ** 2 + (y - 8) ** 2 <= 36):
                        c[y * w + (ox + x)] = MSX_PALETTE[col]
        write_png_rgb(g3_sp, w, h, c)

    g3_json = os.path.join(root, "assets/g3_pseudo3d/stage2_rooms.json")
    if not os.path.exists(g3_json):
        rooms = [
            {"room": 1, "cores": 1, "turrets": 2, "barrier": False, "roller": False, "time_limit": 0},
            {"room": 2, "cores": 2, "turrets": 0, "barrier": True,  "roller": False, "time_limit": 0},
            {"room": 3, "cores": 2, "turrets": 0, "barrier": False, "roller": True,  "time_limit": 45},
            {"room": 4, "cores": 3, "turrets": 2, "barrier": True,  "roller": False, "time_limit": 0},
            {"room": 5, "boss": "GARAF", "sensors": 2, "sensor_hp": 24, "core_hp": 48},
        ]
        with open(g3_json, "w", encoding="utf-8") as f:
            json.dump({"rooms": rooms}, f, indent=2)

    # 5. MODE 4: g4_gridpuzzle
    g4_board = os.path.join(root, "assets/g4_gridpuzzle/tiles_board.png")
    if not os.path.exists(g4_board):
        w, h = 64, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x7E], 10, 1) # Ingot
        _put_8x8(c, w, 1, 0, [0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0x7E, 0x3C], 15, 1) # Post
        write_png_rgb(g4_board, w, h, c)

    g4_sp = os.path.join(root, "assets/g4_gridpuzzle/sprites.png")
    if not os.path.exists(g4_sp):
        w, h = 64, 32
        c = _make_canvas(w, h, 1)
        _put_8x8(c, w, 0, 0, [0x3C, 0x7E, 0xDB, 0xFF, 0xFF, 0x7E, 0x3C, 0x00], 8, 1)
        write_png_rgb(g4_sp, w, h, c)

    g4_json = os.path.join(root, "assets/g4_gridpuzzle/stages.json")
    if not os.path.exists(g4_json):
        stages = [
            {"stage": 1, "shape": "HEART", "ingots": 24, "reversible": False, "holes": 2, "rubber": 0, "unira": 2},
            {"stage": 2, "shape": "FISH",  "ingots": 28, "reversible": False, "holes": 2, "rubber": 4, "unira": 3},
            {"stage": 3, "shape": "CROWN", "ingots": 30, "reversible": True,  "holes": 3, "rubber": 2, "unira": 4},
            {"stage": 4, "shape": "STAR",  "ingots": 32, "reversible": True,  "holes": 6, "rubber": 2, "unira": 4},
            {"stage": 5, "shape": "BONUS", "ingots": 36, "reversible": False, "holes": 0, "rubber": 0, "unira": 0, "time_sec": 30},
        ]
        with open(g4_json, "w", encoding="utf-8") as f:
            json.dump({"grid_cols": 11, "grid_rows": 9, "stages": stages}, f, indent=2)


# ---------------------------------------------------------------------------
# Preshift, Perspective, and Nearest-Neighbor Sprite Scaling Generators
# ---------------------------------------------------------------------------

def generate_preshifted_16x16(pixels, img_w, tile_x, tile_y, bg_color_idx):
    """
    Generate 8 horizontal preshift phases (x_sub = 0..7) for a 16x16 (2x2 tile)
    object into a 24x16 (3x2 tile) PGT + CT buffer.
    """
    pgt_shifts = []
    ct_shifts = []
    for shift in range(8):
        # 3 tiles wide x 2 tiles high = 6 tiles * 8 bytes = 48 bytes
        pgt = [0] * 48
        ct = [0] * 48
        for py in range(16):
            row_bits = 0
            fg_idx = bg_color_idx
            for px in range(16):
                col = nearest_msx_color(pixels[(tile_y * 8 + py) * img_w + (tile_x * 8 + px)])
                if col != bg_color_idx:
                    fg_idx = col
                    row_bits |= 1 << (23 - (px + shift))
            col_byte = ((fg_idx & 0x0F) << 4) | (bg_color_idx & 0x0F)
            ty = py // 8
            y_in_t = py % 8
            for tx in range(3):
                t_idx = ty * 3 + tx
                byte_val = (row_bits >> ((2 - tx) * 8)) & 0xFF
                pgt[t_idx * 8 + y_in_t] = byte_val
                ct[t_idx * 8 + y_in_t] = col_byte
        pgt_shifts.append(pgt)
        ct_shifts.append(ct)
    return pgt_shifts, ct_shifts


def generate_perspective_corridor_8phase(corr_w, corr_h, corr_pixels):
    """
    Compute 8-phase perspective PNT tile indices (16x16 left-half symmetric,
    mirrored at runtime to 32x16) converging toward vanishing point (128, 88).
    """
    phases = []
    for phase in range(8):
        grid = []
        for ty in range(16):
            sy = ty * 8 + 4
            dy = abs(sy - 88) + 8
            depth = (256 * 8 // dy + phase) & 7
            for tx in range(16):
                sx = tx * 8 + 4
                is_wall = abs(sx - 128) > (dy + 16)
                tile_id = (0x20 + depth) if is_wall else (0x10 + (depth & 3))
                grid.append(tile_id)
        phases.append(grid)
    return phases


def generate_scaled_sprites_3d(sp_w, sp_h, sp_pixels):
    """
    From 16x16 sprite slots in sprites_3d.png, generate 16x16 (near),
    12x12 (mid), and 8x8 (far) nearest-neighbor 1-bit patterns (32 bytes per 16x16 SGT).
    """
    num_slots = sp_w // 16
    results = []
    for slot in range(num_slots):
        ox = slot * 16
        slot_sizes = {}
        for target_sz in (16, 12, 8):
            sgt = [0] * 32
            pad = (16 - target_sz) // 2
            for y in range(target_sz):
                src_y = (y * 16) // target_sz
                for x in range(target_sz):
                    src_x = (x * 16) // target_sz
                    col = nearest_msx_color(sp_pixels[src_y * sp_w + (ox + src_x)])
                    if col != 1:  # non-black
                        dx = x + pad
                        dy = y + pad
                        quad = (0 if dx < 8 else 2) + (0 if dy < 8 else 1)
                        bit = 0x80 >> (dx & 7)
                        sgt[quad * 8 + (dy & 7)] |= bit
            slot_sizes[target_sz] = sgt
        results.append(slot_sizes)
    return results


def _fmt_c_array(name: str, data, c_type="const uint8_t", per_line=16) -> str:
    lines = [f"{c_type} {name}[{len(data)}] = {{"]
    for i in range(0, len(data), per_line):
        chunk = ", ".join(f"0x{b:02X}" for b in data[i : i + per_line])
        lines.append(f"    {chunk},")
    lines.append("};")
    return "\n".join(lines)


def build_all(root: str, out_dir: str, verify_only: bool = False):
    ensure_default_assets(root)

    # Strict 2-color horizontal line validation
    strict_targets = [
        os.path.join(root, "assets/g1_sidescroll/tiles_bg.png"),
        os.path.join(root, "assets/g1_sidescroll/tiles_enemies.png"),
        os.path.join(root, "assets/g2_vscroll/tiles_dynamic.png"),
    ]
    for path in strict_targets:
        validate_strict_2color_horizontal(path)

    print("[build_all_assets] Strict 2-color horizontal line validation PASSED.")
    if verify_only:
        return

    os.makedirs(out_dir, exist_ok=True)

    # 1. Font HUD header
    fw, fh, fp = read_png_rgb(os.path.join(root, "assets/common/font_hud.png"))
    font_bytes = []
    for code in range(64):
        tx = code % 16
        ty = code // 16
        for py in range(8):
            b = 0
            for px in range(8):
                if nearest_msx_color(fp[(ty * 8 + py) * fw + (tx * 8 + px)]) != 1:
                    b |= 0x80 >> px
            font_bytes.append(b)
    with open(os.path.join(out_dir, "assets_common.h"), "w", encoding="utf-8") as f:
        f.write("#ifndef ASSETS_COMMON_H\n#define ASSETS_COMMON_H\n#include <stdint.h>\n\n")
        f.write(_fmt_c_array("ASSET_FONT_HUD_PGT", font_bytes) + "\n\n#endif\n")

    # 2. G1 preshifted enemy (Goomba & Koopa) + World 1-1 JSON summary arrays
    ew, eh, ep = read_png_rgb(os.path.join(root, "assets/g1_sidescroll/tiles_enemies.png"))
    goomba_pgt, goomba_ct = generate_preshifted_16x16(ep, ew, 0, 0, 5)
    koopa_pgt, koopa_ct = generate_preshifted_16x16(ep, ew, 0, 2, 5)
    with open(os.path.join(root, "assets/g1_sidescroll/world_1_1.json"), "r", encoding="utf-8") as jf:
        w11 = json.load(jf)

    with open(os.path.join(out_dir, "assets_g1.h"), "w", encoding="utf-8") as f:
        f.write("#ifndef ASSETS_G1_H\n#define ASSETS_G1_H\n#include <stdint.h>\n\n")
        for s in range(8):
            f.write(_fmt_c_array(f"G1_GOOMBA_PGT_S{s}", goomba_pgt[s]) + "\n")
        f.write(_fmt_c_array("G1_GOOMBA_CT", goomba_ct[0]) + "\n")
        for s in range(8):
            f.write(_fmt_c_array(f"G1_KOOPA_PGT_S{s}", koopa_pgt[s]) + "\n")
        f.write(_fmt_c_array("G1_KOOPA_CT", koopa_ct[0]) + "\n")
        f.write(f"#define G1_WORLD_LEN_TILES {w11['length_tiles']}\n")
        f.write(f"#define G1_GOAL_X_TILES {w11['goal_x']}\n")
        f.write("#endif\n")

    # 3. G2 preshifted dynamic cloud/Topi + mountain_1.json
    dw, dh, dp = read_png_rgb(os.path.join(root, "assets/g2_vscroll/tiles_dynamic.png"))
    topi_pgt, topi_ct = generate_preshifted_16x16(dp, dw, 0, 0, 1)
    with open(os.path.join(out_dir, "assets_g2.h"), "w", encoding="utf-8") as f:
        f.write("#ifndef ASSETS_G2_H\n#define ASSETS_G2_H\n#include <stdint.h>\n\n")
        for s in range(8):
            f.write(_fmt_c_array(f"G2_TOPI_PGT_S{s}", topi_pgt[s]) + "\n")
        f.write(_fmt_c_array("G2_TOPI_CT", topi_ct[0]) + "\n")
        f.write("#endif\n")

    # 4. G3 8-phase perspective corridor + 3-stage scaled sprites
    cw, ch, cp = read_png_rgb(os.path.join(root, "assets/g3_pseudo3d/corridor_base.png"))
    phases = generate_perspective_corridor_8phase(cw, ch, cp)
    sw, sh, sp = read_png_rgb(os.path.join(root, "assets/g3_pseudo3d/sprites_3d.png"))
    scaled = generate_scaled_sprites_3d(sw, sh, sp)
    with open(os.path.join(out_dir, "assets_g3.h"), "w", encoding="utf-8") as f:
        f.write("#ifndef ASSETS_G3_H\n#define ASSETS_G3_H\n#include <stdint.h>\n\n")
        for p_idx, grid in enumerate(phases):
            f.write(_fmt_c_array(f"G3_CORRIDOR_PHASE_{p_idx}", grid) + "\n")
        for s_idx, sz_map in enumerate(scaled):
            for sz in (16, 12, 8):
                f.write(_fmt_c_array(f"G3_SPRITE{s_idx}_SZ{sz}", sz_map[sz]) + "\n")
        f.write("#endif\n")

    # 5. G4 stages metadata header
    with open(os.path.join(root, "assets/g4_gridpuzzle/stages.json"), "r", encoding="utf-8") as jf:
        g4_st = json.load(jf)
    with open(os.path.join(out_dir, "assets_g4.h"), "w", encoding="utf-8") as f:
        f.write("#ifndef ASSETS_G4_H\n#define ASSETS_G4_H\n#include <stdint.h>\n\n")
        f.write(f"#define G4_GRID_COLS {g4_st['grid_cols']}\n")
        f.write(f"#define G4_GRID_ROWS {g4_st['grid_rows']}\n")
        f.write("#endif\n")

    print(f"[build_all_assets] Generated all C asset headers in {out_dir}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--out", default="include/generated")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    build_all(args.root, args.out, args.verify_only)


if __name__ == "__main__":
    main()
