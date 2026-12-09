#!/usr/bin/env python3
"""
PJ06-TETRIS V3 (MSX2 SCREEN 5: 256x212, 16 colors) Asset Pipeline
Generates:
  1. build/assets/sc5_blocks10.bin (550B = 110x10px 4bpp strip for VRAM Page 1 y=256):
       0: Empty Black (10x10)
       1..7: 7 Clean V1-style Guideline 10x10px Blocks (I, O, T, S, Z, J, L-Orange!)
       8: Ghost Piece (10x10 crisp corner brackets)
       9: Lock-Delay Flash Block (10x10 White)
       10: Used-HOLD Dimmed Block (10x10 Gray)
  2. build/assets/sc5_blocks8.bin (288B = 72x8px 4bpp strip for VRAM Page 1 y=272):
       0: Empty Black (8x8)
       1..7: 7 Clean V1-style Guideline 8x8px Mini-Blocks (for HOLD & NEXT 3)
       8: Used-HOLD Dimmed Mini-Block (8x8 Gray)
  3. build/assets/sc5_title_banner.bin (8192B = 256x64px 4bpp Title Banner):
       Full-width 256x64px Multi-Color 3D "TETRIS" Logo + MSX2 SC5 Subtitle
"""
import os
import struct
import zlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "build", "assets")
os.makedirs(OUT_DIR, exist_ok=True)

# MSX2 V9938 RGB333 Palette (0..7 per channel)
PAL_RGB333 = [
    (0, 0, 0),  # 0: Transparent / Black
    (0, 0, 0),  # 1: Pitch Black (Well & Frameless Windows)
    (1, 1, 4),  # 2: Deep Navy Blue (Off-board Panel Background)
    (2, 7, 3),  # 3: S-Piece Light Green
    (1, 2, 6),  # 4: Accent Blue (Bezel shadow)
    (2, 4, 7),  # 5: J-Piece Royal Blue
    (1, 1, 3),  # 6: Dark Navy (Pause curtain)
    (2, 7, 7),  # 7: I-Piece Vivid Cyan
    (7, 4, 1),  # 8: L-Piece True Orange!
    (7, 2, 2),  # 9: Z-Piece Vivid Red
    (6, 5, 1),  # 10: Gold / Accent
    (7, 7, 2),  # 11: O-Piece Bright Yellow
    (3, 6, 7),  # 12: HUD Cyan
    (6, 2, 7),  # 13: T-Piece Vivid Magenta
    (5, 5, 5),  # 14: Silver / Gray
    (7, 7, 7),  # 15: Pure White
]

PAL_RGB888 = [(r*255//7, g*255//7, b*255//7) for (r, g, b) in PAL_RGB333]

def write_png_rgb(path, w, h, buf):
    def chunk(ctype, cdata):
        c = ctype + cdata
        return struct.pack('>I', len(cdata)) + c + struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y*w*3:(y+1)*w*3])
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b''))

def pack_4bpp(grid):
    # grid[y][x] -> packed 4bpp bytes (2 pixels per byte, high nibble = left pixel)
    out = bytearray()
    for row in grid:
        for x in range(0, len(row), 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x+1] & 0x0F))
    return bytes(out)

def make_block_10(col, style="norm"):
    # Clean V1 aesthetic scaled to 10x10 (9x9 block + 1px dark separator on right & bottom)
    g = [[1]*10 for _ in range(10)]
    if style == "empty":
        return g
    if style == "ghost":
        for y in range(9):
            for x in range(9):
                if (y in (0, 8) and x in (0, 1, 7, 8)) or (x in (0, 8) and y in (0, 1, 7, 8)):
                    g[y][x] = col
        return g
    if style == "flash":
        for y in range(9):
            for x in range(9):
                if y in (0, 1, 7, 8) or x in (0, 1, 7, 8) or (y == 4 and x == 4):
                    g[y][x] = col
        return g
    if style == "dim":
        for y in range(9):
            for x in range(9):
                if y in (0, 8) or x in (0, 8) or ((2 <= y <= 6) and (2 <= x <= 6) and ((x + y) % 2 == 0)):
                    g[y][x] = col
        return g
    # Clean classic flat-color Guideline block (outer 1px border + crisp 5x5 inner core)
    for y in range(9):
        for x in range(9):
            if y in (0, 8) or x in (0, 8):
                g[y][x] = col
            elif 2 <= y <= 6 and 2 <= x <= 6:
                g[y][x] = col
            elif (y == 1 and x == 1) or (y == 7 and x == 7):
                g[y][x] = col
    return g

