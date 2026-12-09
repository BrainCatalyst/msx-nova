#!/usr/bin/env python3
"""
Generate PJ06 Comprehensive Master Technical Report (All 13 Domains / Wave 1-10 / 112 ROMs on disk = 111 Main Series + 1 Picross)
+ Final MSX1 vs MSX2 Genre Feasibility Matrix & Technical Breakthrough Audit in both:
  1. Markdown: PJ06_Master_PoC_Report.md
  2. Self-contained HTML with all 112 ROMs + highlight detail plates embedded as base64
     verified TMS9918A SCREEN 2 VRAM screenshots:
     PJ06_Master_PoC_Report.html
"""
import os
import base64
import html

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
BUILD_DIR = os.path.join(BASE_DIR, "build")


def rom_used_bytes(fn):
    """Accurate used bytes inside 32KB Flat ROM (handles both contiguous & ORG $8000 2-page layouts)."""
    data = open(os.path.join(BUILD_DIR, fn), "rb").read()
    pad = data[-1]
    p1_end = 0x4000
    while p1_end > 0 and data[p1_end - 1] == pad:
        p1_end -= 1
    p2_end = 0x8000
    while p2_end > 0x4000 and data[p2_end - 1] == pad:
        p2_end -= 1
    if p2_end == 0x4000:
        return p1_end
    if p1_end < 0x3F00:
        return p1_end + (p2_end - 0x4000)
    return p2_end


def png_b64(fn):
    data = open(os.path.join(BUILD_DIR, fn), "rb").read()
    return base64.b64encode(data).decode("ascii")


