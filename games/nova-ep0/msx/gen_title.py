#!/usr/bin/env python3
"""
Generate clean, classic MSX1 SCREEN 2 golden-serif Title Logo (Bank 0, rows 0..7)
for "ADVENTURES OF NORA / ARCADIA RUINS" on a pure black background.
"""
import os

BLACK = 1
MGREEN = 2
LGREEN = 3
DYELLOW = 10
LYELLOW = 11
WHITE = 15

W, H = 256, 64  # 32x8 tiles (Bank 0)
canvas = [[BLACK for _ in range(W)] for _ in range(H)]


def pset(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        canvas[y][x] = c


def fill_rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            pset(xx, yy, c)


# --- 1. Crisp 7x7 serif-style mini font for "ADVENTURES OF" & "ARCADIA RUINS" ---
SERIF_MINI = {
    'V': [
        "111110000011111",
        "011110000011110",
        "011110000011110",
        "001111000111100",
        "001111000111100",
        "000111101111000",
        "000111101111000",
        "000011111110000",
        "000011111110000",
        "000001111100000",
        "000001111100000",
        "000000111000000",
        "000000111000000",
        "000000010000000",
        "000000010000000",
    ],
    'A': [
        "  111  ",
        " 11 11 ",
        " 11 11 ",
        "1111111",
        "11   11",
        "11   11",
        "111 111",
    ],
    'C': [
        " 11111 ",
        "11   11",
        "11     ",
        "11     ",
        "11     ",
        "11   11",
        " 11111 ",
    ],
    'D': [
        "11111  ",
        " 11 11 ",
        " 11  11",
        " 11  11",
        " 11  11",
        " 11 11 ",
        "11111  ",
    ],
    'E': [
        "1111111",
        " 11   1",
        " 1111  ",
        " 1111  ",
        " 11    ",
        " 11   1",
        "1111111",
    ],
    'F': [
        "1111111",
        " 11   1",
        " 1111  ",
        " 1111  ",
        " 11    ",
        " 11    ",
        "1111   ",
    ],
    'I': [
        "11111",
        "  11 ",
        "  11 ",
        "  11 ",
        "  11 ",
        "  11 ",
        "11111",
    ],
    'N': [
        "11   11",
        "111  11",
        "1111 11",
        "11 1111",
        "11  111",
        "11   11",
        "11   11",
    ],
    'O': [
        " 11111 ",
        "11   11",
        "11   11",
        "11   11",
        "11   11",
        "11   11",
        " 11111 ",
    ],
    'R': [
        "111111 ",
        " 11  11",
        " 11  11",
        " 11111 ",
        " 11 11 ",
        " 11  11",
        "111  11",
    ],
    'S': [
        " 111111",
        "11    1",
        " 111   ",
        "   111 ",
        "     11",
        "1    11",
        "111111 ",
    ],
    'T': [
        "1111111",
        "1  11 1",
        "   11  ",
        "   11  ",
        "   11  ",
        "   11  ",
        "  1111 ",
    ],
    'U': [
        "111 111",
        " 11 11 ",
        " 11 11 ",
        " 11 11 ",
        " 11 11 ",
        " 11 11 ",
        "  111  ",
    ],
    'V': [
        "111 111",
        " 11 11 ",
        " 11 11 ",
        " 11 11 ",
        "  111  ",
        "  111  ",
        "   1   ",
    ],
    ' ': [
        "    ",
        "    ",
        "    ",
        "    ",
        "    ",
        "    ",
        "    ",
    ],
}


def draw_serif_mini(text, cy, spacing=2, color=DYELLOW):
    total_w = sum(len(SERIF_MINI[ch][0]) for ch in text) + spacing * (len(text) - 1)
    cx = (W - total_w) // 2
    for ch in text:
        glyph = SERIF_MINI[ch]
        gw = len(glyph[0])
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == '1':
                    pset(cx + rx, cy + ry, color)
        cx += gw + spacing


# Top line: "ADVENTURES OF" (y=6..12)
draw_serif_mini("ADVENTURES OF", cy=6, spacing=2, color=MGREEN)

# --- 2. Huge Fantasy Serif "NORA" (y=18..47, 30px tall!) ---
# 15x15 master serif bitmaps scaled 2x2 = 30x30 per letter
NORA_SERIF = {
    'N': [
        "111110000011111",
        "011111000001110",
        "011111100001110",
        "011101110001110",
        "011101111001110",
        "011100111101110",
        "011100011111110",
        "011100001111110",
        "011100000111110",
        "011100000011110",
        "011100000001110",
        "011100000001110",
        "011100000001110",
        "011100000001110",
        "111110000011111",
    ],
    'O': [
        "000011111110000",
        "001111111111100",
        "011110000011110",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "111100000001111",
        "011110000011110",
        "001111111111100",
        "000011111110000",
    ],
    'R': [
        "111111111110000",
        "011111111111100",
        "011100000011110",
        "011100000001110",
        "011100000001110",
        "011100000011110",
        "011111111111000",
        "011111111100000",
        "011100011110000",
        "011100001111000",
        "011100000111100",
        "011100000011110",
        "011100000001110",
        "011100000001111",
        "111110000011111",
    ],
    'V': [
        "111110000011111",
        "011110000011110",
        "011110000011110",
        "001111000111100",
        "001111000111100",
        "000111101111000",
        "000111101111000",
        "000011111110000",
        "000011111110000",
        "000001111100000",
        "000001111100000",
        "000000111000000",
        "000000111000000",
        "000000010000000",
        "000000010000000",
    ],
    'A': [
        "000001111100000",
        "000011111110000",
        "000111101111000",
        "001111000111100",
        "011110000011110",
        "011100000001110",
        "011100000001110",
        "011111111111110",
        "011111111111110",
        "011100000001110",
        "011100000001110",
        "011100000001110",
        "011100000001110",
        "011100000001110",
        "111110000011111",
    ],
}

letters = ['N', 'O', 'V', 'A']
lw = 30
gap = 12
total_w = len(letters) * lw + (len(letters) - 1) * gap
start_nx = (W - total_w) // 2
start_ny = 17

for li, ch in enumerate(letters):
    ox = start_nx + li * (lw + gap)
    bmp = NORA_SERIF[ch]
    for ry in range(15):
        for rx in range(15):
            if bmp[ry][rx] == '1':
                fill_rect(ox + rx * 2, start_ny + ry * 2, 2, 2, MGREEN)

# Bottom subtitle: "ARCADIA RUINS" (y=52..58)
draw_serif_mini("ARCADIA RUINS", cy=52, spacing=2, color=MGREEN)

# --- 3. Extract & validate SCREEN 2 tiles ---
tile_dict = {}
tiles = []
raw_map = []

for ty in range(8):
    for tx in range(32):
        pat8 = []
        col8 = []
        is_blank = True
        for row in range(8):
            y = ty * 8 + row
            byte_pat = 0
            for bit in range(8):
                if canvas[y][tx * 8 + bit] != BLACK:
                    byte_pat |= (1 << (7 - bit))
            if byte_pat != 0:
                is_blank = False
            pat8.append(byte_pat)
            col8.append((MGREEN << 4) | BLACK)

        if is_blank:
            raw_map.append(-1)
        else:
            key = (tuple(pat8), tuple(col8))
            if key not in tile_dict:
                idx = len(tiles)
                tile_dict[key] = idx
                tiles.append((pat8, col8))
            raw_map.append(tile_dict[key])

print(f"Title Bank 0 unique non-blank tiles: {len(tiles)} (max 255)")
assert len(tiles) <= 255, "Too many tiles!"


def hw_idx(i):
    return i if i < 32 else i + 1


hw_map = [32 if m < 0 else hw_idx(m) for m in raw_map]

out_path = os.path.join(os.path.dirname(__file__), "src", "title_assets.h")
with open(out_path, "w") as f:
    f.write("/* Auto-generated by gen_title.py — MSX1 SCREEN 2 Title Logo */\n")
    f.write("#ifndef TITLE_ASSETS_H\n#define TITLE_ASSETS_H\n\n#include <stdint.h>\n\n")
    f.write(f"#define TITLE_TILE_COUNT {len(tiles)}\n\n")

    f.write("static const uint8_t TITLE_TILE_IDS[TITLE_TILE_COUNT] = {\n    ")
    f.write(", ".join(str(hw_idx(i)) for i in range(len(tiles))))
    f.write("\n};\n\n")

    f.write("static const uint8_t TITLE_PATS[TITLE_TILE_COUNT * 8] = {\n")
    for pat8, _ in tiles:
        f.write("    " + ", ".join(f"0x{b:02X}" for b in pat8) + ",\n")
    f.write("};\n\n")

    f.write("static const uint8_t TITLE_COLS[TITLE_TILE_COUNT * 8] = {\n")
    for _, col8 in tiles:
        f.write("    " + ", ".join(f"0x{b:02X}" for b in col8) + ",\n")
    f.write("};\n\n")

    f.write("static const uint8_t TITLE_MAP[32 * 8] = {\n")
    for ty in range(8):
        row = hw_map[ty * 32 : (ty + 1) * 32]
        f.write("    " + ", ".join(f"{b:3d}" for b in row) + ",\n")
    f.write("};\n\n#endif /* TITLE_ASSETS_H */\n")

print(f"Generated {out_path} ({len(tiles) * 16 + 256 + len(tiles)} bytes)")
