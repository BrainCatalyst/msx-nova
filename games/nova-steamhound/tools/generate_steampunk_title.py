#!/usr/bin/env python3
"""
generate_steampunk_title.py - Generate MSX1 SCREEN 2 Title Screen Data + Live Animations.
Strictly adheres to TMS9918A (SCREEN 2) specifications:
  - 256x192 resolution, 15-color palette
  - Max 2 colors (FG/BG) per 8x1 horizontal pixel line
  - Max 256 unique 8x8 tiles per 256x64 zone (3 zones)
  - Features:
      1. Crisp zero-clash steampunk ROBO DOG logo with all plate seams (継ぎ目) and 51 rivets intact
      2. Steampunk flanged pipe bridge connecting the top of B and O so Robo-Dog rolls across it naturally
      3. Multi-frame billowing smoke animation (煙が動く) + drifting smoke puff sprites
      4. Animated Robo-Dog (ロボドッグ) driving, braking, and wagging tail atop the ROBO logo & pipe bridge
      5. TRESURE CHEST custom bold 8x8 font for the bottom 3 text lines
"""

import math
import os
import sys
import zlib
import struct

USER_IMAGE_PATH = "/Users/tk/.gemini/antigravity/brain/4eb3bd56-bb22-4b10-9b99-a08af4b818fb/.user_uploaded/media_1793917471251_678afab1.jpg"
FALLBACK_IMAGE_PATH = "ROBODOG TITLE.png"
TMP_PNG_PATH = "/tmp/uploaded_user_title_msx1.png"

# Standard TMS9918A Palette (RGB)
MSX_PALETTE = [
    (0, 0, 0),        # 0: Transparent
    (0, 0, 0),        # 1: Black
    (33, 200, 66),    # 2: Medium Green
    (92, 237, 113),   # 3: Light Green
    (84, 85, 237),    # 4: Dark Blue
    (125, 118, 252),  # 5: Light Blue
    (212, 82, 77),    # 6: Dark Red
    (66, 235, 245),   # 7: Cyan
    (252, 85, 84),    # 8: Medium Red
    (255, 121, 120),  # 9: Light Red
    (212, 193, 84),   # 10: Dark Yellow
    (230, 206, 128),  # 11: Light Yellow
    (33, 176, 59),    # 12: Dark Green
    (201, 91, 186),   # 13: Magenta
    (204, 204, 204),  # 14: Gray
    (255, 255, 255)   # 15: White
]

# Robo-Dog 16x16 Sprite Bitmaps (from src/data/graphics.c) for preview rendering
DOG_IDLE_R0 = [
    0x00, 0x00, 0x41, 0x13, 0x0F, 0x0E, 0x0F, 0x0F,
    0x07, 0x07, 0x23, 0x33, 0x0E, 0x15, 0x15, 0x0E,
    0x00, 0x00, 0xE0, 0xF0, 0xF8, 0x3F, 0xE1, 0x01,
    0x83, 0xE6, 0xFC, 0xFC, 0x1C, 0x2A, 0x2A, 0x1C,
]
DOG_DRIVE_R1 = [
    0x00, 0x00, 0x01, 0x43, 0x2F, 0x0E, 0x0F, 0x0F,
    0x07, 0x07, 0x23, 0x33, 0x0E, 0x19, 0x13, 0x0E,
    0x00, 0x00, 0xE0, 0xF0, 0xF8, 0x3F, 0xE1, 0x01,
    0x83, 0xE6, 0xFC, 0xFC, 0x1C, 0x32, 0x26, 0x1C,
]
DOG_DRIVE_L1 = [
    0x00, 0x00, 0x07, 0x0F, 0x1F, 0xFC, 0x87, 0x80,
    0xC1, 0x67, 0x3F, 0x3F, 0x38, 0x4C, 0x64, 0x38,
    0x00, 0x00, 0x80, 0xC2, 0xF4, 0x70, 0xF0, 0xF0,
    0xE0, 0xE0, 0xC4, 0xCC, 0x70, 0x98, 0xC8, 0x70,
]

# Custom 16x16 Title Screen Extra Sprites (loaded at pattern index 136 = 34 * 4)
# 1. Robo-Dog Right-Facing Red Accent (antenna tip, visor eye, collar, wheel hubs)
DOG_ACC_R = [
    0x00, 0x00, 0x40, 0x00, 0x00, 0x01, 0x00, 0x00,
    0x07, 0x00, 0x00, 0x00, 0x00, 0x04, 0x04, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0xC0, 0x00, 0x00,
    0x80, 0x00, 0x00, 0x00, 0x00, 0x08, 0x08, 0x00,
]
# 2. Robo-Dog Left-Facing Red Accent
DOG_ACC_L = [
    0x00, 0x00, 0x00, 0x00, 0x00, 0x03, 0x00, 0x00,
    0x01, 0x00, 0x00, 0x00, 0x00, 0x10, 0x10, 0x00,
    0x00, 0x00, 0x02, 0x00, 0x00, 0x80, 0x00, 0x00,
    0xE0, 0x00, 0x00, 0x00, 0x00, 0x20, 0x20, 0x00,
]
# 3. Smoke Puff A (Full billowing steam puff)
SMOKE_PUFF_A = [
    0x00, 0x00, 0x03, 0x0F, 0x1F, 0x3F, 0x3F, 0x1F,
    0x0F, 0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0xC0, 0xF0, 0xF8, 0xFC, 0xFC, 0xF8,
    0xF0, 0xC0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
]
# 4. Smoke Puff B (Medium rising & separating puff)
SMOKE_PUFF_B = [
    0x00, 0x01, 0x07, 0x0F, 0x1F, 0x1F, 0x0E, 0x04,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x80, 0xE0, 0xF8, 0xFC, 0xF8, 0x70, 0x20,
    0x06, 0x06, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
]
# 5. Smoke Puff C (Wispy dissipating pufflets)
SMOKE_PUFF_C = [
    0x00, 0x03, 0x07, 0x07, 0x03, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0xC0, 0xE0, 0xC0, 0x00, 0x18, 0x3C, 0x18,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
]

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

def write_png(path, w, h, rows):
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw.extend(row)
    idat = zlib.compress(raw, 9)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    def chunk(t, c):
        crc = zlib.crc32(t + c) & 0xFFFFFFFF
        return struct.pack(">I", len(c)) + t + c + struct.pack(">I", crc)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)

