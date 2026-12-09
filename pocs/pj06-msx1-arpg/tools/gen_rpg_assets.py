#!/usr/bin/env python3
"""
PJ06 NOVA CHRONICLE — Hybrid Classic RPG Asset Generator (2D Overworld + 2D Town + 3D Dungeon)
Generates build/rpg_assets/*.bin (reusing unified 7-course 3D dungeon assets from build/d3d_assets/):
  - rpg_tiles2d_pgt.bin / rpg_tiles2d_pct.bin (128B each = Bank 0/1 tiles 240..255, 0 color clashes!)
  - rpg_sgt.bin (128B = 8 minimap/landmark sprites + 2-layer 4-way 8x8 Hero Knight sprites)
  - rpg_maps.bin (768B = 4 BFS-verified 16x12 maps: Overworld, Solis Town, Crypt B1F, Crypt B2F)
  - rpg_overbg.bin (simple 16-col horizon/mountain backdrop for Overworld 1st-person battles)
"""
import os
import sys
from collections import deque

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "rpg_assets")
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


def build_2d_tiles():
    """16 crisp 8x8 tiles (mapped to Bank 0 & Bank 1 tiles 240..255) — Monotone + 3 Restrained Accents."""
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)

    def add(idx, rows, cmap, name):
        verify_8x8(rows, cmap, name)
        put_tile(pgt, pct, idx, rows, cmap, 1)

    # 0 (240): VOID
    add(0, ["........"] * 8, {".": 1}, "VOID")

    # 1 (241): PLAINS (calm black with whisper-subtle gray grass ticks)
    add(1, [
        "........",
        "..G.....",
        "........",
        "........",
        "......G.",
        "........",
        "........",
        "........",
    ], {".": 1, "G": 14}, "PLAINS")

    # 2 (242): ROAD / COBBLESTONE FLOOR (quiet soft gray dotted pavers)
    add(2, [
        "........",
        ".G....G.",
        "........",
        "....G...",
        "........",
        ".G....G.",
        "........",
        "........",
    ], {".": 1, "G": 14}, "ROAD")

    # 3 (243): FOREST (restrained Emerald pine trees!)
    add(3, [
        "...GG...",
        "..GGGG..",
        ".GGGGGG.",
        "..GGGG..",
        ".MMMMMM.",
        "MMMMMMMM",
        "...MM...",
        "...MM...",
    ], {".": 1, "G": 3, "M": 2}, "FOREST")

    # 4 (244): MOUNTAIN (White snow peak + Soft Gray rock slopes)
    add(4, [
        "...WW...",
        "..WWWW..",
        ".WW..WW.",
        ".GG..GG.",
        "GGGGGGGG",
        "GG.GG.GG",
        "GGGGGGGG",
        "........",
    ], {".": 1, "W": 15, "G": 14}, "MOUNTAIN")

    # 5 (245): WATER / RIVER (Soft Gray crisp horizontal wave lines)
    add(5, [
        "........",
        ".GG..GG.",
        "G..GG..G",
        "........",
        "........",
        "..GG..GG",
        ".G..GG..",
        "........",
    ], {".": 1, "G": 14}, "WATER")

    # 6 (246): BRIDGE (Amber timber planks!)
    add(6, [
        "YYYYYYYY",
        "........",
        "Y.Y.Y.Y.",
        "Y.Y.Y.Y.",
        "D.D.D.D.",
        "D.D.D.D.",
        "........",
        "DDDDDDDD",
    ], {".": 1, "Y": 11, "D": 10}, "BRIDGE")

    # 7 (247): TOWN / CASTLE ICON (Amber battlements on Overworld!)
    add(7, [
        "Y.YY.Y.Y",
        "YYYYYYYY",
        ".YYYYYY.",
        ".YY..YY.",
        ".DD..DD.",
        "DDDDDDDD",
        "DDD..DDD",
        "DDD..DDD",
    ], {".": 1, "Y": 11, "D": 10}, "TOWN")

    # 8 (248): ECLIPSE CRYPT ENTRANCE (Red ominous cave archway!)
    add(8, [
        "..RRRR..",
        ".RRRRRR.",
        "RRR..RRR",
        "RR....RR",
        "RR....RR",
        "RR....RR",
        "RR....RR",
        "RRRRRRRR",
    ], {".": 1, "R": 8}, "CRYPT")

    # 9 (249): SHRINE / INN (Emerald healing sanctuary cross/emblem!)
    add(9, [
        "..GGGG..",
        ".G.GG.G.",
        "GGGGGGGG",
        ".G.GG.G.",
        ".M.MM.M.",
        "..MMMM..",
        ".MMMMMM.",
        "........",
    ], {".": 1, "G": 3, "M": 2}, "SHRINE_INN")

    # 10 (250): CHEST / ARMORY (Amber iron-bound chest / shop counter!)
    add(10, [
        ".YYYYYY.",
        "YY....YY",
        "YYYYYYYY",
        "Y..YY..Y",
        "D..DD..D",
        "D.DDDD.D",
        "DD....DD",
        ".DDDDDD.",
    ], {".": 1, "Y": 11, "D": 10}, "CHEST_ARMORY")

    # 11 (251): TOWN STONE WALL (Soft Gray masonry matching 3D stone walls!)
    add(11, [
        "GGGGGGGG",
        ".GGG.GGG",
        ".GGG.GGG",
        "........",
        "GG.GGG.G",
        "GG.GGG.G",
        "GG.GGG.G",
        "........",
    ], {".": 1, "G": 14}, "TOWN_WALL")

    # 12 (252): KING / ROYAL THRONE (Amber Crown + Crisp White royal robe!)
    add(12, [
        ".Y.YY.Y.",
        ".YYYYYY.",
        "..WWWW..",
        ".WWWWWW.",
        "WWWWWWWW",
        ".WW..WW.",
        ".GGGGGG.",
        "GGGGGGGG",
    ], {".": 1, "Y": 11, "W": 15, "G": 14}, "KING")

    # 13 (253): ELDER / SAGE NPC (Crisp White cloak + Gray staff)
    add(13, [
        "..WWWW..",
        ".WWWWWW.",
        "..W..W..",
        ".WWWWWW.",
        "G.GGGG..",
        "G.GGGG..",
        "G.G..G..",
        "G.G..G..",
    ], {".": 1, "W": 15, "G": 14}, "ELDER")

    # 14 (254): TOWN GATE / EXIT (Crisp White open archway)
    add(14, [
        "WWWWWWWW",
        "WW....WW",
        "W......W",
        "G......G",
        "G..GG..G",
        "G......G",
        "G......G",
        "G......G",
    ], {".": 1, "W": 15, "G": 14}, "GATE")

    # 15 (255): CASTLE FLOOR / CARPET (Quiet monochrome checkered pavers)
    add(15, [
        "........",
        ".GG..GG.",
        "........",
        "........",
        "........",
        ".GG..GG.",
        "........",
        "........",
    ], {".": 1, "G": 14}, "CARPET")

    with open(os.path.join(OUT_DIR, "rpg_tiles2d_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "rpg_tiles2d_pct.bin"), "wb") as f:
        f.write(pct)


def build_sprites():
    """
    16 Hardware 8x8 Sprites (128B):
      0..3:  Minimap Directional Arrows (N, E, S, W) — 4x4 top-left
      4:     Minimap Stairs/Shrine/Inn marker (4x4 Emerald)
      5:     Minimap Chest/Town/Armory marker (4x4 Amber)
      6:     Minimap Crypt/Boss marker (4x4 Red)
      7:     Minimap Hero Square Dot (4x4 White/Amber for 2D Overworld/Town)
      8..15: 2-Layer 8x8 Medieval Hero Knight Sprite (Down/Up/Left/Right x 2 layers: White $0F + Gray $0E)
    """
    def pad4(g4):
        return [r + "...." for r in g4] + ["........"] * 4

    arr_n = pad4(["..#.", ".###", "####", "...."])
    arr_e = pad4(["##..", "###.", "###.", "##.."])
    arr_s = pad4(["....", "####", ".###", "..#."])
    arr_w = pad4(["..##", ".###", ".###", "..##"])
    mk_st = pad4(["...#", "..##", ".###", "####"])
    mk_ch = pad4(["####", "#..#", "####", "...."])
    mk_cr = pad4([".##.", "####", "####", ".##."])
    mk_hr = pad4([".##.", "####", "####", ".##."])

    # 2-Layer 8x8 Hero Knight (Layer 0: White $0F helmet/face/sword; Layer 1: Soft Gray $0E armor/cloak/boots)
    h_d0 = [
        "..####..",
        ".######.",
        ".#.##.#.",
        "..####..",
        "#......#",
        "#.......",
        "........",
        "........",
    ]
    h_d1 = [
        "........",
        "........",
        "........",
        "........",
        ".######.",
        ".######.",
        "..#..#..",
        ".##..##.",
    ]
    h_u0 = [
        "..####..",
        ".######.",
        ".######.",
        "..####..",
        "#......#",
        ".......#",
        "........",
        "........",
    ]
    h_u1 = h_d1
    h_l0 = [
        "..####..",
        ".######.",
        ".#.####.",
        "..####..",
        "##......",
        "........",
        "........",
        "........",
    ]
    h_l1 = [
        "........",
        "........",
        "........",
        "........",
        "..####..",
        "..#####.",
        "..#..#..",
        ".##..##.",
    ]
    h_r0 = [r[::-1] for r in h_l0]
    h_r1 = [r[::-1] for r in h_l1]

    sgt = bytearray()
    for pat in [arr_n, arr_e, arr_s, arr_w, mk_st, mk_ch, mk_cr, mk_hr,
                h_d0, h_d1, h_u0, h_u1, h_l0, h_l1, h_r0, h_r1]:
        sgt.extend(make_8x8_sprite(pat))
    assert len(sgt) == 128
    with open(os.path.join(OUT_DIR, "rpg_sgt.bin"), "wb") as f:
        f.write(sgt)


# ============================================================================
# 4 HANDCRAFTED 16x12 MAPS (OVERWORLD, SOLIS TOWN, CRYPT B1F, CRYPT B2F)
# ============================================================================
# Overworld encoding (tile_id = 240 + val):
#   1=PLAINS('.'), 2=ROAD('r'), 3=FOREST('T'), 4=MOUNTAIN('^'), 5=WATER('~'),
#   6=BRIDGE('='), 7=TOWN('H'), 8=CRYPT('D'), 9=SHRINE('S'), 10=CHEST('C')
OVERWORLD_MAP = (
    "^^^^^^^^^^^^^^^^",  # y=0
    "^TT..^^^^^^..TT^",  # y=1
    "^T....^^....D.T^",  # y=2  (Eclipse Crypt at 12,2!)
    "^TC...^....r..T^",  # y=3  (Field Gold Chest at 2,3!)
    "^^....~....r..^^",  # y=4
    "^~~~=~~~~~~=~~~^",  # y=5  (Twin Timber Bridges at 4,5 & 11,5!)
    "^...r......r...^",  # y=6
    "^...r..TT..r.TT^",  # y=7
    "^TT.r..TT..r.ST^",  # y=8  (Emerald Healing Shrine at 13,8!)
    "^T..Hrrrrrrr..T^",  # y=9  (Solis Castle Town at 4,9!)
    "^TT...........T^",  # y=10
    "^^^^^^^^^^^^^^^^",  # y=11
)
OW_CHAR = {
    ".": 1, "r": 2, "T": 3, "^": 4, "~": 5,
    "=": 6, "H": 7, "D": 8, "S": 9, "C": 10,
}

# Town of Solis encoding (tile_id = 240 + val):
#   2=ROAD('.'), 11=WALL('#'), 12=KING('K'), 9=INN('I'), 10=ARMORY('A'),
#   13=ELDER('E'), 14=GATE('G'), 15=CARPET('p'), 3=TREE('T')
TOWN_MAP = (
    "################",  # y=0
    "#####pppppp#####",  # y=1  (Royal Throne Hall)
    "#####ppKppp#####",  # y=2  (THE KING at 7,2!)
    "#####pp..pp#####",  # y=3
    "#..#...pp...#..#",  # y=4
    "#..I...pp...A..#",  # y=5  (INN at 3,5; ARMORY at 12,5!)
    "#..#...pp...#..#",  # y=6
    "#T.....pp.....T#",  # y=7
    "#...E..pp..T...#",  # y=8  (THE ELDER at 4,8!)
    "#......pp......#",  # y=9
    "#T.....pp.....T#",  # y=10 (Hero enters at 7,10 facing N!)
    "#######GG#######",  # y=11 (South Gate to Overworld at 7,11 & 8,11!)
)
TN_CHAR = {
    ".": 2, "#": 11, "K": 12, "I": 9, "A": 10,
    "E": 13, "G": 14, "p": 15, "T": 3,
}

# 3D Dungeon Crypt B1F & B2F encoding (exact same low-4-bit codes as LABYRINTH 3D!):
#   0=FLOOR('.'), 1=WALL('#'), 2=DOOR('D'), 3=STAIRS_DN('>'), 4=STAIRS_UP('<'),
#   5=CHEST('C'), 6=SHRINE('S'), 7=LOCKED_DOOR('L'), 8=BOSS('B'), 9=SOLAR_SEAL('R')
CRYPT_B1F = (
    "################",  # y=0
    "#C..#......#..>#",  # y=1  (IRON KEY Chest at 1,1! Stairs Down to B2F at 14,1!)
    "#.#.#.####.#.###",  # y=2
    "#.#D..#..#.#...#",  # y=3  (Wooden Door at 3,3)
    "#.#.###..#.###.#",  # y=4
    "#...#....#...#.#",  # y=5
    "###.#.####.#.#.#",  # y=6
    "#S..#..D...#...#",  # y=7  (Shrine at 1,7; Door at 7,7)
    "#.####.###.###.#",  # y=8
    "#.#......#..C#.#",  # y=9  (Potion+Gold Chest at 12,9)
    "#<#..###.###.#.#",  # y=10 (Stairs Up / Exit to Overworld at 1,10! Start at 1,10 facing N!)
    "################",  # y=11
)
# Fix row 10 col 2 so (1,10) goes straight north up col 1 cleanly:
CRYPT_B1F = (
    "################",  # y=0
    "#C..#......#..>#",  # y=1  (IRON KEY Chest 1,1; Stairs Down 14,1)
    "#.#.#.####.#.###",  # y=2
    "#.#D..#..#.#...#",  # y=3  (Door 3,3)
    "#.#.###..#.###.#",  # y=4
    "#...#....#...#.#",  # y=5
    "###.#.####.#.#.#",  # y=6
    "#S..#..D...#...#",  # y=7  (Shrine 1,7; Door 7,7)
    "#.####.###.###.#",  # y=8
    "#.#......#..C#.#",  # y=9  (Potion+Gold Chest 12,9)
    "#<#.####.###.#.#",  # y=10 (Exit Stairs Up 1,10 -> facing North down dramatic stone corridor!)
    "################",  # y=11
)

CRYPT_B2F = (
    "################",  # y=0
    "#<...##R##....C#",  # y=1  (Stairs Up 1,1; SOLAR SEAL 7,1; Potion Chest 14,1)
    "#.###.#B#.####.#",  # y=2  (DARK KNIGHT BOSS 7,2)
    "#...#.#L#.#....#",  # y=3  (Locked Iron Door 7,3 -> requires IRON KEY from B1F!)
    "###.#..D..#.####",  # y=4  (Door 7,4)
    "#S..#.....#....#",  # y=5  (Shrine 1,5)
    "#.###.#.#.####.#",  # y=6
    "#.....#.#......#",  # y=7
    "#.###.###.####.#",  # y=8
    "#.#..........#.#",  # y=9
    "#...###..###...#",  # y=10
    "################",  # y=11
)
DN_CHAR = {
    ".": 0, "#": 1, "D": 2, ">": 3, "<": 4,
    "C": 5, "S": 6, "L": 7, "B": 8, "R": 9,
}


def bfs_verify(grid, start, blocked_chars, required_chars, name):
    assert len(grid) == 12 and all(len(r) == 16 for r in grid), f"{name}: bad dims"
    q = deque([start])
    seen = {start}
    while q:
        x, y = q.popleft()
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 16 and 0 <= ny < 12 and (nx, ny) not in seen:
                if grid[ny][nx] not in blocked_chars:
                    seen.add((nx, ny))
                    q.append((nx, ny))
    for y in range(12):
        for x in range(16):
            ch = grid[y][x]
            if ch in required_chars:
                # Either directly walkable or orthogonally adjacent to a walkable cell
                adj = any((x + dx, y + dy) in seen for dx, dy in ((0, 0), (0, -1), (1, 0), (0, 1), (-1, 0)))
                assert adj, f"{name}: feature '{ch}' at ({x},{y}) unreachable!"
    print(f"BFS Verified {name}: {len(seen)} walkable cells, all landmarks reachable!")


def build_maps():
    bfs_verify(OVERWORLD_MAP, (4, 9), {"^", "~"}, {"H", "D", "S", "C", "="}, "OVERWORLD")
    bfs_verify(TOWN_MAP, (7, 10), {"#", "T", "K", "I", "A", "E"}, {"K", "I", "A", "E", "G"}, "SOLIS_TOWN")
    bfs_verify(CRYPT_B1F, (1, 10), {"#"}, {"<", ">", "C", "S", "D"}, "CRYPT_B1F")
    bfs_verify(CRYPT_B2F, (1, 1), {"#"}, {"<", "L", "B", "R", "S", "C"}, "CRYPT_B2F")

    out = bytearray()
    for grid, cmap in [
        (OVERWORLD_MAP, OW_CHAR),
        (TOWN_MAP, TN_CHAR),
        (CRYPT_B1F, DN_CHAR),
        (CRYPT_B2F, DN_CHAR),
    ]:
        for row in grid:
            for ch in row:
                out.append(cmap[ch])
    assert len(out) == 4 * 192
    with open(os.path.join(OUT_DIR, "rpg_maps.bin"), "wb") as f:
        f.write(out)


def main():
    build_2d_tiles()
    build_sprites()
    build_maps()
    print("Built rpg_assets: tiles2d=256B, sprites=128B, maps=768B (4 BFS-verified maps) — 0 color clashes!")


if __name__ == "__main__":
    main()
