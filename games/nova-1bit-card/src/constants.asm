; ============================================================================
; NOVA: CRIMSON ECLIPSE — Constants, BIOS, VRAM & RAM Map (MSX1 / C-BIOS)
; ============================================================================

; --- MSX1 BIOS Entries (C-BIOS 100% compatible) ---
BIOS_WRTVDP  EQU 0x0047
BIOS_RDVRM   EQU 0x004A
BIOS_WRTVRM  EQU 0x004D
BIOS_FILVRM  EQU 0x0056
BIOS_LDIRVM  EQU 0x005C
BIOS_CHGMOD  EQU 0x005F
BIOS_CLRSPR  EQU 0x0069
BIOS_GICINI  EQU 0x0090
BIOS_WRTPSG  EQU 0x0093
BIOS_GTSTCK  EQU 0x00D5
BIOS_GTTRIG  EQU 0x00D8
BIOS_SNSMAT  EQU 0x0141

; --- MSX1 System Variables ---
SYS_FORCLR   EQU 0xF3E9
SYS_BAKCLR   EQU 0xF3EA
SYS_BDRCLR   EQU 0xF3EB
SYS_JIFFY    EQU 0xFC9E
SYS_CLIKSW   EQU 0xF3DB

; --- Hardware I/O Ports ---
VDP_DATA     EQU 0x98
VDP_CMD      EQU 0x99
PSG_REG      EQU 0xA0
PSG_WR       EQU 0xA1

; --- TMS9918A SCREEN 2 VRAM Map ---
VRAM_PGT0    EQU 0x0000
VRAM_PGT1    EQU 0x0800
VRAM_PGT2    EQU 0x1000
VRAM_PNT     EQU 0x1800
VRAM_SAT     EQU 0x1B00
VRAM_CT0     EQU 0x2000
VRAM_CT1     EQU 0x2800
VRAM_CT2     EQU 0x3000
VRAM_SPGT    EQU 0x3800

; --- TMS9918A Color Bytes (FG<<4 | BG) ---
COL_WHITE    EQU 0xF1       ; White on Black
COL_RED      EQU 0x81       ; Medium Red on Black
COL_LRED     EQU 0x91       ; Light Red on Black
COL_DRED     EQU 0x61       ; Dark Red on Black
COL_INV_W    EQU 0x1F       ; Black on White
COL_INV_R    EQU 0x18       ; Black on Red

; --- Card Types ---
TYPE_PLAYER  EQU 0
TYPE_ENEMY   EQU 1
TYPE_BOSS    EQU 2
TYPE_WEAPON  EQU 3
TYPE_POTION  EQU 4
TYPE_TRAP    EQU 5
TYPE_SHRINE  EQU 6

; --- Card Flags ---
FLG_RED      EQU 0x01       ; Red border
FLG_CURSED   EQU 0x02       ; Cursed weapon (-1 HP) or Rot Vial
FLG_OPEN     EQU 0x04       ; Thorn Gate currently OPEN
FLG_BLOCK    EQU 0x08       ; Impassable (Seal Lock)
FLG_BOSS_ACT EQU 0x10       ; Boss special active

; --- Card IDs ---
CID_NOVA          EQU 0x00
CID_SHADE_IMP     EQU 0x01
CID_BONE_HOUND    EQU 0x02
CID_BLIGHT_BAT    EQU 0x03
CID_ASH_WIDOW     EQU 0x04
CID_IRON_GOLEM    EQU 0x05
CID_BLOOD_CROW    EQU 0x06
CID_VOID_STALKER  EQU 0x07
CID_GRAVE_KNIGHT  EQU 0x08
CID_DREAD_EYE     EQU 0x09
CID_HOLLOW_STAG   EQU 0x0A
CID_CRIMSON_MANTIS EQU 0x0B
CID_ECLIPSE_NORA  EQU 0x0C
CID_OAK_STAFF     EQU 0x0D
CID_RUNE_BLADE    EQU 0x0E
CID_SILVER_LANCE  EQU 0x0F
CID_BLOOD_SCYTHE  EQU 0x10
CID_HERB_VIAL     EQU 0x11
CID_ELIXIR        EQU 0x12
CID_ROT_VIAL      EQU 0x13
CID_THORN_GATE    EQU 0x14
CID_BLIGHT_ORB    EQU 0x15
CID_SEAL_LOCK     EQU 0x16
CID_SOUL_SHARD    EQU 0x17
CID_PACT_ALTAR    EQU 0x18
CID_ANCIENT_CHEST EQU 0x19

; --- Pact Beast IDs ---
PACT_MANTIS  EQU 0
PACT_FOX     EQU 1
PACT_HOUND   EQU 2

; --- Game States ---
ST_TITLE      EQU 0
ST_PACT_SEL   EQU 1
ST_FLOOR_INIT EQU 2
ST_INPUT      EQU 3
ST_RESOLVE    EQU 4
ST_FLOOR_CLR  EQU 5
ST_VICTORY    EQU 6
ST_GAME_OVER  EQU 7

; --- Input Bits ---
INP_UP       EQU 0x01
INP_DOWN     EQU 0x02
INP_LEFT     EQU 0x04
INP_RIGHT    EQU 0x08
INP_A        EQU 0x10       ; Space / Trigger A
INP_B        EQU 0x20       ; M / Shift / Trigger B
INP_ESC      EQU 0x40       ; ESC / Retry

