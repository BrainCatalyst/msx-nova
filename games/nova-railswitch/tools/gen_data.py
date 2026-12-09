#!/usr/bin/env python3
"""
Asset & Map Generator for NOVA: RAILSWITCH (MSX1 SCREEN 2, 32KB Flat ROM).
Generates:
  - 8x8 ASCII font + UI/HUD tiles
  - 16x16 (2x2 tile) track tiles: H, V, NE, NW, SE, SW, CROSS, Stations (R/C/Y/G),
    and active/inactive switch graphics + switch number badges (1..8)
  - 16x16 hardware sprites: directional locomotives (N/E/S/W), reticle cursor,
    red signal indicator, spawn warning, crash explosion
  - 3 topology-verified closed rail maps (16x10 logical cells each):
      MAP 1: GRAND LOOP (6 switches, 2 stations, 1 crossing)
      MAP 2: METRO CROSS (7 switches, 3 stations, 3 crossings)
      MAP 3: CHAOS YARD (8 switches, 4 stations, 4 crossings)
Writes src/data.asm.
"""
import os

# MSX1 TMS9918A color palette indices
C_TRANSPARENT = 0
C_BLACK = 1
C_MED_GREEN = 2
C_LT_GREEN = 3
C_DK_BLUE = 4
C_LT_BLUE = 5
C_DK_RED = 6
C_CYAN = 7
C_MED_RED = 8
C_LT_RED = 9
C_DK_YELLOW = 10
C_LT_YELLOW = 11
C_DK_GREEN = 12
C_MAGENTA = 13
C_GRAY = 14
C_WHITE = 15

# Directions
DIR_N = 0
DIR_E = 1
DIR_S = 2
DIR_W = 3
DX = {DIR_N: 0, DIR_E: 1, DIR_S: 0, DIR_W: -1}
DY = {DIR_N: -1, DIR_E: 0, DIR_S: 1, DIR_W: 0}

# Logical cell types
CELL_EMPTY = 0
CELL_H = 1
CELL_V = 2
CELL_NE = 3
CELL_NW = 4
CELL_SE = 5
CELL_SW = 6
CELL_CROSS = 7
# Station: 0x40 | (color << 1) | orient (0=H, 1=V), color: 0=R, 1=C, 2=Y, 3=G
def STN(color, orient):
    return 0x40 | (color << 1) | orient
# Switch: 0x80 | switch_id (0..7)
def SW(idx):
    return 0x80 | idx

