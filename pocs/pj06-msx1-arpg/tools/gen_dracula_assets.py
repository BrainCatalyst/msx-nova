#!/usr/bin/env python3
"""
PJ06 #1 Side-Scrolling Action (Castlevania / Dracula-style) MSX1 SCREEN 2 Asset & 1px 8-Phase Generator
Generates locked-60fps 37 T-states/tile scroll data:
  - build/dracula_assets/drac_pgt.bin       (2048B: 1px 8-phase shifted BG tiles, <= 240 used)
  - build/dracula_assets/drac_pct.bin       (2048B: per-scanline TMS9918A color attributes)
  - build/dracula_assets/drac_phase_lut.bin (2048B: 8 pages x 256B -> phase_page[pair_id] = tile_id)
  - build/dracula_assets/drac_pair_map.bin  (2048B: 16 rows x 128 cols pre-indexed pair_id)
  - build/dracula_assets/drac_map.bin       (2048B: 16 rows x 128 cols logical tiles for collision)
  - build/dracula_assets/drac_sgt.bin       (256B: 32 crisp 8x8 sprites: Hunter, Whip, Dagger, Candle, Heart, Zombie, Bat, Skeleton, Vampire Boss)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "dracula_assets")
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

def build_dracula_stage_and_1px():
    T_SKY     = 0  # Pitch gothic night sky
    T_FLOOR   = 1  # Castle stone floor top (solid!)
    T_BRICK   = 2  # Deep masonry block (solid fill)
    T_LEDGE   = 3  # Upper stone balcony ledge (solid!)
    T_PILLAR  = 4  # Gothic fluted pillar (background)
    T_WINDOW  = 5  # Crimson/Purple stained-glass arch window (background)
    T_STAIR   = 6  # Diagonal stone stairs (climbable!)
    T_DRAPE   = 7  # Crimson velvet castle tapestry (background)
    T_MOON    = 8  # Full gothic moon in courtyard sky
    T_FENCE   = 9  # Iron courtyard fence (background)

    base_tiles = {}
    def add_t(tid, art, cols):
        b = bits_from_art(art)
        c = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)
        base_tiles[tid] = (b, c)

    add_t(T_SKY, ["........"]*8, 0x11)
    add_t(T_FLOOR, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "##.##.##",
    ], [0xF1, 0xE1, 0xE1, 0x41, 0xE1, 0xE1, 0x41, 0x41])
    add_t(T_BRICK, [
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "###.####",
        "########",
    ], [0x41, 0x51, 0x41, 0x51, 0x41, 0x41, 0x51, 0x41])
    add_t(T_LEDGE, [
        "########",
        "#.####.#",
        "########",
        "##.##.##",
        ".######.",
        "........",
        "........",
        "........",
    ], [0xF1, 0xE1, 0x51, 0x41, 0x41, 0x11, 0x11, 0x11])
    add_t(T_PILLAR, [
        "..####..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..####..",
    ], 0x41)
    add_t(T_WINDOW, [
        "..####..",
        ".##..##.",
        "##.##.##",
        "##.##.##",
        "########",
        "##.##.##",
        "##.##.##",
        "########",
    ], [0xD1, 0xD1, 0x81, 0x81, 0x61, 0x81, 0x81, 0x61])
    add_t(T_STAIR, [
        "......##",
        ".....###",
        "....####",
        "...####.",
        "..####..",
        ".####...",
        "####....",
        "###.....",
    ], [0xF1, 0xE1, 0xE1, 0xE1, 0xA1, 0xA1, 0x61, 0x61])
    add_t(T_DRAPE, [
        "########",
        "#.####.#",
        "#.####.#",
        "#.####.#",
        "#.####.#",
        ".######.",
        "..####..",
        "...##...",
    ], [0xB1, 0x81, 0x81, 0x61, 0x81, 0x61, 0x61, 0xB1])
    add_t(T_MOON, [
        "..####..",
        ".######.",
        "########",
        "########",
        "########",
        "########",
        ".######.",
        "..####..",
    ], 0xB1)
    add_t(T_FENCE, [
        "........",
        ".#....#.",
        "########",
        ".#....#.",
        ".#....#.",
        "########",
        ".#....#.",
        ".#....#.",
    ], 0x41)

    # Build 128 cols x 16 rows Gothic Castle Stage:
    # Cols 0..31: Moonlit Courtyard (Iron fence + Full Moon)
    # Cols 32..95: Grand Castle Hall (Pillars, Stained Glass Windows, Upper Balconies, Stairs)
    # Cols 96..127: Vampire Lord Chamber (Crimson Drapes + Boss Arena)
    W, H = 128, 16
    stage = [[T_SKY]*W for _ in range(H)]

    # Full Moon in courtyard sky
    stage[2][18] = T_MOON

    # Courtyard iron fence (cols 2..30, row 12)
    for c in range(2, 30, 2):
        stage[12][c] = T_FENCE

    # Grand Hall Pillars & Stained Glass Windows (cols 32..94)
    for c in range(34, 94, 10):
        for r in range(2, 13):
            stage[r][c] = T_PILLAR
        stage[4][c + 5] = T_WINDOW
        stage[5][c + 5] = T_WINDOW

    # Crimson Drapes in Boss Chamber (cols 98..124)
    for c in range(98, 125, 6):
        stage[3][c] = T_DRAPE
        stage[4][c] = T_DRAPE

    # Solid Castle Floor (rows 13..15 across entire 128 cols)
    for c in range(W):
        stage[13][c] = T_FLOOR
        stage[14][c] = T_BRICK
        stage[15][c] = T_BRICK

    # Upper Stone Balconies & Diagonal Staircases!
    for (r, c0, c1) in [
        (9, 24, 42),
        (9, 54, 74),
        (6, 62, 72),
        (9, 82, 96),
        (9, 104, 118),
    ]:
        for c in range(c0, c1):
            stage[r][c] = T_LEDGE

    # Diagonal staircases leading up to balconies (cols 20..23 -> row 9, cols 50..53 -> row 9)
    for i in range(4):
        stage[12 - i][20 + i] = T_STAIR
        stage[12 - i][50 + i] = T_STAIR
        stage[12 - i][78 + i] = T_STAIR

    # Collect adjacent horizontal pairs & deduplicate 1px 8-phase tiles!
    pairs_used = set()
    for r in range(H):
        for c in range(W - 1):
            pairs_used.add((stage[r][c], stage[r][c+1]))
        pairs_used.add((stage[r][W-1], stage[r][W-1]))

    pat_to_id = {}
    pgt_list = []
    pct_list = []
    def intern_pat(p_bytes, c_bytes):
        key = (p_bytes, c_bytes)
        if key not in pat_to_id:
            pat_to_id[key] = len(pgt_list)
            pgt_list.append(p_bytes)
            pct_list.append(c_bytes)
        return pat_to_id[key]

    intern_pat(base_tiles[T_SKY][0], base_tiles[T_SKY][1])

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

    print(f"Dracula 1px 8-phase unique patterns: {len(pgt_list)} / 256 (pairs used: {len(pairs_used)})")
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

    # Build Gothic Sprites (32 patterns * 8B = 256B)
    sgt = bytearray(256)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..1: Vampire Hunter Right (walk 1 & 2)
    h_r1 = bits_from_art([
        "..####..",
        "..###...",
        ".#####..",
        ".#####..",
        "..####..",
        "..#.#...",
        ".#...#..",
        "........",
    ])
    h_r2 = bits_from_art([
        "..####..",
        "..###...",
        ".#####..",
        ".#####..",
        "..####..",
        ".#..#...",
        "#....#..",
        "........",
    ])
    set_spr(0, h_r1)
    set_spr(1, h_r2)
    set_spr(2, flip_h(h_r1))
    set_spr(3, flip_h(h_r2))

    # 4..5: Hunter Whip-Swing Pose (Right / Left)
    h_wr = bits_from_art([
        "..####..",
        "..###...",
        ".#######",
        ".#####..",
        "..###...",
        ".#...#..",
        "#.....#.",
        "........",
    ])
    set_spr(4, h_wr)
    set_spr(5, flip_h(h_wr))

    # 6: Whip Chain Segment (extended horizontal glowing whip!)
    set_spr(6, bits_from_art([
        "........",
        "........",
        "########",
        "#.####.#",
        "........",
        "........",
        "........",
        "........",
    ]))
    # 7: Whip Tip (Morning Star spike!)
    set_spr(7, bits_from_art([
        "........",
        ".....#..",
        "########",
        ".....#..",
        "........",
        "........",
        "........",
        "........",
    ]))
    # 8: Silver Throwing Dagger (Sub-Weapon!)
    set_spr(8, bits_from_art([
        "........",
        "..#.....",
        "########",
        "..#.....",
        "........",
        "........",
        "........",
        "........",
    ]))
    # 9: Flickering Castle Candle (breakable!)
    set_spr(9, bits_from_art([
        "...##...",
        "..####..",
        "...##...",
        "..####..",
        "..####..",
        "..####..",
        ".######.",
        "........",
    ]))
    # 10: Collectible Heart (+5 Hearts!)
    set_spr(10, bits_from_art([
        "........",
        ".##..##.",
        "########",
        "########",
        ".######.",
        "..####..",
        "...##...",
        "........",
    ]))
    # 11: Shambling Zombie (Left)
    set_spr(11, bits_from_art([
        "...###..",
        "..####..",
        "######..",
        "..####..",
        "...###..",
        "..#.#...",
        ".#...#..",
        "........",
    ]))
    # 12: Swooping Vampire Bat
    set_spr(12, bits_from_art([
        "#......#",
        "##.##.##",
        "########",
        ".######.",
        "..#..#..",
        "........",
        "........",
        "........",
    ]))
    # 13: Castle Skeleton
    set_spr(13, bits_from_art([
        "..####..",
        "..#..#..",
        ".######.",
        "..####..",
        ".#.##.#.",
        "..#..#..",
        ".#....#.",
        "........",
    ]))
    # 14: Vampire Lord Boss (caped dark lord!)
    set_spr(14, bits_from_art([
        "..####..",
        ".##..##.",
        "########",
        "##.##.##",
        "########",
        "########",
        "##.##.##",
        "#......#",
    ]))
    # 15: Enemy Fireball / Bone
    set_spr(15, bits_from_art([
        "........",
        "..###...",
        ".#####..",
        ".##.##..",
        ".#####..",
        "..###...",
        "........",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "drac_pgt.bin"), "wb") as f: f.write(pgt_bin)
    with open(os.path.join(OUT_DIR, "drac_pct.bin"), "wb") as f: f.write(pct_bin)
    with open(os.path.join(OUT_DIR, "drac_phase_lut.bin"), "wb") as f: f.write(phase_lut)
    with open(os.path.join(OUT_DIR, "drac_pair_map.bin"), "wb") as f: f.write(pair_map_bin)
    with open(os.path.join(OUT_DIR, "drac_map.bin"), "wb") as f: f.write(map_bin)
    with open(os.path.join(OUT_DIR, "drac_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated drac_{pgt,pct,phase_lut,pair_map,map,sgt}.bin successfully!")

if __name__ == "__main__":
    build_dracula_stage_and_1px()
