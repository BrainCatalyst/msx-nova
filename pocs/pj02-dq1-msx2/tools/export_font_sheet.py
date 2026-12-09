#!/usr/bin/env python3
"""
Export a visual 4x-scaled PNG contact sheet (with exact MSX2 SCREEN 5 drop-shadow rendering)
and a Markdown glyph code table for PJ02's 8x8 Japanese+ASCII font.
Outputs:
  - docs/dq1_font_sheet.png
  - docs/FONT_LIST.md
"""
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from gen_dq1_assets import CHAR_TO_CODE, GLYPHS, PALETTE

CODE_TO_CHAR = {v: k for k, v in CHAR_TO_CODE.items()}


def write_png(path, w, h, rgb_rows):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    for row in rgb_rows:
        raw.append(0)
        for r, g, b in row:
            raw.extend((r, g, b))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def render_font_sheet():
    font_path = os.path.join(ROOT, "assets", "dq1_font8x8.bin")
    data = open(font_path, "rb").read()
    assert len(data) == 256 * 8

    # Colors from DQ1 palette (scaled 0..7 -> 0..255)
    c_bg = tuple(int(v * 255 / 7) for v in PALETTE[1])      # (0, 0, 36)
    c_sh = tuple(int(v * 255 / 7) for v in PALETTE[2])      # (72, 72, 109)
    c_fg = tuple(int(v * 255 / 7) for v in PALETTE[3])      # (255, 255, 255)
    c_grid = (45, 55, 85)
    c_hdr = (255, 218, 36)

    scale = 4
    cell = 8 * scale + 4  # 36px per cell (32px glyph + 4px padding)
    cols, rows = 16, 16
    margin = 20
    img_w = margin * 2 + cols * cell
    img_h = margin * 2 + rows * cell

    buf = [[c_bg for _ in range(img_w)] for _ in range(img_h)]

    # Draw grid lines
    for r in range(rows + 1):
        y = margin + r * cell
        for x in range(margin, margin + cols * cell + 1):
            if 0 <= y < img_h and 0 <= x < img_w:
                buf[y][x] = c_grid
    for c in range(cols + 1):
        x = margin + c * cell
        for y in range(margin, margin + rows * cell + 1):
            if 0 <= y < img_h and 0 <= x < img_w:
                buf[y][x] = c_grid

    # Render all 256 glyphs with exact 1px bottom-right drop shadow (matching dq1_ui.asm!)
    for code in range(256):
        gr = code // 16
        gc = code % 16
        ox = margin + gc * cell + 2
        oy = margin + gr * cell + 2

        prev_row = 0
        for y in range(8):
            cur = data[code * 8 + y]
            sh = (prev_row >> 1) | (cur >> 1)
            prev_row = cur
            for x in range(8):
                mask = 0x80 >> x
                if cur & mask:
                    col = c_fg
                elif sh & mask:
                    col = c_sh
                else:
                    col = c_bg
                for sy in range(scale):
                    for sx in range(scale):
                        buf[oy + y * scale + sy][ox + x * scale + sx] = col

    out_png = os.path.join(ROOT, "docs", "dq1_font_sheet.png")
    write_png(out_png, img_w, img_h, buf)
    print(f"Generated visual font sheet ({img_w}x{img_h}) -> {out_png}")


def write_markdown_list():
    out_md = os.path.join(ROOT, "docs", "FONT_LIST.md")
    lines = [
        "# PJ02 日本語8×8フォント文字コード一覧（全256スロット）",
        "",
        "視覚プレビュー（4倍拡大・1pxドロップシャドウ付き）：`docs/dq1_font_sheet.png`",
        "",
        "| 上位\\下位 | `0` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `A` | `B` | `C` | `D` | `E` | `F` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for hi in range(16):
        row = [f"**`0x{hi:X}_`**"]
        for lo in range(16):
            code = (hi << 4) | lo
            if code == 0:
                row.append("`NUL`")
            elif code in CODE_TO_CHAR:
                ch = CODE_TO_CHAR[code]
                if ch == " ":
                    row.append("`SP`")
                elif ch == "|":
                    row.append("`\\|`")
                else:
                    row.append(ch)
            else:
                row.append("—")
        lines.append("| " + " | ".join(row) + " |")

    lines.extend([
        "",
        "## ブロック構成",
        "- `0x01..0x08`: 小文字カタカナ・句読点・記号（`ァ ィ ゥ ェ ォ ＆ 、 。`）",
        "- `0x20..0x5F`: 半角英数・記号（`SP ! .. 0-9 .. A-Z .. _`）",
        "- `0x60..0x92`: ひらがな清音・小文字・長音（`あ..ん っ ゃ ゅ ょ ー`）",
        "- `0x93..0xAC`: ひらがな濁音・半濁音（`が..ぼ ぱ..ぽ`）",
        "- `0xAD..0xDF`: カタカナ清音・小文字（`ア..ン ッ ャ ュ ョ`）",
        "- `0xE0..0xF8`: カタカナ濁音・半濁音（`ガ..ボ パ..ポ`）",
        "- `0xF9..0xFF`: UI記号（`「 」 ▼ ▶ ・ ！ ？`）",
    ])
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated font list markdown -> {out_md}")


if __name__ == "__main__":
    render_font_sheet()
    write_markdown_list()
