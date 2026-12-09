#!/usr/bin/env python3
"""
Generate PJ06 #9-6 SHOGI 8x8 MSX1 SCREEN 2 assets (160 BG tiles + 5 Sprites).
Supports BOTH:
  - 5x5 Mini-Shogi (16x16 = 2x2 tiles/sq): Authentic pentagonal Koma with 9x9 Kanji glyphs!
      Sente (▲): Hollow Light-Yellow Koma w/ Black outline & Kanji (Promoted: Vermilion Red)
      Gote  (▽): Solid Black inverted Koma w/ Light-Yellow Kanji (Promoted: Solid Vermilion Red)
  - 9x9 Full Shogi (8x8 = 1x1 tile/sq): Crisp 5x5 glyphs (P,L,N,S,G,B,R,K)
      Sente (▲): Black / Red glyph on Kaya Light-Yellow
      Gote  (▽): Light-Yellow cutout glyph on Solid Black / Red badge
Zero TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "shogi_assets")
os.makedirs(OUT_DIR, exist_ok=True)

# TMS9918A palette constants
C_BLK  = 0x01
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

def add_tile(rows_bits, rows_cols):
    assert len(rows_bits) == 8 and len(rows_cols) == 8
    PGT.extend(rows_bits)
    PCT.extend(rows_cols)
    return (len(PGT) // 8) - 1

def add_2x2_from_16x16(grid_bits, fg_rows, bg_col, grid_edge_col=None):
    """
    Convert a 16x16 bitmap (list of 16 ints, bit 15 = x=0 .. bit 0 = x=15) into 4 tiles (TL, TR, BL, BR).
    fg_rows: single color int or list of 16 fg colors per row.
    """
    if isinstance(fg_rows, int):
        fg_rows = [fg_rows] * 16
    ids = []
    for qy in (0, 8):
        for qx in (0, 8):
            b8, c8 = [], []
            for ly in range(8):
                y = qy + ly
                row_val = grid_bits[y]
                byte_val = (row_val >> (8 - qx)) & 0xFF
                fg = fg_rows[y]
                if grid_edge_col is not None and y == 15:
                    fg = grid_edge_col
                b8.append(byte_val)
                c8.append((fg << 4) | bg_col)
            ids.append(add_tile(b8, c8))
    return ids

# ----------------------------------------------------------------------------
# 9x9 Pixel Kanji Glyphs for 16x16 Pentagonal Koma (5x5 Mini-Shogi)
# Each string is 9 chars wide ('.' or '#'), 9 rows tall.
# ----------------------------------------------------------------------------
KANJI_9X9 = {
    # 0: 歩 (Pawn)
    "P": [
        "....#....",
        "....###..",
        ".#..#....",
        "#########",
        "....#....",
        "..#.#.#..",
        ".#..#..#.",
        ".....#...",
        "..###....",
    ],
    # 1: 銀 (Silver)
    "S": [
        "..#..####",
        ".#.#.#..#",
        "####.####",
        "..#..#...",
        ".###.#.#.",
        "..#..#.#.",
        ".###.#..#",
        "..#..#...",
        ".###.##..",
    ],
    # 2: 金 (Gold)
    "G": [
        "....#....",
        "...#.#...",
        ".##...##.",
        "..#####..",
        "....#....",
        ".#######.",
        "..#.#.#..",
        "...###...",
        ".#######.",
    ],
    # 3: 角 (Bishop)
    "B": [
        "...###...",
        "..#..#...",
        ".#######.",
        ".#..#..#.",
        ".#######.",
        ".#..#..#.",
        ".#######.",
        ".#..#..#.",
        "#...#..#.",
    ],
    # 4: 飛 (Rook)
    "R": [
        ".#####...",
        ".....#.#.",
        "...#.##..",
        "..####...",
        ".#.#..#..",
        "...#.....",
        ".#####.#.",
        "...#..##.",
        "...#...##",
    ],
    # 5: 玉 (King)
    "K": [
        ".#######.",
        "....#....",
        "....#....",
        "..#####..",
        "....#....",
        "....#.#..",
        "....#..#.",
        "....#....",
        ".#######.",
    ],
    # 6: と (Promoted Pawn)
    "+P": [
        "...#.....",
        "...#.....",
        "...#..##.",
        "...###...",
        "..#......",
        ".#.......",
        ".#.......",
        "..#....#.",
        "...####..",
    ],
    # 7: 全 (Promoted Silver)
    "+S": [
        "....#....",
        "...#.#...",
        ".##...##.",
        "..#####..",
        "....#....",
        "..#####..",
        "....#....",
        "....#....",
        ".#######.",
    ],
    # 8: 馬 (Promoted Bishop)
    "+B": [
        ".######..",
        ".#..#....",
        ".#####...",
        ".#..#....",
        ".#####...",
        ".#..#....",
        ".#######.",
        ".......#.",
        "#.#.#.##.",
    ],
    # 9: 龍 (Promoted Rook)
    "+R": [
        "..#..#...",
        ".###.###.",
        "..#..#...",
        ".###.###.",
        ".#.#.#...",
        ".###.###.",
        ".#.#.#...",
        ".###.#..#",
        ".#.#..##.",
    ],
}

def make_pentagon_koma_16x16(glyph_key, is_gote, is_prom):
    """
    Build a 16x16 bitmap of a pentagonal Koma inside a 15x15 cell (x=0..14, y=0..14; x=15,y=15 grid).
    - Sente (is_gote=False): Hollow pentagon outline + Kanji inside (FG=BLK or DRED, BG=LYEL)
    - Gote  (is_gote=True):  Solid filled inverted pentagon with Kanji knocked out (FG=BLK or DRED, BG=LYEL)
    """
    # Shape spans (left_x, right_x) inclusive for rows y=1..13
    sente_spans = {
        1: (7, 7),
        2: (5, 9),
        3: (3, 11),
        4: (2, 12),
        5: (2, 12),
        6: (2, 12),
        7: (2, 12),
        8: (2, 12),
        9: (2, 12),
        10: (1, 13),
        11: (1, 13),
        12: (1, 13),
        13: (1, 13),
    }
    if not is_gote:
        spans = sente_spans
        gy0 = 4   # Kanji at y=4..12, x=3..11
    else:
        # Vertically mirror rows 1..13 -> 13..1!
        spans = {14 - y: lr for y, lr in sente_spans.items()}
        gy0 = 2   # Kanji at y=2..10, x=3..11

    px = [[0]*16 for _ in range(16)]
    if not is_gote:
        # Hollow outline + Kanji
        for y, (lx, rx) in spans.items():
            if y == 1 or y == 13:
                for x in range(lx, rx + 1):
                    px[y][x] = 1
            else:
                px[y][lx] = 1
                px[y][rx] = 1
                # Connect angled shoulder cleanly
                if y == 2:
                    px[y][lx+1] = 1; px[y][rx-1] = 1
                elif y == 3:
                    px[y][lx+1] = 1; px[y][rx-1] = 1
        # Stamp 9x9 Kanji at (3, gy0)
        g = KANJI_9X9[glyph_key]
        for r in range(9):
            for c in range(9):
                if g[r][c] == '#':
                    px[gy0 + r][3 + c] = 1
    else:
        # Solid filled inverted pentagon with Kanji knocked out!
        for y, (lx, rx) in spans.items():
            for x in range(lx, rx + 1):
                px[y][x] = 1
        g = KANJI_9X9[glyph_key]
        for r in range(9):
            for c in range(9):
                if g[r][c] == '#':
                    px[gy0 + r][3 + c] = 0

    # Subtle bottom grid line at y=15 (and right border dot at x=15 only on y=15 or empty)
    # Using y=15 full horizontal line in DYEL (0x0A) + x=15 vertical dots on y=0,14!
    # Wait: on y=15 we set full horizontal grid line in DYEL (0x0A) via grid_edge_col!
    for x in range(16):
        px[15][x] = 1
    # Right border tick on y=0 and y=14 (outside koma spans) -> also keep x=15 on y=0..15?
    # Better: put x=15 on y=0..15? No, on red promoted tiles x=15 would be red; so put x=15 ONLY on empty/y=0/y=14/y=15?
    # Wait: if we draw a crisp 1px grid line on y=15 (DYEL) and x=15 on rows where no piece?
    # Actually: if ALL empty squares have x=15=1 (DYEL) and y=15=1 (DYEL), what if piece squares ALSO have y=15=1 (DYEL) and x=15=0 (leaving clean 1px Kaya margin)?
    # Let's check: on a piece square, the Koma sits at x=1..13, so x=14..15 is 2px Kaya gap; putting a subtle DYEL vertical line ONLY on y=0 and y=14..15 gives clean corner crosshairs without color bleed!
    px[0][15] = 1
    px[14][15] = 1

    bits = []
    for y in range(16):
        v = 0
        for x in range(16):
            if px[y][x]:
                v |= (1 << (15 - x))
        bits.append(v)

    fg = C_DRED if is_prom else C_BLK
    fg_rows = [fg] * 16
    fg_rows[0] = C_DYEL
    fg_rows[14] = C_DYEL
    fg_rows[15] = C_DYEL
    return add_2x2_from_16x16(bits, fg_rows, C_LYEL, grid_edge_col=C_DYEL)

# ============================================================================
# TILES 0..87: 5x5 MINI-SHOGI (16x16 = 2x2 tiles per square)
#   0..3:   Empty 5x5 Kaya square (with DYEL grid on x=15, y=15)
#   4..7:   Legal-move dot 5x5 Kaya square (Blue dot in center + DYEL grid)
#   8..47:  Sente (▲) 10 pieces x 4 tiles: P, S, G, B, R, K, +P, +S, +B, +R
#   48..87: Gote  (▽) 10 pieces x 4 tiles: p, s, g, b, r, k, +p, +s, +b, +r
# ============================================================================
def make_empty_5x5(has_dot=False):
    px = [[0]*16 for _ in range(16)]
    for x in range(16): px[15][x] = 1
    for y in range(16): px[y][15] = 1
    fg_rows = [C_DYEL] * 16
    if has_dot:
        # Centered 4x4 Blue dot at x=6..9, y=6..9 (no x=15 on rows 6..9 so zero color clash!)
        for y in range(6, 10):
            px[y][15] = 0
            fg_rows[y] = C_DBL
            for x in range(6, 10):
                if (y in (6, 9)) and (x in (6, 9)):
                    continue
                px[y][x] = 1
    bits = []
    for y in range(16):
        v = 0
        for x in range(16):
            if px[y][x]: v |= (1 << (15 - x))
        bits.append(v)
    return add_2x2_from_16x16(bits, fg_rows, C_LYEL, grid_edge_col=C_DYEL)

t_e5 = make_empty_5x5(False)
t_d5 = make_empty_5x5(True)
assert t_e5[0] == 0 and t_d5[0] == 4

MINI_ORDER = [
    ("P", False), ("S", False), ("G", False), ("B", False), ("R", False), ("K", False),
    ("+P", True), ("+S", True), ("+B", True), ("+R", True),
]
for key, is_p in MINI_ORDER:
    make_pentagon_koma_16x16(key, False, is_p)
for key, is_p in MINI_ORDER:
    make_pentagon_koma_16x16(key, True, is_p)

assert len(PGT) // 8 == 88, f"Expected 88 tiles after 5x5, got {len(PGT)//8}"

# ============================================================================
# TILES 88..117: 9x9 FULL SHOGI (8x8 = 1x1 tile per square)
#   88:      Empty 9x9 Kaya square
#   89:      Legal-move dot 9x9 Kaya square
#   90..103: Sente (▲) 14 pieces: P,L,N,S,G,B,R,K, +P,+L,+N,+S,+B,+R
#   104..117: Gote (▽) 14 pieces: p,l,n,s,g,b,r,k, +p,+l,+n,+s,+b,+r
# ============================================================================
FONT_5X5 = {
    "P": ["####.", "#...#", "####.", "#....", "#...."],
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "S": [".####", "#....", ".###.", "....#", "####."],
    "G": [".####", "#....", "#..##", "#...#", ".####"],
    "B": ["####.", "#...#", "####.", "#...#", "####."],
    "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "K": ["#...#", "#..#.", "###..", "#..#.", "#...#"],
    # Promoted distinct letters for +B (H=Horse) and +R (D=Dragon) and +P (T=Tokin)
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "####."],
}

# Tile 88: Empty 9x9 square
add_tile([0x01]*7 + [0xFF], [(C_DYEL << 4) | C_LYEL]*8)
# Tile 89: Legal-move dot 9x9 square (center 3x3 blue dot + DYEL bottom line)
add_tile(
    [0x01, 0x01, 0x18, 0x3C, 0x18, 0x01, 0x01, 0xFF],
    [(C_DYEL<<4)|C_LYEL, (C_DYEL<<4)|C_LYEL, (C_DBL<<4)|C_LYEL, (C_DBL<<4)|C_LYEL,
     (C_DBL<<4)|C_LYEL, (C_DYEL<<4)|C_LYEL, (C_DYEL<<4)|C_LYEL, (C_DYEL<<4)|C_LYEL]
)

FULL_ORDER = [
    ("P", False), ("L", False), ("N", False), ("S", False),
    ("G", False), ("B", False), ("R", False), ("K", False),
    ("T", True),  ("L", True),  ("N", True),  ("S", True),
    ("H", True),  ("D", True),
]

def add_9x9_piece(ch, is_gote, is_prom):
    fg = C_DRED if is_prom else C_BLK
    g = FONT_5X5[ch]
    b8, c8 = [], []
    if not is_gote:
        # Sente: upward chevron pip on y=0 + 5x5 glyph on y=1..5 + blank y=6 + DYEL grid y=7
        b8.append(0x10) # single top apex pixel at x=3
        c8.append((fg << 4) | C_LYEL)
        for r in range(5):
            v = 0
            for c in range(5):
                if g[r][c] == '#':
                    v |= (1 << (6 - c)) # x=1..5
            b8.append(v)
            c8.append((fg << 4) | C_LYEL)
        b8.append(0x00)
        c8.append((C_DYEL << 4) | C_LYEL)
        b8.append(0xFF)
        c8.append((C_DYEL << 4) | C_LYEL)
    else:
        # Gote: solid 7x7 inverted badge (x=0..6, y=0..6) with 5x5 glyph knocked out + DYEL grid y=7
        b8.append(0xFE) # x=0..6 solid flat top
        c8.append((fg << 4) | C_LYEL)
        for r in range(5):
            v = 0xFE # x=0..6 solid
            for c in range(5):
                if g[r][c] == '#':
                    v &= ~(1 << (6 - c)) # knock out x=1..5
            b8.append(v)
            c8.append((fg << 4) | C_LYEL)
        b8.append(0x7C) # tapered bottom x=1..5!
        c8.append((fg << 4) | C_LYEL)
        b8.append(0xFF)
        c8.append((C_DYEL << 4) | C_LYEL)
    return add_tile(b8, c8)

for ch, is_p in FULL_ORDER:
    add_9x9_piece(ch, False, is_p)
for ch, is_p in FULL_ORDER:
    add_9x9_piece(ch, True, is_p)

assert len(PGT) // 8 == 118, f"Expected 118 tiles after 9x9, got {len(PGT)//8}"

# ============================================================================
# TILES 118..159: CHROME, KOMADAI (CAPTURED HAND TRAYS), DIGITS & COORDS
#   118: Dark tatami/starry backdrop
#   119: Board vertical wood frame (left)
#   120: Board vertical wood frame (right)
#   121: Board horizontal wood frame (top/bottom)
#   122: Turn Star ♦ (gold on black)
#   123: Check Warning '!' (red on black)
#   124: Komadai wood shelf divider (dark yellow on black)
#   125: Hand selection arrow '>' (cyan on black)
#   126..132: Sente Hand Piece Icons (7 tiles: P,L,N,S,G,B,R in Black on LYEL)
#   133..139: Gote  Hand Piece Icons (7 tiles: p,l,n,s,g,b,r in LYEL on Black/DGRN)
#   140..149: Digits '0'..'9' (white on black)
#   150..158: Letters 'A'..'I' (light gray on black)
#   159: 'x' multiplier glyph (for hand counts e.g. [P]x2)
# ============================================================================
# 118: Backdrop
add_tile([0x80, 0, 0, 0, 0, 0, 0, 0], [(C_DBL << 4) | C_BLK]*8)
# 119: Left board wood frame (right 3px DYEL)
add_tile([0x07]*8, [(C_DYEL << 4) | C_BLK]*8)
# 120: Right board wood frame (left 3px DYEL)
add_tile([0xE0]*8, [(C_DYEL << 4) | C_BLK]*8)
# 121: Horizontal board wood frame (center 2px DYEL)
add_tile([0, 0, 0, 0xFF, 0xFF, 0, 0, 0], [(C_DYEL << 4) | C_BLK]*8)
# 122: Turn Star ♦
add_tile([0x00, 0x18, 0x3C, 0x7E, 0x7E, 0x3C, 0x18, 0x00], [(C_LYEL << 4) | C_BLK]*8)
# 123: Check Warning '!'
add_tile([0x18, 0x3C, 0x3C, 0x18, 0x18, 0x00, 0x18, 0x18], [(C_RED << 4) | C_BLK]*8)
# 124: Komadai divider
add_tile([0, 0, 0, 0x7E, 0, 0, 0, 0], [(C_DYEL << 4) | C_BLK]*8)
# 125: Hand selection arrow '>'
add_tile([0x00, 0x40, 0x60, 0x70, 0x60, 0x40, 0x00, 0x00], [(C_CYN << 4) | C_BLK]*8)

# 126..132: Sente Hand Icons (P,L,N,S,G,B,R) — crisp LYEL koma card on black backdrop!
HAND_KEYS = ["P", "L", "N", "S", "G", "B", "R"]
for ch in HAND_KEYS:
    g = FONT_5X5[ch]
    b8 = [0x38] # pointed top
    for r in range(5):
        v = 0x7E # x=1..6 body
        for c in range(5):
            if g[r][c] == '#':
                v &= ~(1 << (6 - c)) # Wait: on BLK bg, 1=LYEL body, 0=BLK glyph!
        b8.append(v)
    b8.append(0x7E)
    b8.append(0x00)
    add_tile(b8, [(C_LYEL << 4) | C_BLK]*8)

# 133..139: Gote Hand Icons (p,l,n,s,g,b,r) — crisp Cyan/White inverted koma card on black!
for ch in HAND_KEYS:
    g = FONT_5X5[ch]
    b8 = [0x7E] # flat top
    for r in range(5):
        v = 0x7E
        for c in range(5):
            if g[r][c] == '#':
                v &= ~(1 << (6 - c))
        b8.append(v)
    b8.append(0x38) # pointed bottom
    b8.append(0x00)
    add_tile(b8, [(C_CYN << 4) | C_BLK]*8)

# 140..149: Digits '0'..'9'
DIGITS_5X6 = [
    [" ### ", "#   #", "#  ##", "# # #", "##  #", " ### "], # 0
    ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", " ### "], # 1
    [" ### ", "#   #", "   # ", "  #  ", " #   ", "#####"], # 2
    ["#### ", "    #", " ### ", "    #", "#   #", " ### "], # 3
    ["#  # ", "#  # ", "#####", "   # ", "   # ", "   # "], # 4
    ["#####", "#    ", "#### ", "    #", "#   #", " ### "], # 5
    [" ### ", "#    ", "#### ", "#   #", "#   #", " ### "], # 6
    ["#####", "    #", "   # ", "  #  ", " #   ", " #   "], # 7
    [" ### ", "#   #", " ### ", "#   #", "#   #", " ### "], # 8
    [" ### ", "#   #", " ####", "    #", "   # ", " ### "], # 9
]
for d in DIGITS_5X6:
    b8 = [0]
    for row in d:
        v = 0
        for i, ch in enumerate(row):
            if ch == '#': v |= (1 << (6 - i))
        b8.append(v)
    b8.append(0)
    add_tile(b8, [(C_WHT << 4) | C_BLK]*8)

# 150..158: Letters 'A'..'I'
LETTERS_5X6 = {
    "A": [" ### ", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#  ##", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
}
for ch in "ABCDEFGHI":
    b8 = [0]
    for row in LETTERS_5X6[ch]:
        v = 0
        for i, c in enumerate(row):
            if c == '#': v |= (1 << (6 - i))
        b8.append(v)
    b8.append(0)
    add_tile(b8, [(C_GRY << 4) | C_BLK]*8)

# 159: 'x' small multiplier
add_tile([0, 0, 0x22, 0x14, 0x08, 0x14, 0x22, 0], [(C_GRY << 4) | C_BLK]*8)

assert len(PGT) // 8 == 160, f"Expected 160 tiles total, got {len(PGT)//8}"

# ============================================================================
# SPRITES (8x8):
#   0..3: 16x16 Cursor corners (for 5x5 mode)
#   4:    8x8 Full Box Cursor (for 9x9 mode & Komadai hand cursor)
#   5:    Small 4x4 corner badge (Selected=Cyan, Last Move=Red)
# ============================================================================
SGT = []
def add_spr(b8):
    SGT.extend(b8)

# 0: TL corner (for 16x16)
add_spr([0xF8, 0xF8, 0xC0, 0xC0, 0xC0, 0x00, 0x00, 0x00])
# 1: TR corner
add_spr([0x1F, 0x1F, 0x03, 0x03, 0x03, 0x00, 0x00, 0x00])
# 2: BL corner
add_spr([0x00, 0x00, 0x00, 0xC0, 0xC0, 0xC0, 0xF8, 0xF8])
# 3: BR corner
add_spr([0x00, 0x00, 0x00, 0x03, 0x03, 0x03, 0x1F, 0x1F])
# 4: 8x8 corner-frame cursor (for 9x9 board & Komadai!)
add_spr([0xE7, 0x81, 0x81, 0x00, 0x00, 0x81, 0x81, 0xE7])
# 5: 3x3 corner marker (5x5 Selected/Last)
add_spr([0xE0, 0xE0, 0xE0, 0x00, 0x00, 0x00, 0x00, 0x00])
# 6: 2x2 top-right corner dot (9x9 Selected/Last — never obscures 5x5 letter!)
add_spr([0x03, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
# Pad SGT to 256B
while len(SGT) < 256:
    SGT.append(0)

with open(os.path.join(OUT_DIR, "shogi_pgt.bin"), "wb") as f:
    f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "shogi_pct.bin"), "wb") as f:
    f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "shogi_sgt.bin"), "wb") as f:
    f.write(bytes(SGT))

print(f"Generated Shogi assets: {len(PGT)//8} BG tiles ({len(PGT)}B PGT/PCT), {len(SGT)}B SGT")
