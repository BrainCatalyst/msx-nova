#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Phase 5 Full 40-Monster (39 Unique + Dragonlord Form 2) Asset Generator
=======================================================================================
Generates:
  - assets/dq1_bg_field.bin      (160x148 = 11,840B: Alefgard plains)
  - assets/dq1_bg_cave.bin       (160x148 = 11,840B: Cavern / Charlock Castle)
  - 15 x 64x64 4bpp base shapes (2,048B each = 30,720B total):
      dq1_mon_slime.bin, dq1_mon_drakee.bin, dq1_mon_ghost.bin, dq1_mon_wizard.bin,
      dq1_mon_scorpion.bin, dq1_mon_meda.bin, dq1_mon_droll.bin, dq1_mon_skel.bin,
      dq1_mon_wolf.bin, dq1_mon_golem.bin, dq1_mon_chimera.bin, dq1_mon_knight.bin,
      dq1_mon_dragon.bin, dq1_mon_boss.bin, dq1_mon_truedl.bin
  - assets/dq1_mon_luts.inc      (40 x 16-byte palette-remap LUTs = 640B total!)
  - docs/dq1_monsters_40_sheet.png (8x5 visual contact sheet of all 40 monsters on black BG)
  - assets/dq1_monsters_manifest.json (ready for dq1_asset_pipeline.py real-sheet import)
"""
import json
import math
import os
import struct
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT_DIR, "assets")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

DQ1_PALETTE_3BIT = [
    (0, 0, 0),  # 0: Transparent / Black BG
    (0, 0, 1),  # 1: Outline black / deep navy
    (2, 2, 3),  # 2: Dark shadow gray
    (7, 7, 7),  # 3: Pure white
    (7, 6, 1),  # 4: Gold / yellow
    (7, 1, 1),  # 5: Crimson red
    (1, 3, 7),  # 6: Royal / Slime blue
    (3, 6, 7),  # 7: Ice cyan / light blue
    (7, 5, 4),  # 8: Skin / peach
    (5, 3, 1),  # 9: Wood / warm brown
    (3, 2, 1),  # 10: Dark rock brown
    (2, 6, 2),  # 11: Bright green
    (1, 4, 1),  # 12: Deep green
    (5, 5, 6),  # 13: Silver / stone light
    (4, 1, 5),  # 14: Purple / swamp
    (7, 4, 6),  # 15: Pink / magenta
]
PAL_RGB8 = [(r * 255 // 7, g * 255 // 7, b * 255 // 7) for (r, g, b) in DQ1_PALETTE_3BIT]


def pack_4bpp(grid):
    out = bytearray()
    for row in grid:
        for x in range(0, len(row), 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))
    return bytes(out)


def add_outline(g):
    S = len(g)
    out = [row[:] for row in g]
    for y in range(1, S - 1):
        for x in range(1, S - 1):
            if g[y][x] == 0 and (g[y - 1][x] or g[y + 1][x] or g[y][x - 1] or g[y][x + 1]):
                out[y][x] = 1
    return out


def fill_ellipse(g, cx, cy, rx, ry, col):
    S = len(g)
    for y in range(max(0, int(cy - ry - 1)), min(S, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(S, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                g[y][x] = col


def fill_rect(g, x0, y0, x1, y1, col):
    S = len(g)
    for y in range(max(0, y0), min(S, y1)):
        for x in range(max(0, x0), min(S, x1)):
            g[y][x] = col


def draw_line_thick(g, x0, y0, x1, y1, r, col):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    S = len(g)
    for i in range(steps + 1):
        fx = x0 + (x1 - x0) * i / steps
        fy = y0 + (y1 - y0) * i / steps
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    xx, yy = int(round(fx)) + dx, int(round(fy)) + dy
                    if 0 <= xx < S and 0 <= yy < S:
                        g[yy][xx] = col


def write_png_rgb(path, width, height, rgb_bytes):
    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))


# =============================================================================
# Battle Backgrounds
# =============================================================================
def build_bg_field():
    W, H = 160, 148
    g = [[1 for _ in range(W)] for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 56:
                c = 6 if y < 30 else (7 if (y >= 44 or ((x + y) % 2 == 0 and y > 36)) else 6)
                if (18 <= x <= 48 and 14 <= y <= 22) or (106 <= x <= 142 and 18 <= y <= 26):
                    dx = ((x - 33) / 15.0) if x < 80 else ((x - 124) / 18.0)
                    dy = ((y - 18) / 5.0) if x < 80 else ((y - 22) / 5.0)
                    if dx * dx + dy * dy <= 1.0:
                        c = 3
                g[y][x] = c
            elif y < 86:
                mtn_h = 56 + int(12 * math.sin(x * 0.065) + 8 * math.cos(x * 0.14))
                if y < mtn_h: g[y][x] = 7
                elif y < 74: g[y][x] = 10 if (x + y) % 3 == 0 else 9
                else:
                    tree_h = 72 + int(4 * math.sin(x * 0.28))
                    g[y][x] = 12 if y >= tree_h else (9 if (x % 2 == 0) else 10)
            else:
                if y < 94: g[y][x] = 12 if (x + y) % 3 == 0 else 11
                elif y < 126: g[y][x] = 12 if ((x * 3 + y * 5) % 17 == 0) else 11
                else: g[y][x] = 12 if ((x + y) % 4 == 0) else 11
    return g


def build_bg_cave():
    W, H = 160, 148
    g = [[1 for _ in range(W)] for _ in range(H)]
    for y in range(H):
        for x in range(W):
            dx = (x - 80) / 76.0
            dy = (y - 90) / 86.0
            if y < 94 and (dx * dx + dy * dy > 0.88):
                g[y][x] = 9 if (x + y) % 7 == 0 else (10 if ((x // 4 + y // 4) % 2 == 0) else 2)
            elif y < 94:
                if y < 22 and ((x % 16) in (4, 5, 6) and y < 14 + (x % 7)):
                    g[y][x] = 10
                else:
                    g[y][x] = 2 if (y % 16 == 0 and x % 12 < 8) else 1
            else:
                if y % 12 == 0 or ((x + (y // 12) * 8) % 20 == 0): g[y][x] = 1
                elif (x + y) % 5 == 0: g[y][x] = 10
                else: g[y][x] = 2
    return g


# =============================================================================
# 15 Distinct 64x64 Monster Base Shapes (covering all 40 FC DQ1 monsters!)
# =============================================================================
def build_mon_slime():
    """0: Slime family (6=body, 7=highlight, 3=eyes/shine, 5=mouth)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            in_b = (26 <= y <= 57 and ((x - 31.5) / 22.0) ** 2 + ((y - 42.0) / 15.5) ** 2 <= 1.0)
            if 10 <= y <= 32 and abs(x - 31.5) <= (y - 10) * 0.72 + 1.2:
                in_b = True
            if in_b:
                g[y][x] = 6
                if x < 27 and y < 40 and ((x - 21) ** 2 + (y - 33) ** 2 <= 42): g[y][x] = 7
                if (x - 20) ** 2 + (y - 31) ** 2 <= 10: g[y][x] = 3
    g = add_outline(g)
    for cx in (24, 39):
        fill_ellipse(g, cx, 38, 4.2, 4.2, 3)
        fill_ellipse(g, cx, 38, 2.0, 2.0, 1)
    for x in range(21, 43):
        yy = int(49 + 0.04 * (x - 31.5) ** 2 - 4)
        if 44 <= yy <= 52:
            g[yy][x] = 5; g[yy + 1][x] = 1
    return g


