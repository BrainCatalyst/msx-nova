Adventures of NOVA（JRPG本編）完全版 詳細仕様書

1. 基本前提・コンセプト

項目	仕様
タイトル	Adventures of NOVA
ジャンル	クラシック・ターン制JRPG（1対1＋召喚タイマン戦術型）
対象ハード	MSX2（V9938 / VRAM 128KB / PSG必須・拡張音源任意）
ROM / セーブ形式	256KB メガロム（ASCII8マッパー：8KB × 32バンク）＋ 8KB SRAM（バッテリーバックアップ）
ターゲット枠	MSXdev2027 Freestyle 部門（英語圏向け公開）
ゲーム内言語	全編英語（大文字ASCII主体、0x20〜0x5F、1バイト単語辞書圧縮対応）
規模感・方針	初代『ドラゴンクエストI』級のリニア進行（1枚ワールドマップ・全5章・4幻獣・4オーブ・全8ダンジョン）。船の自由操縦・飛行移動などは次回作へ温存し、初期作品として確実に完遂可能なスケールに設計する。
世界観テーマ	自然とマナの地 アルカディア（ARCADIA） vs 異界の機械侵攻軍 アイアン・レギオン（IRON LEGION）。世界の中心に突き刺さる鋼鉄の巨塔 DARK CITADEL と中枢 OMEGA CORE の破壊を目指す。

2. 登場キャラクター・存在定義

2.1 主人公

⚬ NOVA（召喚士 / Summoner）
  ⚬ 緑のフード付きマントを纏い、杖を携えた若き召喚士。
  ⚬ 戦闘では後衛に位置し、召喚獣への指示、回復・補助魔法、アイテム使用、共鳴連携技（PACT STRIKE）の発動を担う。

2.2 契約幻獣（全4体）

各章の試練を乗り越えて契約する4体の精霊幻獣。戦闘時はいずれか1体を前衛（盾役兼アタッカー）として召喚する。

幻獣名	属性	契約章	戦闘ロール
FENRIR	水・氷	第1章	バランス型（序盤の主力・氷属性攻撃）
IGNIS	炎	第2章	高火力・パワー型（高HP・高ATK・低SPD）
ZEPHYR	風・雷	第3章	高速・回避特化（先手必勝・雷属性攻撃）
VENOM	毒・石化・闇	第4章	高耐久・搦手型（高HP・高DEF・状態異常付与）

2.3 敵勢力：機械侵攻軍（IRON LEGION）

⚬ 中枢：OMEGA CORE（最終ボス・第1形態および第2形態の連戦）
⚬ 四天王：各エリアの要衝を占拠する機械幹部。最終章では強化型（MK-II）として再戦する。
  1. GEAR KNIGHT（第1章ボス / 歯車と鋼鉄の騎士）
  2. MAGMA GOLEM（第2章ボス / 溶岩炉を内蔵した巨像）
  3. STORM VALKYRIE（第3章ボス / 嵐と雷を操る空中機）
  4. PLAGUE PHANTOM（第4章ボス / 瘴気と状態異常を撒く亡霊機）

3. 全体ストーリー進行チャート・イベント構造

3.1 システム共通仕様

⚬ 自動レベルアップ制（LV1〜LV12）：経験値（EXP）稼ぎを廃止し、各章のミッション完了・主要ボス撃破と連動して自動的にレベルが上昇する。
⚬ 必須アイテム導線：エリア間の進行ロック（跳ね橋、封鎖塔、嵐の海、瘴気地帯、巨塔の障壁）は、対応するキーアイテムの獲得によって段階的に解放される。

3.2 章別進行チャート

