#!/usr/bin/env python3
"""
Extract maps, palette, slim 8x8 & 4x8 fonts, and graphics for ALL 4 editions from DS20.d88:
  - MSX1 SCREEN 2 (TMS9918A): 16x16 2x2 char tiles + 16x16 HW sprites (16 slots incl. 4 hero walk frames!)
  - MSX2 SCREEN 4 (V9938):    16x16 2x2 char tiles + Mode 2 per-line color HW sprites
  - MSX2 SCREEN 5 (V9938):    16x16 4bpp HMMM tiles + Mode 2 per-line color HW sprites
  - MSX2 SCREEN 7 (V9938):    32x16 4bpp HMMM tiles + 32x16 4-color LMMM sprites
"""
import os
import struct

D88_PATH = "DS20.d88"
ASSETS_DIR = "assets"

PALETTE_RGB3 = [
    (0, 0, 0),  # 0: transparent / black
    (0, 0, 0),  # 1: black (UI bg)
    (0, 5, 1),  # 2: medium green
    (1, 7, 2),  # 3: light green (PC-88 brick wall)
    (0, 1, 5),  # 4: PC-88 dark blue (map bg)
    (2, 3, 7),  # 5: light blue
    (5, 1, 1),  # 6: dark red
    (1, 7, 7),  # 7: cyan (sword, ring, ghost, warp)
    (7, 1, 1),  # 8: PC-88 red (dragon, fire)
    (7, 3, 3),  # 9: light red (Zound!, dragon body)
    (6, 5, 1),  # 10: dark yellow (chest)
    (7, 7, 1),  # 11: PC-88 yellow (coin, key, crown, HUD header)
    (0, 4, 1),  # 12: dark green
    (7, 1, 7),  # 13: magenta (power stone, potion)
    (5, 5, 5),  # 14: gray (gravestone)
    (7, 7, 7),  # 15: white (hero, home, cross, text)
]


def read_d88_tracks(path):
    data = open(path, "rb").read()
    offsets = [struct.unpack_from("<I", data, 0x20 + i * 4)[0] for i in range(164)]
    tracks = {}
    for tidx, off in enumerate(offsets):
        if not off:
            continue
        pos = off
        c, h, r, n, nsec, dens, delf, stat = struct.unpack_from("<BBBBHBBB", data, pos)
        secs = {}
        for _ in range(nsec):
            c, h, r, n, nsec2, dens, delf, stat = struct.unpack_from("<BBBBHBBB", data, pos)
            ssize = struct.unpack_from("<H", data, pos + 14)[0]
            secs[r] = data[pos + 16 : pos + 16 + ssize]
            pos += 16 + ssize
        tracks[tidx] = secs
    return tracks


def parse_directory(tracks):
    t1 = tracks[1]
    dir_data = t1[1] + t1[2]
    entries = {}
    for i in range(0, len(dir_data), 16):
        ent = dir_data[i : i + 16]
        if ent[7] != 0x4D:
            continue
        name = ent[0:6].replace(b"\x00", b"").decode("ascii", "replace").strip()
        if not name:
            name = f"UNNAMED_{i // 16:02d}"
        st_t, st_r, en_t, en_r = ent[12], ent[13], ent[14], ent[15]
        buf = bytearray()
        for t in range(st_t, en_t + 1):
            tr = tracks[t]
            rs = st_r if t == st_t else 1
            re = en_r if t == en_t else 5
            for r in range(rs, re + 1):
                if r in tr:
                    buf.extend(tr[r])
        entries[name] = bytes(buf)
    return entries


def unpack_40x20(plane_100b):
    src = [[0] * 40 for _ in range(20)]
    for y in range(20):
        for bx in range(5):
            b = plane_100b[y * 5 + bx]
            for bit in range(8):
                src[y][bx * 8 + bit] = (b >> (7 - bit)) & 1
    return src


