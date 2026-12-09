#!/usr/bin/env python3
"""
PJ06 WAVE 6 #3 — OPERATION CABAL: 3RD-PERSON COVER SHOOTER (build/wave6_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets:
  - Banks 0 & 1 Battlefield Tileset (0..31):
      * Sunset Desert Sky, Mountain Horizon, Desert Plaza Ground
      * Destructible Brick Fortress Wall (Intact -> Damaged -> Smoking Rubble!)
      * Destructible Sandbag Cover Wall (Intact -> Chipped -> Destroyed!)
      * Armored Enemy Tank tiles (3x2 composite tile block!)
  - Bank 2 Base Tiles + 4x8 HD font4x8.bin
  - 16x16 HW Sprites (max_spr/line <= 4):
      0: Hollow Crosshair Targeting Sight (Emerald/Crimson)
      1: 3rd-Person Commando Standing/Firing Back-View (Olive/White)
      2: 3rd-Person Commando Combat Dodge-Roll Pose
      3: Enemy Soldier Aiming (Crimson)
      4: Arcing Hand Grenade / Incoming Bullet (Amber/White)
      5: Explosive Impact Flash / Fireball (Amber)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave6_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import save_font4_bin


def pv(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def build_cabal_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)

    # 0: Dusk Sky (Deep Cobalt)
    pv(pgt, pct, 0, ["........"] * 8, {".": 4}, 4, "CB_SKY")
    # 1: Sunset Horizon Band (Dark Red / Cobalt gradient)
    pv(pgt, pct, 1, [
        "BBBBBBBB", "BBBBBBBB", "RRRRRRRR", "RRRRRRRR",
        "YYYYYYYY", "YYYYYYYY", "RRRRRRRR", "RRRRRRRR",
    ], {"B": 4, "R": 6, "Y": 10}, 4, "CB_HORIZ")
    # 2: Distant Ridge Silhouette (Dark Green/Black)
    pv(pgt, pct, 2, [
        "RRRRRRRR", "RRKKKKRR", "RKKKKKKR", "KKKKKKKK",
        "KKKKKKKK", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {"R": 6, "K": 1, "G": 12}, 1, "CB_RIDGE")
    # 3: Desert Plaza Ground (Dark Yellow / Black sparse gravel)
    pv(pgt, pct, 3, [
        "........", "..D.....", "........", "......D.",
        "........", "....D...", "........", ".D......",
    ], {".": 1, "D": 10}, 1, "CB_PLAZA")
    # 4: Plaza Horizon Line (Warm Sand / Black)
    pv(pgt, pct, 4, [
        "YYYYYYYY", "KKKKKKKK", "........", "........",
        "........", "........", "........", "........",
    ], {"Y": 10, "K": 1, ".": 1}, 1, "CB_LINE")

    # 5: Destructible Brick Bunker (INTACT!)
    pv(pgt, pct, 5, [
        "KKKKKKKK", "RRRKRKKR", "RRRKRKKR", "KKKKKKKK",
        "KRKKRRRK", "KRKKRRRK", "KKKKKKKK", "RRRKRKKR",
    ], {"R": 6, "K": 1}, 1, "CB_BRICK")
    # 6: Bunker Roof Battlement (Gray Steel Top)
    pv(pgt, pct, 6, [
        "GG..GG..", "GG..GG..", "GGGGGGGG", "KKKKKKKK",
        "RRRRRRRR", "RRRRRRRR", "KKKKKKKK", "RRRKKRRR",
    ], {"G": 14, "K": 1, "R": 6, ".": 4}, 4, "CB_ROOF")
    # 7: Bunker Damaged (cracked bricks!)
    pv(pgt, pct, 7, [
        "..KKKK..", "KKRRKK..", "..RRKKRR", "KKKK..KK",
        "..KKRR..", "KRRRKK..", "KK..KKKK", "RRKK..RR",
    ], {"R": 6, "K": 1, ".": 1}, 1, "CB_DMG")
    # 8: Smoking Rubble (destroyed bunker!)
    pv(pgt, pct, 8, [
        "........", "........", "........", "..G..G..",
        ".GGKGGK.", "KGGKGGGK", "KKKKKKKK", "GGGGGGGG",
    ], {".": 1, "G": 14, "K": 1}, 1, "CB_RUBBLE")

    # 9: Sandbag Cover Wall (INTACT - foreground cover!)
    pv(pgt, pct, 9, [
        "........", ".YYYYYY.", "YYYYYYYY", "KKKKKKKK",
        "YYYKKYYY", "YYYYYYYY", "KKKKKKKK", "YYYYYYYY",
    ], {".": 1, "Y": 11, "K": 1}, 1, "CB_SAND")
    # 10: Sandbag Cover Chipped (damaged cover!)
    pv(pgt, pct, 10, [
        "........", "........", "........", "........",
        "..YYYY..", ".YYYYYY.", "KKKKKKKK", "YYYYYYYY",
    ], {".": 1, "Y": 11, "K": 1}, 1, "CB_SAND2")

    # 11..16: Armored Enemy Tank Composite (3x2 tiles: Top-L, Top-M, Top-R, Bot-L, Bot-M, Bot-R)
    pv(pgt, pct, 11, [
        "........", "........", "........", ".....GGG",
        "....GGGG", "...GGGGG", "..GGGGGG", ".GGGGGGG",
    ], {".": 1, "G": 3}, 1, "CB_TK_TL")
    pv(pgt, pct, 12, [
        "........", "........", "..WWWW..", "GGGGGGGG",
        "GGWWWWGG", "GGGGGGGG", "GGGGGGGG", "GGGGGGGG",
    ], {".": 1, "G": 3, "W": 15}, 1, "CB_TK_TM")
    pv(pgt, pct, 13, [
        "........", "........", "........", "GGG.....",
        "GGGG....", "GGGGG...", "GGGGGG..", "GGGGGGG.",
    ], {".": 1, "G": 3}, 1, "CB_TK_TR")
    pv(pgt, pct, 14, [
        "EEEEEEEE", "EEEEEEEE", "KKKKKKKK", ".YYYYYY.",
        "YKYKYKYK", "YYYYYYYY", ".YYYYYY.", "........",
    ], {".": 1, "E": 2, "K": 1, "Y": 14}, 1, "CB_TK_BL")
    pv(pgt, pct, 15, [
        "EEEEEEEE", "EEEEEEEE", "KKKKKKKK", "YYYYYYYY",
        "YKYKYKYK", "YYYYYYYY", "YYYYYYYY", "........",
    ], {".": 1, "E": 2, "K": 1, "Y": 14}, 1, "CB_TK_BM")
    pv(pgt, pct, 16, [
        "EEEEEEEE", "EEEEEEEE", "KKKKKKKK", ".YYYYYY.",
        "YKYKYKYK", "YYYYYYYY", ".YYYYYY.", "........",
    ], {".": 1, "E": 2, "K": 1, "Y": 14}, 1, "CB_TK_BR")

    # Bank 2 Base Tiles
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "RRRRRRRR", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "R": 6}, 1)

    # 16x16 HW Sprites (max_spr/line <= 4):
    #   0: Arcade Cabal Crosshair Sight
    #   1: Commando Back-View (Standing/Shooting)
    #   2: Commando Combat Dodge-Roll Pose
    #   3: Enemy Soldier Pop-up Shooter
    #   4: Incoming Shot / Arcing Hand Grenade
    #   5: Explosive Impact Fireball
    spr_cross = [
        "......####......",
        ".......##.......",
        "....#......#....",
        "...#........#...",
        "..#..........#..",
        "................",
        "##.....##.....##",
        "###...####...###",
        "###...####...###",
        "##.....##.....##",
        "................",
        "..#..........#..",
        "...#........#...",
        "....#......#....",
        ".......##.......",
        "......####......",
    ]
    spr_hero = [
        "......####......",
        ".....######.....",
        ".....######.....",
        "......####......",
        "...##########...",
        "..############..",
        "..###.####.###..",
        "..##..####..##..",
        "......####......",
        ".....######.....",
        ".....##..##.....",
        "....###..###....",
        "....###..###....",
        "....##....##....",
        "...###....###...",
        "...###....###...",
    ]
    spr_roll = [
        "................",
        "................",
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..###..##..###..",
        "..##..####..##..",
        "..###..##..###..",
        "...##########...",
        ".....######.....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_enemy = [
        "......####......",
        ".....######.....",
        "......####......",
        "....########....",
        "...##########...",
        "..############..",
        "..##.######.##..",
        ".....######.....",
        ".....######.....",
        ".....##..##.....",
        "....###..###....",
        "....##....##....",
        "...###....###...",
        "................",
        "................",
        "................",
    ]
    spr_proj = [
        "................",
        "................",
        "................",
        "......####......",
        ".....######.....",
        "....########....",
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
    spr_blast = [
        ".......##.......",
        "....#..##..#....",
        "..#..######..#..",
        "...##########...",
        "..############..",
        ".##############.",
        "################",
        "################",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "..#..######..#..",
        "....#..##..#....",
        ".......##.......",
        "................",
    ]
    sgt = bytearray()
    for sp in (spr_cross, spr_hero, spr_roll, spr_enemy, spr_proj, spr_blast):
        sgt.extend(encode_sprite_16x16(sp))

    with open(os.path.join(OUT_DIR, "cb_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "cb_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "cb_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "cb_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "cb_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built OPERATION CABAL TPS assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_cabal_assets()
