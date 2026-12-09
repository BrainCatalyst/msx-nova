# NOVA_ARCADIA_RUINS — アルカディアの聖域（仮）

MSXdev2026 第三弾（MSX1 / 16KB RAM / 32KB ROM）および MSXdev2027 4部作共通コアの開発リポジトリです。

## ディレクトリ構成

- [docs/SPEC.md](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/docs/SPEC.md) — プロジェクト共通コア ＆ 第1作（横盤幻獣ボードゲーム）詳細仕様書
- `web/` — Web プロトタイプ＆ドット検証スタジオ（TMS9918A 256×192 / 15色制約準拠）
  - [web/index.html](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web/index.html) — エントリーポイント（ゲームプレイ検証 / スプライト歩行アニメ検証）
  - [web/msx_palette.js](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web/msx_palette.js) — TMS9918A 15色パレット定義＆ビット反転・32バイトスプライト変換ユーティリティ
  - [web/sprites.js](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web/sprites.js) — 主人公・4属性幻獣（基本/進化）・敵ユニット・地形の 16×16 パターンデータ（3コマ歩行）
  - [web/stages.js](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web/stages.js) — テスト用ステージデータ（9×5 マス）
  - [web/game.js](file:///Users/tk/Desktop/MSX-NOVA/NOVA_ARCADIA_RUINS/web/game.js) — MSX1 256×192 レンダラ ＆ 非対称パズル戦術エンジン（8手UNDO・決定論的AI・進化再行動・ノックバック・スワップ）

## 開発フロー

1. **Web アプリで検証・調整**: `web/index.html` をブラウザで開き（またはローカルサーバーで起動）、16×16 歩行アニメーションとゲームバランスを調整する。
2. **パターンデータの書き出し**: Web アプリ内の「Sprite Lab」タブから、確定した 16×16 ドットデータを MSX1 用 Z80 `DB` 形式 / C 配列（32 bytes/パターン）としてコピーする。
3. **MSX1 へ移植**: 確定したアセット・ロジック・ステージデータを MSX1（ROM 32KB / RAM 16KB）向けに実装する。
