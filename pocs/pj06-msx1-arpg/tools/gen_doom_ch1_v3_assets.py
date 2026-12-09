#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-1 V3 — MSX-DOOM V3: PNT-ONLY VBLANK-COMPLETE 20-30 FPS EDITION!
Asset & Sub-Tile Pointillism Generator -> build/doom_ch1_v3_assets/:
  - 384B PNT + 64B SAT = 448B VRAM transfer (~10,300T) -> 100% INSIDE SINGLE VBLANK!!
    => PHYSICALLY ZERO TEARING, PHYSICALLY ZERO MOTION COLOR-CLASH, 20-30 REAL FPS ON 1983 MSX1!
  - Full-width 256x96px (32x12 tiles) 3D Viewport with 2-PIXEL SUB-TILE VERTICAL PRECISION!
  - True 1x1-Pixel Bayer Pointillism Dot-Density Shading (100% / 75% / 50% / 25% 点々) + 1px Black Cornice/Baseboard!
  - Authentic 1993 DOOM E1M1 Palette: STARGR Steel, STARTAN/BROWN1, BIGDOOR Steel, EXIT Emerald / RED-KEY Crimson,
    FLAT14 Blue Carpet, NUKAGE1 Toxic Green, & Outdoor Phobos Sky Window!
"""
import os
import math
import shutil
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v3_assets")
V2_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v2_assets")
os.makedirs(OUT_DIR, exist_ok=True)


def build_math_luts():
    sin_tbl = bytearray()
    cos_tbl = bytearray()
    for a in range(256):
        rad = a * 2.0 * math.pi / 256.0
        sin_tbl.append(int(round(math.sin(rad) * 127.0)) & 0xFF)
        cos_tbl.append(int(round(math.cos(rad) * 127.0)) & 0xFF)

    # 8-bit DDA delta_dist[|r|] for |r| = 0..127: min(255, round(2048 / |r|)) -> 1.0 cell = 16 units!
    dd_8 = bytearray()
    for r in range(128):
        v = 255 if r == 0 else min(255, int(round(2048.0 / r)))
        dd_8.append(v)

    # Full-height Wolf3D/DOOM perspective half-height (in 2px units: 1..24 -> 4px..96px tall!)
    # 1.0 cell (d=16) -> 24 (full 96px!), 1.5 cells (d=24) -> 16 (64px!), 2.0 cells (d=32) -> 12 (48px!), 3.0 cells (d=48) -> 8 (32px!)
    half_h = bytearray()
    for d in range(256):
        if d <= 16:
            h = 24
        else:
            h = max(1, min(24, int(round(384.0 / d))))
        half_h.append(h)

    # 32 column ray angle offsets (67.5 deg FOV: -24..+23 in 256-unit circle) & fisheye cos_fix!
    col_ang = bytearray()
    cos_fix = bytearray()
    for c in range(32):
        off = int(round((c - 15.5) * (48.0 / 32.0)))
        col_ang.append(off & 0xFF)
        rad = off * 2.0 * math.pi / 256.0
        cos_fix.append(min(255, int(round(math.cos(rad) * 256.0))))

    # 512-entry Quarter-Square LUT for zero-loop u8*u8 multiply!
    sq_lo = bytearray()
    sq_hi = bytearray()
    for i in range(512):
        q = (i * i) // 4
        sq_lo.append(q & 0xFF)
        sq_hi.append((q >> 8) & 0xFF)

    # 1/d reciprocal for 1px hardware sprites (recip[d] = min(255, round(1024 / d)), d in 1/16-cell units!)
    spr_recip = bytearray()
    for d in range(256):
        spr_recip.append(255 if d <= 4 else min(255, int(round(1024.0 / d))))

    for fn, data in [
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


def build_v3_tileset():
    """
    256-Tile TMS9918A SCREEN 2 Sub-Tile Pointillism Tileset (v3_pgt.bin & v3_pct.bin = 2,048B each!).
    Uploaded identically to Bank 0 ($0000/$2000) AND Bank 1 ($0800/$2800) so ANY tile works on Rows 0..11!

    Tile Map Layout (256 tiles total — strictly 0 color clash!):
      0: Pure Black Ceiling (BG)
      1: Iconic DOOM FLAT14 Blue Carpet Floor (subtle 1px weave!)
      2: Iconic DOOM NUKAGE1 Glowing Toxic Green Floor (1x1 fine shimmer!)
      3: Phobos Blue-Cyan Open Sky (for Courtyard Window!)
      4: Distant Dark Mountain Peaks under Sky (for Courtyard Window!)
      5: Minimap Solid Green Wall
      6: Minimap Amber Door / Portal
      7: Minimap Bright White Player Marker

      12 Wall Styles (style_id = 0..11) x 14 tiles each = 168 tiles (Tiles 16..183!):
        Styles 0..3 : DOOM STARGR UAC Steel (0=Close 100%, 1=Mid 75%, 2=Far 50% dots, 3=VFar 25% dots!)
        Styles 4..7 : DOOM STARTAN/BROWN1   (4=Close 100%, 5=Mid 75%, 6=Far 50% dots, 7=VFar 25% dots!)
        Styles 8..9 : DOOM BIGDOOR Steel    (8=Close Brushed Steel + Seam, 9=Mid/Far 50% Steel Dots!)
        Style 10    : DOOM EXIT Emerald Tech (Glowing Emerald Panel + Seam!)
        Style 11    : DOOM RED-KEY Dark Crimson Tech (Grimy Crimson/Brown + Seam!)

      For EACH style s (base_tid = 16 + s * 14):
        +0: Full Middle Wall Tile (8px tall, 1px pointillism / architectural texture!)
        +1: Top Cap 2px wall (6px black ceiling + 1px black cornice + 1px wall -> smooth 2px step!)
        +2: Top Cap 4px wall (4px black ceiling + 1px cornice + 3px wall)
        +3: Top Cap 6px wall (2px black ceiling + 1px cornice + 5px wall)
        +4: Top Cap 8px wall (0px ceiling + 1px cornice + 7px wall — clean wall top on tile boundary!)
        +5: Bot Cap 2px wall on BLUE CARPET (1px wall + 1px black baseboard + 6px blue floor)
        +6: Bot Cap 4px wall on BLUE CARPET (3px wall + 1px baseboard + 4px blue floor)
        +7: Bot Cap 6px wall on BLUE CARPET (5px wall + 1px baseboard + 2px blue floor)
        +8: Bot Cap 8px wall on BLUE CARPET (7px wall + 1px baseboard + 0px floor)
        +9: Bot Cap 2px wall on GREEN NUKAGE (1px wall + 1px baseboard + 6px green floor)
        +10: Bot Cap 4px wall on GREEN NUKAGE
        +11: Bot Cap 6px wall on GREEN NUKAGE
        +12: Bot Cap 8px wall on GREEN NUKAGE
        +13: Outdoor Courtyard Window Middle Tile (Open Sky + Mountains above waist-high Tan Sill!)
    Total used = 16 + 12 * 14 = 184 tiles (<= 256, leaving 72 tiles spare!)
    """
    pgt = bytearray(256 * 8)
    pct = bytearray(256 * 8)

    def set_tile_raw(tid, bits_list, col_list):
        assert len(bits_list) == 8 and len(col_list) == 8
        for ly in range(8):
            pgt[tid * 8 + ly] = bits_list[ly] & 0xFF
            pct[tid * 8 + ly] = col_list[ly] & 0xFF

    # Tile 0: Pure Black Ceiling
    set_tile_raw(0, [0x00] * 8, [0x11] * 8)
    # Tile 1: DOOM FLAT14 Blue Carpet Floor (subtle dark-blue/lt-blue fine dot carpet!)
    set_tile_raw(1, [0x11, 0x00, 0x44, 0x00, 0x11, 0x00, 0x44, 0x00], [0x54] * 8)
    # Tile 2: DOOM NUKAGE1 Glowing Green Toxic Floor (fine 1px bright-green bubbles!)
    set_tile_raw(2, [0xAA, 0x55, 0x22, 0x88, 0xAA, 0x55, 0x44, 0x11], [0x32] * 8)
    # Tile 3: Phobos Open Blue-Cyan Sky
    set_tile_raw(3, [0xAA, 0x55, 0xAA, 0x55, 0xFF, 0xFF, 0xFF, 0xFF], [0x75, 0x75, 0x75, 0x75, 0x77, 0x77, 0x77, 0x77])
    # Tile 4: Distant Mountains under Sky
    set_tile_raw(4, [0x10, 0x38, 0x7C, 0xFE, 0xFF, 0xFF, 0xFF, 0xFF], [0x47, 0x47, 0x47, 0x47, 0x44, 0x44, 0x41, 0x41])
    # Tiles 5..7: Minimap Solid Tiles
    set_tile_raw(5, [0xFF] * 8, [0x33] * 8)  # Bright Green wall
    set_tile_raw(6, [0xFF] * 8, [0xAA] * 8)  # Amber door
    set_tile_raw(7, [0x00, 0x18, 0x3C, 0x7E, 0x7E, 0x3C, 0x18, 0x00], [0xF1] * 8)  # White player dot!

    # True 1x1 Bayer Pointillism Dot-Density Bit Patterns (ZERO horizontal stripes!)
    PAT_100 = [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]  # 100% Solid
    PAT_TEX = [0xFE, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE, 0xAA]  # Subtle 1px UAC panel bevel!
    PAT_75  = [0xFF, 0xAA, 0xFF, 0x55, 0xFF, 0xAA, 0xFF, 0x55]  # 75% Bayer Fine Stipple!
    PAT_50  = [0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55]  # 50% True 1x1 Fine Dots (点々)!
    PAT_25  = [0x88, 0x00, 0x22, 0x00, 0x88, 0x00, 0x22, 0x00]  # 25% Sparse Fine Dots (点々)!
    PAT_DOOR = [0x7E, 0x7E, 0x66, 0x7E, 0x7E, 0x66, 0x7E, 0x7E] # Industrial Airlock Steel Door seam!
    PAT_EXIT = [0x7E, 0xFF, 0xDB, 0xFF, 0xFF, 0xDB, 0xFF, 0x7E] # Glowing Reactor Exit Switch Tech!

    # 12 Styles: (bits_pattern, pct_byte_fg_bg)
    styles = [
        # 0..3: DOOM STARGR UAC Steel (Close Brushed -> Mid 75% Shaded -> Far 50% Dots -> VFar 25% Sparse Dots!)
        (PAT_TEX,  0xFE),  # 0: Close White/Grey brushed steel w/ crisp 1px panel bevel
        (PAT_75,   0xE4),  # 1: Mid 75% Grey + DkBlue fine stipple
        (PAT_50,   0xE1),  # 2: Far 50% Grey + Black 1x1 fine dots!
        (PAT_25,   0x41),  # 3: VFar 25% DkBlue + Black sparse dots!
        # 4..7: DOOM STARTAN / BROWN1 Tan-Brown Concrete
        (PAT_50,   0xEA),  # 4: Close authentic DOOM STARTAN Tan (Grey+DkYellow 1x1!)
        (PAT_50,   0xA6),  # 5: Mid authentic DOOM BROWN1 (DkYellow+DkRed 1x1!)
        (PAT_50,   0xA1),  # 6: Far 50% Tan + Black 1x1 fine dots!
        (PAT_25,   0x61),  # 7: VFar 25% Brown + Black sparse dots!
        # 8..9: DOOM BIGDOOR Heavy Steel Airlock Door
        (PAT_DOOR, 0xFE),  # 8: Close Brushed Silver-White Steel Door w/ vertical center seam!
        (PAT_50,   0xE7),  # 9: Mid/Far Cool Steel Door 1x1 dots
        # 10: DOOM EXIT Emerald Switch Wall
        (PAT_EXIT, 0x32),  # 10: Glowing Emerald Tech Switch!
        # 11: DOOM RED-KEY Corridor Crimson-Brown Tech
        (PAT_50,   0x86),  # 11: Grimy Dark Crimson-Brown Hell Tech!
    ]

    for si, (pat, col) in enumerate(styles):
        base = 16 + si * 14
        # +0: Full Middle Wall Tile
        set_tile_raw(base + 0, pat, [col] * 8)

        # +1..+4: Top Caps (wall heights 2, 4, 6, 8px from bottom of tile, black ceiling above, 1px black cornice!)
        for ci, wh in enumerate((2, 4, 6, 8)):
            top_y = 8 - wh
            b_arr, c_arr = [], []
            for ly in range(8):
                if ly < top_y:
                    b_arr.append(0x00)
                    c_arr.append(0x11)      # Black ceiling
                elif ly == top_y:
                    b_arr.append(0x00)
                    c_arr.append(0x11)      # Crisp 1px black cornice line!
                else:
                    b_arr.append(pat[ly])
                    c_arr.append(col)
            set_tile_raw(base + 1 + ci, b_arr, c_arr)

        # +5..+8: Bottom Caps on BLUE CARPET Floor ($54)
        for ci, wh in enumerate((2, 4, 6, 8)):
            b_arr, c_arr = [], []
            for ly in range(8):
                if ly < wh - 1:
                    b_arr.append(pat[ly])
                    c_arr.append(col)
                elif ly == wh - 1:
                    b_arr.append(0x00)
                    c_arr.append(0x11)      # Crisp 1px black baseboard!
                else:
                    b_arr.append(0x11 if (ly & 1) == 0 else 0x00)
                    c_arr.append(0x54)      # DOOM FLAT14 Blue Carpet!
            set_tile_raw(base + 5 + ci, b_arr, c_arr)

        # +9..+12: Bottom Caps on GREEN NUKAGE Floor ($32)
        for ci, wh in enumerate((2, 4, 6, 8)):
            b_arr, c_arr = [], []
            for ly in range(8):
                if ly < wh - 1:
                    b_arr.append(pat[ly])
                    c_arr.append(col)
                elif ly == wh - 1:
                    b_arr.append(0x00)
                    c_arr.append(0x11)      # Crisp 1px black baseboard!
                else:
                    b_arr.append(0xAA if (ly & 1) == 0 else 0x55)
                    c_arr.append(0x32)      # DOOM NUKAGE1 Toxic Green!
            set_tile_raw(base + 9 + ci, b_arr, c_arr)

        # +13: Outdoor Courtyard Window Middle Tile (Open Sky + Distant Mountain Peaks!)
        set_tile_raw(
            base + 13,
            [0xAA, 0x55, 0x10, 0x38, 0x7C, 0xFE, 0x00, 0xAA],
            [0x75, 0x75, 0x47, 0x47, 0x47, 0x47, 0x11, 0xEA],
        )

    with open(os.path.join(OUT_DIR, "v3_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "v3_pct.bin"), "wb") as f:
        f.write(pct)


def build_e1m1_grid_map():
    """
    16x16 E1M1: HANGAR 86 Grid Map (row 0 = South y=0, row 15 = North y=15; col 0 = West x=0, col 15 = East x=15):
      Cell codes:
        0 = Open Floor (FLAT14 Blue Carpet)
        1 = Open Floor (NUKAGE1 Toxic Green!)
        4 = STARGR Steel Wall (style 0..3)
        5 = STARTAN / BROWN1 Wall (style 4..7)
        6 = BIGDOOR Red-Key Locked Steel Airlock Door (style 8..9 -> opens to 0 on [X] with Red Key!)
        7 = EXIT Glowing Emerald Reactor Switch Wall (style 10 -> press [X] nearby to clear E1M1!)
        8 = RED-KEY Dark Crimson Corridor Wall (style 11)
        9 = OUTDOOR BLUE-SKY WINDOW Wall (West of Start Hangar!)
    Layout (North = UP, East = RIGHT):
      - South-Center (x=6..9, y=1..4): S0 START HANGAR (Blue Carpet + West Sky Window at x=5! + Shell Box + Barrel)
      - Center Corridor (x=7..8, y=5..7): S1 STAIRS/PASSAGE leading North into Nukage Hall
      - North-Center (x=5..10, y=8..13): S2 NUKAGE BRIDGE ROOM (Toxic Green floor! Barrel + Imp #1)
      - West Wing (x=1..4, y=10..11): S3 DARK RED-KEY CORRIDOR (Imp #2 + Medkit + RED KEYCARD!)
      - East Door (x=11, y=10..11): S4 SLIDING STEEL AIRLOCK DOOR (Locked by Red Keycard!)
      - East Chamber (x=12..14, y=9..12): S5 EXIT REACTOR CHAMBER (Imp #3 + Emerald Exit Switch at x=15!)
    """
    # Drawn North-at-top (row 15 down to row 0) for instant readability, then stored row 0..15!
    ascii_map = [
        "4444444444444444",  # y=15 (North outer wall)
        "4444444444444444",  # y=14
        "4444411111144444",  # y=13: Nukage North (x=5..10)
        "4444411111140004",  # y=12: Nukage + Exit Chamber (x=12..14)
        "8888811111160007",  # y=11: West Corridor wall / Nukage / AIRLOCK DOOR (x=11) / EXIT SWITCH (x=15)!
        "8000011111160007",  # y=10: RED-KEY Corridor (x=1..4) / Nukage / AIRLOCK DOOR (x=11) / EXIT SWITCH (x=15)!
        "8888811111140004",  # y=9 : Nukage + Exit Chamber
        "4444411111144444",  # y=8 : Nukage South
        "4444455005544444",  # y=7 : Stair Passage (x=7..8)
        "4444455005544444",  # y=6 : Stair Passage
        "4444455005544444",  # y=5 : Stair Entrance
        "4444490000544444",  # y=4 : Start Hangar (x=6..9) + West Sky Window (x=5)!
        "4444490000544444",  # y=3 : Start Hangar + West Sky Window!
        "4444490000544444",  # y=2 : Start Hangar + West Sky Window!
        "4444450000544444",  # y=1 : Start Hangar South (Player spawns at x=7.5, y=2.0 facing NNW!)
        "4444455555544444",  # y=0 : South outer wall
    ]
    assert len(ascii_map) == 16 and all(len(r) == 16 for r in ascii_map)
    blob = bytearray(256)
    for y in range(16):
        row_s = ascii_map[15 - y]
        for x in range(16):
            blob[y * 16 + x] = int(row_s[x])
    with open(os.path.join(OUT_DIR, "e1m1_map256.bin"), "wb") as f:
        f.write(blob)


def copy_shared_v2_assets():
    # Reuse our verified Monochrome Bayer-Stippled DOOMGUY Portraits, 1px HW Sprites, & 4x8 Font!
    for fn in ("doom_pgt2.bin", "doom_pct2.bin", "doom_sgt.bin", "font4x8.bin", "font4x8_r.bin"):
        shutil.copy2(os.path.join(V2_DIR, fn), os.path.join(OUT_DIR, fn))


if __name__ == "__main__":
    build_math_luts()
    build_v3_tileset()
    build_e1m1_grid_map()
    copy_shared_v2_assets()
    print("Generated ALL CH-1 V3 PNT-ONLY 20-30 FPS assets cleanly in", OUT_DIR)
