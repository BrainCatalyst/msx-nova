#!/usr/bin/env python3
"""
PJ06 WAVE 3 #2 — TINY PIXEL TROOPERS: LEMMINGS PoC (build/wave3_assets/)
Generates strictly zero-clash TMS9918A SCREEN 2 assets for:
  pj06_lemmings.rom — 20 Simultaneous BG-Synthesized Tiny 4x6px Lemmings + 1px Destructible Terrain!
    - Bank 0 & Bank 1 (rows 0..15, 256x128px): 1-to-1 Pixel Framebuffer with
      RAM-backed TER_BMP (4KB) + SCR_BMP (4KB) dual-buffer compositing (ZERO 4-sprite limit!)
    - Bank 2 (rows 16..23, 256x64px): Classic Lemmings Command Dashboard with
      5 Job Cards (DIG / BSH / BLK / BLD / BOM), Crisp 6x7 Non-Touching Font & Live Inspector!
    - 16x16 Hardware Sprites: Precision Crosshair Cursor (Sprite 0) + Exit Portal Flame (Sprite 1)!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "wave3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from gen_col_gun_assets import put_tile
from gen_arcade4_assets import verify_8x8, make_16x16_spr
from gen_tactics_assets import stamp_crisp_font


def put_chk(pgt, pct, tid, rows, cmap, bg_col, label):
    verify_8x8(rows, cmap, label)
    put_tile(pgt, pct, tid, rows, cmap, bg_col)


def build_lemmings_assets():
    # ========================================================================
    # BANK 2 COMMAND DASHBOARD TILESET (rows 16..23, 256x64px)
    #   0: VOID BLACK
    #   1: Top Steel Separator Bevel
    #   2..5: Job Card Box Frame (Normal Deep Cobalt $04)
    #   6..9: Job Card Box Frame (SELECTED Electric Cyan $07!)
    #   10..14: 5 Iconic 8x8 Job Pictograms (DIG, BSH, BLK, BLD, BOM)
    #   15: Tiny Lemming Icon (Green hair + Cyan tunic!)
    #   16: Vertical Panel Divider
    #   32..95: Crisp White ASCII ($0F)
    #   128..191: Crisp Soft Gray ASCII ($0E)
    # ========================================================================
    pgt2 = bytearray(2048)
    pct2 = bytearray(2048)

    put_chk(pgt2, pct2, 0, ["........"] * 8, {".": 1}, 1, "LM_VOID")
    stamp_crisp_font(pgt2, pct2, base_offset=0, fg_col=15, bg_col=1)
    stamp_crisp_font(pgt2, pct2, base_offset=96, fg_col=14, bg_col=1)

    # 1: Dashboard Top Metallic Bevel
    put_chk(pgt2, pct2, 1, [
        "........",
        "WWWWWWWW",
        "GGGGGGGG",
        "BBBBBBBB",
        "........",
        "........",
        "........",
        "........",
    ], {".": 1, "W": 15, "G": 14, "B": 4}, 1, "LM_BAR_H")

    # 2..5: Unselected Card Horizontal Top/Bottom/Left/Right (Deep Cobalt $04)
    put_chk(pgt2, pct2, 2, ["........","........","........","########","........","........","........","........"], {".": 1, "#": 4}, 1, "LM_UN_H")
    put_chk(pgt2, pct2, 3, ["...#...."] * 8, {".": 1, "#": 4}, 1, "LM_UN_V")
    put_chk(pgt2, pct2, 4, ["........","........","........","...#####","...#....","...#....","...#....","...#...."], {".": 1, "#": 4}, 1, "LM_UN_TL")
    put_chk(pgt2, pct2, 5, ["........","........","........","####....","...#....","...#....","...#....","...#...."], {".": 1, "#": 4}, 1, "LM_UN_TR")

    # 6..9: SELECTED Job Card Highlight Bar (Bright Electric Cyan $07!)
    put_chk(pgt2, pct2, 6, ["........","........","########","########","........","........","........","........"], {".": 1, "#": 7}, 1, "LM_SEL_TOP")
    put_chk(pgt2, pct2, 7, ["........","........","........","........","########","########","........","........"], {".": 1, "#": 7}, 1, "LM_SEL_BOT")
    put_chk(pgt2, pct2, 8, ["........","..#.....","..##....","..###...","..##....","..#.....","........","........"], {".": 1, "#": 7}, 1, "LM_SEL_ARW")
    put_chk(pgt2, pct2, 9, ["........",".....#..","....##..","...###..","....##..",".....#..","........","........"], {".": 1, "#": 7}, 1, "LM_SEL_ARWL")

    # 10: DIG Icon (Pickaxe pointing down in Warm Amber $0B + Gray head $0E!)
    put_chk(pgt2, pct2, 10, [
        "........",
        "...##...",
        "...##...",
        "...##...",
        ".GGGGGG.",
        "G..GG..G",
        "...GG...",
        "........",
    ], {".": 1, "#": 11, "G": 14}, 1, "LM_ICO_DIG")

    # 11: BSH Icon (Horizontal Basher Tunnel Drill in Cyan $07 + Bright White $0F nose, strictly <=2 cols/row!)
    put_chk(pgt2, pct2, 11, [
        "........",
        "....CC..",
        "..CCCCC.",
        "WWWWWWWW",
        "WWWWWWWW",
        "..CCCCC.",
        "....CC..",
        "........",
    ], {".": 1, "C": 7, "W": 15}, 1, "LM_ICO_BSH")

    # 12: BLK Icon (Blocker Stop-Stance in Crimson $08 + Green hair $03!)
    put_chk(pgt2, pct2, 12, [
        "..GGGG..",
        "..GGGG..",
        "RRRRRRRR",
        "R.RRRR.R",
        "..RRRR..",
        "..R..R..",
        ".WW..WW.",
        "........",
    ], {".": 1, "G": 3, "R": 8, "W": 15}, 1, "LM_ICO_BLK")

    # 13: BLD Icon (Diagonal Golden Bridge Stairs in Warm Amber $0B!)
    put_chk(pgt2, pct2, 13, [
        "........",
        ".....###",
        "....###.",
        "...###..",
        "..###...",
        ".###....",
        "###.....",
        "........",
    ], {".": 1, "#": 11}, 1, "LM_ICO_BLD")

    # 14: BOM Icon (Sparking Bomber Orb in Crimson $08 + Yellow spark $0B!)
    put_chk(pgt2, pct2, 14, [
        "....Y.Y.",
        ".....Y..",
        "..RRRR..",
        ".RRRRRR.",
        ".RRRRRR.",
        ".RRRRRR.",
        "..RRRR..",
        "........",
    ], {".": 1, "Y": 11, "R": 8}, 1, "LM_ICO_BOM")

    # 15: Tiny Lemming Mini-Icon for HUD Counter (Green Hair + Cyan Tunic + White Boots!)
    put_chk(pgt2, pct2, 15, [
        "..GGGG..",
        "..GGGG..",
        "..CCCC..",
        ".CCCCCC.",
        "..CCCC..",
        "..C..C..",
        "..W..W..",
        "........",
    ], {".": 1, "G": 3, "C": 7, "W": 15}, 1, "LM_ICO_LEM")

    # 16: Vertical Thin Divider
    put_chk(pgt2, pct2, 16, ["...#...."] * 8, {".": 1, "#": 4}, 1, "LM_DIV_V")

    # ========================================================================
    # 16x16 HARDWARE SPRITES (Only 2 active on playfield -> max_spr/line <= 2!)
    #   pat 0 (*4=0): Precision Crosshair Cursor (Normal Cyan / Hover White!)
    #   pat 1 (*4=4): Cursor Locked-On Target Box (when hovering over a Lemming!)
    #   pat 2 (*4=8): Animated Exit Portal Beacon Flame Frame 0
    #   pat 3 (*4=12): Animated Exit Portal Beacon Flame Frame 1
    # ========================================================================
    sp_cur0 = [
        "......#.........",
        "......#.........",
        "......#.........",
        "................",
        "................",
        "................",
        "###.......###...",
        "................",
        "................",
        "................",
        "......#.........",
        "......#.........",
        "......#.........",
        "................",
        "................",
        "................",
    ]
    sp_cur1 = [
        "..###...###.....",
        "..#.......#.....",
        "..#.......#.....",
        "................",
        "................",
        "................",
        "..#.......#.....",
        "................",
        "................",
        "................",
        "..#.......#.....",
        "..#.......#.....",
        "..###...###.....",
        "................",
        "................",
        "................",
    ]
    sp_exit0 = [
        ".....#....#.....",
        "....###..###....",
        ".....##..##.....",
        "....########....",
        "...##########...",
        "..###......###..",
        "..##........##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##........##..",
        ".####......####.",
        "................",
        "................",
    ]
    sp_exit1 = [
        "....#......#....",
        "....###..###....",
        "....##....##....",
        "....########....",
        "...##########...",
        "..###......###..",
        "..##........##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##..####..##..",
        "..##........##..",
        ".####......####.",
        "................",
        "................",
    ]
    sgt = b"".join(make_16x16_spr(s) for s in [sp_cur0, sp_cur1, sp_exit0, sp_exit1])

    # ========================================================================
    # TINY 4x6px BG SOFTWARE-SPRITE LEMMING ANIMATION FRAMES (stored in high nibble $F0!)
    # Each frame is 6 bytes (rows 0..5 top-to-bottom; row 0-1=Green Hair, row 2-4=Tunic, row 5=Boots!)
    #   0: WALK_R0   1: WALK_R1
    #   2: WALK_L0   3: WALK_L1
    #   4: FALL      5: DIG_0      6: DIG_1
    #   7: BASH_R    8: BASH_L     9: BLOCKER
    #  10: BUILD_R  11: BUILD_L   12: BOMBER
    # ========================================================================
    def pack4x6(rows):
        out = bytearray()
        assert len(rows) == 6
        for r in rows:
            assert len(r) == 4
            v = 0
            for i, ch in enumerate(r):
                if ch != ".":
                    v |= (0x80 >> i)
            out.append(v)
        return bytes(out)

    lem_frames = [
        # 0: WALK_R0 (stride open)
        pack4x6([".##.", ".##.", ".##.", ".###", ".##.", "#..#"]),
        # 1: WALK_R1 (stride closed)
        pack4x6([".##.", ".##.", ".##.", ".##.", ".##.", ".##."]),
        # 2: WALK_L0 (stride open)
        pack4x6([".##.", ".##.", ".##.", "###.", ".##.", "#..#"]),
        # 3: WALK_L1 (stride closed)
        pack4x6([".##.", ".##.", ".##.", ".##.", ".##.", ".##."]),
        # 4: FALL (arms up!)
        pack4x6(["#..#", ".##.", "####", ".##.", ".##.", "#..#"]),
        # 5: DIG_0 (pick raised)
        pack4x6([".##.", "#.##", "####", ".##.", ".##.", "#..#"]),
        # 6: DIG_1 (pick strike down)
        pack4x6([".##.", ".##.", ".##.", "####", "####", ".##."]),
        # 7: BASH_R (swinging forward right!)
        pack4x6([".##.", ".##.", ".###", "####", ".##.", "#..#"]),
        # 8: BASH_L (swinging forward left!)
        pack4x6([".##.", ".##.", "###.", "####", ".##.", "#..#"]),
        # 9: BLOCKER (wide stop stance!)
        pack4x6([".##.", ".##.", "####", "####", ".##.", "#..#"]),
        # 10: BUILD_R (carrying plank forward right!)
        pack4x6([".##.", ".##.", ".###", ".###", ".##.", ".#.#"]),
        # 11: BUILD_L (carrying plank forward left!)
        pack4x6([".##.", ".##.", "###.", "###.", ".##.", "#.#."]),
        # 12: BOMBER (flashing arms out!)
        pack4x6(["#.##", "####", "####", "####", ".##.", "#..#"]),
    ]
    lem_bin = b"".join(lem_frames)

    with open(os.path.join(OUT_DIR, "lm_pgt2.bin"), "wb") as f: f.write(pgt2)
    with open(os.path.join(OUT_DIR, "lm_pct2.bin"), "wb") as f: f.write(pct2)
    with open(os.path.join(OUT_DIR, "lm_sgt.bin"), "wb") as f: f.write(sgt)
    with open(os.path.join(OUT_DIR, "lm_spr4x6.bin"), "wb") as f: f.write(lem_bin)
    print(f"Built TINY PIXEL TROOPERS assets (Bank2=4KB, SGT={len(sgt)}B, 4x6 Lemmings={len(lem_bin)}B, 0 clashes!)")


if __name__ == "__main__":
    build_lemmings_assets()
