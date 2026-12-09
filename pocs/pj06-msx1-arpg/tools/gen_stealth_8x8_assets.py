#!/usr/bin/env python3
"""
PJ06 EXTRA — IRON PHANTOM 8X8: GRAND FORTRESS (build/wave3_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_stealth_8x8.rom — Full-Compound 32x16 (512-Cell) Single-Screen Tactical Stealth PoC
    - Bank 0 & Bank 1 (rows 0..15, 256x128px, 32x16 8x8 tiles):
      Entire 4-Wing Military Fortress visible at once (Courtyard, Armory, Laser Hall, Command Vault)
      with real-time 5-Guard Raycast Vision Cones blocked by Concrete Walls & Olive Cover Crates!
    - Bank 2 (rows 16..23, 256x64px):
      Tactical Codec 140.85 HUD, LIFE Gauge, C1/C2/C4/BOX Badges, STEALTH/ALERT 99 & Crisp 6x7 Font!
    - 8x8 Hardware Sprites (VDP Reg 1 = $E0): Operative, Cardboard Box, CQC, 5 Patrol Guards, [!] & Shot!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def make_8x8_spr(rows):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    out = bytearray()
    for r in rows:
        v = 0
        for i, ch in enumerate(r):
            if ch != ".":
                v |= (0x80 >> i)
        out.append(v)
    return bytes(out)


def build_stealth_8x8_assets():
    # ========================================================================
    # BANK 0 & BANK 1: 8x8 FORTRESS PLAYFIELD TILESET (32x16 = 512 cells!)
    # ========================================================================
    pgt0 = bytearray(2048)
    pct0 = bytearray(2048)

    # 0: Steel Floor (Midnight Black + subtle Cobalt grid dot)
    put_chk(pgt0, pct0, 0, [
        "#.......",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], {".": 1, "#": 4}, 1, "S8_FLOOR")

    # 1: Vision Cone Floor — STEALTH Amber Scan Stipple ($B1)
    put_chk(pgt0, pct0, 1, [
        ".#...#..",
        "........",
        "...#...#",
        "........",
        ".#...#..",
        "........",
        "...#...#",
        "........",
    ], {".": 1, "#": 11}, 1, "S8_CONE_AMB")

    # 2: Vision Cone Floor — ALERT Crimson Scan Stipple ($81)
    put_chk(pgt0, pct0, 2, [
        ".#...#..",
        "........",
        "...#...#",
        "........",
        ".#...#..",
        "........",
        "...#...#",
        "........",
    ], {".": 1, "#": 8}, 1, "S8_CONE_RED")

    # 3: Heavy Concrete Fortress Wall (White bevel + Armored Gray + Cobalt shadow)
    put_chk(pgt0, pct0, 3, [
        "WWWWWWWW",
        "GGGGGGGG",
        "G......G",
        "G.GGGG.G",
        "G.GGGG.G",
        "G......G",
        "GGGGGGGG",
        "BBBBBBBB",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "S8_WALL")

    # 4: Military Cover Crate (Light Green top bevel + Olive X-slat crate, blocks vision!)
    put_chk(pgt0, pct0, 4, [
        "LLLLLLLL",
        "G......G",
        "G.G..G.G",
        "G..GG..G",
        "G..GG..G",
        "G.G..G.G",
        "G......G",
        "GGGGGGGG",
    ], {".": 1, "L": 3, "G": 2}, 1, "S8_CRATE")

    # 5: Locked Security Blast Door (Gray shutters + Crimson security lock stripe!)
    put_chk(pgt0, pct0, 5, [
        "GGGGGGGG",
        "G.GGGG.G",
        "RRRRRRRR",
        "R..RR..R",
        "R..RR..R",
        "RRRRRRRR",
        "G.GGGG.G",
        "GGGGGGGG",
    ], {".": 1, "G": 14, "R": 8}, 1, "S8_DOOR_LOCK")

    # 6: Open Doorway (Gray side jambs, open passage)
    put_chk(pgt0, pct0, 6, [
        "G......G",
        "G......G",
        "G......G",
        "G......G",
        "G......G",
        "G......G",
        "G......G",
        "G......G",
    ], {".": 1, "G": 14}, 1, "S8_DOOR_OPEN")

    # 7: Infrared Laser Gate ON (Double Crimson beams + Gray emitter posts)
    put_chk(pgt0, pct0, 7, [
        "G......G",
        "RRRRRRRR",
        "........",
        "........",
        "........",
        "........",
        "RRRRRRRR",
        "G......G",
    ], {".": 1, "G": 14, "R": 8}, 1, "S8_LASER_ON")

    # 8: Infrared Laser Gate OFF (Side emitters only - safe to cross!)
    put_chk(pgt0, pct0, 8, [
        "G......G",
        "G......G",
        "........",
        "........",
        "........",
        "........",
        "G......G",
        "G......G",
    ], {".": 1, "G": 14}, 1, "S8_LASER_OFF")

    # 9: Card Key Pickup (Cyan + White keycard!)
    put_chk(pgt0, pct0, 9, [
        "........",
        ".CCCCCC.",
        "CCCCCCCC",
        "WW.WW.WW",
        "WW.WW.WW",
        "CCCCCCCC",
        ".CCCCCC.",
        "........",
    ], {".": 1, "C": 7, "W": 15}, 1, "S8_CARD")

    # 10: C4 Explosive Pack Pickup (Amber + Crimson blasting strip!)
    put_chk(pgt0, pct0, 10, [
        "........",
        "..AAAA..",
        ".AAAAAA.",
        ".RR..RR.",
        ".RRRRRR.",
        ".AAAAAA.",
        "..AAAA..",
        "........",
    ], {".": 1, "A": 11, "R": 8}, 1, "S8_C4")

    # 11: Ration Pack Pickup (Emerald + White cross!)
    put_chk(pgt0, pct0, 11, [
        "........",
        ".GGGGGG.",
        "GGGGGGGG",
        "WW.WW.WW",
        "WWWWWWWW",
        "WW.WW.WW",
        ".GGGGGG.",
        "........",
    ], {".": 1, "G": 3, "W": 15}, 1, "S8_RATION")

    # 12: Prototype Mainframe Core (Armored Cyan + Glowing Emerald Reactor, 0 clash!)
    put_chk(pgt0, pct0, 12, [
        "GGGGGGGG",
        "CCCCCCCC",
        "C.CCCC.C",
        "E.EEEE.E",
        "E.EEEE.E",
        "C.CCCC.C",
        "CCCCCCCC",
        "GGGGGGGG",
    ], {".": 1, "G": 14, "C": 7, "E": 3}, 1, "S8_CORE")

    # 13: Armed C4 Mainframe Core (Flashing Crimson/Amber Reactor!)
    put_chk(pgt0, pct0, 13, [
        "RRRRRRRR",
        "AAAAAAAA",
        "R.RRRR.R",
        "A.AAAA.A",
        "A.AAAA.A",
        "R.RRRR.R",
        "AAAAAAAA",
        "RRRRRRRR",
    ], {".": 1, "R": 8, "A": 11}, 1, "S8_CORE_ARM")

    # ========================================================================
    # BANK 2 TACTICAL CODEC DASHBOARD TILESET (rows 16..23, 256x64px)
    # ========================================================================
    pgt2 = bytearray(2048)
    pct2 = bytearray(2048)

    put_chk(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "S82_VOID")
    stamp_crisp_font(pgt2, pct2, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt2, pct2, base_offset=96, fg_col=14, bg_col=1)

    put_chk(pgt2, pct2, 1, [
        "........",
        "WWWWWWWW",
        "GGGGGGGG",
        "BBBBBBBB",
        "........",
        "........",
        "........",
        "........",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "S82_BAR_H")

    put_chk(pgt2, pct2, 2, ["........",".######.",".######.",".######.",".######.",".######.","........","........"], {".": 1, "#": 3}, 1, "S82_LIFE_OK")
    put_chk(pgt2, pct2, 3, ["........",".######.",".######.",".######.",".######.",".######.","........","........"], {".": 1, "#": 8}, 1, "S82_LIFE_CR")
    put_chk(pgt2, pct2, 4, ["........","........",".##..##.","........",".##..##.","........","........","........"], {".": 1, "#": 4}, 1, "S82_LIFE_EM")
    put_chk(pgt2, pct2, 5, ["...#...."] * 8, {".": 1, "#": 4}, 1, "S82_DIV_V")
    put_chk(pgt2, pct2, 6, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 2}, 1, "S82_COD_H")
    put_chk(pgt2, pct2, 10, ["........",".######.","########","########","########",".######.","........","........"], {".": 1, "#": 3}, 1, "S82_LED_OK")
    put_chk(pgt2, pct2, 11, ["........",".######.","########","########","########",".######.","........","........"], {".": 1, "#": 8}, 1, "S82_LED_AL")

    # ========================================================================
    # 8x8 HARDWARE SPRITES (VDP Reg 1 = $E0, 9 patterns = 72B!)
    #   0: Operative Walk 0    1: Operative Walk 1
    #   2: Cardboard Box [X]   3: CQC Punch [Z]
    #   4: Guard Facing R/D    5: Guard Facing L/U
    #   6: Stunned Guard       7: Iconic [!] Alert Mark!
    #   8: Enemy Alert Shot
    # ========================================================================
    sprites = [
        # 0: Operative 0
        ["..####..", "..####..", ".######.", ".######.", "..####..", "..#..#..", ".##..##.", "........"],
        # 1: Operative 1
        ["..####..", "..####..", ".######.", "..####..", "..####..", "..####..", "..#..#..", "........"],
        # 2: Cardboard Box [X]!
        [".######.", "########", "#......#", "########", "#..##..#", "#......#", "########", ".######."],
        # 3: CQC Strike [Z]!
        ["..####..", "..####..", ".#######", ".#######", "..####..", ".#...#..", ".#....#.", "........"],
        # 4: Guard Facing R/D (helmet + rifle right!)
        [".######.", "..####..", ".######.", ".#######", "..####..", "..#..#..", ".#....#.", "........"],
        # 5: Guard Facing L/U (helmet + rifle left!)
        [".######.", "..####..", ".######.", "#######.", "..####..", "..#..#..", ".#....#.", "........"],
        # 6: Knocked-Out Guard (stars + prone body)
        [".#....#.", "...##...", "........", "........", ".##.###.", "#######.", ".######.", "........"],
        # 7: Iconic [!] Exclamation Mark!
        ["..####..", "..####..", "..####..", "...##...", "...##...", "........", "..####..", "..####.."],
        # 8: Alert Rifle Shot
        ["........", "........", "...##...", "..####..", "..####..", "...##...", "........", "........"],
    ]
    sgt = b"".join(make_8x8_spr(s) for s in sprites)

    with open(os.path.join(OUT_DIR, "s8_pgt0.bin"), "wb") as f: f.write(pgt0)
    with open(os.path.join(OUT_DIR, "s8_pct0.bin"), "wb") as f: f.write(pct0)
    with open(os.path.join(OUT_DIR, "s8_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "s8_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "s8_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built IRON PHANTOM 8X8 assets (Bank0/1=4KB, Bank2=4KB, SGT={len(sgt)}B, 0 clashes!)")


if __name__ == "__main__":
    build_stealth_8x8_assets()
