#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 光学・推理・ネットワーク系第7弾 (5本) アセット生成 (build/puzzle7_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_netslide.rom (NETSLIDE 86 — 4x4 Toroidal Net Pipe Slide)
  2) pj06_palisade.rom (PALISADE 86 — 4x4 Region-Division Edge Puzzle)
  3) pj06_blackbox.rom (BLACKBOX 86 — 6x6 Mystery Box + 24 Laser Ports)
  4) pj06_undead.rom   (UNDEAD 86 — 4x4 Ghost/Vampire/Zombie Mirror Maze)
  5) pj06_untangle.rom (UNTANGLE 86 — 6-Node Planar Graph + Bresenham Canvas)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle7_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import encode_sprite_16x16
from gen_puzzle_pack1_assets import pv, make_hud_bezel, DIGITS_5x7


def write_pack(prefix, pgt, pct, pgt2, pct2, sgt):
    for fn, b in [
        (f"{prefix}_pgt.bin", pgt),
        (f"{prefix}_pct.bin", pct),
        (f"{prefix}_pgt2.bin", pgt2),
        (f"{prefix}_pct2.bin", pct2),
        (f"{prefix}_sgt.bin", sgt),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(b)


# ============================================================================
# 1) NETSLIDE 86 — 4x4 24x24px Pipes (Reuse 16-mask pipe logic on 16x16 + border)
# ============================================================================
def draw_pipe_16(mask, is_srv=False):
    c = [["." for _ in range(16)] for _ in range(16)]
    for i in range(16):
        c[0][i] = "K"
        c[15][i] = "K"
        c[i][0] = "K"
        c[i][15] = "K"
    for y in range(6, 10):
        for x in range(6, 10):
            c[y][x] = "#"
    if is_srv:
        for y in range(4, 12):
            for x in range(4, 12):
                c[y][x] = "#"
    if mask & 1:
        for y in range(0, 8):
            for x in range(6, 10):
                c[y][x] = "#"
    if mask & 2:
        for y in range(6, 10):
            for x in range(8, 16):
                c[y][x] = "#"
    if mask & 4:
        for y in range(8, 16):
            for x in range(6, 10):
                c[y][x] = "#"
    if mask & 8:
        for y in range(6, 10):
            for x in range(0, 8):
                c[y][x] = "#"
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(c[ty + r][tx + cc] for cc in range(8)) for r in range(8)])
    return tiles


