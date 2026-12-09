#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 移動・経路・図形系第4弾 (5本) アセット生成 (build/puzzle4_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_pearl.rom     (PEARL 86 — 6x6 Masyu White/Black Pearls + Loop Segments)
  2) pj06_tracks.rom    (TRACKS 86 — 6x6 Train Tracks + A/B Endpoints + Row/Col Clues)
  3) pj06_signpost.rom  (SIGNPOST 86 — 4x4 24x24px 8-Dir Arrows + Numbers 1..16)
  4) pj06_inertia.rom   (INERTIA 86 — 7x7 Ice, Walls, Stops, Gems, Mines & Player Ball)
  5) pj06_galaxies.rom  (GALAXIES 86 — 6x6 6-Color Symmetric Galaxies + Star Centers)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_puzzle_pack1_assets import pv, make_hud_bezel, DIGITS_5x7


def split_16x16(canvas):
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(canvas[ty + r][tx + c] for c in range(8)) for r in range(8)])
    return tiles


# ============================================================================
# 1) PEARL 86 — 6x6 Masyu (16 masks x 3 pearl types: 0=none, 1=white, 2=black)
# ============================================================================
def draw_pearl_cell(mask, ptype):
    # ptype: 0=none(White bg, Blue line), 1=white pearl(White bg, Black ring+line), 2=black pearl(Cream bg, Black solid+line)
    canvas = [["." for _ in range(16)] for _ in range(16)]
    # Subtle corner grid dots
    canvas[0][0] = "#"
    canvas[0][15] = "#"
    canvas[15][0] = "#"
    canvas[15][15] = "#"

    # Draw line segments (2px wide at center 7..8)
    if mask != 0:
        for y in range(7, 9):
            for x in range(7, 9):
                canvas[y][x] = "#"
    if mask & 1:  # Up
        for y in range(0, 8):
            canvas[y][7] = "#"
            canvas[y][8] = "#"
    if mask & 2:  # Right
        for x in range(8, 16):
            canvas[7][x] = "#"
            canvas[8][x] = "#"
    if mask & 4:  # Down
        for y in range(8, 16):
            canvas[y][7] = "#"
            canvas[y][8] = "#"
    if mask & 8:  # Left
        for x in range(0, 8):
            canvas[7][x] = "#"
            canvas[8][x] = "#"

    # Draw pearl circle (radius ~4..5 around center 7.5, 7.5)
    if ptype == 1:  # White pearl: hollow ring (dist^2 in 14..28)
        for y in range(2, 14):
            for x in range(2, 14):
                d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if 13.0 <= d2 <= 27.0:
                    canvas[y][x] = "#"
                elif d2 < 13.0 and (mask == 0 or (not (6 <= x <= 9 and 6 <= y <= 9))):
                    # Keep hollow interior clean unless line passes through
                    pass
    elif ptype == 2:  # Black pearl: filled circle (dist^2 <= 26)
        for y in range(2, 14):
            for x in range(2, 14):
                d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if d2 <= 26.0:
                    canvas[y][x] = "#"
    return split_16x16(canvas)


def build_pearl_assets():
    pgt = bytearray(196 * 8)
    pct = bytearray(196 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "PR_BG")

    # 1..64: No pearl (masks 0..15) -> Blue 4 line on White 15
    for m in range(16):
        for i, g in enumerate(draw_pearl_cell(m, 0)):
            pv(pgt, pct, 1 + m * 4 + i, g, {".": 15, "#": 4}, 15, f"PR_N{m}_{i}")
    # 65..128: White pearl (masks 0..15) -> Black 1 ring+line on White 15
    for m in range(16):
        for i, g in enumerate(draw_pearl_cell(m, 1)):
            pv(pgt, pct, 65 + m * 4 + i, g, {".": 15, "#": 1}, 15, f"PR_W{m}_{i}")
    # 129..192: Black pearl (masks 0..15) -> Black 1 solid+line on Cream 11
    for m in range(16):
        for i, g in enumerate(draw_pearl_cell(m, 2)):
            pv(pgt, pct, 129 + m * 4 + i, g, {".": 11, "#": 1}, 11, f"PR_B{m}_{i}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("pr_pgt.bin", pgt), ("pr_pct.bin", pct), ("pr_pgt2.bin", pgt2), ("pr_pct2.bin", pct2), ("pr_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 2) TRACKS 86 — 6x6 Train Tracks (16 masks x Normal/Fixed + Clue Digits 0..6)
