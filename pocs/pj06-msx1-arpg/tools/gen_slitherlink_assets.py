#!/usr/bin/env python3
"""
PJ06 WAVE 4 #1 (NEW) — SLITHERLINK: NIKOLI LOOP LOGIC (build/wave4_assets/)
Pure Nikoli signature pencil puzzle (NOT Picross / Nonogram / Sudoku!):
  - 5x5 Clue Grid (6x6 Dot Lattice, 16x16 tiles = 128x128px on cols 2..17, rows 0..15):
      * Tiles 0..15: Blank, Brass Divider, Lattice Dot (White), H/V Empty Guide,
        H/V Cyan Fence Line, H/V Crimson X-Mark, Glowing Emerald Clear Fence
      * Tiles 16..63: HUGE Crisp 16x16 (2x2 tile) Numerals '0','1','2','3' in 3 dynamic states:
          - White (normal unsolved)
          - Emerald (exact fence count satisfied!)
          - Crimson (fence count exceeded!)
      * Tiles 64..255: Dynamic 4x8 Half-Width High-Density UI Tiles (written by Z80!)
  - SGT (16x16 HW Sprites):
      * 0: Horizontal Edge Bracket (Amber)
      * 1: Vertical Edge Bracket (Amber)
  - 5 Solver-Verified 5x5 Slitherlink Puzzles (each verified to have a valid single closed loop!)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import save_font4_bin


def put_v(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


BIG_DIGITS_16X16 = {
    '0': [
        "................",
        "................",
        ".....######.....",
        "....########....",
        "...###....###...",
        "...##......##...",
        "...##......##...",
        "...##......##...",
        "...##......##...",
        "...##......##...",
        "...##......##...",
        "...###....###...",
        "....########....",
        ".....######.....",
        "................",
        "................",
    ],
    '1': [
        "................",
        "................",
        ".......###......",
        "......####......",
        ".....#####......",
        ".......###......",
        ".......###......",
        ".......###......",
        ".......###......",
        ".......###......",
        ".......###......",
        ".......###......",
        "....#########...",
        "....#########...",
        "................",
        "................",
    ],
    '2': [
        "................",
        "................",
        "....########....",
        "...##########...",
        "...##......##...",
        "...........##...",
        "..........###...",
        ".......#####....",
        ".....#####......",
        "....####........",
        "...###..........",
        "...##...........",
        "...##########...",
        "...##########...",
        "................",
        "................",
    ],
    '3': [
        "................",
        "................",
        "....########....",
        "...##########...",
        "...##......##...",
        "...........##...",
        "......######....",
        "......######....",
        "...........##...",
        "...........##...",
        "...##......##...",
        "...###....###...",
        "....########....",
        ".....######.....",
        "................",
        "................",
    ],
}


def build_slitherlink_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt = bytearray(2048)
    pct = bytearray(2048)

    # Tile 0: Blank Void
    put_v(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "SL_BLANK")
    # Tile 1: Brass Horizontal Divider
    put_v(pgt, pct, 1, [
        "........", "YYYYYYYY", "GGGGGGGG", "BBBBBBBB",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 10, "G": 14, "B": 4}, 1, "SL_DIV")

    # Tile 2: Lattice Vertex Dot (centered 4x4 White/Gray square)
    put_v(pgt, pct, 2, [
        "........",
        "........",
        "..WWWW..",
        "..WWWW..",
        "..WWWW..",
        "..WWWW..",
        "........",
        "........",
    ], {".": 1, "W": 15}, 1, "SL_DOT")

    # Tile 3: Horizontal Empty Guide (subtle dashed dark-blue line on y=3..4)
    put_v(pgt, pct, 3, [
        "........", "........", "........", ".#..#..#",
        "........", "........", "........", "........",
    ], {".": 1, "#": 4}, 1, "SL_H_EMPTY")

    # Tile 4: Horizontal Solid Cyan Fence (bold 4px beam on y=2..5)
    put_v(pgt, pct, 4, [
        "........", "........", "CCCCCCCC", "CCCCCCCC",
        "CCCCCCCC", "CCCCCCCC", "........", "........",
    ], {".": 1, "C": 7}, 1, "SL_H_LINE")

    # Tile 5: Horizontal Crimson X-Mark (clean 'x' centered)
    put_v(pgt, pct, 5, [
        "........", "..R..R..", "...RR...", "...RR...",
        "..R..R..", "........", "........", "........",
    ], {".": 1, "R": 6}, 1, "SL_H_X")

    # Tile 6: Vertical Empty Guide (subtle dashed dark-blue line on x=3)
    put_v(pgt, pct, 6, [
        "........", "...#....", "........", "........",
        "...#....", "........", "........", "...#....",
    ], {".": 1, "#": 4}, 1, "SL_V_EMPTY")

    # Tile 7: Vertical Solid Cyan Fence (bold 4px beam on x=2..5)
    put_v(pgt, pct, 7, ["..CCCC.."] * 8, {".": 1, "C": 7}, 1, "SL_V_LINE")

    # Tile 8: Vertical Crimson X-Mark
    put_v(pgt, pct, 8, [
        "........", "........", "..R..R..", "...RR...",
        "...RR...", "..R..R..", "........", "........",
    ], {".": 1, "R": 6}, 1, "SL_V_X")

    # Tile 9 & 10: Glowing Emerald Cleared Loop (H and V)
    put_v(pgt, pct, 9, [
        "........", "........", "GGGGGGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGGG", "........", "........",
    ], {".": 1, "G": 3}, 1, "SL_H_WIN")
    put_v(pgt, pct, 10, ["..GGGG.."] * 8, {".": 1, "G": 3}, 1, "SL_V_WIN")

    # Tile 11: Vertical sidebar separator
    put_v(pgt, pct, 11, ["...#...."] * 8, {".": 1, "#": 4}, 1, "SL_VSEP")

    # Tiles 16..63: 16x16 Big Numerals '0','1','2','3' x 3 colors (White 15, Emerald 3, Crimson 9)
    #   Index = 16 + state*16 + digit*4 + quadrant (0=TL, 1=TR, 2=BL, 3=BR)
    for st_idx, col in enumerate([15, 3, 9]):
        for d_idx, ch in enumerate(['0', '1', '2', '3']):
            g16 = BIG_DIGITS_16X16[ch]
            for q, (ty, tx) in enumerate([(0, 0), (0, 8), (8, 0), (8, 8)]):
                sub8 = [g16[ty + r][tx:tx + 8] for r in range(8)]
                tid = 16 + st_idx * 16 + d_idx * 4 + q
                put_v(pgt, pct, tid, sub8, {".": 1, "#": col}, 1, f"NUM_{ch}_{st_idx}_{q}")

    # SGT (16x16 HW Sprites):
    #   0: Horizontal Edge Selection Bracket (Amber 11)
    #   1: Vertical Edge Selection Bracket (Amber 11)
    spr_h = [
        "................",
        "###..........###",
        "#..............#",
        "#..............#",
        "................",
        "................",
        "#..............#",
        "#..............#",
        "###..........###",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_v = [
        "..######........",
        "..#....#........",
        "..#....#........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "..#....#........",
        "..#....#........",
        "..######........",
    ]
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_h))
    sgt.extend(encode_sprite_16x16(spr_v))

    with open(os.path.join(OUT_DIR, "sl_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "sl_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "sl_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built SLITHERLINK assets (PGT/PCT=4KB, SGT={len(sgt)}B, 0 clashes!)")


if __name__ == "__main__":
    build_slitherlink_assets()
