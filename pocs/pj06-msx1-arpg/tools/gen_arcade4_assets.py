#!/usr/bin/env python3
"""
PJ06 CLASSIC ARCADE 4-PACK — MSX1 SCREEN 2 Asset Generator
Generates zero-clash tiles & sprites in build/arcade4_assets/ for:
  1) PONG           (pong_pgt/pct/sgt.bin)
  2) BREAKOUT       (brk_pgt/pct/sgt.bin)
  3) SPACE INVADERS (inv_pgt/pct/sgt.bin)
  4) PAC-MAN        (pac_pgt/pct/sgt.bin + pac_maze.bin, 100% BFS verified)
Every 8x8 tile is strictly verified against TMS9918A's 2-color-per-scanline rule.
"""
import os
import sys
from collections import deque

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "arcade4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile


def verify_8x8(rows, cmap, label):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows), f"{label} bad size"
    for ly, row in enumerate(rows):
        cols = {cmap[ch] for ch in row}
        if len(cols) > 2:
            raise ValueError(f"TMS9918A COLOR CLASH in {label} ly={ly}: {cols} row={row}")


def make_8x8_spr(rows):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    out = bytearray(8)
    for y in range(8):
        b = 0
        for x in range(8):
            if rows[y][x] != ".":
                b |= 1 << (7 - x)
        out[y] = b
    return bytes(out)


def make_16x16_spr(rows):
    """Packs 16x16 grid into MSX1 32B 16x16 sprite order (TL, BL, TR, BR)."""
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    out = bytearray()
    for qx in (0, 8):
        for qy in (0, 8):
            for y in range(qy, qy + 8):
                b = 0
                for x in range(qx, qx + 8):
                    if rows[y][x] != ".":
                        b |= 1 << (7 - (x - qx))
                out.append(b)
    assert len(out) == 32
    return bytes(out)


