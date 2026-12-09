# ADVENTURES OF NOVA: ARCADIA RUINS — 引き継ぎドキュメント

**対象プロジェクト**: `/Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS`  
**プラットフォーム**: MSX1 / MSX2（16KB RAM 対応 / 32KB ROM / SCREEN 2 / PSG 3ch）  
**現在の方針**: MSXdev2026 への応募は見送り、**NOVA シリーズ**として MacBook 側で継続開発・次年度エントリーを目指す。

---

## 1. プロジェクトフォルダ構成（外部ファイル統合済み）

| パス | 内容 |
| :--- | :--- |
| [msx/src/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/src) | C ソース本体（`main.c`, `psg.c`, `vdp.c`, `stages_data.h`, `assets.h`, `title_assets.h`, `crt0_msx32k.s` 等） |
| [msx/build/arcadia.rom](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/build/arcadia.rom) | ビルド済み 32KB カートリッジ ROM（厳選12面・BGM音量調整済み） |
| [msx/Makefile](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/Makefile) | SDCC（Z80）による ROM ビルド定義 |
| `msx/gen_*.py` | アセット生成（`gen_assets.py`, `gen_title.py`, `gen_stages.py`）＆マニュアル/攻略記事生成（`gen_manual_pdf.py`, `gen_magazine_guide.py`, `gen_magazine_pdf.py`, `gen_pdf.py`, `gen_formal_pdf.py`） |
| [msx/scripts/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/scripts) | openMSX スクリーンショット自動撮影用 Tcl スクリプト（`cap_title.tcl`, `cap_stage01.tcl`） |
| [web/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web) | ブラウザ版シミュレータ・ドット絵エディタ・スプライト定義（`sprites.js`） |
| [docs/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/docs) | 各種マニュアル・攻略記事（`MANUAL.md`, `MANUAL_EN.md`, `MANUAL_MSXDEV2026_EN.pdf`, `MSX_MAGAZINE_GUIDE.html`, `MSX_MAGAZINE_GUIDE_EN.pdf`, `README_MSXDEV2026.txt`, `SPEC.md` 等） |
| [release/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/release) | MSXdev2026 向けに作成していた仮パッケージ一式（`arcadia_ruins_msxdev2026.zip` 等） |
| [assets_ref/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/assets_ref) | **今回プロジェクト外（作業領域・アップロード画像）から統合した素材一式**（`screenshots/title_msx.png`, `screenshots/stage01_msx.png`, `user_uploaded/` 38点） |

---

## 2. MacBook でのビルド・起動・資料再生成コマンド

### ROM ビルド（要 SDCC + `makebin`）
```bash
cd /Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx
make
```
出力: `msx/build/arcadia.rom`（32,768 bytes / `AB` ヘッダ / エントリ `0x4010`）

### openMSX での実機テスト起動
```bash
/Applications/openMSX.app/Contents/MacOS/openmsx -machine C-BIOS_MSX1 -cart /Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/build/arcadia.rom
```

### マニュアル・攻略ガイドの再生成（Python 3 + Node.js）
```bash
python3 /Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/gen_manual_pdf.py      # 1ページ英語マニュアルPDF
python3 /Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/gen_magazine_pdf.py    # 2ページ英語MSX-MAGAZINE風PDF
python3 /Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/gen_magazine_guide.py  # 日本語MSX-MAGAZINE風HTML
```

---

## 3. 現在の実装状態・次年度（NOVA シリーズ）向けメモ

1. **ステージ構成（厳選12面：`2×5＋2`）**:
   - [stages_data.h](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/src/stages_data.h) は全31面から厳選した12面（`NUM_STAGES 12`）へ変更済み。
   - [main.c](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/src/main.c#L384-L389) のエリアカラー・BGM切替も `2面×5エリア＋FINAL 2面` に対応済み。
   - ※ 注意：`msx/gen_stages.py` や `docs/ARCADIA_RUINS_ALL_STAGES.pdf` には旧31面時代のデータが残っているため、ステージを追加・再生成する場合は `stages_data.h` を正として同期してください。
2. **操作系と隠しキー**:
   - マニュアル上はキーボード専用（方向キー / `SPACE` / `Z` / `ESC` メニュー）とし、`F4`（次面）・`M`（BGMミュート）・`F5`（全員進化）は隠し機能として非記載。
   - [main.c](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/src/main.c#L1534) 側には `S` / `W` / `E` / `R` の直接入力ハンドラがまだ残っているため、必要に応じて整理してください。
3. **BGM 音量**:
   - [psg.c](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/msx/src/psg.c#L607-L640) にて Ch A `13→9` / Ch B `10→7` / Ch C `9` へ引き上げ済み。
4. **今後の拡張アイデア**:
   - `EASY`（表12面）と `HARD`（裏12面）で別マップを持たせる「表面・裏面」構成への発展。
   - NOVA シリーズ第2弾以降の共通エンジン（`9×5` タクティクスエンジン / PSG 3ch プレイヤー / `gen_*.py` ツール群）としての流用。
