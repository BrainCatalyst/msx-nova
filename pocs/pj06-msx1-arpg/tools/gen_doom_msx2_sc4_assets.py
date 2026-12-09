#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-2 V2 — MSX2-DOOM: SCREEN 4 EDITION (V9938 GRAPHIC 3 + SPRITE MODE 2!)
Generates:
  - Custom 16-Color 9-bit RGB DOOM E1M1 Palette (palette32.bin)
  - 32-Col Fast 8-Bit DDA + 4px Half-Tile Vertical Precision LUTs
  - Bank 0 PGT/CT (Header + 3 Ceiling Bands + 12 Panoramic Phobos Skybox Tiles + 8x2 Textured Walls w/ 4px Upper Caps + Minimap)
  - Bank 1 PGT/CT (Steel/Pain/Pickup Bezel + 5 Floor Bands + 8x2 Textured Walls w/ 4px Lower Caps + Minimap)
  - Bank 2 STBAR Riveted Steel Frame + 5 Multi-Color 32x32 DOOMGUY Portraits
  - V9938 Sprite Mode 2 SPG (16x16 Patterns) + SCT (Per-Scanline 16B Color Tables) for 2-Layer Multi-Color 3D Things,
    32x32 1st-Person Weapons (Pistol, Pump Shotgun, Chaingun), Muzzle Flash, & Crosshair!
