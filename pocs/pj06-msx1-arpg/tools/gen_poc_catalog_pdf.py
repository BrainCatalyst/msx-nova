#!/usr/bin/env python3
"""
Generate a clean, complete A4 PDF catalog of ALL 160 PJ06 PoC ROMs:
  - Domains D1..D13 (112 ROMs from gen_master_report.py)
  - Domain D14: WAVE 11 (7 ROMs)
  - Domain D15: MSX-DOOM Challenge (6 ROMs)
  - Domain D16: NOVA_PUZZLE Packs 1..7 (35 ROMs)
Outputs: PJ06_All_PoC_Catalog.pdf
"""
import ast
import glob
import json
import os
import subprocess
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
BUILD_DIR = os.path.join(BASE_DIR, "build")
OUT_PDF = os.path.join(BASE_DIR, "PJ06_All_PoC_Catalog.pdf")


def rom_used_bytes(fn):
    data = open(os.path.join(BUILD_DIR, fn), "rb").read()
    pad = data[-1]
    p1_end = 0x4000
    while p1_end > 0 and data[p1_end - 1] == pad:
        p1_end -= 1
    p2_end = 0x8000
    while p2_end > 0x4000 and data[p2_end - 1] == pad:
        p2_end -= 1
    if p2_end == 0x4000:
        return p1_end
    if p1_end < 0x3F00:
        return p1_end + (p2_end - 0x4000)
    return p2_end


def load_master_domains():
    """Extract DOMAINS list from tools/gen_master_report.py safely without running its top-level asserts."""
    src = open(os.path.join(BASE_DIR, "tools", "gen_master_report.py"), "r", encoding="utf-8").read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "DOMAINS":
                    return ast.literal_eval(node.value)
    raise RuntimeError("DOMAINS not found in gen_master_report.py")


