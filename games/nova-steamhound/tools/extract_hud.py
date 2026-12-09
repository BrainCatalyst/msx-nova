#!/usr/bin/env python3
"""
extract_hud.py - Extracts HUD tiles (white brick border, icons, fonts) from Image 2.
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

w, h, bpp, rows = load_png("/Users/tk/.gemini/antigravity/brain/5989667d-bd4b-489b-81c3-8ffeb63fddc9/.user_uploaded/media_1793762786546_278417b0.png")
ox, oy = 64, 48
scale = 2

def get_char(cx, cy):
    pat = []
    col = []
    for dy in range(8):
        py = oy + (cy * 8 + dy) * scale + scale // 2
        bval = 0
        fg = 1 # black
        for dx in range(8):
            px = ox + (cx * 8 + dx) * scale + scale // 2
            idx = px * bpp
            r, g, b = rows[py][idx:idx+3]
            if r > 50 or g > 50 or b > 50:
                bval |= (1 << (7 - dx))
                # Check color
                if r > 200 and g > 200 and b > 200:
                    fg = 0x0F # White
                elif r > 180 and g > 180 and b < 100:
                    fg = 0x0B # Yellow
                elif r > 180 and g < 100 and b < 100:
                    fg = 0x08 # Medium Red
                elif g > 150:
                    fg = 0x03 # Light Green
                elif b > 150:
                    fg = 0x07 # Cyan
        pat.append(bval)
        col.append(((fg << 4) | 0x01) if bval != 0 else 0x11)
    return pat, col

# 1. White Brick Wall pattern (from outer wall: cx=1, cy=0)
brick_pat, brick_col = get_char(1, 0)
print("White Brick Pattern:", ", ".join(f"0x{b:02X}" for b in brick_pat))

# 2. Player Life Icon (from cx=24, cy=7)
life_pat, life_col = get_char(24, 7)
print("Life Icon Pattern:", ", ".join(f"0x{b:02X}" for b in life_pat))

# 3. Yellow Brick Pattern (from inside wall: cx=5, cy=5)
ybrick_pat, ybrick_col = get_char(5, 5)
print("Yellow Brick Pattern:", ", ".join(f"0x{b:02X}" for b in ybrick_pat))

# 4. Chest Icon (from cx=2, cy=16)
chest_pat, chest_col = get_char(2, 16)
print("Chest Icon Pattern:", ", ".join(f"0x{b:02X}" for b in chest_pat))

# 5. Key Icon (from cx=5, cy=19)
key_pat, key_col = get_char(5, 19)
print("Key Icon Pattern:", ", ".join(f"0x{b:02X}" for b in key_pat))
