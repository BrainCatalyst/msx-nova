#!/usr/bin/env python3
"""
Export standardized Monotone (1-Bit) PNG bundle for MSX PoC projects.
Output directory: poc_monotone_pack/
All exported PNGs share the exact same DB-compliant master format:
  - 16-color TMS9918A indexed transparent PNG (color_type=3, PLTE + tRNS)
  - Index 0 = Transparent, Index 15 = White (#FFFFFF)
  - 0px margin / 0px spacing (Urizen 1px borders are cleanly stripped & packed)
  - Filenames prefixed with 08x_ / 10x_ / 12x_ (plus 16x_ / 32x_ bonus sheets)
"""

import os
import sys
from typing import List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import TMS9918A_PALETTE
from png_codec import read_png_rgba, write_png_indexed16


def convert_sheet_to_mono_png(
    src_path: str,
    dst_path: str,
    tw: int,
    th: int,
    margin: int = 0,
    spacing: int = 0,
    colorkey: Optional[Tuple[int, int, int]] = None,
) -> Tuple[int, int, int, int, float]:
    """
    Convert a source sprite sheet into a 0px-spacing 16-color indexed transparent PNG
    (0 = Transparent, 15 = White).
    Returns (out_w, out_h, cols, rows, fill_ratio).
    """
    w, h, px = read_png_rgba(src_path)

    if margin > 0 or spacing > 0:
        cols = (w - margin + spacing) // (tw + spacing)
        rows = (h - margin + spacing) // (th + spacing)
        out_w = cols * tw
        out_h = rows * th
        indices: List[List[int]] = [[0] * out_w for _ in range(out_h)]
        for tr in range(rows):
            sy0 = margin + tr * (th + spacing)
            dy0 = tr * th
            for tc in range(cols):
                sx0 = margin + tc * (tw + spacing)
                dx0 = tc * tw
                for dy in range(th):
                    for dx in range(tw):
                        r, g, b, a = px[sy0 + dy][sx0 + dx]
                        if a < 128 or (colorkey is not None and (r, g, b) == colorkey):
                            indices[dy0 + dy][dx0 + dx] = 0
                        else:
                            indices[dy0 + dy][dx0 + dx] = 15
    else:
        out_w, out_h = w, h
        cols = out_w // tw
        rows = out_h // th
        indices = []
        for y in range(h):
            row_idx = []
            for x in range(w):
                r, g, b, a = px[y][x]
                if a < 128 or (colorkey is not None and (r, g, b) == colorkey):
                    row_idx.append(0)
                else:
                    row_idx.append(15)
            indices.append(row_idx)

    total = out_w * out_h
    lit = sum(1 for row in indices for c in row if c != 0)
    fill = lit / total if total else 0.0

    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    write_png_indexed16(dst_path, indices, TMS9918A_PALETTE, transparent_index=0)
    return out_w, out_h, cols, rows, fill