EXTRA_DOMAINS = [
    {
        "code": "D14",
        "title": "領域 14：WAVE 11（世界のアソビ大全 補完パック）",
        "subtitle": "7 ROM・完了（60.0 FPS 超過0）",
        "items": [
            ("W11-1", "DARTS 301 CLUB 86（ダーツ）", "pj06_darts.rom", "", "◎ 合格", "2軸タイミング照準＋301減点＋刺さりダーツ描画・実Z80 60.0 FPS"),
            ("W11-2", "BOWLING PRO 86（ボウリング）", "pj06_bowling.rom", "", "◎ 合格", "X位置＋スピン狙い・メープルレーン投球・10ピン物理倒壊"),
            ("W11-3", "AIR HOCKEY 86（エアホッケー）", "pj06_airhockey.rom", "", "◎ 合格", "高速パック跳ね返り＋CPU対戦・Pure-Transfer 60.0 FPS"),
            ("W11-4", "LUDO CLUB 86（ルドー）", "pj06_ludo.rom", "", "◎ 合格", "サイコロ＋4駒周回・追い抜き撃破＋安全マス・CPU対戦"),
            ("W11-5", "MEMORY MATCH 86（神経衰弱）", "pj06_memory.rom", "", "◎ 合格", "4×4トランプ記憶めくり＋CPU記憶AI・ペア得点競争"),
            ("W11-6", "DAIFUGO 86（大富豪）", "pj06_daifugo.rom", "", "◎ 合格", "手札出し・強さ比較・パス・革命/あがり判定付きCPU対戦"),
            ("W11-7", "SPEED CARDS 86（スピード）", "pj06_speed.rom", "", "◎ 合格", "左右台札±1リアルタイム早出し＋手詰まり同時めくり"),
        ],
    },
    {
        "code": "D15",
        "title": "領域 15：MSX-DOOM Challenge（E1M1: HANGAR 86）",
        "subtitle": "6 ROM・完了（MSX1 SC2 V1-V3 / MSX2 SC5 V1 / SC4 V2-V3）",
        "items": [
            ("DOOM-1A", "MSX-DOOM MSX1 V1（32×48 動的PGT+CT）", "pj06_doom_ch1.rom", "", "○ 初期実証", "MSX1 SC2 初期2.5D（7.61 FPS）・E1M1 6セクター/鍵扉/敵AI実装"),
            ("DOOM-1B", "MSX-DOOM MSX1 V2（24×40 額縁ディザ）", "pj06_doom_ch1_v2.rom", "", "○ 視認性改善", "点描ディザ＋黒混合遠景減光（10.10 FPS）・動的CT限界を確認"),
            ("DOOM-1C", "MSX-DOOM MSX1 V3（32×12 PNT単一書換）", "pj06_doom_ch1_v3.rom", "", "◎ 到達点", "PNT 448B VBLANK 1回完結で26.97 FPS・カラークラッシュ0%達成"),
            ("DOOM-2A", "MSX-DOOM MSX2 V1（SCREEN 5 HMMM/LMMM）", "pj06_doom_msx2.rom", "", "◎ 高精細", "64列×1px精度・8種壁テクスチャ・完全16色LMMM（11.40 FPS）"),
            ("DOOM-2B", "MSX-DOOM MSX2 V2（SCREEN 4 激ペナ2方式）", "pj06_doom_msx2_v2.rom", "", "◎ 高速化", "PNTハード2面切替＋Sprite Mode 2・4px半タイル（19.92 FPS）"),
            ("DOOM-2C", "MSX-DOOM MSX2 V3（SCREEN 4 奥行き強化版）", "pj06_doom_msx2_v3.rom", "", "◎◎ 最適解", "4段減光・4位相移動パース・黒目地AO・32×32 LOD（18.69 FPS）"),
        ],
    },
    {
        "code": "D16-P1",
        "title": "領域 16-1：NOVA_PUZZLE Pack 1（定番系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ1-1", "FIFTEEN 86（15パズル）", "pj06_fifteen.rom", "", "◎ 合格", "4×4スライドパズル・ソルバビリティ保証シャッフル・手数カウント"),
            ("PZ1-2", "SAMEGAME 86（さめがめ）", "pj06_samegame.rom", "", "◎ 合格", "同色連結ブロック消去＋重力落下＆左詰め・連鎖スコア計算"),
            ("PZ1-3", "LIGHT UP 86（美術館）", "pj06_lightup.rom", "", "◎ 合格", "十字照明レイキャスト・重複照射禁止＆数字壁制約チェック"),
            ("PZ1-4", "TENTS 86（テントと木）", "pj06_tents.rom", "", "◎ 合格", "木への隣接配置・テント同士非接触・行列数一致リアルタイム検証"),
            ("PZ1-5", "SUDOKU 86（数独 4×4/9×9）", "pj06_sudoku.rom", "", "◎ 合格", "固定ヒント保護・行/列/ブロック重複リアルタイムエラー検出"),
        ],
    },
    {
        "code": "D16-P2",
        "title": "領域 16-2：NOVA_PUZZLE Pack 2（ロジック系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ2-1", "HITORI 86（ひとりにしてくれ）", "pj06_hitori.rom", "", "◎ 合格", "黒マス非隣接・行列重複排除・BFS白マス連結検証"),
            ("PZ2-2", "SLANT 86（ごきげんななめ）", "pj06_slant.rom", "", "◎ 合格", "斜線配置・頂点次数一致＆閉ループ禁止のグラフ検証"),
            ("PZ2-3", "BRIDGES 86（橋をかけろ）", "pj06_bridges.rom", "", "◎ 合格", "1重/2重橋架設・交差禁止・全島連結BFS検証"),
            ("PZ2-4", "MOSAIC 86（モザイク）", "pj06_mosaic.rom", "", "◎ 合格", "3×3近傍黒マス数ヒント一致判定（白/黒/未定）"),
            ("PZ2-5", "NET 86（ネット回転パズル）", "pj06_net.rom", "", "◎ 合格", "4×4パイプ90°回転・サーバー起点BFS通電判定"),
        ],
    },
    {
        "code": "D16-P3",
        "title": "領域 16-3：NOVA_PUZZLE Pack 3（数学・制約系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ3-1", "UNEQUAL 86（不等号ナンプレ）", "pj06_unequal.rom", "", "◎ 合格", "ラテン方陣＋隣接不等号制約のリアルタイム検証"),
            ("PZ3-2", "KEEN 86（ケンクル）", "pj06_keen.rom", "", "◎ 合格", "4×4ラテン方陣＋加減乗除ケージ目標値リアルタイム計算"),
            ("PZ3-3", "TOWERS 86（ビルディングパズル）", "pj06_towers.rom", "", "◎ 合格", "上下左右4方向からのビル視認数カウント＆重複判定"),
            ("PZ3-4", "RANGE 86（黒どこ）", "pj06_range.rom", "", "◎ 合格", "白マス4方向可視距離合計一致・黒非隣接・白連結検証"),
            ("PZ3-5", "DOMINOSA 86（ドミノサ）", "pj06_dominosa.rom", "", "◎ 合格", "数字格子への0-0〜3-3全10種ドミノ重複なしペアリング"),
        ],
    },
    {
        "code": "D16-P4",
        "title": "領域 16-4：NOVA_PUZZLE Pack 4（経路・空間系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ4-1", "PEARL 86（ましゅ）", "pj06_pearl.rom", "", "◎ 合格", "白丸直進＋片側曲折・黒丸直角＋両側直進の単一閉ループ検証"),
            ("PZ4-2", "TRACKS 86（線路敷設）", "pj06_tracks.rom", "", "◎ 合格", "A→B単一経路接続＋行列線路数一致のリアルタイム検証"),
            ("PZ4-3", "SIGNPOST 86（道標チェイン）", "pj06_signpost.rom", "", "◎ 合格", "矢印方向レイ上の連続番号チェイン1..16接続検証"),
            ("PZ4-4", "INERTIA 86（氷上滑走）", "pj06_inertia.rom", "", "◎ 合格", "8方向氷上滑走物理・停止点・地雷回避・全ジェム回収"),
            ("PZ4-5", "GALAXIES 86（天体ショー）", "pj06_galaxies.rom", "", "◎ 合格", "星中心180°点対称領域分割・連結性＆重複なし検証"),
        ],
    },
    {
        "code": "D16-P5",
        "title": "領域 16-5：NOVA_PUZZLE Pack 5（盤面操作・色彩系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ5-1", "FLIP 86（ライツアウト）", "pj06_flip.rom", "", "◎ 合格", "4×4十字反転パズル・全消灯クリア判定・手数計測"),
            ("PZ5-2", "FLOOD 86（フラッドイット）", "pj06_flood.rom", "", "◎ 合格", "6×6 4色BFS洪水塗潰し・規定手数以内全盤面単色化"),
            ("PZ5-3", "SIXTEEN 86（トーラス16スライド）", "pj06_sixteen.rom", "", "◎ 合格", "4×4端ループ行・列スライドによる1..16昇順整列"),
            ("PZ5-4", "TWIDDLE 86（2×2回転整列）", "pj06_twiddle.rom", "", "◎ 合格", "3×3盤面の2×2ブロック時計/反時計回転による1..9整列"),
            ("PZ5-5", "CUBE 86（立方体転がし塗装）", "pj06_cube.rom", "", "◎ 合格", "6面回転行列による盤面↔底面青ペイント転写・全6面青化"),
        ],
    },
    {
        "code": "D16-P6",
        "title": "領域 16-6：NOVA_PUZZLE Pack 6（領域分割・制約配置系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ6-1", "UNRULY 86（白黒バランス）", "pj06_unruly.rom", "", "◎ 合格", "4×4白黒均等・3連続禁止のリアルタイム制約検証"),
            ("PZ6-2", "FILLING 86（ナンバーリンク/フィルオミノ）", "pj06_filling.rom", "", "◎ 合格", "BFS連結成分サイズ＝セル数字（1..4）一致検証"),
            ("PZ6-3", "RECTANGLES 86（四角に切れ）", "pj06_rectangles.rom", "", "◎ 合格", "全セル被覆・重なりなし・矩形面積＝内包数字1個検証"),
            ("PZ6-4", "MAGNETS 86（磁石パズル）", "pj06_magnets.rom", "", "◎ 合格", "ドミノ+/-配置・同極非隣接・行列+/-数一致検証"),
            ("PZ6-5", "MAP 86（四色問題）", "pj06_map.rom", "", "◎ 合格", "不定形8〜9領域への4色塗り分け（隣接同色禁止）"),
        ],
    },
    {
        "code": "D16-P7",
        "title": "領域 16-7：NOVA_PUZZLE Pack 7（光学・推理・ネットワーク系 5本）",
        "subtitle": "5 ROM・完了（60.0 FPS / 0 Color Clash）",
        "items": [
            ("PZ7-1", "NETSLIDE 86（トーラスパイプスライド）", "pj06_netslide.rom", "", "◎ 合格", "4×4環状行・列スライド＋サーバー起点BFS通電判定"),
            ("PZ7-2", "PALISADE 86（パリセード）", "pj06_palisade.rom", "", "◎ 合格", "4×4辺境界切替＋サイズ4×4領域分割BFS＆手掛かり検証"),
            ("PZ7-3", "BLACKBOX 86（ブラックボックス）", "pj06_blackbox.rom", "", "◎ 合格", "6×6外周24ポートレーザー照射（H/R/1..9）＋4ボール推理"),
            ("PZ7-4", "UNDEAD 86（アンデッド）", "pj06_undead.rom", "", "◎ 合格", "4×4斜め鏡迷路レイキャスト視認数からG/V/Z配置を推理"),
            ("PZ7-5", "UNTANGLE 86（平面グラフ交差解消）", "pj06_untangle.rom", "", "◎ 合格", "6頂点グラフ移動・24px/frame分割Bresenham描画＋交差数判定"),
        ],
    },
]


