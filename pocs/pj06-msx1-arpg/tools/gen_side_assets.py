#!/usr/bin/env python3
"""
PJ06 Side-Scroller Asset & Horizontal 4-Phase (2px) / 8-Phase (1px) Pipeline
Uses genuine 8x8 monochrome sheets from poc_rpg_08x08_sheets/ + TMS9918A accents.
Generates:
  - side_sprites.bin (Hero, Wagyan/Sonic wave, Stunned enemy, Enemies, Flag/FX)
  - map_wagyan.bin (128x16 = 2048B) & map_smb.bin (128x16 = 2048B)
  - wag2_{pgt,pct,hlut}.bin (2px / 4-phase H-scroll)
  - wag1_{pgt,pct,hlut}.bin (1px / 8-phase H-scroll, <= 256 patterns!)
  - smb2_{pgt,pct,hlut}.bin (2px / 4-phase H-scroll)
"""
import struct, zlib, os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
SHEETS_DIR = os.path.join(BASE_DIR, "poc_rpg_08x08_sheets")
OUT_DIR = os.path.join(BASE_DIR, "build", "side_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def read_png_1bit(path):
    with open(path, 'rb') as f: data = f.read()
    pos = 8; idat = bytearray(); w = h = bit_depth = color_type = 0
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]; cdata = data[pos+8:pos+8+length]; pos += 12 + length
        if ctype == b'IHDR': w, h, bit_depth, color_type = struct.unpack('>IIBB', cdata[:10])
        elif ctype == b'IDAT': idat.extend(cdata)
        elif ctype == b'IEND': break
    raw = zlib.decompress(bytes(idat))
    bpp = {0:1, 2:3, 3:1, 4:2, 6:4}[color_type]
    stride = w * bpp; rows = []; i = 0; prev = bytearray(stride)
    for y in range(h):
        ftype = raw[i]; i += 1; row = bytearray(raw[i:i+stride]); i += stride
        if ftype == 1:
            for x in range(bpp, stride): row[x] = (row[x] + row[x-bpp]) & 0xFF
        elif ftype == 2:
            for x in range(stride): row[x] = (row[x] + prev[x]) & 0xFF
        elif ftype == 3:
            for x in range(stride):
                a = row[x-bpp] if x >= bpp else 0; b = prev[x]
                row[x] = (row[x] + ((a + b) >> 1)) & 0xFF
        elif ftype == 4:
            for x in range(stride):
                a = row[x-bpp] if x >= bpp else 0; b = prev[x]; c = prev[x-bpp] if x >= bpp else 0
                p = a + b - c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[x] = (row[x] + pr) & 0xFF
        prev = row
        rows.append([1 if row[x*bpp] != 0 else 0 for x in range(w)])
    return w, h, rows

def get_tile_bytes(rows, cx, cy):
    out = []
    for y in range(8):
        b = 0
        for x in range(8):
            if rows[cy*8+y][cx*8+x]: b |= (1 << (7 - x))
        out.append(b)
    return tuple(out)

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

_, _, br = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_toosday_bitrogue.png"))
_, _, qd = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_qwaukstak_dungeon.png"))
_, _, qg = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_qwaukstak_graveyard.png"))
_, _, ph = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_pixelhole_master.png"))