# Crisp 8x8 arcade bitmap font (digits 0-9, A-Z, punctuation) for tile-based HUDs!
FONT_8X8 = {
    " ": ["........"]*8,
    "0": [".######.","##...###","##..####","##.##.##","####..##","###...##",".######.","........"],
    "1": ["...##...","..###...","...##...","...##...","...##...","...##...",".######.","........"],
    "2": [".######.","##....##","......##","..#####.",".##.....","##......","########","........"],
    "3": [".######.","##....##","......##","..#####.","......##","##....##",".######.","........"],
    "4": ["....###.","...####.","..##.##.",".##..##.","########",".....##.",".....##.","........"],
    "5": ["########","##......","#######.","......##","......##","##....##",".######.","........"],
    "6": ["..#####.",".##.....","#######.","##....##","##....##","##....##",".######.","........"],
    "7": ["########","##...##.","....##..","...##...","..##....","..##....","..##....","........"],
    "8": [".######.","##....##","##....##",".######.","##....##","##....##",".######.","........"],
    "9": [".######.","##....##","##....##",".#######","......##",".....##.",".#####..","........"],
    "A": ["..####..",".##..##.","##....##","########","##....##","##....##","##....##","........"],
    "B": ["#######.","##....##","##....##","#######.","##....##","##....##","#######.","........"],
    "C": [".######.","##....##","##......","##......","##......","##....##",".######.","........"],
    "D": ["######..","##...##.","##....##","##....##","##....##","##...##.","######..","........"],
    "E": ["########","##......","##......","######..","##......","##......","########","........"],
    "F": ["########","##......","##......","######..","##......","##......","##......","........"],
    "G": [".######.","##....##","##......","##..####","##....##","##....##",".######.","........"],
    "H": ["##....##","##....##","##....##","########","##....##","##....##","##....##","........"],
    "I": [".######.","...##...","...##...","...##...","...##...","...##...",".######.","........"],
    "J": ["..######",".....##.",".....##.",".....##.","##...##.","##...##.",".#####..","........"],
    "K": ["##...##.","##..##..","##.##...","####....","##.##...","##..##..","##...##.","........"],
    "L": ["##......","##......","##......","##......","##......","##......","########","........"],
    "M": ["##....##","###..###","########","##.##.##","##....##","##....##","##....##","........"],
    "N": ["##....##","###...##","####..##","##.##.##","##..####","##...###","##....##","........"],
    "O": [".######.","##....##","##....##","##....##","##....##","##....##",".######.","........"],
    "P": ["#######.","##....##","##....##","#######.","##......","##......","##......","........"],
    "Q": [".######.","##....##","##....##","##....##","##.##.##","##..###.",".#####.#","........"],
    "R": ["#######.","##....##","##....##","#######.","##.##...","##..##..","##...##.","........"],
    "S": [".######.","##....##","##......",".######.","......##","##....##",".######.","........"],
    "T": ["########","...##...","...##...","...##...","...##...","...##...","...##...","........"],
    "U": ["##....##","##....##","##....##","##....##","##....##","##....##",".######.","........"],
    "V": ["##....##","##....##","##....##","##....##",".##..##.","..####..","...##...","........"],
    "W": ["##....##","##....##","##....##","##.##.##","########","###..###","##....##","........"],
    "X": ["##....##",".##..##.","..####..","...##...","..####..",".##..##.","##....##","........"],
    "Y": ["##....##",".##..##.","..####..","...##...","...##...","...##...","...##...","........"],
    "Z": ["########",".....##.","....##..","...##...","..##....",".##.....","########","........"],
    "-": ["........","........","........",".######.","........","........","........","........"],
    ":": ["........","...##...","...##...","........","...##...","...##...","........","........"],
    "!": ["...##...","...##...","...##...","...##...","...##...","........","...##...","........"],
    "/": ["......##",".....##.","....##..","...##...","..##....",".##.....","##......","........"],
    ".": ["........","........","........","........","........","...##...","...##...","........"],
    "<": ["....##..","...##...","..##....",".##.....","..##....","...##...","....##..","........"],
    ">": ["..##....","...##...","....##..",".....##.","....##..","...##...","..##....","........"],
    "[": ["..####..","..##....","..##....","..##....","..##....","..##....","..####..","........"],
    "]": ["..####..","....##..","....##..","....##..","....##..","....##..","..####..","........"],
}


def stamp_ascii_font(pgt, pct, fg_col=15, bg_col=1):
    """Stamps ASCII 32..95 directly into tiles 32..95 so strings map 1-to-1 to PNT tile IDs!"""
    for code in range(32, 96):
        ch = chr(code)
        rows = FONT_8X8.get(ch, FONT_8X8[" "])
        cmap = {".": bg_col, "#": fg_col}
        put_tile(pgt, pct, code, rows, cmap, bg_col)


