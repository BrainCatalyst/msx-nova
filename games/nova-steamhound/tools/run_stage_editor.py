#!/usr/bin/env python3
"""
run_stage_editor.py - Browser-based Stage Editor & Live Pipeline Simulator for STEAM HOUND (MSX1)
- Generates tools/stage_editor.html with real MSX1 SCREEN 2 tile/sprite patterns from src/data/graphics.c
- Parses and writes src/data/stage1.h and updates NUM_STAGES in src/game.h
- Runs a local HTTP server (default http://localhost:8081) with one-click Save & ROM Build (make)
"""

import os
import re
import sys
import json
import subprocess
import webbrowser
from http.server import SimpleHTTPRequestHandler
import socketserver

PORT = 8081
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(WORKSPACE_DIR, "tools")
STAGE_H_PATH = os.path.join(WORKSPACE_DIR, "src", "data", "stage1.h")
GAME_H_PATH = os.path.join(WORKSPACE_DIR, "src", "game.h")
GRAPHICS_C_PATH = os.path.join(WORKSPACE_DIR, "src", "data", "graphics.c")
GRAPHICS_DATA_H_PATH = os.path.join(WORKSPACE_DIR, "src", "data", "graphics_data.h")
HTML_PATH = os.path.join(TOOLS_DIR, "stage_editor.html")

# Map symbolic names to numeric values (matching src/game.h)
TILE_SYM_TO_VAL = {
    "MAP_EMPTY":             0x00,
    "MAP_PIPE_W_H":          0x01,
    "MAP_PIPE":              0x01,
    "MAP_WALL":              0x01,
    "MAP_SW_RED":            0x02,
    "MAP_SW_BLUE":           0x03,
    "MAP_SW_GRN":            0x04,
    "MAP_SW_YEL":            0x04,
    "MAP_PIPE_S_H":          0x05,
    "MAP_PIPE_G_H":          0x06,
    "MAP_PIPE_W_V":          0x07,
    "MAP_PIPE_S_V":          0x08,
    "MAP_PIPE_G_V":          0x09,
    "MAP_GIRDER":            0x0A,
    "MAP_NOZZLE_R":          0x10,
    "MAP_NOZZLE_L":          0x11,
    "MAP_JET_R_ON":          0x12,
    "MAP_JET_R_OFF":         0x13,
    "MAP_JET_L_ON":          0x14,
    "MAP_JET_L_OFF":         0x15,
    "MAP_VALVE_RED_CLOSED":  0x20,
    "MAP_VALVE_RED_OPEN":    0x21,
    "MAP_VALVE_BLUE_CLOSED": 0x22,
    "MAP_VALVE_BLUE_OPEN":   0x23,
    "MAP_VALVE_GRN_CLOSED":  0x24,
    "MAP_VALVE_GRN_OPEN":    0x25,
    "MAP_VALVE_YEL_CLOSED":  0x24,
    "MAP_VALVE_YEL_OPEN":    0x25,
    "MAP_SHUTTER_RED_CLOSED":  0x26,
    "MAP_SHUTTER_RED_OPEN":    0x27,
    "MAP_SHUTTER_BLUE_CLOSED": 0x28,
    "MAP_SHUTTER_BLUE_OPEN":   0x29,
    "MAP_SHUTTER_GRN_CLOSED":  0x2A,
    "MAP_SHUTTER_GRN_OPEN":    0x2B,
    "MAP_TANK_WATER":        0x30,
    "MAP_TANK_GAS":          0x31,
    "MAP_BOILER_OFF":        0x32,
    "MAP_BOILER_ON":         0x33,
    "MAP_ENGINE_OFF":        0x34,
    "MAP_ENGINE_ON":         0x35,
    "MAP_EXIT_CLOSED":       0x36,
    "MAP_EXIT_OPEN":         0x37,
}

VAL_TO_TILE_SYM = {
    0x00: "MAP_EMPTY",
    0x01: "MAP_PIPE_W_H",
    0x02: "MAP_SW_RED",
    0x03: "MAP_SW_BLUE",
    0x04: "MAP_SW_GRN",
    0x05: "MAP_PIPE_S_H",
    0x06: "MAP_PIPE_G_H",
    0x07: "MAP_PIPE_W_V",
    0x08: "MAP_PIPE_S_V",
    0x09: "MAP_PIPE_G_V",
    0x0A: "MAP_GIRDER",
    0x10: "MAP_NOZZLE_R",
    0x11: "MAP_NOZZLE_L",
    0x12: "MAP_JET_R_ON",
    0x13: "MAP_JET_R_OFF",
    0x14: "MAP_JET_L_ON",
    0x15: "MAP_JET_L_OFF",
    0x20: "MAP_VALVE_RED_CLOSED",
    0x21: "MAP_VALVE_RED_OPEN",
    0x22: "MAP_VALVE_BLUE_CLOSED",
    0x23: "MAP_VALVE_BLUE_OPEN",
    0x24: "MAP_VALVE_GRN_CLOSED",
    0x25: "MAP_VALVE_GRN_OPEN",
    0x26: "MAP_SHUTTER_RED_CLOSED",
    0x27: "MAP_SHUTTER_RED_OPEN",
    0x28: "MAP_SHUTTER_BLUE_CLOSED",
    0x29: "MAP_SHUTTER_BLUE_OPEN",
    0x2A: "MAP_SHUTTER_GRN_CLOSED",
    0x2B: "MAP_SHUTTER_GRN_OPEN",
    0x30: "MAP_TANK_WATER",
    0x31: "MAP_TANK_GAS",
    0x32: "MAP_BOILER_OFF",
    0x33: "MAP_BOILER_ON",
    0x34: "MAP_ENGINE_OFF",
    0x35: "MAP_ENGINE_ON",
    0x36: "MAP_EXIT_CLOSED",
    0x37: "MAP_EXIT_OPEN",
}

OBJ_SYM_TO_VAL = {
    "OBJ_PLAYER":      1,
    "OBJ_TARGET_ITEM": 2,
    "OBJ_WIRE_ITEM":   3,
    "OBJ_BLOCK":       4,
    "OBJ_ENEMY_FALL":  5,
    "OBJ_ENEMY_CRAWL": 6,
    "OBJ_ENEMY_HELI":  7,
    "OBJ_ENEMY_SPARK": 8,
}

VAL_TO_OBJ_SYM = {
    1: "OBJ_PLAYER",
    2: "OBJ_TARGET_ITEM",
    4: "OBJ_BLOCK",
    5: "OBJ_ENEMY_FALL",
    6: "OBJ_ENEMY_CRAWL",
    7: "OBJ_ENEMY_HELI",
    8: "OBJ_ENEMY_SPARK",
}


def extract_c_byte_array(c_text: str, array_name: str) -> list:
    pattern = rf"{array_name}\s*\[[^\]]*\]\s*=\s*\{{(.*?)\}};"
    m = re.search(pattern, c_text, re.S)
    if not m:
        return []
    body = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
    body = re.sub(r"//.*", "", body)
    tokens = [t.strip() for t in body.split(",") if t.strip()]
    out = []
    for tok in tokens:
        if tok in TILE_SYM_TO_VAL:
            out.append(TILE_SYM_TO_VAL[tok])
        elif tok in OBJ_SYM_TO_VAL:
            out.append(OBJ_SYM_TO_VAL[tok])
        else:
            try:
                out.append(int(tok, 0))
            except ValueError:
                pass
    return out


def load_graphics_from_c() -> dict:
    with open(GRAPHICS_DATA_H_PATH, "r", encoding="utf-8") as f:
        h_text = f.read()
    with open(GRAPHICS_C_PATH, "r", encoding="utf-8") as f:
        c_text = f.read()
    patterns = extract_c_byte_array(h_text, "g_pat_table")
    colors = extract_c_byte_array(h_text, "g_col_table")
    sprites = extract_c_byte_array(c_text, "sprite_patterns")
    return {
        "patterns": patterns[:2048],
        "colors": colors[:2048],
        "sprites": sprites,
    }