-> build/doom_msx2_sc4_assets/
"""
import os
import math
import shutil
import struct
import zlib

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_msx2_sc4_assets")
V3_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

# Exact 1993 DOOM E1M1 16-Color MSX2 V9938 9-Bit RGB Palette (R, G, B in 0..7):
DOOM_PAL_RGB7 = [
    (0, 0, 0),  # 0: Transparent / Pure Black
    (1, 1, 2),  # 1: Deep Void Shadow / Dark Gunmetal
    (2, 2, 3),  # 2: Dark UAC Steel (STARGR Far / Shaded)
    (4, 4, 5),  # 3: Mid UAC Steel (STARGR Mid & STBAR)
    (6, 6, 7),  # 4: Bright Brushed Steel / Highlight
    (3, 2, 1),  # 5: Dark Rust Brown (BROWN1 / Imp Fur)
    (5, 4, 2),  # 6: Authentic DOOM STARTAN Tan / Ochre
    (7, 6, 4),  # 7: Warm Tan Highlight / DOOMGUY Skin / Gold
    (4, 1, 1),  # 8: Deep Hell Crimson (RED-KEY Wall / Blood)
    (7, 2, 1),  # 9: Bright Hell Red (Imp Eyes, Red Key, Medkit Cross, Target Lock)
    (7, 5, 1),  # 10: Blazing Amber / Orange (Fireball, Muzzle Flash, HUD Digits)
    (1, 4, 1),  # 11: Dark Toxic Green (NUKAGE1 Base / Exit Frame)
    (2, 7, 2),  # 12: Glowing Acid Nukage Green (NUKAGE1 Glow / Exit Core / Barrel Slime)
    (1, 2, 4),  # 13: Deep DOOM FLAT14 Indigo-Blue Carpet / Distant Mountain
    (2, 4, 6),  # 14: Mid Phobos Sky Blue / Carpet Highlight
    (5, 7, 7),  # 15: Bright Phobos Horizon Cyan-White / Muzzle Core / Medkit White
]


def write_png_rgb(path, w, h, rgb):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y * w * 3:(y + 1) * w * 3])

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def solid_tile(c):
    """8x8 solid color tile (0xFF pattern, FG=c, BG=c)."""
    return [0xFF] * 8, [((c & 15) << 4) | (c & 15)] * 8


def rows_to_tile(row_specs):
    """row_specs: list of 8 tuples (8-bit pattern byte, fg, bg)."""
    pgt = [r[0] & 0xFF for r in row_specs]
    ct = [((r[1] & 15) << 4) | (r[2] & 15) for r in row_specs]
    return pgt, ct


def pixels_8x8_to_tile(grid_8x8, default_bg=1):
    """Convert an 8x8 color-index grid (each row having <=2 distinct colors) to (pgt[8], ct[8])."""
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
            # Keep top 2 most frequent colors on this scanline!
            counts = sorted(((row.count(c), c) for c in cols), reverse=True)
            bg = counts[0][1]
            fg = counts[1][1]
            pat = 0
            for x in range(8):
                if row[x] == fg or (row[x] != bg and row[x] != fg):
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

    # Half-height in 4px HALF-TILE UNITS (1..14 -> 8px..112px tall inside 256x112 viewport!)
    # d=16 (1.0 cell) -> 14 half-tiles (full 56px above + 56px below = 112px!)
    # d=32 (2.0 cells) -> 7 half-tiles (28px above + 28px below = 56px!)
    # d=64 (4.0 cells) -> 4 half-tiles (16px above + 16px below = 32px!)
    half_h = bytearray()
    for d in range(256):
        if d <= 16:
            h = 14
        else:
            h = max(1, min(14, int(round(224.0 / d))))
        half_h.append(h)

    # 32-column ray angle offsets (67.5 deg FOV: -24..+23 across 32 columns) & fisheye cos_fix!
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
    Generate authentic 8x8 DOOM wall tiles with 2 horizontal texture phases (u=0 seam, u=1 body):
      mat: 0=STARGR Bright, 1=STARGR Dark, 2=STARTAN Bright, 3=STARTAN Dark,
           4=BIGDOOR Hazard, 5=EXIT Emerald, 6=REDKEY Crimson, 7=SHADOW Fog
      kind: 'body', 'hor_top' (Row 7), 'hor_bot' (Row 8), 'cap_top' (top 4px bg_cap), 'cap_bot' (bot 4px bg_cap)
    """
    # Base 8-row body pattern + colors per material & phase
    if mat == 0:    # STARGR Bright Steel
        c_hi, c_mid, c_dk, c_seam, c_led = 4, 3, 2, 1, 12
        if phase == 0:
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
    elif mat == 1:  # STARGR Shaded Steel
        c_hi, c_mid, c_dk, c_seam, c_led = 3, 2, 1, 1, 11
        if phase == 0:
            body = [(0xC0, c_seam, c_mid), (0xC0, c_seam, c_hi), (0xC0, c_seam, c_mid), (0xC0, c_seam, c_mid),
                    (0xC0, c_seam, c_mid), (0xC0, c_seam, c_dk), (0xC0, c_seam, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0xC0, c_seam, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x00, c_dk, c_dk),
                    (0x3C, c_led, c_seam), (0x3C, c_led, c_seam), (0x00, c_dk, c_dk), (0x81, c_seam, c_dk)]
            hbot = [(0x81, c_seam, c_dk), (0x3C, c_led, c_seam), (0x3C, c_led, c_seam), (0x00, c_dk, c_dk),
                    (0xFF, c_hi, c_hi), (0xFF, c_seam, c_seam), (0xC0, c_seam, c_mid), (0xC0, c_seam, c_mid)]
        else:
            body = [(0x10, c_dk, c_mid), (0x10, c_dk, c_hi), (0x10, c_dk, c_mid), (0x10, c_dk, c_mid),
                    (0x10, c_dk, c_mid), (0x10, c_dk, c_mid), (0x10, c_hi, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0x10, c_dk, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x55, c_seam, c_dk),
                    (0x66, c_led, c_seam), (0x66, c_led, c_seam), (0x55, c_seam, c_dk), (0x00, c_dk, c_dk)]
            hbot = [(0x00, c_dk, c_dk), (0x66, c_led, c_seam), (0x66, c_led, c_seam), (0x55, c_seam, c_dk),
                    (0xFF, c_hi, c_hi), (0xFF, c_seam, c_seam), (0x10, c_dk, c_mid), (0x10, c_dk, c_mid)]
    elif mat == 2:  # STARTAN Bright Tan Armor
        c_hi, c_mid, c_dk, c_seam = 7, 6, 5, 1
        if phase == 0:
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
    elif mat == 3:  # STARTAN Shaded Rust Brown
        c_hi, c_mid, c_dk, c_seam = 6, 5, 1, 1
        if phase == 0:
            body = [(0x80, c_seam, c_hi), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid),
                    (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_dk), (0xFF, c_seam, c_seam)]
            htop = [(0x80, c_seam, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x80, c_seam, c_mid),
                    (0x7E, c_seam, c_mid), (0x00, c_mid, c_mid), (0x7E, c_seam, c_mid), (0x00, c_mid, c_mid)]
            hbot = [(0x7E, c_seam, c_mid), (0x00, c_mid, c_mid), (0x80, c_seam, c_mid), (0xFF, c_hi, c_hi),
                    (0xFF, c_seam, c_seam), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid), (0x80, c_seam, c_mid)]
        else:
            body = [(0x24, c_dk, c_hi), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid),
                    (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0xFF, c_seam, c_seam)]
            htop = [(0x24, c_dk, c_mid), (0xFF, c_seam, c_seam), (0xFF, c_hi, c_hi), (0x24, c_dk, c_mid),
                    (0xFF, c_seam, c_seam), (0x00, c_mid, c_mid), (0xFF, c_seam, c_seam), (0x00, c_mid, c_mid)]
            hbot = [(0xFF, c_seam, c_seam), (0x00, c_mid, c_mid), (0x24, c_dk, c_mid), (0xFF, c_hi, c_hi),
                    (0xFF, c_seam, c_seam), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid), (0x24, c_dk, c_mid)]
    elif mat == 4:  # BIGDOOR Heavy Steel Airlock w/ Red/Amber Hazard Band!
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
    elif mat == 5:  # EXIT Glowing Emerald Reactor Switch!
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
    elif mat == 6:  # RED-KEY Hell Crimson Tech Bricks!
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
    else:           # SHADOW Far Fog Gunmetal
        pat = 0x40 if phase == 0 else 0x08
        body = [(pat, 2, 1)] * 8
        htop = [(pat, 2, 1)] * 6 + [(0x55, 2, 1), (pat, 2, 1)]
        hbot = [(pat, 2, 1), (0x55, 2, 1)] + [(pat, 2, 1)] * 6

    if kind == "body":
        return rows_to_tile(body)
    if kind == "hor_top":
        return rows_to_tile(htop)
    if kind == "hor_bot":
        return rows_to_tile(hbot)
    if kind == "cap_top":
        # Top 4px = ceiling bg_cap, bottom 4px = wall top!
        return rows_to_tile([(0xFF, bg_cap, bg_cap)] * 4 + body[:4])
    if kind == "cap_bot":
        # Top 4px = wall bottom, bottom 4px = floor bg_cap!
        return rows_to_tile(body[4:] + [(0xFF, bg_cap, bg_cap)] * 4)
    raise ValueError(kind)


