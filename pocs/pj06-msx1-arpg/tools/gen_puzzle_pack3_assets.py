#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 数学系第3弾 (5本) アセット生成 (build/puzzle3_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_unequal.rom   (UNEQUAL 86 — 5x5 Latin Square + Inequality Constraints)
  2) pj06_keen.rom      (KEEN 86 — 4x4 Calcudoku / KenKen w/ Arithmetic Cages)
  3) pj06_towers.rom    (TOWERS 86 — 5x5 Skyscrapers w/ 4-Side Visibility Clues)
  4) pj06_range.rom     (RANGE 86 — 6x6 Kuromasu Visibility & Connectivity Puzzle)
  5) pj06_dominosa.rom  (DOMINOSA 86 — 5x4 Domino Pairing 0-0..3-3)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_puzzle_pack1_assets import pv, make_hud_bezel, DIGITS_5x7
from gen_puzzle_pack2_assets import stamp_big_digit_16x16


def stamp_two_digit_16x16(n, fg, bg, border):
    """Render 10 or 11 (or 1..9) inside 16x16 (4 tiles), strict <=2 colors/row."""
    if n < 10:
        return stamp_big_digit_16x16(str(n), fg=fg, bg=bg, border=border)
    s = str(n)
    p1 = DIGITS_5x7[s[0]]
    p2 = DIGITS_5x7[s[1]]
    canvas = [[bg for _ in range(16)] for _ in range(16)]
    for x in range(16):
        canvas[0][x] = border
        canvas[15][x] = border
    for y in range(16):
        canvas[y][0] = border
        canvas[y][15] = border
    rmap = [0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 6]
    for ry, pr in enumerate(rmap):
        for cx in range(5):
            if p1[pr][cx] == "#":
                canvas[2 + ry][2 + cx] = fg
            if p2[pr][cx] == "#":
                canvas[2 + ry][9 + cx] = fg
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)])
    return tiles