def main():
    master = load_master_domains()
    all_domains = master + EXTRA_DOMAINS

    disk_roms = sorted(
        os.path.basename(p) for p in glob.glob(os.path.join(BUILD_DIR, "pj06_*.rom"))
    )

    payload_domains = []
    listed_roms = []
    for d in all_domains:
        rows = []
        used_sum = 0
        for cid, name, rom, _png, verdict, desc in d["items"]:
            used = rom_used_bytes(rom)
            used_sum += used
            listed_roms.append(rom)
            rows.append({
                "id": cid,
                "name": name,
                "rom": rom,
                "used": used,
                "pct": f"{used / 32768 * 100:.1f}%",
                "verdict": verdict,
                "desc": desc,
            })
        avg_b = used_sum // len(rows)
        payload_domains.append({
            "code": d["code"],
            "title": d["title"],
            "subtitle": d["subtitle"],
            "count": len(rows),
            "avg_bytes": avg_b,
            "avg_pct": f"{avg_b / 32768 * 100:.1f}%",
            "items": rows,
        })

    assert sorted(listed_roms) == disk_roms, f"ROM mismatch: {set(listed_roms) ^ set(disk_roms)}"

    total_roms = len(listed_roms)
    total_avg = sum(r["used"] for d in payload_domains for r in d["items"]) // total_roms
    data = {
        "title": f"PJ06 全PoCアイテム 完全カタログ（全{total_roms} ROM）",
        "subtitle": "MSX1 SCREEN 2 / MSX2 SCREEN 4・5 32KB Flat ROM 実機検証アーカイブ（2026-12-08）",
        "total_roms": total_roms,
        "total_avg": total_avg,
        "total_avg_pct": f"{total_avg / 32768 * 100:.1f}%",
        "domains": payload_domains,
    }

    json_path = "/tmp/pj06_catalog_160.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    swift_code = r'''
