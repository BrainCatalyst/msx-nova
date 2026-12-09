#!/usr/bin/env python3
"""
generate_manual.py - Generate Illustrated Manuals for STEAM HOUND (MSXdev2026)
Outputs:
  - docs/MANUAL_EN.html (Self-contained illustrated English manual)
  - docs/MANUAL_JA.html (Self-contained illustrated Japanese manual)
  - docs/STEAM_HOUND_Manual_EN.pdf (2-page A4 full-color illustrated PDF manual)
"""

import os
import base64
import zlib

# TMS9918A 16-color RGB Palette
PALETTE = [
    (0, 0, 0),        # 0: Transparent
    (16, 16, 24),     # 1: Black / Deep BG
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

def sprite_16x16_to_grid(tl, tr, bl, br, fg_color, overlay=None, ov_color=8):
    grid = [[0] * 16 for _ in range(16)]
    for y in range(8):
        for x in range(8):
            if (tl[y] >> (7 - x)) & 1: grid[y][x] = fg_color
            if (tr[y] >> (7 - x)) & 1: grid[y][x + 8] = fg_color
            if (bl[y] >> (7 - x)) & 1: grid[y + 8][x] = fg_color
            if (br[y] >> (7 - x)) & 1: grid[y + 8][x + 8] = fg_color
    if overlay:
        otl, otr, obl, obr = overlay
        for y in range(8):
            for x in range(8):
                if (otl[y] >> (7 - x)) & 1: grid[y][x] = ov_color
                if (otr[y] >> (7 - x)) & 1: grid[y][x + 8] = ov_color
                if (obl[y] >> (7 - x)) & 1: grid[y + 8][x] = ov_color
                if (obr[y] >> (7 - x)) & 1: grid[y + 8][x + 8] = ov_color
    return grid

def block_16x16_to_grid(tl, tr, bl, br, col_t, col_b):
    grid = [[0] * 16 for _ in range(16)]
    for y in range(8):
        ct = col_t[y] >> 4
        cb = col_b[y] >> 4
        for x in range(8):
            if (tl[y] >> (7 - x)) & 1: grid[y][x] = ct
            if (tr[y] >> (7 - x)) & 1: grid[y][x + 8] = ct
            if (bl[y] >> (7 - x)) & 1: grid[y + 8][x] = cb
            if (br[y] >> (7 - x)) & 1: grid[y + 8][x + 8] = cb
    return grid

def grid_to_svg(grid, size=48):
    rects = []
    for y in range(16):
        for x in range(16):
            c = grid[y][x]
            if c > 0:
                r, g, b = PALETTE[c]
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="rgb({r},{g},{b})"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges" '
        f'style="background:#101018;border-radius:6px;border:2px solid #394066;padding:4px;">'
        + "".join(rects) + "</svg>"
    )

