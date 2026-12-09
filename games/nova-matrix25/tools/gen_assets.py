#!/usr/bin/env python3
"""
NOVA: HITOFUDE — Series-Unified MSX1 SCREEN 2 Asset Generator
Matches NOVA: RUNE MATRIX's exact visual identity:
  - Fantasy-SciFi Serif Arcade Font (White uppercase, Gold slash-zero digits)
  - 4-Color 2-Head-Tall Hooded NOVA Mascot + Animated Celestial Sanctum Banner (Bank 0)
  - Ornate Double-Bevel Blue/Gold Dialog Box + Cyan Keycap Badges + Slate-Blue Sub-Font
  - Obsidian-Black 5x5 Rune Stone Board (2x2 tiles / 16x16px per cell) with 4-way
    auto-connected Cyan/Gold Rune Conduits, 16x16 Carved Rune Numerals 1..9, and
    16px-centered Green IN / Gold OUT Edge Portals (Banks 1 & 2)
  - 16x16 Hardware Sprites: Diamond Cursor, Next-Target Halo, Hint Reticle, & NOVA 2-Layer Overlays
"""

import os

# Exact Custom Stylized 8x8 Arcade / Fantasy-SciFi Font from NOVA: RUNE MATRIX
FONT_MAP = {
    " ": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    "!": [0x18, 0x3C, 0x3C, 0x18, 0x18, 0x00, 0x18, 0x00],
    '"': [0x66, 0x66, 0x24, 0x00, 0x00, 0x00, 0x00, 0x00],
    "#": [0x24, 0x7E, 0x24, 0x24, 0x7E, 0x24, 0x00, 0x00],
    "$": [0x18, 0x3E, 0x60, 0x3C, 0x06, 0x7C, 0x18, 0x00],
    "%": [0x62, 0x64, 0x08, 0x10, 0x26, 0x46, 0x00, 0x00],
    "&": [0x38, 0x44, 0x38, 0x72, 0x4C, 0x44, 0x3A, 0x00],
    "'": [0x18, 0x18, 0x10, 0x00, 0x00, 0x00, 0x00, 0x00],
    "(": [0x0C, 0x18, 0x30, 0x30, 0x30, 0x18, 0x0C, 0x00],
    ")": [0x30, 0x18, 0x0C, 0x0C, 0x0C, 0x18, 0x30, 0x00],
    "*": [0x00, 0x24, 0x18, 0x7E, 0x18, 0x24, 0x00, 0x00],
    "+": [0x00, 0x18, 0x18, 0x7E, 0x18, 0x18, 0x00, 0x00],
    ",": [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x30],
    "-": [0x00, 0x00, 0x00, 0x7E, 0x00, 0x00, 0x00, 0x00],
    ".": [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x00],
    "/": [0x02, 0x04, 0x08, 0x18, 0x20, 0x40, 0x80, 0x00],
    "0": [0x3C, 0x66, 0xCE, 0xD6, 0xE6, 0xCC, 0x78, 0x00],
    "1": [0x18, 0x38, 0x78, 0x18, 0x18, 0x18, 0x7E, 0x00],
    "2": [0x3C, 0x66, 0x06, 0x1C, 0x70, 0xC6, 0xFE, 0x00],
    "3": [0x7C, 0xC6, 0x06, 0x3C, 0x06, 0xC6, 0x7C, 0x00],
    "4": [0x0E, 0x1E, 0x36, 0x66, 0xFE, 0x06, 0x0F, 0x00],
    "5": [0xFE, 0xC0, 0xFC, 0x06, 0x06, 0xC6, 0x7C, 0x00],
    "6": [0x3C, 0x60, 0xC0, 0xFC, 0xC6, 0xC6, 0x7C, 0x00],
    "7": [0xFE, 0xC6, 0x0C, 0x18, 0x30, 0x30, 0x30, 0x00],
    "8": [0x3C, 0x66, 0x66, 0x3C, 0x66, 0x66, 0x3C, 0x00],
    "9": [0x3C, 0x66, 0x66, 0x3E, 0x06, 0x0C, 0x78, 0x00],
    ":": [0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x00, 0x00],
    ";": [0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x30, 0x00],
    "<": [0x0C, 0x18, 0x30, 0x60, 0x30, 0x18, 0x0C, 0x00],
    "=": [0x00, 0x00, 0x7E, 0x00, 0x7E, 0x00, 0x00, 0x00],
    ">": [0x30, 0x18, 0x0C, 0x06, 0x0C, 0x18, 0x30, 0x00],
    "?": [0x3C, 0x66, 0x0C, 0x18, 0x18, 0x00, 0x18, 0x00],
    "@": [0x3C, 0x66, 0xDE, 0xDE, 0xDE, 0xC0, 0x7C, 0x00],
    "A": [0x18, 0x3C, 0x66, 0xC6, 0xFE, 0xC6, 0xE7, 0x00],
    "B": [0xFC, 0x66, 0x66, 0x7C, 0x66, 0x66, 0xFC, 0x00],
    "C": [0x3C, 0x66, 0xC0, 0xC0, 0xC0, 0x66, 0x3C, 0x00],
    "D": [0xF8, 0x6C, 0x66, 0x66, 0x66, 0x6C, 0xF8, 0x00],
    "E": [0xFE, 0x62, 0x60, 0x7C, 0x60, 0x62, 0xFE, 0x00],
    "F": [0xFE, 0x62, 0x60, 0x7C, 0x60, 0x60, 0xF0, 0x00],
    "G": [0x3C, 0x66, 0xC0, 0xCE, 0xC6, 0x66, 0x3E, 0x00],
    "H": [0xE7, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xE7, 0x00],
    "I": [0x7E, 0x18, 0x18, 0x18, 0x18, 0x18, 0x7E, 0x00],
    "J": [0x1F, 0x06, 0x06, 0x06, 0xC6, 0xC6, 0x7C, 0x00],
    "K": [0xE6, 0x6C, 0x78, 0x70, 0x78, 0x6C, 0xE6, 0x00],
    "L": [0xF0, 0x60, 0x60, 0x60, 0x60, 0x62, 0xFE, 0x00],
    "M": [0xC3, 0xE7, 0xFF, 0xDB, 0xC3, 0xC3, 0xE7, 0x00],
    "N": [0xC6, 0xE6, 0xF6, 0xDE, 0xCE, 0xC6, 0xE6, 0x00],
    "O": [0x3C, 0x66, 0xC3, 0xC3, 0xC3, 0x66, 0x3C, 0x00],
    "P": [0xFC, 0x66, 0x66, 0x7C, 0x60, 0x60, 0xF0, 0x00],
    "Q": [0x3C, 0x66, 0xC3, 0xC3, 0xCF, 0x6C, 0x36, 0x00],
    "R": [0xFC, 0x66, 0x66, 0x7C, 0x6C, 0x66, 0xE7, 0x00],
    "S": [0x3C, 0x66, 0x60, 0x3C, 0x06, 0x66, 0x3C, 0x00],
    "T": [0xFE, 0x99, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00],
    "U": [0xE7, 0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00],
    "V": [0xE7, 0xC6, 0xC6, 0x6C, 0x6C, 0x38, 0x10, 0x00],
    "W": [0xC3, 0xC3, 0xC3, 0xDB, 0xFF, 0xE7, 0xC3, 0x00],
    "X": [0xE7, 0xC6, 0x6C, 0x38, 0x6C, 0xC6, 0xE7, 0x00],
    "Y": [0xE7, 0xC6, 0x6C, 0x38, 0x18, 0x18, 0x3C, 0x00],
    "Z": [0xFE, 0x86, 0x0C, 0x18, 0x30, 0x62, 0xFE, 0x00],
    "[": [0x3E, 0x30, 0x30, 0x30, 0x30, 0x30, 0x3E, 0x00],
    "\\": [0x00, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x00],
    "]": [0x7C, 0x0C, 0x0C, 0x0C, 0x0C, 0x0C, 0x7C, 0x00],
    "^": [0x10, 0x38, 0x6C, 0xC6, 0x00, 0x00, 0x00, 0x00],
    "_": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xFF],
}


