#!/usr/bin/env python3
"""
generate_stage_guide.py - Generate an Illustrated 16-Stage Strategy Guide (攻略本)
Parses src/data/stage1.h directly for 100% exact map layouts, enemies, items & time limits.
Outputs:
  - docs/STEAM_HOUND_Stage_Guide.pdf (4-page A4 full-color Strategy Guide PDF)
  - docs/STAGE_GUIDE.html (Illustrated HTML Strategy Guide)
"""

import os
import re
import zlib
from generate_manual import PALETTE, GRIDS

STAGE_META = [
    (1,  "CLASSIC ARENA",       "Normal",  "Start with the top-left Pink Cat to chain-drop down the left lane."),
    (2,  "TWIN TOWERS",         "Normal",  "Grab the Water (W) at bottom-left, then clear the twin towers from top."),
    (3,  "PYRAMID PEAK",        "Normal",  "Kick a ball from the top peak to sweep the lower stepped ledges."),
    (4,  "FUNNEL DECK",         "Normal",  "Watch the twin Spider Drones in the middle; trap the Armored Cat first."),
    (5,  "ZIG-ZAG STAIRS",      "Normal",  "Use the staggered stairs to lure Green Chargers and chain-kick them."),
    (6,  "TRIPLE ISLANDS",      "Normal",  "Three vertical columns! Collect Fuel on the outer islands before center."),
    (7,  "TWIN BRIDGES",        "Normal",  "Long decks are ideal for 4x+ ball chains; watch out for twin Hoppers."),
    (8,  "FORTRESS CHAMBER",    "Normal",  "Dual Floating Drones guard the upper gaps. Time jumps between sweeps."),
    (9,  "STEPPING STONES",     "Normal",  "Short ledges make ball chains tricky; Water (W) helps reach across gaps."),
    (10, "HOURGLASS",           "Normal",  "Wide top & bottom decks! Watch the twin Spider Drones on the flanks."),
    (11, "ARENA RING",          "Hard",    "Enemies move faster! Clear outer ring Fuel Drums early before HURRY!"),
    (12, "CASCADE FALLS",       "Hard",    "Slanted tiers let a single top-left ball roll all the way down."),
    (13, "CROSSROAD",           "Hard",    "Heavy enemy density in center. Use Water (W) to trap safely from afar."),
    (14, "GAUNTLET DECKS",      "Hard",    "Full-width upper decks allow massive chains. Watch fast Spider Drones."),
    (15, "SKY PILLARS",         "Extreme", "All enemies at high speed (50s limit)! Prioritize Fuel Drums if risky."),
    (16, "FINAL STEAM CITADEL", "Extreme", "Final arena (50s limit)! Use Water (W) + ball chains or Pacifist route."),
]

def parse_stages(path="src/data/stage1.h"):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    # Parse g_stages time limits
    times = [int(m) for m in re.findall(r"\{\s*stage\d+_bg\s*,\s*stage\d+_spawn\s*,\s*(\d+)\s*\}", src)]

    stages = []
    for i in range(1, 17):
        bg_m = re.search(rf"stage{i}_bg\[.*?\]\s*=\s*\{{(.*?)\}};", src, re.S)
        sp_m = re.search(rf"stage{i}_spawn\[\]\s*=\s*\{{(.*?)\}};", src, re.S)
        bg_tokens = re.findall(r"[_G]", bg_m.group(1))
        grid = [bg_tokens[r * 16 : (r + 1) * 16] for r in range(12)]

        spawns = []
        for line in sp_m.group(1).splitlines():
            line = line.strip().rstrip(",")
            if not line or line == "0xFF":
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 4:
                spawns.append((parts[0], int(parts[1]), int(parts[2]), int(parts[3])))

        stages.append({
            "num": i,
            "title": STAGE_META[i - 1][1],
            "tier": STAGE_META[i - 1][2],
            "tip": STAGE_META[i - 1][3],
            "time": times[i - 1] if i - 1 < len(times) else 60,
            "grid": grid,
            "spawns": spawns,
        })
    return stages

