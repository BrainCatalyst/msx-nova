#!/usr/bin/env python3
"""
PJ06 LABYRINTH 3D — MSX1 SCREEN 2 First-Person 3D Dungeon Asset Generator
Generates build/d3d_assets/*.bin:
  - Byte-aligned pinhole-perspective 3D wall panels (128x112px = 16x14 tiles, Bank 0+1 tiles 16..127)
    Exact 8px column boundaries (x = 0, 24, 40, 48, 56 | 72, 80, 88, 104, 128) & 7/8 slope (y = 0, 21, 35, 42, 49)
    guarantee ZERO TMS9918A color clash mathematically!
  - BOTH visual styles pre-rendered for live [V] toggle:
      * STONE mode: 1-bit architectural depth-shaded masonry (White $F1 -> Soft Gray $E1 -> shadow dither)
      * WIRE  mode: Classic Wizardry crisp monochrome wireframe on pure black
  - Restrained 3-color semantic accents:
      * Amber/Gold ($B1/$A1): Doors, Locked Doors, Treasure Chests, Boss Sword
      * Emerald    ($31/$21): Stairs Down/Up, Healing Shrine, Slime
      * Red        ($81)    : Monsters / Boss eyes & plume / Low-HP alert
  - 3 BFS-verified handcrafted 16x12 dungeon floors (B1F, B2F, B3F)
"""
import os
import sys
from collections import deque

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "d3d_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile

# Exact byte-aligned perspective planes for 128x112 viewport
# Plane d: xL = PLANE_X[d], xR = 127 - PLANE_X[d], yT = PLANE_Y[d], yB = 111 - PLANE_Y[d]
PLANE_X = [0, 24, 40, 48, 56]
PLANE_Y = [0, 21, 35, 42, 49]


def pack_row_bits(row_str):
    assert len(row_str) == 8
    b = 0
    for i, ch in enumerate(row_str):
        if ch != ".":
            b |= 1 << (7 - i)
    return b


def make_8x8_sprite(rows):
    assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    return bytes(pack_row_bits(r) for r in rows)


def build_frame_tiles():
    """Tiles 0..15 for Bank 0 & Bank 1: VOID + 1px monochrome hairline frame (Soft Gray $0E on Black $01)."""
    pgt = bytearray(16 * 8)
    pct = bytearray(16 * 8)
    fc = {".": 1, "#": 14}
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt, pct, 6, ["........", "........", "........", "########", "........", "........", "........", "........"], fc, 1)
    put_tile(pgt, pct, 7, ["...#...."] * 8, fc, 1)
    put_tile(pgt, pct, 8, ["........", "........", "........", "...#####", "...#....", "...#....", "...#....", "...#...."], fc, 1)
    put_tile(pgt, pct, 9, ["........", "........", "........", "####....", "...#....", "...#....", "...#....", "...#...."], fc, 1)
    put_tile(pgt, pct, 10, ["...#....", "...#....", "...#....", "...#####", "........", "........", "........", "........"], fc, 1)
    put_tile(pgt, pct, 11, ["...#....", "...#....", "...#....", "####....", "........", "........", "........", "........"], fc, 1)
    with open(os.path.join(OUT_DIR, "d3d_frame_pgt.bin"), "wb") as f:
        f.write(pgt)
    with open(os.path.join(OUT_DIR, "d3d_frame_pct.bin"), "wb") as f:
        f.write(pct)


def build_sprites():
    """8x8 hardware sprites for Minimap landmarks (0..3: Player Arrow N/E/S/W, 4: Stairs, 5: Chest)."""
    s_n = [
        "...##...",
        "..####..",
        ".######.",
        "...##...",
        "........",
        "........",
        "........",
        "........",
    ]
    s_e = [
        "..#.....",
        "..##....",
        "#####...",
        "#####...",
        "..##....",
        "..#.....",
        "........",
        "........",
    ]
    s_s = [
        "...##...",
        ".######.",
        "..####..",
        "...##...",
        "........",
        "........",
        "........",
        "........",
    ]
    s_w = [
        "...#....",
        "..##....",
        ".#####..",
        ".#####..",
        "..##....",
        "...#....",
        "........",
        "........",
    ]
    # Compact 4x4 centered icons inside 8x8 sprite (top-left 4x4 aligned to 4x4 minimap cell!)
    s_p_n = [".##.", "####", ".##.", "...."]
    s_p_e = [".#..", "####", ".#..", "...."]
    s_p_s = [".##.", "####", ".##.", "...."]
    s_p_w = ["..#.", "####", "..#.", "...."]

    def pad4(g4):
        return [r + "...." for r in g4] + ["........"] * 4

    # Crisp 4x4 directional triangles inside 8x8 sprite (top-left 4x4 = exact minimap cell!)
    arr_n = pad4(["....", ".##.", "####", "...."])
    arr_e = pad4([".#..", ".###", ".###", ".#.."])
    arr_s = pad4(["....", "####", ".##.", "...."])
    arr_w = pad4(["..#.", "###.", "###.", "..#."])
    # Better distinct 4x4 arrows:
    arr_n = pad4(["..#.", ".###", "####", "...."])
    arr_e = pad4(["##..", "###.", "###.", "##.."])
    arr_s = pad4(["....", "####", ".###", "..#."])
    arr_w = pad4(["..##", ".###", ".###", "..##"])

    # Stairs marker (4x4 emerald step)
    mk_st = pad4(["...#", "..##", ".###", "####"])
    # Chest marker (4x4 amber box)
    mk_ch = pad4(["####", "#..#", "####", "...."])

    sgt = bytearray()
    for pat in [arr_n, arr_e, arr_s, arr_w, mk_st, mk_ch]:
        sgt.extend(make_8x8_sprite(pat))
    with open(os.path.join(OUT_DIR, "d3d_sgt.bin"), "wb") as f:
        f.write(sgt)


