#!/usr/bin/env python3
"""
PJ06 WAVE 8 — PHYSICS SPORTS & ARCADE CLASSICS QUARTET ASSET GENERATOR (build/wave8_assets/)
Generates strictly zero-clash (verify_8x8) TMS9918A SCREEN 2 assets for ALL 4 Wave 8 ROMs:
  1) pj06_golf.rom      (MASTERS GOLF 86 — Top-Down 3-Hole Golf w/ Wind, Clubs & 3D Arc!)
  2) pj06_billiards.rom (9-BALL CLUB 86 — 2D Rigid-Body Billiards w/ BG+HW Hybrid Balls!)
  3) pj06_qix.rom       (QIX TERRITORY 86 — Real-Time Flood-Fill Territory Capture!)
  4) pj06_toprace.rom   (SUPER SPRINT 86 — 64x32 Scrolling Top-Down Drift Circuit Racer!)
Plus shared font4x8.bin & pre-shifted right-nibble font4x8_r.bin!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave8_assets")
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


def build_golf_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Rough Grass (Dark Green 12 + subtle Black 1 blades)
    pv(pgt, pct, 0, [
        "GGGGGGGG", "GGKGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGGKG", "GGGGGGGG", "GKGGGGGG", "GGGGGGGG",
    ], {"G": 12, "K": 1}, 12, "GF_ROUGH")
    # 1: Fairway Bright Turf (Medium Green 2 w/ mowed light green 3 stripe)
    pv(pgt, pct, 1, [
        "GGGGGGGG", "LLLLLLLL", "GGGGGGGG", "GGGGGGGG",
        "GGGGGGGG", "LLLLLLLL", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "L": 3}, 2, "GF_FAIR")
    # 2: Sand Bunker (Warm Yellow 11 w/ Dark Yellow 10 ripple)
    pv(pgt, pct, 2, [
        "YYYYYYYY", "YYDDYYYY", "YYYYYYYY", "YYYYDDYY",
        "YYYYYYYY", "YDDYYYYY", "YYYYYYYY", "YYYYYDDY",
    ], {"Y": 11, "D": 10}, 11, "GF_SAND")
    # 3: Water Hazard (Light Blue 5 w/ Cyan 7 wave shimmer)
    pv(pgt, pct, 3, [
        "BBBBBBBB", "BBCCBBBB", "BBBBBBBB", "BBBBBBCC",
        "BBBBBBBB", "BBBBCCBB", "BBBBBBBB", "CCBBBBBB",
    ], {"B": 5, "C": 7}, 5, "GF_WATER")
    # 4: Putting Green (Crisp Light Green 3)
    pv(pgt, pct, 4, [
        "LLLLLLLL", "LLLLLLLL", "LLLLLLLL", "LLLLLLLL",
        "LLLLLLLL", "LLLLLLLL", "LLLLLLLL", "LLLLLLLL",
    ], {"L": 3}, 3, "GF_GREEN")
    # 5: Cup Hole on Green (Black 1 circle on Light Green 3)
    pv(pgt, pct, 5, [
        "LLLLLLLL", "LLKKKKLL", "LKKKKKKL", "LKKKKKKL",
        "LKKKKKKL", "LKKKKKKL", "LLKKKKLL", "LLLLLLLL",
    ], {"L": 3, "K": 1}, 3, "GF_CUP")
    # 6: Pine Tree Obstacle (Emerald foliage + brown trunk on rough)
    pv(pgt, pct, 6, [
        "GGGLLGGG", "GGLLLLGG", "GLLLLLLG", "GLLLLLLG",
        "GGLLLLGG", "GGGDGGGG", "GGGDDGGG", "GGGGGGGG",
    ], {"G": 12, "L": 2, "D": 6}, 12, "GF_TREE")
    # 7: Tee Box Marker (White dots on Fairway)
    pv(pgt, pct, 7, [
        "GGGGGGGG", "GWWGGWWG", "GWWGGWWG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "W": 15}, 2, "GF_TEE")
    # 8: Green Collar Rim (Fairway border)
    pv(pgt, pct, 8, [
        "LLLLLLLL", "LGGGGGG.", "LGGGGGG.", "LGGGGGG.",
        "LGGGGGG.", "LGGGGGG.", "LGGGGGG.", "LLLLLLLL",
    ], {"L": 3, "G": 2, ".": 2}, 2, "GF_RIM")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "LLLLLLLL", "YYYYYYYY", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "L": 3, "Y": 11}, 1)

    # 16x16 HW Sprites (top-left aligned):
    #   0: Golf Ball (4x4 crisp white)   1: Ball Ground Shadow (4x3)
    #   2: Aim Direction Dot (3x3)       3: Cup Red Flag Pennant (8x10)
    spr_ball = [
        ".##.............",
        "####............",
        "####............",
        ".##.............",
    ] + ["." * 16] * 12
    spr_shad = [
        ".##.............",
        "####............",
        ".##.............",
    ] + ["." * 16] * 13
    spr_aim = [
        ".#..............",
        "###.............",
        ".#..............",
    ] + ["." * 16] * 13
    spr_flag = [
        "..#####.........",
        "..######........",
        "..#####.........",
        "..#.............",
        "..#.............",
        "..#.............",
        "..#.............",
        "..#.............",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_ball, spr_shad, spr_aim, spr_flag):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("gf_pgt.bin", pgt), ("gf_pct.bin", pct), ("gf_pgt2.bin", pgt2), ("gf_pct2.bin", pct2), ("gf_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built MASTERS GOLF 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_billiards_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Emerald Pool Table Felt (Medium Green 2)
    pv(pgt, pct, 0, ["GGGGGGGG"] * 8, {"G": 2}, 2, "BL_FELT")
    # 1: Mahogany Wooden Cushion Frame (Dark Red 6 + Amber 10 trim)
    pv(pgt, pct, 1, [
        "YYYYYYYY", "RRRRRRRR", "RRRRRRRR", "RRRRRRRR",
        "RRRRRRRR", "RRRRRRRR", "RRRRRRRR", "KKKKKKKK",
    ], {"Y": 10, "R": 6, "K": 1}, 6, "BL_RAIL_H")
    # 2: Vertical Wooden Cushion Frame (with subtle amber highlight)
    pv(pgt, pct, 2, [
        "YRRRRRRY", "YRRRRRRY", "YRRRRRRY", "YRRRRRRY",
        "YRRRRRRY", "YRRRRRRY", "YRRRRRRY", "YRRRRRRY",
    ], {"Y": 10, "R": 6}, 6, "BL_RAIL_V")
    # 3: Corner / Side Pocket (Black 1 hole on Mahogany 6)
    pv(pgt, pct, 3, [
        "RRKKKKRR", "RKKKKKKR", "KKKKKKKK", "KKKKKKKK",
        "KKKKKKKK", "KKKKKKKK", "RKKKKKKR", "RRKKKKRR",
    ], {"R": 6, "K": 1}, 6, "BL_POCKET")
    # 4: Felt Break Spot / Head String Mark (White dot on Felt 2)
    pv(pgt, pct, 4, [
        "GGGGGGGG", "GGGGGGGG", "GGGGGGGG", "GGGWWGGG",
        "GGGWWGGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "W": 15}, 2, "BL_SPOT")
    # 5: Cushion Diamond Sight Marker (White dot on Mahogany 6)
    pv(pgt, pct, 5, [
        "RRRRRRRR", "RRRRRRRR", "RRRWWWRR", "RRWWWWWR",
        "RRRWWWRR", "RRRRRRRR", "RRRRRRRR", "KKKKKKKK",
    ], {"R": 6, "W": 15, "K": 1}, 6, "BL_DIAM")

    # 6..12: Static Resting Pool Balls on Felt (8x8 BG -> ZERO sprite dropout!)
    # Strictly 2 colors per scanline (Green 2 felt + ball color)!
    ball_specs = [
        (6, 15, "BL_CUE"),   # White Cue Ball
        (7, 11, "BL_B1"),    # 1-Ball Yellow
        (8, 5,  "BL_B2"),    # 2-Ball Light Blue
        (9, 8,  "BL_B3"),    # 3-Ball Crimson Red
        (10, 13, "BL_B4"),   # 4-Ball Magenta
        (11, 7,  "BL_B5"),   # 5-Ball Cyan
        (12, 10, "BL_B9"),   # 9-Ball Gold (w/ white center stripe!)
    ]
    for tidx, col, name in ball_specs:
        if tidx == 12:
            # 9-Ball Striped Gold + White middle rows (2 colors per row: felt+gold or felt+white!)
            pv(pgt, pct, tidx, [
                "GGCCCCGG", "GCCCCCC.", "GWWWWWW.", "GWWWWWW.",
                "GCCCCCC.", "GGCCCCGG", "GGGGGGGG", "GGGGGGGG",
            ], {"G": 2, ".": 2, "C": col, "W": 15}, 2, name)
        else:
            pv(pgt, pct, tidx, [
                "GGCCCCGG", "GCCCCCC.", "GCCCCCC.", "GCCCCCC.",
                "GCCCCCC.", "GGCCCCGG", "GGGGGGGG", "GGGGGGGG",
            ], {"G": 2, ".": 2, "C": col}, 2, name)

    pgt2 = bytearray(16 * 8)
    pct2 = bytearray(16 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "GGGGGGGG", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "G": 3}, 1)
    # 2..7: Off-table HUD Ball Color Icons on Black 1! (1=Yel, 2=Blu, 3=Red, 4=Mag, 5=Cyn, 9=GoldStripe)
    hud_balls = [(2, 11, "HB1"), (3, 5, "HB2"), (4, 8, "HB3"), (5, 13, "HB4"), (6, 7, "HB5"), (7, 10, "HB9")]
    for tidx, col, nm in hud_balls:
        if tidx == 7:
            pv(pgt2, pct2, tidx, [
                "........", "..CCCC..", ".CCCCCC.", ".WWWWWW.",
                ".WWWWWW.", ".CCCCCC.", "..CCCC..", "........",
            ], {".": 1, "C": col, "W": 15}, 1, nm)
        else:
            pv(pgt2, pct2, tidx, [
                "........", "..CCCC..", ".CCCCCC.", ".CCCCCC.",
                ".CCCCCC.", ".CCCCCC.", "..CCCC..", "........",
            ], {".": 1, "C": col}, 1, nm)
    # 8: Pocketed / Empty Ball Tray Slot (dim gray ring)
    pv(pgt2, pct2, 8, [
        "........", "..GGGG..", ".G....G.", ".G....G.",
        ".G....G.", ".G....G.", "..GGGG..", "........",
    ], {".": 1, "G": 14}, 1, "HB_EMPTY")
    # 9..14: Crisp Ball Numbers 1, 2, 3, 4, 5, 9 matching each ball color!
    num_glyphs = [
        (9,  11, "HN1", ["........", "...CC...", "..CCC...", "...CC...", "...CC...", "...CC...", "..CCCC..", "........"]),
        (10, 5,  "HN2", ["........", "..CCCC..", ".CC..CC.", "....CC..", "..CCC...", ".CC.....", ".CCCCCC.", "........"]),
        (11, 8,  "HN3", ["........", "..CCCC..", ".CC..CC.", "...CCC..", ".....CC.", ".CC..CC.", "..CCCC..", "........"]),
        (12, 13, "HN4", ["........", "....CC..", "...CCC..", "..CCCC..", ".CC.CC..", ".CCCCCC.", "....CC..", "........"]),
        (13, 7,  "HN5", ["........", ".CCCCCC.", ".CC.....", ".CCCCC..", ".....CC.", ".CC..CC.", "..CCCC..", "........"]),
        (14, 11, "HN9", ["........", "..CCCC..", ".CC..CC.", "..CCCCC.", ".....CC.", ".CC..CC.", "..CCCC..", "........"]),
    ]
    for tidx, col, nm, grid in num_glyphs:
        pv(pgt2, pct2, tidx, grid, {".": 1, "C": col}, 1, nm)

    # 16x16 HW Sprites (top-left aligned):
    #   0: 6x6 Smooth Rolling Pool Ball   1: Aim Line Dot (2x2)
    spr_ball = [
        "..####..........",
        ".######.........",
        ".######.........",
        ".######.........",
        ".######.........",
        "..####..........",
    ] + ["." * 16] * 10
    spr_dot = [
        "##..............",
        "##..............",
    ] + ["." * 16] * 14

    sgt = bytearray()
    for sp in (spr_ball, spr_dot):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("bl_pgt.bin", pgt), ("bl_pct.bin", pct), ("bl_pgt2.bin", pgt2), ("bl_pct2.bin", pct2), ("bl_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built 9-BALL CLUB 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_qix_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Unclaimed Dark Void (Black 1 w/ subtle Dark Blue 4 corner dot)
    pv(pgt, pct, 0, [
        "........", "........", "........", "...B....",
        "........", "........", "........", "........",
    ], {".": 1, "B": 4}, 1, "QX_VOID")
    # 1: Safe Border / Claimed Wall Edge (Crisp White 15 frame on Cyan 7)
    pv(pgt, pct, 1, [
        "WWWWWWWW", "WCCCCCCW", "WCCCCCCW", "WCCCCCCW",
        "WCCCCCCW", "WCCCCCCW", "WCCCCCCW", "WWWWWWWW",
    ], {"W": 15, "C": 7}, 7, "QX_WALL")
    # 2: Active Drawing Trail (Glowing Yellow 11 core on Black 1)
    pv(pgt, pct, 2, [
        "........", "..YYYY..", ".YYYYYY.", ".YYYYYY.",
        ".YYYYYY.", ".YYYYYY.", "..YYYY..", "........",
    ], {".": 1, "Y": 11}, 1, "QX_TRAIL")
    # 3: Claimed Territory Fill — Royal Blue Grid (Dark Blue 4 + Light Blue 5)
    pv(pgt, pct, 3, [
        "LLLLLLLL", "LBBBBBBB", "LBBBBBBB", "LBBBBBBB",
        "LBBBBBBB", "LBBBBBBB", "LBBBBBBB", "LBBBBBBB",
    ], {"L": 5, "B": 4}, 4, "QX_FILL")
    # 4: Fast/Big Bonus Territory Fill — Crimson/Gold Lattice!
    pv(pgt, pct, 4, [
        "YYYYYYYY", "YRRRRRRR", "YRRRRRRR", "YRRRRRRR",
        "YRRRRRRR", "YRRRRRRR", "YRRRRRRR", "YRRRRRRR",
    ], {"Y": 10, "R": 6}, 6, "QX_BONUS")
    # 5: Burning Fuse Trail (Crimson Red 8 + Gold Spark rows on Black 1 -> 2 colors/row!)
    pv(pgt, pct, 5, [
        "........", "..YYYY..", ".RRRRRR.", ".RRRRRR.",
        ".YYYYYY.", ".RRRRRR.", "..RRRR..", "........",
    ], {".": 1, "R": 8, "Y": 11}, 1, "QX_BURN")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "MMMMMMMM", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "M": 13}, 1)

    # 16x16 HW Sprites:
    #   0: 8x8 Diamond Marker (White)   1: 16x16 QIX Geometric Vector Core (Magenta)
    #   2: 16x16 QIX Outer Energy Wing (Gold)   3: 8x8 Border Sparx (Red)
    spr_pl = [
        "...##...........",
        "..####..........",
        ".######.........",
        "###..###........",
        "###..###........",
        ".######.........",
        "..####..........",
        "...##...........",
    ] + ["." * 16] * 8
    spr_qix1 = [
        ".......##.......",
        "......####......",
        ".....##..##.....",
        "....##....##....",
        "...##..##..##...",
        "..##..####..##..",
        ".##..##..##..##.",
        "##..##....##..##",
        "##..##....##..##",
        ".##..##..##..##.",
        "..##..####..##..",
        "...##..##..##...",
        "....##....##....",
        ".....##..##.....",
        "......####......",
        ".......##.......",
    ]
    spr_qix2 = [
        "##............##",
        ".##..........##.",
        "..##........##..",
        "...##......##...",
        "....##....##....",
        ".....##..##.....",
        "......####......",
        ".......##.......",
        ".......##.......",
        "......####......",
        ".....##..##.....",
        "....##....##....",
        "...##......##...",
        "..##........##..",
        ".##..........##.",
        "##............##",
    ]
    spr_sp = [
        "#..##..#........",
        ".#.##.#.........",
        "..####..........",
        "########........",
        "..####..........",
        ".#.##.#.........",
        "#..##..#........",
        "................",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_pl, spr_qix1, spr_qix2, spr_sp):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("qx_pgt.bin", pgt), ("qx_pct.bin", pct), ("qx_pgt2.bin", pgt2), ("qx_pct2.bin", pct2), ("qx_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built QIX TERRITORY 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_toprace_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Trackside Meadow Grass (Dark Green 12 + Green 2 tuft)
    pv(pgt, pct, 0, [
        "GGGGGGGG", "GGLGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGLGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 12, "L": 2}, 12, "TR_GRASS")
    # 1: Smooth Tarmac Asphalt Road (Black 1 + subtle Gray 14 texture)
    pv(pgt, pct, 1, [
        "KKKKKKKK", "KKKKKKKK", "KKGKKKKK", "KKKKKKKK",
        "KKKKKKKK", "KKKKKKGK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "G": 14}, 1, "TR_ROAD")
    # 2: Red & White Racing Kerb Rumble Strip!
    pv(pgt, pct, 2, [
        "RRRRWWWW", "RRRRWWWW", "RRRRWWWW", "RRRRWWWW",
        "WWWWRRRR", "WWWWRRRR", "WWWWRRRR", "WWWWRRRR",
    ], {"R": 8, "W": 15}, 8, "TR_KERB")
    # 3: Outer Tire Barrier Wall (Gray 14 / Black 1)
    pv(pgt, pct, 3, [
        "GGGGGGGG", "GKKKKKKG", "GKGGGGKG", "GKGGGGKG",
        "GKGGGGKG", "GKGGGGKG", "GKKKKKKG", "GGGGGGGG",
    ], {"G": 14, "K": 1}, 1, "TR_WALL")
    # 4: Checkered Start/Finish Line (White 15 / Black 1)
    pv(pgt, pct, 4, [
        "WWKKWWKK", "WWKKWWKK", "KKWWKKWW", "KKWWKKWW",
        "WWKKWWKK", "WWKKWWKK", "KKWWKKWW", "KKWWKKWW",
    ], {"W": 15, "K": 1}, 1, "TR_START")
    # 5: Turbo Boost Chevron Pad (Cyan 7 on Black 1!)
    pv(pgt, pct, 5, [
        "KKCCKKKK", "KKKCCKKK", "KKKKCCKK", "KKKKKCCK",
        "KKKKKCCK", "KKKKCCKK", "KKKCCKKK", "KKCCKKKK",
    ], {"K": 1, "C": 7}, 1, "TR_BOOST")
    # 6: Oil Slick Hazard (Dark Blue 4 puddle on Black 1)
    pv(pgt, pct, 6, [
        "KKKKKKKK", "KKBBBBKK", "KBBBBBBK", "KBBBBBBK",
        "KBBBBBBK", "KKBBBBKK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "B": 4}, 1, "TR_OIL")
    # 7: Road Center Yellow Dashed Line (Yellow 11 on Black 1)
    pv(pgt, pct, 7, [
        "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKYYYYKK",
        "KKYYYYKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "Y": 11}, 1, "TR_DASH")
    # 8..11: Smooth 45-deg Diagonal Grass/Asphalt Curve Corners (strictly 2 colors: Grass 12 + Tarmac 1!)
    # 8=NW grass (top-left grass, bot-right road), 9=NE grass, 10=SW grass, 11=SE grass
    pv(pgt, pct, 8, [
        "GGGGGGGG", "GGGGGGGK", "GGGGGGKK", "GGGGGKKK",
        "GGGGKKKK", "GGGKKKKK", "GGKKKKKK", "GKKKKKKK",
    ], {"G": 12, "K": 1}, 1, "TR_DIAG_NW")
    pv(pgt, pct, 9, [
        "GGGGGGGG", "KGGGGGGG", "KKGGGGGG", "KKKGGGGG",
        "KKKKGGGG", "KKKKKGGG", "KKKKKKGG", "KKKKKKKG",
    ], {"G": 12, "K": 1}, 1, "TR_DIAG_NE")
    pv(pgt, pct, 10, [
        "GKKKKKKK", "GGKKKKKK", "GGGKKKKK", "GGGGKKKK",
        "GGGGGKKK", "GGGGGGKK", "GGGGGGGK", "GGGGGGGG",
    ], {"G": 12, "K": 1}, 1, "TR_DIAG_SW")
    pv(pgt, pct, 11, [
        "KKKKKKKG", "KKKKKKGG", "KKKKKGGG", "KKKKGGGG",
        "KKKGGGGG", "KKGGGGGG", "KGGGGGGG", "GGGGGGGG",
    ], {"G": 12, "K": 1}, 1, "TR_DIAG_SE")
    # 12..15: Smooth 45-deg Diagonal Red/White Racing Kerb Curves (strictly 2 colors/row: Red/White + Tarmac 1!)
    pv(pgt, pct, 12, [
        "RRRRRRRR", "RRRRRRRK", "RRRRRRKK", "WWWWWKKK",
        "WWWWKKKK", "WWWKKKKK", "RRKKKKKK", "RKKKKKKK",
    ], {"R": 8, "W": 15, "K": 1}, 1, "TR_KRB_NW")
    pv(pgt, pct, 13, [
        "RRRRRRRR", "KRRRRRRR", "KKRRRRRR", "KKKWWWWW",
        "KKKKWWWW", "KKKKKWWW", "KKKKKKRR", "KKKKKKKR",
    ], {"R": 8, "W": 15, "K": 1}, 1, "TR_KRB_NE")
    pv(pgt, pct, 14, [
        "RKKKKKKK", "RRKKKKKK", "WWWKKKKK", "WWWWKKKK",
        "WWWWWKKK", "RRRRRRKK", "RRRRRRRK", "RRRRRRRR",
    ], {"R": 8, "W": 15, "K": 1}, 1, "TR_KRB_SW")
    pv(pgt, pct, 15, [
        "KKKKKKKR", "KKKKKKRR", "KKKKKWWW", "KKKKWWWW",
        "KKKWWWWW", "KKRRRRRR", "KRRRRRRR", "RRRRRRRR",
    ], {"R": 8, "W": 15, "K": 1}, 1, "TR_KRB_SE")
    # 16: RC Stunt Jump Ramp (Amber/Yellow chevrons on Tarmac 1!)
    pv(pgt, pct, 16, [
        "YYYYYYYY", "KKKKKKKK", "WWWWWWWW", "KKKKKKKK",
        "YYYYYYYY", "KKKKKKKK", "YYYYYYYY", "KKKKKKKK",
    ], {"Y": 11, "W": 15, "K": 1}, 1, "TR_JUMP")
    # 17: RC Track Cone / Pylon on Grass (Red/White cone on Grass 12!)
    pv(pgt, pct, 17, [
        "GGGGGGGG", "GGGRRGGG", "GGWWWWGG", "GGRRRRGG",
        "GGRRRRGG", "GWWWWWWG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 12, "R": 8, "W": 15}, 12, "TR_PYLON")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "RRRRRRRR", "WWWWWWWW", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "R": 8, "W": 15}, 1)

    # 16x16 HW Sprites (8x8 crisp F1/Sprint top-down cars in 4 orientations!):
    #   0: Vertical (N/S)   1: Horizontal (E/W)   2: Diag NE/SW (/)   3: Diag NW/SE (\)
    car_v = [
        "..####..........",
        ".######.........",
        "########........",
        ".##..##.........",
        ".##..##.........",
        "########........",
        ".######.........",
        "..####..........",
    ] + ["." * 16] * 8
    car_h = [
        "..#..#..........",
        ".######.........",
        "########........",
        "###..###........",
        "###..###........",
        "########........",
        ".######.........",
        "..#..#..........",
    ] + ["." * 16] * 8
    car_d1 = [
        "....###.........",
        "...#####........",
        "..###.###.......",
        ".###..###.......",
        "###..###........",
        "###.###.........",
        ".#####..........",
        "..###...........",
    ] + ["." * 16] * 8
    car_d2 = [
        ".###............",
        "#####...........",
        "###.###.........",
        "###..###........",
        ".###..###.......",
        "..###.###.......",
        "...#####........",
        "....###.........",
    ] + ["." * 16] * 8

    car_shad = [
        "................",
        "..####..........",
        ".######.........",
        ".######.........",
        "..####..........",
    ] + ["." * 16] * 11
    sgt = bytearray()
    for sp in (car_v, car_h, car_d1, car_d2, car_shad):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("tr_pgt.bin", pgt), ("tr_pct.bin", pct), ("tr_pgt2.bin", pgt2), ("tr_pct2.bin", pct2), ("tr_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built SUPER SPRINT 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_shared_fonts()
    build_golf_assets()
    build_billiards_assets()
    build_qix_assets()
    build_toprace_assets()
