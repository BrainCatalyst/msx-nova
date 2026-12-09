# MSX-NOVA

MSX1 / MSX2 向けゲーム開発・エンジン・技術PoC・アセット・企画設計ドキュメントの統合リポジトリです。  
**Copyright (C) 2026 Brain Catalyst / TAK.H — All Rights Reserved.**

## リポジトリ構成

```text
msx-nova/
├── games/     # プレイ可能なMSX1/MSX2ゲーム作品・プロトタイプ
├── engines/   # 共通エンジン・フレームワーク・シミュレータ
├── pocs/      # 技術検証・ジャンル別PoCシリーズ (PJ01〜PJ06)
├── assets/    # 共通ドット絵・スプライト・タイルセット・キービジュアル
└── docs/      # 企画書・システム設計仕様書
```

---

## `games/` — ゲーム作品・プロトタイプ

| ディレクトリ | タイトル / 内容 | 対象機種 | ビルド / 実行 |
| :--- | :--- | :--- | :--- |
| `anchorz-field/` | Anchorz Field MSX2移植版 | MSX2 | `Makefile` |
| `nova-bossrush/` | NOVA Boss Rush 弾幕シューティング | MSX1 | `build.py` / `run_openmsx.sh` |
| `nova-danmaku/` | NOVA 弾幕シューティング（初期版） | MSX1 | `build.py` / `run_openmsx.sh` |
| `nova-deep-cave/` | NOVA: DEEP CAVE / BLACK LANTERN（ローグライトRPG） | MSX1 | `tools/build_poc.py` / `build/` |
| `nova-ep0/` | NOVA_EP0（テーブルトップ / ARCADIA RUINS） | MSX2 | `msx/` / `web/nova_ep0.html` |
| `nova-matrix25/` | NOVA: MATRIX 25（8-in-1 5x5 ルーンパズル） | MSX1 | `build/nova_matrix25.rom` |
| `nova-railswitch/` | NOVA: RAILSWITCH（鉄道ポイント切替パズル） | MSX1 | `build/` / `tools/` |
| `nova-rune-matrix/` | NOVA: RUNE MATRIX（双子リリース版） | MSX1 | `build.py` / `nova_rune_matrix.rom` |
| `nova-runup/` | RUNUP（分割画面・縦スクロールランナーPoC） | MSX1 | `build/` / `tools/` |
| `nova-steamhound/` | ROBODOG / STEAMHOUND（アクション） | MSX1 | `Makefile` / `dist/` |
| `nova-tower/` | Tower of the Sorcerer MSX移植検証 | MSX | `src/` / `tools/` |
| `nova-1bit-card/` | 1-bit カードゲームプロトタイプ | MSX1 | `src/` / `tools/` |
| `pj06-tetris/` | PJ06 テトリス | MSX1 | `src/` / `tools/` |

---

## `engines/` — エンジン・基盤

- **`msx1-hyper-engine/`**: MSX1 Hyper-Engine 共通コアライブラリ・4モードベンチマーク（`Makefile`, `MASTER_SPEC.md`）
- **`sim-genome/`**: SIM-GENOME 自律生態系・進化サンドボックスシミュレータ（MSX2）

---

## `pocs/` — 技術検証 PoC シリーズ (`NOVA_RPGTEST`)

- **`NOVA_RPGTEST_PoC_Report.pdf`**: 総合PoCレポート
- **`pj01/`**: 初期RPG基盤 PoC
- **`pj02-dq1-msx2/`**: Dragon Quest 1 MSX2 再現 PoC
- **`pj03-dragon-slayer/`**: Dragon Slayer 4エディション（SC2/SC4/SC5/SC7）MSX移植 PoC
- **`pj04-monotone/`**: MSX2 SCREEN 5 モノトーン + アクセントカラー PoC
- **`pj05-msx1-port/`**: SHARD OF THE ECLIPSE MSX1 (SCREEN 2) 移植 PoC
- **`pj06-msx1-arpg/`**: MSX1 SCREEN 2 全ジャンル網羅 PoC（83本の32KB Flat ROM + `PJ06_Master_PoC_Report.md`）

---

## `assets/` & `docs/`

- **`assets/nova-asset/`**: 各種タイルセット・モンスター・UI素材（`NOVA_ASSET`）
- **`assets/nova-puzzle-ref/`**: パズル参考資料
- **`assets/key-art/`**: シリーズキービジュアル（`NOVAa.jpeg`, `NOVAb.jpeg`）
- **`docs/`**: `CHRONO_ECHO.md`, `MICRO_FACTORY.md`, `SHADOW_CONE.md`, `SIM-GENOME.md`, `NOVA_JRPG.md`

---

## ビルド・動作確認環境

各プロジェクトは独立してビルド・検証できるよう構成されています。

- **コンパイラ / アセンブラ**: `sdcc`（SDZ80）、`asxxxx` / `sdasz80`、または各プロジェクト内 `tools/` の Python スクリプト
- **スクリプト実行環境**: Python 3.x
- **エミュレータ**: [openMSX](https://openmsx.org/)（各プロジェクト内の `.rom` を直接起動可能）
