; ============================================================================
; NOVA: HOLLOW CRYPT (MSX1) - Hardware, Constants, and RAM Memory Map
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

; Playfield dimensions (21 x 19 tiles)
PF_W            EQU 21
PF_H            EQU 19
PF_SIZE         EQU 399
DOOR_X          EQU 10
DOOR_Y          EQU 9

; Tile IDs (PURE 1-BIT)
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
T_MAP_CUR       EQU 0x0D
T_MAP_VIS       EQU 0x0E
T_BOX_TOP       EQU 0x0F

; 1-Tile HUD Icons & Frame Edges (0x10..0x1F)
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

; 0x80..0x8F: 16 Auto-Tiled Wall Variants (bit0=N, bit1=S, bit2=W, bit3=E floor edge)
T_WALL          EQU 0x80
T_PILLAR        EQU 0xC8
T_CRACK         EQU 0xC9

T_DOOR_KEY      EQU 0x90
T_DOOR_BOSS     EQU 0x91
T_DOOR_N        EQU 0x92
T_DOOR_S        EQU 0x93
T_DOOR_W        EQU 0x94
T_DOOR_E        EQU 0x95
T_CHEST_C       EQU 0x96
T_CHEST_O       EQU 0x97
T_STAIRS        EQU 0x98
T_BRAZ_ON       EQU 0x99
T_BRAZ_OFF      EQU 0x9A
T_SPIKE_OFF     EQU 0x9B
T_SPIKE_ON      EQU 0x9C
T_ALTAR         EQU 0x9F

T_KEY           EQU 0xA0
T_BOSSKEY       EQU 0xA1
T_POTION        EQU 0xA2
T_OIL           EQU 0xA3
T_SHARD         EQU 0xA4
T_WEAPON        EQU 0xA5
T_RELIC         EQU 0xA6
T_SCROLL        EQU 0xA7
T_POT           EQU 0xA8
T_ICO_SPL       EQU 0xA9
T_MBOX_TL       EQU 0xAA
T_MBOX_TR       EQU 0xAB
T_MBOX_BL       EQU 0xAC
T_MBOX_BR       EQU 0xAD
T_MBOX_BOTB     EQU 0xAE

T_MON_BASE      EQU 0xB0
T_BOSS_TL       EQU 0xC4

; Build Flags
SKIP_TITLE      EQU 0 ; 0=show title with 2-in-1 mode select, 1=boot straight in
DEBUG_MODE      EQU 1 ; 1=enable F1..F5 debug hotkeys, 0=release build

; Game Modes (2-in-1)
MODE_4F_CRYPT   EQU 0 ; 8x4 Flip-Screen Dungeon (B1F-B4F + Final Boss)
MODE_99F_ABYSS  EQU 1 ; 1-Screen Shiren/Torneko Roguelike (B01F-B99F + LV/EXP)

; Game States
ST_TITLE        EQU 0
ST_PLAY         EQU 1
ST_FLIP         EQU 2
ST_ALTAR        EQU 3
ST_FLOOR        EQU 4
ST_GAMEOVER     EQU 5
ST_VICTORY      EQU 6

; Room Types
RT_EMPTY        EQU 0
RT_START        EQU 1
RT_NORMAL       EQU 2
RT_KEY          EQU 3
RT_VAULT        EQU 4
RT_ALTAR        EQU 5
RT_EXIT         EQU 6
RT_BOSSKEY      EQU 7

; Door Direction Bits
BIT_N           EQU 0x01
BIT_S           EQU 0x02
BIT_W           EQU 0x04
BIT_E           EQU 0x08

; SFX IDs
SFX_STEP        EQU 0
SFX_HIT         EQU 1
SFX_HURT        EQU 2
SFX_KILL        EQU 3
SFX_PICKUP      EQU 4
SFX_UNLOCK      EQU 5
SFX_ERROR       EQU 6
SFX_SPELL       EQU 7
SFX_SHATTER     EQU 8
SFX_HEAL        EQU 9
SFX_STAIRS      EQU 10
SFX_VICTORY     EQU 11