def rows_to_bytes(rows):
    assert len(rows) == 8
    out = []
    for r in rows:
        s = r.replace(" ", "")
        assert len(s) == 8, f"Row len {len(s)}: {r}"
        b = 0
        for ch in s:
            b = (b << 1) | (1 if ch != "." else 0)
        out.append(b)
    return out


def set_tile(bank, tid, pat, col):
    assert len(pat) == 8
    if isinstance(col, int):
        col = [col] * 8
    assert len(col) == 8
    bank[tid] = (list(pat), list(col))


def set_pair16(bank, left_id, right_id, rows16, col):
    assert len(rows16) == 8
    l_rows, r_rows = [], []
    for s in rows16:
        sc = s.replace(" ", "")
        assert len(sc) == 16, f"Expected 16 chars: {sc}"
        val = 0
        for ch in sc:
            val = (val << 1) | (1 if ch != "." else 0)
        l_rows.append((val >> 8) & 0xFF)
        r_rows.append(val & 0xFF)
    set_tile(bank, left_id, l_rows, col)
    set_tile(bank, right_id, r_rows, col)


def set_block16x16(bank, base_id, grid16, col_tl, col_tr=None, col_bl=None, col_br=None):
    """Split a 16x16 ASCII grid into 4 tiles: base+0(TL), base+1(TR), base+2(BL), base+3(BR)."""
    assert len(grid16) == 16
    if col_tr is None:
        col_tr = col_bl = col_br = col_tl
    tl, tr, bl, br = [], [], [], []
    for r in range(16):
        s = grid16[r].replace(" ", "")
        assert len(s) == 16, f"Row {r} len {len(s)}: {s}"
        val = 0
        for ch in s:
            val = (val << 1) | (1 if ch != "." else 0)
        hi, lo = (val >> 8) & 0xFF, val & 0xFF
        if r < 8:
            tl.append(hi); tr.append(lo)
        else:
            bl.append(hi); br.append(lo)
    set_tile(bank, base_id + 0, tl, col_tl)
    set_tile(bank, base_id + 1, tr, col_tr)
    set_tile(bank, base_id + 2, bl, col_bl)
    set_tile(bank, base_id + 3, br, col_br)


def populate_shared_00_5f(bank):
    """Shared tiles 0x00..0x5F identical across Bank 0, Bank 1, Bank 2."""
    # --- 0x00..0x0F: Ornate Dialog Box Frame & UI Accents (Exact NOVA: RUNE MATRIX) ---
    set_tile(bank, 0x00, [0x00]*8, 0xF1)                                        # Blank black
    set_tile(bank, 0x01, [0x3F, 0x7F, 0x63, 0x67, 0x64, 0x60, 0x60, 0x60], 0x51) # Ornate TL
    set_tile(bank, 0x02, [0xFF, 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00], 0x51) # Double Top Line
    set_tile(bank, 0x03, [0xFC, 0xFE, 0xC6, 0xE6, 0x26, 0x06, 0x06, 0x06], 0x51) # Ornate TR
    set_tile(bank, 0x04, [0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60], 0x51) # Double Left
    set_tile(bank, 0x05, [0x06, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06], 0x51) # Double Right
    set_tile(bank, 0x06, [0x60, 0x60, 0x60, 0x64, 0x67, 0x63, 0x7F, 0x3F], 0x51) # Ornate BL
    set_tile(bank, 0x07, [0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xFF], 0x51) # Double Bottom Line
    set_tile(bank, 0x08, [0x06, 0x06, 0x06, 0x26, 0xE6, 0xC6, 0xFE, 0xFC], 0x51) # Ornate BR
    set_tile(bank, 0x09, [0xFF, 0x00, 0xFF, 0x18, 0x3C, 0x18, 0x00, 0x00], 0xB1) # Gold Top Frame Clasp Gem
    set_tile(bank, 0x0A, [0xFF, 0x00, 0x7E, 0x7E, 0x7E, 0x7E, 0x00, 0xFF], 0x71) # Energy Gauge Full (Cyan)
    set_tile(bank, 0x0B, [0xFF, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0xFF], 0x51) # Energy Gauge Empty (Blue)
    set_tile(bank, 0x0C, [0x00, 0x18, 0x3C, 0x7E, 0x3C, 0x18, 0x00, 0x00], 0xB1) # Gold Diamond Bullet (♦)
    set_tile(bank, 0x0D, [0x10, 0x18, 0x1C, 0x1E, 0x1C, 0x18, 0x10, 0x00], 0xB1) # Gold Menu Arrow (▸)
    set_tile(bank, 0x0E, [0x03, 0x06, 0x0C, 0x98, 0xF0, 0x60, 0x20, 0x00], 0x31) # Emerald Checkmark
    set_tile(bank, 0x0F, [0x00, 0x00, 0x18, 0x3C, 0x3C, 0x18, 0x00, 0x00], 0x71) # Small Cyan Gem

    # --- 0x10..0x17: 5x5 Board Outer Temple Stone Frame (Light Blue on Black 0x51) ---
    set_tile(bank, 0x10, rows_to_bytes([
        "........","........","..######","..##....","..##.###","..##.#..","..##.#..","..##.#.."
    ]), 0x51)  # Board Frame TL
    set_tile(bank, 0x11, rows_to_bytes([
        "........","........","########","........","########","........","........","........"
    ]), 0x51)  # Board Frame T
    set_tile(bank, 0x12, rows_to_bytes([
        "........","........","######..","....##..","###.##..","..#.##..","..#.##..","..#.##.."
    ]), 0x51)  # Board Frame TR
    set_tile(bank, 0x13, rows_to_bytes([
        "..##.#..","..##.#..","..##.#..","..##.#..","..##.#..","..##.#..","..##.#..","..##.#.."
    ]), 0x51)  # Board Frame L
    set_tile(bank, 0x14, rows_to_bytes([
        "..#.##..","..#.##..","..#.##..","..#.##..","..#.##..","..#.##..","..#.##..","..#.##.."
    ]), 0x51)  # Board Frame R
    set_tile(bank, 0x15, rows_to_bytes([
        "..##.#..","..##.#..","..##.#..","..##.###","..##....","..######","........","........"
    ]), 0x51)  # Board Frame BL
    set_tile(bank, 0x16, rows_to_bytes([
        "........","........","........","########","........","########","........","........"
    ]), 0x51)  # Board Frame B
    set_tile(bank, 0x17, rows_to_bytes([
        "..#.##..","..#.##..","..#.##..","###.##..","....##..","######..","........","........"
    ]), 0x51)  # Board Frame BR

    # --- 0x18..0x1F: 2-Tile (16px Centered) Start IN (Green 0x31) & Goal OUT (Gold 0xB1) Edge Portals ---
    # Each portal spans 2 tiles along the outer border so its 4px shaft aligns dead-center on pixels 6..9 of the 16x16 cell!
    # 0x18 / 0x19: Vertical Arrow DOWN (for TOP Start IN, or BOTTOM Goal OUT) -> L half & R half
    # Let's make 4 clean pairs:
    #   0x18/0x19: Green Start TOP (pointing DOWN into board, 16x8)
    #   0x1A/0x1B: Green Start BOTTOM (pointing UP into board, 16x8)
    #   0x1C/0x1D: Green Start LEFT (pointing RIGHT into board, 8x16: top tile & bottom tile)
    #   0x1E/0x1F: Green Start RIGHT (pointing LEFT into board, 8x16: top tile & bottom tile)
    # Wait — we also need Gold Goal portals! Let's put Gold Goal portals at 0x00? No, we have 0x58? No, 0x5F is '_'.
    # Wait: in Bank 0 Row 7 (Top border), only TOP portals ever appear!
    # In Bank 1 & 2 (Left/Right/Bottom borders), we have tons of space at 0xE8..0xEF!
    # Let's put ALL 8 Start Portal tiles at 0x18..0x1F (shared in all 3 banks -> works on Row 7 AND Rows 8..18!),
    # and put Goal TOP portal (2 tiles) at 0x9E..0x9F in Bank 0 AND 0xE8..0xEF in Banks 1 & 2?
    # Even cleaner: put BOTH Start TOP (0x18/19) and Goal TOP (0x1A/1B) in 0x18..0x1F,
    # and Start/Goal L/R/B in Banks 1 & 2? No, keep 0x18..0x1F for TOP & BOTTOM (4 pairs? No, 8 tiles = 4 pairs!):
    # Wait: an arrow pointing RIGHT is identical in shape for Start-LEFT and Goal-RIGHT — only color differs (Green vs Gold)!
    # Let's check! In Bank 0, ONLY Row 7 (TOP border) exists! Rows 8..18 are strictly in Banks 1 & 2!
    # So Bank 0 ONLY needs TOP portals (4 tiles: Start TOP L/R + Goal TOP L/R)!
    # Put:
    #   0x18, 0x19: Start TOP (Green pointing DOWN)   [All banks]
    #   0x1A, 0x1B: Goal  TOP (Gold  pointing UP)     [All banks]
    #   0x1C, 0x1D: Start LEFT (Green pointing RIGHT) [Banks 1 & 2]
    #   0x1E, 0x1F: Goal  LEFT (Gold  pointing LEFT)  [Banks 1 & 2]
    #   And in Banks 1 & 2 at 0xE4..0xEB:
    #   0xE4, 0xE5: Start RIGHT (Green pointing LEFT)
    #   0xE6, 0xE7: Goal  RIGHT (Gold  pointing RIGHT)
    #   0xE8, 0xE9: Start BOTTOM (Green pointing UP)
    #   0xEA, 0xEB: Goal  BOTTOM (Gold  pointing DOWN)
    # YES!! Zero overlap, 100% aligned with the 16x16 cell center!

    # Start TOP (Green 0x31, pointing DOWN into cell)
    set_pair16(bank, 0x18, 0x19, [
        "......####......",
        "......####......",
        "....########....",
        ".....######.....",
        "......####......",
        ".......##.......",
        "......####......",
        "......####......",
    ], [0x31, 0x31, 0xF1, 0x31, 0x31, 0x31, 0x31, 0x31])

    # Goal TOP (Gold 0xB1, pointing UP out of cell)
    set_pair16(bank, 0x1A, 0x1B, [
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "......####......",
        "......####......",
        "......####......",
        "......####......",
    ], [0xB1, 0xF1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1])

    # Start LEFT (Green 0x31, pointing RIGHT into cell, 8x16 vertical pair)
    set_tile(bank, 0x1C, rows_to_bytes([
        "........","........","........","........","....#...","....##..","#######.","########"
    ]), [0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0xF1])
    set_tile(bank, 0x1D, rows_to_bytes([
        "########","#######.","....##..","....#...","........","........","........","........"
    ]), [0xF1, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31])

    # Goal LEFT (Gold 0xB1, pointing LEFT out of cell, 8x16 vertical pair)
    set_tile(bank, 0x1E, rows_to_bytes([
        "........","........","........","........","...#....","..##....",".#######","########"
    ]), [0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xF1])
    set_tile(bank, 0x1F, rows_to_bytes([
        "########",".#######","..##....","...#....","........","........","........","........"
    ]), [0xF1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1])

    # --- 0x20..0x5F: Exact NOVA: RUNE MATRIX Font (White 0xF1, Gold 0xB1 for '0'..'9' and ':') ---
    for code in range(0x20, 0x60):
        ch = chr(code)
        pat = FONT_MAP.get(ch, FONT_MAP[" "])
        col = 0xB1 if (0x30 <= code <= 0x3A) else 0xF1
        set_tile(bank, code, pat, col)


