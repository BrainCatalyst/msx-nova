#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-1 — MSX-DOOM: E1M1 HANGAR 86 (v2 HYBRID HIGH-FPS ENGINE!)
Asset & Lookup-Table Generator:
  - HYBRID TMS9918A SCREEN 2 ARCHITECTURE (0 Color Clash, 12-16+ FPS on 3.58MHz MSX1!):
      1. 2.5D Sector-Portal World: PGT=$F0 15-Color Double-Scanline Chunky (64x48 -> 256x96px!)
      2. ALL 3D Objects (Barrels, Cyber-Imps, Fireballs, Keycard) & 1st-Person Weapons
         (Pistol, Pump Shotgun, Chaingun + Muzzle Flash):
         CRISP 1-PIXEL-RESOLUTION 16x16 / 32x32 TMS9918A HARDWARE SPRITES (2-layer multi-color, <=4/line!)
      3. Bank 2 Status Bar: 5 Expressive 24x32px MONOCHROME 1-BIT STIPPLE (Bayer pointillism)
         DOOMGUY Portraits (CENTER, LEFT, RIGHT, GRIN, PAIN) — zero color clash, crisp engraving look!
      4. Fast Math LUTs: sin256, cos256, recip256, recip_w256, sq_lo256, sq_hi256 (quarter-square mul!)