import Foundation
import CoreGraphics
import CoreText

struct Item: Decodable {
    let id: String
    let name: String
    let rom: String
    let used: Int
    let pct: String
    let verdict: String
    let desc: String
}

struct Domain: Decodable {
    let code: String
    let title: String
    let subtitle: String
    let count: Int
    let avg_bytes: Int
    let avg_pct: String
    let items: [Item]
}

struct Catalog: Decodable {
    let title: String
    let subtitle: String
    let total_roms: Int
    let total_avg: Int
    let total_avg_pct: String
    let domains: [Domain]
}

let jsonData = try Data(contentsOf: URL(fileURLWithPath: "/tmp/pj06_catalog_160.json"))
let catalog = try JSONDecoder().decode(Catalog.self, from: jsonData)
let outURL = URL(fileURLWithPath: "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06/PJ06_All_PoC_Catalog.pdf") as CFURL

let pageW: CGFloat = 595.0
let pageH: CGFloat = 842.0
let marginL: CGFloat = 28.0
let marginR: CGFloat = 28.0
let contentW: CGFloat = pageW - marginL - marginR
let topY: CGFloat = pageH - 34.0
let bottomY: CGFloat = 34.0

var mediaBox = CGRect(x: 0, y: 0, width: pageW, height: pageH)
guard let ctx = CGContext(outURL, mediaBox: &mediaBox, nil) else {
    fatalError("Failed to create PDF context")
}

