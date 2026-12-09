#!/usr/bin/env python3
"""
Generate a 2-page A4 English MSX-MAGAZINE.com Feature & Strategy Guide PDF
with real MSX1 screenshot, 16x16 pixel-art icons, and all 12 curated MSX1-faithful stage maps.
Output: ../docs/MSX_MAGAZINE_GUIDE_EN.pdf
"""
import os
import re
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
import gen_assets as ga

# A4 Portrait
PAGE_W = 595.28
PAGE_H = 841.89
MARGIN_X = 28.0
FULL_W = PAGE_W - 2 * MARGIN_X  # 539.28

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


def pdf_esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def load_png_rgb(path, crop=None):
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
            assert bd == 8 and ct == 2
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
        self.images = {}

    def add_image(self, name, path, crop=None):
        self.images[name] = load_png_rgb(path, crop=crop)

    def draw_image(self, name, x, y, w, h):
        self.cmds.append(f"q {w:.2f} 0 0 {h:.2f} {x:.2f} {y:.2f} cm /{name} Do Q")

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6):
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

    def draw_icon16(self, rows, ox, oy, size, primary_col, secondary_col=None, border=True):
        if border:
            self.rect(ox, oy, size, size, fill=(0.02, 0.02, 0.03), stroke=primary_col, lw=0.75)
        else:
            self.rect(ox, oy, size, size, fill=(0.02, 0.02, 0.03))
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
                    self.rect(ix + col_i * px, py, (c2 - col_i) * px, px + 0.03, fill=col)
                    col_i = c2
                else:
                    col_i += 1

    def section_bar(self, x, y, w, title):
        self.rect(x, y - 3, w, 16, fill=(0.06, 0.09, 0.16))
        self.rect(x, y - 3, 4, 16, fill=(0.09, 0.64, 0.29))
        self.text(x + 9, y + 1.8, title, size=9.0, bold=True, color=(0.99, 0.88, 0.28))
        return y - 16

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


def parse_12_stages():
    txt = open(os.path.join(os.path.dirname(__file__), "src", "stages_data.h")).read()
    blocks = re.split(r'/\*\s*STAGE\s+(\d+)\s+\(from orig (\d+)\)\s*\*/', txt)
    stages = []
    for i in range(1, len(blocks), 3):
        num = int(blocks[i])
        b = blocks[i + 2]
        par = int(re.search(r"GOAL_\w+,\s*(\d+)", b).group(1))
        rows = [list(r) for r in re.findall(r'"([.#O\-LJr7]{9})"', b)]
        orbs = [(int(ox), int(oy)) for ox, oy in re.findall(r"\{(\d+),\s*(\d+)\}", b.split("{{")[1].split("}}")[0])]
        units = [(int(u), int(t), int(ux), int(uy)) for u, t, ux, uy in re.findall(r"\{(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\}", b)]
        stages.append({"num": num, "par": par, "rows": rows, "orbs": orbs, "units": units})
    return stages


AREA_META = [
    ("Area 1: Persia",  (0.23, 0.90, 0.95)),
    ("Area 2: Egypt",   (0.83, 0.76, 0.33)),
    ("Area 3: China",   (0.79, 0.36, 0.73)),
    ("Area 4: Japan",   (0.78, 0.25, 0.22)),
    ("Area 5: Celtic",  (0.18, 0.74, 0.30)),
    ("FINAL: Arcadia",  (0.95, 0.96, 0.98)),
]

STAGE_NOTES = {
    1:  ("All-Star Showcase",       ["All 7 ally forms & 4 enemy", "types appear. Test frontal", "shields & Orb evolution!"]),
    2:  ("SWAP & Leap Basics",      ["Nova + Wolf only. Step on", "central Orb to evolve into", "Fenrir, then LEAP the wall!"]),
    3:  ("Pit-Cross Piercing",      ["Nova + Lizard only. Grab", "central Orb to become Dragon", "& pierce all 3 foes in 1 shot!"]),
    4:  ("Dual Boss & Dual Orbs",   ["Two Reapers & two Orbs.", "Split forces cleanly to clear", "both thrones within PAR 6."]),
    5:  ("Gargoyle Front Shield",   ["Gargoyle rushes to shield", "Reaper's front. Flank U/D", "or evolve to break through!"]),
    6:  ("Twin Ghost Ambush",       ["Two Ghosts phase through", "the 8-wall fort. Bait with", "Hawk while Wolf strikes."]),
    7:  ("Double Gargoyle Wall",    ["Two Gargoyles guard the", "throne behind pits. Use 2", "Orbs for Phoenix / Fenrir."]),
    8:  ("Slim-Wall C-Fortress",    ["13 slim walls shield Reaper.", "Lizard/Dragon +X breath", "shoots right over the walls!"]),
    9:  ("Open-Pit Aerial Trial",   ["Zero walls, 10 pits! Hawk", "rules the sky while Wolf", "controls the center bridge."]),
    10: ("Twin-Shield Fortress",    ["11 slim walls + 2 Gargoyles", "+ Ghost. Combine Phoenix", "flight with Dragon pierce."]),
    11: ("Penultimate Dual Boss",   ["2 Orbs vs 2 Reapers. Push", "Wolf & Hawk at full tempo", "to break both flanks by T6."]),
    12: ("GRAND FINALE",            ["4 allies & 1 single Orb vs", "all 4 enemy types in a C-fort.", "Every quiet move counts!"]),
}


