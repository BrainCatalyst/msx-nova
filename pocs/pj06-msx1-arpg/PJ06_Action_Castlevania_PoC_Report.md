# PJ06: MSX1 SCREEN 2 横スクロールアクション＆探索型キャッスルバニア（#1）PoC 技術報告書

- **作成日**: 2026-12-04
- **プロジェクトフォルダ**: `/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06`
- **ターゲット環境**: MSX1（TMS9918A / SCREEN 2: 256×192 / PSG AY-3-8910 / 32KB Flat ROM / C-BIOS互換）
- **対象タイトル**: #1 コントラ系ラン＆ガン / 悪魔城ドラキュラ系（1px横スクロール） / 探索型キャッスルバニア（9部屋メトロイドヴァニア）

---

## 1. PoC の目的と達成サマリ

PJ06 8×8 モノトーン＋差し色＆Bank 2 スリムフォント基盤上で、ファミコン黄金期を代表するアクションジャンルである **コントラ系ラン＆ガン**・**悪魔城ドラキュラ系（ステージクリア型1px横スクロール）**・**探索型キャッスルバニア（メトロイドヴァニア型）** の3本を 32KB Flat ROM として実装・検証しました。

### 主な技術的ブレイクスルー
1. **横1px（8位相）スクロールの約5倍高速化による60fps完全維持**:
   - コントラ初期検証で確認された「スクロール開始時の30fps低下」の原因を特定（都度ビット演算によるペア解決が **188 Tステート／タイル＝約96,000 Tステート** となり、MSX1の1フレーム上限 59,659 Tステートを超過）。
   - **事前計算ペアマップ（`DATA_PAIR_MAP`）＋ 8ページPhase LUT（`DATA_PHASE_LUT`）＋ 8倍ループ展開** へ刷新し、**37 Tステート／タイル（512タイルで約19,500 Tステート、全処理込み約39,000 Tステート＝1フレームの約65%）** へ短縮。コントラ・ドラキュラともにスクロール中60fps張り付きを達成しました。
2. **メトロイドヴァニア探索基盤（3×3＝9部屋連結＋Bank 2 リアルタイムミニマップ）の実証**:
   - 画面切替型（512B 瞬時 `OTIR; OTIR`）により、CPU負荷 **約23%（完全60fps）** の軽快さで上下左右に連結した9部屋城内マップを探索可能。
   - Bank 2 HUD 右側に **3×3 フォグオブウォー・ミニマップ**（未踏ドット／踏破中抜き枠／現在地塗りつぶし）を実装し、4種の能力解放レリック（24px鎖ムチ・2段ジャンプブーツ・銀の鍵・最大HP増加）によるメトロイドヴァニア進行ループを1本の 32KB ROM に収めました。
3. **ファミコン級タイトル移植への実用見通し**:
   - 横1px 60fpsスクロール、画面切替＋ミニマップ探索、前フェーズで確立した全高24行サイドパネル＆1px段差タイルを合わせ、MSX1 8×8構成でファミコン主要アクション・探索ゲームの本格移植が十分狙える見通しを確認しました。

---

## 2. 3タイトル比較表

| タイトル | ROMファイル | 画面・スクロール方式 | パターン / ROM使用量 | 主な実装ギミック・検証結果 |
| :--- | :--- | :--- | :--- | :--- |
| **CONTRA 8X8** | `build/pj06_contra_1px.rom` | 32×16（18:9）TRUE 1px 8位相 60fps | 200 / 256 ・ 26.6KB / 32KB | 8方向射撃・伏せ撃ち・足場すり抜け・回転ジャンプ・赤カプセル→3方向`[S]`スプレッドガン・要塞コアボス |
| **VAMPIRE 8X8** | `build/pj06_dracula_1px.rom` | 32×16（18:9）TRUE 1px 8位相 60fps | 137 / 256 ・ 26.6KB / 32KB | 16px/24px伸縮ムチ（LV1革→LV2鎖）・`[UP+X]`銀の短剣・斜め階段・ロウソク破壊→ハート・吸血鬼ボス |
| **CASTLEVANIA MV 8X8** | `build/pj06_castlevania_mv.rom` | 32×16 9部屋瞬時切替（CPU 23%・60fps） | 12 / 256 ・ 21.0KB / 32KB | 3×3城マップ＆Bank 2 フォグオブウォーミニマップ・4レリック（`WHIP2`/`DJMP`/`KEY`/`HP+`）・封印扉＆ドラキュラボス |

---

## 3. 探索型キャッスルバニア（`pj06_castlevania_mv.rom`）3×3城内マップ構成

```text
[0: CLOCK TOWER]  ── [1: GRAND LIBRARY] ── [2: THRONE ROOM (BOSS)]
  (SILVER KEY)                                (Crimson Seal -> Dracula)
       │
[3: WEST GALLERY] ── [4: ENTRANCE HALL] ── [5: CHAPEL]
  (Needs DJMP ↑)       (START!)              (MORNING STAR WHIP LV2)
       │                     │
[6: CATACOMBS]    ── [7: UNDERGROUND]   ── [8: ALCHEMY LAB]
  (WINGED BOOTS)          CRYPT              (ELIXIR MAX HP+)
```

---

## 4. 成果物一覧（`PJ06/`）

| ファイル | 種別 | 内容 |
| :--- | :--- | :--- |
| `build/pj06_contra_1px.rom` | MSX1 ROM | コントラ系ラン＆ガン 60fps 1pxスクロール 32KB Flat ROM |
| `build/pj06_dracula_1px.rom` | MSX1 ROM | 悪魔城ドラキュラ系 60fps 1pxスクロール 32KB Flat ROM |
| `build/pj06_castlevania_mv.rom` | MSX1 ROM | 探索型キャッスルバニア（9部屋＋ミニマップ）32KB Flat ROM |
| `PJ06_Action_Castlevania_PoC_Report.md` / `.html` | 報告書 | 本技術報告書（Markdown版 / 全4画面キャプチャ埋込HTML版） |
| `build/verify_contra.png`, `verify_dracula.png`, `verify_mv_entrance.png`, `verify_mv_chapel.png` | 検証画像 | 実Z80 ROM実行時の TMS9918A SCREEN 2 VRAM キャプチャ |
| `tools/gen_contra_assets.py`, `src/build_contra_rom.py`, `tools/gen_dracula_assets.py`, `src/build_dracula_rom.py`, `tools/gen_metroidvania_assets.py`, `src/build_metroidvania_rom.py` | ビルド一式 | ゼロ依存 Pure Python アセット変換・ROMビルドスクリプト |
