#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#5) — CHESS 8x8 MSX1 SCREEN 2 Asset Generator
Generates 144 crisp 8x8 BG tiles (1152B PGT + 1152B PCT) and 5 hardware sprites:
  - Tournament Chessboard colors (ZERO TMS9918A color clash!):
      Light Square = Dark Yellow / Cream (0x0A)
      Dark Square  = Dark Green (0x0C)
      White Pieces = Pure White (0x0F) w/ subtle Gray base shade (0x0E)
      Black Pieces = Jet Black (0x01)
  - 16x16 (2x2 tiles) crisp Staunton silhouettes for all 6 piece types:
      Pawn, Knight, Bishop, Rook, Queen, King
  - Per square parity (Light=0..55, Dark=56..111):
      +0..3:   Empty square
      +4..7:   Legal move empty-square guide dot (Cyan/Red contrast)
      +8..31:  White P, N, B, R, Q, K (6 x 4 tiles)
      +32..55: Black P, N, B, R, Q, K (6 x 4 tiles)
  - Side panel: Row labels 1..8, Wood trim, White/Black King emblems, Turn star, Backdrop.
  - Hardware sprites: 16x16 4-corner cursor brackets + Selected-piece / Capture marker.
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "chess_assets")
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

def build_chess_assets():
    pgt = bytearray(1280)  # 160 tiles x 8B
    pct = bytearray(1280)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    def set_2x2(base_tid, art16, col_rows_16):
        tl = [art16[r][0:8] for r in range(0, 8)]
        tr = [art16[r][8:16] for r in range(0, 8)]
        bl = [art16[r][0:8] for r in range(8, 16)]
        br = [art16[r][8:16] for r in range(8, 16)]
        c_top = col_rows_16[0:8] if isinstance(col_rows_16, list) else col_rows_16
        c_bot = col_rows_16[8:16] if isinstance(col_rows_16, list) else col_rows_16
        set_t(base_tid + 0, tl, c_top)
        set_t(base_tid + 1, tr, c_top)
        set_t(base_tid + 2, bl, c_bot)
        set_t(base_tid + 3, br, c_bot)

    EMPTY_16 = ["................"]*16

    LEGAL_16 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "......####......",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        ".....######.....",
        "......####......",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]

    # Crisp 16x16 Staunton Chess Piece Silhouettes (6 types: P, N, B, R, Q, K)
    PAWN_16 = [
        "................",
        "................",
        "......####......",
        ".....######.....",
        ".....######.....",
        "......####......",
        ".....######.....",
        "......####......",
        "......####......",
        ".....######.....",
        "....########....",
        "....########....",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    KNIGHT_16 = [
        "................",
        ".....###........",
        "....######......",
        "...########.....",
        "..###.######....",
        ".###########....",
        ".#####..#####...",
        "..###...#####...",
        ".......######...",
        "......#######...",
        ".....########...",
        "....#########...",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    BISHOP_16 = [
        "................",
        ".......##.......",
        "......####......",
        ".....######.....",
        "....###..###....",
        "....##.##.##....",
        "....###..###....",
        ".....######.....",
        "......####......",
        ".....######.....",
        ".....######.....",
        "....########....",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    ROOK_16 = [
        "................",
        "..###..##..###..",
        "..###..##..###..",
        "..############..",
        "...##########...",
        "....########....",
        "....########....",
        "....########....",
        "....########....",
        "....########....",
        "....########....",
        "...##########...",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    QUEEN_16 = [
        "................",
        ".##...####...##.",
        ".##....##....##.",
        "..##..####..##..",
        "..##..####..##..",
        "..###.####.###..",
        "...##########...",
        "...##########...",
        "....########....",
        "....########....",
        "....########....",
        "...##########...",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    KING_16 = [
        ".......##.......",
        ".....######.....",
        ".......##.......",
        "....########....",
        "..############..",
        ".#####.##.#####.",
        ".#####.##.#####.",
        "..####.##.####..",
        "...##########...",
        "....########....",
        "....########....",
        "...##########...",
        "...##########...",
        "..############..",
        "..############..",
        "................",
    ]

    PIECES = [PAWN_16, KNIGHT_16, BISHOP_16, ROOK_16, QUEEN_16, KING_16]

    # Parity 0 (base 0..55):  Light Square = Dark Yellow (0x0A)
    # Parity 1 (base 56..111): Dark Square = Dark Green  (0x0C)
    for parity, bg in [(0, 0x0A), (1, 0x0C)]:
        b = parity * 56
        c_emp = 0x10 | bg
        # Legal dot: Dark Blue (0x4) on Light Yellow, Light Yellow (0xB) on Dark Green -> super clear!
        c_leg = (0x40 | bg) if parity == 0 else (0xB0 | bg)
        # White piece: Pure White (0xF) top/mid, Gray (0xE) base pedestal
        c_wht = [0xF0 | bg]*13 + [0xE0 | bg]*3
        # Black piece: Jet Black (0x1)
        c_blk = [0x10 | bg]*16

        set_2x2(b + 0, EMPTY_16, c_emp)
        set_2x2(b + 4, LEGAL_16, c_leg)
        for pi, art in enumerate(PIECES):
            set_2x2(b + 8  + pi*4, art, c_wht)   # White pieces: +8..+31
            set_2x2(b + 32 + pi*4, art, c_blk)   # Black pieces: +32..+55

    # --- Side Panel & Decoration Tiles (112..143) ---
    # 112: Dark tabletop backdrop
    set_t(112, ["........","........","........","........","........","........","........",".......#"], 0x41)
    # 113: Vertical gold board border
    set_t(113, ["..##....","..##....","..##....","..##....","..##....","..##....","..##....","..##...."], 0xA1)
    # 114: Horizontal divider
    set_t(114, ["........","........","........","########","........","........","........","........"], 0x41)
    # 115: Active Turn Star (Light Yellow)
    set_t(115, ["........","...##...","..####..",".######.","..####..","...##...","........","........"], 0xB1)
    # 116..119: White King Emblem (2x2 on black)
    set_2x2(116, KING_16, [0xF1]*13 + [0xE1]*3)
    # 120..123: Black King Emblem (Cyan-outlined silhouette on black!)
    set_2x2(120, KING_16, [0x71]*13 + [0x51]*3)
    # 124: Check Warning '!' badge (Bright Red on black)
    set_t(124, ["...##...","...##...","...##...","...##...","...##...","........","...##...","........"], 0x81)

    # 128..135: Rank Numbers '8' down to '1' (placed on col 7 rows 0,2,4,6,8,10,12,14!)
    DIGITS_1_8 = [
        ["........","...##...","..###...","...##...","...##...","...##...","..####..","........"], # 1
        ["........","..####..",".##..##.","....##..","...##...","..##....",".######.","........"], # 2
        ["........","..####..",".##..##.","....##..","..###...",".##..##.","..####..","........"], # 3
        ["........","....##..","...###..","..####..",".##.##..",".######.","....##..","........"], # 4
        ["........",".######.",".##.....",".#####..",".....##.",".##..##.","..####..","........"], # 5
        ["........","..####..",".##.....",".#####..",".##..##.",".##..##.","..####..","........"], # 6
        ["........",".######.","....##..","...##...","..##....","..##....","..##....","........"], # 7
        ["........","..####..",".##..##.","..####..",".##..##.",".##..##.","..####..","........"], # 8
    ]
    for i, art in enumerate(DIGITS_1_8):
        set_t(128 + i, art, 0xE1)

    # --- Hardware Sprites (8x8): 16x16 Cursor (0..3) + Selected-Square Center Marker (4) ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    set_spr(0, ["#####...","#####...","##......","##......","##......","........","........","........"])
    set_spr(1, ["...#####","...#####","......##","......##","......##","........","........","........"])
    set_spr(2, ["........","........","........","##......","##......","##......","#####...","#####..."])
    set_spr(3, ["........","........","........","......##","......##","......##","...#####","...#####"])
    # 4: Selected Piece / Last Move crisp top-left corner dot (4x4)
    set_spr(4, [
        ".###....",
        "#####...",
        "##.##...",
        "#####...",
        ".###....",
        "........",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "chess_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "chess_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "chess_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Chess 8x8 assets (136 tiles + 5 sprites) in build/chess_assets/")

if __name__ == "__main__":
    build_chess_assets()
