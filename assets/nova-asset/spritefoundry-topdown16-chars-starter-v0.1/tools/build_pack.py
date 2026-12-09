#!/usr/bin/env python3
"""SpriteFoundry - Top-Down 16 Chars Starter: deterministic pack builder.

Builds exactly what this download contains: three archetypes, each animated
in four facing directions (down, left, right, up) for both of its states,
idle and walk.

* Every frame is exactly 16x16, RGBA, hard-edged (alpha is only 0 or 255).
* One fixed palette, read from Pack 1's builder (topdown16-complete/tools/
  build_pack.py) so this pack cannot drift into a second, hand-kept copy of
  the colours Pack 1's maps are painted with. When Pack 1's builder is not
  next to this pack, tools/palette_reference.txt (written by this script from
  Pack 1) is used instead.
* No AI images, no anti-aliasing, no gradients, no blur. Zero third-party
  dependencies: stdlib only, including the minimal PNG codec below.
* This builder builds the states and archetypes listed below and nothing
  else. There is no tier flag, no state flag and no archetype flag: it cannot
  be asked for content that is not in this download, and an argument it does
  not recognise is rejected before a single file is written.

Run:  python3 tools/build_pack.py
Out:  the parent directory of tools/ (override with --out).
"""
import argparse, csv, hashlib, re, shutil, struct, zlib
from pathlib import Path
# --------------------------------------------------------------- PNG codec ---
def write_png(path, img):
    raw = bytearray()
    for y in range(img.h):
        raw.append(0)
        raw += img.d[y * img.w * 4:(y + 1) * img.w * 4]
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", img.w, img.h, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    Path(path).write_bytes(png)
    return len(png)


def read_png(path):
    """Minimal reader for the 8-bit RGBA non-interlaced PNGs this script writes."""
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    pos = 8; idat = b""; w = h = None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]; body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if tag == b"IHDR":
            w, h, depth, ctype, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            assert depth == 8 and ctype == 6 and inter == 0, (path, depth, ctype, inter)
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
    raw = zlib.decompress(idat)
    stride = w * 4
    out = Img(w, h)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if f == 1:
            for i in range(4, stride):
                line[i] = (line[i] + line[i - 4]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - 4] if i >= 4 else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - 4] if i >= 4 else 0
                b = prev[i]; c = prev[i - 4] if i >= 4 else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out.d[y * stride:(y + 1) * stride] = line
        prev = line
    return out


class Img:
    __slots__ = ("w", "h", "d")

    def __init__(self, w, h, fill=(0, 0, 0, 0)):
        self.w = w; self.h = h
        self.d = bytearray(bytes(fill) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.d[i:i + 4] = bytes(c)

    def get(self, x, y):
        i = (y * self.w + x) * 4
        return tuple(self.d[i:i + 4])

    def paste(self, src, ox, oy):
        for y in range(src.h):
            ty = oy + y
            if not 0 <= ty < self.h:
                continue
            for x in range(src.w):
                tx = ox + x
                if not 0 <= tx < self.w:
                    continue
                i = (y * src.w + x) * 4
                a = src.d[i + 3]
                if a == 255:
                    self.d[(ty * self.w + tx) * 4:(ty * self.w + tx) * 4 + 4] = src.d[i:i + 4]
                elif a:
                    raise ValueError("semi-transparent pixel: assets must be hard-edged")

    def fill_rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def crop(self, x0, y0, w, h):
        out = Img(w, h)
        for y in range(h):
            sy = y0 + y
            if not 0 <= sy < self.h:
                continue
            for x in range(w):
                sx = x0 + x
                if 0 <= sx < self.w:
                    i = (sy * self.w + sx) * 4
                    out.d[(y * w + x) * 4:(y * w + x) * 4 + 4] = self.d[i:i + 4]
        return out

    def bind(self, im, ox=0, oy=0):
        """Paste ignoring alpha (opaque source region)."""
        for y in range(im.h):
            for x in range(im.w):
                self.set(ox + x, oy + y, im.get(x, y))

    def scale(self, f):
        out = Img(self.w * f, self.h * f)
        for y in range(self.h):
            for x in range(self.w):
                i = (y * self.w + x) * 4
                px = self.d[i:i + 4]
                for dy in range(f):
                    for dx in range(f):
                        j = ((y * f + dy) * out.w + (x * f + dx)) * 4
                        out.d[j:j + 4] = px
        return out


# ------------------------------------------------------------------- fonts ---
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}
GLYPH_W, GLYPH_H, ADVANCE = 5, 7, 6


def text_width(t, scale):
    return (len(t) * ADVANCE - 1) * scale


def wrap_text(t, scale, maxw):
    """Word-wrap `t` so that no line is wider than maxw px at this scale.
    Used so a label can never run off the edge of a preview image."""
    words = t.split()
    lines, cur = [], ""
    for w in words:
        joined = (cur + " " + w).strip()
        if cur and text_width(joined, scale) + scale > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = joined
    if cur:
        lines.append(cur)
    return lines


def draw_text(img, t, x, y, scale, colour, shadow=None):
    c = RGB[colour] + (255,)
    sc = RGB[shadow] + (255,) if shadow else None
    for i, ch in enumerate(t.upper()):
        g = FONT.get(ch, FONT[" "])
        ox = x + i * ADVANCE * scale
        for gy in range(GLYPH_H):
            for gx in range(GLYPH_W):
                if g[gy][gx] == "1":
                    if sc:
                        img.fill_rect(ox + gx * scale + scale, y + gy * scale + scale,
                                      ox + gx * scale + 2 * scale - 1,
                                      y + gy * scale + 2 * scale - 1, sc)
                    img.fill_rect(ox + gx * scale, y + gy * scale,
                                  ox + gx * scale + scale - 1,
                                  y + gy * scale + scale - 1, c)


# --------------------------------------------------------------- constants --
TILE = 16
VERSION = "0.1"
PACK_NAME = "Top-Down 16 Chars Starter"
PACK_SLUG = "spritefoundry-topdown16-chars-starter"
PACK1_DIR = "topdown16-complete"
PACK1_BUILDER = PACK1_DIR + "/tools/build_pack.py"
PACK1_LICENCE = PACK1_DIR + "/LICENSE.txt"
PACK1_LICENCE_MD5 = "9e83a9100cb5aa28ba040ee5efd0c1a2"
LICENCE_FALLBACK = "topdown16-starter/LICENSE.txt"
PALETTE_REF = "tools/palette_reference.txt"
DIRS = ["down", "left", "right", "up"]      # canonical order, also the sheet row order
# State table: the two states this download ships, in sheet and CSV order.
STATES = {
    "idle": dict(frames=4, fps=4),
    "walk": dict(frames=6, fps=8),
}
STATE_ORDER = ["idle", "walk"]
OUT = "outline"

