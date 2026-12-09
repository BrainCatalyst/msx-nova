#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#3) — GO 8x8 (Rev 2: Edge-Perfect Lines & Zero Bleed)
Generates 192 crisp 8x8 BG tiles (1536B PGT + 1536B PCT) and 7 hardware sprites:
  - 16x16 (2x2 tiles, for 4x4 / 5x5 / 7x7):
      0..39:   Empty intersections (10: +, TL, TR, BL, BR, Top, Bot, Left, Right, Hoshi)
      40..51:  Black Stone (3 variants: Mid, Top-edge [no upper line], Bot-edge [no lower line])
      52..63:  White Stone (3 variants: Mid, Top-edge, Bot-edge)
      64..99:  Black Territory (9 edge/corner shapes preserving ALL board edge lines!)
      100..135: White Territory (9 edge/corner shapes preserving ALL board edge lines!)
  - 8x8 (1x1 tile, for 9x9):
      136..145: Empty intersections (10)
      146..148: Black Stone (Mid, Top, Bot)
      149..151: White Stone (Mid, Top, Bot)
      152..160: Black Territory (9 edge/corner shapes)
      161..169: White Territory (9 edge/corner shapes)
  - 170..178: Column Labels 'A'..'I'
  - 180..191: Backdrop, Wood Frame, Divider, Turn Star, Black/White Side Emblems
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "go_assets")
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

