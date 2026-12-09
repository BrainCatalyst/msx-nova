#!/usr/bin/env python3
"""
MSX1 (TMS9918A SCREEN 2) Asset Generator for SHARD OF THE ECLIPSE (PJ05)
Zero external dependencies (Python stdlib struct + zlib only).

Outputs in assets/:
  - font_prop.bin     : 96 chars x 8B (1B advance width 3..6 + 7B 1bpp rows)
  - icons8x8.bin      : 18 icons x 16B (8B PGT + 8B PCT, TMS9918A 8x1 2-color)
  - tiles8x8.bin      : 21 tiles x 16B (8B PGT + 8B PCT, 8x8 map tiles)
  - hero_pat.bin      : 8x8 3-layer sprite patterns (4 dirs x 2 frames x 3 layers x 8B = 192B)
  - hero_col.bin      : 8x8 3-layer sprite color IDs (24B)
  - bg_*.bin          : 5 x 152x120 (19x15 chars) battle BGs (PGT 2280B + PCT 2280B = 4560B each)
  - mon_*.bin         : 15 monsters (pat + mask, 64x64=1024B, 80x80=1600B, 96x96=2304B)
"""
import math
import os
import struct
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_DIR = os.path.join(ROOT_DIR, "poc_monotone_pack")
OUT_DIR = os.path.join(ROOT_DIR, "assets")
os.makedirs(OUT_DIR, exist_ok=True)

# TMS9918A 15-color palette indices
C_TRANS = 0
C_BLACK = 1
C_GREEN = 2
C_LGREEN = 3
C_DBLUE = 4
C_LBLUE = 5
C_DRED = 6
C_CYAN = 7
C_RED = 8
C_LRED = 9
C_DYELLOW = 10
C_LYELLOW = 11
C_DGREEN = 12
C_MAGENTA = 13
C_GRAY = 14
C_WHITE = 15

# =============================================================================
# 0. Zero-Dependency Indexed PNG Reader (ct=3, bd=8)
# =============================================================================
_PNG_CACHE = {}


def load_png_1bit(filename):
    if filename in _PNG_CACHE:
        return _PNG_CACHE[filename]
    path = os.path.join(PACK_DIR, filename)
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    pos = 8
    w = h = bd = ct = 0
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    if ct != 3 or bd != 8:
        raise ValueError(f"Unsupported PNG format (ct={ct}, bd={bd}): {path}")
    raw = zlib.decompress(bytes(idat))
    stride = w
    rows = []
    prev = bytearray(stride)
    i = 0
    for _ in range(h):
        ftype = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if ftype == 1:
            for x in range(1, stride):
                line[x] = (line[x] + line[x - 1]) & 0xFF
        elif ftype == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ftype == 3:
            for x in range(stride):
                a = line[x - 1] if x > 0 else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif ftype == 4:
            for x in range(stride):
                a = line[x - 1] if x > 0 else 0
                b = prev[x]
                c = prev[x - 1] if x > 0 else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        prev = line
        rows.append([1 if v != 0 else 0 for v in line])
    _PNG_CACHE[filename] = (w, h, rows)
    return w, h, rows


def slice_tile(filename, tile_size, col, row):
    w, h, rows = load_png_1bit(filename)
    x0 = col * tile_size
    y0 = row * tile_size
    if x0 + tile_size > w or y0 + tile_size > h:
        raise IndexError(f"Tile ({col},{row}) out of bounds in {filename} ({w}x{h})")
    return [rows[y0 + dy][x0:x0 + tile_size] for dy in range(tile_size)]


def pack_1bpp_8x8(bits, fg, bg=C_BLACK):
    """Packs an 8x8 1-bit matrix into 8B PGT + 8B PCT."""
    pgt = bytearray(8)
    pct = bytearray(8)
    col_byte = ((fg & 0x0F) << 4) | (bg & 0x0F)
    for y in range(8):
        b = 0
        for x in range(8):
            if bits[y][x]:
                b |= (0x80 >> x)
        pgt[y] = b
        pct[y] = col_byte
    return pgt + pct


