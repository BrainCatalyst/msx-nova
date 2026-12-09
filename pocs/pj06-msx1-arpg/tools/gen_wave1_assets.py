#!/usr/bin/env python3
"""
PJ06 WAVE 1 — MSX1 SCREEN 2 Asset Generator (build/wave1_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 tiles, sprites & stage data for:
  1) BOMBERMAN    (bmb_pgt/pct/sgt.bin + bmb_stages.bin)
  2) BOULDER DASH (bld_pgt/pct/sgt.bin + bld_caves.bin)
  3) PINBALL      (pin_pgt/pct/sgt.bin + pin_table.bin)
Every 8x8 tile is verified against TMS9918A's 2-color-per-scanline rule.
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave1_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import FONT_8X8, verify_8x8, make_16x16_spr, stamp_ascii_font


def put_16x16_tile(pgt, pct, base_tid, rows16, cmap, bg_col, label):
    """Splits a 16x16 pixel grid into 4 consecutive 8x8 tiles: TL(+0), TR(+1), BL(+2), BR(+3)."""
    assert len(rows16) == 16 and all(len(r) == 16 for r in rows16), f"{label} bad 16x16"
    quads = [
        ([r[:8] for r in rows16[:8]], 0, "TL"),
        ([r[8:] for r in rows16[:8]], 1, "TR"),
        ([r[:8] for r in rows16[8:]], 2, "BL"),
        ([r[8:] for r in rows16[8:]], 3, "BR"),
    ]
    for qrows, off, tag in quads:
        verify_8x8(qrows, cmap, f"{label}_{tag}")
        put_tile(pgt, pct, base_tid + off, qrows, cmap, bg_col)


def stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1):
    """Tiles 32..95 = fg_hi (White), Tiles 128..191 (+96) = fg_lo (Gray)."""
    stamp_ascii_font(pgt, pct, fg_col=fg_hi, bg_col=bg)
    for code in range(32, 96):
        put_tile(pgt, pct, code + 96, FONT_8X8.get(chr(code), FONT_8X8[" "]), {".": bg, "#": fg_lo}, bg)


# ============================================================================
# 1) BOMBERMAN ASSETS (15x11 Full 16x16px Grid + Steel Pillars + Soft Bricks + Flames)
# ============================================================================
def build_bomberman_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1)

    # Tile layout (16x16 blocks = 4 tiles each, stored in 192..255 and 4..31 & 96..127!):
    # Free ranges: 4..31 (28 tiles = 7 blocks), 96..127 (32 tiles = 8 blocks), 192..255 (64 tiles = 16 blocks) -> 31 16x16 blocks!
    # Palette: Classic Hudson Bomberman Dark Green ($0C) arena floor, Soft Gray/White Steel ($0E/$0F),
    #          Warm Terracotta/Gray Bricks ($06/$0E), Black/Amber Bombs, Bright Amber/Red Flames!

    # 192..195: FLOOR (clean dark green $0C with subtle $02 micro-corner dot)
    t_floor = [
        "GGGGGGGGGGGGGGGG",
        "GggggggggggggggG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GgGGGGGGGGGGGGgG",
        "GggggggggggggggG",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16_tile(pgt, pct, 192, t_floor, {"G": 12, "g": 2}, 12, "BMB_FLOOR")

    # 196..199: STEEL PILLAR (beveled metallic block: $0F top highlight, $0E body, $01 dark shadow — 2 colors/scanline!)
    t_steel = [
        "WWWWWWWWWWWWWWWW",
        "WGGGGGGGGGGGGGGW",
        "WGGGGGGGGGGGGGGW",
        "WGWWWWWWWWWWWWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "KGGGGGGGGGGGGGGK",
        "KGGGGGGGGGGGGGGK",
        "KGGGGGGGGGGGGGGK",
        "KKKKKKKKKKKKKKKK",
    ]
    put_16x16_tile(pgt, pct, 196, t_steel, {"W": 15, "G": 14, "K": 1}, 14, "BMB_STEEL")

    # 200..203: SOFT BRICK (destructible terracotta masonry: $09/$06 bricks with $01 dark mortar — 2 colors/scanline!)
    t_brick = [
        "KKKKKKKKKKKKKKKK",
        "KHHHHHHKKHHHHHHK",
        "KBBBBBBKKBBBBBBK",
        "KBBBBBBKKBBBBBBK",
        "KKKKKKKKKKKKKKKK",
        "HHHKKHHHHHHKKHHH",
        "BBBKKBBBBBBKKBBB",
        "BBBKKBBBBBBKKBBB",
        "KKKKKKKKKKKKKKKK",
        "KHHHHHHKKHHHHHHK",
        "KBBBBBBKKBBBBBBK",
        "KBBBBBBKKBBBBBBK",
        "KKKKKKKKKKKKKKKK",
        "HHHKKHHHHHHKKHHH",
        "BBBKKBBBBBBKKBBB",
        "KKKKKKKKKKKKKKKK",
    ]
    put_16x16_tile(pgt, pct, 200, t_brick, {"K": 1, "H": 9, "B": 6}, 1, "BMB_BRICK")

    # 204..207: BOMB FRAME 0 (normal round black bomb on dark green floor + bright amber fuse spark!)
    t_bomb0 = [
        "GGGGGGGGGGYYGGGG",
        "GGGGGGGGGYGGGGGG",
        "GGGGGGGKKGGGGGGG",
        "GGGGGKKKKKKGGGGG",
        "GGGGKKKKKKKKGGGG",
        "GGGKKKKKKKKKKGGG",
        "GGKKKKKKKKKKKKGG",
        "GGKKKKKKKKKKKKGG",
        "GGKKKKKKKKKKKKGG",
        "GGKKKKKKKKKKKKGG",
        "GGKKKKKKKKKKKKGG",
        "GGGKKKKKKKKKKGGG",
        "GGGGKKKKKKKKGGGG",
        "GGGGGKKKKKKGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16_tile(pgt, pct, 204, t_bomb0, {"G": 12, "K": 1, "Y": 11}, 12, "BMB_BOMB0")

    # 208..211: BOMB FRAME 1 (pulsed swollen bomb + red fuse flash!)
    t_bomb1 = [
        "GGGGGGGGGRRRGGGG",
        "GGGGGGGGGRGGGGGG",
        "GGGGGGKKKKGGGGGG",
        "GGGGKKKKKKKKGGGG",
        "GGGKKKKKKKKKKGGG",
        "GGKKKKKKKKKKKKGG",
        "GKKKKKKKKKKKKKKG",
        "GKKKKKKKKKKKKKKG",
        "GKKKKKKKKKKKKKKG",
        "GKKKKKKKKKKKKKKG",
        "GKKKKKKKKKKKKKKG",
        "GGKKKKKKKKKKKKGG",
        "GGGKKKKKKKKKKGGG",
        "GGGGKKKKKKKKGGGG",
        "GGGGGGKKKKGGGGGG",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16_tile(pgt, pct, 208, t_bomb1, {"G": 12, "K": 1, "R": 8}, 12, "BMB_BOMB1")

    # 212..215: EXPLOSION CENTER (bright White/Amber core + Red outer blaze — 2 colors per scanline!)
    t_exp_c = [
        "GGGGRRRRRRRRGGGG",
        "GGRRRRRRRRRRRRGG",
        "GRRYYYYYYYYYYRRG",
        "RRRYYYYYYYYYYRRR",
        "RRYYWWWWWWWWYYRR",
        "RRYYWWWWWWWWYYRR",
        "RRYWWWWWWWWWWYRR",
        "RRYWWWWWWWWWWYRR",
        "RRYWWWWWWWWWWYRR",
        "RRYWWWWWWWWWWYRR",
        "RRYYWWWWWWWWYYRR",
        "RRYYWWWWWWWWYYRR",
        "RRRYYYYYYYYYYRRR",
        "GRRYYYYYYYYYYRRG",
        "GGRRRRRRRRRRRRGG",
        "GGGGRRRRRRRRGGGG",
    ]
    # Note: scanlines 2..3 have G, R, Y -> 3 colors! Keep outer background pure Red or Amber+White on lines 2..13!
    t_exp_c = [
        "GGGGGRRRRRRGGGGG",
        "GGGRRRRRRRRRRGGG",
        "RRRRYYYYYYYYRRRR",
        "RRRYYYYYYYYYYRRR",
        "YYYYWWWWWWWWYYYY",
        "YYYYWWWWWWWWYYYY",
        "YYYWWWWWWWWWWYYY",
        "YYYWWWWWWWWWWYYY",
        "YYYWWWWWWWWWWYYY",
        "YYYWWWWWWWWWWYYY",
        "YYYYWWWWWWWWYYYY",
        "YYYYWWWWWWWWYYYY",
        "RRRYYYYYYYYYYRRR",
        "RRRRYYYYYYYYRRRR",
        "GGGRRRRRRRRRRGGG",
        "GGGGGRRRRRRGGGGG",
    ]
    put_16x16_tile(pgt, pct, 212, t_exp_c, {"G": 12, "R": 8, "Y": 11, "W": 15}, 12, "BMB_EXPC")

    # 216..219: EXPLOSION HORIZONTAL BEAM
    t_exp_h = [
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "RRRRRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        "YYYYYYYYYYYYYYYY",
        "YYYYYYYYYYYYYYYY",
        "WWWWWWWWWWWWWWWW",
        "WWWWWWWWWWWWWWWW",
        "WWWWWWWWWWWWWWWW",
        "WWWWWWWWWWWWWWWW",
        "YYYYYYYYYYYYYYYY",
        "YYYYYYYYYYYYYYYY",
        "RRRRRRRRRRRRRRRR",
        "RRRRRRRRRRRRRRRR",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16_tile(pgt, pct, 216, t_exp_h, {"G": 12, "R": 8, "Y": 11, "W": 15}, 12, "BMB_EXPH")

    # 220..223: EXPLOSION VERTICAL BEAM (each 8px tile uses at most 2 colors: left tile G+R or R+Y -> wait, G,R,Y,W horizontally!
    # Keep each 8px half strictly <=2 colors per scanline! Left half: cols 0..1=G, 2..7=Y/R? Let's make cols 0..1=G, 2..7=Y on outer and W on center?
    # Even cleaner: Left half uses ONLY {G, R} or {R, Y} or {G, Y}: cols 0..1=G, cols 2..7=Y (with R on edge rows? No, keep 2 colors!)
    # If vertical beam is cols 2..13 = bright Amber $0B on Green $0C with alternating horizontal highlight bands of White $0F / Red $08!)
    t_exp_v = [
        "GGRRRRRRRRRRRRGG",
        "GGRRRRRRRRRRRRGG",
        "GGYYYYYYYYYYYYGG",
        "GGYYYYYYYYYYYYGG",
        "GGWWWWWWWWWWWWGG",
        "GGWWWWWWWWWWWWGG",
        "GGYYYYYYYYYYYYGG",
        "GGYYYYYYYYYYYYGG",
        "GGYYYYYYYYYYYYGG",
        "GGYYYYYYYYYYYYGG",
        "GGWWWWWWWWWWWWGG",
        "GGWWWWWWWWWWWWGG",
        "GGYYYYYYYYYYYYGG",
        "GGYYYYYYYYYYYYGG",
        "GGRRRRRRRRRRRRGG",
        "GGRRRRRRRRRRRRGG",
    ]
    put_16x16_tile(pgt, pct, 220, t_exp_v, {"G": 12, "R": 8, "Y": 11, "W": 15}, 12, "BMB_EXPV")

    # 224..227: POWER-UP FIRE (Framed Amber/Red Flame Badge!)
    t_item_f = [
        "GGGGGGGGGGGGGGGG",
        "GYYYYYYYYYYYYYYG",
        "GYKKKKKKKKKKKKYG",
        "GYKKKKRRRRKKKKYG",
        "GYKKKRRRRRRKKKYG",
        "GYKKRRRRRRRRKKYG",
        "GYKKRRRRRRRRKKYG",
        "GYKKKYYYYYYKKKYG",
        "GYKKYYYYYYYYKKYG",
        "GYKKYYYYYYYYKKYG",
        "GYKKKYYYYYYKKKYG",
        "GYKKKKWWWWKKKKYG",
        "GYKKKKWWWWKKKKYG",
        "GYKKKKKKKKKKKKYG",
        "GYYYYYYYYYYYYYYG",
        "GGGGGGGGGGGGGGGG",
    ]
    # Ensure <=2 colors per 8px scanline: replace border G with K on rows 1..14 so frame is Y+K, inner R+K or Y+K!
    t_item_f = [
        "KKKKKKKKKKKKKKKK",
        "KYYYYYYYYYYYYYYK",
        "KYKKKKKKKKKKKKYK",
        "KKKKKKRRRRKKKKKK",
        "KKKKKRRRRRRKKKKK",
        "KKKKRRRRRRRRKKKK",
        "KKKKRRRRRRRRKKKK",
        "KYKKKYYYYYYKKKYK",
        "KYKKYYYYYYYYKKYK",
        "KYKKYYYYYYYYKKYK",
        "KYKKKYYYYYYKKKYK",
        "KKKKKKWWWWKKKKKK",
        "KKKKKKWWWWKKKKKK",
        "KYKKKKKKKKKKKKYK",
        "KYYYYYYYYYYYYYYK",
        "KKKKKKKKKKKKKKKK",
    ]
    put_16x16_tile(pgt, pct, 224, t_item_f, {"K": 1, "R": 8, "Y": 11, "W": 15}, 1, "BMB_FIRE")

    # 228..231: POWER-UP BOMB+ (Framed Cyan Bomb Badge!)
    t_item_b = [
        "KKKKKKKKKKKKKKKK",
        "KCCCCCCCCCCCCCCK",
        "KCKKKKKKKKKKKKCK",
        "KCKKKKKKKYYKKKCK",  # wait: 3 colors C, K, Y! Make fuse rows K+Y!
        "KCKKKKKKCCCCKKCK",
        "KCKKKKKCCCCCCKCK",
        "KCKKKKCCCCCCCCCK",
        "KCKKKKCCCCCCCCCK",
        "KCKKKKCCCCCCCCCK",
        "KCKKKKCCCCCCCCCK",
        "KCKKKKCCCCCCCCCK",
        "KCKKKKKCCCCCCKCK",
        "KCKKKKKKCCCCKKCK",
        "KCKKKKKKKKKKKKCK",
        "KCCCCCCCCCCCCCCK",
        "KKKKKKKKKKKKKKKK",
    ]
    t_item_b[3] = "KKKKKKKKKYYKKKKK"
    put_16x16_tile(pgt, pct, 228, t_item_b, {"K": 1, "C": 7, "Y": 11}, 1, "BMB_BOMBUP")

    # 232..235: EXIT DOOR (Glowing Cyan/White Archway!)
    t_door = [
        "KKKKKKKKKKKKKKKK",
        "KCCCCCCCCCCCCCCK",
        "KCWWWWWWWWWWWWCK",
        "KCWCCCCCCCCCCWCK",
        "KCWCWWWWWWWWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCWCCCCCCWCWCK",
        "KCWCCCCCCCCCCWCK",
        "KKKKKKKKKKKKKKKK",
    ]
    # Note rows 2..14 have K, C, W (3 colors on outer cols 0,1,2)! Make outer cols C instead of K on rows 2..14!
    t_door = [
        "CCCCCCCCCCCCCCCC",
        "CCCCCCCCCCCCCCCC",
        "CCWWWWWWWWWWWWCC",
        "CCWCCCCCCCCCCWCC",
        "CCWCWWWWWWWWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCWCCCCCCWCWCC",
        "CCWCCCCCCCCCCWCC",
        "CCCCCCCCCCCCCCCC",
    ]
    put_16x16_tile(pgt, pct, 232, t_door, {"C": 7, "W": 15}, 7, "BMB_DOOR")

    # Sprites (16x16 mode $E2, 32B each):
    # 0: Bomberman Walk F0 (Iconic white helmet with antenna bobble + visor + boots!)
    sp_pl0 = [
        ".......##.......",
        "......####......",
        ".......##.......",
        "....########....",
        "...##########...",
        "..###..##..###..",
        "..###..##..###..",
        "..############..",
        "...##########...",
        "....########....",
        "...##########...",
        "..##.######.##..",
        ".....######.....",
        "....###..###....",
        "...###....###...",
        "................",
    ]
    # 1: Bomberman Walk F1 (stepping stride!)
    sp_pl1 = sp_pl0[:12] + [
        "....########....",
        "...###....###...",
        "..###......###..",
        "................",
    ]
    # 2: Enemy Balloom F0 (Cute round balloon monster with eyes!)
    sp_en0 = [
        "................",
        "....########....",
        "..############..",
        ".##############.",
        ".###..####..###.",
        ".###.#.##.#.###.",
        ".###..####..###.",
        ".##############.",
        ".####..##..####.",
        ".#####....#####.",
        "..############..",
        "...##########...",
        ".....######.....",
        "......####......",
        ".......##.......",
        "................",
    ]
    # 3: Enemy Balloom F1 (squish bounce!)
    sp_en1 = [
        "................",
        "................",
        "...##########...",
        ".##############.",
        "################",
        "###..######..###",
        "###.#.####.#.###",
        "###..######..###",
        "################",
        "####..####..####",
        ".##############.",
        "..############..",
        "....########....",
        "......####......",
        "................",
        "................",
    ]
    # 4: Enemy Minvo/Chaser (Spiky horned hunter!)
    sp_ch0 = [
        "..##........##..",
        "...###....###...",
        "...##########...",
        "..############..",
        ".###..####..###.",
        ".##.##.##.##.##.",
        ".##############.",
        ".###.######.###.",
        "..##.######.##..",
        "..############..",
        "...##..##..##...",
        "...##..##..##...",
        "..###..##..###..",
        "................",
        "................",
        "................",
    ]
    sgt = b"".join(make_16x16_spr(s) for s in [sp_pl0, sp_pl1, sp_en0, sp_en1, sp_ch0])

    # 3 Handcrafted 15x11 Bomberman Stages (165B each):
    # 0=FLOOR, 1=STEEL, 2=BRICK, 10=BRICK+FIRE, 11=BRICK+BOMB, 12=BRICK+DOOR
    def make_bmb_stage(seed_bricks, items):
        g = [[0] * 15 for _ in range(11)]
        for y in range(11):
            for x in range(15):
                if y == 0 or y == 10 or x == 0 or x == 14 or (x % 2 == 0 and y % 2 == 0):
                    g[y][x] = 1
        for (bx, by) in seed_bricks:
            assert g[by][bx] == 0
            g[by][bx] = 2
        for (ix, iy, itype) in items:
            assert g[iy][ix] == 2, f"Item not hidden under brick at {(ix,iy)}"
            g[iy][ix] = itype  # 10=FIRE, 11=BOMB, 12=DOOR
        return bytes(g[y][x] for y in range(11) for x in range(15))

    # Stage 1: Classic Open Corridors (Player safe corner (1,1),(2,1),(1,2) always clear!)
    s1_bricks = [
        (3,1),(5,1),(7,1),(9,1),(11,1),
        (3,2),(7,2),(11,2),
        (1,3),(2,3),(4,3),(6,3),(8,3),(10,3),(12,3),(13,3),
        (5,4),(9,4),(13,4),
        (1,5),(3,5),(5,5),(7,5),(9,5),(11,5),
        (3,6),(7,6),(11,6),
        (2,7),(4,7),(6,7),(8,7),(10,7),(12,7),
        (1,8),(5,8),(9,8),(13,8),
        (3,9),(5,9),(7,9),(9,9),(11,9),
    ]
    s1_items = [(3,1,10), (1,3,11), (11,9,12)]  # FIRE near start, BOMB near start, DOOR far corner!

    # Stage 2: Fortress Grid
    s2_bricks = [
        (3,1),(4,1),(6,1),(8,1),(10,1),(12,1),
        (1,3),(3,3),(5,3),(7,3),(9,3),(11,3),(13,3),
        (3,4),(7,4),(11,4),
        (2,5),(4,5),(6,5),(8,5),(10,5),(12,5),
        (1,6),(5,6),(9,6),(13,6),
        (1,7),(3,7),(5,7),(7,7),(9,7),(11,7),(13,7),
        (3,8),(7,8),(11,8),
        (2,9),(4,9),(6,9),(8,9),(10,9),(12,9),
    ]
    s2_items = [(3,1,10), (3,3,11), (12,9,12)]

    # Stage 3: Diamond Labyrinth
    s3_bricks = [
        (4,1),(5,1),(7,1),(9,1),(10,1),
        (3,2),(5,2),(9,2),(11,2),
        (2,3),(3,3),(5,3),(7,3),(9,3),(11,3),(12,3),
        (1,4),(7,4),(13,4),
        (1,5),(3,5),(4,5),(6,5),(8,5),(10,5),(11,5),(13,5),
        (1,6),(7,6),(13,6),
        (2,7),(3,7),(5,7),(7,7),(9,7),(11,7),(12,7),
        (3,8),(5,8),(9,8),(11,8),
        (4,9),(5,9),(7,9),(9,9),(10,9),
    ]
    s3_items = [(4,1,10), (2,3,11), (7,9,12)]

    stages_bin = make_bmb_stage(s1_bricks, s1_items) + make_bmb_stage(s2_bricks, s2_items) + make_bmb_stage(s3_bricks, s3_items)

    with open(os.path.join(OUT_DIR, "bmb_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bmb_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bmb_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "bmb_stages.bin"), "wb") as f: f.write(stages_bin)
    print(f"Built BOMBERMAN assets (3 stages = {len(stages_bin)}B, 0 color clashes)")


# ============================================================================
# 2) BOULDER DASH ASSETS (24x16 Caves, 16x16px Rich Tiles, Rolling Boulders & Diamonds!)
# ============================================================================
def build_boulderdash_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1)

    # 192..195: EMPTY BLACK VOID ($01)
    put_16x16_tile(pgt, pct, 192, ["." * 16] * 16, {".": 1}, 1, "BLD_EMPTY")

    # 196..199: DIRT (Warm earthy Ochre $0A + Dark Red/Brown $06? Keep calm earthy $0A + $01 stippled soil!)
    t_dirt = [
        "DDDDDDDDDDDDDDDD",
        "DD.DDDDDDD.DDDDD",
        "DDDDD.DDDDDDD.DD",
        "D.DDDDDD.DDDDDDD",
        "DDDD.DDDDDD.DDDD",
        "DDDDDDD.DDDDDD.D",
        "DD.DDDDDDD.DDDDD",
        "DDDDDD.DDDDDD.DD",
        "DDDDDDDDDDDDDDDD",
        "D.DDDD.DDDDD.DDD",
        "DDDDDDDDD.DDDDDD",
        "DDD.DDDDDDD.DDDD",
        "DDDDDD.DDDDDD.DD",
        "DD.DDDDDD.DDDDDD",
        "DDDDD.DDDDDD.DDD",
        "DDDDDDDDDDDDDDDD",
    ]
    put_16x16_tile(pgt, pct, 196, t_dirt, {"D": 10, ".": 1}, 1, "BLD_DIRT")

    # 200..203: TITANIUM BORDER WALL (Steel $0E + White $0F highlight / Black $01 bottom bevel)
    t_titan = [
        "WWWWWWWWWWWWWWWW",
        "WGGGGGGGGGGGGGGW",
        "WGWWWWWWWWWWWWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGWWWWWWWWGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "WGWGGGGGGGGGGWGW",
        "KGGGGGGGGGGGGGGK",
        "KGGKKKKKKKKKKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKGGGGGGGGKGGK",
        "KGGKKKKKKKKKKGGK",
        "KGGGGGGGGGGGGGGK",
        "KGGGGGGGGGGGGGGK",
        "KKKKKKKKKKKKKKKK",
    ]
    put_16x16_tile(pgt, pct, 200, t_titan, {"W": 15, "G": 14, "K": 1}, 14, "BLD_TITAN")

    # 204..207: ROUNDED CAVE BRICK WALL (Dark Red $06 + Soft Gray $0E mortar — rollable!)
    t_wall = [
        "GGGGGGGGGGGGGGGG",
        "GBBBBBBGGGBBBBBG",
        "GBBBBBBGGGBBBBBG",
        "GBBBBBBGGGBBBBBG",
        "GGGGGGGGGGGGGGGG",
        "BBBGGGBBBBBBGGBB",
        "BBBGGGBBBBBBGGBB",
        "BBBGGGBBBBBBGGBB",
        "GGGGGGGGGGGGGGGG",
        "GBBBBBBGGGBBBBBG",
        "GBBBBBBGGGBBBBBG",
        "GBBBBBBGGGBBBBBG",
        "GGGGGGGGGGGGGGGG",
        "BBBGGGBBBBBBGGBB",
        "BBBGGGBBBBBBGGBB",
        "GGGGGGGGGGGGGGGG",
    ]
    put_16x16_tile(pgt, pct, 204, t_wall, {"G": 14, "B": 6}, 6, "BLD_WALL")

    # 208..211: BOULDER (Iconic chunky faceted 16x16 round rock: top White $0F highlight, body Soft Gray $0E, Black $01 outline!)
    t_bldr = [
        ".....WWWWWW.....",
        "...WWWWWWWWWW...",
        "..WWWWWWWWWWWW..",
        ".WWWWWWWWWWWWWW.",
        ".GGGGGGGGGGGGGG.",
        "GGGGGGGGGGGGGGGG",
        "GGGGGG.GGGGGGGGG",
        "GGGGGGGGGGG.GGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGG.GGGGGGGGGGG",
        "GGGGGGGGGG.GGGGG",
        ".GGGGGGGGGGGGGG.",
        ".GGG.GGGGGG.GGG.",
        "..GGGGGGGGGGGG..",
        "...GGGGGGGGGG...",
        ".....GGGGGG.....",
    ]
    put_16x16_tile(pgt, pct, 208, t_bldr, {".": 1, "W": 15, "G": 14}, 1, "BLD_BOULDER")

    # 212..215: DIAMOND FRAME 0 (Sparkling faceted Cyan $07 + White $0F core!)
    t_dia0 = [
        ".......WW.......",
        "......WWWW......",
        ".....WWWWWW.....",
        "....WW.WW.WW....",
        "...CCCCCCCCCC...",
        "..CCCCCCCCCCCC..",
        ".CCC.CCCCCC.CCC.",
        "CCCCCCC..CCCCCCC",
        "CCCCCCC..CCCCCCC",
        ".CCC.CCCCCC.CCC.",
        "..CCCCCCCCCCCC..",
        "...CCCCCCCCCC...",
        "....WW.WW.WW....",
        ".....WWWWWW.....",
        "......WWWW......",
        ".......WW.......",
    ]
    put_16x16_tile(pgt, pct, 212, t_dia0, {".": 1, "W": 15, "C": 7}, 1, "BLD_DIA0")

    # 216..219: DIAMOND FRAME 1 (Twinkling invert shimmer!)
    t_dia1 = [
        ".......CC.......",
        "......CCCC......",
        ".....CCCCCC.....",
        "....CC.CC.CC....",
        "...WWWWWWWWWW...",
        "..WWWWWWWWWWWW..",
        ".WWW.WWWWWW.WWW.",
        "WWWWWWW..WWWWWWW",
        "WWWWWWW..WWWWWWW",
        ".WWW.WWWWWW.WWW.",
        "..WWWWWWWWWWWW..",
        "...WWWWWWWWWW...",
        "....CC.CC.CC....",
        ".....CCCCCC.....",
        "......CCCC......",
        ".......CC.......",
    ]
    put_16x16_tile(pgt, pct, 216, t_dia1, {".": 1, "W": 15, "C": 7}, 1, "BLD_DIA1")

    # 220..223: OPEN EXIT PORTAL (Glowing Emerald $03 + White $0F!)
    t_exit = [
        "EEEEEEEEEEEEEEEE",
        "EWWWWWWWWWWWWWWE",
        "EWEEEEEEEEEEEEWE",
        "EWEWWWWWWWWWWEWE",
        "EWEWEEEEEEEEWEWE",
        "EWEWEWWWWWWEWEWE",
        "EWEWEWEEEEWEWEWE",
        "EWEWEWEEEEWEWEWE",
        "EWEWEWEEEEWEWEWE",
        "EWEWEWEEEEWEWEWE",
        "EWEWEWWWWWWEWEWE",
        "EWEWEEEEEEEEWEWE",
        "EWEWWWWWWWWWWEWE",
        "EWEEEEEEEEEEEEWE",
        "EWWWWWWWWWWWWWWE",
        "EEEEEEEEEEEEEEEE",
    ]
    put_16x16_tile(pgt, pct, 220, t_exit, {"E": 3, "W": 15}, 3, "BLD_EXIT")

    # 224..227: FIREFLY ENEMY (Pulsing Red $08 / Amber $0B fiery beetle inside cave!)
    t_fire0 = [
        "................",
        "..RR........RR..",
        "...RR..RR..RR...",
        "....RRRRRRRR....",
        "...RRRRRRRRRR...",
        "..YY..YYYY..YY..",
        ".YYYY.YYYY.YYYY.",
        ".YYYYYYYYYYYYYY.",
        ".YYYYYYYYYYYYYY.",
        ".YYYY.YYYY.YYYY.",
        "..YY..YYYY..YY..",
        "...RRRRRRRRRR...",
        "....RRRRRRRR....",
        "...RR..RR..RR...",
        "..RR........RR..",
        "................",
    ]
    put_16x16_tile(pgt, pct, 224, t_fire0, {".": 1, "R": 8, "Y": 11}, 1, "BLD_FIREFLY")

    # Sprites (16x16 mode $E2):
    # 0: Rockford Hero Frame 0 (Crisp White $0F miner helmet + body + boots!)
    sp_rf0 = [
        "....########....",
        "...##########...",
        "..############..",
        "...##..##..##...",
        "...##########...",
        "....########....",
        "..############..",
        ".##.########.##.",
        ".##.########.##.",
        "....########....",
        "....########....",
        "....###..###....",
        "...###....###...",
        "..####....####..",
        "................",
        "................",
    ]
    # 1: Rockford Hero Frame 1 (digging/walking stride)
    sp_rf1 = sp_rf0[:6] + [
        ".##############.",
        "###.########.###",
        "....########....",
        "....########....",
        "...##########...",
        "...###....###...",
        "..###......###..",
        "..###......###..",
        "................",
        "................",
    ]
    # 2: Explosion flash sprite (for crush / death)
    sp_ex = [
        "..#....##....#..",
        "...#...##...#...",
        "....#..##..#....",
        ".#...######...#.",
        "..############..",
        "...##########...",
        "################",
        "################",
        "...##########...",
        "..############..",
        ".#...######...#.",
        "....#..##..#....",
        "...#...##...#...",
        "..#....##....#..",
        "................",
        "................",
    ]
    sgt = b"".join(make_16x16_spr(s) for s in [sp_rf0, sp_rf1, sp_ex])

    # 3 Handcrafted 24x16 Boulder Dash Caves (384B + 4B header: start_x, start_y, quota, time):
    # Legend: 'T'=Titanium(2), 'W'=Wall(3), '.'=Dirt(1), ' '=Empty(0), 'O'=Boulder(4), 'D'=Diamond(6), 'E'=Exit(8), 'F'=Firefly(10), 'P'=Player(0)
    CAVE1 = [
        "TTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P..O...D..O..O...D...T",
        "T....O......O..D...O...T",
        "T..D...O..O....O.......T",
        "T..WWWWWW...D....O..D..T",
        "T..O....O..O..O..O.....T",
        "T..D..D....D..O....D...T",
        "T......WWWWWWWW...O....T",
        "T..O..O.......D...O..D.T",
        "T..D..O..O..O.....D....T",
        "T.....O..D..O..WWWWWW..T",
        "T..D........O......O...T",
        "T....O..D......D...O..ET",
        "T..O....O..D.......D...T",
        "T......................T",
        "TTTTTTTTTTTTTTTTTTTTTTTT",
    ]
    # Cave 2: Firefly Diamond Chamber (drop boulder onto Firefly -> 3x3 = 9 Diamonds!)
    CAVE2 = [
        "TTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P..O..O..D...O..O....T",
        "T....D..O......O..D....T",
        "T..O....D..O......O..D.T",
        "T..WWWWW...O..O........T",
        "T..........O..O..WWWW..T",
        "T..D..O..       ..O..D.T",
        "T..O..O..   F   ..O....T",
        "T..O..D..       ..D..O.T",
        "T..WWWW..       ..O..O.T",
        "T.....O....D......D....T",
        "T..D..O..O..O..WWWWW...T",
        "T.....D..O..D.......D.ET",
        "T..O.....O......O......T",
        "T..D............D......T",
        "TTTTTTTTTTTTTTTTTTTTTTTT",
    ]
    # Cave 3: Rolling Avalanche Vault
    CAVE3 = [
        "TTTTTTTTTTTTTTTTTTTTTTTT",
        "T.P.O.O.O.D.O.O.O.D.O..T",
        "T...O.D.O...O.D.O...O..T",
        "T...D.O.D...D.O.D...D..T",
        "T..WWWWWW...WWWWWW.....T",
        "T..O....D...O....D..O..T",
        "T..O.D..O...O.D..O..O..T",
        "T..D.O..O...D.O..O..D..T",
        "T....WWWWWWWWWWWW......T",
        "T..O..     ..D..O..D...T",
        "T..D..  F  ..O..O..O...T",
        "T..O..     ..D..D..O...T",
        "T..WWWWWW.....WWWWWW..ET",
        "T..D....O..D..O.....D..T",
        "T..........O...........T",
        "TTTTTTTTTTTTTTTTTTTTTTTT",
    ]

    cmap = {" ": 0, ".": 1, "T": 2, "W": 3, "O": 4, "D": 6, "E": 8, "F": 10, "P": 0}
    caves_bin = bytearray()
    for ci, (cave, quota, tlim) in enumerate([(CAVE1, 8, 150), (CAVE2, 10, 150), (CAVE3, 12, 180)]):
        assert len(cave) == 16 and all(len(r) == 24 for r in cave), f"Cave {ci} bad dims"
        px = py = 1
        dcount = 0
        cells = bytearray()
        for y in range(16):
            for x in range(24):
                ch = cave[y][x]
                if ch == "P":
                    px, py = x, y
                if ch == "D":
                    dcount += 1
                cells.append(cmap[ch])
        assert dcount >= quota, f"Cave {ci} has only {dcount} diamonds < quota {quota}"
        caves_bin.extend(bytes([px, py, quota, tlim]))
        caves_bin.extend(cells)

    with open(os.path.join(OUT_DIR, "bld_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "bld_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "bld_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "bld_caves.bin"), "wb") as f: f.write(caves_bin)
    print(f"Built BOULDER DASH assets (3 caves = {len(caves_bin)}B, 0 color clashes)")


# ============================================================================
# 3) PINBALL ASSETS (Vertical 22x24 Playfield + Right HUD + Bumpers + Flippers!)
# ============================================================================
def build_pinball_assets():
    pgt = bytearray(2048)
    pct = bytearray(2048)
    put_tile(pgt, pct, 0, ["........"] * 8, {".": 1}, 1)
    stamp_dual_ascii(pgt, pct, fg_hi=15, fg_lo=14, bg=1)

    # Architectural Chrome/Blue Pinball Table Tiles (1..31, 96..127, 192..255)
    # 1: Clean Solid Architectural Steel Wall (Calm Soft Gray $0E — zero busy striping!)
    put_tile(pgt, pct, 1, ["GGGGGGGG"] * 8, {"G": 14}, 14)
    # 2: Vertical Steel Rail (Soft Gray $0E on Black $01 — 0 color clash)
    put_tile(pgt, pct, 2, ["..GGGG.."] * 8, {".": 1, "G": 14}, 1)
    # 3: Top-Left 45-deg Curved Arch Wall (reflects ball down-right!)
    put_tile(pgt, pct, 3, ["GGGGGGGG","GGGGGGG.","GGGGGG..","GGGGG...","GGGG....","GGG.....","GG......","G......."], {".": 1, "G": 14}, 1)
    # 4: Top-Right 45-deg Curved Arch Wall (reflects ball down-left!)
    put_tile(pgt, pct, 4, ["GGGGGGGG",".GGGGGGG","..GGGGGG","...GGGGG","....GGGG",".....GGG","......GG",".......G"], {".": 1, "G": 14}, 1)
    # 5: Bottom-Left Funnel Slope '\' (guides ball right onto Left Flipper!)
    put_tile(pgt, pct, 5, ["G.......","GG......","GGG.....","GGGG....","GGGGG...","GGGGGG..","GGGGGGG.","GGGGGGGG"], {".": 1, "G": 14}, 1)
    # 6: Bottom-Right Funnel Slope '/' (guides ball left onto Right Flipper!)
    put_tile(pgt, pct, 6, [".......G","......GG",".....GGG","....GGGG","...GGGGG","..GGGGGG",".GGGGGGG","GGGGGGGG"], {".": 1, "G": 14}, 1)
    # 7: Thin Shooter Lane Divider (vertical bar on right side of tile)
    put_tile(pgt, pct, 7, ["....GGGG"] * 8, {".": 1, "G": 14}, 1)
    # 8: One-Way Top Shooter Gate (Amber dashed flap)
    put_tile(pgt, pct, 8, ["...YY...","...YY...","........","...YY...","...YY...","........","...YY...","...YY..."], {".": 1, "Y": 11}, 1)

    # 9: Rollover Lane Unlit (Dark Cyan dot) & 10: Rollover Lane Lit (Bright Amber Star!)
    put_tile(pgt, pct, 9,  ["........","...CC...","..C..C..","..C..C..","..C..C..","..C..C..","...CC...","........"], {".": 1, "C": 7}, 1)
    put_tile(pgt, pct, 10, ["...YY...","..YYYY..",".YYYYYY.","YYYYYYYY","YYYYYYYY",".YYYYYY.","..YYYY..","...YY..."], {".": 1, "Y": 11}, 1)

    # 11: Drop Target UP (Emerald glowing block) & 12: Drop Target DOWN (Recessed dark slot)
    put_tile(pgt, pct, 11, ["..EEEE..","..EEEE..","..EEEE..","..EEEE..","..EEEE..","..EEEE..","..EEEE..","..EEEE.."], {".": 1, "E": 3}, 1)
    put_tile(pgt, pct, 12, ["...GG...","...GG...","...GG...","...GG...","...GG...","...GG...","...GG...","...GG..."], {".": 1, "G": 14}, 1)

    # 13: Slingshot Left Triangle (Cyan neon rail) & 14: Slingshot Right Triangle
    put_tile(pgt, pct, 13, ["CC......","CCC.....","CCCC....","CCCCC...","CCCCCC..","CCCCCCC.","CCCCCCCC","CCCCCCCC"], {".": 1, "C": 7}, 1)
    put_tile(pgt, pct, 14, ["......CC",".....CCC","....CCCC","...CCCCC","..CCCCCC",".CCCCCCC","CCCCCCCC","CCCCCCCC"], {".": 1, "C": 7}, 1)

    # 15: Plunger Spring Coil (Amber/Gray)
    put_tile(pgt, pct, 15, ["..YYYY..","..YYYY..",".G....G.","..GGGG..",".G....G.","..GGGG..",".G....G.","..GGGG.."], {".": 1, "Y": 11, "G": 14}, 1)
    # 16: Power Gauge Filled Block (Amber) & 17: Empty Gauge Slot
    put_tile(pgt, pct, 16, [".YYYYYY.",".YYYYYY.",".YYYYYY.",".YYYYYY.",".YYYYYY.",".YYYYYY.","........","........"], {".": 1, "Y": 11}, 1)
    put_tile(pgt, pct, 17, [".GGGGGG.",".G....G.",".G....G.",".G....G.",".G....G.",".GGGGGG.","........","........"], {".": 1, "G": 14}, 1)
    # 18: Lane Divider Post (White glowing pin)
    put_tile(pgt, pct, 18, ["...WW...","..WWWW..","..WWWW..","..WWWW..","..WWWW..","..WWWW..","...WW...","........"], {".": 1, "W": 15}, 1)

    # 16x16 Pop Bumpers (4 tiles each, in 192..207):
    #   192..195: Red Bumper ($08/$0F), 196..199: Amber Bumper ($0B/$0F), 200..203: Cyan Bumper ($07/$0F), 204..207: Lit White Flash!
    def make_bumper(col):
        return [
            "....CCCCCCCC....",
            "..CCCCCCCCCCCC..",
            ".CCCCCCCCCCCCCC.",
            ".CCCCWWWWWWCCCC.",
            "CCCCWWWWWWWWCCCC",
            "CCCWWCCCCCCWWCCC",
            "CCCWCCCCCCCCWCCC",
            "CCCWCCCCCCCCWCCC",
            "CCCWCCCCCCCCWCCC",
            "CCCWCCCCCCCCWCCC",
            "CCCWWCCCCCCWWCCC",
            "CCCCWWWWWWWWCCCC",
            ".CCCCWWWWWWCCCC.",
            ".CCCCCCCCCCCCCC.",
            "..CCCCCCCCCCCC..",
            "....CCCCCCCC....",
        ]
    # Note: scanlines 3..4 have '.', C, W -> 3 colors! Replace '.' with C on scanlines 3..12? No, make circle solid C on 0..2 and 13..15, and on 3..12 outer px 0 is K only on rows 3 and 12 -> make row 3/12 pure C ring, inner W only on rows 4..11 where col 0 is C!
    bmp_grid = [
        "....CCCCCCCC....",
        "..CCCCCCCCCCCC..",
        ".CCCCCCCCCCCCCC.",
        ".CCCCCCCCCCCCCC.",
        "CCCCWWWWWWWWCCCC",
        "CCCWWCCCCCCWWCCC",
        "CCCWCCCCCCCCWCCC",
        "CCCWCCCCCCCCWCCC",
        "CCCWCCCCCCCCWCCC",
        "CCCWCCCCCCCCWCCC",
        "CCCWWCCCCCCWWCCC",
        "CCCCWWWWWWWWCCCC",
        ".CCCCCCCCCCCCCC.",
        ".CCCCCCCCCCCCCC.",
        "..CCCCCCCCCCCC..",
        "....CCCCCCCC....",
    ]
    put_16x16_tile(pgt, pct, 192, bmp_grid, {".": 1, "C": 8,  "W": 15}, 1, "PIN_BMP_R")
    put_16x16_tile(pgt, pct, 196, bmp_grid, {".": 1, "C": 11, "W": 15}, 1, "PIN_BMP_Y")
    put_16x16_tile(pgt, pct, 200, bmp_grid, {".": 1, "C": 7,  "W": 15}, 1, "PIN_BMP_C")
    put_16x16_tile(pgt, pct, 204, bmp_grid, {".": 1, "C": 15, "W": 11}, 1, "PIN_BMP_LIT")

    # Dual Flippers rendered crisply via BG tiles (each flipper spans 4 cols x 2 rows = 32x16px!):
    # Left Flipper at cols 5..8, rows 20..21 (X=40..71, Y=160..175):
    #   DOWN (tiles 208..215): slopes from (4,4) to (29,13)
    #   UP   (tiles 216..223): slopes from (4,12) to (29,2)
    # Right Flipper at cols 11..14, rows 20..21 (X=88..119, Y=160..175):
    #   DOWN (tiles 224..231): mirror of Left DOWN!
    #   UP   (tiles 232..239): mirror of Left UP!
    def draw_flipper_32x16(y0, y1, mirror=False):
        g = [["."] * 32 for _ in range(16)]
        for x in range(3, 30):
            t = (x - 3) / 26.0
            yc = y0 + (y1 - y0) * t
            rad = 2.6 - 1.1 * t
            for y in range(16):
                if abs(y - yc) <= rad:
                    g[y][x] = "W"
        # Pivot bolt highlight
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if 0 <= int(y0) + dy < 16:
                    g[int(y0) + dy][4 + dx] = "Y"
        if mirror:
            g = [row[::-1] for row in g]
        # Ensure <=2 colors per 8px scanline: pivot tile col 0..7 uses '.' + 'W' (or Y on pivot lines -> keep pure W + . for razor crisp monochrome blade, or Y blade!)
        for y in range(16):
            for x in range(32):
                if g[y][x] == "Y":
                    g[y][x] = "W"
        return ["".join(r) for r in g]

    def put_32x16_flip(base_tid, grid, col, label):
        for ty in range(2):
            for tx in range(4):
                sub = [grid[ty * 8 + ly][tx * 8:(tx + 1) * 8] for ly in range(8)]
                verify_8x8(sub, {".": 1, "W": col}, f"{label}_{ty}_{tx}")
                put_tile(pgt, pct, base_tid + ty * 4 + tx, sub, {".": 1, "W": col}, 1)

    put_32x16_flip(208, draw_flipper_32x16(5.0, 13.0, False), 11, "FLIP_LDN")   # Amber resting
    put_32x16_flip(216, draw_flipper_32x16(10.0, 2.0, False), 15, "FLIP_LUP")   # Bright White active!
    put_32x16_flip(224, draw_flipper_32x16(5.0, 13.0, True),  11, "FLIP_RDN")
    put_32x16_flip(232, draw_flipper_32x16(10.0, 2.0, True),  15, "FLIP_RUP")

    # Sprite (16x16 mode $E2):
    # 0: Silvery-White 6x6 Pinball Sphere (at top-left 0..5, 0..5 for crisp exact coordinate match!)
    sp_ball = [
        ".####...........",
        "######..........",
        "######..........",
        "######..........",
        "######..........",
        ".####...........",
    ] + ["................"] * 10
    sgt = make_16x16_spr(sp_ball)

    # 22x24 Pinball Static Table Layout (tile IDs, 528B) + 22x24 Collision Map (528B):
    # Collision codes:
    #   0=EMPTY, 1=SOLID_WALL, 2=SLOPE_TL('/' reflects down-right), 3=SLOPE_TR('\' reflects down-left),
    #   4=SLOPE_BL('\' funnels down-right), 5=SLOPE_BR('/' funnels down-left),
    #   6=ONEWAY_GATE (passable moving left, solid moving right)
    T = [[0] * 22 for _ in range(24)]
    C = [[0] * 22 for _ in range(24)]

    # Outer frame: top row 0, left col 0, right col 21
    for x in range(22):
        T[0][x] = 1; C[0][x] = 1
    for y in range(24):
        T[y][0] = 1; C[y][0] = 1
        T[y][21] = 1; C[y][21] = 1

    # Top curved arch corners (smooth launch from shooter lane col 20!)
    # Top-left arch: (1,1), (2,1), (1,2)
    T[1][1] = 1; C[1][1] = 1
    T[1][2] = 3; C[1][2] = 2
    T[2][1] = 3; C[2][1] = 2
    # Top-right arch: (20,1) 45-deg deflector sweeps shooter-lane ball cleanly LEFT into wide 16px exit!
    T[1][20] = 4; C[1][20] = 3

    # Shooter lane divider wall (col 19, rows 4..23) + wide 16px one-way gate at (19, 2..3)!
    T[2][19] = 8; C[2][19] = 6
    T[3][19] = 8; C[3][19] = 6
    for y in range(4, 24):
        T[y][19] = 7; C[y][19] = 1
    # Plunger spring at bottom of shooter lane (col 20, row 22) & floor at row 23
    T[22][20] = 15; C[22][20] = 1
    T[23][20] = 1;  C[23][20] = 1

    # Top 3 Rollover Lane Divider Posts (cols 4, 7, 10, 13 on row 2 only -> wide open bumper approach!)
    for px in (4, 7, 10, 13):
        T[2][px] = 18; C[2][px] = 1

    # Slingshot triangles above flippers: Left (cols 3..4, rows 16..17), Right (cols 15..16, rows 16..17)
    T[16][3] = 13; C[16][3] = 4
    T[17][3] = 1;  C[17][3] = 1
    T[17][4] = 13; C[17][4] = 4

    T[16][16] = 14; C[16][16] = 5
    T[17][16] = 1;  C[17][16] = 1
    T[17][15] = 14; C[17][15] = 5

    # Lower funnel guide rails guiding ball cleanly onto Left Flipper (cols 5..8) & Right Flipper (cols 11..14)!
    # Left gutter diagonal: (1,18)..(4,21)
    for k in range(4):
        T[18 + k][1 + k] = 5; C[18 + k][1 + k] = 4
        for fill_y in range(19 + k, 24):
            T[fill_y][1 + k] = 1; C[fill_y][1 + k] = 1
    # Right gutter diagonal: (18,18)..(15,21)
    for k in range(4):
        T[18 + k][18 - k] = 6; C[18 + k][18 - k] = 5
        for fill_y in range(19 + k, 24):
            T[fill_y][18 - k] = 1; C[fill_y][18 - k] = 1

    table_bin = bytes(T[y][x] for y in range(24) for x in range(22)) + bytes(C[y][x] for y in range(24) for x in range(22))

    with open(os.path.join(OUT_DIR, "pin_pgt.bin"), "wb") as f: f.write(pgt)
    with open(os.path.join(OUT_DIR, "pin_pct.bin"), "wb") as f: f.write(pct)
    with open(os.path.join(OUT_DIR, "pin_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "pin_table.bin"), "wb") as f: f.write(table_bin)
    print(f"Built PINBALL assets (table+col = {len(table_bin)}B, 0 color clashes)")


def main():
    build_bomberman_assets()
    build_boulderdash_assets()
    build_pinball_assets()
    print("Built ALL Wave 1 assets in build/wave1_assets/ — 0 TMS9918A color clashes!")


if __name__ == "__main__":
    main()
