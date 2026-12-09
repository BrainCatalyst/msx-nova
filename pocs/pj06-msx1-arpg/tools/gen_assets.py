#!/usr/bin/env python3
"""
PJ06 Asset & Map Pipeline (Zero-Dependency Pure Python)
Extracts genuine 8x8 tiles/sprites from poc_rpg_08x08_sheets/,
builds the 3..5px x 6px Proportional Slim Font binary,
builds the 64x32 Overworld (Ashen Graveyard) and 64x32 Crypt (B1F Hollow Crypt) maps,
and pre-computes 4-phase (0/2/4/6px) H & V shifted pattern tables + 256-byte O(1) LUTs
for Edition C's 60fps 2px smooth scrolling!
"""
import struct, zlib, os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
SHEETS_DIR = os.path.join(BASE_DIR, "poc_rpg_08x08_sheets")
OUT_DIR = os.path.join(BASE_DIR, "build", "assets")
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
            if rows[cy*8+y][cx*8+x]:
                b |= (1 << (7 - x))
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

_, _, br = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_toosday_bitrogue.png"))
_, _, qd = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_qwaukstak_dungeon.png"))
_, _, qg = read_png_1bit(os.path.join(SHEETS_DIR, "08x_mono_qwaukstak_graveyard.png"))

# =========================================================
# 1. PROPORTIONAL SLIM FONT (ASCII 32..95, 64 glyphs x 7 bytes)
#    Byte 0: width (2..5)
#    Bytes 1..6: 6 rows left-aligned in bits 7..3
# =========================================================
SLIM_FONT = {
    ' ': ["  ","  ","  ","  ","  ","  "],
    '!': ["#","#","#","#"," ","#"],
    '"': ["# #","# #","   ","   ","   ","   "],
    '#': [" # # ","#####"," # # ","#####"," # # ","     "],
    '$': [" ## ","#   "," ## ","   #","### "," #  "],
    '%': ["# #","  #"," # "," # ","#  ","# #"],
    '&': [" ## ","#  #"," ## ","# # ","#  #"," ## "],
    '\'': ["#","#"," "," "," "," "],
    '(': [" #","# ","# ","# ","# "," #"],
    ')': ["# "," #"," #"," #"," #","# "],
    '*': ["   ","# #"," # ","# #","   ","   "],
    '+': ["   "," # ","###"," # ","   ","   "],
    ',': ["  ","  ","  ","  "," #","# "],
    '-': ["   ","   ","###","   ","   ","   "],
    '.': [" "," "," "," "," ","#"],
    '/': ["  #","  #"," # "," # ","#  ","#  "],
    '0': [" ## ","#  #","# ##","## #","#  #"," ## "],
    '1': [" #  ","##  "," #  "," #  "," #  ","### "],
    '2': ["### ","   #"," ## ","#   ","#   ","####"],
    '3': ["### ","   #"," ## ","   #","   #","### "],
    '4': ["#  #","#  #","####","   #","   #","   #"],
    '5': ["####","#   ","### ","   #","   #","### "],
    '6': [" ## ","#   ","### ","#  #","#  #"," ## "],
    '7': ["####","   #","  # "," #  "," #  "," #  "],
    '8': [" ## ","#  #"," ## ","#  #","#  #"," ## "],
    '9': [" ## ","#  #"," ###","   #","  # ","##  "],
    ':': [" ","#"," "," ","#"," "],
    ';': ["  "," #","  ","  "," #","# "],
    '<': ["  #"," # ","#  "," # ","  #","   "],
    '=': ["   ","###","   ","###","   ","   "],
    '>': ["#  "," # ","  #"," # ","#  ","   "],
    '?': ["###","  #"," ##"," # ","   "," # "],
    '@': [" ## ","#  #","# ##","# ##","#   "," ###"],
    'A': [" ## ","#  #","#  #","####","#  #","#  #"],
    'B': ["### ","#  #","### ","#  #","#  #","### "],
    'C': [" ###","#   ","#   ","#   ","#   "," ###"],
    'D': ["### ","#  #","#  #","#  #","#  #","### "],
    'E': ["####","#   ","### ","#   ","#   ","####"],
    'F': ["####","#   ","### ","#   ","#   ","#   "],
    'G': [" ###","#   ","# ##","#  #","#  #"," ###"],
    'H': ["#  #","#  #","####","#  #","#  #","#  #"],
    'I': ["###"," # "," # "," # "," # ","###"],
    'J': ["  ##","   #","   #","   #","#  #"," ## "],
    'K': ["#  #","# # ","##  ","# # ","#  #","#  #"],
    'L': ["#   ","#   ","#   ","#   ","#   ","####"],
    'M': ["#   #","## ##","# # #","#   #","#   #","#   #"],
    'N': ["#  #","## #","# ##","#  #","#  #","#  #"],
    'O': [" ## ","#  #","#  #","#  #","#  #"," ## "],
    'P': ["### ","#  #","### ","#   ","#   ","#   "],
    'Q': [" ## ","#  #","#  #","# ##","#  #"," ###"],
    'R': ["### ","#  #","### ","# # ","#  #","#  #"],
    'S': [" ###","#   "," ## ","   #","   #","### "],
    'T': ["#####","  #  ","  #  ","  #  ","  #  ","  #  "],
    'U': ["#  #","#  #","#  #","#  #","#  #"," ## "],
    'V': ["#  #","#  #","#  #","#  #"," ## "," ## "],
    'W': ["#   #","#   #","#   #","# # #","## ##","#   #"],
    'X': ["#  #","#  #"," ## "," ## ","#  #","#  #"],
    'Y': ["#  #","#  #"," ## ","  # ","  # ","  # "],
    'Z': ["####","   #","  # "," #  ","#   ","####"],
    '[': ["##","# ","# ","# ","# ","##"],
    '\\': ["#  ","#  "," # "," # ","  #","  #"],
    ']': ["##"," #"," #"," #"," #","##"],
    '^': [" # ","# #","   ","   ","   ","   "],
    '_': ["   ","   ","   ","   ","   ","###"],
}

