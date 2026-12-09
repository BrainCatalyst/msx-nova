#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 盤面操作・カラー系第5弾 (5本) アセット生成 (build/puzzle5_assets/)
Strictly zero-color-clash (verify_8x8) TMS9918A SCREEN 2 assets for:
  1) pj06_flip.rom     (FLIP 86 — 5x5 Lights Out)
  2) pj06_flood.rom    (FLOOD 86 — 8x8 6-Color Flood-It)
  3) pj06_sixteen.rom  (SIXTEEN 86 — 4x4 Toroidal Row/Col Slide 01..16)
  4) pj06_twiddle.rom  (TWIDDLE 86 — 3x3 2x2-Block Rotation 01..09)
  5) pj06_cube.rom     (CUBE 86 — 4x4 Rolling Cube 6-Face Paint Puzzle)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle5_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import encode_sprite_16x16
from gen_puzzle_pack1_assets import pv, make_hud_bezel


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
# 1) FLIP 86 — 5x5 Lights Out (OFF=Dark Gray 14, ON=Cream/Yellow 11)
# ============================================================================
def build_flip_assets():
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "FL_BG")

    # 1..4: OFF cell (Gray 14 w/ Black 1 border)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["KGGGGGGG"] * 7, {"K": 1, "G": 14}, 14, "FL_OFF_TL")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["GGGGGGGK"] * 7, {"K": 1, "G": 14}, 14, "FL_OFF_TR")
    pv(pgt, pct, 3, ["KGGGGGGG"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 14}, 14, "FL_OFF_BL")
    pv(pgt, pct, 4, ["GGGGGGGK"] * 7 + ["KKKKKKKK"], {"K": 1, "G": 14}, 14, "FL_OFF_BR")

    # 5..8: ON cell (Yellow 11 w/ White 15 highlight)
    pv(pgt, pct, 5, ["KKKKKKKK", "KWWWWWWW"] + ["KYYYYYYY"] * 6, {"K": 1, "W": 15, "Y": 11}, 11, "FL_ON_TL")
    pv(pgt, pct, 6, ["KKKKKKKK", "WWWWWWWK"] + ["YYYYYYYK"] * 6, {"K": 1, "W": 15, "Y": 11}, 11, "FL_ON_TR")
    pv(pgt, pct, 7, ["KYYYYYYY"] * 7 + ["KKKKKKKK"], {"K": 1, "Y": 11}, 11, "FL_ON_BL")
    pv(pgt, pct, 8, ["YYYYYYYK"] * 7 + ["KKKKKKKK"], {"K": 1, "Y": 11}, 11, "FL_ON_BR")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("fl", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 2) FLOOD 86 — 8x8 6-Color Flood-It (Red 8, Blue 5, Green 2, Yellow 11, Cyan 7, Magenta 13)
# ============================================================================
def build_flood_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "FD_BG")

    cols = [8, 5, 2, 11, 7, 13]
    for ci, col in enumerate(cols):
        base = 1 + ci * 4
        pv(pgt, pct, base + 0, ["KKKKKKKK"] + ["KMMMMMMM"] * 7, {"K": 1, "M": col}, col, f"FD_C{ci}_TL")
        pv(pgt, pct, base + 1, ["KKKKKKKK"] + ["MMMMMMMK"] * 7, {"K": 1, "M": col}, col, f"FD_C{ci}_TR")
        pv(pgt, pct, base + 2, ["KMMMMMMM"] * 7 + ["KKKKKKKK"], {"K": 1, "M": col}, col, f"FD_C{ci}_BL")
        pv(pgt, pct, base + 3, ["MMMMMMMK"] * 7 + ["KKKKKKKK"], {"K": 1, "M": col}, col, f"FD_C{ci}_BR")

    pgt2, pct2 = make_hud_bezel(11, 7)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack("fd", pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 3) SIXTEEN 86 — 4x4 24x24px (3x3 Tiles) w/ 01..16 Labels (White=Wrong, Cream=Correct)
