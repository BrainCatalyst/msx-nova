#!/usr/bin/env python3
"""
PJ06 WAVE 6 #1 (UPGRADED) — MARBLE RUSH 86: ISOMETRIC ROLLING RACE (build/wave6_assets/)
Upgraded for RAZOR-SHARP MSX1 SCREEN 2 Isometric Line & Color Separation:
  - Exact 8px-tile-aligned 2:1 Isometric Pitch: STEP_X=16, STEP_Y=8, H_STEP=8!
    Every vertical cliff edge & diamond vertex lands STRICTLY on x % 8 == 0!
  - Black Isometric Seam Priority quantizer: whenever a black outline (1) appears in an
    8x1px slice, background is LOCKED to Black (1) and foreground takes the dominant surface
    color -> 100% crisp unbroken black isometric lines & zero color bleed!
  - 3 handcrafted 6x6 multi-tier isometric courses (EMERALD RIDGE, SKYLINE BRIDGE, COBALT CANYON)
"""
import os
import sys
from collections import Counter

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave6_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from font4x8 import save_font4_bin

VOID, FLAT, SL_E, SL_S, SL_W, SL_N, GOAL, BUMP = 0, 1, 2, 3, 4, 5, 6, 7

# Exact MSX1 8px-column-aligned 2:1 Isometric Projection!
#   sx = 128 + (gx - gy) * 16   (ALWAYS multiple of 16 -> lands cleanly on 8px tile boundaries!)
#   sy = 24  + (gx + gy) * 8 - h * 8  (ALWAYS multiple of 8 -> crisp horizontal/diagonal bands!)
ISO_OX = 128
ISO_OY = 24
STEP_X = 16
STEP_Y = 8
H_STEP = 8


def iso_pt(gx, gy, h):
    return (
        ISO_OX + int(round((gx - gy) * STEP_X)),
        ISO_OY + int(round((gx + gy) * STEP_Y - h * H_STEP)),
    )


def fill_poly(fb, pts, color):
    ys = [p[1] for p in pts]
    ymin = max(0, min(ys))
    ymax = min(127, max(ys))
    n = len(pts)
    for y in range(ymin, ymax + 1):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            if (y1 <= y < y2) or (y2 <= y < y1):
                x = x1 + (y - y1) * (x2 - x1) / float(y2 - y1)
                xs.append(x)
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(round(xs[k])))
            xb = min(255, int(round(xs[k + 1])))
            for x in range(xa, xb + 1):
                fb[y][x] = color


def draw_line(fb, p0, p1, color):
    x0, y0 = p0
    x1, y1 = p1
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        if 0 <= x0 < 256 and 0 <= y0 < 128:
            fb[y0][x0] = color
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def render_course_fb(grid, theme):
    """Render a 6x6 exact 8px-aligned isometric Marble Madness course back-to-front onto 256x128."""
    fb = [[1] * 256 for _ in range(128)]  # Pure Black void backdrop

    top_a, top_b, slope_c, cliff_l, cliff_r = theme

    for s in range(11):  # gx + gy = 0..10 (strict painter's order)
        for gx in range(6):
            gy = s - gx
            if not (0 <= gy < 6):
                continue
            ttype, bh = grid[gy][gx]
            if ttype == VOID:
                continue

            if ttype == SL_E:
                h_nw, h_ne, h_se, h_sw = bh, bh - 1, bh - 1, bh
            elif ttype == SL_S:
                h_nw, h_ne, h_se, h_sw = bh, bh, bh - 1, bh - 1
            elif ttype == SL_W:
                h_nw, h_ne, h_se, h_sw = bh - 1, bh, bh, bh - 1
            elif ttype == SL_N:
                h_nw, h_ne, h_se, h_sw = bh - 1, bh - 1, bh, bh
            elif ttype == BUMP:
                h_nw = h_ne = h_se = h_sw = bh + 0.5
            else:
                h_nw = h_ne = h_se = h_sw = bh

            p_nw = iso_pt(gx, gy, h_nw)
            p_ne = iso_pt(gx + 1, gy, h_ne)
            p_se = iso_pt(gx + 1, gy + 1, h_se)
            p_sw = iso_pt(gx, gy + 1, h_sw)

            b_sw = iso_pt(gx, gy + 1, -1.0)
            b_se = iso_pt(gx + 1, gy + 1, -1.0)
            b_ne = iso_pt(gx + 1, gy, -1.0)

            # Left-front cliff (aligned to [sx-16 .. sx-1]) & Right-front cliff ([sx .. sx+15])!
            # Because sx is ALWAYS a multiple of 16, Left & Right cliffs NEVER share an 8px tile!
            fill_poly(fb, [p_sw, p_se, b_se, b_sw], cliff_l)
            fill_poly(fb, [p_se, p_ne, b_ne, b_se], cliff_r)

            if ttype == GOAL:
                p_mid = iso_pt(gx + 0.5, gy + 0.5, bh)
                p_n = iso_pt(gx + 0.5, gy, bh)
                p_e = iso_pt(gx + 1, gy + 0.5, bh)
                p_s = iso_pt(gx + 0.5, gy + 1, bh)
                p_w = iso_pt(gx, gy + 0.5, bh)
                fill_poly(fb, [p_nw, p_n, p_mid, p_w], 15)
                fill_poly(fb, [p_n, p_ne, p_e, p_mid], 7)
                fill_poly(fb, [p_w, p_mid, p_s, p_sw], 7)
                fill_poly(fb, [p_mid, p_e, p_se, p_s], 15)
            elif ttype == BUMP:
                fill_poly(fb, [p_nw, p_ne, p_se, p_sw], 8)   # Crimson bumper top
                fill_poly(fb, [p_sw, p_se, iso_pt(gx + 1, gy + 1, bh), iso_pt(gx, gy + 1, bh)], 6)
                fill_poly(fb, [p_se, p_ne, iso_pt(gx + 1, gy, bh), iso_pt(gx + 1, gy + 1, bh)], 15)
            elif ttype in (SL_E, SL_S, SL_W, SL_N):
                fill_poly(fb, [p_nw, p_ne, p_se, p_sw], slope_c)
            else:
                col = top_a if ((gx + gy) & 1) == 0 else top_b
                fill_poly(fb, [p_nw, p_ne, p_se, p_sw], col)

            # Razor-sharp 1px Black isometric wireframe outlines!
            draw_line(fb, p_nw, p_ne, 1)
            draw_line(fb, p_ne, p_se, 1)
            draw_line(fb, p_se, p_sw, 1)
            draw_line(fb, p_sw, p_nw, 1)
            draw_line(fb, p_se, b_se, 1)
            draw_line(fb, p_sw, b_sw, 1)
            draw_line(fb, p_ne, b_ne, 1)

    return fb