章	拠点・主要エリア	進行・ミッション概要	獲得キーアイテム / 習得・解放	到達LV
プロローグ	OAK VILLAGE	機械侵攻軍の襲来と鋼鉄の巨塔出現。NOVAが召喚士として旅立つ。	初期装備（WOOD STAFF / GREEN CLOAK）	LV 1
第1章	OAK VILLAGE / LAKE RUINS	湖畔の遺跡を探索し、GEAR KNIGHT を撃破。蒼の狼と契約。	WATER ORB / FENRIR 契約	LV 2→3
第2章	IRONWOOD / SOUTH MINE	ミッション2-1（跳ね橋復旧）→ ミッション2-2（南鉱山奥の溶岩試練）。MAGMA GOLEM 撃破。	BRIDGE LEVER / FIRE ORB / IGNIS 契約 / WARP（自動）・ESCAPE（老鉱夫）	LV 4→5
第3章	PORT BREEZE / WIND SPIRE	ミッション3-1〜3-3。港町を封鎖する嵐の元凶を断つため天空の尖塔へ。STORM VALKYRIE 撃破。	TOWER KEY / WIND ORB / SEA CHART / ZEPHYR 契約 / 船渡航解放	LV 6→8
第4章	OLD CAPITAL / ROYAL ARCHIVE	船で廃都へ渡航。ミッション4-1〜4-3。瘴気を防ぎつつ地下迷宮・王立書庫を攻略。PLAGUE PHANTOM 撃破。	MANA MASK / DARK ORB / VENOM 契約 / 全幻獣「奥義」解放	LV 9→11
最終章	DARK CITADEL	4つのオーブと鍵で巨塔へ突入。強化四天王（MK-II）を突破し、最上階で OMEGA CORE（2形態）と最終決戦。エンディングへ。	PRISM KEY / 最強武器 ARCADIA STAFF	LV 12

4. フィールド・拠点・ダンジョン・移動手段

4.1 フィールド（ワールドマップ）

⚬ 1枚マップ・5エリア構造：草原・湖（第1章）、鉱山・溶岩地帯（第2章）、港・沿岸（第3章）、海を隔てた廃都・瘴気地帯（第4章）、中央の鋼鉄の巨塔（最終章）。

4.2 歩行以外の移動手段

1. WARP（魔法）：第2章ミッション2-1完了で自動習得。訪問済みの4拠点へ瞬間移動するファストトラベル。
2. ESCAPE（魔法）：第2章 IRONWOOD の老鉱夫から習得。ダンジョン内から地上フィールドへ即時脱出。
3. PORT BREEZE の船：第3章で SEA CHART 入手後に解放。船長に話しかけることで OLD CAPITAL へ渡航する拠点間連絡船（自由操縦なし）。
4. ダンジョン内強制移動ギミック：WIND SPIRE の強風床、DARK CITADEL のワープ床。

4.3 拠点機能一覧（全4拠点）

拠点名	章	施設・機能	備考
OAK VILLAGE	1章	宿屋 / 武器防具・道具屋 / セーブポイント	旅の起点
IRONWOOD	2章	宿屋 / 武器防具・道具屋 / セーブポイント / 老鉱夫（ESCAPE 習得）	鉱山の町
PORT BREEZE	3章	宿屋 / 武器防具・道具屋 / セーブポイント / 船長（渡航）	港町
OLD CAPITAL	4章	セーブポイントのみ（店・宿屋なし）	無人の廃都。補給は WARP で他拠点へ戻る

4.4 モブキャラ（NPC）グラフィック系統

⚬ ROM容量節約のため、拠点NPCは 基本5系統（村人・鉱夫・船員/船長・長老/賢者・店主）の16×16スプライトをパレット切替で使い回す。

5. 武器・防具仕様

購入系（店売り）と入手系（非売品・探索／イベント限定）の2系統で構成する。

進行度	区分	装備名	補正値	特殊効果	入手方法 / 価格
初期	武器	WOOD STAFF	ATK +4 / MAG +2	なし	初期装備
初期	防具	GREEN CLOAK	DEF +4	なし	初期装備
第1章	武器	OAK STAFF	ATK +10 / MAG +6	なし	OAK VILLAGE（120 G）
第1章	防具	LEATHER ROBE	DEF +10	なし	OAK VILLAGE（100 G）
第1章	防具	MIST CLOAK	DEF +14	氷ダメージ半減	非売品（LAKE RUINS 隠し部屋）
第2章	武器	IRON STAFF	ATK +18 / MAG +12	なし	IRONWOOD（450 G）
第2章	防具	MINER COAT	DEF +22	なし	IRONWOOD（400 G）
第2章	武器	FLAME ROD	ATK +22 / MAG +20	炎ダメージ半減	非売品（SOUTH MINE 奥の古代宝箱）
第3章	武器	SILVER STAFF	ATK +28 / MAG +24	なし	PORT BREEZE（1,200 G）
第3章	防具	SEA CLOAK	DEF +34	なし	PORT BREEZE（1,100 G）
第3章	防具	GALE MANTLE	DEF +38 / SPD +10	雷ダメージ半減	非売品（WIND SPIRE 中層の封印箱）
第4章	防具	AEGIS ROBE	DEF +52	毒・麻痺・石化耐性50% / 瘴気床ダメージ半減	非売品（ROYAL ARCHIVE 秘蔵庫）
最終章	武器	ARCADIA STAFF	ATK +45 / MAG +40	全幻獣のATK +25%	非売品（DARK CITADEL 隠された祭壇）

