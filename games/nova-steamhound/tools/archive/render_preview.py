import re
import struct
import zlib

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

# Read graphics_data.h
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

# Read stage 1 grid
with open('src/data/stage1.h', 'r') as f:
    st_text = f.read()

# Map MAP_* constants
map_consts = {
    'MAP_EMPTY': 0x00,
    'MAP_PIPE_W_H': 0x01,
    'MAP_PIPE': 0x01,
    'MAP_PIPE_S_H': 0x05,
    'MAP_PIPE_G_H': 0x06,
    'MAP_PIPE_W_V': 0x07,
    'MAP_PIPE_S_V': 0x08,
    'MAP_PIPE_G_V': 0x09,
    'MAP_SW_RED': 0x02,
    'MAP_SW_BLUE': 0x03,
    'MAP_SW_GRN': 0x04,
    'MAP_NOZZLE_R': 0x10,
    'MAP_NOZZLE_L': 0x11,
    'MAP_JET_R_ON': 0x12,
    'MAP_JET_R_OFF': 0x13,
    'MAP_JET_L_ON': 0x14,
    'MAP_JET_L_OFF': 0x15,
    'MAP_VALVE_RED_CLOSED': 0x28,
    'MAP_VALVE_RED_OPEN': 0x29,
    'MAP_VALVE_BLUE_CLOSED': 0x2A,
    'MAP_VALVE_BLUE_OPEN': 0x2B,
    'MAP_VALVE_GRN_CLOSED': 0x2C,
    'MAP_VALVE_GRN_OPEN': 0x2D,
    'MAP_BATTERY': 0x30,
    'MAP_TANK_WATER': 0x40,
    'MAP_BOILER_OFF': 0x50,
    'MAP_BOILER_ON': 0x60,
    'MAP_ENGINE_OFF': 0x70,
    'MAP_ENGINE_ON': 0x80,
    'MAP_EXIT_CLOSED': 0x86,
    'MAP_EXIT_OPEN': 0x87,
}

m = re.search(r'stage1_bg\[[^\]]+\]\s*=\s*\{([^}]+)\};', st_text, re.DOTALL)
tokens = [x.strip() for x in m.group(1).split(',') if x.strip()]
stage1_bg = [map_consts.get(t, 0) for t in tokens]
stage1_grid = [stage1_bg[y*16 : (y+1)*16] for y in range(12)]

# Block mapping to 2x2 chars
BLOCK_MAP = {
    0x00: [0x00, 0x00, 0x00, 0x00],
    0x01: [0x01, 0x02, 0x03, 0x04],
    0x02: [0x0C, 0x0D, 0x0E, 0x0F],
    0x03: [0x1C, 0x1D, 0x1E, 0x1F],
    0x04: [0x98, 0x99, 0x9A, 0x9B],
    0x05: [0x05, 0x06, 0x07, 0x08],
    0x06: [0x09, 0x0A, 0x0B, 0x0B],
    0x07: [0x00, 0x14, 0x00, 0x15],
    0x08: [0x00, 0x16, 0x00, 0x17],
    0x09: [0x00, 0x18, 0x00, 0x19],
    0x10: [0x74, 0x75, 0x00, 0x00],
    0x11: [0x7C, 0x7D, 0x00, 0x00],
    0x12: [0x78, 0x79, 0x00, 0x00],
    0x13: [0x00, 0x00, 0x00, 0x00],
    0x14: [0xC0, 0xC1, 0x00, 0x00],
    0x15: [0x00, 0x00, 0x00, 0x00],
    0x20: [0x20, 0x21, 0x22, 0x23],
    0x21: [0x24, 0x25, 0x26, 0x27],
    0x22: [0x28, 0x29, 0x2A, 0x2B],
    0x28: [0x80, 0x81, 0x82, 0x83],
    0x29: [0x84, 0x85, 0x86, 0x87],
    0x2A: [0x88, 0x89, 0x8A, 0x8B],
    0x2B: [0x8C, 0x8D, 0x8E, 0x8F],
    0x2C: [0x90, 0x91, 0x92, 0x93],
    0x2D: [0x94, 0x95, 0x96, 0x97],
    0x30: [0x30, 0x31, 0x32, 0x33],
    0x40: [0xA0, 0xA1, 0xA2, 0xA3],
    0x50: [0xAA, 0xAB, 0xAC, 0xAD],
    0x51: [0xB2, 0xB3, 0xB4, 0xB5],
    0x52: [0xB6, 0xB7, 0xB8, 0xB9],
    0x53: [0xBA, 0xBB, 0xBC, 0xBD],
    0x60: [0xAE, 0xAF, 0xB0, 0xB1],
    0x61: [0xBE, 0xBF, 0xC0, 0xC1],
    0x62: [0xC2, 0xC3, 0xC4, 0xC5],
    0x63: [0xC6, 0xC7, 0xC8, 0xC9],
    0x70: [0xCA, 0xCB, 0xCC, 0xCD],
    0x71: [0xCE, 0xCF, 0xD0, 0xD1],
    0x72: [0xD2, 0xD3, 0xD4, 0xD5],
    0x73: [0xD6, 0xD7, 0xD8, 0xD9],
    0x74: [0xDA, 0xDB, 0xDC, 0xDD],
    0x75: [0xDE, 0xDF, 0xE0, 0xE1],
    0x80: [0xE2, 0xE3, 0xE4, 0xE5],
    0x81: [0xE6, 0xE7, 0xE8, 0xE9],
    0x82: [0xEA, 0xEB, 0xEC, 0xED],
    0x83: [0xEE, 0xEF, 0xF0, 0xF1],
    0x84: [0xF2, 0xF3, 0xF4, 0xF5],
    0x85: [0xF6, 0xF7, 0xF8, 0xF9],
    0x86: [0xA4, 0xA5, 0xA6, 0xA7],
    0x87: [0xA8, 0xA9, 0xFA, 0xFB],
}

