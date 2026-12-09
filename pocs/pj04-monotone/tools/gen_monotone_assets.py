#!/usr/bin/env python3
"""
Monotone (1-Bit) + Subtle Accent Color Asset Generator for PJ04 PoC (MSX2 SCREEN 5)
Zero external dependencies (Python stdlib struct + zlib only).

Reads TMS9918A 1-bit indexed PNG sheets from poc_monotone_pack/ and builds:
  - assets/palette.inc        (16-color V9938 RGB333 monotone-base + restrained accent palette)
  - assets/icons8x8.bin       (18 x 8x8 4bpp icons with object-specific color coding)
  - assets/tiles12x12.bin     (21 x 12x12 4bpp tiles with semantic color coding)
  - assets/hero_pat.bin       (16x16 Sprite Mode 2: 4-dir x 2-frame x 3-layer with L/R & Z-order)
  - assets/hero_col.bin       (16x16 Sprite Mode 2 per-line color tables)
  - assets/bg_*.bin           (5 x 160x148 monotone dithered battle backgrounds)
  - assets/mon_*.bin          (15 x 64x64/80x80/96x96 monsters from 32x_hexany_menagerie)
"""
import math
import os
import struct
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_DIR = os.path.join(ROOT_DIR, "poc_monotone_pack")
OUT_DIR = os.path.join(ROOT_DIR, "assets")
os.makedirs(OUT_DIR, exist_ok=True)


# =============================================================================
# 0. Zero-Dependency Indexed PNG Reader (ct=3, bd=8)
# =============================================================================
_PNG_CACHE = {}


def load_png_1bit(filename):
    """Returns (width, height, rows) where rows[y][x] is 0 (transparent) or 1 (lit)."""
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
    """Slices a tile_size x tile_size 1-bit matrix (values 0/1) from a 0px-packed sheet."""
    w, h, rows = load_png_1bit(filename)
    x0 = col * tile_size
    y0 = row * tile_size
    if x0 + tile_size > w or y0 + tile_size > h:
        raise IndexError(f"Tile ({col},{row}) out of bounds in {filename} ({w}x{h})")
    return [rows[y0 + dy][x0:x0 + tile_size] for dy in range(tile_size)]


def pack_4bpp_rows(rows, width):
    out = bytearray()
    for row in rows:
        for x in range(0, width, 2):
            p0 = row[x] & 0x0F
            p1 = row[x + 1] & 0x0F
            out.append((p0 << 4) | p1)
    return out


# =============================================================================
# 1. Monotone-Base + Restrained Accent V9938 16-Color Palette (RGB 0..7)
# =============================================================================
PALETTE = [
    (0, 0, 0),  # 0: Transparent
    (0, 0, 0),  # 1: Pure Black (Window BG / Void / Outline)
    (2, 2, 2),  # 2: Dark Gray (UI border / Floor texture / Battle BG ink)
    (7, 7, 7),  # 3: Pure White (Primary 1-bit Ink / Text / Landmarks / Helm)
    (7, 5, 2),  # 4: Warm Amber Gold (Chests / Keys / Altar / Brazier / Shield / UI labels)
    (6, 2, 2),  # 5: Muted Crimson (Boss Vortex / Poison / Hero Cloak / Heart / Potion)
    (2, 4, 6),  # 6: Steel Blue (Water / Hero Armor / Armor Icon)
    (5, 6, 7),  # 7: Ice Silver (Sword Blade / Monolith / Frame Accents / Magic)
    (7, 6, 5),  # 8: Warm Ivory (Hero Face)
    (5, 4, 2),  # 9: Weathered Wood / Bronze (Bridge / Door / Counter / Boots)
    (3, 2, 2),  # 10: Dark Umber (Seal Rock)
    (3, 5, 3),  # 11: Muted Sage Green (Forest Pines)
    (2, 4, 2),  # 12: Deep Moss Green (Toxic Mire)
    (5, 5, 5),  # 13: Stone Light Gray (Stone Brick Wall / Mountains)
    (3, 3, 4),  # 14: Slate Gray (Opened Chest / Dim Stone)
    (7, 7, 7),  # 15: Pure White (Reference)
]


def write_palette():
    path = os.path.join(OUT_DIR, "palette.inc")
    with open(path, "w") as f:
        f.write("; V9938 16-color Monotone + Restrained Accent Palette (RB, G)\n")
        f.write("PaletteData:\n")
        for i, (r, g, b) in enumerate(PALETTE):
            rb = ((r & 7) << 4) | (b & 7)
            gg = g & 7
            f.write(f"    db 0x{rb:02X}, 0x{gg:02X}  ; {i:2d}: RGB({r},{g},{b})\n")


