#!/usr/bin/env python3
"""
generate_map_sheet_pdf.py - Generate an A4 2-Page PDF Stage Design Sheet for ROBODOG
(Sketch-Based 3-Color Piping, Inline Valves, U-Humps & Jet Nozzles Edition).
  - Page 1: Stages 1 - 4 Complete Blueprints & Puzzle Solutions
  - Page 2: Blank 12x12 Level Design Grids with Steampunk Symbol Legend
"""

def build_page_ops(filled=True):
    W, H = 595.28, 841.89
    ops = []

    def line(x1, y1, x2, y2, lw=0.5, gray=0.0):
        ops.append(f"{lw:.2f} w {gray:.2f} G {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def rect(x, y, w, h, lw=0.8, stroke_gray=0.0, fill_gray=None):
        if fill_gray is not None:
            ops.append(f"{lw:.2f} w {stroke_gray:.2f} G {fill_gray:.2f} g {x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
        else:
            ops.append(f"{lw:.2f} w {stroke_gray:.2f} G {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")

    def text(x, y, s, size=9, bold=False, gray=0.0):
        font = "/F2" if bold else "/F1"
        esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        ops.append(f"BT {font} {size:.1f} Tf {gray:.2f} g {x:.2f} {y:.2f} Td ({esc}) Tj ET")

    margin = 28.0
    rect(margin, H - 56, W - 2*margin, 32, lw=1.2, stroke_gray=0.0, fill_gray=0.94)
    title_str = (
        "ROBO DOG - SKETCH PIPELINE BLUEPRINTS (STAGES 1 - 4)"
        if filled else
        "ROBO DOG - BLANK STEAMPUNK STAGE DESIGN SHEET (12 x 12)"
    )
    text(margin + 8, H - 38, title_str, size=11.5, bold=True)
    text(margin + 8, H - 50, "Pipes: Water=Blue-Gray, Steam=Red-Brown, Fuel GAS=Yellow | Inline Valves: Red/Blue/Green | Nozzle: =] >>>", size=7.2, gray=0.2)

    leg_y = H - 112
    rect(margin, leg_y, W - 2*margin, 50, lw=0.8, stroke_gray=0.2, fill_gray=0.98)
    text(margin + 6, leg_y + 39, "SKETCH PIPELINE & INLINE VALVE SYMBOL LEGEND:", size=7.8, bold=True)
    text(margin + 6, leg_y + 28, "=W= / |W| : Water Pipe (Blue-Gray)    =S= / |S| : Steam Pipe (Red-Brown)    =G= / |G| : Fuel Gas Pipe (Yellow)", size=7.0)
    text(margin + 6, leg_y + 17, "VR/vR, VB/vB, VG/vG : Inline Valve (Closed/Open, Manual=DOWN)    =] / >>> : Pipe Nozzle & Jet Spray (Blocks/Blasts!)", size=7.0)
    text(margin + 6, leg_y + 6,  "SW-R/B/G : Remote Color Console    [W]/[G] : Tanks    [BLR] : Boiler    [ENG] : Steam Engine    [EXIT] : Goal Door", size=7.0)

    stages_info = [
        {
            "title": "STAGE 1 : THE SKETCH PIPELINE (U-Hump & Nozzle)",
            "meta": "Pipes: Water(Blue-Gray) + Gas(Yellow) + Steam(Red-Brown)",
            "notes": [
                "1. Stand on Inline Blue Valve vB (2,7) & press DOWN -> Closes leak Jet >>>!",
                "2. Climb U-Hump (4,5)->SW-R (5,4) -> Opens Red Gas Valve (8,3) -> Door Open!"
            ],
            "cells": {
                (6,2):"[G]", (9,2):"BLR", (10,2):"ENG",
                (6,3):"=G=", (7,3):"=G=", (8,3):"VR", (9,3):"=G=", (10,3):"=S=", (11,3):"=S=",
                (5,4):"SW-R", (10,4):"|S|",
                (4,5):"=W=", (5,5):"=W=", (10,5):"|S|",
                (1,6):"+W", (4,6):"|W|", (5,6):"|W|", (8,6):">>>", (9,6):">>>", (10,6):"|S|",
                (1,7):"=W=", (2,7):"vB", (3,7):"=W=", (6,7):"=W=", (7,7):"=]", (8,7):">>>", (9,7):">>>", (10,7):"=S=",
                (1,8):"|W|",
                (1,9):"|W|", (3,9):"=W=",
                (0,10):"[W]", (1,10):"|W|", (2,10):"P>", (5,10):"[]", (9,10):"Ef", (11,10):"EXIT",
            }
        },
        {
            "title": "STAGE 2 : STEAM JET BARRIER (3-Color Routing)",
            "meta": "Valves: Blue(Water) + Red(Gas) + Green(Steam Nozzle)",
            "notes": [
                "1. Open VB (2,7) manually (DOWN), then hit SW-R (4,4) on U-Hump -> Boiler ON!",
                "2. Close Green Valve vG (6,7) manually -> Stops Steam Jet >>> & runs Engine!"
            ],
            "cells": {
                (1,2):"[G]", (4,2):"BLR", (9,2):"Ec", (10,2):"ENG",
                (1,3):"=G=", (2,3):"VR", (3,3):"=G=", (4,3):"=S=", (5,3):"=S=", (8,3):"=S=", (9,3):"=S=", (10,3):"=S=",
                (1,4):"|G|", (4,4):"SW-R", (5,4):"|S|",
                (1,5):"|G|", (3,5):"=W=", (4,5):"=W=", (5,5):"|S|",
                (1,6):"+W", (3,6):"|W|", (4,6):"|W|", (5,6):"|S|", (8,6):">>>", (9,6):">>>",
                (1,7):"=W=", (2,7):"VB", (5,7):"=S=", (6,7):"vG", (7,7):"=]", (8,7):">>>", (9,7):">>>", (10,7):"=S=",
                (1,8):"|W|",
                (1,9):"|W|", (2,9):"=W=",
                (0,10):"[W]", (1,10):"|W|", (2,10):"P>", (7,10):"Ef", (11,10):"EXIT",
            }
        },
        {
            "title": "STAGE 3 : INLINE PHASE SYNC (Supply vs Nozzle)",
            "meta": "Two Red Inline Valves: Supply (2,3) & Leak Nozzle (3,7)",
            "notes": [
                "1. Step on SW-R (4,10) -> Opens both Red Valves (2,3) & (3,7).",
                "2. Climb to (3,7) & MANUALLY close Red Leak Valve -> Stops Jet >>>! Open VG (9,7)."
            ],
            "cells": {
                (1,2):"[G]", (3,2):"BLR", (9,2):"ENG",
                (1,3):"=G=", (2,3):"VR", (3,3):"=G=", (4,3):"=S=", (5,3):"=S=", (8,3):"=S=", (9,3):"=S=", (10,3):"=S=",
                (4,4):"=W=", (5,4):"=W=", (9,4):"|S|",
                (4,5):"|W|", (5,5):"|W|", (9,5):"|S|",
                (4,6):"|W|", (5,6):"|W|", (7,6):">>>", (8,6):">>>", (9,6):"|S|",
                (1,7):"=W=", (2,7):"=W=", (3,7):"VR", (6,7):"=]", (7,7):">>>", (8,7):">>>", (9,7):"VG", (10,7):"=S=",
                (1,8):"|W|",
                (1,9):"|W|", (2,9):"=W=",
                (0,10):"[W]", (1,10):"|W|", (2,10):"P>", (4,10):"SW-R", (6,10):"[]", (8,10):"Ef", (11,10):"EXIT",
            }
        },
        {
            "title": "STAGE 4 : MASTER STEAMWORKS (Full 3-Color Plant)",
            "meta": "Blue Sync + Manual Red Gas + Upward Wire Shot to VG (6,3)",
            "notes": [
                "1. Hit SW-B (4,10) -> Opens VB (2,3) & (3,7); manually close (3,7) -> Water ON!",
                "2. Open VR (9,7) manually -> Boiler ON! Shoot Wire UP from (6,6) to VG (6,3)!"
            ],
            "cells": {
                (1,2):"[W]", (5,2):"BLR", (7,2):"ENG", (9,2):"[G]",
                (1,3):"=W=", (2,3):"VB", (3,3):"=W=", (5,3):"=S=", (6,3):"VG", (7,3):"=S=", (9,3):"=G=", (10,3):"=G=",
                (1,4):"|W|", (4,4):"=W=", (5,4):"=W=", (9,4):"|G|",
                (1,5):"|W|", (4,5):"|W|", (5,5):"|W|", (9,5):"|G|",
                (1,6):"|W|", (4,6):"|W|", (5,6):"|W|", (7,6):">>>", (8,6):">>>", (9,6):"|G|",
                (1,7):"=W=", (2,7):"=W=", (3,7):"VB", (6,7):"=]", (7,7):">>>", (8,7):">>>", (9,7):"VR", (10,7):"=G=",
                (1,8):"|W|",
                (1,9):"|W|", (2,9):"=W=",
                (1,10):"|W|", (2,10):"P>", (4,10):"SW-B", (5,10):"[]", (7,10):"Ef", (10,10):"Ef", (11,10):"EXIT",
            }
        }
    ]

    col_w = (W - 2*margin - 16) / 2.0
    row_h = 336.0

    for idx in range(4):
        gx_idx = idx % 2
        gy_idx = idx // 2
        bx = margin + gx_idx * (col_w + 16)
        by_top = leg_y - 10 - gy_idx * (row_h + 10)
        by = by_top - row_h

        rect(bx, by, col_w, row_h, lw=1.0, stroke_gray=0.0)
        rect(bx, by_top - 22, col_w, 22, lw=0.8, stroke_gray=0.0, fill_gray=0.92)

        st = stages_info[idx]
        if filled:
            text(bx + 6, by_top - 14, st["title"], size=8.0, bold=True)
            text(bx + 6, by_top - 34, st["meta"], size=6.8)
        else:
            text(bx + 6, by_top - 14, "STAGE #_____ : _______________________", size=9, bold=True)
            text(bx + 6, by_top - 34, "Pipes: =W=(Blue-Gray) =S=(Red-Brown) =G=(Yellow) | Nozzle: =] >>>", size=6.8)

        cell = 17.5
        grid_w = cell * 12
        grid_h = cell * 12
        grid_x0 = bx + 24
        grid_y0 = by_top - 48 - grid_h

        rect(grid_x0 - 16, grid_y0 + grid_h, grid_w + 16, 11, lw=0.5, stroke_gray=0.3, fill_gray=0.90)
        rect(grid_x0 - 16, grid_y0, 16, grid_h, lw=0.5, stroke_gray=0.3, fill_gray=0.90)
        text(grid_x0 - 14, grid_y0 + grid_h + 2.5, "Y\\X", size=6.0, bold=True)

        for cx in range(12):
            tx = grid_x0 + cx * cell + (5.5 if cx < 10 else 3.5)
            text(tx, grid_y0 + grid_h + 2.5, str(cx), size=7.0, bold=True)
            line(grid_x0 + cx * cell, grid_y0, grid_x0 + cx * cell, grid_y0 + grid_h + 11, lw=0.4, gray=0.4)

        for cy in range(12):
            row_y = grid_y0 + (11 - cy) * cell
            ty = row_y + 5.5
            text(grid_x0 - (10 if cy < 10 else 13), ty, str(cy), size=7.0, bold=True)
            line(grid_x0 - 16, row_y, grid_x0 + grid_w, row_y, lw=0.4, gray=0.4)

            for cx in range(12):
                cx0 = grid_x0 + cx * cell
                if cy == 11:
                    rect(cx0, row_y, cell, cell, lw=0.4, stroke_gray=0.4, fill_gray=0.86 if filled else 0.94)
                    text(cx0 + 2.5, row_y + 5.5, "=W=" if filled else "pipe", size=5.5 if filled else 4.5, bold=filled, gray=0.15 if filled else 0.65)
                elif filled and (cx, cy) in st["cells"]:
                    sym = st["cells"][(cx, cy)]
                    fill_g = 0.86 if sym.startswith("=") else (0.94 if sym.startswith("|") or sym == ">>>" else None)
                    if fill_g is not None:
                        rect(cx0, row_y, cell, cell, lw=0.4, stroke_gray=0.3, fill_gray=fill_g)
                    fsize = 5.0 if len(sym) >= 4 else (5.8 if len(sym) == 3 else 6.6)
                    text(cx0 + 2.0, row_y + 5.5, sym, size=fsize, bold=True, gray=0.05)

        rect(grid_x0, grid_y0, grid_w, grid_h, lw=1.1, stroke_gray=0.0)
        for k in (4, 8):
            line(grid_x0 + k * cell, grid_y0, grid_x0 + k * cell, grid_y0 + grid_h, lw=0.75, gray=0.15)
            line(grid_x0, grid_y0 + k * cell, grid_x0 + grid_w, grid_y0 + k * cell, lw=0.75, gray=0.15)

        notes_y = by + 6
        notes_h = grid_y0 - by - 10
        rect(bx + 6, notes_y, col_w - 12, notes_h, lw=0.5, stroke_gray=0.5)
        text(bx + 10, notes_y + notes_h - 10, "Puzzle Gimmick / Solution Notes:", size=7.0, bold=True, gray=0.25)
        if filled:
            text(bx + 10, notes_y + notes_h - 21, st["notes"][0], size=6.1, gray=0.1)
            text(bx + 10, notes_y + notes_h - 32, st["notes"][1], size=6.1, gray=0.1)
        else:
            line(bx + 10, notes_y + notes_h - 22, bx + col_w - 10, notes_y + notes_h - 22, lw=0.3, gray=0.75)
            line(bx + 10, notes_y + notes_h - 33, bx + col_w - 10, notes_y + notes_h - 33, lw=0.3, gray=0.75)

    return "\n".join(ops).encode("ascii")

def generate_pdf(filename="ROBODOG_Stage_Map_Sheet_A4.pdf"):
    W, H = 595.28, 841.89
    s1 = build_page_ops(filled=True)
    s2 = build_page_ops(filled=False)

    objs = []
    objs.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objs.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R 7 0 R] /Count 2 >>\nendobj\n")
    objs.append(f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W:.2f} {H:.2f}] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n".encode("ascii"))
    objs.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objs.append(b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")
    objs.append(f"6 0 obj\n<< /Length {len(s1)} >>\nstream\n".encode("ascii") + s1 + b"\nendstream\nendobj\n")
    objs.append(f"7 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W:.2f} {H:.2f}] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 8 0 R >>\nendobj\n".encode("ascii"))
    objs.append(f"8 0 obj\n<< /Length {len(s2)} >>\nstream\n".encode("ascii") + s2 + b"\nendstream\nendobj\n")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for o in objs:
        offsets.append(len(pdf))
        pdf.extend(o)
    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))

    with open(filename, "wb") as f:
        f.write(pdf)
    print(f"Generated {filename} ({len(pdf)} bytes, 2 pages)")

if __name__ == "__main__":
    generate_pdf()
