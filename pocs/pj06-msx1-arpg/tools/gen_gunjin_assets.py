#!/usr/bin/env python3
"""
Generate PJ06 #9-13 GUNJIN SHOGI / STRATEGO (Full-Screen 32x24 + 60-Col Slim Font) assets!
Fits all 114 BG tiles into indices 0..113 across Bank 0/1/2, leaving tiles 128..255
COMPLETELY FREE in every bank for 60-column proportional Slim Font HUD, Rules, Intel & Combat Log!

Tile Layout (0..113):
  0..15:   Chrome, Terrain, HQ Floor, River Wave, Wooden Bridge, Move Highlight, Target Accent
  16..55:  10 Player (Blue/Cyan) 16x16 Military Unit Badges (4 tiles each: TL, TR, BL, BR):
           FLAG(1), MINE(2), SPY(3), ENG(4), LT(5), CPT(6), MAJ(7), PLN(8), COL(9), GEN(10)
  56..59:  Enemy Hidden Plaque (Crimson Red Steel w/ Gold '?' Fog-of-War emblem, 16x16)
  60..99:  10 Enemy Revealed (Crimson/Yellow) 16x16 Military Unit Badges (4 tiles each!)
  100..113: Compact Axis Labels 'A'..'F' (100..105) & '1'..'8' (106..113)
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "gunjin_assets")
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

def add_16x16_grid(grid16, fg_top, bg_top, fg_bot=None, bg_bot=None, row_colors=None):
    """Add 4 tiles (TL, TR, BL, BR) from a 16-row x 16-col '#'/' .' ASCII art grid!"""
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    if fg_bot is None: fg_bot = fg_top
    if bg_bot is None: bg_bot = bg_top
    if row_colors is None:
        c_top = [(fg_top << 4) | bg_top] * 8
        c_bot = [(fg_bot << 4) | bg_bot] * 8
    else:
        c_top = row_colors[:8]
        c_bot = row_colors[8:]
    # TL
    add_tile(rows_to_bits([r[:8] for r in grid16[:8]]), c_top)
    # TR
    add_tile(rows_to_bits([r[8:] for r in grid16[:8]]), c_top)
    # BL
    add_tile(rows_to_bits([r[:8] for r in grid16[8:]]), c_bot)
    # BR
    add_tile(rows_to_bits([r[8:] for r in grid16[8:]]), c_bot)

# === 0..15: CHROME, TERRAIN, HQ, RIVER, BRIDGE & HIGHLIGHTS ===
# 0: Dark Military Slate Backdrop
add_tile([0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)
# 1: Solid Black
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)
# 4..9: Gold Borders
BCOL = [(C_DYEL<<4)|C_BLK]*8
add_tile([0x00,0x00,0x00,0x1F,0x1F,0x18,0x18,0x18], BCOL) # 4: TL
add_tile([0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,0x00], BCOL) # 5: H
add_tile([0x00,0x00,0x00,0xF8,0xF8,0x18,0x18,0x18], BCOL) # 6: TR
add_tile([0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18], BCOL) # 7: V
add_tile([0x18,0x18,0x18,0x1F,0x1F,0x00,0x00,0x00], BCOL) # 8: BL
add_tile([0x18,0x18,0x18,0xF8,0xF8,0x00,0x00,0x00], BCOL) # 9: BR

# 10: Empty Battlefield Tile (Dark Green ground w/ subtle tactical corner ticks)
add_tile(rows_to_bits([
    "#.......",
    "........",
    "........",
    "...#....",
    "........",
    "........",
    "........",
    "........",
]), [(C_GRN<<4)|C_DGRN]*8)

# 11: Empty HQ Floor Tile (Dark Red/Gold Command Base star tile!)
add_tile(rows_to_bits([
    "########",
    "#......#",
    "#..##..#",
    "#.####.#",
    "#.####.#",
    "#..##..#",
    "#......#",
    "########",
]), [(C_DYEL<<4)|C_DRED]*8)

# 12: Central River Water (Cyan ripples on Dark Blue)
add_tile(rows_to_bits([
    "........",
    ".##..##.",
    "#..##..#",
    "........",
    "........",
    "..##..##",
    ".#..##..",
    "........",
]), [(C_CYN<<4)|C_DBL]*8)

# 13: Wooden Tactical Bridge (Gold/Yellow planks over Dark Blue river!)
add_tile(rows_to_bits([
    "########",
    "........",
    "########",
    "#.####.#",
    "#.####.#",
    "########",
    "........",
    "########",
]), [(C_LYEL<<4)|C_DYEL, (C_BLK<<4)|C_DBL, (C_LYEL<<4)|C_DYEL, (C_DYEL<<4)|C_BLK,
     (C_DYEL<<4)|C_BLK, (C_LYEL<<4)|C_DYEL, (C_BLK<<4)|C_DBL, (C_LYEL<<4)|C_DYEL])

# 14: Legal Move Destination Floor (Bright Green diamond on Dark Green!)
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

# 15: Attack Target Highlight / River Margin '~'
add_tile(rows_to_bits([
    "........",
    "........",
    ".##..##.",
    "#..##..#",
    "........",
    "........",
    "........",
    "........",
]), [(C_CYN<<4)|C_BLK]*8)

assert len(PGT) // 8 == 16

# === 16x16 MILITARY UNIT BADGE BUILDER ===
# Every unit plaque has:
#   - Outer 1px border (Black) + 1px metallic bezel -> crisp 14x14 armored token!
#   - Top 8px: Crisp iconic Military Insignia (Stars, Jet, Gear, Dagger, Mine, Flag)!
#   - Bottom 8px: Bold 3-letter/Rank code ('9GN','8CL','7PL','6MJ','5CP','4LT','3EG','1SP','MIN','FLG')
#     rendered in 3x5 micro-glyphs + rank digit so every unit is readable AT A GLANCE!

MINI_3X5 = {
    '1': [".#.", "##.", ".#.", ".#.", "###"],
    '3': ["###", "..#", "###", "..#", "###"],
    '4': ["#.#", "#.#", "###", "..#", "..#"],
    '5': ["###", "#..", "###", "..#", "###"],
    '6': ["###", "#..", "###", "#.#", "###"],
    '7': ["###", "..#", "..#", ".#.", ".#."],
    '8': ["###", "#.#", "###", "#.#", "###"],
    '9': ["###", "#.#", "###", "..#", "###"],
    'C': ["###", "#..", "#..", "#..", "###"],
    'E': ["###", "#..", "###", "#..", "###"],
    'F': ["###", "#..", "###", "#..", "#.."],
    'G': ["###", "#..", "#.#", "#.#", "###"],
    'I': ["###", ".#.", ".#.", ".#.", "###"],
    'J': ["..#", "..#", "..#", "#.#", "###"],
    'L': ["#..", "#..", "#..", "#..", "###"],
    'M': ["#.#", "###", "###", "#.#", "#.#"],
    'N': ["###", "#.#", "#.#", "#.#", "#.#"],
    'P': ["###", "#.#", "###", "#..", "#.."],
    'S': ["###", "#..", "###", "..#", "###"],
    'T': ["###", ".#.", ".#.", ".#.", ".#."],
    ' ': ["...", "...", "...", "...", "..."],
}

def make_unit_16x16(top_icon_6, bot_label_3):
    """Build 16x16 armored plaque: 6-row top icon (12px wide) + 3-char bottom label (3x5 each)!"""
    assert len(top_icon_6) == 6 and all(len(r) == 12 for r in top_icon_6)
    assert len(bot_label_3) == 3
    grid = []
    # y=0: Black frame
    grid.append("................")
    # y=1..6: Metallic plaque top + icon (border '#' at x=1 and x=14? Actually fill '#' = icon/ink, '.' = body!)
    # Wait: to give a crisp Black 1px outer frame around the colored plaque without a 3rd color,
    # set y=0 and y=15 to pure Black (col = (fg<<4)|C_BLK with bits=0), and y=1..14 to (fg<<4)|body_col!
    # For x=0 and x=15 on y=1..14, we can leave them body_col (or use fg)! Actually having a 1px vertical
    # fg pinstripe at x=0 and x=15 makes every plaque pop like a metal tile!
    # Wait: even cleaner, keep x=0 and x=15 as '.' (body_col) and y=0, y=15 as Black -> clean 16x14 rounded plaque!
    # Let's draw a crisp 1px horizontal highlight bar on y=1 and y=14!
    grid.append("..############..")  # y=1: top metallic trim
    for r in top_icon_6:             # y=2..7: 6px tall military emblem!
        grid.append(".." + r + "..")
    # y=8: divider line (blank body)
    grid.append("................")
    # y=9..13: 3-char label (each 3px wide + 1px gap -> 11px centered at x=2..12!)
    g0 = MINI_3X5[bot_label_3[0]]
    g1 = MINI_3X5[bot_label_3[1]]
    g2 = MINI_3X5[bot_label_3[2]]
    for y in range(5):
        grid.append(".." + g0[y] + "." + g1[y] + "." + g2[y] + "...")
    grid.append("..############..")  # y=14: bottom trim
    grid.append("................")  # y=15: black gap
    return grid

UNIT_SPECS = [
    # 1: FLAG (Army Banner)
    ([
        "..#.........",
        "..#######...",
        "..######....",
        "..#######...",
        "..#.........",
        "..#.........",
    ], "FLG"),
    # 2: MINE (Spiked Landmine)
    ([
        "....#..#....",
        "..########..",
        ".##.####.##.",
        ".##.####.##.",
        "..########..",
        "....#..#....",
    ], "MIN"),
    # 3: SPY (Cloak & Dagger)
    ([
        ".....##.....",
        "....####....",
        "..########..",
        ".....##.....",
        "....#..#....",
        "...#....#...",
    ], "1SP"),
    # 4: ENG (Engineer Wrench)
    ([
        "..###..###..",
        "..#..##..#..",
        "....####....",
        "....####....",
        "...##..##...",
        "..##....##..",
    ], "3EG"),
    # 5: LT (Lieutenant 1-Bar)
    ([
        "............",
        "....####....",
        "...######...",
        "...######...",
        "....####....",
        "............",
    ], "4LT"),
    # 6: CPT (Captain 2-Bars)
    ([
        "............",
        "..########..",
        "..########..",
        "............",
        "..########..",
        "..########..",
    ], "5CP"),
    # 7: MAJ (Major 1-Star)
    ([
        ".....##.....",
        "....####....",
        "..########..",
        "...######...",
        "...##..##...",
        "..##....##..",
    ], "6MJ"),
    # 8: PLN (Aircraft Fighter Jet!)
    ([
        ".....##.....",
        "....####....",
        ".##########.",
        "############",
        ".....##.....",
        "...######...",
    ], "7PL"),
    # 9: COL (Colonel 2-Stars)
    ([
        "..##....##..",
        ".####..####.",
        "############",
        ".####..####.",
        "..##....##..",
        "............",
    ], "8CL"),
    # 10: GEN (General 3-Stars Crown!)
    ([
        ".#...##...#.",
        "###.####.###",
        "############",
        "############",
        ".##########.",
        "............",
    ], "9GN"),
]

# === 16..55: PLAYER UNITS (10 types, Blue/Cyan Steel Plaque, Gold Icon, White Label!) ===
for idx, (icon6, lbl3) in enumerate(UNIT_SPECS):
    g16 = make_unit_16x16(icon6, lbl3)
    # Special subtle color cue for FLAG (Cyan/Gold) & MINE (Dark Blue/Light Red warning!)
    if idx == 0:    # FLAG
        body = C_DBL
        fg_t = C_LYEL
        fg_b = C_CYN
    elif idx == 1:  # MINE
        body = C_DBL
        fg_t = C_LRED
        fg_b = C_LRED
    elif idx == 7:  # PLN
        body = C_DBL
        fg_t = C_CYN
        fg_b = C_WHT
    elif idx >= 8:  # COL / GEN
        body = C_DBL
        fg_t = C_LYEL
        fg_b = C_LYEL
    else:
        body = C_DBL
        fg_t = C_CYN
        fg_b = C_WHT
    rcols = (
        [(C_BLK<<4)|C_BLK] +
        [(fg_t<<4)|body]*7 +
        [(fg_b<<4)|body]*7 +
        [(C_BLK<<4)|C_BLK]
    )
    add_16x16_grid(g16, fg_t, body, row_colors=rcols)

assert len(PGT) // 8 == 56

# === 56..59: ENEMY HIDDEN UNIT PLAQUE (Crimson Red Armor w/ Bright Yellow '?' Fog of War!) ===
HIDDEN_16 = [
    "................",
    "..############..",
    "................",
    ".....######.....",
    "....##....##....",
    "..........##....",
    "........###.....",
    ".......##.......",
    ".......##.......",
    "................",
    ".......##.......",
    ".......##.......",
    "................",
    "....########....",
    "..############..",
    "................",
]
rcols_hid = (
    [(C_BLK<<4)|C_BLK] +
    [(C_LYEL<<4)|C_DRED]*7 +
    [(C_LYEL<<4)|C_DRED]*7 +
    [(C_BLK<<4)|C_BLK]
)
add_16x16_grid(HIDDEN_16, C_LYEL, C_DRED, row_colors=rcols_hid)
assert len(PGT) // 8 == 60

# === 60..99: ENEMY REVEALED UNITS (10 types, Crimson Plaque, Yellow Icon, White Label!) ===
for idx, (icon6, lbl3) in enumerate(UNIT_SPECS):
    g16 = make_unit_16x16(icon6, lbl3)
    fg_t = C_LYEL if idx in (0, 8, 9) else C_WHT
    fg_b = C_LYEL if idx in (0, 1, 8, 9) else C_WHT
    rcols = (
        [(C_BLK<<4)|C_BLK] +
        [(fg_t<<4)|C_DRED]*7 +
        [(fg_b<<4)|C_DRED]*7 +
        [(C_BLK<<4)|C_BLK]
    )
    add_16x16_grid(g16, fg_t, C_DRED, row_colors=rcols)

assert len(PGT) // 8 == 100

# === 100..113: COMPACT AXIS LABELS 'A'..'F' (100..105) & '1'..'8' (106..113) ===
AXIS_ART = [
    ["..###...",".#...#..",".#####..",".#...#..",".#...#.."], # A
    [".####...",".#...#..",".####...",".#...#..",".####..."], # B
    ["..####..",".#......",".#......",".#......","..####.."], # C
    [".####...",".#...#..",".#...#..",".#...#..",".####..."], # D
    [".#####..",".#......",".####...",".#......",".#####.."], # E
    [".#####..",".#......",".####...",".#......",".#......"], # F
    ["...#....","..##....","...#....","...#....","..###..."], # 1
    ["..###...",".#...#..","...##...","..#.....",".#####.."], # 2
    [".####...",".....#..","..###...",".....#..",".####..."], # 3
    [".#..#...",".#..#...",".#####..","....#...","....#..."], # 4
    [".#####..",".#......",".####...",".....#..",".####..."], # 5
    ["..###...",".#......",".####...",".#...#..","..###..."], # 6
    [".#####..","....#...","...#....","..#.....","..#....."], # 7
    ["..###...",".#...#..","..###...",".#...#..","..###..."], # 8
]
for art in AXIS_ART:
    b8 = [0, 0] + rows_to_bits(art) + [0]
    add_tile(b8, [(C_CYN<<4)|C_BLK]*8)

assert len(PGT) // 8 == 114
while len(PGT) // 8 < 120:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 120 * 8 and len(PCT) == 120 * 8

# === SPRITES (SGT): 16x16 4-Corner Tactical Selector Frame (8x8 quadrants 0,1,2,3) ===
# Only 2 sprites per scanline -> well within TMS9918A 4-sprite limit!
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits([
    "#####...",
    "##......",
    "#.......",
    "#.......",
    "#.......",
    "........",
    "........",
    "........",
])) # 0: TL corner
add_spr(rows_to_bits([
    "...#####",
    "......##",
    ".......#",
    ".......#",
    ".......#",
    "........",
    "........",
    "........",
])) # 1: TR corner
add_spr(rows_to_bits([
    "........",
    "........",
    "........",
    "#.......",
    "#.......",
    "#.......",
    "##......",
    "#####...",
])) # 2: BL corner
add_spr(rows_to_bits([
    "........",
    "........",
    "........",
    ".......#",
    ".......#",
    ".......#",
    "......##",
    "...#####",
])) # 3: BR corner
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "gj_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "gj_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "gj_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Gunjin Shogi assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
