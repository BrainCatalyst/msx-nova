# NOVA: CRIMSON ECLIPSE — MSX1 詳細技術仕様書 (Technical Spec)

本仕様書は、MSX1（TMS9918A / Z80A / PSG AY-3-8910 / C-BIOS互換）向け 32KB ROM カートリッジ `NOVA: CRIMSON ECLIPSE` をそのまま実装・ビルドできるよう、メモリマップ・VRAM配置・データ構造・描画アルゴリズム・PSGドライバ仕様を完全定義する。

---

## 1. ハードウェアターゲット & ROMフォーマット

- **CPU**: Z80A (3.579545 MHz)
- **VDP**: TMS9918A (SCREEN 2 / Graphics II, 256×192, 16KB VRAM)
- **PSG**: AY-3-8910 (3ch矩形波 + ノイズ)
- **ROM形式**: 32KB フラットROM（Page 1 `0x4000–0x7FFF` + Page 2 `0x8000–0xBFFF`、マッパー不要）
- **最小RAM要件**: 16KB RAM（Page 3 `0xC000–0xFFFF` のみ使用）
- **エミュレータ検証環境**: `openMSX`（`C-BIOS_MSX1` および実機互換MSX1 BIOS両対応）
- **推奨ツールチェイン**: `sjasmplus`（Z80アセンブラ）または `sdcc`（C + インラインASM）＋ Python 3 アセット変換スクリプト（PNG/1bit → ROMバイナリ）

### 1.1 ROMヘッダ & レイアウト (`0x4000–0xBFFF`)

| アドレス範囲 | サイズ | 用途 |
| :--- | :---: | :--- |
| `0x4000–0x400F` | 16 B | MSX ROMヘッダ (`"AB"`, `dw INIT`, `0,0,0,0,0,0`) |
| `0x4010–0x40FF` | 240 B | 初期化ルーチン（スタック設定、スロット確認、SCREEN 2遷移、RAMクリア） |
| `0x4100–0x5FFF` | ~7.7 KB | メインエンジン（状態遷移、盤面スライド、戦闘、スキル、HUD、入力、VBlank ISR） |
| `0x6000–0x67FF` | 2.0 KB | PSG 効果音・BGMドライバ＆シーケンスデータ |
| `0x6800–0x77FF` | 4.0 KB | 1bitフォント（8×8 / 6×8）、UIフレーム、アイコン、スプライトパターン定義 |
| `0x7800–0x8FFF` | 6.0 KB | カードポートレートデータ（26種 × 144 B = 3,744 B + タイトルロゴ/演出用） |
| `0x9000–0x9FFF` | 4.0 KB | カードマスタテーブル、階層山札テーブル、英語ログ文字列テーブル |
| `0xA000–0xBFFF` | 8.0 KB | 予備・拡張領域（追加カード、エンディング演出、高精細タイトルアート用） |

### 1.2 C-BIOS 互換ガイドライン
- 使用してよい BIOS エントリ（C-BIOS完全実装済み）:
  - `CHGMOD` (`0x005F`) / `INIGRP` (`0x0072`)
  - `FILVRM` (`0x0056`), `LDIRVM` (`0x005C`), `WRTVRM` (`0x004D`), `RDVRM` (`0x004A`)
  - `WRTVDP` (`0x0047`), `CLRSPR` (`0x0069`)
  - `GTSTCK` (`0x00D5`), `GTTRIG` (`0x00D8`), `SNSMAT` (`0x0141`)
  - `GICINI` (`0x0090`), `WRTPSG` (`0x0093`)
- 高速描画パス（カード42タイル転送・SAT一括転送）は、DI状態で VDP I/O ポート (`0x98` データ / `0x99` コマンド) へ直接 `OUTI` ループを実行する（TMS9918Aのウェイト規約: SCREEN 2アクティブ表示中は命令間29ステート確保、VBlank中は最速12ステート可）。

---

## 2. TMS9918A SCREEN 2 VRAM配置