def count_spawns(spawns):
    counts = {"pink": 0, "green": 0, "armor": 0, "hopper": 0, "heli": 0, "crawl": 0, "fuel": 0, "water": 0}
    for typ, x, y, param in spawns:
        if typ == "OBJ_BG_ENEMY":
            kind = (param >> 1) & 3
            if kind == 2: counts["armor"] += 1
            elif kind == 1: counts["green"] += 1
            else: counts["pink"] += 1
        elif typ == "OBJ_ENEMY_HOPPER": counts["hopper"] += 1
        elif typ == "OBJ_ENEMY_HELI": counts["heli"] += 1
        elif typ == "OBJ_ENEMY_CRAWL": counts["crawl"] += 1
        elif typ == "OBJ_TARGET_ITEM": counts["fuel"] += 1
        elif typ == "OBJ_STEAM_UP_ITEM": counts["water"] += 1
    return counts

def spawn_grid_key(typ, param):
    if typ == "OBJ_PLAYER": return "dog"
    if typ == "OBJ_TARGET_ITEM": return "fuel"
    if typ == "OBJ_STEAM_UP_ITEM": return "water"
    if typ == "OBJ_BG_ENEMY":
        kind = (param >> 1) & 3
        return "armor" if kind == 2 else ("charger" if kind == 1 else "cat")
    if typ == "OBJ_ENEMY_HOPPER": return "hopper"
    if typ == "OBJ_ENEMY_HELI": return "drone"
    if typ == "OBJ_ENEMY_CRAWL": return "spider"
    return None

def svg_sprite_defs():
    defs = []
    for key in ("dog", "fuel", "water", "cat", "charger", "armor", "hopper", "drone", "spider"):
        grid = GRIDS[key]
        rects = []
        for py in range(16):
            for px in range(16):
                c = grid[py][px]
                if c > 0:
                    r, g, b = PALETTE[c]
                    rects.append(f'<rect x="{px}" y="{py}" width="1" height="1" fill="rgb({r},{g},{b})"/>')
        defs.append(f'<g id="sp-{key}">{"".join(rects)}</g>')
    return "<defs>" + "".join(defs) + "</defs>"

def stage_to_svg(st):
    # Render 16x12 stage mini-map at exact 256x192 MSX1 coordinates with real 16x16 pixel art
    elems = [svg_sprite_defs()]
    for y in range(12):
        for x in range(16):
            if st["grid"][y][x] == "G":
                gy = y * 16 + (8 if (3 <= y <= 9 and (y & 1)) else 0)
                elems.append(f'<rect x="{x*16}" y="{gy}" width="16" height="5" fill="#5455ed"/>')
                elems.append(f'<rect x="{x*16}" y="{gy}" width="16" height="1" fill="#cccccc"/>')

    for typ, x, y, param in st["spawns"]:
        key = spawn_grid_key(typ, param)
        if key:
            sy = y * 16 + (8 if (2 <= y <= 8 and not (y & 1) and typ in ("OBJ_TARGET_ITEM", "OBJ_STEAM_UP_ITEM", "OBJ_BG_ENEMY")) else 0)
            elems.append(f'<use href="#sp-{key}" x="{x*16}" y="{sy}"/>')

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 192" shape-rendering="crispEdges" '
        'style="width:100%;background:#101018;border-radius:6px;border:1px solid #94a3b8;">'
        + "".join(elems) + "</svg>"
    )

def write_html_guide(stages):
    os.makedirs("docs", exist_ok=True)
    cards = []
    for st in stages:
        c = count_spawns(st["spawns"])
        tier_cls = "tier-ext" if st["tier"] == "Extreme" else ("tier-hard" if st["tier"] == "Hard" else "tier-norm")
        cards.append(f"""
        <div class="stage-card">
          <div class="stage-head">
            <span class="stage-num">STAGE {st['num']:02d}</span>
            <span class="stage-title">{st['title']}</span>
            <span class="tier {tier_cls}">{st['tier']} &bull; {st['time']}s</span>
          </div>
          {stage_to_svg(st)}
          <div class="stats">
            <span>Fuel(F): <b>{c['fuel']}</b></span>
            <span>Water(W): <b>{c['water']}</b></span>
            <span>Cats(N/C/A): <b>{c['pink']}/{c['green']}/{c['armor']}</b></span>
            <span>Hop/Heli/Spd: <b>{c['hopper']}/{c['heli']}/{c['crawl']}</b></span>
          </div>
          <div class="tip">{st['tip']}</div>
        </div>""")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>STEAM HOUND - 16-Stage Strategy Guide</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 24px; background: #f1f4f9; color: #1e293b; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
