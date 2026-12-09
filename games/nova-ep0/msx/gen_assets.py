#!/usr/bin/env python3
"""Generates msx/src/assets.h from web/sprites.js."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPRITES_JS = ROOT / "web" / "sprites.js"
OUT_H = Path(__file__).resolve().parent / "src" / "assets.h"


def load_sprites():
    script = (
        f"import({json.dumps(str(SPRITES_JS))}).then(m => "
        "console.log(JSON.stringify({ UNIT_SPRITES: m.UNIT_SPRITES, BUST_SPRITES: m.BUST_SPRITES })));"
    )
    res = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def rows_to_sprite32(rows, match_char="#"):
    """MSX1 16x16 sprite order: TL(8), BL(8), TR(8), BR(8)."""
    out = [0] * 32
    for y in range(16):
        row = rows[y]
        left = 0
        right = 0
        for x in range(8):
            if row[x] == match_char:
                left |= 1 << (7 - x)
            if row[x + 8] == match_char:
                right |= 1 << (7 - x)
        if y < 8:
            out[y] = left
            out[16 + y] = right
        else:
            out[8 + (y - 8)] = left
            out[24 + (y - 8)] = right
    return out


def rows_to_bg_3x3_colored(rows, primary_col, name="SPR", only_primary=False):
    """Places a 16x16 multi-char pattern centered (+4, +4) inside 24x24 (3x3 tiles).
    Enforces MSX1 SCREEN 2 (8x1 px = max 2 colors: fg on Black, or fg+bg if no '.').
    Returns (pat72, col72)."""
    char_to_col = {
        ".": 1,           # COL_BLACK
        "#": primary_col, # Main color
        "2": 1 if only_primary else 15,          # COL_WHITE
        "3": 1 if only_primary else 11,          # COL_LYELLOW
    }
    canvas = [[1] * 24 for _ in range(24)]
    for y in range(16):
        row = rows[y]
        for x in range(16):
            canvas[y + 4][x + 4] = char_to_col.get(row[x], primary_col)

    pat_out = []
    col_out = []
    for ty in range(3):
        for tx in range(3):
            for py in range(8):
                seg = [canvas[ty * 8 + py][tx * 8 + px] for px in range(8)]
                uniq = sorted(set(seg))
                if len(uniq) > 2:
                    raise ValueError(
                        f"{name} tile({tx},{ty}) row {py} has >2 colors in 8x1px: {uniq}"
                    )
                if len(uniq) == 1:
                    c = uniq[0]
                    fg = primary_col if c == 1 else c
                    bg = 1
                    b = 0x00 if c == 1 else 0xFF
                else:
                    # 2 colors in this 8x1 segment
                    if 1 in uniq:
                        bg = 1
                        fg = [c for c in uniq if c != 1][0]
                    else:
                        bg = uniq[0]
                        fg = uniq[1]
                    b = 0
                    for px in range(8):
                        if seg[px] == fg:
                            b |= 1 << (7 - px)
                pat_out.append(b)
                col_out.append(((fg & 0x0F) << 4) | (bg & 0x0F))
    return pat_out, col_out


def fmt_c_array(name, data):
    hex_vals = ", ".join(f"0x{b:02X}" for b in data)
    return f"static const uint8_t {name}[{len(data)}] = {{ {hex_vals} }};"


def main():
    data = load_sprites()
    unit_sprites = data["UNIT_SPRITES"]
    bust_sprites = data["BUST_SPRITES"]

    lines = [
        "#ifndef ASSETS_H",
        "#define ASSETS_H",
        "#include <stdint.h>",
        "",
        "/* Auto-generated from web/sprites.js by gen_assets.py */",
        "",
    ]

    # 1. NORA (Summoner) 2-layer 16x16 sprite (Frame 0 & 1)
    for fi in range(3):
        lines.append(fmt_c_array(f"SPR_NORA_F{fi}_A", rows_to_sprite32(unit_sprites["summoner"]["frames"][fi], "#")))
        lines.append(fmt_c_array(f"SPR_NORA_F{fi}_B", rows_to_sprite32(unit_sprites["summoner"]["frames"][fi], "2")))

    # 2. Guardian Boss 2-layer 16x16 sprite (Frame 0)
    lines.append(fmt_c_array("SPR_GUARDIAN_A", rows_to_sprite32(unit_sprites["guardian"]["frames"][0], "#")))
    lines.append(fmt_c_array("SPR_GUARDIAN_B", rows_to_sprite32(unit_sprites["guardian"]["frames"][0], "2")))

    # 3. 16x16 Selection Cursor Sprite
    cursor_rows = [
        "####........####",
        "#..............#",
        "#..............#",
        "#..............#",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "#..............#",
        "#..............#",
        "#..............#",
        "####........####",
    ]
    lines.append(fmt_c_array("SPR_CURSOR", rows_to_sprite32(cursor_rows, "#")))
    lines.append("")

    # 4. Cool-color 3 Elemental Beasts (Bust 3x3 centered multi-color SCREEN 2 BG tiles)
    for key in ["wolf", "fenrir", "griffon", "pegasus", "basilisk", "hydra"]:
        spr = bust_sprites[key]
        pat, col = rows_to_bg_3x3_colored(spr["frames"][0], spr["colorA"], key)
        lines.append(fmt_c_array(f"BG_{key.upper()}", pat))
        lines.append(fmt_c_array(f"BG_{key.upper()}_COL", col))

    # 5. Warm-color Enemies (Zombie, Ghost, Gargoyle 3x3 centered BG tiles)
    imp_pat, _ = rows_to_bg_3x3_colored(unit_sprites["imp"]["frames"][0], 9, "imp", True)
    ghost_pat, _ = rows_to_bg_3x3_colored(unit_sprites["ghost"]["frames"][0], 10, "ghost", True)
    garg_pat, _ = rows_to_bg_3x3_colored(unit_sprites["gargoyle"]["frames"][0], 6, "gargoyle", True)
    lines.append(fmt_c_array("BG_IMP", imp_pat))
    lines.append(fmt_c_array("BG_GHOST", ghost_pat))
    lines.append(fmt_c_array("BG_GARGOYLE", garg_pat))

    # 6. NORA Layer A (BG) & Reaper Boss (Multi-color SCREEN 2 BG)
    nora_pat, _ = rows_to_bg_3x3_colored(unit_sprites["summoner"]["frames"][0], 2, "nora", True)
    guard_pat, guard_col = rows_to_bg_3x3_colored(unit_sprites["guardian"]["frames"][0], 8, "guardian", False)
    lines.append(fmt_c_array("BG_NORA", nora_pat))
    lines.append(fmt_c_array("BG_GUARDIAN", guard_pat))
    lines.append(fmt_c_array("BG_GUARDIAN_COL", guard_col))

    lines.append("")
    lines.append("#endif /* ASSETS_H */")

    OUT_H.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {OUT_H}")


if __name__ == "__main__":
    main()
