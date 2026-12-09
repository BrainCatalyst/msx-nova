#!/usr/bin/env python3
"""Generate MSX1 TMS9918A SCREEN 2 pattern, color, and 16x16 sprite tables for RUNUP.
Includes 4-phase (2px vertical step) pre-shifted tiles for silky-smooth 60 FPS scrolling!
"""

import os

# TMS9918A Palette indices
C_TRANS   = 0x0
C_BLACK   = 0x1
C_MGREEN  = 0x2
C_LGREEN  = 0x3
C_DBLUE   = 0x4
C_LBLUE   = 0x5
C_DRED    = 0x6
C_CYAN    = 0x7
C_MRED    = 0x8
C_LRED    = 0x9
C_DYEL    = 0xA
C_LYEL    = 0xB
C_DGREEN  = 0xC
C_MAG     = 0xD
C_GRAY    = 0xE
C_WHITE   = 0xF


def col(fg, bg):
    return ((fg & 0xF) << 4) | (bg & 0xF)


def rows_to_bytes(rows):
    """Convert 8 strings of 8 chars ('.' or ' '=0, anything else=1) to 8 bytes."""
    out = []
    for r in rows:
        b = 0
        for i, ch in enumerate(r[:8]):
            if ch not in ('.', ' '):
                b |= (1 << (7 - i))
        out.append(b)
    return out


def sprite16_to_bytes(rows16):
    """Convert 16 strings of 16 chars into MSX 16x16 sprite 32-byte layout (TL, BL, TR, BR)."""
    tl, bl, tr, br = [], [], [], []
    for y in range(16):
        row = rows16[y]
        left_b = 0
        right_b = 0
        for x in range(8):
            if row[x] not in ('.', ' '):
                left_b |= (1 << (7 - x))
            if row[x + 8] not in ('.', ' '):
                right_b |= (1 << (7 - x))
        if y < 8:
            tl.append(left_b)
            tr.append(right_b)
        else:
            bl.append(left_b)
            br.append(right_b)
    return bytes(tl + bl + tr + br)