# =============================================================================
# 2. 8x8 Color-Coded Status Icons (18 icons x 32B = 576B)
# =============================================================================
ICON_SPECS = [
    ("08x_toosday_bitrogue.png", 13, 5, 5),   # 0: Heart (Crimson)
    ("08x_font_ibm_cp437.png",    4, 0, 7),   # 1: Gem (Ice Silver)
    ("08x_toosday_bitrogue.png", 11, 7, 7),   # 2: Sword (Ice Silver)
    ("08x_toosday_bitrogue.png", 17, 9, 6),   # 3: Armor (Steel Blue)
    ("08x_toosday_bitrogue.png",  5, 5, 4),   # 4: Star / Sun (Gold)
    ("08x_toosday_bitrogue.png", 13, 9, 4),   # 5: Coin (Gold)
    ("08x_pixelhole_master.png",  0, 9, 4),   # 6: Shield (Gold)
    ("08x_toosday_bitrogue.png", 11, 5, 4),   # 7: Key (Gold)
    ("08x_toosday_bitrogue.png", 19, 5, 4),   # 8: Torch (Gold)
    ("08x_toosday_bitrogue.png", 13, 7, 5),   # 9: Potion (Crimson)
    ("08x_font_ibm_cp437.png",   15, 0, 7),   # 10: State Sparkle (Ice)
    ("08x_font_ibm_cp437.png",    9, 0, 2),   # 11: Shard Empty Socket (Dark Gray)
    ("08x_font_ibm_cp437.png",    4, 0, 4),   # 12: DAWN SHARD (Gold)
    ("08x_font_ibm_cp437.png",   15, 0, 3),   # 13: NOON SHARD (Pure White)
    ("08x_font_ibm_cp437.png",    6, 0, 7),   # 14: DUSK SHARD (Ice Silver)
    None,                                     # 15: Blank (BG color 1)
    ("08x_toosday_bitrogue.png",  9, 7, 5),   # 16: POISON Status (Crimson)
    ("08x_toosday_bitrogue.png",  9, 13, 7),  # 17: WARD Buff (Ice Silver)
]


def write_icons():
    path = os.path.join(OUT_DIR, "icons8x8.bin")
    out = bytearray()
    for spec in ICON_SPECS:
        if spec is None:
            rows = [[1] * 8 for _ in range(8)]
        else:
            fn, col, row, fg = spec
            bits = slice_tile(fn, 8, col, row)
            rows = [[fg if b else 1 for b in r] for r in bits]
        out.extend(pack_4bpp_rows(rows, 8))
    with open(path, "wb") as f:
        f.write(out)


# =============================================================================
# 3. 12x12 Color-Coded Map Tiles (21 tiles x 72B = 1,512B)
# =============================================================================
TILE_SPECS = [
    ("12x_urizen_onebit_v2d0_packed.png", 18,  5,  2),  # 0: grass (low-contrast dark gray)
    ("12x_urizen_onebit_v2d0_packed.png",  3,  8, 11),  # 1: tree (muted sage green)
    ("12x_urizen_onebit_v2d0_packed.png", 17,  6,  6),  # 2: water (steel blue ripples)
    ("12x_urizen_onebit_v2d0_packed.png",  0,  4,  9),  # 3: bridge (weathered wood)
    ("12x_urizen_onebit_v2d0_packed.png", 31, 13, 13),  # 4: mountain (stone light gray)
    ("12x_urizen_onebit_v2d0_packed.png",  0,  5,  2),  # 5: road / stone floor (dark gray)
    ("12x_urizen_onebit_v2d0_packed.png",  8,  3, 13),  # 6: wall (stone brick gray)
    ("12x_urizen_onebit_v2d0_packed.png", 10,  1,  9),  # 7: door (wood/bronze locked door)
    ("12x_urizen_onebit_v2d0_packed.png", 26, 19,  4),  # 8: chest closed (amber gold)
    ("12x_urizen_onebit_v2d0_packed.png", 26, 17,  7),  # 9: monolith (ice silver rune stone)
    ("12x_urizen_onebit_v2d0_packed.png", 15,  6, 12),  # 10: poison swamp (deep moss)
    ("12x_urizen_2bit_mono_packed.png",    4,  4,  4),  # 11: brazier (sacred gold flame)
    ("12x_urizen_onebit_v2d0_packed.png", 23,  0,  3),  # 12: stairs down (pure white)
    ("12x_urizen_onebit_v2d0_packed.png", 24,  0,  3),  # 13: stairs up (pure white)
    ("12x_urizen_onebit_v2d0_packed.png", 26,  2,  3),  # 14: town gate / keep (pure white)
    ("12x_urizen_onebit_v2d0_packed.png", 26,  5,  9),  # 15: shop counter (wood)
    ("12x_urizen_onebit_v2d0_packed.png", 26,  3,  4),  # 16: altar / shrine (gold)
    ("12x_urizen_onebit_v2d0_packed.png", 33, 19, 14),  # 17: chest open (dim slate gray)
    ("12x_urizen_onebit_v2d0_packed.png",  0, 13, 10),  # 18: seal rock (dark umber)
    ("12x_urizen_onebit_v2d0_packed.png", 28, 13,  5),  # 19: boss pedestal (crimson vortex)
    None,                                               # 20: darkness (pure black)
]