def build_bank0():
    """Bank 0 (Rows 0..7): Shared 0x00..0x5F + NOVA Mascot & Celestial Sanctum Banner (0x60..0xFF)."""
    bank = [([0]*8, [0xF1]*8) for _ in range(256)]
    populate_shared_00_5f(bank)

    # --- NOVA 16x24 Emerald Hood/Cloak/Skirt (0x60..0x67, Medium Green 0x21) ---
    set_pair16(bank, 0x60, 0x61, [
        "....GGGGGGGG....",
        "..GGGGGGGGGGGG..",
        ".GGG........GGG.",
        ".GG..........GG.",
        "GGG..........GGG",
        "GGG..........GGG",
        "GGG..........GGG",
        ".GGG........GGG.",
    ], 0x21)  # Hood L/R
    set_pair16(bank, 0x62, 0x63, [
        ".GGG........GGG.",
        ".GGGGG....GGGGG.",
        "GGGGGGGGGGGGGGGG",
        "GGGGG.GGGG.GGGGG",
        "GG.GGGGGGGGGG.GG",
        "GG.GGGGGGGGGG.GG",
        ".G.GGGGGGGGGG.G.",
        "...GGGGGGGGGG...",
    ], 0x21)  # Torso L/R
    set_pair16(bank, 0x64, 0x65, [
        "..GGGGGGGGGGGG..",
        ".GGGGGG..GGGGGG.",
        ".GGGGGG..GGGGGG.",
        "GGG.GGG..GGG.GGG",
        "GGG.GGG..GGG.GGG",
        "GGGGGGG..GGGGGGG",
        "...GGG....GGG...",
        "................",
    ], 0x21)  # Idle Skirt L/R
    set_pair16(bank, 0x66, 0x67, [
        "..GGGGGGGGGGGG..",
        ".GGGGG.GG.GGGGG.",
        "GGGG.GGG.GGG.GGG",
        "GGG.GGG..GGG.GGG",
        ".GGGGG....GGGGG.",
        "..GGGGGGGGGGGG..",
        "..GGG......GGG..",
        "................",
    ], 0x21)  # Jump/Cheer Skirt L/R

    # --- NOVA Arms, Bell Sleeves, Skirt Flares & Diamond Staff (0x68..0x73) ---
    set_tile(bank, 0x68, [0x06, 0x19, 0x20, 0x52, 0x76, 0x3C, 0x18, 0x03], 0xB1)  # Right Hand Idle A
    set_tile(bank, 0x69, [0x0D, 0x32, 0x04, 0x52, 0x76, 0x3C, 0x18, 0x03], 0xB1)  # Right Hand Idle B
    set_tile(bank, 0x6A, [0x18, 0x3C, 0x66, 0xDB, 0x66, 0x3C, 0x98, 0x18], 0xB1)  # Diamond Staff Top
    set_tile(bank, 0x6B, [0xD8, 0xF8, 0xFC, 0xFE, 0xDE, 0x9C, 0x18, 0x18], 0xB1)  # Left Hand + Staff
    set_tile(bank, 0x6C, [0x38, 0x7C, 0xD6, 0x7C, 0x38, 0x70, 0xE0, 0xC0], 0xB1)  # Raised Staff Cheer
    set_tile(bank, 0x6D, [0x98, 0x98, 0x18, 0x18, 0x18, 0x10, 0x00, 0x00], 0xB1)  # Staff Lower Shaft
    set_tile(bank, 0x6E, [0x24, 0x7E, 0xFF, 0x7E, 0x3C, 0x18, 0x00, 0x00], 0xB1)  # Right Hand Starburst
    set_tile(bank, 0x6F, [0x18, 0x66, 0x42, 0x99, 0x99, 0x42, 0x66, 0x18], 0xB1)  # Floating Rune Ring
    set_tile(bank, 0x70, [0x3F, 0x7F, 0x7B, 0x7D, 0x3F, 0x1F, 0x07, 0x03], 0x21)  # Right Bell Sleeve (Green)
    set_tile(bank, 0x71, [0x03, 0x07, 0x0F, 0x1F, 0x3F, 0x1F, 0x00, 0x00], 0x21)  # Left Skirt Flare (Green)
    set_tile(bank, 0x72, [0xC0, 0xE0, 0xF0, 0xF8, 0xFC, 0xF8, 0x00, 0x00], 0x21)  # Right Skirt Flare (Green)

    # --- Celestial Sanctum Banner (0x74..0x93) ---
    # Floating Cyan Elder Futhark Runes (0x74..0x77, Cyan 0x71)
    set_tile(bank, 0x74, [0x04, 0x00, 0x38, 0x24, 0x38, 0x20, 0x20, 0x04], 0x71)
    set_tile(bank, 0x75, [0x20, 0x00, 0x54, 0x38, 0x10, 0x10, 0x10, 0x20], 0x71)
    set_tile(bank, 0x76, [0x00, 0x08, 0x38, 0x24, 0x38, 0x2C, 0x24, 0x00], 0x71)
    set_tile(bank, 0x77, [0x00, 0x10, 0x44, 0x6C, 0x54, 0x6C, 0x44, 0x00], 0x71)

    # Magenta Braided Conduit Rays & Astral Pylons (0x78..0x7E, Magenta 0xD1)
    set_tile(bank, 0x78, [0x00, 0x00, 0xCC, 0x33, 0xCC, 0x33, 0x00, 0x00], 0xD1)
    set_tile(bank, 0x79, [0x00, 0x00, 0x66, 0x99, 0x66, 0x99, 0x00, 0x00], 0xD1)
    set_tile(bank, 0x7A, [0x00, 0x00, 0x33, 0xCC, 0x33, 0xCC, 0x00, 0x00], 0xD1)
    set_tile(bank, 0x7B, [0x00, 0x00, 0x99, 0x66, 0x99, 0x66, 0x00, 0x00], 0xD1)
    set_tile(bank, 0x7C, [0x18, 0x3C, 0x66, 0xDB, 0xDB, 0x66, 0x3C, 0x18], 0xD1)  # Astral Pylon
    set_tile(bank, 0x7D, [0x00, 0x18, 0x24, 0x5A, 0x5A, 0x24, 0x18, 0x00], 0xD1)  # Orbiting Sigil A
    set_tile(bank, 0x7E, [0x00, 0x24, 0x18, 0x7E, 0x7E, 0x18, 0x24, 0x00], 0xD1)  # Orbiting Sigil B

    # Stage Clear White Shockwave Beams (0x80..0x81, White 0xF1)
    set_tile(bank, 0x80, [0xAA, 0x55, 0xFF, 0xFF, 0xFF, 0xFF, 0x55, 0xAA], 0xF1)  # Shockwave Beam
    set_tile(bank, 0x81, [0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0x7E, 0x3C], 0xF1)  # Flash Node Orb

    # Golden Halo Wings, Stars & Arch Slopes (0x82..0x88, Gold 0xB1)
    set_tile(bank, 0x82, [0x00, 0x03, 0x0C, 0x38, 0x38, 0x0C, 0x03, 0x00], 0xB1)  # Left Gold Wing
    set_tile(bank, 0x83, [0x00, 0xC0, 0x30, 0x1C, 0x1C, 0x30, 0xC0, 0x00], 0xB1)  # Right Gold Wing
    set_tile(bank, 0x84, [0x00, 0x18, 0x18, 0x7E, 0x18, 0x18, 0x00, 0x00], 0xB1)  # Star Bright
    set_tile(bank, 0x85, [0x00, 0x00, 0x18, 0x24, 0x18, 0x00, 0x00, 0x00], 0xB1)  # Star Medium
    set_tile(bank, 0x86, [0x00, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0x00], 0xB1)  # Star Dim
    set_tile(bank, 0x87, [0x01, 0x03, 0x07, 0x0C, 0x18, 0x30, 0x60, 0xC0], 0xB1)  # Arch Slope L
    set_tile(bank, 0x88, [0x80, 0xC0, 0xE0, 0x30, 0x18, 0x0C, 0x06, 0x03], 0xB1)  # Arch Slope R

    # Blue Starfield & Sanctum Pillars (0x89..0x8C, Light Blue 0x51)
    set_tile(bank, 0x89, [0x00, 0x00, 0x00, 0x10, 0x00, 0x00, 0x00, 0x00], 0x51)  # Star Dot A
    set_tile(bank, 0x8A, [0x00, 0x04, 0x00, 0x00, 0x00, 0x20, 0x00, 0x00], 0x51)  # Star Dot B
    set_tile(bank, 0x8B, [0x00, 0x10, 0x38, 0x10, 0x00, 0x00, 0x00, 0x00], 0x51)  # Blue Star Cross
    set_tile(bank, 0x8C, [0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18], 0x51)  # Vertical Pillar

    # Title Screen Glowing Cyan Rune Diamond Emblem (0x90..0x93, Cyan 0x71)
    set_tile(bank, 0x90, [0x03, 0x0D, 0x33, 0xC7, 0x0F, 0x1F, 0x3E, 0x7D], 0x71)
    set_tile(bank, 0x91, [0xC0, 0xB0, 0xCC, 0xE3, 0xF0, 0xF8, 0x7C, 0xBE], 0x71)
    set_tile(bank, 0x92, [0x7D, 0x3E, 0x1F, 0x0F, 0xC7, 0x33, 0x0D, 0x03], 0x71)
    set_tile(bank, 0x93, [0xBE, 0x7C, 0xF8, 0xF0, 0xE3, 0xCC, 0xB0, 0xC0], 0x71)

    return bank