def build_mon_drakee():
    """1: Drakee family (6=body, 7=highlight, 14=wing membrane, 4=eyes, 5=mouth/tongue)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    fill_ellipse(g, 31.5, 34.0, 12.5, 12.0, 6)
    fill_ellipse(g, 27.0, 29.0, 5.5, 5.0, 7)
    for y in range(16, 42):
        for x in range(4, 21):
            wy = 22 + int(abs(x - 12) * 0.6)
            if wy <= y <= wy + 14 and (x + y) % 9 != 0:
                g[y][x] = 14 if y > wy + 3 else 6
        for x in range(42, 60):
            wy = 22 + int(abs(x - 51) * 0.6)
            if wy <= y <= wy + 14 and (x + y) % 9 != 0:
                g[y][x] = 14 if y > wy + 3 else 6
    for y in range(13, 24):
        for x in range(18, 46):
            if abs(x - 24) <= (y - 13) // 2 or abs(x - 39) <= (y - 13) // 2:
                g[y][x] = 6
    g = add_outline(g)
    for cx in (26, 37):
        fill_rect(g, cx - 2, 29, cx + 3, 34, 4)
        g[31][cx] = 1
    for x in range(25, 39):
        g[38][x] = 1; g[39][x] = 3 if x % 3 == 0 else 5
    fill_rect(g, 29, 40, 35, 45, 5)
    return g


def build_mon_ghost():
    """2: Ghost family (7=sheet light, 6=sheet shadow, 4=hat/trim, 5=tongue/eyes, 3=glint)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Pointy wizard hat on ghost
    for y in range(6, 20):
        hw = (y - 6) * 0.9 + 1
        for x in range(int(32 - hw), int(32 + hw)):
            if 0 <= x < S:
                g[y][x] = 4 if y >= 17 else 14
    # Floating wavy ghost sheet
    for y in range(19, 57):
        hw = 15 + int(4 * math.sin((y - 19) * 0.12))
        wave = int(4 * math.sin(y * 0.35)) if y > 44 else 0
        for x in range(32 - hw, 32 + hw):
            if 0 <= x < S:
                if y > 51 and ((x + wave) % 8 < 3):
                    continue
                g[y][x] = 7 if x < 34 else 6
    # Spooky outstretched arms
    draw_line_thick(g, 19, 32, 9, 26, 3, 7)
    draw_line_thick(g, 45, 32, 55, 26, 3, 6)
    g = add_outline(g)
    # Eyes & mischievous mouth + tongue
    for cx in (26, 37):
        fill_ellipse(g, cx, 28, 3.0, 3.5, 1)
        g[27][cx] = 4; g[28][cx] = 3
    fill_ellipse(g, 32, 38, 6.0, 4.0, 1)
    fill_ellipse(g, 32, 41, 3.5, 4.0, 5)
    return g