# --------------------------------------------------------------- palette ----
def md5_of(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def find_pack1_builder(root):
    """Pack 1's builder, next to this pack in the shared packs folder."""
    for cand in (root.parent / PACK1_BUILDER, root / ".." / PACK1_BUILDER):
        try:
            if cand.is_file():
                return cand.resolve()
        except OSError:
            pass
    return None


def parse_pairs(text):
    return [(m.group(1), m.group(2).lower()) for m in
            re.finditer(r'\(\s*"([a-z0-9_]+)"\s*,\s*"(#[0-9a-fA-F]{6})"\s*\)', text)]


def read_palette_ref(path):
    base, ext = [], []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] in ("base", "ext"):
            (base if parts[0] == "base" else ext).append((parts[1], parts[2]))
    return base, ext


def load_palette(root, verbose=True):
    """(order, extra, source) - Pack 1's palette, read from Pack 1's builder.

    Pack 1's builder holds the free pack's 45 colours and then the paid
    extension; `order` is the 45 the free pack is painted with, `extra` is the
    paid extension. Nothing is hardcoded here, so this pack cannot drift away
    from the palette Pack 1's maps use.
    """
    p1 = find_pack1_builder(root)
    if p1 is not None:
        text = p1.read_text()
        cut = text.find("PALETTE +=")
        base = parse_pairs(text[:cut] if cut > 0 else text)
        full = parse_pairs(text)
        seen = {n for n, _ in base}
        extra = [p for p in full if p[0] not in seen]
        src = "%s (md5 %s)" % (PACK1_BUILDER, md5_of(p1))
        return base, extra, src
    ref = root / PALETTE_REF
    if ref.is_file():
        base, extra = read_palette_ref(ref)
        return base, extra, "%s (frozen copy of Pack 1's palette)" % PALETTE_REF
    raise SystemExit(
        "Cannot find Pack 1's palette.\n"
        "Looked for %s next to this pack, then for %s.\n"
        "The characters must use Pack 1's exact colours - copy that file in and retry."
        % (PACK1_BUILDER, PALETTE_REF))


PALETTE, PALETTE_EXTRA, PALETTE_SOURCE = load_palette(
    Path(__file__).resolve().parent.parent)