def write_tiles():
    path = os.path.join(OUT_DIR, "tiles12x12.bin")
    out = bytearray()
    for spec in TILE_SPECS:
        if spec is None:
            rows = [[1] * 12 for _ in range(12)]
        else:
            fn, col, row, fg = spec
            bits = slice_tile(fn, 12, col, row)
            rows = [[fg if b else 1 for b in r] for r in bits]
        out.extend(pack_4bpp_rows(rows, 12))
    with open(path, "wb") as f:
        f.write(out)


# =============================================================================
# 4. 16x16 Hero Sprite Mode 2 (4 dirs x 2 frames x 3 layers)
#    Based on Kenney 1-bit Knight (28, 0):
#      - Hero's RIGHT hand holds the SHIELD.
#      - Hero's LEFT  hand holds the SWORD.
#    Strict 3D handedness & front/back Z-order consistency across all 4 dirs:
#      - DOWN  (Front): Shield on viewer-LEFT (in front of body), Sword on viewer-RIGHT.
#      - UP    (Back):  Mirrored L/R -> Sword on viewer-LEFT (behind body),
#                       Shield on viewer-RIGHT (partially occluded behind back/cloak!).
#      - LEFT  (Side):  Left hand (Sword) in FRONT of body, Right hand (Shield) peeks BEHIND.
#      - RIGHT (Side):  Right hand (Shield) in FRONT of body, Left hand (Sword) peeks BEHIND.
#
#    Layer A (Color 1 = Black): Auto-generated 1px outer silhouette outline.
#    Layer B (Body):  H=White Helm(3), F=Ivory Face(8), A=Steel Armor(6),
#                     C=Crimson Cloak(5), T=Wood Boots(9)
#    Layer C (Gear):  W=Ice Silver Sword Blade(7), G=Gold Shield & Hilt(4)
# =============================================================================
LAYER_B_COLS = {"H": 3, "F": 8, "A": 6, "C": 5, "T": 9}
LAYER_C_COLS = {"W": 7, "G": 4}

