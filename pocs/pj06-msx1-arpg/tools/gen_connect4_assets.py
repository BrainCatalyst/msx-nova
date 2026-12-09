#!/usr/bin/env python3
"""
Generate PJ06 #9-17 CONNECT 4 (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses 52 BG tiles (0..51) across Bank 0/1/2, leaving tiles 128..255 completely FREE in ALL 3 banks!
Features an iconic Royal-Blue Standing Connect 4 Rack with 16x16 (2x2 tile) circular window cutouts,
glossy Red & Bright Yellow discs, Sparkling Victory 4-in-a-Row discs, floating drop staging discs,
molded pillars & flared stand base — ZERO TMS9918A color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "connect4_assets")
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

PGT = []
PCT = []

def add_tile(b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    PGT.extend(b8)
    PCT.extend(c8)
    return (len(PGT) // 8) - 1

def rows_to_bits(rows):
    out = []
    for r in rows:
        assert len(r) == 8
        v = 0
        for i, ch in enumerate(r):
            if ch == '#': v |= (1 << (7 - i))
        out.append(v)
    return out

def add_16x16_grid(grid16, row_colors):
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    assert len(row_colors) == 16
    c_top = row_colors[:8]
    c_bot = row_colors[8:]
    add_tile(rows_to_bits([r[:8] for r in grid16[:8]]), c_top)
    add_tile(rows_to_bits([r[8:] for r in grid16[:8]]), c_top)
    add_tile(rows_to_bits([r[:8] for r in grid16[8:]]), c_bot)
    add_tile(rows_to_bits([r[8:] for r in grid16[8:]]), c_bot)

# === 0..13: CHROME, ROYAL BLUE RACK PILLARS & FLARED BASE ===
# 0: Dark Navy Backdrop
add_tile([0,0,0,0x10,0,0,0,0], [(C_DBL<<4)|C_BLK]*8)
# 1: Solid Black
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)
# 4: Vertical Gold Sidebar Divider
add_tile([0x18]*8, [(C_DYEL<<4)|C_BLK]*8)

# 5: Left Molded Royal-Blue Pillar (Light Blue left bevel on Dark Blue)
add_tile(rows_to_bits([
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
]), [(C_LBL<<4)|C_DBL]*8)

# 6: Right Molded Royal-Blue Pillar (Cyan/Light Blue trim on Dark Blue)
add_tile(rows_to_bits([
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
]), [(C_LBL<<4)|C_DBL]*8)

# 7: Molded Blue Stand Base (Horizontal Tray)
add_tile(rows_to_bits([
    "########",
    "########",
    "........",
    "........",
    "########",
    "########",
    "........",
    "........",
]), [(C_LBL<<4)|C_DBL]*2 + [(C_DBL<<4)|C_DBL]*2 + [(C_LBL<<4)|C_DBL]*2 + [(C_BLK<<4)|C_BLK]*2)

# 8: Left Stand Foot
add_tile(rows_to_bits([
    "....####",
    "...#####",
    "..######",
    ".#######",
    "########",
    "########",
    "........",
    "........",
]), [(C_LBL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*4 + [(C_BLK<<4)|C_BLK]*2)

# 9: Right Stand Foot
add_tile(rows_to_bits([
    "####....",
    "#####...",
    "######..",
    "#######.",
    "########",
    "########",
    "........",
    "........",
]), [(C_LBL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*4 + [(C_BLK<<4)|C_BLK]*2)

# 10..11: Reserved clean spacers (Down drop arrow '↓' in Bright Yellow / Red on Black!)
add_tile(rows_to_bits([
    "...##...",
    "...##...",
    "...##...",
    ".######.",
    "..####..",
    "...##...",
    "........",
    "........",
]), [(C_CYN<<4)|C_BLK]*8) # 10: Drop guide arrow

add_tile([0]*8, [(C_DBL<<4)|C_DBL]*8) # 11: Solid Royal Blue

assert len(PGT) // 8 == 12

# === 12..39: 16x16 CIRCULAR WINDOW SLOTS & GLOSSY CHECKER DISCS (ZERO COLOR CLASH!) ===
# Circular disc mask inside 16x16 square: '#' = circular disc/hole, '.' = surrounding Royal Blue rack!
CIRCLE_16 = [
    "................",
    ".....######.....",
    "...##########...",
    "..############..",
    "..############..",
    ".##############.",
    ".##############.",
    ".##############.",
    ".##############.",
    ".##############.",
    ".##############.",
    "..############..",
    "..############..",
    "...##########...",
    ".....######.....",
    "................",
]

# Glossy ridged disc (concentric inner ring shows Dark Blue/shadow for 3D groove -> crisp tactile disc!)
DISC_16 = [
    "................",
    ".....######.....",
    "...##########...",
    "..############..",
    "..###......###..",
    ".###..####..###.",
    ".##..######..##.",
    ".##..######..##.",
    ".##..######..##.",
    ".##..######..##.",
    ".###..####..###.",
    "..###......###..",
    "..############..",
    "...##########...",
    ".....######.....",
    "................",
]

# Winning 4-in-a-Row Sparkling Star Disc!
WIN_16 = [
    "................",
    ".....######.....",
    "...##########...",
    "..####.##.####..",
    "..###..##..###..",
    ".####..##..####.",
    ".###.######.###.",
    ".##.########.##.",
    ".##.########.##.",
    ".###.######.###.",
    ".####..##..####.",
    "..###..##..###..",
    "..####.##.####..",
    "...##########...",
    ".....######.....",
    "................",
]

# 12..15: Empty Circular Window Cutout (Pure Black circle inside Royal Blue rack!)
add_16x16_grid(CIRCLE_16, [(C_BLK<<4)|C_DBL]*16)

# 16..19: Player Red Disc IN RACK (Bright Red + Light Red sheen + Dark Red bottom inside Royal Blue!)
add_16x16_grid(DISC_16,
    [(C_LRED<<4)|C_DBL]*4 + [(C_RED<<4)|C_DBL]*8 + [(C_DRED<<4)|C_DBL]*4
)

# 20..23: CPU Yellow Disc IN RACK (Bright Yellow + Dark Yellow bottom inside Royal Blue!)
add_16x16_grid(DISC_16,
    [(C_LYEL<<4)|C_DBL]*11 + [(C_DYEL<<4)|C_DBL]*5
)

# 24..27: Winning Red Disc IN RACK (Sparkling White star band + Red inside Royal Blue!)
add_16x16_grid(WIN_16,
    [(C_WHT<<4)|C_DBL]*4 + [(C_RED<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*4 + [(C_RED<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*4
)

# 28..31: Winning Yellow Disc IN RACK (Sparkling White star band + Yellow inside Royal Blue!)
add_16x16_grid(WIN_16,
    [(C_WHT<<4)|C_DBL]*4 + [(C_LYEL<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*4 + [(C_LYEL<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*4
)

# 32..35: Floating Red Disc ON BLACK (for Drop Staging Track above rack & Sidebar Emblem!)
add_16x16_grid(DISC_16,
    [(C_LRED<<4)|C_BLK]*4 + [(C_RED<<4)|C_BLK]*8 + [(C_DRED<<4)|C_BLK]*4
)

# 36..39: Floating Yellow Disc ON BLACK (for CPU Drop Staging Track & Sidebar Emblem!)
add_16x16_grid(DISC_16,
    [(C_LYEL<<4)|C_BLK]*11 + [(C_DYEL<<4)|C_BLK]*5
)

assert len(PGT) // 8 == 40

# === 40..46: COMPACT COLUMN DIGITS '1'..'7' (Bright Cyan on Black) ===
NUM_ART = [
    ["...#....","..##....","...#....","...#....","..###..."], # 1
    ["..###...",".#...#..","...##...","..#.....",".#####.."], # 2
    [".####...",".....#..","..###...",".....#..",".####..."], # 3
    [".#..#...",".#..#...",".#####..","....#...","....#..."], # 4
    [".#####..",".#......",".####...",".....#..",".####..."], # 5
    ["..###...",".#......",".####...",".#...#..","..###..."], # 6
    [".#####..","....#...","...#....","..#.....","..#....."], # 7
]
for art in NUM_ART:
    b8 = [0, 0] + rows_to_bits(art) + [0]
    add_tile(b8, [(C_CYN<<4)|C_BLK]*8)

assert len(PGT) // 8 == 47
while len(PGT) // 8 < 48:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 48 * 8 and len(PCT) == 48 * 8

# === SPRITES (SGT): 16x16 Landing Slot Target Brackets (0..3) ===
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits(["#####...","##......","#.......","#.......","#.......","........","........","........"])) # 0: TL
add_spr(rows_to_bits(["...#####","......##",".......#",".......#",".......#","........","........","........"])) # 1: TR
add_spr(rows_to_bits(["........","........","........","#.......","#.......","#.......","##......","#####..."])) # 2: BL
add_spr(rows_to_bits(["........","........","........",".......#",".......#",".......#","......##","...#####"])) # 3: BR
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "c4_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "c4_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "c4_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Connect 4 assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
