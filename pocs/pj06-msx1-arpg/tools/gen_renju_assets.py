#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#2) — RENJU 8x8 (15x15 Board) MSX1 SCREEN 2 Asset Generator
Generates 48 crisp 8x8 BG tiles (384B PGT + 384B PCT) and 2 hardware sprites:
  - Authentic Kaya-wood board (Dark Yellow 0x0A background + jet black 0x01 grid lines)
    — 1 intersection = 1x1 (8x8px) tile -> entire 15x15 (225 intersections) fits in 120x120px!
  - Zero TMS9918A color clash:
      Tiles 0..9: Empty board intersections (center +, 4 corners, 4 edges, hoshi star point)
      Tile 10: Black stone (7x7 crisp black circle on wood, 0x1A)
      Tile 11: White stone (6x6 white/gray circle w/ vertical black line stubs at top/bottom, strictly 2 colors/line!)
      Tile 12: Winning 5-in-a-row Black stone highlight (Cyan rim / black core on wood)
      Tile 13: Winning 5-in-a-row White stone highlight (Red/White highlight on wood)
      Tiles 14..15: Board outer vertical wood frame & backdrop
      Tiles 16..30: Crisp Column Labels 'A'..'O' (placed right beneath row 14!)
      Tiles 31..43: Side panel large Black/White emblems, turn star, dividers
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "renju_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def bits_from_art(rows):
    out = bytearray()
    for r in rows:
        b = 0
        for i, ch in enumerate(r[:8]):
            if ch != '.':
                b |= (0x80 >> i)
        out.append(b)
    return bytes(out)