HERO_ART = [
    # 0: UP_F0 (Back view: L/R mirrored! Sword on viewer-LEFT behind shoulder,
    #           Crimson Cloak + Armor in FRONT, Shield partially occluded on viewer-RIGHT)
    [
        "................",
        "......HHHH......",
        "..W..HHHHHH.....",
        "..W..HHHHHH.....",
        "..W..AAAAAA.....",
        "..W..AAAAAA.....",
        "..W...AAAA......",
        "..W.............",
        ".GGG.CCCCCCGGG..",
        "..G..CCCCCC..G..",
        ".....CCCCCC.GG..",
        ".....CCCCCC.GG..",
        ".....CCCCCC..G..",
        ".....TT..TTGG...",
        ".....TT...T.....",
        "................",
    ],
    # 1: UP_F1 (Back view walk step 2: feet alternate, subtle weapon/shield bob)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH.....",
        "..W..HHHHHH.....",
        "..W..AAAAAA.....",
        "..W..AAAAAA.....",
        "..W...AAAA......",
        "..W.............",
        ".GGG.CCCCCCGGG..",
        "..G..CCCCCC..G..",
        ".....CCCCCC.GG..",
        ".....CCCCCC.GG..",
        ".....CCCCCC..G..",
        ".....TT..TTGG...",
        "......T..TT.....",
        "................",
    ],
    # 2: DOWN_F0 (Front view from Kenney 28,0: Shield on viewer-LEFT in front of body,
    #             Sword upright on viewer-RIGHT)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH..W..",
        ".....HHHHHH..W..",
        ".....F....F..W..",
        ".....FF..FF..W..",
        ".....FF..FF..W..",
        ".............W..",
        ".GGGGGG.AAAA.G..",
        ".G....G.AAA.GGG.",
        ".G.GG.G..AA..G..",
        ".G.GG.G.AAA.....",
        ".G.GG.G...AA....",
        ".G....G...TT....",
        "..GGGG....TT....",
        "................",
    ],
    # 3: DOWN_F1 (Front view walk step 2: sword bob + leg shift)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH.....",
        ".....HHHHHH..W..",
        ".....F....F..W..",
        ".....FF..FF..W..",
        ".....FF..FF..W..",
        ".............W..",
        ".GGGGGG.AAAA.G..",
        ".G....G.AAA.GGG.",
        ".G.GG.G..AA..G..",
        ".G.GG.G.AAA.....",
        ".G.GG.G..AA.....",
        ".G....G..TT.....",
        "..GGGG...TT.....",
        "................",
    ],
    # 4: LEFT_F0 (Facing LEFT: Left-hand Sword in FRONT on left, Right-hand Shield peeks BEHIND)
    [
        "................",
        "......HHHH......",
        "..W..HHHHHH.....",
        "..W..HHHHHH.....",
        "..W..F..WWW.....",
        "..W..FF.WWW.....",
        "..W...FFWW......",
        "..W.............",
        ".GGG.AAAAAGG....",
        "..G..AAAAA.G....",
        "....AAAAAA.G....",
        ".....AAAAAGG....",
        ".....AA..AA.....",
        "....TT....TT....",
        "....TT....TT....",
        "................",
    ],
    # 5: LEFT_F1 (Facing LEFT walk step 2: legs passing)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH.....",
        "..W..HHHHHH.....",
        "..W..F..WWW.....",
        "..W..FF.WWW.....",
        "..W...FFWW......",
        "..W.............",
        ".GGG.AAAAAGG....",
        "..G..AAAAA.G....",
        "....AAAAAA.G....",
        ".....AAAAAGG....",
        "......AAAA......",
        "......TTTT......",
        "......TTTT......",
        "................",
    ],
    # 6: RIGHT_F0 (Facing RIGHT: Right-hand Shield in FRONT covering torso,
    #              Left-hand Sword peeks from BEHIND on the right)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH..W..",
        ".....HHHHHH..W..",
        ".....WWW..F..W..",
        ".....WWW.FF..W..",
        "......WWFF...W..",
        ".............W..",
        "....GGGGGGAA.G..",
        "....G....GAA.G..",
        "....G.GG.GAA....",
        "....G.GG.GAA....",
        "....G....GAA....",
        "....TGGGG..TT...",
        "....TT.....TT...",
        "................",
    ],
    # 7: RIGHT_F1 (Facing RIGHT walk step 2: legs passing)
    [
        "................",
        "......HHHH......",
        ".....HHHHHH.....",
        ".....HHHHHH..W..",
        ".....WWW..F..W..",
        ".....WWW.FF..W..",
        "......WWFF...W..",
        ".............W..",
        "....GGGGGGAA.G..",
        "....G....GAA.G..",
        "....G.GG.GAA....",
        "....G.GG.GAA....",
        "....G....GAA....",
        ".....GGGG.TT....",
        "......TT..TT....",
        "................",
    ],
]


def pack_sprite_16x16(grid):
    pat = bytearray(32)
    for y in range(16):
        bl = br = 0
        for x in range(8):
            if grid[y][x]:
                bl |= 0x80 >> x
        for x in range(8):
            if grid[y][8 + x]:
                br |= 0x80 >> x
        pat[y] = bl
        pat[16 + y] = br
    return pat


