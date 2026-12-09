; ============================================================================
; NOVA: DEEP CAVE (MSX1 Deckbuilder Roguelite PoC: B1F - B10F)
; Hardware, Constants, Card/Relic IDs, and RAM Memory Map
; ============================================================================

; MSX1 Standard BIOS (C-BIOS Compatible)
BIOS_ENASLT     EQU 0x0024
BIOS_WRTVDP     EQU 0x0047
BIOS_WRTVRM     EQU 0x004D
BIOS_FILVRM     EQU 0x0056
BIOS_LDIRVM     EQU 0x005C
BIOS_CHGMOD     EQU 0x005F
BIOS_DISSCR     EQU 0x0062
BIOS_ENASCR     EQU 0x0065
BIOS_CLRSPR     EQU 0x006F
BIOS_INIGRP     EQU 0x0072
BIOS_GICINI     EQU 0x0090
BIOS_WRTPSG     EQU 0x0093
BIOS_GTSTCK     EQU 0x00D5
BIOS_GTTRIG     EQU 0x00D8
BIOS_RSLREG     EQU 0x0138
BIOS_SNSMAT     EQU 0x0141

; VRAM Map (SCREEN 2, 16KB)
VRAM_PGT0       EQU 0x0000
VRAM_PGT1       EQU 0x0800
VRAM_PGT2       EQU 0x1000
VRAM_PNT        EQU 0x1800
VRAM_SAT        EQU 0x1B00
VRAM_CT0        EQU 0x2000
VRAM_CT1        EQU 0x2800
VRAM_CT2        EQU 0x3000
VRAM_SPT        EQU 0x3800

; Playfield dimensions (21 x 19 tiles = 399 bytes)
PF_W            EQU 21
PF_H            EQU 19
PF_SIZE         EQU 399

; Tile IDs (matching build/tiles_common.bin)
T_VOID          EQU 0x00
T_FLOOR         EQU 0x01
T_DOT1          EQU 0x02
T_DOT2          EQU 0x03
T_GRASS         EQU 0x04
T_PEBBLE        EQU 0x05
T_VDIV          EQU 0x06
T_HDIV          EQU 0x07
T_TJUNC         EQU 0x08
T_BOX_TL        EQU 0x09
T_BOX_TR        EQU 0x0A
T_BOX_BL        EQU 0x0B
T_BOX_BR        EQU 0x0C
T_BOX_TOP       EQU 0x0F

; HUD Icons & Frame Edges (0x10..0x1F)
T_ICO_HP        EQU 0x10
T_ICO_MP        EQU 0x11
T_ICO_LT        EQU 0x12
T_ICO_KEY       EQU 0x13
T_ICO_SHD       EQU 0x14
T_BOX_BOT       EQU 0x15
T_BOX_L         EQU 0x16
T_BOX_R         EQU 0x17
T_ICO_ATK       EQU 0x18
T_ICO_DEF       EQU 0x19
T_ICO_WPN       EQU 0x1A
T_ICO_RLC       EQU 0x1B
T_ICO_POT       EQU 0x1C
T_ICO_OIL       EQU 0x1D
T_PROMPT        EQU 0x1E
T_PROMPT_BOT    EQU 0x1F

; Auto-tiled Walls & Objects
T_WALL          EQU 0x80
T_PILLAR        EQU 0xC8
T_CHEST_C       EQU 0x96
T_CHEST_O       EQU 0x97
T_STAIRS        EQU 0x98
T_ALTAR         EQU 0x9F
T_SHARD         EQU 0xA4
T_ICO_SPL       EQU 0xA9
T_MBOX_TL       EQU 0xAA
T_MBOX_TR       EQU 0xAB
T_MBOX_BL       EQU 0xAC
T_MBOX_BR       EQU 0xAD
T_MBOX_BOTB     EQU 0xAE

T_MON_BASE      EQU 0xB0
T_BOSS_TL       EQU 0xC4

; Build Flags
DEBUG_MODE      EQU 1 ; 1=enable F1..F4 PoC playtest hotkeys

; Game States
ST_TITLE        EQU 0
ST_PLAY         EQU 1
ST_REWARD       EQU 2 ; Card Reward (3 choices + SKIP)
ST_ALTAR        EQU 3 ; Altar (PURGE 30 / UPGRADE 25)
ST_BOSS_CLEAR   EQU 4 ; B10F Boss Defeated (RETURN vs DESCEND)
ST_GAMEOVER     EQU 5
ST_VICTORY      EQU 6

