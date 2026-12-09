#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action (GRAND FINALE) — EGGERLAND 8x8 MSX1 SCREEN 2 Asset Generator (Rev 2)
Generates crisp 8x8 HAL-style castle puzzle tiles:
  - Tiles 0..10: Static room tiles (Floor, Wall, Water, Emerald(base), Heart, Door, Chest, Egg Bridge, Border)
  - Tiles 17..31 (masks 1..15): TRUE 2D 4px x 4px Half-Tile Emerald Framer Composite BG Tiles!
    Every 4-bit quadrant mask (bit0=TL, bit1=TR, bit2=BL, bit3=BR) renders a pixel-exact
    8x8 Emerald Framer across any (0,0), (4,0), (0,4), or (4,4) half-tile position with
    ZERO color clash and ZERO sprite-limit flicker!
  - Sprites 0..6: Lolo (2 frames), Snakey, Medusa, Alma, Pushable Egg, Magic Shot.
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "egg_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def bits_from_art(rows):
    out = bytearray()
    for r in rows:
        b = 0
        for i, ch in enumerate(r[:8]):
            if ch != '.':
                b |= (0x80 >> i)
        out.append(b)
    return bytes(out)

def build_eggerland_assets():
    pgt = bytearray(256)
    pct = bytearray(256)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Castle Stone Floor (clean dark floor with subtle corner dot)
    set_t(0, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        ".......#",
    ], 0x41)

    # 1: Solid Castle Wall (crisp gray/white beveled brick)
    set_t(1, [
        "########",
        "#......#",
        "###..###",
        "#......#",
        "########",
        "..#..#..",
        "###..###",
        "........",
    ], [0xF1,0xE1,0xE1,0x41,0xE1,0x41,0xE1,0x11])

    # 2: Water / River (sparkling blue/cyan waves!)
    set_t(2, [
        "........",
        ".##..##.",
        "........",
        "........",
        "...##...",
        "........",
        "##....##",
        "........",
    ], 0x75)

    # 3: Emerald Framer (base full 8x8 icon)
    EM_ART = [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
    ]
    EM_COL = [0x31,0x21,0x31,0xF1,0xF1,0x31,0x21,0x21]
    set_t(3, EM_ART, EM_COL)

    # 4: Heart Framer (bright red/pink heart!)
    set_t(4, [
        "........",
        ".##..##.",
        "########",
        "########",
        ".######.",
        "..####..",
        "...##...",
        "........",
    ], [0x11,0x91,0x91,0x81,0x81,0x81,0x61,0x11])

    # 5: Locked Exit Door (closed dark-red gate)
    set_t(5, [
        ".######.",
        "########",
        "##.##.##",
        "##.##.##",
        "########",
        "##.##.##",
        "##.##.##",
        "########",
    ], 0x61)

    # 6: Closed Treasure Chest (brown/gold locked chest)
    set_t(6, [
        "........",
        ".######.",
        "########",
        "###..###",
        "########",
        "########",
        ".######.",
        "........",
    ], [0x11,0xA1,0x61,0xB1,0x61,0x61,0x61,0x11])

    # 7: Open Treasure Chest with Glowing Jewel! (Yellow/Cyan!)
    set_t(7, [
        "..####..",
        ".##..##.",
        "########",
        "##.##.##",
        "########",
        "########",
        ".######.",
        "........",
    ], [0x71,0xF1,0xB1,0x71,0xB1,0xA1,0xA1,0x11])

    # 8: Floating Egg Bridge in Water! (White egg floating on blue water!)
    set_t(8, [
        "..####..",
        ".######.",
        "########",
        "##.##.##",
        "########",
        ".######.",
        "..####..",
        "........",
    ], 0xF5)

    # 9: OPEN Exit Door (glowing Cyan/White archway!)
    set_t(9, [
        ".######.",
        "##....##",
        "##.##.##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "########",
    ], [0xF1,0x71,0xF1,0x71,0x71,0x51,0x51,0x71])

    # 10: Outer Castle Border Pillar
    set_t(10, [
        "###.###.",
        "###.###.",
        "........",
        ".###.###",
        ".###.###",
        "........",
        "###.###.",
        "........",
    ], 0x41)

    # --- Tiles 17..31 (16 + mask, mask=1..15): TRUE 2D 4x4 Half-Tile Emerald Composite Tiles! ---
    # Quadrants of EM_ART:
    Q_TL = [EM_ART[r][0:4] for r in range(0, 4)]
    Q_TR = [EM_ART[r][4:8] for r in range(0, 4)]
    Q_BL = [EM_ART[r][0:4] for r in range(4, 8)]
    Q_BR = [EM_ART[r][4:8] for r in range(4, 8)]
    COL_TOP = EM_COL[0:4]  # [0x31, 0x21, 0x31, 0xF1]
    COL_BOT = EM_COL[4:8]  # [0xF1, 0x31, 0x21, 0x21]

    for mask in range(1, 16):
        has_tl = (mask & 1) != 0
        has_tr = (mask & 2) != 0
        has_bl = (mask & 4) != 0
        has_br = (mask & 8) != 0

        # Pick which 4x4 Emerald corner piece goes into each occupied quadrant:
        def pick_q(inward_x, inward_y):
            # inward_x=True means Emerald continues right/left inside this tile
            # Let's map directly by (is_left_piece, is_top_piece)
            pass

        # For TL slot (top-left of tile):
        #   if TR is also set -> this is the LEFT half of an Emerald, else RIGHT half
        #   if BL is also set -> this is the TOP half of an Emerald, else BOTTOM half
        tl_art = (Q_TL if has_bl else Q_BL) if has_tr else (Q_TR if has_bl else Q_BR)
        tr_art = (Q_TR if has_br else Q_BR) if has_tl else (Q_TL if has_br else Q_BL)
        bl_art = (Q_BL if has_tl else Q_TL) if has_br else (Q_BR if has_tl else Q_TR)
        br_art = (Q_BR if has_tr else Q_TR) if has_bl else (Q_BL if has_tr else Q_TL)

        rows = []
        for r in range(4):
            l_part = tl_art[r] if has_tl else "...."
            r_part = tr_art[r] if has_tr else "...."
            rows.append(l_part + r_part)
        for r in range(4):
            l_part = bl_art[r] if has_bl else "...."
            r_part = br_art[r] if has_br else "...."
            rows.append(l_part + r_part)

        # Color per scanline (rows 0..3 and rows 4..7):
        cols = []
        if has_tl or has_tr:
            top_is_em_top = (has_tl and has_bl) or (has_tr and has_br)
            cols.extend(COL_TOP if top_is_em_top else COL_BOT)
        else:
            cols.extend([0x41] * 4)
        if has_bl or has_br:
            bot_is_em_bot = (has_bl and has_tl) or (has_br and has_tr)
            cols.extend(COL_BOT if bot_is_em_bot else COL_TOP)
        else:
            cols.extend([0x41] * 4)

        set_t(16 + mask, rows, cols)

    # --- Hardware Sprites (8x8): Lolo, Snakey, Medusa, Alma, Egg, Magic Shot ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: Lolo Step A (cute round cyan hero with big eyes!)
    set_spr(0, [
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        "########",
        ".######.",
        "..#..#..",
        ".##..##.",
    ])
    # 1: Lolo Step B
    set_spr(1, [
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        "########",
        ".######.",
        "...##...",
        "..#..#..",
    ])
    # 2: Snakey (coiled serpent!)
    set_spr(2, [
        "...###..",
        "..##.##.",
        "..#####.",
        "....##..",
        "..####..",
        ".##..##.",
        "########",
        ".######.",
    ])
    # 3: Medusa Statue (horned stone gorgon with piercing eyes!)
    set_spr(3, [
        "#.#..#.#",
        ".######.",
        "##.##.##",
        "########",
        ".######.",
        "..####..",
        ".######.",
        "########",
    ])
    # 4: Alma (rolling horned chaser!)
    set_spr(4, [
        ".##..##.",
        "########",
        "##.##.##",
        "########",
        ".######.",
        ".#....#.",
        "##....##",
        "........",
    ])
    # 5: Pushable Egg! (crisp white oval egg)
    set_spr(5, [
        "..####..",
        ".######.",
        "########",
        "########",
        "########",
        "########",
        ".######.",
        "..####..",
    ])
    # 6: Magic Egg-Shot Projectile (glowing cyan star!)
    set_spr(6, [
        "........",
        "...##...",
        "..####..",
        ".######.",
        "..####..",
        "...##...",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "egg_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "egg_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "egg_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Eggerland 8x8 Rev 2 assets (with 15 4x4 Emerald composite tiles) in build/egg_assets/")

if __name__ == "__main__":
    build_eggerland_assets()