def build_hero_sprites():
    pat_bytes = bytearray()
    col_bytes = bytearray()
    for f_idx, frame in enumerate(HERO_ART):
        # Compute union mask for automatic 1px black outline
        union = [[1 if frame[y][x] != "." else 0 for x in range(16)] for y in range(16)]
        outline = [[0] * 16 for _ in range(16)]
        for y in range(16):
            for x in range(16):
                if union[y][x] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < 16 and 0 <= ny < 16 and union[ny][nx] == 1:
                            outline[y][x] = 1
                            break

        grid_b = [[0] * 16 for _ in range(16)]
        grid_c = [[0] * 16 for _ in range(16)]
        col_a = bytearray([1] * 16)
        col_b = bytearray(16)
        col_c = bytearray(16)

        for y in range(16):
            b_set = set()
            c_set = set()
            cb = 6
            cc = 4
            for x in range(16):
                ch = frame[y][x]
                if ch in LAYER_B_COLS:
                    grid_b[y][x] = 1
                    cb = LAYER_B_COLS[ch]
                    b_set.add(cb)
                elif ch in LAYER_C_COLS:
                    grid_c[y][x] = 1
                    cc = LAYER_C_COLS[ch]
                    c_set.add(cc)
            if len(b_set) > 1:
                raise AssertionError(f"Frame {f_idx} row {y}: Layer B color conflict {b_set}")
            if len(c_set) > 1:
                raise AssertionError(f"Frame {f_idx} row {y}: Layer C color conflict {c_set}")
            col_b[y] = cb if b_set else 0
            col_c[y] = cc if c_set else 0

        # Layer A: Black outline (top priority)
        pat_bytes.extend(pack_sprite_16x16(outline))
        col_bytes.extend(col_a)
        # Layer B: Body (helm / face / armor / cloak / boots)
        pat_bytes.extend(pack_sprite_16x16(grid_b))
        col_bytes.extend(col_b)
        # Layer C: Gear (silver sword blade / gold shield & hilt)
        pat_bytes.extend(pack_sprite_16x16(grid_c))
        col_bytes.extend(col_c)

    with open(os.path.join(OUT_DIR, "hero_pat.bin"), "wb") as f:
        f.write(pat_bytes)
    with open(os.path.join(OUT_DIR, "hero_col.bin"), "wb") as f:
        f.write(col_bytes)


# =============================================================================
# 5. Monotone Battle Backgrounds (160x148 4bpp = 11,840B each)
# =============================================================================
def save_4bpp(name, rows, w):
    with open(os.path.join(OUT_DIR, name), "wb") as f:
        f.write(pack_4bpp_rows(rows, w))