def build_conduit_quadrant(quad, arm_v, arm_h):
    """
    Build an 8x8 quadrant (TL/TR/BL/BR) of a 16x16 visited rune cell with 4px thick conduit arms!
    In 16x16 cell coordinates:
      - Center hub is x=5..10, y=5..10 (3px into each quadrant!)
      - Vertical arm is x=6..9 (2px on inner edge of each quadrant!)
      - Horizontal arm is y=6..9 (2px on inner edge of each quadrant!)
    Returns 8 bytes of pattern.
    """
    grid = [["."] * 8 for _ in range(8)]
    # Subtle 1px outer cell rim on outside edges (gives crisp grid separation)
    if quad in ("TL", "TR"):
        for x in range(8):
            grid[0][x] = "#"
    else:
        for x in range(8):
            grid[7][x] = "#"
    if quad in ("TL", "BL"):
        for y in range(8):
            grid[y][0] = "#"
    else:
        for y in range(8):
            grid[y][7] = "#"

    # Inner hub (3x3 corner at the center of the 16x16 cell)
    xs = range(5, 8) if quad in ("TL", "BL") else range(0, 3)
    ys = range(5, 8) if quad in ("TL", "TR") else range(0, 3)
    for y in ys:
        for x in xs:
            grid[y][x] = "#"

    # Vertical arm (extends from hub to top/bottom border, 2px wide on inner edge)
    if arm_v:
        vxs = (6, 7) if quad in ("TL", "BL") else (0, 1)
        vys = range(0, 8)
        for y in vys:
            for x in vxs:
                grid[y][x] = "#"

    # Horizontal arm (extends from hub to left/right border, 2px wide on inner edge)
    if arm_h:
        hxs = range(0, 8)
        hys = (6, 7) if quad in ("TL", "TR") else (0, 1)
        for y in hys:
            for x in hxs:
                grid[y][x] = "#"

    return rows_to_bytes(["".join(row) for row in grid])


