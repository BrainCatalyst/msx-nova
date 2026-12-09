#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#7 Rev 2) — SHISEN-SHO & 3D BITMAP SHANGHAI (Full-Screen 32x24 MSX1 SCREEN 2)
Dual Mahjong-Tile Puzzle Arcade Edition using the FULL 256x192 TMS9918A SCREEN 2 Playfield:
  - 24 iconic 16x16 Mahjong tiles (Manzu 1,2,3,5,7,9; Pinzu 1,2,3,5,7,9; Souzu 1[Bird],2,3,5,8;
    All 4 Winds 東南西北 & All 3 Dragons 白發中) — ZERO TMS9918A color clash!
  - MODE 1 — SHISEN-SHO (四川省 / 二角取り): Tiled 32x24 mode, 12x8 = 96 tiles + 16px outer felt
    corridor, exact <=2-bend pathfinder, seamless Bright Yellow lightning connector path!
  - MODE 2 — SHANGHAI (上海 / TRUE 3D PIXEL-SHIFTED 4-LAYER BITMAP MODE!):
    Exploits TMS9918A SCREEN 2 full 256x192 bitmap addressing (identity PNT 0..255 x 3 banks)
    with a 640-byte vertical-strip painter's compositor!
    * Each stacked layer shifts UP by -3px (z=0: 0px, z=1: -3px, z=2: -6px, z=3: -9px) while
      staying 8px-horizontally-aligned (ZERO color clash!) with 17px-tall 3D tiles and color-coded
      bamboo side/front walls (L1 Dark Green -> L2 Light Green -> L3 Gold -> L4 Bright Yellow)
      + 1px cast shadow!
    * Cursor, selection, and hint sprites dynamically elevate by -(z*3) pixels onto the exact 3D top face!
    * Guaranteed 100% solvable 4-layer 96-tile Turtle Pyramid (64+20+8+4=96) via bit-7 reverse-peel!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_shisen_z80():
    return """; PJ06 SHISEN-SHO & 3D BITMAP SHANGHAI — Full-Screen 32x24 (MSX1 SCREEN 2 32KB Flat ROM)
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

; 256-byte page-aligned RAM tables (grid sq = r*16 + c, r=0..9, c=0..13; tiles live in r=1..8, c=1..12)
RAM_L0      EQU $C000   ; 160B Layer 0 tiles (0=empty, 1..24=tile type)
RAM_L1      EQU $C100   ; 160B Layer 1 tiles (Shanghai)
RAM_L2      EQU $C200   ; 160B Layer 2 tiles (Shanghai)
RAM_L3      EQU $C300   ; 160B Layer 3 Summit tiles (Shanghai)
RAM_TOP_ID  EQU $C400   ; 160B Cached visible top tile ID (0..24)
RAM_TOP_Z   EQU $C500   ; 160B Cached top layer height (0..3, $FF=empty)
RAM_FREE    EQU $C600   ; 160B Cached playability (1=FREE, 0=LOCKED)
RAM_DECK    EQU $C700   ; 96B  Shuffled tiles/pairs deck
RAM_FREE_LS EQU $C800   ; 256B Reverse-peel free cells list (up to 128 x 2B: z, sq)
RAM_PNT     EQU $CA00   ; 768B Full 32x24 Screen Name Table ($CA00..$CCFF)
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer (32 sprites)

; 4 x 160B Vertical Strip Compositor Buffers (for Shanghai 3D SCREEN 2 Bitmap Mode!)
STRIP_PGT_L EQU $D200   ; 160B left 8px column bitmap (y = 0..159 -> screen rows 2..21)
STRIP_PGT_R EQU $D300   ; 160B right 8px column bitmap
STRIP_PCT_L EQU $D400   ; 160B left 8px column colors
STRIP_PCT_R EQU $D500   ; 160B right 8px column colors

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_MODE  EQU $D008
V_KEY_RST   EQU $D009
V_KEY_HINT  EQU $D00A
V_KEY_SHUF  EQU $D00B
V_OLD_ACT   EQU $D00C
V_OLD_MODE  EQU $D00D
V_OLD_RST   EQU $D00E
V_OLD_HINT  EQU $D00F
V_OLD_SHUF  EQU $D010
V_REP_TMR   EQU $D011

CUR_R       EQU $D014   ; 1..8
CUR_C       EQU $D015   ; 1..12
SEL_SQ      EQU $D016   ; $FF = none selected, else r*16+c
G_MODE      EQU $D017   ; 0 = SHISEN-SHO (Tiled), 1 = SHANGHAI (3D Bitmap!)
G_STATE     EQU $D018   ; 0=PLAY, 1=PATH_FLASH, 2=CLEAR, 3=DEADLOCK
G_LEFT      EQU $D019   ; Remaining tiles (96 down to 0)
G_PAIR_CNT  EQU $D01A   ; Available matching pairs right now (0..99)
G_SCORE_LO  EQU $D01B
G_SCORE_HI  EQU $D01C
G_FLASH_TMR EQU $D01D
G_MATCH_A   EQU $D01E
G_MATCH_B   EQU $D01F
HINT_ON     EQU $D020
HINT_SQ1    EQU $D021
HINT_SQ2    EQU $D022
HUD_DIRTY   EQU $D023

; Shisen-sho Pathfinder 4 Waypoints
PF_R1       EQU $D028
PF_C1       EQU $D029
PF_R2       EQU $D02A
PF_C2       EQU $D02B
PF_BR_R1    EQU $D02C
PF_BR_C1    EQU $D02D
PF_BR_R2    EQU $D02E
PF_BR_C2    EQU $D02F
PF_TRY      EQU $D030
PF_IDX      EQU $D031

; Pair scanner / Deal / 3D Strip scratch
SC_SQ1      EQU $D034
SC_SQ2      EQU $D035
SC_ID       EQU $D036
DL_CNT      EQU $D037
DL_P        EQU $D038
DL_REM      EQU $D039
BM_COL      EQU $D03A   ; current board col c (1..12) being composited
BM_Z        EQU $D03B   ; current layer z (0..3)
BM_R        EQU $D03C   ; current row r (1..8)
BM_Y0       EQU $D03D   ; start scanline in strip (r*16 - z*3)
BM_BASE     EQU $D03E   ; base tile ID in DATA_PGT/PCT (0..188)
BM_WALL     EQU $D03F   ; layer 3D bamboo wall top bevel color byte
BM_WALL2    EQU $D042   ; layer 3D bamboo wall bottom shade color byte

SFX_TMR     EQU $D040
SFX_TYPE    EQU $D041
TMP_0       EQU $D044
TMP_1       EQU $D045
TMP_2       EQU $D046
TMP_3       EQU $D047
TMP_4       EQU $D048
TMP_5       EQU $D049

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI
    LD A, 2
    CALL CHGMOD
    DI
    LD B, $02
    LD C, 0
    CALL VDP_WR_REG
    LD B, $E0
    LD C, 1
    CALL VDP_WR_REG
    LD B, $06
    LD C, 2
    CALL VDP_WR_REG
    LD B, $FF
    LD C, 3
    CALL VDP_WR_REG
    LD B, $03
    LD C, 4
    CALL VDP_WR_REG
    LD B, $36
    LD C, 5
    CALL VDP_WR_REG
    LD B, $07
    LD C, 6
    CALL VDP_WR_REG
    LD B, $01
    LD C, 7
    CALL VDP_WR_REG

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL SHN_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL SHN_BLIT_SAT
    EI

    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL SHN_UPDATE_HUD_BAR
.no_hud:

    CALL READ_INPUT
    CALL SHN_CHECK_CTRL
    CALL SHN_TICK_STATE
    CALL SHN_BUILD_SAT
    CALL SHN_PSG_UPDATE
    JP MAIN_LOOP

; Upload unified 256-tile bank to all 3 SCREEN 2 banks (used for Shisen-sho tiled mode)
UPLOAD_TILED_VRAM:
    DI
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

; Configure SCREEN 2 Identity Bitmap Mode (PNT = 0..255 x 3) + Static Green Mat, Rails & Guide!
SETUP_SHANGHAI_BITMAP_VRAM:
    ; 1) Fill VRAM_PNT ($1800..$1AFF) with 0..255 repeated 3 times!
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD B, 3
.ib_b:
    XOR A
.ib_l:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .ib_l
    DJNZ .ib_b
    EI

    ; 2) Fill whole 3-bank bitmap with Dark-Green felt mat (tile 192)
    ;    Bank 0 (rows 0..7), Bank 1 (rows 0..7), Bank 2 (rows 0..7)
    ;    Fast: fill rows 2..21 (all mat), then stamp Row 1 rail, Row 22 rail, Row 23 guide!
    LD HL, VRAM_PGT0
    CALL .fill_bank_mat
    LD HL, VRAM_PGT1
    CALL .fill_bank_mat
    LD HL, VRAM_PGT2
    CALL .fill_bank_mat

    ; 3) Stamp Row 1 Top Gold Rail (tile 194) -> Bank 0 cells 32..63
    LD B, 32
    LD HL, VRAM_PGT0 + 32*8
.sr1:
    PUSH BC
    PUSH HL
    LD A, 194
    CALL BLIT_TILE_TO_VRAM_CELL
    POP HL
    LD DE, 8
    ADD HL, DE
    POP BC
    DJNZ .sr1

    ; 4) Stamp Row 22 Bottom Gold Rail (tile 195) -> Bank 2 cells 192..223
    LD B, 32
    LD HL, VRAM_PGT2 + 192*8
.sr22:
    PUSH BC
    PUSH HL
    LD A, 195
    CALL BLIT_TILE_TO_VRAM_CELL
    POP HL
    LD DE, 8
    ADD HL, DE
    POP BC
    DJNZ .sr22

    ; 5) Render Row 23 Bottom Control Bar into RAM_PNT+23*32 -> blit into Bank 2 cells 224..255!
    LD HL, STR_GUIDE
    LD DE, RAM_PNT + 23*32
    CALL DRAW_HUD_STR_PNT
    LD IX, RAM_PNT + 23*32
    LD HL, VRAM_PGT2 + 224*8
    LD B, 32
.sr23:
    PUSH BC
    PUSH HL
    LD A, (IX+0)
    INC IX
    CALL BLIT_TILE_TO_VRAM_CELL
    POP HL
    LD DE, 8
    ADD HL, DE
    POP BC
    DJNZ .sr23
    RET

; Fill 256 cells of bank starting at HL (VRAM_PGT0/1/2) with mat tile 192 (PGT & PCT)
.fill_bank_mat:
    DI
    PUSH HL
    CALL VDP_SET_WR
    LD B, 0             ; 256 tiles x 8 bytes
.fbm_p:
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    LD A, $10           ; subtle felt weave dot on scanline 3
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    DJNZ .fbm_p
    POP HL
    LD DE, $2000        ; PCT base = PGT + $2000
    ADD HL, DE
    CALL VDP_SET_WR
    LD B, 0
    LD A, $2C           ; Medium Green dot on Dark Green mat
.fbm_c:
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    DJNZ .fbm_c
    EI
    RET

; Blit 8B PGT & 8B PCT of tile A (0..255) from DATA_PGT/DATA_PCT into VRAM cell HL (PGT addr; PCT = HL+$2000)!
BLIT_TILE_TO_VRAM_CELL:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD D, H
    LD E, L             ; DE = A * 8
    POP HL              ; HL = VRAM PGT dest
    DI
    PUSH HL
    PUSH DE
    CALL VDP_SET_WR
    LD HL, DATA_PGT
    ADD HL, DE
    LD C, VDP_DATA
    LD B, 8
    OTIR
    POP DE
    POP HL
    LD BC, $2000
    ADD HL, BC
    CALL VDP_SET_WR
    LD HL, DATA_PCT
    ADD HL, DE
    LD C, VDP_DATA
    LD B, 8
    OTIR
    EI
    RET

SHN_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $007F
    LD (HL), 0
    LDIR
    LD A, $5B
    LD (V_RNG), A
    LD A, $A3
    LD (V_RNG2), A
    XOR A
    LD (G_MODE), A          ; 0 = SHISEN-SHO (default), 1 = SHANGHAI 3D Bitmap!
    CALL UPLOAD_TILED_VRAM
    CALL SHN_NEW_DEAL
    RET

; ============================================================================
; New Deal for Current Mode (0=SHISEN-SHO 12x8=96, 1=SHANGHAI 4-Layer 3D Bitmap)
; ============================================================================
SHN_NEW_DEAL:
    LD HL, RAM_L0
    LD DE, RAM_L0 + 1
    LD BC, 1023
    LD (HL), 0
    LDIR

    LD A, 4
    LD (CUR_R), A
    LD A, 6
    LD (CUR_C), A
    LD A, $FF
    LD (SEL_SQ), A
    LD (HINT_SQ1), A
    LD (HINT_SQ2), A
    XOR A
    LD (HINT_ON), A
    LD (G_STATE), A
    LD (G_SCORE_LO), A
    LD (G_SCORE_HI), A
    LD A, 96
    LD (G_LEFT), A

    LD A, (G_MODE)
    OR A
    JR NZ, .deal_shg

    ; --- SHISEN-SHO DEAL: 12x8 = 96 tiles ---
.deal_shs_retry:
    CALL BUILD_96_DECK
    LD B, 96
    CALL SHUFFLE_DECK_B
    LD HL, RAM_DECK
    LD B, 1
.ds_r:
    LD C, 1
.ds_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    LD A, (HL)
    INC HL
    PUSH HL
    LD L, E
    LD H, RAM_L0 / 256
    LD (HL), A
    POP HL
    INC C
    LD A, C
    CP 13
    JR NZ, .ds_c
    INC B
    LD A, B
    CP 9
    JR NZ, .ds_r

    CALL UPDATE_BOARD_CACHE
    CALL SCAN_ALL_PAIRS
    LD A, (G_PAIR_CNT)
    CP 4
    JR C, .deal_shs_retry
    CALL SHN_RENDER_FULL
    RET

.deal_shg:
    ; --- SHANGHAI 4-LAYER 96-TILE TURTLE PYRAMID (100% Solvable!) ---
    CALL PLACE_TURTLE_MASK
    LD HL, RAM_DECK
    LD B, 1
.dp_l:
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    INC B
    LD A, B
    CP 25
    JR C, .dp_l
    LD B, 48
    CALL SHUFFLE_DECK_B
    LD A, 48
    LD (DL_REM), A
    CALL REVERSE_PEEL_DEAL
    CALL UPDATE_BOARD_CACHE
    CALL SCAN_ALL_PAIRS
    CALL SHN_RENDER_FULL
    RET

BUILD_96_DECK:
    LD HL, RAM_DECK
    LD B, 1
.b96:
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    INC B
    LD A, B
    CP 25
    JR C, .b96
    RET

SHUFFLE_DECK_B:
    LD A, B
    CP 2
    RET C
    DEC B
.sf_l:
    PUSH BC
    LD A, B
    INC A
    LD C, A
    CALL NEXT_RNG
.sf_m:
    CP C
    JR C, .sf_ok
    SUB C
    JR .sf_m
.sf_ok:
    LD L, B
    LD H, RAM_DECK / 256
    LD D, (HL)
    LD L, A
    LD E, (HL)
    LD (HL), D
    LD L, B
    LD (HL), E
    POP BC
    DJNZ .sf_l
    RET

; 4-Layer Symmetric 96-Tile Turtle Pyramid (64 + 20 + 8 + 4 = 96 tiles)
TURTLE_SPANS:
    DB $C0,1,5,8,  $C0,8,5,8
    DB $C0,2,4,9,  $C0,7,4,9
    DB $C0,3,2,11, $C0,6,2,11
    DB $C0,4,1,12, $C0,5,1,12
    DB $C1,3,5,8,  $C1,6,5,8
    DB $C1,4,4,9,  $C1,5,4,9
    DB $C2,4,5,8,  $C2,5,5,8
    DB $C3,4,6,7,  $C3,5,6,7
    DB 0

PLACE_TURTLE_MASK:
    LD IX, TURTLE_SPANS
.pt_l:
    LD A, (IX+0)
    OR A
    RET Z
    LD H, A
    LD A, (IX+1)
    RLCA
    RLCA
    RLCA
    RLCA
    LD D, A
    LD B, (IX+2)
    LD C, (IX+3)
.pt_c:
    LD A, D
    OR B
    LD L, A
    LD (HL), $80
    LD A, B
    CP C
    JR Z, .pt_n
    INC B
    JR .pt_c
.pt_n:
    INC IX
    INC IX
    INC IX
    INC IX
    JR .pt_l

REVERSE_PEEL_DEAL:
    XOR A
    LD (DL_P), A
.rp_lp:
    XOR A
    LD (DL_CNT), A
    LD B, 1
.rp_r:
    LD C, 1
.rp_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    LD D, 3
.rp_z:
    LD A, D
    ADD A, RAM_L0 / 256
    LD H, A
    LD L, E
    BIT 7, (HL)
    JR NZ, .rp_top
    LD A, D
    OR A
    JR Z, .rp_nc
    DEC D
    JR .rp_z
.rp_top:
    LD L, E
    DEC L
    BIT 7, (HL)
    JR Z, .rp_add
    LD L, E
    INC L
    BIT 7, (HL)
    JR NZ, .rp_nc
.rp_add:
    LD A, (DL_CNT)
    CP 127
    JR NC, .rp_nc
    LD L, A
    INC A
    LD (DL_CNT), A
    SLA L
    LD H, RAM_FREE_LS / 256
    LD (HL), D
    INC L
    LD (HL), E
.rp_nc:
    INC C
    LD A, C
    CP 13
    JR NZ, .rp_c
    INC B
    LD A, B
    CP 9
    JR NZ, .rp_r

    LD A, (DL_CNT)
    CP 2
    RET C
    LD C, A
    CALL NEXT_RNG
.m1: CP C
    JR C, .o1
    SUB C
    JR .m1
.o1:
    LD D, A
    CALL NEXT_RNG
.m2: CP C
    JR C, .o2
    SUB C
    JR .m2
.o2:
    CP D
    JR NZ, .o2k
    INC A
    CP C
    JR C, .o2k
    XOR A
.o2k:
    LD E, A

    LD A, (DL_P)
    LD L, A
    LD H, RAM_DECK / 256
    LD B, (HL)

    LD L, D
    SLA L
    LD H, RAM_FREE_LS / 256
    LD A, (HL)
    ADD A, RAM_L0 / 256
    INC L
    LD L, (HL)
    LD H, A
    LD (HL), B

    LD L, E
    SLA L
    LD H, RAM_FREE_LS / 256
    LD A, (HL)
    ADD A, RAM_L0 / 256
    INC L
    LD L, (HL)
    LD H, A
    LD (HL), B

    LD A, (DL_P)
    INC A
    LD (DL_P), A
    LD HL, DL_REM
    CP (HL)
    JP C, .rp_lp
    RET

UPDATE_BOARD_CACHE:
    LD HL, RAM_TOP_ID
    LD DE, RAM_TOP_ID + 1
    LD BC, 159
    LD (HL), 0
    LDIR
    LD HL, RAM_TOP_Z
    LD DE, RAM_TOP_Z + 1
    LD BC, 159
    LD (HL), $FF
    LDIR
    LD HL, RAM_FREE
    LD DE, RAM_FREE + 1
    LD BC, 159
    LD (HL), 0
    LDIR

    LD B, 1
.uc_r:
    LD C, 1
.uc_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    LD D, 3
.uc_z:
    LD A, D
    ADD A, RAM_L0 / 256
    LD H, A
    LD L, E
    LD A, (HL)
    OR A
    JR NZ, .uc_f
    LD A, D
    OR A
    JR Z, .uc_nc
    DEC D
    JR .uc_z
.uc_f:
    LD L, E
    LD H, RAM_TOP_ID / 256
    LD (HL), A
    LD H, RAM_TOP_Z / 256
    LD (HL), D
    LD A, (G_MODE)
    OR A
    JR Z, .uc_fr1
    LD A, D
    ADD A, RAM_L0 / 256
    LD H, A
    LD L, E
    DEC L
    LD A, (HL)
    OR A
    JR Z, .uc_fr1
    LD L, E
    INC L
    LD A, (HL)
    OR A
    JR NZ, .uc_nc
.uc_fr1:
    LD L, E
    LD H, RAM_FREE / 256
    LD (HL), 1
.uc_nc:
    INC C
    LD A, C
    CP 13
    JR NZ, .uc_c
    INC B
    LD A, B
    CP 9
    JR NZ, .uc_r
    RET

; ============================================================================
; Shisen-sho Exact <=2-Bend Pathfinder
; ============================================================================
CAN_CONNECT_SHISEN:
    LD C, A
    AND $0F
    LD (PF_C1), A
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (PF_R1), A

    LD A, B
    AND $0F
    LD (PF_C2), A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (PF_R2), A

    LD A, (PF_R1)
    CALL TRY_H_BRIDGE
    RET NZ
    LD A, (PF_R2)
    CALL TRY_H_BRIDGE
    RET NZ
    LD A, (PF_C1)
    CALL TRY_V_BRIDGE
    RET NZ
    LD A, (PF_C2)
    CALL TRY_V_BRIDGE
    RET NZ

    LD A, 1
.hb_in:
    LD (PF_IDX), A
    CALL TRY_H_BRIDGE
    RET NZ
    LD A, (PF_IDX)
    INC A
    CP 9
    JR C, .hb_in

    LD A, 1
.vb_in:
    LD (PF_IDX), A
    CALL TRY_V_BRIDGE
    RET NZ
    LD A, (PF_IDX)
    INC A
    CP 13
    JR C, .vb_in

    XOR A
    CALL TRY_H_BRIDGE
    RET NZ
    LD A, 9
    CALL TRY_H_BRIDGE
    RET NZ
    XOR A
    CALL TRY_V_BRIDGE
    RET NZ
    LD A, 13
    CALL TRY_V_BRIDGE
    RET

TRY_H_BRIDGE:
    LD (PF_TRY), A
    LD HL, PF_R1
    CP (HL)
    JR Z, .hb_c2
    LD B, A
    LD A, (PF_C1)
    LD C, A
    CALL IS_RC_EMPTY
    RET Z
    LD A, (PF_R1)
    LD D, A
    LD A, (PF_TRY)
    LD E, A
    LD A, (PF_C1)
    CALL IS_VSEG_CLEAR
    RET Z
.hb_c2:
    LD A, (PF_TRY)
    LD HL, PF_R2
    CP (HL)
    JR Z, .hb_mid
    LD B, A
    LD A, (PF_C2)
    LD C, A
    CALL IS_RC_EMPTY
    RET Z
    LD A, (PF_R2)
    LD D, A
    LD A, (PF_TRY)
    LD E, A
    LD A, (PF_C2)
    CALL IS_VSEG_CLEAR
    RET Z
.hb_mid:
    LD A, (PF_C1)
    LD D, A
    LD A, (PF_C2)
    LD E, A
    LD A, (PF_TRY)
    CALL IS_HSEG_CLEAR
    RET Z
    LD A, (PF_TRY)
    LD (PF_BR_R1), A
    LD (PF_BR_R2), A
    LD A, (PF_C1)
    LD (PF_BR_C1), A
    LD A, (PF_C2)
    LD (PF_BR_C2), A
    LD A, 1
    OR A
    RET

TRY_V_BRIDGE:
    LD (PF_TRY), A
    LD HL, PF_C1
    CP (HL)
    JR Z, .vb_c2
    LD C, A
    LD A, (PF_R1)
    LD B, A
    CALL IS_RC_EMPTY
    RET Z
    LD A, (PF_C1)
    LD D, A
    LD A, (PF_TRY)
    LD E, A
    LD A, (PF_R1)
    CALL IS_HSEG_CLEAR
    RET Z
.vb_c2:
    LD A, (PF_TRY)
    LD HL, PF_C2
    CP (HL)
    JR Z, .vb_mid
    LD C, A
    LD A, (PF_R2)
    LD B, A
    CALL IS_RC_EMPTY
    RET Z
    LD A, (PF_C2)
    LD D, A
    LD A, (PF_TRY)
    LD E, A
    LD A, (PF_R2)
    CALL IS_HSEG_CLEAR
    RET Z
.vb_mid:
    LD A, (PF_R1)
    LD D, A
    LD A, (PF_R2)
    LD E, A
    LD A, (PF_TRY)
    CALL IS_VSEG_CLEAR
    RET Z
    LD A, (PF_R1)
    LD (PF_BR_R1), A
    LD A, (PF_R2)
    LD (PF_BR_R2), A
    LD A, (PF_TRY)
    LD (PF_BR_C1), A
    LD (PF_BR_C2), A
    LD A, 1
    OR A
    RET

IS_RC_EMPTY:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    OR A
    JR Z, .em_y
    XOR A
    RET
.em_y:
    LD A, 1
    OR A
    RET

IS_HSEG_CLEAR:
    LD B, A
    LD A, D
    CP E
    JR Z, .hs_ok
    JR C, .hs_g
    LD D, E
    LD E, A
.hs_g:
    INC D
.hs_l:
    LD A, D
    CP E
    JR NC, .hs_ok
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR D
    LD L, A
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    OR A
    JR NZ, .hs_no
    INC D
    JR .hs_l
.hs_ok:
    LD A, 1
    OR A
    RET
.hs_no:
    XOR A
    RET

IS_VSEG_CLEAR:
    LD C, A
    LD A, D
    CP E
    JR Z, .vs_ok
    JR C, .vs_g
    LD D, E
    LD E, A
.vs_g:
    INC D
.vs_l:
    LD A, D
    CP E
    JR NC, .vs_ok
    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    OR A
    JR NZ, .vs_no
    INC D
    JR .vs_l
.vs_ok:
    LD A, 1
    OR A
    RET
.vs_no:
    XOR A
    RET

SCAN_ALL_PAIRS:
    XOR A
    LD (G_PAIR_CNT), A
    LD A, $FF
    LD (HINT_SQ1), A
    LD (HINT_SQ2), A

    LD B, 1
.sp_r1:
    LD C, 1
.sp_c1:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_FREE / 256
    LD A, (HL)
    OR A
    JP Z, .sp_nc1
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    LD (SC_ID), A
    LD A, L
    LD (SC_SQ1), A

    PUSH BC
    INC C
    LD A, C
    CP 13
    JR C, .sp_c2
    INC B
    LD A, B
    CP 9
    JR NC, .sp_end2
    LD C, 1
.sp_c2:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_FREE / 256
    LD A, (HL)
    OR A
    JR Z, .sp_nc2
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    LD HL, SC_ID
    CP (HL)
    JR NZ, .sp_nc2

    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD (SC_SQ2), A
    LD A, (G_MODE)
    OR A
    JR NZ, .sp_hit
    PUSH BC
    LD A, (SC_SQ1)
    LD B, A
    LD A, (SC_SQ2)
    LD C, A
    LD A, B
    LD B, C
    CALL CAN_CONNECT_SHISEN
    POP BC
    JR Z, .sp_nc2
.sp_hit:
    LD A, (HINT_SQ1)
    CP $FF
    JR NZ, .sp_inc
    LD A, (SC_SQ1)
    LD (HINT_SQ1), A
    LD A, (SC_SQ2)
    LD (HINT_SQ2), A
.sp_inc:
    LD A, (G_PAIR_CNT)
    CP 99
    JR NC, .sp_nc2
    INC A
    LD (G_PAIR_CNT), A
.sp_nc2:
    INC C
    LD A, C
    CP 13
    JR C, .sp_c2
    INC B
    LD A, B
    CP 9
    JR NC, .sp_end2
    LD C, 1
    JR .sp_c2
.sp_end2:
    POP BC
.sp_nc1:
    INC C
    LD A, C
    CP 13
    JP NZ, .sp_c1
    INC B
    LD A, B
    CP 9
    JP NZ, .sp_r1
    RET

; ============================================================================
; Controls & Game Loop State Machine
; ============================================================================
SHN_CHECK_CTRL:
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .chk_m
    LD A, C
    OR A
    JR NZ, .chk_m
    LD A, 1
    CALL PLAY_SFX
    CALL SHN_NEW_DEAL
    RET
.chk_m:
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    JR Z, .chk_h
    LD A, C
    OR A
    JR NZ, .chk_h
    LD A, (G_MODE)
    XOR 1
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    ; Reconfigure VRAM mode cleanly for Tiled Shisen-sho vs 3D Bitmap Shanghai!
    LD A, (G_MODE)
    OR A
    JR NZ, .sw_shg
    CALL UPLOAD_TILED_VRAM
    JR .sw_go
.sw_shg:
    CALL SETUP_SHANGHAI_BITMAP_VRAM
.sw_go:
    CALL SHN_NEW_DEAL
    RET
.chk_h:
    LD A, (V_KEY_HINT)
    LD B, A
    LD A, (V_OLD_HINT)
    LD C, A
    LD A, B
    LD (V_OLD_HINT), A
    OR A
    JR Z, .chk_s
    LD A, C
    OR A
    JR NZ, .chk_s
    LD A, (G_STATE)
    OR A
    JR NZ, .chk_s
    LD A, (HINT_SQ1)
    CP $FF
    JR Z, .chk_s
    LD A, 1
    LD (HINT_ON), A
    LD A, 3
    CALL PLAY_SFX
    RET
.chk_s:
    LD A, (V_KEY_SHUF)
    LD B, A
    LD A, (V_OLD_SHUF)
    LD C, A
    LD A, B
    LD (V_OLD_SHUF), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_LEFT)
    CP 2
    RET C
    LD A, 3
    CALL PLAY_SFX
    CALL SHN_SHUFFLE_REMAINING
    RET

SHN_SHUFFLE_REMAINING:
    LD A, $FF
    LD (SEL_SQ), A
    XOR A
    LD (HINT_ON), A
    LD (G_STATE), A
    LD A, (G_MODE)
    OR A
    JR NZ, .shf_shg

    LD HL, RAM_DECK
    LD D, 0
    LD B, 1
.sc_r:
    LD C, 1
.sc_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    PUSH HL
    LD L, E
    LD H, RAM_L0 / 256
    LD A, (HL)
    POP HL
    OR A
    JR Z, .sc_nc
    LD (HL), A
    INC HL
    INC D
.sc_nc:
    INC C
    LD A, C
    CP 13
    JR NZ, .sc_c
    INC B
    LD A, B
    CP 9
    JR NZ, .sc_r

    LD B, D
    CALL SHUFFLE_DECK_B

    LD HL, RAM_DECK
    LD B, 1
.sp_r:
    LD C, 1
.sp_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    PUSH HL
    LD L, E
    LD H, RAM_L0 / 256
    LD A, (HL)
    POP HL
    OR A
    JR Z, .sp_n
    LD A, (HL)
    INC HL
    PUSH HL
    LD L, E
    LD H, RAM_L0 / 256
    LD (HL), A
    POP HL
.sp_n:
    INC C
    LD A, C
    CP 13
    JR NZ, .sp_c
    INC B
    LD A, B
    CP 9
    JR NZ, .sp_r
    JR .shf_fin

.shf_shg:
    LD HL, RAM_FREE_LS
    LD DE, RAM_FREE_LS + 1
    LD BC, 25
    LD (HL), 0
    LDIR
    LD D, 0
.sg_z:
    LD B, 1
.sg_r:
    LD C, 1
.sg_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD A, D
    ADD A, RAM_L0 / 256
    LD H, A
    LD A, (HL)
    OR A
    JR Z, .sg_nc
    LD (HL), $80
    LD L, A
    LD H, RAM_FREE_LS / 256
    INC (HL)
.sg_nc:
    INC C
    LD A, C
    CP 13
    JR NZ, .sg_c
    INC B
    LD A, B
    CP 9
    JR NZ, .sg_r
    INC D
    LD A, D
    CP 4
    JR C, .sg_z

    LD HL, RAM_DECK
    LD B, 1
    LD C, 0
.sg_d:
    PUSH HL
    LD L, B
    LD H, RAM_FREE_LS / 256
    LD A, (HL)
    POP HL
    SRL A
    JR Z, .sg_dn
.sg_dl:
    LD (HL), B
    INC HL
    INC C
    DEC A
    JR NZ, .sg_dl
.sg_dn:
    INC B
    LD A, B
    CP 25
    JR C, .sg_d

    LD A, C
    LD (DL_REM), A
    LD B, C
    CALL SHUFFLE_DECK_B
    CALL REVERSE_PEEL_DEAL

.shf_fin:
    CALL UPDATE_BOARD_CACHE
    CALL SCAN_ALL_PAIRS
    LD A, (G_PAIR_CNT)
    OR A
    JR NZ, .shf_r
    LD A, 3
    LD (G_STATE), A
.shf_r:
    CALL SHN_RENDER_FULL
    RET

SHN_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, SHN_ST_PLAY
    CP 1
    JP Z, SHN_ST_FLASH
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    CALL SHN_NEW_DEAL
    RET

SHN_ST_FLASH:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_FLASH_TMR
    DEC (HL)
    RET NZ
    CALL REMOVE_MATCHED_PAIR
    RET

SHN_ST_PLAY:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .has_d
    XOR A
    LD (V_REP_TMR), A
    JR .chk_act
.has_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_mv
    DEC A
    LD (V_REP_TMR), A
    JR .chk_act
.do_mv:
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    DEC A
    OR A
    JR NZ, .ml1
    LD A, 12
.ml1:
    LD (CUR_C), A
    JR .mv_ok
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    CP 13
    JR C, .mr1
    LD A, 1
.mr1:
    LD (CUR_C), A
    JR .mv_ok
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    DEC A
    OR A
    JR NZ, .mu1
    LD A, 8
.mu1:
    LD (CUR_R), A
    JR .mv_ok
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    CP 9
    JR C, .md1
    LD A, 1
.md1:
    LD (CUR_R), A
.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A

.chk_act:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, CUR_C
    OR (HL)
    LD E, A

    LD L, E
    LD H, RAM_FREE / 256
    LD A, (HL)
    OR A
    JR NZ, .ck_sel
    LD A, 2
    CALL PLAY_SFX
    RET

.ck_sel:
    LD A, (SEL_SQ)
    CP $FF
    JR NZ, .has_sel
    LD A, E
    LD (SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    RET

.has_sel:
    CP E
    JR NZ, .try_match
    LD A, $FF
    LD (SEL_SQ), A
    LD A, 6
    CALL PLAY_SFX
    RET

.try_match:
    LD D, A
    LD L, D
    LD H, RAM_TOP_ID / 256
    LD B, (HL)
    LD L, E
    LD A, (HL)
    CP B
    JR NZ, .switch_sel

    LD A, (G_MODE)
    OR A
    JR NZ, .do_shg_match

    PUSH DE
    LD A, D
    LD B, E
    CALL CAN_CONNECT_SHISEN
    POP DE
    JR Z, .no_path

    LD A, D
    LD (G_MATCH_A), A
    LD A, E
    LD (G_MATCH_B), A
    LD A, $FF
    LD (SEL_SQ), A
    XOR A
    LD (HINT_ON), A
    LD A, 1
    LD (G_STATE), A
    LD A, 14
    LD (G_FLASH_TMR), A
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_SHISEN_PATH_OVERLAY
    RET

.do_shg_match:
    LD A, D
    LD (G_MATCH_A), A
    LD A, E
    LD (G_MATCH_B), A
    LD A, $FF
    LD (SEL_SQ), A
    XOR A
    LD (HINT_ON), A
    LD A, 3
    CALL PLAY_SFX
    CALL REMOVE_MATCHED_PAIR
    RET

.switch_sel:
    LD A, E
    LD (SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    RET

.no_path:
    LD A, $FF
    LD (SEL_SQ), A
    LD A, 2
    CALL PLAY_SFX
    RET

REMOVE_MATCHED_PAIR:
    LD A, (G_MATCH_A)
    CALL REMOVE_ONE_TOP
    LD A, (G_MATCH_B)
    CALL REMOVE_ONE_TOP

    LD HL, (G_SCORE_LO)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE_LO), HL

    LD A, (G_LEFT)
    SUB 2
    LD (G_LEFT), A

    CALL UPDATE_BOARD_CACHE
    LD A, (G_LEFT)
    OR A
    JR NZ, .rm_scan
    LD A, 2
    LD (G_STATE), A
    XOR A
    LD (G_PAIR_CNT), A
    LD A, 4
    CALL PLAY_SFX
    CALL SHN_RENDER_FULL
    RET
.rm_scan:
    CALL SCAN_ALL_PAIRS
    LD A, (G_PAIR_CNT)
    OR A
    JR NZ, .rm_ok
    LD A, 3
    LD (G_STATE), A
    LD A, 2
    CALL PLAY_SFX
    CALL SHN_RENDER_FULL
    RET
.rm_ok:
    XOR A
    LD (G_STATE), A
    CALL SHN_RENDER_FULL
    RET

REMOVE_ONE_TOP:
    LD L, A
    LD H, RAM_TOP_Z / 256
    LD A, (HL)
    CP $FF
    RET Z
    ADD A, RAM_L0 / 256
    LD H, A
    LD (HL), 0
    RET

; ============================================================================
; Shisen-sho Seamless Yellow Path Renderer (Tiled Mode)
; ============================================================================
DRAW_SHISEN_PATH_OVERLAY:
    LD A, (PF_R1)
    LD B, A
    LD A, (PF_C1)
    LD C, A
    LD A, (PF_BR_R1)
    LD D, A
    LD A, (PF_BR_C1)
    LD E, A
    CALL DRAW_PATH_SEG

    LD A, (PF_BR_R1)
    LD B, A
    LD A, (PF_BR_C1)
    LD C, A
    LD A, (PF_BR_R2)
    LD D, A
    LD A, (PF_BR_C2)
    LD E, A
    CALL DRAW_PATH_SEG

    LD A, (PF_BR_R2)
    LD B, A
    LD A, (PF_BR_C2)
    LD C, A
    LD A, (PF_R2)
    LD D, A
    LD A, (PF_C2)
    LD E, A
    CALL DRAW_PATH_SEG

    LD A, (PF_BR_R1)
    LD B, A
    LD A, (PF_BR_C1)
    LD C, A
    LD A, (PF_R1)
    LD (TMP_2), A
    LD A, (PF_C1)
    LD (TMP_3), A
    LD A, (PF_BR_R2)
    LD (TMP_4), A
    LD A, (PF_BR_C2)
    LD (TMP_5), A
    CALL PLOT_CORNER_BEND

    LD A, (PF_BR_R2)
    LD B, A
    LD A, (PF_BR_C2)
    LD C, A
    LD A, (PF_BR_R1)
    LD (TMP_2), A
    LD A, (PF_BR_C1)
    LD (TMP_3), A
    LD A, (PF_R2)
    LD (TMP_4), A
    LD A, (PF_C2)
    LD (TMP_5), A
    CALL PLOT_CORNER_BEND

    LD A, (PF_R1)
    LD B, A
    LD A, (PF_C1)
    LD C, A
    LD A, 202
    CALL PLOT_2X2_PATH_TILE
    LD A, (PF_R2)
    LD B, A
    LD A, (PF_C2)
    LD C, A
    LD A, 202
    CALL PLOT_2X2_PATH_TILE

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

DRAW_PATH_SEG:
    LD A, B
    CP D
    JR NZ, .dps_v
    LD A, C
    CP E
    RET Z
    JR C, .dh1
    LD C, E
    LD E, A
.dh1:
    INC C
    LD A, C
    CP E
    RET NC
    LD (TMP_0), A
.dh_l:
    PUSH BC
    PUSH DE
    LD C, A
    LD A, 196
    CALL PLOT_2X2_PATH_TILE
    POP DE
    POP BC
    LD A, (TMP_0)
    INC A
    CP E
    RET NC
    LD (TMP_0), A
    JR .dh_l

.dps_v:
    LD A, B
    CP D
    RET Z
    JR C, .dv1
    LD B, D
    LD D, A
.dv1:
    INC B
    LD A, B
    CP D
    RET NC
    LD (TMP_0), A
.dv_l:
    PUSH BC
    PUSH DE
    LD B, A
    LD A, 197
    CALL PLOT_2X2_PATH_TILE
    POP DE
    POP BC
    LD A, (TMP_0)
    INC A
    CP D
    RET NC
    LD (TMP_0), A
    JR .dv_l

PLOT_CORNER_BEND:
    LD D, 0
    LD A, (TMP_2)
    LD E, A
    LD A, (TMP_3)
    CALL .dir_bit
    LD A, (TMP_4)
    LD E, A
    LD A, (TMP_5)
    CALL .dir_bit
    LD A, D
    AND $03
    RET Z
    LD A, D
    AND $0C
    RET Z
    LD A, B
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, A
    ADD A, 2
    LD E, A
    LD A, D
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD D, A
    LD A, D
    CP $0A
    LD E, 198
    JR Z, .pc_w
    CP $06
    LD E, 199
    JR Z, .pc_w
    CP $09
    LD E, 200
    JR Z, .pc_w
    LD E, 201
.pc_w:
    LD (HL), E
    BIT 3, D
    JR Z, .pc_d
    INC HL
    LD (HL), 196
    DEC HL
.pc_d:
    BIT 1, D
    RET Z
    LD DE, 32
    ADD HL, DE
    LD (HL), 197
    RET
.dir_bit:
    CP C
    JR Z, .db_v
    JR C, .db_l
    SET 3, D
    RET
.db_l:
    SET 2, D
    RET
.db_v:
    LD A, E
    CP B
    RET Z
    JR C, .db_u
    SET 1, D
    RET
.db_u:
    SET 0, D
    RET

PLOT_2X2_PATH_TILE:
    LD (TMP_1), A
    LD A, B
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, A
    ADD A, 2
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE

    LD A, (TMP_1)
    CP 196
    JR NZ, .pp_v
    LD (HL), 196
    INC HL
    LD (HL), 196
    RET
.pp_v:
    CP 197
    JR NZ, .pp_st
    LD (HL), 197
    LD DE, 32
    ADD HL, DE
    LD (HL), 197
    RET
.pp_st:
    LD (HL), 202
    INC HL
    LD (HL), 202
    LD DE, 31
    ADD HL, DE
    LD (HL), 202
    INC HL
    LD (HL), 202
    RET

; ============================================================================
; Render Dispatcher: Tiled (Shisen-sho) vs 3D Pixel-Shifted Bitmap (Shanghai!)
; ============================================================================
SHN_RENDER_FULL:
    LD A, (G_MODE)
    OR A
    JP NZ, SHG_RENDER_3D_BITMAP

    ; --- MODE 0: SHISEN-SHO (Fast Tiled Mode) ---
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 192
    LDIR

    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 31
    LD (HL), 193
    LDIR
    LD HL, RAM_PNT + 23*32
    LD DE, RAM_PNT + 23*32 + 1
    LD BC, 31
    LD (HL), 193
    LDIR

    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 194
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 195
    LDIR

    LD HL, STR_GUIDE
    LD DE, RAM_PNT + 23*32
    CALL DRAW_HUD_STR_PNT

    LD B, 1
.rf_r:
    LD C, 1
.rf_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_TOP_ID / 256
    LD A, (HL)
    OR A
    JR Z, .rf_nc
    DEC A
    ADD A, A
    ADD A, A
    LD (TMP_1), A
    LD A, B
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, A
    ADD A, 2
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE

    LD A, (TMP_1)
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
.rf_nc:
    INC C
    LD A, C
    CP 13
    JR NZ, .rf_c
    INC B
    LD A, B
    CP 9
    JR NZ, .rf_r

    CALL FORMAT_TOP_HUD_ROW
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; MODE 1: SHANGHAI TRUE 3D PIXEL-SHIFTED BITMAP COMPOSITOR (MSX1 SCREEN 2!)
; Composites all 12 columns (c=1..12) back-to-front (z=0..3, r=1..8) with:
;   - Vertical 3D elevation: y = r*16 - z*3 (0, -3, -6, -9 pixels!)
;   - Horizontal alignment: dx = 0 (ZERO TMS9918A color clash!)
;   - 17px-tall tiles with 2-tone beveled 3D Bamboo Front Walls + 1px Black cast shadow:
;       Layer 0 (1F Base): Light Green ($31) / Med Green ($21)
;       Layer 1 (2F Mid):  Cyan ($71)        / Dark Blue ($41)
;       Layer 2 (3F High): Light Yel ($B1)   / Gold ($A1)
;       Layer 3 (4F Peak): Light Red ($91)   / Dark Red ($61)
; ============================================================================
LAYER_WALL_TOP:
    DB $31, $71, $B1, $91
LAYER_WALL_BOT:
    DB $21, $41, $A1, $61

SHG_RENDER_3D_BITMAP:
    LD A, 1             ; col = 1..12
.s3_col:
    LD (BM_COL), A
    CALL SHG_COMPOSITE_ONE_COL
    LD A, (BM_COL)
    INC A
    CP 13
    JR C, .s3_col

    CALL SHN_UPDATE_HUD_BAR
    RET

; Composite 16px-wide x 160px-tall strip for board col BM_COL (1..12) and blit to VRAM!
SHG_COMPOSITE_ONE_COL:
    ; 1) Clear 4 strip arrays (y = 0..159) to Dark-Green felt mat!
    LD B, 160
    LD E, 0             ; y = 0..159
.cl_s:
    LD A, E
    AND 7
    CP 3
    LD A, 0
    JR NZ, .cl_p
    LD A, $10           ; subtle mat weave dot
.cl_p:
    LD L, E
    LD H, STRIP_PGT_L / 256
    LD (HL), A
    LD H, STRIP_PGT_R / 256
    LD (HL), A
    LD A, $2C           ; Green dot on Dark Green mat
    LD H, STRIP_PCT_L / 256
    LD (HL), A
    LD H, STRIP_PCT_R / 256
    LD (HL), A
    INC E
    DJNZ .cl_s

    ; 2) Painter's Algorithm: z = 0..3, r = 1..8 (back-to-front & top-to-bottom!)
    XOR A
    LD (BM_Z), A
.pl_z:
    ; Fetch 2-tone beveled wall colors (top highlight & bottom shade) for layer BM_Z
    LD E, A
    LD D, 0
    LD HL, LAYER_WALL_TOP
    ADD HL, DE
    LD A, (HL)
    LD (BM_WALL), A
    LD HL, LAYER_WALL_BOT
    ADD HL, DE
    LD A, (HL)
    LD (BM_WALL2), A

    LD A, 1
    LD (BM_R), A
.pl_r:
    ; Read tile ID at RAM_Lz[r*16 + BM_COL]
    LD A, (BM_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, BM_COL
    OR (HL)
    LD E, A             ; E = sq
    LD A, (BM_Z)
    ADD A, RAM_L0 / 256
    LD H, A
    LD L, E
    LD A, (HL)
    OR A
    JP Z, .pl_nr        ; empty on this layer

    ; Tile ID A (1..24) -> base tile = (A - 1) * 4
    DEC A
    ADD A, A
    ADD A, A
    LD D, A             ; D = 0..92 (White bank)
    ; Is this exact (z, sq) FREE? (Only if z == RAM_TOP_Z[sq] AND RAM_FREE[sq] == 1!)
    LD L, E
    LD H, RAM_TOP_Z / 256
    LD A, (BM_Z)
    CP (HL)
    JR NZ, .pl_lk       ; covered by a higher layer -> Shaded Gray!
    LD H, RAM_FREE / 256
    LD A, (HL)
    OR A
    JR NZ, .pl_fr       ; FREE -> Bright Ivory White!
.pl_lk:
    LD A, D
    ADD A, 96           ; Shaded Gray bank (96..188)!
    LD D, A
.pl_fr:
    LD A, D
    LD (BM_BASE), A

    ; Compute strip start scanline: y0 = BM_R*16 - BM_Z*3
    ; Wait: BM_R=1 -> 16; BM_R=8 -> 128; BM_Z=3 -> -9! Always in [7..128] (safe inside 0..159)!
    LD A, (BM_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD B, A             ; r*16
    LD A, (BM_Z)
    LD C, A
    ADD A, A
    ADD A, C            ; z*3
    LD C, A
    LD A, B
    SUB C               ; y0 = r*16 - z*3
    LD (BM_Y0), A

    ; Stamp top 8 scanlines (dy=0..7): TL (BM_BASE+0) -> L, TR (BM_BASE+1) -> R
    LD A, (BM_Y0)
    LD E, A
    LD A, (BM_BASE)
    CALL STAMP_8_TO_L
    LD A, (BM_Y0)
    LD E, A
    LD A, (BM_BASE)
    INC A
    CALL STAMP_8_TO_R

    ; Stamp middle 5 scanlines (dy=8..12): bottom half of Mahjong face (rows 0..4 of BL & BR)!
    LD A, (BM_Y0)
    ADD A, 8
    LD E, A
    LD A, (BM_BASE)
    ADD A, 2
    CALL STAMP_5_TO_L
    LD A, (BM_Y0)
    ADD A, 8
    LD E, A
    LD A, (BM_BASE)
    ADD A, 3
    CALL STAMP_5_TO_R

    ; Stamp 3D Bottom Rim + 2px Color-Coded Bamboo Front Wall + 1px Black Cast Shadow (dy=13..16)!
    LD A, (BM_Y0)
    ADD A, 13
    LD L, A
    ; dy=13: crisp 1px Black face-bottom outline ($FF on $11)
    LD H, STRIP_PGT_L / 256
    LD (HL), $FF
    LD H, STRIP_PGT_R / 256
    LD (HL), $FF
    LD H, STRIP_PCT_L / 256
    LD (HL), $11
    LD H, STRIP_PCT_R / 256
    LD (HL), $11

    ; dy=14: 1px lit top bevel of 3D Bamboo Front Wall (Color=BM_WALL)
    INC L
    LD A, (BM_WALL)
    LD D, A
    LD H, STRIP_PGT_L / 256
    LD (HL), $7F
    LD H, STRIP_PGT_R / 256
    LD (HL), $FE
    LD H, STRIP_PCT_L / 256
    LD (HL), D
    LD H, STRIP_PCT_R / 256
    LD (HL), D

    ; dy=15: 1px shaded bottom half of 3D Bamboo Front Wall (Color=BM_WALL2)
    INC L
    LD A, (BM_WALL2)
    LD D, A
    LD H, STRIP_PGT_L / 256
    LD (HL), $7F
    LD H, STRIP_PGT_R / 256
    LD (HL), $FE
    LD H, STRIP_PCT_L / 256
    LD (HL), D
    LD H, STRIP_PCT_R / 256
    LD (HL), D

    ; dy=16: 1px solid Black cast shadow below the bamboo wall!
    INC L
    LD H, STRIP_PGT_L / 256
    LD (HL), $FF
    LD H, STRIP_PGT_R / 256
    LD (HL), $FF
    LD H, STRIP_PCT_L / 256
    LD (HL), $11
    LD H, STRIP_PCT_R / 256
    LD (HL), $11

.pl_nr:
    LD A, (BM_R)
    INC A
    LD (BM_R), A
    CP 9
    JP C, .pl_r

    LD A, (BM_Z)
    INC A
    LD (BM_Z), A
    CP 4
    JP C, .pl_z

    ; 3) Blit Strip (y = 0..159 -> screen rows 2..21) to SCREEN 2 VRAM!
    ; Screen tile column left = 2 + BM_COL*2 (4..26)
    LD A, (BM_COL)
    ADD A, A
    ADD A, 2
    LD (TMP_2), A       ; screen col_L (4..26)

    LD B, 2             ; srow = 2..21 (20 tile rows!)
    XOR A               ; strip_y = 0, 8, 16, ..., 152
    LD (TMP_3), A
.bl_r:
    PUSH BC
    ; bank = B >> 3 (0, 1, 2); row_in_bank = B & 7
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 3
    ADD A, A
    ADD A, A
    ADD A, A            ; bank * 8 -> high byte of bank*$0800!
    LD D, A             ; D = bank * 8 ($00, $08, $10)

    LD A, B
    AND 7               ; row_in_bank (0..7)
    ; tile_idx = row_in_bank*32 + col_L -> vram_off = tile_idx * 8 = row_in_bank*256 + col_L*8!
    ADD A, D            ; H = bank*8 + row_in_bank! (SO CLEAN: 1 tile row = 256 bytes!!)
    LD H, A
    LD A, (TMP_2)       ; col_L (0..31)
    ADD A, A
    ADD A, A
    ADD A, A            ; col_L * 8 (0..248, fits in 1 byte L!)
    LD L, A             ; HL = exact VRAM PGT address for (srow, col_L)!!

    DI
    ; Blit 8B STRIP_PGT_L + 8B STRIP_PGT_R (16 consecutive VRAM bytes!)
    PUSH HL
    CALL VDP_SET_WR
    LD A, (TMP_3)
    LD L, A
    LD H, STRIP_PGT_L / 256
    LD C, VDP_DATA
    LD B, 8
    OTIR
    LD A, (TMP_3)
    LD L, A
    LD H, STRIP_PGT_R / 256
    LD B, 8
    OTIR
    POP HL

    ; Blit 8B STRIP_PCT_L + 8B STRIP_PCT_R (at HL + $2000!)
    LD DE, $2000
    ADD HL, DE
    CALL VDP_SET_WR
    LD A, (TMP_3)
    LD L, A
    LD H, STRIP_PCT_L / 256
    LD C, VDP_DATA
    LD B, 8
    OTIR
    LD A, (TMP_3)
    LD L, A
    LD H, STRIP_PCT_R / 256
    LD B, 8
    OTIR
    EI

    LD A, (TMP_3)
    ADD A, 8
    LD (TMP_3), A
    POP BC
    INC B
    LD A, B
    CP 22
    JR C, .bl_r
    RET

; Copy 8 scanlines of tile A into STRIP_PGT_L/PCT_L at strip y=E
STAMP_8_TO_L:
    LD B, 8
    LD C, STRIP_PGT_L / 256
    JR STAMP_N_CORE
STAMP_8_TO_R:
    LD B, 8
    LD C, STRIP_PGT_R / 256
    JR STAMP_N_CORE
STAMP_5_TO_L:
    LD B, 5
    LD C, STRIP_PGT_L / 256
    JR STAMP_N_CORE
STAMP_5_TO_R:
    LD B, 5
    LD C, STRIP_PGT_R / 256
; Core: copy B bytes of tile A PGT -> page C (at y=E) & PCT -> page C+2 (at y=E)
STAMP_N_CORE:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL          ; HL = A * 8
    PUSH HL
    PUSH BC
    PUSH DE
    LD DE, DATA_PGT
    ADD HL, DE
    POP DE
    ; Copy B bytes (HL) -> (C, E)
    LD D, C
.sn1:
    LD A, (HL)
    LD (DE), A
    INC HL
    INC E
    DJNZ .sn1
    POP BC
    POP HL
    ; Now copy B bytes of PCT -> (C+2, orig_E)
    LD A, E
    SUB B               ; restore orig E!
    LD E, A
    LD A, C
    ADD A, 2            ; PCT strip page = PGT strip page + 2 ($D4/$D5)!
    LD D, A
    PUSH DE
    LD DE, DATA_PCT
    ADD HL, DE
    POP DE
.sn2:
    LD A, (HL)
    LD (DE), A
    INC HL
    INC E
    DJNZ .sn2
    RET

; ============================================================================
; Top Row 0 HUD Bar (works in BOTH Tiled Shisen-sho AND 3D Bitmap Shanghai!)
; ============================================================================
SHN_UPDATE_HUD_BAR:
    CALL FORMAT_TOP_HUD_ROW
    LD A, (G_MODE)
    OR A
    JR NZ, .hud_bm
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 32
    CALL VDP_LDIRVM
    EI
    RET
.hud_bm:
    ; Blit Row 0 tiles (RAM_PNT+0..31) as 8x8 bitmaps into Bank 0 cells 0..31!
    LD IX, RAM_PNT
    LD HL, VRAM_PGT0
    LD B, 32
.hb_l:
    PUSH BC
    PUSH HL
    LD A, (IX+0)
    INC IX
    CALL BLIT_TILE_TO_VRAM_CELL
    POP HL
    LD DE, 8
    ADD HL, DE
    POP BC
    DJNZ .hb_l
    RET

FORMAT_TOP_HUD_ROW:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 31
    LD (HL), 193
    LDIR

    LD A, (G_STATE)
    CP 2
    JR NZ, .fh_dl
    LD HL, STR_CLEAR
    LD DE, RAM_PNT
    CALL DRAW_HUD_STR_PNT
    RET
.fh_dl:
    CP 3
    JR NZ, .fh_pl
    LD HL, STR_DEAD
    LD DE, RAM_PNT
    CALL DRAW_HUD_STR_PNT
    RET
.fh_pl:
    LD A, (G_MODE)
    OR A
    LD HL, STR_SHISEN
    JR Z, .fh_t
    LD HL, STR_SHANGH
.fh_t:
    LD DE, RAM_PNT
    CALL DRAW_HUD_STR_PNT

    LD HL, STR_LFT
    LD DE, RAM_PNT + 7
    CALL DRAW_HUD_STR_PNT
    LD A, (G_LEFT)
    LD DE, RAM_PNT + 11
    CALL DRAW_DEC3_PNT

    LD HL, STR_PR
    LD DE, RAM_PNT + 15
    CALL DRAW_HUD_STR_PNT
    LD A, (G_PAIR_CNT)
    LD DE, RAM_PNT + 18
    CALL DRAW_DEC2_PNT

    LD A, (G_MODE)
    OR A
    JR NZ, .fh_shg

    LD HL, STR_SCR
    LD DE, RAM_PNT + 21
    CALL DRAW_HUD_STR_PNT
    LD HL, (G_SCORE_LO)
    LD DE, RAM_PNT + 25
    CALL DRAW_DEC4_HL_PNT
    RET

.fh_shg:
    LD HL, STR_LYR
    LD DE, RAM_PNT + 21
    CALL DRAW_HUD_STR_PNT
    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, CUR_C
    OR (HL)
    LD L, A
    LD H, RAM_TOP_Z / 256
    LD A, (HL)
    CP $FF
    JR NZ, .fh_lv
    LD A, 204
    LD (RAM_PNT + 25), A
    RET
.fh_lv:
    INC A
    ADD A, 208
    LD (RAM_PNT + 25), A
    LD H, RAM_FREE / 256
    LD A, (HL)
    OR A
    LD HL, STR_LOCK
    JR Z, .fh_st
    LD HL, STR_FREE
.fh_st:
    LD DE, RAM_PNT + 27
    CALL DRAW_HUD_STR_PNT
    RET

DRAW_HUD_STR_PNT:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    CP ' '
    JR NZ, .c1
    LD A, 193
    JR .cp
.c1: CP ':'
    JR NZ, .c2
    LD A, 203
    JR .cp
.c2: CP '-'
    JR NZ, .c3
    LD A, 204
    JR .cp
.c3: CP '/'
    JR NZ, .c4
    LD A, 205
    JR .cp
.c4: CP '!'
    JR NZ, .c5
    LD A, 206
    JR .cp
.c5: CP '['
    JR NZ, .c6
    LD A, 244
    JR .cp
.c6: CP ']'
    JR NZ, .c7
    LD A, 245
    JR .cp
.c7: CP 'A'
    JR C, .cd
    SUB 'A'
    ADD A, 218
    JR .cp
.cd:
    SUB '0'
    ADD A, 208
.cp:
    LD (DE), A
    INC DE
    JR DRAW_HUD_STR_PNT

DRAW_DEC2_PNT:
    LD B, 0
.d2t: CP 10
    JR C, .d2o
    SUB 10
    INC B
    JR .d2t
.d2o:
    LD C, A
    LD A, B
    ADD A, 208
    LD (DE), A
    INC DE
    LD A, C
    ADD A, 208
    LD (DE), A
    INC DE
    RET

DRAW_DEC3_PNT:
    LD B, 0
.d3h: CP 100
    JR C, .d3t
    SUB 100
    INC B
    JR .d3h
.d3t:
    LD C, A
    LD A, B
    ADD A, 208
    LD (DE), A
    INC DE
    LD A, C
    JP DRAW_DEC2_PNT

DRAW_DEC4_HL_PNT:
    LD BC, 1000
    CALL .d4_dig
    LD BC, 100
    CALL .d4_dig
    LD BC, 10
    CALL .d4_dig
    LD A, L
    ADD A, 208
    LD (DE), A
    INC DE
    RET
.d4_dig:
    LD A, 208
.d4l:
    OR A
    SBC HL, BC
    JR C, .d4r
    INC A
    JR .d4l
.d4r:
    ADD HL, BC
    LD (DE), A
    INC DE
    RET

; ============================================================================
; Build SAT: 3D-Elevated Cursor + Selected Frame + Hint Brackets!
; In Shanghai mode, every sprite box dynamically elevates UP by -(z*3) pixels!
; ============================================================================
SHN_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JP NC, .sat_end

    ; 1) 16x16 Cursor (0..3) at (CUR_R, CUR_C) with 3D elevation -(z*3)!
    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD B, A
    LD A, (CUR_C)
    OR B
    LD B, A             ; B = cur_sq
    CALL CALC_SQ_XY_3D  ; -> D=x, E=y (elevated in Shanghai!)
    LD A, (V_FRAME)
    AND 16
    LD C, $07
    JR Z, .sc1
    LD C, $0D
.sc1:
    CALL EMIT_16X16_BOX_0

    ; 2) Selected Tile Frame (4..7 in Bright Red $08)
    LD A, (SEL_SQ)
    CP $FF
    JR Z, .sat_hint
    LD B, A
    LD C, $08
    CALL EMIT_SQ_BOX_4

.sat_hint:
    ; 3) Hint Pair Brackets (pulsing Bright Yellow $0B)
    LD A, (HINT_ON)
    OR A
    JR Z, .sat_end
    LD A, (V_FRAME)
    AND 8
    JR Z, .sat_end
    LD A, (HINT_SQ1)
    CP $FF
    JR Z, .sat_end
    LD B, A
    LD C, $0B
    CALL EMIT_SQ_BOX_4
    LD A, (HINT_SQ2)
    LD B, A
    LD C, $0B
    CALL EMIT_SQ_BOX_4

.sat_end:
    LD (HL), $D0
    RET

; Compute screen (D=x, E=y) for sq B, elevating y by -(z*3) in Shanghai mode! (Preserves HL!)
CALC_SQ_XY_3D:
    LD A, B
    AND $0F
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 16
    LD D, A             ; x = 16 + c*16
    LD A, B
    AND $F0
    ADD A, 16
    LD E, A             ; base y = 16 + r*16
    LD A, (G_MODE)
    OR A
    RET Z
    ; Look up z = RAM_TOP_Z[B] (0..3, or $FF -> 0)
    PUSH HL
    LD L, B
    LD H, RAM_TOP_Z / 256
    LD A, (HL)
    POP HL
    CP $FF
    RET Z
    ; E = E - z*3
    LD C, A
    ADD A, A
    ADD A, C
    LD C, A
    LD A, E
    SUB C
    LD E, A
    RET

EMIT_16X16_BOX_0:
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    RET

EMIT_SQ_BOX_4:
    PUSH BC
    CALL CALC_SQ_XY_3D  ; -> D=x, E=y (elevated in Shanghai!)
    POP BC
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), C
    INC HL
    RET

SHN_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 64
    OTIR
    RET

; ============================================================================
; Input, PSG SFX, RNG, VDP & Slot Mapper
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A
    LD (V_KEY_HINT), A
    LD (V_KEY_SHUF), A

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
.nx:
    BIT 0, B
    JR NZ, .nsf
    LD A, 1
    LD (V_KEY_SHUF), A
.nsf:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    BIT 2, B
    JR NZ, .nmd
    LD A, 1
    LD (V_KEY_MODE), A
.nmd:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 5, B
    JR NZ, .nhd
    LD A, 1
    LD (V_KEY_HINT), A
.nhd:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

SHN_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    LD A, 4
    LD E, $B8
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, (SFX_TMR)
    CP 3
    LD E, $24
    JR NC, .s3o
    LD E, $1A
.s3o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $18
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $20
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

PSG_OUT:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    JR Z, .stw
    LD A, 7
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

NEXT_RNG:
    LD A, (V_RNG)
    OR A
    JR NZ, .r1
    LD A, $A7
.r1:
    SRL A
    JR NC, .r2
    XOR $B8
.r2:
    LD (V_RNG), A
    LD HL, V_RNG2
    ADD A, (HL)
    ADD A, 17
    LD (HL), A
    RET

MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD HL, EXPTBL
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    BIT 7, C
    JR Z, .de
    LD HL, SLTTBL
    LD A, C
    AND $03
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    AND $0C
    OR C
    LD C, A
.de:
    LD A, C
    LD H, $80
    CALL ENASLT
    RET

VDP_WR_REG:
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

VDP_SET_WR:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    OR $40
    OUT (VDP_CTRL), A
    RET

VDP_LDIRVM:
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
.lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

STR_SHISEN: DB "SHISEN", 0
STR_SHANGH: DB "SHANGH", 0
STR_LFT:    DB "LFT:", 0
STR_PR:     DB "PR:", 0
STR_SCR:    DB "SCR:", 0
STR_LYR:    DB "LYR:", 0
STR_FREE:   DB "FREE", 0
STR_LOCK:   DB "LOCK", 0
STR_CLEAR:  DB "CLEAR! ALL 96 TILES! [R]NEW DEAL", 0
STR_DEAD:   DB "NO PAIR! [S]SHUFFLE OR [R]NEW   ", 0
STR_GUIDE:  DB "SP:SEL H:HINT S:SHUF M:MOD R:NEW", 0

    ORG $6000
DATA_SGT:
    INCBIN "build/shisen_assets/shisen_sgt.bin"
    ORG $6200
DATA_PGT:
    INCBIN "build/shisen_assets/shisen_pgt.bin"
    ORG $6A00
DATA_PCT:
    INCBIN "build/shisen_assets/shisen_pct.bin"
"""

def build_shisen():
    src = make_shisen_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_shisen.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_shisen.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_shisen.rom (Rev 2 — 3D Bitmap Shanghai!): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_shisen()
