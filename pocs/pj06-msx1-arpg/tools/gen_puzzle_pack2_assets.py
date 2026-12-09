#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE ロジック系第2弾 (5本) アセット生成 (build/puzzle2_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_hitori.rom   (HITORI 86 — 6x6 16x16px Numbered/Shaded/Circled Cells)
  2) pj06_slant.rom    (SLANT 86 — 6x6 Slant Cells + 7x7 Intersection Clues 0..4)
  3) pj06_bridges.rom  (BRIDGES 86 — 7x7 Islands 1..8 & 1x/2x Horizontal/Vertical Bridges)
  4) pj06_mosaic.rom   (MOSAIC 86 — 8x8 16x16px Fill-a-Pix Shaded/Unshaded Clues 0..9)
  5) pj06_net.rom      (NET 86 — 6x6 16x16px Rotatable Pipes, Endpoints & Powered State)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle2_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from gen_puzzle_pack1_assets import pv, make_hud_bezel, DIGITS_5x7


def stamp_big_digit_16x16(d_char, fg, bg, border, corner_dot=None):
    """
    Create a 16x16 (4 x 8x8 tiles: TL, TR, BL, BR) with a crisp 10x12 centered digit.
    Strict <= 2 colors per 8x8 row!
    """
    pat = DIGITS_5x7[d_char]  # 5 cols x 7 rows
    # Scale 5x7 -> 10x14? Let's use 10x12 inside 16x16 (rows 2..13, cols 3..12)
    # Map rows 2..13 (12 rows) from 7 rows: [0,0,1,1,2,3,3,4,5,5,6,6]
    rmap = [0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 6]
    canvas = [[bg for _ in range(16)] for _ in range(16)]
    for x in range(16):
        canvas[0][x] = border
        canvas[15][x] = border
    for y in range(16):
        canvas[y][0] = border
        canvas[y][15] = border
    for ry, pr in enumerate(rmap):
        for cx in range(5):
            if pat[pr][cx] == "#":
                canvas[2 + ry][3 + cx * 2] = fg
                canvas[2 + ry][4 + cx * 2] = fg
    if corner_dot is not None:
        # Place small 2x2 dot in top-left inner corner (rows 1..2, cols 1..2) -> wait: row 2 has fg!
        # To keep <=2 colors per 8x8 row, put corner indicator on row 1 only (border + dot = 2 colors if border=bg? No, row 1 has border at col 0)!
        # So use fg color for corner mark on row 1 (cols 1..2), which matches row 2..13's fg!
        canvas[1][1] = fg
        canvas[1][2] = fg
        canvas[1][13] = fg
        canvas[1][14] = fg
        canvas[14][1] = fg
        canvas[14][2] = fg
        canvas[14][13] = fg
        canvas[14][14] = fg
    # Split into TL, TR, BL, BR (8x8 each)
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            g = ["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)]
            tiles.append(g)
    return tiles


# ============================================================================
# 1) HITORI 86 — 6x6 16x16px Numbered(1..6) White / Circled / Shaded Cells
# ============================================================================
def build_hitori_assets():
    pgt = bytearray(64 * 8)
    pct = bytearray(64 * 8)

    # 0: Dark Slate BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "HT_BG")

    # 1..24: White Cell with Digit 1..6 (Black 1 digit on White 15, Gray 14 border -> wait: row 0 is all border, rows 1..14 have border+bg+fg = 3 colors!)
    # FIX for strict 2 colors/row: use Black 1 for BOTH border and digit on White 15!
    for d in range(1, 7):
        tiles = stamp_big_digit_16x16(str(d), fg="K", bg="W", border="K")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 1 + (d - 1) * 4 + i, g, {"K": 1, "W": 15}, 15, f"HT_W{d}_{i}")

    # 25..48: Circled/Marked Safe Cell with Digit 1..6 (Dark Blue 5 digit+border+corners on Cream 11!)
    for d in range(1, 7):
        tiles = stamp_big_digit_16x16(str(d), fg="B", bg="C", border="B", corner_dot=True)
        for i, g in enumerate(tiles):
            pv(pgt, pct, 25 + (d - 1) * 4 + i, g, {"B": 5, "C": 11}, 11, f"HT_M{d}_{i}")

    # 49..52: Shaded Black Cell (Black 1 w/ Dark Gray 14 inner bevel)
    pv(pgt, pct, 49, ["GGGGGGGG"] + ["GKKKKKKK"] * 7, {"G": 14, "K": 1}, 1, "HT_S_TL")
    pv(pgt, pct, 50, ["GGGGGGGG"] + ["KKKKKKKG"] * 7, {"G": 14, "K": 1}, 1, "HT_S_TR")
    pv(pgt, pct, 51, ["GKKKKKKK"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "HT_S_BL")
    pv(pgt, pct, 52, ["KKKKKKKG"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "HT_S_BR")

    # 53..56: Error Shaded Cell (Red 8 w/ Black 1 border — e.g., adjacent shaded!)
    pv(pgt, pct, 53, ["KKKKKKKK"] + ["KRRRRRRR"] * 7, {"K": 1, "R": 8}, 8, "HT_E_TL")
    pv(pgt, pct, 54, ["KKKKKKKK"] + ["RRRRRRRK"] * 7, {"K": 1, "R": 8}, 8, "HT_E_TR")
    pv(pgt, pct, 55, ["KRRRRRRR"] * 7 + ["KKKKKKKK"], {"K": 1, "R": 8}, 8, "HT_E_BL")
    pv(pgt, pct, 56, ["RRRRRRRK"] * 7 + ["KKKKKKKK"], {"K": 1, "R": 8}, 8, "HT_E_BR")

    pgt2, pct2 = make_hud_bezel(11, 5)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("ht_pgt.bin", pgt), ("ht_pct.bin", pct), ("ht_pgt2.bin", pgt2), ("ht_pct2.bin", pct2), ("ht_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 2) SLANT 86 — 13x13 Grid (6x6 Slant Cells + 7x7 Intersection Clues)
# ============================================================================
def build_slant_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Dark Navy Table BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "SL_BG")
    # 1: Empty Cell (White 15 w/ subtle Gray 14 border -> single pixel border on top/left? Use White 15 solid!)
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "SL_EMP")
    # 2: Forward Slash '/' (Blue 5 thick diagonal on White 15)
    pv(pgt, pct, 2, [
        "WWWWWWBB", "WWWWWBBB", "WWWWBBBW", "WWWBBBWW",
        "WWBBBWWW", "WBBBWWWW", "BBBWWWWW", "BBWWWWWW",
    ], {"W": 15, "B": 5}, 15, "SL_FWD")
    # 3: Back Slash '\' (Blue 5 thick diagonal on White 15)
    pv(pgt, pct, 3, [
        "BBWWWWWW", "BBBWWWWW", "WBBBWWWW", "WWBBBWWW",
        "WWWBBBWW", "WWWWBBBW", "WWWWWBBB", "WWWWWWBB",
    ], {"W": 15, "B": 5}, 15, "SL_BCK")
    # 4: Horizontal Edge Connector (Gray 14 line on White 15)
    pv(pgt, pct, 4, [
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "GGGGGGGG",
        "GGGGGGGG", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW",
    ], {"W": 15, "G": 14}, 15, "SL_HLINE")
    # 5: Vertical Edge Connector (Gray 14 line on White 15)
    pv(pgt, pct, 5, ["WWWGGWWW"] * 8, {"W": 15, "G": 14}, 15, "SL_VLINE")
    # 6: Blank Intersection Dot (Gray 14 small dot on White 15)
    pv(pgt, pct, 6, [
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWGGWWW",
        "WWWGGWWW", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW",
    ], {"W": 15, "G": 14}, 15, "SL_DOT")
    # 7..11: Clue Digits 0..4 (White 15 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "W") + "KK" for r in range(7)]
        pv(pgt, pct, 7 + d, rows, {"K": 1, "W": 15}, 1, f"SL_W{d}")
    # 12..16: Satisfied Clue Digits 0..4 (Bright Green 3 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "G") + "KK" for r in range(7)]
        pv(pgt, pct, 12 + d, rows, {"K": 1, "G": 3}, 1, f"SL_G{d}")
    # 17..21: Over/Error Clue Digits 0..4 (Bright Red 8 on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "R") + "KK" for r in range(7)]
        pv(pgt, pct, 17 + d, rows, {"K": 1, "R": 8}, 1, f"SL_R{d}")
    # 22: Loop-highlighted '/' (Red 8 on White 15)
    pv(pgt, pct, 22, [
        "WWWWWWRR", "WWWWWRRR", "WWWWRRRW", "WWWRRRWW",
        "WWRRRWWW", "WRRRWWWW", "RRRWWWWW", "RRWWWWWW",
    ], {"W": 15, "R": 8}, 15, "SL_FWD_E")
    # 23: Loop-highlighted '\' (Red 8 on White 15)
    pv(pgt, pct, 23, [
        "RRWWWWWW", "RRRWWWWW", "WRRRWWWW", "WWRRRWWW",
        "WWWRRRWW", "WWWWRRRW", "WWWWWRRR", "WWWWWWRR",
    ], {"W": 15, "R": 8}, 15, "SL_BCK_E")

    pgt2, pct2 = make_hud_bezel(7, 15)
    # 8x8 Cursor Box
    spr = [
        "########........", "#......#........", "#......#........", "#......#........",
        "#......#........", "#......#........", "#......#........", "########........",
    ] + ["." * 16] * 8
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("sl_pgt.bin", pgt), ("sl_pct.bin", pct), ("sl_pgt2.bin", pgt2), ("sl_pct2.bin", pct2), ("sl_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 3) BRIDGES 86 — 7x7 16x16px Islands (1..8) & 1x/2x H/V Bridges
# ============================================================================
def build_bridges_assets():
    pgt = bytearray(112 * 8)
    pct = bytearray(112 * 8)

    # 0: Deep Ocean Blue BG
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BCBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBCBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "C": 5}, 4, "BR_BG")
    # 1: Horizontal Bridge x1 (White 15 bar on Blue 4)
    pv(pgt, pct, 1, [
        "BBBBBBBB", "BBBBBBBB", "BBBBBBBB", "WWWWWWWW",
        "WWWWWWWW", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "W": 15}, 4, "BR_H1")
    # 2: Horizontal Bridge x2 (Double White 15 bars on Blue 4)
    pv(pgt, pct, 2, [
        "BBBBBBBB", "WWWWWWWW", "WWWWWWWW", "BBBBBBBB",
        "BBBBBBBB", "WWWWWWWW", "WWWWWWWW", "BBBBBBBB",
    ], {"B": 4, "W": 15}, 4, "BR_H2")
    # 3: Vertical Bridge x1 (White 15 vertical bar on Blue 4)
    pv(pgt, pct, 3, ["BBBWWBBB"] * 8, {"B": 4, "W": 15}, 4, "BR_V1")
    # 4: Vertical Bridge x2 (Double White 15 vertical bars on Blue 4)
    pv(pgt, pct, 4, ["BWWBBWWB"] * 8, {"B": 4, "W": 15}, 4, "BR_V2")

    # 5..36: Unfinished Island 1..8 (Black 1 digit + border on Cream 11)
    for d in range(1, 9):
        tiles = stamp_big_digit_16x16(str(d), fg="K", bg="C", border="K")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 5 + (d - 1) * 4 + i, g, {"K": 1, "C": 11}, 11, f"BR_I{d}_{i}")

    # 37..68: Satisfied Island 1..8 (Black 1 digit + border on Bright Green 3!)
    for d in range(1, 9):
        tiles = stamp_big_digit_16x16(str(d), fg="K", bg="G", border="K")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 37 + (d - 1) * 4 + i, g, {"K": 1, "G": 3}, 3, f"BR_G{d}_{i}")

    # 69..100: Over-capacity Island 1..8 (White 15 digit + border on Red 8!)
    for d in range(1, 9):
        tiles = stamp_big_digit_16x16(str(d), fg="W", bg="R", border="W")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 69 + (d - 1) * 4 + i, g, {"W": 15, "R": 8}, 8, f"BR_R{d}_{i}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("br_pgt.bin", pgt), ("br_pct.bin", pct), ("br_pgt2.bin", pgt2), ("br_pct2.bin", pct2), ("br_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 4) MOSAIC 86 — 8x8 16x16px Fill-a-Pix Cells (0..9 + Blank, Unshaded/Shaded/Mark)
