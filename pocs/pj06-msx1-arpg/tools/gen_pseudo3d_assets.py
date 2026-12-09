#!/usr/bin/env python3
"""
PJ06 #8 Pseudo-3D (Space Harrier & OutRun/F-Zero) MSX1 SCREEN 2 Asset Generator — Rev 2
Rev 2 Upgrades based on playtest feedback:
  1) Space Harrier 8x8:
     - Calm, wide Sega-style radial checkerboard (horizon moire smoothed into clean Z-bands!)
     - 8x16 tall humanoid Harrier hero (2 stacked 8x8 sprites: white torso + red jet-boots/running legs!)
  2) OutRun 8x8:
     - Lush 64-col scrolling Coconut Beach scenic panorama (cumulus clouds, sunset sun,
       coastal mountains, beach resort skyline, sparkling ocean + sailboats, sandy shoreline!)
     - Pixel-continuous diagonal road-edge tiles (Delta=0, +/-1, +/-2 tiles -> ZERO jagged stair-steps!)
     - Natural coastal sandy beach shoulder + tropical grass (NO garish red/white F1 racing curbs!)
"""
import os, math

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "p3d_assets")
os.makedirs(OUT_DIR, exist_ok=True)

def bits_from_art(rows):
    out = bytearray()
    for r in rows:
        b = 0
        for i, ch in enumerate(r[:8]):
            if ch != '.':
                b |= (0x80 >> i)
        out.append(b)
    return bytes(out)

