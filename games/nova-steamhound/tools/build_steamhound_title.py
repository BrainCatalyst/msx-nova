#!/usr/bin/env python3
"""
build_steamhound_title.py - Generate Comical MSX1 SCREEN 2 Title Screen for
ADVENTURES OF NOVA: MAGICAL BEAM
- Vibrant comical NOVA series logo ("ADVENTURES OF" + big chunky "NOVA" + "MAGICAL BEAM")
- Cute floating magic stars & sparkles
- Live animated NOVA (Green) & NORA (Red) sprites in title_update() flanking the mode selector
- Credits: (C)2026 BRAIN CATALYST / TAK.H / ALL RIGHTS RESERVED.
- MSX1 TMS9918A SCREEN 2 compliant (max 2 colors per 8x1 line)
- LZSS compressed src/data/title_data.c output
"""

import os
import sys
import struct
import subprocess

# TMS9918A 16-color RGB Palette
PALETTE = [
    (0, 0, 0),        # 0: Transparent
    (0, 0, 0),        # 1: Black
    (33, 200, 66),    # 2: Medium Green
    (94, 220, 120),   # 3: Light Green
    (84, 85, 237),    # 4: Dark Blue
    (125, 118, 252),  # 5: Light Blue
    (212, 82, 77),    # 6: Dark Red
    (66, 235, 245),   # 7: Cyan
    (252, 85, 84),    # 8: Medium Red
    (255, 121, 120),  # 9: Light Red
    (212, 193, 77),   # 10: Dark Yellow
    (230, 206, 128),  # 11: Light Yellow
    (33, 176, 59),    # 12: Dark Green
    (201, 91, 186),   # 13: Magenta
    (204, 204, 204),  # 14: Gray
    (255, 255, 255)   # 15: White
]

TRESURE_CHEST_FONT = {
    " ": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    "A": [0x7C, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xC6, 0x00],
    "B": [0xF8, 0xCC, 0xCC, 0xFC, 0xC6, 0xC6, 0xFC, 0x00],
    "C": [0x7C, 0xC6, 0xC0, 0xC0, 0xC6, 0xC6, 0x7C, 0x00],
    "D": [0xF8, 0xCC, 0xC6, 0xE6, 0xC6, 0xCC, 0xF8, 0x00],
    "E": [0xFE, 0xC0, 0xC0, 0xF8, 0xC0, 0xC0, 0xFE, 0x00],
    "F": [0xFE, 0xC0, 0xC0, 0xF8, 0xC0, 0xC0, 0xC0, 0x00],
    "G": [0x7C, 0xC6, 0xC0, 0xCE, 0xC6, 0xC6, 0x7C, 0x00],
    "H": [0xC6, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xC6, 0x00],
    "I": [0x3C, 0x18, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00],
    "K": [0xCC, 0xD8, 0xF0, 0xE0, 0xF0, 0xD8, 0xCE, 0x00],
    "L": [0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC6, 0xFE, 0x00],
    "M": [0xC6, 0xEE, 0xEE, 0xFE, 0xD6, 0xC6, 0xC6, 0x00],
    "N": [0xC6, 0xE6, 0xE6, 0xFE, 0xCE, 0xCE, 0xC6, 0x00],
    "O": [0x7C, 0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00],
    "P": [0xFC, 0xC6, 0xC6, 0xFC, 0xC0, 0xC0, 0xE0, 0x00],
    "R": [0xFC, 0xC6, 0xC6, 0xFC, 0xCC, 0xC6, 0xC6, 0x00],
    "S": [0x7C, 0xC6, 0xC0, 0x7C, 0x06, 0xC6, 0x7C, 0x00],
    "T": [0x7E, 0x5A, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00],
    "U": [0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00],
    "V": [0xC6, 0xC6, 0x44, 0x6C, 0x28, 0x38, 0x10, 0x00],
    "W": [0xC6, 0xC6, 0xC6, 0xD6, 0xFE, 0xEE, 0xC6, 0x00],
    "X": [0xC6, 0xC6, 0x6C, 0x38, 0x6C, 0xC6, 0xC6, 0x00],
    "Y": [0xC6, 0xC6, 0x6C, 0x38, 0x18, 0x18, 0x3C, 0x00],
    "Z": [0xFE, 0x06, 0x0C, 0x18, 0x30, 0x60, 0xFE, 0x00],
    "0": [0x7C, 0xC6, 0xCE, 0xD6, 0xE6, 0xC6, 0x7C, 0x00],
    "1": [0x18, 0x38, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00],
    "2": [0x7C, 0xC6, 0x06, 0x1C, 0x70, 0xC0, 0xFE, 0x00],
    "3": [0x7C, 0xC6, 0x06, 0x1C, 0x06, 0xC6, 0x7C, 0x00],
    "4": [0xC0, 0xCC, 0xCC, 0xCC, 0xFE, 0x0C, 0x0C, 0x00],
    "5": [0xFE, 0xC0, 0xFC, 0x06, 0xC6, 0xC6, 0x7C, 0x00],
    "6": [0x7C, 0xC6, 0xC0, 0xFC, 0xC6, 0xC6, 0x7C, 0x00],
    "-": [0x00, 0x00, 0x00, 0x7E, 0x7E, 0x00, 0x00, 0x00],
    ".": [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x00],
    "/": [0x06, 0x0C, 0x18, 0x30, 0x60, 0xC0, 0x80, 0x00],
    ":": [0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x00, 0x00],
    "(": [0x1C, 0x38, 0x70, 0x70, 0x70, 0x38, 0x1C, 0x00],
    ")": [0x70, 0x38, 0x1C, 0x1C, 0x1C, 0x38, 0x70, 0x00],
    "*": [0x18, 0x18, 0x7E, 0xFF, 0x7E, 0x18, 0x18, 0x00],
}

