#!/usr/bin/env python3
"""
PJ06 EXTRA — SHERLOCK HOLMES: THE SCARLET CIPHER (build/wave3_assets/)
Pure-Python zero-dependency generator for strictly zero-clash TMS9918A SCREEN 2
Bayer-dithered Victorian London illustrations & UI assets:
  pj06_adv_holmes.rom — Command-Select Mystery Adventure PoC (Portopia / Snatcher / MSX style)
    - 4 Atmospheric 176x128px (22x16 tiles) Bayer-Dithered Victorian London Scenes:
        0: 221B BAKER ST   (Foggy London twilight + Big Ben + roaring fireplace + Holmes silhouette)
        1: MANOR STUDY     (Grand bookcase + smashed wall safe + 11:15 clock + scarlet cipher desk)
        2: THAMES DOCK     (Midnight river mist + gas streetlamp ripples + moored launch + crates)
        3: CRIMSON VAULT   (Vaulted stone dungeon + lantern glow + open scarlet sapphire chest + suspect)
"""
import math
import os
import struct
import sys
import zlib

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8
from gen_tactics_assets import stamp_crisp_font


class Canvas:
    """Zero-dependency Pure-Python RGB drawing canvas (with rect, line, ellipse, polygon, PNG export)."""
    def __init__(self, w, h, bg=(0, 0, 0)):
        self.w = w
        self.h = h
        self.px = [[bg] * w for _ in range(h)]

    def pset(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[iy][ix] = col

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        ix0, iy0 = max(0, int(x0)), max(0, int(y0))
        ix1, iy1 = min(self.w - 1, int(x1)), min(self.h - 1, int(y1))
        if fill is not None:
            for y in range(iy0, iy1 + 1):
                row = self.px[y]
                for x in range(ix0, ix1 + 1):
                    row[x] = fill
        if outline is not None:
            for w in range(width):
                for x in range(ix0, ix1 + 1):
                    self.pset(x, iy0 + w, outline)
                    self.pset(x, iy1 - w, outline)
                for y in range(iy0, iy1 + 1):
                    self.pset(ix0 + w, y, outline)
                    self.pset(ix1 - w, y, outline)

    def line(self, x0, y0, x1, y1, fill, width=1):
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            for dy in range(-(width // 2), (width + 1) // 2):
                for dx in range(-(width // 2), (width + 1) // 2):
                    self.pset(x + dx, y + dy, fill)

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None):
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        rx = max(0.5, (x1 - x0) * 0.5)
        ry = max(0.5, (y1 - y0) * 0.5)
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            ny = (y - cy) / ry
            ny2 = ny * ny
            if ny2 > 1.0:
                continue
            for x in range(max(0, int(x0)), min(self.w, int(x1) + 1)):
                nx = (x - cx) / rx
                d2 = nx * nx + ny2
                if fill is not None and d2 <= 1.0:
                    self.px[y][x] = fill
                elif outline is not None and 0.78 <= d2 <= 1.05:
                    self.px[y][x] = outline

    def polygon(self, pts, fill):
        ys = [p[1] for p in pts]
        ymin = max(0, int(min(ys)))
        ymax = min(self.h - 1, int(max(ys)))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            row = self.px[y]
            for k in range(0, len(xs) - 1, 2):
                a = max(0, int(math.ceil(xs[k])))
                b = min(self.w - 1, int(math.floor(xs[k + 1])))
                for x in range(a, b + 1):
                    row[x] = fill

    def arc(self, x0, y0, x1, y1, deg0, deg1, fill, width=1):
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        rx = (x1 - x0) * 0.5
        ry = (y1 - y0) * 0.5
        steps = max(24, int(abs(deg1 - deg0) * 2))
        for i in range(steps + 1):
            ang = math.radians(deg0 + (deg1 - deg0) * i / steps)
            x = cx + rx * math.cos(ang)
            y = cy + ry * math.sin(ang)
            for dy in range(-(width // 2), (width + 1) // 2):
                for dx in range(-(width // 2), (width + 1) // 2):
                    self.pset(x + dx, y + dy, fill)

    def paste(self, other, ox, oy):
        for y in range(other.h):
            for x in range(other.w):
                self.pset(ox + x, oy + y, other.px[y][x])

    def save_png(self, path, scale=2):
        W, H = self.w * scale, self.h * scale
        raw = bytearray()
        for y in range(self.h):
            row_bytes = bytearray([0])
            for x in range(self.w):
                r, g, b = self.px[y][x]
                row_bytes.extend([r, g, b] * scale)
            for _ in range(scale):
                raw.extend(row_bytes)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)


# Authentic MSX1 TMS9918A 15-color RGB palette (indices 1..15)
MSX1_PAL = {
    1:  (0,   0,   0),     # Black
    2:  (33,  200, 66),    # Medium Green
    3:  (94,  220, 120),   # Light Green
    4:  (84,  85,  237),   # Dark Blue
    5:  (125, 118, 252),   # Light Blue
    6:  (212, 82,  77),    # Dark Red / Mahogany
    7:  (66,  235, 245),   # Cyan
    8:  (252, 85,  84),    # Medium Red / Crimson
    9:  (255, 121, 120),   # Light Red
    10: (212, 193, 84),    # Dark Yellow / Brass / Gaslight Gold
    11: (230, 206, 128),   # Light Yellow / Warm Glow
    12: (33,  176, 59),    # Dark Green
    13: (201, 91,  186),   # Magenta
    14: (204, 204, 204),   # Soft Gray / Fog / Stone
    15: (255, 255, 255),   # Pure White
}

VIC_COLS = [1, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15]
BAYER4 = [
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
]


def rgb_dist2(a, b):
    dr = a[0] - b[0]
    dg = a[1] - b[1]
    db = a[2] - b[2]
    return dr * dr * 2 + dg * dg * 4 + db * db


def encode_scene_tms9918(cv):
    """Convert 176x128 RGB Canvas into strictly 0-clash TMS9918A SCREEN 2 Bank0+Bank1 tile streams."""
    dith = [[None] * 176 for _ in range(128)]
    for y in range(128):
        for x in range(176):
            r, g, b = cv.px[y][x]
            t = (BAYER4[y & 3][x & 3] - 7.5) * 3.4
            dith[y][x] = (
                max(0, min(255, int(r + t))),
                max(0, min(255, int(g + t))),
                max(0, min(255, int(b + t))),
            )

    pgt = bytearray()
    pct = bytearray()
    recon = Canvas(176, 128)

    for ty in range(16):
        for tx in range(22):
            for ly in range(8):
                y = ty * 8 + ly
                strip = [dith[y][tx * 8 + lx] for lx in range(8)]
                cands = set([1])
                for s in strip:
                    best_c = min(VIC_COLS, key=lambda c: rgb_dist2(s, MSX1_PAL[c]))
                    cands.add(best_c)
                cands = sorted(cands)
                if len(cands) == 1:
                    c0 = cands[0]
                    fg, bg = c0, 1
                    bits = 0xFF if c0 != 1 else 0x00
                else:
                    best_err = 10**18
                    best_pair = (15, 1, 0)
                    for i in range(len(cands)):
                        for j in range(i + 1, len(cands)):
                            ca, cb = cands[i], cands[j]
                            pa, pb = MSX1_PAL[ca], MSX1_PAL[cb]
                            err = 0
                            bits_j = 0
                            for lx, s in enumerate(strip):
                                da = rgb_dist2(s, pa)
                                db = rgb_dist2(s, pb)
                                if db < da:
                                    err += db
                                    bits_j |= (0x80 >> lx)
                                else:
                                    err += da
                            if err < best_err:
                                best_err = err
                                best_pair = (cb, ca, bits_j)
                    fg, bg, bits = best_pair
                pgt.append(bits)
                pct.append((fg << 4) | bg)
                for lx in range(8):
                    col = fg if (bits & (0x80 >> lx)) else bg
                    recon.pset(tx * 8 + lx, y, MSX1_PAL[col])
    return bytes(pgt), bytes(pct), recon


def rle_compress(data):
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        run = 1
        while i + run < n and data[i + run] == data[i] and run < 129:
            run += 1
        if run >= 3:
            out.append(0x80 | (run - 3))
            out.append(data[i])
            i += run
        else:
            lit_start = i
            while i < n and (i - lit_start) < 128:
                r2 = 1
                while i + r2 < n and data[i + r2] == data[i] and r2 < 3:
                    r2 += 1
                if r2 >= 3:
                    break
                i += 1
            lit_len = i - lit_start
            out.append(lit_len - 1)
            out.extend(data[lit_start:i])
    out.append(0xFF)
    return bytes(out)


# ============================================================================
# 4 HAND-CRAFTED VICTORIAN LONDON MYSTERY SCENE ILLUSTRATIONS (176x128 RGB)
# ============================================================================
def draw_scene_baker_st():
    c = Canvas(176, 128, (18, 12, 20))
    for y in range(0, 86, 4):
        c.line(0, y, 175, y, (42, 22, 24))
    for x in range(0, 176, 16):
        c.line(x, 0, x, 86, (54, 26, 28))
    c.rect(0, 86, 175, 127, fill=(72, 34, 28))
    c.line(0, 86, 175, 86, (205, 168, 82))
    c.rect(0, 106, 175, 127, fill=(28, 14, 16))

    # Tall Arched Foggy London Window (x=10..70, y=10..80) with Big Ben & Moon!
    for y in range(12, 80):
        t = (y - 12) / 68.0
        col = (int(28 + 86 * t), int(38 + 94 * t), int(102 + 110 * t))
        c.line(12, y, 68, y, col)
    c.ellipse(20, 18, 32, 30, fill=(248, 242, 205))
    c.rect(44, 34, 58, 78, fill=(10, 14, 42))
    c.polygon([(44, 34), (51, 18), (58, 34)], fill=(10, 14, 42))
    c.rect(47, 40, 55, 48, fill=(238, 212, 118))  # Big Ben glowing dial!
    c.rect(12, 62, 38, 78, fill=(14, 18, 44))
    c.rect(22, 54, 28, 62, fill=(14, 18, 44))
    c.rect(10, 12, 70, 80, outline=(205, 172, 84), width=2)
    c.line(40, 12, 40, 80, (176, 138, 64), width=2)
    c.line(10, 46, 70, 46, (176, 138, 64), width=2)

    # Roaring Hearth Fireplace (Right: x=112..168, y=42..106)
    c.rect(112, 42, 168, 106, fill=(122, 104, 98))
    c.rect(108, 39, 172, 45, fill=(214, 194, 126))
    c.rect(122, 62, 158, 104, fill=(10, 8, 8))
    c.polygon([(126, 102), (140, 70), (154, 102)], fill=(238, 88, 66))
    c.polygon([(132, 102), (140, 80), (148, 102)], fill=(246, 214, 118))
    c.polygon([(137, 102), (140, 90), (143, 102)], fill=(255, 255, 244))
    c.ellipse(134, 16, 146, 28, fill=(240, 218, 128))
    c.ellipse(138, 19, 142, 25, fill=(255, 255, 255))

    # SHERLOCK HOLMES ICONIC DEERSTALKER & PIPE SILHOUETTE!
    c.ellipse(52, 42, 116, 124, fill=(176, 134, 68))
    c.polygon([(46, 127), (64, 84), (104, 84), (118, 127)], fill=(14, 14, 22))
    c.ellipse(70, 52, 98, 82, fill=(18, 16, 24))
    c.polygon([(60, 58), (84, 43), (108, 58), (98, 63), (70, 63)], fill=(10, 10, 18))
    c.line(94, 74, 108, 80, (205, 154, 76), width=2)
    c.ellipse(106, 74, 114, 82, fill=(192, 92, 54))
    c.pset(110, 75, (255, 112, 84))
    c.arc(106, 52, 122, 72, 180, 350, (216, 216, 224))
    c.arc(110, 34, 126, 54, 20, 200, (216, 216, 224))
    c.rect(0, 0, 175, 127, outline=(204, 204, 204), width=1)
    return c


def draw_scene_manor_study():
    c = Canvas(176, 128, (20, 14, 20))
    # Grand Bookcase Left
    c.rect(6, 8, 66, 94, fill=(102, 44, 36))
    for sy in range(14, 90, 16):
        c.rect(10, sy, 62, sy + 12, fill=(24, 14, 16))
        for bx in range(12, 60, 5):
            col = [(204, 78, 68), (216, 190, 84), (52, 164, 76), (88, 96, 220)][(bx + sy) % 4]
            c.rect(bx, sy + 2, bx + 3, sy + 11, fill=col)

    # Smashed Wall Safe Hanging Ajar Center
    c.rect(76, 22, 118, 64, fill=(166, 168, 178))
    c.rect(80, 26, 114, 60, fill=(8, 8, 14))
    c.polygon([(114, 26), (132, 20), (132, 66), (114, 60)], fill=(204, 204, 210))
    c.ellipse(120, 38, 128, 46, fill=(234, 206, 112))
    c.rect(86, 50, 108, 58, fill=(238, 76, 76))  # Scarlet cushion

    # Grandfather Clock Frozen at 11:15 Right
    c.rect(140, 12, 166, 102, fill=(122, 54, 40))
    c.polygon([(138, 12), (153, 4), (168, 12)], fill=(192, 158, 80))
    c.ellipse(144, 18, 162, 36, fill=(252, 252, 246))
    c.line(153, 27, 150, 22, (0, 0, 0), width=2)
    c.line(153, 27, 160, 27, (0, 0, 0), width=1)
    c.rect(148, 44, 158, 84, fill=(18, 14, 16))
    c.line(153, 46, 153, 74, (226, 198, 98))
    c.ellipse(150, 72, 156, 78, fill=(238, 210, 118))

    # Mahogany Desk Foreground with Scarlet Cipher Note & Blue Thames Clay Footprints!
    c.rect(0, 96, 175, 127, fill=(44, 28, 26))
    c.polygon([(20, 92), (130, 92), (144, 122), (8, 122)], fill=(166, 76, 58))
    c.polygon([(52, 98), (94, 98), (98, 114), (48, 114)], fill=(248, 240, 206))
    c.line(56, 102, 88, 102, (36, 26, 26))
    c.line(56, 106, 82, 106, (36, 26, 26))
    c.ellipse(80, 105, 90, 113, fill=(250, 78, 78))
    c.ellipse(146, 110, 156, 116, fill=(96, 118, 226))
    c.ellipse(156, 116, 166, 122, fill=(96, 118, 226))
    c.rect(0, 0, 175, 127, outline=(204, 204, 204), width=1)
    return c


def draw_scene_thames_dock():
    c = Canvas(176, 128, (12, 18, 56))
    for y in range(0, 78):
        t = y / 78.0
        col = (int(16 + 84 * t), int(24 + 92 * t), int(68 + 108 * t))
        c.line(0, y, 175, y, col)

    # Distant Warehouse & Bridge Towers in London Fog
    c.rect(0, 48, 42, 78, fill=(18, 24, 62))
    c.polygon([(0, 48), (21, 34), (42, 48)], fill=(18, 24, 62))
    c.rect(58, 30, 70, 78, fill=(22, 28, 68))
    c.rect(118, 30, 130, 78, fill=(22, 28, 68))
    c.line(42, 58, 175, 58, (26, 34, 78), width=3)
    c.line(70, 38, 118, 38, (26, 34, 78), width=2)

    # Thames Water + Shimmering Golden Lamp Ripples
    c.rect(0, 78, 175, 127, fill=(22, 34, 118))
    for y in range(80, 112, 4):
        w = max(6, 30 - (y - 80) // 2)
        c.line(140 - w, y, 140 + w, y, (232, 206, 122))
        c.line(30, y + 2, 66, y + 2, (82, 162, 232))

    # Moored Steam Launch
    c.polygon([(22, 82), (88, 82), (80, 92), (30, 92)], fill=(26, 18, 22))
    c.rect(42, 70, 68, 82, fill=(176, 162, 152))
    c.rect(48, 73, 56, 78, fill=(238, 214, 120))
    c.rect(60, 62, 65, 72, fill=(20, 20, 28))

    # Foreground Timber Pier & Crate
    c.polygon([(92, 96), (175, 90), (175, 127), (76, 127)], fill=(84, 54, 42))
    c.rect(104, 82, 132, 108, fill=(156, 108, 60), outline=(58, 34, 20))
    c.line(104, 82, 132, 108, (58, 34, 20))

    # Victorian Cast-Iron Gas Streetlamp with Warm Golden Aura
    c.ellipse(122, 6, 166, 48, fill=(186, 168, 98))
    c.ellipse(132, 14, 156, 38, fill=(240, 218, 136))
    c.rect(140, 20, 148, 32, fill=(255, 255, 248))
    c.line(144, 32, 144, 114, (16, 16, 22), width=3)
    c.polygon([(136, 20), (144, 12), (152, 20)], fill=(16, 16, 22))

    # Dropped Brass Key & Silver Signet Ring glinting on pier!
    c.ellipse(112, 114, 120, 120, fill=(238, 212, 112))
    c.ellipse(128, 116, 134, 122, fill=(236, 242, 250))
    c.rect(0, 0, 175, 127, outline=(204, 204, 204), width=1)
    return c


def draw_scene_crimson_vault():
    c = Canvas(176, 128, (14, 12, 20))
    for r in range(84, 38, -8):
        shade = 64 + (84 - r) * 3
        c.arc(88 - r, 104 - r, 88 + r, 104 + r, 180, 360, (shade, shade, shade + 12), width=5)
    c.rect(0, 96, 175, 127, fill=(58, 54, 72))
    c.ellipse(26, 92, 150, 124, fill=(168, 138, 80))

    # Hanging Vault Lantern
    c.line(88, 0, 88, 18, (186, 186, 196), width=2)
    c.ellipse(70, 12, 106, 46, fill=(182, 148, 76))
    c.rect(83, 20, 93, 34, fill=(255, 246, 182))
    c.rect(86, 24, 90, 30, fill=(255, 255, 255))

    # Cornered Suspect Silhouette (Butler Barnaby in Victorian tailcoat!)
    c.ellipse(44, 48, 62, 66, fill=(228, 196, 156))
    c.polygon([(34, 102), (42, 66), (64, 66), (72, 102)], fill=(18, 18, 30))
    c.polygon([(48, 66), (53, 82), (58, 66)], fill=(248, 248, 248))
    c.ellipse(48, 54, 51, 57, fill=(10, 10, 10))
    c.ellipse(55, 54, 58, 57, fill=(10, 10, 10))

    # Open Scarlet Sapphire Jewel Chest on Stone Pedestal
    c.rect(104, 90, 140, 114, fill=(146, 146, 156))
    c.rect(100, 74, 144, 92, fill=(202, 162, 70))
    c.polygon([(100, 74), (108, 58), (150, 58), (144, 74)], fill=(162, 64, 54))
    c.polygon([(122, 64), (132, 74), (122, 84), (112, 74)], fill=(252, 82, 82))
    c.polygon([(122, 68), (127, 74), (122, 80), (117, 74)], fill=(255, 214, 214))
    c.line(122, 56, 122, 64, (255, 255, 255))
    c.line(114, 74, 106, 74, (255, 255, 255))
    c.line(130, 74, 138, 74, (255, 255, 255))
    c.rect(0, 0, 175, 127, outline=(204, 204, 204), width=1)
    return c


def build_adv_holmes_assets():
    builders = [
        ("BAKER_ST", draw_scene_baker_st),
        ("MANOR",    draw_scene_manor_study),
        ("THAMES",   draw_scene_thames_dock),
        ("VAULT",    draw_scene_crimson_vault),
    ]
    preview = Canvas(176 * 2, 128 * 2)
    scene_blobs = []
    for idx, (name, fn) in enumerate(builders):
        cv = fn()
        pgt, pct, recon = encode_scene_tms9918(cv)
        pgt0, pgt1 = pgt[:1408], pgt[1408:]
        pct0, pct1 = pct[:1408], pct[1408:]
        c_pgt0 = rle_compress(pgt0)
        c_pct0 = rle_compress(pct0)
        c_pgt1 = rle_compress(pgt1)
        c_pct1 = rle_compress(pct1)
        tot = len(c_pgt0) + len(c_pct0) + len(c_pgt1) + len(c_pct1)
        print(f"Scene {idx} ({name:8s}): raw=5632B -> RLE={tot:4d}B (p0={len(c_pgt0)}, c0={len(c_pct0)}, p1={len(c_pgt1)}, c1={len(c_pct1)})")
        scene_blobs.append((c_pgt0, c_pct0, c_pgt1, c_pct1))
        preview.paste(recon, (idx % 2) * 176, (idx // 2) * 128)

    preview.save_png(os.path.join(BASE_DIR, "build", "verify_adv_art_preview.png"), scale=2)

    for idx, (p0, c0, p1, c1) in enumerate(scene_blobs):
        with open(os.path.join(OUT_DIR, f"adv_s{idx}_p0.bin"), "wb") as f: f.write(p0)
        with open(os.path.join(OUT_DIR, f"adv_s{idx}_c0.bin"), "wb") as f: f.write(c0)
        with open(os.path.join(OUT_DIR, f"adv_s{idx}_p1.bin"), "wb") as f: f.write(p1)
        with open(os.path.join(OUT_DIR, f"adv_s{idx}_c1.bin"), "wb") as f: f.write(c1)

    # Shared Right-Panel UI Tiles (placed at tiles 180..255 in BOTH Bank 0 & Bank 1!)
    ui_pgt = bytearray(76 * 8)
    ui_pct = bytearray(76 * 8)

    def put_ui(local_idx, rows, cmap, bg_col, label):
        verify_8x8(rows, cmap, label)
        put_tile(ui_pgt, ui_pct, local_idx, rows, cmap, bg_col)

    put_ui(0, ["........"] * 8, {".": 1}, 1, "ADV_VOID")                              # tile 180
    put_ui(1, ["...#...."] * 8, {".": 1, "#": 10}, 1, "ADV_DIV_V")                    # tile 181: Victorian Brass divider
    put_ui(2, ["........","..#.....","..##....","..###...","..####..","..###...","..##....","........"], {".": 1, "#": 11}, 1, "ADV_ARW")  # tile 182: Amber '>'
    put_ui(3, ["........","......#.",".....##.",".#..##..",".####...","..##....","........","........"], {".": 1, "#": 3}, 1, "ADV_CHK")    # tile 183: Emerald check!
    put_ui(4, ["........",".######.",".#....#.",".#....#.",".#....#.",".######.","........","........"], {".": 1, "#": 4}, 1, "ADV_EMP")    # tile 184: Dim empty box
    put_ui(5, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 10}, 1, "ADV_HBAR")  # tile 185: Brass horiz bar
    put_ui(6, ["........","WWWWWWWW","GGGGGGGG","BBBBBBBB","........","........","........","........"], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "ADV_BEZ") # tile 186

    # Crisp Non-Touching 6x7 ASCII (32..95) at local_idx 12..75 (= tiles 192..255!)
    tmp_p = bytearray(2048)
    tmp_c = bytearray(2048)
    stamp_crisp_font(tmp_p, tmp_c, base_offset=0, fg_col=15, bg_col=1)
    ui_pgt[12 * 8 : 76 * 8] = tmp_p[32 * 8 : 96 * 8]
    ui_pct[12 * 8 : 76 * 8] = tmp_c[32 * 8 : 96 * 8]

    with open(os.path.join(OUT_DIR, "adv_ui_pgt.bin"), "wb") as f: f.write(ui_pgt)
    with open(os.path.join(OUT_DIR, "adv_ui_pct.bin"), "wb") as f: f.write(ui_pct)

    tot_rle = sum(len(x) for b in scene_blobs for x in b)
    print(f"Total 4-Scene RLE size = {tot_rle}B ({tot_rle/32768*100:.1f}% of 32KB ROM!), UI={len(ui_pgt)*2}B, 0 clashes!")


if __name__ == "__main__":
    build_adv_holmes_assets()
