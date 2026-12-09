#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 領域分割・制約配置系第6弾 (5本) アセット生成 (build/puzzle6_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_unruly.rom     (UNRULY 86 — 6x6 Binairo / Takuzu)
  2) pj06_filling.rom    (FILLING 86 — 6x6 Fillomino)
  3) pj06_rectangles.rom (RECTANGLES 86 — 6x6 Shikaku)
  4) pj06_magnets.rom    (MAGNETS 86 — 4x4 Domino Magnets + Clues)
  5) pj06_map.rom        (MAP 86 — 6x6 4-Color Map Coloring w/ Exact Region Borders)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle6_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import encode_sprite_16x16
from gen_puzzle_pack1_assets import pv, make_hud_bezel, DIGITS_5x7


def write_pack(prefix, pgt, pct, pgt2, pct2, sgt):
    for fn, b in [
        (f"{prefix}_pgt.bin", pgt),
        (f"{prefix}_pct.bin", pct),
        (f"{prefix}_pgt2.bin", pgt2),
        (f"{prefix}_pct2.bin", pct2),
        (f"{prefix}_sgt.bin", sgt),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)


# ============================================================================
# 1) UNRULY 86 — 6x6 Binairo (0=Empty, 1=White, 2=Black, 3=FixedWhite, 4=FixedBlack)
# ============================================================================
def build_unruly_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "UR_BG")

    # 1..4: Empty (Gray 14 w/ Black 1 border)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KGGGGGGG"] * 7, {"K": 1, "G": 14}, 14, "UR_E0")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["GGGGGGGK"] * 7, {"K": 1, "G": 14}, 14, "UR_E1")
    pv(pgt, pct, 3, ["KGGGGGGG"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 14}, 14, "UR_E2")
    pv(pgt, pct, 4, ["GGGGGGGK"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 14}, 14, "UR_E3")

    # 5..8: Player White (White 15 w/ Black 1 border)
    pv(pgt, pct, 5, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "UR_W0")
    pv(pgt, pct, 6, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "UR_W1")
    pv(pgt, pct, 7, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UR_W2")
    pv(pgt, pct, 8, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UR_W3")

    # 9..12: Player Black (Dark Blue 4 w/ Black 1 border & center dot)
    pv(pgt, pct, 9,  ["KKKKKKKK"] + ["KDDDDDDD"] * 7, {"K": 1, "D": 4}, 4, "UR_B0")
    pv(pgt, pct, 10, ["KKKKKKKK"] + ["DDDDDDDK"] * 7, {"K": 1, "D": 4}, 4, "UR_B1")
    pv(pgt, pct, 11, ["KDDDDDDD"] * 7 + ["KKKKKKKK"], {"K": 1, "D": 4}, 4, "UR_B2")
    pv(pgt, pct, 12, ["DDDDDDDK"] * 7 + ["KKKKKKKK"], {"K": 1, "D": 4}, 4, "UR_B3")

    # 13..16: Fixed White (White 15 w/ Black 1 lock corner)
    pv(pgt, pct, 13, ["KKKKKKKK", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWK", "KWWWWWKK"], {"K": 1, "W": 15}, 15, "UR_FW0")
    pv(pgt, pct, 14, ["KKKKKKKK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "KWWWWWWK", "KKWWWWWK"], {"K": 1, "W": 15}, 15, "UR_FW1")
    pv(pgt, pct, 15, ["KWWWWWKK", "KWWWWWWK", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KKKKKKKK"], {"K": 1, "W": 15}, 15, "UR_FW2")
    pv(pgt, pct, 16, ["KKWWWWWK", "KWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "KKKKKKKK"], {"K": 1, "W": 15}, 15, "UR_FW3")

    # 17..20: Fixed Black (Black 1 w/ White 15 lock diamond)
    pv(pgt, pct, 17, ["KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKW", "KKKKKKWW"], {"K": 1, "W": 15}, 1, "UR_FB0")
    pv(pgt, pct, 18, ["KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "WKKKKKKK", "WWKKKKKK"], {"K": 1, "W": 15}, 1, "UR_FB1")
    pv(pgt, pct, 19, ["KKKKKKWW", "KKKKKKKW", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK"], {"K": 1, "W": 15}, 1, "UR_FB2")
    pv(pgt, pct, 20, ["WWKKKKKK", "WKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK"], {"K": 1, "W": 15}, 1, "UR_FB3")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("ur", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 2) FILLING 86 — 6x6 Fillomino (0=Empty, 1..5 Player White, 6..10 Fixed Cream)
# ============================================================================
def draw_digit_16x16(d_str, fg, bg):
    canvas = [[bg for _ in range(16)] for _ in range(16)]
    for i in range(16):
        canvas[0][i] = "K"
        canvas[15][i] = "K"
        canvas[i][0] = "K"
        canvas[i][15] = "K"
    if d_str != " ":
        pat = DIGITS_5x7[d_str]
        for r in range(7):
            for c in range(5):
                if pat[r][c] == "#":
                    canvas[4 + r][5 + c] = fg
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)])
    return tiles


def build_filling_assets():
    pgt = bytearray(56 * 8)
    pct = bytearray(56 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "FM_BG")

    # 1..4: Empty (White 15)
    for i, g in enumerate(draw_digit_16x16(" ", "K", "W")):
        pv(pgt, pct, 1 + i, g, {"K": 1, "W": 15}, 15, f"FM_E{i}")
    # 5..24: Player 1..5 (Blue 4 on White 15? No, K=1 border, so use K=1 digit on W=15!)
    for d in range(1, 6):
        for i, g in enumerate(draw_digit_16x16(str(d), "K", "W")):
            pv(pgt, pct, 5 + (d - 1) * 4 + i, g, {"K": 1, "W": 15}, 15, f"FM_P{d}_{i}")
    # 25..44: Fixed 1..5 (Black 1 on Cream 11)
    for d in range(1, 6):
        for i, g in enumerate(draw_digit_16x16(str(d), "K", "C")):
            pv(pgt, pct, 25 + (d - 1) * 4 + i, g, {"K": 1, "C": 11}, 11, f"FM_F{d}_{i}")

    pgt2, pct2 = make_hud_bezel(11, 3)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("fm", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 3) RECTANGLES 86 — 6x6 Shikaku (7 Colors x Clue(0, 2..9)) -> use 2x2 tiles w/ clues!
# ============================================================================
def build_rectangles_assets():
    # Colors: 0=White 15, 1=Cream 11, 2=Cyan 7, 3=Green 3, 4=Red 8, 5=Magenta 13, 6=Blue 5
    # Clues: 0=none, 2..9 -> 8 clues! 7 * 9 = 63 cells * 4 = 252 tiles! Fits inside 256!
    # Wait: 252 + 1 BG = 253 tiles! Let's check clues 0, 2..9 (9 variants * 7 colors = 63 * 4 = 252)!
    # Even simpler: only 6 colors (White 15 + 5 rect colors: Cream 11, Cyan 7, Green 3, Red 8, Magenta 13) -> 6 * 9 * 4 = 216 tiles!
    pgt = bytearray(224 * 8)
    pct = bytearray(224 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "RC_BG")

    cols = [15, 11, 7, 3, 8, 13]
    clues = [" ", "2", "3", "4", "5", "6", "7", "8", "9"]
    for ci, col in enumerate(cols):
        for di, dch in enumerate(clues):
            base = 1 + (ci * 9 + di) * 4
            for i, g in enumerate(draw_digit_16x16(dch, "K", "M")):
                pv(pgt, pct, base + i, g, {"K": 1, "M": col}, col, f"RC_C{ci}_{di}_{i}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("rc", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 4) MAGNETS 86 — 4x4 24x24px Domino Magnets (+, -, X, Empty) + Clues
# ============================================================================
def build_magnets_assets():
    pgt = bytearray(40 * 8)
    pct = bytearray(40 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "MG_BG")

    # 1..4: Cell fills (1=Empty White, 2='+' Red 8, 3='-' Blue 5, 4='X' Gray 14)
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "MG_EW")
    pv(pgt, pct, 2, ["RRRRRRRR"] * 8, {"R": 8}, 8, "MG_PR")
    pv(pgt, pct, 3, ["BBBBBBBB"] * 8, {"B": 5}, 5, "MG_MB")
    pv(pgt, pct, 4, ["GGGGGGGG"] * 8, {"G": 14}, 14, "MG_XG")

    # 5..8: Center icons (5=Empty dot, 6='+' White on Red, 7='-' White on Blue, 8='X' Black on Gray)
    pv(pgt, pct, 5, ["WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWKKWWW", "WWWKKWWW", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW"], {"W": 15, "K": 1}, 15, "MG_IE")
    pv(pgt, pct, 6, ["RRRRRRRR", "RRRWWWRR", "RRRWWWRR", "RWWWWWWR", "RRRWWWRR", "RRRWWWRR", "RRRRRRRR", "RRRRRRRR"], {"R": 8, "W": 15}, 8, "MG_IP")
    pv(pgt, pct, 7, ["BBBBBBBB", "BBBBBBBB", "BBBBBBBB", "BWWWWWWB", "BWWWWWWB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 5, "W": 15}, 5, "MG_IM")
    pv(pgt, pct, 8, ["GGGGGGGG", "GKGGGGKG", "GGKGGKGG", "GGGKKGGG", "GGGKKGGG", "GGKGGKGG", "GKGGGGKG", "GGGGGGGG"], {"G": 14, "K": 1}, 14, "MG_IX")

    # 9..16: White clue digits 0..4 (Red '+' clues: Red 8 on Black 1; Blue '-' clues: Cyan 7 on Black 1; Green matched: Green 3 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "F") + "KK" for r in range(7)]
        pv(pgt, pct, 9 + d,  rows, {"K": 1, "F": 8}, 1, f"MG_R{d}")   # '+' clue (Red)
        pv(pgt, pct, 14 + d, rows, {"K": 1, "F": 7}, 1, f"MG_B{d}")   # '-' clue (Cyan)
        pv(pgt, pct, 19 + d, rows, {"K": 1, "F": 3}, 1, f"MG_G{d}")   # Matched (Green)

    # 24..27: Thin border tiles on White 15 for domino borders (24=Top, 25=Bottom, 26=Left, 27=Right)
    pv(pgt, pct, 24, ["KKKKKKKK"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "MG_BT")
    pv(pgt, pct, 25, ["WWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "MG_BB")
    pv(pgt, pct, 26, ["KWWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "MG_BL")
    pv(pgt, pct, 27, ["WWWWWWWK"] * 8, {"K": 1, "W": 15}, 15, "MG_BR")

    pgt2, pct2 = make_hud_bezel(8, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("mg", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 5) MAP 86 — 6x6 4-Color Map Coloring (5 Colors x 4 Corner Variants = 80 Tiles)
# ============================================================================
def build_map_assets():
    pgt = bytearray(88 * 8)
    pct = bytearray(88 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "MP_BG")

    # 5 colors: 0=White 15, 1=Red 8, 2=Blue 5, 3=Green 2, 4=Yellow 11
    # For each color (16 tiles):
    #   TL (h_bit, v_bit) -> 4 tiles (+0..+3)
    #   TR (h_bit, v_bit) -> 4 tiles (+4..+7)
    #   BL (h_bit, v_bit) -> 4 tiles (+8..+11)
    #   BR (h_bit, v_bit) -> 4 tiles (+12..+15)
    cols = [15, 8, 5, 2, 11]
    for ci, col in enumerate(cols):
        base = 1 + ci * 16
        for corner in range(4):  # 0=TL, 1=TR, 2=BL, 3=BR
            for hb in (0, 1):
                for vb in (0, 1):
                    idx = base + corner * 4 + hb * 2 + vb
                    rows = []
                    for r in range(8):
                        row = ""
                        for c in range(8):
                            is_h = (hb and ((corner in (0, 1) and r == 0) or (corner in (2, 3) and r == 7)))
                            is_v = (vb and ((corner in (0, 2) and c == 0) or (corner in (1, 3) and c == 7)))
                            row += "K" if (is_h or is_v) else "M"
                        rows.append(row)
                    pv(pgt, pct, idx, rows, {"K": 1, "M": col}, col, f"MP_C{ci}_{corner}_{hb}{vb}")

    pgt2, pct2 = make_hud_bezel(11, 3)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("mp", pgt, pct, pgt2, pct2, sgt)


if __name__ == "__main__":
    build_unruly_assets()
    build_filling_assets()
    build_rectangles_assets()
    build_magnets_assets()
    build_map_assets()
    print("Generated ALL 5 NOVA_PUZZLE Pack 6 assets cleanly in", OUT_DIR)
