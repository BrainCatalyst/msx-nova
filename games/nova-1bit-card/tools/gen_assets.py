#!/usr/bin/env python3
"""
NOVA: CRIMSON ECLIPSE — MSX1 1-bit + Red Gothic Tarot Asset Generator
Generates:
  - 8x8 Crisp 1-bit Font (0x20..0x5F, 64 glyphs)
  - 8x8 Attribute & Skill/Trait Icons (0x01..0x1F, 31 glyphs)
  - 8x8 Ornate Gothic Tarot Frame Tiles (10 tiles = 80B: tarot_frame.bin)
  - 16x16 Hardware Sprites (cursor corners, slash, burst)
  - 29 unique 32x32 Woodcut Tarot Scene Portraits (144B each = 4,176B)
  - Full-card TMS9918A-accurate contact sheet PNG (build/preview_cards.png)
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_DIR = os.path.join(ROOT, "build")
os.makedirs(BUILD_DIR, exist_ok=True)

TMS_PALETTE = {
    0x0: (0, 0, 0),
    0x1: (0, 0, 0),       # Black
    0x6: (184, 52, 48),   # Dark Red
    0x8: (224, 64, 56),   # Medium Red
    0x9: (255, 112, 104), # Light Red
    0xF: (248, 248, 248), # White
}

def write_png(path, width, height, rgb_bytes):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))

# ---------------------------------------------------------------------------
# 1. 8x8 Crisp 1-bit Font (ASCII 0x20..0x5F)
# ---------------------------------------------------------------------------
FONT_5X7 = {
    ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00],
    '!': [0x18,0x18,0x18,0x18,0x18,0x00,0x18,0x00],
    '"': [0x36,0x36,0x24,0x00,0x00,0x00,0x00,0x00],
    '#': [0x36,0x7F,0x36,0x36,0x7F,0x36,0x00,0x00],
    '$': [0x18,0x3E,0x58,0x3C,0x1A,0x7C,0x18,0x00],
    '%': [0x62,0x64,0x08,0x10,0x26,0x46,0x00,0x00],
    '&': [0x30,0x48,0x30,0x54,0x48,0x34,0x00,0x00],
    "'": [0x18,0x18,0x10,0x00,0x00,0x00,0x00,0x00],
    '(': [0x0C,0x18,0x30,0x30,0x30,0x18,0x0C,0x00],
    ')': [0x30,0x18,0x0C,0x0C,0x0C,0x18,0x30,0x00],
    '*': [0x00,0x54,0x38,0x7C,0x38,0x54,0x00,0x00],
    '+': [0x00,0x18,0x18,0x7E,0x18,0x18,0x00,0x00],
    ',': [0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x30],
    '-': [0x00,0x00,0x00,0x7E,0x00,0x00,0x00,0x00],
    '.': [0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x00],
    '/': [0x06,0x0C,0x18,0x30,0x60,0x40,0x00,0x00],
    '0': [0x3C,0x66,0x6E,0x76,0x66,0x66,0x3C,0x00],
    '1': [0x18,0x38,0x18,0x18,0x18,0x18,0x7E,0x00],
    '2': [0x3C,0x66,0x06,0x1C,0x30,0x60,0x7E,0x00],
    '3': [0x3C,0x66,0x06,0x1C,0x06,0x66,0x3C,0x00],
    '4': [0x0C,0x1C,0x3C,0x6C,0x7E,0x0C,0x0C,0x00],
    '5': [0x7E,0x60,0x7C,0x06,0x06,0x66,0x3C,0x00],
    '6': [0x3C,0x60,0x7C,0x66,0x66,0x66,0x3C,0x00],
    '7': [0x7E,0x66,0x0C,0x18,0x18,0x18,0x18,0x00],
    '8': [0x3C,0x66,0x66,0x3C,0x66,0x66,0x3C,0x00],
    '9': [0x3C,0x66,0x66,0x3E,0x06,0x0C,0x38,0x00],
    ':': [0x00,0x18,0x18,0x00,0x18,0x18,0x00,0x00],
    ';': [0x00,0x18,0x18,0x00,0x18,0x18,0x30,0x00],
    '<': [0x0C,0x18,0x30,0x60,0x30,0x18,0x0C,0x00],
    '=': [0x00,0x00,0x7E,0x00,0x7E,0x00,0x00,0x00],
    '>': [0x30,0x18,0x0C,0x06,0x0C,0x18,0x30,0x00],
    '?': [0x3C,0x66,0x06,0x1C,0x18,0x00,0x18,0x00],
    '@': [0x3C,0x66,0x6E,0x6A,0x6E,0x60,0x3C,0x00],
    'A': [0x18,0x3C,0x66,0x66,0x7E,0x66,0x66,0x00],
    'B': [0x7C,0x66,0x66,0x7C,0x66,0x66,0x7C,0x00],
    'C': [0x3C,0x66,0x60,0x60,0x60,0x66,0x3C,0x00],
    'D': [0x78,0x6C,0x66,0x66,0x66,0x6C,0x78,0x00],
    'E': [0x7E,0x60,0x60,0x78,0x60,0x60,0x7E,0x00],
    'F': [0x7E,0x60,0x60,0x78,0x60,0x60,0x60,0x00],
    'G': [0x3C,0x66,0x60,0x6E,0x66,0x66,0x3E,0x00],
    'H': [0x66,0x66,0x66,0x7E,0x66,0x66,0x66,0x00],
    'I': [0x3C,0x18,0x18,0x18,0x18,0x18,0x3C,0x00],
    'J': [0x1E,0x0C,0x0C,0x0C,0x6C,0x6C,0x38,0x00],
    'K': [0x66,0x6C,0x78,0x70,0x78,0x6C,0x66,0x00],
    'L': [0x60,0x60,0x60,0x60,0x60,0x60,0x7E,0x00],
    'M': [0x63,0x77,0x7F,0x6B,0x63,0x63,0x63,0x00],
    'N': [0x66,0x76,0x7E,0x7E,0x6E,0x66,0x66,0x00],
    'O': [0x3C,0x66,0x66,0x66,0x66,0x66,0x3C,0x00],
    'P': [0x7C,0x66,0x66,0x7C,0x60,0x60,0x60,0x00],
    'Q': [0x3C,0x66,0x66,0x66,0x6A,0x6C,0x36,0x00],
    'R': [0x7C,0x66,0x66,0x7C,0x6C,0x66,0x66,0x00],
    'S': [0x3C,0x66,0x60,0x3C,0x06,0x66,0x3C,0x00],
    'T': [0x7E,0x18,0x18,0x18,0x18,0x18,0x18,0x00],
    'U': [0x66,0x66,0x66,0x66,0x66,0x66,0x3C,0x00],
    'V': [0x66,0x66,0x66,0x66,0x66,0x3C,0x18,0x00],
    'W': [0x63,0x63,0x63,0x6B,0x7F,0x77,0x63,0x00],
    'X': [0x66,0x66,0x3C,0x18,0x3C,0x66,0x66,0x00],
    'Y': [0x66,0x66,0x66,0x3C,0x18,0x18,0x18,0x00],
    'Z': [0x7E,0x06,0x0C,0x18,0x30,0x60,0x7E,0x00],
    '[': [0x3C,0x30,0x30,0x30,0x30,0x30,0x3C,0x00],
    '\\':[0x40,0x60,0x30,0x18,0x0C,0x06,0x00,0x00],
    ']': [0x3C,0x0C,0x0C,0x0C,0x0C,0x0C,0x3C,0x00],
    '^': [0x18,0x3C,0x66,0x00,0x00,0x00,0x00,0x00],
    '_': [0x00,0x00,0x00,0x00,0x00,0x00,0x7E,0x00],
}

# ---------------------------------------------------------------------------
# 2. Attribute & Skill/Trait Icons (Tile 0x01..0x1F, 7px tall crisp glyphs)
# ---------------------------------------------------------------------------
UI_ICONS = {
    # Attribute Icons (Top-Left of Tarot Card)
    0x01: [0x00,0x36,0x7F,0x7F,0x3E,0x1C,0x08,0x00], # 1: Heart (Life/Heal)
    0x02: [0x04,0x0C,0x18,0x50,0x30,0x58,0x84,0x00], # 2: Sword (Steel/Weapon)
    0x03: [0x18,0x3C,0x7E,0x7E,0x3C,0x18,0x00,0x00], # 3: Diamond (Soul/Bonus)
    0x04: [0x3C,0x7E,0x5A,0x7E,0x3C,0x24,0x00,0x00], # 4: Skull (Blight/Enemy)
    0x05: [0x42,0x66,0x7E,0x7E,0x3C,0x7E,0x00,0x00], # 5: Crown (Boss/Arcana)
    0x06: [0x18,0x3C,0x18,0x3C,0x7E,0x7E,0x3C,0x00], # 6: Vial (Alchemy/Potion)
    0x07: [0x10,0x38,0x10,0x54,0x7C,0x54,0x10,0x00], # 7: Thorn (Trap/Hazard)
    0x08: [0x3C,0x42,0x99,0xA5,0x99,0x42,0x3C,0x00], # 8: Eye/Orb (Curse)
    0x09: [0x3C,0x42,0x42,0x7E,0x7E,0x66,0x7E,0x00], # 9: Lock (Impassable)
    0x0A: [0x1C,0x38,0x70,0x70,0x70,0x38,0x1C,0x00], # 10: Crescent Moon (Arcane/NOVA)
    0x0B: [0x18,0x3C,0x7E,0x5A,0x7E,0x3C,0x18,0x00], # 11: Relic/Sunburst (Shrine)
    # Skill / Trait Icons (Top-Center of Tarot Card)
    0x0C: [0x18,0x18,0x3C,0x3C,0x7E,0x7E,0x3C,0x00], # 12: Blood Drop (Cursed/Drain)
    0x0D: [0x7E,0x3C,0x18,0x18,0x3C,0x7E,0x00,0x00], # 13: Hourglass (Countdown/Toggle)
    0x0E: [0x10,0x10,0x54,0x38,0x54,0x10,0x10,0x00], # 14: Spark/Star (Pure/Arcane)
    0x0F: [0x18,0x3C,0x38,0x7C,0x7E,0x3C,0x18,0x00], # 15: Flame (Ember/Blast)
    0x10: [0x38,0x44,0x54,0x44,0x38,0x10,0x10,0x00], # 16: Staff/Pact
    0x11: [0xAA,0x55,0xAA,0x55,0xAA,0x55,0xAA,0x55], # 17: Dither 50%
    0x12: [0x00,0x00,0x00,0x00,0x00,0x00,0x00,0xFF], # 18: Bottom underline
    0x13: [0xFF,0x00,0x00,0x00,0x00,0x00,0x00,0x00], # 19: Top overline
}

# ---------------------------------------------------------------------------
# 3. Ornate Gothic Tarot Frame Tiles (10 tiles * 8 bytes = 80 bytes)
#    0: TL corner rosette      1: Top filigree bar       2: TR corner rosette
#    3: Left carved pillar     4: Right carved pillar
#    5: Left ribbon tail       6: Right ribbon tail
#    7: BL corner rosette      8: Bot filigree bar       9: BR corner rosette
# ---------------------------------------------------------------------------
TAROT_FRAME = [
    # 0: TL corner rosette (1px black gutter at x=0, ornate corner diamond)
    [0x7F, 0x40, 0x5D, 0x55, 0x5D, 0x40, 0x5C, 0x54],
    # 1: Top filigree bar (double hairline)
    [0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    # 2: TR corner rosette (1px black gutter at x=7)
    [0xFE, 0x02, 0xBA, 0xAA, 0xBA, 0x02, 0x3A, 0x2A],
    # 3: Left carved gothic pillar (x=1 outer rail, x=3..5 ornate diamond vine)
    [0x54, 0x48, 0x54, 0x5C, 0x54, 0x48, 0x54, 0x40],
    # 4: Right carved gothic pillar (mirrored)
    [0x2A, 0x12, 0x2A, 0x3A, 0x2A, 0x12, 0x2A, 0x02],
    # 5: Left nameplate ribbon tail (connects pillar to inverted banner)
    [0x54, 0x47, 0x4F, 0x47, 0x4F, 0x47, 0x4F, 0x40],
    # 6: Right nameplate ribbon tail (mirrored)
    [0x2A, 0xE2, 0xF2, 0xE2, 0xF2, 0xE2, 0xF2, 0x02],
    # 7: BL corner rosette
    [0x54, 0x5C, 0x40, 0x5D, 0x55, 0x5D, 0x7F, 0x00],
    # 8: Bottom filigree rail with gothic diamond studs
    [0x00, 0x18, 0x3C, 0xFF, 0x3C, 0x18, 0xFF, 0x00],
    # 9: BR corner rosette
    [0x2A, 0x3A, 0x02, 0xBA, 0xAA, 0xBA, 0xFE, 0x00],
]

# ---------------------------------------------------------------------------
# 4. 16x16 Hardware Sprites
# ---------------------------------------------------------------------------
def pack_sprite_16x16(rows_16):
    out = bytearray(32)
    for y in range(8):
        b_tl = b_tr = b_bl = b_br = 0
        for x in range(8):
            if rows_16[y][x] != '.':     b_tl |= (0x80 >> x)
            if rows_16[y][x+8] != '.':   b_tr |= (0x80 >> x)
            if rows_16[y+8][x] != '.':   b_bl |= (0x80 >> x)
            if rows_16[y+8][x+8] != '.': b_br |= (0x80 >> x)
        out[y]      = b_tl
        out[y + 8]  = b_bl
        out[y + 16] = b_tr
        out[y + 24] = b_br
    return bytes(out)

SPR_CUR_TL = pack_sprite_16x16([
    "########........","########........","##..............","##..............",
    "##..............","##..............","##..............","##..............",
    "................","................","................","................",
    "................","................","................","................",
])
SPR_CUR_TR = pack_sprite_16x16([
    "........########","........########","..............##","..............##",
    "..............##","..............##","..............##","..............##",
    "................","................","................","................",
    "................","................","................","................",
])
SPR_CUR_BL = pack_sprite_16x16([
    "................","................","................","................",
    "................","................","................","................",
    "##..............","##..............","##..............","##..............",
    "##..............","##..............","########........","########........",
])
SPR_CUR_BR = pack_sprite_16x16([
    "................","................","................","................",
    "................","................","................","................",
    "..............##","..............##","..............##","..............##",
    "..............##","..............##","........########","........########",
])
SPR_SLASH_0 = pack_sprite_16x16([
    ".............###","............###.","...........###..","..........###...",
    ".........###....","........###.....",".......###......","......###.......",
    ".....###........","....###.........","...###..........","..###...........",
    ".###............","###.............","##..............","#...............",
])
SPR_SLASH_1 = pack_sprite_16x16([
    "###.............",".###............","..###...........","...###..........",
    "....###.........",".....###........","......###.......",".......###......",
    "........###.....",".........###....","..........###...","...........###..",
    "............###.",".............###","..............##","...............#",
])
SPR_BURST = pack_sprite_16x16([
    ".......##.......","....#..##..#....",".....#.##.#.....","..#...####...#..",
    "...##.####.##...",".....######.....","###.########.###","################",
    "################","###.########.###",".....######.....","...##.####.##...",
    "..#...####...#..",".....#.##.#.....","....#..##..#....",".......##.......",
])

# ---------------------------------------------------------------------------
# 5. 32x32 Woodcut Gothic Tarot Scene Portraits
#    Every portrait includes an atmospheric woodcut backdrop (gothic arch,
#    starry sky, pillars, crescent moon, or sunburst) so every card looks
#    like a hand-engraved Major Arcana tarot illustration!
# ---------------------------------------------------------------------------
class Canvas32:
    def __init__(self):
        self.px = [[0]*32 for _ in range(32)]

    def set(self, x, y, c=1):
        if 0 <= x < 32 and 0 <= y < 32:
            self.px[y][x] = c

    def rect(self, x0, y0, x1, y1, c=1, dither=False):
        for y in range(max(0, y0), min(32, y1+1)):
            for x in range(max(0, x0), min(32, x1+1)):
                if not dither or ((x + y) & 1) == 0:
                    self.px[y][x] = c

    def circle(self, cx, cy, r, c=1, dither=False, hollow=False):
        r2 = r * r
        r_in = (r - 1.35) ** 2
        for y in range(32):
            for x in range(32):
                d2 = (x - cx)**2 + (y - cy)**2
                if d2 <= r2:
                    if hollow and d2 < r_in:
                        continue
                    if not dither or ((x + y) & 1) == 0:
                        self.px[y][x] = c

    def ellipse(self, cx, cy, rx, ry, c=1, dither=False):
        for y in range(32):
            for x in range(32):
                if ((x - cx)/rx)**2 + ((y - cy)/ry)**2 <= 1.0:
                    if not dither or ((x + y) & 1) == 0:
                        self.px[y][x] = c

    def line(self, x0, y0, x1, y1, c=1, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * i / steps))
            y = int(round(y0 + (y1 - y0) * i / steps))
            for dy in range(thick):
                for dx in range(thick):
                    self.set(x + dx, y + dy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c=1, dither=False):
        minx, maxx = max(0, min(x0,x1,x2)), min(31, max(x0,x1,x2))
        miny, maxy = max(0, min(y0,y1,y2)), min(31, max(y0,y1,y2))
        def sign(px, py, ax, ay, bx, by):
            return (px - bx)*(ay - by) - (ax - bx)*(py - by)
        for y in range(miny, maxy+1):
            for x in range(minx, maxx+1):
                d1 = sign(x, y, x0, y0, x1, y1)
                d2 = sign(x, y, x1, y1, x2, y2)
                d3 = sign(x, y, x2, y2, x0, y0)
                if not (((d1 < 0) or (d2 < 0) or (d3 < 0)) and ((d1 > 0) or (d2 > 0) or (d3 > 0))):
                    if not dither or ((x + y) & 1) == 0:
                        self.px[y][x] = c

    # --- Tarot Woodcut Backdrop Helpers ---
    def bg_gothic_arch(self, stars=True):
        """Draw a gothic pointed arch & spandrel hatching in corners."""
        for y in range(11):
            span = max(0, 9 - y)
            for x in range(span):
                if (x + y) % 2 == 0:
                    self.set(x, y, 1)
                    self.set(31 - x, y, 1)
            self.set(span, y, 1)
            self.set(31 - span, y, 1)
        if stars:
            for sx, sy in [(5, 13), (26, 12), (3, 21), (28, 22), (16, 2)]:
                self.set(sx, sy, 1)
            # Small 4-point star top-left/right
            for sx, sy in [(9, 4), (22, 5)]:
                self.set(sx, sy, 1); self.set(sx-1, sy, 1); self.set(sx+1, sy, 1)
                self.set(sx, sy-1, 1); self.set(sx, sy+1, 1)

    def bg_pillars(self):
        """Twin classical tarot temple pillars on left & right."""
        for x in (0, 1, 2, 29, 30, 31):
            for y in range(2, 31):
                if x in (0, 2, 29, 31) or (y % 4 == 0):
                    self.set(x, y, 1)
        # Pillar capitals & bases
        self.rect(0, 0, 4, 2, 1); self.rect(27, 0, 31, 2, 1)
        self.rect(0, 29, 4, 31, 1); self.rect(27, 29, 31, 31, 1)

    def bg_sunburst(self, cx=16, cy=15):
        """Heraldic woodcut rays radiating from center."""
        for dx, dy in [(0,-15),(11,-11),(15,0),(11,11),(0,15),(-11,11),(-15,0),(-11,-11),
                       (6,-14),(14,-6),(14,6),(6,14),(-6,14),(-14,6),(-14,-6),(-6,-14)]:
            self.line(cx, cy, cx+dx, cy+dy, 1)
        # Clear central halo so subject pops cleanly
        self.circle(cx, cy, 10, 0)

    def bg_moon_sky(self):
        """Crescent moon + night stars + dark horizon."""
        self.circle(7, 6, 4, 1)
        self.circle(9, 5, 3, 0)
        for sx, sy in [(18,3),(25,5),(28,11),(4,16),(27,18),(21,2)]:
            self.set(sx, sy, 1)
        # Woodcut horizon hills
        for x in range(32):
            for y in range(27, 32):
                if (x + y) % 2 == 0:
                    self.set(x, y, 1)

    def bg_woodcut_sky(self):
        """Horizontal woodcut engraving lines in upper sky + dead ground."""
        for y in range(1, 13, 3):
            for x in range(1, 31):
                if (x % 3) != 0:
                    self.set(x, y, 1)
        for y in range(28, 32):
            for x in range(32):
                if (x + y) & 1:
                    self.set(x, y, 1)

    def encode_144(self):
        pgt = bytearray(128)
        rmask = bytearray(16)
        for ty in range(4):
            for tx in range(4):
                tidx = ty * 4 + tx
                rm_byte = 0
                for row in range(8):
                    y = ty * 8 + row
                    b = 0
                    has_red = False
                    for col in range(8):
                        v = self.px[y][tx * 8 + col]
                        if v != 0:
                            b |= (0x80 >> col)
                        if v == 2:
                            has_red = True
                    pgt[tidx * 8 + row] = b
                    if has_red:
                        rm_byte |= (0x80 >> row)
                rmask[tidx] = rm_byte
        return bytes(pgt) + bytes(rmask)

# --- 29 Tarot Scene Portraits ---
def draw_nova():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    # Dark silhouette cutout around NOVA so she pops off the arch
    c.ellipse(16, 14, 10, 10, 0)
    c.ellipse(16, 13, 9, 9, 1)
    c.tri(5, 31, 16, 11, 27, 31, 1)
    c.ellipse(16, 14, 6, 6, 0)
    c.ellipse(16, 15, 4, 4, 1)
    c.rect(13, 13, 14, 14, 0); c.rect(18, 13, 19, 14, 0)
    c.set(13, 13, 1); c.set(18, 13, 1)
    c.tri(9, 31, 16, 20, 23, 31, 0, dither=True)
    c.line(16, 20, 16, 31, 0)
    c.line(26, 6, 26, 31, 1, 2)
    c.circle(26, 6, 3, 1, hollow=True); c.set(26, 6, 1)
    return c

def draw_shade_imp():
    c = Canvas32()
    c.bg_moon_sky()
    c.circle(16, 17, 10, 0)
    c.ellipse(16, 17, 8, 7, 1)
    c.tri(6, 5, 10, 13, 13, 11, 1)
    c.tri(26, 5, 22, 13, 19, 11, 1)
    c.ellipse(16, 17, 6, 4, 0)
    c.rect(11, 15, 13, 16, 2)
    c.rect(19, 15, 21, 16, 2)
    for x in range(11, 22, 2): c.line(x, 22, x, 24, 0)
    return c

def draw_bone_hound():
    c = Canvas32()
    c.bg_woodcut_sky()
    c.circle(16, 16, 11, 0)
    c.ellipse(14, 14, 9, 7, 1)
    c.rect(15, 14, 27, 20, 1)
    c.rect(17, 19, 26, 24, 0)
    c.rect(16, 23, 26, 26, 1)
    for x in range(17, 27, 2): c.set(x, 20, 1); c.set(x+1, 22, 1)
    c.tri(7, 4, 10, 11, 14, 9, 1)
    c.tri(14, 5, 15, 10, 19, 9, 1)
    c.circle(13, 13, 3, 0); c.rect(12, 12, 14, 14, 2)
    c.tri(4, 31, 10, 19, 17, 31, 1, dither=True)
    return c

def draw_blight_bat():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.tri(2, 8, 15, 16, 4, 25, 1)
    c.tri(29, 8, 16, 16, 27, 25, 1)
    c.tri(4, 12, 12, 16, 6, 21, 0, dither=True)
    c.tri(27, 12, 19, 16, 25, 21, 0, dither=True)
    c.ellipse(16, 17, 5, 7, 1)
    c.tri(12, 8, 14, 12, 15, 12, 1); c.tri(20, 8, 18, 12, 17, 12, 1)
    c.rect(13, 14, 14, 15, 2); c.rect(18, 14, 19, 15, 2)
    return c

def draw_ash_widow():
    c = Canvas32()
    c.bg_gothic_arch(stars=False)
    c.circle(16, 16, 10, 0)
    c.circle(16, 11, 6, 1)
    c.ellipse(16, 23, 7, 7, 1, dither=True)
    for dy in (-4, 0, 4, 8):
        c.line(10, 16+dy//2, 2, 12+dy, 1)
        c.line(22, 16+dy//2, 30, 12+dy, 1)
    for ex, ey in [(13,9),(15,8),(17,8),(19,9),(14,12),(18,12)]:
        c.set(ex, ey, 2)
    return c

def draw_iron_golem():
    c = Canvas32()
    c.bg_pillars()
    c.rect(6, 5, 25, 29, 0)
    c.rect(7, 6, 24, 29, 1)
    c.rect(9, 8, 22, 27, 0, dither=True)
    c.rect(10, 6, 21, 16, 1)
    c.rect(11, 10, 20, 12, 0)
    c.rect(12, 11, 19, 11, 2)
    c.line(16, 17, 16, 29, 0, 2)
    return c

def draw_blood_crow():
    c = Canvas32()
    c.bg_moon_sky()
    c.circle(15, 13, 9, 0)
    c.circle(15, 12, 7, 1)
    c.tri(20, 10, 30, 14, 20, 16, 1)
    c.tri(5, 31, 14, 15, 24, 31, 1, dither=True)
    c.rect(16, 10, 18, 12, 2)
    c.line(26, 16, 26, 22, 2); c.set(26, 24, 2)
    return c

def draw_void_stalker():
    c = Canvas32()
    c.bg_pillars()
    c.ellipse(16, 13, 8, 10, 0)
    c.ellipse(16, 12, 7, 9, 1)
    c.tri(5, 31, 16, 18, 27, 31, 1, dither=True)
    c.ellipse(16, 13, 5, 6, 0)
    c.line(13, 9, 13, 14, 2); c.line(19, 9, 19, 14, 2)
    c.ellipse(16, 18, 2, 3, 0)
    return c

def draw_grave_knight():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.rect(7, 4, 24, 22, 0)
    c.rect(8, 5, 23, 21, 1)
    c.tri(4, 31, 16, 18, 28, 31, 1, dither=True)
    c.rect(10, 11, 21, 12, 0); c.rect(15, 6, 16, 19, 0)
    c.line(11, 11, 20, 11, 2); c.line(15, 7, 15, 18, 2)
    return c

def draw_dread_eye():
    c = Canvas32()
    c.bg_sunburst(16, 14)
    c.circle(16, 14, 11, 1)
    c.circle(16, 14, 7, 0)
    c.circle(16, 14, 5, 2)
    c.circle(16, 14, 2, 0)
    c.set(14, 12, 1)
    for x in (6, 11, 16, 21, 26):
        c.line(x, 23, x + (16 - x)//3, 31, 1, 2)
    return c

def draw_boss_hollow_stag():
    c = Canvas32()
    c.bg_pillars()
    c.line(12, 12, 4, 2, 1, 2); c.line(8, 7, 10, 2, 1)
    c.line(20, 12, 27, 2, 1, 2); c.line(23, 7, 21, 2, 1)
    c.tri(10, 11, 22, 11, 16, 29, 1)
    c.ellipse(16, 14, 7, 5, 1)
    c.circle(13, 15, 2, 0); c.set(13, 15, 2)
    c.circle(19, 15, 2, 0); c.set(19, 15, 2)
    c.line(16, 10, 16, 14, 2); c.line(14, 12, 18, 12, 2)
    return c

def draw_boss_crimson_mantis():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.tri(10, 7, 22, 7, 16, 18, 1)
    c.line(13, 7, 8, 1, 1); c.line(19, 7, 24, 1, 1)
    c.tri(2, 14, 12, 22, 4, 30, 2)
    c.tri(30, 14, 20, 22, 28, 30, 2)
    c.circle(11, 10, 2, 2); c.circle(21, 10, 2, 2)
    c.rect(13, 18, 18, 30, 1, dither=True)
    return c

def draw_boss_eclipse_nora():
    c = Canvas32()
    c.bg_pillars()
    c.circle(16, 14, 12, 2, hollow=True)
    c.circle(16, 14, 11, 2, hollow=True)
    c.ellipse(16, 14, 8, 8, 1)
    c.tri(5, 31, 16, 12, 27, 31, 1)
    c.ellipse(16, 15, 5, 5, 0)
    c.rect(12, 13, 14, 14, 2); c.rect(18, 13, 20, 14, 2)
    c.line(13, 15, 13, 19, 2); c.line(19, 15, 19, 19, 2)
    return c

def draw_oak_staff():
    c = Canvas32()
    c.bg_sunburst(16, 16)
    c.line(7, 28, 24, 6, 1, 3)
    c.circle(24, 7, 5, 1, hollow=True); c.circle(24, 7, 2, 1)
    c.line(12, 22, 18, 22, 1)
    return c

def draw_rune_blade():
    c = Canvas32()
    c.bg_sunburst(16, 16)
    c.line(6, 27, 26, 5, 1, 3)
    c.line(10, 17, 17, 24, 1, 2)
    c.circle(7, 26, 2, 1)
    return c

def draw_silver_lance():
    c = Canvas32()
    c.bg_sunburst(16, 16)
    c.line(4, 29, 24, 9, 1, 2)
    c.tri(18, 11, 29, 3, 23, 15, 1)
    c.line(12, 17, 17, 22, 1, 2)
    return c

def draw_blood_scythe():
    c = Canvas32()
    c.bg_moon_sky()
    c.line(10, 30, 18, 5, 1, 2)
    c.tri(18, 4, 30, 10, 17, 12, 2)
    c.tri(30, 10, 27, 20, 22, 11, 2)
    c.set(27, 23, 2); c.set(27, 26, 2)
    return c

def draw_herb_vial():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.circle(16, 20, 10, 0)
    c.rect(13, 5, 18, 10, 1)
    c.circle(16, 20, 8, 1); c.circle(16, 20, 6, 0)
    c.ellipse(16, 22, 5, 4, 1, dither=True)
    return c

def draw_elixir():
    c = Canvas32()
    c.bg_sunburst(16, 18)
    c.rect(12, 4, 19, 9, 1)
    c.tri(6, 27, 16, 9, 26, 27, 1)
    c.tri(9, 25, 16, 13, 23, 25, 0)
    c.tri(10, 25, 16, 16, 22, 25, 1)
    c.line(16, 18, 16, 24, 0); c.line(13, 21, 19, 21, 0)
    return c

def draw_rot_vial():
    c = Canvas32()
    c.bg_gothic_arch(stars=False)
    c.circle(16, 20, 10, 0)
    c.rect(13, 5, 18, 10, 1)
    c.circle(16, 20, 8, 1); c.circle(16, 20, 6, 0)
    c.ellipse(16, 22, 5, 4, 2)
    c.set(14, 21, 0); c.set(18, 21, 0)
    c.set(16, 13, 2)
    return c

def draw_thorn_gate():
    c = Canvas32()
    c.bg_gothic_arch(stars=False)
    for x in (6, 12, 19, 25): c.line(x, 3, x, 30, 1, 2)
    c.line(3, 11, 29, 11, 1, 2); c.line(3, 22, 29, 22, 1, 2)
    for x in (9, 16, 22):
        c.tri(x-2, 11, x, 6, x+2, 11, 2)
        c.tri(x-2, 22, x, 17, x+2, 22, 2)
    return c

def draw_blight_orb():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.circle(16, 16, 11, 0)
    c.circle(16, 16, 10, 1, hollow=True)
    c.circle(16, 16, 7, 1, dither=True)
    c.circle(16, 16, 4, 2); c.circle(16, 16, 2, 0)
    c.line(16, 2, 16, 5, 2); c.line(16, 27, 16, 30, 2)
    c.line(2, 16, 5, 16, 2); c.line(27, 16, 30, 16, 2)
    return c

def draw_seal_lock():
    c = Canvas32()
    c.bg_pillars()
    c.rect(7, 4, 24, 28, 1)
    c.rect(9, 6, 22, 26, 0, dither=True)
    c.line(5, 8, 27, 24, 2, 2); c.line(27, 8, 5, 24, 2, 2)
    c.circle(16, 16, 4, 2); c.rect(15, 15, 17, 18, 0)
    return c

def draw_soul_shard():
    c = Canvas32()
    c.bg_sunburst(16, 16)
    c.tri(16, 3, 7, 16, 16, 29, 1)
    c.tri(16, 3, 25, 16, 16, 29, 1, dither=True)
    c.tri(16, 9, 11, 16, 16, 23, 0)
    c.tri(16, 12, 14, 16, 16, 20, 1)
    return c

def draw_pact_altar():
    c = Canvas32()
    c.bg_pillars()
    c.rect(7, 24, 24, 29, 1)
    c.rect(10, 16, 21, 24, 1, dither=True)
    c.rect(8, 13, 23, 16, 1)
    c.tri(11, 12, 16, 3, 21, 12, 1)
    c.tri(14, 12, 16, 7, 18, 12, 0)
    return c

def draw_ancient_chest():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.rect(5, 11, 26, 27, 1)
    c.rect(7, 13, 24, 17, 0, dither=True)
    c.line(5, 18, 26, 18, 0, 2)
    c.rect(14, 16, 17, 22, 1); c.rect(15, 18, 16, 20, 0)
    return c

def draw_pact_mantis():
    c = Canvas32()
    c.bg_gothic_arch(stars=True)
    c.tri(11, 8, 21, 8, 16, 18, 1)
    c.line(13, 8, 9, 2, 1); c.line(19, 8, 23, 2, 1)
    c.tri(4, 16, 12, 22, 6, 29, 1); c.tri(28, 16, 20, 22, 26, 29, 1)
    return c

def draw_pact_fox():
    c = Canvas32()
    c.bg_moon_sky()
    c.tri(6, 5, 10, 14, 14, 11, 1); c.tri(26, 5, 22, 14, 18, 11, 1)
    c.tri(8, 12, 24, 12, 16, 25, 1)
    c.rect(11, 14, 13, 15, 0); c.rect(19, 14, 21, 15, 0)
    return c

def draw_pact_hound():
    c = Canvas32()
    c.bg_sunburst(16, 16)
    c.ellipse(16, 16, 9, 8, 1)
    c.tri(7, 4, 11, 11, 14, 9, 1); c.tri(25, 4, 21, 11, 18, 9, 1)
    c.rect(11, 14, 14, 15, 2); c.rect(18, 14, 21, 15, 2)
    c.tri(11, 26, 16, 30, 21, 26, 2)
    return c

CARD_ART_LIST = [
    ("NOVA",          draw_nova),
    ("SHADE_IMP",     draw_shade_imp),
    ("BONE_HOUND",    draw_bone_hound),
    ("BLIGHT_BAT",    draw_blight_bat),
    ("ASH_WIDOW",     draw_ash_widow),
    ("IRON_GOLEM",    draw_iron_golem),
    ("BLOOD_CROW",    draw_blood_crow),
    ("VOID_STALKER",  draw_void_stalker),
    ("GRAVE_KNIGHT",  draw_grave_knight),
    ("DREAD_EYE",     draw_dread_eye),
    ("HOLLOW_STAG",   draw_boss_hollow_stag),
    ("CRIMSON_MANTIS",draw_boss_crimson_mantis),
    ("ECLIPSE_NORA",  draw_boss_eclipse_nora),
    ("OAK_STAFF",     draw_oak_staff),
    ("RUNE_BLADE",    draw_rune_blade),
    ("SILVER_LANCE",  draw_silver_lance),
    ("BLOOD_SCYTHE",  draw_blood_scythe),
    ("HERB_VIAL",     draw_herb_vial),
    ("ELIXIR",        draw_elixir),
    ("ROT_VIAL",      draw_rot_vial),
    ("THORN_GATE",    draw_thorn_gate),
    ("BLIGHT_ORB",    draw_blight_orb),
    ("SEAL_LOCK",     draw_seal_lock),
    ("SOUL_SHARD",    draw_soul_shard),
    ("PACT_ALTAR",    draw_pact_altar),
    ("ANCIENT_CHEST", draw_ancient_chest),
    ("PACT_MANTIS",   draw_pact_mantis),
    ("PACT_FOX",      draw_pact_fox),
    ("PACT_HOUND",    draw_pact_hound),
]

def build_all():
    font_bin = bytearray()
    for code in range(0x20, 0x60):
        font_bin.extend(FONT_5X7.get(chr(code), [0]*8))

    icons_bin = bytearray()
    for tid in range(0x01, 0x20):
        icons_bin.extend(UI_ICONS.get(tid, [0]*8))

    frame_bin = bytearray()
    for tile in TAROT_FRAME:
        frame_bin.extend(tile)

    sprites_bin = bytearray()
    for spr in (SPR_CUR_TL, SPR_CUR_TR, SPR_CUR_BL, SPR_CUR_BR, SPR_SLASH_0, SPR_SLASH_1, SPR_BURST):
        sprites_bin.extend(spr)

    portraits_bin = bytearray()
    encoded_list = []
    for name, fn in CARD_ART_LIST:
        enc = fn().encode_144()
        portraits_bin.extend(enc)
        encoded_list.append((name, enc))

    with open(os.path.join(BUILD_DIR, "font.bin"), "wb") as f: f.write(font_bin)
    with open(os.path.join(BUILD_DIR, "icons.bin"), "wb") as f: f.write(icons_bin)
    with open(os.path.join(BUILD_DIR, "tarot_frame.bin"), "wb") as f: f.write(frame_bin)
    with open(os.path.join(BUILD_DIR, "sprites.bin"), "wb") as f: f.write(sprites_bin)
    with open(os.path.join(BUILD_DIR, "portraits.bin"), "wb") as f: f.write(portraits_bin)

    # Render contact sheet PNG (woodcut portraits preview)
    cols = 7
    rows = (len(encoded_list) + cols - 1) // cols
    cell = 40
    scale = 2
    W, H = cols * cell * scale, rows * cell * scale
    rgb = bytearray(W * H * 3)
    for idx, (name, enc) in enumerate(encoded_list):
        gx = (idx % cols) * cell + 4
        gy = (idx // cols) * cell + 4
        is_red = (1 <= idx <= 12) or (idx in (20, 21, 22))
        frame_rgb = TMS_PALETTE[0x8] if is_red else TMS_PALETTE[0xF]
        for x in range(gx - 2, gx + 34):
            for y in (gy - 2, gy + 33):
                for sy in range(scale):
                    for sx in range(scale):
                        p = ((y * scale + sy) * W + (x * scale + sx)) * 3
                        rgb[p:p+3] = bytes(frame_rgb)
        for y in range(gy - 2, gy + 34):
            for x in (gx - 2, gx + 33):
                for sy in range(scale):
                    for sx in range(scale):
                        p = ((y * scale + sy) * W + (x * scale + sx)) * 3
                        rgb[p:p+3] = bytes(frame_rgb)
        pgt, rmask = enc[:128], enc[128:144]
        for ty in range(4):
            for tx in range(4):
                tidx = ty * 4 + tx
                rm = rmask[tidx]
                for r in range(8):
                    byte = pgt[tidx * 8 + r]
                    fg = TMS_PALETTE[0x8] if (rm & (0x80 >> r)) else TMS_PALETTE[0xF]
                    for col in range(8):
                        if byte & (0x80 >> col):
                            px, py = gx + tx * 8 + col, gy + ty * 8 + r
                            for sy in range(scale):
                                for sx in range(scale):
                                    p = ((py * scale + sy) * W + (px * scale + sx)) * 3
                                    rgb[p:p+3] = bytes(fg)
    out_png = os.path.join(BUILD_DIR, "preview_cards.png")
    write_png(out_png, W, H, rgb)
    print(f"Tarot assets generated: font={len(font_bin)}B icons={len(icons_bin)}B frame={len(frame_bin)}B portraits={len(portraits_bin)}B")

if __name__ == "__main__":
    build_all()
