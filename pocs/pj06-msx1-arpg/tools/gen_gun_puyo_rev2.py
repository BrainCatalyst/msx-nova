#!/usr/bin/env python3
"""
Rev 2 Asset Generator for Gunpey (Minimalist High-Contrast Monochrome + Uniform Lit Glow)
and Puyo Puyo (Full 4-Way Quadrant Blob Connection — 64 tiles 32..95).
Writes directly to build/col_gun_assets/{gun,puyo}_{pgt,pct,sgt}.bin while preserving Columns.
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "col_gun_assets")
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, put_16x16, encode_sprite_16x16


# ============================================================================
# 1. GUNPEY REV 2: MINIMALIST MONOCHROME HIGH-CONTRAST + UNIFORM LIT GLOW
#    - Empty socket: Pure Black(1) with subtle 1px Dark-Blue/Gray corner pin
#    - Normal panels (5..20): Pure Black(1) bg + Crisp Bold 4px Pure White(15) lines!
#    - Lit Phase 0 (21..36): UNIFORM Pure Black(1) bg + Extra-Bold 5px Bright Yellow(11)!
#    - Lit Phase 1 (37..52): UNIFORM Pure Black(1) bg + Extra-Bold 5px Pure White(15)!
#    - Preview (53..68): Pure Black(1) bg + Thin 2px Dotted Gray(14) lines!
#    - Rails (69..72): Clean Minimalist Gray(14) normal -> Bright Yellow(11) when Lit!
# ============================================================================
def make_gunpey_mono(kind, mode):
    grid = [["." for _ in range(16)] for _ in range(16)]

    def plot(x, y):
        if 0 <= x < 16 and 0 <= y < 16:
            grid[y][x] = "L"

    # Line thickness: norm = [-1,0,1,2] (crisp bold 4px!), lit = [-2,-1,0,1,2] (blazing 5px!), prev = [0,1] (thin dotted)
    if mode == "norm":
        offsets = (-1, 0, 1, 2)
    elif mode in ("lit0", "lit1"):
        offsets = (-2, -1, 0, 1, 2)
    else:  # prev
        offsets = (0, 1)

    if kind == 1:  # '/' : (0,15) -> (15,0)
        for x in range(16):
            y = 15 - x
            for dy in offsets:
                plot(x, y + dy)
        # Lock exact corner pixels for unbroken diagonal join
        for x, y in ((0,15),(0,14),(1,15),(15,0),(15,1),(14,0)):
            plot(x, y)
    elif kind == 2:  # '\' : (0,0) -> (15,15)
        for x in range(16):
            y = x
            for dy in offsets:
                plot(x, y + dy)
        for x, y in ((0,0),(0,1),(1,0),(15,15),(15,14),(14,15)):
            plot(x, y)
    elif kind == 3:  # '^' : (0,15) -> (7..8,7) -> (15,15)
        for x in range(8):
            y = 15 - x
            for dy in offsets:
                plot(x, y + dy)
        for x in range(8, 16):
            y = x
            for dy in offsets:
                plot(x, y + dy)
        for x, y in ((0,15),(0,14),(1,15),(15,15),(15,14),(14,15)):
            plot(x, y)
    elif kind == 4:  # 'v' : (0,0) -> (7..8,8) -> (15,0)
        for x in range(8):
            y = x
            for dy in offsets:
                plot(x, y + dy)
        for x in range(8, 16):
            y = 15 - x
            for dy in offsets:
                plot(x, y + dy)
        for x, y in ((0,0),(0,1),(1,0),(15,0),(15,1),(14,0)):
            plot(x, y)

    if mode == "prev":
        for y in range(16):
            for x in range(16):
                if grid[y][x] == "L" and ((x + y) & 1):
                    grid[y][x] = "."
        cmap = {".": 1, "L": 14}
    elif mode == "norm":
        cmap = {".": 1, "L": 15}   # Pure White on Pure Black!
    elif mode == "lit0":
        cmap = {".": 1, "L": 11}   # Uniform Blazing Gold on Pure Black!
    elif mode == "lit1":
        cmap = {".": 1, "L": 15}   # Uniform Blazing 5px White Flash on Pure Black!
    else:
        raise ValueError(mode)

    return ["".join(r) for r in grid], cmap, 1


def build_gunpey_rev2():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)

    # 1..4: Minimalist Empty Socket — Pure Black with tiny 1px corner grid dots ONLY
    empty_sock = ["." * 16 for _ in range(16)]
    empty_sock[0]  = "#..............#"
    empty_sock[15] = "#..............#"
    put_16x16(pgt, pct, 1, empty_sock, {".": 1, "#": 4}, 1)

    # 5..20: Normal Crisp White 4px Panels
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_mono(k, "norm")
        put_16x16(pgt, pct, 5 + (k - 1) * 4, g, cm, dbg)

    # 21..36: Uniform Blazing Gold 5px Lit Phase 0
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_mono(k, "lit0")
        put_16x16(pgt, pct, 21 + (k - 1) * 4, g, cm, dbg)

    # 37..52: Uniform Blazing White 5px Lit Phase 1
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_mono(k, "lit1")
        put_16x16(pgt, pct, 37 + (k - 1) * 4, g, cm, dbg)

    # 53..68: Preview Thin Dotted Gray Panels
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_mono(k, "prev")
        put_16x16(pgt, pct, 53 + (k - 1) * 4, g, cm, dbg)

    # 69..72: Minimalist Terminal Rails (Normal Gray -> Lit Gold)
    rail_l = ["....##..","....####","....##..","....##..","....##..","....##..","....##..","....##.."]
    rail_r = ["..##....","####....","..##....","..##....","..##....","..##....","..##....","..##...."]
    put_tile(pgt, pct, 69, rail_l, {".": 1, "#": 14}, 1)
    put_tile(pgt, pct, 70, rail_r, {".": 1, "#": 14}, 1)
    put_tile(pgt, pct, 71, rail_l, {".": 1, "#": 11}, 1)
    put_tile(pgt, pct, 72, rail_r, {".": 1, "#": 11}, 1)

    # 73..75: Top Bar (Clean Gray normal, Red danger) & Bottom Preview Marker
    put_tile(pgt, pct, 73, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 14}, 1)
    put_tile(pgt, pct, 74, ["........","########","##.##.##",".#######","##.##.##","########","........","........"], {".": 1, "#": 8}, 1)
    put_tile(pgt, pct, 75, ["........","........","........","..####..","........","........","........","........"], {".": 1, "#": 14}, 1)

    # 76..79: Crisp Monochrome 8x8 Legend Icons (White on Black)
    put_tile(pgt, pct, 76, ["......##",".....###","....###.","...###..","..###...",".###....","###.....","##......"], {".": 1, "#": 15}, 1)
    put_tile(pgt, pct, 77, ["##......","###.....",".###....","..###...","...###..","....###.",".....###","......##"], {".": 1, "#": 15}, 1)
    put_tile(pgt, pct, 78, ["........","........","........","...##...","..####..",".######.","###..###","##....##"], {".": 1, "#": 15}, 1)
    put_tile(pgt, pct, 79, ["##....##","###..###",".######.","..####..","...##...","........","........","........"], {".": 1, "#": 15}, 1)

    # 16x16 Crisp Open-Corner Swap Cursor Sprites (keeps white diagonal lines 100% unobstructed!)
    cur_top = [
        "#####......#####",
        "#####......#####",
        "##............##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##.....##.....##",
        "##....####....##",
        "###....##....###",
    ]
    cur_bot = [
        "###....##....###",
        "##....####....##",
        "##.....##.....##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##............##",
        "#####......#####",
        "#####......#####",
    ]
    sgt = bytearray(256)
    sgt[0:32] = encode_sprite_16x16(cur_top)
    sgt[32:64] = encode_sprite_16x16(cur_bot)

    with open(os.path.join(OUT_DIR, "gun_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "gun_pct.bin"), "wb") as f:
        f.write(pct)
    with open(os.path.join(OUT_DIR, "gun_sgt.bin"), "wb") as f:
        f.write(sgt)
    print("Built Gunpey Rev 2 monochrome assets (tiles 0..79 + 16x16 cursor)")


# ============================================================================
# 2. PUYO PUYO REV 2: FULL 4-WAY BLOB MERGING (64 QUADRANT TILES: 32..95)
#    0: Empty, 1: Grid dot, 2..3: Castle bricks, 4..7: Red X marker
#    14..19: Cyan NEXT box frame
#    20..23: Ojama Puyo (4 tiles)
#    24..27: Pop Flash Phase 0 (4 tiles)
#    28..31: Pop Flash Phase 1 (4 tiles)
#    32..95: 4 Colors x 16 Quadrant Tiles (Red=32..47, Green=48..63, Blue=64..79, Yellow=80..95)
#            Per color:
#              +0..3:   TL (iso, U, L, U+L)
#              +4..7:   TR (iso, U, R, U+R)
#              +8..11:  BL (iso, D, L, D+L)
#              +12..15: BR (iso, D, R, D+R)
# ============================================================================
def make_puyo_connected_grid(base_grid, u, d, l, r):
    """Stretch a 16x16 Puyo grid with super-slender pinched jelly necks along U/D/L/R edges!
    Preserves smooth round silhouette & strict <= 2 colors per 8px half-row (zero TMS9918A clash)."""
    g = [list(row) for row in base_grid]

    # UP connection: super-slender 4px waist at y=0 (x=6..9), gently flaring to 6px at y=1 (x=5..10)
    if u:
        for x in range(6, 10):
            g[0][x] = "M"
        for x in range(5, 11):
            g[1][x] = "M"

    # DOWN connection: super-slender 4px waist at y=15 (x=6..9), gently flaring to 6px at y=14 (x=5..10)
    if d:
        for x in range(6, 10):
            g[15][x] = "D"
        for x in range(5, 11):
            g[14][x] = "D"

    # LEFT connection: slender 5px horizontal jelly bridge (y=5..9 at x=0..1, deep round notches top & bottom)
    if l:
        for y in (8, 9):
            g[y][0] = "M"
            g[y][1] = "M"

    # RIGHT connection: slender 5px horizontal jelly bridge (y=5..9 at x=14..15)
    if r:
        for y in (8, 9):
            g[y][15] = "M"
            g[y][14] = "M"

    return ["".join(row) for row in g]


def build_puyo_rev2():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt, pct, 1, ["........","........","........","...#....","........","........","........","........"], {".": 1, "#": 4}, 1)

    # Castle Brick Pillars
    put_tile(pgt, pct, 2, ["........",".#######",".#######",".#######","........","####.###","####.###","####.###"], {".": 1, "#": 14}, 1)
    put_tile(pgt, pct, 3, ["........","######.#","######.#","######.#","........","###.##.#","###.##.#","###.##.#"], {".": 1, "#": 5}, 1)

    # Red 'X' Spawn Marker (4..7)
    x_mark = [
        "................","................","..##........##..","...##......##...",
        "....##....##....",".....##..##.....","......####......",".......##.......",
        ".......##.......","......####......",".....##..##.....","....##....##....",
        "...##......##...","..##........##..","................","................",
    ]
    put_16x16(pgt, pct, 4, x_mark, {".": 1, "#": 8}, 1)

    # Cyan NEXT Box Frame (14..19)
    box_cmap = {".": 1, "#": 7}
    put_tile(pgt, pct, 14, ["........","........","........","########","........","........","........","........"], box_cmap, 1)
    put_tile(pgt, pct, 15, ["...#...."] * 8, box_cmap, 1)
    put_tile(pgt, pct, 16, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], box_cmap, 1)
    put_tile(pgt, pct, 17, ["........","........","........","####....","...#....","...#....","...#....","...#...."], box_cmap, 1)
    put_tile(pgt, pct, 18, ["...#....","...#....","...#....","...#####","........","........","........","........"], box_cmap, 1)
    put_tile(pgt, pct, 19, ["...#....","...#....","...#....","####....","........","........","........","........"], box_cmap, 1)

    # Ojama Puyo (20..23)
    puyo_ojama = [
        "................","....MMMMMMMM....","..MM........MM..",".M..MM........M.",
        ".M.M..........M.","M..MM..MM..MM..M","M..M.M....M.M..M","M..MM......MM..M",
        "M..............M",".M....MMMM....M.",".M...M....M...M.",".D............D.",
        "..DD........DD..","...DDD....DDD...",".....DDDDDD.....","................",
    ]
    put_16x16(pgt, pct, 20, puyo_ojama, {".": 1, "M": 15, "D": 14})

    # Pop Flash Phase 0 (24..27) & Phase 1 (28..31)
    pop0 = [
        "....WW....WW....","..WW..WWWW..WW..",".W............W.",".W...WW..WW...W.",
        "W...W..WW..W...W","W..W........W..W","..W....WW....W..",".W....W..W....W.",
        ".W....W..W....W.","..W....WW....W..","W..W........W..W","W...W..WW..W...W",
        ".W...WW..WW...W.",".W............W.","..WW..WWWW..WW..","....WW....WW....",
    ]
    put_16x16(pgt, pct, 24, pop0, {".": 1, "W": 15})
    pop1 = [
        ".C............C.","CCC..........CCC",".C............C.","................",
        "......YYYY......",".....Y....Y.....","....Y......Y....","....Y......Y....",
        "....Y......Y....","....Y......Y....",".....Y....Y.....","......YYYY......",
        "................",".C............C.","CCC..........CCC",".C............C.",
    ]
    put_16x16(pgt, pct, 28, pop1, {".": 1, "C": 7, "Y": 11})

    # 4 Expressive Smooth-Round Base Puyos (Red=32, Green=48, Blue=64, Yellow=80)
    # Smooth cheek curve (x=5->3->2->1->0) eliminates ear-bumps while keeping slender 4-5px jelly necks!
    bases = [
        (32, {".": 1, "M": 9, "D": 6, "W": 15}, [
            "................",".....MMMMMM.....","...MMMMMMMMMM...","..MM..MMMMMMMM..",
            ".MMMMMMMMMMMMMM.","MMWWWWWMMWWWWWMM","MWWWMMWMMWMMWWWM","MMWWWWWMMWWWWWMM",
            ".MMMMMMMMMMMMMM.","..MMMMM..MMMMM..","..MMMMMMMMMMMM..","..DDDDDDDDDDDD..",
            "...DDDDDDDDDD...","....DDDDDDDD....","......DDDD......","................",
        ]),
        (48, {".": 1, "M": 3, "D": 12, "W": 15}, [
            "................",".....MMMMMM.....","...MMMMMMMMMM...","..MM..MMMMMMMM..",
            ".MMMMMMMMMMMMMM.","MMMWWWMMMMWWWMMM","MMWWMMWMMWMMWWMM","MMMWWWMMMMWWWMMM",
            ".MMMMMMMMMMMMMM.","..MMM.MMMM.MMM..","..MMMMMMMMMMMM..","..DDDDDDDDDDDD..",
            "...DDDDDDDDDD...","....DDDDDDDD....","......DDDD......","................",
        ]),
        (64, {".": 1, "M": 5, "D": 4, "W": 15}, [
            "................",".....MMMMMM.....","...MMMMMMMMMM...","..MM..MMMMMMMM..",
            ".MMMMMMMMMMMMMM.","MMMMMMMMMMMMMMMM","MWWWWWMMMMWWWWWM","MWWMMWWMMWWMMWWM",
            ".MMMMMMMMMMMMMM.","..MMMMMMMMMMMM..","..MMMMMMMMMMMM..","..DDDDDDDDDDDD..",
            "...DDDDDDDDDD...","....DDDDDDDD....","......DDDD......","................",
        ]),
        (80, {".": 1, "M": 11, "D": 10, "W": 15}, [
            "................",".....MMMMMM.....","...MMMMMMMMMM...","..MM..MMMMMMMM..",
            ".MMMMMMMMMMMMMM.","MMWWWWWMMWWWWWMM","MWWMMMWMMWMMMWWM","MMWWWWWMMWWWWWMM",
            ".MMMMMMMMMMMMMM.","..MMMM....MMMM..","..MMMMMMMMMMMM..","..DDDDDDDDDDDD..",
            "...DDDDDDDDDD...","....DDDDDDDD....","......DDDD......","................",
        ]),
    ]

    for base_tid, cmap, base_grid in bases:
        # TL (+0..3): (u, l) in (0,0), (1,0), (0,1), (1,1)
        for idx, (u, l) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = make_puyo_connected_grid(base_grid, u=u, d=0, l=l, r=0)
            q = [row[0:8] for row in g[0:8]]
            put_tile(pgt, pct, base_tid + 0 + idx, q, cmap, 1)
        # TR (+4..7): (u, r) in (0,0), (1,0), (0,1), (1,1)
        for idx, (u, r) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = make_puyo_connected_grid(base_grid, u=u, d=0, l=0, r=r)
            q = [row[8:16] for row in g[0:8]]
            put_tile(pgt, pct, base_tid + 4 + idx, q, cmap, 1)
        # BL (+8..11): (d, l) in (0,0), (1,0), (0,1), (1,1)
        for idx, (d, l) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = make_puyo_connected_grid(base_grid, u=0, d=d, l=l, r=0)
            q = [row[0:8] for row in g[8:16]]
            put_tile(pgt, pct, base_tid + 8 + idx, q, cmap, 1)
        # BR (+12..15): (d, r) in (0,0), (1,0), (0,1), (1,1)
        for idx, (d, r) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = make_puyo_connected_grid(base_grid, u=0, d=d, l=0, r=r)
            q = [row[8:16] for row in g[8:16]]
            put_tile(pgt, pct, base_tid + 12 + idx, q, cmap, 1)

    with open(os.path.join(OUT_DIR, "puyo_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "puyo_pct.bin"), "wb") as f:
        f.write(pct)
    print("Built Puyo Puyo Rev 2 4-way blob-connected assets (tiles 0..95, 64 connection tiles)")


if __name__ == "__main__":
    build_gunpey_rev2()
    build_puyo_rev2()
