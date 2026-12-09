#!/usr/bin/env python3
"""
PJ06 WAVE 4 #1 — LOGIC CROSS: 10X10 PICROSS (build/wave4_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_nikoli_picross.rom — Nikoli-Style 10x10 Nonogram / Picross Puzzle
    - Unified 3-Bank Tileset (Bank 0 = Bank 1 = Bank 2) for full-height 24-row layout:
        * Cols 0..7,  Rows 4..23: Row Numeric Clues (right-aligned, up to 4 runs!)
        * Cols 8..27, Rows 0..3 : Column Numeric Clues (aligned over every 16x16 cell!)
        * Cols 8..27, Rows 4..23: HUGE 160x160px (10x10 of 16x16px) Architectural Grid
          with bold 5x5 Brass center dividers, Cyan filled blocks & Crimson X-marks!
        * Cols 28..31, Rows 0..23: Live Status Strip (Stage, Progress, Errors, Controls)
    - 6 Hand-Crafted 10x10 Pixel-Art Puzzles (HEART, SWORD, CROWN, ROCKET, CAT, CASTLE)!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_16x16_spr
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def put_16x16(pgt, pct, base_tid, rows16, cmap, bg_col, label):
    assert len(rows16) == 16 and all(len(r) == 16 for r in rows16)
    quads = [
        [r[:8] for r in rows16[:8]],
        [r[8:] for r in rows16[:8]],
        [r[:8] for r in rows16[8:]],
        [r[8:] for r in rows16[8:]],
    ]
    for i, q in enumerate(quads):
        put_chk(pgt, pct, base_tid + i, q, cmap, bg_col, f"{label}_q{i}")


# 6 Classic 10x10 Nonogram Pixel-Art Puzzles (every row/col guaranteed <= 4 runs!)
PUZZLES = [
    ("HEART ", [
        ".###..###.",
        "##########",
        "##########",
        "##########",
        ".########.",
        "..######..",
        "...####...",
        "....##....",
        "..........",
        "..........",
    ]),
    ("CROWN ", [
        "..........",
        "#...##...#",
        "##..##..##",
        "###.##.###",
        "##########",
        "##########",
        ".########.",
        ".########.",
        ".########.",
        "..........",
    ]),
    ("ROCKET", [
        "....##....",
        "...####...",
        "...####...",
        "..######..",
        "..##..##..",
        "..######..",
        ".########.",
        "##.####.##",
        "#...##...#",
        "...#..#...",
    ]),
    ("SWORD ", [
        ".......###",
        "......####",
        ".....###.#",
        "....###...",
        "...###....",
        ".####.....",
        "..###.....",
        ".##.##....",
        "##...#....",
        "##........",
    ]),
    ("CAT   ", [
        ".##....##.",
        ".###..###.",
        ".########.",
        ".##.##.##.",
        ".########.",
        "..##..##..",
        "..######..",
        "...####...",
        "..######..",
        ".########.",
    ]),
    ("CASTLE", [
        "##..##..##",
        "##..##..##",
        "##########",
        ".########.",
        ".##.##.##.",
        ".########.",
        ".###..###.",
        ".###..###.",
        "####..####",
        "####..####",
    ]),
]


def calc_runs(bits):
    runs = []
    cur = 0
    for b in bits:
        if b:
            cur += 1
        elif cur:
            runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
    if not runs:
        runs = [0]
    assert len(runs) <= 4, f"Too many runs ({len(runs)}): {runs}"
    return runs


def build_picross_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)

    # 0: Void Black
    put_chk(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "PC_VOID")

    # 1..3: Grid Frame Borders (Subtle Cobalt/Gray & Bold 5x5 Brass Divider)
    put_chk(pgt, pct, 1, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 10}, 1, "PC_BRASS_H")
    put_chk(pgt, pct, 2, ["...#...."] * 8, {".": 1, "#": 10}, 1, "PC_BRASS_V")
    put_chk(pgt, pct, 3, ["########"] * 8, {".": 1, "#": 7}, 1, "PC_MINI_ON")

    # 16x16 Cell Tiles (4 tiles each):
    #   4..7  : EMPTY cell (dark navy/black interior with crisp Cobalt border!)
    put_16x16(pgt, pct, 4, [
        "BBBBBBBBBBBBBBBB",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "BBBBBBBBBBBBBBBB",
    ], {".": 1, "B": 4}, 1, "PC_CELL_EMP")

    #   8..11 : FILLED cell (bright Electric Cyan beveled block, 0 clash!)
    put_16x16(pgt, pct, 8, [
        "WWWWWWWWWWWWWWWW",
        "W..............W",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C.CCCCCCCCCCCC.C",
        "C..............C",
        "BBBBBBBBBBBBBBBB",
    ], {".": 1, "W": 15, "C": 7, "B": 4}, 1, "PC_CELL_FILL")

    #   12..15: X-MARKED cell (crisp Crimson diagonal X inside dark frame!)
    put_16x16(pgt, pct, 12, [
        "BBBBBBBBBBBBBBBB",
        "B..............B",
        "R..RR......RR..R",
        "R...RR....RR...R",
        "R....RR..RR....R",
        "R.....RRRR.....R",
        "R......RR......R",
        "R......RR......R",
        "R.....RRRR.....R",
        "R....RR..RR....R",
        "R...RR....RR...R",
        "R..RR......RR..R",
        "B..............B",
        "B..............B",
        "B..............B",
        "BBBBBBBBBBBBBBBB",
    ], {".": 1, "B": 4, "R": 8}, 1, "PC_CELL_X")

    #   16..19: SOLVED GLOW cell (vibrant Emerald green block on puzzle clear!)
    put_16x16(pgt, pct, 16, [
        "WWWWWWWWWWWWWWWW",
        "W..............W",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E.EEEEEEEEEEEE.E",
        "E..............E",
        "GGGGGGGGGGGGGGGG",
    ], {".": 1, "W": 15, "E": 3, "G": 2}, 1, "PC_CELL_WIN")

    #   20..23: EMPTY cell with BOLD 5x5 Brass Left/Top Accent (for row 5 / col 5 seam clarity!)
    put_16x16(pgt, pct, 20, [
        "AAAAAAAAAAAAAAAA",
        "A..............A",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "B..............B",
        "BBBBBBBBBBBBBBBB",
    ], {".": 1, "A": 10, "B": 4}, 1, "PC_CELL_EMP_H5")

    #   24..27: Custom compact "10" double-digit tile in 8x8 (White $0F + Amber $0B + Emerald $03)!
    #           Allows displaying clue "10" in a single 8x8 tile cleanly!
    g10 = [
        "........",
        ".#..###.",
        "##.#..#.",
        ".#.#..#.",
        ".#.#..#.",
        ".#.#..#.",
        "###.###.",
        "........",
    ]
    put_chk(pgt, pct, 24, g10, {".": 1, "#": 15}, 1, "PC_10_W")   # White "10"
    put_chk(pgt, pct, 25, g10, {".": 1, "#": 11}, 1, "PC_10_A")   # Amber "10" (active row/col)
    put_chk(pgt, pct, 26, g10, {".": 1, "#": 3},  1, "PC_10_E")   # Emerald "10" (completed line!)

    # Crisp Non-Touching 6x7 ASCII Fonts:
    #   32..95   (+0)  : Pure White ($0F)
    #   128..191 (+96) : Soft Gray ($0E)
    #   192..207       : Digits '0'..'9' in Bright Amber ($0B) for active crosshair clues!
    #   208..223       : Digits '0'..'9' in Emerald ($03) for completed row/col clues!
    stamp_crisp_font(pgt, pct, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt, pct, base_offset=96, fg_col=14, bg_col=1)

    tmp_a_p, tmp_a_c = bytearray(2048), bytearray(2048)
    stamp_crisp_font(tmp_a_p, tmp_a_c, base_offset=0, fg_col=11, bg_col=1)
    pgt[192 * 8 : 202 * 8] = tmp_a_p[48 * 8 : 58 * 8]
    pct[192 * 8 : 202 * 8] = tmp_a_c[48 * 8 : 58 * 8]

    tmp_e_p, tmp_e_c = bytearray(2048), bytearray(2048)
    stamp_crisp_font(tmp_e_p, tmp_e_c, base_offset=0, fg_col=3, bg_col=1)
    pgt[208 * 8 : 218 * 8] = tmp_e_p[48 * 8 : 58 * 8]
    pct[208 * 8 : 218 * 8] = tmp_e_c[48 * 8 : 58 * 8]

    # 16x16 Hardware Cursor Frame Sprite (1 pattern = 32B -> max_spr/line = 1!)
    sp_cur = [
        "#####......#####",
        "#####......#####",
        "##............##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##............##",
        "#####......#####",
        "#####......#####",
    ]
    sgt = make_16x16_spr(sp_cur)

    # Pack 6 Puzzles binary table:
    # Each puzzle = 100 bytes target grid (0/1) + 40 bytes row clues (10x4, right-padded with 0xFF)
    #             + 40 bytes col clues (10x4, bottom-aligned with 0xFF) + 6 bytes title = 186 bytes!
    puz_bin = bytearray()
    for title, rows in PUZZLES:
        assert len(rows) == 10 and all(len(r) == 10 for r in rows)
        grid = [[1 if ch == "#" else 0 for ch in r] for r in rows]
        for r in grid:
            puz_bin.extend(r)
        # Row clues (10 rows x 4 bytes, right-aligned so last slot is closest to grid!)
        for r in grid:
            runs = calc_runs(r)
            pad = [0xFF] * (4 - len(runs)) + runs
            puz_bin.extend(pad)
        # Col clues (10 cols x 4 bytes, bottom-aligned so row 3 is directly above grid!)
        for x in range(10):
            col_bits = [grid[y][x] for y in range(10)]
            runs = calc_runs(col_bits)
            pad = [0xFF] * (4 - len(runs)) + runs
            puz_bin.extend(pad)
        puz_bin.extend(title.encode("ascii"))

    with open(os.path.join(OUT_DIR, "pc_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "pc_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "pc_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "pc_puz.bin"), "wb") as f: f.write(puz_bin)
    print(f"Built LOGIC CROSS 10x10 Picross assets (PGT/PCT=4KB, SGT={len(sgt)}B, 6 Puzzles={len(puz_bin)}B, 0 clashes!)")


if __name__ == "__main__":
    build_picross_assets()
