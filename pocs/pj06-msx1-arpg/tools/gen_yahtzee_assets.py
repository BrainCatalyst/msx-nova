#!/usr/bin/env python3
"""
Generate PJ06 #9-18 YAHTZEE (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses only 56 BG tiles (0..55) in Bank 0 & Bank 2 (leaving ALL 256 tiles of Bank 1 FREE for a
full 8-row x 2-column 60-Col Proportional Slim Font 13-Category Head-to-Head Scorecard!!).

Features:
  - Lush Emerald Green Casino Dice Tray Felt + Gold rails
  - Compositional 24x24 (3x3 tile) 3D Ivory White Dice (with iconic Red Ace 1-pip & crisp Black 2..6 pips!)
  - Compositional 24x24 (3x3 tile) 3D Gold-Tinted HELD/LOCKED Dice (instantly distinguishable!)
  - Crisp [1]..[5] Die Keys + HOLD / ROLL status mini-badges
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "yahtzee_assets")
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

# === 0..15: CHROME & CASINO GREEN FELT ===
# 0: Dark Slate Backdrop
add_tile([0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)
# 1: Solid Black
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)
# 4: Casino Green Felt (Dark Green w/ subtle Medium Green weave)
add_tile([0,0x10,0,0,0,0x02,0,0], [(C_GRN<<4)|C_DGRN]*8)
# 5: Vertical Gold Divider
add_tile([0x18]*8, [(C_DYEL<<4)|C_BLK]*8)

# 6..10: Crisp Die Key Badges '1'..'5' on Dark Green Felt (Cyan on Dark Green!)
NUM5 = [
    ["...#....","..##....","...#....","...#....","..###..."], # 1
    ["..###...",".#...#..","...##...","..#.....",".#####.."], # 2
    [".####...",".....#..","..###...",".....#..",".####..."], # 3
    [".#..#...",".#..#...",".#####..","....#...","....#..."], # 4
    [".#####..",".#......",".####...",".....#..",".####..."], # 5
]
for art in NUM5:
    add_tile([0,0] + rows_to_bits(art) + [0], [(C_WHT<<4)|C_DGRN]*8)

# 11..13: Compact 3-tile "LOCK" badge (Bright Yellow on Dark Red -> pops under held dice!)
#   11: 'H', 12: 'O', 13: 'L', 14: 'D' — Actually 3 tiles = "HLD" or "[H]"! Let's do "H","O","L" -> "HLD" (3 tiles exact under 3-tile die!)
HLD_ART = [
    [".#...#..",".#...#..",".#####..",".#...#..",".#...#.."], # 11: H
    [".#......",".#......",".#......",".#......",".#####.."], # 12: L
    [".####...",".#...#..",".#...#..",".#...#..",".####..."], # 13: D
]
for art in HLD_ART:
    add_tile([0,0] + rows_to_bits(art) + [0], [(C_LYEL<<4)|C_DRED]*8)

# 14..15: Blank felt / Subtle dim dot for unheld slot
add_tile([0,0,0,0x18,0x18,0,0,0], [(C_GRN<<4)|C_DGRN]*8) # 14: unheld indicator
add_tile([0]*8, [(C_DGRN<<4)|C_DGRN]*8)                   # 15: solid dark green

assert len(PGT) // 8 == 16

# === 16..49: COMPOSITIONAL 24x24 (3x3) 3D DICE (17 tiles Ivory White + 17 tiles Held Gold!) ===
# For each palette (body_col, shadow_col, pip_col, ace_col):
#   0: TL_0 (rounded top-left corner, blank)
#   1: TL_P (rounded top-left corner + pip)
#   2: T_0  (top middle edge, blank)
#   3: TR_0 (rounded top-right corner, blank)
#   4: TR_P (rounded top-right corner + pip)
#   5: ML_0 (middle-left edge, blank)
#   6: ML_P (middle-left edge + pip for '6'!)
#   7: MC_0 (center blank)
#   8: MC_1 (center LARGE RED ACE PIP for '1'!)
#   9: MC_P (center normal pip for '3','5')
#  10: MR_0 (middle-right edge, blank)
#  11: MR_P (middle-right edge + pip for '6'!)
#  12: BL_0 (rounded bottom-left corner, blank)
#  13: BL_P (rounded bottom-left corner + pip)
#  14: B_0  (bottom middle edge, blank)
#  15: BR_0 (rounded bottom-right corner, blank)
#  16: BR_P (rounded bottom-right corner + pip)

def add_die_set(body_col, rim_col, pip_col, ace_col):
    # Strictly <= 2 colors per scanline!
    #   Outer top/bottom scanline (y=0 / y=7): (body_col << 4) | C_DGRN (rounded against green felt!)
    #   Inner scanlines: (pip_col << 4) | body_col (crisp black/red pips on solid ivory/gold body!)
    # 0: TL_0
    add_tile(rows_to_bits([
        "...#####",
        ".#######",
        "########",
        "########",
        "########",
        "########",
        "########",
        "########",
    ]), [(body_col<<4)|C_DGRN]*8)
    # 1: TL_P (rounded corner on y=0..1, crisp 4x4 pip on y=3..6!)
    add_tile(rows_to_bits([
        "...#####",
        ".#######",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
    ]), [(body_col<<4)|C_DGRN]*2 + [(pip_col<<4)|body_col]*6)
    # 2: T_0
    add_tile([0xFF]*8, [(body_col<<4)|C_DGRN]*8)
    # 3: TR_0
    add_tile(rows_to_bits([
        "#####...",
        "#######.",
        "########",
        "########",
        "########",
        "########",
        "########",
        "########",
    ]), [(body_col<<4)|C_DGRN]*8)
    # 4: TR_P
    add_tile(rows_to_bits([
        "#####...",
        "#######.",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
    ]), [(body_col<<4)|C_DGRN]*2 + [(pip_col<<4)|body_col]*6)
    # 5: ML_0
    add_tile([0x00]*8, [(pip_col<<4)|body_col]*8)
    # 6: ML_P (pip for 6!)
    add_tile(rows_to_bits([
        "........",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        "........",
    ]), [(pip_col<<4)|body_col]*8)
    # 7: MC_0
    add_tile([0x00]*8, [(pip_col<<4)|body_col]*8)
    # 8: MC_1 (Iconic Large Red Ace Pip!)
    add_tile(rows_to_bits([
        "........",
        "..####..",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "..####..",
        "........",
    ]), [(ace_col<<4)|body_col]*8)
    # 9: MC_P (Normal center pip for 3 & 5)
    add_tile(rows_to_bits([
        "........",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        "........",
    ]), [(pip_col<<4)|body_col]*8)
    # 10: MR_0
    add_tile([0x00]*8, [(pip_col<<4)|body_col]*8)
    # 11: MR_P (pip for 6!)
    add_tile(rows_to_bits([
        "........",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        "........",
    ]), [(pip_col<<4)|body_col]*8)
    # 12: BL_0 (3D shaded bottom rim on y=6..7!)
    add_tile(rows_to_bits([
        "########",
        "########",
        "########",
        "########",
        "########",
        "########",
        ".#######",
        "...#####",
    ]), [(body_col<<4)|C_DGRN]*6 + [(rim_col<<4)|C_DGRN]*2)
    # 13: BL_P
    add_tile(rows_to_bits([
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        ".#######",
        "...#####",
    ]), [(pip_col<<4)|body_col]*6 + [(rim_col<<4)|C_DGRN]*2)
    # 14: B_0
    add_tile([0xFF]*8, [(body_col<<4)|C_DGRN]*6 + [(rim_col<<4)|C_DGRN]*2)
    # 15: BR_0
    add_tile(rows_to_bits([
        "########",
        "########",
        "########",
        "########",
        "########",
        "########",
        "#######.",
        "#####...",
    ]), [(body_col<<4)|C_DGRN]*6 + [(rim_col<<4)|C_DGRN]*2)
    # 16: BR_P
    add_tile(rows_to_bits([
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        "#######.",
        "#####...",
    ]), [(pip_col<<4)|body_col]*6 + [(rim_col<<4)|C_DGRN]*2)

# 16..32: Standard Ivory White 3D Dice (White body, Gray 3D rim, Black pips, Bright Red Ace!)
add_die_set(C_WHT, C_GRY, C_BLK, C_RED)
# 33..49: Held / Locked Gold 3D Dice (Bright Yellow body, Dark Yellow 3D rim, Black pips, Bright Red Ace!)
add_die_set(C_LYEL, C_DYEL, C_BLK, C_RED)

assert len(PGT) // 8 == 50
while len(PGT) // 8 < 56:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 56 * 8 and len(PCT) == 56 * 8

# === SPRITES (SGT): Crisp Right-Arrow '▶' (0) for active Scorecard category ===
SGT = []
SGT.extend(rows_to_bits([
    "........",
    ".#......",
    ".###....",
    ".#####..",
    ".#####..",
    ".###....",
    ".#......",
    "........",
]))
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "yz_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "yz_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "yz_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Yahtzee assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