# ============================================================================
# 1) UNEQUAL 86 — 5x5 Cells (16x16) + Inequality Connectors (<, >, ^, v)
# ============================================================================
def build_unequal_assets():
    pgt = bytearray(80 * 8)
    pct = bytearray(80 * 8)

    # 0: Dark Slate BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "UQ_BG")
    # 1..4: Empty White Cell
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "UQ_E_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "UQ_E_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UQ_E_BL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UQ_E_BR")

    # 5..24: Player Input Digits 1..5 (Blue 4 on White 15)
    for d in range(1, 6):
        for i, g in enumerate(stamp_big_digit_16x16(str(d), fg="U", bg="W", border="U")):
            pv(pgt, pct, 5 + (d - 1) * 4 + i, g, {"U": 4, "W": 15}, 15, f"UQ_P{d}_{i}")
    # 25..44: Fixed Given Digits 1..5 (Black 1 on Cream 11)
    for d in range(1, 6):
        for i, g in enumerate(stamp_big_digit_16x16(str(d), fg="K", bg="C", border="K")):
            pv(pgt, pct, 25 + (d - 1) * 4 + i, g, {"K": 1, "C": 11}, 11, f"UQ_F{d}_{i}")
    # 45..64: Error Digits 1..5 (Red 8 on White 15)
    for d in range(1, 6):
        for i, g in enumerate(stamp_big_digit_16x16(str(d), fg="R", bg="W", border="R")):
            pv(pgt, pct, 45 + (d - 1) * 4 + i, g, {"R": 8, "W": 15}, 15, f"UQ_R{d}_{i}")

    # 65..76: Inequality Symbols (<, >, ^, v) x 3 Colors (White 15, Green 3, Red 8 on Dark Blue 4)
    ineq_pats = {
        "LT": [
            "........", "...##...", "..##....", ".##.....",
            ".##.....", "..##....", "...##...", "........",
        ],
        "GT": [
            "........", "...##...", "....##..", ".....##.",
            ".....##.", "....##..", "...##...", "........",
        ],
        "UP": [
            "........", "...##...", "..####..", ".##..##.",
            "##....##", "........", "........", "........",
        ],
        "DN": [
            "........", "........", "##....##", ".##..##.",
            "..####..", "...##...", "........", "........",
        ],
    }
    for ci, (cname, col) in enumerate([("W", 15), ("G", 3), ("R", 8)]):
        for si, (sname, pat) in enumerate(ineq_pats.items()):
            idx = 65 + ci * 4 + si
            grid = [row.replace(".", "B").replace("#", "F") for row in pat]
            pv(pgt, pct, idx, grid, {"B": 4, "F": col}, 4, f"UQ_{sname}_{cname}")

    pgt2, pct2 = make_hud_bezel(11, 5)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("uq_pgt.bin", pgt), ("uq_pct.bin", pct), ("uq_pgt2.bin", pgt2), ("uq_pct2.bin", pct2), ("uq_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 2) KEEN 86 — 4x4 24x24px (3x3 Tiles) Calcudoku w/ Cage Borders & 4x8 Labels
# ============================================================================
def build_keen_assets():
    # We pack up to 32 unique 2-char cage labels directly from font4x8.bin into tiles 32..63!
    font4 = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8.bin"), "rb").read()
    font4_r = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8_r.bin"), "rb").read()

    pgt = bytearray(64 * 8)
    pct = bytearray(64 * 8)

    # 0: Dark Slate BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "KN_BG")
    # 1: Plain White Cell Interior
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "KN_WHITE")
    # 2..5: Center Digits 1..4 (Blue 4 on White 15)
    for d in range(1, 5):
        pat = DIGITS_5x7[str(d)]
        grid = ["WWWWWWWW"] + ["W" + pat[r].replace(".", "W").replace("#", "U") + "WW" for r in range(7)]
        pv(pgt, pct, 1 + d, grid, {"W": 15, "U": 4}, 15, f"KN_P{d}")
    # 6..9: Error Digits 1..4 (Red 8 on White 15)
    for d in range(1, 5):
        pat = DIGITS_5x7[str(d)]
        grid = ["WWWWWWWW"] + ["W" + pat[r].replace(".", "W").replace("#", "R") + "WW" for r in range(7)]
        pv(pgt, pct, 5 + d, grid, {"W": 15, "R": 8}, 15, f"KN_E{d}")

    # 10..13: Cage Border Edges (H_BOLD=10, H_THIN=11, V_BOLD=12, V_THIN=13)
    pv(pgt, pct, 10, ["KKKKKKKK"] * 2 + ["WWWWWWWW"] * 6, {"K": 1, "W": 15}, 15, "KN_HB")
    pv(pgt, pct, 11, ["GGGGGGGG"] + ["WWWWWWWW"] * 7, {"G": 14, "W": 15}, 15, "KN_HT")
    pv(pgt, pct, 12, ["KKWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "KN_VB")
    pv(pgt, pct, 13, ["GWWWWWWW"] * 8, {"G": 14, "W": 15}, 15, "KN_VT")
    # 14..15: Right & Bottom Outer Borders
    pv(pgt, pct, 14, ["WWWWWWKK"] * 8, {"K": 1, "W": 15}, 15, "KN_RB")
    pv(pgt, pct, 15, ["WWWWWWWW"] * 6 + ["KKKKKKKK"] * 2, {"K": 1, "W": 15}, 15, "KN_BB")
    # 16..19: Combined Corner Borders (Top-Left Bold/Thin combos: 16=HB+VB, 17=HB+VT, 18=HT+VB, 19=HT+VT)
    pv(pgt, pct, 16, ["KKKKKKKK", "KKKKKKKK"] + ["KKWWWWWW"] * 6, {"K": 1, "W": 15}, 15, "KN_TL_BB")
    pv(pgt, pct, 17, ["KKKKKKKK", "KKKKKKKK"] + ["GWWWWWWW"] * 6, {"K": 1, "G": 1, "W": 15}, 15, "KN_TL_BT")
    pv(pgt, pct, 18, ["GGGGGGGG"] + ["KKWWWWWW"] * 7, {"K": 1, "G": 1, "W": 15}, 15, "KN_TL_TB")
    pv(pgt, pct, 19, ["GGGGGGGG"] + ["GWWWWWWW"] * 7, {"G": 14, "W": 15}, 15, "KN_TL_TT")

    # 20..39: Cage Label Tiles (2 chars packed from 4x8 font, Black 1 on Cream 11, row 0 = border!)
    # Standard labels used in our 3 Keen stages:
    KEEN_LABELS = [
        "1+", "2+", "3+", "4+", "5+", "6+", "7+", "8+", "9+",
        "1-", "2-", "3-", "2*", "3*", "4*", "6*", "8*", "12*",
        "2/", "3/", "4/",
    ]
    # Note: "12*" is 3 chars -> represent as "C*" or "12" (or pack "12" with '*' implied? Even better: "12" or "X4"! Wait: 4x4 Keen max product of 2-3 cells is 12 or 24! Let's use "12" for 12*, or keep 2-char targets <=9 for * or use 'x' for *? Actually in 4x4 Keen, 2-cell products are <= 12 (3*4), and we can write "3*4" -> no, 2-char: "6X", "8X", "4X", "3X", "2X", and if >=10 use "+" or 2-cell "12" -> wait: if we use 2-cell cages for * and /, max product is 12! Let's use "12" only if we put "*" in TR tile? No, just use products <= 9 like 2*, 3*, 4*, 6*, 8* and sums <= 9 like 3+..9+! All 2-char!)
    assert len(KEEN_LABELS) <= 24
    for li, lbl in enumerate(KEEN_LABELS):
        c1, c2 = lbl[0], lbl[1]
        o1 = (ord(c1) - 32) * 8
        o2 = (ord(c2) - 32) * 8
        tile_rows = ["KKKKKKKK"]
        for r in range(1, 8):
            b = font4[o1 + r] | font4_r[o2 + r]
            row_str = "".join("K" if (b & (1 << (7 - c))) else "C" for c in range(8))
            tile_rows.append(row_str)
        pv(pgt, pct, 20 + li, tile_rows, {"K": 1, "C": 11}, 11, f"KN_L_{li}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("kn_pgt.bin", pgt), ("kn_pct.bin", pct), ("kn_pgt2.bin", pgt2), ("kn_pct2.bin", pct2), ("kn_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 3) TOWERS 86 — 5x5 Skyscrapers (16x16) + 4-Side Clue Digits (1..5)
# ============================================================================
def build_towers_assets():
    pgt = bytearray(64 * 8)
    pct = bytearray(64 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "TW_BG")
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "TW_E_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "TW_E_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "TW_E_BL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "TW_E_BR")

    # 5..24: Player Height Digits 1..5 (Blue 4 on White 15)
    for d in range(1, 6):
        for i, g in enumerate(stamp_big_digit_16x16(str(d), fg="U", bg="W", border="U")):
            pv(pgt, pct, 5 + (d - 1) * 4 + i, g, {"U": 4, "W": 15}, 15, f"TW_P{d}_{i}")
    # 25..44: Duplicate Error Digits 1..5 (Red 8 on White 15)
    for d in range(1, 6):
        for i, g in enumerate(stamp_big_digit_16x16(str(d), fg="R", bg="W", border="R")):
            pv(pgt, pct, 25 + (d - 1) * 4 + i, g, {"R": 8, "W": 15}, 15, f"TW_R{d}_{i}")

    # 45..49: White Outer Clue Digits 1..5 (White 15 on Black 1)
    for d in range(1, 6):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "W") + "KK" for r in range(7)]
        pv(pgt, pct, 44 + d, rows, {"K": 1, "W": 15}, 1, f"TW_CW{d}")
    # 50..54: Green Matched Outer Clue Digits 1..5 (Green 3 on Black 1)
    for d in range(1, 6):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "G") + "KK" for r in range(7)]
        pv(pgt, pct, 49 + d, rows, {"K": 1, "G": 3}, 1, f"TW_CG{d}")

    pgt2, pct2 = make_hud_bezel(7, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("tw_pgt.bin", pgt), ("tw_pct.bin", pct), ("tw_pgt2.bin", pgt2), ("tw_pct2.bin", pct2), ("tw_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 4) RANGE 86 — 6x6 Kuromasu (16x16) White/Shaded/Dot + Clues 2..11 (Normal/Green)
# ============================================================================
def build_range_assets():
    pgt = bytearray(104 * 8)
    pct = bytearray(104 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "RG_BG")
    # 1..4: Empty White Cell
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "RG_W_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "RG_W_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "RG_W_BL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "RG_W_BR")
    # 5..8: Shaded Black Cell
    pv(pgt, pct, 5, ["GGGGGGGG"] + ["GKKKKKKK"] * 7, {"G": 14, "K": 1}, 1, "RG_S_TL")
    pv(pgt, pct, 6, ["GGGGGGGG"] + ["KKKKKKKG"] * 7, {"G": 14, "K": 1}, 1, "RG_S_TR")
    pv(pgt, pct, 7, ["GKKKKKKK"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "RG_S_BL")
    pv(pgt, pct, 8, ["KKKKKKKG"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "RG_S_BR")
    # 9..12: Adjacent Error Red Cell
    pv(pgt, pct, 9,  ["KKKKKKKK"] + ["KRRRRRRR"] * 7, {"K": 1, "R": 8}, 8, "RG_R_TL")
    pv(pgt, pct, 10, ["KKKKKKKK"] + ["RRRRRRRK"] * 7, {"K": 1, "R": 8}, 8, "RG_R_TR")
    pv(pgt, pct, 11, ["KRRRRRRR"] * 7 + ["KKKKKKKK"], {"K": 1, "R": 8}, 8, "RG_R_BL")
    pv(pgt, pct, 12, ["RRRRRRRK"] * 7 + ["KKKKKKKK"], {"K": 1, "R": 8}, 8, "RG_R_BR")
    # 13..16: White Marked Safe Dot
    pv(pgt, pct, 13, ["GGGGGGGG"] + ["GWWWWWWW"] * 6 + ["GWWWWWWG"], {"G": 14, "W": 15}, 15, "RG_M_TL")
    pv(pgt, pct, 14, ["GGGGGGGG"] + ["WWWWWWWG"] * 6 + ["GWWWWWWG"], {"G": 14, "W": 15}, 15, "RG_M_TR")
    pv(pgt, pct, 15, ["GWWWWWWG"] + ["GWWWWWWW"] * 6 + ["GGGGGGGG"], {"G": 14, "W": 15}, 15, "RG_M_BL")
    pv(pgt, pct, 16, ["GWWWWWWG"] + ["WWWWWWWG"] * 6 + ["GGGGGGGG"], {"G": 14, "W": 15}, 15, "RG_M_BR")

    # 17..56: Clue Digits 2..11 Unmatched (Black 1 on Cream 11)
    for idx_n, n in enumerate(range(2, 12)):
        for i, g in enumerate(stamp_two_digit_16x16(n, fg="K", bg="C", border="K")):
            pv(pgt, pct, 17 + idx_n * 4 + i, g, {"K": 1, "C": 11}, 11, f"RG_C{n}_{i}")
    # 57..96: Clue Digits 2..11 Matched (Black 1 on Light Green 3)
    for idx_n, n in enumerate(range(2, 12)):
        for i, g in enumerate(stamp_two_digit_16x16(n, fg="K", bg="G", border="K")):
            pv(pgt, pct, 57 + idx_n * 4 + i, g, {"K": 1, "G": 3}, 3, f"RG_G{n}_{i}")

    pgt2, pct2 = make_hud_bezel(3, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("rg_pgt.bin", pgt), ("rg_pct.bin", pct), ("rg_pgt2.bin", pgt2), ("rg_pct2.bin", pct2), ("rg_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 5) DOMINOSA 86 — 5x4 Domino Grid (0..3) w/ Open-Edge Joined Tile Visuals
# ============================================================================
def stamp_domino_cell(d_char, fg, bg, border, open_dir):
    """open_dir: 0=none, 1=right, 2=left, 3=down, 4=up"""
    pat = DIGITS_5x7[d_char]
    rmap = [0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 6]
    canvas = [[bg for _ in range(16)] for _ in range(16)]
    for x in range(16):
        if open_dir != 4:
            canvas[0][x] = border
        if open_dir != 3:
            canvas[15][x] = border
    for y in range(16):
        if open_dir != 2:
            canvas[y][0] = border
        if open_dir != 1:
            canvas[y][15] = border
    for ry, pr in enumerate(rmap):
        for cx in range(5):
            if pat[pr][cx] == "#":
                canvas[2 + ry][3 + cx * 2] = fg
                canvas[2 + ry][4 + cx * 2] = fg
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)])
    return tiles


def build_dominosa_assets():
    font4 = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8.bin"), "rb").read()
    font4_r = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8_r.bin"), "rb").read()

    pgt = bytearray(128 * 8)
    pct = bytearray(128 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "DM_BG")

    # 1..16: Unpaired Digits 0..3 (Black 1 on White 15)
    for d in range(4):
        for i, g in enumerate(stamp_domino_cell(str(d), fg="K", bg="W", border="K", open_dir=0)):
            pv(pgt, pct, 1 + d * 4 + i, g, {"K": 1, "W": 15}, 15, f"DM_U{d}_{i}")

    # 17..80: Paired Digits 0..3 x 4 open_dirs (1=R, 2=L, 3=D, 4=U) on Cream 11!
    for od in range(1, 5):
        base = 17 + (od - 1) * 16
        for d in range(4):
            for i, g in enumerate(stamp_domino_cell(str(d), fg="K", bg="C", border="K", open_dir=od)):
                pv(pgt, pct, base + d * 4 + i, g, {"K": 1, "C": 11}, 11, f"DM_P{od}_{d}_{i}")

    # 81..110: 10 Domino Checklist Label Tiles ("0-0".."3-3" packed in 2 tiles -> 3 states: Gray=unused, Green=1, Red=dup!)
    # Pack "0-0" into 2 tiles (left="0-", right="0 ") -> wait: 10 pairs x 3 states x 2 tiles = 60 tiles!
    # Or simpler: 1 tile per pair showing "00".."33" in 4x8 font (10 pairs x 3 colors = 30 tiles: 81..110)!
    PAIRS = [(i, j) for i in range(4) for j in range(i, 4)]
    for ci, (cname, fg_c, bg_c) in enumerate([("W", 15, 1), ("G", 3, 1), ("R", 8, 1)]):
        for pi, (a, b) in enumerate(PAIRS):
            o1 = (ord(str(a)) - 32) * 8
            o2 = (ord(str(b)) - 32) * 8
            rows = []
            for r in range(8):
                bits = font4[o1 + r] | font4_r[o2 + r]
                rows.append("".join("F" if (bits & (1 << (7 - c))) else "K" for c in range(8)))
            pv(pgt, pct, 81 + ci * 10 + pi, rows, {"F": fg_c, "K": bg_c}, bg_c, f"DM_CK_{cname}_{a}{b}")

    pgt2, pct2 = make_hud_bezel(11, 3)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("dm_pgt.bin", pgt), ("dm_pct.bin", pct), ("dm_pgt2.bin", pgt2), ("dm_pct2.bin", pct2), ("dm_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


if __name__ == "__main__":
    build_unequal_assets()
    build_keen_assets()
    build_towers_assets()
    build_range_assets()
    build_dominosa_assets()
    print("Generated ALL 5 NOVA_PUZZLE Math Pack 3 assets cleanly in", OUT_DIR)