# ============================================================================
def build_mosaic_assets():
    pgt = bytearray(180 * 8)
    pct = bytearray(180 * 8)

    # 0: Dark BG (not seen on 8x8 board except outer cols)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "MO_BG")
    # 1..4: Blank Unshaded Cell (White 15 w/ Black 1 border)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "MO_U_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "MO_U_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "MO_U_BL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "MO_U_BR")
    # 5..8: Blank Shaded Cell (Black 1 w/ Gray 14 border)
    pv(pgt, pct, 5, ["GGGGGGGG"] + ["GKKKKKKK"] * 7, {"G": 14, "K": 1}, 1, "MO_S_TL")
    pv(pgt, pct, 6, ["GGGGGGGG"] + ["KKKKKKKG"] * 7, {"G": 14, "K": 1}, 1, "MO_S_TR")
    pv(pgt, pct, 7, ["GKKKKKKK"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "MO_S_BL")
    pv(pgt, pct, 8, ["KKKKKKKG"] * 7 + ["GGGGGGGG"], {"G": 14, "K": 1}, 1, "MO_S_BR")
    # 9..12: Blank Marked White Dot Cell (Gray 14 border & center dot on White 15 -> 2 colors/row!)
    pv(pgt, pct, 9,  ["CCCCCCCC"] + ["CWWWWWWW"] * 6 + ["CWWWWWWC"], {"W": 15, "C": 14}, 15, "MO_M_TL")
    pv(pgt, pct, 10, ["CCCCCCCC"] + ["WWWWWWWC"] * 6 + ["CWWWWWWC"], {"W": 15, "C": 14}, 15, "MO_M_TR")
    pv(pgt, pct, 11, ["CWWWWWWC"] + ["CWWWWWWW"] * 6 + ["CCCCCCCC"], {"W": 15, "C": 14}, 15, "MO_M_BL")
    pv(pgt, pct, 12, ["CWWWWWWC"] + ["WWWWWWWC"] * 6 + ["CCCCCCCC"], {"W": 15, "C": 14}, 15, "MO_M_BR")

    # 13..52: Unshaded Clue 0..9 (Black 1 on White 15)
    for d in range(10):
        tiles = stamp_big_digit_16x16(str(d), fg="K", bg="W", border="K")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 13 + d * 4 + i, g, {"K": 1, "W": 15}, 15, f"MO_UW{d}_{i}")
    # 53..92: Shaded Clue 0..9 (White 15 on Black 1)
    for d in range(10):
        tiles = stamp_big_digit_16x16(str(d), fg="W", bg="K", border="W")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 53 + d * 4 + i, g, {"W": 15, "K": 1}, 1, f"MO_SW{d}_{i}")
    # 93..132: Satisfied Clue 0..9 (Dark Green 2 on Light Green 3! Works for both unshaded/shaded? Even clearer: Green 3 digit on Black 1 if shaded, Dark Green 2 on Cream 11 if unshaded? Wait: just use Dark Green 2 on Light Green 3 for satisfied unshaded, Bright Green 3 on Black 1 for satisfied shaded? Let's keep 2 sets = 80 tiles!)
    for d in range(10):
        tiles = stamp_big_digit_16x16(str(d), fg="D", bg="G", border="D")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 93 + d * 4 + i, g, {"D": 12, "G": 3}, 3, f"MO_UG{d}_{i}")
    for d in range(10):
        tiles = stamp_big_digit_16x16(str(d), fg="G", bg="K", border="G")
        for i, g in enumerate(tiles):
            pv(pgt, pct, 133 + d * 4 + i, g, {"G": 3, "K": 1}, 1, f"MO_SG{d}_{i}")

    pgt2, pct2 = make_hud_bezel(15, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("mo_pgt.bin", pgt), ("mo_pct.bin", pct), ("mo_pgt2.bin", pgt2), ("mo_pct2.bin", pct2), ("mo_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 5) NET 86 — 6x6 16x16px Rotatable Pipe Tiles (Masks 1..15 x Unlit/Powered)
# ============================================================================
def draw_pipe_16x16(mask, fg, bg, is_endpoint=False):
    canvas = [[bg for _ in range(16)] for _ in range(16)]
    # Subtle corner border pixels
    canvas[0][0] = fg
    canvas[0][15] = fg
    canvas[15][0] = fg
    canvas[15][15] = fg
    # Center hub (rows 6..9, cols 6..9)
    for y in range(6, 10):
        for x in range(6, 10):
            canvas[y][x] = fg
    if is_endpoint:
        # Bigger terminal box (rows 4..11, cols 4..11)
        for y in range(4, 12):
            for x in range(4, 12):
                canvas[y][x] = fg
    if mask & 1:  # Up
        for y in range(0, 7):
            for x in range(6, 10):
                canvas[y][x] = fg
    if mask & 2:  # Right
        for y in range(6, 10):
            for x in range(9, 16):
                canvas[y][x] = fg
    if mask & 4:  # Down
        for y in range(9, 16):
            for x in range(6, 10):
                canvas[y][x] = fg
    if mask & 8:  # Left
        for y in range(6, 10):
            for x in range(0, 7):
                canvas[y][x] = fg
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)])
    return tiles


