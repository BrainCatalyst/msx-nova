#!/usr/bin/env python3
"""
generate_nova_sprites.py - Generates comical 2-layer 16x16 MSX1 sprites for NOVA (Normal) & NORA (Hard)
- Rounded hood flowing smoothly from the cloak (no horn-like protrusions)
- Comical 3/4-view chibi mage face with two expressive eyes peeking from the hood
- Layer 0 (Top Priority): White (Face, Wand/Orb, Cloak Ribbon, Boots, Brake Spark)
- Layer 1 (Main Body):    Light Green (NOVA) or Light Red (NORA)
"""

import os
import struct
import subprocess

def mirror_grid(grid):
    return [row[::-1] for row in grid]

# =============================================================================
# RIGHT-FACING CHIBI NOVA / NORA FRAMES (16x16)
# =============================================================================

# IDLE 0: Cheerful standing, 3/4 cute face with two eyes, twinkling steam-wand
IDLE_R_0 = [
    "................",
    "....BBBBBB......",
    "...BBBBBBBB.....",
    "..BBBBBBBBBB....",
    "..BBBBWWWWWB..W.",
    "..BBBWW.W.WB.WWW",
    "..BBBWW.W.WB..W.",
    "..BBBBWWWWWB.W..",
    "..BBBBWWBBBBW...",
    ".BBBBBBBBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...WW..WW.......",
    "...WW..WW.......",
    "................",
]

# IDLE 1: Gentle breathing bob
IDLE_R_1 = [
    "................",
    "................",
    "....BBBBBB......",
    "...BBBBBBBB...W.",
    "..BBBBBBBBBB....",
    "..BBBBWWWWWB..W.",
    "..BBBWW.W.WB..W.",
    "..BBBWW.W.WB.W..",
    "..BBBBWWWWWBW...",
    ".BBBBWWBBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...WW..WW.......",
    "...WW..WW.......",
    "................",
]

# IDLE 2: Happy wand sparkle!
IDLE_R_2 = [
    "................",
    "....BBBBBB....W.",
    "...BBBBBBBB.....",
    "..BBBBBBBBBB.W.W",
    "..BBBBWWWWWB..W.",
    "..BBBWW.W.WB.WWW",
    "..BBBWW.W.WB..W.",
    "..BBBBWWWWWB.W..",
    "..BBBBWWBBBBW...",
    ".BBBBBBBBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...WW..WW.......",
    "...WW..WW.......",
    "................",
]

# IDLE 3: Cute cheerful blink (eyes closed happy)!
IDLE_R_3 = [
    "................",
    "................",
    "....BBBBBB......",
    "...BBBBBBBB.....",
    "..BBBBBBBBBB....",
    "..BBBBWWWWWB..W.",
    "..BBBWWWWWWB..W.",
    "..BBBW.WW.WB.W..",
    "..BBBBWWWWWBW...",
    ".BBBBWWBBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...WW..WW.......",
    "...WW..WW.......",
    "................",
]

# RUN/DRIVE 0: Energetic forward stride, cape fluttering behind
RUN_R_0 = [
    "................",
    ".....BBBBBB.....",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "...BBBBWWWWWB.W.",
    "...BBBWW.W.WBWWW",
    "...BBBWW.W.WB.W.",
    "...BBBBWWWWWBW..",
    "..BBBBWWBBBBW...",
    ".BBBBBBBBBBB....",
    "BBBBBBBBBBB.....",
    ".BBBBBBBBB......",
    "..BBBBBBBB......",
    "..WW....WW......",
    ".WW......WW.....",
    "................",
]

# RUN/DRIVE 1: Mid-stride happy hop
RUN_R_1 = [
    ".....BBBBBB.....",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "...BBBBWWWWWB.W.",
    "...BBBWW.W.WB.W.",
    "...BBBWW.W.WBW..",
    "...BBBBWWWWBW...",
    "..BBBBWWBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...BBBBBB.......",
    "....WW.WW.......",
    "....WW.WW.......",
    "................",
    "................",
]