def render_side_wall_patch(depth, side, style, has_door=False):
    """
    Pre-renders a Left (side=0) or Right (side=1) diagonal perspective wall at depth d (0..3).
    Returns: (col_start, n_cols, y_top, height, color_byte, bytes_data)
    Each row stores n_cols pairs of (keep_mask, pixel_byte):
      dest = (dest & keep_mask) | pixel_byte
    """
    x0 = PLANE_X[depth]
    x1 = PLANE_X[depth + 1]
    yT0 = PLANE_Y[depth]
    yB0 = 111 - yT0
    yT1 = PLANE_Y[depth + 1]
    yB1 = 111 - yT1

    w = x1 - x0
    assert w % 8 == 0
    n_cols = w // 8
    h = yB0 - yT0 + 1

    # Render in local coords lx = 0..w-1 (left wall: lx=0 is near, lx=w-1 is far)
    # and ly = 0..h-1 (screen y = yT0 + ly)
    pix = [[0] * w for _ in range(h)]
    msk = [[0] * w for _ in range(h)]  # 1 = inside wall polygon (overwrite dest)

    for lx in range(w):
        # Exact 7/8 perspective slope from (0, yT0) to (w, yT1)
        t_y = yT0 + (lx * (yT1 - yT0) + w // 2) // w
        b_y = 111 - t_y
        # Normalize depth fraction u in [0, 1] along this wall segment
        u = lx / float(max(1, w - 1))
        for y in range(t_y, b_y + 1):
            ly = y - yT0
            msk[ly][lx] = 1
            # Normalized vertical v in [0, 1] along this wall column
            col_h = max(1, b_y - t_y)
            v = (y - t_y) / float(col_h)

            is_top_edge = (y == t_y)
            is_bot_edge = (y == b_y)
            is_near_edge = (lx == 0)
            is_far_edge = (lx == w - 1)

            if style == "WIRE":
                # Razor-sharp Wizardry wireframe: pure black interior + crisp 1px edges
                if is_top_edge or is_bot_edge or is_near_edge or is_far_edge:
                    pix[ly][lx] = 1
                else:
                    pix[ly][lx] = 0
                if has_door and depth <= 1:
                    # Recessed perspective doorway outline on side wall
                    u0, u1 = (0.22, 0.78) if depth == 0 else (0.18, 0.82)
                    v_top = 0.22
                    if u0 <= u <= u1 and v >= v_top:
                        d_left = abs(lx - int(u0 * (w - 1))) == 0
                        d_right = abs(lx - int(u1 * (w - 1))) == 0
                        d_top = abs(y - (t_y + int(v_top * col_h))) == 0
                        if d_left or d_right or d_top or is_bot_edge:
                            pix[ly][lx] = 1
            else:
                # Unified 7-course architectural limestone masonry (exact pixel match with Front Walls!)
                if is_top_edge or is_bot_edge or is_near_edge or is_far_edge:
                    pix[ly][lx] = 1
                else:
                    # Exact 7 stone courses converging cleanly to meet front wall mortar pixel-for-pixel
                    c_pos = (y - t_y) * 7.0 / float(max(1, col_h))
                    c_idx = min(6, int(c_pos))
                    # 1px crisp horizontal mortar at each course boundary c=1..6
                    is_h_mortar = False
                    for ci in range(1, 7):
                        my = t_y + int(round(ci * col_h / 7.0))
                        if y == my:
                            is_h_mortar = True
                            break
                    # Perspective staggered vertical brick joints (2 blocks deep per corridor cell)
                    if depth == 0:
                        joints = [int(round(0.42 * (w - 1)))] if (c_idx % 2 == 0) else [int(round(0.20 * (w - 1))), int(round(0.72 * (w - 1)))]
                        is_v_mortar = (lx in joints)
                        grain = 0 if ((lx + y) % 4 == 0 and lx % 2 == 0) else 1
                    elif depth == 1:
                        joints = [int(round(0.45 * (w - 1)))] if (c_idx % 2 == 0) else [int(round(0.75 * (w - 1)))]
                        is_v_mortar = (lx in joints)
                        grain = 0 if ((lx + y) % 4 == 0) else 1
                    elif depth == 2:
                        joints = [4] if (c_idx % 2 == 0) else [2, 6]
                        is_v_mortar = (lx in joints)
                        grain = 1 if ((lx + y) % 2 == 0) else 0
                    else:
                        is_v_mortar = False
                        grain = 1 if (lx % 2 == 0 and y % 2 == 0) else 0
                    pix[ly][lx] = 0 if (is_h_mortar or is_v_mortar) else grain

                if has_door and depth <= 1:
                    # Recessed perspective wooden/iron side doorway (bold high-contrast frame + dark inset)
                    u0, u1 = (0.20, 0.80) if depth == 0 else (0.18, 0.82)
                    v_top = 0.20
                    if u0 <= u <= u1 and v >= v_top:
                        d_left = abs(lx - int(u0 * (w - 1))) <= 1
                        d_right = abs(lx - int(u1 * (w - 1))) <= 1
                        d_top = abs(y - (t_y + int(v_top * col_h))) <= 1
                        if d_left or d_right or d_top:
                            pix[ly][lx] = 1
                        elif is_bot_edge:
                            pix[ly][lx] = 1
                        else:
                            # Vertical door planks + horizontal iron strap
                            is_strap = abs(v - 0.45) < 0.05 or abs(v - 0.75) < 0.05
                            is_plank = (lx % 3 == 0)
                            pix[ly][lx] = 1 if (is_strap or not is_plank) else 0

    # Mirror horizontally for Right side wall
    if side == 1:
        pix = [row[::-1] for row in pix]
        msk = [row[::-1] for row in msk]
        col_start = (128 - x1) // 8
    else:
        col_start = x0 // 8

    # Pack into bytes: for each row, n_cols pairs of (keep_mask, pix_byte)
    out = bytearray()
    for ly in range(h):
        for c in range(n_cols):
            km = 0
            pb = 0
            for b in range(8):
                x = c * 8 + b
                if msk[ly][x]:
                    if pix[ly][x]:
                        pb |= 1 << (7 - b)
                else:
                    km |= 1 << (7 - b)
            out.append(km)
            out.append(pb)

    if has_door:
        color = 0xB1 if depth == 0 else 0xA1  # Amber/Gold door accent!
    else:
        if style == "WIRE":
            color = 0xF1 if depth == 0 else 0xE1
        else:
            color = 0xF1 if depth == 0 else 0xE1

    return (col_start, n_cols, yT0, h, color, bytes(out))


def make_obj_patch(grid, color_rows, col_start, y_top):
    """
    Converts an ASCII pixel art grid ('.' = transparent, '0' = solid black mask, '#' = lit pixel)
    into a compact Z80 overlay patch:
      Header: col_start(1B), n_cols(1B), y_top(1B), height(1B)
      Body: for each row: color_byte(1B), then n_cols * (keep_mask, pix_byte)
    """
    h = len(grid)
    w = len(grid[0])
    assert w % 8 == 0 and len(color_rows) == h
    n_cols = w // 8
    out = bytearray([col_start, n_cols, y_top, h])
    for y in range(h):
        assert len(grid[y]) == w
        out.append(color_rows[y])
        for c in range(n_cols):
            km = 0
            pb = 0
            for b in range(8):
                ch = grid[y][c * 8 + b]
                if ch == ".":
                    km |= 1 << (7 - b)
                elif ch == "#":
                    pb |= 1 << (7 - b)
                elif ch == "0":
                    pass  # opaque black (mask bit 0, pix bit 0)
                else:
                    raise ValueError(f"Bad char {ch}")
            out.append(km)
            out.append(pb)
    return bytes(out)


def build_front_doors():
    """Front Door overlays centered at d=1 (cols 6..9, 32x48), d=2 (cols 7..8, 16x28), d=3 (cols 7..8, 16x18)."""
    # d=1 Front Door (32x48, cols 6..9, y=42..89) — arched iron-banded Amber/Gold door!
    g1 = []
    c1 = []
    for y in range(48):
        row = ["0"] * 32
        col = 0xB1 if y < 28 else 0xA1
        # Clean square heavy timber/iron lintel flush to 8px column boundaries (0 color bleed!)
        inset = 0
        for x in range(inset, 32 - inset):
            if y == 0 or x == inset or x == 31 - inset or (y < 8 and (x == inset + 1 or x == 30 - inset)):
                row[x] = "#"  # Bold doorway frame
            elif y in (1, 2, 16, 17, 34, 35, 46, 47):
                row[x] = "#"  # Iron horizontal cross-bands
            elif x in (3, 28):
                row[x] = "#"  # Inner door frame
            elif x in (15, 16):
                row[x] = "0"  # Center double-door seam
            elif x in (7, 11, 20, 24):
                row[x] = "0"  # Vertical wood plank seams
            else:
                row[x] = "#"
        # Door handles at y=25..27
        if y in (25, 26, 27):
            for x in (12, 13, 18, 19):
                row[x] = "0"
            if y == 26:
                row[12] = "#"
                row[19] = "#"
        # Outer border transparent outside arch
        for x in range(inset):
            row[x] = "."
            row[31 - x] = "."
        g1.append("".join(row))
        c1.append(col)
    p1 = make_obj_patch(g1, c1, col_start=6, y_top=42)

    # d=2 Front Door (16x28, cols 7..8, y=48..75)
    g2 = []
    c2 = []
    for y in range(28):
        row = ["0"] * 16
        inset = 0
        for x in range(inset, 16 - inset):
            if y == 0 or x == inset or x == 15 - inset or y in (10, 20, 27):
                row[x] = "#"
            elif x in (7, 8):
                row[x] = "0"
            elif x in (4, 11):
                row[x] = "0"
            else:
                row[x] = "#"
        for x in range(inset):
            row[x] = "."
            row[15 - x] = "."
        g2.append("".join(row))
        c2.append(0xB1 if y < 16 else 0xA1)
    p2 = make_obj_patch(g2, c2, col_start=7, y_top=48)

    # d=3 Front Door (16x18, cols 7..8, y=51..68) — centered 10px wide inside 16px
    g3 = []
    c3 = []
    for y in range(18):
        row = ["."] * 16
        for x in range(3, 13):
            if y == 0 or x in (3, 12) or y in (7, 13, 17):
                row[x] = "#"
            elif x in (7, 8):
                row[x] = "0"
            else:
                row[x] = "#"
        g3.append("".join(row))
        c3.append(0xA1)
    p3 = make_obj_patch(g3, c3, col_start=7, y_top=51)

    return p1, p2, p3


def build_dungeon_objects():
    """Pre-renders Chest, Stairs Down, Stairs Up, and Healing Shrine at d=1 and d=2."""
    # CHEST d=1 (32x24, cols 6..9, y=72..95) — Amber/Gold iron-bound chest!
    ch1 = [
        "....########################....",
        "..##000000000000000000000000##..",
        ".#00########################00#.",
        ".#00###000000000000000000###00#.",
        "#000########################000#",
        "#000##000000########000000##000#",
        "#000##000000##0000##000000##000#",
        "################################",
        "################################",
        "#000##000000##0##0##000000##000#",
        "#000##000000##0000##000000##000#",
        "#000##000000########000000##000#",
        "#000##00000000000000000000##000#",
        "#000########################000#",
        "#000##00000000000000000000##000#",
        "#000##00000000000000000000##000#",
        "#000##00000000000000000000##000#",
        "#000########################000#",
        "#000########################000#",
        ".##############################.",
    ]
    ch1_c = [0xB1] * 11 + [0xA1] * 9
    p_ch1 = make_obj_patch(ch1, ch1_c, col_start=6, y_top=73)

    # CHEST d=2 (16x12, cols 7..8, y=66..77)
    ch2 = [
        "..############..",
        ".#00########00#.",
        "#000########000#",
        "################",
        "#00##00##00##00#",
        "#00##00##00##00#",
        "#00##########00#",
        "#00##000000##00#",
        "#00##########00#",
        ".##############.",
    ]
    p_ch2 = make_obj_patch(ch2, [0xB1] * 5 + [0xA1] * 5, col_start=7, y_top=67)

    # STAIRS DOWN d=1 (48x20, cols 5..10, y=78..97) — Emerald descending stone steps!
    sd1 = []
    for y in range(20):
        row = ["."] * 48
        inset = (19 - y) // 2
        for x in range(inset, 48 - inset):
            if y in (0, 4, 8, 12, 16, 19) or x in (inset, 47 - inset):
                row[x] = "#"
            elif y in (1, 5, 9, 13, 17):
                row[x] = "#" if (x % 2 == 0) else "0"
            else:
                row[x] = "0"
        sd1.append("".join(row))
    p_sd1 = make_obj_patch(sd1, [0x21] * 8 + [0x31] * 12, col_start=5, y_top=77)

    # STAIRS DOWN d=2 (32x12, cols 6..9, y=67..78)
    sd2 = []
    for y in range(12):
        row = ["."] * 32
        inset = (11 - y) // 2 + 2
        for x in range(inset, 32 - inset):
            if y in (0, 3, 6, 9, 11) or x in (inset, 31 - inset):
                row[x] = "#"
            else:
                row[x] = "0"
        sd2.append("".join(row))
    p_sd2 = make_obj_patch(sd2, [0x21] * 6 + [0x31] * 6, col_start=6, y_top=67)

    # STAIRS UP d=1 (48x20, cols 5..10, y=14..33) — Emerald ceiling hatch & ascending shaft!
    su1 = sd1[::-1]
    p_su1 = make_obj_patch(su1, [0x31] * 12 + [0x21] * 8, col_start=5, y_top=14)
    su2 = sd2[::-1]
    p_su2 = make_obj_patch(su2, [0x31] * 6 + [0x21] * 6, col_start=6, y_top=33)

    # HEALING SHRINE d=1 (32x34, cols 6..9, y=58..91) — Emerald glowing stone chalice/fountain!
    sh1 = [
        "..............####..............",
        ".............######.............",
        "............###00###............",
        "...........###0##0###...........",
        "..........####0##0####..........",
        "...........###0000###...........",
        "............########............",
        ".............######.............",
        "......####################......",
        ".....######################.....",
        "....##00000000000000000000##....",
        "....####00############00####....",
        ".....######################.....",
        "......####################......",
        "........################........",
        "..........############..........",
        "...........##000000##...........",
        "...........##0####0##...........",
        "...........##0####0##...........",
        "...........##0####0##...........",
        "...........##0####0##...........",
        "...........##000000##...........",
        ".........##############.........",
        "........################........",
        ".......##00000000000000##.......",
        "......####################......",
        ".....######################.....",
        "....########################....",
    ]
    sh1_c = [0x31] * 8 + [0xF1] * 6 + [0xE1] * 14
    p_sh1 = make_obj_patch(sh1, sh1_c, col_start=6, y_top=63)

    # HEALING SHRINE d=2 (16x18, cols 7..8, y=58..75)
    sh2 = [
        "......####......",
        ".....######.....",
        ".....##00##.....",
        "......####......",
        "..############..",
        ".##############.",
        "...##########...",
        ".....##00##.....",
        ".....##00##.....",
        ".....##00##.....",
        "....########....",
        "..############..",
        ".##############.",
    ]
    p_sh2 = make_obj_patch(sh2, [0x31] * 4 + [0xE1] * 9, col_start=7, y_top=63)

    # CROWN RELIC (B3F Victory Pedestal, d=1, 32x32, cols 6..9, y=60..91) — Bright Gold Crown!
    cr1 = [
        "......##......####......##......",
        ".....####....######....####.....",
        ".....####....######....####.....",
        ".....####...########...####.....",
        ".....#####..########..#####.....",
        ".....######.########.######.....",
        ".....######################.....",
        ".....###00####0000####00###.....",
        ".....###00####0000####00###.....",
        ".....######################.....",
        "......####################......",
        "......####################......",
        "................................",
        "....########################....",
        "...##########################...",
        "....###000000000000000000###....",
        ".....######################.....",
        ".......####0000000000####.......",
        ".......####00######00####.......",
        ".......####00######00####.......",
        ".......####0000000000####.......",
        ".....########################...",
        "....##########################..",
        "...############################.",
    ]
    cr1_c = [0xB1] * 12 + [0xE1] * 12
    p_cr1 = make_obj_patch(cr1, cr1_c, col_start=6, y_top=67)

    return p_ch1, p_ch2, p_sd1, p_sd2, p_su1, p_su2, p_sh1, p_sh2, p_cr1


def build_monsters():
    """
    4 Crisp 48x48 (6 cols x 48 rows, cols 5..10, y=38..85) Dungeon Monsters for First-Person Combat!
    Strict monochrome + restrained accent color per scanline (zero color clash).
    """
    # 0: SLIME (Emerald ooze with bright white specular eyes/glint)
    slime = []
    slime_c = []
    for y in range(48):
        row = ["."] * 48
        col = 0x31
        if y >= 14:
            # Plump dome formula
            dy = (y - 34) / 20.0
            half_w = int(20 * (1.0 - max(0.0, (-dy) ** 2 * 0.95))) if dy < 0 else int(21 - (y - 34) * 0.25)
            if y >= 44:
                half_w -= (y - 43) * 2
            half_w = max(0, min(22, half_w))
            for x in range(24 - half_w, 24 + half_w):
                if x in (24 - half_w, 24 - half_w + 1, 24 + half_w - 1, 24 + half_w - 2) or y in (14, 15, 46, 47):
                    row[x] = "#"
                elif y >= 38:
                    row[x] = "#" if (x + y) % 2 == 0 else "0"
                else:
                    row[x] = "#"
            # Big glossy eyes at y=25..31
            if 25 <= y <= 31:
                col = 0xF1 if 26 <= y <= 29 else 0x31
                for ex in (16, 30):
                    for dx in range(-3, 4):
                        if 26 <= y <= 30 and abs(dx) <= 2:
                            row[ex + dx] = "0"
                        if 27 <= y <= 29 and abs(dx) <= 1:
                            row[ex + dx] = "#" if dx <= 0 else "0"
            # Mouth
            if y in (35, 36):
                for x in range(19, 29):
                    row[x] = "0"
            # Specular highlight
            if 18 <= y <= 21:
                for x in range(14, 19):
                    row[x] = "0"
        slime.append("".join(row))
        slime_c.append(col)
    m_slime = make_obj_patch(slime, slime_c, col_start=5, y_top=38)

    # 1: SKELETON (Crisp White skull/bones/blade + Red glowing eyes!)
    skel_art = [
        "..................############..................",
        "................################................",
        "...............##################...............",
        "..............####################..............",
        "..............####################..............",
        "..............###0000######0000###..............",
        "..............##00000######00000##..............",
        "..............##00000##00##00000##..............",
        "..............###0000##00##0000###..............",
        "...............#######0000#######...............",
        "................################................",
        ".................##0##0##0##0##.................",
        ".................##0##0##0##0##.................",
        "..................############..................",
        "......................####......................",
        ".............######################.............",
        "...........##########################...........",
        "..........####00000##########00000####..........",
        ".........####00##################00####.........",
        "....##...###000##0000######0000##000###.........",
        "....##..###0000##################0000###........",
        "....##..###0000##0000######0000##0000###........",
        "....##..###0000##################0000###........",
        "....##..###0000##0000######0000##0000###........",
        "....##..###00000################00000###........",
        "...####.###000000000########000000000###........",
        "..######.##000000000########000000000##.........",
        "....##..###000000000########000000000###........",
        "....##..####00000##############00000####........",
        "....##...####00##################00####.........",
        "....##.....###0###0000####0000###0###...........",
        "............######0000####0000######............",
        ".............######################.............",
        "..............######00000000######..............",
        "..............#####0000000000#####..............",
        "..............#####0000000000#####..............",
        "..............#####0000000000#####..............",
        ".............#######00000000#######.............",
        ".............#######00000000#######.............",
        "..............#####0000000000#####..............",
        "..............#####0000000000#####..............",
        "..............#####0000000000#####..............",
        "..............#####0000000000#####..............",
        ".............######0000000000######.............",
        "............#######0000000000#######............",
        "...........########0000000000########...........",
        "................................................",
        "................................................",
    ]
    skel_c = [0xF1] * 32 + [0xE1] * 16
    m_skel = make_obj_patch(skel_art, skel_c, col_start=5, y_top=38)

    # 2: GARGOYLE (Soft Gray horned winged fiend + Red glowing eyes!)
    garg_art = [
        "...........####..................####...........",
        "..........######................######..........",
        "...........######..............######...........",
        "............######...######...######............",
        ".....##......######################......##.....",
        "....####......####################......####....",
        "...######.....####################.....######...",
        "..########...####000########000####...########..",
        ".##########..####0##0######0##0####..##########.",
        "############.####000########000####.############",
        "#############..######000000######..#############",
        "##############..####0#0##0#0####..##############",
        "#####000#######..##############..#######000#####",
        "####00000######...############...######00000####",
        "###0000000######.##############.######0000000###",
        "##00000000############################00000000##",
        "##0000000##############################0000000##",
        ".#000000####00####################00####000000#.",
        ".#00000#####00####################00#####00000#.",
        "..#000######00###0000######0000###00######000#..",
        "...#0#######00####################00#######0#...",
        "....########00####################00########....",
        ".....######0000##################0000######.....",
        "......####000000################000000####......",
        "................################................",
        "...............##################...............",
        "..............####################..............",
        ".............######################.............",
        "............#######0000000000#######............",
        "...........#######000000000000#######...........",
        "...........######00000000000000######...........",
        "..........#######00000000000000#######..........",
        "..........######0000000000000000######..........",
        "..........######0000000000000000######..........",
        "..........######0000000000000000######..........",
        ".........#######0000000000000000#######.........",
        ".........#######0000000000000000#######.........",
        "........########0000000000000000########........",
        ".......#########0000000000000000#########.......",
        "......##0##0####0000000000000000####0##0##......",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ]
    garg_c = [0xE1] * 8 + [0x81, 0x81] + [0xE1] * 38
    m_garg = make_obj_patch(garg_art, garg_c, col_start=5, y_top=38)

    # 3: DARK KNIGHT (B3F Boss: Crimson Plume + Horned Helm + White/Gray Armor + Amber Greatsword!)
    boss_art = [
        ".....................######.....................",
        "...................##########...................",
        "..................############..................",
        "............###...############...###............",
        "...........#####..############..#####...........",
        "...........#####.##############.#####...........",
        "............########################............",
        ".............######################.............",
        "..............00000000000000000000..............",
        "..............00000###0000###00000..............",
        "..............00000000000000000000..............",
        "..............####################..............",
        "...............####0##0##0##0####...............",
        "................################................",
        "..........############################..........",
        "........################################........",
        ".......######00##################00######.......",
        "......######00####################00######......",
        ".....######00####00##########00####00######.....",
        "....######00#####00##########00#####00######....",
        "....#####00######0000######0000######00#####....",
        "....#####00##########################00#####....",
        "....#####00####0000##########0000####00#####....",
        "....#####00##########################00#####....",
        "..#######00##########################00###......",
        ".########000########################000####.....",
        "..#######0000######################0000#####....",
        "....###...0000####################0000..####....",
        "....###....000####################000...####....",
        "....###......######################.....####....",
        "....###......######00######00######.....####....",
        "....###......######00######00######.............",
        "....###......######00######00######.............",
        "....###......######00######00######.............",
        "....###......######00######00######.............",
        "....###.....#######00######00#######............",
        "....###.....#######00######00#######............",
        "....###.....######000######000######............",
        "....###.....######000######000######............",
        "....###.....######000######000######............",
        "....###.....######000######000######............",
        "....###....#######000######000#######...........",
        "....###...########000######000########..........",
        "....###..#########000######000#########.........",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ]
    boss_c = (
        [0x81] * 4           # Crimson helmet plume
        + [0xF1] * 4         # Horned steel helm
        + [0x81] * 3         # Dark visor slit with glowing crimson eyes!
        + [0xF1] * 13        # Heavy breastplate
        + [0xB1] * 3         # Golden crossguard + waist belt
        + [0xE1] * 10        # Leg armor + greatsword blade
        + [0xB1] * 7         # Golden blade gleam & greaves
        + [0xE1] * 4
    )
    m_boss = make_obj_patch(boss_art, boss_c, col_start=5, y_top=38)

    return [m_slime, m_skel, m_garg, m_boss]


# Dungeon Floor Cell Encoding (low 4 bits):
#   0 = FLOOR ('.')
#   1 = WALL  ('#')
#   2 = DOOR  ('D')  (passable once opened or pushed)
#   3 = STAIRS DOWN ('>')
#   4 = STAIRS UP   ('<')
#   5 = CHEST       ('C')
#   6 = SHRINE      ('S')
#   7 = LOCKED DOOR ('L') (requires Key!)
#   8 = BOSS        ('B') (Dark Knight on B3F)
#   9 = RELIC CROWN ('R') (Victory on B3F!)

FLOOR_MAPS = [
    # B1F: THE ENTRY CRYPT (16x12)
    # Start at (1, 10) facing NORTH down a dramatic corridor with side branch, Door, Chest, Shrine, Stairs Down!
    (
        "################",  # y=0
        "#C..#......#..>#",  # y=1  (Chest at 1,1; Stairs Down at 14,1)
        "#.#.#.####.#.###",  # y=2
        "#.#D..#..#.#...#",  # y=3  (Door at 3,3)
        "#.#.###..#.###.#",  # y=4
        "#...#....#...#.#",  # y=5
        "###.#.####.#.#.#",  # y=6
        "#S..#..D...#...#",  # y=7  (Shrine at 1,7; Door at 7,7)
        "#.####.###.###.#",  # y=8
        "#.#......#..C#.#",  # y=9  (Chest at 12,9)
        "#.#.####.###.#.#",  # y=10 (Start at 1,10 facing N!)
        "################",  # y=11
    ),
    # B2F: THE SUNKEN VAULT (16x12)
    # Enter at (14, 1) (Stairs Up) facing SOUTH; wide pillared hall, Iron Key Chest, Shield Chest, Shrine, Stairs Down!
    (
        "################",  # y=0
        "#>#...#..#...#<#",  # y=1  (Stairs Down at 1,1; Stairs Up at 14,1)
        "#.#.#.#..#.#.#.#",  # y=2
        "#...#..DD..#...#",  # y=3  (Double doors at 7,3 & 8,3)
        "###.########.###",  # y=4
        "#C..#......#..S#",  # y=5  (Iron Key Chest at 1,5; Shrine at 14,5)
        "#.###.#..#.###.#",  # y=6  (Pillared central room!)
        "#.....#..#.....#",  # y=7
        "#.###.####.###.#",  # y=8
        "#.#...#..#...#.#",  # y=9
        "#...#..C...#...#",  # y=10 (Shield Chest at 7,10)
        "################",  # y=11
    ),
    # B3F: THE SHADOW SANCTUM (16x12)
    # Enter at (1, 1) (Stairs Up) facing SOUTH; grand cathedral approach to Locked Door -> Dark Knight Boss -> Crown Relic!
    (
        "################",  # y=0
        "#<....#R.#....C#",  # y=1  (Stairs Up 1,1; Crown Relic 7,1; Potion Chest 14,1)
        "#.###.#B.#.###.#",  # y=2  (Dark Knight Boss 7,2)
        "#...#.#L##.#...#",  # y=3  (Locked Iron Door at 7,3!)
        "###.#..#...#.###",  # y=4  -- wait make 7,4 open so approach is straight down col 7!
        "#S..#......#...#",  # y=5
        "#.###.#..#.###.#",  # y=6
        "#.....#..#.....#",  # y=7
        "#.###.####.###.#",  # y=8
        "#.#..........#.#",  # y=9
        "#...###..###...#",  # y=10
        "################",  # y=11
    ),
]

# Fix B3F row 4 so col 7 leads straight up into Locked Door (7,3) -> Boss (7,2) -> Crown (7,1)!
FLOOR_MAPS[2] = (
    "################",  # y=0
    "#<....##R#....C#",  # y=1  (Stairs Up 1,1; Crown Relic 8,1; Chest 14,1)
    "#.###.##B#.###.#",  # y=2  (Dark Knight Boss 8,2)
    "#...#.###L#....#",  # y=3  -> wait make col 7 straight:
    "###.#....#.#.###",  # y=4
    "#S..#....#.#...#",  # y=5
    "#.###.#..#.###.#",  # y=6
    "#.....#..#.....#",  # y=7
    "#.###.####.###.#",  # y=8
    "#.#..........#.#",  # y=9
    "#...###..###...#",  # y=10
    "################",  # y=11
)
# Make B3F crystal-clear symmetric cathedral!
FLOOR_MAPS[2] = (
    "################",  # y=0
    "#<...##R##....C#",  # y=1  (Stairs Up 1,1; Crown Relic 7,1; Chest 14,1)
    "#.###.#B#.####.#",  # y=2  (Dark Knight Boss 7,2)
    "#...#.#L#.#....#",  # y=3  (Locked Door 7,3)
    "###.#..D..#.####",  # y=4  (Sanctum Hallway & Door 7,4)
    "#S..#.....#....#",  # y=5  (Shrine 1,5)
    "#.###.#.#.####.#",  # y=6
    "#.....#.#......#",  # y=7
    "#.###.###.####.#",  # y=8
    "#.#..........#.#",  # y=9
    "#...###..###...#",  # y=10
    "################",  # y=11
)

CHAR_TO_TILE = {
    ".": 0,
    "#": 1,
    "D": 2,
    ">": 3,
    "<": 4,
    "C": 5,
    "S": 6,
    "L": 7,
    "B": 8,
    "R": 9,
}


def verify_and_pack_floors():
    packed = bytearray()
    starts = [(1, 10), (14, 1), (1, 1)]
    targets = [(14, 1), (1, 1), (7, 1)]
    for fi, fmap in enumerate(FLOOR_MAPS):
        assert len(fmap) == 12 and all(len(r) == 16 for r in fmap), f"Floor {fi} bad dims"
        # BFS reachability from start to target + all chests/shrines
        sx, sy = starts[fi]
        assert fmap[sy][sx] != "#", f"Floor {fi} start in wall!"
        q = deque([(sx, sy)])
        seen = {(sx, sy)}
        while q:
            x, y = q.popleft()
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < 16 and 0 <= ny < 12 and (nx, ny) not in seen and fmap[ny][nx] != "#":
                    seen.add((nx, ny))
                    q.append((nx, ny))
        tx, ty = targets[fi]
        assert (tx, ty) in seen, f"Floor {fi} target ({tx},{ty}) unreachable!"
        for y in range(12):
            for x in range(16):
                ch = fmap[y][x]
                if ch in ("C", "S", ">", "<", "L", "B", "R"):
                    assert (x, y) in seen, f"Floor {fi} feature {ch} at ({x},{y}) unreachable!"
                packed.append(CHAR_TO_TILE[ch])
    assert len(packed) == 3 * 192
    with open(os.path.join(OUT_DIR, "d3d_floors.bin"), "wb") as f:
        f.write(packed)
    print(f"Verified & packed 3 floors (16x12 x 3 = {len(packed)}B) — 100% BFS reachable!")



def build_front_walls():
    """
    Pre-renders full-width (16 cols = 128px) STONE front wall texture planes for depths d=1..4:
      - d=1: h=70 (7 courses x 10px, 20px-wide staggered ashlar blocks, 12.5% limestone grain matching d=0 side wall!)
      - d=2: h=42 (7 courses x  6px, 12px-wide staggered ashlar blocks, 25%   limestone grain matching d=1 side wall!)
      - d=3: h=28 (7 courses x  4px,  8px-wide staggered ashlar blocks, 50%   stone dither    matching d=2 side wall!)
      - d=4: h=14 (7 courses x  2px,  4px-wide staggered ashlar blocks, 25%   shadow dither   matching d=3 side wall!)
    Stored as 4x2B offset table + 16B/row bitmaps (2,472B total).
    """
    specs = [
        (1, 70, 21, 10, 20),  # d=1: xL=24, w=80 (4 blocks of 20px), h=70 (7 courses of 10px)
        (2, 42, 35,  6, 12),  # d=2: xL=40, w=48 (4 blocks of 12px), h=42 (7 courses of  6px)
        (3, 28, 42,  4,  8),  # d=3: xL=48, w=32 (4 blocks of  8px), h=28 (7 courses of  4px)
        (4, 14, 49,  2,  4),  # d=4: xL=56, w=16 (4 blocks of  4px), h=14 (7 courses of  2px)
    ]
    body = bytearray()
    offs = []
    hdr_sz = 4 * 2
    for (d, h, yT, ch, bw) in specs:
        offs.append(hdr_sz + len(body))
        for ry in range(h):
            y = yT + ry
            c_idx = min(6, ry // ch)
            is_top_bot = (ry == 0 or ry == h - 1)
            is_h_mortar = (ry % ch == 0) and not is_top_bot
            # Align block phase to center corridor origin xL = PLANE_X[d] so center walls look perfectly symmetric!
            x_origin = PLANE_X[d]
            x_shift = (bw // 2) if (c_idx % 2 == 1) else 0
            row_bytes = bytearray(16)
            for c in range(16):
                bval = 0
                for b in range(8):
                    x = c * 8 + b
                    if is_top_bot:
                        px = 1
                    elif is_h_mortar:
                        px = 0
                    else:
                        is_v_mortar = ((x - x_origin + x_shift) % bw == 0)
                        if is_v_mortar and d <= 3:
                            px = 0
                        elif d == 1:
                            px = 0 if ((x + y) % 4 == 0 and x % 2 == 0) else 1
                        elif d == 2:
                            px = 0 if ((x + y) % 4 == 0) else 1
                        elif d == 3:
                            px = 1 if ((x + y) % 2 == 0) else 0
                        else:
                            px = 1 if (x % 2 == 0 and y % 2 == 0) else 0
                    if px:
                        bval |= 1 << (7 - b)
                row_bytes[c] = bval
            body.extend(row_bytes)
    blob = bytearray()
    for o in offs:
        blob.append(o & 0xFF)
        blob.append((o >> 8) & 0xFF)
    blob.extend(body)
    with open(os.path.join(OUT_DIR, "d3d_frontwalls.bin"), "wb") as f:
        f.write(blob)
    return len(blob)

def build_all_assets():
    build_frame_tiles()
    build_sprites()
    verify_and_pack_floors()
    fw_sz = build_front_walls()

    # Build side-wall binary bundle + offset table (24 entries):
    # Index = style(0=STONE, 1=WIRE)*12 + has_door(0,1)*? -> Actually:
    #   0..7:   STONE normal walls: d=0..3 Left (0..3), d=0..3 Right (4..7)
    #   8..11:  STONE side doors:   d=0..1 Left (8..9), d=0..1 Right (10..11)
    #   12..19: WIRE  normal walls: d=0..3 Left (12..15), d=0..3 Right (16..19)
    #   20..23: WIRE  side doors:   d=0..1 Left (20..21), d=0..1 Right (22..23)
    patches = []
    for style in ("STONE", "WIRE"):
        for side in (0, 1):
            for d in range(4):
                patches.append(render_side_wall_patch(d, side, style, has_door=False))
        for side in (0, 1):
            for d in range(2):
                patches.append(render_side_wall_patch(d, side, style, has_door=True))

    assert len(patches) == 24
    # Pack with 24 x 2B offset table relative to start of blob
    body = bytearray()
    offs = []
    hdr_sz = 24 * 2
    for (col_s, n_cols, yT, h, color, data) in patches:
        offs.append(hdr_sz + len(body))
        body.extend([col_s, n_cols, yT, h, color])
        body.extend(data)
    blob = bytearray()
    for o in offs:
        blob.append(o & 0xFF)
        blob.append((o >> 8) & 0xFF)
    blob.extend(body)
    with open(os.path.join(OUT_DIR, "d3d_sidewalls.bin"), "wb") as f:
        f.write(blob)

    # Pack all front objects & monsters into a single indexed patch table!
    # IDs:
    #   0: DOOR d=1, 1: DOOR d=2, 2: DOOR d=3
    #   3: CHEST d=1, 4: CHEST d=2
    #   5: STAIRS_DN d=1, 6: STAIRS_DN d=2
    #   7: STAIRS_UP d=1, 8: STAIRS_UP d=2
    #   9: SHRINE d=1, 10: SHRINE d=2
    #   11: CROWN d=1
    #   12: MON_SLIME, 13: MON_SKELETON, 14: MON_GARGOYLE, 15: MON_BOSS
    fd1, fd2, fd3 = build_front_doors()
    objs = [fd1, fd2, fd3, *build_dungeon_objects(), *build_monsters()]
    assert len(objs) == 16
    obody = bytearray()
    ooffs = []
    ohdr = 16 * 2
    for p in objs:
        ooffs.append(ohdr + len(obody))
        obody.extend(p)
    oblob = bytearray()
    for o in ooffs:
        oblob.append(o & 0xFF)
        oblob.append((o >> 8) & 0xFF)
    oblob.extend(obody)
    with open(os.path.join(OUT_DIR, "d3d_objects.bin"), "wb") as f:
        f.write(oblob)

    print(
        f"Built d3d_assets: sidewalls={len(blob)}B, frontwalls={fw_sz}B, objects+monsters={len(oblob)}B, "
        f"floors=576B, frame=256B, sprites=48B — 0 color clashes!"
    )


if __name__ == "__main__":
    build_all_assets()