# =============================================================================
# 1. Slim Proportional Dark-Fantasy Font (96 chars x 8B = 768B)
#    Format per char: [advance_width (3..6), row0..row6]
#    Digits '0'..'9' are fixed 5px width so numeric columns stay aligned!
# =============================================================================
FONT_5X7 = {
    ' ': (3, [".....",".....",".....",".....",".....",".....","....."]),
    '!': (3, [".#.",".##",".#.",".#.",".#.","...",".#."]),
    '"': (4, [".#.#",".#.#","....","....","....","....","...."]),
    '#': (6, [".#.#.","#####",".#.#.",".#.#.","#####",".#.#.","....."]),
    '$': (6, ["..#..",".####","#.#..",".###.","..#.#","####.","..#.."]),
    '%': (6, ["##..#","##.#.","..#..",".#...","#.##.",".#.##","....."]),
    '&': (6, [".##..","#..#.","#.#..",".#...","#.#.#","#..#.",".###."]),
    "'": (3, [".#",".#","#.","..","..","..",".."]),
    '(': (4, ["..#",".#.","#..","#..","#..",".#.","..#"]),
    ')': (4, ["#..",".#.","..#","..#","..#",".#.","#.."]),
    '*': (6, [".....","#.#.#",".#.#.","#####",".#.#.","#.#.#","....."]),
    '+': (5, ["....",".#..",".#..","####",".#..",".#..","...."]),
    ',': (3, ["...","...","...","...",".#.",".#.","#.."]),
    '-': (4, ["...","...","...","###","...","...","..."]),
    '.': (3, ["...","...","...","...","...",".#.",".#."]),
    '/': (5, ["...#","..#.","..#.",".#..","#...","#...","...."]),
    '0': (5, [".##.","#..#","#..#","#..#","#..#","#..#",".##."]),
    '1': (5, [".#..","##..",".#..",".#..",".#..",".#..","###."]),
    '2': (5, [".##.","#..#","...#",".##.","#...","#...","####"]),
    '3': (5, ["###.","...#","...#",".##.","...#","...#","###."]),
    '4': (5, ["..#.",".##.","#.#.","####","..#.","..#.","..##"]),
    '5': (5, ["####","#...","###.","...#","...#","#..#",".##."]),
    '6': (5, [".##.","#...","#...","###.","#..#","#..#",".##."]),
    '7': (5, ["####","#..#","..#.",".#..",".#..",".#..",".#.."]),
    '8': (5, [".##.","#..#","#..#",".##.","#..#","#..#",".##."]),
    '9': (5, [".##.","#..#","#..#",".###","...#","..#.",".##."]),
    ':': (3, ["...",".#.",".#.","...",".#.",".#.","..."]),
    ';': (3, ["...",".#.",".#.","...",".#.",".#.","#.."]),
    '<': (4, ["..#",".#.","#..",".#.","..#","...","..."]),
    '=': (5, ["....","....","####","....","####","....","...."]),
    '>': (4, ["#..",".#.","..#",".#.","#..","...","..."]),
    '?': (5, [".##.","#..#","..#.",".#..",".#..","....",".#.."]),
    '@': (6, [".###.","#...#","#.###","#.#.#","#.###","#....",".###."]),
    'A': (5, [".##.","#..#","#..#","####","#..#","#..#","#..#"]),
    'B': (5, ["###.","#..#","#..#","###.","#..#","#..#","###."]),
    'C': (5, [".###","#...","#...","#...","#...","#...",".###"]),
    'D': (5, ["###.","#..#","#..#","#..#","#..#","#..#","###."]),
    'E': (5, ["####","#...","#...","###.","#...","#...","####"]),
    'F': (5, ["####","#...","#...","###.","#...","#...","#..."]),
    'G': (5, [".###","#...","#...","#.##","#..#","#..#",".###"]),
    'H': (5, ["#..#","#..#","#..#","####","#..#","#..#","#..#"]),
    'I': (4, ["###",".#.",".#.",".#.",".#.",".#.","###"]),
    'J': (5, ["..##","...#","...#","...#","#..#","#..#",".##."]),
    'K': (5, ["#..#","#.#.","##..","##..","#.#.","#..#","#..#"]),
    'L': (5, ["#...","#...","#...","#...","#...","#...","####"]),
    'M': (6, ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"]),
    'N': (5, ["#..#","##.#","#.##","#..#","#..#","#..#","#..#"]),
    'O': (5, [".##.","#..#","#..#","#..#","#..#","#..#",".##."]),
    'P': (5, ["###.","#..#","#..#","###.","#...","#...","#..."]),
    'Q': (5, [".##.","#..#","#..#","#..#","#.##","#..#",".###"]),
    'R': (5, ["###.","#..#","#..#","###.","#.#.","#..#","#..#"]),
    'S': (5, [".###","#...","#...",".##.","...#","...#","###."]),
    'T': (6, ["#####","#.#.#","..#..","..#..","..#..","..#..",".###."]),
    'U': (5, ["#..#","#..#","#..#","#..#","#..#","#..#",".##."]),
    'V': (5, ["#..#","#..#","#..#","#..#","#..#",".##.",".#.."]),
    'W': (6, ["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"]),
    'X': (5, ["#..#","#..#",".##.",".##.",".##.","#..#","#..#"]),
    'Y': (5, ["#..#","#..#",".##.",".#..",".#..",".#..",".#.."]),
    'Z': (5, ["####","...#","..#.",".#..","#...","#...","####"]),
    '[': (4, ["###","#..","#..","#..","#..","#..","###"]),
    '\\':(5, ["#...",".#..",".#..","..#.","..#.","...#","...."]),
    ']': (4, ["###","..#","..#","..#","..#","..#","###"]),
    '^': (5, [".#..","#.#.","#..#","....","....","....","...."]),
    '_': (5, ["....","....","....","....","....","....","####"]),
    '`': (3, ["#..",".#.","...","...","...","...","..."]),
}


def write_font_prop():
    path = os.path.join(OUT_DIR, "font_prop.bin")
    out = bytearray()
    for code in range(0x20, 0x80):
        ch = chr(code)
        if ch not in FONT_5X7 and ch.upper() in FONT_5X7:
            ch = ch.upper()
        adv, rows = FONT_5X7.get(ch, FONT_5X7[' '])
        out.append(adv)
        for r in rows:
            val = 0
            for idx, c in enumerate(r):
                if c == '#':
                    val |= (0x80 >> idx)
            out.append(val)
    with open(path, "wb") as f:
        f.write(out)


# =============================================================================
# 2. 8x8 Status Icons (18 icons x 16B = 288B)
# =============================================================================
ICON_SPECS = [
    ("08x_toosday_bitrogue.png", 13, 5, C_RED),     # 0: Heart
    ("08x_font_ibm_cp437.png",    4, 0, C_CYAN),    # 1: Gem
    ("08x_toosday_bitrogue.png", 11, 7, C_CYAN),    # 2: Sword
    ("08x_toosday_bitrogue.png", 17, 9, C_LBLUE),   # 3: Armor
    ("08x_toosday_bitrogue.png",  5, 5, C_DYELLOW), # 4: Star / Sun
    ("08x_toosday_bitrogue.png", 13, 9, C_DYELLOW), # 5: Coin
    ("08x_pixelhole_master.png",  0, 9, C_DYELLOW), # 6: Shield
    ("08x_toosday_bitrogue.png", 11, 5, C_DYELLOW), # 7: Key
    ("08x_toosday_bitrogue.png", 19, 5, C_LYELLOW), # 8: Torch
    ("08x_toosday_bitrogue.png", 13, 7, C_RED),     # 9: Potion
    ("08x_font_ibm_cp437.png",   15, 0, C_CYAN),    # 10: Sparkle
    ("08x_font_ibm_cp437.png",    9, 0, C_GRAY),    # 11: Shard Empty Socket
    ("08x_font_ibm_cp437.png",    4, 0, C_DYELLOW), # 12: DAWN SHARD
    ("08x_font_ibm_cp437.png",   15, 0, C_WHITE),   # 13: NOON SHARD
    ("08x_font_ibm_cp437.png",    6, 0, C_CYAN),    # 14: DUSK SHARD
    None,                                           # 15: Blank
    ("08x_toosday_bitrogue.png",  9, 7, C_RED),     # 16: POISON Status
    ("08x_toosday_bitrogue.png",  9, 13, C_CYAN),   # 17: WARD Buff
]


def write_icons():
    path = os.path.join(OUT_DIR, "icons8x8.bin")
    out = bytearray()
    for spec in ICON_SPECS:
        if spec is None:
            bits = [[0] * 8 for _ in range(8)]
            out.extend(pack_1bpp_8x8(bits, C_WHITE, C_BLACK))
        else:
            fn, col, row, fg = spec
            bits = slice_tile(fn, 8, col, row)
            out.extend(pack_1bpp_8x8(bits, fg, C_BLACK))
    with open(path, "wb") as f:
        f.write(out)


# =============================================================================
# 3. 8x8 Map Tiles (21 tiles x 16B = 336B)
# =============================================================================
TILE_PATTERNS_8X8 = [
    # 0: grass (subtle dark green moorland flecks)
    (C_DGREEN, [
        "........",
        "..#.....",
        "........",
        "........",
        "........",
        ".....#..",
        "........",
        "........",
    ]),
    # 1: tree (withered dark-fantasy pine)
    (C_DGREEN, [
        "...##...",
        "..####..",
        ".######.",
        "..####..",
        ".######.",
        "########",
        "...##...",
        "...##...",
    ]),
    # 2: water (deep blue ripples)
    (C_DBLUE, [
        "........",
        ".##...#.",
        "#..###..",
        "........",
        "....##..",
        ".###..##",
        "........",
        "........",
    ]),
    # 3: bridge (timber planks)
    (C_DYELLOW, [
        "########",
        "........",
        "##.##.##",
        "##.##.##",
        "##.##.##",
        "##.##.##",
        "........",
        "########",
    ]),
    # 4: mountain (jagged crags)
    (C_GRAY, [
        "...##...",
        "..####..",
        ".##..##.",
        ".######.",
        "##.##.##",
        "########",
        "########",
        "........",
    ]),
    # 5: road / stone floor (subtle dots)
    (C_GRAY, [
        "........",
        "........",
        ".#......",
        "........",
        "........",
        ".....#..",
        "........",
        "........",
    ]),
    # 6: wall (stone brick)
    (C_GRAY, [
        "#######.",
        "#######.",
        ".......#",
        "###.####",
        "###.####",
        ".......#",
        "#######.",
        "........",
    ]),
    # 7: door (locked iron door)
    (C_DYELLOW, [
        ".######.",
        ".#....#.",
        ".######.",
        ".#...##.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
    ]),
    # 8: chest closed (gold)
    (C_LYELLOW, [
        "........",
        ".######.",
        "########",
        "###..###",
        "########",
        ".######.",
        ".######.",
        "........",
    ]),
    # 9: monolith (ice cyan rune)
    (C_CYAN, [
        "..####..",
        ".######.",
        ".##..##.",
        ".#.##.#.",
        ".##..##.",
        ".######.",
        ".######.",
        "........",
    ]),
    # 10: poison swamp (bubbling moss)
    (C_GREEN, [
        "........",
        ".##.....",
        ".##..#..",
        "........",
        "....##..",
        ".#..##..",
        "........",
        "........",
    ]),
    # 11: brazier (sacred flame)
    (C_LYELLOW, [
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        ".######.",
        "..####..",
        "...##...",
        "..####..",
    ]),
    # 12: stairs down (white)
    (C_WHITE, [
        "########",
        "######..",
        "#####...",
        "####....",
        "###.....",
        "##......",
        "#.......",
        "........",
    ]),
    # 13: stairs up (white)
    (C_WHITE, [
        "......##",
        ".....###",
        "....####",
        "...#####",
        "..######",
        ".#######",
        "########",
        "........",
    ]),
    # 14: town / dungeon gate (white archway)
    (C_WHITE, [
        ".######.",
        "########",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "........",
    ]),
    # 15: counter (wooden)
    (C_DYELLOW, [
        "........",
        "########",
        "########",
        "........",
        "##.##.##",
        "##.##.##",
        "........",
        "........",
    ]),
    # 16: altar (gold sunstone shrine)
    (C_LYELLOW, [
        "...##...",
        "..####..",
        "...##...",
        ".######.",
        "########",
        ".######.",
        "..####..",
        "........",
    ]),
    # 17: chest open (dim gray)
    (C_GRAY, [
        "........",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
        ".######.",
        ".######.",
        "........",
    ]),
    # 18: seal rock (dark red)
    (C_DRED, [
        "..####..",
        ".######.",
        "##.##.##",
        "###..###",
        "##.##.##",
        ".######.",
        "..####..",
        "........",
    ]),
    # 19: boss pedestal (crimson vortex)
    (C_RED, [
        "..####..",
        ".#....#.",
        "#..##..#",
        "#.#..#.#",
        "#..##..#",
        ".#....#.",
        "..####..",
        "........",
    ]),
    # 20: darkness (pure black)
    (C_BLACK, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ]),
]