; --- SFX IDs ---
SFX_NONE     EQU 0
SFX_CURSOR   EQU 1
SFX_SLIDE    EQU 2
SFX_SLASH    EQU 3
SFX_HURT     EQU 4
SFX_HEAL     EQU 5
SFX_PACT     EQU 6
SFX_DENY     EQU 7
SFX_BOSS     EQU 8

; ============================================================================
; RAM Memory Map (Page 3: 0xC000 - 0xC6FF, Safe on 16KB+ RAM MSX1)
; ============================================================================
RAM_BASE     EQU 0xC000

; System Variables (0xC000..0xC00F)
VAR_FRAME    EQU 0xC000     ; 2B frame counter
VAR_STATE    EQU 0xC002     ; 1B game_state
VAR_SUBSTATE EQU 0xC003     ; 1B sub_state / timer
VAR_RNG_L    EQU 0xC004     ; 1B PRNG low
VAR_RNG_H    EQU 0xC005     ; 1B PRNG high
VAR_KEY_NOW  EQU 0xC006     ; 1B current input bits
VAR_KEY_PREV EQU 0xC007     ; 1B previous input bits
VAR_KEY_TRIG EQU 0xC008     ; 1B newly pressed input bits
VAR_CUR_POS  EQU 0xC009     ; 1B selected adjacent board slot (0..8)
VAR_CUR_DIR  EQU 0xC00A     ; 1B selected direction (0=U,1=D,2=L,3=R, 0xFF=none)
VAR_ANIM_TMR EQU 0xC00B     ; 1B effect animation timer
VAR_ANIM_POS EQU 0xC00C     ; 1B effect target board slot (0..8)
VAR_ANIM_TYP EQU 0xC00D     ; 1B 0=slash, 1=hurt, 2=burst
VAR_HISCORE  EQU 0xC00E     ; 2B high score

; Player State (0xC010..0xC02F)
PL_HP        EQU 0xC010     ; 1B
PL_MAX_HP    EQU 0xC011     ; 1B
PL_WPN_ID    EQU 0xC012     ; 1B (0 = unarmed)
PL_WPN_ATK   EQU 0xC013     ; 1B
PL_WPN_FLG   EQU 0xC014     ; 1B
PL_SOULS     EQU 0xC015     ; 1B (0..9)
PL_MAX_SOULS EQU 0xC016     ; 1B (9)
PL_PACT_ID   EQU 0xC017     ; 1B (0..2)
PL_FLOOR     EQU 0xC018     ; 1B (1..3)
PL_POS       EQU 0xC019     ; 1B (0..8)
PL_SCORE     EQU 0xC01A     ; 2B
PL_TURNS     EQU 0xC01C     ; 2B
PL_KILLS     EQU 0xC01E     ; 1B
PL_CHEST_FLG EQU 0xC01F     ; 1B (1 = next draw is weapon/potion)
PL_BOSS_DEAD EQU 0xC020     ; 1B (1 = floor boss slain)
PL_LAST_DMG  EQU 0xC021     ; 1B scratch for damage preview/result
PL_LAST_WPN  EQU 0xC022     ; 1B scratch for weapon durability preview

; Board Slots: 9 slots * 16 bytes (0xC030..0xC0BF)
BOARD_BASE   EQU 0xC030
SLOT_SIZE    EQU 16
; Field offsets inside CardSlot:
OFF_CID      EQU 0
OFF_TYPE     EQU 1
OFF_VAL      EQU 2
OFF_MAXVAL   EQU 3
OFF_FLAGS    EQU 4
OFF_TIMER    EQU 5
OFF_DIRTY    EQU 6

; Floor Deck Buffer (0xC0C0..0xC0FF)
DECK_CARDS   EQU 0xC0C0     ; 32 bytes
DECK_TOP     EQU 0xC0E0     ; 1B current index
DECK_COUNT   EQU 0xC0E1     ; 1B remaining count
DECK_BOSS_IN EQU 0xC0E2     ; 1B 1=boss already drawn

; Sprite Attribute Shadow Buffer (0xC100..0xC17F, 128B)
SAT_SHADOW   EQU 0xC100

; Card Composition Scratch Buffers (6x7 = 42 tiles * 8B = 336B each)
CARD_PGT_BUF EQU 0xC180     ; 0xC180..0xC2CF (336B)
CARD_CT_BUF  EQU 0xC2D0     ; 0xC2D0..0xC41F (336B)

; PSG Driver Work Area (0xC420..0xC45F)
PSG_SFX_ID   EQU 0xC420
PSG_SFX_TMR  EQU 0xC421
PSG_BGM_STEP EQU 0xC422
PSG_BGM_TMR  EQU 0xC423
PSG_BGM_ON   EQU 0xC424

; Action Log Buffer (2 lines * 14 chars + NUL, 0xC460..0xC48F)
LOG_LINE1    EQU 0xC460     ; 15 bytes
LOG_LINE2    EQU 0xC470     ; 15 bytes

; Temp Scratch Variables (0xC490..0xC4AF)
TMP_SLOT     EQU 0xC490
TMP_ROW      EQU 0xC491
TMP_COL      EQU 0xC492
TMP_DR       EQU 0xC493
TMP_DC       EQU 0xC494
TMP_R0       EQU 0xC495
TMP_C0       EQU 0xC496
TMP_R1       EQU 0xC497
TMP_C1       EQU 0xC498
TMP_PTR_L    EQU 0xC499
TMP_PTR_H    EQU 0xC49A
TMP_COLOR    EQU 0xC49B
TMP_COUNT    EQU 0xC49C
