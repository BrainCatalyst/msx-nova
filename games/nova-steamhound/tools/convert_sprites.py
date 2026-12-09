#!/usr/bin/env python3
"""
convert_sprites.py - Converts ROBODOG.png into MSX1 TMS9918A 16x16 sprite data.
"""

import zlib, struct

def extract_16x16_from_png(path):
    with open(path, "rb") as f:
        data = f.read()

    pos = 8
    idat = b""
    w = h = 0
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos+8])
        pos += 8
        cdata = data[pos:pos+length]
        pos += length + 4
        if ctype == b"IHDR":
            w, h = struct.unpack(">II", cdata[:8])
        elif ctype == b"IDAT":
            idat += cdata

    raw = zlib.decompress(idat)
    stride = w * 4 + 1
    pixels = []
    prev = bytearray(w * 4)
    for y in range(h):
        row = bytearray(raw[y*stride + 1 : (y+1)*stride])
        ftype = raw[y*stride]
        if ftype == 1:
            for x in range(4, len(row)): row[x] = (row[x] + row[x-4]) & 0xFF
        elif ftype == 2:
            for x in range(len(row)): row[x] = (row[x] + prev[x]) & 0xFF
        elif ftype == 3:
            for x in range(len(row)):
                left = row[x-4] if x >= 4 else 0
                row[x] = (row[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif ftype == 4:
            for x in range(len(row)):
                left = row[x-4] if x >= 4 else 0
                up = prev[x]
                ul = prev[x-4] if x >= 4 else 0
                p = left + up - ul
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
                pr = left if (pa <= pb and pa <= pc) else (up if pb <= pc else ul)
                row[x] = (row[x] + pr) & 0xFF
        prev = row
        pixels.append(row)

    grid = []
    for r in range(16):
        row = []
        cy = int((r + 0.5) * 63)
        for c in range(16):
            cx = int((c + 0.5) * 63)
            idx = cx * 4
            red, green, blue, alpha = pixels[cy][idx:idx+4]
            is_white = 1 if (red > 200 and green > 200 and blue > 200) else 0
            row.append(is_white)
        grid.append(row)
    return grid

def grid_to_tms9918(grid):
    """
    TMS9918 16x16 sprite data format (32 bytes):
    TL (rows 0-7, cols 0-7) -> 8 bytes
    BL (rows 8-15, cols 0-7) -> 8 bytes
    TR (rows 0-7, cols 8-15) -> 8 bytes
    BR (rows 8-15, cols 8-15) -> 8 bytes
    """
    bytes_tl = []
    bytes_bl = []
    bytes_tr = []
    bytes_br = []

    for r in range(8):
        # TL
        b = 0
        for c in range(8):
            if grid[r][c]: b |= (1 << (7 - c))
        bytes_tl.append(b)

        # TR
        b = 0
        for c in range(8, 16):
            if grid[r][c]: b |= (1 << (15 - c))
        bytes_tr.append(b)

    for r in range(8, 16):
        # BL
        b = 0
        for c in range(8):
            if grid[r][c]: b |= (1 << (7 - c))
        bytes_bl.append(b)

        # BR
        b = 0
        for c in range(8, 16):
            if grid[r][c]: b |= (1 << (15 - c))
        bytes_br.append(b)

    return bytes_tl + bytes_bl + bytes_tr + bytes_br

def flip_horizontal(grid):
    return [row[::-1] for row in grid]

dog_left = extract_16x16_from_png("ROBODOG.png")
dog_right = flip_horizontal(dog_left)

tms_left_body = grid_to_tms9918(dog_left)
tms_right_body = grid_to_tms9918(dog_right)

# Create Accent Layer for eye & collar:
# Dog Left eye was at r=5, c=6,7; collar at r=10, c=4,5,6,7; antenna dots at (2,14), (3,12)
accent_left = [[0]*16 for _ in range(16)]
accent_left[5][6] = 1
accent_left[5][7] = 1
accent_left[10][4] = 1
accent_left[10][5] = 1
accent_left[10][6] = 1
accent_left[10][7] = 1
# antenna dots on accent layer
accent_left[2][14] = 1
accent_left[3][12] = 1

accent_right = flip_horizontal(accent_left)
tms_left_accent = grid_to_tms9918(accent_left)
tms_right_accent = grid_to_tms9918(accent_right)

def fmt_hex(arr, name):
    lines = [f"/* {name} (32 bytes) */"]
    for i in range(0, len(arr), 8):
        chunk = ", ".join(f"0x{b:02X}" for b in arr[i:i+8])
        lines.append(f"    {chunk},")
    return "\n".join(lines)

print("// Generated Sprite Data for ROBODOG")
print(fmt_hex(tms_right_body, "ROBODOG BODY (Right)"))
print(fmt_hex(tms_right_accent, "ROBODOG ACCENT (Right)"))
print(fmt_hex(tms_left_body, "ROBODOG BODY (Left)"))
print(fmt_hex(tms_left_accent, "ROBODOG ACCENT (Left)"))