# Store 64 glyphs (ASCII 32..95) x 8 bytes each (aligned for fast <<3 lookup!):
# byte 0 = width, bytes 1..6 = 6 pixel rows, byte 7 = 0
font_bin = bytearray()
for code in range(32, 96):
    ch = chr(code)
    g = SLIM_FONT.get(ch, SLIM_FONT[' '])
    w = len(g[0])
    font_bin.append(w)
    for r in g:
        b = 0
        for x, c in enumerate(r):
            if c == '#': b |= (1 << (7 - x))
        font_bin.append(b)
    font_bin.append(0)
with open(os.path.join(OUT_DIR, "font_slim.bin"), "wb") as f:
    f.write(font_bin)

# =========================================================
# 2. SPRITES (8x8 SGT: 16 sprites x 8 bytes = 128 bytes)
# =========================================================
SPR_HERO_0  = get_tile_bytes(qd, 12, 38)
SPR_HERO_1  = get_tile_bytes(qd, 14, 38)
SPR_HERO_DEF= get_tile_bytes(qd, 16, 38)
SPR_SKEL_0  = get_tile_bytes(qg, 9, 2)
SPR_SKEL_1  = get_tile_bytes(qg, 11, 2)
SPR_SLIME_0 = get_tile_bytes(qd, 8, 39)
SPR_SLIME_1 = get_tile_bytes(br, 7, 7) # bouncy alt
SPR_BAT_0   = get_tile_bytes(qd, 6, 39)
SPR_BAT_1   = get_tile_bytes(qd, 4, 39)
SPR_SKULL_0 = get_tile_bytes(qd, 10, 39)
SPR_SPARK   = rows_to_bytes([[0,0,0,1,0,0,0,0],[0,1,0,1,0,1,0,0],[0,0,1,0,1,0,0,0],[1,1,0,0,0,1,1,0],[0,0,1,0,1,0,0,0],[0,1,0,1,0,1,0,0],[0,0,0,1,0,0,0,0],[0,0,0,0,0,0,0,0]])
SPR_HEAL    = rows_to_bytes([[0,0,0,1,1,0,0,0],[0,0,0,1,1,0,0,0],[0,1,1,1,1,1,1,0],[0,1,1,1,1,1,1,0],[0,0,0,1,1,0,0,0],[0,0,0,1,1,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]])
SPR_ICON_HEART = get_tile_bytes(br, 13, 5)
SPR_ICON_KEY   = get_tile_bytes(br, 11, 5)
SPR_ICON_SWORD = get_tile_bytes(br, 11, 7)
SPR_ICON_POT   = get_tile_bytes(br, 13, 7)
SPR_ICON_SHLD  = rows_to_bytes([[0,1,1,1,1,1,1,0],[0,1,0,1,1,0,1,0],[0,1,1,1,1,1,1,0],[0,1,1,1,1,1,1,0],[0,1,1,1,1,1,1,0],[0,0,1,1,1,1,0,0],[0,0,0,1,1,0,0,0],[0,0,0,0,0,0,0,0]])