# ============================================================================
# 1) PONG ASSETS (Crisp Monochrome CRT + Giant 16x24 Retro Score Digits!)
# ============================================================================
def build_pong_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    # 0: VOID
    put_tile(pgt, pct, 0, ["........"]*8, {".": 1}, 1)
    # ASCII 32..95 in Soft Gray ($0E) for crisp minimal HUD & Title
    stamp_ascii_font(pgt, pct, fg_col=14, bg_col=1)
    # Special Tiles 1..15:
    # 1: Top/Bottom Court Wall (Crisp White $0F solid 4px bar)
    put_tile(pgt, pct, 1, ["########","########","########","########","........","........","........","........"], {".": 1, "#": 15}, 1)
    put_tile(pgt, pct, 2, ["........","........","........","........","########","########","########","########"], {".": 1, "#": 15}, 1)
    # 3: Center Dashed Net (Soft Gray $0E vertical dashed 2px line)
    put_tile(pgt, pct, 3, ["...##...","...##...","...##...","...##...","........","........","........","........"], {".": 1, "#": 14}, 1)
    # 4: Giant Scoreboard Solid White Block (for classic Atari/Pong oversized 3x5 tile digits!)
    put_tile(pgt, pct, 4, ["########"]*8, {".": 1, "#": 15}, 1)
    # 5: Giant Scoreboard Amber Highlight Block (match point / winner!)
    put_tile(pgt, pct, 5, ["########"]*8, {".": 1, "#": 11}, 1)
    # 6: White ASCII highlight digits/letters? Use tiles 96..127 for White text!
    for code in range(32, 96):
        ch = chr(code)
        rows = FONT_8X8.get(ch, FONT_8X8[" "])
        if 32 + 96 <= 255:
            put_tile(pgt, pct, code + 96, rows, {".": 1, "#": 15}, 1)
        if code <= 95 and code + 160 <= 255:
            put_tile(pgt, pct, code + 160, rows, {".": 1, "#": 11}, 1)  # Amber highlight!

    # Sprites (16x16 mode $E2: 32B each):
    # 0: Paddle half (6px wide x 16px tall crisp solid rectangle — stacked x2 = 6x32px classic paddle!)
    sp_pad = ["..######........"] * 16
    # 1: Crisp 6x6 classic square Pong ball
    sp_ball = ["................"]*5 + [".....######....."]*6 + ["................"]*5
    sgt = make_16x16_spr(sp_pad) + make_16x16_spr(sp_ball)

    with open(os.path.join(OUT_DIR, "pong_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "pong_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "pong_sgt.bin"), "wb") as f: f.write(sgt)


# ============================================================================
# 2) BREAKOUT ASSETS (Framed Court + 6 Classic Arcade Brick Rows + Steel Brick)
# ============================================================================
def build_breakout_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"]*8, {".": 1}, 1)
    stamp_ascii_font(pgt, pct, fg_col=15, bg_col=1)
    # Gray ASCII at +96 (tiles 128..191)
    for code in range(32, 96):
        put_tile(pgt, pct, code + 96, FONT_8X8.get(chr(code), FONT_8X8[" "]), {".": 1, "#": 14}, 1)

    # Frame Walls (tiles 1..5, Soft Gray $0E architectural border)
    put_tile(pgt, pct, 1, ["........","########","########","########","########","........","........","........"], {".": 1, "#": 14}, 1)  # Top
    put_tile(pgt, pct, 2, ["..####.."]*8, {".": 1, "#": 14}, 1)  # Side
    put_tile(pgt, pct, 3, ["........","..######","..######","..######","..######","..####..","..####..","..####.."], {".": 1, "#": 14}, 1)  # TL
    put_tile(pgt, pct, 4, ["........","######..","######..","######..","######..","..####..","..####..","..####.."], {".": 1, "#": 14}, 1)  # TR

    # 16x8 Bricks (each brick = 2 tiles: Left half & Right half, tiles 8..23!)
    # 7 Brick types: 0=Red($08/$06), 1=Orange($09/$08), 2=Yellow($0B/$0A), 3=Emerald($03/$02),
    #                4=Cyan($07/$05), 5=White($0F/$0E), 6=Steel 2-hit($0E/$0F), 7=Cracked Steel($0E)
    brick_colors = [
        (8, 6),   # 0: Red (70pt)
        (9, 8),   # 1: Light Red/Orange (50pt)
        (11, 10), # 2: Amber/Yellow (40pt)
        (3, 2),   # 3: Emerald (30pt)
        (7, 5),   # 4: Cyan/Blue (20pt)
        (15, 14), # 5: White/Gray (10pt)
        (14, 15), # 6: Steel 2-hit (silver glint)
        (14, 14), # 7: Cracked Steel (1 hit left)
    ]
    for bi, (c_hi, c_lo) in enumerate(brick_colors):
        if bi == 7:
            # Cracked steel brick
            bl = ["........",".#######",".#.#..##",".##.#.##",".#.##.##",".##.#.##",".#######","........"]
            br = ["........","#######.","##..#.#.","##.#.##.","##.##.#.","##.#.##.","#######.","........"]
        else:
            bl = ["........",".HHHHHHH",".HHHHHHH",".HHHHHHH",".LLLLLLL",".LLLLLLL",".LLLLLLL","........"]
            br = ["........","HHHHHHH.","HHHHHHH.","HHHHHHH.","LLLLLLL.","LLLLLLL.","LLLLLLL.","........"]
        cmap = {".": 1, "H": c_hi, "L": c_lo, "#": c_hi}
        verify_8x8(bl, cmap, f"BRK_{bi}L")
        verify_8x8(br, cmap, f"BRK_{bi}R")
        put_tile(pgt, pct, 8 + bi * 2, bl, cmap, 1)
        put_tile(pgt, pct, 8 + bi * 2 + 1, br, cmap, 1)

    # Sprites (16x16 mode $E2):
    # 0: Paddle Left (16x6 rounded capsule end)
    sp_pl = [
        "..##############",
        ".###############",
        "################",
        "################",
        ".###############",
        "..##############",
    ] + ["................"] * 10
    # 1: Paddle Right (16x6 rounded capsule end)
    sp_pr = [r[::-1] for r in sp_pl]
    # 2: Paddle Center highlight bumper (Amber accent!)
    sp_pc = [
        "....########....",
        "...##########...",
        "...##########...",
        "...##########...",
        "...##########...",
        "....########....",
    ] + ["................"] * 10
    # 3: Ball (5x5 crisp glowing circle at top-left (0..4, 0..4))
    sp_bl = [
        ".###............",
        "#####...........",
        "#####...........",
        "#####...........",
        ".###............",
    ] + ["................"] * 11

    sgt = make_16x16_spr(sp_pl) + make_16x16_spr(sp_pr) + make_16x16_spr(sp_pc) + make_16x16_spr(sp_bl)
    with open(os.path.join(OUT_DIR, "brk_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "brk_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "brk_sgt.bin"), "wb") as f: f.write(sgt)