def build_name_table(with_debug=False, engine_running=False):
    # 32 columns x 24 rows
    table = [[0 for _ in range(32)] for _ in range(24)]

    # 1. Fill stage grid
    for by in range(12):
        for bx in range(16):
            btype = stage1_grid[by][bx]
            if engine_running:
                if btype == 0x50: btype = 0x60
                elif btype == 0x70: btype = 0x80
                elif btype == 0x86: btype = 0x87
                elif btype == 0x28: btype = 0x29 # Open Red Valve!
            chars = BLOCK_MAP.get(btype, [0, 0, 0, 0])
            cx = bx * 2
            cy = by * 2
            table[cy][cx] = chars[0]
            table[cy][cx+1] = chars[1]
            table[cy+1][cx] = chars[2]
            table[cy+1][cx+1] = chars[3]

    # Special handling:
    # 1. Boiler at X=9..10, Y=1..2
    if engine_running:
        table[2][18] = 0xAA; table[2][19] = 0xAB; table[3][18] = 0xAC; table[3][19] = 0xAD
        table[2][20] = 0xB2; table[2][21] = 0xB3; table[3][20] = 0xB4; table[3][21] = 0xB5
        table[4][18] = 0xAE; table[4][19] = 0xAF; table[5][18] = 0xB0; table[5][19] = 0xB1
        table[4][20] = 0xBE; table[4][21] = 0xBF; table[5][20] = 0xC0; table[5][21] = 0xC1
    else:
        table[2][18] = 0xAA; table[2][19] = 0xAB; table[3][18] = 0xAC; table[3][19] = 0xAD
        table[2][20] = 0xB2; table[2][21] = 0xB3; table[3][20] = 0xB4; table[3][21] = 0xB5
        table[4][18] = 0xB6; table[4][19] = 0xB7; table[5][18] = 0xB8; table[5][19] = 0xB9
        table[4][20] = 0xBA; table[4][21] = 0xBB; table[5][20] = 0xBC; table[5][21] = 0xBD

    # 2. Steam Engine at X=13..14, Y=1..2
    if engine_running:
        table[2][26] = 0xCA; table[2][27] = 0xCB; table[3][26] = 0xCC; table[3][27] = 0xCD
        table[2][28] = 0xE6; table[2][29] = 0xE7; table[3][28] = 0xE8; table[3][29] = 0xE9
        table[4][26] = 0xD2; table[4][27] = 0xD3; table[5][26] = 0xD4; table[5][27] = 0xD5
        table[4][28] = 0xEE; table[4][29] = 0xEF; table[5][28] = 0xF0; table[5][29] = 0xF1
    else:
        table[2][26] = 0xCA; table[2][27] = 0xCB; table[3][26] = 0xCC; table[3][27] = 0xCD
        table[2][28] = 0xCE; table[2][29] = 0xCF; table[3][28] = 0xD0; table[3][29] = 0xD1
        table[4][26] = 0xD2; table[4][27] = 0xD3; table[5][26] = 0xD4; table[5][27] = 0xD5
        table[4][28] = 0xD6; table[4][29] = 0xD7; table[5][28] = 0xD8; table[5][29] = 0xD9

    # 3. Chimney at (9, 0)
    table[1][19] = 0xFE # Smokestack
    if engine_running:
        table[0][18] = 0x6D # Billowing smoke
        table[0][19] = 0x6E
    else:
        table[0][18] = 0x00
        table[0][19] = 0x00

    # 4. Overhead Steam Piping according to user sketch:
    # Boiler top outlet at (10, 0):
    table[1][20] = 0xCE # ┏ Elbow rising from boiler dome
    table[1][21] = 0xCC # ━
    # Green Valve at (11, 0) on the horizontal steam run:
    table[0][22] = 0xFD if engine_running else 0xFC # T-handle Open/Closed
    table[1][22] = 0x94 if engine_running else 0x90 # Valve Open/Closed
    table[1][23] = 0xCC # ━
    # Turns DOWN at (12, 0):
    table[1][24] = 0xCC # ━
    table[1][25] = 0xCF # ┓ Elbow turning down!

    # Vertical Drop Pipe between Boiler and Engine at bx=12:
    # by=1:
    table[2][25] = 0xCD # ┃
    table[3][25] = 0xCD # ┃
    # by=2: Turns right into engine cylinder!
    table[4][25] = 0xD0 # ┗ Elbow into cylinder at cx=26!

    # Above Engine at (13, 0): Engine Exhaust Smokestack & Billowing Steam Puff!
    table[1][26] = 0xFE # Smokestack barrel above cylinder
    if engine_running:
        table[0][26] = 0x6D # Billowing Steam puff left
        table[0][27] = 0x6E # Billowing Steam puff right
    else:
        table[0][26] = 0x00
        table[0][27] = 0x00

    # 2. Top-Left HUD (Cols 1-11, Rows 0-2)
    def put_text(cx, cy, s):
        for i, ch in enumerate(s):
            if 'A' <= ch <= 'Z':
                c = 0x40 + (ord(ch) - ord('@'))
            elif 'a' <= ch <= 'z':
                c = 0x40 + (ord(ch) - ord('`'))
            elif '0' <= ch <= '9':
                c = 0x60 + (ord(ch) - ord('0'))
            elif ch == ':': c = 0x5B
            elif ch == '/': c = 0x5C
            elif ch == '-': c = 0x5D
            elif ch == '!': c = 0x5E
            elif ch == '@': c = 0x3E # Smirking Face Icon!
            elif ch == '#': c = 0x3A
            elif ch == '|': c = 0x3B
            elif ch == '[': c = 0x3C
            elif ch == ']': c = 0x3D
            elif ch == '*': c = 0x2C
            else: c = 0x00
            table[cy][cx + i] = c

    # Clear HUD area
    for y in range(3):
        for x in range(12):
            table[y][x] = 0

    put_text(1, 0, "STAGE 01")
    put_text(1, 1, "SCORE 00000")
    put_text(1, 2, "REST  @@@@@")

    # 3. Debug Overlay if requested
    if with_debug:
        put_text(3,  9, "#------------------------#")
        put_text(3, 10, "|      * DEBUG MODE *    |")
        put_text(3, 11, "| 1-4 : STAGE SELECT : 1 |")
        put_text(3, 12, "|  L  : ADD LIVES    : 5 |")
        put_text(3, 13, "|  S  : SOUND TEST   : 1 |")
        put_text(3, 14, "|  C  : OPEN EXIT DOOR   |")
        put_text(3, 15, "| ESC : RESUME GAME      |")
        put_text(3, 16, "#------------------------#")

    return table