sprites = [
    SPR_HERO_0, SPR_HERO_1, SPR_HERO_DEF,
    SPR_SKEL_0, SPR_SKEL_1,
    SPR_SLIME_0, SPR_SLIME_1,
    SPR_BAT_0, SPR_BAT_1,
    SPR_SKULL_0,
    SPR_SPARK, SPR_HEAL,
    SPR_ICON_HEART, SPR_ICON_KEY, SPR_ICON_SWORD, SPR_ICON_POT, SPR_ICON_SHLD
]
with open(os.path.join(OUT_DIR, "sprites.bin"), "wb") as f:
    for sp in sprites:
        f.write(bytes(sp))

# =========================================================
# 3. 16 SEMANTIC TILES FOR OVERWORLD & CRYPT
#    (bits: 8 bytes, colors: 8 bytes of (fg<<4)|bg)
# =========================================================
def solid_col(fg, bg=1):
    return tuple([(fg << 4) | bg] * 8)

T_EMPTY   = (0,0,0,0,0,0,0,0)
T_GRASS1  = rows_to_bytes([[0]*8,[0]*8,[0,0,1,0,0,0,0,0],[0,0,1,0,1,0,0,0],[0,1,0,1,0,0,0,0],[0]*8,[0,0,0,0,0,1,0,0],[0]*8])
T_GRASS2  = rows_to_bytes([[0]*8,[0]*8,[0]*8,[0,0,0,0,1,0,0,0],[0,0,1,0,1,0,1,0],[0,0,0,1,1,1,0,0],[0]*8,[0]*8])
T_PATH    = get_tile_bytes(qg, 3, 3)
T_FENCE_H = get_tile_bytes(qg, 2, 5)
T_FENCE_V = get_tile_bytes(qg, 1, 6)
T_GRAVE1  = get_tile_bytes(qg, 5, 1)
T_CROSS   = get_tile_bytes(qg, 6, 1)
T_CHAPEL_ROOF = get_tile_bytes(qg, 19, 3)
T_CHAPEL_DOOR = get_tile_bytes(qg, 19, 6)
T_CHEST   = get_tile_bytes(br, 7, 7)
T_KEY     = get_tile_bytes(br, 11, 5)
T_DOOR    = get_tile_bytes(br, 3, 5)
T_STAIRS  = get_tile_bytes(br, 3, 7)
T_SHRINE  = rows_to_bytes([[0,0,1,1,1,1,0,0],[0,1,1,0,0,1,1,0],[0,1,0,1,1,0,1,0],[0,1,0,1,1,0,1,0],[0,1,1,1,1,1,1,0],[0,0,1,1,1,1,0,0],[0,1,1,1,1,1,1,0],[1,1,1,1,1,1,1,1]])
T_BONES   = get_tile_bytes(qg, 6, 2)

T_WALL_TOP = get_tile_bytes(qd, 1, 33)
T_WALL_MID = get_tile_bytes(qd, 2, 33)
T_FLOOR_DOT = get_tile_bytes(br, 1, 9)
T_GRATE    = get_tile_bytes(br, 15, 11)
T_TORCH    = rows_to_bytes([[0,0,0,1,1,0,0,0],[0,0,1,1,1,1,0,0],[0,0,1,1,1,1,0,0],[0,0,0,1,1,0,0,0],[0,0,1,1,1,1,0,0],[0,0,0,1,1,0,0,0],[0,0,0,1,1,0,0,0],[0,0,1,1,1,1,0,0]])
C_TORCH    = tuple([(c << 4) | 1 for c in (11, 11, 9, 8, 14, 14, 14, 14)])
T_PILLAR   = get_tile_bytes(qd, 5, 33)