def draw_slim_wall_cell(c, ch, tx, ty, cs):
    wc = (0.76, 0.78, 0.82)
    if ch == "#":
        c.rect(tx + 1.0, ty + 1.0, cs - 2.0, cs - 2.0, fill=(0.24, 0.27, 0.32), stroke=wc, lw=0.6)
        c.line(tx + 1.0, ty + cs * 0.5, tx + cs - 1.0, ty + cs * 0.5, color=wc, lw=0.45)
        c.line(tx + cs * 0.5, ty + cs * 0.5, tx + cs * 0.5, ty + cs - 1.0, color=wc, lw=0.45)
    elif ch == "-":
        c.rect(tx, ty + cs * 0.38, cs, cs * 0.24, fill=wc)
    elif ch == "L":
        c.rect(tx + cs * 0.38, ty + cs * 0.38, cs * 0.24, cs * 0.62, fill=wc)
        c.rect(tx + cs * 0.38, ty + cs * 0.38, cs * 0.62, cs * 0.24, fill=wc)
    elif ch == "J":
        c.rect(tx + cs * 0.38, ty + cs * 0.38, cs * 0.24, cs * 0.62, fill=wc)
        c.rect(tx, ty + cs * 0.38, cs * 0.62, cs * 0.24, fill=wc)
    elif ch == "r":
        c.rect(tx + cs * 0.38, ty, cs * 0.24, cs * 0.62, fill=wc)
        c.rect(tx + cs * 0.38, ty + cs * 0.38, cs * 0.62, cs * 0.24, fill=wc)
    elif ch == "7":
        c.rect(tx + cs * 0.38, ty, cs * 0.24, cs * 0.62, fill=wc)
        c.rect(tx, ty + cs * 0.38, cs * 0.62, cs * 0.24, fill=wc)