# ============================================================================
def build_number_box_assets(prefix, max_n, bezel_c1, bezel_c2):
    font4 = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8.bin"), "rb").read()
    font4_r = open(os.path.join(BASE_DIR, "build", "wave11_assets", "font4x8_r.bin"), "rb").read()

    # Tiles:
    # 0: BG
    # 1..8: White box borders (1=T, 2=TR, 3=L, 4=R, 5=BL, 6=B, 7=BR, 8=C)
    # 9..16: Cream box borders
    # 17..17+max_n-1: White labels 01..max_n
    # 17+max_n..17+2*max_n-1: Cream labels 01..max_n
    pgt = bytearray(64 * 8)
    pct = bytearray(64 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, f"{prefix}_BG")

    for mode, (base, bg_col) in enumerate([(1, 15), (9, 11)]):
        pv(pgt, pct, base + 0, ["KKKKKKKK"] + ["MMMMMMMM"] * 7, {"K": 1, "M": bg_col}, bg_col, f"{prefix}_T{mode}")
        pv(pgt, pct, base + 1, ["KKKKKKKK"] + ["MMMMMMMK"] * 7, {"K": 1, "M": bg_col}, bg_col, f"{prefix}_TR{mode}")
        pv(pgt, pct, base + 2, ["KMMMMMMM"] * 8, {"K": 1, "M": bg_col}, bg_col, f"{prefix}_L{mode}")
        pv(pgt, pct, base + 3, ["MMMMMMMK"] * 8, {"K": 1, "M": bg_col}, bg_col, f"{prefix}_R{mode}")
        pv(pgt, pct, base + 4, ["KMMMMMMM"] * 7 + ["KKKKKKKK"], {"K": 1, "M": bg_col}, bg_col, f"{prefix}_BL{mode}")
        pv(pgt, pct, base + 5, ["MMMMMMMM"] * 7 + ["KKKKKKKK"], {"K": 1, "M": bg_col}, bg_col, f"{prefix}_B{mode}")
        pv(pgt, pct, base + 6, ["MMMMMMMK"] * 7 + ["KKKKKKKK"], {"K": 1, "M": bg_col}, bg_col, f"{prefix}_BR{mode}")
        pv(pgt, pct, base + 7, ["MMMMMMMM"] * 8, {"M": bg_col}, bg_col, f"{prefix}_C{mode}")

    for mode, bg_col in enumerate([15, 11]):
        lbase = 17 + mode * max_n
        for n in range(1, max_n + 1):
            lbl = f"{n:02d}"
            o1 = (ord(lbl[0]) - 32) * 8
            o2 = (ord(lbl[1]) - 32) * 8
            rows = []
            for r in range(8):
                b = font4[o1 + r] | font4_r[o2 + r]
                rows.append("".join("K" if (b & (1 << (7 - c))) else "M" for c in range(8)))
            pv(pgt, pct, lbase + n - 1, rows, {"K": 1, "M": bg_col}, bg_col, f"{prefix}_N{mode}_{n}")

    pgt2, pct2 = make_hud_bezel(bezel_c1, bezel_c2)
    spr = [
        "#####......#####", "#..............#", "#..............#", "#..............#",
        "................", "................", "................", "................",
        "................", "................", "................", "................",
        "#..............#", "#..............#", "#..............#", "#####......#####",
    ]
    sgt = encode_sprite_16x16(spr)
    write_pack(prefix, pgt, pct, pgt2, pct2, sgt)


