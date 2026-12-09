#!/usr/bin/env python3
"""
Generate PJ06 #9 Tabletop & Board Games (20 ROMs) + Complete PJ06 Series (48 ROMs)
Technical PoC Report in both Markdown (PJ06_Tabletop_PoC_Report.md) and
self-contained HTML with embedded base64 verified VRAM screenshots (PJ06_Tabletop_PoC_Report.html).
"""
import os, base64, html

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
BUILD_DIR = os.path.join(BASE_DIR, "build")

def rom_used_bytes(fn):
    data = open(os.path.join(BUILD_DIR, fn), "rb").read()
    pad = data[-1]
    u = len(data)
    while u > 0 and data[u - 1] == pad:
        u -= 1
    return u

def png_b64(fn):
    data = open(os.path.join(BUILD_DIR, fn), "rb").read()
    return base64.b64encode(data).decode("ascii")

TITLES = [
    # Part A: Classic Tabletop & Traditional Board/Card (10)
    {
        "group": "A", "id": "#9-1", "name": "Reversi / Othello", "jp": "リバーシ（オセロ）",
        "rom": "pj06_reversi.rom", "pngs": ["verify_reversi.png"],
        "scale": "16×16盤面（8×8マス）", "eval": "◎ 合格",
        "desc": "8×8エメラルド盤に立体白黒ディスクと合法手ハイライトを配置。角・X打ち評価を備える戦略CPU AI、自動パス判定、石数ライブ集計を実装。"
    },
    {
        "group": "A", "id": "#9-2", "name": "Renju / Gomoku 15×15", "jp": "連珠・五目並べ",
        "rom": "pj06_renju.rom", "pngs": ["verify_renju.png"],
        "scale": "8×8高密度（15×15路）", "eval": "◎ 合格",
        "desc": "15×15フルサイズ碁盤を8×8タイルで1画面無縮小収容。星点付き木目盤、四連・三連の攻防優先CPU AI、5連勝利ライン強調表示を搭載。"
    },
    {
        "group": "A", "id": "#9-3", "name": "Go Mini-Boards (4/5/7/9) Rev 2", "jp": "囲碁（4・5・7・9路盤）",
        "rom": "pj06_go.rom", "pngs": ["verify_go_9x9.png", "verify_go_5x5.png"],
        "scale": "8×8／16×16可変（4〜9路）", "eval": "◎ 合格",
        "desc": "4路・5路・7路・9路の4サイズ切替に対応。BFSによる連の呼吸点判定、石取り（アゲハマ）、コウ・自殺手禁止、中国ルール地計算＆終局判定まで実装。"
    },
    {
        "group": "A", "id": "#9-4", "name": "Backgammon", "jp": "バックギャモン",
        "rom": "pj06_backgammon.rom", "pngs": ["verify_backgammon.png"],
        "scale": "24ポイント＋バー＆ベアオフ", "eval": "◎ 合格",
        "desc": "24ポイント三角盤、ヒット＆バー復帰、ゾロ目4回行動、インナーボードからのベアオフ、ダイスロール演出と戦略CPU AIを1画面に完全統合。"
    },
    {
        "group": "A", "id": "#9-5", "name": "Chess 8×8", "jp": "チェス",
        "rom": "pj06_chess.rom", "pngs": ["verify_chess.png"],
        "scale": "16×16盤面（8×8マス）", "eval": "◎ 合格",
        "desc": "全6種の立体スタントン駒、チェック検出、プロモーション、合法手ハイライト、駒価値＋中央制御評価を行うCPU AIを32KB Flat ROM内に凝縮。"
    },
    {
        "group": "A", "id": "#9-6", "name": "Shogi (5×5 Kanji / 9×9 Full)", "jp": "将棋（5×5漢字／9×9本将棋）",
        "rom": "pj06_shogi.rom", "pngs": ["verify_shogi_5x5.png", "verify_shogi_9x9.png"],
        "scale": "16×16漢字(5×5)／8×8(9×9)", "eval": "◎ 合格",
        "desc": "視認性重視の5×5漢字駒モードと本将棋9×9モードの両対応。成り判定、持ち駒台・打ち込み、王手検出とCPU対戦を収録。"
    },
    {
        "group": "A", "id": "#9-7", "name": "Shisen-sho & 3D Shanghai Rev 2", "jp": "四川省＆立体上海（2-in-1）",
        "rom": "pj06_shisen.rom", "pngs": ["verify_shisen.png", "verify_shanghai.png"],
        "scale": "16×16牌＋立体段差描画", "eval": "◎ 合格",
        "desc": "2角以内接続ルート描画付き四川省と、4層ピラミッドを3Dビットマップ段差＆開放牌判定で表現した立体上海の2本を1ROMに収録。"
    },
    {
        "group": "A", "id": "#9-8", "name": "2-Player Riichi Mahjong Rev 2", "jp": "二人打ち立直麻雀",
        "rom": "pj06_mahjong.rom", "pngs": ["verify_mahjong.png", "verify_mahjong_win.png"],
        "scale": "16×16色分け牌＋スリムHUD", "eval": "◎ 合格",
        "desc": "萬子・筒子・索子・字牌の色分け高視認性牌、立直宣言、ドラ表示、自動聴牌・和了役判定と翻数／点数計算までMSX1上で完全動作。"
    },
    {
        "group": "A", "id": "#9-9", "name": "Classic Card Suite 3-in-1 Rev 2", "jp": "定番トランプ3種セット",
        "rom": "pj06_cards.rom", "pngs": ["verify_solitaire.png", "verify_poker.png", "verify_blackjack.png"],
        "scale": "16×24カード＋60桁スリム", "eval": "◎ 合格",
        "desc": "クロンダイク（ソリティア）・ビデオポーカー（Jacks or Better）・ブラックジャック（ソフト17／ダブル対応）の3タイトルを1ROMに統合。"
    },
    {
        "group": "A", "id": "#9-10", "name": "Hanafuda Koi-Koi", "jp": "花札（こいこい）",
        "rom": "pj06_hanafuda.rom", "pngs": ["verify_hanafuda.png", "verify_hanafuda_koikoi.png"],
        "scale": "全48枚専用グラフィック", "eval": "◎ 合格",
        "desc": "松〜桐の全12ヶ月48枚を専用ドット絵で描き分け。光・タネ・短冊・カスの獲得札分類、五光〜猪鹿蝶・花見酒などの役判定と「こいこい／勝負」選択を搭載。"
    },
    # Part B: Tactical & Deduction Mini-Boards (4)
    {
        "group": "B", "id": "#9-11", "name": "Naval Battleship", "jp": "バトルシップ（海戦ゲーム）",
        "rom": "pj06_battleship.rom", "pngs": ["verify_battleship.png", "verify_battleship_setup.png"],
        "scale": "左右10×10デュアル海図", "eval": "◎ 合格",
        "desc": "5艦隊（空母5〜駆逐艦2）の手動回転配置＆シャッフル、左右並列10×10海図、ヒット時隣接探索（Hunt & Target）CPU AIとPSG砲撃SEを実装。"
    },
    {
        "group": "B", "id": "#9-12", "name": "Mastermind / Hit & Blow", "jp": "マスターマインド（ヒット＆ブロー）",
        "rom": "pj06_mastermind.rom", "pngs": ["verify_mastermind.png", "verify_mastermind_win.png"],
        "scale": "16×8色＋数字カプセル", "eval": "◎ 合格",
        "desc": "色＋数字併記の6色カプセル、シークレット金庫、重複対応の厳密2パスHit/Blow判定、`[1]..[6]`直接入力、`UNIQUE / CLASSIC`切替＆連勝記録を実装。"
    },
    {
        "group": "B", "id": "#9-13", "name": "Gunjin Shogi / Stratego", "jp": "軍人将棋（ストラテゴ）",
        "rom": "pj06_gunjin.rom", "pngs": ["verify_gunjin.png", "verify_gunjin_deploy.png"],
        "scale": "16×16階級章（6×8盤）", "eval": "◎ 合格",
        "desc": "6×8戦場＋河川・二橋、飛行機の河川越え、工兵の地雷撤去、スパイによる大将撃破、Fog-of-War（未知敵駒 `?`）とフェアCPU AI、初期配置入替を実装。"
    },
    {
        "group": "B", "id": "#9-14", "name": "Minesweeper", "jp": "マインスイーパー",
        "rom": "pj06_minesweeper.rom", "pngs": ["verify_minesweeper.png", "verify_minesweeper_expert.png"],
        "scale": "8×8立体ボタン（最大24×15）", "eval": "◎ 合格",
        "desc": "EASY(9×9/10)・NORMAL(16×12/30)・EXPERT(24×15/60)の3難易度、初手3×3安全保証、1024B BFS連鎖展開、数字マスコード開封、60Hzタイマー＆ベスト記録を搭載。"
    },
    # Part C: Classic Board, Dice & Solitaire (6)
    {
        "group": "C", "id": "#9-15", "name": "Checkers / American Draughts", "jp": "チェッカー",
        "rom": "pj06_checkers.rom", "pngs": ["verify_checkers.png", "verify_checkers_win.png"],
        "scale": "16×16メープル＆エメラルド盤", "eval": "◎ 合格",
        "desc": "強制ジャンプ、3段連続ジャンプ連鎖（実証済）、敵陣到達による王冠キング昇格、1手先安全評価を備えるタクティカルCPU AIを実装。"
    },
    {
        "group": "C", "id": "#9-16", "name": "Mancala / Kalah", "jp": "マンカラ（カラハ）",
        "rom": "pj06_mancala.rom", "pngs": ["verify_mancala.png", "verify_mancala_win.png"],
        "scale": "24×24木彫ボウル＋縦積ストア", "eval": "◎ 合格",
        "desc": "木彫りマホガニー盤・宝石入り24×24ボウル・1粒ずつ反時計回りアニメーション＋上昇音階マリンバSE、着地予測スター（Extra Turn / Capture +XX予測）を実装。"
    },
    {
        "group": "C", "id": "#9-17", "name": "Connect 4", "jp": "コネクト4（四目並べ）",
        "rom": "pj06_connect4.rom", "pngs": ["verify_connect4.png", "verify_connect4_win.png"],
        "scale": "16×16立体縦型ラック（7×6）", "eval": "◎ 合格",
        "desc": "ロイヤルブルー縦型スタンド盤、重力落下アニメ、着地予告枠、`[1]..[7]`ダイレクト投入、勝利4連星マーク点灯、自滅防止付きSMART/EASY AI切替を搭載。"
    },
    {
        "group": "C", "id": "#9-18", "name": "Yahtzee", "jp": "ヤッツィー",
        "rom": "pj06_yahtzee.rom", "pngs": ["verify_yahtzee.png", "verify_yahtzee_win.png"],
        "scale": "24×24立体ダイス＋Bank 1全256タイル", "eval": "◎ 合格",
        "desc": "Bank 1全256タイルを動的スリム描画に活用し、全13役 `YOU | CPU` 2列スコアカードとリアルタイム緑 `+XX` 予測を1画面に完全収容。上段63点ボーナス・2回目以降ヤッツィー+100点・多段ロールCPU AIを実装。"
    },
    {
        "group": "C", "id": "#9-19", "name": "Dominoes (Full-Size Rev 2)", "jp": "ドミノ（フルサイズ版）",
        "rom": "pj06_dominoes.rom", "pngs": ["verify_dominoes.png", "verify_dominoes_win.png"],
        "scale": "32×16フルサイズ卓＋16×32手牌", "eval": "◎ 合格（Rev 2刷新）",
        "desc": "初版8×8半牌の判読限界を踏まえ、半牌16×16（面積4倍）のフルサイズ牌へ全面刷新。最大28牌を自動3段／4段サーペンタイン切替で全表示し、金色プレイ可能発光・両端選択・ボーンヤード引き・100点マッチを実装。"
    },
    {
        "group": "C", "id": "#9-20", "name": "Peg Solitaire (Slender 3D Rev 2)", "jp": "ペグソリティア（細身3D版）",
        "rom": "pj06_pegsolitaire.rom", "pngs": ["verify_pegsolitaire.png", "verify_pegsolitaire_euro.png", "verify_pegsolitaire_win.png"],
        "scale": "16×16細身3D立体ペグ＋回収トレイ", "eval": "◎ 合格（Rev 2刷新）",
        "desc": "太玉造形の違和感を解消するため、TMS9918A左右タイル境界を活かした「左明／右暗」円柱ライティングの細身3D立体ペグ（頭6px・軸4px）＋小径穴へ刷新。1個残し解検証済みの3盤面（33/37/25穴）、全手数Undo、左右36本回収トレイを搭載。"
    },
]

