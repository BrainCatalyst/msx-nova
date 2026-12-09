#!/usr/bin/env python3
"""
Generate PJ06 #10-5 FUTSAL (MSX1 Single-Screen 3v3 Indoor Royal-Blue Arena Showcase).
MSX1 SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, Zero Color Clash):
  - Single-Screen 256x168 (32x21 tiles, Rows 2..22) Mathematically Baked Indoor Futsal Arena:
      * Electric Royal-Blue (C_DBL) & Light-Blue (C_LBL) Indoor Pro Futsal Court (instant contrast vs Outdoor Soccer!)
      * True D-Shaped 6m Futsal Penalty Semicircles, Center Circle, Halfway Line, 10m Second Penalty Marks
      * Red-and-White Striped Indoor Futsal Goal Cages w/ White Mesh Nets + Padded Arena Dasher Boards (for Bank Passes!)
      * Deduplicated into <= 120 tiles per bank (ZERO color clash, ZERO scrolling stutter!)
  - 16x16 Layered Hardware Sprites (6 Players = 12 sprites + Ball + Arrow = 14 sprites total!):
      * 2-Frame Sprinting Futsal Players (Left & Right, Black Outline + Vivid Gold YOU / Crimson CPU / Green & White GKs!)
      * Crisp Weighted Futsal Ball + Active Cyan Indicator Arrow + Kick Impact Spark!
"""
import os, math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "futsal_assets")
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

def encode_2color_tile(grid8x8, default_fg=C_WHT, default_bg=C_DBL):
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
# 1. MATHEMATICALLY BAKE THE FULL 256x168 (Rows 2..22) INDOOR ROYAL-BLUE FUTSAL COURT!
#    Split cleanly across Bank 0 (Rows 2..7), Bank 1 (Rows 8..15), Bank 2 (Rows 16..22)!
#    Each bank gets its OWN deduplicated tiles -> ZERO cross-bank bloat & ZERO color clash!
# ============================================================================
CW, CH = 256, 168   # Screen Y = 16..183 (Rows 2..22)
court = [[C_DBL]*CW for _ in range(CH)]