.wrap {{ max-width: 1040px; margin: 0 auto; background: #fff; border: 1px solid #cbd5e1; border-radius: 12px; padding: 24px 28px; }}
header {{ border-bottom: 2px solid #e2e8f0; padding-bottom: 14px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 10px; }}
h1 {{ margin: 0; font-size: 26px; color: #3b4cca; }}
.legend {{ font-size: 12px; color: #475569; }}
.grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
.stage-card {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 12px; page-break-inside: avoid; }}
.stage-head {{ display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }}
.stage-num {{ background: #3b4cca; color: #fff; font-weight: 700; font-size: 12px; padding: 2px 7px; border-radius: 4px; }}
.stage-title {{ font-weight: 700; font-size: 14px; color: #0f172a; flex: 1; }}
.tier {{ font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 99px; }}
.tier-norm {{ background: #dbeafe; color: #1e40af; }}
.tier-hard {{ background: #fef3c7; color: #b45309; }}
.tier-ext {{ background: #fee2e2; color: #b91c1c; }}
.stats {{ display: flex; flex-wrap: wrap; gap: 10px; font-size: 12px; color: #334155; margin-top: 8px; }}
.tip {{ font-size: 12px; color: #475569; margin-top: 6px; border-top: 1px solid #e2e8f0; padding-top: 5px; }}
@media print {{ body {{ background: #fff; padding: 0; }} .wrap {{ border: none; }} }}
</style></head>
<body><div class="wrap">
<header>
  <h1>STEAM HOUND &mdash; 16-STAGE STRATEGY GUIDE</h1>
  <div class="legend"><b>P</b>=Player &bull; <b>F</b>=Fuel &bull; <b>W</b>=Water &bull; <b>N/C/A</b>=Pink/Green/Armored Cat &bull; Triangle=Hopper &bull; Yellow=Drone &bull; Purple=Spider</div>
</header>
<div class="grid">{''.join(cards)}</div>
</div></body></html>"""
    with open("docs/STAGE_GUIDE.html", "w", encoding="utf-8") as f:
        f.write(html)

def build_pdf_guide(stages, out_path="docs/STEAM_HOUND_Stage_Guide.pdf"):
    W, H = 595.28, 841.89  # A4
    page_objs_content = []

    for page_idx in range(4):
        ops = []
        def rgb_f(r, g, b): return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} rg"
        def rgb_s(r, g, b): return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} RG"
        def box(x, y, w, h, fill, stroke=None, lw=0.8):
            ops.append(rgb_f(*fill))
            if stroke:
                ops.append(f"{lw:.2f} w " + rgb_s(*stroke) + f" {x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
            else:
                ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")
        def txt(x, y, s, size=9, bold=False, color=(30, 41, 59)):
            font = "/F2" if bold else "/F1"
            esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            ops.append(f"BT {font} {size:.1f} Tf {rgb_f(*color)} {x:.2f} {y:.2f} Td ({esc}) Tj ET")

        box(0, 0, W, H, (255, 255, 255))
        # Page header
        txt(32, H - 36, f"STEAM HOUND - 16-STAGE STRATEGY GUIDE (Page {page_idx + 1}/4)", 13, True, (59, 76, 202))
        txt(32, H - 50, "All 16x12 maps rendered with actual MSX1 character, item, and enemy icons.", 7.8, False, (71, 85, 105))

        chunk = stages[page_idx * 4 : (page_idx + 1) * 4]
        for slot, st in enumerate(chunk):
            col = slot % 2
            row = slot // 2
            cx = 32 + col * 272
            cy = H - 418 - row * 372
            cw, ch = 258, 355

            box(cx, cy, cw, ch, (248, 250, 252), (203, 213, 225), 1.0)
            tier_col = (185, 28, 28) if st["tier"] == "Extreme" else ((180, 83, 9) if st["tier"] == "Hard" else (30, 64, 175))
            txt(cx + 10, cy + ch - 20, f"STAGE {st['num']:02d}: {st['title']}", 10, True, (15, 23, 42))
            txt(cx + 10, cy + ch - 33, f"Difficulty: {st['tier']}  |  Time Limit: {st['time']}s", 8.2, True, tier_col)

            # Mini-map (16x12 cells -> 14.5 x 12 px per cell = 232 x 144)
            mx, my = cx + 13, cy + ch - 186
            mw, mh = 232, 144
            box(mx, my, mw, mh, (16, 16, 24), (100, 116, 139), 1.0)
            cell_w, cell_h = mw / 16.0, mh / 12.0

            for gy in range(12):
                for gx in range(16):
                    if st["grid"][gy][gx] == "G":
                        rx = mx + gx * cell_w
                        ry = my + (11 - gy) * cell_h + (2 if (3 <= gy <= 9 and (gy & 1)) else 6)
                        box(rx, ry, cell_w, 4.0, (84, 85, 237))
                        box(rx, ry + 3.0, cell_w, 1.0, (204, 204, 204))

            px_sz = 0.72
            for typ, sx, sy, param in st["spawns"]:
                key = spawn_grid_key(typ, param)
                if not key:
                    continue
                grid = GRIDS[key]
                ox = mx + sx * cell_w + (cell_w - 16 * px_sz) * 0.5
                y_shift = -4.0 if (2 <= sy <= 8 and not (sy & 1) and typ in ("OBJ_TARGET_ITEM", "OBJ_STEAM_UP_ITEM", "OBJ_BG_ENEMY")) else 0.0
                oy = my + (11 - sy) * cell_h + (cell_h - 16 * px_sz) * 0.5 + y_shift
                for py in range(16):
                    for px in range(16):
                        c = grid[py][px]
                        if c > 0:
                            r, g, b = PALETTE[c]
                            rx = ox + px * px_sz
                            ry = oy + (15 - py) * px_sz
                            ops.append(f"{rgb_f(r,g,b)} {rx:.2f} {ry:.2f} {px_sz:.2f} {px_sz:.2f} re f")

            c = count_spawns(st["spawns"])
            txt(cx + 12, cy + 144, f"Items: Fuel(F) x{c['fuel']}   Water(W) x{c['water']}", 8.5, True, (30, 58, 138))
            txt(cx + 12, cy + 128, f"Cats: Pink x{c['pink']}  Green x{c['green']}  Armored x{c['armor']}", 8.2, False, (51, 65, 85))
            txt(cx + 12, cy + 114, f"Sprites: Hopper x{c['hopper']}  Drone x{c['heli']}  Spider x{c['crawl']}", 8.2, False, (51, 65, 85))

            # Word-wrap strategy tip
            words = st["tip"].split()
            lines, cur = [], ""
            for w_tok in words:
                if len(cur + " " + w_tok) <= 44:
                    cur = (cur + " " + w_tok).strip()
                else:
                    lines.append(cur)
                    cur = w_tok
            if cur: lines.append(cur)
            txt(cx + 12, cy + 92, "Strategy Tip:", 8.5, True, (29, 78, 216))
            for li, lstr in enumerate(lines[:3]):
                txt(cx + 12, cy + 78 - li * 13, lstr, 8.2, False, (71, 85, 105))

        txt(165, 24, "(C) 2025-2026 MSX-MAGAZINE.COM / TAK.H. - STEAM HOUND Strategy Guide", 8.5, False, (100, 116, 139))
        page_objs_content.append(zlib.compress("\n".join(ops).encode("latin1")))

    # Assemble 4-page PDF
    # Obj 1: Catalog, Obj 2: Pages, Obj 3: F1, Obj 4: F2
    # Pages: 5..8, Contents: 9..12
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [5 0 R 6 0 R 7 0 R 8 0 R] /Count 4 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
    ]
    for p in range(4):
        page_id = 5 + p
        cont_id = 9 + p
        objs.append(
            f"{page_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {cont_id} 0 R >>\nendobj\n".encode("ascii")
        )
    for p in range(4):
        cont_id = 9 + p
        comp = page_objs_content[p]
        objs.append(
            f"{cont_id} 0 obj\n<< /Length {len(comp)} /Filter /FlateDecode >>\nstream\n".encode("ascii")
            + comp + b"\nendstream\nendobj\n"
        )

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

    with open(out_path, "wb") as f:
        f.write(pdf)

def main():
    stages = parse_stages()
    write_html_guide(stages)
    build_pdf_guide(stages)
    print(f"[OK] Generated docs/STAGE_GUIDE.html & docs/STEAM_HOUND_Stage_Guide.pdf ({len(stages)} stages)")

if __name__ == "__main__":
    main()