# Big, super-legible 8x10 carved rune digits 1..9 centered inside a 16x16 rune stone!
DIGITS_8X10 = {
    1: [
        "...##...",
        "..###...",
        ".####...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        ".######.",
        ".######.",
    ],
    2: [
        ".######.",
        "########",
        "##....##",
        ".....###",
        "...####.",
        ".####...",
        "###.....",
        "##......",
        "########",
        "########",
    ],
    3: [
        ".######.",
        "########",
        "##....##",
        "......##",
        "..#####.",
        "..#####.",
        "......##",
        "##....##",
        "########",
        ".######.",
    ],
    4: [
        "....###.",
        "...####.",
        "..#####.",
        ".###.##.",
        "###..##.",
        "########",
        "########",
        ".....##.",
        ".....##.",
        ".....##.",
    ],
    5: [
        "########",
        "########",
        "##......",
        "#######.",
        "########",
        "......##",
        "......##",
        "##....##",
        "########",
        ".######.",
    ],
    6: [
        "..#####.",
        ".######.",
        "##......",
        "#######.",
        "########",
        "##....##",
        "##....##",
        "##....##",
        "########",
        ".######.",
    ],
    7: [
        "########",
        "########",
        "##...###",
        "....###.",
        "...###..",
        "..###...",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
    ],
    8: [
        ".######.",
        "########",
        "##....##",
        "##....##",
        ".######.",
        ".######.",
        "##....##",
        "##....##",
        "########",
        ".######.",
    ],
    9: [
        ".######.",
        "########",
        "##....##",
        "##....##",
        "########",
        ".#######",
        "......##",
        "##....##",
        "########",
        ".######.",
    ],
}


def build_checkpoint_16x16(digit, lit=False):
    """Build a crisp 16x16 carved rune numeral medallion (unvisited hollow frame, or visited glowing)."""
    grid = [["."] * 16 for _ in range(16)]
    # Outer octagonal / beveled rune border
    for i in range(2, 14):
        grid[0][i] = "#"
        grid[15][i] = "#"
        grid[i][0] = "#"
        grid[i][15] = "#"
    grid[1][1] = grid[1][14] = grid[14][1] = grid[14][14] = "#"
    if lit:
        # Extra glowing cardinal conduit tabs so connecting lines fuse cleanly into the medallion!
        for k in (6, 7, 8, 9):
            grid[1][k] = "#"
            grid[14][k] = "#"
            grid[k][1] = "#"
            grid[k][14] = "#"
    # Stamp 8x10 digit centered at (x=4..11, y=3..12)
    drows = DIGITS_8X10[digit]
    for r in range(10):
        for c in range(8):
            if drows[r][c] == "#":
                grid[3 + r][4 + c] = "#"
    return ["".join(row) for row in grid]


