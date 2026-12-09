#!/usr/bin/env python3
"""
PJ06-TETRIS V3b (MSX2 SCREEN 5 + VS CPU Edition) Asset Extension
Generates build/assets/sc5_blocks8_v3b.bin (384B = 96x8px 4bpp strip for VRAM Page 1 y=272):
  0: Empty Black (8x8)
  1..7: 7 Clean V1-style Guideline 8x8px Blocks (I, O, T, S, Z, J, L-Orange!)
  8: Ghost Piece (8x8 crisp corner brackets)
  9: Line-Clear / Lock-Delay Flash Block (8x8 White)
  10: Used-HOLD Dimmed Mini-Block (8x8 Gray)
  11: Garbage Line Block (8x8 Solid Silver-Gray for VS CPU)
"""
import os
from gen_tetris_assets_v3_sc5 import OUT_DIR, pack_4bpp, make_block_8

def make_block_8_ext(col, style):
    g = [[1]*8 for _ in range(8)]
    if style == "ghost":
        for y in range(7):
            for x in range(7):
                if (y in (0, 6) and x in (0, 1, 5, 6)) or (x in (0, 6) and y in (0, 1, 5, 6)):
                    g[y][x] = col
        return g
    if style == "flash":
        for y in range(7):
            for x in range(7):
                if y in (0, 1, 5, 6) or x in (0, 1, 5, 6) or (y == 3 and x == 3):
                    g[y][x] = col
        return g
    if style == "garbage":
        # Distinct solid silver-gray block with dark inner frame
        for y in range(7):
            for x in range(7):
                if y in (0, 6) or x in (0, 6):
                    g[y][x] = 14
                elif 2 <= y <= 4 and 2 <= x <= 4:
                    g[y][x] = 14
        return g
    return make_block_8(col, style)

def generate():
    cols = [7, 11, 13, 3, 9, 5, 8]
    blocks8 = [make_block_8(1, "empty")]
    for c in cols:
        blocks8.append(make_block_8(c, "norm"))
    blocks8.append(make_block_8_ext(14, "ghost"))    # 8
    blocks8.append(make_block_8_ext(15, "flash"))    # 9
    blocks8.append(make_block_8(14, "dim"))          # 10
    blocks8.append(make_block_8_ext(14, "garbage"))  # 11

    strip8 = [[1]*(len(blocks8)*8) for _ in range(8)]
    for i, blk in enumerate(blocks8):
        for y in range(8):
            for x in range(8):
                strip8[y][i*8 + x] = blk[y][x]
    out_path = os.path.join(OUT_DIR, "sc5_blocks8_v3b.bin")
    with open(out_path, "wb") as f:
        f.write(pack_4bpp(strip8))
    print(f"Generated {out_path} ({len(blocks8)*4*8}B, {len(blocks8)} blocks x 8x8)")

if __name__ == "__main__":
    generate()