# ============================================================================
def draw_track_cell(mask, has_ties=True):
    canvas = [["." for _ in range(16)] for _ in range(16)]
    canvas[0][0] = "#"
    canvas[0][15] = "#"
    canvas[15][0] = "#"
    canvas[15][15] = "#"
    if mask != 0:
        for y in range(6, 10):
            for x in range(6, 10):
                canvas[y][x] = "#"
    if mask & 1:
        for y in range(0, 8):
            for x in range(6, 10):
                canvas[y][x] = "#"
    if mask & 2:
        for y in range(6, 10):
            for x in range(8, 16):
                canvas[y][x] = "#"
    if mask & 4:
        for y in range(8, 16):
            for x in range(6, 10):
                canvas[y][x] = "#"
    if mask & 8:
        for y in range(6, 10):
            for x in range(0, 8):
                canvas[y][x] = "#"
    return split_16x16(canvas)


def build_tracks_assets():
    pgt = bytearray(144 * 8)
    pct = bytearray(144 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "TR_BG")

    # 1..64: Normal Track Cells (masks 0..15) -> Blue 4 on White 15
    for m in range(16):
        for i, g in enumerate(draw_track_cell(m)):
            pv(pgt, pct, 1 + m * 4 + i, g, {".": 15, "#": 4}, 15, f"TR_N{m}_{i}")
    # 65..128: Fixed/Endpoint Track Cells (masks 0..15) -> Black 1 on Cream 11
    for m in range(16):
        for i, g in enumerate(draw_track_cell(m)):
            pv(pgt, pct, 65 + m * 4 + i, g, {".": 11, "#": 1}, 11, f"TR_F{m}_{i}")

    # 129..135: White Clue Digits 0..6 (White 15 on Black 1)
    for d in range(7):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "W") + "KK" for r in range(7)]
        pv(pgt, pct, 129 + d, rows, {"K": 1, "W": 15}, 1, f"TR_W{d}")
    # 136..142: Green Matched Clue Digits 0..6 (Green 3 on Black 1)
    for d in range(7):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "G") + "KK" for r in range(7)]
        pv(pgt, pct, 136 + d, rows, {"K": 1, "G": 3}, 1, f"TR_G{d}")

    pgt2, pct2 = make_hud_bezel(11, 3)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("tr_pgt.bin", pgt), ("tr_pct.bin", pct), ("tr_pgt2.bin", pgt2), ("tr_pct2.bin", pct2), ("tr_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 3) SIGNPOST 86 — 4x4 24x24px (3x3 Tiles) w/ Numbers 1..16 + 8-Dir Arrows
# ============================================================================
def build_signpost_assets():
    font4 = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8.bin"), "rb").read()
    font4_r = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8_r.bin"), "rb").read()

    pgt = bytearray(72 * 8)
    pct = bytearray(72 * 8)

    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "SP_BG")

    # 1: White fill, 2: Cream fill (fixed 1 & 16), 3: Green fill (linked)
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "SP_WF")
    pv(pgt, pct, 2, ["CCCCCCCC"] * 8, {"C": 11}, 11, "SP_CF")
    pv(pgt, pct, 3, ["GGGGGGGG"] * 8, {"G": 3}, 3, "SP_GF")

    # 4..11: 8-Direction Arrow Tiles (U, UR, R, DR, D, DL, L, UL) on White 15 (Blue 4)
    arrows = [
        ["...##...", "..####..", ".##..##.", "##....##", "...##...", "...##...", "...##...", "........"],  # 0: U
        ["..######", "...#####", "....####", "...##.##", "..##..##", ".##.....", "##......", "........"],  # 1: UR
        ["........", "...##...", "....##..", ".######.", ".######.", "....##..", "...##...", "........"],  # 2: R
        ["........", "##......", ".##.....", "..##..##", "...##.##", "....####", "...#####", "..######"],  # 3: DR
        ["........", "...##...", "...##...", "...##...", "##....##", ".##..##.", "..####..", "...##..."],  # 4: D
        ["........", "......##", ".....##.", "##..##..", "##.##...", "####....", "#####...", "######.."],  # 5: DL
        ["........", "...##...", "..##....", ".######.", ".######.", "..##....", "...##...", "........"],  # 6: L
        ["######..", "#####...", "####....", "##.##...", "##..##..", ".....##.", "......##", "........"],  # 7: UL
    ]
    for ai, pat in enumerate(arrows):
        pv(pgt, pct, 4 + ai, [r.replace(".", "W").replace("#", "U") for r in pat], {"W": 15, "U": 4}, 15, f"SP_A{ai}")

    # 12: Goal Flag Icon (on Cream 11 for tile 16)
    pv(pgt, pct, 12, [
        "CCCCCCCC", "CCKKKKCC", "CCKKKKCC", "CCKKKKCC",
        "CCKCCCCC", "CCKCCCCC", "CCKCCCCC", "CCCCCCCC",
    ], {"C": 11, "K": 1}, 11, "SP_FLAG")

    # 13..29: White-bg Labels ("--", "01".."16") -> 17 tiles
    # 30..46: Linked/Fixed Labels ("--", "01".."16" on Cream 11) -> 17 tiles
    labels = ["--"] + [f"{n:02d}" for n in range(1, 17)]
    for mode, (base, bg_col) in enumerate([(13, 15), (30, 11)]):
        for li, lbl in enumerate(labels):
            o1 = (ord(lbl[0]) - 32) * 8
            o2 = (ord(lbl[1]) - 32) * 8
            rows = ["KKKKKKKK"]
            for r in range(1, 8):
                b = font4[o1 + r] | font4_r[o2 + r]
                rows.append("".join("K" if (b & (1 << (7 - c))) else "B" for c in range(8)))
            pv(pgt, pct, base + li, rows, {"K": 1, "B": bg_col}, bg_col, f"SP_L{mode}_{li}")

    # 47..50: Top-right/Bottom border tiles (White/Cream)
    pv(pgt, pct, 47, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "SP_TR_W")
    pv(pgt, pct, 48, ["KKKKKKKK"] + ["CCCCCCCK"] * 7, {"K": 1, "C": 11}, 11, "SP_TR_C")
    pv(pgt, pct, 49, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "SP_BL_W")
    pv(pgt, pct, 50, ["KCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "SP_BL_C")
    pv(pgt, pct, 51, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "SP_BR_W")
    pv(pgt, pct, 52, ["CCCCCCCK"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "SP_BR_C")
    pv(pgt, pct, 53, ["KKKKKKKK"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "SP_T_W")
    pv(pgt, pct, 54, ["KKKKKKKK"] + ["CCCCCCCC"] * 7, {"K": 1, "C": 11}, 11, "SP_T_C")
    pv(pgt, pct, 55, ["KWWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "SP_L_W")
    pv(pgt, pct, 56, ["KCCCCCCC"] * 8, {"K": 1, "C": 11}, 11, "SP_L_C")
    pv(pgt, pct, 57, ["WWWWWWWK"] * 8, {"K": 1, "W": 15}, 15, "SP_R_W")
    pv(pgt, pct, 58, ["CCCCCCCK"] * 8, {"K": 1, "C": 11}, 11, "SP_R_C")
    pv(pgt, pct, 59, ["WWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "SP_B_W")
    pv(pgt, pct, 60, ["CCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 11}, 11, "SP_B_C")

    pgt2, pct2 = make_hud_bezel(11, 5)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("sp_pgt.bin", pgt), ("sp_pct.bin", pct), ("sp_pgt2.bin", pgt2), ("sp_pct2.bin", pct2), ("sp_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 4) INERTIA 86 — 7x7 Ice, Walls, Stops, Gems, Mines & Player Ball
# ============================================================================
def build_inertia_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "IN_BG")
    # 1..4: Ice Floor (Light Blue 7 w/ White 15 subtle sheen)
    pv(pgt, pct, 1, ["CCCCCCCC", "CWWCCCCC", "CWCCCCCC", "CCCCCCCC", "CCCCCCCC", "CCCCCCCC", "CCCCCCCC", "CCCCCCCC"], {"C": 7, "W": 15}, 7, "IN_ICE_TL")
    pv(pgt, pct, 2, ["CCCCCCCC"] * 8, {"C": 7}, 7, "IN_ICE_TR")
    pv(pgt, pct, 3, ["CCCCCCCC"] * 8, {"C": 7}, 7, "IN_ICE_BL")
    pv(pgt, pct, 4, ["CCCCCCCC"] * 7 + ["CCCCCCWC"], {"C": 7, "W": 15}, 7, "IN_ICE_BR")

    # 5..8: Wall Block (Gray 14 w/ Black 1 brick)
    pv(pgt, pct, 5, ["KKKKKKKK", "KGGGGGGG", "KGGGGGGG", "KGGGGGGG", "KKKKKKKK", "KGGGGGGG", "KGGGGGGG", "KGGGGGGG"], {"K": 1, "G": 14}, 14, "IN_WL_TL")
    pv(pgt, pct, 6, ["KKKKKKKK", "GGGGGGGK", "GGGGGGGK", "GGGGGGGK", "KKKKKKKK", "GGGGGGGK", "GGGGGGGK", "GGGGGGGK"], {"K": 1, "G": 14}, 14, "IN_WL_TR")
    pv(pgt, pct, 7, ["KGGGGGGG", "KGGGGGGG", "KGGGGGGG", "KKKKKKKK", "KGGGGGGG", "KGGGGGGG", "KGGGGGGG", "KKKKKKKK"], {"K": 1, "G": 14}, 14, "IN_WL_BL")
    pv(pgt, pct, 8, ["GGGGGGGK", "GGGGGGGK", "GGGGGGGK", "KKKKKKKK", "GGGGGGGK", "GGGGGGGK", "GGGGGGGK", "KKKKKKKK"], {"K": 1, "G": 14}, 14, "IN_WL_BR")

    # 9..12: Stop Pad (Cream 11 circle on Ice 7)
    pv(pgt, pct, 9,  ["CCCCCCCC", "CCCCCCCC", "CCCCYYYY", "CCCYYYYY", "CCYYYYYY", "CCYYYYYY", "CCYYYYCC", "CCYYYCCC"], {"C": 7, "Y": 11}, 7, "IN_ST_TL")
    pv(pgt, pct, 10, ["CCCCCCCC", "CCCCCCCC", "YYYYCCCC", "YYYYYCCC", "YYYYYYCC", "YYYYYYCC", "CCYYYYCC", "CCCYYYCC"], {"C": 7, "Y": 11}, 7, "IN_ST_TR")
    pv(pgt, pct, 11, ["CCYYYCCC", "CCYYYYCC", "CCYYYYYY", "CCYYYYYY", "CCCYYYYY", "CCCCYYYY", "CCCCCCCC", "CCCCCCCC"], {"C": 7, "Y": 11}, 7, "IN_ST_BL")
    pv(pgt, pct, 12, ["CCCYYYCC", "CCYYYYCC", "YYYYYYCC", "YYYYYYCC", "YYYYYCCC", "YYYYCCCC", "CCCCCCCC", "CCCCCCCC"], {"C": 7, "Y": 11}, 7, "IN_ST_BR")

    # 13..16: Gem Diamond (White 15 diamond on Ice 7)
    pv(pgt, pct, 13, ["CCCCCCCC", "CCCCCCWW", "CCCCCWWW", "CCCCWWWW", "CCCWWWWW", "CCWWWWWW", "CWWWWWWW", "WWWWWWWW"], {"C": 7, "W": 15}, 7, "IN_GM_TL")
    pv(pgt, pct, 14, ["CCCCCCCC", "WWCCCCCC", "WWWCCCCC", "WWWWCCCC", "WWWWWCCC", "WWWWWWCC", "WWWWWWWC", "WWWWWWWW"], {"C": 7, "W": 15}, 7, "IN_GM_TR")
    pv(pgt, pct, 15, ["WWWWWWWW", "CWWWWWWW", "CCWWWWWW", "CCCWWWWW", "CCCCWWWW", "CCCCCWWW", "CCCCCCWW", "CCCCCCCC"], {"C": 7, "W": 15}, 7, "IN_GM_BL")
    pv(pgt, pct, 16, ["WWWWWWWW", "WWWWWWWC", "WWWWWWCC", "WWWWWCCC", "WWWWCCCC", "WWWCCCCC", "WWCCCCCC", "CCCCCCCC"], {"C": 7, "W": 15}, 7, "IN_GM_BR")

    # 17..20: Spike Mine (Red 8 spikes on Ice 7)
    pv(pgt, pct, 17, ["CCCCCCCC", "CRCCCCCC", "CCRRCCCR", "CCCRRRRR", "CCCRRRRR", "CCRRRRRR", "CRRRRRRR", "CCRRRRRR"], {"C": 7, "R": 8}, 7, "IN_MN_TL")
    pv(pgt, pct, 18, ["CCCCCCCC", "CCCCCCRC", "RCCCRRCC", "RRRRRCCC", "RRRRRCCC", "RRRRRRCC", "RRRRRRRC", "RRRRRRCC"], {"C": 7, "R": 8}, 7, "IN_MN_TR")
    pv(pgt, pct, 19, ["CCRRRRRR", "CRRRRRRR", "CCRRRRRR", "CCCRRRRR", "CCCRRRRR", "CCRRCCCR", "CRCCCCCC", "CCCCCCCC"], {"C": 7, "R": 8}, 7, "IN_MN_BL")
    pv(pgt, pct, 20, ["RRRRRRCC", "RRRRRRRC", "RRRRRRCC", "RRRRRCCC", "RRRRRCCC", "RCCCRRCC", "CCCCCCRC", "CCCCCCCC"], {"C": 7, "R": 8}, 7, "IN_MN_BR")

    pgt2, pct2 = make_hud_bezel(7, 15)
    spr_ball = [
        "................", ".....######.....", "...##########...", "..############..",
        "..############..", ".##############.", ".##############.", ".##############.",
        ".##############.", ".##############.", ".##############.", "..############..",
        "..############..", "...##########...", ".....######.....", "................",
    ]
    sgt = encode_sprite_16x16(spr_ball)
    for fn, b in [("in_pgt.bin", pgt), ("in_pct.bin", pct), ("in_pgt2.bin", pgt2), ("in_pct2.bin", pct2), ("in_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


# ============================================================================
# 5) GALAXIES 86 — 6x6 6-Color Symmetric Galaxies + Star Centers
# ============================================================================
def build_galaxies_assets():
    pgt = bytearray(64 * 8)
    pct = bytearray(64 * 8)

    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "GX_BG")

    # Colors: 0=Unassigned(White 15), 1=Red 8, 2=Blue 5, 3=Green 2, 4=Yellow 11, 5=Cyan 7, 6=Magenta 13
    g_cols = [15, 8, 5, 2, 11, 7, 13]
    for ci, col in enumerate(g_cols):
        base = 1 + ci * 4
        pv(pgt, pct, base + 0, ["KKKKKKKK"] + ["KMMMMMMM"] * 7, {"K": 1, "M": col}, col, f"GX_C{ci}_TL")
        pv(pgt, pct, base + 1, ["KKKKKKKK"] + ["MMMMMMMK"] * 7, {"K": 1, "M": col}, col, f"GX_C{ci}_TR")
        pv(pgt, pct, base + 2, ["KMMMMMMM"] * 7 + ["KKKKKKKK"], {"K": 1, "M": col}, col, f"GX_C{ci}_BL")
        pv(pgt, pct, base + 3, ["MMMMMMMK"] * 7 + ["KKKKKKKK"], {"K": 1, "M": col}, col, f"GX_C{ci}_BR")

    # 29..56: Same 7 colors WITH Star Center (Black 1 star in middle of 16x16, or White 15 star on dark!)
    # Black 1 works on ALL 7 colors (15, 8, 5, 2, 11, 7, 13) with <= 2 colors/row!
    star_tl = ["KKKKKKKK", "KMMMMMMM", "KMMMMMMM", "KMMMMMMM", "KMMMMMMM", "KMMMMMMK", "KMMMMMKK", "KMMKKKKK"]
    star_tr = ["KKKKKKKK", "MMMMMMMK", "MMMMMMMK", "MMMMMMMK", "MMMMMMMK", "KMMMMMMK", "KKMMMMMK", "KKKKKMMK"]
    star_bl = ["KMMKKKKK", "KMMMMKKK", "KMMMMKKK", "KMMMKKMK", "KMMKMMMK", "KMMMMMMM", "KMMMMMMM", "KKKKKKKK"]
    star_br = ["KKKKKMMK", "KKKMMMMK", "KKKMMMMK", "KMKKMMMK", "KMMMKMMK", "MMMMMMMK", "MMMMMMMK", "KKKKKKKK"]
    for ci, col in enumerate(g_cols):
        base = 29 + ci * 4
        for i, g in enumerate([star_tl, star_tr, star_bl, star_br]):
            pv(pgt, pct, base + i, g, {"K": 1, "M": col}, col, f"GX_S{ci}_{i}")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    for fn, b in [("gx_pgt.bin", pgt), ("gx_pct.bin", pct), ("gx_pgt2.bin", pgt2), ("gx_pct2.bin", pct2), ("gx_sgt.bin", sgt)]:
        open(os.path.join(OUT_DIR, fn), "wb").write(b)


if __name__ == "__main__":
    build_pearl_assets()
    build_tracks_assets()
    build_signpost_assets()
    build_inertia_assets()
    build_galaxies_assets()
    print("Generated ALL 5 NOVA_PUZZLE Path & Spatial Pack 4 assets cleanly in", OUT_DIR)