DOMAINS = [
    {
        "code": "D1",
        "title": "領域 1：RPG（アクションRPG・3Dダンジョン・古典ハイブリッドRPG）",
        "subtitle": "3カテゴリ・5 ROM・完了",
        "summary": "初期のトップダウンARPG基盤（Ed.A/Ed.C）に加え、倉庫番8×8で確立した「3ウィンドウ＋ミニマップ＋モノトーン抑制配色」を一人称3Dダンジョン（ワイヤーフレーム版＆統一7段石灰岩石壁版）へ直結。さらに2D城下町↔2D広域フィールド↔1人称3D地下迷宮を32KB 1本へシームレス統合した古典ハイブリッドRPG『NOVA CHRONICLE』を完走実証。",
        "report": "PJ06_PoC_Report.md / PJ06_Master_PoC_Report.md",
        "items": [
            ("ARPG-A", "ASHEN CRYPT Ed.A（画面固定スライド）", "pj06_edA_slide.rom", "verify_edA_walk.png", "◎ 本編採用可", "32×16固定部屋＋端スライド、半キャラずらし戦闘、Bank 2スリムHUD"),
            ("ARPG-C", "ASHEN CRYPT Ed.C（常時2pxスクロール）", "pj06_edC_smooth2px.rom", "verify_edC_walk.png", "○ 技術実証", "64×32常時2px 4位相LUT＋OTIR×2。一部境界に微細なちらつき残存"),
            ("3DD-W", "LABYRINTH 3D（ワイヤーフレーム版）", "pj06_dungeon3d_wire.rom", "verify_d3d_wire_boot.png", "◎ 合格", "3ウィンドウ＋16×12(4×4px)オートマップ・バイト整列透視(7/8勾配・色破綻0)・[V]石壁切替・3階層＋ボス"),
            ("3DD-S", "LABYRINTH 3D（統一7段石壁タイル版）", "pj06_dungeon3d_stone.rom", "verify_d3d_stone_boot.png", "◎◎ 本編採用可", "正面2:1＆左右側面が90°角で1pxズレなく噛み合う統一7段石灰岩石積み(16/10/6/4/2px)・鉄鍵扉・[V]ワイヤー切替"),
            ("RPG-H", "NOVA CHRONICLE（2D町＋フィールド＋3D迷宮）", "pj06_rpg_classic.rom", "verify_rpg_overworld.png", "◎◎ 完成版", "単一3ウィンドウ殻内に2Dソリス町(王/宿/段階武器屋)↔2D広域フィールド↔3D日蝕地下迷宮B1F/B2F＋ボス＋大団円を32KB統合(10/10全編クリア済)"),
        ],
    },
    {
        "code": "D2",
        "title": "領域 2：レトロゲーム（ACT・STG・探索・迷宮・擬似3D・古典アーケード）",
        "subtitle": "7カテゴリ・22 ROM・完了（古典アーケード4本V2改修含む）",
        "summary": "ファミコン／アーケード黄金期のアクション・STG・擬似3D 18本に加え、ビデオゲーム原点の古典アーケード4タイトル（PONG／BREAKOUT／SPACE INVADERS／PAC-MAN）を実機検証＆V2徹底改修。特にBREAKOUTのX→Y分離スイープ物理（1列消し根絶）、INVADERSの縦長20×24ステージ＆タイトーカラー帯再現、そしてPAC-MANの「ドルアーガ式16パターン自動接続2px細壁＋14px広通路」を実証。",
        "report": "PJ06_SideScroll / SHMUP / Puzzle_Fixed / Action_Castlevania / Druaga_Kai / Pseudo3D / Master",
        "items": [
            ("ACT-1", "ワギャン系 1px（8位相）", "pj06_wagyan_1px.rom", "verify_wag1.png", "◎ 合格", "RAM_PAIR_MAP＋8倍展開で横1px 60fps（CPU 59%）、音波スタン足場"),
            ("ACT-2", "ワギャン系 2px（4位相）", "pj06_wagyan_2px.rom", "verify_wag2.png", "◎ 合格", "88/256パターン消費の軽量2px横スクロール比較版"),
            ("ACT-3", "SMB系 2px（4位相）", "pj06_smb_2px.rom", "verify_smb2.png", "◎ 合格", "踏みつけバウンス・?ブロック頭突き・ダッシュ・128×16ステージ"),
            ("STG-1", "スターフォース系 縦1px", "pj06_starforce_1px.rom", "verify_sf1.png", "◎ 合格", "縦1pxカラークラッシュ0（CPU 48%）、地上コア破壊"),
            ("STG-2", "ツインビー系 縦1px", "pj06_twinbee_1px.rom", "verify_tb1.png", "◎ 合格", "対空ショット＋地上ボム、雲から飛び出す色変化ベル"),
            ("STG-3", "グラディウス系 横1px", "pj06_gradius_1px.rom", "verify_grad1.png", "◎ 合格", "パワーアップバー・16F追従オプション・BG大型ボス＋16B差分ログ"),
            ("STG-4", "R-TYPE系 横1px", "pj06_rtype_1px.rom", "verify_rtyp1_bgbeam.png", "◎ 合格", "1pxチャージ→48px BG波動砲・無敵フォース・3×2 BGボス＋SATローテ"),
            ("#5-1", "ジャウスト系", "pj06_joust.rom", "verify_joust.png", "◎ 合格", "単射羽ばたき＋オート連射、左右慣性＆端ワープ、高度差槍対決"),
            ("#5-2", "ドンキーコング系", "pj06_dkong.rom", "verify_dkong.png", "◎ 合格", "全高22×24＋右パネル、5種タイルによる1px段差斜め鉄骨＆坂道樽"),
            ("#5-3", "マリオブラザーズ系", "pj06_mariobros.rom", "verify_mariobros.png", "◎ 合格", "床下突き上げ転倒・中央3回POWブロック・四隅土管ワープ"),
            ("#5-4", "スーパーアラビアン系", "pj06_arabian.rom", "verify_arabian.png", "◎ 合格", "全高22×24 4階層宮殿・金ロープ昇降・壺回収・飛び蹴り"),
            ("#1-1", "コントラ系 ラン＆ガン 1px", "pj06_contra_1px.rom", "verify_contra.png", "◎ 合格", "横1px 60fps（37T/タイル）、8方向射撃・伏せ撃ち・スプレッドガン"),
            ("#1-2", "悪魔城ドラキュラ系 1px", "pj06_dracula_1px.rom", "verify_dracula.png", "◎ 合格", "横1px 60fps、16/24px伸縮ムチ・斜め階段・銀の短剣・吸血鬼ボス"),
            ("#1-3", "探索型キャッスルバニア MV", "pj06_castlevania_mv.rom", "verify_mv_entrance.png", "◎ 合格", "3×3＝9部屋瞬時切替（CPU 23%）、フォグミニマップ＆4種レリック"),
            ("#7-1", "ドルアーガの塔系", "pj06_druaga.rom", "verify_druaga.png", "○ 課題発見", "21×21迷宮・抜剣＆盾・3種宝箱。8×8等幅壁の圧迫感→ARC-4パックマンV2で2px細壁解を実証済"),
            ("#7-2", "カイの冒険系", "pj06_kai.rom", "verify_kai.png", "◎ 合格", "押しっぱなし連続浮遊＋低重力ドリフト＋全高22×24縦塔"),
            ("#8-1", "スペースハリアー系 擬似3D", "pj06_harrier.rom", "verify_harrier.png", "◎ 合格", "64タイル放射床＋PCT1 8F OTIR×2、8×16 2色人型ヒーロー（Rev 2）"),
            ("#8-2", "アウトラン系 擬似3D", "pj06_outrun.rom", "verify_outrun.png", "◎ 合格", "64×8海辺パノラマ＋対角ロードエッジ（Δ=0/±1/±2）連続斜線（Rev 2）"),
            ("ARC-1", "CLASSIC PONG（モノクロCRT）", "pj06_pong.rom", "verify_pong_play.png", "◎ 合格", "巨大3×5レトロスコア・1P対CPU(3段階)＆2P対戦・打点スピン＆ラリー加速・11点先取"),
            ("ARC-2", "CLASSIC BREAKOUT（X/Y分離物理 V2）", "pj06_breakout.rom", "verify_breakout_play.png", "◎ 合格(刷新)", "6色＋2打スチール全3面・X→Y2段階スイープ＆2頂点プローブ＋ロールバックで1列消し・めり込み完全ゼロ"),
            ("ARC-3", "SPACE INVADERS（縦長タイトーカラー V2）", "pj06_invaders.rom", "verify_invaders_play.png", "◎ 合格(刷新)", "中央20×24(160×192px)ヘアライン縦枠・赤UFO＋5色40体編隊＋破壊可能緑トーチカ4基・4音心拍PSGベース"),
            ("ARC-4", "CLASSIC PAC-MAN（細壁・広通路 V2）", "pj06_pacman.rom", "verify_pacman_play.png", "◎ 合格(刷新)", "ドルアーガ式16パターン自動接続2px細壁＋14px広通路（12×12キャラ非干渉）・190ドット＆4ゴーストAI"),
        ],
    },
    {
        "code": "D3",
        "title": "領域 3：パズル＆パズルアクション",
        "subtitle": "2カテゴリ（#6・#4）・13 ROM・完了",
        "summary": "「全高24行＋右128px 3バンク横断スリムフォントHUD」が16×16落ち物パズルと抜群の相性を発揮。コラムス、グンペイ Rev 2、『PUYO PUYO 16X16 完成版』に加え、『SOKOBAN 16X16 完成版（68面）』およびシンプル抑制配色（モノトーン＋3色アクセント）を確立した『SOKOBAN 8X8 3ウィンドウ版』まで到達。",
        "report": "PJ06_Puzzle_Fixed / PuzzleAction_Part1 / PuzzleAction_Part2",
        "items": [
            ("#6-1", "TETRIS 8X8（下部HUD版）", "pj06_tetris.rom", "verify_tetris.png", "◎ 一発合格", "10×16ウェル・7種ミノ×4回転・ゴースト・ハードドロップ"),
            ("#6-2", "TETRIS 8X8（全高サイド版）", "pj06_tetris_side.rom", "verify_tetris_side.png", "◎ 合格", "標準10×20フルウェル＋左右均等80px 3バンク横断パネル"),
            ("#6-3", "DR. NOVA 8X8（下部HUD版）", "pj06_drmario.rom", "verify_drmario.png", "◎ 一発合格", "8×15瓶・3色ウイルス・2連結カプセル回転・重力カスケード連鎖"),
            ("#6-4", "DR. NOVA 8X8（全高サイド版）", "pj06_drmario_side.rom", "verify_drmario_side.png", "◎ 合格", "左8×16フルボトル＋右160px大型パネル（標本＋3行ログ）"),
            ("#6-5", "COLUMNS 16X16（古代神殿）", "pj06_columns.rom", "verify_columns_play.png", "◎ 合格", "全高24行＋右128px 3バンクHUD、6×11 6色宝石＋マジックジュエル・4方向3連結・カスケード連鎖"),
            ("#6-6", "GUNPEY 16X16（モノクロ Rev 2）", "pj06_gunpey.rom", "verify_gunpey_lit.png", "◎ 合格(刷新)", "5×10ミニマル白線黒地・1×2スプライト枠(横1枚)・左右無向グラフ接続＆均一金白発光カウントダウン"),
            ("#6-7", "PUYO PUYO 16X16 完成版", "pj06_puyo.rom", "verify_puyo_play.png", "◎◎ 完成版", "6×12 5色単色＋白目下プニュ造形・4px縦細連結・タイトル(3/4/5色・速度・おじゃま)・CW/CCW・全消し・2ch BGM"),
            ("#4-1", "ロードランナー 8X8", "pj06_loderunner.rom", "verify_loderunner.png", "◎ 合格", "本家同一28×16無縮小1画面収容、左右穴掘り・頭上歩行ブリッジ"),
            ("#4-2", "フラッピー 8X8（Rev 4）", "pj06_flappy.rom", "verify_flappy.png", "◎ 合格", "64半列＋14タイルBG合成による横4px半マスずらし＆4方向挟み砕き"),
            ("#4-3", "バベルの塔 8X8（Rev 3）", "pj06_babel.rom", "verify_babel.png", "△ 8×8限界", "Lストーン内側足場が8×8単一タイルで分離不能→16×16必須と結論"),
            ("#4-4", "エッガーランド 8X8（Rev 2）", "pj06_eggerland.rom", "verify_eggerland.png", "◎ 合格", "2D 4×4象限BG合成（15パターン）で4方向4px半マス配置＆視線遮蔽"),
            ("#4-5A", "SOKOBAN 16X16 完成版（精選68面）", "pj06_sokoban.rom", "verify_sokoban_play.png", "◎◎ 完成版", "42_soko精選全68面(最大16×11)を256×176フル16×16無縮小＋下2行スリムHUD＋2層作業員＋512手Undo＋2ch BGMで収録"),
            ("#4-5B", "SOKOBAN 8X8 3ウィンドウ抑制配色版（68面）", "pj06_sokoban_8x8.rom", "verify_soko8_play.png", "◎◎ 完成版", "モノトーン＋3色アクセント(アンバー/エメラルド/シアン)の3画面構成（左16×14盤・右情報窓・下メッセージ窓）。3D迷宮＆RPGの原型"),
        ],
    },
    {
        "code": "D4",
        "title": "領域 4：#9 テーブル＆ボードゲーム",
        "subtitle": "全20ジャンル・20 ROM・完了（全勝）",
        "summary": "60桁プロポーショナル・スリムフォントHUDと、8×8高密度盤面から32×16フルサイズ牌（ドミノRev 2）・左右タイル境界3D立体ペグ（ペグソリティアRev 2）までのスケール使い分けにより、全20タイトルをカラークラッシュゼロ・実戦CPU AI付きで完全制覇。MSX1 SCREEN 2の最強得意領域。",
        "report": "PJ06_Tabletop_PoC_Report.md",
        "items": [
            ("#9-1", "リバーシ（オセロ）", "pj06_reversi.rom", "verify_reversi.png", "◎ 合格", "16×16立体ディスク・合法手表示・角評価CPU AI"),
            ("#9-2", "連珠・五目並べ 15×15", "pj06_renju.rom", "verify_renju.png", "◎ 合格", "8×8高密度15×15フル碁盤1画面無縮小・攻防CPU AI"),
            ("#9-3", "囲碁（4/5/7/9路盤）", "pj06_go.rom", "verify_go_9x9.png", "◎ 合格", "4サイズ切替・BFS呼吸点＆コウ禁止・中国ルール地計算"),
            ("#9-4", "バックギャモン", "pj06_backgammon.rom", "verify_backgammon.png", "◎ 合格", "24ポイント三角盤・ヒット＆バー復帰・ゾロ目4回行動・ベアオフ"),
            ("#9-5", "チェス 8×8", "pj06_chess.rom", "verify_chess.png", "◎ 合格", "16×16スタントン駒・チェック＆プロモーション・駒価値AI"),
            ("#9-6", "将棋（5×5漢字／9×9本将棋）", "pj06_shogi.rom", "verify_shogi_5x5.png", "◎ 合格", "16×16漢字5×5＆8×8本将棋両対応・成り・持ち駒打ち込み"),
            ("#9-7", "四川省＆立体上海（2-in-1）", "pj06_shisen.rom", "verify_shisen.png", "◎ 合格", "2角接続ルート描画＋4層立体ビットマップ上海を1ROM収録"),
            ("#9-8", "二人打ち立直麻雀", "pj06_mahjong.rom", "verify_mahjong.png", "◎ 合格", "16×16色分け牌・立直・ドラ・自動聴牌＆翻数／点数計算"),
            ("#9-9", "定番トランプ 3-in-1", "pj06_cards.rom", "verify_solitaire.png", "◎ 合格", "クロンダイク・ビデオポーカー・ブラックジャック3本統合"),
            ("#9-10", "花札（こいこい）", "pj06_hanafuda.rom", "verify_hanafuda.png", "◎ 合格", "全12ヶ月48枚専用ドット絵・五光〜猪鹿蝶判定・こいこい選択"),
            ("#9-11", "バトルシップ（海戦）", "pj06_battleship.rom", "verify_battleship.png", "◎ 合格", "左右10×10デュアル海図・手動回転配置・Hunt & Target AI"),
            ("#9-12", "マスターマインド", "pj06_mastermind.rom", "verify_mastermind.png", "◎ 合格", "色＋数字6色カプセル・厳密2パスHit/Blow判定・直接入力"),
            ("#9-13", "軍人将棋（ストラテゴ）", "pj06_gunjin.rom", "verify_gunjin.png", "◎ 合格", "6×8戦場＋河川二橋・Fog-of-War・工兵／スパイ特則＆フェアAI"),
            ("#9-14", "マインスイーパー", "pj06_minesweeper.rom", "verify_minesweeper.png", "◎ 合格", "最大24×15 EXPERT・初手安全保証・1KB BFS連鎖・コード開封"),
            ("#9-15", "チェッカー", "pj06_checkers.rom", "verify_checkers.png", "◎ 合格", "強制捕獲・3段連続ジャンプ連鎖・王冠昇格・1手先安全AI"),
            ("#9-16", "マンカラ（カラハ）", "pj06_mancala.rom", "verify_mancala.png", "◎ 合格", "24×24木彫ボウル・1粒配りアニメ＋上昇音階SE・着地予測スター"),
            ("#9-17", "コネクト4（四目並べ）", "pj06_connect4.rom", "verify_connect4.png", "◎ 合格", "7×6立体縦型ラック・落下アニメ・自滅防止SMART/EASY AI"),
            ("#9-18", "ヤッツィー", "pj06_yahtzee.rom", "verify_yahtzee.png", "◎ 合格", "Bank 1全256タイル動的スリム描画で全13役YOU|CPU2列1画面収容"),
            ("#9-19", "ドミノ（フルサイズ Rev 2）", "pj06_dominoes.rom", "verify_dominoes.png", "◎ 合格(刷新)", "面積4倍の32×16卓上＆16×32手牌・自動3/4段サーペンタイン切替"),
            ("#9-20", "ペグソリティア（細身3D Rev 2）", "pj06_pegsolitaire.rom", "verify_pegsolitaire.png", "◎ 合格(刷新)", "左右タイル境界円柱ライティングの細身3Dペグ・パリティ検証済3盤面"),
        ],
    },
    {
        "code": "D5",
        "title": "領域 5：#10 スポーツゲーム",
        "subtitle": "4競技・9 ROM・一時ペンディング（Pending）",
        "summary": "VDP 16×16スプライト（$E2）と横4枚/走査線実機検証を解禁し、市販MSX1限界級の野球PRO、ナイター3Dホームランダービー、2枚抜きストラックアウト9、512pxサッカー・フットサル・384pxバスケを実現。競技場BGは極めて高品質だが、リアル球技特有の大型人体モーション表現・差別化の壁を確認し一時ペンディング。",
        "report": "PJ06_Sports_PoC_Report.md",
        "items": [
            ("#10-1", "野球 初版（1画面フル）", "pj06_baseball.rom", "verify_baseball.png", "△ 限界確認", "8×8単色1画面統合試作。選手の窮屈さと視認性限界を特定"),
            ("#10-1A", "野球 案A（ファミスタ2画面）", "pj06_baseball_a.rom", "verify_baseball_a_bat.png", "○ 構造実証", "投打／守備2画面切替を実証。8×8スプライト連結の表現限界を確認"),
            ("#10-1B", "野球 案B（捕手背後3D）", "pj06_baseball_b.rom", "verify_baseball_b_bat.png", "○ 視点実証", "捕手背後3D奥行き視点。球筋は良好だが人体シルエット密度に課題"),
            ("#10-1P", "野球 PRO（MSX1市販限界）", "pj06_baseball_pro.rom", "verify_baseball_pro_pitch.png", "◎ 限界到達", "16×16($E2) 3層黒輪郭投手＆打者＋楕円マウンド＋2画面。MSX1上限実証"),
            ("#10-1M1", "ホームランダービー 3D", "pj06_hr_derby.rom", "verify_hr_derby_pitch.png", "◎ 特化適性高", "ナイター3D球場・32×48 BG巨砲打者・5段階ズーム白球・4色花火"),
            ("#10-1M2", "ストラックアウト9", "pj06_struckout.rom", "verify_struckout_aim.png", "◎ 特化最高", "3×3鉄枠標的・プロタイミングゲージ・境界2枚抜きVRAM物理破壊"),
            ("#10-4", "プロサッカー 5v5", "pj06_soccer.rom", "verify_soccer_kickoff.png", "○ 場◎/人△", "512×160横スクロール（92ユニークタイル）・Row 23ライブ戦術レーダー"),
            ("#10-5", "フットサル 3v3", "pj06_futsal.rom", "verify_futsal_kickoff.png", "○ 場◎/人△", "1画面ロイヤルブルー屋内コート・弾性壁バンク火花・ワンツーパス"),
            ("#10-6", "プロバスケットボール 4v4", "pj06_basketball.rom", "verify_basketball_tipoff.png", "○ 場◎/人△", "384×160 NBA木目コート（140ユニークタイル）・24秒・3PT＆自動ダンク"),
        ],
    },
    {
        "code": "D6",
        "title": "領域 6：WAVE 1〜3（戦術SLG・ローグV3・アイソメ3D・コックピット3D・レミングス・ステルス・ADV）",
        "subtitle": "5カテゴリ・14 ROM・完了",
        "summary": "ボンバーマン／バルダーダッシュの16×16＆8×8比較、ピンボール、戦術歴史SLG（16×16＆22×18 8×8）、真4×8半角ローグライクV3、2:1アイソメ3D、90°広角コックピット3D、BG 1px直接合成20体レミングス、ステルス潜入（16×16＆8×8）、4場面バイヤーディザ一枚絵シャーロック・ホームズADVまで14本を完走。",
        "report": "PJ06_Master_PoC_Report.md",
        "items": [
            ("W1-1A", "BOMBERMAN 16X16（迷宮爆破）", "pj06_bomberman.rom", "verify_bomberman_blast.png", "◎ 合格", "15×11 16×16アリーナ・十字爆風チェーン・ソフトブロック破壊＆アイテム・巡回敵AI"),
            ("W1-1B", "BOMBERMAN 8X8（31×21大戦場）", "pj06_bomberman_8x8.rom", "verify_bomberman_8x8_blast.png", "◎ 合格", "31×21（651マス）8×8広域アリーナ版。16×16版との密度・視認性・多爆弾戦術を直接比較実証"),
            ("W1-2A", "BOULDER DASH 16X16（落石採掘）", "pj06_boulderdash.rom", "verify_boulderdash_play.png", "◎ 合格", "16×11 16×16洞窟・土掘り・岩＆ダイヤの重力落下＋丸み横転がり物理・脱出扉"),
            ("W1-2B", "BOULDER DASH 8X8（32×22大洞窟）", "pj06_boulderdash_8x8.rom", "verify_boulderdash_8x8_play.png", "◎ 合格", "32×22（704マス）8×8大洞窟版。大規模な連鎖落石と広域採掘ルート設計を1画面無縮小で実証"),
            ("W1-3", "ARCADE PINBALL（24行フリッパー物理）", "pj06_pinball.rom", "verify_pinball_flip.png", "○ 構造実証", "24行フルハイト盤面・左右フリッパー角度打球・バンパー弾き・スピナー・右サイドHUD"),
            ("W2-1A", "SHOGUN TACTICS 16X16（戦術歴史SLG）", "pj06_tactics_slg.rom", "verify_tactics_range.png", "◎◎ 本編採用可", "地形透過シアン移動範囲・歩/騎/弓3すくみ・非接触クリスプ6×7フォント（FONT_CRISP）確立"),
            ("W2-1B", "SHOGUN TACTICS 8X8（22×18広域戦場）", "pj06_tactics_slg_8x8.rom", "verify_tactics_8x8_range.png", "◎◎ 本編採用可", "22×18＝396マス・河川三橋・最大24部隊・16bit重み付きBFS移動範囲・max_spr/line=2"),
            ("W2-2", "CRYPT OF THE IRON CROWN（ローグライク V3）", "pj06_roguelike.rom", "verify_roguelike_combat_pop.png", "◎◎ 本編採用可", "真の4×8半角2文字/タイル(右18桁・下56桁×3行ログ)・22×18pxライブミニマップ・バウンド数値＆ピコーンSE"),
            ("W2-3", "KNIGHT OF THE CRYSTAL SPIRE（アイソメ3D）", "pj06_isometric.rom", "verify_isometric_room1.png", "◎◎ 技術突破", "3部屋7×7 2:1アイソメ(3バンク重複排除・色衝突0)・Z=0/12/24高低差・画家のアルゴリズムZソート・床固定影ジャンプ"),
            ("W3-1", "STAR VALKYRIE（コックピット3D STG）", "pj06_cockpit3d.rom", "verify_cockpit3d_fire.png", "◎◎ 技術突破", "1対1ビットマップ256×128深宇宙・90°広角24星ワープ・両翼収束シアン実線レーザー・4段階LOD編隊・6×5動的3Dレーダー"),
            ("W3-2", "TINY PIXEL TROOPERS（レミングスPoC）", "pj06_lemmings.rom", "verify_lemmings_dig_bash.png", "◎◎ 限界突破", "RAM 4KB破壊地形＋4KB合成バッファのBG 1px直接合成で4スプライト制限を完全突破！最大20体3色4×6ミニ兵・5ジョブ・3面"),
            ("EX-1A", "IRON PHANTOM 16X16（ステルス潜入）", "pj06_stealth.rom", "verify_stealth_sneak.png", "◎◎ 本編採用可", "メタルギア型2×2フリップ画面要塞・壁/木箱遮蔽レイキャスト視界コーン・赤[!]＆ALERT 99・ダンボール・CQC/C4・無線140.85"),
            ("EX-1B", "IRON PHANTOM 8X8（512マス1画面要塞）", "pj06_stealth_8x8.rom", "verify_stealth_8x8_sneak.png", "◎◎ 本編採用可", "全4区画32×16＝512マス1画面俯瞰・5兵士同時扇状リアルタイム視界コーン・点滅レーザー・2×2コアC4爆破"),
            ("EX-2", "SHERLOCK HOLMES ADV（真紅の暗号）", "pj06_adv_holmes.rom", "verify_adv_baker.png", "◎◎ 本編採用可", "4場面176×128バイヤーディザ一枚絵(RLE 13KB・色衝突0)・右コマンド＆5証拠ライブ窓・下段4×8半角60桁×5行推理テキスト・HWスプライト0"),
        ],
    },
    {
        "code": "D7",
        "title": "領域 7：WAVE 4（ニコリ論理パズル・都市経営シム・3D立体パズル・不動産すごろく）",
        "subtitle": "5 ROM・完了（84〜88本目相当：Picross＋Slitherlink両収録）",
        "summary": "論理・経営・立体パズル・ボードすごろくの四大思考ジャンルを MSX1 高密度4×8半角UI＆最適2色スキャンライン合成で刷新。ピクロス10×10に加えニコリ代表作『スリザーリンク』のリアルタイムZ80単一閉ループ検証器、500マス河川都市シム『NOVA CITY 25×20』、画家のアルゴリズムによる色破綻0の3D転がり直方体『CUBOID SPIRE』、24マス不動産すごろく『METRO TYCOON HD』を完走。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 4）",
        "items": [
            ("W4-1A", "LOGIC CROSS 10X10（ピクロス）", "pj06_nikoli_picross.rom", "verify_picross_play.png", "◎ 合格", "全高24行160×160px大型10×10盤面・5×5真鍮目地・現在行列アンバー強調＆完成行エメラルド点灯・6問収録"),
            ("W4-1B", "SLITHERLINK（ニコリ・スリザーリンク）", "pj06_nikoli_slitherlink.rom", "verify_slitherlink_play.png", "◎◎ 本編採用可", "5×5盤面16×16巨大数字(白/緑/赤)・リアルタイムZ80単一閉ループ判定(全頂点次数0/2＋連結グラフ探索)・5問検証済"),
            ("W4-2", "NOVA CITY 25×20（シムシティ系都市経営 HD）", "pj06_simcity.rom", "verify_simcity_metro.png", "◎◎ 本編採用可", "25×20＝500マス河川都市・7種都市ツール(住宅/商業/工業/道路橋/発電所/公園/整地)・電力需給＆RCI需要バー＆4×8 60桁コンソール"),
            ("W4-3", "CUBOID SPIRE（BLOXORZ 3D直方体パズル）", "pj06_bloxorz.rom", "verify_bloxorz_s2_bridge.png", "◎◎ 技術突破", "2:1アイソメ1×1×2厳密立体比・256Bスキャンライン画家の合成→8×1px最適2色量子化で線干渉0・脆いガラス＆橋スイッチ全5面BFS検証"),
            ("W4-4", "METRO TYCOON HD（モノポリー系不動産ボード）", "pj06_boardgame.rom", "verify_boardgame_play.png", "◎◎ 本編採用可", "24マス全都市名＆通行料ライブ表示・中央44桁権利書＆4段階家賃表＆16×16サイコロ・資産総額＆CPU対戦"),
        ],
    },
    {
        "code": "D8",
        "title": "領域 8：WAVE 5（乗り物＆弾道シミュレーション三部作：航空・船舶・戦車）",
        "subtitle": "3 ROM・完了（89〜91本目相当）",
        "summary": "Bank 0〜1（256×128px 1対1ビットマップ）＋Bank 2（4×8半角60桁計器コンソール）の共通シム骨格により、フライトシム・操船シム・360°弾道戦車シムの三部作をわずか4.6〜6.6KBの超軽量32KB ROMで実現。物理慣性・PAPI進入灯・潮汐ドリフト・横風＆重力放物弾道計算をすべて実Z80 60fpsで駆動。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 5）",
        "items": [
            ("W5-1", "SKYLINE 86（3Dフライトシム）", "pj06_flight_sim.rom", "verify_flight_approach.png", "◎◎ 技術突破", "ピッチ＆バンク連動3D人工水平儀＋360°山並み・3D遠近滑走路＆PAPI進入灯・失速警報・着陸脚＆着地判定・ILS計器盤"),
            ("W5-2", "HARBOR MASTER（大型船舶ブリッジ操船シム）", "pj06_ship_sim.rom", "verify_ship_channel.png", "◎◎ 本編採用可", "赤緑航路ブイ5対＆灯台岸壁・6段階エンジンテレグラフ・大型船の重量慣性＆横潮流ドリフト・3.5kt以下安全接岸判定・PSG低音霧笛"),
            ("W5-3", "IRON PANZER（360°弾道計算戦車シム）", "pj06_tank.rom", "verify_tank_arc.png", "◎◎ 本編採用可", "中央105mm砲身＆マズルフラッシュ・仰角0〜+20°＆重力落下＆横風+2m/sの真3D放物弾道・着弾水柱(SHORT/OVER/HIT)・48×48 360°レーダー"),
        ],
    },
    {
        "code": "D9",
        "title": "領域 9：WAVE 6（物理3D・流体・TPS・60FPS FPSレイキャスター・1v1対戦格闘）",
        "subtitle": "5 ROM・完了（92〜96本目相当）",
        "summary": "MSX1では不可能視されがちな現代系アクション・3Dジャンルに真正面から挑んだ極限ブレイクスルー群。特に『DOOM-86』はEXXレジスタ常駐16+1レイ＋32列中点補間＋1px精度スライスタイルにより実機Z80で真の60.0 FPS 3Dレイキャスターを達成し、『STRIKER VS』では横4枚制限内で16×32px 2体＋波動拳の60fps 1v1格闘を実証。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 6）",
        "items": [
            ("W6-1", "MARBLE RUSH 86（マーブルマッドネス系3D転がり）", "pj06_marble.rom", "verify_marble_c1.png", "◎ 合格", "RLE展開256×128アイソメ3コース・8方向慣性＆下り坂重力加速＆段差高度・2層光沢ビー玉＋接地影"),
            ("W6-2", "MERCURY LAB（水銀・流体傾斜パズル）", "pj06_mercury.rom", "verify_mercury_split.png", "◎◎ 技術突破", "盤面チルト粘性物理・クサビ分裂(100%→50%×2)＆再合体時のリアルタイム混色(赤+シアン=マゼンタ)・色別スイッチ＆レーザー門"),
            ("W6-3", "OPERATION CABAL（カバル型カバーTPS）", "pj06_tps_cabal.rom", "verify_cabal_combat.png", "◎◎ 本編採用可", "BG_DIRTY差分OTIR＆右ニブル事前シフト4×8フォントで通常CPU<8%の完全60fps・自由照準・3D放物手榴弾・無敵前転回避・土嚢破壊"),
            ("W6-4", "DOOM-86: SECTOR ZERO（60FPS 32列レイキャスターFPS）", "pj06_fps.rom", "verify_fps_corridor.png", "◎◎ 限界突破", "EXX常駐16+1レイ＋32列中点補間＋距離減衰10種スライスで実Z80完全60.0 FPS！Zバッファ敵兵・32×32多色パルスライフル・48×48オートマップ"),
            ("W6-5", "STRIKER VS（1v1対戦格闘）", "pj06_fighter.rom", "verify_fighter_wave.png", "◎ 限界到達", "夕焼け富士道場・16×32px多色格闘家2体(max_spr/line<=4)・弱パンチ/強回し蹴り/波動拳/超必殺ゴールド波・自動後ガード＆3本勝負AI"),
        ],
    },
    {
        "code": "D10",
        "title": "領域 10：WAVE 7（現代インディー四大ジャンル：ハクスラ・ヴァンサバ・2Dマイクラ・TD）",
        "subtitle": "4 ROM・完了（97〜100本目相当：Rev 2 60.0 FPS ゼロラグ徹底改修）",
        "summary": "ユーザー要望を受け「MSX1で本当に成立するか」を実機Z80サイクル基準で徹底検証＆Rev 2改修した現代インディー四大ジャンル。ハクスラは『ガントレット』式64×32スクロール迷宮＋ワープ＋8×8 BG32体群集へ刷新し、ヴァンサバはPure-Transfer VBlank DI（<10.5kT）＋O(1)空間占有マップで処理落ち停止を完全根絶。2Dサンドボックスとタワーディフェンスも全本60.0 FPS 超過0を達成。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 7）",
        "items": [
            ("W7-1", "GAUNTLET DIABLO 8×8（スクロール迷宮＆ワープハクスラ Rev 2）", "pj06_hackslash.rom", "verify_hackslash_maze.png", "◎◎ 本編採用可", "64×32スクロール3階層迷宮・2系統ワープ装置・ジェネレータ破壊・8×8 BG最大32体わちゃわちゃ群集(0チラつき)・O(1)占有マップ＆装備ドロップ"),
            ("W7-2", "HORDE SURVIVOR 86（ヴァンサバ系BG大群 60FPS Rev 2）", "pj06_vampsurv.rom", "verify_vampsurv_horde.png", "◎◎ 限界突破", "Pure-Transfer VBlank DI(<10.5kT)＋O(1) 32×16空間占有マップで28体同時群集でも処理落ち停止完全ゼロ！自動攻撃・ジェム回収・レベルアップ強化"),
            ("W7-3", "CRAFTWORLD 2D（2Dマイクラ／テラリア系サンドボックス）", "pj06_minecraft2d.rom", "verify_mc2d_day.png", "◎◎ 本編採用可", "64×16 RAM破壊＆建築可能世界(1KB)・採掘(木/石/鉱石/ダイヤ)＆ブロック設置・クラフト(松明/レンガ壁/鉄剣)・昼→夕→夜ゾンビ襲来サイクル"),
            ("W7-4", "BASTION TD-86（蛇行ルート・タワーディフェンス）", "pj06_towerdef.rom", "verify_td_battle.png", "◎◎ 本編採用可", "32×16 S字74歩ウェイポイント・8×8 BG最大20体同時行軍(スプライト欠け0)・3種タワー12基配置(矢/範囲大砲/減速氷結)・ウェーブ防衛"),
        ],
    },
    {
        "code": "D11",
        "title": "領域 11：WAVE 8（クラシック物理＆アーケード拡張 Rev 2：ゴルフ・ビリヤード・QIX・RCレース）",
        "subtitle": "4 ROM・完了（ROM #100〜#103・ユーザー実機フィードバック全反映 Rev 2）",
        "summary": "100本目記念の『MASTERS GOLF 86』を含む4本をユーザー実機プレイ講評に基づきRev 2へ徹底磨き込み。ビリヤードは盤外ボール色＆番号トレイ・低摩擦クロス・押し玉/引き玉/カーブ英語スピンを実装、QIXは追尾ムチ型2節QIX＋導火線燃焼を実装、トップビューレースはガクガク完全ゼロの1画面45°バンクRCサーキット＋3Dジャンプ台『RC CIRCUIT 86』へ昇華。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 8 Rev 2）",
        "items": [
            ("W8-1", "MASTERS GOLF 86（トップダウン＆端反射ゴルフ・記念#100）", "pj06_golf.rom", "verify_golf_arc.png", "◎ 合格", "3ホール(PAR3/4/5)・32方向＆4クラブ・パワーゲージ＆風・3D放物滞空(球と影分離)＋画面端バンク反射ギミック・DI<4kT 0/600超過"),
            ("W8-2", "9-BALL CLUB 86 PRO SPIN（ビリヤード Rev 2）", "pj06_billiards.rom", "verify_billiards_aim.png", "◎◎ 合格(刷新)", "Row 19盤外色＆番号ボールトレイ・低摩擦プロクロス滑走(99.2%/f)・押し玉/引き玉(PSH/DRW)＆左右カーブ(L2..R2)スピン物理完全対応"),
            ("W8-3", "QIX TERRITORY 86（陣取りQIX 追尾＆導火線 Rev 2）", "pj06_qix.rom", "verify_qix_draw.png", "◎◎ 本編採用可", "420マス1フレームインプレース洪水塗潰し(高速2倍点)・2節追尾ムチQIXがライン展開中の自機を能動襲撃・停止時燃焼導火線(Fuse)実装"),
            ("W8-4", "RC CIRCUIT 86（1画面ラジコンレース Rev 2）", "pj06_toprace.rom", "verify_toprace_drift.png", "◎◎ 合格(刷新)", "スクロールガクガク完全ゼロの1画面32×16 RCサーキット3コース・45°斜め縁石タイル・3Dジャンプ台＆車体影・ドリフト挙動・3周タイムアタック"),
        ],
    },
    {
        "code": "D12",
        "title": "領域 12：WAVE 9（リズム音ゲー・2.5Dベルトスクロール・スローライフ牧場・RTS）",
        "subtitle": "4 ROM・完了（ROM #104〜#107・全本 Z80実測 60.0 FPS 超過0）",
        "summary": "従来MSX1の難関・未開拓だった4大ジャンルをPure-Transfer VBlank DI（最大DI 11,820T < 15.4kT）と8×8 BG軍勢／軽量差分更新で一気に制覇。3和音PSGシーケンサー同期の4レーン音ゲー、奥行き＋3Dジャンプ蹴り2.5Dベルトスクロール、種蒔き〜水やり〜出荷の日次ループ牧場シム、ハーベスター自動採掘＋16部隊自律交戦のリアルタイムストラテジー（RTS）を全本60.0 FPS超過0で実証。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 9）",
        "items": [
            ("W9-1", "BEAT MASTER 86（4レーンPSGリズム音ゲー）", "pj06_rhythm.rom", "verify_rhythm_play.png", "◎◎ 本編採用可", "AY-3-8910 3和音シーケンサー完全同期3曲(120/140/165BPM)・1px落下HWノーツ4レーン・PERFECT/GOOD判定＆コンボ・0/360超過(max_spr=1)"),
            ("W9-2", "STREET BRAWLER 86（2.5Dベルトスクロール格闘）", "pj06_beatemup.rom", "verify_beatemup_jump.png", "◎ 合格", "64×16ネオン路地裏・X+Y奥行き歩行＋Z軸3Dジャンプ蹴り・3連パンチコンボ・ドラム缶＆回復チキン・Wave 2進行・0/360超過(max_spr=4)"),
            ("W9-3", "HARVEST PIXEL 86（牧場物語系スローライフシム）", "pj06_farm.rom", "verify_farm_ripe.png", "◎◎ 本編採用可", "32×16牧場(自宅/種屋/出荷箱/池/22×8畑)・5ツール(クワ/カブ/トウモロコシ/イチゴ/ジョウロ)・日次成長＆天候(晴/雨)・0/185超過"),
            ("W9-4", "DUNE COMMAND 86（リアルタイムストラテジー RTS）", "pj06_rts.rom", "verify_rts_skirmish.png", "◎◎ 本編採用可", "32×16砂漠3レーン戦場・自動採掘ハーベスター(スパイス→+25CR)・[Z]集合攻撃指定・戦車/重メック生産・8×8 BG16部隊自律交戦・0/380超過"),
        ],
    },
    {
        "code": "D13",
        "title": "領域 13：WAVE 10（釣りアクション・モンスター育成RPG・大航海交易シム・オートバトラー）",
        "subtitle": "4 ROM・完了（ROM #108〜#111・全本 Z80実測 60.0 FPS 超過0）",
        "summary": "シリーズ累計111本（ディスク全112本）の節目となるWAVE 10。釣り特有のパワーキャスト→バイト→暴れテンション駆け引き、草むら探索↔コマンド捕獲のデュアルモード育成RPG、5港相場差交易↔外洋航海の大航海シム、そして配置・2-Star金合成→自律戦闘5ウェーブ（最終レッドドラゴン戦）の現代定番オートバトラーまで全4本を5.2〜5.3KBの極小サイズ＆完全60.0 FPS超過0で完結。",
        "report": "PJ06_Master_PoC_Report.md（WAVE 10）",
        "items": [
            ("W10-1", "LAKE ANGLER 86（キャスト＆テンション釣り）", "pj06_fishing.rom", "verify_fishing_reel.png", "◎◎ 本編採用可", "パワーチャージ投擲→魚影接近＆バイト→暴れ(Thrash)連動テンション駆け引き＆ランディング・avg 6,931T / MAX 27,274T / 0/360超過"),
            ("W10-2", "MONSTER TAMER 86（モンスター育成＆捕獲RPG）", "pj06_tamer.rom", "verify_tamer_ow.png", "◎◎ 本編採用可", "草むらトップビュー探索↔コマンド捕獲バトルのVRAM高速切替・弱体化→カプセル捕獲・スキル＆回復・avg 2,400T / MAX 26,446T / 0/260超過"),
            ("W10-3", "AGE OF SAIL 86（大航海・5港海洋交易シム）", "pj06_trading.rom", "verify_trading_port.png", "◎◎ 本編採用可", "リスボン〜ヴェネツィア5港の相場差交易(Buy/Sell)↔外洋マップ航行＆海賊回避のデュアル画面・avg 4,301T / MAX 28,162T / 0/200超過"),
            ("W10-4", "TACTICS CHESS 86（2-Star合成オートバトラー）", "pj06_autobattle.rom", "verify_autobattle_prep.png", "◎◎ 本編採用可", "8×4アリーナ左半面ドラフト＆同クラス重ね2-Star金強化(HP/ATK 2倍)→自律戦闘5ウェーブ(最終赤竜ボス)・avg 9,354T / MAX 42,090T / 0/260超過"),
        ],
    },
]

