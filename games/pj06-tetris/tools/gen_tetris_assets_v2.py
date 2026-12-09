#!/usr/bin/env python3
"""
PJ06-TETRIS V2 Asset Pipeline
Generates MSX1 TMS9918A SCREEN 2 assets for V2 (leaving V1 untouched):
  1. build/assets/tet_v2_pgt.bin / tet_v2_pct.bin (2048B each):
       0: Empty Black
       1: Well Subtle Micro-Grid Dot
       2: Well Left Metallic Bezel Wall
       3..9: 7 Guideline 3D-Shaded Jewel Blocks (per-scanline highlight/body/bevel)
       10: Crisp Ghost Piece Outline
       11..16: Standard Silver Box Borders (HOLD, NEXT 2, NEXT 3)
       17: Lock-Delay Flash Block (Glowing White)
       18: Used-HOLD Dimmed Block (Shaded Gray)
       19: Well Right Metallic Bezel Wall
       20: Well Bottom Metallic Bezel Floor
       21: Well Bottom-Left Metallic Corner
       22: Well Bottom-Right Metallic Corner
       23: Well Top-Left Metallic End-Cap
       24: Well Top-Right Metallic End-Cap
       25..30: Highlighted Cyan/White NEXT-1 Box Borders
       31: Pause Privacy-Curtain Lattice Tile
       192..209: 3D-Shaded +4px Half-Shifted Mini-Blocks (T,S,Z,J,L,DIM x 3 shapes)
       210..213: 3D-Shaded +4px Vertically Centered I-Piece Mini-Blocks (Cyan & Gray)
       214..219: Centered "P A U S E D" Well Overlay Tiles
  2. build/assets/title_v2_pgt0.bin / title_v2_pct0.bin (2048B each):
       Full 256x64px (Bank 0, tiles 0..255) Ornate Multi-Color 3D "TETRIS" Title Banner
"""
import os
import struct
import zlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "build", "assets")
os.makedirs(OUT_DIR, exist_ok=True)

TMS_PAL = [
    (0,0,0), (0,0,0), (33,200,66), (94,220,120), (84,85,237), (125,118,252),
    (212,82,77), (66,235,245), (252,85,84), (255,121,120), (212,193,84),
    (230,206,128), (33,176,59), (201,91,186), (204,204,204), (255,255,255),
]

def rows_to_bytes(grid):
    out = []
    for r in grid:
        b = 0
        for x, v in enumerate(r):
            if v:
                b |= (1 << (7 - x))
        out.append(b)
    return tuple(out)

def solid_col(fg, bg=1):
    return tuple([(fg << 4) | bg] * 8)

def per_line_col(fgs, bg=1):
    return tuple([(c << 4) | bg for c in fgs])

def jewel_col(hi, mid, lo, bg=1):
    # Per-scanline 3D jewel shading: top specular highlight -> bright body -> deep bottom bevel
    return per_line_col([hi, mid, mid, mid, mid, lo, lo, bg], bg=bg)

def write_png_rgb(path, w, h, buf):
    def chunk(ctype, cdata):
        c = ctype + cdata
        return struct.pack('>I', len(cdata)) + c + struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y*w*3:(y+1)*w*3])
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b''))

# --- Gameplay V2 Tiles ---
T_EMPTY = (0, 0, 0, 0, 0, 0, 0, 0)
T_GRID = T_EMPTY  # Pure black well interior (no blue dots!)

# Sleek Metallic Well Bezel Walls & Corners
T_WALL_L = rows_to_bytes([
    [0,0,1,1,0,1,1,0],
    [0,0,1,0,0,1,1,0],
    [0,0,1,0,1,0,1,0],
    [0,0,1,1,0,1,1,0],
    [0,0,1,0,0,1,1,0],
    [0,0,1,0,1,0,1,0],
    [0,0,1,1,0,1,1,0],
    [0,0,1,0,0,1,1,0],
])
T_WALL_R = rows_to_bytes([
    [0,1,1,0,1,1,0,0],
    [0,1,1,0,0,1,0,0],
    [0,1,0,1,0,1,0,0],
    [0,1,1,0,1,1,0,0],
    [0,1,1,0,0,1,0,0],
    [0,1,0,1,0,1,0,0],
    [0,1,1,0,1,1,0,0],
    [0,1,1,0,0,1,0,0],
])
T_WALL_B = rows_to_bytes([
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,0,1,0,0,0,1,0],
    [1,1,0,1,1,1,0,1],
    [1,1,1,1,1,1,1,1],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
T_WALL_BL = rows_to_bytes([
    [0,0,1,0,0,1,1,1],
    [0,0,1,0,0,1,1,1],
    [0,0,1,0,1,0,0,0],
    [0,0,1,1,0,1,1,1],
    [0,0,1,1,1,1,1,1],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
T_WALL_BR = rows_to_bytes([
    [1,1,1,0,0,1,0,0],
    [1,1,1,0,0,1,0,0],
    [0,0,0,1,0,1,0,0],
    [1,1,1,0,1,1,0,0],
    [1,1,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
T_WALL_TL = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,1,1,1,1,1,0],
    [0,0,1,1,1,1,1,0],
    [0,0,1,0,0,1,1,0],
    [0,0,1,0,1,0,1,0],
    [0,0,1,1,0,1,1,0],
])
T_WALL_TR = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,0,0],
    [0,1,1,1,1,1,0,0],
    [0,1,1,0,0,1,0,0],
    [0,1,0,1,0,1,0,0],
    [0,1,1,0,1,1,0,0],
])

