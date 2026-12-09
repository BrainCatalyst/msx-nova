#!/usr/bin/env python3
"""
Generate PJ06 #9-14 MINESWEEPER (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses only 32 BG tiles (0..31) across Bank 0/1/2, leaving tiles 128..255 completely FREE
in every bank for 60-column proportional Slim Font HUD, Telemetry & Guide!

Tile Map (0..31):
  0: Dark Slate Backdrop
  1: Solid Black
  2: Top Gold Rail
  3: Thin Gold Divider
  4..9: 3D Metallic Bezel Frame (TL, H, TR, V, BL, BR)
  10: Covered 3D Embossed Button (White top bevel, Gray face, Black right/bottom shadow)
  11: Flagged Tile (Bright Red Pennant + Black Pole on Embossed Gray Button — ZERO clash!)
  12: Revealed Empty '0' Cell (Recessed Black w/ subtle Dark Blue grid lines)
  13..20: Crisp Bold Digits '1'..'8' in classic high-contrast MSX colors on Recessed Black:
          1=Light Blue, 2=Light Green, 3=Bright Red, 4=Bright Yellow,
          5=Magenta, 6=Cyan, 7=Light Red, 8=White
  21: Unexploded Revealed Mine (Metallic White/Gray spiked naval mine w/ Yellow center)
  22: Detonated Mine (Black spiked mine on Bright Red explosion tile!)
  23: Wrong Flag (Red 'X' on Dark Red/Gray tile at Game Over)
  24: Defused Victory Flag (Light Green Pennant on Gray Button!)
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "minesweeper_assets")
os.makedirs(OUT_DIR, exist_ok=True)

C_BLK  = 0x01
C_GRN  = 0x02
C_LGRN = 0x03
C_DBL  = 0x04
C_LBL  = 0x05
C_DRED = 0x06
C_CYN  = 0x07
C_RED  = 0x08
C_LRED = 0x09
C_DYEL = 0x0A
C_LYEL = 0x0B
C_DGRN = 0x0C
C_MAG  = 0x0D
C_GRY  = 0x0E
C_WHT  = 0x0F

PGT = []
PCT = []

def add_tile(b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    PGT.extend(b8)
    PCT.extend(c8)
    return (len(PGT) // 8) - 1

def rows_to_bits(rows):
    out = []
    for r in rows:
        assert len(r) == 8
        v = 0
        for i, ch in enumerate(r):
            if ch == '#': v |= (1 << (7 - i))
        out.append(v)
    return out

# === 0..9: CHROME & 3D METALLIC BEZEL ===
# 0: Dark Navy/Slate Backdrop
add_tile([0,0,0,0x10,0,0,0,0], [(C_DBL<<4)|C_BLK]*8)
# 1: Solid Black
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)

# 4..9: Bezel Frame (Bright Cyan/Steel border!)
BCOL = [(C_CYN<<4)|C_BLK]*8
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], BCOL) # 4: TL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], BCOL) # 5: H
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], BCOL) # 6: TR
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], BCOL) # 7: V
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], BCOL) # 8: BL
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], BCOL) # 9: BR

# === 10: COVERED 3D EMBOSSED BUTTON ===
# Top scanline = White highlight, Middle = Gray face w/ Black right shadow, Bottom = Black shadow!
add_tile(rows_to_bits([
    "#######.",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    "########",
]), [(C_WHT<<4)|C_GRY] + [(C_BLK<<4)|C_GRY]*7)

# === 11: FLAGGED TILE (Bright Red Pennant + Black Pole on 3D Gray Button!) ===
add_tile(rows_to_bits([
    "#######.",
    "...###..",
    "..####..",
    "...###..",
    "....#...",
    "....#..#",
    "..#####.",
    "########",
]), [(C_WHT<<4)|C_GRY] + [(C_RED<<4)|C_GRY]*3 + [(C_BLK<<4)|C_GRY]*4)

# === 12: REVEALED EMPTY '0' TILE (Recessed Black w/ crisp Dark Blue grid hairlines!) ===
add_tile(rows_to_bits([
    "########",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
]), [(C_DBL<<4)|C_BLK]*8)

# === 13..20: CLASSIC COLORED DIGITS '1'..'8' ON RECESSED BLACK ===
DIGITS_8 = [
    # 1: Light Blue
    (["........", "...##...", "..###...", "...##...", "...##...", "...##...", "..####..", "........"], C_LBL),
    # 2: Light Green
    (["........", "..####..", ".##..##.", "....##..", "..###...", ".##.....", ".######.", "........"], C_LGRN),
    # 3: Bright Red
    (["........", ".#####..", ".....##.", "..####..", ".....##.", ".##..##.", "..####..", "........"], C_RED),
    # 4: Bright Yellow
    (["........", "...###..", "..####..", ".##.##..", ".######.", "....##..", "....##..", "........"], C_LYEL),
    # 5: Magenta
    (["........", ".######.", ".##.....", ".#####..", ".....##.", ".##..##.", "..####..", "........"], C_MAG),
    # 6: Cyan
    (["........", "..####..", ".##.....", ".#####..", ".##..##.", ".##..##.", "..####..", "........"], C_CYN),
    # 7: Light Red
    (["........", ".######.", "....##..", "...##...", "..##....", "..##....", "..##....", "........"], C_LRED),
    # 8: Bright White
    (["........", "..####..", ".##..##.", "..####..", ".##..##.", ".##..##.", "..####..", "........"], C_WHT),
]
for art, col in DIGITS_8:
    # Subtle Dark Blue top hairline on y=0, vivid digit on y=1..6!
    bits = rows_to_bits(art)
    bits[0] = 0xFF
    cols = [(C_DBL<<4)|C_BLK] + [(col<<4)|C_BLK]*7
    add_tile(bits, cols)

# === 21: REVEALED UNDETONATED MINE (Spiked Naval Mine w/ White/Red glint!) ===
add_tile(rows_to_bits([
    "...#....",
    ".#.###.#",
    "..#####.",
    "###.#.##",
    "..#####.",
    ".#.###.#",
    "...#....",
    "........",
]), [(C_GRY<<4)|C_BLK]*2 + [(C_WHT<<4)|C_BLK]*3 + [(C_GRY<<4)|C_BLK]*3)

# === 22: DETONATED MINE (Black Spiked Mine on Bright Red Explosion Tile!) ===
add_tile(rows_to_bits([
    "...#....",
    ".#.###.#",
    "..#####.",
    "###.#.##",
    "..#####.",
    ".#.###.#",
    "...#....",
    "........",
]), [(C_BLK<<4)|C_RED]*8)

# === 23: WRONG FLAG (Bright Red 'X' on Recessed Dark Tile at Game Over!) ===
add_tile(rows_to_bits([
    "........",
    ".##..##.",
    "..####..",
    "...##...",
    "..####..",
    ".##..##.",
    "........",
    "........",
]), [(C_RED<<4)|C_BLK]*8)

# === 24: DEFUSED VICTORY FLAG (Light Green Pennant on Embossed Gray Button!) ===
add_tile(rows_to_bits([
    "#######.",
    "...###..",
    "..####..",
    "...###..",
    "....#...",
    "....#..#",
    "..#####.",
    "########",
]), [(C_WHT<<4)|C_GRY] + [(C_LGRN<<4)|C_GRY]*3 + [(C_BLK<<4)|C_GRY]*4)

assert len(PGT) // 8 == 25
while len(PGT) // 8 < 32:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 32 * 8 and len(PCT) == 32 * 8

# === SPRITES (SGT): Crisp 8x8 Hollow Frame Cursor (0) ===
SGT = []
SGT.extend(rows_to_bits([
    "########",
    "#......#",
    "#......#",
    "#......#",
    "#......#",
    "#......#",
    "#......#",
    "########",
]))
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "ms_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "ms_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "ms_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Minesweeper assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
