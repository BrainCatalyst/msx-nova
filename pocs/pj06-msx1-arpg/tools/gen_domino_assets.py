#!/usr/bin/env python3
"""
Generate PJ06 #9-19 DOMINOES (Rev 2 — TRUE FULL-SIZE 32x16 Tabletop & 16x32 Hand Dominoes!)
MSX1 TMS9918A SCREEN 2 — ZERO Color Clash!

Every domino half is a full 16x16 pixels (2x2 tiles = 4x the pixel area of 8x8!), with:
  - Crisp 1px Jet Black rounded outer bevels on Emerald Green Baize & Dark Mahogany
  - Giant, museum-grade 3x3 / 4x4 bold Ebony pips on Bright Ivory (or Bright Gold for playable hand!)
  - Unbroken engraved center divider bar separating the two halves of every domino
  - Bold 16x8 '[L]' (Cyan) & '[R]' (Yellow-on-Red) Open-End badges + Gold serpentine elbows

VRAM Bank Tile Allocation (Zero Overlap, Leaves Slim Font Ranges 100% Free!):
  Bank 0 (Rows 0..7):
    0..15:    Chrome, Emerald Baize, Mahogany, Gold Elbows, 16x8 [L]/[R] badges
    16..43:   Horizontal LEFT-half 16x16 (pips 0..6, 4 tiles TL/TR/BL/BR each)
    44..71:   Horizontal RIGHT-half 16x16 (pips 0..6, 4 tiles TL/TR/BL/BR each)
    192..255: 60-Col Slim Font Rows 0 & 1
  Bank 1 (Rows 8..15):
    0..71:    Identical to Bank 0 (Chrome + Horizontal 32x16 Dominoes)
    128..141: Vertical Hand Row 15 TOP-CAP (TL/TR) Ivory White (pips 0..6)
    142..155: Vertical Hand Row 15 TOP-CAP (TL/TR) Bright Gold Playable (pips 0..6)
  Bank 2 (Rows 16..23):
    0..15:    Identical Chrome (Mahogany, Gold Rail, Dark Slate)
    16..29:   Vertical Hand Row 16 TOP-BOT (BL/BR + center divider) Ivory White
    30..43:   Vertical Hand Row 16 TOP-BOT (BL/BR + center divider) Bright Gold
    44..57:   Vertical Hand Row 17 BOT-TOP (TL/TR) Ivory White
    58..71:   Vertical Hand Row 17 BOT-TOP (TL/TR) Bright Gold
    72..85:   Vertical Hand Row 18 BOT-BOT (BL/BR + rounded bottom) Ivory White
    86..99:   Vertical Hand Row 18 BOT-BOT (BL/BR + rounded bottom) Bright Gold
    128..255: 60-Col Slim Font Rows 20, 21, 22, 23
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "domino_assets")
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

def make_tile(pgt_list, pct_list, b8, c8):
    assert len(b8) == 8 and len(c8) == 8
    pgt_list.extend(b8)
    pct_list.extend(c8)

# ============================================================================
# 1. Shared Chrome Tiles 0..15 (Bank 0, Bank 1, Bank 2)
# ============================================================================
CHR_PGT = []
CHR_PCT = []

make_tile(CHR_PGT, CHR_PCT, [0,0,0,0x10,0,0,0,0], [(C_DGRN<<4)|C_BLK]*8)  # 0: Dark Slate Backdrop
make_tile(CHR_PGT, CHR_PCT, [0]*8, [(C_WHT<<4)|C_BLK]*8)                  # 1: Solid Black
make_tile(CHR_PGT, CHR_PCT, [0,0,0,0xFF,0xFF,0,0,0], [(C_BLK<<4)|C_BLK]*3 + [(C_DYEL<<4)|C_BLK]*2 + [(C_BLK<<4)|C_BLK]*3) # 2: Thick Gold Rail
make_tile(CHR_PGT, CHR_PCT, [0,0,0,0xFF,0,0,0,0], [(C_DYEL<<4)|C_BLK]*8)  # 3: Thin Gold Divider
make_tile(CHR_PGT, CHR_PCT, [0,0x10,0,0,0,0x02,0,0], [(C_GRN<<4)|C_DGRN]*8) # 4: Emerald Baize Felt
make_tile(CHR_PGT, CHR_PCT, [0,0x22,0,0,0x08,0,0,0], [(C_DRED<<4)|C_BLK]*8) # 5: Dark Mahogany Rack

# 6: Compact-mode Up-Arrow Right-Badge half "↑]" (Yellow on Dark Red!)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    "..#..##.",
    ".###..#.",
    "#####.#.",
    "..#...#.",
    "..#..##.",
    "........",
    "........",
]), [(C_LYEL<<4)|C_DRED]*8)

# 7: Serpentine Gold Vertical Bar (centered 2px gold rail on Emerald Felt)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "...##...",
    "...##...",
    "...##...",
    "...##...",
    "...##...",
    "...##...",
    "...##...",
    "...##...",
]), [(C_LYEL<<4)|C_DGRN]*8)

# 8: Serpentine Elbow TR (col 30: from left row into vertical down)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    "........",
    "........",
    "#####...",
    "#####...",
    "...##...",
    "...##...",
    "...##...",
]), [(C_LYEL<<4)|C_DGRN]*8)

# 9: Serpentine Elbow BR (col 30: from vertical down into left row)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "...##...",
    "...##...",
    "...##...",
    "#####...",
    "#####...",
    "........",
    "........",
    "........",
]), [(C_LYEL<<4)|C_DGRN]*8)

# 10: Serpentine Elbow TL (col 1: from right row into vertical down)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    "........",
    "........",
    "...#####",
    "...#####",
    "...##...",
    "...##...",
    "...##...",
]), [(C_LYEL<<4)|C_DGRN]*8)

# 11: Serpentine Elbow BL (col 1: from vertical down into right row)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "...##...",
    "...##...",
    "...##...",
    "...#####",
    "...#####",
    "........",
    "........",
    "........",
]), [(C_LYEL<<4)|C_DGRN]*8)

# 12..13: 16x8 Bold Open-Left Badge "[L ↓]" (Cyan on Dark Blue!)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    ".##.#...",
    ".#..#...",
    ".#..#...",
    ".#..#...",
    ".##.####",
    "........",
    "........",
]), [(C_CYN<<4)|C_DBL]*8)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    "..#..##.",
    "..#...#.",
    "#####.#.",
    ".###..#.",
    "..#..##.",
    "........",
    "........",
]), [(C_CYN<<4)|C_DBL]*8)

# 14..15: 16x8 Bold Open-Right Badge "[R ↓]" (Bright Yellow on Dark Red!)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    ".##.###.",
    ".#..#..#",
    ".#..###.",
    ".#..#.#.",
    ".##.#..#",
    "........",
    "........",
]), [(C_LYEL<<4)|C_DRED]*8)
make_tile(CHR_PGT, CHR_PCT, rows_to_bits([
    "........",
    "..#..##.",
    "..#...#.",
    "#####.#.",
    ".###..#.",
    "..#..##.",
    "........",
    "........",
]), [(C_LYEL<<4)|C_DRED]*8)

assert len(CHR_PGT) == 16 * 8

# ============================================================================
# 2. Full-Size 16x16 Domino Half Canvas Builder!
#    Draws crisp 3x3 / 4x4 bold Ebony pips on Bright Ivory (or Bright Gold),
#    with rounded outer corners on Felt/Mahogany & engraved center divider!
# ============================================================================
def draw_pip_3x3(grid, cx, cy):
    """Draw a bold 3x3 solid pip centered at (cx, cy)."""
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grid[cy + dy][cx + dx] = '#'

def draw_pip_rect(grid, x0, y0, w, h):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            grid[y][x] = '#'

def draw_ace_4x4(grid):
    """Draw a bold rounded 4x4 Ace center pip at x=6..9, y=6..9 (dead center!)."""
    art = [
        ".##.",
        "####",
        "####",
        ".##.",
    ]
    for dy in range(4):
        for dx in range(4):
            if art[dy][dx] == '#':
                grid[6 + dy][6 + dx] = '#'

def draw_pips_16x16(grid, pip, vertical=False):
    """Draw ultra-legible bold pips inside the 12x12 inner canvas (x=2..13, y=2..13)."""
    if pip == 0:
        return
    elif pip == 1:
        draw_ace_4x4(grid)
    elif pip == 2:
        draw_pip_3x3(grid, 4, 4)
        draw_pip_3x3(grid, 11, 11)
    elif pip == 3:
        draw_pip_3x3(grid, 3, 3)
        draw_pip_rect(grid, 7, 7, 2, 2) # crisp 2x2 center so plenty of breathing room!
        draw_pip_3x3(grid, 12, 12)
        # Actually 3x3 at (3,3), (7..8,7..8) -> let's make center 2x2 or 3x3? Check gap:
        # (3,3) uses 2..4; center (7..8) uses 7..8 -> 2px gap! Even better: make 3 use (3,3), (7..8,7..8) -> let's make all 3 identical 3x3?
        # Wait: 2..4, 6..8, 11..13 -> 1px diagonal gap (super crisp!) Let's check!
    elif pip == 4:
        draw_pip_3x3(grid, 4, 4)
        draw_pip_3x3(grid, 11, 4)
        draw_pip_3x3(grid, 4, 11)
        draw_pip_3x3(grid, 11, 11)
    elif pip == 5:
        draw_pip_3x3(grid, 3, 3)
        draw_pip_3x3(grid, 12, 3)
        draw_pip_rect(grid, 7, 7, 2, 2)
        draw_pip_3x3(grid, 3, 12)
        draw_pip_3x3(grid, 12, 12)
    elif pip == 6:
        if not vertical:
            # Horizontal 6: 3 cols x 2 rows of bold 2x3 pips (exact symmetry around 7.5!)
            for x0 in (2, 7, 12):
                draw_pip_rect(grid, x0, 3, 2, 3)
                draw_pip_rect(grid, x0, 10, 2, 3)
        else:
            # Vertical 6: 2 cols x 3 rows of bold 3x2 pips (exact 90-deg transpose!)
            for y0 in (2, 7, 12):
                draw_pip_rect(grid, 3, y0, 3, 2)
                draw_pip_rect(grid, 10, y0, 3, 2)

def build_half_16x16_tiles(pip, mode, body_col, outer_bg):
    """
    Build 4 tiles (TL, TR, BL, BR) for one full-size 16x16 domino half!
    mode:
      'HL' = Horizontal Left Half  (rounded outer left edge, engraved center divider on x=15)
      'HR' = Horizontal Right Half (engraved center divider on x=0, rounded outer right edge)
      'VT' = Vertical Top Half     (rounded outer top edge, bold center divider on y=15)
      'VB' = Vertical Bottom Half  (clean below divider, rounded outer bottom edge)
    Returns [(TL_pgt, TL_pct), (TR_pgt, TR_pct), (BL_pgt, BL_pct), (BR_pgt, BR_pct)].
    """
    grid = [['.' for _ in range(16)] for _ in range(16)]
    is_vert = mode in ('VT', 'VB')

    # Draw pips first inside inner area
    if pip == 3:
        draw_pip_3x3(grid, 3, 3)
        draw_pip_rect(grid, 6, 6, 4, 4)
        # Clean rounded 4x4 or bold 3x3 center? Let's make 3 & 5 use bold 3x3 corners + crisp 2x2/rounded center!
        grid = [['.' for _ in range(16)] for _ in range(16)]
        draw_pip_3x3(grid, 3, 3)
        draw_ace_4x4(grid)
        draw_pip_3x3(grid, 12, 12)
    elif pip == 5:
        draw_pip_3x3(grid, 3, 3)
        draw_pip_3x3(grid, 12, 3)
        draw_ace_4x4(grid)
        draw_pip_3x3(grid, 3, 12)
        draw_pip_3x3(grid, 12, 12)
    else:
        draw_pips_16x16(grid, pip, vertical=is_vert)

    # Outer Black Frame & Engraved Center Divider Bar
    # Note: Scanlines with outer corners (y=0 or y=15) use (C_BLK << 4) | outer_bg so corners show felt/mahogany!
    # All inner scanlines use (C_BLK << 4) | body_col for pure crisp Black pips & borders on Ivory/Gold!
    row_bg_L = [body_col] * 16
    row_bg_R = [body_col] * 16

    if mode == 'HL':
        # Top border y=0 (rounded left corner at x=0)
        for x in range(1, 16): grid[0][x] = '#'
        row_bg_L[0] = outer_bg; row_bg_R[0] = outer_bg
        # Bottom border y=15 (rounded left corner at x=0)
        for x in range(1, 16): grid[15][x] = '#'
        row_bg_L[15] = outer_bg; row_bg_R[15] = outer_bg
        # Left outer vertical border x=0 (y=1..14)
        for y in range(1, 15): grid[y][0] = '#'
        # Engraved Center Divider Bar on x=15 (y=2..13, leaving 1px clean ivory top/bot bevel!)
        for y in range(2, 14): grid[y][15] = '#'
    elif mode == 'HR':
        # Top border y=0 (rounded right corner at x=15)
        for x in range(0, 15): grid[0][x] = '#'
        row_bg_L[0] = outer_bg; row_bg_R[0] = outer_bg
        # Bottom border y=15 (rounded right corner at x=15)
        for x in range(0, 15): grid[15][x] = '#'
        row_bg_L[15] = outer_bg; row_bg_R[15] = outer_bg
        # Right outer vertical border x=15 (y=1..14)
        for y in range(1, 15): grid[y][15] = '#'
        # Engraved Center Divider Bar mate on x=0 (y=2..13) — makes a sleek 2px center bar across halves!
        for y in range(2, 14): grid[y][0] = '#'
    elif mode == 'VT':
        # Top border y=0 (rounded top-left x=0 & top-right x=15 on Mahogany!)
        for x in range(1, 15): grid[0][x] = '#'
        row_bg_L[0] = outer_bg; row_bg_R[0] = outer_bg
        # Left & Right outer borders (y=1..15)
        for y in range(1, 16):
            grid[y][0] = '#'
            grid[y][15] = '#'
        # Engraved Horizontal Center Divider Bar at y=15 (x=2..13, plus edges at 0,15!)
        for x in range(2, 14): grid[15][x] = '#'
    elif mode == 'VB':
        # Top center divider mate at y=0 (x=2..13, plus edges at 0,15!)
        grid[0][0] = '#'; grid[0][15] = '#'
        for x in range(2, 14): grid[0][x] = '#'
        # Left & Right outer borders (y=1..14)
        for y in range(1, 15):
            grid[y][0] = '#'
            grid[y][15] = '#'
        # Bottom border y=15 (rounded bottom-left x=0 & bottom-right x=15 on Mahogany!)
        for x in range(1, 15): grid[15][x] = '#'
        row_bg_L[15] = outer_bg; row_bg_R[15] = outer_bg

    # Slice 16x16 into 4 x (8x8) tiles: TL, TR, BL, BR
    tiles = []
    for by in (0, 8):
        for bx in (0, 8):
            sub_rows = ["".join(grid[by + y][bx : bx + 8]) for y in range(8)]
            bg_arr = row_bg_L if bx == 0 else row_bg_R
            sub_cols = [(C_BLK << 4) | bg_arr[by + y] for y in range(8)]
            tiles.append((rows_to_bits(sub_rows), sub_cols))
    return tiles # [TL, TR, BL, BR]

# ============================================================================
# 3. Assemble Bank-Specific Binary Tables
# ============================================================================
# A) Bank 0 & Bank 1 base (tiles 0..71 = 72 tiles = 576B): Chrome (0..15) + Horiz HL (16..43) + Horiz HR (44..71)
B01_PGT = list(CHR_PGT)
B01_PCT = list(CHR_PCT)
for p in range(7):
    for b8, c8 in build_half_16x16_tiles(p, 'HL', C_WHT, C_DGRN):
        make_tile(B01_PGT, B01_PCT, b8, c8)
for p in range(7):
    for b8, c8 in build_half_16x16_tiles(p, 'HR', C_WHT, C_DGRN):
        make_tile(B01_PGT, B01_PCT, b8, c8)
assert len(B01_PGT) == 72 * 8

# B) Bank 1 Vertical Row 15 Top-Cap (tiles 128..155 = 28 tiles = 224B):
#    128..141 = VT TL/TR Ivory White, 142..155 = VT TL/TR Bright Gold Playable!
B1V_PGT = []
B1V_PCT = []
for body in (C_WHT, C_LYEL):
    for p in range(7):
        tl, tr, bl, br = build_half_16x16_tiles(p, 'VT', body, C_BLK)
        make_tile(B1V_PGT, B1V_PCT, tl[0], tl[1])
        make_tile(B1V_PGT, B1V_PCT, tr[0], tr[1])
assert len(B1V_PGT) == 28 * 8

# C) Bank 2 Vertical Hand Rows 16..18 (tiles 16..99 = 84 tiles = 672B):
#    16..29  = Row 16 VT BL/BR Ivory White
#    30..43  = Row 16 VT BL/BR Bright Gold
#    44..57  = Row 17 VB TL/TR Ivory White
#    58..71  = Row 17 VB TL/TR Bright Gold
#    72..85  = Row 18 VB BL/BR Ivory White
#    86..99  = Row 18 VB BL/BR Bright Gold
B2V_PGT = []
B2V_PCT = []
# Row 16: VT BL/BR
for body in (C_WHT, C_LYEL):
    for p in range(7):
        tl, tr, bl, br = build_half_16x16_tiles(p, 'VT', body, C_BLK)
        make_tile(B2V_PGT, B2V_PCT, bl[0], bl[1])
        make_tile(B2V_PGT, B2V_PCT, br[0], br[1])
# Row 17: VB TL/TR
for body in (C_WHT, C_LYEL):
    for p in range(7):
        tl, tr, bl, br = build_half_16x16_tiles(p, 'VB', body, C_BLK)
        make_tile(B2V_PGT, B2V_PCT, tl[0], tl[1])
        make_tile(B2V_PGT, B2V_PCT, tr[0], tr[1])
# Row 18: VB BL/BR
for body in (C_WHT, C_LYEL):
    for p in range(7):
        tl, tr, bl, br = build_half_16x16_tiles(p, 'VB', body, C_BLK)
        make_tile(B2V_PGT, B2V_PCT, bl[0], bl[1])
        make_tile(B2V_PGT, B2V_PCT, br[0], br[1])
assert len(B2V_PGT) == 84 * 8

# D) Sprites (SGT): Down Arrow '▼' (0)
SGT = []
SGT.extend(rows_to_bits([
    "........",
    ".######.",
    "..####..",
    "...##...",
    "...##...",
    "........",
    "........",
    "........",
]))
while len(SGT) < 256: SGT.append(0)

# Write binary assets
files = {
    "dm_b01_pgt.bin": B01_PGT,
    "dm_b01_pct.bin": B01_PCT,
    "dm_b1v_pgt.bin": B1V_PGT,
    "dm_b1v_pct.bin": B1V_PCT,
    "dm_b2v_pgt.bin": B2V_PGT,
    "dm_b2v_pct.bin": B2V_PCT,
    "dm_sgt.bin":     SGT,
}
for fn, data in files.items():
    with open(os.path.join(OUT_DIR, fn), "wb") as f:
        f.write(bytes(data))

print(f"Generated FULL-SIZE Dominoes assets: B01={len(B01_PGT)//8}t, B1V={len(B1V_PGT)//8}t, B2V={len(B2V_PGT)//8}t, total={sum(len(v) for v in files.values())}B")