; Card IDs (0..15)
CARD_STRIKE     EQU 0
CARD_GUARD      EQU 1
CARD_SPARK      EQU 2
CARD_TORCH_OIL  EQU 3
CARD_QUICK_DRAW EQU 4
CARD_MANA_TAP   EQU 5
CARD_CHAIN_SPK  EQU 6
CARD_OVERLOAD   EQU 7
CARD_IRON_WALL  EQU 8
CARD_FORTIFY    EQU 9
CARD_SHLD_BASH  EQU 10
CARD_SPIKE_GRD  EQU 11
CARD_FLARE      EQU 12
CARD_DARK_PACT  EQU 13
CARD_DRAIN      EQU 14
CARD_FOCUS      EQU 15
CARD_EMPTY      EQU 0xFF

; Relic Bitmasks (P_RELICS)
RLC_BLUE_CRYS   EQU 0x01 ; Every 3 cards/turn -> MP+1
RLC_BRK_SHLD    EQU 0x02 ; Keep DEF/2 next turn
RLC_OIL_FLASK   EQU 0x04 ; Stairs -> TORCH+10
RLC_BLOOD_RING  EQU 0x08 ; Kill -> HP+2

; Enemy Types (0..4)
ET_SLIME        EQU 0
ET_GOBLIN       EQU 1
ET_KNIGHT       EQU 2
ET_ELITE        EQU 3
ET_BOSS         EQU 4

; Enemy Intents (next_act)
ACT_ATK         EQU 0
ACT_DEF         EQU 1
ACT_CHARGE      EQU 2
ACT_HEAVY       EQU 3

; Altar Prices
PRICE_PURGE     EQU 30
PRICE_UPGRADE   EQU 25

; ============================================================================
; RAM Work Area (0xC000 - 0xCEFF)
; ============================================================================
RAM_START       EQU 0xC000

; SYS_VARS (0xC000 - 0xC03F)
GAME_STATE      EQU 0xC000
FRAME_CNT       EQU 0xC001
RNG_SEED        EQU 0xC002 ; 2 bytes
INPUT_DIR       EQU 0xC004 ; 0=none, 1=U, 2=R, 3=D, 4=L
INPUT_DIR_TRIG  EQU 0xC005
INPUT_BTN       EQU 0xC006 ; b0=Z, b1=X, b2=C, b3=V, b4=SPC/S/ENT
INPUT_BTN_PREV  EQU 0xC007
INPUT_BTN_TRIG  EQU 0xC008
DIR_HOLD_CNT    EQU 0xC009
DIR_PREV        EQU 0xC00A
ANIM_PHASE      EQU 0xC00B
DETAIL_MODE     EQU 0xC00C ; 0=normal intent+log, 1=V card/relic detail view
MENU_CUR        EQU 0xC00D ; cursor index in Reward / Altar / BossClear
ALTAR_SUB       EQU 0xC00E ; 0=main(PURGE/UPG/EXIT), 1=pick deck card to purge, 2=pick card to upgrade
ALTAR_SCROLL    EQU 0xC00F ; top deck index shown in Altar card picker
FX_TIMER        EQU 0xC010
FX_TYPE         EQU 0xC011
FX_X            EQU 0xC012
FX_Y            EQU 0xC013
TEMP_A          EQU 0xC014
TEMP_B          EQU 0xC015
TEMP_C          EQU 0xC016
TEMP_D          EQU 0xC017
TEMP_HL         EQU 0xC018 ; 2 bytes
TEMP_DE         EQU 0xC01A ; 2 bytes
BTN_ACCUM       EQU 0xC01C
LOG_ROW_FLAG    EQU 0xC01D
STR_SCRATCH     EQU 0xC01E ; 16 bytes (0xC01E..0xC02D)
TILE_SCRATCH    EQU 0xC02E ; 8 bytes  (0xC02E..0xC035)
FMT_NUM         EQU 0xC036
FMT_ENEMY_ID    EQU 0xC037
DBG_BTN         EQU 0xC038
DBG_BTN_PREV    EQU 0xC039
DBG_BTN_TRIG    EQU 0xC03A
BOSS_OUTCOME    EQU 0xC03B ; 0=RETURNED TO SURFACE, 1=DESCENDED DEEPER

