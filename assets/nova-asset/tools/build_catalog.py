#!/usr/bin/env python3
"""
MSX Asset Source Catalog Builder (with PoC Grouped Views)
Generates catalog.html in the project root (downward relative paths only, no '../').
Features:
  - 4 dedicated PoC Grouped Views at top:
      1. 8x8 まとめ (all 8x8 packs together)
      2. モノトーン (1-Bit) まとめ (all native 1-bit assets across 8x8 / 10x10 / 12x12 / 16x16 / 32x32)
      3. 10x10 まとめ (Bountiful-Bits 10x10 Colored + 1-Bit)
      4. 12x12 まとめ (Urizen 12x12 2-Bit + 1-Bit)
  - Full Individual Pack view (all packs including 16x16 & 32x32 + auto-discovered folders)
  - Interactive (col, row) hover/click manifest JSON copy on every sprite sheet
"""

import argparse
import json
import os
import struct
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import quote

SYSTEM_DIRS = {"tools", "manifests", "msx_gfx_db", "out_export", "previews"}


def png_size(path: str) -> Optional[Tuple[int, int]]:
    try:
        with open(path, "rb") as f:
            if f.read(8) != b"\x89PNG\r\n\x1a\n":
                return None
            _, ctype = struct.unpack(">I4s", f.read(8))
            if ctype != b"IHDR":
                return None
            w, h = struct.unpack(">II", f.read(8))
            return w, h
    except OSError:
        return None


def rel_url(out_dir: str, full_path: str) -> str:
    rel = os.path.relpath(full_path, out_dir).replace(os.sep, "/")
    return "/".join(quote(part) for part in rel.split("/"))


def make_entry(root: str, out_dir: str, full: str) -> Optional[Dict[str, object]]:
    sz = png_size(full)
    if not sz:
        return None
    rel = os.path.relpath(full, root).replace(os.sep, "/")
    return {
        "name": os.path.splitext(os.path.basename(full))[0],
        "rel": rel,
        "url": rel_url(out_dir, full),
        "w": sz[0],
        "h": sz[1],
    }


def collect_pngs(
    root: str, out_dir: str, sub_dir: str, exclude_dirs: Tuple[str, ...] = ()
) -> List[Dict[str, object]]:
    target = os.path.join(root, sub_dir)
    if not os.path.isdir(target):
        return []
    items = []
    for dirpath, dirnames, filenames in os.walk(target):
        dirnames[:] = sorted(
            d for d in dirnames if not d.startswith(".") and d not in exclude_dirs
        )
        for fn in sorted(filenames):
            if fn.startswith(".") or not fn.lower().endswith(".png"):
                continue
            ent = make_entry(root, out_dir, os.path.join(dirpath, fn))
            if ent:
                items.append(ent)
    return items


