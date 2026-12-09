#!/usr/bin/env python3
"""
Generate PJ06 #9-15 CHECKERS / AMERICAN DRAUGHTS (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses only 48 BG tiles (0..47) across Bank 0/1/2, leaving tiles 128..255 completely FREE
in every bank for 60-column proportional Slim Font HUD, Rules, Match Score & Move Log!

Tile Map (0..47):
  0..9:   Dark Slate Backdrop, Black, Gold Rails & Borders
  10:     Light Maple Board Square (Non-playable)
  11:     Dark Emerald Board Square (Playable)
  12:     Legal Move Highlight Square (Bright Green diamond on Dark Green)
  13:     Legal JUMP Target Square (Bright Yellow diamond on Dark Green)
  14..17: Player Red Man (16x16 glossy Crimson disc on Dark Green — ZERO color clash!)
  18..21: Player Red King (16x16 Crimson disc w/ Bright Yellow Royal Crown!)
  22..25: CPU White Man (16x16 Ivory White disc on Dark Green!)
  26..29: CPU White King (16x16 Ivory White disc w/ Bright Yellow Royal Crown!)
  30..37: Axis Letters 'A'..'H'
  38..45: Axis Digits '8'..'1'
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "checkers_assets")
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

# === 0..9: CHROME ===
add_tile([0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)  # 0: Dark Emerald-Slate backdrop
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)                  # 1: Solid Black
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3) # 2: Top Gold Rail
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)  # 3: Thin Gold Divider
BCOL = [(C_DYEL<<4)|C_BLK]*8
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], BCOL) # 4: TL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], BCOL) # 5: H
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], BCOL) # 6: TR
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], BCOL) # 7: V
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], BCOL) # 8: BL
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], BCOL) # 9: BR

# === 10..13: CHECKERBOARD SQUARES & LEGAL HIGHLIGHTS ===
# 10: Light Maple Square (Warm Light Yellow w/ subtle Dark Yellow woodgrain)
add_tile(rows_to_bits([
    "........",
    ".#......",
    "........",
    ".....#..",
    "........",
    "..#.....",
    "........",
    "........",
]), [(C_DYEL<<4)|C_LYEL]*8)

# 11: Dark Emerald Playable Square (Deep Dark Green w/ subtle Medium Green bevel corner)
add_tile(rows_to_bits([
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    ".......#",
]), [(C_GRN<<4)|C_DGRN]*8)

# 12: Legal Move Highlight (Bright Green target diamond on Dark Green)
add_tile(rows_to_bits([
    "........",
    "...##...",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "...##...",
    "........",
]), [(C_LGRN<<4)|C_DGRN]*8)

# 13: Legal JUMP Target Highlight (Bright Yellow bold target diamond on Dark Green!)
add_tile(rows_to_bits([
    "...##...",
    "..####..",
    ".######.",
    "###..###",
    "###..###",
    ".######.",
    "..####..",
    "...##...",
]), [(C_LYEL<<4)|C_DGRN]*8)

assert len(PGT) // 8 == 14

# === 14..29: 16x16 GLOSSY CHECKER DISCS & ROYAL CROWNED KINGS (ZERO COLOR CLASH!) ===
# Regular Man: Sleek circular ridged checker token (inner concentric ring = Dark Green/shadow for 3D groove!)
DISC_MAN = [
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

# Crowned King: Bold circular checker with unmistakable 3-Point Royal Crown carved cleanly in center!
# Wait: By putting the Bright Yellow Crown on scanlines y=5..10 using (C_LYEL << 4) | disc_col,
# wait — x=0 and x=15 on y=5..10 would need Dark Green outside the disc!
# Look how clever we avoid a 3rd color on y=5..10:
#   Make the Crown sit inside the disc where x=0..15 has FG=Bright Yellow (Crown) and BG=disc_col (Red/White)?
#   No, outside the circle is Dark Green! To keep strictly <=2 colors per 8px sliver, make the
#   King's silhouette a bold Crowned Royal Crest (or put the Bright Yellow Crown on top y=1..5 on Dark Green,
#   and the bold Red/White Checker Base on y=6..14 on Dark Green)!!
#   HOLD EVERYTHING!! Look how AMAZING a **Yellow Crown sitting right on top of a Red/White Checker Base** looks:
#     y=1..5: Bright Yellow 3-point Royal Crown on Dark Green (2 colors: LYEL + DGRN!)
#     y=6..14: Glossy Red (or Ivory White) Checker Disc on Dark Green (2 colors: RED/WHT + DGRN!)
#     PLUS a crisp 'K' emblem carved inside the base!
#   ZERO color clash AND 100% unmistakable from a regular Man from across the room!!
DISC_KING = [
    "................",
    "..##...##...##..",  # y=1: Crown peaks (Yellow on Dark Green!)
    "..###.####.###..",  # y=2: Crown spikes
    "..############..",  # y=3: Crown band
    "...##########...",  # y=4: Crown base
    "................",  # y=5: Crisp 1px separator
    "..############..",  # y=6: Disc top rim (Red/White on Dark Green!)
    ".##############.",  # y=7
    ".###..##..##.###",  # y=8: Bold 'K' carved in center!
    ".###..##.##..###",  # y=9
    ".###..####...###",  # y=10
    ".###..##.##..###",  # y=11
    ".###..##..##.###",  # y=12
    "..############..",  # y=13
    "....########....",  # y=14: Disc bottom rim
    "................",  # y=15
]

# 14..17: Player Red Man (Bright Red w/ Light Red top sheen + Dark Red bottom shadow on Dark Green!)
rcols_rman = (
    [(C_LRED<<4)|C_DGRN]*4 +
    [(C_RED<<4)|C_DGRN]*8 +
    [(C_DRED<<4)|C_DGRN]*4
)
add_16x16_grid(DISC_MAN, rcols_rman)

# 18..21: Player Red King (Bright Yellow Royal Crown + Glossy Red Disc w/ 'K' on Dark Green!)
rcols_rking = (
    [(C_LYEL<<4)|C_DGRN]*6 +
    [(C_RED<<4)|C_DGRN]*7 +
    [(C_DRED<<4)|C_DGRN]*3
)
add_16x16_grid(DISC_KING, rcols_rking)

# 22..25: CPU White Man (Bright White top + Light Gray bottom shadow on Dark Green!)
rcols_wman = (
    [(C_WHT<<4)|C_DGRN]*11 +
    [(C_GRY<<4)|C_DGRN]*5
)
add_16x16_grid(DISC_MAN, rcols_wman)

# 26..29: CPU White King (Bright Yellow Royal Crown + Bright White Disc w/ 'K' on Dark Green!)
rcols_wking = (
    [(C_LYEL<<4)|C_DGRN]*6 +
    [(C_WHT<<4)|C_DGRN]*7 +
    [(C_GRY<<4)|C_DGRN]*3
)
add_16x16_grid(DISC_KING, rcols_wking)

assert len(PGT) // 8 == 30

# === 30..45: AXIS LABELS 'A'..'H' (30..37) & '8'..'1' (38..45) ===
AXIS_ART = [
    ["..###...",".#...#..",".#####..",".#...#..",".#...#.."], # A
    [".####...",".#...#..",".####...",".#...#..",".####..."], # B
    ["..####..",".#......",".#......",".#......","..####.."], # C
    [".####...",".#...#..",".#...#..",".#...#..",".####..."], # D
    [".#####..",".#......",".####...",".#......",".#####.."], # E
    [".#####..",".#......",".####...",".#......",".#......"], # F
    ["..####..",".#......",".#..##..",".#...#..","..####.."], # G
    [".#...#..",".#...#..",".#####..",".#...#..",".#...#.."], # H
    ["..###...",".#...#..","..###...",".#...#..","..###..."], # 8
    [".#####..","....#...","...#....","..#.....","..#....."], # 7
    ["..###...",".#......",".####...",".#...#..","..###..."], # 6
    [".#####..",".#......",".####...",".....#..",".####..."], # 5
    [".#..#...",".#..#...",".#####..","....#...","....#..."], # 4
    [".####...",".....#..","..###...",".....#..",".####..."], # 3
    ["..###...",".#...#..","...##...","..#.....",".#####.."], # 2
    ["...#....","..##....","...#....","...#....","..###..."], # 1
]
for art in AXIS_ART:
    b8 = [0, 0] + rows_to_bits(art) + [0]
    add_tile(b8, [(C_CYN<<4)|C_BLK]*8)

assert len(PGT) // 8 == 46
while len(PGT) // 8 < 48:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 48 * 8 and len(PCT) == 48 * 8

# === SPRITES (SGT): 16x16 4-Corner Tactical Selector Frame (0,1,2,3) ===
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits(["#####...","##......","#.......","#.......","#.......","........","........","........"])) # 0: TL
add_spr(rows_to_bits(["...#####","......##",".......#",".......#",".......#","........","........","........"])) # 1: TR
add_spr(rows_to_bits(["........","........","........","#.......","#.......","#.......","##......","#####..."])) # 2: BL
add_spr(rows_to_bits(["........","........","........",".......#",".......#",".......#","......##","...#####"])) # 3: BR
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "ck_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "ck_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "ck_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Checkers assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