# ============================================================================
# 3) SPACE INVADERS ASSETS (3 Classic Alien Types x 2 Frames + Erodable Bunkers + UFO)
# ============================================================================
def build_invaders_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"]*8, {".": 1}, 1)
    stamp_ascii_font(pgt, pct, fg_col=15, bg_col=1)
    for code in range(32, 96):
        put_tile(pgt, pct, code + 96, FONT_8X8.get(chr(code), FONT_8X8[" "]), {".": 1, "#": 14}, 1)

    # Classic 16x8 Alien Invaders (2 tiles each: Left + Right) x 2 Animation Frames!
    # Tiles 8..11: Squid (30pts, Amber $0B) F0(8,9) & F1(10,11)
    squid_f0 = [
        "......####......",
        "....########....",
        "...##########...",
        "..###..##..###..",
        "..############..",
        ".....##..##.....",
        "....##.##.##....",
        "..##........##..",
    ]
    squid_f1 = [
        "......####......",
        "....########....",
        "...##########...",
        "..###..##..###..",
        "..############..",
        "....##....##....",
        "...##..##..##...",
        "....##....##....",
    ]
    # Tiles 12..15: Crab (20pts, Crisp White $0F) F0(12,13) & F1(14,15)
    crab_f0 = [
        "...#........#...",
        "....#......#....",
        "...##########...",
        "..###..##..###..",
        ".##############.",
        ".#.##########.#.",
        ".#.#........#.#.",
        "....###..###....",
    ]
    crab_f1 = [
        "...#........#...",
        ".#..#......#..#.",
        ".#.##########.#.",
        ".####..##..####.",
        ".##############.",
        "..############..",
        "...#........#...",
        "..#..........#..",
    ]
    # Tiles 16..19: Octopus (10pts, Soft Gray $0E) F0(16,17) & F1(18,19)
    octo_f0 = [
        "....########....",
        "..############..",
        ".##############.",
        ".####..##..####.",
        ".##############.",
        "...###....###...",
        "..##..####..##..",
        ".##..........##.",
    ]
    octo_f1 = [
        "....########....",
        "..############..",
        ".##############.",
        ".####..##..####.",
        ".##############.",
        "....##....##....",
        "...##..##..##...",
        "....##....##....",
    ]
    # Tiles 20..21: Invader Explosion Burst (Red/Amber $08/$0B)
    boom = [
        ".#....#..#....#.",
        "...#..#..#..#...",
        "....#......#....",
        ".##..........##.",
        "....#......#....",
        "...#..#..#..#...",
        ".#....#..#....#.",
        "................",
    ]

    def put_16x8(tid, art16, col):
        left = [r[:8] for r in art16]
        right = [r[8:] for r in art16]
        cmap = {".": 1, "#": col}
        put_tile(pgt, pct, tid, left, cmap, 1)
        put_tile(pgt, pct, tid + 1, right, cmap, 1)

    # Authentic Taito Color Space Invaders palette (5 distinct row bands!):
    #   Row 0 Squid   (tiles 8..11):   Magenta ($0D)
    #   Row 1 Crab A  (tiles 12..15):  Cyan    ($07)
    #   Row 2 Crab B  (tiles 192..195):Yellow  ($0B)
    #   Row 3 Octo A  (tiles 16..19):  White   ($0F)
    #   Row 4 Octo B  (tiles 196..199):Emerald ($03)
    put_16x8(8,   squid_f0, 13)
    put_16x8(10,  squid_f1, 13)
    put_16x8(12,  crab_f0,   7)
    put_16x8(14,  crab_f1,   7)
    put_16x8(192, crab_f0,  11)
    put_16x8(194, crab_f1,  11)
    put_16x8(16,  octo_f0,  15)
    put_16x8(18,  octo_f1,  15)
    put_16x8(196, octo_f0,   3)
    put_16x8(198, octo_f1,   3)
    put_16x8(20,  boom,      8)
    # Vertical Portrait Cabinet Bezel hairlines (29=Left bezel col 5, 30=Right bezel col 26)
    put_tile(pgt, pct, 29, [".......#"]*8, {".": 1, "#": 14}, 1)
    put_tile(pgt, pct, 30, ["#......."]*8, {".": 1, "#": 14}, 1)

    # Destructible Emerald Bunkers ($03): 3 progressive HP states (tiles 22=Full, 23=Chipped, 24=Cracked)
    put_tile(pgt, pct, 22, ["########"]*8, {".": 1, "#": 3}, 1)
    put_tile(pgt, pct, 23, ["###.####","##..####","########","#####.##","#####..#","########","###.####","###.####"], {".": 1, "#": 3}, 1)
    put_tile(pgt, pct, 24, [".#...##.","....###.",".#..#...","..#...#.","#....##.","..#..#..",".##....#","...#...."], {".": 1, "#": 2}, 1)
    # Beveled top corners of bunker (25=TL, 26=TR)
    put_tile(pgt, pct, 25, ["....####","...#####","..######",".#######","########","########","########","########"], {".": 1, "#": 3}, 1)
    put_tile(pgt, pct, 26, ["####....","#####...","######..","#######.","########","########","########","########"], {".": 1, "#": 3}, 1)
    # 27: Ground Line (Emerald $03 crisp 2px line)
    put_tile(pgt, pct, 27, ["########","########","........","........","........","........","........","........"], {".": 1, "#": 3}, 1)
    # 28: Mini Cannon Icon (for Lives HUD)
    put_tile(pgt, pct, 28, ["...##...","..####..","########","########","########","........","........","........"], {".": 1, "#": 3}, 1)

    # Sprites (16x16 mode $E2):
    # 0: Player Laser Cannon (16x10 classic turret)
    sp_gun = [
        ".......##.......",
        "......####......",
        "......####......",
        "..############..",
        ".##############.",
        "################",
        "################",
        "################",
        "################",
        "................",
    ] + ["................"] * 6
    # 1: Player Laser Shot (2x8 crisp bolt)
    sp_shot = ["..##............"]*8 + ["................"]*8
    # 2: Enemy Zigzag Bomb A
    sp_b1 = [
        ".##.............",
        "..##............",
        "...##...........",
        "..##............",
        ".##.............",
        "..##............",
        "...##...........",
        "..##............",
    ] + ["................"]*8
    # 3: Enemy Zigzag Bomb B
    sp_b2 = [
        "...##...........",
        "..##............",
        ".##.............",
        "..##............",
        "...##...........",
        "..##............",
        ".##.............",
        "..##............",
    ] + ["................"]*8
    # 4: Red Mystery UFO Saucer (16x8)
    sp_ufo = [
        ".....######.....",
        "...##########...",
        "..############..",
        ".##.##.##.##.##.",
        "################",
        "..###..##..###..",
        "...#........#...",
        "................",
    ] + ["................"]*8

    sgt = make_16x16_spr(sp_gun) + make_16x16_spr(sp_shot) + make_16x16_spr(sp_b1) + make_16x16_spr(sp_b2) + make_16x16_spr(sp_ufo)
    with open(os.path.join(OUT_DIR, "inv_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "inv_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "inv_sgt.bin"), "wb") as f: f.write(sgt)