def parse_stages_from_h() -> list:
    with open(STAGE_H_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    bg_matches = re.findall(r"stage(\d+)_bg\s*\[[^\]]*\]\s*=\s*\{(.*?)\};", text, re.S)
    stages = []
    for st_num_str, _ in sorted(bg_matches, key=lambda x: int(x[0])):
        idx = int(st_num_str)
        bg = extract_c_byte_array(text, f"stage{idx}_bg")
        sp_raw = extract_c_byte_array(text, f"stage{idx}_spawn")
        spawns = []
        i = 0
        while i + 3 < len(sp_raw) and sp_raw[i] != 0xFF:
            t, x, y, p = sp_raw[i], sp_raw[i + 1], sp_raw[i + 2], sp_raw[i + 3]
            if t != 3:  # Skip legacy OBJ_WIRE_ITEM
                spawns.append({"type": t, "x": x, "y": y, "param": p})
            i += 4
        if len(bg) == 192:
            stages.append({
                "name": f"STAGE {idx}",
                "bg": bg,
                "spawns": spawns,
            })
    return stages


def format_stage_h(stages: list) -> str:
    lines = [
        "/**",
        " * stage1.h - STEAM HOUND 5-Tier Steampunk Pipeline Stages",
        " * Generated by tools/run_stage_editor.py",
        " * Target: MSX1 SCREEN 2 (256x192, 16x12 blocks)",
        " */",
        "",
        "#ifndef STAGE1_H",
        "#define STAGE1_H",
        "",
        '#include "game.h"',
        "",
    ]

    for idx, st in enumerate(stages, start=1):
        bg = st["bg"]
        spawns = st["spawns"]
        lines.append(f"/* =========================================================================")
        lines.append(f" * STAGE {idx}: {st.get('name', f'STAGE {idx}')}")
        lines.append(f" * ========================================================================= */")
        lines.append(f"static const uint8_t stage{idx}_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {{")
        for y in range(12):
            row_syms = [VAL_TO_TILE_SYM.get(bg[y * 16 + x], f"0x{bg[y * 16 + x]:02X}") for x in range(16)]
            lines.append(f"    /* Y={y:2d} */ " + ", ".join(row_syms) + ",")
        lines.append("};")
        lines.append("")
        lines.append(f"static const uint8_t stage{idx}_spawn[] = {{")
        for sp in spawns:
            tsym = VAL_TO_OBJ_SYM.get(sp["type"], str(sp["type"]))
            lines.append(f"    {tsym:<16}, {int(sp['x']):2d}, {int(sp['y']):2d}, {int(sp.get('param', 0)):2d},")
        lines.append("    0xFF")
        lines.append("};")
        lines.append("")

    lines.append("static const StageData g_stages[NUM_STAGES] = {")
    for idx in range(1, len(stages) + 1):
        lines.append(f"    {{ stage{idx}_bg, stage{idx}_spawn }},")
    lines.append("};")
    lines.append("")
    lines.append("#endif /* STAGE1_H */")
    lines.append("")
    return "\n".join(lines)


def update_num_stages_in_game_h(num_stages: int):
    with open(GAME_H_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    new_content = re.sub(
        r"(#define\s+NUM_STAGES\s+)\d+",
        rf"\g<1>{num_stages}",
        content
    )
    if new_content != content:
        with open(GAME_H_PATH, "w", encoding="utf-8") as f:
            f.write(new_content)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>STEAM HOUND - MSX1 ステージエディタ & パズル検証シミュレータ</title>
<style>
  :root {
    --bg: #12141a;
    --panel: #1b1f2a;
    --panel-border: #2e3446;
    --accent: #3b82f6;
    --accent-hover: #2563eb;
    --success: #10b981;
    --warn: #f59e0b;
    --danger: #ef4444;
    --text: #e5e7eb;
    --muted: #9ca3af;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 14px 18px;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
    user-select: none;
  }
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--panel);
    border: 1px solid var(--panel-border);
    padding: 10px 16px;
    border-radius: 8px;
    margin-bottom: 12px;
  }
  .title-wrap h1 {
    margin: 0;
    font-size: 17px;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .title-wrap p {
    margin: 3px 0 0 0;
    color: var(--muted);
    font-size: 12px;
  }
  .top-actions {
    display: flex;
    gap: 8px;
    align-items: center;
  }
  button {
    background: #262b3a;
    color: var(--text);
    border: 1px solid #3d455c;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: 0.15s;
  }
  button:hover { background: #32394d; }
  button.primary {
    background: var(--accent);
    border-color: var(--accent-hover);
    color: #fff;
  }
  button.primary:hover { background: var(--accent-hover); }
  button.success {
    background: var(--success);
    border-color: #059669;
    color: #052e16;
  }
  button.success:hover { filter: brightness(1.08); }
  button.danger {
    background: #3f1d24;
    border-color: #7f1d1d;
    color: #fca5a5;
  }
  button.active-mode {
    background: #f59e0b;
    border-color: #d97706;
    color: #111;
  }

  .main-grid {
    display: grid;
    grid-template-columns: 300px 1fr 340px;
    gap: 12px;
    align-items: start;
  }
  .card {
    background: var(--panel);
    border: 1px solid var(--panel-border);
    border-radius: 8px;
    padding: 12px;
    margin-bottom: 12px;
  }
  .card h2 {
    margin: 0 0 10px 0;
    font-size: 13px;
    color: #fff;
    border-bottom: 1px solid var(--panel-border);
    padding-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  /* Stage Tabs */
  .stage-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 10px;
  }
  .stage-tab {
    padding: 6px 12px;
    border-radius: 6px;
    background: #232836;
    border: 1px solid #363d52;
    cursor: pointer;
    font-weight: 700;
  }
  .stage-tab.active {
    background: var(--accent);
    border-color: #60a5fa;
    color: #fff;
  }

  /* Palette */
  .palette-section {
    margin-bottom: 10px;
  }
  .palette-section-title {
    font-size: 11px;
    color: var(--muted);
    margin-bottom: 5px;
    font-weight: 600;
  }
  .palette-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 5px;
  }
  .pal-item {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 5px 7px;
    background: #222736;
    border: 1px solid #333a4f;
    border-radius: 5px;
    cursor: pointer;
    font-size: 11.5px;
  }
  .pal-item:hover { border-color: #60a5fa; }
  .pal-item.selected {
    background: #1e3a5f;
    border: 2px solid #60a5fa;
    padding: 4px 6px;
  }
  .pal-swatch {
    width: 24px;
    height: 24px;
    border-radius: 3px;
    background: #000;
    border: 1px solid #444;
    flex-shrink: 0;
    image-rendering: pixelated;
  }

  /* Center Canvas Area */
  .canvas-card {
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .mode-bar {
    display: flex;
    gap: 8px;
    margin-bottom: 10px;
    width: 100%;
    justify-content: space-between;
    align-items: center;
  }
  .canvas-wrap {
    position: relative;
    border: 3px solid #374151;
    border-radius: 6px;
    background: #000;
    box-shadow: 0 12px 32px rgba(0,0,0,0.65);
  }
  #msx-canvas {
    display: block;
    width: 512px;
    height: 384px;
    image-rendering: pixelated;
    cursor: crosshair;
  }
  .coord-bar {
    margin-top: 8px;
    width: 100%;
    display: flex;
    justify-content: space-between;
    color: var(--muted);
    font-family: monospace;
    font-size: 12px;
  }

  /* Pipeline Status Indicators */
  .pipeline-bar {
    display: flex;
    gap: 8px;
    margin-top: 10px;
    flex-wrap: wrap;
    justify-content: center;
  }
  .pipe-badge {
    padding: 5px 10px;
    border-radius: 5px;
    font-family: monospace;
    font-weight: 700;
    font-size: 12px;
    background: #262b38;
    border: 1px solid #3b4254;
  }
  .pipe-badge.ok {
    background: #064e3b;
    border-color: #10b981;
    color: #6ee7b7;
  }
  .pipe-badge.off {
    background: #3f1d24;
    border-color: #ef4444;
    color: #fca5a5;
  }

  /* Validator Checklist */
  .check-list {
    list-style: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .check-item {
    padding: 7px 9px;
    border-radius: 5px;
    font-size: 12px;
    line-height: 1.4;
    background: #222736;
    border-left: 4px solid #555;
  }
  .check-item.pass {
    border-left-color: var(--success);
    background: rgba(16, 185, 129, 0.1);
  }
  .check-item.warn {
    border-left-color: var(--warn);
    background: rgba(245, 158, 11, 0.12);
  }
  .check-item.fail {
    border-left-color: var(--danger);
    background: rgba(239, 68, 68, 0.15);
  }

  textarea.code-out {
    width: 100%;
    height: 130px;
    background: #0d1017;
    color: #93c5fd;
    border: 1px solid #2e3446;
    border-radius: 5px;
    padding: 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    resize: vertical;
  }
  .toast {
    position: fixed;
    bottom: 18px;
    right: 18px;
    padding: 12px 18px;
    border-radius: 8px;
    background: #065f46;
    color: #ecfdf5;
    border: 1px solid #10b981;
    font-weight: 600;
    box-shadow: 0 8px 24px rgba(0,0,0,0.5);
    display: none;
    z-index: 999;
    white-space: pre-line;
  }
</style>
</head>
<body>

<header>
  <div class="title-wrap">
    <h1>🐕 STEAM HOUND ステージエディタ ＆ パズル成立シミュレータ (MSX1 SCREEN 2)</h1>
    <p>16×12 ブロック編集 ／ 蒸気・ガス・水パイプライン自動判定 ／ パズル解の自動検証 ／ ワンクリックROMビルド</p>
  </div>
  <div class="top-actions">
    <label style="font-size:12px;color:#cbd5e1;display:flex;align-items:center;gap:4px;">
      🔧 配管色(単色):
      <select id="sel-pipe-col" onchange="applyThemeColors()" style="background:#1e2433;color:#fff;border:1px solid #3b82f6;border-radius:4px;padding:4px 6px;font-size:12px;">
        <option value="14" selected>14: グレー (鉄管)</option>
        <option value="10">10: ダークイエロー (真鍮管)</option>
        <option value="6">6: ダークレッド (銅管)</option>
        <option value="4">4: ダークブルー (紺管)</option>
        <option value="12">12: ダークグリーン (深緑管)</option>
      </select>
    </label>
    <label style="font-size:12px;color:#cbd5e1;display:flex;align-items:center;gap:4px;">
      🐕 自機色:
      <select id="sel-dog-col" onchange="applyThemeColors()" style="background:#1e2433;color:#fff;border:1px solid #f59e0b;border-radius:4px;padding:4px 6px;font-size:12px;">
        <option value="15" selected>15: 白ボディ＋赤アクセント (2枚重ね)</option>
        <option value="11">11: ライトイエロー＋赤アクセント</option>
        <option value="7">7: シアン＋赤アクセント</option>
      </select>
    </label>
    <button onclick="exportHeaderText()">📋 Cヘッダ出力</button>
    <button class="success" onclick="saveAndBuildRom()">💾 ROMに反映＆ビルド (make)</button>
  </div>
</header>

<div class="main-grid">
  <!-- LEFT COLUMN: Palette -->
  <div>
    <div class="card">
      <h2>
        <span>🎨 タイル＆オブジェクト パレット</span>
        <span id="current-tool-label" style="color:#60a5fa;font-size:11px;"></span>
      </h2>
      <div id="palette-container"></div>
    </div>
  </div>

  <!-- CENTER COLUMN: Stage Tabs + MSX1 Screen Canvas + Simulator Controls -->
  <div class="card canvas-card">
    <div class="mode-bar">
      <div class="stage-tabs" id="stage-tabs"></div>
      <div style="display:flex;gap:5px;">
        <button onclick="addNewStage()">＋ 面追加</button>
        <button onclick="duplicateStage()">複製</button>
        <button class="danger" onclick="deleteStage()">削除</button>
      </div>
    </div>

    <div class="mode-bar" style="background:#141821;padding:8px 10px;border-radius:6px;border:1px solid #283044;">
      <div style="display:flex;gap:6px;align-items:center;">
        <button id="btn-mode-edit" class="active-mode" onclick="setMode('edit')">✏️ マップ編集モード</button>
        <button id="btn-mode-sim" onclick="setMode('sim')">🎮 実機テスト＆スイッチ連動モード</button>
      </div>
      <div id="sim-controls" style="display:none;gap:5px;">
        <button style="border-color:#ef4444;color:#fca5a5;" onclick="simToggleColor(1)">🔴 赤SW切替</button>
        <button style="border-color:#3b82f6;color:#93c5fd;" onclick="simToggleColor(2)">🔵 青SW切替</button>
        <button style="border-color:#10b981;color:#6ee7b7;" onclick="simToggleColor(3)">🟢 緑SW切替</button>
        <button style="border-color:#f97316;color:#fdba74;" onclick="simTriggerHurryUp()">🔥 タイムアップ(永パ敵出現!)</button>
        <button onclick="resetSimState()">🔄 初期状態へ戻す</button>
      </div>
    </div>

    <div class="canvas-wrap">
      <canvas id="msx-canvas" width="256" height="192"></canvas>
    </div>

    <div class="coord-bar">
      <span id="hover-info">Block: (0, 0) | Tile: MAP_EMPTY</span>
      <span>左クリック/ドラッグ: 配置 | 右クリック: 消しゴム (MAP_EMPTY / オブジェクト削除)</span>
    </div>

    <div class="pipeline-bar">
      <div id="badge-water" class="pipe-badge ok">💧 WATER: OK</div>
      <div id="badge-gas" class="pipe-badge off">🔥 GAS: OFF</div>
      <div id="badge-boiler" class="pipe-badge off">🏭 BOILER: COLD</div>
      <div id="badge-steam" class="pipe-badge off">💨 STEAM: OFF</div>
      <div id="badge-engine" class="pipe-badge off">⚙️ ENGINE: STOP</div>
      <div id="badge-door" class="pipe-badge off">🚪 EXIT DOOR: CLOSED</div>
    </div>
    <div id="play-hint" style="display:none;margin-top:8px;color:#fcd34d;font-size:12px;text-align:center;">
      💡 <b>テストプレイ中</b>: 矢印キー [←][→] 移動 ／ [SPACE] ジャンプ(1段登り) ／ [↓]または[M] 足元のバルブ手動開閉 ／ 画面上のスイッチやバルブを直接クリックしても切り替え可能！
    </div>
  </div>

  <!-- RIGHT COLUMN: Stage Validator & Puzzle Strategy Guide -->
  <div>
    <div class="card">
      <h2>
        <span>🔍 ステージ成立 ＆ パズル解チェッカー</span>
        <button style="padding:3px 8px;font-size:11px;" onclick="runStageDiagnostics()">再検査</button>
      </h2>
      <ul class="check-list" id="validator-list"></ul>
    </div>

    <div class="card">
      <h2><span>📐 5段デッキ高さガイド (ジャンプ1段=2マス)</span></h2>
      <div style="font-size:11.5px;color:var(--muted);line-height:1.55;">
        STEAM HOUNDのジャンプ力は<b>ちょうど1段（2ブロック＝32px）</b>です。下の段から上の水平パイプを下から突き抜けて登れます。<br>
        ・<b>Y=3 (Tier 5)</b>: 上段 機械室デッキ (ボイラー・蒸気機関)<br>
        ・<b>Y=5 (Tier 4)</b>: 中上段デッキ<br>
        ・<b>Y=7 (Tier 3)</b>: 中段 ガス本管デッキ<br>
        ・<b>Y=9 (Tier 2)</b>: 下段デッキ<br>
        ・<b>Y=11 (Tier 1)</b>: 最下段 地面 (X=0..15)<br>
        <hr style="border:0;border-top:1px solid #2e3446;margin:6px 0;">
        💡 <b>パズル作成のコツ</b>:<br>
        ・<b>同色バルブ2個（逆位相）</b>: 片方を「開（ノズル噴射）」、片方を「閉（本管）」で置くと、そのままではリークするため<b>「移動ブロックでノズルを塞ぐ」</b>か<b>「片方を手動開閉（↓キー）して位相を揃える」</b>パズルになります！
      </div>
    </div>

    <div class="card">
      <h2><span>📄 src/data/stage1.h コード出力</span></h2>
      <textarea id="code-output" class="code-out" readonly></textarea>
    </div>
  </div>
</div>

<div id="toast" class="toast"></div>

<script>
const GRAPHICS_DATA = __GRAPHICS_JSON__;
let STAGES = __STAGES_JSON__;

// MSX1 TMS9918A 16-color palette
const MSX_PALETTE = [
  [0, 0, 0],       // 0 Transparent/Black
  [0, 0, 0],       // 1 Black
  [33, 200, 66],   // 2 Medium Green
  [94, 220, 120],  // 3 Light Green
  [84, 85, 237],   // 4 Dark Blue
  [125, 118, 252], // 5 Light Blue
  [212, 82, 77],   // 6 Dark Red
  [66, 235, 245],  // 7 Cyan
  [252, 85, 84],   // 8 Medium Red
  [255, 121, 120], // 9 Light Red
  [212, 193, 84],  // 10 Dark Yellow
  [230, 206, 128], // 11 Light Yellow
  [33, 176, 59],   // 12 Dark Green
  [201, 91, 186],  // 13 Magenta
  [204, 204, 204], // 14 Gray
  [255, 255, 255]  // 15 White
];

// Tile ID constants matching src/game.h
const MAP_EMPTY             = 0x00;
const MAP_PIPE_W_H          = 0x01;
const MAP_SW_RED            = 0x02;
const MAP_SW_BLUE           = 0x03;
const MAP_SW_GRN            = 0x04;
const MAP_PIPE_S_H          = 0x05;
const MAP_PIPE_G_H          = 0x06;
const MAP_PIPE_W_V          = 0x07;
const MAP_PIPE_S_V          = 0x08;
const MAP_PIPE_G_V          = 0x09;
const MAP_GIRDER            = 0x0A;
const MAP_NOZZLE_R          = 0x10;
const MAP_NOZZLE_L          = 0x11;
const MAP_JET_R_ON          = 0x12;
const MAP_JET_R_OFF         = 0x13;
const MAP_JET_L_ON          = 0x14;
const MAP_JET_L_OFF         = 0x15;
const MAP_VALVE_RED_CLOSED  = 0x20;
const MAP_VALVE_RED_OPEN    = 0x21;
const MAP_VALVE_BLUE_CLOSED = 0x22;
const MAP_VALVE_BLUE_OPEN   = 0x23;
const MAP_VALVE_GRN_CLOSED  = 0x24;
const MAP_VALVE_GRN_OPEN    = 0x25;
const MAP_SHUTTER_RED_CLOSED  = 0x26;
const MAP_SHUTTER_RED_OPEN    = 0x27;
const MAP_SHUTTER_BLUE_CLOSED = 0x28;
const MAP_SHUTTER_BLUE_OPEN   = 0x29;
const MAP_SHUTTER_GRN_CLOSED  = 0x2A;
const MAP_SHUTTER_GRN_OPEN    = 0x2B;
const MAP_TANK_WATER        = 0x30;
const MAP_TANK_GAS          = 0x31;
const MAP_BOILER_OFF        = 0x32;
const MAP_BOILER_ON         = 0x33;
const MAP_ENGINE_OFF        = 0x34;
const MAP_ENGINE_ON         = 0x35;
const MAP_EXIT_CLOSED       = 0x36;
const MAP_EXIT_OPEN         = 0x37;

const OBJ_PLAYER      = 1;
const OBJ_TARGET_ITEM = 2;
const OBJ_BLOCK       = 4;
const OBJ_ENEMY_FALL  = 5;
const OBJ_ENEMY_CRAWL = 6;
const OBJ_ENEMY_HELI  = 7;
const OBJ_ENEMY_SPARK = 8;

// PCG 8x8 tile indices matching src/data/graphics.h
const TILE_EMPTY            = 0x00;
const TILE_BLOCK            = 0x08;
const TILE_SW_RED_OFF       = 0x0C;
const TILE_SW_RED_ON        = 0x10;
const TILE_SW_BLUE_OFF      = 0x1C;
const TILE_SW_BLUE_ON       = 0x20;
const TILE_TARGET_ITEM      = 0x2C;
const TILE_GIRDER           = 0x30;
const TILE_LIFE_ICON        = 0x3E;
const TILE_FONT_BASE        = 0x40;
const TILE_NOZZLE_R         = 0x74;
const TILE_JET_R_ON         = 0x78;
const TILE_NOZZLE_L         = 0x7C;
const TILE_VALVE_RED_CLOSE  = 0x80;
const TILE_VALVE_RED_OPEN   = 0x84;
const TILE_VALVE_BLUE_CLOSE = 0x88;
const TILE_VALVE_BLUE_OPEN  = 0x8C;
const TILE_VALVE_GRN_CLOSE  = 0x90;
const TILE_VALVE_GRN_OPEN   = 0x94;
const TILE_SW_GRN_OFF       = 0x98;
const TILE_SW_GRN_ON        = 0x9C;
const TILE_TANK_WATER       = 0xA0;
const TILE_TANK_GAS         = 0xA4;
const TILE_BOILER_OFF       = 0xA8;
const TILE_BOILER_ON        = 0xAC;
const TILE_ENGINE_OFF       = 0xB0;
const TILE_ENGINE_ON        = 0xB4;
const TILE_EXIT_CLOSE       = 0xB8;
const TILE_EXIT_OPEN        = 0xBC;
const TILE_JET_L_ON         = 0xC0;
const TILE_PIPE8_W_BASE     = 0xC4;
const TILE_PIPE8_S_BASE     = 0xCC;
const TILE_PIPE8_G_BASE     = 0xC4;
const TILE_SHUTTER_RED_CLOSE  = 0x14;
const TILE_SHUTTER_RED_OPEN   = 0x18;
const TILE_SHUTTER_BLUE_CLOSE = 0x24;
const TILE_SHUTTER_BLUE_OPEN  = 0x28;
const TILE_SHUTTER_GRN_CLOSE  = 0x70;
const TILE_SHUTTER_GRN_OPEN   = 0xD4;
const TILE_BOILER_TOP_L     = 0xDC;
const TILE_BOILER_TOP_R     = 0xE0;
const TILE_BOILER_BOT_R_OFF = 0xE4;
const TILE_BOILER_BOT_R_ON  = 0xE8;
const TILE_ENGINE_TOP_L     = 0xB0;
const TILE_ENGINE_BOT_L     = 0xB4;
const TILE_ENGINE_TOP_R_OFF = 0xEC;
const TILE_ENGINE_BOT_R_OFF = 0xF0;
const TILE_ENGINE_TOP_R_ON  = 0xF4;
const TILE_ENGINE_BOT_R_ON  = 0xF8;
const TILE_VALVE_HANDLE_CL  = 0xFC;
const TILE_VALVE_HANDLE_OP  = 0xFD;
const TILE_CHIMNEY_PIPE     = 0xFE;
const TILE_SMOKE_1A         = 0x6D;
const TILE_SMOKE_1B         = 0x6E;
const TILE_SMOKE_2A         = 0x6F;
const TILE_SMOKE_2B         = 0xFF;
const TILE_GOVERNOR_ON_L1   = 0x34;
const TILE_GOVERNOR_ON_R1   = 0x35;
const TILE_GOVERNOR_ON_L2   = 0x36;
const TILE_GOVERNOR_ON_R2   = 0x37;

const PIPE8_H  = 0;
const PIPE8_V  = 1;
const PIPE8_TL = 2;
const PIPE8_TR = 3;
const PIPE8_BL = 4;
const PIPE8_BR = 5;
const PIPE8_TD = 6;
const PIPE8_TU = 7;

const PALETTE_GROUPS = [
  {
    title: "1. 手前の実体足場 (乗れる) ＆ 背景配管 (前を通れる)",
    items: [
      { kind: "tile", id: MAP_GIRDER,   label: "🏗️ 鉄骨の足場(乗れる)", previewTile: TILE_GIRDER },
      { kind: "tile", id: MAP_EMPTY,    label: "空白 (消しゴム)",       previewTile: TILE_EMPTY },
      { kind: "tile", id: MAP_PIPE_G_H, label: "背景ガスパイプ(横)",    previewTile: TILE_PIPE8_G_BASE },
      { kind: "tile", id: MAP_PIPE_G_V, label: "背景ガスパイプ(縦)",    previewTile: TILE_PIPE8_G_BASE + 1 },
      { kind: "tile", id: MAP_PIPE_S_H, label: "背景蒸気パイプ(横)",    previewTile: TILE_PIPE8_S_BASE },
      { kind: "tile", id: MAP_PIPE_S_V, label: "背景蒸気パイプ(縦)",    previewTile: TILE_PIPE8_S_BASE + 1 },
      { kind: "tile", id: MAP_TANK_GAS, label: "ガスタンク [G]",        previewBlock: TILE_TANK_GAS },
      { kind: "tile", id: MAP_EXIT_CLOSED, label: "🚪 出口ドア",        previewBlock: TILE_EXIT_CLOSE },
    ]
  },
  {
    title: "2. 遠隔スイッチ (床埋め込み・全同色バルブ反転)",
    items: [
      { kind: "tile", id: MAP_SW_RED,  label: "🔴 赤スイッチ", previewBlock: TILE_SW_RED_OFF },
      { kind: "tile", id: MAP_SW_BLUE, label: "🔵 青スイッチ", previewBlock: TILE_SW_BLUE_OFF },
      { kind: "tile", id: MAP_SW_GRN,  label: "🟢 緑スイッチ", previewBlock: TILE_SW_GRN_OFF },
    ]
  },
  {
    title: "3. インラインバルブ & 噴射ノズル",
    items: [
      { kind: "tile", id: MAP_VALVE_RED_CLOSED,  label: "赤バルブ (閉)", previewTile: TILE_VALVE_RED_CLOSE },
      { kind: "tile", id: MAP_VALVE_RED_OPEN,    label: "赤バルブ (開)", previewTile: TILE_VALVE_RED_OPEN },
      { kind: "tile", id: MAP_VALVE_BLUE_CLOSED, label: "青バルブ (閉)", previewTile: TILE_VALVE_BLUE_CLOSE },
      { kind: "tile", id: MAP_VALVE_BLUE_OPEN,   label: "青バルブ (開)", previewTile: TILE_VALVE_BLUE_OPEN },
      { kind: "tile", id: MAP_VALVE_GRN_CLOSED,  label: "緑バルブ (閉)", previewTile: TILE_VALVE_GRN_CLOSE },
      { kind: "tile", id: MAP_VALVE_GRN_OPEN,    label: "緑バルブ (開)", previewTile: TILE_VALVE_GRN_OPEN },
      { kind: "tile", id: MAP_NOZZLE_R,          label: "右向きノズル =]", previewBlock: TILE_NOZZLE_R },
      { kind: "tile", id: MAP_NOZZLE_L,          label: "左向きノズル [=", previewBlock: TILE_NOZZLE_L },
      { kind: "tile", id: MAP_SHUTTER_RED_CLOSED,  label: "🚧 赤シャッター(閉)", previewBlock: TILE_SHUTTER_RED_CLOSE },
      { kind: "tile", id: MAP_SHUTTER_RED_OPEN,    label: "🚧 赤シャッター(開)", previewBlock: TILE_SHUTTER_RED_OPEN },
      { kind: "tile", id: MAP_SHUTTER_BLUE_CLOSED, label: "🚧 青シャッター(閉)", previewBlock: TILE_SHUTTER_BLUE_CLOSE },
      { kind: "tile", id: MAP_SHUTTER_BLUE_OPEN,   label: "🚧 青シャッター(開)", previewBlock: TILE_SHUTTER_BLUE_OPEN },
      { kind: "tile", id: MAP_SHUTTER_GRN_CLOSED,  label: "🚧 緑シャッター(閉)", previewBlock: TILE_SHUTTER_GRN_CLOSE },
      { kind: "tile", id: MAP_SHUTTER_GRN_OPEN,    label: "🚧 緑シャッター(開)", previewBlock: TILE_SHUTTER_GRN_OPEN },
    ]
  },
  {
    title: "4. 動的オブジェクト (自機・移動ブロック・敵4種)",
    items: [
      { kind: "obj", id: OBJ_PLAYER,      label: "🐕 自機 STEAM HOUND", spriteIdx: 0, accentIdx: 37, color: 15, accentColor: 8 },
      { kind: "obj", id: OBJ_BLOCK,       label: "🧱 移動ブロック",   previewBlock: TILE_BLOCK },
      { kind: "obj", id: OBJ_ENEMY_HELI,  label: "🚁 浮遊ヘリ (水7)",  spriteIdx: 39, color: 7 },
      { kind: "obj", id: OBJ_ENEMY_FALL,  label: "👾 機械ネズミ (緑3)", spriteIdx: 32, color: 3 },
      { kind: "obj", id: OBJ_ENEMY_CRAWL, label: "🕷️ 壁這い蜘蛛 (紫13)", spriteIdx: 36, color: 13 },
      { kind: "obj", id: OBJ_ENEMY_SPARK, label: "🔥 永パ防止火球(赤9)", spriteIdx: 41, color: 9 },
      { kind: "obj", id: 0,               label: "❌ オブジェクト削除", previewTile: TILE_EMPTY },
    ]
  }
];

let dogSpriteColor = 15;

function applyThemeColors() {
  const cPipe = parseInt(document.getElementById("sel-pipe-col").value, 10) || 14;
  dogSpriteColor = parseInt(document.getElementById("sel-dog-col").value, 10) || 15;
  const colByte = (cPipe << 4) | 1;
  for (const base of [TILE_PIPE8_W_BASE, TILE_PIPE8_S_BASE, TILE_PIPE8_G_BASE]) {
    for (let idx = 0; idx < 8; idx++) {
      const cid = base + idx;
      for (let r = 0; r < 8; r++) GRAPHICS_DATA.colors[cid * 8 + r] = colByte;
    }
  }
  for (let r = 0; r < 8; r++) {
    GRAPHICS_DATA.colors[TILE_NOZZLE_R * 8 + r] = colByte;
    GRAPHICS_DATA.colors[(TILE_NOZZLE_L + 1) * 8 + r] = colByte;
    for (const vBase of [TILE_VALVE_RED_CLOSE, TILE_VALVE_RED_OPEN, TILE_VALVE_BLUE_CLOSE, TILE_VALVE_BLUE_OPEN, TILE_VALVE_GRN_CLOSE, TILE_VALVE_GRN_OPEN]) {
      GRAPHICS_DATA.colors[(vBase + 1) * 8 + r] = colByte;
    }
  }
  PALETTE_GROUPS[3].items[0].color = dogSpriteColor;
  buildPaletteUI();
}

let currentStageIdx = 0;
let currentMode = "edit"; // "edit" or "sim"
let selectedTool = PALETTE_GROUPS[0].items[0];
let isMouseDown = false;
let animTick = 0;

// Simulation runtime state
let simGrid = [];
let simSpawns = [];
let simState = {
  water_ok: true,
  gas_ok: false,
  boiler_on: false,
  steam_ok: false,
  engine_on: false,
  door_open: false,
  sw_red: false,
  sw_blue: false,
  sw_grn: false,
  player: { px: 32, py: 160, vx: 0, vy: 0, dir: 1, grounded: true, last_sw_x: 0xFF, last_sw_y: 0xFF }
};
let keysDown = {};

const canvas = document.getElementById("msx-canvas");
const ctx = canvas.getContext("2d");
const imgData = ctx.createImageData(256, 192);
const vramNameTable = new Uint8Array(32 * 24);

function drawCharToBuffer(cx, cy, charCode, buffer, strideW) {
  const patBase = charCode * 8;
  for (let row = 0; row < 8; row++) {
    const p = GRAPHICS_DATA.patterns[patBase + row] || 0;
    const c = GRAPHICS_DATA.colors[patBase + row] || 0xF1;
    const fg = MSX_PALETTE[(c >> 4) & 0x0F];
    const bg = MSX_PALETTE[c & 0x0F];
    const py = cy * 8 + row;
    for (let col = 0; col < 8; col++) {
      const bit = (p >> (7 - col)) & 1;
      const rgb = bit ? fg : bg;
      const px = cx * 8 + col;
      const idx = (py * strideW + px) * 4;
      buffer[idx]     = rgb[0];
      buffer[idx + 1] = rgb[1];
      buffer[idx + 2] = rgb[2];
      buffer[idx + 3] = 255;
    }
  }
}

function drawSprite16ToBuffer(px, py, spriteNum, colorIdx, buffer, strideW, strideH) {
  const base = spriteNum * 32;
  const rgb = MSX_PALETTE[colorIdx & 0x0F];
  for (let half = 0; half < 2; half++) {
    for (let row = 0; row < 16; row++) {
      const b = GRAPHICS_DATA.sprites[base + half * 16 + row] || 0;
      const sy = py + row;
      if (sy < 0 || sy >= strideH) continue;
      for (let col = 0; col < 8; col++) {
        if ((b >> (7 - col)) & 1) {
          const sx = px + half * 8 + col;
          if (sx < 0 || sx >= strideW) continue;
          const idx = (sy * strideW + sx) * 4;
          buffer[idx]     = rgb[0];
          buffer[idx + 1] = rgb[1];
          buffer[idx + 2] = rgb[2];
          buffer[idx + 3] = 255;
        }
      }
    }
  }
}

function vdpPutChar(cx, cy, tile) {
  if (cx >= 0 && cx < 32 && cy >= 0 && cy < 24) {
    vramNameTable[cy * 32 + cx] = tile & 0xFF;
  }
}

function vdpPutBlock(bx, by, baseTile) {
  const cx = bx * 2;
  const cy = by * 2;
  vdpPutChar(cx,     cy,     baseTile);
  vdpPutChar(cx + 1, cy,     baseTile + 1);
  vdpPutChar(cx,     cy + 1, baseTile + 2);
  vdpPutChar(cx + 1, cy + 1, baseTile + 3);
}

function isValveTile(t) {
  return t >= MAP_VALVE_RED_CLOSED && t <= MAP_VALVE_GRN_OPEN;
}
function isValveOpen(t) {
  return t === MAP_VALVE_RED_OPEN || t === MAP_VALVE_BLUE_OPEN || t === MAP_VALVE_GRN_OPEN;
}
function isBoilerTile(t) {
  return t === MAP_BOILER_OFF || t === MAP_BOILER_ON;
}
function isEngineTile(t) {
  return t === MAP_ENGINE_OFF || t === MAP_ENGINE_ON;
}
function isVertPipe(t) {
  return t === MAP_PIPE_W_V || t === MAP_PIPE_S_V || t === MAP_PIPE_G_V;
}
function isHorizPipeConnectable(t) {
  if (t === MAP_PIPE_W_H || t === MAP_PIPE_S_H || t === MAP_PIPE_G_H) return true;
  if (t >= MAP_SW_RED && t <= MAP_SW_GRN) return true;
  if (t >= MAP_VALVE_RED_CLOSED && t <= MAP_SHUTTER_GRN_OPEN) return true;
  if (t === MAP_NOZZLE_R || t === MAP_NOZZLE_L) return true;
  if (t >= MAP_TANK_WATER && t <= MAP_ENGINE_ON) return true;
  return false;
}
function isPipeOrValve(t) {
  if (t === MAP_PIPE_W_H || t === MAP_PIPE_S_H || t === MAP_PIPE_G_H) return true;
  if (t === MAP_PIPE_W_V || t === MAP_PIPE_S_V || t === MAP_PIPE_G_V) return true;
  if (t >= MAP_VALVE_RED_CLOSED && t <= MAP_SHUTTER_GRN_OPEN) return true;
  if (t >= MAP_BOILER_OFF && t <= MAP_ENGINE_ON) return true;
  return false;
}
function hasVertPipeConn(grid, x, y, dirY) {
  const ny = y + dirY;
  if (x < 0 || x >= 16 || ny < 0 || ny >= 12) return false;
  const t = grid[ny][x];
  if (isVertPipe(t) || (t >= MAP_BOILER_OFF && t <= MAP_ENGINE_ON)) return true;
  if ((t === MAP_GIRDER || (t >= MAP_SW_RED && t <= MAP_SW_GRN)) && (ny + dirY >= 0 && ny + dirY < 12)) {
    if (isPipeOrValve(grid[ny + dirY][x])) return true;
  }
  return false;
}
function getBgVertPipeUnderGirder(grid, bx, by) {
  if (by === 0 || by + 1 >= 12) return 0;
  const tu = grid[by - 1][bx], td = grid[by + 1][bx];
  if (!isPipeOrValve(tu) || !isPipeOrValve(td)) return 0;
  if (tu === MAP_PIPE_G_V || tu === MAP_PIPE_G_H || td === MAP_PIPE_G_V || td === MAP_PIPE_G_H) return TILE_PIPE8_G_BASE;
  if (tu === MAP_PIPE_S_V || tu === MAP_PIPE_S_H || td === MAP_PIPE_S_V || td === MAP_PIPE_S_H) return TILE_PIPE8_S_BASE;
  return TILE_PIPE8_W_BASE;
}

function detectFluidType(grid, bx, by) {
  for (let dy = -1; dy <= 1; dy++) {
    const ny = by + dy;
    if (ny < 0 || ny >= 12) continue;
    for (let dx = -2; dx <= 2; dx++) {
      const nx = bx + dx;
      if (nx < 0 || nx >= 16) continue;
      const t = grid[ny][nx];
      if (t === MAP_PIPE_G_H || t === MAP_PIPE_G_V || t === MAP_TANK_GAS) return 1;
      if (t === MAP_PIPE_S_H || t === MAP_PIPE_S_V) return 2;
      if (t === MAP_PIPE_W_H || t === MAP_PIPE_W_V || t === MAP_TANK_WATER) return 0;
    }
  }
  const vt = grid[by][bx];
  if (vt === MAP_VALVE_RED_CLOSED  || vt === MAP_VALVE_RED_OPEN)  return 1;
  if (vt === MAP_VALVE_BLUE_CLOSED || vt === MAP_VALVE_BLUE_OPEN) return 0;
  if (vt === MAP_VALVE_GRN_CLOSED  || vt === MAP_VALVE_GRN_OPEN)  return 2;
  if ((vt === MAP_NOZZLE_R || vt === MAP_NOZZLE_L) && bx > 0) {
    const lt = grid[by][bx - 1];
    if (lt === MAP_VALVE_RED_CLOSED  || lt === MAP_VALVE_RED_OPEN)  return 1;
    if (lt === MAP_VALVE_BLUE_CLOSED || lt === MAP_VALVE_BLUE_OPEN) return 0;
    if (lt === MAP_VALVE_GRN_CLOSED  || lt === MAP_VALVE_GRN_OPEN)  return 2;
  }
  return 0;
}

function drawPipeCell(grid, bx, by, tile) {
  const cx = bx * 2;
  const cy = by * 2;
  let base = TILE_PIPE8_W_BASE;
  if (tile === MAP_PIPE_S_H || tile === MAP_PIPE_S_V) base = TILE_PIPE8_S_BASE;
  else if (tile === MAP_PIPE_G_H || tile === MAP_PIPE_G_V) base = TILE_PIPE8_G_BASE;

  if ( isVertPipe(tile) ) {
    vdpPutChar(cx, cy, base + PIPE8_V); vdpPutChar(cx + 1, cy, TILE_EMPTY);
    vdpPutChar(cx, cy + 1, base + PIPE8_V); vdpPutChar(cx + 1, cy + 1, TILE_EMPTY);
    return;
  }

  const hasLeft = (bx > 0) && isHorizPipeConnectable(grid[by][bx - 1]);
  const hasRight = (bx + 1 < 16) && isHorizPipeConnectable(grid[by][bx + 1]);
  const vertUp = hasVertPipeConn(grid, bx, by, -1);
  const vertDown = hasVertPipeConn(grid, bx, by, 1);

  let tl = base + PIPE8_H, tr = hasRight ? (base + PIPE8_H) : TILE_EMPTY, bl = vertDown ? (base + PIPE8_V) : TILE_EMPTY, br = TILE_EMPTY;
  if (vertDown) {
    if (hasLeft && hasRight) tl = base + PIPE8_TD;
    else if (!hasLeft && hasRight) tl = base + PIPE8_TL;
    else if (hasLeft && !hasRight) { tl = base + PIPE8_TR; tr = TILE_EMPTY; }
    else tl = base + PIPE8_TL;
  } else if (vertUp) {
    if (hasLeft && hasRight) tl = base + PIPE8_TU;
    else if (!hasLeft && hasRight) tl = base + PIPE8_BL;
    else if (hasLeft && !hasRight) { tl = base + PIPE8_BR; tr = TILE_EMPTY; }
    else tl = base + PIPE8_BL;
  } else {
    tl = base + PIPE8_H; tr = base + PIPE8_H;
  }
  vdpPutChar(cx, cy, tl); vdpPutChar(cx + 1, cy, tr);
  vdpPutChar(cx, cy + 1, bl); vdpPutChar(cx + 1, cy + 1, br);
}

function uiPrintText(cx, cy, str) {
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    let tile = TILE_EMPTY;
    if (ch >= 'A' && ch <= 'Z') tile = TILE_FONT_BASE + (ch.charCodeAt(0) - 64);
    else if (ch >= '0' && ch <= '9') tile = 0x60 + (ch.charCodeAt(0) - 48);
    else if (ch === '!') tile = 0x5E;
    else if (ch === '@') tile = TILE_LIFE_ICON;
    vdpPutChar(cx + i, cy, tile);
  }
}

function evaluatePipelineOnGrid(grid, spawns, stateOut) {
  let water_ok = true;
  let gas_ok   = true;
  let steam_ok = true;

  const nozzleValves = [];

  for (let y = 0; y < 12; y++) {
    for (let x = 0; x < 16; x++) {
      const t = grid[y][x];
      if (t !== MAP_NOZZLE_R && t !== MAP_NOZZLE_L) continue;

      let v_open = false, vx = -1, vy = -1;
      if (t === MAP_NOZZLE_R) {
        for (let sx = x - 1; sx >= 0; sx--) {
          let anyPipe = false;
          for (let dy = -1; dy <= 1; dy++) {
            const sy = y + dy;
            if (sy < 0 || sy >= 12) continue;
            const st = grid[sy][sx];
            if (isValveTile(st)) { vx = sx; vy = sy; v_open = isValveOpen(st); anyPipe = true; break; }
            if (st !== MAP_EMPTY) anyPipe = true;
          }
          if (vx !== -1 || !anyPipe) break;
        }
      } else {
        for (let sx = x + 1; sx < 16; sx++) {
          let anyPipe = false;
          for (let dy = -1; dy <= 1; dy++) {
            const sy = y + dy;
            if (sy < 0 || sy >= 12) continue;
            const st = grid[sy][sx];
            if (isValveTile(st)) { vx = sx; vy = sy; v_open = isValveOpen(st); anyPipe = true; break; }
            if (st !== MAP_EMPTY) anyPipe = true;
          }
          if (vx !== -1 || !anyPipe) break;
        }
      }

      if (vx !== -1) nozzleValves.push({ x: vx, y: vy });

      const jx = (t === MAP_NOZZLE_R) ? (x + 1) : (x - 1);
      let blocked = false;
      if (jx >= 0 && jx < 16) {
        for (const sp of spawns) {
          if (sp.active !== false && sp.type === OBJ_BLOCK && sp.x === jx && sp.y === y) { blocked = true; break; }
        }
        const jt = grid[y][jx];
        if (jt === MAP_EMPTY || (jt >= MAP_JET_R_ON && jt <= MAP_JET_L_OFF)) {
          const newJet = (v_open && !blocked)
            ? ((t === MAP_NOZZLE_R) ? MAP_JET_R_ON : MAP_JET_L_ON)
            : ((t === MAP_NOZZLE_R) ? MAP_JET_R_OFF : MAP_JET_L_OFF);
          grid[y][jx] = newJet;
          if (newJet === MAP_JET_R_ON || newJet === MAP_JET_L_ON) {
            for (const sp of spawns) {
              if (sp.active !== false && (sp.type === OBJ_ENEMY_FALL || sp.type === OBJ_ENEMY_CRAWL) && sp.x === jx && sp.y === y) {
                sp.active = false;
              }
            }
          }
        } else {
          blocked = true;
        }
      }

      if (v_open && !blocked) {
        const fl = detectFluidType(grid, x, y);
        if (fl === 0) water_ok = false;
        else if (fl === 1) gas_ok = false;
        else steam_ok = false;
      }
    }
  }

  for (let y = 0; y < 12; y++) {
    for (let x = 0; x < 16; x++) {
      if (!isValveTile(grid[y][x])) continue;
      if (nozzleValves.some(nv => nv.x === x && nv.y === y)) continue;
      if (!isValveOpen(grid[y][x])) {
        const fl = detectFluidType(grid, x, y);
        if (fl === 1) gas_ok = false;
        else if (fl === 2) steam_ok = false;
        else water_ok = false;
      }
    }
  }

  const boiler_on = water_ok && gas_ok;
  const final_steam = boiler_on && steam_ok;
  const engine_on = final_steam;
  const door_open = engine_on;

  const prevEngineOn = stateOut ? !!stateOut.engine_on : false;

  for (let y = 0; y < 12; y++) {
    for (let x = 0; x < 16; x++) {
      const t = grid[y][x];
      if (t === MAP_BOILER_OFF || t === MAP_BOILER_ON) grid[y][x] = boiler_on ? MAP_BOILER_ON : MAP_BOILER_OFF;
      else if (t === MAP_ENGINE_OFF || t === MAP_ENGINE_ON) grid[y][x] = engine_on ? MAP_ENGINE_ON : MAP_ENGINE_OFF;
      else if (t === MAP_EXIT_CLOSED || t === MAP_EXIT_OPEN) grid[y][x] = door_open ? MAP_EXIT_OPEN : MAP_EXIT_CLOSED;
    }
  }

  if (stateOut) {
    stateOut.water_ok = water_ok;
    stateOut.gas_ok = gas_ok;
    stateOut.boiler_on = boiler_on;
    stateOut.steam_ok = final_steam;
    stateOut.engine_on = engine_on;
    stateOut.door_open = door_open;
    if (!prevEngineOn && engine_on && currentMode === "sim") {
      playSimSE("engine");
    }
  }
}

function renderCellToVram(grid, spawns, bx, by, stState) {
  for (const sp of spawns) {
    if (sp.type === OBJ_BLOCK && sp.x === bx && sp.y === by) {
      vdpPutBlock(bx, by, TILE_BLOCK);
      return;
    }
    if (sp.type === OBJ_TARGET_ITEM && sp.x === bx && sp.y === by) {
      vdpPutBlock(bx, by, TILE_TARGET_ITEM);
      return;
    }
  }

  const tile = grid[by][bx];
  if (by <= 2 && bx <= 6 && tile === MAP_EMPTY) return;

  if (by === 0 && bx >= 10 && bx <= 12) {
    const cx = bx * 2;
    if (bx === 10) {
      vdpPutChar(cx, 0, TILE_EMPTY); vdpPutChar(cx + 1, 0, TILE_EMPTY);
      vdpPutChar(cx, 1, TILE_PIPE8_S_BASE + PIPE8_TL); vdpPutChar(cx + 1, 1, TILE_PIPE8_S_BASE + PIPE8_H);
    } else if (bx === 11) {
      const vOpen = isValveOpen(tile);
      vdpPutChar(cx, 0, vOpen ? TILE_VALVE_HANDLE_OP : TILE_VALVE_HANDLE_CL);
      vdpPutChar(cx + 1, 0, TILE_EMPTY);
      vdpPutChar(cx, 1, vOpen ? TILE_VALVE_GRN_OPEN : TILE_VALVE_GRN_CLOSE);
      vdpPutChar(cx + 1, 1, TILE_PIPE8_S_BASE + PIPE8_H);
    } else if (bx === 12) {
      vdpPutChar(cx, 0, TILE_EMPTY); vdpPutChar(cx + 1, 0, TILE_EMPTY);
      vdpPutChar(cx, 1, TILE_PIPE8_S_BASE + PIPE8_H); vdpPutChar(cx + 1, 1, TILE_PIPE8_S_BASE + PIPE8_TR);
    }
    return;
  }
  if (bx === 12 && by === 1 && tile === MAP_PIPE_S_V) {
    const cx = bx * 2, cy = by * 2;
    vdpPutChar(cx, cy, TILE_EMPTY); vdpPutChar(cx + 1, cy, TILE_PIPE8_S_BASE + PIPE8_V);
    vdpPutChar(cx, cy + 1, TILE_EMPTY); vdpPutChar(cx + 1, cy + 1, TILE_PIPE8_S_BASE + PIPE8_V);
    return;
  }
  if (bx === 12 && by === 2 && tile === MAP_PIPE_S_V) {
    const cx = bx * 2, cy = by * 2;
    vdpPutChar(cx, cy, TILE_EMPTY); vdpPutChar(cx + 1, cy, TILE_PIPE8_S_BASE + PIPE8_BL);
    vdpPutChar(cx, cy + 1, TILE_EMPTY); vdpPutChar(cx + 1, cy + 1, TILE_EMPTY);
    return;
  }
  if (bx === 13 && by === 0 && tile === MAP_EMPTY) {
    const cx = bx * 2;
    vdpPutChar(cx, 1, TILE_CHIMNEY_PIPE); vdpPutChar(cx + 1, 1, TILE_EMPTY);
    if (stState.engine_on) {
      const f2 = (animTick & 16) !== 0;
      vdpPutChar(cx, 0, f2 ? TILE_SMOKE_1A : TILE_SMOKE_2A);
      vdpPutChar(cx + 1, 0, f2 ? TILE_SMOKE_1B : TILE_SMOKE_2B);
    } else {
      vdpPutChar(cx, 0, TILE_EMPTY); vdpPutChar(cx + 1, 0, TILE_EMPTY);
    }
    return;
  }

  let baseTile = TILE_EMPTY;
  switch (tile) {
    case MAP_GIRDER: {
      const cx = bx * 2, cy = by * 2;
      const vbase = getBgVertPipeUnderGirder(grid, bx, by);
      vdpPutChar(cx, cy, TILE_GIRDER);
      vdpPutChar(cx + 1, cy, TILE_GIRDER);
      vdpPutChar(cx, cy + 1, vbase ? (vbase + PIPE8_V) : TILE_EMPTY);
      vdpPutChar(cx + 1, cy + 1, TILE_EMPTY);
      return;
    }
    case MAP_PIPE_W_H:
    case MAP_PIPE_S_H:
    case MAP_PIPE_G_H:
    case MAP_PIPE_W_V:
    case MAP_PIPE_S_V:
    case MAP_PIPE_G_V:
      drawPipeCell(grid, bx, by, tile);
      return;
    case MAP_SW_RED:  baseTile = stState.sw_red  ? TILE_SW_RED_ON  : TILE_SW_RED_OFF; break;
    case MAP_SW_BLUE: baseTile = stState.sw_blue ? TILE_SW_BLUE_ON : TILE_SW_BLUE_OFF; break;
    case MAP_SW_GRN:  baseTile = stState.sw_grn  ? TILE_SW_GRN_ON  : TILE_SW_GRN_OFF; break;
    case MAP_NOZZLE_R: baseTile = TILE_NOZZLE_R; break;
    case MAP_NOZZLE_L: baseTile = TILE_NOZZLE_L; break;
    case MAP_JET_R_ON: baseTile = TILE_JET_R_ON; break;
    case MAP_JET_L_ON: baseTile = TILE_JET_L_ON; break;
    case MAP_VALVE_RED_CLOSED:  baseTile = TILE_VALVE_RED_CLOSE; break;
    case MAP_VALVE_RED_OPEN:    baseTile = TILE_VALVE_RED_OPEN; break;
    case MAP_VALVE_BLUE_CLOSED: baseTile = TILE_VALVE_BLUE_CLOSE; break;
    case MAP_VALVE_BLUE_OPEN:   baseTile = TILE_VALVE_BLUE_OPEN; break;
    case MAP_VALVE_GRN_CLOSED:  baseTile = TILE_VALVE_GRN_CLOSE; break;
    case MAP_VALVE_GRN_OPEN:    baseTile = TILE_VALVE_GRN_OPEN; break;
    case MAP_SHUTTER_RED_CLOSED:  baseTile = TILE_SHUTTER_RED_CLOSE; break;
    case MAP_SHUTTER_RED_OPEN:    baseTile = TILE_SHUTTER_RED_OPEN; break;
    case MAP_SHUTTER_BLUE_CLOSED: baseTile = TILE_SHUTTER_BLUE_CLOSE; break;
    case MAP_SHUTTER_BLUE_OPEN:   baseTile = TILE_SHUTTER_BLUE_OPEN; break;
    case MAP_SHUTTER_GRN_CLOSED:  baseTile = TILE_SHUTTER_GRN_CLOSE; break;
    case MAP_SHUTTER_GRN_OPEN:    baseTile = TILE_SHUTTER_GRN_OPEN; break;
    case MAP_TANK_WATER: baseTile = TILE_TANK_WATER; break;
    case MAP_TANK_GAS:   baseTile = TILE_TANK_GAS; break;
    case MAP_BOILER_OFF:
    case MAP_BOILER_ON: {
      const isRight = (bx > 0) && isBoilerTile(grid[by][bx - 1]);
      const isBot   = (by > 0) && isBoilerTile(grid[by - 1][bx]);
      const on      = (tile === MAP_BOILER_ON);
      if (!isBot) {
        baseTile = isRight ? TILE_BOILER_TOP_R : TILE_BOILER_TOP_L;
        if (!isRight && by > 0) {
          const cx = bx * 2, cy = by * 2;
          vdpPutChar(cx + 1, cy - 1, TILE_CHIMNEY_PIPE);
          if (cy >= 2) {
            if (on) {
              const sf2 = (animTick & 16) !== 0;
              vdpPutChar(cx, cy - 2, sf2 ? TILE_SMOKE_2A : TILE_SMOKE_1A);
              vdpPutChar(cx + 1, cy - 2, sf2 ? TILE_SMOKE_2B : TILE_SMOKE_1B);
            } else {
              vdpPutChar(cx, cy - 2, TILE_EMPTY); vdpPutChar(cx + 1, cy - 2, TILE_EMPTY);
            }
          }
        }
      } else if (!isRight) {
        baseTile = on ? TILE_BOILER_ON : TILE_BOILER_OFF;
      } else {
        baseTile = on ? TILE_BOILER_BOT_R_ON : TILE_BOILER_BOT_R_OFF;
      }
      break;
    }
    case MAP_ENGINE_OFF:
    case MAP_ENGINE_ON: {
      const isRight = (bx > 0) && isEngineTile(grid[by][bx - 1]);
      const isBot   = (by > 0) && isEngineTile(grid[by - 1][bx]);
      const on      = (tile === MAP_ENGINE_ON);
      if (!isRight) {
        if (!isBot) {
          vdpPutBlock(bx, by, TILE_ENGINE_TOP_L);
          if (on) {
            const cx = bx * 2, cy = by * 2;
            if ((animTick & 8) !== 0) {
              vdpPutChar(cx, cy, TILE_GOVERNOR_ON_L2); vdpPutChar(cx + 1, cy, TILE_GOVERNOR_ON_R2);
            } else {
              vdpPutChar(cx, cy, TILE_GOVERNOR_ON_L1); vdpPutChar(cx + 1, cy, TILE_GOVERNOR_ON_R1);
            }
          }
          return;
        } else {
          baseTile = TILE_ENGINE_BOT_L;
        }
      } else {
        const spin = on && ((animTick & 8) !== 0);
        if (!isBot) baseTile = spin ? TILE_ENGINE_TOP_R_ON : TILE_ENGINE_TOP_R_OFF;
        else        baseTile = spin ? TILE_ENGINE_BOT_R_ON : TILE_ENGINE_BOT_R_OFF;
      }
      break;
    }
    case MAP_EXIT_CLOSED: baseTile = TILE_EXIT_CLOSE; break;
    case MAP_EXIT_OPEN:   baseTile = TILE_EXIT_OPEN; break;
    default: baseTile = TILE_EMPTY; break;
  }

  if (tile >= MAP_SW_RED && tile <= MAP_SW_GRN) {
    const cx = bx * 2, cy = by * 2;
    const vbase = getBgVertPipeUnderGirder(grid, bx, by);
    vdpPutChar(cx, cy, TILE_GIRDER);
    vdpPutChar(cx + 1, cy, TILE_GIRDER);
    vdpPutChar(cx, cy + 1, vbase ? (vbase + PIPE8_V) : TILE_EMPTY);
    vdpPutChar(cx + 1, cy + 1, TILE_EMPTY);
    if (cy > 0) {
      vdpPutChar(cx, cy - 1, baseTile);
      vdpPutChar(cx + 1, cy - 1, TILE_EMPTY);
    }
    return;
  }

  if (isValveTile(tile)) {
    const cx = bx * 2, cy = by * 2;
    const fl = detectFluidType(grid, bx, by);
    const pbase = (fl === 1) ? TILE_PIPE8_G_BASE : ((fl === 2) ? TILE_PIPE8_S_BASE : TILE_PIPE8_W_BASE);
    vdpPutChar(cx, cy, baseTile);
    vdpPutChar(cx + 1, cy, pbase + PIPE8_H);
    vdpPutChar(cx, cy + 1, TILE_EMPTY);
    vdpPutChar(cx + 1, cy + 1, TILE_EMPTY);
    if (cy > 0 && (by === 0 || grid[by - 1][bx] === MAP_EMPTY || grid[by - 1][bx] === MAP_GIRDER)) {
      vdpPutChar(cx, cy - 1, isValveOpen(tile) ? TILE_VALVE_HANDLE_OP : TILE_VALVE_HANDLE_CL);
    }
    return;
  }

  vdpPutBlock(bx, by, baseTile);
}

function loadSimFromStage() {
  const st = STAGES[currentStageIdx];
  enforceFixedMachinery(st.bg);
  simGrid = [];
  for (let y = 0; y < 12; y++) {
    simGrid.push(st.bg.slice(y * 16, (y + 1) * 16));
  }
  simSpawns = st.spawns.map(s => ({ ...s, px: 0, py: 0, dir: (s.param & 1) ? 1 : -1, vdir: 1, active: true }));
  simState.sw_red = false;
  simState.sw_blue = false;
  simState.sw_grn = false;
  simState.time_left = 45;
  simState.time_tick = 0;
  simState.hurry_up = false;

  const pSp = simSpawns.find(s => s.type === OBJ_PLAYER);
  if (pSp) {
    simState.player = {
      px: pSp.x * 16,
      py: pSp.y * 16,
      vx: 0,
      vy: 0,
      dir: pSp.param ? 1 : 0,
      grounded: true,
      last_sw_x: 0xFF,
      last_sw_y: 0xFF
    };
  }
  evaluatePipelineOnGrid(simGrid, simSpawns, simState);
  updatePipelineBadges();
}

function updatePipelineBadges() {
  const setB = (id, ok, lblOk, lblOff) => {
    const el = document.getElementById(id);
    el.className = "pipe-badge " + (ok ? "ok" : "off");
    el.textContent = ok ? lblOk : lblOff;
  };
  setB("badge-water",  simState.water_ok,  "💧 WATER: OK",      "💧 WATER: LEAK");
  setB("badge-gas",    simState.gas_ok,    "🔥 GAS: FLOW",      "🔥 GAS: OFF/LEAK");
  setB("badge-boiler", simState.boiler_on, "🏭 BOILER: ON!",    "🏭 BOILER: COLD");
  setB("badge-steam",  simState.steam_ok,  "💨 STEAM: FLOW",    "💨 STEAM: OFF/LEAK");
  setB("badge-engine", simState.engine_on, "⚙️ ENGINE: RUN!",   "⚙️ ENGINE: STOP");
  setB("badge-door",   simState.door_open, "🚪 EXIT: OPEN!",    "🚪 EXIT: CLOSED");
}

let audioCtx = null;
function playSimSE(kind) {
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") audioCtx.resume();
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = "square";
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    if (kind === "jump") {
      osc.frequency.setValueAtTime(350, now);
      osc.frequency.exponentialRampToValueAtTime(1020, now + 0.13);
      gain.gain.setValueAtTime(0.12, now);
      gain.gain.linearRampToValueAtTime(0.01, now + 0.13);
      osc.start(now); osc.stop(now + 0.13);
    } else if (kind === "switch") {
      osc.frequency.setValueAtTime(800, now);
      osc.frequency.setValueAtTime(1180, now + 0.04);
      osc.frequency.setValueAtTime(590, now + 0.08);
      gain.gain.setValueAtTime(0.14, now);
      gain.gain.linearRampToValueAtTime(0.01, now + 0.16);
      osc.start(now); osc.stop(now + 0.16);
    } else if (kind === "push") {
      osc.frequency.setValueAtTime(145, now);
      osc.frequency.setValueAtTime(115, now + 0.05);
      gain.gain.setValueAtTime(0.14, now);
      gain.gain.linearRampToValueAtTime(0.01, now + 0.11);
      osc.start(now); osc.stop(now + 0.11);
    } else if (kind === "engine") {
      osc.frequency.setValueAtTime(523.25, now);        // C5
      osc.frequency.setValueAtTime(659.25, now + 0.08); // E5
      osc.frequency.setValueAtTime(783.99, now + 0.16); // G5
      osc.frequency.setValueAtTime(1046.5, now + 0.24); // C6 Steam Whistle!
      gain.gain.setValueAtTime(0.16, now);
      gain.gain.linearRampToValueAtTime(0.01, now + 0.45);
      osc.start(now); osc.stop(now + 0.45);
    } else if (kind === "clear") {
      const notes = [523.25, 659.25, 783.99, 1046.5, 1046.5, 783.99, 880.0, 987.77, 1046.5];
      const durs  = [0.10,   0.10,   0.10,   0.20,   0.10,   0.10,   0.10,  0.10,   0.55];
      let t = now;
      for (let i = 0; i < notes.length; i++) {
        osc.frequency.setValueAtTime(notes[i], t);
        t += durs[i];
      }
      gain.gain.setValueAtTime(0.18, now);
      gain.gain.linearRampToValueAtTime(0.01, t);
      osc.start(now); osc.stop(t);
    }
  } catch (e) {}
}

function simToggleColor(color) {
  if (color === 1) simState.sw_red = !simState.sw_red;
  if (color === 2) simState.sw_blue = !simState.sw_blue;
  if (color === 3) simState.sw_grn = !simState.sw_grn;
  playSimSE("switch");

  for (let y = 0; y < 12; y++) {
    for (let x = 0; x < 16; x++) {
      const t = simGrid[y][x];
      if (color === 1) {
        if (t === MAP_VALVE_RED_CLOSED) simGrid[y][x] = MAP_VALVE_RED_OPEN;
        else if (t === MAP_VALVE_RED_OPEN) simGrid[y][x] = MAP_VALVE_RED_CLOSED;
        else if (t === MAP_SHUTTER_RED_CLOSED) simGrid[y][x] = MAP_SHUTTER_RED_OPEN;
        else if (t === MAP_SHUTTER_RED_OPEN) simGrid[y][x] = MAP_SHUTTER_RED_CLOSED;
      } else if (color === 2) {
        if (t === MAP_VALVE_BLUE_CLOSED) simGrid[y][x] = MAP_VALVE_BLUE_OPEN;
        else if (t === MAP_VALVE_BLUE_OPEN) simGrid[y][x] = MAP_VALVE_BLUE_CLOSED;
        else if (t === MAP_SHUTTER_BLUE_CLOSED) simGrid[y][x] = MAP_SHUTTER_BLUE_OPEN;
        else if (t === MAP_SHUTTER_BLUE_OPEN) simGrid[y][x] = MAP_SHUTTER_BLUE_CLOSED;
      } else if (color === 3) {
        if (t === MAP_VALVE_GRN_CLOSED) simGrid[y][x] = MAP_VALVE_GRN_OPEN;
        else if (t === MAP_VALVE_GRN_OPEN) simGrid[y][x] = MAP_VALVE_GRN_CLOSED;
        else if (t === MAP_SHUTTER_GRN_CLOSED) simGrid[y][x] = MAP_SHUTTER_GRN_OPEN;
        else if (t === MAP_SHUTTER_GRN_OPEN) simGrid[y][x] = MAP_SHUTTER_GRN_CLOSED;
      }
    }
  }
  evaluatePipelineOnGrid(simGrid, simSpawns, simState);
  updatePipelineBadges();
}

function isSimSolid(bx, by) {
  if (bx < 0 || bx >= 16 || by < 0 || by >= 12) return true;
  if (simSpawns.some(s => s.type === OBJ_BLOCK && s.x === bx && s.y === by)) return true;
  const t = simGrid[by][bx];
  if (t === MAP_GIRDER) return true;
  if (t >= MAP_SW_RED && t <= MAP_SW_GRN) return true;
  if (t === MAP_NOZZLE_R || t === MAP_NOZZLE_L) return true;
  if (t === MAP_JET_R_ON || t === MAP_JET_L_ON) return true;
  if (t === MAP_SHUTTER_RED_CLOSED || t === MAP_SHUTTER_BLUE_CLOSED || t === MAP_SHUTTER_GRN_CLOSED) return true;
  if (t >= MAP_TANK_WATER && t <= MAP_ENGINE_ON) return true;
  if (t === MAP_EXIT_CLOSED) return true;
  return false;
}

function isSimWall(bx, by) {
  if (bx < 0 || bx >= 16 || by < 0 || by >= 12) return true;
  if (simSpawns.some(s => s.type === OBJ_BLOCK && s.x === bx && s.y === by)) return true;
  const t = simGrid[by][bx];
  if (t === MAP_NOZZLE_R || t === MAP_NOZZLE_L) return true;
  if (t === MAP_JET_R_ON || t === MAP_JET_L_ON) return true;
  if (t === MAP_SHUTTER_RED_CLOSED || t === MAP_SHUTTER_BLUE_CLOSED || t === MAP_SHUTTER_GRN_CLOSED) return true;
  if (t >= MAP_SW_RED && t <= MAP_SW_GRN) return true;
  if (t >= MAP_TANK_WATER && t <= MAP_ENGINE_ON) return true;
  if (t === MAP_EXIT_CLOSED) return true;
  return false;
}

function simTriggerHurryUp() {
  if (!simState.hurry_up) {
    simState.time_left = 10;
    simState.hurry_up = true;
    const pbx = Math.floor((simState.player.px + 8) / 16);
    simSpawns.push({ type: OBJ_ENEMY_SPARK, x: 8, y: 3, px: 0, py: 0, dir: (pbx < 8) ? -1 : 1, vdir: 1, active: true });
    showToast("🔥 HURRY UP! 残り10秒！ボイラーから高速追尾ファイアボールが出現しました！", false);
  } else {
    simState.time_left = 0;
    const pbx = Math.floor((simState.player.px + 8) / 16);
    simSpawns.push({ type: OBJ_ENEMY_SPARK, x: 8, y: 3, px: 0, py: 0, dir: (pbx < 8) ? -1 : 1, vdir: 1, active: true });
    showToast("🔥🔥 TIME 000! 2体目の超高速ファイアボールが出現しました！", false);
  }
}

function updateSimPlayer() {
  if (currentMode !== "sim") return;
  const p = simState.player;

  // Stage countdown timer (45s -> 10s HURRY UP! -> 000 2nd Fireball & double speed!)
  simState.time_tick = (simState.time_tick || 0) + 1;
  if (simState.time_tick >= 60) {
    simState.time_tick = 0;
    if (simState.time_left > 0) {
      simState.time_left--;
      if (simState.time_left === 10 && !simState.hurry_up) {
        simTriggerHurryUp();
      } else if (simState.time_left === 0) {
        simTriggerHurryUp();
      }
    }
  }

  // Gravity for blocks
  for (const sp of simSpawns) {
    if (sp.active === false) continue;
    if (sp.type === OBJ_BLOCK && sp.y + 1 < 12 && !isSimSolid(sp.x, sp.y + 1)) {
      sp.y++;
      evaluatePipelineOnGrid(simGrid, simSpawns, simState);
      updatePipelineBadges();
    }
  }

  // Anti-Stall Fireball updates EVERY frame (2px/frame at <=10s, 4px/frame at 0s) and steers toward player!
  const pbxNow = Math.floor((p.px + 8) / 16);
  const pbyNow = Math.floor((p.py + 8) / 16);
  for (const sp of simSpawns) {
    if (sp.active === false || sp.type !== OBJ_ENEMY_SPARK) continue;
    const step = (simState.time_left === 0) ? 4 : 2;
    const dx = sp.dir || -1;
    const dy = sp.vdir || 1;
    sp.px = (sp.px || 0) + dx * step;
    if (dx > 0 && sp.px >= 16) {
      sp.px = 0;
      if (sp.x + 1 < 16) {
        sp.x++;
        if ((sp.x & 3) === 0 && pbxNow < sp.x) sp.dir = -1;
      } else {
        sp.dir = -1;
        sp.vdir = (pbyNow > sp.y) ? 1 : -1;
      }
    } else if (dx < 0 && sp.px <= -16) {
      sp.px = 0;
      if (sp.x > 0) {
        sp.x--;
        if ((sp.x & 3) === 0 && pbxNow > sp.x) sp.dir = 1;
      } else {
        sp.dir = 1;
        sp.vdir = (pbyNow > sp.y) ? 1 : -1;
      }
    }
    sp.py = (sp.py || 0) + dy * step;
    if (dy > 0 && sp.py >= 16) {
      sp.py = 0;
      if (sp.y + 1 < 11) {
        sp.y++;
        if ((sp.y & 1) === 0 && pbyNow < sp.y) sp.vdir = -1;
      } else {
        sp.vdir = -1;
        sp.dir = (pbxNow < sp.x) ? -1 : 1;
      }
    } else if (dy < 0 && sp.py <= -16) {
      sp.py = 0;
      if (sp.y > 1) {
        sp.y--;
        if ((sp.y & 1) === 0 && pbyNow > sp.y) sp.vdir = 1;
      } else {
        sp.vdir = 1;
        sp.dir = (pbxNow < sp.x) ? -1 : 1;
      }
    }
  }

  // Enemy AI movement & Enemy Switch Stepping (every 2 frames)
  if ((animTick & 1) === 0) {
    for (const sp of simSpawns) {
      if (sp.active === false || sp.type === OBJ_ENEMY_SPARK) continue;
      const jt = simGrid[sp.y]?.[sp.x];
      if ((sp.type === OBJ_ENEMY_FALL || sp.type === OBJ_ENEMY_CRAWL || sp.type === OBJ_ENEMY_HELI) &&
          (jt === MAP_JET_R_ON || jt === MAP_JET_L_ON)) {
        sp.active = false;
        continue;
      }
      if (sp.type === OBJ_ENEMY_HELI) {
        const horiz = ((sp.param || 0) >> 1) !== 0;
        if (horiz) {
          const d = sp.dir || 1;
          sp.px = (sp.px || 0) + d;
          if (d > 0 && (sp.px >= 16 || sp.x + 1 >= 16 || isSimSolid(sp.x + 1, sp.y))) {
            if (sp.px >= 16 && sp.x + 1 < 16 && !isSimSolid(sp.x + 1, sp.y)) { sp.px = 0; sp.x++; }
            else { sp.px = 0; sp.dir = -1; }
          } else if (d < 0 && (sp.px <= -16 || sp.x === 0 || isSimSolid(sp.x - 1, sp.y))) {
            if (sp.px <= -16 && sp.x > 0 && !isSimSolid(sp.x - 1, sp.y)) { sp.px = 0; sp.x--; }
            else { sp.px = 0; sp.dir = 1; }
          }
        } else {
          const d = sp.vdir || 1;
          sp.py = (sp.py || 0) + d;
          if (d > 0 && (sp.py >= 16 || sp.y + 1 >= 11 || isSimSolid(sp.x, sp.y + 1))) {
            if (sp.py >= 16 && sp.y + 1 < 11 && !isSimSolid(sp.x, sp.y + 1)) { sp.py = 0; sp.y++; }
            else { sp.py = 0; sp.vdir = -1; }
          } else if (d < 0 && (sp.py <= -16 || sp.y <= 4 || isSimSolid(sp.x, sp.y - 1))) {
            if (sp.py <= -16 && sp.y > 4 && !isSimSolid(sp.x, sp.y - 1)) { sp.py = 0; sp.y--; }
            else { sp.py = 0; sp.vdir = 1; }
          }
        }
        continue;
      }
      if (sp.type === OBJ_ENEMY_SPARK) {
        const dx = sp.dir || -1;
        const dy = sp.vdir || 1;
        sp.px = (sp.px || 0) + dx * 2;
        if (dx > 0 && (sp.px >= 16 || sp.x + 1 >= 16 || isSimSolid(sp.x + 1, sp.y))) {
          if (sp.px >= 16 && sp.x + 1 < 16 && !isSimSolid(sp.x + 1, sp.y)) { sp.px = 0; sp.x++; }
          else { sp.px = 0; sp.dir = -1; }
        } else if (dx < 0 && (sp.px <= -16 || sp.x === 0 || isSimSolid(sp.x - 1, sp.y))) {
          if (sp.px <= -16 && sp.x > 0 && !isSimSolid(sp.x - 1, sp.y)) { sp.px = 0; sp.x--; }
          else { sp.px = 0; sp.dir = 1; }
        }
        sp.py = (sp.py || 0) + dy * 2;
        if (dy > 0 && (sp.py >= 16 || sp.y + 1 >= 11 || isSimSolid(sp.x, sp.y + 1))) {
          if (sp.py >= 16 && sp.y + 1 < 11 && !isSimSolid(sp.x, sp.y + 1)) { sp.py = 0; sp.y++; }
          else { sp.py = 0; sp.vdir = -1; }
        } else if (dy < 0 && (sp.py <= -16 || sp.y <= 2 || isSimSolid(sp.x, sp.y - 1))) {
          if (sp.py <= -16 && sp.y > 2 && !isSimSolid(sp.x, sp.y - 1)) { sp.py = 0; sp.y--; }
          else { sp.py = 0; sp.vdir = 1; }
        }
        continue;
      }
      if (sp.type !== OBJ_ENEMY_FALL) continue;
      if (sp.y + 1 < 12 && !isSimSolid(sp.x, sp.y + 1)) {
        sp.py = (sp.py || 0) + 2;
        if (sp.py >= 16) {
          sp.py = 0;
          sp.y++;
        }
        continue;
      }
      sp.py = 0;
      const d = sp.dir || -1;
      sp.px = (sp.px || 0) + d;
      if (d > 0) {
        const ledge = (sp.y + 1 < 12) && (sp.x + 1 >= 16 || !isSimSolid(sp.x + 1, sp.y + 1));
        if (sp.px >= 16) {
          sp.px = 0;
          const nx = sp.x + 1;
          if (nx >= 16 || isSimSolid(nx, sp.y) || ledge) sp.dir = -1;
          else {
            sp.x = nx;
            const sw = simGrid[sp.y + 1]?.[sp.x] || simGrid[sp.y]?.[sp.x];
            if (sw >= MAP_SW_RED && sw <= MAP_SW_GRN) simToggleColor(sw - MAP_SW_RED + 1);
          }
        } else if (sp.x + 1 >= 16 || ((isSimSolid(sp.x + 1, sp.y) || ledge) && sp.px > 2)) {
          sp.px = 0; sp.dir = -1;
        }
      } else {
        const ledge = (sp.y + 1 < 12) && (sp.x === 0 || !isSimSolid(sp.x - 1, sp.y + 1));
        if (sp.px <= -16) {
          sp.px = 0;
          const nx = sp.x - 1;
          if (nx < 0 || isSimSolid(nx, sp.y) || ledge) sp.dir = 1;
          else {
            sp.x = nx;
            const sw = simGrid[sp.y + 1]?.[sp.x] || simGrid[sp.y]?.[sp.x];
            if (sw >= MAP_SW_RED && sw <= MAP_SW_GRN) simToggleColor(sw - MAP_SW_RED + 1);
          }
        } else if (sp.x === 0 || ((isSimSolid(sp.x - 1, sp.y) || ledge) && sp.px < -2)) {
          sp.px = 0; sp.dir = 1;
        }
      }
    }
  }

  // Horizontal movement
  let move = 0;
  if (keysDown["ArrowLeft"]) { move = -1; p.dir = 0; }
  else if (keysDown["ArrowRight"]) { move = 1; p.dir = 1; }

  if (move !== 0) {
    let nextPx = Math.max(0, Math.min(240, p.px + move * 2));
    const checkBx = (move > 0) ? Math.floor((nextPx + 15) / 16) : Math.floor(nextPx / 16);
    const byTop = Math.floor((p.py + 2) / 16);
    const byBot = Math.floor((p.py + 14) / 16);
    const blk = simSpawns.find(s => s.type === OBJ_BLOCK && s.x === checkBx && s.y === byBot);
    if (blk) {
      const targetX = blk.x + move;
      if (targetX >= 0 && targetX < 16 && !isSimSolid(targetX, blk.y)) {
        blk.x = targetX;
        p.px = nextPx;
        playSimSE("push");
        evaluatePipelineOnGrid(simGrid, simSpawns, simState);
        updatePipelineBadges();
      }
    } else if (!isSimWall(checkBx, byTop) && !isSimWall(checkBx, byBot)) {
      p.px = nextPx;
    }
  }

  // Jump (edge-triggered: must release Space before jumping again!)
  const spaceNow = !!(keysDown[" "] || keysDown["Space"]);
  const spaceEdge = spaceNow && !p.prev_space;
  p.prev_space = spaceNow;
  if (spaceEdge && p.grounded) {
    p.vy = -9;
    p.grounded = false;
    playSimSE("jump");
  }

  // Vertical gravity
  if (!p.grounded) {
    p.vy = Math.min(6, p.vy + 1);
  }
  const nextPy = p.py + p.vy;
  const bxL = Math.floor((p.px + 2) / 16);
  const bxR = Math.floor((p.px + 13) / 16);

  if (p.vy > 0) {
    const checkBy = Math.floor((nextPy + 15) / 16);
    if (checkBy >= 12) {
      p.py = 11 * 16; p.vy = 0; p.grounded = true;
    } else if (isSimSolid(bxL, checkBy) || isSimSolid(bxR, checkBy)) {
      if ((p.py + 15) < checkBy * 16) {
        p.py = (checkBy - 1) * 16; p.vy = 0; p.grounded = true;
      } else {
        p.py = nextPy;
      }
    } else {
      p.py = nextPy;
    }
  } else if (p.vy < 0) {
    if (nextPy < 0) { p.py = 0; p.vy = 0; }
    else {
      const checkBy = Math.floor(nextPy / 16);
      if (isSimWall(bxL, checkBy) || isSimWall(bxR, checkBy)) {
        p.py = (checkBy + 1) * 16; p.vy = 0;
      } else {
        p.py = nextPy;
      }
    }
  } else {
    const checkBy = Math.floor((p.py + 16) / 16);
    if (checkBy < 12 && !isSimSolid(bxL, checkBy) && !isSimSolid(bxR, checkBy)) {
      p.grounded = false; p.vy = 1;
    }
  }

  // Check remote switch step (firmly grounded on floor switch beneath feet!)
  const pbx = Math.floor((p.px + 8) / 16);
  const pby = Math.floor((p.py + 8) / 16);
  let swTile = 0;
  let swY = 0xFF;
  if (p.grounded && pby + 1 < 12) {
    const tUnder = simGrid[pby + 1][pbx];
    if (tUnder >= MAP_SW_RED && tUnder <= MAP_SW_GRN) {
      swTile = tUnder;
      swY = pby + 1;
    }
  }
  if (swTile >= MAP_SW_RED && swTile <= MAP_SW_GRN) {
    if (pbx !== p.last_sw_x || swY !== p.last_sw_y) {
      p.last_sw_x = pbx; p.last_sw_y = swY;
      simToggleColor(swTile - MAP_SW_RED + 1);
    }
  } else {
    p.last_sw_x = 0xFF; p.last_sw_y = 0xFF;
  }

  // Stage Clear check on Open Exit Door
  if (simGrid[pby]?.[pbx] === MAP_EXIT_OPEN && !simState.stage_cleared) {
    simState.stage_cleared = true;
    playSimSE("clear");
    showToast(`🎉 STAGE ${currentStageIdx + 1} CLEAR! ファンファーレ再生中！`, false);
    setTimeout(() => {
      simState.stage_cleared = false;
      currentStageIdx = (currentStageIdx + 1) % STAGES.length;
      renderStageTabs();
      loadSimFromStage();
    }, 1700);
  }
}

function renderFrame() {
  animTick++;
  updateSimPlayer();

  vramNameTable.fill(TILE_EMPTY);
  const stNumStr = String(currentStageIdx + 1).padStart(2, "0");
  uiPrintText(1, 0, "STAGE " + stNumStr);
  uiPrintText(1, 1, "SCORE 00000");
  uiPrintText(1, 2, "REST  @@@");
  const tStr = String(simState.time_left ?? 45).padStart(3, "0");
  if (simState.hurry_up) {
    uiPrintText(1, 3, "HURRY!" + tStr);
  } else {
    uiPrintText(1, 3, "TIME  " + tStr);
  }

  for (let y = 0; y < 12; y++) {
    for (let x = 0; x < 16; x++) {
      renderCellToVram(simGrid, simSpawns, x, y, simState);
    }
  }

  for (let cy = 0; cy < 24; cy++) {
    for (let cx = 0; cx < 32; cx++) {
      drawCharToBuffer(cx, cy, vramNameTable[cy * 32 + cx], imgData.data, 256);
    }
  }

  // Draw sprites (Player & Enemies) - note spriteNum is in 16x16 units (each = 4 8x8 patterns = 32 bytes)
  for (const sp of simSpawns) {
    if (sp.active === false) continue;
    const ex = sp.x * 16 + (currentMode === "sim" ? (sp.px || 0) : 0);
    const ey = sp.y * 16 + (currentMode === "sim" ? (sp.py || 0) : 0);
    if (sp.type === OBJ_PLAYER && currentMode === "edit") {
      drawSprite16ToBuffer(sp.x * 16, sp.y * 16, sp.param ? 0 : 4, dogSpriteColor, imgData.data, 256, 192);
      drawSprite16ToBuffer(sp.x * 16, sp.y * 16, sp.param ? 37 : 38, 8, imgData.data, 256, 192);
    } else if (sp.type === OBJ_ENEMY_FALL) {
      drawSprite16ToBuffer(ex, ey, 32 + ((animTick >> 3) & 1), 3, imgData.data, 256, 192);
    } else if (sp.type === OBJ_ENEMY_HELI) {
      drawSprite16ToBuffer(ex, ey, 39 + ((animTick >> 2) & 1), 7, imgData.data, 256, 192);
    } else if (sp.type === OBJ_ENEMY_SPARK) {
      drawSprite16ToBuffer(ex, ey, 41 + ((animTick >> 2) & 1), 9, imgData.data, 256, 192);
    } else if (sp.type === OBJ_ENEMY_CRAWL) {
      drawSprite16ToBuffer(ex, ey, 36, 13, imgData.data, 256, 192);
    }
  }

  if (currentMode === "sim") {
    const p = simState.player;
    drawSprite16ToBuffer(p.px, p.py, p.dir ? 0 : 4, dogSpriteColor, imgData.data, 256, 192);
    drawSprite16ToBuffer(p.px, p.py, p.dir ? 37 : 38, 8, imgData.data, 256, 192);
  }

  ctx.putImageData(imgData, 0, 0);

  // Subtle 16x16 grid overlay in Edit Mode
  if (currentMode === "edit") {
    ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
    ctx.lineWidth = 0.5;
    for (let x = 0; x <= 16; x++) {
      ctx.beginPath(); ctx.moveTo(x * 16, 0); ctx.lineTo(x * 16, 192); ctx.stroke();
    }
    for (let y = 0; y <= 12; y++) {
      ctx.beginPath(); ctx.moveTo(0, y * 16); ctx.lineTo(256, y * 16); ctx.stroke();
    }
    // Highlight fixed regions (HUD and Machinery) with dashed blue border
    ctx.strokeStyle = "rgba(96, 165, 250, 0.45)";
    ctx.lineWidth = 1;
    ctx.strokeRect(0.5, 0.5, 7 * 16 - 1, 3 * 16 - 1);
    ctx.strokeRect(8 * 16 + 0.5, 0.5, 7 * 16 - 1, 4 * 16 - 1);
  }

  requestAnimationFrame(renderFrame);
}

// Stage Solvability & Consistency Checker
function runStageDiagnostics() {
  const st = STAGES[currentStageIdx];
  const bg = st.bg;
  const spawns = st.spawns;
  const listEl = document.getElementById("validator-list");
  listEl.innerHTML = "";

  const addMsg = (level, text) => {
    const li = document.createElement("li");
    li.className = "check-item " + level;
    li.innerHTML = text;
    listEl.appendChild(li);
  };

  // 1. Check Player & Exit Door
  const players = spawns.filter(s => s.type === OBJ_PLAYER);
  if (players.length === 1) {
    addMsg("pass", `✅ <b>自機 (STEAM HOUND)</b>: (${players[0].x}, ${players[0].y}) に配置済み`);
  } else {
    addMsg("fail", `❌ <b>自機エラー</b>: 自機が ${players.length} 体あります（必ず1体配置してください）`);
  }

  const exits = [];
  for (let i = 0; i < 192; i++) {
    if (bg[i] === MAP_EXIT_CLOSED || bg[i] === MAP_EXIT_OPEN) exits.push({ x: i % 16, y: Math.floor(i / 16) });
  }
  if (exits.length >= 1) {
    addMsg("pass", `✅ <b>出口ドア</b>: (${exits[0].x}, ${exits[0].y}) に配置済み`);
  } else {
    addMsg("fail", `❌ <b>出口ドア未配置</b>: MAP_EXIT_CLOSED がマップ上にありません`);
  }

  // 2. Check Switches vs Valves by Color
  const colorInfo = [
    { col: 1, name: "赤 (RED)",   sw: MAP_SW_RED,  vc: MAP_VALVE_RED_CLOSED,  vo: MAP_VALVE_RED_OPEN },
    { col: 2, name: "青 (BLUE)",  sw: MAP_SW_BLUE, vc: MAP_VALVE_BLUE_CLOSED, vo: MAP_VALVE_BLUE_OPEN },
    { col: 3, name: "緑 (GREEN)", sw: MAP_SW_GRN,  vc: MAP_VALVE_GRN_CLOSED,  vo: MAP_VALVE_GRN_OPEN },
  ];

  for (const ci of colorInfo) {
    let swCount = 0, closedCount = 0, openCount = 0;
    for (let i = 0; i < 192; i++) {
      if (bg[i] === ci.sw) swCount++;
      if (bg[i] === ci.vc) closedCount++;
      if (bg[i] === ci.vo) openCount++;
    }
    if (closedCount > 0 && swCount === 0) {
      addMsg("warn", `⚠️ <b>${ci.name}スイッチ未配置</b>: 閉じた${ci.name}バルブが ${closedCount}個 ありますが、${ci.name}スイッチがありません（手動操作のみになります）`);
    } else if (closedCount + openCount > 0 && swCount > 0) {
      addMsg("pass", `✅ <b>${ci.name}系統</b>: バルブ ${closedCount + openCount}個 ／ スイッチ ${swCount}個`);
    }
  }

  // 3. Exhaustive 2^3 Switch Solver (checks if any switch combination starts the Steam Engine)
  const winningCombos = [];
  for (let mask = 0; mask < 8; mask++) {
    const testGrid = [];
    for (let y = 0; y < 12; y++) testGrid.push(bg.slice(y * 16, (y + 1) * 16));
    const flipR = (mask & 1) !== 0;
    const flipB = (mask & 2) !== 0;
    const flipG = (mask & 4) !== 0;

    // Check if required switches actually exist on map
    const hasSwR = bg.includes(MAP_SW_RED);
    const hasSwB = bg.includes(MAP_SW_BLUE);
    const hasSwG = bg.includes(MAP_SW_GRN);
    if ((flipR && !hasSwR) || (flipB && !hasSwB) || (flipG && !hasSwG)) continue;

    for (let y = 0; y < 12; y++) {
      for (let x = 0; x < 16; x++) {
        const t = testGrid[y][x];
        if (flipR) {
          if (t === MAP_VALVE_RED_CLOSED) testGrid[y][x] = MAP_VALVE_RED_OPEN;
          else if (t === MAP_VALVE_RED_OPEN) testGrid[y][x] = MAP_VALVE_RED_CLOSED;
        }
        if (flipB) {
          if (t === MAP_VALVE_BLUE_CLOSED) testGrid[y][x] = MAP_VALVE_BLUE_OPEN;
          else if (t === MAP_VALVE_BLUE_OPEN) testGrid[y][x] = MAP_VALVE_BLUE_CLOSED;
        }
        if (flipG) {
          if (t === MAP_VALVE_GRN_CLOSED) testGrid[y][x] = MAP_VALVE_GRN_OPEN;
          else if (t === MAP_VALVE_GRN_OPEN) testGrid[y][x] = MAP_VALVE_GRN_CLOSED;
        }
      }
    }
    const res = {};
    evaluatePipelineOnGrid(testGrid, spawns, res);
    if (res.engine_on && res.door_open) {
      const parts = [];
      if (flipR) parts.push("赤ON");
      if (flipB) parts.push("青ON");
      if (flipG) parts.push("緑ON");
      winningCombos.push(parts.length ? parts.join(" + ") : "初期状態");
    }
  }

  if (winningCombos.length > 0) {
    addMsg("pass", `🎉 <b>パズル成立OK（クリア可能）</b>:<br>スイッチ操作 <b>[${winningCombos[0]}]</b> でボイラー点火＆蒸気機関稼働＆出口ドア開放になります！`);
  } else {
    // Check if plugging a nozzle with a Movable Block or manual valve toggle solves the stage!
    const hasBlock = spawns.some(s => s.type === OBJ_BLOCK);
    const hasNozzle = bg.includes(MAP_NOZZLE_R) || bg.includes(MAP_NOZZLE_L);
    if (hasNozzle && hasBlock) {
      addMsg("pass", `🧩 <b>上級パズル成立OK（ブロック栓 ／ 手動バルブ対応）</b>:<br>同色バルブの競合（蒸気ノズル漏れ）があります。<b>移動ブロックを落としてノズルを塞ぐ</b>か、<b>[↓/M]キーでバルブを1個手動開閉して位相を揃える</b>ことでクリア可能です！`);
    } else {
      addMsg("fail", `🚨 <b>スイッチ操作だけでは蒸気機関が動きません！</b><br>（緑スイッチ忘れ、または同色バルブが競合しています）`);
    }
  }

  exportHeaderText();
}

// Fixed cells: HUD (X=0..5, Y=0..3) and Core Machinery (Boiler 9..10, Steam Arch 10..12, Steam Engine 13..14, Deck Floor 7..15)
function isFixedCell(bx, by) {
  if (by <= 3 && bx <= 5) return true; // HUD: STAGE / SCORE / REST / TIME
  if (by <= 3 && bx >= 9 && bx <= 14) return true; // Boiler, Overhead Steam Arch, Steam Engine, Machinery Deck
  if (by === 3 && (bx === 7 || bx === 8 || bx === 15)) return true; // Machinery Deck floor
  return false;
}

function enforceFixedMachinery(bg) {
  // Clear HUD region (X=0..5, Y=0..3)
  for (let y = 0; y <= 3; y++) {
    for (let x = 0; x <= 5; x++) bg[y * 16 + x] = MAP_EMPTY;
  }
  // Row 0: Chimney space at (9,0), Steam pipe arch at (10..12, 0), Engine stack space at (13..14, 0)
  bg[0 * 16 + 9]  = MAP_EMPTY;
  bg[0 * 16 + 10] = MAP_PIPE_S_H;
  if (bg[0 * 16 + 11] !== MAP_VALVE_GRN_OPEN) bg[0 * 16 + 11] = MAP_VALVE_GRN_CLOSED;
  bg[0 * 16 + 12] = MAP_PIPE_S_H;
  bg[0 * 16 + 13] = MAP_EMPTY;
  bg[0 * 16 + 14] = MAP_EMPTY;
  // Row 1: Boiler Top (9..10, 1), Steam Drop (12, 1), Steam Engine Top (13..14, 1)
  if (bg[1 * 16 + 8] === MAP_EMPTY) bg[1 * 16 + 8] = MAP_TANK_WATER;
  bg[1 * 16 + 9]  = MAP_BOILER_OFF;
  bg[1 * 16 + 10] = MAP_BOILER_OFF;
  bg[1 * 16 + 11] = MAP_EMPTY;
  bg[1 * 16 + 12] = MAP_PIPE_S_V;
  bg[1 * 16 + 13] = MAP_ENGINE_OFF;
  bg[1 * 16 + 14] = MAP_ENGINE_OFF;
  // Row 2: Gas Tank (7, 2), Red Valve (8, 2), Boiler Bot (9..10, 2), Steam Elbow (12, 2), Steam Engine Bot (13..14, 2)
  if (bg[2 * 16 + 7] === MAP_EMPTY) bg[2 * 16 + 7] = MAP_TANK_GAS;
  if (bg[2 * 16 + 8] === MAP_EMPTY || bg[2 * 16 + 8] === MAP_TANK_WATER) bg[2 * 16 + 8] = MAP_VALVE_RED_CLOSED;
  bg[2 * 16 + 9]  = MAP_BOILER_OFF;
  bg[2 * 16 + 10] = MAP_BOILER_OFF;
  bg[2 * 16 + 11] = MAP_EMPTY;
  bg[2 * 16 + 12] = MAP_PIPE_S_V;
  bg[2 * 16 + 13] = MAP_ENGINE_OFF;
  bg[2 * 16 + 14] = MAP_ENGINE_OFF;
  // Row 3: Tier 5 Machinery Deck (7..15, 3)
  for (let x = 7; x <= 15; x++) bg[3 * 16 + x] = MAP_GIRDER;
}

function applyToolAt(bx, by, isRightClick) {
  if (bx < 0 || bx >= 16 || by < 0 || by >= 12) return;
  if (isFixedCell(bx, by)) {
    showToast("🔒 この場所は固定エリア（HUD／ボイラー・水タンク・蒸気機関）のため変更できません", true);
    return;
  }
  const st = STAGES[currentStageIdx];

  if (isRightClick) {
    st.bg[by * 16 + bx] = MAP_EMPTY;
    st.spawns = st.spawns.filter(s => !(s.x === bx && s.y === by));
    enforceFixedMachinery(st.bg);
    loadSimFromStage();
    runStageDiagnostics();
    return;
  }

  if (selectedTool.kind === "tile") {
    const tid = selectedTool.id;
    st.bg[by * 16 + bx] = tid;
  } else if (selectedTool.kind === "obj") {
    const oid = selectedTool.id;
    st.spawns = st.spawns.filter(s => !(s.x === bx && s.y === by));
    if (oid === OBJ_PLAYER) {
      st.spawns = st.spawns.filter(s => s.type !== OBJ_PLAYER);
      st.spawns.unshift({ type: OBJ_PLAYER, x: bx, y: by, param: 1 });
    } else if (oid !== 0) {
      st.spawns.push({ type: oid, x: bx, y: by, param: 0 });
    }
  }

  enforceFixedMachinery(st.bg);
  loadSimFromStage();
  runStageDiagnostics();
}

canvas.addEventListener("mousedown", e => {
  e.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const bx = Math.floor(((e.clientX - rect.left) / rect.width) * 16);
  const by = Math.floor(((e.clientY - rect.top) / rect.height) * 12);

  if (currentMode === "sim") {
    const t = simGrid[by]?.[bx];
    if (t === MAP_SW_RED) simToggleColor(1);
    else if (t === MAP_SW_BLUE) simToggleColor(2);
    else if (t === MAP_SW_GRN) simToggleColor(3);
    else if (isValveTile(t)) {
      if (t === MAP_VALVE_RED_CLOSED) simGrid[by][bx] = MAP_VALVE_RED_OPEN;
      else if (t === MAP_VALVE_RED_OPEN) simGrid[by][bx] = MAP_VALVE_RED_CLOSED;
      else if (t === MAP_VALVE_BLUE_CLOSED) simGrid[by][bx] = MAP_VALVE_BLUE_OPEN;
      else if (t === MAP_VALVE_BLUE_OPEN) simGrid[by][bx] = MAP_VALVE_BLUE_CLOSED;
      else if (t === MAP_VALVE_GRN_CLOSED) simGrid[by][bx] = MAP_VALVE_GRN_OPEN;
      else if (t === MAP_VALVE_GRN_OPEN) simGrid[by][bx] = MAP_VALVE_GRN_CLOSED;
      playSimSE("switch");
      evaluatePipelineOnGrid(simGrid, simSpawns, simState);
      updatePipelineBadges();
    }
    return;
  }

  isMouseDown = true;
  applyToolAt(bx, by, e.button === 2);
});

canvas.addEventListener("mousemove", e => {
  const rect = canvas.getBoundingClientRect();
  const bx = Math.max(0, Math.min(15, Math.floor(((e.clientX - rect.left) / rect.width) * 16)));
  const by = Math.max(0, Math.min(11, Math.floor(((e.clientY - rect.top) / rect.height) * 12)));
  const t = simGrid[by]?.[bx] || 0;
  const lockStr = isFixedCell(bx, by) ? " 🔒[固定エリア]" : "";
  document.getElementById("hover-info").textContent = `Block: (X=${bx}, Y=${by}) | Tile: 0x${t.toString(16).toUpperCase().padStart(2,'0')}${lockStr}`;
  if (isMouseDown && currentMode === "edit" && selectedTool.kind === "tile" && !isFixedCell(bx, by)) {
    applyToolAt(bx, by, e.buttons === 2);
  }
});

window.addEventListener("mouseup", () => { isMouseDown = false; });
canvas.addEventListener("contextmenu", e => e.preventDefault());

window.addEventListener("keydown", e => {
  keysDown[e.key] = true;
  if (currentMode === "sim" && ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
    e.preventDefault();
  }
  if (currentMode === "sim" && (e.key === "ArrowDown" || e.key === "m" || e.key === "M")) {
    const pbx = Math.floor((simState.player.px + 8) / 16);
    const pby = Math.floor((simState.player.py + 8) / 16);
    for (const cy of [pby, pby + 1]) {
      if (cy >= 12) continue;
      const t = simGrid[cy][pbx];
      if (isValveTile(t)) {
        if (t % 2 === 0) simGrid[cy][pbx] = t + 1;
        else simGrid[cy][pbx] = t - 1;
        playSimSE("switch");
        evaluatePipelineOnGrid(simGrid, simSpawns, simState);
        updatePipelineBadges();
        break;
      }
    }
  }
});
window.addEventListener("keyup", e => { keysDown[e.key] = false; });

function setMode(mode) {
  currentMode = mode;
  document.getElementById("btn-mode-edit").className = (mode === "edit") ? "active-mode" : "";
  document.getElementById("btn-mode-sim").className  = (mode === "sim")  ? "active-mode" : "";
  document.getElementById("sim-controls").style.display = (mode === "sim") ? "flex" : "none";
  document.getElementById("play-hint").style.display    = (mode === "sim") ? "block" : "none";
  loadSimFromStage();
}

function resetSimState() {
  loadSimFromStage();
}

function resetStageMachinery() {
  const st = STAGES[currentStageIdx];
  enforceFixedMachinery(st.bg);
  for (let x = 0; x <= 15; x++) st.bg[11 * 16 + x] = MAP_PIPE_S_H;
  loadSimFromStage();
  runStageDiagnostics();
}

function renderStageTabs() {
  const wrap = document.getElementById("stage-tabs");
  wrap.innerHTML = "";
  STAGES.forEach((st, idx) => {
    const b = document.createElement("div");
    b.className = "stage-tab" + (idx === currentStageIdx ? " active" : "");
    b.textContent = `STAGE ${idx + 1}`;
    b.onclick = () => {
      currentStageIdx = idx;
      renderStageTabs();
      loadSimFromStage();
      runStageDiagnostics();
    };
    wrap.appendChild(b);
  });
}

function addNewStage() {
  const newBg = new Array(192).fill(MAP_EMPTY);
  STAGES.push({
    name: `STAGE ${STAGES.length + 1}`,
    bg: newBg,
    spawns: [{ type: OBJ_PLAYER, x: 2, y: 10, param: 1 }]
  });
  currentStageIdx = STAGES.length - 1;
  resetStageMachinery();
  // Also add basic gas supply line on Y=7 and exit door on (14, 10)
  const bg = STAGES[currentStageIdx].bg;
  for (let y = 4; y <= 9; y++) bg[y * 16 + 9] = MAP_PIPE_G_V;
  for (let x = 1; x <= 8; x++) bg[7 * 16 + x] = MAP_PIPE_G_H;
  bg[7 * 16 + 3] = MAP_VALVE_RED_CLOSED;
  bg[9 * 16 + 4] = MAP_SW_RED;
  bg[5 * 16 + 5] = MAP_SW_GRN;
  bg[10 * 16 + 14] = MAP_EXIT_CLOSED;
  renderStageTabs();
  loadSimFromStage();
  runStageDiagnostics();
}

function duplicateStage() {
  const cur = STAGES[currentStageIdx];
  STAGES.push({
    name: `STAGE ${STAGES.length + 1}`,
    bg: cur.bg.slice(),
    spawns: cur.spawns.map(s => ({ ...s }))
  });
  currentStageIdx = STAGES.length - 1;
  renderStageTabs();
  loadSimFromStage();
  runStageDiagnostics();
}

function deleteStage() {
  if (STAGES.length <= 1) return;
  if (!confirm(`STAGE ${currentStageIdx + 1} を削除しますか？`)) return;
  STAGES.splice(currentStageIdx, 1);
  if (currentStageIdx >= STAGES.length) currentStageIdx = STAGES.length - 1;
  renderStageTabs();
  loadSimFromStage();
  runStageDiagnostics();
}

function buildPaletteUI() {
  const container = document.getElementById("palette-container");
  container.innerHTML = "";
  const allDomItems = [];

  for (const grp of PALETTE_GROUPS) {
    const sec = document.createElement("div");
    sec.className = "palette-section";
    const t = document.createElement("div");
    t.className = "palette-section-title";
    t.textContent = grp.title;
    sec.appendChild(t);

    const grid = document.createElement("div");
    grid.className = "palette-grid";

    for (const item of grp.items) {
      const el = document.createElement("div");
      el.className = "pal-item" + (item === selectedTool ? " selected" : "");
      const sw = document.createElement("canvas");
      sw.width = 16; sw.height = 16;
      sw.className = "pal-swatch";
      const sctx = sw.getContext("2d");
      const sdata = sctx.createImageData(16, 16);
      if (item.spriteIdx !== undefined) {
        drawSprite16ToBuffer(0, 0, item.spriteIdx, item.color || 15, sdata.data, 16, 16);
        if (item.accentIdx !== undefined) {
          drawSprite16ToBuffer(0, 0, item.accentIdx, item.accentColor || 8, sdata.data, 16, 16);
        }
      } else if (item.previewBlock !== undefined) {
        drawCharToBuffer(0, 0, item.previewBlock,     sdata.data, 16);
        drawCharToBuffer(1, 0, item.previewBlock + 1, sdata.data, 16);
        drawCharToBuffer(0, 1, item.previewBlock + 2, sdata.data, 16);
        drawCharToBuffer(1, 1, item.previewBlock + 3, sdata.data, 16);
      } else {
        const pt = item.previewTile || 0;
        drawCharToBuffer(0, 0, pt, sdata.data, 16);
        drawCharToBuffer(1, 0, pt, sdata.data, 16);
      }
      sctx.putImageData(sdata, 0, 0);

      const lbl = document.createElement("span");
      lbl.textContent = item.label;
      el.appendChild(sw);
      el.appendChild(lbl);

      el.onclick = () => {
        selectedTool = item;
        allDomItems.forEach(d => d.classList.remove("selected"));
        el.classList.add("selected");
        document.getElementById("current-tool-label").textContent = item.label;
        if (currentMode !== "edit") setMode("edit");
      };
      allDomItems.push(el);
      grid.appendChild(el);
    }
    sec.appendChild(grid);
    container.appendChild(sec);
  }
  document.getElementById("current-tool-label").textContent = selectedTool.label;
}

const SYM_TABLE = {
  0x00: "MAP_EMPTY", 0x01: "MAP_PIPE_W_H", 0x02: "MAP_SW_RED", 0x03: "MAP_SW_BLUE",
  0x04: "MAP_SW_GRN", 0x05: "MAP_PIPE_S_H", 0x06: "MAP_PIPE_G_H", 0x07: "MAP_PIPE_W_V",
  0x08: "MAP_PIPE_S_V", 0x09: "MAP_PIPE_G_V", 0x0A: "MAP_GIRDER", 0x10: "MAP_NOZZLE_R", 0x11: "MAP_NOZZLE_L",
  0x20: "MAP_VALVE_RED_CLOSED", 0x21: "MAP_VALVE_RED_OPEN",
  0x22: "MAP_VALVE_BLUE_CLOSED", 0x23: "MAP_VALVE_BLUE_OPEN",
  0x24: "MAP_VALVE_GRN_CLOSED", 0x25: "MAP_VALVE_GRN_OPEN",
  0x30: "MAP_TANK_WATER", 0x31: "MAP_TANK_GAS",
  0x32: "MAP_BOILER_OFF", 0x33: "MAP_BOILER_ON",
  0x34: "MAP_ENGINE_OFF", 0x35: "MAP_ENGINE_ON",
  0x36: "MAP_EXIT_CLOSED", 0x37: "MAP_EXIT_OPEN"
};

function exportHeaderText() {
  const st = STAGES[currentStageIdx];
  const idx = currentStageIdx + 1;
  let out = `static const uint8_t stage${idx}_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {\n`;
  for (let y = 0; y < 12; y++) {
    const row = [];
    for (let x = 0; x < 16; x++) {
      row.push(SYM_TABLE[st.bg[y * 16 + x]] || "MAP_EMPTY");
    }
    out += "    " + row.join(", ") + ",\n";
  }
  out += "};\n";
  document.getElementById("code-output").value = out;
}

function showToast(msg, isError) {
  const t = document.getElementById("toast");
  t.style.background = isError ? "#7f1d1d" : "#065f46";
  t.style.borderColor = isError ? "#ef4444" : "#10b981";
  t.textContent = msg;
  t.style.display = "block";
  setTimeout(() => { t.style.display = "none"; }, 4500);
}

async function saveAndBuildRom() {
  try {
    const res = await fetch("/api/save_stages", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stages: STAGES })
    });
    const data = await res.json();
    if (data.success) {
      showToast(`✅ 保存＆ROMビルド完了！\n全${STAGES.length}面 / ${data.rom_info}`, false);
    } else {
      showToast(`❌ ビルドエラー:\n${data.error}`, true);
    }
  } catch (err) {
    showToast("⚠️ ローカルサーバー (python3 tools/run_stage_editor.py) 経由で開くとワンクリックROMビルドが使えます。右下のCコード出力はコピー可能です。", true);
  }
}