# RUN/DRIVE 2: Opposite stride, wand bobbing
RUN_R_2 = [
    "................",
    ".....BBBBBB.....",
    "....BBBBBBBB..W.",
    "...BBBBBBBBBB...",
    "...BBBBWWWWWB.W.",
    "...BBBWW.W.WBWWW",
    "...BBBWW.W.WB.W.",
    "...BBBBWWWWWBW..",
    "..BBBBWWBBBBW...",
    ".BBBBBBBBBBB....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "...BBBBBB.......",
    "...WW..WW.......",
    "..WW....WW......",
    "................",
]

# RUN/DRIVE 3: Mid-stride bounce down
RUN_R_3 = [
    "................",
    "................",
    ".....BBBBBB.....",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "...BBBBWWWWWB.W.",
    "...BBBWW.W.WB.W.",
    "...BBBWW.W.WBW..",
    "..BBBBWWWWBBW...",
    ".BBBBWWBBBBB....",
    "BBBBBBBBBBB.....",
    ".BBBBBBBBB......",
    "..BBBBBBBB......",
    "....WW.WW.......",
    "....WW.WW.......",
    "................",
]

# JUMP 0: Squash takeoff
JUMP_R_0 = [
    "................",
    "................",
    "....BBBBBB......",
    "...BBBBBBBB.....",
    "..BBBBBBBBBB....",
    "..BBBBWWWWWB..W.",
    "..BBBWW.W.WB.WWW",
    "..BBBWW.W.WB..W.",
    ".BBBBWWWWWWB.W..",
    ".BBBBWWBBBBBW...",
    "BBBBBBBBBBBB....",
    ".BBBBBBBBBB.....",
    "..BBBBBBBB......",
    "..WW....WW......",
    "..WW....WW......",
    "................",
]

# JUMP 1: Rising high! Wand raised up, feet tucked
JUMP_R_1 = [
    "....BBBBBB...W..",
    "...BBBBBBBB.WWW.",
    "..BBBBBBBBBB.W..",
    "..BBBBWWWWWBW...",
    "..BBBWW.W.WBW...",
    "..BBBWW.W.WB....",
    "..BBBBWWWWWB....",
    "..BBBBWWBBBB....",
    "..BBBBBBBBBB....",
    ".BBBBBBBBBB.....",
    ".BBBBBBBBB......",
    "..BBBBBBB.......",
    "..WW...WW.......",
    "................",
    "................",
    "................",
]

# JUMP 2: Apex comical float! Cape flared out wide
JUMP_R_2 = [
    "................",
    "....BBBBBB...W..",
    "...BBBBBBBB.WWW.",
    "..BBBBBBBBBB.W..",
    "..BBBBWWWWWBW...",
    "..BBBWW.W.WB....",
    "..BBBWW.W.WB....",
    "..BBBBWWWWWB....",
    ".BBBBWWBBBBBB...",
    "BBBBBBBBBBBBBB..",
    ".BBBBBBBBBBBB...",
    "..WW......WW....",
    "................",
    "................",
    "................",
    "................",
]

# JUMP 3: Falling parachute cape!
JUMP_R_3 = [
    "................",
    "....BBBBBB......",
    "...BBBBBBBB.....",
    "..BBBBBBBBBB..W.",
    "..BBBBWWWWWB.WWW",
    "..BBBWW.W.WB..W.",
    "..BBBWW.W.WB.W..",
    ".BBBBWWWWWWBW...",
    "BBBBBBWWBBBBB...",
    "BBBBBBBBBBBBBB..",
    ".BBBBBBBBBBBB...",
    "..BBBB..BBBB....",
    "...WW....WW.....",
    "...WW....WW.....",
    "................",
    "................",
]

# BRAKE 0: Leaning back skid!
BRAKE_R_0 = [
    "................",
    "..BBBBBB........",
    ".BBBBBBBB.......",
    ".BBBBBBBBB......",
    ".BBBBWWWWB..W...",
    ".BBBWW.W.B.WWW..",
    ".BBBWW.W.B..W...",
    "..BBBBWWWB.W....",
    "..BBBBWWBBW.....",
    "...BBBBBBBB.....",
    "...BBBBBBBBB....",
    "....BBBBBBBB....",
    ".....BBBBBBB....",
    "....WW...WW..W..",
    "...WW.....WW....",
    "................",
]

