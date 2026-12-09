#!/usr/bin/env python3
"""
Generate PJ06 #9-11 BATTLESHIP (Full-Screen 32x24 MSX1 SCREEN 2 + 60-Col Slim Font) assets!
Only uses tiles 0..63 across Bank 0/1/2, leaving tiles 128..255 completely FREE in every bank
for 60-column proportional Slim Font HUD, Fleet Status & Tactical Log strips!
  - Tiles 0..15:  Naval console backdrop, rails, radar box borders, ocean waves, HIT flame,
                  MISS splash, SUNK crimson wreck, ghost placement preview!
  - Tiles 16..27: Directional Steel Warship Hull Parts (H-Bow, H-Mid, H-Stern, V-Bow, V-Mid, V-Stern)
                  in crisp Light Gray/White steel on Dark Blue ocean + Damaged/Burning Ship Hulls!
  - Tiles 28..47: Compact 8x8 Radar Axis Coordinates ('0'-'9' = 28..37, 'A'-'J' = 38..47) in Cyan on Navy!
  - Sprites (SGT): 8x8 Targeting Crosshair Reticle + 5 Ship-Preview Ghost Dots!
Zero TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "battleship_assets")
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

# === 0..15: CONSOLE CHROME, OCEAN & BATTLE MARKERS ===
# 0: Deep Naval Steel Console Background (Black with subtle Dark Blue rivet dot)
add_tile([0,0,0,0x10,0,0,0,0], [(C_DBL<<4)|C_BLK]*8)
# 1: Solid Black HUD
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold/Cyan Naval Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_CYN<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Bottom Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_CYN<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)

# 4..11: Radar Box Steel Frame (Cyan/Gray on Black)
FCOL = [(C_CYN<<4)|C_BLK]*8
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], FCOL) # 4: TL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], FCOL) # 5: Top
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], FCOL) # 6: TR
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], FCOL) # 7: Left/Right V-bar
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], FCOL) # 8: BL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], FCOL) # 9: Bot
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], FCOL) # 10: BR

# 11: Ocean Cell (Dark Blue with crisp Light-Blue radar grid dot & wave!)
add_tile(rows_to_bits([
    "#.......",
    "........",
    "..##....",
    "........",
    ".....##.",
    "........",
    "........",
    "........",
]), [(C_LBL<<4)|C_DBL]*8)

# 12: MISS Splash Ring (White/Cyan concentric ring on Dark Blue ocean!)
add_tile(rows_to_bits([
    "........",
    "..####..",
    ".#....#.",
    ".#.##.#.",
    ".#.##.#.",
    ".#....#.",
    "..####..",
    "........",
]), [(C_CYN<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*4 + [(C_CYN<<4)|C_DBL]*2)

# 13: HIT Fiery Explosion (Bright Yellow core + Bright Red burst on Dark Blue!)
add_tile(rows_to_bits([
    "#..#..#.",
    ".#.#.#..",
    "..###...",
    "#######.",
    "..###...",
    ".#.#.#..",
    "#..#..#.",
    "........",
]), [(C_RED<<4)|C_DBL]*2 + [(C_LYEL<<4)|C_DBL]*3 + [(C_RED<<4)|C_DBL]*3)

# 14: SUNK Wreckage (Bright Red X / Skull over Dark Red hull!)
add_tile(rows_to_bits([
    "########",
    "##....##",
    "#.#..#.#",
    "#..##..#",
    "#..##..#",
    "#.#..#.#",
    "##....##",
    "########",
]), [(C_BLK<<4)|C_DRED] + [(C_LYEL<<4)|C_DRED]*6 + [(C_BLK<<4)|C_DRED])

# 15: Thin Gold/Gray Console Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)
assert len(PGT) // 8 == 16

# === 16..23: DIRECTIONAL STEEL WARSHIP HULL PARTS (Gray/White on Dark Blue!) ===
# 16: H-Bow (Left pointing bow)
add_tile(rows_to_bits([
    "........",
    "....####",
    "..######",
    ".#######",
    ".#######",
    "..######",
    "....####",
    "........",
]), [(C_WHT<<4)|C_DBL]*3 + [(C_GRY<<4)|C_DBL]*5)

# 17: H-Mid (Warship deck + gun turret!)
add_tile(rows_to_bits([
    "........",
    "########",
    "##....##",
    "#.####.#",
    "#.####.#",
    "##....##",
    "########",
    "........",
]), [(C_WHT<<4)|C_DBL]*2 + [(C_BLK<<4)|C_GRY]*4 + [(C_WHT<<4)|C_DBL]*2)

# 18: H-Stern (Right flat stern)
add_tile(rows_to_bits([
    "........",
    "######..",
    "#######.",
    "#######.",
    "#######.",
    "#######.",
    "######..",
    "........",
]), [(C_WHT<<4)|C_DBL]*3 + [(C_GRY<<4)|C_DBL]*5)

# 19: V-Bow (Top pointing bow)
add_tile(rows_to_bits([
    "...##...",
    "..####..",
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
]), [(C_WHT<<4)|C_DBL]*3 + [(C_GRY<<4)|C_DBL]*5)

# 20: V-Mid (Vertical deck + turret!)
add_tile(rows_to_bits([
    ".######.",
    ".##..##.",
    ".#.###..",
    ".#.###..",
    ".#.###..",
    ".##..##.",
    ".######.",
    ".######.",
]), [(C_GRY<<4)|C_DBL] + [(C_WHT<<4)|C_DBL]*5 + [(C_GRY<<4)|C_DBL]*2)

# 21: V-Stern (Bottom flat stern)
add_tile(rows_to_bits([
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
    "........",
    "........",
]), [(C_GRY<<4)|C_DBL]*4 + [(C_WHT<<4)|C_DBL]*4)

# 22: Enemy Revealed Ship (on Game Over — Light Green sonar ghost hull on Dark Blue!)
add_tile(rows_to_bits([
    "........",
    ".######.",
    ".#.##.#.",
    ".######.",
    ".######.",
    ".#.##.#.",
    ".######.",
    "........",
]), [(C_LGRN<<4)|C_DBL]*8)

# 23: Center Naval Compass Emblem
add_tile(rows_to_bits([
    "...##...",
    "...##...",
    "..####..",
    "########",
    "########",
    "..####..",
    "...##...",
    "...##...",
]), [(C_CYN<<4)|C_BLK]*3 + [(C_LYEL<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*3)

assert len(PGT) // 8 == 24

# === 24..43: COMPACT 8x8 AXIS LABELS ('0'-'9' = 24..33, 'A'-'J' = 34..43) in Cyan on Black ===
AXIS_FONT = {
    '0': ["..###...",".#...#..",".#..##..",".#.#.#..",".##..#..","..###..."],
    '1': ["...#....","..##....","...#....","...#....","...#....","..###..."],
    '2': ["..###...",".#...#..","....#...","...#....","..#.....",".#####.."],
    '3': [".####...",".....#..","..###...",".....#..",".#...#..","..###..."],
    '4': [".#..#...",".#..#...",".#####..","....#...","....#...","....#..."],
    '5': [".#####..",".#......",".####...",".....#..",".#...#..","..###..."],
    '6': ["..###...",".#......",".####...",".#...#..",".#...#..","..###..."],
    '7': [".#####..",".....#..","....#...","...#....","..#.....","..#....."],
    '8': ["..###...",".#...#..","..###...",".#...#..",".#...#..","..###..."],
    '9': ["..###...",".#...#..","..####..",".....#..","....#...","..###..."],
    'A': ["..###...",".#...#..",".#####..",".#...#..",".#...#..",".#...#.."],
    'B': [".####...",".#...#..",".####...",".#...#..",".#...#..",".####..."],
    'C': ["..####..",".#......",".#......",".#......",".#......","..####.."],
    'D': [".####...",".#...#..",".#...#..",".#...#..",".#...#..",".####..."],
    'E': [".#####..",".#......",".####...",".#......",".#......",".#####.."],
    'F': [".#####..",".#......",".####...",".#......",".#......",".#......"],
    'G': ["..####..",".#......",".#..##..",".#...#..",".#...#..","..####.."],
    'H': [".#...#..",".#...#..",".#####..",".#...#..",".#...#..",".#...#.."],
    'I': ["..###...","...#....","...#....","...#....","...#....","..###..."],
    'J': ["...###..","....#...","....#...","....#...",".#..#...","..##...."],
}
for ch in "0123456789ABCDEFGHIJ":
    b8 = [0] + rows_to_bits(AXIS_FONT[ch]) + [0]
    add_tile(b8, [(C_CYN << 4) | C_BLK]*8)

assert len(PGT) // 8 == 44
while len(PGT) // 8 < 64:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 64 * 8 and len(PCT) == 64 * 8

# Sprites (SGT):
#   0: 8x8 Target Crosshair Reticle (Bright Yellow / Red pulse!)
#   1: 8x8 Ghost Ship Block (for Deployment preview on Your Fleet!)
#   2: 8x8 Last CPU Shot marker (flashing ring!)
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits([
    "###..###",
    "#......#",
    "#..##..#",
    "...##...",
    "...##...",
    "#..##..#",
    "#......#",
    "###..###",
])) # 0: Crosshair
add_spr(rows_to_bits([
    "########",
    "#......#",
    "#.####.#",
    "#.####.#",
    "#.####.#",
    "#.####.#",
    "#......#",
    "########",
])) # 1: Ghost ship preview cell
add_spr(rows_to_bits([
    "..####..",
    ".#....#.",
    "#......#",
    "#......#",
    "#......#",
    "#......#",
    ".#....#.",
    "..####..",
])) # 2: Last shot ring
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "bs_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "bs_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "bs_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Battleship assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
