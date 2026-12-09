#!/usr/bin/env python3
"""
PJ06 Fixed-Screen Action (#5 Batch 2) MSX1 SCREEN 2 Asset Generator
Generates crisp 8x8 BG tiles (PGT/PCT) and 8x8 Sprites (SGT) for:
  1) Mario Bros 8x8 (Sewer Bros) -> build/fixed_assets/mbros_{pgt,pct,sgt}.bin
  2) Super Arabian 8x8           -> build/fixed_assets/arab_{pgt,pct,sgt}.bin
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

def build_mbros_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_tile(tid, art, col_list):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        if isinstance(col_list, int):
            pct[tid*8:(tid+1)*8] = bytes([col_list]*8)
        else:
            pct[tid*8:(tid+1)*8] = bytes(col_list)

    # 0: Empty dark sewer
    set_tile(0, ["........"]*8, 0x11)
    # 1: Classic Blue Sewer Brick Platform
    set_tile(1, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "........",
    ], [0x71, 0x51, 0x51, 0x41, 0x51, 0x51, 0x41, 0x11])
    # 2: Ground Sewer Brick (warm terracotta/brown floor)
    set_tile(2, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "########",
    ], [0xB1, 0xA1, 0x61, 0x61, 0xA1, 0x61, 0x61, 0x61])
    # 3: Green Sewer Pipe Body (horizontal)
    set_tile(3, [
        "########",
        "########",
        "........",
        "########",
        "########",
        "########",
        "########",
        "........",
    ], [0x31, 0x21, 0x11, 0x31, 0x21, 0xC1, 0xC1, 0x11])
    # 4: Green Sewer Pipe Rim (mouth)
    set_tile(4, [
        ".######.",
        "########",
        "##....##",
        "########",
        "########",
        "##....##",
        "########",
        ".######.",
    ], [0x31, 0x31, 0x21, 0x31, 0x21, 0xC1, 0xC1, 0xC1])
    # 5: POW Block (bright cyan/white glowing block!)
    set_tile(5, [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
        "........",
    ], [0xF1, 0x71, 0xF1, 0xB1, 0xF1, 0x71, 0x51, 0x11])
    # 6: POW Block (cracked / 1-2 left)
    set_tile(6, [
        "........",
        "########",
        "#.#..#.#",
        "#.####.#",
        "#.#..#.#",
        "########",
        "........",
        "........",
    ], [0x11, 0xB1, 0xF1, 0x91, 0xF1, 0x71, 0x11, 0x11])

    sgt = bytearray(128)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..3: Plumber Hero (R1, R2, L1, L2)
    p_r1 = bits_from_art([
        "..####..",
        ".######.",
        "..###...",
        ".#####..",
        ".#.###..",
        "..####..",
        "..#..#..",
        ".##..##.",
    ])
    p_r2 = bits_from_art([
        "..####..",
        ".######.",
        "..###...",
        "######..",
        "..####..",
        ".##..##.",
        "#.....#.",
        "........",
    ])
    set_spr(0, p_r1)
    set_spr(1, p_r2)
    set_spr(2, flip_h(p_r1))
    set_spr(3, flip_h(p_r2))

    # 4..5: Shellcreeper Turtle (Right / Left)
    t_r = bits_from_art([
        "........",
        "..####..",
        ".######.",
        "#######.",
        "########",
        ".######.",
        ".#....#.",
        "........",
    ])
    set_spr(4, t_r)
    set_spr(5, flip_h(t_r))

    # 6: Flipped Turtle on its back (kicking legs up!)
    set_spr(6, bits_from_art([
        "........",
        ".#....#.",
        "..#..#..",
        ".######.",
        "########",
        ".######.",
        "..####..",
        "........",
    ]))

    # 7: Sidestepper Crab
    set_spr(7, bits_from_art([
        "#......#",
        "##.##.##",
        ".######.",
        "########",
        ".######.",
        "..#..#..",
        ".#....#.",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "mbros_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "mbros_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "mbros_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated mbros_{pgt,pct,sgt}.bin")

def build_arabian_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_tile(tid, art, col_list):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        if isinstance(col_list, int):
            pct[tid*8:(tid+1)*8] = bytes([col_list]*8)
        else:
            pct[tid*8:(tid+1)*8] = bytes(col_list)

    # 0: Deep palace night sky
    set_tile(0, ["........"]*8, 0x11)
    # 1: Ornate Palace Floor Tile (sandstone + turquoise trim!)
    set_tile(1, [
        "########",
        "#.####.#",
        "########",
        "##.##.##",
        "########",
        ".######.",
        "........",
        "........",
    ], [0xB1, 0x71, 0xA1, 0x61, 0xA1, 0x61, 0x11, 0x11])
    # 2: Vertical Golden Rope / Palace Ladder
    set_tile(2, [
        "...##...",
        "..#..#..",
        "...##...",
        "..#..#..",
        "...##...",
        "..#..#..",
        "...##...",
        "..#..#..",
    ], [0xB1, 0xA1, 0xB1, 0xA1, 0xB1, 0xA1, 0xB1, 0xA1])
    # 3: Palace Arch Column (decorative side pillar)
    set_tile(3, [
        ".######.",
        "..####..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..####..",
        ".######.",
    ], [0xF1, 0xE1, 0x71, 0x51, 0x71, 0x51, 0xE1, 0xF1])
    # 4: Collectible Golden Pot (Arabian Magic Urn!)
    set_tile(4, [
        "..####..",
        "...##...",
        "..####..",
        ".######.",
        ".##..##.",
        ".######.",
        "..####..",
        ".######.",
    ], [0xF1, 0xB1, 0xB1, 0xA1, 0x91, 0xA1, 0xB1, 0xA1])
    # 5: Crescent Moon / Palace Star decoration
    set_tile(5, [
        "...###..",
        "..##....",
        ".##.....",
        ".##.....",
        ".##.....",
        "..##....",
        "...###..",
        "........",
    ], 0xB1)
    # 6: Magic Carpet / Goal Rug at top balcony!
    set_tile(6, [
        "########",
        "#.####.#",
        "##.##.##",
        "#.####.#",
        "########",
        "........",
        "........",
        "........",
    ], [0xD1, 0xB1, 0xF1, 0xB1, 0xD1, 0x11, 0x11, 0x11])

    sgt = bytearray(128)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..3: Arabian Prince (Turban + Vest: R1, R2/Kick, L1, L2/Kick)
    a_r1 = bits_from_art([
        "..####..",
        ".######.",
        "..###...",
        ".#####..",
        "..####..",
        "..###...",
        "..#..#..",
        ".##..##.",
    ])
    a_kick_r = bits_from_art([
        "..####..",
        ".######.",
        "..###...",
        ".#####..",
        "..######",
        ".####...",
        "#.......",
        "........",
    ])
    set_spr(0, a_r1)
    set_spr(1, a_kick_r)
    set_spr(2, flip_h(a_r1))
    set_spr(3, flip_h(a_kick_r))
    # 4: Prince Climbing Rope
    set_spr(4, bits_from_art([
        "..####..",
        ".######.",
        "..####..",
        ".######.",
        "..####..",
        "..#..#..",
        ".#....#.",
        "........",
    ]))
    # 5..6: Palace Guard (Scimitar patrol Right / Left)
    g_r = bits_from_art([
        "..###...",
        ".#####..",
        "..###.#.",
        ".######.",
        "..####..",
        "..###...",
        "..#..#..",
        ".#....#.",
    ])
    set_spr(5, g_r)
    set_spr(6, flip_h(g_r))
    # 7: Swooping Magic Bird / Genie
    set_spr(7, bits_from_art([
        "#......#",
        "##....##",
        ".######.",
        "..####..",
        "...##...",
        "........",
        "........",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "arab_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "arab_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "arab_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated arab_{pgt,pct,sgt}.bin")

if __name__ == "__main__":
    build_mbros_assets()
    build_arabian_assets()
