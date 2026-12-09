#!/usr/bin/env python3
"""
Generate an MSX-MAGAZINE.com style HTML feature & strategy guide
with MSX1-faithful pixel-art stage maps, inline sprite SVGs, and real screenshot.
Output: ../docs/MSX_MAGAZINE_GUIDE.html
"""
import base64
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import gen_assets as ga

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


def rows_to_svg(rows, primary, secondary=None, size=36, border=True):
    rects = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in ("#", "2"):
                col = secondary if (ch == "2" and secondary) else primary
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{col}"/>')
    b_css = f"border:1.5px solid {primary};border-radius:3px;" if border else ""
    return (
        f'<svg viewBox="0 0 16 16" width="{size}" height="{size}" '
        f'style="background:#000;{b_css}shape-rendering:crispEdges;flex-shrink:0">'
        + "".join(rects)
        + "</svg>"
    )


def rows_to_symbol(sym_id, rows, primary, secondary=None):
    rects = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in ("#", "2"):
                col = secondary if (ch == "2" and secondary) else primary
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{col}"/>')
    return f'<symbol id="{sym_id}" viewBox="0 0 16 16">{"".join(rects)}</symbol>'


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
    ("Area 1: Persia", "#3be6f2"),   # MSX1 Cyan
    ("Area 2: Egypt", "#d4c154"),    # MSX1 Dark Yellow
    ("Area 3: China", "#c95bb9"),    # MSX1 Magenta
    ("Area 4: Japan", "#b83c34"),    # MSX1 Dark Red
    ("Area 5: Celtic", "#21b03b"),   # MSX1 Med Green
    ("FINAL: Arcadia", "#ffffff"),   # MSX1 White
]

STAGE_COMMENTS = {
    1: ("オールスター導入面", "全種ユニットとオーブ・穴・壁が勢揃い。基本の操作感と「未進化は正面盾に弾かれる」仕様をここで体感しよう。"),
    2: ("SWAPと跳躍の基本", "NOVA＋WOLFのみ。WOLFで中央オーブを踏みFENRIRへ進化、再行動のLEAPで中央壁を飛び越えて一気に仕留める。"),
    3: ("穴越しの貫通ブレス", "NOVA＋LIZARDのみ。穴14マスの盤面でLIZARDがオーブを踏みDRAGONへ進化、3マス貫通ブレスで一網打尽！"),
    4: ("初のダブルボス戦", "2体のREAPERと2個のオーブ。限られた6ターンで上下2ルートを同時に切り開くオーブ配分が攻略の鍵。"),
    5: ("GARGOYLEの正面盾", "GARGOYLEがREAPERの正面を守りに移動する。LIZARDの遠距離や上下の側面攻撃、進化突破を使い分けよう。"),
    6: ("GHOSTの壁すり抜け", "壁8枚の要塞を無視して迫る2体のGHOSTが厄介。HAWKの機動力で釣り出しつつWOLFの突破力を温存せよ。"),
    7: ("二重ガーゴイル防衛陣", "2体のGARGOYLEが壁と穴の奥で鉄壁ガード。2個のオーブを無駄なく使いPHOENIXやFENRIRで盾の裏を突く。"),
    8: ("形状壁13の城塞攻略", "C字型の形状壁に籠もるGARGOYLE＋REAPER。壁越しに届くLIZARD／DRAGONのブレスが最大の突破口になる！"),
    9: ("壁ゼロ・穴10の空中戦", "一転して壁なしの穴だらけマップ。HAWKが穴上空を自在に飛び、地上を塞ぐGOBLINとGHOSTを分断して討つ。"),
    10: ("高難度・形状壁要塞", "形状壁11＋GARGOYLE×2＋GHOSTの重厚陣形。PHOENIXの壁越えとDRAGONの壁越し貫通を噛み合わせよう。"),
    11: ("最終前哨・2体ボス決戦", "オーブ2個を巡る総力戦。WOLFとHAWKをフル回転させ、PAR 6以内に2体のREAPERを同時に追い詰めろ。"),
    12: ("GRAND FINALE", "C字要塞＋穴3＋全種敵に、味方4種と唯一のオーブ1個で挑む総決算。誰を進化させ誰で盾を剥がすか、すべてを出し切れ！"),
}

