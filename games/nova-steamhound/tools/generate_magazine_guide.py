#!/usr/bin/env python3
"""
generate_magazine_guide.py - Generate MSX-MAGAZINE.com Special Feature & Strategy Guide
Balanced 2-page A4 magazine format (Stages 01-04 on Page 1, Stages 05-16 on Page 2):
  - docs/MSX_MAGAZINE_GUIDE.html
  - docs/MSX_MAGAZINE_GUIDE.md
  - docs/MSX_MAGAZINE_GUIDE.pdf
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
from generate_manual import PALETTE, GRIDS
from generate_stage_guide import parse_stages, count_spawns, stage_to_svg, svg_sprite_defs, spawn_grid_key


def icon_svg(key, size=26):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges" '
        f'style="background:#101018;border-radius:4px;border:1px solid #cbd5e1;flex-shrink:0;">'
        f'{svg_sprite_defs()}<use href="#sp-{key}" x="0" y="0"/></svg>'
    )


def render_stage_cards_html(stages):
    cards = []
    for st in stages:
        c = count_spawns(st["spawns"])
        total_enemies = c["pink"] + c["green"] + c["armor"] + c["hopper"] + c["heli"] + c["crawl"]
        tier_bg = "#dcfce7;color:#166534" if st["tier"] == "Normal" else ("#fef3c7;color:#92400e" if st["tier"] == "Hard" else "#fee2e2;color:#991b1b")
        cards.append(f"""
        <div class="st-card">
          <div class="st-head">
            <span>STAGE {st['num']:02d} <span class="st-sub">{st['title']}</span></span>
            <span class="st-badge" style="background:{tier_bg}">{st['tier']} | {st['time']}s</span>
          </div>
          <div class="st-body">
            <div class="st-map">{stage_to_svg(st)}</div>
            <div class="st-info">
              <div class="st-counts">Fuel:{c['fuel']} | Water:{c['water']} | Foes:{total_enemies}</div>
              <p>{st['tip']}</p>
            </div>
          </div>
        </div>""")
    return "".join(cards)


def build_html(stages):
    p1_cards = render_stage_cards_html(stages[:4])
    p2_cards = render_stage_cards_html(stages[4:])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>STEAM HOUND - MSX-MAGAZINE.com Special Feature & Strategy Guide</title>
<style>
  @page {{ size: A4 portrait; margin: 8mm; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: "Helvetica Neue", Arial, sans-serif; color: #1e293b; background: #e2e8f0; line-height: 1.3; font-size: 8.8pt; }}
  .page {{ width: 210mm; height: 297mm; margin: 8mm auto; background: #fff; padding: 8mm 10mm; box-shadow: 0 4px 16px rgba(0,0,0,0.15); position: relative; display: flex; flex-direction: column; overflow: hidden; }}
  @media print {{
    body {{ background: #fff; }}
    .page {{ width: 100%; height: 279mm; margin: 0; padding: 2mm 4mm; box-shadow: none; page-break-after: always; }}
    .page:last-child {{ page-break-after: auto; }}
  }}
  .mag-bar {{ background: #dc2626; color: #fff; font-weight: 800; font-size: 8pt; padding: 2px 7px; display: inline-block; letter-spacing: 0.4px; margin-bottom: 4px; }}
  .header {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #0f172a; padding-bottom: 4px; margin-bottom: 6px; }}
  .header h1 {{ font-size: 18pt; font-weight: 900; letter-spacing: 0.5px; color: #0f172a; line-height: 1.05; }}
  .header .subtitle {{ font-size: 8pt; color: #0f766e; font-weight: 700; margin-top: 1px; }}
  .header .meta {{ text-align: right; font-size: 7.5pt; color: #475569; line-height: 1.35; }}
  .hero {{ display: flex; gap: 8px; background: #f8fafc; border: 1px solid #cbd5e1; padding: 6px 8px; margin-bottom: 5px; }}
  .hero-text {{ flex: 1.25; font-size: 7.8pt; }}
  .hero-text h2 {{ font-size: 9.2pt; color: #0f172a; margin-bottom: 3px; font-weight: 800; }}
  .hero-text p {{ margin-bottom: 4px; color: #334155; }}
  .hero-shot {{ flex: 0.75; text-align: center; }}
  .hero-shot img {{ width: 100%; border: 1.5px solid #0f172a; display: block; image-rendering: pixelated; }}
  .hero-shot .cap {{ font-size: 7pt; color: #475569; margin-top: 2px; font-style: italic; }}
  .sec-title {{ background: #0f172a; color: #fff; font-size: 8.2pt; font-weight: 800; padding: 2px 7px; margin: 4px 0 3px; letter-spacing: 0.3px; }}
  .two-col {{ display: flex; gap: 6px; }}
  .box {{ flex: 1; border: 1px solid #cbd5e1; padding: 4px 7px; background: #fff; font-size: 7.5pt; }}
  .box h3 {{ font-size: 7.8pt; color: #b91c1c; margin-bottom: 2px; border-bottom: 1px solid #e2e8f0; padding-bottom: 1px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 7.4pt; }}
  th, td {{ text-align: left; padding: 1.5px 3px; border-bottom: 1px solid #f1f5f9; }}
  th {{ color: #0f172a; font-weight: 700; }}
  .unit-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 6px; }}
  .unit-row {{ display: flex; align-items: center; gap: 8px; border: 1px solid #e2e8f0; padding: 3px 6px; background: #fafafa; font-size: 7.5pt; }}
  .unit-row strong {{ color: #0f172a; font-size: 8pt; }}
  .unit-row .desc {{ color: #475569; font-size: 7.3pt; }}
  .rules-list {{ font-size: 7.4pt; padding-left: 14px; color: #334155; margin-bottom: 3px; }}
  .rules-list li {{ margin-bottom: 1.5px; }}
  .footer {{ margin-top: auto; padding-top: 4px; border-top: 1px solid #cbd5e1; text-align: center; font-size: 7.4pt; color: #64748b; }}

  /* Stage Cards (Readable size: 2x2 on Page 1, 2x6 on Page 2) */
  .p2-head {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #0f172a; padding-bottom: 4px; margin-bottom: 6px; }}
  .p2-head h2 {{ font-size: 12pt; font-weight: 900; color: #0f172a; }}
  .p2-head span {{ font-size: 8pt; color: #0f766e; font-weight: 700; }}
  .st-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px 7px; }}
  .st-card {{ border: 1px solid #cbd5e1; background: #fff; }}
  .st-head {{ background: #0f172a; color: #fff; font-size: 7.8pt; font-weight: 800; padding: 2.5px 6px; display: flex; justify-content: space-between; align-items: center; }}
  .st-sub {{ color: #cbd5e1; font-weight: 500; margin-left: 4px; }}
  .st-badge {{ padding: 0 4px; border-radius: 2px; font-size: 7pt; font-weight: 800; }}
  .st-body {{ display: flex; gap: 6px; padding: 4px 5px; align-items: center; }}
  .st-map {{ width: 41%; flex-shrink: 0; }}
  .st-info {{ flex: 1; font-size: 8.8pt; color: #334155; line-height: 1.32; }}
  .st-counts {{ font-weight: 700; color: #0f172a; margin-bottom: 3px; font-size: 8.6pt; }}
  .editorial {{ margin-top: 7px; border: 1.5px solid #d97706; background: #fffbeb; padding: 6px 9px; font-size: 7.8pt; line-height: 1.32; }}
  .editorial h3 {{ color: #b45309; font-size: 8.5pt; margin-bottom: 3px; font-weight: 800; }}
  .editorial ol {{ padding-left: 16px; color: #451a03; }}
  .editorial li {{ margin-bottom: 2px; }}
</style>
</head>
<body>

<div class="page">
  <div><span class="mag-bar">MSX-MAGAZINE.com SPECIAL FEATURE &amp; STRATEGY GUIDE</span></div>
  <div class="header">
    <div>
      <h1>STEAM HOUND</h1>
    </div>
    <div class="meta">
      Author: TAK.H / MSX-MAGAZINE.com
    </div>
  </div>

  <div class="hero">
    <div class="hero-text">
      <h2>HIGH-PRESSURE STEAM ACTION!</h2>
      <p>Guide the clockwork steam-powered hound across 16 varied industrial arenas! Blast enemies with your Steam Breath to trap Cats inside fluffy Steam Balls, then kick and roll them across girders to crush foes for massive chain bonuses.</p>
      <p>Collect every Fuel Drum (F) in the stage to advance—or attempt the Pacifist challenge by grabbing all Fuel Drums without defeating a single enemy for a 1UP!</p>
    </div>
    <div class="hero-shot" style="flex:1.15;">
      <img src="screenshots/steamhound_stage01.png" alt="STEAM HOUND Stage 01 MSX1">
      <div class="cap">Gameplay Screen (Stage 01)</div>
    </div>
  </div>

  <div class="sec-title">1. CONTROLS (KEYBOARD / JOYSTICK) &amp; EASY vs. HARD MODE</div>
  <div class="two-col">
    <div class="box">
      <h3>KEYBOARD &amp; JOYSTICK CONTROLS</h3>
      <table>
        <tr><th>Title</th><td>L/R: Mode (EASY/HARD) | SPACE: Start</td></tr>
        <tr><th>Move</th><td>LEFT / RIGHT Arrows or Joystick 1</td></tr>
        <tr><th>Jump</th><td>SPACE or Trigger A (variable height)</td></tr>
        <tr><th>Breath</th><td>Z / M or Trigger B (trap / stun foes)</td></tr>
        <tr><th>Other</th><td>R: Restart Stage | ESC: Debug Menu</td></tr>
      </table>
    </div>
    <div class="box">
      <h3>DIFFICULTY COMPARISON</h3>
      <table>
        <tr><th>Feature</th><th>EASY MODE</th><th>HARD MODE</th></tr>
        <tr><td>Trapped Cats</td><td>Stay in Steam Ball</td><td>Revive as Armored Cat</td></tr>
        <tr><td>Armored Cat</td><td>2 Breath hits to trap</td><td>Deflects Steam Breath!</td></tr>
        <tr><td>Water (W) 2x</td><td>Lasts entire stage</td><td>15-second time limit</td></tr>
      </table>
    </div>
  </div>

  <div class="sec-title">2. PLAYER, ITEMS, ENEMIES &amp; SCORING</div>
  <div class="unit-grid">
    <div class="unit-row">{icon_svg("dog", 40)}<div><strong>STEAM HOUND (Player)</strong><div class="desc">Walk, jump &amp; fire Steam Breath. Kick Steam Balls to roll!</div></div></div>
    <div class="unit-row">{icon_svg("fuel", 40)}<div><strong>FUEL DRUM (F) — +500 pts</strong><div class="desc">Main objective! Collect all Fuel Drums to clear the stage.</div></div></div>
    <div class="unit-row">{icon_svg("water", 40)}<div><strong>WATER BOTTLE (W) — +500 pts</strong><div class="desc">Doubles Steam Breath range (2 &rarr; 4 blocks) safely!</div></div></div>
    <div class="unit-row">{icon_svg("ball", 40)}<div><strong>STEAM BALL CHAIN</strong><div class="desc">500 (2x) &rarr; 1,000 (4x) &rarr; 2,000 (8x) &rarr; 4,000 (16x) pts!</div></div></div>
    <div class="unit-row">{icon_svg("cat", 40)}<div><strong>PINK CAT &amp; GREEN CHARGER</strong><div class="desc">Pink patrols; Green charges fast on same floor (1 hit).</div></div></div>
    <div class="unit-row">{icon_svg("armor", 40)}<div><strong>ARMORED CAT [BG]</strong><div class="desc">2 hits in EASY; deflects Breath in HARD (use Ball!).</div></div></div>
    <div class="unit-row">{icon_svg("hopper", 40)}<div><strong>HOPPER &amp; FLOATING DRONE</strong><div class="desc">Hopper leaps decks; Drone flies &amp; steers at your height.</div></div></div>
    <div class="unit-row">{icon_svg("spider", 40)}<div><strong>SPIDER DRONE [Sprite]</strong><div class="desc">Scuttles horizontally and drops fast to ambush below.</div></div></div>
  </div>
  <ul class="rules-list" style="margin-top:3px;">
    <li><strong>1UP (Max 7) &amp; TIMER:</strong> Clear: +1,000 + Time&times;10. Score <strong>8,000+ pts</strong> in 1 stage or clear with 0 kills (<strong>Pacifist 1UP</strong>). 10s: HURRY!, 5s: Tier 2 speed.</li>
  </ul>

  <div class="sec-title">3. COMPLETE 16-STAGE STRATEGY GUIDE (STAGES 01–04)</div>
  <div class="st-grid">
    {p1_cards}
  </div>

  <div class="footer">MSX-MAGAZINE.com Feature &amp; Strategy Guide | Page 1/2 | Turn over for Stages 05–16 &amp; Editorial Hints -&gt;</div>
</div>

<div class="page">
  <div class="p2-head">
    <h2>COMPLETE 16-STAGE STRATEGY GUIDE (STAGES 05–16)</h2>
    <span>MSX1-Faithful Maps &amp; Editorial Hints</span>
  </div>
  <div class="st-grid">
    {p2_cards}
  </div>
  <div class="editorial">
    <h3>EDITORIAL COLUMN: THREE GOLDEN RULES FOR STEAM HOUND</h3>
    <ol>
      <li><strong>CHAIN FOR 8,000 PTS 1UP:</strong> A single 4-enemy Steam Ball chain yields 500 + 1,000 + 2,000 + 4,000 = 7,500 pts! Combine one good chain with Fuel Drums to hit 8,000+ pts in a single stage for an extra life.</li>
      <li><strong>WATER BEFORE BREATHING:</strong> Grab Water Bottles (W) early—doubling your range to 4 blocks lets you safely trap Green Chargers and stun Hoppers before they close in.</li>
      <li><strong>PACIFIST OR SWEEP:</strong> In HARD mode, Armored Cats deflect Steam Breath—use rolling Pink/Green Steam Balls to crush them, or weave around them for a Pacifist 1UP!</li>
    </ol>
  </div>
  <div class="footer">MSX-MAGAZINE.com Feature &amp; Strategy Guide | Page 2/2 | (C) 2025-2026 MSX-MAGAZINE.com</div>
</div>

</body>
</html>
"""


