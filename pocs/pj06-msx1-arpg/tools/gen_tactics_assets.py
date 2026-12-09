#!/usr/bin/env python3
"""
PJ06 WAVE 2 — SHOGUN TACTICS: KAWANAKAJIMA (build/wave2_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 tiles, sprites & tactical map for:
  pj06_tactics_slg.rom — Turn-Based Historical Tactical SLG
    - 11x9 Full-16x16px Battlefield (176x144px) + Right Tactical Inspector + Bottom Battle Log
    - 7 Terrains (Plain, Woods, Mountain, River, Bridge, Town [N/B/R], Castle [B/R])
    - 4 Historical Unit Classes (Spear, Horse, Archer, Lord) x 3 States (Blue Cyan, Red Crimson, Acted Gray)
    - Zero Hardware-Sprite Flicker (Units rendered as crisp 16x16 BG tiles; Cursor & Hit FX as Sprites!)
Every 8x8 tile is strictly verified against TMS9918A's 2-color-per-scanline rule.
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave2_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import FONT_8X8, verify_8x8, make_16x16_spr, stamp_ascii_font


def put_16x16(pgt, pct, base_tid, rows16, cmap, bg_col, label):
    assert len(rows16) == 16 and all(len(r) == 16 for r in rows16), f"{label} bad size"
    quads = [
        ([r[:8] for r in rows16[:8]], 0, "TL"),
        ([r[8:] for r in rows16[:8]], 1, "TR"),
        ([r[:8] for r in rows16[8:]], 2, "BL"),
        ([r[8:] for r in rows16[8:]], 3, "BR"),
    ]
    for qrows, off, tag in quads:
        verify_8x8(qrows, cmap, f"{label}_{tag}")
        put_tile(pgt, pct, base_tid + off, qrows, cmap, bg_col)


# Crisp non-touching MSX1 6x7 / 7x7 bitmap font:
#   - Every glyph leaves col 7 strictly '.' and row 7 strictly '.' (guaranteed >=1px gap!)
#   - Standard glyphs occupy cols 1..6 (2px horizontal breathing room between letters!)
#   - Wide glyphs (M, W) occupy cols 0..6 (still >=1px gap even adjacent to M/W!)
FONT_CRISP = {
    " ": ["........"]*8,
    "0": ["..####..",".##..##.",".##..##.",".##..##.",".##..##.",".##..##.","..####..","........"],
    "1": ["...##...","..###...","...##...","...##...","...##...","...##...",".######.","........"],
    "2": ["..####..",".##..##.",".....##.","...###..","..##....",".##.....",".######.","........"],
    "3": ["..####..",".##..##.",".....##.","...###..",".....##.",".##..##.","..####..","........"],
    "4": ["....##..","...###..","..####..",".##.##..",".######.","....##..","....##..","........"],
    "5": [".######.",".##.....",".#####..",".....##.",".....##.",".##..##.","..####..","........"],
    "6": ["..####..",".##.....",".#####..",".##..##.",".##..##.",".##..##.","..####..","........"],
    "7": [".######.",".....##.","....##..","...##...","..##....","..##....","..##....","........"],
    "8": ["..####..",".##..##.",".##..##.","..####..",".##..##.",".##..##.","..####..","........"],
    "9": ["..####..",".##..##.",".##..##.","..#####.",".....##.","....##..","..###...","........"],
    "A": ["..####..",".##..##.",".##..##.",".######.",".##..##.",".##..##.",".##..##.","........"],
    "B": [".#####..",".##..##.",".##..##.",".#####..",".##..##.",".##..##.",".#####..","........"],
    "C": ["..####..",".##..##.",".##.....",".##.....",".##.....",".##..##.","..####..","........"],
    "D": [".#####..",".##..##.",".##..##.",".##..##.",".##..##.",".##..##.",".#####..","........"],
    "E": [".######.",".##.....",".##.....",".#####..",".##.....",".##.....",".######.","........"],
    "F": [".######.",".##.....",".##.....",".#####..",".##.....",".##.....",".##.....","........"],
    "G": ["..####..",".##..##.",".##.....",".##.###.",".##..##.",".##..##.","..####..","........"],
    "H": [".##..##.",".##..##.",".##..##.",".######.",".##..##.",".##..##.",".##..##.","........"],
    "I": ["..####..","...##...","...##...","...##...","...##...","...##...","..####..","........"],
    "J": ["...####.",".....##.",".....##.",".....##.",".##..##.",".##..##.","..####..","........"],
    "K": [".##..##.",".##.##..",".####...",".###....",".####...",".##.##..",".##..##.","........"],
    "L": [".##.....",".##.....",".##.....",".##.....",".##.....",".##.....",".######.","........"],
    "M": ["##...##.","###.###.","#######.","##.#.##.","##...##.","##...##.","##...##.","........"],
    "N": [".##..##.",".###.##.",".######.",".##.###.",".##..##.",".##..##.",".##..##.","........"],
    "O": ["..####..",".##..##.",".##..##.",".##..##.",".##..##.",".##..##.","..####..","........"],
    "P": [".#####..",".##..##.",".##..##.",".#####..",".##.....",".##.....",".##.....","........"],
    "Q": ["..####..",".##..##.",".##..##.",".##..##.",".##.###.",".##..##.","..###.#.","........"],
    "R": [".#####..",".##..##.",".##..##.",".#####..",".##.##..",".##..##.",".##..##.","........"],
    "S": ["..####..",".##..##.",".##.....","..####..",".....##.",".##..##.","..####..","........"],
    "T": [".######.","...##...","...##...","...##...","...##...","...##...","...##...","........"],
    "U": [".##..##.",".##..##.",".##..##.",".##..##.",".##..##.",".##..##.","..####..","........"],
    "V": [".##..##.",".##..##.",".##..##.",".##..##.",".##..##.","..####..","...##...","........"],
    "W": ["##...##.","##...##.","##...##.","##.#.##.","#######.","###.###.","##...##.","........"],
    "X": [".##..##.",".##..##.","..####..","...##...","..####..",".##..##.",".##..##.","........"],
    "Y": [".##..##.",".##..##.","..####..","...##...","...##...","...##...","...##...","........"],
    "Z": [".######.",".....##.","....##..","...##...","..##....",".##.....",".######.","........"],
    "-": ["........","........","........",".######.","........","........","........","........"],
    "+": ["........","...##...","...##...",".######.","...##...","...##...","........","........"],
    "=": ["........","........",".######.","........",".######.","........","........","........"],
    ":": ["........","...##...","...##...","........","...##...","...##...","........","........"],
    "!": ["...##...","...##...","...##...","...##...","...##...","........","...##...","........"],
    "/": [".....##.","....##..","...##...","..##....",".##.....",".#......","........","........"],
    ".": ["........","........","........","........","........","...##...","...##...","........"],
    "<": ["....##..","...##...","..##....",".##.....","..##....","...##...","....##..","........"],
    ">": ["..##....","...##...","....##..",".....##.","....##..","...##...","..##....","........"],
    "[": ["..####..","..##....","..##....","..##....","..##....","..##....","..####..","........"],
    "]": ["..####..","....##..","....##..","....##..","....##..","....##..","..####..","........"],
    "(": ["...##...","..##....",".##.....",".##.....",".##.....","..##....","...##...","........"],
    ")": ["..##....","...##...","....##..","....##..","....##..","...##...","..##....","........"],
}


def stamp_crisp_font(pgt, pct, base_offset=0, fg_col=15, bg_col=1):
    for ch, rows in FONT_CRISP.items():
        assert len(rows) == 8 and all(len(r) == 8 for r in rows), f"Bad glyph {ch}"
        assert all(r[7] == "." for r in rows), f"Glyph {ch} touches right edge!"
        assert rows[7] == "........", f"Glyph {ch} touches bottom edge!"
    for code in range(32, 96):
        ch = chr(code)
        rows = FONT_CRISP.get(ch, FONT_CRISP[" "])
        put_tile(pgt, pct, code + base_offset, rows, {".": bg_col, "#": fg_col}, bg_col)


def build_tactics_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)

    # 0: VOID BLACK
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)

    # Crisp Non-Touching ASCII: White ($0F) in 32..95, Soft Gray ($0E) in 128..191 (+96)
    stamp_crisp_font(pgt, pct, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt, pct, base_offset=96, fg_col=14, bg_col=1)

    # Clean Hairline Window Border Tiles (1..7, Soft Gray $0E on Black $01):
    put_tile(pgt, pct, 1, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 14}, 1)  # H
    put_tile(pgt, pct, 2, ["...#...."] * 8, {".": 1, "#": 14}, 1)  # V
    put_tile(pgt, pct, 3, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1)  # TL
    put_tile(pgt, pct, 4, ["........","........","........","####....","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1)  # TR
    put_tile(pgt, pct, 5, ["...#....","...#....","...#....","...#####","........","........","........","........"], {".": 1, "#": 14}, 1)  # BL
    put_tile(pgt, pct, 6, ["...#....","...#....","...#....","####....","........","........","........","........"], {".": 1, "#": 14}, 1)  # BR
    put_tile(pgt, pct, 7, ["...#....","...#....","...#....","########","........","........","........","........"], {".": 1, "#": 14}, 1)  # T-up

    # ========================================================================
    # 16x16 TACTICAL TERRAIN BLOCKS (4 tiles each)
    # Allocation:
    #   8..31   (24 tiles = 6 blocks): PLAIN(8), WOODS(12), MOUNT(16), RIVER(20), BRIDGE(24), MOVE_PLAIN(28)
    #   96..127 (32 tiles = 8 blocks): TOWN_N(96), TOWN_B(100), TOWN_R(104), CASTLE_B(108), CASTLE_R(112),
    #                                  MOVE_WOODS(116), MOVE_BRIDGE(120), CASTLE_N(124)
    #   192..239(48 tiles = 12 blocks):
    #     192..207: BLUE Units (SPEAR=192, HORSE=196, ARCHR=200, LORD=204)
    #     208..223: RED  Units (SPEAR=208, HORSE=212, ARCHR=216, LORD=220)
    #     224..239: DONE Units (SPEAR=224, HORSE=228, ARCHR=232, LORD=236)
    #   240..251(12 tiles = 3 blocks): MOVE_TOWN(240), MOVE_CASTLE(244), MOVE_MOUNT(248)
    # ========================================================================

    # 8: PLAIN (Calm Dark Emerald $0C with subtle tactical grid dot $02)
    t_plain = [
        "gGGGGGGGGGGGGGGg",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "gGGGGGGGGGGGGGGg",
    ]
    put_16x16(pgt, pct, 8, t_plain, {"G": 12, "g": 2}, 12, "TAC_PLAIN")

    # 12: WOODS (Crisp Emerald Pine Canopy $03 on Dark Green $0C)
    t_woods = [
        "GGGGGGGGGGGGGGGG",
        "GGGEEGGGGGGEEGGG",
        "GGEEEEGGGGEEEEGG",
        "GEEEEEEGGEEEEEEG",
        "GEEEEEEGGEEEEEEG",
        "GGGEEGGGGGGEEGGG",
        "GGGGGGEEEEGGGGGG",
        "GGGGGEEEEEEGGGGG",
        "GGGGEEEEEEEEGGGG",
        "GGGGEEEEEEEEGGGG",
        "GGGEEEEEEEEEEGGG",
        "GGGGGGEEEEGGGGGG",
        "GGKGGGGKKGGGGKGG",
        "GGKGGGGKKGGGGKGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16(pgt, pct, 12, t_woods, {"G": 12, "E": 3, "K": 1}, 12, "TAC_WOODS")

    # 16: MOUNTAIN (Architectural Slate/White Alpine Peak on Black $01!)
    t_mount = [
        ".......WW.......",
        "......WWWW......",
        ".....WWWWWW.....",
        "....WWWWWWWW....",
        "...WW.WWWW.WW...",
        "..GGGGGGGGGGGG..",
        "..GGGG.GGGGGGG..",
        ".GGGGGGGGGGGGGG.",
        ".GGGGG.GGGGGGGG.",
        "GGGGGGGGGGGGGGGG",
        "GGG.GGGGGG.GGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGG.GGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GG.GGGGGGGGGG.GG",
        "................",
    ]
    put_16x16(pgt, pct, 16, t_mount, {".": 1, "W": 15, "G": 14}, 1, "TAC_MOUNT")

    # 20: RIVER (Deep Cobalt Blue $04 with Light Blue $05 ripples)
    t_river = [
        "BBBBBBBBBBBBBBBB",
        "BBLLLBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBLLLBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBLLLBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBLLLBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBLLLBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBLLLBBB",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
    ]
    put_16x16(pgt, pct, 20, t_river, {"B": 4, "L": 5}, 4, "TAC_RIVER")

    # 24: WOODEN BRIDGE (Horizontal Ochre Planks $0A across Deep Blue River $04)
    t_bridge = [
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
        "YYYYYYYYYYYYYYYY",
        "YKKYKKYKKYKKYKKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YKKYKKYKKYKKYKKY",
        "YYYYYYYYYYYYYYYY",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
    ]
    put_16x16(pgt, pct, 24, t_bridge, {"B": 4, "Y": 10, "K": 1}, 4, "TAC_BRIDGE")

    # 28: MOVE_PLAIN (Clean Cyan Corner Brackets + Subtle Center Pip on Dark Green $0C)
    t_move_plain = [
        "CCCGGGGGGGGGGCCC",
        "CGGGGGGGGGGGGGGC",
        "CGGGGGGGGGGGGGGC",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGCCGGGGGGG",
        "GGGGGGGCCGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "CGGGGGGGGGGGGGGC",
        "CGGGGGGGGGGGGGGC",
        "CCCGGGGGGGGGGCCC",
    ]
    put_16x16(pgt, pct, 28, t_move_plain, {"G": 12, "C": 7}, 12, "TAC_MOVE_PLAIN")

    # Town & Castle Generator (with distinct owner banner roof color: Neutral=$0E, Blue=$07, Red=$08!)
    def make_town(roof_col):
        art = [
            "................",
            ".......FF.......",
            "......FFFF......",
            ".....FFFFFF.....",
            "....FFFFFFFF....",
            "...FFFFFFFFFF...",
            "..FFFFFFFFFFFF..",
            ".FFFFFFFFFFFFFF.",
            "...GGGGGGGGGG...",
            "...G..GGGG..G...",
            "...G..GGGG..G...",
            "...GGGG..GGGG...",
            "...GGGG..GGGG...",
            "...GGGG..GGGG...",
            "..GGGGGGGGGGGG..",
            "................",
        ]
        return art, {".": 1, "F": roof_col, "G": 14}

    def make_castle(flag_col):
        art = [
            ".......FF.......",
            ".......FFFFF....",
            ".......FFFFF....",
            ".......FF.......",
            "..WW..WWWW..WW..",
            "..WW..WWWW..WW..",
            "..WWWWWWWWWWWW..",
            "..GGGGGGGGGGGG..",
            ".GGGGGGGGGGGGGG.",
            ".GGG..GGGG..GGG.",
            ".GGGGGGGGGGGGGG.",
            ".GGGGGG..GGGGGG.",
            ".GGGGGG..GGGGGG.",
            ".GGGGGG..GGGGGG.",
            "GGGGGGGGGGGGGGGG",
            "................",
        ]
        return art, {".": 1, "F": flag_col, "W": 15, "G": 14}

    for tid, col, nm in [(96, 14, "TOWN_N"), (100, 7, "TOWN_B"), (104, 8, "TOWN_R")]:
        a, cm = make_town(col)
        put_16x16(pgt, pct, tid, a, cm, 1, nm)
    for tid, col, nm in [(108, 7, "CASTLE_B"), (112, 8, "CASTLE_R"), (124, 14, "CASTLE_N")]:
        a, cm = make_castle(col)
        put_16x16(pgt, pct, tid, a, cm, 1, nm)

    # TERRAIN-PRESERVING REACHABLE HIGHLIGHT TILES (0 TMS9918A clash — terrain stays 100% visible!)
    # 116: MOVE_WOODS (Cyan corner brackets on rows 0..1 & 14..15, full Emerald pine trees on rows 2..13!)
    t_mv_woods = [
        "CCCGGGGGGGGGGCCC",
        "CGGGGGGGGGGGGGGC",
        "GGEEEEGGGGEEEEGG",
        "GEEEEEEGGEEEEEEG",
        "GEEEEEEGGEEEEEEG",
        "GGGEEGGGGGGEEGGG",
        "GGGGGGEEEEGGGGGG",
        "GGGGGEEEEEEGGGGG",
        "GGGGEEEEEEEEGGGG",
        "GGGGEEEEEEEEGGGG",
        "GGGEEEEEEEEEEGGG",
        "GGGGGGEEEEGGGGGG",
        "GGKGGGGKKGGGGKGG",
        "GGKGGGGKKGGGGKGG",
        "CGGGGGGGGGGGGGGC",
        "CCCGGGGGGGGGGCCC",
    ]
    put_16x16(pgt, pct, 116, t_mv_woods, {"G": 12, "E": 3, "K": 1, "C": 7}, 12, "TAC_MOVE_WOODS")

    # 120: MOVE_BRIDGE (Cyan highlight rails on rows 0..1 & 14..15, full Ochre bridge planks on rows 2..13!)
    t_mv_bridge = [
        "CCCCCCCCCCCCCCCC",
        "CBBBBBBBBBBBBBBC",
        "YYYYYYYYYYYYYYYY",
        "YKKYKKYKKYKKYKKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YYYYYYYYYYYYYYYY",
        "YYKYYKYYKYYKYYKY",
        "YKKYKKYKKYKKYKKY",
        "YYYYYYYYYYYYYYYY",
        "CBBBBBBBBBBBBBBC",
        "CCCCCCCCCCCCCCCC",
    ]
    put_16x16(pgt, pct, 120, t_mv_bridge, {"B": 4, "Y": 10, "K": 1, "C": 7}, 4, "TAC_MOVE_BRIDGE")

    # 240: MOVE_TOWN (Cyan corner brackets + Cyan-lit roof + crisp Gray village house!)
    t_mv_town = [
        "CCC..........CCC",
        "C..............C",
        "......CCCC......",
        ".....CCCCCC.....",
        "....CCCCCCCC....",
        "...CCCCCCCCCC...",
        "..CCCCCCCCCCCC..",
        ".CCCCCCCCCCCCCC.",
        "...GGGGGGGGGG...",
        "...G..GGGG..G...",
        "...G..GGGG..G...",
        "...GGGG..GGGG...",
        "...GGGG..GGGG...",
        "...GGGGGGGGGG...",
        "C..............C",
        "CCC..........CCC",
    ]
    put_16x16(pgt, pct, 240, t_mv_town, {".": 1, "C": 7, "G": 14}, 1, "TAC_MOVE_TOWN")

    # 244: MOVE_CASTLE (Cyan corner brackets + Castle silhouette!)
    t_mv_castle = [
        "CCC....CC....CCC",
        "C......CCCCC...C",
        ".......CC.......",
        "..WW..WWWW..WW..",
        "..WW..WWWW..WW..",
        "..WWWWWWWWWWWW..",
        "..GGGGGGGGGGGG..",
        ".GGGGGGGGGGGGGG.",
        ".GGG..GGGG..GGG.",
        ".GGGGGGGGGGGGGG.",
        ".GGGGGG..GGGGGG.",
        ".GGGGGG..GGGGGG.",
        ".GGGGGG..GGGGGG.",
        "GGGGGGGGGGGGGGGG",
        "C..............C",
        "CCC..........CCC",
    ]
    put_16x16(pgt, pct, 244, t_mv_castle, {".": 1, "C": 7, "W": 15, "G": 14}, 1, "TAC_MOVE_CASTLE")

    # 248: MOVE_MOUNT (Cyan corner brackets + Alpine mountain!)
    t_mv_mount = [
        "CCC..........CCC",
        "C..............C",
        ".....WWWWWW.....",
        "....WWWWWWWW....",
        "...WW.WWWW.WW...",
        "..GGGGGGGGGGGG..",
        "..GGGG.GGGGGGG..",
        ".GGGGGGGGGGGGGG.",
        ".GGGGG.GGGGGGGG.",
        "GGGGGGGGGGGGGGGG",
        "GGG.GGGGGG.GGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGG.GGGGGGG",
        "GG.GGGGGGGGGG.GG",
        "C..............C",
        "CCC..........CCC",
    ]
    put_16x16(pgt, pct, 248, t_mv_mount, {".": 1, "C": 7, "W": 15, "G": 14}, 1, "TAC_MOVE_MOUNT")

    # ========================================================================
    # 4 HISTORICAL UNIT CLASSES (16x16px, super iconic silhouettes!)
    # Strictly <=2 colors per 8px scanline: Faction Color 'C' + Crisp White 'W' on Black '.'!
    # ========================================================================
    # 0: SPEAR (Ashigaru with Jingasa conical hat + tall Yari spear!)
    u_spear = [
        "............WW..",
        "...........WWW..",
        ".....WWWW...W...",
        "...WWWWWWWW.W...",
        "..CCCCCCCCCCW...",
        "....CCCCCC..W...",
        "....CCCCCC..W...",
        "...CCCCCCCC.W...",
        "..CCCCCCCCCCW...",
        "..CC.CCCC.CCW...",
        ".....CCCC...W...",
        "....CCCCCC..W...",
        "....CC..CC..W...",
        "...CCC..CCC.W...",
        "..CCC....CCCW...",
        "................",
    ]
    # Note lines 2..3 have '.', W (2 colors). Line 4 has '.', C, W -> 3 colors on right half!
    # Keep spear shaft on right half same color C on lines 4..14, and shiny White steel spearhead on lines 0..3!
    u_spear = [
        "............WW..",
        "...........WWWW.",
        ".....WWWW...WW..",
        "...WWWWWWWW.WW..",
        "..CCCCCCCCCC.C..",
        "....CCCCCC...C..",
        "....CCCCCC...C..",
        "...CCCCCCCC..C..",
        "..CCCCCCCCCC.C..",
        "..CC.CCCC.CC.C..",
        ".....CCCC....C..",
        "....CCCCCC...C..",
        "....CC..CC...C..",
        "...CCC..CCC..C..",
        "..CCC....CCC.C..",
        "................",
    ]

    # 1: HORSE (Samurai Cavalry Knight charging right!)
    u_horse = [
        ".......WWWW.....",
        "......WWWWWW....",
        "......CCCCCC....",
        ".....CCCCCCCC...",
        "....CCCCCCCCCC..",
        "..CCCCCCCCCCCCC.",
        ".CCCCCCCCCCCCCCC",
        ".CCCCCCCCCCCCCCC",
        "..CCCCCCCCCCCCC.",
        "..CCCCCCCCCCC...",
        "..CC.CCCCCC.CC..",
        "..CC..CCCC..CC..",
        ".CC...CC....CC..",
        ".CC..CC.....CC..",
        "CC..........CC..",
        "................",
    ]

    # 2: ARCHR (Samurai Yumi Longbowman!)
    u_archr = [
        "...........WW...",
        "....WWWW....WW..",
        "...WWWWWW....W..",
        "....CCCC.....C..",
        "...CCCCCC....C..",
        "..CCCCCCCCCCCC..",
        "..CCCCCCCCCCCC..",
        "...CCCCCC....C..",
        "....CCCCCC...C..",
        "....CCCCCC..C...",
        "....CC..CC.C....",
        "...CCC..CCC.....",
        "...CC....CC.....",
        "..CCC....CCC....",
        "................",
        "................",
    ]

    # 3: LORD (Daimyo Warlord with Crescent Kabuto Helmet Crest!)
    u_lord = [
        "..WW........WW..",
        "..WWW......WWW..",
        "...WWWWWWWWWW...",
        "....WWWWWWWW....",
        "....CCCCCCCC....",
        "...CCCCCCCCCC...",
        "..CCCCCCCCCCCC..",
        ".CCCC.CCCC.CCCC.",
        ".CCC..CCCC..CCC.",
        ".....CCCCCC.....",
        "....CCCCCCCC....",
        "...CCCCCCCCCC...",
        "...CCCC..CCCC...",
        "..CCCC....CCCC..",
        "..CCC......CCC..",
        "................",
    ]

    unit_arts = [u_spear, u_horse, u_archr, u_lord]
    # 192..207 = BLUE (Cyan $07 + White $0F), 208..223 = RED (Red $08 + White $0F), 224..239 = DONE (Soft Gray $0E + Gray $0E)
    for ui, art in enumerate(unit_arts):
        put_16x16(pgt, pct, 192 + ui * 4, art, {".": 1, "C": 7,  "W": 15}, 1, f"U_B{ui}")
        put_16x16(pgt, pct, 208 + ui * 4, art, {".": 1, "C": 8,  "W": 15}, 1, f"U_R{ui}")
        put_16x16(pgt, pct, 224 + ui * 4, art, {".": 1, "C": 14, "W": 14}, 1, f"U_D{ui}")

    # Sprites (16x16 mode $E2):
    # 0: Tactical Selection Cursor Reticle (crisp corner brackets!)
    sp_cur = [
        "#####......#####",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#####......#####",
    ]
    # 1: Selected Unit Corner Brackets (inner glow)
    sp_sel = [
        "................",
        ".####......####.",
        ".#............#.",
        ".#............#.",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".#............#.",
        ".#............#.",
        ".####......####.",
        "................",
    ]
    # 2: Combat Slash Impact Burst!
    sp_hit = [
        "..............##",
        ".............###",
        "............###.",
        "...........###..",
        "....#.....###...",
        ".....#...###....",
        "......#.###.....",
        ".......###......",
        "......###.#.....",
        ".....###...#....",
        "....###.....#...",
        "...###..........",
        "..###...........",
        ".###............",
        "###.............",
        "##..............",
    ]
    sgt = b"".join(make_16x16_spr(s) for s in [sp_cur, sp_sel, sp_hit])

    # Kawanakajima Historical River-Crossing Battlefield (11 cols x 9 rows = 99B):
    # Terrain IDs: 0=PLAIN, 1=WOODS, 2=MOUNT, 3=RIVER, 4=BRIDGE, 5=TOWN, 6=CASTLE
    # Ownership map (99B): 0=NEUTRAL, 1=BLUE, 2=RED
    MAP_STR = [
        "MM..W.R.WMM",  # y=0
        "M.T..WR..TM",  # y=1 (North neutral towns on both banks!)
        "..W..BR.W..",  # y=2 (Wait: bridge at x=5? River is col 5! Let's make col 5 River with bridges at y=2 and y=6!)
        "....WRW....",  # y=3
        ".C...R...C.",  # y=4 (Blue Castle at (1,4), Red Castle at (9,4)!)
        "....WRW....",  # y=5
        "..W..BR.W..",  # y=6
        "M.T..WR..TM",  # y=7
        "MM..W.R.WMM",  # y=8
    ]
    # Clean symmetrical Kawanakajima river at col 5 (bridges at (5,2) and (5,6)!):
    MAP_STR = [
        "MM..WRW..MM",  # y=0
        "M.T..R..T.M",  # y=1
        "..W..B..W..",  # y=2 (North Bridge!)
        "....WRW....",  # y=3
        ".C...R...C.",  # y=4 (Blue HQ (1,4), Red HQ (9,4))
        "....WRW....",  # y=5
        "..W..B..W..",  # y=6 (South Bridge!)
        "M.T..R..T.M",  # y=7
        "MM..WRW..MM",  # y=8
    ]
    assert len(MAP_STR) == 9 and all(len(r) == 11 for r in MAP_STR)
    tmap = {".": 0, "W": 1, "M": 2, "R": 3, "B": 4, "T": 5, "C": 6}
    terr = bytearray()
    own = bytearray()
    for y in range(9):
        for x in range(11):
            ch = MAP_STR[y][x]
            terr.append(tmap[ch])
            if ch == "C":
                own.append(1 if x < 5 else 2)
            else:
                own.append(0)

    with open(os.path.join(OUT_DIR, "tac_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "tac_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "tac_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "tac_map.bin"), "wb") as f: f.write(terr + own)
    print(f"Built SHOGUN TACTICS assets (11x9 map+own = {len(terr)+len(own)}B, 0 TMS9918A color clashes!)")


if __name__ == "__main__":
    build_tactics_assets()
