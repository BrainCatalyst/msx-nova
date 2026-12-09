#!/usr/bin/env python3
"""
Generate a crisp, zero-dependency A4 vector PDF of all 30 Stage Maps
using the actual 16x16 MSX1 pixel-art icons from web/sprites.js.
Separate from docs/MANUAL.md (5 pages, 6 stage maps per page).
Output: ../docs/ARCADIA_RUINS_ALL_STAGES.pdf
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import gen_assets as ga
import gen_stages as gs

PAGE_W = 595.28  # A4 portrait points
PAGE_H = 841.89

UNIT_SPRITE_KEY = {
    gs.U_SUMMONER: "summoner",
    gs.U_WOLF: "wolf",
    gs.U_GRIFFON: "griffon",
    gs.U_BASILISK: "basilisk",
    gs.U_FENRIR: "fenrir",
    gs.U_PEGASUS: "pegasus",
    gs.U_HYDRA: "hydra",
    gs.U_IMP: "imp",
    gs.U_GUARDIAN: "guardian",
    gs.U_GHOST: "ghost",
    gs.U_GARGOYLE: "gargoyle",
}

ALLY_RGB = {
    gs.U_SUMMONER: (0.18, 0.80, 0.36),  # COL_MGREEN
    gs.U_WOLF:     (0.28, 0.85, 0.92),  # COL_CYAN
    gs.U_FENRIR:   (0.28, 0.85, 0.92),
    gs.U_GRIFFON:  (0.45, 0.55, 0.98),  # COL_LBLUE
    gs.U_PEGASUS:  (0.45, 0.55, 0.98),
    gs.U_BASILISK: (0.85, 0.40, 0.88),  # COL_MAGENTA
    gs.U_HYDRA:    (0.85, 0.40, 0.88),
}

AREA_INFO = [
    ("AREA 1: PERSIA",   (0.28, 0.85, 0.92)),  # COL_CYAN
    ("AREA 2: EGYPT",    (0.88, 0.76, 0.25)),  # COL_DYELLOW
    ("AREA 3: CHINA",    (0.85, 0.40, 0.88)),  # COL_MAGENTA
    ("AREA 4: JAPAN",    (0.82, 0.34, 0.28)),  # COL_DRED
    ("AREA 5: CELTIC",   (0.20, 0.82, 0.38)),  # COL_MGREEN
]
FINAL_INFO = ("FINAL: ARCADIA", (0.95, 0.95, 0.98))  # COL_WHITE

# 16x16 Yellow Orb pixel pattern (matches msx/src/main.c PAT_ORB)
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


class Canvas:
    def __init__(self):
        self.cmds = []

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6):
        self.cmds.append(f"{lw:.2f} w")
        if fill:
            self.cmds.append(f"{fill[0]:.3f} {fill[1]:.3f} {fill[2]:.3f} rg")
        if stroke:
            self.cmds.append(f"{stroke[0]:.3f} {stroke[1]:.3f} {stroke[2]:.3f} RG")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.cmds.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def text(self, x, y, s, size=9, bold=False, color=(0.1, 0.1, 0.1), align="left"):
        font = "F2" if bold else "F1"
        est_w = len(s) * size * 0.52
        if align == "center":
            x -= est_w / 2.0
        elif align == "right":
            x -= est_w
        self.cmds.append(
            f"BT /{font} {size:.1f} Tf {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} rg "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm ({pdf_esc(s)}) Tj ET"
        )

    def draw_bitmap16(self, rows, ox, oy, size, primary_col, secondary_col=None):
        """Draw a 16x16 pixel-art grid with horizontal run merging."""
        px = size / 16.0
        for r in range(16):
            row = rows[r]
            py = oy + (15 - r) * px
            c = 0
            while c < 16:
                ch = row[c]
                if ch in ("#", "2"):
                    col = secondary_col if (ch == "2" and secondary_col) else primary_col
                    c2 = c + 1
                    while c2 < 16 and row[c2] == ch:
                        c2 += 1
                    self.rect(ox + c * px, py, (c2 - c) * px, px + 0.05, fill=col)
                    c = c2
                else:
                    c += 1

    def stream(self):
        return "\n".join(self.cmds).encode("latin-1", errors="replace")


def draw_stage_card(c, stage_idx, st, unit_sprites, bust_sprites, ox, oy, cw, ch, is_final=False):
    if is_final:
        area_name, enemy_col = FINAL_INFO
    else:
        area_idx = min(4, stage_idx // 6)
        area_name, enemy_col = AREA_INFO[area_idx]

    # Card outer frame
    c.rect(ox, oy, cw, ch, fill=(0.98, 0.98, 0.99), stroke=(0.62, 0.65, 0.70), lw=0.7)

    # Header strip
    hdr_h = 24 if is_final else 22
    c.rect(ox, oy + ch - hdr_h, cw, hdr_h, fill=(0.10, 0.12, 0.16))
    title_s = f"FINAL STAGE {stage_idx + 1:02d}" if is_final else f"STAGE {stage_idx + 1:02d}"
    if stage_idx == 0:
        par_s = "SHOWCASE"
    else:
        par_s = f"PAR {st['max_turns']}"
    c.text(ox + 7, oy + ch - 15, title_s, size=10, bold=True, color=(1, 1, 1))
    c.text(ox + (112 if is_final else 68), oy + ch - 14.5, area_name, size=7.5, color=(0.78, 0.84, 0.92))
    c.text(ox + cw - 8, oy + ch - 15, par_s, size=8.8, bold=True, color=(0.98, 0.86, 0.35), align="right")

    # 9x5 MSX Board area (square cells!)
    avail_w = cw - 24
    avail_h = ch - hdr_h - 22
    cell = min(avail_w / 9.0, avail_h / 5.0)
    board_w = cell * 9.0
    board_h = cell * 5.0
    grid_x = ox + 8 + (cw - 12 - board_w) / 2.0
    grid_y = oy + 8 + (ch - hdr_h - 18 - board_h) / 2.0

    # Coordinate labels
    for gx in range(9):
        c.text(grid_x + (gx + 0.5) * cell, grid_y + board_h + 2.5, str(gx), size=6.2, color=(0.45, 0.45, 0.48), align="center")
    for gy in range(5):
        ry = 4 - gy
        c.text(grid_x - 6, grid_y + (ry + 0.36) * cell, str(gy), size=6.2, color=(0.45, 0.45, 0.48), align="center")

    # Dark MSX board backdrop
    c.rect(grid_x, grid_y, board_w, board_h, fill=(0.04, 0.05, 0.07), stroke=(0.55, 0.58, 0.62), lw=0.8)

    orbs = set(st["orbs"])
    unit_map = {(ux, uy): (ut, tm) for ut, tm, ux, uy in st["units"]}

    for gy in range(5):
        ry = 4 - gy
        for gx in range(9):
            cx = grid_x + gx * cell
            cy = grid_y + ry * cell
            tile = st["map"][gy][gx]

            # Cell grid border
            c.rect(cx, cy, cell, cell, fill=(0.04, 0.05, 0.07), stroke=(0.35, 0.37, 0.42), lw=0.45)

            if tile == "O":
                # Concentric dark-blue Pit rings (matches MSX1 screen!)
                for ring, rcol in [(0.10, (0.18, 0.25, 0.72)), (0.24, (0.12, 0.16, 0.52)), (0.38, (0.24, 0.34, 0.85))]:
                    p = cell * ring
                    c.rect(cx + p, cy + p, cell - 2 * p, cell - 2 * p, stroke=rcol, lw=0.9)
            elif tile in ("#", "-", "L", "J", "r", "7"):
                wc = (0.72, 0.74, 0.78)
                t = cell * 0.28
                if tile == "#":
                    c.rect(cx + (cell - t) / 2, cy, t, cell, fill=wc)
                elif tile == "-":
                    c.rect(cx, cy + (cell - t) / 2, cell, t, fill=wc)
                elif tile == "L":
                    c.rect(cx + (cell - t) / 2, cy + (cell - t) / 2, t, (cell + t) / 2, fill=wc)
                    c.rect(cx + (cell - t) / 2, cy + (cell - t) / 2, (cell + t) / 2, t, fill=wc)
                elif tile == "J":
                    c.rect(cx + (cell - t) / 2, cy + (cell - t) / 2, t, (cell + t) / 2, fill=wc)
                    c.rect(cx, cy + (cell - t) / 2, (cell + t) / 2, t, fill=wc)
                elif tile == "r":
                    c.rect(cx + (cell - t) / 2, cy, t, (cell + t) / 2, fill=wc)
                    c.rect(cx + (cell - t) / 2, cy + (cell - t) / 2, (cell + t) / 2, t, fill=wc)
                elif tile == "7":
                    c.rect(cx + (cell - t) / 2, cy, t, (cell + t) / 2, fill=wc)
                    c.rect(cx, cy + (cell - t) / 2, (cell + t) / 2, t, fill=wc)

            if (gx, gy) in orbs:
                pad = cell * 0.14
                c.draw_bitmap16(ORB_PIXELS, cx + pad, cy + pad, cell - 2 * pad, (0.98, 0.86, 0.25))

            if (gx, gy) in unit_map:
                ut, tm = unit_map[(gx, gy)]
                col = ALLY_RGB[ut] if tm == gs.TEAM_ALLY else enemy_col
                sec = (0.95, 0.84, 0.25) if ut == gs.U_SUMMONER else None
                # Colored unit frame
                fp = cell * 0.06
                c.rect(cx + fp, cy + fp, cell - 2 * fp, cell - 2 * fp, stroke=col, lw=1.0)
                # Actual 16x16 pixel-art icon (BUST_SPRITES for beasts, UNIT_SPRITES for Nora/Enemies)!
                ip = cell * 0.12
                key = UNIT_SPRITE_KEY[ut]
                rows = bust_sprites[key]["frames"][0] if key in bust_sprites else unit_sprites[key]["frames"][0]
                c.draw_bitmap16(rows, cx + ip, cy + ip, cell - 2 * ip, col, sec)


def write_pdf(pages, out_path):
    objs = []

    def add_obj(body):
        objs.append(body)
        return len(objs)

    f1_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    f2_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    pages_id = add_obj(b"")

    page_ids = []
    for canvas in pages:
        data = canvas.stream()
        content_id = add_obj(f"<< /Length {len(data)} >>\nstream\n".encode("latin-1") + data + b"\nendstream")
        page_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
            f"/Resources << /Font << /F1 {f1_id} 0 R /F2 {f2_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>".encode("latin-1")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs[pages_id - 1] = f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("latin-1")
    catalog_id = add_obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))

    with open(out_path, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, body in enumerate(objs, 1):
            offsets.append(f.tell())
            f.write(f"{idx} 0 obj\n".encode("latin-1") + body + b"\nendobj\n")
        xref_pos = f.tell()
        f.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
        for off in offsets[1:]:
            f.write(f"{off:010d} 00000 n \n".encode("latin-1"))
        f.write(
            f"trailer\n<< /Size {len(objs) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
        )


def main():
    sprite_data = ga.load_sprites()
    unit_sprites = sprite_data["UNIT_SPRITES"]
    bust_sprites = sprite_data["BUST_SPRITES"]

    pages = []
    per_page = 6
    margin_x = 26
    gap_x = 14
    card_w = (PAGE_W - 2 * margin_x - gap_x) / 2.0
    top_y = PAGE_H - 46
    bot_y = 36
    gap_y = 14
    card_h = (top_y - bot_y - 2 * gap_y) / 3.0

    normal_count = len(gs.STAGES) - 1
    total_pages = (normal_count + per_page - 1) // per_page + 1

    for p_start in range(0, normal_count, per_page):
        c = Canvas()
        p_num = 1 + p_start // per_page
        area_name = AREA_INFO[min(4, p_start // per_page)][0]
        c.text(
            PAGE_W / 2,
            PAGE_H - 28,
            f"ADVENTURES OF NOVA: ARCADIA RUINS - {area_name} (STAGES {p_start+1:02d}-{min(normal_count, p_start+per_page):02d})",
            size=10.5,
            bold=True,
            color=(0.12, 0.16, 0.22),
            align="center",
        )
        for k in range(per_page):
            idx = p_start + k
            if idx >= normal_count:
                break
            col = k % 2
            row = k // 2
            ox = margin_x + col * (card_w + gap_x)
            oy = top_y - (row + 1) * card_h - row * gap_y
            draw_stage_card(c, idx, gs.STAGES[idx], unit_sprites, bust_sprites, ox, oy, card_w, card_h)
        c.text(PAGE_W / 2, 20, f"ARCADIA RUINS STAGE MAPS - Page {p_num}/{total_pages}", size=8, color=(0.45, 0.45, 0.45), align="center")
        pages.append(c)

    # Dedicated Page 6: FINAL STAGE (Stage 31: ARCADIA)
    final_idx = len(gs.STAGES) - 1
    c = Canvas()
    c.text(
        PAGE_W / 2,
        PAGE_H - 42,
        "ADVENTURES OF NOVA: ARCADIA RUINS - FINAL STAGE",
        size=13,
        bold=True,
        color=(0.12, 0.16, 0.22),
        align="center",
    )
    fw = PAGE_W - 2 * margin_x
    fh = 360.0
    draw_stage_card(c, final_idx, gs.STAGES[final_idx], unit_sprites, bust_sprites, margin_x, (PAGE_H - fh) / 2.0, fw, fh, is_final=True)
    c.text(PAGE_W / 2, 20, f"ARCADIA RUINS STAGE MAPS - Page {total_pages}/{total_pages}", size=8, color=(0.45, 0.45, 0.45), align="center")
    pages.append(c)

    out_dir = os.path.join(os.path.dirname(__file__), "..", "docs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.abspath(os.path.join(out_dir, "ARCADIA_RUINS_ALL_STAGES.pdf"))
    write_pdf(pages, out_path)
    print(f"Generated {out_path} ({len(pages)} pages, {len(gs.STAGES)} stages)")


if __name__ == "__main__":
    main()