# Compact 5x7 font for ASCII 32..95 (64 chars -> tile indices 0..63)
FONT_5X7 = {
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    '#': ["01010", "11111", "01010", "01010", "11111", "01010", "00000"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '%': ["11001", "11010", "00100", "01000", "10110", "00110", "00000"],
    '&': ["01100", "10010", "01100", "10101", "10010", "01101", "00000"],
    "'": ["00100", "00100", "00000", "00000", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "00100", "00010", "00000"],
    ')': ["01000", "00100", "00010", "00010", "00100", "01000", "00000"],
    '*': ["00000", "01010", "00100", "11111", "00100", "01010", "00000"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    ',': ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    '/': ["00001", "00010", "00100", "01000", "10000", "00000", "00000"],
    '0': ["01110", "10011", "10101", "11001", "10001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ':': ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    ';': ["00000", "00100", "00100", "00000", "00100", "00100", "01000"],
    '<': ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '>': ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    '?': ["01110", "10001", "00010", "00100", "00100", "00000", "00100"],
    '@': ["01110", "10001", "10111", "10101", "10110", "10000", "01110"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '[': ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    '\\': ["10000", "01000", "00100", "00010", "00001", "00000", "00000"],
    ']': ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    '^': ["00100", "01010", "10001", "00000", "00000", "00000", "00000"],
    '_': ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
}


def make_8x8_from_rows(rows_str, fg, bg):
    """Convert 8 strings of 8 chars ('1'/'#' = fg, else bg) into (pat[8], col[8])."""
    pat = []
    col = []
    cbyte = ((fg & 0xF) << 4) | (bg & 0xF)
    for r in rows_str:
        b = 0
        for ch in r:
            b = (b << 1) | (1 if ch in ('1', '#') else 0)
        pat.append(b)
        col.append(cbyte)
    return pat, col


def make_16x16_grid(fn, fg=C_WHITE, bg=C_BLACK, alt_fg_rows=None):
    """
    Build 4 tiles (TL, TR, BL, BR) from a 16x16 pixel predicate fn(x, y) -> 0/1.
    Optionally alt_fg_rows(y_tile_row, x_half, y_half) returns fg color.
    """
    tiles = []
    for ty in (0, 1):
        for tx in (0, 1):
            pat = []
            col = []
            for py in range(8):
                y = ty * 8 + py
                b = 0
                for px in range(8):
                    x = tx * 8 + px
                    b = (b << 1) | (1 if fn(x, y) else 0)
                c_fg = alt_fg_rows(x=tx, y=y) if alt_fg_rows else fg
                pat.append(b)
                col.append(((c_fg & 0xF) << 4) | (bg & 0xF))
            tiles.append((pat, col))
    return tiles


def rail_h(x, y):
    # Dual horizontal rails at y=5,6 and y=9,10 + wooden ties at x%4==1
    if y in (5, 10):
        return 1
    if (x % 4 == 1) and (4 <= y <= 11):
        return 1
    return 0


def rail_v(x, y):
    if x in (5, 10):
        return 1
    if (y % 4 == 1) and (4 <= x <= 11):
        return 1
    return 0


def rail_ne(x, y):
    # Curve connecting North (x=5..10, y=0) to East (x=15, y=5..10)
    # Center of circle at (15, 0)
    dx = 15 - x
    dy = y
    d2 = dx * dx + dy * dy
    if (20 <= d2 <= 32) or (90 <= d2 <= 116):
        return 1
    # Ties along diagonals
    if 32 < d2 < 90 and ((dx + dy) % 4 == 0):
        return 1
    return 0


def rail_nw(x, y):
    return rail_ne(15 - x, y)


def rail_se(x, y):
    return rail_ne(x, 15 - y)


def rail_sw(x, y):
    return rail_ne(15 - x, 15 - y)


def rail_cross(x, y):
    # Both H and V rails cleanly intersecting
    if y in (5, 10) or x in (5, 10):
        return 1
    if (x in (1, 13)) and (4 <= y <= 11):
        return 1
    if (y in (1, 13)) and (4 <= x <= 11):
        return 1
    return 0


def make_station_h(color_fg):
    # Station platform canopy on top (y=0..3) and bottom (y=12..15) in station color,
    # horizontal track in middle (y=4..11) in white/gray!
    def fn(x, y):
        if y in (1, 2, 13, 14) and (1 <= x <= 14):
            return 1
        if y in (5, 10):
            return 1
        if (x % 4 == 1) and (5 <= y <= 10):
            return 1
        return 0
    def col_fn(x, y):
        if y <= 3 or y >= 12:
            return color_fg
        return C_WHITE
    return make_16x16_grid(fn, fg=C_WHITE, bg=C_BLACK, alt_fg_rows=col_fn)


def make_station_v(color_fg):
    # Vertical track in center (x=5..10) + colored platform strips on left/right
    # Note: in SCREEN 2, each 8x8 tile row has 1 fg + 1 bg color.
    # For left half (tx=0): platform at x=1..2 and rail at x=5 -> use color_fg for whole left/right border!
    def fn(x, y):
        if x in (1, 2, 13, 14) and (1 <= y <= 14):
            return 1
        if x in (5, 10):
            return 1
        if (y % 4 == 1) and (5 <= x <= 10):
            return 1
        return 0
    return make_16x16_grid(fn, fg=color_fg, bg=C_BLACK)


def make_active_rail_tiles(fn, fg=C_LT_YELLOW):
    return make_16x16_grid(fn, fg=fg, bg=C_BLACK)


def build_tiles():
    """
    Build all 256 tile slots (we only need ~150 tiles, shared across all 3 SCREEN 2 banks).
    Layout:
      0..63   : ASCII 32..95 (White on Black for HUD & text)
      64..71  : Switch number badges '1'..'8' (Black on Light Yellow — super readable!)
      72..75  : Empty / subtle ground decor (4 tiles)
      76..79  : TRACK_H (4 tiles: TL, TR, BL, BR)
      80..83  : TRACK_V
      84..87  : TRACK_NE
      88..91  : TRACK_NW
      92..95  : TRACK_SE
      96..99  : TRACK_SW
      100..103: TRACK_CROSS
      104..107: ACTIVE_H (Bright Yellow/Green active switch route)
      108..111: ACTIVE_V
      112..115: ACTIVE_NE
      116..119: ACTIVE_NW
      120..123: ACTIVE_SE
      124..127: ACTIVE_SW
      128..131: STN_H Red
      132..135: STN_V Red
      136..139: STN_H Cyan
      140..143: STN_V Cyan
      144..147: STN_H Yellow
      148..151: STN_V Yellow
      152..155: STN_H Green
      156..159: STN_V Green
      160..163: HUD Bar / Border decorative tiles
      164..171: Switch number badges '1'..'8' HELD/RED (White on Med Red!)
    """
    tiles = [([0]*8, [0xF1]*8) for _ in range(256)]

    # 0..63: ASCII 32..95
    for code in range(32, 96):
        ch = chr(code)
        g = FONT_5X7.get(ch, FONT_5X7[' '])
        rows = ["0" + r + "00" for r in g] + ["00000000"]
        # Give HUD text a clean bright white on black (or cyan on top)
        tiles[code - 32] = make_8x8_from_rows(rows, C_WHITE, C_BLACK)

    # 64..71: Switch number badges '1'..'8' (Dark Blue on Light Yellow)
    for i in range(8):
        ch = chr(ord('1') + i)
        g = FONT_5X7[ch]
        rows = ["00" + r + "0" for r in g] + ["00000000"]
        # Invert or border so it pops
        tiles[64 + i] = make_8x8_from_rows(rows, C_BLACK, C_LT_YELLOW)

    # 164..171: Switch number badges '1'..'8' when RED SIGNAL HOLD active (White on Med Red)
    for i in range(8):
        ch = chr(ord('1') + i)
        g = FONT_5X7[ch]
        rows = ["00" + r + "0" for r in g] + ["00000000"]
        tiles[164 + i] = make_8x8_from_rows(rows, C_WHITE, C_MED_RED)

    # 72..75: Empty cell (subtle dark green dot pattern / plain black)
    empty_tile = ([0]*8, [(C_DK_GREEN << 4) | C_BLACK]*8)
    dot_tile = ([0, 0, 0, 0x08, 0, 0, 0, 0], [(C_DK_BLUE << 4) | C_BLACK]*8)
    tiles[72] = dot_tile
    tiles[73] = empty_tile
    tiles[74] = empty_tile
    tiles[75] = empty_tile

    # Fixed tracks (Gray/White rails on Black)
    def put4(base, four_tiles):
        for k in range(4):
            tiles[base + k] = four_tiles[k]

    put4(76, make_16x16_grid(rail_h, fg=C_GRAY, bg=C_BLACK))
    put4(80, make_16x16_grid(rail_v, fg=C_GRAY, bg=C_BLACK))
    put4(84, make_16x16_grid(rail_ne, fg=C_GRAY, bg=C_BLACK))
    put4(88, make_16x16_grid(rail_nw, fg=C_GRAY, bg=C_BLACK))
    put4(92, make_16x16_grid(rail_se, fg=C_GRAY, bg=C_BLACK))
    put4(96, make_16x16_grid(rail_sw, fg=C_GRAY, bg=C_BLACK))
    put4(100, make_16x16_grid(rail_cross, fg=C_WHITE, bg=C_BLACK))

    # Active switch tracks (Light Green rails on Black so switches stand out unmistakably!)
    put4(104, make_active_rail_tiles(rail_h, fg=C_LT_GREEN))
    put4(108, make_active_rail_tiles(rail_v, fg=C_LT_GREEN))
    put4(112, make_active_rail_tiles(rail_ne, fg=C_LT_GREEN))
    put4(116, make_active_rail_tiles(rail_nw, fg=C_LT_GREEN))
    put4(120, make_active_rail_tiles(rail_se, fg=C_LT_GREEN))
    put4(124, make_active_rail_tiles(rail_sw, fg=C_LT_GREEN))

    # Stations: Red, Cyan, Yellow, Green
    stn_colors = [C_LT_RED, C_CYAN, C_LT_YELLOW, C_LT_GREEN]
    for ci, col in enumerate(stn_colors):
        put4(128 + ci * 8, make_station_h(col))
        put4(132 + ci * 8, make_station_v(col))

    # 160: Horizontal divider line (Cyan on Black)
    tiles[160] = ([0x00, 0x00, 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00], [(C_DK_BLUE << 4) | C_BLACK]*8)
    # 161: Solid block
    tiles[161] = ([0xFF]*8, [(C_DK_BLUE << 4) | C_BLACK]*8)
    # 162: Title accent track tile
    tiles[162] = make_8x8_from_rows([
        "00000000", "11111111", "01001001", "01001001",
        "01001001", "11111111", "00000000", "00000000"
    ], C_LT_YELLOW, C_BLACK)
    # 163: Arrow marker '>' in yellow
    g = FONT_5X7['>']
    tiles[163] = make_8x8_from_rows(["0" + r + "00" for r in g] + ["00000000"], C_LT_YELLOW, C_BLACK)

    return tiles


def encode_sprite_16x16(rows16):
    """
    Encode 16 strings of 16 chars ('1'/'#') into MSX 16x16 sprite pattern (32 bytes):
      Bytes 0..7  : Top-Left 8x8
      Bytes 8..15 : Bottom-Left 8x8
      Bytes 16..23: Top-Right 8x8
      Bytes 24..31: Bottom-Right 8x8
    """
    out = []
    # Left half (cols 0..7), rows 0..15
    for y in range(16):
        b = 0
        for x in range(8):
            b = (b << 1) | (1 if rows16[y][x] in ('1', '#') else 0)
        out.append(b)
    # Right half (cols 8..15), rows 0..15
    for y in range(16):
        b = 0
        for x in range(8, 16):
            b = (b << 1) | (1 if rows16[y][x] in ('1', '#') else 0)
        out.append(b)
    return out


def build_sprites():
    """
    Build 8 16x16 hardware sprites (pattern numbers 0, 4, 8, 12, 16, 20, 24, 28):
      0 (pat 0):  Train facing NORTH
      1 (pat 4):  Train facing EAST
      2 (pat 8):  Train facing SOUTH
      3 (pat 12): Train facing WEST
      4 (pat 16): Reticle Cursor (switch selector corners)
      5 (pat 20): Crash Explosion
      6 (pat 24): Spawn Warning '!'
      7 (pat 28): Red Signal Hold Ring
    """
    train_n = [
        "......####......",
        ".....######.....",
        "....##.##.##....",
        "....########....",
        "....########....",
        "....##.##.##....",
        "...##########...",
        "...##########...",
        "....########....",
        "....##.##.##....",
        "....########....",
        "...##########...",
        "....########....",
        "....########....",
        ".....######.....",
        "................",
    ]
    train_s = list(reversed(train_n))
    train_e = [
        "................",
        "................",
        "................",
        "..#########.....",
        ".############...",
        ".##.##.##.####..",
        ".##############.",
        ".##############.",
        ".##############.",
        ".##############.",
        ".##.##.##.####..",
        ".############...",
        "..#########.....",
        "................",
        "................",
        "................",
    ]
    train_w = [r[::-1] for r in train_e]

    cursor = [
        "#####......#####",
        "##............##",
        "##............##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##............##",
        "##............##",
        "#####......#####",
    ]

    explosion = [
        "..#....##....#..",
        "...#..####..#...",
        "....########....",
        ".#..###..###..#.",
        "..###..##..###..",
        ".####.####.####.",
        "####..####..####",
        "###..######..###",
        "###..######..###",
        "####..####..####",
        ".####.####.####.",
        "..###..##..###..",
        ".#..###..###..#.",
        "....########....",
        "...#..####..#...",
        "..#....##....#..",
    ]

    warn = [
        ".....######.....",
        "....########....",
        "...###.##.###...",
        "..###..##..###..",
        "..###..##..###..",
        "..###..##..###..",
        "..###..##..###..",
        "..###..##..###..",
        "..###..##..###..",
        "..####....####..",
        "..###..##..###..",
        "...###.##.###...",
        "....########....",
        ".....######.....",
        "................",
        "................",
    ]

    hold_ring = [
        "....########....",
        "..##........##..",
        ".#............#.",
        ".#............#.",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        ".#............#.",
        ".#............#.",
        "..##........##..",
        "....########....",
    ]

    # Pattern 32: Station Request pulsing diamond target
    req_marker = [
        ".......##.......",
        "......####......",
        ".....##..##.....",
        "....##....##....",
        "...##......##...",
        "..##........##..",
        ".##..........##.",
        "##............##",
        "##............##",
        ".##..........##.",
        "..##........##..",
        "...##......##...",
        "....##....##....",
        ".....##..##.....",
        "......####......",
        ".......##.......",
    ]

    sprites = []
    for art in (train_n, train_e, train_s, train_w, cursor, explosion, warn, hold_ring, req_marker):
        sprites.append(encode_sprite_16x16(art))
    return sprites


def build_maps():
    """
    Build 3 verified closed-loop maps on a 16x10 grid.
    Each map returns dict:
      name: 12-char ASCII title
      grid: 10x16 list of cell bytes
      switches: list of (x, y, trunk, b0, b1, init_state) (padded to 8 entries)
      spawns: list of (x, y, dir, color) (up to 6 spawns)
    """
    def empty_grid():
        return [[CELL_EMPTY]*16 for _ in range(10)]

    # ---------------------------------------------------------
    # MAP 1: GRAND LOOP (6 Switches, 2 Stations, 1 Crossing)
    # ---------------------------------------------------------
    # Outer loop: x=1..14, y=1..8
    # Central vertical spine at x=7 (y=1..8) with switches at (7,1) and (7,8)
    # Horizontal mid-line at y=4 (x=1..14) with switches at (1,4) and (14,4), crossing at (7,4)
    # Inner bypass loop on right: (11,1)-(11,4) and (4,4)-(4,8)
    g1 = empty_grid()
    # Top & bottom horizontal tracks
    for x in range(2, 14):
        g1[1][x] = CELL_H
        g1[8][x] = CELL_H
    # Left & right vertical tracks
    for y in range(2, 8):
        g1[y][1] = CELL_V
        g1[y][14] = CELL_V
    # Corners
    g1[1][1] = CELL_SE
    g1[1][14] = CELL_SW
    g1[8][1] = CELL_NE
    g1[8][14] = CELL_NW
    # Central vertical spine x=7
    for y in range(2, 8):
        g1[y][7] = CELL_V
    # Horizontal mid-line y=4
    for x in range(2, 14):
        g1[4][x] = CELL_H
    g1[4][7] = CELL_CROSS
    # Upper-right vertical chord x=11 (y=1..4)
    for y in range(2, 4):
        g1[y][11] = CELL_V
    # Lower-left vertical chord x=4 (y=4..8)
    for y in range(5, 8):
        g1[y][4] = CELL_V
    # Stations: Red at (4,1) H, Cyan at (11,8) H
    g1[1][4] = STN(0, 0)   # Red H
    g1[8][11] = STN(1, 0)  # Cyan H

    sw1 = [
        (7, 1, DIR_W, DIR_E, DIR_S, 0),   # SW1: Top center
        (11, 1, DIR_E, DIR_W, DIR_S, 0),  # SW2: Top right chord
        (1, 4, DIR_N, DIR_S, DIR_E, 0),   # SW3: Mid left
        (4, 4, DIR_W, DIR_E, DIR_S, 0),   # SW4: Mid-left chord
        (11, 4, DIR_E, DIR_W, DIR_N, 1),  # SW5: Mid-right chord
        (14, 4, DIR_S, DIR_N, DIR_W, 0),  # SW6: Mid right
        (4, 8, DIR_E, DIR_W, DIR_N, 0),   # SW7: Bottom-left chord
        (7, 8, DIR_E, DIR_W, DIR_N, 1),   # SW8: Bottom center
    ]
    for i, (x, y, t, b0, b1, st) in enumerate(sw1):
        g1[y][x] = SW(i)

    spawns1 = [
        (2, 1, DIR_E, 0),   # Red train heading East on top
        (13, 8, DIR_W, 1),  # Cyan train heading West on bottom
        (1, 6, DIR_N, 2),   # Yellow train heading North on left
        (14, 2, DIR_S, 3),  # Green train heading South on right
        (9, 4, DIR_W, 0),   # Red train on mid-line
        (7, 6, DIR_N, 1),   # Cyan train on center spine
    ]

    # ---------------------------------------------------------
    # MAP 2: METRO CROSS (8 Switches, 3 Stations, 3 Crossings)
    # ---------------------------------------------------------
    # Outer loop: x=1..14, y=1..8
    # Two horizontal arteries: y=3 and y=6
    # Two vertical arteries: x=5 and x=10
    # Crossings at (5,3), (10,3), (5,6) and switch/turn at (10,6)
    g2 = empty_grid()
    for x in range(2, 14):
        g2[1][x] = CELL_H
        g2[8][x] = CELL_H
    for y in range(2, 8):
        g2[y][1] = CELL_V
        g2[y][14] = CELL_V
    g2[1][1] = CELL_SE
    g2[1][14] = CELL_SW
    g2[8][1] = CELL_NE
    g2[8][14] = CELL_NW

    # Horizontal arteries y=3 (x=1..14) and y=6 (x=1..14)
    for x in range(2, 14):
        g2[3][x] = CELL_H
        g2[6][x] = CELL_H
    # Vertical arteries x=5 (y=1..8) and x=10 (y=1..8)
    for y in range(2, 8):
        g2[y][5] = CELL_V
        g2[y][10] = CELL_V
    # 4 inner crossings!
    g2[3][5] = CELL_CROSS
    g2[3][10] = CELL_CROSS
    g2[6][5] = CELL_CROSS
    g2[6][10] = CELL_CROSS

    # Stations: Red (8,1) H, Cyan (1,5) V, Yellow (8,8) H
    g2[1][8] = STN(0, 0)
    g2[5][1] = STN(1, 1)
    g2[8][8] = STN(2, 0)

    sw2 = [
        (5, 1, DIR_W, DIR_E, DIR_S, 0),   # SW1: Top-left artery
        (10, 1, DIR_E, DIR_W, DIR_S, 1),  # SW2: Top-right artery
        (1, 3, DIR_N, DIR_S, DIR_E, 0),   # SW3: Left-upper
        (14, 3, DIR_N, DIR_S, DIR_W, 1),  # SW4: Right-upper
        (1, 6, DIR_S, DIR_N, DIR_E, 1),   # SW5: Left-lower
        (14, 6, DIR_S, DIR_N, DIR_W, 0),  # SW6: Right-lower
        (5, 8, DIR_W, DIR_E, DIR_N, 1),   # SW7: Bottom-left artery
        (10, 8, DIR_E, DIR_W, DIR_N, 0),  # SW8: Bottom-right artery
    ]
    for i, (x, y, t, b0, b1, st) in enumerate(sw2):
        g2[y][x] = SW(i)

    spawns2 = [
        (3, 1, DIR_E, 0),
        (12, 8, DIR_W, 1),
        (1, 2, DIR_S, 2),
        (14, 7, DIR_N, 3),
        (7, 3, DIR_E, 0),
        (8, 6, DIR_W, 1),
    ]

    # ---------------------------------------------------------
    # MAP 3: CHAOS YARD (8 Switches, 4 Stations, 4 Crossings)
    # ---------------------------------------------------------
    # Full perimeter x=0..15, y=0..9 + inner interlocking figure-8 & diamond!
    g3 = empty_grid()
    for x in range(1, 15):
        g3[0][x] = CELL_H
        g3[9][x] = CELL_H
    for y in range(1, 9):
        g3[y][0] = CELL_V
        g3[y][15] = CELL_V
    g3[0][0] = CELL_SE
    g3[0][15] = CELL_SW
    g3[9][0] = CELL_NE
    g3[9][15] = CELL_NW

    # Horizontal inner tracks at y=3 and y=6 spanning x=0..15
    for x in range(1, 15):
        g3[3][x] = CELL_H
        g3[6][x] = CELL_H
    # Vertical inner tracks at x=4 and x=11 spanning y=0..9
    for y in range(1, 9):
        g3[y][4] = CELL_V
        g3[y][11] = CELL_V
    # 4 Crossings at (4,3), (11,3), (4,6), (11,6)
    g3[3][4] = CELL_CROSS
    g3[3][11] = CELL_CROSS
    g3[6][4] = CELL_CROSS
    g3[6][11] = CELL_CROSS

    # Extra inner center mini-loop? Keep 8 switches clean & fast-paced with 4 color stations!
    g3[0][8] = STN(0, 0)   # Red Top
    g3[9][7] = STN(1, 0)   # Cyan Bottom
    g3[4][0] = STN(2, 1)   # Yellow Left
    g3[5][15] = STN(3, 1)  # Green Right

    sw3 = [
        (4, 0, DIR_W, DIR_E, DIR_S, 1),
        (11, 0, DIR_E, DIR_W, DIR_S, 0),
        (0, 3, DIR_N, DIR_S, DIR_E, 1),
        (15, 3, DIR_S, DIR_N, DIR_W, 0),
        (0, 6, DIR_S, DIR_N, DIR_E, 0),
        (15, 6, DIR_N, DIR_S, DIR_W, 1),
        (4, 9, DIR_E, DIR_W, DIR_N, 0),
        (11, 9, DIR_W, DIR_E, DIR_N, 1),
    ]
    for i, (x, y, t, b0, b1, st) in enumerate(sw3):
        g3[y][x] = SW(i)

    spawns3 = [
        (2, 0, DIR_E, 0),
        (13, 9, DIR_W, 1),
        (0, 1, DIR_S, 2),
        (15, 8, DIR_N, 3),
        (7, 3, DIR_E, 0),
        (8, 6, DIR_W, 1),
    ]

    maps = [
        {"name": "GRAND LOOP  ", "grid": g1, "switches": sw1, "spawns": spawns1},
        {"name": "METRO CROSS ", "grid": g2, "switches": sw2, "spawns": spawns2},
        {"name": "CHAOS YARD  ", "grid": g3, "switches": sw3, "spawns": spawns3},
    ]

    # Validate topology of every map!
    for mi, mp in enumerate(maps, 1):
        validate_map(mi, mp)
    return maps


def cell_ports(cell, switches):
    if cell == CELL_EMPTY:
        return set()
    if cell == CELL_H:
        return {DIR_W, DIR_E}
    if cell == CELL_V:
        return {DIR_N, DIR_S}
    if cell == CELL_NE:
        return {DIR_N, DIR_E}
    if cell == CELL_NW:
        return {DIR_N, DIR_W}
    if cell == CELL_SE:
        return {DIR_S, DIR_E}
    if cell == CELL_SW:
        return {DIR_S, DIR_W}
    if cell == CELL_CROSS:
        return {DIR_N, DIR_E, DIR_S, DIR_W}
    if cell & 0x40:
        return {DIR_N, DIR_S} if (cell & 1) else {DIR_W, DIR_E}
    if cell & 0x80:
        sid = cell & 7
        _, _, t, b0, b1, _ = switches[sid]
        return {t, b0, b1}
    raise ValueError(f"Unknown cell {cell}")


def validate_map(mi, mp):
    grid = mp["grid"]
    switches = mp["switches"]
    for y in range(10):
        for x in range(16):
            c = grid[y][x]
            ports = cell_ports(c, switches)
            for d in ports:
                nx, ny = x + DX[d], y + DY[d]
                if not (0 <= nx < 16 and 0 <= ny < 10):
                    raise ValueError(f"Map {mi} ({x},{y}) port {d} goes out of bounds!")
                nports = cell_ports(grid[ny][nx], switches)
                if (d ^ 2) not in nports:
                    raise ValueError(
                        f"Map {mi} ({x},{y}) port {d} not reciprocated by ({nx},{ny}) cell={grid[ny][nx]:02X}"
                    )
    # Check spawns
    for si, (sx, sy, sdir, scol) in enumerate(mp["spawns"]):
        c = grid[sy][sx]
        ports = cell_ports(c, switches)
        if sdir not in ports or (sdir ^ 2) not in ports:
            raise ValueError(f"Map {mi} spawn {si} ({sx},{sy}) dir={sdir} invalid on cell {c:02X}")


def fmt_db(vals, per_line=16):
    lines = []
    for i in range(0, len(vals), per_line):
        chunk = vals[i:i + per_line]
        lines.append("    DB " + ",".join(f"${v:02X}" for v in chunk))
    return "\n".join(lines)


def write_data_asm(out_path):
    tiles = build_tiles()
    sprites = build_sprites()
    maps = build_maps()

    pat_bytes = []
    col_bytes = []
    for pat, col in tiles:
        pat_bytes.extend(pat)
        col_bytes.extend(col)

    spr_bytes = []
    for sp in sprites:
        spr_bytes.extend(sp)

    lines = [
        "; Auto-generated by tools/gen_data.py - DO NOT EDIT MANUALLY",
        "",
        "TILE_PATTERNS:",
        fmt_db(pat_bytes, 16),
        "",
        "TILE_COLORS:",
        fmt_db(col_bytes, 16),
        "",
        "SPRITE_PATTERNS:",
        fmt_db(spr_bytes, 16),
        "",
        "MAP_NAMES:",
    ]
    for mp in maps:
        lines.append(f'    DB "{mp["name"]}"')

    lines.append("")
    lines.append("MAP_PTRS:")
    for i in range(len(maps)):
        lines.append(f"    DW MAP_{i}_DATA")

    for i, mp in enumerate(maps):
        lines.append("")
        lines.append(f"MAP_{i}_DATA:")
        # 160 bytes grid
        flat = [mp["grid"][y][x] for y in range(10) for x in range(16)]
        lines.append(fmt_db(flat, 16))
        # 8 switches x 6 bytes = 48 bytes: x, y, trunk, b0, b1, init_state
        sw_flat = []
        for (x, y, t, b0, b1, st) in mp["switches"]:
            sw_flat.extend([x, y, t, b0, b1, st])
        lines.append(f"MAP_{i}_SWITCHES:")
        lines.append(fmt_db(sw_flat, 12))
        # 6 spawns x 4 bytes = 24 bytes: x, y, dir, color
        sp_flat = []
        for (x, y, d, col) in mp["spawns"]:
            sp_flat.extend([x, y, d, col])
        lines.append(f"MAP_{i}_SPAWNS:")
        lines.append(fmt_db(sp_flat, 12))
        # Station table: 1 byte count + 4 x 3 bytes (gx, gy, color) = 13 bytes
        stns = []
        for sy in range(10):
            for sx in range(16):
                cell = mp["grid"][sy][sx]
                if cell & 0x40:
                    stns.append((sx, sy, (cell >> 1) & 3))
        stn_flat = [len(stns)]
        for k in range(4):
            if k < len(stns):
                stn_flat.extend(stns[k])
            else:
                stn_flat.extend([0, 0, 0])
        lines.append(f"MAP_{i}_STATIONS:")
        lines.append(fmt_db(stn_flat, 13))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated {out_path}: {len(pat_bytes)}B patterns, {len(col_bytes)}B colors, {len(spr_bytes)}B sprites, {len(maps)} verified maps.")


if __name__ == "__main__":
    os.makedirs("src", exist_ok=True)
    write_data_asm("src/data.asm")