# =========================================================
# 1. SPRITES (8x8 SGT: 16 sprites x 8 bytes = 128 bytes)
# =========================================================
SPR_HERO_0   = get_tile_bytes(qd, 12, 38) # Walk 0
SPR_HERO_1   = get_tile_bytes(qd, 14, 38) # Walk 1
SPR_HERO_JMP = get_tile_bytes(qd, 16, 38) # Jump pose
SPR_SONIC_S  = rows_to_bytes([[0,0,1,0,0,0,0,0],[0,0,0,1,0,1,0,0],[0,1,0,0,1,0,1,0],[0,0,1,0,1,0,1,0],[0,0,1,0,1,0,1,0],[0,1,0,0,1,0,1,0],[0,0,0,1,0,1,0,0],[0,0,1,0,0,0,0,0]]) # Sonic wave "))"
SPR_SONIC_L  = rows_to_bytes([[0,1,0,0,1,0,0,0],[0,0,1,0,0,1,0,0],[1,0,0,1,0,0,1,0],[0,1,0,1,0,0,1,0],[0,1,0,1,0,0,1,0],[1,0,0,1,0,0,1,0],[0,0,1,0,0,1,0,0],[0,1,0,0,1,0,0,0]]) # Big sonic wave
SPR_SLIME_0  = get_tile_bytes(qd, 8, 39)  # Walker (Goomba / Dino)
SPR_SLIME_1  = get_tile_bytes(br, 7, 7)   # Walker alt
SPR_BAT_0    = get_tile_bytes(qd, 6, 39)  # Flyer
SPR_BAT_1    = get_tile_bytes(qd, 4, 39)  # Flyer alt
SPR_STUNNED  = rows_to_bytes([[1,1,1,1,1,1,1,1],[1,0,1,0,0,1,0,1],[1,1,0,1,1,0,1,1],[1,0,1,1,1,1,0,1],[1,1,1,0,0,1,1,1],[1,0,1,1,1,1,0,1],[1,1,0,0,0,0,1,1],[1,1,1,1,1,1,1,1]]) # Stunned solid block enemy!
SPR_SPARK    = rows_to_bytes([[0,0,0,1,0,0,0,0],[0,1,0,1,0,1,0,0],[0,0,1,0,1,0,0,0],[1,1,0,0,0,1,1,0],[0,0,1,0,1,0,0,0],[0,1,0,1,0,1,0,0],[0,0,0,1,0,0,0,0],[0,0,0,0,0,0,0,0]])
SPR_SKEL     = get_tile_bytes(qg, 9, 2)   # Tough walker
SPR_ICON_HEART = get_tile_bytes(br, 13, 5)
SPR_ICON_COIN  = rows_to_bytes([[0,0,1,1,1,1,0,0],[0,1,1,0,0,1,1,0],[0,1,0,1,1,0,1,0],[0,1,0,1,1,0,1,0],[0,1,0,1,1,0,1,0],[0,1,0,1,1,0,1,0],[0,1,1,0,0,1,1,0],[0,0,1,1,1,1,0,0]])
SPR_ICON_WAVE  = SPR_SONIC_S
SPR_ICON_FLAG  = rows_to_bytes([[0,1,0,0,0,0,0,0],[0,1,1,1,1,1,0,0],[0,1,1,1,1,1,1,0],[0,1,1,1,1,1,0,0],[0,1,0,0,0,0,0,0],[0,1,0,0,0,0,0,0],[0,1,0,0,0,0,0,0],[1,1,1,0,0,0,0,0]])

side_sprites = [
    SPR_HERO_0, SPR_HERO_1, SPR_HERO_JMP,
    SPR_SONIC_S, SPR_SONIC_L,
    SPR_SLIME_0, SPR_SLIME_1,
    SPR_BAT_0, SPR_BAT_1,
    SPR_STUNNED, SPR_SPARK, SPR_SKEL,
    SPR_ICON_HEART, SPR_ICON_COIN, SPR_ICON_WAVE, SPR_ICON_FLAG
]
with open(os.path.join(OUT_DIR, "side_sprites.bin"), "wb") as f:
    for sp in side_sprites: f.write(bytes(sp))

# =========================================================
# 2. 10 CLEAN SIDE-SCROLLER TILES (IDs 0..9)
#    0: Sky (empty)
#    1: Ground Brick (solid, Gray #14)
#    2: Breakable/Used Brick (solid, Gray #14)
#    3: Thin Platform / Pipe Top (solid, White #15)
#    4: Pipe Body / Pillar (solid, Dark Green #12 / Gray #14)
#    5: ? Mystery Box / Wagyanizer Box (solid, hit from below or touch, Gold #11)
#    6: Coin / Star Pickup (walkable collectible, Gold #11)
#    7: Spikes Hazard (solid/hazard, Light Red #9)
#    8: Background Star/Cloud (walkable deco, Dark Blue #4)
#    9: Goal Flagpole (interactive stage clear, Cyan #7)
# =========================================================
T_SKY    = (0,0,0,0,0,0,0,0)
T_GROUND = get_tile_bytes(qd, 1, 33)
T_BRICK  = get_tile_bytes(qd, 2, 33)
T_PLAT   = rows_to_bytes([[1,1,1,1,1,1,1,1],[1,0,1,0,1,0,1,0],[1,1,1,1,1,1,1,1],[0,1,0,0,0,0,1,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]])
T_PIPE   = rows_to_bytes([[0,1,1,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,0,1,1,1,1,0],[0,1,1,1,1,1,1,0]])
T_QBOX   = rows_to_bytes([[1,1,1,1,1,1,1,1],[1,0,1,1,1,1,0,1],[1,0,0,0,0,1,0,1],[1,0,0,1,1,0,0,1],[1,0,0,1,0,0,0,1],[1,0,0,0,0,0,0,1],[1,0,0,1,0,0,0,1],[1,1,1,1,1,1,1,1]])
T_COIN   = SPR_ICON_COIN
T_SPIKE  = rows_to_bytes([[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,1,0,0,0,1,0,0],[0,1,0,0,0,1,0,0],[1,1,1,0,1,1,1,0],[1,1,1,0,1,1,1,0],[1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1]])
T_STAR   = rows_to_bytes([[0,0,0,0,0,0,0,0],[0,0,0,1,0,0,0,0],[0,0,1,1,1,0,0,0],[0,0,0,1,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]])
T_GOAL   = SPR_ICON_FLAG

