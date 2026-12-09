#!/usr/bin/env python3
"""
PJ06 #7 Babylonian Castle Saga (Tower of Druaga & Quest of Ki) MSX1 SCREEN 2 Asset Generator
Generates crisp 8x8 BG tiles (PGT/PCT) and 8x8 Sprites (SGT) for:
  1) Tower of Druaga 8x8 -> build/druaga_assets/druaga_{pgt,pct,sgt}.bin
  2) Quest of Ki 8x8     -> build/druaga_assets/kai_{pgt,pct,sgt}.bin
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "druaga_assets")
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

def build_druaga_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Dark dungeon floor (pitch black)
    set_t(0, ["........"]*8, 0x11)
    # 1: Subtle dungeon floor dot
    set_t(1, [
        "........",
        "........",
        "........",
        "....#...",
        "........",
        "........",
        "........",
        "........",
    ], 0x41)
    # 2: Outer Indestructible Tower Wall (classic blue/cyan Babylonian masonry!)
    set_t(2, [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
    ], [0x71, 0x51, 0x51, 0x41, 0x41, 0x51, 0x41, 0x41])
    # 3: Inner Breakable Maze Wall (warm ochre/sandstone — smashable with Copper Mattock!)
    set_t(3, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "########",
    ], [0xB1, 0xA1, 0xA1, 0x61, 0xA1, 0xA1, 0x61, 0x61])
    # 4: Maze Corner Pillar (bright gold cap!)
    set_t(4, [
        ".######.",
        "########",
        "##.##.##",
        "########",
        "##.##.##",
        "########",
        ".######.",
        "........",
    ], [0xF1, 0xB1, 0xA1, 0xA1, 0x61, 0x61, 0x61, 0x11])
    # 5: Golden Key (bright yellow/white!)
    set_t(5, [
        "..####..",
        ".##..##.",
        "..####..",
        "...##...",
        "...####.",
        "...##...",
        "...####.",
        "........",
    ], [0xF1, 0xB1, 0xB1, 0xB1, 0xA1, 0xB1, 0xA1, 0x11])
    # 6: Closed Locked Tower Door (crimson/gold arch)
    set_t(6, [
        "..####..",
        ".######.",
        "########",
        "###..###",
        "########",
        "########",
        "########",
        "########",
    ], [0xB1, 0x81, 0x81, 0xB1, 0x61, 0x61, 0x61, 0x61])
    # 7: Open Unlocked Tower Door (glowing cyan archway!)
    set_t(7, [
        "..####..",
        ".##..##.",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
    ], [0xF1, 0x71, 0x71, 0x51, 0x71, 0x51, 0x71, 0x51])
    # 8: Hidden Treasure Chest (glowing gold/red!)
    set_t(8, [
        "........",
        ".######.",
        "########",
        "###..###",
        "########",
        "#.####.#",
        "########",
        "........",
    ], [0x11, 0xF1, 0xB1, 0x81, 0xB1, 0xA1, 0x61, 0x11])

    sgt = bytearray(256)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..3: Gilgamesh (Golden Knight: Right, Left, Up, Down)
    gil_r = bits_from_art([
        "..####..",
        ".######.",
        "..###.#.",
        ".######.",
        ".######.",
        "..####..",
        "..#..#..",
        ".##..##.",
    ])
    set_spr(0, gil_r)
    set_spr(1, flip_h(gil_r))
    set_spr(2, bits_from_art([
        "..####..",
        ".######.",
        ".######.",
        ".######.",
        "..####..",
        "..####..",
        "..#..#..",
        ".##..##.",
    ]))
    set_spr(3, bits_from_art([
        "..####..",
        ".######.",
        ".##..##.",
        ".######.",
        ".######.",
        "..####..",
        "..#..#..",
        ".##..##.",
    ]))
    # 4..7: Gil's Extended Golden Sword (Right, Left, Up, Down)
    set_spr(4, bits_from_art([
        "........",
        "........",
        "..#.....",
        "########",
        "..#.....",
        "........",
        "........",
        "........",
    ]))
    set_spr(5, flip_h(sgt[4*8:5*8]))
    set_spr(6, bits_from_art([
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        ".######.",
        "...##...",
        "........",
    ]))
    set_spr(7, bits_from_art([
        "........",
        "...##...",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
    ]))
    # 8: Green/Black Slime (classic Druaga blob!)
    set_spr(8, bits_from_art([
        "........",
        "........",
        "...##...",
        "..####..",
        ".##..##.",
        "########",
        "########",
        ".######.",
    ]))
    # 9: Blue Knight (armored patrol!)
    set_spr(9, bits_from_art([
        "..####..",
        ".##..##.",
        ".######.",
        "########",
        ".######.",
        "..####..",
        "..#..#..",
        ".##..##.",
    ]))
    # 10: Druaga Mage / Wizard
    set_spr(10, bits_from_art([
        "...##...",
        "..####..",
        ".######.",
        "..#..#..",
        ".######.",
        ".######.",
        "########",
        ".#.##.#.",
    ]))

    with open(os.path.join(OUT_DIR, "druaga_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "druaga_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "druaga_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated druaga_{pgt,pct,sgt}.bin")

def build_kai_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Tower dark interior
    set_t(0, ["........"]*8, 0x11)
    # 1: Classic Quest of Ki Terracotta Brick Block (solid!)
    set_t(1, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "########",
    ], [0x91, 0x81, 0x61, 0x61, 0x81, 0x61, 0x61, 0x61])
    # 2: Tower Stone Trim / Outer Wall
    set_t(2, [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
    ], [0xE1, 0x51, 0x51, 0x41, 0x41, 0x51, 0x41, 0x41])
    # 3: Thin Floating Brick Ledge (solid!)
    set_t(3, [
        "########",
        "#.####.#",
        "########",
        ".######.",
        "........",
        "........",
        "........",
        "........",
    ], [0xB1, 0xA1, 0x61, 0x61, 0x11, 0x11, 0x11, 0x11])
    # 4: Floor Spikes (hazard!)
    set_t(4, [
        "........",
        "........",
        ".#....#.",
        ".#.##.#.",
        "########",
        "########",
        "########",
        "########",
    ], [0x11, 0x11, 0xF1, 0x91, 0x81, 0x61, 0x61, 0x61])
    # 5: Golden Key
    set_t(5, [
        "..####..",
        ".##..##.",
        "..####..",
        "...##...",
        "...####.",
        "...##...",
        "...####.",
        "........",
    ], [0xF1, 0xB1, 0xB1, 0xB1, 0xA1, 0xB1, 0xA1, 0x11])
    # 6: Closed Exit Door
    set_t(6, [
        "..####..",
        ".######.",
        "########",
        "###..###",
        "########",
        "########",
        "########",
        "########",
    ], [0xB1, 0x81, 0x81, 0xB1, 0x61, 0x61, 0x61, 0x61])
    # 7: Open Exit Door (glowing cyan!)
    set_t(7, [
        "..####..",
        ".##..##.",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
    ], [0xF1, 0x71, 0x71, 0x51, 0x71, 0x51, 0x71, 0x51])
    # 8: Treasure Chest (+500 bonus!)
    set_t(8, [
        "........",
        ".######.",
        "########",
        "###..###",
        "########",
        "#.####.#",
        "########",
        "........",
    ], [0x11, 0xF1, 0xB1, 0x81, 0xB1, 0xA1, 0x61, 0x11])

    sgt = bytearray(128)
    def set_spr(sid, pat):
        sgt[sid*8:(sid+1)*8] = pat

    # 0..3: Princess Ki (Kai) Right/Left walk & float-jump pose!
    k_r1 = bits_from_art([
        "..####..",
        ".######.",
        "..####..",
        ".######.",
        "..####..",
        ".######.",
        ".######.",
        "..#..#..",
    ])
    k_r2 = bits_from_art([
        "..####..",
        ".######.",
        "..####..",
        "########",
        ".######.",
        ".######.",
        "..#..#..",
        ".#....#.",
    ])
    set_spr(0, k_r1)
    set_spr(1, k_r2)
    set_spr(2, flip_h(k_r1))
    set_spr(3, flip_h(k_r2))
    # 4: Green Slime
    set_spr(4, bits_from_art([
        "........",
        "........",
        "...##...",
        "..####..",
        ".##..##.",
        "########",
        "########",
        ".######.",
    ]))
    # 5: Swooping Tower Bat
    set_spr(5, bits_from_art([
        "#......#",
        "##.##.##",
        "########",
        ".######.",
        "..#..#..",
        "........",
        "........",
        "........",
    ]))
    # 6: Floating Blue Spark
    set_spr(6, bits_from_art([
        "...##...",
        ".#.##.#.",
        "..####..",
        "########",
        "..####..",
        ".#.##.#.",
        "...##...",
        "........",
    ]))

    with open(os.path.join(OUT_DIR, "kai_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "kai_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "kai_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated kai_{pgt,pct,sgt}.bin")

if __name__ == "__main__":
    build_druaga_assets()
    build_kai_assets()
