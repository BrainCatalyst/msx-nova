#!/usr/bin/env python3
"""
ANCHORZ FIELD MSX2 — Zero-Dependency Asset & Preview Generator
Generates:
  1. src/assets_data.h  (V9938 16-color palette, 8x8 font, 64-dir sin/cos LUT, Stage 1 96x96 map)
  2. build/preview_screen5.png (256x212 native & 512x424 2x pixel-accurate MSX2 SCREEN 5 preview)
"""

import math
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "src")
BUILD_DIR = os.path.join(ROOT, "build")
os.makedirs(SRC_DIR, exist_ok=True)
os.makedirs(BUILD_DIR, exist_ok=True)

# V9938 9-bit RGB (0..7) palette: Monotone + Tactical Accent Color
PALETTE_V9938 = [
    (0, 0, 0),  # 0: Deep Ink / Transparent
    (1, 1, 1),  # 1: Charcoal Ink (text, borders, mountain ridges)
    (2, 2, 2),  # 2: Slate Gray (OOB hatching, deep shadow)
    (4, 4, 4),  # 3: Mid Gray (UI shadow, subtle grid)
    (5, 5, 5),  # 4: Light Gray (panel fill)
    (6, 6, 5),  # 5: Warm LCD Paper (neutral claimable land)
    (7, 7, 7),  # 6: Pure White (highlights, inverted text)
    (1, 4, 7),  # 7: 1P Cobalt (1P territory fill)
    (0, 2, 5),  # 8: 1P Deep Blue (1P border / machine)
    (7, 2, 2),  # 9: 2P Crimson (2P/CPU territory fill)
    (4, 1, 1),  # 10: 2P Dark Red (2P border / machine)
    (7, 5, 0),  # 11: Tactical Amber (active anchor line, aim ray)
    (7, 7, 2),  # 12: Signal Gold (flying anchor, S/M/L pips, item)
    (1, 3, 4),  # 13: Steel Teal (water: sea/river/lake)
    (3, 5, 6),  # 14: Foam Cyan (water shoreline)
    (3, 3, 2),  # 15: Olive Umber (mountain obstacle)
]

