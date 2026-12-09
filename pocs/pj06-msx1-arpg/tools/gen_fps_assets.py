#!/usr/bin/env python3
"""
PJ06 WAVE 6 #4 — DOOM-86: SECTOR ZERO (60FPS TILE-SLICE 3D RAYCASTING FPS)
Generates strictly zero-clash TMS9918A SCREEN 2 assets & ultra-fast 60fps LUTs:
  - Bank 0 (fp_pgt0.bin / fp_pct0.bin, 2048B each): Top-half 1px-precision wall slices (10 materials)
    + Dark Tactical Ceiling (tile 0) + 3D Cyber-Trooper Tiles (192..197)
  - Bank 1 (fp_pgt1.bin / fp_pct1.bin, 2048B each): Bottom-half 1px-precision mirrored wall slices
    + Perspective Steel Floor (tile 0) + 3D Cyber-Trooper Tiles (192..197)
    + 32x32px Multi-Color 1st-Person Pulse Rifle (Idle 208..223, Recoil/Bob 224..239)
  - Bank 2 Base Tiles (0..7) + 4x8 HD font4x8.bin + pre-shifted right-nibble font4x8_r.bin!
  - Fast 60fps Raycaster LUTs:
      * fp_dx88.bin  (512B): 256 signed 16-bit LE ray_dx (step = 85 = 1/3 tile in 8.8!)
      * fp_dy412.bin (512B): 256 signed 16-bit LE ray_dy (step = 85<<4 in 4.12 for 0-shift map lookup!)
      * fp_sin.bin / fp_cos.bin (256B each, signed -32..+32 for walk & 3D enemy projection)
      * fp_dist_spec.bin (128B): 64 x 2B (ceil_rows, edge_off) for zero-math 1px-accurate wall columns!
      * fp_mat_lut.bin (256B): 4 wall types x 64 dists -> Bank 0/1 material base tile ID!
      * fp_wallh.bin (64B): enemy half-height LUT (4..60px)
"""
import math
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave6_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, encode_sprite_16x16
from gen_arcade4_assets import verify_8x8
from font4x8 import build_font4_bin, save_font4_bin


def pv(pgt, pct, idx, grid, cmap, bg, name):
    verify_8x8(grid, cmap, name)
    put_tile(pgt, pct, idx, grid, cmap, bg)


def write_raw_tile(pgt, pct, tid, pat_rows, col_rows):
    off = tid * 8
    for y in range(8):
        pgt[off + y] = pat_rows[y]
        pct[off + y] = col_rows[y]