# Highlight detail plates per domain (All verified SCREEN 2 VRAM PNGs!)
RPG3D_DETAIL_PLATES = [
    ("verify_d3d_stone_battle.png", "LABYRINTH 3D（石壁）：一人称バトル＆オートマップ", "統一7段石灰岩石壁＋敵グラフィック＋右16×12(4×4px)オートマップ＋下段戦闘メッセージ"),
    ("verify_d3d_boss.png", "LABYRINTH 3D：最奥ボス（Dark Knight）対決", "鉄鍵消費扉の先で待ち受けるボス戦。モノトーン基調＋3色アクセントで高い可読性を維持"),
    ("verify_rpg_town.png", "NOVA CHRONICLE：2Dソリス城下町", "王の間・宿屋・段階武器屋・長老・南門を3ウィンドウ殻内に統合。会話＆売買ログがリアルタイム出力"),
    ("verify_rpg_field_battle.png", "NOVA CHRONICLE：2Dフィールド月夜戦闘", "広域フィールド（森・山・川・橋・宝箱・祠）でのエンカウント戦闘。レベルアップ＆戦利品取得"),
    ("verify_rpg_crypt3d.png", "NOVA CHRONICLE：3D日蝕地下迷宮（B1F/B2F）", "フィールドの祠からシームレス遷移する1人称3D迷宮。統一7段石壁＋[V]ワイヤー切替＋鉄鍵扉"),
    ("verify_rpg_ending.png", "NOVA CHRONICLE：太陽の封印奪還＆王の間大団円", "B2F闇騎士撃破→光ワープ帰還→王への報告エンディングまで実Z80 10/10全編クリア検証済み"),
]