def build_bank12():
    """Banks 1 & 2 (Rows 8..23): Shared 0x00..0x5F + 5x5 Board Tiles + Checkpoints + Keycaps + Sub-Font."""
    bank = [([0]*8, [0xF1]*8) for _ in range(256)]
    populate_shared_00_5f(bank)

    # --- 0x60..0x6F: Visited Cyan Conduit Quadrants (16 tiles: TL/TR/BL/BR x 4 arm states) ---
    # Index = 0x60 + quad_idx*4 + (arm_v*2 + arm_h)
    # quad_idx: 0=TL (UP,LEFT), 1=TR (UP,RIGHT), 2=BL (DOWN,LEFT), 3=BR (DOWN,RIGHT)
    cyan_col = [0x51, 0x71, 0x71, 0x71, 0x71, 0x71, 0x71, 0x71]
    cyan_col_b = [0x71, 0x71, 0x71, 0x71, 0x71, 0x71, 0x71, 0x51]
    gold_col = [0xB1, 0xB1, 0xB1, 0xF1, 0xF1, 0xB1, 0xB1, 0xB1]
    for qi, qname in enumerate(("TL", "TR", "BL", "BR")):
        c_cyan = cyan_col if qi < 2 else cyan_col_b
        for av in (0, 1):
            for ah in (0, 1):
                pat = build_conduit_quadrant(qname, av, ah)
                set_tile(bank, 0x60 + qi * 4 + av * 2 + ah, pat, c_cyan)
                set_tile(bank, 0x70 + qi * 4 + av * 2 + ah, pat, gold_col)

    # --- 0x80..0x83: Unvisited Empty Rune Stone Cell (16x16, Light Blue on Black 0x51) ---
    # Echoes NOVA: RUNE MATRIX's obsidian-black & light-blue faceted rune stones!
    unvis_grid = [
        "################",
        "#..............#",
        "#..............#",
        "#..............#",
        "#......##......#",
        "#.....####.....#",
        "#....##..##....#",
        "#...##....##...#",
        "#...##....##...#",
        "#....##..##....#",
        "#.....####.....#",
        "#......##......#",
        "#..............#",
        "#..............#",
        "#..............#",
        "################",
    ]
    set_block16x16(bank, 0x80, unvis_grid, 0x51)

    # --- 0x84..0x87: 8x8 Binary Bit Tiles for Mode 8 BIT LAB (2x2 = 4-bit binary cell!) ---
    # 0x84: Bit '0' (Dim Slate-Blue 0x51, unframed so '1' bits pop out visually!)
    set_tile(bank, 0x84, rows_to_bytes([
        "........",
        "..####..",
        ".##..##.",
        ".##.##..",
        ".####.#.",
        ".##..##.",
        "..####..",
        "........",
    ]), 0x51)
    # 0x85: Bit '1' (Bright Cyan 0x71 framed LED with crisp White core highlight!)
    set_tile(bank, 0x85, rows_to_bytes([
        "########",
        "#..##..#",
        "#.###..#",
        "#..##..#",
        "#..##..#",
        "#.####.#",
        "#......#",
        "########",
    ]), [0x71, 0x71, 0xF1, 0xF1, 0x71, 0x71, 0x71, 0x71])
    # 0x86: Bit '1' (Radiant Gold 0xB1 framed LED — upper nibble / completed 1111!)
    set_tile(bank, 0x86, rows_to_bytes([
        "########",
        "#..##..#",
        "#.###..#",
        "#..##..#",
        "#..##..#",
        "#.####.#",
        "#......#",
        "########",
    ]), [0xB1, 0xB1, 0xF1, 0xF1, 0xB1, 0xB1, 0xB1, 0xB1])
    # 0x87: Bit '0' (Warm Dark-Yellow 0xA1 — upper nibble in BIT SHIFT!)
    set_tile(bank, 0x87, rows_to_bytes([
        "........",
        "..####..",
        ".##..##.",
        ".##.##..",
        ".####.#.",
        ".##..##.",
        "..####..",
        "........",
    ]), 0xA1)

    # --- 0x88..0x8F: Exact NOVA: RUNE MATRIX Cyan Rounded Keycap Badges (0x71) ---
    # 0x88=(Z), 0x89=(R), 0x8A=(H), 0x8B=(Q), 0x8C=(E), 0x8D=(M), 0x8E=(U), 0x8F=(X)
    set_tile(bank, 0x88, [0x7C, 0x82, 0xF6, 0xEE, 0xDE, 0x82, 0x7C, 0x00], 0x71)  # (Z)
    set_tile(bank, 0x89, [0x7C, 0x86, 0xBA, 0x86, 0xB6, 0xBA, 0x7C, 0x00], 0x71)  # (R)
    set_tile(bank, 0x8A, [0x7C, 0xBA, 0xBA, 0x82, 0xBA, 0xBA, 0x7C, 0x00], 0x71)  # (H)
    set_tile(bank, 0x8B, [0x7C, 0xC6, 0xBA, 0xBA, 0xB2, 0xCA, 0x7C, 0x00], 0x71)  # (Q)
    set_tile(bank, 0x8C, [0x7C, 0x82, 0xBE, 0x86, 0xBE, 0x82, 0x7C, 0x00], 0x71)  # (E)
    set_tile(bank, 0x8D, [0x7C, 0xBA, 0x92, 0xAA, 0xBA, 0xBA, 0x7C, 0x00], 0x71)  # (M)
    set_tile(bank, 0x8E, [0x7C, 0xBA, 0xBA, 0xBA, 0xBA, 0xC6, 0x7C, 0x00], 0x71)  # (U)
    set_tile(bank, 0x8F, [0x7C, 0xBA, 0xD6, 0xEE, 0xD6, 0xBA, 0x7C, 0x00], 0x71)  # (X)

    # --- 0x90..0x9F: Exact NOVA: RUNE MATRIX Slate-Blue 6px Sub-Font (0x51) ---
    # 0x90:A, 0x91:B, 0x92:D, 0x93:E, 0x94:G, 0x95:H, 0x96:I, 0x97:M,
    # 0x98:N, 0x99:O, 0x9A:R, 0x9B:S, 0x9C:T, 0x9D:U, 0x9E:Y, 0x9F:C
    subfont = [
        [0x00, 0x38, 0x6C, 0xFE, 0xC6, 0xC6, 0x00, 0x00],  # 0x90 A
        [0x00, 0xFC, 0xC6, 0xFC, 0xC6, 0xFC, 0x00, 0x00],  # 0x91 B
        [0x00, 0xF8, 0xCC, 0xC6, 0xCC, 0xF8, 0x00, 0x00],  # 0x92 D
        [0x00, 0xFE, 0xC0, 0xF8, 0xC0, 0xFE, 0x00, 0x00],  # 0x93 E
        [0x00, 0x7C, 0xC0, 0xCE, 0xC6, 0x7E, 0x00, 0x00],  # 0x94 G
        [0x00, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0x00, 0x00],  # 0x95 H
        [0x00, 0x7E, 0x18, 0x18, 0x18, 0x7E, 0x00, 0x00],  # 0x96 I
        [0x00, 0xC6, 0xEE, 0xFE, 0xD6, 0xC6, 0x00, 0x00],  # 0x97 M
        [0x00, 0xC6, 0xE6, 0xF6, 0xDE, 0xC6, 0x00, 0x00],  # 0x98 N
        [0x00, 0x7C, 0xC6, 0xC6, 0xC6, 0x7C, 0x00, 0x00],  # 0x99 O
        [0x00, 0xFC, 0xC6, 0xFC, 0xCC, 0xC6, 0x00, 0x00],  # 0x9A R
        [0x00, 0x7C, 0xC0, 0x7C, 0x06, 0xFC, 0x00, 0x00],  # 0x9B S
        [0x00, 0xFE, 0x18, 0x18, 0x18, 0x18, 0x00, 0x00],  # 0x9C T
        [0x00, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00, 0x00],  # 0x9D U
        [0x00, 0xC6, 0x6C, 0x38, 0x18, 0x18, 0x00, 0x00],  # 0x9E Y
        [0x00, 0x7C, 0xC0, 0xC0, 0xC0, 0x7C, 0x00, 0x00],  # 0x9F C
    ]
    for i, pat in enumerate(subfont):
        set_tile(bank, 0x90 + i, pat, 0x51)

    # --- 0xA0..0xC3: Unvisited Checkpoints 1..9 (1 = Emerald Green Start, 2..9 = Bright White) ---
    set_block16x16(bank, 0xA0, build_checkpoint_16x16(1, lit=True), 0x31)
    for d in range(2, 10):
        set_block16x16(bank, 0xA0 + (d - 1) * 4, build_checkpoint_16x16(d, lit=False), 0xF1)

    # --- 0xC4..0xE3: Visited Checkpoints 2..9 (Radiant Gold 0xB1!) ---
    for d in range(2, 10):
        set_block16x16(bank, 0xC4 + (d - 2) * 4, build_checkpoint_16x16(d, lit=True), 0xB1)

    # --- 0xE4..0xEB: Remaining Start & Goal Outer Edge Portals (RIGHT & BOTTOM borders) ---
    # 0xE4/0xE5: Start RIGHT (Green 0x31 pointing LEFT into cell)
    set_tile(bank, 0xE4, rows_to_bytes([
        "........","........","........","........","...#....","..##....",".#######","########"
    ]), [0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0xF1])
    set_tile(bank, 0xE5, rows_to_bytes([
        "########",".#######","..##....","...#....","........","........","........","........"
    ]), [0xF1, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31])

    # 0xE6/0xE7: Goal RIGHT (Gold 0xB1 pointing RIGHT out of cell)
    set_tile(bank, 0xE6, rows_to_bytes([
        "........","........","........","........","....#...","....##..","#######.","########"
    ]), [0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xF1])
    set_tile(bank, 0xE7, rows_to_bytes([
        "########","#######.","....##..","....#...","........","........","........","........"
    ]), [0xF1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1])

    # 0xE8/0xE9: Start BOTTOM (Green 0x31 pointing UP into cell)
    set_pair16(bank, 0xE8, 0xE9, [
        "......####......",
        "......####......",
        ".......##.......",
        "......####......",
        ".....######.....",
        "....########....",
        "......####......",
        "......####......",
    ], [0x31, 0x31, 0x31, 0x31, 0x31, 0xF1, 0x31, 0x31])

    # 0xEA/0xEB: Goal BOTTOM (Gold 0xB1 pointing DOWN out of cell)
    set_pair16(bank, 0xEA, 0xEB, [
        "......####......",
        "......####......",
        "......####......",
        "......####......",
        "....########....",
        ".....######.....",
        "......####......",
        ".......##.......",
    ], [0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xF1, 0xB1])

    # --- 0xEC..0xFB: 16 Unpowered Light-Blue Conduit Quadrants (RUNE CIRCUIT & inactive LINK) ---
    blue_col = [0x51] * 8
    for qi, qname in enumerate(("TL", "TR", "BL", "BR")):
        for av in (0, 1):
            for ah in (0, 1):
                pat = build_conduit_quadrant(qname, av, ah)
                set_tile(bank, 0xEC + qi * 4 + av * 2 + ah, pat, blue_col)

    # --- 0xFC..0xFF: 16x16 Emerald Power Source Crystal (RUNE CIRCUIT) ---
    src_grid = [
        "################",
        "#......##......#",
        "#.....####.....#",
        "#....######....#",
        "#...###..###...#",
        "#..###.##.###..#",
        "#.###.####.###.#",
        "####.######.####",
        "####.######.####",
        "#.###.####.###.#",
        "#..###.##.###..#",
        "#...###..###...#",
        "#....######....#",
        "#.....####.....#",
        "#......##......#",
        "################",
    ]
    set_block16x16(
        bank, 0xFC, src_grid,
        [0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0xF1, 0xF1],
        [0x31, 0x31, 0x31, 0x31, 0x31, 0x31, 0xF1, 0xF1],
        [0xF1, 0xF1, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31],
        [0xF1, 0xF1, 0x31, 0x31, 0x31, 0x31, 0x31, 0x31],
    )

    return bank


