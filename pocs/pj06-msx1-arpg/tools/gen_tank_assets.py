#!/usr/bin/env python3
"""
PJ06 WAVE 5 #3 — IRON PANZER: 3D TANK COMMAND (build/wave5_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets & 360-deg Trig LUTs:
  - Bank 2 Base Tiles (0..15): Blank, Armored Steel Console Divider
    (Tiles 16..51 = 6x6 48x48px live 360-deg Tactical Radar Scope rendered by Z80!)
    (Tiles 56..255 = 200 dynamic 4x8 Half-Width Command Console tiles!)
  - SGT (2x 16x16 HW Sprites -> max_spr/line <= 2):
      0: Armored Periscope Gun Sight Reticle (Emerald idle / Crimson LOCK!)
      1: 105mm Cannon Muzzle Flash Blast (Amber)
  - 360-deg Math LUTs (tk_trig.bin):
      * 256B SIN_TBL (signed -64..+64)
      * 256B COS_TBL (signed -64..+64)
      * 64B  RIDGE_H (Battlezone-style jagged horizon mountain ridge!)
"""
import math
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave5_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import save_font4_bin


def put_v(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def build_tank_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt2 = bytearray(16 * 8)
    pct2 = bytearray(16 * 8)
    put_v(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "TK_BLANK")
    # Armored Olive/Steel Console Divider
    put_v(pgt2, pct2, 1, [
        "GGGGGGGG", "EEEEEEEE", "DDDDDDDD", "........",
        "........", "........", "........", "........",
    ], {".": 1, "G": 14, "E": 3, "D": 2}, 1, "TK_BEZEL")

    # 16x16 HW Sprites:
    #   0: Stadiametric Mil-Dot Ballistic Drop Gun Sight Reticle
    #   1: 105mm Muzzle Flash Blast
    spr_ret = [
        ".......##.......",
        ".......##.......",
        "................",
        "....#......#....",
        "....#..##..#....",
        "................",
        "####..####..####",
        "##....#..#....##",
        "####..####..####",
        "................",
        "......####......",
        ".......##.......",
        ".....######.....",
        ".......##.......",
        "......####......",
        ".......##.......",
    ]
    spr_flash = [
        ".......##.......",
        "....#..##..#....",
        ".....######.....",
        "..#.########.#..",
        "...##########...",
        "..############..",
        ".##############.",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "......####......",
        "................",
        "................",
    ]
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_ret))
    sgt.extend(encode_sprite_16x16(spr_flash))

    # 256-entry signed SIN & COS tables scaled to -64..+64 (exact power-of-2 shift >> 6!)
    sin_tbl = bytes(int(round(64.0 * math.sin(i * 2.0 * math.pi / 256.0))) & 0xFF for i in range(256))
    cos_tbl = bytes(int(round(64.0 * math.cos(i * 2.0 * math.pi / 256.0))) & 0xFF for i in range(256))

    # Iconic Battlezone jagged triangular volcanic/mountain skyline (64 entries, 2..18px)
    ridge = bytearray()
    peaks = [(6, 15), (15, 11), (24, 18), (35, 12), (46, 16), (57, 13)]
    for i in range(64):
        h = 2
        for px, ph in peaks:
            d = min(abs(i - px), 64 - abs(i - px))
            h = max(h, ph - d * 2)
        ridge.append(h)

    with open(os.path.join(OUT_DIR, "tk_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "tk_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "tk_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "tk_sin.bin"), "wb") as f: f.write(sin_tbl)
    with open(os.path.join(OUT_DIR, "tk_cos.bin"), "wb") as f: f.write(cos_tbl)
    with open(os.path.join(OUT_DIR, "tk_ridge.bin"), "wb") as f: f.write(ridge)
    print(f"Built IRON PANZER 3D Tank assets (Bank2={len(pgt2)*2}B, SGT={len(sgt)}B, Trig/Ridge={len(sin_tbl)+len(cos_tbl)+len(ridge)}B)")


if __name__ == "__main__":
    build_tank_assets()