; ============================================================================
; RAM Work Area (0xC000 - 0xCBFF, strictly within 0xC000 - 0xD7FF)
; ============================================================================
RAM_START       EQU 0xC000

; SYS_VARS (0xC000 - 0xC03F)
GAME_STATE      EQU 0xC000
FRAME_CNT       EQU 0xC001
RNG_SEED        EQU 0xC002 ; 2 bytes
INPUT_DIR       EQU 0xC004 ; 0=none, 1=U, 2=R, 3=D, 4=L
INPUT_DIR_TRIG  EQU 0xC005
INPUT_BTN       EQU 0xC006 ; bit0=Z/SPC/ENT, bit1=X, bit2=C, bit3=V, bit4=S
INPUT_BTN_PREV  EQU 0xC007
INPUT_BTN_TRIG  EQU 0xC008
DIR_HOLD_CNT    EQU 0xC009
DIR_PREV        EQU 0xC00A
ANIM_PHASE      EQU 0xC00B
FLIP_TIMER      EQU 0xC00C
FLIP_NEXT_ROOM  EQU 0xC00D
FLIP_NEXT_X     EQU 0xC00E
FLIP_NEXT_Y     EQU 0xC00F
FX_TIMER        EQU 0xC010
FX_TYPE         EQU 0xC011
FX_X            EQU 0xC012
FX_Y            EQU 0xC013
ALTAR_CUR       EQU 0xC014
FLOOR_TIMER     EQU 0xC015
TEMP_A          EQU 0xC016
TEMP_B          EQU 0xC017
TEMP_C          EQU 0xC018
TEMP_D          EQU 0xC019
TEMP_HL         EQU 0xC01A ; 2 bytes
TEMP_DE         EQU 0xC01C ; 2 bytes
BTN_ACCUM       EQU 0xC01E ; Safe RAM accumulator for BIOS-clobber-free input
LOG_TYPE_POS    EQU 0xC01F ; Typewriter current char index (0..56)
LOG_TYPE_LEN    EQU 0xC020 ; Typewriter target length
LOG_ROW_FLAG    EQU 0xC021 ; 1=add bottom border line on scanline 7
STR_SCRATCH     EQU 0xC022 ; 16 bytes for formatted HUD strings (0xC022..0xC031)
TILE_SCRATCH    EQU 0xC032 ; 8 bytes for dynamic 8x8 tile composition (0xC032..0xC039)
LOG_ROW3_BLANK  EQU 0xC03A ; 1=Row 23 is already blank waiting for next event
FMT_ENEMY_ID    EQU 0xC03B ; Enemy type ID (0..10) for % expansion
FMT_NUM         EQU 0xC03C ; 8-bit number (0..99) for # expansion
DBG_BTN         EQU 0xC03D ; F1..F5 raw bitmask (bits 0..4)
DBG_BTN_PREV    EQU 0xC03E
DBG_BTN_TRIG    EQU 0xC03F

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
P_KEYS          EQU 0xC049
P_BOSS_KEY      EQU 0xC04A
P_SHARDS        EQU 0xC04B ; 2 bytes
P_ATK           EQU 0xC04D
P_DEF           EQU 0xC04E
P_WPN           EQU 0xC04F
P_RELIC         EQU 0xC050
P_POTIONS       EQU 0xC051
P_OILS          EQU 0xC052
P_SPELLS        EQU 0xC053
P_CUR_SPELL     EQU 0xC054
P_FLOOR         EQU 0xC055
P_ROOM          EQU 0xC056
P_TURNS         EQU 0xC057 ; 2 bytes
P_KILLS         EQU 0xC059 ; 2 bytes
P_STEP_ANIM     EQU 0xC05B
GAME_MODE       EQU 0xC05C ; 0=4F CRYPT, 1=99F ABYSS
TITLE_CUR       EQU 0xC05D ; 0 or 1 on title screen
P_LV            EQU 0xC05E ; Level (1..99) in 99F mode
P_EXP           EQU 0xC05F ; Current EXP toward next level
P_NEXT_EXP      EQU 0xC060 ; EXP needed for next level
ABYSS_CENTERS   EQU 0xC062 ; 4 quadrant room centers (x,y) = 8 bytes (0xC062..0xC069)
POP0_TIMER      EQU 0xC06A ; Enemy/Target floating number popup timer (0..24)
POP0_X          EQU 0xC06B ; Pixel X
POP0_Y          EQU 0xC06C ; Base Pixel Y
POP0_TWO        EQU 0xC06D ; 0=1-digit (-4), 1=2-digit (-12)
POP1_TIMER      EQU 0xC06E ; NOVA floating number popup timer (0..24)
POP1_X          EQU 0xC06F ; Pixel X
POP1_Y          EQU 0xC070 ; Base Pixel Y
POP1_TWO        EQU 0xC071 ; 0=1-digit (+6/-2), 1=2-digit (+12)
VISION_MODE     EQU 0xC072 ; 0=LOS+Memory (permanent), 1=LOS+Glow (18-step fade)
VIS_LAST_X      EQU 0xC073 ; tracks P_X so Glow decays ONLY when NOVA moves
VIS_LAST_Y      EQU 0xC074 ; tracks P_Y so Glow decays ONLY when NOVA moves

