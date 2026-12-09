#!/usr/bin/env python3
"""
Generate PJ06 #9-9 CLASSIC CARD SUITE (3-in-1: Klondike Solitaire, Video Poker, Blackjack)
Full-Screen 32x24 (256x192) MSX1 SCREEN 2 unified 256-tile asset bank!
  - Tiles 0..12:   Black Card Top-Row Ranks A,2..10,J,Q,K (y=0 crisp Black border, y=1..7 Black on White)
  - Tiles 13..25:  Red Card Top-Row Ranks A,2..10,J,Q,K (y=0 crisp Black border, y=1..7 Red on White)
  - Tiles 26..29:  Card Top-Row 8x8 Suits: ♠(26), ♥(27), ♦(28), ♣(29)
  - Tiles 30..45:  Large 16x16 Center Suit Emblems (2x2 each): ♠(30..33), ♥(34..37), ♦(38..41), ♣(42..45)
  - Tiles 46..61:  Card Body, Royal-Blue Crosshatch Card Back, Empty Slot outlines, Casino Felt & Gold Rails
  - Tiles 62..65:  Ghost Foundation Suit Icons on Green Felt: ♠(62), ♥(63), ♦(64), ♣(65)
  - Tiles 66..115: Punctuation + Crisp 8x8 Arcade Font ('0'-'9' Yellow = 78..87, 'A'-'Z' White = 88..113)
Zero TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "cards_assets")
os.makedirs(OUT_DIR, exist_ok=True)

C_BLK  = 0x01
C_GRN  = 0x02
C_LGRN = 0x03
C_DBL  = 0x04
C_LBL  = 0x05
C_DRED = 0x06
C_CYN  = 0x07
C_RED  = 0x08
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
        assert len(r) == 8, f"Expected 8 chars, got {len(r)}: {r}"
        v = 0
        for i, ch in enumerate(r):
            if ch == '#':
                v |= (1 << (7 - i))
        out.append(v)
    return out

# 13 Card Ranks (7px x 6px art placed on rows 1..6, row 0 = solid black card top border, row 7 = white)
RANK_ART = [
    # A (0)
    ["..###...", ".#...#..", ".#####..", ".#...#..", ".#...#..", "........"],
    # 2 (1)
    [".####...", "....#...", "..###...", ".#......", ".#####..", "........"],
    # 3 (2)
    [".####...", "....#...", "..###...", "....#...", ".####...", "........"],
    # 4 (3)
    [".#..#...", ".#..#...", ".#####..", "....#...", "....#...", "........"],
    # 5 (4)
    [".#####..", ".#......", ".####...", "....#...", ".####...", "........"],
    # 6 (5)
    ["..###...", ".#......", ".####...", ".#...#..", "..###...", "........"],
    # 7 (6)
    [".#####..", "....#...", "...#....", "..#.....", "..#.....", "........"],
    # 8 (7)
    ["..###...", ".#...#..", "..###...", ".#...#..", "..###...", "........"],
    # 9 (8)
    ["..###...", ".#...#..", "..####..", "....#...", "..###...", "........"],
    # 10 (9) — crisp compact "10" inside 7 pixels!
    [".#..##..", "##.#..#.", ".#.#..#.", ".#.#..#.", ".#..##..", "........"],
    # J (10)
    ["..####..", "....#...", "....#...", ".#..#...", "..##....", "........"],
    # Q (11)
    ["..###...", ".#...#..", ".#.#.#..", ".#..#...", "..##.#..", "........"],
    # K (12)
    [".#...#..", ".#..#...", ".###....", ".#..#...", ".#...#..", "........"],
]

def add_rank_tile(idx, fg):
    b8 = [0xFF] + rows_to_bits(RANK_ART[idx]) + [0x00]
    c8 = [(C_BLK << 4) | C_DGRN] + [(fg << 4) | C_WHT]*7
    return add_tile(b8, c8)

# 0..12: Black Ranks (A..K)
for i in range(13):
    add_rank_tile(i, C_BLK)
# 13..25: Red Ranks (A..K)
for i in range(13):
    add_rank_tile(i, C_RED)
assert len(PGT) // 8 == 26

# 26..29: Top-Row 8x8 Suits (y=0 Black border, y=1..6 Suit pip on White!)
SUIT_8 = [
    # 0: Spade ♠ (Black)
    (["...#....", "..###...", ".#####..", ".#####..", "...#....", "..###..."], C_BLK),
    # 1: Heart ♥ (Red)
    ([".##.##..", "#######.", "#######.", ".#####..", "..###...", "...#...."], C_RED),
    # 2: Diamond ♦ (Red)
    (["...#....", "..###...", ".#####..", ".#####..", "..###...", "...#...."], C_RED),
    # 3: Club ♣ (Black)
    (["..###...", "..###...", "#######.", "#######.", "...#....", "..###..."], C_BLK),
]
for art, col in SUIT_8:
    b8 = [0xFF] + rows_to_bits(art) + [0x00]
    c8 = [(C_BLK << 4) | C_DGRN] + [(col << 4) | C_WHT]*7
    add_tile(b8, c8)
assert len(PGT) // 8 == 30

# 30..45: Large 16x16 Center Suit Emblems (2x2 tiles each on Pure White!)
SUIT_16 = [
    # Spade ♠ (Black)
    ([
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "...##########...",
        "..############..",
        ".##############.",
        ".##############.",
        ".##############.",
        ".######..######.",
        "..####.##.####..",
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "................",
    ], C_BLK),
    # Heart ♥ (Red)
    ([
        "................",
        "..####....####..",
        ".######..######.",
        "################",
        "################",
        "################",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "......####......",
        ".......##.......",
        "................",
        "................",
    ], C_RED),
    # Diamond ♦ (Red)
    ([
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "...##########...",
        "..############..",
        ".##############.",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "......####......",
        ".......##.......",
        "................",
    ], C_RED),
    # Club ♣ (Black)
    ([
        ".....######.....",
        "....########....",
        "....########....",
        ".....######.....",
        "..###..##..###..",
        ".##############.",
        "################",
        "################",
        "################",
        ".#####.##.#####.",
        "..###..##..###..",
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "................",
    ], C_BLK),
]

for art, col in SUIT_16:
    for qy in (0, 8):
        for qx in (0, 8):
            b8 = []
            for ly in range(8):
                v = 0
                for lx in range(8):
                    if art[qy + ly][qx + lx] == '#':
                        v |= (1 << (7 - lx))
                b8.append(v)
            add_tile(b8, [(col << 4) | C_WHT]*8)
assert len(PGT) // 8 == 46

# 46..61: Card Structure, Royal-Blue Card Back, Empty Slot, Casino Felt, Gold Rails (16 tiles)
# 46: White card top blank (y=0 Black top border, y=1..7 White)
add_tile([0xFF,0,0,0,0,0,0,0], [(C_BLK<<4)|C_DGRN] + [(C_BLK<<4)|C_WHT]*7)
# 47: Pure White card interior
add_tile([0]*8, [(C_BLK<<4)|C_WHT]*8)
# 48: White card bottom edge (y=0..5 White, y=6 Black border, y=7 Felt shadow!)
add_tile([0,0,0,0,0,0,0xFF,0xFF], [(C_BLK<<4)|C_WHT]*6 + [(C_BLK<<4)|C_DGRN]*2)
# 49: White card left edge (1px gray inner shadow)
add_tile([0x80]*8, [(C_GRY<<4)|C_WHT]*8)
# 50: White card right edge (1px black outer edge!)
add_tile([0x01]*8, [(C_BLK<<4)|C_WHT]*8)
# 51: Card Back TOP (y=0 Black, y=1 White rim, y=2..7 Royal Blue lattice!)
add_tile([0xFF,0x00,0x55,0xAA,0x55,0xAA,0x55,0xAA],
         [(C_BLK<<4)|C_DGRN, (C_WHT<<4)|C_WHT] + [(C_LBL<<4)|C_DBL]*6)
# 52: Card Back MID (Royal Blue diamond lattice!)
add_tile([0x55,0xAA,0x55,0xAA,0x55,0xAA,0x55,0xAA], [(C_LBL<<4)|C_DBL]*8)
# 53: Card Back BOT (y=0..4 lattice, y=5 White rim, y=6 Black border, y=7 shadow)
add_tile([0x55,0xAA,0x55,0xAA,0x55,0x00,0xFF,0xFF],
         [(C_LBL<<4)|C_DBL]*5 + [(C_WHT<<4)|C_WHT] + [(C_BLK<<4)|C_DGRN]*2)
# 54: Empty Slot TOP (Green dashed outline on Dark Green felt)
add_tile([0xAA,0,0,0,0,0,0,0], [(C_LGRN<<4)|C_DGRN]*8)
# 55: Empty Slot MID (subtle darker green)
add_tile([0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00], [(C_GRN<<4)|C_DGRN]*8)
# 56: Empty Slot BOT (Green dashed bottom outline)
add_tile([0,0,0,0,0,0,0xAA,0], [(C_LGRN<<4)|C_DGRN]*8)
# 57: Casino Dark-Green Felt Mat (subtle dot weave)
add_tile([0,0,0,0x10,0,0,0,0], [(C_GRN<<4)|C_DGRN]*8)
# 58: Black HUD blank
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 59: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0],
         [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_DGRN<<4)|C_DGRN]*3)
# 60: Bottom Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0],
         [(C_DGRN<<4)|C_DGRN]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 61: Bright Yellow solid highlight bar (for HOLD / WIN banners)
add_tile([0,0xFF,0xFF,0xFF,0xFF,0xFF,0xFF,0], [(C_LYEL<<4)|C_DGRN]*8)
assert len(PGT) // 8 == 62

# 62..65: Ghost Foundation Suit Icons on Green Felt (Light Green / Red on Dark Green)
for idx, (art, col) in enumerate(SUIT_8):
    gcol = C_LGRN if col == C_BLK else C_DRED
    b8 = [0x00] + rows_to_bits(art) + [0x00]
    add_tile(b8, [(gcol << 4) | C_DGRN]*8)
assert len(PGT) // 8 == 66

# 66..77: Punctuation (12 tiles) on Black HUD
def add_char_tile(rows6, fg, bg=C_BLK):
    b8 = [0]
    for r in rows6:
        v = 0
        for i, ch in enumerate(r):
            if ch == '#': v |= (1 << (6 - i))
        b8.append(v)
    b8.append(0)
    add_tile(b8, [(fg << 4) | bg]*8)

add_char_tile(["     ","  #  ","     ","     ","  #  ","     "], C_CYN)  # 66: ':'
add_char_tile(["     ","     ","#####","     ","     ","     "], C_GRY)  # 67: '-'
add_char_tile(["    #","   # ","  #  "," #   ","#    ","     "], C_GRY)  # 68: '/'
add_char_tile(["  #  ","  #  ","  #  ","  #  ","     ","  #  "], C_LYEL) # 69: '!'
add_char_tile(["  #  "," ####","# #  "," ### ","  # #","#### "], C_LGRN) # 70: '$'
add_char_tile(["     ","  #  ","#####","  #  ","     ","     "], C_LGRN) # 71: '+'
add_char_tile([" ### "," #   "," #   "," #   "," #   "," ### "], C_CYN)  # 72: '['
add_char_tile([" ### ","   # ","   # ","   # ","   # "," ### "], C_CYN)  # 73: ']'
add_char_tile(["   # ","  #  "," #   ","  #  ","   # ","     "], C_CYN)  # 74: '<'
add_char_tile([" #   ","  #  ","   # ","  #  "," #   ","     "], C_CYN)  # 75: '>'
add_char_tile(["     ","     ","     ","     "," ##  "," ##  "], C_WHT)  # 76: '.'
add_char_tile(["  #  ","# # #"," ### ","# # #","  #  ","     "], C_LYEL) # 77: '*'
assert len(PGT) // 8 == 78

# 78..87: Yellow Digits '0'-'9', 88..113: White Letters 'A'-'Z'
FONT_6 = {
    '0': [" ### ","#   #","#  ##","# # #","##  #"," ### "],
    '1': ["  #  "," ##  ","  #  ","  #  ","  #  "," ### "],
    '2': [" ### ","#   #","   # ","  #  "," #   ","#####"],
    '3': ["#### ","    #"," ### ","    #","#   #"," ### "],
    '4': ["#  # ","#  # ","#####","   # ","   # ","   # "],
    '5': ["#####","#    ","#### ","    #","#   #"," ### "],
    '6': [" ### ","#    ","#### ","#   #","#   #"," ### "],
    '7': ["#####","    #","   # ","  #  "," #   "," #   "],
    '8': [" ### ","#   #"," ### ","#   #","#   #"," ### "],
    '9': [" ### ","#   #"," ####","    #","   # "," ### "],
    'A': [" ### ","#   #","#####","#   #","#   #","#   #"],
    'B': ["#### ","#   #","#### ","#   #","#   #","#### "],
    'C': [" ####","#    ","#    ","#    ","#    "," ####"],
    'D': ["#### ","#   #","#   #","#   #","#   #","#### "],
    'E': ["#####","#    ","#### ","#    ","#    ","#####"],
    'F': ["#####","#    ","#### ","#    ","#    ","#    "],
    'G': [" ####","#    ","#  ##","#   #","#   #"," ####"],
    'H': ["#   #","#   #","#####","#   #","#   #","#   #"],
    'I': [" ### ","  #  ","  #  ","  #  ","  #  "," ### "],
    'J': ["  ###","   # ","   # ","   # ","#  # "," ##  "],
    'K': ["#   #","#  # ","###  ","#  # ","#   #","#   #"],
    'L': ["#    ","#    ","#    ","#    ","#    ","#####"],
    'M': ["#   #","## ##","# # #","#   #","#   #","#   #"],
    'N': ["#   #","##  #","# # #","#  ##","#   #","#   #"],
    'O': [" ### ","#   #","#   #","#   #","#   #"," ### "],
    'P': ["#### ","#   #","#### ","#    ","#    ","#    "],
    'Q': [" ### ","#   #","#   #","# # #","#  # "," ## #"],
    'R': ["#### ","#   #","#### ","#  # ","#   #","#   #"],
    'S': [" ####","#    "," ### ","    #","#   #","#### "],
    'T': ["#####","  #  ","  #  ","  #  ","  #  ","  #  "],
    'U': ["#   #","#   #","#   #","#   #","#   #"," ### "],
    'V': ["#   #","#   #","#   #","#   #"," # # ","  #  "],
    'W': ["#   #","#   #","#   #","# # #","## ##","#   #"],
    'X': ["#   #"," # # ","  #  "," # # ","#   #","#   #"],
    'Y': ["#   #"," # # ","  #  ","  #  ","  #  ","  #  "],
    'Z': ["#####","   # ","  #  "," #   ","#    ","#####"],
}

for d in "0123456789":
    add_char_tile(FONT_6[d], C_LYEL)   # 78..87
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    add_char_tile(FONT_6[ch], C_WHT)   # 88..113

# 114..117: Green-background Yellow letters 'H','O','L','D' for Poker HOLD badges on felt!
for ch in "HOLD":
    add_char_tile(FONT_6[ch], C_LYEL, C_DGRN) # 114..117

while len(PGT) // 8 < 256:
    add_tile([0]*8, [(C_WHT << 4) | C_BLK]*8)

assert len(PGT) // 8 == 256 and len(PGT) == 2048 and len(PCT) == 2048

# Sprites:
#   0..3: 8x8 corners for cursor/selection box
#   4:    Downward pointer ▼ (Bright Yellow)
#   5:    Upward pointer ▲ (Cyan)
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr([0xFC, 0xFC, 0xC0, 0xC0, 0xC0, 0xC0, 0x00, 0x00]) # 0: TL
add_spr([0x3F, 0x3F, 0x03, 0x03, 0x03, 0x03, 0x00, 0x00]) # 1: TR
add_spr([0x00, 0x00, 0xC0, 0xC0, 0xC0, 0xC0, 0xFC, 0xFC]) # 2: BL
add_spr([0x00, 0x00, 0x03, 0x03, 0x03, 0x03, 0x3F, 0x3F]) # 3: BR
add_spr([0xFF, 0xFF, 0x7E, 0x3C, 0x18, 0x00, 0x00, 0x00]) # 4: ▼
add_spr([0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0x00, 0x00, 0x00]) # 5: ▲
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "cards_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "cards_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "cards_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated 3-in-1 Playing Cards assets: {len(PGT)//8} BG tiles, {len(SGT)}B SGT")