# Tile 0..15 definitions: (bits, colors)
# Walkable: 0, 1, 2, 14 | Interactive: 9(chest), 10(key), 11(door), 12(stairs), 13(shrine) | Solid: 3..8, 15
OVERWORLD_TILES = [
    (T_EMPTY,       solid_col(14)), # 0: empty
    (T_GRASS1,      solid_col(12)), # 1: grass 1
    (T_PATH,        solid_col(4)),  # 2: cobblestone road (dark blue)
    (T_FENCE_H,     solid_col(14)), # 3: fence H
    (T_FENCE_V,     solid_col(14)), # 4: fence V
    (T_GRAVE1,      solid_col(14)), # 5: grave
    (T_CROSS,       solid_col(14)), # 6: cross
    (T_CHAPEL_ROOF, solid_col(15)), # 7: chapel roof
    (T_CHAPEL_DOOR, solid_col(14)), # 8: chapel arch
    (T_CHEST,       solid_col(11)), # 9: chest (gold)
    (T_KEY,         solid_col(11)), # 10: key (gold)
    (T_DOOR,        solid_col(11)), # 11: locked gate (gold)
    (T_STAIRS,      solid_col(11)), # 12: crypt stairs (gold)
    (T_SHRINE,      solid_col(7)),  # 13: healing shrine (cyan)
    (T_GRASS2,      solid_col(2)),  # 14: grass 2
    (T_BONES,       solid_col(14)), # 15: grave 2
]

CRYPT_TILES = [
    (T_EMPTY,       solid_col(14)), # 0: empty
    (T_FLOOR_DOT,   solid_col(4)),  # 1: dungeon floor dot
    (T_GRATE,       solid_col(4)),  # 2: floor grate
    (T_WALL_TOP,    solid_col(14)), # 3: stone wall top
    (T_WALL_MID,    solid_col(14)), # 4: stone wall mid
    (T_PILLAR,      solid_col(14)), # 5: stone pillar
    (T_TORCH,       C_TORCH),       # 6: wall torch (per-line color!)
    (T_WALL_TOP,    solid_col(15)), # 7: bright masonry
    (T_WALL_MID,    solid_col(15)), # 8: bright wall
    (T_CHEST,       solid_col(11)), # 9: chest (gold)
    (T_KEY,         solid_col(11)), # 10: key (gold)
    (T_DOOR,        solid_col(11)), # 11: locked door (gold)
    (T_STAIRS,      solid_col(11)), # 12: stairs back up (gold)
    (T_SHRINE,      solid_col(7)),  # 13: sanctuary font (cyan)
    (T_FLOOR_DOT,   solid_col(14)), # 14: light pebble
    (T_BONES,       solid_col(14)), # 15: tomb
]