let fTitle = CTFontCreateWithName("HiraginoSans-W6" as CFString, 15, nil)
let fSub = CTFontCreateWithName("HiraginoSans-W3" as CFString, 8.5, nil)
let fSec = CTFontCreateWithName("HiraginoSans-W6" as CFString, 9.5, nil)
let fSecSub = CTFontCreateWithName("HiraginoSans-W3" as CFString, 7.5, nil)
let fTh = CTFontCreateWithName("HiraginoSans-W6" as CFString, 7.0, nil)
let fBody = CTFontCreateWithName("HiraginoSans-W3" as CFString, 6.8, nil)
let fBodyBold = CTFontCreateWithName("HiraginoSans-W6" as CFString, 6.8, nil)
let fMono = CTFontCreateWithName("Menlo-Regular" as CFString, 6.4, nil)
let fFooter = CTFontCreateWithName("HiraginoSans-W3" as CFString, 7.0, nil)

func rgb(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ a: CGFloat = 1.0) -> CGColor {
    return CGColor(red: r/255.0, green: g/255.0, blue: b/255.0, alpha: a)
}

let cNavy = rgb(18, 28, 45)
let cGold = rgb(212, 160, 23)
let cBorder = rgb(208, 215, 222)
let cRowAlt = rgb(246, 248, 250)
let cSecBg = rgb(235, 241, 248)
let cText = rgb(24, 28, 34)
let cMuted = rgb(95, 105, 118)
let cGreen = rgb(22, 128, 60)
let cAmber = rgb(176, 110, 0)
let cRed = rgb(185, 45, 45)
let cWhite = rgb(255, 255, 255)

func drawText(_ text: String, x: CGFloat, y: CGFloat, font: CTFont, color: CGColor, maxW: CGFloat = 1000) {
    let attr = [kCTFontAttributeName: font, kCTForegroundColorAttributeName: color] as CFDictionary
    let astr = CFAttributedStringCreate(nil, text as CFString, attr)!
    let line = CTLineCreateWithAttributedString(astr)
    ctx.saveGState()
    ctx.clip(to: CGRect(x: x, y: y - 4, width: maxW, height: 18))
    ctx.textPosition = CGPoint(x: x, y: y)
    CTLineDraw(line, ctx)
    ctx.restoreGState()
}

func wrapHeight(_ text: String, font: CTFont, width: CGFloat) -> CGFloat {
    let attr = [kCTFontAttributeName: font] as CFDictionary
    let astr = CFAttributedStringCreate(nil, text as CFString, attr)!
    let fs = CTFramesetterCreateWithAttributedString(astr)
    let sz = CTFramesetterSuggestFrameSizeWithConstraints(fs, CFRangeMake(0, 0), nil, CGSize(width: width, height: 1000), nil)
    return ceil(sz.height)
}

func drawWrapped(_ text: String, rect: CGRect, font: CTFont, color: CGColor) {
    let attr = [kCTFontAttributeName: font, kCTForegroundColorAttributeName: color] as CFDictionary
    let astr = CFAttributedStringCreate(nil, text as CFString, attr)!
    let fs = CTFramesetterCreateWithAttributedString(astr)
    let path = CGPath(rect: rect, transform: nil)
    let frame = CTFramesetterCreateFrame(fs, CFRangeMake(0, 0), path, nil)
    CTFrameDraw(frame, ctx)
}

var pageNum = 0
var curY: CGFloat = topY

