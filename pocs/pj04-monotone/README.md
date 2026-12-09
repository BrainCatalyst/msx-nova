# SHARD OF THE ECLIPSE (MSX2 SCREEN 5 JRPG)

MSX2（V9938 SCREEN 5 / 128KB VRAM / PSG 3ch / C-BIOS互換）で動作する、全4章完結の王道コマンド型ダークファンタジーJRPGプロトタイプです。

## フォルダ構成

```text
NOVA_RPGTEST/
├── Makefile                  # 256KB ASCII8 MegaROM ビルド定義
├── README.md                 # 本ドキュメント
├── src/                      # Z80アセンブリソース (sjasmplus)
│   ├── main.asm              # 初期化・バンク定義・メインループ・チートモード
│   ├── vdp.asm               # V9938 SCREEN 5 制御・VRAM転送
│   ├── ui.asm                # 3領域固定UI・6x8フォント・8x8アイコン
│   ├── map.asm               # 12x12タイルマップ・スクロール・5x5暗闇描画
│   ├── battle.asm            # メニュー・ショップ・戦闘・タイトル/エンディング
│   └── sound.asm             # PSG 3ch BGM/SEドライバ
├── assets/                   # 変換済みバイナリ＆パレット (palette.inc, *.bin)
├── tools/                    # アセット生成＆アセンブラ
│   ├── sjasmplus             # Z80クロスアセンブラ v1.24.1
│   ├── gen_assets.py         # パレット・フォント・アイコン・マップタイル・自キャラ生成
│   ├── gen_battle_assets.py  # 黒基調戦闘背景5種生成
│   └── gen_maps.py           # 全14マップ生成 (Ch1/Ch2/Ch3-Final)
├── build/                    # ビルド成果物
│   ├── shard_of_the_eclipse.rom  # 完成ROM (256KB ASCII8)
│   └── listing.lst           # アセンブラリスト
└── docs/                     # 仕様書・攻略ガイドPDF・総括レポート・素材元絵
    ├── PROJECT_SUMMARY.pdf   # 成果・制約・採用技術・次期ToDO総括
    ├── GUIDE_CH1.pdf         # 第1章 攻略チャート
    ├── GUIDE_CH2.pdf         # 第2章 攻略チャート
    ├── GUIDE_CH3_FINAL.pdf   # 第3章・最終章 攻略チャート
    ├── SPEC.md               # 基本仕様書
    └── image.jpeg            # モンスタードット絵元シート
```

## ビルド方法

```bash
make clean && make
```

`build/shard_of_the_eclipse.rom`（262,144 bytes / ASCII8 MegaROM）が生成されます。

## テストプレイ用チートモード

- **起動**: タイトル画面で `C` または `F1`（通常開始は `SPACE`）
- **フィールド**: `F1` ボス・重要エリア巡回ワープ / `F2` エンカウントON・OFF / `F3` HP・MP全回復＆全アイテムx9
- **戦闘中**: `F2` 即勝利