def build_renju_assets():
    pgt = bytearray(512)  # 64 tiles x 8B
    pct = bytearray(512)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    WOOD_BLK = 0x1A  # Black line on Kaya Dark Yellow (0x0A)
    WOOD_WHT = 0xFA  # Pure White on Dark Yellow
    WOOD_SHD = 0xEA  # Subtle Gray shade on Dark Yellow

    # --- Board Empty Intersections (0..9) ---
    # 0: Center cross '+'
    set_t(0, [
        "...#....",
        "...#....",
        "...#....",
        "########",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 1: Top-Left corner
    set_t(1, [
        "........",
        "........",
        "........",
        "...#####",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 2: Top-Right corner
    set_t(2, [
        "........",
        "........",
        "........",
        "####....",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 3: Bottom-Left corner
    set_t(3, [
        "...#....",
        "...#....",
        "...#....",
        "...#####",
        "........",
        "........",
        "........",
        "........",
    ], WOOD_BLK)
    # 4: Bottom-Right corner
    set_t(4, [
        "...#....",
        "...#....",
        "...#....",
        "####....",
        "........",
        "........",
        "........",
        "........",
    ], WOOD_BLK)
    # 5: Top edge 'T'
    set_t(5, [
        "........",
        "........",
        "........",
        "########",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 6: Bottom edge '┴'
    set_t(6, [
        "...#....",
        "...#....",
        "...#....",
        "########",
        "........",
        "........",
        "........",
        "........",
    ], WOOD_BLK)
    # 7: Left edge '├'
    set_t(7, [
        "...#....",
        "...#....",
        "...#....",
        "...#####",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 8: Right edge '┤'
    set_t(8, [
        "...#....",
        "...#....",
        "...#....",
        "####....",
        "...#....",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)
    # 9: Star point (Hoshi / Tengen)
    set_t(9, [
        "...#....",
        "...#....",
        "..###...",
        "########",
        "..###...",
        "...#....",
        "...#....",
        "...#....",
    ], WOOD_BLK)

    # --- Stones (10..13) ---
    # 10: Black Stone (crisp 7x7 circle centered on intersection, 0x1A)
    set_t(10, [
        "..###...",
        ".#####..",
        "#######.",
        "#######.",
        "#######.",
        ".#####..",
        "..###...",
        "...#....",
    ], WOOD_BLK)

    # 11: White Stone (crisp 6x6 white/gray circle, strictly 2 colors per scanline!)
    set_t(11, [
        "..###...",
        ".#####..",
        "#######.",
        "#######.",
        "#######.",
        ".#####..",
        "..###...",
        "...#....",
    ], [WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_SHD, WOOD_SHD, WOOD_BLK])

    # 12: Winning 5-in-a-row Black Stone Highlight (bright red/black pulse ring on wood)
    set_t(12, [
        "..###...",
        ".#...#..",
        "#.###.#.",
        "#.###.#.",
        "#.###.#.",
        ".#...#..",
        "..###...",
        "........",
    ], [0x8A, 0x1A, 0x1A, 0x1A, 0x1A, 0x1A, 0x8A, 0x1A])

    # 13: Winning 5-in-a-row White Stone Highlight (bright cyan/white on wood)
    set_t(13, [
        "..###...",
        ".#####..",
        "#######.",
        "##...##.",
        "#######.",
        ".#####..",
        "..###...",
        "........",
    ], [0x7A, 0xFA, 0xFA, 0x8A, 0xFA, 0xFA, 0x7A, 0x1A])

    # --- Backdrop & Borders (14..15) ---
    # 14: Dark tabletop backdrop with subtle corner dot
    set_t(14, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        ".......#",
    ], 0x41)

    # 15: Vertical wooden board trim
    set_t(15, [
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
    ], 0x61)

    # --- Column Labels 'A'..'O' (16..30) ---
    COLS_AO = [
        ["........", "..###...", ".#...#..", ".#####..", ".#...#..", ".#...#..", "........", "........"], # A
        ["........", ".####...", ".#...#..", ".####...", ".#...#..", ".####...", "........", "........"], # B
        ["........", "..###...", ".#...#..", ".#......", ".#...#..", "..###...", "........", "........"], # C
        ["........", ".####...", ".#...#..", ".#...#..", ".#...#..", ".####...", "........", "........"], # D
        ["........", ".#####..", ".#......", ".####...", ".#......", ".#####..", "........", "........"], # E
        ["........", ".#####..", ".#......", ".####...", ".#......", ".#......", "........", "........"], # F
        ["........", "..###...", ".#......", ".#..##..", ".#...#..", "..####..", "........", "........"], # G
        ["........", ".#...#..", ".#...#..", ".#####..", ".#...#..", ".#...#..", "........", "........"], # H
        ["........", "..###...", "...#....", "...#....", "...#....", "..###...", "........", "........"], # I
        ["........", "...###..", "....#...", "....#...", ".#..#...", "..##....", "........", "........"], # J
        ["........", ".#...#..", ".#..#...", ".###....", ".#..#...", ".#...#..", "........", "........"], # K
        ["........", ".#......", ".#......", ".#......", ".#......", ".#####..", "........", "........"], # L
        ["........", ".#...#..", ".##.##..", ".#.#.#..", ".#...#..", ".#...#..", "........", "........"], # M
        ["........", ".#...#..", ".##..#..", ".#.#.#..", ".#..##..", ".#...#..", "........", "........"], # N
        ["........", "..###...", ".#...#..", ".#...#..", ".#...#..", "..###...", "........", "........"], # O
    ]
    for i, art in enumerate(COLS_AO):
        set_t(16 + i, art, 0xE1)

    # --- Side Panel Emblems & Markers (32..43) ---
    def set_2x2(base_tid, art16, col_rows_16):
        tl = [art16[r][0:8] for r in range(0, 8)]
        tr = [art16[r][8:16] for r in range(0, 8)]
        bl = [art16[r][0:8] for r in range(8, 16)]
        br = [art16[r][8:16] for r in range(8, 16)]
        set_t(base_tid + 0, tl, col_rows_16[0:8])
        set_t(base_tid + 1, tr, col_rows_16[0:8])
        set_t(base_tid + 2, bl, col_rows_16[8:16])
        set_t(base_tid + 3, br, col_rows_16[8:16])

    BLK_EMB = [
        "................",
        "....########....",
        "..###......###..",
        ".##..........##.",
        ".#............#.",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        ".#............#.",
        ".##..........##.",
        "..###......###..",
        "....########....",
        "................",
    ]
    WHT_EMB = [
        "................",
        "....########....",
        "..############..",
        ".##############.",
        ".##############.",
        "################",
        "################",
        "################",
        "################",
        "################",
        "################",
        ".##############.",
        ".##############.",
        "..############..",
        "....########....",
        "................",
    ]
    set_2x2(32, BLK_EMB, [0x71]*16)              # 32..35: Black Player Emblem
    set_2x2(36, WHT_EMB, [0xF1]*12 + [0xE1]*4)   # 36..39: White Player Emblem

    # 40: Active turn diamond star (Light Yellow)
    set_t(40, [
        "........",
        "...##...",
        "..####..",
        ".######.",
        "..####..",
        "...##...",
        "........",
        "........",
    ], 0xB1)

    # 41: Horizontal divider bar
    set_t(41, [
        "........",
        "........",
        "........",
        "########",
        "........",
        "........",
        "........",
        "........",
    ], 0x41)

    # 42: Mini 8x8 Forbidden 'X' badge (for side panel)
    set_t(42, [
        ".##..##.",
        "..####..",
        "...##...",
        "..####..",
        ".##..##.",
        "........",
        "........",
        "........",
    ], 0x81)

    # --- Hardware Sprites (8x8): Cursor Box + Last-Move Dot ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: 8x8 Crisp Corner Cursor Box
    set_spr(0, [
        "##....##",
        "#......#",
        "........",
        "........",
        "........",
        "........",
        "#......#",
        "##....##",
    ])
    # 1: 8x8 Forbidden 'X' Cursor (when Black hovers over 3-3 / 4-4 / 6+ cell!)
    set_spr(1, [
        "##....##",
        ".##..##.",
        "..####..",
        "...##...",
        "...##...",
        "..####..",
        ".##..##.",
        "##....##",
    ])
    # 2: Last-Move Center Marker Dot (crisp 2x2 center square on 7x7 stone)
    set_spr(2, [
        "........",
        "........",
        "..###...",
        "..#.#...",
        "..###...",
        "........",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "renju_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "renju_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "renju_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Renju 8x8 assets (43 tiles + 3 sprites) in build/renju_assets/")

if __name__ == "__main__":
    build_renju_assets()