6. アイテム仕様

6.1 キーアイテム一覧（全9種）

⚬ 契約のオーブ（4種）：WATER ORB / FIRE ORB / WIND ORB / DARK ORB
⚬ 進行用キーアイテム（5種）：BRIDGE LEVER / TOWER KEY / SEA CHART / MANA MASK / PRISM KEY

6.2 消費アイテム一覧（全8種）

⚬ 所持方式：種別固定のスタック管理（各1バイト、最大99個。SRAM 8バイトで完結）。戦闘中はNOVAのターン行動として消費。

アイテム名	区分	対象	効果	価格 / 入手
HERB	HP回復	自分/幻獣	HP 45 回復（HEAL 相当）	20 G（全拠点）
HI-HERB	HP回復	自分/幻獣	HP 130 回復（HEALRA 相当）	80 G（第2章以降）
MANA DROP	MP回復	NOVA	MP 25 回復	100 G（第2章以降）
MANA ELIXIR	MP回復	NOVA	MP 完全回復	非売品（宝箱・強敵ドロップ）
ANTIDOTE	状態異常	自分/幻獣	毒（RUST GAS 等）を回復	25 G（全拠点）
REMEDY	状態異常	自分/幻獣	全状態異常（毒・麻痺・石化）を回復	90 G（第3章以降）
SMOKE BOMB	探索補助	戦闘	雑魚戦から確実に逃走（ボス戦無効）	40 G（全拠点）
PACT GEM	戦闘特化	NOVA＋幻獣	PACTゲージを即座に100%にする	非売品（ダンジョン宝箱限定）

6.3 拠点別・道具屋ラインナップ

⚬ OAK VILLAGE：HERB / ANTIDOTE / SMOKE BOMB
⚬ IRONWOOD：HERB / HI-HERB / MANA DROP / ANTIDOTE / SMOKE BOMB
⚬ PORT BREEZE：HI-HERB / MANA DROP / REMEDY / SMOKE BOMB
⚬ OLD CAPITAL：なし

6.4 消費アイテム使用メッセージ（英語実装）

⚬ NOVA USES HERB! HP RESTORED!
⚬ NOVA USES MANA DROP! MP RESTORED!
⚬ NOVA USES REMEDY! STATUS CLEARED!
⚬ NOVA CRUSHES PACT GEM! PACT GAUGE IS MAX!
⚬ NOVA THROWS SMOKE BOMB! ESCAPED SAFELY! / IT HAS NO EFFECT ON THIS FOE!

7. 戦闘システム・数値バランス設計

7.1 基本ルール・ターン処理

⚬ 1ターン1コマンド制：FIGHT / ARTS / MAGIC / SUMMON / ITEM / RUN / PACT STRIKE から1行動を選択。
⚬ 前衛・後衛被弾ルール：
  ⚬ 幻獣召喚中は、敵の単体攻撃はすべて幻獣（前衛）が受ける。
  ⚬ 幻獣のHPが0になると強制送還（その戦闘中は再召喚不可）となり、以降はNOVAが直接ダメージを受ける。
  ⚬ 全体攻撃はNOVAと召喚中幻獣の両方が被弾する。
⚬ 敗北条件：NOVAのHPが0で敗北（最終訪問拠点へ帰還、所持GOLD半減、進行フラグ維持）。
⚬ 行動順：\text{Score} = \text{SPD} + \text{Rand}(0 \sim 7) の高い順（召喚中は幻獣のSPDを参照）。

7.2 NOVA 成長テーブル（自動LV UP制：LV1〜LV12）

LV	到達タイミング	MAX HP	MAX MP	ATK	DEF	MAG	SPD
1	ゲーム開始	40	12	8	6	10	8
2	1章 湖畔の遺跡クリア	55	18	11	9	14	10
3	1章 完了（FENRIR契約）	70	24	14	12	18	12
4	2章 ミッション2-1完了	90	32	18	16	24	15
5	2章 完了（IGNIS契約）	115	40	22	20	30	18
6	3章 ミッション3-1完了	140	48	26	24	36	21
7	3章 ミッション3-2完了	165	56	30	28	42	24
8	3章 完了（ZEPHYR契約）	195	66	35	33	50	28
9	4章 ミッション4-1完了	225	76	40	38	58	32
10	4章 ミッション4-2完了	260	88	46	44	66	36
11	4章 完了（VENOM契約・奥義解放）	300	100	52	50	76	40
12	最終章 強化四天王撃破	350	120	60	58	88	45