def build_md(stages):
    lines = [
        "# MSX-MAGAZINE.com SPECIAL FEATURE & STRATEGY GUIDE",
        "## STEAM HOUND",
        "Author: TAK.H / MSX-MAGAZINE.com",
        "",
        "---",
        "",
        "### HIGH-PRESSURE STEAM ACTION!",
        "Guide the clockwork steam-powered hound across 16 varied industrial arenas! Blast enemies with your Steam Breath to trap Cats inside fluffy Steam Balls, then kick and roll them across girders to crush entire lines of foes for massive chain bonuses.",
        "",
        "Collect every Fuel Drum (`F`) in the stage to advance—or attempt the ultimate Pacifist challenge by grabbing all Fuel Drums without defeating a single enemy for a 1UP!",
        "",
        "![STEAM HOUND Stage 01](screenshots/steamhound_stage01.png)",
        "",
        "---",
        "",
        "## 1. CONTROLS & DIFFICULTY",
        "- **Title**: LEFT / RIGHT (Select EASY/HARD) | SPACE / Trigger A (Start)",
        "- **In-Game**: LEFT / RIGHT or Joystick 1 (Move) | SPACE / Trigger A (Variable Jump) | Z / M / Trigger B (Steam Breath)",
        "- **Other**: R (Restart Stage) | ESC (Debug / Stage Select Menu)",
        "",
        "| Feature | EASY MODE | HARD MODE |",
        "| :--- | :--- | :--- |",
        "| Trapped Cats | Stay inside Steam Ball | Break free as fast Armored Cats |",
        "| Armored Cat | 2 Breath hits to trap | Deflects Steam Breath |",
        "| Water (W) 2x | Lasts entire stage | 15-second time limit |",
        "",
        "## 2. ITEMS, ENEMIES & SCORING",
        "- **Fuel Drum (F)**: +500 pts. Collect all Fuel Drums in the stage to clear it.",
        "- **Water Bottle (W)**: +500 pts. Doubles Steam Breath range (2 -> 4 blocks).",
        "- **Steam Ball Chain**: 500 (2x) -> 1,000 (4x) -> 2,000 (8x) -> 4,000 (16x)!",
        "- **1UP Bonuses (Max 7)**: Earn 8,000+ pts in one stage, or clear without defeating/trapping any enemy (**Pacifist 1UP**).",
        "- **Timer**: 10s left = HURRY! (Tier 1 speed + BGM shift), 5s left = Tier 2 speed, 0s = Time Up.",
        "",
        "---",
        "",
        "## COMPLETE 16-STAGE STRATEGY GUIDE",
        "",
    ]
    for st in stages:
        c = count_spawns(st["spawns"])
        total_enemies = c["pink"] + c["green"] + c["armor"] + c["hopper"] + c["heli"] + c["crawl"]
        lines.append(
            f"- **STAGE {st['num']:02d} — {st['title']}** (`{st['tier']}`, {st['time']}s | "
            f"Fuel:{c['fuel']} Water:{c['water']} Foes:{total_enemies}): {st['tip']}"
        )
    lines.extend([
        "",
        "### THREE GOLDEN RULES FOR STEAM HOUND",
        "1. **CHAIN FOR 8,000 PTS 1UP**: Combine a 4-enemy Steam Ball chain (7,500 pts) with Fuel Drums to earn a 1UP in one stage.",
        "2. **WATER BEFORE BREATHING**: Grab Water Bottles (W) early to trap Green Chargers and stun Hoppers from 4 blocks away.",
        "3. **PACIFIST OR SWEEP**: In HARD mode, crush Armored Cats with rolling Steam Balls—or weave past foes for a Pacifist 1UP!",
    ])
    return "\n".join(lines) + "\n"


