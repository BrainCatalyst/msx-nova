#!/usr/bin/env python3
"""
PJ06 SOKOBAN 8x8 EDITION — MSX1 SCREEN 2 Asset Generator (Monotone + 3 Restrained Accents)
Generates build/soko_assets/soko8_pgt.bin, soko8_pct.bin (tiles 0..127), and soko8_sgt.bin (64B):
  - Calm Monochrome Architecture (Pure Black $01 + Soft Gray $0E + Crisp White $0F) for walls,
    viewport frame, UI chrome, and worker sprite — ZERO visual noise!
  - Color strictly reserved for the 3 puzzle semantics:
      * Amber/Gold ($0B/$0A) = Movable CRATE
      * Red ($08)            = Target GOAL
      * Emerald ($03/$02)    = LOCKED crate on goal
  - Zero TMS9918A color clash across every 8x8 tile.
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "soko_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile


def verify_8x8(rows, cmap, label):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    for ly, row in enumerate(rows):
        cols = {cmap[ch] for ch in row}
        if len(cols) > 2:
            raise ValueError(f"TMS9918A COLOR CLASH in {label} ly={ly}: {cols} row={row}")


def make_8x8_sprite(rows):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    out = bytearray(8)
    for y in range(8):
        b = 0
        for x in range(8):
            if rows[y][x] != ".":
                b |= 1 << (7 - x)
        out[y] = b
    return bytes(out)


def build_soko8_assets():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    # 0: VOID (pure calm black)
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)

    # 1: WALL (quiet monochrome architectural brick in Soft Gray $0E on Black $01)
    t_wall = [
        "GGGGGGGG",
        ".GGG.GGG",
        ".GGG.GGG",
        "........",
        "GG.GGG.G",
        "GG.GGG.G",
        "GG.GGG.G",
        "........",
    ]
    cmap_wall = {".": 1, "G": 14}
    verify_8x8(t_wall, cmap_wall, "WALL8")
    put_tile(pgt, pct, 1, t_wall, cmap_wall, 1)

    # 2: FLOOR (pure black with whisper-subtle single 1px dark-indigo center dot so room interior reads cleanly)
    t_floor = [
        "........",
        "........",
        "........",
        "...#....",
        "........",
        "........",
        "........",
        "........",
    ]
    cmap_floor = {".": 1, "#": 4}
    verify_8x8(t_floor, cmap_floor, "FLOOR8")
    put_tile(pgt, pct, 2, t_floor, cmap_floor, 1)

    # 3: GOAL (clean restrained Red $08 target diamond — no noisy cyan corners!)
    t_goal = [
        "........",
        "...RR...",
        "..RRRR..",
        ".RR..RR.",
        ".RR..RR.",
        "..RRRR..",
        "...RR...",
        "........",
    ]
    cmap_goal = {".": 1, "R": 8}
    verify_8x8(t_goal, cmap_goal, "GOAL8")
    put_tile(pgt, pct, 3, t_goal, cmap_goal, 1)

    # 4: BOX (warm Amber/Gold reinforced 8x8 crate — primary interactive accent!)
    t_box = [
        ".YYYYYY.",
        "YY....YY",
        "Y.Y..Y.Y",
        "Y..YY..Y",
        "D..DD..D",
        "D.D..D.D",
        "DD....DD",
        ".DDDDDD.",
    ]
    cmap_box = {".": 1, "Y": 11, "D": 10}
    verify_8x8(t_box, cmap_box, "BOX8")
    put_tile(pgt, pct, 4, t_box, cmap_box, 1)

    # 5: BOX_ON_GOAL (clean Emerald Green locked crate — unmistakable completion accent!)
    t_box_ok = [
        ".GGGGGG.",
        "GG....GG",
        "G.GGGG.G",
        "G.G..G.G",
        "M.M..M.M",
        "M.MMMM.M",
        "MM....MM",
        ".MMMMMM.",
    ]
    cmap_box_ok = {".": 1, "G": 3, "M": 2}
    verify_8x8(t_box_ok, cmap_box_ok, "BOX_OK8")
    put_tile(pgt, pct, 5, t_box_ok, cmap_box_ok, 1)

    # 6..11: Quiet 1px Hairline Monochrome Viewport Frame (Soft Gray $0E on Black $01)
    fc = {".": 1, "#": 14}
    put_tile(pgt, pct, 6,  ["........","........","........","########","........","........","........","........"], fc, 1)
    put_tile(pgt, pct, 7,  ["...#...."] * 8, fc, 1)
    put_tile(pgt, pct, 8,  ["........","........","........","...#####","...#....","...#....","...#....","...#...."], fc, 1)
    put_tile(pgt, pct, 9,  ["........","........","........","####....","...#....","...#....","...#....","...#...."], fc, 1)
    put_tile(pgt, pct, 10, ["...#....","...#....","...#....","...#####","........","........","........","........"], fc, 1)
    put_tile(pgt, pct, 11, ["...#....","...#....","...#....","####....","........","........","........","........"], fc, 1)

    with open(os.path.join(OUT_DIR, "soko8_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "soko8_pct.bin"), "wb") as f:
        f.write(pct)

    # 8x8 2-Layer Monochrome Worker Sprites (Layer 0: Crisp White $0F head/arms, Layer 1: Soft Gray $0E body/boots)
    d0 = [
        "..####..",
        ".######.",
        ".#.##.#.",
        "..####..",
        "#......#",
        "........",
        "........",
        "........",
    ]
    d1 = [
        "........",
        "........",
        "........",
        "........",
        ".######.",
        "..####..",
        "..#..#..",
        ".##..##.",
    ]
    u0 = [
        "..####..",
        ".######.",
        ".######.",
        "..####..",
        "#......#",
        "........",
        "........",
        "........",
    ]
    u1 = d1
    l0 = [
        "..####..",
        "#######.",
        ".#.####.",
        "..####..",
        "##......",
        "........",
        "........",
        "........",
    ]
    l1 = [
        "........",
        "........",
        "........",
        "........",
        "..####..",
        "..####..",
        ".##..#..",
        "##...##.",
    ]
    r0 = [row[::-1] for row in l0]
    r1 = [row[::-1] for row in l1]

    sgt = bytearray()
    for pat in [d0, d1, u0, u1, l0, l1, r0, r1]:
        sgt.extend(make_8x8_sprite(pat))
    assert len(sgt) == 64
    with open(os.path.join(OUT_DIR, "soko8_sgt.bin"), "wb") as f:
        f.write(sgt)
    print("Built Monotone+Accent soko8_pgt.bin, soko8_pct.bin, soko8_sgt.bin — 0 color clashes!")


if __name__ == "__main__":
    build_soko8_assets()
