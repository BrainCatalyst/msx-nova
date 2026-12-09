#!/usr/bin/env python3
"""
Production Dark-Fantasy Battle Asset Generator for SHARD OF THE ECLIPSE
Generates:
  Backgrounds (160x148 4bpp = 11,840B each):
    - bg_plains.bin, bg_dungeon.bin, bg_cavern.bin, bg_tower.bin, bg_citadel.bin
  Monsters (Production Dark-Fantasy Pixel Art with volumetric shading & texture):
    64x64 (2,048B): mon_slime, mon_wolf, mon_bat, mon_wisp
    80x80 (3,200B): mon_skel, mon_lurker, mon_golem, mon_dknight, mon_fiend, mon_wyvern
    96x96 (4,608B): mon_warden, mon_wyrm, mon_witch, mon_cryptlord, mon_malakor
"""
import os
import math

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(OUT_DIR, exist_ok=True)

def pack_4bpp_rows(rows, width):
    out = bytearray()
    for row in rows:
        for x in range(0, width, 2):
            p0 = row[x] & 0x0F
            p1 = row[x + 1] & 0x0F
            out.append((p0 << 4) | p1)
    return out

def save_asset(name, rows, w):
    with open(os.path.join(OUT_DIR, name), "wb") as f:
        f.write(pack_4bpp_rows(rows, w))

# --- Pixel-Art Drawing Primitives ---
def pset(rows, x, y, c):
    H, W = len(rows), len(rows[0])
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < W and 0 <= iy < H:
        rows[iy][ix] = c

def pget(rows, x, y):
    H, W = len(rows), len(rows[0])
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < W and 0 <= iy < H:
        return rows[iy][ix]
    return 0

def line(rows, x0, y0, x1, y1, c):
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    for i in range(steps + 1):
        t = i / steps
        pset(rows, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)

def fill_poly(rows, pts, c):
    H, W = len(rows), len(rows[0])
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        fy = y + 0.5
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= fy < y2p) or (y2p <= fy < y1p):
                t = (fy - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.floor(xs[i])))
            xb = min(W - 1, int(math.ceil(xs[i + 1])))
            for x in range(xa, xb + 1):
                rows[y][x] = c