func beginPage() {
    pageNum += 1
    ctx.beginPDFPage(nil)
    curY = topY
    // Footer
    ctx.setStrokeColor(cBorder)
    ctx.setLineWidth(0.5)
    ctx.move(to: CGPoint(x: marginL, y: 26))
    ctx.addLine(to: CGPoint(x: pageW - marginR, y: 26))
    ctx.strokePath()
    drawText("PJ06 全PoCアイテム 完全カタログ（全\(catalog.total_roms) ROM）", x: marginL, y: 15, font: fFooter, color: cMuted, maxW: 380)
    drawText("Page \(pageNum)", x: pageW - marginR - 45, y: 15, font: fFooter, color: cMuted, maxW: 50)
}

func endPage() {
    ctx.endPDFPage()
}

func ensureSpace(_ needed: CGFloat, onNewPage: (() -> Void)? = nil) {
    if curY - needed < bottomY {
        endPage()
        beginPage()
        onNewPage?()
    }
}

// Column widths (sum = 539)
let colW: [CGFloat] = [44, 128, 102, 66, 60, 139]
let colX: [CGFloat] = {
    var xs: [CGFloat] = [marginL]
    for w in colW.dropLast() { xs.append(xs.last! + w) }
    return xs
}()

func drawTableHeader() {
    let h: CGFloat = 16
    ctx.setFillColor(cNavy)
    ctx.fill(CGRect(x: marginL, y: curY - h, width: contentW, height: h))
    let headers = ["ID", "タイトル", "ROMファイル", "使用量", "判定", "主な実証内容・技術ポイント"]
    for i in 0..<headers.count {
        drawText(headers[i], x: colX[i] + 3, y: curY - 11.5, font: fTh, color: cWhite, maxW: colW[i] - 5)
    }
    curY -= h
}

// --- Page 1: Title Banner + Summary Table ---
beginPage()

let bannerH: CGFloat = 46
ctx.setFillColor(cNavy)
ctx.fill(CGRect(x: marginL, y: curY - bannerH, width: contentW, height: bannerH))
ctx.setFillColor(cGold)
ctx.fill(CGRect(x: marginL, y: curY - bannerH, width: 5, height: bannerH))
drawText(catalog.title, x: marginL + 14, y: curY - 21, font: fTitle, color: cWhite, maxW: contentW - 24)
drawText(catalog.subtitle + " ／ 平均容量: \(catalog.total_avg)B (\(catalog.total_avg_pct))", x: marginL + 14, y: curY - 37, font: fSub, color: rgb(205, 214, 226), maxW: contentW - 24)
curY -= (bannerH + 12)

// Summary by Domain
drawText("■ 領域・パック別サマリー（全\(catalog.domains.count)グループ / 合計 \(catalog.total_roms) ROM）", x: marginL, y: curY - 10, font: fSec, color: cNavy, maxW: contentW)
curY -= 16

let sColW: [CGFloat] = [42, 330, 40, 77, 50]
let sColX: [CGFloat] = {
    var xs: [CGFloat] = [marginL]
    for w in sColW.dropLast() { xs.append(xs.last! + w) }
    return xs
}()

func drawSummaryHeader() {
    let h: CGFloat = 15
    ctx.setFillColor(cNavy)
    ctx.fill(CGRect(x: marginL, y: curY - h, width: contentW, height: h))
    let hs = ["コード", "領域・パック名称", "本数", "平均容量 / 32KB", "状態"]
    for i in 0..<hs.count {
        drawText(hs[i], x: sColX[i] + 3, y: curY - 11, font: fTh, color: cWhite, maxW: sColW[i] - 5)
    }
    curY -= h
}

drawSummaryHeader()
for (idx, d) in catalog.domains.enumerated() {
    let rowH: CGFloat = 13.5
    ensureSpace(rowH, onNewPage: drawSummaryHeader)
    if idx % 2 == 1 {
        ctx.setFillColor(cRowAlt)
        ctx.fill(CGRect(x: marginL, y: curY - rowH, width: contentW, height: rowH))
    }
    ctx.setStrokeColor(cBorder)
    ctx.setLineWidth(0.4)
    ctx.stroke(CGRect(x: marginL, y: curY - rowH, width: contentW, height: rowH))
    drawText(d.code, x: sColX[0] + 3, y: curY - 10, font: fBodyBold, color: cNavy, maxW: sColW[0] - 5)
    drawText(d.title, x: sColX[1] + 3, y: curY - 10, font: fBody, color: cText, maxW: sColW[1] - 5)
    drawText("\(d.count)本", x: sColX[2] + 3, y: curY - 10, font: fBodyBold, color: cText, maxW: sColW[2] - 5)
    drawText("\(d.avg_bytes)B (\(d.avg_pct))", x: sColX[3] + 3, y: curY - 10, font: fBody, color: cText, maxW: sColW[3] - 5)
    let st = d.code == "D5" ? "保留" : "完了"
    let stCol = d.code == "D5" ? cAmber : cGreen
    drawText(st, x: sColX[4] + 3, y: curY - 10, font: fBodyBold, color: stCol, maxW: sColW[4] - 5)
    curY -= rowH
}

