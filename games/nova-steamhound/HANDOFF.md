# STEAM HOUND — 引き継ぎドキュメント (MacBook / NOVAシリーズ開発用)

## 1. 概要・ステータス
- **タイトル**: `STEAM HOUND`（MSX1 / SCREEN 2 / PSG 3ch / 32KB Plain ROM）
- **方針変更**: MSXdev2026（今年度）への応募は見送り、**次年度応募・NOVAシリーズの一作として MacBook 側で継続開発**。
- **現状の完成度**:
  - 全16ステージ（EASY / HARD 2モード）実装済み、32KB ROM（`0x4000 - 0xBD66`）に収まっている。
  - 実機および openMSX（`C-BIOS_MSX1`）で動作確認済み。

---

## 2. ビルド環境・コマンド
- **必要ツール**:
  - `sdcc`（`sdcc -mz80`, `sdasz80`）
  - `python3`（`tools/ihx2rom.py` およびドキュメント生成スクリプト用）
  - `openMSX`（任意：実機相当のスクリーンショット撮影・検証用）
- **ビルドコマンド**:
  ```bash
  make clean && make
  ```
- **出力物**:
  - `dist/steamhound.rom`（32KB Plain ROM、`0x4000 - 0xBFFF`）
  - `dist/robodog.rom`（旧名互換コピー）

---

## 3. プロジェクト構成
### ソースコード (`src/`)
- `src/crt0.s` / `src/bios.s` / `src/vdp_asm.s`: 32KB ROM スタートアップ（Page 2 スロット自動設定、スタック `0xE000`）、MSX BIOS ラッパー、VDP 高速I/O
- `src/main.c` / `src/game.c` / `src/game.h`: メインループ、タイトル〜プレイ〜クリア〜ゲームオーバー遷移、アイテム判定、当たり判定、`ESC` デバッグモード（ビルド日時 `__DATE__` 表示付き）
- `src/player.c` / `src/player.h`: 自機移動、可変ジャンプ、スチームブレス発射、押し出し
- `src/enemy.c` / `src/enemy.h`: BG敵（Pink / Green Charger / Armored Cat）＋ スプライト敵（Hopper / Floating Drone / Spider Drone）AI、スチームボール連鎖処理
- `src/map.c` / `src/map.h`: ステージ読み込み、衝突判定、セル単位再描画
- `src/ui.c` / `src/ui.h`: HUD（STAGE / SCORE / REST / TIME）、デバッグメニュー（`__DATE__` 自動大文字表示対応）
- `src/vdp.c` / `src/vdp.h`: SCREEN 2 初期化、`g_screen_buf[768]`、VSYNC 待機、`s_dirty_min_y..s_dirty_max_y` 一括VRAMフラッシュ
- `src/sound.c` / `src/sound.h`: 3ch PSG BGM + ドラムノイズ + SE（`SE_DAMAGE` 時はCh.A/Bとドラムをミュートして均一化）
- `src/data/stage1.h`: 全16ステージのマップ配列・敵/アイテム配置・制限時間
- `src/data/graphics.c` / `graphics.h` / `graphics_data.h`: BGパターン/カラー・スプライトデータ
- `src/data/title_data.c` / `title_data.h`: タイトル画面RLE圧縮データ

### ドキュメント・攻略記事 (`docs/`)
- `docs/MSX_MAGAZINE_GUIDE.pdf` / `.html` / `.md`: 雑誌風 A4×2ページ特集＆全16面攻略ガイド（NOVAと同じスタイル）
- `docs/STEAM_HOUND_Manual_EN.pdf` / `MANUAL_EN.txt` / `MANUAL_EN.html` / `MANUAL_JA.txt` / `MANUAL_JA.html`: 取扱説明書（日英）
- `docs/STEAM_HOUND_Stage_Guide.pdf` / `STAGE_GUIDE.html`: 全16面詳細攻略本（4ページ版）
- `docs/screenshots/`: openMSX 撮影済み最新スクショ（`steamhound_title.png`, `steamhound_stage01.png`）
- `docs/MSXDEV26_SUBMISSION.txt`: （今年度見送り分・次年度エントリー時の参考テンプレート）
- `docs/dev_archive/`: 開発中に作成した設計レポート・スケッチ・プレビュー画像一式

### ツール (`tools/`)
- `tools/ihx2rom.py`: `.ihx` → 32KB MSX ROM 変換
- `tools/generate_graphics.py`: グラフィックデータ生成
- `tools/generate_manual.py`: マニュアル（HTML / PDF）生成
- `tools/generate_stage_guide.py`: 4ページ詳細攻略本生成
- `tools/generate_magazine_guide.py`: A4×2ページ雑誌風攻略ガイド（HTML / MD / PDF）生成
- `tools/archive/`: ワークスペース外（`.gemini/antigravity/brain/.../scratch`）にあった検証・撮影用スクリプト（`capture_screenshots.tcl`, `render_preview.py`, `test_portal_pipe.py`）を回収

---

## 4. 直近の修正履歴（引き継ぎ重要事項）
1. **MSX1実機処理落ち対策**:
   - `enemy.c` / `player.c` の `/ 16`・`% 16` 除算を `>> 4`・`& 15` ビットシフトへ置換。
   - 15〜16面の敵2倍速強制を緩和し、`((s_enemy_tick + i) & 1)` で偶数/奇数フレームに負荷分散。
2. **VRAM行崩れ（`0xCC`）修正**:
   - `vdp.c` は安定動作する `s_dirty_min_y..s_dirty_max_y` 一括転送を維持し、`game_start_stage()` で `vdp_write_data(VRAM_NAME_TABLE, g_screen_buf, 768)` を明示実行して最下段（23行目）を含め完全初期化。
3. **ゲームルール・サウンド修正**:
   - 目標アイテム（`F`）が1個以上あるステージは全回収必須に変更。
   - `trigger_player_hit()` で `sound_stop()` を呼び、`SE_DAMAGE` 再生中は Ch.A/B とドラムをミュートして毎回同じやられ音になるよう修正。
   - デバッグモード（`ESC`）に Build Date（`__DATE__`）を追加。

---

## 5. MacBook での今後の開発ポイント（NOVAシリーズ化に向けて）
- タイトル画面・世界観・ストーリーを **NOVAシリーズ** に合わせて統一するか検討（`src/data/title_data.c`、マニュアル類）。
- 本番リリース／次年度エントリー前には `ESC` デバッグモードを残すか無効化するか最終判断する。
- `tools/archive/capture_screenshots.tcl` 内のパスは引き継ぎ元の絶対パスになっているため、MacBook で使う場合は自分のディレクトリに合わせて書き換えて使用すること。