PALETTE_RGB8 = [
    (r * 255 // 7, g * 255 // 7, b * 255 // 7)
    for (r, g, b) in PALETTE_V9938
]

# Crisp slim 4x7 / 5x7 bitmap font (left-aligned in 5 bits 0x80..0x08 so bit 0x04 is always spacing!)
# Gives a sharp, condensed, modern retro proportion with zero right-edge clipping.
FONT_5X7 = {
    ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00],
    '!': [0x40,0x40,0x40,0x40,0x40,0x00,0x40,0x00],
    '%': [0x88,0x10,0x20,0x40,0x88,0x00,0x00,0x00],
    '(': [0x20,0x40,0x40,0x40,0x40,0x40,0x20,0x00],
    ')': [0x40,0x20,0x20,0x20,0x20,0x20,0x40,0x00],
    '+': [0x00,0x20,0x20,0xF8,0x20,0x20,0x00,0x00],
    '-': [0x00,0x00,0x00,0xF0,0x00,0x00,0x00,0x00],
    '.': [0x00,0x00,0x00,0x00,0x00,0x40,0x40,0x00],
    '/': [0x10,0x10,0x20,0x20,0x40,0x80,0x80,0x00],
    ':': [0x00,0x40,0x40,0x00,0x40,0x40,0x00,0x00],
    '>': [0x80,0x40,0x20,0x10,0x20,0x40,0x80,0x00],
    '0': [0x60,0x90,0x90,0x90,0x90,0x90,0x60,0x00],
    '1': [0x40,0xC0,0x40,0x40,0x40,0x40,0xE0,0x00],
    '2': [0x60,0x90,0x10,0x20,0x40,0x80,0xF0,0x00],
    '3': [0xE0,0x10,0x10,0x60,0x10,0x10,0xE0,0x00],
    '4': [0x20,0x60,0xA0,0xA0,0xF0,0x20,0x20,0x00],
    '5': [0xF0,0x80,0xE0,0x10,0x10,0x90,0x60,0x00],
    '6': [0x60,0x80,0xE0,0x90,0x90,0x90,0x60,0x00],
    '7': [0xF0,0x10,0x20,0x20,0x40,0x40,0x40,0x00],
    '8': [0x60,0x90,0x90,0x60,0x90,0x90,0x60,0x00],
    '9': [0x60,0x90,0x90,0x70,0x10,0x10,0x60,0x00],
    'A': [0x60,0x90,0x90,0xF0,0x90,0x90,0x90,0x00],
    'B': [0xE0,0x90,0x90,0xE0,0x90,0x90,0xE0,0x00],
    'C': [0x70,0x80,0x80,0x80,0x80,0x80,0x70,0x00],
    'D': [0xE0,0x90,0x90,0x90,0x90,0x90,0xE0,0x00],
    'E': [0xF0,0x80,0x80,0xE0,0x80,0x80,0xF0,0x00],
    'F': [0xF0,0x80,0x80,0xE0,0x80,0x80,0x80,0x00],
    'G': [0x70,0x80,0x80,0xB0,0x90,0x90,0x70,0x00],
    'H': [0x90,0x90,0x90,0xF0,0x90,0x90,0x90,0x00],
    'I': [0xE0,0x40,0x40,0x40,0x40,0x40,0xE0,0x00],
    'J': [0x30,0x10,0x10,0x10,0x90,0x90,0x60,0x00],
    'K': [0x90,0xA0,0xC0,0xC0,0xA0,0x90,0x90,0x00],
    'L': [0x80,0x80,0x80,0x80,0x80,0x80,0xF0,0x00],
    'M': [0x88,0xD8,0xA8,0xA8,0x88,0x88,0x88,0x00],
    'N': [0x90,0xD0,0xB0,0xB0,0x90,0x90,0x90,0x00],
    'O': [0x60,0x90,0x90,0x90,0x90,0x90,0x60,0x00],
    'P': [0xE0,0x90,0x90,0xE0,0x80,0x80,0x80,0x00],
    'Q': [0x60,0x90,0x90,0x90,0xB0,0xA0,0x50,0x00],
    'R': [0xE0,0x90,0x90,0xE0,0xA0,0x90,0x90,0x00],
    'S': [0x70,0x80,0x80,0x60,0x10,0x10,0xE0,0x00],
    'T': [0xF8,0x20,0x20,0x20,0x20,0x20,0x20,0x00],
    'U': [0x90,0x90,0x90,0x90,0x90,0x90,0x60,0x00],
    'V': [0x90,0x90,0x90,0x90,0x90,0x60,0x60,0x00],
    'W': [0x88,0x88,0x88,0xA8,0xA8,0xD8,0x88,0x00],
    'X': [0x90,0x90,0x60,0x60,0x60,0x90,0x90,0x00],
    'Y': [0x88,0x88,0x50,0x20,0x20,0x20,0x20,0x00],
    'Z': [0xF0,0x10,0x20,0x40,0x80,0x80,0xF0,0x00],
}

# Logical cell types (4-bit)
CELL_OOB = 0
CELL_LAND = 1
CELL_WATER = 2
CELL_MOUNTAIN = 3
CELL_P1 = 4
CELL_P2 = 5
CELL_ANCHOR = 6
CELL_ITEM = 7


def build_stage1_map():
    """Build Stage 1 (96x96) inspired by Anchorz Field manual p.6-7:
    - Outer border OOB margin (4 cells on left/top/bottom, shaped coastline bottom-right)
    - 1P starting base at bottom-left, 2P/CPU starting base at top-right
    - Central river flowing from right-middle toward center (can be crossed!)
    - Two mountain ranges (top-left & mid-left)
    - Item point in upper-center
    """
    W, H = 96, 96
    grid = [[CELL_LAND for _ in range(W)] for _ in range(H)]

    # Outer OOB frame (2 cells)
    for y in range(H):
        for x in range(W):
            if x < 2 or x >= W - 2 or y < 2 or y >= H - 2:
                grid[y][x] = CELL_OOB

    # Sea bay at bottom-right (like manual p.6-7)
    for y in range(64, H - 2):
        for x in range(58, W - 2):
            if (x - 58) + (y - 64) > 22:
                grid[y][x] = CELL_WATER

    # Winding river from mid-right toward center (can be spanned by anchor!)
    for x in range(36, W - 2):
        ry = int(42 + 4 * math.sin((x - 36) * 0.14))
        for dy in range(-2, 3):
            if 2 <= ry + dy < H - 2:
                grid[ry + dy][x] = CELL_WATER

    # Upper mountain ridge
    for y in range(18, 26):
        for x in range(28, 56):
            dx = (x - 42) / 14.0
            dy = (y - 22) / 4.0
            if dx * dx + dy * dy <= 1.0:
                grid[y][x] = CELL_MOUNTAIN

    # Lower-left mountain ridge
    for y in range(52, 62):
        for x in range(10, 30):
            dx = (x - 20) / 10.0
            dy = (y - 57) / 5.0
            if dx * dx + dy * dy <= 1.0:
                grid[y][x] = CELL_MOUNTAIN

    # 1P Base (Bottom-Left)
    for y in range(74, 94):
        for x in range(2, 24):
            if grid[y][x] == CELL_LAND:
                grid[y][x] = CELL_P1

    # 2P / CPU Base (Top-Right)
    for y in range(2, 22):
        for x in range(72, 94):
            if grid[y][x] == CELL_LAND:
                grid[y][x] = CELL_P2

    # Item Point
    grid[14][20] = CELL_ITEM
    grid[76][48] = CELL_ITEM

    return grid


