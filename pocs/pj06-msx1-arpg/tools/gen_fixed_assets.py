#!/usr/bin/env python3
"""
PJ06 Fixed-Screen Action (#5) MSX1 SCREEN 2 Asset Generator
Generates crisp 8x8 BG tiles (PGT/PCT) and 8x8 Sprites (SGT) for:
  1) Joust 8x8  -> build/fixed_assets/joust_{pgt,pct,sgt}.bin
  2) DKong 8x8  -> build/fixed_assets/dkong_{pgt,pct,sgt}.bin
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "fixed_assets")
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

def build_joust_assets():
    pgt = bytearray(256)  # 32 tiles * 8B
    pct = bytearray(256)
    def set_tile(tid, art, col_list):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        if isinstance(col_list, int):
            pct[tid*8:(tid+1)*8] = bytes([col_list]*8)
        else:
            pct[tid*8:(tid+1)*8] = bytes(col_list)

    # 0: Empty night sky
    set_tile(0, ["........"]*8, 0x11)
    # 1: Subtle star dot
    set_tile(1, [
        "........",
        "........",
        "...#....",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], 0x41)
    # 2: Rocky Floating Ledge (warm sandstone top + gray stone body)
    set_tile(2, [
        "########",
        "###..###",
        "#.####.#",
        "########",
        "####.###",
        ".######.",
        "..####..",
        "........",
    ], [0xB1, 0xA1, 0xA1, 0xE1, 0xE1, 0x61, 0x61, 0x11])
    # 3: Solid Stone Bridge (center/spawn platform)
    set_tile(3, [
        "########",
        "#.#..#.#",
        "########",
        "###..###",
        "########",
        ".######.",
        "........",
        "........",
    ], [0xF1, 0xE1, 0xA1, 0xA1, 0x61, 0x61, 0x11, 0x11])
    # 4: Glowing Spawn Pad
    set_tile(4, [
        "########",
        ".######.",
        "########",
        "##.##.##",
        "########",
        ".######.",
        "........",
        "........",
    ], [0x71, 0xF1, 0x71, 0x51, 0x51, 0x41, 0x11, 0x11])
    # 5: Molten Lava Surface
    set_tile(5, [
        "..##..##",
        ".####.##",
        "########",
        "##.##.##",
        "########",
        "#.####.#",
        "########",
        "########",
    ], [0xB1, 0x91, 0x81, 0x91, 0x81, 0x61, 0x61, 0x61])
    # 6: Lava Under-glow
    set_tile(6, ["########"]*8, 0x61)

    # Sprites (16 patterns * 8B = 128B)
    sgt = bytearray(128)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0: Player Ostrich Knight Right (wings up, lance forward!)
    p_up_r = bits_from_art([
        "..##....",
        "..###...",
        ".#######",
        "####....",
        ".#####..",
        "..####..",
        "..#..#..",
        ".#....#.",
    ])
    # 1: Player Ostrich Knight Right (wings down)
    p_dn_r = bits_from_art([
        "..##....",
        "..###...",
        ".#######",
        "..####..",
        "######..",
        ".#####..",
        "..#..#..",
        ".#....#.",
    ])
    set_spr(0, p_up_r)
    set_spr(1, p_dn_r)
    set_spr(2, flip_h(p_up_r))
    set_spr(3, flip_h(p_dn_r))

    # 4..7: Enemy Buzzard Knight (horned helm + heavier wings)
    e_up_r = bits_from_art([
        ".#.#....",
        ".####...",
        "########",
        "#####...",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
    ])
    e_dn_r = bits_from_art([
        ".#.#....",
        ".####...",
        "########",
        "..###...",
        "######..",
        "#####...",
        "..#.#...",
        ".#...#..",
    ])
    set_spr(4, e_up_r)
    set_spr(5, e_dn_r)
    set_spr(6, flip_h(e_up_r))
    set_spr(7, flip_h(e_dn_r))

    # 8: Egg (collectible!)
    set_spr(8, bits_from_art([
        "........",
        "...##...",
        "..####..",
        ".##.###.",
        ".######.",
        ".######.",
        "..####..",
        "........",
    ]))
    # 9: Spark / Clash
    set_spr(9, bits_from_art([
        "#..#..#.",
        ".#.#.#..",
        "..###...",
        "#######.",
        "..###...",
        ".#.#.#..",
        "#..#..#.",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "joust_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "joust_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "joust_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated joust_{pgt,pct,sgt}.bin")

def build_dkong_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_tile(tid, art, col_list):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        if isinstance(col_list, int):
            pct[tid*8:(tid+1)*8] = bytes([col_list]*8)
        else:
            pct[tid*8:(tid+1)*8] = bytes(col_list)

    # 0: Empty black
    set_tile(0, ["........"]*8, 0x11)
    # 1: Classic Crimson Steel Girder (I-beam truss!)
    set_tile(1, [
        "########",
        "########",
        "#.#..#.#",
        ".##..##.",
        "#.#..#.#",
        "########",
        "########",
        "........",
    ], [0x91, 0x81, 0x61, 0x61, 0x61, 0x81, 0x61, 0x11])
    # 2: Classic Cyan Ladder
    set_tile(2, [
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
    ], 0x71)
    # 3: Oil Drum with Flame
    set_tile(3, [
        "...##...",
        "..####..",
        ".######.",
        ".#.##.#.",
        ".######.",
        ".#.##.#.",
        ".######.",
        ".######.",
    ], [0xB1, 0x91, 0x51, 0x71, 0x51, 0x71, 0x51, 0x41])
    # 4: Stacked Barrels (beside Kong)
    set_tile(4, [
        ".######.",
        "##....##",
        "########",
        "##.##.##",
        "########",
        "##....##",
        ".######.",
        "........",
    ], [0xB1, 0xA1, 0xA1, 0x61, 0xA1, 0xA1, 0x61, 0x11])
    # 5..8: Kong 2x2 BG (16x16 gorilla!)
    set_tile(5, [ # Top-Left
        "...#####",
        "..######",
        ".##.#.##",
        ".#######",
        ".##.###.",
        "..######",
        ".#######",
        "########",
    ], [0x61, 0x61, 0xB1, 0x61, 0xA1, 0x61, 0x61, 0x61])
    set_tile(6, [ # Top-Right
        "#####...",
        "######..",
        "##.#.##.",
        "#######.",
        ".###.##.",
        "######..",
        "#######.",
        "########",
    ], [0x61, 0x61, 0xB1, 0x61, 0xA1, 0x61, 0x61, 0x61])
    set_tile(7, [ # Bottom-Left
        "####.###",
        "###.####",
        "###.####",
        ".#######",
        ".###.###",
        ".###..##",
        ".###....",
        "####....",
    ], [0x61, 0xA1, 0xA1, 0x61, 0x61, 0x61, 0xA1, 0xA1])
    set_tile(8, [ # Bottom-Right
        "###.####",
        "####.###",
        "####.###",
        "#######.",
        "###.###.",
        "##..###.",
        "....###.",
        "....####",
    ], [0x61, 0xA1, 0xA1, 0x61, 0x61, 0x61, 0xA1, 0xA1])
    # 9: Princess / Pauline
    set_tile(9, [
        "..####..",
        ".######.",
        "..####..",
        "...##...",
        "..####..",
        ".######.",
        ".######.",
        "..#..#..",
    ], [0xB1, 0xB1, 0xF1, 0xD1, 0xD1, 0xD1, 0xD1, 0xF1])
    # 10: Rescue Heart
    set_tile(10, [
        "........",
        ".##..##.",
        "########",
        "########",
        ".######.",
        "..####..",
        "...##...",
        "........",
    ], 0x91)
    # 11: Hammer Pickup
    set_tile(11, [
        ".######.",
        ".######.",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "........",
    ], [0xB1, 0xF1, 0xB1, 0xA1, 0xA1, 0xA1, 0xA1, 0x11])

    # 12..16: 5 Sloped Crimson Steel Girder Tiles (4px-tall I-beam at vertical offset dy=0..4!)
    girder_rows = [
        ("########", 0x91),
        ("#.#..#.#", 0x81),
        (".##..##.", 0x61),
        ("########", 0x81),
    ]
    for dy in range(5):
        art = ["........"] * 8
        cols = [0x11] * 8
        for k, (pat, col) in enumerate(girder_rows):
            art[dy + k] = pat
            cols[dy + k] = col
        set_tile(12 + dy, art, cols)

    # Sprites (16 patterns * 8B = 128B)
    sgt = bytearray(128)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0: Jumpman Right stand
    j_r1 = bits_from_art([
        "..####..",
        ".#####..",
        "..###...",
        ".#####..",
        ".#.###..",
        "..####..",
        "..#..#..",
        ".##..##.",
    ])
    # 1: Jumpman Right run/jump
    j_r2 = bits_from_art([
        "..####..",
        ".#####..",
        "..###...",
        "######..",
        "..####..",
        ".##..##.",
        "#.....#.",
        "........",
    ])
    set_spr(0, j_r1)
    set_spr(1, j_r2)
    set_spr(2, flip_h(j_r1))
    set_spr(3, flip_h(j_r2))
    # 4: Jumpman Climb
    set_spr(4, bits_from_art([
        "..####..",
        "..####..",
        ".######.",
        "#.#..#.#",
        "..####..",
        "..####..",
        ".##..##.",
        ".#....#.",
    ]))
    # 5: Rolling Barrel frame 1
    set_spr(5, bits_from_art([
        "..####..",
        ".######.",
        "##.##.##",
        "########",
        "########",
        "##.##.##",
        ".######.",
        "..####..",
    ]))
    # 6: Rolling Barrel frame 2 (rotated cross)
    set_spr(6, bits_from_art([
        "..####..",
        ".##..##.",
        "###..###",
        "##.##.##",
        "##.##.##",
        "###..###",
        ".##..##.",
        "..####..",
    ]))
    # 7: Active Hammer Swing icon
    set_spr(7, bits_from_art([
        ".######.",
        ".######.",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "........",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "dkong_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "dkong_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "dkong_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated dkong_{pgt,pct,sgt}.bin")

if __name__ == "__main__":
    build_joust_assets()
    build_dkong_assets()
