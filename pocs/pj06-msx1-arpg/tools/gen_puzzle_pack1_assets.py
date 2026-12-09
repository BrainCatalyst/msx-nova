#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 定番第1弾 (5本) アセット生成 (build/puzzle1_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_fifteen.rom   (FIFTEEN 86 — 4x4 24x24px Bevel Tiles)
  2) pj06_samegame.rom  (SAMEGAME 86 — 14x7 Rounded 16x16px 4-Color Blocks)
  3) pj06_lightup.rom   (LIGHT UP 86 — 7x7 16x16px Walls, Bulbs & Light Beams)
  4) pj06_tents.rom     (TENTS 86 — 6x6 16x16px Trees, Tents, Grass & Hints)
  5) pj06_sudoku.rom    (SUDOKU 86 — 9x9 Grid w/ Fixed/Input/Error Digits & 3x3 Borders)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle1_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8


def pv(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def make_hud_bezel(c1, c2):
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "AAAAAAAA", "BBBBBBBB", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "A": c1, "B": c2}, 1)
    return pgt2, pct2


DIGITS_5x7 = {
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
}

NUMS_2D_6x7 = {
    1:  ["..##..", ".###..", "..##..", "..##..", "..##..", "..##..", ".####."],
    2:  [".####.", "##..##", "....##", "..###.", ".##...", "##....", "######"],
    3:  [".####.", "##..##", "....##", "..###.", "....##", "##..##", ".####."],
    4:  ["##..##", "##..##", "##..##", "######", "....##", "....##", "....##"],
    5:  ["######", "##....", "#####.", "....##", "....##", "##..##", ".####."],
    6:  [".####.", "##....", "#####.", "##..##", "##..##", "##..##", ".####."],
    7:  ["######", "....##", "...##.", "..##..", ".##...", ".##...", ".##..."],
    8:  [".####.", "##..##", "##..##", ".####.", "##..##", "##..##", ".####."],
    9:  [".####.", "##..##", "##..##", ".#####", "....##", "...##.", ".###.."],
    10: [".#..##", "##.#.#", ".#.#.#", ".#.#.#", ".#.#.#", ".#.#.#", ".#..##"],
    11: [".#..#.", "##.##.", ".#..#.", ".#..#.", ".#..#.", ".#..#.", ".#..#."],
    12: [".#.##.", "##..#.", ".#..#.", ".#.#..", ".#.#..", ".#....", ".#.###"],
    13: [".#.##.", "##..#.", ".#..#.", ".#.##.", ".#..#.", ".#..#.", ".#.##."],
    14: [".#.#.#", "##.#.#", ".#.#.#", ".#.###", ".#...#", ".#...#", ".#...#"],
    15: [".#.###", "##.#..", ".#.###", ".#...#", ".#...#", ".#...#", ".#.###"],
}


def stamp_digit_8x8(d_char, fg="I", bg="W", border="K"):
    pat = DIGITS_5x7[d_char]
    rows = [border * 8]
    for r in range(7):
        line = bg + "".join(fg if pat[r][c] == "#" else bg for c in range(5)) + bg + bg
        rows.append(line)
    return rows