def write_tiles_8x8():
    path = os.path.join(OUT_DIR, "tiles8x8.bin")
    out = bytearray()
    for fg, rows in TILE_PATTERNS_8X8:
        bits = [[1 if c == '#' else 0 for c in r] for r in rows]
        out.extend(pack_1bpp_8x8(bits, fg, C_BLACK))
    with open(path, "wb") as f:
        f.write(out)


# =============================================================================
# 4. 8x8 3-Layer Hero Sprites (4 dirs x 2 frames x 3 layers)
#    Sprite Mode 1: each 8x8 sprite has a single color!
#    Layer 0 (front): White (Helm, Face, Silver Blade)
#    Layer 1 (mid):   Gold/Yellow (Shield, Hilt)
#    Layer 2 (back):  Dark Blue (Armor) or Red (Cloak when facing UP)
# =============================================================================
HERO_8X8 = [
    # 0: UP_F0
    [
        "..HHHH..",
        ".W.HH...",
        ".WAAAA..",
        ".WCCCC..",
        ".GCCCCG.",
        "..CCCC..",
        "..A..A..",
        "........",
    ],
    # 1: UP_F1
    [
        "..HHHH..",
        "...HH...",
        ".WAAAA..",
        ".WCCCC..",
        ".GCCCCG.",
        "..CCCC..",
        "...AA...",
        "........",
    ],
    # 2: DOWN_F0
    [
        "..HHHH..",
        "..HHHHW.",
        ".GGAA.W.",
        ".GGAAGG.",
        ".GGAA...",
        "..AAAA..",
        "..A..A..",
        "........",
    ],
    # 3: DOWN_F1
    [
        "..HHHH..",
        "..HHHH..",
        ".GGAA.W.",
        ".GGAAGG.",
        ".GGAA...",
        "..AAAA..",
        "...AA...",
        "........",
    ],
    # 4: LEFT_F0
    [
        "..HHHH..",
        ".WHHHH..",
        ".WAAWW..",
        ".GAAAAG.",
        "..AAAAG.",
        "..AAAA..",
        ".A...A..",
        "........",
    ],
    # 5: LEFT_F1
    [
        "..HHHH..",
        "..HHHH..",
        ".WAAWW..",
        ".GAAAAG.",
        "..AAAAG.",
        "..AAAA..",
        "...AA...",
        "........",
    ],
    # 6: RIGHT_F0
    [
        "..HHHH..",
        "..HHHHW.",
        "..WWAAW.",
        ".GAAAAG.",
        ".GAAAA..",
        "..AAAA..",
        ".A...A..",
        "........",
    ],
    # 7: RIGHT_F1
    [
        "..HHHH..",
        "..HHHH..",
        "..WWAAW.",
        ".GAAAAG.",
        ".GAAAA..",
        "..AAAA..",
        "...AA...",
        "........",
    ],
]