def build_bank0_and_bank1():
    # Load 4x8 font to pre-bake crisp Row 0 Header Banner (32 tiles, 2 chars/tile = 64 chars!)
    with open(os.path.join(V3_DIR, "font4x8.bin"), "rb") as f:
        font4 = f.read()

    # ---------------- BANK 0 (Rows 0..7, 137 tiles) ----------------
    b0_pgt, b0_ct = bytearray(), bytearray()

    def add_b0(pgt, ct):
        b0_pgt.extend(pgt)
        b0_ct.extend(ct)

    # 0..31: Pre-baked Row 0 Top Banner ("  MSX2-DOOM SC4: E1M1 HANGAR 86  [V9938 GRAPHIC 3 + SPR-M2]     ")
    banner = "  MSX2-DOOM SC4: E1M1 HANGAR 86  [V9938 GRAPHIC 3 + SPR-M2]     "
    for ti in range(32):
        c0 = ord(banner[ti * 2]) - 32
        c1 = ord(banner[ti * 2 + 1]) - 32
        p = []
        for r in range(8):
            g0 = font4[c0 * 8 + r] & 0xF0
            g1 = (font4[c1 * 8 + r] >> 4) & 0x0F
            p.append(g0 | g1)
        # Gold (10) on Pure Black (0), with bright steel underline on row 7!
        ct = [0xA0] * 7 + [0x44]
        p[7] = 0xFF
        add_b0(p, ct)

    # 32..34: 3 Clean Solid Ceiling Depth Bands ($22 Dark Steel, $11 Gunmetal, $00 Shadow)
    for cc in (2, 1, 0):
        add_b0(*solid_tile(cc))

    # 35..38: Phobos Sky Gradients + Martian Moon!
    add_b0(*solid_tile(13))  # 35: Deep Phobos Indigo Sky
    add_b0(*solid_tile(14))  # 36: Mid Phobos Blue Sky
    add_b0(*rows_to_tile([(0xFF, 14, 14)] * 3 + [(0xAA, 15, 14)] + [(0xFF, 15, 15)] * 4))  # 37: Horizon Glow
    # 38: Distant Martian Moon disc in Phobos Sky!
    add_b0(*rows_to_tile([
        (0x00, 7, 13), (0x3C, 7, 13), (0x7E, 7, 13), (0x7E, 7, 14),
        (0x7E, 6, 14), (0x3C, 6, 14), (0x00, 6, 14), (0x00, 14, 14)
    ]))

    # 39..46: 8 Seamless Panoramic Phobos Volcanic Mountain Tiles (Row 7 Skybox Skyline!)
    # Each tile has crisp sky/horizon above + dark volcanic mountain peak below!
    mtn_heights = [2, 3, 5, 6, 4, 3, 5, 7]  # periodic 8-tile mountain silhouette!
    for mi in range(8):
        h0 = mtn_heights[mi]
        h1 = mtn_heights[(mi + 1) & 7]
        grid = []
        for y in range(8):
            row = []
            for x in range(8):
                # Interpolate ridge height smoothly across the 8 pixels
                ridge = int(round((h0 * (8 - x) + h1 * x) / 8.0))
                if y < (8 - ridge):
                    row.append(15 if y >= 3 else 14)   # Bright cyan horizon sky
                elif y == (8 - ridge):
                    row.append(4)                      # Sunlit ridge highlight? Wait: keep <=2 colors/row -> use 2!
                else:
                    row.append(1 if y >= 5 else 2)     # Dark steel volcanic peak!
            # Clamp to 2 colors per scanline cleanly (sky vs peak!)
            has_sky = any(c in (14, 15) for c in row)
            if has_sky:
                sky_c = 15 if y >= 3 else 14
                pk_c = 2 if y < 6 else 1
                row = [sky_c if c in (14, 15) else pk_c for c in row]
            else:
                row = [1 if y >= 6 else 2 for _ in range(8)]
            grid.append(row)
        add_b0(*pixels_8x8_to_tile(grid))

    # 47: Reserved padding (pure black)
    add_b0(*solid_tile(0))

    # 48..63: 8 Materials x 2 phases — Full Body
    for m in range(8):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "body"))
    # 64..79: 8 Materials x 2 phases — Horizon Detail Top (Row 7)
    for m in range(8):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "hor_top"))
    # 80..95: Upper 4px Cap on Ceiling $22 (Rows 1..2)
    for m in range(8):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=2))
    # 96..111: Upper 4px Cap on Ceiling $11 (Rows 3..4)
    for m in range(8):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=1))
    # 112..127: Upper 4px Cap on Ceiling $00 (Rows 5..7)
    for m in range(8):
        for ph in range(2):
            add_b0(*make_wall_tile(m, ph, "cap_top", bg_cap=0))

    # 128..136: 9 Minimap 8x8 Cell Tiles (Black, Blue, Nukage, SteelWall, Door, Exit, RedWall, Sky, Player)
    mm_colors = [0, 13, 11, 3, 10, 12, 8, 14]
    for mc in mm_colors:
        add_b0(*solid_tile(mc))
    # 136: Bright White Player Dot on Blue/Nukage Map!
    add_b0(*rows_to_tile([(0x00, 15, 13)] * 2 + [(0x3C, 15, 13)] * 4 + [(0x00, 15, 13)] * 2))

    assert len(b0_pgt) == 137 * 8

    # ---------------- BANK 1 (Rows 8..15, 137 tiles) ----------------
    b1_pgt, b1_ct = bytearray(), bytearray()

    def add_b1(pgt, ct):
        b1_pgt.extend(pgt)
        b1_ct.extend(ct)

    # 0..3: Row 15 Riveted Steel STBAR Bezel (Normal Steel, Red Pain Flash, Gold Pickup Flash, Pure Black)
    add_b1(*rows_to_tile([(0xFF, 4, 4), (0xFF, 3, 3), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 4, 4), (0xFF, 3, 3), (0xAA, 2, 3), (0xFF, 1, 1)]))  # 0: Normal Steel Rim
    add_b1(*rows_to_tile([(0xFF, 9, 9), (0xFF, 9, 9), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 9, 9), (0xFF, 8, 8), (0xAA, 9, 8), (0xFF, 1, 1)]))  # 1: Red Pain Flash Rim
    add_b1(*rows_to_tile([(0xFF, 10, 10), (0xFF, 10, 10), (0x00, 0, 0), (0x00, 0, 0),
                          (0xFF, 10, 10), (0xFF, 7, 7), (0xAA, 10, 7), (0xFF, 1, 1)]))  # 2: Gold Pickup Flash Rim
    add_b1(*solid_tile(0))  # 3: Black

    # 4..8: 5 Clean Solid Floor Depth Bands (Far Shadow 1, Mid Blue 13, Near Blue 14, Mid Nukage 11, Near Nukage 12)
    for fc in (1, 13, 14, 11, 12):
        add_b1(*solid_tile(fc))
    # 9..15: Padding
    for _ in range(7):
        add_b1(*solid_tile(0))

    # 16..31: 8 Materials x 2 phases — Full Body
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "body"))
    # 32..47: 8 Materials x 2 phases — Horizon Detail Bot (Row 8)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "hor_bot"))
    # 48..63: Lower 4px Cap on Far Shadow $11 (Rows 8..9)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=1))
    # 64..79: Lower 4px Cap on Mid Blue $DD (Rows 10..11)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=13))
    # 80..95: Lower 4px Cap on Near Blue $EE (Rows 12..14)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=14))
    # 96..111: Lower 4px Cap on Mid Nukage $BB (Rows 10..11)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=11))
    # 112..127: Lower 4px Cap on Near Nukage $CC (Rows 12..14)
    for m in range(8):
        for ph in range(2):
            add_b1(*make_wall_tile(m, ph, "cap_bot", bg_cap=12))

    # 128..136: Matching 9 Minimap 8x8 Cell Tiles!
    for mc in mm_colors:
        add_b1(*solid_tile(mc))
    add_b1(*rows_to_tile([(0x00, 15, 13)] * 2 + [(0x3C, 15, 13)] * 4 + [(0x00, 15, 13)] * 2))

    assert len(b1_pgt) == 137 * 8

    for fn, data in [
        ("bank0_pgt.bin", b0_pgt), ("bank0_ct.bin", b0_ct),
        ("bank1_pgt.bin", b1_pgt), ("bank1_ct.bin", b1_ct),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)
    print(f"  Bank 0 & Bank 1 PGT/CT: 137 tiles each ({len(b0_pgt)}B x 4 = {len(b0_pgt)*4}B)")