def fb_to_sc2_banks01(fb):
    """Strict MSX1 SCREEN 2 quantizer with BLACK ISOMETRIC OUTLINE PRIORITY:
       Whenever Black (1) is present in an 8x1px slice alongside multiple fills,
       bg is LOCKED to Black (1) so isometric lines NEVER break or bleed!
       When 2 non-black colors meet without black, both are preserved 100% verbatim!
    """
    pgt = bytearray(4096)
    pct = bytearray(4096)
    for ty in range(16):
        for tx in range(32):
            tile_idx = (ty & 7) * 32 + tx
            bank_off = (ty // 8) * 2048
            for ly in range(8):
                y = ty * 8 + ly
                row = [fb[y][tx * 8 + lx] for lx in range(8)]
                counts = Counter(row)
                uniq = [c for c, _ in counts.most_common()]
                if len(uniq) == 1:
                    fg = uniq[0]
                    bg = 1
                    bits = 0xFF if fg != 1 else 0x00
                elif len(uniq) == 2:
                    # Exact 2-color slice -> 100% lossless!
                    c0, c1 = uniq[0], uniq[1]
                    if c0 == 1:
                        bg, fg = 1, c1
                    elif c1 == 1:
                        bg, fg = 1, c0
                    else:
                        fg, bg = (c0, c1) if c0 > c1 else (c1, c0)
                    bits = 0
                    for lx, px in enumerate(row):
                        if px == fg:
                            bits |= (0x80 >> lx)
                else:
                    # 3+ colors in an 8px slice:
                    # STRICTLY LOCK Black (1) as bg so the isometric separator line is 100% unbroken,
                    # and pick the dominant non-black surface fill as fg!
                    if 1 in counts:
                        bg = 1
                        non_black = [c for c in uniq if c != 1]
                        fg = non_black[0]
                        bits = 0
                        for lx, px in enumerate(row):
                            if px != 1:
                                bits |= (0x80 >> lx)
                    else:
                        fg, bg = uniq[0], uniq[1]
                        bits = 0
                        for lx, px in enumerate(row):
                            if px == fg:
                                bits |= (0x80 >> lx)
                off = bank_off + tile_idx * 8 + ly
                pgt[off] = bits
                pct[off] = ((fg & 0x0F) << 4) | (bg & 0x0F)
    return bytes(pgt), bytes(pct)


def rle_encode(data):
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        j = i + 1
        while j < n and data[j] == data[i] and (j - i) < 129:
            j += 1
        run = j - i
        if run >= 3:
            out.append(0x80 | (run - 2))
            out.append(data[i])
            i = j
        else:
            start = i
            while i < n and (i - start) < 128:
                if i + 2 < n and data[i] == data[i + 1] == data[i + 2]:
                    break
                i += 1
            lit = i - start
            out.append(lit - 1)
            out.extend(data[start:i])
    return bytes(out)


def make_courses():
    # 3 crisp 6x6 exact 8px-aligned isometric courses (h = 0..2 -> fits 100% cleanly inside 256x128!)
    V = (VOID, 0)
    F2, F1, F0 = (FLAT, 2), (FLAT, 1), (FLAT, 0)
    SE2, SE1 = (SL_E, 2), (SL_E, 1)
    SS2, SS1 = (SL_S, 2), (SL_S, 1)
    B1, B0 = (BUMP, 1), (BUMP, 0)
    G0 = (GOAL, 0)

    # Course 1: EMERALD RIDGE — Classic sweeping downhill S-track with twin bright gold speed ramps!
    c1 = [
        [F2, F2, SE2, F1, F1, V ],
        [F2, F2, SE2, F1, F1, V ],
        [V,  V,  V,   SS1,SS1,V ],
        [V,  V,  F0,  F0, F0, F0],
        [V,  V,  V,   V,  F0, F0],
        [V,  V,  V,   V,  F0, G0],
    ]
    # Course 2: SKYLINE BRIDGE — High Gold plateau -> Cyan speed ramp -> narrow 1-tile bridge -> bumper!
    c2 = [
        [F2, F2, F2,  V,  V,  V ],
        [F2, F2, SS2, V,  V,  V ],
        [V,  V,  F1,  SE1,F0, V ],
        [V,  V,  V,   V,  F0, V ],   # Narrow 1-tile sky bridge!
        [V,  V,  V,   B0, F0, F0],
        [V,  V,  V,   F0, F0, G0],
    ]
    # Course 3: COBALT CANYON — Multi-ramp downhill sprint & bumper chicane!
    c3 = [
        [F2, SE2,F1,  F1, V,  V ],
        [F2, SE2,F1,  SS1,V,  V ],
        [V,  V,  B0,  F0, F0, F0],
        [V,  V,  V,   F0, F0, F0],
        [V,  V,  V,   F0, B0, F0],
        [V,  V,  V,   G0, F0, F0],
    ]

    themes = [
        # High-contrast, clean color separation between top checkerboard, ramps & L/R cliffs:
        (3, 2, 11, 12, 4),   # Course 1: Light Green / Med Green tops, Gold ramps, Dark Green L-cliff, Cobalt R-cliff
        (11, 10, 7, 6, 4),   # Course 2: Light Yellow / Dark Yellow tops, Cyan ramps, Dark Red L-cliff, Cobalt R-cliff
        (7, 5, 11, 4, 14),   # Course 3: Cyan / Light Blue tops, Gold ramps, Dark Blue L-cliff, Silver R-cliff
    ]
    spawns = [
        (12, 12, 45),
        (12, 12, 50),
        (8,  12, 55),
    ]
    return [(c1, themes[0], spawns[0]), (c2, themes[1], spawns[1]), (c3, themes[2], spawns[2])]


def build_marble_assets():
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))

    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "CCCCCCCC", "BBBBBBBB", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "C": 7, "B": 4}, 1)

    spr_ball = [
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "..############..",
        ".##############.",
        ".##############.",
        ".##############.",
        ".##############.",
        "..############..",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
        "................",
    ]
    spr_shine = [
        "................",
        "................",
        "................",
        ".....###........",
        "....####........",
        "...###..........",
        "...##...........",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    spr_shadow = [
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
        "...##########...",
        ".....######.....",
        "................",
        "................",
    ]
    spr_star = [
        ".......##.......",
        ".......##.......",
        "......####......",
        "....########....",
        "..############..",
        "....########....",
        "......####......",
        ".......##.......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    for sp in (spr_ball, spr_shine, spr_shadow, spr_star):
        sgt.extend(encode_sprite_16x16(sp))

    courses = make_courses()
    phys_blob = bytearray()
    for idx, (grid, theme, spawn) in enumerate(courses):
        fb = render_course_fb(grid, theme)
        pgt, pct = fb_to_sc2_banks01(fb)
        r_pgt = rle_encode(pgt)
        r_pct = rle_encode(pct)
        with open(os.path.join(OUT_DIR, f"mb_c{idx}_pgt.bin"), "wb") as f:
            f.write(r_pgt)
        with open(os.path.join(OUT_DIR, f"mb_c{idx}_pct.bin"), "wb") as f:
            f.write(r_pct)
        # Physics table: 6x6 = 36 entries x 2B = 72B + 3B spawn + 1B pad = 76B per course!
        for gy in range(6):
            for gx in range(6):
                tt, bh = grid[gy][gx]
                phys_blob.append(tt)
                phys_blob.append(bh)
        phys_blob.extend(bytes(spawn))
        phys_blob.append(0)
        print(f"  Course {idx+1} (16x8x8 aligned): RLE PGT={len(r_pgt)}B, PCT={len(r_pct)}B")

    with open(os.path.join(OUT_DIR, "mb_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "mb_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "mb_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "mb_phys.bin"), "wb") as f: f.write(phys_blob)
    print(f"Built UPGRADED MARBLE RUSH 86 assets (Phys={len(phys_blob)}B, SGT={len(sgt)}B)")


if __name__ == "__main__":
    build_marble_assets()