def build_hero_sprites_8x8():
    pat = bytearray()
    col = bytearray()
    for f_idx, grid in enumerate(HERO_8X8):
        p_white = bytearray(8)
        p_gold = bytearray(8)
        p_body = bytearray(8)
        has_cloak = (f_idx < 2)
        for y in range(8):
            bw = bg = bb = 0
            for x in range(8):
                ch = grid[y][x]
                bit = 0x80 >> x
                if ch in ('H', 'W'):
                    bw |= bit
                elif ch == 'G':
                    bg |= bit
                elif ch in ('A', 'C'):
                    bb |= bit
            p_white[y] = bw
            p_gold[y] = bg
            p_body[y] = bb
        pat.extend(p_white)
        pat.extend(p_gold)
        pat.extend(p_body)
        col.append(C_WHITE)
        col.append(C_LYELLOW)
        col.append(C_RED if has_cloak else C_LBLUE)
    with open(os.path.join(OUT_DIR, "hero_pat.bin"), "wb") as f:
        f.write(pat)
    with open(os.path.join(OUT_DIR, "hero_col.bin"), "wb") as f:
        f.write(col)


# =============================================================================
# 5. Monotone Battle Backgrounds (152x120 = 19x15 chars -> 4,560B each)
#    Stored as: 2280B PGT (19x15 x 8B) + 2280B PCT (19x15 x 8B)
# =============================================================================
def save_tms_bg(name, rows, w=152, h=120):
    cols_n = w // 8
    rows_n = h // 8
    pgt = bytearray()
    pct = bytearray()
    for cy in range(rows_n):
        for cx in range(cols_n):
            for dy in range(8):
                y = cy * 8 + dy
                # Find dominant non-black color in this 8x1 slice
                fg = C_GRAY
                for dx in range(8):
                    c = rows[y][cx * 8 + dx]
                    if c != C_BLACK:
                        fg = c
                        break
                b = 0
                for dx in range(8):
                    if rows[y][cx * 8 + dx] != C_BLACK:
                        b |= (0x80 >> dx)
                pgt.append(b)
                pct.append(((fg & 0x0F) << 4) | C_BLACK)
    with open(os.path.join(OUT_DIR, name), "wb") as f:
        f.write(pgt + pct)


