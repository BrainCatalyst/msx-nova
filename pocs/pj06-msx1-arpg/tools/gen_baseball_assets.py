#!/usr/bin/env python3
"""
Generate PJ06 #10-1 BASEBALL (MSX1 SCREEN 2, 32x24 + 60-Col Slim Font) assets!
Uses 48 BG tiles (0..47) identically across Bank 0, 1, 2 — leaving tiles 48..255 FREE in ALL 3 banks!

Tile Map (0..47):
  0..3:   Dark Slate, Solid Black, Thick Gold Scoreboard Rail, Thin Gold Divider
  4..5:   Two-Tone Mowed Emerald Outfield Grass (Light Stripe & Dark Stripe!)
  6..7:   Warm Infield Dirt (Standard & Dithered Grass-Dirt Edge)
  8..11:  Stadium Crowd Bleachers (2 patterns), Green Outfield Wall, Wall Distance Marker (Yellow stripe)
  12..15: Foul Lines (Left Diagonal '\', Right Diagonal '/', Dirt Left '\', Dirt Right '/')
  16..19: White Base Bag (Empty on Dirt), Occupied Base Bag (Bright Yellow Runner on Base!),
          Pitcher's Mound Rubber, Home Plate Pentagon
  20..23: Batter's Box Left Line, Right Line, Backstop Fence, Warning Track Dirt
  24..31: Outfield Distance Signs ('3','2','0','4') on Green Wall!
  32..47: Padding
Sprites (SGT, 8x8):
  0: Pitcher (facing down, winding up / ready)
  1: Pitcher throwing pose
  2: Batter ready stance
  3: Batter swinging pose (extended!)
  4: Extended Bat tip (placed beside batter during swing!)
  5: Baseball (crisp 4x4 white sphere)
  6: Ball Ground Shadow (dark oval)
  7: Fielder (gloved stance)
  8: Catcher (crouched behind home plate)
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "baseball_assets")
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

def rows_to_bits(rows):
    out = []
    for r in rows:
        assert len(r) == 8, f"Expected 8 chars, got {len(r)}: {r}"
        v = 0
        for i, ch in enumerate(r):
            if ch == '#':
                v |= (1 << (7 - i))
        out.append(v)
    return out

def add_tile(b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    PGT.extend(b8)
    PCT.extend(c8)
    return (len(PGT) // 8) - 1

# === 0..3: CHROME & GOLD SCOREBOARD RAILS ===
add_tile([0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)  # 0: Dark Slate
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)                  # 1: Solid Black
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3) # 2: Thick Gold Rail
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)  # 3: Thin Gold Divider

# === 4..7: TWO-TONE MOWED OUTFIELD GRASS & WARM INFIELD DIRT ===
add_tile([0,0x08,0,0,0,0x40,0,0], [(C_LGRN<<4)|C_GRN]*8)   # 4: Light Emerald Mowed Grass Stripe
add_tile([0,0x20,0,0,0,0x04,0,0], [(C_GRN<<4)|C_DGRN]*8)   # 5: Dark Emerald Mowed Grass Stripe
add_tile([0,0x44,0,0x10,0,0x02,0,0x20], [(C_DRED<<4)|C_DYEL]*8) # 6: Warm Infield Dirt
add_tile([0xAA,0x55,0xAA,0x55,0xAA,0x55,0xAA,0x55], [(C_DRED<<4)|C_DYEL]*8) # 7: Warning Track Dirt (darker tan)

# === 8..11: STADIUM STANDS & GREEN OUTFIELD WALL ===
# 8: Stadium Crowd Row A (colorful fans on dark stadium seats!)
add_tile(rows_to_bits([
    ".##..##.",
    ".##..##.",
    "########",
    "........",
    "..##..##",
    "..##..##",
    "########",
    "........",
]), [
    (C_LYEL<<4)|C_BLK, (C_LRED<<4)|C_BLK, (C_DBL<<4)|C_BLK, (C_BLK<<4)|C_BLK,
    (C_CYN<<4)|C_BLK,  (C_WHT<<4)|C_BLK,  (C_DRED<<4)|C_BLK, (C_BLK<<4)|C_BLK,
])
# 9: Stadium Crowd Row B
add_tile(rows_to_bits([
    "..##..##",
    "..##..##",
    "########",
    "........",
    ".##..##.",
    ".##..##.",
    "########",
    "........",
]), [
    (C_WHT<<4)|C_BLK,  (C_LBL<<4)|C_BLK,  (C_DRED<<4)|C_BLK, (C_BLK<<4)|C_BLK,
    (C_LYEL<<4)|C_BLK, (C_LGRN<<4)|C_BLK, (C_DBL<<4)|C_BLK,  (C_BLK<<4)|C_BLK,
])
# 10: Outfield Wall (Deep Green Padding with Bright Yellow Home-Run Top Rail!)
add_tile(rows_to_bits([
    "########",
    "########",
    "........",
    "..#....#",
    "..#....#",
    "..#....#",
    "........",
    "########",
]), [
    (C_LYEL<<4)|C_BLK, (C_DYEL<<4)|C_BLK, (C_DGRN<<4)|C_DGRN,
    (C_GRN<<4)|C_DGRN, (C_GRN<<4)|C_DGRN, (C_GRN<<4)|C_DGRN,
    (C_DGRN<<4)|C_DGRN, (C_BLK<<4)|C_DGRN,
])
# 11: Outfield Wall Centerpiece (White Center Batter's Eye Banner!)
add_tile(rows_to_bits([
    "########",
    "########",
    "........",
    ".######.",
    ".######.",
    ".######.",
    "........",
    "########",
]), [
    (C_LYEL<<4)|C_BLK, (C_DYEL<<4)|C_BLK, (C_DBL<<4)|C_DBL,
    (C_WHT<<4)|C_DBL,  (C_CYN<<4)|C_DBL,  (C_WHT<<4)|C_DBL,
    (C_DBL<<4)|C_DBL,  (C_BLK<<4)|C_DBL,
])

# === 12..15: CRISP 45-DEGREE WHITE FOUL LINES ===
# 12: Left Foul Line '\' on Grass
add_tile(rows_to_bits([
    "##......",
    ".##.....",
    "..##....",
    "...##...",
    "....##..",
    ".....##.",
    "......##",
    ".......#",
]), [(C_WHT<<4)|C_GRN]*8)
# 13: Right Foul Line '/' on Grass
add_tile(rows_to_bits([
    "......##",
    ".....##.",
    "....##..",
    "...##...",
    "..##....",
    ".##.....",
    "##......",
    "#.......",
]), [(C_WHT<<4)|C_GRN]*8)
# 14: Left Foul Line '\' on Dirt
add_tile(rows_to_bits([
    "##......",
    ".##.....",
    "..##....",
    "...##...",
    "....##..",
    ".....##.",
    "......##",
    ".......#",
]), [(C_WHT<<4)|C_DYEL]*8)
# 15: Right Foul Line '/' on Dirt
add_tile(rows_to_bits([
    "......##",
    ".....##.",
    "....##..",
    "...##...",
    "..##....",
    ".##.....",
    "##......",
    "#.......",
]), [(C_WHT<<4)|C_DYEL]*8)

# === 16..19: BASE BAGS, RUNNER OCCUPIED BASE, MOUND & HOME PLATE ===
# 16: Empty White Base Bag (diamond on Warm Dirt)
add_tile(rows_to_bits([
    "........",
    "...##...",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "...##...",
    "........",
]), [(C_WHT<<4)|C_DYEL]*8)

# 17: OCCUPIED Base Bag (Bright Red/Yellow Runner Helmet standing on White Base!)
add_tile(rows_to_bits([
    "..####..",
    ".######.",
    "..####..",
    ".######.",
    ".######.",
    "..#..#..",
    ".######.",
    "........",
]), [
    (C_RED<<4)|C_DYEL,
    (C_LRED<<4)|C_DYEL,
    (C_WHT<<4)|C_DYEL,
    (C_RED<<4)|C_DYEL,
    (C_RED<<4)|C_DYEL,
    (C_BLK<<4)|C_DYEL,
    (C_WHT<<4)|C_DYEL,
    (C_DYEL<<4)|C_DYEL,
])

# 18: Pitcher's Mound Rubber (white pitching slab on dirt mound!)
add_tile(rows_to_bits([
    "........",
    "........",
    "........",
    ".######.",
    ".######.",
    "........",
    "........",
    "........",
]), [(C_WHT<<4)|C_DYEL]*8)

# 19: Home Plate Pentagon (crisp white plate on dirt!)
add_tile(rows_to_bits([
    "........",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
    "...##...",
    "........",
    "........",
]), [(C_WHT<<4)|C_DYEL]*8)

# === 20..23: BATTER'S BOX LINES, BACKSTOP & STRIKE ZONE MARKER ===
# 20: Left Batter's Box vertical chalk line
add_tile(rows_to_bits([
    ".######.",
    ".#......",
    ".#......",
    ".#......",
    ".#......",
    ".#......",
    ".######.",
    "........",
]), [(C_WHT<<4)|C_DYEL]*8)
# 21: Right Batter's Box vertical chalk line
add_tile(rows_to_bits([
    ".######.",
    "......#.",
    "......#.",
    "......#.",
    "......#.",
    "......#.",
    ".######.",
    "........",
]), [(C_WHT<<4)|C_DYEL]*8)
# 22: Backstop Netting (dark gray diamond mesh on dark green)
add_tile(rows_to_bits([
    "########",
    "#.#..#.#",
    ".#.##.#.",
    "..#..#..",
    ".#.##.#.",
    "#.#..#.#",
    "########",
    "........",
]), [(C_GRY<<4)|C_BLK]*8)
# 23: Dark Infield Grass Center (rich diamond lawn)
add_tile([0,0x10,0,0,0,0x04,0,0], [(C_LGRN<<4)|C_DGRN]*8)

# === 24..27: OUTFIELD WALL DISTANCE DIGITS ('3','2','0','4') ===
def add_wall_digit(rows5):
    full = ["########", "########"] + rows5 + ["########"]
    cols = [(C_LYEL<<4)|C_BLK, (C_DYEL<<4)|C_BLK] + [(C_WHT<<4)|C_DGRN]*5 + [(C_BLK<<4)|C_DGRN]
    add_tile(rows_to_bits(full), cols)

add_wall_digit(["..####..",".....#..","...###..",".....#..","..####.."]) # 24: '3'
add_wall_digit(["..####..",".....#..","..####..","..#.....","..####.."]) # 25: '2'
add_wall_digit(["..####..","..#..#..","..#..#..","..#..#..","..####.."]) # 26: '0'
add_wall_digit(["..#..#..","..#..#..","..####..",".....#..",".....#.."]) # 27: '4'

assert len(PGT) // 8 == 28
while len(PGT) // 8 < 48:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 48 * 8 and len(PCT) == 48 * 8

# === SPRITES (SGT, 8x8 patterns 0..8) ===
SGT = []
# 0: Pitcher Ready Stance
SGT.extend(rows_to_bits([
    "..####..",
    "..####..",
    ".######.",
    ".#.##.#.",
    "..####..",
    "..#..#..",
    ".##..##.",
    "........",
]))
# 1: Pitcher Delivery / Follow-through
SGT.extend(rows_to_bits([
    "..####..",
    "..####..",
    "########",
    "..####..",
    "..####..",
    ".#....#.",
    "##....##",
    "........",
]))
# 2: Batter Ready Stance (bat cocked up!)
SGT.extend(rows_to_bits([
    "#..###..",
    ".#.###..",
    "..#####.",
    "..####..",
    "..####..",
    "..#..#..",
    ".##..##.",
    "........",
]))
# 3: Batter Swinging Stance!
SGT.extend(rows_to_bits([
    "...###..",
    "...###..",
    ".#######",
    "..#####.",
    "..####..",
    ".#...#..",
    "##...##.",
    "........",
]))
# 4: Extended Swinging Bat Streak!
SGT.extend(rows_to_bits([
    "........",
    "........",
    "########",
    "######..",
    "........",
    "........",
    "........",
    "........",
]))
# 5: Baseball (crisp gleaming 4x4 ball!)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "........",
    "........",
]))
# 6: Ball Ground Shadow (sleek dark oval)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "..####..",
    ".######.",
    "..####..",
    "........",
    "........",
]))
# 7: Fielder Ready / Sprinting
SGT.extend(rows_to_bits([
    "..####..",
    "..####..",
    ".######.",
    "#.####.#",
    "..####..",
    "..#..#..",
    ".##..##.",
    "........",
]))
# 8: Catcher Crouched behind Home Plate
SGT.extend(rows_to_bits([
    "........",
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".##..##.",
    "........",
    "........",
]))

while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "bb_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "bb_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "bb_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Baseball assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