# =========================================================
# 4. DESIGN 64x32 OVERWORLD & 64x32 CRYPT MAPS
#    (Works seamlessly as 2x2 rooms of 32x16 in Ed.A
#     AND as one continuous 64x32 scrolling world in Ed.C!)
# =========================================================
def build_overworld():
    m = [[0]*64 for _ in range(32)]
    # (Ambient grass placed after structures so neighbors stay clean)
    # Outer perimeter fence
    for x in range(64):
        m[0][x] = 3; m[31][x] = 3
    for y in range(1, 31):
        m[y][0] = 4; m[y][63] = 4
    # Room divider fences with wide 4-tile openings (for both Ed.A room transitions & Ed.C smooth scrolling)
    for y in range(1, 31):
        if y not in (7, 8, 9, 22, 23, 24):
            m[y][31] = 4; m[y][32] = 4
    for x in range(1, 63):
        if x not in (14, 15, 16, 46, 47, 48):
            m[15][x] = 3; m[16][x] = 3

    # Main cobblestone roads (1-tile wide center path at openings so Gray fence never directly touches Blue road!)
    for y in range(2, 30):
        m[y][15] = 2
        m[y][47] = 2
    for x in range(2, 62):
        m[8][x] = 2
        m[23][x] = 2

    # Room (0,0) NW: Chapel + Healing Shrine + Graves
    for dx in range(3):
        m[2][4+dx] = 7; m[3][4+dx] = 7; m[4][4+dx] = 8
    m[5][5] = 13 # Healing shrine right in front of chapel!
    for gx, gy, t in [(3,11,5),(6,11,6),(9,11,15),(3,13,6),(6,13,5),(9,13,5),(21,11,5),(24,11,6),(27,11,5)]:
        m[gy][gx] = t

    # Room (1,0) NE: Crypt Entrance Sanctuary (clear interior to black so gold stairs never clash with blue road!)
    for y in range(3, 6):
        for x in range(43, 52):
            m[y][x] = 0
    for x in range(42, 53):
        m[2][x] = 3
        if x not in (47,): m[6][x] = 3
    for y in range(3, 6):
        m[y][42] = 4; m[y][52] = 4
    m[6][47] = 11 # Locked golden gate!
    m[4][47] = 12 # Crypt stairs!
    m[12][56] = 9 # Treasure chest

    # Room (0,1) SW: Southern Cemetery + Key!
    for gx, gy, t in [(4,19,5),(8,19,6),(11,19,5),(4,27,6),(8,27,15),(11,27,5),(21,19,6),(25,19,5),(21,27,5),(25,27,6)]:
        m[gy][gx] = t
    m[28][5] = 10 # Iron Key to unlock Crypt Gate!
    m[19][27] = 9 # Treasure chest

    # Room (1,1) SE: Ancient Ruin Garden + Chest
    for x in range(37, 43):
        m[19][x] = 3; m[28][x] = 3
    m[28][58] = 9 # Treasure chest
    for gx, gy in [(54,19),(58,19),(54,27),(57,26)]:
        m[gy][gx] = 6
    for y in range(2, 30):
        for x in range(2, 62):
            if m[y][x]==0 and m[y-1][x]==0 and m[y+1][x]==0 and m[y][x-1]==0 and m[y][x+1]==0:
                if (x*7 + y*13) % 11 == 0: m[y][x] = 1
                elif (x*11 + y*5) % 17 == 0: m[y][x] = 14
    return m

def build_crypt():
    m = [[0]*64 for _ in range(32)]
    # (Floor dots placed after structures so neighbors stay clean)
    # Outer walls (2 thick top)
    for x in range(64):
        m[0][x] = 3; m[1][x] = 4; m[31][x] = 3
    for y in range(1, 31):
        m[y][0] = 3; m[y][63] = 3
    # Internal walls dividing 2x2 crypt halls
    for y in range(1, 31):
        if y not in (7, 8, 9, 22, 23, 24):
            m[y][31] = 3; m[y][32] = 3
    for x in range(1, 63):
        if x not in (14, 15, 16, 46, 47, 48):
            m[15][x] = 3; m[16][x] = 4

    # Wall torches
    for tx in (4, 12, 20, 27, 36, 44, 52, 59):
        m[1][tx] = 6
        if tx not in (14,15,16,46,47,48):
            m[16][tx] = 6

    # Pillars in each hall
    for px, py in [(7,5),(7,11),(24,5),(24,11),(39,5),(39,11),(56,5),(56,11),
                   (7,20),(7,26),(24,20),(24,26),(39,20),(39,26),(56,20),(56,26)]:
        m[py][px] = 5

    # Floor grates
    for gx in range(14, 18):
        m[4][gx] = 2; m[12][gx] = 2; m[20][gx] = 2
    for gx in range(46, 50):
        m[4][gx] = 2; m[20][gx] = 2

    # Stairs back to Overworld in (0,0)
    m[3][3] = 12
    m[3][28] = 9  # Chest (Silver Blade!)
    m[28][4] = 10 # Crypt Key
    m[23][31] = 11 # Locked Boss Hall door (actually at divider)
    m[28][58] = 9  # Boss treasure chest
    m[19][58] = 13 # Crypt shrine
    for y in range(2, 30):
        for x in range(2, 62):
            if m[y][x]==0 and m[y-1][x]==0 and m[y+1][x]==0 and m[y][x-1]==0 and m[y][x+1]==0:
                if (x + y) % 2 == 0: m[y][x] = 1
    return m

map_ow = build_overworld()
map_cr = build_crypt()

with open(os.path.join(OUT_DIR, "map_overworld.bin"), "wb") as f:
    for row in map_ow: f.write(bytes(row))
with open(os.path.join(OUT_DIR, "map_crypt.bin"), "wb") as f:
    for row in map_cr: f.write(bytes(row))