ARCADE_EXTRA_PLATE = (
    "verify_pacman_power.png",
    "CLASSIC PAC-MAN（細壁・広通路 V2）：パワーエサ発動＆イジケゴースト追跡",
    "ドルアーガ式16パターン自動接続の2pxネオンブルー細壁＋14px広通路。パワーエサ取得で右HUDにPOWER!表示、ゴーストが青反転し連続捕食が可能。",
)

PUYO_DETAIL_PLATES = [
    ("verify_puyo_title.png", "PUYO PUYO 16X16：タイトル＆モード選択", "COLORS (3/4/5色)・SPEED (LV1/3/5)・OJAMA (OFF/ON)＋5色ショーケース＆RAMハイスコア"),
    ("verify_puyo_strip.png", "PUYO PUYO 16X16：5色単色＋白目下プニュ造形（4倍拡大）", "赤・緑・青・黄・紫 完全単色化＆目の下のくびれ解消・4px縦細連結"),
    ("verify_puyo_over.png", "PUYO PUYO 16X16：ばたんきゅー！＆スコア集計", "2連鎖＋おじゃま巻き込み＋全消し(+2100)後の2桁連鎖表示・即リトライ／タイトル復帰"),
    ("verify_sokoban_title.png", "SOKOBAN 16X16：68面ライブ選択タイトル", "42_soko精選68面(5段階難易度)のライブ盤面プレビュー・PAR表示・クリア数保持"),
    ("verify_sokoban_clear.png", "SOKOBAN 16X16：実Z80 PARクリア達成", "最適7プッシュ(PAR 007)達成時の全箱エメラルド点灯＋*PAR!*バッジ＆ファンファーレ"),
    ("verify_sokoban_large.png", "SOKOBAN 16X16：最大幅16×10 MASTER面", "256×176フル16×16px無縮小表示＋下2行256×16pxスリムHUD（カラークラッシュ0）"),
]

WAVE13_DETAIL_PLATES = [
    ("verify_tactics_combat.png", "SHOGUN TACTICS 16X16：戦闘＆非接触クリスプフォント", "文字接触ゼロのFONT_CRISPと3すくみ近接戦闘・攻撃後ステータス更新"),
    ("verify_tactics_8x8_combat.png", "SHOGUN TACTICS 8X8：22×18三橋広域戦場の交戦", "396マス・最大24部隊が展開する広域戦術SLG。戦国・現代戦・神話・宇宙戦へ直接応用可能"),
    ("verify_roguelike_heal_pop.png", "ROGUELIKE V3：回復＋数値ピコーン＆4×8半角高密度HUD", "2スロットバウンド数値スプライト（+HP回復／-DMG）、56桁×3行ログ、22×18pxライブミニマップ"),
    ("verify_isometric_room2.png", "ISOMETRIC 3D：Room 2 階段祭壇＆高低差Zジャンプ", "押箱スイッチ解錠→段差Z=12登壇→北東アーチ門を通過した2部屋目（3D高低差＆床影完全追従）"),
    ("verify_cockpit3d_dogfight.png", "STAR VALKYRIE 3D：4段階LOD編隊接近＆ロックオン", "遠・中・近4段階の敵機編隊・24星90°広角ワープ・照準ロックオン赤点滅・6×5 3Dレーダー"),
    ("verify_lemmings_stairs.png", "TINY PIXEL TROOPERS：Stage 2 Blocker足止め＆黄金階段", "ハッチから連続降下する3色4×6ミニ兵を赤Blockerで足止めし、Builderがアンバー斜め階段を実体化"),
    ("verify_stealth_alert.png", "IRON PHANTOM 16X16：視界侵入[!]アラート＆ALERT 99", "巡回兵の頭上に赤[!]発見スプライト＋PSG 2音警戒音＋警戒赤ユニフォーム化＋無線140.85緊急通信"),
    ("verify_stealth_vault.png", "IRON PHANTOM 16X16：コマンド金庫C4設置＆任務達成", "点滅赤外線レーザーを突破し、プロトタイプコアへC4を設置してミッションクリアを実Z80検証"),
    ("verify_stealth_8x8_alert.png", "IRON PHANTOM 8X8：512マス要塞5兵士同時赤警戒＆扇状視界", "全4区画を一望する1画面ステルスで5体の兵士が同時に扇状視界コーンを展開（max_spr/line=3）"),
    ("verify_adv_manor.png", "SHERLOCK HOLMES ADV：場面1 アシュクロフト邸書斎（証拠3/5）", "本棚・こじ開け金庫・11:15停止時計・真紅の暗号文＆泥跡をバイヤーディザ描画＋緑チェック証拠窓"),
    ("verify_adv_thames.png", "SHERLOCK HOLMES ADV：場面2 深夜のテムズ川埠頭（証拠5/5）", "霧の橋とガス灯の水面反射・蒸気艇・鍵＆印章指輪を発見し全5証拠コンプリート"),
    ("verify_adv_vault_solved.png", "SHERLOCK HOLMES ADV：場面3 真紅の地下金庫・事件解決", "石造アーチとランタン下で真犯人バーナビーを告発し、4×8半角300字の推理決着＆[SOLVED!]到達"),
]

WAVE46_DETAIL_PLATES = [
    ("verify_slitherlink_clear.png", "SLITHERLINK：単一閉ループ完全検証クリア", "全数字エメラルド点灯＋全頂点次数0/2＆連結グラフ走査をZ80実機上で即時完了"),
    ("verify_bloxorz_s3_glass.png", "CUBOID SPIRE：Stage 3 脆いオレンジガラス＆精密陰影", "直立すると割れるガラス床を横倒しで通過。スキャンライン最適2色量子化により色滲み完全ゼロ"),
    ("verify_boardgame_deed.png", "METRO TYCOON HD：中央44桁権利書＆家賃テーブル", "購入確認・4段階家賃表・所有都市色分けを1画面で完結表示"),
    ("verify_flight_touchdown.png", "SKYLINE 86：滑走路ファイナルアプローチ＆接地", "PAPI進入灯と3D遠近アスファルト滑走路へのスムーズ着地判定"),
    ("verify_ship_docked.png", "HARBOR MASTER：灯台岸壁バース安全接岸", "3.5kt以下に減速して接岸ゲートへ進入成功。横潮流補正と低音霧笛を完備"),
    ("verify_tank_hit.png", "IRON PANZER：放物弾道トレーサー直撃＆着弾表示", "仰角・重力・横風を反映した3D放物砲弾が目標戦車へ直撃（DIRECT HIT）"),
    ("verify_mercury_mix.png", "MERCURY LAB：分裂水銀の赤＋シアン混色（マゼンタ）", "2分裂した水銀を別々のペイント槽で染色後、再合体させてマゼンタ扉を解錠"),
    ("verify_fps_fire.png", "DOOM-86：60FPS 32列レイキャスター射撃＆Zバッファ敵", "32×32多色パルスライフルのリコイル発砲と距離減衰3D壁・48×48オートマップ同時稼働"),
    ("verify_fighter_kick.png", "STRIKER VS：16×32多色2体の回し蹴り＆ヒット火花", "走査線4スプライト制限を厳守しながらコンボ・ガード・波動拳・3本勝負を実現"),
]

WAVE78_DETAIL_PLATES = [
    ("verify_hackslash_warp.png", "GAUNTLET DIABLO 8×8：ワープ移動＆隠し金庫室", "64×32スクロール迷宮の対ワープパッドで瞬時にカメラ切替・8×8 BG32体大群と交戦"),
    ("verify_vampsurv_lvup.png", "HORDE SURVIVOR 86：28体BG大群＆レベルアップ選択", "Pure-Transfer VBlank DI＋O(1)空間マップにより処理落ち停止ゼロで60.0 FPSを死守"),
    ("verify_mc2d_mine.png", "CRAFTWORLD 2D：地下採掘＆クラフト拠点建築", "64×16破壊可能世界で鉱石・ダイヤを掘り出し、夜のゾンビに備えて松明とレンガ壁を建築"),
    ("verify_td_wave.png", "BASTION TD-86：範囲大砲＆氷結タワーのS字迎撃", "20体の8×8 BG敵行軍に対し矢・大砲・氷結の3種タワーが自律照準迎撃"),
    ("verify_billiards_break.png", "9-BALL CLUB 86 Rev 2：ブレイク＆盤外ボールトレイ", "低摩擦クロス上での滑走とRow 19の色＋番号トレイ消灯・押し/引き/カーブ英語スピン"),
    ("verify_qix_claim.png", "QIX TERRITORY 86 Rev 2：2倍ゴールド陣地確保＆追尾QIX", "1フレーム洪水塗潰しと、ライン展開中の自機を狙う2節ムチQIX＆燃焼導火線"),
    ("verify_toprace_c3.png", "RC CIRCUIT 86 Rev 2：Course 3 1画面スタントボウル", "スクロールのガクガクを完全排除した45°斜め縁石RCサーキット＆ジャンプ台影表現"),
]