def make_block_8(col, style="norm"):
    # Clean V1 8x8 mini-block (7x7 block + 1px dark separator)
    g = [[1]*8 for _ in range(8)]
    if style == "empty":
        return g
    if style == "dim":
        for y in range(7):
            for x in range(7):
                if y in (0, 6) or x in (0, 6) or ((2 <= y <= 4) and (2 <= x <= 4) and ((x + y) % 2 == 0)):
                    g[y][x] = col
        return g
    for y in range(7):
        for x in range(7):
            if y in (0, 6) or x in (0, 6) or (2 <= y <= 4 and 2 <= x <= 4):
                g[y][x] = col
            elif (y == 1 and x == 1) or (y == 5 and x == 5):
                g[y][x] = col
    return g

def generate_blocks():
    # Guideline colors: I=7(Cyn), O=11(Yel), T=13(Mag), S=3(Grn), Z=9(Red), J=5(Blu), L=8(Org!)
    cols = [7, 11, 13, 3, 9, 5, 8]

    # 10x10 strip: 11 blocks = 110x10px (55 bytes/row * 10 rows = 550 bytes)
    blocks10 = [make_block_10(1, "empty")]
    for c in cols:
        blocks10.append(make_block_10(c, "norm"))
    blocks10.append(make_block_10(14, "ghost"))
    blocks10.append(make_block_10(15, "flash"))
    blocks10.append(make_block_10(14, "dim"))

    strip10 = [[1]*110 for _ in range(10)]
    for i, blk in enumerate(blocks10):
        for y in range(10):
            for x in range(10):
                strip10[y][i*10 + x] = blk[y][x]
    with open(os.path.join(OUT_DIR, "sc5_blocks10.bin"), "wb") as f:
        f.write(pack_4bpp(strip10))

    # 8x8 strip: 9 blocks = 72x8px (36 bytes/row * 8 rows = 288 bytes)
    blocks8 = [make_block_8(1, "empty")]
    for c in cols:
        blocks8.append(make_block_8(c, "norm"))
    blocks8.append(make_block_8(14, "dim"))

    strip8 = [[1]*72 for _ in range(8)]
    for i, blk in enumerate(blocks8):
        for y in range(8):
            for x in range(8):
                strip8[y][i*8 + x] = blk[y][x]
    with open(os.path.join(OUT_DIR, "sc5_blocks8.bin"), "wb") as f:
        f.write(pack_4bpp(strip8))

    print("Generated sc5_blocks10.bin (550B) & sc5_blocks8.bin (288B)")

BIG_FONT = {
    'T': ["1111111","1111111","..111..","..111..","..111..","..111..","..111.."],
    'E': ["1111111","1111111","11.....","111111.","11.....","1111111","1111111"],
    'R': ["111111.","11...11","11...11","111111.","11..11.","11...11","11...11"],
    'I': [".11111.",".11111.","..111..","..111..","..111..",".11111.",".11111."],
    'S': [".111111","1111111","11.....",".11111.",".....11","1111111","111111."],
}

