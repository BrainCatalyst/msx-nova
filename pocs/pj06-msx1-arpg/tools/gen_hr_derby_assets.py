#!/usr/bin/env python3
"""
Generate PJ06 #10-1A HOME RUN DERBY (MSX1 Night Stadium 3D Arcade Showcase).
MSX1 SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, Zero Color Clash, <=4 Sprites/Scanline):
  - Bank 0 (Rows 0..7): Midnight Night Sky w/ Stars, Twin Glowing Floodlight Towers, Live Center Jumbotron,
                        Upper-Deck Night Crowd, Deep-Green Outfield Wall (100M / 122M / 100M) + Gold HR Rail
  - Bank 1 (Rows 8..15): Clean Mowed Emerald Turf, Smooth Baked 64x24 Elliptical 3D Mound, Curved Home Dirt Arc,
                         3D Strike Zone Brackets, Giant 32x48 Foreground Slugger Upper Half (Ready & Swing BG!)
  - Bank 2 (Rows 16..23): Clean Warm Ochre Dirt, Giant 32x48 Slugger Lower Half (Ready & Swing BG!),
                          32x16 3D Beveled Home Plate, Double-Bordered Lower-Left/Right Telemetry HUD Frames
  - SGT (16x16 Sprites): 3-Pose Layered Pitcher, 5-Stage 3D Zooming Baseball (2x2 -> 10x10 Seamed Impact Ball!),
                         2D Meet Reticle, Bat-Crack Starburst, Multi-Color Night Sky Fireworks!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "hr_derby_assets")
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

def add_pixel_region_tiles(pgt, pct, canvas, tx0, ty0, tw, th, default_bg=C_BLK):
    ids = []
    for ty in range(th):
        for tx in range(tw):
            sub = [[canvas[(ty0+ty)*8 + ly][(tx0+tx)*8 + lx] for lx in range(8)] for ly in range(8)]
            b8, c8 = encode_2color_tile(sub, default_fg=C_WHT, default_bg=default_bg)
            ids.append(add_tile(pgt, pct, b8, c8))
    return ids

# ============================================================================
# BANK 0 (Rows 0..7): NIGHT SKY, TWIN FLOODLIGHTS, JUMBOTRON FRAME, NIGHT CROWD, OUTFIELD WALL
# ============================================================================
B0_PGT, B0_PCT = [], []

# 0..3: Night Sky variants (Solid Dark Blue, Starry A, Starry B, Black Jumbotron Interior)
add_tile(B0_PGT, B0_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Solid Black (Jumbotron BG)
add_tile(B0_PGT, B0_PCT, [0]*8, [(C_WHT<<4)|C_DBL]*8)                           # 1: Deep Midnight Sky
add_tile(B0_PGT, B0_PCT, [0,0x10,0,0,0,0x02,0,0], [(C_WHT<<4)|C_DBL]*8)         # 2: Starry Night Sky A
add_tile(B0_PGT, B0_PCT, [0,0,0x40,0,0,0,0x08,0], [(C_LYEL<<4)|C_DBL]*8)        # 3: Starry Night Sky B

# 4..11: Twin Giant Stadium Floodlight Towers (2x3 tiles: Top Glowing Bank L/R, Mid Bank L/R, Steel Lattice Pole L/R)
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    ".#######","#.##.##.","########","#.##.##.","########",".#######","..##..#.","..#..##."
]), [(C_GRY<<4)|C_DBL]*1 + [(C_WHT<<4)|C_DBL]*4 + [(C_LYEL<<4)|C_DBL]*1 + [(C_GRY<<4)|C_DBL]*2) # 4: Flood Top-L
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "#######.",".##.##.#","########",".##.##.#","########","#######.",".#..##..",".##..#.."
]), [(C_GRY<<4)|C_DBL]*1 + [(C_WHT<<4)|C_DBL]*4 + [(C_LYEL<<4)|C_DBL]*1 + [(C_GRY<<4)|C_DBL]*2) # 5: Flood Top-R
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "....##..","....###.","....#.#.","....##..","....#.#.","....###.","....##..","....#.#."
]), [(C_GRY<<4)|C_DBL]*8)                                                                        # 6: Lattice Pole-L
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "..##....",".###....",".#.#....","..##....",".#.#....",".###....","..##....",".#.#...."
]), [(C_GRY<<4)|C_DBL]*8)                                                                        # 7: Lattice Pole-R

# 8..15: Glowing Stadium Jumbotron Frame (TL, T, TR, L, R, BL, B, BR — Metallic Cyan & Gold Trim!)
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........",".#######",".#......",".#.#####",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_LYEL<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 8: Jumbo TL
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........","########","........","########","........","........","........","........"
]), [(C_LYEL<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 9: Jumbo Top
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........","#######.","......#.","#####.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_LYEL<<4)|C_DBL]*2 + [(C_CYN<<4)|C_BLK]*6) # 10: Jumbo TR
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_CYN<<4)|C_BLK]*8)                         # 11: Jumbo L
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_CYN<<4)|C_BLK]*8)                         # 12: Jumbo R
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#####",".#......",".#######","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_LYEL<<4)|C_BLK]*2) # 13: Jumbo BL
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........","........","........","........","########","........","########","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_LYEL<<4)|C_BLK]*2) # 14: Jumbo Bot
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","#####.#.","......#.","#######.","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_LYEL<<4)|C_BLK]*2) # 15: Jumbo BR

# 16..27: Night Upper-Deck Crowd, Stadium Railing, Deep-Green Outfield Wall + 100/122/100 Distance Numbers, Batter's Eye
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
]), [(C_LYEL<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_CYN<<4)|C_BLK]*2) # 16: Night Crowd A
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
]), [(C_WHT<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_DBL<<4)|C_BLK]*1 + [(C_LYEL<<4)|C_BLK]*2) # 17: Night Crowd B

add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "########","........","..#...#.","..#...#.","..#...#.","..#...#.","..#...#.","..#...#."
]), [(C_LYEL<<4)|C_DGRN]*1 + [(C_GRN<<4)|C_DGRN]*7) # 18: Outfield Wall Top (with Bright Yellow HR Rail!)
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "..#...#.","..#...#.","..#...#.","..#...#.","........","########","########","########"
]), [(C_GRN<<4)|C_DGRN]*4 + [(C_BLK<<4)|C_DGRN]*1 + [(C_DRED<<4)|C_DYEL]*3) # 19: Outfield Wall Bot + Warning Track!

add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "########","........","........","........","........","........","........","........"
]), [(C_LYEL<<4)|C_DGRN]*1 + [(C_BLK<<4)|C_DGRN]*7) # 20: Center Batter's Eye Wall Top
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........","........","........","........","........","########","########","########"
]), [(C_BLK<<4)|C_DGRN]*4 + [(C_BLK<<4)|C_DGRN]*1 + [(C_DRED<<4)|C_DYEL]*3) # 21: Center Batter's Eye Bot + Track!

# 22..25: Crisp Outfield Distance Markers '1', '0', '2', 'M' on Padded Green Wall!
for d_rows in [
    ["########","...##...","..###...","...##...","...##...","..####..","........","........"], # 22: '1'
    ["########","..####..",".##..##.",".##..##.",".##..##.","..####..","........","........"], # 23: '0'
    ["########","..####..",".....##.","..####..",".##.....",".######.","........","........"], # 24: '2'
    ["########",".#...#..",".#####..",".#.#.#..",".#...#..",".#...#..","........","........"], # 25: 'M'
]:
    add_tile(B0_PGT, B0_PCT, rows_to_bits(d_rows),
             [(C_LYEL<<4)|C_DGRN]*1 + [(C_WHT<<4)|C_DGRN]*7)

# 26: Stadium Roof Skyline Silhouette (horizon accent under night sky!)
add_tile(B0_PGT, B0_PCT, rows_to_bits([
    "........","........","........","........","........",".#######","########","########"
]), [(C_BLK<<4)|C_DBL]*8)

while len(B0_PGT)//8 < 128:
    add_tile(B0_PGT, B0_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# BANK 1 (Rows 8..15):
#   0..15:  Clean Emerald Turf, Warm Dirt, 3D Strike Zone Brackets
#   16..39: Smooth Baked 64x24 Elliptical 3D Pitcher's Mound (8x3 = 24 tiles, Rows 8..10, cols 12..19!)
#   40..71: Smooth Baked Row 15 Curved Grass-to-Dirt Home Circle Arc (32x1 = 32 tiles!)
#   72..103: GIANT 32x48 FOREGROUND SLUGGER UPPER HALF (4x4 = 16 tiles x 2 poses = 32 tiles, Rows 12..15 cols 5..8!)
# ============================================================================
B1_PGT, B1_PCT = [], []

add_tile(B1_PGT, B1_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)     # 0: Black
add_tile(B1_PGT, B1_PCT, [0]*8, [(C_LGRN<<4)|C_GRN]*8)    # 1: Clean Med Emerald Grass
add_tile(B1_PGT, B1_PCT, [0]*8, [(C_GRN<<4)|C_LGRN]*8)    # 2: Clean Light Emerald Grass
add_tile(B1_PGT, B1_PCT, [0]*8, [(C_LYEL<<4)|C_DYEL]*8)   # 3: Clean Warm Ochre Dirt

# 4..15: Crisp White 3D Transparent Strike-Zone Frame on Med/Light Grass!
# Strike Zone sits cleanly at cols 13..18 (Rows 12..15 = Turf, Row 16 = Dirt)!
# Col 13 is (13&2)=0 -> C_GRN; Col 14..15 -> C_LGRN; Col 16..17 -> C_GRN; Col 18 -> C_LGRN!
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","..######","..##....","..#.....","..#.....","..#.....","..#.....","..#....."
]), [(C_WHT<<4)|C_GRN]*8)  # 4: SZ TL (col 13, C_GRN)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","########","........","........","........","........","........","........"
]), [(C_WHT<<4)|C_LGRN]*8) # 5: SZ Top on LGRN (cols 14..15)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","########","........","........","........","........","........","........"
]), [(C_WHT<<4)|C_GRN]*8)  # 6: SZ Top on GRN (cols 16..17)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","######..","....##..",".....#..",".....#..",".....#..",".....#..",".....#.."
]), [(C_WHT<<4)|C_LGRN]*8) # 7: SZ TR (col 18, C_LGRN)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "..#.....","..#.....","..#.....","..#.....","..#.....","..#.....","..#.....","..#....."
]), [(C_WHT<<4)|C_GRN]*8)  # 8: SZ Left edge (col 13, C_GRN)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    ".....#..",".....#..",".....#..",".....#..",".....#..",".....#..",".....#..",".....#.."
]), [(C_WHT<<4)|C_LGRN]*8) # 9: SZ Right edge (col 18, C_LGRN)
# Subtle inner 3x3 zone corner ticks on turf (makes reading inside/outside/high/low super intuitive!)
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","........","........","....#...","........","........","........","........"
]), [(C_WHT<<4)|C_LGRN]*8) # 10: Subtle inner grid dot on LGRN
add_tile(B1_PGT, B1_PCT, rows_to_bits([
    "........","........","........","....#...","........","........","........","........"
]), [(C_WHT<<4)|C_GRN]*8)  # 11: Subtle inner grid dot on GRN
# 12..15 padding
for _ in range(4):
    add_tile(B1_PGT, B1_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)
assert len(B1_PGT)//8 == 16

# 16..39: Smooth Elliptical 3D Mound (8x3 = 24 tiles, Rows 8..10, cols 12..19!)
MW, MH = 64, 24
mc = [[C_GRN]*MW for _ in range(MH)]
for y in range(MH):
    for x in range(MW):
        col_idx = 12 + (x // 8)
        gc = C_GRN if ((col_idx & 2) == 0) else C_LGRN
        dx = (x - 31.5) / 29.0
        dy = (y - 12.0) / 9.8
        dy_sh = (y - 13.5) / 9.8
        if dx*dx + dy*dy <= 1.0:
            if 24 <= x <= 39 and 13 <= y <= 15:
                mc[y][x] = C_WHT
            else:
                mc[y][x] = C_DYEL
        elif dx*dx + dy_sh*dy_sh <= 1.0 and y >= 12:
            mc[y][x] = C_DRED
        else:
            mc[y][x] = gc
for ty in range(3):
    for tx in range(8):
        for ly in range(8):
            y = ty*8 + ly
            if len(set(mc[y][tx*8:tx*8+8])) > 2:
                for lx in range(8):
                    if mc[y][tx*8+lx] == C_DRED:
                        mc[y][tx*8+lx] = C_DYEL
m_ids = add_pixel_region_tiles(B1_PGT, B1_PCT, mc, 0, 0, 8, 3, default_bg=C_GRN)
assert m_ids[0] == 16 and len(m_ids) == 24
assert len(B1_PGT)//8 == 40

# 40..71: Smooth Row 15 Curved Grass-to-Dirt Arc (32 tiles, plus clean vertical Strike-Zone lines at cols 13 & 18!)
arc = [[C_GRN]*256 for _ in range(8)]
for ly in range(8):
    sy = 120 + ly
    for x in range(256):
        col_idx = x // 8
        gc = C_GRN if ((col_idx & 2) == 0) else C_LGRN
        dx = (x - 127.5) / 116.0
        by = 121.0 + 7.0 * (dx * dx)
        arc[ly][x] = C_DYEL if sy >= by else gc
# Bake crisp vertical white Strike-Zone edges cleanly on Row 15 col 13 (x=106) & col 18 (x=149)!
for ly in range(8):
    arc[ly][13*8 + 2] = C_WHT
    arc[ly][18*8 + 5] = C_WHT
for tx in (13, 18):
    for ly in range(8):
        if len(set(arc[ly][tx*8:tx*8+8])) > 2:
            for lx in range(8):
                if arc[ly][tx*8+lx] in (C_GRN, C_LGRN):
                    arc[ly][tx*8+lx] = C_DYEL
arc_ids = add_pixel_region_tiles(B1_PGT, B1_PCT, arc, 0, 0, 32, 1, default_bg=C_GRN)
assert arc_ids[0] == 40 and len(arc_ids) == 32
assert len(B1_PGT)//8 == 72

# ============================================================================
# GIANT 32x48 FOREGROUND PRO SLUGGER (Zero Sprites! Split seamlessly across Bank 1 Rows 12..15 & Bank 2 Rows 16..17!)
# Placed at cols 5..8 (x=40..71): col 5=C_GRN, cols 6..7=C_LGRN, col 8=C_GRN on Rows 12..15; C_DYEL on Rows 16..17!
# ============================================================================
SLUG_READY = [
    # Rows 12..15 (y=0..31, 32px tall in Bank 1!)
    "....####........................",  # 0: Thick Upright Bat Tip!
    "...#WWWW#.......................",  # 1
    "...#WWWW#......#########........",  # 2: Batting Helmet Crown!
    "...#WWWW#....##BBBBBBBBB##......",  # 3
    "...#WWWW#...#BBBBBBBBBBBBB#.....",  # 4
    "...#WWWW#..#BBBBBBBBBBBBBBB##...",  # 5: Helmet Visor facing right!
    "...#WWWW#..#BBBBBBBBBBBBBBBBB#..",  # 6
    "...#WWWW#..##################...",  # 7: Brim shadow
    "...#WWWW#..#WWWWWWWWWWWWWW#.....",  # 8: Side profile face!
    "...#WWWW#..#WWWWWWWWWW##WW#.....",  # 9: Determined eye!
    "...#WWWW#..#WWWWWWWWWWWWWW#.....",  # 10
    "....#WW#....#WWWWWWWWWWWW#......",  # 11: Jawline
    "....#WW#.....###########........",  # 12: Neck
    "....#WW#...##BBBBWWWWBBB##......",  # 13: Muscular Pro Shoulders!
    "....#WW#..#BBBBBWWWWWWBBBB#.....",  # 14
    "....####.#BBBBWWWWWWWWWWBBB#....",  # 15: Hands gripping bat!
    "....#WW##BBBBWWWWWWWWWWWWBB#....",  # 16
    "....###BBBBWWWWWWWWWWWWWWBB#....",  # 17: Jersey #4 chest!
    "......#BBBWWWWWWWWWWWWWWWW#.....",  # 18
    ".......#BWWWWWWWWWWWWWWWWW#.....",  # 19
    ".......#WWWWWWWWWWWWWWWWWW#.....",  # 20
    ".......#WWWWWWWWWWWWWWWWW#......",  # 21
    "........#WWWWWWWWWWWWWWWW#......",  # 22
    "........#WWWWWWWWWWWWWWWW#......",  # 23
    "........#WWWWWWWWWWWWWWWW#......",  # 24
    "........##################......",  # 25: Black Pro Belt!
    "........##################......",  # 26
    ".......#WWWWWWWWWWWWWWWWWW#.....",  # 27: Athletic Hips
    ".......#WWWWWWWWWWWWWWWWWW#.....",  # 28
    "......#WWWWWWWWWWWWWWWWWWWW#....",  # 29
    "......#WWWWWWWW####WWWWWWWW#....",  # 30: Bent batting knees!
    "......#WWWWWWW#....#WWWWWWW#....",  # 31
    # Rows 16..17 (y=32..47, 16px tall in Bank 2 on Warm Ochre Dirt!)
    ".....#WWWWWWW#......#WWWWWWW#...",  # 32
    ".....#WWWWWWW#......#WWWWWWW#...",  # 33
    ".....#WWWWWWW#......#WWWWWWW#...",  # 34
    ".....#BBBBBBB#......#BBBBBBB#...",  # 35: Royal Blue Stirrup Socks!
    ".....#BBBBBBB#......#BBBBBBB#...",  # 36
    ".....#BBBBBBB#......#BBBBBBB#...",  # 37
    ".....#BBBBBBB#......#BBBBBBB#...",  # 38
    ".....#BBBBBBB#......#BBBBBBB#...",  # 39
    "....##########......##########..",  # 40: Pro Black Cleats!
    "...###########......###########.",  # 41
    "...###########......###########.",  # 42
    "................................",  # 43
    "................................",  # 44
    "................................",  # 45
    "................................",  # 46
    "................................",  # 47
]

# Pose 1: EXPLOSIVE FOLLOW-THROUGH SWING (Torso twisted, Arms whipped right, Bat blasting across strike zone!)
SLUG_SWING = [
    "................................",  # 0
    "................................",  # 1
    "................#########.......",  # 2: Leaning into the blast!
    "..............##BBBBBBBBB##.....",  # 3
    ".............#BBBBBBBBBBBBB#....",  # 4
    "............#BBBBBBBBBBBBBBB##..",  # 5
    "............#BBBBBBBBBBBBBBBBB#.",  # 6
    "............##################..",  # 7
    "............#WWWWWWWWWWWWWW#....",  # 8
    "............#WWWWWWWWWW##WW#....",  # 9
    "............#WWWWWWWWWWWWWW#....",  # 10
    ".............#WWWWWWWWWWWW#.....",  # 11
    "..............###########.......",  # 12
    "...........##BBBBWWWWWWWW##.....",  # 13: Rotated shoulders!
    "..........#BBBBBWWWWWWWWWWW####.",  # 14: Arms extended full power!
    ".........#BBBBWWWWWWWWWWWWWWWWWW",  # 15: Bat whipping out to right!
    ".........#BBBBWWWWWWWWWWWWWWWWWW",  # 16
    ".........#BBBWWWWWWWWWWWWWWWW###",  # 17
    ".........#BBBWWWWWWWWWWWWWW##...",  # 18
    ".........#WWWWWWWWWWWWWWWW#.....",  # 19
    ".........#WWWWWWWWWWWWWWWW#.....",  # 20
    ".........#WWWWWWWWWWWWWWW#......",  # 21
    ".........#WWWWWWWWWWWWWWW#......",  # 22
    ".........#WWWWWWWWWWWWWW#.......",  # 23
    ".........#WWWWWWWWWWWWWW#.......",  # 24
    ".........################.......",  # 25: Belt
    ".........################.......",  # 26
    "........#WWWWWWWWWWWWWWWW#......",  # 27: Pivoted Hips!
    ".......#WWWWWWWWWWWWWWWWWW#.....",  # 28
    "......#WWWWWWWWWWWWWWWWWWWW#....",  # 29
    ".....#WWWWWWWW####WWWWWWWWWW#...",  # 30
    "....#WWWWWWWW#....#WWWWWWWWW#...",  # 31
    # Rows 16..17 (y=32..47 in Bank 2 on Ochre Dirt!)
    "....#WWWWWWW#......#WWWWWWWW#...",  # 32
    "...#WWWWWWW#........#WWWWWWW#...",  # 33
    "...#WWWWWWW#........#WWWWWWW#...",  # 34
    "...#BBBBBBB#........#BBBBBBB#...",  # 35
    "...#BBBBBBB#........#BBBBBBB#...",  # 36
    "...#BBBBBBB#........#BBBBBBB#...",  # 37
    "...#BBBBBBB#........#BBBBBBB#...",  # 38
    "...#BBBBBBB#........#BBBBBBB#...",  # 39
    "..##########........##########..",  # 40
    ".###########........###########.",  # 41
    ".###########........###########.",  # 42
    "................................",  # 43
    "................................",  # 44
    "................................",  # 45
    "................................",  # 46
    "................................",  # 47
]

def bake_slugger_pose(art48, col_start=5):
    """Resolve 32x48 slugger strictly to <=2 TMS9918A colors per 8x1 strip on cols 5..8 (Rows 12..17)."""
    pal = {'#': C_BLK, 'W': C_WHT, 'B': C_DBL}
    canvas = [[C_GRN]*32 for _ in range(48)]
    for y in range(48):
        for x in range(32):
            ch = art48[y][x]
            if ch == '.':
                if y >= 32:
                    canvas[y][x] = C_DYEL
                else:
                    # Match Row 15 smooth dirt arc & grass stripes!
                    sx = col_start*8 + x
                    sy = 12*8 + y
                    if y >= 24:
                        dx = (sx - 127.5) / 116.0
                        by = 121.0 + 7.0 * (dx * dx)
                        bgc = C_DYEL if sy >= by else (C_GRN if (((sx//8) & 2) == 0) else C_LGRN)
                    else:
                        bgc = C_GRN if (((sx//8) & 2) == 0) else C_LGRN
                    canvas[y][x] = bgc
            else:
                canvas[y][x] = pal[ch]

    # Resolve any 8x1 strip with >2 colors cleanly (commercial MSX1 tile-art discipline!):
    for ty in range(6):
        for tx in range(4):
            for ly in range(8):
                y = ty*8 + ly
                strip = canvas[y][tx*8 : tx*8+8]
                uniq = set(strip)
                if len(uniq) > 2:
                    bg_present = [c for c in uniq if c in (C_GRN, C_LGRN, C_DYEL)]
                    fg_present = [c for c in uniq if c not in (C_GRN, C_LGRN, C_DYEL)]
                    if bg_present:
                        # Background-touching edge strip: keep single bg + dominant body color (prefer White/Blue fill if >=3px else Black outline!)
                        bg_keep = bg_present[0]
                        fills = [c for c in strip if c in (C_WHT, C_DBL)]
                        if fills:
                            # Pick most frequent fill color
                            fg_keep = max(set(fills), key=fills.count)
                        else:
                            fg_keep = C_BLK
                        for lx in range(8):
                            c = canvas[y][tx*8 + lx]
                            if c in (C_GRN, C_LGRN, C_DYEL):
                                canvas[y][tx*8 + lx] = bg_keep
                            else:
                                canvas[y][tx*8 + lx] = fg_keep
                    else:
                        # Interior strip (Black + White + Blue): keep Black outline + dominant fill!
                        fills = [c for c in strip if c != C_BLK]
                        fg_keep = max(set(fills), key=fills.count)
                        for lx in range(8):
                            if canvas[y][tx*8 + lx] != C_BLK:
                                canvas[y][tx*8 + lx] = fg_keep
    return canvas

c_ready = bake_slugger_pose(SLUG_READY)
c_swing = bake_slugger_pose(SLUG_SWING)

# Add Upper Half (Rows 12..15 = 4x4 = 16 tiles each) to Bank 1:
sr_top = add_pixel_region_tiles(B1_PGT, B1_PCT, c_ready, 0, 0, 4, 4, default_bg=C_GRN) # 72..87
ss_top = add_pixel_region_tiles(B1_PGT, B1_PCT, c_swing, 0, 0, 4, 4, default_bg=C_GRN) # 88..103
assert sr_top[0] == 72 and ss_top[0] == 88
assert len(B1_PGT)//8 == 104

while len(B1_PGT)//8 < 128:
    add_tile(B1_PGT, B1_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# BANK 2 (Rows 16..23):
#   0..15:  Solid Dirt, Double-Bordered HUD Frames, Strike-Zone Bottom Edge on Dirt
#   16..23: 32x16 3D Beveled Home Plate (4x2 = 8 tiles!)
#   24..39: Giant Slugger Lower Half (4x2 = 8 tiles x 2 poses = 16 tiles, Rows 16..17 cols 5..8!)
#   128..191: Lower-Left & Lower-Right Telemetry Slim-Font Boxes (Rows 20..22)!
# ============================================================================
B2_PGT, B2_PCT = [], []

add_tile(B2_PGT, B2_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)     # 0: Black HUD BG
add_tile(B2_PGT, B2_PCT, [0]*8, [(C_LYEL<<4)|C_DYEL]*8)   # 1: Clean Solid Warm Ochre Dirt

# 2..9: Double-Line Cyan/White Stadium HUD Frame (TL, T, TR, L, R, BL, B, BR)
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "........",".#######",".#......",".#.#####",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 2: TL
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "........","########","........","########","........","........","........","........"
]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 3: Top
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "........","#######.","......#.","#####.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_WHT<<4)|C_BLK]*2 + [(C_CYN<<4)|C_BLK]*6) # 4: TR
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#....",".#.#...."
]), [(C_CYN<<4)|C_BLK]*8)                        # 5: Left
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#.","....#.#."
]), [(C_CYN<<4)|C_BLK]*8)                        # 6: Right
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    ".#.#....",".#.#....",".#.#....",".#.#....",".#.#####",".#......",".#######","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 7: BL
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "........","........","........","........","########","........","########","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 8: Bot
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "....#.#.","....#.#.","....#.#.","....#.#.","#####.#.","......#.","#######.","........"
]), [(C_CYN<<4)|C_BLK]*6 + [(C_WHT<<4)|C_BLK]*2) # 9: BR

# 10..12: Strike-Zone Bottom Edge on Warm Ochre Dirt (Row 16, cols 13..18)
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "..#.....","..#.....","..#.....","..#.....","..##....","..######","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 10: SZ BL on Dirt
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "........","........","........","........","........","########","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 11: SZ Bot on Dirt
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    ".....#..",".....#..",".....#..",".....#..","....##..","######..","........","........"
]), [(C_WHT<<4)|C_DYEL]*8) # 12: SZ BR on Dirt

# 13..15: Crisp Perspective Chalk Lines on Home Dirt (Left/Right batter box floor guides!)
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "....##..","....##..","...##...","...##...","..##....","..##....",".##.....",".##....."
]), [(C_WHT<<4)|C_DYEL]*8) # 13: Left Chalk
add_tile(B2_PGT, B2_PCT, rows_to_bits([
    "..##....","..##....","...##...","...##...","....##..","....##..",".....##.",".....##."
]), [(C_WHT<<4)|C_DYEL]*8) # 14: Right Chalk
add_tile(B2_PGT, B2_PCT, [0]*8, [(C_LYEL<<4)|C_DYEL]*8) # 15: pad
assert len(B2_PGT)//8 == 16

# 16..23: LARGE 32x16 3D BEVELED HOME PLATE (4x2 = 8 tiles, Rows 19..20, cols 14..17!)
hp = [[C_DYEL]*32 for _ in range(16)]
for y in range(2, 14):
    hw = 13 if y <= 7 else max(0, 13 - (y - 7) * 2.1)
    xl = int(round(15.5 - hw))
    xr = int(round(15.5 + hw))
    for x in range(xl, xr + 1):
        hp[y][x] = C_WHT
for x in range(12, 20):
    hp[14][x] = C_BLK  # Crisp 3D bottom drop bevel!
hp_ids = add_pixel_region_tiles(B2_PGT, B2_PCT, hp, 0, 0, 4, 2, default_bg=C_DYEL)
assert hp_ids[0] == 16 and len(hp_ids) == 8

# 24..39: Giant Slugger Lower Half (Rows 16..17 = 4x2 = 8 tiles x 2 poses!)
sr_bot = add_pixel_region_tiles(B2_PGT, B2_PCT, c_ready, 0, 4, 4, 2, default_bg=C_DYEL) # 24..31
ss_bot = add_pixel_region_tiles(B2_PGT, B2_PCT, c_swing, 0, 4, 4, 2, default_bg=C_DYEL) # 32..39
assert sr_bot[0] == 24 and ss_bot[0] == 32

while len(B2_PGT)//8 < 128:
    add_tile(B2_PGT, B2_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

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

# 1) Far Mound 16x24 Layered Pitcher (3 poses x 3 layers = 9 patterns! Fits cleanly inside 16x16+16x8 = 2 vertical sprites?
#    Actually 16x16 Top + 16x16 Bot (compact 24px tall) -> 3 poses x 2 halves x 3 layers = 18 patterns, 0..68!)
#    Wait: reuse our crisp 2-head-tall 16x32 Pitcher scaled slightly trimmer (24px tall inside 16x32 -> Top 16px + Bot 8px)!
PIT_POSES = [
    # Pose 0: Set
    [
        "................",
        ".....######.....",
        "....#TTTTTT#....",
        "....########....",
        "....#WWWWWW#....",
        "....#W#WW#W#....",
        ".....#WWWW#.....",
        ".....######.....",
        "...##TTWWTT##...",
        "..#TTWWWWWWTT#..",
        "..#TW######WT#..",
        "...##W####W##...",
        "....#WWWWWW#....",
        "....########....",
        "....#WWWWWW#....",
        "....#WW##WW#....",
        "....#WW##WW#....",
        "....#TT##TT#....",
        "....#TT##TT#....",
        "...####..####...",
        "...####..####...",
        "................","................","................",
        "................","................","................","................",
        "................","................","................","................",
    ],
    # Pose 1: High Leg-Kick Windup
    [
        "................",
        ".....######.....",
        "....#TTTTTT#....",
        "....########....",
        "....#WWWWWW#....",
        "....#W#WW#W#....",
        ".....#WWWW#.....",
        "...##########...",
        "..#TTWWWWWWTT#..",
        "...##WWWWWW##...",
        "....#WWWWWW#....",
        "....#WWWWWW#....",
        "....########....",
        "....#WWWW####...",
        "....#WW##WWW#...",
        "....#WW#.#TT#...",
        "....#WW#.###....",
        "....#TT#........",
        "....#TT#........",
        "...####.........",
        "...####.........",
        "................","................","................",
        "................","................","................","................",
        "................","................","................","................",
    ],
    # Pose 2: Explosive Pitch Release
    [
        "................",
        "................",
        ".....######.....",
        "....#TTTTTT#....",
        "....########....",
        "....#WWWWWW#....",
        "....#W#WW#W#....",
        ".....#WWWW#.....",
        "..###WWWWWW###..",
        ".#TTTWWWWWWTTT#.",
        "..##.#WWWW#.##..",
        ".....#WWWW#.....",
        "....#WWWWWW#....",
        "....########....",
        "...#WWW##WWW#...",
        "..#WWW#..#WWW#..",
        "..#WW#....#WW#..",
        "..#TT#....#TT#..",
        ".####......####.",
        ".####......####.",
        "................","................","................","................",
        "................","................","................","................",
        "................","................","................","................",
    ],
]
for pg in PIT_POSES:
    for ch in ('#', 'W', 'T'):
        emit_16x16(pg[:16], {ch})
    for ch in ('#', 'W', 'T'):
        emit_16x16(pg[16:], {ch})
# Pitcher patterns: Pose 0 = 0..20, Pose 1 = 24..44, Pose 2 = 48..68 (exact same stride 24!)

# 2) 5-STAGE 3D ZOOMING BASEBALL (patterns 72, 76, 80, 84, 88, 92!)
SPR_Z0 = emit_16x16(["................"]*7 + [".......##.......",".......##......."] + ["................"]*7, {'#'}) # 72: 2x2 Far
SPR_Z1 = emit_16x16(["................"]*6 + [".......##.......","......####......","......####......",".......##......."] + ["................"]*6, {'#'}) # 76: 4x4 Mid
SPR_Z2 = emit_16x16(["................"]*5 + ["......####......",".....######.....",".....######.....",".....######.....",".....######.....","......####......"] + ["................"]*5, {'#'}) # 80: 6x6 Approach
SPR_Z3 = emit_16x16(["................"]*4 + [".....######.....","....########....","....########....","....########....","....########....","....########....","....########....",".....######....."] + ["................"]*4, {'#'}) # 84: 8x8 Near
# 88 & 92: HUGE 10x10 SEAMED IMPACT BASEBALL (White Sphere + Red Curved Stitching 2-Layer Sprite!!)
SPR_Z4_WHT = emit_16x16([
    "................","................","................",
    ".....######.....",
    "....########....",
    "...##########...",
    "...##########...",
    "...##########...",
    "...##########...",
    "...##########...",
    "...##########...",
    "....########....",
    ".....######.....",
    "................","................","................",
], {'#'}) # 88: 10x10 White Sphere
SPR_Z4_RED = emit_16x16([
    "................","................","................",
    "................",
    ".....#....#.....",
    "....#......#....",
    ".....#....#.....",
    ".....#....#.....",
    ".....#....#.....",
    ".....#....#.....",
    "....#......#....",
    ".....#....#.....",
    "................",
    "................","................","................",
], {'#'}) # 92: 10x10 Red Baseball Seams!

# 3) 2D SWEET-SPOT MEET RETICLE (pattern 96: Crisp Cyan Corner Brackets + Center Crosshair!)
SPR_MEET = emit_16x16([
    "#####......#####",
    "#..............#",
    "#..............#",
    "#..............#",
    "#..............#",
    "................",
    ".......##.......",
    "......#..#......",
    "......#..#......",
    ".......##.......",
    "................",
    "#..............#",
    "#..............#",
    "#..............#",
    "#..............#",
    "#####......#####",
], {'#'}) # 96

# 4) BAT-CRACK IMPACT STARBURST (pattern 100) + STADIUM FIREWORKS A & B (patterns 104, 108) + SHADOW (112)
SPR_CRACK = emit_16x16([
    ".......##.......",
    "..#....##....#..",
    "...#...##...#...",
    "....#.####.#....",
    ".....######.....",
    "....########....",
    "###.########.###",
    "###.########.###",
    "....########....",
    ".....######.....",
    "....#.####.#....",
    "...#...##...#...",
    "..#....##....#..",
    ".......##.......",
    "................",
    "................",
], {'#'}) # 100

SPR_FW_A = emit_16x16([
    "................",
    "................",
    ".......##.......",
    "....#..##..#....",
    ".....#.##.#.....",
    "......####......",
    "..####.##.####..",
    "......####......",
    ".....#.##.#.....",
    "....#..##..#....",
    ".......##.......",
    "................","................","................","................","................",
], {'#'}) # 104

SPR_FW_B = emit_16x16([
    ".......##.......",
    "..#..........#..",
    "...#...##...#...",
    ".......##.......",
    ".....#....#.....",
    ".#.............#",
    "##..#......#..##",
    "................",
    "##..#......#..##",
    ".#.............#",
    ".....#....#.....",
    ".......##.......",
    "...#...##...#...",
    "..#..........#..",
    ".......##.......",
    "................",
], {'#'}) # 108

SPR_SHADOW = emit_16x16(["................"]*6 + [".....######.....","....########....",".....######....."] + ["................"]*7, {'#'}) # 112

# Extended White Bat Flash Swoosh during Contact (pattern 116 — overlays right across strike zone when swinging!)
SPR_BAT_SWOOSH = emit_16x16([
    "...........#####",
    "........###.....",
    "#####..########.",
    "################",
    "################",
    "#####..########.",
    "......####......",
    "................","................","................","................","................",
    "................","................","................","................",
], {'#'}) # 116

print(f"HR Derby SGT: Z0..Z4={SPR_Z0},{SPR_Z1},{SPR_Z2},{SPR_Z3},{SPR_Z4_WHT}/{SPR_Z4_RED}, MEET={SPR_MEET}, CRACK={SPR_CRACK}, FW={SPR_FW_A}/{SPR_FW_B}, SH={SPR_SHADOW}, BAT={SPR_BAT_SWOOSH}")
assert len(SGT) <= 2048
while len(SGT) < 1280: SGT.append(0)

with open(os.path.join(OUT_DIR, "hrd_b0_pgt.bin"), "wb") as f: f.write(bytes(B0_PGT))
with open(os.path.join(OUT_DIR, "hrd_b0_pct.bin"), "wb") as f: f.write(bytes(B0_PCT))
with open(os.path.join(OUT_DIR, "hrd_b1_pgt.bin"), "wb") as f: f.write(bytes(B1_PGT))
with open(os.path.join(OUT_DIR, "hrd_b1_pct.bin"), "wb") as f: f.write(bytes(B1_PCT))
with open(os.path.join(OUT_DIR, "hrd_b2_pgt.bin"), "wb") as f: f.write(bytes(B2_PGT))
with open(os.path.join(OUT_DIR, "hrd_b2_pct.bin"), "wb") as f: f.write(bytes(B2_PCT))
with open(os.path.join(OUT_DIR, "hrd_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print("Generated PJ06 #10-1A HOME RUN DERBY assets cleanly!")