WAVE910_DETAIL_PLATES = [
    ("verify_rhythm_s2.png", "BEAT MASTER 86：Song 2 CYBER FUNK 140BPM", "3和音PSGシーケンサーと4レーン1px落下ノーツがフレーム単位で完全同期（0/360超過）"),
    ("verify_beatemup_w2.png", "STREET BRAWLER 86：Wave 2 進行＆2.5D奥行き乱戦", "ネオン街スクロール・3連コンボ・ジャンプ蹴り・回復チキン（0/360超過）"),
    ("verify_farm_ship.png", "HARVEST PIXEL 86：成熟作物の収穫＆出荷箱納品", "日次成長・水やり・雨天ボーナス・資金獲得ループ（0/185超過）"),
    ("verify_rts_assault.png", "DUNE COMMAND 86：青軍メック＆戦車の敵HQ総攻撃", "ハーベスター自動採掘＋[Z]集合指定＋8×8 BG16部隊自律交戦（0/380超過）"),
    ("verify_fishing_catch.png", "LAKE ANGLER 86：48cmビッグバス釣り上げ達成", "暴れ連動テンション管理を制して大物をランディング（0/360超過）"),
    ("verify_tamer_battle.png", "MONSTER TAMER 86：野生VOLTPUPとのコマンド戦＆捕獲", "トップビュー探索から瞬時切替するバトル画面で弱体化→カプセル捕獲（0/260超過）"),
    ("verify_trading_sea.png", "AGE OF SAIL 86：外洋マップ航海＆5港相場差交易", "リスボン仕入れ→ヴェネツィア売却で交易利益を獲得するデュアル画面（0/200超過）"),
    ("verify_autobattle_fight.png", "TACTICS CHESS 86：2-Star金騎士＆自律戦闘ヒット演出", "同クラス合成2-Star強化後の自律索敵・遠近攻撃＆最終赤竜戦（0/260超過）"),
]

ALL_DETAIL_GROUPS = [
    RPG3D_DETAIL_PLATES,
    [ARCADE_EXTRA_PLATE],
    PUYO_DETAIL_PLATES,
    WAVE13_DETAIL_PLATES,
    WAVE46_DETAIL_PLATES,
    WAVE78_DETAIL_PLATES,
    WAVE910_DETAIL_PLATES,
]

# Verify 100% 1-to-1 match against all ROMs and PNGs on disk
flat_items = []
for d in DOMAINS:
    d["used_list"] = []
    for item in d["items"]:
        cid, name, rom, png, verdict, desc = item
        used = rom_used_bytes(rom)
        assert os.path.exists(os.path.join(BUILD_DIR, png)), f"Missing PNG: {png}"
        rec = {
            "domain": d["code"],
            "id": cid,
            "name": name,
            "rom": rom,
            "png": png,
            "verdict": verdict,
            "desc": desc,
            "used": used,
            "pct": used / 32768.0 * 100.0,
        }
        flat_items.append(rec)
        d["used_list"].append(used)

detail_count = 0
for grp in ALL_DETAIL_GROUPS:
    for pfn, _, _ in grp:
        assert os.path.exists(os.path.join(BUILD_DIR, pfn)), f"Missing detail PNG: {pfn}"
        detail_count += 1

disk_roms = sorted(
    f for f in os.listdir(BUILD_DIR) if f.startswith("pj06_") and f.endswith(".rom")
)
listed_roms = sorted(r["rom"] for r in flat_items)
assert disk_roms == listed_roms, f"Mismatch disk vs listed: {set(disk_roms) ^ set(listed_roms)}"

total_roms = len(flat_items)
total_pngs = total_roms + detail_count
min_used = min(r["used"] for r in flat_items)
max_used = max(r["used"] for r in flat_items)
avg_used = sum(r["used"] for r in flat_items) // total_roms
min_rom = min(flat_items, key=lambda x: x["used"])
max_rom = max(flat_items, key=lambda x: x["used"])

# ============================================================================
# Final MSX1 vs MSX2 Feasibility Matrix (All 112 Verified ROMs — Wave 1..10!)
# ============================================================================
FEASIBILITY_MATRIX = [
    (
        "F-01",
        "テーブル・ボード・論理パズル・落ち物・倉庫番",
        "◎◎ 最強適性",
        "全36 ROM（テーブル20＋落ち物/倉庫番12＋ニコリ/3D立体/不動産4）",
        "MSX1 SCREEN 2の絶対的勝ち筋。60桁/4×8半角高密度情報表示＋実戦AI＋カラークラッシュ0で、32KB 1本に商用SIMPLEシリーズ完成版をそのまま収録可能。",
    ),
    (
        "F-02",
        "RPG・3Dダンジョン・高密度ローグ・モンスター育成・単色＋差し色ADV",
        "◎◎ 極めて高い",
        "全10 ROM（ARPG2＋3D迷宮2＋ハイブリッドRPG＋ローグV3＋ステルス2＋ホームズADV＋モンスター育成）",
        "3ウィンドウ抑制配色・統一7段石壁・4×8半角300字テキスト・単色＋差し色（銅版画/ノワール調）一枚絵RLE・デュアルモードVRAM高速切替により、長編・育成・雰囲気重視ADVまでMSX1主力として成立。",
    ),
    (
        "F-03",
        "戦術SLG・都市経営・RTS・TD・大航海交易・牧場・オートバトラー",
        "◎◎ 極めて高い",
        "全9 ROM（戦術SLG 16/8＋シムシティ＋2Dマイクラ＋TD＋牧場＋RTS＋大航海＋オートバトラー）",
        "8×8 BGタイルによる多数ユニット描写（スプライト欠け0）とPure-Transfer VBlank DIの相性が抜群。現代定番のRTS／オートチェス／牧場／2Dサンドボックスも実機60.0 FPSで完全動作。",
    ),
    (
        "F-04",
        "大群アクション（ハクスラ・ヴァンサバ・レミングス）",
        "◎◎ 技術突破済",
        "全3 ROM（ガントレット8×8迷宮＋ヴァンサバBG大群Rev 2＋レミングス20体）",
        "水平4スプライト制限を「8×8 BGタイル群集＋O(1)空間占有マップ」および「BG 1px直接合成」で完全突破。20〜32体同時稼働でもチラつきゼロ・処理落ち停止ゼロを実証。",
    ),
    (
        "F-05",
        "古典アーケード・1pxスクロールACT/STG・物理パズル・アイソメ3D・RCレース・釣り・音ゲー（＋純黒BG弾幕STG）",
        "◎ 高い",
        "全36 ROM（ACT/STG/探索/古典AC22＋WAVE1 5＋アイソメ3D＋マーブル/水銀2＋WAVE8 4＋音ゲー＋釣り）",
        "横/縦1px 8位相スクロール・1フレーム洪水塗潰しQIX・低摩擦スピンビリヤード・1画面45°バンクRCレース・3和音PSG同期4レーン音ゲーに加え、純黒背景＋走査線「黒＋1色」白コアBG弾による本格弾幕STGもMSX1で成立。",
    ),
    (
        "F-06",
        "一人称3Dシム＆3Dシューティング（FPS・フライト・船舶・戦車・コックピット）",
        "◎ 設計次第で高水準",
        "全6 ROM（コックピット3D＋フライト＋船舶＋弾道戦車＋DOOM-86 FPS＋カバルTPS）",
        "256×128 1対1ビットマップや1pxスライスタイル＋EXXレジスタ常駐レイキャスターにより、MSX1でも実機60.0 FPSのDOOM系FPSや計器付き航空・船舶・戦車シムが成立（DOOMは特別チャレンジ枠へ昇格）。",
    ),
    (
        "F-07",
        "大型人体アクション（リアル球技スポーツ・1v1対戦格闘・2.5Dベルトスクロール）",
        "○〜△ 制約大（MSX2推奨）",
        "全11 ROM（スポーツ9＋STRIKER VS＋STREET BRAWLER 86）",
        "PoCとしては16×32多色格闘や2.5Dベルトスクロールも60.0 FPS（max_spr<=4）で動かせることを実証済。ただし多人数・大型人体アニメの表現幅と差別化はTMS9918Aの横4枚制限が直撃するため、本編量産は外部ドット絵自動化またはMSX2 SCREEN 5へ切り分けるのが合理的。",
    ),
    (
        "F-08",
        "8×8単一タイル幾何学限界（バベルの塔 等）",
        "△ 16×16必須",
        "1 ROM（バベルの塔 8×8）",
        "1ブロック内に壁と内側足場が同居する精密幾何学パズルは8×8解像度では構造分離不能。16×16スケール採用が必須条件。",
    ),
]

TIER_CLASSIFICATION = [
    (
        "Tier 1",
        "MSX1 絶対主力",
        "そのまま商用完成版へ",
        "テーブル20種、論理/落ち物/倉庫番、RPG/3D迷宮/ローグ/育成、単色＋差し色の一枚絵ADV（銅版画・ノワール調）、戦術SLG/都市経営/大航海/牧場/TD/オートバトラー/2Dマイクラ",
        "TMS9918Aの制約が弱点にならず、高密度4×8半角UIや単色＋差し色がそのまま魅力になる領域。32KB Flat ROM 1本で商用SIMPLE水準へ直結。",
    ),
    (
        "Tier 2",
        "MSX1 割り切り突破",
        "専用設計で強い個性",
        "純黒BG弾幕STG（走査線1色白コアBG弾）、BG大群（ガントレット8×8/ヴァンサバ/レミングス/RTS）、1px ACT/STG、古典AC、物理系（QIX/ビリヤード/ゴルフ/RCレース/釣り）、PSG同期音ゲー、制約下3D/計器シム",
        "純黒背景・BGタイル群集・1画面45°バンク・EXX常駐レイキャスト等のMSX1専用割り切りにより60.0 FPSかつ高い独自性で成立。",
    ),
    (
        "Tier 3",
        "MSX1 人型キャラ課題あり",
        "外部変換パイプラインが鍵",
        "中景・背面の人型アクション（コントラ/悪魔城/ハリアー/カバル/ステルス16×16拡張）、1v1対戦格闘、2.5Dベルトスクロール",
        "60FPSゲームループは実証済だが、動く人体の頭身・多色塗り分け・アニメ量産がボトルネック。外部PNG/Aseprite→黒輪郭＋多色レイヤー自動変換ツールの整備（またはBG合成化）が前提。",
    ),
    (
        "Tier 4",
        "MSX2 向き",
        "V9938 / SCREEN 5 / HMMM が合理的",
        "リアル球技スポーツ（野球/サッカー/フットサル/バスケ）、多人数乱戦ベルト/大型演出格闘、鮮やか多色イラストADV、テクスチャ/陰影重視3D・流体、無ちらつき8方向スクロール（バベルの塔は16×16ならMSX1可）",
        "SCREEN 5（16色直描き）・HMMM高速転送・横8枚多色スプライト・MegaROMを活かすことで表現力と開発効率が飛躍する領域。",
    ),
    (
        "Tier 5",
        "MSX 世代では実現不可",
        "3.58MHz Z80 物理限界",
        "真の3Dポリゴン＋テクスチャ＋自由視点3D、多色スクロール背景＋数百発任意軌道弾幕、大規模剛体/流体物理、数十〜数百体の個別A*・高度AI RTS/MOBA、フルボイス/ボーカル音ゲー/動画主体",
        "乗除算器・FPU・ポリゴンラスタライザ・大容量RAM・PCM音源を持たないZ80＋TMS9918A/V9938世代の物理的天井を超える領域。",
    ),
    (
        "★ CHALLENGE",
        "特別枠：技術ステータス＆限界突破チャレンジ",
        "デモシーン＆看板プロジェクト",
        "CH-1: MSX-DOOM（Can it run DOOM?）、CH-2: 純黒BG本格弾幕STG（VESPA型）、CH-3: 外部ドット絵→MSX1多層人型パイプライン＆再挑戦",
        "商業合理性とは別軸で「無改造MSX1（およびMSX2）でここまで動くのか！」という技術ステータス・発信力・コミュニティ的象徴を担う特別挑戦枠。",
    ),
]

CHALLENGE_SLOTS = [
    (
        "CH-1",
        "MSX-DOOM チャレンジ（\"Can it run DOOM?\"）",
        "最優先ステータス枠",
        "ルートA: MSX1 32KB Flat ROM（pj06_fps.rom 残り17KB活用） ／ ルートB: MSX2 SCREEN 5 MegaROM",
        "既存60.0 FPS 32列レイキャスターを母体に、①東西/南北面シェーディング＆フリッカー照明、②開閉エアロック扉・鍵カード・爆発ドラム缶、③反撃＆3Dファイアボール敵AI＋ストレイフ＋武器3種（ピストル/ショットガン/チェインガン）、④表情変化マリーン顔付きBank 2ステータスバー、⑤3和音PSGメタルリフBGMを統合し、一目でDOOMと分かる究極の看板作へ挑む。",
    ),
    (
        "CH-2",
        "純黒BG本格弾幕STG チャレンジ（VESPA型アーキテクチャ）",
        "MSX1 4スプライト突破枠",
        "MSX1 SCREEN 2 32KB Flat ROM（縦長プレイフィールド＋右サイドHUD）",
        "プレイフィールドを純黒に振り切り、上下色縁＋中央白コア（1走査線＝黒＋1色）の弾をBG側で高速描画することで水平4スプライト制限を完全突破。大型BGボス・多段階フェーズ・自機極小コア判定・グレイズ（GRZ）ゲージを備えたMSX1本格弾幕STGを実証。",
    ),
    (
        "CH-3",
        "外部ドット絵→MSX1多層人型自動変換パイプライン ＆ 再挑戦",
        "Tier 3 表現突破枠",
        "Zero-Dep Python 量子化ツール ＋ MSX1 16×16/16×32 多層スプライト / BG合成",
        "Tier 3（人型アクション・1v1格闘・ベルトスクロール・スポーツ）の最大課題である「手動ドット絵の人体表現限界」を、PNG/Aseprite素材からの黒輪郭＋2〜3色レイヤー自動分離＆フレーム最適化パイプラインで突破する。",
    ),
]