### 2.1 VDPレジスタ設定値
- `R0 = 0x02` (Graphics II)
- `R1 = 0xE2` (16KB, Display ON, VBlank IRQ ON, 16×16 Sprites, Mag OFF)
- `R2 = 0x06` (PNT = `0x1800`)
- `R3 = 0xFF` (CT = `0x2000`, 3バンク独立有効)
- `R4 = 0x03` (PGT = `0x0000`, 3バンク独立有効)
- `R5 = 0x36` (SAT = `0x1B00`)
- `R6 = 0x07` (SPGT = `0x3800`)
- `R7 = 0x01` (Border Color = Black `1`)

### 2.2 VRAM メモリマップ (`0x0000–0x3FFF`)
| アドレス範囲 | サイズ | テーブル |
| :--- | :---: | :--- |
| `0x0000–0x07FF` | 2,048 B | PGT Bank 0（画面行 0〜7） |
| `0x0800–0x0FFF` | 2,048 B | PGT Bank 1（画面行 8〜15） |
| `0x1000–0x17FF` | 2,048 B | PGT Bank 2（画面行 16〜23） |
| `0x1800–0x1AFF` | 768 B | Pattern Name Table（32列 × 24行） |
| `0x1B00–0x1B7F` | 128 B | Sprite Attribute Table（32スプライト × 4B） |
| `0x1B80–0x1FFF` | 1,152 B | 未使用（予備） |
| `0x2000–0x27FF` | 2,048 B | Color Table Bank 0（画面行 0〜7） |
| `0x2800–0x2FFF` | 2,048 B | Color Table Bank 1（画面行 8〜15） |
| `0x3000–0x37FF` | 2,048 B | Color Table Bank 2（画面行 16〜23） |
| `0x3800–0x3FFF` | 2,048 B | Sprite Pattern Generator Table（64個分の16×16スプライト） |

### 2.3 画面レイアウト（32×24タイル＝256×192px）
3段のカード行を SCREEN 2 の3バンクへ 1対1 で割り当てることで、**9枚すべてのカードに固有の 6×7 タイル領域を衝突ゼロで確保**する。

```text
Col:  0..5     6..11    12..17   18..31 (14 tiles = 112px HUD)
Row 0: [TOP HEADER: DEPTH 1/3  DECK:18  SCORE:00000]  <-- Bank 0
Row 1: +------+ +------+ +------+ | NOVA STATUS      |  <-- Bank 0
Row 2: |      | |      | |      | | HP  12/12 [====] |
Row 3: |CARD 0| |CARD 1| |CARD 2| | ATK  6 RUNE BLD  |
Row 4: | 6x7  | | 6x7  | | 6x7  | | SOUL 3/9  [=== ] |
Row 5: |      | |      | |      | | ---------------- |
Row 6: |      | |      | |      | | PACT BEAST       |
Row 7: +------+ +------+ +------+ | [4x4] SHADOW M.  |
Row 8: (1-tile black gutter)      | COST:3  [B]:USE  |  <-- Bank 1
Row 9: +------+ +------+ +------+ | ---------------- |
Row10: |      | |      | |      | | TARGET INSPECT   |
Row11: |CARD 3| |CARD 4| |CARD 5| | BLOOD CROW       |
Row12: | 6x7  | | 6x7  | | 6x7  | | ENEMY   ATK: 6   |
Row13: |      | |      | |      | | DMX:-0  WPN:-6   |
Row14: |      | |      | |      | |                  |
Row15: +------+ +------+ +------+ | ---------------- |
Row16: (1-tile black gutter)      | LOG:             |  <-- Bank 2
Row17: +------+ +------+ +------+ | >SLAY BONE HOUND |
Row18: |      | |      | |      | | >SOUL +1         |
Row19: |CARD 6| |CARD 7| |CARD 8| |                  |
Row20: | 6x7  | | 6x7  | | 6x7  | | [ARROWS] MOVE    |
Row21: |      | |      | |      | | [SPC]    ACT     |
Row22: |      | |      | |      | | [M/B]    PACT    |
Row23: +------+ +------+ +------+ | TURN: 012        |
```

