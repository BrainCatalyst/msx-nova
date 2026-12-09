#!/usr/bin/env python3
"""
PJ06 WAVE 11 — 世界のアソビ大全 補完パック 全7タイトル アセット生成 (build/wave11_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for ALL 7 ROMs:
  1) pj06_darts.rom     (DARTS 301 CLUB 86 — Numbered Dartboard, Double/Triple/Bullseye!)
  2) pj06_bowling.rom   (BOWLING PRO 86 — Wood Lane, 10-Pin Rack, Hook Spin & 10-Frame!)
  3) pj06_airhockey.rom (AIR HOCKEY 86 — Neon Ice Rink, 2D Mallet Physics & 7-Pt Match!)
  4) pj06_memory.rom    (MEMORY MATCH 86 — 24-Card 12-Pair Illustrated Cards & Memory CPU!)
  5) pj06_daifugo.rom   (DAIFUGO 86 — Classic President Card Duel w/ 8-Giri & Pairs!)
  6) pj06_speed.rom     (SPEED CARDS 86 — Frantic Real-Time +-1 Card Duel vs CPU!)
  7) pj06_ludo.rom      (LUDO CLUB 86 — 4-Color Cross Board, Dice 1-6, Capture & Home Goal!)
Plus shared font4x8.bin & pre-shifted right-nibble font4x8_r.bin!
"""
import os
import sys
import math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave11_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import build_font4_bin, save_font4_bin


def pv(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def build_shared_fonts():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))
    f4 = build_font4_bin()
    f4_r = bytes((b >> 4) & 0x0F for b in f4)
    with open(os.path.join(OUT_DIR, "font4x8_r.bin"), "wb") as f:
        f.write(f4_r)


def make_hud_bezel(c1, c2):
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "AAAAAAAA", "BBBBBBBB", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "A": c1, "B": c2}, 1)
    return pgt2, pct2


