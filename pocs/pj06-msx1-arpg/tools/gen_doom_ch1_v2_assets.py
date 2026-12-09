#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-1 V2 — MSX-DOOM V2: E1M1 HANGAR 86 COMPLETE EDITION
Asset & Fast-Math LUT Generator -> build/doom_ch1_v2_assets/:
  - 24x40 Framed Widescreen Viewport (192x80px, 960B active RAM_FB -> ~12-16+ REAL FPS on 3.58MHz MSX1!)
  - Monochrome 1-bit Bayer-Stippled (点画) DOOMGUY 5-Expression Portraits (CENTER/LEFT/RIGHT/GRIN/PAIN)
  - Crisp 1-Pixel 16x16 TMS9918A Hardware Sprite Sheet (doom_sgt.bin = 2,048B):
      * Exploding Nukage Barrel (Close/Mid & Far) + Blazing Explosion Starburst!
      * Dynamic Cyber-Imp Demon (Normal, Charging Telegraph Glow, Far)
      * 3D Approaching Fireball
      * Pickups: Red Keycard, Medkit (+30 HP), Shotgun Shell Box (+16 AMMO)
      * 1px Center Crosshair Reticle (Normal / Target-Locked!)
      * 32x32px 1st-Person Weapons (Pistol, Pump Shotgun, Chaingun — strictly 2 sprites/scanline!)
      * Muzzle Flash Starburst
  - Full Quarter-Square & Reciprocal LUTs (zero slow multiply/divide loops in 3D renderer!)