def build_sprites():
    """Build 16x16 hardware sprites (32 bytes each, 9 sprites = 288 bytes)."""
    spt = bytearray(32 * 9)

    def set_spr16(slot, rows16):
        assert len(rows16) == 16
        base = slot * 32
        for r in range(16):
            val = rows16[r]
            if r < 8:
                spt[base + r] = (val >> 8) & 0xFF
                spt[base + 16 + r] = val & 0xFF
            else:
                spt[base + 8 + (r - 8)] = (val >> 8) & 0xFF
                spt[base + 24 + (r - 8)] = val & 0xFF

    def set_nova_pair(slot_g, slot_c, canvas16):
        g_rows, c_rows = [], []
        for s in canvas16:
            sc = s.replace(" ", "")
            gv = cv = 0
            for ch in sc:
                gv = (gv << 1) | (1 if ch == "Y" else 0)
                cv = (cv << 1) | (1 if ch == "C" else 0)
            g_rows.append(gv)
            c_rows.append(cv)
        set_spr16(slot_g, g_rows)
        set_spr16(slot_c, c_rows)

    # Slot 0 (pat 0): Path Head Cursor (Crisp corner brackets framing 16x16 cell)
    set_spr16(0, [
        0xF81F, 0xF81F, 0xC003, 0xC003, 0xC003, 0x0000, 0x0000, 0x0000,
        0x0000, 0x0000, 0x0000, 0xC003, 0xC003, 0xC003, 0xF81F, 0xF81F,
    ])

    # Slot 1 (pat 4): Next-Target Checkpoint Pulsing Corner Halo (16x16)
    set_spr16(1, [
        0xE007, 0xC003, 0x8001, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000,
        0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x8001, 0xC003, 0xE007,
    ])

    # Slot 2 (pat 8): Hint Diamond Reticle (Exact NOVA: RUNE MATRIX Diamond Ring!)
    set_spr16(2, [
        0x0000, 0x0180, 0x07E0, 0x1FF8, 0x399C, 0x73CE, 0xE7E7, 0xE7E7,
        0xE7E7, 0x73CE, 0x399C, 0x1FF8, 0x07E0, 0x0180, 0x0000, 0x0000,
    ])

    # Slots 3 & 4 (pat 12 & 16): NOVA Idle Overlay (Exact from NOVA: RUNE MATRIX)
    set_nova_pair(3, 4, [
        ".....YYCCYY.....",
        "...YYYYCCYYYY...",
        "..Y...YYYY...Y..",
        "..Y.C.YYYY.C.Y..",
        "..Y.YCYYYYCY.Y..",
        "...Y.YYYYYY.Y...",
        "......YYYY......",
        "....YY....YY....",
        ".....YYCCYY.....",
        "......YCCY......",
        ".....Y....Y.....",
        ".....Y....Y.....",
        ".....Y....Y.....",
        "....YYYCCYYY....",
        "....YYYCCYYY....",
        ".....Y....Y.....",
    ])

    # Slots 5 & 6 (pat 20 & 24): NOVA Wink Smile ^ v o (Checkpoint Reached!)
    set_nova_pair(5, 6, [
        "C....YYCCYY....C",
        "...YYYYCCYYYY...",
        "..Y.YYYYYY...Y..",
        "..Y...YYYY.C.Y..",
        "..Y.YYYYYYCY.Y..",
        "...Y.YY..YY.Y...",
        "......YYYY......",
        "....YY....YY....",
        ".....YYCCYY.....",
        "......YCCY......",
        ".....Y....Y.....",
        ".....Y....Y.....",
        ".....Y....Y.....",
        "....YYYCCYYY....",
        "....YYYCCYYY....",
        ".....Y....Y.....",
    ])

    # Slots 7 & 8 (pat 28 & 32): NOVA Beaming Banzai Joy ^ v ^ (Stage Clear!)
    set_nova_pair(7, 8, [
        "C...YYYCCYYY...C",
        ".C.YYYYCCYYYY.C.",
        "..Y.YYYYYYYY.Y..",
        "..Y...YYYY...Y..",
        "..Y.YYYYYYYY.Y..",
        "...Y.YY..YY.Y...",
        "......YYYY......",
        "....YY....YY....",
        "C....YYCCYY....C",
        "......YCCY......",
        ".....Y....Y.....",
        ".....Y....Y.....",
        "....YYYCCYYY....",
        "....YYYCCYYY....",
        ".....Y....Y.....",
        "................",
    ])

    return bytes(spt)


def build_2048_tiles():
    """
    Build 44 crisp 8x8 tiles (11 ranks x 2x2 = 352B pat + 352B col) for standard 2048:
      Rank 1..11 = 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048
    Loaded dynamically into VRAM 0xC4..0xEF when Mode 8 (2048) is active.
    """
    # 6x10 bold digits for 1-digit tiles (2, 4, 8)
    d6x10 = {
        "2": [
            ".####.",
            "######",
            "##..##",
            "....##",
            "...##.",
            "..##..",
            ".##...",
            "##....",
            "######",
            "######",
        ],
        "4": [
            "...##.",
            "..###.",
            ".####.",
            "##.##.",
            "##.##.",
            "######",
            "######",
            "...##.",
            "...##.",
            "...##.",
        ],
        "8": [
            ".####.",
            "######",
            "##..##",
            "##..##",
            ".####.",
            ".####.",
            "##..##",
            "##..##",
            "######",
            ".####.",
        ],
    }
    # 5x8 crisp digits for 2-digit tiles (16, 32, 64)
    d5x8 = {
        "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
        "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
        "3": [".###.", "#...#", "....#", "..##.", "....#", "....#", "#...#", ".###."],
        "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#.", "...#."],
        "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    }
    # 3x7 compact digits for 3-digit & 4-digit tiles (128, 256, 512, 1024, 2048)
    d3x7 = {
        "0": ["###", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
        "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"],
        "2": ["###", "..#", "..#", "###", "#..", "#..", "###"],
        "4": ["#.#", "#.#", "#.#", "###", "..#", "..#", "..#"],
        "5": ["###", "#..", "#..", "###", "..#", "..#", "###"],
        "6": ["###", "#..", "#..", "###", "#.#", "#.#", "###"],
        "8": ["###", "#.#", "#.#", "###", "#.#", "#.#", "###"],
    }

    # 11 ranks: (text, border_col, main_col, hi_col)
    ranks = [
        ("2",    0x51, 0xF1, 0xF1),  # 1: Light Blue rim, White 2
        ("4",    0x71, 0x71, 0xF1),  # 2: Cyan 4
        ("8",    0x31, 0x31, 0xF1),  # 3: Light Green 8
        ("16",   0x21, 0x31, 0xF1),  # 4: Emerald 16
        ("32",   0xB1, 0xB1, 0xF1),  # 5: Light Yellow 32
        ("64",   0xA1, 0xB1, 0xF1),  # 6: Gold 64
        ("128",  0x91, 0x91, 0xF1),  # 7: Light Red/Orange 128
        ("256",  0x81, 0x91, 0xF1),  # 8: Crimson 256
        ("512",  0xD1, 0xD1, 0xF1),  # 9: Magenta 512
        ("1024", 0xD1, 0x71, 0xF1),  # 10: Magenta rim + Cyan/White 1024
        ("2048", 0xB1, 0xF1, 0xB1),  # 11: Radiant Gold & White Crown 2048!
    ]

    pats, cols = [], []
    for text, c_brd, c_main, c_hi in ranks:
        grid = [["."] * 16 for _ in range(16)]
        # Outer 16x16 beveled frame
        for i in range(1, 15):
            grid[0][i] = "#"
            grid[15][i] = "#"
        if len(text) < 4:
            for i in range(1, 15):
                grid[i][0] = "#"
                grid[i][15] = "#"
        else:
            # 4-digit high-rank special bracket frame (keeps y=4..10 wide open for 15px text)
            for i in (1, 2, 13, 14):
                grid[i][0] = "#"
                grid[i][15] = "#"
            grid[1][1] = grid[1][14] = "#"
            grid[14][1] = grid[14][14] = "#"

        if len(text) == 1:
            g = d6x10[text]
            for r in range(10):
                for c in range(6):
                    if g[r][c] == "#":
                        grid[3 + r][5 + c] = "#"
        elif len(text) == 2:
            for di, ch in enumerate(text):
                g = d5x8[ch]
                x0 = 2 + di * 7
                for r in range(8):
                    for c in range(5):
                        if g[r][c] == "#":
                            grid[4 + r][x0 + c] = "#"
        elif len(text) == 3:
            for di, ch in enumerate(text):
                g = d3x7[ch]
                x0 = 2 + di * 4
                for r in range(7):
                    for c in range(3):
                        if g[r][c] == "#":
                            grid[4 + r][x0 + c] = "#"
        else:
            # 4-digit (1024 / 2048): 4 x 3px + 3 x 1px = 15px at x=0..14 (x=15 clean gap)
            for di, ch in enumerate(text):
                g = d3x7[ch]
                x0 = di * 4
                for r in range(7):
                    for c in range(3):
                        if g[r][c] == "#":
                            grid[4 + r][x0 + c] = "#"

        # Split 16x16 into 4 8x8 tiles: TL, TR, BL, BR (matching DOC_PUT_2X2)
        top_col = [c_brd, c_brd, c_brd, c_main, c_main, c_hi, c_hi, c_main]
        bot_col = [c_main, c_hi, c_main, c_main, c_main, c_brd, c_brd, c_brd]
        for qy in (0, 8):
            qcol = top_col if qy == 0 else bot_col
            for qx in (0, 8):
                sub = ["".join(grid[qy + r][qx:qx + 8]) for r in range(8)]
                pats.append(rows_to_bytes(sub))
                cols.append(list(qcol))
    return pats, cols