### 2.4 バンク内タイルインデックス割当（Bank 0 / 1 / 2 共通）
| タイル番号 | 個数 | 用途 |
| :---: | :---: | :--- |
| `0x00` | 1 | 黒ベタ空白 (`0x00`, Color `0xF1`) |
| `0x01–0x1F` | 31 | UIアイコン（Heart, Sword, Soul, Skull, Crown, Shield, Lock, Gauge 0–8px, 罫線） |
| `0x20–0x5F` | 64 | 8×8 1bit ASCIIフォント（Space〜`_`、英大文字・数字・記号） |
| `0x60–0x7F` | 32 | HUD動的領域（Bank 1の `0x60–0x6F` は契約幻獣 4×4 ミニポートレート用） |
| `0x80–0xA9` | 42 | 左列カード（Col `0..5`）専用 6×7 タイル |
| `0xAA–0xD3` | 42 | 中央列カード（Col `6..11`）専用 6×7 タイル |
| `0xD4–0xFD` | 42 | 右列カード（Col `12..17`）専用 6×7 タイル |
| `0xFE–0xFF` | 2 | 予備 |

- **PNT初期化**: ゲーム開始時に1度だけ各カード枠のPNTへ固定タイル番号（`0x80..0xFD`）を書き込む。以降はカード内容の書き換え時、対象カードの42タイル分の PGT・CT のみをVRAM転送すれば即座に描画が更新される。

---

## 3. カード1bit＋赤データ形式と合成アルゴリズム

### 3.1 カラーパレット定数（TMS9918A Color Code）
- `COL_BLACK = 0x01`（背景・黒）
- `COL_WHITE = 0x0F`（通常1bit前景）
- `COL_RED_DARK = 0x06`（暗赤：血痕・影・ダメージ強調）
- `COL_RED_MED = 0x08`（赤：敵枠・呪い・カーソル・警告）
- `COL_RED_LIGHT = 0x09`（明赤：発光する目・フラッシュ）
- Color Table バイト値: 白＝`0xF1`、赤＝`0x81`、明赤＝`0x91`、反転白（数値バッジ強調）＝`0x1F`、反転赤＝`0x18`。

### 3.2 ポートレートバイナリ仕様（144 bytes / 1種）
カード内のアート領域はタイル境界に厳密整列した **4×4タイル（32×32 px）** とする。
- **Offset `0x00–0x7F` (128 bytes)**: 1bitパターンデータ（タイル順: 左上→右下、各タイル8バイト＝8×8px、MSB左）。
- **Offset `0x80–0x8F` (16 bytes)**: 赤アクセントマスク（16タイル × 8ライン＝128 bit。`bit = 1` のラインは Color Table に `0x81` を書き込み、`bit = 0` は `0xF1` を書き込む）。

### 3.3 6×7 カード合成フロー（RAMスクラッチバッファ使用）
カード更新時は RAM 内の `CARD_PGT_BUF` (336 B) と `CARD_CT_BUF` (336 B) 上で以下の順に合成し、完了後に VBlank で VRAM へ一括転送する。

1. **枠線生成**:
   - 外周1px（`x=0, x=47, y=0, y=55`）は黒ガター（`0`）。
   - 内側1px（`x=1, x=46, y=1, y=54`）にフレーム線を描画。Color Table は通常 `0xF1`、敵・ボス・発動罠は `0x81`。
2. **ヘッダ行（タイル行0）**:
   - 左端タイル `(0,0)`: 種別ミニアイコン（敵＝髑髏、ボス＝王冠、武器＝剣、回復＝瓶、罠＝棘、NOVA＝杖）。
   - 右端2タイル `(4,0)–(5,0)`: 2桁数値（HP / ATK / CD）。数値が1桁の場合は右詰め表示。敵・呪いは `0x81`、通常は `0xF1`。
3. **ポートレート転送（タイル行1〜4、列1〜4）**:
   - 128 B の1bitパターンを `CARD_PGT_BUF` の該当16タイルへコピー。
   - 16 B の赤マスクを1bitずつ展開し、対応する128ラインの `CARD_CT_BUF` へ `0x81` または `0xF1` を格納。
   - タイル列0と列5には左右の縦枠線のみを描画。