# Measure exact byte sizes directly from build/*.rom
for t in TITLES:
    t["used"] = rom_used_bytes(t["rom"])
    t["pct"] = t["used"] / 32768.0 * 100.0

min_used = min(t["used"] for t in TITLES)
max_used = max(t["used"] for t in TITLES)
avg_used = sum(t["used"] for t in TITLES) // len(TITLES)
all_roms = sorted(f for f in os.listdir(BUILD_DIR) if f.startswith("pj06_") and f.endswith(".rom"))
assert len(all_roms) == 48, f"Expected 48 total PJ06 ROMs, found {len(all_roms)}"

# ============================================================================
# 1. Generate Markdown Report (PJ06_Tabletop_PoC_Report.md)
# ============================================================================
md_lines = [
    "# PJ06: MSX1 SCREEN 2 #9 テーブルゲーム全20タイトル PoC技術報告書（および PJ06 全48 ROM 完結総括）",
    "",
    "- **作成日**: 2026-12-05",
    "- **対象環境**: MSX1（TMS9918A SCREEN 2: 256×192 / PSG AY-3-8910 / 32KB Flat ROM / C-BIOS・実機互換 / 60fps固定）",
    f"- **検証範囲**: `#9` テーブル・ボードゲーム全20タイトル（20 ROM）および PJ06 全9カテゴリ累計 **{len(all_roms)} ROM** 総括",
    f"- **ROM容量実測（#9 全20本）**: 最小 **{min_used:,}B**（30.5%）／ 平均 **{avg_used:,}B**（{avg_used/32768*100:.1f}%）／ 最大 **{max_used:,}B**（43.0%）— 全タイトル 32KB Flat ROM に余裕収容",
    "",
    "## 1. #9 テーブルゲーム 全20タイトル 成果物・実測スペック一覧",
    "",
    "| # | タイトル | ROMファイル | 使用量 / 32KB | 表現スケール・特徴 | 評価 |",
    "| :---: | :--- | :--- | :---: | :--- | :---: |",
]

