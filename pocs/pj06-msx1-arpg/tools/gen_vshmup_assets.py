#!/usr/bin/env python3
"""
PJ06 Vertical SHMUP Asset & 8-Phase (1px) Vertical Shift Pipeline
Generates:
  - vshmup_sprites.bin (16 x 8x8 sprites: ships, bell, shots, bombs, enemies, spark)
  - map_starforce.bin (32x64? No: 20 cols padded to 32B/row x 64 rows = 2048B for fast <<5 indexing!)
  - map_twinbee.bin (32B/row x 64 rows = 2048B, active cols 0..19)
  - sf1_{pgt,pct,vlut}.bin (Star Force 1px / 8-phase vertical scroll, <= 256 patterns!)
  - tb1_{pgt,pct,vlut}.bin (TwinBee 1px / 8-phase vertical scroll, <= 256 patterns!)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "vshmup_assets")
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
# 1. 8x8 SHMUP SPRITES (16 x 8 bytes = 128 bytes)
# =========================================================
SPR_SHIP_SF = rows_to_bytes([
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [1,0,1,0,0,1,0,1],
    [0,0,1,0,0,1,0,0],
])
SPR_SHIP_TB = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,1,1,1,1,1,1],
    [1,0,1,1,1,1,0,1],
    [1,0,1,1,1,1,0,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,0,0,1,0,0],
    [0,1,1,0,0,1,1,0],
])
SPR_SHOT_1 = rows_to_bytes([
    [0,0,1,0,0,1,0,0],
    [0,0,1,0,0,1,0,0],
    [0,0,1,0,0,1,0,0],
    [0,0,1,0,0,1,0,0],
    [0,0,1,0,0,1,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_SHOT_2 = rows_to_bytes([
    [0,1,0,1,1,0,1,0],
    [0,1,0,1,1,0,1,0],
    [0,1,0,1,1,0,1,0],
    [0,1,0,1,1,0,1,0],
    [0,1,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_BOMB = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,1,1,1,0],
    [0,1,1,1,1,1,1,0],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_BELL = rows_to_bytes([
    [0,0,0,1,1,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,1,1,1,0],
    [0,1,1,0,1,1,1,0],
    [0,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,1],
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_EN_0 = rows_to_bytes([
    [1,0,0,1,1,0,0,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,1,0,1,1,0,1,0],
    [1,0,0,1,1,0,0,1],
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_EN_1 = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,0,1,1,0,1,0],
    [1,1,1,1,1,1,1,1],
    [1,0,1,0,0,1,0,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,0,0,1,0,0],
    [0,1,0,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
])
SPR_EN_2 = rows_to_bytes([
    [0,0,0,1,1,0,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,0,0,1,0,0],
    [0,1,0,1,1,0,1,0],
    [0,0,0,0,0,0,0,0],
])
SPR_EBULLET = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_SPARK = rows_to_bytes([
    [1,0,0,1,0,0,0,1],
    [0,1,0,1,0,0,1,0],
    [0,0,1,0,1,1,0,0],
    [1,1,0,0,0,0,1,1],
    [0,0,1,1,0,1,0,0],
    [0,1,0,0,1,0,1,0],
    [1,0,0,0,1,0,0,1],
    [0,0,0,0,0,0,0,0],
])
SPR_BARRIER = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,0,0,0,0,1,0],
    [1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,1],
    [0,1,0,0,0,0,1,0],
    [0,0,1,1,1,1,0,0],
])
SPR_ICON_SHIP = SPR_SHIP_SF
SPR_ICON_BELL = SPR_BELL
SPR_ICON_CORE = rows_to_bytes([
    [0,1,1,1,1,1,1,0],
    [1,0,0,1,1,0,0,1],
    [1,0,1,1,1,1,0,1],
    [1,1,1,0,0,1,1,1],
    [1,1,1,0,0,1,1,1],
    [1,0,1,1,1,1,0,1],
    [1,0,0,1,1,0,0,1],
    [0,1,1,1,1,1,1,0],
])
SPR_ICON_BOMB = SPR_BOMB

sprites = [
    SPR_SHIP_SF, SPR_SHIP_TB, SPR_SHOT_1, SPR_SHOT_2,
    SPR_BOMB, SPR_BELL, SPR_EN_0, SPR_EN_1,
    SPR_EN_2, SPR_EBULLET, SPR_SPARK, SPR_BARRIER,
    SPR_ICON_SHIP, SPR_ICON_BELL, SPR_ICON_CORE, SPR_ICON_BOMB
]
with open(os.path.join(OUT_DIR, "vshmup_sprites.bin"), "wb") as f:
    for sp in sprites: f.write(bytes(sp))

# =========================================================
# 2. TILES FOR STAR FORCE (SF) & TWINBEE (TB)
#    Static bezel tiles placed at indices 253, 254, 255!
# =========================================================
T_EMPTY = (0,0,0,0,0,0,0,0)
T_STAR  = rows_to_bytes([[0]*8,[0]*8,[0]*8,[0,0,0,1,0,0,0,0],[0]*8,[0]*8,[0]*8,[0]*8])
T_SF_PANEL = rows_to_bytes([
    [1,1,1,1,1,1,1,0],
    [1,0,0,0,0,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,1,0,1,0,1,0],
    [1,0,1,1,1,0,1,0],
    [1,0,0,0,0,0,1,0],
    [1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
])
T_SF_RIDGE = rows_to_bytes([
    [1,1,1,1,1,1,1,1],
    [0,1,0,1,0,1,0,1],
    [1,1,1,1,1,1,1,1],
    [0,0,1,1,1,1,0,0],
    [0,0,1,1,1,1,0,0],
    [1,1,1,1,1,1,1,1],
    [1,0,1,0,1,0,1,0],
    [1,1,1,1,1,1,1,1],
])
T_SF_GRID = rows_to_bytes([
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
])
T_SF_CORE = SPR_ICON_CORE
T_CRATER = rows_to_bytes([
    [0,0,1,0,0,1,0,0],
    [0,1,0,0,0,0,1,0],
    [1,0,0,1,1,0,0,1],
    [0,0,1,0,0,1,0,0],
    [0,0,1,0,0,1,0,0],
    [1,0,0,1,1,0,0,1],
    [0,1,0,0,0,0,1,0],
    [0,0,1,0,0,1,0,0],
])

# TwinBee Tiles
T_WAVE = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,1,1,0,0,1,1,0],
    [1,0,0,1,1,0,0,1],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,1,1,0,0,1,1],
    [0,1,0,0,1,1,0,0],
    [0,0,0,0,0,0,0,0],
])
T_ISLAND = rows_to_bytes([
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [1,0,1,1,1,1,0,1],
    [1,1,1,0,0,1,1,1],
    [1,1,1,1,1,1,1,1],
    [1,0,1,1,1,1,0,1],
    [0,1,1,1,1,1,1,0],
])
T_CLOUD = rows_to_bytes([
    [0,0,1,1,1,0,0,0],
    [0,1,1,1,1,1,0,0],
    [1,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
])
T_CANNON = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
])

# Static side bezel tiles (indices 253, 254, 255)
T_BEZEL_L = rows_to_bytes([[0,0,0,0,0,1,1,0]]*8)
T_BEZEL_R = rows_to_bytes([[0,1,1,0,0,0,0,0]]*8)
T_BEZEL_BG = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,1,0,0,0,1,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,1,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])

SF_TILES = [
    (T_EMPTY,    solid_col(14)), # 0: space
    (T_STAR,     solid_col(14)), # 1: star
    (T_SF_PANEL, solid_col(4)),  # 2: floating continent panel (dark blue)
    (T_SF_RIDGE, solid_col(14)), # 3: continent ridge (gray)
    (T_SF_GRID,  solid_col(5)),  # 4: energy conduit (light blue)
    (T_SF_CORE,  per_line_col([11,11,9,9,9,9,11,11])), # 5: destructible core (gold/red!)
    (T_CRATER,   solid_col(6)),  # 6: crater (dark red)
]

TB_TILES = [
    (T_EMPTY,    solid_col(14)), # 0: sky/sea
    (T_WAVE,     solid_col(4)),  # 1: ocean wave (dark blue)
    (T_ISLAND,   solid_col(12)), # 2: green island
    (T_SF_RIDGE, solid_col(14)), # 3: stone bridge/shore
    (T_CLOUD,    solid_col(15)), # 4: shootable white cloud (spawns Bell!)
    (T_CANNON,   per_line_col([11,9,9,9,9,9,11,11])), # 5: ground cannon (bomb target!)
    (T_CRATER,   solid_col(14)), # 6: bomb crater
]

# =========================================================
# 3. BUILD 64-ROW LOOPING VERTICAL MAPS (32 bytes/row, active cols 0..19)
# =========================================================
def build_sf_map():
    m = [[0]*32 for _ in range(64)]
    for y in range(64):
        # Floating continent strips with trenches & cores!
        for x in range(20):
            if 4 <= y <= 26 and 3 <= x <= 16:
                m[y][x] = 2
            elif 34 <= y <= 58 and (2 <= x <= 8 or 11 <= x <= 17):
                m[y][x] = 2
        # Ridges & conduits
        if y in (4, 26):
            for x in range(3, 17): m[y][x] = 3
        if y in (34, 58):
            for x in range(2, 9): m[y][x] = 3
            for x in range(11, 18): m[y][x] = 3
        if 6 <= y <= 24:
            m[y][9] = 4; m[y][10] = 4
        # Destructible Gold/Red Ground Cores (5) on continent!
        if y in (10, 18, 22):
            m[y][5] = 5; m[y][14] = 5
        if y in (40, 48, 54):
            m[y][5] = 5; m[y][14] = 5
    # Stars only in open space with empty vertical neighbors!
    for y in range(64):
        yn = (y + 1) % 64; yp = (y - 1) % 64
        for x in range(20):
            if m[y][x]==0 and m[yn][x]==0 and m[yp][x]==0 and (x*7 + y*11) % 13 == 0:
                m[y][x] = 1
    return m

def build_tb_map():
    m = [[0]*32 for _ in range(64)]
    # Islands
    for y in range(64):
        for x in range(20):
            if 8 <= y <= 20 and 2 <= x <= 7: m[y][x] = 2
            if 26 <= y <= 40 and 12 <= x <= 17: m[y][x] = 2
            if 46 <= y <= 58 and 5 <= x <= 14: m[y][x] = 2
        # Ground cannons (5) on islands
        if y in (12, 16): m[y][4] = 5
        if y in (30, 36): m[y][14] = 5
        if y in (50, 54): m[y][7] = 5; m[y][12] = 5
    # Shootable white clouds (4) in open sky (pop out Bells!)
    for cy, cx in [(4,5),(6,14),(15,12),(23,6),(28,5),(34,7),(43,15),(48,2),(60,10)]:
        m[cy][cx] = 4
    # Ocean waves in open sea
    for y in range(64):
        yn = (y + 1) % 64; yp = (y - 1) % 64
        for x in range(20):
            if m[y][x]==0 and m[yn][x]==0 and m[yp][x]==0 and (x*5 + y*9) % 11 == 0:
                m[y][x] = 1
    return m

map_sf = build_sf_map()
map_tb = build_tb_map()

with open(os.path.join(OUT_DIR, "map_starforce.bin"), "wb") as f:
    for r in map_sf: f.write(bytes(r))
with open(os.path.join(OUT_DIR, "map_twinbee.bin"), "wb") as f:
    for r in map_tb: f.write(bytes(r))

# =========================================================
# 4. 8-PHASE (1PX) VERTICAL SHIFTED BANKS + 7x256B V-LUTs!
#    ZERO COLOR CLASH because TMS9918A colors are per-scanline!
# =========================================================
def build_v_shifted_bank(name, tiles, map64):
    pat_list = []
    pat_map = {}

    def add_pat(bits, cols):
        key = (bits, cols)
        if key in pat_map: return pat_map[key]
        idx = len(pat_list)
        pat_list.append(key)
        pat_map[key] = idx
        return idx

    for i in range(len(tiles)):
        add_pat(tiles[i][0], tiles[i][1])

    def blend_v(tT, tB, shift):
        bT, cT = tiles[tT]
        bB, cB = tiles[tB]
        # Top tile scrolls down into bottom tile: show last `shift` rows of tT?
        # Wait: when CAM_Y decreases (scrolling downwards from top to bottom),
        # screen row y shows pixel row (cam_y + y*8).
        # For sub_y = cam_y & 7 in 1..7: we show bT[sub_y:] followed by bB[:sub_y]!
        return (bT[shift:] + bB[:shift]), (cT[shift:] + cB[:shift])

    v_pairs = set()
    # Add dynamic transitions (core/cannon 5 -> crater 6, cloud 4 -> empty 0)
    for t in (0, 2, 4, 5, 6):
        v_pairs.add((t, 6)); v_pairs.add((6, t))
        v_pairs.add((t, 0)); v_pairs.add((0, t))
    for y in range(64):
        yn = (y + 1) % 64
        for x in range(20):
            v_pairs.add((map64[y][x], map64[yn][x]))

    luts = [bytearray(256) for _ in range(7)]
    for tT in range(len(tiles)):
        for tB in range(len(tiles)):
            for pi, sh in enumerate((1, 2, 3, 4, 5, 6, 7)):
                if (tT, tB) in v_pairs:
                    bits, cols = blend_v(tT, tB, sh)
                    idx = add_pat(bits, cols)
                else:
                    idx = tT
                luts[pi][(tT << 4) | tB] = idx

    print(f"[{name}] 8-phase (1px) vertical patterns: {len(pat_list)} / 253 ({len(v_pairs)} V-pairs)")
    assert len(pat_list) <= 253, f"Overflow in {name}: {len(pat_list)} > 253!"

    pgt = bytearray(2048); pct = bytearray(2048)
    for i, (bits, cols) in enumerate(pat_list):
        pgt[i*8:(i+1)*8] = bytes(bits)
        pct[i*8:(i+1)*8] = bytes(cols)
    # Place static bezel tiles at 253, 254, 255!
    pgt[253*8:254*8] = bytes(T_BEZEL_L);  pct[253*8:254*8] = bytes(solid_col(14))
    pgt[254*8:255*8] = bytes(T_BEZEL_R);  pct[254*8:255*8] = bytes(solid_col(14))
    pgt[255*8:256*8] = bytes(T_BEZEL_BG); pct[255*8:256*8] = bytes(solid_col(4))

    with open(os.path.join(OUT_DIR, f"{name}_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, f"{name}_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, f"{name}_vlut.bin"), "wb") as f:
        for l in luts: f.write(l)

build_v_shifted_bank("sf1", SF_TILES, map_sf)
build_v_shifted_bank("tb1", TB_TILES, map_tb)
print("All Vertical SHMUP assets generated in", OUT_DIR)
