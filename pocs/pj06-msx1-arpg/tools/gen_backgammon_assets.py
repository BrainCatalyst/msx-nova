#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#4) — BACKGAMMON 8x8 MSX1 SCREEN 2 Asset Generator
Generates 96 crisp 8x8 BG tiles (768B PGT + 768B PCT) and 4 hardware sprites:
  - Sleek dark tabletop board (Black 0x01 ground -> ZERO TMS9918A color clash!)
  - Alternating 2x6 tapered triangular spikes: Dark Red (0x61) & Warm Gold (0xA1)
  - 16x8 (2x1 tile) rounded Checkers:
      YOU (White 0xF1 / 0xE1 shade) & CPU (Light/Med Red 0x91 / 0x81)
      Plus "+stack" indicator checkers when >= 6 checkers sit on one point!
  - Large 16x16 (2x2 tile) Dice 1..6 in Active White (0xF1) and Used Dim Gray (0x41)
  - Gold wood board trim, Center Bar pillar, Bear-off tray discs, Legal-source dot.
  - Hardware sprites: 16x8 Source Cursor (Cyan/White) + 16x8 Destination Preview (Yellow/Green).
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "bg_assets")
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

def build_backgammon_assets():
    pgt = bytearray(1024)  # 128 tiles x 8B
    pct = bytearray(1024)

    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    def set_2x1(base_tid, art16x8, cols):
        l = [art16x8[r][0:8] for r in range(8)]
        r = [art16x8[r][8:16] for r in range(8)]
        set_t(base_tid + 0, l, cols)
        set_t(base_tid + 1, r, cols)

    def set_2x2(base_tid, art16x16, cols16):
        tl = [art16x16[r][0:8] for r in range(0, 8)]
        tr = [art16x16[r][8:16] for r in range(0, 8)]
        bl = [art16x16[r][0:8] for r in range(8, 16)]
        br = [art16x16[r][8:16] for r in range(8, 16)]
        c_top = cols16[0:8] if isinstance(cols16, list) else cols16
        c_bot = cols16[8:16] if isinstance(cols16, list) else cols16
        set_t(base_tid + 0, tl, c_top)
        set_t(base_tid + 1, tr, c_top)
        set_t(base_tid + 2, bl, c_bot)
        set_t(base_tid + 3, br, c_bot)

    # 0: Pure Black interior board ground
    set_t(0, ["........"]*8, 0x11)

    # 1: Vertical gold/wood board border
    set_t(1, [
        "..####..",
        "..#..#..",
        "..####..",
        "..#..#..",
        "..####..",
        "..#..#..",
        "..####..",
        "..#..#..",
    ], 0xA1)

    # 2: Horizontal gold/wood top/bottom rail
    set_t(2, [
        "........",
        "########",
        "........",
        "########",
        "########",
        "........",
        "########",
        "........",
    ], 0xA1)

    # 3: Center Bar pillar (subtle dark blue/gray divider)
    set_t(3, [
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
    ], 0x41)

    # 4: Bear-Off Tray empty slot (subtle dark box)
    set_t(4, [
        "........",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".#....#.",
        ".######.",
        "........",
    ], 0x41)

    # 5: Bear-Off Tray White checker bar (YOU)
    set_t(5, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], [0x11,0xF1,0xF1,0xF1,0xE1,0xE1,0x11,0x11])

    # 6: Bear-Off Tray Red checker bar (CPU)
    set_t(6, [
        "........",
        ".######.",
        "########",
        "########",
        "########",
        ".######.",
        "........",
        "........",
    ], [0x11,0x91,0x81,0x81,0x61,0x61,0x11,0x11])

    # 7: Legal-Source Indicator dot on top/bottom rail (Cyan glow!)
    set_t(7, [
        "........",
        "########",
        "........",
        "..####..",
        "..####..",
        "........",
        "########",
        "........",
    ], [0xA1,0xA1,0x11,0x71,0x71,0x11,0xA1,0xA1])

    # --- Tapered Triangular Spikes (2 tiles wide x 6 rows tall = 16x48px!) ---
    # Generate sleek outline/filled 16x48 triangle pointing DOWN (top row 1..6) and UP (bot row 9..14)
    def make_spike_rows(point_down):
        rows48 = []
        for y in range(48):
            # width tapers from 14px at base (y=0) to 2px at tip (y=47)
            ty = y if point_down else (47 - y)
            half_w = max(1, int(round(7.0 * (47 - ty) / 47.0)))
            left = 8 - half_w
            right = 8 + half_w
            line = []
            for x in range(16):
                if left <= x < right:
                    # Crisp striped/beveled interior so triangles feel refined, not heavy blocks
                    if x == left or x == right - 1 or (ty % 2 == 0):
                        line.append('#')
                    else:
                        line.append('.')
                else:
                    line.append('.')
            rows48.append("".join(line))
        return rows48

    # Tiles 8..31: Downward Spikes (row 0..5 -> 6 slices x 2 tiles = 12 tiles per color)
    #   8..19  = Down Red (0x61), 20..31 = Down Gold (0xA1)
    # Tiles 32..55: Upward Spikes (row 0..5 -> 6 slices x 2 tiles = 12 tiles per color)
    #   32..43 = Up Red (0x61),   44..55 = Up Gold (0xA1)
    dn_48 = make_spike_rows(True)
    up_48 = make_spike_rows(False)
    for s in range(6):
        sl_dn = dn_48[s*8:(s+1)*8]
        sl_up = up_48[s*8:(s+1)*8]
        set_2x1(8  + s*2, sl_dn, 0x61)
        set_2x1(20 + s*2, sl_dn, 0xA1)
        set_2x1(32 + s*2, sl_up, 0x61)
        set_2x1(44 + s*2, sl_up, 0xA1)

    # --- 16x8 (2x1 tile) Checkers (Tiles 56..63) ---
    CHK_NORM = [
        "...##########...",
        ".##############.",
        "################",
        "###..######..###",
        "################",
        "################",
        ".##############.",
        "...##########...",
    ]
    # Stacked >= 6 checker (shows crisp '+' / double-ring in center!)
    CHK_PLUS = [
        "...##########...",
        ".#####.##.#####.",
        "######.##.######",
        "###........#####",
        "######.##.######",
        ".#####.##.#####.",
        ".##############.",
        "...##########...",
    ]
    # Better centered '+' inside 16x8 checker:
    CHK_PLUS = [
        "...##########...",
        ".######..######.",
        "#######..#######",
        "####........####",
        "#######..#######",
        ".######..######.",
        ".##############.",
        "...##########...",
    ]
    WHT_CHK_COL = [0xF1,0xF1,0xF1,0xE1,0xF1,0xE1,0xE1,0x41]
    RED_CHK_COL = [0x91,0x91,0x81,0x61,0x81,0x81,0x61,0x61]
    set_2x1(56, CHK_NORM, WHT_CHK_COL)  # 56..57: YOU White Checker
    set_2x1(58, CHK_PLUS, WHT_CHK_COL)  # 58..59: YOU White Checker (6+ stack!)
    set_2x1(60, CHK_NORM, RED_CHK_COL)  # 60..61: CPU Red Checker
    set_2x1(62, CHK_PLUS, RED_CHK_COL)  # 62..63: CPU Red Checker (6+ stack!)

    # --- 16x16 (2x2 tile) Large Dice 1..6 ---
    # Tiles 64..87:  Active Dice 1..6 (Bright White/Cyan pip contrast: White die body with black pips -> fg=1, bg=F!)
    # Tiles 88..111: Used/Dim Dice 1..6 (Dim Gray die body 0x14 or 0x1E!)
    def make_die_16(val):
        # '#' = black border/pip (fg=1), '.' = die face (bg=F or bg=E/4)!
        g = [['.' for _ in range(16)] for _ in range(16)]
        # Outer 1px black rounded border
        for i in range(16):
            g[0][i] = '#'; g[15][i] = '#'
            g[i][0] = '#'; g[i][15] = '#'
        g[1][1] = '#'; g[1][14] = '#'; g[14][1] = '#'; g[14][14] = '#'
        def pip(r, c):
            for dr in (0, 1):
                for dc in (0, 1):
                    g[r+dr][c+dc] = '#'
        # Pip coordinates inside 16x16 die: TL=(3,3), TR=(3,11), ML=(7,3), MC=(7,7), MR=(7,11), BL=(11,3), BR=(11,11)
        PIPS = {
            1: [(7,7)],
            2: [(3,11), (11,3)],
            3: [(3,11), (7,7), (11,3)],
            4: [(3,3), (3,11), (11,3), (11,11)],
            5: [(3,3), (3,11), (7,7), (11,3), (11,11)],
            6: [(3,3), (3,11), (7,3), (7,11), (11,3), (11,11)],
        }
        for r, c in PIPS[val]:
            pip(r, c)
        return ["".join(row) for row in g]

    for v in range(1, 7):
        art = make_die_16(v)
        set_2x2(64 + (v-1)*4, art, 0x1F)  # Active White die (black pips on white face!)
        set_2x2(88 + (v-1)*4, art, 0x14)  # Used/Dim Blue-gray die

    # Tiles 112..113: Active Die Underline Highlight (Cyan glow beneath active die!)
    set_t(112, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "########",
        "........",
    ], 0x71)
    # 113: subtle dark backdrop dot for outer margin
    set_t(113, [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        ".......#",
    ], 0x41)

    # --- Hardware Sprites (8x8): Source Cursor (0,1) & Destination Target (2,3) ---
    sgt = bytearray(256)
    def set_spr(sid, art):
        sgt[sid*8:(sid+1)*8] = bits_from_art(art)

    # 0: 16x8 Source Cursor Left half
    set_spr(0, [
        "########",
        "##......",
        "##......",
        "........",
        "........",
        "##......",
        "##......",
        "########",
    ])
    # 1: 16x8 Source Cursor Right half
    set_spr(1, [
        "########",
        "......##",
        "......##",
        "........",
        "........",
        "......##",
        "......##",
        "########",
    ])
    # 2: 16x8 Destination Target Left half (crisp inward arrow/brackets)
    set_spr(2, [
        "........",
        ".######.",
        ".##.....",
        ".##..###",
        ".##..###",
        ".##.....",
        ".######.",
        "........",
    ])
    # 3: 16x8 Destination Target Right half
    set_spr(3, [
        "........",
        ".######.",
        ".....##.",
        "###..##.",
        "###..##.",
        ".....##.",
        ".######.",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "bg_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bg_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bg_sgt.bin"), "wb") as f: f.write(sgt)
    print("Generated Backgammon 8x8 assets (114 tiles + 4 sprites) in build/bg_assets/")

if __name__ == "__main__":
    build_backgammon_assets()
