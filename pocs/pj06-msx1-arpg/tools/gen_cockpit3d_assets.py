#!/usr/bin/env python3
"""
PJ06 WAVE 3 #1 — STAR VALKYRIE: HYPER INTERCEPTOR (build/wave3_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_cockpit3d.rom — First-Person Cockpit 3D Space Shooter
    - Bank 0 & Bank 1 (rows 0..15, 256x128px): 1-to-1 Bitmap Deep Space Viewport
      with angled fighter canopy struts + dynamic 3D perspective starfield + twin converging lasers!
    - Bank 2 (rows 16..23, 256x64px): Fighter Cockpit Instrument Dashboard with
      Crisp Non-Touching 6x7 Font, Segmented Shield/Energy Bars & 6x5 Live 3D Space Radar!
    - 16x16 Hardware Sprites: HUD Reticle, 4-Scale LOD 3D Enemy Fighters, 2-Frame Explosion, Plasma Bolt!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_16x16_spr
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def build_cockpit3d_assets():
    # ========================================================================
    # BANK 2 DASHBOARD TILESET (rows 16..23, 256x64px)
    #   0: VOID BLACK
    #   1..15: Cockpit Metallic Console Bezel & Segmented Gauge Tiles
    #   32..95: Crisp White ASCII ($0F)
    #   128..191: Crisp Soft Gray ASCII ($0E)
    #   200..229: 30 Dynamic Live 3D Radar Scope Tiles (6x5 = 48x40px, written at runtime!)
    # ========================================================================
    pgt2 = bytearray(2048)
    pct2 = bytearray(2048)

    put_chk(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "C3_VOID")
    stamp_crisp_font(pgt2, pct2, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt2, pct2, base_offset=96, fg_col=14, bg_col=1)

    # 1: Dashboard Top Metallic Glare Shield Bar (White bevel + Soft Gray hull + Deep Cobalt shadow)
    put_chk(pgt2, pct2, 1, [
        "........",
        "........",
        "WWWWWWWW",
        "GGGGGGGG",
        "GGGGGGGG",
        "BBBBBBBB",
        "........",
        "........",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "C3_BAR_H")

    # 2: Angled Left Canopy Strut Join (slanted down-right into dashboard, strictly <=2 colors/scanline!)
    put_chk(pgt2, pct2, 2, [
        "WW......",
        "WWW.....",
        "WWWW....",
        "GGGGGG..",
        "GGGGGGG.",
        "GGGGGGGG",
        "BBBBBBBB",
        "........",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "C3_STRUT_L")

    # 3: Angled Right Canopy Strut Join (mirror of 2)
    put_chk(pgt2, pct2, 3, [
        "......WW",
        ".....WWW",
        "....WWWW",
        "..GGGGGG",
        ".GGGGGGG",
        "GGGGGGGG",
        "BBBBBBBB",
        "........",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "C3_STRUT_R")

    # 4: Vertical Panel Divider (Deep Cobalt $04 hairline)
    put_chk(pgt2, pct2, 4, ["...#...."] * 8, {".": 1, "#": 4}, 1, "C3_DIV_V")

    # 5: Shield Gauge Segment FULL (Crisp Cyan $07 vertical LED pips!)
    put_chk(pgt2, pct2, 5, [
        "........",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        "........",
        "........",
    ], {".": 1, "#": 7}, 1, "C3_SHD_FULL")

    # 6: Shield Gauge Segment CRITICAL (Crimson $08 warning LEDs!)
    put_chk(pgt2, pct2, 6, [
        "........",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        "........",
        "........",
    ], {".": 1, "#": 8}, 1, "C3_SHD_CRIT")

    # 7: Energy / Laser Gauge Segment FULL (Warm Amber $0B LEDs!)
    put_chk(pgt2, pct2, 7, [
        "........",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        ".##..##.",
        "........",
        "........",
    ], {".": 1, "#": 11}, 1, "C3_ENG_FULL")

    # 8: Gauge Segment EMPTY (Subtle dim Deep Cobalt $04 off-LED pips matching filled rhythm)
    put_chk(pgt2, pct2, 8, [
        "........",
        "........",
        ".##..##.",
        "........",
        ".##..##.",
        "........",
        "........",
        "........",
    ], {".": 1, "#": 4}, 1, "C3_BAR_EMP")

    # 9: Radar Frame Corner/Top/Bottom subtle border tiles
    put_chk(pgt2, pct2, 9, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 2}, 1, "C3_RAD_H")
    put_chk(pgt2, pct2, 10, ["...#...."] * 8, {".": 1, "#": 2}, 1, "C3_RAD_V")

    # 11: LOCK-ON Red Warning Indicator Block
    put_chk(pgt2, pct2, 11, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 8}, 1, "C3_LOCK_LED")

    # 12: SCAN Emerald Standby Indicator Block
    put_chk(pgt2, pct2, 12, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 3}, 1, "C3_SCAN_LED")

    # ========================================================================
    # 16x16 HARDWARE SPRITES (VDP Reg 1 = $E2, 8 patterns = 256B!)
    #   pat 0 (*4=0):  HUD Center Targeting Gunsight Reticle
    #   pat 1 (*4=4):  Enemy Fighter LOD 0 (Distant 4x4 bogey)
    #   pat 2 (*4=8):  Enemy Fighter LOD 1 (Approaching 8x6 dual-wing silhouette)
    #   pat 3 (*4=12): Enemy Fighter LOD 2 (Medium 12x10 Viper interceptor)
    #   pat 4 (*4=16): Enemy Fighter LOD 3 (Close-up 16x14 heavy dual-wing fighter!)
    #   pat 5 (*4=20): Explosion Burst Frame 0 (Tight bright plasma core)
    #   pat 6 (*4=24): Explosion Burst Frame 1 (Expanding shrapnel ring)
    #   pat 7 (*4=28): 3D Incoming Enemy Plasma Bolt (Glowing energy orb)
    # ========================================================================
    sp_ret = [
        "....#......#....",
        "...#........#...",
        "..#..........#..",
        ".#............#.",
        "#..............#",
        "................",
        "......#..#......",
        ".......##.......",
        ".......##.......",
        "......#..#......",
        "................",
        "#..............#",
        ".#............#.",
        "..#..........#..",
        "...#........#...",
        "....#......#....",
    ]
    sp_lod0 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......##.......",
        ".....######.....",
        ".....######.....",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sp_lod1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "....#..##..#....",
        "....#.####.#....",
        "....########....",
        "....########....",
        "....#.####.#....",
        "....#......#....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sp_lod2 = [
        "................",
        "................",
        "................",
        "..##........##..",
        "..##...##...##..",
        "..##..####..##..",
        "..##.######.##..",
        "..############..",
        "..###.####.###..",
        "..##..####..##..",
        "..##...##...##..",
        "..##........##..",
        "................",
        "................",
        "................",
        "................",
    ]
    sp_lod3 = [
        "................",
        "##............##",
        "###..........###",
        "###....##....###",
        "###...####...###",
        "###..######..###",
        "####.######.####",
        "################",
        "################",
        "####.##..##.####",
        "###..######..###",
        "###...####...###",
        "###....##....###",
        "###..........###",
        "##............##",
        "................",
    ]
    sp_exp0 = [
        "................",
        "................",
        ".......##.......",
        "....#..##..#....",
        ".....######.....",
        "...##########...",
        "....########....",
        "..############..",
        "..############..",
        "....########....",
        "...##########...",
        ".....######.....",
        "....#..##..#....",
        ".......##.......",
        "................",
        "................",
    ]
    sp_exp1 = [
        "..#..........#..",
        "....#..##..#....",
        ".....#....#.....",
        ".#....#..#....#.",
        "...#........#...",
        "....#..##..#....",
        "##...#....#...##",
        "....#......#....",
        "....#......#....",
        "##...#....#...##",
        "....#..##..#....",
        "...#........#...",
        ".#....#..#....#.",
        ".....#....#.....",
        "....#..##..#....",
        "..#..........#..",
    ]
    sp_bolt = [
        "................",
        "................",
        "................",
        "................",
        "......####......",
        ".....######.....",
        "....###..###....",
        "....##.##.##....",
        "....##.##.##....",
        "....###..###....",
        ".....######.....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
    ]

    sgt = b"".join(make_16x16_spr(s) for s in [
        sp_ret, sp_lod0, sp_lod1, sp_lod2, sp_lod3, sp_exp0, sp_exp1, sp_bolt
    ])

    # Pre-baked 256-byte Reciprocal Perspective Table: INV_Z_TBL[z] = min(255, int(1920 / max(12, z)))
    # Used for fast Z80 3D perspective projection: screen_off = (world_coord * INV_Z_TBL[z]) >> 6!
    inv_z = bytes(min(255, int(6400 // max(25, z))) for z in range(256))

    with open(os.path.join(OUT_DIR, "c3_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "c3_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "c3_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "c3_invz.bin"), "wb") as f: f.write(inv_z)
    print(f"Built STAR VALKYRIE cockpit 3D assets (Bank2 PGT/PCT=4KB, SGT={len(sgt)}B, INV_Z=256B, 0 clashes!)")


if __name__ == "__main__":
    build_cockpit3d_assets()