def create_title_canvas():
    w, h = 256, 192
    canvas = [[1 for _ in range(w)] for _ in range(h)] # Base: pure black (1)

    def draw_text(y_top, text, color=14):
        x_start = (256 - len(text) * 8) // 2
        for idx, ch in enumerate(text):
            glyph = TRESURE_CHEST_FONT.get(ch, TRESURE_CHEST_FONT[' '])
            cx = x_start + idx * 8
            for dy in range(8):
                row_bits = glyph[dy]
                py = y_top + dy
                if 0 <= py < 192:
                    for dx in range(8):
                        if row_bits & (1 << (7 - dx)):
                            canvas[py][cx + dx] = color

    def draw_big_pop_text(y_top, text, scale_x, scale_y, grad_colors, spacing=2):
        """Render bold 2x/3x comical arcade lettering with vertical scanline gradient (zero SCREEN 2 clash)."""
        char_w = 8 * scale_x
        total_w = len(text) * char_w + (len(text) - 1) * spacing
        x_start = (256 - total_w) // 2
        total_h = 7 * scale_y
        for idx, ch in enumerate(text):
            glyph = TRESURE_CHEST_FONT.get(ch, TRESURE_CHEST_FONT[' '])
            cx = x_start + idx * (char_w + spacing)
            for dy in range(7):
                row_bits = glyph[dy]
                for sy in range(scale_y):
                    py = y_top + dy * scale_y + sy
                    if not (0 <= py < 192):
                        continue
                    g_idx = min(len(grad_colors) - 1, ((dy * scale_y + sy) * len(grad_colors)) // total_h)
                    col = grad_colors[g_idx]
                    for dx in range(8):
                        if row_bits & (1 << (7 - dx)):
                            for sx in range(scale_x):
                                px = cx + dx * scale_x + sx
                                if 0 <= px < 256:
                                    canvas[py][px] = col

    def draw_sparkle(cx, cy, col):
        pts = [(0, -3), (0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (0, 3),
               (-3, 0), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 0),
               (-1, -1), (1, -1), (-1, 1), (1, 1)]
        for dx, dy in pts:
            px, py = cx + dx, cy + dy
            if 0 <= px < 256 and 0 <= py < 192:
                canvas[py][px] = col

    def draw_puff_cloud(cx, cy, col_top=15, col_bot=7):
        cloud = [
            "....####....",
            "..########..",
            ".##########.",
            "############",
            ".##########.",
            "..########..",
        ]
        for dy, row in enumerate(cloud):
            py = cy + dy
            c = col_top if dy < 3 else col_bot
            for dx, ch in enumerate(row):
                px = cx + dx
                if ch == '#' and 0 <= px < 256 and 0 <= py < 192:
                    canvas[py][px] = c

    # =========================================================================
    # 1. Zone 0 (Y=0..63): "* ADVENTURES OF *" + Giant Comical "NOVA"
    # =========================================================================
    draw_text(10, "* ADVENTURES OF *", color=11)

    # Giant chunky comical "NOVA" (scale 4x4 -> 32x28, tile-aligned spacing=8!)
    nova_grad = [15, 3, 3, 3, 2]
    draw_big_pop_text(24, "NOVA", scale_x=4, scale_y=4, grad_colors=nova_grad, spacing=8)

    # Playful twinkling stars flanking NOVA (aligned to 8px tile centers)
    draw_sparkle(20, 28, 11)
    draw_sparkle(236, 28, 11)
    draw_sparkle(20, 52, 7)
    draw_sparkle(236, 52, 7)

    # =========================================================================
    # 2. Zone 1 (Y=64..127): Chunky Pop "MAGICAL BEAM" (tile-aligned spacing=0!)
    # =========================================================================
    # 12 chars * 16px = 192px wide, starts at X=32 (exact 8px tile boundary -> high LZSS compression!)
    mb_grad = [11, 11, 9, 9, 13]
    draw_big_pop_text(72, "MAGICAL BEAM", scale_x=2, scale_y=3, grad_colors=mb_grad, spacing=0)

    # Cute magic sparkles & subtitle under MAGICAL BEAM
    draw_sparkle(28, 107, 15)
    draw_sparkle(228, 107, 15)
    draw_text(104, "* COMICAL ACTION *", color=7)

    # =========================================================================
    # 3. Zone 2 (Y=128..191): Leave Rows 16-17 (Y=128..143) empty for
    #    dynamic NOVA:NORMAL / NORA:HARD selector!
    # =========================================================================
    draw_text(152, "PUSH SPACE TO START", color=15)
    draw_text(168, "(C)2026 BRAIN CATALYST / TAK.H", color=14)
    draw_text(178, "ALL RIGHTS RESERVED.", color=14)

    return canvas

# =============================================================================
# MSX SCREEN 2 Color Clash Resolution (max 2 colors per 8x1 line)
# =============================================================================
def resolve_msx_color_clash(raw_canvas):
    h, w = 192, 256
    quantized = []
    clashes_fixed = 0

    for py in range(h):
        q_row = [1] * w
        for tx in range(32):
            span = raw_canvas[py][tx*8 : (tx+1)*8]
            colors = list(dict.fromkeys(span))
            if len(colors) <= 2:
                for dx in range(8):
                    q_row[tx*8 + dx] = span[dx]
            else:
                clashes_fixed += 1
                counts = {c: span.count(c) for c in colors}
                sorted_c = sorted(colors, key=lambda c: counts[c], reverse=True)
                c1, c2 = sorted_c[0], sorted_c[1]
                if 1 in colors and 1 not in (c1, c2):
                    c2 = 1
                for dx in range(8):
                    q_row[tx*8 + dx] = span[dx] if span[dx] in (c1, c2) else c1
        quantized.append(q_row)

    print(f"Color clash resolution: {clashes_fixed} lines resolved to <= 2 colors.")
    return quantized

def encode_tile_from_grid(grid, ty, tx):
    pat_bytes = []
    col_bytes = []
    for dy in range(8):
        py = ty * 8 + dy
        line_colors = grid[py][tx * 8 : (tx + 1) * 8]
        cset = list(dict.fromkeys(line_colors))
        if len(cset) == 1:
            pat_byte = 0x00
            col_byte = (cset[0] << 4) | cset[0]
        else:
            c1, c2 = cset[0], cset[1]
            if c1 == 1: fg, bg = c2, c1
            elif c2 == 1: fg, bg = c1, c2
            else: fg, bg = c1, c2
            pat_byte = 0
            for dx in range(8):
                if line_colors[dx] == fg:
                    pat_byte |= (1 << (7 - dx))
            col_byte = (fg << 4) | bg
        pat_bytes.append(pat_byte)
        col_bytes.append(col_byte)
    return (tuple(pat_bytes), tuple(col_bytes))

def lzss_compress(data):
    out = bytearray()
    in_len = len(data)
    out.extend(struct.pack("<H", in_len))
    idx = 0
    while idx < in_len:
        flag_byte_pos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if idx >= in_len:
                break
            best_offset = 0
            best_len = 0
            max_lookback = min(idx, 4095)
            for offset in range(1, max_lookback + 1):
                cur_len = 0
                while (idx + cur_len < in_len and
                       data[idx - offset + (cur_len % offset)] == data[idx + cur_len] and
                       cur_len < 18):
                    cur_len += 1
                if cur_len > best_len:
                    best_len = cur_len
                    best_offset = offset
                    if cur_len == 18:
                        break
            if best_len >= 3:
                flags |= (1 << bit)
                b1 = ((best_offset >> 4) & 0xF0) | ((best_len - 3) & 0x0F)
                b2 = best_offset & 0xFF
                out.append(b1)
                out.append(b2)
                idx += best_len
            else:
                out.append(data[idx])
                idx += 1
        out[flag_byte_pos] = flags
    return bytes(out)

def lzss_decompress(src):
    total_len = src[0] | (src[1] << 8)
    out = bytearray()
    idx = 2
    while len(out) < total_len and idx < len(src):
        flags = src[idx]
        idx += 1
        for bit in range(8):
            if len(out) >= total_len or idx >= len(src):
                break
            if flags & (1 << bit):
                b1 = src[idx]
                b2 = src[idx + 1]
                idx += 2
                offset = ((b1 & 0xF0) << 4) | b2
                length = (b1 & 0x0F) + 3
                for _ in range(length):
                    out.append(out[-offset])
            else:
                out.append(src[idx])
                idx += 1
    return bytes(out)

def main():
    print("Generating ADVENTURES OF NOVA: MAGICAL BEAM comical title screen...")
    raw_canvas = create_title_canvas()
    grid = resolve_msx_color_clash(raw_canvas)

    bmp_path = "dist/steamhound_title_preview.bmp"
    png_path = "dist/steamhound_title_preview.png"
    os.makedirs("dist", exist_ok=True)

    header = bytearray(54)
    header[0:2] = b'BM'
    struct.pack_into('<I', header, 2, 54 + 256 * 192 * 3)
    struct.pack_into('<I', header, 10, 54)
    struct.pack_into('<I', header, 14, 40)
    struct.pack_into('<i', header, 18, 256)
    struct.pack_into('<i', header, 22, -192)
    struct.pack_into('<H', header, 26, 1)
    struct.pack_into('<H', header, 28, 24)

    img_data = bytearray()
    for y in range(192):
        for x in range(256):
            c_idx = grid[y][x]
            r, g, b = PALETTE[c_idx]
            img_data.extend([b, g, r])

    with open(bmp_path, "wb") as f:
        f.write(header + img_data)

    subprocess.run(["sips", "-s", "format", "png", bmp_path, "--out", png_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Generated preview image: {png_path}")

    zone_tiles = [[] for _ in range(3)]
    zone_names = [[] for _ in range(3)]

    for ty in range(24):
        z = ty // 8
        for tx in range(32):
            tile_data = encode_tile_from_grid(grid, ty, tx)
            if tile_data not in zone_tiles[z]:
                if len(zone_tiles[z]) >= 256:
                    print(f"ERROR: Zone {z} exceeded 256 unique tiles!")
                    sys.exit(1)
                zone_tiles[z].append(tile_data)
            t_id = zone_tiles[z].index(tile_data)
            zone_names[z].append(t_id)

    print(f"Zone 0 unique tiles: {len(zone_tiles[0])} / 256")
    print(f"Zone 1 unique tiles: {len(zone_tiles[1])} / 256")
    print(f"Zone 2 unique tiles: {len(zone_tiles[2])} / 192 (0xC0..0xDF reserved for mode selector)")
    if len(zone_tiles[2]) >= 0xC0:
        print("ERROR: Zone 2 collided with 0xC0 mode selector glyphs!")
        sys.exit(1)

    for z in range(3):
        while len(zone_tiles[z]) < 32:
            zone_tiles[z].append(((0,)*8, (0x11,)*8))

    chunks_raw = []
    for z in range(3):
        tiles = zone_tiles[z]
        pat_list = bytearray()
        col_list = bytearray()
        for pat, col in tiles:
            pat_list.extend(pat)
            col_list.extend(col)
        pat_a = bytes(pat_list[:768])
        pat_b = bytes(pat_list[768:])
        col_a = bytes(col_list[:768])
        col_b = bytes(col_list[768:])
        chunks_raw.append((f"g_title_z{z}_pat_a", (z * 0x0800) + 0x0000, pat_a))
        chunks_raw.append((f"g_title_z{z}_pat_b", (z * 0x0800) + 0x0300, pat_b))
        chunks_raw.append((f"g_title_z{z}_col_a", 0x2000 + (z * 0x0800) + 0x0000, col_a))
        chunks_raw.append((f"g_title_z{z}_col_b", 0x2000 + (z * 0x0800) + 0x0300, col_b))

    all_names = bytes(zone_names[0] + zone_names[1] + zone_names[2])
    chunks_raw.append(("g_title_nt_lz", 0x1800, all_names))

    lines = [
        "/* Auto-generated LZSS-Compressed ADVENTURES OF NOVA: MAGICAL BEAM Title Screen */",
        "#include \"title_data.h\"",
        "#include \"../vdp.h\"",
        "#include \"../game.h\"",
        "#include \"graphics.h\"",
        "",
    ]

    for name, vram_addr, raw_data in chunks_raw:
        if not raw_data:
            comp = bytes([0, 0])
        else:
            comp = lzss_compress(raw_data)
            assert lzss_decompress(comp) == raw_data
        lines.append(f"static const uint8_t {name}[{len(comp)}] = {{")
        for i in range(0, len(comp), 16):
            row = ", ".join(f"0x{b:02X}" for b in comp[i:i+16])
            lines.append(f"    {row},")
        lines.append("};")
        lines.append("")

    lines.append("typedef struct {")
    lines.append("    uint16_t vram_addr;")
    lines.append("    const uint8_t *data;")
    lines.append("} TitleChunk;")
    lines.append("")
    lines.append("static const TitleChunk s_title_chunks[] = {")
    for name, vram_addr, raw_data in chunks_raw:
        if raw_data:
            lines.append(f"    {{ 0x{vram_addr:04X}, {name} }},")
    lines.append("};")
    lines.append("")
    lines.append("static uint8_t s_title_tick = 0;")
    lines.append("")
    lines.append("static void decompress_to_vram(uint16_t vram_addr, const uint8_t *src)")
    lines.append("{")
    lines.append("    uint16_t out = 0;")
    lines.append("    uint16_t total_len = src[0] | ((uint16_t)src[1] << 8);")
    lines.append("    if (total_len == 0) return;")
    lines.append("    src += 2;")
    lines.append("    while (out < total_len) {")
    lines.append("        uint8_t flags = *src++;")
    lines.append("        for (uint8_t bit = 0; bit < 8 && out < total_len; ++bit) {")
    lines.append("            if (flags & 1) {")
    lines.append("                uint8_t b1 = *src++;")
    lines.append("                uint8_t b2 = *src++;")
    lines.append("                uint16_t offset = ((uint16_t)(b1 & 0xF0) << 4) | b2;")
    lines.append("                uint8_t length = (b1 & 0x0F) + 3;")
    lines.append("                for (uint8_t k = 0; k < length; ++k) {")
    lines.append("                    g_screen_buf[out] = g_screen_buf[out - offset];")
    lines.append("                    out++;")
    lines.append("                }")
    lines.append("            } else {")
    lines.append("                g_screen_buf[out++] = *src++;")
    lines.append("            }")
    lines.append("            flags >>= 1;")
    lines.append("        }")
    lines.append("    }")
    lines.append("    vdp_write_data(vram_addr, g_screen_buf, total_len);")
    lines.append("}")
    lines.append("")
    lines.append("static void title_render_mascot_sprites(void)")
    lines.append("{")
    lines.append("    SpriteAttr sp[4];")
    lines.append("    uint8_t hop = ((s_title_tick >> 3) & 1) ? 3 : 0;")
    lines.append("    uint8_t idf = (s_title_tick >> 4) & 3;")
    lines.append("    uint8_t nova_y = (uint8_t)(127 - (!g_ctx.hard_mode ? hop : 0));")
    lines.append("    uint8_t nora_y = (uint8_t)(127 - (g_ctx.hard_mode ? hop : 0));")
    lines.append("    uint8_t nova_pat = (!g_ctx.hard_mode && hop) ? SPRITE_PAT_DOG_JUMP_R(2) : SPRITE_PAT_DOG_IDLE_R(idf);")
    lines.append("    uint8_t nova_acc = (!g_ctx.hard_mode && hop) ? SPRITE_PAT_ACC_JUMP_R_1 : ((idf == 3) ? SPRITE_PAT_ACC_IDLE_R_3 : SPRITE_PAT_DOG_ACCENT_R);")
    lines.append("    uint8_t nora_pat = (g_ctx.hard_mode && hop) ? SPRITE_PAT_DOG_JUMP_L(2) : SPRITE_PAT_DOG_IDLE_L(idf);")
    lines.append("    uint8_t nora_acc = (g_ctx.hard_mode && hop) ? SPRITE_PAT_ACC_JUMP_L_1 : ((idf == 3) ? SPRITE_PAT_ACC_IDLE_L_3 : SPRITE_PAT_DOG_ACCENT_L);")
    lines.append("")
    lines.append("    /* Left Mascot: NOVA (Light Green + White, facing Right) */")
    lines.append("    sp[0].x = 34; sp[0].y = nova_y; sp[0].pattern = nova_acc; sp[0].color = COLOR_WHITE;")
    lines.append("    sp[1].x = 34; sp[1].y = nova_y; sp[1].pattern = nova_pat; sp[1].color = COLOR_LIGHT_GREEN;")
    lines.append("    /* Right Mascot: NORA (Light Red + White, facing Left) */")
    lines.append("    sp[2].x = 206; sp[2].y = nora_y; sp[2].pattern = nora_acc; sp[2].color = COLOR_WHITE;")
    lines.append("    sp[3].x = 206; sp[3].y = nora_y; sp[3].pattern = nora_pat; sp[3].color = COLOR_LIGHT_RED;")
    lines.append("    vdp_update_sprites(sp, 4);")
    lines.append("}")
    lines.append("")
    lines.append("void title_show(void)")
    lines.append("{")
    lines.append("    s_title_tick = 0;")
    lines.append("    vdp_init_screen2();")
    lines.append("    for (uint8_t i = 0; i < sizeof(s_title_chunks)/sizeof(s_title_chunks[0]); ++i) {")
    lines.append("        decompress_to_vram(s_title_chunks[i].vram_addr, s_title_chunks[i].data);")
    lines.append("    }")
    lines.append("    graphics_load_sprites();")
    lines.append("    title_draw_mode(g_ctx.hard_mode);")
    lines.append("    title_render_mascot_sprites();")
    lines.append("    vdp_display_on();")
    lines.append("}")
    lines.append("")
    lines.append("void title_update(void)")
    lines.append("{")
    lines.append("    s_title_tick++;")
    lines.append("    title_render_mascot_sprites();")
    lines.append("}")
    lines.append("")

    with open("src/data/title_data.c", "w") as f:
        f.write("\n".join(lines))
    print("[OK] Successfully generated src/data/title_data.c!")

if __name__ == "__main__":
    main()
