#!/usr/bin/env python3
"""
PJ06 WAVE 10 — FISHING, MONSTER TAMER, AGE OF SAIL & AUTO-BATTLER ASSET GENERATOR (build/wave10_assets/)
Generates strictly zero-clash (verify_8x8) TMS9918A SCREEN 2 assets for ALL 4 Wave 10 ROMs:
  1) pj06_fishing.rom    (LAKE ANGLER 86 — Cast, Bite & Tension-Reel Fishing Game!)
  2) pj06_tamer.rom      (MONSTER TAMER 86 — Monster Catching & Elemental Battle RPG!)
  3) pj06_trading.rom    (AGE OF SAIL 86 — 5-Port Maritime Trading & Pirate Sim!)
  4) pj06_autobattle.rom (TACTICS CHESS 86 — Auto-Battler w/ Star-Up & Synergies!)
Plus shared font4x8.bin & pre-shifted right-nibble font4x8_r.bin!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave10_assets")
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
# 1) LAKE ANGLER 86 (Fishing Game)
# ============================================================================
def build_fishing_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Blue Sky (Cyan 7 + White 15 subtle cloud)
    pv(pgt, pct, 0, [
        "CCCCCCCC", "CCCCCCCC", "CCWWWCCC", "CWWWWWCC",
        "CCCCCCCC", "CCCCCCCC", "CCCCCCCC", "CCCCCCCC",
    ], {"C": 7, "W": 15}, 7, "FS_SKY")
    # 1: Distant Pine Hill (Dark Green 12 + Cyan 7 sky)
    pv(pgt, pct, 1, [
        "CCCGCCCC", "CCGGGCCC", "CGGGGGCK", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"C": 7, "G": 12, "K": 12}, 7, "FS_HILL")
    # 2: Lakeside Grass Bank (Medium Green 2 + Light Green 3 blades)
    pv(pgt, pct, 2, [
        "GGGGGGGG", "GGLGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGLGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "L": 3}, 2, "FS_BANK")
    # 3: Wooden Pier / Dock Planks (Dark Yellow 10 + Dark Red 6 seams)
    pv(pgt, pct, 3, [
        "YYYYYYYY", "RRRRRRRR", "YYYYYYYY", "YYYYYYYY",
        "RRRRRRRR", "YYYYYYYY", "YYYYYYYY", "RRRRRRRR",
    ], {"Y": 10, "R": 6}, 10, "FS_DOCK")
    # 4: Shallow Lake Water (Light Blue 5 + Cyan 7 gentle shimmer)
    pv(pgt, pct, 4, [
        "BBBBBBBB", "BBCCBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBBCC", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 5, "C": 7}, 5, "FS_SHALLOW")
    # 5: Deep Lake Water (Dark Blue 4 + Light Blue 5 ripple)
    pv(pgt, pct, 5, [
        "DDDDDDDD", "DDDDDDDD", "DDLLDDDD", "DDDDDDDD",
        "DDDDDDDD", "DDDDDDLL", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 4, "L": 5}, 4, "FS_DEEP")
    # 6: Floating Lily Pad (Light Green 3 leaf on Shallow Blue 5!)
    pv(pgt, pct, 6, [
        "BBBBBBBB", "BBGGGGBB", "BGGGGGBB", "BGGG..GB",
        "BGGGGGG.", "BBGGGGBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 5, ".": 5, "G": 3}, 5, "FS_LILY")
    # 7: Underwater Boulder (Gray 14 on Deep Blue 4)
    pv(pgt, pct, 7, [
        "DDDDDDDD", "DDGGGGDD", "DGGGGGGD", "DGGGGGGD",
        "DGGGGGGD", "DDGGGGDD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 4, "G": 14}, 4, "FS_ROCK")
    # 8: Sun Disc in Sky (Bright Yellow 11 on Cyan 7!)
    pv(pgt, pct, 8, [
        "CCCCCCCC", "CCYYYYCC", "CYYYYYYC", "CYYYYYYC",
        "CYYYYYYC", "CCYYYYCC", "CCCCCCCC", "CCCCCCCC",
    ], {"C": 7, "Y": 11}, 7, "FS_SUN")
    # 9: Water Splash Ring (White 15 ripple on Shallow Blue 5!)
    pv(pgt, pct, 9, [
        "BBBBBBBB", "BBWWWWBB", "BWBBBBWB", "WBBBBBBW",
        "BWBBBBWB", "BBWWWWBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 5, "W": 15}, 5, "FS_SPLASH")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "BBBBBBBB", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "B": 5}, 1)

    # 16x16 HW Sprites:
    # 0: Angler w/ Rod on Dock   1: Red/White Bobber Float (6x6)
    # 2: Swimming Fish Shadow (12x6)   3: Exclamation / Splash Burst!
    spr_angler = [
        "..####..........",
        ".######.........",
        "..####.....#....",
        ".######...#.....",
        ".######..#......",
        "..####..#.......",
        "..#..#..........",
        ".##..##.........",
    ] + ["." * 16] * 8
    spr_bob = [
        "..##............",
        ".####...........",
        ".####...........",
        ".####...........",
        "..##............",
    ] + ["." * 16] * 11
    spr_fish = [
        "................",
        "....######....#.",
        "..##########.##.",
        ".##############.",
        "..##########.##.",
        "....######....#.",
    ] + ["." * 16] * 10
    spr_bite = [
        "...##...........",
        "...##...........",
        "...##...........",
        "...##...........",
        "...##...........",
        "................",
        "...##...........",
        "...##...........",
    ] + ["." * 16] * 8

    sgt = bytearray()
    for sp in (spr_angler, spr_bob, spr_fish, spr_bite):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("fs_pgt.bin", pgt), ("fs_pct.bin", pct), ("fs_pgt2.bin", pgt2), ("fs_pct2.bin", pct2), ("fs_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built LAKE ANGLER 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 2) MONSTER TAMER 86 (Monster Catching & Elemental Battle RPG!)
# ============================================================================
def build_tamer_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Path / Arena Floor (White 15 / Light Gray 14 clean dirt path)
    pv(pgt, pct, 0, [
        "GGGGGGGG", "GGGGGGGG", "GGWGGGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGWG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 10, "W": 11}, 10, "TM_PATH")
    # 1: Meadow Grass (Medium Green 2 + Light Green 3)
    pv(pgt, pct, 1, [
        "GGGGGGGG", "GGLGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGLGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "L": 3}, 2, "TM_GRASS")
    # 2: Wild Tall Grass (Encounter Zone! Dark Green 12 + Light Green 3 dense blades!)
    pv(pgt, pct, 2, [
        "DLDLDLDL", "LDLDLDLD", "DDLLDDLL", "DLDLDLDL",
        "LLDDLLDD", "DLDLDLDL", "LDLDLDLD", "DDDDDDDD",
    ], {"D": 12, "L": 3}, 12, "TM_TALL")
    # 3: Pine Tree Border (Dark Green 12 + Dark Red 6 trunk on Green 2 -> 2 colors/row!)
    pv(pgt, pct, 3, [
        "GGGDDGGG", "GGDDDDGG", "GDDDDDDG", "GDDDDDDG",
        "GGDDDDGG", "GGGRRGGG", "GGGRRGGG", "GGGGGGGG",
    ], {"G": 2, "D": 12, "R": 6}, 2, "TM_TREE")
    # 4: Monster Center Red Roof (Red 8 + White 15 cross emblem!)
    pv(pgt, pct, 4, [
        "RRRRRRRR", "RRRWWWRR", "RRRWWWRR", "RWWWWWWR",
        "RWWWWWWR", "RRRWWWRR", "RRRWWWRR", "RRRRRRRR",
    ], {"R": 8, "W": 15}, 8, "TM_HEAL_ROOF")
    # 5: Monster Center Wall + Door (White 15 + Cyan 7 glass door)
    pv(pgt, pct, 5, [
        "WWWWWWWW", "WWWWWWWW", "WWCCCCWW", "WWCCCCWW",
        "WWCCCCWW", "WWCCCCWW", "WWCCCCWW", "WWCCCCWW",
    ], {"W": 15, "C": 7}, 15, "TM_HEAL_WALL")
    # 6: Battle Arena Dark Slate Background (Black 1 + Dark Blue 4 border)
    pv(pgt, pct, 6, ["........"] * 8, {".": 1}, 1, "TM_ARENA_BG")
    # 7: Battle Arena Platform Rim (White 15 / Light Blue 5)
    pv(pgt, pct, 7, [
        "........", "........", "WWWWWWWW", "BBBBBBBB",
        "BBBBBBBB", "........", "........", "........",
    ], {".": 1, "W": 15, "B": 5}, 1, "TM_PLAT")
    # 8..11: Elemental Monster Portrait Body Tiles (solid + eye/highlight variants for 3x3 monsters!)
    # 8: FLAMEFOX (Red 8 + Yellow 11 flame crest)
    pv(pgt, pct, 8, [
        ".Y....Y.", "YY....YY", "RRRRRRRR", "RRWRRWRR",
        "RRRRRRRR", "RRYYYYRR", ".RRRRRR.", "..RRRR..",
    ], {".": 1, "R": 8, "Y": 11, "W": 15}, 1, "TM_M_FIRE")
    # 9: AQUAFIN (Cyan 7 + White 15 eyes/belly -> strictly 2 colors/row!)
    pv(pgt, pct, 9, [
        "...CC...", "..CCCC..", ".CCCCCC.", "CCWCCWCC",
        "CCCCCCCC", "CCWWWWCC", "..CCCC..", ".C....C.",
    ], {".": 1, "C": 7, "W": 15}, 1, "TM_M_WATER")
    # 10: LEAFBUG (Light Green 3 + Dark Green 12 shell + White 15 eyes)
    pv(pgt, pct, 10, [
        "..GGGG..", ".GGGGGG.", "GGWGGWGG", "GGGGGGGG",
        ".DDDDDD.", "DDDDDDDD", ".DD..DD.", "........",
    ], {".": 1, "G": 3, "D": 12, "W": 15}, 1, "TM_M_GRASS")
    # 11: VOLTPUP (Bright Yellow 11 + White 15 spark + Black 1 eyes!)
    pv(pgt, pct, 11, [
        ".Y....Y.", "YY....YY", ".YYYYYY.", "YY.YY.YY",
        "YYYYYYYY", ".WWWWWW.", "..YYYY..", ".Y....Y.",
    ], {".": 1, "Y": 11, "W": 15}, 1, "TM_M_VOLT")
    # 12: HP Bar Filled Green (Light Green 3 on Black 1)
    pv(pgt, pct, 12, [
        "........", "........", "GGGGGGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGGG", "........", "........",
    ], {".": 1, "G": 3}, 1, "TM_HP_F")
    # 13: HP Bar Empty Red/Dark (Dark Red 6 frame on Black 1)
    pv(pgt, pct, 13, [
        "........", "........", "RRRRRRRR", "R......R",
        "R......R", "RRRRRRRR", "........", "........",
    ], {".": 1, "R": 6}, 1, "TM_HP_E")
    # 14: Capture Orb Icon (Red 8 top / White 15 bottom on Black 1!)
    pv(pgt, pct, 14, [
        "..RRRR..", ".RRRRRR.", "RRRRRRRR", "........",
        "WWWWWWWW", ".WWWWWW.", "..WWWW..", "........",
    ], {".": 1, "R": 8, "W": 15}, 1, "TM_ORB")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "RRRRRRRR", "WWWWWWWW", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "R": 8, "W": 15}, 1)

    # 16x16 HW Sprites:
    # 0: Tamer Trainer (8x8)   1: Capture Orb / Elemental Attack Burst (16x16)
    spr_tamer = [
        "..####..........",
        ".######.........",
        "..####..........",
        ".######.........",
        ".######.........",
        "..####..........",
        "..#..#..........",
        ".##..##.........",
    ] + ["." * 16] * 8
    spr_burst = [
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
    for sp in (spr_tamer, spr_burst):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("tm_pgt.bin", pgt), ("tm_pct.bin", pct), ("tm_pgt2.bin", pgt2), ("tm_pct2.bin", pct2), ("tm_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built MONSTER TAMER 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 3) AGE OF SAIL 86 (5-Port Maritime Trading & Pirate Sim!)
# ============================================================================
def build_trading_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Deep Ocean Water (Dark Blue 4 + Light Blue 5 wave crest)
    pv(pgt, pct, 0, [
        "DDDDDDDD", "DDDDDDDD", "DDLLDDDD", "DDDDDDDD",
        "DDDDDDDD", "DDDDDDLL", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 4, "L": 5}, 4, "TRD_SEA")
    # 1: Coastal Shallows (Light Blue 5 + Cyan 7 foam)
    pv(pgt, pct, 1, [
        "BBBBBBBB", "BBCCBBBB", "BBBBBBBB", "BBBBBBBB",
        "BBBBBBCC", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB",
    ], {"B": 5, "C": 7}, 5, "TRD_SHOAL")
    # 2: Island / Continent Landmass (Medium Green 2 + Dark Green 12 hills)
    pv(pgt, pct, 2, [
        "GGGGGGGG", "GGDDGGGG", "GDDDDGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGDDGG", "GGGDDDDG", "GGGGGGGG",
    ], {"G": 2, "D": 12}, 2, "TRD_LAND")
    # 3: Desert / Sandy Coast (Dark Yellow 10 + Yellow 11 dunes)
    pv(pgt, pct, 3, [
        "DDDDDDDD", "DDYDDDDD", "DDDDDDDD", "DDDDDDDD",
        "DDDDDDYD", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 10, "Y": 11}, 10, "TRD_SAND")
    # 4: Trading Port Harbor (White 15 Lighthouse/Castle + Red 8 roof on Blue 4 -> 2 colors/row!)
    pv(pgt, pct, 4, [
        "..RRRR..", ".RRRRRR.", ".WWWWWW.", ".WW..WW.",
        ".WWWWWW.", ".WWWWWW.", "WWWWWWWW", "........",
    ], {".": 4, "R": 8, "W": 15}, 4, "TRD_PORT")
    # 5: Compass Rose Decoration (Yellow 11 + White 15 on Blue 4 -> 2 colors/row!)
    pv(pgt, pct, 5, [
        "...WW...", "...WW...", "..YYYY..", "YYYYYYYY",
        "..YYYY..", "...YY...", "...YY...", "........",
    ], {".": 4, "W": 15, "Y": 11}, 4, "TRD_COMP")
    # 6: Trade Sea Lane Dotted Line (Cyan 7 dot on Deep Blue 4)
    pv(pgt, pct, 6, [
        "DDDDDDDD", "DDDDDDDD", "DDDDDDDD", "DDDCCDDD",
        "DDDCCDDD", "DDDDDDDD", "DDDDDDDD", "DDDDDDDD",
    ], {"D": 4, "C": 7}, 4, "TRD_LANE")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "CCCCCCCC", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "C": 7}, 1)

    # 16x16 HW Sprites:
    # 0: Merchant Tall Ship (10x10)   1: Pirate Galleon (10x10)   2: Cannonball Burst!
    spr_ship = [
        "....#...........",
        "...###..........",
        "..#####.........",
        "..#####.........",
        "....#...........",
        ".########.......",
        "..######........",
        "...####.........",
    ] + ["." * 16] * 8
    spr_pirate = [
        "....##..........",
        "..######........",
        ".##.##.##.......",
        "..######........",
        "....##..........",
        "##########......",
        ".########.......",
        "..######........",
    ] + ["." * 16] * 8
    spr_boom = [
        "..#..#..........",
        ".######.........",
        "########........",
        ".######.........",
        "..#..#..........",
    ] + ["." * 16] * 11

    sgt = bytearray()
    for sp in (spr_ship, spr_pirate, spr_boom):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("trd_pgt.bin", pgt), ("trd_pct.bin", pct), ("trd_pgt2.bin", pgt2), ("trd_pct2.bin", pct2), ("trd_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built AGE OF SAIL 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


# ============================================================================
# 4) TACTICS CHESS 86 (Auto-Battler / Auto Chess!)
# ============================================================================
def build_autobattle_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Arena Outer Stone Floor (Dark Blue 4 + Black 1 mortar)
    pv(pgt, pct, 0, [
        "KKKKKKKK", "KBBBBBBK", "KBBBBBBK", "KBBBBBBK",
        "KBBBBBBK", "KBBBBBBK", "KBBBBBBK", "KKKKKKKK",
    ], {"K": 1, "B": 4}, 4, "AB_OUTER")
    # 1: Golden Arena Pillar Border (Dark Yellow 10 + Yellow 11 trim)
    pv(pgt, pct, 1, [
        "YYYYYYYY", "YDDDDDDY", "YDYYYYDY", "YDYDDYDY",
        "YDYDDYDY", "YDYYYYDY", "YDDDDDDY", "YYYYYYYY",
    ], {"Y": 11, "D": 10}, 10, "AB_WALL")
    # 2: Board Light Square (Dark Green 12 + Medium Green 2 subtle)
    pv(pgt, pct, 2, [
        "GGGGGGGG", "GGGGGGGG", "GGDGGGGG", "GGGGGGGG",
        "GGGGGGGG", "GGGGGGDG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 2, "D": 12}, 2, "AB_SQ_L")
    # 3: Board Dark Square (Dark Green 12 + Black 1 subtle frame)
    pv(pgt, pct, 3, [
        "DDDDDDDD", "DKKKKKKD", "DKDDDDKD", "DKDDDDKD",
        "DKDDDDKD", "DKDDDDKD", "DKKKKKKD", "DDDDDDDD",
    ], {"D": 12, "K": 1}, 12, "AB_SQ_D")
    # 4: Blue 1-Star Knight (Light Blue 5 + White 15 shield on Dark Green 12)
    pv(pgt, pct, 4, [
        "..WWWW..", ".WWWWWW.", ".BBBBBB.", "BBBBBBBB",
        "BBBBBBBB", ".BBBBBB.", ".BB..BB.", "........",
    ], {".": 12, "W": 15, "B": 5}, 12, "AB_KNIGHT1")
    # 5: Blue 1-Star Archer (Cyan 7 + White 15 bow on Dark Green 12)
    pv(pgt, pct, 5, [
        "..CCCC..", ".CCCCCC.", "..WWWW..", ".WWWWWW.",
        "..CCCC..", ".CCCCCC.", ".CC..CC.", "........",
    ], {".": 12, "C": 7, "W": 15}, 12, "AB_ARCHER1")
    # 6: Blue 1-Star Mage (Magenta 13 + Yellow 11 hat/staff on Dark Green 12)
    pv(pgt, pct, 6, [
        "...YY...", "..YYYY..", ".MMMMMM.", "MMMMMMMM",
        ".MMMMMM.", ".YYYYYY.", ".MM..MM.", "........",
    ], {".": 12, "Y": 11, "M": 13}, 12, "AB_MAGE1")
    # 7: 2-STAR GOLD UPGRADED HERO!! (Bright Yellow 11 + White 15 crown on Dark Green 12!)
    pv(pgt, pct, 7, [
        ".W.WW.W.", "WWWWWWWW", ".YYYYYY.", "YYYYYYYY",
        "YYYYYYYY", ".WWWWWW.", ".YY..YY.", "........",
    ], {".": 12, "W": 15, "Y": 11}, 12, "AB_STAR2")
    # 8: Enemy Red Orc Warrior (Bright Red 8 + Black 1 axe/helm on Dark Green 12)
    pv(pgt, pct, 8, [
        "..KKKK..", ".RRRRRR.", "RRRRRRRR", "RKKRRKKR",
        "RRRRRRRR", ".RRRRRR.", ".RR..RR.", "........",
    ], {".": 12, "R": 8, "K": 1}, 12, "AB_ORC")
    # 9: Enemy Red Goblin Ranger (Dark Red 6 + Yellow 11 eyes on Dark Green 12)
    pv(pgt, pct, 9, [
        ".R....R.", ".RRRRRR.", "RYYRRYYR", ".RRRRRR.",
        "..RRRR..", ".RRRRRR.", ".RR..RR.", "........",
    ], {".": 12, "R": 6, "Y": 11}, 12, "AB_GOB")
    # 10: Enemy Dragon Boss (Bright Red 8 + Yellow 11 horns/flame on Dark Green 12!)
    pv(pgt, pct, 10, [
        "YY....YY", "RRRRRRRR", "RYYRRYYR", "RRRRRRRR",
        "RRRRRRRR", ".YYYYYY.", "RR....RR", "........",
    ], {".": 12, "R": 8, "Y": 11}, 12, "AB_BOSS")
    # 11: Hit Explosion Spark (White 15 / Red 8 burst on Dark Green 12)
    pv(pgt, pct, 11, [
        ".W....W.", "..WWWW..", ".RRRRRR.", "WWWWWWWW",
        ".RRRRRR.", "..WWWW..", ".W....W.", "........",
    ], {".": 12, "W": 15, "R": 8}, 12, "AB_HIT")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "MMMMMMMM", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "M": 13}, 1)

    # 16x16 HW Sprites:
    # 0: Placement Cursor Frame (16x16)   1: Flying Arrow / Fireball Shot (8x8)
    spr_cur = [
        "####........####",
        "#..............#",
        "#..............#",
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
        "#..............#",
        "#..............#",
        "####........####",
    ]
    spr_proj = [
        "..##............",
        ".####...........",
        "######..........",
        ".####...........",
        "..##............",
    ] + ["." * 16] * 11

    sgt = bytearray()
    for sp in (spr_cur, spr_proj):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("ab_pgt.bin", pgt), ("ab_pct.bin", pct), ("ab_pgt2.bin", pgt2), ("ab_pct2.bin", pct2), ("ab_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built TACTICS CHESS 86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_shared_fonts()
    build_fishing_assets()
    build_tamer_assets()
    build_trading_assets()
    build_autobattle_assets()