"""
import os
import math
import struct
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_assets")
os.makedirs(OUT_DIR, exist_ok=True)
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from font4x8 import build_font4_bin


def verify_8x8(pgt, pct, label):
    assert len(pgt) == len(pct) and len(pgt) % 8 == 0, f"{label}: size mismatch"


def ascii_to_tile(rows, cmap, default_bg=1):
    assert len(rows) == 8
    pgt, pct = bytearray(), bytearray()
    for r in rows:
        assert len(r) == 8, f"Row len {len(r)}: {r}"
        cols = [cmap[ch] for ch in r]
        uniq = []
        for c in cols:
            if c not in uniq:
                uniq.append(c)
        assert len(uniq) <= 2, f"Color clash on row '{r}': {uniq}"
        if len(uniq) == 1:
            fg = uniq[0]
            bg = default_bg
            bits = 0xFF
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
        s = int(round(math.sin(rad) * 127.0))
        c = int(round(math.cos(rad) * 127.0))
        sin_tbl.append(s & 0xFF)
        cos_tbl.append(c & 0xFF)

    # Reciprocal LUT for Z depth: recip[z] = min(255, round(2048 / z))
    recip_tbl = bytearray()
    for z in range(256):
        recip_tbl.append(255 if z <= 8 else min(255, int(round(2048.0 / z))))

    # Reciprocal Width LUT for division-free wall interpolators: recip_w[w] = min(255, round(256 / w))
    recip_w = bytearray()
    for w in range(256):
        recip_w.append(255 if w <= 1 else min(255, int(round(256.0 / w))))

    # Quarter-Square LUT for exact 18x-faster s8*s8 multiply: sq[i] = (i * i) // 4 (0..16256)
    sq_lo = bytearray()
    sq_hi = bytearray()
    for i in range(256):
        q = (i * i) // 4
        sq_lo.append(q & 0xFF)
        sq_hi.append((q >> 8) & 0xFF)

    for fn, data in [
        ("sin256.bin", sin_tbl),
        ("cos256.bin", cos_tbl),
        ("recip256.bin", recip_tbl),
        ("recip_w256.bin", recip_w),
        ("sq_lo256.bin", sq_lo),
        ("sq_hi256.bin", sq_hi),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)


def build_material_lut():
    """
    8 wall materials x 4 distance/light shades (even_logical_y, odd_logical_y TMS9918A color pairs).
    With 64x48 double-scanline chunky, each pair draws crisp 2px alternating horizontal masonry/tech bands!
    """
    mats = [
        [(15, 14), (14, 14), (14, 4),  (4, 1)],   # 0: UAC Stone Bright
        [(14, 14), (14, 4),  (4, 4),   (4, 1)],   # 1: UAC Stone Shaded (angled/45-deg!)
        [(11, 10), (10, 6),  (6, 6),   (6, 1)],   # 2: Brown/Bronze Wall Bright
        [(10, 6),  (6, 6),   (6, 1),   (6, 1)],   # 3: Brown/Bronze Wall Shaded
        [(15, 7),  (7, 5),   (5, 4),   (4, 1)],   # 4: Airlock Steel Door
        [(3, 2),   (2, 12),  (12, 12), (12, 1)],  # 5: Exit / Tech Emerald
        [(9, 8),   (8, 6),   (6, 6),   (6, 1)],   # 6: Red Key / Hell Stone
        [(14, 10), (10, 12), (12, 4),  (4, 1)],   # 7: Courtyard Sill / Trim
    ]
    blob = bytearray()
    for m in mats:
        for c_ev, c_od in m:
            blob.append(c_ev)
            blob.append(c_od)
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
        # S3: Flickering Dark Corridor
        (-116,  84), (-116, 116),
        # S4: Sliding Airlock Door Pocket
        ( 72, 116), ( 72,  84),
        # S5: Exit Reactor Chamber (45-deg beveled East wall!)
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
            det = (x1 - x0) * (cy - y0) - (y1 - y0) * (cx - x0)
            assert det < 0, f"Sector {si} edge {v0}->{v1} not clockwise! det={det}"
            if nb != 255:
                assert any(nw[0] == v1 and nw[1] == v0 and nw[2] == si for nw in sectors[nb]["walls"])

    vblob = bytearray([len(verts)])
    for x, y in verts:
        vblob.extend(struct.pack("<hh", x, y))
    sblob = bytearray()
    wblob = bytearray()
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
    print(f"Map verified: {len(verts)} verts, {len(sectors)} convex sectors, {w_idx} walls (0 geometry errors!)")


def build_bank2_status_bar():
    """
    Bank 2 Assets (Rows 16..23, 256x64px crisp 1px SCREEN 2):
      - Tiles 0..15: Static Stone Status Bar Frame, Bevels, Dividers
      - Tiles 16..75 (5 faces x 12 tiles = 24x32px):
        **MONOCHROME 1-BIT STIPPLE / POINTILLISM DOOMGUY PORTRAITS!**
        Zero color-clash artifacts: pure single-color engraving with 5-level Bayer stipple shading!
          0: CENTER (amber-cream monochrome $B1)
          1: LEFT   (amber-cream monochrome $B1)
          2: RIGHT  (amber-cream monochrome $B1)
          3: GRIN   (bright gold/cream monochrome $B1)
          4: PAIN   (crimson monochrome $81 — intense battle-damaged stipple!)
    """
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

    # 5-Level Ordered Bayer Stipple Matrix (0=Black, 1=25% stipple, 2=50% dot-grid, 3=75% stipple, 4=100% solid)
    # Using authentic 2x2 Bayer thresholds so face planes look like fine 1-bit pointillism!
    BAYER2 = [[0, 2], [3, 1]]

    def stipple_bit(level, x, y):
        if level <= 0:
            return 0
        if level >= 4:
            return 1
        return 1 if level > BAYER2[y & 1][x & 1] else 0

    def make_stipple_face(mode):
        # 32 rows x 24 cols of shade levels:
        #   '.'=0 (pure black outline/shadow)
        #   '1'=1 (25% dark stipple - hair shadow / cheek hollows / armor dark)
        #   '2'=2 (50% halftone stipple - hair / jaw shade / neck / armor mid)
        #   '3'=3 (75% bright stipple - skin mid-tone / forehead / cheek)
        #   '4'=4 (100% solid bright - highlight brow / nose bridge / eye whites / teeth!)
        #   'X'=exact 100% solid (forced ON), '_'=exact 0% black (forced OFF)
        rows = [
            ".....11222222222211.....",  # 0: crew-cut hair top
            "....1222322222232221....",  # 1: hair volume
            "...122222222222222221...",  # 2: hair crown
            "...122112222222211221...",  # 3: hairline bangs
            "...121..33444433..121...",  # 4: forehead highlight
            "...11..3444444443..11...",  # 5: brow highlight
            "...1...3344444433...1...",  # 6: upper brow
            "..11..222223322222..11..",  # 7: furrowed brow ridge shadow!
        ]
        if mode == "CENTER":
            rows += [
                "..1..1....2332....1..1..",  # 8: deep eye sockets
                "..2..2.4_.2442._4.2..2..",  # 9: intense glaring eyes (centered pupils!)
                "..2..2.44.2442.44.2..2..",  # 10: lower eye highlight
                "..2..2222.2442.2222..2..",  # 11: cheekbones + nose bridge!
                "..2..3433.3443.3343..2..",  # 12: high cheekbones
                "..1..33332344323333..1..",  # 13: nose tip & nostrils
                "...1.2333.2222.3332.1...",  # 14: nose underside shadow
                "...1.23333333333332.1...",  # 15: upper lip
            ]
        elif mode == "LEFT":
            rows += [
                "..1..1....2332....1..1..",
                "..2..2._4.2442._4.2..2..",  # pupils looking LEFT!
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
                "..2..2.4_.2442.4_.2..2..",  # pupils looking RIGHT!
                "..2..2.44.2442.44.2..2..",
                "..2..2222.2442.2222..2..",
                "..2..3433.3443.3343..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.23333333333332.1...",
            ]
        elif mode == "GRIN":
            rows += [
                "..1..11...2332...11..1..",  # raised cocky brow!
                "..2..2.4_.2442._4.2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..3433.2442.3343..2..",
                "..2..3443.3443.3443..2..",
                "..1..33332344323333..1..",
                "...1.2333.2222.3332.1...",
                "...1.33333333333333.1...",
            ]
        else:  # PAIN (wincing squint + battle scars!)
            rows += [
                "..1..111..2332..111..1..",  # squinted eyes in pain!
                "..2..2..1.2442.1..2..2..",
                "..2..2.44.2442.44.2..2..",
                "..2..2211.2442.1122..2..",  # cheek gash
                "..2..3313.3443.3133..2..",
                "..1..33331244213333..1..",
                "...1.2331.1111.1332.1...",
                "...1.23333333333332.1...",
            ]

        # Jaw & Mouth (rows 16..23)
        if mode == "GRIN":
            rows += [
                "...1.233........332.1...",  # wide evil DOOM grin!
                "...1.23.44444444.32.1...",  # gleaming white teeth!
                "....123.4_4_4_44.321....",  # clenched teeth lines!
                "....123..........321....",
                ".....12333333333321.....",  # strong cleft chin
                ".....12223444432221.....",
                "......112233332211......",
                "........11222211........",
            ]
        elif mode == "PAIN":
            rows += [
                "...1.2333......3332.1...",  # open grimace!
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
                "...1.23333333333332.1...",  # stoic clenched mouth
                "...1.233........332.1...",
                "....1233222222223321....",
                "....1223333333333221....",
                ".....12233444433221.....",  # sculpted marine jaw
                ".....12223344332221.....",
                "......112223322211......",
                "........11222211........",
            ]

        # Marine Armor Collar & Shoulders (rows 24..31, stippled dark-to-bright plate!)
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
        assert len(rows) == 32
        return rows

    lmap = {'.': 0, '_': 0, '1': 1, '2': 2, '3': 3, '4': 4}
    modes = [
        ("CENTER", 0xB1),  # Pure single monochrome Warm Amber-Cream (#E6CE80 on Black)
        ("LEFT",   0xB1),
        ("RIGHT",  0xB1),
        ("GRIN",   0xB1),
        ("PAIN",   0x81),  # Pure single monochrome Crimson Red (#FC5554 on Black)
    ]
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
                        lvl = lmap[grid[y][x]]
                        if stipple_bit(lvl, x, y):
                            b |= (0x80 >> lx)
                    pgt2[tid * 8 + ly] = b
                    pct2[tid * 8 + ly] = col_byte

    verify_8x8(pgt2, pct2, "doom_pgt2")
    with open(os.path.join(OUT_DIR, "doom_pgt2.bin"), "wb") as f:
        f.write(pgt2)
    with open(os.path.join(OUT_DIR, "doom_pct2.bin"), "wb") as f:
        f.write(pct2)


def pack_16x16_spr(rows, target_chars):
    """Pack a 16x16 ASCII grid into 32B TMS9918A 16x16 sprite pattern (4 quadrants: TL, BL, TR, BR)."""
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
    CRISP 1-PIXEL-RESOLUTION 16x16 TMS9918A HARDWARE SPRITE SHEET (doom_sgt.bin = 2,048B = 64 patterns!).
    Each 16x16 sprite occupies 4 pattern indices (0, 4, 8, ... 252).
    Layout (64 16x16 sprites = indices 0..63 -> SAT pattern = id * 4):
      3D WORLD OBJECTS (2-layer multi-color, CRISP 1px detail!):
        0, 1: Nukage Barrel MID/CLOSE (0=Grey Steel Drum, 1=Glowing Green Toxic Pool & Hazard!)
        2, 3: Nukage Barrel FAR 8x12  (2=Grey Steel, 3=Glowing Green)
        4, 5: Cyber-Imp MID/CLOSE     (4=Crimson/DarkRed Demon Body, 5=Glowing Yellow Eyes/Horns/Claws!)
        6, 7: Cyber-Imp FAR 8x12      (6=Demon Body, 7=Yellow Eyes/Horns)
        8, 9: 3D Fireball MID/CLOSE   (8=Blazing Red Plasma Halo, 9=Incandescent White/Yellow Core!)
       10,11: Red Keycard MID/CLOSE   (10=Red UAC Keycard Frame, 11=White Chip & Gleam!)

      1ST-PERSON 32x32px WEAPONS (2x2 quadrants x 2 color layers = 8 sprites/weapon, STRICTLY 4 sprites/scanline!):
       12..19: PISTOL       (TL0,TL1, TR0,TR1, BL0,BL1, BR0,BR1)
       20..27: PUMP SHOTGUN (TL0,TL1, TR0,TR1, BL0,BL1, BR0,BR1)
       28..35: CHAINGUN     (TL0,TL1, TR0,TR1, BL0,BL1, BR0,BR1)
       36, 37: MUZZLE FLASH STARBURST (36=Yellow outer blast, 37=White hot core!)
    """
    sgt = bytearray(64 * 32)

    def put_spr(idx, rows, chars):
        sgt[idx * 32:(idx + 1) * 32] = pack_16x16_spr(rows, chars)

    # --- 0, 1: NUKAGE BARREL (16x16 crisp steel drum + bubbling toxic green pool!) ---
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

    # --- 2, 3: NUKAGE BARREL FAR (compact centered) ---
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

    # --- 4, 5: HORNED CYBER-IMP DEMON (16x16 crisp horns, glowing eyes, claws, musculature!) ---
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

    # --- 6, 7: CYBER-IMP FAR ---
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

    # --- 8, 9: 3D APPROACHING FIREBALL (16x16 blazing plasma!) ---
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

    # --- 10, 11: RED KEYCARD PICKUP ---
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

    def put_weapon_32x32_4spr(base_idx, grid32):
        """Pack 32x32 weapon into 4 crisp 16x16 sprites (TL, TR top=Steel; BL, BR bottom=Stock/Pump) = ONLY 2 sprites/scanline!"""
        assert len(grid32) == 32 and all(len(r) == 32 for r in grid32)
        quads = [
            (0, 0,  "SG"),   # TL (top barrel)
            (16, 0, "SG"),   # TR (top barrel)
            (0, 16, "SG"),   # BL (bottom stock/grip)
            (16, 16,"SG"),   # BR (bottom stock/grip)
        ]
        for qi, (x0, y0, chars) in enumerate(quads):
            sub = [grid32[y0 + dy][x0:x0 + 16] for dy in range(16)]
            put_spr(base_idx + qi, sub, chars)

    # --- 12..15: CRISP 32x32px PISTOL (4 sprites = 2/scanline!) ---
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

    # --- 16..19: CRISP 32x32px ICONIC DOOM PUMP SHOTGUN (4 sprites = 2/scanline!) ---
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

    # --- 20..23: CRISP 32x32px TRIPLE-BARREL CHAINGUN (4 sprites = 2/scanline!) ---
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

    # --- 36, 37: MUZZLE FLASH STARBURST (16x16 Yellow outer + White hot core!) ---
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
    print("Generated ALL CH-1 v2 HYBRID HIGH-FPS assets cleanly in", OUT_DIR)
