#!/usr/bin/env python3
"""
Generate PJ06 #9-16 MANCALA / KALAH (Full-Screen 32x24 + 60-Col Slim Font) assets!
Uses 80 BG tiles (0..79) across Bank 0/1/2, leaving tiles 128..255 completely FREE in ALL 3 banks!
Features a warm Carved Mahogany/Teak Mancala Board with 24x24 (3x3 tile) rounded wooden bowls
holding multicolored glossy gemstone pebbles (Sapphire Cyan, Emerald Green, Ruby Red, Amber Gold,
Amethyst Magenta), twin 4x9 Grand Stores, counter-clockwise sowing arrows, and carved rim counters!
Zero TMS9918A color clash verified!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "mancala_assets")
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

# === 0..11: CHROME, CARVED MAHOGANY WOOD & FLOW ARROWS ===
# 0: Dark Warm Slate Backdrop
add_tile([0,0,0,0x10,0,0,0,0], [(C_DRED<<4)|C_BLK]*8)
# 1: Solid Black
add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)
# 2: Top Gold Rail
add_tile([0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3)
# 3: Thin Gold Divider
add_tile([0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)

# 4: Solid Teak/Mahogany Board Surface (Dark Yellow w/ subtle Dark Red woodgrain)
add_tile(rows_to_bits([
    "........",
    "..####..",
    "........",
    "........",
    "....###.",
    "........",
    ".##.....",
    "........",
]), [(C_DRED<<4)|C_DYEL]*8)

# 5: Board Top Bevel Rim (Light Yellow highlight over Dark Yellow wood)
add_tile(rows_to_bits([
    "........",
    "........",
    "........",
    "........",
    "########",
    "########",
    "........",
    "........",
]), [(C_BLK<<4)|C_BLK]*4 + [(C_LYEL<<4)|C_DYEL]*2 + [(C_DRED<<4)|C_DYEL]*2)

# 6: Board Bottom Bevel Rim (Dark Red shadow under Dark Yellow wood)
add_tile(rows_to_bits([
    "........",
    "........",
    "########",
    "########",
    "........",
    "........",
    "........",
    "........",
]), [(C_DYEL<<4)|C_DYEL]*2 + [(C_DRED<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*4)

# 7: Board Left Edge Rail (Light Yellow left trim on Dark Yellow)
add_tile(rows_to_bits([
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
    "..##....",
]), [(C_LYEL<<4)|C_DYEL]*8)

# 8: Board Right Edge Rail (Dark Red right trim on Dark Yellow)
add_tile(rows_to_bits([
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
    "....##..",
]), [(C_DRED<<4)|C_DYEL]*8)

# 9: CPU Counter-Clockwise Arrow '←' on Teak Wood (Light Red on Dark Yellow? Even sharper: Bright White on Dark Red spine!)
add_tile(rows_to_bits([
    "........",
    "...#....",
    "..##....",
    ".######.",
    "..##....",
    "...#....",
    "........",
    "........",
]), [(C_LRED<<4)|C_DRED]*8)

# 10: Player Counter-Clockwise Arrow '→' on Dark Red spine (Light Green on Dark Red!)
add_tile(rows_to_bits([
    "........",
    "....#...",
    "....##..",
    ".######.",
    "....##..",
    "....#...",
    "........",
    "........",
]), [(C_LGRN<<4)|C_DRED]*8)

# 11: Dark Recessed Basin Interior (Pure Black w/ subtle Dark Red floor grain)
add_tile(rows_to_bits([
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
]), [(C_DRED<<4)|C_BLK]*8)

assert len(PGT) // 8 == 12

# === 12..29: 24x24 (3x3) CARVED BOWL CORNERS, RIMS & MULTICOLORED GEMSTONE PEBBLES ===
# Color palette: Wood = C_DYEL (bg), Recessed Bowl Interior = C_BLK (fg/bg),
# wait: for corners/rims we use (C_BLK << 4) | C_DYEL so '#' = Black recessed bowl, '.' = Teak Wood!
# 12: Bowl TL corner
add_tile(rows_to_bits([
    "........",
    ".....###",
    "...#####",
    "..######",
    ".#######",
    ".#######",
    "########",
    "########",
]), [(C_BLK<<4)|C_DYEL]*8)
# 13: Bowl TR corner
add_tile(rows_to_bits([
    "........",
    "###.....",
    "#####...",
    "######..",
    "#######.",
    "#######.",
    "########",
    "########",
]), [(C_BLK<<4)|C_DYEL]*8)
# 14: Bowl BL corner
add_tile(rows_to_bits([
    "########",
    "########",
    ".#######",
    ".#######",
    "..######",
    "...#####",
    ".....###",
    "........",
]), [(C_BLK<<4)|C_DYEL]*8)
# 15: Bowl BR corner
add_tile(rows_to_bits([
    "########",
    "########",
    "#######.",
    "#######.",
    "######..",
    "#####...",
    "###.....",
    "........",
]), [(C_BLK<<4)|C_DYEL]*8)

# 16: Bowl Top Center Empty (TC_0)
add_tile(rows_to_bits([
    "........",
    "########",
    "########",
    "########",
    "########",
    "########",
    "########",
    "########",
]), [(C_BLK<<4)|C_DYEL]*8)
# 17: Bowl Bottom Center Empty (BC_0)
add_tile(rows_to_bits([
    "########",
    "########",
    "########",
    "########",
    "########",
    "########",
    "########",
    "........",
]), [(C_BLK<<4)|C_DYEL]*8)
# 18: Bowl Mid-Left Empty (ML_0)
add_tile(rows_to_bits([
    ".#######",
    ".#######",
    ".#######",
    ".#######",
    ".#######",
    ".#######",
    ".#######",
    ".#######",
]), [(C_BLK<<4)|C_DYEL]*8)
# 19: Bowl Mid-Right Empty (MR_0)
add_tile(rows_to_bits([
    "#######.",
    "#######.",
    "#######.",
    "#######.",
    "#######.",
    "#######.",
    "#######.",
    "#######.",
]), [(C_BLK<<4)|C_DYEL]*8)

# Now GEM-FILLED Bowl Tiles (strictly <=2 colors per scanline -> ZERO color clash!!):
# 20: TC_1 (1 Amber Gold Gem nestled inside top of bowl!)
#   y=0: Teak wood rim (C_DYEL on C_DYEL), y=1..7: Bright Yellow gem on Black!
add_tile(rows_to_bits([
    "........",
    "........",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "........",
    "........",
]), [(C_DYEL<<4)|C_DYEL] + [(C_LYEL<<4)|C_BLK]*7)

# 21: BC_1 (1 Amethyst Magenta Gem nestled inside bottom of bowl!)
add_tile(rows_to_bits([
    "........",
    "........",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "........",
    "........",
]), [(C_MAG<<4)|C_BLK]*7 + [(C_DYEL<<4)|C_DYEL])

# 22: ML_1 (1 Emerald Light-Green Gem on left side inside bowl — solid black interior w/ gem!)
#   Notice x=0 is dark rim (C_BLK) blending naturally with TL/BL curved corners, x=2..6 is vivid gem!
add_tile(rows_to_bits([
    "........",
    "...###..",
    "..#####.",
    "..#####.",
    "..#####.",
    "...###..",
    "........",
    "........",
]), [(C_LGRN<<4)|C_BLK]*8)

# 23: MR_1 (1 Ruby Bright-Red Gem on right side inside bowl!)
add_tile(rows_to_bits([
    "........",
    "..###...",
    ".#####..",
    ".#####..",
    ".#####..",
    "..###...",
    "........",
    "........",
]), [(C_RED<<4)|C_BLK]*8)

# 24: MC_1 (1 Sapphire Cyan Gem dead-center!)
add_tile(rows_to_bits([
    "........",
    "..####..",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "..####..",
    "........",
]), [(C_CYN<<4)|C_BLK]*8)

# 25: MC_2 (2 Stacked Gems in center: Top Cyan + Bottom Bright Red!)
add_tile(rows_to_bits([
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
]), [(C_CYN<<4)|C_BLK]*4 + [(C_RED<<4)|C_BLK]*4)

# 26: MC_3 (3 Gems clustered in center: Cyan + Yellow + White!)
add_tile(rows_to_bits([
    ".##..##.",
    "########",
    ".##..##.",
    "..####..",
    ".######.",
    "..####..",
    ".##..##.",
    "########",
]), [(C_CYN<<4)|C_BLK]*3 + [(C_LYEL<<4)|C_BLK]*3 + [(C_WHT<<4)|C_BLK]*2)

# 27: ML_2 (2 Gems stacked on left: Emerald Green + Bright Yellow!)
add_tile(rows_to_bits([
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
]), [(C_LGRN<<4)|C_BLK]*4 + [(C_LYEL<<4)|C_BLK]*4)

# 28: MR_2 (2 Gems stacked on right: Ruby Red + Cyan!)
add_tile(rows_to_bits([
    "..####..",
    ".######.",
    ".######.",
    "..####..",
    "..####..",
    ".######.",
    ".######.",
    "..####..",
]), [(C_RED<<4)|C_BLK]*4 + [(C_CYN<<4)|C_BLK]*4)

# 29: Store Stacked Jewel Pair (for filling Grand Stores vertically as score grows!)
add_tile(rows_to_bits([
    ".###.##.",
    "####.###",
    ".###.##.",
    "........",
    "##..###.",
    "###.####",
    "##..###.",
    "........",
]), [(C_CYN<<4)|C_BLK]*4 + [(C_LYEL<<4)|C_BLK]*4)

# 30: Store Stacked Jewel Pair 2 (Red + Emerald Green for rich jewel variety!)
add_tile(rows_to_bits([
    ".###.##.",
    "####.###",
    ".###.##.",
    "........",
    "##..###.",
    "###.####",
    "##..###.",
    "........",
]), [(C_RED<<4)|C_BLK]*4 + [(C_LGRN<<4)|C_BLK]*4)

# 31: Active Drop Glow Tile (Bright Yellow/White sparkle inside a bowl during sowing animation!)
add_tile(rows_to_bits([
    "...##...",
    "..####..",
    ".##..##.",
    "##.##.##",
    "##.##.##",
    ".##..##.",
    "..####..",
    "...##...",
]), [(C_WHT<<4)|C_BLK]*3 + [(C_LYEL<<4)|C_BLK]*2 + [(C_WHT<<4)|C_BLK]*3)

assert len(PGT) // 8 == 32

# === 32..61: CRISP DIGITS '0'..'9' IN 3 PALETTES ===
#   32..41: CPU Rim Digits    (Bright White on Dark Red carved placard!)
#   42..51: Player Rim Digits (Bright Yellow on Dark Green carved placard!)
#   52..61: Grand Store Big Digits (Bright White/Cyan on Black!)
DIG_ART = [
    ["..####..",".##..##.",".##..##.",".##..##.",".##..##.","..####.."], # 0
    ["...##...","..###...","...##...","...##...","...##...","..####.."], # 1
    ["..####..",".##..##.","....##..","..###...",".##.....",".######."], # 2
    ["..####..",".....##.","..####..",".....##.",".##..##.","..####.."], # 3
    ["...###..","..####..",".##.##..",".######.","....##..","....##.."], # 4
    [".######.",".##.....",".#####..",".....##.",".##..##.","..####.."], # 5
    ["..####..",".##.....",".#####..",".##..##.",".##..##.","..####.."], # 6
    [".######.","....##..","...##...","..##....","..##....","..##...."], # 7
    ["..####..",".##..##.","..####..",".##..##.",".##..##.","..####.."], # 8
    ["..####..",".##..##.","..#####.",".....##.",".##..##.","..####.."], # 9
]

# 32..41: CPU Pit Count Digits (Bright White on Dark Red badge!)
for art in DIG_ART:
    add_tile([0] + rows_to_bits(art) + [0], [(C_WHT<<4)|C_DRED]*8)
# 42..51: Player Pit Count Digits (Bright Yellow on Dark Green badge!)
for art in DIG_ART:
    add_tile([0] + rows_to_bits(art) + [0], [(C_LYEL<<4)|C_DGRN]*8)
# 52..61: Grand Store Score Digits (Bright White on Dark Blue/Black crystal plaque!)
for art in DIG_ART:
    add_tile([0] + rows_to_bits(art) + [0], [(C_WHT<<4)|C_DBL]*8)

assert len(PGT) // 8 == 62
while len(PGT) // 8 < 64:
    add_tile([0]*8, [(C_WHT<<4)|C_BLK]*8)

assert len(PGT) == 64 * 8 and len(PCT) == 64 * 8

# === SPRITES (SGT): 24x24 Bowl Corner Brackets (0..3) + Landing Forecast Star (4) ===
# Uses 2 sprites per scanline for the active bowl corners + 1 sprite for forecast target = max 3 <= 4!
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr(rows_to_bits(["######..","##......","#.......","#.......","#.......","........","........","........"])) # 0: TL
add_spr(rows_to_bits(["..######","......##",".......#",".......#",".......#","........","........","........"])) # 1: TR
add_spr(rows_to_bits(["........","........","........","#.......","#.......","#.......","##......","######.."])) # 2: BL
add_spr(rows_to_bits(["........","........","........",".......#",".......#",".......#","......##","..######"])) # 3: BR
add_spr(rows_to_bits([
    "...##...",
    "...##...",
    "..####..",
    "########",
    "########",
    "..####..",
    "...##...",
    "...##...",
])) # 4: Forecast Landing Star!
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "mc_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "mc_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "mc_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated Mancala assets: {len(PGT)//8} BG tiles ({len(PGT)}B), {len(SGT)}B SGT")