GAP_TECH = [
    (
        "T-1",
        "Pure-Transfer VBlank DI（純粋転送VBlank）＋実Z80 60.0 FPS Tステート検証基盤",
        "実証完了（済）",
        "WAVE 7〜10で確立。DI区間をSAT/PNT/HUDのOTIR転送のみ（最大11,820T < VBlank 15,400T）へ限定し、描画合成・物理・AIをすべてEI区間へ追い出すことで、全最新作で実機3.58MHz Z80 超過0/Nフレームを達成。",
    ),
    (
        "T-2",
        "8×8 BG大群＋O(1)空間占有マップによる水平4スプライト制限突破",
        "実証完了（済）",
        "レミングス（BG 1px直接合成20体）に加え、ガントレット8×8（32体）、ヴァンサバ（28体）、TD（20体）、RTS（16部隊）でO(1)空間占有マップ＋8×8 BG描画を確立。大群でもチラつき・処理落ちゼロ。",
    ),
    (
        "T-3",
        "EXXレジスタ常駐32列レイキャスター＆スキャンライン最適2色量子化",
        "実証完了（済）",
        "DOOM-86のEXX常駐16+1レイ＋32列中点補間（60.0 FPS FPS）と、CUBOID SPIREの256Bスキャンライン画家の合成→8×1px最適2色量子化（色衝突0の立体パズル）を確立。",
    ),
    (
        "T-4",
        "右ニブル事前シフト4×8半角フォント（DATA_FONT4_R）高速HUD配信",
        "実証完了（済）",
        "WAVE 4〜10共通インフラ。2文字パック時のシフト演算をROM側テーブルへ事前焼き込みし、HUD更新をdirtyビット単位で128B OTIR配信することで通常フレームCPU負荷を10%前後まで圧縮。",
    ),
    (
        "T-5",
        "PSG 3ch BGM＋SE割込共存ドライバの横展開標準化",
        "次の共通基盤",
        "BEAT MASTER 86で3和音PSGシーケンサー同期、ぷよぷよ／倉庫番で2ch BGM＋SEを実現済み。商業SIMPLEシリーズ量産に向けて、全タイトル共通で使える1〜2KB MMLサウンドドライバの部品化が残る。",
    ),
    (
        "T-6",
        "外部ドット絵スプライトシート → MSX1 16×16多層自動変換パイプライン",
        "表現拡張（任意）",
        "スポーツ・格闘・ベルトスクロール等の人体アニメをさらに引き上げる場合、外部PNG/Aseprite素材から黒輪郭＋2〜3色レイヤーへ自動量子化するコンバータ整備が有効（またはMSX2 SCREEN 5へ移行）。",
    ),
]

TECH_ASSETS = [
    ("1. Pure-Transfer VBlank DI 60.0 FPS 標準アーキテクチャ", "DI区間をRAM_SAT＋512B PNTまたは128B HUDの純粋OTIR転送（<=11,820T < 15,400T VBlank）に限定し、全計算・合成をEI区間へ分離。実機3.58MHz Z80（59,659 T/frame）での処理落ち・画面破綻を構造的にゼロ化。"),
    ("2. 3系統の可読フォント資産＋事前シフト4×8高速配信", "①60桁プロポーショナル（font_slim） ②非接触6×7（FONT_CRISP） ③右ニブル事前シフト4×8半角（DATA_FONT4_R：60桁コンソール＆低CPU負荷配信）を完備。"),
    ("3. O(1)空間占有マップ＋8×8 BG大群＆BG 1px直接合成", "水平4スプライト制限を完全突破。8×8 BGタイル大群（ハクスラ32体／ヴァンサバ28体／TD20体／RTS16部隊）と4KBデュアルバッファ1px直接合成（レミングス20体）を自在に使い分け。"),
    ("4. 60.0 FPS 32列レイキャスター＆一人称3Dシム骨格", "EXX常駐16+1レイ＋中点補間による60FPS FPS（DOOM-86）、バイト整列統一7段石壁3D迷宮（LABYRINTH 3D／NOVA CHRONICLE）、256×128ビットマップ3D計器シム（航空・船舶・弾道戦車・コックピット）を確立。"),
    ("5. アイソメ3D＆スキャンライン最適2色量子化合成", "3バンク重複排除アイソメ（ISOMETRIC 3D／MARBLE RUSH）と、256Bスキャンライン画家の合成→8×1px最適2色量子化（CUBOID SPIRE）で立体交差の色衝突をゼロ化。"),
    ("6. 真の1px（8位相）／2px（4位相）60fpsスクロール＆1画面45°バンク設計", "RAM_PAIR_MAP＋Phase LUTによる横・縦1px 60fpsスクロールに加え、RC CIRCUIT 86で実証した「45°斜め縁石タイル＋1画面設計によるガクガク完全ゼロ化」の設計判断基準を確立。"),
    ("7. 高精度2D/2.5D物理エンジン群", "X/Y分離スイープAABB（ブレイクアウトV2）、低摩擦＋押し/引き/カーブ英語スピン（ビリヤードRev 2）、3D放物滞空＆横風（ゴルフ／戦車）、粘性流体分裂＆混色（水銀）、1フレーム洪水塗潰し（QIX Rev 2）。"),
    ("8. デュアルモード高速VRAM切替＆16×16/8×8デュアルスケール展開", "探索↔バトル（モンスター育成）、港マーケット↔外洋航海（大航海）、2D町↔フィールド↔3D迷宮（NOVA CHRONICLE）の瞬時切替、およびボンバーマン・バルダー・戦術SLG・ステルスの16×16／8×8両展開を標準化。"),
    ("9. 最適2色バイヤーディザ一枚絵＆Z80高速RLE伸長", "8×1px単位最適2色量子化＋4×4バイヤーディザ（色衝突0）＋バイトRLE圧縮により、4場面の176×128px一枚絵と300字推理テキストを32KB 1本へ収録（SHERLOCK HOLMES ADV）。"),
    ("10. 3和音PSGシーケンサー同期＆実Z80サイクル自動検証基盤", "AY-3-8910 3和音同期シーケンサー（BEAT MASTER 86）と、ゼロ依存Pure Python Z80アセンブラ＋Tステート／DI窓／走査線4枚制限／カラークラッシュ自動検証＆実VRAM PNG出力パイプラインを完備。"),
]


# ============================================================================
# 1. Generate Markdown Master Report (PJ06_Master_PoC_Report.md)
# ============================================================================
md = [
    f"# PJ06 総合技術報告書：MSX1 SCREEN 2 全13領域（WAVE 1〜10）・全{total_roms} ROM 完全実証総括 ＆ ジャンル可否判定表",
    "",
    "- **更新日**: 2026-12-07（WAVE 4〜10 ＋29本追記完了・シリーズ累計111本／ディスク全112本 100%網羅）",
    "- **対象環境**: MSX1（TMS9918A SCREEN 2: 256×192 / PSG AY-3-8910 / 32KB Flat ROM / C-BIOS・実機互換 / 実3.58MHz Z80 60.0 FPS固定）",
    f"- **検証実績**: 全13領域・合計 **{total_roms} 本の32KB Flat ROM**（`build/pj06_*.rom` と1対1完全一致・全本実Z80実行＆実VRAM PNG目視検収済・カラークラッシュ0）",
    f"- **ROM容量実測（全{total_roms}本）**: 最小 **{min_used:,}B**（`{min_rom['rom']}`・{min_rom['pct']:.1f}%）／ 平均 **{avg_used:,}B**（{avg_used/32768*100:.1f}%）／ 最大 **{max_used:,}B**（`{max_rom['rom']}`・{max_rom['pct']:.1f}%）",
    "",
    f"## 1. エグゼクティブサマリー：全{total_roms}本のROMで完全確定した「MSX1 SCREEN 2 でできること／限界」",
    "",
    f"当初のベースライン6領域（83 ROM）からさらに **WAVE 4〜10（+29 ROM：ニコリ論理・都市経営・3D立体・不動産・航空/船舶/戦車シム・流体・TPS・60FPS FPS・1v1格闘・ハクスラ8×8・ヴァンサバ・2Dマイクラ・TD・ゴルフ・ビリヤード・QIX・RCレース・音ゲー・2.5Dベルトスクロール・牧場・RTS・釣り・モンスター育成・大航海交易・オートバトラー）** を実機3.58MHz Z80サイクル基準で作り切り、合計 **{total_roms}本の32KB Flat ROM**（メイン111本＋Wave 4ピクロス1本）をすべて実VRAM PNG目視検収した。",
    "",
    "結果として、従来「MSX1では無理／処理落ち必至」とされがちだった **60FPSレイキャスターFPS・28〜32体大群ヴァンサバ＆ガントレット・RTS・オートバトラー・2Dサンドボックス・3和音同期リズム音ゲー・2.5Dベルトスクロール・1v1対戦格闘** まで、適切なVRAM/CPUアーキテクチャ（**Pure-Transfer VBlank DI・8×8 BG大群＋O(1)占有マップ・事前シフト4×8フォント・EXX常駐レイキャスト**）を組めば **32KB Flat ROM・カラークラッシュ0・実Z80 60.0 FPS（超過0）** で確実に成立することが実証された。",
    "",
    "| 領域 | 内容・Wave | ROM数 | 平均容量 | ステータス | 総合評価・到達点 |",
    "| :--- | :--- | :---: | :---: | :---: | :--- |",
]

DOMAIN_SUIT = {
    "D1": "◎◎ 3ウィンドウ＋統一7段石壁3D＆2D/3D統合RPGまで32KB完成版到達",
    "D2": "◎ 1pxスクロール・BGボス・擬似3D＋古典AC 4本V2で細壁迷宮＆分離物理実証",
    "D3": "◎◎ 落ち物16×16＋ぷよぷよ完成版＆倉庫番68面×2で商用級（バベルのみ16×16必須）",
    "D4": "◎◎ MSX1最強の勝ち筋領域。全20ジャンル無敗・色破綻0",
    "D5": "○〜△ 競技場BGは市販級だが大型人体アニメ・差別化の3課題で保留",
    "D6": "◎◎ 戦術SLG・4×8ローグV3・アイソメ・コックピット3D・BG20体レミングス・ステルス・ADV",
    "D7": "◎◎ スリザーリンク閉ループ判定・500マス都市シム・最適2色3D直方体・24マス不動産HD",
    "D8": "◎◎ 256×128 1対1ビットマップ＋計器盤で航空・操船・360°弾道戦車を4.6〜6.6KBで実証",
    "D9": "◎◎ 限界突破：実Z80 60FPSレイキャスターFPS・水銀混色・カバルTPS・1v1対戦格闘",
    "D10": "◎◎ 現代インディー4大作：ガントレット8×8・ヴァンサバ0処理落ち・2Dマイクラ・TD",
    "D11": "◎◎ Rev 2磨き込み：記念#100ゴルフ・プロスピンビリヤード・追尾QIX・1画面45°RCレース",
    "D12": "◎◎ 4大難関制覇：3和音PSG音ゲー・2.5Dベルトスクロール・牧場シム・16部隊RTS（全超過0）",
    "D13": "◎◎ 累計111本完結：釣り・モンスター育成・5港大航海交易・2-Star合成オートバトラー（全超過0）",
}

for d in DOMAINS:
    d_avg = sum(d["used_list"]) // len(d["used_list"])
    status = "一時ペンディング" if d["code"] == "D5" else "完了"
    md.append(
        f"| **{d['title']}** | {d['subtitle']} | **{len(d['items'])}本** | {d_avg:,}B ({d_avg/32768*100:.1f}%) | **{status}** | {DOMAIN_SUIT[d['code']]} |"
    )

md.extend([
    f"| **PJ06 累計合計** | **全13領域（WAVE 1〜10完全網羅）** | **{total_roms}本** | **{avg_used:,}B ({avg_used/32768*100:.1f}%)** | **全{total_roms}本検収済** | **全タイトル 32KB Flat ROM・C-BIOS互換・60.0 FPS・カラークラッシュ0** |",
    "",
    "## 2. MSX1 SCREEN 2 ジャンル可否判定マトリクス（最終結論）",
    "",
    "| ID | ジャンル群 | MSX1適性判定 | 実証ROM数・代表作 | 技術的根拠・プラットフォーム境界線 |",
    "| :---: | :--- | :---: | :--- | :--- |",
])

for fid, fname, fjudge, fcnt, fdesc in FEASIBILITY_MATRIX:
    md.append(f"| **{fid}** | **{fname}** | **{fjudge}** | {fcnt} | {fdesc} |")

md.extend([
    "",
    "### 2.1 MSX1 / MSX2 ジャンル戦略 5段階分類 ＋ 特別枠「CHALLENGE」",
    "",
    "| 区分 | 位置づけ | 狙い・方針 | 代表ジャンル | 判断基準・設計前提 |",
    "| :---: | :--- | :--- | :--- | :--- |",
])

for tcode, tname, taim, tgenres, tnote in TIER_CLASSIFICATION:
    md.append(f"| **{tcode}** | **{tname}** | {taim} | {tgenres} | {tnote} |")

md.extend([
    "",
    "### 2.2 ★ 特別枠 CHALLENGE：技術ステータス＆限界突破チャレンジ計画",
    "",
    "| ID | チャレンジテーマ | 位置づけ | ターゲット構成 | 達成要件・ブレイクスルー内容 |",
    "| :---: | :--- | :---: | :--- | :--- |",
])

for cid, cname, cprio, ctgt, cdesc in CHALLENGE_SLOTS:
    md.append(f"| **{cid}** | **{cname}** | **{cprio}** | {ctgt} | {cdesc} |")