# Exact pixel data from src/data/graphics.c and tools/generate_graphics.py
DOG_BODY = (
    [0x00, 0x00, 0x41, 0x13, 0x0F, 0x0E, 0x0F, 0x0F],
    [0x00, 0x00, 0xE0, 0xF0, 0xF8, 0x3F, 0xE1, 0x01],
    [0x07, 0x07, 0x23, 0x33, 0x0E, 0x15, 0x15, 0x0E],
    [0x83, 0xE6, 0xFC, 0xFC, 0x1C, 0x2A, 0x2A, 0x1C],
)
DOG_ACC = (
    [0x00, 0x00, 0x40, 0x10, 0x00, 0x00, 0x00, 0x00],
    [0x00, 0x00, 0x00, 0x00, 0x00, 0xC0, 0x00, 0x00],
    [0x00, 0x00, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00],
    [0x00, 0x00, 0xF0, 0x00, 0x00, 0x00, 0x00, 0x00],
)
FUEL_DRUM = (
    [0x00, 0x3F, 0x7F, 0x3F, 0x7F, 0x38, 0x3B, 0x38],
    [0x00, 0xFC, 0xFE, 0xFC, 0xFE, 0x3C, 0xFC, 0x7C],
    [0x3B, 0x3B, 0x7F, 0x3F, 0x7F, 0x3F, 0x00, 0x00],
    [0xFC, 0xFC, 0xFE, 0xFC, 0xFE, 0xFC, 0x00, 0x00],
    [0x11, 0xF1, 0x91, 0x91, 0xB1, 0x81, 0x81, 0x81],
    [0x81, 0x81, 0xB1, 0x61, 0x61, 0x61, 0x11, 0x11],
)
WATER_BTL = (
    [0x03, 0x03, 0x07, 0x3F, 0x3F, 0x37, 0x36, 0x35],
    [0xC0, 0xC0, 0xE0, 0xFC, 0xFC, 0xDC, 0xDC, 0x5C],
    [0x33, 0x3B, 0x3F, 0x3F, 0x3F, 0x1F, 0x00, 0x00],
    [0x9C, 0xDC, 0xFC, 0xFC, 0xFC, 0xF8, 0x00, 0x00],
    [0xF1, 0xF1, 0x71, 0x71, 0x71, 0x71, 0x71, 0x71],
    [0x51, 0x51, 0x51, 0x51, 0x41, 0x41, 0x11, 0x11],
)
STEAM_BALL = (
    [0x03, 0x0F, 0x1F, 0x3B, 0x77, 0x7F, 0xFF, 0xFF],
    [0xC0, 0xF0, 0xF8, 0xFC, 0xEE, 0xFE, 0xFF, 0xFF],
    [0xFF, 0x7F, 0x7F, 0x3F, 0x1F, 0x0F, 0x03, 0x00],
    [0xFF, 0xFE, 0xFE, 0xFC, 0xF8, 0xF0, 0xC0, 0x00],
    [0x71, 0xF1, 0xF1, 0xF1, 0xF1, 0x71, 0xF1, 0x71],
    [0x71, 0xF1, 0x71, 0x71, 0x51, 0x51, 0x41, 0x11],
)
CAT_MINION = (
    [0x00, 0x06, 0x0F, 0x1F, 0x3D, 0x3F, 0x7F, 0x3F],
    [0x00, 0x60, 0xF0, 0xF8, 0xBC, 0xFC, 0xFE, 0xFC],
    [0x1F, 0x3F, 0x3F, 0x1E, 0x0C, 0x1C, 0x38, 0x00],
    [0xF8, 0xFC, 0xFC, 0x78, 0x30, 0x38, 0x1C, 0x00],
    [0x11, 0xF1, 0xD1, 0xD1, 0xF1, 0xD1, 0x81, 0xD1],
    [0xD1, 0xD1, 0x91, 0xD1, 0xE1, 0xE1, 0xF1, 0x11],
)
CHARGER_CAT = (
    [0x00, 0x06, 0x0F, 0x1F, 0x3D, 0x3F, 0x7F, 0x3F],
    [0x00, 0x60, 0xF0, 0xF8, 0xBC, 0xFC, 0xFE, 0xFC],
    [0x1F, 0x3F, 0x3F, 0x1E, 0x0C, 0x1C, 0x38, 0x00],
    [0xF8, 0xFC, 0xFC, 0x78, 0x30, 0x38, 0x1C, 0x00],
    [0x11, 0xF1, 0x31, 0x31, 0x81, 0x31, 0xB1, 0x21],
    [0x21, 0x21, 0xB1, 0x21, 0xC1, 0xC1, 0xF1, 0x11],
)
ARMOR_CAT = (
    [0x00, 0x1C, 0x3E, 0x3F, 0x7D, 0x7F, 0x7F, 0x7F],
    [0x00, 0x38, 0x7C, 0xFC, 0xBE, 0xFE, 0xFE, 0xFE],
    [0x7F, 0x3F, 0x3F, 0x1F, 0x1E, 0x1E, 0x3E, 0x00],
    [0xFE, 0xFC, 0xFC, 0xF8, 0x78, 0x78, 0x7C, 0x00],
    [0x11, 0xF1, 0xE1, 0xE1, 0x81, 0xE1, 0xB1, 0x51],
    [0x51, 0xE1, 0xB1, 0x51, 0xE1, 0xE1, 0xF1, 0x11],
)
HOPPER_SPR = (
    [0x01, 0x33, 0x17, 0x17, 0x77, 0x77, 0x7F, 0x7F],
    [0x80, 0xC0, 0xE0, 0xF0, 0x98, 0xBC, 0xFE, 0xFC],
    [0x7F, 0x3F, 0x0F, 0x1F, 0x1B, 0x18, 0x0F, 0x00],
    [0xF8, 0xF0, 0xC0, 0xE0, 0x60, 0x60, 0xC0, 0x00],
)
HELI_SPR = (
    [0x7F, 0x1F, 0x01, 0x07, 0x0D, 0x19, 0x1B, 0x19],
    [0xFE, 0xF8, 0x80, 0xE0, 0xB0, 0x98, 0xD8, 0x98],
    [0x1B, 0x0D, 0x07, 0x03, 0x06, 0x0C, 0x00, 0x00],
    [0xD8, 0xB0, 0xE0, 0xC0, 0x60, 0x30, 0x00, 0x00],
)

