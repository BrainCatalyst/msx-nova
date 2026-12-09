#!/usr/bin/env python3
"""
PJ06 WAVE 4 #4 (UPGRADED HD) — METRO TYCOON: 24-SPACE BOARD GAME (build/wave4_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 compact base graphics (tiles 0..54 = 440B/bank),
leaving tiles 56..255 (200 tiles per VRAM bank!) completely free for 4x8 Half-Width HD Text:
  - Tiles 0..15: Blank, Brass Divider, Grid Hairlines, 6 District Color Banners, Owner Badges (P1/CPU), House Pips (Lv1..3)
  - Tiles 16..39: 6 Rounded 16x16 White/Black Die Faces (1..6 pips, 4 tiles each = 24 tiles!)
  - Tiles 40..46: District & Corner Header Right-End Caps (7 tiles)
  - Tiles 47..54: Sleek Center Plaza Box Frame (TL, T, TR, L, R, BL, B, BR = 8 tiles)
  - SGT (16x16 HW Sprites):
      0: P1 Pawn (Cyan glossy piece)
      1: CPU Pawn (Crimson crowned piece)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import save_font4_bin


def put_v(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def build_die_face(dots):
    g = [["." for _ in range(16)] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if (x in (0, 15) and y in (0, 15)):
                continue
            g[y][x] = "W"
    for cx, cy in dots:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    g[cy + dy][cx + dx] = "."
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(g[ty + r][tx:tx + 8]) for r in range(8)])
    return tiles


def build_boardgame_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt = bytearray(56 * 8)
    pct = bytearray(56 * 8)

    # 0..3: Blank, Brass Divider, Right/Left 1px Grid Hairlines
    put_v(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "BG_BLANK")
    put_v(pgt, pct, 1, [
        "........", "YYYYYYYY", "GGGGGGGG", "BBBBBBBB",
        "........", "........", "........", "........",
    ], {".": 1, "Y": 10, "G": 14, "B": 4}, 1, "BG_DIV")
    put_v(pgt, pct, 2, [".......#"] * 8, {".": 1, "#": 4}, 1, "BG_VRIGHT")
    put_v(pgt, pct, 3, ["#......."] * 8, {".": 1, "#": 4}, 1, "BG_VLEFT")

    # 4..10: District & Special Corner Header Bars + 40..46 Right-End Caps
    dist_cols = [
        (4, 3,  "DIST_EMERALD"),
        (5, 7,  "DIST_CYAN"),
        (6, 11, "DIST_AMBER"),
        (7, 13, "DIST_MAGENTA"),
        (8, 9,  "DIST_CRIMSON"),
        (9, 10, "DIST_GOLD"),
        (10, 14, "DIST_SPECIAL"),
    ]
    for tid, col, nm in dist_cols:
        put_v(pgt, pct, tid, [
            "########", "........", "CCCCCCCC", "CCCCCCCC",
            "CCCCCCCC", "CCCCCCCC", "........", "........",
        ], {".": 1, "#": 4, "C": col}, 1, nm)
        put_v(pgt, pct, 40 + (tid - 4), [
            "########", ".......#", "CCCCCCC.", "CCCCCCC.",
            "CCCCCCC.", "CCCCCCC.", ".......#", ".......#",
        ], {".": 1, "#": 4, "C": col}, 1, nm + "_END")

    # 11..12: Owner Badges (P1 Cyan '1', CPU Crimson 'C')
    put_v(pgt, pct, 11, [
        "########", ".CCCCCC.", ".CC.CCC.", ".C..CCC.",
        ".CC.CCC.", ".C...CC.", ".CCCCCC.", "........",
    ], {".": 1, "#": 4, "C": 7}, 1, "OWN_P1")
    put_v(pgt, pct, 12, [
        "########", ".RRRRRR.", ".RR..RR.", ".R.RRRR.",
        ".R.RRRR.", ".RR..RR.", ".RRRRRR.", "........",
    ], {".": 1, "#": 4, "R": 9}, 1, "OWN_CPU")

    # 13..15: House Upgrade Pips (1, 2, 3 Hotel)
    put_v(pgt, pct, 13, [
        "########", "........", "...Y....", "..YYY...",
        "..YYY...", "..YYY...", "........", "........",
    ], {".": 1, "#": 4, "Y": 10}, 1, "HOUSE_1")
    put_v(pgt, pct, 14, [
        "########", "........", ".Y...Y..", "YYY.YYY.",
        "YYY.YYY.", "YYY.YYY.", "........", "........",
    ], {".": 1, "#": 4, "Y": 10}, 1, "HOUSE_2")
    put_v(pgt, pct, 15, [
        "########", "..WWWW..", ".WWWWWW.", ".W.WW.W.",
        ".WWWWWW.", ".W.WW.W.", "........", "........",
    ], {".": 1, "#": 4, "W": 15}, 1, "HOTEL_3")

    # 16..39: 6 Rounded 16x16 Die Faces (1..6 pips, 4 tiles each!)
    die_pips = [
        [(8, 8)],
        [(4, 4), (11, 11)],
        [(4, 4), (8, 8), (11, 11)],
        [(4, 4), (11, 4), (4, 11), (11, 11)],
        [(4, 4), (11, 4), (8, 8), (4, 11), (11, 11)],
        [(4, 4), (11, 4), (4, 8), (11, 8), (4, 11), (11, 11)],
    ]
    for face_i, pips in enumerate(die_pips):
        sub4 = build_die_face(pips)
        for q, g8 in enumerate(sub4):
            put_v(pgt, pct, 16 + face_i * 4 + q, g8, {".": 1, "W": 15}, 1, f"DIE_{face_i+1}_{q}")

    # 47..54: Sleek Steel-Blue Center Plaza Box Frame
    put_v(pgt, pct, 47, ["........",".#######",".#######",".##.....",".##.....",".##.....",".##.....",".##....."], {".": 1, "#": 5}, 1, "BOX_TL")
    put_v(pgt, pct, 48, ["........","########","########","........","........","........","........","........"], {".": 1, "#": 5}, 1, "BOX_T")
    put_v(pgt, pct, 49, ["........","#######.","#######.",".....##.",".....##.",".....##.",".....##.",".....##."], {".": 1, "#": 5}, 1, "BOX_TR")
    put_v(pgt, pct, 50, [".##....."] * 8, {".": 1, "#": 5}, 1, "BOX_L")
    put_v(pgt, pct, 51, [".....##."] * 8, {".": 1, "#": 5}, 1, "BOX_R")
    put_v(pgt, pct, 52, [".##.....",".##.....",".##.....",".##.....",".##.....",".#######",".#######","........"], {".": 1, "#": 5}, 1, "BOX_BL")
    put_v(pgt, pct, 53, ["........","........","........","........","........","########","########","........"], {".": 1, "#": 5}, 1, "BOX_B")
    put_v(pgt, pct, 54, [".....##.",".....##.",".....##.",".....##.",".....##.","#######.","#######.","........"], {".": 1, "#": 5}, 1, "BOX_BR")

    # 16x16 Hardware Pawn Sprites (2 sprites -> max_spr/line <= 2!)
    spr_p1 = [
        ".....######.....", "....########....", "....##....##....", "....########....",
        ".....######.....", "......####......", ".....######.....", "....########....",
        "....########....", "...##########...", "..############..", ".##############.",
        ".##############.", "..############..", "................", "................",
    ]
    spr_cpu = [
        "..##..####..##..", "..############..", "...##########...", "....########....",
        ".....######.....", ".....######.....", "....########....", "....########....",
        "...##########...", "..############..", ".##############.", ".##############.",
        ".##############.", "..############..", "................", "................",
    ]
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_p1))
    sgt.extend(encode_sprite_16x16(spr_cpu))

    with open(os.path.join(OUT_DIR, "bg_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bg_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bg_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built UPGRADED HD METRO TYCOON assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B, 0 clashes!)")


if __name__ == "__main__":
    build_boardgame_assets()