def build_circ_src_tiles():
    """
    Build 16 special 8x8 Emerald Power Source quadrant tiles (128B pat + 128B col)
    loaded dynamically into VRAM 0xC4..0xD3 when Mode 3 (RUNE CIRCUIT) is active.
    Index = 0xC4 + quad_idx*4 + (arm_v*2 + arm_h), matching DRAW_CONDUIT_QUAD!
    Features:
      - Distinctive Gold/Emerald corner-bracketed power socket frame
      - Glowing diamond crystal core at center with white specular highlight
      - Thick 4px emerald power terminals ONLY on active connected directions!
    """
    pats, cols = [], []
    for qi, qname in enumerate(("TL", "TR", "BL", "BR")):
        for av in (0, 1):
            for ah in (0, 1):
                grid = [["."] * 8 for _ in range(8)]
                # Outer power socket frame + bold 2px corner brackets
                if qname in ("TL", "TR"):
                    for x in range(8): grid[0][x] = "#"
                    if qname == "TL":
                        grid[1][1] = grid[1][2] = grid[2][1] = "#"
                    else:
                        grid[1][6] = grid[1][5] = grid[2][6] = "#"
                else:
                    for x in range(8): grid[7][x] = "#"
                    if qname == "BL":
                        grid[6][1] = grid[6][2] = grid[5][1] = "#"
                    else:
                        grid[6][6] = grid[6][5] = grid[5][6] = "#"
                if qname in ("TL", "BL"):
                    for y in range(8): grid[y][0] = "#"
                else:
                    for y in range(8): grid[y][7] = "#"

                # Diamond crystal core at inner corner (radius 4px into each quadrant)
                for y in range(8):
                    dy = (7 - y) if qname in ("TL", "TR") else y
                    for x in range(8):
                        dx = (7 - x) if qname in ("TL", "BL") else x
                        if dx + dy <= 4:
                            grid[y][x] = "#"
                        # Hollow inner crystal facet for crisp gem look
                        if dx + dy == 1:
                            grid[y][x] = "."

                # Vertical power terminal (x=6..7 for TL/BL, x=0..1 for TR/BR)
                if av:
                    vxs = (6, 7) if qname in ("TL", "BL") else (0, 1)
                    for y in range(8):
                        for x in vxs:
                            grid[y][x] = "#"
                # Horizontal power terminal (y=6..7 for TL/TR, y=0..1 for BL/BR)
                if ah:
                    hys = (6, 7) if qname in ("TL", "TR") else (0, 1)
                    for y in hys:
                        for x in range(8):
                            grid[y][x] = "#"

                # Per-line TMS9918A colors: Gold rim (0xB1), Emerald body (0x31), White core (0xF1)
                if qname in ("TL", "TR"):
                    col = [0x31 if av else 0xB1, 0xB1, 0x31, 0x31, 0x31, 0x31, 0x31, 0xF1]
                else:
                    col = [0xF1, 0x31, 0x31, 0x31, 0x31, 0x31, 0xB1, 0x31 if av else 0xB1]
                pats.append(rows_to_bytes(["".join(row) for row in grid]))
                cols.append(col)
    return pats, cols


def write_assets(build_dir):
    os.makedirs(build_dir, exist_ok=True)
    b0 = build_bank0()
    b12 = build_bank12()
    spr = build_sprites()
    t2048_pats, t2048_cols = build_2048_tiles()
    cs_pats, cs_cols = build_circ_src_tiles()

    inc_path = os.path.join(build_dir, "assets_data.inc")
    with open(inc_path, "w") as f:
        f.write("; Auto-generated by tools/gen_assets.py (NOVA: RUNE MATRIX series style)\n\n")
        for label, bank in [("BANK0", b0), ("BANK12", b12)]:
            f.write(f"{label}_PATTERNS:\n")
            for i in range(256):
                f.write("    DB " + ", ".join(f"0x{b:02X}" for b in bank[i][0]) + f" ; 0x{i:02X}\n")
            f.write(f"\n{label}_COLORS:\n")
            for i in range(256):
                f.write("    DB " + ", ".join(f"0x{b:02X}" for b in bank[i][1]) + f" ; 0x{i:02X}\n")
            f.write("\n")

        f.write("SPRITE_PATTERNS:\n")
        for i in range(0, len(spr), 16):
            chunk = spr[i:i+16]
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in chunk) + "\n")

        f.write("\nT2048_PATTERNS:\n")
        for i, p in enumerate(t2048_pats):
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in p) + f" ; 0x{0xC4 + i:02X}\n")
        f.write("\nT2048_COLORS:\n")
        for i, c in enumerate(t2048_cols):
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in c) + f" ; 0x{0xC4 + i:02X}\n")

        f.write("\nCIRCSRC_PATTERNS:\n")
        for i, p in enumerate(cs_pats):
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in p) + f" ; 0x{0xC4 + i:02X}\n")
        f.write("\nCIRCSRC_COLORS:\n")
        for i, c in enumerate(cs_cols):
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in c) + f" ; 0x{0xC4 + i:02X}\n")

    print(f"Generated NOVA-series SCREEN 2 assets (Bank0=4KB, Bank1/2=4KB, Sprites={len(spr)}B, 2048={len(t2048_pats)*8}B, CircSrc=128B).")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    write_assets(os.path.join(base, "build"))