def main():
    sd = ga.load_sprites()
    us, bs = sd["UNIT_SPRITES"], sd["BUST_SPRITES"]

    def spr_rows(key):
        return bs[key]["frames"][0] if key in bs else us[key]["frames"][0]

    # ==================== PAGE 1: MAGAZINE FEATURE & MANUAL ====================
    c1 = Canvas()

    # Magazine Masthead
    c1.rect(MARGIN_X, PAGE_H - 36, 255, 14, fill=(0.85, 0.14, 0.14))
    c1.text(MARGIN_X + 6, PAGE_H - 32.5, "MSX-MAGAZINE.com  SPECIAL FEATURE & STRATEGY GUIDE", size=7.8, bold=True, color=(1, 1, 1))
    c1.text(MARGIN_X, PAGE_H - 58, "ADVENTURES OF NOVA: ARCADIA RUINS", size=19.0, bold=True, color=(0.06, 0.09, 0.16))
    c1.text(MARGIN_X, PAGE_H - 72, "MSXdev2026 Entry  |  16KB RAM / 32KB ROM Puzzle-Tactics  |  Curated 12-Stage Edition", size=8.8, bold=True, color=(0.28, 0.34, 0.42))
    c1.text(PAGE_W - MARGIN_X, PAGE_H - 50, "MSX1 / SCREEN 2 / PSG 3ch", size=8.0, bold=True, color=(0.15, 0.45, 0.22), align="right")
    c1.text(PAGE_W - MARGIN_X, PAGE_H - 62, "Author: TAK.H / MSX-MAGAZINE.com", size=7.8, color=(0.35, 0.38, 0.44), align="right")
    c1.line(MARGIN_X, PAGE_H - 78, PAGE_W - MARGIN_X, PAGE_H - 78, color=(0.09, 0.64, 0.29), lw=2.0)

    # Lead Story + Real MSX1 Screenshot
    y = PAGE_H - 92
    lead_w = 304.0
    scr_w = FULL_W - lead_w - 12.0  # 223.28
    c1.rect(MARGIN_X, y - 144, lead_w, 144, fill=(0.97, 0.98, 0.99), stroke=(0.82, 0.85, 0.90), lw=0.6)
    c1.rect(MARGIN_X, y - 144, 4, 144, fill=(0.09, 0.64, 0.29))
    c1.text(MARGIN_X + 12, y - 14, "ZERO-LUCK TACTICAL PUZZLES IN 16KB RAM!", size=9.6, bold=True, color=(0.06, 0.09, 0.16))
    lead_lines = [
        "Once a peaceful paradise, Arcadia has fallen to the Reaper and its",
        "monster legions. Guide Nova (armed with a SWAP staff) and three",
        "loyal beasts across a 9x5 grid to reclaim 12 curated stages (2x5+2).",
        "",
        "Every enemy follows 100% deterministic AI, moving 1 tile per turn.",
        "Moreover, REAPER Bosses and GARGOYLE guards block unevolved",
        "frontal (+X) attacks! Winning within PAR turns demands careful",
        "evolution timing, flanking maneuvers, and smart SWAP positioning.",
        "",
        "With 3-channel regional PSG music across 6 themes and two distinct",
        "rule sets (EASY & HARD), every turn plays like an intense endgame!",
    ]
    ly = y - 28
    for ln in lead_lines:
        if ln:
            c1.text(MARGIN_X + 12, ly, ln, size=8.1, color=(0.15, 0.18, 0.24))
        ly -= 10.6

    sx = MARGIN_X + lead_w + 12.0
    c1.rect(sx, y - 144, scr_w, 144, fill=(0.04, 0.05, 0.07), stroke=(0.25, 0.30, 0.38), lw=0.8)
    scr_png = os.path.join(os.path.dirname(__file__), "stage01_msx.png")
    c1.add_image("ImScr", scr_png, crop=(34, 18, 278, 204))
    iw = scr_w - 14
    ih = iw * (186.0 / 244.0)  # ~159 -> cap to 122
    if ih > 122:
        ih = 122
        iw = ih * (244.0 / 186.0)
    ix = sx + (scr_w - iw) / 2.0
    c1.draw_image("ImScr", ix, y - 127, iw, ih)
    c1.text(sx + scr_w / 2.0, y - 138, "Real MSX1 Hardware Screen (Stage 01)", size=7.6, bold=True, color=(0.72, 0.78, 0.85), align="center")

    # Section 1: Controls & Difficulty
    y -= 160
    y = c1.section_bar(MARGIN_X, y, FULL_W, "1. CONTROLS (KEYBOARD)  &  EASY vs. HARD MODE")
    cw = (FULL_W - 10) / 2.0
    c1.rect(MARGIN_X, y - 78, cw, 80, fill=(0.985, 0.99, 0.995), stroke=(0.80, 0.84, 0.88), lw=0.6)
    c1.text(MARGIN_X + 8, y - 10, "KEYBOARD CONTROLS", size=8.4, bold=True, color=(0.10, 0.28, 0.48))
    for i, (k, v) in enumerate([
        ("Title", "UP/DN: Select | L/R: Stage/Mode | SPACE/ENT: Go"),
        ("Arrows", "Move cursor across the 9x5 arena"),
        ("SPACE/Z", "Select Ally / Move (Cyan) or Attack (Red)"),
        ("ESC", "Menu: SWAP, WAIT, CANCEL, END TRN, RESET"),
    ]):
        ry = y - 24 - i * 13.5
        c1.text(MARGIN_X + 8, ry, k, size=7.9, bold=True, color=(0.10, 0.30, 0.50))
        c1.text(MARGIN_X + 52, ry, v, size=7.7)

    dx = MARGIN_X + cw + 10
    c1.rect(dx, y - 78, cw, 80, fill=(0.985, 0.99, 0.995), stroke=(0.80, 0.84, 0.88), lw=0.6)
    c1.text(dx + 8, y - 10, "DIFFICULTY COMPARISON", size=8.4, bold=True, color=(0.10, 0.28, 0.48))
    c1.text(dx + 76, y - 24, "EASY MODE", size=7.8, bold=True, color=(0.10, 0.55, 0.26))
    c1.text(dx + 168, y - 24, "HARD MODE", size=7.8, bold=True, color=(0.75, 0.16, 0.14))
    for i, (lbl, et, ht) in enumerate([
        ("Over PAR", "Continue (OVER PAR)", "TIME UP! (Loss)"),
        ("Evolved Hit", "Devolves to Normal", "1-Hit KO"),
        ("Threat Dots", "Red dots displayed", "Hidden"),
    ]):
        ry = y - 38 - i * 13.5
        c1.text(dx + 8, ry, lbl, size=7.8, bold=True)
        c1.text(dx + 76, ry, et, size=7.7)
        c1.text(dx + 168, ry, ht, size=7.7)

    # Section 2: Ally Evolution Catalog
    y -= 94
    y = c1.section_bar(MARGIN_X, y, FULL_W, "2. ALLY UNITS & YELLOW ORB EVOLUTION  (ORB = EVOLVE + EXTRA ACTION!)")
    c1.rect(MARGIN_X, y - 34, FULL_W, 36, fill=(0.94, 0.99, 0.95), stroke=(0.72, 0.88, 0.76), lw=0.6)
    c1.draw_icon16(spr_rows("summoner"), MARGIN_X + 8, y - 30, 28, (0.13, 0.78, 0.26), (0.98, 0.86, 0.25))
    c1.text(MARGIN_X + 44, y - 10, "NOVA [Leader]   Move: 2  |  Non-combat  |  Game Over if defeated", size=8.6, bold=True, color=(0.08, 0.42, 0.18))
    c1.text(MARGIN_X + 44, y - 23, "SWAP (via ESC menu, 1/turn): Swap positions with an orthogonally adjacent Ally or Yellow Orb.", size=8.0)
    y -= 42

    pairs = [
        (("wolf", (0.23, 0.90, 0.95), "WOLF [NORMAL]", "Move 3 | Melee 1 tile (ground)"),
         ("fenrir", (0.23, 0.90, 0.95), "FENRIR [EVOLVED]", "Move 4 | LEAP over 1 Wall/Pit/Unit")),
        (("griffon", (0.33, 0.40, 1.00), "HAWK [NORMAL]", "Move 3 | Flies over & lands on Pits"),
         ("pegasus", (0.33, 0.40, 1.00), "PHOENIX [EVOLVED]", "Move 3 | Flies over Pits & Walls")),
        (("basilisk", (0.79, 0.36, 0.73), "LIZARD [NORMAL]", "Move 2 | +X Breath 2 (over Walls)"),
         ("hydra", (0.79, 0.36, 0.73), "DRAGON [EVOLVED]", "Move 2 | +X Piercing Breath 3")),
    ]
    for left, right in pairs:
        c1.rect(MARGIN_X, y - 34, FULL_W, 36, fill=(0.97, 0.98, 0.99), stroke=(0.84, 0.87, 0.92), lw=0.5)
        lk, lc, ln, ld = left
        c1.draw_icon16(spr_rows(lk), MARGIN_X + 8, y - 30, 28, lc)
        c1.text(MARGIN_X + 44, y - 11, ln, size=8.5, bold=True, color=(0.10, 0.22, 0.40))
        c1.text(MARGIN_X + 44, y - 24, ld, size=7.9)
        c1.text(MARGIN_X + FULL_W / 2 - 8, y - 19, "->", size=11.0, bold=True, color=(0.78, 0.56, 0.06))
        rk, rc, rn, rd = right
        rx = MARGIN_X + FULL_W / 2 + 12
        c1.draw_icon16(spr_rows(rk), rx, y - 30, 28, rc)
        c1.text(rx + 36, y - 11, rn, size=8.5, bold=True, color=(0.48, 0.16, 0.54))
        c1.text(rx + 36, y - 24, rd, size=7.9)
        y -= 41

    # Section 3: Enemy AI
    y -= 6
    y = c1.section_bar(MARGIN_X, y, FULL_W, "3. ENEMY UNITS & DETERMINISTIC AI  (ALL MOVE 1 TILE / TURN)")
    enemies = [
        ("guardian", (0.95, 0.96, 0.98), "REAPER [BOSS]", "Blocks unevolved frontal (+X) hits! Holds throne (counter-attacks adj. allies only)."),
        ("gargoyle", (0.88, 0.26, 0.22), "GARGOYLE", "Blocks unevolved +X hits! Attacks adj. ally; else moves to guard REAPER front (gx-1, gy)."),
        ("imp",      (0.88, 0.26, 0.22), "GOBLIN", "Attacks adjacent ally; otherwise advances 1 tile toward nearest ally (avoids Walls & Pits)."),
        ("ghost",    (0.88, 0.26, 0.22), "GHOST", "Phases through Walls & Pits! Attacks adjacent ally; else advances toward nearest ally."),
    ]
    for key, col, name, desc in enemies:
        c1.draw_icon16(us[key]["frames"][0], MARGIN_X + 4, y - 26, 26, col)
        c1.text(MARGIN_X + 38, y - 8, name, size=8.5, bold=True, color=(0.68, 0.14, 0.14))
        c1.text(MARGIN_X + 38, y - 20, desc, size=7.9)
        y -= 32

    # Section 4: Terrain & Breath Line (fills Page 1 bottom cleanly)
    y -= 6
    y = c1.section_bar(MARGIN_X, y, FULL_W, "4. TERRAIN OBJECTS & BREATH LINE-OF-FIRE")
    c1.rect(MARGIN_X, y - 44, FULL_W, 46, fill=(0.985, 0.99, 0.995), stroke=(0.80, 0.84, 0.88), lw=0.6)
    c1.text(MARGIN_X + 10, y - 12, "- FLOOR (Black): Open to all ground and flying units.", size=8.0)
    c1.text(MARGIN_X + 10, y - 24, "- PIT (Blue Rings): Passable only by HAWK, PHOENIX & GHOST (FENRIR can LEAP over).", size=8.0)
    c1.text(MARGIN_X + 10, y - 36, "- WALLS (#, -, L, J, r, 7): PHOENIX & GHOST pass over; LIZARD / DRAGON +X breath shoots over slim walls.", size=8.0)

    c1.text(PAGE_W / 2, 16, "MSX-MAGAZINE.com Feature & Strategy Guide  |  Page 1/2  |  Turn over for Complete 12-Stage Maps ->", size=7.8, color=(0.45, 0.48, 0.52), align="center")

    # ==================== PAGE 2: COMPLETE 12-STAGE GUIDE ====================
    c2 = Canvas()
    c2.text(MARGIN_X, PAGE_H - 30, "COMPLETE 12-STAGE STRATEGY GUIDE (2x5 + 2 EDITION)", size=12.0, bold=True, color=(0.06, 0.09, 0.16))
    c2.text(PAGE_W - MARGIN_X, PAGE_H - 30, "MSX1-Faithful Maps & Editorial Hints", size=8.5, bold=True, color=(0.10, 0.45, 0.22), align="right")
    c2.line(MARGIN_X, PAGE_H - 37, PAGE_W - MARGIN_X, PAGE_H - 37, color=(0.09, 0.64, 0.29), lw=1.8)

    stages = parse_12_stages()
    card_w = (FULL_W - 10) / 2.0  # 264.64
    card_h = 104.0
    row_gap = 7.0
    top_y = PAGE_H - 46

    ally_cols = {
        1: ("summoner", (0.13, 0.78, 0.26), (0.98, 0.86, 0.25)),
        2: ("wolf",     (0.23, 0.90, 0.95), None),
        3: ("griffon",  (0.33, 0.40, 1.00), None),
        4: ("basilisk", (0.79, 0.36, 0.73), None),
        5: ("fenrir",   (0.23, 0.90, 0.95), None),
        6: ("pegasus",  (0.33, 0.40, 1.00), None),
        7: ("hydra",    (0.79, 0.36, 0.73), None),
    }
    enemy_keys = {8: "imp", 9: "guardian", 10: "ghost", 11: "gargoyle"}

    for idx, st in enumerate(stages):
        col_i = idx % 2
        row_i = idx // 2
        cx = MARGIN_X + col_i * (card_w + 10)
        cy = top_y - row_i * (card_h + row_gap)

        area_idx = 5 if st["num"] >= 11 else (st["num"] - 1) // 2
        area_name, ecol = AREA_META[area_idx]

        # Card frame + header
        c2.rect(cx, cy - card_h, card_w, card_h, fill=(0.99, 0.992, 0.996), stroke=(0.76, 0.80, 0.85), lw=0.6)
        c2.rect(cx, cy - 15, card_w, 15, fill=(0.12, 0.16, 0.24))
        c2.text(cx + 6, cy - 10.5, f"STAGE {st['num']:02d}", size=8.0, bold=True, color=(1, 1, 1))
        c2.text(cx + 60, cy - 10.5, area_name, size=7.6, bold=True, color=ecol)
        c2.rect(cx + card_w - 40, cy - 13, 35, 11, fill=(0.99, 0.88, 0.28))
        c2.text(cx + card_w - 22.5, cy - 10.2, f"PAR {st['par']}", size=7.2, bold=True, color=(0.06, 0.09, 0.16), align="center")

        # MSX1-faithful 9x5 board (cs = 14.5 -> 130.5 x 72.5 pt)
        cs = 14.5
        bx = cx + 6
        by = cy - 22 - 5 * cs  # bottom-left of board
        c2.rect(bx - 1, by - 1, 9 * cs + 2, 5 * cs + 2, fill=(0, 0, 0), stroke=(0.45, 0.50, 0.58), lw=0.7)

        orb_set = set(st["orbs"])
        unit_map = {(ux, uy): (u, t) for u, t, ux, uy in st["units"]}
        for r in range(5):
            for cc in range(9):
                tx = bx + cc * cs
                ty = by + (4 - r) * cs
                c2.rect(tx, ty, cs, cs, fill=(0, 0, 0), stroke=(0.24, 0.27, 0.32), lw=0.35)
                ch = st["rows"][r][cc]
                if ch == "O":
                    c2.rect(tx + 1.5, ty + 1.5, cs - 3.0, cs - 3.0, fill=(0.02, 0.05, 0.14), stroke=(0.14, 0.28, 0.78), lw=0.7)
                    c2.rect(tx + 4.0, ty + 4.0, cs - 8.0, cs - 8.0, stroke=(0.14, 0.28, 0.78), lw=0.55)
                elif ch in ("#", "-", "L", "J", "r", "7"):
                    draw_slim_wall_cell(c2, ch, tx, ty, cs)
                if (cc, r) in orb_set:
                    c2.draw_icon16(ORB_PIXELS, tx + 1.0, ty + 1.0, cs - 2.0, (0.98, 0.86, 0.25), border=False)
                if (cc, r) in unit_map:
                    u, t = unit_map[(cc, r)]
                    if t == 0:
                        k, ucol, usec = ally_cols[u]
                        c2.draw_icon16(spr_rows(k), tx + 0.8, ty + 0.8, cs - 1.6, ucol, usec, border=True)
                    else:
                        c2.draw_icon16(us[enemy_keys[u]]["frames"][0], tx + 0.8, ty + 0.8, cs - 1.6, ecol, border=True)

        # Strategy note to the right of board
        nx = bx + 9 * cs + 8
        ntitle, nlines = STAGE_NOTES[st["num"]]
        c2.text(nx, cy - 30, ntitle, size=7.8, bold=True, color=(0.06, 0.14, 0.30))
        for li, ln in enumerate(nlines):
            c2.text(nx, cy - 43 - li * 11.0, ln, size=7.2, color=(0.20, 0.24, 0.30))

    # Editorial Column Box at bottom of Page 2
    ey = top_y - 6 * (card_h + row_gap) - 4  # ~130
    eh = ey - 32
    c2.rect(MARGIN_X, 32, FULL_W, eh, fill=(1.0, 0.985, 0.92), stroke=(0.92, 0.62, 0.08), lw=1.1)
    c2.text(MARGIN_X + 10, ey - 14, "EDITORIAL COLUMN: THREE GOLDEN RULES FOR ARCADIA RUINS", size=9.0, bold=True, color=(0.56, 0.28, 0.04))
    for i, ln in enumerate([
        "1. THE QUIET MOVE: Never rush unevolved into a Gargoyle or Reaper's front; wait at distance 2 to break formation.",
        "2. CLEAR THE LINE: Dragon's Piercing Breath fires 3 tiles along +X -- move allies off that row before attacking!",
        "3. SWAP SHELTER: Send a fast Wolf or Hawk into an L-wall alcove first, then SWAP Nova inside to safety.",
    ]):
        c2.text(MARGIN_X + 12, ey - 30 - i * 13.5, ln, size=7.8, color=(0.18, 0.16, 0.12))

    c2.text(PAGE_W / 2, 16, "MSX-MAGAZINE.com Feature & Strategy Guide  |  Page 2/2  |  (C) 2022,2026 MSX-MAGAZINE.com", size=7.8, color=(0.45, 0.48, 0.52), align="center")

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "MSX_MAGAZINE_GUIDE_EN.pdf"))
    write_pdf([c1, c2], out_path)
    print(f"Generated {out_path} (2 pages)")


if __name__ == "__main__":
    main()
