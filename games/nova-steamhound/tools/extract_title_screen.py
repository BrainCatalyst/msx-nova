#!/usr/bin/env python3
"""
extract_title_screen.py - Extracts exact PCG tiles, colors, and layout for Title Screen.
"""

import zlib, struct

def load_png(path):
    with open(path, "rb") as f: data = f.read()
    pos = 8
    idat = b""
    while pos < len(data):
        l, t = struct.unpack(">I4s", data[pos:pos+8])
        pos += 8
        c = data[pos:pos+l]
        pos += l + 4
        if t == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT": idat += c
    raw = zlib.decompress(idat)
    bpp = 3 if ct == 2 else (4 if ct == 6 else 1)
    stride = w * bpp + 1
    rows = []
    prev = bytearray(w * bpp)
    for y in range(h):
        row = bytearray(raw[y*stride+1 : (y+1)*stride])
        ftype = raw[y*stride]
        if ftype == 1:
            for x in range(bpp, len(row)): row[x] = (row[x] + row[x-bpp]) & 0xFF
        elif ftype == 2:
            for x in range(len(row)): row[x] = (row[x] + prev[x]) & 0xFF
        elif ftype == 3:
            for x in range(len(row)):
                left = row[x-bpp] if x >= bpp else 0
                row[x] = (row[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif ftype == 4:
            for x in range(len(row)):
                left = row[x-bpp] if x >= bpp else 0
                up = prev[x]
                ul = prev[x-bpp] if x >= bpp else 0
                p = left + up - ul
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
                pr = left if (pa <= pb and pa <= pc) else (up if pb <= pc else ul)
                row[x] = (row[x] + pr) & 0xFF
        prev = row
        rows.append(row)
    return w, h, bpp, rows

w, h, bpp, rows = load_png("/Users/tk/.gemini/antigravity/brain/5989667d-bd4b-489b-81c3-8ffeb63fddc9/.user_uploaded/media_1793762776890_17ca6200.png")
scale = 3

# Extract unique tiles
tile_dict = {}
name_table = []
patterns = []
colors = []

# Empty tile is index 0
empty_pat = tuple([0]*8)
empty_col = tuple([0x11]*8)
tile_dict[(empty_pat, empty_col)] = 0
patterns.append(empty_pat)
colors.append(empty_col)

for cy in range(24):
    row_map = []
    for cx in range(32):
        t_pat = []
        t_col = []
        for dy in range(8):
            py = (cy * 8 + dy) * scale + scale // 2
            byte_val = 0
            fg_col = 1 # black
            for dx in range(8):
                px = (cx * 8 + dx) * scale + scale // 2
                idx = px * bpp
                r, g, b = rows[py][idx:idx+3]
                if r > 80 or g > 80:
                    byte_val |= (1 << (7 - dx))
                    if r > 200 and g > 200 and b > 200:
                        fg_col = 0x0F # White
                    else:
                        fg_col = 0x0A # Yellow (TMS9918 dark yellow)
            t_pat.append(byte_val)
            t_col.append(((fg_col << 4) | 0x01) if byte_val != 0 else 0x11)
        
        key = (tuple(t_pat), tuple(t_col))
        if key not in tile_dict:
            tile_dict[key] = len(patterns)
            patterns.append(key[0])
            colors.append(key[1])
        row_map.append(tile_dict[key])
    name_table.append(row_map)

print(f"Total unique tiles: {len(patterns)}")

with open("src/data/title_data.h", "w") as f:
    f.write("/* Auto-generated Title Screen Data */\n#ifndef TITLE_DATA_H\n#define TITLE_DATA_H\n\n#include <stdint.h>\n\n")
    f.write(f"#define TITLE_NUM_TILES {len(patterns)}\n\n")
    
    # Flat pattern array
    f.write("static const uint8_t g_title_patterns[] = {\n")
    for pat in patterns:
        f.write("    " + ", ".join(f"0x{b:02X}" for b in pat) + ",\n")
    f.write("};\n\n")

    # Flat color array
    f.write("static const uint8_t g_title_colors[] = {\n")
    for col in colors:
        f.write("    " + ", ".join(f"0x{b:02X}" for b in col) + ",\n")
    f.write("};\n\n")

    # Name table (768 bytes)
    f.write("static const uint8_t g_title_name_table[768] = {\n")
    for row in name_table:
        f.write("    " + ", ".join(f"0x{b:02X}" for b in row) + ",\n")
    f.write("};\n\n#endif\n")

print("Generated src/data/title_data.h successfully!")