curY -= 14

// --- Full 160 ROM Catalog ---
for d in catalog.domains {
    // Domain section header + table header + at least 1 row
    ensureSpace(46)
    let secH: CGFloat = 17
    ctx.setFillColor(cSecBg)
    ctx.fill(CGRect(x: marginL, y: curY - secH, width: contentW, height: secH))
    ctx.setFillColor(cGold)
    ctx.fill(CGRect(x: marginL, y: curY - secH, width: 3, height: secH))
    drawText("\(d.title)  [\(d.count) ROM / 平均 \(d.avg_bytes)B (\(d.avg_pct))]", x: marginL + 7, y: curY - 12, font: fSec, color: cNavy, maxW: contentW - 12)
    curY -= secH

    drawTableHeader()

    for (idx, item) in d.items.enumerated() {
        let nameH = wrapHeight(item.name, font: fBodyBold, width: colW[1] - 6)
        let descH = wrapHeight(item.desc, font: fBody, width: colW[5] - 6)
        let rowH = max(14.0, max(nameH, descH) + 5.0)

        ensureSpace(rowH, onNewPage: {
            drawText("\(d.title)（続き）", x: marginL, y: curY - 10, font: fSecSub, color: cMuted, maxW: contentW)
            curY -= 13
            drawTableHeader()
        })

        if idx % 2 == 1 {
            ctx.setFillColor(cRowAlt)
            ctx.fill(CGRect(x: marginL, y: curY - rowH, width: contentW, height: rowH))
        }
        ctx.setStrokeColor(cBorder)
        ctx.setLineWidth(0.35)
        ctx.stroke(CGRect(x: marginL, y: curY - rowH, width: contentW, height: rowH))
        for cx in colX.dropFirst() {
            ctx.move(to: CGPoint(x: cx, y: curY))
            ctx.addLine(to: CGPoint(x: cx, y: curY - rowH))
            ctx.strokePath()
        }

        drawText(item.id, x: colX[0] + 3, y: curY - 10, font: fBodyBold, color: cNavy, maxW: colW[0] - 5)
        drawWrapped(item.name, rect: CGRect(x: colX[1] + 3, y: curY - rowH + 2, width: colW[1] - 6, height: rowH - 4), font: fBodyBold, color: cText)
        drawText(item.rom, x: colX[2] + 3, y: curY - 10, font: fMono, color: rgb(25, 90, 160), maxW: colW[2] - 5)
        drawText("\(item.used)B (\(item.pct))", x: colX[3] + 3, y: curY - 10, font: fBody, color: cText, maxW: colW[3] - 5)

        let vCol = item.verdict.contains("◎") ? cGreen : (item.verdict.contains("○") ? cAmber : cRed)
        drawText(item.verdict, x: colX[4] + 3, y: curY - 10, font: fBodyBold, color: vCol, maxW: colW[4] - 5)
        drawWrapped(item.desc, rect: CGRect(x: colX[5] + 3, y: curY - rowH + 2, width: colW[5] - 6, height: rowH - 4), font: fBody, color: cText)

        curY -= rowH
    }
    curY -= 8
}

endPage()
ctx.closePDF()
print("PDF_GENERATED_PAGES=\(pageNum)")
'''

    swift_path = "/tmp/render_pj06_pdf.swift"
    with open(swift_path, "w", encoding="utf-8") as f:
        f.write(swift_code)

    res = subprocess.run(["swift", swift_path], capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    print(res.stdout.strip())
    print(f"Saved PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