def gen_battle_backgrounds():
    W, H = 160, 148

    # 1. Plains
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 60:
                c = 2 if ((x * 37 + y * 19) % 181 == 0) else 1
            elif y < 92:
                h = min(60 + int(12 * math.sin(x * 0.055)), 66 + int(9 * math.cos(x * 0.08 + 1.0)))
                c = 2 if (y == h or (y > h and (x + y) % 6 == 0)) else 1
            else:
                c = 2 if (y == 92 or (y > 96 and (x + y * 3) % 8 == 0)) else 1
            rows[y][x] = c
    save_4bpp("bg_plains.bin", rows, W)

    # 2. Dungeon
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                if x < 18 or x >= 142:
                    c = 2 if (y % 12 == 0 or (x + (y // 12) * 6) % 12 == 0) else 1
                else:
                    dx, dy = (x - 80) / 62.0, (y - 44) / 40.0
                    if y < 44 and dx * dx + dy * dy > 1.0:
                        c = 2 if ((x + y) % 4 == 0) else 1
                    else:
                        c = 2 if ((y % 14 == 0 or (x + (y // 14) * 7) % 18 == 0) and (x + y) % 3 == 0) else 1
            else:
                c = 2 if ((y - 104) % 12 == 0 or (x + y * 2) % 13 == 0) else 1
            rows[y][x] = c
    save_4bpp("bg_dungeon.bin", rows, W)

    # 3. Cavern
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            ceil_h = 20 + int(11 * math.sin(x * 0.14)) + int(6 * math.cos(x * 0.31))
            if y < ceil_h:
                c = 2 if ((x + y) % 3 == 0) else 1
            elif y < 106:
                c = 2 if ((x < 16 or x > 143) and (x + y) % 3 == 0) else 1
            else:
                c = 2 if ((x + y * 2) % 7 == 0) else 1
            rows[y][x] = c
    save_4bpp("bg_cavern.bin", rows, W)

    # 4. Tower
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                if 54 <= x <= 106 and 20 <= y <= 84:
                    c = 2 if (x in (54, 106, 80) or y in (20, 84, 50)) else 1
                else:
                    c = 2 if ((y % 16 == 0 or (x + (y // 16) * 8) % 20 == 0) and (x + y) % 3 == 0) else 1
            else:
                sq = ((x // 16) + ((y - 104) // 10)) % 2
                c = 2 if (sq == 0 and (x + y) % 3 == 0) else 1
            rows[y][x] = c
    save_4bpp("bg_tower.bin", rows, W)

    # 5. Citadel (Crimson-tinted eclipse ring on pure black)
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                dx, dy = (x - 80) / 36.0, (y - 46) / 36.0
                d2 = dx * dx + dy * dy
                if 0.72 <= d2 <= 1.0:
                    c = 5 if ((x + y) % 3 == 0) else 1
                elif x < 20 or x >= 140:
                    c = 2 if (x % 6 == 0 and (x + y) % 2 == 0) else 1
                else:
                    c = 1
            else:
                c = 2 if (((x // 12 + y // 8) % 2 == 0) and (x + y) % 4 == 0) else 1
            rows[y][x] = c
    save_4bpp("bg_citadel.bin", rows, W)


# =============================================================================
# 6. 15 Battle Monsters from 32x_hexany_menagerie_packed.png
#    Restrained thematic tinting while keeping pure 1-bit sharpness + 1px black outline.
# =============================================================================
MONSTER_SPECS = [
    # (output_filename, target_size, col, row, ink_color)
    ("mon_slime.bin",     64, 6, 2, 7),   # 0: Slime (Ice Silver)
    ("mon_wolf.bin",      64, 1, 3, 3),   # 1: Dire Wolf (Pure White)
    ("mon_skel.bin",      80, 4, 2, 3),   # 2: Skeleton (Bone White)
    ("mon_lurker.bin",    80, 0, 2, 11),  # 3: Bog Lurker (Muted Sage)
    ("mon_warden.bin",    96, 7, 1, 13),  # 4: Stone Warden (Stone Light)
    ("mon_bat.bin",       64, 6, 1, 3),   # 5: Cave Bat (White)
    ("mon_wisp.bin",      64, 1, 1, 4),   # 6: Wisp (Amber Flame)
    ("mon_golem.bin",     80, 0, 1, 13),  # 7: Iron Golem (Stone Light)
    ("mon_dknight.bin",   80, 3, 3, 7),   # 8: Dark Knight (Ice Steel)
    ("mon_wyrm.bin",      96, 4, 0, 4),   # 9: Cinder Wyrm (Amber Gold)
    ("mon_witch.bin",     96, 2, 2, 7),   # 10: Mirage Witch (Ice Silver)
    ("mon_cryptlord.bin", 96, 0, 3, 3),   # 11: Crypt Lord (Bone White)
    ("mon_fiend.bin",     80, 1, 2, 5),   # 12: Shadow Fiend (Crimson)
    ("mon_wyvern.bin",    80, 3, 0, 7),   # 13: Void Wyvern (Ice Silver)
    ("mon_malakor.bin",   96, 5, 3, 3),   # 14: Eclipse Lord Malakor (Pure White)
]


def add_outline_4bpp(rows, outline_col=1):
    h, w = len(rows), len(rows[0])
    src = [r[:] for r in rows]
    for y in range(h):
        for x in range(w):
            if src[y][x] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[ny][nx] != 0:
                        rows[y][x] = outline_col
                        break


def gen_monsters():
    sheet = "32x_hexany_menagerie_packed.png"
    for out_name, target_sz, col, row, ink in MONSTER_SPECS:
        src = slice_tile(sheet, 32, col, row)
        if target_sz == 64:
            scale, pad = 2, 0
        elif target_sz == 80:
            scale, pad = 2, 8
        elif target_sz == 96:
            scale, pad = 3, 0
        else:
            raise ValueError(f"Unsupported monster size: {target_sz}")

        rows = [[0] * target_sz for _ in range(target_sz)]
        for sy in range(32):
            for sx in range(32):
                if src[sy][sx]:
                    for dy in range(scale):
                        for dx in range(scale):
                            rows[pad + sy * scale + dy][pad + sx * scale + dx] = ink
        add_outline_4bpp(rows, outline_col=1)
        save_4bpp(out_name, rows, target_sz)


if __name__ == "__main__":
    write_palette()
    write_icons()
    write_tiles()
    build_hero_sprites()
    gen_battle_backgrounds()
    gen_monsters()
    print("Generated all PJ04 Monotone + Accent PoC assets in", OUT_DIR)
