#!/usr/bin/env python3
"""
Generate Commercial-Grade MSX1 SCREEN 2 Assets for PJ06 #10-1 PRO: MSX1 LIMIT BASEBALL.
Applies ALL 5 classic commercial MSX1 sports techniques:
  1) 16x16 Hardware Layered Sprites (Black Outline + White Uniform + Team Color = 3-4 color 2-head-tall pros!)
  2) Smooth Mathematically Baked Elliptical 3D Pitcher's Mound & Curved Home Dirt Arc (ZERO blocky seams!)
  3) Noise-Free Mowed Emerald Turf & Clean Warm Ochre Dirt (ZERO ugly polka-dot noise!)
  4) Stadium Atmosphere: Floodlight Towers, Bleachers Crowd, NOVA Center Banner, Outfield Wall & Basepath Horizon
  5) Perspective ("Ha-no-ji") White Chalk Batter's Boxes, 3D Black-Outlined Home Plate, 24x24 Outlined Catcher,
     and Framed Left/Right Foul-Zone HUD Windows (BSO Lamps + Mini Runner Diamond + Live Pitch/Bat Stat Boxes!)
  6) Smooth Curved Overhead Field View (Screen 1) with Anti-Aliased Infield Dirt Arc & 2-Frame Sprinting Fielders!
"""
import os, math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "baseball_pro_assets")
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
    """Encode an 8x8 color-index matrix into TMS9918A 8B PGT + 8B PCT (strictly <=2 colors per row)."""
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

def add_pixel_region_tiles(pgt, pct, canvas, tx0, ty0, tw, th):
    """Slice a (th*8)x(tw*8) pixel color canvas into tw*th tiles, returning list of tile IDs."""
    ids = []
    for ty in range(th):
        for tx in range(tw):
            sub = [[canvas[(ty0+ty)*8 + ly][(tx0+tx)*8 + lx] for lx in range(8)] for ly in range(8)]
            b8, c8 = encode_2color_tile(sub)
            ids.append(add_tile(pgt, pct, b8, c8))
    return ids