4. **カード名行（タイル行5）**:
   - 6×8px コンパクトフォントを用いて最大6〜7文字の英大文字カード名を中央揃えで `CARD_PGT_BUF` へビットシフト合成（左右の1px枠線を壊さないようマスク合成）。
5. **フッタ行（タイル行6）**:
   - 下枠線と種別サブタグ（`HP` / `ATK` / `CRS` / `OPN` / `SHT` / `BOS`）を描画。

---

## 4. ハードウェアスプライト設計（16×16・4枚/ライン厳守）

TMS9918Aの水平4枚制限を超えないよう、以下のように固定スロットを割り当てる。

| スプライト番号 | 用途 | 枚数 | 水平最大重なり | カラー |
| :---: | :--- | :---: | :---: | :--- |
| `0–1` | 選択カーソル（上左角・上右角） | 2 | 2 | `0x08` / `0x09`（点滅） |
| `2–3` | 選択カーソル（下左角・下右角） | 2 | 2 | `0x08` / `0x09`（点滅） |
| `4–5` | 斬撃・被弾・浄化エフェクト（16×16×2枚） | 2 | 2 | `0x09`（赤）または `0x0F`（白） |
| `6–7` | 浮遊ダメージ数値（`-4`, `+4` 等） | 2 | 2 | `0x09`（ダメージ）/ `0x0F`（回復） |
| `8–31` | 未使用（`Y = 0xD0` で終端） | — | — | — |

- カーソル上2枚と下2枚はY座標が40px離れているため、エフェクト・数値と重なっても**常に1スキャンライン4枚以内**に収まり、スプライト欠けが発生しない。

---

## 5. RAM メモリマップ & データ構造 (`0xC000–0xC6FF`)

| アドレス | サイズ | シンボル名 | 内容 |
| :--- | :---: | :--- | :--- |
| `0xC000–0xC00F` | 16 B | `SYS_VARS` | `frame_cnt`(2B), `vblank_flag`(1B), `game_state`(1B), `sub_state`(1B), `rng_seed`(2B), `key_now`(1B), `key_prev`(1B), `key_trig`(1B), `cursor_dir`(1B), `anim_timer`(1B), `shake_timer`(1B), `hi_score`(2B), `pad`(1B) |
| `0xC010–0xC02F` | 32 B | `PLAYER` | `hp`(1B), `max_hp`(1B), `wpn_id`(1B), `wpn_atk`(1B), `wpn_flags`(1B), `souls`(1B), `max_souls`(1B), `pact_id`(1B), `floor`(1B), `nova_pos`(1B: `0..8`), `score`(2B), `turns`(2B), `kills`(1B), `next_chest_flag`(1B), `reserved`(16B) |
| `0xC030–0xC0BF` | 144 B | `BOARD[9]` | 9スロット × 16 B（下記 `CardSlot` 構造体） |
| `0xC0C0–0xC0FF` | 64 B | `DECK` | `cards[32]`(32B), `deck_top`(1B), `deck_count`(1B), `boss_spawned`(1B), `boss_pos`(1B), `pad`(28B) |
| `0xC100–0xC17F` | 128 B | `SAT_SHADOW` | スプライト属性シャドウバッファ |
| `0xC180–0xC2CF` | 336 B | `CARD_PGT_BUF` | 1カード分（42タイル×8B）PGT合成バッファ |
| `0xC2D0–0xC41F` | 336 B | `CARD_CT_BUF` | 1カード分（42タイル×8B）CT合成バッファ |
| `0xC420–0xC49F` | 128 B | `PSG_WORK` | 3ch SFX/BGMドライバワーク領域 |
| `0xC4A0–0xC4FF` | 96 B | `LOG_BUF` | 2行×14文字の英語アクションログ + 表示フラグ |

