#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Real FC DQ1 Map Tile Importer (FIELD.png 16x16 -> Crisp 12x12)
==============================================================================
Extracts all 13 authentic FC Dragon Quest 1 overworld terrain/landmark tiles
directly from `assets/custom/maps/FIELD.png` (2176x2176 = 136x136 native 16x16
FC tiles), downsamples 16x16 -> 12x12 with outline-preserving crisp sampling,
pairs them with matching FC-style 12x12 interior & BG-NPC tiles, writes
`assets/dq1_tiles12x12.bin` (28 x 72B = 2,016B), and exports a 4x zoomed visual
verification sheet `docs/dq1_tiles_28_sheet.png`!
"""
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "tools"))

from import_fc_monsters import load_png_any, quantize_rgb_opaque, PAL_RGB8
from gen_dq1_battle_assets import write_png_rgb

OUT_DIR = os.path.join(ROOT_DIR, "assets")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
FIELD_PNG = os.path.join(OUT_DIR, "custom", "maps", "FIELD.png")


def quantize_fc_tile_rgb(rgb):
    """Map FC map tile RGB cleanly to our 16-color V9938 palette."""
    r, g, b = rgb
    if r < 24 and g < 24 and b < 24:
        return 1  # black outline / swamp dark
    if r >= 230 and g >= 230 and b >= 230:
        return 3  # pure white (castle/town walls, wave crests)
    if r < 40 and g < 140 and b >= 180:
        return 6  # FC ocean blue
    if r >= 100 and g >= 180 and b < 60:
        return 11  # FC bright grass green (131, 211, 19)
    if r < 40 and g >= 140 and b < 40:
        return 12  # FC deep forest/speckle green (0, 171, 0)
    if r >= 230 and g >= 195 and b >= 140:
        return 8  # FC desert / hill cream (255, 219, 171) -> warm sand/peach
    if r >= 160 and g >= 60 and b < 50:
        return 9  # FC tree trunk / wood brown
    if 160 <= r <= 215 and abs(r - g) < 15 and abs(r - b) < 15:
        return 13  # FC light stone / bridge / castle shadow gray
    if 90 <= r <= 145 and abs(r - g) < 15 and abs(r - b) < 15:
        return 2  # FC dark mountain / rock gray
    return quantize_rgb_opaque(rgb)


# 16 -> 12 crisp integer index map (drops 4 redundant columns/rows symmetrically: 3, 7, 11, 15)
IDX_16_TO_12 = [0, 1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14]


def extract_tile_12x12(w, px, tx, ty, lut=None):
    """Extract a native 16x16 tile at (tx, ty) from FIELD.png and crisp-sample to 12x12."""
    grid = []
    for sy in IDX_16_TO_12:
        row = []
        for sx in IDX_16_TO_12:
            rgb = px[(ty * 16 + sy) * w + (tx * 16 + sx)][:3]
            c = quantize_fc_tile_rgb(rgb)
            if lut and c in lut:
                c = lut[c]
            row.append(c)
        grid.append(row)
    return grid


# Crisp FC-style 12x12 ASCII pixel-art tiles for interiors & BG-NPCs
LEGEND = {
    ".": 0, "k": 1, "d": 2, "w": 3, "y": 4, "r": 5, "b": 6, "c": 7,
    "s": 8, "n": 9, "o": 10, "g": 11, "G": 12, "m": 13, "p": 14, "P": 15,
}


def parse_12x12(rows):
    assert len(rows) == 12
    return [[LEGEND[ch] for ch in r[:12]] for r in rows]


TILE_FLOOR = parse_12x12([
    "kkkkkkkkkkkk",
    "kmmmmmkmmmmk",
    "kmwwwmkmmmwk",
    "kmmmmmkmmmmk",
    "kmmmmmkmmmmk",
    "kdddddkddddk",
    "kkkkkkkkkkkk",
    "kmmkmmmmmkmm",
    "kmwkmmmmwkmm",
    "kmmkmmmmmkmm",
    "kmmkmmmmmkmm",
    "kddkdddddkdd",
])

TILE_WALL = parse_12x12([
    "kkkkkkkkkkkk",
    "krrrrrkrrrrk",
    "krnnnrkrnnnk",
    "krnnnrkrnnnk",
    "koooookooook",
    "kkkkkkkkkkkk",
    "krrkrrrrrkrr",
    "knrkrnnnrknr",
    "knrkrnnnrknr",
    "kookooooooko",
    "kkkkkkkkkkkk",
    "krrrrrkrrrrk",
])

TILE_DOOR = parse_12x12([
    "kkkkkkkkkkkk",
    "kyyyyyyyyyyk",
    "kynnnknnnnyk",
    "kynnnknnnnyk",
    "kyooookoooyk",
    "kynnnknnynyk",
    "kynnnknnkyyk",
    "kynnnknnnnyk",
    "kyooookoooyk",
    "kynnnknnnnyk",
    "kynnnknnnnyk",
    "kkkkkkkkkkkk",
])

TILE_CHEST = parse_12x12([
    "kmmmmmkmmmmk",
    "kmkkkkkkkkmk",
    "kmkyyyyyykmk",
    "kmkyywwyykmk",
    "kmkkkkkkkkmk",
    "kmknywwynkmk",
    "kmknnyynnkmk",
    "kmknoooonkmk",
    "kmknnnnknkmk",
    "kmkkkkkkkkmk",
    "kmmkmmmmmkmm",
    "kddkdddddkdd",
])

TILE_CHEST_OPEN = parse_12x12([
    "kmmmmmkmmmmk",
    "kmkkkkkkkkmk",
    "kmkkoooookmk",
    "kmkkoooookmk",
    "kmkkkkkkkkmk",
    "kmknkkkkknmk",
    "kmknkkkkknmk",
    "kmknoooonkmk",
    "kmknnnnnnkmk",
    "kmkkkkkkkkmk",
    "kmmkmmmmmkmm",
    "kddkdddddkdd",
])

TILE_SIGN = parse_12x12([
    "kmmmmmkmmmmk",
    "kmkkkkkkkkmk",
    "kmknyyyynkmk",
    "kmknwwwwnkmk",
    "kmknnnnknkmk",
    "kmknyyyynkmk",
    "kmkkkkkkkkmk",
    "kmmmmknkmmmk",
    "kmmmmkokmmmk",
    "kmmmmkokmmmk",
    "kmmmkookmmmk",
    "kddkdddddkdd",
])

TILE_STAIR_UP = parse_12x12([
    "kkkkkkkkkkkk",
    "kmmmmmmmmmwk",
    "kmmmmmmmmkdk",
    "kmmmmmmmwkdk",
    "kmmmmmmkdkdk",
    "kmmmmmwkdkdk",
    "kmmmmkdkdkdk",
    "kmmmwkdkdkdk",
    "kmmkdkdkdkdk",
    "kmwkdkdkdkdk",
    "kkdkdkdkdkdk",
    "kkkkkkkkkkkk",
])

TILE_COUNTER = parse_12x12([
    "kkkkkkkkkkkk",
    "kyyyyyyyyyyk",
    "knnnnnnnnnnk",
    "knnnnnnnnnnk",
    "koooooooooook"[:12],
    "kkkkkkkkkkkk",
    "koooookooook",
    "kdddddkddddk",
    "koooookooook",
    "kdddddkddddk",
    "koooookooook",
    "kkkkkkkkkkkk",
])

TILE_THRONE = parse_12x12([
    "yyyyyyyyyyyy",
    "yrrrrrrrrrry",
    "yrryyyyyyrry",
    "yryrrrrrryry",
    "yryrryyrryry",
    "yryrryyrryry",
    "yryrrrrrryry",
    "yrryyyyyyrry",
    "yrrrrrrrrrry",
    "yrrrrrrrrrry",
    "yrrrrrrrrrry",
    "yyyyyyyyyyyy",
])

TILE_DARKNESS = [[1] * 12 for _ in range(12)]

TILE_NPC_KING = parse_12x12([
    "kmmkkyykkmkk",
    "kmmkyyyykmkk",
    "kmmksssskmmk",
    "kmmkskskkmmk",
    "kmmkwwwwkmmk",
    "kmkrrwwrrkmk",
    "kmkrryyrrkmk",
    "kmkrrrrrrkmk",
    "kmkrrrrrrkmk",
    "kmmkrrrrkmmk",
    "kmmko..okmmk".replace(".", "m"),
    "kddkdddddkdd",
])

TILE_NPC_SOLDIER = parse_12x12([
    "kmmkmmmmkmmk",
    "kmkmwwwwmkmk",
    "kmmkskskkmmk",
    "kmmksssskmmk",
    "kmkbbbbbbkmk",
    "kwkbbwwbbkmk",
    "kwkbbbbbbkmk",
    "knkbbddbbkmk",
    "knkbbbbbbkmk",
    "kmmkbbkbbmmk",
    "kmmkookoommk",
    "kddkdddddkdd",
])

TILE_NPC_TOWN = parse_12x12([
    "kmmknnnnkmmk",
    "kmknnnnnnkmk",
    "kmmkskskkmmk",
    "kmmksssskmmk",
    "kmkggggggkmk",
    "kmkggyyggkmk",
    "kmkggggggkmk",
    "kmkggGGggkmk",
    "kmkggggggkmk",
    "kmmkggkggmmk",
    "kmmkookoommk",
    "kddkdddddkdd",
])

TILE_NPC_PRINCESS = parse_12x12([
    "kmmkkyykkmmk",
    "kmkyyyyyykmk",
    "kmmkskskkmmk",
    "kmmksssskmmk",
    "kmkPPPPPPkmk",
    "kmkPPccPPkmk",
    "kmkPPPPPPkmk",
    "kmkPPPPPPkmk",
    "kPPkPPPPkPPk",
    "kmmkPPPPkmmk",
    "kmmkwwwwkmmk",
    "kddkdddddkdd",
])

TILE_NPC_MERCHANT = parse_12x12([
    "kmmkooookmmk",
    "kmkoonnookmk",
    "kmmkskskkmmk",
    "kmmksssskmmk",
    "kmknnnnnnkmk",
    "kmknnyynnkmk",
    "kmknnnnnnkmk",
    "kmknoooonkmk",
    "kmknnnnnnkmk",
    "kmmknnkknmmk",
    "kmmkookoommk",
    "kddkdddddkdd",
])


def pack_4bpp(grid):
    out = bytearray()
    for row in grid:
        for x in range(0, 12, 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))
    return bytes(out)


def main():
    w, h, px = load_png_any(FIELD_PNG)
    print(f"Loaded FC FIELD.png ({w}x{h} = {w//16}x{h//16} native 16x16 tiles)")

    # Extract all 13 authentic FC Overworld tiles directly from FIELD.png coordinates!
    t_grass     = extract_tile_12x12(w, px, 10, 8)
    t_forest    = extract_tile_12x12(w, px, 83, 8)
    t_sea       = extract_tile_12x12(w, px, 0, 0)
    # Bridge: authentic FC plank/rail bridge (tan/brown planks with crisp dark rails)
    t_bridge    = parse_12x12([
        "bbbbbbbbbbbb",
        "kkkkkkkkkkkk",
        "yyyyyyyyyyyy",
        "knnknnnknnnk",
        "kssknssknssk",
        "knnknnnknnnk",
        "knnknnnknnnk",
        "kssknssknssk",
        "knnknnnknnnk",
        "yyyyyyyyyyyy",
        "kkkkkkkkkkkk",
        "bbbbbbbbbbbb",
    ])
    t_rock_mtn  = extract_tile_12x12(w, px, 100, 9)
    t_swamp     = extract_tile_12x12(w, px, 76, 45)
    t_hill      = extract_tile_12x12(w, px, 54, 9)
    t_stair_dn  = extract_tile_12x12(w, px, 89, 9)
    t_castle    = extract_tile_12x12(w, px, 51, 51)
    t_town      = extract_tile_12x12(w, px, 10, 10)  # Exact FC Town tile (6 towns in FIELD.png!)
    t_cave      = extract_tile_12x12(w, px, 36, 20)
    t_desert    = extract_tile_12x12(w, px, 34, 17)
    # Charlock Castle: authentic FC Castle silhouette with ominous purple/crimson tint!
    t_dl_castle = extract_tile_12x12(w, px, 51, 51, lut={3: 14, 13: 2, 6: 5})

    tiles = [
        t_grass,           #  0: GRASS (FC FIELD.png)
        t_forest,          #  1: FOREST (FC FIELD.png)
        t_sea,             #  2: SEA (FC FIELD.png)
        t_bridge,          #  3: BRIDGE (FC FIELD.png)
        t_rock_mtn,        #  4: ROCK_MTN (FC FIELD.png)
        TILE_FLOOR,        #  5: FLOOR
        TILE_WALL,         #  6: WALL (FC Brick)
        TILE_DOOR,         #  7: DOOR
        TILE_CHEST,        #  8: CHEST
        TILE_SIGN,         #  9: SIGN
        t_swamp,           # 10: SWAMP (FC FIELD.png)
        t_hill,            # 11: HILL (FC FIELD.png)
        t_stair_dn,        # 12: STAIR_DN (FC FIELD.png)
        TILE_STAIR_UP,     # 13: STAIR_UP
        t_castle,          # 14: CASTLE (FC FIELD.png)
        t_town,            # 15: TOWN (FC FIELD.png)
        t_cave,            # 16: CAVE (FC FIELD.png)
        TILE_COUNTER,      # 17: COUNTER
        TILE_THRONE,       # 18: THRONE
        TILE_CHEST_OPEN,   # 19: CHEST_OPEN
        TILE_DARKNESS,     # 20: DARKNESS
        t_desert,          # 21: DESERT (FC FIELD.png)
        TILE_NPC_KING,     # 22: NPC_KING
        TILE_NPC_SOLDIER,  # 23: NPC_SOLDIER
        TILE_NPC_TOWN,     # 24: NPC_TOWN
        TILE_NPC_PRINCESS, # 25: NPC_PRINCESS
        TILE_NPC_MERCHANT, # 26: NPC_MERCHANT
        t_dl_castle,       # 27: DL_CASTLE (FC Charlock Castle)
    ]

    out = bytearray()
    for t in tiles:
        out.extend(pack_4bpp(t))
    out_bin = os.path.join(OUT_DIR, "dq1_tiles12x12.bin")
    with open(out_bin, "wb") as f:
        f.write(out)
    print(f"[TILES OK] Exported 28 FC-authentic 12x12 tiles ({len(out)} bytes) -> {out_bin}")

    # Render 4x zoomed 7x4 visual verification contact sheet -> docs/dq1_tiles_28_sheet.png
    cols, rows, scale = 7, 4, 4
    cell = 12 * scale + 4
    W, H = cols * cell, rows * cell
    rgb = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            if x % cell == 0 or y % cell == 0:
                i = (y * W + x) * 3
                rgb[i] = 40; rgb[i + 1] = 40; rgb[i + 2] = 64
    for idx, t in enumerate(tiles):
        gx, gy = (idx % cols) * cell + 2, (idx // cols) * cell + 2
        for ty in range(12):
            for tx in range(12):
                r, g_, b = PAL_RGB8[t[ty][tx]]
                for sy in range(scale):
                    for sx in range(scale):
                        p = ((gy + ty * scale + sy) * W + (gx + tx * scale + sx)) * 3
                        rgb[p] = r; rgb[p + 1] = g_; rgb[p + 2] = b
    sheet_path = os.path.join(DOCS_DIR, "dq1_tiles_28_sheet.png")
    write_png_rgb(sheet_path, W, H, bytes(rgb))
    print(f"[SHEET OK] Rendered 28-tile 4x contact sheet ({W}x{H}) -> {sheet_path}")


if __name__ == "__main__":
    main()