# 1) Arena Floor & Court Surface:
#    Outer Dark Apron (outside dasher boards): x < 18 or x >= 238 or y < 8 or y >= 160 -> Deep Black/Cyan trim
#    Inner Pro Futsal Court (x=18..237, y=8..159): Alternating 16px vertical bands of Royal Blue (C_DBL) & Light Blue (C_LBL)!
for y in range(CH):
    for x in range(CW):
        if y < 8 or y >= 160:
            # Padded Arena Dasher Boards (Top & Bottom walls!)
            if y in (0, 7, 160, 167):
                court[y][x] = C_WHT
            elif y in (1, 166):
                court[y][x] = C_BLK
            else:
                # Alternating Red & Gold/Cyan indoor arena sponsor dasher panels!
                seg = (x // 32) % 3
                court[y][x] = C_RED if seg == 0 else (C_DYEL if seg == 1 else C_DGRN)
        elif x < 18 or x >= 238:
            # Side End-Zones outside the goal lines (Deep Dark Navy/Black indoor floor)
            court[y][x] = C_BLK
        else:
            # Smooth Royal-Blue / Light-Blue Pro Indoor Futsal Court!
            court[y][x] = C_DBL if (((x // 16) & 1) == 0) else C_LBL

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

# 2) Crisp 2px Pure White Futsal Court Touchlines & Goal Lines (x=18..237, y=8..159)
hline(18, 237, 8,   C_WHT, 2)
hline(18, 237, 158, C_WHT, 2)
vline(18, 8,   159, C_WHT, 2)
vline(236,8,   159, C_WHT, 2)

# 3) Halfway Line (x=127..128) + Crisp 40px Center Circle + Kickoff Spot!
vline(127, 8, 159, C_WHT, 2)
for y in range(8, 160):
    for x in range(18, 238):
        r = math.hypot(x - 127.5, y - 83.5)
        if 19.0 <= r <= 21.0 or r <= 2.6:
            court[y][x] = C_WHT

# 4) ICONIC FUTSAL D-SHAPED 6m PENALTY SEMICIRCLES (Left & Right) + 6m & 10m Penalty Dots!
#    Left D-Arc: radius 36 centered at (18, 83.5), right half x >= 18!
#    Right D-Arc: radius 36 centered at (237, 83.5), left half x <= 237!
for y in range(8, 160):
    for x in range(18, 238):
        rl = math.hypot(x - 18.0, y - 83.5)
        if 34.5 <= rl <= 36.5 and x >= 18:
            court[y][x] = C_WHT
        rr = math.hypot(x - 237.0, y - 83.5)
        if 34.5 <= rr <= 36.5 and x <= 237:
            court[y][x] = C_WHT
# 6m Penalty Spots (x=54 & x=201) + 10m Second Penalty Spots (x=76 & x=179)!
for px in (54, 76, 179, 201):
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            court[83 + dy][px + dx] = C_WHT

# 5) 3D RED-AND-WHITE STRIPED FUTSAL GOAL CAGES WITH CRISP WHITE MESH NETS!!
#    Left Goal: x=2..17, y=60..107 (48px tall mouth!)
#    Right Goal: x=238..253, y=60..107
for y in range(60, 108):
    for x in range(2, 18):
        if y in (60, 61, 106, 107) or x in (2, 3):
            # Iconic Red-and-White striped futsal goalposts!
            court[y][x] = C_RED if (((x + y) // 4) & 1) else C_WHT
        else:
            court[y][x] = C_WHT if ((x % 4 == 0) or (y % 4 == 0)) else C_BLK
for y in range(60, 108):
    for x in range(238, 254):
        if y in (60, 61, 106, 107) or x in (252, 253):
            court[y][x] = C_RED if (((x + y) // 4) & 1) else C_WHT
        else:
            court[y][x] = C_WHT if ((x % 4 == 0) or (y % 4 == 0)) else C_BLK

# Enforce strict <=2 colors per 8x1 strip across the ENTIRE 256x168 arena!
for ty in range(21):
    for tx in range(32):
        for ly in range(8):
            y = ty*8 + ly
            strip = court[y][tx*8 : tx*8+8]
            uniq = set(strip)
            if len(uniq) > 2:
                # Resolve cleanly: on goalposts keep White + Red; on court edges keep White + primary floor!
                if C_RED in uniq and C_WHT in uniq and C_BLK in uniq:
                    for lx in range(8):
                        if court[y][tx*8 + lx] == C_RED:
                            court[y][tx*8 + lx] = C_WHT
                else:
                    # Keep White + dominant non-white
                    non_w = [c for c in strip if c != C_WHT]
                    dom = max(set(non_w), key=non_w.count)
                    for lx in range(8):
                        if court[y][tx*8 + lx] != C_WHT:
                            court[y][tx*8 + lx] = dom

# Now split Rows 2..22 into their 3 TMS9918A Banks and deduplicate each bank independently!
# Bank 0: Screen Rows 0..7   -> Court rows 0..5   (Screen rows 2..7!)
# Bank 1: Screen Rows 8..15  -> Court rows 6..13  (Screen rows 8..15!)
# Bank 2: Screen Rows 16..23 -> Court rows 14..20 (Screen rows 16..22!)
def init_bank_common():
    pgt, pct = [], []
    add_tile(pgt, pct, [0]*8, [(C_WHT<<4)|C_BLK]*8)  # 0: Solid Black
    add_tile(pgt, pct, [0]*8, [(C_WHT<<4)|C_DBL]*8)  # 1: Solid Royal Blue
    add_tile(pgt, pct, [0]*8, [(C_WHT<<4)|C_LBL]*8)  # 2: Solid Light Blue
    # 3..5: Indoor Arena Ceiling Spotlights & Spectators (for Row 1!)
    add_tile(pgt, pct, rows_to_bits([
        "########",".#.##.#.","..####..",".######.","########","..#..#..",".#....#.","#......#"
    ]), [(C_GRY<<4)|C_BLK]*2 + [(C_WHT<<4)|C_BLK]*3 + [(C_LYEL<<4)|C_BLK]*3) # 3: Overhead Arena Spotlight
    add_tile(pgt, pct, rows_to_bits([
        "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
    ]), [(C_LYEL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_CYN<<4)|C_BLK]*2) # 4: Crowd A
    add_tile(pgt, pct, rows_to_bits([
        ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
    ]), [(C_WHT<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LYEL<<4)|C_BLK]*2) # 5: Crowd B
    return pgt, pct

BANK_DATA = []
COURT_MAP = []  # 21 rows x 32 cols = 672 bytes!

bank_ranges = [(0, 6), (6, 14), (14, 21)]
for b_idx, (r_start, r_end) in enumerate(bank_ranges):
    pgt, pct = init_bank_common()
    dedup = {}
    for ty in range(r_start, r_end):
        for tx in range(32):
            sub = [[court[ty*8 + ly][tx*8 + lx] for lx in range(8)] for ly in range(8)]
            flat = [c for row in sub for c in row]
            if all(c == C_BLK for c in flat):
                COURT_MAP.append(0)
                continue
            if all(c == C_DBL for c in flat):
                COURT_MAP.append(1)
                continue
            if all(c == C_LBL for c in flat):
                COURT_MAP.append(2)
                continue
            b8, c8 = encode_2color_tile(sub, default_fg=C_WHT, default_bg=C_DBL)
            key = (tuple(b8), tuple(c8))
            if key not in dedup:
                dedup[key] = add_tile(pgt, pct, b8, c8)
            COURT_MAP.append(dedup[key])
    nt = len(pgt) // 8
    print(f"Futsal Bank {b_idx} deduplicated to {nt} tiles (max 160)!")
    assert nt <= 160
    while len(pgt)//8 < 160:
        add_tile(pgt, pct, [0]*8, [(C_WHT<<4)|C_BLK]*8)
    BANK_DATA.append((pgt, pct))

# ============================================================================
# 2. 16x16 HARDWARE LAYERED SPRITES (Crisp Futsal Players + Weighted Ball + Spark!)
#    Reuse exact crisp 2-layer black-outlined athletic silhouette from Pro Soccer!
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

PL_R0 = [
    ".....######.....",
    "....########....",
    "....###TTT##....",
    "....##TT#TT#....",
    ".....#TTTT#.....",
    "....########....",
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..##TTTTTTTT##..",
    "....#TTTTTT#....",
    "....########....",
    "...##########...",
    "...###....###...",
    "..#TT#....#TT#..",
    ".####......####.",
    ".###........###.",
]
PL_R1 = [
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
    "....########....",
    "....########....",
    ".....##..##.....",
    ".....TT..TT.....",
    "....###..###....",
    "....###..###....",
]
GK_POSE = [
    ".....######.....",
    "....########....",
    "....##TTTT##....",
    "....##T#T#T#....",
    ".....#TTTT#.....",
    ".##############.",
    "##TT#TTTTTT#TT##",
    "##TT#TTTTTT#TT##",
    ".####TTTTTT####.",
    "....#TTTTTT#....",
    "....########....",
    "...##########...",
    "...###....###...",
    "...#TT#..#TT#...",
    "..####....####..",
    "................",
]

for g in (PL_R0, PL_R1, mirror_h(PL_R0), mirror_h(PL_R1), GK_POSE):
    emit_16x16(g, {'#'})
    emit_16x16(g, {'T'})

# 40: Crisp Weighted Futsal Ball (6x6 White)
SPR_BALL = emit_16x16(["................"]*5 + ["......####......",".....######.....",".....######.....",".....######.....",".....######.....","......####......"] + ["................"]*5, {'#'})
# 44: Wall-Bounce / Kick Spark!
SPR_SPARK = emit_16x16([
    "................",".......##.......","...#...##...#...","....#..##..#....",
    ".....######.....","..############..",".....######.....","....#..##..#....",
    "...#...##...#...",".......##.......","................","................",
    "................","................","................","................",
], {'#'})
# 48: Active Player Cyan Arrow
SPR_ARROW = emit_16x16(["................"]*3 + ["....########....",".....######.....","......####......",".......##......."] + ["................"]*9, {'#'})

assert len(SGT) <= 2048
while len(SGT) < 1024: SGT.append(0)

for i, (pgt, pct) in enumerate(BANK_DATA):
    with open(os.path.join(OUT_DIR, f"fut_b{i}_pgt.bin"), "wb") as f: f.write(bytes(pgt))
    with open(os.path.join(OUT_DIR, f"fut_b{i}_pct.bin"), "wb") as f: f.write(bytes(pct))
with open(os.path.join(OUT_DIR, "fut_map.bin"), "wb") as f: f.write(bytes(COURT_MAP))
with open(os.path.join(OUT_DIR, "fut_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated PJ06 #10-5 FUTSAL assets cleanly! Map={len(COURT_MAP)}B, SGT={len(SGT)}B")