ALLY_SYM = {
    1: ("spr-nova", "#21c842"),
    2: ("spr-wolf", "#3be6f2"),
    3: ("spr-hawk", "#5465ff"),
    4: ("spr-lizard", "#c95bb9"),
    5: ("spr-fenrir", "#3be6f2"),
    6: ("spr-phoenix", "#5465ff"),
    7: ("spr-dragon", "#c95bb9"),
}
ENEMY_SYM = {8: "goblin", 9: "reaper", 10: "ghost", 11: "gargoyle"}


def slim_wall_svg(ch):
    """Draw MSX1-style wall/slim-wall tile on 16x16 viewBox."""
    c = "#c4c8d0"
    if ch == "#":
        return (
            f'<rect x="1" y="1" width="14" height="14" fill="#3a3f4a" stroke="{c}" stroke-width="1.2"/>'
            f'<line x1="1" y1="6" x2="15" y2="6" stroke="{c}" stroke-width="0.9"/>'
            f'<line x1="1" y1="11" x2="15" y2="11" stroke="{c}" stroke-width="0.9"/>'
            f'<line x1="8" y1="1" x2="8" y2="6" stroke="{c}" stroke-width="0.9"/>'
            f'<line x1="4" y1="6" x2="4" y2="11" stroke="{c}" stroke-width="0.9"/>'
            f'<line x1="11" y1="6" x2="11" y2="11" stroke="{c}" stroke-width="0.9"/>'
        )
    parts = []
    if ch == "-":
        parts.append(f'<rect x="0" y="6" width="16" height="4" fill="{c}"/>')
    elif ch == "L":
        parts.append(f'<rect x="6" y="0" width="4" height="10" fill="{c}"/><rect x="6" y="6" width="10" height="4" fill="{c}"/>')
    elif ch == "J":
        parts.append(f'<rect x="6" y="0" width="4" height="10" fill="{c}"/><rect x="0" y="6" width="10" height="4" fill="{c}"/>')
    elif ch == "r":
        parts.append(f'<rect x="6" y="6" width="4" height="10" fill="{c}"/><rect x="6" y="6" width="10" height="4" fill="{c}"/>')
    elif ch == "7":
        parts.append(f'<rect x="6" y="6" width="4" height="10" fill="{c}"/><rect x="0" y="6" width="10" height="4" fill="{c}"/>')
    return "".join(parts)


def render_stage_map(st):
    area_idx = 5 if st["num"] >= 11 else (st["num"] - 1) // 2
    area_name, enemy_col = AREA_META[area_idx]
    orb_set = set(st["orbs"])
    unit_map = {(ux, uy): (u, t) for u, t, ux, uy in st["units"]}

    tile_svgs = []
    for y in range(5):
        for x in range(9):
            ch = st["rows"][y][x]
            tx, ty = x * 18, y * 18
            # Base MSX1 floor cell
            cell = [f'<rect x="{tx}" y="{ty}" width="18" height="18" fill="#000" stroke="#525866" stroke-width="0.6"/>']
            if ch == "O":
                # Concentric MSX1 blue pit rings
                cell.append(
                    f'<rect x="{tx+2}" y="{ty+2}" width="14" height="14" fill="#060d24" stroke="#2448c8" stroke-width="1.2"/>'
                    f'<rect x="{tx+5}" y="{ty+5}" width="8" height="8" fill="none" stroke="#2448c8" stroke-width="1"/>'
                )
            elif ch in ("#", "-", "L", "J", "r", "7"):
                cell.append(f'<svg x="{tx+1}" y="{ty+1}" width="16" height="16" viewBox="0 0 16 16">{slim_wall_svg(ch)}</svg>')
            if (x, y) in orb_set:
                cell.append(f'<use href="#spr-orb" x="{tx+2}" y="{ty+2}" width="14" height="14"/>')
            if (x, y) in unit_map:
                u, t = unit_map[(x, y)]
                if t == 0:
                    sym, ucol = ALLY_SYM[u]
                    cell.append(
                        f'<rect x="{tx+1}" y="{ty+1}" width="16" height="16" fill="#000" stroke="{ucol}" stroke-width="1.1"/>'
                        f'<use href="#{sym}" x="{tx+2}" y="{ty+2}" width="14" height="14"/>'
                    )
                else:
                    sym = f"spr-{ENEMY_SYM[u]}-{area_idx}"
                    cell.append(
                        f'<rect x="{tx+1}" y="{ty+1}" width="16" height="16" fill="#000" stroke="{enemy_col}" stroke-width="1.1"/>'
                        f'<use href="#{sym}" x="{tx+2}" y="{ty+2}" width="14" height="14"/>'
                    )
            tile_svgs.append("".join(cell))

    title, comment = STAGE_COMMENTS[st["num"]]
    board_svg = (
        f'<svg viewBox="0 0 162 90" width="180" height="100" '
        f'style="background:#000;border:2px solid #94a3b8;shape-rendering:crispEdges;flex-shrink:0">'
        + "".join(tile_svgs)
        + "</svg>"
    )
    return f"""
    <div class="stage-card">
      <div class="stage-head">
        <span class="stg-num">STAGE {st["num"]:02d}</span>
        <span class="stg-area" style="color:{enemy_col}">{area_name}</span>
        <span class="stg-par">PAR {st["par"]}</span>
      </div>
      <div class="stage-body">
        {board_svg}
        <div class="stage-text">
          <div class="stg-title">■ {title}</div>
          <p>{comment}</p>
        </div>
      </div>
    </div>"""