def classify_rgb(r, gr, b, py, px):
    if py >= 152:
        return 14 if b > 95 else 1
    if r < 42 and gr < 42 and b < 52:
        return 1
    if r > 70 and r > gr + 25 and r > b + 15:
        return 6
    if r > 40 and r > gr + 20 and b < 45:
        return 1
    if ((py < 30 and 140 <= px <= 195) or (80 <= py <= 95 and 215 <= px <= 228)):
        if r > 205 and gr > 205 and b > 205:
            return 15
    is_gray_structure = (
        (py <= 38) or
        (px < 43) or
        (px > 221) or
        (105 <= py <= 121 and 58 <= px <= 70) or
        (105 <= py <= 120 and 201 <= px <= 214) or
        (py >= 140)
    )
    if not is_gray_structure:
        if b >= 52 and (b - r) >= 22 and (b - gr) >= 16 and r < 50 and gr < 58:
            return 4
        if b >= 62 and (b - gr) >= 22 and r < 80 and gr < 55:
            return 4
        if r < 76 and gr < 76:
            return 1
    is_detailed_metal = (
        (23 <= py <= 28 and 65 <= px <= 75) or      # top-left small T-valve
        (23 <= py <= 35 and 107 <= px <= 119) or    # top valve wheel
        (25 <= py <= 38 and 141 <= px <= 156) or    # smokestack & collar
        (107 <= py <= 120 and 37 <= px <= 50) or    # left valve wheel
        (105 <= py <= 121 and 56 <= px <= 70) or    # left D flange
        (105 <= py <= 120 and 201 <= px <= 214) or  # right G flange
        (107 <= py <= 120 and 214 <= px <= 226) or  # right valve wheel
        (138 <= py <= 151 and 146 <= px <= 160)     # bottom valve wheel
    )
    if is_detailed_metal:
        if r >= 50 or gr >= 50 or b >= 58:
            return 14
        return 1
    if r >= 72 or gr >= 72 or b >= 78:
        return 14
    return 1

def draw_sprite_16x16(canvas, sx, sy, pat32, color):
    for dy in range(16):
        py = sy + dy
        if not (0 <= py < 192):
            continue
        b_l = pat32[dy]
        b_r = pat32[dy + 16]
        for dx in range(8):
            if b_l & (1 << (7 - dx)):
                px = sx + dx
                if 0 <= px < 256:
                    canvas[py][px] = color
            if b_r & (1 << (7 - dx)):
                px = sx + 8 + dx
                if 0 <= px < 256:
                    canvas[py][px] = color