; PLAYER_VARS (0xC040 - 0xC07F)
P_X             EQU 0xC040
P_Y             EQU 0xC041
P_DIR           EQU 0xC042
P_HP            EQU 0xC043
P_MAX_HP        EQU 0xC044
P_MP            EQU 0xC045
P_MAX_MP        EQU 0xC046
P_TORCH         EQU 0xC047
P_MAX_TORCH     EQU 0xC048
P_SHARDS        EQU 0xC049 ; 2 bytes
P_ATK           EQU 0xC04B
P_DEF           EQU 0xC04C ; current turn shield (resets on turn start)
P_RELICS        EQU 0xC04D ; bitmask: b0=BLUE_CRYS, b1=BRK_SHLD, b2=OIL_FLASK, b3=BLOOD_RING
P_FLOOR         EQU 0xC04E ; 0..9 (B1F..B10F)
P_TURNS         EQU 0xC04F ; 2 bytes
P_KILLS         EQU 0xC051 ; 2 bytes
P_STEP_ANIM     EQU 0xC053
P_CARDS_TURN    EQU 0xC054 ; cards played this turn (for CHAIN SPARK & BLUE CRYSTAL)
P_SPIKE_DMG     EQU 0xC055 ; counter-attack damage this turn (SPIKE GUARD)
P_DARK_MULT     EQU 0xC056 ; 1 = x2 damage active this turn (DARK PACT)
P_FOCUS_NEXT    EQU 0xC057 ; extra MP at start of next turn (FOCUS)
P_BLUE_MOD      EQU 0xC058 ; counter 0..2 for BLUE CRYSTAL
P_CARDS_TOTAL   EQU 0xC059 ; 2 bytes total cards played in run
POP0_TIMER      EQU 0xC05B
POP0_X          EQU 0xC05C
POP0_Y          EQU 0xC05D
POP0_CNT        EQU 0xC05E
POP1_TIMER      EQU 0xC05F
POP1_X          EQU 0xC060
POP1_Y          EQU 0xC061
POP1_CNT        EQU 0xC062
VIS_LAST_X      EQU 0xC063
VIS_LAST_Y      EQU 0xC064
REWARD_CARDS    EQU 0xC065 ; 3 bytes: 3 random reward card IDs
TARGET_SLOT     EQU 0xC068 ; 0..7 or 0xFF = nearest visible enemy for Intent bar
ALTAR_USED      EQU 0xC069 ; reserved
IN_COMBAT       EQU 0xC06A ; 0=snappy exploration, 1=tactical combat (enemy visible)

; DECK RAM (0xC080 - 0xC10F) -- ~110 bytes total!
DECK_COUNT      EQU 0xC080 ; total cards in DECK_MASTER (1..32)
DRAW_COUNT      EQU 0xC081 ; cards currently in DRAW_PILE
DISCARD_COUNT   EQU 0xC082 ; cards currently in DISCARD_PILE
HAND_SLOTS      EQU 0xC083 ; 3 bytes: indices into DECK_MASTER, or 0xFF=empty
DECK_MASTER     EQU 0xC090 ; 32 bytes: b0..5=card_id, b6=upgraded(+), b7=exhausted
DRAW_PILE       EQU 0xC0B0 ; 32 bytes: indices into DECK_MASTER
DISCARD_PILE    EQU 0xC0D0 ; 32 bytes: indices into DECK_MASTER

; ROOM_GRID (0xC200 - 0xC3FF): 21 x 19 = 399 bytes
ROOM_GRID       EQU 0xC200

; ENEMY_POOL (0xC400 - 0xC47F): 8 slots x 16 bytes = 128 bytes
ENEMY_POOL      EQU 0xC400
MAX_ENEMIES     EQU 8

; LOG_BUF (0xC500 - 0xC5FF): 3 scroll lines x 56 chars = 168 bytes + 56B intent line
INTENT_BUF      EQU 0xC500 ; 56 bytes (Row 20 fixed intent bar)
LOG_BUF         EQU 0xC540 ; 3 x 56 = 168 bytes (Rows 21..23 scroll log)
LOG_LINE_LEN    EQU 56
LOG_FMT_BUF     EQU 0xC600 ; 64 bytes scratch for formatting strings

; OAM_SHADOW (0xC680 - 0xC6BF)
OAM_SHADOW      EQU 0xC680

; LOS & Dungeon Gen Scratch (0xC700 - 0xC7FF)
LOS_X0          EQU 0xC700
LOS_Y0          EQU 0xC701
LOS_TX          EQU 0xC702
LOS_TY          EQU 0xC703
LOS_DX          EQU 0xC704
LOS_DY          EQU 0xC705
LOS_SX          EQU 0xC706
LOS_SY          EQU 0xC707
LOS_ERR         EQU 0xC708
VIS_ROW_PTR     EQU 0xC70A ; 2 bytes
GEN_SCRATCH     EQU 0xC710 ; 32 bytes

; VIS_MAP (0xC800 - 0xC9FF): 21 x 19 = 399 bytes (0=unseen, 1..18=dim, 0xFF=lit)
VIS_MAP         EQU 0xC800

; REACH_MAP & BFS_QUEUE (0xCA00 - 0xCDFF): used only during floor gen
REACH_MAP       EQU 0xCA00 ; 399 bytes
BFS_QUEUE       EQU 0xCC00 ; 512 bytes (256 x,y pairs)

RAM_END         EQU 0xCEFF