7.3 4幻獣ステータス算出係数（NOVA基礎値連動・>> 3 整数比）

幻獣名	HP係数	ATK係数	DEF係数	SPD係数
FENRIR	×1.25 (10/8)	×1.25 (10/8)	×1.125 (9/8)	×1.25 (10/8)
IGNIS	×1.375 (11/8)	×1.50 (12/8)	×1.00 (8/8)	×0.875 (7/8)
ZEPHYR	×1.00 (8/8)	×1.125 (9/8)	×0.875 (7/8)	×1.625 (13/8)
VENOM	×1.50 (12/8)	×1.00 (8/8)	×1.375 (11/8)	×1.00 (8/8)

7.4 ダメージ計算式・回復量（Z80整数演算仕様）

⚬ 物理攻撃：
  
  $$\text{Base} = \text{ATK} - \lfloor \text{DEF} / 2 \rfloor$$
  $$\text{Damage} = \max\left(1, \text{Base} + \lfloor \text{Base} \times \text{Rand}(-1 \sim +1) / 8 \rfloor\right)$$
⚬ 魔法・幻獣固有技：
  
  $$\text{Base} = \text{SkillPower} + \lfloor (\text{MAG} \text{ or } \text{ATK}) \times \text{Scale} \rfloor - \lfloor \text{敵DEF} / 4 \rfloor$$
  ⚬ 弱点属性：1.5倍（Base + (Base >> 1)） / 耐性属性：0.5倍（Base >> 1）
⚬ PACT STRIKE（連携技）：敵DEF無視、\text{基本威力} \times 2.0 + \text{弱点補正}（MP消費0）。
⚬ 回復魔法：HEAL（MP 4 / HP 45回復）、HEALRA（MP 10 / HP 130回復）、FULL HEAL（MP 20 / HP全回復）。

7.5 PACTゲージ増減仕様（0〜100%）

トリガー	増加量	備考
幻獣が通常攻撃・固有技を実行	+20%	弱点属性ヒット時は +30%
幻獣が敵からダメージを受ける	+15%	盾役として耐えるほど上昇
NOVAが補助・回復魔法を使用	+15%	支援行動を評価
PACT GEM を使用	+100%	即座にMAX
PACT STRIKE を発動	0%にリセット	発動直後に全消費（戦闘終了時も0%にリセット）

7.6 敵パラメータ・GOLD経済バランス目安（章別）

章	想定LV	雑魚敵 HP / ATK / DEF	雑魚GOLD	中ボス HP	章ボス（四天王等） HP
第1章	LV 1〜3	25〜45 / 12〜18 / 6〜10	15〜25 G	140	260（GEAR KNIGHT）
第2章	LV 4〜5	65〜100 / 28〜38 / 16〜24	45〜70 G	320	550（MAGMA GOLEM）
第3章	LV 6〜8	120〜180 / 48〜64 / 30〜42	95〜140 G	620	950（STORM VALKYRIE）
第4章	LV 9〜11	210〜300 / 75〜96 / 48〜62	160〜240 G	1,100	1,600（PLAGUE PHANTOM）
最終章	LV 11〜12	320〜420 / 105〜125 / 66〜80	280〜380 G	1,400（強化四天王）	2,400（OMEGA CORE 2形態計）

8. UI・画面レイアウト設計（MSX2 SCREEN 5準拠）

8.1 画面モード・フォント・パレット

⚬ 画面モード：SCREEN 5（256×212ドット / 同時16色・512色パレット / スプライトモード2）
⚬ フォント：8×8ドット等幅英語フォント（画面全体：横32文字×縦26行、ウィンドウ内：横28〜30文字×縦4行、1セリフ最大80〜100文字）
⚬ 16色パレット割り当て：
  ⚬ 色0：透明色
  ⚬ 色1〜5（UI固定色）：黒（背景）、白（文字）、灰（枠影・無効）、黄（カーソル・PACT MAX）、赤（HP警告・ダメージ）
  ⚬ 色6〜15（シーン別可変色・10色）：エリアや敵・幻獣の属性に応じて動的切替

8.2 タイトル・セーブデータ選択画面