def build_mon_wizard():
    """3: Wizard/Magician family (6=robe main, 7=robe highlight, 14=hat/cape, 4=gold trim/orb, 8=face, 3=beard)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Tall pointed mage hat
    for y in range(5, 21):
        hw = (y - 5) * 0.85 + 1
        for x in range(int(31 - hw), int(33 + hw)):
            if 0 <= x < S:
                g[y][x] = 4 if y in (18, 19) else (14 if x >= 31 else 6)
    # Hat brim
    fill_ellipse(g, 32, 20, 17, 3.2, 14)
    # Face & long white beard
    fill_rect(g, 25, 22, 39, 31, 8)
    for y in range(28, 41):
        hw = max(1, 7 - (y - 28) // 2)
        fill_rect(g, 32 - hw, y, 32 + hw, y + 1, 3 if y % 2 == 0 else 13)
    # Robe body
    for y in range(30, 59):
        hw = 10 + (y - 30) // 3
        for x in range(32 - hw, 32 + hw):
            if 0 <= x < S:
                if abs(x - 32) <= 2:
                    g[y][x] = 4
                elif x < 32:
                    g[y][x] = 7 if (x + y) % 5 == 0 else 6
                else:
                    g[y][x] = 6 if y % 3 != 0 else 14
    # Magic wand with glowing star
    draw_line_thick(g, 50, 18, 50, 56, 1, 9)
    fill_ellipse(g, 50, 15, 4.5, 4.5, 4)
    fill_ellipse(g, 50, 15, 2.0, 2.0, 3)
    g = add_outline(g)
    # Eyes
    g[25][28] = g[25][29] = 1; g[25][34] = g[25][35] = 1
    return g


def build_mon_scorpion():
    """4: Scorpion family (9=shell light, 10=shell dark, 5=claws/stinger, 4=eyes/highlights)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Curved venomous tail arched over back
    tail_pts = [(32, 36), (42, 28), (48, 18), (42, 10), (32, 9), (26, 13)]
    for i in range(len(tail_pts) - 1):
        draw_line_thick(g, tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0], tail_pts[i + 1][1], 3, 9 if i % 2 == 0 else 10)
    fill_ellipse(g, 24, 15, 3.5, 3.0, 5)
    g[17][22] = 3  # sharp stinger tip
    # Segmented carapace body
    fill_ellipse(g, 32, 40, 14, 10, 9)
    fill_ellipse(g, 32, 43, 12, 7, 10)
    for y in (36, 40, 44):
        fill_rect(g, 21, y, 43, y + 1, 1)
    # Giant pincers (left & right)
    draw_line_thick(g, 20, 38, 11, 28, 2, 9)
    draw_line_thick(g, 44, 38, 53, 28, 2, 9)
    fill_ellipse(g, 10, 24, 5.5, 6.0, 5)
    fill_ellipse(g, 54, 24, 5.5, 6.0, 5)
    fill_rect(g, 9, 18, 12, 24, 0)
    fill_rect(g, 52, 18, 55, 24, 0)
    # 6 jointed legs
    for dy in (0, 5, 10):
        draw_line_thick(g, 20, 42 + dy // 2, 10, 48 + dy // 2, 1, 10)
        draw_line_thick(g, 44, 42 + dy // 2, 54, 48 + dy // 2, 1, 10)
    g = add_outline(g)
    # Eyes
    fill_rect(g, 26, 33, 29, 36, 4)
    fill_rect(g, 35, 33, 38, 36, 4)
    g[34][27] = g[34][36] = 1
    return g


def build_mon_meda():
    """5: Meda/Druin family (11=shell light, 12=shell dark, 14=tentacles, 4=big eye, 5=pupil)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Tentacle legs underneath
    for sx, ex in [(20, 10), (26, 18), (32, 32), (38, 46), (44, 54)]:
        draw_line_thick(g, sx, 40, ex, 57, 2, 14)
    # Rounded armored dome body
    fill_ellipse(g, 32, 31, 18, 15, 11)
    fill_ellipse(g, 34, 35, 16, 11, 12)
    # Crown ridges
    for cx in (22, 32, 42):
        fill_ellipse(g, cx, 17, 4.0, 4.0, 11)
    g = add_outline(g)
    # Iconic giant cyclops eye
    fill_ellipse(g, 32, 30, 8.5, 7.5, 3)
    fill_ellipse(g, 32, 30, 5.0, 5.0, 4)
    fill_ellipse(g, 32, 30, 2.5, 3.0, 5)
    g[28][30] = 3
    return g


def build_mon_droll():
    """6: Droll/Slug family (14=body main, 15=body highlight, 11=eyestalks/slime, 4=eyes, 3=fangs)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Twin eyestalks
    draw_line_thick(g, 25, 25, 19, 12, 2, 14)
    draw_line_thick(g, 39, 25, 45, 12, 2, 14)
    fill_ellipse(g, 19, 11, 4.5, 4.5, 4)
    fill_ellipse(g, 45, 11, 4.5, 4.5, 4)
    # Blobby snail-slug body
    fill_ellipse(g, 32, 38, 18, 15, 14)
    fill_ellipse(g, 27, 33, 9, 8, 15)
    fill_ellipse(g, 32, 51, 22, 6, 11)  # slimy base
    g = add_outline(g)
    # Pupils
    fill_ellipse(g, 19, 11, 2.0, 2.0, 1)
    fill_ellipse(g, 45, 11, 2.0, 2.0, 1)
    # Wide toothy grin
    fill_ellipse(g, 32, 40, 10, 4.5, 1)
    for x in range(25, 40, 3):
        g[37][x] = 3; g[38][x] = 3
    return g


def build_mon_skeleton():
    """7: Skeleton family (3=bone light, 13=bone shadow, 6=armor/shield, 5=shield emblem, 4=hilt)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    fill_ellipse(g, 31.5, 17.5, 7.5, 8.0, 3)
    for y in range(10, 26):
        for x in range(34, 40):
            if g[y][x] == 3: g[y][x] = 13
    for y in range(15, 19):
        for x in (27, 28, 29, 34, 35, 36): g[y][x] = 1
    g[20][31] = g[20][32] = 1
    for x in range(27, 37, 2): g[23][x] = 1
    for y in range(26, 44):
        for x in range(22, 42): g[y][x] = 6 if y >= 32 else (3 if y % 3 != 0 else 1)
    for y in range(44, 58):
        for x in range(24, 29): g[y][x] = 3 if x < 27 else 13
        for x in range(35, 40): g[y][x] = 3 if x < 38 else 13
    for y in range(12, 38): g[y][14] = 3; g[y][15] = 13
    for x in range(11, 19): g[38][x] = 4
    for y in range(39, 44): g[y][14] = g[y][15] = 9
    for y in range(26, 46):
        for x in range(44, 56):
            if y < 42 or abs(x - 50) <= (46 - y) * 1.5:
                g[y][x] = 5 if (x in (49, 50) or y in (35, 36)) else 6
    return add_outline(g)


def build_mon_wolf():
    """8: Lycanthrope/Wolflord family (9=fur light, 10=fur dark, 8=snout/belly, 5=eyes/claws, 3=fangs)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Pointed wolf ears
    for i in range(9):
        fill_rect(g, 20 + i // 2, 7 + i, 25 + i // 2, 8 + i, 9)
        fill_rect(g, 39 - i // 2, 7 + i, 44 - i // 2, 8 + i, 10)
    # Wolf head & snout
    fill_ellipse(g, 32, 19, 10, 8, 9)
    fill_ellipse(g, 32, 23, 6, 4, 8)
    # Muscular werewolf torso & furry chest
    fill_ellipse(g, 32, 37, 13, 12, 9)
    fill_ellipse(g, 32, 38, 7, 8, 8)
    # Clawed arms raised
    draw_line_thick(g, 20, 32, 10, 23, 3, 9)
    draw_line_thick(g, 44, 32, 54, 23, 3, 10)
    for cx in (7, 9, 11, 53, 55, 57):
        g[20][cx] = 3; g[21][cx] = 3
    # Strong legs
    fill_rect(g, 22, 46, 29, 59, 9)
    fill_rect(g, 35, 46, 42, 59, 10)
    g = add_outline(g)
    # Fierce eyes & fangs
    fill_rect(g, 26, 16, 29, 19, 5)
    fill_rect(g, 35, 16, 38, 19, 5)
    g[17][27] = g[17][36] = 4
    g[25][29] = g[25][34] = 3
    return g


def build_mon_golem():
    """9: Golem family (9=brick light, 10=brick shadow, 4=eyes, 2=mortar)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    for y in range(8, 22):
        for x in range(22, 42):
            g[y][x] = 2 if (y % 4 == 0 or (x + (y // 4) * 3) % 6 == 0) else (9 if x < 34 else 10)
    for y in range(22, 46):
        for x in range(16, 48):
            g[y][x] = 2 if (y % 5 == 0 or (x + (y // 5) * 4) % 8 == 0) else (9 if x < 36 else 10)
    for y in range(24, 50):
        for x in range(6, 16): g[y][x] = 2 if y % 5 == 0 else 9
        for x in range(48, 58): g[y][x] = 2 if y % 5 == 0 else 10
    for y in range(46, 60):
        for x in range(18, 29): g[y][x] = 2 if y % 5 == 0 else 9
        for x in range(35, 46): g[y][x] = 2 if y % 5 == 0 else 10
    g = add_outline(g)
    for y in range(13, 17):
        for x in (26, 27, 28, 35, 36, 37): g[y][x] = 4
    return g


def build_mon_chimera():
    """10: Chimera/Wyvern family (11=feathers/body, 12=body dark, 5=crest/wings, 4=beak/belly, 3=eyes)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Spread bird wings
    for y in range(14, 38):
        for x in range(4, 23):
            if y >= 14 + (23 - x) // 3 and y <= 36 - abs(x - 12) // 2:
                g[y][x] = 5 if (x + y) % 3 != 0 else 4
        for x in range(41, 60):
            if y >= 14 + (x - 41) // 3 and y <= 36 - abs(x - 52) // 2:
                g[y][x] = 5 if (x + y) % 3 != 0 else 4
    # Serpentine bird body & coiled tail
    fill_ellipse(g, 32, 36, 11, 13, 11)
    fill_ellipse(g, 32, 38, 6, 9, 4)
    draw_line_thick(g, 32, 48, 42, 56, 3, 12)
    draw_line_thick(g, 42, 56, 24, 58, 2, 11)
    # Bird head + crest + sharp beak
    fill_ellipse(g, 32, 18, 8.5, 7.5, 11)
    fill_rect(g, 29, 7, 35, 12, 5)
    for i in range(6):
        fill_rect(g, 30, 21 + i, 34 - i // 2, 22 + i, 4)
    g = add_outline(g)
    # Eyes
    fill_rect(g, 26, 16, 29, 19, 3); g[17][27] = 1
    fill_rect(g, 35, 16, 38, 19, 3); g[17][36] = 1
    return g


def build_mon_knight():
    """11: Armored Knight family (13=steel light, 2=steel dark, 6=plume/cape, 4=gold trim, 5=visor glow)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Helmet plume
    fill_ellipse(g, 32, 8, 6, 4, 5)
    # Great helm
    fill_rect(g, 24, 11, 40, 25, 13)
    fill_rect(g, 34, 11, 40, 25, 2)
    fill_rect(g, 25, 16, 39, 19, 1)  # visor slit
    g[17][28] = g[17][29] = 5; g[17][34] = g[17][35] = 5
    # Flowing cape behind armor
    fill_rect(g, 17, 26, 47, 52, 6)
    # Plate armor torso & pauldrons
    fill_ellipse(g, 20, 29, 6, 5, 13)
    fill_ellipse(g, 44, 29, 6, 5, 2)
    fill_rect(g, 22, 26, 42, 45, 13)
    fill_rect(g, 33, 26, 42, 45, 2)
    fill_rect(g, 22, 34, 42, 36, 4)  # gold belt
    # Greaves
    fill_rect(g, 23, 45, 30, 59, 13)
    fill_rect(g, 34, 45, 41, 59, 2)
    # Battle Axe / Broadsword on left
    for y in range(10, 44): g[y][11] = 3; g[y][12] = 13
    fill_ellipse(g, 9, 16, 5, 6, 13)
    fill_rect(g, 8, 43, 16, 45, 4)
    # Heater Shield on right
    fill_rect(g, 45, 28, 57, 46, 6)
    fill_rect(g, 50, 29, 52, 45, 4)
    fill_rect(g, 46, 35, 56, 37, 4)
    return add_outline(g)


def build_mon_dragon():
    """12: Dragon family (11=scales light, 12=scales dark, 4=belly/horns, 5=wings/eyes, 3=fangs)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    for y in range(8, 36):
        for x in range(4, 22):
            if y >= 10 + (22 - x) // 2 and y <= 34 - abs(x - 12) // 2:
                g[y][x] = 5 if (x + y) % 4 != 0 else 12
        for x in range(42, 60):
            if y >= 10 + (x - 42) // 2 and y <= 34 - abs(x - 52) // 2:
                g[y][x] = 5 if (x + y) % 4 != 0 else 12
    fill_ellipse(g, 32, 16, 8.5, 7.5, 11)
    for y in range(18, 24):
        for x in range(24, 40):
            if g[y][x] == 11: g[y][x] = 12
    for i in range(6):
        g[6 + i][22 + i] = 4; g[6 + i][23 + i] = 3
        g[6 + i][41 - i] = 4; g[6 + i][40 - i] = 3
    for y in range(24, 56):
        for x in range(18, 46):
            if (x - 32) ** 2 / 196.0 + (y - 40) ** 2 / 256.0 <= 1.0:
                if 26 <= x <= 38 and y >= 28:
                    g[y][x] = 4 if y % 3 != 0 else 9
                else:
                    g[y][x] = 11 if x < 34 else 12
    for x in (18, 20, 22, 41, 43, 45):
        for y in range(54, 60): g[y][x] = 3
    g = add_outline(g)
    for x in (26, 27, 36, 37): g[14][x] = 5; g[15][x] = 4
    for x in (28, 30, 33, 35): g[20][x] = 3
    return g


def build_mon_boss():
    """13: Dragonlord Form 1 (14=robe purple, 6=cape, 4=crown/staff gem, 8=face, 5=sash/eyes)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    for y in range(8, 22):
        for x in range(22, 42):
            if y < 14 and (x < 26 or x > 37):
                g[y][x] = 4
            elif 24 <= x <= 39:
                g[y][x] = 14 if y < 15 else 8
    for y in range(22, 58):
        half_w = 10 + (y - 22) // 3
        for x in range(32 - half_w, 32 + half_w):
            if 0 <= x < S:
                if abs(x - 32) <= 3:
                    g[y][x] = 4 if y % 4 == 0 else 5
                elif abs(x - 32) >= half_w - 3:
                    g[y][x] = 6
                else:
                    g[y][x] = 14
    for y in range(14, 58): g[y][50] = 9; g[y][51] = 4
    for y in range(10, 16):
        for x in range(48, 54): g[y][x] = 7 if (x + y) % 2 == 0 else 3
    g = add_outline(g)
    g[17][28] = g[17][29] = 5
    g[17][34] = g[17][35] = 5
    return g


def build_mon_truedl():
    """14: True Dragonlord Form 2 (Dedicated Giant Boss! 14=purple scales, 6=royal blue dark, 7=wing glow, 4=gold belly/horns, 5=crimson eyes/fire)."""
    S = 64
    g = [[0] * S for _ in range(S)]
    # Massive bat-dragon wings spanning full 64px width!
    for y in range(4, 42):
        for x in range(2, 23):
            if y >= 5 + (22 - x) // 2 and y <= 40 - abs(x - 10) // 2:
                g[y][x] = 7 if (x + y) % 5 == 0 else (6 if y > 22 else 14)
        for x in range(41, 62):
            if y >= 5 + (x - 41) // 2 and y <= 40 - abs(x - 53) // 2:
                g[y][x] = 7 if (x + y) % 5 == 0 else (6 if y > 22 else 14)
    # Crowned serpentine neck & horned dragon head
    fill_ellipse(g, 32, 16, 10, 8, 14)
    for i in range(8):
        g[4 + i][20 + i] = 4; g[4 + i][21 + i] = 3
        g[4 + i][43 - i] = 4; g[4 + i][42 - i] = 3
    # Colossal dragon torso with golden armored scales
    fill_ellipse(g, 32, 41, 16, 17, 14)
    for y in range(27, 56):
        for x in range(24, 40):
            if ((x - 32) / 14.0) ** 2 + ((y - 41) / 16.0) ** 2 <= 1.0:
                g[y][x] = 4 if y % 3 != 0 else 13
    # Massive clawed talons
    for x in (14, 16, 18, 20, 43, 45, 47, 49):
        for y in range(54, 61): g[y][x] = 3
    g = add_outline(g)
    # Blazing red eyes & jaws
    fill_rect(g, 25, 13, 29, 16, 5); g[14][26] = 4
    fill_rect(g, 35, 13, 39, 16, 5); g[14][37] = 4
    fill_rect(g, 26, 20, 38, 23, 5)
    for x in (27, 29, 32, 35, 37): g[20][x] = 3
    return g


def make_lut(overrides):
    lut = list(range(16))
    for k, v in overrides.items():
        if 1 <= k <= 15:
            lut[k] = v & 0x0F
    return lut


# All 40 Canonical FC Dragon Quest 1 Monsters (ID 0..39)
MONSTER_LUTS = [
    # Slime family (0..2) -> shape "slime"
    ("Lut00_Slime",         "slime",    make_lut({})),                                      # 0: スライム (青)
    ("Lut01_SlimeBeth",     "slime",    make_lut({6: 5, 7: 4, 5: 1})),                      # 1: スライムベス (赤橙)
    ("Lut02_MetalSlime",    "slime",    make_lut({6: 13, 7: 3, 5: 2})),                     # 2: メタルスライム (銀)
    # Drakee family (3..5) -> shape "drakee"
    ("Lut03_Drakee",        "drakee",   make_lut({})),                                      # 3: ドラキー (青紫)
    ("Lut04_MagiDrakee",    "drakee",   make_lut({6: 5, 7: 8, 14: 4})),                     # 4: メイジドラキー (紅金)
    ("Lut05_Drakeema",      "drakee",   make_lut({6: 14, 7: 15, 14: 7, 4: 5})),             # 5: ドラキーマ (紫紅)
    # Ghost family (6..8) -> shape "ghost"
    ("Lut06_Ghost",         "ghost",    make_lut({})),                                      # 6: ゴースト (水色)
    ("Lut07_MetroGhost",    "ghost",    make_lut({7: 15, 6: 14, 14: 5})),                   # 7: メトロゴースト (紫紅)
    ("Lut08_HellGhost",     "ghost",    make_lut({7: 4, 6: 9, 14: 5, 5: 7})),               # 8: ヘルゴースト (金茶)
    # Wizard family (9..11) -> shape "wizard"
    ("Lut09_Wizard",        "wizard",   make_lut({})),                                      # 9: まほうつかい (青)
    ("Lut10_Warlock",       "wizard",   make_lut({6: 12, 7: 11, 14: 9, 4: 5})),             # 10: まどうし (深緑)
    ("Lut11_Archmage",      "wizard",   make_lut({6: 5, 7: 15, 14: 14, 4: 4})),             # 11: だいまどう (紅紫)
    # Scorpion family (12..14) -> shape "scorpion"
    ("Lut12_Scorpion",      "scorpion", make_lut({})),                                      # 12: おおさそり (赤茶)
    ("Lut13_MetalScorp",    "scorpion", make_lut({9: 13, 10: 2, 5: 7})),                    # 13: てつのさそり (鉄銀)
    ("Lut14_RogueScorp",    "scorpion", make_lut({9: 14, 10: 6, 5: 4})),                    # 14: しのさそり (紫紺)
    # Meda family (15..16) -> shape "meda"
    ("Lut15_Meda",          "meda",     make_lut({})),                                      # 15: メーダ (緑紫)
    ("Lut16_MedaLord",      "meda",     make_lut({11: 5, 12: 10, 14: 4, 4: 7})),            # 16: メーダロード (紅金)
    # Droll family (17..18) -> shape "droll"
    ("Lut17_Droll",         "droll",    make_lut({})),                                      # 17: ドロル (紫緑)
    ("Lut18_DrollMage",     "droll",    make_lut({14: 6, 15: 7, 11: 4})),                   # 18: ドロルメイジ (蒼金)
    # Skeleton family (19..21) -> shape "skel"
    ("Lut19_Skeleton",      "skel",     make_lut({})),                                      # 19: がいこつ (青鎧)
    ("Lut20_Wraith",        "skel",     make_lut({6: 12, 5: 4, 3: 7})),                     # 20: しりょう (緑蒼)
    ("Lut21_WraithKnight",  "skel",     make_lut({6: 5, 5: 4, 3: 13, 13: 2})),              # 21: しりょうのきし (紅銀)
    # Lycanthrope family (22..24) -> shape "wolf"
    ("Lut22_Wolf",          "wolf",     make_lut({})),                                      # 22: リカント (茶毛)
    ("Lut23_WolfLord",      "wolf",     make_lut({9: 6, 10: 2, 8: 13})),                    # 23: リカントマムル (蒼銀)
    ("Lut24_KillerWolf",    "wolf",     make_lut({9: 5, 10: 14, 8: 4})),                    # 24: キラーリカント (紅金)
    # Golem family (25..27) -> shape "golem"
    ("Lut25_Goldman",       "golem",    make_lut({9: 4, 10: 9, 4: 3, 2: 10})),              # 25: ゴールドマン (黄金)
    ("Lut26_Golem",         "golem",    make_lut({})),                                      # 26: ゴーレム (煉瓦/BOSS)
    ("Lut27_Stoneman",      "golem",    make_lut({9: 13, 10: 2, 4: 5})),                    # 27: ストーンマン (石灰)
    # Chimera family (28..30) -> shape "chimera"
    ("Lut28_Chimera",       "chimera",  make_lut({})),                                      # 28: キメラ (緑赤)
    ("Lut29_MagiChimera",   "chimera",  make_lut({11: 6, 12: 14, 5: 7})),                   # 29: メイジキメラ (蒼水)
    ("Lut30_StarChimera",   "chimera",  make_lut({11: 15, 12: 14, 5: 4, 4: 3})),            # 30: スターキメラ (桃金)
    # Knight family (31..34) -> shape "knight"
    ("Lut31_Knight",        "knight",   make_lut({})),                                      # 31: よろいのきし (銀青)
    ("Lut32_ShadowKnight",  "knight",   make_lut({13: 2, 2: 1, 6: 14, 4: 13, 5: 4})),       # 32: かげのきし (漆黒)
    ("Lut33_AxeKnight",     "knight",   make_lut({13: 14, 2: 6, 6: 5, 4: 4})),              # 33: あくまのきし (紫紅/BOSS)
    ("Lut34_DeathKnight",   "knight",   make_lut({13: 5, 2: 10, 6: 14, 4: 7, 5: 4})),       # 34: しにがみのきし (紅紫)
    # Dragon family (35..37) -> shape "dragon"
    ("Lut35_GreenDragon",   "dragon",   make_lut({})),                                      # 35: ドラゴン (緑/BOSS)
    ("Lut36_BlueDragon",    "dragon",   make_lut({11: 6, 12: 2, 5: 7, 4: 13})),             # 36: キースドラゴン (蒼氷)
    ("Lut37_RedDragon",     "dragon",   make_lut({11: 5, 12: 10, 5: 4, 4: 8})),             # 37: ダースドラゴン (真紅)
    # Dragonlord Form 1 & Form 2 (38..39)
    ("Lut38_Dragonlord1",   "boss",     make_lut({})),                                      # 38: りゅうおう (紫紅/ラスボス1)
    ("Lut39_Dragonlord2",   "truedl",   make_lut({})),                                      # 39: りゅうおう(しん) (専用巨龍/ラスボス2)
]


def write_luts():
    path = os.path.join(OUT_DIR, "dq1_mon_luts.inc")
    with open(path, "w") as f:
        f.write("; Auto-generated by tools/gen_dq1_battle_assets.py\n")
        f.write("; Complete 40 FC DQ1 Monsters (39 unique + Dragonlord Form 2) using 15 base shapes!\n\n")
        f.write("MonLutTable:\n")
        for label, _shape, lut in MONSTER_LUTS:
            vals = ", ".join(f"0x{b:02X}" for b in lut)
            f.write(f"{label}:\n    db {vals}\n")
    print(f"Generated {len(MONSTER_LUTS)} monster LUTs ({len(MONSTER_LUTS) * 16}B) -> {path}")


def write_contact_sheet(shapes):
    """Render an 8x5 contact sheet of ALL 40 monsters (with Color LUTs applied) on black BG."""
    cols, rows = 8, 5
    cell = 68  # 64x64 + 2px black border each side
    W, H = cols * cell, rows * cell
    rgb = bytearray(W * H * 3)
    # Subtle dark grid lines
    for y in range(H):
        for x in range(W):
            if x % cell == 0 or y % cell == 0:
                idx = (y * W + x) * 3
                rgb[idx] = 28; rgb[idx + 1] = 28; rgb[idx + 2] = 44
    for i, (_lbl, shape_key, lut) in enumerate(MONSTER_LUTS):
        gx = (i % cols) * cell + 2
        gy = (i // cols) * cell + 2
        grid = shapes[shape_key]
        for y in range(64):
            for x in range(64):
                c = lut[grid[y][x]]
                if c != 0:
                    r, g_, b = PAL_RGB8[c]
                    idx = ((gy + y) * W + (gx + x)) * 3
                    rgb[idx] = r; rgb[idx + 1] = g_; rgb[idx + 2] = b
    out_png = os.path.join(DOCS_DIR, "dq1_monsters_40_sheet.png")
    write_png_rgb(out_png, W, H, bytes(rgb))
    print(f"Generated 40-monster contact sheet ({W}x{H}) -> {out_png}")


def write_manifest():
    """Export a ready-to-use manifest template for dq1_asset_pipeline.py custom black-BG sheet imports."""
    by_shape = {}
    for lbl, shape_key, lut in MONSTER_LUTS:
        remap = {str(k): v for k, v in enumerate(lut) if k != v}
        by_shape.setdefault(shape_key, []).append({"label": lbl, "remap": remap})
    manifest = {
        "note": "Point 'source' to any black-BG BMP/PPM/PNG sheet (or individual image) and run: python3 tools/dq1_asset_pipeline.py --manifest assets/dq1_monsters_manifest.json",
        "monsters": [
            {
                "id": f"dq1_mon_{shape_key}",
                "source": f"assets/custom/{shape_key}.bmp",
                "size": 64,
                "variants": variants,
            }
            for shape_key, variants in by_shape.items()
        ],
    }
    p = os.path.join(OUT_DIR, "dq1_monsters_manifest.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Generated custom-import manifest ({len(by_shape)} shapes) -> {p}")


def main():
    from dq1_monster_pixels import ALL_MONSTER_SHAPES, decode_sprite_32x32_to_64x64

    bgs = [
        ("dq1_bg_field.bin", build_bg_field()),
        ("dq1_bg_cave.bin", build_bg_cave()),
    ]
    for name, grid in bgs:
        data = pack_4bpp(grid)
        with open(os.path.join(OUT_DIR, name), "wb") as f:
            f.write(data)
        print(f"Generated {name} ({len(data)} bytes)")

    shapes = {
        key: decode_sprite_32x32_to_64x64(rows)
        for key, rows in ALL_MONSTER_SHAPES.items()
    }
    for key, grid in shapes.items():
        data = pack_4bpp(grid)
        name = f"dq1_mon_{key}.bin"
        with open(os.path.join(OUT_DIR, name), "wb") as f:
            f.write(data)
        print(f"Generated {name} ({len(data)} bytes) [32x32->64x64 pixel-art]")

    write_luts()
    write_contact_sheet(shapes)
    write_manifest()


if __name__ == "__main__":
    main()