RGB = {n: (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for n, h in PALETTE}
HEX = {n: h for n, h in PALETTE}

# ------------------------------------------------------------ archetypes ----
# Every colour role is a name from PALETTE; the build fails loudly if a role
# names a colour Pack 1 does not have, so a typo cannot ship a stray colour.
# These are the three archetypes this download ships - the complete list, not
# a subset of a longer one.
# Role meanings: hair/hair_hi/hair_sh = head covering (hair, hood),
# skin/skin_sh = face and hands, top/top_sh/top_hi = tunic, trouser/trouser_sh
# = legs, boot/boot_sh = feet, belt = waist band, acc = the archetype detail
# (apron, strap, scarf, buckle). chest is that detail: apron | strap | scarf.
ARCHETYPES = [
    dict(key="hero", label="Hero", style="hair", chest=None,
         hair="dirt_mid", hair_hi="dirt_light", hair_sh="bark_dark",
         skin="sand_light", skin_sh="sand_mid",
         top="cloth_blue", top_sh="water_dark", top_hi="water_light",
         trouser="stone_mid", trouser_sh="stone_dark",
         boot="bark_mid", boot_sh="bark_dark",
         belt="bark_mid", acc="cloth_yellow"),
    dict(key="villager", label="Villager", style="hair", chest="apron",
         hair="cloth_yellow", hair_hi="sand_hi", hair_sh="sand_dark",
         skin="sand_light", skin_sh="sand_mid",
         top="cloth_red", top_sh="roof_dark", top_hi="roof_light",
         trouser="stone_mid", trouser_sh="stone_dark",
         boot="bark_mid", boot_sh="bark_dark",
         belt="bark_mid", acc="flower_white"),
    dict(key="rogue", label="Rogue", style="hood", chest="scarf",
         hair="leaf_dark", hair_hi="leaf_mid", hair_sh="black",
         skin="sand_light", skin_sh="sand_mid",
         top="wood_mid", top_sh="wood_dark", top_hi="wood_light",
         trouser="stone_dark", trouser_sh="black",
         boot="bark_mid", boot_sh="bark_dark",
         belt="bark_dark", acc="cloth_red"),
]

# ------------------------------------------------------------ pose tracks ---
# One track per (state, axis): a list of per-frame pose tuples, so the frames
# inside a state are guaranteed to differ from each other.
#   axis "v" (facing down/up - the movement axis points at the camera):
#       (legL_len, legR_len, legL_shaded, legR_shaded, bob, armL_len, armR_len)
#   axis "s" (facing left/right - the movement axis runs across the screen):
#       (back_dx, front_dx, back_len, front_len, back_shaded, front_shaded,
#        bob, arm_len, arm_forward)
# A leg length of 4 plants the foot on the bottom row of the sprite, 3 lifts it
# one pixel: that is what makes a step visible. A shaded leg is the leg that is
# behind the body. bob 1 = upright, 0 = whole upper body one pixel lower, which
# is the contact pose of a step.
POSE_TRACKS = {
    ("idle", "v"): [
        (4, 4, 0, 0, 1, 3, 3),
        (4, 4, 0, 0, 0, 3, 3),
        (4, 4, 0, 0, 0, 2, 3),
        (4, 4, 0, 0, 1, 3, 2),
    ],
    ("walk", "v"): [
        (4, 3, 0, 1, 0, 2, 3),
        (4, 4, 0, 1, 1, 3, 3),
        (4, 4, 1, 0, 1, 3, 2),
        (3, 4, 1, 0, 0, 3, 2),
        (4, 4, 1, 0, 1, 2, 3),
        (4, 4, 0, 1, 1, 2, 3),
    ],
    ("idle", "s"): [
        (0, 0, 4, 4, 1, 0, 1, 3, 0),
        (0, 0, 4, 4, 1, 0, 0, 3, 0),
        (0, 0, 4, 4, 1, 0, 0, 2, 1),
        (0, 0, 4, 4, 1, 0, 1, 3, 0),
    ],
    ("walk", "s"): [
        (-1, 1, 3, 4, 1, 0, 0, 3, 1),
        (-1, 0, 4, 4, 1, 0, 1, 3, 0),
        (0, 1, 4, 4, 1, 0, 1, 2, 1),
        (0, -1, 3, 4, 0, 1, 0, 2, 0),
        (0, -1, 4, 4, 0, 1, 1, 3, 1),
        (-1, 0, 4, 4, 0, 1, 1, 3, 0),
    ],
}

# -------------------------------------------------------------- templates ---
# Geometry, all fixed so the outline always fits inside the 16x16 frame:
#   head   y=1..6   x=4..11 (8 wide: hair shell, 6 px face)
#   torso  y=7..10  shoulders x=4..11, body x=5..10, belt on the last row
#   arms   y=7..9   one column at x=3 and x=12 (side view: x=11, hand to x=12)
#   legs   y=11..14 x=5..7 and x=8..10, boot on the last row
# A `bob` frame moves the head, torso and arms down one pixel; the legs stay
# planted. Nothing ever leaves an interior hole, so the outline pass gives one
# hard-edged silhouette.
HEAD_Y, TORSO_Y, ARM_Y, LEG_Y = 1, 7, 7, 11
# Head rows (y=1..6) and torso rows (y=7..10), as (x_start, "letters").
#   H hair  h hair highlight  s hair shadow  S skin  k skin shadow
#   E eye   M mouth           T top  t top shadow  A accent  B belt
HEAD_ROWS = {
    "down": [(5, "HHHHHH"), (4, "HHhhhhHH"), (4, "HhHHHHhH"),
             (4, "HSESSESH"), (4, "HkSSSSkH"), (4, "kSSMMSSk")],
    "up":   [(5, "HHHHHH"), (4, "HHhhhhHH"), (4, "HHHHHHHH"),
             (4, "HsHHHHsH"), (4, "HshhhhsH"), (5, "kSSSSk")],
    "side": [(5, "HHHHHH"), (4, "HHhhhhHH"), (4, "HHHHhHHH"),
             (4, "HHHHHSSS"), (4, "HHHHHSES"), (4, "HHHSSSSS")],
}
TORSO_ROWS = {
    "down": [(4, "TTTTTTTT"), (5, "TtTTtT"), (5, "TtTTtT"), (5, "BBAABB")],
    "up":   [(4, "TTTTTTTT"), (5, "TtTTtT"), (5, "tTTTTt"), (5, "BBBBBB")],
    "side": [(5, "TTTTTTT"), (6, "tTTTt"), (6, "tTTTt"), (6, "BBBBB")],
}
LETTER_COLOUR = {
    "H": "hair", "h": "hair_hi", "s": "hair_sh", "S": "skin", "k": "skin_sh",
    "E": "black", "M": "skin_sh", "T": "top", "t": "top_sh", "A": "acc",
    "B": "belt",
}


def draw_rows(cells, rows, y0, a, dy=0):
    for i, (x0, s) in enumerate(rows):
        for j, ch in enumerate(s):
            if ch == ".":
                continue
            role = LETTER_COLOUR.get(ch, ch)
            cells[(x0 + j, y0 + i + dy)] = a.get(role, role)
    return cells


def draw_head(cells, a, direction, dy=0):
    """Head, y=1..6 (one pixel lower on the contact frames of a step)."""
    key = "side" if direction in ("left", "right") else direction
    draw_rows(cells, HEAD_ROWS[key], HEAD_Y, a, dy)
    if key != "side":
        for x in (3, 12):                              # ears at eye level
            cells[(x, HEAD_Y + 3 + dy)] = a["skin"]
    if key == "side":
        cells[(12, HEAD_Y + 3 + dy)] = a["skin"]      # nose, 1 px past the face
        cells[(6, HEAD_Y + 4 + dy)] = a["skin"]       # ear, inside the hair
    if a["style"] == "hood":
        # a hood wraps the skull: the hair columns become hood colour
        for y in range(HEAD_Y + 3 + dy, HEAD_Y + 6 + dy):
            cells[(4, y)] = a["hair"]
            if key != "side":
                cells[(11, y)] = a["hair"]
    return cells


def draw_torso(cells, a, direction, dy=0):
    """Torso y=7..10 plus the archetype's chest detail."""
    key = "side" if direction in ("left", "right") else direction
    draw_rows(cells, TORSO_ROWS[key], TORSO_Y, a, dy)
    chest = a.get("chest")
    if key == "side":
        if chest == "apron":
            for y in (TORSO_Y + 1, TORSO_Y + 2):
                for x in (7, 8, 9):
                    cells[(x, y + dy)] = a["acc"]
        elif chest == "strap":
            cells[(8, TORSO_Y + 1 + dy)] = a["acc"]
            cells[(9, TORSO_Y + 2 + dy)] = a["acc"]
        elif chest == "scarf":
            for x in (8, 9):
                cells[(x, TORSO_Y + dy)] = a["acc"]
    else:
        if chest == "apron":
            for y in (TORSO_Y + 1, TORSO_Y + 2):
                for x in range(6, 10):
                    cells[(x, y + dy)] = a["acc"]
        elif chest == "strap":
            for (x, y) in ((6, TORSO_Y + 1), (7, TORSO_Y + 2), (8, TORSO_Y + 3)):
                cells[(x, y + dy)] = a["acc"]
        elif chest == "scarf":
            for x in range(5, 8):
                cells[(x, TORSO_Y + dy)] = a["acc"]
    return cells


def draw_leg_v(cells, a, x0, w, ln, shaded, seam_x=None):
    """One leg of a down/up frame, y=11..14, boot on its last row.

    `seam_x` is the column facing the other leg; it always takes the shadow
    tone so the two legs never merge into one block.
    """
    for i in range(ln):
        y = LEG_Y + i
        if y > 14:
            break
        boot = (i == ln - 1)
        if boot:
            c, cs = (a["boot_sh"] if shaded else a["boot"]), a["boot_sh"]
        else:
            c, cs = (a["trouser_sh"] if shaded else a["trouser"]), a["trouser_sh"]
        for x in range(x0, x0 + w):
            cells[(x, y)] = c
        if seam_x is not None:
            cells[(seam_x, y)] = cs
    return cells


def draw_leg_s(cells, a, x0, ln, dx, shaded):
    """One leg of a left/right frame: 2 px wide, shifted dx, y=11..14."""
    for i in range(ln):
        y = LEG_Y + i
        if y > 14:
            break
        boot = (i == ln - 1)
        c = (a["boot_sh"] if shaded else a["boot"]) if boot else \
            (a["trouser_sh"] if shaded else a["trouser"])
        for x in range(x0 + dx, x0 + dx + 2):
            if 0 <= x < TILE:
                cells[(x, y)] = c
    return cells


def draw_arm_v(cells, a, x, ln, dy, shaded):
    """Arm column at x=3 or x=12, y=7..9, hand on the last row."""
    for i in range(ln):
        y = ARM_Y + dy + i
        if y > 10:
            break
        if i == ln - 1:
            c = a["skin_sh"] if shaded else a["skin"]
        else:
            c = a["top_sh"] if shaded else a["top"]
        cells[(x, y)] = c
    return cells


def draw_arm_s(cells, a, ln, dy, fwd, shaded):
    """Side-view arm: column at x=11, hand swinging forward to x=12."""
    for i in range(ln):
        y = ARM_Y + dy + i
        if y > 10:
            break
        hand = (i == ln - 1)
        x = 11 + (1 if (hand and fwd) else 0)
        if hand:
            c = a["skin_sh"] if shaded else a["skin"]
        else:
            c = a["top_sh"] if shaded else a["top"]
        cells[(x, y)] = c
    return cells


# ---------------------------------------------------------------- compose ---
def compose(a, state, direction, pose):
    """One 16x16 frame as {(x, y): palette name}, before the outline pass.

    Draw order is back to front: legs, torso, arms, head. No limb ever leaves
    an interior hole, so the outline pass produces one clean silhouette.
    """
    cells = {}
    if direction in ("down", "up"):
        lenL, lenR, shL, shR, bob, armL, armR = pose
        dy = 0 if bob else 1
        tuckL = 1 if lenL < 4 else 0        # a lifted leg swings toward the body
        tuckR = 1 if lenR < 4 else 0
        draw_leg_v(cells, a, 5 + tuckL, 3, lenL, shL, seam_x=7 + tuckL)
        draw_leg_v(cells, a, 8 - tuckR, 3, lenR, shR, seam_x=8 - tuckR)
        draw_torso(cells, a, direction, dy)
        back = 1 if direction == "up" else 0
        draw_arm_v(cells, a, 3, armL, dy, back)
        draw_arm_v(cells, a, 12, armR, dy, back)
        draw_head(cells, a, direction, dy)
    else:
        back_dx, front_dx, back_len, front_len, bsh, fsh, bob, arm_len, arm_fwd = pose
        dy = 0 if bob else 1
        # built facing right; the left-facing frames are the exact mirror
        draw_leg_s(cells, a, 6, back_len, back_dx, 1)
        draw_leg_s(cells, a, 8, front_len, front_dx, fsh)
        draw_torso(cells, a, direction, dy)
        draw_arm_s(cells, a, arm_len, dy, arm_fwd, 0)
        draw_head(cells, a, direction, dy)
    if direction == "left":
        cells = {(TILE - 1 - x, y): c for (x, y), c in cells.items()}
    return cells


def render(cells, add_outline=True):
    """Cells -> Img, with Pack 1's hard 1 px outline around the silhouette.

    Outline pixels are only written into empty cells that touch a filled one,
    and every frame is built so limbs never leave an interior hole, so the
    result is a single hard-edged silhouette - no anti-aliasing anywhere.
    """
    im = Img(TILE, TILE)
    for (x, y), name in cells.items():
        if 0 <= x < TILE and 0 <= y < TILE:
            im.set(x, y, RGB[name] + (255,))
    if add_outline:
        rim = []
        for y in range(TILE):
            for x in range(TILE):
                if (x, y) in cells:
                    continue
                if ((x - 1, y) in cells or (x + 1, y) in cells
                        or (x, y - 1) in cells or (x, y + 1) in cells):
                    rim.append((x, y))
        for (x, y) in rim:
            im.set(x, y, RGB[OUT] + (255,))
    return im


def pose_for(state, direction, i):
    axis = "s" if direction in ("left", "right") else "v"
    track = POSE_TRACKS[(state, axis)]
    return track[i % len(track)]


def check_colours():
    """Fail the build if an archetype names a colour Pack 1 does not have."""
    for a in ARCHETYPES:
        for k, v in a.items():
            if isinstance(v, str) and k not in ("key", "label", "style", "chest"):
                if v not in HEX:
                    raise SystemExit("archetype %s: colour role %s = %r is not in "
                                     "Pack 1's palette" % (a["key"], k, v))


# ----------------------------------------------------------------- output ---
def frame_path(arch, state, direction, i):
    return "chars/%s/%s/%s/frame_%02d.png" % (arch, state, direction, i + 1)


def build_frames(root, arches, states, verbose=True):
    frames = {}
    for a in arches:
        for st in states:
            n = STATES[st]["frames"]
            for d in DIRS:
                for i in range(n):
                    cells = compose(a, st, d, pose_for(st, d, i))
                    im = render(cells)
                    frames[(a["key"], st, d, i)] = im
                    p = root / frame_path(a["key"], st, d, i)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    write_png(p, im)
            if verbose:
                print("  %-9s %-6s %d frames x %d directions" % (a["key"], st, n, len(DIRS)))
    return frames


def build_anim_sheets(root, frames, arches, states):
    """One sheet per archetype+state: one row per direction, one column per frame."""
    made = []
    for a in arches:
        for st in states:
            n = STATES[st]["frames"]
            sheet = Img(TILE * n, TILE * len(DIRS))
            for r, d in enumerate(DIRS):
                for i in range(n):
                    sheet.paste(frames[(a["key"], st, d, i)], i * TILE, r * TILE)
            rel = "sheets/%s_%s_sheet.png" % (a["key"], st)
            write_png(root / rel, sheet)
            made.append(dict(path=rel, arch=a["key"], state=st, cols=n,
                             rows=len(DIRS), w=TILE * n, h=TILE * len(DIRS)))
    return made


def build_combined(root, frames, arches, states):
    """Whole-pack sheet + CSV. Rows = archetype x state x direction."""
    cols = max(STATES[st]["frames"] for st in states)
    rows = []
    for a in arches:
        for st in states:
            for d in DIRS:
                rows.append((a["key"], st, d))
    sheet = Img(TILE * cols, TILE * len(rows))
    index = []
    for r, (ak, st, d) in enumerate(rows):
        for i in range(STATES[st]["frames"]):
            x, y = i * TILE, r * TILE
            sheet.paste(frames[(ak, st, d, i)], x, y)
            index.append(dict(index=len(index), file=frame_path(ak, st, d, i),
                              col=i + 1, row=r + 1, x=x, y=y,
                              width=TILE, height=TILE))
    rel = "sheets/combined_chars_sheet.png"
    write_png(root / rel, sheet)
    csv_path = root / "sheets/combined_chars_sheet.csv"
    with csv_path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["index", "file", "col", "row", "x", "y", "width", "height"])
        for e in index:
            w.writerow([e["index"], e["file"], e["col"], e["row"], e["x"], e["y"],
                        e["width"], e["height"]])
    geom = dict(cols=cols, rows=len(rows), w=TILE * cols, h=TILE * len(rows),
                cPitch=TILE, rPitch=TILE, frame=TILE)
    return rel, geom, index, rows