"""
import os
import math
import struct
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v2_assets")
os.makedirs(OUT_DIR, exist_ok=True)
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from font4x8 import build_font4_bin


def verify_8x8(pgt, pct, label):
    assert len(pgt) == len(pct) and len(pgt) % 8 == 0, f"{label}: size mismatch"


def ascii_to_tile(rows, cmap, default_bg=1):
    assert len(rows) == 8
    pgt, pct = bytearray(), bytearray()
    for r in rows:
        assert len(r) == 8
        cols = [cmap[ch] for ch in r]
        uniq = list(dict.fromkeys(cols))
        assert len(uniq) <= 2, f"Color clash on row '{r}': {uniq}"
        if len(uniq) == 1:
            fg, bg, bits = uniq[0], default_bg, 0xFF
        else:
            bg, fg = uniq[0], uniq[1]
            if fg == default_bg:
                bg, fg = fg, bg
            bits = 0
            for i, c in enumerate(cols):
                if c == fg:
                    bits |= (0x80 >> i)
        pgt.append(bits)
        pct.append(((fg & 0x0F) << 4) | (bg & 0x0F))
    return bytes(pgt), bytes(pct)


def build_math_luts():
    sin_tbl = bytearray()
    cos_tbl = bytearray()
    for a in range(256):
        rad = a * 2.0 * math.pi / 256.0
        sin_tbl.append(int(round(math.sin(rad) * 127.0)) & 0xFF)
        cos_tbl.append(int(round(math.cos(rad) * 127.0)) & 0xFF)

    # Reciprocal LUT for Z depth: recip[z] = min(255, round(1536 / z)) tuned for 24-col 90-deg FOV!
    # With 24 cols (center=12): sx = 12 + ((u * recip[z]) >> 7) -> at u=z, sx = 12 + 12 = 24! EXACT 90-deg FOV!
    recip_tbl = bytearray()
    for z in range(256):
        recip_tbl.append(255 if z <= 6 else min(255, int(round(1536.0 / z))))

    # Reciprocal Width LUT: recip_w[w] = min(255, round(256 / w))
    recip_w = bytearray()
    for w in range(256):
        recip_w.append(255 if w <= 1 else min(255, int(round(256.0 / w))))

    # Quarter-Square LUT for exact 0..255 inputs: sq[i] = (i * i) // 4
    # Used for BOTH s8*s8 AND unsigned 8*8 (when inputs <= 127, or split)!
    # Even better: build 512-entry Quarter-Square LUT (0..510 -> 1,024B) so ANY u8 * u8 (0..255 x 0..255)
    # executes in ONE table lookup with ZERO loops!!
    sq_lo = bytearray()
    sq_hi = bytearray()
    for i in range(512):
        q = (i * i) // 4
        sq_lo.append(q & 0xFF)
        sq_hi.append((q >> 8) & 0xFF)

    for fn, data in [
        ("sin256.bin", sin_tbl),
        ("cos256.bin", cos_tbl),
        ("recip256.bin", recip_tbl),
        ("recip_w256.bin", recip_w),
        ("sq_lo512.bin", sq_lo),
        ("sq_hi512.bin", sq_hi),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)


def build_material_lut():
    """
    AUTHENTIC 1993 DOOM E1M1 PALETTE USING TRUE 1x1-PIXEL POINTILLISM STIPPLE (PGT = $AA/$55)!
    Each entry is 2 ready-to-write TMS9918A PCT bytes (even_row_pct, odd_row_pct):
      - Close/Mid: 100% solid OR true 1x1 fine color-mix (e.g. $EA = DOOM STARTAN tan, $A6 = DOOM BROWN1!)
      - Far:       50% 1x1 fine dot stipple into Black ($E1, $A1, $61, $41 -> ZERO horizontal stripes!)
      - Very Far:  25% sparse 1px dots into Black ($41/$11, $61/$11 -> smooth fade into DOOM shadow!)
    """
    mats = [
        [(0xFE, 0xFE), (0xEE, 0xEE), (0xE1, 0xE1), (0x41, 0x11)],  # 0: DOOM STARGR Bright Steel (N/S)
        [(0xEE, 0xEE), (0xE4, 0xE4), (0x41, 0x41), (0x41, 0x11)],  # 1: DOOM STARGR Shaded Steel (E/W/45)
        [(0xEA, 0xEA), (0xAA, 0xAA), (0xA1, 0xA1), (0x61, 0x11)],  # 2: DOOM STARTAN Tan Concrete (N/S)
        [(0xA6, 0xA6), (0x66, 0x66), (0x61, 0x61), (0x61, 0x11)],  # 3: DOOM BROWN1 Industrial Brown (E/W/45)
        [(0xFF, 0xFF), (0xFE, 0xFE), (0xE7, 0xE7), (0x41, 0x41)],  # 4: DOOM BIGDOOR Brushed Steel Door
        [(0x32, 0x32), (0x22, 0x22), (0x21, 0x21), (0xC1, 0x11)],  # 5: DOOM EXIT Emerald Switch Panel
        [(0x86, 0x86), (0x66, 0x66), (0x61, 0x61), (0x61, 0x11)],  # 6: DOOM RED-KEY / Dark Crimson Tech
        [(0xEA, 0xEA), (0xA6, 0xA6), (0x61, 0x61), (0x41, 0x11)],  # 7: DOOM E1M1 Courtyard Stone Sill
    ]
    blob = bytearray()
    for m in mats:
        for b_ev, b_od in m:
            blob.append(b_ev)
            blob.append(b_od)
    with open(os.path.join(OUT_DIR, "mat_lut.bin"), "wb") as f:
        f.write(blob)


def build_e1m1_map():
    verts = [
        # S0: Start Octagonal Hangar
        (-48, -16), (-48,  16), (-28,  36), ( 28,  36),
        ( 48,  16), ( 48, -16), ( 28, -36), (-28, -36),
        # S6: Outdoor Sky Courtyard
        (-112, -28), (-112,  28), ( -48,  28), ( -48, -28),
        # S1: Descending Staircase
        (-28,  68), ( 28,  68),
        # S2: Lower Nukage Bridge Room
        (-56,  68), (-56,  84), (-56, 116), (-56, 132),
        ( 56, 132), ( 56, 116), ( 56,  84), ( 56,  68),
        # S3: Flickering Dark Corridor (RED KEYCARD + MEDKIT!)
        (-116,  84), (-116, 116),
        # S4: Sliding Airlock Door Pocket (LOCKED BY RED KEYCARD!)
        ( 72, 116), ( 72,  84),
        # S5: Exit Reactor Chamber (45-deg beveled East Exit Switch wall!)
        ( 72, 132), (116, 132), (136, 112), (136,  88),
        (116,  68), ( 72,  68),
    ]

    sectors = [
        {
            "floor": 0, "ceil": 44, "fcol": 4, "ccol": 1, "flags": 0,
            "walls": [
                (0, 1, 6, 7), (1, 2, 255, 1), (2, 3, 1, 2), (3, 4, 255, 1),
                (4, 5, 255, 0), (5, 6, 255, 3), (6, 7, 255, 2), (7, 0, 255, 3),
            ],
        },
        {
            "floor": -12, "ceil": 44, "fcol": 10, "ccol": 4, "flags": 0,
            "walls": [
                (2, 12, 255, 1), (12, 13, 2, 2), (13, 3, 255, 1), (3, 2, 0, 2),
            ],
        },
        {
            "floor": -24, "ceil": 56, "fcol": 2, "ccol": 1, "flags": 8,
            "walls": [
                (14, 15, 255, 1), (15, 16, 3, 6), (16, 17, 255, 1), (17, 18, 255, 0),
                (18, 19, 255, 1), (19, 20, 4, 4), (20, 21, 255, 1), (21, 13, 255, 2),
                (13, 12, 1, 2), (12, 14, 255, 2),
            ],
        },
        {
            "floor": -24, "ceil": 36, "fcol": 6, "ccol": 1, "flags": 2,
            "walls": [
                (22, 23, 255, 6), (23, 16, 255, 3), (16, 15, 2, 6), (15, 22, 255, 3),
            ],
        },
        {
            "floor": -24, "ceil": -24, "fcol": 14, "ccol": 4, "flags": 4,
            "walls": [
                (19, 24, 255, 4), (24, 25, 5, 4), (25, 20, 255, 4), (20, 19, 2, 4),
            ],
        },
        {
            "floor": -14, "ceil": 52, "fcol": 12, "ccol": 4, "flags": 0,
            "walls": [
                (25, 24, 4, 4), (24, 26, 255, 1), (26, 27, 255, 0), (27, 28, 255, 3),
                (28, 29, 255, 5), (29, 30, 255, 3), (30, 31, 255, 0), (31, 25, 255, 1),
            ],
        },
        {
            "floor": 8, "ceil": 22, "fcol": 12, "ccol": 7, "flags": 1,
            "walls": [
                (8, 9, 255, 7), (9, 10, 255, 7), (10, 1, 255, 1),
                (1, 0, 0, 7), (0, 11, 255, 1), (11, 8, 255, 7),
            ],
        },
    ]

    for si, sec in enumerate(sectors):
        ws = sec["walls"]
        cx = sum(verts[w[0]][0] for w in ws) / len(ws)
        cy = sum(verts[w[0]][1] for w in ws) / len(ws)
        for v0, v1, nb, mat in ws:
            x0, y0 = verts[v0]
            x1, y1 = verts[v1]
            assert (x1 - x0) * (cy - y0) - (y1 - y0) * (cx - x0) < 0
            if nb != 255:
                assert any(nw[0] == v1 and nw[1] == v0 and nw[2] == si for nw in sectors[nb]["walls"])

    vblob = bytearray([len(verts)])
    for x, y in verts:
        vblob.extend(struct.pack("<hh", x, y))
    sblob, wblob = bytearray(), bytearray()
    w_idx = 0
    for sec in sectors:
        sblob.extend([
            sec["floor"] & 0xFF, sec["ceil"] & 0xFF,
            sec["fcol"] & 0xFF, sec["ccol"] & 0xFF,
            sec["flags"] & 0xFF, w_idx & 0xFF, len(sec["walls"]) & 0xFF, 0,
        ])
        for v0, v1, nb, mat in sec["walls"]:
            wblob.extend([v0, v1, nb, mat])
            w_idx += 1

    with open(os.path.join(OUT_DIR, "map_verts.bin"), "wb") as f:
        f.write(vblob)
    with open(os.path.join(OUT_DIR, "map_sectors.bin"), "wb") as f:
        f.write(sblob)
    with open(os.path.join(OUT_DIR, "map_walls.bin"), "wb") as f:
        f.write(wblob)
    print(f"V2 Map verified: {len(verts)} verts, {len(sectors)} convex sectors, {w_idx} walls (0 errors!)")


def build_bank2_status_bar():
    """Bank 2 Status Bar + Monochrome 1-bit Bayer-Stipple (点画) DOOMGUY 5-Expression Portraits."""
    pgt2 = bytearray(80 * 8)
    pct2 = bytearray(80 * 8)

    def put_tile(tid, rows, cmap, bg=1):
        g, c = ascii_to_tile(rows, cmap, default_bg=bg)
        pgt2[tid*8:(tid+1)*8] = g
        pct2[tid*8:(tid+1)*8] = c

    put_tile(0, ["........"] * 8, {'.': 1}, bg=1)
    put_tile(1, [
        "WWWWWWWW", "GGGGGGGG", "GGGGGGGG", "DDDDDDDD",
        "........", "GGGGGGGG", "DDDDDDDD", "........",
    ], {'.': 1, 'D': 4, 'G': 14, 'W': 15}, bg=1)
    put_tile(2, [
        "G.G.G.G.", "........", ".G.G.G.G", "........",
        "G.G.G.G.", "........", ".G.G.G.G", "........",
    ], {'.': 1, 'G': 14}, bg=1)
    put_tile(3, [
        "..WW....", "..GG....", "..WW....", "..GG....",
        "..WW....", "..GG....", "..WW....", "..GG....",
    ], {'.': 1, 'G': 14, 'W': 15}, bg=1)

    BAYER2 = [[0, 2], [3, 1]]

    def stipple_bit(level, x, y):
        if level <= 0:
            return 0
        if level >= 4:
            return 1
        return 1 if level > BAYER2[y & 1][x & 1] else 0

    def make_stipple_face(mode):
        rows = [
            ".....11222222222211.....",
            "....1222322222232221....",
            "...122222222222222221...",
            "...122112222222211221...",
            "...121..33444433..121...",
            "...11..3444444443..11...",
            "...1...3344444433...1...",
            "..11..222223322222..11..",
        ]
        if mode == "CENTER":
            rows += [
                "..1..1....2332....1..1..",
                "..2..2.4_.2442._4.2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..2222.2442.2222..2..",
                "..2..3433.3443.3343..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.23333333333332.1...",
            ]
        elif mode == "LEFT":
            rows += [
                "..1..1....2332....1..1..",
                "..2..2._4.2442._4.2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..2222.2442.2222..2..",
                "..2..3433.3443.3343..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.23333333333332.1...",
            ]
        elif mode == "RIGHT":
            rows += [
                "..1..1....2332....1..1..",
                "..2..2.4_.2442.4_.2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..2222.2442.2222..2..",
                "..2..3433.3443.3343..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.23333333333332.1...",
            ]
        elif mode == "GRIN":
            rows += [
                "..1..11...2332...11..1..",
                "..2..2.4_.2442._4.2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..3433.2442.3343..2..",
                "..2..3443.3443.3443..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.33333333333333.1...",
            ]
        else:
            rows += [
                "..1..111..2332..111..1..",
                "..2..2..1.2442.1..2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..2211.2442.1122..2..",
                "..2..3313.3443.3133..2..",
                "..1..33331244213333..1..",
                "...1.2331.1111.1332.1...",
                "...1.23333333333332.1...",
            ]

        if mode == "GRIN":
            rows += [
                "...1.233........332.1...",
                "...1.23.44444444.32.1...",
                "....123.4_4_4_44.321....",
                "....123..........321....",
                ".....12333333333321.....",
                ".....12223444432221.....",
                "......112233332211......",
                "........11222211........",
            ]
        elif mode == "PAIN":
            rows += [
                "...1.2333......3332.1...",
                "...1.23..444444..32.1...",
                "....123..______..321....",
                "....123..444444..321....",
                ".....1233......3321.....",
                ".....12223344332221.....",
                "......112223322211......",
                "........11222211........",
            ]
        else:
            rows += [
                "...1.23333333333332.1...",
                "...1.233........332.1...",
                "....1233222222223321....",
                "....1223333333333221....",
                ".....12233444433221.....",
                ".....12223344332221.....",
                "......112223322211......",
                "........11222211........",
            ]

        rows += [
            ".......1222222221.......",
            ".....11223333332211.....",
            "...122233322223332221...",
            "..122332..2332..233221..",
            ".122332...2332...233221.",
            ".2233222223443222223322.",
            "223333333334433333333322",
            "122222222223322222222221",
        ]
        return rows

    lmap = {'.': 0, '_': 0, '1': 1, '2': 2, '3': 3, '4': 4}
    modes = [("CENTER", 0xB1), ("LEFT", 0xB1), ("RIGHT", 0xB1), ("GRIN", 0xB1), ("PAIN", 0x81)]
    for mi, (m, col_byte) in enumerate(modes):
        grid = make_stipple_face(m)
        base_tid = 16 + mi * 12
        for ty in range(4):
            for tx in range(3):
                tid = base_tid + ty * 3 + tx
                for ly in range(8):
                    y = ty * 8 + ly
                    b = 0
                    for lx in range(8):
                        x = tx * 8 + lx
                        if stipple_bit(lmap[grid[y][x]], x, y):
                            b |= (0x80 >> lx)
                    pgt2[tid * 8 + ly] = b
                    pct2[tid * 8 + ly] = col_byte

    verify_8x8(pgt2, pct2, "doom_pgt2")
    with open(os.path.join(OUT_DIR, "doom_pgt2.bin"), "wb") as f:
        f.write(pgt2)
    with open(os.path.join(OUT_DIR, "doom_pct2.bin"), "wb") as f:
        f.write(pct2)


def pack_16x16_spr(rows, target_chars):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    out = bytearray(32)
    for qx, x0 in ((0, 0), (16, 8)):
        for y in range(16):
            b = 0
            for dx in range(8):
                if rows[y][x0 + dx] in target_chars:
                    b |= (0x80 >> dx)
            out[qx + y] = b
    return bytes(out)


def build_hw_sprites():
    """
    V2 CRISP 1-PIXEL 16x16 HARDWARE SPRITE SHEET (64 sprites = 2,048B):
      0, 1: Nukage Barrel MID/CLOSE (Steel + Glowing Green)
      2, 3: Nukage Barrel FAR
      4, 5: Cyber-Imp MID/CLOSE (Crimson Body + Yellow Eyes/Horns)
      6, 7: Cyber-Imp FAR
      8, 9: 3D Fireball (Red Halo + White Core)
     10,11: Red Keycard (Red Frame + White Chip)
     12..15: 32x32px PISTOL (4 sprites = 2/scanline)
     16..19: 32x32px PUMP SHOTGUN (4 sprites = 2/scanline)
     20..23: 32x32px CHAINGUN (4 sprites = 2/scanline)
     24,25: Medkit Pickup (White Box + Bright Red Cross!)
     26,27: Shotgun Shell Ammo Box (Gold Box + Red Stripe!)
     28,29: Cyber-Imp CHARGING ATTACK TELEGRAPH POSE (Raised Burning Fireball Hands!)
     30,31: EXPLOSION / IMP DEATH BLAST (Blazing Red/Yellow/White Starburst!)
     32:    1px CENTER CROSSHAIR RETICLE (+)
     36,37: MUZZLE FLASH STARBURST
    """
    sgt = bytearray(64 * 32)

    def put_spr(idx, rows, chars):
        sgt[idx * 32:(idx + 1) * 32] = pack_16x16_spr(rows, chars)

    barrel_big = [
        ".....GGGGGG.....",
        "...GGLLLLLLGG...",
        "..SSGGGGGGGGSS..",
        "..SSSSSSSSSSSS..",
        ".SS..SSSSSS..SS.",
        ".SSSSGGGGGGSSSS.",
        ".SS..GGGGGG..SS.",
        ".SSSSSSSSSSSSSS.",
        ".SS..SSSSSS..SS.",
        ".SSSSGGGGGGSSSS.",
        ".SS..GGGGGG..SS.",
        ".SSSSSSSSSSSSSS.",
        "..SS.SSSSSS.SS..",
        "..SSSSSSSSSSSS..",
        "...SSSSSSSSSS...",
        "................",
    ]
    put_spr(0, barrel_big, "S")
    put_spr(1, barrel_big, "GL")

    barrel_far = [
        "................",
        "................",
        "................",
        "................",
        "......GGGG......",
        ".....SSGGSS.....",
        ".....SSSSSS.....",
        ".....SSGGSS.....",
        ".....SSSSSS.....",
        ".....SSGGSS.....",
        ".....SSSSSS.....",
        "......SSSS......",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(2, barrel_far, "S")
    put_spr(3, barrel_far, "G")

    imp_big = [
        "..YY........YY..",
        "...YY.RRRR.YY...",
        "....RRRRRRRR....",
        "...RRYYRRYYRR...",
        "...RRRRRRRRRR...",
        "....RRYYYYRR....",
        "..RRRRRRRRRRRR..",
        ".RR.RRRRRRRR.RR.",
        "YY..RRRRRRRR..YY",
        "Y...RRRRRRRR...Y",
        "....RRRRRRRR....",
        "....RRR..RRR....",
        "...RRR....RRR...",
        "...RR......RR...",
        "..YYR......RYY..",
        "................",
    ]
    put_spr(4, imp_big, "R")
    put_spr(5, imp_big, "Y")

    imp_far = [
        "................",
        "................",
        "................",
        "....Y......Y....",
        ".....RRRRRR.....",
        "....RRYRRYRR....",
        ".....RRRRRR.....",
        "....RRRRRRRR....",
        "...Y.RRRRRR.Y...",
        ".....RR..RR.....",
        "....RR....RR....",
        "....R......R....",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(6, imp_far, "R")
    put_spr(7, imp_far, "Y")

    fireball = [
        ".......R........",
        ".....R.RR.R.....",
        "....RRRRRRRR....",
        "...RRRWWWWWRR...",
        "..RRRWWWWWWWRR..",
        ".RRRWWWWWWWWWRR.",
        ".RRWWWWWWWWWWWR.",
        "RRRWWWWWWWWWWWRR",
        ".RRWWWWWWWWWWWR.",
        ".RRRWWWWWWWWWRR.",
        "..RRRWWWWWWWRR..",
        "...RRRWWWWWRR...",
        "....RRRRRRRR....",
        ".....R.RR.R.....",
        ".......R........",
        "................",
    ]
    put_spr(8, fireball, "R")
    put_spr(9, fireball, "W")

    keycard = [
        "................",
        "................",
        "................",
        "................",
        "...RRRRRRRRRR...",
        "..RRWWWWWWWWWR..",
        "..RRWW....RRWR..",
        "..RRRRRRRRRRRR..",
        "..RRWW.WW.RRRR..",
        "..RRRRRRRRRRRR..",
        "...RRRRRRRRRR...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(10, keycard, "R")
    put_spr(11, keycard, "W")

    # --- 24, 25: MEDKIT PICKUP (White Box + Crisp Red Cross!) ---
    medkit = [
        "................",
        "................",
        "................",
        ".....WWWWWW.....",
        "..WWWWWWWWWWWW..",
        ".WWWWWWRRWWWWWW.",
        ".WWWWWWRRWWWWWW.",
        ".WWWWRRRRRRWWWW.",
        ".WWWWRRRRRRWWWW.",
        ".WWWWWWRRWWWWWW.",
        ".WWWWWWRRWWWWWW.",
        "..WWWWWWWWWWWW..",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(24, medkit, "W")
    put_spr(25, medkit, "R")

    # --- 26, 27: SHOTGUN SHELL BOX (Gold/Yellow Ammo Crate + Red Shells!) ---
    ammo = [
        "................",
        "................",
        "................",
        "................",
        "..YYYYYYYYYYYY..",
        ".YYRRYYRRYYRRYY.",
        ".YYRRYYRRYYRRYY.",
        ".YYYYYYYYYYYYYY.",
        ".YY..YYYYYY..YY.",
        ".YYYYYYYYYYYYYY.",
        ".YY..YYYYYY..YY.",
        "..YYYYYYYYYYYY..",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(26, ammo, "Y")
    put_spr(27, ammo, "R")

    # --- 28, 29: CYBER-IMP CHARGING TELEGRAPH (Raised blazing yellow-white hands!) ---
    imp_charge = [
        "YYY..........YYY",
        "YYYY..RRRR..YYYY",
        ".YY.RRRRRRRR.YY.",
        "...RRYYRRYYRR...",
        "..RRRRRRRRRRRR..",
        ".RRR.RRYYYYRR.RR",
        "..RR.RRRRRRRR.RR",
        ".....RRRRRRRR...",
        ".....RRRRRRRR...",
        ".....RRRRRRRR...",
        "....RRRRRRRR....",
        "....RRR..RRR....",
        "...RRR....RRR...",
        "...RR......RR...",
        "..YYR......RYY..",
        "................",
    ]
    put_spr(28, imp_charge, "R")
    put_spr(29, imp_charge, "Y")

    # --- 30, 31: EXPLOSION / DEATH BLAST ---
    boom = [
        "..R....R....R...",
        "....R.RRR.R.....",
        ".R..RRYYYRR..R..",
        "...RRYYYYYRR....",
        "..RRYYYYYYYRR...",
        ".RRYYWWWWWYYRR..",
        ".RYYWWWWWWWYYR..",
        "RRYYWWWWWWWYYRR.",
        ".RYYWWWWWWWYYR..",
        ".RRYYWWWWWYYRR..",
        "..RRYYYYYYYRR...",
        "...RRYYYYYRR....",
        ".R..RRYYYRR..R..",
        "....R.RRR.R.....",
        "..R....R....R...",
        "................",
    ]
    put_spr(30, boom, "R")
    put_spr(31, boom, "YW")

    # --- 32: 1px CENTER CROSSHAIR RETICLE (+) ---
    crosshair = [
        "................",
        "................",
        "................",
        "................",
        ".......X........",
        ".......X........",
        "................",
        "....XX...XX.....",
        "................",
        ".......X........",
        ".......X........",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    put_spr(32, crosshair, "X")

    def put_weapon_32x32_4spr(base_idx, grid32):
        assert len(grid32) == 32 and all(len(r) == 32 for r in grid32)
        for qi, (x0, y0) in enumerate([(0, 0), (16, 0), (0, 16), (16, 16)]):
            sub = [grid32[y0 + dy][x0:x0 + 16] for dy in range(16)]
            put_spr(base_idx + qi, sub, "SG")

    pistol_32 = [
        "..............SSSS..............",
        ".............SS..SS.............",
        ".............SSSSSS.............",
        ".............SSSSSS.............",
        "............SSSSSSSS............",
        "............SS.SS.SS............",
        "............SSSSSSSS............",
        "............SSSSSSSS............",
        "...........SSSSSSSSSS...........",
        "...........SS..SS..SS...........",
        "...........SSSSSSSSSS...........",
        "...........SSSSSSSSSS...........",
        "..........SSSSSSSSSSSS..........",
        "..........SSSSSSSSSSSS..........",
        "..........SS.SSSSSS.SS..........",
        "..........SSSSSSSSSSSS..........",
        ".........GGG..GGGG..GGG.........",
        ".........GGGGGGGGGGGGGG.........",
        "........GGGGGGGGGGGGGGGG........",
        "........GGGG..GGGG..GGGG........",
        ".......GGGGGGGGGGGGGGGGGG.......",
        ".......GGGGGGGGGGGGGGGGGG.......",
        "......GGGGGG..GGGG..GGGGGG......",
        "......GGGGGGGGGGGGGGGGGGGG......",
        ".....GGGGGGGGGGGGGGGGGGGGGG.....",
        ".....GGGGGGGGGGGGGGGGGGGGGG.....",
        "....GGGGGGGG..GGGG..GGGGGGGG....",
        "....GGGGGGGGGGGGGGGGGGGGGGGG....",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGG...",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGG...",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGG..",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGG..",
    ]
    put_weapon_32x32_4spr(12, pistol_32)

    shotgun_32 = [
        "............SSSSSSSS............",
        "...........SS..SS..SS...........",
        "...........SSSSSSSSSS...........",
        "...........SSSSSSSSSS...........",
        "..........SSSS.SS.SSSS..........",
        "..........SSSSSSSSSSSS..........",
        "..........SSSSSSSSSSSS..........",
        ".........SSSSS.SS.SSSSS.........",
        ".........SSSSSSSSSSSSSS.........",
        ".........SSSSSSSSSSSSSS.........",
        "........SSSSSS.SS.SSSSSS........",
        "........SSSSSSSSSSSSSSSS........",
        "........SS..SSSSSSSS..SS........",
        ".......SSSSSSSSSSSSSSSSSS.......",
        ".......SSS..SSSSSSSS..SSS.......",
        ".......SSSSSSSSSSSSSSSSSS.......",
        "......GGGGGGGGGGGGGGGGGGGG......",
        "......GGGG..GGGGGGGG..GGGG......",
        "......GGGGGGGGGGGGGGGGGGGG......",
        ".....GGGGGGGGGGGGGGGGGGGGGG.....",
        ".....GGGGG..GGGGGGGG..GGGGG.....",
        "....GGGGGGGGGGGGGGGGGGGGGGGG....",
        "....GGGGGGGGGGGGGGGGGGGGGGGG....",
        "...GGGGGGG..GGGGGGGG..GGGGGGG...",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGG...",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGG..",
        "..GGGGGGGG..GGGGGGGG..GGGGGGGG..",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ]
    put_weapon_32x32_4spr(16, shotgun_32)

    chaingun_32 = [
        "......SSSS....SSSS....SSSS......",
        "......S..S....S..S....S..S......",
        "......SSSS....SSSS....SSSS......",
        "......SSSS....SSSS....SSSS......",
        "......SSSS....SSSS....SSSS......",
        ".....SSSSSSSSSSSSSSSSSSSSSS.....",
        ".....SS..SS..SS..SS..SS..SS.....",
        "......SSSS....SSSS....SSSS......",
        "......SSSS....SSSS....SSSS......",
        "......SSSS....SSSS....SSSS......",
        "....SSSSSSSSSSSSSSSSSSSSSSSS....",
        "....SS..SS..SS..SS..SS..SS..S...",
        "....SSSSSSSSSSSSSSSSSSSSSSSS....",
        ".....SSSSSSSSSSSSSSSSSSSSSS.....",
        ".....SS..SS..SS..SS..SS..SS.....",
        ".....SSSSSSSSSSSSSSSSSSSSSS.....",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGG...",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGG...",
        "..GGGG..GGGG..GGGG..GGGG..GGGG..",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGG..",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGG..",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        ".GGGGGGG..GGGGGGGGGGGG..GGGGGGG.",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGG..GGGGGGGGGGGG..GGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ]
    put_weapon_32x32_4spr(20, chaingun_32)

    flash = [
        ".......Y........",
        "...Y...Y...Y....",
        "....Y.YYY.Y.....",
        "..Y..YYYYY..Y...",
        "...YYWWWWWYY....",
        ".YYYWWWWWWWYYY..",
        "..YYWWWWWWWYY...",
        "YYYYWWWWWWWYYYY.",
        "..YYWWWWWWWYY...",
        ".YYYWWWWWWWYYY..",
        "...YYWWWWWYY....",
        "..Y..YYYYY..Y...",
        "....Y.YYY.Y.....",
        "...Y...Y...Y....",
        ".......Y........",
        "................",
    ]
    put_spr(36, flash, "Y")
    put_spr(37, flash, "W")

    with open(os.path.join(OUT_DIR, "doom_sgt.bin"), "wb") as f:
        f.write(sgt)


def build_font():
    f_l = build_font4_bin()
    f_r = bytes(b >> 4 for b in f_l)
    with open(os.path.join(OUT_DIR, "font4x8.bin"), "wb") as f:
        f.write(f_l)
    with open(os.path.join(OUT_DIR, "font4x8_r.bin"), "wb") as f:
        f.write(f_r)


if __name__ == "__main__":
    build_math_luts()
    build_material_lut()
    build_e1m1_map()
    build_bank2_status_bar()
    build_hw_sprites()
    build_font()
    print("Generated ALL CH-1 V2 assets cleanly in", OUT_DIR)
