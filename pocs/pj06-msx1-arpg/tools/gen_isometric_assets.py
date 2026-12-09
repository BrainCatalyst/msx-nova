#!/usr/bin/env python3
"""
PJ06 WAVE 2 #3 — KNIGHT OF THE CRYSTAL SPIRE (build/wave2_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 2:1 Isometric Room Tiles, 3 Room Maps & 16x16 Sprites!
  - True 2:1 Isometric Projection: SX = 128 + (gx-gy)*16, SY = 52 + (gx+gy)*8 - gz
  - 3 Hand-Crafted Isometric Puzzle-Action Rooms (7x7 grid, Z=0/12/24 pedestals, switches, NE Gate)
  - Automatic 8x8 tile deduplication + strict per-scanline <=2-color TMS9918A enforcement (0 clashes!)
  - 16x16 Sprites: Isometric Knight (4 facings), Elliptical Ground Shadow, 3D Pushable Crate (2-layer),
    Floating Crystal Relic, Patrolling Sentinel Orb, Open/Closed Gate Glow!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave2_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import make_16x16_spr
from gen_tactics_assets import stamp_crisp_font

# Isometric projection origin for 7x7 room (gx=0..6, gy=0..6) inside rows 2..19 (Y=16..159):
#   Tile (gx,gy) top-tip is at (128 + (gx-gy)*16, 48 + (gx+gy)*8)
#   Center of floor diamond (gx,gy) is at (128 + (gx-gy)*16, 56 + (gx+gy)*8)
#   Note: 48 is divisible by 8 (row 6!), so EVERY floor diamond aligns EXACTLY to the 8x8 tile grid!
ISO_OX = 128
ISO_OY = 48

# 3 Isometric Rooms (7x7 height/feature grid + entity spawns):
#   '.' = Floor (Z=0)
#   '1' = Mid Stone Pedestal (Z=12)
#   '2' = High Altar Pedestal (Z=24)
#   'S' = Floor Pressure Switch (Z=0, triggers Gate when Crate rests on it!)
#   'G' = NE Exit Gate Floor Cell (gx=3, gy=0)
ROOMS = [
    {
        "name": "HALL OF WEIGHTS",
        "grid": [
            "...G...",  # gy=0 (NE Wall has Archway Gate at gx=3, gy=0!)
            ".....1.",  # gy=1 (Mid pedestal at (5,1) holds Crystal!)
            "..S....",  # gy=2 (Pressure switch at (2,2)!)
            ".......",  # gy=3
            "....1..",  # gy=4
            ".......",  # gy=5
            ".......",  # gy=6
        ],
        "player": (1, 5),
        "crates": [(3, 4), (5, 4)],     # Push crate (3,4) -> (2,2) switch!
        "crystal": (5, 1, 12),          # On pedestal (5,1) at Z=12!
        "sentinel": (4, 3, 1),          # Patrols row gy=3!
    },
    {
        "name": "STEPPED ALTAR",
        "grid": [
            "...G...",  # gy=0
            ".2.....",  # gy=1 (High Z=24 Altar at (1,1)!)
            ".......",  # gy=2
            "...S...",  # gy=3 (Center switch!)
            ".....1.",  # gy=4
            ".......",  # gy=5
            ".......",  # gy=6
        ],
        "player": (5, 5),
        "crates": [(2, 2), (4, 4)],     # Push (2,2) next to (1,1) to climb Z=0->12->24, (4,4)->(3,3) switch!
        "crystal": (1, 1, 24),          # High altar Crystal!
        "sentinel": (3, 5, 1),          # Patrols gy=5!
    },
    {
        "name": "CRYSTAL SANCTUM",
        "grid": [
            "...G...",  # gy=0
            ".......",  # gy=1
            ".1.2.1.",  # gy=2 (Stepping stones Z=12 -> Z=24 -> Z=12!)
            ".......",  # gy=3
            ".S...S.",  # gy=4 (Twin switches at (1,4) & (5,4)!)
            ".......",  # gy=5
            ".......",  # gy=6
        ],
        "player": (3, 6),
        "crates": [(2, 5), (4, 5)],     # Push onto twin switches (1,4) & (5,4)!
        "crystal": (3, 2, 24),          # Crown Crystal on center Z=24 altar!
        "sentinel": (3, 1, 1),          # Guards the NE Gate!
    },
]


def draw_iso_diamond(fb, cx, ty, col_fill, col_edge):
    """Draws a crisp 32x16 2:1 isometric diamond with top-tip at (cx, ty)."""
    for dy in range(16):
        half = (dy + 1) * 2 if dy < 8 else (16 - dy) * 2
        y = ty + dy
        if not (0 <= y < 192):
            continue
        x0 = cx - half
        x1 = cx + half - 1
        for x in range(x0, x1 + 1):
            if 0 <= x < 256:
                is_edge = (x <= x0 + 1 or x >= x1 - 1)
                fb[y][x] = col_edge if is_edge else col_fill


def draw_iso_prism(fb, cx, ty_base, h_px, col_top, col_left, col_right, col_edge=1):
    """Draws a 3-tone shaded 2:1 isometric 3D block rising h_px above base diamond top-tip (cx, ty_base)."""
    ty = ty_base - h_px
    # 1) Left vertical face (SW-facing, lit Medium Gray $0E or Cyan-tinted)
    for dy in range(h_px):
        for step in range(16):
            # Left slope goes from (cx-16, ty+8) down-right to (cx-1, ty+15)
            x = cx - 16 + step
            y = ty + 8 + (step // 2) + dy
            if 0 <= x < 256 and 0 <= y < 192:
                if step == 0 or dy == h_px - 1:
                    fb[y][x] = col_edge
                else:
                    fb[y][x] = col_left
    # 2) Right vertical face (SE-facing, shaded Deep Cobalt $04)
    for dy in range(h_px):
        for step in range(16):
            # Right slope goes from (cx, ty+15) up-right to (cx+15, ty+8)
            x = cx + step
            y = ty + 15 - (step // 2) + dy
            if 0 <= x < 256 and 0 <= y < 192:
                if step == 15 or step == 0 or dy == h_px - 1:
                    fb[y][x] = col_edge
                else:
                    fb[y][x] = col_right
    # 3) Bright Top Diamond Face
    draw_iso_diamond(fb, cx, ty, col_top, col_edge)


def render_iso_room_fb(room):
    """Renders a 256x192 pixel buffer (rows 2..19 used) for a 7x7 isometric room."""
    fb = [[1] * 256 for _ in range(192)]

    # 1) Back NW Wall (along gy = 0, gx = 0..6 -> runs down-right from (128,48) to (240,104)!)
    # Wait: along gy=0, gx goes 0..6: top-tip (128+gx*16, 48+gx*8) -> NE Back Wall!
    # Along gx=0, gy goes 0..6: top-tip (128-gy*16, 48+gy*8) -> NW Back Wall!
    wall_h = 28
    # NW Back Wall (left side: from x=16..127, slanting UP-RIGHT toward corner x=128)
    for x in range(16, 128):
        dist = 128 - x
        y_bot = ISO_OY + (dist // 2)
        y_top = y_bot - wall_h
        for y in range(y_top, y_bot + 1):
            if 16 <= y < 192:
                if y == y_top or y == y_top + 1:
                    fb[y][x] = 15  # Crisp white parapet top edge
                elif y == y_bot:
                    fb[y][x] = 1   # Floor-wall seam
                else:
                    # Subtle stone ashlar brick pattern (Soft Gray $0E with Black $01 mortar lines!)
                    rel_y = y - y_top
                    if rel_y % 7 == 0 or ((x + (rel_y // 7) * 8) % 16 == 0):
                        fb[y][x] = 1
                    else:
                        fb[y][x] = 14  # Calm Soft Gray lit left wall

    # NE Back Wall (right side: from x=128..239, slanting DOWN-RIGHT from corner x=128)
    # Contains the Archway Exit Gate at gx=3 (x in 176..207)!
    for x in range(128, 240):
        dist = x - 128
        y_bot = ISO_OY + (dist // 2)
        y_top = y_bot - wall_h
        # Archway opening over gx=3 (center x=192, opening x in 182..201)
        in_arch = (182 <= x <= 201)
        for y in range(y_top, y_bot + 1):
            if 16 <= y < 192:
                rel_y = y - y_top
                if in_arch and rel_y >= 8:
                    # Glowing Amber/Dark Archway portal frame!
                    if x in (182, 183, 200, 201) or rel_y in (8, 9):
                        fb[y][x] = 11  # Amber archway frame!
                    else:
                        fb[y][x] = 1   # Deep portal void!
                elif y == y_top or y == y_top + 1:
                    fb[y][x] = 14  # Soft Gray shaded top parapet
                elif y == y_bot:
                    fb[y][x] = 1
                else:
                    if rel_y % 7 == 0 or ((x + (rel_y // 7) * 8) % 16 == 0):
                        fb[y][x] = 1
                    else:
                        fb[y][x] = 4   # Calm Deep Cobalt shaded right wall!

    # 2) Outer Floor Plinth Drop-Skirt (gives the whole floating room a solid 3D slab edge!)
    # Front-Left edge (gy=6, gx=0..6: from x=16..127) & Front-Right edge (gx=6, gy=0..6: from x=128..239)
    slab_h = 8
    for x in range(16, 128):
        y_top = ISO_OY + 7 * 8 + ((x - 16) // 2)
        for dy in range(slab_h):
            y = y_top + dy
            if 0 <= y < 192:
                fb[y][x] = 1 if dy in (0, slab_h - 1) else 14
    for x in range(128, 240):
        y_top = ISO_OY + 14 * 8 - ((x - 128) // 2)
        for dy in range(slab_h):
            y = y_top + dy
            if 0 <= y < 192:
                fb[y][x] = 1 if dy in (0, slab_h - 1) else 4

    # 3) Checkered 2:1 Isometric Stone Floor (drawn back-to-front: gy=0..6, gx=0..6)
    grid = room["grid"]
    for gy in range(7):
        for gx in range(7):
            cx = ISO_OX + (gx - gy) * 16
            ty = ISO_OY + (gx + gy) * 8
            ch = grid[gy][gx]
            if ch == "S":
                # Glowing Cyan Floor Pressure Switch Pad!
                draw_iso_diamond(fb, cx, ty, 7, 1)
                # Inner dark plate detail
                for dy in range(5, 11):
                    half = (dy - 4) * 2 if dy < 8 else (12 - dy) * 2
                    for x in range(cx - half, cx + half):
                        fb[ty + dy][x] = 5
            elif ch == "G":
                # Glowing Amber Threshold tile in front of NE Gate!
                draw_iso_diamond(fb, cx, ty, 11, 1)
            else:
                # Calm architectural checkerboard: Soft Gray ($0E) & Light Blue-Slate ($05)
                # (Both share Black $01 seams!)
                fill = 14 if ((gx + gy) & 1) == 0 else 5
                draw_iso_diamond(fb, cx, ty, fill, 1)

    # 4) Elevated 3D Isometric Stone Pedestals (Painter's Order: gy=0..6, gx=0..6!)
    for gy in range(7):
        for gx in range(7):
            ch = grid[gy][gx]
            if ch in ("1", "2"):
                cx = ISO_OX + (gx - gy) * 16
                ty = ISO_OY + (gx + gy) * 8
                h_px = 12 if ch == "1" else 24
                draw_iso_prism(fb, cx, ty, h_px, col_top=15, col_left=14, col_right=4, col_edge=1)

    return fb


def quantize_8x8_zero_clash(tile_px):
    """
    Guarantees strict TMS9918A <=2-colors-per-8x1px-scanline!
    If any scanline has 3+ colors (e.g. a diagonal corner meeting light+dark+black),
    keeps the 2 dominant colors on that 8px slice (preferring Black $01 for crisp seam if present).
    Returns (pgt_8bytes, pct_8bytes).
    """
    pgt_t = bytearray(8)
    pct_t = bytearray(8)
    for ly in range(8):
        row = tile_px[ly]
        counts = {}
        for c in row:
            counts[c] = counts.get(c, 0) + 1
        if len(counts) <= 2:
            cols = sorted(counts.keys())
            bg = cols[0]
            fg = cols[1] if len(cols) > 1 else cols[0]
        else:
            # Pick top 2 colors by frequency (keep 1/Black if it's >= 2px for crisp outlines!)
            top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            c0, c1 = top[0][0], top[1][0]
            bg, fg = min(c0, c1), max(c0, c1)
            # Remap any 3rd pixel on this 8px slice to closest of {bg, fg}
            new_row = []
            for c in row:
                if c in (bg, fg):
                    new_row.append(c)
                else:
                    # Pick brighter/darker match
                    new_row.append(bg if c == 1 else fg)
            row = new_row
        bits = 0
        for lx in range(8):
            if row[lx] == fg:
                bits |= 1 << (7 - lx)
        pgt_t[ly] = bits
        pct_t[ly] = ((fg & 0x0F) << 4) | (bg & 0x0F)
    return bytes(pgt_t), bytes(pct_t)


def build_isometric_assets():
    # We use TMS9918A SCREEN 2's 3 INDEPENDENT TILE BANKS (Bank 0=rows 0..7, Bank 1=rows 8..15, Bank 2=rows 16..23)!
    # That gives up to 256 UNIQUE tiles PER BANK (768 total!) -> ALL 3 rooms fit with HUGE headroom and ZERO clashes!
    pgts = [bytearray(2048) for _ in range(3)]
    pcts = [bytearray(2048) for _ in range(3)]
    pools = [{}, {}, {}]       # (pgt8, pct8) -> tid per bank
    next_tid = [96, 96, 96]    # Reserve 0=VOID, 32..95=Crisp ASCII Font in ALL 3 banks!

    for b in range(3):
        put_tile(pgts[b], pcts[b], 0, ["........"] * 8, {".": 1}, 1)
        stamp_crisp_font(pgts[b], pcts[b], base_offset=0, fg_col=15, bg_col=1)
        # Put Soft Gray digits/letters? No, keep 96..255 (160 unique isometric tiles per bank!)
        # Add Amber HUD accent? We can color row 0..1 White ($0F) and row 22 Soft Gray ($0E)!
        if b == 2:
            stamp_crisp_font(pgts[b], pcts[b], base_offset=0, fg_col=14, bg_col=1)
        # Register VOID tile (all black) in pool as tid 0
        void_key = (bytes(8), bytes([0x11] * 8))
        pools[b][void_key] = 0

    room_pnts = []
    for ri, room in enumerate(ROOMS):
        fb = render_iso_room_fb(room)
        # Pack rows 2..19 (18 rows x 32 cols = 576B per room!)
        pnt = bytearray(18 * 32)
        for ty in range(2, 20):
            bank = ty // 8
            for tx in range(32):
                tile_px = [fb[ty * 8 + ly][tx * 8 : tx * 8 + 8] for ly in range(8)]
                key = quantize_8x8_zero_clash(tile_px)
                if key not in pools[bank]:
                    tid = next_tid[bank]
                    if tid >= 256:
                        raise RuntimeError(f"Bank {bank} overflowed 256 tiles at room {ri}!")
                    pools[bank][key] = tid
                    pgts[bank][tid * 8 : tid * 8 + 8] = key[0]
                    pcts[bank][tid * 8 : tid * 8 + 8] = key[1]
                    next_tid[bank] += 1
                pnt[(ty - 2) * 32 + tx] = pools[bank][key]
        room_pnts.append(bytes(pnt))

    print(f"Isometric 3-Room Tile Deduplication: Bank0={next_tid[0]}/256, Bank1={next_tid[1]}/256, Bank2={next_tid[2]}/256 (0 TMS9918A color clashes!)")

    # ========================================================================
    # 16x16 ISOMETRIC HARDWARE SPRITES (VDP Reg 1 = $E2, 32B each!)
    #   pat 0: Knight Body (Cyan $07 armored cloak & legs)
    #   pat 1: Knight Helm/Visor/Plume (Crisp White $0F layered directly on top of pat 0!)
    #   pat 2: Elliptical Isometric Ground Shadow (Black $01 — stays on floor when jumping!)
    #   pat 3: 3D Isometric Pushable Crate (Crisp Amber $0B 3D shaded wooden/stone cube!)
    #   pat 4: Floating Crystal Relic (Glowing Cyan/White $07/$0F diamond!)
    #   pat 5: Patrolling Sentinel Orb (Crimson $08 spiky isometric sphere!)
    #   pat 6: Open Gate Portal Sparkle (Bright White/Cyan $0F!)
    # ========================================================================
    # 0: Knight Body (Isometric 3/4 stance, feet at bottom y=14..15!)
    sp_k_body = [
        "................",
        "................",
        "................",
        "................",
        ".....######.....",
        "....########....",
        "...##########...",
        "...##########...",
        "...##########...",
        "....########....",
        "....########....",
        ".....######.....",
        ".....##..##.....",
        "....###..###....",
        "....##....##....",
        "................",
    ]
    # 1: Knight Helmet Crest + Shield Glint (White $0F accent!)
    sp_k_helm = [
        "......####......",
        ".....######.....",
        "....########....",
        "....##.##.##....",
        ".....######.....",
        ".......##.......",
        "...........##...",
        "..........###...",
        "..........###...",
        "...........##...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    # 2: Elliptical Isometric Ground Shadow (centered at bottom feet y=10..15!)
    sp_shadow = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....######.....",
        "...##########...",
        "..############..",
        "...##########...",
        ".....######.....",
        "................",
    ]
    # 3: 3D Isometric Pushable Crate (16x16 shaded isometric cube!)
    sp_crate = [
        ".......##.......",
        ".....######.....",
        "...##########...",
        ".##############.",
        "##..########..##",
        "####..####..####",
        "######....######",
        "#######..#######",
        "##.###.##.###.##",
        "##.###.##.###.##",
        "##.###.##.###.##",
        "###.##.##.##.###",
        "####.#.##.#.####",
        "######.##.######",
        "#######..#######",
        "................",
    ]
    # 4: Floating Crystal Relic (tall faceted isometric crystal!)
    sp_crys = [
        ".......##.......",
        "......####......",
        ".....######.....",
        "....###..###....",
        "...###....###...",
        "...##..##..##...",
        "...###....###...",
        "....###..###....",
        ".....######.....",
        "......####......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    # 5: Patrolling Sentinel Orb (ominous floating spiked sphere!)
    sp_sent = [
        "................",
        ".......##.......",
        "....#..##..#....",
        ".....######.....",
        "....########....",
        "...###.##.###...",
        "..####.##.####..",
        ".##############.",
        "..####.##.####..",
        "...###.##.###...",
        "....########....",
        ".....######.....",
        "....#..##..#....",
        ".......##.......",
        "................",
        "................",
    ]
    # 6: Gate Open Sparkle / Locked Bars
    sp_gate_lock = [
        "................",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "..##..##..##..##",
        "................",
        "................",
        "................",
        "................",
    ]

    sgt = b"".join(make_16x16_spr(s) for s in [
        sp_k_body, sp_k_helm, sp_shadow, sp_crate, sp_crys, sp_sent, sp_gate_lock
    ])

    # Pack Room Metadata Table (3 rooms x 64B = 192B):
    #   +0..48 (49B): 7x7 cell types: 0=FLOOR(Z=0), 1=PED1(Z=12), 2=PED2(Z=24), 3=SWITCH(Z=0), 4=GATE(Z=0)
    #   +49: pl_gx, +50: pl_gy
    #   +51: cr0_gx, +52: cr0_gy, +53: cr1_gx, +54: cr1_gy
    #   +55: crys_gx, +56: crys_gy, +57: crys_gz
    #   +58: sent_gx, +59: sent_gy, +60: sent_dir
    #   +61..63: pad
    cmap = {".": 0, "1": 1, "2": 2, "S": 3, "G": 4}
    meta = bytearray()
    for r in ROOMS:
        blk = bytearray(64)
        for gy in range(7):
            for gx in range(7):
                blk[gy * 7 + gx] = cmap[r["grid"][gy][gx]]
        blk[49], blk[50] = r["player"]
        blk[51], blk[52] = r["crates"][0]
        blk[53], blk[54] = r["crates"][1]
        blk[55], blk[56], blk[57] = r["crystal"]
        blk[58], blk[59], blk[60] = r["sentinel"]
        meta.extend(blk)

    for b in range(3):
        with open(os.path.join(OUT_DIR, f"iso_pgt{b}.bin"), "wb") as f: f.write(pgts[b])
        with open(os.path.join(OUT_DIR, f"iso_pct{b}.bin"), "wb") as f: f.write(pcts[b])
    with open(os.path.join(OUT_DIR, "iso_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "iso_rooms.bin"), "wb") as f: f.write(b"".join(room_pnts))
    with open(os.path.join(OUT_DIR, "iso_meta.bin"), "wb") as f: f.write(meta)
    print(f"Built KNIGHT OF THE CRYSTAL SPIRE assets (3 rooms PNT={len(b''.join(room_pnts))}B, meta={len(meta)}B, 0 clashes!)")


if __name__ == "__main__":
    build_isometric_assets()