GRIDS = {
    "dog": sprite_16x16_to_grid(*DOG_BODY, 15, DOG_ACC, 8),
    "fuel": block_16x16_to_grid(*FUEL_DRUM),
    "water": block_16x16_to_grid(*WATER_BTL),
    "ball": block_16x16_to_grid(*STEAM_BALL),
    "cat": block_16x16_to_grid(*CAT_MINION),
    "charger": block_16x16_to_grid(*CHARGER_CAT),
    "armor": block_16x16_to_grid(*ARMOR_CAT),
    "hopper": sprite_16x16_to_grid(*HOPPER_SPR, 9),
    "drone": sprite_16x16_to_grid(*HELI_SPR, 11),
    "spider": sprite_16x16_to_grid(*HELI_SPR, 13),
}

def load_title_b64():
    path = "dist/steamhound_title_preview.png"
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px; background: #f1f4f9; color: #1e293b;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Hiragino Kaku Gothic ProN", sans-serif;
  line-height: 1.55;
}
.page {
  max-width: 900px; margin: 0 auto; background: #ffffff;
  border: 1px solid #cbd5e1; border-radius: 14px; padding: 28px 34px;
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
}
header {
  display: flex; align-items: center; justify-content: space-between; gap: 24px;
  border-bottom: 2px solid #e2e8f0; padding-bottom: 20px; margin-bottom: 22px;
}
.title-badge {
  display: inline-block; background: #3b4cca; color: #fff; font-weight: 700;
  font-size: 12px; letter-spacing: 1.2px; padding: 3px 10px; border-radius: 99px;
}
h1 {
  margin: 8px 0 6px; font-size: 34px; letter-spacing: 2px;
  color: #3b4cca;
}
h2 {
  font-size: 18px; color: #1d4ed8; border-left: 4px solid #3b4cca;
  padding-left: 10px; margin: 24px 0 12px;
}
.title-shot {
  width: 280px; border-radius: 8px; border: 2px solid #94a3b8;
  image-rendering: pixelated; flex-shrink: 0;
}
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.card {
  background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 14px 16px;
}
.cast-row {
  display: flex; align-items: center; gap: 14px; margin-bottom: 12px;
}
.cast-row:last-child { margin-bottom: 0; }
.cast-name { font-weight: 700; color: #0f172a; font-size: 14px; }
.cast-desc { font-size: 13px; color: #475569; }
table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
th, td { padding: 8px 10px; border-bottom: 1px solid #e2e8f0; text-align: left; }
th { color: #1e3a8a; font-weight: 700; }
kbd {
  background: #e2e8f0; border: 1px solid #94a3b8; border-radius: 4px;
  padding: 2px 7px; font-family: monospace; font-size: 12.5px; color: #0f172a;
}
.pill-easy { color: #b45309; font-weight: 700; }
.pill-hard { color: #dc2626; font-weight: 700; }
footer {
  margin-top: 24px; padding-top: 14px; border-top: 1px solid #e2e8f0;
  font-size: 12px; color: #64748b; text-align: center;
}
@media print {
  body { background: #fff; padding: 0; }
  .page { box-shadow: none; border: none; max-width: 100%; }
}
"""

def write_html_manuals(title_b64):
    os.makedirs("docs", exist_ok=True)
    svgs = {k: grid_to_svg(v, 48) for k, v in GRIDS.items()}
    title_img = f'<img class="title-shot" src="{title_b64}" alt="STEAM HOUND Title Screen">' if title_b64 else ""

    en_html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>STEAM HOUND - MSX1 Manual (MSXdev2026)</title>
<style>{CSS}</style></head>
<body><div class="page">
<header>
  <div>
    <span class="title-badge">MSXdev2026 ENTRY &bull; MSX1 32KB ROM</span>
    <h1>STEAM HOUND</h1>
    <p>Guide the steam-powered hound across 16 action-packed arenas! Encase enemies in Steam Balls and kick them into chains, or collect every Fuel Drum (F) to clear each stage.</p>
  </div>
  {title_img}
</header>

<div class="grid-2">
  <div class="card">
    <h2 style="margin-top:0">Controls</h2>
    <table>
      <tr><th>Title Screen</th><td><kbd>&larr;</kbd> / <kbd>&rarr;</kbd> Select Mode &bull; <kbd>SPACE</kbd> / Trig A Start</td></tr>
      <tr><th>Move</th><td><kbd>&larr;</kbd> <kbd>&rarr;</kbd> or Joystick 1</td></tr>
      <tr><th>Jump</th><td><kbd>SPACE</kbd> or Trigger A (hold for higher jump)</td></tr>
      <tr><th>Steam Breath</th><td><kbd>Z</kbd> / <kbd>M</kbd> or Trigger B</td></tr>
      <tr><th>Retry</th><td><kbd>R</kbd> Restart Stage</td></tr>
    </table>
  </div>
  <div class="card">
    <h2 style="margin-top:0">Game Modes (16 Stages Each)</h2>
    <p><span class="pill-easy">EASY</span> (Default)<br>
    Trapped enemies stay inside Steam Balls. Water (W) 2x Steam Breath lasts for the entire stage.</p>
    <p style="margin-bottom:0"><span class="pill-hard">HARD</span><br>
    Trapped enemies break free as faster <strong>Armored Cats</strong>! Water (W) 2x Breath lasts 15 seconds.<br>
    Clear all 16 stages to see <strong>CONGRATULATIONS!</strong></p>
  </div>
</div>

<h2>Cast &amp; Items</h2>
<div class="grid-2">
  <div class="card">
    <div class="cast-row">{svgs['dog']}<div><div class="cast-name">STEAM HOUND (Player)</div><div class="cast-desc">Fires Steam Breath to trap Cats or stun Sprite enemies. Touch a Steam Ball to kick it!</div></div></div>
    <div class="cast-row">{svgs['fuel']}<div><div class="cast-name">Fuel Drum (F) &mdash; 500 pts</div><div class="cast-desc">Collect every Fuel Drum in the arena to clear the stage immediately.</div></div></div>
    <div class="cast-row">{svgs['water']}<div><div class="cast-name">Water Bottle (W) &mdash; 500 pts</div><div class="cast-desc">Doubles Steam Breath range from 2 blocks to 4 blocks!</div></div></div>
    <div class="cast-row">{svgs['ball']}<div><div class="cast-name">Steam Ball</div><div class="cast-desc">Roll it across floors and off edges to crush enemies in huge score chains!</div></div></div>
  </div>
  <div class="card">
    <div class="cast-row">{svgs['cat']}<div><div class="cast-name">Clockwork Cat (Pink: Patrol)</div><div class="cast-desc">Patrols platforms steadily. 1 Steam Breath hit turns it into a Steam Ball.</div></div></div>
    <div class="cast-row">{svgs['charger']}<div><div class="cast-name">Charger Cat (Green: Rush)</div><div class="cast-desc">Turns and charges fast when you are on the same floor! 1 hit to trap.</div></div></div>
    <div class="cast-row">{svgs['armor']}<div><div class="cast-name">Armored Cat (Steel: Heavy Rush)</div><div class="cast-desc">Fast &amp; charges on the same floor! 2 hits in EASY; deflects Breath in HARD.</div></div></div>
    <div class="cast-row">{svgs['hopper']}<div><div class="cast-name">Hopper</div><div class="cast-desc">Leaps across platforms and drops down to chase you. Stun or ball-crush!</div></div></div>
    <div class="cast-row">{svgs['drone']}<div><div class="cast-name">Floating Drone</div><div class="cast-desc">Glides freely through mid-air and reverses toward you at matching height.</div></div></div>
    <div class="cast-row">{svgs['spider']}<div><div class="cast-name">Spider Drone</div><div class="cast-desc">Scuttles horizontally and ambushes vertically when you pass below.</div></div></div>
  </div>
</div>

<div class="grid-2" style="margin-top:16px">
  <div class="card">
    <h2 style="margin-top:0">Scoring &amp; 1UP Bonuses (Max 7 Lives)</h2>
    <table>
      <tr><th>Ball Chain Crush</th><td>1st: 500 (2x) &rarr; 2nd: 1,000 (4x) &rarr; 3rd: 2,000 (8x) &rarr; 4th+: 4,000 (16x)</td></tr>
      <tr><th>Score 1UP</th><td>Earn <strong>8,000+ pts</strong> in a single stage to gain +1 Life!</td></tr>
      <tr><th>PACIFIST 1UP!</th><td>Clear a stage without defeating or trapping any enemy to gain +1 Life!</td></tr>
    </table>
  </div>
  <div class="card">
    <h2 style="margin-top:0">Timer &amp; Hardware Specs</h2>
    <table>
      <tr><th>10s Left (HURRY!)</th><td>Enemies speed up (Tier 1) + Overheat BGM</td></tr>
      <tr><th>5s Left</th><td>Enemies reach maximum speed (Tier 2)</td></tr>
      <tr><th>0s Left</th><td>Time up &mdash; lose 1 life</td></tr>
      <tr><th>System</th><td>MSX1, 16KB+ RAM, 16KB VRAM (SCREEN 2), PSG, 32KB ROM</td></tr>
    </table>
  </div>
</div>

<footer>(C) 2025-2026 MSX-MAGAZINE.COM / TAK.H. &mdash; All Rights Reserved.</footer>
</div></body></html>"""

    ja_html = f"""<!DOCTYPE html>
<html lang="ja">
<head><meta charset="utf-8"><title>STEAM HOUND - MSX1 取扱説明書</title>
<style>{CSS}</style></head>
<body><div class="page">
<header>
  <div>
    <span class="title-badge">MSXdev2026 エントリー作品 &bull; MSX1 32KB ROM</span>
    <h1>STEAM HOUND</h1>
    <p>スチームブレスで敵をボールに閉じ込めて蹴り飛ばす、全16ステージのMSX1固定画面アクション！敵を一網打尽にするか、燃料ドラム缶（F）をすべて集めてクリアを目指そう。</p>
  </div>
  {title_img}
</header>

<div class="grid-2">
  <div class="card">
    <h2 style="margin-top:0">操作方法</h2>
    <table>
      <tr><th>タイトル画面</th><td><kbd>&larr;</kbd> / <kbd>&rarr;</kbd> 難易度選択 &bull; <kbd>SPACE</kbd> / トリガーA 開始</td></tr>
      <tr><th>移動</th><td><kbd>&larr;</kbd> <kbd>&rarr;</kbd> または ジョイスティック1</td></tr>
      <tr><th>ジャンプ</th><td><kbd>SPACE</kbd> / トリガーA（押し長さで高さ調整）</td></tr>
      <tr><th>スチームブレス</th><td><kbd>Z</kbd> / <kbd>M</kbd> / トリガーB</td></tr>
      <tr><th>リトライ</th><td><kbd>R</kbd> ステージやり直し</td></tr>
    </table>
  </div>
  <div class="card">
    <h2 style="margin-top:0">ゲームモード（各16ステージ）</h2>
    <p><span class="pill-easy">EASY</span>（初期選択）<br>
    ボールに閉じ込めた敵が復活しません。水ボトル（W）の2倍ブレスはステージ中ずっと持続します。</p>
    <p style="margin-bottom:0"><span class="pill-hard">HARD</span><br>
    ボールの敵が一定時間後に高速な<strong>アーマード</strong>へ進化して復活！水（W）の2倍ブレスは15秒制限付きです。<br>
    全16面クリアで <strong>CONGRATULATIONS!</strong></p>
  </div>
</div>

<h2>キャラクター＆アイテム</h2>
<div class="grid-2">
  <div class="card">
    <div class="cast-row">{svgs['dog']}<div><div class="cast-name">STEAM HOUND（自機）</div><div class="cast-desc">スチームブレスで敵をボール化・スタン！ボールに触れると蹴り飛ばせます。</div></div></div>
    <div class="cast-row">{svgs['fuel']}<div><div class="cast-name">燃料ドラム缶（F） &mdash; 500点</div><div class="cast-desc">ステージ内のすべてを回収すると即ステージクリアになります。</div></div></div>
    <div class="cast-row">{svgs['water']}<div><div class="cast-name">水ボトル（W） &mdash; 500点</div><div class="cast-desc">スチームブレスの射程が2倍（2マス &rarr; 4マス）にパワーアップ！</div></div></div>
    <div class="cast-row">{svgs['ball']}<div><div class="cast-name">スチームボール</div><div class="cast-desc">床を転がり端から落下して、敵を連鎖で巻き込み高得点を稼げます。</div></div></div>
  </div>
  <div class="card">
    <div class="cast-row">{svgs['cat']}<div><div class="cast-name">ネコ敵（ピンク：通常往復）</div><div class="cast-desc">足場を往復します。スチームブレス1発でボール化できます。</div></div></div>
    <div class="cast-row">{svgs['charger']}<div><div class="cast-name">突進ネコ（グリーン：同段突進）</div><div class="cast-desc">同じ段に来ると自機へ向かって高速突進！1発でボール化できます。</div></div></div>
    <div class="cast-row">{svgs['armor']}<div><div class="cast-name">アーマード（鋼鉄：高速突進）</div><div class="cast-desc">高速移動＋同段突進！EASYは2発でボール化、HARDではブレス無効。</div></div></div>
    <div class="cast-row">{svgs['hopper']}<div><div class="cast-name">ホッパー</div><div class="cast-desc">段差を跳ね回り、下段へも降りてきます。ブレスで停止させボールで一掃！</div></div></div>
    <div class="cast-row">{svgs['drone']}<div><div class="cast-name">浮遊ドローン</div><div class="cast-desc">中空を自在に飛び、自機と近い高さになると反転して迫ってきます。</div></div></div>
    <div class="cast-row">{svgs['spider']}<div><div class="cast-name">スパイダードローン</div><div class="cast-desc">上下に昇降し、真下を通過すると急降下で襲いかかります。</div></div></div>
  </div>
</div>

<div class="grid-2" style="margin-top:16px">
  <div class="card">
    <h2 style="margin-top:0">スコア＆1UPボーナス（残機上限7）</h2>
    <table>
      <tr><th>ボール連鎖撃破</th><td>1匹目 500(2x) &rarr; 2匹目 1,000(4x) &rarr; 3匹目 2,000(8x) &rarr; 4匹目~ 4,000(16x)</td></tr>
      <tr><th>ハイスコア1UP</th><td>1ステージ内で <strong>8,000点以上</strong> 稼いでクリアすると残機 +1！</td></tr>
      <tr><th>PACIFIST 1UP!</th><td>敵を1匹も倒さず・ボール化もせずにクリアすると残機 +1！</td></tr>
    </table>
  </div>
  <div class="card">
    <h2 style="margin-top:0">タイマー＆動作環境</h2>
    <table>
      <tr><th>残り10秒（HURRY!）</th><td>敵が1段階高速化 ＋ 緊急BGMへ変化</td></tr>
      <tr><th>残り 5秒</th><td>敵がさらに高速化（最高速）</td></tr>
      <tr><th>残り 0秒</th><td>タイムアップで1機ミス</td></tr>
      <tr><th>動作環境</th><td>MSX1 / RAM 16KB以上 / SCREEN 2 / PSG / 32KB ROM</td></tr>
    </table>
  </div>
</div>

<footer>(C) 2025-2026 MSX-MAGAZINE.COM / TAK.H. &mdash; All Rights Reserved.</footer>
</div></body></html>"""

    with open("docs/MANUAL_EN.html", "w", encoding="utf-8") as f:
        f.write(en_html)
    with open("docs/MANUAL_JA.html", "w", encoding="utf-8") as f:
        f.write(ja_html)

def build_pdf_manual(out_path="docs/STEAM_HOUND_Manual_EN.pdf"):
    W, H = 595.28, 841.89  # A4
    ops = []

    def rgb_fill(r, g, b):
        return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} rg"

    def rgb_stroke(r, g, b):
        return f"{r/255:.3f} {g/255:.3f} {b/255:.3f} RG"

    def box(x, y, w, h, fill, stroke=None, lw=1.0):
        ops.append(rgb_fill(*fill))
        if stroke:
            ops.append(f"{lw:.2f} w " + rgb_stroke(*stroke))
            ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
        else:
            ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")

    def txt(x, y, s, size=10, bold=False, color=(30, 41, 59)):
        font = "/F2" if bold else "/F1"
        esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        ops.append(f"BT {font} {size:.1f} Tf {rgb_fill(*color)} {x:.2f} {y:.2f} Td ({esc}) Tj ET")

    def draw_sprite_pdf(grid, x0, y0, px_size=2.2):
        # Dark MSX1 tile badge so white/cyan pixel art pops cleanly on white paper
        box(x0 - 3, y0 - 3, 16 * px_size + 6, 16 * px_size + 6, (16, 16, 24), (100, 116, 139), 1.0)
        for py in range(16):
            for px in range(16):
                c = grid[py][px]
                if c > 0:
                    r, g, b = PALETTE[c]
                    rx = x0 + px * px_size
                    ry = y0 + (15 - py) * px_size
                    ops.append(f"{rgb_fill(r,g,b)} {rx:.2f} {ry:.2f} {px_size:.2f} {px_size:.2f} re f")

    # Crisp White Paper Background
    box(0, 0, W, H, (255, 255, 255))
    # Header banner
    box(32, H - 96, W - 64, 64, (241, 245, 253), (59, 76, 202), 1.5)
    txt(48, H - 72, "STEAM HOUND", 28, True, (59, 76, 202))

    # Controls & Modes row
    box(32, H - 250, 258, 138, (248, 250, 252), (203, 213, 225), 1.0)
    txt(44, H - 134, "CONTROLS", 12, True, (30, 58, 138))
    ctrl_lines = [
        ("Title Screen:", "LEFT/RIGHT = EASY/HARD, SPACE = Start"),
        ("Move:", "LEFT / RIGHT (Keyboard or Joystick 1)"),
        ("Jump:", "SPACE / Trigger A (Variable height)"),
        ("Steam Breath:", "Z / M / Trigger B"),
        ("Kick Ball:", "Walk into a trapped Steam Ball"),
        ("Retry:", "R = Restart Stage"),
    ]
    cy = H - 154
    for k, v in ctrl_lines:
        txt(44, cy, k, 8.5, True, (29, 78, 216))
        txt(116, cy, v, 8.5, False, (51, 65, 85))
        cy -= 16

    box(305, H - 250, 258, 138, (248, 250, 252), (203, 213, 225), 1.0)
    txt(317, H - 134, "GAME MODES (16 STAGES EACH)", 12, True, (30, 58, 138))
    txt(317, H - 156, "EASY (Default):", 9.5, True, (180, 83, 9))
    txt(317, H - 171, "- Trapped enemies stay inside Steam Balls.", 8.5, False, (51, 65, 85))
    txt(317, H - 184, "- Water (W) 2x Breath lasts all stage.", 8.5, False, (51, 65, 85))
    txt(317, H - 204, "HARD:", 9.5, True, (220, 38, 38))
    txt(317, H - 219, "- Trapped enemies revive as fast Armored!", 8.5, False, (51, 65, 85))
    txt(317, H - 232, "- Water (W) 2x Breath lasts 15 seconds.", 8.5, False, (51, 65, 85))

    # Cast & Items Section
    box(32, H - 620, W - 64, 335, (248, 250, 252), (203, 213, 225), 1.0)
    txt(44, H - 305, "CAST, ITEMS & ENEMIES", 12, True, (30, 58, 138))

    left_cast = [
        ("dog", "STEAM HOUND (Player)", "Fires Steam Breath to trap Cats or stun Sprites.", "Touch a Steam Ball to kick & roll it across floors!"),
        ("fuel", "Fuel Drum (F) - 500 pts", "Collect all Fuel Drums in a stage to clear it!", "(Required to complete every stage)"),
        ("water", "Water Bottle (W) - 500 pts", "Doubles your Steam Breath range from", "2 blocks to 4 blocks for long-range traps!"),
        ("ball", "Steam Ball (Trapped Enemy)", "Roll into other enemies for massive chains:", "500 (2x) -> 1,000 (4x) -> 2,000 (8x) -> 4,000 (16x)!"),
    ]
    right_cast = [
        ("cat", "Pink Cat / Green Charger", "Pink patrols steadily. Green charges fast", "when you are on the same floor! (1 hit to trap)"),
        ("armor", "Armored Cat (Fast + Charge)", "Fast & charges on same floor! 2 hits in EASY;", "deflects Breath in HARD (revived Cats evolve!)."),
        ("hopper", "Hopper", "Leaps across platforms & drops to lower floors.", "Stun with Breath or crush with a Steam Ball!"),
        ("drone", "Floating Drone", "Flies freely in mid-air and reverses toward", "you when approaching at a similar height."),
        ("spider", "Spider Drone", "Scuttles horizontally and drops fast to ambush", "when you pass underneath."),
    ]

    for idx, (gkey, title, l1, l2) in enumerate(left_cast):
        by = H - 365 - idx * 64
        draw_sprite_pdf(GRIDS[gkey], 48, by, 2.2)
        txt(96, by + 24, title, 9.5, True, (15, 23, 42))
        txt(96, by + 11, l1, 8.2, False, (71, 85, 105))
        txt(96, by, l2, 8.2, False, (71, 85, 105))

    for idx, (gkey, title, l1, l2) in enumerate(right_cast):
        by = H - 358 - idx * 53
        draw_sprite_pdf(GRIDS[gkey], 312, by, 2.0)
        txt(356, by + 22, title, 9.0, True, (15, 23, 42))
        txt(356, by + 10, l1, 7.8, False, (71, 85, 105))
        txt(356, by, l2, 7.8, False, (71, 85, 105))

    # Scoring, 1UP & Timer
    box(32, H - 785, 258, 150, (248, 250, 252), (203, 213, 225), 1.0)
    txt(44, H - 655, "SCORING & 1UP BONUSES (MAX 7)", 11, True, (30, 58, 138))
    txt(44, H - 676, "Ball Chain Crush:", 9, True, (29, 78, 216))
    txt(44, H - 690, "1st: 500 -> 2nd: 1000 -> 3rd: 2000 -> 4th+: 4000", 8.2, False, (51, 65, 85))
    txt(44, H - 710, "Score 1UP:", 9, True, (29, 78, 216))
    txt(44, H - 724, "Earn 8,000+ pts in 1 stage for +1 Life!", 8.2, False, (51, 65, 85))
    txt(44, H - 744, "PACIFIST 1UP!:", 9, True, (22, 163, 74))
    txt(44, H - 758, "Clear a stage without defeating or trapping", 8.2, False, (51, 65, 85))
    txt(44, H - 770, "any enemy to earn +1 Life!", 8.2, False, (51, 65, 85))

    box(305, H - 785, 258, 150, (248, 250, 252), (203, 213, 225), 1.0)
    txt(317, H - 655, "STAGE TIMER & SPECS", 11, True, (30, 58, 138))
    txt(317, H - 676, "10s Left (HURRY!):", 9, True, (220, 38, 38))
    txt(317, H - 690, "Enemies speed up (Tier 1) + Overheat BGM.", 8.2, False, (51, 65, 85))
    txt(317, H - 710, "5s Left:", 9, True, (185, 28, 28))
    txt(317, H - 724, "Enemies reach maximum speed (Tier 2).", 8.2, False, (51, 65, 85))
    txt(317, H - 744, "0s Left: Time up (lose 1 life).", 8.5, True, (15, 23, 42))
    txt(317, H - 766, "Specs: MSX1, 16KB+ RAM, SCREEN 2, PSG, 32KB ROM", 8.0, False, (71, 85, 105))

    txt(165, 28, "(C) 2025-2026 MSX-MAGAZINE.COM / TAK.H. - All Rights Reserved.", 9, False, (100, 116, 139))

    stream_bytes = "\n".join(ops).encode("latin1")
    compressed = zlib.compress(stream_bytes)

    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
        f"6 0 obj\n<< /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("ascii") + compressed + b"\nendstream\nendobj\n",
    ]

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
    title_b64 = load_title_b64()
    write_html_manuals(title_b64)
    build_pdf_manual()
    print("[OK] Generated docs/MANUAL_EN.html, docs/MANUAL_JA.html, docs/STEAM_HOUND_Manual_EN.pdf")

if __name__ == "__main__":
    main()