def decode_png_rgb(path):
    """Minimal pure-Python PNG decoder returning (width, height, rgb_bytes)."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    idat = bytearray()
    w = h = color_type = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, _, color_type = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    bpp = 3 if color_type == 2 else 4
    stride = w * bpp
    rgb = bytearray()
    prev = bytearray(stride)
    idx = 0
    for _ in range(h):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx:idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        prev = row
        if bpp == 3:
            rgb.extend(row)
        else:
            for i in range(0, stride, 4):
                rgb.extend(row[i:i + 3])
    return w, h, bytes(rgb)


def wrap_text(s, max_chars):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = (cur + " " + w) if cur else w
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_pdf(stages, out_path="docs/MSX_MAGAZINE_GUIDE.pdf"):
    W, H = 595.28, 841.89  # A4 portrait in points
    M = 24.0

    img_w, img_h, img_rgb = decode_png_rgb("docs/screenshots/steamhound_stage01.png")
    img_z = zlib.compress(img_rgb, 9)

    def make_helpers(ops):
        def rgb_f(r, g, b): return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} rg"
        def rgb_s(r, g, b): return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} RG"
        def box(x, y, w, h, fill, stroke=None, lw=0.7):
            ops.append(rgb_f(*fill))
            if stroke:
                ops.append(f"{lw:.2f} w " + rgb_s(*stroke) + f" {x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
            else:
                ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")
        def txt(x, y, s, size=8.5, bold=False, color=(30, 41, 59)):
            font = "/F2" if bold else "/F1"
            esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            ops.append(f"BT {font} {size:.1f} Tf {rgb_f(*color)} {x:.2f} {y:.2f} Td ({esc}) Tj ET")
        def draw_icon(key, ix, iy, sz=20):
            box(ix, iy, sz, sz, (16, 16, 24), (203, 213, 225), 0.6)
            px_s = (sz - 4.0) / 16.0
            ox, oy = ix + 2.0, iy + 2.0
            grid = GRIDS[key]
            for py in range(16):
                for px in range(16):
                    c = grid[py][px]
                    if c > 0:
                        r, g, b = PALETTE[c]
                        ops.append(f"{rgb_f(r,g,b)} {ox + px*px_s:.2f} {oy + (15-py)*px_s:.2f} {px_s:.2f} {px_s:.2f} re f")
        def draw_stage_card(st, cx, cy, card_w, card_h, mw, mh, font_sz, wrap_chars):
            box(cx, cy, card_w, card_h, (255, 255, 255), (203, 213, 225), 0.7)
            box(cx, cy + card_h - 14, card_w, 14, (15, 23, 42))
            txt(cx + 6, cy + card_h - 10, f"STAGE {st['num']:02d}  {st['title']}", 8.0, True, (255, 255, 255))

            badge_bg = (220, 252, 231) if st["tier"] == "Normal" else ((254, 243, 199) if st["tier"] == "Hard" else (254, 226, 226))
            badge_fg = (22, 101, 52) if st["tier"] == "Normal" else ((146, 64, 14) if st["tier"] == "Hard" else (153, 27, 27))
            box(cx + card_w - 64, cy + card_h - 12.5, 60, 11, badge_bg)
            txt(cx + card_w - 60, cy + card_h - 9.8, f"{st['tier']} | {st['time']}s", 7.0, True, badge_fg)

            mx, my = cx + 5, cy + (card_h - 14 - mh) / 2
            box(mx, my, mw, mh, (16, 16, 24), (148, 163, 184), 0.6)
            cw_cell, ch_cell = mw / 16.0, mh / 12.0
            for gy in range(12):
                for gx in range(16):
                    if st["grid"][gy][gx] == "G":
                        rx = mx + gx * cw_cell
                        ry = my + (11 - gy) * ch_cell + (1.0 if (3 <= gy <= 9 and (gy & 1)) else 3.0)
                        box(rx, ry, cw_cell, 2.5, (84, 85, 237))
                        box(rx, ry + 1.9, cw_cell, 0.6, (204, 204, 204))

            px_sz = mw / 256.0
            for typ, sx_i, sy_i, param in st["spawns"]:
                key = spawn_grid_key(typ, param)
                if not key:
                    continue
                grid = GRIDS[key]
                ox = mx + sx_i * cw_cell + (cw_cell - 16 * px_sz) * 0.5
                y_shift = -2.2 if (2 <= sy_i <= 8 and not (sy_i & 1) and typ in ("OBJ_TARGET_ITEM", "OBJ_STEAM_UP_ITEM", "OBJ_BG_ENEMY")) else 0.0
                oy = my + (11 - sy_i) * ch_cell + (ch_cell - 16 * px_sz) * 0.5 + y_shift
                for py in range(16):
                    for px in range(16):
                        c = grid[py][px]
                        if c > 0:
                            r, g, b = PALETTE[c]
                            ops.append(f"{rgb_f(r,g,b)} {ox + px*px_sz:.2f} {oy + (15-py)*px_sz:.2f} {px_sz:.2f} {px_sz:.2f} re f")

            c = count_spawns(st["spawns"])
            total_enemies = c["pink"] + c["green"] + c["armor"] + c["hopper"] + c["heli"] + c["crawl"]
            tx = mx + mw + 6
            txt(tx, cy + card_h - 29, f"Fuel:{c['fuel']} | Water:{c['water']} | Foes:{total_enemies}", font_sz, True, (15, 23, 42))
            for li, line in enumerate(wrap_text(st["tip"], wrap_chars)[:4]):
                txt(tx, cy + card_h - 45 - li * (font_sz + 3.2), line, font_sz, False, (51, 65, 85))

        return box, txt, draw_icon, draw_stage_card

    # ---------------- PAGE 1 ----------------
    ops1 = []
    box, txt, draw_icon, draw_stage_card = make_helpers(ops1)
    box(0, 0, W, H, (255, 255, 255))

    # Red magazine bar + Title header
    box(M, H - 34, 248, 13, (220, 38, 38))
    txt(M + 6, H - 30.5, "MSX-MAGAZINE.com SPECIAL FEATURE & STRATEGY GUIDE", 8.0, True, (255, 255, 255))

    txt(M, H - 56, "STEAM HOUND", 21, True, (15, 23, 42))
    txt(W - M - 150, H - 54, "Author: TAK.H / MSX-MAGAZINE.com", 8.2, False, (71, 85, 105))
    box(M, H - 62, W - 2 * M, 1.8, (15, 23, 42))

    # Hero Box + Enlarged Screenshot
    hh = 176
    hy = H - 68 - hh
    box(M, hy, W - 2 * M, hh, (248, 250, 252), (203, 213, 225), 0.8)
    txt(M + 10, hy + hh - 18, "HIGH-PRESSURE STEAM ACTION!", 11.0, True, (15, 23, 42))
    intro = [
        "Guide the clockwork steam-powered hound across",
        "16 industrial arenas! Blast enemies with Steam",
        "Breath to trap Cats inside fluffy Steam Balls,",
        "then kick and roll them across girders for",
        "massive chain bonuses.",
        "",
        "Collect every Fuel Drum (F) to advance--or clear",
        "with 0 kills for a Pacifist 1UP! Features 3ch",
        "PSG music and EASY / HARD rule sets.",
    ]
    for idx, line in enumerate(intro):
        if line:
            txt(M + 10, hy + hh - 36 - idx * 14.5, line, 9.5, False, (51, 65, 85))

    sw, sh = 226, 158
    sx, sy = W - M - sw - 8, hy + 13
    box(sx - 1.5, sy - 1.5, sw + 3, sh + 3, (15, 23, 42))
    ops1.append(f"q {sw:.2f} 0 0 {sh:.2f} {sx:.2f} {sy:.2f} cm /Im1 Do Q")
    txt(sx + 58, hy + 3, "Gameplay Screen (Stage 01)", 7.8, False, (71, 85, 105))

    # Section 1: Controls & Difficulty
    y = hy - 17
    box(M, y, W - 2 * M, 14, (15, 23, 42))
    txt(M + 6, y + 4, "1. CONTROLS (KEYBOARD / JOYSTICK) & EASY vs. HARD MODE", 8.5, True, (255, 255, 255))

    cy1 = y - 80
    cw_half = (W - 2 * M - 8) / 2
    box(M, cy1, cw_half, 76, (255, 255, 255), (203, 213, 225), 0.7)
    txt(M + 7, cy1 + 64, "KEYBOARD & JOYSTICK CONTROLS", 8.5, True, (185, 28, 28))
    ctrl_rows = [
        ("Title", "L/R: Mode (EASY/HARD) | SPACE: Start"),
        ("Move", "LEFT / RIGHT Arrows or Joystick 1"),
        ("Jump", "SPACE or Trigger A (variable height)"),
        ("Breath", "Z / M or Trigger B (trap / stun foes)"),
        ("Other", "R: Restart Stage | ESC: Debug Menu"),
    ]
    for i, (k, v) in enumerate(ctrl_rows):
        ry = cy1 + 50 - i * 11.4
        txt(M + 7, ry, k, 8.2, True, (15, 23, 42))
        txt(M + 48, ry, v, 8.2, False, (51, 65, 85))

    rx_box = M + cw_half + 8
    box(rx_box, cy1, cw_half, 76, (255, 255, 255), (203, 213, 225), 0.7)
    txt(rx_box + 7, cy1 + 64, "DIFFICULTY COMPARISON", 8.5, True, (185, 28, 28))
    txt(rx_box + 7, cy1 + 50, "Feature", 8.2, True, (15, 23, 42))
    txt(rx_box + 74, cy1 + 50, "EASY MODE", 8.2, True, (22, 101, 52))
    txt(rx_box + 162, cy1 + 50, "HARD MODE", 8.2, True, (185, 28, 28))
    diff_rows = [
        ("Trapped Cats", "Stay in Steam Ball", "Revive as Armored Cat"),
        ("Armored Cat", "2 Breath hits to trap", "Deflects Steam Breath!"),
        ("Water (W) 2x", "Lasts entire stage", "15-second time limit"),
    ]
    for i, (f, e, h) in enumerate(diff_rows):
        ry = cy1 + 35 - i * 13.5
        txt(rx_box + 7, ry, f, 8.1, True, (15, 23, 42))
        txt(rx_box + 74, ry, e, 8.0, False, (51, 65, 85))
        txt(rx_box + 162, ry, h, 8.0, False, (185, 28, 28))

    # Section 2: Player, Items, Enemies & Scoring (2x larger character icons!)
    y = cy1 - 17
    box(M, y, W - 2 * M, 14, (15, 23, 42))
    txt(M + 6, y + 4, "2. PLAYER, ITEMS, ENEMIES & SCORING", 8.5, True, (255, 255, 255))

    units_all = [
        ("dog", "STEAM HOUND (Player)", "Walk, jump & fire Breath. Kick Steam Balls!"),
        ("fuel", "FUEL DRUM (F) - +500 pts", "Collect all Fuel Drums to clear the stage."),
        ("water", "WATER BOTTLE (W) - +500", "Doubles Breath range (2 -> 4 blocks) safely!"),
        ("ball", "STEAM BALL CHAIN", "500 (2x) -> 1,000 (4x) -> 2,000 -> 4,000!"),
        ("cat", "PINK & GREEN CATS [BG]", "Pink patrols; Green charges on same floor."),
        ("armor", "ARMORED CAT [BG]", "2 hits in EASY; deflects Breath in HARD!"),
        ("hopper", "HOPPER & DRONE [Sprite]", "Hopper leaps decks; Drone steers in air."),
        ("spider", "SPIDER DRONE [Sprite]", "Scuttles & drops fast to ambush below."),
    ]
    uy = y - 41
    for idx, (key, title, desc) in enumerate(units_all):
        col, row = idx % 2, idx // 2
        ux = M + col * (cw_half + 8)
        cur_y = uy - row * 41
        box(ux, cur_y, cw_half, 38, (250, 250, 250), (226, 232, 240), 0.6)
        draw_icon(key, ux + 3, cur_y + 2, 34)
        txt(ux + 42, cur_y + 22, title, 8.6, True, (15, 23, 42))
        txt(ux + 42, cur_y + 9, desc, 7.8, False, (71, 85, 105))

    score_y = uy - 3 * 41 - 13
    txt(M + 2, score_y, "- CLEAR & 1UP (Max 7): +1,000 + Time x 10. Score 8,000+ pts in 1 stage OR 0 kills (Pacifist 1UP). Timer: 10s HURRY! / 5s Tier 2.", 8.0, False, (51, 65, 85))

    # Section 3 on Page 1: STAGES 01-04
    sy_hdr = score_y - 18
    box(M, sy_hdr, W - 2 * M, 14, (15, 23, 42))
    txt(M + 6, sy_hdr + 4, "3. COMPLETE 16-STAGE STRATEGY GUIDE (STAGES 01 - 04)", 8.5, True, (255, 255, 255))

    col_gap = 8.0
    card_w = (W - 2 * M - col_gap) / 2
    p1_card_h = 104.0
    p1_row_gap = 5.0
    p1_top = sy_hdr - 4
    for idx, st in enumerate(stages[:4]):
        col, row = idx % 2, idx // 2
        cx = M + col * (card_w + col_gap)
        cy = p1_top - (row + 1) * p1_card_h - row * p1_row_gap
        draw_stage_card(st, cx, cy, card_w, p1_card_h, 104.0, 78.0, 10.0, 22)

    box(M, 30, W - 2 * M, 0.7, (203, 213, 225))
    txt(140, 18, "MSX-MAGAZINE.com Feature & Strategy Guide | Page 1/2 | Turn over for Stages 05-16 & Editorial Hints ->", 7.6, False, (100, 116, 139))

    # ---------------- PAGE 2 (STAGES 05-16 + EDITORIAL) ----------------
    ops2 = []
    box2, txt2, _, draw_stage_card2 = make_helpers(ops2)
    box2(0, 0, W, H, (255, 255, 255))

    txt2(M, H - 34, "COMPLETE 16-STAGE STRATEGY GUIDE (STAGES 05 - 16)", 12.5, True, (15, 23, 42))
    txt2(W - M - 130, H - 33, "Faithful Maps & Editorial Hints", 8.0, True, (15, 118, 110))
    box2(M, H - 40, W - 2 * M, 1.8, (15, 23, 42))

    p2_card_h = 105.0
    p2_row_gap = 6.0
    p2_top = H - 48
    for idx, st in enumerate(stages[4:]):
        col, row = idx % 2, idx // 2
        cx = M + col * (card_w + col_gap)
        cy = p2_top - (row + 1) * p2_card_h - row * p2_row_gap
        draw_stage_card2(st, cx, cy, card_w, p2_card_h, 100.0, 75.0, 10.2, 22)

    # Editorial Column
    ey = 40
    eh = 74
    box2(M, ey, W - 2 * M, eh, (255, 251, 235), (217, 119, 6), 1.0)
    txt2(M + 8, ey + eh - 15, "EDITORIAL COLUMN: THREE GOLDEN RULES FOR STEAM HOUND", 9.2, True, (180, 83, 9))
    ed_lines = [
        "1. CHAIN FOR 8,000 PTS 1UP: A 4-enemy Steam Ball chain yields 7,500 pts! Combine with Fuel Drums for 8,000+ pts.",
        "2. WATER BEFORE BREATHING: Grab Water (W) early to double your range (4 blocks) and trap Chargers safely.",
        "3. PACIFIST OR SWEEP: In HARD mode, Armored Cats deflect Breath--crush them with Balls, or take Pacifist 1UP!",
    ]
    for i, el in enumerate(ed_lines):
        txt2(M + 8, ey + eh - 31 - i * 15.0, el, 8.6, False, (69, 26, 3))

    box2(M, 30, W - 2 * M, 0.7, (203, 213, 225))
    txt2(154, 18, "MSX-MAGAZINE.com Feature & Strategy Guide | Page 2/2 | (C) 2025-2026 MSX-MAGAZINE.com", 7.6, False, (100, 116, 139))

    # Assemble PDF Objects
    s1 = zlib.compress("\n".join(ops1).encode("latin1"))
    s2 = zlib.compress("\n".join(ops2).encode("latin1"))

    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> /XObject << /Im1 7 0 R >> >> /Contents 8 0 R >> endobj\n",
        b"4 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 9 0 R >> endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        b"6 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj\n",
        (f"7 0 obj << /Type /XObject /Subtype /Image /Width {img_w} /Height {img_h} "
         f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode /Length {len(img_z)} >>\nstream\n").encode("latin1") + img_z + b"\nendstream\nendobj\n",
        f"8 0 obj << /Length {len(s1)} /Filter /FlateDecode >>\nstream\n".encode("latin1") + s1 + b"\nendstream\nendobj\n",
        f"9 0 obj << /Length {len(s2)} /Filter /FlateDecode >>\nstream\n".encode("latin1") + s2 + b"\nendstream\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(len(pdf))
        pdf.extend(obj)
    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin1"))
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin1"))
    pdf.extend(f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin1"))

    with open(out_path, "wb") as f:
        f.write(pdf)


def main():
    os.makedirs("docs", exist_ok=True)
    stages = parse_stages("src/data/stage1.h")
    with open("docs/MSX_MAGAZINE_GUIDE.html", "w", encoding="utf-8") as f:
        f.write(build_html(stages))
    with open("docs/MSX_MAGAZINE_GUIDE.md", "w", encoding="utf-8") as f:
        f.write(build_md(stages))
    build_pdf(stages, "docs/MSX_MAGAZINE_GUIDE.pdf")
    print("[OK] Generated docs/MSX_MAGAZINE_GUIDE.html, docs/MSX_MAGAZINE_GUIDE.md, and docs/MSX_MAGAZINE_GUIDE.pdf")


if __name__ == "__main__":
    main()