# ============================================================================
# SHARED CHROME & HUD WIDGETS (Tiles 0..31 identical across Bat Banks 0/1/2!)
# ============================================================================
def init_common_bat_tiles():
    pgt, pct = [], []
    # 0: Solid Black (HUD interior)
    add_tile(pgt, pct, [0]*8, [(C_WHT<<4)|C_BLK]*8)
    # 1: Clean Solid Medium Emerald Grass (NO messy dots!)
    add_tile(pgt, pct, [0,0,0,0,0,0,0,0], [(C_LGRN<<4)|C_GRN]*8)
    # 2: Clean Solid Light Emerald Grass (Mowing stripe pair!)
    add_tile(pgt, pct, [0,0,0,0,0,0,0,0], [(C_GRN<<4)|C_LGRN]*8)
    # 3: Clean Solid Warm Ochre Dirt (ZERO dot noise — ultra crisp backdrop for outlined players!)
    add_tile(pgt, pct, [0,0,0,0,0,0,0,0], [(C_LYEL<<4)|C_DYEL]*8)
    # 4: Subtle Warm Dirt w/ Gentle 1px Sunlit Highlight (used sparingly on far edges)
    add_tile(pgt, pct, [0,0,0x08,0,0,0,0x40,0], [(C_LYEL<<4)|C_DYEL]*8)

    # 5..12: Crisp Double-Line White-on-Navy Stadium HUD Frame (TL, T, TR, L, R, BL, B, BR)
    add_tile(pgt, pct, rows_to_bits([
        "........",".#######",".#......",".#.#####",".#.#....",".#.#....",".#.#....",".#.#...."
    ]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 5: Frame TL
    add_tile(pgt, pct, rows_to_bits([
        "........","########","........","########","........","........","........","........"
    ]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 6: Frame Top
    add_tile(pgt, pct, rows_to_bits([
        "........","#######.","......#.","#####.#.","....#.#.","....#.#.","....#.#.","....#.#."
    ]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 7: Frame TR
    add_tile(pgt, pct, rows_to_bits([
        ".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#...."
    ]), [(C_CYN<<4)|C_BLK]*8)                        # 8: Frame Left
    add_tile(pgt, pct, rows_to_bits([
        "....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#."
    ]), [(C_CYN<<4)|C_BLK]*8)                        # 9: Frame Right
    add_tile(pgt, pct, rows_to_bits([
        ".#.#....",".#.#....",".#.#....",".#.#....",".#.#####",".#......",".#######","........"
    ]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 10: Frame BL
    add_tile(pgt, pct, rows_to_bits([
        "........","........","........","........","########","........","########","........"
    ]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 11: Frame Bot
    add_tile(pgt, pct, rows_to_bits([
        "....#.#.","....#.#.","....#.#.","....#.#.","#####.#.","......#.","#######.","........"
    ]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 12: Frame BR

    # 13..22: Mini Diamond & Crisp Glowing BSO Lamps on Black (with Right/Left Frame edge variants!)
    add_tile(pgt, pct, rows_to_bits([
        "........","...##...","..#..#..",".#....#.",".#....#.","..#..#..","...##...","........"
    ]), [(C_GRY<<4)|C_BLK]*8)                        # 13: Empty Base Diamond
    add_tile(pgt, pct, rows_to_bits([
        "........","...##...","..####..",".######.",".######.","..####..","...##...","........"
    ]), [(C_LYEL<<4)|C_BLK]*8)                       # 14: Occupied Base Diamond (Gold)
    add_tile(pgt, pct, rows_to_bits([
        "........","..####..",".######.",".######.",".######.","..####..","........","........"
    ]), [(C_LGRN<<4)|C_BLK]*8)                       # 15: Green Ball Lamp
    add_tile(pgt, pct, rows_to_bits([
        "........","..####..",".######.",".######.",".######.","..####..","........","........"
    ]), [(C_LYEL<<4)|C_BLK]*8)                       # 16: Yellow Strike Lamp
    add_tile(pgt, pct, rows_to_bits([
        "........","..####..",".######.",".######.",".######.","..####..","........","........"
    ]), [(C_RED<<4)|C_BLK]*8)                        # 17: Red Out Lamp
    add_tile(pgt, pct, rows_to_bits([
        "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
    ]), [(C_GRY<<4)|C_BLK]*8)                        # 18: Unlit Lamp Ring
    add_tile(pgt, pct, rows_to_bits([
        "........",".#####..",".#....#.",".#####..",".#....#.",".#####..","........","........"
    ]), [(C_LGRN<<4)|C_BLK]*8)                       # 19: 'B'
    add_tile(pgt, pct, rows_to_bits([
        "........",".#####..",".#......",".#####..",".....#..",".#####..","........","........"
    ]), [(C_LYEL<<4)|C_BLK]*8)                       # 20: 'S'
    add_tile(pgt, pct, rows_to_bits([
        "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
    ]), [(C_RED<<4)|C_BLK]*8)                        # 21: 'O'
    add_tile(pgt, pct, rows_to_bits([
        "........","...##...","..####..","..####..","...##...","........","........","........"
    ]), [(C_WHT<<4)|C_BLK]*8)                        # 22: Mini Home Plate dot

    # 23..28: Clean Stadium Bleachers, Floodlights, Outfield Wall & Basepath Horizon!
    add_tile(pgt, pct, rows_to_bits([
        ".##.##..","########",".######.","..####..","...##...","...##...","..####..","########"
    ]), [(C_WHT<<4)|C_DBL]*3 + [(C_GRY<<4)|C_DBL]*4 + [(C_BLK<<4)|C_DBL]*1) # 23: Floodlight Tower
    add_tile(pgt, pct, rows_to_bits([
        "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
    ]), [(C_LYEL<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_CYN<<4)|C_DBL]*2) # 24: Crowd A
    add_tile(pgt, pct, rows_to_bits([
        ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
    ]), [(C_WHT<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LYEL<<4)|C_DBL]*2) # 25: Crowd B
    add_tile(pgt, pct, rows_to_bits([
        "########","........","..#...#.","..#...#.","..#...#.","..#...#.","........","########"
    ]), [(C_LYEL<<4)|C_DGRN]*1 + [(C_GRN<<4)|C_DGRN]*6 + [(C_BLK<<4)|C_DGRN]*1) # 26: Padded Outfield Wall + Gold Rail
    add_tile(pgt, pct, rows_to_bits([
        "########","########","........","........","........","........","........","########"
    ]), [(C_BLK<<4)|C_DYEL]*1 + [(C_LYEL<<4)|C_DYEL]*1 + [(C_LYEL<<4)|C_DYEL]*5 + [(C_GRN<<4)|C_DYEL]*1) # 27: Horizon Basepath Dirt Strip!
    add_tile(pgt, pct, rows_to_bits([
        "########","........","........","........","........","........","........","########"
    ]), [(C_LYEL<<4)|C_BLK]*1 + [(C_DGRN<<4)|C_BLK]*6 + [(C_BLK<<4)|C_BLK]*1) # 28: Dark Batter's Eye Wall

    # 29..31: Clean Thin Framing Borders on Black (for compact 5-col BSO/Diamond windows!)
    add_tile(pgt, pct, rows_to_bits([
        "........","########","........","........","........","........","........","........"
    ]), [(C_WHT<<4)|C_BLK]*8) # 29: Thin Top Line
    add_tile(pgt, pct, rows_to_bits([
        "........","........","........","........","........","........","########","........"
    ]), [(C_WHT<<4)|C_BLK]*8) # 30: Thin Bot Line
    add_tile(pgt, pct, rows_to_bits([
        "########","########","########","########","########","########","########","########"
    ]), [(C_DBL<<4)|C_BLK]*8) # 31: Solid Navy Accent

    assert len(pgt) // 8 == 32
    return pgt, pct

# ============================================================================
# BANK 0 (Rows 0..7): NOVA Banner (32..37) + TRUE ELLIPTICAL 3D MOUND (38..77 = 10x4 tiles!)
# ============================================================================
B0_PGT, B0_PCT = init_common_bat_tiles()

# 32..37: Crisp Center Stadium Logo "  N O V A  " (6 tiles x 1 row on Row 1 cols 13..18!)
LOGO_GRID = [
    "................................................",
    ".##...##...####...##...##...####................",
    ".###..##..##..##..##...##..##..##...............",
    ".####.##..##..##..##...##..######...............",
    ".##.####..##..##...##.##...##..##...............",
    ".##..###..##..##....###....##..##...............",
    ".##...##...####......#.....##..##...............",
    "................................................",
]
# Center the 34px "NOVA" nicely inside 48px (6 tiles):
NOVA_48 = [
    "................................................",
    ".......##...##...####...##...##...####..........",
    ".......###..##..##..##..##...##..##..##.........",
    ".......####.##..##..##..##...##..######.........",
    ".......##.####..##..##...##.##...##..##.........",
    ".......##..###..##..##....###....##..##.........",
    ".......##...##...####......#.....##..##.........",
    "................................................",
]
for tx in range(6):
    sub = [NOVA_48[y][tx*8:tx*8+8] for y in range(8)]
    # Bright Cyan-to-White stadium LED gradient on Black!
    cols = [(C_BLK<<4)|C_BLK, (C_WHT<<4)|C_BLK, (C_WHT<<4)|C_BLK, (C_CYN<<4)|C_BLK,
            (C_CYN<<4)|C_BLK, (C_LBL<<4)|C_BLK, (C_LBL<<4)|C_BLK, (C_BLK<<4)|C_BLK]
    add_tile(B0_PGT, B0_PCT, rows_to_bits(sub), cols) # tiles 32..37!
assert len(B0_PGT)//8 == 38

# 38..77: MATHEMATICALLY BAKED SMOOTH ELLIPTICAL 3D PITCHER'S MOUND (10 tiles wide x 4 tiles tall = 80x32px!)
# Placed at Rows 4..7, cols 11..20 -> matches the exact vertical grass stripe phase!
MOUND_W, MOUND_H = 80, 32
mound_canvas = [[C_GRN]*MOUND_W for _ in range(MOUND_H)]
for y in range(MOUND_H):
    for x in range(MOUND_W):
        col_idx = 11 + (x // 8)
        grass_c = C_GRN if ((col_idx & 2) == 0) else C_LGRN
        dx = (x - 39.5) / 36.5
        dy = (y - 16.5) / 13.5
        d2 = dx*dx + dy*dy
        # Crisp 2px dark terracotta 3D shadow rim on southern half of ellipse!
        dy_sh = (y - 18.0) / 13.5
        d2_sh = dx*dx + dy_sh*dy_sh
        if d2 <= 1.0:
            # Inside smooth elliptical dirt mound!
            # Check white pitcher's rubber (x=32..47, y=19..21)
            if 32 <= x <= 47 and 19 <= y <= 21:
                mound_canvas[y][x] = C_WHT
            else:
                mound_canvas[y][x] = C_DYEL
        elif d2_sh <= 1.0 and y >= 17:
            # 3D shadow rim below mound (only where a row won't clash with 3 colors — handled cleanly below!)
            mound_canvas[y][x] = C_DRED
        else:
            mound_canvas[y][x] = grass_c

# Guarantee ZERO TMS9918A 3-color clash per 8x1 strip on mound tiles:
# If any 8px strip has >2 colors (e.g., grass + dirt + shadow or dirt + rubber + grass), resolve cleanly!
for ty in range(4):
    for tx in range(10):
        for ly in range(8):
            y = ty*8 + ly
            strip = mound_canvas[y][tx*8 : tx*8+8]
            uniq = set(strip)
            if len(uniq) > 2:
                # Prefer keeping grass + dirt (drop shadow rim on exact corner strips)
                for lx in range(8):
                    if mound_canvas[y][tx*8 + lx] == C_DRED:
                        mound_canvas[y][tx*8 + lx] = C_DYEL

mound_ids = add_pixel_region_tiles(B0_PGT, B0_PCT, mound_canvas, 0, 0, 10, 4)
assert mound_ids[0] == 38 and len(mound_ids) == 40
assert len(B0_PGT)//8 == 78

# Pad Bank 0 to 128 tiles (Bank 0 224..255 reserved for Row 0 Top Scoreboard!)
while len(B0_PGT)//8 < 128:
    add_tile(B0_PGT, B0_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# BANK 1 (Rows 8..15): Foul Lines on Clean Grass (32..39) + CURVED HOME DIRT ARC (40..71 = 32 tiles!)
# ============================================================================
B1_PGT, B1_PCT = init_common_bat_tiles()

# 32..35: Crisp White Perspective Foul Lines on Medium Grass (C_GRN) & Light Grass (C_LGRN)
for gc in (C_GRN, C_LGRN):
    # Left Foul Line '\' (gentle broadcast angle: ~35 deg)
    add_tile(B1_PGT, B1_PCT, rows_to_bits([
        "##......",".##.....","..##....","...##...","....##..",".....##.","......##",".......#"
    ]), [(C_WHT<<4)|gc]*8)
    # Right Foul Line '/'
    add_tile(B1_PGT, B1_PCT, rows_to_bits([
        "......##",".....##.","....##..","...##...","..##....",".##.....","##......","#......."
    ]), [(C_WHT<<4)|gc]*8)
# 32=L on GRN, 33=R on GRN, 34=L on LGRN, 35=R on LGRN

# 36..39: Clean Grass-to-Dirt Smooth Curved Arc Segments (for Row 15 across all 32 cols!)
# Actually let's mathematically bake the ENTIRE Row 15 (32x1 tiles = 256x8px) as a smooth wide stadium arc!
# Center of Home Dirt Arc is (x=128, y=195) in screen coords -> Row 15 is y=120..127!
# Arc rises gently in center (cols 8..23 = clean dome curving down to dirt at Row 16!)
arc_canvas = [[C_GRN]*256 for _ in range(8)]
for ly in range(8):
    sy = 120 + ly
    for x in range(256):
        col_idx = x // 8
        grass_c = C_GRN if ((col_idx & 2) == 0) else C_LGRN
        dx = (x - 127.5) / 112.0
        boundary_y = 120.5 + 7.5 * (dx * dx)
        if sy >= boundary_y:
            arc_canvas[ly][x] = C_DYEL
        else:
            arc_canvas[ly][x] = grass_c

# Bake continuous 2px white perspective foul lines seamlessly across Row 15 (cols 7..8 & cols 23..24)!
for ly in range(8):
    lx = 62 + ly
    rx = 193 - ly
    for dx in range(2):
        arc_canvas[ly][lx + dx] = C_WHT
        arc_canvas[ly][rx - dx] = C_WHT

for tx in range(32):
    for ly in range(8):
        strip = arc_canvas[ly][tx*8 : tx*8+8]
        if len(set(strip)) > 2:
            for lx in range(8):
                if arc_canvas[ly][tx*8 + lx] in (C_GRN, C_LGRN):
                    arc_canvas[ly][tx*8 + lx] = C_DYEL

arc_ids = add_pixel_region_tiles(B1_PGT, B1_PCT, arc_canvas, 0, 0, 32, 1)
assert arc_ids[0] == 36 and len(arc_ids) == 32 # tiles 36..67!

# 68..71: Compact Inner-Border Frame Cells for 5-col HUD Windows (Left edge + content / Right edge + content!)
# Actually we use standard 5-col frame (cols 1..5 -> col1=FrameL, cols 2..4=Content, col5=FrameR) — ZERO extra needed!
while len(B1_PGT)//8 < 128:
    add_tile(B1_PGT, B1_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# BANK 2 (Rows 16..23):
#   32..79: PERSPECTIVE BATTER'S BOXES + 3D BLACK-OUTLINED HOME PLATE (baked cleanly on warm ochre dirt!)
#   80..88: COMMERCIAL 24x24 BLACK-OUTLINED CROUCHED CATCHER (3x3 = 9 tiles, ZERO sprites!)
#   128..191: Lower-Left & Lower-Right Slim-Font Framed Stat Panels (32 tiles per row x 2 logical sets!)
# ============================================================================
B2_PGT, B2_PCT = init_common_bat_tiles()

# Mathematically bake the entire central Home Plate + Perspective ("Ha-no-ji") Batter's Boxes zone:
# Rows 16..20 (5 rows = 40px tall), Cols 8..23 (16 tiles = 128px wide, x=64..191)!
# That's 16x5 = 80 tiles — wait: we can deduplicate identical tiles so it takes < 55 tiles!!
HOME_W, HOME_H = 128, 40  # covers cols 8..23 (x=64..191), rows 16..20 (y=128..167)
home_canvas = [[C_DYEL]*HOME_W for _ in range(HOME_H)]

def draw_thick_line(canvas, x0, y0, x1, y1, col, thickness=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t))
        for dx in range(thickness):
            if 0 <= py < len(canvas) and 0 <= px + dx < len(canvas[0]):
                canvas[py][px + dx] = col

# Left Perspective Batter's Box (trapezoid widening gently toward viewer!):
# Top: y=3 (screen y=131), x=14..45; Bottom: y=37 (screen y=165), x=6..45
draw_thick_line(home_canvas, 14, 3,  45, 3,  C_WHT, 2)  # Top
draw_thick_line(home_canvas, 14, 4,  45, 4,  C_WHT, 1)
draw_thick_line(home_canvas, 6,  37, 45, 37, C_WHT, 2)  # Bottom
draw_thick_line(home_canvas, 6,  38, 45, 38, C_WHT, 1)
draw_thick_line(home_canvas, 14, 3,  6,  37, C_WHT, 2)  # Outer perspective diagonal!
draw_thick_line(home_canvas, 44, 3,  44, 37, C_WHT, 2)  # Inner vertical edge

# Right Perspective Batter's Box (mirror symmetric!):
# Top: y=3, x=82..113; Bottom: y=37, x=82..121
draw_thick_line(home_canvas, 82, 3,  113, 3,  C_WHT, 2)
draw_thick_line(home_canvas, 82, 4,  113, 4,  C_WHT, 1)
draw_thick_line(home_canvas, 82, 37, 121, 37, C_WHT, 2)
draw_thick_line(home_canvas, 82, 38, 121, 38, C_WHT, 1)
draw_thick_line(home_canvas, 82, 3,  82,  37, C_WHT, 2)
draw_thick_line(home_canvas, 113,3,  121, 37, C_WHT, 2)

# Continuous Foul-Line extensions connecting Row 15 (x=69 & x=186 -> home_canvas x=5 & x=122) to box top!
draw_thick_line(home_canvas, 14, 3,  6,  0,  C_WHT, 2)
draw_thick_line(home_canvas, 113,3,  121,0,  C_WHT, 2)

# CRISP 3D BEVELED HOME PLATE (centered x=52..75 -> 24px wide, y=22..35 -> 14px tall)!
# Pure White pentagon cleanly centered in cols 14..16 (local x=48..79)!
for y in range(22, 36):
    if y <= 28:
        hw = 11
    else:
        hw = max(0, 11 - (y - 28) * 1.6)
    x_l = int(round(63.5 - hw))
    x_r = int(round(63.5 + hw))
    for x in range(x_l, x_r + 1):
        home_canvas[y][x] = C_WHT
# Crisp 1px black drop-shadow along bottom two bevel edges (strictly on rows/tiles that don't clash with white!)
# Actually keep Home Plate pure razor-crisp White on Warm Ochre (2 colors = 0 clash), plus 1px Black bottom bevel on y=36!
for x in range(60, 68):
    home_canvas[36][x] = C_BLK

# Deduplicate all 80 tiles of the Home Plate / Batter's Box map into Bank 2 tiles starting at 32!
HOME_TILE_MAP = []  # 5 rows x 16 cols of tile IDs!
tile_dedup = {}
# Seed dedup with tile 3 (solid dirt)
solid_dirt_key = (tuple([0]*8), tuple([(C_LYEL<<4)|C_DYEL]*8))
tile_dedup[solid_dirt_key] = 3

for ty in range(5):
    row_ids = []
    for tx in range(16):
        sub = [[home_canvas[ty*8 + ly][tx*8 + lx] for lx in range(8)] for ly in range(8)]
        b8, c8 = encode_2color_tile(sub, default_fg=C_LYEL, default_bg=C_DYEL)
        # If solid C_DYEL, map to tile 3
        if all(b == 0 for b in b8) and all((c & 0x0F) == C_DYEL for c in c8):
            row_ids.append(3)
            continue
        key = (tuple(b8), tuple(c8))
        if key not in tile_dedup:
            tid = add_tile(B2_PGT, B2_PCT, b8, c8)
            tile_dedup[key] = tid
        row_ids.append(tile_dedup[key])
    HOME_TILE_MAP.append(row_ids)

CATCHER_BASE_TILE = len(B2_PGT) // 8
print(f"Home Plate + Perspective Boxes deduplicated to {CATCHER_BASE_TILE - 32} unique tiles!")

# COMMERCIAL-GRADE 24x24 BLACK-OUTLINED CROUCHED CATCHER (3x3 = 9 tiles, ZERO sprites!)
# Uses pure TMS9918A tile-seam artistry:
#   Center tile (col 15): Black outline/mask-bars + Crisp Red/Blue Protector + White highlights!
#   Side tiles (col 14 & 16): Black-outlined Arms, Raised Catcher's Mitt & Crouched Shin Guards on Ochre Dirt!
CAT_ART = [
    "........########........",  # 0: Helmet top outline
    "......##RRRRRRRR##......",  # 1: Helmet dome
    ".....#RRRRRRRRRRRR#.....",  # 2: Helmet wide
    ".....#R##R####R##R#.....",  # 3: Catcher mask bars!
    "......#R########R#......",  # 4: Mask chin guard
    "....###BBBBBBBBBB###....",  # 5: Chest protector top
    "...#BB#BBBBBBBBBB#BB#...",  # 6: Shoulders + Mitt
    "..#BBB#BB#BBBB#BB#BBB#..",  # 7: Raised Mitt (Left) + Rib pads
    "..#BBB#BBBBBBBBBB#BBB#..",  # 8: Mitt pocket + Chest
    "..#BBB#BB#BBBB#BB#BBB#..",  # 9: Chest pad straps
    "...###BBBBBBBBBBBB###...",  # 10: Waist
    "....##BBBBBBBBBBBB##....",  # 11: Belt
    "...#WW###WWWWWW###WW#...",  # 12: Crouched thighs
    "..#WWWW#..####..#WWWW#..",  # 13: Wide knees
    "..#RRRR#........#RRRR#..",  # 14: Shin guards
    "..#RRRR#........#RRRR#..",  # 15: Shin guards
    "..#RRRR#........#RRRR#..",  # 16: Shin guards
    "..#RRRR#........#RRRR#..",  # 17: Ankles
    ".#######........#######.",  # 18: Black Cleats
    ".#######........#######.",  # 19: Cleat soles
    "........................",
    "........................",
    "........................",
    "........................",
]
# Resolve every 8x1 strip cleanly to <=2 TMS9918A colors per tile (no color clash!):
# Outer tiles (tx=0, tx=2): inside silhouette = Black/Red/Blue vs outside = C_DYEL.
# Wait: on rows where outer tile has outline + color + dirt (3 colors), use C_BLK for crisp silhouette on dirt,
# and inside center tile (tx=1) use C_BLK + Color (Red/Blue/White) with ZERO dirt!
cat_pal = {'.': C_DYEL, '#': C_BLK, 'R': C_RED, 'B': C_DBL, 'W': C_WHT}
cat_canvas = [[cat_pal[ch] for ch in row] for row in CAT_ART]
for ty in range(3):
    for tx in range(3):
        for ly in range(8):
            y = ty*8 + ly
            strip = cat_canvas[y][tx*8 : tx*8+8]
            uniq = set(strip)
            if len(uniq) > 2:
                if C_DYEL in uniq:
                    # On outer dirt-touching strip: keep C_DYEL + dominant non-dirt color (prefer Red/Blue for pads, Black for outline!)
                    non_dirt = [c for c in strip if c != C_DYEL]
                    # If mostly colored gear (R/B/W), show gear cleanly; else Black outline
                    gear = [c for c in non_dirt if c != C_BLK]
                    keep = gear[0] if len(gear) >= 3 else C_BLK
                    for lx in range(8):
                        if cat_canvas[y][tx*8 + lx] != C_DYEL:
                            cat_canvas[y][tx*8 + lx] = keep
                else:
                    # Interior strip: keep Black + primary color
                    for lx in range(8):
                        if cat_canvas[y][tx*8 + lx] not in (C_BLK, C_RED, C_DBL, C_WHT):
                            cat_canvas[y][tx*8 + lx] = C_BLK
                    # Ensure <=2
                    s2 = set(cat_canvas[y][tx*8 : tx*8+8])
                    if len(s2) > 2:
                        pri = [c for c in s2 if c != C_BLK][0]
                        for lx in range(8):
                            if cat_canvas[y][tx*8 + lx] != C_BLK:
                                cat_canvas[y][tx*8 + lx] = pri

cat_ids = add_pixel_region_tiles(B2_PGT, B2_PCT, cat_canvas, 0, 0, 3, 3)
assert len(cat_ids) == 9
assert len(B2_PGT) // 8 <= 128, f"Bank 2 overflowed 128 tiles: {len(B2_PGT)//8}"

while len(B2_PGT)//8 < 128:
    add_tile(B2_PGT, B2_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# SCREEN 1: UPGRADED FULL-SCREEN 184px STADIUM FIELD VIEW (128 tiles!)
#   Smooth Curved Infield Dirt Arc (ZERO blocky stair-steps!) + Clean Two-Tone Turf!
# ============================================================================
F_PGT, F_PCT = [], []
add_tile(F_PGT, F_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                      # 0: Black
add_tile(F_PGT, F_PCT, [0]*8, [(C_LGRN<<4)|C_GRN]*8)                     # 1: Clean Solid Med Grass
add_tile(F_PGT, F_PCT, [0]*8, [(C_GRN<<4)|C_LGRN]*8)                     # 2: Clean Solid Light Grass
add_tile(F_PGT, F_PCT, [0]*8, [(C_LYEL<<4)|C_DYEL]*8)                    # 3: Clean Solid Infield Dirt
add_tile(F_PGT, F_PCT, [0,0x55,0,0xAA,0,0x55,0,0xAA], [(C_DRED<<4)|C_DYEL]*8) # 4: Terracotta Warning Track
add_tile(F_PGT, F_PCT, rows_to_bits([
    "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
]), [(C_LYEL<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_CYN<<4)|C_DBL]*2) # 5: Crowd A
add_tile(F_PGT, F_PCT, rows_to_bits([
    ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
]), [(C_WHT<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LYEL<<4)|C_DBL]*2) # 6: Crowd B
add_tile(F_PGT, F_PCT, rows_to_bits([
    "########","........","..#...#.","..#...#.","..#...#.","..#...#.","........","########"
]), [(C_LYEL<<4)|C_DGRN]*1 + [(C_GRN<<4)|C_DGRN]*6 + [(C_BLK<<4)|C_DGRN]*1) # 7: Outfield Wall
# 8..11: Distance wall markers '3','2','0','4' on Deep Green Wall + Gold Rail
WALL_DIGITS = [
    ["########",".#####..",".....#..","..####..",".....#..",".#####..","........","########"], # 8: '3'
    ["########",".#####..",".....#..",".#####..",".#......",".#####..","........","########"], # 9: '2'
    ["########",".#####..",".#...#..",".#...#..",".#...#..",".#####..","........","########"], # 10: '0'
    ["########",".#...#..",".#...#..",".#####..",".....#..",".....#..","........","########"], # 11: '4'
]
for wd in WALL_DIGITS:
    add_tile(F_PGT, F_PCT, rows_to_bits(wd),
             [(C_LYEL<<4)|C_DGRN]*1 + [(C_WHT<<4)|C_DGRN]*6 + [(C_BLK<<4)|C_DGRN]*1)

# 12..15: Crisp White 45-deg Foul Lines (on Med Grass, Light Grass, Dirt)
for bg_c in (C_GRN, C_DYEL):
    add_tile(F_PGT, F_PCT, rows_to_bits([
        "##......",".##.....","..##....","...##...","....##..",".....##.","......##",".......#"
    ]), [(C_WHT<<4)|bg_c]*8)
    add_tile(F_PGT, F_PCT, rows_to_bits([
        "......##",".....##.","....##..","...##...","..##....",".##.....","##......","#......."
    ]), [(C_WHT<<4)|bg_c]*8)
# 12=L Grass, 13=R Grass, 14=L Dirt, 15=R Dirt

# 16..19: Bases (Empty Base, Occupied Runner on Base, Mound Rubber, Home Plate)
add_tile(F_PGT, F_PCT, rows_to_bits([
    "........","...##...","..####..",".######.",".######.","..####..","...##...","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 16: Empty White Base Bag
add_tile(F_PGT, F_PCT, rows_to_bits([
    "..####..",".######.","..####..","..####..",".######.",".######.","..####..","........"
]), [(C_DBL<<4)|C_DYEL]*3 + [(C_WHT<<4)|C_DYEL]*5) # 17: Occupied Runner standing on White Base!
add_tile(F_PGT, F_PCT, rows_to_bits([
    "........","........","........",".######.",".######.","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 18: Pitcher's Rubber
add_tile(F_PGT, F_PCT, rows_to_bits([
    "........",".######.",".######.",".######.","..####..","...##...","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 19: Overhead Home Plate

# 20..27: Smooth 45-deg & Curved Grass-to-Dirt Edge Transition Tiles (eliminates ALL stair-steps on the infield arc!!)
add_tile(F_PGT, F_PCT, rows_to_bits([
    "........","......##","....####","...#####","..######",".#######",".#######","########"
]), [(C_DYEL<<4)|C_GRN]*8) # 20: Outer Dirt Arc Top-Left
add_tile(F_PGT, F_PCT, rows_to_bits([
    "........","##......","####....","#####...","######..","#######.","#######.","########"
]), [(C_DYEL<<4)|C_GRN]*8) # 21: Outer Dirt Arc Top-Right
add_tile(F_PGT, F_PCT, rows_to_bits([
    "########",".#######",".#######","..######","...#####","....####","......##","........"
]), [(C_DYEL<<4)|C_GRN]*8) # 22: Outer Dirt Arc Bot-Left
add_tile(F_PGT, F_PCT, rows_to_bits([
    "########","#######.","#######.","######..","#####...","####....","##......","........"
]), [(C_DYEL<<4)|C_GRN]*8) # 23: Outer Dirt Arc Bot-Right

# Inner emerald diamond corners (Grass inside Dirt!)
add_tile(F_PGT, F_PCT, rows_to_bits([
    ".......#","......##",".....###","....####","...#####","..######",".#######","########"
]), [(C_GRN<<4)|C_DYEL]*8) # 24: Inner Grass TL
add_tile(F_PGT, F_PCT, rows_to_bits([
    "#.......","##......","###.....","####....","#####...","######..","#######.","########"
]), [(C_GRN<<4)|C_DYEL]*8) # 25: Inner Grass TR
add_tile(F_PGT, F_PCT, rows_to_bits([
    "########",".#######","..######","...#####","....####",".....###","......##",".......#"
]), [(C_GRN<<4)|C_DYEL]*8) # 26: Inner Grass BL
add_tile(F_PGT, F_PCT, rows_to_bits([
    "########","#######.","######..","#####...","####....","###.....","##......","#......."
]), [(C_GRN<<4)|C_DYEL]*8) # 27: Inner Grass BR

# 28: Inner Emerald Lawn
add_tile(F_PGT, F_PCT, [0]*8, [(C_GRN<<4)|C_GRN]*8)
# 29: Floodlight Tower on Row 1
add_tile(F_PGT, F_PCT, rows_to_bits([
    ".##.##..","########",".######.","..####..","...##...","...##...","..####..","########"
]), [(C_WHT<<4)|C_DBL]*3 + [(C_GRY<<4)|C_DBL]*4 + [(C_BLK<<4)|C_DBL]*1)

while len(F_PGT)//8 < 48:
    add_tile(F_PGT, F_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# 16x16 HARDWARE LAYERED SPRITES (TMS9918A VDP Reg 1 = $E2!)
# Each 16x16 sprite pattern = 32 bytes (TL 8B, BL 8B, TR 8B, BR 8B), index = k * 4!
# Color characters in ASCII art:
#   '.' = Transparent
#   '#' = Layer 0: Crisp 1px BLACK Outline + Eyes + Belt + Cleats!
#   'W' = Layer 1: Crisp WHITE Jersey / Pants / Face / Bat!
#   'T' = Layer 2: Vivid TEAM COLOR Cap / Helmet / Raglan Sleeves / Stirrups!
# ============================================================================
SGT = []

def emit_16x16_layer(grid16, target_chars):
    """Emit one 32-byte TMS9918A 16x16 sprite pattern matching any char in target_chars."""
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    pat_idx = len(SGT) // 8
    assert (pat_idx & 3) == 0
    # TMS9918A 16x16 quadrant order: Top-Left (0), Bot-Left (1), Top-Right (2), Bot-Right (3)
    for qx in (0, 8):
        for qy in (0, 8):
            for ly in range(8):
                bits = 0
                row = grid16[qy + ly]
                for lx in range(8):
                    if row[qx + lx] in target_chars:
                        bits |= (1 << (7 - lx))
                SGT.append(bits)
    return pat_idx

def add_layered_16x32(grid32, top_layers, bot_layers):
    """Emit layered 16x16 sprites for Top (y=0..15) and Bottom (y=16..31) halves."""
    assert len(grid32) == 32
    top_ids = [emit_16x16_layer(grid32[:16], chars) for chars in top_layers]
    bot_ids = [emit_16x16_layer(grid32[16:], chars) for chars in bot_layers]
    return top_ids, bot_ids

# --- 1) 2-HEAD-TALL COMMERCIAL PRO PITCHER (3 Poses x 6 layered 16x16 sprites = 18 patterns!) ---
# Pose 0: Classic Pro Set Stance (Big cute cap, expressive eyes, glove tucked at chest!)
PIT_P0 = [
    "....########....",
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..############..",  # Cap brim!
    "..#WWWWWWWWWW#..",
    "..#WW#WWWW#WW#..",  # Expressive eyes!
    "..#WWWWWWWWWW#..",
    "...#WWWWWWWW#...",
    "....########....",
    "..##TTWWWWTT##..",  # Raglan team sleeves + white jersey!
    ".#TTTWWWWWWTTT#.",
    ".#TTW######WTT#.",  # Glove tucked at chest!
    ".#TTW#TTTT#WTT#.",
    "..##WW####WW##..",
    "...#WWWWWWWW#...",
    "...##########...",  # Black belt!
    "...#WWWWWWWW#...",  # Pants hips
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...#WWW##WWW#...",
    "...#WWW##WWW#...",
    "...#WWW##WWW#...",
    "...#TTT##TTT#...",  # Team stirrups!
    "...#TTT##TTT#...",
    "...#TTT##TTT#...",
    "...####..####...",  # Black cleats!
    "..#####..#####..",
    "..#####..#####..",
    "................",
    "................",
    "................",
    "................",
]

# Pose 1: Dynamic High Leg-Kick Windup!
PIT_P1 = [
    "....########....",
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..############..",
    "..#WWWWWWWWWW#..",
    "..#WW#WWWW#WW#..",
    "..#WWWWWWWWWW#..",
    "...#WWWWWWWW#...",
    "..############..",  # Hands raised in windup!
    ".#TTTWWWWWWTTT#.",
    ".#TTWWWWWWWWTT#.",
    "..##WWWWWWWW##..",
    "...#WWWWWWWW#...",
    "...#WWWWWWWW#...",
    "...##########...",
    "...#WWWWWWWW#...",
    "...#WWWWWW####..",  # Right leg lifted HIGH!
    "...#WWWW#WWWW#..",
    "...#WWW##WWWW#..",
    "...#WWW#.#TTT#..",
    "...#WWW#.####...",
    "...#WWW#........",
    "...#TTT#........",
    "...#TTT#........",
    "...#TTT#........",
    "..#####.........",
    "..#####.........",
    "..#####.........",
    "................",
    "................",
    "................",
    "................",
]

# Pose 2: Explosive Pitch Release / Follow-Through!
PIT_P2 = [
    "................",
    "....########....",
    "...#TTTTTTTT#...",
    "..#TTTTTTTTTT#..",
    "..############..",
    "..#WWWWWWWWWW#..",
    "..#WW#WWWW#WW#..",
    "...#WWWWWWWW#...",
    ".####WWWWWW####.",  # Wide throwing follow-through!
    "#TTTTWWWWWWTTTT#",
    "#TT##WWWWWW##TT#",
    ".##.#WWWWWW#.##.",
    "....#WWWWWW#....",
    "...#WWWWWWWW#...",
    "...##########...",
    "..#WWWWWWWWWW#..",
    "..#WWWW##WWWW#..",  # Wide delivery stride!
    ".#WWWW#..#WWWW#.",
    ".#WWW#....#WWW#.",
    ".#WWW#....#WWW#.",
    ".#TTT#....#TTT#.",
    ".#TTT#....#TTT#.",
    ".#TTT#....#TTT#.",
    "#####......#####",
    "#####......#####",
    "#####......#####",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]

pit_pats = []
for pgrid in (PIT_P0, PIT_P1, PIT_P2):
    t_ids, b_ids = add_layered_16x32(pgrid, ['#', 'W', 'T'], ['#', 'W', 'T'])
    pit_pats.append((t_ids, b_ids))
print("Pitcher sprite pattern indices:", pit_pats)

# --- 2) 2-HEAD-TALL SIDE-PROFILE SLUGGER BATTER (Exact Gekitotsu Pennant Race silhouette!) ---
# Top 16x16: 3 layers (Black outline + White face/jersey/bat + Team Helmet/Sleeves)
# Bot 16x16: 2 layers (Black outline/belt/cleats + White pants) -> leaves 2 slots for Ball + Swinging Bat!!
BAT_READY = [
    "...###..........",  # Thick upright vertical bat cocked over shoulder!
    "...#W#..######..",  # Batting helmet crown!
    "...#W#.#TTTTTT#.",
    "...#W#.#TTTTTTT#",  # Helmet earflap + visor facing right!
    "...#W#.########.",
    "...#W#.#WWWWWW#.",  # Side face profile!
    "...#W#.#WWWW#W#.",  # Eye looking right at pitcher!
    "...#W#..#WWWWW#.",  # Jaw/chin
    "...#W#..######..",
    "...#W###TTWWTT#.",  # Hands gripping bat + shoulders!
    "....###TTTWWWT#.",
    "....##WWTTTTWW#.",  # Hands holding bat handle!
    ".....#WWWWWWWW#.",
    ".....#WWWWWWWW#.",
    ".....#WWWWWWWW#.",
    ".....##########.",  # Black belt!
    ".....#WWWWWWWW#.",  # Athletic hips!
    "....#WWWWWWWW#..",
    "....#WWWWWWWW#..",
    "....#WWW##WWW#..",  # Bent athletic batting knees!
    "...#WWW#..#WWW#.",
    "...#WWW#..#WWW#.",
    "...#WWW#..#WWW#.",
    "...#WWW#..#WWW#.",
    "...#WWW#..#WWW#.",
    "..#####...#####.",  # Crisp black cleats!
    "..#####...#####.",
    "................",
    "................",
    "................",
    "................",
    "................",
]

# Full Follow-Through Swing Pose (bat has whipped across to the right!)
BAT_SWING = [
    "................",
    "........######..",
    ".......#TTTTTT#.",
    ".......#TTTTTTT#",
    ".......########.",
    ".......#WWWWWW#.",
    ".......#WWWW#W#.",
    "........#WWWWW#.",
    "........######..",
    "......##TTWWWW#.",
    ".....#TTTWWWWWW#",  # Arms fully extended right toward home plate!
    ".....#TTWWWWWWW#",
    "......#WWWWWWWW#",
    "......#WWWWWW##.",
    "......#WWWWWW#..",
    "......########..",
    ".....#WWWWWWWW#.",  # Pivoted lower body!
    "....#WWWWWWWW#..",
    "....#WWWWWWWW#..",
    "...#WWW###WWWW#.",
    "...#WWW#..#WWW#.",
    "..#WWW#...#WWW#.",
    "..#WWW#...#WWW#.",
    "..#WWW#...#WWW#.",
    "..#WWW#...#WWW#.",
    ".#####....#####.",
    ".#####....#####.",
    "................",
    "................",
    "................",
    "................",
    "................",
]

bat_ready_t, bat_ready_b = add_layered_16x32(BAT_READY, ['#', 'W', 'T'], ['#', 'W'])
bat_swing_t, bat_swing_b = add_layered_16x32(BAT_SWING, ['#', 'W', 'T'], ['#', 'W'])
print("Batter Ready:", bat_ready_t, bat_ready_b, "Swing:", bat_swing_t, bat_swing_b)

# Extended 16x16 Swinging Bat + Dynamic Motion Swoosh Arc (drawn at P_BAT_X+15, y=140 -> ZERO overlap w/ Batter Top!)
SPR_BAT_EXT = emit_16x16_layer([
    "...........#####",  # Upper swing speed trail!
    "........###.....",
    "#####..########.",  # Thick wooden bat barrel sweeping across home plate!
    "################",
    "################",
    "#####..########.",
    "................",
    ".....####.......",  # Lower motion swoosh!
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
], {'#'})

# Glossy 6x6 Closeup Baseball (centered inside 16x16 sprite)
SPR_BALL_BIG = emit_16x16_layer([
    "................",
    "................",
    "................",
    "................",
    "................",
    "......####......",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    "......####......",
    "................",
    "................",
    "................",
    "................",
    "................",
], {'#'})

# Dark Oval Ground Shadow
SPR_SHADOW = emit_16x16_layer([
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......####......",
    ".....######.....",
    "......####......",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
], {'#'})

# Small 4x4 Overhead Field Baseball
SPR_BALL_SM = emit_16x16_layer([
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......####......",
    ".....######.....",
    ".....######.....",
    "......####......",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
], {'#'})

# 2-Frame Athletic Sprinting Overhead Fielder (12x12 inside 16x16 — pumping legs + glove!)
SPR_FLD_0 = emit_16x16_layer([
    "................",
    "................",
    "......####......",  # Cap
    ".....######.....",
    "......####......",
    "....########....",  # Wide shoulders + glove
    "...###.##.###...",
    "...##.####.##...",
    ".....######.....",
    ".....##..##.....",  # Stride pose A!
    "....##....##....",
    "...###....##....",
    "................",
    "................",
    "................",
    "................",
], {'#'})

SPR_FLD_1 = emit_16x16_layer([
    "................",
    "................",
    "......####......",
    ".....######.....",
    "......####......",
    "....########....",
    "...##.####.##...",
    "....########....",
    ".....######.....",
    ".....##..##.....",  # Stride pose B!
    ".....##..###....",
    ".....##.........",
    "................",
    "................",
    "................",
    "................",
], {'#'})

print(f"Extra sprite indices: BAT_EXT={SPR_BAT_EXT}, BALL_BIG={SPR_BALL_BIG}, SHADOW={SPR_SHADOW}, BALL_SM={SPR_BALL_SM}, FLD={SPR_FLD_0}/{SPR_FLD_1}")
assert len(SGT) <= 2048
while len(SGT) < 1280:
    SGT.append(0)

# Write all binary assets + home plate map table!
with open(os.path.join(OUT_DIR, "bbp_b0_pgt.bin"), "wb") as f: f.write(bytes(B0_PGT))
with open(os.path.join(OUT_DIR, "bbp_b0_pct.bin"), "wb") as f: f.write(bytes(B0_PCT))
with open(os.path.join(OUT_DIR, "bbp_b1_pgt.bin"), "wb") as f: f.write(bytes(B1_PGT))
with open(os.path.join(OUT_DIR, "bbp_b1_pct.bin"), "wb") as f: f.write(bytes(B1_PCT))
with open(os.path.join(OUT_DIR, "bbp_b2_pgt.bin"), "wb") as f: f.write(bytes(B2_PGT))
with open(os.path.join(OUT_DIR, "bbp_b2_pct.bin"), "wb") as f: f.write(bytes(B2_PCT))
with open(os.path.join(OUT_DIR, "bbp_fld_pgt.bin"), "wb") as f: f.write(bytes(F_PGT))
with open(os.path.join(OUT_DIR, "bbp_fld_pct.bin"), "wb") as f: f.write(bytes(F_PCT))
with open(os.path.join(OUT_DIR, "bbp_sgt.bin"), "wb") as f: f.write(bytes(SGT))

# Save HOME_TILE_MAP (80 bytes: 5 rows x 16 cols) & CATCHER_BASE_TILE constant!
flat_home = [tid for row in HOME_TILE_MAP for tid in row]
with open(os.path.join(OUT_DIR, "bbp_home_map.bin"), "wb") as f: f.write(bytes(flat_home))

print(f"Generated PJ06 #10-1 PRO assets cleanly! CATCHER_BASE={CATCHER_BASE_TILE}, SGT={len(SGT)}B")