def main():
    if os.path.exists(USER_IMAGE_PATH):
        os.system(f"sips -s format png '{USER_IMAGE_PATH}' --out '{TMP_PNG_PATH}' >/dev/null 2>&1")
        input_png = TMP_PNG_PATH
    elif os.path.exists(FALLBACK_IMAGE_PATH):
        os.system(f"sips -s format png '{FALLBACK_IMAGE_PATH}' --out '{TMP_PNG_PATH}' >/dev/null 2>&1")
        input_png = TMP_PNG_PATH
    elif os.path.exists("tools/steampunk_source_v3.png"):
        input_png = "tools/steampunk_source_v3.png"
    else:
        print("Error: No source image found!")
        sys.exit(1)

    w, h, bpp, rows = load_png(input_png)
    print(f"Loaded source image: {w}x{h}, bpp={bpp}")

    img = []
    for py in range(192):
        sy = min(int(round(py * (h - 1) / 191.0)), h - 1)
        row = []
        for px in range(256):
            sx = min(int(round(px * (w - 1) / 255.0)), w - 1)
            r, gr, b = rows[sy][sx*3 : sx*3+3]
            row.append(classify_rgb(r, gr, b, py, px))
        img.append(row)

    # Clean up pressure gauge dial (py=83..93, px=215..228): remove red noise & sharpen needle
    for py in range(83, 93):
        for px in range(215, 228):
            if img[py][px] == 6:
                img[py][px] = 1
    img[89][220] = 1
    img[88][221] = 1
    img[87][222] = 1
    img[86][223] = 1

    # Ensure top-left small T-valve handle (py=24..27, px=66..74) is crisp
    if h == 764:
        for px in range(66, 75):
            sx = min(int(round(px * (w - 1) / 255.0)), w - 1)
            if rows[98][sx*3] > 70:
                img[24][px] = 14

    # Extract all 51 rivets before cleaning their dark shadow halos
    red_pts = {(px, py) for py in range(35, 145) for px in range(35, 225) if img[py][px] == 6}
    visited = set()
    rivets = []
    for pt in sorted(red_pts):
        if pt in visited: continue
        comp = []
        q = [pt]
        visited.add(pt)
        while q:
            cx, cy = q.pop()
            comp.append((cx, cy))
            for nx in range(cx-2, cx+3):
                for ny in range(cy-2, cy+3):
                    if (nx, ny) in red_pts and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        q.append((nx, ny))
        xs = [x for x, y in comp]
        ys = [y for x, y in comp]
        rivets.append((min(xs), max(xs), min(ys), max(ys), comp))

    # Erase rivets and their local 1-2px shadow halos to get clean blue plates first
    for x0, x1, y0, y1, comp in rivets:
        for py in range(y0-1, y1+3):
            for px in range(x0-1, x1+3):
                if (px, py) in red_pts:
                    img[py][px] = 4
                elif img[py][px] in (1, 14):
                    img[py][px] = 4

    # Clean isolated 1px gray specks inside blue letters
    for py in range(39, 139):
        for px in range(44, 221):
            if img[py][px] == 14:
                n4 = sum(1 for dy in (-1,0,1) for dx in (-1,0,1) if (dy!=0 or dx!=0) and img[py+dy][px+dx] == 4)
                if n4 >= 5:
                    img[py][px] = 4

    # Zero-clash vertical pipe & letter boundary alignments:
    # 1. Left edge of R (tx=5, x=40..47): ensure uniform left edge of R at x=44 from py=39..85
    for py in range(39, 86):
        for px in range(40, 44):
            img[py][px] = 1
        img[py][44] = 4

    # 2. Remove the vertical & bottom pipe that cuts down through R and loops under to O
    #    so the letter R is 100% clear and legible!
    #    - Restore R's top-inner hole (py=49..58, x=56..68) to pure Black (1)
    #    - Restore R's middle horizontal bar (py=59..66, x=55..70) to pure Blue (4) with a vertical plate seam at x=56
    #    - Restore R's bottom-inner gap between left stem and diagonal leg (py=67..85) to pure Black (1) / Blue leg (4)
    #    - Remove the bottom horizontal pipe (py=81..90, x=58..96) that ran under R to O
    for py in range(49, 59):
        for px in range(56, 70):
            if img[py][px] == 14:
                img[py][px] = 1
    for py in range(59, 67):
        for px in range(55, 72):
            img[py][px] = 4
        img[py][56] = 1  # Clean vertical plate seam between R's left stem and middle bar
    for py in range(67, 86):
        # Diagonal inner edge of R's right leg from py=67..85:
        leg_left = 68 + ((py - 67) * 5) // 18  # Smoothly slopes from x=68 at py=67 to x=73 at py=85
        for px in range(56, leg_left):
            img[py][px] = 1
        for px in range(leg_left, 76):
            if img[py][px] in (1, 14):
                img[py][px] = 4
    # Remove the pipe loop below R and between R's leg and O's bottom-left corner (py=78..91, x=56..98)
    for py in range(78, 92):
        for px in range(56, 99):
            if img[py][px] == 14:
                img[py][px] = 1
    # Restore clean bottom-right diagonal edge of R's leg (py=78..85) and bottom-left chamfer of first O (py=78..85)
    for py in range(78, 86):
        leg_right = 80 + (py - 78)  # slopes from x=80 at py=78 to x=87 at py=85
        for px in range(73, leg_right + 1):
            img[py][px] = 4
        for px in range(leg_right + 1, 91 + (py - 78)):
            img[py][px] = 1
        o_left = 91 + (py - 78)  # O's bottom-left 45-degree chamfer from x=91 (py=78) to x=98 (py=85)
        for px in range(o_left, 104):
            img[py][px] = 4
    # Remove the tiny leftover gray joint artifact at first O's bottom-right corner (py=79..84, x=122..130)
    for py in range(79, 85):
        for px in range(122, 131):
            if img[py][px] == 14:
                img[py][px] = 1

    # 3. Between R and first O (py=44..72): R right edge ends at x=79 (tx=9), vertical pipe at x=83..87 (tx=10), O starts cleanly in tx=11
    for py in range(44, 72):
        if 66 <= py <= 68:
            for px in range(76, 89):
                img[py][px] = 14
            for px in range(89, 91):
                if img[py][px] == 14:
                    img[py][px] = 1
        elif py == 69:
            for px in range(78, 86):
                img[py][px] = 14
            for px in range(86, 91):
                if img[py][px] == 14:
                    img[py][px] = 1
        else:
            for px in range(80, 84):
                if img[py][px] in (4, 14):
                    img[py][px] = 1
            if 44 <= py <= 65:
                for px in range(84, 89):
                    img[py][px] = 14
                img[py][89] = 1
                img[py][90] = 1

    # Ensure tx=11 (x=88..95) at py=42..65 has NO 3-color {1, 4, 14} clash where the vertical pipe's
    # right column (x=88) shares tx=11 with O's left blue edge:
    # For py=42..65, keep vertical pipe strictly at x=83..87 (tx=10, 5px wide) and shift the upper pipe
    # (py=33..43) smoothly to x=83..87 as well so the vertical pipe from y=33..68 is 100% straight!
    for py in range(33, 66):
        img[py][82] = 1
        for px in range(83, 88):
            img[py][px] = 14
        img[py][88] = 1
        if img[py][89] == 14:
            img[py][89] = 1
    # Smooth top-left outer corner of the pipe bend at py=30..32 into x=83..87:
    img[30][85] = 14
    img[31][84] = 14
    img[31][85] = 14
    img[32][83] = 14
    img[32][84] = 14

    # 4. Inside D (py=109..123): D left stem ends at x=83 (tx=10), x=84..87 is Black (1), vertical pipe at x=88..91 (tx=11)
    for py in range(109, 124):
        for px in range(84, 88):
            img[py][px] = 1
        if py <= 122:
            for px in range(88, 92):
                img[py][px] = 14

    # 5. Bottom-left chamfer of O in DOG meeting pipe (py=127..132, x=109..111)
    for py in range(127, 133):
        for px in (109, 110, 111):
            if img[py][px] in (4, 14):
                img[py][px] = 1

    # 6. Between O and G in DOG (py=102..126): O right edge ends at x=151 (tx=18), tx=19 (152..159) is [1,1,1,14,14,14,1,1], G starts at x=160 (tx=20)
    for py in range(102, 127):
        for px in range(152, 155):
            if img[py][px] == 4:
                img[py][px] = 1
        if 101 <= py <= 132:
            if img[py][160] == 1 and img[py][161] == 4:
                img[py][160] = 4
                img[py][159] = 1

    # 7. Inside G (py=112..126): G left stem ends at x=173 (tx=21), x=174..175 is Black (1), tx=22 (176..183) has pipe at 176..179 and Black at 180..183
    for py in range(112, 127):
        img[py][174] = 1
        img[py][175] = 1
        for px in range(176, 180):
            if any(img[py][x] == 14 for x in range(175, 180)):
                img[py][px] = 14
        for px in range(180, 184):
            if img[py][px] == 4 and py >= 116:
                img[py][px] = 1

    # 8. Second O inner right edge at y=55..72: end hole at x=207 so tx=26 (208..215) is 100% pure Blue (4)
    for py in range(55, 72):
        for px in range(208, 212):
            if img[py][px] == 1:
                img[py][px] = 4

    # =========================================================================
    # 9. Explicitly restore ALL 1px black steel plate seams (文字の継ぎ目)
    #    so every rivet pair visibly bolts two plates together across a seam!
    #    Each vertical seam sits in its own 8px tile column (tx) separate from
    #    its flanking rivets so seams NEVER clash with rivets!
    # =========================================================================
    # R:
    # - Horizontal seam across right lobe of R (py=64, x=71..81)
    for px in range(71, 82):
        if img[64][px] == 4: img[64][px] = 1
    # - Horizontal seam across left stem of R near bottom (py=76, x=44..55) or original R seams

    # First O (in ROBO):
    # - Top vertical seam at x=109 (tx=13) from py=39..49 (flanked by rivets in tx=12 at x=102..103 and tx=14 at x=114..115)
    for py in range(39, 50):
        img[py][109] = 1
    # - Bottom vertical seam at x=109 (tx=13) from py=74..85 (flanked by rivets in tx=12 at x=102..103 and tx=14 at x=114..115)
    for py in range(74, 86):
        img[py][109] = 1
    # - Left horizontal seam at py=64, x=91..101 (between upper-left and lower-left rivets)
    for px in range(91, 102):
        if img[64][px] == 4: img[64][px] = 1
    # - Right horizontal seam at py=64, x=121..130 (between upper-right and lower-right rivets)
    for px in range(121, 131):
        if img[64][px] == 4: img[64][px] = 1

    # B (in ROBO):
    # - Left vertical seam at x=132 (tx=16) from py=39..85 (between B's left stem and body rivets in tx=15 & tx=17)
    for py in range(39, 86):
        if img[py][132] == 4: img[py][132] = 1
    # - Top-middle vertical seam at x=155 (tx=19) from py=39..48 (right of top-middle rivet in tx=18)
    for py in range(39, 49):
        if img[py][155] == 4: img[py][155] = 1
    # - Bottom-middle vertical seam at x=155 (tx=19) from py=75..85 (right of bottom-middle rivet in tx=18)
    for py in range(75, 86):
        if img[py][155] == 4: img[py][155] = 1
    # - Right horizontal seam at py=64, x=165..182 (between upper-right and lower-right lobes of B)
    for px in range(165, 183):
        if img[64][px] == 4: img[64][px] = 1

    # Second O (in ROBO):
    # - Top vertical seam at x=202 (tx=25) from py=39..49 (flanked by rivets in tx=24 and tx=26)
    for py in range(39, 50):
        img[py][202] = 1
    # - Bottom vertical seam at x=202 (tx=25) from py=74..85 (flanked by rivets in tx=24 and tx=26)
    for py in range(74, 86):
        img[py][202] = 1
    # - Left horizontal seam at py=64, x=184..195
    for px in range(184, 196):
        if img[64][px] == 4: img[64][px] = 1
    # - Right horizontal seam at py=64, x=208..221
    for px in range(208, 222):
        if img[64][px] == 4: img[64][px] = 1

    # D (in DOG):
    # - Top & bottom vertical seam at x=84 (tx=10) from py=95..109 and py=125..139 (flanked by rivets in tx=9 and tx=11)
    for py in range(95, 110):
        img[py][84] = 1
    for py in range(125, 140):
        img[py][84] = 1
    # - Right-middle horizontal seam across D's curved lobe at py=119, x=98..108
    for px in range(98, 109):
        if img[119][px] == 4: img[119][px] = 1

    # O (in DOG):
    # - Top vertical seam at x=132 (tx=16) from py=95..106 (flanked by rivets in tx=15 at x=126..127 and tx=17 at x=136..137)
    for py in range(95, 107):
        img[py][132] = 1
    # - Bottom vertical seam at x=132 (tx=16) from py=128..139 (flanked by rivets in tx=15 at x=126..127 and tx=17 at x=136..137)
    for py in range(128, 140):
        img[py][132] = 1
    # - Left horizontal seam at py=119, x=111..122
    for px in range(111, 123):
        if img[119][px] == 4: img[119][px] = 1
    # - Right horizontal seam at py=119, x=141..151
    for px in range(141, 152):
        if img[119][px] == 4: img[119][px] = 1

    # G (in DOG):
    # - Upper-left horizontal seam at py=113, x=160..173
    for px in range(160, 174):
        if img[113][px] == 4: img[113][px] = 1
    # - Lower-left horizontal seam at py=124, x=160..173
    for px in range(160, 174):
        if img[124][px] == 4: img[124][px] = 1
    # - Inner horizontal bar vertical seam at x=184 (tx=23) from py=116..125 (with bar rivet at x=187..188)
    for py in range(116, 126):
        img[py][184] = 1

    # =========================================================================
    # 10. Steampunk Flanged Pipe Bridge connecting the top of B and O
    #     in tx=22..23 (x=176..191, py=38..42), bolting cleanly into B (tx=21)
    #     and O (tx=24, x=192..199) with ZERO 8x1 color clashes!
    # =========================================================================
    # Extend B's top-right plate in tx=21 (x=168..175) and O's top-left plate in tx=24 (x=192..199)
    # so the flanged pipe bridge in tx=22..23 (x=176..191) connects flush at both ends!
    for px in range(168, 176):
        img[38][px] = 1
    for py in range(39, 44):
        for px in range(168, 176):
            img[py][px] = 4

    for px in range(192, 202):
        img[38][px] = 1
    for py in range(39, 46):
        for px in range(192, 202):
            if px != 202:
                img[py][px] = 4

    # Draw the flanged pipe bridge in tx=22 (176..183) and tx=23 (184..191):
    # py=38: top highlight/rim of flanges (x=177..178, 189..190) and pipe (x=180..187)
    for py in range(38, 42):
        img[py][176] = 1   # Black seam between B (x=175) and left flange
        img[py][177] = 14  # Left flange collar (Gray)
        img[py][178] = 14
        img[py][179] = 1   # Collar groove
        for px in range(180, 188):
            img[py][px] = 14  # Horizontal pipe bridge (Gray)
        img[py][188] = 1   # Collar groove
        img[py][189] = 14  # Right flange collar (Gray)
        img[py][190] = 14
        img[py][191] = 1   # Black seam between right flange and O (x=192)

    # py=42: bottom of left/right flanges + T-joint down to lower B-O pipe at x=183..186
    img[42][176] = 1
    img[42][177] = 14
    img[42][178] = 14
    for px in range(179, 189):
        img[42][px] = 1
    img[42][189] = 14
    img[42][190] = 14
    img[42][191] = 1

    # py=43..46: close flange bottoms in tx=22/23 and run vertical T-support pipe in tx=23 (x=184..187)
    for py in range(43, 47):
        for px in range(176, 184):
            if img[py][px] == 14:
                img[py][px] = 1
        img[py][184] = 1
        img[py][185] = 14
        img[py][186] = 14
        img[py][187] = 14
        img[py][188] = 1
        for px in range(189, 192):
            img[py][px] = 1

    # =========================================================================
    # 10b. Restore crisp 4-spoke circular valve wheels on ALL FOUR valves:
    #      top (x=107..119, py=24..36), left (x=37..49, py=108..120),
    #      right (x=214..226, py=107..119), and bottom (x=150..162, py=139..151)
    # =========================================================================
    valve_wheel_13x13 = [
        "....#####....", # dy=0: top rim
        "..###.#.###..", # dy=1: upper rim arc + spoke
        ".##...#...##.", # dy=2: upper quadrant + vertical spoke
        ".#....#....#.", # dy=3: upper quadrant + vertical spoke
        "##...###...##", # dy=4: left/right rim + center hub top
        "#....###....#", # dy=5: left/right rim + center hub
        "#############", # dy=6: full horizontal spoke + center hub
        "#....###....#", # dy=7: left/right rim + center hub
        "##...###...##", # dy=8: left/right rim + center hub bottom
        ".#....#....#.", # dy=9: lower quadrant + vertical spoke
        ".##...#...##.", # dy=10: lower quadrant + vertical spoke
        "..###.#.###..", # dy=11: lower rim arc + spoke
        "....#####....", # dy=12: bottom rim
    ]
    # 1) Top Valve Wheel (centered at x=113, py=30, on horizontal pipe py=29..32):
    for dy, pat_str in enumerate(valve_wheel_13x13):
        py = 24 + dy
        for dx, ch in enumerate(pat_str):
            img[py][107 + dx] = 14 if ch == "#" else 1
    for py in range(25, 36):
        img[py][106] = 1
        img[py][120] = 1

    # 2) Left Valve Wheel (centered at x=43, py=114, on horizontal pipe py=111..117):
    for px in range(37, 50):
        img[107][px] = 1
        img[121][px] = 1
    for dy, pat_str in enumerate(valve_wheel_13x13):
        py = 108 + dy
        for dx, ch in enumerate(pat_str):
            img[py][37 + dx] = 14 if ch == "#" else 1
    for py in range(109, 120):
        img[py][36] = 1
        img[py][50] = 1
        img[py][51] = 1

    # 3) Right-side Valve Wheel (centered at x=220, py=113, on vertical pipe x=219..223):
    for px in range(214, 227):
        img[106][px] = 1
        img[120][px] = 1
    for dy, pat_str in enumerate(valve_wheel_13x13):
        py = 107 + dy
        for dx, ch in enumerate(pat_str):
            img[py][214 + dx] = 14 if ch == "#" else 1
    for py in range(111, 115):
        img[py][211] = 14
        img[py][212] = 14
        img[py][213] = 1

    # 4) Bottom-center Valve Wheel (centered at x=156, py=145, on horizontal pipe py=143..147):
    for dy, pat_str in enumerate(valve_wheel_13x13):
        py = 139 + dy
        for dx, ch in enumerate(pat_str):
            img[py][150 + dx] = 14 if ch == "#" else 1
    for py in range(140, 151):
        img[py][149] = 1
        img[py][163] = 1
        img[py][164] = 1

    # =========================================================================
    # 11. Place all 51 clean 2x2 red rivets (NO rust drips!) in clash-free columns
    # =========================================================================
    for idx, (x0, x1, y0, y1, comp) in enumerate(rivets):
        cx = (x0 + x1) // 2
        # Adjust specific rivets that flank vertical seams so each rivet and vertical seam sit in separate 8px tile columns:
        if 105 <= x0 <= 109 and y0 <= 45:
            # Top-left rivet of first O -> place in tx=12 (x=102..103) left of seam at x=109 (tx=13)
            x0, cx = 102, 102
        elif 105 <= x0 <= 109 and 78 <= y0 <= 84:
            # Bottom-left rivet of first O -> place in tx=12 (x=102..103) left of seam at x=109 (tx=13)
            x0, cx = 102, 102
        elif 126 <= x0 <= 131 and 95 <= y0 <= 102:
            # Top-left rivet of O in DOG -> place in tx=15 (x=126..127) left of seam at x=132 (tx=16)
            x0, cx = 126, 126
            for py in range(y0, y0+2):
                for px in range(120, 128): img[py][px] = 4
        elif 126 <= x0 <= 131 and 133 <= y0 <= 138:
            # Bottom-left rivet of O in DOG -> place in tx=15 (x=126..127) left of seam at x=132 (tx=16)
            x0, cx = 126, 126
            for py in range(y0, y0+2):
                for px in range(120, 128): img[py][px] = 4
        elif x0 >= 203 and y0 <= 44:
            # Top-right rivet of second O -> place in tx=26 (x=208..209) right of seam at x=202 (tx=25)
            y0, x0, cx = 43, 208, 209
        elif 195 <= x0 <= 200 and y0 <= 44:
            # Top-left rivet of second O -> place at y=43..44, x=197..198 (tx=24) below the new pipe bridge flange
            y0, x0, cx = 43, 197, 197
        elif 181 <= x0 <= 185 and 117 <= y0 <= 120:
            # Rivet on G's inner bar -> place at x=187..188 (tx=23) right of bar seam at x=184
            x0, cx = 187, 187

        candidates = [cx // 8, x0 // 8, x1 // 8, (x0 - 3) // 8, (x1 + 3) // 8]
        chosen_tx = None
        for tx in candidates:
            if 5 <= tx <= 27:
                if all(img[py][tx*8+dx] in (4, 6) for py in range(y0, y0+2) for dx in range(8)):
                    chosen_tx = tx
                    break
        if chosen_tx is None:
            chosen_tx = cx // 8

        rx = max(chosen_tx * 8, min(chosen_tx * 8 + 6, x0))
        for py in range(y0, y0 + 2):
            img[py][rx] = 6
            img[py][rx + 1] = 6

    # Wait: for the rivet on G's inner bar (x=187..188, y=118..119 in tx=23), tx=23 also has the vertical seam at x=184!
    # Put G's inner bar vertical seam at x=183 (tx=22) so tx=23 (184..191) is 100% pure Blue + Red rivet!
    for py in range(116, 126):
        img[py][183] = 1
        if img[py][184] == 1:
            img[py][184] = 4

    # Intelligent 8x1 MSX1 SCREEN 2 Line Quantizer (max 2 colors per 8x1 line)
    quantized256 = []
    for py in range(192):
        q_row = [1] * 256
        for tx in range(32):
            line = img[py][tx*8 : (tx+1)*8]
            cset = list(dict.fromkeys(line))
            if len(cset) <= 2:
                for dx in range(8):
                    q_row[tx*8+dx] = line[dx]
                continue
            if 6 in cset:
                if 1 in cset:
                    for dx in range(8):
                        q_row[tx*8+dx] = 1 if line[dx] == 1 else 4
                else:
                    for dx in range(8):
                        q_row[tx*8+dx] = 6 if line[dx] == 6 else 4
                continue
            if 15 in cset and 14 in cset and 1 in cset:
                if 80 <= py <= 95:
                    for dx in range(8):
                        q_row[tx*8+dx] = 15 if line[dx] in (14, 15) else 1
                else:
                    if line.count(1) == 1:
                        for dx in range(8):
                            q_row[tx*8+dx] = 15 if line[dx] == 15 else 14
                    else:
                        fg = 15 if line.count(15) >= line.count(14) else 14
                        for dx in range(8):
                            q_row[tx*8+dx] = 1 if line[dx] == 1 else fg
                continue
            if 1 in cset and 4 in cset and 14 in cset:
                cnt1 = line.count(1)
                cnt4 = line.count(4)
                cnt14 = line.count(14)
                if cnt4 >= 3 and cnt14 >= 3 and cnt1 == 1:
                    for dx in range(8):
                        q_row[tx*8+dx] = 14 if line[dx] == 14 else 4
                    continue
                if cnt14 >= cnt4:
                    for dx in range(8):
                        q_row[tx*8+dx] = 14 if line[dx] == 14 else 1
                else:
                    for dx in range(8):
                        q_row[tx*8+dx] = 4 if line[dx] == 4 else 1
                continue
            c1, c2 = cset[0], cset[1]
            for dx in range(8):
                q_row[tx*8+dx] = line[dx] if line[dx] in (c1, c2) else c1
        quantized256.append(q_row)

    # Replace bottom text region (py >= 152) with clean TRESURE CHEST 8x8 custom font
    TRESURE_CHEST_FONT = {
        " ": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        "A": [0x7C, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xC6, 0x00],
        "B": [0xF8, 0xCC, 0xCC, 0xFC, 0xC6, 0xC6, 0xFC, 0x00],
        "C": [0x7C, 0xC6, 0xC0, 0xC0, 0xC6, 0xC6, 0x7C, 0x00],
        "D": [0xF8, 0xCC, 0xC6, 0xE6, 0xC6, 0xCC, 0xF8, 0x00],
        "E": [0xFE, 0xC0, 0xC0, 0xF8, 0xC0, 0xC0, 0xFE, 0x00],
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
        "X": [0xC6, 0xC6, 0x6C, 0x38, 0x6C, 0xC6, 0xC6, 0x00],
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
        "©": [0x38, 0x54, 0x92, 0x9A, 0x82, 0x44, 0x38, 0x00],
    }

    for py in range(152, 192):
        for px in range(256):
            quantized256[py][px] = 1

    def draw_tresure_chest_text(y_top, text, color=14):
        x_start = (256 - len(text) * 8) // 2
        for idx, ch in enumerate(text):
            glyph = TRESURE_CHEST_FONT[ch]
            cx = x_start + idx * 8
            for dy in range(8):
                row_bits = glyph[dy]
                py = y_top + dy
                if 0 <= py < 192:
                    for dx in range(8):
                        if row_bits & (1 << (7 - dx)):
                            quantized256[py][cx + dx] = color

    draw_tresure_chest_text(155, "PUSH SPACE TO START", color=14)
    draw_tresure_chest_text(169, "(C) 2025-2026 MSX-MAGAZINE.COM", color=14)
    draw_tresure_chest_text(179, "TAK.H. / ALL RIGHTS RESERVED.", color=14)

    # Generate 4-frame animated smoke plume (ty=0..3, tx=17..24 in Zone 0)
    base_smoke = [[quantized256[py][px] for px in range(256)] for py in range(32)]

    def make_smoke_frame(f):
        frame = [row[:] for row in base_smoke]
        if f == 0:
            return frame
        for py in range(0, 26):
            for px in range(136, 200):
                frame[py][px] = 1
        for py in range(1, 26):
            anchor = min(1.0, (25 - py) / 4.0)
            phase = (py * 0.55) + (f * math.pi / 2.0)
            dx_shift = int(round(anchor * 1.6 * math.sin(phase)))
            dy_shift = int(round(anchor * 0.9 * math.cos(phase)))
            src_y = max(1, min(25, py + dy_shift))
            for px in range(138, 187):
                src_x = px - dx_shift
                if 138 <= src_x <= 186:
                    c = base_smoke[src_y][src_x]
                    if src_x >= 187 and src_y <= 8:
                        c = 1
                    frame[py][px] = c
        for py in (24, 25):
            for px in range(142, 156):
                frame[py][px] = base_smoke[py][px]
            if f in (1, 2) and py == 24:
                frame[24][143] = 15
                frame[24][154] = 14
        for py in range(1, 10):
            for px in range(186, 198):
                frame[py][px] = 1
        if f == 1:
            for dy in range(2):
                for dx in range(2):
                    frame[4+dy][190+dx] = 15 if dy == 0 else 14
                    frame[7+dy][185+dx] = 15
        elif f == 2:
            frame[3][192] = 14
            frame[3][193] = 14
            frame[4][192] = 14
            for dy in range(2):
                for dx in range(2):
                    frame[6+dy][186+dx] = 15
        elif f == 3:
            frame[2][194] = 14
            for dy in range(2):
                for dx in range(2):
                    frame[5+dy][187+dx] = 15
        for py in range(0, 26):
            for tx in range(17, 25):
                line = frame[py][tx*8:(tx+1)*8]
                cset = list(dict.fromkeys(line))
                if len(cset) > 2:
                    if line.count(1) == 1:
                        for dx in range(8):
                            frame[py][tx*8+dx] = 15 if line[dx] == 15 else 14
                    else:
                        fg = 15 if line.count(15) >= line.count(14) else 14
                        for dx in range(8):
                            frame[py][tx*8+dx] = 1 if line[dx] == 1 else fg
        return frame

    smoke_frames_px = [make_smoke_frame(f) for f in range(4)]

    # Save 256x192 1x MSX1 source PNG
    source_rows = []
    for py in range(192):
        s_row = bytearray()
        for px in range(256):
            s_row.extend(MSX_PALETTE[quantized256[py][px]])
        source_rows.append(s_row)
    write_png("tools/steampunk_source_v3.png", 256, 192, source_rows)

    def encode_tile_from_grid(grid, ty, tx):
        pat_bytes = []
        col_bytes = []
        for dy in range(8):
            y = ty * 8 + dy
            line_colors = [grid[y][tx*8 + dx] for dx in range(8)]
            c_set = list(dict.fromkeys(line_colors))
            if len(c_set) == 1:
                fg = c_set[0]
                bg = 1
                pat_byte = 0xFF if fg != 1 else 0x00
                col_byte = (fg << 4) | bg
            else:
                c1, c2 = c_set[0], c_set[1]
                if c1 == 1:
                    bg, fg = c1, c2
                else:
                    fg, bg = c1, c2
                pat_byte = 0
                for dx in range(8):
                    if line_colors[dx] == fg:
                        pat_byte |= (1 << (7 - dx))
                col_byte = (fg << 4) | bg
            pat_bytes.append(pat_byte)
            col_bytes.append(col_byte)
        return (tuple(pat_bytes), tuple(col_bytes))

    # Process into MSX SCREEN 2 zones (3 zones of 256x64)
    zone_tiles = []
    zone_names = []
    smoke_anim_name_tables = [[] for _ in range(4)]

    for zone in range(3):
        tile_dict = {}
        tiles = []
        names = []

        empty_pat = tuple([0] * 8)
        empty_col = tuple([0x11] * 8)
        tile_dict[(empty_pat, empty_col)] = 0
        tiles.append((empty_pat, empty_col))

        for ty in range(zone * 8, (zone + 1) * 8):
            for tx in range(32):
                key = encode_tile_from_grid(quantized256, ty, tx)
                if key not in tile_dict:
                    tile_idx = len(tiles)
                    tile_dict[key] = tile_idx
                    tiles.append(key)
                names.append(tile_dict[key])

        if zone == 0:
            for f in range(4):
                for ty in range(0, 4):
                    for tx in range(17, 25):
                        key = encode_tile_from_grid(smoke_frames_px[f], ty, tx)
                        if key not in tile_dict:
                            tile_idx = len(tiles)
                            tile_dict[key] = tile_idx
                            tiles.append(key)
                        smoke_anim_name_tables[f].append(tile_dict[key])

        zone_tiles.append(tiles)
        zone_names.append(names)
        print(f"Zone {zone}: {len(tiles)} unique 8x8 tiles (limit 256)")
        if len(tiles) > 256:
            print(f"ERROR: Zone {zone} exceeded 256 unique tiles!")
            sys.exit(1)

    extra_sprites = (
        DOG_ACC_R +
        DOG_ACC_L +
        SMOKE_PUFF_A +
        SMOKE_PUFF_B +
        SMOKE_PUFF_C
    )

    # Write src/data/title_data.c
    with open("src/data/title_data.c", "w") as f:
        f.write("/* Auto-generated Steampunk ROBO-DOG Title Screen Data & Animations */\n")
        f.write("#include \"title_data.h\"\n#include \"graphics.h\"\n#include \"../vdp.h\"\n#include \"../game.h\"\n#include \"../ui.h\"\n\n")

        for z in range(3):
            tiles = zone_tiles[z]
            pat_list = []
            col_list = []
            for pat, col in tiles:
                pat_list.extend(pat)
                col_list.extend(col)

            f.write(f"const uint8_t g_title_pat_zone{z}[{len(pat_list)}] = {{\n")
            for i in range(0, len(pat_list), 16):
                chunk = ", ".join(f"0x{b:02X}" for b in pat_list[i:i+16])
                f.write(f"    {chunk},\n")
            f.write("};\n\n")

            f.write(f"const uint8_t g_title_col_zone{z}[{len(col_list)}] = {{\n")
            for i in range(0, len(col_list), 16):
                chunk = ", ".join(f"0x{b:02X}" for b in col_list[i:i+16])
                f.write(f"    {chunk},\n")
            f.write("};\n\n")

        f.write("const uint8_t g_title_name_table[768] = {\n")
        all_names = zone_names[0] + zone_names[1] + zone_names[2]
        for row in range(24):
            chunk = ", ".join(f"0x{b:02X}" for b in all_names[row*32 : (row+1)*32])
            f.write(f"    {chunk},\n")
        f.write("};\n\n")

        f.write("/* 4-frame animated smoke tile indices for Zone 0 (ty=0..3, tx=17..24) */\n")
        f.write("static const uint8_t g_title_smoke_frames[4][32] = {\n")
        for s_frame in smoke_anim_name_tables:
            chunk = ", ".join(f"0x{b:02X}" for b in s_frame)
            f.write(f"    {{ {chunk} }},\n")
        f.write("};\n\n")

        f.write(f"/* Extra 16x16 hardware sprites for title screen (loaded at pattern 136) */\n")
        f.write(f"static const uint8_t g_title_extra_sprites[{len(extra_sprites)}] = {{\n")
        for i in range(0, len(extra_sprites), 16):
            chunk = ", ".join(f"0x{b:02X}" for b in extra_sprites[i:i+16])
            f.write(f"    {chunk},\n")
        f.write("};\n\n")

        f.write("""#define SPRITE_PAT_TITLE_DOG_ACC_R  136
#define SPRITE_PAT_TITLE_DOG_ACC_L  140
#define SPRITE_PAT_TITLE_SMOKE_A    144
#define SPRITE_PAT_TITLE_SMOKE_B    148
#define SPRITE_PAT_TITLE_SMOKE_C    152

static uint8_t s_title_tick = 0;

void title_show(void)
{
    /* Initialize VDP to SCREEN 2 and load base game sprite patterns (Robo-Dog actions) */
    vdp_init_screen2();
    graphics_load_all();

    /* Load extra title screen sprites starting at pattern 136 (offset 34 * 32 = 1088) */
    vdp_write_data(VRAM_SPRITE_PAT_TABLE + 1088, g_title_extra_sprites, sizeof(g_title_extra_sprites));

    /* Write Zone 0 (rows 0-7) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x0000, g_title_pat_zone0, sizeof(g_title_pat_zone0));
    vdp_write_data(VRAM_COLOR_TABLE + 0x0000, g_title_col_zone0, sizeof(g_title_col_zone0));

    /* Write Zone 1 (rows 8-15) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x0800, g_title_pat_zone1, sizeof(g_title_pat_zone1));
    vdp_write_data(VRAM_COLOR_TABLE + 0x0800, g_title_col_zone1, sizeof(g_title_col_zone1));

    /* Write Zone 2 (rows 16-23) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x1000, g_title_pat_zone2, sizeof(g_title_pat_zone2));
    vdp_write_data(VRAM_COLOR_TABLE + 0x1000, g_title_col_zone2, sizeof(g_title_col_zone2));

    /* Set up Name Table */
    for (uint16_t i = 0; i < 768; ++i) {
        g_screen_buf[i] = g_title_name_table[i];
    }
    vdp_flush_screen();

    s_title_tick = 0;
    title_update();
}

void title_update(void)
{
    s_title_tick++;

    /* 1. Update 4-frame billowing smoke tile animation every 8 frames */
    if ((s_title_tick & 7) == 0) {
        uint8_t sf = (s_title_tick >> 3) & 3;
        const uint8_t *src = g_title_smoke_frames[sf];
        for (uint8_t ty = 0; ty < 4; ++ty) {
            vdp_write_data(VRAM_NAME_TABLE + (ty * 32) + 17, src + (ty * 8), 8);
        }
    }

    SpriteAttr sprites[6];
    uint8_t sc = 0;

    /* 2. Animated Robo-Dog driving smoothly across 'B', the new Pipe Bridge, and 'O' (x=158..198, y=22) */
    uint8_t phase = s_title_tick; /* 0..255 loop */
    uint8_t dog_x = 158;
    uint8_t dog_y = 21; /* TMS9918A Y-1 for scanline 22 (wheels roll directly on py=38) */
    uint8_t dog_pat;
    uint8_t acc_pat;

    if (phase < 40) {
        /* Idle next to smokestack facing Right (tail wag & antenna pulse) */
        dog_x = 158;
        dog_pat = SPRITE_PAT_DOG_IDLE_R((phase >> 3) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_R;
    } else if (phase < 120) {
        /* Drive Right smoothly across 'B' -> Pipe Bridge -> 'O' */
        uint8_t step = phase - 40; /* 0..79 */
        dog_x = 158 + (step >> 1); /* 158..197 */
        dog_pat = SPRITE_PAT_DOG_DRIVE_R((step >> 2) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_R;
    } else if (phase < 132) {
        /* Skid Brake on top of 'O' */
        dog_x = 198;
        dog_pat = SPRITE_PAT_DOG_BRAKE_R(((phase - 120) >> 2) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_R;
    } else if (phase < 168) {
        /* Idle on top of 'O' facing Left */
        dog_x = 198;
        dog_pat = SPRITE_PAT_DOG_IDLE_L((phase >> 3) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_L;
    } else if (phase < 248) {
        /* Drive Left smoothly across 'O' -> Pipe Bridge -> 'B' */
        uint8_t step = phase - 168; /* 0..79 */
        dog_x = 198 - (step >> 1);  /* 198..159 */
        dog_pat = SPRITE_PAT_DOG_DRIVE_L((step >> 2) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_L;
    } else {
        /* Skid Brake back on 'B' */
        dog_x = 158;
        dog_pat = SPRITE_PAT_DOG_BRAKE_L(((phase - 248) >> 1) & 3);
        acc_pat = SPRITE_PAT_TITLE_DOG_ACC_L;
    }

    /* Robo-Dog Accent Sprite (Light Red visor/collar/wheel hubs) + Body Sprite (White) */
    sprites[sc].y = dog_y;
    sprites[sc].x = dog_x;
    sprites[sc].pattern = acc_pat;
    sprites[sc].color = COLOR_LIGHT_RED;
    sc++;

    sprites[sc].y = dog_y;
    sprites[sc].x = dog_x;
    sprites[sc].pattern = dog_pat;
    sprites[sc].color = COLOR_WHITE;
    sc++;

    /* 3. Drifting Smoke Puff Sprites rising from the smokestack (y=0..15, x=144..188) */
    uint8_t sm1 = (s_title_tick >> 1) & 31; /* 0..31 */
    sprites[sc].y = 14 - (sm1 >> 1);
    sprites[sc].x = 145 + sm1 + (sm1 >> 2);
    sprites[sc].pattern = (sm1 < 11) ? SPRITE_PAT_TITLE_SMOKE_A : ((sm1 < 22) ? SPRITE_PAT_TITLE_SMOKE_B : SPRITE_PAT_TITLE_SMOKE_C);
    sprites[sc].color = (sm1 < 22) ? COLOR_WHITE : COLOR_GRAY;
    sc++;

    uint8_t sm2 = ((s_title_tick >> 1) + 16) & 31; /* 180-degree out of phase */
    sprites[sc].y = 15 - (sm2 >> 1);
    sprites[sc].x = 148 + sm2 + (sm2 >> 2);
    sprites[sc].pattern = (sm2 < 11) ? SPRITE_PAT_TITLE_SMOKE_A : ((sm2 < 22) ? SPRITE_PAT_TITLE_SMOKE_B : SPRITE_PAT_TITLE_SMOKE_C);
    sprites[sc].color = COLOR_GRAY;
    sc++;

    vdp_update_sprites(sprites, sc);
}
""")
    print("src/data/title_data.c successfully generated.")

    # Render composite screenshot (SCREEN 2 tiles + Hardware Sprites: Robo-Dog rolling across the B-O pipe bridge + Smoke Puffs)
    preview_canvas = [row[:] for row in quantized256]
    # Draw Robo-Dog driving right across the B-O pipe bridge (x=178, y=22)
    draw_sprite_16x16(preview_canvas, 178, 22, DOG_DRIVE_R1, 15)
    draw_sprite_16x16(preview_canvas, 178, 22, DOG_ACC_R, 9)
    # Draw drifting smoke puff sprite above smokestack
    draw_sprite_16x16(preview_canvas, 182, 2, SMOKE_PUFF_C, 14)

    scale = 5
    out_rows = []
    for py in range(192):
        out_row = bytearray()
        for px in range(256):
            rgb = MSX_PALETTE[preview_canvas[py][px]]
            out_row.extend(rgb * scale)
        for _ in range(scale):
            out_rows.append(out_row)

    write_png("steampunk_dark_actual.png", 256*scale, 192*scale, out_rows)

    # Render second animation frame screenshot (Robo-Dog on top of 'O', smoke frame 2)
    preview_canvas2 = [row[:] for row in quantized256]
    for py in range(32):
        preview_canvas2[py] = smoke_frames_px[2][py][:]
    draw_sprite_16x16(preview_canvas2, 198, 22, DOG_DRIVE_L1, 15)
    draw_sprite_16x16(preview_canvas2, 198, 22, DOG_ACC_L, 9)
    draw_sprite_16x16(preview_canvas2, 165, 5, SMOKE_PUFF_B, 15)
    draw_sprite_16x16(preview_canvas2, 186, 1, SMOKE_PUFF_C, 14)

    out_rows2 = []
    for py in range(192):
        out_row = bytearray()
        for px in range(256):
            rgb = MSX_PALETTE[preview_canvas2[py][px]]
            out_row.extend(rgb * scale)
        for _ in range(scale):
            out_rows2.append(out_row)

    write_png("steampunk_title_actual2.png", 256*scale, 192*scale, out_rows2)
    print("Screenshots updated: steampunk_dark_actual.png, steampunk_title_actual2.png")

if __name__ == "__main__":
    main()
