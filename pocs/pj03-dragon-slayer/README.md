# PJ03 ― ドラゴンスレイヤー（Dragon Slayer）MSX2移植プロジェクト

MSX2（V9938 / C-BIOS互換）への「ドラゴンスレイヤー」移植チャレンジ用プロジェクトフォルダです。

## フォルダ構成
- `src/` : Z80アセンブリソース（`sjasmplus` 用）
- `assets/` : グラフィック・タイル・スプライト・マップ・サウンドデータ
- `tools/` : `sjasmplus`（Z80クロスアセンブラ v1.24.1）＋ アセット変換スクリプト
- `build/` : ビルド成果物（`dragon_slayer_msx2.rom`, `listing.lst`）
- `docs/` : 仕様書（`SPEC.md`）・攻略資料・設計メモ

## 次のステップ
ターゲット画面モード（SCREEN 5 / SCREEN 2 等）、移植ベース（PC-88 / MSX1版準拠 or MSX2リメイク調）、ROM構成を決めて `docs/SPEC.md` から設計を開始します。