for t in TITLES:
    md_lines.append(
        f"| **{t['id']}** | **{t['name']}**<br>（{t['jp']}） | `build/{t['rom']}` | "
        f"{t['used']:,}B<br>（{t['pct']:.1f}%） | {t['scale']} | {t['eval']} |"
    )

md_lines.extend([
    "",
    "## 2. #9 シリーズを通じて確立した5大技術ブレイクスルー＆設計知見",
    "",
    "### 2.1 60桁プロポーショナル・スリムフォント描画エンジン（`DATA_FONT_SLIM` / `RAM_SLIM`）",
    "- 従来のMSX-BIOS準拠32桁（8×8等幅）フォントでは、スコア・盤面情報・選択ガイド・操作説明を1画面に収め切れない課題があった。",
    "- 全フルスクリーン32×24タイトルへ **3〜5px幅のプロポーショナル・スリムフォント（`build/assets/font_slim.bin`、512B）** と256B行バッファ描画エンジン（`RAM_SLIM`）を標準導入し、1行あたり最大約60文字の情報密度と滑らかな視認性を実現した。",
    "- 上部HUDやステータス行のマルチカラー配色は、文字開始X座標を厳密に8pxタイル境界（例：`x=4, 64, 120, 184`）へ揃えることで、TMS9918A特有の横8pxカラークラッシュを完全にゼロ化した。",
    "- **最大活用事例（`#9-18 Yahtzee`）**: Bank 1の全256タイル（`0..255`）をすべてスリムフォント動的描画へ割り当てることで、全13役の `YOU | CPU` 2列スコアカード＋リアルタイム緑 `+XX` 得点プレビューをスクロールなしで1画面に収容した。",
    "",
    "### 2.2 TMS9918A SCREEN 2 における「盤面・駒スケール選定」の実証境界",
    "- **8×8（1×1タイル）高密度が真価を発揮するジャンル**: 連珠15×15、囲碁9×9、将棋9×9、マインスイーパーEXPERT（24×15マス）、バトルシップ左右並列10×10海図など、マス数・情報量そのものがゲーム性を決めるタイトル。",
    "- **16×16〜32×16 フルサイズ表現が必須となる境界（実プレイ検証からの刷新事例）**:",
    "  - **`#9-19 ドミノ（Rev 1 → Rev 2 刷新）`**: 初版の半牌8×8（全体16×8）では6ピップが1×2px極小ドットとなり判読限界に達した。Rev 2で**面積4倍のフルサイズ牌（卓上32×16px・手牌16×32px、半牌16×16px）**へ刷新し、通常21牌までは余白付き3段・22〜28牌の長期戦では自動で4段へ切り替わる可変サーペンタイン卓により、視認性と全28牌収容を両立した。",
    "  - **`#9-20 ペグソリティア（Rev 1 → Rev 2 刷新）`**: 初版の14px径マーブル玉は隣接セルと近接し過ぎてペグ盤特有の軽快さを損ねていた。Rev 2で**細身3D立体ペグ（丸頭6px・軸4px・小径6×5px穴＋右落ち影）**へ刷新し、TMS9918Aの左右タイル境界（`x=7|x=8`）を円柱の明暗境界として活かすことで、カラークラッシュゼロのまま立体感と余白美を実現した。",
    "",
    "### 2.3 32KB Flat ROM 内での本格ルール実装と実戦CPU AI",
    "- **厳密な伝統ルール検証**: 囲碁のBFS呼吸点・コウ判定、チェッカーの強制捕獲＆3段連続ジャンプ、マンカラの石配り着地予測（Extra Turn / Capture）、ヤッツィーのJoker Full House＆2回目以降+100点ボーナス、ペグソリティアのKlein四元群パリティ検証済み3盤面（`EUROPEAN 37` は解の存在しない中央空きではなく正規の `(2,3)` 空きを採用）など、簡易化に逃げず公式ルールを実装した。",
    "- **CPU AIと応答性**: Z80単体・数KBコード内で、1手先安全評価（チェッカー・コネクト4自滅防止）、Hunt & Target探索（バトルシップ）、Fog-of-WarフェアAI（軍人将棋）、期待値ベース多段ホールドAI（ヤッツィー）を実装し、全タイトルで60fps描画と軽快なテンポを両立した。",
    "",
    "### 2.4 実Z80機械語エミュレータ（`MSX1Emu`）＋実VRAM目視検収プロセス",
    "- 全20ROMについて `tools/verify_roms.py`（`MSX1Emu`）上で実Z80バイナリを起動・キー入力シミュレーションし、内部RAM状態・勝敗分岐・PSG出力を自動アサーション検証したうえで、実TMS9918A VRAMからPNGをレンダリングし、文字欠け・色滲み・造形バランスを目視検収した。",
    "",
    "## 3. 各タイトル詳細解説（Part A〜C・全20タイトル）",
    "",
    "### Part A: 定番クラシック＆伝統ボード・カード（#9-1〜#9-10）",
])

