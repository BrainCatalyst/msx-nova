#!/usr/bin/env python3
"""
PJ06 WAVE 4 #3 (UPGRADED) — CUBOID SPIRE: 3D ROLLING BLOCK (build/wave4_assets/)
Generates raw 4bpp (2 pixels/byte, 0=transparent, 1..15=exact MSX1 color) 2:1 Isometric Stamps
for Z80 Scanline Pixel-Exact Painter's Compositing (ZERO isometric line/fill overlap bleed!):
  - 5 Isometric Platform Tile Stamps (32x20px = 16 bytes/row x 20 rows = 320B each):
      0: Stone Platform Tile (Light Gray 14 top + crisp 1px Black seam + Blue 5/4 3D side slab)
      1: Fragile Amber Glass Tile (Warm Amber 11 lattice — shatters if STANDING!)
      2: Emerald Switch Plate Tile (Emerald 3 diamond + crisp White 15 switch button)
      3: Retractable Emerald Bridge Tile (Activated by switch!)
      4: Cyan Goal Hole Tile (Deep Black square pit framed in glowing Electric Cyan 7!)
  - 3 Rigid 1:1:2 Two-Cube Cuboid Stamps (48x44px = 24 bytes/row x 44 rows = 1056B each):
      * Exact invariant 2:1 scale: 1 unit height = 14px, 2 units height = 28px!
      * Crisp 1px mid-joint seam dividing the cuboid into TWO identical 1x1x1 unit cubes
        in ALL 3 orientations (STANDING, LYING_X, LYING_Y) so shape NEVER distorts when rolling!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave4_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8
from gen_tactics_assets import stamp_crisp_font


def pack_4bpp_stamp(w, h, draw_fn):
    """
    Pack a (w x h) exact MSX1 color grid (0=transparent, 1..15=TMS9918A color)
    into raw 4bpp nibbles (high nibble = even x, low nibble = odd x).
    """
    assert w % 2 == 0
    grid = [[0] * w for _ in range(h)]
    draw_fn(grid, w, h)
    out = bytearray()
    for y in range(h):
        for x in range(0, w, 2):
            hi = grid[y][x] & 0x0F
            lo = grid[y][x + 1] & 0x0F
            out.append((hi << 4) | lo)
    return bytes(out)


def draw_iso_diamond(grid, cx, cy, top_col, seam_col, left_col, right_col, thickness=4, pattern=None):
    """Draw a razor-sharp 32x16 2:1 isometric diamond top + non-overlapping 4px 3D side slab."""
    W, H = len(grid[0]), len(grid)
    # 1) Top 2:1 diamond (dy = 0..15) with crisp 1px border seam
    for dy in range(16):
        y = cy + dy
        hw = (dy + 1) * 2 if dy < 8 else (16 - dy) * 2
        x0, x1 = cx - hw, cx + hw - 1
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H:
                is_edge = (x == x0 or x == x1 or x == x0 + 1 or x == x1 - 1)
                if is_edge:
                    grid[y][x] = seam_col
                elif pattern == "glass":
                    grid[y][x] = top_col if ((x + y) & 1) == 0 else 1
                elif pattern == "hole":
                    in_hole = (4 <= dy <= 11) and (abs(x - cx) < max(0, hw - 6))
                    grid[y][x] = 1 if in_hole else top_col
                elif pattern == "switch":
                    in_sw = (5 <= dy <= 10) and (abs(x - cx) < max(0, hw - 7))
                    grid[y][x] = 15 if in_sw else top_col
                else:
                    grid[y][x] = top_col
    # 2) 3D Side Slabs strictly BELOW the diamond (never touch top face!)
    for dy in range(8, 16):
        hw = (16 - dy) * 2
        for t in range(1, thickness + 1):
            y = cy + dy + t
            if y >= H:
                continue
            x0, x1 = cx - hw, cx + hw - 1
            for x in range(x0, x1 + 1):
                if 0 <= x < W and grid[y][x] == 0:
                    if t == thickness or x == x0 or x == x1:
                        grid[y][x] = 1      # crisp 1px black underside edge
                    else:
                        grid[y][x] = left_col if x < cx else right_col


def draw_rigid_cuboid(grid, ox, oy, sx_u, sy_u, h_px, top_c, left_c, right_c, mode):
    """
    Draw a rigid 1:1:2 two-cube cuboid in exact 2:1 isometric projection:
      - 1 unit height = 14px (LYING_X / LYING_Y), 2 units height = 28px (STANDING)
      - Crisp 1px black perimeter outline + crisp 1px mid-joint seam showing the two 1x1x1 cubes!
    """
    W, H = len(grid[0]), len(grid)

    def fill_poly(pts, col):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a = max(0, int(round(xs[k])))
                b = min(W - 1, int(round(xs[k + 1])))
                for x in range(a, b + 1):
                    grid[y][x] = col

    def draw_line(p0, p1, col):
        x0, y0 = int(round(p0[0])), int(round(p0[1]))
        x1, y1 = int(round(p1[0])), int(round(p1[1]))
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            if 0 <= x0 < W and 0 <= y0 < H:
                grid[y0][x0] = col
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    p00 = (ox, oy - h_px)
    p10 = (ox + 16 * sx_u, oy + 8 * sx_u - h_px)
    p01 = (ox - 16 * sy_u, oy + 8 * sy_u - h_px)
    p11 = (ox + 16 * (sx_u - sy_u), oy + 8 * (sx_u + sy_u) - h_px)

    b01 = (p01[0], p01[1] + h_px)
    b11 = (p11[0], p11[1] + h_px)
    b10 = (p10[0], p10[1] + h_px)

    # Fill 3 visible faces cleanly
    fill_poly([p01, p11, b11, b01], left_c)
    fill_poly([p11, p10, b10, b11], right_c)
    fill_poly([p00, p10, p11, p01], top_c)

    # Crisp 1px Black wireframe edges (outer silhouette + interior 3-face ridges!)
    for a, b in [
        (p00, p10), (p10, p11), (p11, p01), (p01, p00),
        (p01, b01), (p11, b11), (p10, b10),
        (b01, b11), (b11, b10),
    ]:
        draw_line(a, b, 1)

    # Crisp 1px MID-CUBE JOINT SEAM (visually proves rigid 2-cube 1:1:2 geometry across all rolls!)
    if mode == "stand":
        # Horizontal belt halfway up at z = 14px!
        m01 = (p01[0], p01[1] + 14)
        m11 = (p11[0], p11[1] + 14)
        m10 = (p10[0], p10[1] + 14)
        draw_line(m01, m11, 1)
        draw_line(m11, m10, 1)
    elif mode == "lyx":
        # Vertical cut at x = 1 across top face & right-facing (SE) wall!
        mt0 = (ox + 16, oy + 8 - h_px)
        mt1 = (ox, oy + 16 - h_px)
        mb1 = (ox, oy + 16)
        draw_line(mt0, mt1, 1)
        draw_line(mt1, mb1, 1)
    elif mode == "lyy":
        # Vertical cut at y = 1 across top face & left-facing (SW) wall!
        mt0 = (ox - 16, oy + 8 - h_px)
        mt1 = (ox, oy + 16 - h_px)
        mb1 = (ox, oy + 16)
        draw_line(mt0, mt1, 1)
        draw_line(mt1, mb1, 1)


def build_bloxorz_assets():
    # 1) 5 Raw 4bpp Isometric Platform Tile Stamps (32x20px = 320B each -> 1600B total!)
    st_stone  = pack_4bpp_stamp(32, 20, lambda g, w, h: draw_iso_diamond(g, 16, 0, 14, 1, 5, 4, thickness=4))
    st_glass  = pack_4bpp_stamp(32, 20, lambda g, w, h: draw_iso_diamond(g, 16, 0, 11, 1, 10, 6, thickness=4, pattern="glass"))
    st_switch = pack_4bpp_stamp(32, 20, lambda g, w, h: draw_iso_diamond(g, 16, 0, 3,  1, 2, 2, thickness=4, pattern="switch"))
    st_bridge = pack_4bpp_stamp(32, 20, lambda g, w, h: draw_iso_diamond(g, 16, 0, 3,  1, 2, 2, thickness=3))
    st_goal   = pack_4bpp_stamp(32, 20, lambda g, w, h: draw_iso_diamond(g, 16, 0, 7,  1, 5, 4, thickness=4, pattern="hole"))

    # 2) 3 Raw 4bpp Rigid 1:1:2 Cuboid Stamps (48x46px = 24B/row x 46 = 1104B each -> 3312B total!)
    #    Invariant 1-unit = 14px, 2-unit = 28px!
    #    World north-vertex match:
    #      - STANDING: placed at (sx-8, sy-28); ox=24, oy=28 -> world = (sx+16, sy)! Height spans y=0..44!
    #      - LYING_X : placed at (sx,   sy-14); ox=16, oy=14 -> world = (sx+16, sy)! Height spans y=0..38!
    #      - LYING_Y : placed at (sx-16,sy-14); ox=32, oy=14 -> world = (sx+16, sy)! Height spans y=0..38!
    cb_stand = pack_4bpp_stamp(48, 46, lambda g, w, h: draw_rigid_cuboid(g, 24, 28, 1, 1, 28, 15, 7, 5, "stand"))
    cb_lyx   = pack_4bpp_stamp(48, 46, lambda g, w, h: draw_rigid_cuboid(g, 16, 14, 2, 1, 14, 15, 7, 5, "lyx"))
    cb_lyy   = pack_4bpp_stamp(48, 46, lambda g, w, h: draw_rigid_cuboid(g, 32, 14, 1, 2, 14, 15, 7, 5, "lyy"))

    # 3) Bank 2 Crisp HUD Tileset (rows 16..23)
    pgt2 = bytearray(2048)
    pct2 = bytearray(2048)
    verify_8x8(["........"] * 8, {".": 1}, "BX_VOID")
    put_tile(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1)
    put_tile(pgt2, pct2, 1, ["........","WWWWWWWW","GGGGGGGG","BBBBBBBB","........","........","........","........"], {".": 1, "W": 15, "G": 14, "B": 4}, 1)
    put_tile(pgt2, pct2, 2, ["...#...."] * 8, {".": 1, "#": 10}, 1)
    stamp_crisp_font(pgt2, pct2, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt2, pct2, base_offset=96, fg_col=14, bg_col=1)

    with open(os.path.join(OUT_DIR, "bx_tiles.bin"), "wb") as f:
        f.write(st_stone + st_glass + st_switch + st_bridge + st_goal)
    with open(os.path.join(OUT_DIR, "bx_cuboids.bin"), "wb") as f:
        f.write(cb_stand + cb_lyx + cb_lyy)
    with open(os.path.join(OUT_DIR, "bx_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "bx_pct2.bin"), "wb") as f: f.write(pct2)
    print(f"Built UPGRADED CUBOID SPIRE 4bpp assets (Tiles={len(st_stone)*5}B, Cuboids={len(cb_stand)*3}B, Bank2=4KB)")


if __name__ == "__main__":
    build_bloxorz_assets()