SIDE_TILES = [
    (T_SKY,    solid_col(14)), # 0
    (T_GROUND, solid_col(14)), # 1
    (T_BRICK,  solid_col(14)), # 2
    (T_PLAT,   solid_col(15)), # 3
    (T_PIPE,   solid_col(12)), # 4
    (T_QBOX,   solid_col(11)), # 5
    (T_COIN,   solid_col(11)), # 6
    (T_SPIKE,  solid_col(9)),  # 7
    (T_STAR,   solid_col(4)),  # 8
    (T_GOAL,   solid_col(7)),  # 9
]

# =========================================================
# 3. DESIGN 128x16 (1024x128px) WAGYAN & SMB STAGES
# =========================================================
def build_wagyan_stage():
    m = [[0]*128 for _ in range(16)]
    # Ambient sky stars (cleanly spaced so never touching blocks!)
    for x in range(4, 124, 9):
        y = 1 + ((x * 5) % 3)
        m[y][x] = 8
    # Ground floor (rows 14..15) with strategic pits
    for x in range(128):
        if x not in (28,29,30, 56,57,58, 86,87,88,89):
            m[14][x] = 1
            m[15][x] = 1
    # High Wagyan platforms (designed to jump on stunned enemies OR bounce across!)
    for x in range(12, 18): m[10][x] = 3
    m[8][14] = 6; m[8][16] = 6
    m[10][22] = 5 # Wagyanizer box!
    # Above pit 1
    for x in range(27, 32): m[10][x] = 3
    m[8][29] = 6
    # Mid tower + high secret bonus shelf (use stunned enemy as stepping stone!)
    for x in range(38, 45): m[11][x] = 2
    for x in range(40, 44): m[6][x] = 3
    m[4][41] = 6; m[4][42] = 5; m[4][43] = 6
    # Spikes + stepping platforms
    m[13][50] = 7; m[13][51] = 7
    for x in range(49, 53): m[10][x] = 3
    # Pit 2 + floating blocks
    for x in range(62, 68): m[10][x] = 3
    m[7][64] = 5; m[7][66] = 6
    # Pipe/pillar obstacles
    m[13][74] = 4; m[12][74] = 4
    m[13][80] = 4; m[12][80] = 4; m[11][80] = 4
    # Bridge over pit 3
    for x in range(85, 92): m[10][x] = 3
    m[8][88] = 6; m[8][90] = 6
    # Final climb to Goal Flag!
    for x in range(98, 104): m[11][x] = 2
    for x in range(106, 112): m[8][x] = 3
    m[6][108] = 5; m[6][110] = 6
    # Goal Flagpole at x=121
    m[13][121] = 9; m[12][121] = 9
    return m