def render_screen(name_table, out_path):
    w, h = 256, 192
    raw = bytearray(w * h * 3)

    for cy in range(24):
        bank = cy // 8
        for cx in range(32):
            char_id = name_table[cy][cx]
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
                    color = fg_rgb if is_on else bg_rgb
                    idx = (py * w + px) * 3
                    raw[idx] = color[0]
                    raw[idx+1] = color[1]
                    raw[idx+2] = color[2]

    # 2x nearest-neighbor scaling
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

    write_png(out_path, w2, h2, raw2)
    print(f"Saved: {out_path}")

tbl_game = build_name_table(with_debug=False, engine_running=False)
render_screen(tbl_game, "/Users/tk/.gemini/antigravity/brain/596e5293-7584-4687-9eee-bd172765cc03/robodog_smirk_hud_preview.png")

tbl_debug = build_name_table(with_debug=True, engine_running=False)
render_screen(tbl_debug, "/Users/tk/.gemini/antigravity/brain/596e5293-7584-4687-9eee-bd172765cc03/robodog_debug_mode_preview.png")

tbl_run = build_name_table(with_debug=False, engine_running=True)
render_screen(tbl_run, "/Users/tk/.gemini/antigravity/brain/596e5293-7584-4687-9eee-bd172765cc03/robodog_engine_running_preview.png")
