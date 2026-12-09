#!/usr/bin/env python3
"""
PJ06 WAVE 2 #2 — CRYPT OF THE IRON CROWN V3 (build/wave2_assets/)
True 4x8 Half-Width High-Density MSX1 SCREEN 2 Assets:
  - 4x8 Half-Width Bitmap Font (3x6px glyphs + 1px guaranteed right kerning + 2px vertical air!)
    -> Packs 2 chars per 8x8 tile: 18-char Right Panel + 56-char x 3-line Scrolling Battle Log!
  - Pre-colored Bank 0 / Bank 1 / Bank 2 PCT tables (0 TMS9918A color clashes!)
  - 3-State Fog of War + 5 Monsters + 5 Items + 30 Floating Damage/Heal Popup Sprites
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave2_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_8x8_spr


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


# ============================================================================
# CRISP 3x6 HALF-WIDTH FONT IN 4x8 CELL (2 CHARACTERS PACKED PER 8x8 TILE!)
# Every glyph strictly occupies cols 0..2 (col 3 ALWAYS '.' -> guaranteed 1px gap!)
# and rows 1..6 (row 0 & row 7 ALWAYS '...' -> guaranteed 2px line spacing!)
# ============================================================================
FONT_3X6 = {
    " ": ["..."]*6,
    "0": ["###","#.#","#.#","#.#","#.#","###"],
    "1": [".#.","##.",".#.",".#.",".#.","###"],
    "2": ["##.","..#",".#.","#..","#..","###"],
    "3": ["##.","..#",".##","..#","..#","##."],
    "4": ["#.#","#.#","###","..#","..#","..#"],
    "5": ["###","#..","##.","..#","..#","##."],
    "6": [".##","#..","###","#.#","#.#","###"],
    "7": ["###","..#","..#",".#.",".#.",".#."],
    "8": ["###","#.#","###","#.#","#.#","###"],
    "9": ["###","#.#","###","..#","..#","##."],
    "A": [".#.","#.#","###","#.#","#.#","#.#"],
    "B": ["##.","#.#","##.","#.#","#.#","##."],
    "C": [".##","#..","#..","#..","#..",".##"],
    "D": ["##.","#.#","#.#","#.#","#.#","##."],
    "E": ["###","#..","##.","#..","#..","###"],
    "F": ["###","#..","##.","#..","#..","#.."],
    "G": [".##","#..","#.#","#.#","#.#",".##"],
    "H": ["#.#","#.#","###","#.#","#.#","#.#"],
    "I": ["###",".#.",".#.",".#.",".#.","###"],
    "J": ["..#","..#","..#","..#","#.#",".#."],
    "K": ["#.#","#.#","##.","#.#","#.#","#.#"],
    "L": ["#..","#..","#..","#..","#..","###"],
    "M": ["#.#","###","###","#.#","#.#","#.#"],
    "N": ["###","#.#","#.#","#.#","#.#","#.#"],
    "O": [".#.","#.#","#.#","#.#","#.#",".#."],
    "P": ["##.","#.#","##.","#..","#..","#.."],
    "Q": [".#.","#.#","#.#","#.#","##.","..#"],
    "R": ["##.","#.#","##.","#.#","#.#","#.#"],
    "S": [".##","#..",".#.","..#","..#","##."],
    "T": ["###",".#.",".#.",".#.",".#.",".#."],
    "U": ["#.#","#.#","#.#","#.#","#.#","###"],
    "V": ["#.#","#.#","#.#","#.#",".#.",".#."],
    "W": ["#.#","#.#","#.#","#.#","###","#.#"],
    "X": ["#.#","#.#",".#.",".#.","#.#","#.#"],
    "Y": ["#.#","#.#",".#.",".#.",".#.",".#."],
    "Z": ["###","..#",".#.",".#.","#..","###"],
    "-": ["...","...","###","...","...","..."],
    "+": ["...",".#.","###",".#.","...","..."],
    "=": ["...","###","...","###","...","..."],
    ":": ["...",".#.","...","...",".#.","..."],
    "!": [".#.",".#.",".#.",".#.","...",".#."],
    "/": ["..#","..#",".#.",".#.","#..","#.."],
    ".": ["...","...","...","...","...",".#."],
    ",": ["...","...","...","...",".#.","#.."],
    "<": ["..#",".#.","#..",".#.","..#","..."],
    ">": ["#..",".#.","..#",".#.","#..","..."],
    "[": ["##.","#..","#..","#..","#..","##."],
    "]": [".##","..#","..#","..#","..#",".##"],
    "(": [".#.","#..","#..","#..","#..",".#."],
    ")": [".#.","..#","..#","..#","..#",".#."],
}


def build_font4_bin():
    """Packs ASCII 32..95 (64 chars x 8B = 512B) into high nibble (bits 7..5; bit 4 ALWAYS 0!)."""
    out = bytearray(64 * 8)
    for code in range(32, 96):
        ch = chr(code)
        rows6 = FONT_3X6.get(ch, FONT_3X6[" "])
        assert len(rows6) == 6 and all(len(r) == 3 for r in rows6), f"Bad 3x6 glyph {ch}"
        base = (code - 32) * 8
        out[base + 0] = 0  # top blank air row
        for y in range(6):
            b = 0
            if rows6[y][0] == "#": b |= 0x80
            if rows6[y][1] == "#": b |= 0x40
            if rows6[y][2] == "#": b |= 0x20
            # bit 4 (0x10) is STRICTLY 0 -> guaranteed 1px horizontal gap!
            out[base + 1 + y] = b
        out[base + 7] = 0  # bottom blank air row -> 2px total vertical line spacing!
    return bytes(out)


MINI_DIG = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", "..#", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
}


def make_popup_num_spr(sign, num):
    g = [["."] * 8 for _ in range(8)]
    s_num = str(num)
    if len(s_num) == 1:
        if sign == "-":
            g[3][1] = "#"; g[3][2] = "#"
        else:
            g[2][1] = "#"; g[3][0] = "#"; g[3][1] = "#"; g[3][2] = "#"; g[4][1] = "#"
        d = MINI_DIG[s_num]
        for r in range(5):
            for c in range(3):
                if d[r][c] == "#":
                    g[1 + r][4 + c] = "#"
    else:
        if sign == "-":
            g[3][0] = "#"; g[3][1] = "#"
            for r in range(5):
                g[1 + r][3] = "#"
            d = MINI_DIG[s_num[1]]
            for r in range(5):
                for c in range(3):
                    if d[r][c] == "#":
                        g[1 + r][5 + c] = "#"
        else:
            g[1][1] = "#"; g[2][0] = "#"; g[2][1] = "#"; g[2][2] = "#"; g[3][1] = "#"
            for r in range(5):
                g[2 + r][3] = "#"
            d = MINI_DIG[s_num[1]]
            for r in range(5):
                for c in range(3):
                    if d[r][c] == "#":
                        g[2 + r][5 + c] = "#"
    return make_8x8_spr(["".join(row) for row in g])


def set_tile_col_range(pct, t_start, t_end_incl, col_byte):
    for tid in range(t_start, t_end_incl + 1):
        for ly in range(8):
            pct[tid * 8 + ly] = col_byte


def build_roguelike_assets():
    pgt = bytearray(2048)
    pct_base = bytearray(2048)

    # 0: UNSEEN VOID BLACK
    put_chk(pgt, pct_base, 0, ["........"] * 8, {".": 1}, 1, "RL_VOID")

    # Hairline Window Borders (1..7, Soft Gray $0E on Black $01)
    put_chk(pgt, pct_base, 1, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 14}, 1, "B_H")
    put_chk(pgt, pct_base, 2, ["...#...."] * 8, {".": 1, "#": 14}, 1, "B_V")
    put_chk(pgt, pct_base, 3, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1, "B_TL")
    put_chk(pgt, pct_base, 4, ["........","........","........","####....","...#....","...#....","...#....","...#...."], {".": 1, "#": 14}, 1, "B_TR")
    put_chk(pgt, pct_base, 5, ["...#....","...#....","...#....","...#####","........","........","........","........"], {".": 1, "#": 14}, 1, "B_BL")
    put_chk(pgt, pct_base, 6, ["...#....","...#....","...#....","####....","........","........","........","........"], {".": 1, "#": 14}, 1, "B_BR")
    put_chk(pgt, pct_base, 7, ["...#....","...#....","...#....","########","........","........","........","........"], {".": 1, "#": 14}, 1, "B_TU")

    # ========================================================================
    # DUNGEON TERRAIN & ITEMS (8..17)
    # ========================================================================
    put_chk(pgt, pct_base, 8, [
        "WWWWWWWW","GGG.GGGG","GGG.GGGG","........",
        "GGGGGG.G","GGGGGG.G","GGGGGG.G","........",
    ], {".": 1, "W": 15, "G": 14}, 1, "RL_WALL_LIT")

    put_chk(pgt, pct_base, 9, [
        "BBBBBBBB","B..B...B","B......B","BBBBBBBB",
        "B.....BB","B.....BB","BBBBBBBB","........",
    ], {".": 1, "B": 4}, 1, "RL_WALL_DIM")

    put_chk(pgt, pct_base, 10, [
        "........","........","........","...YY...",
        "...YY...","........","........","........",
    ], {".": 1, "Y": 10}, 1, "RL_FLOOR_LIT")

    put_chk(pgt, pct_base, 11, [
        "........","........","........","....B...",
        "........","........","........","........",
    ], {".": 1, "B": 4}, 1, "RL_FLOOR_DIM")

    put_chk(pgt, pct_base, 12, [
        "YYYYYYYY","Y......Y","Y.YYYYYY","Y.Y....Y",
        "Y.Y.YYYY","Y.Y.Y..Y","Y.Y.Y.YY","YYYYYYYY",
    ], {".": 1, "Y": 11}, 1, "RL_STAIRS")

    put_chk(pgt, pct_base, 13, [
        "........","...WW...","..YYYY..",".YY..YY.",
        ".YYYYYY.","YYYYYYYY",".YYYYYY.","........",
    ], {".": 1, "W": 15, "Y": 11}, 1, "RL_GOLD")

    put_chk(pgt, pct_base, 14, [
        "...WW...","...WW...","..EEEE..",".EEEEEE.",
        ".EE..EE.",".EEEEEE.","..EEEE..","........",
    ], {".": 1, "W": 15, "E": 3}, 1, "RL_POTION")

    put_chk(pgt, pct_base, 15, [
        "........","..YYYY..",".YYYYYY.","AAAAAAAA",
        "AA.AA.AA","AAAAAAAA",".AAAAAA.","........",
    ], {".": 1, "Y": 11, "A": 10}, 1, "RL_FOOD")

    put_chk(pgt, pct_base, 16, [
        ".WWWWWW.",".CCCCCC.","..CCCC..","..C..C..",
        "..CCCC..",".CCCCCC.",".WWWWWW.","........",
    ], {".": 1, "W": 15, "C": 7}, 1, "RL_SCROLL")

    put_chk(pgt, pct_base, 17, [
        "......WW",".....WW.","....WW..","...WW...",
        ".Y.Y....","..YY....",".Y..Y...","........",
    ], {".": 1, "W": 15, "Y": 11}, 1, "RL_SWORD")

    # ========================================================================
    # HERO & 5 CLASSIC ROGUELIKE MONSTERS (96..101)
    # ========================================================================
    put_chk(pgt, pct_base, 96, [
        "..WWWW..",".WW..WW.","..WWWW..",".CCCCCC.",
        "CCCCCCCC","..CCCC..",".CC..CC.","........",
    ], {".": 1, "W": 15, "C": 7}, 1, "RL_HERO")

    put_chk(pgt, pct_base, 97, [
        "........","..EEEE..",".EEEEEE.","EEWEEWEE",
        "EEEEEEEE","EEEEEEEE",".EEEEEE.","........",
    ], {".": 1, "E": 3, "W": 15}, 1, "RL_SLIME")

    put_chk(pgt, pct_base, 98, [
        "........","M..MM..M","MM.MM.MM","MMMMMMMM",
        ".MMMMMM.","..M..M..","........","........",
    ], {".": 1, "M": 13}, 1, "RL_BAT")

    put_chk(pgt, pct_base, 99, [
        ".W....WW","..WWWW.W",".Y.YY.YY","..YYYY.Y",
        ".YYYYYYY","..YYYY.Y",".YY..YY.","........",
    ], {".": 1, "Y": 11, "W": 15}, 1, "RL_GOBLIN")

    put_chk(pgt, pct_base, 100, [
        "..WWWW..",".W.WW.W.","..WWWW..",".GGGGGG.",
        "..G..G..",".GGGGGG.","..G..G..","........",
    ], {".": 1, "W": 15, "G": 14}, 1, "RL_SKEL")

    put_chk(pgt, pct_base, 101, [
        ".W....W.",".WWWWWW.","..RRRR..",".RRRRRR.",
        "RR.RR.RR","..RRRR..",".RR..RR.","........",
    ], {".": 1, "W": 15, "R": 8}, 1, "RL_KNIGHT")

    # ========================================================================
    # PRE-COLORED BANK 0 / BANK 1 / BANK 2 PCT TABLES FOR HALF-WIDTH 4x8 HUD!
    # ========================================================================
    pct0 = bytearray(pct_base)
    set_tile_col_range(pct0, 128, 136, 0xF1)  # Row 0: FLOOR/LV (White)
    set_tile_col_range(pct0, 137, 145, 0xF1)  # Row 7: HP/ATK (White)

    pct1 = bytearray(pct_base)
    set_tile_col_range(pct1, 128, 136, 0xE1)  # Row 8: FOOD/XP (Soft Gray)
    set_tile_col_range(pct1, 137, 145, 0xE1)  # Row 9: GOLD/TURN (Soft Gray)
    set_tile_col_range(pct1, 146, 154, 0x71)  # Row 10: POT/SCR (Cyan)
    set_tile_col_range(pct1, 155, 161, 0x71)  # Row 12: TARGET FOE: (Cyan)
    set_tile_col_range(pct1, 162, 170, 0xF1)  # Row 13: Monster Name + Status (White)
    set_tile_col_range(pct1, 171, 179, 0xF1)  # Row 14: Foe HP/ATK (White)
    set_tile_col_range(pct1, 180, 188, 0xE1)  # Row 15: Foe XP/Dist (Soft Gray)

    pct2 = bytearray(pct_base)
    set_tile_col_range(pct2, 128, 136, 0xE1)  # Row 16: Foes Remaining (Soft Gray)
    set_tile_col_range(pct2, 137, 145, 0xB1)  # Row 17: Stairs Status (Amber)
    set_tile_col_range(pct2, 146, 173, 0xF1)  # Row 19: Battle Log 1 (Bright White!)
    set_tile_col_range(pct2, 174, 201, 0xE1)  # Row 20: Battle Log 2 (Soft Gray)
    set_tile_col_range(pct2, 202, 229, 0x51)  # Row 21: Battle Log 3 (Calm Blue-Gray)
    set_tile_col_range(pct2, 230, 255, 0xE1)  # Row 22: Controls Bar (Soft Gray)

    # 8x8 Sprite Patterns (30 patterns = 240B: Slash + Nova + -1..-16 + +1..+12)
    sp_hit = [
        "......##",".....##.","..#.##..","...##...",
        "..##.#..",".##.....","##......","........",
    ]
    sp_nova = [
        "..####..",".#....#.","#..##..#","#.#..#.#",
        "#.#..#.#","#..##..#",".#....#.","..####..",
    ]
    sgt = bytearray(make_8x8_spr(sp_hit) + make_8x8_spr(sp_nova))
    for dmg in range(1, 17):
        sgt.extend(make_popup_num_spr("-", dmg))
    for heal in range(1, 13):
        sgt.extend(make_popup_num_spr("+", heal))

    font4 = build_font4_bin()

    with open(os.path.join(OUT_DIR, "rl_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "rl_pct0.bin"), "wb") as f: f.write(pct0)
    with open(os.path.join(OUT_DIR, "rl_pct1.bin"), "wb") as f: f.write(pct1)
    with open(os.path.join(OUT_DIR, "rl_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "rl_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "rl_font4.bin"), "wb") as f: f.write(font4)
    print(f"Built CRYPT OF THE IRON CROWN V3 assets (4x8 half-width font={len(font4)}B, 3-Bank PCTs, 30 popup sprites, 0 clashes!)")


if __name__ == "__main__":
    build_roguelike_assets()
