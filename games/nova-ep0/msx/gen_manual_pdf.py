#!/usr/bin/env python3
"""
Generate a 1-page A4 Landscape MSXdev2026 English Manual / Quick-Reference PDF
designed specifically for single-sheet landscape reading with card layout & icons.
Output: ../docs/MANUAL_MSXDEV2026_EN.pdf
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
import gen_assets as ga

# A4 Landscape
PAGE_W = 841.89
PAGE_H = 595.28
MARGIN_X = 24.0
FULL_W = PAGE_W - 2 * MARGIN_X  # 793.89

ORB_PIXELS = [
    "................",
    "................",
    "......####......",
    "....########....",
    "...##########...",
    "...###....###...",
    "..##........##..",
    "..############..",
    "..############..",
    "..############..",
    "...##########...",
    "...##########...",
    "....########....",
    "......####......",
    "................",
    "................",
]

# 8x8 MSX1 Tile Patterns from main.c (scaled in draw_tile8)
PAT_FLOOR_ROWS = [
    "........",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    ".######.",
    "........",
]
PAT_PIT_ROWS = [
    "########",
    "#......#",
    "........",
    "........",
    "........",
    "........",
    "#......#",
    "########",
]
PAT_WALL_ROWS = [
    "#######.",
    "#######.",
    "#######.",
    "........",
    "###.####",
    "###.####",
    "###.####",
    "........",
]


def pdf_esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def load_png_rgb(path, crop=None):
    """Decode an 8-bit RGB PNG (color_type=2) into (w, h, zlib_rgb_bytes), optionally cropping (x0,y0,x1,y1)."""
    data = open(path, "rb").read()
    pos = 8
    idat = bytearray()
    w = h = 0
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
            assert bd == 8 and ct == 2, f"Unsupported PNG format: bd={bd}, ct={ct}"
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    bpp = 3
    stride = w * bpp
    out = bytearray(h * stride)
    for y in range(h):
        ftype = raw[y * (stride + 1)]
        row_in = raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)]
        row_out_off = y * stride
        prev_off = (y - 1) * stride
        for x in range(stride):
            a = out[row_out_off + x - bpp] if x >= bpp else 0
            b = out[prev_off + x] if y > 0 else 0
            c = out[prev_off + x - bpp] if (y > 0 and x >= bpp) else 0
            v = row_in[x]
            if ftype == 1:
                v = (v + a) & 0xFF
            elif ftype == 2:
                v = (v + b) & 0xFF
            elif ftype == 3:
                v = (v + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                v = (v + pr) & 0xFF
            out[row_out_off + x] = v
    if crop:
        x0, y0, x1, y1 = crop
        cw, ch = x1 - x0, y1 - y0
        cropped = bytearray(ch * cw * bpp)
        for cy in range(ch):
            src_off = (y0 + cy) * stride + x0 * bpp
            dst_off = cy * cw * bpp
            cropped[dst_off : dst_off + cw * bpp] = out[src_off : src_off + cw * bpp]
        return cw, ch, zlib.compress(bytes(cropped), 9)
    return w, h, zlib.compress(bytes(out), 9)


class Canvas:
    def __init__(self):
        self.cmds = []
        self.images = {}  # name -> (w, h, zlib_bytes)

    def add_image(self, name, path, crop=None):
        self.images[name] = load_png_rgb(path, crop=crop)

    def draw_image(self, name, x, y, w, h):
        self.cmds.append(f"q {w:.2f} 0 0 {h:.2f} {x:.2f} {y:.2f} cm /{name} Do Q")

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.7):
        self.cmds.append(f"{lw:.2f} w")
        if fill:
            self.cmds.append(f"{fill[0]:.3f} {fill[1]:.3f} {fill[2]:.3f} rg")
        if stroke:
            self.cmds.append(f"{stroke[0]:.3f} {stroke[1]:.3f} {stroke[2]:.3f} RG")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.cmds.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def line(self, x1, y1, x2, y2, color=(0.8, 0.8, 0.8), lw=0.6):
        self.cmds.append(f"{lw:.2f} w {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} RG")
        self.cmds.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def text(self, x, y, s, size=8.5, bold=False, color=(0.1, 0.1, 0.12), align="left"):
        font = "F2" if bold else "F1"
        est_w = len(s) * size * 0.50
        if align == "center":
            x -= est_w / 2.0
        elif align == "right":
            x -= est_w
        self.cmds.append(
            f"BT /{font} {size:.1f} Tf {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} rg "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm ({pdf_esc(s)}) Tj ET"
        )

    def draw_icon16(self, rows, ox, oy, size, primary_col, secondary_col=None):
        self.rect(ox, oy, size, size, fill=(0.05, 0.06, 0.08), stroke=primary_col, lw=0.9)
        pad = size * 0.10
        inner = size - 2 * pad
        px = inner / 16.0
        ix, iy = ox + pad, oy + pad
        for r in range(16):
            row = rows[r]
            py = iy + (15 - r) * px
            col_i = 0
            while col_i < 16:
                ch = row[col_i]
                if ch in ("#", "2"):
                    col = secondary_col if (ch == "2" and secondary_col) else primary_col
                    c2 = col_i + 1
                    while c2 < 16 and row[c2] == ch:
                        c2 += 1
                    self.rect(ix + col_i * px, py, (c2 - col_i) * px, px + 0.04, fill=col)
                    col_i = c2
                else:
                    col_i += 1

    def draw_tile8(self, rows, ox, oy, size, fg_col, bg_col=(0.05, 0.06, 0.08), border_col=(0.45, 0.48, 0.54)):
        self.rect(ox, oy, size, size, fill=bg_col, stroke=border_col, lw=0.7)
        pad = size * 0.08
        inner = size - 2 * pad
        px = inner / 8.0
        ix, iy = ox + pad, oy + pad
        for r in range(8):
            row = rows[r]
            py = iy + (7 - r) * px
            col_i = 0
            while col_i < 8:
                if row[col_i] == "#":
                    c2 = col_i + 1
                    while c2 < 8 and row[c2] == "#":
                        c2 += 1
                    self.rect(ix + col_i * px, py, (c2 - col_i) * px, px + 0.04, fill=fg_col)
                    col_i = c2
                else:
                    col_i += 1

    def card(self, x, top_y, w, h, title):
        # Card background + subtle border + dark header strip
        self.rect(x, top_y - h, w, h, fill=(0.985, 0.988, 0.992), stroke=(0.76, 0.80, 0.85), lw=0.7)
        self.rect(x, top_y - 16, w, 16, fill=(0.12, 0.16, 0.22))
        self.text(x + 7, top_y - 11.5, title, size=8.6, bold=True, color=(0.98, 0.86, 0.35))
        return top_y - 26

    def stream(self):
        return "\n".join(self.cmds).encode("latin-1", errors="replace")


def write_pdf(pages, out_path):
    objs = []

    def add_obj(body):
        objs.append(body)
        return len(objs)

    f1 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    f2 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    pages_id = add_obj(b"")
    page_ids = []
    for cv in pages:
        xobj_entries = []
        for iname, (iw, ih, zdata) in cv.images.items():
            xid = add_obj(
                f"<< /Type /XObject /Subtype /Image /Width {iw} /Height {ih} "
                f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode /Length {len(zdata)} >>\nstream\n".encode("latin-1")
                + zdata
                + b"\nendstream"
            )
            xobj_entries.append(f"/{iname} {xid} 0 R")
        xobj_dict = f"/XObject << {' '.join(xobj_entries)} >> " if xobj_entries else ""
        data = cv.stream()
        cid = add_obj(f"<< /Length {len(data)} >>\nstream\n".encode("latin-1") + data + b"\nendstream")
        pid = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
            f"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R >> {xobj_dict}>> "
            f"/Contents {cid} 0 R >>".encode("latin-1")
        )
        page_ids.append(pid)
    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs[pages_id - 1] = f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("latin-1")
    cat = add_obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))

    with open(out_path, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, body in enumerate(objs, 1):
            offsets.append(f.tell())
            f.write(f"{idx} 0 obj\n".encode("latin-1") + body + b"\nendobj\n")
        xref = f.tell()
        f.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
        for off in offsets[1:]:
            f.write(f"{off:010d} 00000 n \n".encode("latin-1"))
        f.write(f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("latin-1"))


def main():
    sprite_data = ga.load_sprites()
    unit_sprites = sprite_data["UNIT_SPRITES"]
    bust_sprites = sprite_data["BUST_SPRITES"]

    c = Canvas()

    # ==================== TOP BANNER ====================
    c.rect(MARGIN_X, PAGE_H - 64, FULL_W, 42, fill=(0.06, 0.12, 0.09), stroke=(0.18, 0.72, 0.34), lw=1.2)
    c.text(PAGE_W / 2, PAGE_H - 38, "ADVENTURES OF NOVA: ARCADIA RUINS", size=16.5, bold=True, color=(0.25, 0.88, 0.42), align="center")
    c.text(
        PAGE_W / 2,
        PAGE_H - 54,
        "OFFICIAL INSTRUCTION MANUAL (MSXdev2026)  |  Tactical Puzzle-Strategy on a 9x5 Grid  |  12 Stages x 2 Modes",
        size=8.4,
        bold=True,
        color=(0.90, 0.92, 0.94),
        align="center",
    )

    # ==================== ROW 1: 3 TOP CARDS ====================
    r1_top = PAGE_H - 72  # 523.28
    r1_h = 74
    gap = 10.0
    w_obj = 248.0
    w_ctrl = 278.0
    w_diff = FULL_W - w_obj - w_ctrl - 2 * gap  # 247.89

    # Card 1: Story & Goal (fill width cleanly)
    x1 = MARGIN_X
    y = c.card(x1, r1_top, w_obj, r1_h, "1. STORY & OBJECTIVE")
    for ln in [
        "Arcadia has fallen to the Reaper and its monster legions.",
        "Lead Nova (SWAP staff) and three loyal beasts across a",
        "9x5 tactical grid. Outsmart deterministic enemy AI and",
        "defeat every REAPER Boss within each stage's PAR turns.",
    ]:
        c.text(x1 + 7, y, ln, size=8.1)
        y -= 12.2

    # Card 2: Controls
    x2 = x1 + w_obj + gap
    y = c.card(x2, r1_top, w_ctrl, r1_h, "2. CONTROLS (KEYBOARD)")
    ctrls = [
        ("Title", "UP/DN: Select | L/R: Value | SPACE/ENT: Go"),
        ("Arrows", "Move cursor across the 9x5 arena"),
        ("SPACE/Z", "Select Ally / Move (Cyan) or Attack (Red)"),
        ("ESC", "Menu: SWAP, WAIT, CANCEL, END TRN, RESET"),
    ]
    for k, v in ctrls:
        c.text(x2 + 7, y, k, size=8.0, bold=True, color=(0.10, 0.30, 0.50))
        c.text(x2 + 52, y, v, size=7.8)
        y -= 12.2

    # Card 3: Difficulty Modes
    x3 = x2 + w_ctrl + gap
    y = c.card(x3, r1_top, w_diff, r1_h, "3. EASY vs. HARD MODE")
    c.text(x3 + 58, y + 1, "EASY", size=7.9, bold=True, color=(0.12, 0.55, 0.28))
    c.text(x3 + 148, y + 1, "HARD", size=7.9, bold=True, color=(0.75, 0.18, 0.15))
    y -= 11.5
    for lbl, e_txt, h_txt in [
        ("Over PAR", "Continue play", "TIME UP! (Loss)"),
        ("Evolved Hit", "Devolves (survives)", "1-Hit KO"),
        ("Threat", "Red dots shown", "Hidden"),
    ]:
        c.text(x3 + 7, y, lbl, size=7.7, bold=True, color=(0.25, 0.28, 0.32))
        c.text(x3 + 58, y, e_txt, size=7.7)
        c.text(x3 + 148, y, h_txt, size=7.7)
        y -= 12.0

    # ==================== ROW 2: ALLY EVOLUTION PAIRS + ENEMIES & LARGE SCREEN ====================
    r2_top = r1_top - r1_h - 8  # 441.28
    r2_h = 294
    w_ally = 446.0
    w_enem = FULL_W - w_ally - gap  # 337.89

    # Left Main Card: Ally Units & Yellow Orb Evolution
    y = c.card(MARGIN_X, r2_top, w_ally, r2_h, "4. ALLY UNITS & YELLOW ORB EVOLUTION")

    # Yellow Orb Banner inside Ally card
    c.rect(MARGIN_X + 6, y - 20, w_ally - 12, 26, fill=(0.99, 0.97, 0.88), stroke=(0.88, 0.74, 0.22), lw=0.6)
    c.draw_icon16(ORB_PIXELS, MARGIN_X + 10, y - 18, 22, (0.98, 0.86, 0.25))
    c.text(MARGIN_X + 38, y - 4, "YELLOW ORB: Landing on an Orb EVOLVES a [NORMAL] Beast -> [EVOLVED]", size=7.9, bold=True, color=(0.45, 0.32, 0.05))
    c.text(MARGIN_X + 38, y - 15, "form AND immediately grants an EXTRA ACTION in the same turn!", size=7.8, color=(0.30, 0.22, 0.05))
    y -= 31

    # Nova (Leader) row
    nova_rows = bust_sprites["summoner"]["frames"][0] if "summoner" in bust_sprites else unit_sprites["summoner"]["frames"][0]
    c.draw_icon16(nova_rows, MARGIN_X + 8, y - 20, 26, (0.18, 0.80, 0.36), (0.95, 0.84, 0.25))
    c.text(MARGIN_X + 40, y - 4, "NOVA [Leader]", size=8.5, bold=True, color=(0.10, 0.42, 0.20))
    c.text(MARGIN_X + 114, y - 4, "Move 2  |  Non-combat  |  Game Over if Nova falls.", size=8.0)
    c.text(MARGIN_X + 40, y - 17, "SWAP (ESC menu, 1/turn): Swap w/ adjacent Ally or Yellow Orb.", size=7.9)
    y -= 31

    # Comparison Column Headers
    half_w = (w_ally - 18) / 2.0
    rx = MARGIN_X + half_w + 14
    c.rect(MARGIN_X + 6, y - 10, half_w - 6, 13, fill=(0.91, 0.94, 0.97))
    c.text(MARGIN_X + 12, y - 6.5, "NORMAL FORM", size=7.6, bold=True, color=(0.12, 0.26, 0.44))
    c.rect(rx - 4, y - 10, half_w - 4, 13, fill=(0.95, 0.91, 0.97))
    c.text(rx + 2, y - 6.5, "EVOLVED FORM [EVOLVED] (ORB)", size=7.6, bold=True, color=(0.48, 0.16, 0.54))
    y -= 17

    # 3 Normal -> Evolved paired comparison cards
    pairs = [
        (
            ("wolf", (0.28, 0.85, 0.92), "WOLF", "Move: 3 | Melee: 1", "Standard ground beast.", "Blocked by Pits & Walls."),
            ("fenrir", (0.28, 0.85, 0.92), "FENRIR", "Move: 4 | LEAP Attack", "Jumps 1 adj. Wall, Pit,", "or unit onto Floor / foe."),
        ),
        (
            ("griffon", (0.45, 0.55, 0.98), "HAWK", "Move: 3 | Low Flight", "Flies & lands on Pits (O).", "Blocked by slim Walls."),
            ("pegasus", (0.45, 0.55, 0.98), "PHOENIX", "Move: 3 | High Flight", "Crosses Pits & Walls.", "Cannot land on Walls."),
        ),
        (
            ("basilisk", (0.85, 0.40, 0.88), "LIZARD", "Move: 2 | Breath: 2", "+X hits 1st foe (over Wall).", "Melee 1 Up / Down / Back."),
            ("hydra", (0.85, 0.40, 0.88), "DRAGON", "Move: 2 | Pierce: 3", "+X pierces ALL in row.", "Melee 1 Up / Down / Back."),
        ),
    ]
    for left, right in pairs:
        c.rect(MARGIN_X + 6, y - 48, w_ally - 12, 51, fill=(0.965, 0.972, 0.982), stroke=(0.86, 0.89, 0.93), lw=0.5)

        lk, lc, ln, l1, l2, l3 = left
        l_rows = bust_sprites[lk]["frames"][0] if lk in bust_sprites else unit_sprites[lk]["frames"][0]
        c.draw_icon16(l_rows, MARGIN_X + 10, y - 38, 32, lc)
        c.text(MARGIN_X + 47, y - 9, ln, size=8.5, bold=True, color=(0.10, 0.22, 0.38))
        c.text(MARGIN_X + 47, y - 20.5, l1, size=7.6, bold=True, color=(0.20, 0.24, 0.30))
        c.text(MARGIN_X + 47, y - 31.5, l2, size=7.5)
        c.text(MARGIN_X + 47, y - 41.5, l3, size=7.5)

        ax = MARGIN_X + half_w - 6
        c.text(ax, y - 25, "->", size=10.0, bold=True, color=(0.72, 0.54, 0.08))

        rk, rc, rn, r1, r2, r3 = right
        r_rows = bust_sprites[rk]["frames"][0] if rk in bust_sprites else unit_sprites[rk]["frames"][0]
        c.draw_icon16(r_rows, rx, y - 38, 32, rc)
        c.text(rx + 37, y - 9, rn, size=8.5, bold=True, color=(0.50, 0.18, 0.55))
        c.text(rx + 37, y - 20.5, r1, size=7.6, bold=True, color=(0.24, 0.16, 0.30))
        c.text(rx + 37, y - 31.5, r2, size=7.5)
        c.text(rx + 37, y - 41.5, r3, size=7.5)

        y -= 58

    # Right Main Card: Enemies & AI (BOSS AT TOP) + Large Game Screen Overview
    ex = MARGIN_X + w_ally + gap
    enem_h = 138
    ey = c.card(ex, r2_top, w_enem, enem_h, "5. ENEMIES & AI (ALL MOVE 1 TILE / TURN)")
    enemies = [
        ("guardian", (0.95, 0.95, 0.98), "REAPER [BOSS]",
         "Blocks unevolved frontal (+X) hits! Holds throne (counter-attacks adj.)."),
        ("gargoyle", (0.82, 0.34, 0.28), "GARGOYLE",
         "Blocks unevolved +X hits! Attacks adj. ally; else guards REAPER (gx-1,gy)."),
        ("imp", (0.82, 0.34, 0.28), "GOBLIN",
         "Attacks adjacent ally; else advances 1 tile toward nearest ally (no Pit/Wall)."),
        ("ghost", (0.82, 0.34, 0.28), "GHOST",
         "Phases through Walls & Pits! Attacks adj. ally; else advances to nearest."),
    ]
    for key, col, name, desc in enemies:
        c.draw_icon16(unit_sprites[key]["frames"][0], ex + 7, ey - 16, 22, col)
        c.text(ex + 34, ey - 2, name, size=8.0, bold=True, color=(0.68, 0.16, 0.15))
        c.text(ex + 34, ey - 12.5, desc, size=7.3)
        ey -= 28.5

    # Large Game Screen Overview Card
    scr_top = r2_top - enem_h - 6
    scr_h = r2_h - enem_h - 6  # 150
    sy = c.card(ex, scr_top, w_enem, scr_h, "GAME SCREEN OVERVIEW (ACTUAL STAGE 01)")

    # Cropped active MSX1 SCREEN 2 area (244x186 -> 166x126.5 pt)
    scr_png = os.path.join(os.path.dirname(__file__), "stage01_msx.png")
    c.add_image("ImScr", scr_png, crop=(34, 18, 278, 204))
    mx, my, mw, mh = ex + 7, scr_top - scr_h + 4.5, 166.0, 126.5
    c.draw_image("ImScr", mx, my, mw, mh)
    c.rect(mx, my, mw, mh, stroke=(0.30, 0.35, 0.42), lw=0.7)

    # Callout legend on the right of the large screenshot
    lx = mx + mw + 8
    ly = sy - 2
    for lbl, d1, d2 in [
        ("Top Bar",     "Stage number, Turn / PAR,", "and Mode ([EASY]/[HARD])."),
        ("9x5 Arena",   "Allies, Enemies, Yellow Orb,", "Pits & slim Brick Walls."),
        ("Red Dots",    "Enemy threat range shown", "in Easy Mode (hidden Hard)."),
        ("Cursor",      "Green/Yellow box selects", "a unit or target tile."),
        ("Bottom HUD",  "Selected unit stats, tile", "type & tactical messages."),
    ]:
        c.text(lx, ly, lbl, size=7.6, bold=True, color=(0.10, 0.25, 0.42))
        c.text(lx, ly - 9.2, d1, size=7.1)
        c.text(lx, ly - 17.5, d2, size=7.1)
        ly -= 25.0

    # ==================== ROW 3: 3 BOTTOM CARDS ====================
    r3_top = r2_top - r2_h - 8  # 139.28
    r3_h = 108
    w_ter = 252.0
    w_area = 264.0
    w_tip = FULL_W - w_ter - w_area - 2 * gap  # 257.89

    # Bottom Left: Terrain with actual 8x8 tile icons
    bx1 = MARGIN_X
    by = c.card(bx1, r3_top, w_ter, r3_h, "6. TERRAIN OBJECTS & BREATH LINE")
    terr_items = [
        (PAT_FLOOR_ROWS, (0.28, 0.30, 0.35), (0.04, 0.05, 0.06), "FLOOR:", "Open to all ground & flying units."),
        (PAT_PIT_ROWS,   (0.22, 0.48, 0.92), (0.04, 0.06, 0.14), "PIT (O):", "HAWK, PHOENIX & GHOST pass; FENRIR leaps."),
        (PAT_WALL_ROWS,  (0.62, 0.64, 0.68), (0.08, 0.09, 0.11), "WALL:", "PHOENIX & GHOST pass; FENRIR leaps over."),
    ]
    for pat, fg, bg, tname, tdesc in terr_items:
        c.draw_tile8(pat, bx1 + 7, by - 8, 14, fg, bg)
        c.text(bx1 + 25, by - 1, tname, size=7.6, bold=True, color=(0.10, 0.25, 0.42))
        c.text(bx1 + 58, by - 1, tdesc, size=7.3)
        by -= 19.0
    c.text(bx1 + 7, by - 2, "BREATH (+X):", size=7.6, bold=True, color=(0.55, 0.16, 0.55))
    c.text(bx1 + 63, by - 2, "LIZARD / DRAGON breath shoots over", size=7.4)
    c.text(bx1 + 63, by - 11.5, "slim walls (#,-,L,J,r,7) along same row.", size=7.4)

    # Bottom Middle: Regional Areas & Enemy Color
    bx2 = bx1 + w_ter + gap
    by = c.card(bx2, r3_top, w_area, r3_h, "7. REGIONAL AREAS & ENEMY COLOR")
    areas = [
        ("Stages 01-02", "Area 1: Persia",       (0.20, 0.78, 0.88), "Cyan"),
        ("Stages 03-04", "Area 2: Egypt",        (0.82, 0.74, 0.18), "Dark Yellow"),
        ("Stages 05-06", "Area 3: China",        (0.82, 0.34, 0.82), "Magenta"),
        ("Stages 07-08", "Area 4: Japan",        (0.75, 0.22, 0.20), "Dark Red"),
        ("Stages 09-10", "Area 5: Celtic",       (0.22, 0.70, 0.32), "Green"),
        ("Stages 11-12", "FINAL: Arcadia Ruins", (0.94, 0.94, 0.96), "White"),
    ]
    for stg, area, swatch, colname in areas:
        c.text(bx2 + 8, by, stg, size=7.6, bold=True)
        c.text(bx2 + 70, by, area, size=7.6, bold=True, color=(0.12, 0.25, 0.42))
        c.rect(bx2 + 176, by - 1.5, 8.5, 8.5, fill=swatch, stroke=(0.25, 0.25, 0.28), lw=0.6)
        c.text(bx2 + 190, by, colname, size=7.6, color=(0.22, 0.24, 0.28))
        by -= 13.5

    # Bottom Right: Tactical Tips
    bx3 = bx2 + w_area + gap
    by = c.card(bx3, r3_top, w_tip, r3_h, "8. TACTICAL TIPS (QUIET MOVES)")
    for ln in [
        "1. Do not rush unevolved into Gargoyle/Reaper",
        "   front: stand at distance 2 or flank U/D.",
        "2. Save Orbs for the key unit (Phoenix/Dragon).",
        "3. Keep horizontal rows clear for Dragon Pierce.",
        "4. Bait Goblins/Ghosts 1 tile off-axis at dist 2.",
        "5. Send Wolf/Phoenix into L-walls, SWAP Nova!",
    ]:
        c.text(bx3 + 7, by, ln, size=7.5)
        by -= 13.0

    # ==================== FOOTER ====================
    c.text(
        PAGE_W / 2,
        13,
        "Author: TAK.H / MSX-MAGAZINE.COM  |  MSX1 16KB RAM / 32KB ROM (arcadia.rom, SDCC 4.6.0)  |  (C) 2022,2026 MSX-MAGAZINE.COM",
        size=7.6,
        color=(0.40, 0.42, 0.46),
        align="center",
    )

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "MANUAL_MSXDEV2026_EN.pdf"))
    write_pdf([c], out_path)
    print(f"Generated {out_path} (1-page A4 Landscape Card Layout)")


if __name__ == "__main__":
    main()