def build_packs(root: str, out_dir: str) -> List[Dict[str, object]]:
    packs: List[Dict[str, object]] = []
    handled_dirs: Set[str] = set(SYSTEM_DIRS)
    handled_root_files: Set[str] = set()

    # === 8x8 1-Bit / Monotone Packs ===
    if os.path.isdir(os.path.join(root, "Dungeon Update")):
        handled_dirs.add("Dungeon Update")
        sheets = collect_pngs(root, out_dir, "Dungeon Update")
        packs.append(
            {
                "id": "qwaukstak_8x8_1bit",
                "title": "Dungeon Update / QwaukStak (8x8 1-Bit)",
                "size_tag": "8x8",
                "groups": ["8x8", "mono"],
                "note": f"8x8 1-Bit ダンジョン＆墓地（{len(sheets)}シート・300+タイル）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    if os.path.isdir(os.path.join(root, "Itch Package")):
        handled_dirs.add("Itch Package")
        all_p = collect_pngs(root, out_dir, "Itch Package")
        # Exclude 4x upscaled duplicates from default sheet display to keep PoC view crisp
        indiv = [x for x in all_p if x["w"] <= 16 and x["h"] <= 16]
        sheets = [x for x in all_p if (x["w"] > 16 or x["h"] > 16) and "4x" not in x["name"]]
        packs.append(
            {
                "id": "pixelhole_8x8_1bit",
                "title": "Itch Package / PixelHole (8x8 1-Bit)",
                "size_tag": "8x8",
                "groups": ["8x8", "mono"],
                "note": f"8x8 1-Bit 悪魔城風ダンジョン（1xシート {len(sheets)}枚 ＋ コイン {len(indiv)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    if os.path.isdir(os.path.join(root, "BitsyDungeonTilesby_enui1.1")):
        handled_dirs.add("BitsyDungeonTilesby_enui1.1")
        sheets = collect_pngs(root, out_dir, "BitsyDungeonTilesby_enui1.1")
        packs.append(
            {
                "id": "bitsy_8x8_1bit",
                "title": "Bitsy Dungeon / enui (8x8 1-Bit CC0)",
                "size_tag": "8x8",
                "groups": ["8x8", "mono"],
                "note": f"8x8 1-Bit CC0 静止＋2フレームアニメシート（{len(sheets)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    # Root 8x8 1-bit files (roguebitassets.png, IBM_CP437.png)
    root_8x8_mono = []
    for fn in ("roguebitassets.png", "IBM_CP437.png"):
        full = os.path.join(root, fn)
        if os.path.isfile(full):
            ent = make_entry(root, out_dir, full)
            if ent:
                root_8x8_mono.append(ent)
                handled_root_files.add(fn)
    if root_8x8_mono:
        packs.append(
            {
                "id": "root_8x8_1bit",
                "title": "BITRogue Basic & IBM_CP437 (8x8 1-Bit)",
                "size_tag": "8x8",
                "groups": ["8x8", "mono"],
                "note": "roguebitassets.png（8x8ローグライク）＋ IBM_CP437.png（8x8 256文字フォント）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": root_8x8_mono,
                "items": [],
            }
        )

    # === 8x8 Color Packs ===
    if os.path.isdir(os.path.join(root, "Chamber8x8")):
        handled_dirs.add("Chamber8x8")
        all_p = collect_pngs(root, out_dir, "Chamber8x8")
        indiv = [x for x in all_p if x["w"] <= 16 and x["h"] <= 16]
        sheets = [x for x in all_p if x["w"] > 16 or x["h"] > 16]
        packs.append(
            {
                "id": "chamber_8x8",
                "title": "Chamber8x8 (8x8 カラーダンジョン)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"8x8ダンジョン床・壁・宝箱・扉・樽（個別 {len(indiv)}枚 ＋ シート {len(sheets)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    if os.path.isdir(os.path.join(root, "Deep-Night")):
        handled_dirs.add("Deep-Night")
        sheets = collect_pngs(root, out_dir, "Deep-Night")
        packs.append(
            {
                "id": "deep_night_8x8",
                "title": "Deep-Night (8x8 アクション)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"8x8 プレイヤー＆敵・タイルシート（{len(sheets)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    if os.path.isdir(os.path.join(root, "RPG_fantasy_tilesets")):
        handled_dirs.add("RPG_fantasy_tilesets")
        sheets = collect_pngs(root, out_dir, "RPG_fantasy_tilesets")
        packs.append(
            {
                "id": "rpg_fantasy_8x8",
                "title": "RPG Fantasy Tilesets (8x8)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"8x8 フィールド外装・内装タイルセット（{len(sheets)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    if os.path.isdir(os.path.join(root, "gbTilesets")):
        handled_dirs.add("gbTilesets")
        sheets = [
            x
            for x in collect_pngs(root, out_dir, "gbTilesets")
            if x["name"] not in ("cover", "preview")
        ]
        packs.append(
            {
                "id": "gb_tilesets_8x8",
                "title": "gbTilesets (8x8 GB調ダンジョン)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"Bones / Lava / Sand / Tower / Water の8x8タイル（{len(sheets)}シート）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    # Root 8x8 color sheets (Scut 7DRL, s4m_ur4i, tileset.png)
    root_8x8_color = []
    for fn in (
        "Itch release raw tileset 01.png",
        "Itch release tileset base 01.png",
        "s4m_ur4i_8x8_minimal-future.png",
        "tileset.png",
    ):
        full = os.path.join(root, fn)
        if os.path.isfile(full):
            ent = make_entry(root, out_dir, full)
            if ent:
                root_8x8_color.append(ent)
                handled_root_files.add(fn)
    if os.path.isfile(os.path.join(root, "Itch release tileset example sprites 01 2x.png")):
        handled_root_files.add("Itch release tileset example sprites 01 2x.png")
    if root_8x8_color:
        packs.append(
            {
                "id": "root_8x8_color",
                "title": "Scut 7DRL / SF 8x8 / tileset (8x8 カラー)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"ルート直下の8x8カラーシート（{len(root_8x8_color)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": root_8x8_color,
                "items": [],
            }
        )

    if os.path.isdir(os.path.join(root, "oldversion")):
        handled_dirs.add("oldversion")
        sheets = collect_pngs(root, out_dir, "oldversion")
        packs.append(
            {
                "id": "oldversion_8x8",
                "title": "oldversion (8x8 PICO8/レトロ)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"8x8 タイルセット・モンスター・PICO-8用パック（{len(sheets)}シート）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": [],
            }
        )

    if os.path.isdir(os.path.join(root, "rpg_8x8")):
        handled_dirs.add("rpg_8x8")
        atlases = collect_pngs(root, out_dir, "rpg_8x8/atlases")
        indiv = collect_pngs(root, out_dir, "rpg_8x8/individual_8x8")
        packs.append(
            {
                "id": "rpg_8x8",
                "title": "rpg_8x8 (8x8 カラーRPG 2,782枚)",
                "size_tag": "8x8",
                "groups": ["8x8"],
                "note": f"個別8x8 PNG {len(indiv)}枚 ＋ アトラス {len(atlases)}枚（検索対応）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": atlases,
                "items": indiv,
            }
        )

    # === 10x10 (Split into 1-Bit and Colored so Monotone view stays pure!) ===
    if os.path.isdir(os.path.join(root, "Bountiful-Bits-10x10")):
        handled_dirs.add("Bountiful-Bits-10x10")
        onebit = collect_pngs(root, out_dir, "Bountiful-Bits-10x10/1-Bit")
        colored = collect_pngs(root, out_dir, "Bountiful-Bits-10x10/Colored")
        packs.append(
            {
                "id": "bountiful_10x10_1bit",
                "title": "Bountiful-Bits 1-Bit (10x10 モノトーン)",
                "size_tag": "10x10",
                "groups": ["10x10", "mono"],
                "note": f"10x10 1-Bit版 {len(onebit)}シート（余白0px・クリックで座標コピー）",
                "sheet_cfg": {"tw": 10, "th": 10, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": onebit,
                "items": [],
            }
        )
        packs.append(
            {
                "id": "bountiful_10x10_color",
                "title": "Bountiful-Bits Colored (10x10 カラー)",
                "size_tag": "10x10",
                "groups": ["10x10"],
                "note": f"10x10 カラー版 {len(colored)}シート（余白0px・クリックで座標コピー）",
                "sheet_cfg": {"tw": 10, "th": 10, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": colored,
                "items": [],
            }
        )

    # === 12x12 (Split into 1-Bit and 2-Bit) ===
    if os.path.isdir(os.path.join(root, "urizen")):
        handled_dirs.add("urizen")
        u_all = collect_pngs(root, out_dir, "urizen")
        u_1bit = [x for x in u_all if "onebit" in x["name"].lower()]
        u_2bit = [x for x in u_all if "onebit" not in x["name"].lower()]
        if u_1bit:
            packs.append(
                {
                    "id": "urizen_12x12_1bit",
                    "title": "Urizen 1-Bit v2.0 (12x12 モノトーン)",
                    "size_tag": "12x12",
                    "groups": ["12x12", "mono"],
                    "note": "12x12（206×50＝10,300タイル、margin=1, spacing=1, colorkey=[0,0,0]）",
                    "sheet_cfg": {"tw": 12, "th": 12, "margin": 1, "spacing": 1, "colorkey": [0, 0, 0]},
                    "sheets": u_1bit,
                    "items": [],
                }
            )
        if u_2bit:
            packs.append(
                {
                    "id": "urizen_12x12_2bit",
                    "title": "Urizen 2-Bit Free (12x12 多色)",
                    "size_tag": "12x12",
                    "groups": ["12x12"],
                    "note": "12x12（20×7＝140タイル、margin=1, spacing=1, colorkey=[0,0,0]）",
                    "sheet_cfg": {"tw": 12, "th": 12, "margin": 1, "spacing": 1, "colorkey": [0, 0, 0]},
                    "sheets": u_2bit,
                    "items": [],
                }
            )

    # === 16x16 ===
    if os.path.isdir(os.path.join(root, "1bitpack_kenney_1")):
        handled_dirs.add("1bitpack_kenney_1")
        ts = [
            x
            for x in collect_pngs(root, out_dir, "1bitpack_kenney_1/Tilesheet")
            if "_packed" in x["name"]
        ]
        mono_ts = [x for x in ts if "monochrome" in x["name"]]
        color_ts = [x for x in ts if "colored" in x["name"]]
        if mono_ts:
            packs.append(
                {
                    "id": "kenney_1bit_mono",
                    "title": "Kenney 1-Bit Monochrome (16x16 CC0)",
                    "size_tag": "16x16",
                    "groups": ["mono"],
                    "note": "16x16 モノクロ1-Bit（49×22＝1,078タイル・CC0）",
                    "sheet_cfg": {"tw": 16, "th": 16, "margin": 0, "spacing": 0, "colorkey": None},
                    "sheets": mono_ts,
                    "items": [],
                }
            )
        if color_ts:
            packs.append(
                {
                    "id": "kenney_1bit_color",
                    "title": "Kenney 1-Bit Colored (16x16 CC0)",
                    "size_tag": "16x16",
                    "groups": [],
                    "note": "16x16 7色透過版（49×22＝1,078タイル・CC0）",
                    "sheet_cfg": {"tw": 16, "th": 16, "margin": 0, "spacing": 0, "colorkey": None},
                    "sheets": color_ts,
                    "items": [],
                }
            )

    if os.path.isdir(os.path.join(root, "0x72_DungeonTilesetII_v1.7")):
        handled_dirs.add("0x72_DungeonTilesetII_v1.7")
        frames = collect_pngs(root, out_dir, "0x72_DungeonTilesetII_v1.7/frames")
        atlases = collect_pngs(
            root, out_dir, "0x72_DungeonTilesetII_v1.7", exclude_dirs=("frames",)
        )
        packs.append(
            {
                "id": "0x72_dungeon",
                "title": "0x72 DungeonTileset II (16x16 / ボス)",
                "size_tag": "16x16",
                "groups": [],
                "note": f"個別フレーム {len(frames)}枚 ＋ アトラス {len(atlases)}枚",
                "sheet_cfg": {"tw": 16, "th": 16, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": atlases,
                "items": frames,
            }
        )

    if os.path.isdir(os.path.join(root, "2D Pixel Dungeon Asset Pack")):
        handled_dirs.add("2D Pixel Dungeon Asset Pack")
        all_p = collect_pngs(root, out_dir, "2D Pixel Dungeon Asset Pack")
        sheets = [x for x in all_p if x["w"] >= 128 or x["h"] >= 128]
        indiv = [x for x in all_p if x["w"] < 128 and x["h"] < 128]
        packs.append(
            {
                "id": "pixel_poem_16x16",
                "title": "2D Pixel Dungeon (16x16)",
                "size_tag": "16x16",
                "groups": [],
                "note": f"個別PNG {len(indiv)}枚 ＋ シート {len(sheets)}枚",
                "sheet_cfg": {"tw": 16, "th": 16, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    if os.path.isdir(os.path.join(root, "spritefoundry-topdown16-chars-starter-v0.1")):
        handled_dirs.add("spritefoundry-topdown16-chars-starter-v0.1")
        sheets = collect_pngs(root, out_dir, "spritefoundry-topdown16-chars-starter-v0.1/sheets")
        chars = collect_pngs(root, out_dir, "spritefoundry-topdown16-chars-starter-v0.1/chars")
        packs.append(
            {
                "id": "spritefoundry_16x16",
                "title": "Top-Down 16 Chars (16x16 4方向)",
                "size_tag": "16x16",
                "groups": [],
                "note": f"hero / rogue / villager 上下左右4方向アニメ（個別 {len(chars)}枚 ＋ シート {len(sheets)}枚）",
                "sheet_cfg": {"tw": 16, "th": 16, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": chars,
            }
        )

    # === 32x32 ===
    if os.path.isdir(os.path.join(root, "DarkMonsterPack")):
        handled_dirs.add("DarkMonsterPack")
        indiv = collect_pngs(root, out_dir, "DarkMonsterPack/sprites")
        sheets = collect_pngs(root, out_dir, "DarkMonsterPack", exclude_dirs=("sprites",))
        packs.append(
            {
                "id": "dark_monster_32x32",
                "title": "DarkMonsterPack (32x32 多色)",
                "size_tag": "32x32",
                "groups": [],
                "note": f"32x32 ダークモンスター {len(indiv)}体 ＋ シート",
                "sheet_cfg": {"tw": 32, "th": 32, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    if os.path.isdir(os.path.join(root, "Enemy_Animations_Set")):
        handled_dirs.add("Enemy_Animations_Set")
        strips = collect_pngs(root, out_dir, "Enemy_Animations_Set")
        packs.append(
            {
                "id": "enemy_anim_32x32",
                "title": "Enemy Animations Set (32x32 動作)",
                "size_tag": "32x32",
                "groups": [],
                "note": f"skeleton1 / skeleton2 / vampire 歩行・攻撃・ヤラレ・死亡（{len(strips)}ストリップ）",
                "sheet_cfg": {"tw": 32, "th": 32, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": strips,
                "items": [],
            }
        )

    hex_dir = os.path.join(root, "Hexany's Monster Menagerie")
    if os.path.isdir(hex_dir):
        handled_dirs.update(
            {
                "Hexany's Monster Menagerie",
                "Hexany's Monster Menagerie-2",
                "Hexany's Monster Menagerie-3",
            }
        )
        indiv = collect_pngs(root, out_dir, "Hexany's Monster Menagerie/Tiles/Transparent")
        sheets = []
        sheet_3 = os.path.join(
            root, "Hexany's Monster Menagerie-3", "Tilesheets", "monochrome_32x32_transparent.png"
        )
        if os.path.isfile(sheet_3):
            ent = make_entry(root, out_dir, sheet_3)
            if ent:
                sheets.append(ent)
        packs.append(
            {
                "id": "hexany_32x32",
                "title": "Hexany's Menagerie (32x32 1-Bit CC0)",
                "size_tag": "32x32",
                "groups": ["mono"],
                "note": f"32x32 1-Bit 大型モンスター {len(indiv)}体（CC0）",
                "sheet_cfg": {"tw": 32, "th": 32, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    # Auto-discover any other folders
    for entry in sorted(os.listdir(root)):
        if entry.startswith(".") or entry in handled_dirs:
            continue
        full = os.path.join(root, entry)
        if not os.path.isdir(full):
            continue
        all_p = collect_pngs(root, out_dir, entry)
        if not all_p:
            continue
        indiv = [x for x in all_p if x["w"] <= 64 and x["h"] <= 64]
        sheets = [x for x in all_p if x["w"] > 64 or x["h"] > 64]
        packs.append(
            {
                "id": "auto_" + "".join(c if c.isalnum() else "_" for c in entry.lower()),
                "title": f"{entry} (自動検出)",
                "size_tag": "AUTO",
                "groups": [],
                "note": f"自動検出パック（個別 {len(indiv)}枚 ＋ シート {len(sheets)}枚）",
                "sheet_cfg": {"tw": 8, "th": 8, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": sheets,
                "items": indiv,
            }
        )

    # Remaining loose root PNGs
    loose = []
    for fn in sorted(os.listdir(root)):
        if fn.lower().endswith(".png") and fn not in handled_root_files:
            ent = make_entry(root, out_dir, os.path.join(root, fn))
            if ent:
                loose.append(ent)
    if loose:
        packs.append(
            {
                "id": "standalone",
                "title": "その他・単体ファイル",
                "size_tag": "その他",
                "groups": [],
                "note": f"ルート直下の単体スプライト {len(loose)}枚",
                "sheet_cfg": {"tw": 16, "th": 32, "margin": 0, "spacing": 0, "colorkey": None},
                "sheets": loose,
                "items": [],
            }
        )

    return packs


def render_catalog_html(packs: List[Dict[str, object]], out_html: str) -> None:
    data_json = json.dumps(packs, ensure_ascii=False).replace("</", "<\\/")

    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8" />
<title>MSX PoC アセット資料カタログ</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #10131a; color: #e6e9f0; }}
  header {{ position: sticky; top: 0; z-index: 20; background: #181c27; border-bottom: 1px solid #2b3245; padding: 10px 16px; display: flex; flex-direction: column; gap: 8px; }}
  .top-row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }}
  h1 {{ margin: 0; font-size: 16px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
  .nav-link {{ font-size: 12px; color: #8cb4ff; text-decoration: none; background: #232a3d; padding: 4px 10px; border-radius: 6px; border: 1px solid #35415e; }}
  .nav-link:hover {{ background: #2d3752; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  select, input[type=text], button {{ background: #242a3a; color: #e6e9f0; border: 1px solid #3a435a; border-radius: 6px; padding: 5px 9px; font-size: 12px; }}
  button {{ cursor: pointer; }}
  .poc-tabs {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .poc-tab {{ background: #22293b; border: 1px solid #3c4a6b; color: #dce3f5; border-radius: 7px; padding: 7px 14px; font-size: 13px; font-weight: 600; cursor: pointer; }}
  .poc-tab:hover {{ background: #2c3650; }}
  .poc-tab.active {{ background: #3b6ef6; border-color: #6b95ff; color: #fff; box-shadow: 0 0 0 1px rgba(107,149,255,0.4); }}
  .sub-tabs {{ display: none; flex-wrap: wrap; gap: 5px; padding-top: 4px; border-top: 1px solid #262d3f; }}
  .sub-tabs.visible {{ display: flex; }}
  .tab {{ background: #1e2332; border: 1px solid #30384e; color: #aeb8cf; border-radius: 5px; padding: 4px 9px; font-size: 11px; cursor: pointer; }}
  .tab:hover {{ background: #283044; color: #fff; }}
  .tab.active {{ background: #4a5a85; border-color: #7c93cc; color: #fff; font-weight: 600; }}
  main {{ padding: 16px; }}
  .pack-section {{ margin-bottom: 24px; border: 1px solid #262d3e; border-radius: 10px; background: #141822; overflow: hidden; }}
  .pack-header {{ background: #1c2230; padding: 10px 14px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; border-bottom: 1px solid #262d3e; }}
  .pack-title {{ font-size: 14px; font-weight: 700; color: #eef2fc; }}
  .pack-note {{ font-size: 12px; color: #9aa5be; }}
  .pack-body {{ padding: 12px 14px; }}
  .picker-bar {{ position: sticky; bottom: 0; z-index: 20; background: #181c27; border-top: 1px solid #35415e; padding: 8px 16px; display: none; align-items: center; justify-content: space-between; gap: 12px; font-size: 12px; }}
  .picker-bar.visible {{ display: flex; }}
  .picker-code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #0e1118; padding: 5px 8px; border-radius: 5px; color: #9ee6a9; overflow-x: auto; white-space: nowrap; flex: 1; }}
  .sheet-card {{ background: #171b25; border: 1px solid #293042; border-radius: 8px; padding: 10px; margin-bottom: 12px; }}
  .sheet-head {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: #c7d0e2; margin-bottom: 8px; display: flex; justify-content: space-between; gap: 8px; }}
  .sheet-wrap {{ overflow: auto; max-height: 65vh; padding: 8px; border-radius: 6px; display: inline-block; max-width: 100%; position: relative; }}
  .sheet-stage {{ position: relative; display: inline-block; cursor: crosshair; }}
  .sheet-stage img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .hover-box {{ position: absolute; border: 2px solid #ffe047; pointer-events: none; display: none; box-shadow: 0 0 0 1px rgba(0,0,0,0.8); }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(104px, 1fr)); gap: 8px; }}
  .tile-card {{ background: #171b25; border: 1px solid #282f40; border-radius: 7px; padding: 6px; display: flex; flex-direction: column; align-items: center; gap: 4px; cursor: pointer; }}
  .tile-card:hover {{ border-color: #5b88ff; background: #1e2433; }}
  .thumb-box {{ padding: 6px; border-radius: 4px; display: flex; align-items: center; justify-content: center; min-height: 48px; width: 100%; }}
  .thumb-box img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .tile-name {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10px; color: #c5cde0; text-align: center; word-break: break-all; line-height: 1.2; }}
  .tile-dim {{ font-size: 9px; color: #7e89a3; }}
  body.bg-checker .sheet-wrap, body.bg-checker .thumb-box {{ background-image: linear-gradient(45deg, #1b1f2c 25%, transparent 25%), linear-gradient(-45deg, #1b1f2c 25%, transparent 25%), linear-gradient(45deg, transparent 75%, #1b1f2c 75%), linear-gradient(-45deg, transparent 75%, #1b1f2c 75%); background-size: 12px 12px; background-position: 0 0, 0 6px, 6px -6px, -6px 0; background-color: #0e1018; }}
  body.bg-black .sheet-wrap, body.bg-black .thumb-box {{ background: #000; }}
  body.bg-blue .sheet-wrap, body.bg-blue .thumb-box {{ background: #1c2460; }}
  body.bg-white .sheet-wrap, body.bg-white .thumb-box {{ background: #e8eaef; }}
  .more-bar {{ margin-top: 10px; display: flex; gap: 8px; align-items: center; font-size: 12px; color: #9aa5be; }}
  .jump-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }}
  .jump-link {{ font-size: 11px; color: #9db4ff; text-decoration: none; background: #1c2230; border: 1px solid #2d364d; padding: 3px 8px; border-radius: 5px; }}
  .jump-link:hover {{ background: #28324a; }}
</style>
</head>
<body class="bg-checker">
<header>
  <div class="top-row">
    <h1>
      MSX PoC アセット資料カタログ
      <a class="nav-link" href="editor.html">ドット絵エディタ →</a>
      <a class="nav-link" href="previews/inspector.html">変換後DBインスペクタへ →</a>
    </h1>
    <div class="controls">
      <input type="text" id="q" placeholder="ファイル名で絞り込み (例: slime, wall, door)" style="width:240px;" />
      <select id="zoom">
        <option value="2">拡大: 2x</option>
        <option value="3">拡大: 3x</option>
        <option value="4" selected>拡大: 4x</option>
        <option value="6">拡大: 6x</option>
        <option value="8">拡大: 8x</option>
      </select>
      <select id="bg">
        <option value="bg-checker" selected>背景: チェック</option>
        <option value="bg-black">背景: MSX黒</option>
        <option value="bg-blue">背景: MSX青</option>
        <option value="bg-white">背景: 白</option>
      </select>
    </div>
  </div>
  <div class="poc-tabs" id="poc-tabs"></div>
  <div class="sub-tabs" id="sub-tabs"></div>
</header>

<main id="content">
  <noscript><p style="color:#ff8585;">Safari / Chrome 等のブラウザで開いてください。</p></noscript>
</main>

<div class="picker-bar" id="picker">
  <span id="picker-lbl" style="color:#ffd95e;font-weight:600;white-space:nowrap;">選択中</span>
  <code class="picker-code" id="picker-code"></code>
  <button id="btn-copy" type="button">JSONをコピー</button>
</div>

<script>
var PACKS = {data_json};
var VIEWS = [
  {{ id: "group:8x8",   label: "8x8 まとめ" }},
  {{ id: "group:mono",  label: "モノトーン (1-Bit) まとめ" }},
  {{ id: "group:10x10", label: "10x10 まとめ" }},
  {{ id: "group:12x12", label: "12x12 まとめ" }},
  {{ id: "individual",  label: "個別パック別 (16x16 / 32x32含む)" }}
];

var activeView = "group:8x8";
var activePackId = PACKS.length > 0 ? PACKS[0].id : "";
var itemLimits = {{}};

var pocTabsEl = document.getElementById("poc-tabs");
var subTabsEl = document.getElementById("sub-tabs");
var contentEl = document.getElementById("content");
var qEl = document.getElementById("q");
var zoomEl = document.getElementById("zoom");
var bgEl = document.getElementById("bg");
var pickerEl = document.getElementById("picker");
var pickerLbl = document.getElementById("picker-lbl");
var pickerCode = document.getElementById("picker-code");
var btnCopy = document.getElementById("btn-copy");

btnCopy.addEventListener("click", function() {{
  if (navigator.clipboard) navigator.clipboard.writeText(pickerCode.textContent);
  btnCopy.textContent = "コピー済み!";
  setTimeout(function() {{ btnCopy.textContent = "JSONをコピー"; }}, 1200);
}});

function showSnippet(label, obj) {{
  pickerLbl.textContent = label;
  pickerCode.textContent = JSON.stringify(obj);
  pickerEl.classList.add("visible");
}}

function renderTopTabs() {{
  pocTabsEl.innerHTML = "";
  VIEWS.forEach(function(v) {{
    var btn = document.createElement("button");
    btn.className = "poc-tab" + (v.id === activeView ? " active" : "");
    btn.textContent = v.label;
    btn.onclick = function() {{
      activeView = v.id;
      renderTopTabs();
      renderSubTabs();
      renderContent();
      window.scrollTo(0, 0);
    }};
    pocTabsEl.appendChild(btn);
  }});
}}

function renderSubTabs() {{
  if (activeView !== "individual") {{
    subTabsEl.classList.remove("visible");
    return;
  }}
  subTabsEl.classList.add("visible");
  subTabsEl.innerHTML = "";
  PACKS.forEach(function(p) {{
    var btn = document.createElement("button");
    btn.className = "tab" + (p.id === activePackId ? " active" : "");
    btn.textContent = p.title;
    btn.onclick = function() {{
      activePackId = p.id;
      renderSubTabs();
      renderContent();
    }};
    subTabsEl.appendChild(btn);
  }});
}}

function renderPackSection(pack, q, z, isGrouped) {{
  var sheets = pack.sheets.filter(function(s) {{
    return !q || s.name.toLowerCase().indexOf(q) >= 0 || s.rel.toLowerCase().indexOf(q) >= 0;
  }});
  var items = pack.items.filter(function(it) {{
    return !q || it.name.toLowerCase().indexOf(q) >= 0 || it.rel.toLowerCase().indexOf(q) >= 0;
  }});
  if (sheets.length === 0 && items.length === 0) return null;

  var sec = document.createElement("section");
  sec.className = "pack-section";
  sec.id = "sec-" + pack.id;

  var head = document.createElement("div");
  head.className = "pack-header";
  head.innerHTML = '<div class="pack-title">' + pack.title + '</div><div class="pack-note">' + pack.note + '</div>';
  sec.appendChild(head);

  var body = document.createElement("div");
  body.className = "pack-body";

  var cfg = pack.sheet_cfg;
  sheets.forEach(function(s) {{
    var card = document.createElement("div");
    card.className = "sheet-card";
    var sheetScale = s.w > 1200 ? Math.min(z, 2) : (s.w > 600 ? Math.min(z, 3) : z);
    var cols = Math.floor((s.w - cfg.margin + cfg.spacing) / (cfg.tw + cfg.spacing));
    var rows = Math.floor((s.h - cfg.margin + cfg.spacing) / (cfg.th + cfg.spacing));
    card.innerHTML = '<div class="sheet-head"><span>' + s.rel + '</span><span>' + s.w + 'x' + s.h + 'px (' + cols + '列×' + rows + '行 / ' + cfg.tw + 'x' + cfg.th + ')</span></div>';
    var wrap = document.createElement("div");
    wrap.className = "sheet-wrap";
    var stage = document.createElement("div");
    stage.className = "sheet-stage";
    var img = document.createElement("img");
    img.src = s.url;
    img.style.width = (s.w * sheetScale) + "px";
    img.style.height = (s.h * sheetScale) + "px";
    var hbox = document.createElement("div");
    hbox.className = "hover-box";
    stage.appendChild(img);
    stage.appendChild(hbox);

    function calcCell(ev) {{
      var rect = img.getBoundingClientRect();
      var px = Math.floor((ev.clientX - rect.left) / sheetScale);
      var py = Math.floor((ev.clientY - rect.top) / sheetScale);
      var stepX = cfg.tw + cfg.spacing;
      var stepY = cfg.th + cfg.spacing;
      var col = Math.max(0, Math.floor((px - cfg.margin) / stepX));
      var row = Math.max(0, Math.floor((py - cfg.margin) / stepY));
      return {{ col: col, row: row, x: cfg.margin + col * stepX, y: cfg.margin + row * stepY }};
    }}

    stage.addEventListener("mousemove", function(ev) {{
      var c = calcCell(ev);
      hbox.style.display = "block";
      hbox.style.left = (c.x * sheetScale) + "px";
      hbox.style.top = (c.y * sheetScale) + "px";
      hbox.style.width = (cfg.tw * sheetScale) + "px";
      hbox.style.height = (cfg.th * sheetScale) + "px";
    }});
    stage.addEventListener("mouseleave", function() {{ hbox.style.display = "none"; }});
    stage.addEventListener("click", function(ev) {{
      var c = calcCell(ev);
      var entry = {{
        src: s.rel,
        tile_size: [cfg.tw, cfg.th],
        col: c.col,
        row: c.row,
        category: "enm",
        name: "sample",
        act: "walk",
        dir: "d",
        frame: "01",
        sizes: [[cfg.tw, cfg.th]]
      }};
      if (cfg.margin) entry.margin = cfg.margin;
      if (cfg.spacing) entry.spacing = cfg.spacing;
      if (cfg.colorkey) entry.colorkey = cfg.colorkey;
      showSnippet(s.name + " (col=" + c.col + ", row=" + c.row + ")", entry);
    }});

    wrap.appendChild(stage);
    card.appendChild(wrap);
    body.appendChild(card);
  }});

  if (items.length > 0) {{
    var defaultLim = isGrouped ? 60 : 180;
    var lim = itemLimits[pack.id] || defaultLim;
    var slice = items.slice(0, lim);

    var grid = document.createElement("div");
    grid.className = "grid";
    slice.forEach(function(it) {{
      var card = document.createElement("div");
      card.className = "tile-card";
      var itemScale = it.w >= 32 ? Math.min(z, 3) : z;
      card.innerHTML =
        '<div class="thumb-box"><img src="' + it.url + '" style="width:' + (it.w * itemScale) + 'px;height:' + (it.h * itemScale) + 'px;" alt="' + it.name + '" /></div>' +
        '<div class="tile-name">' + it.name + '</div>' +
        '<div class="tile-dim">' + it.w + 'x' + it.h + '</div>';
      card.onclick = function() {{
        showSnippet(it.name, {{
          src: it.rel,
          category: "enm",
          name: it.name.slice(0, 20),
          act: "walk",
          dir: "d",
          frame: "01",
          sizes: [[it.w, it.h]]
        }});
      }};
      grid.appendChild(card);
    }});
    body.appendChild(grid);

    if (items.length > slice.length) {{
      var more = document.createElement("div");
      more.className = "more-bar";
      more.innerHTML = '<span>個別PNG ' + items.length + '件中 ' + slice.length + '件を表示中</span>';
      var btnMore = document.createElement("button");
      btnMore.textContent = "+120件もっと表示";
      btnMore.onclick = function() {{
        itemLimits[pack.id] = lim + 120;
        renderContent();
      }};
      var btnAll = document.createElement("button");
      btnAll.textContent = "すべて表示 (" + items.length + "件)";
      btnAll.onclick = function() {{
        itemLimits[pack.id] = items.length;
        renderContent();
      }};
      more.appendChild(btnMore);
      more.appendChild(btnAll);
      body.appendChild(more);
    }}
  }}

  sec.appendChild(body);
  return sec;
}}

function renderContent() {{
  var q = qEl.value.trim().toLowerCase();
  var z = parseInt(zoomEl.value, 10);
  contentEl.innerHTML = "";

  var targetPacks = [];
  var isGrouped = activeView.indexOf("group:") === 0;
  if (isGrouped) {{
    var grp = activeView.split(":")[1];
    targetPacks = PACKS.filter(function(p) {{ return p.groups.indexOf(grp) >= 0; }});
  }} else {{
    var one = PACKS.find(function(p) {{ return p.id === activePackId; }});
    if (one) targetPacks = [one];
  }}

  if (isGrouped && targetPacks.length > 1) {{
    var jbar = document.createElement("div");
    jbar.className = "jump-bar";
    targetPacks.forEach(function(p) {{
      var a = document.createElement("a");
      a.className = "jump-link";
      a.href = "#sec-" + p.id;
      a.textContent = p.title;
      jbar.appendChild(a);
    }});
    contentEl.appendChild(jbar);
  }}

  var shownCount = 0;
  targetPacks.forEach(function(p) {{
    var sec = renderPackSection(p, q, z, isGrouped);
    if (sec) {{
      contentEl.appendChild(sec);
      shownCount++;
    }}
  }});

  if (shownCount === 0) {{
    contentEl.innerHTML = '<p style="color:#9aa5be;">該当するファイルがありません。検索キーワードをクリアしてみてください。</p>';
  }}
}}

qEl.addEventListener("input", renderContent);
zoomEl.addEventListener("change", renderContent);
bgEl.addEventListener("change", function() {{
  document.body.classList.remove("bg-checker", "bg-black", "bg-blue", "bg-white");
  document.body.classList.add(bgEl.value);
}});

renderTopTabs();
renderSubTabs();
renderContent();
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(page)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build PoC grouped asset catalog.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--out", default="catalog.html")
    args = parser.parse_args()
    root = os.path.abspath(args.root)
    out_abs = os.path.abspath(args.out)
    out_dir = os.path.dirname(out_abs)
    packs = build_packs(root, out_dir)
    render_catalog_html(packs, out_abs)
    for g in ("8x8", "mono", "10x10", "12x12"):
        cnt = sum(1 for p in packs if g in p["groups"])
        print(f"  [Group {g:5s}] {cnt} packs")
    print(f"[Catalog] Generated {args.out}: {len(packs)} total packs")


if __name__ == "__main__":
    main()
