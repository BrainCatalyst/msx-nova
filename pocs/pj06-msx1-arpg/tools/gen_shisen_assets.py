#!/usr/bin/env python3
"""
Generate PJ06 #9-7 SHISEN-SHO & SHANGHAI Full-Screen 32x24 (256x192) MSX1 SCREEN 2 assets!
All 3 banks (Bank 0, Bank 1, Bank 2) share ONE unified 256-tile set (2048B PGT + 2048B PCT):
  - Tiles 0..95:    24 iconic 16x16 (2x2 tiles) Mahjong tiles — Bright Ivory White (0x0F, Free/Playable)
      Manzu (6):  1M, 2M, 3M, 5M, 7M, 9M (Two-tone Black numeral + Red 萬 per-scanline!)
      Pinzu (6):  1P, 2P, 3P, 5P, 7P, 9P (Blue + Red + Green circles!)
      Souzu (5):  1S (Bird!), 2S, 3S, 5S, 8S (Green + Red bamboo!)
      Honors (7): East(東), South(南), West(西), North(北), White(白), Green(發), Red(中)
  - Tiles 96..191:  Same 24 Mahjong tiles — Shaded Cool Gray (0x0E, Blocked / Lower-layer in Shanghai)
  - Tiles 192..207: Lush Dark-Green felt mat, Yellow Shisen-sho path connectors (─ │ ┌ ┐ └ ┘ ★),
                    Black HUD backdrop, Cyan/Gold divider bar!
  - Tiles 208..255: Crisp 8x8 Arcade Font ('0'-'9', 'A'-'Z', ':', '-', '/', '*', '!', ' ') for
                    Full-Screen Row 0 Top Status Bar & Row 23 Bottom Control Bar!
Zero TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "shisen_assets")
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

def build_mj_tile(art_rows, row_fgs, face_col, rim_col):
    assert len(art_rows) == 12 and len(row_fgs) == 12
    px = [[0]*16 for _ in range(16)]
    fg_y = [C_BLK]*16
    bg_y = [face_col]*16

    # y=0: crisp 1px dark top border
    for x in range(16): px[0][x] = 1
    fg_y[0] = C_BLK
    bg_y[0] = face_col

    # y=1..12: 13x12 Mahjong face art at x=1..13 + 1px right separator at x=15
    for i in range(12):
        y = 1 + i
        fg_y[y] = row_fgs[i]
        bg_y[y] = face_col
        row_s = art_rows[i]
        assert len(row_s) == 13, f"Row {i} len={len(row_s)}"
        for j, ch in enumerate(row_s):
            if ch == '#':
                px[y][1 + j] = 1
        px[y][15] = 1

    # y=13: bottom face highlight + black right shadow
    px[13][15] = 1
    fg_y[13] = C_BLK
    bg_y[13] = face_col

    # y=14: 3D Mahjong bamboo back bevel
    for x in range(1, 15): px[14][x] = 1
    fg_y[14] = rim_col
    bg_y[14] = C_BLK

    # y=15: crisp Black drop shadow
    for x in range(16): px[15][x] = 1
    fg_y[15] = C_BLK
    bg_y[15] = C_DGRN

    ids = []
    for qy in (0, 8):
        for qx in (0, 8):
            b8, c8 = [], []
            for ly in range(8):
                y = qy + ly
                v = 0
                for lx in range(8):
                    if px[y][qx + lx]:
                        v |= (1 << (7 - lx))
                b8.append(v)
                c8.append((fg_y[y] << 4) | bg_y[y])
            ids.append(add_tile(b8, c8))
    return ids

# ============================================================================
# 24 ICONIC MAHJONG TILE ARTWORKS (13 wide x 12 tall)
# ============================================================================
MAN_BOTTOM = [
    "..#########..",
    "....#...#....",
    "..#########..",
    "..#...#...#..",
    "..#########..",
    "..#.#.#.#.#..",
]

MJ_SPECS = [
    # 0: 1M (一萬)
    ([
        ".............",
        ".............",
        "..#########..",
        "..#########..",
        ".............",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 1: 2M (二萬)
    ([
        ".............",
        "...#######...",
        ".............",
        ".............",
        "..#########..",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 2: 3M (三萬)
    ([
        "..#########..",
        ".............",
        "...#######...",
        ".............",
        "..#########..",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 3: 5M (五萬)
    ([
        "..#########..",
        ".....#.......",
        "...#######...",
        "....#....#...",
        "..#########..",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 4: 7M (七萬)
    ([
        ".....#.......",
        ".....#..###..",
        "..######.....",
        ".....#....#..",
        ".....######..",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 5: 9M (九萬)
    ([
        ".....#.......",
        "..#######....",
        "....#...#....",
        "...#....#..#.",
        "..#......###.",
        ".............",
    ] + MAN_BOTTOM, [C_BLK]*6 + [C_DRED]*6),

    # 6: 1P (一筒)
    ([
        "....#####....",
        "..##.....##..",
        ".#..#####..#.",
        ".#.#.....#.#.",
        "#.#..###..#.#",
        "#.#.#.#.#.#.#",
        "#.#.#.#.#.#.#",
        "#.#..###..#.#",
        ".#.#.....#.#.",
        ".#..#####..#.",
        "..##.....##..",
        "....#####....",
    ], [C_DBL,C_DBL,C_DBL,C_DRED,C_DRED,C_DRED,C_DRED,C_DRED,C_DRED,C_DBL,C_DBL,C_DBL]),

    # 7: 2P (二筒)
    ([
        "....#####....",
        "...#..#..#...",
        "...#.###.#...",
        "...#..#..#...",
        "....#####....",
        ".............",
        ".............",
        "....#####....",
        "...#..#..#...",
        "...#.###.#...",
        "...#..#..#...",
        "....#####....",
    ], [C_DBL]*6 + [C_DGRN]*6),

    # 8: 3P (三筒)
    ([
        ".###.........",
        "#.#.#........",
        ".###.........",
        ".............",
        ".....###.....",
        "....#.#.#....",
        "....#.#.#....",
        ".....###.....",
        ".............",
        ".........###.",
        "........#.#.#",
        ".........###.",
    ], [C_DBL]*4 + [C_DRED]*4 + [C_DGRN]*4),

    # 9: 5P (五筒)
    ([
        ".###.....###.",
        "#.#.#...#.#.#",
        ".###.....###.",
        ".............",
        ".....###.....",
        "....#.#.#....",
        "....#.#.#....",
        ".....###.....",
        ".............",
        ".###.....###.",
        "#.#.#...#.#.#",
        ".###.....###.",
    ], [C_DBL]*4 + [C_DRED]*4 + [C_DBL]*4),

    # 10: 7P (七筒 — 3 diagonal green + 4 bottom red!)
    ([
        ".###.........",
        ".#.#..###....",
        ".###..#.#.###",
        "......###.#.#",
        "..........###",
        ".............",
        "..###...###..",
        "..#.#...#.#..",
        "..###...###..",
        "..###...###..",
        "..#.#...#.#..",
        "..###...###..",
    ], [C_DGRN]*6 + [C_DRED]*6),

    # 11: 9P (九筒 — 3x3 circles: Blue / Red / Green!)
    ([
        ".###.###.###.",
        ".#.#.#.#.#.#.",
        ".###.###.###.",
        ".............",
        ".###.###.###.",
        ".#.#.#.#.#.#.",
        ".###.###.###.",
        ".............",
        ".###.###.###.",
        ".#.#.#.#.#.#.",
        ".###.###.###.",
        ".............",
    ], [C_DBL]*4 + [C_DRED]*4 + [C_DGRN]*4),

    # 12: 1S (一索 — Bird / Peacock!)
    ([
        ".....###.....",
        "....##.##....",
        "...####......",
        "....#####....",
        "..#########..",
        ".###.###.###.",
        "..##.###.##..",
        "....#####....",
        "...##.#.##...",
        "..##..#..##..",
        ".##..###..##.",
        ".............",
    ], [C_DRED,C_DRED,C_DGRN,C_DGRN,C_DGRN,C_DGRN,C_DGRN,C_DRED,C_DGRN,C_DGRN,C_DGRN,C_DGRN]),

    # 13: 2S (二索)
    ([
        ".....###.....",
        "......#......",
        ".....###.....",
        "......#......",
        ".....###.....",
        ".............",
        ".............",
        ".....###.....",
        "......#......",
        ".....###.....",
        "......#......",
        ".....###.....",
    ], [C_DGRN]*12),

    # 14: 3S (三索)
    ([
        ".....###.....",
        "......#......",
        ".....###.....",
        "......#......",
        ".....###.....",
        ".............",
        "..###...###..",
        "...#.....#...",
        "..###...###..",
        "...#.....#...",
        "..###...###..",
        ".............",
    ], [C_DGRN]*12),

    # 15: 5S (五索)
    ([
        ".###.....###.",
        "..#.......#..",
        ".###.....###.",
        "..#..###..#..",
        "......#......",
        ".....###.....",
        "......#......",
        "..#..###..#..",
        ".###.....###.",
        "..#.......#..",
        ".###.....###.",
        ".............",
    ], [C_DGRN,C_DGRN,C_DGRN,C_DGRN,C_DRED,C_DRED,C_DRED,C_DGRN,C_DGRN,C_DGRN,C_DGRN,C_DGRN]),

    # 16: 8S (八索 — iconic M/W bamboo symmetry!)
    ([
        ".##..###..##.",
        ".#....#....#.",
        ".##..###..##.",
        "..##..#..##..",
        "...##...##...",
        "....##.##....",
        "...##...##...",
        "..##..#..##..",
        ".##..###..##.",
        ".#....#....#.",
        ".##..###..##.",
        ".............",
    ], [C_DGRN]*12),

    # 17: 東 (East)
    ([
        "......#......",
        "..#########..",
        "......#......",
        "..#########..",
        "..#...#...#..",
        "..#########..",
        "..#...#...#..",
        "..#########..",
        "....#.#.#....",
        "...#..#..#...",
        ".##...#...##.",
        ".............",
    ], [C_BLK]*12),

    # 18: 南 (South)
    ([
        "......#......",
        ".###########.",
        "......#......",
        "..#########..",
        "..#.#...#.#..",
        "..#.#####.#..",
        "..#...#...#..",
        "..#.#####.#..",
        "..#...#...#..",
        "..#...#...#..",
        "..#...#..##..",
        ".............",
    ], [C_BLK]*12),

    # 19: 西 (West)
    ([
        ".............",
        ".###########.",
        "....#...#....",
        "..#########..",
        "..#.#...#.#..",
        "..#.#...#.#..",
        "..##.....##..",
        "..#.......#..",
        "..#.......#..",
        "..#########..",
        ".............",
        ".............",
    ], [C_BLK]*12),

    # 20: 北 (North)
    ([
        "....#...#....",
        "....#...#....",
        "....#...#..#.",
        ".####...###..",
        "....#...#....",
        "....#...#....",
        "....#...#....",
        "...##...#....",
        ".##.#...#..#.",
        "....#...###..",
        "....#........",
        ".............",
    ], [C_BLK]*12),

    # 21: 白 (White Dragon)
    ([
        ".###########.",
        ".#.........#.",
        ".#.#######.#.",
        ".#.#.....#.#.",
        ".#.#.....#.#.",
        ".#.#.....#.#.",
        ".#.#.....#.#.",
        ".#.#.....#.#.",
        ".#.#.....#.#.",
        ".#.#######.#.",
        ".#.........#.",
        ".###########.",
    ], [C_DBL]*12),

    # 22: 發 (Green Dragon)
    ([
        "..###...###..",
        "...#.#.#.#...",
        "..#...#...#..",
        ".#..#####..#.",
        "....#...#....",
        "..#########..",
        "....#...#....",
        "..#########..",
        "....#...#....",
        "...#....#..#.",
        "..#......###.",
        ".............",
    ], [C_DGRN]*12),

    # 23: 中 (Red Dragon)
    ([
        "......#......",
        "......#......",
        ".###########.",
        ".#....#....#.",
        ".#....#....#.",
        ".#....#....#.",
        ".###########.",
        "......#......",
        "......#......",
        "......#......",
        "......#......",
        ".............",
    ], [C_DRED]*12),
]

assert len(MJ_SPECS) == 24

# Tiles 0..95: Bright Ivory White (Free / Playable) w/ Green bamboo bevel!
for art, fgs in MJ_SPECS:
    build_mj_tile(art, fgs, C_WHT, C_DGRN)

# Tiles 96..191: Shaded Cool Gray (Blocked / Lower-layer in Shanghai) w/ Dark-Blue bevel!
for art, fgs in MJ_SPECS:
    build_mj_tile(art, fgs, C_GRY, C_DBL)

assert len(PGT) // 8 == 192

# ============================================================================
# TILES 192..207: MAT, SHISEN YELLOW PATH CONNECTORS, HUD CHROME (16 tiles)
#   192: Dark-Green Mahjong felt mat
#   193: Black HUD blank space
#   194: Horizontal gold rail (top of table / row 1)
#   195: Bottom gold rail (row 22)
#   196: Shisen Path — Horizontal '─' (Bright Yellow on Dark Green)
#   197: Shisen Path — Vertical   '│'
#   198: Shisen Path — Corner TL  '┌'
#   199: Shisen Path — Corner TR  '┐'
#   200: Shisen Path — Corner BL  '└'
#   201: Shisen Path — Corner BR  '┘'
#   202: Shisen Path — Match Flash Star '★'
#   203..207: Reserved / Special HUD icons (':' '-' '/' '!' '*')
# ============================================================================
# 192: Dark-Green Mahjong felt mat (subtle weave)
add_tile([0x00, 0x00, 0x00, 0x10, 0x00, 0x00, 0x00, 0x00], [(C_GRN << 4) | C_DGRN]*8)
# 193: Black HUD blank
add_tile([0]*8, [(C_WHT << 4) | C_BLK]*8)
# 194: Top wood rail (top 3px Black, mid 2px DYEL, bot 3px DGRN mat!)
add_tile([0,0,0, 0xFF,0xFF, 0,0,0],
         [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_DGRN<<4)|C_DGRN]*3)
# 195: Bottom wood rail (top 3px DGRN mat, mid 2px DYEL, bot 3px Black!)
add_tile([0,0,0, 0xFF,0xFF, 0,0,0],
         [(C_DGRN<<4)|C_DGRN]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)

PCOL = [(C_LYEL << 4) | C_DGRN]*8
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], PCOL) # 196: ─
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], PCOL) # 197: │
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], PCOL) # 198: ┌
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], PCOL) # 199: ┐
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], PCOL) # 200: └
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], PCOL) # 201: ┘
add_tile([0x18,0x3C,0x7E,0xFF,0xFF,0x7E,0x3C,0x18], PCOL) # 202: ★

# 203..207: Punctuation tiles (Cyan/White on Black)
def add_char_tile(rows6, fg):
    b8 = [0]
    for r in rows6:
        v = 0
        for i, ch in enumerate(r):
            if ch == '#': v |= (1 << (6 - i))
        b8.append(v)
    b8.append(0)
    add_tile(b8, [(fg << 4) | C_BLK]*8)

add_char_tile(["     ","  #  ","     ","     ","  #  ","     "], C_CYN)  # 203: ':'
add_char_tile(["     ","     ","#####","     ","     ","     "], C_GRY)  # 204: '-'
add_char_tile(["    #","   # ","  #  "," #   ","#    ","     "], C_GRY)  # 205: '/'
add_char_tile(["  #  ","  #  ","  #  ","  #  ","     ","  #  "], C_LYEL) # 206: '!'
add_char_tile(["  #  ","# # #"," ### ","# # #","  #  ","     "], C_LYEL) # 207: '*'

assert len(PGT) // 8 == 208

# ============================================================================
# TILES 208..243: CRISP 8x8 ARCADE FONT ('0'-'9' = 208..217, 'A'-'Z' = 218..243)
# Plus 244..255: Yellow-tinted digits '0'-'9' (244..253) for bright HUD numbers + '[' ']'
# ============================================================================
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
    add_char_tile(FONT_6[d], C_LYEL)   # 208..217: Bright Yellow digits!
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    add_char_tile(FONT_6[ch], C_WHT)   # 218..243: Crisp White letters!

# 244..253: Cyan-tinted letters/digits or punctuation '[' ']' + Layer-tag 'L1'..'L4'
add_char_tile([" ### "," #   "," #   "," #   "," #   "," ### "], C_CYN) # 244: '['
add_char_tile([" ### ","   # ","   # ","   # ","   # "," ### "], C_CYN) # 245: ']'
# Pad 246..255 cleanly to 256 tiles (2048B)
while len(PGT) // 8 < 256:
    add_tile([0]*8, [(C_WHT << 4) | C_BLK]*8)

assert len(PGT) // 8 == 256 and len(PGT) == 2048 and len(PCT) == 2048

# ============================================================================
# SPRITES (8x8):
#   0..3: 16x16 Cursor corners (Cyan/White pulse)
#   4..7: 16x16 Selected/Hint square corners (Red/Yellow!)
#   8:    Shanghai Summit Layer-3/4 Crown Pip (Gold 3x3 top-right pip!)
# ============================================================================
SGT = []
def add_spr(b8):
    SGT.extend(b8)

add_spr([0xFC, 0xFC, 0xC0, 0xC0, 0xC0, 0xC0, 0x00, 0x00]) # 0: TL cursor
add_spr([0x3F, 0x3F, 0x03, 0x03, 0x03, 0x03, 0x00, 0x00]) # 1: TR cursor
add_spr([0x00, 0x00, 0xC0, 0xC0, 0xC0, 0xC0, 0xFC, 0xFC]) # 2: BL cursor
add_spr([0x00, 0x00, 0x03, 0x03, 0x03, 0x03, 0x3F, 0x3F]) # 3: BR cursor
add_spr([0xF0, 0xF0, 0xC0, 0xC0, 0x00, 0x00, 0x00, 0x00]) # 4: Selected TL bracket
add_spr([0x0F, 0x0F, 0x03, 0x03, 0x00, 0x00, 0x00, 0x00]) # 5: Selected TR bracket
add_spr([0x00, 0x00, 0x00, 0x00, 0xC0, 0xC0, 0xF0, 0xF0]) # 6: Selected BL bracket
add_spr([0x00, 0x00, 0x00, 0x00, 0x03, 0x03, 0x0F, 0x0F]) # 7: Selected BR bracket
add_spr([0x07, 0x07, 0x07, 0x00, 0x00, 0x00, 0x00, 0x00]) # 8: 3x3 top-right stack pip
while len(SGT) < 256:
    SGT.append(0)

with open(os.path.join(OUT_DIR, "shisen_pgt.bin"), "wb") as f:
    f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "shisen_pct.bin"), "wb") as f:
    f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "shisen_sgt.bin"), "wb") as f:
    f.write(bytes(SGT))

print(f"Generated Full-Screen Shisen/Shanghai assets: {len(PGT)//8} BG tiles ({len(PGT)}B PGT/PCT), {len(SGT)}B SGT")
