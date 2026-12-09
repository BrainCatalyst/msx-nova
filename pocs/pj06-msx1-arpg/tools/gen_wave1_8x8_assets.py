#!/usr/bin/env python3
"""
PJ06 WAVE 1 (8x8 HIGH-DENSITY EDITIONS) — MSX1 SCREEN 2 Asset Generator
Generates strictly zero-clash 8x8 tiles, 8x8 sprites & full-screen stage maps in build/wave1_8x8_assets/:
  1) BOMBERMAN 8x8    (31x21 Massive Single-Screen Zero-Scroll Arena, 3 stages)
  2) BOULDER DASH 8x8 (32x22 Full Single-Screen Zero-Scroll Cave, 3 caves)
Every 8x8 tile is strictly verified against TMS9918A's 2-color-per-scanline rule.
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave1_8x8_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import FONT_8X8, verify_8x8, make_8x8_spr, stamp_ascii_font


def stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1):
    stamp_ascii_font(pgt, pct, fg_col=fg_hi, bg_col=bg)
    for code in range(32, 96):
        put_tile(pgt, pct, code + 96, FONT_8X8.get(chr(code), FONT_8X8[" "]), {".": bg, "#": fg_lo}, bg)


def put_vtile(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


# ============================================================================
# 1) BOMBERMAN 8x8 ASSETS (31x21 Full Single-Screen High-Contrast Stadium!)
# ============================================================================
def build_bomberman_8x8_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_vtile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "B8_VOID")
    stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1)

    # Tile IDs 1..15 (8x8 ultra-crisp calm high-contrast icons on Pure Black $01 floor!):
    # 1: FLOOR (Pure Black $01 — maximum clarity at 8x8!)
    put_vtile(pgt, pct, 1, ["........"] * 8, {".": 1}, 1, "B8_FLOOR")
    # 2: STEEL PILLAR (Beveled Soft Gray $0E + White $0F top rim, Black $01 1px gap!)
    put_vtile(pgt, pct, 2, [
        "WWWWWWW.",
        "GGGGGGG.",
        "GGGGGGG.",
        "GGGGGGG.",
        "GGGGGGG.",
        "GGGGGGG.",
        "GGGGGGG.",
        "........",
    ], {".": 1, "W": 15, "G": 14}, 1, "B8_STEEL")
    # 3: SOFT BRICK (Warm Terracotta $09/$06 bricks with dark mortar)
    put_vtile(pgt, pct, 3, [
        "HHH.HHH.",
        "BBB.BBB.",
        "........",
        "H.HHH.H.",
        "B.BBB.B.",
        "........",
        "HHH.HHH.",
        "........",
    ], {".": 1, "H": 9, "B": 6}, 1, "B8_BRICK")
    # 4: BOMB F0 (Crisp Light-Blue/Gray round bomb + Amber fuse spark!)
    put_vtile(pgt, pct, 4, [
        "....YY..",
        "...Y....",
        "..GGGG..",
        ".GGGGGG.",
        ".GGGGGG.",
        ".GGGGGG.",
        "..GGGG..",
        "........",
    ], {".": 1, "Y": 11, "G": 14}, 1, "B8_BOMB0")
    # 5: BOMB F1 (Swollen flashing Red/White fuse!)
    put_vtile(pgt, pct, 5, [
        "...RRR..",
        "...R....",
        ".WWWWWW.",
        "WWWWWWWW",
        "WWWWWWWW",
        "WWWWWWWW",
        ".WWWWWW.",
        "........",
    ], {".": 1, "R": 8, "W": 15}, 1, "B8_BOMB1")
    # 6: FLAME CENTER (Red/Amber/White star burst!)
    put_vtile(pgt, pct, 6, [
        "..RRRR..",
        ".YYYYYY.",
        "YYWWWWYY",
        "YWWWWWWY",
        "YWWWWWWY",
        "YYWWWWYY",
        ".YYYYYY.",
        "..RRRR..",
    ], {".": 1, "R": 8, "Y": 11, "W": 15}, 1, "B8_FLC")
    # 7: FLAME HORIZ
    put_vtile(pgt, pct, 7, [
        "........",
        "RRRRRRRR",
        "YYYYYYYY",
        "WWWWWWWW",
        "WWWWWWWW",
        "YYYYYYYY",
        "RRRRRRRR",
        "........",
    ], {".": 1, "R": 8, "Y": 11, "W": 15}, 1, "B8_FLH")
    # 8: FLAME VERT
    put_vtile(pgt, pct, 8, [
        ".RRRRRR.",
        ".YYYYYY.",
        ".WWWWWW.",
        ".YYYYYY.",
        ".YYYYYY.",
        ".WWWWWW.",
        ".YYYYYY.",
        ".RRRRRR.",
    ], {".": 1, "R": 8, "Y": 11, "W": 15}, 1, "B8_FLV")
    # 9: ITEM FIRE+ (Glowing Amber/Red Flame Icon)
    put_vtile(pgt, pct, 9, [
        "...RR...",
        "..RRRR..",
        ".RRRRRR.",
        ".YYYYYY.",
        ".YYYYYY.",
        "..WWWW..",
        "..WWWW..",
        "........",
    ], {".": 1, "R": 8, "Y": 11, "W": 15}, 1, "B8_FIRE")
    # 10: ITEM BOMB+ (Glowing Cyan Bomb Badge)
    put_vtile(pgt, pct, 10, [
        "CCCCCCCC",
        "C......C",
        "C..CC..C",
        "C.CCCC.C",
        "C.CCCC.C",
        "C..CC..C",
        "C......C",
        "CCCCCCCC",
    ], {".": 1, "C": 7}, 1, "B8_BMBUP")
    # 11: EXIT DOOR (Glowing Emerald/White Archway!)
    put_vtile(pgt, pct, 11, [
        "WWWWWWWW",
        "WEEEEEEW",
        "WEWWWWWE",
        "WEWEEWEW",
        "WEWEEWEW",
        "WEWEEWEW",
        "WEEEEEEW",
        "WWWWWWWW",
    ], {"W": 15, "E": 3}, 3, "B8_DOOR")

    # 8x8 Hardware Sprites ($E0 mode, 8B each):
    # 0: Bomberman Walk F0 (Iconic white helmet + eyes + feet!)
    sp_pl0 = [
        "...##...",
        ".######.",
        ".#.##.#.",
        ".######.",
        "..####..",
        ".######.",
        "..#..#..",
        ".##..##.",
    ]
    # 1: Bomberman Walk F1
    sp_pl1 = [
        "...##...",
        ".######.",
        ".#.##.#.",
        ".######.",
        "..####..",
        ".######.",
        ".#....#.",
        "##....##",
    ]
    # 2: Balloom F0 (Cute round balloon)
    sp_en0 = [
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        ".######.",
        "..####..",
        "...##...",
        "........",
    ]
    # 3: Balloom F1
    sp_en1 = [
        "........",
        ".######.",
        "########",
        "##.##.##",
        "########",
        ".######.",
        "..####..",
        "........",
    ]
    # 4: Minvo Chaser (Horned sprite)
    sp_ch0 = [
        "#......#",
        "########",
        "#.#..#.#",
        "########",
        ".######.",
        "..#..#..",
        ".#....#.",
        "........",
    ]
    sgt = b"".join(make_8x8_spr(s) for s in [sp_pl0, sp_pl1, sp_en0, sp_en1, sp_ch0])

    # 3 Spacious 31x21 Single-Screen Bomberman Stages (651B each):
    # Deterministic procedural placement with guaranteed safe corner (1,1),(2,1),(1,2) & enemy corridors!
    def make_bmb8_stage(seed, density_mod):
        g = [[0] * 31 for _ in range(21)]
        for y in range(21):
            for x in range(31):
                if y == 0 or y == 20 or x == 0 or x == 30 or (x % 2 == 0 and y % 2 == 0):
                    g[y][x] = 1  # STEEL
        # Reserved clear zones: player corner + 6 enemy spawn cells (and their 1-tile neighbors)
        enemy_spawns = [(29, 1), (1, 19), (29, 19), (15, 1), (15, 19), (29, 9)]
        reserved = {(1, 1), (2, 1), (1, 2), (3, 2), (2, 3)}
        for ex, ey in enemy_spawns:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                reserved.add((ex + dx, ey + dy))
        rng = seed
        bricks = []
        for y in range(1, 20):
            for x in range(1, 30):
                if g[y][x] != 0 or (x, y) in reserved:
                    continue
                rng = (rng * 1103515245 + 12345) & 0x7FFFFFFF
                if (rng >> 16) % 100 < density_mod:
                    g[y][x] = 2
                    bricks.append((x, y))
        # Guarantee classic near-start items: FIRE+ at (3,1) and BOMB+ at (1,3)!
        g[1][3] = 10  # Hidden FIRE+
        g[3][1] = 11  # Hidden BOMB+
        # Place extra FIRE+ / BOMB+ & EXIT DOOR across arena
        g[9][15] = 10
        g[11][15] = 11
        # Door near far lower-right
        door_pos = (27, 17)
        g[door_pos[1]][door_pos[0]] = 12  # Hidden EXIT DOOR
        return bytes(g[y][x] for y in range(21) for x in range(31))

    stages = make_bmb8_stage(101, 42) + make_bmb8_stage(202, 48) + make_bmb8_stage(303, 52)
    with open(os.path.join(OUT_DIR, "bmb8_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bmb8_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bmb8_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "bmb8_stages.bin"), "wb") as f: f.write(stages)
    print(f"Built BOMBERMAN 8x8 assets (3 x 31x21 stages = {len(stages)}B, 0 color clashes)")


# ============================================================================
# 2) BOULDER DASH 8x8 ASSETS (32x22 Full Single-Screen Zero-Scroll Cave!)
# ============================================================================
def build_boulderdash_8x8_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_vtile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "D8_EMPTY")
    stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1)

    # 1: DIRT (Calm warm Ochre $0A stipple on Black $01 — gentle density for 32x22 full view!)
    put_vtile(pgt, pct, 1, [
        "D.DD.DDD",
        "DDD.DD.D",
        ".DDDD.DD",
        "DD.DDDD.",
        "DDDD.DDD",
        ".DD.DD.D",
        "DDD.DDDD",
        "D.DDD.DD",
    ], {".": 1, "D": 10}, 1, "D8_DIRT")
    # 2: TITANIUM BORDER (Crisp Steel Gray $0E + White $0F top bevel — 0 color clash)
    put_vtile(pgt, pct, 2, [
        "WWWWWWWW",
        "WGGGGGGW",
        "GG....GG",
        "GG....GG",
        "GGGGGGGG",
        "GGGGGGGG",
        "GGGGGGGG",
        "........",
    ], {".": 1, "W": 15, "G": 14}, 14, "D8_TITAN")
    # 3: ROUNDED CAVE BRICK WALL ($06 Dark Red + $0E mortar — rollable!)
    put_vtile(pgt, pct, 3, [
        "GGGGGGGG",
        "BBBGBBBG",
        "BBBGBBBG",
        "GGGGGGGG",
        "BGBBBGBB",
        "BGBBBGBB",
        "GGGGGGGG",
        "BBBGBBBG",
    ], {"G": 14, "B": 6}, 6, "D8_WALL")
    # 4: BOULDER (Chunky round 8x8 stone: White top highlight + Soft Gray body on Black!)
    put_vtile(pgt, pct, 4, [
        "..WWWW..",
        ".WWWWWW.",
        "GGGGGGGG",
        "GG.GGGGG",
        "GGGGGG.G",
        "GGGGGGGG",
        ".GGGGGG.",
        "..GGGG..",
    ], {".": 1, "W": 15, "G": 14}, 1, "D8_BOULDER")
    # 5: DIAMOND F0 (Sparkling Cyan/White 8x8 gem!)
    put_vtile(pgt, pct, 5, [
        "...WW...",
        "..WWWW..",
        ".CCCCCC.",
        "CCC..CCC",
        "CCC..CCC",
        ".CCCCCC.",
        "..WWWW..",
        "...WW...",
    ], {".": 1, "W": 15, "C": 7}, 1, "D8_DIA0")
    # 6: DIAMOND F1 (Twinkling shimmer!)
    put_vtile(pgt, pct, 6, [
        "...CC...",
        "..CCCC..",
        ".WWWWWW.",
        "WWW..WWW",
        "WWW..WWW",
        ".WWWWWW.",
        "..CCCC..",
        "...CC...",
    ], {".": 1, "W": 15, "C": 7}, 1, "D8_DIA1")
    # 7: EXIT OPEN (Glowing Emerald/White Portal)
    put_vtile(pgt, pct, 7, [
        "EEEEEEEE",
        "EWWWWWWE",
        "EWEEEEWE",
        "EWEWWEWE",
        "EWEWWEWE",
        "EWEEEEWE",
        "EWWWWWWE",
        "EEEEEEEE",
    ], {"E": 3, "W": 15}, 3, "D8_EXIT")
    # 8: FIREFLY (Pulsing Red/Amber beetle)
    put_vtile(pgt, pct, 8, [
        "#......#",
        ".RRRRRR.",
        "YY.YY.YY",
        "YYYYYYYY",
        "YYYYYYYY",
        "YY.YY.YY",
        ".RRRRRR.",
        "#......#",
    ], {".": 1, "#": 8, "R": 8, "Y": 11}, 1, "D8_FIREFLY")

    # 8x8 Hardware Sprites ($E0 mode, 8B each):
    sp_rf0 = [
        "..####..",
        ".######.",
        ".#.##.#.",
        "..####..",
        ".######.",
        "..####..",
        "..#..#..",
        ".##..##.",
    ]
    sp_rf1 = [
        "..####..",
        ".######.",
        ".#.##.#.",
        "..####..",
        "########",
        "..####..",
        ".#....#.",
        "##....##",
    ]
    sp_ex = [
        "#..##..#",
        ".#.##.#.",
        "..####..",
        "########",
        "########",
        "..####..",
        ".#.##.#.",
        "#..##..#",
    ]
    sgt = b"".join(make_8x8_spr(s) for s in [sp_rf0, sp_rf1, sp_ex])

    # 3 Spacious Handcrafted 32x22 Full-Screen Caves (704B + 4B header = 708B each):
    CAVE1 = [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P..O...D..O..O...D..O..O..D..T",
        "T....O......O..D...O..D..O.....T",
        "T..D...O..O....O......O....O..DT",
        "T..WWWWWWWW...D....O..D..WWWW..T",
        "T..O....O..O..O..O.....O.......T",
        "T..D..D....D..O....D...O..D..O.T",
        "T......WWWWWWWW...O....D..O..O.T",
        "T..O..O.......D...O..D....O....T",
        "T..D..O..O..O.....D....WWWWWW..T",
        "T.....O..D..O..WWWWWW......O...T",
        "T..D........O......O..D....O..DT",
        "T....O..D......D...O..O..O.....T",
        "T..O....O..D.......D.....D..O..T",
        "T..WWWWWW.....O..O....WWWWW.O..T",
        "T..O...D..   ..O..D..O......D..T",
        "T..D...O.. F ..D..O..O..D..O...T",
        "T..O...O..   ..O..O..D.....O...T",
        "T..D......WWWWWW.....O..D....O.T",
        "T.....O..D......O..D....O..D..ET",
        "T..........O..D.........O......T",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]
    CAVE2 = [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P..O.O..D..O.O..D..O.O..D..O.T",
        "T....O.D..O..O.D..O..O.D..O..D.T",
        "T..O...O..D....O..D....O..D..O.T",
        "T..WWWWWW....WWWWW....WWWWWW...T",
        "T..O....O..O.......O..O....O...T",
        "T..D..O..     ..D..     ..O..D.T",
        "T..O..O..  F  ..O..  F  ..O..O.T",
        "T..O..D..     ..D..     ..D..O.T",
        "T..WWWWWW.....WWWWW.....WWWWWW.T",
        "T.....O....D....O....D....O....T",
        "T..D..O..O..O..O..O..O..O..O..DT",
        "T.....D..O..D..O..D..O..D..O...T",
        "T..WWWW....WWWWWWWW....WWWW....T",
        "T..O..D..O....D....O..D..O..O..T",
        "T..D..O..O..O..O..O..O..O..D..OT",
        "T..O..O..D..O..D..O..D..O..O...T",
        "T.....WWWWWW.......WWWWWW......T",
        "T..D..O....D..O..D....O..D..O..T",
        "T..O....O..D....O..D....O....OET",
        "T..D.......O..D......O..D......T",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]
    CAVE3 = [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P.O.O.O.D.O.O.O.D.O.O.O.D.O..T",
        "T...O.D.O...O.D.O...O.D.O...O..T",
        "T...D.O.D...D.O.D...D.O.D...D..T",
        "T..WWWWWW...WWWWWW...WWWWWW....T",
        "T..O....D...O....D...O....D..O.T",
        "T..O.D..O...O.D..O...O.D..O..O.T",
        "T..D.O..O...D.O..O...D.O..O..D.T",
        "T....WWWWWWWWWWWWWWWWWWWWWW....T",
        "T..O..     ..D..O..     ..D..O.T",
        "T..D..  F  ..O..O..  F  ..O..O.T",
        "T..O..     ..D..D..     ..D..O.T",
        "T..WWWWWW....WWWWWW....WWWWWW..T",
        "T..D....O..D..O...D..O..D....O.T",
        "T..O..O..O..O..O..O..O..O..O.O.T",
        "T..D..D..O..D..D..O..D..D..O.D.T",
        "T....WWWWWW....WWWWWW....WWWW..T",
        "T..O....D..O..D....O..D....O...T",
        "T..D..O....O..O..D....O..D..O..T",
        "T..O..D..O....D..O..D....O..D.ET",
        "T..........O..D......O.........T",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]

    cmap = {" ": 0, ".": 1, "T": 2, "W": 3, "O": 4, "D": 6, "E": 8, "F": 10, "P": 0}
    caves_bin = bytearray()
    for ci, (cave, quota, tlim) in enumerate([(CAVE1, 12, 150), (CAVE2, 16, 160), (CAVE3, 18, 180)]):
        assert len(cave) == 22 and all(len(r) == 32 for r in cave), f"Cave8 {ci} bad dims"
        px = py = 1
        dcount = 0
        cells = bytearray()
        for y in range(22):
            for x in range(32):
                ch = cave[y][x]
                if ch == "P":
                    px, py = x, y
                if ch == "D":
                    dcount += 1
                cells.append(cmap[ch])
        assert dcount >= quota, f"Cave8 {ci} has only {dcount} diamonds < quota {quota}"
        caves_bin.extend(bytes([px, py, quota, tlim]))
        caves_bin.extend(cells)

    with open(os.path.join(OUT_DIR, "bld8_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bld8_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bld8_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "bld8_caves.bin"), "wb") as f: f.write(caves_bin)
    print(f"Built BOULDER DASH 8x8 assets (3 x 32x22 caves = {len(caves_bin)}B, 0 color clashes)")


def main():
    build_bomberman_8x8_assets()
    build_boulderdash_8x8_assets()
    print("Built BOTH Wave 1 8x8 high-density asset packs — 0 TMS9918A color clashes!")


if __name__ == "__main__":
    main()