def fill_ellipse(rows, cx, cy, rx, ry, c):
    H, W = len(rows), len(rows[0])
    for y in range(max(0, int(cy - ry - 1)), min(H, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(W, int(cx + rx + 2))):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                rows[y][x] = c

def shaded_ellipse(rows, cx, cy, rx, ry, hi, mid, sh):
    fill_ellipse(rows, cx, cy, rx, ry, sh)
    fill_ellipse(rows, cx - rx * 0.12, cy - ry * 0.12, rx * 0.85, ry * 0.85, mid)
    fill_ellipse(rows, cx - rx * 0.28, cy - ry * 0.28, rx * 0.45, ry * 0.45, hi)

def draw_capsule(rows, x0, y0, x1, y1, r0, r1, c):
    steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        r = r0 + (r1 - r0) * t
        fill_ellipse(rows, x, y, r, r, c)

def shaded_capsule(rows, x0, y0, x1, y1, r0, r1, hi, mid, sh):
    draw_capsule(rows, x0, y0, x1, y1, r0, r1, sh)
    draw_capsule(rows, x0 - 0.8, y0 - 0.8, x1 - 0.8, y1 - 0.8, max(0.6, r0 * 0.72), max(0.6, r1 * 0.72), mid)
    draw_capsule(rows, x0 - 1.4, y0 - 1.4, x1 - 1.4, y1 - 1.4, max(0.4, r0 * 0.35), max(0.4, r1 * 0.35), hi)

def draw_bezier_ribbon(rows, p0, p1, p2, r0, r1, c):
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        r = r0 + (r1 - r0) * t
        fill_ellipse(rows, x, y, r, r, c)

def add_outline(rows, outline_col=1):
    H, W = len(rows), len(rows[0])
    src = [r[:] for r in rows]
    for y in range(H):
        for x in range(W):
            if src[y][x] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and src[ny][nx] != 0:
                        rows[y][x] = outline_col
                        break

def add_rim_highlight(rows, target_cols, rim_col):
    """Adds subtle 1px top-left rim highlight inside sprite edges for contrast on dark BGs."""
    H, W = len(rows), len(rows[0])
    src = [r[:] for r in rows]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if src[y][x] in target_cols:
                if src[y - 1][x] == 0 or src[y][x - 1] == 0:
                    rows[y][x] = rim_col

def add_dither_scales(rows, targets, c_alt, step=3):
    H, W = len(rows), len(rows[0])
    for y in range(H):
        for x in range(W):
            if rows[y][x] in targets:
                if (y % step == 0 and (x + (y // step) * 2) % (step + 1) == 0):
                    rows[y][x] = c_alt

# --- BACKGROUNDS (160x148) - Dark / Black-toned Dark Fantasy ---
def gen_bg_plains():
    W, H = 160, 148
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 60:
                # Pitch-black night sky with sparse faint stars
                c = 2 if ((x * 37 + y * 19) % 193 == 0) else 1
            elif y < 90:
                # Dark silhouette mountain ridge
                h = min(60 + int(12 * math.sin(x * 0.055)), 65 + int(9 * math.cos(x * 0.08 + 1.0)))
                if y < h:
                    c = 1
                elif y == h:
                    c = 2
                else:
                    c = 2 if (x + y) % 5 == 0 else 1
            else:
                # Dark ashen/withered ground
                c = 2 if (y == 90 or ((y > 96) and (x + y * 3) % 7 == 0)) else (12 if (x * 7 + y * 11) % 31 == 0 else 1)
            rows[y][x] = c
    save_asset("bg_plains.bin", rows, W)

def gen_bg_dungeon():
    W, H = 160, 148
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                if x < 20 or x >= 140:
                    c = 2 if (y % 12 != 0 and (x + (y // 12) * 6) % 12 != 0 and (x + y) % 2 == 0) else 1
                else:
                    dx, dy = (x - 80) / 60.0, (y - 44) / 40.0
                    if y < 44 and dx * dx + dy * dy > 1.0:
                        c = 2 if (y % 8 != 0 and (x + y) % 4 == 0) else 1
                    else:
                        c = 2 if ((y % 12 == 0 or (x + (y // 12) * 6) % 16 == 0) and (x + y) % 3 == 0) else 1
            else:
                c = 2 if ((y - 104) % 10 == 0 or ((x + y * 2) % 11 == 0)) else 1
            rows[y][x] = c
    # Dim distant wall torches
    for tx in (12, 148):
        fill_poly(rows, [(tx - 1, 48), (tx + 1, 48), (tx + 1, 58), (tx - 1, 58)], 10)
        fill_ellipse(rows, tx, 45, 3, 3, 5)
        fill_ellipse(rows, tx, 44, 1.5, 1.5, 4)
    save_asset("bg_dungeon.bin", rows, W)

def gen_bg_cavern():
    W, H = 160, 148
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            ceil_h = 20 + int(11 * math.sin(x * 0.14)) + int(6 * math.cos(x * 0.31))
            if y < ceil_h:
                c = 10 if (x + y) % 4 == 0 else 1
            elif y < 106:
                if x < 16 or x > 143:
                    c = 10 if (x + y) % 3 == 0 else 1
                else:
                    c = 1
            else:
                c = 5 if (y > 134 and (x * 5 + y * 3) % 29 == 0) else (10 if (x + y * 2) % 7 == 0 else 1)
            rows[y][x] = c
    save_asset("bg_cavern.bin", rows, W)

def gen_bg_tower():
    W, H = 160, 148
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                if 54 <= x <= 106 and 20 <= y <= 84:
                    if x in (54, 106, 80) or y in (20, 84, 50):
                        c = 2
                    else:
                        c = 2 if (y < 42 and (x + y) % 6 == 0) else 1
                else:
                    c = 2 if ((y % 14 == 0 or (x + (y // 14) * 8) % 18 == 0) and (x + y) % 3 == 0) else 1
            else:
                sq = ((x // 16) + ((y - 104) // 10)) % 2
                c = 2 if (sq == 0 and (x + y) % 3 == 0) else 1
            rows[y][x] = c
    save_asset("bg_tower.bin", rows, W)

def gen_bg_citadel():
    W, H = 160, 148
    rows = [[1] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 104:
                dx, dy = (x - 80) / 36.0, (y - 46) / 36.0
                d2 = dx * dx + dy * dy
                if 0.65 <= d2 <= 1.0:
                    c = 5 if (x + y) % 4 == 0 else 1
                elif x < 20 or x >= 140:
                    c = 2 if (x % 6 == 0 and (x + y) % 2 == 0) else 1
                else:
                    c = 1
            else:
                if 58 <= x <= 102:
                    c = 5 if ((x + y) % 5 == 0) else 1
                else:
                    c = 2 if (((x // 12 + y // 8) % 2 == 0) and (x + y) % 4 == 0) else 1
            rows[y][x] = c
    save_asset("bg_citadel.bin", rows, W)

# =============================================================================
# MONSTERS - PRODUCTION DARK FANTASY PIXEL ART
# =============================================================================

# 0: SLIME (64x64) - Abyssal Ooze with engulfed skull, bubbles & crimson eyes
def gen_slime():
    W, H = 64, 64
    rows = [[0] * W for _ in range(H)]
    # Outer shadow mass
    fill_ellipse(rows, 32, 52, 26, 7, 2)
    fill_ellipse(rows, 11, 54, 5, 3, 2)
    fill_ellipse(rows, 53, 53, 5, 3, 2)
    fill_poly(rows, [(8, 50), (13, 29), (24, 16), (33, 6), (39, 17), (51, 28), (56, 50)], 2)
    fill_ellipse(rows, 32, 42, 23, 14, 2)
    # Midtone gelatinous body
    fill_ellipse(rows, 31, 50, 23, 6, 6)
    fill_poly(rows, [(10, 48), (15, 29), (25, 17), (33, 8), (38, 19), (48, 29), (53, 48)], 6)
    fill_ellipse(rows, 31, 41, 20, 12, 6)
    # Top-left translucent highlight
    fill_poly(rows, [(15, 42), (18, 28), (27, 17), (32, 11), (34, 22), (24, 38)], 7)
    # Engulfed human skull visible inside ooze
    fill_ellipse(rows, 37, 41, 6.5, 5.5, 14)
    fill_ellipse(rows, 36, 40, 5, 4, 13)
    fill_poly(rows, [(34, 44), (40, 44), (39, 48), (35, 48)], 14)
    pset(rows, 34, 41, 1); pset(rows, 38, 41, 1)
    pset(rows, 36, 43, 1); pset(rows, 35, 47, 1); pset(rows, 37, 47, 1)
    # Glossy wet highlights & bubbles
    draw_bezier_ribbon(rows, (25, 20), (19, 26), (18, 35), 1.6, 0.7, 3)
    fill_ellipse(rows, 32, 13, 1.4, 2.0, 3)
    fill_ellipse(rows, 45, 34, 1.5, 1.5, 7)
    fill_ellipse(rows, 22, 46, 2.0, 1.5, 7)
    # Menacing glowing crimson eyes
    fill_poly(rows, [(19, 32), (26, 35), (25, 38), (19, 36)], 1)
    fill_poly(rows, [(38, 35), (45, 32), (45, 36), (39, 38)], 1)
    pset(rows, 22, 35, 5); pset(rows, 23, 35, 4); pset(rows, 24, 36, 5)
    pset(rows, 40, 36, 5); pset(rows, 41, 35, 4); pset(rows, 42, 35, 5)
    add_outline(rows, 1)
    save_asset("mon_slime.bin", rows, W)

# 1: DIRE WOLF (64x64) - Fierce prowling predator filling 64x64 frame
def gen_wolf():
    W, H = 64, 64
    rows = [[0] * W for _ in range(H)]
    # Bushy ragged tail
    draw_bezier_ribbon(rows, (48, 36), (60, 26), (59, 14), 4.5, 1.5, 2)
    draw_bezier_ribbon(rows, (48, 35), (58, 25), (58, 15), 3.0, 1.0, 14)
    # Far hind & fore legs (dark shadow)
    fill_poly(rows, [(39, 39), (46, 39), (47, 51), (42, 59), (38, 59), (41, 49)], 2)
    fill_poly(rows, [(24, 38), (30, 38), (28, 58), (23, 59), (25, 49)], 2)
    # Muscled torso
    fill_poly(rows, [(15, 24), (36, 23), (52, 31), (50, 44), (24, 43), (14, 34)], 2)
    fill_poly(rows, [(16, 24), (35, 23), (50, 31), (47, 39), (22, 37), (15, 31)], 14)
    # Shaggy silver-gray neck mane & hackles
    for sx, sy in ((18, 21), (24, 18), (30, 19), (35, 22), (17, 34), (22, 38)):
        fill_poly(rows, [(sx, sy), (sx + 7, sy - 5), (sx + 6, sy + 5)], 13)
    # Near hind leg (angled)
    fill_poly(rows, [(43, 35), (52, 35), (54, 48), (49, 59), (44, 59), (47, 48)], 14)
    fill_poly(rows, [(45, 36), (50, 36), (51, 46), (48, 48)], 13)
    # Near fore leg (lunging forward)
    fill_poly(rows, [(15, 34), (23, 34), (19, 58), (12, 59), (15, 48)], 14)
    fill_poly(rows, [(16, 35), (20, 35), (17, 50), (15, 48)], 13)
    # Fierce snarling head & pointed ears
    fill_poly(rows, [(4, 22), (17, 14), (26, 17), (24, 29), (11, 28)], 14)
    fill_poly(rows, [(6, 21), (17, 15), (23, 18), (15, 23)], 13)
    fill_poly(rows, [(16, 16), (19, 6), (23, 15)], 14)
    fill_poly(rows, [(22, 16), (27, 7), (28, 17)], 13)
    # Open bloody maw & fangs
    fill_poly(rows, [(4, 26), (15, 26), (15, 32), (6, 31)], 5)
    for fx in (5, 8, 12):
        pset(rows, fx, 26, 3); pset(rows, fx + 1, 31, 3)
    # Glowing predator eye & scar
    pset(rows, 13, 20, 1); pset(rows, 14, 20, 5); pset(rows, 15, 19, 4)
    line(rows, 18, 22, 22, 26, 5)
    add_outline(rows, 1)
    save_asset("mon_wolf.bin", rows, W)

# 2: SKELETON (80x80) - Armored Undead Swordsman with tattered cloak & angled blade
def gen_skeleton():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Tattered crimson cloak with shadow folds
    fill_poly(rows, [(23, 25), (57, 25), (65, 73), (55, 65), (47, 74), (38, 66), (30, 74), (20, 65), (16, 71)], 10)
    fill_poly(rows, [(25, 26), (54, 26), (60, 68), (52, 62), (45, 70), (37, 63), (29, 70), (21, 62)], 5)
    line(rows, 33, 30, 30, 67, 10)
    line(rows, 47, 30, 51, 65, 10)
    # Skeletal legs & iron greaves
    shaded_capsule(rows, 34, 52, 31, 74, 2.5, 2.0, 3, 13, 14)
    shaded_capsule(rows, 46, 52, 49, 74, 2.5, 2.0, 3, 13, 14)
    fill_poly(rows, [(27, 68), (34, 68), (33, 76), (25, 76)], 14)
    fill_poly(rows, [(46, 68), (53, 68), (55, 76), (47, 76)], 14)
    # Pelvis & Spine
    fill_poly(rows, [(32, 48), (48, 48), (45, 55), (35, 55)], 13)
    draw_capsule(rows, 40, 27, 40, 49, 2.0, 2.0, 13)
    # Ribcage with dark thoracic cavity
    fill_ellipse(rows, 40, 37, 9, 9, 1)
    for ry in (31, 35, 39, 43):
        hw = 10 - (ry - 31) // 3
        shaded_capsule(rows, 40 - hw, ry, 40 + hw, ry + 1, 1.3, 1.3, 3, 13, 2)
    # Rusted iron pauldrons
    fill_poly(rows, [(22, 26), (33, 24), (34, 34), (23, 35)], 14)
    fill_poly(rows, [(23, 26), (32, 25), (32, 30), (24, 30)], 13)
    fill_poly(rows, [(47, 24), (58, 26), (57, 35), (46, 34)], 14)
    fill_poly(rows, [(48, 25), (56, 26), (56, 30), (48, 30)], 13)
    # Right arm + Raised Diagonal Broadsword
    shaded_capsule(rows, 25, 34, 17, 46, 2.0, 1.8, 3, 13, 14)
    fill_poly(rows, [(7, 9), (11, 7), (22, 44), (18, 46)], 13)
    fill_poly(rows, [(7, 9), (9, 8), (20, 45), (18, 46)], 3)
    fill_poly(rows, [(12, 46), (25, 41), (26, 44), (13, 49)], 4)
    draw_capsule(rows, 19, 46, 21, 52, 1.5, 1.5, 9)
    # Left arm + Riveted Buckler Shield
    shaded_capsule(rows, 55, 34, 61, 46, 2.0, 1.8, 3, 13, 14)
    shaded_ellipse(rows, 62, 47, 11, 14, 13, 14, 2)
    fill_ellipse(rows, 62, 47, 7, 10, 2)
    fill_ellipse(rows, 62, 47, 3.5, 4.5, 4)
    # Detailed Skull & Rusted Nasal Helm
    shaded_ellipse(rows, 40, 17, 8.5, 9.5, 3, 13, 14)
    fill_poly(rows, [(34, 22), (46, 22), (44, 28), (36, 28)], 13)
    # Helm brow & nasal guard
    fill_poly(rows, [(30, 14), (35, 6), (45, 6), (50, 14), (47, 16), (33, 16)], 14)
    fill_poly(rows, [(32, 11), (40, 7), (46, 11), (44, 15), (34, 15)], 13)
    fill_poly(rows, [(39, 13), (41, 13), (41, 21), (39, 21)], 14)
    # Eye sockets + red soul sparks
    fill_ellipse(rows, 35, 18, 2.4, 2.2, 1)
    fill_ellipse(rows, 45, 18, 2.4, 2.2, 1)
    pset(rows, 35, 18, 5); pset(rows, 45, 18, 5)
    for tx in range(37, 44, 2):
        pset(rows, tx, 26, 1)
    add_outline(rows, 1)
    save_asset("mon_skel.bin", rows, W)

# 3: BOG LURKER (80x80) - Hunched swamp horror with jagged maw, dorsal spine & claws
def gen_lurker():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Jagged dorsal spine ridge
    for fx, fy in ((28, 12), (38, 6), (48, 9), (56, 16)):
        fill_poly(rows, [(fx - 4, fy + 12), (fx, fy), (fx + 4, fy + 12)], 15)
        line(rows, fx, fy + 1, fx, fy + 11, 11)
    # Hunched muscular torso
    shaded_ellipse(rows, 41, 47, 22, 19, 11, 12, 1)
    fill_ellipse(rows, 41, 51, 14, 13, 15)
    add_dither_scales(rows, (12,), 11, step=4)
    # Massive hunched clawed arms (asymmetric lunge)
    shaded_capsule(rows, 21, 37, 10, 56, 6.5, 4.5, 11, 12, 1)
    shaded_capsule(rows, 59, 39, 69, 58, 6.5, 4.5, 11, 12, 1)
    for cx in (6, 10, 14):
        fill_poly(rows, [(cx, 57), (cx + 1, 68), (cx + 3, 57)], 3)
    for cx in (65, 69, 73):
        fill_poly(rows, [(cx, 59), (cx + 1, 70), (cx + 3, 59)], 3)
    # Squat amphibious legs
    shaded_capsule(rows, 29, 60, 25, 74, 5.5, 4.0, 11, 12, 1)
    shaded_capsule(rows, 51, 60, 55, 74, 5.5, 4.0, 11, 12, 1)
    # Hunched forward reptilian/amphibian head with menacing brow & curved maw
    fill_poly(rows, [(21, 24), (36, 14), (44, 14), (58, 22), (55, 36), (40, 40), (24, 36)], 12)
    fill_poly(rows, [(24, 22), (37, 15), (47, 19), (37, 25)], 11)
    fill_poly(rows, [(26, 20), (35, 22), (34, 24), (25, 22)], 1)
    fill_poly(rows, [(53, 20), (44, 22), (45, 24), (54, 22)], 1)
    fill_poly(rows, [(26, 30), (35, 28), (45, 28), (53, 31), (50, 38), (40, 36), (29, 38)], 1)
    fill_poly(rows, [(29, 33), (49, 33), (47, 36), (31, 36)], 5)
    for tx, ty in ((28, 30), (34, 29), (40, 29), (46, 29), (51, 31)):
        fill_poly(rows, [(tx, ty), (tx + 1, ty + 4), (tx + 2, ty)], 3)
    for tx, ty in ((31, 37), (38, 36), (45, 37)):
        fill_poly(rows, [(tx, ty), (tx + 1, ty - 3), (tx + 2, ty)], 3)
    # Glowing eyes & toxic pustules
    fill_ellipse(rows, 31, 22, 3.0, 2.2, 4); pset(rows, 31, 22, 5)
    fill_ellipse(rows, 46, 23, 3.0, 2.2, 4); pset(rows, 46, 23, 5)
    for px, py in ((27, 45), (53, 46), (36, 56), (47, 54)):
        fill_ellipse(rows, px, py, 2.5, 2.5, 5); pset(rows, px, py, 4)
    add_outline(rows, 1)
    save_asset("mon_lurker.bin", rows, W)

# 4: STONE WARDEN (96x96 / Ch1 Boss) - Craggy Ancient Ruin Colossus + DAWN SHARD
def gen_warden():
    W, H = 96, 96
    rows = [[0] * W for _ in range(H)]
    # Craggy stone legs
    fill_poly(rows, [(24, 65), (42, 65), (39, 91), (20, 91)], 2)
    fill_poly(rows, [(25, 65), (39, 65), (36, 89), (22, 89)], 14)
    fill_poly(rows, [(54, 65), (72, 65), (76, 91), (57, 91)], 2)
    fill_poly(rows, [(55, 65), (69, 65), (73, 89), (58, 89)], 14)
    # Massive chiselled torso
    fill_poly(rows, [(18, 25), (78, 25), (70, 68), (26, 68)], 2)
    fill_poly(rows, [(20, 26), (72, 26), (65, 65), (27, 65)], 14)
    fill_poly(rows, [(22, 27), (56, 27), (50, 44), (24, 44)], 13)
    # Stone masonry cracks & moss
    line(rows, 28, 32, 38, 42, 2); line(rows, 62, 30, 56, 48, 2)
    line(rows, 30, 56, 64, 56, 2)
    # Craggy boulder pauldrons & colossal fists
    fill_poly(rows, [(4, 28), (22, 20), (25, 45), (7, 48)], 14)
    fill_poly(rows, [(6, 28), (21, 21), (21, 35), (8, 37)], 13)
    fill_poly(rows, [(74, 20), (92, 28), (89, 48), (71, 45)], 14)
    fill_poly(rows, [(75, 22), (89, 28), (87, 36), (74, 34)], 13)
    fill_poly(rows, [(5, 46), (21, 46), (18, 75), (3, 72)], 2)
    fill_poly(rows, [(6, 47), (19, 47), (16, 72), (5, 70)], 14)
    fill_poly(rows, [(75, 46), (91, 46), (93, 72), (78, 75)], 2)
    fill_poly(rows, [(76, 47), (88, 47), (90, 72), (79, 70)], 14)
    # Monolithic carved head + horned rune brow + recessed glowing eyes
    fill_poly(rows, [(34, 6), (40, 3), (56, 3), (62, 6), (65, 25), (58, 28), (38, 28), (31, 25)], 2)
    fill_poly(rows, [(35, 7), (41, 4), (55, 4), (60, 7), (62, 23), (56, 26), (38, 26), (32, 23)], 13)
    fill_poly(rows, [(36, 9), (60, 9), (60, 12), (36, 12)], 4)
    fill_poly(rows, [(36, 16), (60, 16), (60, 21), (36, 21)], 1)
    fill_poly(rows, [(38, 17), (45, 17), (45, 20), (38, 20)], 5)
    fill_poly(rows, [(51, 17), (58, 17), (58, 20), (51, 20)], 5)
    pset(rows, 41, 18, 4); pset(rows, 54, 18, 4)
    fill_poly(rows, [(26, 65), (40, 65), (38, 70), (25, 70)], 2)
    fill_poly(rows, [(56, 65), (70, 65), (71, 70), (58, 70)], 2)
    # Ancient moss patches
    for mx, my in ((12, 32), (24, 35), (65, 52), (80, 58), (28, 74)):
        fill_ellipse(rows, mx, my, 4, 2.5, 12)
        pset(rows, mx - 1, my - 1, 11)
    # Glowing DAWN SHARD embedded in chest
    fill_poly(rows, [(48, 33), (59, 46), (48, 59), (37, 46)], 1)
    fill_poly(rows, [(48, 35), (57, 46), (48, 57), (39, 46)], 4)
    fill_poly(rows, [(48, 39), (53, 46), (48, 53), (43, 46)], 5)
    fill_poly(rows, [(48, 43), (50, 46), (48, 49), (46, 46)], 3)
    add_outline(rows, 1)
    save_asset("mon_warden.bin", rows, W)

# 5: CAVE BAT (64x64) - Swooping Vampire Bat with bone-clawed wings & fangs
def gen_bat():
    W, H = 64, 64
    rows = [[0] * W for _ in range(H)]
    for sign in (-1, 1):
        cx = 32
        wing_pts = [
            (cx + sign * 6, 27),
            (cx + sign * 29, 9),
            (cx + sign * 30, 29),
            (cx + sign * 23, 41),
            (cx + sign * 16, 35),
            (cx + sign * 10, 44),
            (cx + sign * 5, 38),
        ]
        fill_poly(rows, wing_pts, 10)
        # Wing ribs & upper bone edge
        draw_capsule(rows, cx + sign * 6, 27, cx + sign * 29, 9, 1.6, 1.0, 9)
        line(rows, cx + sign * 16, 20, cx + sign * 23, 40, 2)
        line(rows, cx + sign * 11, 24, cx + sign * 10, 43, 2)
        # Wing claw tip
        pset(rows, cx + sign * 29, 8, 3); pset(rows, cx + sign * 30, 9, 3)
    # Furry torso & head
    shaded_ellipse(rows, 32, 36, 8, 11, 9, 10, 2)
    shaded_ellipse(rows, 32, 23, 7, 7, 9, 10, 2)
    fill_poly(rows, [(25, 19), (22, 6), (30, 16)], 9)
    fill_poly(rows, [(39, 19), (42, 6), (34, 16)], 9)
    # Eyes & gaping fanged mouth
    fill_ellipse(rows, 29, 22, 1.5, 1.5, 5); pset(rows, 29, 22, 4)
    fill_ellipse(rows, 35, 22, 1.5, 1.5, 5); pset(rows, 35, 22, 4)
    fill_poly(rows, [(29, 26), (35, 26), (34, 29), (30, 29)], 1)
    pset(rows, 30, 27, 3); pset(rows, 34, 27, 3)
    add_outline(rows, 1)
    save_asset("mon_bat.bin", rows, W)

# 6: WISP (64x64) - Jagged Arcane Spirit Flame around a Grim Skull
def gen_wisp():
    W, H = 64, 64
    rows = [[0] * W for _ in range(H)]
    # Swirling jagged blue-white flames
    draw_bezier_ribbon(rows, (32, 57), (10, 38), (22, 11), 11, 2, 6)
    draw_bezier_ribbon(rows, (32, 57), (54, 38), (42, 11), 11, 2, 6)
    draw_bezier_ribbon(rows, (32, 55), (30, 26), (34, 4), 14, 2, 7)
    fill_poly(rows, [(22, 24), (17, 10), (28, 18)], 7)
    fill_poly(rows, [(42, 24), (47, 10), (36, 18)], 7)
    # Grim skull inside flame
    shaded_ellipse(rows, 32, 34, 9.5, 10, 3, 13, 14)
    fill_poly(rows, [(26, 39), (38, 39), (36, 46), (28, 46)], 13)
    fill_ellipse(rows, 27, 34, 2.5, 2.5, 1)
    fill_ellipse(rows, 37, 34, 2.5, 2.5, 1)
    pset(rows, 27, 34, 7); pset(rows, 37, 34, 7)
    pset(rows, 32, 38, 1)
    for tx in range(29, 36, 2):
        pset(rows, tx, 44, 1)
    # Floating embers
    for ex, ey in ((14, 20), (50, 22), (18, 48), (47, 46)):
        pset(rows, ex, ey, 3); pset(rows, ex + 1, ey, 7)
    add_outline(rows, 1)
    save_asset("mon_wisp.bin", rows, W)

# 7: IRON GOLEM (80x80) - Riveted Steam-Forged Juggernaut
def gen_golem():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Heavy articulated legs
    fill_poly(rows, [(21, 55), (36, 55), (34, 76), (18, 76)], 2)
    fill_poly(rows, [(22, 56), (34, 56), (32, 74), (20, 74)], 14)
    fill_poly(rows, [(44, 55), (59, 55), (62, 76), (46, 76)], 2)
    fill_poly(rows, [(45, 56), (57, 56), (60, 74), (47, 74)], 14)
    # Heavy plated torso + shoulder bolts
    fill_poly(rows, [(17, 22), (63, 22), (57, 58), (23, 58)], 2)
    fill_poly(rows, [(19, 23), (59, 23), (54, 55), (24, 55)], 14)
    fill_poly(rows, [(21, 25), (56, 25), (54, 33), (23, 33)], 13)
    # Rivets along chest plates
    for rx in (23, 31, 49, 57):
        pset(rows, rx, 27, 3); pset(rows, rx, 51, 2)
    # Massive armored arms & gauntlets
    fill_poly(rows, [(5, 24), (19, 24), (18, 59), (3, 57)], 2)
    fill_poly(rows, [(7, 25), (17, 25), (16, 56), (5, 55)], 13)
    fill_poly(rows, [(61, 24), (75, 24), (77, 57), (62, 59)], 2)
    fill_poly(rows, [(63, 25), (73, 25), (75, 55), (64, 56)], 13)
    line(rows, 5, 42, 17, 42, 2); line(rows, 63, 42, 75, 42, 2)
    # Domed iron helm with glowing furnace visor
    fill_poly(rows, [(28, 6), (52, 6), (55, 23), (25, 23)], 2)
    fill_poly(rows, [(30, 7), (50, 7), (52, 21), (28, 21)], 13)
    fill_poly(rows, [(33, 13), (47, 13), (47, 17), (33, 17)], 1)
    fill_poly(rows, [(36, 14), (44, 14), (44, 16), (36, 16)], 5)
    pset(rows, 40, 15, 4)
    # Chest furnace core
    fill_ellipse(rows, 40, 42, 7.5, 7.5, 1)
    fill_ellipse(rows, 40, 42, 5.5, 5.5, 5)
    fill_ellipse(rows, 40, 42, 3, 3, 4)
    pset(rows, 39, 41, 3)
    add_outline(rows, 1)
    save_asset("mon_golem.bin", rows, W)

# 8: DARK KNIGHT (80x80) - Horned Black Paladin with Greatblade & Tower Shield
def gen_dknight():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Tattered crimson cape
    fill_poly(rows, [(24, 24), (56, 24), (65, 74), (15, 74)], 5)
    line(rows, 28, 30, 22, 73, 10); line(rows, 52, 30, 58, 73, 10)
    # Greaves
    fill_poly(rows, [(30, 52), (37, 52), (35, 76), (27, 76)], 2)
    fill_poly(rows, [(43, 52), (50, 52), (53, 76), (45, 76)], 2)
    line(rows, 31, 54, 29, 75, 14); line(rows, 44, 54, 46, 75, 14)
    # Segmented black plate torso + silver trim
    fill_poly(rows, [(27, 25), (53, 25), (49, 54), (31, 54)], 2)
    fill_poly(rows, [(30, 27), (46, 27), (45, 40), (31, 40)], 14)
    fill_poly(rows, [(31, 43), (49, 43), (49, 47), (31, 47)], 4)  # Belt
    # Spiked Pauldrons
    fill_poly(rows, [(16, 23), (30, 21), (29, 34), (18, 33)], 14)
    fill_poly(rows, [(18, 23), (28, 22), (27, 28), (19, 28)], 13)
    fill_poly(rows, [(50, 21), (64, 23), (62, 33), (51, 34)], 14)
    fill_poly(rows, [(52, 22), (62, 23), (61, 28), (52, 28)], 13)
    # Diagonal Greatblade
    fill_poly(rows, [(8, 8), (13, 7), (22, 54), (17, 55)], 13)
    fill_poly(rows, [(8, 8), (10, 8), (19, 54), (17, 55)], 3)
    fill_poly(rows, [(12, 52), (26, 49), (27, 53), (13, 56)], 4)
    # Horned Helm
    fill_poly(rows, [(33, 10), (47, 10), (49, 25), (31, 25)], 2)
    fill_poly(rows, [(34, 11), (42, 11), (42, 24), (33, 24)], 14)
    draw_bezier_ribbon(rows, (34, 13), (25, 10), (23, 2), 2.5, 0.8, 13)
    draw_bezier_ribbon(rows, (46, 13), (55, 10), (57, 2), 2.5, 0.8, 13)
    fill_poly(rows, [(35, 16), (45, 16), (45, 19), (35, 19)], 1)
    pset(rows, 37, 17, 5); pset(rows, 43, 17, 5)
    # Tower Shield with crimson crest
    fill_poly(rows, [(52, 28), (71, 30), (69, 62), (60, 68), (52, 60)], 14)
    fill_poly(rows, [(54, 30), (69, 32), (67, 60), (60, 65), (54, 58)], 2)
    fill_poly(rows, [(56, 34), (66, 35), (65, 57), (60, 61), (56, 56)], 5)
    fill_poly(rows, [(59, 39), (62, 39), (62, 53), (59, 53)], 4)
    add_outline(rows, 1)
    save_asset("mon_dknight.bin", rows, W)

# 9: CINDER WYRM (96x96 / Ch2 Boss) - Coiled Scaled Crimson Flame Dragon + NOON SHARD
def gen_wyrm():
    W, H = 96, 96
    rows = [[0] * W for _ in range(H)]
    # Ribbed dragon wings
    for sign in (-1, 1):
        cx = 48
        pts = [
            (cx + sign * 8, 42),
            (cx + sign * 43, 8),
            (cx + sign * 45, 34),
            (cx + sign * 35, 52),
            (cx + sign * 24, 46),
            (cx + sign * 12, 55),
        ]
        fill_poly(rows, pts, 10)
        fill_poly(rows, [(cx + sign * 10, 42), (cx + sign * 40, 12), (cx + sign * 41, 32), (cx + sign * 32, 46), (cx + sign * 16, 44)], 5)
        draw_capsule(rows, cx + sign * 8, 42, cx + sign * 43, 8, 2.5, 1.2, 4)
        line(rows, cx + sign * 24, 26, cx + sign * 35, 51, 10)
    # Coiled dragon body
    draw_bezier_ribbon(rows, (22, 80), (48, 93), (78, 76), 11, 8, 10)
    draw_bezier_ribbon(rows, (23, 79), (48, 90), (76, 75), 9, 6.5, 5)
    draw_bezier_ribbon(rows, (76, 75), (82, 58), (48, 58), 9, 10, 5)
    # Armored chest & segmented gold belly plates
    fill_ellipse(rows, 48, 52, 16, 18, 5)
    fill_ellipse(rows, 48, 55, 9, 14, 4)
    for by in range(44, 67, 4):
        line(rows, 41, by, 55, by, 9)
    add_dither_scales(rows, (5,), 4, step=4)
    # Clawed dragon arms
    shaded_capsule(rows, 34, 48, 22, 62, 4, 3, 5, 5, 10)
    shaded_capsule(rows, 62, 48, 74, 62, 4, 3, 5, 5, 10)
    for cx in (19, 22, 25, 71, 74, 77):
        pset(rows, cx, 64, 3); pset(rows, cx, 65, 3)
    # Muscular neck & horned draconic head
    draw_capsule(rows, 48, 42, 48, 22, 10, 8, 5)
    fill_poly(rows, [(33, 16), (48, 7), (63, 16), (57, 29), (39, 29)], 5)
    fill_poly(rows, [(40, 22), (56, 22), (53, 29), (43, 29)], 1)  # Open jaw
    for tx in (42, 46, 50, 54):
        pset(rows, tx, 23, 3)
    draw_bezier_ribbon(rows, (38, 12), (29, 7), (27, 1), 3.0, 0.8, 4)
    draw_bezier_ribbon(rows, (58, 12), (67, 7), (69, 1), 3.0, 0.8, 4)
    fill_poly(rows, [(38, 16), (44, 18), (43, 20), (38, 19)], 3)
    fill_poly(rows, [(58, 16), (52, 18), (53, 20), (58, 19)], 3)
    # Embedded NOON SHARD
    fill_poly(rows, [(48, 39), (56, 48), (48, 57), (40, 48)], 1)
    fill_poly(rows, [(48, 41), (54, 48), (48, 55), (42, 48)], 3)
    fill_poly(rows, [(48, 44), (51, 48), (48, 52), (45, 48)], 7)
    add_outline(rows, 1)
    save_asset("mon_wyrm.bin", rows, W)

# 10: MIRAGE WITCH (96x96 / Ch2 Boss) - Shadowed-face Sorceress with Orbs & Staff
def gen_witch():
    W, H = 96, 96
    rows = [[0] * W for _ in range(H)]
    # Flowing cobalt-indigo layered robes
    fill_poly(rows, [(36, 36), (60, 36), (78, 91), (18, 91)], 2)
    fill_poly(rows, [(38, 36), (58, 36), (73, 91), (22, 91)], 6)
    fill_poly(rows, [(44, 38), (52, 38), (58, 91), (38, 91)], 2)
    line(rows, 34, 42, 26, 89, 7); line(rows, 62, 42, 70, 89, 2)
    # Ornate wooden staff & sleeves
    draw_capsule(rows, 20, 22, 20, 88, 1.8, 1.8, 9)
    draw_capsule(rows, 38, 42, 22, 48, 4.0, 2.5, 6)
    draw_capsule(rows, 58, 42, 74, 48, 4.0, 2.5, 6)
    # Shadowed face under brim (mysterious dark-fantasy look!)
    fill_ellipse(rows, 48, 29, 7.5, 8.5, 9)
    fill_ellipse(rows, 48, 30, 6.5, 7.0, 8)
    fill_poly(rows, [(40, 22), (56, 22), (55, 29), (41, 29)], 1)  # Shadow over upper face
    pset(rows, 44, 27, 7); pset(rows, 45, 27, 3)  # Glowing arcane eyes
    pset(rows, 51, 27, 7); pset(rows, 52, 27, 3)
    # Wide pointed witch hat
    fill_poly(rows, [(20, 21), (76, 21), (70, 25), (26, 25)], 2)
    fill_poly(rows, [(23, 21), (73, 21), (68, 23), (28, 23)], 6)
    fill_poly(rows, [(35, 21), (61, 21), (52, 6), (42, 5)], 6)
    fill_poly(rows, [(37, 20), (59, 20), (59, 21), (37, 21)], 4)  # Gold hatband
    draw_bezier_ribbon(rows, (47, 7), (57, 3), (65, 11), 3.0, 1.0, 6)
    # Crackling Lightning Orbs + DUSK SHARD pendant
    for ox, oy in ((20, 18), (76, 42)):
        fill_ellipse(rows, ox, oy, 7, 7, 6)
        fill_ellipse(rows, ox, oy, 5, 5, 7)
        fill_ellipse(rows, ox, oy, 2.5, 2.5, 3)
        line(rows, ox - 9, oy - 4, ox - 5, oy - 2, 7)
        line(rows, ox + 6, oy + 4, ox + 9, oy + 7, 7)
    fill_poly(rows, [(48, 41), (54, 48), (48, 55), (42, 48)], 7)
    fill_poly(rows, [(48, 44), (51, 48), (48, 52), (45, 48)], 3)
    add_outline(rows, 1)
    save_asset("mon_witch.bin", rows, W)

# 11: CRYPT LORD (96x96 / Ch2 Optional Boss) - Lich Monarch wielding SUNBLADE
def gen_cryptlord():
    W, H = 96, 96
    rows = [[0] * W for _ in range(H)]
    # Tattered royal death mantle
    fill_poly(rows, [(22, 28), (74, 28), (84, 91), (72, 84), (62, 91), (48, 85), (34, 91), (24, 84), (12, 91)], 5)
    fill_poly(rows, [(30, 30), (66, 30), (72, 88), (24, 88)], 2)
    # Exposed dark ribcage & gilded breastplate
    fill_poly(rows, [(35, 32), (61, 32), (57, 64), (39, 64)], 14)
    for ry in (36, 41, 46, 51):
        line(rows, 40, ry, 56, ry, 4)
    # Ornate gold pauldrons
    fill_poly(rows, [(19, 29), (35, 27), (34, 42), (20, 40)], 4)
    fill_poly(rows, [(61, 27), (77, 29), (76, 40), (62, 42)], 4)
    # Skeletal Lich Head with sunken cheekbones, jaw & Jagged Gold Crown
    fill_poly(rows, [(40, 11), (56, 11), (58, 21), (54, 26), (52, 31), (44, 31), (42, 26), (38, 21)], 13)
    fill_poly(rows, [(41, 12), (53, 12), (55, 20), (46, 23), (40, 20)], 3)
    fill_poly(rows, [(41, 17), (46, 18), (45, 22), (40, 21)], 1)
    fill_poly(rows, [(55, 17), (50, 18), (51, 22), (56, 21)], 1)
    pset(rows, 43, 19, 7); pset(rows, 44, 19, 3)
    pset(rows, 52, 19, 7); pset(rows, 53, 19, 3)
    pset(rows, 48, 23, 1)
    for tx in range(45, 52, 2):
        pset(rows, tx, 28, 1)
    fill_poly(rows, [(36, 12), (38, 1), (44, 9), (48, 1), (52, 9), (58, 1), (60, 12)], 4)
    # Radiant SUNBLADE held upright
    draw_capsule(rows, 22, 38, 15, 58, 3.0, 2.5, 13)
    fill_poly(rows, [(11, 7), (15, 2), (19, 7), (18, 56), (12, 56)], 4)
    fill_poly(rows, [(14, 7), (16, 7), (16, 56), (14, 56)], 3)
    fill_poly(rows, [(7, 55), (23, 55), (23, 59), (7, 59)], 5)
    add_outline(rows, 1)
    save_asset("mon_cryptlord.bin", rows, W)

# 12: SHADOW FIEND (80x80 / Ch4) - Crimson-Black Winged Abyssal Demon (high contrast!)
def gen_fiend():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Bat-like demon wings with crimson membrane & steel bone struts
    for sign in (-1, 1):
        cx = 40
        fill_poly(rows, [(cx + sign * 8, 32), (cx + sign * 36, 8), (cx + sign * 35, 34), (cx + sign * 24, 48), (cx + sign * 12, 42)], 10)
        fill_poly(rows, [(cx + sign * 10, 32), (cx + sign * 33, 12), (cx + sign * 32, 32), (cx + sign * 23, 44), (cx + sign * 14, 39)], 5)
        draw_capsule(rows, cx + sign * 8, 32, cx + sign * 36, 8, 1.8, 1.0, 14)
    # Muscled demon torso & legs
    fill_poly(rows, [(27, 26), (53, 26), (48, 56), (32, 56)], 2)
    fill_poly(rows, [(30, 28), (48, 28), (45, 44), (33, 44)], 14)
    fill_poly(rows, [(31, 54), (38, 54), (35, 76), (26, 76)], 2)
    fill_poly(rows, [(42, 54), (49, 54), (54, 76), (45, 76)], 2)
    # Clawed arms
    shaded_capsule(rows, 26, 30, 14, 54, 4.5, 3.0, 14, 2, 1)
    shaded_capsule(rows, 54, 30, 66, 54, 4.5, 3.0, 14, 2, 1)
    for cx in (11, 14, 17, 63, 66, 69):
        fill_poly(rows, [(cx, 54), (cx + 1, 64), (cx + 2, 54)], 3)
    # Demon head & curved crimson horns
    shaded_ellipse(rows, 40, 21, 8.5, 9, 14, 2, 1)
    draw_bezier_ribbon(rows, (34, 14), (24, 10), (22, 2), 3.0, 0.8, 5)
    draw_bezier_ribbon(rows, (46, 14), (56, 10), (58, 2), 3.0, 0.8, 5)
    pset(rows, 36, 20, 4); pset(rows, 44, 20, 4)
    fill_poly(rows, [(35, 36), (45, 36), (40, 49)], 5)
    add_rim_highlight(rows, (2,), 14)
    add_outline(rows, 1)
    save_asset("mon_fiend.bin", rows, W)

# 13: VOID WYVERN (80x80 / Ch4) - Armored Abyssal Drake with aggressive S-neck
def gen_wyvern():
    W, H = 80, 80
    rows = [[0] * W for _ in range(H)]
    # Swept cobalt-steel wings
    for sign in (-1, 1):
        cx = 40
        fill_poly(rows, [(cx + sign * 8, 34), (cx + sign * 37, 10), (cx + sign * 35, 36), (cx + sign * 24, 47), (cx + sign * 12, 44)], 6)
        draw_capsule(rows, cx + sign * 8, 34, cx + sign * 37, 10, 1.8, 1.0, 7)
    # Barbed tail
    draw_bezier_ribbon(rows, (40, 56), (64, 70), (72, 52), 7, 2, 14)
    fill_poly(rows, [(70, 50), (76, 46), (74, 54)], 7)
    # Scaled chest + void core
    shaded_ellipse(rows, 40, 46, 14, 16, 13, 14, 2)
    add_dither_scales(rows, (14,), 2, step=4)
    # S-curved neck & fierce angled dragon head (facing left)
    draw_bezier_ribbon(rows, (40, 34), (46, 25), (39, 17), 7, 5.5, 14)
    fill_poly(rows, [(22, 17), (35, 10), (49, 12), (51, 22), (41, 26), (25, 23)], 14)
    fill_poly(rows, [(23, 16), (35, 11), (46, 13), (36, 18)], 13)
    fill_poly(rows, [(23, 20), (37, 20), (36, 25), (25, 24)], 1)
    for tx in (25, 29, 33):
        pset(rows, tx, 21, 3)
    draw_bezier_ribbon(rows, (42, 12), (50, 6), (55, 2), 2.5, 0.8, 3)
    draw_bezier_ribbon(rows, (36, 11), (42, 5), (46, 1), 2.2, 0.8, 3)
    pset(rows, 33, 15, 7); pset(rows, 34, 15, 3)
    fill_ellipse(rows, 40, 46, 6, 6, 7)
    fill_ellipse(rows, 40, 46, 3, 3, 3)
    add_outline(rows, 1)
    save_asset("mon_wyvern.bin", rows, W)

# 14: ECLIPSE LORD MALAKOR (96x96 / Final Boss) - Dark Sovereign & Eclipse Halo
def gen_malakor():
    W, H = 96, 96
    rows = [[0] * W for _ in range(H)]
    # Black Sun Eclipse Halo behind shoulders/head
    fill_ellipse(rows, 48, 28, 26, 26, 4)
    fill_ellipse(rows, 48, 28, 22, 22, 5)
    fill_ellipse(rows, 48, 28, 17, 17, 1)
    # Flowing Sovereign Crimson-Black Cape
    fill_poly(rows, [(20, 28), (76, 28), (89, 92), (7, 92)], 5)
    fill_poly(rows, [(29, 30), (67, 30), (75, 92), (21, 92)], 2)
    # Heavy Obsidian Plate Armor & Spiked Pauldrons
    fill_poly(rows, [(31, 30), (65, 30), (59, 68), (37, 68)], 14)
    fill_poly(rows, [(34, 32), (56, 32), (54, 48), (36, 48)], 13)
    fill_poly(rows, [(35, 60), (61, 60), (60, 64), (36, 64)], 4)  # Gold waist trim
    fill_poly(rows, [(13, 28), (34, 26), (33, 44), (15, 42)], 14)
    fill_poly(rows, [(62, 26), (83, 28), (81, 42), (63, 44)], 14)
    fill_poly(rows, [(11, 21), (20, 28), (15, 34)], 4)
    fill_poly(rows, [(85, 21), (76, 28), (81, 34)], 4)
    # Greaves
    fill_poly(rows, [(34, 66), (44, 66), (41, 92), (29, 92)], 2)
    fill_poly(rows, [(52, 66), (62, 66), (67, 92), (55, 92)], 2)
    line(rows, 36, 68, 33, 91, 14); line(rows, 54, 68, 57, 91, 14)
    # Crowned Eclipse Helm
    fill_poly(rows, [(38, 11), (58, 11), (60, 29), (36, 29)], 2)
    fill_poly(rows, [(39, 12), (50, 12), (50, 27), (38, 27)], 14)
    draw_bezier_ribbon(rows, (39, 13), (28, 8), (26, 1), 3.5, 0.8, 4)
    draw_bezier_ribbon(rows, (57, 13), (68, 8), (70, 1), 3.5, 0.8, 4)
    fill_poly(rows, [(41, 19), (46, 20), (46, 22), (41, 21)], 5)
    fill_poly(rows, [(55, 19), (50, 20), (50, 22), (55, 21)], 5)
    # Eclipse Greatsword
    draw_capsule(rows, 22, 42, 15, 66, 3.5, 3.0, 14)
    fill_poly(rows, [(9, 6), (13, 2), (17, 6), (16, 66), (10, 66)], 2)
    fill_poly(rows, [(12, 6), (14, 6), (14, 66), (12, 66)], 5)
    fill_poly(rows, [(5, 64), (21, 64), (21, 69), (5, 69)], 4)
    # Chest Eclipse Emblem
    fill_poly(rows, [(48, 38), (56, 48), (48, 58), (40, 48)], 1)
    fill_poly(rows, [(48, 40), (54, 48), (48, 56), (42, 48)], 4)
    fill_ellipse(rows, 48, 48, 4, 4, 5)
    pset(rows, 48, 48, 3)
    add_outline(rows, 1)
    save_asset("mon_malakor.bin", rows, W)

if __name__ == "__main__":
    gen_bg_plains()
    gen_bg_dungeon()
    gen_bg_cavern()
    gen_bg_tower()
    gen_bg_citadel()
    gen_slime()
    gen_wolf()
    gen_skeleton()
    gen_lurker()
    gen_warden()
    gen_bat()
    gen_wisp()
    gen_golem()
    gen_dknight()
    gen_wyrm()
    gen_witch()
    gen_cryptlord()
    gen_fiend()
    gen_wyvern()
    gen_malakor()
    print("Generated all production dark-fantasy battle assets in", OUT_DIR)
