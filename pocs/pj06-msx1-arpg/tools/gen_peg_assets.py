#!/usr/bin/env python3
"""
Generate PJ06 #9-20 PEG SOLITAIRE (Rev 2 — Slender 3D Standing Pegs & Recessed Drilled Holes!)
MSX1 SCREEN 2 (32x24 + 60-Col Slim Font, Zero TMS9918A Color Clash!)

Every 16x16 board cell features:
  - Small, realistic 6x5 recessed drilled wooden peg holes with warm bottom lip bevels
  - Slender 3D turned standing pegs (6px rounded knob head + sleek 4px cylindrical shaft +
    right-side cast shadow on the walnut wood) with true TMS9918A left-lit / right-shaded
    cylindrical 3D lighting across the center tile seam!
  - Selected Gold Peg physically hovers 1px lifted above its socket ready to jump!
  - Side Marble/Peg Gutters store sleek slim captured pegs matching the board!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "peg_assets")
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

def rows_to_bits(rows):
    out = []
    for r in rows:
        assert len(r) == 8, f"Expected 8 chars, got {len(r)}: {r}"
        v = 0
        for i, ch in enumerate(r):
            if ch == '#':
                v |= (1 << (7 - i))
        out.append(v)
    return out

def add_tile(b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    PGT.extend(b8)
    PCT.extend(c8)
    return (len(PGT) // 8) - 1

def add_16x16_cell(grid16, col_L, col_R):
    assert len(grid16) == 16 and len(col_L) == 16 and len(col_R) == 16
    for by in (0, 8):
        for bx in (0, 8):
            sub_rows = [grid16[by + y][bx : bx + 8] for y in range(8)]
            cols = col_L if bx == 0 else col_R
            add_tile(rows_to_bits(sub_rows), [cols[by + y] for y in range(8)])

# ============================================================================
# 0..15: CHROME, EMERALD FELT, CARVED WALNUT TRAY & SLIM CAPTURED-PEG GUTTERS
# ============================================================================
add_tile([0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)  # 0: Dark Slate Backdrop
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)                  # 1: Solid Black
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3) # 2: Thick Gold Rail
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)  # 3: Thin Gold Divider
add_tile([0,0x10,0,0,0,0x02,0,0], [(C_GRN<<4)|C_DGRN]*8) # 4: Emerald Baize Tabletop Felt

# 5: Carved Warm Walnut Wood Panel (subtle woodgrain texture on invalid corners!)
add_tile(rows_to_bits([
    "........",
    "..##....",
    "........",
    ".....##.",
    "........",
    ".##.....",
    "........",
    "....##..",
]), [(C_DYEL<<4)|C_DRED]*8)

# 6: Walnut Board Top Bevel Rim (on Emerald Felt)
add_tile(rows_to_bits([
    "........",
    "........",
    "########",
    "########",
    "........",
    "########",
    "........",
    "........",
]), [(C_BLK<<4)|C_DGRN]*2 + [(C_BLK<<4)|C_DGRN] + [(C_LYEL<<4)|C_DRED] + [(C_DYEL<<4)|C_DRED]*4)

# 7: Walnut Board Bottom Bevel Rim (on Emerald Felt)
add_tile(rows_to_bits([
    "........",
    "........",
    "########",
    "........",
    "########",
    "########",
    "........",
    "........",
]), [(C_DYEL<<4)|C_DRED]*4 + [(C_BLK<<4)|C_DRED] + [(C_BLK<<4)|C_DGRN] + [(C_BLK<<4)|C_DGRN]*2)

# 8..9: Walnut Board Left & Right Rims
add_tile(rows_to_bits([
    "..######",
    "..######",
    "..######",
    "..######",
    "..######",
    "..######",
    "..######",
    "..######",
]), [(C_DRED<<4)|C_DGRN]*8)
add_tile(rows_to_bits([
    "######..",
    "######..",
    "######..",
    "######..",
    "######..",
    "######..",
    "######..",
    "######..",
]), [(C_DRED<<4)|C_DGRN]*8)

# 10..13: Four Rounded Bevel Corners (TL, TR, BL, BR)
add_tile(rows_to_bits([
    "........",
    "........",
    "....####",
    "...#####",
    "..######",
    "..######",
    "..######",
    "..######",
]), [(C_DRED<<4)|C_DGRN]*8)
add_tile(rows_to_bits([
    "........",
    "........",
    "####....",
    "#####...",
    "######..",
    "######..",
    "######..",
    "######..",
]), [(C_DRED<<4)|C_DGRN]*8)
add_tile(rows_to_bits([
    "..######",
    "..######",
    "..######",
    "..######",
    "...#####",
    "....####",
    "........",
    "........",
]), [(C_DRED<<4)|C_DGRN]*8)
add_tile(rows_to_bits([
    "######..",
    "######..",
    "######..",
    "######..",
    "#####...",
    "####....",
    "........",
    "........",
]), [(C_DRED<<4)|C_DGRN]*8)

# 14: Empty Side Peg Gutter Channel (dark recessed tray on Emerald Felt)
add_tile(rows_to_bits([
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
]), [(C_BLK<<4)|C_DGRN]*8)

# 15: Captured Slim Peg resting inside Side Gutter!
add_tile(rows_to_bits([
    "........",
    "..####..",
    "..####..",
    "...##...",
    "...##...",
    "...##...",
    "..####..",
    "........",
]), [
    (C_BLK<<4)|C_BLK,
    (C_WHT<<4)|C_BLK,
    (C_CYN<<4)|C_BLK,
    (C_LBL<<4)|C_BLK,
    (C_LBL<<4)|C_BLK,
    (C_DBL<<4)|C_BLK,
    (C_DBL<<4)|C_BLK,
    (C_BLK<<4)|C_BLK,
])

assert len(PGT) // 8 == 16

# ============================================================================
# 16..39: SIX FULL-SIZE 16x16 CARVED BOARD CELLS — SLENDER 3D STANDING PEGS!
# ============================================================================
# 16..19: Small, Realistic Drilled Wooden Peg Hole (6x5 oval hole + warm lower lip!)
SOCKET_GRID = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......####......",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    "......####......",
    "......####......",  # subtle warm wood bottom-rim bevel!
    "................",
    "................",
]
SOCKET_COL = [(C_BLK<<4)|C_DRED]*13 + [(C_DYEL<<4)|C_DRED]*3
add_16x16_cell(SOCKET_GRID, SOCKET_COL, SOCKET_COL)

# 20..23: Center GOLDEN TARGET STAR Socket (brass inlaid ring around small drilled hole!)
TARGET_GRID = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....######.....",
    "....##....##....",
    "...#..####..#...",
    "...#.######.#...",
    "...#.######.#...",
    "...#.######.#...",
    "...#..####..#...",
    "....##....##....",
    ".....######.....",
    "................",
]
TARGET_COL = (
    [(C_DYEL<<4)|C_DRED]*6 +
    [(C_LYEL<<4)|C_DRED]*2 +
    [(C_LYEL<<4)|C_BLK]*5 +
    [(C_LYEL<<4)|C_DRED]*2 +
    [(C_DYEL<<4)|C_DRED]
)
# Wait: on y=8..12, outer x=0..2 and x=13..15 would become C_BLK if bg=C_BLK! Keep bg=C_DRED for zero black boxes!
TARGET_GRID_CLEAN = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......####......",
    "....##....##....",
    "...#........#...",
    "...#..####..#...",
    "...#..####..#...",
    "...#........#...",
    "....##....##....",
    "......####......",
    "................",
    "................",
]
TARGET_COL_CLEAN = [(C_DYEL<<4)|C_DRED]*6 + [(C_LYEL<<4)|C_DRED]*8 + [(C_DYEL<<4)|C_DRED]*2
add_16x16_cell(TARGET_GRID_CLEAN, TARGET_COL_CLEAN, TARGET_COL_CLEAN)

# 24..27: SLENDER 3D STANDING SAPPHIRE PEG!
# 6px rounded pin-head (y=1..5) + slim 4px cylindrical shaft (y=6..10) + dark drilled hole & right cast shadow (y=11..12)!
# True left-lit / right-shaded cylindrical 3D lighting across the x=7|x=8 TMS9918A tile boundary!
PEG_GRID = [
    "................",
    "......####......",  # y=1: Rounded knob crown
    ".....######.....",  # y=2: Knob upper
    ".....######.....",  # y=3: Knob mid
    ".....######.....",  # y=4: Knob lower
    "......####......",  # y=5: Turned neck collar
    "......####......",  # y=6: Slim cylindrical shaft
    "......####......",  # y=7: Slim cylindrical shaft
    "......####......",  # y=8: Slim cylindrical shaft
    "......####......",  # y=9: Slim cylindrical shaft
    "......####......",  # y=10: Shaft entering socket
    ".....########...",  # y=11: Dark socket + right cast shadow!
    "......#######...",  # y=12: Base shadow + right cast shadow!
    "......####......",  # y=13: Warm wooden hole lip highlight!
    "................",
    "................",
]
SAPPHIRE_PEG_L = [
    (C_BLK<<4)|C_DRED,
    (C_WHT<<4)|C_DRED,  # y=1: Crisp white specular glint on left crown!
    (C_CYN<<4)|C_DRED,  # y=2: Bright cyan lit knob!
    (C_CYN<<4)|C_DRED,  # y=3
    (C_LBL<<4)|C_DRED,  # y=4
    (C_LBL<<4)|C_DRED,  # y=5: Collar
    (C_CYN<<4)|C_DRED,  # y=6: Lit left shaft
    (C_LBL<<4)|C_DRED,  # y=7
    (C_LBL<<4)|C_DRED,  # y=8
    (C_LBL<<4)|C_DRED,  # y=9
    (C_DBL<<4)|C_DRED,  # y=10: Entering socket shadow
    (C_BLK<<4)|C_DRED,  # y=11: Dark socket
    (C_BLK<<4)|C_DRED,  # y=12
    (C_DYEL<<4)|C_DRED, # y=13: Warm wood lip
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
SAPPHIRE_PEG_R = [
    (C_BLK<<4)|C_DRED,
    (C_CYN<<4)|C_DRED,  # y=1: Shaded right crown
    (C_LBL<<4)|C_DRED,  # y=2: Shaded right knob
    (C_LBL<<4)|C_DRED,  # y=3
    (C_DBL<<4)|C_DRED,  # y=4
    (C_DBL<<4)|C_DRED,  # y=5: Shaded collar
    (C_DBL<<4)|C_DRED,  # y=6: Shaded right shaft!
    (C_DBL<<4)|C_DRED,  # y=7
    (C_DBL<<4)|C_DRED,  # y=8
    (C_DBL<<4)|C_DRED,  # y=9
    (C_DBL<<4)|C_DRED,  # y=10
    (C_BLK<<4)|C_DRED,  # y=11: Socket + cast shadow to right!
    (C_BLK<<4)|C_DRED,  # y=12
    (C_DYEL<<4)|C_DRED, # y=13: Warm wood lip
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
add_16x16_cell(PEG_GRID, SAPPHIRE_PEG_L, SAPPHIRE_PEG_R)

# 28..31: SELECTED BRIGHT GOLD PEG — Physically lifted 1px ABOVE its dark hole ready to jump!
GOLD_LIFT_GRID = [
    "......####......",  # y=0: Lifted 1px higher!
    ".....######.....",  # y=1
    ".....######.....",  # y=2
    ".....######.....",  # y=3
    "......####......",  # y=4: Turned collar
    "......####......",  # y=5: Slim shaft
    "......####......",  # y=6
    "......####......",  # y=7
    "......####......",  # y=8
    "......####......",  # y=9: Tapered peg tip hovering above hole!
    "................",  # y=10: 1px clean air gap showing peg is lifted!
    ".....######.....",  # y=11: Empty dark socket underneath!
    "......####......",  # y=12
    "......####......",  # y=13: Warm wood lip
    "................",
    "................",
]
GOLD_PEG_L = [
    (C_WHT<<4)|C_DRED,  # y=0: Sparkling white-gold crown!
    (C_WHT<<4)|C_DRED,  # y=1
    (C_LYEL<<4)|C_DRED, # y=2
    (C_LYEL<<4)|C_DRED, # y=3
    (C_LYEL<<4)|C_DRED, # y=4
    (C_WHT<<4)|C_DRED,  # y=5: Lit gold shaft
    (C_LYEL<<4)|C_DRED, # y=6
    (C_LYEL<<4)|C_DRED, # y=7
    (C_LYEL<<4)|C_DRED, # y=8
    (C_DYEL<<4)|C_DRED, # y=9
    (C_BLK<<4)|C_DRED,  # y=10: Air gap
    (C_BLK<<4)|C_DRED,  # y=11: Dark socket beneath lifted peg!
    (C_BLK<<4)|C_DRED,  # y=12
    (C_DYEL<<4)|C_DRED, # y=13
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
GOLD_PEG_R = [
    (C_LYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
add_16x16_cell(GOLD_LIFT_GRID, GOLD_PEG_L, GOLD_PEG_R)

# 32..35: Legal Jump Target — Bright Emerald-Green Landing Ring framing the peg socket!
LAND_GRID = [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....######.....",
    "...##########...",
    "..###......###..",
    "..##...##...##..",
    "..##..####..##..",
    "..##..####..##..",
    "..##...##...##..",
    "..###......###..",
    "...##########...",
    ".....######.....",
    "................",
]
LAND_COL = [(C_GRN<<4)|C_DRED]*6 + [(C_LGRN<<4)|C_DRED]*8 + [(C_GRN<<4)|C_DRED]*2
add_16x16_cell(LAND_GRID, LAND_COL, LAND_COL)

# 36..39: Champion 1-Peg Victory Crowned Gold-Knob & Ruby-Shaft Trophy Peg!
CHAMP_PEG_L = [
    (C_BLK<<4)|C_DRED,
    (C_WHT<<4)|C_DRED,  # Sparkling white-gold crown!
    (C_LYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED, # Gold collar
    (C_LRED<<4)|C_DRED, # Lit Ruby shaft!
    (C_LRED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,  # Socket + cast shadow
    (C_BLK<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED, # Golden ring lip!
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
CHAMP_PEG_R = [
    (C_BLK<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_DYEL<<4)|C_DRED,
    (C_RED<<4)|C_DRED,  # Shaded Ruby shaft!
    (C_RED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_RED<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_LYEL<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
    (C_BLK<<4)|C_DRED,
]
add_16x16_cell(PEG_GRID, CHAMP_PEG_L, CHAMP_PEG_R)

assert len(PGT) // 8 == 40
while len(PGT) // 8 < 48:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 48 * 8 and len(PCT) == 48 * 8

# === SPRITES (SGT): 4-Corner 16x16 Blinking Selector Brackets (patterns 0..3) ===
SGT = []
SGT.extend(rows_to_bits([
    "#####...",
    "#####...",
    "##......",
    "##......",
    "##......",
    "........",
    "........",
    "........",
]))
SGT.extend(rows_to_bits([
    "...#####",
    "...#####",
    "......##",
    "......##",
    "......##",
    "........",
    "........",
    "........",
]))
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "##......",
    "##......",
    "##......",
    "#####...",
    "#####...",
]))
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "......##",
    "......##",
    "......##",
    "...#####",
    "...#####",
]))
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "peg_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "peg_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "peg_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Slender 3D Peg Solitaire assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