⚬ Y=16〜111：ADVENTURES OF NOVA ロゴ ＋ 鋼鉄の巨塔背景
⚬ Y=136〜183：NEW GAME / CONTINUE（有効SRAMデータ存在時のみ選択可）
⚬ Y=196〜203：BRAIN CATALYST / MSX2

8.3 探索画面（フィールド・拠点・ダンジョン）

⚬ Y=0〜207（208px）：マップ全画面表示領域（16×16タイル × 横16マス × 縦13マス、NOVA中央固定）
⚬ Y=208〜211（4px）：下部予備帯（黒）
⚬ 場所ラベル枠（オーバーレイ）：画面上部中央に黒背景＋白枠の小さな1行ウィンドウ（高さ16px、例：ARCADIA / LAKE RUINS B1）をエリア切替時に2〜3秒フェード表示。
⚬ ステータス確認：常時非表示。メニュー開閉時に左ウィンドウで確認するほか、溶岩・瘴気床を踏んだ際は画面赤フラッシュ＋下部 HP-5! アラートで即時通知する。
⚬ 会話ウィンドウ：画面下部（Y=148〜203 / 高さ56px、全幅256px）に展開。

8.4 戦闘画面（フロントビュー＋幻獣ポートレート枠）

Y座標	高さ	領域	表示内容
Y=0〜19	20px	敵情報バー	左：敵名 / 右：ボスHPゲージ・バリア属性・状態異常アイコン
Y=20〜123	104px	バトルビュー	中央〜右（最大128×96px）：敵グラフィック＋背景 / 左枠（48×48px）：召喚中幻獣ポートレート
Y=124〜155	32px	味方ステータス帯	上段：NOVA HP/MP / 下段：幻獣名 HP ＋ PACT [========] 100%
Y=156〜211	56px	コマンド／ログ	入力時：左に2列×3行（FIGHT/ARTS/MAGIC/SUMMON/ITEM/RUN＋100%時 PACT STRIKE）、右に説明。実行時：全幅4行ログ。

8.5 探索メニュー（全6項目）

STATUS / MAGIC / ITEM / EQUIP / BEASTS（契約幻獣確認・初期召喚設定） / KEY ITEMS

9. MSX2 技術・データ構造設計

9.1 メガロム・バンク割り当て（256KB / ASCII8：8KB × 32バンク）

バンク	容量	格納データ
Bank 0〜3	32KB	メインプログラム常駐領域（起動、ループ、VDP制御、マップ・戦闘・UIエンジン）
Bank 4〜5	16KB	サウンドドライバ ＆ BGM 14曲・SE 20種
Bank 6〜7	16KB	テキスト・イベントスクリプト・単語辞書テーブル
Bank 8〜9	16KB	マスターデータテーブル（敵・ボス・魔法・装備・アイテム・成長表）
Bank 10〜13	32KB	マップデータ（ワールドマップ・4拠点・全8ダンジョン・イベント/宝箱テーブル）
Bank 14〜17	32KB	探索用BGタイル・8×8フォント・UI枠・NOVA/モブ5系統スプライト
Bank 18〜27	80KB	戦闘用グラフィック（雑魚・中ボス・四天王・OMEGA CORE・4幻獣ポートレート・背景）
Bank 28〜31	32KB	タイトル・OP/ED演出用グラフィック ＆ 予備領域

9.2 VRAM 128KB（4ページ）運用

⚬ Page 0（00000h〜07FFFh）：表画面（表示用）。Y=212〜255の非表示領域にスプライトアトリビュート/カラーテーブルを配置。
⚬ Page 1（08000h〜0FFFFh）：裏画面・退避バッファ。ウィンドウや場所ラベル表示前の背景矩形を HMMM で退避し、クローズ時に即時復帰。
⚬ Page 2（10000h〜17FFFh）：静的アセットキャッシュ（フォント、UI枠、16×16 BGタイル）。
⚬ Page 3（18000h〜1FFFFh）：戦闘アセットキャッシュ（敵・幻獣ポートレート・背景）。上位種・MK-IIは同一ビットマップ＋パレット切替で省容量化。

9.3 SRAMセーブデータ構造（8KB SRAM内）

⚬ 1スロット 128バイト固定長 × 2重化（メイン＋バックアップ計256バイト） ＋ 16bitチェックサム検証。

