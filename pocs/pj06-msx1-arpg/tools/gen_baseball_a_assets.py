#!/usr/bin/env python3
"""
Generate PJ06 #10-1A BASEBALL (Option A — Famista-Style 2-Screen Seamless Switch!)
MSX1 SCREEN 2 (256x192, Zero TMS9918A Color Clash, 96% Playfield / Zero Permanent Message Box!)

Two Distinct Tile Sets (swapped cleanly into VRAM when CRACK! transitions Bat <-> Field):
  1) BAT VIEW SET (128 tiles: 0..127 -> 1024B PGT + 1024B PCT):
       0..15:   Chrome, 2-Tone Infield Grass, Warm Mound/Home Dirt, Chalk Box Lines, Large 3x2 Home Plate,
                Pitching Rubber, Mini Diamond Base Indicators (Empty/Occupied), BSO Lamp Dots (Off/B/S/O)
       16..27:  LARGE 24x32 PITCHER Pose 0 (Ready / Set — 3x4 = 12 tiles, ZERO sprites used!)
       28..39:  LARGE 24x32 PITCHER Pose 1 (Windup High Leg-Kick — 3x4 = 12 tiles!)
       40..51:  LARGE 24x32 PITCHER Pose 2 (Delivery Follow-Through — 3x4 = 12 tiles!)
       52..57:  LARGE 16x24 CATCHER Crouched behind Home Plate (2x3 = 6 tiles, ZERO sprites used!)
       58..63:  Stadium Backstop / Chalk Foul Lines / Mini Diamond Lines
       64..127: Padding (cleanly leaves Bank 0 224..255 Top Bar & Bank 2 192..223 Call Popup FREE!)
  2) FIELD VIEW SET (48 tiles: 0..47 -> 384B PGT + 384B PCT):
       Full 184px (Rows 1..23) Overhead Stadium: Crowd, 320/400/320FT Wall, Warning Track, 2-Tone Mowed Grass,
       Symmetric Dirt Infield, 45-deg Foul Lines, 1B/2B/3B Empty & Occupied Runner Bags, Mound, Home Plate!
  3) SPRITES (SGT, 8x8 patterns 0..15):
       Large 16x24 Batter (2x3 = 6 sprites max, strictly 2 sprites per scanline -> ZERO flicker!):
         0..5:   Batter Ready Stance (Helmet/Head, Torso+Jersey, Pants/Cleats, Bat Cocked)
         6..11:  Batter Full Swing Stance!
         12..13: Extended 16px Long Wooden Bat (Left + Right halves during swing!)
         14:     Glossy Baseball (6x6 crisp ball!)
         15:     Ball Ground Shadow + Overhead Fielder Sprite (16)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "baseball_a_assets")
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
            if ch == '#':
                v |= (1 << (7 - i))
        out.append(v)
    return out

def add_tile(pgt, pct, b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    pgt.extend(b8)
    pct.extend(c8)
    return (len(pgt) // 8) - 1

def slice_art(pgt, pct, grid, col_grid_cols, w_tiles, h_tiles):
    """Slice a (w_tiles*8) x (h_tiles*8) ASCII grid with per-(tile_x, y) color bytes into row-major tiles."""
    assert len(grid) == h_tiles * 8
    for ty in range(h_tiles):
        for tx in range(w_tiles):
            sub_rows = [grid[ty*8 + y][tx*8 : tx*8 + 8] for y in range(8)]
            sub_cols = [col_grid_cols[tx][ty*8 + y] for y in range(8)]
            add_tile(pgt, pct, rows_to_bits(sub_rows), sub_cols)

# ============================================================================
# 1. BAT VIEW TILE SET (128 tiles: 0..127)
# ============================================================================
BPGT, BPCT = [], []

# 0..15: Terrain, Chalk, Mound, Large Home Plate (3x2 = 24x16!), Mini Diamond & BSO
add_tile(BPGT, BPCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Solid Black (Scoreboard box bg)
add_tile(BPGT, BPCT, [0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)           # 1: Thin Gold Divider
add_tile(BPGT, BPCT, [0,0x10,0,0,0,0x40,0,0], [(C_LGRN<<4)|C_GRN]*8)        # 2: Light Mowed Grass
add_tile(BPGT, BPCT, [0,0x20,0,0,0,0x04,0,0], [(C_GRN<<4)|C_DGRN]*8)        # 3: Dark Mowed Grass
add_tile(BPGT, BPCT, [0,0x44,0,0x10,0,0x02,0,0x20], [(C_DRED<<4)|C_DYEL]*8) # 4: Warm Dirt (Mound & Home Circle)
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","........",".######.",".######.","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 5: Pitcher's Rubber (on dirt)

# 6..9: Crisp White Batter's Box Chalk Lines (Vertical L, Vertical R, Horizontal Top/Bot, Corner)
add_tile(BPGT, BPCT, rows_to_bits([
    "..##....","..##....","..##....","..##....","..##....","..##....","..##....","..##...."
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 6: Chalk Vert Left
add_tile(BPGT, BPCT, rows_to_bits([
    "....##..","....##..","....##..","....##..","....##..","....##..","....##..","....##.."
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 7: Chalk Vert Right
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","........","########","########","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 8: Chalk Horiz
add_tile(BPGT, BPCT, rows_to_bits([
    "########","########","..##....","..##....","..##....","..##....","..##....","..##...."
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 9: Chalk Top-Left Corner

# 10..15: LARGE 24x16 HOME PLATE PENTAGON (3 tiles wide x 2 tiles tall!)
HP_GRID = [
    "........................",
    "..####################..",
    "..####################..",
    "..####################..",
    "..####################..",
    "..####################..",
    "..####################..",
    "..####################..",
    "...##################...",
    "....################....",
    ".....##############.....",
    "......############......",
    ".......##########.......",
    "........########........",
    ".........######.........",
    "...........##...........",
]
HP_COLS = [[(C_WHT<<4)|C_DYEL]*16 for _ in range(3)]
slice_art(BPGT, BPCT, HP_GRID, HP_COLS, 3, 2) # tiles 10..15!
assert len(BPGT) // 8 == 16

# 16..51: LARGE 24x32 PITCHER (3 poses x 12 tiles = 36 tiles! ZERO sprites!)
# Uses crisp Red-and-White Classic Pro Uniform on Warm Dirt (C_DYEL) / Grass!
# Wait: Pitcher stands on Dirt Mound (Rows 2..5 -> C_DYEL bg)!
def make_pitcher_pose(pose):
    if pose == 0:
        # Pose 0: Set / Ready (glove & ball tucked at chest, eyes locked on home plate!)
        grid = [
            "........................",
            ".........######.........",  # Cap crown
            "........########........",  # Cap visor
            "........########........",  # Face
            ".........######.........",  # Jaw
            ".......##########.......",  # Shoulders
            "......############......",  # Jersey upper
            "......##.######.##......",  # Arms tucked
            "......##.######.##......",  # Glove at chest
            "......############......",  # Torso
            ".......##########.......",  # Waist
            "........########........",  # Belt
            ".......##########.......",  # Hips
            ".......####..####.......",  # Pants upper
            ".......####..####.......",
            ".......####..####.......",
            ".......###....###.......",  # Knees
            ".......###....###.......",  # Stirrup socks
            ".......###....###.......",
            ".......###....###.......",
            "......####....####......",  # Cleats
            ".....#####....#####.....",
            ".....#####....#####.....",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
        ]
    elif pose == 1:
        # Pose 1: Dynamic High Leg-Kick Windup!
        grid = [
            "........................",
            "........######..........",
            ".......########.........",
            ".......########.........",
            "........######..........",
            "......##########........",
            ".....############.......",
            "....###.######.###......",
            "...###..######..###.....",  # Arms raised in windup!
            "......##########........",
            ".......########.........",
            ".......########.........",
            "......###########.......",
            "......####..######......",  # High right leg kick!
            "......####...######.....",
            "......####....####......",
            "......###...............",
            "......###...............",
            "......###...............",
            "......###...............",
            ".....####...............",
            "....#####...............",
            "....#####...............",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
        ]
    else:
        # Pose 2: Explosive Pitch Release / Follow-Through!
        grid = [
            "........................",
            "........................",
            ".........######.........",
            "........########........",
            "........########........",
            ".........######.........",
            "......############......",
            "....################....",  # Throwing arm whipped forward!
            "...###.##########.###...",
            "..###...########...###..",
            "........########........",
            ".......##########.......",
            "......############......",
            ".....#####....#####.....",  # Wide stride!
            "....#####......#####....",
            "....####........####....",
            "...####..........####...",
            "...###............###...",
            "...###............###...",
            "...###............###...",
            "..####............####..",
            "..####............####..",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
        ]
    # 24px wide (3 tiles) x 24px tall (3 tiles = 9 tiles per pose! Even cleaner & tighter than 32!)
    grid24 = grid[:24]
    # Rich multi-band uniform colors on Warm Dirt (C_DYEL):
    # y=0..2 Red Cap, y=3..4 Light Red Skin, y=5..10 Crisp White Jersey w/ Red Sleeves (left/right tiles!),
    # y=11 Black Belt, y=12..16 White Pants, y=17..19 Red Stirrups, y=20..22 Black Cleats!
    c_mid = (
        [(C_RED<<4)|C_DYEL]*3 +
        [(C_LRED<<4)|C_DYEL]*2 +
        [(C_WHT<<4)|C_DYEL]*6 +
        [(C_BLK<<4)|C_DYEL]*1 +
        [(C_WHT<<4)|C_DYEL]*5 +
        [(C_RED<<4)|C_DYEL]*3 +
        [(C_BLK<<4)|C_DYEL]*4
    )
    c_side = (
        [(C_RED<<4)|C_DYEL]*3 +
        [(C_LRED<<4)|C_DYEL]*2 +
        [(C_RED<<4)|C_DYEL]*6 +   # Red raglan sleeves & dark brown glove!
        [(C_BLK<<4)|C_DYEL]*1 +
        [(C_WHT<<4)|C_DYEL]*5 +
        [(C_RED<<4)|C_DYEL]*3 +
        [(C_BLK<<4)|C_DYEL]*4
    )
    slice_art(BPGT, BPCT, grid24, [c_side, c_mid, c_side], 3, 3) # 9 tiles per pose!

for pose in range(3):
    make_pitcher_pose(pose) # tiles 16..24 (P0), 25..33 (P1), 34..42 (P2)!
assert len(BPGT) // 8 == 43

# 43..48: LARGE 16x24 CATCHER Crouched behind Home Plate (2x3 = 6 tiles, ZERO sprites!)
CAT_GRID = [
    "................",
    "....########....",  # Catcher mask/helmet
    "...##########...",
    "...##.####.##...",  # Mask bars
    "....########....",
    "..############..",  # Chest protector
    ".##############.",
    ".##.########.##.",  # Mitt raised on left!
    "###.########.###",
    "###.########.###",
    ".##.########.##.",
    "..############..",
    "..#####..#####..",  # Shin guards crouched!
    ".######..######.",
    ".#####....#####.",
    ".#####....#####.",
    ".#####....#####.",
    ".####......####.",
    "#####......#####",
    "#####......#####",
    "................",
    "................",
    "................",
    "................",
]
cat_c = (
    [(C_RED<<4)|C_DYEL]*5 +
    [(C_DBL<<4)|C_DYEL]*7 +  # Blue chest protector
    [(C_RED<<4)|C_DYEL]*6 +  # Red shin guards
    [(C_BLK<<4)|C_DYEL]*6    # Black cleats
)
slice_art(BPGT, BPCT, CAT_GRID, [cat_c, cat_c], 2, 3) # tiles 43..48!
assert len(BPGT) // 8 == 49

# 49..58: Chalk Corners, Foul Lines on Grass/Dirt, Mini Scoreboard Widgets (BSO Lamps & Mini Bases!)
add_tile(BPGT, BPCT, rows_to_bits([
    "########","########","....##..","....##..","....##..","....##..","....##..","....##.."
]), [(C_WHT<<4)|C_DYEL]*8) # 49: Chalk Top-Right Corner
add_tile(BPGT, BPCT, rows_to_bits([
    "..##....","..##....","..##....","..##....","..##....","..##....","########","########"
]), [(C_WHT<<4)|C_DYEL]*8) # 50: Chalk Bot-Left Corner
add_tile(BPGT, BPCT, rows_to_bits([
    "....##..","....##..","....##..","....##..","....##..","....##..","########","########"
]), [(C_WHT<<4)|C_DYEL]*8) # 51: Chalk Bot-Right Corner

# 52..53: 45-deg Chalk Foul Lines on Grass
add_tile(BPGT, BPCT, rows_to_bits([
    "##......",".##.....","..##....","...##...","....##..",".....##.","......##",".......#"
]), [(C_WHT<<4)|C_GRN]*8) # 52: Left Foul '\'
add_tile(BPGT, BPCT, rows_to_bits([
    "......##",".....##.","....##..","...##...","..##....",".##.....","##......","#......."
]), [(C_WHT<<4)|C_GRN]*8) # 53: Right Foul '/'

# 54..57: Mini Diamond Base & BSO Lamps for Corner Scoreboard Overlay (on Black!)
add_tile(BPGT, BPCT, rows_to_bits([
    "........","...##...","..#..#..",".#....#.",".#....#.","..#..#..","...##...","........"
]), [(C_GRY<<4)|C_BLK]*8)  # 54: Empty Mini Base Diamond
add_tile(BPGT, BPCT, rows_to_bits([
    "........","...##...","..####..",".######.",".######.","..####..","...##...","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 55: Occupied Mini Base Diamond (Bright Gold!)
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_LGRN<<4)|C_BLK]*8) # 56: Green Ball Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 57: Yellow Strike Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_RED<<4)|C_BLK]*8)  # 58: Red Out Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
]), [(C_GRY<<4)|C_BLK]*8)  # 59: Unlit Lamp Ring

# 60..62: Compact Scoreboard Labels 'B', 'S', 'O' on Black
add_tile(BPGT, BPCT, rows_to_bits([
    "........",".#####..",".#....#.",".#####..",".#....#.",".#####..","........","........"
]), [(C_LGRN<<4)|C_BLK]*8) # 60: 'B'
add_tile(BPGT, BPCT, rows_to_bits([
    "........",".#####..",".#......",".#####..",".....#..",".#####..","........","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 61: 'S'
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
]), [(C_RED<<4)|C_BLK]*8)  # 62: 'O'

# 63: Subtle Strike-Zone Dotted Corner Guide on Dirt (helps read inside/outside corners!)
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","...##...","...##...","........","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8)

assert len(BPGT) // 8 == 64
while len(BPGT) // 8 < 128:
    add_tile(BPGT, BPCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# 2. FULL-SCREEN 184px FIELD VIEW TILE SET (48 tiles: 0..47)
#    Reuses the exact proven stadium tiles from #10-1!
# ============================================================================
FPGT = list(open(os.path.join(BASE_DIR, "build", "baseball_assets", "bb_pgt.bin"), "rb").read())
FPCT = list(open(os.path.join(BASE_DIR, "build", "baseball_assets", "bb_pct.bin"), "rb").read())
assert len(FPGT) == 48 * 8 and len(FPCT) == 48 * 8

# ============================================================================
# 3. SPRITES (SGT — 24 patterns: Large 16x24 Batter Ready/Swing + 16px Bat + Ball + Fielder!)
# ============================================================================
SGT = []
def add_spr_16x24(grid):
    assert len(grid) == 24
    for by in (0, 8, 16):
        for bx in (0, 8):
            SGT.extend(rows_to_bits([grid[by + y][bx : bx + 8] for y in range(8)]))

# Patterns 0..5: Large 16x24 Batter READY Stance (bat cocked high behind shoulder!)
add_spr_16x24([
    "###...#####.....",  # Bat tip + Helmet!
    ".###.#######....",
    "..##.#######....",
    "...#.######.....",
    "....########....",  # Shoulders
    "...##########...",
    "...##########...",
    "....#########...",
    "....########....",  # Torso
    "....########....",
    "....########....",
    "....########....",  # Belt/Hips
    "....###..###....",  # Legs!
    "....###..###....",
    "...####..####...",
    "...###....###...",
    "...###....###...",
    "...###....###...",
    "..####....####..",  # Cleats!
    "..####....####..",
    "................",
    "................",
    "................",
    "................",
])

# Patterns 6..11: Large 16x24 Batter FULL SWING Follow-Through!
add_spr_16x24([
    "......#####.....",  # Helmet leaning into swing!
    ".....#######....",
    ".....#######....",
    "......#####.....",
    "....#########...",  # Shoulders rotated!
    "...###########..",
    "...#############",  # Arms fully extended right toward plate!
    "...#############",
    "....#########...",
    "....########....",
    "....########....",
    "....########....",
    "...####..####...",  # Pivoted batting stance!
    "...###....###...",
    "..####....####..",
    "..###......###..",
    "..###......###..",
    "..###......###..",
    ".####......####.",
    ".####......####.",
    "................",
    "................",
    "................",
    "................",
])

# Pattern 12: Extended Long Bat (Left 8px — thick barrel!)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "########",
    "########",
]))
# Pattern 13: Extended Long Bat (Right 8px — sweet-spot barrel!)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "........",
    "........",
    ".#######",
    "########",
    ".#######",
]))
# Pattern 14: Glossy Baseball (6x6 large closeup sphere!)
SGT.extend(rows_to_bits([
    "........",
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
    "........",
]))
# Pattern 15: Ball Ground Shadow (dark oval)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "........",
    "..####..",
    ".######.",
    "..####..",
    "........",
    "........",
]))
# Pattern 16: Overhead Fielder (for Full-Screen Field View!)
SGT.extend(rows_to_bits([
    "..####..",
    "..####..",
    ".######.",
    "#.####.#",
    "..####..",
    "..#..#..",
    ".##..##.",
    "........",
]))
# Pattern 17: Small 4x4 Ball (for Overhead Field View!)
SGT.extend(rows_to_bits([
    "........",
    "........",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "........",
    "........",
]))

while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "bba_bat_pgt.bin"), "wb") as f: f.write(bytes(BPGT))
with open(os.path.join(OUT_DIR, "bba_bat_pct.bin"), "wb") as f: f.write(bytes(BPCT))
with open(os.path.join(OUT_DIR, "bba_fld_pgt.bin"), "wb") as f: f.write(bytes(FPGT))
with open(os.path.join(OUT_DIR, "bba_fld_pct.bin"), "wb") as f: f.write(bytes(FPCT))
with open(os.path.join(OUT_DIR, "bba_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Baseball Option A assets: BAT={len(BPGT)//8}t, FLD={len(FPGT)//8}t, SGT={len(SGT)}B")