### 5.1 `CardSlot` 構造体（16 bytes × 9 slots）
```c
typedef struct {
    uint8_t card_id;     // +0: 0x00=NOVA, 0x01..0x19=Card ID
    uint8_t type;        // +1: 0=PLAYER,1=ENEMY,2=BOSS,3=WEAPON,4=POTION,5=TRAP,6=SHRINE
    uint8_t value;       // +2: 現在値 (HP / ATK / Heal / CD)
    uint8_t max_value;   // +3: 最大値 / リセット値
    uint8_t flags;       // +4: bit0=RED_FRAME, bit1=CURSED, bit2=TRAP_OPEN, bit3=IMPASSABLE, bit4=BOSS_ACT
    uint8_t timer;       // +5: ボス行動カウンタ / 罠トグル用
    uint8_t dirty;       // +6: 1=VRAM再描画要求, 2=フラッシュ中
    uint8_t reserved[9]; // +7..15: 拡張用（将来的なアニメーション補間・状態異常）
} CardSlot;
```

### 5.2 `CardDef` マスタテーブル（ROM内、16 bytes × 26種）
```c
typedef struct {
    uint8_t  card_id;      // +0
    uint8_t  type;         // +1
    uint8_t  base_value;   // +2
    uint8_t  base_flags;   // +3
    uint8_t  timer_init;   // +4
    uint8_t  soul_reward;  // +5
    uint16_t art_ptr;      // +6..7: 144B ポートレートデータ先頭アドレス
    char     name[8];      // +8..15: 最大7文字+NUL（例: "MANTIS\0"）
} CardDef;
```

---

## 6. ゲームステートマシン & アルゴリズム詳細

### 6.1 メイン状態遷移 (`game_state`)
- `0 = STATE_TITLE`: タイトル描画、フレームごとに `rng_seed` をインクリメント（操作タイミングで完全なランダム性を確保）、トリガーAで `STATE_PACT_SELECT` へ。
- `1 = STATE_PACT_SELECT`: 3体の幻獣を左右で選択、トリガーAでラン初期化（`floor=1, hp=12, max_hp=12, souls=2`）→ `STATE_FLOOR_INIT`。
- `2 = STATE_FLOOR_INIT`: 階層山札を生成し Fisher-Yates 法（16bit Xorshift PRNG）でシャッフル。中央 `(1,1)` に `NOVA`、周囲8マスに山札先頭8枚を配置して全9スロットを `dirty=1` に設定 → `STATE_PLAYER_INPUT`。
- `3 = STATE_PLAYER_INPUT`:
  - 方向キーで隣接する有効マス（上下左右）へ赤カーソルを移動し、右HUDの `TARGET INSPECT` に予測ダメージ（`DMG:-X WPN:-Y`）をリアルタイム表示。
  - トリガーA（または同方向2度押し）で `STATE_RESOLVE_MOVE` へ。
  - トリガーBで Soul が足りていれば即座に Pact Skill を実行し、影響マスの `dirty=1` とエフェクトを設定。
- `4 = STATE_RESOLVE_MOVE`:
  - `SEAL LOCK` 等の通行不可フラグ（`bit3`）が立っている場合は拒否SEを鳴らして `STATE_PLAYER_INPUT` へ戻す。
  - 戦闘・武器装備・回復・罠・遺物の各処理を適用。
  - 斬撃／被弾スプライトアニメーション（12フレーム = 0.2秒）を再生。
  - `PLAYER.hp == 0` なら `STATE_GAME_OVER` へ。
- `5 = STATE_SLIDE_REFILL`:
  - 盤面スライドを実行（下記アルゴリズム）。
  - 移動したマスと新規補充マスに `dirty=1` を設定し、VRAM更新（1フレームあたり最大3枚まで更新＝VBlankオーバーラン防止）。
- `6 = STATE_BOARD_TICK`:
  - 盤面上の全9マスを走査し、`THORN GATE` の開閉トグル、`BLIGHT ORB` のカウントダウン＆レーザー判定、`CRIMSON MANTIS` / `ECLIPSE NORA` のボス定期行動を実行。
  - ボス撃破済みなら `floor++`。`floor > 3` で `STATE_VICTORY`、それ以外は `STATE_FLOOR_CLEAR`（90フレーム演出後 `STATE_FLOOR_INIT`）。
