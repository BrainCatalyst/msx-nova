#!/usr/bin/env python3
"""
PJ06 Falling Puzzle Asset Pipeline (Tetris & Dr. Mario)
Generates Bank 0+1 8x8 tile patterns & per-line colors for MSX1 SCREEN 2:
  - tet_pgt.bin / tet_pct.bin (7 colored bevel blocks + ghost + wall + panel frame)
  - drm_pgt.bin / drm_pct.bin (3 colored animated viruses + 3 colored capsule halves/L/R/T/B + bottle)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "puzzle_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def rows_to_bytes(grid):
    out = []
    for r in grid:
        b = 0
        for x, v in enumerate(r):
            if v: b |= (1 << (7 - x))
        out.append(b)
    return tuple(out)

def solid_col(fg, bg=1):
    return tuple([(fg << 4) | bg] * 8)

def per_line_col(fgs, bg=1):
    return tuple([(c << 4) | bg for c in fgs])

# =========================================================
# SHARED FRAME & BG TILES
# =========================================================
T_EMPTY = (0,0,0,0,0,0,0,0)
T_GRID  = rows_to_bytes([[0]*8,[0]*8,[0]*8,[0,0,0,1,0,0,0,0],[0]*8,[0]*8,[0]*8,[0]*8])
T_WALL  = rows_to_bytes([
    [1,1,1,1,1,1,1,0],
    [1,0,0,0,0,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,0,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,0,0,0,0,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
])
T_BLOCK = rows_to_bytes([
    [1,1,1,1,1,1,1,0],
    [1,1,0,0,0,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,0,0,0,1,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
])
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
T_BOX_H = rows_to_bytes([[0]*8,[0]*8,[0]*8,[1,1,1,1,1,1,1,1],[0]*8,[0]*8,[0]*8,[0]*8])
T_BOX_V = rows_to_bytes([[0,0,0,1,0,0,0,0]]*8)
T_BOX_TL= rows_to_bytes([[0]*8,[0]*8,[0]*8,[0,0,0,1,1,1,1,1],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0]])
T_BOX_TR= rows_to_bytes([[0]*8,[0]*8,[0]*8,[1,1,1,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0]])
T_BOX_BL= rows_to_bytes([[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,1,1,1,1],[0]*8,[0]*8,[0]*8,[0]*8])
T_BOX_BR= rows_to_bytes([[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,1,0,0,0,0],[1,1,1,1,0,0,0,0],[0]*8,[0]*8,[0]*8,[0]*8])

# =========================================================
# 1. TETRIS TILES
#    0: Empty, 1: Well Grid Dot, 2: Wall
#    3..9: 7 Tetromino Colored Blocks (I=Cyan, O=Yel, T=Mag, S=Grn, Z=Red, J=Blue, L=Org/DkYel)
#    10: Ghost Piece, 11..16: Panel Box Borders
# =========================================================
tet_pgt = bytearray(2048); tet_pct = bytearray(2048)
tet_defs = [
    (0,  T_EMPTY,  solid_col(14)),
    (1,  T_GRID,   solid_col(4)),   # Subtle dark blue grid dot
    (2,  T_WALL,   solid_col(14)),  # Gray well border
    (3,  T_BLOCK,  solid_col(7)),   # I: Cyan
    (4,  T_BLOCK,  solid_col(11)),  # O: Yellow
    (5,  T_BLOCK,  solid_col(13)),  # T: Magenta
    (6,  T_BLOCK,  solid_col(3)),   # S: Light Green
    (7,  T_BLOCK,  solid_col(9)),   # Z: Light Red
    (8,  T_BLOCK,  solid_col(5)),   # J: Light Blue
    (9,  T_BLOCK,  solid_col(10)),  # L: Dark Yellow
    (10, T_GHOST,  solid_col(14)),  # Ghost piece outline
    (11, T_BOX_H,  solid_col(14)),
    (12, T_BOX_V,  solid_col(14)),
    (13, T_BOX_TL, solid_col(14)),
    (14, T_BOX_TR, solid_col(14)),
    (15, T_BOX_BL, solid_col(14)),
    (16, T_BOX_BR, solid_col(14)),
]
for tid, bits, cols in tet_defs:
    tet_pgt[tid*8:(tid+1)*8] = bytes(bits)
    tet_pct[tid*8:(tid+1)*8] = bytes(cols)

with open(os.path.join(OUT_DIR, "tet_pgt.bin"), "wb") as f: f.write(tet_pgt)
with open(os.path.join(OUT_DIR, "tet_pct.bin"), "wb") as f: f.write(tet_pct)

# =========================================================
# 2. DR. MARIO TILES
#    0: Empty, 1: Bottle Grid Dot, 2: Bottle Wall
#    3: Red Virus, 4: Yellow Virus, 5: Cyan Virus
#    6: Red Capsule, 7: Yellow Capsule, 8: Cyan Capsule
#    9: Pop Spark (match clear flash!)
#    11..16: Panel Box Borders
# =========================================================
T_VIRUS = rows_to_bytes([
    [0,1,0,0,0,0,1,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,0,1,1,0,1,0],
    [0,1,1,0,0,1,1,0],
    [1,0,0,0,0,0,0,1],
])
T_CAPS = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,1,1,1],
    [1,1,0,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
])
T_POP = rows_to_bytes([
    [1,0,0,1,0,0,0,1],
    [0,1,0,1,0,0,1,0],
    [0,0,1,0,1,1,0,0],
    [1,1,0,0,0,0,1,1],
    [0,0,1,1,0,1,0,0],
    [0,1,0,0,1,0,1,0],
    [1,0,0,0,1,0,0,1],
    [0,0,0,0,0,0,0,0],
])

drm_pgt = bytearray(2048); drm_pct = bytearray(2048)
drm_defs = [
    (0,  T_EMPTY,  solid_col(14)),
    (1,  T_GRID,   solid_col(4)),
    (2,  T_WALL,   solid_col(14)),
    (3,  T_VIRUS,  solid_col(8)),   # Red Virus
    (4,  T_VIRUS,  solid_col(11)),  # Yellow Virus
    (5,  T_VIRUS,  solid_col(7)),   # Cyan Virus
    (6,  T_CAPS,   solid_col(9)),   # Red Capsule
    (7,  T_CAPS,   solid_col(11)),  # Yellow Capsule
    (8,  T_CAPS,   solid_col(7)),   # Cyan Capsule
    (9,  T_POP,    solid_col(15)),  # Clear Flash
    (11, T_BOX_H,  solid_col(14)),
    (12, T_BOX_V,  solid_col(14)),
    (13, T_BOX_TL, solid_col(14)),
    (14, T_BOX_TR, solid_col(14)),
    (15, T_BOX_BL, solid_col(14)),
    (16, T_BOX_BR, solid_col(14)),
]
for tid, bits, cols in drm_defs:
    drm_pgt[tid*8:(tid+1)*8] = bytes(bits)
    drm_pct[tid*8:(tid+1)*8] = bytes(cols)

with open(os.path.join(OUT_DIR, "drm_pgt.bin"), "wb") as f: f.write(drm_pgt)
with open(os.path.join(OUT_DIR, "drm_pct.bin"), "wb") as f: f.write(drm_pct)
print("Generated Falling Puzzle assets in", OUT_DIR)
