#!/usr/bin/env python3
"""
PJ06 Horizontal SHMUP Asset & 8-Phase (1px) Horizontal Shift Pipeline
Generates:
  - hshmup_sprites.bin (16 x 8x8 sprites: VicViper/R9, Shot, Laser/Wave, Option/Force, Capsule, Enemies, Spark)
  - map_gradius.bin (128x16 = 2048B) & map_rtype.bin (128x16 = 2048B)
  - grad1_{pgt,pct,hlut}.bin (Gradius 1px / 8-phase H-scroll, <= 256 patterns!)
  - rtyp1_{pgt,pct,hlut}.bin (R-TYPE 1px / 8-phase H-scroll, <= 256 patterns!)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "hshmup_assets")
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
# 1. 8x8 HORIZONTAL SHMUP SPRITES (16 x 8 bytes = 128 bytes)
# =========================================================
SPR_VIPER = rows_to_bytes([
    [1,1,0,0,0,0,0,0],
    [1,1,1,1,0,0,0,0],
    [0,1,1,1,1,1,0,0],
    [1,1,1,0,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,0,0],
    [1,1,1,1,0,0,0,0],
    [1,1,0,0,0,0,0,0],
])
SPR_R9 = rows_to_bytes([
    [0,0,1,1,1,0,0,0],
    [1,1,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,0,0],
    [1,1,1,1,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_SHOT = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,1,1,1,1,1,0],
    [0,1,1,1,1,1,1,1],
    [0,0,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_LASER = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_OPTION = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,0,1,1,0,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_FORCE = rows_to_bytes([
    [0,1,1,1,1,1,0,0],
    [1,1,0,1,1,1,1,0],
    [1,0,1,1,1,0,1,1],
    [1,1,1,0,1,1,1,1],
    [1,1,1,0,1,1,1,1],
    [1,0,1,1,1,0,1,1],
    [1,1,0,1,1,1,1,0],
    [0,1,1,1,1,1,0,0],
])
SPR_CAPSULE = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,0,1,1,0,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
])
SPR_EN_FAN = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [1,1,0,1,1,0,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
])
SPR_EN_BYDO = rows_to_bytes([
    [0,0,0,1,1,1,1,0],
    [0,0,1,1,0,1,1,1],
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,1,0,0],
    [1,1,0,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,0,1,1,1],
    [0,0,0,1,1,1,1,0],
])
SPR_EN_TURRET = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,0,0,1,1,0],
    [1,1,1,1,1,1,1,1],
    [1,0,1,1,1,1,0,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,0,0,1,1,0],
    [0,0,1,1,1,1,0,0],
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
SPR_SHIELD = rows_to_bytes([
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,1,1,0,0],
    [0,0,0,0,0,1,1,0],
    [0,0,0,0,0,1,1,0],
    [0,0,0,0,0,1,1,0],
    [0,0,0,0,0,1,1,0],
    [0,0,0,0,1,1,0,0],
    [0,0,0,1,1,0,0,0],
])
SPR_MISSILE = rows_to_bytes([
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [1,1,1,1,1,0,0,0],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0],
])

sprites = [
    SPR_VIPER, SPR_R9, SPR_SHOT, SPR_LASER,
    SPR_OPTION, SPR_FORCE, SPR_CAPSULE, SPR_EN_FAN,
    SPR_EN_BYDO, SPR_EN_TURRET, SPR_SPARK, SPR_SHIELD,
    SPR_MISSILE, SPR_VIPER, SPR_CAPSULE, SPR_FORCE
]
with open(os.path.join(OUT_DIR, "hshmup_sprites.bin"), "wb") as f:
    for sp in sprites: f.write(bytes(sp))

# =========================================================
# 2. TILES (0..6 -> Compact for 8-phase 1px H-scroll!)
# =========================================================
T_SPACE = (0,0,0,0,0,0,0,0)
T_STAR  = rows_to_bytes([[0]*8,[0]*8,[0]*8,[0,0,0,1,0,0,0,0],[0]*8,[0]*8,[0]*8,[0]*8])
T_ROCK  = rows_to_bytes([
    [1,1,1,1,1,1,1,1],
    [1,0,0,1,1,0,0,1],
    [1,0,1,1,1,1,0,1],
    [1,1,1,0,0,1,1,1],
    [1,1,0,0,1,1,1,1],
    [1,0,0,1,1,0,0,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,0,0,1,1,0],
])
T_HULL  = rows_to_bytes([
    [1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1],
    [1,0,1,0,0,1,0,1],
    [1,0,1,0,0,1,0,1],
    [1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1],
])
T_PIPE  = rows_to_bytes([
    [1,1,1,1,1,1,1,1],
    [0,0,0,0,0,0,0,0],
    [1,0,1,0,1,0,1,0],
    [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,0,1,0,1,0,1],
    [0,0,0,0,0,0,0,0],
    [1,1,1,1,1,1,1,1],
])
T_CORE  = rows_to_bytes([
    [0,1,1,1,1,1,1,0],
    [1,1,0,0,0,0,1,1],
    [1,0,1,1,1,1,0,1],
    [1,0,1,0,0,1,0,1],
    [1,0,1,0,0,1,0,1],
    [1,0,1,1,1,1,0,1],
    [1,1,0,0,0,0,1,1],
    [0,1,1,1,1,1,1,0],
])
T_MOAI  = rows_to_bytes([
    [0,0,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,0,1,1],
    [1,1,1,1,1,1,1,1],
    [0,1,1,0,0,1,1,0],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
])

GRAD_TILES = [
    (T_SPACE, solid_col(14)), # 0: space
    (T_STAR,  solid_col(4)),  # 1: distant star (dark blue)
    (T_ROCK,  solid_col(14)), # 2: volcanic terrain (gray)
    (T_PIPE,  solid_col(6)),  # 3: fortress ceiling/floor ridge (dark red)
    (T_MOAI,  solid_col(15)), # 4: moai / monolith pillar (white)
    (T_CORE,  solid_col(11)), # 5: destructible energy core (gold)
]

RTYP_TILES = [
    (T_SPACE, solid_col(14)), # 0: space
    (T_STAR,  solid_col(4)),  # 1: star
    (T_HULL,  solid_col(14)), # 2: metallic bulkhead (gray)
    (T_PIPE,  solid_col(4)),  # 3: conduit girder (dark blue)
    (T_ROCK,  solid_col(6)),  # 4: bydo bio-wall (dark red)
    (T_CORE,  solid_col(9)),  # 5: bio-core target (light red)
]

# =========================================================
# 3. 128x16 LOOPING HORIZONTAL STAGES
# =========================================================
def build_gradius_map():
    m = [[0]*128 for _ in range(16)]
    # Ground & ceiling terrain contours
    for x in range(128):
        # Floor
        if 14 <= x <= 46 or 66 <= x <= 114:
            m[15][x] = 2
        if 20 <= x <= 38 or 78 <= x <= 102:
            m[14][x] = 2
        if 26 <= x <= 32 or 88 <= x <= 94:
            m[13][x] = 3
        # Ceiling
        if 24 <= x <= 54 or 74 <= x <= 110:
            m[0][x] = 2
        if 30 <= x <= 48 or 82 <= x <= 100:
            m[1][x] = 3
    # Moai / monoliths & golden cores!
    for mx in (28, 36, 90, 98):
        m[12][mx] = 4
    for cx in (22, 42, 80, 106):
        m[13][cx] = 5
    for cx in (34, 86):
        m[2][cx] = 5
    # Stars in open space (isolated)
    for y in range(2, 13):
        for x in range(1, 127):
            if m[y][x]==0 and m[y][x-1]==0 and m[y][x+1]==0 and (x*7 + y*13) % 19 == 0:
                m[y][x] = 1
    return m

def build_rtype_map():
    m = [[0]*128 for _ in range(16)]
    for x in range(128):
        # Metallic Bydo fortress upper & lower hull
        m[0][x] = 2
        m[15][x] = 2
        if 18 <= x <= 44 or 64 <= x <= 116:
            m[1][x] = 3; m[14][x] = 3
        if 28 <= x <= 38 or 80 <= x <= 104:
            m[2][x] = 2; m[13][x] = 2
        # Mid-corridor bulkhead islands (classic R-TYPE upper/lower split!)
        if 48 <= x <= 58:
            m[7][x] = 4; m[8][x] = 4
        if 108 <= x <= 116:
            m[6][x] = 4; m[7][x] = 4
    # Bio-cores
    for cx in (24, 34, 72, 92):
        m[12][cx] = 5
    for cx in (32, 86):
        m[3][cx] = 5
    # Stars in open space
    for y in range(3, 12):
        for x in range(1, 127):
            if m[y][x]==0 and m[y][x-1]==0 and m[y][x+1]==0 and (x*11 + y*7) % 23 == 0:
                m[y][x] = 1
    return m

map_gr = build_gradius_map()
map_rt = build_rtype_map()

with open(os.path.join(OUT_DIR, "map_gradius.bin"), "wb") as f:
    for r in map_gr: f.write(bytes(r))
with open(os.path.join(OUT_DIR, "map_rtype.bin"), "wb") as f:
    for r in map_rt: f.write(bytes(r))

def build_h1px_bank(name, tiles, map128):
    pat_list = []
    pat_map = {}
    def add_pat(bits, cols):
        key = (bits, cols)
        if key in pat_map: return pat_map[key]
        idx = len(pat_list)
        pat_list.append(key); pat_map[key] = idx
        return idx

    for i in range(len(tiles)):
        add_pat(tiles[i][0], tiles[i][1])

    def blend_h(tL, tR, shift):
        bL, cL = tiles[tL]; bR, cR = tiles[tR]
        bits = []; cols = []
        for y in range(8):
            bits.append(((bL[y] << shift) | (bR[y] >> (8 - shift))) & 0xFF)
            if tL == 0: cols.append(cR[y])
            elif tR == 0: cols.append(cL[y])
            elif shift <= 4: cols.append(cL[y])
            else: cols.append(cR[y])
        return tuple(bits), tuple(cols)

    h_pairs = set()
    for t in range(len(tiles)):
        h_pairs.add((t, 0)); h_pairs.add((0, t))
    for y in range(16):
        for x in range(128):
            h_pairs.add((map128[y][x], map128[y][(x + 1) & 127]))

    luts = [bytearray(256) for _ in range(7)]
    for tL in range(len(tiles)):
        for tR in range(len(tiles)):
            for pi, sh in enumerate((1, 2, 3, 4, 5, 6, 7)):
                if (tL, tR) in h_pairs:
                    bits, cols = blend_h(tL, tR, sh)
                    idx = add_pat(bits, cols)
                else:
                    idx = tL
                luts[pi][(tL << 4) | tR] = idx

    print(f"[{name}] 8-phase (1px) H-scroll patterns: {len(pat_list)} / 256 ({len(h_pairs)} H-pairs)")
    assert len(pat_list) <= 256, f"Overflow in {name}: {len(pat_list)} > 256!"

    pgt = bytearray(2048); pct = bytearray(2048)
    for i, (bits, cols) in enumerate(pat_list):
        pgt[i*8:(i+1)*8] = bytes(bits)
        pct[i*8:(i+1)*8] = bytes(cols)
    # Add BG 3x2 Big Core Battleship (240..245) & BG Piercing Beam (248..250) -> ZERO SPRITES!
    T_BC_TL = rows_to_bytes([[0,0,0,1,1,1,1,1],[0,0,1,1,1,1,1,1],[0,1,1,0,0,1,1,1],[1,1,1,1,1,1,1,1],[1,1,0,1,1,1,1,1],[1,1,1,1,1,1,0,0],[1,1,1,1,1,0,0,0],[0,1,1,1,0,0,0,0]])
    T_BC_TM = rows_to_bytes([[1,1,1,1,1,1,1,1],[1,1,0,0,0,0,1,1],[1,0,1,1,1,1,0,1],[1,1,1,1,1,1,1,1],[0,0,1,1,1,1,1,1],[0,1,1,0,0,1,1,1],[1,1,0,1,1,0,1,1],[1,1,1,1,1,1,1,1]])
    T_BC_TR = rows_to_bytes([[1,1,1,1,0,0,0,0],[1,1,1,1,1,1,0,0],[1,1,0,1,1,1,1,0],[1,1,1,1,1,1,1,1],[1,1,1,1,0,1,1,1],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,0],[1,1,1,1,1,1,0,0]])
    T_BC_BL = rows_to_bytes([[0,1,1,1,0,0,0,0],[1,1,1,1,1,0,0,0],[1,1,1,1,1,1,0,0],[1,1,0,1,1,1,1,1],[1,1,1,1,1,1,1,1],[0,1,1,0,0,1,1,1],[0,0,1,1,1,1,1,1],[0,0,0,1,1,1,1,1]])
    T_BC_BM = rows_to_bytes([[1,1,1,1,1,1,1,1],[1,1,0,1,1,0,1,1],[0,1,1,0,0,1,1,1],[0,0,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[1,0,1,1,1,1,0,1],[1,1,0,0,0,0,1,1],[1,1,1,1,1,1,1,1]])
    T_BC_BR = rows_to_bytes([[1,1,1,1,1,1,0,0],[1,1,1,1,1,1,1,0],[1,1,1,1,1,1,1,1],[1,1,1,1,0,1,1,1],[1,1,1,1,1,1,1,1],[1,1,0,1,1,1,1,0],[1,1,1,1,1,1,0,0],[1,1,1,1,0,0,0,0]])
    T_BM_H  = rows_to_bytes([[0,0,0,0,0,0,0,0],[0,0,1,1,1,1,0,0],[1,1,1,1,1,1,1,0],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,0],[0,0,1,1,1,1,0,0],[0,0,0,0,0,0,0,0]])
    T_BM_M  = rows_to_bytes([[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]])
    T_BM_T  = rows_to_bytes([[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1],[0,0,1,1,1,1,1,1],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]])

    C_HULL = solid_col(14)
    C_CORE_T = per_line_col([14,14,14,14,11,9,9,8])
    C_CORE_B = per_line_col([8,9,9,11,14,14,14,14])
    C_BEAM = per_line_col([1,7,7,15,15,7,7,1])

    for tid, bits, cols in [
        (240, T_BC_TL, C_HULL), (241, T_BC_TM, C_CORE_T), (242, T_BC_TR, C_HULL),
        (243, T_BC_BL, C_HULL), (244, T_BC_BM, C_CORE_B), (245, T_BC_BR, C_HULL),
        (248, T_BM_T,  C_BEAM), (249, T_BM_M,  C_BEAM),   (250, T_BM_H,  C_BEAM),
    ]:
        pgt[tid*8:(tid+1)*8] = bytes(bits)
        pct[tid*8:(tid+1)*8] = bytes(cols)

    with open(os.path.join(OUT_DIR, f"{name}_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, f"{name}_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, f"{name}_hlut.bin"), "wb") as f:
        for l in luts: f.write(l)

build_h1px_bank("grad1", GRAD_TILES, map_gr)
build_h1px_bank("rtyp1", RTYP_TILES, map_rt)
print("All Horizontal SHMUP assets generated in", OUT_DIR)