def build_net_assets():
    pgt = bytearray(128 * 8)
    pct = bytearray(128 * 8)

    # 0: Dark Black-Blue BG
    pv(pgt, pct, 0, ["KKKKKKKK"] * 8, {"K": 1}, 1, "NT_BG")
    # 1..60: Unpowered Pipes (mask 1..15, Gray 14 on Dark Blue 4)
    for m in range(1, 16):
        is_ep = m in (1, 2, 4, 8)
        tiles = draw_pipe_16x16(m, fg="G", bg="B", is_endpoint=is_ep)
        for i, g in enumerate(tiles):
            pv(pgt, pct, 1 + (m - 1) * 4 + i, g, {"G": 14, "B": 4}, 4, f"NT_U{m}_{i}")
    # 61..120: Powered Pipes (mask 1..15, Bright Cyan 7 on Dark Blue 4)
    for m in range(1, 16):
        is_ep = m in (1, 2, 4, 8)
        tiles = draw_pipe_16x16(m, fg="C", bg="B", is_endpoint=is_ep)
        for i, g in enumerate(tiles):
            pv(pgt, pct, 61 + (m - 1) * 4 + i, g, {"C": 7, "B": 4}, 4, f"NT_P{m}_{i}")

    pgt2, pct2 = make_hud_bezel(7, 11)
    # Sprite 0: Yellow Selection Frame, Sprite 1: Red/Gold Server Core Icon
    spr_cur = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    spr_srv = [
        "................", "................", "................", "................",
        "....########....", "....########....", "....##....##....", "....##....##....",
        "....##....##....", "....##....##....", "....########....", "....########....",
        "................", "................", "................", "................",
    ]
    sgt = encode_sprite_16x16(spr_cur) + encode_sprite_16x16(spr_srv)
    for fn, b in [("nt_pgt.bin", pgt), ("nt_pct.bin", pct), ("nt_pgt2.bin", pgt2), ("nt_pct2.bin", pct2), ("nt_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


if __name__ == "__main__":
    build_hitori_assets()
    build_slant_assets()
    build_bridges_assets()
    build_mosaic_assets()
    build_net_assets()
    print("Generated ALL 5 NOVA_PUZZLE Logic Pack 2 assets cleanly in", OUT_DIR)
