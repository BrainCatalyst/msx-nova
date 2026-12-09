import re
import struct
import zlib

with open('src/data/graphics_data.h', 'r') as f:
    text = f.read()

def parse_array(name):
    m = re.search(r'static const uint8_t\s+' + name + r'\[\d+\]\s*=\s*\{([^}]+)\};', text, re.DOTALL)
    if not m:
        raise ValueError(f"Array {name} not found")
    vals = [int(x.strip(), 0) for x in m.group(1).split(',') if x.strip()]
    return vals

patterns = parse_array('g_pat_table')
colors = parse_array('g_col_table')

MSX_PALETTE = [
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
    (255, 255, 255),  # 15: White
]

def write_png(filename, width, height, rgb_data):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    raw_lines = []
    for y in range(height):
        raw_lines.append(b'\x00' + rgb_data[y * width * 3 : (y + 1) * width * 3])
    idat = zlib.compress(b''.join(raw_lines))
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', idat) + chunk(b'IEND', b'')
    with open(filename, 'wb') as f:
        f.write(png)

# Render a full preview testing:
# Water Tank at (8, 2)
# Boiler at (9..10, 1..2)
# Chimney at (9, 0)
# Steam Portal Pipe across (10..13, 0) with Green Valve at (11, 0)
# Steam Engine at (13..14, 1..2)
# Open Archway at (11..12, 1..2)

table = [[0 for _ in range(32)] for _ in range(24)]

# HUD on top-left
def put_text(cx, cy, s):
    for i, ch in enumerate(s):
        if 'A' <= ch <= 'Z': c = 0x40 + (ord(ch) - ord('@'))
        elif '0' <= ch <= '9': c = 0x60 + (ord(ch) - ord('0'))
        elif ch == ':': c = 0x5B
        elif ch == '@': c = 0x3E
        else: c = 0x00
        table[cy][cx + i] = c

put_text(1, 0, "STAGE 01")
put_text(1, 1, "SCORE 00000")
put_text(1, 2, "REST  @@@@@")

# Water Tank at X=8, Y=2 (cx=16..17, cy=4..5)
table[4][16] = 0xA0
table[4][17] = 0xA1
table[5][16] = 0xA2
table[5][17] = 0xA3

# Boiler at X=9..10, Y=1..2 (cx=18..21, cy=2..5)
# Top-Left: 0xAA..0xAD
table[2][18] = 0xAA; table[2][19] = 0xAB; table[3][18] = 0xAC; table[3][19] = 0xAD
# Top-Right: 0xB2..0xB5
table[2][20] = 0xB2; table[2][21] = 0xB3; table[3][20] = 0xB4; table[3][21] = 0xB5
# Bot-Left: 0xB6..0xB9
table[4][18] = 0xB6; table[4][19] = 0xB7; table[5][18] = 0xB8; table[5][19] = 0xB9
# Bot-Right: 0xBA..0xBD
table[4][20] = 0xBA; table[4][21] = 0xBB; table[5][20] = 0xBC; table[5][21] = 0xBD

# Chimney at X=9, Y=0 (cx=18..19, cy=0..1)
table[0][18] = 0x6D # Smoke
table[0][19] = 0x6E
table[1][18] = 0xFE # Smokestack crown

# Steam Portal Arch at Y=0 (cy=0..1)
# X=10: Rises from Boiler dome and turns right!
# cy=1: elbow ┏ (0xCE), pipe horiz ━ (0xCC)
table[1][20] = 0xCE # ┏ Top-Left elbow
table[1][21] = 0xCC # ━ Horiz pipe

# X=11: Green Valve on the bridge!
# cy=0: T-handle Open (0xFD) or Closed (0xFC)
table[0][22] = 0xFC # T-handle
table[1][22] = 0x90 # Valve Body Green (Closed)
table[1][23] = 0xCC # Pipe horiz

# X=12: Horizontal bridge pipe
table[1][24] = 0xCC
table[1][25] = 0xCC

# X=13: Enters Steam Engine top!
# cy=1: horiz into elbow ┓ (0xCF)
table[1][26] = 0xCC # ━ Horiz pipe
table[1][27] = 0xCF # ┓ Top-Right elbow descending into engine!

# Steam Engine at X=13..14, Y=1..2 (cx=26..29, cy=2..5)
# Top-Left: 0xCA..0xCD
table[2][26] = 0xCA; table[2][27] = 0xCB; table[3][26] = 0xCC; table[3][27] = 0xCD
# Top-Right: 0xCE..0xD1
table[2][28] = 0xCE; table[2][29] = 0xCF; table[3][28] = 0xD0; table[3][29] = 0xD1
# Bot-Left: 0xD2..0xD5
table[4][26] = 0xD2; table[4][27] = 0xD3; table[5][26] = 0xD4; table[5][27] = 0xD5
# Bot-Right: 0xD6..0xD9
table[4][28] = 0xD6; table[4][29] = 0xD7; table[5][28] = 0xD8; table[5][29] = 0xD9

# Tier 5 Platform Deck at Y=3 (cy=6..7) across X=8..15
for x in range(16, 32):
    table[6][x] = 0x05 if (x % 2 == 0) else 0x06
    table[7][x] = 0x07 if (x % 2 == 0) else 0x08

# Gas riser feeding Boiler bottom from below at X=9 (cx=19, cy=6..21)
for cy in range(6, 20):
    table[cy][19] = 0xD5 # Gas pipe V

# Platforms at Tier 4, 3, 2, 1
# Render to PNG
w, h = 256, 192
raw = bytearray(w * h * 3)

for cy in range(24):
    for cx in range(32):
        char_id = table[cy][cx]
        base_idx = char_id * 8
        for row in range(8):
            pat = patterns[base_idx + row]
            col = colors[base_idx + row]
            fg = (col >> 4) & 0x0F
            bg = col & 0x0F
            fg_rgb = MSX_PALETTE[fg]
            bg_rgb = MSX_PALETTE[bg]
            py = cy * 8 + row
            for bit in range(8):
                px = cx * 8 + bit
                is_on = (pat & (1 << (7 - bit))) != 0
                c = fg_rgb if is_on else bg_rgb
                idx = (py * w + px) * 3
                raw[idx] = c[0]; raw[idx+1] = c[1]; raw[idx+2] = c[2]

w2, h2 = w * 2, h * 2
raw2 = bytearray(w2 * h2 * 3)
for y2 in range(h2):
    y = y2 // 2
    for x2 in range(w2):
        x = x2 // 2
        src_idx = (y * w + x) * 3
        dst_idx = (y2 * w2 + x2) * 3
        raw2[dst_idx]   = raw[src_idx]
        raw2[dst_idx+1] = raw[src_idx+1]
        raw2[dst_idx+2] = raw[src_idx+2]

out_p = '/Users/tk/.gemini/antigravity/brain/596e5293-7584-4687-9eee-bd172765cc03/portal_pipe_preview.png'
write_png(out_p, w2, h2, raw2)
print('Saved:', out_p)