def build_bank2_stbar_and_doomguy():
    # 0..15: Riveted Steel STBAR Frame Tiles
    f_pgt, f_ct = bytearray(), bytearray()

    def add_f(pgt, ct):
        f_pgt.extend(pgt)
        f_ct.extend(ct)

    add_f(*solid_tile(3))  # 0: Mid UAC Steel Body
    add_f(*solid_tile(1))  # 1: Dark Console Well
    # 2: Top Steel Bezel w/ Rivets (Row 16)
    add_f(*rows_to_tile([(0xFF, 4, 4), (0xFF, 3, 3), (0x18, 2, 3), (0x18, 4, 3),
                         (0xFF, 3, 3), (0xFF, 2, 2), (0xFF, 1, 1), (0xFF, 1, 1)]))
    # 3: Left Steel Frame Column (Col 0)
    add_f(*rows_to_tile([(0xE0, 3, 1), (0xC0, 4, 1), (0xE0, 3, 1), (0xE0, 2, 1)] * 2))
    # 4: Right Steel Frame Column (Col 31)
    add_f(*rows_to_tile([(0x07, 3, 1), (0x03, 2, 1), (0x07, 3, 1), (0x07, 4, 1)] * 2))
    # 5: Center Steel Divider (Col 13 & Col 18)
    add_f(*rows_to_tile([(0x3C, 3, 1), (0x18, 4, 1), (0x3C, 3, 1), (0x3C, 2, 1)] * 2))
    # 6: Horizontal Mid Divider (Row 21)
    add_f(*rows_to_tile([(0xFF, 1, 1), (0xFF, 2, 2), (0xFF, 4, 4), (0xFF, 3, 3),
                         (0xFF, 3, 3), (0xFF, 2, 2), (0xFF, 1, 1), (0xFF, 1, 1)]))
    while len(f_pgt) < 16 * 8:
        add_f(*solid_tile(1))

    with open(os.path.join(OUT_DIR, "bank2_frame_pgt.bin"), "wb") as f:
        f.write(f_pgt)
    with open(os.path.join(OUT_DIR, "bank2_frame_ct.bin"), "wb") as f:
        f.write(f_ct)

    # 5 Multi-Color 32x32 DOOMGUY Portraits (each = 16 tiles = 128B PGT + 128B CT!)
    # Designed carefully so every 8x1 tile row stays crisp within 2 DOOM RGB colors!
    dg_pgt, dg_ct = bytearray(), bytearray()
    for expr in range(5):  # 0=Center, 1=Left, 2=Right, 3=EvilGrin, 4=PainBloody
        img = [[1] * 32 for _ in range(32)]

        def rct(x0, y0, w, h, c):
            for yy in range(max(0, y0), min(32, y0 + h)):
                for xx in range(max(0, x0), min(32, x0 + w)):
                    img[yy][xx] = c

        # Green UAC Marine Armor Shoulders (y=26..31 -> clean green 12 on dark well 1!)
        rct(4, 27, 24, 5, 11)
        rct(6, 28, 20, 4, 12)
        # Neck (y=24..26)
        rct(12, 24, 8, 3, 6)
        # Face & Square Jaw (y=8..23 -> warm skin 7 on dark well 1 / shadow 5!)
        rct(8, 8, 16, 16, 7)
        rct(9, 23, 14, 2, 6)
        # Hair (y=2..8 -> rust brown 5 on dark well 1!)
        rct(8, 2, 16, 5, 5)
        rct(7, 5, 18, 4, 5)
        rct(7, 9, 2, 5, 5)
        rct(23, 9, 2, 5, 5)
        # Eyes (y=12 = white sclera highlight 15 on skin 7; y=13..14 = dark moving pupils 1 on skin 7 -> 2 colors/row!)
        pdx = -1 if expr == 1 else (1 if expr == 2 else 0)
        rct(10, 12, 4, 1, 15)
        rct(18, 12, 4, 1, 15)
        rct(11 + pdx, 13, 2, 2, 1)
        rct(19 + pdx, 13, 2, 2, 1)
        # Nose bridge (y=15..17)
        rct(15, 15, 2, 3, 5)
        # Mouth (y=19..21)
        if expr == 3:       # Evil Grin!
            rct(11, 19, 10, 3, 15)
            rct(11, 19, 10, 1, 1)
        elif expr == 4:     # Pain + Blood!
            rct(11, 19, 10, 3, 9)
            rct(12, 20, 8, 1, 15)
            rct(9, 7, 3, 4, 9)      # Blood brow
            rct(20, 15, 3, 5, 9)    # Blood cheek
        else:               # Determined Marine
            rct(12, 20, 8, 2, 5)

        for ty in range(4):
            for tx in range(4):
                grid = [img[ty * 8 + ly][tx * 8:tx * 8 + 8] for ly in range(8)]
                pgt, ct = pixels_8x8_to_tile(grid)
                dg_pgt.extend(pgt)
                dg_ct.extend(ct)

    with open(os.path.join(OUT_DIR, "doomguy5_pgt.bin"), "wb") as f:
        f.write(dg_pgt)
    with open(os.path.join(OUT_DIR, "doomguy5_ct.bin"), "wb") as f:
        f.write(dg_ct)
    print(f"  Bank 2 Frame + 5 Multi-Color DOOMGUY Portraits: {len(f_pgt)*2 + len(dg_pgt)*2}B")


