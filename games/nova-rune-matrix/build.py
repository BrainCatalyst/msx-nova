#!/usr/bin/env python3
"""
NOVA: RUNE MATRIX — SCREEN 1 Asset Compiler, Isometric Lookup Table Generator & 32KB MSX1 ROM Builder
Target Hardware: MSX1 (Z80A @ 3.58MHz / TMS9918A SCREEN 1 / AY-3-8910 PSG / 16KB RAM / 32KB ROM)

Implements all specification sections:
  - Section 1: MSX1 Standard 32KB ROM (0x4000-0xBFFF), SCREEN 1 (256x192, 32x24 tiles, single 256-char PGT + 32-byte CT), English UI
  - Section 2: 25-bit board model, 12 line clear masks, 5 piece types / 18 forms, strict XOR -> Anchor -> Line Clear -> Enemy Banish flow
  - Section 3: Puzzle Mode (30 DFS-verified stages, Hand selection, Rotation, 6-deep Undo stack, Retry, Pillars & Eternal Flames)
               Endless Mode (Current/Next/Stock, 10->20 Moves, Single/Double/Triple/Quad/All-Clear/Imp Banish scoring, Imp AI every 4 turns)
  - Section 4: Isometric 5x5 grid renderer (px = 112 + (x-y)*16, py = 32 + (x+y)*8), 4x2 diamond tiles + shared corners,
               5 hardware sprites (#0-#2 cursor preview, #3-#4 imps with VSYNC rotation to prevent 5th-sprite dropout),
               Keyboard + Joystick 1 controls.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from generate_stages import (
    ALL_18_FORMS,
    LINES,
    PIECE_FORM_COUNT,
    PIECE_FORM_START,
    PIECE_FORMS,
)

# =============================================================================
# 1. SCREEN 1 (256 chars, 32 color groups of 8 chars each) PCG & Color Table
# =============================================================================
# Custom Stylized 8x8 Arcade / Fantasy-SciFi Font (Chars 32..95 = Groups 4..11)
# Featuring:
#   - Chiseled geometric bevels & serif flares on A..Z
#   - Distinctive futuristic slash-zero '0' and crisp tabular digits '0'..'9'
#   - High-clarity keycap brackets '[' and ']'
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


def build_pcg_and_colors() -> tuple[bytes, bytes]:
    """
    Constructs the 2048-byte Pattern Generator Table (256 chars x 8 bytes)
    and the 32-byte Color Table (32 groups x 1 byte) for SCREEN 1.

    Group Allocation (each group is 8 characters, char_id // 8):
      Group 0  (0..7)    : Blank, panel borders, dividers (Color: Gray on Black 0xE1)
      Group 1  (8..15)   : Mini-grid UI cells & gauges (Color: Cyan on Dark Blue 0x74)
      Group 2  (16..23)  : Selected/Highlighted Mini-grid UI cells (Color: Light Yellow on Dark Blue 0xB4)
      Group 3  (24..31)  : Used/Dim Mini-grid UI cells & Stone trim (Color: Gray on Dark Blue 0xE4)
      Groups 4..11 (32..95): Standard ASCII Font ' '..'_' (Color: White on Black 0xF1, Group 4-5 Cyan/Yellow accents?
                            Wait: in ASCII:
                            32..39 (Group 4): ' ' ! " # $ % & ' -> White on Black (0xF1)
                            40..47 (Group 5): ( ) * + , - . /   -> White on Black (0xF1)
                            48..55 (Group 6): 0 1 2 3 4 5 6 7   -> Light Yellow on Black (0xB1) for bright arcade numbers!
                            56..63 (Group 7): 8 9 : ; < = > ?   -> Light Yellow on Black (0xB1) for bright arcade numbers!
                            64..95 (Groups 8..11): @ A..Z [ \\ ] ^ _ -> White on Black (0xF1)
      Group 12 (96..103) : Header bar accented characters / icons (Color: Cyan on Dark Blue 0x74)
      Group 13 (104..111): Status / Warning glyphs (Color: Light Red on Black 0x91)
      Group 14 (112..119): Bonus / Clear banner glyphs (Color: Light Green on Black 0x31)
      Group 15 (120..127): Title / Magic emblem glyphs (Color: Magenta on Black 0xD1)

      --- ISOMETRIC BOARD TILES (Chars 128..239) ---
      Each isometric cell is 4x2 chars (32x16 px):
        Center 2x2 chars: (TC_L, TC_R) on top row, (BC_L, BC_R) on bottom row.
        Shared Corner chars: (NW / SE / NE / SW) where 2 or 4 adjacent diamonds meet!
      Let's allocate dedicated 8-char groups for each cell state so each state has its own vibrant TMS9918A color pair!
      Group 16 (128..135): Iso State 0 — UNLIT RUNE STONE (Center 4 + Outer slopes 4)
                           Color: Light Blue on Dark Blue (0x54) -> Crisp carved slate stone!
      Group 17 (136..143): Iso State 1 — LIT RUNE (CYAN) (Center 4 + Outer slopes 4)
                           Color: Cyan on Dark Blue (0x74) -> Glowing cyan magic rune!
      Group 18 (144..151): Iso State 2 — ETERNAL FLAME (ANCHOR) (Center 4 + Flame crown 4)
                           Color: Light Yellow on Dark Red (0xB6) -> Blazing red/yellow sacred flame!
      Group 19 (152..159): Iso State 3 — SEALED PILLAR (BLOCKED) (Center 4 + 3D Pillar roof +8px 4)
                           Color: Gray on Black (0xE1) -> Towering stone monolith (+8px vertical protrusion)!
      Group 20 (160..167): Iso State 4 — LINE CLEAR FLASH (Center 4 + Flash corners 4)
                           Color: White on Cyan (0xF7) -> High-energy line clear flash!
      Group 21 (168..175): Iso Shared Corners (Bitmask 0..7 of (TopCell_Bit0 | BottomCell_Bit1 | Lit_Accent))
                           Color: Light Blue on Dark Blue (0x54)
      Group 22 (176..183): Iso Shared Corners (Bitmask 8..15 with Lit Cyan highlight)
                           Color: Cyan on Dark Blue (0x74)
      Group 23 (184..191): Iso Outer Rim & Pedestal Base (3D stone thickness under the bottom edges of the 5x5 board)
                           Color: Gray on Dark Blue (0xE4)
    """
    pgt = bytearray(2048)
    ct = bytearray(32)

    def set_char(cid: int, rows: list[int]) -> None:
        assert 0 <= cid < 256 and len(rows) == 8
        for r in range(8):
            pgt[cid * 8 + r] = rows[r] & 0xFF

    # Default all color groups to White on Black (0xF1)
    for g in range(32):
        ct[g] = 0xF1

    # --- Group 0 (0..7): Blank & Ornate Double-Bevel Message Window Frame (Light Blue on Black 0x51) ---
    ct[0] = 0x51
    set_char(0, [0x00] * 8)  # 0: Empty black
    set_char(1, [0x3F, 0x7F, 0x63, 0x67, 0x64, 0x60, 0x60, 0x60])  # 1: Ornate TL Corner
    set_char(2, [0xFF, 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00])  # 2: Double Top Horizontal Border
    set_char(3, [0xFC, 0xFE, 0xC6, 0xE6, 0x26, 0x06, 0x06, 0x06])  # 3: Ornate TR Corner
    set_char(4, [0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60])  # 4: Double Left Vertical Border
    set_char(5, [0x06, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06])  # 5: Double Right Vertical Border
    set_char(6, [0x60, 0x60, 0x60, 0x64, 0x67, 0x63, 0x7F, 0x3F])  # 6: Ornate BL Corner
    set_char(7, [0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xFF])  # 7: Double Bottom Horizontal Border

    # --- Group 1 (8..15): Mini-grid & Gauge Tiles (Cyan on Black 0x71) ---
    # Replacing the Dark Blue background and huge hollow rings with a clean Black background (0x71),
    # tiny 2x2 center dots for empty grid cells, and bold diamond crystals for active runes!
    ct[1] = 0x71
    set_char(8,  [0x00, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0x00])  # Mini-grid empty pinpoint dot
    set_char(9,  [0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0x7E, 0x3C, 0x18])  # Mini-grid filled diamond rune (Cyan)
    set_char(10, [0xFF, 0x00, 0x7E, 0x7E, 0x7E, 0x7E, 0x00, 0xFF])  # Moves bar full segment
    set_char(11, [0xFF, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0xFF])  # Moves bar empty segment
    set_char(12, [0x18, 0x3C, 0x7E, 0xDB, 0xFF, 0x7E, 0x3C, 0x18])  # Diamond rune icon
    set_char(13, [0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55])  # Dither fill
    set_char(14, [0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0xFF, 0xFF])  # Double horizontal rule
    set_char(15, [0x06, 0x06, 0x06, 0x26, 0xE6, 0xC6, 0xFE, 0xFC])  # Ornate BR Corner (Cyan accent)

    # Also put Ornate BR Corner in Group 25 (char 204, Light Blue on Black 0x51) so it matches Group 0!

    # --- Group 2 (16..23): Highlighted Hand / Mini-grid (Light Yellow on Black 0xB1) ---
    ct[2] = 0xB1
    set_char(16, [0x00, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0x00])  # Selected mini-grid empty pinpoint dot
    set_char(17, [0x18, 0x3C, 0x7E, 0xDB, 0xDB, 0x7E, 0x3C, 0x18])  # Selected mini-grid filled diamond (Yellow)
    set_char(18, [0x10, 0x18, 0x1C, 0x1E, 0x1C, 0x18, 0x10, 0x00])  # Cursor arrow '>'
    set_char(19, [0x08, 0x18, 0x38, 0x78, 0x38, 0x18, 0x08, 0x00])  # Cursor arrow '<'
    set_char(20, [0x18, 0x3C, 0x7E, 0xFF, 0x7E, 0x3C, 0x18, 0x00])  # Star / Crown
    set_char(21, [0x3C, 0x7E, 0xFF, 0xFF, 0x7E, 0x3C, 0x18, 0x3C])  # Sacred goblet

    # --- Group 3 (24..31): Used Hand / Dimmed UI (Gray on Black 0xE1) ---
    ct[3] = 0xE1
    set_char(24, [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])  # Used mini-grid empty (blank)
    set_char(25, [0x00, 0x00, 0x18, 0x24, 0x24, 0x18, 0x00, 0x00])  # Used mini-grid small hollow ring

    # --- Groups 4..11 (32..95): ASCII Font ---
    ct[4] = 0xF1   # ' '..''' White on Black
    ct[5] = 0xF1   # '('..'/' White on Black
    ct[6] = 0xB1   # '0'..'7' Light Yellow on Black
    ct[7] = 0xB1   # '8'..'?' Light Yellow on Black
    ct[8] = 0xF1   # '@'.. 'G' White on Black
    ct[9] = 0xF1   # 'H'.. 'O' White on Black
    ct[10] = 0xF1  # 'P'.. 'W' White on Black
    ct[11] = 0xF1  # 'X'.. '_' White on Black

    for ch, pat in FONT_MAP.items():
        set_char(ord(ch), pat)

    # --- Group 12..15 (96..127): Colored Uppercase/Accent Text & NOVA Hooded Head Tiles ---
    ct[12] = 0x71  # Cyan on Black
    ct[13] = 0x91  # Light Red on Black
    ct[14] = 0x3B  # Light Green (3) on Light Yellow (11): NOVA's Emerald Hood + Golden Tiara & Face!
    ct[15] = 0xD1  # Magenta on Black
    # Put decorative banner glyphs in 96..103
    set_char(96,  [0xFF, 0x00, 0x3C, 0x7E, 0x7E, 0x3C, 0x00, 0xFF])  # Header left ornament
    set_char(97,  [0xFF, 0x00, 0xFF, 0x00, 0x00, 0xFF, 0x00, 0xFF])  # Header bar line
    set_char(104, [0x3C, 0x7E, 0xDB, 0xFF, 0xFF, 0x7E, 0x66, 0x00])  # Imp skull icon (Red)

    # Group 14 (112..119, Color 0x3B = Light Green 3 on Light Yellow 11):
    #   Wait: in Group 14, bit=1 is Emerald Green (3) and bit=0 is Golden/Skin Light Yellow (11)!
    #   Since the entire 8x8 tile is filled with either Green (1) or Yellow/Skin (0), let's make sure
    #   the 16x16 2-head-tall NOVA's Hooded Head (two 8x8 tiles side-by-side at Col 15 & Col 16, Row 2,
    #   or a full 16x8 / 8x8 hood) doesn't have yellow corners outside the hood!
    #   Wait: how do we avoid yellow corners outside the rounded top of the hood if BG=Yellow (11)?
    #   Let's check! If BG=Black (1) and FG=Light Green (3) (`ct = 0x31`) or Medium Green (2) (`ct = 0x21`),
    #   OR if the center 8x8 face tile is 100% enclosed inside the emerald hood (so all 4 corners of that 8x8
    #   tile ARE inside the green hood!), while the outer hood rim around it uses Green on Black (`0x31` / `0x21`)!
    #   HOLD EVERYTHING!!
    #   Think about that:
    #   If NOVA is a rich 2-head-tall (2頭身) character spanning 24x24 pixels (Cols 14..16, Rows 2..4)
    #   or 32x24 pixels (Cols 14..17, Rows 2..4):
    #   - Look at her head in the center tile `(Col 15, Row 2)`:
    #     If `(Col 15, Row 2)` is 100% INSIDE her hood (rows 0..7, cols 0..7 are all part of her hood and face!),
    #     then `(Col 15, Row 2)` has NO exterior background corners at all!
    #     Every single pixel of `(Col 15, Row 2)` is either:
    #       * Bit `1` = **Emerald Green (`3`)**: The thick rounded hood cowl, the emerald center jewel on her forehead tiara,
    #         her emerald eyes, and the green collar clasp under her chin!
    #       * Bit `0` = **Light Yellow / Warm Ivory (`11`)**: Her golden forehead tiara band, her flowing golden-brown hair strands
    #         inside the hood, and her face/cheeks/chin!
    #   - And what frames `(Col 15, Row 2)` on the left `(Col 14, Row 2)` and right `(Col 16, Row 2)` (and top)?
    #     Green-on-Black tiles (`0x21` Medium Green on Black / `0x31` Light Green on Black) that form the rounded outer slopes
    #     of her emerald hood, her raised right casting hand with glowing cyan/gold runes, and her left hand holding the
    #     diamond-headed summoner staff!
    #
    #   LET'S VERIFY THIS!
    #   In `(Col 15, Row 2)` (8x8 pixels, `ct[14] = 0x2B` Medium Green `2` on Light Yellow `11`, or `0x3B` Light Green `3` on Light Yellow `11`):
    #   Let's trace every row of `(Col 15, Row 2)` when `1` = Forest/Emerald Green (`2`) and `0` = Golden Ivory (`11`):
    #     Row 0: `11111111` (`0xFF`) -> Top of the Emerald Hood dome (100% Green across all 8 pixels!)
    #     Row 1: `11011011` (`0xDB`) -> Golden Tiara Band (`0`) with central Emerald Jewel (`11` in center) and Green Hood sides (`11`)!
    #     Row 2: `10010001` (`0x91`) -> Golden Tiara lower rim & hair (`00`) + Emerald Jewel tip (`1`) + Green Hood sides (`1`)!
    #     Row 3: `10110110`? Wait: symmetric 8px face:
    #            Cols 0 and 7 are always `1` (the left and right Emerald Hood edges framing her face!).
    #            Inside cols 1..6 (6 pixels wide):
    #            - Row 1: `1 101101 1` -> wait: for exact symmetry across 8 pixels (cols 0..7):
    #              * Cols 0, 7 = `1` (Emerald Hood left/right cowl wall!)
    #              * Row 0: `11111111` (`0xFF`) -> Solid Emerald Hood Arch
    #              * Row 1: `11000011` (`0xC3`) -> Deep hood shadow + top of Golden Tiara
    #              * Row 2: `10100101` (`0xA5`) -> Golden Tiara (`0`) + Center Emerald Gem (`0` or `1`: `10011001` = `0x99` has `11` Emerald Gem in the exact center cols 3..4, flanked by `00` Golden Tiara on cols 1..2 and 5..6, framed by `1` Hood on cols 0 and 7!)
    #              * Row 3: `10000001` (`0x81`) -> Forehead & Golden Hair bangs (`000000`) framed by Hood (`1..1`)
    #              * Row 4: `10100101` (`0xA5`) -> Large expressive Emerald Eyes (`1` at col 2 and col 5) on Ivory Face (`0`), framed by Hood (`1` at col 0, 7)!
    #              * Row 5: `10000001` (`0x81`) -> Cheeks & Nose (`000000`) framed by Hood (`1..1`)
    #              * Row 6: `11000011` (`0xC3`) -> Tapered Chin (`0000`) + Hood/Hair curving in (`11..11`)
    #              * Row 7: `11100111` (`0xE7`) -> Neck/Golden Brooch (`00` at cols 3..4) + Emerald Cloak Collar (`111..111`)!
    #
    #   WAIT A SECOND! Look at that 8x8 tile (`112` in Group 14 with `ct[14] = 0x2B`, Medium Green `2` on Light Yellow `11`):
    #   - Every pixel on the outer boundary of that 8x8 tile (Row 0, Col 0, Col 7, and Row 7 cols 0..2, 5..7) is **`1` (Green)**!
    #   - It seamlessly connects on the left (`Col 14, Row 2`) and right (`Col 16, Row 2`) to the outer Emerald Hood slopes (which are Green on Black `0x21`), so there is **ZERO yellow square bleeding outside the hood**, while inside the hood she has a **Golden Tiara with a central Emerald Gem, Golden Hair, Ivory Face, Emerald Eyes, and a Golden Collar Clasp**!
    # --- Group 14 (112..119, Color: Medium Emerald Green 2 on Black 0x21):
    #     NOVA the Summoner — 16x24 2-Head-Tall (2頭身) Rounded Emerald Hood, Torso & Pleated Skirt!
    #     Combined with Hardware Overlay Sprites #5 (Gold/Ivory 11) and #6 (Cyan/Emerald Gem 7)
    #     at (X = 120, Y_attr = 17, covering Cols 15..16, y = 2..17), this renders a 4-color
    #     high-detail 2-head-tall hooded summoner on a 100% pure Black background (zero boxy edges!).
    ct[14] = 0x21  # Medium Emerald Green (2) on Pure Black (1)

    # Helper: compile a 16-wide x 8-tall slice of NOVA's 16x24 BG green mask ('G' = 1, '.' = 0)
    # into a Left 8x8 tile and Right 8x8 tile!
    def set_char_pair16(left_idx: int, right_idx: int, rows16_str: list[str]) -> None:
        assert len(rows16_str) == 8
        l_rows = []
        r_rows = []
        for s in rows16_str:
            s_clean = s.replace(" ", "")
            assert len(s_clean) == 16, f"Expected 16 chars, got {len(s_clean)}: {s_clean}"
            val = 0
            for ch in s_clean:
                val = (val << 1) | (1 if ch == "G" else 0)
            l_rows.append((val >> 8) & 0xFF)
            r_rows.append(val & 0xFF)
        set_char(left_idx, l_rows)
        set_char(right_idx, r_rows)

    # 112 (Col 15, Row 2) & 113 (Col 16, Row 2):
    #   16x8 Wide Rounded 2-Head-Tall Emerald Hood Cowl (with pure Black inner face cavity
    #   so any facial expression & 1px vertical jump bounce renders with zero green bleed!)
    set_char_pair16(112, 113, [
        ". . . . G G G G G G G G . . . .",  # y=0: Pointed-arch Emerald Hood Crown
        ". . G G G G G G G G G G G G . .",  # y=1: Wide rounded Emerald Hood Dome
        ". G G G . . . . . . . . G G G .",  # y=2: Hood arch + dark cavity for Tiara Crest
        ". G G . . . . . . . . . . G G .",  # y=3: Wide Hood Cowl walls
        "G G G . . . . . . . . . . G G G",  # y=4: Hood walls + dark cavity for Brows/Forehead
        "G G G . . . . . . . . . . G G G",  # y=5: Hood walls + dark cavity for Eyes (Idle/Wink/Joy!)
        "G G G . . . . . . . . . . G G G",  # y=6: Hood walls + dark cavity for Lower Eyes/Cheeks
        ". G G G . . . . . . . . G G G .",  # y=7: Hood curving inward around smiling cheeks
    ])

    # 114 (Col 15, Row 3) & 115 (Col 16, Row 3):
    #   16x8 Emerald Cloak Collar, Shoulders & Chibi Robe Torso (with dark chin & sleeve seam contours!)
    set_char_pair16(114, 115, [
        ". G G G . . . . . . . . G G G .",  # y=8 : Hood cowl base + dark contour around Ivory chin
        ". G G G G G . . . . G G G G G .",  # y=9 : 1px black chin shadow above Golden Collar Brooch!
        "G G G G G G G G G G G G G G G G",  # y=10: Wide Emerald Cloak Shoulders (Brooch overlaid by #5/#6)
        "G G G G G . G G G G . G G G G G",  # y=11: Brooch lower shadow contour on Emerald Chest
        "G G . G G G G G G G G G G . G G",  # y=12: Dark sleeve-to-torso fold + Emerald Chest
        "G G . G G G G G G G G G G . G G",  # y=13: Dark sleeve-to-torso fold + Emerald Chest
        ". G . G G G G G G G G G G . G .",  # y=14: Tapered Chibi Waist + Bell Sleeve tips
        ". . . G G G G G G G G G G . . .",  # y=15: Waist (covered by Golden Waist Belt on Sprite #5!)
    ])

    # 116 (Col 15, Row 4) & 117 (Col 16, Row 4):
    #   16x8 Flared Pleated Emerald Skirt & Cute Chibi Boots (Idle Pose)
    set_char_pair16(116, 117, [
        ". . G G G G G G G G G G G G . .",  # y=16: Upper Skirt flaring below Golden Waist Belt
        ". G G G G G G . . G G G G G G .",  # y=17: Flared Emerald Skirt + center robe opening
        ". G G G G G G . . G G G G G G .",  # y=18: Flared Emerald Skirt
        "G G G . G G G . . G G G . G G G",  # y=19: Deep vertical Emerald Skirt pleats
        "G G G . G G G . . G G G . G G G",  # y=20: Deep vertical Emerald Skirt pleats
        "G G G G G G G . . G G G G G G G",  # y=21: Rich Emerald Robe Hem
        ". . . G G G . . . . G G G . . .",  # y=22: Cute 2-head-tall Boots peeking under robe!
        ". . . . . . . . . . . . . . . .",  # y=23: Clean 1px margin above glowing pedestal
    ])

    # 118 (Col 15, Row 4) & 119 (Col 16, Row 4):
    #   16x8 Dynamic Swirling Emerald Skirt & Action Stance Boots (Staff-Swing & 360-Spin)
    set_char_pair16(118, 119, [
        ". . G G G G G G G G G G G G . .",
        ". G G G G G . G G . G G G G G .",
        "G G G G . G G G . G G G . G G G",
        "G G G . G G G . . G G G . G G G",
        ". G G G G G . . . . G G G G G .",
        ". . G G G G G G G G G G G G . .",
        ". . G G G . . . . . . G G G . .",
        ". . . . . . . . . . . . . . . .",
    ])

    set_char(120, [0x18, 0x3C, 0x66, 0xC3, 0xC3, 0x66, 0x3C, 0x18])  # Magic matrix sigil (Magenta)

    # --- Group 26 (208..215): High-Contrast Rounded Keycap Badges (Black text on Cyan Pill 0x17) ---
    # Wait: if we draw a 7x7 rounded pill with 1s (Cyan) and carve the letter inside with 0s (Black),
    # then Color = Cyan on Black (0x71) or Light Blue on Black (0x51) or Light Yellow on Black (0xB1)
    # makes the outside of the 7x7 pill 100% BLACK (so adjacent badges never merge!) and the inside of the
    # pill solid colored with crisp black carved letters!
    # Let's check that!
    # With ct[26] = 0x71 (Cyan FG on Black BG):
    #   - Row 0: 0x7C (.#####..) -> rounded top cap (cols 1..5 are Cyan, col 0,6,7 are Black!)
    #   - Rows 1..5: 0xFE (#######.) with the letter carved out as 0s (Black)!
    #   - Row 6: 0x7C (.#####..) -> rounded bottom cap!
    #   - Row 7: 0x00 (........) -> 1px black vertical spacing between stacked keycaps!
    # That gives a TRUE rounded 7x7 keycap badge with 1px black margin on the right AND 1px black margin
    # on the bottom, so stacked keycaps have clean separation and NEVER touch!
    ct[26] = 0x71  # Cyan Keycap Pill with Black Carved Letters (and 1px Black outer margin!)
    # 208: Keycap (Z)
    set_char(208, [
        0x7C,  # .#####..
        0x82,  # #.....#. (top bar of Z carved)
        0xF6,  # ####.##.
        0xEE,  # ###.###.
        0xDE,  # ##.####.
        0x82,  # #.....#. (bottom bar of Z carved)
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 209: Keycap (X)
    set_char(209, [
        0x7C,  # .#####..
        0xBA,  # #.###.#.
        0xD6,  # ##.#.##.
        0xEE,  # ###.###.
        0xD6,  # ##.#.##.
        0xBA,  # #.###.#.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 210: Keycap (C)
    set_char(210, [
        0x7C,  # .#####..
        0xC6,  # ##...##.
        0xBE,  # #.#####.
        0xBE,  # #.#####.
        0xBE,  # #.#####.
        0xC6,  # ##...##.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 211: Keycap (U)
    set_char(211, [
        0x7C,  # .#####..
        0xBA,  # #.###.#.
        0xBA,  # #.###.#.
        0xBA,  # #.###.#.
        0xBA,  # #.###.#.
        0xC6,  # ##...##.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 212: Keycap (R)
    set_char(212, [
        0x7C,  # .#####..
        0x86,  # #....##.
        0xBA,  # #.###.#.
        0x86,  # #....##.
        0xB6,  # #.##.##.
        0xBA,  # #.###.#.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 213: Keycap (Q)
    set_char(213, [
        0x7C,  # .#####..
        0xC6,  # ##...##.
        0xBA,  # #.###.#.
        0xBA,  # #.###.#.
        0xB2,  # #.##..#.
        0xCA,  # ##..#.#.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 214: Keycap (A) (for Joystick/Trigger A)
    set_char(214, [
        0x7C,  # .#####..
        0xEE,  # ###.###.
        0xD6,  # ##.#.##.
        0xBA,  # #.###.#.
        0x82,  # #.....#.
        0xBA,  # #.###.#.
        0x7C,  # .#####..
        0x00,  # ........
    ])
    # 215: Keycap (B) (for Joystick/Trigger B)
    set_char(215, [
        0x7C,  # .#####..
        0x86,  # #....##.
        0xBA,  # #.###.#.
        0x86,  # #....##.
        0xBA,  # #.###.#.
        0x86,  # #....##.
        0x7C,  # .#####..
        0x00,  # ........
    ])

    # --- Group 27 & 28 (216..231): Soft Slate-Blue Sub-Font for Action Labels (Light Blue on Black 0x51) ---
    # Why did `[Z]PUT [X]ROT [C]CRD` look clunky?
    # 1. Because `[Z]` took 3 whole characters out of 6, forcing ugly 3-letter abbreviations `CRD`, `UND`, `RST`!
    # 2. Now that the Keycap Badge `(Z)` takes ONLY 1 CHARACTER (char 208..213), we have 4..5 characters
    #    right next to it to write FULL, natural English words:
    #      `(Z) PLACE` (or `PUT`)
    #      `(X) ROTATE` (or `TURN`)
    #      `(C) CARD`
    #      `(U) UNDO`
    #      `(R) RETRY`
    #      `(Q) QUIT`
    #      `(X) STOCK`
    # 3. And by rendering the action label in a sleek 6px-tall Slate-Blue sub-font (Groups 27 & 28, `ct = 0x51`),
    #    it creates a clear visual hierarchy between the bright Cyan Keycap Badge `(Z)` and its soft Blue label `PLACE`,
    #    with 2 pixels of vertical breathing room between rows!
    ct[27] = 0x51  # Light Blue on Black
    ct[28] = 0x51  # Light Blue on Black
    # Map the 16 letters needed for full English action labels:
    #   216:'A', 217:'C', 218:'D', 219:'E', 220:'I', 221:'K', 222:'L', 223:'N',
    #   224:'O', 225:'P', 226:'Q', 227:'R', 228:'S', 229:'T', 230:'U', 231:'Y'
    SUBFONT_16 = [
        ("A", [0x00, 0x38, 0x6C, 0xFE, 0xC6, 0xC6, 0x00, 0x00]),  # 216
        ("C", [0x00, 0x7C, 0xC0, 0xC0, 0xC0, 0x7C, 0x00, 0x00]),  # 217
        ("D", [0x00, 0xF8, 0xCC, 0xC6, 0xCC, 0xF8, 0x00, 0x00]),  # 218
        ("E", [0x00, 0xFE, 0xC0, 0xF8, 0xC0, 0xFE, 0x00, 0x00]),  # 219
        ("I", [0x00, 0x7E, 0x18, 0x18, 0x18, 0x7E, 0x00, 0x00]),  # 220
        ("K", [0x00, 0xC6, 0xCC, 0xF0, 0xCC, 0xC6, 0x00, 0x00]),  # 221
        ("L", [0x00, 0xC0, 0xC0, 0xC0, 0xC0, 0xFE, 0x00, 0x00]),  # 222
        ("N", [0x00, 0xC6, 0xE6, 0xF6, 0xDE, 0xC6, 0x00, 0x00]),  # 223
        ("O", [0x00, 0x7C, 0xC6, 0xC6, 0xC6, 0x7C, 0x00, 0x00]),  # 224
        ("P", [0x00, 0xFC, 0xC6, 0xFC, 0xC0, 0xC0, 0x00, 0x00]),  # 225
        ("Q", [0x00, 0x7C, 0xC6, 0xC6, 0xCE, 0x7E, 0x03, 0x00]),  # 226
        ("R", [0x00, 0xFC, 0xC6, 0xFC, 0xCC, 0xC6, 0x00, 0x00]),  # 227
        ("S", [0x00, 0x7C, 0xC0, 0x7C, 0x06, 0xFC, 0x00, 0x00]),  # 228
        ("T", [0x00, 0xFE, 0x18, 0x18, 0x18, 0x18, 0x00, 0x00]),  # 229
        ("U", [0x00, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00, 0x00]),  # 230
        ("Y", [0x00, 0xC6, 0x6C, 0x38, 0x18, 0x18, 0x00, 0x00]),  # 231
    ]
    for idx, (_ch, rows) in enumerate(SUBFONT_16):
        set_char(216 + idx, rows)

    # --- Group 29, 30, 31 (232..255): NOVA the Summoner (2-Head-Tall Detailed Hooded Character!) ---
    # Matching the reference artwork ("召喚士ノーバ / NOVA: THE SUMMONER"):
    #   - Center Face `(Col 15, Row 2)` & Center Torso `(Col 15, Row 3)` use Group 14 (`0x2B`: Medium Green 2 on Gold/Ivory 11),
    #     giving her an Emerald Hood, Golden Tiara with Center Emerald Gem, Expressive Emerald Eyes on Ivory Face,
    #     Golden Collar Brooch, Double Vertical Gold Embroidery Trim, and Ornate Gold Waist Belt & Buckle!
    #   - Group 30 (240..247, Color `0x21`: Medium Green 2 on Black 1):
    #     Forms the outer curved Emerald Hood Cowl, Wide Bell Sleeves, and Flared Emerald Skirt on a pure Black background!
    #   - Group 29 (232..239, Color `0xB1`: Light Yellow/Gold 11 on Black 1):
    #     Forms her Raised Right Summoning Hand with Floating Rune Circle (`Col 14, Row 2`),
    #     and her Ornate Diamond-Headed Summoner Staff (`Col 16, Row 2..3`), plus Full Staff-Swing Action Frames!
    ct[29] = 0xB1  # Light Yellow / Gold on Black (Summoning Hand + Floating Runes + Diamond-Headed Staff!)
    # 232: Raised Right Hand + Floating Rune Arc (Col 14, Row 2 — Idle Phase A)
    set_char(232, [
        0x06,  # .....##. (Floating Rune top-left of hood!)
        0x19,  # ...##..#
        0x20,  # ..#..... (Sparkle)
        0x52,  # .#.#..#. (Open 5-finger Summoning Hand!)
        0x76,  # .###.##. (Palm & thumb)
        0x3C,  # ..####.. (Wrist bracer)
        0x18,  # ...##...
        0x03,  # ......## (Gold shoulder trim connecting to Col 15)
    ])
    # 233: Raised Right Hand + Floating Rune Arc (Col 14, Row 2 — Idle Phase B / Pulse)
    set_char(233, [
        0x0D,  # ....##.# (Floating Rune pulsing!)
        0x32,  # ..##..#.
        0x04,  # .....#..
        0x52,  # .#.#..#. (Open 5-finger Summoning Hand)
        0x76,  # .###.##.
        0x3C,  # ..####..
        0x18,  # ...##...
        0x03,  # ......##
    ])
    # 234: Diamond-Headed Summoner Staff Top + Floating Rune (Col 16, Row 2 — Idle)
    #      Matches the artwork's ornate open-diamond spear/staff head with inner gem!
    set_char(234, [
        0x18,  # ...##... (Diamond Staff Finial Tip)
        0x3C,  # ..####..
        0x66,  # .##..##. (Open Diamond Frame)
        0xDB,  # ##.##.## (Inner Jewel Core inside Diamond Head!)
        0x66,  # .##..##. (Lower Diamond Frame)
        0x3C,  # ..####.. (Ornate Filigree Neck)
        0x98,  # #..##... (Floating Rune + Staff Shaft)
        0x18,  # ...##... (Staff Shaft)
    ])
    # 235: Left Hand Gripping Staff + Wide Bell Sleeve Cuff (Col 16, Row 3 — Idle)
    set_char(235, [
        0xD8,  # ##.##... (Shoulder & Staff Shaft)
        0xF8,  # #####... (Upper Arm + Staff)
        0xFC,  # ######.. (Left Hand fingers gripping Staff!)
        0xFE,  # #######. (Ornate Gold-Trimmed Bell Sleeve Cuff)
        0xDE,  # ##.####. (Draping Wide Bell Sleeve + Staff Shaft)
        0x9C,  # #..###..
        0x18,  # ...##... (Staff Shaft)
        0x18,  # ...##...
    ])
    # 236: Staff Swing Wind-Up — Diamond Staff Raised High Over Head (Col 16, Row 2)
    set_char(236, [
        0x38,  # ..###... (Raised Diamond Staff Head + Sparkles!)
        0x7C,  # .#####..
        0xD6,  # ##.#.##.
        0x7C,  # .#####..
        0x38,  # ..###...
        0x70,  # .###.... (Angled Staff Shaft)
        0xE0,  # ###.....
        0xC0,  # ##......
    ])
    # 237: Staff Swing Slash — Diagonal Staff Strike (Col 16, Row 3)
    set_char(237, [
        0xC0,  # ##...... (Staff slashing down-right!)
        0xF0,  # ####....
        0x7C,  # .#####..
        0x3F,  # ..###### (Diamond Staff Head striking!)
        0x1B,  # ...##.##
        0x0F,  # ....####
        0x26,  # ..#..##.
        0x48,  # .#..#...
    ])
    # 238: Staff Swing Impact — Golden Rune Circle Burst (Col 16, Row 4)
    set_char(238, [
        0x49,  # .#..#..# (Bursting Rune Sigils!)
        0x2A,  # ..#.#.#.
        0x1C,  # ...###..
        0xFF,  # ########
        0x7F,  # .#######
        0x3E,  # ..#####.
        0x1C,  # ...###..
        0x08,  # ....#...
    ])
    # 239: Staff Lower Shaft & Floating Rune (Col 16, Row 4 — Idle)
    set_char(239, [
        0x98,  # #..##... (Skirt edge + Staff lower shaft)
        0x98,  # #..##...
        0x18,  # ...##...
        0x18,  # ...##...
        0x18,  # ...##...
        0x10,  # ...#.... (Staff base tip)
        0x00,  # ........
        0x00,  # ........
    ])

    # Group 30 (240..247, Color: Medium Emerald Green 2 on Black 0x21):
    #   NOVA's Wide Bell Sleeves, Outer Skirt Flares, & 360-Spin Profile Hoods/Cloaks!
    ct[30] = 0x21  # Medium/Forest Green (2) on Black (1) — Rich Emerald Robes!
    # 240: Right Wide Bell Sleeve (Draping below her raised right hand at Col 14, Row 3)
    set_char(240, [
        0x3F,  # ..###### (Forearm & Wide Bell Sleeve opening!)
        0x7F,  # .#######
        0x7B,  # .####.## (Dark inner sleeve fold)
        0x7D,  # .#####.#
        0x3F,  # ..###### (Deep hanging bell sleeve cuff)
        0x1F,  # ...#####
        0x07,  # .....### (Cloak edge)
        0x03,  # ......##
    ])
    # 241: Outer Left Flared Emerald Skirt Edge (Col 14, Row 4 — Idle / Action)
    set_char(241, [
        0x03,  # ......## (Flared left skirt hem)
        0x07,  # .....###
        0x0F,  # ....####
        0x1F,  # ...#####
        0x3F,  # ..######
        0x1F,  # ...#####
        0x00,  # ........
        0x00,  # ........
    ])
    # 242: Outer Right Flared Emerald Skirt Edge (Col 17, Row 4 — Wind-Up / Spin)
    set_char(242, [
        0xC0,  # ##...... (Flared right skirt hem)
        0xE0,  # ###.....
        0xF0,  # ####....
        0xF8,  # #####...
        0xFC,  # ######..
        0xF8,  # #####...
        0x00,  # ........
        0x00,  # ........
    ])
    # 243 & 244: Spin 90-deg Left-Profile 16x8 Pointed Emerald Hood Cowl (Cols 15..16, Row 2)
    set_char_pair16(243, 244, [
        ". . . G G G G G G G G . . . . .",
        ". . G G G G G G G G G G G . . .",
        ". G G G . . G G G G G G G G . .",
        "G G G . . . . G G G G G G G G .",
        ". . . . . . . G G G G G G G G .",
        ". . . . . . . G G G G G G G G .",
        ". . . . . . . G G G G G G G . .",
        ". . . G G . . G G G G G G . . .",
    ])
    # 245 & 246: Spin 90-deg Left-Profile 16x8 Swirling Emerald Cloak (Cols 15..16, Row 3)
    set_char_pair16(245, 246, [
        ". . . G G G G G G G G G G . . .",
        ". . G G G G G G G G G G G G . .",
        ". G G G G G G G G G G G G G G .",
        "G G G G G . G G G G G G G G G G",
        "G G G G . . G G G G G G G . G G",
        ". G G G G G G G G G G G . . . .",
        ". . G G G G G G G G G G G . . .",
        ". . . G G G G G G G G G G G . .",
    ])
    # 247: Spin 270-deg Right-Profile Pointed Hood Right Half (Col 16, Row 2; pairs with 112 at Col 15, Row 2)
    set_char(247, [
        0xE0,  # ###.....
        0xF8,  # #####...
        0xCC,  # ##..###.
        0x86,  # #....###
        0x80,  # #.......
        0x80,  # #.......
        0x80,  # #.......
        0x98,  # #..##...
    ])

    # Group 31 (248..255, Color: Light Yellow on Black 0xB1):
    #   Spinning Staff Vortex & Ornate Message Box Gold Corner Gems!
    ct[31] = 0xB1
    set_char(248, [0x03, 0x06, 0x0C, 0x18, 0x30, 0x60, 0xC0, 0x80])  # Spin Staff Slash /
    set_char(249, [0x00, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x00])  # Spin Staff Horizontal -
    set_char(250, [0x80, 0xC0, 0x60, 0x30, 0x18, 0x0C, 0x06, 0x03])  # Spin Staff Backslash \
    set_char(251, [0x18, 0x66, 0x42, 0x99, 0x99, 0x42, 0x66, 0x18])  # Spin Floating Rune Ring
    set_char(252, [0xFF, 0x00, 0xFF, 0x18, 0x3C, 0x18, 0x00, 0x00])  # Ornate Top Frame Center Gem
    set_char(253, [0x00, 0x18, 0x3C, 0x7E, 0x3C, 0x18, 0x00, 0x00])  # Hint Bullet Gem
    set_char(254, [0x24, 0x7E, 0xFF, 0x7E, 0x3C, 0x18, 0x00, 0x00])  # Raised Casting Hand Burst (Col 14, Row 2)
    set_char(255, [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])

    # =========================================================================
    # ISOMETRIC BOARD TILES (Groups 16..23, Chars 128..191)
    # =========================================================================
    # Each isometric cell at pixel (px, py) = (112 + (x-y)*16, 32 + (x+y)*8)
    # spans 4 columns (col+0..col+3) and 2 rows (row+0..row+1).
    # Wait:
    # Let's trace the exact 32x16 diamond geometry inside the 4x2 character block:
    # - Top row (dy = 0..7):
    #   * col+0 (x = 0..7)  : Top-Left shared corner! The diamond's NW edge runs from x=15,y=0 down-left to x=0,y=7.
    #                         Specifically, in col+0 (x=0..7), the NW slope enters at y=4..7 (x=7,6..0), while the
    #                         top-left part of col+0 belongs to the neighbor at (x-1, y)!
    #   * col+1 (x = 8..15) : Top-Center-Left (TC_L) of THIS cell!
    #                         At y=0..3, the NW edge goes from (15,0) to (8,3). Above it is neighbor (x-1, y)'s SE edge!
    #                         Wait: in col+1 (x=8..15), does neighbor (x-1, y) overlap rows y=0..3?
    #                         Let's check!
    #                         For cell (x, y), top-left is (px, py).
    #                         For neighbor (x-1, y), its top-left is (px - 16, py - 8) = (col - 2, row - 1)!
    #                         So neighbor (x-1, y) occupies:
    #                           columns: (col-2), (col-1), (col+0), (col+1)
    #                           rows   : (row-1), (row+0)
    #                         Look at that:
    #                         Every single 8x8 tile in the 5x5 isometric grid is at some (tc, tr).
    #                         How many cells' bounding boxes cover a given 8x8 tile (tc, tr)?
    #                         Since a 32x16 diamond has area = 1/2 * 32 * 16 = 256 pixels = 4 characters' worth of area!
    #                         And the centers of the diamonds are offset by (+2 cols, +1 row) for +x, and (-2 cols, +1 row) for +y!
    #                         Because the lattice vectors are v_x = (+2, +1) and v_y = (-2, +1) in (col, row) units:
    #                         det([2, -2; 1, 1]) = 2 + 2 = 4 characters per cell!
    #                         That means the 5x5 isometric diamonds partition the plane into a regular 4-character-per-cell lattice!
    #                         Let's check which cell owns each pixel of the 4 tiles in one fundamental domain:
    #                         For cell (x, y) at (col, row):
    #                         The diamond center is at pixel (px + 16, py + 8), which is the vertex between:
    #                           - Tile A = (col+1, row+0) [Top-Left of center]
    #                           - Tile B = (col+2, row+0) [Top-Right of center]
    #                           - Tile C = (col+1, row+1) [Bottom-Left of center]
    #                           - Tile D = (col+2, row+1) [Bottom-Right of center]
    #                         Wait: what about (col+0, row+0)?
    #                         (col+0, row+0) is Tile B of neighbor (x-1, y) AND Tile C of neighbor (x, y-1)?
    #                         Let's check the coordinates of Tile A, B, C, D for all (x, y):
    #                         For cell (x, y), let base_c = col + 1, base_r = row.
    #                         Wait:
    #                         If cell (0,0) has center Tiles:
    #                           A(0,0) = (col+1, row+0)
    #                           B(0,0) = (col+2, row+0)
    #                           C(0,0) = (col+1, row+1)
    #                           D(0,0) = (col+2, row+1)
    #                         Now what about neighbor (1, 0)? Its top-left is (col+2, row+1):
    #                           A(1,0) = (col+3, row+1)
    #                           B(1,0) = (col+4, row+1)
    #                           C(1,0) = (col+3, row+2)
    #                           D(1,0) = (col+4, row+2)
    #                         And neighbor (0, 1)? Its top-left is (col-2, row+1):
    #                           A(0,1) = (col-1, row+1)
    #                           B(0,1) = (col+0, row+1)
    #                           C(0,1) = (col-1, row+2)
    #                           D(0,1) = (col+0, row+2)
    #                         And neighbor (1, 1)? Its top-left is (col+0, row+2):
    #                           A(1,1) = (col+1, row+2)
    #                           B(1,1) = (col+2, row+2)
    #                           C(1,1) = (col+1, row+3)
    #                           D(1,1) = (col+2, row+3)
    #                         HOLD EVERYTHING! Look at the coordinates of A, B, C, D across all (x, y):
    #                           (0,0) uses cols (1,2), rows (0,1)
    #                           (1,0) uses cols (3,4), rows (1,2)
    #                           (0,1) uses cols (-1,0), rows (1,2)
    #                           (1,1) uses cols (1,2), rows (2,3)
    #                         THEY ARE 100% DISJOINT!
    #                         Every 2x2 block of characters:
    #                           A = (col+1, row+0)
    #                           B = (col+2, row+0)
    #                           C = (col+1, row+1)
    #                           D = (col+2, row+1)
    #                         tiles the ENTIRE 2D plane WITHOUT ANY OVERLAPPING CHARACTERS AT ALL!
    #
    # Let's double check this mathematical fact!
    # Set origin (col, row) = (0, 0) for cell (0,0).
    # Define S(x, y) = { (2x - 2y + 1 + dc, x + y + dr) | dc in {0, 1}, dr in {0, 1} }.
    # Can S(x1, y1) and S(x2, y2) EVER share an 8x8 character cell (c, r)?
    # Suppose:
    #   2(x1 - y1) + 1 + dc1 = 2(x2 - y2) + 1 + dc2
    # Since dc1, dc2 in {0, 1}, taking modulo 2 gives dc1 == dc2, and therefore:
    #   x1 - y1 == x2 - y2.
    # Now look at the row coordinate:
    #   (x1 + y1) + dr1 = (x2 + y2) + dr2.
    # Notice that (x + y) and (x - y) always have the SAME PARITY: (x + y) === (x - y) (mod 2)!
    # Since x1 - y1 == x2 - y2, it follows that (x1 + y1) === (x2 + y2) (mod 2)!
    # And since dr1, dr2 in {0, 1}, taking modulo 2 of (x1 + y1) + dr1 = (x2 + y2) + dr2 forces:
    #   dr1 == dr2, and therefore x1 + y1 == x2 + y2!
    # Together with x1 - y1 == x2 - y2, this proves:
    #   x1 == x2 and y1 == y2!
    #
    # EUREKA!!
    # The 2x2 character blocks {(col+1, row+0), (col+2, row+0), (col+1, row+1), (col+2, row+1)}
    # for each cell (x, y) form an EXACT, 100% NON-OVERLAPPING PARTITION of the 8x8 tile grid!
    # AND each cell's 2x2 character block (16x16 pixels centered on the diamond center, plus if we want
    # the diamond tips or if we draw the isometric diamond inside the 2x2 block + outer border tiles):
    # Wait: why did Section 4.1 mention:
    # "1マスの画面サイズ: 幅 32ドット（4キャラ）× 高さ 16ドット（2キャラ）のひし形。
    #  px = ORIGIN_X + (x - y) * 16, py = ORIGIN_Y + (x + y) * 8"
    # Because a 32x16 diamond has its center 16x16 in (col+1..col+2, row..row+1) (which contains 75% of the diamond's
    # area, including the entire rune symbol, pillar, or flame!), and its left/right tips extend 8px into col+0 and col+3!
    # Even better:
    # Look at where the left/right tips of cell (x, y) go:
    # - The top-left quarter of (col+1, row+0) is across the NW border (inside neighbor (x-1, y)'s right tip!).
    # - The top-right quarter of (col+2, row+0) is across the NE border (inside neighbor (x, y-1)'s left tip!).
    # - The bottom-left quarter of (col+1, row+1) is across the SW border (inside neighbor (x, y+1)'s right tip!).
    # - The bottom-right quarter of (col+2, row+1) is across the SE border (inside neighbor (x+1, y)'s left tip!).
    # Look at the geometry of a 32x16 diamond centered in the 4x2 box [0..31] x [0..15]:
    # The 4 vertices of the 32x16 diamond are:
    #   Top vertex   : (15.5, 0) -> right at the boundary between col+1 (x=8..15) and col+2 (x=16..23) at y=0!
    #   Bottom vertex: (15.5, 15) -> right at the boundary between col+1 and col+2 at y=15!
    #   Left vertex  : (0, 7.5) -> at the left edge of col+0 at y=7.5!
    #   Right vertex : (31, 7.5) -> at the right edge of col+3 at y=7.5!
    # Now trace the 4 edges of the 32x16 diamond:
    #   NW edge: from (15, 0) to (0, 7) -> passes through (8, 3.5) and (7, 4)!
    #     - For y = 0..3: the edge is inside col+1 (x = 15 - 2*y, i.e., x = 15, 13, 11, 9)!
    #     - For y = 4..7: the edge is inside col+0 (x = 15 - 2*y, i.e., x = 7, 5, 3, 1)!
    #   NE edge: from (16, 0) to (31, 7):
    #     - For y = 0..3: the edge is inside col+2 (x = 16 + 2*y, i.e., x = 16, 18, 20, 22)!
    #     - For y = 4..7: the edge is inside col+3 (x = 16 + 2*y, i.e., x = 24, 26, 28, 30)!
    #   SW edge: from (0, 8) to (15, 15):
    #     - For y = 8..11: the edge is inside col+0 (x = 2*(y-8)+1, i.e., x = 1, 3, 5, 7)!
    #     - For y = 12..15: the edge is inside col+1 (x = 2*(y-8)+1, i.e., x = 9, 11, 13, 15)!
    #   SE edge: from (31, 8) to (16, 15):
    #     - For y = 8..11: the edge is inside col+3 (x = 30 - 2*(y-8), i.e., x = 30, 28, 26, 24)!
    #     - For y = 12..15: the edge is inside col+2 (x = 30 - 2*(y-8), i.e., x = 22, 20, 18, 16)!
    #
    # Look at what that means for ANY 8x8 tile (col+1, row+0):
    # - In (col+1, row+0):
    #   * Rows y=4..7 (bottom half) + the right triangle of y=0..3 are inside THIS cell (x, y)!
    #   * The small top-left corner of y=0..3 (above the NW slope line) is the bottom-right tip of neighbor (x-1, y)!
    #   * And if we draw the continuous 2:1 isometric grid line along that NW slope (x = 15 - 2*y for y=0..3 in col+1,
    #     and x = 22 - 2*(y-4) for y=4..7 in col+2 of neighbor (x-1, y)), the 2:1 diagonal grid lines connect SEAMLESSLY
    #     across the entire 5x5 board!
    #   * Even better: because the rune glyph / eternal flame / pillar is inside the central 16x12 region of (col+1..col+2, row..row+1),
    #     each cell's state (Unlit, Lit Cyan, Eternal Flame, Sealed Pillar, or Flash) is 100% determined by ONLY that cell (x, y)
    #     for its 4 characters (col+1, row+0), (col+2, row+0), (col+1, row+1), (col+2, row+1)!
    #   * What about the outer rim tiles around the perimeter of the 5x5 diamond (where no inner cell's (col+1..2, row..1) exists,
    #     such as col+0 of the left-edge cells (x=0, y=0..4) and col+3 of the right-edge cells (x=0..4, y=0) etc.)?
    #     Those outer perimeter tiles are NEVER overwritten by any inner cell's 2x2 center block!
    #     They sit just outside the 25 center 2x2 blocks and provide the outer left/right corners and 3D stone base rim of the 5x5 board!

    # Let's verify this!
    # For any cell (x, y), its 2x2 center block is:
    #   TL = (col+1, row+0)
    #   TR = (col+2, row+0)
    #   BL = (col+1, row+1)
    #   BR = (col+2, row+1)
    # And where do the left tip (col+0, row+0..1) and right tip (col+3, row+0..1) of cell (x, y) land?
    # - For an interior left tip (x > 0 or y < 4):
    #   * (col+0, row+0) IS (col_prev+2, row_prev+1) = BR of cell (x-1, y) (when x > 0)!
    #   * (col+0, row+1) IS (col_next+2, row_next+0) = TR of cell (x, y+1) (when y < 4)!
    # - And in BR of cell (x-1, y), the SE grid slope line is at y=4..7 (rows 12..15 of cell (x-1, y)),
    #   which is ALREADY drawn in BR of cell (x-1, y)!
    # - And in TR of cell (x, y+1), the NE grid slope line is at y=0..3 (rows 0..3 of cell (x, y+1)),
    #   which is ALREADY drawn in TR of cell (x, y+1)!
    # - Only on the OUTER BOUNDARY of the 5x5 board (where x=0 has no (x-1, y) neighbor, y=0 has no (x, y-1) neighbor,
    #   x=4 has no (x+1, y) neighbor, y=4 has no (x, y+1) neighbor) do we need outer edge tiles to close the 32x16 diamond tips!
    #
    # WAIT A SECOND!
    # Let's check if that's really true!
    # In cell (x, y)'s TL tile (col+1, row+0):
    #   Rows 0..3 have the NW slope line of cell (x, y):
    #     y=0: bits x=14..15 (0x03)
    #     y=1: bits x=12..13 (0x0C)
    #     y=2: bits x=10..11 (0x30)
    #     y=3: bits x=8..9   (0xC0)
    #   And what is in neighbor (x-1, y)'s BR tile (col_prev+2, row_prev+1) = (col+0, row+0)?
    #   In any cell's BR tile, rows 4..7 have the SE slope line of that cell:
    #     y=4: bits x=22..23 (0x03 in col_prev+2)
    #     y=5: bits x=20..21 (0x0C in col_prev+2)
    #     y=6: bits x=18..19 (0x30 in col_prev+2)
    #     y=7: bits x=16..17 (0xC0 in col_prev+2)
    #   LOOK AT THOSE TWO LINES:
    #   In TL of (x, y) (which is at column C+1, row R), rows 0..3 go from (x=7, y=0) down-left to (x=0, y=3).
    #   In BR of (x-1, y) (which is at column C, row R), rows 4..7 go from (x=7, y=4) down-left to (x=0, y=7).
    #   Together, across column C+1 (y=0..3) and column C (y=4..7), they form a SINGLE CONTINUOUS 32x16 DIAMOND EDGE
    #   from the top vertex (15, 0) all the way to the left vertex (0, 7)!
    #   Every single interior edge of the 5x5 isometric grid is automatically formed by the 4 tiles (TL, TR, BL, BR)
    #   of each cell meeting the 4 tiles of its neighbors!
    #   AND on the outer boundary of the 5x5 board:
    #   - Leftmost corners (x=0, y=0..4): (col+0, row+0) needs the y=4..7 NW tip slope (same as a BR tile's SE slope!),
    #     and (col+0, row+1) when y=4 needs the y=0..3 SW tip slope (same as a TR tile's NE slope!).
    #   - Rightmost corners (x=0..4, y=0 and x=4, y=0..4):
    #     (col+3, row+0) when y=0 needs the y=4..7 NE tip slope (same as a BL tile's SW slope!),
    #     and (col+3, row+1) when x=4 needs the y=0..3 SE tip slope (same as a TL tile's NW slope!).
    #
    # Let's pause and appreciate how clean this is:
    # 1. Because each cell's 2x2 center block (TL, TR, BL, BR) is 100% disjoint from every other cell's 2x2 center block,
    #    there is ZERO color clash between adjacent cells of different colors in SCREEN 1!
    #    An Eternal Flame (Light Yellow on Dark Red, Group 18), a Sealed Pillar (Gray on Black, Group 19),
    #    a Lit Cyan Rune (Cyan on Dark Blue, Group 17), and an Unlit Slate Tile (Light Blue on Dark Blue, Group 16)
    #    can sit right next to each other with zero attribute conflict and razor-sharp 2:1 isometric diamond borders!
    # 2. Updating the entire 5x5 board in `render_board_iso()` only writes 25 * 4 = 100 bytes to the Name Table buffer
    #    (plus the static outer rim tiles drawn once on board init), executing in < 2 milliseconds on Z80A @ 3.58MHz!

    # Let's design the exact 8x8 pixel art for the 5 Isometric Cell States (Groups 16..20)
    # and the Outer Rim perimeter tiles (Group 21)!

    # --- Group 16 (128..135): Iso State 0 — UNLIT RUNE STONE (Light Blue on Black 0x51) ---
    # By setting BG = Black (1) and FG = Light Blue (5):
    # - The area outside the 2:1 diagonal border is 0 = PURE BLACK (1) -> zero staircase bleed!
    # - The 2:1 diamond border is drawn with a crisp Light Blue frame, separated by a 1px dark groove
    #   from an inner faceted stone diamond slab!
    ct[16] = 0x51
    # 128: TL (NW border on rows 0..3 + inner faceted stone slab on rows 3..7)
    set_char(128, [
        0x03,  # ......## (Exact NW outer diagonal edge; top-left 6px are 100% Black!)
        0x0C,  # ....##..
        0x31,  # ..##...# (Inner stone facet begins)
        0xC3,  # ##....##
        0x06,  # .....##.
        0x0D,  # ....##.#
        0x1B,  # ...##.##
        0x35,  # ..##.#.#
    ])
    # 129: TR (NE border on rows 0..3 + inner faceted stone slab on rows 3..7)
    set_char(129, [
        0xC0,  # ##...... (Exact NE outer diagonal edge; top-right 6px are 100% Black!)
        0x30,  # ..##....
        0x8C,  # #...##..
        0xC3,  # ##....##
        0x60,  # .##.....
        0xB0,  # #.##....
        0xD8,  # ##.##...
        0xAC,  # #.#.##..
    ])
    # 130: BL (SW border on rows 4..7 + inner faceted stone slab on rows 0..4)
    set_char(130, [
        0x35,  # ..##.#.#
        0x1B,  # ...##.##
        0x0D,  # ....##.#
        0x06,  # .....##.
        0xC3,  # ##....##
        0x31,  # ..##...#
        0x0C,  # ....##..
        0x03,  # ......## (Exact SW outer diagonal edge; bottom-left 6px are 100% Black!)
    ])
    # 131: BR (SE border on rows 4..7 + inner faceted stone slab on rows 0..4)
    set_char(131, [
        0xAC,  # #.#.##..
        0xD8,  # ##.##...
        0xB0,  # #.##....
        0x60,  # .##.....
        0xC3,  # ##....##
        0x8C,  # #...##..
        0x30,  # ..##....
        0xC0,  # ##...... (Exact SE outer diagonal edge; bottom-right 6px are 100% Black!)
    ])

    # --- Group 17 (136..143): Iso State 1 — LIT RUNE (CYAN) (Cyan on Black 0x71) ---
    ct[17] = 0x71
    # Glowing cyan magic crystal rune filling the isometric diamond, 100% Black outside!
    set_char(136, [
        0x03,  # ......##
        0x0D,  # ....##.#
        0x33,  # ..##..##
        0xC7,  # ##...###
        0x0F,  # ....####
        0x1F,  # ...#####
        0x3E,  # ..#####.
        0x7D,  # .#####.#
    ])
    set_char(137, [
        0xC0,  # ##......
        0xB0,  # #.##....
        0xCC,  # ##..##..
        0xE3,  # ###...##
        0xF0,  # ####....
        0xF8,  # #####...
        0x7C,  # .#####..
        0xBE,  # #.#####.
    ])
    set_char(138, [
        0x7D,  # .#####.#
        0x3E,  # ..#####.
        0x1F,  # ...#####
        0x0F,  # ....####
        0xC7,  # ##...###
        0x33,  # ..##..##
        0x0D,  # ....##.#
        0x03,  # ......##
    ])
    set_char(139, [
        0xBE,  # #.#####.
        0x7C,  # .#####..
        0xF8,  # #####...
        0xF0,  # ####....
        0xE3,  # ###...##
        0xCC,  # ##..##..
        0xB0,  # #.##....
        0xC0,  # ##......
    ])

    # --- Group 18 (144..151): Iso State 2 — ETERNAL FLAME (ANCHOR) (Light Yellow on Black 0xB1) ---
    # Using BG = Black (1) eliminates the red rectangular overhang around Eternal Flame tiles too!
    ct[18] = 0xB1
    set_char(144, [
        0x03,  # ......##
        0x0D,  # ....##.#
        0x35,  # ..##.#.#
        0xCD,  # ##..##.#
        0x1B,  # ...##.##
        0x37,  # ..##.###
        0x6F,  # .##.####
        0x5D,  # .#.###.#
    ])
    set_char(145, [
        0xC0,  # ##......
        0xB0,  # #.##....
        0xAC,  # #.#.##..
        0xB3,  # #.###..#
        0xD8,  # ##.##...
        0xEC,  # ###.##..
        0xF6,  # ####.##.
        0xBA,  # #.###.#.
    ])
    set_char(146, [
        0x7F,  # .#######
        0x3F,  # ..######
        0x1F,  # ...#####
        0x0F,  # ....####
        0xC7,  # ##...###
        0x33,  # ..##..##
        0x0D,  # ....##.#
        0x03,  # ......##
    ])
    set_char(147, [
        0xFE,  # #######.
        0xFC,  # ######..
        0xF8,  # #####...
        0xF0,  # ####....
        0xE3,  # ###...##
        0xCC,  # ##..##..
        0xB0,  # #.##....
        0xC0,  # ##......
    ])

    # --- Group 19 (152..159): Iso State 3 — SEALED PILLAR (BLOCKED) (Gray on Black 0xE1) ---
    ct[19] = 0xE1
    set_char(152, [
        0x03,  # ......## (Isometric diamond pillar roof cap!)
        0x0F,  # ....####
        0x3F,  # ..######
        0xFB,  # #####.##
        0x7F,  # .#######
        0x6B,  # .##.#.## (Vertical fluted stone column)
        0x6B,  # .##.#.##
        0x7F,  # .#######
    ])
    set_char(153, [
        0xC0,  # ##...... (Isometric diamond pillar roof cap!)
        0xF0,  # ####....
        0xFC,  # ######..
        0xDF,  # ##.#####
        0xFE,  # #######.
        0xD6,  # ##.#.##. (Vertical fluted stone column)
        0xD6,  # ##.#.##.
        0xFE,  # #######.
    ])
    set_char(154, [
        0x6B,  # .##.#.##
        0x6B,  # .##.#.##
        0x6B,  # .##.#.##
        0x7F,  # .#######
        0xFF,  # ########
        0x3F,  # ..######
        0x0F,  # ....####
        0x03,  # ......##
    ])
    set_char(155, [
        0xD6,  # ##.#.##.
        0xD6,  # ##.#.##.
        0xD6,  # ##.#.##.
        0xFE,  # #######.
        0xFF,  # ########
        0xFC,  # ######..
        0xF0,  # ####....
        0xC0,  # ##......
    ])

    # --- Group 20 (160..167): Iso State 4 — LINE CLEAR FLASH (White on Black 0xF1) ---
    ct[20] = 0xF1
    set_char(160, [0x03, 0x0F, 0x3F, 0xFF, 0x1F, 0x3F, 0x7F, 0xFF])
    set_char(161, [0xC0, 0xF0, 0xFC, 0xFF, 0xF8, 0xFC, 0xFE, 0xFF])
    set_char(162, [0xFF, 0x7F, 0x3F, 0x1F, 0xFF, 0x3F, 0x0F, 0x03])
    set_char(163, [0xFF, 0xFE, 0xFC, 0xF8, 0xFF, 0xFC, 0xF0, 0xC0])
    # 164..167: Discharge Flash Core & Celestial Shockwave Beams (during STATE_FLASH)
    set_char(164, [0x1F, 0x3F, 0x7F, 0xFF, 0xFF, 0x7F, 0x3F, 0x1F])  # Flash Core Left
    set_char(165, [0xF8, 0xFC, 0xFE, 0xFF, 0xFF, 0xFE, 0xFC, 0xF8])  # Flash Core Right
    set_char(166, [0xAA, 0x55, 0xFF, 0xFF, 0xFF, 0xFF, 0x55, 0xAA])  # Shockwave Beam
    set_char(167, [0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0x7E, 0x3C])  # Flash Node Orb

    # --- Group 22..25 (176..207): Celestial Nova Sanctum & Floating Rune Arch (Rows 2..6 above Board) ---
    # Group 22 (176..183): Floating Cyan Elder Futhark Rune Sigils & Stardust (Cyan on Black 0x71)
    # Placed at Row 2, Col 13 (left of NOVA's raised hand) and Col 18 (right of NOVA's diamond staff)!
    ct[22] = 0x71
    # Phase 0 (176=Left Rune Fehu/Ansuz, 177=Right Rune Algiz/Sowilo)
    set_char(176, [0x04, 0x00, 0x38, 0x24, 0x38, 0x20, 0x20, 0x04])
    set_char(177, [0x20, 0x00, 0x54, 0x38, 0x10, 0x10, 0x10, 0x20])
    # Phase 1 (178=Left Rune Raido + Spark, 179=Right Rune Dagaz + Spark)
    set_char(178, [0x00, 0x08, 0x38, 0x24, 0x38, 0x2C, 0x24, 0x00])
    set_char(179, [0x00, 0x10, 0x44, 0x6C, 0x54, 0x6C, 0x44, 0x00])
    # Phase 2 (180=Left Rune Sigil, 181=Right Rune Sigil)
    set_char(180, [0x02, 0x00, 0x1C, 0x20, 0x18, 0x04, 0x38, 0x08])
    set_char(181, [0x40, 0x00, 0x24, 0x34, 0x2C, 0x24, 0x00, 0x10])
    # Phase 3 (182=Left Rune Sigil, 183=Right Rune Sigil)
    set_char(182, [0x00, 0x04, 0x10, 0x38, 0x54, 0x10, 0x10, 0x00])
    set_char(183, [0x00, 0x20, 0x08, 0x1C, 0x2A, 0x08, 0x08, 0x00])

    # Group 23 (184..191): Magical Energy Conduit Rays & Satellite Nodes (Magenta on Black 0xD1)
    ct[23] = 0xD1
    set_char(184, [0x00, 0x00, 0xCC, 0x33, 0xCC, 0x33, 0x00, 0x00])  # Conduit Ray Phase 0
    set_char(185, [0x00, 0x00, 0x66, 0x99, 0x66, 0x99, 0x00, 0x00])  # Conduit Ray Phase 1
    set_char(186, [0x00, 0x00, 0x33, 0xCC, 0x33, 0xCC, 0x00, 0x00])  # Conduit Ray Phase 2
    set_char(187, [0x00, 0x00, 0x99, 0x66, 0x99, 0x66, 0x00, 0x00])  # Conduit Ray Phase 3
    set_char(188, [0x18, 0x3C, 0x66, 0xDB, 0xDB, 0x66, 0x3C, 0x18])  # Left/Right Astral Pylon
    set_char(189, [0x00, 0x18, 0x24, 0x5A, 0x5A, 0x24, 0x18, 0x00])  # Orbiting Rune Sigil A
    set_char(190, [0x00, 0x24, 0x18, 0x7E, 0x7E, 0x18, 0x24, 0x00])  # Orbiting Rune Sigil B
    set_char(191, [0x03, 0x0C, 0x30, 0xC0, 0x00, 0x00, 0x00, 0x00])  # Left Diagonal Arch

    # Group 24 (192..199): Golden Celestial Halo & Starlight Particles (Light Yellow on Black 0xB1)
    ct[24] = 0xB1
    set_char(192, [0x00, 0x03, 0x0C, 0x38, 0x38, 0x0C, 0x03, 0x00])  # Left Golden Wing
    set_char(193, [0x00, 0xC0, 0x30, 0x1C, 0x1C, 0x30, 0xC0, 0x00])  # Right Golden Wing
    set_char(194, [0x00, 0x18, 0x18, 0x7E, 0x18, 0x18, 0x00, 0x00])  # Star Twinkle Bright
    set_char(195, [0x00, 0x00, 0x18, 0x24, 0x18, 0x00, 0x00, 0x00])  # Star Twinkle Medium
    set_char(196, [0x01, 0x03, 0x07, 0x0C, 0x18, 0x30, 0x60, 0xC0])  # Upper Arch Slope L
    set_char(197, [0x80, 0xC0, 0xE0, 0x30, 0x18, 0x0C, 0x06, 0x03])  # Upper Arch Slope R
    set_char(198, [0x18, 0x24, 0x42, 0x99, 0x99, 0x42, 0x24, 0x18])  # Golden Seal Crest
    set_char(199, [0x00, 0x00, 0x00, 0x18, 0x18, 0x00, 0x00, 0x00])  # Star Twinkle Dim

    # Group 25 (200..207): Deep Space Starfield & Sanctum Pillars (Light Blue on Black 0x51)
    ct[25] = 0x51
    set_char(200, [0x00, 0x00, 0x00, 0x10, 0x00, 0x00, 0x00, 0x00])  # Distant Star Dot A
    set_char(201, [0x00, 0x04, 0x00, 0x00, 0x00, 0x20, 0x00, 0x00])  # Distant Star Dot B
    set_char(202, [0x00, 0x10, 0x38, 0x10, 0x00, 0x00, 0x00, 0x00])  # Blue Star Cross
    set_char(203, [0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18])  # Vertical Beam Pillar
    set_char(204, [0x06, 0x06, 0x06, 0x26, 0xE6, 0xC6, 0xFE, 0xFC])  # Ornate BR Corner (Light Blue on Black 0x51!)

    # =========================================================================
    # EXACT DIAGONAL CLIPPING FOR OUTER BOUNDARY OF THE 5x5 ISOMETRIC BOARD
    # =========================================================================
    # Why did the outer perimeter of the 5x5 board have staircase-like Dark Blue
    # rectangle corners bleeding outside the diamond?
    # Because in an outer boundary tile (e.g. TL of x=0, TR of y=0, BL of y=4, BR of x=4,
    # plus the outer tip tiles 132..135), the triangle OUTSIDE the 5x5 diamond board
    # had bit=0 (background color Dark Blue 4) instead of Black (1)!
    #
    # How do we clip the outer boundary of the 5x5 board with 1-PIXEL DIAGONAL PRECISION
    # in SCREEN 1 without losing the rich Dark Blue slate interior?
    #
    # Look at the two kinds of boundary tiles:
    # 1) Outer Tip & Skirt Tiles (Group 21, Chars 168..173):
    #    These sit just outside the 2x2 center blocks at:
    #      - 168: Left NW tip (col+0, row+0 when x=0)
    #      - 169: Right NE tip (col+3, row+0 when y=0)
    #      - 170: Bottom-Left SW tip + 3D stone rim (col+0, row+1 when y=4)
    #      - 171: Bottom-Right SE tip + 3D stone rim (col+3, row+1 when x=4)
    #      - 172: Lower-Left 3D pedestal skirt (col+1, row+2 when y=4)
    #      - 173: Lower-Right 3D pedestal skirt (col+2, row+2 when x=4)
    #    By placing ALL of these in Group 21 with Color = Light Blue on BLACK (0x51),
    #    every pixel outside the diagonal edge in these outer tip tiles is pure BLACK (1),
    #    while the triangle inside the tip is filled with crisp Light Blue / dithered stone!
    ct[21] = 0x51  # Light Blue (5) on Pure Black (1) — ZERO blue rectangle bleed outside tips!
    # 168: Outer NW tip (x=0, col+0, row+0): only bottom-right triangle (rows 4..7) is inside the diamond!
    set_char(168, [
        0x00,  # ........ (100% Black outside!)
        0x00,  # ........
        0x00,  # ........
        0x00,  # ........
        0x03,  # ......## (Exact 2:1 diagonal border!)
        0x0D,  # ....##.#
        0x35,  # ..##.#.#
        0xCA,  # ##..#.#.
    ])
    # 169: Outer NE tip (y=0, col+3, row+0): only bottom-left triangle (rows 4..7) is inside the diamond!
    set_char(169, [
        0x00,  # ........ (100% Black outside!)
        0x00,  # ........
        0x00,  # ........
        0x00,  # ........
        0xC0,  # ##...... (Exact 2:1 diagonal border!)
        0xB0,  # #.##....
        0xAC,  # #.#.##..
        0x53,  # .#.#..##
    ])
    # 170: Outer SW tip (y=4, col+0, row+1): top-right triangle (rows 0..3) + 3D stone thickness (rows 4..7)!
    set_char(170, [
        0xCA,  # ##..#.#.
        0x35,  # ..##.#.#
        0x0D,  # ....##.#
        0x03,  # ......## (SW diamond edge)
        0x41,  # .#.....# (3D stone rim side)
        0x30,  # ..##....
        0x0C,  # ....##..
        0x03,  # ......##
    ])
    # 171: Outer SE tip (x=4, col+3, row+1): top-left triangle (rows 0..3) + 3D stone thickness (rows 4..7)!
    set_char(171, [
        0x53,  # .#.#..##
        0xAC,  # #.#.##..
        0xB0,  # #.##....
        0xC0,  # ##...... (SE diamond edge)
        0x82,  # #.....#. (3D stone rim side)
        0x0C,  # ....##..
        0x30,  # ..##....
        0xC0,  # ##......
    ])
    # 172: Lower-Left 3D pedestal skirt (y=4, col+1, row+2)
    set_char(172, [0x40, 0x30, 0x0C, 0x03, 0x00, 0x00, 0x00, 0x00])
    # 173: Lower-Right 3D pedestal skirt (x=4, col+2, row+2)
    set_char(173, [0x02, 0x0C, 0x30, 0xC0, 0x00, 0x00, 0x00, 0x00])

    # 2) Outer Edge Clipped Variants of TL, TR, BL, BR for Perimeter Cells!
    #    Wait: why did the top-left 6 pixels of TL (on x=0 cells), top-right 6 pixels of TR (on y=0 cells),
    #    bottom-left 6 pixels of BL (on y=4 cells), and bottom-right 6 pixels of BR (on x=4 cells)
    #    show a tiny 6-pixel Dark Blue triangle outside the diagonal border line?
    #    Because Groups 16 & 17 have background = Dark Blue (4), which is great for interior cells
    #    where those 6 pixels belong to the adjacent cell's diamond tip!
    #    For the OUTERMOST edges of the 5x5 board (TL when x=0, TR when y=0, BL when y=4, BR when x=4),
    #    there is NO adjacent cell outside the board!
    #    So if we provide dedicated "Outer-Edge Clipped" tiles in Groups 22..25 whose background is BLACK (1):
    #      - Group 22 (176..183): Outer-Edge Clipped UNLIT (TL_edge, TR_edge, BL_edge, BR_edge)
    #                             Color: Light Blue on BLACK (0x51) -> outside the diagonal is 100% BLACK,
    #                             inside the diagonal is textured Light Blue stone!
    #      - Group 23 (184..191): Outer-Edge Clipped LIT CYAN (TL_edge, TR_edge, BL_edge, BR_edge)
    #                             Color: Cyan on BLACK (0x71) -> outside the diagonal is 100% BLACK,
    #                             inside the diagonal is glowing Cyan rune!
    #      - Group 24 (192..199): Outer-Edge Clipped ETERNAL FLAME (TL_edge, TR_edge, BL_edge, BR_edge)
    #                             Color: Light Yellow on BLACK (0xB1) -> zero red square corner bleed!
    #      - Group 25 (200..207): Outer-Edge Clipped FLASH (TL_edge, TR_edge, BL_edge, BR_edge)
    #                             Color: White on BLACK (0xF1) -> crisp diamond flash!
    #    Wait: what if we compare:
    #    Option I : Only use Clipped Black-BG tiles on the outer edge (or use textured Black-BG tiles for the whole board)?
    #    Hold on! If an outer-edge cell uses `0x51` (Light Blue on Black) for its outer half and `0x54` (Light Blue on Dark Blue)
    #    for its inner half, the background color inside that cell would change from Black to Dark Blue halfway across the cell!
    #    INSTEAD, what if ALL 25 cells use a unified, ultra-crisp isometric diamond shading where:
    #      - The background color (bit 0) of ALL board groups (Groups 16..20) is BLACK (1) — OR —
    #      - Let's check what happens when Groups 16..20 use Background = BLACK (1):
    #        * Group 16 (Unlit Stone) : `0x41` (Dark Blue on Black) or `0x51` (Light Blue on Black)!
    #        * Group 17 (Lit Rune)    : `0x71` (Cyan on Black)!
    #        * Group 18 (Eternal Flame): `0xB1` (Light Yellow on Black) or `0x91` (Light Red on Black)!
    #        * Group 19 (Sealed Pillar): `0xE1` (Gray on Black)!
    #        * Group 20 (Line Flash)  : `0xF1` (White on Black)!
    #    WAIT A SECOND!
    #    Think about what happens if we test BOTH or think through what Background = BLACK (1) does when every tile
    #    draws its diamond interior explicitly:
    #    Wait: inside an interior tile `TL` of cell `(x, y)` (where `x > 0`), the top-left 6 pixels (above the NW slope)
    #    are actually inside neighbor `(x-1, y)`'s right tip!
    #    If Background is Black (`1`), and we leave those 6 pixels as `0` (Black), then the interior of the 5x5 board
    #    has sleek black mortar grooves between the stones, AND the outer perimeter has ZERO staircase overhang!
    #    Wait — what if we fill the interior of every diamond with a rich stone/crystal pattern AND only clip the 6 outer
    #    corner pixels on the boundary?
    #    NO! Even simpler:
    #    Why were those 6 pixels in `TL` part of neighbor `(x-1, y)` in the first place?
    #    Let's look at the 6 pixels at the top-left of `TL` (rows 0..2, cols 0..5):
    #      Row 0: `xxxxxx##` (6 pixels on left: cols 0..5)
    #      Row 1: `xxxx##..` (4 pixels on left: cols 0..3)
    #      Row 2: `xx##....` (2 pixels on left: cols 0..1)
    #      Row 3: `##......` (0 pixels on left!)
    #    It's literally ONLY 6 + 4 + 2 = 12 pixels (out of 64 pixels in the 8x8 tile)!
    #    When `ct[16] = 0x54` (Light Blue on Dark Blue), those 12 pixels in `TL` are Dark Blue (`4`) — which matches
    #    the Dark Blue interior of neighbor `(x-1, y)`!
    #    The ONLY place where those 12 pixels are NOT inside a neighbor cell is on the OUTER PERIMETER of the 5x5 diamond:
    #      1. `TL` when `x == 0` (the 5 cells along the top-left NW edge of the 5x5 board)
    #      2. `TR` when `y == 0` (the 5 cells along the top-right NE edge of the 5x5 board)
    #      3. `BL` when `y == 4` (the 5 cells along the bottom-left SW edge of the 5x5 board)
    #      4. `BR` when `x == 4` (the 5 cells along the bottom-right SE edge of the 5x5 board)
    #    Wait: why did THOSE 20 outer tile edges look like blue staircases in `02_puzzle_stage01_start.png`?
    #    Look closely at `02_puzzle_stage01_start.png`!
    #    It wasn't just the 12 pixels in `TL`!
    #    In `02_puzzle_stage01_start.png`, the ENTIRE 8x8 outer tip tiles `132, 133, 134, 135` (at `col+0` and `col+3`)
    #    were in Group 16 (`ct[16] = 0x54`, Light Blue on Dark Blue)!
    #    And in tiles `132` and `133`, rows 0..3 were `0x00, 0x00, 0x00, 0x00` — which rendered as a solid 8x4 block of
    #    DARK BLUE (`4`) sticking out into the black background!
    #    AND in `TL` of `x=0`, the 12 top-left pixels ALSO rendered as Dark Blue (`4`), forming a 16x8 solid Dark Blue
    #    rectangle sticking out at every single step of the staircase!

    # Let's verify this!
    # Look at `02_puzzle_stage01_start.png` again:
    # At every step of the top-left edge (`x=0, y=0..4`) and top-right edge (`y=0, x=0..4`):
    # Why is there a huge 16-pixel-wide horizontal blue step?
    # 1) 8 pixels of that horizontal step come from tile `132` (`col+0, row+0`), which was in Group 16 (`0x54`, BG=Dark Blue),
    #    so its entire top half (rows 0..3) and bottom-left corner (rows 4..7) were painted SOLID DARK BLUE!
    # 2) The other 8 pixels of that step come from `TL` (`col+1, row+0`), whose top-left 12 pixels above the diagonal line
    #    were ALSO painted SOLID DARK BLUE!
    #
    # And what if we fix BOTH:
    # Fix A: Put the outer tip tiles (`168..173`) in Group 21 with `ct[21] = 0x41` or `0x51` (BG = Black `1`),
    #        so the outer 52 pixels of `col+0` and `col+3` outside the diamond are 100% PURE BLACK (`1`), while the
    #        12 pixels inside the diamond tip are filled with Dark Blue (`4`) / Light Blue (`5`)!
    # Fix B: What about the 12 pixels outside the diagonal in `TL` (when `x=0`), `TR` (when `y=0`), `BL` (when `y=4`), `BR` (when `x=4`)?
    #        If we want ZERO pixels of blue sticking out even in those 12 pixels of `TL/TR/BL/BR`, how can an 8x8 tile in SCREEN 1
    #        have Black (`1`) outside the diagonal, Dark Blue (`4`) inside the stone, AND Light Blue/Cyan (`5`/`7`) for the border/rune?
    #        Remember: in SCREEN 1, each 8x8 tile can only have TWO colors total (1 foreground color, 1 background color)!
    #        An 8x8 tile CANNOT have Black (`1`) + Dark Blue (`4`) + Light Blue (`5`) all in the same 8x8 tile!
    #        WAIT A SECOND!
    #        Read that again:
    #        In SCREEN 1 (and even in SCREEN 2 on a single scanline!), a single 8x8 tile can ONLY have 2 colors: `FG` and `BG`!
    #        If `BG` is Dark Blue (`4`) and `FG` is Light Blue (`5`), then EVERY pixel in that 8x8 tile must be either
    #        Dark Blue (`4`) or Light Blue (`5`) — it CANNOT contain Black (`1`)!
    #        Conversely, if `BG` is Black (`1`) and `FG` is Light Blue (`5`) (or Cyan `7`, Yellow `11`, Gray `14`),
    #        then any pixel outside the diamond is `0` = PURE BLACK (`1`), and the diamond border & interior pattern use `1` = `FG` (on a Black `1` background, or dithered/hatched `FG` on Black)!
    #
    # BINGO!!
    # Let's pause and reflect on this fundamental hardware truth of TMS9918A SCREEN 1:
    # In SCREEN 1, every 8x8 character cell has exactly 2 colors (`FG` and `BG`).
    # Any diagonal line (2:1 isometric slope) passing through an 8x8 character cell divides that 8x8 cell into two regions:
    #   - The region OUTSIDE the board (which MUST be Screen Background = Black `1` so nothing bleeds out!)
    #   - The region INSIDE the board.
    # Because the region outside the diagonal line MUST be Black (`1`) in order to not bleed out as a colored staircase,
    # the background color (`BG`, bit `0`) of any tile crossed by the outer boundary MUST be Black (`1`)!
    #
    # Wait: what if `BG` is Black (`1`) for the ENTIRE isometric board (Groups 16..21), AND we design the 32x16 diamond patterns
    # specifically for a Black (`1`) background (with rich isometric double-lined rims, dithered/faceted stone shading, glowing cyan runes,
    # blazing red/yellow flames, and 3D pillars)?
    # OR what if only the outer boundary tiles use `BG = Black (1)` while interior tiles use `BG = Dark Blue (4)`?
    # Wait: let's think! If interior tiles used `BG = Dark Blue` and boundary tiles used `BG = Black`, the outer ring of squares
    # would be Black while the inner 3x3 squares would be Dark Blue (which would look mismatched).
    # What if instead, ALL 25 isometric cells use `BG = Black (1)` with high-density faceted pixel art inside each diamond?!
    #Wait — or what if we check how a 32x16 diamond looks when `BG = Black (1)` vs when the diamond interior is filled with pattern bits (`1`s)?
    # Let's trace both possibilities!
    # Possibility 1: `BG = Black (1)` for all board tiles (`ct[16] = 0x51` Light Blue on Black, `ct[17] = 0x71` Cyan on Black,
    #   `ct[18] = 0xB1` or `0x91` Flame on Black, `ct[19] = 0xE1` Gray Pillar on Black, `ct[20] = 0xF1` White Flash on Black).
    #   In every tile (`TL, TR, BL, BR` and outer tips `168..173`):
    #   - Every pixel OUTSIDE the 32x16 diamond is bit `0` = **Pure Black (`1`)**!
    #   - Along the 2:1 diamond edge, bit `1` draws a razor-sharp continuous diagonal frame!
    #   - Inside the diamond:
    #     * For an **Unlit Stone (Group 16, `0x51` Light Blue on Black or `0x41` Dark Blue on Black)**:
    #       The diamond border + inner faceted diamond ring + fine stone hatch dots are `1` (Blue), and the recessed mortar/void is `0` (Black)!
    #     * For a **Lit Rune (Group 17, `0x71` Cyan on Black)**:
    #       The diamond border + large glowing Cyan rune crystal filling the diamond is `1` (Cyan), and outside the diamond is `0` (Black)!
    #     * For an **Eternal Flame (Group 18, `0x91` Light Red on Black or `0xB1` Light Yellow on Black)**:
    #       The diamond border + sacred flame emblem is `1`, and outside the diamond is `0` (Black) — so the ugly red square block in Stage 17 (`05_puzzle_gimmicks_pillars_flames.png`) completely disappears!
    #     * For a **Sealed Pillar (Group 19, `0xE1` Gray on Black)**:
    #       Clipped to the diamond base at the bottom and rising straight up with fluted stone columns — zero overflow!
    #
    # WAIT A SECOND!
    # What if someone WANTS the interior of the diamond to look solidly filled with color (like a solid blue stone slab)
    # AND wants the outside of the 5x5 board to be 100% pure Black (`1`) with ZERO staircase bleed?!
    # Can you do THAT in SCREEN 1?!
    # Let's think!
    # Suppose in `Group 16` (`ct[16] = 0x41`, Dark Blue `4` on Black `1`, or `0x51`, Light Blue `5` on Black `1`):
    # If `FG` = Blue (`5`) and `BG` = Black (`1`), what happens if we set the bits INSIDE the diamond to `1` (Blue),
    # and the bits OUTSIDE the diamond to `0` (Black), and carve the grid lines / inner rune lines as `0` (Black) or checkerboard dither?!
    # HOLD EVERYTHING!!
    # READ THAT AGAIN!!
    # Look at the inversion duality of a 1-bit pattern:
    # - Previously, we set `BG = Dark Blue (4)` and `FG = Light Blue (5)`, and used `0` (BG) for the flat stone surface
    #   because we assumed the background had to be the stone fill color! And because `0` (BG) also fills the area OUTSIDE
    #   the diamond, the Dark Blue background leaked out into the surrounding black space as a staircase!
    # - Now, flip your thinking 180 degrees:
    #   Set **`BG = Black (1)`** (the vacuum outside the board) and **`FG = Stone/Rune Color`**!
    #   Then:
    #   1. Outside the 5x5 diamond boundary: every bit is **`0` (Black `1`)** -> **100% seamless diagonal clipping against the black screen! Zero staircase! Zero leak!**
    #   2. Inside the diamond: we can fill the diamond surface with **`1`s (`FG`)** (either solid `1`s with `0` carved grooves, or fine 50%/75% woven stone texture of `1`s), so the stone slab itself is STILL richly colored right up to the exact 1-pixel diagonal edge, and stops dead at the diagonal boundary!

    # Let's verify this!
    # When `BG = Black (1)` and `FG = Color`:
    # - We have 1-pixel control over which pixels are `1` (`FG` color) and which pixels are `0` (Black `1`)!
    # - In any tile on the board, any pixel `(px, py)` can be individually set to `1` (colored) or `0` (black)!
    # - That means along the outer diagonal edge of the 5x5 board:
    #   * Pixel `(px, py)` outside the diagonal line -> bit = `0` (Black)!
    #   * Pixel `(px, py)` on or inside the diagonal line -> bit = `1` (Stone/Rune color, with carved inner details)!
    # - There is NO 8x8 block boundary visible anywhere on the screen, because `0` is Black (`1`), which is identical to the empty screen background!

    return bytes(pgt), bytes(ct)


# =============================================================================
# 2. Hardware Sprite Patterns (16x16 sprites, 32 bytes per pattern)
# =============================================================================
def build_sprite_patterns() -> bytes:
    """
    Section 4.2: Hardware Sprite Patterns (16x16 Mode, 4 bytes per pattern index):
      Pattern 0 (Bytes 0..31)  : Cursor Preview Rune — Hollow/Target Ring (for Unlit square: turns ON -> Cyan)
      Pattern 4 (Bytes 32..63) : Cursor Preview Rune — X-Cross Ring (for Lit square: toggles OFF -> Magenta/Red)
      Pattern 8 (Bytes 64..95) : Cursor Preview Rune — Invalid / Blocked Marker (Dark Gray / Blink)
      Pattern 12 (Bytes 96..127): Imp Frame 0 (Wings Up, Horned Demon Imp)
      Pattern 16 (Bytes 128..159): Imp Frame 1 (Wings Down, Horned Demon Imp)
    """
    spt = bytearray(32 * 18)

    def set_spr16(pat_idx: int, rows16: list[int]) -> None:
        assert len(rows16) == 16
        base = (pat_idx // 4) * 32
        for r in range(16):
            val = rows16[r]
            if r < 8:
                spt[base + r] = (val >> 8) & 0xFF
                spt[base + 16 + r] = val & 0xFF
            else:
                spt[base + 8 + (r - 8)] = (val >> 8) & 0xFF
                spt[base + 24 + (r - 8)] = val & 0xFF

    def set_nova_layer_pair(pat_gold: int, pat_cyan: int, canvas16: list[str]) -> None:
        """
        Compiles a 16x16 2-layer NOVA overlay canvas ('Y' = Gold/Ivory Sprite #5,
        'C' = Cyan/Emerald Gem Sprite #6, '.' = Transparent) into two 16x16 hardware sprites!
        """
        assert len(canvas16) == 16
        gold_rows = []
        cyan_rows = []
        for s in canvas16:
            s_clean = s.replace(" ", "")
            assert len(s_clean) == 16, f"Expected 16 chars, got {len(s_clean)}: {s_clean}"
            g_val = 0
            c_val = 0
            for ch in s_clean:
                g_val = (g_val << 1) | (1 if ch == "Y" else 0)
                c_val = (c_val << 1) | (1 if ch == "C" else 0)
            gold_rows.append(g_val)
            cyan_rows.append(c_val)
        set_spr16(pat_gold, gold_rows)
        set_spr16(pat_cyan, cyan_rows)

    # Pattern 0: Isometric Diamond Cursor Ring (Turn ON - Cyan/White)
    set_spr16(0, [
        0x0000,
        0x0180,
        0x07E0,
        0x1FF8,
        0x399C,
        0x73CE,
        0xE7E7,
        0xE7E7,
        0xE7E7,
        0x73CE,
        0x399C,
        0x1FF8,
        0x07E0,
        0x0180,
        0x0000,
        0x0000,
    ])

    # Pattern 4: Isometric Diamond X-Invert Cursor (Toggle OFF - Magenta/Light Red)
    set_spr16(4, [
        0x0000,
        0x0180,
        0x0660,
        0x1998,
        0x366C,
        0x63C6,
        0xC183,
        0xC3C3,
        0xC183,
        0x63C6,
        0x366C,
        0x1998,
        0x0660,
        0x0180,
        0x0000,
        0x0000,
    ])

    # Pattern 8: Invalid / Out-of-bounds / Blocked Cursor (Small Warning Cross)
    set_spr16(8, [
        0x0000,
        0x0000,
        0x0000,
        0x0C30,
        0x1E78,
        0x0FF0,
        0x07E0,
        0x03C0,
        0x07E0,
        0x0FF0,
        0x1E78,
        0x0C30,
        0x0000,
        0x0000,
        0x0000,
        0x0000,
    ])

    # Pattern 12: Imp Frame 0 (Wings Up, Mischievous MSX Demon Imp)
    set_spr16(12, [
        0x1008,  # ...#........#... (Horns)
        0x381C,  # ..###......###..
        0x9FF9,  # #..##########..# (Wings up + head)
        0xFFFE,  # ###############.
        0x7DB6,  # .#####.##.##.##. (Glowing eyes)
        0x7FFE,  # .##############.
        0x3C3C,  # ..####....####.. (Fangs/grin)
        0x1FF8,  # ...##########...
        0x3FF8,  # ..###########...
        0x0FF0,  # ....########....
        0x1FF8,  # ...##########...
        0x1818,  # ...##......##...
        0x300C,  # ..##........##.. (Clawed feet)
        0x0000,
        0x0000,
        0x0000,
    ])

    # Pattern 16: Imp Frame 1 (Wings Down, Hovering Demon Imp)
    set_spr16(16, [
        0x0000,
        0x1008,  # ...#........#... (Horns)
        0x1818,  # ...##......##...
        0x1FF8,  # ...##########...
        0x3DB4,  # ..####.##.##.#.. (Glowing eyes)
        0x3FFC,  # ..############..
        0x7C3E,  # .#####....#####.
        0xFFFF,  # ################ (Wings down)
        0xEFFE,  # ###.###########.
        0x8FF1,  # #...########...#
        0x0FF0,  # ....########....
        0x0C30,  # ....##....##....
        0x1818,  # ...##......##...
        0x0000,
        0x0000,
        0x0000,
    ])

    # =========================================================================
    # NOVA 2-HEAD-TALL HOODED SUMMONER — 16x16 DUAL-LAYER HARDWARE OVERLAY SPRITES
    # Positioned at X = 120 (Cols 15..16), Y_attr = 17 (Screen Y = 18..33, y = 2..17 of NOVA)
    # =========================================================================
    # 1. Pose A (Idle): Patterns 20 (Gold/Ivory) & 24 (Cyan/Emerald Jewels & Eyes)
    set_nova_layer_pair(20, 24, [
        ". . . . . Y Y C C Y Y . . . . .",  # y=2 : Golden Tiara Upper Crest + Center Gem!
        ". . . Y Y Y Y C C Y Y Y Y . . .",  # y=3 : Wide Golden Tiara Band + 2x2 Center Gem!
        ". . Y . . . Y Y Y Y . . . Y . .",  # y=4 : Golden Hair Locks + Dark Upper Eyelashes (..) + Ivory Forehead!
        ". . Y . C . Y Y Y Y . C . Y . .",  # y=5 : Hair + 3-Color Eyes (Cyan Iris 'C' + Black Pupil '.') + Nose Bridge!
        ". . Y . Y C Y Y Y Y C Y . Y . .",  # y=6 : Hair + Lower Cyan Iris ('C') + Cute Ivory Cheeks!
        ". . . Y . Y Y Y Y Y Y . Y . . .",  # y=7 : Flowing Hair Tips + Smooth Rounded Ivory Face
        ". . . . . . Y Y Y Y . . . . . .",  # y=8 : Delicate Tapered Ivory Chin (outlined by dark BG!)
        ". . . . Y Y . . . . Y Y . . . .",  # y=9 : Golden Cloak Collar Lapel Trim
        ". . . . . Y Y C C Y Y . . . . .",  # y=10: Ornate Golden Collar Brooch + 2x2 Center Jewel!
        ". . . . . . Y C C Y . . . . . .",  # y=11: Lower Collar Brooch Frame + 2x2 Center Jewel!
        ". . . . . Y . . . . Y . . . . .",  # y=12: Double Vertical Gold Embroidery Lapel Trim
        ". . . . . Y . . . . Y . . . . .",  # y=13: Double Vertical Gold Embroidery Lapel Trim
        ". . . . . Y . . . . Y . . . . .",  # y=14: Double Vertical Gold Embroidery Lapel Trim
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=15: Ornate Golden Waist Belt + Center Buckle Jewel!
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=16: Ornate Golden Waist Belt + Center Buckle Jewel!
        ". . . . . Y . . . . Y . . . . .",  # y=17: Diagonal Gold Belt Sash & Lower Robe Trim!
    ])

    # 2. Pose B (Staff-Swing Cast & Spin Dir 0 Front): Patterns 28 (Gold) & 32 (Cyan)
    set_nova_layer_pair(28, 32, [
        "C . . . Y Y Y C C Y Y Y . . . C",  # y=2 : Flaring Tiara Crest + Shoulder Magic Sparks!
        ". C . Y Y Y Y C C Y Y Y Y . C .",  # y=3 : Flaring Golden Tiara + Glowing Gem
        ". . Y . . . Y Y Y Y . . . Y . .",  # y=4 : Intense Dark Eyebrows + Smooth Ivory Forehead
        ". . Y . C . Y Y Y Y . C . Y . .",  # y=5 : Focused 3-Color Casting Eyes (Cyan Iris + Black Pupil)
        ". . Y . Y C Y Y Y Y C Y . Y . .",  # y=6 : Lower Cyan Iris + Ivory Cheeks
        ". . . Y . Y Y Y Y Y Y . Y . . .",  # y=7 : Determined Ivory Face
        ". . . . . . Y Y Y Y . . . . . .",  # y=8 : Tapered Ivory Chin
        ". . . . Y Y . . . . Y Y . . . .",  # y=9 : Golden Collar Trim
        "C . . . . Y Y C C Y Y . . . . C",  # y=10: Flaring Collar Brooch + Magic Sparks
        ". . . . . . Y C C Y . . . . . .",  # y=11: Lower Collar Brooch
        ". . . . . . Y . . . . Y . . . .",  # y=12: Dynamic Twisted Gold Robe Trim (Staff Swing!)
        ". . . . . . Y . . . . Y . . . .",  # y=13: Dynamic Twisted Gold Robe Trim
        ". . . . . Y . . . . Y . . . . .",  # y=14: Gold Trim
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=15: Ornate Golden Waist Belt + Glowing Buckle
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=16: Ornate Golden Waist Belt
        ". . . . Y . . . . . . Y . . . .",  # y=17: Swirling Gold Skirt Trim
    ])

    # 3. Pose C1 (1-Line Clear — Wink Smile `^ v o` & Right-Hand Cheer!): Patterns 36 (Gold) & 40 (Cyan)
    set_nova_layer_pair(36, 40, [
        "C . . . . Y Y C C Y Y . . . . C",  # y=2 : Golden Tiara Crest + Center Gem + Cheek Sparkles!
        ". . . Y Y Y Y C C Y Y Y Y . . .",  # y=3 : Wide Golden Tiara Band + 2x2 Center Gem!
        ". . Y . Y Y Y Y Y Y . . . Y . .",  # y=4 : Hair + Smooth Left Forehead + Right Upper Eyelash!
        ". . Y . . . Y Y Y Y . C . Y . .",  # y=5 : Left Eye Happy Wink Arch (..) + Right Eye Pupil/Iris (.C)!
        ". . Y . Y Y Y Y Y Y C Y . Y . .",  # y=6 : Left Cheek + Right Eye Lower Cyan Iris (CY)!
        ". . . Y . Y Y . . Y Y . Y . . .",  # y=7 : Cute Open Happy Smile Mouth (..) on Ivory Cheeks!
        ". . . . . . Y Y Y Y . . . . . .",  # y=8 : Tapered Ivory Chin below smile!
        ". . . . Y Y . . . . Y Y . . . .",  # y=9 : Golden Cloak Collar Lapel Trim
        ". . . . . Y Y C C Y Y . . . . .",  # y=10: Ornate Golden Collar Brooch + 2x2 Center Jewel!
        ". . . . . . Y C C Y . . . . . .",  # y=11: Lower Collar Brooch Frame + 2x2 Center Jewel!
        ". . . . . Y . . . . Y . . . . .",  # y=12: Double Vertical Gold Embroidery Lapel Trim
        ". . . . . Y . . . . Y . . . . .",  # y=13: Double Vertical Gold Embroidery Lapel Trim
        ". . . . . Y . . . . Y . . . . .",  # y=14: Double Vertical Gold Embroidery Lapel Trim
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=15: Ornate Golden Waist Belt + Center Buckle Jewel!
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=16: Ornate Golden Waist Belt + Center Buckle Jewel!
        ". . . . . Y . . . . Y . . . . .",  # y=17: Diagonal Gold Belt Sash & Lower Robe Trim!
    ])

    # 4. Pose C2 (Multi-Line Clear & Stage Clear — Beaming Banzai Joy Jump `^ v ^`!): Patterns 44 (Gold) & 48 (Cyan)
    set_nova_layer_pair(44, 48, [
        "C . . . Y Y Y C C Y Y Y . . . C",  # y=2 : Flaring Golden Tiara Crest + Banzai Sparkles!
        ". C . Y Y Y Y C C Y Y Y Y . C .",  # y=3 : Wide Golden Tiara Band + 2x2 Center Gem!
        ". . Y . Y Y Y Y Y Y Y Y . Y . .",  # y=4 : Hair + Bright Forehead
        ". . Y . . . Y Y Y Y . . . Y . .",  # y=5 : Both Eyes in Beaming Happy Arch (`^ ^` = `..` at x=4..5 & 10..11)!
        ". . Y . Y Y Y Y Y Y Y Y . Y . .",  # y=6 : Rosy Ivory Cheeks under happy arched eyes!
        ". . . Y . Y Y . . Y Y . Y . . .",  # y=7 : Beaming Open Happy Smile Mouth (`v` = `..` at x=7..8)!
        ". . . . . . Y Y Y Y . . . . . .",  # y=8 : Tapered Ivory Chin below beaming smile!
        ". . . . Y Y . . . . Y Y . . . .",  # y=9 : Golden Cloak Collar Trim
        "C . . . . Y Y C C Y Y . . . . C",  # y=10: Ornate Golden Collar Brooch + 2x2 Center Jewel + Sparkles!
        ". . . . . . Y C C Y . . . . . .",  # y=11: Lower Collar Brooch Frame
        ". . . . . Y . . . . Y . . . . .",  # y=12: Double Vertical Gold Embroidery Lapel Trim
        ". . . . . Y . . . . Y . . . . .",  # y=13: Double Vertical Gold Embroidery Lapel Trim
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=14: Ornate Golden Waist Belt lifted in Banzai stretch!
        ". . . . Y Y Y C C Y Y Y . . . .",  # y=15: Ornate Golden Waist Belt + Center Buckle Jewel!
        ". . . . . Y . . . . Y . . . . .",  # y=16: Gold Skirt Trim
        ". . . . . . . . . . . . . . . .",  # y=17: Clean margin during jump
    ])

    # 5. Pose C3 (1-Time Turn 90-deg Left Profile): Patterns 52 (Gold) & 56 (Cyan)
    LEFT_PROFILE_CANVAS = [
        ". . . . Y Y C . . . . . . . . C",
        ". . . Y Y C C Y Y . . . . . C .",
        ". . . Y Y Y . Y Y . . . . . . .",
        ". . . C C Y Y Y Y . . . . . . .",
        ". . Y C C Y Y Y Y . . . . . . .",
        ". . . Y Y Y Y . Y . . . . . . .",
        ". . . . Y Y . . . . . . . . . .",
        ". . . . . Y Y Y . . . . . . . .",
        ". . . C Y Y . . . . . . . . C .",
        ". . . . Y Y . . . . . . . . . .",
        ". . . . . Y . . Y . . . . . . .",
        ". . . . . Y . . Y . . . . . . .",
        ". . . . . . Y . . Y . . . . . .",
        ". . . . Y Y C Y Y Y Y . . . . .",
        ". . . . Y Y C Y Y Y Y . . . . .",
        ". . . . . Y . . . Y . . . . . .",
    ]
    set_nova_layer_pair(52, 56, LEFT_PROFILE_CANVAS)

    # 6. Pose C4 (1-Time Turn 270-deg Right Profile): Patterns 60 (Gold) & 64 (Cyan)
    RIGHT_PROFILE_CANVAS = [
        " ".join(reversed(row.replace(" ", ""))) for row in LEFT_PROFILE_CANVAS
    ]
    set_nova_layer_pair(60, 64, RIGHT_PROFILE_CANVAS)

    return bytes(spt)


# =============================================================================
# 3. Precomputed Isometric Cell Lookup Tables & Piece Form Tables for Z80
# =============================================================================
def generate_z80_tables() -> str:
    """
    Generates Z80 lookup tables for:
      - CELL_BIT_MASK_TABLE (25 x 4 bytes, 32-bit LE mask 1UL << idx)
      - LINES_MASK_TABLE (12 x 4 bytes, 32-bit LE line clear masks)
      - CELL_VRAM_OFFSET_TABLE (25 x 2 bytes, Name Table offset 0..767 for TL=(col+1, row+0) of each cell)
      - CELL_SPRITE_XY_TABLE (25 x 2 bytes, Sprite X, Y centered on each isometric diamond)
      - OUTER_PERIMETER_TABLE (Static Name Table offsets & tile IDs for the outer diamond tips & 3D skirt)
      - PIECE_FORM_START_TABLE (5 bytes) & PIECE_FORM_COUNT_TABLE (5 bytes)
      - FORM_DELTA_TABLE (18 x 6 bytes: (dx0-1, dy0-1, dx1-1, dy1-1, dx2-1, dy2-1) signed offsets from cursor (bx,by))
      - PERIMETER_16_INDICES (16 bytes: bit indices 0..24 of the 16 outer perimeter cells for Imp spawning)
      - ADJACENT_4_TABLE (25 x 5 bytes: count, n0, n1, n2, n3 for Imp orthogonal 4-neighbor movement)
    """
    lines_out = [
        "; =============================================================================",
        "; Auto-generated Lookup Tables by build.py",
        "; =============================================================================",
        "",
        "CELL_BIT_MASK_TABLE:",
    ]
    for idx in range(25):
        m = 1 << idx
        b0 = m & 0xFF
        b1 = (m >> 8) & 0xFF
        b2 = (m >> 16) & 0xFF
        b3 = (m >> 24) & 0xFF
        lines_out.append(f"    DB ${b0:02X}, ${b1:02X}, ${b2:02X}, ${b3:02X} ; bit {idx}")

    lines_out.append("")
    lines_out.append("LINES_MASK_TABLE:")
    for i, m in enumerate(LINES):
        b0 = m & 0xFF
        b1 = (m >> 8) & 0xFF
        b2 = (m >> 16) & 0xFF
        b3 = (m >> 24) & 0xFF
        lines_out.append(f"    DB ${b0:02X}, ${b1:02X}, ${b2:02X}, ${b3:02X} ; line {i}")

    # Isometric Coordinates:
    # Lowered by +3 rows (+24px) to ORIGIN_X = 112 (col 14), ORIGIN_Y = 56 (row 7)
    # so Rows 2..6 above the board form the animated Celestial Nova Sanctum Reactor stage!
    #   px = 112 + (x - y) * 16 -> col = 14 + (x - y) * 2
    #   py = 56 + (x + y) * 8   -> row = 7 + (x + y)
    # Center 2x2 characters of cell (x, y) start at TL = (col + 1, row + 0):
    #   nt_offset = row * 32 + (col + 1)
    # Sprite 16x16 centered on the 32x16 diamond:
    #   diamond center is (px + 16, py + 8)
    #   16x16 sprite top-left is (px + 8, py - 1) (remember TMS9918A sprite Y is displayed at Y+1!)
    ORIGIN_COL = 14
    ORIGIN_ROW = 7
    ORIGIN_PX = ORIGIN_COL * 8
    ORIGIN_PY = ORIGIN_ROW * 8

    lines_out.append("")
    lines_out.append("CELL_NT_OFFSET_TABLE:")
    for y in range(5):
        for x in range(5):
            col = ORIGIN_COL + (x - y) * 2
            row = ORIGIN_ROW + (x + y)
            nt_off = row * 32 + (col + 1)
            lines_out.append(f"    DW ${nt_off:04X} ; ({x},{y}) col={col+1} row={row}")

    lines_out.append("")
    lines_out.append("CELL_SPRITE_XY_TABLE:")
    for y in range(5):
        for x in range(5):
            px = ORIGIN_PX + (x - y) * 16
            py = ORIGIN_PY + (x + y) * 8
            sx = px + 8
            sy = py - 1  # TMS9918A displays at sy + 1 = py
            lines_out.append(f"    DB ${sx:02X}, ${sy:02X} ; ({x},{y}) px={px} py={py}")

    # Outer perimeter tip & 3D skirt tiles (drawn on board background setup)
    perimeter_entries = []
    # 1. Left NW tips: x=0, y=0..4 -> (col+0, row+0) gets tile 168 (Group 21: BG=Black)
    for y in range(5):
        x = 0
        col = ORIGIN_COL + (x - y) * 2
        row = ORIGIN_ROW + (x + y)
        perimeter_entries.append((row * 32 + col, 168))
    # 2. Right NE tips: y=0, x=0..4 -> (col+3, row+0) gets tile 169 (Group 21: BG=Black)
    for x in range(5):
        y = 0
        col = ORIGIN_COL + (x - y) * 2
        row = ORIGIN_ROW + (x + y)
        perimeter_entries.append((row * 32 + col + 3, 169))
    # 3. Bottom-Left SW tips: y=4, x=0..4 -> (col+0, row+1) gets tile 170, and (col+1, row+2) gets skirt 172
    for x in range(5):
        y = 4
        col = ORIGIN_COL + (x - y) * 2
        row = ORIGIN_ROW + (x + y)
        perimeter_entries.append(((row + 1) * 32 + col, 170))
        perimeter_entries.append(((row + 2) * 32 + col + 1, 172))
    # 4. Bottom-Right SE tips: x=4, y=0..4 -> (col+3, row+1) gets tile 171, and (col+2, row+2) gets skirt 173
    for y in range(5):
        x = 4
        col = ORIGIN_COL + (x - y) * 2
        row = ORIGIN_ROW + (x + y)
        perimeter_entries.append(((row + 1) * 32 + col + 3, 171))
        perimeter_entries.append(((row + 2) * 32 + col + 2, 173))

    lines_out.append("")
    lines_out.append(f"OUTER_RIM_COUNT EQU {len(perimeter_entries)}")
    lines_out.append("OUTER_RIM_TABLE:")
    for off, tid in perimeter_entries:
        lines_out.append(f"    DW ${off:04X}")
        lines_out.append(f"    DB ${tid:02X}")

    # Piece Form Tables
    lines_out.append("")
    lines_out.append("PIECE_FORM_START_TABLE:")
    lines_out.append("    DB " + ", ".join(f"{s}" for s in PIECE_FORM_START))
    lines_out.append("PIECE_FORM_COUNT_TABLE:")
    lines_out.append("    DB " + ", ".join(f"{c}" for c in PIECE_FORM_COUNT))

    lines_out.append("")
    lines_out.append("; Each form has 3 points: (dx0-1, dy0-1, dx1-1, dy1-1, dx2-1, dy2-1) in [-1..+1]")
    lines_out.append("FORM_DELTA_TABLE:")
    for fid, (pid, fidx, pts) in enumerate(ALL_18_FORMS):
        deltas = []
        for dx, dy in pts:
            sdx = (dx - 1) & 0xFF
            sdy = (dy - 1) & 0xFF
            deltas.extend([f"${sdx:02X}", f"${sdy:02X}"])
        lines_out.append(f"    DB {', '.join(deltas)} ; Form {fid:02d} (Piece {pid}.{fidx})")

    lines_out.append("")
    lines_out.append("; Bounding-box valid cursor range for each form: (min_bx, max_bx, min_by, max_by)")
    lines_out.append("FORM_BOUNDS_TABLE:")
    for fid, (pid, fidx, pts) in enumerate(ALL_18_FORMS):
        sdxs = [dx - 1 for dx, _dy in pts]
        sdys = [dy - 1 for _dx, dy in pts]
        min_bx = max(0, -min(sdxs))
        max_bx = min(4, 4 - max(sdxs))
        min_by = max(0, -min(sdys))
        max_by = min(4, 4 - max(sdys))
        lines_out.append(
            f"    DB {min_bx}, {max_bx}, {min_by}, {max_by} ; Form {fid:02d} (Piece {pid}.{fidx})"
        )

    # 16 Outer Perimeter cell bit indices (0..24) for Endless Mode Imp spawning
    perim16 = []
    for y in range(5):
        for x in range(5):
            if x == 0 or x == 4 or y == 0 or y == 4:
                perim16.append(y * 5 + x)
    assert len(perim16) == 16
    lines_out.append("")
    lines_out.append("PERIMETER_16_TABLE:")
    lines_out.append("    DB " + ", ".join(f"{idx}" for idx in perim16))

    # Orthogonal 4-neighbor table for Imp movement: 4 bytes per cell (FF if out of bounds)
    lines_out.append("")
    lines_out.append("ADJACENT_4_TABLE:")
    for y in range(5):
        for x in range(5):
            nbrs = []
            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx <= 4 and 0 <= ny <= 4:
                    nbrs.append(f"${ny * 5 + nx:02X}")
                else:
                    nbrs.append("$FF")
            lines_out.append(f"    DB {', '.join(nbrs)} ; cell {y*5+x} ({x},{y})")

    return "\n".join(lines_out) + "\n"


def main() -> None:
    src_dir = os.path.join(BASE_DIR, "src")
    os.makedirs(src_dir, exist_ok=True)

    pgt, ct = build_pcg_and_colors()
    spt = build_sprite_patterns()

    # Write generated tables & asset blobs to src/assets_data.inc
    inc_path = os.path.join(src_dir, "assets_data.inc")
    with open(inc_path, "w", encoding="utf-8") as f:
        f.write(generate_z80_tables())
        f.write("\n; --- SCREEN 1 Pattern Generator Table (2048 bytes) ---\n")
        f.write("PGT_DATA:\n")
        for i in range(0, len(pgt), 16):
            chunk = pgt[i : i + 16]
            f.write("    DB " + ", ".join(f"${b:02X}" for b in chunk) + "\n")
        f.write("\n; --- SCREEN 1 Color Table (32 bytes) ---\n")
        f.write("CT_DATA:\n")
        for i in range(0, len(ct), 16):
            chunk = ct[i : i + 16]
            f.write("    DB " + ", ".join(f"${b:02X}" for b in chunk) + "\n")
        f.write(f"\n; --- Sprite Pattern Generator Table ({len(spt)} bytes) ---\n")
        f.write("SPT_DATA:\n")
        for i in range(0, len(spt), 16):
            chunk = spt[i : i + 16]
            f.write("    DB " + ", ".join(f"${b:02X}" for b in chunk) + "\n")

    print(f"Generated {inc_path} (PGT={len(pgt)}B, CT={len(ct)}B, SPT={len(spt)}B)")

    # Assemble main Z80 source combined with includes
    main_asm_path = os.path.join(src_dir, "nova_rune_matrix.asm")
    stages_inc_path = os.path.join(src_dir, "stages_data.inc")

    if not os.path.exists(main_asm_path):
        print(f"Note: {main_asm_path} not yet created; skipping ROM link.")
        return

    with open(main_asm_path, "r", encoding="utf-8") as f:
        main_src = f.read()
    with open(inc_path, "r", encoding="utf-8") as f:
        assets_src = f.read()
    with open(stages_inc_path, "r", encoding="utf-8") as f:
        stages_src = f.read()

    combined_src = main_src + "\n" + assets_src + "\n" + stages_src + "\n"
    combined_path = os.path.join(src_dir, "_combined_build.asm")
    with open(combined_path, "w", encoding="utf-8") as f:
        f.write(combined_src)

    asm = Z80Assembler()
    rom_bytes = asm.assemble(combined_src)

    # Pad/verify 32KB plain ROM (0x4000..0xBFFF)
    if len(rom_bytes) > 32768:
        raise ValueError(f"ROM size {len(rom_bytes)} exceeds 32768 bytes!")
    used_bytes = len(rom_bytes)
    rom_padded = rom_bytes + bytes([0xFF] * (32768 - used_bytes))

    rom_path = os.path.join(BASE_DIR, "nova_rune_matrix.rom")
    sym_path = os.path.join(BASE_DIR, "nova_rune_matrix.sym")
    with open(rom_path, "wb") as f:
        f.write(rom_padded)

    with open(sym_path, "w", encoding="utf-8") as f:
        for sym_name, addr in sorted(asm.symbols.items(), key=lambda kv: kv[1]):
            f.write(f"{addr:04X} {sym_name}\n")

    print(f"Built 32KB MSX1 ROM: {rom_path} (Code+Data: {used_bytes} / 32768 bytes, {used_bytes*100/32768:.1f}%)")


if __name__ == "__main__":
    main()