# Crisp 8x8 Arcade Bitmap Font (ASCII 0x20..0x5F)
FONT_MAP = {
    ' ': ["........","........","........","........","........","........","........","........"],
    '!': ["...##...","...##...","...##...","...##...","...##...","........","...##...","........"],
    '%': [".##...#.",".##..#..","....#...","...#....","..#.....",".#...##.","#....##.","........"],
    '(': ["....##..","...##...","..##....","..##....","..##....","...##...","....##..","........"],
    ')': ["..##....","...##...","....##..","....##..","....##..","...##...","..##....","........"],
    '*': ["........",".#.##.#.","..####..",".######.","..####..",".#.##.#.","........","........"],
    '+': ["........","...##...","...##...",".######.","...##...","...##...","........","........"],
    '-': ["........","........","........",".######.","........","........","........","........"],
    '.': ["........","........","........","........","........","...##...","...##...","........"],
    '/': ["......#.",".....#..","....#...","...#....","..#.....",".#......","#.......","........"],
    '0': [".######.","##...###","##..####","##.#.###","####..##","###...##",".######.","........"],
    '1': ["...##...","..###...",".####...","...##...","...##...","...##...",".######.","........"],
    '2': [".######.","##....##","......##","..#####.",".##.....","##......","########","........"],
    '3': [".######.","##....##","......##","..#####.","......##","##....##",".######.","........"],
    '4': ["....###.","...####.","..##.##.",".##..##.","########",".....##.",".....##.","........"],
    '5': ["########","##......","#######.","......##","......##","##....##",".######.","........"],
    '6': [".######.","##......","#######.","##....##","##....##","##....##",".######.","........"],
    '7': ["########","##...##.","....##..","...##...","..##....","..##....","..##....","........"],
    '8': [".######.","##....##","##....##",".######.","##....##","##....##",".######.","........"],
    '9': [".######.","##....##","##....##",".#######","......##","##....##",".######.","........"],
    ':': ["........","...##...","...##...","........","...##...","...##...","........","........"],
    '<': ["....##..","...##...","..##....",".##.....","..##....","...##...","....##..","........"],
    '=': ["........","........",".######.","........",".######.","........","........","........"],
    '>': ["..##....","...##...","....##..",".....##.","....##..","...##...","..##....","........"],
    'A': ["..####..",".######.","##....##","########","##....##","##....##","##....##","........"],
    'B': ["#######.","##....##","##....##","#######.","##....##","##....##","#######.","........"],
    'C': [".######.","##....##","##......","##......","##......","##....##",".######.","........"],
    'D': ["######..","##...##.","##....##","##....##","##....##","##...##.","######..","........"],
    'E': ["########","##......","##......","######..","##......","##......","########","........"],
    'F': ["########","##......","##......","######..","##......","##......","##......","........"],
    'G': [".######.","##....##","##......","##..####","##....##","##....##",".######.","........"],
    'H': ["##....##","##....##","##....##","########","##....##","##....##","##....##","........"],
    'I': [".######.","...##...","...##...","...##...","...##...","...##...",".######.","........"],
    'J': ["..######",".....##.",".....##.",".....##.","##...##.","##...##.",".#####..","........"],
    'K': ["##...##.","##..##..","##.##...","####....","##.##...","##..##..","##...##.","........"],
    'L': ["##......","##......","##......","##......","##......","##......","########","........"],
    'M': ["##....##","###..###","########","##.##.##","##....##","##....##","##....##","........"],
    'N': ["##....##","###...##","####..##","##.##.##","##..####","##...###","##....##","........"],
    'O': [".######.","##....##","##....##","##....##","##....##","##....##",".######.","........"],
    'P': ["#######.","##....##","##....##","#######.","##......","##......","##......","........"],
    'Q': [".######.","##....##","##....##","##....##","##.##.##","##..###.",".#####.#","........"],
    'R': ["#######.","##....##","##....##","#######.","##..##..","##...##.","##....##","........"],
    'S': [".######.","##....##","##......",".######.","......##","##....##",".######.","........"],
    'T': ["########","...##...","...##...","...##...","...##...","...##...","...##...","........"],
    'U': ["##....##","##....##","##....##","##....##","##....##","##....##",".######.","........"],
    'V': ["##....##","##....##","##....##","##....##",".##..##.","..####..","...##...","........"],
    'W': ["##....##","##....##","##....##","##.##.##","########","###..###","##....##","........"],
    'X': ["##....##",".##..##.","..####..","...##...","..####..",".##..##.","##....##","........"],
    'Y': ["##....##",".##..##.","..####..","...##...","...##...","...##...","...##...","........"],
    'Z': ["########",".....##.","....##..","...##...","..##....",".##.....","########","........"],
    '[': ["..####..","..##....","..##....","..##....","..##....","..##....","..####..","........"],
    ']': ["..####..","....##..","....##..","....##..","....##..","....##..","..####..","........"],
    '|': ["...##...","...##...","...##...","...##...","...##...","...##...","...##...","........"],
}