# ============================================================================
# 4) PAC-MAN ASSETS (21x21 Classic Maze + Rounded Neon Blue Walls + 4 Ghosts)
# ============================================================================
# Maze Legend (21 cols x 21 rows, classic symmetrical arcade layout with warp tunnel at y=10!):
#   '#' = Wall, '.' = Edible Dot, 'O' = Power Pellet, ' ' = Empty/Tunnel, '-' = Ghost House Gate, 'G' = Ghost Pen
PAC_MAZE = (
    "#####################",  # y=0
    "#O........#........O#",  # y=1  (Top Power Pellets!)
    "#.###.###.#.###.###.#",  # y=2
    "#...................#",  # y=3
    "#.###.#.#####.#.###.#",  # y=4
    "#.....#...#...#.....#",  # y=5
    "#####.###.#.###.#####",  # y=6
    "    #.#.......#.#    ",  # y=7
    "#####.#.##-##.#.#####",  # y=8  (Ghost House Gate at x=10,y=8!)
    "     ...#GGG#...     ",  # y=9  (Warp Tunnel at y=9, x=0..20!)
    "#####.#.#####.#.#####",  # y=10
    "    #.#.......#.#    ",  # y=11 (Bonus Cherry spawns at 10,11!)
    "#####.#.#####.#.#####",  # y=12
    "#.........#.........#",  # y=13
    "#.###.###.#.###.###.#",  # y=14
    "#O..#..... .....#..O#",  # y=15 (Pac-Man starts at 10,15! Bottom Power Pellets!)
    "###.#.#.#####.#.#.###",  # y=16
    "#.....#...#...#.....#",  # y=17
    "#.#######.#.#######.#",  # y=18
    "#...................#",  # y=19
    "#####################",  # y=20
)


