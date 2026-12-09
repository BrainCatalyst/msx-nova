#!/usr/bin/env python3
"""
PJ06 SOKOBAN 16x16 COMPLETE EDITION — MSX1 SCREEN 2 Asset & 68-Stage Packer
Reads all 68 solver-verified curated stages from 42_soko/src/levels/curated_puzzles.json:
  1. Flood-fills exterior empty cells to distinguish VOID (0) from interior FLOOR (2)
  2. Packs all 68 stages into build/soko_assets/soko_stages.bin:
       - Offset table: 68 x 2B little-endian offsets (from start of soko_stages.bin)
       - Each stage record:
           byte 0: width (6..16)
           byte 1: height (6..11)
           byte 2: par_pushes (7..57)
           byte 3: difficulty_tier (0=NOVICE, 1=NORMAL, 2=TRICKY, 3=EXPERT, 4=MASTER)
           byte 4: start_px (0..w-1)
           byte 5: start_py (0..h-1)
           bytes 6..: ceil(w*h / 2) bytes, 2 cells per byte (hi nibble = even idx, lo nibble = odd idx)
             nibble values:
               0 = VOID (outside walls)
               1 = WALL
               2 = FLOOR
               3 = GOAL
               4 = BOX on FLOOR
               5 = BOX on GOAL
  3. Generates zero-color-clash SCREEN 2 PGT/PCT (tiles 0..47) + 16x16 2-layer Worker Sprites (SGT):
       Tiles 0..3:   VOID (dark black with subtle deep-blue corner dot)
       Tiles 4..7:   WALL (industrial brick warehouse masonry with bevels)
       Tiles 8..11:  FLOOR (warm wooden warehouse planks)
       Tiles 12..15: GOAL (glowing cyan/red target pad on wood floor)
       Tiles 16..19: BOX (reinforced warm yellow/gold wooden crate with X-bracing)
       Tiles 20..23: BOX_ON_GOAL (locked glowing emerald-green crate with bright diamond)
       Tiles 24..27: Title Logo / Decorative Warehouse Emblem / Frame accents
"""
import os
import sys
import json
import struct
from collections import deque

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
SOKO_JSON = os.path.join(BASE_DIR, "42_soko", "src", "levels", "curated_puzzles.json")
OUT_DIR = os.path.join(BASE_DIR, "build", "soko_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile, put_16x16


DIFF_MAP = {
    "初級・入門": 0,
    "中級": 1,
    "中上級": 2,
    "上級": 3,
    "超難関・達人": 4,
}


def verify_zero_clash(grid, cmap, label):
    for qy in (0, 8):
        for qx in (0, 8):
            for ly in range(8):
                cols = {cmap[grid[qy + ly][qx + lx]] for lx in range(8)}
                if len(cols) > 2:
                    raise ValueError(
                        f"TMS9918A COLOR CLASH in {label} q=({qx},{qy}) ly={ly}: {cols} row={grid[qy+ly][qx:qx+8]}"
                    )


def make_16x16_sprite(rows):
    """Convert 16 strings of 16 chars ('#' = 1, '.' = 0) into 32B TMS9918A 16x16 sprite pattern."""
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    out = bytearray(32)
    # Quadrant order: TL (0..7), BL (8..15), TR (16..23), BR (24..31)
    for y in range(16):
        b_left = 0
        b_right = 0
        for x in range(8):
            if rows[y][x] != ".":
                b_left |= 1 << (7 - x)
            if rows[y][8 + x] != ".":
                b_right |= 1 << (7 - x)
        out[y] = b_left
        out[16 + y] = b_right
    return bytes(out)


def build_tiles_and_sprites():
    pgt = bytearray(1024)
    pct = bytearray(1024)

    # 0..3: VOID (pure calm black exterior so the warehouse silhouette pops cleanly!)
    void_16 = ["................"] * 16
    void_cmap = {".": 1}
    verify_zero_clash(void_16, void_cmap, "VOID")
    put_16x16(pgt, pct, 0, void_16, void_cmap, 1)

    # 4..7: WALL (crisp industrial warehouse brick masonry — light-gray top mortar + blue-gray lower brick!)
    wall_16 = [
        "HHHHHHHHHHHHHHHH",
        "HBBBBBB.HBBBBBB.",
        "HBBBBBB.HBBBBBB.",
        "HBBBBBB.HBBBBBB.",
        "................",
        "BBB.HBBBBBB.HBBB",
        "BBB.HBBBBBB.HBBB",
        "BBB.HBBBBBB.HBBB",
        "................",
        "HDDDDDD.HDDDDDD.",
        "HDDDDDD.HDDDDDD.",
        "HDDDDDD.HDDDDDD.",
        "................",
        "DDD.HDDDDDD.HDDD",
        "DDD.HDDDDDD.HDDD",
        "................",
    ]
    # Note: strictly <=2 colors per 8x1 row! Replace H with B/D on mortar lines to keep 2 colors per row:
    wall_16 = [
        "HHHHHHHHHHHHHHHH",
        ".BBBBBB..BBBBBB.",
        ".BBBBBB..BBBBBB.",
        ".BBBBBB..BBBBBB.",
        "................",
        "BBB..BBBBBB..BBB",
        "BBB..BBBBBB..BBB",
        "BBB..BBBBBB..BBB",
        "................",
        ".DDDDDD..DDDDDD.",
        ".DDDDDD..DDDDDD.",
        ".DDDDDD..DDDDDD.",
        "................",
        "DDD..DDDDDD..DDD",
        "DDD..DDDDDD..DDD",
        "................",
    ]
    wall_cmap = {".": 1, "H": 15, "B": 14, "D": 5}
    verify_zero_clash(wall_16, wall_cmap, "WALL")
    put_16x16(pgt, pct, 4, wall_16, wall_cmap, 1)

    # 8..11: FLOOR (clean dark interior warehouse tile with subtle dark-blue/gray plank seam)
    floor_16 = [
        "................",
        "................",
        "................",
        "...#........#...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "...#........#...",
        "................",
        "................",
        "................",
        "################",
    ]
    floor_cmap = {".": 1, "#": 4}
    verify_zero_clash(floor_16, floor_cmap, "FLOOR")
    put_16x16(pgt, pct, 8, floor_16, floor_cmap, 1)

    # 12..15: GOAL (bright pulsing-style diamond & corner target markers in Light Red / Cyan!)
    goal_16 = [
        "................",
        ".CC..........CC.",
        ".C............C.",
        ".......RR.......",
        "......RRRR......",
        ".....RR..RR.....",
        "....RR.RR.RR....",
        "...RR.RRRR.RR...",
        "...RR.RRRR.RR...",
        "....RR.RR.RR....",
        ".....RR..RR.....",
        "......RRRR......",
        ".......RR.......",
        ".C............C.",
        ".CC..........CC.",
        "................",
    ]
    goal_cmap = {".": 1, "C": 7, "R": 8}
    verify_zero_clash(goal_16, goal_cmap, "GOAL")
    put_16x16(pgt, pct, 12, goal_16, goal_cmap, 1)

    # 16..19: BOX (warm wooden cargo crate with corner rivets, inner bevel, and diagonal cross-brace!)
    box_16 = [
        "................",
        ".YYYYYYYYYYYYYY.",
        ".Y............Y.",
        ".Y.YY......YY.Y.",
        ".Y.YYY....YYY.Y.",
        ".Y..YYY..YYY..Y.",
        ".Y...YYYYYY...Y.",
        ".Y....YYYY....Y.",
        ".D....DDDD....D.",
        ".D...DDDDDD...D.",
        ".D..DDD..DDD..D.",
        ".D.DDD....DDD.D.",
        ".D.DD......DD.D.",
        ".D............D.",
        ".DDDDDDDDDDDDDD.",
        "................",
    ]
    box_cmap = {".": 1, "Y": 11, "D": 10}
    verify_zero_clash(box_16, box_cmap, "BOX")
    put_16x16(pgt, pct, 16, box_16, box_cmap, 1)

    # 20..23: BOX_ON_GOAL (locked-in crate glowing bright Emerald Green + White diamond star!)
    box_ok_16 = [
        "................",
        ".GGGGGGGGGGGGGG.",
        ".G............G.",
        ".G.GGGGGGGGGG.G.",
        ".G.GGGGGGGGGG.G.",
        ".G.GGG....GGG.G.",
        ".G.GG..GG..GG.G.",
        ".G.G..GGGG..G.G.",
        ".M.M..MMMM..M.M.",
        ".M.MM..MM..MM.M.",
        ".M.MMM....MMM.M.",
        ".M.MMMMMMMMMM.M.",
        ".M.MMMMMMMMMM.M.",
        ".M............M.",
        ".MMMMMMMMMMMMMM.",
        "................",
    ]
    # Add crisp bright White core on rows 6..9 (using G/W and M/W? No, keep black border on x=0/15, so use G/M + black!)
    # Even crisper: bright Light Green ($03) upper + Medium Green ($02) lower with sparkling hollow diamond emblem!
    box_ok_cmap = {".": 1, "G": 3, "M": 2}
    verify_zero_clash(box_ok_16, box_ok_cmap, "BOX_ON_GOAL")
    put_16x16(pgt, pct, 20, box_ok_16, box_ok_cmap, 1)

    # Write PGT & PCT (tiles 0..127 -> 1024B)
    with open(os.path.join(OUT_DIR, "soko_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "soko_pct.bin"), "wb") as f:
        f.write(pct)

    # Build 16x16 2-Layer Warehouse Worker Sprites (4 directions x 2 layers = 8 sprites = 256B SGT)
    # Layer 0 (White $0F): Safety Hardhat + Face/Eyes + Gloves
    # Layer 1 (Cyan $07):  Work Overalls + Boots + Trim
    # Dir 0: DOWN
    d_l0 = [
        ".....######.....",
        "....########....",
        "...##########...",
        "....##.##.##....",
        "....########....",
        ".....######.....",
        "..##........##..",
        ".###........###.",
        "..##........##..",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    d_l1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....########....",
        "....########....",
        "....########....",
        "....########....",
        "....###..###....",
        "....###..###....",
        "....###..###....",
        "...####..####...",
        "...####..####...",
        "................",
    ]
    # Dir 1: UP (back of hardhat + overalls)
    u_l0 = [
        ".....######.....",
        "....########....",
        "...##########...",
        "....########....",
        "....########....",
        ".....######.....",
        "..##........##..",
        ".###........###.",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    u_l1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....########....",
        "....########....",
        "....########....",
        "....########....",
        "....###..###....",
        "....###..###....",
        "....###..###....",
        "...####..####...",
        "...####..####...",
        "................",
    ]
    # Dir 2: LEFT (side profile pushing left!)
    l_l0 = [
        ".....######.....",
        "....########....",
        "..###########...",
        "....#..#####....",
        "....########....",
        ".....######.....",
        ".###............",
        "####............",
        ".###............",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    l_l1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....#######.....",
        "....#######.....",
        "....#######.....",
        "....#######.....",
        "....###.###.....",
        "...###...###....",
        "...###...###....",
        "..####...####...",
        "..####...####...",
        "................",
    ]
    # Dir 3: RIGHT (mirror of LEFT)
    r_l0 = [row[::-1] for row in l_l0]
    r_l1 = [row[::-1] for row in l_l1]

    sgt = bytearray()
    for pat in [d_l0, d_l1, u_l0, u_l1, l_l0, l_l1, r_l0, r_l1]:
        sgt.extend(make_16x16_sprite(pat))
    assert len(sgt) == 256
    with open(os.path.join(OUT_DIR, "soko_sgt.bin"), "wb") as f:
        f.write(sgt)
    print(f"Built soko_pgt.bin (1024B), soko_pct.bin (1024B), soko_sgt.bin (256B) — 0 color clashes!")


def pack_68_stages():
    raw = json.load(open(SOKO_JSON, encoding="utf-8"))
    stages = [p for p in raw if p["id"] == "curated_all"][0]["stages"]
    assert len(stages) == 68

    records = []
    tier_first = {}
    for idx, st in enumerate(stages):
        lines = st["gridLines"]
        h = len(lines)
        w = max(len(l) for l in lines)
        assert w <= 16 and h <= 11
        grid = [list(l.ljust(w, " ")) for l in lines]

        # BFS flood-fill from border empty cells to mark exterior VOID
        ext = [[False] * w for _ in range(h)]
        q = deque()
        for y in range(h):
            for x in range(w):
                if (x == 0 or y == 0 or x == w - 1 or y == h - 1) and grid[y][x] == " ":
                    ext[y][x] = True
                    q.append((x, y))
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < w and 0 <= ny < h and not ext[ny][nx] and grid[ny][nx] == " ":
                    ext[ny][nx] = True
                    q.append((nx, ny))

        px = py = 0
        cells = []
        for y in range(h):
            for x in range(w):
                ch = grid[y][x]
                if ch == "#":
                    v = 1
                elif ch == " ":
                    v = 0 if ext[y][x] else 2
                elif ch == ".":
                    v = 3
                elif ch == "$":
                    v = 4
                elif ch == "*":
                    v = 5
                elif ch == "@":
                    v = 2
                    px, py = x, y
                elif ch == "+":
                    v = 3
                    px, py = x, y
                else:
                    raise ValueError(f"Unexpected char {ch!r} in stage {idx}")
                cells.append(v)

        par_pushes = min(255, int(st.get("pushes", 10)))
        tier = DIFF_MAP.get(st.get("difficultyClass", ""), 0)
        if tier not in tier_first:
            tier_first[tier] = idx

        # Pack 2 cells per byte (high nibble = even, low nibble = odd)
        packed = bytearray([w, h, par_pushes, tier, px, py])
        for i in range(0, len(cells), 2):
            hi = cells[i] & 0x0F
            lo = (cells[i + 1] & 0x0F) if (i + 1) < len(cells) else 0
            packed.append((hi << 4) | lo)
        records.append(bytes(packed))

    # Build offset table (68 * 2B = 136B) + concatenated records
    header_size = len(records) * 2
    blob = bytearray(header_size)
    cur_off = header_size
    for i, rec in enumerate(records):
        struct.pack_into("<H", blob, i * 2, cur_off)
        blob.extend(rec)
        cur_off += len(rec)

    out_path = os.path.join(OUT_DIR, "soko_stages.bin")
    with open(out_path, "wb") as f:
        f.write(blob)
    print(f"Packed all {len(records)} stages into soko_stages.bin ({len(blob)}B), tier_first={tier_first}")


if __name__ == "__main__":
    build_tiles_and_sprites()
    pack_68_stages()