md.extend([
    "",
    "### 2.3 WAVE 7〜10 で確立した「実機 Z80 60.0 FPS（オーバーラン 0）」プロファイル実績（最新8本代表値）",
    "",
    "| ROM (#) | タイトル | ROM使用量 | 平均 / 最大 T | 最大 DI（窓 15.4kT） | 超過 | 最大Spr/行 |",
    "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
    "| `pj06_rhythm.rom` (#104) | **BEAT MASTER 86** | 5,139B (15.7%) | 19,403T / 50,503T | 11,820T | **0/360** | 1 |",
    "| `pj06_beatemup.rom` (#105) | **STREET BRAWLER 86** | 6,265B (19.1%) | 6,818T / 31,826T | 11,484T | **0/360** | 4 |",
    "| `pj06_farm.rom` (#106) | **HARVEST PIXEL 86** | 5,475B (16.7%) | 8,377T / 40,219T | 11,484T | **0/185** | 3 |",
    "| `pj06_rts.rom` (#107) | **DUNE COMMAND 86** | 5,877B (17.9%) | 14,431T / 34,346T | 11,400T | **0/380** | 3 |",
    "| `pj06_fishing.rom` (#108) | **LAKE ANGLER 86** | 5,322B (16.2%) | 6,931T / 27,274T | 11,479T | **0/360** | 1 |",
    "| `pj06_tamer.rom` (#109) | **MONSTER TAMER 86** | 5,213B (15.9%) | 2,400T / 26,446T | 11,311T | **0/260** | 1 |",
    "| `pj06_trading.rom` (#110) | **AGE OF SAIL 86** | 5,236B (16.0%) | 4,301T / 28,162T | 11,395T | **0/200** | 2 |",
    "| `pj06_autobattle.rom` (#111) | **TACTICS CHESS 86** | 5,260B (16.1%) | 9,354T / 42,090T | 11,311T | **0/260** | 1 |",
    "",
    "## 3. 技術基盤・ブレイクスルー監査（6項目）",
    "",
    "| ID | 技術・基盤項目 | ステータス | 概要・到達点 |",
    "| :---: | :--- | :---: | :--- |",
])

for tid, tname, tstat, tdesc in GAP_TECH:
    md.append(f"| **{tid}** | **{tname}** | **{tstat}** | {tdesc} |")

md.extend([
    "",
    f"## 4. PJ06 全{total_roms} ROM で確立した10大再利用技術資産",
    "",
])

for ttitle, tdesc in TECH_ASSETS:
    md.append(f"- **{ttitle}**: {tdesc}")

md.extend([
    "",
    f"## 5. 全{total_roms} ROM 完全カタログ（全13領域・実測容量・検証判定）",
    "",
])

for d in DOMAINS:
    md.append(f"### {d['title']}（{d['subtitle']}）")
    md.append(f"{d['summary']}")
    md.append("")
    md.append("| # | タイトル | ROMファイル | 使用量 / 32KB | 判定 | 主な実証内容・知見 |")
    md.append("| :---: | :--- | :--- | :---: | :---: | :--- |")
    for item in [x for x in flat_items if x["domain"] == d["code"]]:
        md.append(
            f"| **{item['id']}** | **{item['name']}** | `build/{item['rom']}` | "
            f"{item['used']:,}B ({item['pct']:.1f}%) | {item['verdict']} | {item['desc']} |"
        )
    md.append("")

md.extend([
    "## 6. 個別詳細レポート索引（`PJ06/`）",
    "",
    "- `PJ06_PoC_Report.md` / `.html` — アクションRPG（Ed.A / Ed.C・2 ROM）",
    "- `PJ06_SideScroll_PoC_Report.md` / `.html` — 横スクロールアクション（3 ROM）",
    "- `PJ06_SHMUP_PoC_Report.md` / `.html` — 縦・横シューティング（4 ROM）",
    "- `PJ06_Puzzle_Fixed_PoC_Report.md` / `.html` — #6 落ち物パズル＆#5 固定画面アクション（8 ROM）",
    "- `PJ06_Action_Castlevania_PoC_Report.md` / `.html` — #1 探索型＆横スクロールアクション（3 ROM）",
    "- `PJ06_Druaga_Kai_PoC_Report.md` / `.html` — #7 ドルアーガの塔＆カイの冒険（2 ROM）",
    "- `PJ06_Pseudo3D_PoC_Report.md` / `.html` — #8 擬似3D（2 ROM）",
    "- `PJ06_PuzzleAction_Part1_PoC_Report.md` / `.html` — #4 パズルアクション前半（2 ROM）",
    "- `PJ06_PuzzleAction_Part2_PoC_Report.md` / `.html` — #4 パズルアクション後半（2 ROM）",
    "- `PJ06_Tabletop_PoC_Report.md` / `.html` — #9 テーブル＆ボードゲーム全20タイトル（20 ROM）",
    "- `PJ06_Sports_PoC_Report.md` / `.html` — #10 スポーツゲーム中間総括・一時ペンディング（9 ROM）",
    f"- 本総合報告書（`PJ06_Master_PoC_Report.md` / `.html`）— **WAVE 1〜10 すべてを含む全13領域・全{total_roms} ROM 統合最終記録**",
    "",
])

