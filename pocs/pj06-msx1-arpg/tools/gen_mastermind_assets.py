#!/usr/bin/env python3
"""
Generate PJ06 #9-12 MASTERMIND / HIT & BLOW (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses only tiles 0..63 across Bank 0/1/2, leaving tiles 128..255 completely FREE in every bank
for 60-column proportional Slim Font HUD, Secret Vault & Analysis Panels!
  - Tiles 0..15:  Mahogany/Dark-Slate Decoder Board chrome, rails, sockets, HIT(Red ●),
                  BLOW(White ○), Empty Feedback dot, Secret Shutter [?] 2x1 capsule!
  - Tiles 16..27: 6 Vivid 16x8 (2x1) Glossy Code Peg Capsules with embedded digits 1..6:
                  1=RED, 2=BLUE, 3=GREEN, 4=YELLOW, 5=MAGENTA, 6=CYAN (zero color clash!)
  - Tiles 28..39: Row index labels '01'..'10' (compact 8x8) + Palette mini-badges!
  - Tiles 40..51: 6 Large 16x16? Actually 2x2 Secret Vault Capsules? Even cleaner: 2x1 glossy
                  capsules fit BOTH the 10-row Decoder Board AND the Secret Vault cleanly!
  - Sprites (SGT): 16x8 Slot Selector Brackets + Row Active Arrow ▶!
Zero TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "mastermind_assets")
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

# === 0..15: DECODER BOARD CHROME, SOCKETS & FEEDBACK PINS ===
# 0: Dark Slate Backdrop (Black w/ subtle Dark Blue dot)
add_tile([0,0,0,0x10,0,0,0,0], [(C_DBL<<4)|C_BLK]*8)
# 1: Solid Black HUD
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)

# 4..9: Wooden/Gold Decoder Box Borders
BCOL = [(C_DYEL<<4)|C_BLK]*8
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], BCOL) # 4: TL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], BCOL) # 5: H-bar
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], BCOL) # 6: TR
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], BCOL) # 7: V-bar
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], BCOL) # 8: BL
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], BCOL) # 9: BR

# 10..11: Empty Peg Socket (16x8 = 2 tiles: recessed dim gray capsule outline)
add_tile(rows_to_bits([
    "........",
    "..######",
    ".#......",
    ".#..##..",
    ".#..##..",
    ".#......",
    "..######",
    "........",
]), [(C_GRY<<4)|C_BLK]*8) # 10: Empty Socket L
add_tile(rows_to_bits([
    "........",
    "######..",
    "......#.",
    "..##..#.",
    "..##..#.",
    "......#.",
    "######..",
    "........",
]), [(C_GRY<<4)|C_BLK]*8) # 11: Empty Socket R

# 12: Feedback Socket (Empty dot)
add_tile(rows_to_bits([
    "........",
    "........",
    "...##...",
    "..####..",
    "..####..",
    "...##...",
    "........",
    "........",
]), [(C_DBL<<4)|C_BLK]*8)

# 13: HIT Pin (Bright Red solid jewel with White specular glint -> Bright Red + White/Black!)
# Use Bright Red on Black with crisp ring!
add_tile(rows_to_bits([
    "........",
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
    "........",
]), [(C_RED<<4)|C_BLK]*8)

# 14: BLOW Pin (Crisp Bright White hollow ring on Black — unmistakably distinct from solid Red HIT!)
add_tile(rows_to_bits([
    "........",
    "..####..",
    ".##..##.",
    ".#....#.",
    ".#....#.",
    ".##..##.",
    "..####..",
    "........",
]), [(C_WHT<<4)|C_BLK]*8)

# 15: Active Row Indicator '▶' (Bright Yellow on Black)
add_tile(rows_to_bits([
    "........",
    "..#.....",
    "..###...",
    "..#####.",
    "..#####.",
    "..###...",
    "..#.....",
    "........",
]), [(C_LYEL<<4)|C_BLK]*8)

assert len(PGT) // 8 == 16

# === 16..27: 6 VIVID 16x8 (2x1) CODE PEG CAPSULES (With Embedded Crisp Digit '1'..'6'!) ===
# Left tile has rounded capsule cap + subtle gloss; Right tile has bold numeral '1'..'6' inside capsule!
# Wait: putting the digit centered across the 16x8 capsule looks EVEN BETTER!
DIGITS_5 = {
    '1': ["..#..", ".##..", "..#..", "..#..", ".###."],
    '2': [".###.", "...#.", ".###.", ".#...", ".###."],
    '3': [".###.", "...#.", ".###.", "...#.", ".###."],
    '4': [".#.#.", ".#.#.", ".###.", "...#.", "...#."],
    '5': [".###.", ".#...", ".###.", "...#.", ".###."],
    '6': [".###.", ".#...", ".###.", ".#.#.", ".###."],
    '?': [".###.", "...#.", "..##.", ".....", "..#.."],
}

def add_capsule_2x1(digit_ch, fill_col, ink_col):
    """Build 16x8 rounded colored capsule with crisp digit centered at x=5..9!"""
    # Zero TMS9918A color clash:
    #   Scanline 0 & 7: Black bg + fill_col capsule cap? Wait: to keep <=2 colors per 8px sliver,
    #   put Black border ONLY on y=0 and y=7, and on y=1..6 use (ink_col on fill_col) across x=0..15
    #   with x=0 and x=15 in ink_col (or 1px crisp dark edge)!
    #   Wait: if ink_col is White on Red/Blue/DarkGreen/Magenta, then x=0..15 is solid fill_col with
    #   a crisp Black frame at y=0 and y=7! Even cleaner: use fill_col on Black for x=0..3 and x=12..15?
    #   No, 16px = two 8px tiles: Left (x=0..7) and Right (x=8..15)!
    #   Put the glossy jewel cap on Left (x=0..7, fill_col on Black with rounded corners!),
    #   and put the crisp digit on Right (x=8..15, ink_col on fill_col for y=1..6, Black on y=0,7)!
    #   WAIT A SECOND! That gives BOTH a rounded 3D jewel AND a razor-sharp digit with ZERO clash!!
    # Left tile (x=0..7): Rounded capsule left half (fill_col on Black)
    left_rows = [
        "........",
        "..######",
        ".#######",
        ".#######",
        ".#######",
        ".#######",
        "..######",
        "........",
    ]
    add_tile(rows_to_bits(left_rows), [(fill_col << 4) | C_BLK]*8)

    # Right tile (x=8..15): Digit '1'..'6' centered at x=1..5 on solid fill_col (y=1..6), Black on y=0 & y=7!
    d = DIGITS_5[digit_ch]
    right_bits = [0x00]
    right_cols = [(fill_col << 4) | C_BLK]
    # y=1: top of capsule (all fill_col except x=7=ink? No, solid fill_col!)
    right_bits.append(0x00)
    right_cols.append((ink_col << 4) | fill_col)
    for row5 in d:
        # place 5px digit at bits 6..2 (x=1..5)
        v = 0
        for i, ch in enumerate(row5):
            if ch == '#':
                v |= (1 << (6 - i))
        right_bits.append(v)
        right_cols.append((ink_col << 4) | fill_col)
    right_bits.append(0x00)
    right_cols.append((fill_col << 4) | C_BLK)
    add_tile(right_bits, right_cols)

# 6 Classic Vivid Code Colors (tiles 16..27):
#   1 (16,17): Bright Red    (White digit)
#   2 (18,19): Dark Blue     (White digit)
#   3 (20,21): Medium Green  (White digit)
#   4 (22,23): Bright Yellow (Black digit!)
#   5 (24,25): Magenta       (White digit)
#   6 (26,27): Cyan          (Black digit!)
add_capsule_2x1('1', C_RED,  C_WHT) # 16,17
add_capsule_2x1('2', C_DBL,  C_WHT) # 18,19
add_capsule_2x1('3', C_GRN,  C_WHT) # 20,21
add_capsule_2x1('4', C_LYEL, C_BLK) # 22,23
add_capsule_2x1('5', C_MAG,  C_WHT) # 24,25
add_capsule_2x1('6', C_CYN,  C_BLK) # 26,27

# 28,29: Hidden Secret Vault Capsule '[?]' (Dark Gray steel w/ Bright Yellow '?'!)
add_capsule_2x1('?', C_GRY,  C_BLK) # 28,29
assert len(PGT) // 8 == 30

# === 30..39: COMPACT ROW NUMBERS '01'..'10' (in Cyan on Black) ===
ROW_NUMS = [
    ["..#..##.", ".##.#..#", "..#.#..#", "..#.#..#", ".###.##."], # dummy
]
# Actually crisp 1-digit '1'..'9' + compact '10'!
NUM_ART = [
    ["...#....","..##....","...#....","...#....","..###..."], # 1
    ["..###...",".#...#..","...##...","..#.....",".#####.."], # 2
    [".####...",".....#..","..###...",".....#..",".####..."], # 3
    [".#..#...",".#..#...",".#####..","....#...","....#..."], # 4
    [".#####..",".#......",".####...",".....#..",".####..."], # 5
    ["..###...",".#......",".####...",".#...#..","..###..."], # 6
    [".#####..","....#...","...#....","..#.....","..#....."], # 7
    ["..###...",".#...#..","..###...",".#...#..","..###..."], # 8
    ["..###...",".#...#..","..####..",".....#..","..###..."], # 9
    [".#..##..","##.#..#.",".#.#..#.",".#.#..#.",".#..##.."], # 10!
]
for art in NUM_ART:
    b8 = [0, 0] + rows_to_bits(art) + [0]
    add_tile(b8, [(C_CYN<<4)|C_BLK]*8)

assert len(PGT) // 8 == 40
while len(PGT) // 8 < 64:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 64 * 8 and len(PCT) == 64 * 8

# Sprites (SGT):
#   0: Left Bracket  '[' (8x8) for 16x8 active peg slot!
#   1: Right Bracket ']' (8x8)
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits([
    "########",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "#.......",
    "########",
])) # 0: Left frame
add_spr(rows_to_bits([
    "########",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    ".......#",
    "########",
])) # 1: Right frame
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "mm_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "mm_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "mm_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Mastermind assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