def verify_and_pack_pac_maze():
    assert len(PAC_MAZE) == 21 and all(len(r) == 21 for r in PAC_MAZE)
    # BFS from Pac-Man start (10, 15) verifying EVERY dot & power pellet is reachable!
    start = (10, 15)
    assert PAC_MAZE[15][10] == " "
    q = deque([start])
    seen = {start}
    while q:
        x, y = q.popleft()
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nx, ny = (x + dx) % 21, y + dy
            if 0 <= ny < 21 and (nx, ny) not in seen and PAC_MAZE[ny][nx] not in ("#", "-", "G"):
                seen.add((nx, ny))
                q.append((nx, ny))
    dots = 0
    for y in range(21):
        for x in range(21):
            ch = PAC_MAZE[y][x]
            if ch in (".", "O"):
                assert (x, y) in seen, f"Unreachable dot at ({x},{y})!"
                dots += 1
    # Pack 21x21 maze (441B):
    #   0=EMPTY, 2=DOT, 3=POWER, 4=GATE, 5=GHOST_PEN
    #   16..31 = Auto-connected 16-mask THIN Wall tiles (bit0=N, bit1=E, bit2=S, bit3=W)
    cmap = {" ": 0, ".": 2, "O": 3, "-": 4, "G": 5}
    out = bytearray()
    for y in range(21):
        for x in range(21):
            ch = PAC_MAZE[y][x]
            if ch == "#":
                mask = 0
                if y > 0  and PAC_MAZE[y - 1][x] == "#": mask |= 1  # N
                if x < 20 and PAC_MAZE[y][x + 1] == "#": mask |= 2  # E
                if y < 20 and PAC_MAZE[y + 1][x] == "#": mask |= 4  # S
                if x > 0  and PAC_MAZE[y][x - 1] == "#": mask |= 8  # W
                out.append(16 + mask)
            else:
                out.append(cmap[ch])
    with open(os.path.join(OUT_DIR, "pac_maze.bin"), "wb") as f:
        f.write(out)
    print(f"BFS Verified PAC-MAN 21x21 maze: {dots} edible dots/pellets (100% reachable)!")
    return dots