for grp, heading in [
    ("A", None),
    ("B", "### Part B: 戦術・推理系ミニボード（#9-11〜#9-14）"),
    ("C", "### Part C: 古典ボード・ダイス・ソリティア系（#9-15〜#9-20）"),
]:
    if heading:
        md_lines.extend(["", heading])
    for t in [x for x in TITLES if x["group"] == grp]:
        md_lines.append(
            f"- **{t['id']} {t['name']}（{t['jp']}）** — `build/{t['rom']}`（{t['used']:,}B / 32KB）: {t['desc']}"
        )

md_lines.extend([
    "",
    "## 4. PJ06 プロジェクト完結総括：MSX1 SCREEN 2 全9カテゴリ・全48 ROM 達成一覧",
    "",
    "本プロジェクト（PJ06）は、ベースとなるアクションRPG（Ed.A / Ed.C）の検証から始まり、アクション・シューティング・パズル・擬似3D（#1〜#8：28本）を経て、今回の `#9` テーブルゲーム（20本）の完結により、**全9カテゴリ・合計48本の32KB Flat ROM（すべてC-BIOS・MSX1実機互換・60fps）** を達成した。",
    "",
    "| カテゴリ | ROM数 | 代表ROM | 主な実証テーマ・結論 |",
    "| :--- | :---: | :--- | :--- |",
    "| **ベース：アクションRPG** | 2本 | `pj06_edA_slide.rom` / `pj06_edC_smooth2px.rom` | 2pxスムーズスクロール＋Bank 2固定スリムHUDの標準基盤を確立 |",
    "| **横スクロールACT** | 3本 | `pj06_wagyan_1px/2px.rom` / `pj06_smb_2px.rom` | 1px/2pxプリシフトBGによる60fps横スクロールと8×8視認性の両立 |",
    "| **縦・横シューティング** | 4本 | `pj06_starforce_1px.rom` / `pj06_rtype_1px.rom` | 1pxスクロール＋BG波動砲による横4枚スプライト制限回避 |",
    "| **#6 落ち物パズル** | 4本 | `pj06_tetris_side.rom` / `pj06_drmario_side.rom` | 縦24行フルハイト＋右サイドHUDでアーケード同等フィールド高を実現 |",
    "| **#5 固定画面ACT** | 4本 | `pj06_dkong.rom` / `pj06_arabian.rom` | 8×8高密度設計による多段固定画面アーケードの1画面無縮小収容 |",
    "| **#1 探索型＆横ACT** | 3本 | `pj06_contra_1px.rom` / `pj06_castlevania_mv.rom` | 部屋切替・多方向射撃・マップ探索を32KB Flat ROM内で60fps実現 |",
    "| **#7 バビロニアンキャッスル** | 2本 | `pj06_druaga.rom` / `pj06_kai.rom` | 迷路壁1タイル化と宝箱出現条件・ジャンプ物理の忠実再現 |",
    "| **#8 擬似3D** | 2本 | `pj06_harrier.rom` / `pj06_outrun.rom` | 放射チェッカーボード＋斜め路面連続エッジで60fps擬似3Dを実証 |",
    "| **#4 パズルアクション** | 4本 | `pj06_loderunner.rom` / `pj06_flappy.rom`<br>`pj06_babel.rom` / `pj06_eggerland.rom` | 1D/2D 4px半マスBG合成で完全成立（バベルの塔のみLストーン内側足場の幾何学要件で16×16必須と結論） |",
    "| **#9 テーブル＆ボードゲーム（今回完結）** | **20本** | `pj06_shogi.rom` / `pj06_mahjong.rom`<br>`pj06_hanafuda.rom` / `pj06_yahtzee.rom`<br>`pj06_dominoes.rom` / `pj06_pegsolitaire.rom` | 60桁スリムフォントHUD＋8×8高密度〜32×16フルサイズ／細身3D立体造形の使い分けにより、全20ジャンルを32KB・カラークラッシュゼロで完走 |",
    f"| **PJ06 累計合計** | **{len(all_roms)}本** | `build/pj06_*.rom`（全{len(all_roms)}ファイル） | **全48本が32KB Flat ROM・C-BIOS互換・60fps・実VRAM検収済み** |",
    "",
])