- `7 = STATE_FLOOR_CLEAR` / `8 = STATE_VICTORY` / `9 = STATE_GAME_OVER`

### 6.2 盤面スライド＆補充アルゴリズム（確定仕様）
`NOVA` が `(r0, c0)` から `(r1, c1)` へ移動したとき（`dr = r1 - r0`, `dc = c1 - c0`）：
1. `BOARD[r1 * 3 + c1] = BOARD[r0 * 3 + c0]`（NOVAを移動先へ）。
2. `PLAYER.nova_pos = r1 * 3 + c1`。
3. 空白カーソル `(cr, cc) = (r0, c0)` を設定。
4. ループ:
   - `(nr, nc) = (cr - dr, cc - dc)`。
   - `(nr, nc)` が盤面内（`0 <= nr <= 2` かつ `0 <= nc <= 2`）なら：
     - `BOARD[cr * 3 + cc] = BOARD[nr * 3 + nc]`
     - `BOARD[cr * 3 + cc].dirty = 1`
     - `(cr, cc) = (nr, nc)` として継続。
   - 盤面外に出たらループ終了。
5. 最終的な空白 `(cr, cc)` に `draw_from_deck()` の結果（山札残り3枚時点で未出現なら必ず当該階層のボス、山札空なら補充用ループカード）を配置し、`dirty = 1`。

---

## 7. PSG (AY-3-8910) サウンド仕様

3チャンネルを明確に役割分担し、効果音再生中もBGMの雰囲気を壊さない設計とする。

| チャンネル | 用途 | 内容 |
| :---: | :--- | :--- |
| **Ch A** | BGM メイン（低音アルペジオ / ドローン） | ダークゴシック調のミニマルなマイナーアルペジオ（16小節ループ） |
| **Ch B** | BGM 副旋律 / 優先SFX | 移動クリック、カード取得、回復チャイム、スキル発動音（再生中のみBGMをミュート） |
| **Ch C + Noise** | パーカッション / 打撃SFX | 斬撃ノイズ、被弾重低音クラッシュ、ボス出現の鐘・不協和音 |

### SFX テーブル（最低8種）
1. `SFX_CURSOR`: 短い高音クリック（2フレーム）
2. `SFX_SLIDE`: 紙が擦れるノイズスウィープ（4フレーム）
3. `SFX_SLASH`: 鋭いノイズ＋ピッチ下降（8フレーム）
4. `SFX_HURT`: 低音矩形波＋ノイズの重い被弾音（12フレーム）
5. `SFX_HEAL`: 上昇3音アルペジオ（10フレーム）
6. `SFX_PACT`: 幻獣発動の神秘的ヴィブラート和音（16フレーム）
7. `SFX_DENY`: 通行不可・コスト不足のブザー（6フレーム）
8. `SFX_BOSS`: ボス出現／撃破の重厚なファンファーレ（30フレーム）

---

## 8. 開発・ビルド・検証計画（Step 3 実装マイルストーン）

1. **Milestone A — 基盤＆描画プロトタイプ**:
   - ROMヘッダ、SCREEN 2初期化、固定PNT構築、1bitフォント＆6×7カード合成ルーチンを実装し、`openMSX (C-BIOS_MSX1)` で3×3のモノトーン＋赤カード盤面と右HUDを表示確認。
2. **Milestone B — コアループ＆全カード実装**:
   - 方向キー＋カーソル（赤スプライト）、スライド＆山札補充、戦闘計算、契約幻獣3種、全24種カード効果・罠・ボスギミックを実装。
3. **Milestone C — アート量産・PSGサウンド・最終調整**:
   - Python変換ツールで26種すべての 32×32 1bit＋赤ポートレートを生成・組込、タイトル／幻獣選択／リザルト画面、PSG SFX/BGM を実装し、3〜5分で1ラン完走できるバランスへ最終調整。
