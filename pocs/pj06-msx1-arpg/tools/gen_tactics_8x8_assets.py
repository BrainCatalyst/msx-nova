#!/usr/bin/env python3
"""
PJ06 WAVE 2 — SHOGUN TACTICS 8x8: GRAND KAWANAKAJIMA (build/wave2_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 8x8 tiles, sprites & 22x18 grand map for:
  pj06_tactics_slg_8x8.rom — Wide-Theater 22x18 Zero-Scroll Historical Tactical SLG
    - 22x18 Grand Battlefield (396 cells = 4x area of 16x16 edition!) + Right Inspector + Bottom Log
    - 7 Terrains + 6 Terrain-Preserving Cyan Reachable Highlights (all 8x8px, 0 color clash!)
    - 4 Iconic 8x8 Unit Classes (Spear/Horse/Archer/Lord) x 3 States (Blue/Red/Done) up to 24 units!
    - Crisp Non-Touching 6x7/7x7 MSX1 Font (guaranteed >=1px gap between all adjacent characters!)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave2_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_8x8_spr
from gen_tactics_assets import stamp_crisp_font


def put_checked(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def build_tactics_8x8_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)

    # 0: VOID BLACK
    put_checked(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "T8_VOID")

    # Crisp Non-Touching ASCII: White ($0F) in 32..95, Soft Gray ($0E) in 128..191 (+96)
    stamp_crisp_font(pgt, pct, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt, pct, base_offset=96, fg_col=14, bg_col=1)

    # Hairline Window Borders (1..7, Soft Gray $0E on Black $01)
    put_checked(pgt, pct, 1, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 14}, 1, "B_H")
    put_checked(pgt, pct, 2, ["...#...."] * 8, {".": 1, "#": 14}, 1, "B_V")
    put_checked(pgt, pct, 3, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1, "B_TL")
    put_checked(pgt, pct, 4, ["........","........","........","####....","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1, "B_TR")
    put_checked(pgt, pct, 5, ["...#....","...#....","...#....","...#####","........","........","........","........"], {".": 1, "#": 14}, 1, "B_BL")
    put_checked(pgt, pct, 6, ["...#....","...#....","...#....","####....","........","........","........","........"], {".": 1, "#": 14}, 1, "B_BR")
    put_checked(pgt, pct, 7, ["...#....","...#....","...#....","########","........","........","........","........"], {".": 1, "#": 14}, 1, "B_TU")

    # ========================================================================
    # 8x8 GRAND-THEATER TERRAIN TILES (8..18)
    # ========================================================================
    # 8: PLAIN (Calm Dark Emerald $0C with subtle corner grid dot $02)
    put_checked(pgt, pct, 8, [
        "gGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
    ], {"G": 12, "g": 2}, 12, "T8_PLAIN")

    # 9: WOODS (Crisp Pine Tree $03 on Dark Green $0C + Black trunk)
    put_checked(pgt, pct, 9, [
        "GGGEEGGG",
        "GGEEEEGG",
        "GEEEEEEg",  # replace g->G below
        "GGEEEEGG",
        "GEEEEEEg",
        "EEEEEEEE",
        "GGGKKGGG",
        "GGGGGGGG",
    ][:2] + [
        "GEEEEEGG",
        "GGEEEEGG",
        "GEEEEEEg".replace("g", "G"),
        "EEEEEEEE",
        "GGGKKGGG",
        "GGGGGGGG",
    ], {"G": 12, "E": 3, "K": 1}, 12, "T8_WOODS")

    # 10: MOUNTAIN (Snowcap White $0F + Slate Gray $0E peak on Black $01)
    put_checked(pgt, pct, 10, [
        "...WW...",
        "..WWWW..",
        ".WWWWWW.",
        ".GGGGGG.",
        "GGGG.GGG",
        "GGGGGGGG",
        "GG.GGGGG",
        "........",
    ], {".": 1, "W": 15, "G": 14}, 1, "T8_MOUNT")

    # 11: RIVER (Deep Cobalt $04 + Light Blue $05 ripples)
    put_checked(pgt, pct, 11, [
        "BBBBBBBB",
        "BBLBBBBB",
        "BBBBBBBB",
        "BBBBBLBB",
        "BBBBBBBB",
        "BBBLBBBB",
        "BBBBBBBB",
        "BBBBBBBB",
    ], {"B": 4, "L": 5}, 4, "T8_RIVER")

    # 12: BRIDGE (Ochre $0A horizontal planks across Deep Blue River $04)
    put_checked(pgt, pct, 12, [
        "BBBBBBBB",
        "YYYYYYYY",
        "YKYKYKYK",
        "YYYYYYYY",
        "KYKYKYKY",
        "YYYYYYYY",
        "BBBBBBBB",
        "BBBBBBBB",
    ], {"B": 4, "Y": 10, "K": 1}, 4, "T8_BRIDGE")

    # 13..15: TOWN (Neutral=$0E, Blue=$07, Red=$08 roof + Gray $0E walls)
    for tid, col, nm in [(13, 14, "T8_TOWN_N"), (14, 7, "T8_TOWN_B"), (15, 8, "T8_TOWN_R")]:
        put_checked(pgt, pct, tid, [
            "...FF...",
            "..FFFF..",
            ".FFFFFF.",
            "FFFFFFFF",
            ".GGGGGG.",
            ".GG..GG.",
            ".GGGGGG.",
            "........",
        ], {".": 1, "F": col, "G": 14}, 1, nm)

    # 16..18: CASTLE (Blue=$07, Red=$08, Neutral=$0E flag + White/Gray Keep)
    for tid, col, nm in [(16, 7, "T8_CAS_B"), (17, 8, "T8_CAS_R"), (18, 14, "T8_CAS_N")]:
        put_checked(pgt, pct, tid, [
            "...FFF..",
            "...F....",
            ".W.WW.W.",
            ".WWWWWW.",
            ".GGGGGG.",
            ".GG..GG.",
            "GGGGGGGG",
            "........",
        ], {".": 1, "F": col, "W": 15, "G": 14}, 1, nm)

    # ========================================================================
    # 8x8 TERRAIN-PRESERVING REACHABLE HIGHLIGHT TILES (20..25, Cyan $07!)
    # ========================================================================
    # 20: MOVE_PLAIN
    put_checked(pgt, pct, 20, [
        "CCGGGGCC",
        "CGGGGGGC",
        "GGGGGGGG",
        "GGGCCGGG",
        "GGGCCGGG",
        "GGGGGGGG",
        "CGGGGGGC",
        "CCGGGGCC",
    ], {"G": 12, "C": 7}, 12, "T8_MV_PLAIN")

    # 21: MOVE_WOODS (Cyan top/bottom corner ticks + Emerald pine inside!)
    put_checked(pgt, pct, 21, [
        "CCGGGGCC",
        "GGEEEEGG",
        "GEEEEEEg".replace("g", "G"),
        "GGEEEEGG",
        "GEEEEEEg".replace("g", "G"),
        "EEEEEEEE",
        "GGGKKGGG",
        "CCGGGGCC",
    ], {"G": 12, "E": 3, "K": 1, "C": 7}, 12, "T8_MV_WOODS")

    # 22: MOVE_MOUNT (Cyan corner ticks + snowcap & slate mountain!)
    put_checked(pgt, pct, 22, [
        "CC....CC",
        "..WWWW..",
        ".WWWWWW.",
        ".GGGGGG.",
        "GGGG.GGG",
        "GGGGGGGG",
        "GG.GGGGG",
        "CC....CC",
    ], {".": 1, "W": 15, "G": 14, "C": 7}, 1, "T8_MV_MOUNT")

    # 23: MOVE_BRIDGE (Cyan highlight rails + Ochre planks!)
    put_checked(pgt, pct, 23, [
        "CCCCCCCC",
        "YYYYYYYY",
        "YKYKYKYK",
        "YYYYYYYY",
        "KYKYKYKY",
        "YYYYYYYY",
        "BBBBBBBB",
        "CCCCCCCC",
    ], {"B": 4, "Y": 10, "K": 1, "C": 7}, 4, "T8_MV_BRIDGE")

    # 24: MOVE_TOWN (Cyan lit roof + corners + Gray house!)
    put_checked(pgt, pct, 24, [
        "C..CC..C",
        "..CCCC..",
        ".CCCCCC.",
        "CCCCCCCC",
        ".GGGGGG.",
        ".GG..GG.",
        ".GGGGGG.",
        "CC....CC",
    ], {".": 1, "C": 7, "G": 14}, 1, "T8_MV_TOWN")

    # 25: MOVE_CASTLE (Cyan lit flag + corners + White/Gray castle!)
    put_checked(pgt, pct, 25, [
        "C..CCC.C",
        "...C....",
        ".W.WW.W.",
        ".WWWWWW.",
        ".GGGGGG.",
        ".GG..GG.",
        "GGGGGGGG",
        "CC....CC",
    ], {".": 1, "C": 7, "W": 15, "G": 14}, 1, "T8_MV_CASTLE")

    # ========================================================================
    # 4 ICONIC 8x8 UNIT CLASSES x 3 STATES (96..107, strictly <=2 colors/line!)
    # ========================================================================
    # 0: SPEAR (Conical Jingasa helmet + tall right-side Yari spear)
    u8_spear = [
        "......W.",
        "..WW..W.",
        ".WWWW.W.",
        "..CC..C.",
        ".CCCC.C.",
        "..CC..C.",
        ".CC.C.C.",
        "........",
    ]
    # 1: HORSE (Charging Cavalry Knight silhouette)
    u8_horse = [
        "...WW...",
        "..WWWW..",
        "..CCCC..",
        ".CCCCCC.",
        "CCCCCCCC",
        ".CC..CC.",
        "CC....CC",
        "........",
    ]
    # 2: ARCHER (Longbowman with curved Yumi bow on right)
    u8_archr = [
        "..WW..W.",
        "..WW...W",
        ".CCCC..C",
        "CCCCCCC.",
        ".CCCC..C",
        "..CC..C.",
        ".C..C...",
        "........",
    ]
    # 3: LORD (Daimyo Warlord with Crescent Kabuto Horns!)
    u8_lord = [
        ".W....W.",
        ".WWWWWW.",
        "..CCCC..",
        ".CCCCCC.",
        "CC.CC.CC",
        "..CCCC..",
        ".CC..CC.",
        "........",
    ]

    for ui, art in enumerate([u8_spear, u8_horse, u8_archr, u8_lord]):
        put_checked(pgt, pct, 96  + ui, art, {".": 1, "C": 7,  "W": 15}, 1, f"U8_B{ui}")
        put_checked(pgt, pct, 100 + ui, art, {".": 1, "C": 8,  "W": 15}, 1, f"U8_R{ui}")
        put_checked(pgt, pct, 104 + ui, art, {".": 1, "C": 14, "W": 14}, 1, f"U8_D{ui}")

    # 8x8 Sprites (VDP Reg 1 = $E0, 8B each!)
    sp_cur = [
        "##....##",
        "#......#",
        "........",
        "........",
        "........",
        "........",
        "#......#",
        "##....##",
    ]
    sp_sel = [
        "........",
        ".##..##.",
        ".#....#.",
        "........",
        "........",
        ".#....#.",
        ".##..##.",
        "........",
    ]
    sp_hit = [
        "......##",
        ".....##.",
        "..#.##..",
        "...##...",
        "..##.#..",
        ".##.....",
        "##......",
        "........",
    ]
    sgt = b"".join(make_8x8_spr(s) for s in [sp_cur, sp_sel, sp_hit])

    # ========================================================================
    # 22x18 GRAND KAWANAKAJIMA CAMPAIGN MAP (396 cells!)
    # Winding Chikuma River with 3 Strategic Bridges, 6 Capturable Towns,
    # Saijo-yama Mountain Flanks, Forest Groves, Blue HQ (2,8) & Red HQ (19,9)!
    # ========================================================================
    MAP_22X18 = [
        "MMM....WW.R....WW..MMM",  # y=0
        "MM..T..W..R.....W...MM",  # y=1  (NW Town (4,1))
        "M......W..R..T..W....M",  # y=2  (NE Town (13,2))
        "....WW....B..WW.......",  # y=3  (North Bridge (10,3)!)
        "...WW....WRW..W....T..",  # y=4  (Far East Town (19,4))
        ".........R.R..........",  # y=5  Wait: keep single clean river path (1 tile wide)
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
        "..........R...........",
    ]
    # Hand-crafted balanced, scenic 22x18 Kawanakajima Grand Battlefield:
    MAP_22X18 = [
        "MMM...WW..R...WW...MMM",  # y=0
        "MM..T..W..R....W..T.MM",  # y=1  NW Town (4,1), NE Town (18,1)
        "M......W..R....W.....M",  # y=2
        "...WW.....B.....WW....",  # y=3  North Bridge (10,3)
        "..WW.....WRW.....WW...",  # y=4
        "..........R...........",  # y=5
        ".....W...RR....W......",  # y=6  River bends east from col 10 -> col 11!
        "..W.....W.R.T....W....",  # y=7  Central-East Town (12,7)
        "..C..W....R......W....",  # y=8  Blue HQ Castle (2,8)!
        "....W.....B.....W..C..",  # y=9  Central Hachimanbara Bridge (10,9)! Red HQ Castle (19,9)!
        ".....W..T.R.W.........",  # y=10 Central-West Town (8,10)
        "..........RR.....W....",  # y=11 River bends east col 10 -> col 11!
        "...........R..........",  # y=12
        "..WW......WRW....WW...",  # y=13
        "...WW......B....WW....",  # y=14 South Bridge (11,14)
        "M.....W....R...W.....M",  # y=15
        "MM.T..W....R...W..T.MM",  # y=16 SW Town (3,16), SE Town (18,16)
        "MMM..WW....R..WW...MMM",  # y=17
    ]
    assert len(MAP_22X18) == 18 and all(len(r) == 22 for r in MAP_22X18), [len(r) for r in MAP_22X18]
    # Note: Keep river at col 10 on y=0..10 and col 11 on y=11..17 cleanly connected (at y=6/11)!
    # Let's verify y=6..10 has R at col 10 and Bridge at (10,9):
    MAP_22X18[6] = ".....W....R....W......"
    MAP_22X18[11] = "..........RR.....W...."
    assert all(len(r) == 22 for r in MAP_22X18)

    tmap = {".": 0, "W": 1, "M": 2, "R": 3, "B": 4, "T": 5, "C": 6}
    terr = bytearray()
    own = bytearray()
    for y in range(18):
        for x in range(22):
            ch = MAP_22X18[y][x]
            terr.append(tmap[ch])
            if ch == "C":
                own.append(1 if x < 10 else 2)
            else:
                own.append(0)

    with open(os.path.join(OUT_DIR, "tac8_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "tac8_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "tac8_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "tac8_map.bin"), "wb") as f: f.write(terr + own)
    print(f"Built SHOGUN TACTICS 8x8 assets (22x18 map+own = {len(terr)+len(own)}B, 0 TMS9918A color clashes!)")


if __name__ == "__main__":
    build_tactics_8x8_assets()
