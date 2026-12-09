#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#1) — REVERSI 8x8 MSX1 SCREEN 2 Asset Generator
Generates 64 crisp 8x8 BG tiles (512B PGT + 512B PCT) and 5 hardware sprites (SGT):
  - Two-tone felt green 8x8 checkerboard (Dark Green 0xC / Medium Green 0x2)
    so every 8x1 scanline strictly respects TMS9918A 2-color limit with ZERO clash!
  - 16x16 (2x2 tile) states per parity:
      Empty (subtle corner dots), Legal Move guide (Light Yellow diamond),
      Black Disc (crisp 12x12 black disc), White Disc (crisp 12x12 white disc w/ gray bottom shading),
      Flip Mid-Frame (slim vertical ellipse during disc flip animation).
  - Side panel emblems (Black/White large discs), score gauge bars, row numbers 1..8.
  - Hardware sprites: 4-corner 16x16 cursor brackets + Last-Move center marker dot.
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "rev_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def bits_from_art(rows):
    out = bytearray()
    for r in rows:
        b = 0
        for i, ch in enumerate(r[:8]):
            if ch != '.':
                b |= (0x80 >> i)
        out.append(b)
    return bytes(out)

def build_reversi_assets():
    pgt = bytearray(512)  # 64 tiles x 8B
    pct = bytearray(512)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 16x16 full cell templates (16 strings of 16 chars)
    EMPTY_16 = [
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
    ]

    LEGAL_16 = [
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......##.......",
        "......####......",
        "......####......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
    ]

    DISC_16 = [
        "#..............#",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "..############..",
        ".##############.",
        ".##############.",
        ".##############.",
        ".##############.",
        "..############..",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
        "#..............#",
    ]

    FLIP_16 = [
        "#..............#",
        "................",
        ".......##.......",
        "......####......",
        "......####......",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        "......####......",
        "......####......",
        ".......##.......",
        "................",
        "#..............#",
    ]

    def set_2x2(base_tid, art16, col_rows_16):
        # TL, TR, BL, BR
        tl_art = [art16[r][0:8] for r in range(0, 8)]
        tr_art = [art16[r][8:16] for r in range(0, 8)]
        bl_art = [art16[r][0:8] for r in range(8, 16)]
        br_art = [art16[r][8:16] for r in range(8, 16)]
        top_c = col_rows_16[0:8]
        bot_c = col_rows_16[8:16]
        set_t(base_tid + 0, tl_art, top_c)
        set_t(base_tid + 1, tr_art, top_c)
        set_t(base_tid + 2, bl_art, bot_c)
        set_t(base_tid + 3, br_art, bot_c)

    # Parity 0 (base 0..19): Dark Green background (0x0C)
    # Parity 1 (base 20..39): Medium Green background (0x02)
    for parity, bg in [(0, 0x0C), (1, 0x02)]:
        b = parity * 20
        c_dot  = 0x10 | bg   # black corner dot on felt green
        c_leg  = 0xB0 | bg   # light yellow legal marker on felt green
        c_blk  = 0x10 | bg   # jet black disc on felt green
        c_wht  = 0xF0 | bg   # pure white disc top/mid on felt green
        c_wsh  = 0xE0 | bg   # subtle light gray bottom shading on white disc
        c_flp  = 0xE0 | bg   # silver flip mid-frame

        # Empty (b+0..3)
        set_2x2(b + 0, EMPTY_16, [c_dot]*16)
        # Legal move (b+4..7): row 0 and 15 have corner dots (black), middle has yellow diamond
        leg_cols = [c_dot, c_dot] + [c_leg]*12 + [c_dot, c_dot]
        set_2x2(b + 4, LEGAL_16, leg_cols)
        # Black disc (b+8..11)
        set_2x2(b + 8, DISC_16, [c_blk]*16)
        # White disc (b+12..15): row 0/15 black corner dots, rows 2..11 white, rows 12..13 gray shade
        wht_cols = [c_dot, c_dot] + [c_wht]*10 + [c_wsh, c_wsh] + [c_dot, c_dot]
        set_2x2(b + 12, DISC_16, wht_cols)
        # Flip mid-frame (b+16..19)
        flp_cols = [c_dot, c_dot] + [c_flp]*12 + [c_dot, c_dot]
        set_2x2(b + 16, FLIP_16, flp_cols)

    # --- Side Panel & Decoration Tiles (40..63) ---
    # 40: Subtle dark tabletop backdrop
    set_t(40, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        ".......#",
    ], 0x41)

    # 41: Left/Right gold/white board edge trim (vertical border)
    set_t(41, [
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
        "..##....",
    ], 0xA1)

    # 42: Black player gauge filled bar (Cyan accent)
    set_t(42, [
        "........",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
        "........",
    ], 0x71)

    # 43: White player gauge filled bar (Pure White)
    set_t(43, [
        "........",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        ".######.",
        "........",
        "........",
    ], 0xF1)

    # 44: Empty gauge slot (subtle dark gray/blue outline)
    set_t(44, [
        "........",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".######.",
        "........",
        "........",
    ], 0x41)

    # 45..48: Side Panel BLACK Player Emblem (2x2 hollow/ringed dark disc with Cyan rim on black)
    BLK_EMB_16 = [
        "................",
        "....########....",
        "..###......###..",
        ".##..........##.",
        ".#............#.",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        ".#............#.",
        ".##..........##.",
        "..###......###..",
        "....########....",
        "................",
    ]
    set_2x2(45, BLK_EMB_16, [0x71]*16)

    # 49..52: Side Panel WHITE Player Emblem (2x2 solid white disc on black)
    WHT_EMB_16 = [
        "................",
        "....########....",
        "..############..",
        ".##############.",
        ".##############.",
        "################",
        "################",
        "################",
        "################",
        "################",
        "################",
        ".##############.",
        ".##############.",
        "..############..",
        "....########....",
        "................",
    ]
    set_2x2(49, WHT_EMB_16, [0xF1]*12 + [0xE1]*4)

    # 53: Active Turn Indicator Star/Arrow (Light Yellow)
    set_t(53, [
        "........",
        "...##...",
        "..####..",
        ".######.",
        "..####..",
        "...##...",
        "........",
        "........",
    ], 0xB1)

    # 54: Inactive space (pure black)
    set_t(54, ["........"]*8, 0x11)

    # 55: Decorative horizontal divider bar for side panels
    set_t(55, [
        "........",
        "........",
        "........",
        "########",
        "........",
        "........",
        "........",
        "........",
    ], 0x41)

    # 56..63: Crisp Row Labels '1'..'8' (for col 7 beside the board)
    DIGITS_1_8 = [
        ["........", "...##...", "..###...", "...##...", "...##...", "...##...", "..####..", "........"], # 1
        ["........", "..####..", ".##..##.", "....##..", "...##...", "..##....", ".######.", "........"], # 2
        ["........", "..####..", ".##..##.", "....##..", "..###...", ".##..##.", "..####..", "........"], # 3
        ["........", "....##..", "...###..", "..####..", ".##.##..", ".######.", "....##..", "........"], # 4
        ["........", ".######.", ".##.....", ".#####..", ".....##.", ".##..##.", "..####..", "........"], # 5
        ["........", "..####..", ".##.....", ".#####..", ".##..##.", ".##..##.", "..####..", "........"], # 6
        ["........", ".######.", "....##..", "...##...", "..##....", "..##....", "..##....", "........"], # 7
        ["........", "..####..", ".##..##.", "..####..", ".##..##.", ".##..##.", "..####..", "........"], # 8
    ]
    for i, art in enumerate(DIGITS_1_8):
        set_t(56 + i, art, 0xE1)

    # --- Hardware Sprites (8x8): 4-corner cursor brackets + Last-Move center dot ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: Cursor Top-Left bracket
    set_spr(0, [
        "#####...",
        "#####...",
        "##......",
        "##......",
        "##......",
        "........",
        "........",
        "........",
    ])
    # 1: Cursor Top-Right bracket
    set_spr(1, [
        "...#####",
        "...#####",
        "......##",
        "......##",
        "......##",
        "........",
        "........",
        "........",
    ])
    # 2: Cursor Bottom-Left bracket
    set_spr(2, [
        "........",
        "........",
        "........",
        "##......",
        "##......",
        "##......",
        "#####...",
        "#####...",
    ])
    # 3: Cursor Bottom-Right bracket
    set_spr(3, [
        "........",
        "........",
        "........",
        "......##",
        "......##",
        "......##",
        "...#####",
        "...#####",
    ])
    # 4: Last-Move indicator (crisp small red/orange square at center of 16x16 disc)
    set_spr(4, [
        "........",
        "........",
        "..####..",
        ".##..##.",
        ".##..##.",
        "..####..",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "rev_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "rev_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "rev_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Reversi 8x8 assets (64 tiles + 5 sprites) in build/rev_assets/")

if __name__ == "__main__":
    build_reversi_assets()
