#!/usr/bin/env python3
"""
PJ06 WAVE 4 #2 — NOVA CITY: 8X8 METRO SIM (build/wave4_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_simcity.rom — Classic SimCity-style 22x16 (352-Tile) City-Builder Simulation
    - Unified 3-Bank Tileset (Bank 0 = Bank 1 = Bank 2) for full 32x24 city + right stats + bottom tools:
        * Terrain: Grass, Forest, Sparkling River Water, Road, River Truss Bridge
        * Evolving R/C/I Zones: Empty Lot -> Level 1 -> Level 2 High-Rise (Emerald/Cyan/Amber!)
        * Civic Infrastructure: Power Plant (with flashing coil), City Park, Unpowered Alert
        * Crisp Non-Touching 6x7 Font (White + Soft Gray) & Cyan Tool Selection Frame
    - 1 Hardware Sprite (8x8 blinking White/Amber build cursor -> max_spr/line = 1!)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def make_8x8_spr(rows):
    out = bytearray()
    for r in rows:
        v = 0
        for i, ch in enumerate(r):
            if ch != ".":
                v |= (0x80 >> i)
        out.append(v)
    return bytes(out)


def build_simcity_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)

    # 0: Void Black (HUD BG)
    put_chk(pgt, pct, 0, ["........"] * 8, {".": 1}, 1, "SC_VOID")

    # 1: Open Grass Land (Dark Green subtle meadow dot on Black — clean architectural calm!)
    put_chk(pgt, pct, 1, [
        "........",
        "..#.....",
        "........",
        "........",
        "......#.",
        "........",
        "........",
        "........",
    ], {".": 1, "#": 12}, 1, "SC_GRASS")

    # 2: Forest Trees (Emerald canopy + dark green base)
    put_chk(pgt, pct, 2, [
        "...##...",
        "..####..",
        ".######.",
        "G.GGGG.G",
        "GGGGGGGG",
        "..GGGG..",
        "...GG...",
        "........",
    ], {".": 1, "#": 3, "G": 2}, 1, "SC_TREE")

    # 3: Sparkling River Water (Dark Blue $04 + Cyan $07 wave crest!)
    put_chk(pgt, pct, 3, [
        "BBBBBBBB",
        "B..CC..B",
        "BBBBBBBB",
        "BBBBBBBB",
        "BBBBBBBB",
        "B...CC.B",
        "BBBBBBBB",
        "BBBBBBBB",
    ], {".": 4, "B": 4, "C": 7}, 4, "SC_WATER")

    # 4: Asphalt Road (Soft Gray curb + dashed White center line!)
    put_chk(pgt, pct, 4, [
        "GGGGGGGG",
        "........",
        "........",
        ".WW..WW.",
        "........",
        "........",
        "GGGGGGGG",
        "........",
    ], {".": 1, "G": 14, "W": 15}, 1, "SC_ROAD")

    # 5: River Truss Bridge (Steel Gray rails over Blue water!)
    put_chk(pgt, pct, 5, [
        "GGGGGGGG",
        "G.G..G.G",
        "........",
        ".WW..WW.",
        "........",
        "G.G..G.G",
        "GGGGGGGG",
        "BBBBBBBB",
    ], {".": 1, "G": 14, "W": 15, "B": 4}, 1, "SC_BRIDGE")

    # 6..8: RESIDENTIAL ZONE (Empty R-lot -> Cozy House Lv1 -> Emerald High-Rise Lv2!)
    put_chk(pgt, pct, 6, [
        "GGGGGGGG",
        "G......G",
        "G.GGG..G",
        "G.G..G.G",
        "G.GGG..G",
        "G.G..G.G",
        "G......G",
        "GGGGGGGG",
    ], {".": 1, "G": 2}, 1, "SC_RES0")

    put_chk(pgt, pct, 7, [
        "...##...",
        "..####..",
        ".######.",
        ".GGGGGG.",
        ".G.GG.G.",
        ".GGGGGG.",
        ".G.GG.G.",
        "........",
    ], {".": 1, "#": 3, "G": 2}, 1, "SC_RES1")

    put_chk(pgt, pct, 8, [
        ".WWWWWW.",
        ".E.EE.E.",
        ".EEEEEE.",
        ".E.EE.E.",
        ".EEEEEE.",
        ".G.GG.G.",
        ".GGGGGG.",
        "GGGGGGGG",
    ], {".": 1, "W": 15, "E": 3, "G": 2}, 1, "SC_RES2")

    # 9..11: COMMERCIAL ZONE (Empty C-lot -> Shop Lv1 -> Electric Cyan Skyscraper Lv2!)
    put_chk(pgt, pct, 9, [
        "CCCCCCCC",
        "C......C",
        "C..CCC.C",
        "C.C....C",
        "C.C....C",
        "C..CCC.C",
        "C......C",
        "CCCCCCCC",
    ], {".": 1, "C": 4}, 1, "SC_COM0")

    put_chk(pgt, pct, 10, [
        "........",
        ".CCCCCC.",
        ".C.CC.C.",
        ".CCCCCC.",
        ".B.BB.B.",
        ".BBBBBB.",
        ".B.BB.B.",
        "BBBBBBBB",
    ], {".": 1, "C": 7, "B": 5}, 1, "SC_COM1")

    put_chk(pgt, pct, 11, [
        "...WW...",
        ".CCCCCC.",
        ".C.CC.C.",
        ".CCCCCC.",
        ".C.CC.C.",
        ".CCCCCC.",
        ".B.BB.B.",
        "BBBBBBBB",
    ], {".": 1, "W": 15, "C": 7, "B": 5}, 1, "SC_COM2")

    # 12..14: INDUSTRIAL ZONE (Empty I-lot -> Workshop Lv1 -> Amber Smokestack Factory Lv2!)
    put_chk(pgt, pct, 12, [
        "AAAAAAAA",
        "A......A",
        "A..AA..A",
        "A..AA..A",
        "A..AA..A",
        "A..AA..A",
        "A......A",
        "AAAAAAAA",
    ], {".": 1, "A": 10}, 1, "SC_IND0")

    put_chk(pgt, pct, 13, [
        ".....GG.",
        ".....GG.",
        ".AAAAAA.",
        ".A.AA.A.",
        ".AAAAAA.",
        ".R.RR.R.",
        ".RRRRRR.",
        "RRRRRRRR",
    ], {".": 1, "G": 14, "A": 11, "R": 6}, 1, "SC_IND1")

    put_chk(pgt, pct, 14, [
        ".WW..WW.",
        ".GG..GG.",
        ".AAAAAA.",
        "AAAAAAAA",
        "A.AA.AA.",
        "RRRRRRRR",
        "R.RR.RR.",
        "RRRRRRRR",
    ], {".": 1, "W": 15, "G": 14, "A": 11, "R": 6}, 1, "SC_IND2")

    # 15: POWER PLANT (Flashing Yellow/White Lightning Reactor!)
    put_chk(pgt, pct, 15, [
        "....WW..",
        "...WW...",
        "..YYYY..",
        ".YYYYYY.",
        "...YY...",
        "..YY....",
        ".RRRRRR.",
        "RRRRRRRR",
    ], {".": 1, "W": 15, "Y": 11, "R": 8}, 1, "SC_PWR")

    # 16: CITY PARK (Lush Emerald Lawn + Cyan Fountain, 0 clash!)
    put_chk(pgt, pct, 16, [
        ".EEEEEE.",
        "EEEEEEEE",
        "..CCCC..",
        ".CCCCCC.",
        "..CCCC..",
        "GGGGGGGG",
        ".GGGGGG.",
        "........",
    ], {".": 1, "E": 3, "C": 7, "G": 2}, 1, "SC_PARK_FIX")

    # 17: BULLDOZER TOOL ICON (Amber blade + Gray treads!)
    put_chk(pgt, pct, 17, [
        "........",
        "..AAAA..",
        ".AAAAAA.",
        ".AAAAAA.",
        "AAAAAAAA",
        ".GGGGGG.",
        "G.G..G.G",
        "........",
    ], {".": 1, "A": 11, "G": 14}, 1, "SC_DOZ")

    # 18..25: HUD Dividers, Selection Bars & Demand Meter Pips
    put_chk(pgt, pct, 18, ["...#...."] * 8, {".": 1, "#": 10}, 1, "SC_DIV_V")      # Brass vertical
    put_chk(pgt, pct, 19, ["........","WWWWWWWW","GGGGGGGG","BBBBBBBB","........","........","........","........"], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "SC_BAR_H")
    put_chk(pgt, pct, 20, ["........","........","########","########","........","........","........","........"], {".": 1, "#": 7}, 1, "SC_SEL_ON")   # Cyan selected bar
    put_chk(pgt, pct, 21, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 4}, 1, "SC_SEL_OFF")  # Dim Cobalt bar
    put_chk(pgt, pct, 22, ["........",".######.",".######.",".######.",".######.",".######.","........","........"], {".": 1, "#": 3}, 1, "SC_DEM_R")    # Emerald R bar
    put_chk(pgt, pct, 23, ["........",".######.",".######.",".######.",".######.",".######.","........","........"], {".": 1, "#": 7}, 1, "SC_DEM_C")    # Cyan C bar
    put_chk(pgt, pct, 24, ["........",".######.",".######.",".######.",".######.",".######.","........","........"], {".": 1, "#": 11}, 1, "SC_DEM_I")   # Amber I bar
    put_chk(pgt, pct, 25, ["........","........",".##..##.","........",".##..##.","........","........","........"], {".": 1, "#": 4}, 1, "SC_DEM_E")    # Empty demand pip

    # Crisp Non-Touching 6x7 ASCII Fonts (White 32..95, Soft Gray 128..191)
    stamp_crisp_font(pgt, pct, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt, pct, base_offset=96, fg_col=14, bg_col=1)

    # 8x8 Hardware Build Cursor Frame (1 pattern = 8B -> max_spr/line = 1!)
    sgt = make_8x8_spr([
        "###..###",
        "#......#",
        "#......#",
        "........",
        "........",
        "#......#",
        "#......#",
        "###..###",
    ])

    with open(os.path.join(OUT_DIR, "sc_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "sc_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "sc_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built NOVA CITY SimCity assets (PGT/PCT=4KB, SGT={len(sgt)}B, 0 clashes!)")


if __name__ == "__main__":
    build_simcity_assets()
