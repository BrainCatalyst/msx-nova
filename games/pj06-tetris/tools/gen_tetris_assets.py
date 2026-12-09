#!/usr/bin/env python3
"""
PJ06-TETRIS Asset Pipeline (Phase 4)
Generates 8x8 tile patterns & per-line colors for MSX1 SCREEN 2:
  - build/assets/tet_pgt.bin / tet_pct.bin:
      0: Empty, 1: Well Grid Dot, 2: Wall
      3..9: 7 Guideline Tetromino Colored Blocks (I, O, T, S, Z, J, L)
      10: Ghost Piece, 11..16: Panel Box Borders
      17: Lock-Delay Warning Flash Block (White)
      18: Used-HOLD Dimmed Block (Gray)
      192..209: Half-pixel (+4px) shifted mini-blocks for centered 3-wide pieces
                (6 colors: T, S, Z, J, L, HOLD_DIM x 3 shapes: HALF_R, HALF_L, HALF_BOTH)
      210..213: Vertically centered (+4px) I-piece mini-blocks
                (I_TOP, I_BOT in Cyan; I_TOP_DIM, I_BOT_DIM in Gray)
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "build", "assets")
os.makedirs(OUT_DIR, exist_ok=True)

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

T_EMPTY = (0, 0, 0, 0, 0, 0, 0, 0)
T_GRID = T_EMPTY  # Pure black well interior (no blue dots!)
T_WALL = rows_to_bytes([
    [1,1,1,1,1,1,1,0],
    [1,0,0,0,0,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,0,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,0,0,0,0,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
])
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
    [1,0,1,0,1,0,1,0],
    [0,0,0,0,0,0,0,0],
    [1,0,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [1,0,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [1,0,1,0,1,0,1,0],
    [0,0,0,0,0,0,0,0],
])
T_BOX_H  = rows_to_bytes([[0]*8, [0]*8, [0]*8, [1,1,1,1,1,1,1,1], [0]*8, [0]*8, [0]*8, [0]*8])
T_BOX_V  = rows_to_bytes([[0,0,0,1,0,0,0,0]] * 8)
T_BOX_TL = rows_to_bytes([[0]*8, [0]*8, [0]*8, [0,0,0,1,1,1,1,1], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0]])
T_BOX_TR = rows_to_bytes([[0]*8, [0]*8, [0]*8, [1,1,1,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0]])
T_BOX_BL = rows_to_bytes([[0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,1,1,1,1], [0]*8, [0]*8, [0]*8, [0]*8])
T_BOX_BR = rows_to_bytes([[0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,0,0,0,0], [1,1,1,1,0,0,0,0], [0]*8, [0]*8, [0]*8, [0]*8])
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

def make_half_shifted(grid):
    # Returns (HALF_R, HALF_L, HALF_BOTH) for +4px horizontal shift
    half_r = rows_to_bytes([[0,0,0,0] + r[:4] for r in grid])
    half_l = rows_to_bytes([r[4:] + [0,0,0,0] for r in grid])
    half_b = rows_to_bytes([r[4:] + r[:4] for r in grid])
    return half_r, half_l, half_b

def make_vert_centered(grid):
    # Returns (TOP, BOT) for +4px vertical shift across 2 rows
    top = rows_to_bytes([[0]*8]*4 + grid[:4])
    bot = rows_to_bytes(grid[4:] + [[0]*8]*4)
    return top, bot

def generate():
    tet_pgt = bytearray(2048)
    tet_pct = bytearray(2048)
    tet_defs = [
        (0,  T_EMPTY,      solid_col(14)),
        (1,  T_GRID,       solid_col(1)),   # Pure black well interior
        (2,  T_WALL,       solid_col(14)),  # Gray well border
        (3,  T_BLOCK,      solid_col(7)),   # I: Cyan
        (4,  T_BLOCK,      solid_col(11)),  # O: Yellow
        (5,  T_BLOCK,      solid_col(13)),  # T: Magenta
        (6,  T_BLOCK,      solid_col(3)),   # S: Light Green
        (7,  T_BLOCK,      solid_col(9)),   # Z: Light Red
        (8,  T_BLOCK,      solid_col(5)),   # J: Light Blue
        (9,  T_BLOCK,      solid_col(10)),  # L: Dark Yellow
        (10, T_GHOST,      solid_col(14)),  # Ghost piece outline
        (11, T_BOX_H,      solid_col(14)),
        (12, T_BOX_V,      solid_col(14)),
        (13, T_BOX_TL,     solid_col(14)),
        (14, T_BOX_TR,     solid_col(14)),
        (15, T_BOX_BL,     solid_col(14)),
        (16, T_BOX_BR,     solid_col(14)),
        (17, T_LOCK_FLASH, solid_col(15)),  # Lock-Delay warning flash (White)
        (18, T_HOLD_DIM,   solid_col(14)),  # Used-HOLD dimmed block (Gray)
    ]

    # Half-shifted (+4px X) tiles for 3-wide pieces (T, S, Z, J, L) + HOLD_DIM
    blk_hr, blk_hl, blk_hb = make_half_shifted(T_BLOCK_GRID)
    dim_hr, dim_hl, dim_hb = make_half_shifted(T_HOLD_DIM_GRID)
    # Index 0..4 = T(13), S(3), Z(9), J(5), L(10), Index 5 = DIM(14)
    shifted_colors = [
        (13, blk_hr, blk_hl, blk_hb),  # 192..194: T (Magenta)
        (3,  blk_hr, blk_hl, blk_hb),  # 195..197: S (Light Green)
        (9,  blk_hr, blk_hl, blk_hb),  # 198..200: Z (Light Red)
        (5,  blk_hr, blk_hl, blk_hb),  # 201..203: J (Light Blue)
        (10, blk_hr, blk_hl, blk_hb),  # 204..206: L (Dark Yellow)
        (14, dim_hr, dim_hl, dim_hb),  # 207..209: HOLD_DIM (Gray)
    ]
    tid = 192
    for fg, hr, hl, hb in shifted_colors:
        tet_defs.append((tid,   hr, solid_col(fg)))
        tet_defs.append((tid+1, hl, solid_col(fg)))
        tet_defs.append((tid+2, hb, solid_col(fg)))
        tid += 3

    # Vertically centered (+4px Y) tiles for I-piece (Cyan & Gray)
    i_top, i_bot = make_vert_centered(T_BLOCK_GRID)
    d_top, d_bot = make_vert_centered(T_HOLD_DIM_GRID)
    tet_defs.append((210, i_top, solid_col(7)))
    tet_defs.append((211, i_bot, solid_col(7)))
    tet_defs.append((212, d_top, solid_col(14)))
    tet_defs.append((213, d_bot, solid_col(14)))

    for t_id, bits, cols in tet_defs:
        tet_pgt[t_id*8:(t_id+1)*8] = bytes(bits)
        tet_pct[t_id*8:(t_id+1)*8] = bytes(cols)

    with open(os.path.join(OUT_DIR, "tet_pgt.bin"), "wb") as f:
        f.write(tet_pgt)
    with open(os.path.join(OUT_DIR, "tet_pct.bin"), "wb") as f:
        f.write(tet_pct)
    print("Generated Tetris Phase 4 assets (tiles 0..18 + 192..213) in", OUT_DIR)

if __name__ == "__main__":
    generate()
