#!/usr/bin/env python3
"""
Generate PJ06 #10-4 PRO SOCCER (MSX1 512px Wide Scrolling Stadium Broadcast Showcase).
MSX1 SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Hardware Sprites, Zero Color Clash):
  - Unified 64-Tile Stadium & Pitch Set (uploaded identically to Banks 0, 1, 2):
      * 0..7:   Black, Clean Two-Tone Mowed Emerald Turf (NO polka-dot noise!), Crowd A/B, Stadium Ad Boards
      * 8..23:  Crisp White Pitch Markings on both Med & Light Turf (Touchlines, Halfway Line, Penalty Box, Corners, Spots)
      * 24..39: Mathematically Baked Smooth 48x48 Center Circle Arc (6x6 deduplicated!) + Penalty Arcs
      * 40..51: 3D Perspective Side Goal Cages with Crisp White Diagonal Mesh Nets (Left & Right Goals!)
  - 16x16 Layered Hardware Sprites (Konami's Soccer Style — Black Outline + Vivid Team Uniform!):
      * Running Player Right (2 frames x 2 layers: Black Outline/Hair/Boots + Team Jersey/Shorts!)
      * Running Player Left  (2 frames x 2 layers)
      * Diving / Standing Goalkeeper (Left & Right, 2 layers!)
      * Classic 6x6 White/Black Soccer Ball + Ground Shadow + Active Player Cyan Arrow!
"""
import os, math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "soccer_assets")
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

def encode_2color_tile(grid8x8, default_fg=C_WHT, default_bg=C_GRN):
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
# 1. FULL 64x20 (512x160px!) PRO STADIUM PITCH MAP + DEDUPLICATED TILESET!
#    Baked mathematically at pixel precision on a 512x160 color canvas, then cleanly
#    deduplicated into <= 96 TMS9918A tiles (ZERO stair-steps, ZERO color clash!)
# ============================================================================
PGT, PCT = [], []

# Reserve Tiles 0..15 for Stadium Header, Crowd, Ad Boards, & Clean Turf!
add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                           # 0: Black
add_tile(PGT, PCT, [0]*8, [(C_LGRN<<4)|C_GRN]*8)                          # 1: Clean Med Emerald Turf
add_tile(PGT, PCT, [0]*8, [(C_GRN<<4)|C_LGRN]*8)                          # 2: Clean Light Emerald Turf
add_tile(PGT, PCT, rows_to_bits([
    "##.##.##","##.##.##","........",".######.",".##..##.","........","##.##.##","##.##.##"
]), [(C_LYEL<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_RED<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_CYN<<4)|C_DBL]*2) # 3: Stadium Crowd A
add_tile(PGT, PCT, rows_to_bits([
    ".##.##.#",".##.##.#","........","##.##.##","##.##.##","........",".######.",".##..##."
]), [(C_WHT<<4)|C_DBL]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LGRN<<4)|C_BLK]*2 + [(C_BLK<<4)|C_DBL]*1 + [(C_LYEL<<4)|C_DBL]*2) # 4: Stadium Crowd B

# 5..8: Crisp Stadium Perimeter Ad Boards (Row 2 above the pitch: Blue NOVA / Red CUP / Yellow MSX / White Trim!)
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".######.",".##..##.",".##..##.","........","########","........"
]), [(C_WHT<<4)|C_DBL]*1 + [(C_LYEL<<4)|C_DBL]*5 + [(C_BLK<<4)|C_DBL]*1 + [(C_DGRN<<4)|C_DGRN]*1) # 5: Blue Sponsor Board
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".######.",".##.....",".######.","........","########","........"
]), [(C_WHT<<4)|C_RED]*1 + [(C_WHT<<4)|C_RED]*5 + [(C_BLK<<4)|C_RED]*1 + [(C_DGRN<<4)|C_DGRN]*1)   # 6: Red Sponsor Board
add_tile(PGT, PCT, rows_to_bits([
    "########","........",".#.##.#.",".#.##.#.",".#.##.#.","........","########","........"
]), [(C_BLK<<4)|C_LYEL]*1 + [(C_DBL<<4)|C_LYEL]*5 + [(C_BLK<<4)|C_LYEL]*1 + [(C_DGRN<<4)|C_DGRN]*1) # 7: Gold Sponsor Board
add_tile(PGT, PCT, rows_to_bits([
    "########","........","..####..","..####..","..####..","........","########","........"
]), [(C_WHT<<4)|C_CYN]*1 + [(C_DBL<<4)|C_CYN]*5 + [(C_BLK<<4)|C_CYN]*1 + [(C_DGRN<<4)|C_DGRN]*1)   # 8: Cyan Sponsor Board