# ============================================================================
# 5) CUBE 86 — 4x4 Rolling Cube (White=Empty, Blue=Paint) + 6-Face Net
# ============================================================================
def build_cube_assets():
    pgt = bytearray(32 * 8)
    pct = bytearray(32 * 8)
    pv(pgt, pct, 0, ["BBBBBBBB", "BKBBBBBB", "BBBBBBBB", "BBBBBBBB", "BBBBBKBB", "BBBBBBBB", "BBBBBBBB", "BBBBBBBB"], {"B": 4, "K": 1}, 4, "CB_BG")

    # 1..8: White Cell (3x3 box tiles)
    pv(pgt, pct, 1, ["KKKKKKKK"] + ["WWWWWWWW"] * 7, {"K": 1, "W": 15}, 15, "CB_WT")
    pv(pgt, pct, 2, ["KKKKKKKK"] + ["WWWWWWWK"] * 7, {"K": 1, "W": 15}, 15, "CB_WTR")
    pv(pgt, pct, 3, ["KWWWWWWW"] * 8, {"K": 1, "W": 15}, 15, "CB_WL")
    pv(pgt, pct, 4, ["WWWWWWWK"] * 8, {"K": 1, "W": 15}, 15, "CB_WR")
    pv(pgt, pct, 5, ["KWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "CB_WBL")
    pv(pgt, pct, 6, ["WWWWWWWW"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "CB_WB")
    pv(pgt, pct, 7, ["WWWWWWWK"] * 7 + ["KKKKKKKK"], {"K": 1, "W": 15}, 15, "CB_WBR")
    pv(pgt, pct, 8, ["WWWWWWWW"] * 8, {"W": 15}, 15, "CB_WC")

    # 9..16: Blue Paint Cell (3x3 box tiles, Cyan 7 w/ Black 1 border)
    pv(pgt, pct, 9,  ["KKKKKKKK"] + ["CCCCCCCC"] * 7, {"K": 1, "C": 7}, 7, "CB_BT")
    pv(pgt, pct, 10, ["KKKKKKKK"] + ["CCCCCCCK"] * 7, {"K": 1, "C": 7}, 7, "CB_BTR")
    pv(pgt, pct, 11, ["KCCCCCCC"] * 8, {"K": 1, "C": 7}, 7, "CB_BL")
    pv(pgt, pct, 12, ["CCCCCCCK"] * 8, {"K": 1, "C": 7}, 7, "CB_BR")
    pv(pgt, pct, 13, ["KCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 7}, 7, "CB_BBL")
    pv(pgt, pct, 14, ["CCCCCCCC"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 7}, 7, "CB_BB")
    pv(pgt, pct, 15, ["CCCCCCCK"] * 7 + ["KKKKKKKK"], {"K": 1, "C": 7}, 7, "CB_BBR")
    pv(pgt, pct, 16, ["CCCCCCCC"] * 8, {"C": 7}, 7, "CB_BC")

    # 17: White 16x16/8x8 Net Face (for Cube Net HUD)
    pv(pgt, pct, 17, ["KKKKKKKK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KWWWWWWK", "KKKKKKKK"], {"K": 1, "W": 15}, 15, "CB_NW")
    # 18: Blue Paint Net Face
    pv(pgt, pct, 18, ["KKKKKKKK", "KCCCCCCK", "KCCCCCCK", "KCCCCCCK", "KCCCCCCK", "KCCCCCCK", "KCCCCCCK", "KKKKKKKK"], {"K": 1, "C": 7}, 7, "CB_NB")
    # 19: Bottom-face highlight Net Face (Yellow 11 border? No, White 15 center w/ Red 8 border)
    pv(pgt, pct, 19, ["RRRRRRRR", "RWWWWWWR", "RWWWWWWR", "RWWWWWWR", "RWWWWWWR", "RWWWWWWR", "RWWWWWWR", "RRRRRRRR"], {"R": 8, "W": 15}, 15, "CB_NBW")
    pv(pgt, pct, 20, ["RRRRRRRR", "RCCCCCC R".replace(" ", ""), "RCCCCCC R".replace(" ", ""), "RCCCCCC R".replace(" ", ""), "RCCCCCC R".replace(" ", ""), "RCCCCCC R".replace(" ", ""), "RCCCCCC R".replace(" ", ""), "RRRRRRRR"], {"R": 8, "C": 7}, 7, "CB_NBB")

    pgt2, pct2 = make_hud_bezel(7, 11)
    # 16x16 Cube Cursor Sprite
    spr_cube = [
        "################", "#..............#", "#..##########..#", "#..#........#..#",
        "#..#........#..#", "#..#........#..#", "#..#........#..#", "#..#........#..#",
        "#..#........#..#", "#..#........#..#", "#..#........#..#", "#..#........#..#",
        "#..#........#..#", "#..##########..#", "#..............#", "################",
    ]
    sgt = encode_sprite_16x16(spr_cube)
    write_pack("cb", pgt, pct, pgt2, pct2, sgt)


if __name__ == "__main__":
    build_flip_assets()
    build_flood_assets()
    build_number_box_assets("sx", 16, 11, 7)
    build_number_box_assets("tw", 9, 11, 3)
    build_cube_assets()
    print("Generated ALL 5 NOVA_PUZZLE Pack 5 assets cleanly in", OUT_DIR)
