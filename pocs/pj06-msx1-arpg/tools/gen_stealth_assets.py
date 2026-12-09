#!/usr/bin/env python3
"""
PJ06 EXTRA — IRON PHANTOM: TACTICAL ESPIONAGE (build/wave3_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_stealth.rom — Metal Gear-inspired MSX1 Tactical Stealth Infiltration PoC
    - Bank 0 & Bank 1 (rows 0..15, 256x128px, 16x8 16x16 tiles):
      Fortress Steel Floor, Vision-Cone Scanned Floor (Amber/Crimson), Concrete Walls,
      Olive Cover Crates, Locked Card Blast Doors, Blinking Laser Gates,
      Collectible Keycards/C4/Ration, and Prototype Mainframe Core!
    - Bank 2 (rows 16..23, 256x64px):
      Tactical Codec 140.85 HUD, LIFE Gauge, Item Badges, STEALTH/ALERT Status,
      Live 2x2 Fortress Mini-Radar & Crisp Non-Touching 6x7 Font!
    - 16x16 Hardware Sprites (max_spr/line <= 4):
      Stealth Operative (4 dirs + CQC Punch + Cardboard Box!), Patrolling Guard (4 dirs + Stunned),
      Iconic [!] Alert Exclamation Mark & Enemy Shot!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_16x16_spr
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def put_16x16(pgt, pct, base_tid, rows16, cmap, bg_col, label):
    """Split a 16x16 tile into 4 contiguous 8x8 tiles (TL, TR, BL, BR) with strict clash check."""
    assert len(rows16) == 16 and all(len(r) == 16 for r in rows16), f"Bad 16x16 {label}"
    quads = [
        [r[:8] for r in rows16[:8]],
        [r[8:] for r in rows16[:8]],
        [r[:8] for r in rows16[8:]],
        [r[8:] for r in rows16[8:]],
    ]
    for i, q in enumerate(quads):
        put_chk(pgt, pct, base_tid + i, q, cmap, bg_col, f"{label}_q{i}")


def build_stealth_assets():
    # ========================================================================
    # BANK 0 & BANK 1 FORTRESS PLAYFIELD TILESET (16x16 metatile blocks = 4 tiles each!)
    #   Metatile ID m (0..15) occupies 8x8 tiles [m*4 .. m*4+3]!
    #     0: Steel Floor (Dark midnight + subtle cobalt rivet dots)
    #     1: Vision Cone Floor (CAUTION Amber scan-stripe overlay!)
    #     2: Alert Vision Floor (ALERT Crimson scan-stripe overlay!)
    #     3: Concrete Fortress Wall (Heavy Gray/White beveled masonry)
    #     4: Military Cover Crate (Olive/Emerald supply crate - blocks sight & movement!)
    #     5: Locked Blast Door (Card 1/2 Steel shutters + Crimson lock stripe!)
    #     6: Open Blast Doorway (Dark recessed floor with side frames)
    #     7: Infrared Laser Gate ON (Blinking horizontal Crimson laser beams!)
    #     8: Infrared Laser Gate OFF (Side emitters only - safe to cross!)
    #     9: Card Key Pickup (Glowing Cyan/White security keycard on floor)
    #    10: C4 Explosive Pickup (Warm Amber/Red C4 charge pack on floor)
    #    11: Ration Pickup (Emerald medical ration pack on floor)
    #    12: Prototype Mainframe Core (Glowing Emerald/Cyan tactical reactor!)
    #    13: Armed C4 Core (Flashing Crimson/Amber armed core!)
    #    14: Room Exit Arrow Floor (Subtle Cyan threshold marker)
    # ========================================================================
    pgt0 = bytearray(2048)
    pct0 = bytearray(2048)

    # 0: Steel Floor (calm dark floor with tiny subtle corner rivet)
    put_16x16(pgt0, pct0, 0 * 4, [
        "................",
        ".#............#.",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".#............#.",
        "................",
    ], {".": 1, "#": 4}, 1, "ST_FLOOR")

    # 1: Vision Cone Floor (Guard Sightline - crisp diagonal Amber scan hatch!)
    put_16x16(pgt0, pct0, 1 * 4, [
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
    ], {".": 1, "#": 11}, 1, "ST_CONE_AMB")

    # 2: Alert Vision Floor (Crimson scan hatch!)
    put_16x16(pgt0, pct0, 2 * 4, [
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
        "................",
        ".#...#...#...#..",
        "................",
        "...#...#...#...#",
    ], {".": 1, "#": 8}, 1, "ST_CONE_RED")

    # 3: Heavy Concrete Fortress Wall (White top bevel + Gray armored panels + Cobalt shadow)
    put_16x16(pgt0, pct0, 3 * 4, [
        "WWWWWWWWWWWWWWWW",
        "GGGGGGGGGGGGGGGG",
        "G..............G",
        "G.GGGGGGGGGGGG.G",
        "G.GGGGGGGGGGGG.G",
        "G.GGGGGGGGGGGG.G",
        "G..............G",
        "BBBBBBBBBBBBBBBB",
        "GGGGGGGGGGGGGGGG",
        "G......GG......G",
        "G.GGGG.GG.GGGG.G",
        "G.GGGG.GG.GGGG.G",
        "G.GGGG.GG.GGGG.G",
        "G......GG......G",
        "BBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBB",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "ST_WALL")

    # 4: Military Cover Crate (Light Green top bevel + Olive Green armored slats, strictly <=2 cols/row!)
    put_16x16(pgt0, pct0, 4 * 4, [
        "................",
        ".LLLLLLLLLLLLLL.",
        ".LL..........LL.",
        ".G.GGGGGGGGGG.G.",
        ".G.G..GGGG..G.G.",
        ".G.G.G....G.G.G.",
        ".G.G..G..G..G.G.",
        ".G.G...GG...G.G.",
        ".G.G...GG...G.G.",
        ".G.G..G..G..G.G.",
        ".G.G.G....G.G.G.",
        ".G.G..GGGG..G.G.",
        ".G.GGGGGGGGGG.G.",
        ".GG..........GG.",
        ".GGGGGGGGGGGGGG.",
        "................",
    ], {".": 1, "L": 3, "G": 2}, 1, "ST_CRATE")

    # 5: Locked Security Blast Door (Steel shutters + Crimson security lock bar!)
    put_16x16(pgt0, pct0, 5 * 4, [
        "GGGGGGGGGGGGGGGG",
        "G..............G",
        "G.GGGGGGGGGGGG.G",
        "G.GGGGGGGGGGGG.G",
        "G..............G",
        "RRRRRRRRRRRRRRRR",
        "R..RRRRRRRRRR..R",
        "RRRRRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        "R..RRRRRRRRRR..R",
        "RRRRRRRRRRRRRRRR",
        "G..............G",
        "G.GGGGGGGGGGGG.G",
        "G.GGGGGGGGGGGG.G",
        "G..............G",
        "GGGGGGGGGGGGGGGG",
    ], {".": 1, "G": 14, "R": 8}, 1, "ST_DOOR_LOCK")

    # 6: Open Doorway Floor (Side metallic jambs, open black passage!)
    put_16x16(pgt0, pct0, 6 * 4, [
        "GG............GG",
        "GG............GG",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "G..............G",
        "GG............GG",
        "GG............GG",
    ], {".": 1, "G": 14}, 1, "ST_DOOR_OPEN")

    # 7: Infrared Laser Gate ON (Triple Crimson laser beams!)
    put_16x16(pgt0, pct0, 7 * 4, [
        "GG............GG",
        "GG............GG",
        "RRRRRRRRRRRRRRRR",
        "................",
        "................",
        "................",
        "................",
        "RRRRRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        "................",
        "................",
        "................",
        "................",
        "RRRRRRRRRRRRRRRR",
        "GG............GG",
        "GG............GG",
    ], {".": 1, "G": 14, "R": 8}, 1, "ST_LASER_ON")

    # 8: Infrared Laser Gate OFF (Safe to pass - side emitters only!)
    put_16x16(pgt0, pct0, 8 * 4, [
        "GG............GG",
        "GG............GG",
        "G..............G",
        "................",
        "................",
        "................",
        "................",
        "G..............G",
        "G..............G",
        "................",
        "................",
        "................",
        "................",
        "G..............G",
        "GG............GG",
        "GG............GG",
    ], {".": 1, "G": 14}, 1, "ST_LASER_OFF")

    # 9: Card Key Pickup (Electric Cyan & White keycard!)
    put_16x16(pgt0, pct0, 9 * 4, [
        "................",
        "................",
        "................",
        "...CCCCCCCCCC...",
        "..CCCCCCCCCCCC..",
        "..CC........CC..",
        "..WW..WWWW..WW..",
        "..WW..WWWW..WW..",
        "..CC........CC..",
        "..CC.CCCCCC.CC..",
        "..CCCCCCCCCCCC..",
        "...CCCCCCCCCC...",
        "................",
        "................",
        "................",
        "................",
    ], {".": 1, "C": 7, "W": 15}, 1, "ST_ITEM_CARD")

    # 10: C4 Explosive Pack Pickup (Amber casing + Crimson blasting strip, strictly <=2 cols/row!)
    put_16x16(pgt0, pct0, 10 * 4, [
        "................",
        "................",
        "....AAAAAAAA....",
        "...AA......AA...",
        "...AAAAAAAAAA...",
        "...RR.RRRR.RR...",
        "...RR.RRRR.RR...",
        "...RR.RRRR.RR...",
        "...AAAAAAAAAA...",
        "...AA......AA...",
        "...AAAAAAAAAA...",
        "....AAAAAAAA....",
        "................",
        "................",
        "................",
        "................",
    ], {".": 1, "A": 11, "R": 8}, 1, "ST_ITEM_C4")

    # 11: Ration Pack Pickup (Emerald pack + White med cross band, strictly <=2 cols/row!)
    put_16x16(pgt0, pct0, 11 * 4, [
        "................",
        "................",
        "................",
        "...GGGGGGGGGG...",
        "..GGGGGGGGGGGG..",
        "..GG........GG..",
        "..WW...WW...WW..",
        "..WW..WWWW..WW..",
        "..WW...WW...WW..",
        "..GG........GG..",
        "..GGGGGGGGGGGG..",
        "...GGGGGGGGGG...",
        "................",
        "................",
        "................",
        "................",
    ], {".": 1, "G": 3, "W": 15}, 1, "ST_ITEM_RAT")

    # 12: Prototype Mainframe Core (Armored Gray cap + Cyan fins + Emerald reactor core, 0 clash!)
    put_16x16(pgt0, pct0, 12 * 4, [
        "GGGGGGGGGGGGGGGG",
        "G..............G",
        "C.CCCCCCCCCCCC.C",
        "C.C..........C.C",
        "C.C.CCCCCCCC.C.C",
        "C.C.C......C.C.C",
        "E.E.E.EEEE.E.E.E",
        "E.E.E.EEEE.E.E.E",
        "E.E.E.EEEE.E.E.E",
        "E.E.E.EEEE.E.E.E",
        "C.C.C......C.C.C",
        "C.C.CCCCCCCC.C.C",
        "C.C..........C.C",
        "C.CCCCCCCCCCCC.C",
        "G..............G",
        "GGGGGGGGGGGGGGGG",
    ], {".": 1, "G": 14, "C": 7, "E": 3}, 1, "ST_CORE")

    # 13: Armed C4 Mainframe Core (Flashing Crimson/Amber reactor countdown, 0 clash!)
    put_16x16(pgt0, pct0, 13 * 4, [
        "RRRRRRRRRRRRRRRR",
        "R..............R",
        "A.AAAAAAAAAAAA.A",
        "A.A..........A.A",
        "R.R.RRRRRRRR.R.R",
        "R.R.R......R.R.R",
        "A.A.A.AAAA.A.A.A",
        "A.A.A.AAAA.A.A.A",
        "A.A.A.AAAA.A.A.A",
        "A.A.A.AAAA.A.A.A",
        "R.R.R......R.R.R",
        "R.R.RRRRRRRR.R.R",
        "A.A..........A.A",
        "A.AAAAAAAAAAAA.A",
        "R..............R",
        "RRRRRRRRRRRRRRRR",
    ], {".": 1, "R": 8, "A": 11}, 1, "ST_CORE_ARM")

    # 14: Room Threshold Arrow Floor (Subtle Emerald/Cyan doorway guide!)
    put_16x16(pgt0, pct0, 14 * 4, [
        "................",
        "................",
        "................",
        "................",
        "......CCCC......",
        ".....CCCCCC.....",
        "................",
        "................",
        "................",
        "................",
        ".....CCCCCC.....",
        "......CCCC......",
        "................",
        "................",
        "................",
        "................",
    ], {".": 1, "C": 4}, 1, "ST_EXIT_PAD")

    # ========================================================================
    # BANK 2 TACTICAL CODEC DASHBOARD TILESET (rows 16..23, 256x64px)
    #   0: VOID BLACK
    #   1: Top Tactical Bezel Separator
    #   2: LIFE Segment FULL (Emerald $03)
    #   3: LIFE Segment CRIT (Crimson $08)
    #   4: LIFE Segment EMPTY (Dim Cobalt $04)
    #   5: Vertical Panel Divider
    #   6: Codec Border Horizontal (Emerald $02)
    #   7: Mini-Radar Room Unvisited/Other (Dim Cobalt $04 box)
    #   8: Mini-Radar Current Room (Bright Cyan $07 filled box!)
    #   9: Mini-Radar Objective Vault (Amber $0B pulsing box!)
    #  10: STEALTH Green Status LED
    #  11: ALERT Crimson Status LED
    #  32..95: Crisp White ASCII ($0F)
    #  128..191: Crisp Soft Gray ASCII ($0E)
    # ========================================================================
    pgt2 = bytearray(2048)
    pct2 = bytearray(2048)

    put_chk(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "ST2_VOID")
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
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "ST2_BAR_H")

    put_chk(pgt2, pct2, 2, [
        "........",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 3}, 1, "ST2_LIFE_OK")

    put_chk(pgt2, pct2, 3, [
        "........",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 8}, 1, "ST2_LIFE_CR")

    put_chk(pgt2, pct2, 4, [
        "........",
        "........",
        ".##..##.",
        "........",
        ".##..##.",
        "........",
        "........",
        "........",
    ], {".": 1, "#": 4}, 1, "ST2_LIFE_EM")

    put_chk(pgt2, pct2, 5, ["...#...."] * 8, {".": 1, "#": 4}, 1, "ST2_DIV_V")
    put_chk(pgt2, pct2, 6, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 2}, 1, "ST2_COD_H")

    # Mini-Radar 2x2 Room Cells (tiles 7, 8, 9)
    put_chk(pgt2, pct2, 7, [
        "........",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".######.",
        "........",
    ], {".": 1, "#": 4}, 1, "ST2_RAD_OTH")

    put_chk(pgt2, pct2, 8, [
        "........",
        ".######.",
        ".######.",
        ".##..##.",
        ".##..##.",
        ".######.",
        ".######.",
        "........",
    ], {".": 1, "#": 7}, 1, "ST2_RAD_CUR")

    put_chk(pgt2, pct2, 9, [
        "........",
        ".######.",
        ".#.##.#.",
        ".######.",
        ".######.",
        ".#.##.#.",
        ".######.",
        "........",
    ], {".": 1, "#": 11}, 1, "ST2_RAD_OBJ")

    put_chk(pgt2, pct2, 10, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 3}, 1, "ST2_LED_OK")

    put_chk(pgt2, pct2, 11, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], {".": 1, "#": 8}, 1, "ST2_LED_AL")

    # ========================================================================
    # 16x16 HARDWARE SPRITES (9 patterns = 288B, strictly <= 4 sprites/line!)
    #   pat 0 (*4=0):  Operative Standing / Walking Frame 0
    #   pat 1 (*4=4):  Operative Walking Frame 1
    #   pat 2 (*4=8):  CARDBOARD BOX Stealth Disguise! [X]
    #   pat 3 (*4=12): Operative CQC Takedown Punch! [Z]
    #   pat 4 (*4=16): Patrolling Guard Facing R/D
    #   pat 5 (*4=20): Patrolling Guard Facing L/U
    #   pat 6 (*4=24): Knocked-Out Guard (Stunned on floor!)
    #   pat 7 (*4=28): ICONIC [!] ALERT EXCLAMATION MARK!
    #   pat 8 (*4=32): Enemy Alert Rifle Shot / Spark
    # ========================================================================
    sp_op0 = [
        ".....######.....",
        "....########....",
        "....########....",
        ".....######.....",
        "......####......",
        "...##########...",
        "..############..",
        "..##.######.##..",
        "..##.######.##..",
        ".....######.....",
        "....###..###....",
        "....###..###....",
        "...###....###...",
        "...###....###...",
        "..####....####..",
        "................",
    ]
    sp_op1 = [
        ".....######.....",
        "....########....",
        "....########....",
        ".....######.....",
        "......####......",
        "...##########...",
        "..############..",
        "...#.######.#...",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        "....###..###....",
        "....##....##....",
        "....##....##....",
        "...###....###...",
        "................",
    ]
    sp_box = [
        "................",
        "..############..",
        ".##############.",
        ".##..........##.",
        ".##..######..##.",
        ".##..........##.",
        ".##############.",
        ".##..........##.",
        ".##..##..##..##.",
        ".##..######..##.",
        ".##..##..##..##.",
        ".##..........##.",
        ".##############.",
        "..############..",
        "................",
        "................",
    ]
    sp_cqc = [
        ".....######.....",
        "....########....",
        ".....######.....",
        "......####......",
        "...############.",
        "..##############",
        "..##.######..###",
        ".....######.....",
        ".....######.....",
        "....###..###....",
        "...###....###...",
        "...##......##...",
        "..###......###..",
        "................",
        "................",
        "................",
    ]
    sp_grd0 = [
        "....########....",
        "...##########...",
        "...##########...",
        "....##....##....",
        ".....######.....",
        "...##########...",
        "..############..",
        "..##.######.####",
        "..##.######.####",
        ".....######.....",
        "....###..###....",
        "....###..###....",
        "...###....###...",
        "...###....###...",
        "..####....####..",
        "................",
    ]
    sp_grd1 = [
        "....########....",
        "...##########...",
        "...##########...",
        "....##....##....",
        ".....######.....",
        "...##########...",
        "..############..",
        "####.######.##..",
        "####.######.##..",
        ".....######.....",
        "....###..###....",
        "....###..###....",
        "...###....###...",
        "...###....###...",
        "..####....####..",
        "................",
    ]
    sp_stun = [
        "................",
        "................",
        "....#......#....",
        "..#...#..#...#..",
        "................",
        "................",
        "................",
        "................",
        "...###..........",
        "..#####.######..",
        "..#############.",
        "...############.",
        "....##########..",
        "................",
        "................",
        "................",
    ]
    sp_excl = [
        "......####......",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        "......####......",
        "......####......",
        "......####......",
        ".......##.......",
        ".......##.......",
        "................",
        "......####......",
        ".....######.....",
        ".....######.....",
        "......####......",
        "................",
    ]
    sp_shot = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "......####......",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]

    sgt = b"".join(make_16x16_spr(s) for s in [
        sp_op0, sp_op1, sp_box, sp_cqc, sp_grd0, sp_grd1, sp_stun, sp_excl, sp_shot
    ])

    with open(os.path.join(OUT_DIR, "st_pgt0.bin"), "wb") as f: f.write(pgt0)
    with open(os.path.join(OUT_DIR, "st_pct0.bin"), "wb") as f: f.write(pct0)
    with open(os.path.join(OUT_DIR, "st_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "st_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "st_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Built IRON PHANTOM Stealth assets (Bank0/1=4KB, Bank2=4KB, SGT={len(sgt)}B, 0 clashes!)")


if __name__ == "__main__":
    build_stealth_assets()
