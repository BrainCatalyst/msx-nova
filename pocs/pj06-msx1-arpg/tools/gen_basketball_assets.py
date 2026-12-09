#!/usr/bin/env python3
"""
Generate PJ06 #10-6 PRO BASKETBALL (MSX1 384px Full-Court Hardwood Arena Showcase).
MSX1 SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Hardware Sprites, Zero Color Clash):
  - 384x160 (48x20 tiles) Mathematically Baked Pro Hardwood Arena:
      * Warm Golden Hardwood Planks (C_LYEL / C_DYEL horizontal planks — ZERO noisy dots!)
      * Painted Keys (Left Royal Blue C_DBL, Right Crimson Red C_RED), Free-Throw Circles, Center Logo Circle
      * True Smooth 3-Point Arcs at Both Ends + Crisp White Court Lines
      * Elevated 3D Glass Backboards, Red/Orange Rims, & Hanging White String Nets on Both Ends!
      * Scrolling Courtside Crowd Bleachers & Digital Arena Press Boards
  - 16x16 Layered Hardware Sprites (Konami Style — Black Outline + Royal Blue YOU / Crimson Red CPU!):
      * 2-Frame Dribbling/Running Basketball Player (Left & Right, 2 layers)
      * Elevated Jump-Shot / Slam-Dunk Pose (Arms raised overhead, 2 layers!)
      * Classic Orange-Red Basketball (6x6) + Ground Shadow + Active Cyan Arrow + Swish Net Flash!
"""
import os, math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "basketball_assets")
os.makedirs(OUT_DIR, exist_ok=True)

C_BLK  = 0x01
C_GRN  = 0x02
C_LGRN = 0x03
C_DBL  = 0x04
C_LBL  = 0x05
C_DRED = 0x06
C_CYN  = 0x07
C_RED  = 0x08
C_LRED = 0x09
C_DYEL = 0x0A
C_LYEL = 0x0B
C_DGRN = 0x0C
C_MAG  = 0x0D
C_GRY  = 0x0E
C_WHT  = 0x0F

def rows_to_bits(rows):
    out = []
    for r in rows:
        assert len(r) == 8, f"Expected 8 chars, got {len(r)}: {r}"
        v = 0
        for i, ch in enumerate(r):
            if ch != '.':
                v |= (1 << (7 - i))
        out.append(v)
    return out

def encode_2color_tile(grid8x8, default_fg=C_WHT, default_bg=C_LYEL):
    pgt, pct = [], []
    for y in range(8):
        row = grid8x8[y]
        uniq = []
        for c in row:
            if c not in uniq:
                uniq.append(c)
        assert len(uniq) <= 2, f"TMS9918A color clash on row {y}: {uniq}"
        if len(uniq) == 1:
            bg = uniq[0]
            fg = default_fg if default_fg != bg else default_bg
            bits = 0
        else:
            bg, fg = uniq[0], uniq[1]
            bits = 0
            for x in range(8):
                if row[x] == fg:
                    bits |= (1 << (7 - x))
        pgt.append(bits)
        pct.append((fg << 4) | bg)
    return pgt, pct

def add_tile(pgt, pct, b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    pgt.extend(b8)
    pct.extend(c8)
    return (len(pgt) // 8) - 1

# ============================================================================
# 1. FULL 48x20 (384x160px!) PRO HARDWOOD ARENA MAP + DEDUPLICATED TILESET!
# ============================================================================
PGT, PCT = [], []

# Reserve Tiles 0..15 for Arena Header, Crowd, Press Ad Boards, & Hardwood Floors!
add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Black
add_tile(PGT, PCT, [0]*8, [(C_DYEL<<4)|C_LYEL]*8)                         # 1: Clean Light Hardwood
add_tile(PGT, PCT, [0]*8, [(C_LYEL<<4)|C_DYEL]*8)                         # 2: Clean Warm Ochre Hardwood
add_tile(PGT, PCT, rows_to_bits([
    "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
]), [(C_LYEL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_CYN<<4)|C_BLK]*2) # 3: Arena Crowd A
add_tile(PGT, PCT, rows_to_bits([
    ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
]), [(C_WHT<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LYEL<<4)|C_BLK]*2) # 4: Arena Crowd B

# 5..8: Scrolling Courtside LED Ad Boards (Row 2 above hardwood!)
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".######.",".##..##.",".##..##.","........","########","........"
]), [(C_WHT<<4)|C_DBL]*1 + [(C_LYEL<<4)|C_DBL]*5 + [(C_BLK<<4)|C_DBL]*1 + [(C_DBL<<4)|C_DBL]*1) # 5: Blue LED
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".######.",".##.....",".######.","........","########","........"
]), [(C_WHT<<4)|C_RED]*1 + [(C_WHT<<4)|C_RED]*5 + [(C_BLK<<4)|C_RED]*1 + [(C_DBL<<4)|C_DBL]*1)   # 6: Red LED
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".#.##.#.",".#.##.#.",".#.##.#.","........","########","........"
]), [(C_BLK<<4)|C_LYEL]*1 + [(C_DBL<<4)|C_LYEL]*5 + [(C_BLK<<4)|C_LYEL]*1 + [(C_DBL<<4)|C_DBL]*1) # 7: Gold LED
add_tile(PGT, PCT, rows_to_bits([
    "########","........","..####..","..####..","..####..","........","########","........"
]), [(C_WHT<<4)|C_CYN]*1 + [(C_DBL<<4)|C_CYN]*5 + [(C_BLK<<4)|C_CYN]*1 + [(C_DBL<<4)|C_DBL]*1)   # 8: Cyan LED

