#!/usr/bin/env python3
"""
PJ06 #1 Exploration Castlevania (Metroidvania) MSX1 SCREEN 2 Asset & 9-Room Castle Generator
Generates:
  - build/mv_assets/mv_pgt.bin    (256B: 32 crisp 8x8 gothic castle tiles)
  - build/mv_assets/mv_pct.bin    (256B: per-scanline TMS9918A color attributes)
  - build/mv_assets/mv_sgt.bin    (256B: 32 crisp 8x8 sprites: Hunter, Whip, Dagger, Relic, Candle, Enemies, Dracula Boss)
  - build/mv_assets/mv_rooms.bin  (9 rooms x 512B = 4608B: 3x3 interconnected castle!)
"""
import os

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "mv_assets")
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

# Tile IDs
T_SKY     = 0   # Pitch black castle interior
T_STONE   = 1   # Solid castle stone wall/floor
T_BRICK   = 2   # Solid deep masonry block
T_LEDGE   = 3   # One-way upper stone balcony (standable!)
T_PILLAR  = 4   # Background gothic pillar
T_WINDOW  = 5   # Background stained-glass arch
T_LADDER  = 6   # Climbable castle chain/ladder (connects vertical shafts!)
T_DRAPE   = 7   # Crimson velvet tapestry
T_MOON    = 8   # Full moon
T_SEAL    = 9   # Crimson Boss Seal Door (solid until Silver Key!)
T_PED     = 10  # Relic Altar Pedestal (decorative)
T_TORCH   = 11  # Wall torch (decorative)