# ============================================================================
# 1) FIFTEEN 86 — 4x4 24x24px Bevel Tiles
# ============================================================================
def build_fifteen_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Dark Slate Table BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "F15_BG")
    # 1: Empty Slot (Black recessed well w/ gray border)
    pv(pgt, pct, 1, ["KKKKKKKK"] * 8, {"K": 1}, 1, "F15_EMP")
    # 2..9: 8 Border Pieces for 3x3 (24x24) Cream/Ivory Tile (strict 2 colors/row: Black 1 + Cream 11!)
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["KCCCCCCC"] * 7, {"K": 1, "C": 11}, 11, "F15_TL")
    pv(pgt, pct, 3, ["KKKKKKKK"] + ["CCCCCCCC"] * 7, {"K": 1, "C": 11}, 11, "F15_T")
    pv(pgt, pct, 4, ["KKKKKKKK"] + ["CCCCCCCK"] * 7, {"K": 1, "C": 11}, 11, "F15_TR")
    pv(pgt, pct, 5, ["KCCCCCCC"] * 8, {"K": 1, "C": 11}, 11, "F15_L")
    pv(pgt, pct, 6, ["CCCCCCCK"] * 8, {"K": 1, "C": 11}, 11, "F15_R")
    pv(pgt, pct, 7, ["KCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "F15_BL")
    pv(pgt, pct, 8, ["CCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "F15_B")
    pv(pgt, pct, 9, ["CCCCCCCK"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "F15_BR")

    # 10..24: Center 8x8 numbers 1..15 (Black 1 on Cream 11!)
    for n in range(1, 16):
        pat = NUMS_2D_6x7[n]
        grid = ["CCCCCCCC"] + ["C" + pat[r].replace(".", "C").replace("#", "K") + "C" for r in range(7)]
        pv(pgt, pct, 9 + n, grid, {"C": 11, "K": 1}, 11, f"F15_N{n}")

    pgt2, pct2 = make_hud_bezel(11, 5)
    # 16x16 Cursor Arrow/Box
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("f15_pgt.bin", pgt), ("f15_pct.bin", pct), ("f15_pgt2.bin", pgt2), ("f15_pct2.bin", pct2), ("f15_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 2) SAMEGAME 86 — 14x7 Rounded 16x16px 4-Color Blocks
# ============================================================================
def build_samegame_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Deep Black-Blue Grid BG
    pv(pgt, pct, 0, ["KKKKKKKK"] * 8, {"K": 1}, 1, "SG_BG")
    # 1..16: 4 Colors (Red 8, Blue 5, Green 2, Yellow 11) x 4 Corners (TL, TR, BL, BR)
    cols = [(8, 9), (5, 7), (2, 3), (11, 15)]
    for ci, (c_main, c_hi) in enumerate(cols):
        base = 1 + ci * 4
        # TL (with highlight dot — strict 2 colors/row!)
        pv(pgt, pct, base + 0, [
            "KKKKKKKK", "KKMMMMMM", "MMHHHHMM", "MMHMMMMM",
            "MMHMMMMM", "KMMMMMMM", "KMMMMMMM", "KMMMMMMM",
        ], {"K": 1, "M": c_main, "H": c_hi}, c_main, f"SG_C{ci}_TL")
        # TR
        pv(pgt, pct, base + 1, [
            "KKKKKKKK", "MMMMMMKK", "MMMMMMMK", "MMMMMMMK",
            "MMMMMMMK", "MMMMMMMK", "MMMMMMMK", "MMMMMMMK",
        ], {"K": 1, "M": c_main}, c_main, f"SG_C{ci}_TR")
        # BL
        pv(pgt, pct, base + 2, [
            "KMMMMMMM", "KMMMMMMM", "KMMMMMMM", "KMMMMMMM",
            "KMMMMMMM", "KMMMMMMM", "KKMMMMMM", "KKKKKKKK",
        ], {"K": 1, "M": c_main}, c_main, f"SG_C{ci}_BL")
        # BR
        pv(pgt, pct, base + 3, [
            "MMMMMMMK", "MMMMMMMK", "MMMMMMMK", "MMMMMMMK",
            "MMMMMMMK", "MMMMMMMK", "MMMMMMKK", "KKKKKKKK",
        ], {"K": 1, "M": c_main}, c_main, f"SG_C{ci}_BR")

    pgt2, pct2 = make_hud_bezel(7, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("sg_pgt.bin", pgt), ("sg_pct.bin", pct), ("sg_pgt2.bin", pgt2), ("sg_pct2.bin", pct2), ("sg_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 3) LIGHT UP 86 — 7x7 16x16px Walls, Bulbs, Lit Cells & Error State
# ============================================================================
def build_lightup_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Dark Navy Outer Frame
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "LU_BG")
    # 1..4: Unlit White Cell (TL, TR, BL, BR)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "LU_U_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "LU_U_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "LU_U_BL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "LU_U_BR")
    # 5..8: Lit Yellow Cell (Yellow 11 w/ White 15 subtle gleam!)
    pv(pgt, pct, 5, ["KKKKKKKK"] + ["KYYYYYYY"] * 7, {"K": 1, "Y": 11}, 11, "LU_L_TL")
    pv(pgt, pct, 6, ["KKKKKKKK"] + ["YYYYYYYK"] * 7, {"K": 1, "Y": 11}, 11, "LU_L_TR")
    pv(pgt, pct, 7, ["KYYYYYYY"] * 7 + ["KKKKKKKK"], {"K": 1, "Y": 11}, 11, "LU_L_BL")
    pv(pgt, pct, 8, ["YYYYYYYK"] * 7 + ["KKKKKKKK"], {"K": 1, "Y": 11}, 11, "LU_L_BR")
    # 9: Black Wall Tile (with gray inner border)
    pv(pgt, pct, 9, [
        "GGGGGGGG", "GKKKKKKG", "GKKKKKKG", "GKKKKKKG",
        "GKKKKKKG", "GKKKKKKG", "GKKKKKKG", "GGGGGGGG",
    ], {"K": 1, "G": 14}, 1, "LU_WALL")
    # 10..14: Wall Clue Digits 0..4 (White 15 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["GGGGGGGG"] + ["K" + pat[r].replace(".", "K").replace("#", "W") + "KK" for r in range(7)]
        pv(pgt, pct, 10 + d, rows, {"K": 1, "W": 15, "G": 1}, 1, f"LU_W{d}")
    # 15: Bulb Icon (White 15 bulb on Yellow 11)
    pv(pgt, pct, 15, [
        "KKKKKKKK", "YYWWWWYY", "YWWWWWWY", "YWWWWWWY",
        "YYWWWWYY", "YYYWWYYY", "YYYKKYYY", "YYYYYYYY",
    ], {"K": 1, "Y": 11, "W": 15}, 11, "LU_BULB")
    # 16: Conflict Bulb Icon (Red 8 bulb on Yellow 11!)
    pv(pgt, pct, 16, [
        "KKKKKKKK", "YYRRRRYY", "YRRRRRRY", "YRRRRRRY",
        "YYRRRRYY", "YYYRRYYY", "YYYKKYYY", "YYYYYYYY",
    ], {"K": 1, "Y": 11, "R": 8}, 11, "LU_ERR")
    # 17: Cross Mark 'X' on Unlit White
    pv(pgt, pct, 17, [
        "KKKKKKKK", "KWWWWWWW", "WWGWWWGW", "WWWGWGWW",
        "WWWWGWWW", "WWWGWGWW", "WWGWWWGW", "KWWWWWWW",
    ], {"K": 1, "W": 15, "G": 14}, 15, "LU_MARK")

    pgt2, pct2 = make_hud_bezel(11, 15)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("lu_pgt.bin", pgt), ("lu_pct.bin", pct), ("lu_pgt2.bin", pgt2), ("lu_pct2.bin", pct2), ("lu_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 4) TENTS 86 — 6x6 16x16px Trees, Tents, Grass & Row/Col Clue Digits
# ============================================================================
def build_tents_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Dark Forest BG
    pv(pgt, pct, 0, ["DDDDDDDD", "DGDDDDDD", "DDDDDDDD", "DDDDDDDD", "DDDDDGDD", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD"], {"D": 12, "G": 2}, 12, "TN_BG")
    # 1..4: Empty Grass Square (Light Green 3 w/ Dark Green 12 border)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KGGGGGGG"] * 7, {"K": 1, "G": 3}, 3, "TN_E_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["GGGGGGGK"] * 7, {"K": 1, "G": 3}, 3, "TN_E_TR")
    pv(pgt, pct, 3, ["KGGGGGGG"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 3}, 3, "TN_E_BL")
    pv(pgt, pct, 4, ["GGGGGGGK"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 3}, 3, "TN_E_BR")
    # 5..8: Tree Canopy & Trunk (Dark Green 2 / Brown 6 on Light Green 3, strict 2 colors/row!)
    pv(pgt, pct, 5, [
        "KKKKKKKK", "GGGGGGDD", "GGGGGDDD", "GGGGDDDD",
        "GGGDDDDD", "GGGDDDDD", "GGGGDDDD", "KGGGGGGG",
    ], {"K": 1, "G": 3, "D": 2}, 3, "TN_TR_TL")
    pv(pgt, pct, 6, [
        "KKKKKKKK", "DDGGGGGG", "DDDGGGGG", "DDDDGGGG",
        "DDDDDGGG", "DDDDDGGG", "DDDDGGGG", "GGGGGGGK",
    ], {"K": 1, "G": 3, "D": 2}, 3, "TN_TR_TR")
    pv(pgt, pct, 7, [
        "GGGGGDDD", "GGGGGGGD", "GGGGGGGD", "GGGGGGGD",
        "GGGGGGGD", "KGGGGGGG", "KGGGGGGG", "KKKKKKKK",
    ], {"K": 1, "G": 3, "D": 6}, 3, "TN_TR_BL")
    pv(pgt, pct, 8, [
        "DDDGGGGG", "DGGGGGGG", "DGGGGGGG", "DGGGGGGG",
        "DGGGGGGG", "GGGGGGGK", "GGGGGGGK", "KKKKKKKK",
    ], {"K": 1, "G": 3, "D": 6}, 3, "TN_TR_BR")
    # 9..12: Tent (Bright Red/Orange triangle tent on Light Green 3, strict 2 colors/row!)
    pv(pgt, pct, 9, [
        "KKKKKKKK", "KGGGGGGG", "GGGGGGRR", "GGGGGRRR",
        "GGGGRRRR", "GGGGRRRR", "GGGGRRRR", "GGGGRRRR",
    ], {"K": 1, "G": 3, "R": 8}, 3, "TN_TN_TL")
    pv(pgt, pct, 10, [
        "KKKKKKKK", "GGGGGGGK", "RRGGGGGG", "RRRGGGGG",
        "RRRRGGGG", "RRRRGGGG", "RRRRGGGG", "RRRRGGGG",
    ], {"K": 1, "G": 3, "R": 8}, 3, "TN_TN_TR")
    pv(pgt, pct, 11, [
        "GGGRRRRR", "GGGRRRGG", "GGRRRRGG", "GGRRRRGG",
        "RRRRRRGG", "KGGGGGGG", "KGGGGGGG", "KKKKKKKK",
    ], {"K": 1, "G": 3, "R": 9}, 3, "TN_TN_BL")
    pv(pgt, pct, 12, [
        "RRRRRGGG", "GGRRRGGG", "GGRRRRGG", "GGRRRRGG",
        "GRRRRRGG", "GGGGGGGK", "GGGGGGGK", "KKKKKKKK",
    ], {"K": 1, "G": 3, "R": 9}, 3, "TN_TN_BR")
    # 13: Marked Grass 'dot'
    pv(pgt, pct, 13, [
        "KKKKKKKK", "KGGGGGGG", "KGGGGGGG", "GGGGDDGG",
        "GGGGDDGG", "KGGGGGGG", "KGGGGGGG", "KGGGGGGG",
    ], {"K": 1, "G": 3, "D": 12}, 3, "TN_MARK")
    # 14..18: Clue Digits 0..4 (White 15 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "W") + "KK" for r in range(7)]
        pv(pgt, pct, 14 + d, rows, {"K": 1, "W": 15}, 1, f"TN_W{d}")
    # 19..23: Satisfied Clue Digits 0..4 (Bright Green 3 on Black 1!)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "G") + "KK" for r in range(7)]
        pv(pgt, pct, 19 + d, rows, {"K": 1, "G": 3}, 1, f"TN_G{d}")

    pgt2, pct2 = make_hud_bezel(3, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("tn_pgt.bin", pgt), ("tn_pct.bin", pct), ("tn_pgt2.bin", pgt2), ("tn_pct2.bin", pct2), ("tn_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 5) SUDOKU 86 — 9x9 Grid w/ Fixed(Black) / Input(Blue) / Error(Red) & 3x3 Borders
# ============================================================================
def build_sudoku_assets():
    pgt = bytearray(40 * 8)
    pct = bytearray(40 * 8)

    # 0: Dark Slate Table BG
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "SU_BG")
    # 1: Empty Cell (White 15 w/ subtle Gray 14 grid)
    pv(pgt, pct, 1, ["GGGGGGGG"] + ["GWWWWWWW"] * 7, {"G": 14, "W": 15}, 15, "SU_EMP")
    # 2: Vertical 3x3 Bold Divider (Gold/Black)
    pv(pgt, pct, 2, ["WWKKKKWW"] * 8, {"W": 15, "K": 1}, 15, "SU_VDIV")
    # 3: Horizontal 3x3 Bold Divider
    pv(pgt, pct, 3, ["WWWWWWWW", "WWWWWWWW", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "WWWWWWWW", "WWWWWWWW"], {"W": 15, "K": 1}, 15, "SU_HDIV")
    # 4: Cross 3x3 Intersection
    pv(pgt, pct, 4, ["WWKKKKWW", "WWKKKKWW", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "WWKKKKWW", "WWKKKKWW"], {"W": 15, "K": 1}, 15, "SU_XDIV")
    # 5..13: Fixed Given Digits 1..9 (Black 1 on Light Yellow 11 -> unmistakably fixed!)
    for d in range(1, 10):
        pv(pgt, pct, 4 + d, stamp_digit_8x8(str(d), fg="I", bg="C", border="K"), {"I": 1, "C": 11, "K": 14}, 11, f"SU_F{d}")
    # 14..22: Player Input Digits 1..9 (Dark Blue 4 on White 15!)
    for d in range(1, 10):
        pv(pgt, pct, 13 + d, stamp_digit_8x8(str(d), fg="I", bg="W", border="G"), {"I": 4, "W": 15, "G": 14}, 15, f"SU_P{d}")
    # 23..31: Conflict Digits 1..9 (Bright Red 8 on White 15!)
    for d in range(1, 10):
        pv(pgt, pct, 22 + d, stamp_digit_8x8(str(d), fg="I", bg="W", border="G"), {"I": 8, "W": 15, "G": 14}, 15, f"SU_E{d}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    # 8x8 Cursor Box inside 16x16 sprite (top-left 8x8!)
    spr = [
        "########........", "#......#........", "#......#........", "#......#........",
        "#......#........", "#......#........", "#......#........", "########........",
    ] + ["." * 16] * 8
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("su_pgt.bin", pgt), ("su_pct.bin", pct), ("su_pgt2.bin", pgt2), ("su_pct2.bin", pct2), ("su_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


if __name__ == "__main__":
    build_fifteen_assets()
    build_samegame_assets()
    build_lightup_assets()
    build_tents_assets()
    build_sudoku_assets()
    print("Generated ALL 5 NOVA_PUZZLE Classic Pack 1 assets cleanly in", OUT_DIR)
