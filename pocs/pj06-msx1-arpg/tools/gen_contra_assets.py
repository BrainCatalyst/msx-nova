#!/usr/bin/env python3
"""
PJ06 #1 Run & Gun (Contra-style) MSX1 SCREEN 2 Asset & 1px 8-Phase Scroll Generator
Generates:
  - build/contra_assets/contra_pgt.bin    (2048B: 1px 8-phase shifted BG tiles, <= 240 used)
  - build/contra_assets/contra_pct.bin    (2048B: per-scanline TMS9918A color attributes)
  - build/contra_assets/contra_pairs.bin  (pair_id lookup: [left_tile*16 + right_tile]*8 + phase -> tile_id)
  - build/contra_assets/contra_map.bin    (128 cols x 16 rows = 2048B Jungle -> Bridge -> Fortress Stage)
  - build/contra_assets/contra_sgt.bin    (256B: 32 crisp 8x8 sprites: Commando run/jump/prone/aim, Runners, Turrets, Bullets, Spread orbs, Capsule, Explosions)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "contra_assets")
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

def flip_h(pat):
    res = bytearray()
    for b in pat:
        nb = 0
        for i in range(8):
            if b & (0x80 >> i):
                nb |= (1 << i)
        res.append(nb)
    return bytes(res)

def build_contra_stage_and_1px():
    # Logical BG tiles (0..11, fits in 4-bit nibble 0..15 for compact pair table!)
    # To keep 1px 8-phase unique pattern count well under 240, we design clean, iconic tiles
    # with consistent per-scanline colors across horizontal neighbors (zero color clash!).
    T_SKY      = 0  # Night jungle sky (black)
    T_CANOPY   = 1  # Jungle foliage top (dark green / med green)
    T_PLAT     = 2  # Jungle catwalk / mossy ledge (solid one-way platform!)
    T_GROUND   = 3  # Solid rock/earth ground top
    T_EARTH    = 4  # Solid earth fill
    T_WATER    = 5  # Jungle river water (deep blue/cyan ripples)
    T_BRIDGE   = 6  # Suspension bridge deck (solid!)
    T_TRUNK    = 7  # Jungle palm/tree trunk (background)
    T_WALL     = 8  # Fortress steel wall (solid!)
    T_CORE     = 9  # Fortress Red Boss Core (glowing red/white!)
    T_BARS     = 10 # Fortress window / grate
    T_STAR     = 11 # Distant star dot

    # Define 8x8 (bits, color_per_line) for each logical tile
    # Note: for 1px horizontal scrolling on TMS9918A, when two tiles share a scanline,
    # the combined 8px shifted tile picks the foreground color of the non-empty pixels
    # (or the higher-priority tile's fg color). Keeping sky=black ($11) means shifting any tile
    # against sky has 100% ZERO color clash!
    base_tiles = {}
    def add_t(tid, art, cols):
        b = bits_from_art(art)
        c = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)
        base_tiles[tid] = (b, c)

    add_t(T_SKY, ["........"]*8, 0x11)
    add_t(T_STAR, [
        "........",
        "....#...",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], 0x41)
    add_t(T_CANOPY, [
        "..####..",
        ".######.",
        "########",
        "###..###",
        "########",
        ".######.",
        "..#..#..",
        "........",
    ], [0x31, 0x21, 0x21, 0xC1, 0xC1, 0xC1, 0xC1, 0x11])
    add_t(T_PLAT, [
        "########",
        "#.####.#",
        "########",
        "##.##.##",
        ".######.",
        "........",
        "........",
        "........",
    ], [0x31, 0x21, 0xB1, 0xA1, 0x61, 0x11, 0x11, 0x11])
    add_t(T_GROUND, [
        "########",
        "###..###",
        "########",
        "##.##.##",
        "########",
        "#.####.#",
        "########",
        "##.##.##",
    ], [0x31, 0x21, 0xA1, 0x61, 0xA1, 0x61, 0x61, 0x61])
    add_t(T_EARTH, [
        "##.##.##",
        "########",
        "#.####.#",
        "########",
        "###..###",
        "########",
        "##.##.##",
        "########",
    ], [0x61, 0xA1, 0x61, 0x61, 0xA1, 0x61, 0x61, 0x61])
    add_t(T_WATER, [
        "........",
        "..##..##",
        ".######.",
        "########",
        "##.##.##",
        "########",
        "#.####.#",
        "########",
    ], [0x11, 0x71, 0x51, 0x51, 0x41, 0x51, 0x41, 0x41])
    add_t(T_BRIDGE, [
        "########",
        "#.#..#.#",
        "########",
        ".##..##.",
        "........",
        "........",
        "........",
        "........",
    ], [0xF1, 0xB1, 0xA1, 0x61, 0x11, 0x11, 0x11, 0x11])
    add_t(T_TRUNK, [
        "...##...",
        "...##...",
        "..###...",
        "...##...",
        "...##...",
        "...###..",
        "...##...",
        "...##...",
    ], 0x61)
    add_t(T_WALL, [
        "########",
        "#......#",
        "#.#..#.#",
        "#......#",
        "########",
        "#..##..#",
        "#......#",
        "########",
    ], [0xF1, 0xE1, 0xE1, 0xE1, 0x51, 0xE1, 0xE1, 0x41])
    add_t(T_CORE, [
        ".######.",
        "##.##.##",
        "#.####.#",
        "########",
        "########",
        "#.####.#",
        "##.##.##",
        ".######.",
    ], [0x91, 0x81, 0xF1, 0x81, 0x91, 0xF1, 0x81, 0x61])
    add_t(T_BARS, [
        "########",
        "#.#..#.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.#..#.#",
        "########",
    ], 0x41)

    # Build 128 cols x 16 rows Jungle -> Bridge -> Fortress Stage!
    W, H = 128, 16
    stage = [[T_SKY]*W for _ in range(H)]

    # Distant stars in rows 0..2
    for c in range(4, 110, 11):
        stage[1 + (c % 2)][c] = T_STAR

    # Jungle background trees (cols 2..85)
    for c in range(5, 84, 12):
        for r in range(3, 13):
            stage[r][c] = T_TRUNK
        for dc in (-1, 0, 1):
            if 0 <= c+dc < W:
                stage[2][c+dc] = T_CANOPY
                stage[3][c+dc] = T_CANOPY

    # Ground & River profile (rows 13..15)
    for c in range(W):
        if 34 <= c <= 52 or 72 <= c <= 86:
            # River / Gorge!
            stage[14][c] = T_WATER
            stage[15][c] = T_WATER
        else:
            stage[13][c] = T_GROUND
            stage[14][c] = T_EARTH
            stage[15][c] = T_EARTH

    # Suspension Bridges over the two jungle gorges (row 10)
    for c in range(33, 54):
        stage[10][c] = T_BRIDGE
    for c in range(71, 88):
        stage[10][c] = T_BRIDGE

    # Classic Contra Multi-Tier Jungle Ledges (row 9 & row 6)
    for (r, c0, c1) in [
        (9, 4, 28),
        (6, 12, 24),
        (9, 55, 69),
        (6, 58, 70),
        (9, 90, 108),
        (6, 94, 106),
    ]:
        for c in range(c0, c1):
            stage[r][c] = T_PLAT

    # Fortress Wall & Boss Core at end of stage (cols 116..127)!
    for r in range(3, 13):
        for c in range(118, 128):
            stage[r][c] = T_WALL
    for r in (4, 5):
        for c in (120, 121, 124, 125):
            stage[r][c] = T_BARS
    # Glowing Red Boss Core (2x2 at cols 118..119, rows 9..10)!
    stage[9][118] = T_CORE; stage[9][119] = T_CORE
    stage[10][118] = T_CORE; stage[10][119] = T_CORE

    # Collect all actually occurring adjacent horizontal pairs (left_t, right_t) in the stage!
    pairs_used = set()
    for r in range(H):
        for c in range(W - 1):
            pairs_used.add((stage[r][c], stage[r][c+1]))
        pairs_used.add((stage[r][W-1], stage[r][W-1]))

    # Deduplicate 1px 8-phase shifted (pgt_bytes, pct_bytes) into <= 255 patterns!
    pat_to_id = {}
    pgt_list = []
    pct_list = []

    def intern_pat(p_bytes, c_bytes):
        key = (p_bytes, c_bytes)
        if key not in pat_to_id:
            tid = len(pgt_list)
            pat_to_id[key] = tid
            pgt_list.append(p_bytes)
            pct_list.append(c_bytes)
        return pat_to_id[key]

    # Always intern empty sky as tile 0
    intern_pat(base_tiles[T_SKY][0], base_tiles[T_SKY][1])

    # Build 8-page Phase LUT (8 phases x 256B = 2048B, aligned at $8000):
    #   B = ($80 + phase), C = pair_id -> (BC) = 1px tile_id! (37 T-states/tile = 60fps!)
    # Plus DATA_PAIR_MAP (16 rows x 128 cols = 2048B) storing pre-indexed pair_id!
    pair_to_pid = {}
    phase_lut = bytearray(8 * 256)
    for pid, (lt, rt) in enumerate(sorted(pairs_used)):
        pair_to_pid[(lt, rt)] = pid
        lb, lc = base_tiles[lt]
        rb, rc = base_tiles[rt]
        for ph in range(8):
            sb = bytearray(8)
            sc = bytearray(8)
            for y in range(8):
                row16 = ((lb[y] << 8) | rb[y]) << ph
                b8 = (row16 >> 8) & 0xFF
                sb[y] = b8
                l_part = (lb[y] << ph) & 0xFF
                r_part = (rb[y] >> (8 - ph)) & 0xFF if ph > 0 else 0
                if l_part and lc[y] != 0x11:
                    sc[y] = lc[y]
                elif r_part and rc[y] != 0x11:
                    sc[y] = rc[y]
                else:
                    sc[y] = lc[y] if ph < 4 else rc[y]
            tid = intern_pat(bytes(sb), bytes(sc))
            phase_lut[ph * 256 + pid] = tid

    print(f"Contra 1px 8-phase unique patterns: {len(pgt_list)} / 256 (pairs used: {len(pairs_used)})")
    assert len(pgt_list) <= 256, f"Too many 1px patterns: {len(pgt_list)}!"

    pgt_bin = bytearray(2048)
    pct_bin = bytearray(2048)
    for tid, (pb, cb) in enumerate(zip(pgt_list, pct_list)):
        pgt_bin[tid*8:(tid+1)*8] = pb
        pct_bin[tid*8:(tid+1)*8] = cb

    map_bin = bytearray(W * H)
    pair_map_bin = bytearray(W * H)
    for r in range(H):
        for c in range(W):
            lt = stage[r][c]
            rt = stage[r][c + 1] if c + 1 < W else lt
            map_bin[r * W + c] = lt
            pair_map_bin[r * W + c] = pair_to_pid[(lt, rt)]

    # Build Sprites (32 patterns * 8B = 256B)
    sgt = bytearray(256)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..1: Commando Run Right (frame 1 & 2, rifle forward!)
    c_r1 = bits_from_art([
        "..###...",
        "..###...",
        ".#######",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
        "........",
    ])
    c_r2 = bits_from_art([
        "..###...",
        "..###...",
        ".#######",
        ".#####..",
        "..###...",
        ".#..#...",
        "#....#..",
        "........",
    ])
    # 2..3: Commando Run Left
    set_spr(0, c_r1)
    set_spr(1, c_r2)
    set_spr(2, flip_h(c_r1))
    set_spr(3, flip_h(c_r2))

    # 4..5: Commando Aim Up-Right / Up-Left
    c_ur = bits_from_art([
        "......#.",
        "..###.#.",
        "..####..",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
        "........",
    ])
    set_spr(4, c_ur)
    set_spr(5, flip_h(c_ur))

    # 6..7: Commando Prone / Crouch Right & Left (low hitbox!)
    c_pr = bits_from_art([
        "........",
        "........",
        "........",
        "........",
        "....##..",
        ".#######",
        "######..",
        "........",
    ])
    set_spr(6, c_pr)
    set_spr(7, flip_h(c_pr))

    # 8: Commando Somersault Jump (compact spinning ball!)
    set_spr(8, bits_from_art([
        "........",
        "..####..",
        ".##.###.",
        ".######.",
        ".###.##.",
        "..####..",
        "........",
        "........",
    ]))

    # 9..10: Enemy Jungle Runner (Left / Right)
    e_l = bits_from_art([
        "...###..",
        "..####..",
        "######..",
        "..####..",
        "...###..",
        "..#..#..",
        ".#....#.",
        "........",
    ])
    set_spr(9, e_l)
    set_spr(10, flip_h(e_l))

    # 11: Enemy Turret / Bunker Cannon
    set_spr(11, bits_from_art([
        "..####..",
        ".######.",
        "####.##.",
        "########",
        "########",
        ".######.",
        "########",
        "........",
    ]))

    # 12: Player Bullet / Spread Orb (bright glowing orb!)
    set_spr(12, bits_from_art([
        "........",
        "........",
        "..###...",
        ".#####..",
        ".#####..",
        "..###...",
        "........",
        "........",
    ]))

    # 13: Enemy Bullet (smaller crisp dot)
    set_spr(13, bits_from_art([
        "........",
        "........",
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "........",
        "........",
    ]))

    # 14: Flying Red Weapon Capsule / [S] Spread Pickup!
    set_spr(14, bits_from_art([
        "..####..",
        ".##..##.",
        "##.##.##",
        "#.####.#",
        "##.##.##",
        ".##..##.",
        "..####..",
        "........",
    ]))

    # 15: Explosion Burst!
    set_spr(15, bits_from_art([
        "#..#..#.",
        ".#.#.#..",
        "..###...",
        "#######.",
        "..###...",
        ".#.#.#..",
        "#..#..#.",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "contra_pgt.bin"), "wb") as f: f.write(pgt_bin)
    with open(os.path.join(OUT_DIR, "contra_pct.bin"), "wb") as f: f.write(pct_bin)
    with open(os.path.join(OUT_DIR, "contra_phase_lut.bin"), "wb") as f: f.write(phase_lut)
    with open(os.path.join(OUT_DIR, "contra_pair_map.bin"), "wb") as f: f.write(pair_map_bin)
    with open(os.path.join(OUT_DIR, "contra_map.bin"), "wb") as f: f.write(map_bin)
    with open(os.path.join(OUT_DIR, "contra_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated contra_{pgt,pct,phase_lut,pair_map,map,sgt}.bin successfully!")

if __name__ == "__main__":
    build_contra_stage_and_1px()
