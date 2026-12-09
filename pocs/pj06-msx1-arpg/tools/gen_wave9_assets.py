#!/usr/bin/env python3
"""
PJ06 WAVE 9 — RHYTHM, BEAT 'EM UP, FARM SIM & RTS QUARTET ASSET GENERATOR (build/wave9_assets/)
Generates strictly zero-clash (verify_8x8) TMS9918A SCREEN 2 assets for ALL 4 Wave 9 ROMs:
  1) pj06_rhythm.rom   (BEAT MASTER 86 — 4-Lane PSG Chiptune Rhythm Game!)
  2) pj06_beatemup.rom (STREET BRAWLER 86 — 2.5D Belt-Scroll Beat 'Em Up!)
  3) pj06_farm.rom     (HARVEST PIXEL 86 — Farming & Slow-Life Sim!)
  4) pj06_rts.rom      (DUNE COMMAND 86 — Real-Time Strategy Skirmish!)
Plus shared font4x8.bin & pre-shifted right-nibble font4x8_r.bin!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave9_assets")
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


# ============================================================================
# 1) BEAT MASTER 86 (4-Lane PSG Rhythm Game)
# ============================================================================
def build_rhythm_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Stage Background (Black 1 w/ subtle Dark Blue 4 EQ dot)
    pv(pgt, pct, 0, [
        "........", "........", "........", "...B....",
        "........", "........", "........", "........",
    ], {".": 1, "B": 4}, 1, "RH_BG")
    # 1: Lane Rail Left Edge (Cyan 7 vertical neon rail on Black 1)
    pv(pgt, pct, 1, ["C......."] * 8, {".": 1, "C": 7}, 1, "RH_RAIL_L")
    # 2: Lane Rail Right Edge (Cyan 7 right neon rail on Black 1)
    pv(pgt, pct, 2, [".......C"] * 8, {".": 1, "C": 7}, 1, "RH_RAIL_R")
    # 3: Lane Interior Beat Grid (Dark Blue 4 beat bar line on row 0)
    pv(pgt, pct, 3, [
        "BBBBBBBB", "........", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "B": 4}, 1, "RH_LANE")
    # 4: Judge Line Target Receptor (Crisp White 15 / Gold 11 receptor bar!)
    pv(pgt, pct, 4, [
        "WWWWWWWW", "W......W", "YYYYYYYY", "YYYYYYYY",
        "YYYYYYYY", "W......W", "WWWWWWWW", "........",
    ], {".": 1, "W": 15, "Y": 11}, 1, "RH_JUDGE")
    # 5: Lit Hit Flash Receptor (Bright Cyan 7 / White 15 flash!)
    pv(pgt, pct, 5, [
        "WWWWWWWW", "CCCCCCCC", "WWWWWWWW", "WWWWWWWW",
        "WWWWWWWW", "CCCCCCCC", "WWWWWWWW", "........",
    ], {".": 1, "W": 15, "C": 7}, 1, "RH_HIT")
    # 6: EQ Visualizer Bar Low (Light Green 3)
    pv(pgt, pct, 6, [
        "........", "........", ".GGGGGG.", ".GGGGGG.",
        ".GGGGGG.", ".GGGGGG.", ".GGGGGG.", "........",
    ], {".": 1, "G": 3}, 1, "RH_EQ1")
    # 7: EQ Visualizer Bar Mid (Yellow 11)
    pv(pgt, pct, 7, [
        "........", ".YYYYYY.", ".YYYYYY.", ".YYYYYY.",
        ".YYYYYY.", ".YYYYYY.", ".YYYYYY.", "........",
    ], {".": 1, "Y": 11}, 1, "RH_EQ2")
    # 8: EQ Visualizer Bar Peak (Red 8)
    pv(pgt, pct, 8, [
        ".RRRRRR.", ".RRRRRR.", ".RRRRRR.", ".RRRRRR.",
        ".RRRRRR.", ".RRRRRR.", ".RRRRRR.", "........",
    ], {".": 1, "R": 8}, 1, "RH_EQ3")
    # 9..12: 4 Colored Lane Arrows on Receptor Header (L=Mag 13, D=Cyn 7, U=Grn 3, R=Red 8)
    pv(pgt, pct, 9, [
        "........", "...CC...", "..CCC...", ".CCCCCC.",
        ".CCCCCC.", "..CCC...", "...CC...", "........",
    ], {".": 1, "C": 13}, 1, "RH_ARR_L")
    pv(pgt, pct, 10, [
        "........", "...CC...", "...CC...", ".CCCCCC.",
        "..CCCC..", "...CC...", "........", "........",
    ], {".": 1, "C": 7}, 1, "RH_ARR_D")
    pv(pgt, pct, 11, [
        "........", "...CC...", "..CCCC..", ".CCCCCC.",
        "...CC...", "...CC...", "........", "........",
    ], {".": 1, "C": 3}, 1, "RH_ARR_U")
    pv(pgt, pct, 12, [
        "........", "...CC...", "...CCC..", ".CCCCCC.",
        ".CCCCCC.", "...CCC..", "...CC...", "........",
    ], {".": 1, "C": 8}, 1, "RH_ARR_R")
    # 13..16: Falling Note BG Blocks for 4 Lanes (ZERO sprite limit — infinite chords!!)
    note_cols = [(13, 13, "RH_N_L"), (14, 7, "RH_N_D"), (15, 3, "RH_N_U"), (16, 8, "RH_N_R")]
    for tid, col, nm in note_cols:
        pv(pgt, pct, tid, [
            "........", ".WWWWWW.", "CCCCCCCC", "CCCCCCCC",
            "CCCCCCCC", "CCCCCCCC", ".WWWWWW.", "........",
        ], {".": 1, "W": 15, "C": col}, 1, nm)
    # 17: Side Neon Pillar (Magenta 13 / Dark Blue 4)
    pv(pgt, pct, 17, [
        "BBMMMMBB", "BB....BB", "BBMMMMBB", "BB....BB",
        "BBMMMMBB", "BB....BB", "BBMMMMBB", "BB....BB",
    ], {".": 1, "B": 4, "M": 13}, 1, "RH_PILLAR")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "MMMMMMMM", "CCCCCCCC", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "M": 13, "C": 7}, 1)

    # 16x16 HW Sprites: 4 crisp smooth-falling glowing note bars (1 per lane -> max_spr/line <= 4!)
    spr_note = [
        "................",
        ".##############.",
        "################",
        "##............##",
        "################",
        ".##############.",
    ] + ["." * 16] * 10
    spr_spark = [
        ".......##.......",
        "..##...##...##..",
        "...##..##..##...",
        "....########....",
        "################",
        "....########....",
        "...##..##..##...",
        "..##...##...##..",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_note, spr_spark):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("rh_pgt.bin", pgt), ("rh_pct.bin", pct), ("rh_pgt2.bin", pgt2), ("rh_pct2.bin", pct2), ("rh_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built BEAT MASTER 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 2) STREET BRAWLER 86 (2.5D Belt-Scroll Beat 'Em Up!)
# ============================================================================
def build_beatemup_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Night Sky (Black 1 + subtle star)
    pv(pgt, pct, 0, [
        "........", "........", "......W.", "........",
        "........", "........", "........", "........",
    ], {".": 1, "W": 14}, 1, "BM_SKY")
    # 1: Red Brick Alley Wall (Dark Red 6 + Black mortar)
    pv(pgt, pct, 1, [
        "KKKKKKKK", "RRRRKRRR", "RRRRKRRR", "RRRRKRRR",
        "KKKKKKKK", "RRKRRRRR", "RRKRRRRR", "RRKRRRRR",
    ], {"K": 1, "R": 6}, 6, "BM_BRICK")
    # 2: Lit City Window (Yellow 11 + Dark Red 6 frame)
    pv(pgt, pct, 2, [
        "RRRRRRRR", "RYYYYYYR", "RYYRYYYR", "RYYYYYYR",
        "RRRRRRRR", "RYYRYYYR", "RYYYYYYR", "RRRRRRRR",
    ], {"R": 6, "Y": 11}, 6, "BM_WIN")
    # 3: Neon Bar Sign (Cyan 7 + Magenta 13 rows on Black 1 -> 2 colors/row!)
    pv(pgt, pct, 3, [
        "CCCCCCCC", "C......C", "M.MMMM.M", "M.M..M.M",
        "M.MMMM.M", "C......C", "CCCCCCCC", "........",
    ], {".": 1, "C": 7, "M": 13}, 1, "BM_NEON")
    # 4: Alley Shutter Door (Gray 14 + Black 1 slats)
    pv(pgt, pct, 4, [
        "GGGGGGGG", "KKKKKKKK", "GGGGGGGG", "KKKKKKKK",
        "GGGGGGGG", "KKKKKKKK", "GGGGGGGG", "KKKKKKKK",
    ], {"G": 14, "K": 1}, 1, "BM_DOOR")
    # 5: Sidewalk Curb Edge (Gray 14 top + White 15 highlight + Black 1 drop!)
    pv(pgt, pct, 5, [
        "WWWWWWWW", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGGG", "KKKKKKKK", "KKKKKKKK",
    ], {"W": 15, "G": 14, "K": 1}, 14, "BM_CURB")
    # 6: Walkable Asphalt Belt Floor (Black 1 + Dark Blue 4 street grain)
    pv(pgt, pct, 6, [
        "KKKKKKKK", "KKKKKKKK", "KKBKKKKK", "KKKKKKKK",
        "KKKKKKKK", "KKKKKKBK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "B": 4}, 1, "BM_ROAD")
    # 7: Street Center Dashed Yellow Line (Yellow 11 on Black 1)
    pv(pgt, pct, 7, [
        "KKKKKKKK", "KKKKKKKK", "KKKKKKKK", "KKYYYYKK",
        "KKYYYYKK", "KKKKKKKK", "KKKKKKKK", "KKKKKKKK",
    ], {"K": 1, "Y": 11}, 1, "BM_DASH")
    # 8: Sidewalk Tile (Light Gray 14 + Dark Blue 4 seam)
    pv(pgt, pct, 8, [
        "BBBBBBBB", "GGGGGGGB", "GGGGGGGB", "GGGGGGGB",
        "GGGGGGGB", "GGGGGGGB", "GGGGGGGB", "GGGGGGGB",
    ], {"G": 14, "B": 4}, 14, "BM_WALK")
    # 9: Street Trash Barrel (Cyan 7 + Dark Blue 4 stripes on Black 1)
    pv(pgt, pct, 9, [
        ".CCCCCC.", "CCCCCCCC", ".BBBBBB.", ".CCCCCC.",
        ".BBBBBB.", ".CCCCCC.", ".BBBBBB.", "........",
    ], {".": 1, "C": 7, "B": 4}, 1, "BM_BARREL")
    # 10: Roast Chicken Health Pickup on Street (Yellow 11 / Dark Red 6 / White bone rows -> 2 colors/row!)
    pv(pgt, pct, 10, [
        "........", "..RRRRR.", ".RRRRRRR", ".YYYYYYY",
        "..YYYYY.", ".WW.....", ".WW.....", "........",
    ], {".": 1, "R": 6, "Y": 11, "W": 15}, 1, "BM_MEAT")
    # 11: "GO ->" Neon Arrow Sign (Light Green 3 on Black 1)
    pv(pgt, pct, 11, [
        "........", "....GG..", ".....GG.", ".GGGGGGG",
        ".GGGGGGG", ".....GG.", "....GG..", "........",
    ], {".": 1, "G": 3}, 1, "BM_GO")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "RRRRRRRR", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "R": 8}, 1)

    # 16x16 HW Sprites (4 distinct poses + ground shadow!):
    # 0: Fighter Idle/Walk   1: Fighter Punch/Uppercut   2: Fighter Flying Jump Kick
    # 3: Thug/Boss Stance    4: Ground Shadow / Knocked Down!
    spr_idle = [
        ".....######.....",
        ".....######.....",
        "......####......",
        "....########....",
        "...##########...",
        "...##.####.##...",
        "....########....",
        ".....######.....",
        ".....######.....",
        "....###..###....",
        "....##....##....",
        "....##....##....",
        "...###....###...",
        "...###....###...",
        "................",
        "................",
    ]
    spr_punch = [
        ".....######.....",
        ".....######.....",
        "......####......",
        "....############",
        "...#############",
        "...##.####......",
        "....########....",
        ".....######.....",
        ".....######.....",
        "....###..###....",
        "...###....###...",
        "...##......##...",
        "..###......###..",
        "..###......###..",
        "................",
        "................",
    ]
    spr_kick = [
        "....######......",
        "....######......",
        ".....####.......",
        "...########.....",
        "..##########....",
        "...########.....",
        "....##########..",
        ".....###########",
        "....####...#####",
        "...###..........",
        "..###...........",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_thug = [
        "....########....",
        "....########....",
        ".....######.....",
        "...##########...",
        "..############..",
        "..###.####.###..",
        "...##########...",
        "....########....",
        "....########....",
        "...####..####...",
        "...###....###...",
        "...###....###...",
        "..####....####..",
        "..####....####..",
        "................",
        "................",
    ]
    spr_shad = [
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
        "................",
        "....########....",
        "..############..",
        "....########....",
        "................",
        "................",
    ]

    sgt = bytearray()
    for sp in (spr_idle, spr_punch, spr_kick, spr_thug, spr_shad):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("bm_pgt.bin", pgt), ("bm_pct.bin", pct), ("bm_pgt2.bin", pgt2), ("bm_pct2.bin", pct2), ("bm_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built STREET BRAWLER 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 3) HARVEST PIXEL 86 (Farming & Slow-Life Sim!)
# ============================================================================
def build_farm_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Meadow Grass (Medium Green 2 + Light Green 3 blades)
    pv(pgt, pct, 0, [
        "GGGGGGGG", "GGLGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGLGG", "GGGGGGGG", "GGGLGGGG", "GGGGGGGG",
    ], {"G": 2, "L": 3}, 2, "FM_GRASS")
    # 1: Wooden Fence Post (Dark Yellow 10 + Dark Red 6 shadow on Grass 2)
    pv(pgt, pct, 1, [
        "GGYYYYGG", "GGYYYYGG", "YYYYYYYY", "GGYYYYGG",
        "GGYYYYGG", "YYYYYYYY", "GGRRRRGG", "GGGGGGGG",
    ], {"G": 2, "Y": 10, "R": 6}, 2, "FM_FENCE")
    # 2: Dry Untilled Soil (Dark Yellow 10 + Dark Red 6 pebbles)
    pv(pgt, pct, 2, [
        "YYYYYYYY", "YYRYYYYY", "YYYYYYYY", "YYYYYYRY",
        "YYYYYYYY", "YRRYYYYY", "YYYYYYYY", "YYYYRYYY",
    ], {"Y": 10, "R": 6}, 10, "FM_DIRT")
    # 3: Tilled Dry Furrow (Dark Red 6 furrows + Dark Yellow 10 ridges)
    pv(pgt, pct, 3, [
        "YYYYYYYY", "RRRRRRRR", "YYYYYYYY", "RRRRRRRR",
        "YYYYYYYY", "RRRRRRRR", "YYYYYYYY", "RRRRRRRR",
    ], {"Y": 10, "R": 6}, 10, "FM_TILL")
    # 4: Watered Rich Soil (Dark Red 6 + Black 1 wet sheen!)
    pv(pgt, pct, 4, [
        "RRRRRRRR", "KKKKKKKK", "RRRRRRRR", "KKKKKKKK",
        "RRRRRRRR", "KKKKKKKK", "RRRRRRRR", "KKKKKKKK",
    ], {"R": 6, "K": 1}, 6, "FM_WET")
    # 5: Planted Seeds (White 15 / Yellow 11 dots on tilled soil 6)
    pv(pgt, pct, 5, [
        "RRRRRRRR", "RYYRRYYR", "RRRRRRRR", "RRRRRRRR",
        "RYYRRYYR", "RRRRRRRR", "RRYYYYRR", "RRRRRRRR",
    ], {"R": 6, "Y": 11}, 6, "FM_SEED")
    # 6: Growing Sprout Stage 1 (Light Green 3 shoots on soil 6)
    pv(pgt, pct, 6, [
        "RRRRRRRR", "RRGGRGGR", "RGGGRGGR", "RRRGRRRR",
        "RRRGRRRR", "RRRRRRRR", "RRRRRRRR", "RRRRRRRR",
    ], {"R": 6, "G": 3}, 6, "FM_SPROUT")
    # 7: Mid-Growth Leafy Bush Stage 2 (Green 3 / Dark Green 12 on soil 6)
    pv(pgt, pct, 7, [
        "RRGGGGGR", "RGGGGGGR", "RGGGGGGR", "RDDDDDDR",
        "RRDDDDRR", "RRRDRRRR", "RRRRRRRR", "RRRRRRRR",
    ], {"R": 6, "G": 3, "D": 12}, 6, "FM_BUSH")
    # 8: RIPE TURNIP! (Crisp White 15 bulb + Green 3 leaves on soil 6)
    pv(pgt, pct, 8, [
        "RRGGGGRR", "RGGGGGGR", "RRWWWWWR", "RWWWWWWR",
        "RWWWWWWR", "RRWWWWWR", "RRRWWWRR", "RRRRRRRR",
    ], {"R": 6, "G": 3, "W": 15}, 6, "FM_TURNIP")
    # 9: RIPE GOLDEN CORN! (Bright Yellow 11 cob + Green 3 husk on soil 6)
    pv(pgt, pct, 9, [
        "RRGGGGRR", "RRYYYYRR", "RYYYYYYR", "RYYYYYYR",
        "RRYYYYRR", "RGGGGGGR", "RRGGGGRR", "RRRRRRRR",
    ], {"R": 6, "G": 3, "Y": 11}, 6, "FM_CORN")
    # 10: RIPE RUBY STRAWBERRY! (Bright Red 8 berries + Green 3 crown on soil 6)
    pv(pgt, pct, 10, [
        "RRGGGGRR", "RGGGGGGR", "RRBBBBBR", "RBBBBBB.",
        "RBBBBBB.", "RRBBBBBR", "RRRBBBRR", "RRRRRRRR",
    ], {"R": 6, ".": 6, "G": 3, "B": 8}, 6, "FM_BERRY")
    # 11: Water Well / Pond (Cyan 7 ripples on Light Blue 5)
    pv(pgt, pct, 11, [
        "BBBBBBBB", "BBCCBBBB", "BBBBBBBB", "BBBBCCBB",
        "BBBBBBBB", "CCBBBBBB", "BBBBBBBB", "BBBBBBCC",
    ], {"B": 5, "C": 7}, 5, "FM_WATER")
    # 12: Shipping Bin (Wooden crate: Yellow 11 + Dark Red 6 slats)
    pv(pgt, pct, 12, [
        "YYYYYYYY", "YRRRRRRY", "YYYYYYYY", "YRRRRRRY",
        "YRRYYRRY", "YRRRRRRY", "YYYYYYYY", "RRRRRRRR",
    ], {"Y": 11, "R": 6}, 6, "FM_BIN")
    # 13: Farmhouse Red Roof (Bright Red 8 + White 15 trim)
    pv(pgt, pct, 13, [
        "RRRRRRRR", "RRRRRRRR", "WWWWWWWW", "RRRRRRRR",
        "RRRRRRRR", "RRRRRRRR", "WWWWWWWW", "RRRRRRRR",
    ], {"R": 8, "W": 15}, 8, "FM_ROOF")
    # 14: Farmhouse Wall + Door (White 15 wall + Dark Red 6 door)
    pv(pgt, pct, 14, [
        "WWWWWWWW", "WWWWWWWW", "WWRRRRWW", "WWRRRRWW",
        "WWRRRRWW", "WWRRRRWW", "WWRRRRWW", "WWRRRRWW",
    ], {"W": 15, "R": 6}, 15, "FM_HOUSE")
    # 15: Seed Shop Stall Sign (Cyan 7 awning + White 15)
    pv(pgt, pct, 15, [
        "CCWWCCWW", "CCWWCCWW", "CCWWCCWW", "WWWWWWWW",
        "W......W", "W.WWWW.W", "W......W", "WWWWWWWW",
    ], {"C": 7, "W": 15, ".": 4}, 4, "FM_SHOP")
    # 16: Pine Tree (Dark Green 12 + Light Green 3 on Grass 2)
    pv(pgt, pct, 16, [
        "GGGDDGGG", "GGDDDDGG", "GDDDDDDG", "GDDDDDDG",
        "GGDDDDGG", "GGGRRGGG", "GGGRRGGG", "GGGGGGGG",
    ], {"G": 2, "D": 12, "R": 6}, 2, "FM_TREE")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "LLLLLLLL", "YYYYYYYY", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "L": 3, "Y": 11}, 1)

    # 16x16 HW Sprites:
    # 0: Straw-Hat Farmer (8x8 crisp)   1: Target Tile Selector Frame (8x8)   2: Rain Drop!
    spr_farmer = [
        ".######.........",
        "########........",
        "..####..........",
        ".######.........",
        ".######.........",
        "..####..........",
        "..#..#..........",
        ".##..##.........",
    ] + ["." * 16] * 8
    spr_cursor = [
        "###..###........",
        "#......#........",
        "#......#........",
        "........",
        "........",
        "#......#........",
        "#......#........",
        "###..###........",
    ]
    spr_cursor = [r.ljust(16, ".") for r in spr_cursor] + ["." * 16] * 8
    spr_rain = [
        "..#.......#.....",
        ".#.......#......",
        "................",
        ".....#.......#..",
        "....#.......#...",
        "................",
        ".#.......#......",
        "#.......#.......",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_farmer, spr_cursor, spr_rain):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("fm_pgt.bin", pgt), ("fm_pct.bin", pct), ("fm_pgt2.bin", pgt2), ("fm_pct2.bin", pct2), ("fm_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built HARVEST PIXEL 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 4) DUNE COMMAND 86 (Real-Time Strategy Skirmish!)
# ============================================================================
def build_rts_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Desert Sand Dune (Dark Yellow 10 + Yellow 11 wind ripple)
    pv(pgt, pct, 0, [
        "DDDDDDDD", "DDYDDDDD", "DDDDDDDD", "DDDDDDDD",
        "DDDDDDYD", "DDDDDDDD", "DDDYDDDD", "DDDDDDDD",
    ], {"D": 10, "Y": 11}, 10, "RT_SAND")
    # 1: Rocky Mesa Ridge Obstacle (Dark Red 6 + Black 1 crag)
    pv(pgt, pct, 1, [
        "RRRRRRRR", "RKKRRKKR", "RKKKKKKR", "RRRRRRRR",
        "RRKKRRKR", "RKKKKKKR", "RRRRRRRR", "KKKKKKKK",
    ], {"R": 6, "K": 1}, 6, "RT_ROCK")
    # 2: Spice / Crystal Mineral Field (Cyan 7 crystal clusters on Sand 10!)
    pv(pgt, pct, 2, [
        "DDDDDDDD", "DDCCDDDD", "DCCCCDDD", "DDCCDDCD",
        "DDDDDCCD", "DDCCDDDD", "DCCCCDDD", "DDDDDDDD",
    ], {"D": 10, "C": 7}, 10, "RT_SPICE")
    # 3: Player Blue Command HQ (Light Blue 5 + White 15 star emblem!)
    pv(pgt, pct, 3, [
        "WWWWWWWW", "WBBBBBBW", "WBBWWBBW", "WBWWWWBW",
        "WBBWWBBW", "WBBBBBBW", "WBBBBBBW", "WWWWWWWW",
    ], {"W": 15, "B": 5}, 5, "RT_PHQ")
    # 4: Enemy Red Command HQ (Bright Red 8 + Yellow 11 skull/diamond!)
    pv(pgt, pct, 4, [
        "YYYYYYYY", "YRRRRRRY", "YRRYYRRY", "YRYYYYRY",
        "YRRYYRRY", "YRRRRRRY", "YRRRRRRY", "YYYYYYYY",
    ], {"Y": 11, "R": 8}, 8, "RT_EHQ")
    # 5: Player Blue Crystal Harvester (Cyan 7 + Dark Blue 4 treads on Sand 10 -> 2 colors/row!)
    pv(pgt, pct, 5, [
        "DBBBBBBD", "DCCCCCC.", "DCCCCCC.", "DCCCCCC.",
        "DCCCCCC.", "DBBBBBBD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 10, ".": 10, "C": 7, "B": 4}, 10, "RT_PHARV")
    # 6: Player Blue Light Tank (Light Blue 5 hull + White 15 turret row -> 2 colors/row!)
    pv(pgt, pct, 6, [
        "DDDDDDDD", "DBBBBBBD", "DDWWWWWW", "DDWWWWWW",
        "DBBBBBBD", "DBBBBBBD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 10, "B": 5, "W": 15}, 10, "RT_PTANK")
    # 7: Player Blue Heavy Mech (Dark Blue 4 + Cyan 7 armor on Sand 10!)
    pv(pgt, pct, 7, [
        "DDCCCCDD", "DCCCCCC.", "DBBBBBBD", "DBBBBBBD",
        "DCCCCCC.", "DBB..BBD", "DBB..BBD", "DDDDDDDD",
    ], {"D": 10, ".": 10, "C": 7, "B": 4}, 10, "RT_PMECH")
    # 8: Enemy Red Raider Tank (Bright Red 8 hull + Black 1 barrel row -> 2 colors/row!)
    pv(pgt, pct, 8, [
        "DDDDDDDD", "DRRRRRRD", "KKKKKKDD", "KKKKKKDD",
        "DRRRRRRD", "DRRRRRRD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 10, "R": 8, "K": 1}, 10, "RT_ETANK")
    # 9: Enemy Red Heavy Siege Tank (Dark Red 6 + Bright Red 8 on Sand 10!)
    pv(pgt, pct, 9, [
        "DDRRRRDD", "DRRRRRRD", "DKKKKKKD", "DKKKKKKD",
        "DRRRRRRD", "DKK..KKD", "DKK..KKD", "DDDDDDDD",
    ], {"D": 10, ".": 10, "R": 8, "K": 1}, 10, "RT_EMECH")
    # 10: Laser / Shell Explosion Flash (White 15 / Red 8 burst on Sand 10!)
    pv(pgt, pct, 10, [
        "DDWDDWDD", "DWWWWWW.", "DRRRRRRD", "DWWWWWW.",
        "DRRRRRRD", "DWWWWWW.", "DDWDDWDD", "DDDDDDDD",
    ], {"D": 10, ".": 10, "W": 15, "R": 8}, 10, "RT_BOOM")
    # 11: Rally Flag Marker (Light Green 3 flag on Sand 10!)
    pv(pgt, pct, 11, [
        "DDGGGGGD", "DDGGGGGD", "DDGGGGDD", "DDGDDDDD",
        "DDGDDDDD", "DDGDDDDD", "DGGGDDDD", "DDDDDDDD",
    ], {"D": 10, "G": 3}, 10, "RT_FLAG")
    # 12: Defense Turret (White 15 / Dark Blue 4 bunker on Sand 10 -> 2 colors/row!)
    pv(pgt, pct, 12, [
        "DDWWWWDD", "DWWWWWWD", "DBBBBBBD", "DWWWWWWD",
        "DBBBBBBD", "DWWWWWWD", "DDWWWWDD", "DDDDDDDD",
    ], {"D": 10, "W": 15, "B": 4}, 10, "RT_TURRET")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "BBBBBBBB", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "B": 5}, 1)

    # 16x16 HW Sprites:
    # 0: Commander Reticle Cursor (8x8)   1: Rally Waypoint Beacon   2: Laser Tracer Shot!
    spr_cur = [
        "###..###........",
        "#......#........",
        "#..##..#........",
        "...##...........",
        "...##...........",
        "#..##..#........",
        "#......#........",
        "###..###........",
    ] + ["." * 16] * 8
    spr_bcn = [
        "...##...........",
        "..####..........",
        ".##..##.........",
        "##....##........",
        ".##..##.........",
        "..####..........",
        "...##...........",
        "................",
    ] + ["." * 16] * 8
    spr_shot = [
        "................",
        "................",
        "..####..........",
        "..####..........",
        "................",
    ] + ["." * 16] * 11

    sgt = bytearray()
    for sp in (spr_cur, spr_bcn, spr_shot):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("rt_pgt.bin", pgt), ("rt_pct.bin", pct), ("rt_pgt2.bin", pgt2), ("rt_pct2.bin", pct2), ("rt_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built DUNE COMMAND 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_shared_fonts()
    build_rhythm_assets()
    build_beatemup_assets()
    build_farm_assets()
    build_rts_assets()
