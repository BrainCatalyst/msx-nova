#!/usr/bin/env python3
"""
Generate PJ06 #10 Sports Games PoC Intermediate / Pending Technical Report (9 ROMs)
+ Cumulative PJ06 Progress (57 ROMs) in both:
  1. Markdown: PJ06_Sports_PoC_Report.md
  2. Self-contained HTML with all 26 embedded base64 verified VRAM screenshots:
     PJ06_Sports_PoC_Report.html
"""
import os
import base64
import html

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
    # Group A: Baseball Evolution (4 ROMs)
    {
        "group": "A",
        "id": "#10-1 初版",
        "name": "Baseball (1-Screen Full Stadium)",
        "jp": "野球（1画面フルスタジアム初版）",
        "rom": "pj06_baseball.rom",
        "pngs": ["verify_baseball.png", "verify_baseball_hr.png"],
        "vdp": "8×8 ($E0)",
        "scale": "1画面俯瞰ダイヤモンド＋投打統合",
        "eval": "△ 表現限界確認",
        "desc": "1画面に外野・内野・投打をすべて収めた初期試作。ゲームループとHR演出は成立したが、選手8×8単色表現の窮屈さと視認性限界が浮き彫りとなった。",
    },
    {
        "group": "A",
        "id": "#10-1A 案A",
        "name": "Baseball Option A (2-Screen Famista Style)",
        "jp": "野球 案A（ファミスタ型2画面切替試作）",
        "rom": "pj06_baseball_a.rom",
        "pngs": ["verify_baseball_a_bat.png", "verify_baseball_a_field.png"],
        "vdp": "8×8 ($E0)",
        "scale": "投打画面／守備俯瞰の2画面切替",
        "eval": "○ 構造実証",
        "desc": "投打ズーム画面と守備俯瞰画面を分離する王道2画面方式を検証。情報整理は大幅改善したが、8×8連結スプライトでは選手の立体感・躍動感に限界が残った。",
    },
    {
        "group": "A",
        "id": "#10-1B 案B",
        "name": "Baseball Option B (Behind-Catcher 3D)",
        "jp": "野球 案B（捕手背後3D視点試作）",
        "rom": "pj06_baseball_b.rom",
        "pngs": ["verify_baseball_b_bat.png", "verify_baseball_b_field.png"],
        "vdp": "8×8 ($E0)",
        "scale": "捕手背後3D投打＋俯瞰守備2画面",
        "eval": "○ 視点実証",
        "desc": "捕手背後からの奥行き3Dビューを検証。球筋の見やすさは向上した一方、打者シルエットと投球フォームの表現密度がMSX1 8×8スプライトの制約に直面した。",
    },
    {
        "group": "A",
        "id": "#10-1 PRO",
        "name": "Baseball PRO (MSX1 Commercial Limit)",
        "jp": "野球 PRO（MSX1市販限界挑戦版）",
        "rom": "pj06_baseball_pro.rom",
        "pngs": [
            "verify_baseball_pro_pitch.png",
            "verify_baseball_pro_swing.png",
            "verify_baseball_pro_call.png",
            "verify_baseball_pro_field.png",
            "verify_baseball_pro_hr.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "16×16 3層黒輪郭＋楕円マウンド＋2画面",
        "eval": "◎ MSX1限界到達",
        "desc": "VDP Reg 1=$E2（16×16スプライト）へ解禁し、黒輪郭を含む3層重ね投手・打者、数理ベイク80×32楕円マウンド、連続ファウルライン、枠付き4コーナーHUD、曲線外野フェンスの俯瞰守備画面を実装。MSX1フル野球の到達点を実証した。",
    },
    # Group B: Baseball Arcade Mini-Variants (2 ROMs)
    {
        "group": "B",
        "id": "#10-1 Mini A",
        "name": "Home Run Derby (Night Stadium 3D)",
        "jp": "ホームランダービー（ナイター3D特化版）",
        "rom": "pj06_hr_derby.rom",
        "pngs": [
            "verify_hr_derby_pitch.png",
            "verify_hr_derby_crack.png",
            "verify_hr_derby_fireworks.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "ナイター球場3D＋32×48 BG打者＋花火",
        "eval": "◎ ミニゲーム適性高",
        "desc": "フル野球の複雑さを切り捨て、1球勝負の爽快感に振り切った特化版。双灯ナイター照明、センター電光掲示板、32×48 BG巨砲打者（構え／スイング）、5段階3Dズーム赤縫い目白球、ヒットストップ衝撃閃光と4色夜空花火を実現。",
    },
    {
        "group": "B",
        "id": "#10-1 Mini B",
        "name": "Struck Out 9 (Double-Knock Arena)",
        "jp": "ストラックアウト9（2枚抜き物理破壊版）",
        "rom": "pj06_struckout.rom",
        "pngs": [
            "verify_struckout_aim.png",
            "verify_struckout_flight.png",
            "verify_struckout_double.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "3×3鉄枠標的板＋プロゲージ＋2枚抜き",
        "eval": "◎ ミニゲーム適性最高",
        "desc": "TVスタジオ風ナイター空間に色分け32×32番号パネル9枚を配置。縦型プロタイミングゲージ、ライブ風速補正、黒白点滅照準、境界狙いによる「2枚抜き」VRAM直接破壊（空洞鉄網＋4破片飛散）を実装。人間描画に依存しないMSX1好適構造を確認。",
    },
    # Group C: Team Sports Arenas (3 ROMs)
    {
        "group": "C",
        "id": "#10-4",
        "name": "Pro Soccer 5v5 (512px Scroll + Radar)",
        "jp": "プロサッカー（512px横スクロール＋レーダー）",
        "rom": "pj06_soccer.rom",
        "pngs": [
            "verify_soccer_kickoff.png",
            "verify_soccer_dribble.png",
            "verify_soccer_goal.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "512×160横スクロール（92ユニークタイル）",
        "eval": "○ 場◎／人物△",
        "desc": "512×160の2画面幅スタジアム（芝生ストライプ、48pxセンターサークル、3D白網ゴール、観客席・広告看板）を92ユニークマップタイル（106スロット）に圧縮。Row 23に512px全域ライブ戦術レーダーを搭載し、5v5段違いキックオフ（max_spr=4）とSATローテーションを実証。",
    },
    {
        "group": "C",
        "id": "#10-5",
        "name": "Futsal 3v3 (Indoor Arena + Wall Bank)",
        "jp": "フットサル3v3（屋内1画面＋壁リバウンド）",
        "rom": "pj06_futsal.rom",
        "pngs": [
            "verify_futsal_kickoff.png",
            "verify_futsal_wallbank.png",
            "verify_futsal_goal.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "1画面固定ロイヤルブルー屋内コート",
        "eval": "○ 場◎／人物△",
        "desc": "Bank 0/1/2専用タイルセットによる鮮烈なロイヤルブルー＆ライトブルー屋内コート、D型6mアーク、赤白ストライプゴールを表現。緩衝壁への弾性バンク反射（金色スパーク演出）とワンツーパス自動選手切替を実装した。",
    },
    {
        "group": "C",
        "id": "#10-6",
        "name": "Pro Basketball 4v4 (384px Hardwood + Dunk)",
        "jp": "プロバスケットボール（384px木目コート＋ダンク）",
        "rom": "pj06_basketball.rom",
        "pngs": [
            "verify_basketball_tipoff.png",
            "verify_basketball_3pt.png",
            "verify_basketball_dunk.png",
        ],
        "vdp": "16×16 ($E2)",
        "scale": "384×160横スクロール（140ユニークタイル）",
        "eval": "○ 場◎／人物△",
        "desc": "NBA風ゴールデンハードウッド木目・青赤ペイントエリア・コーナー接続3PTアーク・高架バックボード＆白ネットを140ユニークマップタイル（154スロット）で描画。24秒クロック、ジャンプシュート浮上、3D放物線3PT/2PT、ペイント内自動スラムダンクを実装。",
    },
]

# Measure exact byte sizes directly from build/*.rom
for t in TITLES:
    t["used"] = rom_used_bytes(t["rom"])
    t["pct"] = t["used"] / 32768.0 * 100.0

min_used = min(t["used"] for t in TITLES)
max_used = max(t["used"] for t in TITLES)
avg_used = sum(t["used"] for t in TITLES) // len(TITLES)
total_pngs = sum(len(t["pngs"]) for t in TITLES)

all_roms = sorted(
    f for f in os.listdir(BUILD_DIR) if f.startswith("pj06_") and f.endswith(".rom")
)
assert len(all_roms) == 57, f"Expected 57 total PJ06 ROMs, found {len(all_roms)}"

REMAINING_CATALOG = [
    (
        "◎ MSX1高適性（人体モーション依存が低い・精密操作／物理／幾何学主体）",
        [
            ("#10-14", "ゴルフ（Golf）", "2D見下ろしコース図＋風向き・クラブ選択＋3クリックゲージ。人体は最小限で戦術性と手触りを極めやすい。"),
            ("#10-15", "ボウリング（Bowling）", "縦1画面レーン＋投球位置・カーブスピン・パワーゲージ＋10ピン物理連鎖。MSX1 SCREEN 2と好相性。"),
            ("#10-16", "ビリヤード（Billiards / 9-Ball）", "テーブルゲーム#9系譜の延長。人体描画ゼロで、撞点・クッション反射・連鎖物理の奥深さに全リソースを振れる。"),
            ("#10-17", "ダーツ（Darts / 501・Cricket）", "ストラックアウトで実証済みの標的精度＋呼吸揺れ・タイミング制御。心理戦とスコア計算の妙が出せる。"),
            ("#10-18", "アーチェリー（Archery）", "風・重力・引き絞り揺れの精密射撃。背景とターゲット表現にSCREEN 2の強みがそのまま活きる。"),
            ("#10-19", "カーリング（Curling）", "氷上摩擦・スイープ加減速・ストーン同士の弾性衝突とハウス戦術。人体より物理＆読み合いが主役。"),
            ("#10-20", "クレー射撃（Clay Shooting）", "空を横切る高速標的とリード予測射撃。照準＋破片演出で明快なアーケード快感を作りやすい。"),
            ("#10-21", "フィッシング（Fishing）", "水面・水中ソナー・ルアーアクション・糸テンション攻防。BG演出とゲージ駆け引きが主役。"),
            ("#10-22", "ホッケー／エアホッケー（Air Hockey）", "テーブル高速反射特化。人体不要で60fps反射神経とバンク読み合いに集中できる。"),
            ("#10-23", "スキー／ダウンヒル（Alpine Skiing）", "旗門スラローム・縦スクロール高速回避。擬似3D(#8)や縦スクロール技術資産を流用可能。"),
            ("#10-24", "ボブスレー／リュージュ（Bobsled）", "バンク傾斜とライン取りの擬似3D高速タイムアタック。人間ではなくマシン（ソリ）主体。"),
        ],
    ),
    (
        "○ 中適性（1on1・固定視点で設計工夫すれば成立可能だが差別化要検討）",
        [
            ("#10-7", "テニス（Tennis）", "1画面縦コート＋1on1で横4枚制限に強い。緩急・ロブ・スマッシュの駆け引きで手触りを作りやすい。"),
            ("#10-8", "卓球（Table Tennis）", "高速ラリーとスピン・コース読み合い特化。1on1視点ならMSX1でも表現破綻しにくい。"),
            ("#10-9", "バドミントン（Badminton）", "シャトルの急減速放物線・ドロップ／スマッシュ高低差が独自フックになり得る。"),
            ("#10-10", "ボクシング（Boxing）", "パンチアウト型の正面固定1on1＋巨大BGボス方式なら、通常スプライト限界を回避して迫力を出せる。"),
            ("#10-11", "プロレス／相撲（Wrestling / Sumo）", "1on1組み合い・間合い・ゲージ押し合い。ただし投げ技モーション表現が課題。"),
            ("#10-12", "陸上トラック＆フィールド（Track & Field）", "連打・タイミング・角度入力の複数種目オムニバス。ただし名作『ハイパーオリンピック』超えの軸が必要。"),
            ("#10-13", "競泳（Swimming）", "リズム入力・息継ぎ配分・ターン加速の駆け引き。単調化防止のルール工夫が鍵。"),
        ],
    ),
    (
        "△ MSX1難関（多人数・複雑な人体モーションが主役でMSX2向き）",
        [
            ("#10-3", "クリケット（Cricket）", "野球同様に投打フォームと広域守備・独自ルールの両立がMSX1では重く、差別化も難しい。"),
            ("#10-25", "バレーボール（Volleyball）", "6人制のジャンプ高さ・ブロック・トス連動が16×16・横4枚制限と衝突しやすい（2v2ビーチなら緩和）。"),
            ("#10-26", "ハンドボール（Handball）", "サッカー／バスケと同質の多人数コート競技。ジャンプシュート表現と接触戦の描画が壁。"),
            ("#10-27", "ラグビー（Rugby）", "スクラム・タックル・多人数密集がTMS9918Aの横4枚制限と真っ向から衝突する。"),
            ("#10-28", "アメリカンフットボール（American Football）", "22人フォーメーション・ルート走行は戦術盤UI割り切り以外ではMSX1表現限界を超える。"),
            ("#10-29", "アイスホッケー（Ice Hockey）", "高速滑走＋チェック接触＋多人数。フットサルと同系の壁に直面する。"),
            ("#10-30", "スケートボード／体操（Skate / Gymnastics）", "人体トリック・空中姿勢の滑らかな多フレームアニメーションそのものが魅力の核であり、MSX2向き。"),
        ],
    ),
]

PHASE2_COMICAL = [
    ("C-1", "超必殺ドッジボール", "魔球・貫通・吹き飛ばし演出で物理と駆け引きを誇張"),
    ("C-2", "爆走カート／障害物レース", "アイテム妨害とギミックコースによるパーティ性"),
    ("C-3", "モンスターベースボール", "種族スキル・魔球・球場ギミックでリアル野球の枠を突破"),
    ("C-4", "サイバーフットサル", "ワープ床・磁力壁・チャージシュートによるSF高速競技"),
    ("C-5", "ロボプロレス／バトル相撲", "人体ではなくメカ造形でドット絵とパーツ破壊を両立"),
    ("C-6", "マジックゴルフ", "重力変化・ポータル・地形破壊カードを使うパズルゴルフ"),
    ("C-7", "超次元ピンポン", "残像分身・時間減速・曲面テーブルで1on1を極限化"),
    ("C-8", "ハチャメチャ運動会", "玉入れ・障害物・騎馬戦などのパーティ型ミニゲーム集"),
]


# ============================================================================
# 1. Generate Markdown Report (PJ06_Sports_PoC_Report.md)
# ============================================================================
md_lines = [
    "# PJ06: MSX1 SCREEN 2 #10 スポーツゲーム PoC技術報告書（中間総括・一時ペンディング記録）",
    "",
    "- **作成日**: 2026-12-05",
    "- **ステータス**: **一時ペンディング（Pending）** — 3大構造課題を突破する表現手段・企画フックが揃った時点で再開",
    "- **対象環境**: MSX1（TMS9918A SCREEN 2: 256×192 / PSG AY-3-8910 / 32KB Flat ROM / C-BIOS・実機互換 / 60fps固定）",
    f"- **検証範囲**: `#10` スポーツゲーム 9 ROM（野球進化4本・野球特化ミニゲーム2本・チーム球技3本）＋ PJ06 全10カテゴリ累計 **{len(all_roms)} ROM**",
    f"- **ROM容量実測（#10 全9本）**: 最小 **{min_used:,}B**（{min_used/32768*100:.1f}%）／ 平均 **{avg_used:,}B**（{avg_used/32768*100:.1f}%）／ 最大 **{max_used:,}B**（{max_used/32768*100:.1f}%）— 全9本 32KB Flat ROM・カラークラッシュゼロ",
    "",
    "## 1. 一時ペンディング判断の背景：検証で明確になった「3大構造課題」と再開条件",
    "",
    "本検証では、野球（4段階の進化＋ミニゲーム2種）からサッカー・フットサル・バスケットボールまで計9本の32KB Flat ROMを実機相当エミュレータ（`MSX1Emu`）で実装・VRAM目視検収した。結果として、**「競技場（プレイフィールド）のBG表現はMSX1 SCREEN 2でも市販品級に成立する」** ことが実証された一方、以下の3つの構造課題がボトルネックとして明確になり、`#10` スポーツカテゴリは一旦ペンディング（保留）とする判断に至った。",
    "",
    "### 1.1 ペンディングに至った3大課題",
    "1. **動きのある人間を描き切れない（人体アニメーションの壁）**: TMS9918Aの横4枚/走査線スプライト制限と、コード内ASCII手動ドット絵による16×16（2〜3枚重ね）表現では、投球・スイング・ドリブル・フェイント・ジャンプシュートといった複雑な人体フォームを躍動感ある多フレームアニメで表現する限界に直面した。",
    "2. **既存の1980年代名作市販ゲームを超える要素が少ない（差別化の壁）**: 『コナミのベースボール』『コナミのサッカー』『ファミリースタジアム』等の完成された定番構造を素直になぞるだけでは、「MSX界に革命を起こす」独自の価値や現代的な驚きを出しにくい。",
    "3. **高速PoC量産サイクルではスポーツ特有のゲーム性を出し切れない（手触り・駆け引きの壁）**: 競技場と基本ルールの成立確認を優先する横展開PoCでは、スポーツゲームの命である「操作の気持ちよさ」「相手との読み合い」「中毒性ある成長・上達ループ」まで磨き込む余白が不足する。",
    "",
    "### 1.2 再開に向けた突破口（Restart Conditions）",
    "- **課題①の突破（表現手段）**: 外部ドット絵スプライトシートの自動変換パイプライン導入、または主戦場を **MSX2（SCREEN 5＋HMMM高速VRAM転送・スプライト色拡張・256KB MegaROM）** へ拡張し、滑らかな人体・アクション表現の土台を確保する。",
    "- **課題②の突破（企画フック）**: 素直なリアルスポーツ再現を捨て、**ローグライト／ビルド構築型スポーツ**、**極限の1on1読み合い特化**、または **フェーズ2：MSX2コミカル超必殺スポーツ** へ振り切る。",
    "- **課題③の突破（開発体制）**: 30種目横展開ではなく、勝算の高い **1〜2タイトル集中型** へ切り替え、操作レスポンス・物理挙動・AI駆け引きを製品品質までチューニングする。",
    "",
    "## 2. `#10` スポーツPoC 全9 ROM 実測スペック＆検証判定一覧",
    "",
    "| # | タイトル | ROMファイル | 使用量 / 32KB | VDPモード | 表現スケール・特徴 | 判定 |",
    "| :---: | :--- | :--- | :---: | :---: | :--- | :---: |",
]

for t in TITLES:
    md_lines.append(
        f"| **{t['id']}** | **{t['name']}**<br>（{t['jp']}） | `build/{t['rom']}` | "
        f"{t['used']:,}B<br>（{t['pct']:.1f}%） | `{t['vdp']}` | {t['scale']} | {t['eval']} |"
    )

md_lines.extend([
    "",
    "※ `#10-2 ソフトボール` は `#10-1 野球` の検証結果と表現・構造が重複するため、PoC対象外（スキップ）とした。",
    "",
    "## 3. 各タイトル検証詳細（全9 ROM）",
    "",
    "### Group A: `#10-1` 野球の表現限界追求（初版 → 案A → 案B → PRO）",
])

for grp, heading in [
    ("A", None),
    ("B", "### Group B: `#10-1` 野球ミニゲーム特化展開（1球・標的特化への振り切り）"),
    ("C", "### Group C: `#10-4〜#10-6` チーム球技・大型アリーナ表現検証"),
]:
    if heading:
        md_lines.extend(["", heading])
    for t in [x for x in TITLES if x["group"] == grp]:
        md_lines.append(
            f"- **{t['id']} {t['name']}（{t['jp']}）** — `build/{t['rom']}`（{t['used']:,}B / 32KB・`{t['vdp']}`）: {t['desc']}"
        )

md_lines.extend([
    "",
    "## 4. 市販MSX名作分析と本PoCで確立した技術資産",
    "",
    "### 4.1 市販MSX1 / MSX2野球・スポーツ名作からの技術的示唆",
    "- **MSX1世代の定番アプローチ**: [コナミのベースボール（1985年・MSX1・16KB ROM）](https://www.msxgamesworld.com/software.php?id=430) や [プレイボール（1986年・ソニー・MSX1）](https://msx.memo.wiki/d/%BB%D4%C8%CE%A5%B2%A1%BC%A5%E0/%A5%B9%A5%DD%A1%BC%A5%C4) は、16×16スプライトの2〜3枚重ね（黒輪郭＋ユニフォーム＋肌色）と投打／守備の画面切替で視認性を確保した。",
    "- **MSX2世代のブレイクスルー**: [激突ペナントレース（1988年・MSX2）](https://ja.wikipedia.org/wiki/%E6%BF%80%E7%AA%81%E3%83%9A%E3%83%8A%E3%83%B3%E3%83%88%E3%83%AC%E3%83%BC%E3%82%B9) はSCREEN 5ビットマップ描画を導入し、続編『激突ペナントレース2（1989年）』ではSCREEN 4＋SET ADJUSTによる滑らかなスクロールと大型表現へ進化。MSX2の[プロ野球ファミリースタジアム（1989年・ナムコ）](https://msx.memo.wiki/d/%BB%D4%C8%CE%A5%B2%A1%BC%A5%E0/%A5%B9%A5%DD%A1%BC%A5%C4)も色数・ROM容量の余裕により表現力を大きく引き上げた。",
    "- **本PoCでの実証結論**: MSX1単体でも「16×16 3層黒輪郭スプライト＋数理ベイクBG＋2画面切替」で市販MSX1級（`pj06_baseball_pro.rom`）へ到達できるが、**「既存MSX1市販品を超える革命的体験」をフルリアル球技で起こすのはハード制約上極めて厳しく**、MSX1では標的・物理・精密操作系ミニゲーム、多人数リアル／コミカル球技はMSX2への拡張が合理的である。",
    "",
    "### 4.2 本PoCで確立し、他ジャンルにも転用可能な5つの技術資産",
    "1. **実機準拠16×16スプライト＆横4枚制限検証環境（`tools/verify_roms.py`）**: `MSX1Emu` を拡張し、VDP Reg 1 bit 1（`16×16`モード `$E2`）、Early Clock（`attr & $80`）、走査線あたり厳密4枚制限と `max_sprites_on_line` 計測を実装。以後の全MSX1開発で実機欠けリスクを自動検出可能になった。",
    "2. **プレイフィールド占有率96%・1行スリムHUD標準**: Row 0の1行（8px）のみを60桁スリムフォントHUD（スコア・時計・カウント）に割り当て、残り23行（184px）を全面競技場とする高没入レイアウトを確立した。",
    "3. **数理ベイク＆自動タイル重複排除アリーナ生成**: 512×160の2画面幅サッカーピッチを **92ユニークマップタイル（全106スロット）**、384×160のNBA木目バスケコートを **140ユニークマップタイル（全154スロット）** へ自動圧縮し、MSX1 SCREEN 2でカラークラッシュゼロの大型スポーツアリーナを実現した。",
    "4. **横4枚制限を破綻させない隊列＆SAT設計**: キックオフ／ティップオフ時の全選手を段違いYレーンに初期配置して静止時の欠けをゼロ（`max_spr = 4`）に抑え、インプレイ時は毎フレームSAT（Sprite Attribute Table）描画順をローテーションさせることで視認性を維持した。",
    "5. **BG動的描画・破壊＆ライブ戦術レーダー**: 32×48 BG巨砲打者切替（`pj06_hr_derby.rom`）、VRAMパターン＆カラー直接書き換えによる2枚抜き空洞鉄網破壊（`pj06_struckout.rom`）、Row 23の512px全域ライブ戦術ミニマップ（`pj06_soccer.rom`）をすべて32KB Flat ROM内で60fps動作させた。",
    "",
    "## 5. 未着手候補バックログ（再開時の優先度・MSX1適性マップ）",
    "",
    "フェーズ1（リアルスポーツ全30候補）のうち、検証済み4競技（野球・サッカー・フットサル・バスケ）および重複除外1競技（ソフトボール）を除く **残25種目** を、今回の実証知見に基づきMSX1適性で3分類した。",
    "",
])

for cat_title, items in REMAINING_CATALOG:
    md_lines.append(f"### {cat_title}")
    for cid, cname, cdesc in items:
        md_lines.append(f"- **{cid} {cname}**: {cdesc}")
    md_lines.append("")

md_lines.extend([
    "### フェーズ2（MSX2拡張候補）：コミカル・超必殺スポーツ 8企画",
    "MSX2（SCREEN 5＋HMMM／拡張スプライト）へ移行し、既存リアルスポーツの枠を破る場合の有力候補。",
    "",
])
for cid, cname, cdesc in PHASE2_COMICAL:
    md_lines.append(f"- **{cid} {cname}**: {cdesc}")

md_lines.extend([
    "",
    "## 6. PJ06 プロジェクト累計進捗（全10カテゴリ・全57 ROM）",
    "",
    "| カテゴリ | ROM数 | ステータス | 主な実証テーマ・結論 |",
    "| :--- | :---: | :---: | :--- |",
    "| **ベース：アクションRPG** | 2本 | 完了 | 2pxスムーズスクロール＋Bank 2固定スリムHUDの標準基盤を確立 |",
    "| **横スクロールACT** | 3本 | 完了 | 1px/2pxプリシフトBGによる60fps横スクロールと8×8視認性の両立 |",
    "| **縦・横シューティング** | 4本 | 完了 | 1pxスクロール＋BG波動砲による横4枚スプライト制限回避 |",
    "| **#6 落ち物パズル** | 4本 | 完了 | 縦24行フルハイト＋右サイドHUDでアーケード同等フィールド高を実現 |",
    "| **#5 固定画面ACT** | 4本 | 完了 | 8×8高密度設計による多段固定画面アーケードの1画面無縮小収容 |",
    "| **#1 探索型＆横ACT** | 3本 | 完了 | 部屋切替・多方向射撃・マップ探索を32KB Flat ROM内で60fps実現 |",
    "| **#7 バビロニアンキャッスル** | 2本 | 完了 | 迷路壁1タイル化と宝箱出現条件・ジャンプ物理の忠実再現 |",
    "| **#8 擬似3D** | 2本 | 完了 | 放射チェッカーボード＋斜め路面連続エッジで60fps擬似3Dを実証 |",
    "| **#4 パズルアクション** | 4本 | 完了 | 1D/2D 4px半マスBG合成で完全成立（バベルの塔のみ16×16必須と結論） |",
    "| **#9 テーブル＆ボードゲーム** | 20本 | 完了 | 60桁スリムHUD＋8×8〜32×16／細身3D立体造形で全20ジャンルを完走 |",
    "| **#10 スポーツゲーム（本報告書）** | **9本** | **一時ペンディング** | 競技場BG・16×16 3層スプライト・標的特化ミニゲームを実証。人体モーション・差別化・ゲーム性の3課題解決まで保留 |",
    f"| **PJ06 累計合計** | **{len(all_roms)}本** | **実機互換検収済** | **全57本が32KB Flat ROM・C-BIOS互換・60fps・実VRAM検収済み** |",
    "",
])

md_path = os.path.join(BASE_DIR, "PJ06_Sports_PoC_Report.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))


# ============================================================================
# 2. Generate Self-Contained HTML Report with All 26 Base64 VRAM Screenshots
# ============================================================================
def render_cards(group_code):
    out = []
    for t in [x for x in TITLES if x["group"] == group_code]:
        b64_main = png_b64(t["pngs"][0])
        subs = t["pngs"][1:]
        if not subs:
            imgs_html = f'<img src="data:image/png;base64,{b64_main}" alt="{html.escape(t["name"])}">'
        elif len(subs) == 1:
            imgs_html = (
                f'<img src="data:image/png;base64,{b64_main}" alt="{html.escape(t["name"])}">'
                f'<div class="sub-row sub-one">'
                f'<img class="sub-img" src="data:image/png;base64,{png_b64(subs[0])}" alt="{html.escape(subs[0])}">'
                f'</div>'
            )
        else:
            thumbs = "".join(
                f'<img class="sub-img" src="data:image/png;base64,{png_b64(p)}" alt="{html.escape(p)}">'
                for p in subs
            )
            row_cls = "sub-grid-2" if len(subs) >= 3 else "sub-row"
            imgs_html = (
                f'<img src="data:image/png;base64,{b64_main}" alt="{html.escape(t["name"])}">'
                f'<div class="{row_cls}">{thumbs}</div>'
            )

        badge_cls = (
            "badge-ok"
            if "◎" in t["eval"]
            else ("badge-warn" if "○" in t["eval"] else "badge-muted")
        )
        out.append(
            f"""    <div class="card">
      {imgs_html}
      <div class="card-body">
        <div class="card-title">{html.escape(t['id'])} {html.escape(t['name'])} <span class="jp-sub">（{html.escape(t['jp'])}）</span></div>
        <div class="card-rom"><code>build/{html.escape(t['rom'])}</code> ({t['used']:,}B / 32KB・{t['pct']:.1f}%・<code>{html.escape(t['vdp'])}</code>・<span class="{badge_cls}">{html.escape(t['eval'])}</span>)</div>
        <div class="card-desc">{html.escape(t['desc'])}</div>
      </div>
    </div>"""
        )
    return "\n".join(out)


spec_rows = []
for t in TITLES:
    badge_cls = (
        "badge-ok"
        if "◎" in t["eval"]
        else ("badge-warn" if "○" in t["eval"] else "badge-muted")
    )
    spec_rows.append(
        f"      <tr><td><strong>{html.escape(t['id'])}</strong></td>"
        f"<td><strong>{html.escape(t['name'])}</strong><br><span class=\"muted\">{html.escape(t['jp'])}</span></td>"
        f"<td><code>build/{html.escape(t['rom'])}</code></td>"
        f"<td>{t['used']:,}B ({t['pct']:.1f}%)</td>"
        f"<td><code>{html.escape(t['vdp'])}</code></td>"
        f"<td>{html.escape(t['scale'])}</td>"
        f"<td><span class=\"{badge_cls}\">{html.escape(t['eval'])}</span></td></tr>"
    )

backlog_sections_html = []
for cat_title, items in REMAINING_CATALOG:
    rows = "".join(
        f"      <tr><td><strong>{html.escape(cid)}</strong></td><td><strong>{html.escape(cname)}</strong></td><td>{html.escape(cdesc)}</td></tr>\n"
        for cid, cname, cdesc in items
    )
    backlog_sections_html.append(
        f"  <h3>{html.escape(cat_title)}</h3>\n"
        f"  <table>\n    <thead><tr><th style=\"width:80px\">#</th><th style=\"width:240px\">種目</th><th>MSX1検証メモ・設計ポテンシャル</th></tr></thead>\n    <tbody>\n{rows}    </tbody>\n  </table>"
    )

phase2_rows = "".join(
    f"      <tr><td><strong>{html.escape(cid)}</strong></td><td><strong>{html.escape(cname)}</strong></td><td>{html.escape(cdesc)}</td></tr>\n"
    for cid, cname, cdesc in PHASE2_COMICAL
)

html_doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>PJ06: MSX1 SCREEN 2 #10 スポーツゲーム PoC技術報告書（中間総括・一時ペンディング記録）</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; background: #0d1117; color: #e6edf3; margin: 0; padding: 32px; line-height: 1.65; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ font-size: 1.72rem; border-bottom: 2px solid #30363d; padding-bottom: 10px; color: #e3b341; }}
  h2 {{ font-size: 1.26rem; margin-top: 34px; border-left: 4px solid #e3b341; padding-left: 10px; color: #f0f6fc; }}
  h3 {{ font-size: 1.04rem; margin-top: 22px; color: #79c0ff; }}
  a {{ color: #58a6ff; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .meta {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 18px; margin: 16px 0 22px; font-size: 0.92rem; }}
  .meta span {{ display: inline-block; margin-right: 22px; margin-bottom: 4px; }}
  .status-pill {{ display: inline-block; background: rgba(227, 179, 65, 0.16); color: #e3b341; border: 1px solid #e3b341; border-radius: 999px; padding: 1px 10px; font-weight: 700; font-size: 0.85rem; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 18px 0 26px; }}
  .kpi {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 16px; text-align: center; }}
  .kpi-val {{ font-size: 1.50rem; font-weight: 800; color: #3fb950; }}
  .kpi-val.pending {{ color: #e3b341; }}
  .kpi-lbl {{ font-size: 0.82rem; color: #8b949e; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; margin: 16px 0; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; overflow: hidden; break-inside: avoid; }}
  .card img {{ width: 100%; display: block; image-rendering: pixelated; border-bottom: 1px solid #30363d; }}
  .sub-row {{ display: flex; gap: 4px; background: #0d1117; padding: 4px; border-bottom: 1px solid #30363d; }}
  .sub-row.sub-one .sub-img {{ width: 100% !important; }}
  .sub-row .sub-img {{ width: 50% !important; border-bottom: none !important; border-radius: 3px; }}
  .sub-grid-2 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 4px; background: #0d1117; padding: 4px; border-bottom: 1px solid #30363d; }}
  .sub-grid-2 .sub-img {{ width: 100% !important; border-bottom: none !important; border-radius: 3px; }}
  .card-body {{ padding: 12px 14px; }}
  .card-title {{ font-weight: 700; font-size: 1.0rem; color: #f0f6fc; }}
  .jp-sub {{ font-weight: 400; font-size: 0.88rem; color: #8b949e; }}
  .card-rom {{ font-size: 0.82rem; color: #79c0ff; margin: 4px 0 6px; }}
  .card-desc {{ font-size: 0.87rem; color: #c9d1d9; }}
  .muted {{ color: #8b949e; font-size: 0.84rem; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0 18px; font-size: 0.86rem; }}
  th, td {{ border: 1px solid #30363d; padding: 7px 9px; text-align: left; vertical-align: top; }}
  th {{ background: #161b22; color: #e3b341; }}
  code {{ background: #21262d; padding: 1px 5px; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.86em; }}
  .callout {{ background: #161b22; border-left: 4px solid #58a6ff; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.92rem; }}
  .callout-gold {{ background: #161b22; border-left: 4px solid #e3b341; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.92rem; }}
  .callout-red {{ background: #161b22; border-left: 4px solid #f85149; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.92rem; }}
  .tri-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 16px 0; }}
  .tri-box {{ background: #161b22; border: 1px solid #30363d; border-top: 3px solid #f85149; border-radius: 8px; padding: 14px 15px; break-inside: avoid; }}
  .tri-box.restart {{ border-top-color: #3fb950; }}
  .tri-head {{ font-weight: 700; color: #f0f6fc; margin-bottom: 6px; font-size: 0.96rem; }}
  .tri-text {{ font-size: 0.86rem; color: #c9d1d9; }}
  .badge-ok {{ color: #3fb950; font-weight: 700; }}
  .badge-warn {{ color: #e3b341; font-weight: 700; }}
  .badge-muted {{ color: #8b949e; font-weight: 700; }}
  @media print {{
    body {{ background: #fff; color: #111; padding: 14px; }}
    .card, .meta, .kpi, th, .callout, .callout-gold, .callout-red, .tri-box {{ background: #f6f8fa; border-color: #d0d7de; color: #111; }}
    h1, h2, .card-title, .tri-head {{ color: #111; }}
    .card-desc, .muted, .tri-text {{ color: #333; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>PJ06: MSX1 SCREEN 2 #10 スポーツゲーム PoC技術報告書（中間総括・一時ペンディング記録）</h1>
  <div class="meta">
    <span><strong>作成日:</strong> 2026-12-05</span>
    <span><strong>ステータス:</strong> <span class="status-pill">一時ペンディング（Pending）</span></span>
    <span><strong>環境:</strong> MSX1 (TMS9918A SCREEN 2 / PSG / 32KB Flat ROM / C-BIOS・実機互換)</span>
    <span><strong>検証範囲:</strong> #10 スポーツ 9 ROM（実VRAM検収PNG 全{total_pngs}枚埋込）＋ PJ06 累計 {len(all_roms)} ROM</span>
  </div>

  <div class="kpi-row">
    <div class="kpi"><div class="kpi-val">9 ROMs</div><div class="kpi-lbl">#10 スポーツ実装・検証数</div></div>
    <div class="kpi"><div class="kpi-val">{avg_used:,} B</div><div class="kpi-lbl">平均ROM使用量（32KB中 {avg_used/32768*100:.1f}%）</div></div>
    <div class="kpi"><div class="kpi-val">0 件</div><div class="kpi-lbl">TMS9918A カラークラッシュ</div></div>
    <div class="kpi"><div class="kpi-val pending">Pending</div><div class="kpi-lbl">3大課題解決後に再開（累計 {len(all_roms)} ROM）</div></div>
  </div>

  <h2>1. 一時ペンディング判断の背景：検証で明確になった「3大構造課題」と再開条件</h2>
  <div class="callout-red">
    <strong>核心所見（MSX1スポーツの明確な明暗）:</strong>
    9本のROM実装を通じて<strong>「競技場（プレイフィールド）のBG表現はMSX1 SCREEN 2でも市販品級に成立する」</strong>ことが実証された一方、<strong>「動きのある人間表現」「1980年代名作を超える独自性」「短期PoCでのゲーム性の深掘り」</strong>の3点が構造的な壁となっていることが判明したため、<code>#10</code> スポーツカテゴリはここで一旦ペンディングとし、解決手段を得た段階で再開する判断とした。
  </div>

  <div class="tri-grid">
    <div class="tri-box">
      <div class="tri-head">課題① 動きのある人間を描けない</div>
      <div class="tri-text">TMS9918Aの横4枚/走査線スプライト制限とコード内ASCII手動ドット絵（16×16 2〜3枚重ね）では、投球・スイング・ドリブル・フェイント等の複雑な人体フォームを生き生きと描き切るのに明確な上限がある。</div>
    </div>
    <div class="tri-box">
      <div class="tri-head">課題② 既存名作を超える要素が少ない</div>
      <div class="tri-text">『コナミのベースボール』『コナミのサッカー』『ファミスタ』等の完成された定番構造を素直に再現するだけでは、現代のMSX界に革命を起こす差別化フックや驚きを生み出しにくい。</div>
    </div>
    <div class="tri-box">
      <div class="tri-head">課題③ 高速PoCではゲーム性が出せない</div>
      <div class="tri-text">30種目横展開を前提とした短期検証サイクルでは、競技場と基本動作の成立は示せても、スポーツの本質である操作快感・読み合い・中毒性ある上達ループまで掘り下げる余白が取れない。</div>
    </div>
  </div>

  <div class="tri-grid">
    <div class="tri-box restart">
      <div class="tri-head">再開条件① 人体表現パイプライン刷新</div>
      <div class="tri-text">外部ドット絵スプライトシートの自動変換ツール導入、あるいは主戦場を <strong>MSX2（SCREEN 5＋HMMM高速転送・拡張スプライト）</strong> へ移行し、滑らかな多フレーム人体アニメを成立させる。</div>
    </div>
    <div class="tri-box restart">
      <div class="tri-head">再開条件② 既存枠を破る企画フック</div>
      <div class="tri-text">素直なリアル再現を脱却し、<strong>ローグライト／ビルド構築型スポーツ</strong>、<strong>極限の1on1読み合い特化</strong>、あるいは <strong>フェーズ2：MSX2コミカル超必殺スポーツ</strong> へ振り切る。</div>
    </div>
    <div class="tri-box restart">
      <div class="tri-head">再開条件③ 1〜2本集中チューニング</div>
      <div class="tri-text">30種目総花式ではなく、手触りと駆け引きを製品水準まで磨き込む <strong>少数精鋭1〜2タイトル集中体制</strong> へ転換して再始動する。</div>
    </div>
  </div>

  <h2>2. 実VRAM検証ギャラリー：Group A 野球の進化検証（初版 → 案A → 案B → PRO・4 ROM）</h2>
  <div class="grid">
{render_cards("A")}
  </div>

  <h2>3. 実VRAM検証ギャラリー：Group B 野球ミニゲーム特化展開（2 ROM）</h2>
  <div class="grid">
{render_cards("B")}
  </div>

  <h2>4. 実VRAM検証ギャラリー：Group C チーム球技・大型アリーナ検証（3 ROM）</h2>
  <div class="grid">
{render_cards("C")}
  </div>

  <h2>5. #10 スポーツ全9 ROM 実測スペック＆検証判定一覧</h2>
  <table>
    <thead>
      <tr><th>#</th><th>タイトル</th><th>ROMファイル</th><th>実使用量 / 32KB</th><th>VDPモード</th><th>表現スケール</th><th>判定</th></tr>
    </thead>
    <tbody>
{chr(10).join(spec_rows)}
    </tbody>
  </table>
  <p class="muted">※ <code>#10-2 ソフトボール</code> は <code>#10-1 野球</code> と表現・構造が重複するため検証対象外（スキップ）。</p>

  <h2>6. 市販MSX名作分析および本PoCで確立した技術資産</h2>
  <div class="callout-gold">
    <strong>市販MSX1 / MSX2ベンチマークからの結論:</strong>
    MSX1市販名作の <a href="https://www.msxgamesworld.com/software.php?id=430" target="_blank" rel="noopener">コナミのベースボール（1985・16KB）</a> や <a href="https://msx.memo.wiki/d/%BB%D4%C8%CE%A5%B2%A1%BC%A5%E0/%A5%B9%A5%DD%A1%BC%A5%C4" target="_blank" rel="noopener">プレイボール（1986・ソニー）</a> が確立した「16×16多層スプライト＋2画面切替」は <code>pj06_baseball_pro.rom</code> で完全実証した一方、本格的な大型表現と滑らかなスクロールは <a href="https://ja.wikipedia.org/wiki/%E6%BF%80%E7%AA%81%E3%83%9A%E3%83%8A%E3%83%B3%E3%83%88%E3%83%AC%E3%83%BC%E3%82%B9" target="_blank" rel="noopener">激突ペナントレース1/2（1988-89・MSX2 SCREEN 5/4）</a> や MSX2版ファミスタ（1989）の領域である。MSX1で突出するなら「人体描画に依存しない精密・物理系」へ、多人数球技や派手な演出を狙うなら MSX2 へ切り分けるのが合理的である。
  </div>
  <div class="callout">
    <strong>本PoCで確立し、今後の全MSX1/MSX2開発へ再利用できる5大技術資産:</strong><br>
    1. <strong><code>MSX1Emu</code> の実機準拠16×16スプライト＆横4枚/走査線制限シミュレーション</strong>（<code>VDP Reg 1 = $E2</code>・Early Clock・<code>max_sprites_on_line</code>自動検証）<br>
    2. <strong>プレイフィールド占有率96%・1行スリムHUD標準</strong>（Row 0の8pxのみHUD、残り23行を全面競技場化）<br>
    3. <strong>数理ベイク＆自動タイル重複排除アリーナ生成</strong>（512×160サッカー場を92ユニークマップタイル／106スロット、384×160バスケ木目コートを140ユニークマップタイル／154スロットに圧縮）<br>
    4. <strong>段違いYレーン初期配置（静止時 <code>max_spr=4</code> 保証）＋毎フレームSATローテーション</strong><br>
    5. <strong>BG動的表現（32×48巨砲打者切替・ストラックアウト2枚抜きVRAM直接破壊・Row 23ライブ戦術レーダー）</strong>
  </div>

  <h2>7. 未着手候補バックログ（再開時のMSX1適性マップ：残25種目＋フェーズ2 コミカル8案）</h2>
{chr(10).join(backlog_sections_html)}

  <h3>フェーズ2（MSX2拡張候補）：コミカル・超必殺スポーツ 8企画</h3>
  <table>
    <thead><tr><th style="width:80px">#</th><th style="width:240px">企画案</th><th>MSX2拡張による差別化フック</th></tr></thead>
    <tbody>
{phase2_rows}    </tbody>
  </table>

  <h2>8. PJ06 プロジェクト累計進捗（全10カテゴリ・全{len(all_roms)} ROM）</h2>
  <table>
    <thead>
      <tr><th>カテゴリ</th><th>ROM数</th><th>ステータス</th><th>主な技術成果・結論</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>ベース：アクションRPG</strong></td><td>2本</td><td><span class="badge-ok">完了</span></td><td>2pxスムーズスクロール・Bank 2固定スリムHUDの標準基盤を確立</td></tr>
      <tr><td><strong>横スクロールACT</strong></td><td>3本</td><td><span class="badge-ok">完了</span></td><td>1px/2pxプリシフトBGによる60fps横スクロールと8×8視認性の両立</td></tr>
      <tr><td><strong>縦・横シューティング</strong></td><td>4本</td><td><span class="badge-ok">完了</span></td><td>1pxスクロール・BG波動砲による横4枚スプライト制限回避</td></tr>
      <tr><td><strong>#6 落ち物パズル</strong></td><td>4本</td><td><span class="badge-ok">完了</span></td><td>縦24行フルハイト＋右サイドHUDでアーケード同等フィールド高を確保</td></tr>
      <tr><td><strong>#5 固定画面ACT</strong></td><td>4本</td><td><span class="badge-ok">完了</span></td><td>8×8高密度レイアウトによる多段固定画面アーケードの1画面無縮小収容</td></tr>
      <tr><td><strong>#1 探索型＆横ACT</strong></td><td>3本</td><td><span class="badge-ok">完了</span></td><td>部屋切替・多方向射撃・マップ探索を32KB Flat ROM内で60fps実現</td></tr>
      <tr><td><strong>#7 バビロニアンキャッスル</strong></td><td>2本</td><td><span class="badge-ok">完了</span></td><td>迷路壁1タイル化と宝箱出現条件・ジャンプ物理の忠実再現</td></tr>
      <tr><td><strong>#8 擬似3D</strong></td><td>2本</td><td><span class="badge-ok">完了</span></td><td>放射チェッカーボード＋斜め路面連続エッジで60fps擬似3Dを実証</td></tr>
      <tr><td><strong>#4 パズルアクション</strong></td><td>4本</td><td><span class="badge-ok">完了</span></td><td>1D/2D 4px半マスBG合成で完全成立（バベルの塔のみ16×16必須）</td></tr>
      <tr><td><strong>#9 テーブル＆ボードゲーム</strong></td><td>20本</td><td><span class="badge-ok">完了</span></td><td>60桁スリムHUD＋8×8〜32×16／細身3D立体造形で全20ジャンル完走</td></tr>
      <tr><td><strong>#10 スポーツゲーム（本報告書）</strong></td><td><strong>9本</strong></td><td><span class="badge-warn">一時ペンディング</span></td><td>競技場BG・16×16 3層スプライト・標的特化ミニゲームを実証。3大構造課題の突破手段確保まで保留</td></tr>
      <tr><td><strong>PJ06 累計合計</strong></td><td><strong>{len(all_roms)}本</strong></td><td><span class="badge-ok">実VRAM検収済</span></td><td>全{len(all_roms)}本が32KB Flat ROM・C-BIOS互換・60fps・実VRAM目視検収完了</td></tr>
    </tbody>
  </table>
</div>
</body>
</html>
"""

html_path = os.path.join(BASE_DIR, "PJ06_Sports_PoC_Report.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_doc)

print(f"Generated MD  : {md_path} ({os.path.getsize(md_path):,}B)")
print(
    f"Generated HTML: {html_path} ({os.path.getsize(html_path):,}B, {total_pngs} embedded SCREEN 2 PNGs)"
)