def build_fps_assets():
    # Save standard + pre-shifted right-nibble 4x8 font (for ultra-fast direct-VRAM HUD!)
    save_font4_bin(os.path.join(OUT_DIR, "font4x8.bin"))
    f4 = build_font4_bin()
    f4_r = bytes((b >> 4) & 0x0F for b in f4)
    with open(os.path.join(OUT_DIR, "font4x8_r.bin"), "wb") as f:
        f.write(f4_r)

    pgt0 = bytearray(256 * 8)
    pct0 = bytearray(256 * 8)
    pgt1 = bytearray(256 * 8)
    pct1 = bytearray(256 * 8)

    # Tile 0: Bank 0 = Dark Tactical Bunker Ceiling, Bank 1 = Subtle Perspective Steel Floor
    write_raw_tile(pgt0, pct0, 0, [0x00] * 8, [0x11] * 8)
    write_raw_tile(
        pgt1, pct1, 0,
        [0x00, 0x00, 0x00, 0x00, 0x10, 0x00, 0x00, 0x00],
        [0x11, 0x11, 0x11, 0x11, 0xE1, 0x11, 0x11, 0x11],
    )

    # 10 Distance-Shaded Wall Materials (mat = 0..9 -> base = 16 + mat*16)
    # Each material has:
    #   base + 0      : Solid 8px full wall
    #   base + 1 .. 8 : Exact 1px-precision edge slices (r = 0..7)
    #     Bank 0 (top):    r ceiling rows, 1px crisp black top rim, remaining wall rows
    #     Bank 1 (bottom): mirrored! (7-r) wall rows, 1px crisp black bottom rim, remaining floor rows
    materials = [
        # 0 (16): Steel Bulkhead NEAR (Bright White w/ vertical panel seam & rivets)
        ([0x7E, 0x7E, 0x7E, 0x5A, 0x7E, 0x7E, 0x7E, 0x7E], 0xF1),
        # 1 (32): Steel Bulkhead MID (Metallic Silver)
        ([0x7E, 0x7E, 0x7E, 0x5A, 0x7E, 0x7E, 0x7E, 0x7E], 0xE1),
        # 2 (48): Steel Bulkhead FAR (Dithered Fog Gray)
        ([0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA], 0xE1),
        # 3 (64): Cobalt Tech NEAR (Bright Cyan circuit bulkhead)
        ([0xBD, 0x81, 0xBD, 0xFF, 0xBD, 0x81, 0xBD, 0x7E], 0x71),
        # 4 (80): Cobalt Tech MID (Royal Cobalt panel)
        ([0x7E, 0x42, 0x7E, 0x7E, 0x7E, 0x42, 0x7E, 0x7E], 0x51),
        # 5 (96): Cobalt Tech FAR (Deep Navy dither)
        ([0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA], 0x41),
        # 6 (112): Amber Hazard NEAR (Bright Gold industrial stripes)
        ([0xDB, 0xE7, 0x7E, 0xBD, 0xDB, 0xE7, 0x7E, 0xBD], 0xB1),
        # 7 (128): Amber Hazard MID (Warm Amber panel)
        ([0x7E, 0x66, 0x7E, 0x7E, 0x7E, 0x66, 0x7E, 0x7E], 0xA1),
        # 8 (144): Emerald Exit NEAR (Glowing Bright Emerald Airlock)
        ([0xE7, 0xC3, 0xE7, 0xFF, 0xE7, 0xC3, 0xE7, 0xC3], 0x31),
        # 9 (160): Emerald Exit FAR (Deep Emerald Airlock)
        ([0x7E, 0x5A, 0x7E, 0x5A, 0x7E, 0x5A, 0x7E, 0x5A], 0x21),
    ]

    for m_idx, (pat, col) in enumerate(materials):
        base = 16 + m_idx * 16
        # base + 0: Solid Full Wall in both Bank 0 and Bank 1
        write_raw_tile(pgt0, pct0, base, pat, [col] * 8)
        write_raw_tile(pgt1, pct1, base, pat, [col] * 8)

        for r in range(8):
            # Bank 0 Top Edge: rows 0..r-1 ceiling, row r black rim, rows r+1..7 wall
            # (for r=7: rows 0..5 ceiling, row 6 black rim, row 7 1px wall sliver!)
            p0 = [0x00] * 8
            c0 = [0x11] * 8
            if r < 7:
                for y in range(r + 1, 8):
                    p0[y] = pat[y]
                    c0[y] = col
            else:
                p0[7] = pat[7]
                c0[7] = col
            write_raw_tile(pgt0, pct0, base + 1 + r, p0, c0)

            # Bank 1 Bottom Edge (exact vertical mirror of Bank 0!)
            p1 = [0x00] * 8
            c1 = [0x11] * 8
            if r < 7:
                wall_rows = 7 - r  # 7..1 wall rows from top (0..wall_rows-1)
                for y in range(wall_rows):
                    p1[y] = pat[y]
                    c1[y] = col
                # row == wall_rows is crisp 1px black bottom rim (0x00, 0x11)
                # rows below wall_rows get floor dot if y == 4
                if wall_rows < 4:
                    p1[4] = 0x10
                    c1[4] = 0xE1
            else:
                p1[0] = pat[0]
                c1[0] = col
                p1[4] = 0x10
                c1[4] = 0xE1
            write_raw_tile(pgt1, pct1, base + 1 + r, p1, c1)

    # 3D Z-Buffered Cyber-Trooper Enemy Tiles (192..197, shared identically in Bank 0 & Bank 1!)
    enemy_tiles = {
        192: (  # Cyber-Trooper Helmet & Glowing White/Cyan Visor
            [
                "..RRRR..",
                ".RRRRRR.",
                ".KCCCCK.",
                ".KWWWWK.",
                ".KCCCCK.",
                "..RRRR..",
                "..GGGG..",
                ".RRRRRR.",
            ], {".": 1, "K": 1, "R": 8, "C": 7, "W": 15, "G": 14}, "EN_HEAD"
        ),
        193: (  # Cyber-Trooper Armored Crimson Torso + Gold Reactor Core
            [
                "RRRRRRRR",
                "RKKRRKKR",
                "RRYYYYRR",
                "RRYYYYRR",
                "RRRRRRRR",
                ".RKKKKR.",
                ".RRRRRR.",
                "..GGGG..",
            ], {".": 1, "K": 1, "R": 8, "Y": 11, "G": 14}, "EN_TORSO"
        ),
        194: (  # Cyber-Trooper Twin Mechanical Steel Legs
            [
                ".GG..GG.",
                ".GG..GG.",
                ".WW..WW.",
                ".GG..GG.",
                ".GG..GG.",
                ".WW..WW.",
                ".GG..GG.",
                "GGG..GGG",
            ], {".": 1, "G": 14, "W": 15}, "EN_LEGS"
        ),
        195: (  # Bright White Hit-Flash Tile!
            [
                ".WWWWWW.",
                "WWWWWWWW",
                "WWWWWWWW",
                "WWWWWWWW",
                "WWWWWWWW",
                "WWWWWWWW",
                "WWWWWWWW",
                ".WWWWWW.",
            ], {".": 1, "W": 15}, "EN_FLASH"
        ),
        196: (  # Far Compact Cyber-Trooper Upper (Helmet + Visor + Torso)
            [
                "........",
                "..RRRR..",
                "..KWWK..",
                "..RRRR..",
                ".RRRRRR.",
                "RRYYYYRR",
                ".RRRRRR.",
                "..RRRR..",
            ], {".": 1, "K": 1, "R": 8, "W": 15, "Y": 11}, "EN_FAR_U"
        ),
        197: (  # Far Compact Cyber-Trooper Lower (Steel Legs)
            [
                "..GGGG..",
                "..G..G..",
                ".GG..GG.",
                ".WW..WW.",
                ".GG..GG.",
                ".GG..GG.",
                "........",
                "........",
            ], {".": 1, "G": 14, "W": 15}, "EN_FAR_L"
        ),
    }
    for tid, (grid, cmap, name) in enemy_tiles.items():
        pv(pgt0, pct0, tid, grid, cmap, 1, name)
        pv(pgt1, pct1, tid, grid, cmap, 1, name)

    # Pre-Baked 32x32px Centered 1st-Person Pulse Rifle in Bank 1 (4x4 tiles):
    #   208..223: Idle Pose (rows 12..15, cols 14..17)
    #   224..239: Recoil / Walk-Bob Pose (shifted down 3px + energized White/Cyan plasma rails!)
    rifle_idle_32 = [
        "..............WW..WW............",
        "..............WW..WW............",
        ".............WWW..WWW...........",
        ".............GGG..GGG...........",
        ".............CCCCCCCC...........",
        "............CCWWWWWWCC..........",
        "............CCCCCCCCCC..........",
        "...........GGGGGGGGGGGG.........",
        "...........GGCCCCCCCCGG.........",
        "..........GGGGGGGGGGGGGG........",
        "..........GGCCCCCCCCCCGG........",
        ".........GGGGGGGGGGGGGGGG.......",
        ".........GGWWWWWWWWWWWWGG.......",
        "........GGGGGGGGGGGGGGGGGG......",
        "........GG..CCCCCCCCCC..GG......",
        ".......GGGGGGGGGGGGGGGGGGGG.....",
        ".......GG..EEEEEEEEEEEE..GG.....",
        "......GGGGGGGGGGGGGGGGGGGGGG....",
        "......GG..GGGGGGGGGGGGGG..GG....",
        ".....GGGGGGGGGGGGGGGGGGGGGGGG...",
        ".....GGWWWWWWWWWWWWWWWWWWWWGG...",
        "....GGGGGGGGGGGGGGGGGGGGGGGGGG..",
        "....GG..GGGGGGGGGGGGGGGGGG..GG..",
        "...GGGGGGGGGGGGGGGGGGGGGGGGGGGG.",
        "...GG..GGGGGGGGGGGGGGGGGGGG..GG.",
        "..GGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "..GGWWWWWWWWWWWWWWWWWWWWWWWWWWGG",
        ".GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        ".GG..GGGGGGGGGGGGGGGGGGGGGGGG..G",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ]
    rifle_cmap = {".": 1, "W": 15, "G": 14, "C": 7, "E": 3}

    # Build Recoil / Walk-Bob frame (3px downward kick + glowing bright cyan/white coils!)
    rifle_recoil_32 = ["." * 32] * 3 + [
        row.replace("C", "W") if i < 14 else row
        for i, row in enumerate(rifle_idle_32[:29])
    ]

    for base_tid, img32, tag in [(208, rifle_idle_32, "RFL_I"), (224, rifle_recoil_32, "RFL_R")]:
        for tr in range(4):
            for tc in range(4):
                sub = [img32[tr * 8 + y][tc * 8:(tc + 1) * 8] for y in range(8)]
                # Ensure every 8x1px scanline has <= 2 distinct colors (TMS9918A strict 0-clash!)
                clean = []
                for y, row in enumerate(sub):
                    cols = set(rifle_cmap[ch] for ch in row)
                    if len(cols) > 2:
                        # Prioritize plasma cyan/white/emerald over gray trim on multi-color seams
                        fg = next(c for c in ("W", "C", "E", "G") if c in row)
                        row = "".join(fg if ch != "." else "." for ch in row)
                    clean.append(row)
                pv(pgt1, pct1, base_tid + tr * 4 + tc, clean, rifle_cmap, 1, f"{tag}_{tr}_{tc}")

    # Bank 2 Base Tiles
    pgt2 = bytearray(8 * 8)
    pct2 = bytearray(8 * 8)
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, [
        "RRRRRRRR", "GGGGGGGG", "........", "........",
        "........", "........", "........", "........",
    ], {".": 1, "R": 8, "G": 14}, 1)

    # 16x16 HW Sprites (max_spr/line <= 2):
    #   0: FPS Tactical Crosshair
    #   1: Pulse Rifle Energy Muzzle Flash
    spr_cross = [
        "................",
        "................",
        ".......##.......",
        ".......##.......",
        ".......##.......",
        "................",
        "................",
        "..###......###..",
        "..###......###..",
        "................",
        "................",
        ".......##.......",
        ".......##.......",
        ".......##.......",
        "................",
        "................",
    ]
    spr_flash = [
        ".......##.......",
        "....#..##..#....",
        ".....######.....",
        "..#.########.#..",
        "...##########...",
        "..############..",
        ".##############.",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "......####......",
        "................",
        "................",
    ]
    spr_blip = [
        "###.............",
        "###.............",
        "###.............",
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
        "................",
        "................",
        "................",
    ]
    sgt = bytearray()
    sgt.extend(encode_sprite_16x16(spr_cross))
    sgt.extend(encode_sprite_16x16(spr_flash))
    sgt.extend(encode_sprite_16x16(spr_blip))

    # Fast Interleaved Raycaster Trig Table (step = 128 = 0.50 tile, max 14 steps = 7.0 tiles!):
    #   - Binary half-step = 64 (exact 0.25-tile resolution -> dist = 1..28, power-of-2 match!)
    #   - fp_raylut.bin (1024B): 256 x 4B [dx88_lo, dx88_hi, dy412_lo, dy412_hi]
    #   - fp_sin.bin / fp_cos.bin (256B each): signed -32..+32 for walk & 3D enemy projection!
    raylut = bytearray()
    sin32 = bytearray()
    cos32 = bytearray()
    for i in range(256):
        ang = i * 2.0 * math.pi / 256.0
        c_step = int(round(128.0 * math.cos(ang)))
        s_step = int(round(128.0 * math.sin(ang)))
        raylut.extend((c_step & 0xFFFF).to_bytes(2, "little"))
        raylut.extend(((s_step * 16) & 0xFFFF).to_bytes(2, "little"))
        cos32.append(int(round(32.0 * math.cos(ang))) & 0xFF)
        sin32.append(int(round(32.0 * math.sin(ang))) & 0xFF)

    # Perspective Wall Half-Height LUT for dist = 0..63 (0.25-tile half-steps -> 1..28 active!)
    wallh = bytearray()
    dist_spec = bytearray()
    for d in range(64):
        hh = min(62, max(4, int(round(176.0 / max(d, 2)))))
        wallh.append(hh)
        top_y = 64 - hh
        ceil_rows = top_y >> 3
        edge_off = 1 + (top_y & 7)
        dist_spec.append(ceil_rows)
        dist_spec.append(edge_off)

    # Material Base LUT: 4 wall types (1..4 -> index 0..3) x 64 dists -> Bank 0/1 base tile ID!
    mat_lut = bytearray()
    for wt in range(1, 5):
        for d in range(64):
            if wt == 1:    # Steel Bulkhead
                m = 0 if d < 8 else (1 if d < 16 else 2)
            elif wt == 2:  # Cobalt Tech Wall
                m = 3 if d < 8 else (4 if d < 16 else 5)
            elif wt == 3:  # Amber Hazard Bulkhead
                m = 6 if d < 11 else 7
            else:          # Emerald Exit Airlock
                m = 8 if d < 13 else 9
            mat_lut.append(16 + m * 16)

    for fn, blob in [
        ("fp_pgt0.bin", pgt0), ("fp_pct0.bin", pct0),
        ("fp_pgt1.bin", pgt1), ("fp_pct1.bin", pct1),
        ("fp_pgt2.bin", pgt2), ("fp_pct2.bin", pct2),
        ("fp_sgt.bin", sgt),
        ("fp_raylut.bin", raylut),
        ("fp_sin.bin", sin32), ("fp_cos.bin", cos32),
        ("fp_wallh.bin", wallh), ("fp_dist_spec.bin", dist_spec),
        ("fp_mat_lut.bin", mat_lut),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(blob)
    print(f"Built 60fps DOOM-86 FPS assets (Bank0/1=8192B, LUTs={len(raylut)+len(dist_spec)+len(mat_lut)}B)")


if __name__ == "__main__":
    build_fps_assets()
