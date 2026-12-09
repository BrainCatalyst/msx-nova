# PJ06-TETRIS

PJ06 の `pj06_tetris_side.rom`（MSX1 SCREEN 2 / 32KB Flat ROM・中央10×20フルウェル＋左右均等80pxサイドパネル版）を切り出して独立開発したプロジェクトフォルダです。

## フォルダ構成

- `src/build_tetris_rom.py` : Z80 ソース生成＋32KB ROM ビルドスクリプト（独立完結）
- `tools/gen_tetris_assets.py` : 8×8 ブロック／ゴースト／壁／枠タイル生成（`build/assets/tet_{pgt,pct}.bin`）
- `tools/z80asm.py` : Z80 アセンブラ
- `build/pj06_tetris_side.rom` : ビルド済み 32KB Flat ROM
- `build/pj06_tetris_side.asm` : 生成された Z80 アセンブリソース
- `build/verify_tetris_side.png` : 切り出し元 PoC の VRAM キャプチャ画像
- `build/assets/` : `font_slim.bin`、`tet_pgt.bin`、`tet_pct.bin`

## ビルド手順

```bash
cd /Users/tk/Desktop/MSX-NOVA/PJ06-TETRIS
python3 tools/gen_tetris_assets.py
python3 src/build_tetris_rom.py
```
