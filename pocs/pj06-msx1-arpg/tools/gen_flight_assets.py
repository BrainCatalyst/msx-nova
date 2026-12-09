#!/usr/bin/env python3
"""
PJ06 WAVE 5 #1 — SKYLINE 86: MSX FLIGHT SIM (build/wave5_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for the Flight Simulator:
  - Bank 2 Base Tiles (0..15 = 128B): Blank, Cockpit Glareshield Bezel, Throttle Gauge Pips
  - Shared 4x8 Half-Width Avionics Font (512B, tiles 32..255 dynamic in Bank 2!)
  - SGT (2x 16x16 HW Sprites -> max_spr/line <= 2):
      0: Aircraft Center Horizon Reticle (-v-)
      1: ILS Flight Director Diamond (<>)
  - Math LUTs (fl_luts.bin):
      * 256B INV_Z_TBL (perspective reciprocal 2048 // max(10, z))
      * 64B  MOUNTAIN_H (scenic 360-deg horizon ridge profile)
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


def build_flight_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    # Bank 2 base tiles (0..15 = 128B)
    pgt2 = bytearray(16 * 8)
    pct2 = bytearray(16 * 8)
    put_v(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "FL_BLANK")
    # Cockpit Glareshield metallic bezel
    put_v(pgt2, pct2, 1, [
        "GGGGGGGG", "WWWWWWWW", "BBBBBBBB", "BBBBBBBB",
        "........", "........", "........", "........",
    ], {".": 1, "G": 14, "W": 15, "B": 4}, 1, "FL_GLARE")

    # 16x16 HW Sprites:
    #   0: Center Aircraft Pitch Reticle (Amber)
    #   1: ILS Flight Director Diamond (Cyan)
    spr_ret = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#####..##..#####",
        "....#..##..#....",
        "....#......#....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_ils = [
        "................",
        "................",
        "................",
        ".......##.......",
        "......#..#......",
        ".....#....#.....",
        "....#......#....",
        "...#........#...",
        "....#......#....",
        ".....#....#.....",
        "......#..#......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_ret))
    sgt.extend(encode_sprite_16x16(spr_ils))

    # Perspective Reciprocal LUT (256B): inv_z[z] = min(255, 2400 // max(10, z))
    inv_z = bytes(min(255, 2400 // max(10, z)) for z in range(256))

    # 360-degree scenic mountain silhouette height profile (64 entries, 0..18px)
    mtn = bytearray()
    for i in range(64):
        ang = i * 2.0 * math.pi / 64.0
        h = 5.0 + 5.5 * math.sin(ang * 3.0) + 3.5 * math.cos(ang * 5.0 + 0.7) + 2.5 * math.sin(ang * 9.0)
        mtn.append(max(2, min(16, int(round(h)))))

    with open(os.path.join(OUT_DIR, "fl_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "fl_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "fl_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "fl_invz.bin"), "wb") as f: f.write(inv_z)
    with open(os.path.join(OUT_DIR, "fl_mtn.bin"), "wb") as f: f.write(mtn)
    print(f"Built SKYLINE 86 Flight Sim assets (Bank2={len(pgt2)*2}B, SGT={len(sgt)}B, LUTs={len(inv_z)+len(mtn)}B)")


if __name__ == "__main__":
    build_flight_assets()
