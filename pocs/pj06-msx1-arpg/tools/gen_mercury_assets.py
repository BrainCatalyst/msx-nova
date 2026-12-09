#!/usr/bin/env python3
"""
PJ06 WAVE 6 #2 — MERCURY LAB: LIQUID METAL TILT PUZZLE (build/wave6_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for a 16x8-cell (16x16px/cell) Lab Table:
  - Banks 0 & 1 Shared Lab Tileset (16x16 metatile pieces = 4x 8x8 tiles per cell type):
      0: VOID Abyss (dark grid trench)
      1: STEEL LAB FLOOR (clean metallic blue-gray plate w/ recessed rivets)
      2: BUMPER WALL (3D raised steel laboratory curb)
      3: SPLITTER WEDGE (razor cyan/white triangular prism that splits mercury into 2 blobs!)
      4: RED PAINT PAD (crimson dye dispenser)
      5: CYAN PAINT PAD (electric cyan dye dispenser)
      6: RED SWITCH (requires RED blob -> opens laser gate!)
      7: LASER GATE CLOSED (glowing red hazard beam blocking path)
      8: GOAL PAD (pulsing gold/white lab target receptacle!)
  - Bank 2 Base Tiles + 4x8 HD font4x8.bin
  - 16x16 HW Sprites (max_spr/line <= 4):
      0: Large Liquid Blob Frame A (100% vol)
      1: Large Liquid Blob Frame B (wobble!)
      2: Small Split Blob Frame A (50% vol)
      3: Liquid Metallic Specular Glint (White)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave6_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import save_font4_bin


def put_meta16(pgt, pct, meta_idx, grid16, cmap, bg, name):
    """Slice a 16x16 cell into 4 contiguous 8x8 tiles (TL, TR, BL, BR) with strict 0-clash check."""
    base = meta_idx * 4
    quads = [(0, 0, "TL"), (8, 0, "TR"), (0, 8, "BL"), (8, 8, "BR")]
    for qi, (ox, oy, tag) in enumerate(quads):
        sub = [grid16[oy + y][ox:ox + 8] for y in range(8)]
        verify_8x8(sub, cmap, f"{name}_{tag}")
        put_tile(pgt, pct, base + qi, sub, cmap, bg)


def build_mercury_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    # Shared 40 tiles (10 metatiles x 4) for Banks 0 & 1!
    pgt = bytearray(48 * 8)
    pct = bytearray(48 * 8)

    # 0: VOID ABYSS (deep black pit w/ faint dark-blue lab grid dots)
    put_meta16(pgt, pct, 0, [
        "................",
        "................",
        "................",
        ".......B........",
        "................",
        "................",
        "................",
        "...B.......B....",
        "................",
        "................",
        "................",
        ".......B........",
        "................",
        "................",
        "................",
        "................",
    ], {".": 1, "B": 4}, 1, "MC_VOID")

    # 1: LAB FLOOR (crisp black 1px recessed grid seam framing metallic Cobalt plate!)
    put_meta16(pgt, pct, 1, [
        "KKKKKKKKKKKKKKKK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KKKKKKKKKKKKKKKK",
    ], {"K": 1, "B": 4}, 4, "MC_FLOOR")

    # 2: RAISED 3D STEEL WALL (strictly <=2 colors per 8x1px row: crisp black border + white top rim + silver body!)
    put_meta16(pgt, pct, 2, [
        "KKKKKKKKKKKKKKKK",
        "KWWWWWWWWWWWWWWK",
        "KGGGGGGGGGGGGGGK",
        "KGGGGGGGGGGGGGGK",
        "KGGKKKKKKKKKKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKKKKKKKKKKGGK",
        "KGGGGGGGGGGGGGGK",
        "KGGGGGGGGGGGGGGK",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
    ], {"W": 15, "G": 14, "K": 1}, 14, "MC_WALL")

    # 3: SPLITTER WEDGE (razor Cyan/White diamond prism framed in pure black — strictly 2 colors/8px!)
    put_meta16(pgt, pct, 3, [
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKCCKKKKKKK",
        "KKKKKKCCCCKKKKKK",
        "KKKKKCCCCCCKKKKK",
        "KKKKCCCCCCCCKKKK",
        "KKKCCCCCCCCCCKKK",
        "KKCCCCCCCCCCCCKK",
        "KWWWWWWWWWWWWWWK",
        "KWWWWWWWWWWWWWWK",
        "KKCCCCCCCCCCCCKK",
        "KKKCCCCCCCCCCKKK",
        "KKKKCCCCCCCCKKKK",
        "KKKKKCCCCCCKKKKK",
        "KKKKKKCCCCKKKKKK",
        "KKKKKKKCCKKKKKKK",
        "KKKKKKKKKKKKKKKK",
    ], {"K": 1, "C": 7, "W": 15}, 1, "MC_SPLIT")

    # 4: RED PAINT STATION (pure black frame + bold Crimson + White center rows — strictly 2 colors/8px!)
    put_meta16(pgt, pct, 4, [
        "KKKKKKKKKKKKKKKK",
        "KRRRRRRRRRRRRRRK",
        "KRRRRRRRRRRRRRRK",
        "KRRKKKKKKKKKKRRK",
        "RRRRWWWWWWWWRRRR",
        "RRRRWWRRRRWRRRRR",
        "RRRRWRRRRRRWRRRR",
        "RRRRWRRRRRRWRRRR",
        "RRRRWRRRRRRWRRRR",
        "RRRRWRRRRRRWRRRR",
        "RRRRWWRRRRWRRRRR",
        "RRRRWWWWWWWWRRRR",
        "KRRKKKKKKKKKKRRK",
        "KRRRRRRRRRRRRRRK",
        "KRRRRRRRRRRRRRRK",
        "KKKKKKKKKKKKKKKK",
    ], {"R": 8, "W": 15, "K": 1}, 1, "MC_PAINTR")

    # 5: CYAN PAINT STATION (pure black frame + Electric Cyan + White center rows — strictly 2 colors/8px!)
    put_meta16(pgt, pct, 5, [
        "KKKKKKKKKKKKKKKK",
        "KCCCCCCCCCCCCCCK",
        "KCCCCCCCCCCCCCCK",
        "KCCKKKKKKKKKKCCK",
        "CCCCWWWWWWWWCCCC",
        "CCCCWWCCCCWWCCCC",
        "CCCCWCCCCCCWCCCC",
        "CCCCWCCCCCCWCCCC",
        "CCCCWCCCCCCWCCCC",
        "CCCCWCCCCCCWCCCC",
        "CCCCWWCCCCWWCCCC",
        "CCCCWWWWWWWWCCCC",
        "KCCKKKKKKKKKKCCK",
        "KCCCCCCCCCCCCCCK",
        "KCCCCCCCCCCCCCCK",
        "KKKKKKKKKKKKKKKK",
    ], {"C": 7, "W": 15, "K": 1}, 1, "MC_PAINTC")

    # 6: RED SWITCH PAD (crisp black border separating Crimson target ring from deck!)
    put_meta16(pgt, pct, 6, [
        "KKKKKKKKKKKKKKKK",
        "KKRRRRRRRRRRRRKK",
        "KRRRRRRRRRRRRRRK",
        "KRRKKKKKKKKKKRRK",
        "KRRKRRRRRRRRKRRK",
        "KRRKRKKKKKKRKRRK",
        "KRRKRKRRRRKRKRRK",
        "KRRKRKRRRRKRKRRK",
        "KRRKRKRRRRKRKRRK",
        "KRRKRKRRRRKRKRRK",
        "KRRKRKKKKKKRKRRK",
        "KRRKRRRRRRRRKRRK",
        "KRRKKKKKKKKKKRRK",
        "KRRRRRRRRRRRRRRK",
        "KKRRRRRRRRRRRRKK",
        "KKKKKKKKKKKKKKKK",
    ], {"R": 8, "K": 1}, 1, "MC_SWR")

    # 7: LASER BARRIER GATE (closed crimson laser emitter — 0 clash!)
    put_meta16(pgt, pct, 7, [
        "GGGGGGKKKKGGGGGG",
        "GGGGGGKKKKGGGGGG",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKWWWWKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKWWWWKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKWWWWKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKKWWWWKKKKKK",
        "GGGGGGKKKKGGGGGG",
        "GGGGGGKKKKGGGGGG",
    ], {"G": 14, "R": 8, "W": 15, "K": 1}, 1, "MC_GATE")

    # 8: GOAL RECEPTACLE (crisp black-framed Gold/White lab drain — strictly 2 colors/8px!)
    put_meta16(pgt, pct, 8, [
        "KKKKKKKKKKKKKKKK",
        "KYYYYYYYYYYYYYYK",
        "YYYYWWWWWWWWYYYY",
        "YYWWYYYYYYYYWWYY",
        "YYWYYWWWWWWYYWYY",
        "YYWYWYYYYYYWYWYY",
        "YYWYWYWWWWYWYWYY",
        "YYWYWYWYYWYWYWYY",
        "YYWYWYWYYWYWYWYY",
        "YYWYWYWWWWYWYWYY",
        "YYWYWYYYYYYWYWYY",
        "YYWYYWWWWWWYYWYY",
        "YYWWYYYYYYYYWWYY",
        "YYYYWWWWWWWWYYYY",
        "KYYYYYYYYYYYYYYK",
        "KKKKKKKKKKKKKKKK",
    ], {"Y": 11, "W": 15, "K": 1}, 1, "MC_GOAL")

    # 9: OPEN GATE FLOOR (emerald indicator strip + crisp black seam!)
    put_meta16(pgt, pct, 9, [
        "KKKKKKKKKKKKKKKK",
        "KEEEEEEEEEEEEEEK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KBBBBBBBBBBBBBBK",
        "KEEEEEEEEEEEEEEK",
        "KKKKKKKKKKKKKKKK",
    ], {"K": 1, "B": 4, "E": 3}, 4, "MC_GOPEN")

    # Bank 2 Base Tiles
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "GGGGGGGG", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "G": 14}, 1)

    # 16x16 Liquid Mercury Sprites (max_spr/line <= 4):
    #   0: Large Liquid Blob Frame A (100% vol, organic wide drop)
    #   1: Large Liquid Blob Frame B (wobbling tall drop!)
    #   2: Small Split Blob (50% vol!)
    #   3: Glossy Metallic Highlight Crescent (White)
    spr_big_a = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        ".##############.",
        ".##############.",
        "################",
        "################",
        "################",
        ".##############.",
        ".##############.",
        "..############..",
        "....########....",
        "................",
        "................",
    ]
    spr_big_b = [
        "................",
        ".....######.....",
        "....########....",
        "...##########...",
        "..############..",
        "..############..",
        ".##############.",
        ".##############.",
        ".##############.",
        ".##############.",
        "..############..",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "................",
    ]
    spr_small = [
        "................",
        "................",
        "................",
        "................",
        "......####......",
        "....########....",
        "...##########...",
        "...##########...",
        "...##########...",
        "...##########...",
        "....########....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_glint = [
        "................",
        "................",
        "................",
        "................",
        ".....###........",
        "....##..........",
        "....##..........",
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
    for sp in (spr_big_a, spr_big_b, spr_small, spr_glint):
        sgt.extend(encode_sprite_16x16(sp))

    with open(os.path.join(OUT_DIR, "mc_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "mc_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "mc_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "mc_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "mc_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built MERCURY LAB assets (PGT/PCT={len(pgt)*2}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_mercury_assets()