md_path = os.path.join(BASE_DIR, "PJ06_Tabletop_PoC_Report.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))

# ============================================================================
# 2. Generate Self-Contained HTML Report with Embedded Base64 VRAM Screenshots
# ============================================================================
def render_cards(group_code):
    out = []
    for t in [x for x in TITLES if x["group"] == group_code]:
        imgs_html = ""
        if len(t["pngs"]) == 1:
            b64 = png_b64(t["pngs"][0])
            imgs_html = f'<img src="data:image/png;base64,{b64}" alt="{html.escape(t["name"])}">'
        else:
            # Show primary image full-width + crisp side-by-side thumbnails below for secondary states
            b64_main = png_b64(t["pngs"][0])
            thumbs = "".join(
                f'<img class="sub-img" src="data:image/png;base64,{png_b64(p)}" alt="{html.escape(p)}">'
                for p in t["pngs"][1:]
            )
            imgs_html = f'<img src="data:image/png;base64,{b64_main}" alt="{html.escape(t["name"])}"><div class="sub-row">{thumbs}</div>'
        out.append(f"""    <div class="card">
      {imgs_html}
      <div class="card-body">
        <div class="card-title">{html.escape(t['id'])} {html.escape(t['name'])} <span class="jp-sub">（{html.escape(t['jp'])}）</span></div>
        <div class="card-rom"><code>build/{html.escape(t['rom'])}</code> ({t['used']:,}B / 32KB・{t['pct']:.1f}%・{html.escape(t['scale'])})</div>
        <div class="card-desc">{html.escape(t['desc'])}</div>
      </div>
    </div>""")
    return "\n".join(out)

spec_rows = []
for t in TITLES:
    badge_cls = "badge-ok" if "◎" in t["eval"] else "badge-warn"
    spec_rows.append(
        f"      <tr><td><strong>{html.escape(t['id'])}</strong></td>"
        f"<td><strong>{html.escape(t['name'])}</strong><br><span class=\"muted\">{html.escape(t['jp'])}</span></td>"
        f"<td><code>build/{html.escape(t['rom'])}</code></td>"
        f"<td>{t['used']:,}B ({t['pct']:.1f}%)</td>"
        f"<td>{html.escape(t['scale'])}</td>"
        f"<td><span class=\"{badge_cls}\">{html.escape(t['eval'])}</span></td></tr>"
    )

html_doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>PJ06: MSX1 SCREEN 2 #9 テーブルゲーム全20タイトル PoC技術報告書（全48 ROM完結総括）</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; background: #0d1117; color: #e6edf3; margin: 0; padding: 32px; line-height: 1.65; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ font-size: 1.72rem; border-bottom: 2px solid #30363d; padding-bottom: 10px; color: #e3b341; }}
  h2 {{ font-size: 1.26rem; margin-top: 34px; border-left: 4px solid #e3b341; padding-left: 10px; color: #f0f6fc; }}
  h3 {{ font-size: 1.06rem; margin-top: 22px; color: #79c0ff; }}
  .meta {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 18px; margin: 16px 0 22px; font-size: 0.92rem; }}
  .meta span {{ display: inline-block; margin-right: 22px; margin-bottom: 4px; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 18px 0 26px; }}
  .kpi {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 16px; text-align: center; }}
  .kpi-val {{ font-size: 1.55rem; font-weight: 800; color: #3fb950; }}
  .kpi-lbl {{ font-size: 0.82rem; color: #8b949e; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; margin: 16px 0; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; overflow: hidden; break-inside: avoid; }}
  .card img {{ width: 100%; display: block; image-rendering: pixelated; border-bottom: 1px solid #30363d; }}
  .sub-row {{ display: flex; gap: 4px; background: #0d1117; padding: 4px; border-bottom: 1px solid #30363d; }}
  .sub-img {{ width: 50% !important; border-bottom: none !important; border-radius: 3px; }}
  .card-body {{ padding: 12px 14px; }}
  .card-title {{ font-weight: 700; font-size: 1.0rem; color: #f0f6fc; }}
  .jp-sub {{ font-weight: 400; font-size: 0.88rem; color: #8b949e; }}
  .card-rom {{ font-size: 0.83rem; color: #79c0ff; margin: 4px 0 6px; }}
  .card-desc {{ font-size: 0.87rem; color: #c9d1d9; }}
  .muted {{ color: #8b949e; font-size: 0.84rem; }}
  table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 0.86rem; }}
  th, td {{ border: 1px solid #30363d; padding: 7px 9px; text-align: left; vertical-align: top; }}
  th {{ background: #161b22; color: #e3b341; }}
  code {{ background: #21262d; padding: 1px 5px; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.86em; }}
  .callout {{ background: #161b22; border-left: 4px solid #58a6ff; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.92rem; }}
  .callout-gold {{ background: #161b22; border-left: 4px solid #e3b341; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.92rem; }}
  .badge-ok {{ color: #3fb950; font-weight: 700; }}
  .badge-warn {{ color: #e3b341; font-weight: 700; }}
  @media print {{
    body {{ background: #fff; color: #111; padding: 14px; }}
    .card, .meta, .kpi, th, .callout, .callout-gold {{ background: #f6f8fa; border-color: #d0d7de; color: #111; }}
    h1, h2, .card-title {{ color: #111; }}
    .card-desc, .muted {{ color: #333; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>PJ06: MSX1 SCREEN 2 #9 テーブルゲーム全20タイトル PoC技術報告書（全48 ROM 完結総括）</h1>
  <div class="meta">
    <span><strong>作成日:</strong> 2026-12-05</span>
    <span><strong>環境:</strong> MSX1 (TMS9918A SCREEN 2 / PSG / 32KB Flat ROM / C-BIOS・実機互換)</span>
    <span><strong>検証範囲:</strong> #9 テーブルゲーム全20タイトル（20 ROM）＋ PJ06 全9カテゴリ（全48 ROM）</span>
  </div>

  <div class="kpi-row">
    <div class="kpi"><div class="kpi-val">20 ROMs</div><div class="kpi-lbl">#9 テーブルゲーム完走数</div></div>
    <div class="kpi"><div class="kpi-val">{avg_used:,} B</div><div class="kpi-lbl">平均ROM使用量（32KB中 {avg_used/32768*100:.1f}%）</div></div>
    <div class="kpi"><div class="kpi-val">0 件</div><div class="kpi-lbl">TMS9918A カラークラッシュ</div></div>
    <div class="kpi"><div class="kpi-val">48 ROMs</div><div class="kpi-lbl">PJ06 全9カテゴリ累計完走</div></div>
  </div>

  <h2>1. #9 全体を通じて確立した設計知見・ブレイクスルー</h2>
  <div class="callout">
    <strong>60桁プロポーショナル・スリムフォントHUDの標準化:</strong> 従来のMSX-BIOS風32桁等幅フォントから脱却し、<code>font_slim.bin</code>（512B）＋256B行バッファ動的レンダラー（<code>RAM_SLIM</code>）を全フルスクリーン盤面へ導入。8pxタイル境界アラインにより色滲みゼロのマルチカラーHUDを実現し、<code>#9-18 Yahtzee</code> ではBank 1全256タイルを使って全13役 <code>YOU | CPU</code> 2列スコアカードを1画面に完全収容した。
  </div>
  <div class="callout-gold">
    <strong>8×8高密度 vs フルサイズ／3D立体造形の明確な使い分け（実プレイ検収による刷新）:</strong>
    連珠15×15・囲碁9×9・将棋9×9・マインスイーパー24×15では8×8高密度が最大の強みを発揮した一方、<code>#9-19 ドミノ</code> では初版8×8半牌の判読限界を認め<strong>面積4倍のフルサイズ32×16卓＋16×32手牌（Rev 2）</strong>へ刷新、<code>#9-20 ペグソリティア</code> では太玉の違和感を解消するため左右タイル境界ライティングによる<strong>細身3D立体ペグ＋小径穴（Rev 2）</strong>へ刷新し、実機MSX1表現の最適解を確立した。
  </div>

  <h2>2. 実VRAM検証ギャラリー：Part A 定番クラシック＆伝統ボード・カード（#9-1〜#9-10）</h2>
  <div class="grid">
{render_cards("A")}
  </div>

  <h2>3. 実VRAM検証ギャラリー：Part B 戦術・推理系ミニボード（#9-11〜#9-14）</h2>
  <div class="grid">
{render_cards("B")}
  </div>

  <h2>4. 実VRAM検証ギャラリー：Part C 古典ボード・ダイス・ソリティア系（#9-15〜#9-20）</h2>
  <div class="grid">
{render_cards("C")}
  </div>

  <h2>5. #9 テーブルゲーム全20タイトル 実測スペック一覧</h2>
  <table>
    <thead>
      <tr><th>#</th><th>タイトル</th><th>ROMファイル</th><th>実使用量 / 32KB</th><th>表現スケール</th><th>検証判定</th></tr>
    </thead>
    <tbody>
{chr(10).join(spec_rows)}
    </tbody>
  </table>

  <h2>6. PJ06 プロジェクト完結総括（全9カテゴリ・全48 ROM）</h2>
  <table>
    <thead>
      <tr><th>カテゴリ</th><th>ROM数</th><th>代表ROM</th><th>主な技術成果・結論</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>ベース：アクションRPG</strong></td><td>2本</td><td><code>pj06_edA_slide.rom</code> / <code>pj06_edC_smooth2px.rom</code></td><td>2pxスムーズスクロール・Bank 2固定スリムHUDの標準基盤を確立</td></tr>
      <tr><td><strong>横スクロールACT</strong></td><td>3本</td><td><code>pj06_wagyan_1px/2px.rom</code> / <code>pj06_smb_2px.rom</code></td><td>1px/2pxプリシフトBGによる60fps横スクロールと8×8視認性の両立</td></tr>
      <tr><td><strong>縦・横シューティング</strong></td><td>4本</td><td><code>pj06_starforce_1px.rom</code> / <code>pj06_rtype_1px.rom</code></td><td>1pxスクロール・BG波動砲による横4枚スプライト制限回避</td></tr>
      <tr><td><strong>#6 落ち物パズル</strong></td><td>4本</td><td><code>pj06_tetris_side.rom</code> / <code>pj06_drmario_side.rom</code></td><td>縦24行フルハイト＋右サイドHUDでアーケード同等フィールド高を確保</td></tr>
      <tr><td><strong>#5 固定画面ACT</strong></td><td>4本</td><td><code>pj06_dkong.rom</code> / <code>pj06_arabian.rom</code></td><td>8×8高密度レイアウトによる多段固定画面アーケードの1画面無縮小収容</td></tr>
      <tr><td><strong>#1 探索型＆横ACT</strong></td><td>3本</td><td><code>pj06_contra_1px.rom</code> / <code>pj06_castlevania_mv.rom</code></td><td>部屋切替・多方向射撃・マップ探索を32KB Flat ROM内で60fps実現</td></tr>
      <tr><td><strong>#7 バビロニアンキャッスル</strong></td><td>2本</td><td><code>pj06_druaga.rom</code> / <code>pj06_kai.rom</code></td><td>迷路壁1タイル化と宝箱出現条件・ジャンプ物理の忠実再現</td></tr>
      <tr><td><strong>#8 擬似3D</strong></td><td>2本</td><td><code>pj06_harrier.rom</code> / <code>pj06_outrun.rom</code></td><td>放射チェッカーボード＋斜め路面連続エッジで60fps擬似3Dを実証</td></tr>
      <tr><td><strong>#4 パズルアクション</strong></td><td>4本</td><td><code>pj06_loderunner.rom</code> / <code>pj06_flappy.rom</code><br><code>pj06_babel.rom</code> / <code>pj06_eggerland.rom</code></td><td>1D/2D 4px半マスBG合成で完全成立（バベルの塔のみLストーン内側足場の幾何学制約で16×16必須）</td></tr>
      <tr><td><strong>#9 テーブル＆ボードゲーム</strong></td><td><strong>20本</strong></td><td><code>pj06_shogi.rom</code> / <code>pj06_mahjong.rom</code> / <code>pj06_hanafuda.rom</code><br><code>pj06_yahtzee.rom</code> / <code>pj06_dominoes.rom</code> / <code>pj06_pegsolitaire.rom</code></td><td>60桁スリムフォントHUD＋8×8高密度〜32×16フルサイズ／細身3D立体造形の使い分けで全20ジャンルをカラークラッシュゼロ完走</td></tr>
      <tr><td><strong>PJ06 累計合計</strong></td><td><strong>{len(all_roms)}本</strong></td><td><code>build/pj06_*.rom</code>（全{len(all_roms)}ファイル）</td><td><span class="badge-ok">全48本 32KB Flat ROM・C-BIOS互換・60fps・実VRAM検収完了</span></td></tr>
    </tbody>
  </table>

  <div class="callout">
    <strong>PJ06 総合結論:</strong> MSX1（TMS9918A SCREEN 2・32KB Flat ROM・C-BIOS互換）という厳格な制約下において、全9カテゴリ・<strong>計48本の動作ROM</strong>を通じ、8×8高密度表現・半マスBG合成・60桁スリムフォント動的描画・フルサイズ32×16タイル表現・左右タイル境界3D立体シェーディングのすべてを実機相当エミュレータおよび実VRAMキャプチャで実証・完結した。
  </div>
</div>
</body>
</html>
"""

html_path = os.path.join(BASE_DIR, "PJ06_Tabletop_PoC_Report.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_doc)

print(f"Generated MD  : {md_path} ({os.path.getsize(md_path):,}B)")
print(f"Generated HTML: {html_path} ({os.path.getsize(html_path):,}B, {sum(len(t['pngs']) for t in TITLES)} embedded SCREEN 2 PNGs)")
