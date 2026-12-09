# NOVA: RUNE MATRIX（召喚士ノーバ）— 引き継ぎドキュメント

**対象プロジェクト**: `/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX`  
**プラットフォーム**: MSX1 標準（Z80A @ 3.58MHz / 16KB RAM 対応 / 32KB Plain ROM `$4000-$BFFF` / `SCREEN 1` / AY-3-8910 PSG 3ch）  
**ゲーム内言語**: 100% 英語表記（`NOVA: RUNE MATRIX — ISOMETRIC XOR TACTICS`）

---

## 1. プロジェクトフォルダ構成（外部ファイル・参考画像すべて統合済み）

| パス | 内容 |
| :--- | :--- |
| [nova_rune_matrix.rom](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/nova_rune_matrix.rom) | ビルド済み 32KB 標準カートリッジ ROM（`10,606 / 32,768 bytes` 使用、残り約 22KB 空き） |
| [build.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/build.py) | PCG タイル（256文字）・カラーテーブル（32B）・16×16 スプライトパターン（16個=512B）・クォータービュー座標テーブル生成 ＆ Z80 アセンブル一括ビルドスクリプト |
| [src/nova_rune_matrix.asm](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/nova_rune_matrix.asm) | Z80 フル実装本体（25ビット XOR 盤面演算、12ライン同時判定、Mode A カーソルクランプ、4色2頭身フード版 NOVA 演出、PUZZLE 全30面、ENDLESS インプAI、PSG 3ch サウンドドライバ） |
| [src/stages_data.h](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/stages_data.h) / [stages_data.inc](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/stages_data.inc) | 全探索 DFS ソルバー検証済み全30ステージデータ（Stage 01〜05 手作り段階的チュートリアル ＋ Stage 06〜30 最終手ライン消去保証ステージ） |
| [tools/generate_stages.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/tools/generate_stages.py) | ステージ生成 ＆ メモ化全探索 DFS ソルバー（全ステージのサンプル解答手順を `stages_data.h` / `stages_data.inc` のコメントに出力） |
| [tools/verify_openmsx.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/tools/verify_openmsx.py) | openMSX 自動テスト＆ VRAM 直読み PNG スクリーンショット生成ツール（出力先: `assets_ref/screenshots/`） |
| [run_openmsx.sh](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/run_openmsx.sh) | openMSX (`C-BIOS_MSX1_JP`) ワンクリック起動スクリプト |
| [assets_ref/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref) | **作業領域・会話履歴から統合した全画像アセット**（`screenshots/` 検証画面7点 ＋ `user_uploaded/` 召喚士ノーバ設定画・UI参考画像5点） |

---

## 2. ビルド・実機エミュレータ起動・自動検証コマンド

### ステージデータ再生成（必要な場合のみ）
```bash
cd /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX
python3 tools/generate_stages.py
```

### 32KB ROM ビルド（外部アセンブラ不要・Python 3 のみで完結）
```bash
cd /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX
python3 build.py
```
出力: `nova_rune_matrix.rom`（32,768 bytes）および `nova_rune_matrix.sym`

### openMSX での起動
```bash
/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/run_openmsx.sh
```
または直接：
```bash
/Applications/openMSX.app/Contents/MacOS/openmsx -machine C-BIOS_MSX1_JP -cart /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/nova_rune_matrix.rom
```

### 自動テスト＆スクリーンショット一括撮影
```bash
cd /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX
python3 tools/verify_openmsx.py
```

---

## 3. 現在の実装ハイライト・仕様メモ

1. **召喚士 NOVA（フードON・2頭身4色オーバーレイ演出）**:
   - 盤面上部中央（`Cols 14..17, Rows 2..4`）に配置。
   - `SCREEN 1` の色制約を突破するため、背景タイル（エメラルドグリーン on 黒 `0x21`）の上に **16×16 ハードウェアスプライト `#5`（ゴールド/アイボリー `11`）** と **`#6`（シアン/エメラルド輝石 `7`）** を重ね、走査線スプライト欠け **0ライン** のまま **4色＋黒背景** の高精細2頭身キャラを描画。
   - **待機時**: 掲げた右手とダイヤ型召喚杖の周囲でルーン文字の弧が明滅。
   - **駒配置時（12フレーム）**: ダイヤ型の杖を大きく振りかぶって斜め下へ振り抜くフルスイングアクション。
   - **5つ揃いライン消去＆ステージクリア時**: 正面（0°）→ 左横顔（90°）→ フード背面金刺繍（180°）→ 右横顔（270°）の4方向スプライト同期による360°くるくる回転アクション。
2. **UI / UX レイアウト**:
   - **最上段（`Row 0`）**: 数値ステータス（`STAGE`, `STEP`, `MOV`, `LIN`, インプ数, `SCR`）を1行に集約。
   - **左右サイドパネル（`Cols 0..5`, `Cols 26..31`）**: パズルモードでは手札カード `1..3`（左）と `4..6`（右）を完全分離表示（選択中は黄色 `>1`、空マスは1ドット点、ルーンはダイヤ型）。エンドレスモードでは左に `STOCK`＋エネルギーゲージ、右に `NEXT`。
   - **最下段装飾メッセージウィンドウ（`Rows 19..23`）**: 宝玉付き二重装飾フレーム内に「アクションメッセージ（`Row 20`）」「ステージギミック別ヒント（`Row 21`）」「丸角キーキャップバッジ＋スレートブルー小文字サブフォントの操作バー（`Row 22`）」を格納。
   - **誤爆防止**: タイトル画面へ戻るキーは `ESC` ではなく **`Q` キー**。
3. **ピース回転＆カーソル挙動**:
   - 全5種・計20フォーム（小三角ピース `Piece 4` も上下左右の4方向90°回転対応）。
   - **Mode A バウンディングボックス自動クランプ**により、3つの構成ルーンが盤面外（`0..4` の範囲外）にはみ出すことがなく、端で回転しても自動で盤内に収まる快適操作。