def build_mv_assets():
    pgt = bytearray(256)
    pct = bytearray(256)
    def set_t(tid, art, cols):
        pgt[tid*8:(tid+1)*8] = bits_from_art(art)
        pct[tid*8:(tid+1)*8] = bytes([cols]*8) if isinstance(cols, int) else bytes(cols)

    set_t(T_SKY, ["........"]*8, 0x11)
    set_t(T_STONE, [
        "########",
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "##.##.##",
    ], [0xF1, 0xE1, 0xE1, 0x41, 0xE1, 0xE1, 0x41, 0x41])
    set_t(T_BRICK, [
        "###.####",
        "###.####",
        "########",
        ".####.##",
        ".####.##",
        "########",
        "###.####",
        "########",
    ], [0x41, 0x51, 0x41, 0x51, 0x41, 0x41, 0x51, 0x41])
    set_t(T_LEDGE, [
        "########",
        "#.####.#",
        "########",
        "##.##.##",
        ".######.",
        "........",
        "........",
        "........",
    ], [0xF1, 0xE1, 0x51, 0x41, 0x41, 0x11, 0x11, 0x11])
    set_t(T_PILLAR, [
        "..####..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "..####..",
    ], 0x41)
    set_t(T_WINDOW, [
        "..####..",
        ".##..##.",
        "##.##.##",
        "##.##.##",
        "########",
        "##.##.##",
        "##.##.##",
        "########",
    ], [0xD1, 0xD1, 0x81, 0x81, 0x61, 0x81, 0x81, 0x61])
    set_t(T_LADDER, [
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
        ".#....#.",
        ".#....#.",
        ".######.",
    ], 0xB1)
    set_t(T_DRAPE, [
        "########",
        "#.####.#",
        "#.####.#",
        "#.####.#",
        "#.####.#",
        ".######.",
        "..####..",
        "...##...",
    ], [0xB1, 0x81, 0x81, 0x61, 0x81, 0x61, 0x61, 0xB1])
    set_t(T_MOON, [
        "..####..",
        ".######.",
        "########",
        "########",
        "########",
        "########",
        ".######.",
        "..####..",
    ], 0xB1)
    set_t(T_SEAL, [
        "########",
        "##.##.##",
        "#.####.#",
        "##.##.##",
        "#.####.#",
        "##.##.##",
        "#.####.#",
        "########",
    ], [0x91, 0x81, 0xF1, 0x81, 0x91, 0x81, 0x61, 0x61])
    set_t(T_PED, [
        "########",
        ".######.",
        "..####..",
        "..####..",
        "..####..",
        ".######.",
        "########",
        "########",
    ], [0xF1, 0xB1, 0xE1, 0xE1, 0xE1, 0xA1, 0x61, 0x61])
    set_t(T_TORCH, [
        "...##...",
        "..####..",
        "..####..",
        "...##...",
        "..####..",
        "...##...",
        "...##...",
        "........",
    ], [0xB1, 0x91, 0x81, 0xB1, 0xE1, 0x61, 0x61, 0x11])

    # Build 9 Interconnected 32x16 Rooms (3x3 Castle Grid: room_id = row*3 + col)
    #   [0: CLOCK TOWER ] - [1: GRAND LIBRARY] - [2: THRONE ROOM (BOSS)]
    #           |                                       (sealed)
    #   [3: WEST GALLERY] - [4: ENTRANCE HALL] - [5: CHAPEL (WHIP LV2)]
    #           |                    |
    #   [6: CATACOMBS   ] - [7: UNDERGROUND  ] - [8: ALCHEMY LAB (HP+)]
    #     (WINGED BOOTS)          CRYPT
    def make_box(open_l=False, open_r=False, open_u=None, open_d=None):
        g = [[T_SKY]*32 for _ in range(16)]
        # Ceiling (row 0) & Floor (rows 14..15)
        for c in range(32):
            g[0][c] = T_BRICK
            g[14][c] = T_STONE
            g[15][c] = T_BRICK
        # Left & Right outer walls (col 0 & col 31)
        for r in range(1, 14):
            g[r][0] = T_BRICK
            g[r][31] = T_BRICK
        if open_l:
            for r in range(10, 14): g[r][0] = T_SKY
        if open_r:
            for r in range(10, 14): g[r][31] = T_SKY
        if open_u is not None:
            for c in range(open_u, open_u + 3): g[0][c] = T_SKY
        if open_d is not None:
            for c in range(open_d, open_d + 3):
                g[14][c] = T_SKY; g[15][c] = T_SKY
        return g

    rooms = []

    # Room 0 (0,0): CLOCK TOWER — High balcony with SILVER KEY! (Open R -> Room 1, Open D col 5 -> Room 3)
    r0 = make_box(open_r=True, open_d=5)
    for c in (4, 14, 24):
        for r in range(1, 14): r0[r][c] = T_PILLAR
    r0[3][9] = T_WINDOW; r0[4][9] = T_WINDOW
    r0[3][19] = T_WINDOW; r0[4][19] = T_WINDOW
    for c in range(10, 22): r0[10][c] = T_LEDGE
    for c in range(2, 11): r0[6][c] = T_LEDGE     # High Silver Key Balcony (needs Double Jump!)
    r0[5][5] = T_PED
    for r in range(10, 16): r0[r][6] = T_LADDER   # Shaft down to West Gallery
    rooms.append(r0)

    # Room 1 (1,0): GRAND LIBRARY — Connects Clock Tower <-> Throne Room (Open L, Open R)
    r1 = make_box(open_l=True, open_r=True)
    for c in range(4, 28, 6):
        r1[4][c] = T_WINDOW; r1[5][c] = T_WINDOW
        r1[11][c] = T_TORCH
    for c in range(8, 24): r1[10][c] = T_LEDGE
    for c in range(12, 20): r1[6][c] = T_LEDGE
    rooms.append(r1)

    # Room 2 (2,0): THRONE ROOM (BOSS) — Sealed Left Gate until Silver Key!
    r2 = make_box(open_l=True)
    for c in range(4, 28, 5):
        r2[2][c] = T_DRAPE; r2[3][c] = T_DRAPE
    for c in range(6, 12): r2[10][c] = T_LEDGE
    for c in range(20, 26): r2[10][c] = T_LEDGE
    # Crimson Seal columns at col 2 (rows 10..13) — cleared dynamically when player has Silver Key!
    for r in range(10, 14): r2[r][2] = T_SEAL
    rooms.append(r2)

    # Room 3 (0,1): WEST GALLERY — Vertical hub! (Open R -> Entrance, Open U col 5 -> Clock Tower, Open D col 5 -> Catacombs)
    r3 = make_box(open_r=True, open_u=5, open_d=5)
    r3[3][18] = T_WINDOW; r3[4][18] = T_WINDOW
    r3[3][24] = T_WINDOW; r3[4][24] = T_WINDOW
    for c in range(10, 24): r3[10][c] = T_LEDGE
    for c in range(4, 14): r3[6][c] = T_LEDGE     # High ledge below Clock Tower shaft!
    for r in range(0, 6): r3[r][6] = T_LADDER     # Ladder up into Clock Tower (reachable via Double Jump from row 10!)
    for r in range(10, 16): r3[r][6] = T_LADDER   # Ladder down into Catacombs
    rooms.append(r3)

    # Room 4 (1,1): ENTRANCE HALL (START!) — Moonlit Gothic Hall (Open L -> West Gallery, Open R -> Chapel, Open D col 15 -> Crypt)
    r4 = make_box(open_l=True, open_r=True, open_d=15)
    r4[2][15] = T_MOON
    for c in (6, 25):
        for r in range(1, 14): r4[r][c] = T_PILLAR
    r4[11][10] = T_TORCH; r4[11][21] = T_TORCH
    for c in range(9, 14): r4[10][c] = T_LEDGE
    for c in range(18, 23): r4[10][c] = T_LEDGE
    for r in range(10, 16): r4[r][16] = T_LADDER  # Ladder down to Underground Crypt
    rooms.append(r4)

    # Room 5 (2,1): CHAPEL — Holds MORNING STAR WHIP (LV2)! (Open L -> Entrance)
    r5 = make_box(open_l=True)
    for c in range(6, 26, 5):
        r5[3][c] = T_WINDOW; r5[4][c] = T_WINDOW
        r5[5][c] = T_WINDOW
    for c in range(8, 16): r5[10][c] = T_LEDGE
    for c in range(18, 28): r5[8][c] = T_LEDGE    # Chapel Altar for Whip LV2!
    r5[7][24] = T_PED
    rooms.append(r5)

    # Room 6 (0,2): CATACOMBS — Holds WINGED BOOTS (DOUBLE JUMP)! (Open R -> Crypt, Open U col 5 -> West Gallery)
    r6 = make_box(open_r=True, open_u=5)
    for c in range(3, 29, 8):
        r6[11][c] = T_TORCH
    for c in range(12, 22): r6[10][c] = T_LEDGE
    for c in range(2, 10): r6[9][c] = T_LEDGE     # Boots Relic Pedestal!
    r6[8][4] = T_PED
    for r in range(0, 14): r6[r][6] = T_LADDER    # Connects up to West Gallery!
    rooms.append(r6)

    # Room 7 (1,2): UNDERGROUND CRYPT — Lower Hub (Open L -> Catacombs, Open R -> Alchemy Lab, Open U col 15 -> Entrance)
    r7 = make_box(open_l=True, open_r=True, open_u=15)
    for c in (8, 23):
        for r in range(1, 14): r7[r][c] = T_PILLAR
    for c in range(5, 13): r7[10][c] = T_LEDGE
    for c in range(19, 27): r7[10][c] = T_LEDGE
    for r in range(0, 14): r7[r][16] = T_LADDER   # Connects up to Entrance Hall!
    rooms.append(r7)

    # Room 8 (2,2): ALCHEMY LAB — Secret Chamber with MAX HP+ RELIC! (Open L -> Crypt)
    r8 = make_box(open_l=True)
    for c in range(6, 26, 6):
        r8[4][c] = T_DRAPE; r8[5][c] = T_DRAPE
        r8[11][c] = T_TORCH
    for c in range(14, 26): r8[10][c] = T_LEDGE
    r8[9][22] = T_PED
    rooms.append(r8)

    rooms_bin = bytearray()
    for rm in rooms:
        for row in rm:
            rooms_bin.extend(row)

    # Reuse crisp gothic sprites from build/dracula_assets/drac_sgt.bin and add Relic Orb/Boots/Key!
    with open(os.path.join(BASE_DIR, "build", "dracula_assets", "drac_sgt.bin"), "rb") as f:
        sgt = bytearray(f.read())
    # Pattern 16: Relic Chalice / Boots / Key Sparkle!
    sgt[16*8:17*8] = bits_from_art([
        "...##...",
        "..####..",
        ".##..##.",
        "########",
        ".######.",
        "..####..",
        ".######.",
        "........",
    ])

    with open(os.path.join(OUT_DIR, "mv_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "mv_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "mv_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "mv_rooms.bin"), "wb") as f: f.write(rooms_bin)
    print(f"Generated mv_{{pgt,pct,sgt,rooms}}.bin (9 rooms = {len(rooms_bin)}B)")

if __name__ == "__main__":
    build_mv_assets()