def write_assets_header(grid):
    W, H = 96, 96
    # Pack 2 cells per byte (high nibble = even x, low nibble = odd x)
    packed = []
    for y in range(H):
        for x in range(0, W, 2):
            hi = grid[y][x] & 0x0F
            lo = grid[y][x + 1] & 0x0F
            packed.append((hi << 4) | lo)

    # 64-direction sin/cos LUT scaled by 127 (signed int8)
    cos_lut = [int(round(math.cos(i * 2.0 * math.pi / 64.0) * 127.0)) for i in range(64)]
    sin_lut = [int(round(math.sin(i * 2.0 * math.pi / 64.0) * 127.0)) for i in range(64)]

    # Flatten ASCII 32..95 font
    font_bytes = []
    for code in range(32, 96):
        ch = chr(code)
        rows = FONT_5X7.get(ch, [0] * 8)
        font_bytes.extend(rows)

    h_path = os.path.join(SRC_DIR, "assets_data.h")
    with open(h_path, "w", encoding="utf-8") as f:
        f.write("/* Auto-generated by tools/gen_assets.py — DO NOT EDIT BY HAND */\n")
        f.write("#ifndef ASSETS_DATA_H\n#define ASSETS_DATA_H\n\n")
        f.write("#include <stdint.h>\n\n")
        f.write("extern const uint8_t PALETTE_DATA[32];\n")
        f.write("extern const int8_t COS_LUT[64];\n")
        f.write("extern const int8_t SIN_LUT[64];\n")
        f.write("extern const uint8_t FONT_8X8[512];\n")
        f.write("extern const uint8_t STAGE1_MAP[4608];\n\n")
        f.write("#endif /* ASSETS_DATA_H */\n")

    c_path = os.path.join(SRC_DIR, "assets_data.c")
    with open(c_path, "w", encoding="utf-8") as f:
        f.write("/* Auto-generated by tools/gen_assets.py — DO NOT EDIT BY HAND */\n")
        f.write('#include "assets_data.h"\n\n')

        f.write("/* V9938 16-color palette (2 bytes/color: (R<<4)|B, G) */\n")
        f.write("const uint8_t PALETTE_DATA[32] = {\n")
        for idx, (r, g, b) in enumerate(PALETTE_V9938):
            f.write(f"    0x{(r << 4) | b:02X}, 0x{g:02X}, /* {idx:2d}: RGB({r},{g},{b}) */\n")
        f.write("};\n\n")

        f.write("/* 64-direction trig LUT (signed -127..127) */\n")
        f.write("const int8_t COS_LUT[64] = {\n    ")
        f.write(", ".join(str(v) for v in cos_lut))
        f.write("\n};\n")
        f.write("const int8_t SIN_LUT[64] = {\n    ")
        f.write(", ".join(str(v) for v in sin_lut))
        f.write("\n};\n\n")

        f.write("/* 8x8 monochrome font for ASCII 32..95 (512 bytes) */\n")
        f.write("const uint8_t FONT_8X8[512] = {\n")
        for i in range(0, len(font_bytes), 16):
            chunk = ", ".join(f"0x{b:02X}" for b in font_bytes[i:i+16])
            f.write(f"    {chunk},\n")
        f.write("};\n\n")

        f.write("/* Stage 1 packed 96x96 map (4 bits/cell = 4608 bytes) */\n")
        f.write("const uint8_t STAGE1_MAP[4608] = {\n")
        for i in range(0, len(packed), 16):
            chunk = ", ".join(f"0x{b:02X}" for b in packed[i:i+16])
            f.write(f"    {chunk},\n")
        f.write("};\n")
    print(f"Wrote {h_path} & {c_path} ({len(packed)}B map, {len(font_bytes)}B font)")


