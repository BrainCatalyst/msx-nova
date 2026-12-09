#!/usr/bin/env python3
"""
Asset generator for SHARD OF THE ECLIPSE (MSX2 SCREEN 5 PoC)
Generates:
  - assets/palette.inc        (16-color V9938 RGB333 palette)
  - assets/font6x8.bin        (6x8 dark-fantasy serif SCREEN 5 bitmap strip, 1bpp)
  - assets/icons8x8.bin       (8x8 SCREEN 5 status icons, 4bpp packed)
  - assets/tiles12x12.bin     (12x12 SCREEN 5 tile bank, 4bpp packed)
  - assets/hero_pat.bin       (Sprite Mode 2 4-dir x 2-frame x 2-layer = 512B)
  - assets/hero_col.bin       (Sprite Mode 2 color tables = 256B)
  - assets/test_map.bin       (32x32 1-byte/tile map)
"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(OUT_DIR, exist_ok=True)

# 1. V9938 16-color Dark Fantasy Palette (RGB 0..7)
PALETTE = [
    (0, 0, 0),  # 0: Transparent
    (0, 0, 1),  # 1: Window BG / Outline dark navy-black
    (2, 2, 3),  # 2: UI border / shadow gray
    (7, 7, 6),  # 3: Main text / ivory white
    (7, 5, 1),  # 4: Highlight / amber gold
    (6, 1, 1),  # 5: Warning / crimson red
    (1, 3, 6),  # 6: Magic / water / cobalt blue
    (3, 6, 7),  # 7: Shallows / ice / heal light
    (7, 5, 4),  # 8: Skin light
    (5, 3, 2),  # 9: Skin shadow / wood / earth light
    (3, 2, 1),  # 10: Earth / dark rock
    (2, 5, 2),  # 11: Grass / forest light
    (1, 3, 1),  # 12: Deep forest / poison swamp dark
    (5, 5, 5),  # 13: Stone floor / castle wall light
    (3, 3, 4),  # 14: Stone wall / mountain mid
    (2, 6, 4),  # 15: Hero cloak / area accent
]

def write_palette():
    path = os.path.join(OUT_DIR, "palette.inc")
    with open(path, "w") as f:
        f.write("; V9938 16-color palette (RB, G)\n")
        f.write("PaletteData:\n")
        for i, (r, g, b) in enumerate(PALETTE):
            rb = ((r & 7) << 4) | (b & 7)
            gg = (g & 7)
            f.write(f"    db 0x{rb:02X}, 0x{gg:02X}  ; {i:2d}: RGB({r},{g},{b})\n")

def pack_4bpp_rows(rows, width, fg_override=None, bg=1):
    out = bytearray()
    for row in rows:
        for x in range(0, width, 2):
            p0 = row[x] if isinstance(row[x], int) else (fg_override if row[x] != '.' else bg)
            p1 = row[x + 1] if isinstance(row[x + 1], int) else (fg_override if row[x + 1] != '.' else bg)
            out.append(((p0 & 0x0F) << 4) | (p1 & 0x0F))
    return out

# 2. Dark Fantasy Serif-styled 6x8 Slim Font (5x7 glyph + 1px space + 1px bottom)
FONT_5X7 = {
    ' ': [".....",".....",".....",".....",".....",".....","....."],
    '!': ["..#..","..##.","..#..","..#..","..#..",".....","..#.."],
    '"': [".#.#.",".#.#.",".....",".....",".....",".....","....."],
    '#': [".#.#.","#####",".#.#.",".#.#.","#####",".#.#.","....."],
    '$': ["..#..",".####","#.#..",".###.","..#.#","####.","..#.."],
    '%': ["##..#","##.#.","..#..",".#...","#.##.",".#.##","....."],
    '&': [".##..","#..#.","#.#..",".#...","#.#.#","#..#.",".###."],
    "'": ["..#..","..#..",".#...",".....",".....",".....","....."],
    '(': ["...#.","..#..",".#...",".#...",".#...","..#..","...#."],
    ')': [".#...","..#..","...#.","...#.","...#.","..#..",".#..."],
    '*': [".....","#.#.#",".#.#.","#####",".#.#.","#.#.#","....."],
    '+': [".....","..#..","..#..","#####","..#..","..#..","....."],
    ',': [".....",".....",".....",".....","..#..","..#..",".#..."],
    '-': [".....",".....",".....",".###.",".....",".....","....."],
    '.': [".....",".....",".....",".....",".....",".##..",".##.."],
    '/': ["....#","...#.","...#.","..#..",".#...",".#...","#...."],
    '0': [".###.","##..#","#.#.#","#.#.#","#..##","#...#",".###."],
    '1': ["..#..",".###.","..#..","..#..","..#..","..#..",".###."],
    '2': [".###.","#...#","....#","..##.",".#...","#...#","#####"],
    '3': [".###.","#...#","....#","..##.","....#","#...#",".###."],
    '4': ["...#.","..##.",".#.#.","#..#.","#####","...#.","..###"],
    '5': ["#####","#....","####.","....#","....#","#...#",".###."],
    '6': [".###.","#....","#....","####.","#...#","#...#",".###."],
    '7': ["#####","#...#","...#.","..#..","..#..","..#..","..#.."],
    '8': [".###.","#...#","#...#",".###.","#...#","#...#",".###."],
    '9': [".###.","#...#","#...#",".####","....#","...#.",".###."],
    ':': [".....",".##..",".##..",".....",".##..",".##..","....."],
    ';': [".....",".##..",".##..",".....",".##..","..#..",".#..."],
    '<': ["...#.","..#..",".#...","#....",".#...","..#..","...#."],
    '=': [".....",".....","#####",".....","#####",".....","....."],
    '>': [".#...","..#..","...#.","....#","...#.","..#..",".#..."],
    '?': [".###.","#...#","...#.","..#..","..#..",".....","..#.."],
    '@': [".###.","#...#","#.###","#.#.#","#.###","#....",".###."],
    'A': ["..#..",".#.#.","#...#","#####","#...#","#...#","##.##"],
    'B': ["####.","#...#","#...#","####.","#...#","#...#","####."],
    'C': [".####","#...#","#....","#....","#....","#...#",".####"],
    'D': ["####.","#...#","#...#","#...#","#...#","#...#","####."],
    'E': ["#####","#...#","#....","####.","#....","#...#","#####"],
    'F': ["#####","#...#","#....","####.","#....","#....","###.."],
    'G': [".###.","#...#","#....","#.###","#...#","#...#",".###."],
    'H': ["##.##","#...#","#...#","#####","#...#","#...#","##.##"],
    'I': [".###.","..#..","..#..","..#..","..#..","..#..",".###."],
    'J': ["..###","...#.","...#.","...#.","#..#.","#..#.",".###."],
    'K': ["##.##","#..#.","#.#..","##...","#.#..","#..#.","##.##"],
    'L': ["###..",".#...",".#...",".#...",".#...",".#..#","#####"],
    'M': ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","##.##"],
    'N': ["##..#","##..#","#.#.#","#..##","#...#","#...#","#..##"],
    'O': [".###.","#...#","#...#","#...#","#...#","#...#",".###."],
    'P': ["####.","#...#","#...#","####.","#....","#....","###.."],
    'Q': [".###.","#...#","#...#","#...#","#.#.#","#..#.",".####"],
    'R': ["####.","#...#","#...#","####.","#.#..","#..#.","##.##"],
    'S': [".###.","#...#","#....",".###.","....#","#...#",".###."],
    'T': ["#####","#.#.#","..#..","..#..","..#..","..#..",".###."],
    'U': ["##.##","#...#","#...#","#...#","#...#","#...#",".###."],
    'V': ["##.##","#...#","#...#","#...#",".#.#.",".#.#.","..#.."],
    'W': ["##.##","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
    'X': ["##.##",".#.#.","..#..","..#..","..#..",".#.#.","##.##"],
    'Y': ["##.##",".#.#.","..#..","..#..","..#..","..#..",".###."],
    'Z': ["#####","#..#.","..#..","..#..",".#...","#...#","#####"],
    '[': [".###.",".#...",".#...",".#...",".#...",".#...",".###."],
    '\\':["#....",".#...",".#...","..#..","...#.","...#.","....#"],
    ']': [".###.","...#.","...#.","...#.","...#.","...#.",".###."],
    '^': ["..#..",".#.#.","#...#",".....",".....",".....","....."],
    '_': [".....",".....",".....",".....",".....",".....","#####"],
    '`': [".#...","..#..",".....",".....",".....",".....","....."],
    'a': [".....",".....",".###.","....#",".####","#...#",".####"],
    'b': ["##...",".#...",".###.",".#..#",".#..#",".#..#",".###."],
    'c': [".....",".....",".###.","#...#","#....","#...#",".###."],
    'd': ["...##","....#",".###.","#...#","#...#","#...#",".####"],
    'e': [".....",".....",".###.","#...#","#####","#....",".###."],
    'f': ["..##.",".#..#",".#...","###..",".#...",".#...","###.."],
    'g': [".....",".....",".####","#...#",".####","....#",".###."],
    'h': ["##...",".#...",".###.",".#..#",".#..#",".#..#","##.##"],
    'i': ["..#..",".....",".##..","..#..","..#..","..#..",".###."],
    'j': ["...#.",".....","..##.","...#.","...#.","#..#.",".##.."],
    'k': ["##...",".#...",".#.#.",".##..",".#.#.",".#..#","##.##"],
    'l': [".##..","..#..","..#..","..#..","..#..","..#..",".###."],
    'm': [".....",".....","##.#.","#.#.#","#.#.#","#...#","#...#"],
    'n': [".....",".....","####.","#...#","#...#","#...#","##.##"],
    'o': [".....",".....",".###.","#...#","#...#","#...#",".###."],
    'p': [".....",".....","####.","#...#","####.","#....","###.."],
    'q': [".....",".....",".####","#...#",".####","....#","...##"],
    'r': [".....",".....","#.##.","##..#","#....","#....","###.."],
    's': [".....",".....",".###.","#....",".###.","....#","###.."],
    't': [".#...",".#...","####.",".#...",".#...",".#..#","..##."],
    'u': [".....",".....","#...#","#...#","#...#","#...#",".####"],
    'v': [".....",".....","#...#","#...#","#...#",".#.#.","..#.."],
    'w': [".....",".....","#...#","#...#","#.#.#","#.#.#",".#.#."],
    'x': [".....",".....","#...#",".#.#.","..#..",".#.#.","#...#"],
    'y': [".....",".....","#...#","#...#",".####","....#",".###."],
    'z': [".....",".....","#####","...#.","..#..",".#...","#####"],
    '{': ["..##.",".#...",".#...","#....",".#...",".#...","..##."],
    '|': ["..#..","..#..","..#..","..#..","..#..","..#..","..#.."],
    '}': [".##..","...#.","...#.","....#","...#.","...#.",".##.."],
    '~': [".....",".#.#.","##.##",".....",".....",".....","....."],
    '\x7f': ["#####",".###.","..#..",".....",".....",".....","....."],
}

def write_font():
    path = os.path.join(OUT_DIR, "font6x8.bin")
    out = bytearray()
    for code in range(0x20, 0x80):
        ch = chr(code)
        rows = FONT_5X7.get(ch, FONT_5X7[' '])
        for r in rows:
            val = 0
            for idx, c in enumerate(r):
                if c == '#':
                    val |= (0x80 >> idx)
            out.append(val)
        out.append(0)
    with open(path, "wb") as f:
        f.write(out)

# 3. 8x8 Status Icons (11 icons, 4bpp packed = 32 bytes each)
ICONS_8X8 = [
    # 0: Heart (unused in header now, kept for future)
    [
        [1,1,1,1,1,1,1,1],
        [1,5,5,1,1,5,5,1],
        [5,3,5,5,5,5,5,5],
        [5,5,5,5,5,5,5,5],
        [1,5,5,5,5,5,5,1],
        [1,1,5,5,5,5,1,1],
        [1,1,1,5,5,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 1: Gem
    [
        [1,1,1,7,7,1,1,1],
        [1,1,7,3,6,7,1,1],
        [1,7,3,7,6,6,7,1],
        [1,7,7,6,6,6,6,1],
        [1,1,6,6,6,6,1,1],
        [1,1,1,6,6,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 2: Sword (Weapon)
    [
        [1,1,1,1,1,1,3,3],
        [1,1,1,1,1,3,13,3],
        [1,1,1,1,3,13,3,1],
        [1,4,1,3,13,3,1,1],
        [1,1,4,13,3,1,1,1],
        [1,1,9,4,1,1,1,1],
        [1,9,1,1,4,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 3: Chestplate Armor (Shoulder pauldrons + cuirass!)
    [
        [1,13,13,1,1,13,13,1],
        [13,3,13,13,13,13,14,13],
        [13,13,13,3,13,14,14,13],
        [1,13,13,14,14,14,14,1],
        [1,1,13,14,4,14,1,1],
        [1,1,13,14,14,14,1,1],
        [1,1,14,14,14,14,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 4: Star
    [
        [1,1,1,4,4,1,1,1],
        [1,1,1,4,4,1,1,1],
        [4,4,4,3,4,4,4,1],
        [1,4,4,4,4,4,1,1],
        [1,1,4,4,4,1,1,1],
        [1,4,4,1,4,4,1,1],
        [4,4,1,1,1,4,4,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 5: Coin
    [
        [1,1,4,4,4,4,1,1],
        [1,4,3,4,4,9,4,1],
        [1,4,4,3,4,9,4,1],
        [1,4,4,3,4,9,4,1],
        [1,4,4,4,4,9,4,1],
        [1,1,4,9,9,4,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 6: Shield (Shield slot)
    [
        [1,1,7,14,14,7,1,1],
        [1,7,3,13,13,14,7,1],
        [1,14,13,7,7,13,14,1],
        [1,14,13,7,7,13,14,1],
        [1,7,14,13,13,14,7,1],
        [1,1,7,14,14,7,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 7: Key
    [
        [1,4,4,4,1,1,1,1],
        [4,3,1,4,1,1,1,1],
        [4,1,1,4,4,4,4,4],
        [1,4,4,4,1,4,1,4],
        [1,1,1,1,1,4,1,4],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 8: Torch
    [
        [1,1,1,3,4,1,1,1],
        [1,1,4,3,5,4,1,1],
        [1,1,5,4,4,5,1,1],
        [1,1,1,9,9,1,1,1],
        [1,1,1,9,10,1,1,1],
        [1,1,1,9,10,1,1,1],
        [1,1,1,10,10,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 9: Potion
    [
        [1,1,1,9,9,1,1,1],
        [1,1,1,13,13,1,1,1],
        [1,1,13,7,7,13,1,1],
        [1,13,7,3,5,5,13,1],
        [1,13,5,5,5,5,13,1],
        [1,13,5,5,5,5,13,1],
        [1,1,13,13,13,13,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 10: State Sparkle
    [
        [1,1,1,7,1,1,1,1],
        [1,1,1,7,1,1,1,1],
        [1,1,7,3,7,1,1,1],
        [7,7,3,3,3,7,7,1],
        [1,1,7,3,7,1,1,1],
        [1,1,1,7,1,1,1,1],
        [1,1,1,7,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 11: Shard Empty Socket
    [
        [1,1,1,2,2,1,1,1],
        [1,1,2,1,1,2,1,1],
        [1,2,1,14,1,1,2,1],
        [2,1,14,1,14,1,1,2],
        [2,1,1,14,1,1,1,2],
        [1,2,1,1,1,1,2,1],
        [1,1,2,1,1,2,1,1],
        [1,1,1,2,2,1,1,1],
    ],
    # 12: DAWN SHARD (Gold/Crimson)
    [
        [1,1,1,4,4,1,1,1],
        [1,1,4,3,4,4,1,1],
        [1,4,3,4,4,5,4,1],
        [4,3,4,4,5,5,4,4],
        [4,4,4,5,5,4,4,4],
        [1,4,5,5,4,4,4,1],
        [1,1,4,4,4,4,1,1],
        [1,1,1,4,4,1,1,1],
    ],
    # 13: NOON SHARD (Ivory/Ice/Gold)
    [
        [1,1,1,3,3,1,1,1],
        [1,1,3,3,7,3,1,1],
        [1,3,3,7,3,4,3,1],
        [3,3,7,3,3,4,4,3],
        [3,7,3,3,4,4,3,3],
        [1,3,4,4,4,3,3,1],
        [1,1,3,4,3,3,1,1],
        [1,1,1,3,3,1,1,1],
    ],
    # 14: DUSK SHARD (Ice/Cobalt)
    [
        [1,1,1,7,7,1,1,1],
        [1,1,7,3,6,7,1,1],
        [1,7,3,7,6,6,7,1],
        [7,3,7,6,6,6,6,7],
        [7,6,6,6,6,6,6,7],
        [1,7,6,6,6,6,7,1],
        [1,1,7,6,6,7,1,1],
        [1,1,1,7,7,1,1,1],
    ],
    # 15: Blank (Window BG color 1, for clearing status icon slots)
    [
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 16: POISON Status Icon (toxic skull/drop in crimson & swamp green)
    [
        [1,1,12,5,5,12,1,1],
        [1,12,5,3,5,5,12,1],
        [1,5,1,5,5,1,5,1],
        [1,5,1,5,5,1,5,1],
        [1,12,5,5,5,5,12,1],
        [1,1,12,1,5,1,12,1],
        [1,1,1,12,12,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
    # 17: WARD Buff Icon (glowing ice-blue aura shield)
    [
        [1,1,7,3,3,7,1,1],
        [1,7,3,7,7,3,7,1],
        [1,7,7,6,6,7,7,1],
        [1,7,6,3,3,6,7,1],
        [1,1,7,6,6,7,1,1],
        [1,1,1,7,7,1,1,1],
        [1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1],
    ],
]

def write_icons():
    path = os.path.join(OUT_DIR, "icons8x8.bin")
    out = bytearray()
    for icon in ICONS_8X8:
        out.extend(pack_4bpp_rows(icon, 8))
    with open(path, "wb") as f:
        f.write(out)

# 4. 12x12 Tiles (Dark-Fantasy Desolate / Ruined World)
def make_tile(fn):
    return [[fn(x, y) for x in range(12)] for y in range(12)]

def tile_grass(x, y):
    # Withered ashen moorland: dark navy-black base with subtle slate & dead moss flecks
    if (x == 2 and y == 3) or (x == 8 and y == 8):
        return 12
    if (x == 5 and y == 6) or (x == 10 and y == 2):
        return 10
    if (x + y * 3) % 7 == 0:
        return 2
    return 1

def tile_tree(x, y):
    # Dead / withered dark-fantasy pines & gnarled trees on dark moorland
    dx = x - 5.5
    dy = y - 4.3
    d2 = dx * dx + dy * dy
    if d2 <= 14.0:
        if y <= 3 and (x + y) % 2 == 0:
            return 2   # dim moonlight rim on withered canopy
        if y >= 6:
            return 1   # deep shadow
        return 12 if (x * 3 + y) % 3 == 0 else 2
    if d2 <= 21.0:
        return 1
    if 8 <= y <= 10 and 4 <= x <= 7:
        if x in (4, 7) or y == 10:
            return 1
        return 10 if x == 5 else 2
    return tile_grass(x, y)

def tile_water(x, y):
    # Abyssal dark water with dim midnight ripples
    if (y == 2 and 2 <= x <= 5) or (y == 7 and 7 <= x <= 10):
        return 6
    if (y == 3 and 3 <= x <= 4) or (y == 8 and 8 <= x <= 9):
        return 2
    if (x + y * 2) % 6 == 0:
        return 2
    return 1

def tile_bridge(x, y):
    # Weathered rotting timber bridge
    if y == 0 or y == 11:
        return 1
    if y in (1, 10):
        return 2
    if x in (0, 11) or x % 3 == 0:
        return 1
    if y == 2:
        return 9 if x % 3 == 1 else 10
    return 10

def tile_mountain(x, y):
    # Jagged obsidian / ashen crags
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    if y < 3 and (x < 3 or x > 8):
        return tile_grass(x, y)
    if x + y < 10:
        return 14 if (x + y < 6 and y < 3) else 2
    return 1 if (x + y) % 3 == 0 else 10

def tile_road(x, y):
    # Flat dark stone floor (low-contrast so corridors are unmistakably walkable)
    if (x == 0 and y == 0) or (x == 6 and y == 6):
        return 2
    if (x == 3 and y == 9) or (x == 9 and y == 3):
        return 2
    return 1

def tile_wall(x, y):
    # Solid raised dark-stone blocks with top bevel & crisp mortar
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    if y == 5 or y == 10:
        return 1
    if (y < 5 and x == 6) or (y > 5 and x == 1) or (y > 5 and x == 10):
        return 1
    if y in (1, 6):
        return 14  # top stone bevel highlight
    if y in (4, 9):
        return 2   # lower block shadow
    return 14 if (x % 2 == 0) else 2

def tile_door(x, y):
    # Heavy iron-bound dark wood door
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    if x in (1, 10) or y == 1:
        return 2
    if y in (4, 8):
        return 1
    if x == 8 and y == 6:
        return 4
    return 10 if x < 6 else 2

def tile_chest(x, y):
    if 2 <= x <= 9 and 3 <= y <= 9:
        if x in (2, 9) or y in (3, 9):
            return 1
        if y == 5:
            return 4 if x in (5, 6) else 1
        if y == 4 and x in (3, 4):
            return 3
        return 4 if y < 5 else 9
    return tile_grass(x, y)

def tile_monolith(x, y):
    if 3 <= x <= 8 and 1 <= y <= 10:
        if x in (3, 8) or y in (1, 10):
            return 1
        if x in (5, 6) and 4 <= y <= 7:
            return 7 if (y % 2 == 0) else 3
        return 14 if x < 6 else 2
    return tile_grass(x, y)

def tile_poison(x, y):
    if (x == 4 and y == 4) or (x == 8 and y == 7):
        return 5
    if (x == 5 and y == 4) or (x == 7 and y == 7):
        return 12
    if (x + y) % 4 == 0:
        return 12
    return 1

def tile_brazier(x, y):
    if 4 <= x <= 7 and 2 <= y <= 5:
        if x in (4, 7) and y == 2:
            return tile_grass(x, y)
        if y == 3 and x in (5, 6):
            return 3
        return 4 if (x + y) % 2 == 0 else 5
    if 3 <= x <= 8 and 6 <= y <= 10:
        if x in (3, 8) or y == 10:
            return 1
        return 14 if y == 6 else 2
    return tile_grass(x, y)

def tile_stairs(x, y):
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    step = y // 2
    if x > 1 + step:
        return 1
    return 14 if y % 2 == 0 else 2

def tile_stairs_up(x, y):
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    step = y // 2
    if x < 10 - step:
        return 13 if (x == 9 - step) else 14
    return 2 if y % 2 == 0 else 1

def tile_town_gate(x, y):
    # Abandoned / ruined dark-stone outpost gate
    if y <= 4:
        if x == 0 or x == 11 or y == 0:
            return tile_grass(x, y)
        if y == 1 and (x < 2 or x > 9):
            return tile_grass(x, y)
        return 5 if (x + y) % 2 == 0 else 10  # weathered dark crimson/rusted roof
    if x in (1, 10) or y == 11:
        return 1
    if x == 0 or x == 11:
        return tile_grass(x, y)
    if 4 <= x <= 7 and y >= 7:
        return 1  # empty dark archway
    return 14 if (x + y) % 2 == 0 else 2

def tile_counter(x, y):
    # Dusty abandoned wooden counter
    if y == 0 or y == 11:
        return 1
    if y in (1, 2):
        return 9 if x % 3 == 0 else 10
    if y == 3:
        return 1
    return 10 if x % 2 == 0 else 2

def tile_altar(x, y):
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    if 4 <= x <= 7 and 2 <= y <= 5:
        return 3 if (x in (5, 6) and y in (3, 4)) else 4
    if 2 <= x <= 9 and 6 <= y <= 10:
        return 14 if y == 6 else 2
    return 1

def tile_chest_open(x, y):
    if 2 <= x <= 9 and 4 <= y <= 9:
        if x in (2, 9) or y in (4, 9):
            return 1
        if y <= 6:
            return 1
        return 10
    return tile_road(x, y)

def tile_seal_rock(x, y):
    dx = x - 5.5
    dy = y - 5.5
    d2 = dx * dx + dy * dy
    if d2 <= 20:
        if (x in (5, 6) and 3 <= y <= 8) or (y in (5, 6) and 3 <= x <= 8):
            return 5
        return 2 if (x + y) % 2 == 0 else 10
    if d2 <= 28:
        return 1
    return tile_road(x, y)

def tile_boss_pedestal(x, y):
    if x == 0 or x == 11 or y == 0 or y == 11:
        return 1
    if 3 <= x <= 8 and 1 <= y <= 9:
        if x in (4, 7) and y == 3:
            return 5
        if x in (3, 8) or y in (1, 9):
            return 1
        return 14 if y < 5 else 2
    return 1

def tile_darkness(x, y):
    return 1

TILES = [
    tile_grass, tile_tree, tile_water, tile_bridge, tile_mountain,
    tile_road, tile_wall, tile_door, tile_chest, tile_monolith,
    tile_poison, tile_brazier, tile_stairs,
    tile_stairs_up, tile_town_gate, tile_counter, tile_altar,
    tile_chest_open, tile_seal_rock, tile_boss_pedestal, tile_darkness,
]

def write_tiles():
    path = os.path.join(OUT_DIR, "tiles12x12.bin")
    out = bytearray()
    for fn in TILES:
        out.extend(pack_4bpp_rows(make_tile(fn), 12))
    with open(path, "wb") as f:
        f.write(out)

# 5. Classic "THE HERO" 16x16 Sprite Mode 2 (3-layer multicolor: 4 dirs x 2 frames = 24 patterns = 768B)
# Layer A (top, outline & eyes): K = color 1 (dark navy-black)
# Layer B (body/face/boots):     B = color 6 (cobalt blue helm/armor), S = color 8 (skin), T = color 9 (boots)
# Layer C (accents/cape/gear):   G = color 4 (gold horns/crest), R = color 5 (crimson cape), W = color 3 (silver blade/trim), C = color 6 (blue cheek guard on skin rows)
HERO_FRAMES = [
    # 0: UP_F0 (back view: left foot forward, right hand holding upright silver sword)
    [
        "................",
        "................",
        "...KGKKKKKKGK...",
        "....KGBBBBGK....",
        "....KBBBBBBK.KW.",
        "....KBBBBBBK.KW.",
        "....KKBBBBKK.KW.",
        "...KBBBBBBBBKKW.",
        "...KBBBBBBBBKGGK",
        "...KRRRRRRRRKK..",
        "...KRRRRRRRRK...",
        "....KRRRRRRK....",
        "....KTTKKTTK....",
        "....KKK..KK.....",
        "................",
        "................",
    ],
    # 1: UP_F1 (back view: right foot forward, subtle sword bob)
    [
        "................",
        "................",
        "...KGKKKKKKGK...",
        "....KGBBBBGK....",
        "....KBBBBBBK....",
        "....KBBBBBBK.KW.",
        "....KKBBBBKK.KW.",
        "...KBBBBBBBBKKW.",
        "...KBBBBBBBBKGGK",
        "...KRRRRRRRRKK..",
        "...KRRRRRRRRK...",
        "....KRRRRRRK....",
        "....KTTKKTTK....",
        ".....KK..KKK....",
        "................",
        "................",
    ],
    # 2: DOWN_F0 (front view: left foot forward, upright silver sword + gold guard on right hand)
    [
        "................",
        "................",
        "...KGKKKKKKGK...",
        "....KGBGGBGK....",
        ".KW.KWWWWWWK....",
        ".KW.KKSSSSKK....",
        ".KW.KSKSSKSK....",
        ".KWKKBBBBBBK....",
        "KGGKBBBBBBBBK...",
        "..KKRBBBBBBBK...",
        "...KRBBBBBBKRK..",
        "....KRBBBBKRK...",
        "....KTTKKTTK....",
        "....KKK..KK.....",
        "................",
        "................",
    ],
    # 3: DOWN_F1 (front view: right foot forward, subtle sword bob)
    [
        "................",
        "................",
        "...KGKKKKKKGK...",
        "....KGBGGBGK....",
        "....KWWWWWWK....",
        ".KW.KKSSSSKK....",
        ".KW.KSKSSKSK....",
        ".KWKKBBBBBBK....",
        "KGGKBBBBBBBBK...",
        "..KKRBBBBBBBK...",
        "...KRBBBBBBKRK..",
        "....KRBBBBKRK...",
        "....KTTKKTTK....",
        ".....KK..KKK....",
        "................",
        "................",
    ],
    # 4: LEFT_F0 (sleek side profile: angled visor -> nose/eye -> tapered chin, slim torso, sword forward)
    [
        "................",
        "................",
        ".....KGKKKK.....",
        "....KGBBBBGK....",
        "...KWWWWBBBK....",
        "....KSKSSCCK....",
        ".....KSSCCK.....",
        ".....KBBBRRK....",
        "..KWWKBBBBBK....",
        "....KGBBGGBK....",
        ".....KBBBRRK....",
        ".....KBBBRRRK...",
        "....KTTK.KTTK...",
        "....KKK...KKK...",
        "................",
        "................",
    ],
    # 5: LEFT_F1 (sleek side profile: legs passing)
    [
        "................",
        "................",
        ".....KGKKKK.....",
        "....KGBBBBGK....",
        "...KWWWWBBBK....",
        "....KSKSSCCK....",
        ".....KSSCCK.....",
        ".....KBBBRRK....",
        "..KWWKBBBBBK....",
        "....KGBBGGBK....",
        ".....KBBBRRK....",
        ".....KBBBRRK....",
        "......KTTTK.....",
        "......KKKKK.....",
        "................",
        "................",
    ],
]

# 6, 7: RIGHT_F0, RIGHT_F1 = horizontal mirror of LEFT
for idx in (4, 5):
    HERO_FRAMES.append([row[::-1] for row in HERO_FRAMES[idx]])

LAYER_B_COLS = {'B': 6, 'S': 8, 'T': 9}
LAYER_C_COLS = {'G': 4, 'R': 5, 'W': 3, 'C': 6}

def build_hero_sprites():
    pat_bytes = bytearray()
    col_bytes = bytearray()
    for f_idx, frame in enumerate(HERO_FRAMES):
        pat_a = bytearray(32)
        pat_b = bytearray(32)
        pat_c = bytearray(32)
        col_a = bytearray(16)
        col_b = bytearray(16)
        col_c = bytearray(16)
        for y in range(16):
            bla = bra = blb = brb = blc = brc = 0
            b_set = set()
            c_set = set()
            cb = 6
            cc = 5
            for x in range(16):
                ch = frame[y][x]
                if ch == 'K':
                    if x < 8: bla |= (0x80 >> x)
                    else: bra |= (0x80 >> (x - 8))
                elif ch in LAYER_B_COLS:
                    if x < 8: blb |= (0x80 >> x)
                    else: brb |= (0x80 >> (x - 8))
                    cb = LAYER_B_COLS[ch]
                    b_set.add(cb)
                elif ch in LAYER_C_COLS:
                    if x < 8: blc |= (0x80 >> x)
                    else: brc |= (0x80 >> (x - 8))
                    cc = LAYER_C_COLS[ch]
                    c_set.add(cc)
            assert len(b_set) <= 1, f"Frame {f_idx} row {y}: Layer B color conflict {b_set}"
            assert len(c_set) <= 1, f"Frame {f_idx} row {y}: Layer C color conflict {c_set}"
            pat_a[y], pat_a[16 + y] = bla, bra
            pat_b[y], pat_b[16 + y] = blb, brb
            pat_c[y], pat_c[16 + y] = blc, brc
            col_a[y] = 1
            col_b[y] = cb
            col_c[y] = cc
        pat_bytes.extend(pat_a)
        pat_bytes.extend(pat_b)
        pat_bytes.extend(pat_c)
        col_bytes.extend(col_a)
        col_bytes.extend(col_b)
        col_bytes.extend(col_c)
    with open(os.path.join(OUT_DIR, "hero_pat.bin"), "wb") as f:
        f.write(pat_bytes)
    with open(os.path.join(OUT_DIR, "hero_col.bin"), "wb") as f:
        f.write(col_bytes)

def attr_tile(tile_id, attr):
    return ((attr & 3) << 6) | (tile_id & 0x3F)

def write_test_map():
    W, H = 32, 32
    m = [[attr_tile(0, 0) for _ in range(W)] for _ in range(H)]
    for i in range(W):
        m[0][i] = attr_tile(4, 1)
        m[H-1][i] = attr_tile(1, 1)
        m[i][0] = attr_tile(1, 1)
        m[i][W-1] = attr_tile(1, 1)
    for x in range(1, W - 1):
        m[12][x] = attr_tile(2, 1)
    m[12][15] = attr_tile(3, 0)
    m[12][16] = attr_tile(3, 0)
    for y in range(6, 23):
        m[y][15] = attr_tile(5, 0)
        m[y][16] = attr_tile(5, 0)
    for x in range(12, 20):
        m[3][x] = attr_tile(6, 1)
        m[6][x] = attr_tile(6, 1)
    for y in range(3, 7):
        m[y][12] = attr_tile(6, 1)
        m[y][19] = attr_tile(6, 1)
    m[6][15] = attr_tile(7, 3)
    m[5][15] = attr_tile(12, 3)
    for y in range(15, 21):
        for x in range(6, 11):
            if (x + y) % 2 == 0:
                m[y][x] = attr_tile(1, 1)
    for y in range(15, 19):
        for x in range(21, 25):
            m[y][x] = attr_tile(10, 2)
    m[17][13] = attr_tile(11, 3)
    m[17][18] = attr_tile(9, 3)
    m[19][13] = attr_tile(8, 3)

    out = bytearray()
    for row in m:
        out.extend(row)
    with open(os.path.join(OUT_DIR, "test_map.bin"), "wb") as f:
        f.write(out)

if __name__ == "__main__":
    write_palette()
    write_font()
    write_icons()
    write_tiles()
    build_hero_sprites()
    write_test_map()
    print("Generated all updated assets in", OUT_DIR)