def gen_battle_backgrounds():
    W, H = 152, 120

    # 1. Plains
    rows = [[C_BLACK] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 48:
                c = C_GRAY if ((x * 37 + y * 19) % 181 == 0) else C_BLACK
            elif y < 74:
                hh = min(48 + int(10 * math.sin(x * 0.055)), 54 + int(7 * math.cos(x * 0.08 + 1.0)))
                c = C_GRAY if (y == hh or (y > hh and (x + y) % 6 == 0)) else C_BLACK
            else:
                c = C_GRAY if (y == 74 or (y > 78 and (x + y * 3) % 8 == 0)) else C_BLACK
            rows[y][x] = c
    save_tms_bg("bg_plains.bin", rows)

    # 2. Dungeon
    rows = [[C_BLACK] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 84:
                if x < 16 or x >= 136:
                    c = C_GRAY if (y % 10 == 0 or (x + (y // 10) * 6) % 12 == 0) else C_BLACK
                else:
                    dx, dy = (x - 76) / 60.0, (y - 36) / 34.0
                    if y < 36 and dx * dx + dy * dy > 1.0:
                        c = C_GRAY if ((x + y) % 4 == 0) else C_BLACK
                    else:
                        c = C_GRAY if ((y % 12 == 0 or (x + (y // 12) * 7) % 16 == 0) and (x + y) % 3 == 0) else C_BLACK
            else:
                c = C_GRAY if ((y - 84) % 10 == 0 or (x + y * 2) % 13 == 0) else C_BLACK
            rows[y][x] = c
    save_tms_bg("bg_dungeon.bin", rows)

    # 3. Cavern
    rows = [[C_BLACK] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            ceil_h = 16 + int(9 * math.sin(x * 0.14)) + int(5 * math.cos(x * 0.31))
            if y < ceil_h:
                c = C_GRAY if ((x + y) % 3 == 0) else C_BLACK
            elif y < 86:
                c = C_GRAY if ((x < 14 or x > 137) and (x + y) % 3 == 0) else C_BLACK
            else:
                c = C_GRAY if ((x + y * 2) % 7 == 0) else C_BLACK
            rows[y][x] = c
    save_tms_bg("bg_cavern.bin", rows)

    # 4. Tower
    rows = [[C_BLACK] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 84:
                if 50 <= x <= 102 and 16 <= y <= 68:
                    c = C_GRAY if (x in (50, 102, 76) or y in (16, 68, 42)) else C_BLACK
                else:
                    c = C_GRAY if ((y % 14 == 0 or (x + (y // 14) * 8) % 18 == 0) and (x + y) % 3 == 0) else C_BLACK
            else:
                sq = ((x // 16) + ((y - 84) // 8)) % 2
                c = C_GRAY if (sq == 0 and (x + y) % 3 == 0) else C_BLACK
            rows[y][x] = c
    save_tms_bg("bg_tower.bin", rows)

    # 5. Citadel (Crimson eclipse ring on black)
    rows = [[C_BLACK] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 84:
                dx, dy = (x - 76) / 30.0, (y - 38) / 30.0
                d2 = dx * dx + dy * dy
                if 0.72 <= d2 <= 1.0:
                    c = C_RED if ((x + y) % 3 == 0) else C_BLACK
                elif x < 18 or x >= 134:
                    c = C_GRAY if (x % 6 == 0 and (x + y) % 2 == 0) else C_BLACK
                else:
                    c = C_BLACK
            else:
                c = C_GRAY if (((x // 12 + y // 8) % 2 == 0) and (x + y) % 4 == 0) else C_BLACK
            rows[y][x] = c
    save_tms_bg("bg_citadel.bin", rows)


# =============================================================================
# 6. 15 Monsters: Pat + Mask format (1B color + Pat + Mask? No: store Pat then Mask, color in EnemyStatsTbl)
#    Cell-major order (cy, cx, dy=0..7) for instant VRAM patching!
# =============================================================================
MONSTER_SPECS = [
    ("mon_slime.bin",     64, 6, 2),
    ("mon_wolf.bin",      64, 1, 3),
    ("mon_skel.bin",      80, 4, 2),
    ("mon_lurker.bin",    80, 0, 2),
    ("mon_warden.bin",    96, 7, 1),
    ("mon_bat.bin",       64, 6, 1),
    ("mon_wisp.bin",      64, 1, 1),
    ("mon_golem.bin",     80, 0, 1),
    ("mon_dknight.bin",   80, 3, 3),
    ("mon_wyrm.bin",      96, 4, 0),
    ("mon_witch.bin",     96, 2, 2),
    ("mon_cryptlord.bin", 96, 0, 3),
    ("mon_fiend.bin",     80, 1, 2),
    ("mon_wyvern.bin",    80, 3, 0),
    ("mon_malakor.bin",   96, 5, 3),
]


def gen_monsters():
    sheet = "32x_hexany_menagerie_packed.png"
    for out_name, target_sz, col, row in MONSTER_SPECS:
        src = slice_tile(sheet, 32, col, row)
        if target_sz == 64:
            scale, pad = 2, 0
        elif target_sz == 80:
            scale, pad = 2, 8
        elif target_sz == 96:
            scale, pad = 3, 0
        else:
            raise ValueError(f"Unsupported monster size: {target_sz}")

        ink = [[0] * target_sz for _ in range(target_sz)]
        for sy in range(32):
            for sx in range(32):
                if src[sy][sx]:
                    for dy in range(scale):
                        for dx in range(scale):
                            ink[pad + sy * scale + dy][pad + sx * scale + dx] = 1

        mask = [r[:] for r in ink]
        for y in range(target_sz):
            for x in range(target_sz):
                if ink[y][x] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < target_sz and 0 <= ny < target_sz and ink[ny][nx] == 1:
                            mask[y][x] = 1
                            break

        cells = target_sz // 8
        pat_bytes = bytearray()
        mask_bytes = bytearray()
        for cy in range(cells):
            for cx in range(cells):
                for dy in range(8):
                    y = cy * 8 + dy
                    bp = bm = 0
                    for dx in range(8):
                        x = cx * 8 + dx
                        if ink[y][x]:
                            bp |= (0x80 >> dx)
                        if mask[y][x]:
                            bm |= (0x80 >> dx)
                    pat_bytes.append(bp)
                    mask_bytes.append(bm)

        with open(os.path.join(OUT_DIR, out_name), "wb") as f:
            f.write(pat_bytes + mask_bytes)


if __name__ == "__main__":
    write_font_prop()
    write_icons()
    write_tiles_8x8()
    build_hero_sprites_8x8()
    gen_battle_backgrounds()
    gen_monsters()
    print("Generated all MSX1 SCREEN 2 assets in", OUT_DIR)
