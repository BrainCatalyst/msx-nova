#!/usr/bin/env python3
"""
PJ06 WAVE 5 #2 — HARBOR MASTER: MSX SHIP SIM (build/wave5_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for the Maritime Bridge Simulator:
  - Bank 2 Base Tiles (0..15): Blank, Brass Bridge Console Divider
  - Reuses shared 4x8 Half-Width Font (font4x8.bin) & fl_invz.bin perspective LUT!
  - SGT (2x 16x16 HW Sprites -> max_spr/line <= 2):
      0: Bridge Bow Sight Marker (White/Amber)
      1: Berth Target Bearing Caret (Cyan)
  - Coastal Headland Silhouette LUT (sh_coast.bin, 64B)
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


def build_ship_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt2 = bytearray(16 * 8)
    pct2 = bytearray(16 * 8)
    put_v(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "SH_BLANK")
    # Brass Nautical Bridge Console Bezel
    put_v(pgt2, pct2, 1, [
        "YYYYYYYY", "WWWWWWWW", "GGGGGGGG", "BBBBBBBB",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 10, "W": 15, "G": 14, "B": 4}, 1, "SH_BEZEL")

    # 16x16 HW Sprites:
    #   0: Bow Center Heading Sight (Amber)
    #   1: Berth Target Bearing Caret (Cyan)
    spr_bow = [
        ".......##.......",
        ".......##.......",
        "......####......",
        "................",
        "....#......#....",
        "....#......#....",
        "....########....",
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
    spr_brg = [
        "................",
        ".......##.......",
        "......####......",
        ".....##..##.....",
        "....##....##....",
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
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_bow))
    sgt.extend(encode_sprite_16x16(spr_brg))

    # 360-degree Coastal Island / Harbor Headland Silhouette (64 entries, 2..12px)
    coast = bytearray()
    for i in range(64):
        ang = i * 2.0 * math.pi / 64.0
        h = 4.0 + 4.0 * math.cos(ang * 2.0) + 3.0 * math.sin(ang * 5.0 + 1.1)
        coast.append(max(2, min(11, int(round(h)))))

    with open(os.path.join(OUT_DIR, "sh_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "sh_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "sh_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "sh_coast.bin"), "wb") as f: f.write(coast)
    print(f"Built HARBOR MASTER Ship Sim assets (Bank2={len(pgt2)*2}B, SGT={len(sgt)}B, Coast={len(coast)}B)")


if __name__ == "__main__":
    build_ship_assets()
