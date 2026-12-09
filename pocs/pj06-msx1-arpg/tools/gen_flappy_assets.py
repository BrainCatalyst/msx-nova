#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — FLAPPY 8x8 (4px Half-Tile Engine) MSX1 SCREEN 2 Asset Generator
Generates 14 crisp 8x8 BG tiles (including 4px half-shifted Brown & Blue Stone composites!)
and 8x8 hardware sprites for build/fl_assets/{fl_pgt,fl_pct,fl_sgt}.bin
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "fl_assets")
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

def build_flappy_assets():
    pgt = bytearray(256)
    pct = bytearray(256)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    # 0: Empty dark chamber floor
    set_t(0, ["........"]*8, 0x11)

    # 1: Solid Wall Block (crisp gray/white beveled stone $E1/$F1)
    set_t(1, [
        "########",
        "#......#",
        "#.####.#",
        "#.#..#.#",
        "#.#..#.#",
        "#.####.#",
        "#......#",
        "########",
    ], [0xF1,0xE1,0xE1,0x41,0x41,0xE1,0xE1,0x41])

    # Brown Stone art (8px wide -> Left 4px + Right 4px!)
    brown_full = [
        ".######.",
        "##....##",
        "#..##..#",
        "#.####.#",
        "#.####.#",
        "#..##..#",
        "##....##",
        ".######.",
    ]
    brown_cols = [0xB1,0xA1,0xA1,0x61,0x61,0x61,0x61,0x61]

    # Blue Stone art (8px wide -> Left 4px + Right 4px!)
    blue_full = [
        ".######.",
        "########",
        "##.##.##",
        "#.####.#",
        "#.####.#",
        "##.##.##",
        "########",
        ".######.",
    ]
    blue_cols = [0xF1,0x71,0x71,0x51,0x51,0x51,0x41,0x41]

    # 2: Aligned Brown Stone
    set_t(2, brown_full, brown_cols)
    # 3: Aligned Blue Stone
    set_t(3, blue_full, blue_cols)

    # 4: Blue Goal Spot (glowing Cyan/Blue floor target frame $71)
    set_t(4, [
        "##....##",
        "#......#",
        "..#..#..",
        "...##...",
        "...##...",
        "..#..#..",
        "#......#",
        "##....##",
    ], 0x71)

    # 5: Sleeping Mushroom (classic red-cap / white-stem mushroom $81/$F1!)
    set_t(5, [
        "........",
        "..####..",
        ".##..##.",
        "########",
        "########",
        "...##...",
        "..####..",
        "........",
    ], [0x11,0x81,0x91,0x81,0x81,0xF1,0xF1,0x11])

    # 6: Outer decorative border pillar
    set_t(6, [
        "###.###.",
        "###.###.",
        "........",
        ".###.###",
        ".###.###",
        "........",
        "###.###.",
        "........",
    ], 0x41)

    # --- 4px HALF-SHIFTED STONE COMPOSITE TILES (7..13) ---
    # 7: Empty Left 4px + Brown Stone LEFT half on Right 4px
    set_t(7, ["...." + r[:4] for r in brown_full], brown_cols)
    # 8: Brown Stone RIGHT half on Left 4px + Empty Right 4px
    set_t(8, [r[4:] + "...." for r in brown_full], brown_cols)
    # 9: Empty Left 4px + Blue Stone LEFT half on Right 4px
    set_t(9, ["...." + r[:4] for r in blue_full], blue_cols)
    # 10: Blue Stone RIGHT half on Left 4px + Empty Right 4px
    set_t(10, [r[4:] + "...." for r in blue_full], blue_cols)
    # 11: Brown RIGHT half + Brown LEFT half (two half-shifted Brown Stones touching!)
    set_t(11, [r[4:] + r[:4] for r in brown_full], brown_cols)
    # 12: Blue RIGHT half + Brown LEFT half (touching at 4px boundary -> bright white/cyan highlight)
    set_t(12, [b[4:] + r[:4] for b, r in zip(blue_full, brown_full)], [0xF1,0x71,0x71,0xB1,0xB1,0x71,0x71,0xE1])
    # 13: Brown RIGHT half + Blue LEFT half (touching at 4px boundary)
    set_t(13, [r[4:] + b[:4] for r, b in zip(brown_full, blue_full)], [0xF1,0xB1,0xB1,0x71,0x71,0xB1,0xB1,0xE1])

    # --- Hardware Sprites (8x8): Flappy, Unicorns, Sleeping Zzz, Thrown Mushroom ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    set_spr(0, [
        ".##..##.",
        ".######.",
        "###.#.##",
        "########",
        "########",
        ".######.",
        "..#..#..",
        ".##..##.",
    ])
    set_spr(1, [
        ".##..##.",
        ".######.",
        "###.#.##",
        "########",
        "########",
        ".######.",
        "...##...",
        "..#..#..",
    ])
    set_spr(2, [
        ".##..##.",
        ".######.",
        "##.#.###",
        "########",
        "########",
        ".######.",
        "..#..#..",
        ".##..##.",
    ])
    set_spr(3, [
        ".##..##.",
        ".######.",
        "##.#.###",
        "########",
        "########",
        ".######.",
        "...##...",
        "..#..#..",
    ])
    set_spr(4, [
        "...##...",
        "..####..",
        ".##..##.",
        "########",
        "########",
        ".######.",
        ".#....#.",
        "#......#",
    ])
    set_spr(5, [
        "...##...",
        "..####..",
        ".##..##.",
        "########",
        "########",
        ".######.",
        "..#..#..",
        ".#....#.",
    ])
    set_spr(6, [
        ".....###",
        "......#.",
        ".....###",
        "..####..",
        ".######.",
        "########",
        ".######.",
        "........",
    ])
    set_spr(7, [
        "........",
        "..####..",
        ".######.",
        "########",
        "...##...",
        "..####..",
        "........",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "fl_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "fl_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "fl_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Flappy 8x8 (4px Half-Tile Engine) assets in build/fl_assets/")

if __name__ == "__main__":
    build_flappy_assets()
