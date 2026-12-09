#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — TOWER OF BABEL 8x8 (Rev 2) MSX1 SCREEN 2 Asset Generator
Rev 2: True L-Shaped Stepped L-Stones (|_ and _|, open inner step notch!)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "babel_assets")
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

def build_babel_assets():
    pgt = bytearray(256)
    pct = bytearray(256)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Empty dark Babylonian chamber
    set_t(0, ["........"]*8, 0x11)

    # 1: Ancient Masonry Floor / Wall (gray-blue chiseled stone)
    set_t(1, [
        "########",
        "#......#",
        "###..###",
        "#......#",
        "########",
        "..#..#..",
        "###..###",
        "........",
    ], [0xF1,0xE1,0xE1,0x41,0xE1,0x41,0xE1,0x11])

    # 2: True L-Shaped Stepped Stone (|_ facing Right: vertical pillar left, open step notch inside!)
    set_t(2, [
        "###.....",
        "#.#.....",
        "#.#.....",
        "#.#.....",
        "#.#.....",
        "#.######",
        "#......#",
        "########",
    ], [0xF1,0xB1,0xB1,0xA1,0xA1,0xF1,0xA1,0x61])

    # 3: Hanging Vine / Ladder (emerald green climbing vine — pierces platforms cleanly!)
    set_t(3, [
        "..#..#..",
        ".######.",
        "..#..#..",
        ".##..##.",
        "..#..#..",
        ".######.",
        "..#..#..",
        "..#..#..",
    ], [0x31,0x21,0x31,0x31,0x21,0x31,0x21,0x21])

    # 4: Glowing Cyan Exit Archway (Summit Door!)
    set_t(4, [
        "..####..",
        ".######.",
        "##....##",
        "##.##.##",
        "##.##.##",
        "##....##",
        "##....##",
        "########",
    ], [0xF1,0x71,0x71,0xF1,0x71,0x51,0x51,0x71])

    # 5: Sacred Crystal (Magenta/White bonus + Power restore!)
    set_t(5, [
        "........",
        "...##...",
        "..####..",
        ".##..##.",
        ".######.",
        "..####..",
        "...##...",
        "........",
    ], [0x11,0xF1,0xD1,0xF1,0xD1,0xD1,0x51,0x11])

    # 6: Outer Babylonian Tower Pillar (deep blue carved border)
    set_t(6, [
        "##.##.##",
        "##.##.##",
        "........",
        ".##.##.#",
        ".##.##.#",
        "........",
        "##.##.##",
        "........",
    ], 0x41)

    # 7: True L-Shaped Stepped Stone (_| facing Left: vertical pillar right, open step notch inside!)
    set_t(7, [
        ".....###",
        ".....#.#",
        ".....#.#",
        ".....#.#",
        ".....#.#",
        "######.#",
        "#......#",
        "########",
    ], [0xF1,0xB1,0xB1,0xA1,0xA1,0xF1,0xA1,0x61])

    # --- Hardware Sprites (8x8): Indy, Carried L-Stone, Batas Guardians ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    set_spr(0, [
        ".######.",
        "..####..",
        "..###...",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
        "#.....#.",
    ])
    set_spr(1, [
        ".######.",
        "..####..",
        "..###...",
        "..####..",
        "..###...",
        "...#....",
        "..#.#...",
        "..#.#...",
    ])
    set_spr(2, [
        ".######.",
        "..####..",
        "...###..",
        "..#####.",
        "...###..",
        "...#.#..",
        "..#...#.",
        ".#.....#",
    ])
    set_spr(3, [
        ".######.",
        "..####..",
        "...###..",
        "..####..",
        "...###..",
        "....#...",
        "...#.#..",
        "...#.#..",
    ])
    set_spr(4, [
        ".######.",
        "..####..",
        ".#.##.#.",
        ".######.",
        "..####..",
        ".#...#..",
        ".#......",
        ".....#..",
    ])
    set_spr(5, [
        ".######.",
        "..####..",
        ".#.##.#.",
        ".######.",
        "..####..",
        ".#...#..",
        ".....#..",
        ".#......",
    ])
    # 6: Carried L-Stone Overhead Sprite (|_ shape!)
    set_spr(6, [
        "###.....",
        "#.#.....",
        "#.#.....",
        "#.#.....",
        "#.#.....",
        "#.######",
        "#......#",
        "########",
    ])
    # 7..8: Batas Guardian A/B
    set_spr(7, [
        "#......#",
        "##.##.##",
        ".######.",
        "##.##.##",
        "########",
        ".######.",
        ".#....#.",
        "#......#",
    ])
    set_spr(8, [
        ".#....#.",
        "##.##.##",
        ".######.",
        "##.##.##",
        "########",
        ".######.",
        "..#..#..",
        ".#....#.",
    ])

    with open(os.path.join(OUT_DIR, "babel_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "babel_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "babel_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Tower of Babel Rev 2 assets (true L-shaped stepped stones |_ & _|)!")

if __name__ == "__main__":
    build_babel_assets()