def generate_title_banner():
    # 256x64px 4bpp MSX2 SCREEN 5 Title Banner (zero attribute constraints!)
    fb = [[1]*256 for _ in range(64)]

    # Metallic top & bottom rails
    for x in range(6, 250):
        fb[2][x] = 12 if (x % 8 != 0) else 15
        fb[3][x] = 15
        fb[4][x] = 4
        fb[58][x] = 4
        fb[59][x] = 15
        fb[60][x] = 12 if (x % 8 != 0) else 15

    # Corner tetromino gems (clean V1 7x7 style in Cyan & True Orange!)
    def draw_gem(gx, gy, col):
        for dy in range(7):
            for dx in range(7):
                if dy in (0, 6) or dx in (0, 6) or (2 <= dy <= 4 and 2 <= dx <= 4):
                    fb[gy + dy][gx + dx] = col
    draw_gem(16, 12, 7); draw_gem(8, 20, 7); draw_gem(16, 20, 7); draw_gem(16, 28, 7)
    draw_gem(232, 12, 8); draw_gem(232, 20, 8); draw_gem(240, 20, 8); draw_gem(232, 28, 8)

    # Giant 3D Multi-Color "TETRIS" Logo (per-pixel shadow + highlight!)
    letters = [
        ('T', 32,  15, 13, 6),   # Magenta
        ('E', 64,  15, 7,  4),   # Cyan
        ('T', 96,  15, 11, 10),  # Yellow
        ('R', 128, 15, 3,  2),   # Green
        ('I', 160, 15, 9,  8),   # Red / Orange shade
        ('S', 192, 15, 5,  4),   # Blue
    ]
    y0 = 10
    for ch, x0, hi, mid, lo in letters:
        pat = BIG_FONT[ch]
        # Subtle 2px drop shadow in dark blue (4)
        for r in range(7):
            for c in range(7):
                if pat[r][c] == '1':
                    px = x0 + 2 + c * 4 + 2
                    py = y0 + r * 4 + 2
                    for dy in range(4):
                        for dx in range(4):
                            if py+dy < 64 and px+dx < 256:
                                fb[py+dy][px+dx] = 4
        for r in range(7):
            for c in range(7):
                if pat[r][c] == '1':
                    px = x0 + 2 + c * 4
                    py = y0 + r * 4
                    for dy in range(4):
                        gy = py + dy
                        col = hi if (dy == 0 and (r == 0 or pat[r-1][c] == '.')) else (lo if gy >= y0 + 22 else mid)
                        for dx in range(3):
                            fb[gy][px + dx] = col
                        if c < 6 and pat[r][c+1] == '1' and dy in (1, 2):
                            fb[gy][px + 3] = col

    # Crisp Subtitle Ribbon using font_slim.bin
    with open(os.path.join(OUT_DIR, "font_slim.bin"), "rb") as f:
        font = f.read()
    sub = "PJ06  *  MODERN GUIDELINE  *  MSX2 SC5"
    total_w = sum(font[(ord(ch) - 32) * 8] + 1 for ch in sub) - 1
    cx = (256 - total_w) // 2
    cy = 45
    for ch in sub:
        fi = (ord(ch) - 32) * 8
        w = font[fi]
        for row in range(6):
            bits = font[fi + 1 + row]
            col = 15 if row < 2 else 7
            for b in range(w):
                if bits & (0x80 >> b):
                    fb[cy + row][cx + b] = col
        cx += w + 1

    with open(os.path.join(OUT_DIR, "sc5_title_banner.bin"), "wb") as f:
        f.write(pack_4bpp(fb))

    # Preview PNG
    W, H = 512, 128
    buf = bytearray(W * H * 3)
    for y in range(64):
        for x in range(256):
            r, g, b = PAL_RGB888[fb[y][x]]
            for dy in range(2):
                off0 = (y*2 + dy) * W * 3
                for dx in range(2):
                    off = off0 + (x*2 + dx) * 3
                    buf[off]=r; buf[off+1]=g; buf[off+2]=b
    write_png_rgb(os.path.join(BASE_DIR, "build", "preview_v3_banner.png"), W, H, buf)
    print("Generated sc5_title_banner.bin (8192B) + preview_v3_banner.png")

if __name__ == "__main__":
    generate_blocks()
    generate_title_banner()