# BRAKE 1: Deep comical skid with cartoon dust puff!
BRAKE_R_1 = [
    "................",
    ".BBBBBB.........",
    "BBBBBBBB........",
    "BBBBBBBBB.......",
    "BBBBWWWWB...W...",
    "BBBWW.W.B..WWW..",
    "BBBWW.W.B...W...",
    ".BBBBWWWB..W....",
    "..BBBBWWBBW.....",
    "..BBBBBBBBB.....",
    "...BBBBBBBBB....",
    "....BBBBBBBB....",
    ".....BBBBBBB.W..",
    "....WW...WW.W.W.",
    "...WW.....WW.W..",
    "................",
]

# BRAKE 2: Recovering skid
BRAKE_R_2 = [
    "................",
    "...BBBBBB.......",
    "..BBBBBBBB......",
    "..BBBBBBBBB.....",
    "..BBBBWWWWB..W..",
    "..BBBWW.W.B.WWW.",
    "..BBBWW.W.B..W..",
    "...BBBBWWWB.W...",
    "..BBBBWWBBBW....",
    "..BBBBBBBBBB....",
    "..BBBBBBBBBB....",
    "...BBBBBBBB.....",
    "...BBBBBBBB.....",
    "...WW...WW...W..",
    "...WW....WW.....",
    "................",
]

# BRAKE 3: Back to ready
BRAKE_R_3 = IDLE_R_0

ALL_R_FRAMES = [
    ("IDLE_R_0", IDLE_R_0), ("IDLE_R_1", IDLE_R_1), ("IDLE_R_2", IDLE_R_2), ("IDLE_R_3", IDLE_R_3),
    ("RUN_R_0",  RUN_R_0),  ("RUN_R_1",  RUN_R_1),  ("RUN_R_2",  RUN_R_2),  ("RUN_R_3",  RUN_R_3),
    ("JUMP_R_0", JUMP_R_0), ("JUMP_R_1", JUMP_R_1), ("JUMP_R_2", JUMP_R_2), ("JUMP_R_3", JUMP_R_3),
    ("BRAKE_R_0", BRAKE_R_0), ("BRAKE_R_1", BRAKE_R_1), ("BRAKE_R_2", BRAKE_R_2), ("BRAKE_R_3", BRAKE_R_3),
]

def grid_to_msx_sprite(grid, target_char):
    """Convert 16x16 ASCII grid to 32-byte MSX 16x16 sprite (TL, BL, TR, BR)."""
    assert len(grid) == 16
    for row in grid:
        assert len(row) == 16, f"Bad row len {len(row)}: {row}"
    out = []
    for quad_x in (0, 8):
        for y in range(16):
            byte = 0
            for dx in range(8):
                ch = grid[y][quad_x + dx]
                if ch == target_char or ch == 'X':
                    byte |= (0x80 >> dx)
            out.append(byte)
    return out