def build_netslide_assets():
    pgt = bytearray(200 * 8)
    pct = bytearray(200 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "NS_BG")

    # Note: K=1, .=15, #=4 -> 3 colors if on same row!
    # Keep <= 2 colors/row: use '.'=15, 'K'=1, '#'=1 for unlit, and '.'=11, 'K'=1, '#'=1? Wait:
    # Even better: no black border 'K' on pipe tiles—use White 15 bg w/ Dark Gray 14 or Blue 4 pipe (unlit), and Cream 11 bg w/ Green 2 or Blue 4 pipe (lit), with corner dots!
    def draw_pipe_2col(mask, is_srv=False):
        c = [["." for _ in range(16)] for _ in range(16)]
        c[0][0] = "#"
        c[0][15] = "#"
        c[15][0] = "#"
        c[15][15] = "#"
        for y in range(6, 10):
            for x in range(6, 10):
                c[y][x] = "#"
        if is_srv:
            for y in range(4, 12):
                for x in range(4, 12):
                    c[y][x] = "#"
        if mask & 1:
            for y in range(0, 8):
                for x in range(6, 10):
                    c[y][x] = "#"
        if mask & 2:
            for y in range(6, 10):
                for x in range(8, 16):
                    c[y][x] = "#"
        if mask & 4:
            for y in range(8, 16):
                for x in range(6, 10):
                    c[y][x] = "#"
        if mask & 8:
            for y in range(6, 10):
                for x in range(0, 8):
                    c[y][x] = "#"
        tiles = []
        for ty in (0, 8):
            for tx in (0, 8):
                tiles.append(["".join(c[ty + r][tx + cc] for cc in range(8)) for r in range(8)])
        return tiles

    # 1..64: Unlit (Blue 4 on White 15)
    for m in range(16):
        for i, g in enumerate(draw_pipe_2col(m, False)):
            pv(pgt, pct, 1 + m * 4 + i, g, {".": 15, "#": 4}, 15, f"NS_U{m}_{i}")
    # 65..128: Lit (Green 2 on Cream 11)
    for m in range(16):
        for i, g in enumerate(draw_pipe_2col(m, False)):
            pv(pgt, pct, 65 + m * 4 + i, g, {".": 11, "#": 2}, 11, f"NS_L{m}_{i}")
    # 129..192: Server (Red 8 on Cream 11)
    for m in range(16):
        for i, g in enumerate(draw_pipe_2col(m, True)):
            pv(pgt, pct, 129 + m * 4 + i, g, {".": 11, "#": 8}, 11, f"NS_S{m}_{i}")

    pgt2, pct2 = make_hud_bezel(7, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("ns", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 2) PALISADE 86 — 4x4 24x24px (3x3 Tiles) w/ Clues 0..3 & Toggleable Walls
# ============================================================================
def build_palisade_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "PL_BG")

    # 1: Empty white fill, 2..5: Clue digits 0..3 (Black 1 on Cream 11)
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "PL_W")
    for d in range(4):
        pat = DIGITS_5x7[str(d)]
        rows = ["CCCCCCCC"] + ["C" + pat[r].replace(".", "C").replace("#", "K") + "CC" for r in range(7)]
        pv(pgt, pct, 2 + d, rows, {"C": 11, "K": 1}, 11, f"PL_D{d}")

    # 6..13: Edge tiles (6=TopOff, 7=TopOn, 8=BotOff, 9=BotOn, 10=LeftOff, 11=LeftOn, 12=RightOff, 13=RightOn)
    # Off = subtle Gray 14 dotted line on White 15; On = solid Black 1 2px wall on White 15!
    pv(pgt, pct, 6,  ["GGGGGGGG"] + ["WWWWWWWW"] * 7, {"G": 14, "W": 15}, 15, "PL_TOFF")
    pv(pgt, pct, 7,  ["KKKKKKKK"] * 2 + ["WWWWWWWW"] * 6, {"K": 1, "W": 15}, 15, "PL_TON")
    pv(pgt, pct, 8,  ["WWWWWWWW"] * 7 + ["GGGGGGGG"], {"G": 14, "W": 15}, 15, "PL_BOFF")
    pv(pgt, pct, 9,  ["WWWWWWWW"] * 6 + ["KKKKKKKK"] * 2, {"K": 1, "W": 15}, 15, "PL_BON")
    pv(pgt, pct, 10, ["GWWWWWWW"] * 8, {"G": 14, "W": 15}, 15, "PL_LOFF")
    pv(pgt, pct, 11, ["KKWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "PL_LON")
    pv(pgt, pct, 12, ["WWWWWWWG"] * 8, {"G": 14, "W": 15}, 15, "PL_ROFF")
    pv(pgt, pct, 13, ["WWWWWWKK"] * 8, {"K": 1, "W": 15}, 15, "PL_RON")

    # 14..17: Corner dot tiles (TL, TR, BL, BR)
    pv(pgt, pct, 14, ["KWWWWWWW"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "PL_CTL")
    pv(pgt, pct, 15, ["WWWWWWWK"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "PL_CTR")
    pv(pgt, pct, 16, ["WWWWWWWW"] * 7 + ["KWWWWWWW"], {"K": 1, "W": 15}, 15, "PL_CBL")
    pv(pgt, pct, 17, ["WWWWWWWW"] * 7 + ["WWWWWWWK"], {"K": 1, "W": 15}, 15, "PL_CBR")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("pl", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 3) BLACKBOX 86 — 8x8 16x16px (6x6 Mystery Box + 24 Outer Laser Ports)
# ============================================================================
def draw_port_16(ch, fg, bg):
    c = [[bg for _ in range(16)] for _ in range(16)]
    for i in range(16):
        c[0][i] = "K"
        c[15][i] = "K"
        c[i][0] = "K"
        c[i][15] = "K"
    if ch in DIGITS_5x7:
        pat = DIGITS_5x7[ch]
    elif ch == "H":
        pat = ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"]
    elif ch == "R":
        pat = ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"]
    elif ch == "O":
        pat = [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."]
    else:
        pat = None
    if pat:
        for r in range(7):
            for col in range(5):
                if pat[r][col] == "#":
                    c[4 + r][5 + col] = fg
    tiles = []
    for ty in (0, 8):
        for tx in (0, 8):
            tiles.append(["".join(c[ty + r][tx + cc] for cc in range(8)) for r in range(8)])
    return tiles


def build_blackbox_assets():
    pgt = bytearray(80 * 8)
    pct = bytearray(80 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "BB_BG")

    # 1..4: Box cell empty (Dark Gray 14 w/ Black 1 border)
    for i, g in enumerate(draw_port_16(" ", "K", "G")):
        pv(pgt, pct, 1 + i, g, {"K": 1, "G": 14}, 14, f"BB_E{i}")
    # 5..8: Box cell guessed ball (Cream 11 circle on Dark Gray 14? Keep <=2 cols/row: Cream 11 'O' on Black 1!)
    for i, g in enumerate(draw_port_16("O", "Y", "K")):
        pv(pgt, pct, 5 + i, g, {"K": 1, "Y": 11}, 1, f"BB_G{i}")
    # 9..12: Laser port un-fired (White 15 dot on Gray 14? No, Black 1 border on White 15)
    for i, g in enumerate(draw_port_16(" ", "K", "W")):
        pv(pgt, pct, 9 + i, g, {"K": 1, "W": 15}, 15, f"BB_P{i}")
    # 13..16: Hit 'H' (Red 8 on Black 1)
    for i, g in enumerate(draw_port_16("H", "R", "K")):
        pv(pgt, pct, 13 + i, g, {"K": 1, "R": 8}, 1, f"BB_H{i}")
    # 17..20: Reflect 'R' (Yellow 11 on Black 1)
    for i, g in enumerate(draw_port_16("R", "Y", "K")):
        pv(pgt, pct, 17 + i, g, {"K": 1, "Y": 11}, 1, f"BB_R{i}")
    # 21..56: Ray IDs '1'..'9' (Cyan 7 on Black 1) -> 9*4 = 36 tiles!
    for d in range(1, 10):
        for i, g in enumerate(draw_port_16(str(d), "C", "K")):
            pv(pgt, pct, 21 + (d - 1) * 4 + i, g, {"K": 1, "C": 7}, 1, f"BB_D{d}_{i}")

    pgt2, pct2 = make_hud_bezel(7, 11)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("bb", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 4) UNDEAD 86 — 4x4 24x24px Ghost/Vampire/Zombie + Mirrors + Border Clues
# ============================================================================
def build_undead_assets():
    pgt = bytearray(48 * 8)
    pct = bytearray(48 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "UD_BG")

    # 1..8: Cell box borders (White 15 w/ Black 1 border)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "UD_T")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "UD_TR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "UD_L")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 8, {"K": 1, "W": 15}, 15, "UD_R")
    pv(pgt, pct, 5, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UD_BL")
    pv(pgt, pct, 6, ["WWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UD_B")
    pv(pgt, pct, 7, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "UD_BR")
    pv(pgt, pct, 8, ["WWWWWWWW"] * 8, {"W": 15}, 15, "UD_C")

    # 9..14: Center cell icons (8x8):
    # 9=Empty, 10=Ghost 'G' (Cyan 7 on Black 1), 11=Vampire 'V' (Red 8 on Black 1), 12=Zombie 'Z' (Green 2 on Black 1),
    # 13='/' mirror (Blue 4 on White 15), 14='\' mirror (Blue 4 on White 15)
    pv(pgt, pct, 9,  ["WWWWWWWW", "WWWWWWWW", "WWWWWWWW", "WWWKKWWW", "WWWKKWWW", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW"], {"W": 15, "K": 1}, 15, "UD_IE")
    pv(pgt, pct, 10, ["KKKKKKKK", "KKCCCCKK", "KCWWWWCK".replace("W", "K"), "KCKKKKKK", "KCKCCCKK", "KCKKKKCK", "KKCCCCKK", "KKKKKKKK"], {"K": 1, "C": 7}, 1, "UD_IG")
    pv(pgt, pct, 11, ["KKKKKKKK", "KRRRRRRK".replace("R", "K") if False else "KRKKKKRK", "KRKKKKRK", "KRKKKKRK", "KRKKKKRK", "KKRKKRKK", "KKKRRKKK", "KKKKKKKK"], {"K": 1, "R": 8}, 1, "UD_IV")
    pv(pgt, pct, 12, ["KKKKKKKK", "KGGGGGGK", "KKKKKGGK", "KKKKGKKK", "KKKGKKKK", "KKGKKKKK", "KGGGGGGK", "KKKKKKKK"], {"K": 1, "G": 2}, 1, "UD_IZ")
    pv(pgt, pct, 13, ["WWWWWWBB", "WWWWWBBW", "WWWWBBWW", "WWWBBWWW", "WWBBWWWW", "WBBWWWWW", "BBWWWWWW", "BWWWWWWW"], {"W": 15, "B": 4}, 15, "UD_MS")
    pv(pgt, pct, 14, ["BBWWWWWW", "WBBWWWWW", "WWBBWWWW", "WWWBBWWW", "WWWWBBWW", "WWWWWBBW", "WWWWWWBB", "WWWWWWWB"], {"W": 15, "B": 4}, 15, "UD_MB")

    # 15..24: Border clue digits 0..4 (White 15=unmatched, Green 3=matched on Black 1)
    for d in range(5):
        pat = DIGITS_5x7[str(d)]
        rows = ["KKKKKKKK"] + ["K" + pat[r].replace(".", "K").replace("#", "F") + "KK" for r in range(7)]
        pv(pgt, pct, 15 + d, rows, {"K": 1, "F": 15}, 1, f"UD_CW{d}")
        pv(pgt, pct, 20 + d, rows, {"K": 1, "F": 3}, 1, f"UD_CG{d}")

    pgt2, pct2 = make_hud_bezel(11, 8)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("ud", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 5) UNTANGLE 86 — 12x12 Bresenham Canvas + 6 Node Hardware Sprites
# ============================================================================
def build_untangle_assets():
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "UT_BG")
    pv(pgt, pct, 1, ["WWWWWWWW"] * 8, {"W": 15}, 15, "UT_W")

    pgt2, pct2 = make_hud_bezel(11, 7)
    # SGT: 0=Cursor frame, 1=Filled Node Circle
    spr_cur = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    spr_node = [
        "................", "................", "....########....", "...##########...",
        "..############..", "..############..", "..############..", "..############..",
        "..############..", "..############..", "..############..", "..############..",
        "...##########...", "....########....", "................", "................",
    ]
    sgt = encode_sprite_16x16(spr_cur) + encode_sprite_16x16(spr_node)
    write_pack("ut", pgt, pct, pgt2, pct2, sgt)


if __name__ == "__main__":
    build_netslide_assets()
    build_palisade_assets()
    build_blackbox_assets()
    build_undead_assets()
    build_untangle_assets()
    print("Generated ALL 5 NOVA_PUZZLE Pack 7 assets cleanly in", OUT_DIR)