def build_pacman_assets():
    verify_and_pack_pac_maze()
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"]*8, {".": 1}, 1)
    stamp_ascii_font(pgt, pct, fg_col=15, bg_col=1)
    for code in range(32, 96):
        put_tile(pgt, pct, code + 96, FONT_8X8.get(chr(code), FONT_8X8[" "]), {".": 1, "#": 14}, 1)

    # Tiles 1..16: Auto-connected Neon Blue ($05) Maze Walls (indexed by 4-bit neighbor mask N/E/S/W? Even cleaner:
    # Crisp 8x8 hollowed neon-blue arcade wall block + 2px inner dark core so ALL maze corridors look super clean!)
    # Tiles 16..31: 16-neighbor Auto-Connected THIN 2px Neon-Blue ($05) Walls (centered at px 3..4)!
    # Leaving 3px pure black air on every corridor edge -> 3 + 8 + 3 = 14px WIDE CLEAR CORRIDORS
    # so 12x12 Pac-Man & Ghosts glide cleanly INSIDE corridors with ZERO wall overlap (Druaga/Namco ratio)!
    for mask in range(16):
        g = [["."] * 8 for _ in range(8)]
        has_n = bool(mask & 1)
        has_e = bool(mask & 2)
        has_s = bool(mask & 4)
        has_w = bool(mask & 8)
        # Center 2x2 hub (x=3..4, y=3..4)
        for yy in (3, 4):
            for xx in (3, 4):
                g[yy][xx] = "#"
        if has_n:
            for yy in range(0, 4):
                g[yy][3] = "#"; g[yy][4] = "#"
        if has_s:
            for yy in range(4, 8):
                g[yy][3] = "#"; g[yy][4] = "#"
        if has_w:
            for xx in range(0, 4):
                g[3][xx] = "#"; g[4][xx] = "#"
        if has_e:
            for xx in range(4, 8):
                g[3][xx] = "#"; g[4][xx] = "#"
        # Slight corner rounding for crisp classic Namco neon-tube feel!
        if has_n and has_e and not has_s and not has_w:
            g[4][3] = "."
        elif has_n and has_w and not has_s and not has_e:
            g[4][4] = "."
        elif has_s and has_e and not has_n and not has_w:
            g[3][3] = "."
        elif has_s and has_w and not has_n and not has_e:
            g[3][4] = "."
        rows_str = ["".join(r) for r in g]
        put_tile(pgt, pct, 16 + mask, rows_str, {".": 1, "#": 5}, 1)
    # Tile 2: Edible Dot (Warm Amber/Peach $0B 2x2 center pellet)
    put_tile(pgt, pct, 2, ["........","........","........","...##...","...##...","........","........","........"], {".": 1, "#": 11}, 1)
    # Tile 3: Power Pellet (Bright White/Amber $0F 6x6 glowing orb!)
    put_tile(pgt, pct, 3, ["........","..####..",".######.",".######.",".######.",".######.","..####..","........"], {".": 1, "#": 15}, 1)
    # Tile 4: Ghost House Pink Gate ($0D Magenta horizontal bar)
    put_tile(pgt, pct, 4, ["........","........","........","########","########","........","........","........"], {".": 1, "#": 13}, 1)
    # Tile 5: Bonus Cherry (Red $08 cherries + Emerald $03 stem — 0 color clash!)
    put_tile(pgt, pct, 5, [
        "....GG..",
        "...G..G.",
        "..G....G",
        ".RR..RR.",
        "RRRRRRRR",
        "RRRRRRRR",
        ".RR..RR.",
        "........",
    ], {".": 1, "G": 3, "R": 8}, 1)
    # Tile 6: Mini Pac-Man Life Icon (Yellow $0B)
    put_tile(pgt, pct, 6, ["..####..",".######.","#####...","####....","#####...",".######.","..####..","........"], {".": 1, "#": 11}, 1)

    # Sprites (16x16 mode $E2, 12x12 crisp arcade characters centered at (2..13, 2..13) inside 16x16!):
    # 0: Pac-Man Closed Circle
    pac_c = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
        "................",
    ]
    # 1: Pac-Man Right Open
    pac_r = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..###########...",
        "..#########.....",
        "..#######.......",
        "..#####.........",
        "..#######.......",
        "..#########.....",
        "..###########...",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
        "................",
    ]
    # 2: Pac-Man Left Open
    pac_l = [r[::-1] for r in pac_r]
    # 3: Pac-Man Up Open (90 deg rotation of Right)
    pac_u = ["".join(pac_r[x][15 - y] for x in range(16)) for y in range(16)]
    # 4: Pac-Man Down Open
    pac_d = pac_u[::-1]
    # 5: Ghost Body Frame 0 (classic scalloped skirt + hollow eye sockets!)
    gh0 = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "..##..####..##..",
        "..#.##.##.##.#..",
        "..##..####..##..",
        "..############..",
        "..############..",
        "..############..",
        "..############..",
        "..###..##..###..",
        "..##...##...##..",
        "................",
        "................",
    ]
    # 6: Ghost Body Frame 1 (alternate skirt wiggle!)
    gh1 = gh0[:12] + [
        "..##..####..##..",
        "...##..##..##...",
        "................",
        "................",
    ]
    # 7: Frightened Ghost (scared zigzag mouth + dot eyes!)
    gh_sc = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "..############..",
        "..###..##..###..",
        "..############..",
        "..############..",
        "..#.##.##.##.#..",
        "..##..####..##..",
        "..############..",
        "..###..##..###..",
        "..##...##...##..",
        "................",
        "................",
    ]
    # 8: Eaten Ghost Eyes Only!
    gh_ey = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "...##......##...",
        "..####....####..",
        "...##......##...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]

    sgt = bytearray()
    for sp in [pac_c, pac_r, pac_l, pac_u, pac_d, gh0, gh1, gh_sc, gh_ey]:
        sgt.extend(make_16x16_spr(sp))
    with open(os.path.join(OUT_DIR, "pac_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "pac_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "pac_sgt.bin"), "wb") as f: f.write(sgt)


def main():
    build_pong_assets()
    build_breakout_assets()
    build_invaders_assets()
    build_pacman_assets()
    print("Built ALL 4 Classic Arcade asset packs in build/arcade4_assets/ — 0 color clashes!")


if __name__ == "__main__":
    main()
