#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — LODE RUNNER 8x8 MSX1 SCREEN 2 Asset Generator
Generates crisp 8x8 monotone+accent tiles (PGT/PCT) and sprites (SGT) for:
  build/lr_assets/{lr_pgt,lr_pct,lr_sgt}.bin
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "lr_assets")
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

def build_loderunner_assets():
    pgt = bytearray(256)
    pct = bytearray(256)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Empty dark cavern
    set_t(0, ["........"]*8, 0x11)

    # 1: Diggable Brick (classic Lode Runner mortar brickwork — warm Dark Red $61 / Light Red accent)
    set_t(1, [
        "###.####",
        "###.####",
        "###.####",
        "........",
        "####.###",
        "####.###",
        "####.###",
        "........",
    ], [0x81,0x61,0x61,0x11,0x81,0x61,0x61,0x11])

    # 2: Solid Concrete / Bedrock (unbreakable steel-stone blocks — Gray $E1)
    set_t(2, [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
    ], [0xF1,0xE1,0xE1,0x41,0x41,0xE1,0xE1,0x41])

    # 3: Ladder (crisp White/Light-Gray rungs $F1)
    set_t(3, [
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
    ], 0xF1)

    # 4: Monkey Bar / Rope (crisp horizontal Cyan bar near top of tile $71)
    set_t(4, [
        "........",
        "########",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], 0x71)

    # 5: Gold Chest / Treasure (bright Yellow/Gold $B1/$A1)
    set_t(5, [
        "........",
        "........",
        "..####..",
        ".######.",
        ".##..##.",
        "########",
        "########",
        "........",
    ], [0x11,0x11,0xB1,0xB1,0xF1,0xA1,0xA1,0x11])

    # 6: Escape Ladder (bright Cyan glowing ladder revealed when all gold collected!)
    set_t(6, [
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
    ], 0x71)

    # 7: Dug Hole (empty dark pit with subtle crumbled side corners)
    set_t(7, [
        "#......#",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ], 0x61)

    # 8: Regenerating Brick (half-filled crumbling brick warning before snapping shut!)
    set_t(8, [
        "........",
        "........",
        ".#..#.#.",
        "........",
        "##.#.##.",
        ".######.",
        "###.###.",
        "........",
    ], [0x11,0x11,0x91,0x11,0x81,0x61,0x61,0x11])

    # 9: Border Pillar (subtle dark-blue/gray decorative shaft wall on cols 0..1 & 30..31)
    set_t(9, [
        "##.##.##",
        "##.##.##",
        "........",
        ".##.##.#",
        ".##.##.#",
        "........",
        "##.##.##",
        "........",
    ], 0x41)

    # --- Hardware Sprites (8x8): Runner, Guards, Dig Laser Spark ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: Runner Run Right A
    set_spr(0, [
        "..###...",
        "..###...",
        "...#....",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
        "#.....#.",
    ])
    # 1: Runner Run Right B
    set_spr(1, [
        "..###...",
        "..###...",
        "...#....",
        "..####..",
        "..###...",
        "...#....",
        "..#.#...",
        "..#.#...",
    ])
    # 2: Runner Run Left A
    set_spr(2, [
        "...###..",
        "...###..",
        "....#...",
        "..#####.",
        "...###..",
        "...#.#..",
        "..#...#.",
        ".#.....#",
    ])
    # 3: Runner Run Left B
    set_spr(3, [
        "...###..",
        "...###..",
        "....#...",
        "..####..",
        "...###..",
        "....#...",
        "...#.#..",
        "...#.#..",
    ])
    # 4: Runner Climb Ladder A
    set_spr(4, [
        "..###...",
        ".#.#.#..",
        ".#####..",
        "..###...",
        "..###...",
        ".#...#..",
        ".#......",
        ".....#..",
    ])
    # 5: Runner Climb Ladder B
    set_spr(5, [
        "..###...",
        ".#.#.#..",
        ".#####..",
        "..###...",
        "..###...",
        ".#...#..",
        ".....#..",
        ".#......",
    ])
    # 6: Runner Hang on Bar / Rope
    set_spr(6, [
        ".#...#..",
        "..###...",
        "..###...",
        "..###...",
        "...#....",
        "..#.#...",
        ".#...#..",
        "........",
    ])
    # 7: Runner Fall
    set_spr(7, [
        ".#...#..",
        "..###...",
        ".#####..",
        "..###...",
        "..#.#...",
        ".#...#..",
        "........",
        "........",
    ])
    # 8: Guard Walk A (Red/Magenta menace with helmet!)
    set_spr(8, [
        ".#####..",
        "..###...",
        ".#####..",
        "#######.",
        "..###...",
        ".##.##..",
        ".#...#..",
        "#.....#.",
    ])
    # 9: Guard Walk B
    set_spr(9, [
        ".#####..",
        "..###...",
        ".#####..",
        ".#####..",
        "..###...",
        "..#.#...",
        "..#.#...",
        ".#...#..",
    ])
    # 10: Guard Trapped in Pit (shaking/arms up!)
    set_spr(10, [
        "#.....#.",
        ".#####..",
        "..###...",
        ".#####..",
        "..###...",
        "..###...",
        "........",
        "........",
    ])
    # 11: Dig Laser Spark!
    set_spr(11, [
        "#..#..#.",
        ".#.#.#..",
        "..###...",
        ".#####..",
        "..###...",
        ".#.#.#..",
        "#..#..#.",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "lr_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "lr_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "lr_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Lode Runner 8x8 assets in build/lr_assets/")

if __name__ == "__main__":
    build_loderunner_assets()
