#!/usr/bin/env python3
"""
Export 8x8 Dual-Mode (Monotone 1-Bit + Color TMS9918A 16-Color) RPG Starter Pack
Output directory: poc_rpg_08x08/
  - mono/   : Individual 8x8 (and 16x16 boss) native 1-bit transparent PNGs (0=Trans, 15=White)
              + font/08x_font_ibm_cp437.png
  - color/  : Individual 8x8 (and 16x16 boss) TMS9918A 16-color transparent PNGs (MSX2 4bpp ready)
  - color_msx1_bg/ : MSX1 SCREEN 2 8px-2-color compliant BG/OBJ tiles
  - preview_mono_08x08.png, preview_color_08x08.png, preview_boss_16x16.png
  - README_INDEX.txt
"""

import os
import shutil
import sys
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import TMS9918A_PALETTE, enforce_msx1_bg, quantize_rgba_to_indices
from png_codec import read_png_indexed, read_png_rgba, write_png_indexed16, write_png_rgba
from stage_a_ingest import crop_grid_rgba


def slice_and_save(
    src_path: str,
    dst_path: str,
    col: Optional[int],
    row: Optional[int],
    cols: int = 1,
    rows: int = 1,
    tw: int = 8,
    th: int = 8,
    mode: str = "msx2",
    colorkey: Optional[Tuple[int, int, int]] = None,
    enforce_bg: bool = False,
    mono_method: str = "auto",
) -> Tuple[int, int, List[int]]:
    _, _, px = read_png_rgba(src_path)
    if col is not None and row is not None:
        px = crop_grid_rgba(px, col, row, cols, rows, tw, th, margin=0, spacing=0)
    indices = quantize_rgba_to_indices(
        px,
        mode=mode,
        fg_color=15,
        colorkey=colorkey,
        mono_method=mono_method,
    )
    if mode == "msx1" and enforce_bg:
        indices, _ = enforce_msx1_bg(indices)
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    write_png_indexed16(dst_path, indices, TMS9918A_PALETTE, transparent_index=0)
    used = sorted({c for r in indices for c in r if c != 0})
    return len(indices[0]), len(indices), used


def build_contact_sheet(
    png_paths: List[str], out_path: str, tile_w: int, tile_h: int, scale: int = 8, cols: int = 10
) -> None:
    if not png_paths:
        return
    rows = (len(png_paths) + cols - 1) // cols
    pad = 6
    cw = tile_w * scale
    ch = tile_h * scale
    W = pad + cols * (cw + pad)
    H = pad + rows * (ch + pad)
    bg_outer = (22, 24, 34, 255)
    bg_a = (8, 8, 16, 255)
    bg_b = (15, 16, 26, 255)
    canvas = [[bg_outer for _ in range(W)] for _ in range(H)]

    for idx, p in enumerate(png_paths):
        r = idx // cols
        c = idx % cols
        ox = pad + c * (cw + pad)
        oy = pad + r * (ch + pad)
        w, h, ind, _ = read_png_indexed(p)
        for y in range(min(h, tile_h)):
            for x in range(min(w, tile_w)):
                ci = ind[y][x]
                rgba = (bg_a if ((x + y) % 2 == 0) else bg_b) if ci == 0 else (*TMS9918A_PALETTE[ci], 255)
                for sy in range(scale):
                    row_px = canvas[oy + y * scale + sy]
                    bx = ox + x * scale
                    for sx in range(scale):
                        row_px[bx + sx] = rgba

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    write_png_rgba(out_path, canvas)