md_path = os.path.join(BASE_DIR, "PJ06_Master_PoC_Report.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md))


# ============================================================================
# 2. Generate Self-Contained HTML Master Report (All 112 ROMs + Detail Plates)
# ============================================================================
def badge_class(v):
    if "◎" in v or "実証完了" in v or "完全実証" in v or "突破" in v:
        return "badge-ok"
    if "○" in v or "中" in v or "次" in v or "拡張" in v:
        return "badge-warn"
    return "badge-red"


domain_summary_rows = []
for d in DOMAINS:
    d_avg = sum(d["used_list"]) // len(d["used_list"])
    status_html = (
        '<span class="badge-warn">一時ペンディング</span>'
        if d["code"] == "D5"
        else '<span class="badge-ok">完了</span>'
    )
    domain_summary_rows.append(
        f"      <tr><td><strong>{html.escape(d['title'])}</strong><br><span class=\"muted\">{html.escape(d['subtitle'])}</span></td>"
        f"<td><strong>{len(d['items'])}本</strong></td>"
        f"<td>{d_avg:,}B ({d_avg/32768*100:.1f}%)</td>"
        f"<td>{status_html}</td>"
        f"<td>{html.escape(DOMAIN_SUIT[d['code']])}</td></tr>"
    )

feas_rows = []
for fid, fname, fjudge, fcnt, fdesc in FEASIBILITY_MATRIX:
    jcls = "badge-ok" if "◎" in fjudge else ("badge-warn" if "○" in fjudge else "badge-red")
    feas_rows.append(
        f"      <tr><td><strong>{html.escape(fid)}</strong></td>"
        f"<td><strong>{html.escape(fname)}</strong></td>"
        f"<td><span class=\"{jcls}\">{html.escape(fjudge)}</span></td>"
        f"<td>{html.escape(fcnt)}</td>"
        f"<td>{html.escape(fdesc)}</td></tr>"
    )

tier_rows = []
for tcode, tname, taim, tgenres, tnote in TIER_CLASSIFICATION:
    if "CHALLENGE" in tcode:
        tcls = "badge-gold"
    elif "Tier 1" in tcode or "Tier 2" in tcode:
        tcls = "badge-ok"
    elif "Tier 3" in tcode or "Tier 4" in tcode:
        tcls = "badge-warn"
    else:
        tcls = "badge-red"
    tier_rows.append(
        f"      <tr><td><span class=\"{tcls}\">{html.escape(tcode)}</span></td>"
        f"<td><strong>{html.escape(tname)}</strong><br><span class=\"muted\">{html.escape(taim)}</span></td>"
        f"<td>{html.escape(tgenres)}</td>"
        f"<td>{html.escape(tnote)}</td></tr>"
    )

challenge_cards = []
for cid, cname, cprio, ctgt, cdesc in CHALLENGE_SLOTS:
    challenge_cards.append(
        f'    <div class="asset-box challenge-box">'
        f'<div class="asset-title"><span class="badge-new">{html.escape(cid)}</span> {html.escape(cname)} <span class="muted">（{html.escape(cprio)}）</span></div>'
        f'<div class="card-rom" style="margin-bottom:6px;">{html.escape(ctgt)}</div>'
        f'<div class="asset-desc">{html.escape(cdesc)}</div></div>'
    )

gap_tech_rows = []
for tid, tname, tstat, tdesc in GAP_TECH:
    pcls = "badge-ok" if "実証完了" in tstat else "badge-warn"
    gap_tech_rows.append(
        f"      <tr><td><strong>{html.escape(tid)}</strong></td>"
        f"<td><strong>{html.escape(tname)}</strong></td>"
        f"<td><span class=\"{pcls}\">{html.escape(tstat)}</span></td>"
        f"<td>{html.escape(tdesc)}</td></tr>"
    )

tech_asset_cards = []
for ttitle, tdesc in TECH_ASSETS:
    tech_asset_cards.append(
        f'    <div class="asset-box"><div class="asset-title">{html.escape(ttitle)}</div>'
        f'<div class="asset-desc">{html.escape(tdesc)}</div></div>'
    )


def build_detail_cards(plates):
    out = []
    for pfn, ptitle, pdesc in plates:
        b64 = png_b64(pfn)
        out.append(
            f"""      <div class="card card-highlight">
        <img src="data:image/png;base64,{b64}" alt="{html.escape(ptitle)}">
        <div class="card-body">
          <div class="card-title">{html.escape(ptitle)}</div>
          <div class="card-desc">{html.escape(pdesc)}</div>
        </div>
      </div>"""
        )
    return "\n".join(out)


rpg3d_detail_html = build_detail_cards(RPG3D_DETAIL_PLATES)
puyo_detail_html = build_detail_cards(PUYO_DETAIL_PLATES)
wave13_detail_html = build_detail_cards(WAVE13_DETAIL_PLATES)
wave46_detail_html = build_detail_cards(WAVE46_DETAIL_PLATES)
wave78_detail_html = build_detail_cards(WAVE78_DETAIL_PLATES)
wave910_detail_html = build_detail_cards(WAVE910_DETAIL_PLATES)
pac_pwr_b64 = png_b64(ARCADE_EXTRA_PLATE[0])

NEW_CODES = {"D7", "D8", "D9", "D10", "D11", "D12", "D13"}
gallery_sections = []
for d in DOMAINS:
    cards = []
    is_new = d["code"] in NEW_CODES
    for item in [x for x in flat_items if x["domain"] == d["code"]]:
        b64 = png_b64(item["png"])
        bcls = badge_class(item["verdict"])
        c_cls = "card card-highlight" if is_new else "card"
        new_tag = ' <span class="badge-new">WAVE 4-10</span>' if is_new else ""
        cards.append(
            f"""      <div class="{c_cls}">
        <img src="data:image/png;base64,{b64}" alt="{html.escape(item['name'])}">
        <div class="card-body">
          <div class="card-title">{html.escape(item['id'])} {html.escape(item['name'])}{new_tag}</div>
          <div class="card-rom"><code>{html.escape(item['rom'])}</code> ・ {item['used']:,}B ({item['pct']:.1f}%) ・ <span class="{bcls}">{html.escape(item['verdict'])}</span></div>
          <div class="card-desc">{html.escape(item['desc'])}</div>
        </div>
      </div>"""
        )
    extra_block = ""
    if d["code"] == "D1":
        extra_block = f"""  <div class="sub-highlight-title">★ ハイライト：一人称3Dダンジョン＆古典ハイブリッドRPG『NOVA CHRONICLE』実VRAM検証プレート（全6シーン）</div>
  <div class="grid-3">
{rpg3d_detail_html}
  </div>"""
    elif d["code"] == "D2":
        extra_block = f"""  <div class="sub-highlight-title">★ ハイライト：古典アーケード V2 細壁迷宮＆パワーエサ発動実VRAM検証</div>
  <div class="feature-strip">
    <img src="data:image/png;base64,{pac_pwr_b64}" alt="{html.escape(ARCADE_EXTRA_PLATE[1])}">
    <div class="feature-body">
      <div class="card-title">{html.escape(ARCADE_EXTRA_PLATE[1])}</div>
      <div class="card-desc" style="margin-top:6px;">{html.escape(ARCADE_EXTRA_PLATE[2])}</div>
    </div>
  </div>"""
    elif d["code"] == "D3":
        extra_block = f"""  <div class="sub-highlight-title">★ 完成版検証プレート（PUYO PUYO 16X16 ＆ SOKOBAN 16X16 精選68面）</div>
  <div class="grid-3">
{puyo_detail_html}
  </div>"""
    elif d["code"] == "D6":
        extra_block = f"""  <div class="sub-highlight-title">★ ハイライト：WAVE 2〜3 戦術SLG・ローグV3・アイソメ・コックピット3D・レミングス・ステルス・ADV（全12シーン）</div>
  <div class="grid-3">
{wave13_detail_html}
  </div>"""
    elif d["code"] == "D9":
        extra_block = f"""  <div class="sub-highlight-title">★ ハイライト：WAVE 4〜6 思考パズル・3Dシム・60FPSレイキャスターFPS・1v1格闘 詳細検証プレート（全9シーン）</div>
  <div class="grid-3">
{wave46_detail_html}
  </div>"""
    elif d["code"] == "D11":
        extra_block = f"""  <div class="sub-highlight-title">★ ハイライト：WAVE 7〜8 現代インディー＆Rev 2改修 詳細検証プレート（全7シーン）</div>
  <div class="grid-3">
{wave78_detail_html}
  </div>"""
    elif d["code"] == "D13":
        extra_block = f"""  <div class="sub-highlight-title">★ 最新ハイライト：WAVE 9〜10 全8タイトル 決定的シーン検証プレート（全8シーン・全本60.0 FPS 超過0）</div>
  <div class="grid-3">
{wave910_detail_html}
  </div>"""

    gallery_sections.append(
        f"""  <h3 id="{d['code']}">{html.escape(d['title'])} <span class="jp-sub">（{html.escape(d['subtitle'])}）</span></h3>
  <p class="domain-note">{html.escape(d['summary'])}</p>
  <div class="grid-3">
{chr(10).join(cards)}
  </div>
{extra_block}"""
    )

html_doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>PJ06 総合技術報告書：MSX1 SCREEN 2 全13領域・全{total_roms} ROM 完全実証総括</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; background: #0d1117; color: #e6edf3; margin: 0; padding: 30px; line-height: 1.62; }}
  .wrap {{ max-width: 1240px; margin: 0 auto; }}
  h1 {{ font-size: 1.72rem; border-bottom: 2px solid #30363d; padding-bottom: 10px; color: #e3b341; }}
  h2 {{ font-size: 1.26rem; margin-top: 36px; border-left: 4px solid #e3b341; padding-left: 10px; color: #f0f6fc; }}
  h3 {{ font-size: 1.06rem; margin-top: 28px; color: #79c0ff; }}
  .meta {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 18px; margin: 16px 0 22px; font-size: 0.90rem; }}
  .meta span {{ display: inline-block; margin-right: 22px; margin-bottom: 4px; }}
  .nav-pills {{ display: flex; flex-wrap: wrap; gap: 7px; margin: 12px 0 22px; }}
  .nav-pills a {{ background: #161b22; border: 1px solid #30363d; color: #79c0ff; padding: 5px 11px; border-radius: 999px; font-size: 0.81rem; text-decoration: none; }}
  .nav-pills a:hover {{ border-color: #e3b341; color: #e3b341; }}
  .nav-pills a.pill-new {{ border-color: #e3b341; color: #e3b341; font-weight: 700; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 18px 0 26px; }}
  .kpi {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 14px 16px; text-align: center; }}
  .kpi-val {{ font-size: 1.50rem; font-weight: 800; color: #3fb950; }}
  .kpi-val.gold {{ color: #e3b341; }}
  .kpi-lbl {{ font-size: 0.80rem; color: #8b949e; margin-top: 4px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 12px 0 24px; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; overflow: hidden; break-inside: avoid; }}
  .card-highlight {{ border-color: #e3b341; }}
  .card img {{ width: 100%; display: block; image-rendering: pixelated; border-bottom: 1px solid #30363d; background: #000; }}
  .card-body {{ padding: 10px 12px; }}
  .card-title {{ font-weight: 700; font-size: 0.90rem; color: #f0f6fc; }}
  .jp-sub {{ font-weight: 400; font-size: 0.85rem; color: #8b949e; }}
  .card-rom {{ font-size: 0.77rem; color: #79c0ff; margin: 4px 0 5px; }}
  .card-desc {{ font-size: 0.80rem; color: #c9d1d9; }}
  .sub-highlight-title {{ font-size: 0.91rem; font-weight: 700; color: #e3b341; margin: 6px 0 8px; }}
  .feature-strip {{ display: grid; grid-template-columns: 360px 1fr; gap: 16px; align-items: center; background: #161b22; border: 1px solid #e3b341; border-radius: 8px; overflow: hidden; margin: 10px 0 24px; break-inside: avoid; }}
  .feature-strip img {{ width: 100%; display: block; image-rendering: pixelated; background: #000; border-right: 1px solid #30363d; }}
  .feature-body {{ padding: 14px 16px; }}
  .domain-note {{ font-size: 0.88rem; color: #c9d1d9; background: #161b22; border-left: 3px solid #79c0ff; padding: 9px 13px; border-radius: 5px; margin: 8px 0 14px; }}
  .muted {{ color: #8b949e; font-size: 0.81rem; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0 20px; font-size: 0.84rem; }}
  th, td {{ border: 1px solid #30363d; padding: 7px 9px; text-align: left; vertical-align: top; }}
  th {{ background: #161b22; color: #e3b341; }}
  code {{ background: #21262d; padding: 1px 5px; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.84em; }}
  .callout-gold {{ background: #161b22; border-left: 4px solid #e3b341; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.90rem; }}
  .callout-green {{ background: #161b22; border-left: 4px solid #3fb950; padding: 12px 16px; border-radius: 6px; margin: 14px 0; font-size: 0.90rem; }}
  .asset-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin: 14px 0; }}
  .asset-box {{ background: #161b22; border: 1px solid #30363d; border-radius: 7px; padding: 11px 14px; break-inside: avoid; }}
  .asset-title {{ font-weight: 700; color: #e3b341; font-size: 0.90rem; margin-bottom: 4px; }}
  .asset-desc {{ font-size: 0.83rem; color: #c9d1d9; }}
  .badge-ok {{ color: #3fb950; font-weight: 700; }}
  .badge-warn {{ color: #e3b341; font-weight: 700; }}
  .badge-gold {{ color: #f2cc60; font-weight: 800; }}
  .badge-red {{ color: #f85149; font-weight: 700; }}
  .badge-new {{ display: inline-block; background: #e3b341; color: #0d1117; font-size: 0.65rem; font-weight: 800; padding: 1px 5px; border-radius: 4px; margin-left: 5px; vertical-align: middle; }}
  .challenge-box {{ border: 1px solid #e3b341; background: linear-gradient(180deg, #1b1f27 0%, #161b22 100%); }}
  @media (max-width: 900px) {{
    .grid-3 {{ grid-template-columns: repeat(2, 1fr); }}
    .kpi-row {{ grid-template-columns: repeat(2, 1fr); }}
    .asset-grid {{ grid-template-columns: 1fr; }}
    .feature-strip {{ grid-template-columns: 1fr; }}
  }}
  @media print {{
    body {{ background: #fff; color: #111; padding: 12px; }}
    .card, .meta, .kpi, th, .callout-gold, .callout-green, .asset-box, .domain-note, .feature-strip {{ background: #f6f8fa; border-color: #d0d7de; color: #111; }}
    h1, h2, .card-title, .asset-title {{ color: #111; }}
    .card-desc, .muted, .asset-desc, .domain-note {{ color: #333; }}
    .nav-pills {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>PJ06 総合技術報告書：MSX1 SCREEN 2 全13領域（WAVE 1〜10）・全{total_roms} ROM 完全実証総括</h1>
  <div class="meta">
    <span><strong>更新日:</strong> 2026-12-07（WAVE 4〜10 ＋29本追記・全{total_roms} ROM 完全網羅）</span>
    <span><strong>ターゲット:</strong> MSX1 (TMS9918A SCREEN 2 / PSG AY-3-8910 / 32KB Flat ROM / C-BIOS・実機互換 / 実Z80 60.0 FPS固定)</span>
    <span><strong>総成果物:</strong> 全13領域・<strong>{total_roms} ROM</strong>（メイン111本＋Picross 1本・実VRAM PNG 全{total_pngs}枚 Base64埋込）</span>
  </div>

  <div class="nav-pills">
    <a href="#summary">1. 全13領域総括</a>
    <a href="#feasibility">2. 5段階分類＆可否表</a>
    <a href="#challenge" class="pill-new">★ CHALLENGE枠</a>
    <a href="#tech">3. 技術ブレイクスルー</a>
    <a href="#assets">4. 10大技術資産</a>
    <a href="#D1">D1: RPG(5)</a>
    <a href="#D2">D2: レトロAC(22)</a>
    <a href="#D3">D3: パズル(13)</a>
    <a href="#D4">D4: テーブル(20)</a>
    <a href="#D5">D5: スポーツ(9)</a>
    <a href="#D6">D6: WAVE1-3(14)</a>
    <a href="#D7" class="pill-new">D7: WAVE4(5)</a>
    <a href="#D8" class="pill-new">D8: WAVE5(3)</a>
    <a href="#D9" class="pill-new">D9: WAVE6(5)</a>
    <a href="#D10" class="pill-new">D10: WAVE7(4)</a>
    <a href="#D11" class="pill-new">D11: WAVE8(4)</a>
    <a href="#D12" class="pill-new">D12: WAVE9(4)</a>
    <a href="#D13" class="pill-new">D13: WAVE10(4) ★最新</a>
  </div>

  <div class="kpi-row">
    <div class="kpi"><div class="kpi-val">{total_roms} ROMs</div><div class="kpi-lbl">全13領域ビルド＆実VRAM検収（メイン111＋1）</div></div>
    <div class="kpi"><div class="kpi-val">{avg_used:,} B</div><div class="kpi-lbl">全{total_roms}本平均容量（32KB中 {avg_used/32768*100:.1f}%）</div></div>
    <div class="kpi"><div class="kpi-val">0 件 / 60.0 FPS</div><div class="kpi-lbl">カラークラッシュ0・最新Wave超過0</div></div>
    <div class="kpi"><div class="kpi-val gold">{total_pngs} 枚</div><div class="kpi-lbl">実TMS9918A VRAM PNG 完全埋込</div></div>
  </div>

  <h2 id="summary">1. 全13領域サマリー：WAVE 1〜10 完走の全体像</h2>
  <table>
    <thead>
      <tr><th>領域</th><th>ROM数</th><th>平均容量 / 32KB</th><th>ステータス</th><th>MSX1 SCREEN 2 総合評価・到達点</th></tr>
    </thead>
    <tbody>
{chr(10).join(domain_summary_rows)}
      <tr><td><strong>PJ06 累計合計</strong></td><td><strong>{total_roms}本</strong></td><td><strong>{avg_used:,}B ({avg_used/32768*100:.1f}%)</strong></td><td><span class="badge-ok">全{total_roms}本検収済</span></td><td>最小 {min_used:,}B（<code>{min_rom['rom']}</code>）〜 最大 {max_used:,}B（<code>{max_rom['rom']}</code>）。全本C-BIOS互換・色破綻0</td></tr>
    </tbody>
  </table>

  <div class="callout-gold">
    <strong>WAVE 4〜10（+29 ROM）の主要ハイライト：</strong><br>
    ・<strong>WAVE 4〜5（思考・3Dシム 8本）:</strong> ニコリ閉ループ判定『スリザーリンク』、500マス都市『NOVA CITY』、最適2色量子化『CUBOID SPIRE』、24マス『METRO TYCOON HD』、そして航空・操船・360°弾道戦車の3D計器シム三部作を完走。<br>
    ・<strong>WAVE 6〜7（現代極限＆インディー 9本）:</strong> 実Z80 60FPSレイキャスター『DOOM-86』、混色流体『MERCURY LAB』、1v1格闘『STRIKER VS』に加え、ユーザー講評を反映した『GAUNTLET DIABLO 8×8』『HORDE SURVIVOR 86（処理落ち完全ゼロ）』『CRAFTWORLD 2D』『BASTION TD-86』を確立。<br>
    ・<strong>WAVE 8〜10（Rev 2磨き込み＆難関8ジャンル 12本）:</strong> 記念100本目『MASTERS GOLF 86』、スピン対応ビリヤード、追尾QIX、1画面45°RCレースに続き、3和音PSG音ゲー・2.5Dベルトスクロール・牧場シム・16部隊RTS・釣り・モンスター育成・5港大航海交易・2-Star合成オートバトラーまで全本実機Z80 <strong>60.0 FPS 超過0</strong> で完結。
  </div>

  <h2 id="feasibility">2. MSX1 / MSX2 ジャンル戦略 5段階分類 ＋ 特別枠 CHALLENGE ＆ 可否判定表</h2>
  <h3>2.1 プラットフォーム戦略 5段階分類 ＋ 特別枠「CHALLENGE」</h3>
  <table>
    <thead>
      <tr><th style="width:110px">区分</th><th style="width:205px">位置づけ・狙い</th><th style="width:360px">代表ジャンル</th><th>判断基準・設計前提</th></tr>
    </thead>
    <tbody>
{chr(10).join(tier_rows)}
    </tbody>
  </table>

  <h3 id="challenge" style="color:#e3b341;">2.2 ★ 特別枠 CHALLENGE：技術ステータス＆限界突破チャレンジ計画</h3>
  <div class="asset-grid">
{chr(10).join(challenge_cards)}
  </div>

  <h3>2.3 全{total_roms} ROM 領域別・詳細可否判定マトリクス</h3>
  <table>
    <thead>
      <tr><th style="width:52px">ID</th><th style="width:230px">ジャンル群</th><th style="width:130px">MSX1適性判定</th><th style="width:230px">実証ROM数・代表作</th><th>技術的根拠・MSX2との境界線</th></tr>
    </thead>
    <tbody>
{chr(10).join(feas_rows)}
    </tbody>
  </table>

  <h2 id="tech">3. 技術ブレイクスルー監査 ＆ 最新Z80 60.0 FPS 実測プロファイル</h2>
  <table>
    <thead>
      <tr><th style="width:52px">ID</th><th style="width:295px">技術・基盤項目</th><th style="width:125px">ステータス</th><th>概要・到達点</th></tr>
    </thead>
    <tbody>
{chr(10).join(gap_tech_rows)}
    </tbody>
  </table>

  <div class="callout-green">
    <strong>WAVE 9〜10 全8本 実測 Z80 60.0 FPS（3.58MHz・予算 59,659 T/f・VBlank 15,400 T）：</strong><br>
    <code>BEAT MASTER 86</code> (avg 19,403T / MAX 50,503T / DI 11,820T / 0/360) ・
    <code>STREET BRAWLER 86</code> (avg 6,818T / MAX 31,826T / DI 11,484T / 0/360) ・
    <code>HARVEST PIXEL 86</code> (avg 8,377T / MAX 40,219T / DI 11,484T / 0/185) ・
    <code>DUNE COMMAND 86</code> (avg 14,431T / MAX 34,346T / DI 11,400T / 0/380) ・
    <code>LAKE ANGLER 86</code> (avg 6,931T / MAX 27,274T / DI 11,479T / 0/360) ・
    <code>MONSTER TAMER 86</code> (avg 2,400T / MAX 26,446T / DI 11,311T / 0/260) ・
    <code>AGE OF SAIL 86</code> (avg 4,301T / MAX 28,162T / DI 11,395T / 0/200) ・
    <code>TACTICS CHESS 86</code> (avg 9,354T / MAX 42,090T / DI 11,311T / 0/260)
  </div>

  <h2 id="assets">4. PJ06 全{total_roms} ROM で確立した10大再利用技術資産</h2>
  <div class="asset-grid">
{chr(10).join(tech_asset_cards)}
  </div>

  <h2>5. 全{total_roms} ROM 実VRAM完全図鑑（全13領域・{total_pngs}枚 Base64 埋込）</h2>
{chr(10).join(gallery_sections)}
</div>
</body>
</html>
"""

html_path = os.path.join(BASE_DIR, "PJ06_Master_PoC_Report.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_doc)

print(f"Generated Master MD  : {md_path} ({os.path.getsize(md_path):,}B)")
print(
    f"Generated Master HTML: {html_path} ({os.path.getsize(html_path):,}B, {total_roms} ROMs / {total_pngs} embedded SCREEN 2 PNGs)"
)