オフセット	サイズ	項目	内容
0x00〜0x03	4B	マジックヘッダ	"NOVA"
0x04〜0x05	2B	チェックサム	16bit CRC / 加算チェックサム
0x06〜0x0D	8B	基本ステータス	LV(1B), 現HP(2B), 現MP(2B), GOLD(2B), 初期召喚幻獣ID(1B)
0x0E〜0x15	8B	現在地情報	マップID(1B), X(1B), Y(1B), 向き(1B), 訪問済み拠点フラグ(1B), 予備(3B)
0x16〜0x19	4B	装備	武器ID(1B), 防具ID(1B), 所持装備ビットフラグ(2B)
0x1A〜0x21	8B	消費アイテム	全8種の所持数（各1バイト、0〜99）
0x22〜0x25	4B	キー＆魔法	キーアイテム9種フラグ(2B), 習得魔法10種フラグ(2B)
0x26〜0x27	2B	幻獣＆奥義	4幻獣契約フラグ(4bit), 奥義解放フラグ(1bit), 予備
0x28〜0x2F	8B	イベントフラグ	最大64フラグ（ミッション、橋、嵐、障壁、ボス撃破等）
0x30〜0x37	8B	宝箱・石碑	最大64箇所の取得状態
0x38〜0x7F	72B	予約・拡張	プレイ時間、エンカウントカウンタ、将来拡張用

9.4 英語テキスト単語辞書圧縮仕様

⚬ 0x00：文字列終端 / 0x01：改行 / 0x02：キー待ち / 0x03：動的変数展開（幻獣名・敵名・数値等）
⚬ 0x20〜0x5F：通常ASCII文字（大文字・数字・記号64種）
⚬ 0x80〜0xFF：1バイト単語辞書トークン（最大128語）（例："NOVA", "THE ", "IRON LEGION", "PHANTOM BEAST", "ARCADIA", "DARK CITADEL" 等）によりテキスト容量を約40〜50%削減。

10. BGM・SE（サウンド）リスト設計

10.1 音源・チャンネル運用（Bank 4〜5：16KB内）

⚬ 必須ベース音源：PSG（AY-3-8910 / 3ch＋ノイズ）。Ch.A＝メインメロディ、Ch.B＝ハーモニー、Ch.C＝ベース（SE再生時のみ優先割り込み）。
⚬ 拡張音源（任意）：起動時自動検出により FM音源（OPLL）または SCC でのリッチ化余地を確保。
⚬ 容量見積もり：ドライバ 2〜4KB ＋ BGM 14曲 8〜10KB ＋ SE 20種 1KB ＝ 合計 11〜15KB。

10.2 BGMリスト（全14曲：ループ11＋ジングル3）

No.	曲名（仮）	使用シーン	形式
01	TITLE: ARCADIA	タイトル画面	ループ
02	IRON INVASION	プロローグ・機械軍イベント	ループ
03	FIELD: OVERWORLD	フィールド全域	ループ
04	PEACEFUL TOWN	拠点（OAK VILLAGE / IRONWOOD / PORT BREEZE）	ループ
05	SILENT RUINS	廃都（OLD CAPITAL）	ループ
06	ANCIENT DUNGEON	通常ダンジョン全般	ループ
07	DARK CITADEL	最終ダンジョン（DARK CITADEL）	ループ
08	NORMAL BATTLE	通常戦闘	ループ
09	TRIAL & MID-BOSS	中ボス・幻獣試練・装備守護ボス	ループ
10	FOUR KINGS	四天王戦・強化四天王MK-II戦	ループ
11	OMEGA CORE	最終決戦（OMEGA CORE 第1・第2形態）	ループ
12	VICTORY	戦闘勝利ファンファーレ	ジングル
13	SPIRIT PACT	幻獣契約・オーブ／重要アイテム獲得	ジングル
14	RESTORED WORLD	エンディング・スタッフロール	完奏/ループ

10.3 SE（効果音）リスト（全20種）

⚬ UI・システム系（7種）：SE_CURSOR / SE_DECIDE / SE_CANCEL / SE_ERROR / SE_LEVELUP / SE_INN / SE_SAVE
⚬ 探索系（5種）：SE_STAIRS / SE_CHEST / SE_UNLOCK / SE_WARP / SE_FLOOR_DMG
⚬ 戦闘系（8種）：SE_HIT_NORMAL / SE_HIT_WEAK / SE_DAMAGE / SE_MAGIC_HEAL / SE_SUMMON / SE_PACT_MAX / SE_PACT_STRIKE / SE_ENEMY_DOWN