#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-2 V3 — MSX2-DOOM: SCREEN 4 DEPTH EDITION (V9938 GRAPHIC 3 + SPRITE MODE 2!)
Major 3D Depth Perception Upgrades over V2:
  1) 4-Stage DOOM Light-Diminishing Wall Materials (Close Bright -> Mid -> Far Dim -> Deep Void Fog)
     for STARGR, STARTAN, RED-KEY, BIGDOOR, & glowing EXIT beacon (11 materials x 2 texture phases)!
  2) 4-Phase Perspective-Scrolling Ceiling Ribs & Floor Panels (Blue Carpet & Bubbling Nukage)
     driven by player movement for unmistakable 3D optic-flow depth perception!
  3) 1px Floor/Ceiling Contact Ambient Occlusion Shadow Edges on all 4px upper/lower wall caps!
  4) Dynamic Active Weapon SPG Slot (saves 16 SPG patterns!) unlocking TRUE 32x32 CLOSE-RANGE
     2-Layer Multi-Color LOD Sprites (Towering Cyber-Imp, Charging Imp, Heavy Barrel, Massive Explosion!)
     PLUS 16-byte Distance-Fog SCT Dimming LUT for Far 16x16 sprites!
-> build/doom_msx2_sc4_v3_assets/
"""
import os
import math
import shutil

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_msx2_sc4_v3_assets")
V3_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

# Exact 1993 DOOM E1M1 16-Color MSX2 V9938 9-Bit RGB Palette (R, G, B in 0..7):
DOOM_PAL_RGB7 = [
    (0, 0, 0),  # 0: Transparent / Pure Black (Deep Horizon Fog)
    (1, 1, 2),  # 1: Deep Void Shadow / Dark Gunmetal
    (2, 2, 3),  # 2: Dark UAC Steel (STARGR Far Dim)
    (4, 4, 5),  # 3: Mid UAC Steel (STARGR Mid & STBAR)
    (6, 6, 7),  # 4: Bright Brushed Steel (STARGR Close Bright)
    (3, 2, 1),  # 5: Dark Rust Brown (STARTAN Far Dim / Imp Fur)
    (5, 4, 2),  # 6: Authentic DOOM STARTAN Tan (Mid)
    (7, 6, 4),  # 7: Warm Sunlit Tan Highlight (STARTAN Close Bright / DOOMGUY Skin)
    (4, 1, 1),  # 8: Deep Hell Crimson (RED-KEY Far / Blood)
    (7, 2, 1),  # 9: Bright Hell Red (RED-KEY Close, Imp Eyes, Red Key, Medkit Cross)
    (7, 5, 1),  # 10: Blazing Amber / Orange (Fireball, Muzzle Flash, HUD Digits)
    (1, 4, 1),  # 11: Dark Toxic Green (NUKAGE1 Mid / Exit Frame)
    (2, 7, 2),  # 12: Glowing Acid Nukage Green (NUKAGE1 Near / Exit Core / Barrel Slime)
    (1, 2, 4),  # 13: Deep DOOM FLAT14 Indigo-Blue Carpet (Mid Floor / Distant Sky)
    (2, 4, 6),  # 14: Mid Phobos Sky Blue / Near Blue Carpet
    (5, 7, 7),  # 15: Bright Phobos Horizon Cyan-White / Muzzle Core / Medkit White
]

# 16-Byte Distance Fog Palette Dimming LUT (maps close bright sprite colors -> far dimmed shadow colors!)
DARK_PAL_LUT = bytes([
    0,  # 0 -> 0 (Transparent)
    1,  # 1 -> 1 (Void)
    1,  # 2 -> 1 (Dark Steel -> Void)
    2,  # 3 -> 2 (Mid Steel -> Dark Steel)
    3,  # 4 -> 3 (Bright Steel -> Mid Steel)
    1,  # 5 -> 1 (Rust Brown -> Deep Shadow)
    5,  # 6 -> 5 (Tan -> Rust Brown)
    6,  # 7 -> 6 (Warm Tan -> Tan)
    5,  # 8 -> 5 (Deep Crimson -> Rust Shadow)
    8,  # 9 -> 8 (Bright Red -> Deep Crimson)
    9,  # 10 -> 9 (Blazing Amber -> Hell Red)
    1,  # 11 -> 1 (Dark Green -> Shadow)
    11, # 12 -> 11 (Acid Green -> Dark Green)
    1,  # 13 -> 1 (Indigo -> Shadow)
    13, # 14 -> 13 (Sky Blue -> Indigo)
    4,  # 15 -> 4 (Bright White -> Brushed Steel)
])


def solid_tile(c):
    return [0xFF] * 8, [((c & 15) << 4) | (c & 15)] * 8


def rows_to_tile(row_specs):
    pgt = [r[0] & 0xFF for r in row_specs]
    ct = [((r[1] & 15) << 4) | (r[2] & 15) for r in row_specs]
    return pgt, ct


def pixels_8x8_to_tile(grid_8x8):
    pgt, ct = [], []
    for y in range(8):
        row = grid_8x8[y]
        cols = []
        for c in row:
            if c not in cols:
                cols.append(c)
        if len(cols) == 1:
            fg = bg = cols[0]
            pat = 0xFF
        else:
            counts = sorted(((row.count(c), c) for c in cols), reverse=True)
            bg = counts[0][1]
            fg = counts[1][1]
            pat = 0
            for x in range(8):
                if row[x] != bg:
                    pat |= (0x80 >> x)
        pgt.append(pat)
        ct.append(((fg & 15) << 4) | (bg & 15))
    return pgt, ct


def build_palette_and_luts():
    pal = bytearray()
    for r, g, b in DOOM_PAL_RGB7:
        pal.append(((r & 7) << 4) | (b & 7))
        pal.append(g & 7)

    sin_tbl = bytearray()
    cos_tbl = bytearray()
    for a in range(256):
        rad = a * 2.0 * math.pi / 256.0
        sin_tbl.append(int(round(math.sin(rad) * 127.0)) & 0xFF)
        cos_tbl.append(int(round(math.cos(rad) * 127.0)) & 0xFF)

    dd_8 = bytearray()
    for r in range(128):
        dd_8.append(255 if r == 0 else min(255, int(round(2048.0 / r))))

    half_h = bytearray()
    for d in range(256):
        if d <= 16:
            h = 14
        else:
            h = max(1, min(14, int(round(224.0 / d))))
        half_h.append(h)

    col_ang = bytearray()
    cos_fix = bytearray()
    for c in range(32):
        off = int(round((c - 15.5) * (48.0 / 32.0)))
        col_ang.append(off & 0xFF)
        rad = off * 2.0 * math.pi / 256.0
        cos_fix.append(min(255, int(round(math.cos(rad) * 256.0))))

    sq_lo = bytearray()
    sq_hi = bytearray()
    for i in range(512):
        q = (i * i) // 4
        sq_lo.append(q & 0xFF)
        sq_hi.append((q >> 8) & 0xFF)

    spr_recip = bytearray()
    for d in range(256):
        spr_recip.append(255 if d <= 4 else min(255, int(round(1024.0 / d))))

    for fn, data in [
        ("palette32.bin", pal),
        ("dark_lut16.bin", DARK_PAL_LUT),
        ("sin256.bin", sin_tbl),
        ("cos256.bin", cos_tbl),
        ("dd_8bit128.bin", dd_8),
        ("half_h256.bin", half_h),
        ("col_ang32.bin", col_ang),
        ("cos_fix32.bin", cos_fix),
        ("sq_lo512.bin", sq_lo),
        ("sq_hi512.bin", sq_hi),
        ("spr_recip256.bin", spr_recip),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)


def make_wall_tile(mat, phase, kind, bg_cap=0):
    """
    11 True DOOM Depth-Lit Wall Materials x 2 texture phases (0=Corner/Seam, 1=Panel Body):
      0: STARGR L0 Close Bright (4/3/2, Bright LED 12)
      1: STARGR L1 Mid / N-S    (3/2/1, Dark LED 11)
      2: STARGR L2 Far Dim      (2/1/0, Dim Silhouette LED 11/1)
      3: STARTAN L0 Close Bright(7/6/5)
      4: STARTAN L1 Mid / N-S   (6/5/1)
      5: STARTAN L2 Far Dim     (5/1/0, Deep Umber Shadow)
      6: BIGDOOR Hazard Airlock (Steel + Red/Amber Caution)
      7: EXIT Glowing Emerald   (Always Beacons Brightly!)
      8: RED-KEY L0 Close Bright(9/8/5 Hell Crimson Bricks)
      9: RED-KEY L1 Mid/Far Dim (8/5/1 Deep Blood Bricks)
     10: VOID FOG Silhouette    (1/0 Distant Fog > 4.5 cells!)
    All cap_top & cap_bot include a 1px dark ambient-occlusion contact shadow where wall meets ceiling/floor!
    """
    if mat in (0, 1, 2):  # STARGR 3-tier light ramp!
        ramps = [
            (4, 3, 2, 1, 12),  # L0 Close Bright
            (3, 2, 1, 1, 11),  # L1 Mid / Shaded
            (2, 1, 0, 0, 11),  # L2 Far Dim (fading into black!)
        ]
        c_hi, c_mid, c_dk, c_seam, c_led = ramps[mat]
        if mat == 2:
            # Subtle 50% shadow dither on far dim steel so it smoothly bridges L1 -> Void!
            if phase == 0:
                body = [(0xC0, 0, c_mid), (0xAA, c_hi, c_mid), (0xC0, 0, c_mid), (0x55, c_hi, c_mid),
                        (0xC0, 0, c_mid), (0xAA, c_hi, c_mid), (0xC0, 0, c_mid), (0xFF, 0, 0)]
                htop = [(0xC0, 0, c_mid), (0xFF, 0, 0), (0xAA, c_hi, c_mid), (0x00, 0, 0),
                        (0x18, c_led, 0), (0x18, c_led, 0), (0x00, 0, 0), (0x81, 0, c_mid)]
                hbot = [(0x81, 0, c_mid), (0x18, c_led, 0), (0x18, c_led, 0), (0x00, 0, 0),
                        (0xAA, c_hi, c_mid), (0xFF, 0, 0), (0xC0, 0, c_mid), (0x55, c_hi, c_mid)]
            else:
                body = [(0x55, c_hi, c_mid), (0xAA, c_hi, c_mid), (0x10, 0, c_mid), (0x55, c_hi, c_mid),
                        (0xAA, c_hi, c_mid), (0x10, 0, c_mid), (0x55, c_hi, c_mid), (0xFF, 0, 0)]
                htop = [(0x55, c_hi, c_mid), (0xFF, 0, 0), (0xAA, c_hi, c_mid), (0x00, 0, 0),
                        (0x24, c_led, 0), (0x24, c_led, 0), (0x00, 0, 0), (0x10, 0, c_mid)]
                hbot = [(0x10, 0, c_mid), (0x24, c_led, 0), (0x24, c_led, 0), (0x00, 0, 0),
                        (0xAA, c_hi, c_mid), (0xFF, 0, 0), (0x55, c_hi, c_mid), (0xAA, c_hi, c_mid)]
        elif phase == 0:
            body = [(0xC0, c_seam, c_mid), (0xC0, c_seam, c_hi), (0xC0, c_seam, c_mid), (0xC0, c_seam, c_mid),
                    (0xC0, c_seam, c_mid), (0xC0, c_seam, c_dk), (0xC0, c_seam, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0xC0, c_seam, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x00, c_dk, c_dk),
                    (0x3C, c_led, c_seam), (0x3C, c_led, c_seam), (0x00, c_dk, c_dk), (0x81, c_seam, c_dk)]
            hbot = [(0x81, c_seam, c_dk), (0x3C, c_led, c_seam), (0x3C, c_led, c_seam), (0x00, c_dk, c_dk),
                    (0xFF, c_hi, c_hi), (0xFF, c_seam, c_seam), (0xC0, c_seam, c_mid), (0xC0, c_seam, c_mid)]
        else:
            body = [(0x10, c_dk, c_mid), (0x10, c_dk, c_hi), (0x10, c_dk, c_mid), (0x10, c_dk, c_mid),
                    (0x10, c_dk, c_mid), (0x10, c_dk, c_mid), (0x54, c_hi, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0x10, c_dk, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x55, c_seam, c_dk),
                    (0x66, c_led, c_seam), (0x66, c_led, c_seam), (0x55, c_seam, c_dk), (0x00, c_dk, c_dk)]
            hbot = [(0x00, c_dk, c_dk), (0x66, c_led, c_seam), (0x66, c_led, c_seam), (0x55, c_seam, c_dk),
                    (0xFF, c_hi, c_hi), (0xFF, c_seam, c_seam), (0x10, c_dk, c_mid), (0x10, c_dk, c_mid)]
    elif mat in (3, 4, 5):  # STARTAN 3-tier light ramp!
        ramps = [
            (7, 6, 5, 1),  # L0 Close Bright Sunlit Tan
            (6, 5, 1, 1),  # L1 Mid Ochre/Rust
            (5, 1, 0, 0),  # L2 Far Dim Umber Shadow!
        ]
        c_hi, c_mid, c_dk, c_seam = ramps[mat - 3]
        if mat == 5:
            if phase == 0:
                body = [(0x80, 0, c_hi), (0xAA, c_hi, c_mid), (0x80, 0, c_mid), (0x55, c_hi, c_mid),
                        (0x80, 0, c_mid), (0xAA, c_hi, c_mid), (0x80, 0, c_mid), (0xFF, 0, 0)]
                htop = [(0x80, 0, c_mid), (0xFF, 0, 0), (0xAA, c_hi, c_mid), (0x80, 0, c_mid),
                        (0x7E, 0, c_mid), (0x55, c_hi, 0), (0x7E, 0, c_mid), (0x00, 0, 0)]
                hbot = [(0x7E, 0, c_mid), (0x55, c_hi, 0), (0x80, 0, c_mid), (0xAA, c_hi, c_mid),
                        (0xFF, 0, 0), (0x80, 0, c_mid), (0xAA, c_hi, c_mid), (0x80, 0, c_mid)]
            else:
                body = [(0x55, c_hi, c_mid), (0xAA, c_hi, c_mid), (0x24, 0, c_mid), (0x55, c_hi, c_mid),
                        (0xAA, c_hi, c_mid), (0x24, 0, c_mid), (0x55, c_hi, c_mid), (0xFF, 0, 0)]
                htop = [(0x55, c_hi, c_mid), (0xFF, 0, 0), (0xAA, c_hi, c_mid), (0x24, 0, c_mid),
                        (0xFF, 0, 0), (0x55, c_hi, 0), (0xFF, 0, 0), (0x00, 0, 0)]
                hbot = [(0xFF, 0, 0), (0x55, c_hi, 0), (0x24, 0, c_mid), (0xAA, c_hi, c_mid),
                        (0xFF, 0, 0), (0x55, c_hi, c_mid), (0xAA, c_hi, c_mid), (0x24, 0, c_mid)]
        elif phase == 0:
            body = [(0x80, c_seam, c_hi), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid),
                    (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_dk), (0xFF, c_seam, c_seam)]
            htop = [(0x80, c_seam, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x80, c_seam, c_mid),
                    (0x7E, c_seam, c_dk), (0x7E, c_dk, c_mid), (0x7E, c_seam, c_dk), (0x7E, c_dk, c_mid)]
            hbot = [(0x7E, c_seam, c_dk), (0x7E, c_dk, c_mid), (0x80, c_seam, c_mid), (0xFF, c_hi, c_hi),
                    (0xFF, c_seam, c_seam), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_dk)]
        else:
            body = [(0x24, c_dk, c_hi), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid),
                    (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0x24, c_dk, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x24, c_dk, c_mid),
                    (0xFF, c_seam, c_seam), (0x00, c_dk, c_dk), (0xFF, c_seam, c_seam), (0x00, c_dk, c_dk)]
            hbot = [(0xFF, c_seam, c_seam), (0x00, c_dk, c_dk), (0x24, c_dk, c_mid), (0xFF, c_hi, c_hi),
                    (0xFF, c_seam, c_seam), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid)]
    elif mat == 6:  # BIGDOOR Heavy Steel Airlock w/ Red/Amber Hazard Band!
        body = [(0x81, 1, 3), (0x42, 4, 3), (0x81, 1, 3), (0x81, 1, 2),
                (0x81, 1, 3), (0x42, 4, 3), (0x81, 1, 3), (0xFF, 1, 1)]
        if phase == 0:
            htop = [(0x81, 1, 3), (0xFF, 1, 1), (0xF0, 9, 10), (0xE1, 9, 10),
                    (0xC3, 9, 10), (0x87, 9, 10), (0x0F, 9, 10), (0x1E, 9, 10)]
            hbot = [(0x3C, 9, 10), (0x78, 9, 10), (0xF0, 9, 10), (0xE1, 9, 10),
                    (0xFF, 1, 1), (0x42, 4, 3), (0x81, 1, 3), (0x81, 1, 2)]
        else:
            htop = [(0x81, 1, 3), (0xFF, 1, 1), (0x0F, 9, 10), (0x1E, 9, 10),
                    (0x3C, 9, 10), (0x78, 9, 10), (0xF0, 9, 10), (0xE1, 9, 10)]
            hbot = [(0xC3, 9, 10), (0x87, 9, 10), (0x0F, 9, 10), (0x1E, 9, 10),
                    (0xFF, 1, 1), (0x42, 4, 3), (0x81, 1, 3), (0x81, 1, 2)]
    elif mat == 7:  # EXIT Glowing Emerald Reactor Switch!
        body = [(0x81, 1, 2), (0x42, 3, 2), (0x81, 1, 2), (0xFF, 11, 11),
                (0x81, 1, 2), (0x42, 3, 2), (0x81, 1, 2), (0xFF, 1, 1)]
        if phase == 0:
            htop = [(0xFF, 4, 4), (0x81, 4, 1), (0xAA, 12, 11), (0x55, 12, 11),
                    (0x3C, 15, 12), (0x3C, 15, 12), (0xAA, 12, 11), (0x55, 12, 11)]
            hbot = [(0xAA, 12, 11), (0x3C, 15, 12), (0x3C, 15, 12), (0x55, 12, 11),
                    (0xAA, 12, 11), (0x81, 4, 1), (0xFF, 4, 4), (0x81, 1, 2)]
        else:
            htop = [(0xFF, 4, 4), (0x00, 1, 1), (0x55, 12, 11), (0xAA, 12, 11),
                    (0x7E, 15, 12), (0x7E, 15, 12), (0x55, 12, 11), (0xAA, 12, 11)]
            hbot = [(0x55, 12, 11), (0x7E, 15, 12), (0x7E, 15, 12), (0xAA, 12, 11),
                    (0x55, 12, 11), (0x00, 1, 1), (0xFF, 4, 4), (0x81, 1, 2)]
    elif mat == 8:  # RED-KEY L0 Close Bright Hell Crimson Bricks!
        if phase == 0:
            body = [(0xFF, 1, 1), (0xFF, 9, 9), (0x80, 1, 8), (0x80, 1, 8),
                    (0xFF, 1, 1), (0xFF, 9, 9), (0x08, 1, 8), (0x08, 1, 5)]
            htop = [(0xFF, 1, 1), (0x80, 1, 8), (0x80, 1, 8), (0xFF, 1, 1),
                    (0xF0, 9, 8), (0xF0, 9, 8), (0xFF, 1, 1), (0x08, 1, 8)]
            hbot = [(0x08, 1, 8), (0xFF, 1, 1), (0xF0, 9, 8), (0xF0, 9, 8),
                    (0xFF, 1, 1), (0x80, 1, 8), (0x80, 1, 5), (0xFF, 1, 1)]
        else:
            body = [(0xFF, 1, 1), (0xFF, 9, 9), (0x08, 1, 8), (0x08, 1, 8),
                    (0xFF, 1, 1), (0xFF, 9, 9), (0x80, 1, 8), (0x80, 1, 5)]
            htop = [(0xFF, 1, 1), (0x08, 1, 8), (0x08, 1, 8), (0xFF, 1, 1),
                    (0x0F, 9, 8), (0x0F, 9, 8), (0xFF, 1, 1), (0x80, 1, 8)]
            hbot = [(0x80, 1, 8), (0xFF, 1, 1), (0x0F, 9, 8), (0x0F, 9, 8),
                    (0xFF, 1, 1), (0x08, 1, 8), (0x08, 1, 5), (0xFF, 1, 1)]
    elif mat == 9:  # RED-KEY L1 Mid/Far Dim Deep Blood Bricks!
        if phase == 0:
            body = [(0xFF, 0, 0), (0x80, 0, 8), (0xAA, 8, 5), (0x80, 0, 5),
                    (0xFF, 0, 0), (0x08, 0, 8), (0x55, 8, 5), (0x08, 0, 1)]
            htop = [(0xFF, 0, 0), (0x80, 0, 8), (0x80, 0, 5), (0xFF, 0, 0),
                    (0xAA, 9, 8), (0x55, 8, 1), (0xFF, 0, 0), (0x08, 0, 5)]
            hbot = [(0x08, 0, 5), (0xFF, 0, 0), (0xAA, 9, 8), (0x55, 8, 1),
                    (0xFF, 0, 0), (0x80, 0, 8), (0x80, 0, 1), (0xFF, 0, 0)]
        else:
            body = [(0xFF, 0, 0), (0x08, 0, 8), (0x55, 8, 5), (0x08, 0, 5),
                    (0xFF, 0, 0), (0x80, 0, 8), (0xAA, 8, 5), (0x80, 0, 1)]
            htop = [(0xFF, 0, 0), (0x08, 0, 8), (0x08, 0, 5), (0xFF, 0, 0),
                    (0x55, 9, 8), (0xAA, 8, 1), (0xFF, 0, 0), (0x80, 0, 5)]
            hbot = [(0x80, 0, 5), (0xFF, 0, 0), (0x55, 9, 8), (0xAA, 8, 1),
                    (0xFF, 0, 0), (0x08, 0, 8), (0x08, 0, 1), (0xFF, 0, 0)]
    else:           # mat == 10: VOID FOG Deep Silhouette (1/0)
        pat = 0x40 if phase == 0 else 0x08
        body = [(pat, 1, 0)] * 8
        htop = [(pat, 1, 0)] * 6 + [(0x55, 1, 0), (pat, 1, 0)]
        hbot = [(pat, 1, 0), (0x55, 1, 0)] + [(pat, 1, 0)] * 6

    if kind == "body":
        return rows_to_tile(body)
    if kind == "hor_top":
        return rows_to_tile(htop)
    if kind == "hor_bot":
        return rows_to_tile(hbot)
    if kind == "cap_top":
        # Top 4px = ceiling bg_cap, row 4 = 1px dark AO shadow edge, rows 5..7 = wall top!
        ao = 0 if bg_cap <= 1 else 1
        return rows_to_tile([(0xFF, bg_cap, bg_cap)] * 4 + [(0xFF, ao, ao)] + body[1:4])
    if kind == "cap_bot":
        # Rows 0..2 = wall bottom, row 3 = 1px dark AO floor-contact shadow, bottom 4px = floor bg_cap!
        ao = 0 if bg_cap <= 1 else 1
        return rows_to_tile(body[4:7] + [(0xFF, ao, ao)] + [(0xFF, bg_cap, bg_cap)] * 4)
    raise ValueError(kind)


def make_scrolling_rib_tiles(base_c, rib_c, spacing_rows):
    """Build 4 phase-shifted horizontal perspective rib tiles (for optic-flow motion depth!)."""
    tiles = []
    for ph in range(4):
        specs = []
        for y in range(8):
            if ((y + ph * 2) % spacing_rows) == 0:
                # Subtle dashed architectural rib (avoids harsh solid stripes while showing crisp motion!)
                pat = 0xEE if spacing_rows >= 8 else 0xCC
                specs.append((pat, rib_c, base_c))
            else:
                specs.append((0xFF, base_c, base_c))
        tiles.append(rows_to_tile(specs))
    return tiles


def build_bank0_and_bank1():
    with open(os.path.join(V3_DIR, "font4x8.bin"), "rb") as f:
        font4 = f.read()

    # ---------------- BANK 0 (Rows 0..7, 175 tiles) ----------------
    b0_pgt, b0_ct = bytearray(), bytearray()

    def add_b0(pgt, ct):
        b0_pgt.extend(pgt)
        b0_ct.extend(ct)

    # 0..31: Gold Top Header Banner
    banner = " MSX2-DOOM SC4 V3: E1M1 HANGAR 86 [DEPTH LIGHT + 32X32 LOD]     "
    for ti in range(32):
        c0 = ord(banner[ti * 2]) - 32
        c1 = ord(banner[ti * 2 + 1]) - 32
        p = []
        for r in range(8):
            p.append((font4[c0 * 8 + r] & 0xF0) | ((font4[c1 * 8 + r] >> 4) & 0x0F))
        ct = [0xA0] * 7 + [0x44]
        p[7] = 0xFF
        add_b0(p, ct)

    # 32..43: 4-Phase Perspective Scrolling Ceiling Depth Ribs!
    #   32..35: Near Overhead Ceiling (Dark Steel 2 w/ Gunmetal 1 beams rushing overhead!)
    for t in make_scrolling_rib_tiles(2, 1, 8):
        add_b0(*t)
    #   36..39: Mid Ceiling (Deep Gunmetal 1 w/ Black 0 beams!)
    for t in make_scrolling_rib_tiles(1, 0, 4):
        add_b0(*t)
    #   40..43: Far Horizon Ceiling (Deep Black 0 w/ faint Gunmetal 1 shimmer on 40..42, pure Black 43!)
    for ph in range(3):
        specs = [(0x55 if (y == (ph * 2) % 6) else 0x00, 1, 0) for y in range(8)]
        add_b0(*rows_to_tile(specs))
    add_b0(*solid_tile(0))  # 43: Pure Black Horizon Void

    # 44..55: 12 Panoramic Phobos Skybox + Mountains + Martian Moon!
    add_b0(*solid_tile(13))  # 44: Deep Indigo Phobos Sky
    add_b0(*solid_tile(14))  # 45: Mid Phobos Blue Sky
    add_b0(*rows_to_tile([(0xFF, 14, 14)] * 3 + [(0xAA, 15, 14)] + [(0xFF, 15, 15)] * 4))  # 46: Horizon Glow
    add_b0(*rows_to_tile([
        (0x00, 7, 13), (0x3C, 7, 13), (0x7E, 7, 13), (0x7E, 7, 14),
        (0x7E, 6, 14), (0x3C, 6, 14), (0x00, 6, 14), (0x00, 14, 14)
    ]))  # 47: Martian Moon
    mtn_heights = [2, 3, 5, 6, 4, 3, 5, 7]
    for mi in range(8):  # 48..55
        h0 = mtn_heights[mi]
        h1 = mtn_heights[(mi + 1) & 7]
        grid = []
        for y in range(8):
            row = []
            for x in range(8):
                ridge = int(round((h0 * (8 - x) + h1 * x) / 8.0))
                row.append((15 if y >= 3 else 14) if y < (8 - ridge) else (1 if y >= 6 else 2))
            has_sky = any(c in (14, 15) for c in row)
            if has_sky:
                sky_c = 15 if y >= 3 else 14
                pk_c = 2 if y < 6 else 1
                row = [sky_c if c in (14, 15) else pk_c for c in row]
            else:
                row = [1 if y >= 6 else 2 for _ in range(8)]
            grid.append(row)
        add_b0(*pixels_8x8_to_tile(grid))

    # 56..77 (22): Full Body (11 mats x 2 phases)
    for m in range(11):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "body"))
    # 78..99 (22): Horizon Detail Top (Row 7)
    for m in range(11):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "hor_top"))
    # 100..121 (22): Upper 4px Cap on Near Ceiling (2) + AO!
    for m in range(11):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=2))
    # 122..143 (22): Upper 4px Cap on Mid Ceiling (1) + AO!
    for m in range(11):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=1))
    # 144..165 (22): Upper 4px Cap on Far Ceiling (0) + AO!
    for m in range(11):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=0))

    # 166..174 (9): Minimap 8x8 Cell Tiles
    mm_colors = [0, 13, 11, 3, 10, 12, 8, 14]
    for mc in mm_colors:
        add_b0(*solid_tile(mc))
    add_b0(*rows_to_tile([(0x00, 15, 13)] * 2 + [(0x3C, 15, 13)] * 4 + [(0x00, 15, 13)] * 2))

    assert len(b0_pgt) == 175 * 8

    # ---------------- BANK 1 (Rows 8..15, 187 tiles) ----------------
    b1_pgt, b1_ct = bytearray(), bytearray()

    def add_b1(pgt, ct):
        b1_pgt.extend(pgt)
        b1_ct.extend(ct)

    # 0..3: Row 15 Riveted Steel Bezel (Normal, Red Pain, Gold Pickup, Black)
    add_b1(*rows_to_tile([(0xFF, 4, 4), (0xFF, 3, 3), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 4, 4), (0xFF, 3, 3), (0xAA, 2, 3), (0xFF, 1, 1)]))
    add_b1(*rows_to_tile([(0xFF, 9, 9), (0xFF, 9, 9), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 9, 9), (0xFF, 8, 8), (0xAA, 9, 8), (0xFF, 1, 1)]))
    add_b1(*rows_to_tile([(0xFF, 10, 10), (0xFF, 10, 10), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 10, 10), (0xFF, 7, 7), (0xAA, 10, 7), (0xFF, 1, 1)]))
    add_b1(*solid_tile(0))

    # 4..23: 4-Phase Perspective-Scrolling Floor Depth Tiles!
    #   4..7: Far Horizon Floor (Deep Shadow 1 fading from Pure Black 0!)
    for ph in range(4):
        specs = [(0x55 if ((y + ph) & 3) == 0 else 0xFF, 0, 1) for y in range(8)]
        add_b1(*rows_to_tile(specs))
    #   8..11: Mid Blue Carpet (FLAT14 Indigo 13 w/ scrolling Shadow 1 panel seams!)
    for t in make_scrolling_rib_tiles(13, 1, 4):
        add_b1(*t)
    #   12..15: Near Blue Carpet (Bright Blue 14 w/ scrolling Indigo 13 perspective seams!)
    for t in make_scrolling_rib_tiles(14, 13, 8):
        add_b1(*t)
    #   16..19: Mid Nukage Green (Dark Toxic 11 w/ scrolling Shadow 1 ripples!)
    for t in make_scrolling_rib_tiles(11, 1, 4):
        add_b1(*t)
    #   20..23: Near Nukage Green (Glowing Acid 12 w/ scrolling bubbling Toxic 11 ripples!)
    for ph in range(4):
        specs = []
        for y in range(8):
            if ((y + ph * 2) % 8) == 0:
                specs.append((0xB6, 11, 12))
            elif ((y + ph * 2) % 8) == 4:
                specs.append((0x18, 15, 12))  # Subtle bright acid bubble gleam!
            else:
                specs.append((0xFF, 12, 12))
        add_b1(*rows_to_tile(specs))

    # 24..45 (22): Full Wall Body
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "body"))
    # 46..67 (22): Horizon Detail Bot (Row 8)
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "hor_bot"))
    # 68..89 (22): Lower 4px Cap on Far Shadow (1) + AO!
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=1))
    # 90..111 (22): Lower 4px Cap on Mid Blue (13) + AO!
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=13))
    # 112..133 (22): Lower 4px Cap on Near Blue (14) + AO!
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=14))
    # 134..155 (22): Lower 4px Cap on Mid Nukage (11) + AO!
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=11))
    # 156..177 (22): Lower 4px Cap on Near Nukage (12) + AO!
    for m in range(11):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=12))

    # 178..186 (9): Minimap 8x8 Cell Tiles
    for mc in mm_colors:
        add_b1(*solid_tile(mc))
    add_b1(*rows_to_tile([(0x00, 15, 13)] * 2 + [(0x3C, 15, 13)] * 4 + [(0x00, 15, 13)] * 2))

    assert len(b1_pgt) == 187 * 8

    for fn, data in [
        ("bank0_pgt.bin", b0_pgt), ("bank0_ct.bin", b0_ct),
        ("bank1_pgt.bin", b1_pgt), ("bank1_ct.bin", b1_ct),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)
    print(f"  Bank 0 ({len(b0_pgt)//8} tiles) & Bank 1 ({len(b1_pgt)//8} tiles) PGT/CT: {len(b0_pgt)*2 + len(b1_pgt)*2}B")


def encode_sp16(grid_16x16):
    f_bits = [0] * 16
    b_bits = [0] * 16
    f_col = [0] * 16
    b_col = [0] * 16
    for y in range(16):
        row = grid_16x16[y]
        nz = [c for c in row if c != 0]
        if not nz:
            continue
        uniq = []
        for c in nz:
            if c not in uniq:
                uniq.append(c)
        counts = sorted(((row.count(c), c) for c in uniq), reverse=True)
        bc = counts[0][1]
        fc = counts[1][1] if len(counts) >= 2 else 0
        b_col[y] = bc & 15
        f_col[y] = fc & 15
        for x in range(16):
            c = row[x]
            if c == 0:
                continue
            if fc != 0 and c != bc:
                f_bits[y] |= (0x8000 >> x)
            else:
                b_bits[y] |= (0x8000 >> x)

    def pack_spg(bits16):
        out = bytearray(32)
        for y in range(16):
            out[y] = (bits16[y] >> 8) & 0xFF
            out[16 + y] = bits16[y] & 0xFF
        return bytes(out)

    return (pack_spg(f_bits), bytes(f_col)), (pack_spg(b_bits), bytes(b_col))


def build_sprite_mode2_v3_atlas():
    """
    V9938 Sprite Mode 2 SPG Layout (59 / 64 patterns in $3800..$3FFF!):
      0     : Crosshair
      1, 2  : Muzzle Flash (16x16 2-layer)
      3..10 : DYNAMIC ACTIVE 32x32 WEAPON SLOT (swapped from weap3_spg.bin on [C] press!)
      11..26: 8 x 16x16 MID/FAR 2-Layer 3D Things (Imp, ImpCharge, Barrel, Explosion, Medkit, Ammo, RedKey, Fireball)
      27..34: 32x32 CLOSE LOD — Towering Cyber-Imp Idle (4 quadrants x 2 layers!)
      35..42: 32x32 CLOSE LOD — Towering Cyber-Imp Charging Fireballs!
      43..50: 32x32 CLOSE LOD — Heavy Cylindrical Toxic Nukage Barrel!
      51..58: 32x32 CLOSE LOD — Massive Fiery Explosion FX!
    Plus weap3_spg.bin (3 x 256B = 768B) & weap3_sct.bin (3 x 128B = 384B)!
    """
    spg = bytearray()
    sct = bytearray()

    def make_grid(w=16, h=16):
        return [[0] * w for _ in range(h)]

    def grect(g, x0, y0, w, h, c):
        H, W = len(g), len(g[0])
        for yy in range(max(0, y0), min(H, y0 + h)):
            for xx in range(max(0, x0), min(W, x0 + w)):
                g[yy][xx] = c

    def gellip(g, cx, cy, rx, ry, c):
        H, W = len(g), len(g[0])
        for yy in range(max(0, int(cy - ry) - 1), min(H, int(cy + ry) + 2)):
            for xx in range(max(0, int(cx - rx) - 1), min(W, int(cx + rx) + 2)):
                dx = (xx - cx) / max(0.5, rx)
                dy = (yy - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    g[yy][xx] = c

    def add_single(bits16, col16):
        out = bytearray(32)
        for y in range(16):
            out[y] = (bits16[y] >> 8) & 0xFF
            out[16 + y] = bits16[y] & 0xFF
        spg.extend(out)
        sct.extend(bytes(col16))

    def add_2layer(grid16, dst_spg=None, dst_sct=None):
        ds = spg if dst_spg is None else dst_spg
        dc = sct if dst_sct is None else dst_sct
        (f_p, f_c), (b_p, b_c) = encode_sp16(grid16)
        ds.extend(f_p); dc.extend(f_c)
        ds.extend(b_p); dc.extend(b_c)

    def add_32x32(g32, dst_spg=None, dst_sct=None):
        for qy in (0, 16):
            for qx in (0, 16):
                sub = [g32[qy + y][qx:qx + 16] for y in range(16)]
                add_2layer(sub, dst_spg, dst_sct)

    # 0: Crosshair
    xh = [0] * 16
    xh[4] = 0x0180; xh[5] = 0x0180; xh[6] = 0x0180
    xh[7] = 0x0E70; xh[8] = 0x0E70
    xh[9] = 0x0180; xh[10] = 0x0180; xh[11] = 0x0180
    add_single(xh, [15] * 16)

    # 1..2: Muzzle Flash
    g = make_grid()
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy) / (1.0 + 0.45 * math.cos(math.atan2(dy, dx) * 7.0))
            if r < 2.6: g[y][x] = 15
            elif r < 4.8: g[y][x] = 10
            elif r < 6.4: g[y][x] = 9
    add_2layer(g)

    # Build 3 swappable 32x32 weapons into weap3_spg.bin / weap3_sct.bin (and copy Shotgun as initial slot 3..10!)
    w_spg, w_sct = bytearray(), bytearray()

    # W0: Pistol
    w = make_grid(32, 32)
    grect(w, 12, 5, 8, 17, 3); grect(w, 14, 5, 4, 15, 4); grect(w, 15, 4, 2, 2, 10)
    grect(w, 11, 20, 10, 12, 5); grect(w, 13, 21, 6, 11, 6)
    add_32x32(w, w_spg, w_sct)

    # W1: Pump Shotgun
    w = make_grid(32, 32)
    for y in range(2, 32):
        hw = 3 + (y * 8) // 30
        for x in range(16 - hw, 16 + hw):
            dx = abs(x - 16)
            if y < 16:
                c = 4 if dx <= 1 else (3 if dx <= 2 else 2)
                if y in (3, 4) and dx <= 1: c = 10
            elif y < 23:
                c = 7 if dx <= 2 else (6 if (y & 1) else 5)
            else:
                c = 3 if (dx <= 2 and y < 27) else (8 if dx >= hw - 2 else 5)
            w[y][x] = c
    add_32x32(w, w_spg, w_sct)

    # W2: Chaingun
    w = make_grid(32, 32)
    for bx in (9, 13, 17, 21):
        grect(w, bx, 4, 3, 16, 2); grect(w, bx + 1, 4, 1, 16, 4)
    grect(w, 8, 8, 16, 2, 4); grect(w, 8, 16, 16, 3, 10)
    grect(w, 7, 19, 18, 13, 3); grect(w, 11, 21, 10, 4, 9); grect(w, 12, 25, 8, 7, 4)
    add_32x32(w, w_spg, w_sct)

    # Slot 3..10 initially holds W1 (Shotgun)!
    spg.extend(w_spg[256:512])
    sct.extend(w_sct[128:256])

    # Helper to draw Imp / Barrel / Explosion at ANY size (16 or 32!)
    def make_imp_grid(sz, charging=False):
        s = sz / 32.0
        g = make_grid(sz, sz)
        gellip(g, 10 * s, 5 * s, 2.2 * s, 3.5 * s, 7)
        gellip(g, 22 * s, 5 * s, 2.2 * s, 3.5 * s, 7)
        gellip(g, 16 * s, 9 * s, 5.5 * s, 5.0 * s, 8)
        gellip(g, 16 * s, 18 * s, 7.5 * s, 6.8 * s, 5)
        gellip(g, 16 * s, 17 * s, 5.0 * s, 4.5 * s, 8)
        grect(g, int(9 * s), int(23 * s), max(2, int(5 * s)), max(3, int(9 * s)), 5)
        grect(g, int(18 * s), int(23 * s), max(2, int(5 * s)), max(3, int(9 * s)), 5)
        if charging:
            grect(g, int(4 * s), int(10 * s), max(2, int(5 * s)), max(3, int(7 * s)), 8)
            grect(g, int(23 * s), int(10 * s), max(2, int(5 * s)), max(3, int(7 * s)), 8)
            gellip(g, 5.5 * s, 9 * s, 3.5 * s, 3.5 * s, 10)
            gellip(g, 26.5 * s, 9 * s, 3.5 * s, 3.5 * s, 10)
            gellip(g, 5.5 * s, 9 * s, 1.6 * s, 1.6 * s, 15)
            gellip(g, 26.5 * s, 9 * s, 1.6 * s, 1.6 * s, 15)
        else:
            grect(g, int(4 * s), int(14 * s), max(2, int(4 * s)), max(3, int(9 * s)), 5)
            grect(g, int(24 * s), int(14 * s), max(2, int(4 * s)), max(3, int(9 * s)), 5)
        grect(g, int(12 * s), int(8 * s), max(1, int(2.5 * s)), max(1, int(2 * s)), 10)
        grect(g, int(17.5 * s), int(8 * s), max(1, int(2.5 * s)), max(1, int(2 * s)), 10)
        grect(g, int(12 * s), int(11.5 * s), max(2, int(8 * s)), max(1, int(2 * s)), 15)
        return g

    def make_barrel_grid(sz):
        s = sz / 32.0
        g = make_grid(sz, sz)
        x0, x1 = int(6 * s), int(26 * s)
        y0, y1 = int(6 * s), int(30 * s)
        for y in range(y0, y1):
            for x in range(x0, x1):
                u = (x - x0) / max(1, x1 - x0)
                c = 4 if 0.22 < u < 0.44 else (3 if u < 0.72 else 2)
                if y in (y0, y1 - 1, int(13 * s), int(22 * s)):
                    c = 1
                g[y][x] = c
        gellip(g, 16 * s, 6.5 * s, 8.5 * s, 3.0 * s, 12)
        gellip(g, 14 * s, 6.0 * s, 2.2 * s, 1.2 * s, 15)
        return g

    def make_explosion_grid(sz):
        g = make_grid(sz, sz)
        cx = cy = (sz - 1) / 2.0
        rad = sz / 2.0
        for y in range(sz):
            for x in range(sz):
                dx, dy = (x - cx) / rad, (y - cy) / rad
                r = math.hypot(dx, dy) / (1.0 + 0.26 * math.sin(math.atan2(dy, dx) * 6.0))
                if r < 0.30: g[y][x] = 15
                elif r < 0.56: g[y][x] = 10
                elif r < 0.84: g[y][x] = 9
        return g

    # 11..26: 8 x 16x16 Mid/Far 2-Layer 3D Things!
    add_2layer(make_imp_grid(16, False))   # 11..12: Imp Idle 16x16
    add_2layer(make_imp_grid(16, True))    # 13..14: Imp Charge 16x16
    add_2layer(make_barrel_grid(16))       # 15..16: Barrel 16x16
    add_2layer(make_explosion_grid(16))    # 17..18: Explosion 16x16

    # 19..20: Medkit 16x16
    g = make_grid()
    grect(g, 6, 4, 4, 2, 3); grect(g, 2, 6, 12, 9, 15)
    grect(g, 7, 8, 2, 5, 9); grect(g, 5, 10, 6, 1, 9)
    add_2layer(g)
    # 21..22: Shell Box 16x16
    g = make_grid()
    grect(g, 2, 7, 12, 8, 6); grect(g, 2, 7, 12, 2, 7)
    for sx in (4, 7, 10):
        grect(g, sx, 10, 2, 4, 9); grect(g, sx, 9, 2, 1, 10)
    add_2layer(g)
    # 23..24: Red Keycard 16x16
    g = make_grid()
    grect(g, 2, 5, 12, 8, 9); grect(g, 2, 7, 12, 2, 15); grect(g, 10, 10, 2, 2, 10)
    add_2layer(g)
    # 25..26: Imp Fireball 16x16
    g = make_grid()
    gellip(g, 7.5, 7.5, 5.2, 5.2, 9); gellip(g, 7.5, 7.5, 3.2, 3.2, 10); gellip(g, 7.5, 7.5, 1.5, 1.5, 15)
    add_2layer(g)

    # 27..58: TRUE 32x32 CLOSE-RANGE 3D LOD SPRITES!!
    add_32x32(make_imp_grid(32, False))    # 27..34: Close Towering Imp Idle!
    add_32x32(make_imp_grid(32, True))     # 35..42: Close Towering Imp Charging!
    add_32x32(make_barrel_grid(32))        # 43..50: Close Heavy Barrel!
    add_32x32(make_explosion_grid(32))     # 51..58: Close Massive Explosion!

    assert len(spg) == 59 * 32
    assert len(sct) == 59 * 16
    with open(os.path.join(OUT_DIR, "spg_v3.bin"), "wb") as f:
        f.write(spg)
    with open(os.path.join(OUT_DIR, "sct_v3.bin"), "wb") as f:
        f.write(sct)
    with open(os.path.join(OUT_DIR, "weap3_spg.bin"), "wb") as f:
        f.write(w_spg)
    with open(os.path.join(OUT_DIR, "weap3_sct.bin"), "wb") as f:
        f.write(w_sct)
    print(f"  Sprite Mode 2 V3 Atlas (59/64 patterns incl. 32x32 Close LOD!): SPG={len(spg)}B, SCT={len(sct)}B, Weap3={len(w_spg)+len(w_sct)}B")


def copy_shared():
    sc4_v2 = os.path.join(BASE_DIR, "build", "doom_msx2_sc4_assets")
    for fn in ("e1m1_map256.bin", "font4x8.bin", "bank2_frame_pgt.bin", "bank2_frame_ct.bin", "doomguy5_pgt.bin", "doomguy5_ct.bin"):
        shutil.copy2(os.path.join(sc4_v2, fn), os.path.join(OUT_DIR, fn))


if __name__ == "__main__":
    build_palette_and_luts()
    build_bank0_and_bank1()
    build_sprite_mode2_v3_atlas()
    copy_shared()
    print("Generated ALL MSX2 SCREEN 4 V3 (DEPTH EDITION) assets cleanly in", OUT_DIR)
