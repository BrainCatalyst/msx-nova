#!/usr/bin/env python3
"""
PJ06 WAVE 7 — MODERN CORE QUARTET ASSET GENERATOR (build/wave7_assets/)
Generates strictly zero-clash (verify_8x8) TMS9918A SCREEN 2 assets for ALL 4 Wave 7 ROMs:
  1) pj06_hackslash.rom  (CRYPT DIABLO: IRON LOOT — Diablo-style Hack & Slash ARPG)
  2) pj06_vampsurv.rom   (HORDE SURVIVOR 86 — BG-Horde Vampire Survivors!)
  3) pj06_minecraft2d.rom (CRAFTWORLD 2D — 2D Terraria/Minecraft Sandbox!)
  4) pj06_towerdef.rom   (BASTION TD-86 — Winding-Path Tower Defense!)
Plus shared font4x8.bin & pre-shifted right-nibble font4x8_r.bin for locked 60.0 FPS HUDs!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave7_assets")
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


def build_hackslash_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Gauntlet Flagstone Floor (dark slate w/ subtle mortar corner)
    pv(pgt, pct, 0, [
        "........", ".G......", "........", "........",
        "........", ".....G..", "........", "........",
    ], {".": 1, "G": 14}, 1, "HS_FLR")
    # 1: Chiseled Gauntlet Stone Wall
    pv(pgt, pct, 1, [
        "KKKKKKKK", "GGGKGKGG", "GGGKGKGG", "KKKKKKKK",
        "KGKGGKGG", "KGKGGKGG", "KKKKKKKK", "GGGKGKGG",
    ], {"K": 1, "G": 14}, 1, "HS_WALL")
    # 2: Mossy / Cracked Dungeon Wall Accent
    pv(pgt, pct, 2, [
        "WWWWWWWW", "GGGGGGGG", "KKKKKKKK", "GGGKKGGG",
        "GGGGGGGG", "KKKKKKKK", "GGKGGKGG", "GGGGGGGG",
    ], {"K": 1, "G": 14, "W": 15}, 1, "HS_WTOP")
    # 3: Decorative Gothic Pillar
    pv(pgt, pct, 3, [
        "KKKKKKKK", "KGGGGGGK", "KRRRRRRK", "KRRRRRRK",
        "KRRRRRRK", "KGGGGGGK", "KGGGGGGK", "KKKKKKKK",
    ], {"K": 1, "G": 14, "R": 6}, 1, "HS_PIL")
    # 4: Emerald Exit Portal (Gauntlet Floor Exit!)
    pv(pgt, pct, 4, [
        "KKKKKKKK", "KEEEEEEK", "KWWWWWWK", "KWKKKKWK",
        "KWKKKKWK", "KWWWWWWK", "KEEEEEEK", "KKKKKKKK",
    ], {"K": 1, "E": 3, "W": 15}, 1, "HS_EXIT")
    # 5: Gauntlet Roast Food / Health Meat!
    pv(pgt, pct, 5, [
        "........", "..RRRR..", ".RRRRRR.", "RRRRRRWW",
        "RRRRRRWW", "..RRRR..", "........", "........",
    ], {".": 1, "R": 8, "W": 15}, 1, "HS_FOOD")
    # 6: Diablo Loot Gem COMMON (White)
    pv(pgt, pct, 6, [
        "........", "...WW...", "..WWWW..", ".WWWWWW.",
        ".WWWWWW.", "..WWWW..", "...WW...", "........",
    ], {".": 1, "W": 15}, 1, "HS_LOOT_W")
    # 7: Diablo Loot Gem MAGIC (Cyan)
    pv(pgt, pct, 7, [
        "........", "...CC...", "..CCCC..", ".CCCCCC.",
        ".CCCCCC.", "..CCCC..", "...CC...", "........",
    ], {".": 1, "C": 7}, 1, "HS_LOOT_C")
    # 8: Diablo Loot Gem RARE (Gold)
    pv(pgt, pct, 8, [
        "........", "...YY...", "..YYYY..", ".YYYYYY.",
        ".YYYYYY.", "..YYYY..", "...YY...", "........",
    ], {".": 1, "Y": 11}, 1, "HS_LOOT_Y")
    # 9: Diablo Loot Gem EPIC (Magenta)
    pv(pgt, pct, 9, [
        "........", "...MM...", "..MMMM..", ".MMMMMM.",
        ".MMMMMM.", "..MMMM..", "...MM...", "........",
    ], {".": 1, "M": 13}, 1, "HS_LOOT_M")
    # 10: Death Pop Spark (Bright Gold burst!)
    pv(pgt, pct, 10, [
        "Y..Y..Y.", ".Y.Y.Y..", "..YYY...", "YYYYYYY.",
        "..YYY...", ".Y.Y.Y..", "Y..Y..Y.", "........",
    ], {".": 1, "Y": 11}, 1, "HS_POP")
    # 11: DESTRUCTIBLE MONSTER GENERATOR (Bone Pile / Demon Spawner!)
    pv(pgt, pct, 11, [
        "..WWWW..", ".WKKKKW.", "WWRRRRWW", "WRRRRRRW",
        "WRRRRRRW", "WWRRRRWW", ".WWWWWW.", "KKKKKKKK",
    ], {".": 1, "K": 1, "W": 15, "R": 8}, 1, "HS_GEN")
    # 12: BG Swarm Enemy #1 — White Skeleton (8x8 BG!)
    pv(pgt, pct, 12, [
        "..WWWW..", ".W.WW.W.", "..WWWW..", "WWWWWWWW",
        "..WWWW..", "..W..W..", ".WW..WW.", "........",
    ], {".": 1, "W": 15}, 1, "HS_BG_SKEL")
    # 13: BG Swarm Enemy #2 — Cyan Ghost (8x8 BG!)
    pv(pgt, pct, 13, [
        "..CCCC..", ".CCCCCC.", "CCWWWWCC", "CCCCCCCC",
        "CCCCCCCC", "CCCCCCCC", "C.CC.CC.", "........",
    ], {".": 1, "C": 7, "W": 15}, 1, "HS_BG_GHST")
    # 14: BG Swarm Enemy #3 — Emerald Grunt / Orc (8x8 BG!)
    pv(pgt, pct, 14, [
        "..EEEE..", "EEWWWWEE", ".EEEEEE.", "EEEEEEEE",
        "E.EEEE.E", "..EEEE..", ".EE..EE.", "........",
    ], {".": 1, "E": 3, "W": 15}, 1, "HS_BG_ORC")
    # 15: BG Swarm Enemy #4 — Crimson Demon (8x8 BG!)
    pv(pgt, pct, 15, [
        "R.RRRR.R", ".RRRRRR.", "RRYYYYRR", "RRRRRRRR",
        "R.RRRR.R", ".RRRRRR.", "RR....RR", "........",
    ], {".": 1, "R": 8, "Y": 11}, 1, "HS_BG_DEM")
    # 16: Gauntlet Brass Key (Gold!)
    pv(pgt, pct, 16, [
        "........", "..YYYY..", "..Y..Y..", "..YYYY..",
        "...YY...", "...YYY..", "...YY...", "...YYY..",
    ], {".": 1, "Y": 11}, 1, "HS_KEY")
    # 17: Locked Golden Vault Door!
    pv(pgt, pct, 17, [
        "YYYYYYYY", "YKKKKKKY", "YKYYYYKY", "YKYKKYKY",
        "YKYKKYKY", "YKYYYYKY", "YKKKKKKY", "YYYYYYYY",
    ], {"K": 1, "Y": 11}, 1, "HS_DOOR")
    # 18: Gauntlet Warp Teleporter Pad (Glowing Cyan & White Rings!)
    pv(pgt, pct, 18, [
        "CCCCCCCC", "CKKKKKKC", "CKCCCCKC", "CWWWWWWC",
        "CWWWWWWC", "CKCCCCKC", "CKKKKKKC", "CCCCCCCC",
    ], {"K": 1, "C": 7, "W": 15}, 1, "HS_WARP")
    # 19: Magic Potion Bomb Pickup (Glowing Magenta Flask!)
    pv(pgt, pct, 19, [
        "........", "...WW...", "...WW...", "..MMMM..",
        ".MMMMMM.", ".MMMMMM.", "..MMMM..", "........",
    ], {".": 1, "W": 15, "M": 13}, 1, "HS_POT")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "RRRRRRRR", "YYYYYYYY", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "R": 8, "Y": 11}, 1)

    # 16x16 HW Sprites (8x8 Gauntlet Hero + Throwing Axe + 16x16 Whirlwind Nova Ring! max_spr/line <= 4):
    #   0: 8x8 Hero Knight (top-left of 16x16 -> threads 8px corridors cleanly!)
    #   1: 8x8 Spinning Throwing Axe / Energy Bolt!
    #   2: 16x16 360-deg Whirlwind Nova Ring!
    spr_hero = [
        "..####..........",
        ".######.........",
        ".#.##.#.........",
        "########........",
        "#.####.#........",
        "..####..........",
        ".##..##.........",
        ".##..##.........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_axe = [
        "..####..........",
        ".######.........",
        "###..###........",
        "##.##.##........",
        "###..###........",
        ".######.........",
        "..####..........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_nova = [
        "....########....",
        "..############..",
        ".####......####.",
        "###..........###",
        "##............##",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "##............##",
        "###..........###",
        ".####......####.",
        "..############..",
        "....########....",
    ]
    sgt = bytearray()
    for sp in (spr_hero, spr_axe, spr_nova):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("hs_pgt.bin", pgt), ("hs_pct.bin", pct), ("hs_pgt2.bin", pgt2), ("hs_pct2.bin", pct2), ("hs_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built GAUNTLET DIABLO 8x8 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_vampsurv_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Moonlit Courtyard Grass (dark green/black subtle blades)
    pv(pgt, pct, 0, [
        "........", "..G.....", "........", "........",
        "......G.", "........", "........", "........",
    ], {".": 1, "G": 12}, 1, "VS_GRASS")
    # 1: Stone Perimeter Wall
    pv(pgt, pct, 1, [
        "KKKKKKKK", "GGGGKGGG", "GGGGKGGG", "KKKKKKKK",
        "GGKGGGGK", "GGKGGGGK", "KKKKKKKK", "GGGGKGGG",
    ], {"K": 1, "G": 14}, 1, "VS_WALL")
    # 2: BG Enemy #1 — Crimson Vampire Bat (8x8 BG -> ZERO sprite limit!)
    pv(pgt, pct, 2, [
        "........", "R......R", "RR.RR.RR", "RRRRRRRR",
        "RRWRRWRR", "..RRRR..", "...RR...", "........",
    ], {".": 1, "R": 8, "W": 15}, 1, "VS_BAT")
    # 3: BG Enemy #2 — Shambling Green Zombie (8x8 BG!)
    pv(pgt, pct, 3, [
        "..GGGG..", "GGWWWWGG", "..GGGG..", "GGGGGGGG",
        "G.GGGG.G", "..GGGG..", "..G..G..", ".GG..GG.",
    ], {".": 1, "G": 3, "W": 15}, 1, "VS_ZOMB")
    # 4: BG Enemy #3 — Armored White Skeleton (8x8 BG!)
    pv(pgt, pct, 4, [
        "..WWWW..", ".W.WW.W.", "..WWWW..", "WWWWWWWW",
        "..WWWW..", "..W..W..", ".WW..WW.", "........",
    ], {".": 1, "W": 15}, 1, "VS_SKEL")
    # 5: BG Enemy #4 — Elite Magenta Reaper (8x8 BG!)
    pv(pgt, pct, 5, [
        "..MMMM..", ".MMMMMM.", ".M.MM.M.", "MMMMMMMM",
        "M.MMMM.M", ".MMMMMM.", ".MM..MM.", "........",
    ], {".": 1, "M": 13}, 1, "VS_REAP")
    # 6: BG XP Gem — Cyan Crystal (8x8 BG -> dozens of gems, ZERO flicker!)
    pv(pgt, pct, 6, [
        "........", "...CC...", "..CCCC..", "..WWWW..",
        "..CCCC..", "...CC...", "........", "........",
    ], {".": 1, "C": 7, "W": 15}, 1, "VS_GEM")
    # 7: BG Hit Pop / Death Burst (Amber)
    pv(pgt, pct, 7, [
        "Y..Y..Y.", ".Y.Y.Y..", "..YYY...", "YYYYYYY.",
        "..YYY...", ".Y.Y.Y..", "Y..Y..Y.", "........",
    ], {".": 1, "Y": 11}, 1, "VS_POP")
    # 8: BG Garlic Aura Ring Tile (subtle emerald cross)
    pv(pgt, pct, 8, [
        "........", "........", "...EE...", "..E..E..",
        "..E..E..", "...EE...", "........", "........",
    ], {".": 1, "E": 2}, 1, "VS_AURA")

    # 9..31: Crisp 8x8 Modal Popup Banner Tiles (Dark Blue bg=4 + Gold/White fg -> 0 clash!)
    # Used for crystal-clear LEVEL UP! & GAME OVER! popups so pause NEVER looks like a freeze!
    pv(pgt, pct, 9, ["........"] * 8, {".": 4}, 4, "VS_POP_BG")
    pv(pgt, pct, 10, [
        "........", "YYYYYYYY", "YYYYYYYY", "........",
        "........", "YYYYYYYY", "........", "........",
    ], {".": 4, "Y": 11}, 4, "VS_POP_BAR")

    pop_glyphs = {
        11: ("L", ["........", ".WW.....", ".WW.....", ".WW.....", ".WW.....", ".WW.....", ".WWWWWW.", "........"]),
        12: ("E", ["........", ".WWWWWW.", ".WW.....", ".WWWWW..", ".WW.....", ".WW.....", ".WWWWWW.", "........"]),
        13: ("V", ["........", ".WW..WW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "..WWWW..", "...WW...", "........"]),
        14: ("U", ["........", ".WW..WW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "..WWWW..", "........"]),
        15: ("P", ["........", ".WWWWW..", ".WW..WW.", ".WWWWW..", ".WW.....", ".WW.....", ".WW.....", "........"]),
        16: ("!", ["........", "...WW...", "...WW...", "...WW...", "...WW...", "........", "...WW...", "........"]),
        17: ("G", ["........", "..WWWW..", ".WW.....", ".WW.WWW.", ".WW..WW.", ".WW..WW.", "..WWWW..", "........"]),
        18: ("A", ["........", "..WWWW..", ".WW..WW.", ".WWWWWW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "........"]),
        19: ("M", ["........", ".WW..WW.", ".WWWWWW.", ".WWWWWW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "........"]),
        20: ("O", ["........", "..WWWW..", ".WW..WW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "..WWWW..", "........"]),
        21: ("R", ["........", ".WWWWW..", ".WW..WW.", ".WWWWW..", ".WW.WW..", ".WW..WW.", ".WW..WW.", "........"]),
        22: ("S", ["........", "..WWWWW.", ".WW.....", "..WWWW..", ".....WW.", ".WW..WW.", "..WWWW..", "........"]),
        23: ("[", ["........", "..YYYY..", "..YY....", "..YY....", "..YY....", "..YY....", "..YYYY..", "........"]),
        24: ("]", ["........", "..YYYY..", "....YY..", "....YY..", "....YY..", "....YY..", "..YYYY..", "........"]),
        25: ("Z", ["........", ".YYYYYY.", "....YY..", "...YY...", "..YY....", ".YY.....", ".YYYYYY.", "........"]),
        26: ("X", ["........", ".YY..YY.", "..YYYY..", "...YY...", "..YYYY..", ".YY..YY.", ".YY..YY.", "........"]),
        27: ("C", ["........", "..YYYY..", ".YY..YY.", ".YY.....", ".YY.....", ".YY..YY.", "..YYYY..", "........"]),
        28: ("B", ["........", ".WWWWW..", ".WW..WW.", ".WWWWW..", ".WW..WW.", ".WW..WW.", ".WWWWW..", "........"]),
        29: ("T", ["........", ".WWWWWW.", "...WW...", "...WW...", "...WW...", "...WW...", "...WW...", "........"]),
        30: ("H", ["........", ".WW..WW.", ".WW..WW.", ".WWWWWW.", ".WW..WW.", ".WW..WW.", ".WW..WW.", "........"]),
        31: ("K", ["........", ".YY..YY.", ".YY.YY..", ".YYYY...", ".YY.YY..", ".YY..YY.", ".YY..YY.", "........"]),
    }
    for tidx, (ch, grid) in pop_glyphs.items():
        pv(pgt, pct, tidx, grid, {".": 4, "W": 15, "Y": 11}, 4, f"VS_POP_{ch}")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "MMMMMMMM", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "M": 13}, 1)

    # 16x16 HW Sprites (max_spr/line <= 4):
    #   0: Survivor Hunter (White)   1: Orbiting Holy Blade (Gold)
    #   2: Auto-Aiming Magic Bolt (Cyan)
    spr_hero = [
        "................",
        ".....######.....",
        "....########....",
        "....##.##.##....",
        ".....######.....",
        "...##########...",
        "..############..",
        "..##.######.##..",
        ".....######.....",
        "....########....",
        "....###..###....",
        "....###..###....",
        "...###....###...",
        "................",
        "................",
        "................",
    ]
    spr_orb = [
        "................",
        "................",
        "......####......",
        ".....######.....",
        "....###..###....",
        "...###.##.###...",
        "...##.####.##...",
        "...###.##.###...",
        "....###..###....",
        ".....######.....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_bolt = [
        "................",
        "................",
        "................",
        "................",
        "......####......",
        ".....######.....",
        "....########....",
        "....########....",
        ".....######.....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    for sp in (spr_hero, spr_orb, spr_bolt):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("vs_pgt.bin", pgt), ("vs_pct.bin", pct), ("vs_pgt2.bin", pgt2), ("vs_pct2.bin", pct2), ("vs_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built VAMPSURV assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_minecraft2d_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Day Sky (Light Blue)
    pv(pgt, pct, 0, ["........"] * 8, {".": 5}, 5, "MC2_SKY")
    # 1: Underground Cavern Back (Black)
    pv(pgt, pct, 1, ["........"] * 8, {".": 1}, 1, "MC2_CAVE")
    # 2: Grass Top Dirt Block (Emerald turf + Warm Brown soil!)
    pv(pgt, pct, 2, [
        "EEEEEEEE", "EEEEEEEE", "EEGGGGEE", "DDDDDDDD",
        "DDKDDDDD", "DDDDDDKD", "DDDDDDDD", "KKKKKKKK",
    ], {"E": 3, "G": 2, "D": 6, "K": 1}, 1, "MC2_GRASS")
    # 3: Dirt Block (Dark Red-Brown soil w/ subtle pebble)
    pv(pgt, pct, 3, [
        "DDDDDDDD", "DKDDDDDD", "DDDDDDDD", "DDDDDKDD",
        "DDDDDDDD", "DDKDDDDD", "DDDDDDKD", "KKKKKKKK",
    ], {"D": 6, "K": 1}, 1, "MC2_DIRT")
    # 4: Stone Block (Gray cobble w/ black cracks)
    pv(pgt, pct, 4, [
        "KKKKKKKK", "GGGKGKGG", "GGGGGGGG", "KKKKKKKK",
        "GKGGGGKG", "GGGGGGGG", "GGGGKGGG", "KKKKKKKK",
    ], {"G": 14, "K": 1}, 1, "MC2_STONE")
    # 5: Gold/Iron Ore Vein Block (Gray rock + Bright Gold nuggets!)
    pv(pgt, pct, 5, [
        "GGGGGGGG", "GYYGGGGG", "GYYGGYYG", "GGGGGGGG",
        "GGGGYYGG", "GGYYYYGG", "GGGGGGGG", "KKKKKKKK",
    ], {"G": 14, "Y": 11, "K": 1}, 1, "MC2_ORE")
    # 6: Diamond Ore Vein Block (Gray rock + Glowing Cyan crystals!)
    pv(pgt, pct, 6, [
        "GGGGGGGG", "GCCGGGGG", "GCCGGCCG", "GGGGGGGG",
        "GGGGCCGG", "GGCCCCGG", "GGGGGGGG", "KKKKKKKK",
    ], {"G": 14, "C": 7, "K": 1}, 1, "MC2_DIAM")
    # 7: Tree Trunk / Wood Planks (Amber/Dark grain!)
    pv(pgt, pct, 7, [
        "KYYYYYYK", "KYYKYYYK", "KYYYYYYK", "KYYYYKYK",
        "KYYYYYYK", "KYYKYYYK", "KYYYYYYK", "KYYYYYYK",
    ], {"Y": 10, "K": 1}, 1, "MC2_WOOD")
    # 8: Tree Leaves (Emerald foliage!)
    pv(pgt, pct, 8, [
        ".EEEEEE.", "EEGEGEEE", "EEEEEEEE", "EGEGEEEE",
        "EEEEEEEE", "EEEGEGEE", ".EEEEEE.", "........",
    ], {".": 5, "E": 3, "G": 2}, 5, "MC2_LEAF")
    # 9: Crafted Torch Block (Glowing Flame + Wood Stick on dark wall!)
    pv(pgt, pct, 9, [
        "...YY...", "..YYYY..", "..WWWW..", "...RR...",
        "...DD...", "...DD...", "...DD...", "........",
    ], {".": 1, "Y": 11, "W": 15, "R": 8, "D": 10}, 1, "MC2_TORCH")
    # 10: Crafted Brick Wall (Player-built Shelter Brick!)
    pv(pgt, pct, 10, [
        "KKKKKKKK", "RRRKKRRR", "RRRKKRRR", "KKKKKKKK",
        "KRRRRRRK", "KRRRRRRK", "KKKKKKKK", "RRRKKRRR",
    ], {"R": 8, "K": 1}, 1, "MC2_BRICK")
    # 11: Indestructible Bedrock
    pv(pgt, pct, 11, [
        "GKGKGKGK", "KGKGKGKG", "GKGKGKGK", "KGKGKGKG",
        "GKGKGKGK", "KGKGKGKG", "GKGKGKGK", "KGKGKGKG",
    ], {"G": 14, "K": 1}, 1, "MC2_BED")
    # 12: Night Sky (Black w/ subtle stars)
    pv(pgt, pct, 12, [
        "........", "..W.....", "........", "........",
        "........", "......W.", "........", "........",
    ], {".": 1, "W": 15}, 1, "MC2_NIGHT")
    # 13: Sunset Sky (Dark Red/Amber)
    pv(pgt, pct, 13, ["........"] * 8, {".": 6}, 6, "MC2_DUSK")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "EEEEEEEE", "YYYYYYYY", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "E": 3, "Y": 11}, 1)

    # 16x16 HW Sprites (max_spr/line <= 4):
    #   0: Crafter Steve-86 (8x16 aligned in top-left of 16x16 -> crisp 1x2 tile hero!)
    #   1: Hollow 8x8 Block Target Cursor (Bright Yellow/White!)
    #   2: Night Zombie (8x16 aligned!)
    #   3: Pickaxe Swing / Block Break Spark!
    spr_hero = [
        ".######.........",
        ".######.........",
        ".#.##.#.........",
        ".######.........",
        "########........",
        "#.####.#........",
        "#.####.#........",
        "..####..........",
        "..####..........",
        "..#..#..........",
        "..#..#..........",
        "..#..#..........",
        ".##..##.........",
        "................",
        "................",
        "................",
    ]
    spr_cur = [
        "###..###........",
        "#......#........",
        "#......#........",
        "................",
        "................",
        "#......#........",
        "#......#........",
        "###..###........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_zomb = [
        ".######.........",
        ".#.##.#.........",
        ".######.........",
        "########........",
        "########........",
        "..####..........",
        "..####..........",
        "..#..#..........",
        "..#..#..........",
        "..#..#..........",
        ".##..##.........",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_spark = [
        "#..##..#........",
        ".#.##.#.........",
        "..####..........",
        "########........",
        "..####..........",
        ".#.##.#.........",
        "#..##..#........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    for sp in (spr_hero, spr_cur, spr_zomb, spr_spark):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("m2_pgt.bin", pgt), ("m2_pct.bin", pct), ("m2_pgt2.bin", pgt2), ("m2_pct2.bin", pct2), ("m2_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built CRAFTWORLD 2D assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


def build_towerdef_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Buildable Meadow Grass (Dark Green w/ subtle light tuft)
    pv(pgt, pct, 0, [
        "GGGGGGGG", "GGEGGGGG", "GGGGGGGG", "GGGGGGGG",
        "GGGGGEGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"G": 12, "E": 2}, 12, "TD_GRASS")
    # 1: Winding Dirt Road (Warm Sand/Amber w/ subtle border)
    pv(pgt, pct, 1, [
        "YYYYYYYY", "YKYKYKYY", "YYYYYYYY", "YYYYYYYY",
        "YYYYYYYY", "YYKYYKYY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 10, "K": 6}, 10, "TD_ROAD")
    # 2: Spawn Portal Gate (Crimson)
    pv(pgt, pct, 2, [
        "KKKKKKKK", "KRRRRRRK", "KRKKKKRK", "KRKRRKRK",
        "KRKRRKRK", "KRKKKKRK", "KRRRRRRK", "KKKKKKKK",
    ], {"K": 1, "R": 8}, 1, "TD_SPAWN")
    # 3: Fortress Castle Core (Bright White & Cobalt)
    pv(pgt, pct, 3, [
        "WW.WW.WW", "WWWWWWWW", "WBBBBBBW", "WBBBBBBW",
        "WWWWWWWW", "WWKWWKWW", "WWKWWKWW", "WWWWWWWW",
    ], {".": 1, "K": 1, "W": 15, "B": 4}, 1, "TD_CORE")
    # 4: ARROW TOWER (Emerald Turret on Stone Base!)
    pv(pgt, pct, 4, [
        "KKKKKKKK", "K..EE..K", "K.EEEE.K", "KEEEEEEK",
        "KKKKKKKK", "KGGGGGGK", "KGGGGGGK", "KKKKKKKK",
    ], {".": 1, "K": 1, "E": 3, "G": 14}, 1, "TD_ARROW")
    # 5: CANNON TOWER (Crimson/Amber Heavy Mortar!)
    pv(pgt, pct, 5, [
        "KKKKKKKK", "K.YYYY.K", "KYYYYYYK", "KRRRRRRK",
        "KRRRRRRK", "KGGGGGGK", "KGGGGGGK", "KKKKKKKK",
    ], {".": 1, "K": 1, "Y": 11, "R": 8, "G": 14}, 1, "TD_CANNON")
    # 6: FROST TOWER (Glowing Cyan Ice Spire!)
    pv(pgt, pct, 6, [
        "KKKKKKKK", "K..WW..K", "K.CCCC.K", "KCCCCCCK",
        "K.CCCC.K", "KBBBBBBK", "KBBBBBBK", "KKKKKKKK",
    ], {".": 1, "K": 1, "W": 15, "C": 7, "B": 5}, 1, "TD_FROST")
    # 7: BG Enemy #1 — Goblin Runner on Road (8x8 BG -> 24 enemies, ZERO sprite limit!)
    pv(pgt, pct, 7, [
        "YYRRRRYY", "YRRRRRRY", "RRWRRWRR", "YRRRRRRY",
        "YYRRRRYY", "YRYYYYRY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 10, "R": 8, "W": 15}, 10, "TD_GOB")
    # 8: BG Enemy #2 — Armored Knight on Road
    pv(pgt, pct, 8, [
        "YYWWWWYY", "YWWWWWWY", "WWKKKKWW", "YWWWWWWY",
        "YYWWWWYY", "YWYYYYWY", "YYYYYYYY", "YYYYYYYY",
    ], {"K": 1, "Y": 10, "W": 15}, 10, "TD_KNT")
    # 9: BG Enemy #3 — Frozen Slowed Enemy (Cyan Tint!)
    pv(pgt, pct, 9, [
        "YYCCCCYY", "YCCCCCCY", "CCWWWWCC", "YCCCCCCY",
        "YYCCCCYY", "YCYYYYCY", "YYYYYYYY", "YYYYYYYY",
    ], {"Y": 10, "C": 7, "W": 15}, 10, "TD_ICE")
    # 10: Decorative Tree on Meadow Grass
    pv(pgt, pct, 10, [
        "GGGGGGGG", "GGGEEGGG", "GGEEEEGG", "GEEEEEEG",
        "GGEEEEGG", "GGGDDGGG", "GGGDDGGG", "GGGGGGGG",
    ], {"G": 12, "E": 3, "D": 6}, 12, "TD_TREE")

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "EEEEEEEE", "CCCCCCCC", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "E": 3, "C": 7}, 1)

    # 16x16 HW Sprites (max_spr/line <= 4):
    #   0: 8x8 Build Cursor Bracket (top-left of 16x16)
    #   1: Projectile Shot (4x4 bright dot)
    #   2: Cannon AoE Blast Flash!
    spr_cur = [
        "###..###........",
        "#......#........",
        "#......#........",
        "................",
        "................",
        "#......#........",
        "#......#........",
        "###..###........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_shot = [
        ".##.............",
        "####............",
        "####............",
        ".##.............",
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
        "................",
    ]
    spr_blast = [
        "...##...........",
        ".#.###.#........",
        "..#####.........",
        "########........",
        "########........",
        "..#####.........",
        ".#.###.#........",
        "...##...........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    for sp in (spr_cur, spr_shot, spr_blast):
        sgt.extend(encode_sprite_16x16(sp))

    for fn, b in [("td_pgt.bin", pgt), ("td_pct.bin", pct), ("td_pgt2.bin", pgt2), ("td_pct2.bin", pct2), ("td_sgt.bin", sgt)]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f: f.write(b)
    print(f"Built BASTION TD-86 assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_shared_fonts()
    build_hackslash_assets()
    build_vampsurv_assets()
    build_minecraft2d_assets()
    build_towerdef_assets()