def main():
    sd = ga.load_sprites()
    us, bs = sd["UNIT_SPRITES"], sd["BUST_SPRITES"]
    stages = parse_12_stages()

    def spr_rows(key):
        return bs[key]["frames"][0] if key in bs else us[key]["frames"][0]

    def icon(key, c1, c2=None, size=36):
        return rows_to_svg(spr_rows(key), c1, c2, size)

    # Shared <symbol> sprite bank for MSX1-faithful stage maps
    symbols = [
        rows_to_symbol("spr-orb", ORB_PIXELS, "#facc15"),
        rows_to_symbol("spr-nova", spr_rows("summoner"), "#21c842", "#facc15"),
        rows_to_symbol("spr-wolf", spr_rows("wolf"), "#3be6f2"),
        rows_to_symbol("spr-fenrir", spr_rows("fenrir"), "#3be6f2"),
        rows_to_symbol("spr-hawk", spr_rows("griffon"), "#5465ff"),
        rows_to_symbol("spr-phoenix", spr_rows("pegasus"), "#5465ff"),
        rows_to_symbol("spr-lizard", spr_rows("basilisk"), "#c95bb9"),
        rows_to_symbol("spr-dragon", spr_rows("hydra"), "#c95bb9"),
    ]
    for a_idx, (_, ecol) in enumerate(AREA_META):
        symbols.append(rows_to_symbol(f"spr-goblin-{a_idx}", us["imp"]["frames"][0], ecol))
        symbols.append(rows_to_symbol(f"spr-ghost-{a_idx}", us["ghost"]["frames"][0], ecol))
        symbols.append(rows_to_symbol(f"spr-gargoyle-{a_idx}", us["gargoyle"]["frames"][0], ecol))
        symbols.append(rows_to_symbol(f"spr-reaper-{a_idx}", us["guardian"]["frames"][0], ecol))

    stage_cards_html = "\n".join(render_stage_map(st) for st in stages)
    scr_path = os.path.join(os.path.dirname(__file__), "stage01_msx.png")
    scr_b64 = base64.b64encode(open(scr_path, "rb").read()).decode("ascii")

    html_doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>MSX-MAGAZINE.com 特集：ADVENTURES OF NOVA: ARCADIA RUINS 完全攻略ガイド</title>