def main() -> None:
    root = os.getcwd()
    out_dir = os.path.join(root, "poc_monotone_pack")
    os.makedirs(out_dir, exist_ok=True)

    # (src_rel, out_name, tw, th, margin, spacing, colorkey, desc)
    jobs: List[Tuple[str, str, int, int, int, int, Optional[Tuple[int, int, int]], str]] = [
        # === 08x (8x8) ===
        ("Dungeon Update/Dungeon Base.png", "08x_qwaukstak_dungeon.png", 8, 8, 0, 0, (0, 0, 0), "QwaukStak 8x8 Dungeon (300+ tiles)"),
        ("Dungeon Update/Graveyard Base.png", "08x_qwaukstak_graveyard.png", 8, 8, 0, 0, (0, 0, 0), "QwaukStak 8x8 Graveyard"),
        ("Itch Package/Master 1x no bg.png", "08x_pixelhole_master.png", 8, 8, 0, 0, None, "PixelHole 8x8 Dungeon Master"),
        ("Itch Package/Tilemap/Tilemap 1x no bg.png", "08x_pixelhole_tilemap.png", 8, 8, 0, 0, None, "PixelHole 8x8 Tilemap"),
        ("Itch Package/Enemies/Enemies 1x no bg.png", "08x_pixelhole_enemies.png", 8, 8, 0, 0, None, "PixelHole 8x8 Enemies"),
        ("BitsyDungeonTilesby_enui1.1/BitsyDungeonTilesstatic1.1__by_enui.png", "08x_enui_bitsy_static.png", 8, 8, 0, 0, (0, 0, 0), "enui Bitsy 8x8 Static (CC0)"),
        ("BitsyDungeonTilesby_enui1.1/BitsyDungeonTilesAnimated__by_enui.png", "08x_enui_bitsy_animated.png", 8, 8, 0, 0, (0, 0, 0), "enui Bitsy 8x8 2-Frame Anim (CC0)"),
        ("roguebitassets.png", "08x_toosday_bitrogue.png", 8, 8, 0, 0, (0, 0, 0), "toosday BITRogue Basic 8x8"),
        ("IBM_CP437.png", "08x_font_ibm_cp437.png", 8, 8, 0, 0, (0, 0, 0), "IBM CP437 8x8 256-char Font"),

        # === 10x (10x10 Bountiful-Bits 1-Bit) ===
        ("Bountiful-Bits-10x10/1-Bit/Characters/People.png", "10x_bountiful_chr_people.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 People"),
        ("Bountiful-Bits-10x10/1-Bit/Characters/Creatures.png", "10x_bountiful_chr_creatures.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Creatures + Bosses"),
        ("Bountiful-Bits-10x10/1-Bit/Environment/Civilized.png", "10x_bountiful_env_civilized.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Dungeon/Town"),
        ("Bountiful-Bits-10x10/1-Bit/Environment/Natural.png", "10x_bountiful_env_natural.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Natural/Field"),
        ("Bountiful-Bits-10x10/1-Bit/UI/Icons.png", "10x_bountiful_ui_icons.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 UI Icons"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Weapons.png", "10x_bountiful_items_weapons.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Weapons"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Tools.png", "10x_bountiful_items_tools.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Tools"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Potions.png", "10x_bountiful_items_potions.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Potions"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Gems-Jewels-and-Money.png", "10x_bountiful_items_gems.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Gems & Money"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Clothing.png", "10x_bountiful_items_clothing.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Clothing"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Food.png", "10x_bountiful_items_food.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Food"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Jewelry.png", "10x_bountiful_items_jewelry.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Jewelry"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Instruments.png", "10x_bountiful_items_instruments.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Instruments"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Misc.png", "10x_bountiful_items_misc.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Misc Items"),
        ("Bountiful-Bits-10x10/1-Bit/Items/Misc-Future.png", "10x_bountiful_items_future.png", 10, 10, 0, 0, None, "Bountiful-Bits 10x10 Future Items"),

        # === 12x (12x12 Urizen, margin=1 & spacing=1 stripped to 0px packed!) ===
        ("urizen/urizen_onebit_tileset__v2d0.png", "12x_urizen_onebit_v2d0_packed.png", 12, 12, 1, 1, (0, 0, 0), "Urizen 12x12 v2.0 (10,300 tiles, 0px packed)"),
        ("urizen/urizen__2bit__free.png", "12x_urizen_2bit_mono_packed.png", 12, 12, 1, 1, (0, 0, 0), "Urizen 12x12 2-Bit as 1-Bit (140 tiles, 0px packed)"),

        # === 16x & 32x Bonus Native 1-Bit ===
        ("1bitpack_kenney_1/Tilesheet/monochrome-transparent_packed.png", "16x_kenney_1bit_packed.png", 16, 16, 0, 0, None, "Kenney 16x16 1-Bit (1,078 tiles, CC0)"),
        ("Hexany's Monster Menagerie-3/Tilesheets/monochrome_32x32_transparent.png", "32x_hexany_menagerie_packed.png", 32, 32, 0, 0, None, "Hexany 32x32 1-Bit Bosses (64 sprites, CC0)"),
    ]

    lines = [
        "MSX PoC Monotone (1-Bit) PNG Pack",
        "==================================",
        "Format: TMS9918A 16-color indexed transparent PNG (Index 0 = Transparent, Index 15 = White #FFFFFF)",
        "Grid  : All files are 0px margin / 0px spacing (ready for direct tile slicing).",
        "",
        f"{'Filename':38s} {'Size':11s} {'Tile':6s} {'Grid':10s} {'Lit%':5s}  Description",
        "-" * 105,
    ]

    count = 0
    for src_rel, out_name, tw, th, margin, spacing, colorkey, desc in jobs:
        src_abs = os.path.join(root, src_rel)
        if not os.path.isfile(src_abs):
            print(f"[SKIP] Missing: {src_rel}")
            continue
        dst_abs = os.path.join(out_dir, out_name)
        ow, oh, cols, rows, fill = convert_sheet_to_mono_png(
            src_abs, dst_abs, tw, th, margin=margin, spacing=spacing, colorkey=colorkey
        )
        line = f"{out_name:38s} {ow:4d}x{oh:<4d}   {tw:2d}x{th:<2d}  {cols:3d}x{rows:<3d}    {fill*100:4.1f}%  {desc}"
        lines.append(line)
        print(" ", line)
        count += 1

    readme_path = os.path.join(out_dir, "README_INDEX.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n[Monotone Pack] Exported {count} standardized 1-bit PNGs -> {out_dir}")


if __name__ == "__main__":
    main()