for _ in range(7):
    add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)
assert len(PGT)//8 == 16

# --- MATHEMATICALLY BAKE THE FULL 384x160 (48x20 TILES!) PRO NBA HARDWOOD COURT ---
CW, CH = 384, 160
court = [[C_LYEL]*CW for _ in range(CH)]

# 1) Glossy Horizontal Hardwood Plank Bands (8px alternating Light Yellow & Warm Ochre — classic NBA parquet feel!)
#    Dark Royal-Blue Arena Apron outside baselines & sidelines (x < 24, x >= 360, y < 8, y >= 152)!
for y in range(CH):
    for x in range(CW):
        if x < 24 or x >= 360 or y < 8 or y >= 152:
            court[y][x] = C_DBL
        else:
            court[y][x] = C_LYEL if (((y // 16) & 1) == 0) else C_DYEL

# 2) Painted 3-Second Keys (Left = Royal Blue C_DBL, Right = Crimson Red C_RED!)
#    Left Key: x=24..88, y=56..103 (64x48px); Right Key: x=296..359, y=56..103
for y in range(56, 104):
    for x in range(24, 88):
        court[y][x] = C_DBL
    for x in range(296, 360):
        court[y][x] = C_RED

# Center Court Painted Jump-Ball Circle (radius 20 centered at x=191.5, y=79.5 -> Royal Blue medallion!)
for y in range(56, 104):
    for x in range(168, 216):
        r = math.hypot(x - 191.5, y - 79.5)
        if r <= 19.0:
            court[y][x] = C_DBL

def hline(x0, x1, y, col, thick=2):
    for dy in range(thick):
        if 0 <= y + dy < CH:
            for x in range(max(0, x0), min(CW, x1 + 1)):
                court[y + dy][x] = col

def vline(x, y0, y1, col, thick=2):
    for dx in range(thick):
        if 0 <= x + dx < CW:
            for y in range(max(0, y0), min(CH, y1 + 1)):
                court[y][x + dx] = col

# 3) Crisp 2px Pure White Court Lines (Baselines, Sidelines, Half-Court Line, Key Boxes!)
hline(24, 359, 8,   C_WHT, 2)
hline(24, 359, 150, C_WHT, 2)
vline(24, 8,   151, C_WHT, 2)
vline(358,8,   151, C_WHT, 2)
vline(191,8,   151, C_WHT, 2)  # Half-court division line

# Key outlines
hline(24, 88,  56,  C_WHT, 2)
hline(24, 88,  102, C_WHT, 2)
vline(88, 56,  103, C_WHT, 2)

hline(295,359, 56,  C_WHT, 2)
hline(295,359, 102, C_WHT, 2)
vline(295,56,  103, C_WHT, 2)

# Center Circle White Ring (radius 20) + Free-Throw Circles (radius 20 at x=88 & x=295)
for y in range(8, 152):
    for x in range(24, 360):
        rc = math.hypot(x - 191.5, y - 79.5)
        if 18.8 <= rc <= 20.8:
            court[y][x] = C_WHT
        rfl = math.hypot(x - 88.0, y - 79.5)
        if 19.0 <= rfl <= 21.0 and x >= 88:
            court[y][x] = C_WHT
        rfr = math.hypot(x - 295.0, y - 79.5)
        if 19.0 <= rfr <= 21.0 and x <= 295:
            court[y][x] = C_WHT

# 4) TRUE SMOOTH UNBROKEN 3-POINT ARCS AT BOTH ENDS!!
#    Arc radius 78 centered at (36, 79.5) intersects y=22 & y=137 at x = 36 + sqrt(78^2 - 57.5^2) = 89!
#    Right mirror intersects at x = 347 - 53 = 294!
hline(24, 90,  22,  C_WHT, 2)
hline(24, 90,  136, C_WHT, 2)
hline(293,359, 22,  C_WHT, 2)
hline(293,359, 136, C_WHT, 2)
for y in range(22, 138):
    for x in range(24, 360):
        r3l = math.hypot(x - 36.0, y - 79.5)
        if 76.5 <= r3l <= 78.5 and x >= 88:
            court[y][x] = C_WHT
        r3r = math.hypot(x - 347.0, y - 79.5)
        if 76.5 <= r3r <= 78.5 and x <= 295:
            court[y][x] = C_WHT

# 5) ELEVATED 3D BACKBOARDS, ORANGE RIMS & HANGING WHITE NETS AT BOTH ENDS!!
#    Left Hoop Stanchion (x=4..23), Transparent Glass Backboard (x=22..25, y=42..68), Orange Rim (x=26..35, y=62..64), White Net (x=27..34, y=65..74)!
#    Right Hoop Mirror Symmetric: Backboard (x=358..361, y=42..68), Rim (x=348..357, y=62..64), White Net (x=349..356, y=65..74)!
# Stanchion steel arm
hline(4, 22, 54, C_GRY, 4)
hline(361, 379, 54, C_GRY, 4)
# Backboards (crisp white vertical glass slab!)
vline(22, 42, 68, C_WHT, 3)
vline(359, 42, 68, C_WHT, 3)
# Vivid Red/Orange Basketball Rims!
hline(25, 35, 62, C_RED, 3)
hline(348, 358, 62, C_RED, 3)
# Crisp Tapered White String Nets hanging down below both rims!
for dy in range(9):
    ins = dy // 3
    for x in range(26 + ins, 35 - ins):
        if ((x + dy) & 1) == 0:
            court[65 + dy][x] = C_WHT
    for x in range(349 + ins, 358 - ins):
        if ((x + dy) & 1) == 0:
            court[65 + dy][x] = C_WHT

# Strictly enforce <= 2 TMS9918A colors per 8x1 strip across the ENTIRE 384x160 hardwood arena!
for ty in range(20):
    for tx in range(48):
        for ly in range(8):
            y = ty*8 + ly
            strip = court[y][tx*8 : tx*8+8]
            uniq = set(strip)
            if len(uniq) > 2:
                # Priority: Keep Rim Red or White line + dominant background floor!
                if C_RED in uniq and (C_DBL in uniq or C_LYEL in uniq or C_DYEL in uniq):
                    # On rim rows, let Red + dominant floor/key win cleanly!
                    bg_cand = [c for c in strip if c not in (C_RED, C_WHT)]
                    bg_keep = max(set(bg_cand), key=bg_cand.count) if bg_cand else C_WHT
                    for lx in range(8):
                        if court[y][tx*8 + lx] != C_RED:
                            court[y][tx*8 + lx] = bg_keep
                else:
                    # Keep White line + dominant non-white floor!
                    non_w = [c for c in strip if c != C_WHT]
                    dom = max(set(non_w), key=non_w.count)
                    for lx in range(8):
                        if court[y][tx*8 + lx] != C_WHT:
                            court[y][tx*8 + lx] = dom

# Deduplicate all 48x20 = 960 tiles cleanly into <= 128 TMS9918A tiles!
tile_dedup = {}
COURT_MAP = []  # 20 rows x 48 cols = 960 bytes!
for ty in range(20):
    for tx in range(48):
        sub = [[court[ty*8 + ly][tx*8 + lx] for lx in range(8)] for ly in range(8)]
        flat = [c for row in sub for c in row]
        if all(c == C_LYEL for c in flat):
            COURT_MAP.append(1)
            continue
        if all(c == C_DYEL for c in flat):
            COURT_MAP.append(2)
            continue
        b8, c8 = encode_2color_tile(sub, default_fg=C_WHT, default_bg=C_LYEL)
        key = (tuple(b8), tuple(c8))
        if key not in tile_dedup:
            tile_dedup[key] = add_tile(PGT, PCT, b8, c8)
        COURT_MAP.append(tile_dedup[key])

nt = len(PGT) // 8
print(f"384x160 Pro NBA Hardwood Court deduplicated to {nt} total tiles (max 176)!")
assert nt <= 176, f"Overflowed 176 tiles: {nt}"
while len(PGT)//8 < 176:
    add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# 2. 16x16 HARDWARE LAYERED SPRITES (Tall Athletic Basketball Players + Jump-Shot Pose!)
#    '#' = Layer 0 (Crisp Black Outline + Hair + Sneakers!)
#    'T' = Layer 1 (Vivid Team Sleeveless Jersey & Shorts — Royal Blue YOU / Crimson Red CPU!)
# ============================================================================
SGT = []
def emit_16x16(grid16, chars):
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    idx = len(SGT) // 8
    assert (idx & 3) == 0
    for qx in (0, 8):
        for qy in (0, 8):
            for ly in range(8):
                b = 0
                for lx in range(8):
                    if grid16[qy + ly][qx + lx] in chars:
                        b |= (1 << (7 - lx))
                SGT.append(b)
    return idx

def mirror_h(grid16):
    return [row[::-1] for row in grid16]

# Basketball Player Running / Dribbling Right Frame 0
BB_R0 = [
    ".....######.....",
    "....########....",
    "....###TTT##....",
    "....##TT#TT#....",
    ".....#TTTT#.....",
    "....########....",
    "...#TTTTTTTT#...",  # Sleeveless Basketball Tank Jersey!
    "..##TTTTTTTT##..",
    "...#TTTTTTTT#...",
    "....#TTTTTT#....",
    "....#TTTTTT#....",  # Matching Team Basketball Shorts!
    "...###TTTT###...",
    "...###....###...",  # Athletic sprint legs!
    "..####....####..",
    ".####......####.",  # High-top sneakers!
    "................",
]
# Running / Dribbling Right Frame 1
BB_R1 = [
    "................",
    ".....######.....",
    "....########....",
    "....###TTT##....",
    "....##TT#TT#....",
    ".....#TTTT#.....",
    "....########....",
    "...#TTTTTTTT#...",
    "...#TTTTTTTT#...",
    "....#TTTTTT#....",
    "....#TTTTTT#....",
    "....#TTTTTT#....",
    ".....##..##.....",
    ".....##..##.....",
    "....###..###....",
    "................",
]
# ELEVATED JUMP-SHOT / SLAM-DUNK POSE (Arms raised high overhead releasing shot!!)
BB_JUMP = [
    "...##......##...",  # Hands raised high overhead releasing jumper / dunking!!
    "..#TT#....#TT#..",
    "...#T######T#...",
    "....########....",
    "....###TTT##....",
    "....##TT#TT#....",
    ".....#TTTT#.....",
    "....########....",
    "....#TTTTTT#....",
    "....#TTTTTT#....",
    "....#TTTTTT#....",
    "....#TTTTTT#....",
    ".....##..##.....",
    ".....##..##.....",
    ".....##..##.....",  # Legs extended straight in mid-air jump!!
    "....###..###....",
]

# Emit 2-layer patterns:
#   0/4:   BB_R0 (Black/Team)
#   8/12:  BB_R1
#   16/20: BB_L0
#   24/28: BB_L1
#   32/36: BB_JUMP_R
#   40/44: BB_JUMP_L
for g in (BB_R0, BB_R1, mirror_h(BB_R0), mirror_h(BB_R1), BB_JUMP, mirror_h(BB_JUMP)):
    emit_16x16(g, {'#'})
    emit_16x16(g, {'T'})

# 48: Classic Orange-Red Basketball (6x6 with center rib crease!)
SPR_BALL = emit_16x16([
    "................","................","................","................","................",
    "......####......",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    "......####......",
    "................","................","................","................","................",
], {'#'}) # 48

# 52: Ground Shadow Oval
SPR_SHADOW = emit_16x16(["................"]*6 + ["......####......",".....######.....","......####......"] + ["................"]*7, {'#'}) # 52

# 56: Active Player Cyan Arrow
SPR_ARROW = emit_16x16(["................"]*3 + ["....########....",".....######.....","......####......",".......##......."] + ["................"]*9, {'#'}) # 56

# 60: Swish / Rim-Rattle Spark!
SPR_SWISH = emit_16x16([
    "................",".......##.......","...#...##...#...","....#..##..#....",
    ".....######.....","..############..",".....######.....","....#..##..#....",
    "...#...##...#...",".......##.......","................","................",
    "................","................","................","................",
], {'#'}) # 60

assert len(SGT) <= 2048
while len(SGT) < 1024: SGT.append(0)

with open(os.path.join(OUT_DIR, "bbk_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "bbk_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "bbk_map.bin"), "wb") as f: f.write(bytes(COURT_MAP))
with open(os.path.join(OUT_DIR, "bbk_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated PJ06 #10-6 PRO BASKETBALL assets cleanly! Map={len(COURT_MAP)}B, SGT={len(SGT)}B")
