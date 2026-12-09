# MSX1 ROBO DOG: C案「モノホイール機械ネズミ」実装完了レポート

ご選択いただいた **C案: モノホイール機械ネズミ（Mono-Wheel Clockwork Rat）** をROMコードおよびスプライトVRAMデータへ正式に実装いたしました！

---

## 1. モノホイール機械ネズミの仕様・特徴

- **外見・ギミック**:
  - **シャープなノーズ**: 鼻先のドットを整理し、風を切るような鋭角メカノーズに。
  - **単眼レンズアイ**: くっきりとした単眼（光学センサー）に統一。
  - **中央大型駆動輪（モノホイール）**: 体の中央に抱えた大きな主輪（大歯車ホイール）が回転しながら疾走。
  - **左右向き対応**: 進行方向（左向き・右向き）に合わせてグラフィックが反転し、向きを変えてパトロールします。
  - **カラー**: スチームパンクの金属感を引き立てる **緑青カラー（Verdigris Green: `COLOR_LIGHT_GREEN`）**。

---

## 2. Stage 1 実機ゲーム内プレビュー

![Stage 1 モノホイール機械ネズミプレビュー](file:///Users/tk/.gemini/antigravity/brain/596e5293-7584-4687-9eee-bd172765cc03/stage1_monowheel_rat.gif)

- 最下段（Y=10）をモノホイール機械ネズミがホイールを回転させながらパトロールしています。
- ROBODOG（プレイヤー）はすり抜けジャンプで配管の上へ軽快に飛び乗ってネズミを飛び越え、上段のパズルを解きに進むことができます。

---

## 3. 実機ROM（ビルド完了）

- **ROMファイル**: [`dist/robodog.rom`](file:///Users/tk/Desktop/84_MSXdev3/dist/robodog.rom) (32,768 bytes, MSX 32KB Cartridge)
- **起動コマンド** (openMSX):
  ```bash
  open -a openMSX --args /Users/tk/Desktop/84_MSXdev3/dist/robodog.rom
  ```