; FLOOR_GRAPH (0xC080 - 0xC17F): 32 rooms (8x4) x 8 bytes = 256 bytes
FLOOR_GRAPH     EQU 0xC080

; ROOM_GRID (0xC200 - 0xC3FF): 21 x 19 = 399 bytes
ROOM_GRID       EQU 0xC200

; ENEMY_POOL (0xC500 - 0xC5FF): 16 slots x 16 bytes
ENEMY_POOL      EQU 0xC500
MAX_ENEMIES     EQU 8

; LOG_BUF (0xC700 - 0xC7FF): 4 lines x 56 chars = 224 bytes (narrow 4px font!)
LOG_BUF         EQU 0xC700
LOG_LINE_LEN    EQU 56

; PSG_VARS (0xC800 - 0xC81F)
PSG_SFX_ID      EQU 0xC800
PSG_SFX_CNT     EQU 0xC801
PSG_BGM_IDX     EQU 0xC802
PSG_BGM_CNT     EQU 0xC803
PSG_BGM_EN      EQU 0xC804

; OAM_SHADOW (0xC820 - 0xC83F)
OAM_SHADOW      EQU 0xC820

; LOG_FMT_BUF (0xC840 - 0xC87F): 64 bytes for dynamic enemy-name log formatting
LOG_FMT_BUF     EQU 0xC840

; GEN_SCRATCH (0xC880 - 0xC9FF)
GEN_DIST        EQU 0xC880
GEN_QUEUE       EQU 0xC8A0
GEN_LIST        EQU 0xC8C0 ; 32 bytes (0xC8C0..0xC8DF)
GEN_COUNT       EQU 0xC8E0
ALTAR_STOCK     EQU 0xC8E8
MAZE_VIS        EQU 0xC900 ; 42 bytes (7x6 coarse maze nodes)
MAZE_STACK      EQU 0xC930 ; 48 bytes (DFS stack)
MAZE_SP         EQU 0xC960 ; DFS stack pointer
MAZE_ALLOW_LOCK EQU 0xC961 ; 1=T_DOOR_KEY breathes in BFS, 0=key-free BFS
MAZE_START_X    EQU 0xC962
MAZE_START_Y    EQU 0xC963
MAZE_FAR_X      EQU 0xC964
MAZE_FAR_Y      EQU 0xC965
MAZE_FAR_D      EQU 0xC966
MAZE_DOORS      EQU 0xC967

; REACH_MAP (0xCA00 - 0xCBFF): 21 x 19 = 399 bytes (1=reachable)
REACH_MAP       EQU 0xCA00
; BFS_QUEUE (0xCC00 - 0xCDFF): 256 (x,y) pairs for flood-fill reachability
BFS_QUEUE       EQU 0xCC00

; VIS_MAP (0xCE00 - 0xCFFF): 21 x 19 = 399B (0=unseen, 1..18=dim/glow, 0xFF=lit LOS)
VIS_MAP         EQU 0xCE00

RAM_END         EQU 0xCFFF