# ============================================================================
# 1) DARTS 301 CLUB 86 — Authentic 20-Sector Circular Dartboard Bitmap (16x16 tiles = 128x128px!)
# ============================================================================
def build_darts_assets():
    """
    Renders a genuine 128x128px (16x16 tiles centered at cols 8..23, rows 0..15) circular steel dartboard
    into Bank 0 (top 128x64 = 128 tiles) & Bank 1 (bot 128x64 = 128 tiles) with STRICT 2-color/8x1-row quantization!
    Also builds pub brick wall background tiles & HW sprites (Crosshair + 3 Stuck Darts!).
    """
    # Standard 20-sector clockwise order starting at 12 o'clock (top):
    SECTORS = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
    cx, cy = 63.5, 63.5

    def board_color(x, y):
        dx = x - cx
        dy = y - cy
        r = math.hypot(dx, dy)
        if r <= 4.5:
            return 8    # Inner Bullseye (50 pts) — Bright Red!
        if r <= 10.0:
            return 2    # Outer Bull (25 pts) — Medium Green!
        if r > 60.0:
            return 1    # Black outer board rim / cabinet
        if r > 55.0:
            return 14 if int(r) == 59 else 1  # Crisp wire ring around outer cabinet
        ang = (math.degrees(math.atan2(dx, -dy)) + 9.0) % 360.0
        sec = int(ang // 18.0) % 20
        odd = sec & 1
        # Wire lines every 18 deg? Keep clean sectors so 2-color/row stays razor sharp!
        if 49.0 <= r <= 55.0:
            return 8 if odd == 0 else 2       # Outer DOUBLE ring (Red / Green)!
        if 30.0 <= r <= 35.5:
            return 8 if odd == 0 else 2       # Inner TRIPLE ring (Red / Green)!
        return 1 if odd == 0 else 11          # Single bed (Black / Cream Yellow)!

    def quantize_8x1(row8):
        # Pick top 2 most frequent colors on this 8px strip!
        uniq = []
        for c in row8:
            if c not in uniq:
                uniq.append(c)
        if len(uniq) == 1:
            return 0xFF, (uniq[0] << 4) | uniq[0]
        counts = sorted(((row8.count(c), c) for c in uniq), reverse=True)
        bg = counts[0][1]
        fg = counts[1][1]
        pat = 0
        for i in range(8):
            if row8[i] != bg:
                pat |= (0x80 >> i)
        return pat, ((fg & 15) << 4) | (bg & 15)

    # Bank 0 & Bank 1 each hold:
    #   Tile 0: Dark Pub Brick Wall (Dark Red 6 + Black 1)
    #   Tile 1: Brass Cabinet Trim (Dark Yellow 10 + Yellow 11)
    #   Tile 2: Black Chalkboard Well (Black 1)
    #   Tiles 16..143 (128 tiles): Top half (Bank 0) & Bot half (Bank 1) of 16x16 Dartboard!
    def build_bank_half(y_tile_start):
        pgt = bytearray(144 * 8)
        pct = bytearray(144 * 8)
        pv(pgt, pct, 0, [
            "KKKKKKKK", "RRRRKRRR", "RRRRKRRR", "RRRRKRRR",
            "KKKKKKKK", "KRRRRRRR", "KRRRRRRR", "KRRRRRRR",
        ], {"K": 1, "R": 6}, 6, "DT_BRICK")
        pv(pgt, pct, 1, [
            "YYYYYYYY", "DDDDDDDD", "DDDDDDDD", "YYYYYYYY",
            "DDDDDDDD", "DDDDDDDD", "DDDDDDDD", "YYYYYYYY",
        ], {"Y": 11, "D": 10}, 10, "DT_TRIM")
        pv(pgt, pct, 2, ["........"] * 8, {".": 1}, 1, "DT_WELL")

        for ty in range(8):
            for tx in range(16):
                tid = 16 + ty * 16 + tx
                for ly in range(8):
                    py = (y_tile_start + ty) * 8 + ly
                    row8 = [board_color(tx * 8 + lx, py) for lx in range(8)]
                    p, c = quantize_8x1(row8)
                    pgt[tid * 8 + ly] = p
                    pct[tid * 8 + ly] = c
        return pgt, pct

    b0_pgt, b0_pct = build_bank_half(0)
    b1_pgt, b1_pct = build_bank_half(8)
    pgt2, pct2 = make_hud_bezel(8, 11)

    # 16x16 HW Sprites: 0=Aiming Crosshair, 1=Stuck Dart Pin w/ Flight!
    spr_xh = [
        ".......##.......", ".......##.......", ".......##.......", ".......##.......",
        ".......##.......", ".......##.......", "................", "######....######",
        "######....######", "................", ".......##.......", ".......##.......",
        ".......##.......", ".......##.......", ".......##.......", ".......##.......",
    ]
    spr_dart = [
        ".......##.......", "......####......", ".....######.....", "......####......",
        ".......##.......", ".......##.......", "......####......", ".....######.....",
        "......####......", ".......##.......",
    ] + ["." * 16] * 6

    sgt = bytearray()
    for sp in (spr_xh, spr_dart):
        sgt.extend(encode_sprite_16x16(sp))

    # Also bake exact 16x16 sector & multiplier score lookup table (at 8px grid or 32x32 4px precision = 1024B!)
    # 32x32 grid over 128x128 dartboard (each cell = 4x4px -> exact dart score 0..60!)
    score_lut = bytearray(32 * 32)
    for gy in range(32):
        for gx in range(32):
            px = gx * 4 + 2
            py = gy * 4 + 2
            dx, dy = px - cx, py - cy
            r = math.hypot(dx, dy)
            if r <= 4.5:
                sc = 50
            elif r <= 10.0:
                sc = 25
            elif r > 55.0:
                sc = 0
            else:
                ang = (math.degrees(math.atan2(dx, -dy)) + 9.0) % 360.0
                base = SECTORS[int(ang // 18.0) % 20]
                if 49.0 <= r <= 55.0:
                    sc = base * 2
                elif 30.0 <= r <= 35.5:
                    sc = base * 3
                else:
                    sc = base
            score_lut[gy * 32 + gx] = sc

    for fn, b in [
        ("dt_pgt0.bin", b0_pgt), ("dt_pct0.bin", b0_pct),
        ("dt_pgt1.bin", b1_pgt), ("dt_pct1.bin", b1_pct),
        ("dt_pgt2.bin", pgt2), ("dt_pct2.bin", pct2),
        ("dt_sgt.bin", sgt), ("dt_score1024.bin", score_lut),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built DARTS 301 CLUB 86 assets (B0+B1={len(b0_pgt)*4}B, ScoreLUT=1024B)")


# ============================================================================
# 2) BOWLING PRO 86 — Wood Lane, Gutters, Arrows & 10-Pin Rack!
# ============================================================================
def build_bowling_assets():
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)

    # 0: Dark Alley Carpet BG (Dark Blue 4 + Black 1)
    pv(pgt, pct, 0, [
        "BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 4, "K": 1}, 4, "BW_BG")
    # 1: Lane Gutter Channel (Black 1 + Gray 14 rail)
    pv(pgt, pct, 1, [
        "GKKKKKKG", "GKKKKKKG", "GKKKKKKG", "GKKKKKKG",
        "GKKKKKKG", "GKKKKKKG", "GKKKKKKG", "GKKKKKKG",
    ], {"K": 1, "G": 14}, 1, "BW_GUTTER")
    # 2: Polished Maple Wood Lane (Yellow 11 + Dark Yellow 10 planks!)
    pv(pgt, pct, 2, [
        "YYYDYYYD", "YYYDYYYD", "YYYDYYYD", "YYYDYYYD",
        "YYYDYYYD", "YYYDYYYD", "YYYDYYYD", "YYYDYYYD",
    ], {"Y": 11, "D": 10}, 11, "BW_WOOD")
    # 3: Lane Aiming Arrow Chevron (Dark Red 6 arrow on Maple 11!)
    pv(pgt, pct, 3, [
        "YYYRRYYY", "YYRRRRYY", "YRRYYRRY", "YYYYYYYY",
        "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 11, "R": 6}, 11, "BW_ARROW")
    # 4: Foul Line Red Strip (Red 8 + Yellow 11)
    pv(pgt, pct, 4, [
        "YYYYYYYY", "YYYYYYYY", "RRRRRRRR", "RRRRRRRR",
        "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 11, "R": 8}, 11, "BW_FOUL")
    # 5: Pin Deck Back Wall (Dark Red 6 + Black 1 pit)
    pv(pgt, pct, 5, [
        "KKKKKKKK", "KKKKKKKK", "RRRRRRRR", "RRRRRRRR",
        "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "R": 6}, 1, "BW_PIT")
    # 6: Standing Bowling Pin (White 15 w/ Red 8 neck stripes on Wood 11 — 2 colors/row!)
    pv(pgt, pct, 6, [
        "YYWWWWYY", "YYWWWWYY", "YYRRRRYY", "YYWWWWYY",
        "YWWWWWWY", "YWWWWWWY", "YWWWWWWY", "YYWWWWYY",
    ], {"Y": 11, "W": 15, "R": 8}, 11, "BW_PIN_UP")
    # 7: Knocked-Down Pin Spot (Wood 11 + subtle Gray 14 mark)
    pv(pgt, pct, 7, [
        "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", "YYYGGYYY",
        "YYYGGYYY", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 11, "G": 14}, 11, "BW_PIN_DN")
    # 8: Neon Lane Border (Cyan 7 + Dark Blue 4)
    pv(pgt, pct, 8, [
        "BBCCCCBB", "BBCCCCBB", "BBCCCCBB", "BBCCCCBB",
        "BBCCCCBB", "BBCCCCBB", "BBCCCCBB", "BBCCCCBB",
    ], {"B": 4, "C": 7}, 4, "BW_NEON")

    pgt2, pct2 = make_hud_bezel(11, 8)

    # 16x16 HW Sprites: 0=Bowling Ball (10x10), 1=Aim/Spin Arrow, 2=Strike Burst!
    spr_ball = [
        "...####.........", ".########.......", "##########......", "###.##.###......",
        "###.##.###......", "##########......", "####..####......", "##########......",
        ".########.......", "...####.........",
    ] + ["." * 16] * 6
    spr_arr = [
        "....##..........", "...####.........", "..######........", ".########.......",
        "....##..........", "....##..........", "....##..........", "....##..........",
    ] + ["." * 16] * 8
    spr_strike = [
        "..##....##......", "...##..##.......", "....####........", ".....##.........",
        "....####........", "...##..##.......", "..##....##......",
    ] + ["." * 16] * 9

    sgt = bytearray()
    for sp in (spr_ball, spr_arr, spr_strike):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("bw_pgt.bin", pgt), ("bw_pct.bin", pct), ("bw_pgt2.bin", pgt2), ("bw_pct2.bin", pct2), ("bw_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built BOWLING PRO 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 3) AIR HOCKEY 86 — Neon Ice Rink & Mallet/Puck Physics!
# ============================================================================
def build_airhockey_assets():
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)

    # 0: White Air-Table Ice Surface (White 15 + Cyan 7 air-jet pinhole!)
    pv(pgt, pct, 0, [
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWCWWWW",
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW",
    ], {"W": 15, "C": 7}, 15, "AH_ICE")
    # 1: Blue Rink Outer Wall (Dark Blue 4 + Cyan 7 trim)
    pv(pgt, pct, 1, [
        "CCCCCCCC", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBBBB", "BBBBBBBB", "BBBBBBBB", "CCCCCCCC",
    ], {"B": 4, "C": 7}, 4, "AH_WALL_H")
    # 2: Vertical Rink Side Wall (Dark Blue 4 + Cyan 7)
    pv(pgt, pct, 2, [
        "CBBBBBBC", "CBBBBBBC", "CBBBBBBC", "CBBBBBBC",
        "CBBBBBBC", "CBBBBBBC", "CBBBBBBC", "CBBBBBBC",
    ], {"B": 4, "C": 7}, 4, "AH_WALL_V")
    # 3: Center Red Face-Off Line (Red 8 on White 15!)
    pv(pgt, pct, 3, [
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "RRRRRRRR",
        "RRRRRRRR", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW",
    ], {"W": 15, "R": 8}, 15, "AH_CLINE")
    # 4: Blue Crease Line (Light Blue 5 on White 15)
    pv(pgt, pct, 4, [
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "BBBBBBBB",
        "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW",
    ], {"W": 15, "B": 5}, 15, "AH_BLINE")
    # 5: Recessed Goal Slot (Black 1 + Red 8 LED goal line!)
    pv(pgt, pct, 5, [
        "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK",
        "KKKKKKKK", "KKKKKKKK", "RRRRRRRR", "RRRRRRRR",
    ], {"K": 1, "R": 8}, 1, "AH_GOAL_T")
    # 6: Bottom Recessed Goal Slot
    pv(pgt, pct, 6, [
        "RRRRRRRR", "RRRRRRRR", "KKKKKKKK", "KKKKKKKK",
        "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "R": 8}, 1, "AH_GOAL_B")
    # 7: Dark Arcade Surround (Black 1)
    pv(pgt, pct, 7, ["........"] * 8, {".": 1}, 1, "AH_BG")

    pgt2, pct2 = make_hud_bezel(7, 8)

    # 16x16 HW Sprites: 0=Mallet Striker (12x12 ring + handle), 1=Puck (8x8 disc!)
    spr_mallet = [
        "...######.......", ".##########.....", ".###....###.....", "###..##..###....",
        "###.####.###....", "###.####.###....", "###..##..###....", ".###....###.....",
        ".##########.....", "...######.......",
    ] + ["." * 16] * 6
    spr_puck = [
        "..####..........", ".######.........", "########........", "########........",
        "########........", "########........", ".######.........", "..####..........",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_mallet, spr_puck):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("ah_pgt.bin", pgt), ("ah_pct.bin", pct), ("ah_pgt2.bin", pgt2), ("ah_pct2.bin", pct2), ("ah_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built AIR HOCKEY 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 4) MEMORY MATCH 86 — 24-Card (12 Rich Illustrated Pairs) Tabletop Felt!
# ============================================================================
def build_memory_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Emerald Tabletop Felt (Dark Green 12 + Medium Green 2 weave)
    pv(pgt, pct, 0, [
        "DDDDDDDD", "DDGDDDDD", "DDDDDDDD", "DDDDDDDD",
        "DDDDDDGD", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 12, "G": 2}, 12, "MM_FELT")
    # 1: Ornate Blue Card Back (Dark Blue 4 + Cyan 7 diamond filigree!)
    pv(pgt, pct, 1, [
        "CCCCCCCC", "CBBBBBBC", "CBBCCBBC", "CBCCCCBC",
        "CBCCCCBC", "CBBCCBBC", "CBBBBBBC", "CCCCCCCC",
    ], {"B": 4, "C": 7}, 4, "MM_BACK")
    # 2: Matched / Cleared Felt Slot (Dark Green 12 w/ subtle shadow frame)
    pv(pgt, pct, 2, [
        "KKKKKKKK", "KDDDDDDK", "KDDDDDDK", "KDDDDDDK",
        "KDDDDDDK", "KDDDDDDK", "KDDDDDDK", "KKKKKKKK",
    ], {"D": 12, "K": 1}, 12, "MM_EMPTY")
    # 3: Card Face Frame Top/Side White
    pv(pgt, pct, 3, [
        "KKKKKKKK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK",
        "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KKKKKKKK",
    ], {"W": 15, "K": 1}, 15, "MM_BLANK")

    # 12 Bold Iconic Face Symbols (Tiles 4..15 — each white card face w/ vivid icon color!)
    icons = [
        (8,  ["WWWWWWWW", "WIIWWIIW", "IIIIIIII", "IIIIIIII", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWWWWWWW"]),  # 4: Red Heart
        (1,  ["WWWWWWWW", "WWWIIWWW", "WWIIIIWW", "WIIIIIIW", "IIIIIIII", "WIIWWIIW", "WWWIIWWW", "WWIIIIWW"]),  # 5: Black Spade
        (9,  ["WWWWWWWW", "WWWIIWWW", "WWIIIIWW", "WIIIIIIW", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWWWWWWW"]),  # 6: Light Red Diamond
        (1,  ["WWWWWWWW", "WWIIIIWW", "WWIIIIWW", "IIIIIIII", "IIIIIIII", "WWIIIIWW", "WWWIIWWW", "WWIIIIWW"]),  # 7: Black Club
        (10, ["WWWWWWWW", "WIWWWWII", "WIIWWIIW", "WIIIIIIW", "WIIIIIIW", "WIIIIIIW", "WIIIIIIW", "WWWWWWWW"]),  # 8: Gold Crown
        (11, ["WWWWWWWW", "WWWIIWWW", "WWWIIWWW", "IIIIIIII", "WWIIIIWW", "WIIWWIIW", "WIWWWWII", "WWWWWWWW"]),  # 9: Yellow Star
        (7,  ["WWWWWWWW", "WWIIIIWW", "WIIIIIIW", "IIIIIIII", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWWWWWWW"]),  # 10: Cyan Gem
        (13, ["WWWWWWWW", "WWWIIWWW", "WWIIIIWW", "WWIIIIWW", "WIIIIIIW", "IIIIIIII", "WWWIIWWW", "WWWWWWWW"]),  # 11: Magenta Bell
        (6,  ["WWWWWWWW", "WWWIIWWW", "WIIWWIIW", "WWIIIIWW", "IIIIIIII", "WWIIIIWW", "WIIWWIIW", "WWWIIWWW"]),  # 12: Crimson Sun
        (4,  ["WWWWWWWW", "WWWIIWWW", "WWIIIIWW", "WWWIIWWW", "WIIIIIIW", "WIWWWWII", "WWIIIIWW", "WWWWWWWW"]),  # 13: Blue Anchor
        (2,  ["WWWWWWWW", "WWIIIIWW", "WIIWWIIW", "WWIIIIWW", "WWWIIWWW", "WWWIIIWW", "WWWIIWWW", "WWWIIIWW"]),  # 14: Green Key
        (8,  ["WWWWWWWW", "WWWWIIWW", "WWWIIWWW", "WWIIIIWW", "WIIWWIIW", "IIIWWIII", "WIIWWIIW", "WWWWWWWW"]),  # 15: Red Cherry
    ]
    for idx, (col, pat) in enumerate(icons):
        pv(pgt, pct, 4 + idx, pat, {"W": 15, "I": col}, 15, f"MM_ICON_{idx}")

    pgt2, pct2 = make_hud_bezel(11, 2)

    # 16x16 HW Sprite: Bright Yellow Selection Frame (16x16!)
    spr_cur = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "#..............#", "................", "................", "................",
        "................", "................", "................", "#..............#",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr_cur)

    for fn, b in [("mm_pgt.bin", pgt), ("mm_pct.bin", pct), ("mm_pgt2.bin", pgt2), ("mm_pct2.bin", pct2), ("mm_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built MEMORY MATCH 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 5) SHARED COMPACT CARD ATLAS FOR DAIFUGO 86 & SPEED CARDS 86 (16x16 Crisp Cards!)
# ============================================================================
def build_card_duel_assets():
    """
    Crisp 16x16 Playing Cards (Top 2 tiles = Rank + Suit, Bot 2 tiles = Framed White Base)
    so up to 10 cards fit cleanly on one row with ZERO color clash & instant readability!
    Tile Map (Bank 0 & Bank 1 identical):
      0: Emerald Felt BG
      1: Dark Felt Table Rim
      2: Card Back (Blue/Cyan)
      3: Card Bottom Left (White w/ Black border)
      4: Card Bottom Right (White w/ Black border)
      5..17: Rank Tiles '3','4','5','6','7','8','9','T','J','Q','K','A','2' (Black on White!)
      18..30: Same 13 Rank Tiles in BRIGHT RED (8 on White!)
      31: Black Spade Suit Tile
      32: Red Heart Suit Tile
      33: Red Diamond Suit Tile
      34: Black Club Suit Tile
      35: Empty Card Slot Outline
    """
    pgt = bytearray(40 * 8)
    pct = bytearray(40 * 8)

    pv(pgt, pct, 0, [
        "DDDDDDDD", "DDGDDDDD", "DDDDDDDD", "DDDDDDDD",
        "DDDDDDGD", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 12, "G": 2}, 12, "CD_FELT")
    pv(pgt, pct, 1, [
        "YYYYYYYY", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD",
        "DDDDDDDD", "DDDDDDDD", "DDDDDDDD", "YYYYYYYY",
    ], {"D": 12, "Y": 10}, 12, "CD_RIM")
    pv(pgt, pct, 2, [
        "CCCCCCCC", "CBBBBBBC", "CBBCCBBC", "CBCCCCBC",
        "CBCCCCBC", "CBBCCBBC", "CBBBBBBC", "CCCCCCCC",
    ], {"B": 4, "C": 7}, 4, "CD_BACK")
    pv(pgt, pct, 3, [
        "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KWWWWWWW",
        "KWWWWWWW", "KWWWWWWW", "KWWWWWWW", "KKKKKKKK",
    ], {"W": 15, "K": 1}, 15, "CD_BL")
    pv(pgt, pct, 4, [
        "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "WWWWWWWK",
        "WWWWWWWK", "WWWWWWWK", "WWWWWWWK", "KKKKKKKK",
    ], {"W": 15, "K": 1}, 15, "CD_BR")

    # 13 Crisp 6x6 Rank Glyphs inside 8x8 white card top-left (3,4,5,6,7,8,9,10,J,Q,K,A,2)!
    ranks = [
        ["KKKKKKKK", "KWWWWWWK", "KWIIIIWK", "KWWWWIIW", "KWIIIIWK", "KWWWWIIW", "KWIIIIWK", "KWWWWWWW"],  # 3
        ["KKKKKKKK", "KWWWWWWW", "KWIIWIIW", "KWIIWIIW", "KWIIIIIW", "KWWWWIIW", "KWWWWIIW", "KWWWWWWW"],  # 4
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIIW", "KWIIWWWW", "KWIIIIWW", "KWWWWIIW", "KWIIIIWW", "KWWWWWWW"],  # 5
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIWW", "KWIIWWWW", "KWIIIIIW", "KWIIWIIW", "KWIIIIWW", "KWWWWWWW"],  # 6
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIIW", "KWWWWIIW", "KWWWIIWW", "KWWIIWWW", "KWWIIWWW", "KWWWWWWW"],  # 7
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIWW", "KWIIWIIW", "KWIIIIWW", "KWIIWIIW", "KWIIIIWW", "KWWWWWWW"],  # 8
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIWW", "KWIIWIIW", "KWIIIIIW", "KWWWWIIW", "KWIIIIWW", "KWWWWWWW"],  # 9
        ["KKKKKKKK", "KWWWWWWW", "KWIWIIIW", "KWIWIWIW", "KWIWIWIW", "KWIWIWIW", "KWIWIIIW", "KWWWWWWW"],  # 10!
        ["KKKKKKKK", "KWWWWWWW", "KWWIIIIW", "KWWWWIIW", "KWWWWIIW", "KWIIWIIW", "KWWIIIWW", "KWWWWWWW"],  # J
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIWW", "KWIIWIIW", "KWIIWIIW", "KWIIIIIW", "KWWWWIIW", "KWWWWWWW"],  # Q
        ["KKKKKKKK", "KWWWWWWW", "KWIIWIIW", "KWIIWIIW", "KWIIIIWW", "KWIIWIIW", "KWIIWIIW", "KWWWWWWW"],  # K
        ["KKKKKKKK", "KWWWWWWW", "KWWIIIWW", "KWIIWIIW", "KWIIIIIW", "KWIIWIIW", "KWIIWIIW", "KWWWWWWW"],  # A
        ["KKKKKKKK", "KWWWWWWW", "KWIIIIWW", "KWWWWIIW", "KWWIIIWW", "KWIIWWWW", "KWIIIIIW", "KWWWWWWW"],  # 2
    ]
    # Note: top row is all black border K, rows 1..7 are white W + rank ink I (strictly 2 colors/row!)
    for idx, pat in enumerate(ranks):
        # Black rank (5..17)
        pv(pgt, pct, 5 + idx, pat, {"K": 1, "W": 15, "I": 1}, 15, f"CD_RK_B_{idx}")
        # Red rank (18..30): row 0 black border -> rows 1..7 red ink on white!
        red_pat = ["KKKKKKKK"] + [r.replace("K", "W") for r in pat[1:]]
        pv(pgt, pct, 18 + idx, red_pat, {"K": 1, "W": 15, "I": 8}, 15, f"CD_RK_R_{idx}")

    # 31..34: 4 Suit Tiles (Top-Right of card: top row black border, rows 1..7 suit on white!)
    suits = [
        (1, ["KKKKKKKK", "WWWIIWWW", "WWIIIIWW", "WIIIIIIW", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWIIIIWW"]),  # 31: Spade
        (8, ["KKKKKKKK", "WIIWWIIW", "IIIIIIII", "IIIIIIII", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWWWWWWW"]),  # 32: Heart
        (8, ["KKKKKKKK", "WWWIIWWW", "WWIIIIWW", "WIIIIIIW", "WIIIIIIW", "WWIIIIWW", "WWWIIWWW", "WWWWWWWW"]),  # 33: Diamond
        (1, ["KKKKKKKK", "WWIIIIWW", "WWIIIIWW", "IIIIIIII", "WIIIIIIW", "WWWIIWWW", "WWIIIIWW", "WWWWWWWW"]),  # 34: Club
    ]
    for i, (col, pat) in enumerate(suits):
        pv(pgt, pct, 31 + i, pat, {"K": 1, "W": 15, "I": col}, 15, f"CD_SUIT_{i}")

    # 35: Empty Dashed Card Slot on Felt
    pv(pgt, pct, 35, [
        "GGGGGGGG", "GDDDDDDG", "GDDDDDDG", "GDDDDDDG",
        "GDDDDDDG", "GDDDDDDG", "GDDDDDDG", "GGGGGGGG",
    ], {"D": 12, "G": 3}, 12, "CD_SLOT")

    pgt2, pct2 = make_hud_bezel(11, 3)

    # 16x16 HW Sprite: Selection Arrow / Frame
    spr_cur = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr_cur)

    for fn, b in [("cd_pgt.bin", pgt), ("cd_pct.bin", pct), ("cd_pgt2.bin", pgt2), ("cd_pct2.bin", pct2), ("cd_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built DAIFUGO & SPEED shared Card assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 6) LUDO CLUB 86 — 4-Color Cross Board, Safe Stars, Dice & Pawn Sprites!
# ============================================================================
def build_ludo_assets():
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)

    # 0: Dark Wood Tabletop BG (Dark Red 6 + Black 1 grain)
    pv(pgt, pct, 0, [
        "RRRRRRRR", "RRRRKRRR", "RRRRRRRR", "RRRRRRRR",
        "KRRRRRRR", "RRRRRRRR", "RRRRRRRR", "RRRRRRRR",
    ], {"R": 6, "K": 1}, 6, "LD_WOOD")
    # 1: White Track Square (White 15 w/ Black 1 border)
    pv(pgt, pct, 1, [
        "KKKKKKKK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK",
        "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KKKKKKKK",
    ], {"W": 15, "K": 1}, 15, "LD_TRACK")
    # 2: Safe Star Square (Bright Yellow 11 star on Dark Blue 4 safe square!)
    pv(pgt, pct, 2, [
        "KKKKKKKK", "BBBYYBBB", "BBYYYYBB", "BYYYYYYB",
        "BBYYYYBB", "BBYBBYBB", "BBBBBBBB", "KKKKKKKK",
    ], {"B": 4, "K": 1, "Y": 11}, 4, "LD_STAR")
    # 3..6: 4 Color Home / Stretch Squares (Red 8, Blue 5, Green 2, Yellow 11)
    for idx, c in enumerate((8, 5, 2, 11)):
        pv(pgt, pct, 3 + idx, [
            "KKKKKKKK", "KCCCCCCK", "KCCCCCCK", "KCCCCCCK",
            "KCCCCCCK", "KCCCCCCK", "KCCCCCCK", "KKKKKKKK",
        ], {"C": c, "K": 1}, c, f"LD_COL_{idx}")
    # 7: Center Goal Crown Square (Yellow 11 crown on Black 1!)
    pv(pgt, pct, 7, [
        "YYYYYYYY", "KKKKKKKK", "KYKYYKYK", "KYYYYYYK",
        "KYYYYYYK", "KYYYYYYK", "KKKKKKKK", "YYYYYYYY",
    ], {"Y": 11, "K": 1}, 1, "LD_GOAL")
    # 8..13: Crisp 8x8 Die Faces 1..6 (White 15 die w/ Black 1 pips!)
    dice_pips = [
        ["KKKKKKKK", "KWWWWWWK", "KWWWWWWK", "KWWKKWWK", "KWWKKWWK", "KWWWWWWK", "KWWWWWWK", "KKKKKKKK"],  # 1
        ["KKKKKKKK", "KWKWWWWK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KWWWWKWK", "KWWWWWWK", "KKKKKKKK"],  # 2
        ["KKKKKKKK", "KWKWWWWK", "KWWWWWWK", "KWWKWWWK", "KWWWWWWK", "KWWWWKWK", "KWWWWWWK", "KKKKKKKK"],  # 3
        ["KKKKKKKK", "KWKWWKWK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KWKWWKWK", "KWWWWWWK", "KKKKKKKK"],  # 4
        ["KKKKKKKK", "KWKWWKWK", "KWWWWWWK", "KWWKWWWK", "KWWWWWWK", "KWKWWKWK", "KWWWWWWK", "KKKKKKKK"],  # 5
        ["KKKKKKKK", "KWKWWKWK", "KWWWWWWK", "KWKWWKWK", "KWWWWWWK", "KWKWWKWK", "KWWWWWWK", "KKKKKKKK"],  # 6
    ]
    for i, pat in enumerate(dice_pips):
        pv(pgt, pct, 8 + i, pat, {"W": 15, "K": 1}, 15, f"LD_DIE_{i+1}")

    pgt2, pct2 = make_hud_bezel(11, 5)

    # 16x16 HW Sprites: 0=Ludo Pawn (6x7), 1=Selection Halo (10x10)
    spr_pawn = [
        "..####..........", ".######.........", "..####..........", "..####..........",
        ".######.........", "########........", "########........",
    ] + ["." * 16] * 9
    spr_halo = [
        ".########.......", "#........#......", "#........#......", "#........#......",
        "#........#......", "#........#......", "#........#......", ".########.......",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_pawn, spr_halo):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("ld_pgt.bin", pgt), ("ld_pct.bin", pct), ("ld_pgt2.bin", pgt2), ("ld_pct2.bin", pct2), ("ld_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)
    print(f"Built LUDO CLUB 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_shared_fonts()
    build_darts_assets()
    build_bowling_assets()
    build_airhockey_assets()
    build_memory_assets()
    build_card_duel_assets()
    build_ludo_assets()
    print("Generated ALL Wave 11 (世界のアソビ大全 補完7本) assets cleanly in", OUT_DIR)