def build_palette_chart(root):
    cols, cell = 8, 16
    rows = (len(PALETTE) + cols - 1) // cols
    im = Img(cols * cell, rows * cell)
    for i, (n, h) in enumerate(PALETTE):
        cx, cy = (i % cols) * cell, (i // cols) * cell
        im.fill_rect(cx, cy, cx + cell - 1, cy + cell - 1, RGB[n] + (255,))
    write_png(root / "sheets/palette.png", im)
    return "%dx%d" % (cols * cell, rows * cell)


# --------------------------------------------------------------- previews ---
def map_backdrop(root, w, h):
    """A crop of Pack 1's demo map, so the previews show this pack standing in
    Pack 1's world. Flat grass if Pack 1 is not next to us."""
    for cand in (root.parent / PACK1_DIR / "maps/demo_map_01.png",
                 root / ".." / PACK1_DIR / "maps/demo_map_01.png"):
        if cand.is_file():
            src = read_png(cand)
            big = src.scale(2)
            out = Img(w, h)
            sx = (big.w - w) // 2
            sy = (big.h - h) // 2
            out.paste(big.crop(sx, sy, w, h), 0, 0)
            return out, True
    out = Img(w, h)
    out.fill_rect(0, 0, w - 1, h - 1, RGB["grass_mid"] + (255,))
    return out, False


def plate(img, x, y, w, h, fill="outline", inner=None):
    img.fill_rect(x, y, x + w - 1, y + h - 1, RGB[fill] + (255,))
    if inner:
        img.fill_rect(x + 1, y + 1, x + w - 2, y + h - 2, RGB[inner] + (255,))


def label(img, text, x, y, scale, colour="white", shadow="black"):
    draw_text(img, text, x, y, scale, colour, shadow)


def tag(img, text, x, y, w, h, scale, colour="white", shadow="black", left=None):
    """A nameplate: black fill inside a 2 px outline, text centred both ways
    (or left-aligned at `left` px from the plate's edge). Every label on a
    preview uses this one shape, so the plates read as part of the layout
    rather than as boxes dropped on top of it."""
    plate(img, x, y, w, h, "outline")
    img.fill_rect(x + 2, y + 2, x + w - 3, y + h - 3, RGB["black"] + (255,))
    tw = text_width(text, scale) + scale        # +scale: room for the shadow
    th = (GLYPH_H + 1) * scale
    tx = x + left if left is not None else x + max(2, (w - tw) // 2)
    label(img, text, tx, y + max(2, (h - th) // 2), scale, colour, shadow)



def build_previews(root, frames, arches, states):
    made = []
    hero_frames = {}
    for a in arches:
        for d in DIRS:
            hero_frames[(a["key"], d)] = frames[(a["key"], "walk", d, 1 if STATES["walk"]["frames"] > 1 else 0)]

    # ---- cover 630x500 -----------------------------------------------------
    cover = Img(630, 500)
    plat, used_map = map_backdrop(root, 630, 500)
    cover.paste(plat, 0, 0)
    plate(cover, 0, 0, 630, 78, "outline", "black")
    label(cover, "SPRITEFOUNDRY", 16, 8, 3, "metal_light")
    label(cover, "TOP-DOWN 16 CHARS", 16, 32, 3, "white")
    label(cover, "4 DIRECTIONS - 3 CHARACTERS - 16 PX", 16, 58, 2, "cloth_yellow")
    z = 6
    cw = TILE * z                      # 96 px per column
    labw = 116                         # the nameplate column, left of the grid
    x0 = 6 + labw + 8                  # first sprite column
    tagh = 22
    for c, d in enumerate(DIRS):
        tag(cover, d.upper(), x0 + c * cw, 80, cw, tagh, 2, "white")
    for r, a in enumerate(arches):
        y = 106 + r * (cw + 10)
        tag(cover, a["label"].upper(), 6, y + (cw - tagh) // 2, labw, tagh, 2,
            "cloth_yellow")
        for c, d in enumerate(DIRS):
            cover.paste(hero_frames[(a["key"], d)].scale(z), x0 + c * cw, y)
    for i, (n, h) in enumerate(PALETTE):
        sw = 630 // len(PALETTE)
        cover.fill_rect(i * sw, 492, (i + 1) * sw - 1, 499, RGB[n] + (255,))
    write_png(root / "preview/cover_630x500.png", cover)
    made.append(("preview/cover_630x500.png", used_map))

    # ---- hero 1280x720 -----------------------------------------------------
    hero = Img(1280, 720)
    plat, used_map2 = map_backdrop(root, 1280, 720)
    hero.paste(plat, 0, 0)
    plate(hero, 0, 0, 1280, 132, "outline", "black")
    label(hero, "SPRITEFOUNDRY", 24, 10, 5, "metal_light")
    label(hero, "TOP-DOWN 16 CHARS STARTER", 24, 60, 5, "white")
    z = 8
    cw = TILE * z                      # 128 px per column
    gx = 420                           # first sprite column
    tagh = 34
    for c, d in enumerate(DIRS):
        tag(hero, d.upper(), gx + c * cw, 150, cw, tagh, 3, "white")
    for r, a in enumerate(arches):
        y = 190 + r * (cw + 14)
        # the nameplate runs in from the left edge like the header and footer
        # bars do, and its text sits on the header's 24 px text column
        tag(hero, a["label"].upper(), 0, y + (cw - tagh) // 2, gx - 24, tagh,
            3, "cloth_yellow", left=24)
        for c, d in enumerate(DIRS):
            hero.paste(hero_frames[(a["key"], d)].scale(z), gx + c * cw, y)
    plate(hero, 0, 604, 1280, 116, "outline", "black")
    label(hero, "EVERY STATE - 4 DIRECTIONS - DOWN LEFT RIGHT UP", 24, 616, 3, "white")
    label(hero, "IDLE 4 FRAMES AT 4 FPS    WALK 6 FRAMES AT 8 FPS", 24, 648, 3, "cloth_yellow")
    label(hero, "PACK 1 PALETTE - 16X16 - PNG FRAMES AND PNG SHEETS - NO GIF ONLY", 24, 680, 2, "metal_light")
    write_png(root / "preview/hero_1280x720.png", hero)
    made.append(("preview/hero_1280x720.png", used_map2))

    # ---- contact sheet: every animation, frame by frame, labelled ----------
    z = 5
    cell = TILE * z
    gutter = 150
    pad = 10
    text_x = 12
    rowpitch = cell + 14
    blocks = [(a, st) for a in arches for st in states]
    ncols = max(STATES[st]["frames"] for st in states)
    grid_w = gutter + pad + ncols * (cell + 6) + pad
    title = "%s V%s" % (PACK_NAME.upper(), VERSION)
    # The canvas is wide enough for the frames *and* for the title at 4x, so
    # no label can run off the right edge; the extra width is shared between
    # the label gutter and the right margin.
    width = max(grid_w, text_width(title, 4) + 4 + 2 * text_x + 12)
    gutter += (width - grid_w) // 2
    wrapw = width - 2 * text_x
    head_spec = [(title, 4, "white"),
                 ("EVERY ANIMATION, EVERY FRAME, EVERY DIRECTION", 2, "cloth_yellow"),
                 ("SHEET ROW ORDER IS DOWN, LEFT, RIGHT, UP - EACH FRAME EXACTLY 16X16", 2, "metal_light"),
                 ("FRAME NUMBERS RUN LEFT TO RIGHT FROM 01", 2, "metal_light")]
    foot_spec = [("EVERY FRAME OF THIS PACK - SEE THE README FILE INDEX FOR NAMES",
                  2, "metal_light")]
    head_lines, y = [], 12
    for t, sc, col in head_spec:
        for ln in wrap_text(t, sc, wrapw):
            head_lines.append((ln, y, sc, col))
            y += GLYPH_H * sc + 8
    blocks_y = y + 10
    blk_h = 34
    block_h = blk_h + len(DIRS) * rowpitch + 14
    foot_lines, fy = [], 0
    for t, sc, col in foot_spec:
        for ln in wrap_text(t, sc, wrapw):
            foot_lines.append((ln, fy, sc, col))
            fy += GLYPH_H * sc + 6
    height = blocks_y + len(blocks) * block_h + 14 + fy + 12
    cs = Img(width, height)
    cs.fill_rect(0, 0, width - 1, height - 1, RGB["outline"] + (255,))
    cs.fill_rect(2, 2, width - 3, height - 3, RGB["black"] + (255,))
    for ln, ly, sc, col in head_lines:
        label(cs, ln, text_x, ly, sc, col)
    for ln, ly, sc, col in foot_lines:
        label(cs, ln, text_x, height - 6 - fy + ly, sc, col)
    y = blocks_y
    for (a, st) in blocks:
        n = STATES[st]["frames"]
        cs.fill_rect(6, y, width - 7, y + blk_h - 6, RGB["outline"] + (255,))
        label(cs, "%s - %s - %d FRAMES - %d FPS" % (a["label"].upper(), st.upper(), n,
                                                   STATES[st]["fps"]), 12, y + 6, 2, "cloth_yellow")
        yy = y + blk_h
        for r, d in enumerate(DIRS):
            lab = d.upper()
            label(cs, "%s" % lab, text_x, yy + cell // 2 - 6, 2, "white")
            for i in range(n):
                x = gutter + i * (cell + 6)
                cs.fill_rect(x - 1, yy - 1, x + cell, yy + cell, RGB["stone_dark"] + (255,))
                cs.paste(frames[(a["key"], st, d, i)].scale(z), x, yy)
                label(cs, "%02d" % (i + 1), x + cell // 2 - 11, yy + cell + 3, 2, "stone_light")
            yy += rowpitch
        y += block_h
    write_png(root / "preview/contact_sheet_zoom.png", cs)
    made.append(("preview/contact_sheet_zoom.png", False))
    return made, "%dx%d" % (width, height)


# ------------------------------------------------------------------ docs ----
def used_colours(frames):
    """The (r, g, b) values the built frames actually paint with - a subset of
    Pack 1's palette, and the number the README is allowed to quote."""
    used = set()
    for im in frames.values():
        for i in range(0, len(im.d), 4):
            if im.d[i + 3]:
                used.add((im.d[i], im.d[i + 1], im.d[i + 2]))
    return used


def build_readme(root, arches, states, anim_sheets, comb, frames, used_map):
    cols, nrows = comb[1]["cols"], comb[1]["rows"]
    n_used = len(used_colours(frames))

    def n_files(sub):
        """How many files the folder holds right now, so the Contents table
        cannot disagree with what ships."""
        p = root / sub if sub else root
        if not p.is_dir():
            return 0
        got = len([f for f in p.iterdir() if f.is_file()])
        if not sub and not (root / "README.md").is_file():
            got += 1        # this README, written just after this line
        return got

    lines = []
    A = lines.append
    A("# Top-Down 16 Chars Starter")
    A("**Version %s** - by SpriteFoundry" % VERSION)
    A("")
    A("Three animated characters for 16x16 top-down games, each one animated in")
    A("**all four facing directions** (down, left, right, up) for **every**")
    A("animated state. PNG frames and PNG sheets - never GIF-only.")
    A("")
    A("* **%d archetypes**: %s" % (len(arches), ", ".join(a["label"] for a in arches)))
    A("* **%d states**: %s" % (len(states), ", ".join("`%s`" % s for s in states)))
    A("* **%d directions per state**: down, left, right, up - no state is missing" % len(DIRS))
    A("* every frame is exactly **16x16 px**, RGBA, hard-edged (no anti-aliasing,")
    A("  no semi-transparent pixels)")
    A("* every colour in every frame is one of the **%d colours of Pack 1's" % len(PALETTE))
    A("  palette** (Top-Down 16 Starter) - not a similar palette, the same one,")
    A("  so these characters drop straight into Pack 1 maps")
    A("* **%d frame PNGs** in `chars/`, plus %d per-animation sheets, one combined"
      % (len(frames), len(anim_sheets)))
    A("  sheet with a CSV index, and a labelled zoom contact sheet")
    A("")
    A("## Contents")
    A("")
    A("| Folder | Files | What it is |")
    A("|---|---|---|")
    A("| `chars/` | %d | one PNG per frame: `chars/<archetype>/<state>/<direction>/frame_NN.png` |" % len(frames))
    A("| `sheets/` | %d | one sheet per archetype+state (a row per direction), the combined sheet + CSV, the palette chart |" % n_files("sheets"))
    A("| `preview/` | %d | itch cover, hero image, labelled zoom contact sheet |" % n_files("preview"))
    A("| `tools/` | %d | `build_pack.py` (regenerates every frame and sheet), `verify_pack.py` (re-checks every file), `palette_reference.txt` |" % n_files("tools"))
    A("| root | %d | `README.md`, `LICENSE.txt` |" % n_files(""))
    A("")
    A("## States, directions, frame counts and playback FPS")
    A("")
    A("Every state ships all four directions. This is the whole point of the pack:")
    A("")
    A("| State | Frames per direction | Playback FPS | Directions shipped | Coverage |")
    A("|---|---|---|---|---|")
    for st in states:
        A("| `%s` | %d | %d | %s | %d of %d |"
          % (st, STATES[st]["frames"], STATES[st]["fps"],
             ", ".join("`%s`" % d for d in DIRS), len(DIRS), len(DIRS)))
    A("")
    A("Frame 1 is the first file in each folder (`frame_01.png`). Play the")
    A("frames in order and repeat: frame 1 follows the last frame. A %d-frame walk"
      % STATES["walk"]["frames"] if "walk" in states else "")
    A("at %d fps is %.2f s per cycle." % (STATES["walk"]["fps"], STATES["walk"]["frames"] / float(STATES["walk"]["fps"])))
    A("")
    A("## Archetypes")
    A("")
    A("| Archetype | Folder | States | Frames per direction | Frame PNGs |")
    A("|---|---|---|---|---|")
    for a in arches:
        per_dir = sum(STATES[st]["frames"] for st in states)
        A("| `%s` (%s) | `chars/%s/` | %s | %d | %d |"
          % (a["key"], a["label"], a["key"], ", ".join("`%s`" % s for s in states),
             per_dir, per_dir * len(DIRS)))
    A("")
    A("## Slicing geometry, in numbers")
    A("")
    A("* **Every frame is exactly 16x16 px**, RGBA. No padding, no margin, no spacing.")
    A("* Each frame is its own file, so no slicing is needed for the frame folders.")
    A("* **Per-animation sheets** (`sheets/<archetype>_<state>_sheet.png`):")
    A("  one column per frame, **one row per direction**, no margin, no spacing,")
    A("  cell = 16x16. **Row order is always down, left, right, up** (row 1 = down).")
    A("  A walk sheet is therefore %d columns x %d rows = %dx%d px."
      % (STATES["walk"]["frames"], len(DIRS), TILE * STATES["walk"]["frames"], TILE * len(DIRS)))
    A("* **Combined sheet** `sheets/combined_chars_sheet.png`: **%d columns x %d rows"
      % (cols, nrows))
    A("  = %dx%d px**, cell 16x16, pitch 16 px both ways, no margin. Rows run"
      % (comb[1]["w"], comb[1]["h"]))
    A("  archetype by archetype, and inside an archetype one row per state, and")
    A("  inside a state one row per direction in the order down, left, right, up.")
    A("  A row of a shorter state (idle, %d frames) uses the first %d of the %d"
      % (STATES["idle"]["frames"], STATES["idle"]["frames"], cols))
    A("  columns; the rest of that row is empty. Every populated cell is listed")
    A("  with its exact `x, y, width, height` in `sheets/combined_chars_sheet.csv`,")
    A("  columns `index,file,col,row,x,y,width,height` (`file` is the frame PNG")
    A("  this cell duplicates, relative to the pack root).")
    A("* The frame PNGs are the source of truth: every sheet is pasted from them,")
    A("  and `tools/verify_pack.py` re-checks every sheet cell against its frame")
    A("  file pixel by pixel, so the sheets and the per-frame folders cannot")
    A("  disagree.")
    A("")
    A("## File index - what each file is, and where you can see it")
    A("")
    A("* `preview/contact_sheet_zoom.png` shows every frame of every animation at")
    A("  5x, with the archetype, state, FPS, direction and frame number printed")
    A("  on it. Any filename below can be found on that one image.")
    A("* `preview/hero_1280x720.png` and `preview/cover_630x500.png` show the")
    A("  characters standing on a crop of Pack 1's demo map.")
    A("")
    A("| Path | What it is | Appears in |")
    A("|---|---|---|")
    for a in arches:
        for st in states:
            for d in DIRS:
                n = STATES[st]["frames"]
                first = frame_path(a["key"], st, d, 0)
                A("| `%s` ... `frame_%02d.png` | %s, %s, facing %s - %d frames | contact sheet: \"%s - %s\" block, %s row |"
                  % (first, n, a["label"], st, d, n, a["label"].upper(),
                     st.upper(), d.upper()))
    for s in anim_sheets:
        A("| `%s` | %s %s sheet - %d columns x %d rows, row order down, left, right, up, %dx%d px | contact sheet: \"%s - %s\" block |"
          % (s["path"], s["arch"], s["state"], s["cols"], s["rows"], s["w"], s["h"],
             s["arch"].upper(), s["state"].upper()))
    A("| `sheets/combined_chars_sheet.png` | all %d frames on one sheet, %d columns x %d rows | not shown in a preview; documented above and in the CSV |" % (len(frames), cols, nrows))
    A("| `sheets/combined_chars_sheet.csv` | the exact `x, y, width, height` of every cell in the combined sheet | - |")
    A("| `sheets/palette.png` | the %d-colour palette chart, %s px | - |" % (len(PALETTE), PALETTE_CHART_SIZE))
    A("| `preview/cover_630x500.png` | itch cover image (%s backdrop) | is a preview image |"
      % ("Pack 1 map" if used_map else "flat colour"))
    A("| `preview/hero_1280x720.png` | hero image, 3 archetypes x 4 directions at 8x (%s backdrop) | is a preview image |"
      % ("Pack 1 map" if used_map else "flat colour"))
    A("| `preview/contact_sheet_zoom.png` | every animation, frame by frame, labelled (%s) | is a preview image |" % CONTACT_SHEET_SIZE)
    A("| `tools/build_pack.py` | regenerates every frame, sheet and preview from code | - |")
    A("| `tools/verify_pack.py` | re-checks size, palette, alpha, coverage, sheets vs frames, README vs disk | - |")
    A("| `tools/palette_reference.txt` | the palette Pack 1 uses, frozen from Pack 1's own builder | - |")
    A("| `README.md` | this file | - |")
    A("| `LICENSE.txt` | the SpriteFoundry asset licence | - |")
    A("")
    A("## Licence - the questions buyers actually ask")
    A("")
    A("The full text is `LICENSE.txt`. In plain English:")
    A("")
    A("| Question | Answer |")
    A("|---|---|")
    A("| Can I use these in a commercial game? | **Yes**, including a game you sell. |")
    A("| Can I ship on Google Play / the App Store / Steam / itch.io? | **Yes**, any storefront. |")
    A("| Do I have to credit SpriteFoundry? | **No** - credit is appreciated, never required. |")
    A("| Can I modify, recolour, edit or slice the art? | **Yes**, and you may mix it with your own art. |")
    A("| Can I redistribute or resell the assets, modified or not? | **No** - not on their own, not inside another asset pack, template or asset store upload. |")
    A("| Can I build a game that looks like our preview images? | **Yes.** The layouts on `preview/cover_630x500.png`, `preview/hero_1280x720.png` and the contact sheet are demo compositions, and you may recreate them - or anything like them - in a shipped game. |")
    A("| Can I use these in an AI/ML training dataset? | **No.** |")
    A("| Do the same rights apply to every tier? | **Yes** - identical rights, free or paid. |")
    A("")
    A("## Palette and Pack 1 compatibility")
    A("")
    A("This pack paints with the **same %d colours as Pack 1, Top-Down 16 Starter** -" % len(PALETTE))
    A("not a similar palette, the same one. Every colour in every frame is one of")
    A("those %d values, read from Pack 1's own pack builder at build time (`%s`)." % (len(PALETTE), PALETTE_SOURCE))
    A("This version uses %d of the %d: the frames are a subset, not the whole set." % (n_used, len(PALETTE)))
    A("`sheets/palette.png` charts all %d, so a colour you need in order to recolour" % len(PALETTE))
    A("or extend a character by hand is already in the set.")
    A("`tools/verify_pack.py` re-reads Pack 1's palette and fails if a single")
    A("pixel is outside it, so a character always reads as part of the same")
    A("world: drop these frames onto a Pack 1 grass, dirt, stone or wood map and")
    A("nothing clashes.")
    A("")
    A("## Rebuild from source")
    A("")
    A("Standard library only, no pip installs, no image libraries:")
    A("")
    A("```")
    A("python3 tools/build_pack.py     # rebuild every frame, sheet and preview")
    A("python3 tools/verify_pack.py    # re-check every file, exit 0 = all pass")
    A("```")
    A("")
    A("Previews are composited over a crop of Pack 1's demo map when that pack is")
    A("next to this one; without it they are composited over a flat background,")
    A("and the frames and sheets are byte-identical either way.")
    A("")
    return "\n".join(x for x in lines if x is not None)


# ------------------------------------------------------------------- main ---
PALETTE_CHART_SIZE = "128x96"
CONTACT_SHEET_SIZE = "zoom contact sheet"


def write_palette_ref(root):
    lines = ["# SpriteFoundry - palette reference for the Top-Down 16 Chars pack.",
             "# Generated by tools/build_pack.py; do not edit by hand.",
             "# Source of truth: Pack 1's builder, %s" % PACK1_BUILDER,
             "# base = the %d colours Pack 1's free pack and its maps use" % len(PALETTE),
             "# ext  = Pack 1's paid-tier extension, not used by this pack"]
    p1 = find_pack1_builder(root)
    if p1 is not None:
        lines.append("# pack1 builder md5: %s" % md5_of(p1))
    for n, h in PALETTE:
        lines.append("base %s %s" % (n, h))
    for n, h in PALETTE_EXTRA:
        lines.append("ext %s %s" % (n, h))
    (root / PALETTE_REF).write_text("\n".join(lines) + "\n")


def copy_licence(root):
    for cand in (root.parent / PACK1_LICENCE, root / ".." / PACK1_LICENCE,
                 root.parent / LICENCE_FALLBACK, root / ".." / LICENCE_FALLBACK):
        if cand.is_file():
            data = cand.read_bytes()
            got = hashlib.md5(data).hexdigest()
            if got != PACK1_LICENCE_MD5:
                raise SystemExit("Pack 1 licence at %s is not the expected file "
                                 "(md5 %s)" % (cand, got))
            (root / "LICENSE.txt").write_bytes(data)
            return got
    if (root / "LICENSE.txt").is_file():
        return hashlib.md5((root / "LICENSE.txt").read_bytes()).hexdigest()
    raise SystemExit("Pack 1's LICENSE.txt is not next to this pack; copy it in and retry.")


def main():
    ap = argparse.ArgumentParser(
        description="Build the Top-Down 16 Chars Starter pack: the three "
                    "archetypes and the two states this download contains.")
    ap.add_argument("--out", default=None, help="pack root (default: parent of tools/)")
    args, unknown = ap.parse_known_args()
    if unknown:
        # Nothing has been read or written at this point, so refusing here
        # cannot leave a half-built tree behind.
        raise SystemExit(
            "build_pack.py: unknown argument(s): %s\n"
            "This builder builds exactly what this download contains - the "
            "archetypes hero, villager and rogue, in the states idle and walk, "
            "in all four directions - and takes no tier, state or archetype "
            "argument. Nothing was written." % " ".join(unknown))
    root = Path(args.out).resolve() if args.out else Path(__file__).resolve().parent.parent
    arches = list(ARCHETYPES)
    states = list(STATE_ORDER)
    print("SpriteFoundry - %s v%s" % (PACK_NAME, VERSION))
    print("  palette: %d colours from %s" % (len(PALETTE), PALETTE_SOURCE))
    check_colours()
    for sub in ("chars", "sheets", "preview"):
        p = root / sub
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)
    print("  frames:")
    frames = build_frames(root, arches, states)
    anim = build_anim_sheets(root, frames, arches, states)
    comb = build_combined(root, frames, arches, states)
    global PALETTE_CHART_SIZE, CONTACT_SHEET_SIZE
    PALETTE_CHART_SIZE = build_palette_chart(root)
    made, CONTACT_SHEET_SIZE = build_previews(root, frames, arches, states)
    write_palette_ref(root)
    got = copy_licence(root)
    (root / "README.md").write_text(
        build_readme(root, arches, states, anim, comb, frames, made[0][1]))
    print("  frames: %d  anim sheets: %d  combined: %dx%d (%d cells)"
          % (len(frames), len(anim), comb[1]["w"], comb[1]["h"], len(comb[2])))
    print("  palette chart: %s   licence md5: %s" % (PALETTE_CHART_SIZE, got))
    print("  done -> %s" % root)


if __name__ == "__main__":
    main()