def downsample_40x20(plane_100b, dw, dh, threshold=0.32):
    src = unpack_40x20(plane_100b)
    dst = [[0] * dw for _ in range(dh)]
    for dy in range(dh):
        y0 = int(dy * 20 / dh)
        y1 = max(y0 + 1, int((dy + 1) * 20 / dh))
        for dx in range(dw):
            x0 = int(dx * 40 / dw)
            x1 = max(x0 + 1, int((dx + 1) * 40 / dw))
            total = 0
            ones = 0
            for y in range(y0, min(20, y1)):
                for x in range(x0, min(40, x1)):
                    total += 1
                    ones += src[y][x]
            dst[dy][dx] = 1 if (ones / total) >= threshold else 0
    return dst


def pack_4bpp(grid, w, h):
    out = bytearray((w // 2) * h)
    for y in range(h):
        for bx in range(w // 2):
            hi = grid[y][bx * 2] & 0x0F
            lo = grid[y][bx * 2 + 1] & 0x0F
            out[y * (w // 2) + bx] = (hi << 4) | lo
    return bytes(out)


def grid16_to_sc4_4chars(grid16, fg_col, bg_col=4):
    pat = bytearray()
    col = bytearray()
    cbyte = ((fg_col & 0x0F) << 4) | (bg_col & 0x0F)
    for cy in range(2):
        for cx in range(2):
            for y in range(8):
                b = 0
                for x in range(8):
                    if grid16[cy * 8 + y][cx * 8 + x]:
                        b |= 1 << (7 - x)
                pat.append(b)
                col.append(cbyte)
    return bytes(pat), bytes(col)


def grid16_to_hw_sprite(grid16):
    out = bytearray()
    for y in range(16):
        b = 0
        for x in range(8):
            if grid16[y][x]:
                b |= 1 << (7 - x)
        out.append(b)
    for y in range(16):
        b = 0
        for x in range(8):
            if grid16[y][8 + x]:
                b |= 1 << (7 - x)
        out.append(b)
    return bytes(out)


def build_font_8x8_slim():
    """Crisp slim 5x6 font inside 8x8 cells (clean spacing for SC2/SC4/SC5/SC7)."""
    glyphs = {
        ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00],
        '!': [0x10,0x10,0x10,0x10,0x00,0x10,0x00,0x00],
        '"': [0x28,0x28,0x00,0x00,0x00,0x00,0x00,0x00],
        '#': [0x28,0x7C,0x28,0x7C,0x28,0x00,0x00,0x00],
        '$': [0x10,0x3C,0x50,0x38,0x14,0x78,0x10,0x00],
        '%': [0x64,0x68,0x10,0x2C,0x4C,0x00,0x00,0x00],
        '&': [0x30,0x48,0x30,0x4A,0x44,0x3A,0x00,0x00],
        "'": [0x10,0x20,0x00,0x00,0x00,0x00,0x00,0x00],
        '(': [0x10,0x20,0x20,0x20,0x20,0x10,0x00,0x00],
        ')': [0x20,0x10,0x10,0x10,0x10,0x20,0x00,0x00],
        '*': [0x00,0x28,0x10,0x7C,0x10,0x28,0x00,0x00],
        '+': [0x00,0x10,0x10,0x7C,0x10,0x10,0x00,0x00],
        ',': [0x00,0x00,0x00,0x00,0x10,0x10,0x20,0x00],
        '-': [0x00,0x00,0x00,0x7C,0x00,0x00,0x00,0x00],
        '.': [0x00,0x00,0x00,0x00,0x00,0x10,0x00,0x00],
        '/': [0x04,0x08,0x10,0x20,0x40,0x00,0x00,0x00],
        '0': [0x38,0x44,0x4C,0x54,0x64,0x38,0x00,0x00],
        '1': [0x10,0x30,0x10,0x10,0x10,0x38,0x00,0x00],
        '2': [0x38,0x44,0x08,0x10,0x20,0x7C,0x00,0x00],
        '3': [0x38,0x44,0x18,0x04,0x44,0x38,0x00,0x00],
        '4': [0x08,0x18,0x28,0x48,0x7C,0x08,0x00,0x00],
        '5': [0x7C,0x40,0x78,0x04,0x44,0x38,0x00,0x00],
        '6': [0x38,0x40,0x78,0x44,0x44,0x38,0x00,0x00],
        '7': [0x7C,0x04,0x08,0x10,0x20,0x20,0x00,0x00],
        '8': [0x38,0x44,0x38,0x44,0x44,0x38,0x00,0x00],
        '9': [0x38,0x44,0x3C,0x04,0x08,0x30,0x00,0x00],
        ':': [0x00,0x10,0x00,0x00,0x10,0x00,0x00,0x00],
        ';': [0x00,0x10,0x00,0x00,0x10,0x20,0x00,0x00],
        '<': [0x08,0x10,0x20,0x10,0x08,0x00,0x00,0x00],
        '=': [0x00,0x00,0x7C,0x00,0x7C,0x00,0x00,0x00],
        '>': [0x20,0x10,0x08,0x10,0x20,0x00,0x00,0x00],
        '?': [0x38,0x44,0x08,0x10,0x00,0x10,0x00,0x00],
        '@': [0x38,0x44,0x5C,0x54,0x40,0x3C,0x00,0x00],
        'A': [0x38,0x44,0x44,0x7C,0x44,0x44,0x00,0x00],
        'B': [0x78,0x44,0x78,0x44,0x44,0x78,0x00,0x00],
        'C': [0x38,0x44,0x40,0x40,0x44,0x38,0x00,0x00],
        'D': [0x70,0x48,0x44,0x44,0x48,0x70,0x00,0x00],
        'E': [0x7C,0x40,0x78,0x40,0x40,0x7C,0x00,0x00],
        'F': [0x7C,0x40,0x78,0x40,0x40,0x40,0x00,0x00],
        'G': [0x38,0x40,0x4C,0x44,0x44,0x38,0x00,0x00],
        'H': [0x44,0x44,0x7C,0x44,0x44,0x44,0x00,0x00],
        'I': [0x38,0x10,0x10,0x10,0x10,0x38,0x00,0x00],
        'J': [0x1C,0x08,0x08,0x48,0x48,0x30,0x00,0x00],
        'K': [0x44,0x48,0x70,0x48,0x44,0x44,0x00,0x00],
        'L': [0x40,0x40,0x40,0x40,0x40,0x7C,0x00,0x00],
        'M': [0x44,0x6C,0x54,0x44,0x44,0x44,0x00,0x00],
        'N': [0x44,0x64,0x54,0x4C,0x44,0x44,0x00,0x00],
        'O': [0x38,0x44,0x44,0x44,0x44,0x38,0x00,0x00],
        'P': [0x78,0x44,0x44,0x78,0x40,0x40,0x00,0x00],
        'Q': [0x38,0x44,0x44,0x54,0x48,0x34,0x00,0x00],
        'R': [0x78,0x44,0x44,0x78,0x48,0x44,0x00,0x00],
        'S': [0x3C,0x40,0x38,0x04,0x44,0x38,0x00,0x00],
        'T': [0x7C,0x10,0x10,0x10,0x10,0x10,0x00,0x00],
        'U': [0x44,0x44,0x44,0x44,0x44,0x38,0x00,0x00],
        'V': [0x44,0x44,0x44,0x44,0x28,0x10,0x00,0x00],
        'W': [0x44,0x44,0x44,0x54,0x6C,0x44,0x00,0x00],
        'X': [0x44,0x28,0x10,0x28,0x44,0x44,0x00,0x00],
        'Y': [0x44,0x44,0x28,0x10,0x10,0x10,0x00,0x00],
        'Z': [0x7C,0x08,0x10,0x20,0x40,0x7C,0x00,0x00],
        '[': [0x30,0x20,0x20,0x20,0x20,0x30,0x00,0x00],
        '\\': [0x40,0x20,0x10,0x08,0x04,0x00,0x00,0x00],
        ']': [0x30,0x10,0x10,0x10,0x10,0x30,0x00,0x00],
        '^': [0x10,0x28,0x44,0x00,0x00,0x00,0x00,0x00],
        '_': [0x00,0x00,0x00,0x00,0x00,0x7C,0x00,0x00],
    }
    out = bytearray()
    for code in range(32, 96):
        out.extend(glyphs.get(chr(code), [0] * 8))
    return bytes(out)


def build_font_4x8():
    """Ultra-compact 3x5 (in 4x8 nibble) font for 2-chars-per-cell 20-col HUD in Phase 2."""
    g = {
        ' ': [0,0,0,0,0,0,0,0],
        '0': [0xE,0xA,0xA,0xA,0xE,0,0,0], '1': [0x4,0xC,0x4,0x4,0xE,0,0,0],
        '2': [0xE,0x2,0xE,0x8,0xE,0,0,0], '3': [0xE,0x2,0x6,0x2,0xE,0,0,0],
        '4': [0xA,0xA,0xE,0x2,0x2,0,0,0], '5': [0xE,0x8,0xE,0x2,0xE,0,0,0],
        '6': [0xE,0x8,0xE,0xA,0xE,0,0,0], '7': [0xE,0x2,0x4,0x4,0x4,0,0,0],
        '8': [0xE,0xA,0xE,0xA,0xE,0,0,0], '9': [0xE,0xA,0xE,0x2,0xE,0,0,0],
        ':': [0x0,0x4,0x0,0x4,0x0,0,0,0], '/': [0x2,0x2,0x4,0x8,0x8,0,0,0],
        '-': [0x0,0x0,0xE,0x0,0x0,0,0,0], '.': [0x0,0x0,0x0,0x0,0x4,0,0,0],
        'A': [0x4,0xA,0xE,0xA,0xA,0,0,0], 'B': [0xC,0xA,0xC,0xA,0xC,0,0,0],
        'C': [0x6,0x8,0x8,0x8,0x6,0,0,0], 'D': [0xC,0xA,0xA,0xA,0xC,0,0,0],
        'E': [0xE,0x8,0xC,0x8,0xE,0,0,0], 'F': [0xE,0x8,0xC,0x8,0x8,0,0,0],
        'G': [0x6,0x8,0xA,0xA,0x6,0,0,0], 'H': [0xA,0xA,0xE,0xA,0xA,0,0,0],
        'I': [0xE,0x4,0x4,0x4,0xE,0,0,0], 'J': [0x6,0x2,0x2,0xA,0x4,0,0,0],
        'K': [0xA,0xA,0xC,0xA,0xA,0,0,0], 'L': [0x8,0x8,0x8,0x8,0xE,0,0,0],
        'M': [0xA,0xE,0xE,0xA,0xA,0,0,0], 'N': [0xC,0xA,0xA,0xA,0xA,0,0,0],
        'O': [0x4,0xA,0xA,0xA,0x4,0,0,0], 'P': [0xC,0xA,0xC,0x8,0x8,0,0,0],
        'Q': [0x4,0xA,0xA,0xC,0x6,0,0,0], 'R': [0xC,0xA,0xC,0xA,0xA,0,0,0],
        'S': [0x6,0x8,0x4,0x2,0xC,0,0,0], 'T': [0xE,0x4,0x4,0x4,0x4,0,0,0],
        'U': [0xA,0xA,0xA,0xA,0xE,0,0,0], 'V': [0xA,0xA,0xA,0xA,0x4,0,0,0],
        'W': [0xA,0xA,0xE,0xE,0xA,0,0,0], 'X': [0xA,0xA,0x4,0xA,0xA,0,0,0],
        'Y': [0xA,0xA,0x4,0x4,0x4,0,0,0], 'Z': [0xE,0x2,0x4,0x8,0xE,0,0,0],
    }
    out = bytearray()
    for code in range(32, 96):
        rows = g.get(chr(code), [0] * 8)
        out.extend([(r & 0x0F) << 4 for r in rows])  # stored in upper nibble
    return bytes(out)


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    tracks = read_d88_tracks(D88_PATH)
    entries = parse_directory(tracks)

    # 1. All 20 MAZEs
    for idx, ch in enumerate("123456789ABCDEFGHIJK", start=1):
        m = (entries[f"MAZE{ch}1"][:0x1000] + entries[f"MAZE{ch}2"][:0x1000])[:8000]
        open(os.path.join(ASSETS_DIR, f"maze{idx:02d}.bin"), "wb").write(m)

    # 2. 24 Map Tiles for SC2/SC4, SC5, SC7
    tile_colors = {
        0:  (4, 4),   1:  (3, 4),   2:  (15, 4),  3:  (14, 4),
        4:  (9, 4),   5:  (11, 4),  6:  (10, 4),  7:  (8, 4),
        8:  (8, 4),   9:  (8, 4),   10: (9, 4),   11: (8, 4),
        12: (7, 4),   13: (11, 4),  14: (11, 4),  15: (15, 4),
        16: (13, 4),  17: (7, 4),   18: (11, 4),  19: (13, 4),
        20: (2, 4),   21: (12, 4),  22: (7, 4),   23: (15, 4),
    }
    data9 = entries["DATA9"]
    sc7_tiles, sc5_tiles, sc4_pat, sc4_col = bytearray(), bytearray(), bytearray(), bytearray()
    for tid in range(24):
        raw = data9[tid * 100 : (tid + 1) * 100]
        fg, bg = tile_colors[tid]
        b7 = downsample_40x20(raw, 32, 16, 0.42 if tid in (1, 20) else 0.30)
        sc7_tiles.extend(pack_4bpp([[fg if b7[y][x] else bg for x in range(32)] for y in range(16)], 32, 16))
        th16 = 0.45 if tid in (1, 20) else (0.22 if tid in (12, 14, 15, 16, 17, 18, 22) else 0.30)
        b16 = downsample_40x20(raw, 16, 16, th16)
        sc5_tiles.extend(pack_4bpp([[fg if b16[y][x] else bg for x in range(16)] for y in range(16)], 16, 16))
        p4, cl4 = grid16_to_sc4_4chars(b16, fg, bg)
        sc4_pat.extend(p4)
        sc4_col.extend(cl4)

    open(os.path.join(ASSETS_DIR, "tiles32x16.bin"), "wb").write(sc7_tiles)
    open(os.path.join(ASSETS_DIR, "sc5_tiles16x16.bin"), "wb").write(sc5_tiles)
    open(os.path.join(ASSETS_DIR, "sc4_tiles_pat.bin"), "wb").write(sc4_pat)
    open(os.path.join(ASSETS_DIR, "sc4_tiles_col.bin"), "wb").write(sc4_col)

    # 3. 16 Unified Sprites (0..3 = Hero walk frames! 4=Ghost, 5=Zound!, 6..14=9 Monsters, 15=Indicator)
    spr_raw = entries["DATAA"][:0x1000] + entries["DATAB"][:0x1000] + entries["DATAC"][:0x1000]
    selected_sprites = [
        ("hero_ns_0",  19,  8,  7, 15),  # 0: Hero no-sword step A
        ("hero_ns_1",  20,  8,  7, 15),  # 1: Hero no-sword step B
        ("hero_sw_0",  22,  8,  7, 15),  # 2: Hero sword step A
        ("hero_sw_1",  23,  8,  7, 15),  # 3: Hero sword step B
        ("ghost",       6, 13,  7, 15),  # 4: Thief Ghost
        ("zound",       1,  8, 11, 15),  # 5: Zound! attack FX
        ("mon_skel",   28,  9, 14, 15),  # 6
        ("mon_dino",   30,  8,  3, 11),  # 7
        ("mon_garg",   31,  8, 13, 15),  # 8
        ("mon_slime",  32,  9,  3, 11),  # 9
        ("mon_eye",    35,  8,  7, 15),  # 10
        ("mon_reaper", 38,  8, 14, 15),  # 11
        ("mon_bat",    39, 13,  7, 11),  # 12
        ("mon_knight", 48,  8,  7, 15),  # 13
        ("mon_demon",  50,  8, 13, 11),  # 14
        ("indicator",   5,  9, 11, 15),  # 15: Indicator runner
    ]
    sc7_spr, m2_pat, m2_col, sc2_col = bytearray(), bytearray(), bytearray(), bytearray()
    for name, sidx, cR, cG, cRG in selected_sprites:
        r_p = spr_raw[sidx * 200 : sidx * 200 + 100]
        g_p = spr_raw[sidx * 200 + 100 : sidx * 200 + 200]
        # SC7 32x16 4-color
        r7 = downsample_40x20(r_p, 32, 16, 0.30)
        g7 = downsample_40x20(g_p, 32, 16, 0.30)
        c7 = [[(cRG if (r7[y][x] and g7[y][x]) else (cR if r7[y][x] else (cG if g7[y][x] else 0))) for x in range(32)] for y in range(16)]
        sc7_spr.extend(pack_4bpp(c7, 32, 16))
        # SC2/SC4/SC5 16x16 HW sprite
        r16 = downsample_40x20(r_p, 16, 16, 0.28)
        g16 = downsample_40x20(g_p, 16, 16, 0.28)
        b16 = [[1 if (r16[y][x] or g16[y][x]) else 0 for x in range(16)] for y in range(16)]
        m2_pat.extend(grid16_to_hw_sprite(b16))
        sc2_col.append(cRG if name.startswith("hero") else (cG if name == "ghost" else cR))
        for y in range(16):
            crg = sum(1 for x in range(16) if r16[y][x] and g16[y][x])
            cr  = sum(1 for x in range(16) if r16[y][x] and not g16[y][x])
            cg  = sum(1 for x in range(16) if g16[y][x] and not r16[y][x])
            lc = cR if (cr >= cg and cr >= crg and cr > 0) else (cG if (cg >= cr and cg >= crg and cg > 0) else cRG)
            m2_col.append(lc & 0x0F)

    open(os.path.join(ASSETS_DIR, "sprites32x16.bin"), "wb").write(sc7_spr)
    open(os.path.join(ASSETS_DIR, "spr_m2_pat.bin"), "wb").write(m2_pat)
    open(os.path.join(ASSETS_DIR, "spr_m2_col.bin"), "wb").write(m2_col)
    open(os.path.join(ASSETS_DIR, "spr_sc2_col.bin"), "wb").write(sc2_col)

    # 4. Palette + Slim 8x8 & 4x8 Fonts
    pal_bin = bytearray()
    for r, g, b in PALETTE_RGB3:
        pal_bin.append(((r & 7) << 4) | (b & 7))
        pal_bin.append(g & 7)
    open(os.path.join(ASSETS_DIR, "palette.bin"), "wb").write(pal_bin)
    open(os.path.join(ASSETS_DIR, "font_8x8.bin"), "wb").write(build_font_8x8_slim())
    open(os.path.join(ASSETS_DIR, "font_4x8.bin"), "wb").write(build_font_4x8())
    print("Extracted v01 unified assets (4 hero walk frames + slim 8x8 + 4x8 fonts) for SC2/SC4/SC5/SC7!")


if __name__ == "__main__":
    main()