# 9..15: Padding/Radar Chrome
add_tile(PGT, PCT, rows_to_bits([
    "########","........","........","........","........","........","........","........"
]), [(C_CYN<<4)|C_BLK]*8) # 9: Radar Top Trim
for _ in range(6):
    add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)
assert len(PGT)//8 == 16

# --- MATHEMATICALLY BAKE THE FULL 512x160 (64x20 TILES!) PRO SOCCER PITCH ---
PW, PH = 512, 160
pitch = [[C_GRN]*PW for _ in range(PH)]

# 1) Broad 32px (4-tile) vertical stadium mowing stripes across full 512px width!
for y in range(PH):
    for x in range(PW):
        pitch[y][x] = C_GRN if (((x // 32) & 1) == 0) else C_LGRN

# Darker sideline grass apron outside the white touchlines (x < 32, x >= 480, y < 8, y >= 152)
for y in range(PH):
    for x in range(PW):
        if x < 32 or x >= 480 or y < 8 or y >= 152:
            pitch[y][x] = C_DGRN

def hline(x0, x1, y, col, thick=2):
    for dy in range(thick):
        if 0 <= y + dy < PH:
            for x in range(max(0, x0), min(PW, x1 + 1)):
                pitch[y + dy][x] = col

def vline(x, y0, y1, col, thick=2):
    for dx in range(thick):
        if 0 <= x + dx < PW:
            for y in range(max(0, y0), min(PH, y1 + 1)):
                pitch[y][x + dx] = col

# 2) Crisp 2px White Pitch Outer Touchlines & Goal Lines (X = 32..479, Y = 8..151!)
hline(32, 479, 8,   C_WHT, 2)  # Top touchline
hline(32, 479, 150, C_WHT, 2)  # Bottom touchline
vline(32, 8,   151, C_WHT, 2)  # Left goal line
vline(478,8,   151, C_WHT, 2)  # Right goal line

# 3) Halfway Line (x=255..256) + Smooth 48px Center Circle + Kickoff Spot!
vline(255, 8, 151, C_WHT, 2)
for y in range(PH):
    for x in range(PW):
        dx = x - 255.5
        dy = y - 79.5
        r = math.hypot(dx, dy)
        if 23.2 <= r <= 25.2 or r <= 3.0:
            pitch[y][x] = C_WHT

# 4) Left & Right Penalty Boxes (56px deep x 96px tall: Y=32..127) + 6-Yard Goal Boxes (20px deep x 56px tall: Y=52..107)
# Left Penalty Box (x=32..88, y=32..127)
hline(32, 88, 32,  C_WHT, 2)
hline(32, 88, 126, C_WHT, 2)
vline(88, 32, 127, C_WHT, 2)
# Left 6-Yard Box (x=32..52, y=52..107)
hline(32, 52, 52,  C_WHT, 2)
hline(32, 52, 106, C_WHT, 2)
vline(52, 52, 107, C_WHT, 2)
# Left Penalty Spot (x=72, y=79) + Penalty Arc!
for y in range(60, 100):
    for x in range(88, 104):
        r = math.hypot(x - 72.0, y - 79.5)
        if 20.0 <= r <= 22.0 and x >= 88:
            pitch[y][x] = C_WHT
for dy in (-1,0,1):
    for dx in (-1,0,1):
        pitch[79+dy][72+dx] = C_WHT

# Right Penalty Box (x=423..479, y=32..127)
hline(423, 479, 32,  C_WHT, 2)
hline(423, 479, 126, C_WHT, 2)
vline(422, 32,  127, C_WHT, 2)
# Right 6-Yard Box (x=459..479, y=52..107)
hline(459, 479, 52,  C_WHT, 2)
hline(459, 479, 106, C_WHT, 2)
vline(458, 52,  107, C_WHT, 2)
# Right Penalty Spot (x=439, y=79) + Penalty Arc!
for y in range(60, 100):
    for x in range(408, 424):
        r = math.hypot(x - 439.0, y - 79.5)
        if 20.0 <= r <= 22.0 and x <= 423:
            pitch[y][x] = C_WHT
for dy in (-1,0,1):
    for dx in (-1,0,1):
        pitch[79+dy][439+dx] = C_WHT

# 5) 3D PERSPECTIVE SIDE GOAL CAGES WITH CRISP WHITE MESH NETS!!
#    Left Goal: x=10..31, y=56..103 (48px mouth! Crisp white goalposts + checkered white/dark-green net mesh!)
for y in range(56, 104):
    for x in range(10, 32):
        # Outer white goal frame
        if y in (56, 57, 102, 103) or x in (10, 11):
            pitch[y][x] = C_WHT
        else:
            # Diagonal/grid white net mesh over deep dark-green/black interior!
            if (x % 4 == 0) or (y % 4 == 0):
                pitch[y][x] = C_GRY
            else:
                pitch[y][x] = C_DGRN
# Right Goal: x=480..501, y=56..103
for y in range(56, 104):
    for x in range(480, 502):
        if y in (56, 57, 102, 103) or x in (500, 501):
            pitch[y][x] = C_WHT
        else:
            if (x % 4 == 0) or (y % 4 == 0):
                pitch[y][x] = C_GRY
            else:
                pitch[y][x] = C_DGRN

# Guarantee strictly <=2 colors per 8x1 strip across the ENTIRE 512x160 pitch!
for ty in range(20):
    for tx in range(64):
        for ly in range(8):
            y = ty*8 + ly
            strip = pitch[y][tx*8 : tx*8+8]
            uniq = set(strip)
            if len(uniq) > 2:
                # On goalposts touching net+apron, let White + Dark Green win cleanly!
                for lx in range(8):
                    if pitch[y][tx*8 + lx] == C_GRY:
                        pitch[y][tx*8 + lx] = C_WHT

# Deduplicate all 64x20 = 1,280 pitch tiles into compact TMS9918A tile IDs starting at 16!
tile_dedup = {}
# Seed solid grass tiles 1 & 2
tile_dedup[(tuple([0]*8), tuple([(C_LGRN<<4)|C_GRN]*8))] = 1
tile_dedup[(tuple([0]*8), tuple([(C_GRN<<4)|C_LGRN]*8))] = 2

PITCH_MAP = []  # 20 rows x 64 cols = 1,280 bytes!
for ty in range(20):
    for tx in range(64):
        sub = [[pitch[ty*8 + ly][tx*8 + lx] for lx in range(8)] for ly in range(8)]
        # Fast check for solid grass 1 or 2
        flat = [c for row in sub for c in row]
        if all(c == C_GRN for c in flat):
            PITCH_MAP.append(1)
            continue
        if all(c == C_LGRN for c in flat):
            PITCH_MAP.append(2)
            continue
        b8, c8 = encode_2color_tile(sub, default_fg=C_WHT, default_bg=C_GRN)
        key = (tuple(b8), tuple(c8))
        if key not in tile_dedup:
            tid = add_tile(PGT, PCT, b8, c8)
            tile_dedup[key] = tid
        PITCH_MAP.append(tile_dedup[key])

n_tiles = len(PGT) // 8
print(f"512x160 Pro Soccer Pitch deduplicated to {n_tiles} total tiles (max 128)!")
assert n_tiles <= 128, f"Too many unique tiles: {n_tiles}"
while len(PGT)//8 < 128:
    add_tile(PGT, PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)

# ============================================================================
# 2. 16x16 HARDWARE LAYERED SPRITES (Konami's Soccer Style — Black Outline + Vivid Jersey!)
#    2 Layers per player = max 2 players side-by-side = 4 sprites/scanline ZERO FLICKER!
#    '#' = Layer 0 (Black Outline + Hair + Eyes + Shorts + Cleats!)
#    'T' = Layer 1 (Vivid Team Jersey + Face/Socks!)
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

def mirror_h(grid16):
    return [row[::-1] for row in grid16]

# Right-Facing Sprinting Footballer Frame 0 (Stride Open!)
PL_R0 = [
    ".....######.....",  # Hair top
    "....########....",
    "....###TTT##....",  # Side face looking right!
    "....##TT#TT#....",  # Eye
    ".....#TTTT#.....",
    "....########....",  # Collar
    "...#TTTTTTTT#...",  # Jersey + swinging arms!
    "..#TTTTTTTTTT#..",
    "..##TTTTTTTT##..",
    "....#TTTTTT#....",
    "....########....",  # Black Pro Shorts!
    "...##########...",
    "...###....###...",  # Pumping sprint legs!
    "..#TT#....#TT#..",  # Team socks!
    ".####......####.",  # Black football cleats!
    ".###........###.",
]

# Right-Facing Sprinting Footballer Frame 1 (Mid-Stride!)
PL_R1 = [
    "................",
    ".....######.....",
    "....########....",
    "....###TTT##....",
    "....##TT#TT#....",
    ".....#TTTT#.....",
    "....########....",
    "...#TTTTTTTT#...",
    "...#TTTTTTTT#...",
    "....#TTTTTT#....",
    "....########....",
    "....########....",
    ".....##..##.....",  # Legs gathered mid-stride!
    ".....TT..TT.....",
    "....###..###....",
    "....###..###....",
]

# Goalkeeper Ready/Dive Pose (Wide Outstretched Gloves!)
GK_POSE = [
    ".....######.....",
    "....########....",
    "....##TTTT##....",
    "....##T#T#T#....",
    ".....#TTTT#.....",
    ".##############.",  # Wide outstretched keeper gloves!
    "##TT#TTTTTT#TT##",
    "##TT#TTTTTT#TT##",
    ".####TTTTTT####.",
    "....#TTTTTT#....",
    "....########....",
    "...##########...",
    "...###....###...",
    "...#TT#..#TT#...",
    "..####....####..",
    "................",
]

# Emit all 2-layer player patterns:
#   0/4:   PL_R0 (Black/Team)
#   8/12:  PL_R1 (Black/Team)
#   16/20: PL_L0 (Black/Team)
#   24/28: PL_L1 (Black/Team)
#   32/36: GK    (Black/Team)
for g in (PL_R0, PL_R1, mirror_h(PL_R0), mirror_h(PL_R1), GK_POSE):
    emit_16x16(g, {'#'})
    emit_16x16(g, {'T'})

# 40: Crisp Classic 6x6 White Soccer Ball (centered inside 16x16!)
SPR_BALL_W = emit_16x16([
    "................","................","................","................","................",
    "......####......",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    ".....######.....",
    "......####......",
    "................","................","................","................","................",
], {'#'}) # 40

# 44: Classic Black Pentagon Seam Dot on Soccer Ball (rotates via frame or clean shadow!)
SPR_SHADOW = emit_16x16([
    "................","................","................","................","................",
    "................",
    "......####......",
    ".....######.....",
    "......####......",
    "................","................","................","................","................",
    "................","................",
], {'#'}) # 44

# 48: Active Player Indicator Arrow (Crisp Downward Triangle 'V' hovering over your controlled footballer!)
SPR_ARROW = emit_16x16([
    "................","................","................",
    "....########....",
    ".....######.....",
    "......####......",
    ".......##.......",
    "................","................","................","................","................",
    "................","................","................","................",
], {'#'}) # 48

print(f"Soccer SGT: {len(SGT)}B, BALL={SPR_BALL_W}, SH={SPR_SHADOW}, ARR={SPR_ARROW}")
assert len(SGT) <= 2048
while len(SGT) < 1024: SGT.append(0)

with open(os.path.join(OUT_DIR, "soc_pgt.bin"), "wb") as f: f.write(bytes(PGT))
with open(os.path.join(OUT_DIR, "soc_pct.bin"), "wb") as f: f.write(bytes(PCT))
with open(os.path.join(OUT_DIR, "soc_map.bin"), "wb") as f: f.write(bytes(PITCH_MAP))
with open(os.path.join(OUT_DIR, "soc_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print("Generated PJ06 #10-4 PRO SOCCER assets cleanly!")