# =========================================================
# 5. BUILD 4-PHASE (0/2/4/6px) PRE-SHIFTED TILE SETS + LUTs
#    For Edition C (60fps 2px Smooth Scroll in Bank 0+1!)
# =========================================================
def build_shifted_bank(name, tiles16, map64x32):
    """Deduplicate and pack all 0px base tiles + actual H/V 2/4/6px neighbor pairs into <= 256 tiles!"""
    pat_list = [] # list of (bits8, cols8)
    pat_map = {}

    def add_pat(bits, cols):
        key = (bits, cols)
        if key in pat_map:
            return pat_map[key]
        idx = len(pat_list)
        pat_list.append(key)
        pat_map[key] = idx
        return idx

    # Always put base tiles 0..15 at indices 0..15!
    for i in range(16):
        add_pat(tiles16[i][0], tiles16[i][1])

    def blend_h(tL, tR, shift):
        bL, cL = tiles16[tL]
        bR, cR = tiles16[tR]
        bits = []
        cols = []
        for y in range(8):
            v = ((bL[y] << shift) | (bR[y] >> (8 - shift))) & 0xFF
            bits.append(v)
            # Pick color of whichever side contributes more bits (or non-empty tile)
            if tL == 0: cols.append(cR[y])
            elif tR == 0: cols.append(cL[y])
            elif shift <= 4: cols.append(cL[y])
            else: cols.append(cR[y])
        return tuple(bits), tuple(cols)

    def blend_v(tT, tB, shift):
        bT, cT = tiles16[tT]
        bB, cB = tiles16[tB]
        bits = bT[shift:] + bB[:shift]
        cols = cT[shift:] + cB[:shift]
        return tuple(bits), tuple(cols)

    # Collect all actually occurring H pairs and V pairs in the 64x32 map (plus (t,0)/(0,t) for opened chests/doors!)
    h_pairs = set()
    v_pairs = set()
    for t in (0, 3, 4, 9, 10, 11):
        h_pairs.add((t, 0)); h_pairs.add((0, t))
        v_pairs.add((t, 0)); v_pairs.add((0, t))
    for y in range(32):
        for x in range(64):
            t = map64x32[y][x]
            if x + 1 < 64: h_pairs.add((t, map64x32[y][x+1]))
            if y + 1 < 32: v_pairs.add((t, map64x32[y+1][x]))

    # Build 3 H-LUTs (shift 2, 4, 6) and 3 V-LUTs (shift 2, 4, 6), each 256 bytes!
    h_luts = [bytearray(256) for _ in range(3)]
    v_luts = [bytearray(256) for _ in range(3)]

    for tL in range(16):
        for tR in range(16):
            for pi, sh in enumerate((2, 4, 6)):
                if (tL, tR) in h_pairs:
                    bits, cols = blend_h(tL, tR, sh)
                    idx = add_pat(bits, cols)
                else:
                    idx = tL # fallback (never occurs on map)
                h_luts[pi][(tL << 4) | tR] = idx

    for tT in range(16):
        for tB in range(16):
            for pi, sh in enumerate((2, 4, 6)):
                if (tT, tB) in v_pairs:
                    bits, cols = blend_v(tT, tB, sh)
                    idx = add_pat(bits, cols)
                else:
                    idx = tT
                v_luts[pi][(tT << 4) | tB] = idx

    print(f"[{name}] Unique 4-phase H+V patterns: {len(pat_list)} / 256")
    assert len(pat_list) <= 256, f"Overflow in {name}: {len(pat_list)} > 256!"

    # Pad to exact 256 patterns (2048B PGT + 2048B PCT)
    pgt = bytearray(2048)
    pct = bytearray(2048)
    for i, (bits, cols) in enumerate(pat_list):
        pgt[i*8:(i+1)*8] = bytes(bits)
        pct[i*8:(i+1)*8] = bytes(cols)

    with open(os.path.join(OUT_DIR, f"{name}_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, f"{name}_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, f"{name}_hlut.bin"), "wb") as f:
        for l in h_luts: f.write(l)
    with open(os.path.join(OUT_DIR, f"{name}_vlut.bin"), "wb") as f:
        for l in v_luts: f.write(l)

build_shifted_bank("ow", OVERWORLD_TILES, map_ow)
build_shifted_bank("cr", CRYPT_TILES, map_cr)
print("All PJ06 assets generated in", OUT_DIR)
