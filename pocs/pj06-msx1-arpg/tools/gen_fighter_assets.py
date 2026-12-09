#!/usr/bin/env python3
"""
PJ06 WAVE 6 #5 — STRIKER VS: MSX FIGHTER (1v1 VERSUS FIGHTING) (build/wave6_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets:
  - Banks 0 & 1 Sunset Mt. Fuji Dojo Arena Tileset (0..31):
      * Twilight Sky, Crimson/Gold Sunset Gradient, Mt. Fuji Snow-Peak Silhouette,
        Traditional Pagoda Eaves, Glowing Red Paper Lanterns, Wooden Dojo Floor Planks!
  - Bank 2 Base Tiles + 4x8 HD font4x8.bin
  - 16x16 HW Sprites (2-part 16x32px animated martial artists + fireball + hit spark, max_spr/line <= 4):
      0: Fighter Upper IDLE (Facing Right)       1: Fighter Upper IDLE (Facing Left)
      2: Fighter Upper PUNCH (Right)             3: Fighter Upper PUNCH (Left)
      4: Fighter Upper GUARD/HIT (Right)         5: Fighter Upper GUARD/HIT (Left)
      6: Fighter Lower STANCE (Right)            7: Fighter Lower STANCE (Left)
      8: Fighter Lower KICK (Right)              9: Fighter Lower KICK (Left)
     10: Fighter Lower CROUCH/JUMP              11: HADOUKEN Energy Wave Fireball!
     12: Impact Hit-Spark / Block Flash!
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


def mirror_h(grid16):
    return [row[::-1] for row in grid16]


def build_fighter_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt = bytearray(24 * 8)
    pct = bytearray(24 * 8)

    # 0: Twilight Indigo Sky
    pv(pgt, pct, 0, ["........"] * 8, {".": 4}, 4, "FT_SKY")
    # 1: Starry Twilight Sky
    pv(pgt, pct, 1, [
        "........", "..W.....", "........", "........",
        "......W.", "........", "........", "........",
    ], {".": 4, "W": 15}, 4, "FT_STAR")
    # 2: Sunset Crimson Horizon
    pv(pgt, pct, 2, [
        "BBBBBBBB", "BBBBBBBB", "RRRRRRRR", "RRRRRRRR",
        "RRRRRRRR", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY",
    ], {"B": 4, "R": 6, "Y": 10}, 4, "FT_SUN")
    # 3: Distant Mt. Fuji Snow Cap (Left Slope - seamless Golden Sunset sky!)
    pv(pgt, pct, 3, [
        ".......W", "......WW", ".....WWW", "....WWWW",
        "...WWWWW", "..BBBBBB", ".BBBBBBB", "BBBBBBBB",
    ], {".": 10, "W": 15, "B": 4}, 10, "FT_FJ_L")
    # 4: Distant Mt. Fuji Snow Cap (Right Slope - seamless Golden Sunset sky!)
    pv(pgt, pct, 4, [
        "W.......", "WW......", "WWW.....", "WWWW....",
        "WWWWW...", "BBBBBB..", "BBBBBBB.", "BBBBBBBB",
    ], {".": 10, "W": 15, "B": 4}, 10, "FT_FJ_R")
    # 5: Mt. Fuji Lower Slope Left
    pv(pgt, pct, 5, [
        ".......B", "......BB", ".....BBB", "....BBBB",
        "...BBBBB", "..BBBBBB", ".BBBBBBB", "BBBBBBBB",
    ], {".": 10, "B": 4}, 10, "FT_FJL2")
    # 6: Mt. Fuji Lower Slope Right
    pv(pgt, pct, 6, [
        "B.......", "BB......", "BBB.....", "BBBB....",
        "BBBBB...", "BBBBBB..", "BBBBBBB.", "BBBBBBBB",
    ], {".": 10, "B": 4}, 10, "FT_FJR2")
    # 7: Mt. Fuji Solid Body
    pv(pgt, pct, 7, ["BBBBBBBB"] * 8, {"B": 4}, 4, "FT_FJB")
    # 8: Dojo Wooden Pillar (Dark Red + Black trim)
    pv(pgt, pct, 8, [
        "KRRRRRRK", "KRRRRRRK", "KRRRRRRK", "KRRRRRRK",
        "KRRRRRRK", "KRRRRRRK", "KRRRRRRK", "KRRRRRRK",
    ], {"K": 1, "R": 6}, 1, "FT_PIL")
    # 9: Hanging Red Paper Lantern (seamless Golden Sunset sky, strictly 2 colors/row!)
    pv(pgt, pct, 9, [
        "...KK...", "..RRRR..", ".RRRRRR.", "RYYYYYYR",
        "RYYYYYYR", ".RRRRRR.", "..RRRR..", "...KK...",
    ], {".": 10, "K": 1, "R": 8, "Y": 11}, 10, "FT_LANT")
    # 10: Dojo Back Wall / Rail (Black/Gold Lattice)
    pv(pgt, pct, 10, [
        "YYYYYYYY", "KKKKKKKK", "K..YY..K", "K..YY..K",
        "K..YY..K", "K..YY..K", "KKKKKKKK", "YYYYYYYY",
    ], {".": 1, "K": 1, "Y": 10}, 1, "FT_RAIL")
    # 11: Wooden Dojo Floor Plank (Top Rim)
    pv(pgt, pct, 11, [
        "KKKKKKKK", "YYYYYYYY", "YYYYYYYY", "YYYYYYYK",
        "YYYYYYYK", "KKKKKKKK", "DDDDDDDD", "DDDDDDDD",
    ], {"K": 1, "Y": 11, "D": 10}, 1, "FT_FLR0")
    # 12: Wooden Dojo Floor Plank (Main Arena!)
    pv(pgt, pct, 12, [
        "DDDDDDDD", "DDDDDDDK", "DDDDDDDK", "DDDDDDDK",
        "KKKKKKKK", "DDDDDDDD", "DDDKDDDD", "DDDKDDDD",
    ], {"K": 1, "D": 10}, 1, "FT_FLR1")
    # 13: Solid Amber Sunset Band
    pv(pgt, pct, 13, ["YYYYYYYY"] * 8, {"Y": 10}, 10, "FT_GLOW")
    # 14: Dark Dojo Backdrop
    pv(pgt, pct, 14, ["........"] * 8, {".": 1}, 1, "FT_BLK")

    # Bank 2 Base Tiles
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "YYYYYYYY", "RRRRRRRR", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 11, "R": 8}, 1)

    # 16x16 Martial Artist Sprite Parts (Facing Right -> auto-mirrored for Facing Left!):
    up_idle_r = [
        ".....#####......",
        "....#######.....",
        "..#########.....",
        "....#####.......",
        ".....####.......",
        "....#######.....",
        "...#########....",
        "...####.#####...",
        "...####...###...",
        "...######.###...",
        "...#####........",
        "...######.......",
        "....######......",
        "....######......",
        "....######......",
        "...########.....",
    ]
    up_punch_r = [
        "......#####.....",
        ".....#######....",
        "...#########....",
        ".....#####......",
        "......####......",
        "....########....",
        "...#############",
        "...#############",
        "...######.......",
        "...######.......",
        "...######.......",
        "....######......",
        "....######......",
        "....######......",
        "....######......",
        "...########.....",
    ]
    up_guard_r = [
        ".....#####......",
        "....#######.....",
        "..#########.....",
        "....#####.##....",
        ".....####.###...",
        "....########....",
        "...#########....",
        "...#########....",
        "...########.....",
        "...#######......",
        "...#######......",
        "....######......",
        "....######......",
        "....######......",
        "....######......",
        "...########.....",
    ]
    lo_stance_r = [
        "...########.....",
        "...########.....",
        "...####.###.....",
        "..####..####....",
        "..####..####....",
        "..###....###....",
        "..###....###....",
        ".####....####...",
        ".###......###...",
        ".###......###...",
        ".###......###...",
        ".###......####..",
        "####......#####.",
        "####......#####.",
        "................",
        "................",
    ]
    lo_kick_r = [
        "...########.....",
        "...########.....",
        "...###########..",
        "..##############",
        "..##############",
        "..####....####..",
        "..####..........",
        "..####..........",
        "..###...........",
        "..###...........",
        "..###...........",
        "..###...........",
        ".####...........",
        ".####...........",
        "................",
        "................",
    ]
    lo_crouch = [
        "................",
        "................",
        "................",
        "....########....",
        "...##########...",
        "..############..",
        "..####....####..",
        "..###......###..",
        "..###......###..",
        ".####......####.",
        ".####......####.",
        "#####......#####",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_wave = [
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        ".######..######.",
        "######....######",
        "#####......#####",
        "#####..##..#####",
        "#####..##..#####",
        "#####......#####",
        "######....######",
        ".######..######.",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
    ]
    spr_spark = [
        ".......##.......",
        "....#..##..#....",
        "..#..######..#..",
        "...##########...",
        "..############..",
        ".####.####.####.",
        "#####..##..#####",
        "####........####",
        "#####..##..#####",
        ".####.####.####.",
        "..############..",
        "...##########...",
        "..#..######..#..",
        "....#..##..#....",
        ".......##.......",
        "................",
    ]

    sprites = [
        up_idle_r, mirror_h(up_idle_r),     # 0, 1 (pat 0, 4)
        up_punch_r, mirror_h(up_punch_r),   # 2, 3 (pat 8, 12)
        up_guard_r, mirror_h(up_guard_r),   # 4, 5 (pat 16, 20)
        lo_stance_r, mirror_h(lo_stance_r), # 6, 7 (pat 24, 28)
        lo_kick_r, mirror_h(lo_kick_r),     # 8, 9 (pat 32, 36)
        lo_crouch,                          # 10   (pat 40)
        spr_wave,                           # 11   (pat 44)
        spr_spark,                          # 12   (pat 48)
    ]
    sgt = bytearray()
    for sp in sprites:
        sgt.extend(encode_sprite_16x16(sp))

    with open(os.path.join(OUT_DIR, "ft_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "ft_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "ft_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "ft_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "ft_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built STRIKER VS Fighter assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_fighter_assets()
