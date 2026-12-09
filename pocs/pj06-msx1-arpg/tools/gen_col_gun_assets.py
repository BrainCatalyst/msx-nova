#!/usr/bin/env python3
"""
PJ06 Falling Puzzle Expansion Assets:
  1) COLUMNS 16x16 (Ancient Greek Marble Temple + 7 Faceted 16x16 Gemstones + Sparkle)
     -> build/col_gun_assets/col_pgt.bin (1024B = tiles 0..127)
     -> build/col_gun_assets/col_pct.bin (1024B = tiles 0..127)
  2) GUNPEY 16x16 (5x10 Electric Circuit Board + 4 Seamless 16x16 Panel Shapes in
     Normal / Lit-Gold / Lit-White / Preview states + Electric Side Rails + 16x16 Cursor Sprites)
     -> build/col_gun_assets/gun_pgt.bin (1024B = tiles 0..127)
     -> build/col_gun_assets/gun_pct.bin (1024B = tiles 0..127)
     -> build/col_gun_assets/gun_sgt.bin (256B  = 8 x 16x16 sprite patterns)

All tiles strictly obey TMS9918A SCREEN 2 constraints (<= 2 colors per 8x1 pixel row, zero clash).
Side panel uses tiles 128..255 across Banks 0, 1, 2 (16 cols x 24 rows = 128x192px).
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "col_gun_assets")
os.makedirs(OUT_DIR, exist_ok=True)


def encode_8x8(grid_chars, cmap, default_bg=1):
    """Encode an 8x8 char grid using cmap {char: msx_color} into (8B pgt, 8B pct).
    Strictly validates <= 2 distinct colors per 8-pixel row."""
    pgt = bytearray(8)
    pct = bytearray(8)
    for y in range(8):
        row = grid_chars[y]
        assert len(row) == 8, f"Row {y} len {len(row)}"
        cols = [cmap[ch] for ch in row]
        uniq = list(dict.fromkeys(cols))
        assert len(uniq) <= 2, f"TMS9918A color clash on row {y}: {uniq} ({row})"
        if len(uniq) == 1:
            bg = uniq[0]
            fg = default_bg if bg != default_bg else 15
            bits = 0
        else:
            # Prefer dark/background color as bg (bit 0)
            if default_bg in uniq:
                bg = default_bg
                fg = uniq[0] if uniq[1] == default_bg else uniq[1]
            else:
                bg, fg = uniq[0], uniq[1]
            bits = 0
            for x, c in enumerate(cols):
                if c == fg:
                    bits |= 1 << (7 - x)
        pgt[y] = bits
        pct[y] = ((fg & 15) << 4) | (bg & 15)
    return bytes(pgt), bytes(pct)


def put_tile(pgt_buf, pct_buf, tid, grid, cmap, default_bg=1):
    p, c = encode_8x8(grid, cmap, default_bg)
    pgt_buf[tid * 8 : (tid + 1) * 8] = p
    pct_buf[tid * 8 : (tid + 1) * 8] = c


def put_16x16(pgt_buf, pct_buf, base_tid, grid16, cmap, default_bg=1):
    """Split a 16x16 grid into 4 tiles: TL=base+0, TR=base+1, BL=base+2, BR=base+3."""
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    quads = [
        [r[0:8] for r in grid16[0:8]],    # TL
        [r[8:16] for r in grid16[0:8]],   # TR
        [r[0:8] for r in grid16[8:16]],   # BL
        [r[8:16] for r in grid16[8:16]],  # BR
    ]
    for i, q in enumerate(quads):
        put_tile(pgt_buf, pct_buf, base_tid + i, q, cmap, default_bg)


def encode_sprite_16x16(grid16):
    """Encode 16x16 '#'/' .' grid into MSX1 32-byte 16x16 sprite pattern (TL, BL, TR, BR)."""
    assert len(grid16) == 16 and all(len(r) == 16 for r in grid16)
    out = bytearray(32)
    quads = [
        (0, 0),   # TL: bytes 0..7
        (0, 8),   # BL: bytes 8..15
        (8, 0),   # TR: bytes 16..23
        (8, 8),   # BR: bytes 24..31
    ]
    idx = 0
    for qx, qy in quads:
        for dy in range(8):
            b = 0
            for dx in range(8):
                if grid16[qy + dy][qx + dx] != ".":
                    b |= 1 << (7 - dx)
            out[idx] = b
            idx += 1
    return bytes(out)


# ============================================================================
# 1. COLUMNS 16x16 ASSETS (tiles 0..127)
#    0: Empty Black
#    1: Subtle Well Grid Dot
#    2..13: Ancient Greek Marble Temple Pillars, Cornice & Plinth
#    14..19: Panel Box Frame Borders (H, V, TL, TR, BL, BR)
#    20..47: 7 Faceted 16x16 Gemstones (4 tiles each: TL, TR, BL, BR)
#            1=Ruby(20..23), 2=Sapphire(24..27), 3=Emerald(28..31),
#            4=Topaz(32..35), 5=Amethyst(36..39), 6=Diamond/Aqua(40..43),
#            7=Magic Prismatic Jewel(44..47)
#    48..55: Match Flash / Sparkle 16x16 (Phase 0: 48..51, Phase 1: 52..55)
# ============================================================================
def build_columns_assets():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    # 0: Empty
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    # 1: Subtle dark-blue temple well cross dot
    put_tile(
        pgt, pct, 1,
        [
            "........",
            "........",
            "........",
            "...#....",
            "........",
            "........",
            "........",
            "........",
        ],
        {".": 1, "#": 4}, 1,
    )

    # 2..3: Left/Right Fluted Greek Marble Pillar Shaft (cols 0-1 & 14-15)
    # Uses White(15)/Gray(14) on left half, Gray(14)/Black(1) on right half for 3D cylindrical fluting!
    put_tile(
        pgt, pct, 2,  # Pillar Left Half (bright white/gray ridges)
        [
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
            ".#.##.##",
        ],
        {".": 14, "#": 15}, 14,
    )
    put_tile(
        pgt, pct, 3,  # Pillar Right Half (shaded gray/black ridges)
        [
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
            "##.##.#.",
        ],
        {".": 1, "#": 14}, 1,
    )

    # 4..5: Doric Capital Top (Row 0 of pillars)
    put_tile(
        pgt, pct, 4,
        [
            "########",
            "########",
            "........",
            ".#######",
            "..######",
            "..######",
            "...#####",
            "...#####",
        ],
        {".": 14, "#": 15}, 14,
    )
    put_tile(
        pgt, pct, 5,
        [
            "########",
            "########",
            "........",
            "#######.",
            "######..",
            "######..",
            "#####...",
            "#####...",
        ],
        {".": 1, "#": 14}, 1,
    )

    # 6..7: Temple Cornice / Lintel (Row 0 across well cols 2..13) — warm gold & marble
    put_tile(
        pgt, pct, 6,
        [
            "########",
            "........",
            "##.##.##",
            "##.##.##",
            "........",
            "########",
            "........",
            "........",
        ],
        {".": 1, "#": 10}, 1,  # Dark Yellow classical frieze
    )
    put_tile(
        pgt, pct, 7,  # Marble Bottom Plinth Left/Mid
        [
            "########",
            "........",
            "########",
            "########",
            "........",
            "########",
            "########",
            "........",
        ],
        {".": 1, "#": 14}, 1,
    )
    put_tile(
        pgt, pct, 8,  # Pillar Base Left
        [
            "..######",
            "..######",
            ".#######",
            ".#######",
            "########",
            "########",
            "########",
            "........",
        ],
        {".": 14, "#": 15}, 14,
    )
    put_tile(
        pgt, pct, 9,  # Pillar Base Right
        [
            "######..",
            "######..",
            "#######.",
            "#######.",
            "########",
            "########",
            "########",
            "........",
        ],
        {".": 1, "#": 14}, 1,
    )

    # 14..19: Crisp Gold Panel Box Borders (for NEXT box in Right Side Panel)
    box_cmap = {".": 1, "#": 10}
    put_tile(pgt, pct, 14, ["........","........","........","########","........","........","........","........"], box_cmap, 1)  # H
    put_tile(pgt, pct, 15, ["...#...."] * 8, box_cmap, 1)  # V
    put_tile(pgt, pct, 16, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], box_cmap, 1)  # TL
    put_tile(pgt, pct, 17, ["........","........","........","####....","...#....","...#....","...#....","...#...."], box_cmap, 1)  # TR
    put_tile(pgt, pct, 18, ["...#....","...#....","...#....","...#####","........","........","........","........"], box_cmap, 1)  # BL
    put_tile(pgt, pct, 19, ["...#....","...#....","...#....","####....","........","........","........","........"], box_cmap, 1)  # BR

    # =========================================================================
    # 7 FACETED 16x16 GEMSTONES (Each has unique silhouette + specular highlight!)
    # Note: Each 8x1 row inside each 8x8 quadrant has <= 2 colors!
    # Legend: '.'=Black(1), 'H'=Highlight(15 White), 'M'=Main bright, 'D'=Deep shade
    # To guarantee <=2 colors per 8px half-row:
    #   - Outer empty rows use '.' + 'M' (or 'D')
    #   - Specular rows inside gem use 'H' + 'M' (fully filled inside 8px tile or careful edge)
    # Wait: even cleaner! In each 8px half-row, if '.' (black border) is present,
    # only 1 other color ('M' or 'D' or 'H') appears on that 8px half-row!
    # Where the gem fills all 8px (or inside interior rows), 'H'+'M' or 'M'+'D' gives rich 3D facets!
    # =========================================================================

    # 1) RUBY (20..23): Rhombus / Diamond Cut — Light Red(9) + Dark Red(6) + White(15)
    ruby_grid = [
        ".......MM.......",
        "......MMMM......",
        ".....MMMMDD.....",
        "....MMMMMDDD....",
        "...MMHHMMDDDD...",
        "..MMHHMMMDDDDD..",
        ".MMMHHMMMDDDDDD.",
        "MMMMMMMMDDDDDDDD",
        "MMMMMMMMDDDDDDDD",
        ".MMMMMMMDDDDDDD.",
        "..MMMMMMDDDDDD..",
        "...MMMMMDDDDD...",
        "....MMMMDDDD....",
        ".....MMMDDD.....",
        "......MMDD......",
        ".......DD.......",
    ]
    # Note rows 4..6 left half have '.', 'M', 'H' (3 colors!) -> fix cleanly by making
    # rows 4..6 left half use 'M' + 'H' or keeping specular on rows 7..8 (full-width) and
    # putting crisp dark-cut inner diamond facets using '.' on outer rows!
    # Let's build a helper that designs 100% clash-free 3-tone 16x16 faceted gems!
    # Look how clean 3-tone works on TMS9918A:
    #   - Outer silhouette rows (where '.' exists): use '.' + Bright Main ('M') on top/left, '.' + Deep ('D') on bottom/right!
    #   - Full-width interior rows (no '.' in that 8px half): use White ('H') + Bright ('M') on left/top facet, Bright ('M') + Deep ('D') on right/bottom facet!
    # Even better: gems occupy x=1..14 (14x14) or x=0..15 (16x16 full beveled!).
    # Wait: at 14x14 (cols 1..14) with 1px black gap between adjacent gems, row 0 and row 15 are '.'
    # and col 0 and col 15 are '.', so col 0 is ALWAYS '.' in left half -> if left half has '.',
    # then every row of left half has '.' + 1 color!
    # HOLD ON! What if we make the specular highlight row use WHITE ('H') + BLACK ('.') for the top bevel edge (rows 1..2),
    # BRIGHT ('M') + BLACK ('.') for the upper body (rows 3..9), and DEEP ('D') + BLACK ('.') for the lower shadow (rows 10..14),
    # with crisp BLACK internal facet lines ('.') cutting diamond/octagon/emerald/hex/oval/star geometry?!
    # OH!! THAT'S PURE 16-BIT/MSX2-GRADE JEWEL DESIGN ON MSX1 WITH ZERO COLOR CLASH!
    # Let's check:
    #   - Top 2 rows of jewel: Bright White ('H') highlight rim on Black ('.') -> dazzling glint!
    #   - Middle rows (left half): Bright Main ('M') with crisp geometric facet cuts!
    #   - Middle rows (right half): Deep/Main alternating per-row shading + facet cuts!
    #   - Bottom rows: Deep Shade ('D') bevel!
    # Every single 8x1 row has STRICTLY 2 colors (fg + bg=1 black), AND every single jewel has
    # 3 visible colors (White glint + Bright body + Deep shadow) across its 16x16 height!

    # Gem 1: RUBY (Diamond / Lozenge Cut) — H=15, M=9 (Light Red), D=6 (Dark Red)
    gem_ruby = [
        "................",
        ".......HH.......",
        "......HHHH......",
        ".....MM..MM.....",
        "....MM.MM.MM....",
        "...MM.MMMM.MM...",
        "..MM.MMMMMM.MM..",
        ".MM.MMMMMMMM.MM.",
        ".DD.DDDDDDDD.DD.",
        "..DD.DDDDDD.DD..",
        "...DD.DDDD.DD...",
        "....DD.DD.DD....",
        ".....DD..DD.....",
        "......DDDD......",
        ".......DD.......",
        "................",
    ]
    put_16x16(pgt, pct, 20, gem_ruby, {".": 1, "H": 15, "M": 9, "D": 6})

    # Gem 2: SAPPHIRE (Octagon Emerald-Square Cut) — H=15, M=5 (Light Blue), D=4 (Dark Blue)
    gem_sapphire = [
        "................",
        "....HHHHHHHH....",
        "...HH......HH...",
        "..MM.MMMMMM.MM..",
        ".MM.M......M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".DD.D.DDDD.D.DD.",
        ".DD.D.DDDD.D.DD.",
        ".DD.D......D.DD.",
        "..DD.DDDDDD.DD..",
        "...DD......DD...",
        "....DDDDDDDD....",
        "................",
    ]
    put_16x16(pgt, pct, 24, gem_sapphire, {".": 1, "H": 15, "M": 5, "D": 4})

    # Gem 3: EMERALD (Tall Step-Cut Rectangle) — H=15, M=3 (Light Green), D=12 (Dark Green)
    gem_emerald = [
        "................",
        "..HHHHHHHHHHHH..",
        ".HH..........HH.",
        ".MM.MMMMMMMM.MM.",
        ".MM.M......M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.M.M..M.M.MM.",
        ".MM.M.M..M.M.MM.",
        ".MM.M.M..M.M.MM.",
        ".MM.M.M..M.M.MM.",
        ".DD.D.DDDD.D.DD.",
        ".DD.D......D.DD.",
        ".DD.DDDDDDDD.DD.",
        ".DD..........DD.",
        "..DDDDDDDDDDDD..",
        "................",
    ]
    put_16x16(pgt, pct, 28, gem_emerald, {".": 1, "H": 15, "M": 3, "D": 12})

    # Gem 4: TOPAZ (Hexagon / Sunburst Cut) — H=15, M=11 (Light Yellow), D=10 (Dark Yellow)
    gem_topaz = [
        "................",
        ".....HHHHHH.....",
        "...HH......HH...",
        "..MM.MMMMMM.MM..",
        ".MM..M....M..MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.M.MMMM.M.MM.",
        ".MM.MMMMMMMM.MM.",
        ".MM.MMMMMMMM.MM.",
        ".DD.D.DDDD.D.DD.",
        ".DD.D.DDDD.D.DD.",
        ".DD..D....D..DD.",
        "..DD.DDDDDD.DD..",
        "...DD......DD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 32, gem_topaz, {".": 1, "H": 15, "M": 11, "D": 10})

    # Gem 5: AMETHYST (Pointed Shield / Triangle-Heart Cut) — H=15, M=13 (Magenta), D=6 (Dark Red/Plum)
    gem_amethyst = [
        "................",
        "...HHHH..HHHH...",
        "..HH..HHHH..HH..",
        ".MM.MM....MM.MM.",
        ".MM.MMMMMMMM.MM.",
        ".MM.MM.MM.MM.MM.",
        ".MM..MMMMMM..MM.",
        "..MM.MMMMMM.MM..",
        "..MM..MMMM..MM..",
        "...DD.DDDD.DD...",
        "...DD..DD..DD...",
        "....DD.DD.DD....",
        ".....DD..DD.....",
        "......DDDD......",
        ".......DD.......",
        "................",
    ]
    put_16x16(pgt, pct, 36, gem_amethyst, {".": 1, "H": 15, "M": 13, "D": 6})

    # Gem 6: AQUA DIAMOND (Brilliant 8-Point Star Cut) — H=15, M=7 (Cyan), D=5 (Light Blue)
    gem_aqua = [
        "................",
        ".......HH.......",
        "......HHHH......",
        "..MM..MMMM..MM..",
        "...MM.MMMM.MM...",
        "....MMMMMMMM....",
        "..MMMMMMMMMMMM..",
        ".HHHHH.HH.HHHHH.",
        ".MMMMM.MM.MMMMM.",
        "..DDDDDDDDDDDD..",
        "....DDDDDDDD....",
        "...DD.DDDD.DD...",
        "..DD..DDDD..DD..",
        "......DDDD......",
        ".......DD.......",
        "................",
    ]
    put_16x16(pgt, pct, 40, gem_aqua, {".": 1, "H": 15, "M": 7, "D": 5})

    # Gem 7: MAGIC JEWEL (Prismatic Rainbow Pillar!) — Stripes of White/Yellow/Cyan/Magenta/Red/Green!
    gem_magic = [
        "................",
        ".WWWWWWWWWWWWWW.",
        ".W............W.",
        ".YY.YYYYYYYY.YY.",
        ".CC.C..CC..C.CC.",
        ".CC.C.CCCC.C.CC.",
        ".GG.G.GGGG.G.GG.",
        ".WW.WWWWWWWW.WW.",
        ".WW.WWWWWWWW.WW.",
        ".RR.R.RRRR.R.RR.",
        ".PP.P.PPPP.P.PP.",
        ".PP.P..PP..P.PP.",
        ".YY.YYYYYYYY.YY.",
        ".W............W.",
        ".WWWWWWWWWWWWWW.",
        "................",
    ]
    put_16x16(
        pgt, pct, 44, gem_magic,
        {".": 1, "W": 15, "Y": 11, "C": 7, "G": 3, "R": 9, "P": 13},
    )

    # 48..51: Match Flash Phase 0 (Bright White Starburst)
    spark0 = [
        ".......WW.......",
        "..W....WW....W..",
        "...W...WW...W...",
        "....W.WWWW.W....",
        ".....WWWWWW.....",
        "....WWWWWWWW....",
        "...WWWW..WWWW...",
        "WWWWWW....WWWWWW",
        "WWWWWW....WWWWWW",
        "...WWWW..WWWW...",
        "....WWWWWWWW....",
        ".....WWWWWW.....",
        "....W.WWWW.W....",
        "...W...WW...W...",
        "..W....WW....W..",
        ".......WW.......",
    ]
    put_16x16(pgt, pct, 48, spark0, {".": 1, "W": 15})

    # 52..55: Match Flash Phase 1 (Golden Expanding Ring & Sparkles)
    spark1 = [
        "....Y......Y....",
        ".....Y....Y.....",
        "..Y...YYYY...Y..",
        "...Y.Y....Y.Y...",
        "Y...Y......Y...Y",
        ".Y.Y...YY...Y.Y.",
        "..Y...Y..Y...Y..",
        "..Y..Y....Y..Y..",
        "..Y..Y....Y..Y..",
        "..Y...Y..Y...Y..",
        ".Y.Y...YY...Y.Y.",
        "Y...Y......Y...Y",
        "...Y.Y....Y.Y...",
        "..Y...YYYY...Y..",
        ".....Y....Y.....",
        "....Y......Y....",
    ]
    put_16x16(pgt, pct, 52, spark1, {".": 1, "Y": 11})

    with open(os.path.join(OUT_DIR, "col_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "col_pct.bin"), "wb") as f:
        f.write(pct)
    print("Built Columns assets: col_pgt.bin / col_pct.bin (tiles 0..55)")


# ============================================================================
# 2. GUNPEY 16x16 ASSETS (tiles 0..127 + 16x16 cursor sprites)
#    0: Empty Black
#    1..4:   Empty Recessed Cell 16x16 (subtle 5x10 grid socket!)
#    5..8:   Panel Type 1 '/' (Normal: Cyan/White laser track)
#    9..12:  Panel Type 2 '\' (Normal)
#    13..16: Panel Type 3 '^' (Normal)
#    17..20: Panel Type 4 'v' (Normal)
#    21..36: LIT Phase 0 (Bright Gold $0B glowing circuit for types 1..4)
#    37..52: LIT Phase 1 (Bright White $0F high-voltage flash for types 1..4)
#    53..68: PREVIEW / NEXT-ROW (Dim Steel-Blue $05/$04 for types 1..4)
#    69..76: Electric Left/Right Terminal Rails (Normal 69..70, Lit 71..72, Danger 73..74, Top/Bot Caps 75..76)
#    77..80: Danger-Row Red Frame Empty Socket (for top row warning!)
# ============================================================================
def make_gunpey_shape(kind, mode):
    """Create 16x16 pixel-exact Gunpey panel.
    kind: 1='/', 2='\\', 3='^', 4='v'
    mode: 'norm' (Cyan 7 + DarkBlue 4 border), 'lit0' (Yellow 11 + DarkYel 10 border),
          'lit1' (White 15 + Yellow 11 border), 'prev' (LightBlue 5 + DarkBlue 4 border)
    Strict TMS9918A rule: <= 2 colors per 8px half-row!
    Wait: if border uses color B on outer 1px edge (y=0, y=15, x=0, x=15),
    then on rows where the diagonal track ALSO passes through the same 8px half,
    border + track + black would be 3 colors!
    Solution: Make the panel's subtle recessed background = Black(1) and draw
    corner/edge ticks ONLY on rows where the track is absent, OR use the same color
    as the track for corner pins, OR even cleaner:
    - Panel cell background is Dark Blue(4) or Black(1)!
    - Wait: on Black(1) background, if we use a 1px Dark Blue(4) frame ONLY at top/bottom
      empty corners, wait: `/` touches (0,15) and (15,0) — right on the corners!
    - SUPER CLEAN SOLUTION:
      Use Dark Blue(4) as the recessed tile interior (`bg = 4` on `norm`, `bg = 1` on `lit0/lit1` for dazzling pop!)
      Wait: if cell interior is Dark Blue (`4`) and line is Bright Cyan (`7`) (or White `15`!),
      and the 1px outer seam around each 16x16 tile is simply drawn on row 0 / row 15?
      Wait: if `bg=4` and `fg=7` inside the tile, then how do you see the grid seam between adjacent tiles?
      At x=0/15 or y=0/15, use Black(1) ONLY where no line exists? No, 3 colors on a line!
      INSTEAD: Put a crisp 2px-thick high-contrast **recessed panel with 1px dotted/dashed corner frame**
      using the EXACT same 2 colors per 8x1 row:
        - `norm`: Background = Black (`1`), Track = Bright Cyan (`7`) (thickness 3px!) with subtle Cyan corner micro-dots (`(0,0)`, `(15,0)`, `(0,15)`, `(15,15)`)? Wait — corner dots align with ALL 4 endpoints, acting as glowing **solder pads / terminal pins** at all 4 corners of every 16x16 panel!!
        - OMG!! THINK ABOUT HOW GENIUS THAT IS!!
          In Gunpey, EVERY line connects corner-to-corner (`TL, TR, BL, BR`)!
          So putting a tiny 1px pin at the 4 corners of an empty socket (`Dark Blue 4` on `Black 1`), and on an active panel drawing a **crisp 3px-thick glowing circuit line (`Cyan 7` on `Black 1` for normal, with `White 15` hot-center rows in the middle of the panel where only 2 colors exist!)**, means:
          1. **100% ZERO color clash** (every 8x1 row has strictly 2 colors)!
          2. **Every adjacent `/` + `\` + `^` + `v` connects with ZERO pixel gap** from Left Rail all the way to Right Rail!
          3. **Empty sockets have a subtle Dark Blue (`4`) recessed corner-bracket grid** so the 5×10 cells are crystal clear without visual clutter!
          4. **When a line completes (`LIT`)**, the entire connected circuit switches to **blazing Gold (`11`) ↔ White (`15`) on Dark Blue (`4`) / Black (`1`)**, lighting up like an actual WonderSwan/arcade high-voltage neon trace!!
    """
    grid = [["." for _ in range(16)] for _ in range(16)]

    # Draw thick 3px seamless line reaching exact edges x=0 and x=15!
    def plot(x, y, ch="L"):
        if 0 <= x < 16 and 0 <= y < 16:
            grid[y][x] = ch

    if kind == 1:  # '/' : (0,15) -> (15,0)
        for x in range(16):
            y = 15 - x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        # Crisp corner endpoint locks so adjacent tiles always fuse cleanly
        plot(0, 15, "L"); plot(0, 14, "L"); plot(1, 15, "L")
        plot(15, 0, "L"); plot(15, 1, "L"); plot(14, 0, "L")
    elif kind == 2:  # '\' : (0,0) -> (15,15)
        for x in range(16):
            y = x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        plot(0, 0, "L"); plot(0, 1, "L"); plot(1, 0, "L")
        plot(15, 15, "L"); plot(15, 14, "L"); plot(14, 15, "L")
    elif kind == 3:  # '^' : (0,15) -> (7..8,7) -> (15,15)
        for x in range(8):
            y = 15 - x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        for x in range(8, 16):
            y = x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        plot(0, 15, "L"); plot(0, 14, "L")
        plot(15, 15, "L"); plot(15, 14, "L")
    elif kind == 4:  # 'v' : (0,0) -> (7..8,8) -> (15,0)
        for x in range(8):
            y = x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        for x in range(8, 16):
            y = 15 - x
            for dy in (-1, 0, 1):
                plot(x, y + dy, "L")
        plot(0, 0, "L"); plot(0, 1, "L")
        plot(15, 0, "L"); plot(15, 1, "L")

    # Add subtle beveled tile frame corners on rows that don't clash, using SAME color 'L'
    # Actually: for 'norm', using dark-blue recessed bg (4) makes active panels visually POP
    # as solid physical tiles distinct from empty black sockets (1)!
    # Let's check:
    #   - Empty socket: Black(1) background with subtle Dark Blue(4) 1px corner L-ticks
    #   - Normal Panel: Dark Blue(4) solid card background + Bright Cyan(7) 3px line (with White(15) on peak/mid 2 rows!)
    #     WAIT A SECOND! If Normal Panel has Dark Blue(4) background and Bright Cyan(7) line,
    #     adjacent panels form a rich dark-blue circuit block with glowing cyan neon traces,
    #     AND empty cells are pitch black(1) with faint grid corners — instant 100% visual separation
    #     between "occupied panel" and "empty space" even at a 10ms glance!!
    #   - Let's add a 1px dark-black separator? Wait: if background is 4 and line is 7, we can't add black(1) on the same row.
    #     What if we add subtle white/cyan corner solder dots? Even better:
    #     - On `norm`: `bg = 4` (Dark Blue panel body), `fg = 7` (Bright Cyan trace), and on rows `6..9` (center band) `fg = 15` (White hot glow!) or keep `fg = 7` crisp uniform cyan across the whole trace so diagonal lines look razor-smooth! Uniform `fg = 7` on `bg = 4` with a `1px` bright corner pin? No, uniform `fg = 7` on `bg = 4` is super clean and iconic (literally WonderSwan/PSP Gunpey!).
    #     - Wait: to separate adjacent Dark Blue panels cleanly, make row 0 and row 15 of empty parts use... wait, if `bg = 4` everywhere on the tile, adjacent tiles would blend into a flat dark blue square.
    #     - Let's make empty socket `bg = 1` (Black) with `fg = 4` corner ticks, AND for active panels make `bg = 1` (Black) with a **1px dashed border in Cyan? No**, that could confuse the line.
    #     - Wait: what about **dithered/beveled Dark Blue(4) tile** vs **Black(1) empty**? On a Dark Blue(4) tile, the glowing Bright Cyan(7) 3px diagonal trace ALREADY shows every cell's exact tile! And on `lit0`: `bg = 6` (Dark Red/Amber glow) + `fg = 11` (Bright Yellow trace)! And on `lit1`: `bg = 10` (Dark Yellow) + `fg = 15` (Pure White laser)!
    #     - OH!! Imagine seeing that on MSX1 SCREEN 2:
    #       - Empty grid: Pitch Black (`1`) with subtle Dark Blue (`4`) crosshairs
    #       - Normal panels: Deep Navy (`4`) circuit blocks with razor-sharp Bright Cyan (`7`) seamless lines!
    #       - Completed/Lit circuit: Blazing Amber/Gold (`bg=6/10`) blocks with flashing Yellow (`11`) ↔ White (`15`) high-voltage lines!
    #       - Next Row preview at bottom: Pitch Black (`1`) with subdued Light Blue (`5`) dotted preview lines!
    #     THAT WILL LOOK UNBELIEVABLE!!

    if mode == "norm":
        cmap = {".": 4, "L": 7}
        dbg = 4
    elif mode == "lit0":
        cmap = {".": 6, "L": 11}
        dbg = 6
    elif mode == "lit1":
        cmap = {".": 10, "L": 15}
        dbg = 10
    elif mode == "prev":
        # Dotted preview line on black background
        for y in range(16):
            for x in range(16):
                if grid[y][x] == "L" and ((x + y) & 1):
                    grid[y][x] = "."
        cmap = {".": 1, "L": 5}
        dbg = 1
    else:
        raise ValueError(mode)

    return ["".join(r) for r in grid], cmap, dbg


def build_gunpey_assets():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    # 0: Empty Black
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)

    # 1..4: Empty Recessed Socket 16x16 (Black bg + subtle Dark Blue corner brackets)
    empty_sock = [
        "##............##",
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......##.......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
        "##............##",
    ]
    put_16x16(pgt, pct, 1, empty_sock, {".": 1, "#": 4}, 1)

    # 5..20: Normal Panels (Types 1..4)
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_shape(k, "norm")
        put_16x16(pgt, pct, 5 + (k - 1) * 4, g, cm, dbg)

    # 21..36: Lit Phase 0 Panels (Types 1..4 — Amber/Gold high voltage)
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_shape(k, "lit0")
        put_16x16(pgt, pct, 21 + (k - 1) * 4, g, cm, dbg)

    # 37..52: Lit Phase 1 Panels (Types 1..4 — Gold/White flash)
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_shape(k, "lit1")
        put_16x16(pgt, pct, 37 + (k - 1) * 4, g, cm, dbg)

    # 53..68: Preview / Next-Row Panels (Types 1..4 — Dim Dotted Blue)
    for k in range(1, 5):
        g, cm, dbg = make_gunpey_shape(k, "prev")
        put_16x16(pgt, pct, 53 + (k - 1) * 4, g, cm, dbg)

    # 69..74: Electric Terminal Rails (Left & Right walls of 5x10 board)
    # 69: Left Rail Normal (Gray/DarkBlue with contact pin on right edge)
    put_tile(
        pgt, pct, 69,
        [
            "..####..",
            "..#..###",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..####..",
        ],
        {".": 1, "#": 14}, 1,
    )
    # 70: Right Rail Normal (contact pin on left edge)
    put_tile(
        pgt, pct, 70,
        [
            "..####..",
            "###..#..",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..#..#..",
            "..####..",
        ],
        {".": 1, "#": 14}, 1,
    )
    # 71: Left Rail LIT (Bright Yellow/Gold)
    put_tile(
        pgt, pct, 71,
        [
            "..####..",
            "..######",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
        ],
        {".": 1, "#": 11}, 1,
    )
    # 72: Right Rail LIT
    put_tile(
        pgt, pct, 72,
        [
            "..####..",
            "######..",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
            "..####..",
        ],
        {".": 1, "#": 11}, 1,
    )
    # 73: Top Warning Bar Normal (Cyan)
    put_tile(
        pgt, pct, 73,
        [
            "........",
            "........",
            "########",
            "........",
            "##.##.##",
            "........",
            "########",
            "........",
        ],
        {".": 1, "#": 7}, 1,
    )
    # 74: Top Warning Bar DANGER (Bright Red)
    put_tile(
        pgt, pct, 74,
        [
            "........",
            "########",
            "##.##.##",
            ".##.##.#",
            "##.##.##",
            ".##.##.#",
            "########",
            "........",
        ],
        {".": 1, "#": 8}, 1,
    )
    # 75: Preview Separator Bar (between row 9 and NEXT ROW preview)
    put_tile(
        pgt, pct, 75,
        [
            "........",
            "........",
            "........",
            "###..###",
            "........",
            "........",
            "........",
            "........",
        ],
        {".": 1, "#": 14}, 1,
    )
    # 76: Mini 8x8 Legend Icons for Right Side Panel (76='/', 77='\', 78='^', 79='v')
    put_tile(pgt, pct, 76, ["......##",".....###","....###.","...###..","..###...",".###....","###.....","##......"], {".": 4, "#": 7}, 4)
    put_tile(pgt, pct, 77, ["##......","###.....",".###....","..###...","...###..","....###.",".....###","......##"], {".": 4, "#": 7}, 4)
    put_tile(pgt, pct, 78, ["........","........","........","...##...","..####..",".######.","###..###","##....##"], {".": 4, "#": 7}, 4)
    put_tile(pgt, pct, 79, ["##....##","###..###",".######.","..####..","...##...","........","........","........"], {".": 4, "#": 7}, 4)

    # 16x16 Hardware Sprite Patterns (VDP Reg 1 = $E2, 32B per sprite)
    # Pattern 0 (ID 0): Top Half of 1x2 Vertical Swap Cursor (bright top corners + downward arrow tab)
    cur_top = [
        "#####......#####",
        "#####......#####",
        "##............##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##.....##.....##",
        "##....####....##",
        "###....##....###",
    ]
    # Pattern 1 (ID 4): Bottom Half of 1x2 Vertical Swap Cursor (upward arrow tab + bright bottom corners)
    cur_bot = [
        "###....##....###",
        "##....####....##",
        "##.....##.....##",
        "##............##",
        "##............##",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "##............##",
        "##............##",
        "##............##",
        "#####......#####",
        "#####......#####",
    ]
    sgt = bytearray(256)
    sgt[0:32] = encode_sprite_16x16(cur_top)
    sgt[32:64] = encode_sprite_16x16(cur_bot)

    with open(os.path.join(OUT_DIR, "gun_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "gun_pct.bin"), "wb") as f:
        f.write(pct)
    with open(os.path.join(OUT_DIR, "gun_sgt.bin"), "wb") as f:
        f.write(sgt)
    print("Built Gunpey assets: gun_pgt.bin / gun_pct.bin (tiles 0..79) + gun_sgt.bin (16x16 cursor)")


# ============================================================================
# 3. PUYO PUYO 16x16 ASSETS (6x12 Official Full-Height Board, tiles 0..127)
#    0: Empty Black
#    1: Subtle Well Grid Dot
#    2..3: Castle Stone Wall Pillars (cols 0-1 & 14-15)
#    4..7: Spawn Danger 'X' Marker 16x16 (at col 2, row 0)
#    14..19: Panel Box Frame Borders (H, V, TL, TR, BL, BR)
#    20..39: 5 Expressive 16x16 Puyos (4 tiles each: TL, TR, BL, BR)
#            1=Red(20..23), 2=Green(24..27), 3=Blue(28..31),
#            4=Yellow(32..35), 5=Ojama/Nuisance(36..39)
#    40..47: Popping Bubble Flash 16x16 (Phase 0: 40..43, Phase 1: 44..47)
# ============================================================================
def build_puyo_assets():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(
        pgt, pct, 1,
        [
            "........",
            "........",
            "........",
            "...#....",
            "........",
            "........",
            "........",
            "........",
        ],
        {".": 1, "#": 4}, 1,
    )

    # Castle Brick Pillars
    put_tile(
        pgt, pct, 2,
        [
            "........",
            ".#######",
            ".#######",
            ".#######",
            "........",
            "####.###",
            "####.###",
            "####.###",
        ],
        {".": 1, "#": 14}, 1,
    )
    put_tile(
        pgt, pct, 3,
        [
            "........",
            "######.#",
            "######.#",
            "######.#",
            "........",
            "###.##.#",
            "###.##.#",
            "###.##.#",
        ],
        {".": 1, "#": 5}, 1,
    )

    # 4..7: Red 'X' Spawn Danger Marker 16x16
    x_mark = [
        "................",
        "................",
        "..##........##..",
        "...##......##...",
        "....##....##....",
        ".....##..##.....",
        "......####......",
        ".......##.......",
        ".......##.......",
        "......####......",
        ".....##..##.....",
        "....##....##....",
        "...##......##...",
        "..##........##..",
        "................",
        "................",
    ]
    put_16x16(pgt, pct, 4, x_mark, {".": 1, "#": 8}, 1)

    # 14..19: Cyan Panel Box Frame Borders
    box_cmap = {".": 1, "#": 7}
    put_tile(pgt, pct, 14, ["........","........","........","########","........","........","........","........"], box_cmap, 1)
    put_tile(pgt, pct, 15, ["...#...."] * 8, box_cmap, 1)
    put_tile(pgt, pct, 16, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], box_cmap, 1)
    put_tile(pgt, pct, 17, ["........","........","........","####....","...#....","...#....","...#....","...#...."], box_cmap, 1)
    put_tile(pgt, pct, 18, ["...#....","...#....","...#....","...#####","........","........","........","........"], box_cmap, 1)
    put_tile(pgt, pct, 19, ["...#....","...#....","...#....","####....","........","........","........","........"], box_cmap, 1)

    # 5 Expressive 16x16 Slime Puyos (strictly <= 2 colors per 8x1 row!)
    # Rows 5..8 span full 16px width so White('W') eyes sit on Main('M') with ZERO color clash!

    # Puyo 1: RED (20..23) — Wide Cheerful Round Eyes
    puyo_red = [
        "................",
        "....MMMMMMMM....",
        "..MMMMMMMMMMMM..",
        ".MM..MMMMMMMMMM.",
        ".MMMMMMMMMMMMMM.",
        "MMWWWWWMMWWWWWMM",
        "MWWWMMWMMWMMWWWM",
        "MWWWMMWMMWMMWWWM",
        "MMWWWWWMMWWWWWMM",
        ".MMMMMMMMMMMMMM.",
        ".MMMMMM..MMMMMM.",
        ".DDDDDDDDDDDDDD.",
        "..DDDDDDDDDDDD..",
        "...DDDDDDDDDD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 20, puyo_red, {".": 1, "M": 9, "D": 6, "W": 15})

    # Puyo 2: GREEN (24..27) — Tall Happy Arch Eyes
    puyo_green = [
        "................",
        "....MMMMMMMM....",
        "..MMMMMMMMMMMM..",
        ".MM..MMMMMMMMMM.",
        ".MMMMMMMMMMMMMM.",
        "MMMWWWMMMMWWWMMM",
        "MMWWMWWMMWWMWWMM",
        "MMWWMMWMMWMMWWMM",
        "MMMWWWMMMMWWWMMM",
        ".MMMMMMMMMMMMMM.",
        ".MMMM.MMMM.MMMM.",
        ".DDDDDDDDDDDDDD.",
        "..DDDDDDDDDDDD..",
        "...DDDDDDDDDD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 24, puyo_green, {".": 1, "M": 3, "D": 12, "W": 15})

    # Puyo 3: BLUE (28..31) — Cool Half-Lidded Eyes
    puyo_blue = [
        "................",
        "....MMMMMMMM....",
        "..MMMMMMMMMMMM..",
        ".MM..MMMMMMMMMM.",
        ".MMMMMMMMMMMMMM.",
        "MMMMMMMMMMMMMMMM",
        "MWWWWWMMMMWWWWWM",
        "MWWMMWWMMWWMMWWM",
        "MMWWWWMMMMWWWWMM",
        ".MMMMMMMMMMMMMM.",
        ".MMMMMMMMMMMMMM.",
        ".DDDDDDDDDDDDDD.",
        "..DDDDDDDDDDDD..",
        "...DDDDDDDDDD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 28, puyo_blue, {".": 1, "M": 5, "D": 4, "W": 15})

    # Puyo 4: YELLOW (32..35) — Bright Wide Sparkling Eyes
    puyo_yellow = [
        "................",
        "....MMMMMMMM....",
        "..MMMMMMMMMMMM..",
        ".MM..MMMMMMMMMM.",
        ".MMMMMMMMMMMMMM.",
        "MMWWWWWMMWWWWWMM",
        "MWWMMMWMMWMMMWWM",
        "MWWMWWWMMWWWMWWM",
        "MMWWWWWMMWWWWWMM",
        ".MMMMMMMMMMMMMM.",
        ".MMMMM....MMMMM.",
        ".DDDDDDDDDDDDDD.",
        "..DDDDDDDDDDDD..",
        "...DDDDDDDDDD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 32, puyo_yellow, {".": 1, "M": 11, "D": 10, "W": 15})

    # Puyo 5: OJAMA / NUISANCE (36..39) — Translucent Pale Bubble
    puyo_ojama = [
        "................",
        "....MMMMMMMM....",
        "..MM........MM..",
        ".M..MM........M.",
        ".M.M..........M.",
        "M..MM..MM..MM..M",
        "M..M.M....M.M..M",
        "M..MM......MM..M",
        "M..............M",
        ".M....MMMM....M.",
        ".M...M....M...M.",
        ".D............D.",
        "..DD........DD..",
        "...DDD....DDD...",
        ".....DDDDDD.....",
        "................",
    ]
    put_16x16(pgt, pct, 36, puyo_ojama, {".": 1, "M": 15, "D": 14})

    # 40..43: Pop Flash Phase 0 (White Bursting Bubble)
    pop0 = [
        "....WW....WW....",
        "..WW..WWWW..WW..",
        ".W............W.",
        ".W...WW..WW...W.",
        "W...W..WW..W...W",
        "W..W........W..W",
        "..W....WW....W..",
        ".W....W..W....W.",
        ".W....W..W....W.",
        "..W....WW....W..",
        "W..W........W..W",
        "W...W..WW..W...W",
        ".W...WW..WW...W.",
        ".W............W.",
        "..WW..WWWW..WW..",
        "....WW....WW....",
    ]
    put_16x16(pgt, pct, 40, pop0, {".": 1, "W": 15})

    # 44..47: Pop Flash Phase 1 (4-Corner Droplet Splash)
    pop1 = [
        ".C............C.",
        "CCC..........CCC",
        ".C............C.",
        "................",
        "......YYYY......",
        ".....Y....Y.....",
        "....Y......Y....",
        "....Y......Y....",
        "....Y......Y....",
        "....Y......Y....",
        ".....Y....Y.....",
        "......YYYY......",
        "................",
        ".C............C.",
        "CCC..........CCC",
        ".C............C.",
    ]
    put_16x16(pgt, pct, 44, pop1, {".": 1, "C": 7, "Y": 11})

    with open(os.path.join(OUT_DIR, "puyo_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "puyo_pct.bin"), "wb") as f:
        f.write(pct)
    print("Built Puyo Puyo assets: puyo_pgt.bin / puyo_pct.bin (tiles 0..47)")


if __name__ == "__main__":
    build_columns_assets()
    build_gunpey_assets()
    build_puyo_assets()
