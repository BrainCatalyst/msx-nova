#!/usr/bin/env python3
"""
generate_html.py - Builds tools/editor/index.html with embedded initial MSX title screen pixels.
"""
import os

with open("/tmp/upload3_pixels_hex.txt") as f:
    hex_pixels = f.read().strip()

html_template = r'''<!DOCTYPE html>
<html lang="ja" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ROBODOG - MSX1 SCREEN 2 Title Screen Editor</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    /* Custom scrollbar & canvas rendering */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #0f172a; }
    ::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #475569; }
    
    .pixelated {
      image-rendering: -moz-crisp-edges;
      image-rendering: -webkit-crisp-edges;
      image-rendering: pixelated;
      image-rendering: crisp-edges;
    }
    
    .checkerboard {
      background-image: linear-gradient(45deg, #1e293b 25%, transparent 25%), 
                        linear-gradient(-45deg, #1e293b 25%, transparent 25%), 
                        linear-gradient(45deg, transparent 75%, #1e293b 75%), 
                        linear-gradient(-45deg, transparent 75%, #1e293b 75%);
      background-size: 16px 16px;
      background-position: 0 0, 0 8px, 8px -8px, -8px 0px;
      background-color: #0f172a;
    }
  </style>
</head>
<body class="bg-slate-950 text-slate-100 font-sans min-h-screen flex flex-col select-none antialiased">

  <!-- TOP HEADER -->
  <header class="bg-slate-900 border-b border-slate-800 px-4 py-2.5 flex items-center justify-between shrink-0 shadow-md">
    <div class="flex items-center gap-3">
      <div class="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center font-bold text-white shadow-lg shadow-indigo-500/20">
        ⚙️
      </div>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-base font-bold tracking-tight text-white">ROBODOG タイトルエディタ</h1>
          <span class="text-xs px-2 py-0.5 rounded-full bg-indigo-950/80 text-indigo-400 border border-indigo-800 font-mono">MSX1 SCREEN 2</span>
        </div>
        <p class="text-[11px] text-slate-400">256 × 192 (TMS9918A / 32×24キャラクタ / 3ゾーン / 8x1ドット2色制限)</p>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="flex items-center gap-2">
      <button id="btnUndo" title="元に戻す (Ctrl+Z)" class="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 transition border border-slate-700 text-xs flex items-center gap-1.5">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h10a5 5 0 015 5v2a5 5 0 01-5 5H6M3 10l6-6M3 10l6 6"/></svg>
        <span>戻す</span>
      </button>
      <button id="btnRedo" title="やり直す (Ctrl+Y)" class="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 transition border border-slate-700 text-xs flex items-center gap-1.5">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 10H11a5 5 0 00-5 5v2a5 5 0 005 5h7m3-12l-6-6m6 6l-6 6"/></svg>
        <span>進む</span>
      </button>

      <div class="h-6 w-px bg-slate-800 mx-1"></div>

      <button id="btnAutoFix" title="8ドット2色制限の違反を自動補正" class="px-3 py-1.5 rounded-lg bg-amber-500/20 text-amber-300 hover:bg-amber-500/30 active:scale-95 transition border border-amber-500/40 text-xs font-semibold flex items-center gap-1.5">
        <span>⚡ 2色制限を自動補正</span>
      </button>

      <button id="btnApplyRom" title="プロジェクトに反映してカートリッジROMを再ビルド" class="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white transition font-semibold text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-900/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"/></svg>
        <span>ROMに反映＆ビルド</span>
      </button>

      <div class="h-6 w-px bg-slate-800 mx-1"></div>

      <button id="btnExportC" class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 transition border border-slate-700 text-xs flex items-center gap-1.5">
        <span>Cコード出力</span>
      </button>

      <button id="btnExportPNG" class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 transition border border-slate-700 text-xs flex items-center gap-1.5">
        <span>PNG保存</span>
      </button>
    </div>
  </header>

  <!-- MAIN WORKSPACE -->
  <div class="flex-1 flex overflow-hidden">

    <!-- LEFT SIDEBAR: TOOLS & PALETTE -->
    <aside class="w-72 bg-slate-900 border-r border-slate-800 p-3.5 flex flex-col gap-4 shrink-0 overflow-y-auto">
      
      <!-- TOOL SELECTOR -->
      <div>
        <h2 class="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">描画ツール</h2>
        <div class="grid grid-cols-4 gap-1.5" id="toolGroup">
          <button data-tool="pencil" class="tool-btn p-2 rounded-lg bg-indigo-600 text-white font-medium text-xs flex flex-col items-center gap-1 transition" title="ペンシル (P)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z"/></svg>
            <span>ペン (P)</span>
          </button>
          <button data-tool="line" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="直線 (L)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 20L20 4"/></svg>
            <span>直線 (L)</span>
          </button>
          <button data-tool="rect" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="四角形枠 (R)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2" stroke-width="2"/></svg>
            <span>枠 (R)</span>
          </button>
          <button data-tool="fillrect" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="塗りつぶし四角形 (F)">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/></svg>
            <span>矩形 (F)</span>
          </button>
          <button data-tool="bucket" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="塗りつぶし (B)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
            <span>バケツ (B)</span>
          </button>
          <button data-tool="picker" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="スポイト (I)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 15l-2 5L9 9l11 4-5 2zm0 0l5 5M7.188 2.239l.777 2.897M5.136 7.965l-2.898-.777M13.95 4.05l-2.122 2.122m-5.657 5.656l-2.12 2.122"/></svg>
            <span>スポイト (I)</span>
          </button>
          <button data-tool="eraser" class="tool-btn p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex flex-col items-center gap-1 transition" title="消しゴム (黒で描画) (E)">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
            <span>消去 (E)</span>
          </button>
          <button id="btnClearScreen" class="p-2 rounded-lg bg-rose-950/60 hover:bg-rose-900/60 text-rose-300 border border-rose-800/50 font-medium text-xs flex flex-col items-center gap-1 transition" title="画面全消去">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
            <span>クリア</span>
          </button>
        </div>
      </div>

      <!-- ACTIVE COLOR & TMS9918 PALETTE -->
      <div>
        <div class="flex items-center justify-between mb-2">
          <h2 class="text-xs font-semibold text-slate-400 uppercase tracking-wider">TMS9918A パレット</h2>
          <button id="btnSwapColors" title="左/右クリック色を入れ替え (X)" class="text-[11px] text-indigo-400 hover:text-indigo-300 flex items-center gap-1">
            <span>入替 (X)</span>
          </button>
        </div>

        <!-- Primary & Secondary indicators -->
        <div class="flex items-center gap-3 p-2 bg-slate-950 rounded-xl border border-slate-800 mb-2.5">
          <div class="flex items-center gap-2">
            <div id="primaryColorBox" class="w-7 h-7 rounded-lg border-2 border-white shadow-md" style="background-color: rgb(84, 85, 237);"></div>
            <div>
              <div class="text-[10px] text-slate-400">左クリック (FG)</div>
              <div id="primaryColorName" class="text-xs font-bold text-white">4: Dark Blue</div>
            </div>
          </div>
          <div class="h-6 w-px bg-slate-800"></div>
          <div class="flex items-center gap-2">
            <div id="secondaryColorBox" class="w-7 h-7 rounded-lg border border-slate-700 shadow-sm" style="background-color: rgb(0, 0, 0);"></div>
            <div>
              <div class="text-[10px] text-slate-400">右クリック (BG)</div>
              <div id="secondaryColorName" class="text-xs font-bold text-slate-300">1: Black</div>
            </div>
          </div>
        </div>

        <!-- 16 Color Swatches -->
        <div class="grid grid-cols-4 gap-1.5" id="paletteGrid">
          <!-- Dynamically populated -->
        </div>
        <p class="text-[10px] text-slate-500 mt-1.5 text-center">左クリック: 描画色 / 右クリック: 背景色</p>
      </div>

      <!-- DISPLAY & GRID CONTROLS -->
      <div>
        <h2 class="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">表示設定</h2>
        <div class="space-y-1.5 text-xs text-slate-300 bg-slate-950/60 p-2.5 rounded-xl border border-slate-800">
          <label class="flex items-center gap-2 cursor-pointer hover:text-white">
            <input type="checkbox" id="chkPixelGrid" class="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0">
            <span>ドットグリッド (1x1)</span>
          </label>
          <label class="flex items-center gap-2 cursor-pointer hover:text-white">
            <input type="checkbox" id="chkTileGrid" checked class="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0">
            <span>キャラグリッド (8x8)</span>
          </label>
          <label class="flex items-center gap-2 cursor-pointer hover:text-white">
            <input type="checkbox" id="chkRowGrid" class="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0">
            <span>制約ライン (8x1)</span>
          </label>
          <label class="flex items-center gap-2 cursor-pointer hover:text-white">
            <input type="checkbox" id="chkZoneLines" checked class="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0">
            <span>ゾーン境界線 (0 / 1 / 2)</span>
          </label>
          <label class="flex items-center gap-2 cursor-pointer hover:text-white">
            <input type="checkbox" id="chkHighlightClashes" checked class="rounded bg-slate-800 border-slate-700 text-rose-500 focus:ring-0">
            <span class="text-rose-300 font-medium">制限違反 (3色以上) を強調表示</span>
          </label>
        </div>
      </div>

      <!-- ZOOM CONTROLS -->
      <div>
        <div class="flex items-center justify-between mb-1.5">
          <h2 class="text-xs font-semibold text-slate-400 uppercase tracking-wider">ズーム倍率</h2>
          <span id="zoomDisplay" class="text-xs font-mono text-indigo-400 font-bold">3x</span>
        </div>
        <div class="flex items-center gap-1">
          <button class="zoom-btn px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono" data-zoom="1">1x</button>
          <button class="zoom-btn px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono" data-zoom="2">2x</button>
          <button class="zoom-btn px-2 py-1 rounded bg-indigo-600 text-white text-xs font-mono font-bold" data-zoom="3">3x</button>
          <button class="zoom-btn px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono" data-zoom="4">4x</button>
          <button class="zoom-btn px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono" data-zoom="6">6x</button>
        </div>
      </div>

      <!-- FILE OPERATIONS -->
      <div class="mt-auto pt-2 border-t border-slate-800 flex flex-col gap-1.5">
        <label class="w-full py-1.5 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs text-center font-medium cursor-pointer transition border border-slate-700">
          <span>画像ファイル読込 (PNG/JPG)</span>
          <input type="file" id="fileInput" accept="image/*" class="hidden">
        </label>
        <button id="btnSaveJSON" class="w-full py-1.5 px-3 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs text-center font-medium transition border border-slate-700">
          <span>プロジェクト保存 (.json)</span>
        </button>
        <label class="w-full py-1.5 px-3 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs text-center font-medium cursor-pointer transition border border-slate-700">
          <span>プロジェクト読込 (.json)</span>
          <input type="file" id="jsonInput" accept=".json" class="hidden">
        </label>
      </div>

    </aside>

    <!-- CENTER: CANVAS VIEWPORT -->
    <main class="flex-1 flex flex-col overflow-hidden bg-slate-950 checkerboard relative">
      
      <!-- Canvas Scroll Container -->
      <div id="canvasViewport" class="flex-1 overflow-auto flex items-center justify-center p-8">
        <div id="canvasWrapper" class="relative shadow-2xl rounded-sm border border-slate-800 bg-black cursor-crosshair transition-all">
          <!-- Main Drawing Canvas -->
          <canvas id="mainCanvas" width="256" height="192" class="pixelated block"></canvas>
          <!-- Grid & Overlay Canvas -->
          <canvas id="overlayCanvas" width="256" height="192" class="pixelated pointer-events-none absolute inset-0"></canvas>
        </div>
      </div>

      <!-- BOTTOM STATUS BAR -->
      <footer class="bg-slate-900 border-t border-slate-800 px-4 py-1.5 flex items-center justify-between text-xs text-slate-400 shrink-0 font-mono">
        <div class="flex items-center gap-4">
          <div id="hudCoord">X: 0, Y: 0</div>
          <div class="h-3 w-px bg-slate-700"></div>
          <div id="hudTile">Tile: (0, 0)</div>
          <div class="h-3 w-px bg-slate-700"></div>
          <div id="hudZone">Zone: 0</div>
          <div class="h-3 w-px bg-slate-700"></div>
          <div id="hudLineColors">Colors in line: [1]</div>
        </div>
        <div class="flex items-center gap-3">
          <div id="hudClashStatus" class="flex items-center gap-1.5 text-emerald-400 font-semibold">
            <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
            <span>2色制限適合 (0 クラッシュ)</span>
          </div>
        </div>
      </footer>
    </main>

    <!-- RIGHT SIDEBAR: HARDWARE VALIDATION & TILE INSPECTOR -->
    <aside class="w-80 bg-slate-900 border-l border-slate-800 p-3.5 flex flex-col gap-4 shrink-0 overflow-y-auto">
      
      <!-- MSX1 HARDWARE COMPLIANCE CARD -->
      <div class="bg-slate-950 p-3.5 rounded-xl border border-slate-800 flex flex-col gap-3">
        <div class="flex items-center justify-between">
          <h2 class="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-1.5">
            <span>MSX1 SCREEN 2 検証</span>
          </h2>
          <span id="badgeCompliance" class="text-[11px] font-bold px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-400 border border-emerald-800">
            適合
          </span>
        </div>

        <!-- 8x1 Constraint Status -->
        <div class="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs">
          <div class="flex items-center justify-between mb-1">
            <span class="text-slate-400">8×1ドット2色制限:</span>
            <span id="clashCountText" class="font-bold text-emerald-400 font-mono">0 件違反</span>
          </div>
          <p class="text-[10px] text-slate-500 leading-tight">TMS9918Aでは横8ドットごとに指定できる色は最大2色(FG/BG)のみです。</p>
        </div>

        <!-- Zone Unique Tile Budget -->
        <div class="space-y-2 text-xs">
          <div class="text-[11px] font-semibold text-slate-300">ゾーン別パターン数 (上限 256):</div>
          
          <!-- Zone 0 -->
          <div>
            <div class="flex justify-between text-[11px] font-mono mb-1">
              <span class="text-slate-400">Zone 0 (行 0-7):</span>
              <span id="zone0TilesText" class="font-bold text-indigo-300">135 / 256</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div id="zone0Bar" class="bg-indigo-500 h-1.5 rounded-full transition-all" style="width: 53%;"></div>
            </div>
          </div>

          <!-- Zone 1 -->
          <div>
            <div class="flex justify-between text-[11px] font-mono mb-1">
              <span class="text-slate-400">Zone 1 (行 8-15):</span>
              <span id="zone1TilesText" class="font-bold text-indigo-300">175 / 256</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div id="zone1Bar" class="bg-indigo-500 h-1.5 rounded-full transition-all" style="width: 68%;"></div>
            </div>
          </div>

          <!-- Zone 2 -->
          <div>
            <div class="flex justify-between text-[11px] font-mono mb-1">
              <span class="text-slate-400">Zone 2 (行 16-23):</span>
              <span id="zone2TilesText" class="font-bold text-indigo-300">157 / 256</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div id="zone2Bar" class="bg-indigo-500 h-1.5 rounded-full transition-all" style="width: 61%;"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- TILE INSPECTOR (8x8 Zoom) -->
      <div class="bg-slate-950 p-3.5 rounded-xl border border-slate-800 flex flex-col gap-2.5">
        <h2 class="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center justify-between">
          <span>キャラクタ拡大 (8×8)</span>
          <span id="inspectTileCoord" class="font-mono text-slate-300 text-[11px]">Tile (0, 0)</span>
        </h2>
        
        <div class="flex items-center gap-3">
          <canvas id="tileZoomCanvas" width="96" height="96" class="pixelated border border-slate-700 bg-black rounded shadow-md shrink-0"></canvas>
          <div class="text-[11px] font-mono text-slate-400 space-y-0.5 overflow-x-auto">
            <div class="text-[10px] text-slate-500 mb-0.5 font-sans font-bold">VRAMバイト (Pattern / Color):</div>
            <div id="tileBytePreview" class="text-[10px] leading-tight space-y-0.5">
              <!-- Populated dynamically -->
            </div>
          </div>
        </div>
      </div>

      <!-- C CODE PREVIEW BOX -->
      <div class="flex-1 flex flex-col min-h-[160px] bg-slate-950 p-3 rounded-xl border border-slate-800">
        <div class="flex items-center justify-between mb-2 shrink-0">
          <span class="text-xs font-bold text-slate-300">Cコードプレビュー</span>
          <button id="btnCopyCCode" class="text-[11px] text-indigo-400 hover:text-indigo-300 active:scale-95 transition font-semibold">
            クリップボードにコピー
          </button>
        </div>
        <textarea id="cCodePreview" readonly class="flex-1 w-full bg-slate-900 border border-slate-800 rounded-lg p-2 font-mono text-[10px] text-slate-300 resize-none outline-none leading-relaxed overflow-y-auto"></textarea>
      </div>

    </aside>

  </div>

  <!-- TOAST NOTIFICATION -->
  <div id="toast" class="fixed bottom-6 right-6 px-4 py-2.5 rounded-xl bg-slate-800 border border-slate-700 text-white shadow-2xl text-xs font-semibold flex items-center gap-2 transform translate-y-20 opacity-0 transition-all duration-300 pointer-events-none z-50">
    <span id="toastIcon">✅</span>
    <span id="toastMsg">ROMを正常に再ビルドしました</span>
  </div>

  <!-- JAVASCRIPT LOGIC -->
  <script>
    // TMS9918A Palette
    const MSX_PALETTE = [
      { id: 0,  name: "Transparent",  rgb: [0, 0, 0],       hex: "#000000" },
      { id: 1,  name: "Black",        rgb: [0, 0, 0],       hex: "#000000" },
      { id: 2,  name: "Medium Green", rgb: [33, 200, 66],   hex: "#21c842" },
      { id: 3,  name: "Light Green",  rgb: [92, 237, 113],  hex: "#5ced71" },
      { id: 4,  name: "Dark Blue",    rgb: [84, 85, 237],   hex: "#5455ed" },
      { id: 5,  name: "Light Blue",   rgb: [125, 118, 252], hex: "#7d76fc" },
      { id: 6,  name: "Dark Red",     rgb: [212, 82, 77],   hex: "#d4524d" },
      { id: 7,  name: "Cyan",         rgb: [66, 235, 245],  hex: "#42ebf5" },
      { id: 8,  name: "Medium Red",   rgb: [252, 85, 84],   hex: "#fc5554" },
      { id: 9,  name: "Light Red",    rgb: [255, 121, 120], hex: "#ff7978" },
      { id: 10, name: "Dark Yellow",  rgb: [212, 193, 84],  hex: "#d4c154" },
      { id: 11, name: "Light Yellow", rgb: [230, 206, 128], hex: "#e6ce80" },
      { id: 12, name: "Dark Green",   rgb: [33, 176, 59],   hex: "#21b03b" },
      { id: 13, name: "Magenta",      rgb: [201, 91, 186],  hex: "#c95bba" },
      { id: 14, name: "Gray",         rgb: [204, 204, 204], hex: "#cccccc" },
      { id: 15, name: "White",        rgb: [255, 255, 255], hex: "#ffffff" }
    ];

    // State
    const WIDTH = 256;
    const HEIGHT = 192;
    let pixels = new Uint8Array(WIDTH * HEIGHT);
    let primaryColor = 4; // Dark Blue
    let secondaryColor = 1; // Black
    let currentTool = 'pencil';
    let zoom = 3;
    let isDrawing = false;
    let startX = 0, startY = 0;
    let lastX = -1, lastY = -1;
    let activeMouseButton = 0; // 0=left, 2=right
    
    // Undo/Redo
    const undoStack = [];
    const redoStack = [];
    const MAX_HISTORY = 30;

    // DOM Elements
    const mainCanvas = document.getElementById('mainCanvas');
    const mainCtx = mainCanvas.getContext('2d', { willReadFrequently: true });
    const overlayCanvas = document.getElementById('overlayCanvas');
    const overlayCtx = overlayCanvas.getContext('2d');
    const canvasWrapper = document.getElementById('canvasWrapper');
    const tileZoomCanvas = document.getElementById('tileZoomCanvas');
    const tileZoomCtx = tileZoomCanvas.getContext('2d');

    // Initialize with embedded artwork pixels
    const INITIAL_HEX = "__HEX_PLACEHOLDER__";

    function loadInitialPixels() {
      for (let i = 0; i < pixels.length; i++) {
        pixels[i] = parseInt(INITIAL_HEX[i], 16) || 1;
      }
      renderCanvas();
      updateHardwareStats();
      saveState();
    }

    // Save History
    function saveState() {
      if (undoStack.length >= MAX_HISTORY) undoStack.shift();
      undoStack.push(new Uint8Array(pixels));
      redoStack.length = 0; // clear redo
    }

    function undo() {
      if (undoStack.length <= 1) return;
      redoStack.push(undoStack.pop());
      pixels = new Uint8Array(undoStack[undoStack.length - 1]);
      renderCanvas();
      updateHardwareStats();
      showToast("元に戻しました", "↩️");
    }

    function redo() {
      if (redoStack.length === 0) return;
      const state = redoStack.pop();
      undoStack.push(state);
      pixels = new Uint8Array(state);
      renderCanvas();
      updateHardwareStats();
      showToast("やり直しました", "↪️");
    }

    // Palette Grid Setup
    const paletteGrid = document.getElementById('paletteGrid');
    MSX_PALETTE.forEach(c => {
      const btn = document.createElement('button');
      btn.className = 'palette-swatch h-8 rounded-lg flex items-center justify-center font-mono text-[10px] font-bold border transition transform hover:scale-105 active:scale-95';
      btn.style.backgroundColor = c.hex;
      btn.style.color = (c.id === 1 || c.id === 0 || c.id === 4 || c.id === 6 || c.id === 12) ? '#fff' : '#000';
      btn.style.borderColor = c.id === 1 ? '#334155' : 'transparent';
      btn.textContent = c.id;
      btn.title = `${c.id}: ${c.name} (${c.hex})`;

      btn.addEventListener('click', (e) => {
        setPrimaryColor(c.id);
      });
      btn.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        setSecondaryColor(c.id);
      });
      paletteGrid.appendChild(btn);
    });

    function setPrimaryColor(id) {
      primaryColor = id;
      document.getElementById('primaryColorBox').style.backgroundColor = MSX_PALETTE[id].hex;
      document.getElementById('primaryColorName').textContent = `${id}: ${MSX_PALETTE[id].name}`;
    }

    function setSecondaryColor(id) {
      secondaryColor = id;
      document.getElementById('secondaryColorBox').style.backgroundColor = MSX_PALETTE[id].hex;
      document.getElementById('secondaryColorName').textContent = `${id}: ${MSX_PALETTE[id].name}`;
    }

    document.getElementById('btnSwapColors').addEventListener('click', () => {
      const temp = primaryColor;
      setPrimaryColor(secondaryColor);
      setSecondaryColor(temp);
    });

    // Tool Selector
    document.querySelectorAll('.tool-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.tool-btn').forEach(b => {
          b.classList.remove('bg-indigo-600', 'text-white');
          b.classList.add('bg-slate-800', 'text-slate-300');
        });
        btn.classList.remove('bg-slate-800', 'text-slate-300');
        btn.classList.add('bg-indigo-600', 'text-white');
        currentTool = btn.dataset.tool;
      });
    });

    // Zoom Handling
    function setZoom(z) {
      zoom = z;
      document.getElementById('zoomDisplay').textContent = z + 'x';
      canvasWrapper.style.width = (WIDTH * zoom) + 'px';
      canvasWrapper.style.height = (HEIGHT * zoom) + 'px';
      mainCanvas.style.width = (WIDTH * zoom) + 'px';
      mainCanvas.style.height = (HEIGHT * zoom) + 'px';
      overlayCanvas.style.width = (WIDTH * zoom) + 'px';
      overlayCanvas.style.height = (HEIGHT * zoom) + 'px';
      
      document.querySelectorAll('.zoom-btn').forEach(b => {
        if (parseInt(b.dataset.zoom) === z) {
          b.classList.remove('bg-slate-800', 'text-slate-300');
          b.classList.add('bg-indigo-600', 'text-white', 'font-bold');
        } else {
          b.classList.remove('bg-indigo-600', 'text-white', 'font-bold');
          b.classList.add('bg-slate-800', 'text-slate-300');
        }
      });
      renderOverlays();
    }

    document.querySelectorAll('.zoom-btn').forEach(b => {
      b.addEventListener('click', () => setZoom(parseInt(b.dataset.zoom)));
    });

    // Render Canvas Pixels
    function renderCanvas() {
      const imgData = mainCtx.createImageData(WIDTH, HEIGHT);
      const data = imgData.data;
      for (let i = 0; i < pixels.length; i++) {
        const color = MSX_PALETTE[pixels[i]].rgb;
        const idx = i * 4;
        data[idx] = color[0];
        data[idx + 1] = color[1];
        data[idx + 2] = color[2];
        data[idx + 3] = 255;
      }
      mainCtx.putImageData(imgData, 0, 0);
      renderOverlays();
    }

    // Render Overlays (Grids, Zones, Clashes)
    function renderOverlays() {
      overlayCtx.clearRect(0, 0, WIDTH, HEIGHT);

      const showPixelGrid = document.getElementById('chkPixelGrid').checked && zoom >= 4;
      const showTileGrid = document.getElementById('chkTileGrid').checked;
      const showRowGrid = document.getElementById('chkRowGrid').checked;
      const showZones = document.getElementById('chkZoneLines').checked;
      const showClashes = document.getElementById('chkHighlightClashes').checked;

      // 1. Highlight 8x1 Color Clashes
      if (showClashes) {
        overlayCtx.fillStyle = 'rgba(239, 68, 68, 0.45)'; // Semi-transparent red
        for (let y = 0; y < HEIGHT; y++) {
          for (let tx = 0; tx < 32; tx++) {
            const colors = new Set();
            for (let dx = 0; dx < 8; dx++) {
              colors.add(pixels[y * WIDTH + tx * 8 + dx]);
            }
            if (colors.size > 2) {
              overlayCtx.fillRect(tx * 8, y, 8, 1);
            }
          }
        }
      }

      // 2. 8x1 Constraint Lines
      if (showRowGrid && zoom >= 2) {
        overlayCtx.strokeStyle = 'rgba(148, 163, 184, 0.15)';
        overlayCtx.lineWidth = 0.5;
        for (let y = 1; y < HEIGHT; y++) {
          overlayCtx.beginPath();
          overlayCtx.moveTo(0, y);
          overlayCtx.lineTo(WIDTH, y);
          overlayCtx.stroke();
        }
      }

      // 3. 8x8 Tile Grid
      if (showTileGrid) {
        overlayCtx.strokeStyle = 'rgba(99, 102, 241, 0.35)'; // Indigo
        overlayCtx.lineWidth = 0.8;
        for (let x = 8; x < WIDTH; x += 8) {
          overlayCtx.beginPath();
          overlayCtx.moveTo(x, 0);
          overlayCtx.lineTo(x, HEIGHT);
          overlayCtx.stroke();
        }
        for (let y = 8; y < HEIGHT; y += 8) {
          overlayCtx.beginPath();
          overlayCtx.moveTo(0, y);
          overlayCtx.lineTo(WIDTH, y);
          overlayCtx.stroke();
        }
      }

      // 4. Zone Dividers (rows 8 & 16)
      if (showZones) {
        overlayCtx.strokeStyle = '#f59e0b'; // Amber
        overlayCtx.lineWidth = 1.2;
        // Row 8 (y=64)
        overlayCtx.beginPath();
        overlayCtx.moveTo(0, 64);
        overlayCtx.lineTo(WIDTH, 64);
        overlayCtx.stroke();
        // Row 16 (y=128)
        overlayCtx.beginPath();
        overlayCtx.moveTo(0, 128);
        overlayCtx.lineTo(WIDTH, 128);
        overlayCtx.stroke();
      }
    }

    // Grid Checkbox Listeners
    ['chkPixelGrid', 'chkTileGrid', 'chkRowGrid', 'chkZoneLines', 'chkHighlightClashes'].forEach(id => {
      document.getElementById(id).addEventListener('change', renderOverlays);
    });

    // Hardware Stats & Zone Tile Counter
    function updateHardwareStats() {
      let totalClashes = 0;
      for (let y = 0; y < HEIGHT; y++) {
        for (let tx = 0; tx < 32; tx++) {
          const colors = new Set();
          for (let dx = 0; dx < 8; dx++) {
            colors.add(pixels[y * WIDTH + tx * 8 + dx]);
          }
          if (colors.size > 2) totalClashes++;
        }
      }

      // Compute unique 8x8 tiles per zone
      const zoneCounts = [0, 0, 0];
      for (let z = 0; z < 3; z++) {
        const tileSet = new Set();
        for (let ty = z * 8; ty < (z + 1) * 8; ty++) {
          for (let tx = 0; tx < 32; tx++) {
            let tileKey = "";
            for (let dy = 0; dy < 8; dy++) {
              for (let dx = 0; dx < 8; dx++) {
                tileKey += pixels[(ty * 8 + dy) * WIDTH + tx * 8 + dx].toString(16);
              }
            }
            tileSet.add(tileKey);
          }
        }
        zoneCounts[z] = tileSet.size;
      }

      // Update UI
      const badge = document.getElementById('badgeCompliance');
      const hudStatus = document.getElementById('hudClashStatus');
      const clashText = document.getElementById('clashCountText');

      clashText.textContent = `${totalClashes} 件違反`;
      if (totalClashes === 0) {
        clashText.className = 'font-bold text-emerald-400 font-mono';
        badge.className = 'text-[11px] font-bold px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-400 border border-emerald-800';
        badge.textContent = '適合';
        hudStatus.className = 'flex items-center gap-1.5 text-emerald-400 font-semibold';
        hudStatus.innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400"></span><span>2色制限適合 (0 クラッシュ)</span>';
      } else {
        clashText.className = 'font-bold text-rose-400 font-mono';
        badge.className = 'text-[11px] font-bold px-2 py-0.5 rounded-md bg-rose-950 text-rose-400 border border-rose-800';
        badge.textContent = '制限違反あり';
        hudStatus.className = 'flex items-center gap-1.5 text-rose-400 font-semibold';
        hudStatus.innerHTML = `<span class="w-2 h-2 rounded-full bg-rose-400 animate-pulse"></span><span>⚠️ ${totalClashes} 箇所の2色制限違反</span>`;
      }

      for (let z = 0; z < 3; z++) {
        const cnt = zoneCounts[z];
        const pct = Math.min(100, Math.round((cnt / 256) * 100));
        document.getElementById(`zone${z}TilesText`).textContent = `${cnt} / 256`;
        const bar = document.getElementById(`zone${z}Bar`);
        bar.style.width = pct + '%';
        if (cnt > 256) {
          bar.className = 'bg-rose-500 h-1.5 rounded-full transition-all';
        } else if (cnt > 230) {
          bar.className = 'bg-amber-500 h-1.5 rounded-full transition-all';
        } else {
          bar.className = 'bg-indigo-500 h-1.5 rounded-full transition-all';
        }
      }

      updateCCodePreview(zoneCounts);
    }

    // Auto-Resolve Clashes (Optimal 2 colors per 8x1 line)
    function colorDist(c1, c2) {
      const p1 = MSX_PALETTE[c1].rgb;
      const p2 = MSX_PALETTE[c2].rgb;
      return (p1[0]-p2[0])**2 + (p1[1]-p2[1])**2 + (p1[2]-p2[2])**2;
    }

    function autoResolveClashes() {
      let resolvedCount = 0;
      for (let y = 0; y < HEIGHT; y++) {
        for (let tx = 0; tx < 32; tx++) {
          const startIdx = y * WIDTH + tx * 8;
          const line = [];
          for (let dx = 0; dx < 8; dx++) line.push(pixels[startIdx + dx]);
          const uniqueColors = Array.from(new Set(line));
          if (uniqueColors.length > 2) {
            resolvedCount++;
            let bestPair = null;
            let bestErr = 1e12;
            for (let i = 0; i < uniqueColors.length; i++) {
              for (let j = i + 1; j < uniqueColors.length; j++) {
                const c1 = uniqueColors[i], c2 = uniqueColors[j];
                let err = 0;
                for (let k = 0; k < 8; k++) {
                  err += Math.min(colorDist(line[k], c1), colorDist(line[k], c2));
                }
                if (err < bestErr) {
                  bestErr = err;
                  bestPair = [c1, c2];
                }
              }
            }
            const [c1, c2] = bestPair;
            for (let dx = 0; dx < 8; dx++) {
              const c = line[dx];
              pixels[startIdx + dx] = colorDist(c, c1) <= colorDist(c, c2) ? c1 : c2;
            }
          }
        }
      }
      renderCanvas();
      updateHardwareStats();
      saveState();
      showToast(`${resolvedCount} 箇所の2色制限を自動補正しました`, "⚡");
    }

    document.getElementById('btnAutoFix').addEventListener('click', autoResolveClashes);

    // Mouse & Drawing Handling
    function getCanvasPos(e) {
      const rect = mainCanvas.getBoundingClientRect();
      const scaleX = WIDTH / rect.width;
      const scaleY = HEIGHT / rect.height;
      const x = Math.floor((e.clientX - rect.left) * scaleX);
      const y = Math.floor((e.clientY - rect.top) * scaleY);
      return {
        x: Math.max(0, Math.min(WIDTH - 1, x)),
        y: Math.max(0, Math.min(HEIGHT - 1, y))
      };
    }

    function drawPixel(x, y, color) {
      if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT) return;
      pixels[y * WIDTH + x] = color;
    }

    function drawLine(x0, y0, x1, y1, color) {
      const dx = Math.abs(x1 - x0);
      const dy = Math.abs(y1 - y0);
      const sx = (x0 < x1) ? 1 : -1;
      const sy = (y0 < y1) ? 1 : -1;
      let err = dx - dy;

      while (true) {
        drawPixel(x0, y0, color);
        if (x0 === x1 && y0 === y1) break;
        const e2 = 2 * err;
        if (e2 > -dy) { err -= dy; x0 += sx; }
        if (e2 < dx) { err += dx; y0 += sy; }
      }
    }

    function floodFill(startX, startY, targetColor, fillColor) {
      if (targetColor === fillColor) return;
      if (pixels[startY * WIDTH + startX] !== targetColor) return;

      const queue = [[startX, startY]];
      const visited = new Uint8Array(WIDTH * HEIGHT);
      visited[startY * WIDTH + startX] = 1;

      while (queue.length > 0) {
        const [x, y] = queue.pop();
        pixels[y * WIDTH + x] = fillColor;

        const neighbors = [[x+1, y], [x-1, y], [x, y+1], [x, y-1]];
        for (const [nx, ny] of neighbors) {
          if (nx >= 0 && nx < WIDTH && ny >= 0 && ny < HEIGHT) {
            const idx = ny * WIDTH + nx;
            if (!visited[idx] && pixels[idx] === targetColor) {
              visited[idx] = 1;
              queue.push([nx, ny]);
            }
          }
        }
      }
    }

    // Pointer Events on Canvas Wrapper
    canvasWrapper.addEventListener('mousedown', (e) => {
      activeMouseButton = e.button;
      const color = (activeMouseButton === 2) ? secondaryColor : (currentTool === 'eraser' ? 1 : primaryColor);
      const pos = getCanvasPos(e);
      startX = pos.x;
      startY = pos.y;
      lastX = pos.x;
      lastY = pos.y;
      isDrawing = true;

      if (currentTool === 'picker') {
        const picked = pixels[pos.y * WIDTH + pos.x];
        if (activeMouseButton === 2) setSecondaryColor(picked);
        else setPrimaryColor(picked);
        isDrawing = false;
        return;
      }

      if (currentTool === 'bucket') {
        const targetColor = pixels[pos.y * WIDTH + pos.x];
        floodFill(pos.x, pos.y, targetColor, color);
        renderCanvas();
        updateHardwareStats();
        saveState();
        isDrawing = false;
        return;
      }

      if (currentTool === 'pencil' || currentTool === 'eraser') {
        drawPixel(pos.x, pos.y, color);
        renderCanvas();
      }
    });

    window.addEventListener('mousemove', (e) => {
      const pos = getCanvasPos(e);
      updateHUD(pos.x, pos.y);
      updateTileZoom(pos.x, pos.y);

      if (!isDrawing) return;

      const color = (activeMouseButton === 2) ? secondaryColor : (currentTool === 'eraser' ? 1 : primaryColor);

      if (currentTool === 'pencil' || currentTool === 'eraser') {
        drawLine(lastX, lastY, pos.x, pos.y, color);
        lastX = pos.x;
        lastY = pos.y;
        renderCanvas();
      } else if (currentTool === 'line' || currentTool === 'rect' || currentTool === 'fillrect') {
        // Live preview on overlay canvas
        renderOverlays();
        overlayCtx.strokeStyle = MSX_PALETTE[color].hex;
        overlayCtx.fillStyle = MSX_PALETTE[color].hex;
        overlayCtx.lineWidth = 1;

        if (currentTool === 'line') {
          overlayCtx.beginPath();
          overlayCtx.moveTo(startX + 0.5, startY + 0.5);
          overlayCtx.lineTo(pos.x + 0.5, pos.y + 0.5);
          overlayCtx.stroke();
        } else if (currentTool === 'rect') {
          const rx = Math.min(startX, pos.x);
          const ry = Math.min(startY, pos.y);
          const rw = Math.abs(pos.x - startX) + 1;
          const rh = Math.abs(pos.y - startY) + 1;
          overlayCtx.strokeRect(rx + 0.5, ry + 0.5, rw - 1, rh - 1);
        } else if (currentTool === 'fillrect') {
          const rx = Math.min(startX, pos.x);
          const ry = Math.min(startY, pos.y);
          const rw = Math.abs(pos.x - startX) + 1;
          const rh = Math.abs(pos.y - startY) + 1;
          overlayCtx.fillRect(rx, ry, rw, rh);
        }
      }
    });

    window.addEventListener('mouseup', (e) => {
      if (!isDrawing) return;
      isDrawing = false;
      const color = (activeMouseButton === 2) ? secondaryColor : (currentTool === 'eraser' ? 1 : primaryColor);
      const pos = getCanvasPos(e);

      if (currentTool === 'line') {
        drawLine(startX, startY, pos.x, pos.y, color);
      } else if (currentTool === 'rect') {
        const x0 = Math.min(startX, pos.x), x1 = Math.max(startX, pos.x);
        const y0 = Math.min(startY, pos.y), y1 = Math.max(startY, pos.y);
        for (let x = x0; x <= x1; x++) { drawPixel(x, y0, color); drawPixel(x, y1, color); }
        for (let y = y0; y <= y1; y++) { drawPixel(x0, y, color); drawPixel(x1, y, color); }
      } else if (currentTool === 'fillrect') {
        const x0 = Math.min(startX, pos.x), x1 = Math.max(startX, pos.x);
        const y0 = Math.min(startY, pos.y), y1 = Math.max(startY, pos.y);
        for (let y = y0; y <= y1; y++) {
          for (let x = x0; x <= x1; x++) {
            drawPixel(x, y, color);
          }
        }
      }

      renderCanvas();
      updateHardwareStats();
      saveState();
    });

    canvasWrapper.addEventListener('contextmenu', (e) => e.preventDefault());

    // HUD Update
    function updateHUD(x, y) {
      document.getElementById('hudCoord').textContent = `X: ${x}, Y: ${y}`;
      const tx = Math.floor(x / 8);
      const ty = Math.floor(y / 8);
      document.getElementById('hudTile').textContent = `Tile: (${tx}, ${ty})`;
      const zone = Math.floor(ty / 8);
      document.getElementById('hudZone').textContent = `Zone: ${zone}`;

      const lineColors = new Set();
      for (let dx = 0; dx < 8; dx++) {
        lineColors.add(pixels[y * WIDTH + tx * 8 + dx]);
      }
      const cList = Array.from(lineColors).join(', ');
      document.getElementById('hudLineColors').textContent = `Colors in line: [${cList}]`;
    }

    // Tile Zoom Inspector (8x8 tile under cursor)
    function updateTileZoom(px, py) {
      const tx = Math.floor(px / 8);
      const ty = Math.floor(py / 8);
      document.getElementById('inspectTileCoord').textContent = `Tile (${tx}, ${ty})`;

      tileZoomCtx.clearRect(0, 0, 96, 96);
      const scale = 96 / 8; // 12x

      let byteHtml = "";
      for (let dy = 0; dy < 8; dy++) {
        const y = ty * 8 + dy;
        const lineColors = [];
        for (let dx = 0; dx < 8; dx++) {
          const c = pixels[y * WIDTH + tx * 8 + dx];
          lineColors.push(c);
          tileZoomCtx.fillStyle = MSX_PALETTE[c].hex;
          tileZoomCtx.fillRect(dx * scale, dy * scale, scale, scale);
        }

        // Compute 1-byte pattern and 1-byte color attribute
        const cSet = Array.from(new Set(lineColors));
        let patByte = 0, colByte = 0x11;
        if (cSet.length === 1) {
          const fg = cSet[0];
          colByte = (fg << 4) | 1;
          patByte = (fg !== 1) ? 0xFF : 0x00;
        } else {
          const fg = (cSet[0] === 1) ? cSet[1] : cSet[0];
          const bg = (cSet[0] === 1) ? cSet[0] : cSet[1];
          colByte = (fg << 4) | bg;
          for (let dx = 0; dx < 8; dx++) {
            if (lineColors[dx] === fg) patByte |= (1 << (7 - dx));
          }
        }
        byteHtml += `<div>L${dy}: Pat=0x${patByte.toString(16).padStart(2,'0').toUpperCase()} Col=0x${colByte.toString(16).padStart(2,'0').toUpperCase()}</div>`;
      }
      document.getElementById('tileBytePreview').innerHTML = byteHtml;
    }

    // C Code Generation
    function generateCCode() {
      const zoneTiles = [];
      const zoneNames = [];

      for (let z = 0; z < 3; z++) {
        const tileDict = new Map();
        const tiles = [];
        const names = [];

        const emptyPat = "0000000000000000";
        const emptyCol = "1111111111111111";
        const emptyKey = emptyPat + emptyCol;
        tileDict.set(emptyKey, 0);
        tiles.push({ pat: new Uint8Array(8), col: new Uint8Array(8).fill(0x11) });

        for (let ty = z * 8; ty < (z + 1) * 8; ty++) {
          for (let tx = 0; tx < 32; tx++) {
            const patBytes = new Uint8Array(8);
            const colBytes = new Uint8Array(8);

            for (let dy = 0; dy < 8; dy++) {
              const y = ty * 8 + dy;
              const lineColors = [];
              for (let dx = 0; dx < 8; dx++) {
                lineColors.push(pixels[y * WIDTH + tx * 8 + dx]);
              }
              const cSet = Array.from(new Set(lineColors));
              let fg = 1, bg = 1, pat = 0;
              if (cSet.length === 1) {
                fg = cSet[0];
                bg = 1;
                pat = (fg !== 1) ? 0xFF : 0x00;
              } else {
                fg = (cSet[0] === 1) ? cSet[1] : cSet[0];
                bg = (cSet[0] === 1) ? cSet[0] : cSet[1];
                for (let dx = 0; dx < 8; dx++) {
                  if (lineColors[dx] === fg) pat |= (1 << (7 - dx));
                }
              }
              patBytes[dy] = pat;
              colBytes[dy] = ((fg & 0x0F) << 4) | (bg & 0x0F);
            }

            let key = "";
            for (let b of patBytes) key += b.toString(16).padStart(2, '0');
            for (let b of colBytes) key += b.toString(16).padStart(2, '0');

            if (!tileDict.has(key)) {
              tileDict.set(key, tiles.length);
              tiles.push({ pat: patBytes, col: colBytes });
            }
            names.push(tileDict.get(key));
          }
        }
        zoneTiles.push(tiles);
        zoneNames.push(names);
      }

      let c = "/* Auto-generated Steampunk ROBO-DOG Title Screen Data */\n";
      c += '#include "title_data.h"\n#include "../vdp.h"\n#include "../game.h"\n#include "../ui.h"\n\n';

      for (let z = 0; z < 3; z++) {
        const tiles = zoneTiles[z];
        const patList = [];
        const colList = [];
        for (let t of tiles) {
          for (let b of t.pat) patList.push(b);
          for (let b of t.col) colList.push(b);
        }

        c += `const uint8_t g_title_pat_zone${z}[${patList.length}] = {\n`;
        for (let i = 0; i < patList.length; i += 16) {
          c += "    " + patList.slice(i, i + 16).map(b => "0x" + b.toString(16).padStart(2, '0').toUpperCase()).join(", ") + ",\n";
        }
        c += "};\n\n";

        c += `const uint8_t g_title_col_zone${z}[${colList.length}] = {\n`;
        for (let i = 0; i < colList.length; i += 16) {
          c += "    " + colList.slice(i, i + 16).map(b => "0x" + b.toString(16).padStart(2, '0').toUpperCase()).join(", ") + ",\n";
        }
        c += "};\n\n";
      }

      const allNames = zoneNames[0].concat(zoneNames[1], zoneNames[2]);
      c += "const uint8_t g_title_name_table[768] = {\n";
      for (let r = 0; r < 24; r++) {
        c += "    " + allNames.slice(r * 32, (r + 1) * 32).map(b => "0x" + b.toString(16).padStart(2, '0').toUpperCase()).join(", ") + ",\n";
      }
      c += "};\n\n";

      c += `void title_show(void)
{
    /* Initialize VDP to SCREEN 2 */
    vdp_init_screen2();

    /* Write Zone 0 (rows 0-7) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x0000, g_title_pat_zone0, sizeof(g_title_pat_zone0));
    vdp_write_data(VRAM_COLOR_TABLE + 0x0000, g_title_col_zone0, sizeof(g_title_col_zone0));

    /* Write Zone 1 (rows 8-15) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x0800, g_title_pat_zone1, sizeof(g_title_pat_zone1));
    vdp_write_data(VRAM_COLOR_TABLE + 0x0800, g_title_col_zone1, sizeof(g_title_col_zone1));

    /* Write Zone 2 (rows 16-23) */
    vdp_write_data(VRAM_PATTERN_TABLE + 0x1000, g_title_pat_zone2, sizeof(g_title_pat_zone2));
    vdp_write_data(VRAM_COLOR_TABLE + 0x1000, g_title_col_zone2, sizeof(g_title_col_zone2));

    /* Set up Name Table */
    for (uint16_t i = 0; i < 768; ++i) {
        g_screen_buf[i] = g_title_name_table[i];
    }
    vdp_flush_screen();

    /* Hide all sprites */
    vdp_fill(VRAM_SPRITE_ATTR_TABLE, 208, 128);
}
`;
      return c;
    }

    function updateCCodePreview(zoneCounts) {
      const code = generateCCode();
      document.getElementById('cCodePreview').value = code;
    }

    // Apply to ROM & Rebuild
    async function applyToROM() {
      const cCode = generateCCode();
      showToast("ROMをビルド中...", "⏳");
      try {
        const res = await fetch('/api/save_title', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ c_code: cCode, pixels: Array.from(pixels) })
        });
        const data = await res.json();
        if (data.success) {
          showToast(`ROM再ビルド成功: ${data.rom_size} bytes!`, "🚀");
        } else {
          showToast(`ビルドエラー: ${data.error}`, "❌");
        }
      } catch (err) {
        // Fallback for standalone HTML file (not running via run_editor.py)
        downloadFile("title_data.c", cCode);
        showToast("title_data.c を保存しました (python3 tools/run_editor.py で自動ビルド)", "ℹ️");
      }
    }

    document.getElementById('btnApplyRom').addEventListener('click', applyToROM);

    // Copy C Code
    document.getElementById('btnCopyCCode').addEventListener('click', () => {
      const code = document.getElementById('cCodePreview').value;
      navigator.clipboard.writeText(code).then(() => {
        showToast("Cコードをクリップボードにコピーしました", "📋");
      });
    });

    document.getElementById('btnExportC').addEventListener('click', () => {
      const code = generateCCode();
      downloadFile("title_data.c", code);
      showToast("title_data.c をダウンロードしました", "📥");
    });

    // PNG Export (5x scale)
    document.getElementById('btnExportPNG').addEventListener('click', () => {
      const offscreen = document.createElement('canvas');
      offscreen.width = WIDTH * 5;
      offscreen.height = HEIGHT * 5;
      const ctx = offscreen.getContext('2d');
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(mainCanvas, 0, 0, offscreen.width, offscreen.height);
      const url = offscreen.toDataURL('image/png');
      const a = document.createElement('a');
      a.href = url;
      a.download = 'msx_title_screen_5x.png';
      a.click();
      showToast("PNG画像をダウンロードしました", "🖼️");
    });

    // Save / Load JSON
    document.getElementById('btnSaveJSON').addEventListener('click', () => {
      const jsonStr = JSON.stringify({
        width: WIDTH,
        height: HEIGHT,
        pixels: Array.from(pixels)
      });
      downloadFile("title_screen_project.json", jsonStr);
      showToast("プロジェクトJSONを保存しました", "💾");
    });

    document.getElementById('jsonInput').addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        try {
          const data = JSON.parse(ev.target.result);
          if (data.pixels && data.pixels.length === WIDTH * HEIGHT) {
            pixels = new Uint8Array(data.pixels);
            renderCanvas();
            updateHardwareStats();
            saveState();
            showToast("プロジェクトを読み込みました", "📂");
          }
        } catch (err) {
          showToast("JSONファイルの読み込みに失敗しました", "❌");
        }
      };
      reader.readAsText(file);
    });

    // Clear Screen
    document.getElementById('btnClearScreen').addEventListener('click', () => {
      if (confirm("画面全体を黒(色1)でクリアしますか？")) {
        pixels.fill(1);
        renderCanvas();
        updateHardwareStats();
        saveState();
        showToast("画面をクリアしました", "🧹");
      }
    });

    // Image Import & Quantization
    document.getElementById('fileInput').addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        const img = new Image();
        img.onload = () => {
          const tempCanvas = document.createElement('canvas');
          tempCanvas.width = WIDTH;
          tempCanvas.height = HEIGHT;
          const tempCtx = tempCanvas.getContext('2d');
          tempCtx.drawImage(img, 0, 0, WIDTH, HEIGHT);
          const imgData = tempCtx.getImageData(0, 0, WIDTH, HEIGHT).data;

          for (let i = 0; i < WIDTH * HEIGHT; i++) {
            const r = imgData[i * 4];
            const g = imgData[i * 4 + 1];
            const b = imgData[i * 4 + 2];
            // Find closest MSX color
            let bestC = 1, bestD = 1e9;
            for (let c = 1; c < 16; c++) {
              const pal = MSX_PALETTE[c].rgb;
              const d = (r-pal[0])**2 + (g-pal[1])**2 + (b-pal[2])**2;
              if (d < bestD) { bestD = d; bestC = c; }
            }
            pixels[i] = bestC;
          }
          autoResolveClashes();
          renderCanvas();
          updateHardwareStats();
          saveState();
          showToast("画像をインポートして変換しました", "🖼️");
        };
        img.src = ev.target.result;
      };
      reader.readAsDataURL(file);
    });

    // Helper: File Download
    function downloadFile(filename, content) {
      const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    }

    // Helper: Toast Notification
    function showToast(msg, icon = "✅") {
      const toast = document.getElementById('toast');
      document.getElementById('toastIcon').textContent = icon;
      document.getElementById('toastMsg').textContent = msg;
      toast.classList.remove('translate-y-20', 'opacity-0');
      clearTimeout(window._toastTimeout);
      window._toastTimeout = setTimeout(() => {
        toast.classList.add('translate-y-20', 'opacity-0');
      }, 3000);
    }

    // Keyboard Shortcuts
    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      if (e.ctrlKey || e.metaKey) {
        if (e.key === 'z') { e.preventDefault(); undo(); }
        else if (e.key === 'y') { e.preventDefault(); redo(); }
        else if (e.key === 's') { e.preventDefault(); applyToROM(); }
      } else {
        if (e.key === 'p' || e.key === 'P') document.querySelector('[data-tool="pencil"]').click();
        else if (e.key === 'l' || e.key === 'L') document.querySelector('[data-tool="line"]').click();
        else if (e.key === 'r' || e.key === 'R') document.querySelector('[data-tool="rect"]').click();
        else if (e.key === 'f' || e.key === 'F') document.querySelector('[data-tool="fillrect"]').click();
        else if (e.key === 'b' || e.key === 'B') document.querySelector('[data-tool="bucket"]').click();
        else if (e.key === 'i' || e.key === 'I') document.querySelector('[data-tool="picker"]').click();
        else if (e.key === 'e' || e.key === 'E') document.querySelector('[data-tool="eraser"]').click();
        else if (e.key === 'x' || e.key === 'X') document.getElementById('btnSwapColors').click();
      }
    });

    // Start App
    setZoom(3);
    setPrimaryColor(4); // Dark Blue
    setSecondaryColor(1); // Black
    loadInitialPixels();
  </script>
</body>
</html>
'''

full_html = html_template.replace("__HEX_PLACEHOLDER__", hex_pixels)

with open("tools/editor/index.html", "w") as f:
    f.write(full_html)

artifact_dir = "/Users/tk/.gemini/antigravity/brain/97be5b65-720a-4b85-83e5-ca1b50371a08"
with open(os.path.join(artifact_dir, "msx_title_editor.html"), "w") as f:
    f.write(full_html)

print("Created tools/editor/index.html and artifact msx_title_editor.html successfully!")