buildPaletteUI();
renderStageTabs();
loadSimFromStage();
runStageDiagnostics();
requestAnimationFrame(renderFrame);
</script>
</body>
</html>
"""


def generate_html_file():
    gfx = load_graphics_from_c()
    stages = parse_stages_from_h()
    html = HTML_TEMPLATE.replace("__GRAPHICS_JSON__", json.dumps(gfx))
    html = html.replace("__STAGES_JSON__", json.dumps(stages, ensure_ascii=False))
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    return len(stages)


class StageEditorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=TOOLS_DIR, **kwargs)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            generate_html_file()
            self.path = "/stage_editor.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/save_stages":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                payload = json.loads(body.decode("utf-8"))
                stages = payload.get("stages", [])
                if not stages:
                    self.send_json({"success": False, "error": "No stages provided"}, 400)
                    return

                # 1. Write src/data/stage1.h
                h_code = format_stage_h(stages)
                with open(STAGE_H_PATH, "w", encoding="utf-8") as f:
                    f.write(h_code)

                # 2. Update NUM_STAGES in src/game.h
                update_num_stages_in_game_h(len(stages))

                # 3. Regenerate tools/stage_editor.html snapshot
                generate_html_file()

                # 4. Run make
                proc = subprocess.run(
                    ["make"],
                    cwd=WORKSPACE_DIR,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                if proc.returncode != 0:
                    self.send_json({"success": False, "error": proc.stderr or proc.stdout}, 500)
                    return

                # Extract used range from make output
                m = re.search(r"used range:\s*(0x[0-9A-Fa-f]+\s*-\s*0x[0-9A-Fa-f]+)", proc.stdout)
                rom_info = m.group(1) if m else "dist/robodog.rom updated"
                self.send_json({
                    "success": True,
                    "rom_info": f"ROM使用範囲: {rom_info}",
                    "stdout": proc.stdout
                }, 200)
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
        else:
            self.send_error(404)

    def send_json(self, obj, status=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def main():
    num = generate_html_file()
    print(f"[OK] Generated {HTML_PATH} with {num} stages and real MSX1 SCREEN 2 graphics.")

    if "--build-only" in sys.argv:
        return

    port = PORT
    server = None
    for p in range(PORT, PORT + 20):
        try:
            socketserver.TCPServer.allow_reuse_address = True
            server = socketserver.TCPServer(("", p), StageEditorHandler)
            port = p
            break
        except OSError:
            continue

    if server is None:
        print("Could not bind to a local port.")
        sys.exit(1)

    url = f"http://localhost:{port}"
    print("=" * 64)
    print(f"🐕 STEAM HOUND MSX1 Stage Editor & Puzzle Simulator")
    print(f"📍 URL: {url}")
    print("=" * 64)
    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Stage Editor server...")
        server.server_close()


if __name__ == "__main__":
    main()