def build_go_assets():
    pgt = bytearray(1536)  # 192 tiles x 8B
    pct = bytearray(1536)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    def set_2x2(base_tid, art16, col_rows_16):
        tl = [art16[r][0:8] for r in range(0, 8)]
        tr = [art16[r][8:16] for r in range(0, 8)]
        bl = [art16[r][0:8] for r in range(8, 16)]
        br = [art16[r][8:16] for r in range(8, 16)]
        set_t(base_tid + 0, tl, col_rows_16[0:8])
        set_t(base_tid + 1, tr, col_rows_16[0:8])
        set_t(base_tid + 2, bl, col_rows_16[8:16])
        set_t(base_tid + 3, br, col_rows_16[8:16])

    WOOD_BLK = 0x1A  # Black on Kaya Dark Yellow (0x0A)
    WOOD_WHT = 0xFA  # Pure White on Dark Yellow
    WOOD_SHD = 0xEA  # Subtle Gray shade on Dark Yellow

    # 9 edge/corner shapes + 1 hoshi: (up, dn, lf, rt, hoshi)
    SHAPES_9 = [
        (True,  True,  True,  True),  # 0: +
        (False, True,  False, True),  # 1: TL
        (False, True,  True,  False), # 2: TR
        (True,  False, False, True),  # 3: BL
        (True,  False, True,  False), # 4: BR
        (False, True,  True,  True),  # 5: Top
        (True,  False, True,  True),  # 6: Bot
        (True,  True,  False, True),  # 7: Left
        (True,  True,  True,  False), # 8: Right
    ]

    def make_grid_16(up, dn, lf, rt, hoshi=False):
        grid = [['.' for _ in range(16)] for _ in range(16)]
        if up:
            for r in range(0, 8): grid[r][7] = '#'
        if dn:
            for r in range(7, 16): grid[r][7] = '#'
        if lf:
            for c in range(0, 8): grid[7][c] = '#'
        if rt:
            for c in range(7, 16): grid[7][c] = '#'
        grid[7][7] = '#'
        if hoshi:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    grid[7+dr][7+dc] = '#'
        return grid

    # =========================================================================
    # PART A: 16x16 (2x2 tiles) for 4x4 / 5x5 / 7x7 boards
    # =========================================================================
    # 0..39: Empty intersections (0..8 = 9 shapes, 9 = Hoshi)
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_16(up, dn, lf, rt, False)
        set_2x2(si * 4, ["".join(row) for row in g], [WOOD_BLK]*16)
    g_h = make_grid_16(True, True, True, True, True)
    set_2x2(9 * 4, ["".join(row) for row in g_h], [WOOD_BLK]*16)

    # 16x16 Stone body (crisp 14x14 circle at x=1..14, y=1..14 -> zero left/right edge bleed!)
    def make_stone_16(up_stub, dn_stub):
        art = [
            "................",
            "....#######.....",
            "..###########...",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            ".#############..",
            "..###########...",
            "....#######.....",
            "................",
            "................",
        ]
        rows = [list(r) for r in art]
        if up_stub:
            rows[0][7] = '#'
        if dn_stub:
            rows[14][7] = '#'
            rows[15][7] = '#'
        return ["".join(r) for r in rows]

    # 40..51: Black Stone 16x16 (0=Mid, 1=Top [no up stub], 2=Bot [no dn stub])
    set_2x2(40, make_stone_16(True,  True),  [WOOD_BLK]*16)
    set_2x2(44, make_stone_16(False, True),  [WOOD_BLK]*16)
    set_2x2(48, make_stone_16(True,  False), [WOOD_BLK]*16)

    # 52..63: White Stone 16x16 (0=Mid, 1=Top, 2=Bot) — strictly 2 colors per scanline!
    wht16_cols = [WOOD_BLK] + [WOOD_WHT]*11 + [WOOD_SHD, WOOD_SHD] + [WOOD_BLK, WOOD_BLK]
    set_2x2(52, make_stone_16(True,  True),  wht16_cols)
    set_2x2(56, make_stone_16(False, True),  wht16_cols)
    set_2x2(60, make_stone_16(True,  False), wht16_cols)

    # 64..99: Black Territory 16x16 (all 9 edge/corner shapes preserved + crisp 5x5 black square!)
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_16(up, dn, lf, rt, False)
        for r in range(5, 10):
            for c in range(5, 10):
                g[r][c] = '#'
        set_2x2(64 + si * 4, ["".join(row) for row in g], [WOOD_BLK]*16)

    # 100..135: White Territory 16x16 (all 9 edge/corner shapes preserved + white square!)
    # Rows 5..6 & 8..9 are pure White (0xFA) with NO black vertical line on those rows,
    # while Row 7 strictly keeps the full black horizontal edge line (0x1A) uninterrupted!
    wterr16_cols = [WOOD_BLK]*5 + [WOOD_WHT, WOOD_WHT] + [WOOD_BLK] + [WOOD_WHT, WOOD_WHT] + [WOOD_BLK]*6
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_16(up, dn, lf, rt, False)
        for r in (5, 6, 8, 9):
            for c in range(16):
                g[r][c] = '.'  # clear black vertical stub on white-marker scanlines
            for c in range(5, 10):
                g[r][c] = '#'
        set_2x2(100 + si * 4, ["".join(row) for row in g], wterr16_cols)

    # =========================================================================
    # PART B: 8x8 (1x1 tile) for 9x9 board
    # =========================================================================
    def make_grid_8(up, dn, lf, rt, hoshi=False):
        g = [['.' for _ in range(8)] for _ in range(8)]
        if up:
            for r in range(0, 4): g[r][3] = '#'
        if dn:
            for r in range(3, 8): g[r][3] = '#'
        if lf:
            for c in range(0, 4): g[3][c] = '#'
        if rt:
            for c in range(3, 8): g[3][c] = '#'
        g[3][3] = '#'
        if hoshi:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    g[3+dr][3+dc] = '#'
        return g

    # 136..145: Empty 8x8 intersections (9 shapes + Hoshi)
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_8(up, dn, lf, rt, False)
        set_t(136 + si, ["".join(row) for row in g], WOOD_BLK)
    g8h = make_grid_8(True, True, True, True, True)
    set_t(145, ["".join(row) for row in g8h], WOOD_BLK)

    # 8x8 Stone body (crisp 6x6/7x7 circle with clean bottom line only when not bottom edge!)
    def make_stone_8(dn_stub):
        rows = [
            "..###...",
            ".#####..",
            "#######.",
            "#######.",
            "#######.",
            ".#####..",
            "..###...",
            "...#...." if dn_stub else "........",
        ]
        return rows

    # 146..148: Black Stone 8x8 (Mid, Top, Bot)
    set_t(146, make_stone_8(True),  WOOD_BLK)
    set_t(147, make_stone_8(True),  WOOD_BLK)
    set_t(148, make_stone_8(False), WOOD_BLK)

    # 149..151: White Stone 8x8 (Mid, Top, Bot)
    w8_cols = [WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_WHT, WOOD_SHD, WOOD_SHD, WOOD_BLK]
    set_t(149, make_stone_8(True),  w8_cols)
    set_t(150, make_stone_8(True),  w8_cols)
    set_t(151, make_stone_8(False), w8_cols)

    # 152..160: Black Territory 8x8 (all 9 shapes preserved + 3x3 black center!)
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_8(up, dn, lf, rt, False)
        for r in (2, 3, 4):
            for c in (2, 3, 4):
                g[r][c] = '#'
        set_t(152 + si, ["".join(row) for row in g], WOOD_BLK)

    # 161..169: White Territory 8x8 (all 9 shapes preserved; row 3 keeps black horizontal line, rows 2 & 4 show crisp white bar!)
    wt8_cols = [WOOD_BLK, WOOD_BLK, WOOD_WHT, WOOD_BLK, WOOD_WHT, WOOD_BLK, WOOD_BLK, WOOD_BLK]
    for si, (up, dn, lf, rt) in enumerate(SHAPES_9):
        g = make_grid_8(up, dn, lf, rt, False)
        for r in (2, 4):
            for c in range(8):
                g[r][c] = '.'
            for c in (2, 3, 4):
                g[r][c] = '#'
        set_t(161 + si, ["".join(row) for row in g], wt8_cols)

    # --- Column Labels 'A'..'I' (tiles 170..178) ---
    COLS_AI = [
        ["........","..###...",".#...#..",".#####..",".#...#..",".#...#..","........","........"], # A
        ["........",".####...",".#...#..",".####...",".#...#..",".####...","........","........"], # B
        ["........","..###...",".#...#..",".#......",".#...#..","..###...","........","........"], # C
        ["........",".####...",".#...#..",".#...#..",".#...#..",".####...","........","........"], # D
        ["........",".#####..",".#......",".####...",".#......",".#####..","........","........"], # E
        ["........",".#####..",".#......",".####...",".#......",".#......","........","........"], # F
        ["........","..###...",".#......",".#..##..",".#...#..","..####..","........","........"], # G
        ["........",".#...#..",".#...#..",".#####..",".#...#..",".#...#..","........","........"], # H
        ["........","..###...","...#....","...#....","...#....","..###...","........","........"], # I
    ]
    for i, art in enumerate(COLS_AI):
        set_t(170 + i, art, 0xE1)

    # --- Backdrop, Borders & Side Panel Emblems (tiles 180..191) ---
    set_t(180, ["........","........","........","........","........","........","........",".......#"], 0x41) # Dark backdrop
    set_t(181, ["..##....","..##....","..##....","..##....","..##....","..##....","..##....","..##...."], 0x61) # Wood vertical frame
    set_t(182, ["........","........","........","########","........","........","........","........"], 0x41) # Divider
    set_t(183, ["........","...##...","..####..",".######.","..####..","...##...","........","........"], 0xB1) # Turn Star

    BLK_EMB = [
        "................","....########....","..###......###..",".##..........##.",
        ".#............#.","#..............#","#..............#","#..............#",
        "#..............#","#..............#","#..............#",".#............#.",
        ".##..........##.","..###......###..","....########....","................",
    ]
    WHT_EMB = [
        "................","....########....","..############..",".##############.",
        ".##############.","################","################","################",
        "################","################","################",".##############.",
        ".##############.","..############..","....########....","................",
    ]
    set_2x2(184, BLK_EMB, [0x71]*16)            # 184..187: Black Emblem
    set_2x2(188, WHT_EMB, [0xF1]*12 + [0xE1]*4) # 188..191: White Emblem

    # --- Hardware Sprites (8x8): 16x16 Cursor (0..3), 8x8 Cursor (4), Last-Move Dot (5), Ko 'X' (6) ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    set_spr(0, ["#####...","#####...","##......","##......","##......","........","........","........"])
    set_spr(1, ["...#####","...#####","......##","......##","......##","........","........","........"])
    set_spr(2, ["........","........","........","##......","##......","##......","#####...","#####..."])
    set_spr(3, ["........","........","........","......##","......##","......##","...#####","...#####"])
    set_spr(4, ["##....##","#......#","........","........","........","........","#......#","##....##"])
    set_spr(5, ["........","........","..###...","..#.#...","..###...","........","........","........"])
    set_spr(6, ["##....##",".##..##.","..####..","...##...","...##...","..####..",".##..##.","##....##"])

    with open(os.path.join(OUT_DIR, "go_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "go_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "go_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Go 8x8 Rev 2 assets (192 edge-perfect tiles + 7 sprites) in build/go_assets/")

if __name__ == "__main__":
    build_go_assets()