def encode_sp16(grid_16x16):
    """
    Encode a 16x16 multi-color sprite into 2 V9938 Sprite Mode 2 layers (Front + Back)!
    Each row y=0..15 can have up to 2 non-zero colors:
      Front layer = accent/highlight color (drawn on top!), Back layer = base body color!
    Returns ((front_spg32, front_sct16), (back_spg32, back_sct16)).
    """
    f_bits = [0] * 16
    b_bits = [0] * 16
    f_col = [0] * 16
    b_col = [0] * 16
    for y in range(16):
        row = grid_16x16[y]
        nz = [c for c in row if c != 0]
        if not nz:
            continue
        # Count frequencies: most frequent = Back body, 2nd (or brightest) = Front detail!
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
        # MSX 16x16 sprite pattern order: Top-Left (0..7), Bot-Left (8..15), Top-Right (16..23), Bot-Right (24..31)!
        out = bytearray(32)
        for y in range(16):
            out[y] = (bits16[y] >> 8) & 0xFF
            out[16 + y] = bits16[y] & 0xFF
        return bytes(out)

    return (pack_spg(f_bits), bytes(f_col)), (pack_spg(b_bits), bytes(b_col))


def build_sprite_mode2_atlas():
    """
    Build ALL V9938 Sprite Mode 2 16x16 multi-color patterns (SPG) & per-scanline color tables (SCT)!
    Pattern Index Map (each 16x16 sprite uses 4 pattern IDs: idx*4):
      0     : Crosshair (single layer, dynamically colored Cyan 15 or Red 9!)
      1, 2  : Muzzle Flash (Front White/Gold, Back Hell Red)
      3..10 : Weapon 0 Pistol   (2x2 quadrants x 2 layers = 8 sprites!)
      11..18: Weapon 1 Shotgun  (2x2 quadrants x 2 layers = 8 sprites!)
      19..26: Weapon 2 Chaingun (2x2 quadrants x 2 layers = 8 sprites!)
      27, 28: Thing 0 Cyber-Imp Idle
      29, 30: Thing 1 Cyber-Imp Charging Fireball!
      31, 32: Thing 2 Toxic Nukage Barrel
      33, 34: Thing 3 Explosion FX
      35, 36: Thing 4 Medkit
      37, 38: Thing 5 Shotgun Shell Box
      39, 40: Thing 6 Red Keycard
      41, 42: Thing 7 Imp Fireball
    Total = 43 x 16x16 sprites (<= 64 max in 2KB SPG)!
    """
    spg = bytearray()
    sct = bytearray()

    def add_single(bits16, col16):
        out = bytearray(32)
        for y in range(16):
            out[y] = (bits16[y] >> 8) & 0xFF
            out[16 + y] = bits16[y] & 0xFF
        spg.extend(out)
        sct.extend(bytes(col16))

    def add_2layer(grid16):
        (f_p, f_c), (b_p, b_c) = encode_sp16(grid16)
        spg.extend(f_p)
        sct.extend(f_c)
        spg.extend(b_p)
        sct.extend(b_c)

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

    # 0: Crisp Crosshair (16x16 centered at (8,8))
    xh = [0] * 16
    xh[4] = 0x0180; xh[5] = 0x0180; xh[6] = 0x0180
    xh[7] = 0x0E70; xh[8] = 0x0E70
    xh[9] = 0x0180; xh[10] = 0x0180; xh[11] = 0x0180
    add_single(xh, [15] * 16)

    # 1, 2: Blazing Muzzle Flash Starburst (16x16)
    g = make_grid()
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            ang = math.atan2(dy, dx)
            r = math.hypot(dx, dy) / (1.0 + 0.45 * math.cos(ang * 7.0))
            if r < 2.6:
                g[y][x] = 15
            elif r < 4.8:
                g[y][x] = 10
            elif r < 6.4:
                g[y][x] = 9
    add_2layer(g)

    # Helper: Add 32x32 2-layer weapon (TL Front/Back, TR Front/Back, BL Front/Back, BR Front/Back!)
    def add_weapon32(w32):
        for qy in (0, 16):
            for qx in (0, 16):
                sub = [w32[qy + y][qx:qx + 16] for y in range(16)]
                add_2layer(sub)

    # Weapon 0 (3..10): UAC Pistol (32x32)
    w = make_grid(32, 32)
    grect(w, 12, 5, 8, 17, 3)       # Steel slide
    grect(w, 14, 5, 4, 15, 4)       # Top highlight
    grect(w, 15, 4, 2, 2, 10)       # Amber sight
    grect(w, 11, 20, 10, 12, 5)     # Armored glove grip
    grect(w, 13, 21, 6, 11, 6)
    add_weapon32(w)

    # Weapon 1 (11..18): Iconic DOOM Pump Shotgun (32x32)
    w = make_grid(32, 32)
    for y in range(2, 32):
        hw = 3 + (y * 8) // 30
        for x in range(16 - hw, 16 + hw):
            dx = abs(x - 16)
            if y < 16:
                c = 4 if dx <= 1 else (3 if dx <= 2 else 2)
                if y in (3, 4) and dx <= 1:
                    c = 10          # Brass bead sight!
            elif y < 23:
                c = 7 if dx <= 2 else (6 if (y & 1) else 5)
            else:
                c = 3 if (dx <= 2 and y < 27) else (8 if dx >= hw - 2 else 5)
            w[y][x] = c
    add_weapon32(w)

    # Weapon 2 (19..26): 6-Barrel Rotary Chaingun (32x32)
    w = make_grid(32, 32)
    for bx in (9, 13, 17, 21):
        grect(w, bx, 4, 3, 16, 2)
        grect(w, bx + 1, 4, 1, 16, 4)
    grect(w, 8, 8, 16, 2, 4)        # Barrel clamp
    grect(w, 8, 16, 16, 3, 10)      # Brass ammo gleam!
    grect(w, 7, 19, 18, 13, 3)      # Heavy steel housing
    grect(w, 11, 21, 10, 4, 9)      # Red motor accent
    grect(w, 12, 25, 8, 7, 4)
    add_weapon32(w)

    # Thing 0 & 1 (27..30): Cyber-Imp Idle & Charging Fireball!
    for charging in (False, True):
        g = make_grid()
        grect(g, 4, 1, 2, 3, 7)     # Horns
        grect(g, 10, 1, 2, 3, 7)
        gellip(g, 7.5, 4.5, 3.2, 2.8, 8)   # Head
        gellip(g, 7.5, 9.5, 4.2, 3.5, 5)   # Torso
        grect(g, 6, 8, 4, 3, 8)            # Crimson chest
        grect(g, 4, 12, 3, 4, 5)           # Legs
        grect(g, 9, 12, 3, 4, 5)
        if charging:
            grect(g, 1, 4, 3, 4, 10)       # Glowing Fireball Claws!
            grect(g, 12, 4, 3, 4, 10)
            g[5][2] = 15; g[5][13] = 15
        else:
            grect(g, 2, 7, 2, 5, 5)
            grect(g, 12, 7, 2, 5, 5)
        g[4][6] = 10; g[4][9] = 10         # Glowing eyes!
        grect(g, 6, 6, 4, 1, 15)           # White fangs!
        add_2layer(g)

    # Thing 2 (31..32): Toxic Nukage Barrel!
    g = make_grid()
    for y in range(3, 15):
        for x in range(3, 13):
            c = 4 if x in (5, 6) else (3 if x <= 10 else 2)
            if y in (3, 7, 11, 14):
                c = 1
            g[y][x] = c
    gellip(g, 7.5, 3.0, 4.2, 1.6, 12)      # Glowing toxic acid top!
    g[2][6] = 15; g[2][7] = 15
    add_2layer(g)

    # Thing 3 (33..34): Explosion FX!
    g = make_grid()
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5) / (1.0 + 0.28 * math.sin(math.atan2(y - 7.5, x - 7.5) * 6.0))
            if r < 2.6:
                g[y][x] = 15
            elif r < 4.5:
                g[y][x] = 10
            elif r < 6.8:
                g[y][x] = 9
    add_2layer(g)

    # Thing 4 (35..36): Medkit!
    g = make_grid()
    grect(g, 6, 4, 4, 2, 3)         # Handle
    grect(g, 2, 6, 12, 9, 15)       # Crisp White Box
    grect(g, 7, 8, 2, 5, 9)         # Bold Red Cross!
    grect(g, 5, 10, 6, 1, 9)
    add_2layer(g)

    # Thing 5 (37..38): Shotgun Shell Box!
    g = make_grid()
    grect(g, 2, 7, 12, 8, 6)        # Tan Crate
    grect(g, 2, 7, 12, 2, 7)        # Highlight lid
    for sx in (4, 7, 10):
        grect(g, sx, 10, 2, 4, 9)   # Red Shotgun Shells!
        grect(g, sx, 9, 2, 1, 10)   # Brass Caps!
    add_2layer(g)

    # Thing 6 (39..40): Red Keycard!
    g = make_grid()
    grect(g, 2, 5, 12, 8, 9)        # Bright Hell Red Card
    grect(g, 2, 7, 12, 2, 15)       # White Magnetic Stripe
    grect(g, 10, 10, 2, 2, 10)      # Gold Chip
    add_2layer(g)

    # Thing 7 (41..42): Imp Fireball!
    g = make_grid()
    gellip(g, 7.5, 7.5, 5.2, 5.2, 9)
    gellip(g, 7.5, 7.5, 3.2, 3.2, 10)
    gellip(g, 7.5, 7.5, 1.5, 1.5, 15)
    add_2layer(g)

    assert len(spg) == 43 * 32
    assert len(sct) == 43 * 16
    with open(os.path.join(OUT_DIR, "spg_sc4.bin"), "wb") as f:
        f.write(spg)
    with open(os.path.join(OUT_DIR, "sct_sc4.bin"), "wb") as f:
        f.write(sct)
    print(f"  Sprite Mode 2 Atlas (43 x 16x16 multi-color patterns): SPG={len(spg)}B, SCT={len(sct)}B")


def copy_shared():
    for fn in ("e1m1_map256.bin", "font4x8.bin"):
        shutil.copy2(os.path.join(V3_DIR, fn), os.path.join(OUT_DIR, fn))


if __name__ == "__main__":
    build_palette_and_luts()
    build_bank0_and_bank1()
    build_bank2_stbar_and_doomguy()
    build_sprite_mode2_atlas()
    copy_shared()
    print("Generated ALL MSX2 SCREEN 4 DOOM assets cleanly in", OUT_DIR)