def render_preview():
    scale = 3
    cols = 16
    rows = 2
    pad = 4
    cell = 16 * scale + pad * 2
    w = cols * cell
    h = rows * cell

    PAL = {
        '.': (16, 16, 24),
        'W': (255, 255, 255),
        'N': (94, 220, 120),   # MSX Light Green (NOVA)
        'R': (255, 121, 120),  # MSX Light Red (NORA)
    }

    img = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            idx = (y * w + x) * 3
            img[idx:idx+3] = bytes((24, 24, 36))

    for r_idx, body_key in enumerate(['N', 'R']):
        for c_idx, (_, grid) in enumerate(ALL_R_FRAMES):
            ox = c_idx * cell + pad
            oy = r_idx * cell + pad
            for gy in range(16):
                for gx in range(16):
                    ch = grid[gy][gx]
                    rgb = PAL[body_key] if ch == 'B' else PAL[ch]
                    for sy in range(scale):
                        for sx in range(scale):
                            px = ox + gx * scale + sx
                            py = oy + gy * scale + sy
                            idx = (py * w + px) * 3
                            img[idx:idx+3] = bytes((rgb[2], rgb[1], rgb[0]))

    os.makedirs("dist", exist_ok=True)
    bmp_path = "dist/nova_sprites_preview.bmp"
    png_path = "dist/nova_sprites_preview.png"
    header = bytearray(54)
    header[0:2] = b'BM'
    struct.pack_into('<I', header, 2, 54 + w * h * 3)
    struct.pack_into('<I', header, 10, 54)
    struct.pack_into('<I', header, 14, 40)
    struct.pack_into('<i', header, 18, w)
    struct.pack_into('<i', header, 22, -h)
    struct.pack_into('<H', header, 26, 1)
    struct.pack_into('<H', header, 28, 24)
    with open(bmp_path, "wb") as f:
        f.write(header + img)
    subprocess.run(["sips", "-s", "format", "png", bmp_path, "--out", png_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Generated {png_path} ({w}x{h})")

def format_c_bytes(data, indent="    "):
    lines = []
    for i in range(0, 32, 8):
        chunk = ", ".join(f"0x{b:02X}" for b in data[i:i+8])
        lines.append(f"{indent}{chunk},")
    return "\n".join(lines)

def emit_sprite_header():
    groups = [
        ("NOVA IDLE - Right",  [IDLE_R_0, IDLE_R_1, IDLE_R_2, IDLE_R_3]),
        ("NOVA IDLE - Left",   [mirror_grid(g) for g in (IDLE_R_0, IDLE_R_1, IDLE_R_2, IDLE_R_3)]),
        ("NOVA RUN - Right",   [RUN_R_0, RUN_R_1, RUN_R_2, RUN_R_3]),
        ("NOVA RUN - Left",    [mirror_grid(g) for g in (RUN_R_0, RUN_R_1, RUN_R_2, RUN_R_3)]),
        ("NOVA JUMP - Right",  [JUMP_R_0, JUMP_R_1, JUMP_R_2, JUMP_R_3]),
        ("NOVA JUMP - Left",   [mirror_grid(g) for g in (JUMP_R_0, JUMP_R_1, JUMP_R_2, JUMP_R_3)]),
        ("NOVA BRAKE - Right", [BRAKE_R_0, BRAKE_R_1, BRAKE_R_2, BRAKE_R_3]),
        ("NOVA BRAKE - Left",  [mirror_grid(g) for g in (BRAKE_R_0, BRAKE_R_1, BRAKE_R_2, BRAKE_R_3)]),
    ]

    body_lines = []
    for title, frames in groups:
        body_lines.append(f"    /* === {title} === */")
        for idx, g in enumerate(frames):
            body_lines.append(f"    /* Frame {idx} */")
            body_lines.extend(format_c_bytes(grid_to_msx_sprite(g, 'B')).splitlines())

    acc_base_r = format_c_bytes(grid_to_msx_sprite(IDLE_R_0, 'W'))
    acc_base_l = format_c_bytes(grid_to_msx_sprite(mirror_grid(IDLE_R_0), 'W'))

    extra_accents = [
        ("ACC_RUN_R_1",  RUN_R_1),
        ("ACC_RUN_L_1",  mirror_grid(RUN_R_1)),
        ("ACC_JUMP_R_1", JUMP_R_1),
        ("ACC_JUMP_L_1", mirror_grid(JUMP_R_1)),
        ("ACC_BRAKE_R",  BRAKE_R_1),
        ("ACC_BRAKE_L",  mirror_grid(BRAKE_R_1)),
        ("ACC_IDLE_R_3", IDLE_R_3),
        ("ACC_IDLE_L_3", mirror_grid(IDLE_R_3)),
    ]
    extra_lines = []
    for name, g in extra_accents:
        extra_lines.append(f"    /* {name} */")
        extra_lines.extend(format_c_bytes(grid_to_msx_sprite(g, 'W')).splitlines())

    with open("src/data/nova_sprites_gen.inc", "w") as f:
        f.write("/* Auto-generated by tools/generate_nova_sprites.py */\n")
        f.write("#define NOVA_BODY_SPRITES \\\n")
        f.write(" \\\n".join(body_lines) + "\n\n")
        f.write("#define NOVA_ACC_IDLE_R_DATA \\\n")
        f.write(" \\\n".join(acc_base_r.splitlines()) + "\n\n")
        f.write("#define NOVA_ACC_IDLE_L_DATA \\\n")
        f.write(" \\\n".join(acc_base_l.splitlines()) + "\n\n")
        f.write("#define NOVA_EXTRA_ACCENT_SPRITES \\\n")
        f.write(" \\\n".join(extra_lines) + "\n")
    print("Generated src/data/nova_sprites_gen.inc")

if __name__ == "__main__":
    render_preview()
    emit_sprite_header()
