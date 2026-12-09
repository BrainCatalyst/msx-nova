#!/usr/bin/env python3
"""
PUYO PUYO 16x16 COMPLETE EDITION — MSX1 SCREEN 2 Asset Generator
Generates build/col_gun_assets/puyo_pgt.bin & puyo_pct.bin (tiles 0..111):
  - Single-Color Vivid Compile Style (1 pure uniform color per Puyo + bright White eyes!)
  - Zero pinch below the eyes (smooth dome y=2..5 -> plump 16px cheeks & squishy belly y=6..12
    -> cushioned wide base y=13:14px, y=14:12px!)
  - ALL 5 Classic Compile Colors (Red, Green, Blue, Yellow, Purple) with iconic distinct faces,
    each with 16 dynamic 4-way quadrant connection tiles (80 tiles total, 0 TMS9918A color clash!).
  - Tile Map:
      0:      Empty Black
      1:      Subtle Dark-Blue Grid Dot
      2..3:   Medieval Castle Stone Pillars
      4..7:   Iconic Red 'X' Spawn Danger Marker (16x16)
      14..19: Cyan NEXT Box Frame (H, V, TL, TR, BL, BR)
      20..23: Ojama / Nuisance Puyo (16x16 single-color white worried bubble)
      24..27: Pop Flash Phase 0 (White Bursting Bubble)
      28..31: Pop Flash Phase 1 (Cyan/Yellow Splash Droplets)
      32..47: Color 1 RED    (16 quadrant connection tiles)
      48..63: Color 2 GREEN  (16 quadrant connection tiles)
      64..79: Color 3 BLUE   (16 quadrant connection tiles)
      80..95: Color 4 YELLOW (16 quadrant connection tiles)
      96..111:Color 5 PURPLE (16 quadrant connection tiles)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "col_gun_assets")
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, put_16x16


def connect_squishy_mono(base_grid, u, d, l, r):
    """Connect adjacent same-color single-tone Puyos with 4px slender vertical necks and soft horizontal belly merge."""
    g = [list(row) for row in base_grid]

    # UP: 4px slender vertical waist at y=0 (x=6..9), flaring to 6px at y=1 (x=5..10)
    # Seal center 2px at y=2 (x=7..8) so Yellow's twin-tuft gap fuses cleanly!
    if u:
        for x in range(6, 10):
            g[0][x] = "M"
        for x in range(5, 11):
            g[1][x] = "M"
        g[2][7] = "M"
        g[2][8] = "M"

    # DOWN: 4px slender vertical waist at y=15 (x=6..9), flaring to 6px at y=14 (x=5..10)
    if d:
        for x in range(6, 10):
            g[15][x] = "M"
        for x in range(5, 11):
            g[14][x] = "M"

    # LEFT / RIGHT: smoothly merge the lower squishy corner at y=13 (y=6..12 already full 16px)
    if l:
        g[13][0] = "M"
    if r:
        g[13][15] = "M"

    return ["".join(row) for row in g]


def verify_zero_clash(grid, cmap, label):
    for qy in (0, 8):
        for qx in (0, 8):
            for ly in range(8):
                cols = {cmap[grid[qy + ly][qx + lx]] for lx in range(8)}
                if len(cols) > 2:
                    raise ValueError(
                        f"TMS9918A COLOR CLASH in {label} q=({qx},{qy}) ly={ly}: {cols} row={grid[qy+ly][qx:qx+8]}"
                    )


def build_puyo_complete():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(
        pgt, pct, 1,
        [
            "........",
            "........",
            "........",
            "...#....",
            "........",
            "........",
            "........",
            "........",
        ],
        {".": 1, "#": 4}, 1,
    )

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

    # Ojama / Nuisance Puyo (20..23) — Single-color crisp white worried bubble matching squishy silhouette
    puyo_ojama = [
        "................",
        "................",
        ".....MMMMMM.....",
        "...MM......MM...",
        "..M..........M..",
        ".M............M.",
        "M..MMM....MMM..M",
        "M..M.M....M.M..M",
        "M..MMM....MMM..M",
        "M..............M",
        "M.....MMMM.....M",
        "M....M....M....M",
        "M..............M",
        ".MM..........MM.",
        "..MMMMMMMMMMMM..",
        "................",
    ]
    put_16x16(pgt, pct, 20, puyo_ojama, {".": 1, "M": 15})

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

    # 5 Classic Compile Colors — Single-Color Vivid Puyo + Iconic White Eyes + Zero Pinch Below Eyes!
    #   * Smooth convex dome (y=2..5) -> plump full 16px body (y=6..12, NO pinch below eyes!)
    #   * Wide cushioned squishy base (y=13: 14px, y=14: 12px)!
    #   * Pure single color per Puyo for razor-sharp readability & seamless uniform connections!
    bases = [
        # 1) RED (32..47): Pure Vivid Red ($08) — classic big bright white eyes!
        (32, "RED", {".": 1, "M": 8, "W": 15}, [
            "................",
            "................",
            ".....MMMMMM.....",
            "...MMMMMMMMMM...",
            "..MMMMMMMMMMMM..",
            ".MMMMMMMMMMMMMM.",
            "MMWWWWMMMMWWWWMM",
            "MMWWMWMMMMWMWWMM",
            "MMWWWWMMMMWWWWMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            ".MMMMMMMMMMMMMM.",
            "..MMMMMMMMMMMM..",
            "................",
        ]),
        # 2) GREEN (48..63): Pure Vivid Green ($02) — cheerful oval white eyes + cute cheek dots!
        (48, "GREEN", {".": 1, "M": 2, "W": 15}, [
            "................",
            "................",
            ".....MMMMMM.....",
            "...MMMMMMMMMM...",
            "..MMMMMMMMMMMM..",
            ".MMMMMMMMMMMMMM.",
            "MMMWWMMMMMMWWMMM",
            "MMWMWWMMMMWWMWMM",
            "MMMWWMMMMMMWWMMM",
            "MMMMM.MMMM.MMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            ".MMMMMMMMMMMMMM.",
            "..MMMMMMMMMMMM..",
            "................",
        ]),
        # 3) BLUE (64..79): Pure Bright Blue ($05) — cool half-lidded arched white eyes!
        (64, "BLUE", {".": 1, "M": 5, "W": 15}, [
            "................",
            "................",
            ".....MMMMMM.....",
            "...MMMMMMMMMM...",
            "..MMMMMMMMMMMM..",
            ".MMMMMMMMMMMMMM.",
            ".MMMMMMMMMMMMMM.",
            "MMWWWWMMMMWWWWMM",
            "MMWMMWMMMMWMMWMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            ".MMMMMMMMMMMMMM.",
            "..MMMMMMMMMMMM..",
            "................",
        ]),
        # 4) YELLOW (80..95): Pure Bright Yellow ($0B) — twin-tuft head + wide white eyes + flat smile!
        (80, "YELLOW", {".": 1, "M": 11, "W": 15}, [
            "................",
            "................",
            "....MMM..MMM....",
            "...MMMMMMMMMM...",
            "..MMMMMMMMMMMM..",
            ".MMMMMMMMMMMMMM.",
            "MMWWWWMMMMWWWWMM",
            "MMWMMWMMMMWMMWMM",
            "MMWWWWMMMMWWWWMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMM....MMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            ".MMMMMMMMMMMMMM.",
            "..MMMMMMMMMMMM..",
            "................",
        ]),
        # 5) PURPLE (96..111): Pure Vivid Magenta-Purple ($0D) — cheeky slanted cat-eyes + 2 cute dots!
        (96, "PURPLE", {".": 1, "M": 13, "W": 15}, [
            "................",
            "................",
            ".....MMMMMM.....",
            "...MMMMMMMMMM...",
            "..MMMMMMMMMMMM..",
            ".MMMMMMMMMMMMMM.",
            "MMWWMMMMMMMMWWMM",
            "MMMWWWMMMMWWWMMM",
            "MMWMMWWMMWWMMWMM",
            "MMMMMM.MM.MMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            "MMMMMMMMMMMMMMMM",
            ".MMMMMMMMMMMMMM.",
            "..MMMMMMMMMMMM..",
            "................",
        ]),
    ]

    for base_tid, cname, cmap, base_grid in bases:
        for idx, (u, l) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = connect_squishy_mono(base_grid, u=u, d=0, l=l, r=0)
            verify_zero_clash(g, cmap, f"{cname}_TL_{u}{l}")
            put_tile(pgt, pct, base_tid + 0 + idx, [r[0:8] for r in g[0:8]], cmap, 1)
        for idx, (u, r) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = connect_squishy_mono(base_grid, u=u, d=0, l=0, r=r)
            verify_zero_clash(g, cmap, f"{cname}_TR_{u}{r}")
            put_tile(pgt, pct, base_tid + 4 + idx, [r[8:16] for r in g[0:8]], cmap, 1)
        for idx, (d, l) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = connect_squishy_mono(base_grid, u=0, d=d, l=l, r=0)
            verify_zero_clash(g, cmap, f"{cname}_BL_{d}{l}")
            put_tile(pgt, pct, base_tid + 8 + idx, [r[0:8] for r in g[8:16]], cmap, 1)
        for idx, (d, r) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            g = connect_squishy_mono(base_grid, u=0, d=d, l=0, r=r)
            verify_zero_clash(g, cmap, f"{cname}_BR_{d}{r}")
            put_tile(pgt, pct, base_tid + 12 + idx, [r[8:16] for r in g[8:16]], cmap, 1)

    with open(os.path.join(OUT_DIR, "puyo_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "puyo_pct.bin"), "wb") as f:
        f.write(pct)
    print("Built PUYO PUYO COMPLETE 5-color Single-Tone White-Eyed Squishy assets (tiles 0..111, 0 color clashes)")


if __name__ == "__main__":
    build_puyo_complete()