<style>
  @page {{ size: A4; margin: 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 20px; background: #e8ecf1; color: #18202c;
    font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", "Meiryo", sans-serif;
    line-height: 1.55; font-size: 13px;
  }}
  .page {{
    max-width: 1020px; margin: 0 auto; background: #fff;
    box-shadow: 0 6px 28px rgba(0,0,0,0.12); padding: 26px 30px; border-radius: 4px;
  }}
  .mag-header {{
    border-top: 5px solid #0f172a; border-bottom: 3px solid #16a34a;
    padding: 10px 0 12px; margin-bottom: 18px;
    display: flex; justify-content: space-between; align-items: flex-end; gap: 16px;
  }}
  .mag-kicker {{
    display: inline-block; background: #dc2626; color: #fff; font-weight: 800;
    font-size: 11px; padding: 2px 8px; letter-spacing: 0.08em; margin-bottom: 6px;
  }}
  .mag-title {{ font-size: 23px; font-weight: 900; margin: 0; color: #0f172a; letter-spacing: -0.02em; }}
  .mag-sub {{ font-size: 12.5px; color: #475569; margin: 4px 0 0; font-weight: 600; }}
  .mag-meta {{ text-align: right; font-size: 11px; color: #475569; white-space: nowrap; }}
  .lead-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18px; margin-bottom: 18px; }}
  .lead-box {{
    background: #f8fafc; border-left: 4px solid #16a34a; padding: 12px 14px;
    font-size: 13px;
  }}
  .screen-box {{
    background: #0b0e14; color: #e2e8f0; padding: 10px; border-radius: 4px;
    text-align: center; border: 1px solid #334155;
  }}
  .screen-box img {{ width: 100%; max-width: 340px; image-rendering: pixelated; border: 1px solid #475569; }}
  .screen-cap {{ font-size: 11px; color: #94a3b8; margin-top: 5px; }}
  h2 {{
    background: #0f172a; color: #fde047; font-size: 14px; padding: 5px 10px;
    margin: 18px 0 10px; letter-spacing: 0.04em; border-left: 5px solid #16a34a;
  }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .box {{ border: 1px solid #cbd5e1; border-radius: 4px; padding: 10px 12px; background: #fcfdff; }}
  .box h3 {{ margin: 0 0 6px; font-size: 13px; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; }}
  th {{ background: #f1f5f9; font-weight: 800; }}
  .unit-pair {{
    display: grid; grid-template-columns: 1fr 22px 1fr; align-items: center; gap: 6px;
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 7px 9px; margin-bottom: 7px;
  }}
  .u-item {{ display: flex; align-items: center; gap: 8px; }}
  .u-name {{ font-weight: 800; font-size: 12.5px; color: #0f172a; }}
  .u-desc {{ font-size: 11.5px; color: #334155; }}
  .arrow {{ text-align: center; font-weight: 900; color: #ca8a04; font-size: 15px; }}
  .enemy-row {{ display: flex; align-items: center; gap: 10px; padding: 6px 0; border-bottom: 1px dashed #e2e8f0; }}
  .enemy-row:last-child {{ border-bottom: none; }}
  .stages-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .stage-card {{ border: 1px solid #cbd5e1; border-radius: 4px; overflow: hidden; background: #fff; break-inside: avoid; }}
  .stage-head {{
    background: #1e293b; color: #f8fafc; padding: 4px 8px; font-size: 11.5px;
    display: flex; justify-content: space-between; align-items: center; font-weight: 800;
  }}
  .stg-par {{ background: #fde047; color: #0f172a; padding: 1px 6px; border-radius: 3px; font-size: 10.5px; }}
  .stage-body {{ display: flex; gap: 10px; padding: 8px; align-items: flex-start; }}
  .stage-text {{ font-size: 11.5px; }}
  .stg-title {{ font-weight: 800; color: #0f172a; margin-bottom: 3px; }}
  .stage-text p {{ margin: 0; color: #334155; }}
  .column-box {{
    background: #fffbeb; border: 2px solid #f59e0b; border-radius: 4px; padding: 12px 14px; margin-top: 16px;
  }}
  .column-box h3 {{ margin: 0 0 6px; color: #92400e; font-size: 14px; }}
  .footer {{ text-align: center; font-size: 11px; color: #64748b; margin-top: 18px; border-top: 1px solid #cbd5e1; padding-top: 8px; }}
  @media print {{
    body {{ background: #fff; padding: 0; }}
    .page {{ box-shadow: none; padding: 0; max-width: none; }}
  }}
</style>
</head>
<body>
<svg style="display:none"><defs>{"".join(symbols)}</defs></svg>
<div class="page">
  <div class="mag-header">
    <div>
      <div class="mag-kicker">MSX-MAGAZINE.com SPECIAL FEATURE &amp; STRATEGY GUIDE</div>
      <h1 class="mag-title">ADVENTURES OF NOVA: ARCADIA RUINS</h1>
      <div class="mag-sub">MSXdev2026 参戦！ 16KB RAM / 32KB ROM で挑む「非対称・詰め将棋タクティクス」厳選12面完全攻略</div>
    </div>
    <div class="mag-meta">
      <strong>対応機種:</strong> MSX1 / MSX2 (16KB RAM)<br>
      <strong>媒体:</strong> 32KB ROM (arcadia.rom)<br>
      <strong>作・構成:</strong> TAK.H / MSX-MAGAZINE.com
    </div>
  </div>

  <div class="lead-grid">
    <div class="lead-box">
      <strong>■ 9×5マスの極小盤面に凝縮された、運要素ゼロの詰め将棋！</strong><br>
      かつて平和だった楽園アルカディアは、死神 <strong>REAPER</strong> と魔物の軍勢に奪われた。若き召喚士 <strong>NOVA</strong> は、位置入れ替えの杖（<code>SWAP</code>）と3体の召喚獣を率い、黄色オーブの進化と地形を駆使して厳選12面（2面×5エリア＋FINAL 2面）の奪還に挑む。<br>
      敵はすべて完全決定論AIで1ターンに1マス移動。しかも <strong>REAPER</strong> と <strong>GARGOYLE</strong> は未進化の正面攻撃を弾くため、「進化のタイミング」「控え手」「位置入れ替え」を読み切る往年のMSXらしい熱い思考戦が楽しめる！
    </div>
    <div class="screen-box">
      <img src="data:image/png;base64,{scr_b64}" alt="MSX1 Stage 01 Real Screenshot">
      <div class="screen-cap">▲ MSX1実機画面（Stage 01）。全味方・全敵・黄色オーブが揃う導入面。</div>
    </div>
  </div>

  <h2>1. 基本操作（キーボード）＆ 2つの難易度モード</h2>
  <div class="two-col">
    <div class="box">
      <h3>キーボード操作</h3>
      <ul style="margin:0;padding-left:18px;font-size:12px">
        <li><strong>タイトル画面</strong>: <code>↑↓</code> で STAGE (01〜12) / MODE 選択、<code>←→</code> で変更、<code>SPACE / ENTER</code> で開始。</li>
        <li><strong>カーソル移動</strong>: 方向キーで 9×5 の盤面を移動。</li>
        <li><strong>決定</strong>: <code>SPACE / Z</code> で味方選択 → 水色マスへ移動 ／ 赤マスへ攻撃。</li>
        <li><strong>ESC メニュー</strong>: <code>SWAP</code>（ノヴァと隣接味方/オーブ入替・1ターン1回）／ <code>WAIT</code> ／ <code>CANCEL</code> ／ <code>END TRN</code> ／ <code>RESET</code>。</li>
      </ul>
    </div>
    <div class="box">
      <h3>EASY / HARD 徹底比較</h3>
      <table>
        <tr><th>ルール項目</th><th>EASY MODE</th><th>HARD MODE</th></tr>
        <tr><td><strong>PAR（目標ターン）超過</strong></td><td>継続可能（OVER PAR）</td><td><strong>即ゲームオーバー</strong>（TIME UP!）</td></tr>
        <tr><td><strong>進化ユニットの被弾</strong></td><td>退化して生存（NORMALへ）</td><td><strong>一撃で撃破</strong></td></tr>
        <tr><td><strong>敵の危険マス表示</strong></td><td>赤ドットで警告表示あり</td><td><strong>警告表示なし</strong></td></tr>
      </table>
    </div>
  </div>

  <h2>2. 味方ユニット進化カタログ ＆ 敵AIデータ</h2>
  <div class="two-col">
    <div class="box">
      <h3>味方ユニット（黄色オーブで [EVOLVED] へ進化＋即再行動！）</h3>
      <div class="u-item" style="margin-bottom:8px;padding:6px 8px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:4px">
        {icon("summoner", "#21c842", "#facc15", 34)}
        <div>
          <div class="u-name">NOVA [Leader] <span style="font-weight:400;font-size:11.5px">(Move 2 / 攻撃不可)</span></div>
          <div class="u-desc">隣接する味方・オーブと位置入替 <strong>SWAP</strong>（1ターン1回）。倒されると即敗北。</div>
        </div>
      </div>
      <div class="unit-pair">
        <div class="u-item">{icon("wolf", "#3be6f2")}<div><div class="u-name">WOLF [NORMAL]</div><div class="u-desc">Move 3 / 近接1マス</div></div></div>
        <div class="arrow">➔</div>
        <div class="u-item">{icon("fenrir", "#3be6f2")}<div><div class="u-name">FENRIR [EVOLVED]</div><div class="u-desc">Move 4 / 壁・穴・味方を1マス跳躍</div></div></div>
      </div>
      <div class="unit-pair">
        <div class="u-item">{icon("griffon", "#5465ff")}<div><div class="u-name">HAWK [NORMAL]</div><div class="u-desc">Move 3 / 穴(O)上を通過・着地</div></div></div>
        <div class="arrow">➔</div>
        <div class="u-item">{icon("pegasus", "#5465ff")}<div><div class="u-name">PHOENIX [EVOLVED]</div><div class="u-desc">Move 3 / 穴＋壁の上空を通過可</div></div></div>
      </div>
      <div class="unit-pair" style="margin-bottom:0">
        <div class="u-item">{icon("basilisk", "#c95bb9")}<div><div class="u-name">LIZARD [NORMAL]</div><div class="u-desc">Move 2 / 前方(+X)ブレス2</div></div></div>
        <div class="arrow">➔</div>
        <div class="u-item">{icon("hydra", "#c95bb9")}<div><div class="u-name">DRAGON [EVOLVED]</div><div class="u-desc">Move 2 / 横一列3マス貫通ブレス</div></div></div>
      </div>
    </div>

    <div class="box">
      <h3>敵ユニット（全種 1ターンに1マス行動）</h3>
      <div class="enemy-row">
        {icon("guardian", "#ffffff", None, 34)}
        <div><div class="u-name" style="color:#b91c1c">REAPER [BOSS]</div>
        <div class="u-desc"><strong>未進化の正面(+X)攻撃をブロック！</strong>玉座から動かず隣接した味方のみ反撃。</div></div>
      </div>
      <div class="enemy-row">
        {icon("gargoyle", "#ef4444", None, 34)}
        <div><div class="u-name" style="color:#b91c1c">GARGOYLE [ENEMY]</div>
        <div class="u-desc"><strong>未進化の正面(+X)攻撃をブロック！</strong>隣接攻撃、それ以外は REAPER 正面へ移動し盾になる。</div></div>
      </div>
      <div class="enemy-row">
        {icon("imp", "#ef4444", None, 34)}
        <div><div class="u-name" style="color:#b91c1c">GOBLIN [ENEMY]</div>
        <div class="u-desc">壁と穴を避けながら最寄りの味方へ1マス前進。隣接すれば攻撃。</div></div>
      </div>
      <div class="enemy-row">
        {icon("ghost", "#ef4444", None, 34)}
        <div><div class="u-name" style="color:#b91c1c">GHOST [ENEMY]</div>
        <div class="u-desc"><strong>壁・穴をすり抜けて</strong>最寄りの味方へ1マス前進。壁要塞の背後に回り込む難敵。</div></div>
      </div>
    </div>
  </div>

  <h2>3. 【完全攻略】厳選12面（2×5＋2）実機準拠マップ付きガイド</h2>
  <div class="stages-grid">
    {stage_cards_html}
  </div>

  <div class="column-box">
    <h3>◆ 編集部コラム：詰め将棋の鉄則「控え手」と「射線空け」</h3>
    <ol style="margin:0;padding-left:20px;font-size:12.5px">
      <li><strong>未進化でボスの正面1マスに突っ込まない：</strong>正面盾に弾かれたあと反撃で落とされるのが最大の敗因。距離2で待つ「控え手」で陣形を崩そう。</li>
      <li><strong>ドラゴンの横一列（射線）を味方で塞がない：</strong>貫通ブレスは味方の後ろからでも撃てるが、同じ行に味方が立つと進路を妨げる。1行上下へ逃がす意識が重要。</li>
      <li><strong>L字壁の砦へ NOVA を SWAP 避難：</strong>足の速い WOLF や HAWK を先に壁の窪みへ入れ、NOVA と入れ替えて安全地帯を作る手筋は後半で絶大な威力を発揮する。</li>
    </ol>
  </div>

  <div class="footer">
    ADVENTURES OF NOVA: ARCADIA RUINS — MSX-MAGAZINE.com Feature &amp; Strategy Guide  |  (C) 2022,2026 MSX-MAGAZINE.com
  </div>
</div>
</body>
</html>
"""
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "MSX_MAGAZINE_GUIDE.html"))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"Generated {out_path} ({len(stages)} MSX1-faithful stage maps)")


if __name__ == "__main__":
    main()
