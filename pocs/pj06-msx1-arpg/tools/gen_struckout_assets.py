#!/usr/bin/env python3
"""
Generate PJ06 #10-1B STRUCK OUT 9 (MSX1 TV Variety Show 3x3 Target Pitching Showcase).
MSX1 SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, Zero Color Clash, <=4 Sprites/Scanline):
  - Shared Tile Set across Banks 0/1/2 (tiles 0..111 identical -> 32x32 Panels span banks seamlessly!):
      * 0..15:   TV Studio Backdrop, Spotlights, Double-Line Cyan/White HUD Frames, Emerald Arena Turf
      * 16..31:  Riveted Steel Target Frame, Support Legs, Vertical Power/Timing Gauge Segments (Red-Hot/Cyan/Gray)
      * 32..63:  3 Color-Coded Glossy 3D Panel Borders (Gold Corners 1/3/7/9, Cyan Edges 2/4/6/8, Crimson Center 5)
                 + Hollow Knocked-Out Dark Steel-Mesh Cavity (with hanging hinge brackets!)
      * 64..99:  9 GIANT 16x16 Bold Block Digits ('1'..'9', 2x2 = 4 tiles each) in matching panel colors w/ 3D drop shadow!
      * 100..107: Remaining Baseball Rack icons (Lit White Ball / Used Dim Slot) + Pitching Rubber
  - Bank 0 (128..143): Live Center TV Studio LED Marquee (16 tiles = 128px!)
  - Bank 1 (128..157): Left Telemetry Box (Wind / Speed / Doubles / Hints, 5 tiles x 6 rows!)
  - Bank 2 (128..159): Bottom Action / Call Ribbon!
  - SGT (16x16 Sprites): 5-Stage 3D Shrinking Seamed Baseball (10x10 -> 2x2), Target Aim Reticle,
                         Vertical Gauge Needle, 4 Shattered Panel Shards, Impact Starburst, Foreground Pitcher (3 Poses)!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "struckout_assets")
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

def encode_2color_tile(grid8x8, default_fg=C_WHT, default_bg=C_BLK):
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
# UNIFIED TV-STUDIO & 3x3 PANEL TILESET (Tiles 0..111 shared across Banks 0, 1, 2!)
# ============================================================================
PGT, PCT = [], []

# 0..15: Studio Night Arena, Spotlights, HUD Frames, Clean Turf
add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Solid Black (HUD/Marquee BG)
add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_DBL]*8)                           # 1: Deep TV Arena Navy
add_tile(PGT, PCT, rows_to_bits([
    "########",".#.##.#.","..####..",".######.","########","..#..#..",".#....#.","#......#"
]), [(C_GRY<<4)|C_DBL]*2 + [(C_WHT<<4)|C_DBL]*3 + [(C_LYEL<<4)|C_DBL]*3)  # 2: Studio Overhead Spotlight
add_tile(PGT, PCT, rows_to_bits([
    "########",".#.##.#.","########","........","........","........","........","........"
]), [(C_GRY<<4)|C_DBL]*3 + [(C_DBL<<4)|C_BLK]*5)                          # 3: Overhead Stage Truss
add_tile(PGT, PCT, [0]*8, [(C_LGRN<<4)|C_GRN]*8)                          # 4: Clean Med Emerald Arena Turf
add_tile(PGT, PCT, [0]*8, [(C_GRN<<4)|C_LGRN]*8)                          # 5: Clean Light Emerald Arena Turf
add_tile(PGT, PCT, rows_to_bits([
    "########","........","........","........","........","........","........","........"
]), [(C_WHT<<4)|C_GRN]*1 + [(C_GRN<<4)|C_GRN]*7)                          # 6: Arena Turf Horizon Line

# 7..14: Double-Line Cyan/White TV HUD Frame (TL, T, TR, L, R, BL, B, BR)
add_tile(PGT, PCT, rows_to_bits([
    "........",".#######",".#......",".#.#####",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_WHT<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 7: TL
add_tile(PGT, PCT, rows_to_bits([
    "........","########","........","########","........","........","........","........"
]), [(C_WHT<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 8: Top
add_tile(PGT, PCT, rows_to_bits([
    "........","#######.","......#.","#####.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_WHT<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 9: TR
add_tile(PGT, PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_CYN<<4)|C_BLK]*8)                        # 10: Left
add_tile(PGT, PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_CYN<<4)|C_BLK]*8)                        # 11: Right
add_tile(PGT, PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#####",".#......",".#######","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_DBL]*2) # 12: BL
add_tile(PGT, PCT, rows_to_bits([
    "........","........","........","........","########","........","########","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_DBL]*2) # 13: Bot
add_tile(PGT, PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","#####.#.","......#.","#######.","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_DBL]*2) # 14: BR

add_tile(PGT, PCT, rows_to_bits([
    "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
]), [(C_LYEL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_CYN<<4)|C_BLK]*2) # 15: Studio Crowd
assert len(PGT)//8 == 16

# 16..31: Riveted Steel Target Board Frame, Steel Legs, & Pro Vertical Timing Gauge Segments!
add_tile(PGT, PCT, rows_to_bits([
    "........",".#######","##.....#","#.####.#","#.#....#","#.#....#","#.#....#","#.#....#"
]), [(C_WHT<<4)|C_DBL]*2 + [(C_GRY<<4)|C_BLK]*6) # 16: Steel Board TL
add_tile(PGT, PCT, rows_to_bits([
    "........","########","........","########","..#..#..","########","........","########"
]), [(C_WHT<<4)|C_DBL]*2 + [(C_GRY<<4)|C_BLK]*6) # 17: Steel Board Top Crossbar w/ rivets!
add_tile(PGT, PCT, rows_to_bits([
    "........","#######.","#.....##","#.####.#","#....#.#","#....#.#","#....#.#","#....#.#"
]), [(C_WHT<<4)|C_DBL]*2 + [(C_GRY<<4)|C_BLK]*6) # 18: Steel Board TR
add_tile(PGT, PCT, rows_to_bits([
    "#.#....#","#.######","#.#....#","#.#....#","#.######","#.#....#","#.#....#","#.######"
]), [(C_GRY<<4)|C_BLK]*8)                        # 19: Steel Board Left Post
add_tile(PGT, PCT, rows_to_bits([
    "#....#.#","######.#","#....#.#","#....#.#","######.#","#....#.#","#....#.#","######.#"
]), [(C_GRY<<4)|C_BLK]*8)                        # 20: Steel Board Right Post
add_tile(PGT, PCT, rows_to_bits([
    "#.#....#","#.#....#","#.####.#","##.....#",".#######","........","........","........"
]), [(C_GRY<<4)|C_BLK]*5 + [(C_WHT<<4)|C_GRN]*3) # 21: Steel Board BL
add_tile(PGT, PCT, rows_to_bits([
    "########","..#..#..","########","........","########","........","........","........"
]), [(C_GRY<<4)|C_BLK]*5 + [(C_WHT<<4)|C_GRN]*3) # 22: Steel Board Bottom Crossbar
add_tile(PGT, PCT, rows_to_bits([
    "#....#.#","#....#.#","#.####.#","#.....##","#######.","........","........","........"
]), [(C_GRY<<4)|C_BLK]*5 + [(C_WHT<<4)|C_GRN]*3) # 23: Steel Board BR
add_tile(PGT, PCT, rows_to_bits([
    "..####..","..#..#..","..####..","..#..#..","..####..","..#..#..","..####..",".######."
]), [(C_GRY<<4)|C_GRN]*7 + [(C_BLK<<4)|C_GRN]*1) # 24: Steel Support Stand Leg on Emerald Turf!

# 25..31: Vertical Timing / Velocity Gauge Bars (Outer Gray, Good Cyan, Hot Gold, Sweet-Spot Red-Hot!)
add_tile(PGT, PCT, rows_to_bits([
    "..####..","..####..","..####..","..####..","..####..","..####..","..####..","..####.."
]), [(C_GRY<<4)|C_BLK]*8)  # 25: Gauge Outer Zone (Gray)
add_tile(PGT, PCT, rows_to_bits([
    ".######.",".######.",".######.",".######.",".######.",".######.",".######.",".######."
]), [(C_CYN<<4)|C_BLK]*8)  # 26: Gauge Good Zone (Cyan)
add_tile(PGT, PCT, rows_to_bits([
    ".######.",".######.",".######.",".######.",".######.",".######.",".######.",".######."
]), [(C_LYEL<<4)|C_BLK]*8) # 27: Gauge Hot Zone (Gold)
add_tile(PGT, PCT, rows_to_bits([
    "########","########","########","########","########","########","########","########"
]), [(C_RED<<4)|C_BLK]*2 + [(C_WHT<<4)|C_RED]*4 + [(C_RED<<4)|C_BLK]*2) # 28: RED-HOT BULLSEYE SWEET SPOT!!
# 29..30: Remaining Ball Rack icons on Turf (Crisp White Baseball / Dim Used Slot)
add_tile(PGT, PCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_WHT<<4)|C_BLK]*8)  # 29: Remaining Ball (Bright White)
add_tile(PGT, PCT, rows_to_bits([
    "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
]), [(C_GRY<<4)|C_BLK]*8)  # 30: Used Ball Slot (Dim Ring)
add_tile(PGT, PCT, rows_to_bits([
    "........","........",".######.",".######.",".######.","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 31: Pitching Rubber
assert len(PGT)//8 == 32

# ============================================================================
# 32..63: 3 COLOR-CODED 3D GLOSSY PANEL BORDERS + KNOCKED-OUT DARK STEEL-MESH CAVITY!
#   Each 4x4 (32x32px) panel uses 8 border tiles (TL, T, TR, L, R, BL, B, BR) + 4 center digit tiles!
#   Scheme 0 (tiles 32..39): CORNER GOLD PANELS (1, 3, 7, 9) — Warm Gold Body (C_LYEL) + Crisp White/Black Bevel!
#   Scheme 1 (tiles 40..47): EDGE CYAN PANELS (2, 4, 6, 8)   — Electric Cyan Body (C_CYN) + Crisp White/Black Bevel!
#   Scheme 2 (tiles 48..55): CENTER BULLSEYE (5)             — Vivid Red Body (C_RED) + Bright Gold/Black Bevel!
#   Scheme 3 (tiles 56..63): KNOCKED-OUT DARK CAVITY         — Dark Hollow Steel Mesh w/ Hanging Hinges!
# ============================================================================
def emit_panel_border_set(body_c, hi_c, sh_c):
    # TL (top 2px black seam + white hi, left 2px black seam + white hi)
    add_tile(PGT, PCT, rows_to_bits([
        "########","#.......","#.######","#.##....","#.##....","#.##....","#.##....","#.##...."
    ]), [(C_BLK<<4)|body_c]*1 + [(hi_c<<4)|body_c]*2 + [(hi_c<<4)|body_c]*5) # Wait: avoid 3-color clash! Use 1px black seam row 0, 1px white bevel row 1, left black col 0!
    # Let's craft ZERO-clash crisp 3D beveled borders (strictly 2 colors per 8x1 row!):
    PGT[-8:] = rows_to_bits([
        "########",  # Row 0: crisp black panel divider seam!
        "########",  # Row 1: bright bevel highlight!
        "#.......",  # Row 2..7: crisp black left divider + glossy body!
        "#.......",
        "#.......",
        "#.......",
        "#.......",
        "#.......",
    ])
    PCT[-8:] = [(C_BLK<<4)|body_c]*1 + [(hi_c<<4)|body_c]*1 + [(C_BLK<<4)|body_c]*6

    # Top edge
    add_tile(PGT, PCT, rows_to_bits([
        "########","########","........","........","........","........","........","........"
    ]), [(C_BLK<<4)|body_c]*1 + [(hi_c<<4)|body_c]*1 + [(hi_c<<4)|body_c]*6)

    # TR
    add_tile(PGT, PCT, rows_to_bits([
        "########","########",".......#",".......#",".......#",".......#",".......#",".......#"
    ]), [(C_BLK<<4)|body_c]*1 + [(hi_c<<4)|body_c]*1 + [(C_BLK<<4)|body_c]*6)

    # Left edge
    add_tile(PGT, PCT, rows_to_bits([
        "#.......","#.......","#.......","#.......","#.......","#.......","#.......","#......."
    ]), [(C_BLK<<4)|body_c]*8)

    # Right edge (dark bevel shadow + black seam!)
    add_tile(PGT, PCT, rows_to_bits([
        "......##","......##","......##","......##","......##","......##","......##","......##"
    ]), [(sh_c<<4)|body_c]*8)

    # BL
    add_tile(PGT, PCT, rows_to_bits([
        "#.......","#.......","#.......","#.......","#.......","#.......","########","########"
    ]), [(C_BLK<<4)|body_c]*6 + [(sh_c<<4)|body_c]*1 + [(C_BLK<<4)|body_c]*1)

    # Bottom edge (3D shadow bevel + black divider!)
    add_tile(PGT, PCT, rows_to_bits([
        "........","........","........","........","........","........","########","########"
    ]), [(C_BLK<<4)|body_c]*6 + [(sh_c<<4)|body_c]*1 + [(C_BLK<<4)|body_c]*1)

    # BR
    add_tile(PGT, PCT, rows_to_bits([
        "......##","......##","......##","......##","......##","......##","########","########"
    ]), [(sh_c<<4)|body_c]*7 + [(C_BLK<<4)|body_c]*1)

emit_panel_border_set(C_LYEL, C_WHT, C_DYEL) # 32..39: Gold Corner Panels (1,3,7,9)
emit_panel_border_set(C_CYN,  C_WHT, C_DBL)  # 40..47: Cyan Edge Panels (2,4,6,8)
emit_panel_border_set(C_RED,  C_LYEL, C_DRED)# 48..55: Crimson Center Bullseye (5)!

# 56..63: KNOCKED-OUT DARK HOLLOW STEEL-MESH CAVITY (shows panel physically blasted away!)
add_tile(PGT, PCT, rows_to_bits([
    "########","#.##.##.","#.......","#..#...#","#.......","#.#...#.","#.......","#..#...#"
]), [(C_GRY<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*6) # 56: Cavity TL (with broken top hinge!)
add_tile(PGT, PCT, rows_to_bits([
    "########",".##..##.","........","..#...#.","........",".#...#..","........","..#...#."
]), [(C_GRY<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*6) # 57: Cavity Top (with twin broken hinges!)
add_tile(PGT, PCT, rows_to_bits([
    "########",".##.##.#",".......#","..#...#.",".......#",".#...#.#",".......#","..#...#."
]), [(C_GRY<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*6) # 58: Cavity TR
add_tile(PGT, PCT, rows_to_bits([
    "#..#...#","#.......","#.#...#.","#.......","#..#...#","#.......","#.#...#.","#......."
]), [(C_DBL<<4)|C_BLK]*8)                        # 59: Cavity Left
add_tile(PGT, PCT, rows_to_bits([
    "..#...#.",".......#",".#...#.#",".......#","..#...#.",".......#",".#...#.#",".......#"
]), [(C_DBL<<4)|C_BLK]*8)                        # 60: Cavity Right
add_tile(PGT, PCT, rows_to_bits([
    "#..#...#","#.......","#.#...#.","#.......","#..#...#","#.......","#.......","########"
]), [(C_DBL<<4)|C_BLK]*7 + [(C_GRY<<4)|C_BLK]*1) # 61: Cavity BL
add_tile(PGT, PCT, rows_to_bits([
    "..#...#.","........",".#...#..","........","..#...#.","........","........","########"
]), [(C_DBL<<4)|C_BLK]*7 + [(C_GRY<<4)|C_BLK]*1) # 62: Cavity Bot
add_tile(PGT, PCT, rows_to_bits([
    "..#...#.",".......#",".#...#.#",".......#","..#...#.",".......#",".......#","########"
]), [(C_DBL<<4)|C_BLK]*7 + [(C_GRY<<4)|C_BLK]*1) # 63: Cavity BR
assert len(PGT)//8 == 64

# ============================================================================
# 64..99: 9 GIANT 16x16 BOLD TV-SHOW BLOCK DIGITS ('1'..'9', 2x2 = 4 tiles each!)
#   Corner panels (1,3,7,9): Bold BLACK/DARK-RED digits on GOLD (C_LYEL)
#   Edge panels (2,4,6,8):   Bold DARK-BLUE/BLACK digits on CYAN (C_CYN)
#   Center Bullseye (5):     Bold PURE WHITE digits on CRIMSON RED (C_RED)!
# ============================================================================
BIG_DIGITS = {
    1: [
        "......####......",
        ".....#####......",
        "....######......",
        "...###.###......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "...##########...",
        "...##########...",
        "................",
    ],
    2: [
        "...##########...",
        "..############..",
        "..###......###..",
        "...........###..",
        "..........####..",
        "........#####...",
        "......######....",
        "....######......",
        "...#####........",
        "..####..........",
        "..###...........",
        "..###...........",
        "..############..",
        "..############..",
        "................",
        "................",
    ],
    3: [
        "...##########...",
        "..############..",
        "..###......###..",
        "...........###..",
        "...........###..",
        ".....########...",
        ".....########...",
        "...........###..",
        "...........###..",
        "...........###..",
        "...........###..",
        "..###......###..",
        "..############..",
        "...##########...",
        "................",
        "................",
    ],
    4: [
        "........####....",
        ".......#####....",
        "......######....",
        ".....###.###....",
        "....###..###....",
        "...###...###....",
        "..###....###....",
        "..############..",
        "..############..",
        ".........###....",
        ".........###....",
        ".........###....",
        ".........###....",
        ".........###....",
        "................",
        "................",
    ],
    5: [
        "..############..",
        "..############..",
        "..###...........",
        "..###...........",
        "..###########...",
        "..############..",
        "...........###..",
        "...........###..",
        "...........###..",
        "...........###..",
        "...........###..",
        "..###......###..",
        "..############..",
        "...##########...",
        "................",
        "................",
    ],
    6: [
        "....#########...",
        "...###########..",
        "..###......###..",
        "..###...........",
        "..###...........",
        "..###########...",
        "..############..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..############..",
        "...##########...",
        "................",
        "................",
    ],
    7: [
        "..############..",
        "..############..",
        "..###......###..",
        "..........###...",
        ".........###....",
        "........###.....",
        ".......###......",
        "......###.......",
        "......###.......",
        "......###.......",
        "......###.......",
        "......###.......",
        "......###.......",
        "......###.......",
        "................",
        "................",
    ],
    8: [
        "...##########...",
        "..############..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "...##########...",
        "...##########...",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..############..",
        "...##########...",
        "................",
        "................",
    ],
    9: [
        "...##########...",
        "..############..",
        "..###......###..",
        "..###......###..",
        "..###......###..",
        "..############..",
        "...###########..",
        "...........###..",
        "...........###..",
        "...........###..",
        "...........###..",
        "..###......###..",
        "..############..",
        "...##########...",
        "................",
        "................",
    ],
}

# Panel color table for panels 1..9 (fg_digit, bg_panel):
PANEL_COLORS = {
    1: (C_BLK, C_LYEL),  2: (C_BLK, C_CYN),  3: (C_BLK, C_LYEL),
    4: (C_BLK, C_CYN),   5: (C_WHT, C_RED),  6: (C_BLK, C_CYN),
    7: (C_BLK, C_LYEL),  8: (C_BLK, C_CYN),  9: (C_BLK, C_LYEL),
}

for d in range(1, 10):
    fg_c, bg_c = PANEL_COLORS[d]
    art = BIG_DIGITS[d]
    for ty in (0, 1):
        for tx in (0, 1):
            sub = [art[ty*8 + ly][tx*8 : tx*8+8] for ly in range(8)]
            add_tile(PGT, PCT, rows_to_bits(sub), [(fg_c<<4)|bg_c]*8)
assert len(PGT)//8 == 100 # tiles 64..99!

# 100: Cavity Interior Steel Mesh (for inner 2x2 of knocked-out panels!)
add_tile(PGT, PCT, rows_to_bits([
    "..#...#.","........",".#...#..","........","..#...#.","........",".#...#..","........"
]), [(C_DBL<<4)|C_BLK]*8)

# 101: Subtle Flashing TV Studio Stage Light Strip
add_tile(PGT, PCT, rows_to_bits([
    "........",".##..##.",".##..##.","........","........","........","........","........"
]), [(C_LYEL<<4)|C_DBL]*8)

while len(PGT)//8 < 128:
    add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# 16x16 HARDWARE SPRITES (VDP Reg 1 = $E2)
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

# 0..20: 5-Stage 3D Shrinking Baseball (10x10 Red-Seamed Foreground -> 2x2 Board Impact!)
SPR_Z0 = emit_16x16(["................"]*7 + [".......##.......",".......##......."] + ["................"]*7, {'#'}) # 0: 2x2
SPR_Z1 = emit_16x16(["................"]*6 + [".......##.......","......####......","......####......",".......##......."] + ["................"]*6, {'#'}) # 4: 4x4
SPR_Z2 = emit_16x16(["................"]*5 + ["......####......",".....######.....",".....######.....",".....######.....",".....######.....","......####......"] + ["................"]*5, {'#'}) # 8: 6x6
SPR_Z3 = emit_16x16(["................"]*4 + [".....######.....","....########....","....########....","....########....","....########....","....########....","....########....",".....######....."] + ["................"]*4, {'#'}) # 12: 8x8
SPR_Z4_WHT = emit_16x16([
    "................","................","................",
    ".....######.....","....########....","...##########...","...##########...","...##########...",
    "...##########...","...##########...","...##########...","....########....",".....######.....",
    "................","................","................",
], {'#'}) # 16: 10x10 White
SPR_Z4_RED = emit_16x16([
    "................","................","................","................",
    ".....#....#.....","....#......#....",".....#....#.....",".....#....#.....",
    ".....#....#.....",".....#....#.....","....#......#....",".....#....#.....",
    "................","................","................","................",
], {'#'}) # 20: 10x10 Red Seams!

# 24: Crisp Target Aim Reticle (16x16 Pro Sight w/ Corner Brackets & Center Cross!)
SPR_AIM = emit_16x16([
    "#####......#####",
    "##............##",
    "#..............#",
    "#......##......#",
    "#......##......#",
    "................",
    "...##......##...",
    "...##..##..##...",
    "...##..##..##...",
    "...##......##...",
    "................",
    "#......##......#",
    "#......##......#",
    "#..............#",
    "##............##",
    "#####......#####",
], {'#'}) # 24

# 28: Vertical Timing Gauge Pointer Arrow (points left cleanly at the colored bar!)
SPR_NEEDLE = emit_16x16([
    "................",
    "................",
    "................",
    "................",
    "....##..........",
    "...####.........",
    "..######........",
    ".###############",
    ".###############",
    "..######........",
    "...####.........",
    "....##..........",
    "................",
    "................",
    "................",
    "................",
], {'#'}) # 28

# 32: Shattered Panel Shard A (flying square board fragment!)
SPR_SHARD_A = emit_16x16([
    "................","................","................","................",
    ".....######.....","....#######.....","....######......","....#####.......",
    ".....###........","................","................","................",
    "................","................","................","................",
], {'#'}) # 32

# 36: Shattered Panel Shard B (tumbling diamond fragment!)
SPR_SHARD_B = emit_16x16([
    "................","................","................","................",
    ".......##.......","......####......",".....######.....","......####......",
    ".......##.......","................","................","................",
    "................","................","................","................",
], {'#'}) # 36

# 40: Panel Smash Impact Starburst!
SPR_SMASH = emit_16x16([
    ".......##.......","..#....##....#..","...#...##...#...","....#.####.#....",
    ".....######.....","....########....","###.########.###","###.########.###",
    "....########....",".....######.....","....#.####.#....","...#...##...#...",
    "..#....##....#..",".......##.......","................","................",
], {'#'}) # 40

# 44..64: Foreground 16x32 Pro Pitcher (Back-View Over-the-Shoulder Silhouette — 2 Poses x 2 Layers = 4 halves -> 16 patterns?
# Let's make 16x32 Back-View Pitcher in 2 crisp poses (Set/Windup & Release) using 2 layers (Black Outline + White/Blue)!
PIT_BACK_0 = [
    "....########....",  # Cap back
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..############..",
    "...#WWWWWWWW#...",  # Neck
    "..##TTWWWWTT##..",  # Broad back shoulders (Jersey #18!)
    ".#TTTWWWWWWTTT#.",
    ".#TTWW#WW##WTT#.",  # Number '18' on back!
    ".#TTWW#WW##WTT#.",
    ".#TTWWWWWWWWTT#.",
    "..##WWWWWWWW##..",
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...##########...",  # Black belt
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...#WWW##WWW#...",
    "...#WWW##WWW#...",
    "...#WWW##WWW#...",
    "...#TTT##TTT#...",
    "...#TTT##TTT#...",
    "..#####..#####..",
    "..#####..#####..",
    "................","................","................","................",
    "................","................","................","................",
]
PIT_BACK_1 = [
    "................",
    "....########....",
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..############..",
    ".####WWWWWW####.",  # Arm whipped forward in pitch follow-through!
    "#TTTTWWWWWWTTTT#",
    "#TT##WWWWWW##TT#",
    ".##.#WWWWWW#.##.",
    "....#WWWWWW#....",
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...##########...",
    "..#WWWWWWWWWW#..",
    "..#WWWW##WWWW#..",
    ".#WWWW#..#WWWW#.",
    ".#WWW#....#WWW#.",
    ".#TTT#....#TTT#.",
    "#####......#####",
    "#####......#####",
    "................","................","................","................",
    "................","................","................","................",
    "................","................","................","................",
]
for pb in (PIT_BACK_0, PIT_BACK_1):
    for ch in ('#', 'W', 'T'):
        emit_16x16(pb[:16], {ch})
    for ch in ('#', 'W', 'T'):
        emit_16x16(pb[16:], {ch})
# Back-view Pitcher patterns: Pose 0 = 44..64 (Top 44/48/52, Bot 56/60/64), Pose 1 = 68..88 (Top 68/72/76, Bot 80/84/88)!

print(f"Struck Out SGT built: {len(SGT)}B, AIM={SPR_AIM}, NEEDLE={SPR_NEEDLE}, SHARDS={SPR_SHARD_A}/{SPR_SHARD_B}, SMASH={SPR_SMASH}")
assert len(SGT) <= 2048
while len(SGT) < 1280: SGT.append(0)

with open(os.path.join(OUT_DIR, "so_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "so_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "so_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print("Generated PJ06 #10-1B STRUCK OUT 9 assets cleanly!")
