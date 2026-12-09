#!/usr/bin/env python3
"""
Generate PJ06 #10-1B BASEBALL (Option B — Catcher-Behind 3D Perspective + 4-Scale Zooming Ball + 2D Meet!)
MSX1 SCREEN 2 (256x192, Zero TMS9918A Color Clash, 96% Playfield / Zero Permanent Message Box!)

Two Seamless Screens:
  1) CATCHER-BEHIND 3D PERSPECTIVE BAT/PITCH VIEW (96 tiles: 0..95 -> 768B PGT + 768B PCT):
       - Deep Night-Game Sky (Dark Blue) + Glowing Stadium Floodlight Towers + Upper Stadium Stands
       - Green Outfield Wall + Center Batter's Eye + 1-Point Perspective Mowed Grass & Dirt Mound!
       - Far Mound Pitcher (16x24 BG 3-Pose Animation: Set -> Leg-Kick -> Release, ZERO sprites!)
       - Huge Foreground Batter Silhouette/Uniform on Left (24x48 = 3x6 = 18 tiles BG, swings dynamically!)
       - Clean 4x4 (32x32px) Transparent Dotted 3D Strike Zone hovering over Home Plate!
       - Right-Side Compact Stadium Scoreboard Panel (BSO Lamps + Mini Runner Diamond!)
       - Sprites: 4-Stage Zooming Baseball (2x2 -> 4x4 -> 6x6 -> 8x8 Seamed Ball!),
         2D Movable Meet Reticle (16x16 4-corner bracket cursor movable UP/DOWN/LEFT/RIGHT across the 2D zone!)
  2) FULL-SCREEN 184px OVERHEAD FIELD VIEW (reuses proven 48-tile stadium set on CRACK!)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "baseball_b_assets")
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
    assert len(grid) == h_tiles * 8
    for ty in range(h_tiles):
        for tx in range(w_tiles):
            sub_rows = [grid[ty*8 + y][tx*8 : tx*8 + 8] for y in range(8)]
            sub_cols = [col_grid_cols[tx][ty*8 + y] for y in range(8)]
            add_tile(pgt, pct, rows_to_bits(sub_rows), sub_cols)

BPGT, BPCT = [], []

# === 0..19: NIGHT SKY, STADIUM FLOODLIGHTS, STANDS, OUTFIELD WALL, 3D PERSPECTIVE FIELD ===
add_tile(BPGT, BPCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Solid Black (Scoreboard bg)
add_tile(BPGT, BPCT, [0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)           # 1: Gold Rail
add_tile(BPGT, BPCT, [0,0x08,0,0,0,0,0x40,0], [(C_LBL<<4)|C_DBL]*8)         # 2: Night Stadium Sky (starry deep blue)
add_tile(BPGT, BPCT, rows_to_bits([
    "########","#.#.#.#.","#.#.#.#.","########","...##...","...##...","...##...","...##..."
]), [(C_WHT<<4)|C_LYEL]*4 + [(C_GRY<<4)|C_DBL]*4)                           # 3: Glowing Stadium Floodlight Bank!
add_tile(BPGT, BPCT, rows_to_bits([
    ".##..##.",".##..##.","########","........","..##..##","..##..##","########","........"
]), [
    (C_LYEL<<4)|C_BLK, (C_LRED<<4)|C_BLK, (C_DBL<<4)|C_BLK, (C_BLK<<4)|C_BLK,
    (C_CYN<<4)|C_BLK,  (C_WHT<<4)|C_BLK,  (C_DRED<<4)|C_BLK,(C_BLK<<4)|C_BLK,
])                                                                          # 4: Stadium Crowd Bleachers
add_tile(BPGT, BPCT, rows_to_bits([
    "########","########","........","..#....#","..#....#","..#....#","........","########"
]), [
    (C_LYEL<<4)|C_BLK, (C_DYEL<<4)|C_BLK, (C_DGRN<<4)|C_DGRN,
    (C_GRN<<4)|C_DGRN, (C_GRN<<4)|C_DGRN, (C_GRN<<4)|C_DGRN,
    (C_DGRN<<4)|C_DGRN,(C_BLK<<4)|C_DGRN,
])                                                                          # 5: Outfield Green Fence
add_tile(BPGT, BPCT, [0]*8, [(C_DGRN<<4)|C_DGRN]*8)                         # 6: Dark Center Batter's Eye Wall
add_tile(BPGT, BPCT, [0,0x10,0,0,0,0x40,0,0], [(C_LGRN<<4)|C_GRN]*8)        # 7: Light Grass
add_tile(BPGT, BPCT, [0,0x20,0,0,0,0x04,0,0], [(C_GRN<<4)|C_DGRN]*8)        # 8: Dark Grass
add_tile(BPGT, BPCT, [0,0x44,0,0x10,0,0x02,0,0x20], [(C_DRED<<4)|C_DYEL]*8) # 9: Warm Dirt (Mound & Home Plate Area)
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","........",".######.",".######.","........","........","........"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 10: Pitching Rubber
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","########","########","########","########",".######.","..####.."
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 11: Wide Foreground Home Plate slice

# 12..15: 3D STRIKE ZONE FRAME TILES (Crisp White Corner/Edge Brackets on Grass & Dirt!)
add_tile(BPGT, BPCT, rows_to_bits([
    "########","#.......","#.......","#.......","#.......","#.......","#.......","#......."
]), [(C_WHT<<4)|C_GRN]*8)                                                   # 12: SZ Top-Left on Grass
add_tile(BPGT, BPCT, rows_to_bits([
    "########",".......#",".......#",".......#",".......#",".......#",".......#",".......#"
]), [(C_WHT<<4)|C_GRN]*8)                                                   # 13: SZ Top-Right on Grass
add_tile(BPGT, BPCT, rows_to_bits([
    "########","........","........","........","........","........","........","........"
]), [(C_WHT<<4)|C_GRN]*8)                                                   # 14: SZ Top Edge on Grass
add_tile(BPGT, BPCT, rows_to_bits([
    "#.......","#.......","#.......","#.......","#.......","#.......","#.......","########"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 15: SZ Bot-Left on Dirt
add_tile(BPGT, BPCT, rows_to_bits([
    ".......#",".......#",".......#",".......#",".......#",".......#",".......#","########"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 16: SZ Bot-Right on Dirt
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","........","........","........","........","........","########"
]), [(C_WHT<<4)|C_DYEL]*8)                                                  # 17: SZ Bot Edge on Dirt
add_tile(BPGT, BPCT, rows_to_bits([
    "#.......","#.......","#.......","#.......","#.......","#.......","#.......","#......."
]), [(C_WHT<<4)|C_GRN]*8)                                                   # 18: SZ Left Edge on Grass
add_tile(BPGT, BPCT, rows_to_bits([
    ".......#",".......#",".......#",".......#",".......#",".......#",".......#",".......#"
]), [(C_WHT<<4)|C_GRN]*8)                                                   # 19: SZ Right Edge on Grass

assert len(BPGT) // 8 == 20

# === 20..37: FAR MOUND PITCHER (16x24 = 2x3 = 6 tiles x 3 poses = 18 tiles!) ===
def make_far_pitcher(pose):
    if pose == 0:
        grid = [
            "......####......",
            ".....######.....",
            ".....######.....",
            "......####......",
            "....########....",
            "...##########...",
            "...##.####.##...",
            "...##########...",
            "....########....",
            ".....######.....",
            "....########....",
            "....###..###....",
            "....###..###....",
            "....###..###....",
            "....##....##....",
            "....##....##....",
            "...###....###...",
            "...###....###...",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
        ]
    elif pose == 1:
        grid = [
            ".....####.......",
            "....######......",
            "....######......",
            ".....####.......",
            "...########.....",
            "..##########....",
            ".###.####.###...",
            "....########....",
            ".....######.....",
            "....#########...",
            "....###..#####..",  # High leg kick!
            "....###...####..",
            "....###.........",
            "....##..........",
            "....##..........",
            "...###..........",
            "...###..........",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
        ]
    else:
        grid = [
            "................",
            "......####......",
            ".....######.....",
            ".....######.....",
            "......####......",
            "...##########...",
            ".##############.",  # Arm whipped!
            "..##.######.##..",
            ".....######.....",
            "....########....",
            "...####..####...",
            "..####....####..",
            "..###......###..",
            "..##........##..",
            ".###........###.",
            ".###........###.",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
        ]
    # Top 8px sits against Dark Green Batter's Eye (C_DGRN), Middle 8px on Grass (C_GRN), Bottom 8px on Dirt Mound (C_DYEL)!
    cols = (
        [(C_RED<<4)|C_DGRN]*2 +
        [(C_LRED<<4)|C_DGRN]*2 +
        [(C_WHT<<4)|C_DGRN]*4 +
        [(C_WHT<<4)|C_GRN]*2 +
        [(C_BLK<<4)|C_GRN]*1 +
        [(C_WHT<<4)|C_GRN]*5 +
        [(C_RED<<4)|C_DYEL]*2 +
        [(C_BLK<<4)|C_DYEL]*6
    )
    slice_art(BPGT, BPCT, grid, [cols, cols], 2, 3)

for p in range(3):
    make_far_pitcher(p) # tiles 20..25, 26..31, 32..37!
assert len(BPGT) // 8 == 38

# === 38..73: FOREGROUND LARGE 24x48 BATTER (Seen from Behind-Left! 2 Poses x 18 tiles = 36 tiles!) ===
def make_fg_batter(swing):
    if not swing:
        # Ready Stance: Helmet, Wide Shoulders, Bat Cocked up-left, Athletic Stance!
        grid = [
            "####....................",  # Bat barrel high!
            ".####................... ",
            "..####...########.......",  # Helmet crown
            "...###..##########......",
            "....##..##########......",
            ".....#..##########......",
            ".........########.......",  # Neck
            "......##############....",  # Wide Pro Jersey Shoulders!
            ".....################...",
            "....##################..",
            "....###.##########.###..",
            "....###.##########.###..",
            ".....##.##########.##...",
            ".......############.....",  # Back of jersey (#7 style stripe!)
            ".......############.....",
            ".......############.....",
            ".......############.....",
            ".......############.....",
            ".......############.....",
            ".......############.....",
            "........##########......",  # Belt
            ".......############.....",  # Pants upper
            "......##############....",
            "......######..######....",
            "......######..######....",
            "......#####....#####....",
            "......#####....#####....",
            "......#####....#####....",
            "......####......####....",
            "......####......####....",
            "......####......####....",
            "......####......####....",
            ".....#####......#####...",  # Socks
            ".....#####......#####...",
            ".....#####......#####...",
            ".....#####......#####...",
            "....######......######..",  # Cleats!
            "....######......######..",
            "...#######......#######.",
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
        # EXPLOSIVE FOLLOW-THROUGH SWING!
        grid = [
            "........................",
            "........................",
            "........########........",
            ".......##########.......",
            ".......##########.......",
            ".......##########.......",
            "........########........",
            ".....###############....",
            "....##################..",
            "...#####################",  # Arms & Bat Whipped across Zone!
            "...#####################",
            "....###################.",
            "......############......",
            "......############......",
            "......############......",
            "......############......",
            "......############......",
            "......############......",
            "......############......",
            ".......##########.......",
            ".......##########.......",
            "......############......",
            ".....##############.....",
            ".....######..######.....",
            ".....#####....#####.....",
            "....#####......#####....",
            "....#####......#####....",
            "....####........####....",
            "....####........####....",
            "...####..........####...",
            "...####..........####...",
            "...####..........####...",
            "...####..........####...",
            "..#####..........#####..",
            "..#####..........#####..",
            "..#####..........#####..",
            "..#####..........#####..",
            ".######..........######.",
            ".######..........######.",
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
    grid = [r[:24] for r in grid]
    # Batter spans Rows 14..19 (Grass Rows 14..16 -> C_GRN, Dirt Rows 17..19 -> C_DYEL!)
    def mk_col(is_bat_col):
        c = []
        for y in range(48):
            bg = C_GRN if y < 24 else C_DYEL
            if y < 6:
                fg = C_LYEL if is_bat_col else C_DBL # Gold bat / Royal Blue Helmet!
            elif y < 20:
                fg = C_CYN if not is_bat_col else C_LBL # Bright Cyan Pro Jersey!
            elif y == 20:
                fg = C_BLK # Belt
            elif y < 32:
                fg = C_WHT # Crisp White Baseball Pants!
            elif y < 36:
                fg = C_DBL # Blue Socks
            else:
                fg = C_BLK # Black Cleats
            c.append((fg << 4) | bg)
        return c
    slice_art(BPGT, BPCT, grid, [mk_col(True), mk_col(False), mk_col(False)], 3, 6) # 18 tiles!

make_fg_batter(False) # tiles 38..55 (Ready)
make_fg_batter(True)  # tiles 56..73 (Swing!)
assert len(BPGT) // 8 == 74

# === 74..83: Compact Scoreboard Widgets (Mini Bases + B/S/O Lamps + Labels!) ===
add_tile(BPGT, BPCT, rows_to_bits([
    "........","...##...","..#..#..",".#....#.",".#....#.","..#..#..","...##...","........"
]), [(C_GRY<<4)|C_BLK]*8)  # 74: Empty Mini Base
add_tile(BPGT, BPCT, rows_to_bits([
    "........","...##...","..####..",".######.",".######.","..####..","...##...","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 75: Occupied Mini Base
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_LGRN<<4)|C_BLK]*8) # 76: Ball Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 77: Strike Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".######.",".######.",".######.","..####..","........","........"
]), [(C_RED<<4)|C_BLK]*8)  # 78: Out Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
]), [(C_GRY<<4)|C_BLK]*8)  # 79: Unlit Lamp
add_tile(BPGT, BPCT, rows_to_bits([
    "........",".#####..",".#....#.",".#####..",".#....#.",".#####..","........","........"
]), [(C_LGRN<<4)|C_BLK]*8) # 80: 'B'
add_tile(BPGT, BPCT, rows_to_bits([
    "........",".#####..",".#......",".#####..",".....#..",".#####..","........","........"
]), [(C_LYEL<<4)|C_BLK]*8) # 81: 'S'
add_tile(BPGT, BPCT, rows_to_bits([
    "........","..####..",".#....#.",".#....#.",".#....#.","..####..","........","........"
]), [(C_RED<<4)|C_BLK]*8)  # 82: 'O'
add_tile(BPGT, BPCT, rows_to_bits([
    "........","........","........","...##...","...##...","........","........","........"
]), [(C_GRY<<4)|C_GRN]*8)  # 83: Subtle center crosshair dot inside strike zone!

while len(BPGT) // 8 < 96:
    add_tile(BPGT, BPCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# === SPRITES (SGT): 4-STAGE ZOOMING BALL (0..3) + 2D MEET CURSOR (4..7) + SWING BAT + FIELDER! ===
SGT = []
# 0: Far Ball (2x2 px)
SGT.extend(rows_to_bits([
    "........","........","........","...##...","...##...","........","........","........"
]))
# 1: Mid-Far Ball (4x4 px)
SGT.extend(rows_to_bits([
    "........","........","..####..","..####..","..####..","..####..","........","........"
]))
# 2: Approaching Ball (6x6 px)
SGT.extend(rows_to_bits([
    "........","..####..",".######.",".######.",".######.",".######.","..####..","........"
]))
# 3: IMPACT CLOSEUP BALL (8x8 px with crisp baseball stitch notch!)
SGT.extend(rows_to_bits([
    "..####..",
    ".######.",
    "##.##.##",
    "###..###",
    "###..###",
    "##.##.##",
    ".######.",
    "..####..",
]))
# 4..7: 2D Meet Reticle (16x16 4-Corner Aim Cursor — Yellow/Cyan!)
SGT.extend(rows_to_bits(["####....","#.......","#.......","#.......","........","........","........","........"])) # 4: TL
SGT.extend(rows_to_bits(["....####",".......#",".......#",".......#","........","........","........","........"])) # 5: TR
SGT.extend(rows_to_bits(["........","........","........","........","#.......","#.......","#.......","####...."])) # 6: BL
SGT.extend(rows_to_bits(["........","........","........","........",".......#",".......#",".......#","....####"])) # 7: BR
# 8: Extended Swing Bat Blur across Strike Zone!
SGT.extend(rows_to_bits(["........","........","########","########","########","........","........","........"]))
# 9: Ball Ground Shadow
SGT.extend(rows_to_bits(["........","........","........","..####..",".######.","..####..","........","........"]))
# 10: Overhead Fielder (for Field View!)
SGT.extend(rows_to_bits(["..####..","..####..",".######.","#.####.#","..####..","..#..#..",".##..##.","........"]))

while len(SGT) < 256: SGT.append(0)

# Field view reuses the 48-tile stadium set
FPGT = list(open(os.path.join(BASE_DIR, "build", "baseball_assets", "bb_pgt.bin"), "rb").read())
FPCT = list(open(os.path.join(BASE_DIR, "build", "baseball_assets", "bb_pct.bin"), "rb").read())

with open(os.path.join(OUT_DIR, "bbb_bat_pgt.bin"), "wb") as f: f.write(bytes(BPGT))
with open(os.path.join(OUT_DIR, "bbb_bat_pct.bin"), "wb") as f: f.write(bytes(BPCT))
with open(os.path.join(OUT_DIR, "bbb_fld_pgt.bin"), "wb") as f: f.write(bytes(FPGT))
with open(os.path.join(OUT_DIR, "bbb_fld_pct.bin"), "wb") as f: f.write(bytes(FPCT))
with open(os.path.join(OUT_DIR, "bbb_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Baseball Option B assets: BAT={len(BPGT)//8}t, FLD={len(FPGT)//8}t, SGT={len(SGT)}B")