def save_png(path, width, height, fb_indices, scale=1):
    """Write an RGB PNG using Python stdlib zlib + struct only."""
    sw, sh = width * scale, height * scale
    raw = bytearray()
    for y in range(height):
        row = bytearray([0])  # filter type 0
        for x in range(width):
            r, g, b = PALETTE_RGB8[fb_indices[y][x] & 0x0F]
            for _ in range(scale):
                row.extend((r, g, b))
        for _ in range(scale):
            raw.extend(row)

    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", sw, sh, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print(f"Wrote {path} ({sw}x{sh})")


def render_preview(grid):
    """Render pixel-accurate 256x212 MSX2 SCREEN 5 mockup."""
    W, H = 256, 212
    fb = [[1 for _ in range(W)] for _ in range(H)]  # Charcoal ink bg

    def pset(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            fb[y][x] = c

    def rect_fill(x0, y0, w, h, c):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                pset(x, y, c)

    def rect_box(x0, y0, w, h, c):
        for x in range(x0, x0 + w):
            pset(x, y0, c)
            pset(x, y0 + h - 1, c)
        for y in range(y0, y0 + h):
            pset(x0, y, c)
            pset(x0 + w - 1, y, c)

    def draw_line(x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            pset(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def draw_text(x, y, text, fg, bg=None):
        cx = x
        for ch in text.upper():
            rows = FONT_5X7.get(ch, [0] * 8)
            for ry in range(8):
                bits = rows[ry]
                for rx in range(8):
                    if bits & (0x80 >> rx):
                        pset(cx + rx, y + ry, fg)
                    elif bg is not None:
                        pset(cx + rx, y + ry, bg)
            cx += 6

    # Top title bar (compact 8px)
    rect_fill(0, 0, W, 8, 1)
    draw_text(4, 1, "ANCHORZ FIELD MSX2", 6)
    draw_text(132, 1, "STAGE 01", 11)
    draw_text(198, 1, "P1 TURN", 7)

    # Playfield frame (X=2..197, Y=8..203)
    rect_box(2, 8, 196, 196, 6)
    rect_box(3, 9, 194, 194, 1)

    # Render 96x96 map into 192x192 at (4, 10)
    for gy in range(96):
        for gx in range(96):
            cell = grid[gy][gx]
            px = 4 + gx * 2
            py = 10 + gy * 2
            if cell == CELL_OOB:
                c0 = 2 if ((gx + gy) & 1) == 0 else 1
                rect_fill(px, py, 2, 2, c0)
            elif cell == CELL_LAND:
                # Subtle LCD paper + faint dot grid every 8 cells
                rect_fill(px, py, 2, 2, 5)
                if (gx & 7) == 0 and (gy & 7) == 0:
                    pset(px, py, 4)
            elif cell == CELL_WATER:
                rect_fill(px, py, 2, 2, 13)
                if ((gx + gy * 2) & 7) == 0:
                    pset(px, py, 14)
            elif cell == CELL_MOUNTAIN:
                rect_fill(px, py, 2, 2, 15)
                if ((gx ^ gy) & 3) == 0:
                    pset(px, py, 1)
            elif cell == CELL_P1:
                rect_fill(px, py, 2, 2, 7)
                # Border highlight
                if gx > 0 and grid[gy][gx - 1] != CELL_P1 or gy > 0 and grid[gy - 1][gx] != CELL_P1:
                    rect_fill(px, py, 2, 2, 8)
            elif cell == CELL_P2:
                rect_fill(px, py, 2, 2, 9)
                if gx < 95 and grid[gy][gx + 1] != CELL_P2 or gy < 95 and grid[gy + 1][gx] != CELL_P2:
                    rect_fill(px, py, 2, 2, 10)
            elif cell == CELL_ITEM:
                rect_fill(px, py, 2, 2, 12)
                pset(px, py, 11)

    # Demo shot #1 anchor line + aiming ray with S/M/L pips (Manual p.14 style)
    # Machine at (23, 74) -> screen (50, 158)
    mx, my = 4 + 23 * 2, 10 + 74 * 2
    p1x, p1y = 4 + 48 * 2, 10 + 58 * 2
    draw_line(mx, my, p1x, p1y, 11)
    draw_line(mx + 1, my, p1x + 1, p1y, 11)
    rect_fill(p1x - 2, p1y - 2, 5, 5, 12)
    rect_box(p1x - 2, p1y - 2, 5, 5, 1)

    # Aim ray from p1x, p1y toward upper-left with S / M / L markers
    angle = -2.35
    for dist, is_sel in ((22, False), (38, True), (54, False)):
        tx = int(p1x + math.cos(angle) * dist)
        ty = int(p1y + math.sin(angle) * dist)
        if is_sel:
            rect_box(tx - 3, ty - 3, 7, 7, 11)
            rect_fill(tx - 1, ty - 1, 3, 3, 12)
        else:
            rect_fill(tx - 1, ty - 1, 3, 3, 1)
            pset(tx, ty, 12)

    # Anchor Machine sprite at (mx, my)
    rect_fill(mx - 4, my - 4, 9, 9, 1)
    rect_fill(mx - 3, my - 3, 7, 7, 8)
    rect_fill(mx - 2, my - 2, 5, 5, 7)
    pset(mx, my, 6)

    # Right HUD Panel (X=200..253, Y=8..203)
    rect_fill(200, 8, 54, 196, 4)
    rect_box(200, 8, 54, 196, 6)
    rect_box(201, 9, 52, 194, 1)

    # Wind Compass Box
    draw_text(206, 13, "WIND", 1)
    rect_fill(207, 22, 40, 32, 5)
    rect_box(207, 22, 40, 32, 1)
    # Compass circle + NE arrow
    cx, cy = 227, 38
    for a in range(32):
        rad = a * 2 * math.pi / 32
        pset(int(cx + math.cos(rad) * 12), int(cy + math.sin(rad) * 12), 3)
    draw_line(cx - 6, cy + 5, cx + 7, cy - 6, 11)
    draw_line(cx - 5, cy + 5, cx + 7, cy - 5, 1)
    rect_fill(cx + 5, cy - 7, 4, 4, 12)
    # Wind power bar
    draw_text(206, 57, "STR", 1)
    for i in range(3):
        c = 11 if i < 2 else 3
        rect_fill(226 + i * 8, 58, 6, 5, c)
        rect_box(226 + i * 8, 58, 6, 5, 1)

    # 1P Area %
    rect_fill(204, 68, 46, 22, 5)
    rect_box(204, 68, 46, 22, 1)
    rect_fill(205, 69, 44, 8, 7)
    draw_text(207, 70, "1P", 6)
    draw_text(215, 80, "05%", 8)

    # Tug-of-war gauge
    rect_fill(204, 94, 46, 10, 5)
    rect_box(204, 94, 46, 10, 1)
    rect_fill(205, 95, 12, 8, 7)
    rect_fill(237, 95, 12, 8, 9)

    # 2P Area %
    rect_fill(204, 108, 46, 22, 5)
    rect_box(204, 108, 46, 22, 1)
    rect_fill(205, 109, 44, 8, 9)
    draw_text(207, 110, "CPU", 6)
    draw_text(215, 120, "05%", 10)

    # Turn & Shot box
    rect_fill(204, 134, 46, 26, 5)
    rect_box(204, 134, 46, 26, 1)
    draw_text(207, 137, "TRN 01", 1)
    draw_text(207, 148, "SHT 2/3", 11)

    # Charge S/M/L box
    rect_fill(204, 164, 46, 36, 5)
    rect_box(204, 164, 46, 36, 1)
    draw_text(207, 167, "CHARGE", 1)
    draw_text(209, 178, "S", 3)
    rect_fill(220, 176, 12, 10, 11)
    draw_text(223, 178, "M", 1)
    draw_text(237, 178, "L", 3)
    draw_text(207, 190, "NORMAL", 1)

    # Bottom status bar
    rect_fill(0, 204, W, 8, 1)
    draw_text(4, 205, "L/R:AIM  U/D:PWR  SPACE:FIRE", 6)

    save_png(os.path.join(BUILD_DIR, "preview_screen5_1x.png"), W, H, fb, scale=1)
    save_png(os.path.join(BUILD_DIR, "preview_screen5.png"), W, H, fb, scale=2)


if __name__ == "__main__":
    grid = build_stage1_map()
    write_assets_header(grid)
    render_preview(grid)
