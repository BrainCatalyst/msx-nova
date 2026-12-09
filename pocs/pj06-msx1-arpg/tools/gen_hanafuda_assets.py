#!/usr/bin/env python3
"""
Generate PJ06 #9-10 HANAFUDA KOI-KOI (Full-Screen 32x24 MSX1 SCREEN 2) assets!
Outputs:
  - build/hanafuda_assets/hana_atlas_pgt.bin (48 cards x 6 tiles x 8B = 2304B)
  - build/hanafuda_assets/hana_atlas_pct.bin (48 cards x 6 tiles x 8B = 2304B)
  - build/hanafuda_assets/hana_static_pgt.bin (16 static tiles = 128B: felt, black, rails, Hanafuda back 2x3, empty slot)
  - build/hanafuda_assets/hana_static_pct.bin (16 static tiles = 128B)
  - build/hanafuda_assets/hana_sgt.bin (256B sprites: 16x24 card cursor & match highlight!)
Every single one of the 48 Hanafuda cards (12 Months x 4 Cards) is a unique 16x24 pixel full-color
Japanese woodblock miniature enforcing TMS9918A <=2-colors-per-8px-sliver with ZERO color clash!
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "hanafuda_assets")
os.makedirs(OUT_DIR, exist_ok=True)

PAL = {
    'K': 0x01,  # Black (border / lacquer / silhouettes)
    'G': 0x02,  # Medium Green
    'g': 0x03,  # Light Green
    'B': 0x04,  # Dark Blue
    'b': 0x05,  # Light Blue
    'r': 0x06,  # Dark Red
    'C': 0x07,  # Cyan
    'R': 0x08,  # Bright Red
    'p': 0x09,  # Light Red / Pink (Cherry blossoms!)
    'y': 0x0A,  # Dark Yellow / Gold
    'Y': 0x0B,  # Bright Yellow (Moon / Gold)
    'd': 0x0C,  # Dark Green (Pine / Foliage)
    'M': 0x0D,  # Magenta / Purple (Wisteria / Iris!)
    'E': 0x0E,  # Gray
    'W': 0x0F,  # White
}

def encode_card_16x24(grid, name):
    """Encode 16x24 palette-char grid into 6 tiles (row-major: TL,TR,ML,MR,BL,BR) PGT(48B) + PCT(48B)."""
    assert len(grid) == 24, f"{name}: expected 24 rows, got {len(grid)}"
    for y, row in enumerate(grid):
        assert len(row) == 16, f"{name} row {y}: expected 16 cols, got {len(row)}"
    pgt, pct = [], []
    for ty in range(3):
        for tx in range(2):
            for ly in range(8):
                y = ty * 8 + ly
                sliver = [PAL[grid[y][tx * 8 + lx]] for lx in range(8)]
                uniq = list(dict.fromkeys(sliver))
                assert len(uniq) <= 2, f"TMS9918A color clash in {name} tile({tx},{ty}) y={y}: {uniq} '{grid[y][tx*8:tx*8+8]}'"
                if len(uniq) == 1:
                    bg = uniq[0]
                    fg = uniq[0]
                    bits = 0
                else:
                    bg, fg = uniq[0], uniq[1]
                    bits = 0
                    for lx, c in enumerate(sliver):
                        if c == fg:
                            bits |= (1 << (7 - lx))
                pgt.append(bits)
                pct.append((fg << 4) | bg)
    return pgt, pct

def make_canvas(bg='W'):
    g = [[bg]*16 for _ in range(24)]
    for x in range(16):
        g[0][x] = 'K'
        g[23][x] = 'K'
    return g

def paint(g, x0, y0, art, ch_map=None):
    for dy, row in enumerate(art):
        y = y0 + dy
        if 1 <= y <= 22:
            for dx, ch in enumerate(row):
                x = x0 + dx
                if 0 <= x < 16 and ch != '.':
                    g[y][x] = ch_map[ch] if (ch_map and ch in ch_map) else ch

def add_frame_safe(g):
    """Ensure x=0 and x=15 are framed cleanly without violating <=2 colors per 8px sliver."""
    for y in range(1, 23):
        # Left sliver x=0..7
        sL = set(g[y][1:8])
        if 'K' in sL or len(sL) <= 1:
            g[y][0] = 'K'
        else:
            # pick darkest color already in sliver as crisp border
            g[y][0] = sorted(sL, key=lambda c: PAL[c])[0]
        # Right sliver x=8..15
        sR = set(g[y][8:15])
        if 'K' in sR or len(sR) <= 1:
            g[y][15] = 'K'
        else:
            g[y][15] = sorted(sR, key=lambda c: PAL[c])[0]
    return [''.join(r) for r in g]

def draw_ribbon(g, x0, y0, col='R', poetry=False):
    # Classic angled or vertical Tanzaku ribbon (6x11)
    for dy in range(10):
        y = y0 + dy
        for dx in range(6):
            g[y][x0+dx] = col
    if poetry:
        # Subtle white calligraphy lines on poetry ribbon (keeps sliver to 2 colors: col + W!)
        for dy in (2, 4, 6, 8):
            g[y0+dy][x0+2] = 'W'
            g[y0+dy][x0+3] = 'W'

def draw_pine_base(g, full=True):
    # Pine needles (Dark Green / Green) at bottom & trunk
    for y in range(15, 23):
        for x in range(1, 15):
            if (x + y) % 3 != 0 or y >= 20:
                g[y][x] = 'd'
    if full:
        for y in range(12, 16):
            for x in range(2, 14):
                if (x * 2 + y) % 3 != 0:
                    g[y][x] = 'd'

def draw_plum_base(g):
    # Red plum blossoms (y=13..18) above dark branch trunk (y=19..22) — zero clash!
    for (bx, by) in [(3,13),(11,13),(5,16),(10,16)]:
        paint(g, bx, by, [".R.", "RRR", ".R."])
    for y in range(19, 23):
        g[y][6] = 'K'; g[y][7] = 'K'; g[y][8] = 'K'; g[y][9] = 'K'

def draw_cherry_base(g):
    # Pink cherry blossoms (p) on top half (y=2..10)
    for (bx, by) in [(2,2),(10,2),(6,5),(12,6),(3,8)]:
        paint(g, bx, by, [".p.", "ppp", ".p."])

def draw_wisteria_base(g):
    # Hanging purple/magenta wisteria clusters (M) on y=2..11
    for y in range(2, 12):
        for x in (2,3, 6,7, 10,11, 13):
            if y < 12 - (x % 3) * 2:
                g[y][x] = 'M'

def draw_iris_base(g):
    # Purple iris flowers (y=13..16) above green leaves (y=17..22)
    for (bx, by) in [(2,13),(10,13),(6,14)]:
        paint(g, bx, by, [".M.", "MMM", ".M."])
    for y in range(17, 23):
        for x in range(2, 14, 2):
            g[y][x] = 'G'

def draw_peony_base(g):
    # Big crimson peony blooms (y=13..16) above dark green leaves (y=17..22)
    paint(g, 2, 13, [".RRR.", "RRRRR", "RRRRR", ".RRR."])
    paint(g, 9, 13, [".RRR.", "RRRRR", "RRRRR", ".RRR."])
    for y in range(17, 23):
        for x in range(1, 15):
            if (x + y) % 2 == 0: g[y][x] = 'd'

def draw_clover_base(g):
    # Bush clover: Red blossoms on odd scanlines, Green stems on even scanlines (zero clash!)
    for y in range(13, 23):
        for x in range(1, 15):
            if y % 2 == 0:
                if (x + y) % 2 == 0: g[y][x] = 'G'
            else:
                if (x + y) % 3 == 0: g[y][x] = 'R'

def draw_pampas_base(g):
    # Iconic black curved hill at bottom!
    for y in range(14, 23):
        span = min(14, (y - 13) * 2 + 2)
        for x in range(8 - span // 2, 8 + span // 2):
            if 1 <= x <= 14: g[y][x] = 'K'

def draw_chrys_base(g):
    # Golden yellow chrysanthemum blooms + green base
    for y in range(18, 23):
        for x in range(1, 15):
            if (x + y) % 2 == 0: g[y][x] = 'd'
    paint(g, 2, 12, [".YYY.", "YYYYY", "YYYYY", ".YYY."])
    paint(g, 9, 13, [".yyy.", "yyyyy", ".yyy."])

def draw_maple_base(g):
    # Fiery red autumn maple leaves
    for (bx, by) in [(2,3),(10,4),(6,7),(3,14),(10,15),(6,18)]:
        paint(g, bx, by, [".R.", "RRR", "R.R"])

def draw_willow_base(g):
    # Hanging green willow branches on top band (y=1..7)
    for y in range(1, 8):
        for x in (2, 5, 9, 13):
            if (y + x) % 2 == 0: g[y][x] = 'G'

def draw_paulownia_base(g):
    # Purple flower stalks + dark green broad leaves
    for y in range(15, 23):
        for x in range(2, 14):
            g[y][x] = 'd'
    for x in (3, 7, 11):
        for y in range(9, 15):
            g[y][x] = 'M'
            if y % 2 == 0: g[y][x+1] = 'M'

# Build ALL 48 unique cards (id = month*4 + sub, sub=0 highest -> sub=3 kasu)
CARDS = []

# === MONTH 0: JANUARY — PINE (松) ===
# 0: Crane & Sun (Hikari!)
g = make_canvas('W')
paint(g, 2, 2, [".RRR.", "RRRRR", "RRRRR", ".RRR."]) # Red Sun
paint(g, 8, 8, [".KK..", "..KK.", ".KKK.", "KKKK.", "..K..", "..K.."]) # Crane silhouette
draw_pine_base(g, full=False)
CARDS.append(("JAN_CRANE", add_frame_safe(g)))
# 1: Pine Red Poetry Ribbon (Akatan)
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'R', poetry=True)
draw_pine_base(g, full=False)
CARDS.append(("JAN_AKATAN", add_frame_safe(g)))
# 2: Pine Kasu 1
g = make_canvas('W')
draw_pine_base(g, full=True)
paint(g, 6, 4, [".dd.", "dddd", "dddd", ".dd."])
CARDS.append(("JAN_KASU1", add_frame_safe(g)))
# 3: Pine Kasu 2
g = make_canvas('W')
draw_pine_base(g, full=True)
paint(g, 3, 5, ["ddd", "ddd"])
paint(g, 10, 6, ["ddd", "ddd"])
CARDS.append(("JAN_KASU2", add_frame_safe(g)))

# === MONTH 1: FEBRUARY — PLUM (梅) ===
# 4: Bush Warbler (Tane)
g = make_canvas('W')
paint(g, 4, 3, ["..GG..", ".GGGG.", "GGGGG.", "..GG..", "...G.."]) # Green Uguisu bird
draw_plum_base(g)
CARDS.append(("FEB_BIRD", add_frame_safe(g)))
# 5: Plum Akatan
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'R', poetry=True)
draw_plum_base(g)
CARDS.append(("FEB_AKATAN", add_frame_safe(g)))
# 6: Plum Kasu 1
g = make_canvas('W')
draw_plum_base(g)
paint(g, 4, 5, [".R.", "RRR", ".R."])
paint(g, 10, 7, [".R.", "RRR", ".R."])
CARDS.append(("FEB_KASU1", add_frame_safe(g)))
# 7: Plum Kasu 2
g = make_canvas('W')
draw_plum_base(g)
paint(g, 6, 6, [".R.", "RRR", ".R."])
CARDS.append(("FEB_KASU2", add_frame_safe(g)))

# === MONTH 2: MARCH — CHERRY (桜) ===
# 8: Cherry Curtain (Hikari!)
g = make_canvas('W')
draw_cherry_base(g)
# Iconic red-and-white striped Edo camp curtain at bottom!
for y in range(13, 23):
    for x in range(1, 15):
        g[y][x] = 'R' if (x // 2) % 2 == 0 else 'W'
for x in range(1, 15): g[13][x] = 'K'
CARDS.append(("MAR_CURTAIN", add_frame_safe(g)))
# 9: Cherry Akatan
g = make_canvas('W')
draw_cherry_base(g)
draw_ribbon(g, 5, 12, 'R', poetry=True)
CARDS.append(("MAR_AKATAN", add_frame_safe(g)))
# 10: Cherry Kasu 1
g = make_canvas('W')
draw_cherry_base(g)
for (bx, by) in [(4,15),(10,16)]: paint(g, bx, by, [".p.", "ppp", ".p."])
CARDS.append(("MAR_KASU1", add_frame_safe(g)))
# 11: Cherry Kasu 2
g = make_canvas('W')
draw_cherry_base(g)
paint(g, 6, 16, [".p.", "ppp", ".p."])
CARDS.append(("MAR_KASU2", add_frame_safe(g)))

# === MONTH 3: APRIL — WISTERIA (藤) ===
# 12: Cuckoo (Tane)
g = make_canvas('W')
draw_wisteria_base(g)
paint(g, 4, 15, ["..KK..", "KKKKKK", ".KKKK.", "...KK."]) # Flying Cuckoo
CARDS.append(("APR_CUCKOO", add_frame_safe(g)))
# 13: Wisteria Red Ribbon
g = make_canvas('W')
draw_wisteria_base(g)
draw_ribbon(g, 5, 12, 'R', poetry=False)
CARDS.append(("APR_TAN", add_frame_safe(g)))
# 14: Wisteria Kasu 1
g = make_canvas('W')
draw_wisteria_base(g)
for y in range(14, 21): g[y][4] = 'M'; g[y][11] = 'M'
CARDS.append(("APR_KASU1", add_frame_safe(g)))
# 15: Wisteria Kasu 2
g = make_canvas('W')
draw_wisteria_base(g)
for y in range(15, 20): g[y][7] = 'M'; g[y][8] = 'M'
CARDS.append(("APR_KASU2", add_frame_safe(g)))

# === MONTH 4: MAY — IRIS (菖蒲) ===
# 16: Eight-Plank Bridge (Tane)
g = make_canvas('W')
draw_iris_base(g)
# Zigzag golden wooden bridge + blue water!
for x in range(1, 15): g[16][x] = 'y'; g[17][x] = 'y'
for y in range(19, 23):
    for x in range(1, 15): g[y][x] = 'b'
CARDS.append(("MAY_BRIDGE", add_frame_safe(g)))
# 17: Iris Red Ribbon
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'R', poetry=False)
draw_iris_base(g)
CARDS.append(("MAY_TAN", add_frame_safe(g)))
# 18: Iris Kasu 1
g = make_canvas('W')
draw_iris_base(g)
paint(g, 6, 4, [".M.", "MMM", ".M."])
CARDS.append(("MAY_KASU1", add_frame_safe(g)))
# 19: Iris Kasu 2
g = make_canvas('W')
draw_iris_base(g)
paint(g, 3, 4, [".M.", "MMM"])
paint(g, 10, 5, [".M.", "MMM"])
CARDS.append(("MAY_KASU2", add_frame_safe(g)))

# === MONTH 5: JUNE — PEONY (牡丹) ===
# 20: Butterfly (Tane — Ino-Shika-Cho!)
g = make_canvas('W')
paint(g, 3, 2, ["YY..YY", "YYY.YY", ".YYYY.", "YYY.YY", "YY..YY"]) # Golden Butterfly!
draw_peony_base(g)
CARDS.append(("JUN_BUTTERFLY", add_frame_safe(g)))
# 21: Peony Blue Ribbon (Aotan!)
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'B', poetry=False)
draw_peony_base(g)
CARDS.append(("JUN_AOTAN", add_frame_safe(g)))
# 22: Peony Kasu 1
g = make_canvas('W')
draw_peony_base(g)
paint(g, 5, 5, [".RRR.", "RRRRR", ".RRR."])
CARDS.append(("JUN_KASU1", add_frame_safe(g)))
# 23: Peony Kasu 2
g = make_canvas('W')
draw_peony_base(g)
paint(g, 3, 6, ["RRR", "RRR"])
paint(g, 10, 5, ["RRR", "RRR"])
CARDS.append(("JUN_KASU2", add_frame_safe(g)))

# === MONTH 6: JULY — BUSH CLOVER (萩) ===
# 24: Wild Boar (Tane — Ino-Shika-Cho!)
g = make_canvas('W')
paint(g, 3, 4, [".yyyyy..", "yyyyyyyy", "yyyyyyyy", ".yy..yy."]) # Charging Boar!
draw_clover_base(g)
CARDS.append(("JUL_BOAR", add_frame_safe(g)))
# 25: Clover Red Ribbon
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'R', poetry=False)
draw_clover_base(g)
CARDS.append(("JUL_TAN", add_frame_safe(g)))
# 26: Clover Kasu 1
g = make_canvas('W')
draw_clover_base(g)
for y in range(5, 13):
    for x in (3, 7, 11): g[y][x] = 'G'
CARDS.append(("JUL_KASU1", add_frame_safe(g)))
# 27: Clover Kasu 2
g = make_canvas('W')
draw_clover_base(g)
for y in range(6, 12):
    for x in (4, 10): g[y][x] = 'G'
CARDS.append(("JUL_KASU2", add_frame_safe(g)))

# === MONTH 7: AUGUST — PAMPAS GRASS (芒) ===
# 28: Full Moon on Crimson Sky (Hikari!)
g = make_canvas('R')
paint(g, 3, 2, [".WWWW.", "WWWWWW", "WWWWWW", "WWWWWW", ".WWWW."]) # Iconic White Full Moon!
draw_pampas_base(g)
CARDS.append(("AUG_MOON", add_frame_safe(g)))
# 29: Flying Geese (Tane)
g = make_canvas('R')
paint(g, 2, 3, ["K.K", ".K."])
paint(g, 7, 5, ["K.K", ".K."])
paint(g, 11, 8, ["K.K", ".K."])
draw_pampas_base(g)
CARDS.append(("AUG_GEESE", add_frame_safe(g)))
# 30: Pampas Kasu 1
g = make_canvas('Y')
draw_pampas_base(g)
CARDS.append(("AUG_KASU1", add_frame_safe(g)))
# 31: Pampas Kasu 2
g = make_canvas('y')
draw_pampas_base(g)
CARDS.append(("AUG_KASU2", add_frame_safe(g)))

# === MONTH 8: SEPTEMBER — CHRYSANTHEMUM (菊) ===
# 32: Sake Cup (Tane — Hanami/Tsukimi-zake!)
g = make_canvas('W')
paint(g, 4, 3, ["RRRRRRRR", ".RRRRRR.", "..RRRR..", "...RR...", "..RRRR.."]) # Red Lacquer Sake Cup!
draw_chrys_base(g)
CARDS.append(("SEP_SAKE", add_frame_safe(g)))
# 33: Chrysanthemum Blue Ribbon (Aotan!)
g = make_canvas('W')
draw_ribbon(g, 5, 2, 'B', poetry=False)
draw_chrys_base(g)
CARDS.append(("SEP_AOTAN", add_frame_safe(g)))
# 34: Chrysanthemum Kasu 1
g = make_canvas('W')
draw_chrys_base(g)
paint(g, 5, 4, [".YYY.", "YYYYY", ".YYY."])
CARDS.append(("SEP_KASU1", add_frame_safe(g)))
# 35: Chrysanthemum Kasu 2
g = make_canvas('W')
draw_chrys_base(g)
paint(g, 4, 5, ["YYY", "YYY"])
CARDS.append(("SEP_KASU2", add_frame_safe(g)))

# === MONTH 9: OCTOBER — MAPLE (紅葉) ===
# 36: Deer (Tane — Ino-Shika-Cho!)
g = make_canvas('W')
paint(g, 3, 2, [".R.", "RRR"])
paint(g, 10, 2, [".R.", "RRR"])
paint(g, 4, 10, ["y..y..", ".yy...", ".yyyyy", ".yyyyy", ".y...y", ".y...y"]) # Golden Deer!
CARDS.append(("OCT_DEER", add_frame_safe(g)))
# 37: Maple Blue Ribbon (Aotan!)
g = make_canvas('W')
for (bx, by) in [(2,2),(10,2),(6,6)]: paint(g, bx, by, [".R.", "RRR", "R.R"])
draw_ribbon(g, 5, 11, 'B', poetry=False)
CARDS.append(("OCT_AOTAN", add_frame_safe(g)))
# 38: Maple Kasu 1
g = make_canvas('W')
draw_maple_base(g)
CARDS.append(("OCT_KASU1", add_frame_safe(g)))
# 39: Maple Kasu 2
g = make_canvas('W')
draw_maple_base(g)
paint(g, 6, 11, [".R.", "RRR"])
CARDS.append(("OCT_KASU2", add_frame_safe(g)))

# === MONTH 10: NOVEMBER — WILLOW / RAIN (柳) ===
# 40: Ono no Michikaze / Rain Man (Hikari!)
g = make_canvas('W')
draw_willow_base(g)
paint(g, 3, 9, [".RRRRR.", "RRRRRRR"]) # Red umbrella
paint(g, 4, 11, [".BBBB.", "BBBBBB", "BBBBBB", ".B..B."]) # Blue kimono
paint(g, 11, 18, ["GG", "GG"]) # Little frog!
CARDS.append(("NOV_RAINMAN", add_frame_safe(g)))
# 41: Swallow (Tane)
g = make_canvas('W')
draw_willow_base(g)
paint(g, 4, 14, ["K....K", ".KKKK.", "..KK..", ".K..K."]) # Swallow
CARDS.append(("NOV_SWALLOW", add_frame_safe(g)))
# 42: Willow Red Ribbon
g = make_canvas('W')
draw_willow_base(g)
draw_ribbon(g, 5, 12, 'R', poetry=False)
CARDS.append(("NOV_TAN", add_frame_safe(g)))
# 43: Lightning Kasu (雷)
g = make_canvas('K')
paint(g, 6, 4, ["..YY", ".YY.", "YYY.", ".YY.", "YY..", "Y..."]) # Golden lightning bolt!
for y in range(16, 22):
    for x in range(2, 14): g[y][x] = 'r' # Red drum/cloud base
CARDS.append(("NOV_LIGHTNING", add_frame_safe(g)))

# === MONTH 11: DECEMBER — PAULOWNIA (桐) ===
# 44: Chinese Phoenix (Hikari!)
g = make_canvas('Y')
paint(g, 3, 2, [".RRRR.", "RRRRRR", ".R..R.", "RR..RR"]) # Crimson Phoenix wings!
draw_paulownia_base(g)
CARDS.append(("DEC_PHOENIX", add_frame_safe(g)))
# 45: Paulownia Kasu 1
g = make_canvas('W')
draw_paulownia_base(g)
CARDS.append(("DEC_KASU1", add_frame_safe(g)))
# 46: Paulownia Kasu 2
g = make_canvas('W')
draw_paulownia_base(g)
paint(g, 5, 4, ["MM", "MM"])
CARDS.append(("DEC_KASU2", add_frame_safe(g)))
# 47: Paulownia Kasu 3 (Yellow tinted)
g = make_canvas('Y')
draw_paulownia_base(g)
CARDS.append(("DEC_KASU3", add_frame_safe(g)))

assert len(CARDS) == 48

ATLAS_PGT = []
ATLAS_PCT = []
for name, grid in CARDS:
    p, c = encode_card_16x24(grid, name)
    ATLAS_PGT.extend(p)
    ATLAS_PCT.extend(c)

assert len(ATLAS_PGT) == 48 * 48 and len(ATLAS_PCT) == 48 * 48

# === 16 STATIC TILES (0..15) ===
ST_PGT = []
ST_PCT = []
def add_st(b8, c8):
    ST_PGT.extend(b8)
    ST_PCT.extend(c8)

# 0: Dark-Green Japanese Tatami / Felt mat
add_st([0,0,0,0x10,0,0,0,0], [(0x02<<4)|0x0C]*8)
# 1: Black HUD blank
add_st([0]*8, [(0x0F<<4)|0x01]*8)
# 2: Top Gold Rail
add_st([0,0,0,0xFF,0xFF,0,0,0], [(0x01<<4)|0x01]*3 + [(0x0A<<4)|0x01]*2 + [(0x0C<<4)|0x0C]*3)
# 3: Bottom Gold Rail
add_st([0,0,0,0xFF,0xFF,0,0,0], [(0x0C<<4)|0x0C]*3 + [(0x0A<<4)|0x01]*2 + [(0x01<<4)|0x01]*3)

# 4..9: Traditional Crimson/Black Hanafuda Card Back (16x24 = 6 tiles!)
back_grid = []
for y in range(24):
    if y in (0, 23):
        back_grid.append("KKKKKKKKKKKKKKKK")
    elif y in (1, 22):
        back_grid.append("KrrrrrrrrrrrrrrK")
    elif y in (2, 21):
        back_grid.append("KrKKKKKKKKKKKKrK")
    else:
        back_grid.append("KrKrrrrrrrrrrKrK" if y % 2 == 0 else "KrKrKKKKKKKKrKrK")
bp, bc = encode_card_16x24(back_grid, "HANA_BACK")
ST_PGT.extend(bp)
ST_PCT.extend(bc)

# 10..15: Empty slot outlines & thin gold divider
add_st([0xAA,0,0,0,0,0,0,0], [(0x03<<4)|0x0C]*8) # 10: empty top
add_st([0,0,0,0,0,0,0,0], [(0x02<<4)|0x0C]*8)    # 11: empty mid
add_st([0,0,0,0,0,0,0xAA,0], [(0x03<<4)|0x0C]*8) # 12: empty bot
add_st([0,0,0,0xFF,0,0,0,0], [(0x0A<<4)|0x01]*8) # 13: gold divider
add_st([0]*8, [(0x0F<<4)|0x01]*8)                # 14: pad
add_st([0]*8, [(0x0F<<4)|0x01]*8)                # 15: pad
assert len(ST_PGT) == 16 * 8

# Sprites:
#   0..3: 16x24 Cursor Corners (TL, TR, BL, BR)
#   4:    Bright Yellow ▼ pointer (above field match or selected card)
#   5:    Bright Yellow ▲ pointer (below selected hand card)
SGT = []
def add_spr(b8): SGT.extend(b8)
add_spr([0xFC,0xFC,0xC0,0xC0,0xC0,0xC0,0x00,0x00]) # 0: TL
add_spr([0x3F,0x3F,0x03,0x03,0x03,0x03,0x00,0x00]) # 1: TR
add_spr([0x00,0x00,0xC0,0xC0,0xC0,0xC0,0xFC,0xFC]) # 2: BL
add_spr([0x00,0x00,0x03,0x03,0x03,0x03,0x3F,0x3F]) # 3: BR
add_spr([0xFF,0xFF,0x7E,0x3C,0x18,0x00,0x00,0x00]) # 4: ▼
add_spr([0x18,0x3C,0x7E,0xFF,0xFF,0x00,0x00,0x00]) # 5: ▲
while len(SGT) < 256: SGT.append(0)

with open(os.path.join(OUT_DIR, "hana_atlas_pgt.bin"), "wb") as f: f.write(bytes(ATLAS_PGT))
with open(os.path.join(OUT_DIR, "hana_atlas_pct.bin"), "wb") as f: f.write(bytes(ATLAS_PCT))
with open(os.path.join(OUT_DIR, "hana_static_pgt.bin"), "wb") as f: f.write(bytes(ST_PGT))
with open(os.path.join(OUT_DIR, "hana_static_pct.bin"), "wb") as f: f.write(bytes(ST_PCT))
with open(os.path.join(OUT_DIR, "hana_sgt.bin"), "wb") as f: f.write(bytes(SGT))

print(f"Generated ALL 48 unique 16x24 Hanafuda paintings! Atlas={len(ATLAS_PGT)}B PGT+{len(ATLAS_PCT)}B PCT, ZERO color clash!")