def build_harrier_assets():
    # --- Bank 0 (Sky + Distant Mountains + Horizon): tiles 0..15 ---
    pgt0 = bytearray(256)
    pct0 = bytearray(256)
    def set_t0(tid, art, cols):
        pgt0[tid*8:(tid+1)*8] = bits_from_art(art)
        pct0[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    set_t0(0, ["........"]*8, 0x44)  # Deep Fantasy Zone blue sky
    set_t0(1, ["........"]*8, 0x55)  # Mid sky blue
    set_t0(2, [
        "........",
        "....#...",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], 0xF4)  # Star in deep sky
    set_t0(3, [
        "........",
        "........",
        "........",
        "........",
        "....##..",
        "...####.",
        "..######",
        "########",
    ], [0x55,0x55,0x55,0x55,0xD5,0xD5,0x45,0x45])  # Distant purple peak
    set_t0(4, [
        "........",
        "........",
        "...##...",
        "..####..",
        ".######.",
        "########",
        "########",
        "########",
    ], [0x55,0x55,0x75,0x75,0x55,0x45,0x45,0x44])  # Tall cyan-capped peak
    set_t0(5, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "########",
        "########",
        "########",
    ], [0x55,0x55,0x55,0x55,0x55,0x75,0x35,0x25])  # Horizon ridge glow

    # --- Bank 1 (CALM, WIDE PERSPECTIVE RADIAL CHECKERBOARD: 64 tiles = 512B) ---
    # Horizon smoothing: top 14 scanlines (y=0..13) use clean solid horizontal Z-bands (ZERO moire!),
    # and y=14..63 use 2.5x wider bold arcade squares so the eye tracks depth comfortably!
    pgt1 = bytearray(512)
    pan_pnts = bytearray()

    def calc_tile_bits(r, c, pan_px):
        rows_b = bytearray(8)
        for ly in range(8):
            y = r * 8 + ly
            if y < 14:
                # Smooth horizon band — no noisy 1px horizontal moire!
                rows_b[ly] = 0xFF
                continue
            z = 90.0 / (y + 22.0)
            b = 0
            for lx in range(8):
                px = c * 8 + lx
                wx = (px - 128.0) * z * 0.022 + pan_px * 0.024
                if (int(math.floor(wx)) & 1) == 0:
                    b |= (0x80 >> lx)
            rows_b[ly] = b
        return bytes(rows_b)

    def hamming8(a, b):
        return sum(bin(x ^ y).count("1") for x, y in zip(a, b))

    row_palettes = []
    for r in range(8):
        all_t = {}
        for pan in (-24, -12, 0, 12, 24):
            for c in range(32):
                tb = calc_tile_bits(r, c, pan)
                all_t[tb] = all_t.get(tb, 0) + 1
        chosen = [bytes([0xFF]*8), bytes([0x00]*8)]
        for tb, _cnt in sorted(all_t.items(), key=lambda kv: -kv[1]):
            if tb not in chosen:
                chosen.append(tb)
            if len(chosen) == 8:
                break
        while len(chosen) < 8:
            chosen.append(bytes([0x00]*8))
        row_palettes.append(chosen)
        for idx, tb in enumerate(chosen):
            tid = r * 8 + idx
            pgt1[tid*8:(tid+1)*8] = tb

    for pan in (-28, -20, -12, -4, 4, 12, 20, 28):
        for r in range(8):
            pal = row_palettes[r]
            for c in range(32):
                tb = calc_tile_bits(r, c, pan)
                best_i = min(range(8), key=lambda i: hamming8(tb, pal[i]))
                pan_pnts.append(r * 8 + best_i)

    # 8 Z-scroll frames of 512B PCT1 (calm, thick perspective Z-bands: ~5 visible bands!)
    pct1_frames = bytearray()
    for zph in range(8):
        frame_pct = bytearray(512)
        for r in range(8):
            for ly in range(8):
                y = r * 8 + ly
                z_val = 115.0 / (y + 22.0)
                band = int(math.floor(z_val + zph * 0.25)) & 1
                col = 0x3C if band == 0 else 0xC3  # Light Green / Dark Green
                for idx in range(8):
                    tid = r * 8 + idx
                    frame_pct[tid*8 + ly] = col
        pct1_frames.extend(frame_pct)

    # --- 3D Scaling Sprites + 8x16 Tall Humanoid Harrier Hero (2 stacked 8x8 sprites!) ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: Harrier Upper Torso (Center: head, shoulders, white flight suit + plasma cannon)
    set_spr(0, [
        "...##...",
        "..####..",
        "..####..",
        ".######.",
        "###..###",
        ".######.",
        "..####..",
        "..####..",
    ])
    # 1: Harrier Upper Torso (Banked tilt when moving left/right)
    set_spr(1, [
        "..##....",
        ".####...",
        ".####...",
        "######..",
        "##..###.",
        ".######.",
        "..####..",
        "..####..",
    ])
    # 2..4: Player Plasma Shot (Near, Mid, Far)
    set_spr(2, [
        "........",
        "..####..",
        ".######.",
        ".##..##.",
        ".######.",
        "..####..",
        "........",
        "........",
    ])
    set_spr(3, [
        "........",
        "........",
        "..####..",
        "..####..",
        "..####..",
        "........",
        "........",
        "........",
    ])
    set_spr(4, [
        "........",
        "........",
        "...##...",
        "...##...",
        "........",
        "........",
        "........",
        "........",
    ])
    # 5..8: 3D Scaling Enemy Saucer (4 tiers)
    set_spr(5, [
        "........",
        "........",
        "...##...",
        "..####..",
        "........",
        "........",
        "........",
        "........",
    ])
    set_spr(6, [
        "........",
        "...##...",
        ".######.",
        "..####..",
        "........",
        "........",
        "........",
        "........",
    ])
    set_spr(7, [
        "........",
        "..####..",
        ".##..##.",
        "########",
        ".######.",
        "..#..#..",
        "........",
        "........",
    ])
    set_spr(8, [
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        "########",
        ".######.",
        ".#.##.#.",
        "#......#",
    ])
    # 9..12: 3D Scaling Ground Obelisk (4 tiers)
    set_spr(9, [
        "........",
        "........",
        "........",
        "...##...",
        "...##...",
        "..####..",
        "........",
        "........",
    ])
    set_spr(10, [
        "........",
        "........",
        "..####..",
        "...##...",
        "...##...",
        "...##...",
        "..####..",
        "........",
    ])
    set_spr(11, [
        "........",
        "..####..",
        "..####..",
        "..#..#..",
        "..####..",
        "..####..",
        ".######.",
        "........",
    ])
    set_spr(12, [
        ".######.",
        "########",
        "##.##.##",
        "##.##.##",
        "########",
        "##.##.##",
        "########",
        "########",
    ])
    # 13: Explosion Burst
    set_spr(13, [
        "#..#..#.",
        ".#.#.#..",
        "..###...",
        "#######.",
        "..###...",
        ".#.#.#..",
        "#..#..#.",
        "........",
    ])
    # 14: Harrier Lower Body (Flying jet-boots tucked — Red flight pants!)
    set_spr(14, [
        "..####..",
        "..####..",
        "..#..#..",
        "..#..#..",
        ".##..##.",
        ".##..##.",
        "..#..#..",
        "........",
    ])
    # 15: Harrier Lower Body (Running stride A near ground)
    set_spr(15, [
        "..####..",
        "..####..",
        ".##..#..",
        ".##...#.",
        "##....##",
        ".#......",
        "........",
        "........",
    ])
    # 16: Harrier Lower Body (Running stride B near ground)
    set_spr(16, [
        "..####..",
        "..####..",
        "..#..##.",
        ".#...##.",
        "##....##",
        "......#.",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "harrier_pgt0.bin"), "wb") as f: f.write(pgt0)
    with open(os.path.join(OUT_DIR, "harrier_pct0.bin"), "wb") as f: f.write(pct0)
    with open(os.path.join(OUT_DIR, "harrier_pgt1.bin"), "wb") as f: f.write(pgt1)
    with open(os.path.join(OUT_DIR, "harrier_pct1_frames.bin"), "wb") as f: f.write(pct1_frames)
    with open(os.path.join(OUT_DIR, "harrier_pan_pnts.bin"), "wb") as f: f.write(pan_pnts)
    with open(os.path.join(OUT_DIR, "harrier_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Generated Space Harrier Rev 2 assets (calm wide checker + 8x16 hero)")

def build_outrun_assets():
    # --- Bank 0 (Rich Coconut Beach Coastal Panorama: tiles 0..15 + 64x8 wrapping panorama!) ---
    pgt0 = bytearray(256)
    pct0 = bytearray(256)
    def set_t0(tid, art, cols):
        pgt0[tid*8:(tid+1)*8] = bits_from_art(art)
        pct0[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    set_t0(0, ["........"]*8, 0x44)  # 0: Deep tropical blue sky
    set_t0(1, ["........"]*8, 0x55)  # 1: Bright azure mid sky
    set_t0(2, ["........"]*8, 0x77)  # 2: Turquoise ocean
    # 3: Warm tropical sun
    set_t0(3, [
        "........",
        "..####..",
        ".######.",
        "########",
        "########",
        ".######.",
        "..####..",
        "........",
    ], [0x55,0xB5,0xB5,0xA5,0x95,0x95,0x85,0x55])
    # 4: White beachside resort tower & palms
    set_t0(4, [
        "........",
        "..####..",
        "..#..#..",
        "..####..",
        ".##..##.",
        ".######.",
        "########",
        "########",
    ], [0x55,0xF5,0xF5,0xF5,0xE5,0xE5,0x75,0x77])
    # 5: Golden sandy beach shoreline
    set_t0(5, [
        "........",
        "........",
        "........",
        "........",
        ".##..##.",
        "########",
        "########",
        "########",
    ], [0x77,0x77,0x77,0x77,0xF7,0xB7,0xBA,0xAA])
    # 6: Cumulus cloud Left (on sky blue $5)
    set_t0(6, [
        "........",
        "........",
        ".....###",
        "...#####",
        "..######",
        ".#######",
        "########",
        "........",
    ], 0xF5)
    # 7: Cumulus cloud Mid (on sky blue $5)
    set_t0(7, [
        "........",
        "..####..",
        ".#######",
        "########",
        "########",
        "########",
        "########",
        "........",
    ], 0xF5)
    # 8: Cumulus cloud Right (on sky blue $5)
    set_t0(8, [
        "........",
        "........",
        "###.....",
        "#####...",
        "######..",
        "#######.",
        "########",
        "........",
    ], 0xF5)
    # 9: Distant coastal mountain Left slope (dark blue $4 on azure $5)
    set_t0(9, [
        "........",
        "........",
        "......##",
        "....####",
        "..######",
        ".#######",
        "########",
        "########",
    ], [0x55,0x55,0x45,0x45,0x45,0x45,0x45,0x47])
    # 10: Distant coastal mountain Right slope
    set_t0(10, [
        "........",
        "........",
        "##......",
        "####....",
        "######..",
        "#######.",
        "########",
        "########",
    ], [0x55,0x55,0x45,0x45,0x45,0x45,0x45,0x47])
    # 11: Distant mountain peak / ridge
    set_t0(11, [
        "........",
        "...##...",
        "..####..",
        ".######.",
        "########",
        "########",
        "########",
        "########",
    ], [0x55,0xE5,0x45,0x45,0x45,0x45,0x45,0x47])
    # 12: Sparkling ocean wave glints (white on cyan)
    set_t0(12, [
        "........",
        ".###....",
        "........",
        "........",
        "....###.",
        "........",
        "..##....",
        "........",
    ], 0xF7)
    # 13: Distant white sailboat on the ocean!
    set_t0(13, [
        "........",
        "....#...",
        "...##...",
        "..###...",
        ".####...",
        "....#...",
        ".######.",
        "........",
    ], [0x77,0xF7,0xF7,0xF7,0xF7,0xF7,0x87,0x77])
    # 14: Coastal palm grove along sandy beach
    set_t0(14, [
        "........",
        "..####..",
        ".######.",
        "...##...",
        "...##...",
        "########",
        "########",
        "########",
    ], [0x77,0x27,0x37,0xA7,0xA7,0xB7,0xBA,0xAA])
    # 15: High cumulus cloud on deep blue sky ($4)
    set_t0(15, [
        "........",
        "........",
        "...###..",
        ".#######",
        "########",
        "........",
        "........",
        "........",
    ], 0xF4)

    # Build 64-column x 8-row wrapping Coconut Beach panorama (512B!)
    pano = [[0]*64 for _ in range(8)]
    for c in range(64):
        pano[0][c] = 0
        pano[1][c] = 0
        pano[2][c] = 1
        pano[3][c] = 1
        pano[4][c] = 1
        pano[5][c] = 2
        pano[6][c] = 2
        pano[7][c] = 5
    # High wispy clouds in row 1
    for c in (4, 19, 36, 52):
        pano[1][c] = 15
    # Fluffy cumulus clouds in row 2
    for c in (8, 28, 44, 58):
        pano[2][c] = 6; pano[2][(c+1)%64] = 7; pano[2][(c+2)%64] = 8
    # Tropical sun in row 3
    pano[3][22] = 3
    # Coastal mountains & beach resort skyline in row 4
    for c in (2, 26, 48):
        pano[4][c] = 9; pano[4][c+1] = 11; pano[4][c+2] = 10
    for c in (12, 13, 36, 37, 38, 57):
        pano[4][c] = 4
    # Sparkling ocean waves & sailboats in rows 5..6
    for c in range(0, 64, 5):
        pano[5][c] = 12
    for c in range(2, 64, 7):
        pano[6][c] = 12
    for c in (9, 31, 51):
        pano[5][c] = 13
    # Palm groves along sandy beach in row 7
    for c in (3, 4, 15, 24, 25, 40, 41, 54):
        pano[7][c] = 14

    pano_bytes = bytearray()
    for r in range(8):
        pano_bytes.extend(pano[r])

    # --- Bank 1 (SMOOTH DIAGONAL-EDGE COASTAL HIGHWAY TILES: 2 Z-bands x 16 tiles = 32 tiles!) ---
    # Each Z-band has 16 tiles (Band A = 0..15, Band B = 16..31):
    #   +0: Tropical Grass (Band A = Light Green $33, Band B = Dark Green $22)
    #   +1: Sandy Beach Shoulder (Band A = Light Yellow $BB, Band B = Dark Yellow $AA)
    #   +2: Dark Asphalt (Band A = Solid Black $11, Band B = Subtle textured asphalt $41)
    #   +3: Asphalt + White Center Dash (Band A = white dash $F1, Band B = plain asphalt $11)
    #   +4: Left Edge Vertical (d=0): left 2px sand, right 6px asphalt (with crisp white line? Sand/Asphalt!)
    #   +5: Left Edge 45-deg Diagonal (d=-1): top-left sand, bottom-right asphalt, 1px/scanline!
    #   +6: Left Edge Shallow-2 Left half (d=-2, col LX-2): bottom 4 scanlines diagonal!
    #   +7: Left Edge Shallow-2 Right half (d=-2, col LX-1): top 4 scanlines diagonal!
    #   +8: Right Edge Vertical (d=0): left 6px asphalt, right 2px sand
    #   +9: Right Edge 45-deg Diagonal (d=+1): top-right sand, bottom-left asphalt, 1px/scanline!
    #  +10: Right Edge Shallow-2 Left half (d=+2, col RX): top 4 scanlines diagonal!
    #  +11: Right Edge Shallow-2 Right half (d=+2, col RX+1): bottom 4 scanlines diagonal!
    #  +12: Left Asphalt White Border Line (1px white stripe on left side of asphalt!)
    #  +13: Right Asphalt White Border Line (1px white stripe on right side of asphalt!)
    pgt1 = bytearray(256)
    pct1 = bytearray(256)
    def set_t1(tid, art, cols):
        pgt1[tid*8:(tid+1)*8] = bits_from_art(art)
        pct1[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    for band in range(2):
        base = band * 16
        c_grass = 0x33 if band == 0 else 0x22   # Light Green / Medium Green
        c_sand  = 0xBB if band == 0 else 0xAA   # Light Yellow / Dark Yellow coastal sand!
        c_edge  = 0x1B if band == 0 else 0x1A   # FG=Black Asphalt (1), BG=Sand (B or A)!

        set_t1(base + 0, ["........"]*8, c_grass)
        set_t1(base + 1, ["........"]*8, c_sand)
        if band == 0:
            set_t1(base + 2, ["........"]*8, 0x11)
            set_t1(base + 3, [
                "...##...",
                "...##...",
                "...##...",
                "...##...",
                "...##...",
                "...##...",
                "........",
                "........",
            ], 0xF1)
        else:
            set_t1(base + 2, [
                "........",
                ".#......",
                "........",
                ".....#..",
                "........",
                "..#.....",
                "........",
                "......#.",
            ], 0x41)
            set_t1(base + 3, ["........"]*8, 0x11)

        # Left Edge Connectors (FG=1 Asphalt '#', BG=Sand '.')
        # +4: Vertical (d=0) — boundary at x=0 of LX -> put 1px white line inside asphalt at LX!
        set_t1(base + 4, [
            "#.......",
            "#.......",
            "#.......",
            "#.......",
            "#.......",
            "#.......",
            "#.......",
            "#.......",
        ], 0xF1)
        # +5: 45-deg Left Diagonal (d=-1) at col LX-1: top (ly=0) has x=7 asphalt, bottom (ly=7) has x=0..7 asphalt!
        set_t1(base + 5, [
            ".......#",
            "......##",
            ".....###",
            "....####",
            "...#####",
            "..######",
            ".#######",
            "########",
        ], c_edge)
        # +6: Shallow-2 Left half (d=-2) at col LX-2: bottom 4 scanlines (ly=4..7) step 2px/line!
        set_t1(base + 6, [
            "........",
            "........",
            "........",
            "........",
            "......##",
            "....####",
            "..######",
            "########",
        ], c_edge)
        # +7: Shallow-2 Right half (d=-2) at col LX-1: top 4 scanlines (ly=0..3) step 2px/line, bottom 4 solid asphalt!
        set_t1(base + 7, [
            "......##",
            "....####",
            "..######",
            "########",
            "########",
            "########",
            "########",
            "########",
        ], c_edge)

        # Right Edge Connectors (FG=1 Asphalt '#', BG=Sand '.')
        # +8: Vertical (d=0) — crisp 1px white line on right edge of asphalt at RX-1!
        set_t1(base + 8, [
            ".......#",
            ".......#",
            ".......#",
            ".......#",
            ".......#",
            ".......#",
            ".......#",
            ".......#",
        ], 0xF1)
        # +9: 45-deg Right Diagonal (d=+1) at col RX: top (ly=0) has x=0 asphalt, bottom (ly=7) has x=0..7 asphalt!
        set_t1(base + 9, [
            "#.......",
            "##......",
            "###.....",
            "####....",
            "#####...",
            "######..",
            "#######.",
            "########",
        ], c_edge)
        # +10: Shallow-2 Left half (d=+2) at col RX: top 4 scanlines step 2px/line, bottom 4 solid asphalt!
        set_t1(base + 10, [
            "##......",
            "####....",
            "######..",
            "########",
            "########",
            "########",
            "########",
            "########",
        ], c_edge)
        # +11: Shallow-2 Right half (d=+2) at col RX+1: bottom 4 scanlines step 2px/line!
        set_t1(base + 11, [
            "........",
            "........",
            "........",
            "........",
            "##......",
            "####....",
            "######..",
            "########",
        ], c_edge)

    # --- Sprites (16x8 Sports Car, 4-tier 3D Rival Cars & Roadside Palm Trees) ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    set_spr(0, [
        "....####",
        "..######",
        ".##...##",
        "########",
        "########",
        "########",
        ".##.....",
        ".##.....",
    ])
    set_spr(1, [
        "####....",
        "######..",
        "##...##.",
        "########",
        "########",
        "########",
        ".....##.",
        ".....##.",
    ])
    set_spr(2, [
        "........",
        "........",
        "........",
        "...##...",
        "..####..",
        "........",
        "........",
        "........",
    ])
    set_spr(3, [
        "........",
        "........",
        "..####..",
        ".######.",
        ".#....#.",
        "........",
        "........",
        "........",
    ])
    set_spr(4, [
        "........",
        "..####..",
        ".##..##.",
        "########",
        "########",
        ".#....#.",
        "........",
        "........",
    ])
    set_spr(5, [
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        "########",
        "########",
        ".##..##.",
        ".##..##.",
    ])
    set_spr(6, [
        "........",
        "........",
        "........",
        "..####..",
        "...##...",
        "...##...",
        "........",
        "........",
    ])
    set_spr(7, [
        "........",
        "........",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "..####..",
        "........",
    ])
    set_spr(8, [
        "........",
        "########",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "..####..",
    ])
    set_spr(9, [
        ".######.",
        "########",
        "##.##.##",
        "...##...",
        "...##...",
        "...##...",
        "..####..",
        "..####..",
    ])

    with open(os.path.join(OUT_DIR, "outrun_pgt0.bin"), "wb") as f: f.write(pgt0)
    with open(os.path.join(OUT_DIR, "outrun_pct0.bin"), "wb") as f: f.write(pct0)
    with open(os.path.join(OUT_DIR, "outrun_sky_pano.bin"), "wb") as f: f.write(pano_bytes)
    with open(os.path.join(OUT_DIR, "outrun_pgt1.bin"), "wb") as f: f.write(pgt1)
    with open(os.path.join(OUT_DIR, "outrun_pct1.bin"), "wb") as f: f.write(pct1)
    with open(os.path.join(OUT_DIR, "outrun_sgt.bin"), "wb") as f: f.write(sgt)
    print(f"Generated OutRun Rev 2 assets (64x8 beach panorama={len(pano_bytes)}B + continuous diagonal road tiles)")

if __name__ == "__main__":
    build_harrier_assets()
    build_outrun_assets()