def build_smb_stage():
    m = [[0]*128 for _ in range(16)]
    for x in range(5, 123, 11):
        y = 1 + ((x * 3) % 3)
        m[y][x] = 8
    # Classic World 1-1 ground with 2 pits
    for x in range(128):
        if x not in (42,43,44, 82,83,84):
            m[14][x] = 1
            m[15][x] = 1
    # Opening ?-block + brick row (classic 1-1 silhouette!)
    m[10][12] = 5
    m[10][16] = 2; m[10][17] = 5; m[10][18] = 2; m[10][19] = 5; m[10][20] = 2
    m[6][18] = 5
    # Pipes!
    for py in (13, 12): m[py][26] = 4
    for py in (13, 12, 11): m[py][34] = 4
    # Coin arc over pit 1
    m[10][42] = 6; m[9][43] = 6; m[10][44] = 6
    # Elevated brick highway
    for x in range(50, 58): m[10][x] = 2
    m[10][53] = 5; m[10][55] = 5
    for x in range(60, 68): m[7][x] = 3
    m[5][62] = 6; m[5][64] = 6; m[5][66] = 6
    # Pipes + ? boxes
    for py in (13, 12): m[py][74] = 4
    m[10][78] = 5
    # Pit 2 + platform
    for x in range(82, 86): m[10][x] = 3
    # Classic End Staircase!
    for step in range(5):
        for sy in range(13 - step, 14):
            m[sy][96 + step] = 2
    # Goal Flagpole at x=116
    for fy in range(7, 14): m[fy][116] = 9
    return m

map_wag = build_wagyan_stage()
map_smb = build_smb_stage()

with open(os.path.join(OUT_DIR, "map_wagyan.bin"), "wb") as f:
    for r in map_wag: f.write(bytes(r))
with open(os.path.join(OUT_DIR, "map_smb.bin"), "wb") as f:
    for r in map_smb: f.write(bytes(r))

# =========================================================
# 4. HORIZONTAL-ONLY PRE-SHIFTED BANKS (4-PHASE 2PX & 8-PHASE 1PX!)
# =========================================================
def build_h_shifted_bank(name, tiles, map128x16, shifts):
    """Build 1D horizontal shifted Bank 0+1 (<= 256 patterns!) + N x 256B O(1) H-LUTs."""
    pat_list = []
    pat_map = {}

    def add_pat(bits, cols):
        key = (bits, cols)
        if key in pat_map: return pat_map[key]
        idx = len(pat_list)
        pat_list.append(key)
        pat_map[key] = idx
        return idx

    # Base tiles 0..len(tiles)-1
    for i in range(len(tiles)):
        add_pat(tiles[i][0], tiles[i][1])

    def blend_h(tL, tR, shift):
        bL, cL = tiles[tL]
        bR, cR = tiles[tR]
        bits = []
        cols = []
        for y in range(8):
            v = ((bL[y] << shift) | (bR[y] >> (8 - shift))) & 0xFF
            bits.append(v)
            if tL == 0: cols.append(cR[y])
            elif tR == 0: cols.append(cL[y])
            elif shift <= 4: cols.append(cL[y])
            else: cols.append(cR[y])
        return tuple(bits), tuple(cols)

    # Collect all actually occurring horizontal pairs + dynamic changes (coin->0, ?box->2)
    h_pairs = set()
    for t in (0, 2, 5, 6):
        h_pairs.add((t, 0)); h_pairs.add((0, t)); h_pairs.add((t, 2)); h_pairs.add((2, t))
    for y in range(16):
        for x in range(127):
            h_pairs.add((map128x16[y][x], map128x16[y][x+1]))

    luts = [bytearray(256) for _ in shifts]
    for tL in range(len(tiles)):
        for tR in range(len(tiles)):
            for pi, sh in enumerate(shifts):
                if (tL, tR) in h_pairs:
                    bits, cols = blend_h(tL, tR, sh)
                    idx = add_pat(bits, cols)
                else:
                    idx = tL
                luts[pi][(tL << 4) | tR] = idx

    print(f"[{name}] shifts={shifts}: {len(pat_list)} / 256 patterns ({len(h_pairs)} H-pairs)")
    assert len(pat_list) <= 256, f"Overflow in {name}: {len(pat_list)} > 256!"

    pgt = bytearray(2048); pct = bytearray(2048)
    for i, (bits, cols) in enumerate(pat_list):
        pgt[i*8:(i+1)*8] = bytes(bits)
        pct[i*8:(i+1)*8] = bytes(cols)
    with open(os.path.join(OUT_DIR, f"{name}_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, f"{name}_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, f"{name}_hlut.bin"), "wb") as f:
        for l in luts: f.write(l)

build_h_shifted_bank("wag2", SIDE_TILES, map_wag, (2, 4, 6))
build_h_shifted_bank("wag1", SIDE_TILES, map_wag, (1, 2, 3, 4, 5, 6, 7))
build_h_shifted_bank("smb2", SIDE_TILES, map_smb, (2, 4, 6))
print("All Side-Scroller assets generated in", OUT_DIR)
