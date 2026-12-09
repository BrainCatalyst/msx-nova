#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#17) — CONNECT 4 (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Iconic 7x6 Vertical Gravity Four-in-a-Row on TMS9918A SCREEN 2 (32KB Flat ROM):
  - Standing Royal-Blue Molded Plastic 7x6 Rack with 16x16 (2x2 tile) circular window cutouts, glossy
    Red & Bright Yellow checker discs, Sparkling White-Star Victory 4-in-a-Row highlight discs,
    floating Drop Staging Track above the rack, and flared blue stand legs — ZERO color clash!
  - Smooth Gravity Drop Animation with tactile plastic CLACK! PSG SFX + Blinking Landing Slot
    Target Brackets showing the exact row where your disc will land!
  - Dual Controls: [L/R] + [SPACE] OR instant direct keyboard [1]..[7] column drop!
  - Smart Tactical CPU AI ([M] toggles SMART vs EASY): Immediate 1-Move Win, Immediate Threat Block,
    Anti-Blunder Lookahead (never gifts an upward winning slot!), 4-Axis Line Building & Center Control!
  - Series Scoreboard (YOU / CPU / DRAWS), 42-Disc Counter & 60-Col Proportional Slim Font HUD!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_connect4_z80():
    return """; PJ06 #9-17 CONNECT 4 — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; 7x6 Board (48B at $C000, sq = r*8 + c, r=0..5 [top..bottom], c=0..6):
;   0   = Empty
;   1   = Player Red Disc
;   2   = CPU Yellow Disc
;   $81 = Winning Red 4-in-a-Row!
;   $82 = Winning Yellow 4-in-a-Row!
RAM_BOARD   EQU $C000   ; 48B Connect 4 Rack

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_ACT   EQU $D005
V_KEY_NUM   EQU $D006   ; 0=none, 1..7 direct column drop!
V_KEY_MODE  EQU $D007   ; M key (SMART vs EASY AI)
V_KEY_RST   EQU $D008   ; R key (New Match)
V_OLD_ACT   EQU $D009
V_OLD_NUM   EQU $D00A
V_OLD_MODE  EQU $D00B
V_OLD_RST   EQU $D00C
V_REP_TMR   EQU $D00D

; Game State: 0=PLAYER_TURN, 1=FALL_ANIM, 2=CPU_WAIT, 3=GAME_OVER
G_STATE     EQU $D010
G_AI_LV     EQU $D011   ; 1=SMART, 0=EASY
G_CUR_COL   EQU $D012   ; 0..6 hovered column
G_TURN      EQU $D013   ; Turn counter (1..42)
G_DISCS     EQU $D014   ; Total discs dropped (0..42)
G_WINS_P    EQU $D015   ; Series wins Player (0..99)
G_WINS_C    EQU $D016   ; Series wins CPU (0..99)
G_DRAWS     EQU $D017   ; Series draws (0..99)
G_WIN_SIDE  EQU $D018   ; 1=Red Win, 2=Yellow Win, 3=Draw
G_CPU_TMR   EQU $D019   ; CPU think beat timer
G_BANNER    EQU $D01A   ; 0=your_turn, 1=dropping, 2=cpu_turn, 3=col_full, 4=win_p, 5=win_c, 6=draw
G_LAST_SIDE EQU $D01B   ; 0=none, 1=Red, 2=Yellow
G_LAST_COL  EQU $D01C   ; 0..6
G_LAST_ROW  EQU $D01D   ; 0..5

; Gravity Fall Animation State
FALL_COL    EQU $D020
FALL_DST_R  EQU $D021
FALL_CUR_R  EQU $D022   ; $FF when not falling
FALL_PIECE  EQU $D023   ; 1=Red, 2=Yellow
FALL_TMR    EQU $D024

; Win Check & AI Scratch
CW_R        EQU $D026
CW_C        EQU $D027
CW_PIECE    EQU $D028
CW_MARK     EQU $D029
CW_DR       EQU $D02A
CW_DC       EQU $D02B
CW_POS      EQU $D02C
CW_NEG      EQU $D02D
AI_BEST_SC  EQU $D02E
AI_BEST_COL EQU $D02F
AI_CAND_C   EQU $D030
AI_CAND_R   EQU $D031
TMP_0       EQU $D032
TMP_1       EQU $D033
TMP_2       EQU $D034
TMP_3       EQU $D035
SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F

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

    ; Upload 48 Connect 4 BG tiles (384B) to Bank 0, 1, 2 (tiles 128..255 FREE in ALL 3 banks!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    XOR A
    LD (G_WINS_P), A
    LD (G_WINS_C), A
    LD (G_DRAWS), A
    LD A, 1
    LD (G_AI_LV), A         ; Default = SMART AI
    LD A, $47
    LD (V_RNG), A
    LD A, $B5
    LD (V_RNG2), A

    CALL C4_INIT_STATIC_SLIM
    CALL C4_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL C4_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL C4_CHECK_SYS_KEYS
    CALL C4_TICK_STATE
    CALL C4_BUILD_SAT
    CALL C4_PSG_UPDATE
    JP MAIN_LOOP

; 4 Win-Check Axes: 0=H(0,1), 1=V(1,0), 2=Diag\(1,1), 3=Diag/(1,-1)
AXIS_DR:  DB $00, $01, $01, $01
AXIS_DC:  DB $01, $00, $01, $FF
COL_WGT:  DB 0, 4, 9, 15, 9, 4, 0

; ============================================================================
; Pre-render Static 60-Col Slim Font Sidebar & Bottom Control Guide
; ============================================================================
C4_INIT_STATIC_SLIM:
    ; Bank 0 Right Sidebar (11 tiles = 88B each, rows 2..7 -> tiles 128..193)
    LD HL, STR_SB_0
    LD DE, VRAM_PGT0 + 128*8
    LD BC, 88
    LD A, $B1               ; Yellow: CONNECT 4:
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_1
    LD DE, VRAM_PGT0 + 139*8
    LD BC, 88
    LD A, $F1               ; White: DROP DISCS INTO
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_2
    LD DE, VRAM_PGT0 + 150*8
    LD BC, 88
    LD A, $F1               ; White: 7X6 RACK TO WIN!
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_3
    LD DE, VRAM_PGT0 + 161*8
    LD BC, 88
    LD A, $71               ; Cyan: 4 IN A ROW:
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_4
    LD DE, VRAM_PGT0 + 172*8
    LD BC, 88
    LD A, $31               ; Green: HORIZ / VERT /
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_5
    LD DE, VRAM_PGT0 + 183*8
    LD BC, 88
    LD A, $31               ; Green: OR DIAGONAL!
    CALL SLIM_PUT_LABEL

    ; Bank 1 Static Headers: Row 8 (128..138) "SERIES SCORE:" & Row 14 (194..204) "STATUS:"
    LD HL, STR_SB_6
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 88
    LD A, $B1
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_7
    LD DE, VRAM_PGT1 + 194*8
    LD BC, 88
    LD A, $B1
    CALL SLIM_PUT_LABEL

    ; Bank 2 Row 23 (tiles 224..255): Static Control Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    RET

SLIM_PUT_LABEL:
    PUSH AF
    PUSH BC
    PUSH DE
    PUSH HL
    CALL SLIM_CLEAR_ROW
    POP HL
    LD B, 2
    CALL SLIM_DRAW_STR
    POP DE
    POP BC
    POP AF
    JP SLIM_UPLOAD_N

; ============================================================================
; New Connect 4 Match Init
; ============================================================================
C4_NEW_GAME:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 47
    LD (HL), 0
    LDIR

    XOR A
    LD (G_STATE), A         ; 0 = PLAYER_TURN
    LD (G_DISCS), A
    LD (G_WIN_SIDE), A
    LD (G_BANNER), A
    LD (G_LAST_SIDE), A
    LD A, 1
    LD (G_TURN), A
    LD A, 3                 ; Start centered on Column #4 (classic optimal opening!)
    LD (G_CUR_COL), A
    LD A, $FF
    LD (FALL_CUR_R), A

    CALL C4_RENDER_FULL
    RET

; Find lowest empty row (5..0) in column A (0..6) -> returns A = 0..5, or $FF if full!
FIND_DROP_ROW:
    LD C, A                 ; col 0..6
    LD B, 5                 ; row 5 down to 0
.fd_l:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .fd_ok
    LD A, B
    OR A
    JR Z, .fd_fl
    DEC B
    JR .fd_l
.fd_ok:
    LD A, B
    RET
.fd_fl:
    LD A, $FF
    RET

; ============================================================================
; 4-Axis Connect-4 Win Checker & Highlighter!
;   Input: CW_R (0..5), CW_C (0..6), CW_PIECE (1 or 2), CW_MARK (0=check only, 1=mark $80!)
;   Returns: A = 1 if 4-in-a-row found, else 0!
; ============================================================================
CHECK_WIN_AT:
    LD B, 0                 ; axis 0..3
.cw_ax:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, AXIS_DR
    ADD HL, DE
    LD A, (HL)
    LD (CW_DR), A
    LD HL, AXIS_DC
    ADD HL, DE
    LD A, (HL)
    LD (CW_DC), A

    ; Count +dir contiguous matching cells -> CW_POS
    LD A, (CW_DR)
    LD D, A
    LD A, (CW_DC)
    LD E, A
    CALL COUNT_DIR_DE
    LD (CW_POS), A

    ; Count -dir contiguous matching cells -> CW_NEG
    LD A, (CW_DR)
    NEG
    LD D, A
    LD A, (CW_DC)
    NEG
    LD E, A
    CALL COUNT_DIR_DE
    LD (CW_NEG), A

    ; Total = 1 + CW_POS + CW_NEG >= 4?
    LD HL, CW_POS
    ADD A, (HL)
    INC A
    CP 4
    JR C, .cw_nx

    ; WIN FOUND!! If CW_MARK != 0, stamp $80 onto all winning cells along this axis!
    LD A, (CW_MARK)
    OR A
    JR Z, .cw_yes
    ; Mark origin (CW_R, CW_C)
    LD A, (CW_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CW_C
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    SET 7, (HL)
    ; Mark +dir CW_POS cells
    LD A, (CW_DR)
    LD D, A
    LD A, (CW_DC)
    LD E, A
    LD A, (CW_POS)
    CALL MARK_DIR_DE_A
    ; Mark -dir CW_NEG cells
    LD A, (CW_DR)
    NEG
    LD D, A
    LD A, (CW_DC)
    NEG
    LD E, A
    LD A, (CW_NEG)
    CALL MARK_DIR_DE_A

.cw_yes:
    POP BC
    LD A, 1
    RET

.cw_nx:
    POP BC
    INC B
    LD A, B
    CP 4
    JP C, .cw_ax
    XOR A
    RET

; Count matching steps from (CW_R, CW_C) along signed (D=dr, E=dc) -> A = count (0..3)
COUNT_DIR_DE:
    LD A, (CW_R)
    LD B, A
    LD A, (CW_C)
    LD C, A
    XOR A
    LD (TMP_0), A
.cd_l:
    LD A, B
    ADD A, D
    CP 6
    JR NC, .cd_dn
    LD B, A
    LD A, C
    ADD A, E
    CP 7
    JR NC, .cd_dn
    LD C, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    AND 3
    LD HL, CW_PIECE
    CP (HL)
    JR NZ, .cd_dn
    LD HL, TMP_0
    INC (HL)
    JR .cd_l
.cd_dn:
    LD A, (TMP_0)
    RET

MARK_DIR_DE_A:
    OR A
    RET Z
    LD (TMP_0), A
    LD A, (CW_R)
    LD B, A
    LD A, (CW_C)
    LD C, A
.md_l:
    LD A, B
    ADD A, D
    LD B, A
    LD A, C
    ADD A, E
    LD C, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    SET 7, (HL)
    POP DE
    LD HL, TMP_0
    DEC (HL)
    JR NZ, .md_l
    RET

; ============================================================================
; System Keys ([R] New Match, [M] AI Level) & State Machine
; ============================================================================
C4_CHECK_SYS_KEYS:
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .ck_m
    LD A, C
    OR A
    JR NZ, .ck_m
    LD A, 1
    CALL PLAY_SFX
    CALL C4_NEW_GAME
    RET
.ck_m:
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_AI_LV)
    XOR 1
    LD (G_AI_LV), A
    LD A, 3
    CALL PLAY_SFX
    CALL C4_RENDER_FULL
    RET

C4_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, C4_ST_PLAYER
    CP 1
    JP Z, C4_ST_FALL
    CP 2
    JP Z, C4_ST_CPU
    ; State 3: GAME_OVER -> SPACE starts new match!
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
    LD A, 1
    CALL PLAY_SFX
    CALL C4_NEW_GAME
    RET

; State 0: PLAYER_TURN
C4_ST_PLAYER:
    ; 1) Direct [1]..[7] instant column drop!
    LD A, (V_KEY_NUM)
    LD B, A
    LD A, (V_OLD_NUM)
    LD C, A
    LD A, B
    LD (V_OLD_NUM), A
    OR A
    JR Z, .pl_lr
    LD A, C
    OR A
    JR NZ, .pl_lr
    DEC B                   ; col 0..6
    LD A, B
    LD (G_CUR_COL), A
    CALL TRY_PLAYER_DROP
    RET

.pl_lr:
    ; 2) Left / Right Column Selector (0..6)
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .lr_d
    XOR A
    LD (V_REP_TMR), A
    JR .pl_act
.lr_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .lr_go
    DEC A
    LD (V_REP_TMR), A
    JR .pl_act
.lr_go:
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .lr_r
    LD A, (G_CUR_COL)
    OR A
    JR NZ, .l1
    LD A, 7
.l1:
    DEC A
    LD (G_CUR_COL), A
    JR .lr_ok
.lr_r:
    LD A, (G_CUR_COL)
    INC A
    CP 7
    JR C, .r1
    XOR A
.r1:
    LD (G_CUR_COL), A
.lr_ok:
    XOR A
    LD (G_BANNER), A
    LD A, 6
    CALL PLAY_SFX
    CALL C4_RENDER_FULL

.pl_act:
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
    CALL TRY_PLAYER_DROP
    RET

TRY_PLAYER_DROP:
    LD A, (G_CUR_COL)
    CALL FIND_DROP_ROW
    CP $FF
    JR NZ, .td_go
    LD A, 3                 ; "COLUMN FULL!"
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    CALL C4_RENDER_FULL
    RET
.td_go:
    LD (FALL_DST_R), A
    LD A, (G_CUR_COL)
    LD (FALL_COL), A
    LD A, 1                 ; Red
    LD (FALL_PIECE), A
    XOR A
    LD (FALL_CUR_R), A
    LD A, 1
    LD (FALL_TMR), A
    LD (G_BANNER), A        ; "DROPPING..."
    LD (G_STATE), A         ; FALL_ANIM
    CALL C4_RENDER_FULL
    RET

; State 1: Smooth Vertical Gravity Drop Animation!
C4_ST_FALL:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A
    LD HL, FALL_TMR
    DEC (HL)
    RET NZ

    LD A, (FALL_CUR_R)
    LD HL, FALL_DST_R
    CP (HL)
    JR Z, .fl_land
    INC A
    LD (FALL_CUR_R), A
    LD A, 2                 ; snappy 2 frames per row!
    LD (FALL_TMR), A
    CALL C4_RENDER_FULL
    RET

.fl_land:
    ; Commit disc onto RAM_BOARD[FALL_DST_R, FALL_COL]!
    LD A, (FALL_DST_R)
    LD (G_LAST_ROW), A
    LD (CW_R), A
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, FALL_COL
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (FALL_PIECE)
    LD (HL), A
    LD (CW_PIECE), A
    LD (G_LAST_SIDE), A
    LD A, (FALL_COL)
    LD (G_LAST_COL), A
    LD (CW_C), A

    LD A, $FF
    LD (FALL_CUR_R), A
    LD HL, G_DISCS
    INC (HL)

    ; Check 4-in-a-Row Win (with CW_MARK = 1 to highlight the 4 winning discs!)
    LD A, 1
    LD (CW_MARK), A
    CALL CHECK_WIN_AT
    OR A
    JR NZ, .fl_win

    ; Check Draw (42 discs filled!)
    LD A, (G_DISCS)
    CP 42
    JR Z, .fl_draw

    ; Normal plastic CLACK! landing & hand off turn
    LD A, 1
    CALL PLAY_SFX
    LD A, (FALL_PIECE)
    CP 1
    JR NZ, .fl_to_p
    ; Player dropped -> CPU turn!
    LD A, 2
    LD (G_STATE), A
    LD (G_BANNER), A
    LD A, 16
    LD (G_CPU_TMR), A
    CALL C4_RENDER_FULL
    RET
.fl_to_p:
    LD HL, G_TURN
    INC (HL)
    XOR A
    LD (G_STATE), A
    LD (G_BANNER), A
    CALL C4_RENDER_FULL
    RET

.fl_win:
    LD A, (FALL_PIECE)
    LD (G_WIN_SIDE), A
    CP 1
    JR NZ, .fw_c
    LD HL, G_WINS_P
    INC (HL)
    LD A, 4
    LD (G_BANNER), A
    LD A, 4
    CALL PLAY_SFX
    JR .fw_end
.fw_c:
    LD HL, G_WINS_C
    INC (HL)
    LD A, 5
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    JR .fw_end
.fl_draw:
    LD HL, G_DRAWS
    INC (HL)
    LD A, 3
    LD (G_WIN_SIDE), A
    LD A, 6
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
.fw_end:
    LD A, 3
    LD (G_STATE), A
    CALL C4_RENDER_FULL
    RET

; ============================================================================
; State 2: Smart Tactical Connect 4 CPU AI (Win / Block / Anti-Blunder / Center!)
; ============================================================================
C4_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL CPU_PICK_BEST_COL  ; -> A = col 0..6
    LD (FALL_COL), A
    CALL FIND_DROP_ROW
    LD (FALL_DST_R), A
    LD A, 2                 ; Yellow
    LD (FALL_PIECE), A
    XOR A
    LD (FALL_CUR_R), A
    LD A, 1
    LD (FALL_TMR), A
    LD (G_BANNER), A
    LD (G_STATE), A         ; FALL_ANIM
    CALL C4_RENDER_FULL
    RET

CPU_PICK_BEST_COL:
    XOR A
    LD (AI_BEST_SC), A
    LD A, 3
    LD (AI_BEST_COL), A

    LD B, 0                 ; col 0..6
.ai_l:
    PUSH BC
    LD A, B
    LD (AI_CAND_C), A
    CALL FIND_DROP_ROW
    CP $FF
    JP Z, .ai_nx            ; column full!
    LD (AI_CAND_R), A
    LD (CW_R), A
    LD A, B
    LD (CW_C), A
    XOR A
    LD (CW_MARK), A

    ; Priority 1: Immediate CPU Win (250)!
    LD A, 2
    LD (CW_PIECE), A
    CALL CHECK_WIN_AT
    OR A
    JR Z, .ai_p2
    LD D, 250
    JP .ai_cmp

.ai_p2:
    ; Priority 2: Immediate Block of Player Win (220)!
    LD A, 1
    LD (CW_PIECE), A
    CALL CHECK_WIN_AT
    OR A
    JR Z, .ai_p3
    LD D, 220
    JP .ai_cmp

.ai_p3:
    ; Priority 3 (SMART AI only): Anti-Blunder Lookahead — check if playing (r, c) lets Player win at (r-1, c)!
    LD A, (G_AI_LV)
    OR A
    JR Z, .ai_p4
    LD A, (AI_CAND_R)
    OR A
    JR Z, .ai_p4            ; top row has no cell above it
    ; Temporarily place Yellow (2) at (r, c), test if Red (1) wins at (r-1, c)!
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, AI_CAND_C
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 2
    PUSH HL
    LD A, (AI_CAND_R)
    DEC A
    LD (CW_R), A
    LD A, (AI_CAND_C)
    LD (CW_C), A
    LD A, 1
    LD (CW_PIECE), A
    CALL CHECK_WIN_AT
    POP HL
    LD (HL), 0              ; restore board cleanly!
    OR A
    JR Z, .ai_p4
    LD D, 5                 ; Poison blunder! Avoid unless forced!
    JP .ai_cmp

.ai_p4:
    ; Priority 4: Center Control + 4-Axis Line Building & Threat Disruption!
    LD A, (AI_CAND_C)
    LD E, A
    LD D, 0
    LD HL, COL_WGT
    ADD HL, DE
    LD A, (HL)
    ADD A, 40               ; Base 40..55
    LD D, A
    CALL NEXT_RNG
    AND 3
    ADD A, D
    LD D, A

    ; Evaluate Yellow (2) & Red (1) line extensions around (AI_CAND_R, AI_CAND_C)!
    LD A, (AI_CAND_R)
    LD (CW_R), A
    LD A, (AI_CAND_C)
    LD (CW_C), A
    PUSH DE
    LD A, 2                 ; Yellow offense
    CALL SCORE_LINE_POTENTIAL
    POP DE
    ADD A, D
    LD D, A
    LD A, (G_AI_LV)
    OR A
    JR Z, .ai_cmp
    PUSH DE
    LD A, 1                 ; Red defense (SMART mode!)
    CALL SCORE_LINE_POTENTIAL
    POP DE
    ADD A, D
    JR NC, .ai_nc
    LD A, 200
.ai_nc:
    LD D, A

.ai_cmp:
    LD A, (AI_BEST_SC)
    CP D
    JR NC, .ai_nx
    LD A, D
    LD (AI_BEST_SC), A
    LD A, (AI_CAND_C)
    LD (AI_BEST_COL), A

.ai_nx:
    POP BC
    INC B
    LD A, B
    CP 7
    JP C, .ai_l

    LD A, (AI_BEST_COL)
    RET

; Sum 4-axis contiguous neighbors for piece A around (CW_R, CW_C) -> bonus score in A (0..80)!
SCORE_LINE_POTENTIAL:
    LD (CW_PIECE), A
    XOR A
    LD (TMP_1), A           ; total bonus
    LD B, 0                 ; axis 0..3
.sl_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, AXIS_DR
    ADD HL, DE
    LD A, (HL)
    LD (CW_DR), A
    LD HL, AXIS_DC
    ADD HL, DE
    LD A, (HL)
    LD (CW_DC), A
    LD A, (CW_DR)
    LD D, A
    LD A, (CW_DC)
    LD E, A
    CALL COUNT_DIR_DE
    LD (CW_POS), A
    LD A, (CW_DR)
    NEG
    LD D, A
    LD A, (CW_DC)
    NEG
    LD E, A
    CALL COUNT_DIR_DE
    LD HL, CW_POS
    ADD A, (HL)             ; contiguous friends along axis (0..3)
    OR A
    JR Z, .sl_n
    CP 1
    LD C, 6
    JR Z, .sl_a
    LD C, 22                ; 2+ in a row -> makes a live 3-in-a-row threat!
.sl_a:
    LD A, (TMP_1)
    ADD A, C
    LD (TMP_1), A
.sl_n:
    POP BC
    INC B
    LD A, B
    CP 4
    JR C, .sl_l
    LD A, (TMP_1)
    RET

; ============================================================================
; Full-Screen 32x24 Royal-Blue Connect 4 Rack Renderer + 60-Col Slim Font!
; ============================================================================
C4_RENDER_FULL:
    ; 1) Clear PNT to Dark Navy Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 18, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 18*32
    LD DE, RAM_PNT + 18*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Vertical Gold Divider (col 19, Rows 2..17)
    LD B, 2
.vd_l:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 19
    ADD HL, DE
    LD (HL), 4
    INC B
    LD A, B
    CP 18
    JR C, .vd_l

    ; Assign Full-Width 60-Col Slim Font Strips:
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 19*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Assign Right Sidebar 11-Tile Strips (cols 20..30):
    LD HL, RAM_PNT + 2*32 + 20
    LD A, 128
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 3*32 + 20
    LD A, 139
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 4*32 + 20
    LD A, 150
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 5*32 + 20
    LD A, 161
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 6*32 + 20
    LD A, 172
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 7*32 + 20
    LD A, 183
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 8*32 + 20
    LD A, 128
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 9*32 + 20
    LD A, 139
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 10*32 + 20
    LD A, 150
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 11*32 + 20
    LD A, 161
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 12*32 + 20
    LD A, 172
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 13*32 + 20
    LD A, 183
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 14*32 + 20
    LD A, 194
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 15*32 + 20
    LD A, 205
    LD B, 11
    CALL FILL_SEQ_N

    ; Decorative Red vs Yellow Disc Badges at Rows 16..17 (cols 22..23 & 26..27)
    LD A, 32
    LD (RAM_PNT + 16*32 + 22), A
    INC A
    LD (RAM_PNT + 16*32 + 23), A
    INC A
    LD (RAM_PNT + 17*32 + 22), A
    INC A
    LD (RAM_PNT + 17*32 + 23), A
    LD A, 36
    LD (RAM_PNT + 16*32 + 26), A
    INC A
    LD (RAM_PNT + 16*32 + 27), A
    INC A
    LD (RAM_PNT + 17*32 + 26), A
    INC A
    LD (RAM_PNT + 17*32 + 27), A

    ; 2) Draw Floating Red Staging Disc above hovered column on Rows 2..3 (during PLAYER_TURN)!
    LD A, (G_STATE)
    OR A
    JR NZ, .no_stg
    LD A, (G_CUR_COL)
    ADD A, A
    ADD A, 3                ; col = 3 + c*2
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 2*32
    ADD HL, DE
    LD (HL), 32             ; Floating Red Disc TL
    INC HL
    LD (HL), 33             ; TR
    LD DE, 31
    ADD HL, DE
    LD (HL), 34             ; BL
    INC HL
    LD (HL), 35             ; BR
.no_stg:

    ; 3) Draw Standing Royal-Blue Pillars (col 2 & col 17, Rows 4..15) + Flared Stand Base (Row 16)!
    LD B, 4
.pl_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL
    INC HL                  ; col 2
    LD (HL), 5              ; Left Blue Pillar
    LD DE, 15
    ADD HL, DE              ; col 17
    LD (HL), 6              ; Right Blue Pillar
    INC B
    LD A, B
    CP 16
    JR C, .pl_l

    ; Row 16: Flared Blue Stand Base (cols 1..18)!
    LD A, 8
    LD (RAM_PNT + 16*32 + 1), A
    LD HL, RAM_PNT + 16*32 + 2
    LD DE, RAM_PNT + 16*32 + 3
    LD BC, 15
    LD (HL), 7
    LDIR
    LD A, 9
    LD (RAM_PNT + 16*32 + 18), A

    ; Row 17: Crisp Column Numbers '1'..'7' (tiles 40..46) centered under each 2-tile column!
    LD B, 0
.cn_l:
    LD A, B
    ADD A, A
    ADD A, 3                ; col = 3 + B*2
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 17*32
    ADD HL, DE
    LD A, B
    ADD A, 40
    LD (HL), A
    INC B
    LD A, B
    CP 7
    JR C, .cn_l

    ; 4) Render All 7x6 Circular Window Slots (Rows 4..15, cols 3..16)!
    LD B, 0                 ; r = 0..5
.rk_r:
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, 4                ; screen row = 4 + r*2
    CALL PNT_ROW_HL
    LD DE, 3
    ADD HL, DE              ; col 3

    LD C, 0                 ; c = 0..6
.rk_c:
    PUSH BC
    PUSH HL
    ; Check if active falling disc is passing through (B, C)!
    LD A, (FALL_CUR_R)
    CP B
    JR NZ, .rk_mem
    LD A, (FALL_COL)
    CP C
    JR NZ, .rk_mem
    LD A, (FALL_PIECE)
    JR .rk_map
.rk_mem:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
.rk_map:
    ; Map disc code -> base 16x16 tile ID:
    ;   0 -> 12 (Empty), 1 -> 16 (Red), 2 -> 20 (Yellow), $81 -> 24 (Win Red), $82 -> 28 (Win Yellow)
    OR A
    JR NZ, .rm_nz
    LD A, 12
    JR .rm_dr
.rm_nz:
    CP 1
    JR NZ, .rm2
    LD A, 16
    JR .rm_dr
.rm2: CP 2
    JR NZ, .rm3
    LD A, 20
    JR .rm_dr
.rm3: CP $81
    JR NZ, .rm4
    LD A, 24
    JR .rm_dr
.rm4:
    LD A, 28
.rm_dr:
    POP HL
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
    LD DE, -31
    ADD HL, DE
    POP BC
    INC C
    LD A, C
    CP 7
    JR C, .rk_c

    POP BC
    INC B
    LD A, B
    CP 6
    JP C, .rk_r

    ; 5) Update All Dynamic 60-Col Slim Font Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_SCORE_SIDEBAR
    CALL RENDER_BOTTOM_PANEL

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

PNT_ROW_HL:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    RET

; ============================================================================
; Dynamic 60-Col Slim Font Panels (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; col 0..7   (x=4):   CONNECT 4 (White  $F1)
    ; col 8..14  (x=64):  YOU:00    (Red    $91)
    ; col 15..22 (x=120): CPU:00    (Yellow $B1)
    ; col 23..31 (x=184): TURN:001  (Cyan   $71)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD A, (G_WINS_P)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD A, (G_WINS_C)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_TRN_L
    CALL APP_STR_DE
    LD A, (G_TURN)
    CALL APP_DEC3_A
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 184
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 7*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 15)*8
    LD BC, 8*8
    LD A, $B1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 23)*8
    LD BC, 9*8
    LD A, $71
    CALL VDP_FILLVM
    EI
    RET

RENDER_SCORE_SIDEBAR:
    ; Row 9 (139): "YOU (RED): XX"
    LD HL, STR_SR_Y
    LD A, (G_WINS_P)
    LD DE, VRAM_PGT1 + 139*8
    LD C, $91
    CALL PUT_SB_STAT
    ; Row 10 (150): "CPU (YEL): XX"
    LD HL, STR_SR_C
    LD A, (G_WINS_C)
    LD DE, VRAM_PGT1 + 150*8
    LD C, $B1
    CALL PUT_SB_STAT
    ; Row 11 (161): "DRAWS:     XX"
    LD HL, STR_SR_D
    LD A, (G_DRAWS)
    LD DE, VRAM_PGT1 + 161*8
    LD C, $F1
    CALL PUT_SB_STAT
    ; Row 12 (172): "DISCS:  XX/42"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_SR_N
    CALL APP_STR_DE
    LD A, (G_DISCS)
    CALL APP_DEC2_DE
    LD HL, STR_SL42
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 172*8
    LD BC, 88
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; Row 13 (183): "AI LV: SMART" / "AI LV: EASY"
    CALL SLIM_CLEAR_ROW
    LD A, (G_AI_LV)
    OR A
    LD HL, STR_AI_E
    JR Z, .ai_l1
    LD HL, STR_AI_S
.ai_l1:
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 183*8
    LD BC, 88
    LD A, $31
    CALL SLIM_UPLOAD_N

    ; Row 15 (205): Status Badge!
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    OR A
    JR NZ, .st1
    LD HL, STR_ST_YOU
    LD C, $31
    JR .st_u
.st1: CP 1
    JR NZ, .st2
    LD HL, STR_ST_DRP
    LD C, $71
    JR .st_u
.st2: CP 2
    JR NZ, .st3
    LD HL, STR_ST_CPU
    LD C, $B1
    JR .st_u
.st3:
    LD A, (G_WIN_SIDE)
    CP 1
    LD HL, STR_ST_WIN
    LD C, $31
    JR Z, .st_u
    CP 2
    LD HL, STR_ST_LOS
    LD C, $91
    JR Z, .st_u
    LD HL, STR_ST_DRW
    LD C, $B1
.st_u:
    PUSH BC
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT1 + 205*8
    LD A, C
    LD BC, 88
    CALL SLIM_UPLOAD_N
    RET

PUT_SB_STAT:
    PUSH BC
    PUSH DE
    PUSH AF
    PUSH HL
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    POP HL
    CALL APP_STR_DE
    POP AF
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    POP DE
    POP BC
    LD A, C
    LD BC, 88
    JP SLIM_UPLOAD_N

RENDER_BOTTOM_PANEL:
    ; --- Row 19 (Bank 2 128..159): Primary Banner ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_BANNER)
    OR A
    JR NZ, .b1
    LD HL, STR_BN_YOU
    LD C, $31
    JR .b_u
.b1: CP 1
    JR NZ, .b2
    LD HL, STR_BN_DRP
    LD C, $71
    JR .b_u
.b2: CP 2
    JR NZ, .b3
    LD HL, STR_BN_CPU
    LD C, $B1
    JR .b_u
.b3: CP 3
    JR NZ, .b4
    LD HL, STR_BN_FUL
    LD C, $91
    JR .b_u
.b4: CP 4
    JR NZ, .b5
    LD HL, STR_BN_WP
    LD C, $31
    JR .b_u
.b5: CP 5
    JR NZ, .b6
    LD HL, STR_BN_WC
    LD C, $91
    JR .b_u
.b6:
    LD HL, STR_BN_DRW
    LD C, $B1
.b_u:
    PUSH BC
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 20 (Bank 2 160..191): Column Telemetry ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_COL_L
    CALL APP_STR_DE
    LD A, (G_CUR_COL)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD A, (G_CUR_COL)
    PUSH DE
    CALL FIND_DROP_ROW
    POP DE
    CP $FF
    JR NZ, .ct_op
    LD HL, STR_COL_FL
    CALL APP_STR_DE
    LD C, $91
    JR .ct_u
.ct_op:
    LD B, A                 ; landing row 0..5 (display 6..1 from bottom = 6 - A)
    LD HL, STR_COL_R1
    CALL APP_STR_DE
    LD A, '6'
    SUB B
    LD (DE), A
    INC DE
    LD HL, STR_COL_R2
    CALL APP_STR_DE
    LD A, B
    INC A                   ; open slots = B + 1
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_COL_R3
    CALL APP_STR_DE
    LD C, $71
.ct_u:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 160*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 21 (Bank 2 192..223): Last Move & AI Mode ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LAST_SIDE)
    OR A
    JR NZ, .lm_h
    LD HL, STR_LM_NON
    CALL APP_STR_DE
    JR .lm_ai
.lm_h:
    CP 1
    LD HL, STR_LM_RED
    JR Z, .lm_s
    LD HL, STR_LM_YEL
.lm_s:
    CALL APP_STR_DE
    LD A, (G_LAST_COL)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD HL, STR_LM_ROW
    CALL APP_STR_DE
    LD A, (G_LAST_ROW)
    LD B, A
    LD A, '6'
    SUB B
    LD (DE), A
    INC DE
    LD A, ')'
    LD (DE), A
    INC DE
.lm_ai:
    LD A, (G_AI_LV)
    OR A
    LD HL, STR_MD_E
    JR Z, .lm_a2
    LD HL, STR_MD_S
.lm_a2:
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD BC, 256
    LD A, $E1
    CALL SLIM_UPLOAD_N
    RET

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

SLIM_UPLOAD_N:
    DI
    PUSH AF
    PUSH BC
    PUSH DE
    LD HL, RAM_SLIM
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP BC
    POP AF
    CALL VDP_FILLVM
    EI
    RET

SLIM_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SLIM_PLOT_CHAR
    POP HL
    INC HL
    JR SLIM_DRAW_STR

SLIM_PLOT_CHAR:
    SUB 32
    JR NC, .sp1
    XOR A
.sp1:
    CP 64
    JR C, .sp2
    XOR A
.sp2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, B
    CP 248
    JR NC, .spd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD C, 1
    LD D, 6
.spr:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .shd
    LD E, A
.shl:
    SRL H
    RR L
    DEC E
    JR NZ, .shl
.shd:
    LD A, B
    AND $F8
    ADD A, C
    LD E, A
    LD A, H
    LD H, RAM_SLIM / 256
    LD D, L
    LD L, E
    OR (HL)
    LD (HL), A
    LD A, D
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    ADD A, 8
    LD L, A
    LD A, D
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .spr
    POP BC
.spd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    JR NC, .sp_ok
    LD A, 250
.sp_ok:
    LD B, A
    RET

APP_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APP_STR_DE

APP_DEC2_DE:
    LD B, '0'
.a2t: CP 10
    JR C, .a2o
    SUB 10
    INC B
    JR .a2t
.a2o:
    ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_A:
    LD B, '0'
.a3h: CP 100
    JR C, .a3t
    SUB 100
    INC B
    JR .a3h
.a3t:
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: 16x16 Landing Slot Target Brackets inside Royal-Blue Rack (Max 2/line!)
; ============================================================================
C4_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end

    LD A, (G_CUR_COL)
    PUSH HL
    CALL FIND_DROP_ROW      ; -> A = 0..5 or $FF
    POP HL
    CP $FF
    JR Z, .sat_end

    ; Y = (4 + dst_r*2)*8 - 1, X = (3 + col*2)*8
    ADD A, A
    ADD A, 4
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD A, (G_CUR_COL)
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, (V_FRAME)
    AND 16
    LD C, $07               ; Cyan
    JR Z, .sc1
    LD C, $0F               ; Bright White
.sc1:
    ; TL (0)
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    ; TR (1)
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    ; BL (2)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    ; BR (3)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL

.sat_end:
    LD (HL), $D0
    RET

C4_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; Input ([L/R], [SPACE]/[Z], Direct [1]..[7], [M] AI, [R] New), PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_NUM), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A

    ; Row 0: Direct keys '1'..'7' (bits 1..7!)
    XOR A
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (V_KEY_NUM), A
    JR .dn_n
.n2: BIT 2, B
    JR NZ, .n3
    LD A, 2
    LD (V_KEY_NUM), A
    JR .dn_n
.n3: BIT 3, B
    JR NZ, .n4
    LD A, 3
    LD (V_KEY_NUM), A
    JR .dn_n
.n4: BIT 4, B
    JR NZ, .n5
    LD A, 4
    LD (V_KEY_NUM), A
    JR .dn_n
.n5: BIT 5, B
    JR NZ, .n6
    LD A, 5
    LD (V_KEY_NUM), A
    JR .dn_n
.n6: BIT 6, B
    JR NZ, .n7
    LD A, 6
    LD (V_KEY_NUM), A
    JR .dn_n
.n7: BIT 7, B
    JR NZ, .dn_n
    LD A, 7
    LD (V_KEY_NUM), A
.dn_n:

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
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .nm
    LD A, 1
    LD (V_KEY_MODE), A
.nm:
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

C4_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Buzz / Loss
    LD A, 4
    LD E, $C0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    ; Plastic CLACK! landing bounce
    LD A, 4
    LD E, $68
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $32
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    ; Victory arpeggio!
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $20
    JR .vg
.v2: LD E, $2B
    JR .vg
.v1: LD E, $38
.vg:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $26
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
    CP 4
    JR Z, .stl
    LD A, 6
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 18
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
    ADD A, 19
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

VDP_FILLVM:
    LD D, A
    CALL VDP_SET_WR
.lp:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

; ============================================================================
; 60-Column Slim-Font Strings
; ============================================================================
STR_TITLE:     DB "CONNECT 4", 0
STR_YOU_L:     DB "YOU:", 0
STR_CPU_L:     DB "CPU:", 0
STR_TRN_L:     DB "TURN:", 0

STR_SB_0:      DB "CONNECT 4:", 0
STR_SB_1:      DB "DROP DISCS INTO", 0
STR_SB_2:      DB "7X6 RACK TO WIN!", 0
STR_SB_3:      DB "4 IN A ROW:", 0
STR_SB_4:      DB "HORIZ / VERT /", 0
STR_SB_5:      DB "OR DIAGONAL!", 0
STR_SB_6:      DB "SERIES SCORE:", 0
STR_SB_7:      DB "STATUS:", 0

STR_SR_Y:      DB "YOU (RED): ", 0
STR_SR_C:      DB "CPU (YEL): ", 0
STR_SR_D:      DB "DRAWS:     ", 0
STR_SR_N:      DB "DISCS: ", 0
STR_SL42:      DB "/42", 0
STR_AI_S:      DB "AI: SMART", 0
STR_AI_E:      DB "AI: EASY", 0

STR_ST_YOU:    DB "YOUR TURN!", 0
STR_ST_DRP:    DB "DROPPING...", 0
STR_ST_CPU:    DB "CPU TURN...", 0
STR_ST_WIN:    DB "YOU WIN!!", 0
STR_ST_LOS:    DB "CPU WINS!", 0
STR_ST_DRW:    DB "DRAW GAME!", 0

STR_BN_YOU:    DB "YOUR TURN! DROP RED DISC IN COL [1-7 / L-R] + [SPACE]!", 0
STR_BN_DRP:    DB "DROPPING DISC DOWN THE RACK...", 0
STR_BN_CPU:    DB "CPU YELLOW IS ANALYZING THE BOARD...", 0
STR_BN_FUL:    DB "THAT COLUMN IS FULL! CHOOSE ANOTHER COLUMN [1-7]!", 0
STR_BN_WP:     DB "CONNECT 4!! YOU WIN WITH 4 IN A ROW! [SPACE] NEW", 0
STR_BN_WC:     DB "CONNECT 4! CPU YELLOW CONNECTED 4! [SPACE] RETRY", 0
STR_BN_DRW:    DB "BOARD FULL -- DRAW GAME! PRESS [SPACE] NEW MATCH", 0

STR_COL_L:     DB "COL #", 0
STR_COL_FL:    DB " -- COLUMN FULL! PICK ANOTHER COLUMN!", 0
STR_COL_R1:    DB ": LANDS AT ROW ", 0
STR_COL_R2:    DB " (", 0
STR_COL_R3:    DB " OPEN) -- [SPACE] DROP!", 0

STR_LM_NON:    DB "LAST: EMPTY RACK (RED DROPS FIRST!)", 0
STR_LM_RED:    DB "LAST: RED DROPPED COL #", 0
STR_LM_YEL:    DB "LAST: CPU DROPPED COL #", 0
STR_LM_ROW:    DB " (ROW ", 0
STR_MD_S:      DB "  --  AI:SMART", 0
STR_MD_E:      DB "  --  AI:EASY", 0

STR_GUIDE:     DB "[L/R] COL  [SPACE / 1-7] DROP  [M] AI LEVEL  [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/connect4_assets/c4_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/connect4_assets/c4_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/connect4_assets/c4_pct.bin"
"""

def build_connect4():
    src = make_connect4_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_connect4.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_connect4.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_connect4.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_connect4()