def build_assets(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    pat = bytearray(256 * 8)
    clr = bytearray(256 * 8)

    def set_tile_raw(tid, p_bytes, c_bytes):
        pat[tid * 8: tid * 8 + 8] = bytes(p_bytes)
        if isinstance(c_bytes, int):
            clr[tid * 8: tid * 8 + 8] = bytes([c_bytes] * 8)
        else:
            clr[tid * 8: tid * 8 + 8] = bytes(c_bytes)

    def set_tile(tid, rows, colors):
        set_tile_raw(tid, rows_to_bytes(rows), colors)

    def set_cyclic_4phase(base_tid, rows, colors):
        """Generate 4 downward-scrolled cyclic phases (dy = 0, 2, 4, 6 px)."""
        p0 = rows_to_bytes(rows)
        c0 = [colors] * 8 if isinstance(colors, int) else list(colors)
        for ph in range(4):
            dy = ph * 2
            # Scroll downward by dy: new row y comes from (y - dy) % 8
            pp = [p0[(y - dy) % 8] for y in range(8)]
            cc = [c0[(y - dy) % 8] for y in range(8)]
            set_tile_raw(base_tid + ph, pp, cc)

    def set_object_8block(base_tid, rows, colors):
        """Generate 8-tile smooth-scroll block for an object/item:
        base+0..3 = TOP tile for phase 0,1,2,3 (dy=0,2,4,6 px)
        base+4..7 = BOT overflow tile for phase 0,1,2,3 (dy=0,2,4,6 px)
        """
        p0 = rows_to_bytes(rows)
        c0 = [colors] * 8 if isinstance(colors, int) else list(colors)
        bg_c = col(C_DBLUE, C_BLACK)
        for ph in range(4):
            dy = ph * 2
            # TOP tile: first dy lines empty, remaining (8-dy) lines = p0[0..8-dy-1]
            top_p = [0] * dy + p0[:8 - dy]
            top_c = [bg_c] * dy + c0[:8 - dy]
            set_tile_raw(base_tid + ph, top_p, top_c)
            # BOT overflow tile: first dy lines = p0[8-dy..7], remaining (8-dy) lines empty
            if dy == 0:
                bot_p = [0] * 8
                bot_c = [bg_c] * 8
            else:
                bot_p = p0[8 - dy:] + [0] * (8 - dy)
                bot_c = c0[8 - dy:] + [bg_c] * (8 - dy)
            set_tile_raw(base_tid + 4 + ph, bot_p, bot_c)

    # Default all tiles to black
    for i in range(256):
        clr[i * 8: i * 8 + 8] = bytes([col(C_WHITE, C_BLACK)] * 8)

    # 1) Font (0x20..0x5F) - Crisp White/Cyan vertical gradient
    font_grad = [
        col(C_WHITE, C_BLACK),
        col(C_WHITE, C_BLACK),
        col(C_WHITE, C_BLACK),
        col(C_CYAN,  C_BLACK),
        col(C_CYAN,  C_BLACK),
        col(C_LBLUE, C_BLACK),
        col(C_LBLUE, C_BLACK),
        col(C_BLACK, C_BLACK),
    ]
    for ch, rows in FONT_MAP.items():
        set_tile(ord(ch), rows, font_grad)

    # Colored HUD digits: 0x60..0x69 (Yellow), 0x6A..0x73 (Light Red)
    for d in range(10):
        rows = FONT_MAP[str(d)]
        set_tile(0x60 + d, rows, [
            col(C_LYEL, C_BLACK), col(C_LYEL, C_BLACK), col(C_LYEL, C_BLACK),
            col(C_DYEL, C_BLACK), col(C_DYEL, C_BLACK), col(C_DYEL, C_BLACK),
            col(C_DYEL, C_BLACK), col(C_BLACK, C_BLACK),
        ])
        set_tile(0x6A + d, rows, [
            col(C_LRED, C_BLACK), col(C_LRED, C_BLACK), col(C_LRED, C_BLACK),
            col(C_MRED, C_BLACK), col(C_MRED, C_BLACK), col(C_MRED, C_BLACK),
            col(C_DRED, C_BLACK), col(C_BLACK, C_BLACK),
        ])

    # HUD Meter Tiles (0x78..0x7D)
    set_tile(0x78, ["........","........",".######.",".#....#.",".#....#.",".######.","........","........"], col(C_DBLUE, C_BLACK))
    set_tile(0x79, ["........","........",".######.",".######.",".######.",".######.","........","........"], col(C_CYAN,  C_BLACK))
    set_tile(0x7A, ["........","........",".######.",".######.",".######.",".######.","........","........"], col(C_LYEL,  C_BLACK))
    set_tile(0x7B, ["........","........",".######.",".######.",".######.",".######.","........","........"], col(C_LRED,  C_BLACK))
    set_tile(0x7C, ["........","........",".######.",".######.",".######.",".######.","........","........"], col(C_LGREEN,C_BLACK))
    set_tile(0x7D, ["...##...","...##...","..####..","..####..","..####..","..####..","...##...","...##..."], col(C_WHITE, C_BLACK))

    # 2) Track Surface & 4-Phase Cyclic Scrolling Tiles (0x80..0x8B)
    # 0x80: Plain dark track surface
    set_tile(0x80, ["........"] * 8, col(C_DBLUE, C_BLACK))

    # 0x84..0x87: Track lane divider (4 phases, 2px downward scroll)
    set_cyclic_4phase(0x84, [
        "#.......",
        "#.......",
        "#.......",
        "#.......",
        "........",
        "........",
        "........",
        "........",
    ], col(C_DBLUE, C_BLACK))

    # 0x88..0x8B: Outer speed chevron border (4 phases, 2px downward scroll)
    set_cyclic_4phase(0x88, [
        "##....##",
        "###..###",
        ".######.",
        "..####..",
        "........",
        "##....##",
        "###..###",
        ".######.",
    ], [
        col(C_LBLUE, C_DBLUE), col(C_CYAN,  C_DBLUE), col(C_LBLUE, C_DBLUE), col(C_DBLUE, C_BLACK),
        col(C_BLACK, C_BLACK), col(C_LBLUE, C_DBLUE), col(C_CYAN,  C_DBLUE), col(C_LBLUE, C_DBLUE),
    ])

    # 3) 4-Phase Pre-Shifted Obstacles & Items (8 tiles each, base = 0x88 + cell_type*8)
    # cell_type = 1 (0x90..0x97): LOW BARRIER / HURDLE (Jumpable! Bright Yellow/Black rail)
    set_object_8block(0x90, [
        "........",
        "........",
        "########",
        "##..##..",
        ".##..##.",
        "..##..##",
        "########",
        "........",
    ], [
        col(C_BLACK, C_BLACK),
        col(C_BLACK, C_BLACK),
        col(C_WHITE, C_DYEL),
        col(C_LYEL,  C_BLACK),
        col(C_DYEL,  C_BLACK),
        col(C_LYEL,  C_BLACK),
        col(C_DYEL,  C_BLACK),
        col(C_BLACK, C_BLACK),
    ])

    # cell_type = 2 (0x98..0x9F): TALL PILLAR (Unjumpable! Solid red/white metallic wall)
    set_object_8block(0x98, [
        "########",
        "#......#",
        "#.##.##.",
        "#.#..#.#",
        "#.#..#.#",
        "#.##.##.",
        "#......#",
        "########",
    ], [
        col(C_WHITE, C_MRED),
        col(C_LRED,  C_DRED),
        col(C_WHITE, C_MRED),
        col(C_LRED,  C_DRED),
        col(C_LRED,  C_DRED),
        col(C_MRED,  C_DRED),
        col(C_DRED,  C_BLACK),
        col(C_BLACK, C_DRED),
    ])

    # cell_type = 3 (0xA0..0xA7): CRACKED PIT (Jumpable! Dark chasm with gray rim)
    set_object_8block(0xA0, [
        "##.##.##",
        "#......#",
        "........",
        "..#..#..",
        "....#...",
        "........",
        "#......#",
        "##.##.##",
    ], [
        col(C_GRAY,  C_DBLUE),
        col(C_DBLUE, C_BLACK),
        col(C_DBLUE, C_BLACK),
        col(C_DBLUE, C_BLACK),
        col(C_DBLUE, C_BLACK),
        col(C_DBLUE, C_BLACK),
        col(C_DBLUE, C_BLACK),
        col(C_GRAY,  C_DBLUE),
    ])

    # cell_type = 4 (0xA8..0xAF): SYNC CORE (Cyan Diamond)
    set_object_8block(0xA8, [
        "...##...",
        "..####..",
        ".##..##.",
        "##.##.##",
        "##.##.##",
        ".##..##.",
        "..####..",
        "...##...",
    ], [
        col(C_WHITE, C_BLACK),
        col(C_CYAN,  C_BLACK),
        col(C_WHITE, C_DBLUE),
        col(C_CYAN,  C_DBLUE),
        col(C_CYAN,  C_DBLUE),
        col(C_LBLUE, C_BLACK),
        col(C_CYAN,  C_BLACK),
        col(C_WHITE, C_BLACK),
    ])

    # cell_type = 5 (0xB0..0xB7): LAG WEIGHT (+) (Amber '+' block)
    set_object_8block(0xB0, [
        ".######.",
        "##....##",
        "##.##.##",
        "#.####.#",
        "#.####.#",
        "##.##.##",
        "##....##",
        ".######.",
    ], [
        col(C_LYEL,  C_BLACK),
        col(C_DYEL,  C_BLACK),
        col(C_WHITE, C_DYEL),
        col(C_WHITE, C_DYEL),
        col(C_WHITE, C_DYEL),
        col(C_WHITE, C_DYEL),
        col(C_DYEL,  C_BLACK),
        col(C_LYEL,  C_BLACK),
    ])

    # cell_type = 6 (0xB8..0xBF): PHASE SPARK (-) (Magenta '-' block)
    set_object_8block(0xB8, [
        ".######.",
        "##....##",
        "##....##",
        "#.####.#",
        "#.####.#",
        "##....##",
        "##....##",
        ".######.",
    ], [
        col(C_MAG,   C_BLACK),
        col(C_LRED,  C_BLACK),
        col(C_MAG,   C_DRED),
        col(C_WHITE, C_MAG),
        col(C_WHITE, C_MAG),
        col(C_MAG,   C_DRED),
        col(C_LRED,  C_BLACK),
        col(C_MAG,   C_BLACK),
    ])

    # cell_type = 7 (0xC0..0xC7): MED KIT (+10% HP) (Bright Green Cross)
    set_object_8block(0xC0, [
        "..####..",
        "..#..#..",
        "###..###",
        "#......#",
        "#......#",
        "###..###",
        "..#..#..",
        "..####..",
    ], [
        col(C_LGREEN, C_BLACK),
        col(C_WHITE,  C_MGREEN),
        col(C_LGREEN, C_MGREEN),
        col(C_WHITE,  C_MGREEN),
        col(C_WHITE,  C_MGREEN),
        col(C_LGREEN, C_MGREEN),
        col(C_WHITE,  C_MGREEN),
        col(C_MGREEN, C_BLACK),
    ])

    # 4) 16x16 Hardware Sprites (Patterns 0, 4, 8, 12, 16, 20)
    spr_run_a = sprite16_to_bytes([
        "......####......",
        ".....######.....",
        ".....##..##.....",
        ".....######.....",
        "......####......",
        "....########....",
        "...###.##.###...",
        "...##.####.##...",
        "......####......",
        ".....######.....",
        ".....##..##.....",
        "....##....##....",
        "....##.....##...",
        "...##...........",
        "................",
        "................",
    ])
    spr_run_b = sprite16_to_bytes([
        "......####......",
        ".....######.....",
        ".....##..##.....",
        ".....######.....",
        "......####......",
        "....########....",
        "...###.##.###...",
        "...##.####.##...",
        "......####......",
        ".....######.....",
        ".....##..##.....",
        "....##....##....",
        "...##.....##....",
        "...........##...",
        "................",
        "................",
    ])
    spr_jump = sprite16_to_bytes([
        "..##..####..##..",
        "..##.######.##..",
        "...####..####...",
        ".....######.....",
        "......####......",
        "....########....",
        ".....######.....",
        ".....######.....",
        "....###..###....",
        "...###....###...",
        "...##......##...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ])
    spr_dash_l = sprite16_to_bytes([
        "....####........",
        "...######.......",
        "...##..##..###..",
        "...######.......",
        "....####..####..",
        "..########......",
        ".####.#####.##..",
        "..##..####......",
        ".....#####.###..",
        "......####......",
        ".....##..##.....",
        "......##..##....",
        "................",
        "................",
        "................",
        "................",
    ])
    spr_dash_r = sprite16_to_bytes([
        "........####....",
        ".......######...",
        "..###..##..##...",
        ".......######...",
        "..####..####....",
        "......########..",
        "..##.#####.####.",
        "......####..##..",
        "..###.#####.....",
        "......####......",
        ".....##..##.....",
        "....##..##......",
        "................",
        "................",
        "................",
        "................",
    ])
    spr_shadow = sprite16_to_bytes([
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
        "....########....",
        "..############..",
        "....########....",
        "................",
        "................",
    ])

    sprites = spr_run_a + spr_run_b + spr_jump + spr_dash_l + spr_dash_r + spr_shadow

    with open(os.path.join(out_dir, "tiles_pat.bin"), "wb") as f:
        f.write(pat)
    with open(os.path.join(out_dir, "tiles_clr.bin"), "wb") as f:
        f.write(clr)
    with open(os.path.join(out_dir, "sprites.bin"), "wb") as f:
        f.write(sprites)

    return len(pat), len(clr), len(sprites)


if __name__ == "__main__":
    p, c, s = build_assets("build/assets")
    print(f"Generated 4-phase smooth-scroll assets: pat={p}B, clr={c}B, sprites={s}B")