def main() -> None:
    root = os.getcwd()
    out_root = os.path.join(root, "poc_rpg_08x08")
    if os.path.exists(out_root):
        shutil.rmtree(out_root)
    os.makedirs(out_root, exist_ok=True)

    bitrogue = os.path.join(root, "poc_monotone_pack/08x_toosday_bitrogue.png")
    bitsy_anim = os.path.join(root, "poc_monotone_pack/08x_enui_bitsy_animated.png")
    cp437 = os.path.join(root, "poc_monotone_pack/08x_font_ibm_cp437.png")

    pico_fantasy = os.path.join(root, "oldversion/v0_16_260522/set_for_PICO8/fantasy.png")
    pico_player = os.path.join(root, "oldversion/v240803/player_ani.png")
    pico_wall = os.path.join(root, "oldversion/v240803/wall.png")
    ch_wall = os.path.join(root, "Chamber8x8/Tileset_Wall_Stone_8x8.png")
    ch_floor = os.path.join(root, "Chamber8x8/Tileset_Floor_GreyPaving_8x8.png")

    # ==========================================================
    # 1. MONOTONE (1-BIT) 8x8 RPG SET
    # ==========================================================
    # (rel_out, src, col, row, cols, rows, colorkey)
    mono_jobs = [
        # chr (Hero & Mage)
        ("chr/chr_knight_walk_d_01.png", bitrogue, 7, 5, 1, 1, None),
        ("chr/chr_knight_walk_d_02.png", bitrogue, 7, 13, 1, 1, None),
        ("chr/chr_mage_walk_d_01.png", bitrogue, 7, 9, 1, 1, None),
        ("chr/chr_hero_walk_d_01.png", bitsy_anim, 0, 0, 1, 1, None),
        ("chr/chr_hero_walk_d_02.png", bitsy_anim, 1, 0, 1, 1, None),
        # npc
        ("npc/npc_sage_walk_d_01.png", bitsy_anim, 0, 1, 1, 1, None),
        ("npc/npc_sage_walk_d_02.png", bitsy_anim, 1, 1, 1, 1, None),
        # enm
        ("enm/enm_slime_walk_d_01.png", bitrogue, 7, 7, 1, 1, None),
        ("enm/enm_slime_walk_d_02.png", bitrogue, 9, 7, 1, 1, None),
        ("enm/enm_bat_walk_d_01.png", bitrogue, 15, 9, 1, 1, None),
        ("enm/enm_goblin_walk_d_01.png", bitrogue, 17, 9, 1, 1, None),
        ("enm/enm_skeleton_walk_d_01.png", bitrogue, 7, 11, 1, 1, None),
        ("enm/enm_imp_walk_d_01.png", bitrogue, 9, 11, 1, 1, None),
        ("enm/enm_spider_walk_d_01.png", bitrogue, 11, 11, 1, 1, None),
        ("enm/enm_ghost_walk_d_01.png", bitrogue, 13, 11, 1, 1, None),
        ("enm/enm_eye_walk_d_01.png", bitrogue, 9, 13, 1, 1, None),
        ("enm/enm_golem_walk_d_01.png", bitrogue, 11, 13, 1, 1, None),
        ("enm/enm_crab_walk_d_01.png", bitrogue, 13, 13, 1, 1, None),
        # obj
        ("obj/obj_chest_closed_n_01.png", bitrogue, 17, 13, 1, 1, None),
        ("obj/obj_key_idle_n_01.png", bitrogue, 11, 5, 1, 1, None),
        ("obj/obj_door_open_n_01.png", bitrogue, 1, 5, 1, 1, None),
        ("obj/obj_door_closed_n_01.png", bitrogue, 3, 5, 1, 1, None),
        ("obj/obj_stairs_up_n_01.png", bitrogue, 3, 7, 1, 1, None),
        ("obj/obj_stairs_down_n_01.png", bitrogue, 5, 7, 1, 1, None),
        ("obj/obj_sword_idle_n_01.png", bitrogue, 11, 7, 1, 1, None),
        ("obj/obj_potion_idle_n_01.png", bitrogue, 13, 7, 1, 1, None),
        ("obj/obj_heart_full_n_01.png", bitrogue, 13, 5, 1, 1, None),
        ("obj/obj_heart_empty_n_01.png", bitrogue, 17, 5, 1, 1, None),
        ("obj/obj_gate_idle_n_01.png", bitrogue, 15, 11, 1, 1, None),
        ("obj/obj_spikes_idle_n_01.png", bitrogue, 17, 11, 1, 1, None),
        # bg
        ("bg/bg_wall_stone_n_01.png", bitrogue, 3, 13, 1, 1, None),
        ("bg/bg_wall_hatch_n_01.png", bitrogue, 5, 9, 1, 1, None),
        ("bg/bg_pillar_idle_n_01.png", bitrogue, 5, 13, 1, 1, None),
        ("bg/bg_floor_dot_n_01.png", bitrogue, 1, 9, 1, 1, None),
        ("bg/bg_water_idle_n_01.png", bitrogue, 3, 9, 1, 1, None),
        ("bg/bg_bones_idle_n_01.png", bitrogue, 1, 13, 1, 1, None),
        # boss (16x16 monotone from PICO8 fantasy bosses)
        ("boss/boss_dragon_walk_d_01.png", pico_fantasy, 14, 0, 2, 2, (0, 0, 0)),
        ("boss/boss_demonlord_walk_d_01.png", pico_fantasy, 14, 2, 2, 2, (0, 0, 0)),
    ]

    # ==========================================================
    # 2. COLOR (TMS9918A 16-COLOR) 8x8 RPG SET
    # ==========================================================
    # (rel_out, src, col, row, cols, rows, colorkey, is_bg_tile)
    color_jobs = [
        # chr (Blue Hero 4-dir walk + hit from player_ani.png, plus Knight & Mage)
        ("chr/chr_hero_walk_d_01.png", pico_player, 2, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_d_02.png", pico_player, 3, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_u_01.png", pico_player, 6, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_u_02.png", pico_player, 7, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_l_01.png", pico_player, 13, 1, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_l_02.png", pico_player, 14, 1, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_r_01.png", pico_player, 0, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_walk_r_02.png", pico_player, 1, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_hero_hit_d_01.png", pico_player, 14, 2, 1, 1, (0, 0, 0), False),
        ("chr/chr_knight_walk_d_01.png", pico_player, 5, 4, 1, 1, (0, 0, 0), False),
        ("chr/chr_knight_walk_d_02.png", pico_player, 6, 4, 1, 1, (0, 0, 0), False),
        ("chr/chr_mage_walk_d_01.png", pico_fantasy, 0, 2, 1, 1, (0, 0, 0), False),
        # npc
        ("npc/npc_cleric_walk_d_01.png", pico_player, 1, 8, 1, 1, (0, 0, 0), False),
        ("npc/npc_cleric_walk_d_02.png", pico_player, 2, 8, 1, 1, (0, 0, 0), False),
        ("npc/npc_ranger_walk_d_01.png", pico_fantasy, 4, 2, 1, 1, (0, 0, 0), False),
        ("npc/npc_ninja_walk_d_01.png", pico_fantasy, 5, 2, 1, 1, (0, 0, 0), False),
        # enm
        ("enm/enm_rat_walk_d_01.png", pico_fantasy, 0, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_snake_walk_d_01.png", pico_fantasy, 1, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_bat_walk_d_01.png", pico_fantasy, 3, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_crab_walk_d_01.png", pico_fantasy, 4, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_goblin_walk_d_01.png", pico_fantasy, 5, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_orc_walk_d_01.png", pico_fantasy, 6, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_wolf_walk_d_01.png", pico_fantasy, 7, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_skeleton_walk_d_01.png", pico_fantasy, 8, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_reaper_walk_d_01.png", pico_fantasy, 9, 3, 1, 1, (0, 0, 0), False),
        ("enm/enm_slime_walk_d_01.png", pico_fantasy, 3, 1, 1, 1, (0, 0, 0), False),
        ("enm/enm_imp_walk_d_01.png", pico_fantasy, 10, 1, 1, 1, (0, 0, 0), False),
        # obj
        ("obj/obj_chest_closed_n_01.png", pico_fantasy, 8, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_chest_open_n_01.png", pico_fantasy, 9, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_chest_mimic_n_01.png", pico_fantasy, 10, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_key_idle_n_01.png", pico_fantasy, 4, 1, 1, 1, (0, 0, 0), True),
        ("obj/obj_door_stone_n_01.png", pico_fantasy, 7, 1, 1, 1, (0, 0, 0), True),
        ("obj/obj_door_green_n_01.png", pico_fantasy, 5, 1, 1, 1, (0, 0, 0), True),
        ("obj/obj_ladder_idle_n_01.png", pico_wall, 12, 12, 1, 1, (0, 0, 0), True),
        ("obj/obj_potion_red_n_01.png", pico_fantasy, 11, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_potion_blue_n_01.png", pico_fantasy, 12, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_potion_green_n_01.png", pico_fantasy, 13, 0, 1, 1, (0, 0, 0), True),
        ("obj/obj_sword_idle_n_01.png", pico_fantasy, 10, 4, 1, 1, (0, 0, 0), True),
        ("obj/obj_shield_idle_n_01.png", pico_fantasy, 0, 7, 1, 1, (0, 0, 0), True),
        ("obj/obj_gold_idle_n_01.png", pico_fantasy, 12, 2, 1, 1, (0, 0, 0), True),
        # bg (Dungeon + Overworld Field)
        ("bg/bg_wall_brick_gray_n_01.png", pico_wall, 1, 1, 1, 1, None, True),
        ("bg/bg_wall_brick_brown_n_01.png", pico_wall, 2, 1, 1, 1, None, True),
        ("bg/bg_wall_brick_blue_n_01.png", os.path.join(root, "rpg_8x8/individual_8x8/blue_stone_wall_tile.png"), None, None, 1, 1, None, True),
        ("bg/bg_wall_stone_n_01.png", ch_wall, 1, 1, 1, 1, None, True),
        ("bg/bg_floor_paving_n_01.png", os.path.join(root, "rpg_8x8/individual_8x8/64ba__cloudstone_floor_tile.png"), None, None, 1, 1, None, True),
        ("bg/bg_floor_dot_n_01.png", pico_wall, 10, 3, 1, 1, None, True),
        ("bg/bg_pillar_idle_n_01.png", pico_wall, 1, 2, 1, 1, (0, 0, 0), True),
        ("bg/bg_grass_idle_n_01.png", pico_wall, 0, 4, 1, 1, (0, 0, 0), True),
        ("bg/bg_tree_round_n_01.png", pico_wall, 4, 4, 1, 1, (0, 0, 0), True),
        ("bg/bg_tree_pine_n_01.png", pico_wall, 5, 4, 1, 1, (0, 0, 0), True),
        ("bg/bg_house_idle_n_01.png", pico_fantasy, 5, 0, 1, 1, (0, 0, 0), True),
        ("bg/bg_castle_idle_n_01.png", pico_fantasy, 6, 0, 1, 1, (0, 0, 0), True),
        # boss (16x16 color bosses)
        ("boss/boss_dragon_walk_d_01.png", pico_fantasy, 14, 0, 2, 2, (0, 0, 0), False),
        ("boss/boss_demonlord_walk_d_01.png", pico_fantasy, 14, 2, 2, 2, (0, 0, 0), False),
    ]

    mono_8x8_paths: List[str] = []
    color_8x8_paths: List[str] = []
    boss_paths: List[str] = []
    index_lines = [
        "MSX 8x8 Dual-Mode RPG Starter Pack (Monotone 1-Bit + Color TMS9918A)",
        "====================================================================",
        "Format: TMS9918A 16-color indexed transparent PNG (Index 0 = Transparent)",
        "  - mono/          : Pure 1-bit monotone (Index 0=Transparent, 15=White)",
        "  - color/         : Full TMS9918A 16-color (MSX2 SCREEN 5 / multi-layer MSX1)",
        "  - color_msx1_bg/ : MSX1 SCREEN 2 8px-2-color compliant BG/OBJ tiles",
        "",
        "[MONO 8x8 + 16x16 Boss]",
    ]

    for rel_out, src, c, r, cw, ch, ck in mono_jobs:
        dst = os.path.join(out_root, "mono", rel_out)
        w, h, used = slice_and_save(
            src, dst, c, r, cw, ch, 8, 8, mode="mono", colorkey=ck, mono_method="auto"
        )
        index_lines.append(f"  mono/{rel_out:36s} {w:2d}x{h:<2d} colors={used}")
        if w == 8 and h == 8:
            mono_8x8_paths.append(dst)
        else:
            boss_paths.append(dst)

    # Copy 8x8 font into mono/font/
    if os.path.isfile(cp437):
        font_dst = os.path.join(out_root, "mono/font/08x_font_ibm_cp437.png")
        os.makedirs(os.path.dirname(font_dst), exist_ok=True)
        shutil.copy2(cp437, font_dst)
        index_lines.append("  mono/font/08x_font_ibm_cp437.png         128x128 (8x8 x 16x16 font sheet)")

    index_lines.append("")
    index_lines.append("[COLOR 8x8 + 16x16 Boss (TMS9918A 16-color)]")
    msx1_bg_count = 0
    for rel_out, src, c, r, cw, ch, ck, is_bg in color_jobs:
        dst = os.path.join(out_root, "color", rel_out)
        w, h, used = slice_and_save(
            src, dst, c, r, cw, ch, 8, 8, mode="msx2", colorkey=ck
        )
        index_lines.append(f"  color/{rel_out:35s} {w:2d}x{h:<2d} colors={used}")
        if w == 8 and h == 8:
            color_8x8_paths.append(dst)
        else:
            boss_paths.append(dst)

        if is_bg:
            dst_bg = os.path.join(out_root, "color_msx1_bg", rel_out)
            slice_and_save(
                src, dst_bg, c, r, cw, ch, 8, 8, mode="msx1", colorkey=ck, enforce_bg=True
            )
            msx1_bg_count += 1

    # Build zoomed visual contact sheets
    build_contact_sheet(mono_8x8_paths, os.path.join(out_root, "preview_mono_08x08.png"), 8, 8, scale=8, cols=9)
    build_contact_sheet(color_8x8_paths, os.path.join(out_root, "preview_color_08x08.png"), 8, 8, scale=8, cols=10)
    build_contact_sheet(boss_paths, os.path.join(out_root, "preview_boss_16x16.png"), 16, 16, scale=6, cols=4)

    with open(os.path.join(out_root, "README_INDEX.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(index_lines) + "\n")

    print(
        f"[8x8 RPG Pack] Exported -> {out_root}\n"
        f"  mono/         : {len(mono_jobs)} sprites + 1 font sheet\n"
        f"  color/        : {len(color_jobs)} sprites\n"
        f"  color_msx1_bg/: {msx1_bg_count} MSX1 8px-2-color BG/OBJ tiles"
    )


if __name__ == "__main__":
    main()