WALL_COL_V = per_line_col([15, 14, 7, 14, 14, 4, 15, 14])
WALL_COL_B = per_line_col([15, 7, 4, 14, 14, 1, 1, 1])
WALL_COL_T = per_line_col([1, 1, 1, 15, 7, 14, 4, 15])

# Classic Clean V1 Tetromino Block (flat solid Guideline colors, crisp & readable)
T_BLOCK_GRID = [
    [1,1,1,1,1,1,1,0],
    [1,1,0,0,0,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,0,0,0,1,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
]
T_BLOCK = rows_to_bytes(T_BLOCK_GRID)

T_GHOST = rows_to_bytes([
    [1,1,0,0,0,1,1,0],
    [1,0,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [1,0,0,0,0,0,1,0],
    [1,1,0,0,0,1,1,0],
    [0,0,0,0,0,0,0,0],
])

# Frameless Pure-Black Cutout Window on Dark-Blue Panel (3px black margin, NO border lines!)
T_BOX_TOP = rows_to_bytes([[0]*8]*8)
T_BOX_BOT = rows_to_bytes([[0]*8]*8)
T_BOX_VL  = rows_to_bytes([[0,0,0,0,0,1,1,1]] * 8)
T_BOX_VR  = rows_to_bytes([[1,1,1,0,0,0,0,0]] * 8)
T_BOX_TL  = rows_to_bytes([[0]*8]*5 + [[0,0,0,0,0,1,1,1]]*3)
T_BOX_TR  = rows_to_bytes([[0]*8]*5 + [[1,1,1,0,0,0,0,0]]*3)
T_BOX_BL  = rows_to_bytes([[0,0,0,0,0,1,1,1]]*3 + [[0]*8]*5)
T_BOX_BR  = rows_to_bytes([[1,1,1,0,0,0,0,0]]*3 + [[0]*8]*5)

T_LOCK_FLASH = rows_to_bytes([
    [1,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,0],
    [1,1,0,0,0,1,1,0],
    [1,1,0,1,0,1,1,0],
    [1,1,0,0,0,1,1,0],
    [1,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
])
T_HOLD_DIM_GRID = [
    [1,1,1,1,1,1,1,0],
    [1,0,0,0,0,0,1,0],
    [1,0,1,0,1,0,1,0],
    [1,0,0,1,0,0,1,0],
    [1,0,1,0,1,0,1,0],
    [1,0,0,0,0,0,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
]
T_HOLD_DIM = rows_to_bytes(T_HOLD_DIM_GRID)

T_PAUSE_CURTAIN = rows_to_bytes([
    [1,0,0,0,1,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,1,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [1,0,0,0,1,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,1,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
])

PAUSE_LETTERS = {
    'P': [
        [1,1,1,1,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,1,1,1,0,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0],
    ],
    'A': [
        [0,0,1,1,0,0,0,0],
        [0,1,1,1,1,0,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,1,1,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [0,0,0,0,0,0,0,0],
    ],
    'U': [
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [0,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,0],
    ],
    'S': [
        [0,1,1,1,1,1,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0],
        [0,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,0,0],
        [0,0,0,0,1,1,0,0],
        [1,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,0],
    ],
    'E': [
        [1,1,1,1,1,1,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,1,1,1,0,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0],
        [1,1,1,1,1,1,0,0],
        [0,0,0,0,0,0,0,0],
    ],
    'D': [
        [1,1,1,1,1,0,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,0,0,1,1,0,0],
        [1,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,0],
    ],
}

def make_half_shifted(grid):
    half_r = rows_to_bytes([[0,0,0,0] + r[:4] for r in grid])
    half_l = rows_to_bytes([r[4:] + [0,0,0,0] for r in grid])
    half_b = rows_to_bytes([r[4:] + r[:4] for r in grid])
    return half_r, half_l, half_b

def make_vert_centered(grid):
    top = rows_to_bytes([[0]*8]*4 + grid[:4])
    bot = rows_to_bytes(grid[4:] + [[0]*8]*4)
    return top, bot

def make_vert_centered_cols(hi, mid, lo, bg=1):
    # Top tile has rows 0..3 empty, rows 4..7 = block rows 0..3 (hi, mid, mid, mid)
    top_c = per_line_col([bg, bg, bg, bg, hi, mid, mid, mid], bg=bg)
    # Bot tile has rows 0..3 = block rows 4..7 (mid, lo, lo, bg), rows 4..7 empty
    bot_c = per_line_col([mid, lo, lo, bg, bg, bg, bg, bg], bg=bg)
    return top_c, bot_c

def generate_gameplay_tiles():
    tet_pgt = bytearray(2048)
    tet_pct = bytearray(2048)

    # Classic Flat V1 Guideline Colors (clean, zero clutter)
    pal_I = solid_col(7)    # Cyan
    pal_O = solid_col(11)   # Yellow
    pal_T = solid_col(13)   # Magenta
    pal_S = solid_col(3)    # Light Green
    pal_Z = solid_col(9)    # Light Red
    pal_J = solid_col(5)    # Light Blue
    pal_L = solid_col(10)   # Dark Yellow
    pal_D = solid_col(14)   # Used-HOLD Gray

    # Frameless black cutout window colors (outer 5px Dark Blue bg=4, inner 3px Black bg=1)
    win_top_c = tuple([0x14]*5 + [0x11]*3)
    win_bot_c = tuple([0x11]*3 + [0x14]*5)
    win_lr_c  = solid_col(1, bg=4)

    tet_defs = [
        (0,  T_EMPTY,         solid_col(14)),
        (1,  T_GRID,          solid_col(1)),
        (2,  T_WALL_L,        WALL_COL_V),
        (3,  T_BLOCK,         pal_I),
        (4,  T_BLOCK,         pal_O),
        (5,  T_BLOCK,         pal_T),
        (6,  T_BLOCK,         pal_S),
        (7,  T_BLOCK,         pal_Z),
        (8,  T_BLOCK,         pal_J),
        (9,  T_BLOCK,         pal_L),
        (10, T_GHOST,         solid_col(14)),
        (11, T_BOX_TOP,       win_top_c),
        (12, T_BOX_VL,        win_lr_c),
        (13, T_BOX_TL,        win_lr_c),
        (14, T_BOX_TR,        win_lr_c),
        (15, T_BOX_BL,        win_lr_c),
        (16, T_BOX_BR,        win_lr_c),
        (17, T_LOCK_FLASH,    solid_col(15)),
        (18, T_HOLD_DIM,      pal_D),
        (19, T_WALL_R,        WALL_COL_V),
        (20, T_WALL_B,        WALL_COL_B),
        (21, T_WALL_BL,       WALL_COL_B),
        (22, T_WALL_BR,       WALL_COL_B),
        (23, T_WALL_TL,       WALL_COL_T),
        (24, T_WALL_TR,       WALL_COL_T),
        (25, T_BOX_TOP,       win_top_c),
        (26, T_BOX_VL,        win_lr_c),
        (27, T_BOX_TL,        win_lr_c),
        (28, T_BOX_TR,        win_lr_c),
        (29, T_BOX_BL,        win_lr_c),
        (30, T_BOX_BR,        win_lr_c),
        (31, T_PAUSE_CURTAIN, solid_col(4)),
    ]

    # Half-shifted (+4px X) V1-style mini-blocks for T, S, Z, J, L + HOLD_DIM (192..209)
    blk_hr, blk_hl, blk_hb = make_half_shifted(T_BLOCK_GRID)
    dim_hr, dim_hl, dim_hb = make_half_shifted(T_HOLD_DIM_GRID)
    shifted_pals = [
        (pal_T, blk_hr, blk_hl, blk_hb),  # 192..194
        (pal_S, blk_hr, blk_hl, blk_hb),  # 195..197
        (pal_Z, blk_hr, blk_hl, blk_hb),  # 198..200
        (pal_J, blk_hr, blk_hl, blk_hb),  # 201..203
        (pal_L, blk_hr, blk_hl, blk_hb),  # 204..206
        (pal_D, dim_hr, dim_hl, dim_hb),  # 207..209
    ]
    tid = 192
    for pal, hr, hl, hb in shifted_pals:
        tet_defs.append((tid,   hr, pal))
        tet_defs.append((tid+1, hl, pal))
        tet_defs.append((tid+2, hb, pal))
        tid += 3

    # Vertically centered (+4px Y) V1-style I-piece mini-blocks (210..213)
    i_top, i_bot = make_vert_centered(T_BLOCK_GRID)
    d_top, d_bot = make_vert_centered(T_HOLD_DIM_GRID)
    tet_defs.append((210, i_top, pal_I))
    tet_defs.append((211, i_bot, pal_I))
    tet_defs.append((212, d_top, pal_D))
    tet_defs.append((213, d_bot, pal_D))

    # Centered "PAUSED" overlay tiles (214..219)
    pause_col = per_line_col([15, 15, 7, 7, 7, 5, 5, 1])
    for idx, ch in enumerate("PAUSED"):
        tet_defs.append((214 + idx, rows_to_bytes(PAUSE_LETTERS[ch]), pause_col))

    # Extended Dark-Blue Panel Fill & Frameless Window Right/Bottom tiles (220..224)
    tet_defs.append((220, T_EMPTY,   solid_col(14, bg=4)))      # Solid Dark-Blue off-board fill
    tet_defs.append((221, T_BOX_VR,  win_lr_c))                 # Frameless Window Right Margin
    tet_defs.append((222, T_BOX_BOT, win_bot_c))                # Frameless Window Bottom Margin
    tet_defs.append((223, T_BOX_VR,  win_lr_c))                 # Frameless Window Right Margin
    tet_defs.append((224, T_BOX_BOT, win_bot_c))                # Frameless Window Bottom Margin

    for t_id, bits, cols in tet_defs:
        tet_pgt[t_id*8:(t_id+1)*8] = bytes(bits)
        tet_pct[t_id*8:(t_id+1)*8] = bytes(cols)

    with open(os.path.join(OUT_DIR, "tet_v2_pgt.bin"), "wb") as f:
        f.write(tet_pgt)
    with open(os.path.join(OUT_DIR, "tet_v2_pct.bin"), "wb") as f:
        f.write(tet_pct)
    print("Generated tet_v2_{pgt,pct}.bin (tiles 0..31 + 192..224)")

# --- Ornate Full-Width 256x64px Bank-0 Title Banner ---
BIG_FONT = {
    'T': [
        "1111111",
        "1111111",
        "..111..",
        "..111..",
        "..111..",
        "..111..",
        "..111..",
    ],
    'E': [
        "1111111",
        "1111111",
        "11.....",
        "111111.",
        "11.....",
        "1111111",
        "1111111",
    ],
    'R': [
        "111111.",
        "11...11",
        "11...11",
        "111111.",
        "11..11.",
        "11...11",
        "11...11",
    ],
    'I': [
        ".11111.",
        ".11111.",
        "..111..",
        "..111..",
        "..111..",
        ".11111.",
        ".11111.",
    ],
    'S': [
        ".111111",
        "1111111",
        "11.....",
        ".11111.",
        ".....11",
        "1111111",
        "111111.",
    ],
}

def generate_title_banner():
    # 256x64 framebuffer (color index 1..15)
    # Every 8x1 cell strictly uses at most 1 foreground color + black (1) bg -> zero attribute clash!
    fb = [[1]*256 for _ in range(64)]

    # 1. Top & Bottom Metallic Frame Rails (rows 2..4 and 58..60)
    for x in range(8, 248):
        fb[2][x] = 7 if (x % 8 != 0) else 15
        fb[3][x] = 15
        fb[4][x] = 4
        fb[58][x] = 4
        fb[59][x] = 15
        fb[60][x] = 7 if (x % 8 != 0) else 15

    # Corner Tetromino Mini-Gems inside cols 0..3 (x=0..31) and 28..31 (x=224..255)
    def draw_gem(gx, gy, hi, mid, lo):
        for dy in range(7):
            c = hi if dy == 0 else (lo if dy >= 5 else mid)
            for dx in range(7):
                if (dy in (0, 6) or dx in (0, 6) or (2 <= dy <= 4 and 2 <= dx <= 4)):
                    fb[gy + dy][gx + dx] = c

    # Left corner gems (T-shape cluster in cols 1..3, x=8..31)
    draw_gem(16, 12, 15, 7, 5)
    draw_gem(8,  20, 15, 7, 5)
    draw_gem(16, 20, 15, 7, 5)
    draw_gem(16, 28, 15, 7, 5)
    # Right corner gems (mirrored in cols 28..30, x=224..247)
    draw_gem(232, 12, 15, 11, 10)
    draw_gem(232, 20, 15, 11, 10)
    draw_gem(240, 20, 15, 11, 10)
    draw_gem(232, 28, 15, 11, 10)

    # 2. Giant 3D Beveled Multi-Color "TETRIS" Logo
    # 6 letters aligned strictly to 4-tile (32px) columns: tx=4..27 (x=32..223)
    # Scale: 4px per pixel horizontally (7*4=28px inside 32px slot, +2px margin), 4px vertically (7*4=28px, y=10..37)
    letters = [
        ('T', 32,  15, 13, 6),   # Magenta
        ('E', 64,  15, 7,  4),   # Cyan
        ('T', 96,  15, 11, 10),  # Yellow
        ('R', 128, 15, 3,  2),   # Green
        ('I', 160, 15, 9,  8),   # Red
        ('S', 192, 15, 5,  4),   # Blue
    ]
    y0 = 10
    for ch, x0, hi, mid, lo in letters:
        pat = BIG_FONT[ch]
        for r in range(7):
            for c in range(7):
                if pat[r][c] == '1':
                    px = x0 + 2 + c * 4
                    py = y0 + r * 4
                    for dy in range(4):
                        # Per-scanline 3D shading across the whole 28px letter height
                        gy = py + dy
                        if dy == 0 and (r == 0 or pat[r-1][c] == '.'):
                            col = hi
                        elif gy >= y0 + 20:
                            col = lo
                        else:
                            col = mid
                        for dx in range(3):  # 3px wide + 1px dark bevel gap for tiled-block texture!
                            fb[gy][px + dx] = col
                        # Subtle inner right highlight if adjacent block filled
                        if c < 6 and pat[r][c+1] == '1' and dy in (1, 2):
                            fb[gy][px + 3] = col

    # 3. Crisp Subtitle Ribbon at y=45..50 using build/assets/font_slim.bin
    font_path = os.path.join(OUT_DIR, "font_slim.bin")
    with open(font_path, "rb") as f:
        font = f.read()
    sub = "PJ06  *  MODERN GUIDELINE  *  MSX1 V2"
    # Measure width
    total_w = sum(font[(ord(ch) - 32) * 8] + 1 for ch in sub) - 1
    cx = (256 - total_w) // 2
    cy = 45
    for ch in sub:
        fi = (ord(ch) - 32) * 8
        w = font[fi]
        for row in range(6):
            bits = font[fi + 1 + row]
            col = 15 if row < 2 else 7
            for b in range(w):
                if bits & (0x80 >> b):
                    fb[cy + row][cx + b] = col
        cx += w + 1

    # Encode 256x64 fb into Bank-0 PGT (2048B) & PCT (2048B), tiles 0..255
    pgt0 = bytearray(2048)
    pct0 = bytearray(2048)
    for ty in range(8):
        for tx in range(32):
            tid = ty * 32 + tx
            for ly in range(8):
                y = ty * 8 + ly
                row_cols = fb[y][tx*8:(tx+1)*8]
                # Pick dominant non-black foreground color
                fgs = [c for c in row_cols if c != 1]
                fg = max(set(fgs), key=fgs.count) if fgs else 14
                bits = 0
                for lx in range(8):
                    if row_cols[lx] != 1:
                        bits |= (1 << (7 - lx))
                pgt0[tid*8 + ly] = bits
                pct0[tid*8 + ly] = (fg << 4) | 1

    with open(os.path.join(OUT_DIR, "title_v2_pgt0.bin"), "wb") as f:
        f.write(pgt0)
    with open(os.path.join(OUT_DIR, "title_v2_pct0.bin"), "wb") as f:
        f.write(pct0)

    # Render 2x preview PNG of Bank-0 banner
    W, H = 512, 128
    buf = bytearray(W * H * 3)
    for y in range(64):
        for x in range(256):
            r, g, b = TMS_PAL[fb[y][x]]
            for dy in range(2):
                off0 = (y*2 + dy) * W * 3
                for dx in range(2):
                    off = off0 + (x*2 + dx) * 3
                    buf[off]=r; buf[off+1]=g; buf[off+2]=b
    write_png_rgb(os.path.join(BASE_DIR, "build", "preview_v2_banner.png"), W, H, buf)
    print("Generated title_v2_{pgt0,pct0}.bin + preview_v2_banner.png")

if __name__ == "__main__":
    generate_gameplay_tiles()
    generate_title_banner()
