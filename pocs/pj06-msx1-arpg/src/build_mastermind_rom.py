#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#12) — MASTERMIND / HIT & BLOW (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Authentic 4-Peg, 6-Color, 10-Try Logic Deduction Game on MSX1 (32KB Flat ROM):
  - Glossy 16x8 (2x1) Color Code Capsules with embedded numerals 1..6 (Red, Blue, Green, Yellow, Magenta, Cyan)
    + Zero TMS9918A color clash!
  - Top Secret Code Vault ([?][?][?][?]) vertically aligned above the 10-Row Decoder Board, automatically
    unlocking and revealing the exact hidden code upon Victory or 10th-try Defeat.
  - Exact 2-Pass Hit & Blow Evaluator (exact-position Red ● HITs + color-only White ○ BLOWs with zero
    double-counting on duplicate colors!).
  - Dual Controls: Direct keyboard [1]..[6] peg entry (with auto-advance!) OR [ARW] Left/Right slot &
    Up/Down color cycling + [SPACE] Check Guess!
  - [M] Rule Toggle: UNIQUE (4 distinct colors in secret) vs CLASSIC (duplicate colors allowed in secret)
    + Win Streak & Best Try tracker + PSG feedback fanfares!
  - High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM) for HUD, Color Palette Legend,
    Pin Key, Live Turn Banner & Last-Guess Numeric Breakdown!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_mastermind_z80():
    return """; PJ06 #9-12 MASTERMIND / HIT & BLOW — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Game Data Buffers in RAM
RAM_GUESS   EQU $C000   ; 40B: 10 rows x 4 pegs (0=empty, 1..6=color)
RAM_HITS    EQU $C040   ; 10B: HIT count per row (0..4, $FF=unchecked)
RAM_BLOWS   EQU $C050   ; 10B: BLOW count per row (0..4)
RAM_SECRET  EQU $C060   ; 4B: Hidden Secret Code (1..6)
RAM_TMP_S   EQU $C068   ; 4B: Scratch secret copy for 2-pass Hit/Blow
RAM_TMP_G   EQU $C070   ; 4B: Scratch guess copy for 2-pass Hit/Blow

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
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_MODE  EQU $D008   ; M key (Unique vs Classic)
V_KEY_RST   EQU $D009   ; R key (New Secret)
V_KEY_NUM   EQU $D00A   ; 0=none, 1..6 direct digit key
V_OLD_ACT   EQU $D00B
V_OLD_MODE  EQU $D00C
V_OLD_RST   EQU $D00D
V_OLD_NUM   EQU $D00E
V_REP_TMR   EQU $D00F

; Game State: 0=PLAYING, 1=WON, 2=LOST
G_STATE     EQU $D010
G_MODE      EQU $D011   ; 0=UNIQUE (no duplicates in secret), 1=CLASSIC (duplicates allowed)
G_CUR_ROW   EQU $D012   ; 0..9
G_CUR_SLOT  EQU $D013   ; 0..3
G_STREAK    EQU $D014   ; Consecutive wins (0..99)
G_BEST      EQU $D015   ; Best winning try count (0=none yet, 1..10)
G_WINS      EQU $D016   ; Total wins (0..99)
G_LAST_ROW  EQU $D017   ; $FF=none, else 0..9
G_LAST_HIT  EQU $D018   ; 0..4
G_LAST_BLW  EQU $D019   ; 0..4
G_ERR_FLAG  EQU $D01A   ; 1=tried to submit incomplete row

TMP_0       EQU $D020
TMP_1       EQU $D021
TMP_2       EQU $D022
TMP_3       EQU $D023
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

    ; Upload 64 Mastermind BG tiles (512B) to Bank 0, 1, 2 (tiles 128..255 FREE for 60-col Slim Font!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Init persistent stats & RNG seed
    XOR A
    LD (G_MODE), A          ; Start in UNIQUE (4 distinct colors) mode
    LD (G_STREAK), A
    LD (G_BEST), A
    LD (G_WINS), A
    LD A, $5D
    LD (V_RNG), A
    LD A, $B3
    LD (V_RNG2), A

    ; Pre-render static 60-Col Slim Font Headers, Palette Names, Pin Key & Bottom Guide!
    CALL MM_INIT_STATIC_SLIM

    CALL MM_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL MM_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL MM_CHECK_SYS_KEYS
    CALL MM_TICK_GAME
    CALL MM_BUILD_SAT
    CALL MM_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Pre-render Static 60-Col Slim Font Strips (Bank 0, Bank 1, Bank 2)
; ============================================================================
MM_INIT_STATIC_SLIM:
    ; Bank 0 Row 2 (tiles 192..223): "SECRET CODE VAULT" (left) + "COLORS [1-6]" (right)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_HDR_VAULT
    LD B, 36
    CALL SLIM_DRAW_STR
    LD HL, STR_HDR_PAL
    LD B, 184
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 192*8
    LD BC, 256
    LD A, $B1               ; Bright Yellow vault header
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (192 + 22)*8
    LD BC, 10*8
    LD A, $71               ; Cyan palette header
    CALL VDP_FILLVM
    EI

    ; Bank 0 Right-Panel Color Labels (6 tiles = 48B each):
    ;   Row 3 (128..133): RED ($91)
    LD HL, STR_COL_1
    LD DE, VRAM_PGT0 + 128*8
    LD BC, 48
    LD A, $91
    CALL SLIM_PUT_LABEL
    ;   Row 4 (134..139): BLUE ($51)
    LD HL, STR_COL_2
    LD DE, VRAM_PGT0 + 134*8
    LD BC, 48
    LD A, $51
    CALL SLIM_PUT_LABEL
    ;   Row 5 (140..145): GREEN ($31)
    LD HL, STR_COL_3
    LD DE, VRAM_PGT0 + 140*8
    LD BC, 48
    LD A, $31
    CALL SLIM_PUT_LABEL
    ;   Row 6 (146..151): YELLOW ($B1)
    LD HL, STR_COL_4
    LD DE, VRAM_PGT0 + 146*8
    LD BC, 48
    LD A, $B1
    CALL SLIM_PUT_LABEL
    ;   Row 7 (152..157): MAGENTA ($D1)
    LD HL, STR_COL_5
    LD DE, VRAM_PGT0 + 152*8
    LD BC, 48
    LD A, $D1
    CALL SLIM_PUT_LABEL

    ; Bank 1 Right-Panel Labels:
    ;   Row 8 (128..133): CYAN ($71)
    LD HL, STR_COL_6
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 48
    LD A, $71
    CALL SLIM_PUT_LABEL
    ;   Row 10 (136..143): "PIN KEY:" (8 tiles = 64B, $B1)
    LD HL, STR_PIN_HDR
    LD DE, VRAM_PGT1 + 136*8
    LD BC, 64
    LD A, $B1
    CALL SLIM_PUT_LABEL
    ;   Row 11 (144..150): "HIT=EXACT" (7 tiles = 56B, $91)
    LD HL, STR_PIN_HIT
    LD DE, VRAM_PGT1 + 144*8
    LD BC, 56
    LD A, $91
    CALL SLIM_PUT_LABEL
    ;   Row 12 (152..158): "BLOW=COL" (7 tiles = 56B, $F1)
    LD HL, STR_PIN_BLW
    LD DE, VRAM_PGT1 + 152*8
    LD BC, 56
    LD A, $F1
    CALL SLIM_PUT_LABEL
    ;   Row 15 (168..175): "4 HIT = WIN!" (8 tiles = 64B, $31)
    LD HL, STR_GOAL_WIN
    LD DE, VRAM_PGT1 + 168*8
    LD BC, 64
    LD A, $31
    CALL SLIM_PUT_LABEL

    ; Bank 2 Row 23 (tiles 224..255): Control Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    RET

; Helper: draw string HL at x=2 into RAM_SLIM, upload BC bytes to DE with color A!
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
; New Game / Secret Code Generator (UNIQUE vs CLASSIC)
; ============================================================================
MM_NEW_GAME:
    ; Clear 10x4 guesses to 0
    LD HL, RAM_GUESS
    LD DE, RAM_GUESS + 1
    LD BC, 39
    LD (HL), 0
    LDIR
    ; Clear 10 hits to $FF (unchecked) and 10 blows to 0
    LD HL, RAM_HITS
    LD DE, RAM_HITS + 1
    LD BC, 9
    LD (HL), $FF
    LDIR
    LD HL, RAM_BLOWS
    LD DE, RAM_BLOWS + 1
    LD BC, 9
    LD (HL), 0
    LDIR

    XOR A
    LD (G_STATE), A
    LD (G_CUR_ROW), A
    LD (G_CUR_SLOT), A
    LD (G_ERR_FLAG), A
    LD (G_LAST_HIT), A
    LD (G_LAST_BLW), A
    LD A, $FF
    LD (G_LAST_ROW), A

    CALL GEN_SECRET_CODE
    CALL MM_RENDER_FULL
    RET

; Generate 4-peg secret (1..6) in RAM_SECRET (distinct if G_MODE==0, duplicates allowed if G_MODE==1)
GEN_SECRET_CODE:
    LD B, 0                 ; slot idx 0..3
.gs_l:
.gs_try:
    CALL NEXT_RNG
.m6: CP 6
    JR C, .o6
    SUB 6
    JR .m6
.o6:
    INC A                   ; color 1..6
    LD C, A
    LD A, (G_MODE)
    OR A
    JR NZ, .gs_ok           ; CLASSIC mode allows duplicates!
    ; UNIQUE mode: check RAM_SECRET[0..B-1] for duplicate C
    LD A, B
    OR A
    JR Z, .gs_ok
    LD D, 0
    LD HL, RAM_SECRET
.gs_dup:
    LD A, (HL)
    CP C
    JR Z, .gs_try           ; duplicate -> reroll!
    INC HL
    INC D
    LD A, D
    CP B
    JR C, .gs_dup
.gs_ok:
    LD E, B
    LD D, 0
    LD HL, RAM_SECRET
    ADD HL, DE
    LD (HL), C
    INC B
    LD A, B
    CP 4
    JR C, .gs_l
    RET

; ============================================================================
; System Keys ([R] New Secret, [M] Mode Toggle) & Game Input
; ============================================================================
MM_CHECK_SYS_KEYS:
    ; [R] Reset / New Secret Code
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
    CALL MM_NEW_GAME
    RET

.ck_m:
    ; [M] Toggle UNIQUE (0) <-> CLASSIC (1)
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
    LD A, (G_MODE)
    XOR 1
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    CALL MM_NEW_GAME
    RET

MM_TICK_GAME:
    LD A, (G_STATE)
    OR A
    JR Z, MM_ST_PLAY
    ; State 1 (WON) or 2 (LOST): SPACE starts a new code!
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
    CALL MM_NEW_GAME
    RET

MM_ST_PLAY:
    ; 1) Direct [1]..[6] key input (edge-triggered, auto-advances slot!)
    LD A, (V_KEY_NUM)
    LD B, A
    LD A, (V_OLD_NUM)
    LD C, A
    LD A, B
    LD (V_OLD_NUM), A
    OR A
    JR Z, .pl_arw
    LD A, C
    OR A
    JR NZ, .pl_arw
    ; Set RAM_GUESS[G_CUR_ROW*4 + G_CUR_SLOT] = B (1..6)
    CALL GET_CUR_CELL_HL
    LD (HL), B
    XOR A
    LD (G_ERR_FLAG), A
    ; Auto-advance slot if < 3!
    LD A, (G_CUR_SLOT)
    CP 3
    JR NC, .dn_na
    INC A
    LD (G_CUR_SLOT), A
.dn_na:
    LD A, 1
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET

.pl_arw:
    ; 2) Directional Keys: LEFT/RIGHT = slot 0..3, UP/DOWN = cycle color 1..6!
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .ar_d
    XOR A
    LD (V_REP_TMR), A
    JR .pl_act
.ar_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .ar_go
    DEC A
    LD (V_REP_TMR), A
    JR .pl_act
.ar_go:
    LD A, 8
    LD (V_REP_TMR), A
    XOR A
    LD (G_ERR_FLAG), A

    LD A, (V_KEY_L)
    OR A
    JR Z, .ar_r
    LD A, (G_CUR_SLOT)
    OR A
    JR NZ, .al1
    LD A, 4
.al1:
    DEC A
    LD (G_CUR_SLOT), A
    LD A, 6
    CALL PLAY_SFX
    JR .pl_act
.ar_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .ar_u
    LD A, (G_CUR_SLOT)
    INC A
    AND 3
    LD (G_CUR_SLOT), A
    LD A, 6
    CALL PLAY_SFX
    JR .pl_act
.ar_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .ar_dn
    CALL GET_CUR_CELL_HL
    LD A, (HL)
    INC A
    CP 7
    JR C, .au1
    LD A, 1
.au1:
    LD (HL), A
    LD A, 1
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET
.ar_dn:
    CALL GET_CUR_CELL_HL
    LD A, (HL)
    CP 2
    JR NC, .ad1
    LD A, 7
.ad1:
    DEC A
    LD (HL), A
    LD A, 1
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET

.pl_act:
    ; 3) [SPACE] / [Z] / Trigger -> Check Guess!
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

    ; Validate all 4 pegs of G_CUR_ROW are non-zero (1..6)!
    LD A, (G_CUR_ROW)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_GUESS
    ADD HL, DE
    LD B, 0
.vl_l:
    LD A, (HL)
    OR A
    JR NZ, .vl_ok
    ; Empty slot found -> jump cursor to it + buzz!
    LD A, B
    LD (G_CUR_SLOT), A
    LD A, 1
    LD (G_ERR_FLAG), A
    LD A, 2
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET
.vl_ok:
    INC HL
    INC B
    LD A, B
    CP 4
    JR C, .vl_l

    ; Run Exact 2-Pass Hit & Blow Evaluation!
    CALL EVAL_HIT_BLOW      ; -> B = HITS (0..4), C = BLOWS (0..4)
    LD A, (G_CUR_ROW)
    LD (G_LAST_ROW), A
    LD E, A
    LD D, 0
    LD HL, RAM_HITS
    ADD HL, DE
    LD (HL), B
    LD HL, RAM_BLOWS
    ADD HL, DE
    LD (HL), C
    LD A, B
    LD (G_LAST_HIT), A
    LD A, C
    LD (G_LAST_BLW), A
    XOR A
    LD (G_ERR_FLAG), A

    ; Check Victory (4 HITs)!
    LD A, B
    CP 4
    JR NZ, .chk_loss
    LD A, 1
    LD (G_STATE), A         ; WON!!
    LD HL, G_STREAK
    INC (HL)
    LD A, (HL)
    CP 100
    JR C, .sk_ok
    LD (HL), 99
.sk_ok:
    LD HL, G_WINS
    INC (HL)
    LD A, (HL)
    CP 100
    JR C, .wn_ok
    LD (HL), 99
.wn_ok:
    ; Update G_BEST = min(G_BEST, G_CUR_ROW + 1)
    LD A, (G_CUR_ROW)
    INC A
    LD B, A
    LD A, (G_BEST)
    OR A
    JR Z, .set_b
    CP B
    JR C, .win_sfx
.set_b:
    LD A, B
    LD (G_BEST), A
.win_sfx:
    LD A, 4
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET

.chk_loss:
    LD A, (G_CUR_ROW)
    CP 9
    JR C, .next_row
    ; 10th Try Failed -> LOST!
    LD A, 2
    LD (G_STATE), A
    XOR A
    LD (G_STREAK), A
    LD A, 2
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET

.next_row:
    INC A
    LD (G_CUR_ROW), A
    XOR A
    LD (G_CUR_SLOT), A
    LD A, (G_LAST_HIT)
    OR A
    JR NZ, .sfx_h
    LD A, (G_LAST_BLW)
    OR A
    JR NZ, .sfx_b
    LD A, 5                 ; 0/0 dull thud
    JR .sfx_go
.sfx_b:
    LD A, 1                 ; BLOW chime
    JR .sfx_go
.sfx_h:
    LD A, 3                 ; HIT bright double chime
.sfx_go:
    CALL PLAY_SFX
    CALL MM_RENDER_FULL
    RET

GET_CUR_CELL_HL:
    LD A, (G_CUR_ROW)
    ADD A, A
    ADD A, A
    LD HL, G_CUR_SLOT
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_GUESS
    ADD HL, DE
    RET

; ============================================================================
; Mathematically Exact 2-Pass Hit & Blow Evaluator (Handles All Duplicates!)
;   Input:  RAM_SECRET[0..3], RAM_GUESS[G_CUR_ROW*4 + 0..3]
;   Output: B = HITS (0..4), C = BLOWS (0..4)
; ============================================================================
EVAL_HIT_BLOW:
    ; Copy Secret -> RAM_TMP_S, Current Guess -> RAM_TMP_G
    LD HL, RAM_SECRET
    LD DE, RAM_TMP_S
    LD BC, 4
    LDIR
    LD A, (G_CUR_ROW)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_GUESS
    ADD HL, DE
    LD DE, RAM_TMP_G
    LD BC, 4
    LDIR

    LD B, 0                 ; HITS = 0
    LD C, 0                 ; BLOWS = 0

    ; Pass 1: Exact position matches (HITs)
    LD HL, RAM_TMP_G
    LD DE, RAM_TMP_S
    LD A, 4
    LD (TMP_0), A
.p1_l:
    LD A, (DE)
    CP (HL)
    JR NZ, .p1_n
    INC B                   ; HITS++
    LD (HL), 0              ; mark guess slot consumed
    LD A, $FF
    LD (DE), A              ; mark secret slot consumed
.p1_n:
    INC HL
    INC DE
    LD A, (TMP_0)
    DEC A
    LD (TMP_0), A
    JR NZ, .p1_l

    ; Pass 2: Color-only matches (BLOWs) on remaining unconsumed slots
    LD HL, RAM_TMP_G
    LD A, 4
    LD (TMP_0), A
.p2_i:
    LD A, (HL)
    OR A
    JR Z, .p2_in            ; already consumed as HIT
    LD DE, RAM_TMP_S
    LD A, 4
    LD (TMP_1), A
.p2_j:
    LD A, (DE)
    CP (HL)
    JR NZ, .p2_jn
    INC C                   ; BLOWS++
    LD A, $FF
    LD (DE), A              ; consume secret slot so it can NEVER be double-counted!
    JR .p2_in               ; break inner loop!
.p2_jn:
    INC DE
    LD A, (TMP_1)
    DEC A
    LD (TMP_1), A
    JR NZ, .p2_j
.p2_in:
    INC HL
    LD A, (TMP_0)
    DEC A
    LD (TMP_0), A
    JR NZ, .p2_i
    RET

; ============================================================================
; Full-Screen 32x24 Mastermind Decoder Board Renderer + 60-Col Slim Font!
; ============================================================================
MM_RENDER_FULL:
    ; 1) Clear PNT to Dark Slate Backdrop (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 16 divider, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Assign Full-Width 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 2  (Bank 0 192..223): Static Vault & Palette Header
    ;   Row 18 (Bank 2 128..159): Turn / Win / Loss Banner
    ;   Row 19 (Bank 2 160..191): Last Guess Breakdown
    ;   Row 20 (Bank 2 192..223): Mode / Rule Info
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 2*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 18*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 19*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; 2) Draw Secret Code Vault on Row 3 (cols 5..6, 8..9, 11..12, 14..15 + pin lock cols 17..20)
    LD HL, RAM_PNT + 3*32 + 1
    LD (HL), 7              ; Left gold bar
    LD HL, RAM_PNT + 3*32 + 16
    LD (HL), 7              ; Divider
    LD HL, RAM_PNT + 3*32 + 21
    LD (HL), 7              ; Right gold bar
    LD B, 0                 ; slot 0..3
.sv_l:
    LD A, (G_STATE)
    OR A
    JR Z, .sv_hid
    ; Revealed secret color!
    LD E, B
    LD D, 0
    LD HL, RAM_SECRET
    ADD HL, DE
    LD A, (HL)
    CALL COLOR_TO_TILE_L
    JR .sv_put
.sv_hid:
    LD A, 28                ; [?] Hidden Vault Capsule
.sv_put:
    LD C, A                 ; left tile
    LD A, B
    ADD A, B
    ADD A, B                ; B*3
    ADD A, 5                ; col = 5 + B*3
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 3*32
    ADD HL, DE
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    INC B
    LD A, B
    CP 4
    JR C, .sv_l

    ; Vault right indicator (cols 17..20): 4 Red HIT pins on Win, 4 empty dots otherwise
    LD A, (G_STATE)
    CP 1
    LD A, 13
    JR Z, .sv_p
    LD A, 12
.sv_p:
    LD (RAM_PNT + 3*32 + 17), A
    LD (RAM_PNT + 3*32 + 18), A
    LD (RAM_PNT + 3*32 + 19), A
    LD (RAM_PNT + 3*32 + 20), A

    ; 3) Draw Decoder Board Borders (Row 4 Top & Row 15 Bottom, cols 1..21)
    LD A, 4
    LD (RAM_PNT + 4*32 + 1), A
    LD A, 6
    LD (RAM_PNT + 4*32 + 21), A
    LD A, 8
    LD (RAM_PNT + 15*32 + 1), A
    LD A, 9
    LD (RAM_PNT + 15*32 + 21), A
    LD HL, RAM_PNT + 4*32 + 2
    LD DE, RAM_PNT + 4*32 + 3
    LD BC, 18
    LD (HL), 5
    LDIR
    LD HL, RAM_PNT + 15*32 + 2
    LD DE, RAM_PNT + 15*32 + 3
    LD BC, 18
    LD (HL), 5
    LDIR

    ; 4) Render All 10 Decoder Rows (Row 0..9 -> Screen Rows 5..14)
    LD B, 0                 ; row 0..9
.dr_l:
    PUSH BC
    ; Compute row base in RAM_PNT: (5 + B) * 32
    LD A, B
    ADD A, 5
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE              ; HL = RAM_PNT + (5+B)*32

    ; Clear cols 2..20 to solid black (tile 1) inside board
    PUSH HL
    INC HL                  ; col 1
    LD (HL), 7              ; left border
    INC HL                  ; col 2
    ; Active row indicator '▶' if G_STATE==0 and B==G_CUR_ROW!
    LD A, (G_STATE)
    OR A
    JR NZ, .no_arr
    LD A, (G_CUR_ROW)
    CP B
    JR NZ, .no_arr
    LD (HL), 15             ; Yellow ▶
    JR .dn_arr
.no_arr:
    LD (HL), 1
.dn_arr:
    INC HL                  ; col 3 = row number '1'..'10' (tiles 30..39)
    LD A, B
    ADD A, 30
    LD (HL), A
    INC HL                  ; col 4 = spacer
    LD (HL), 1
    POP HL                  ; restore row start

    ; Draw 4 Pegs at cols 5..6, 8..9, 11..12, 14..15
    PUSH HL
    LD DE, 5
    ADD HL, DE              ; HL = col 5
    ; Guess pointer = RAM_GUESS + B*4
    LD A, B
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, RAM_GUESS
    ADD IX, DE
    LD C, 4
.dp_l:
    LD A, (IX+0)
    INC IX
    CALL COLOR_TO_TILE_L    ; -> A = left tile (10 if empty, else 16+2*(c-1))
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    LD (HL), 1              ; spacer col (or col 16 overwritten next)
    INC HL
    DEC C
    JR NZ, .dp_l
    POP HL

    ; Col 16 = divider, Col 21 = right border
    PUSH HL
    LD DE, 16
    ADD HL, DE
    LD (HL), 7
    INC HL                  ; col 17..20 = 4 Feedback Pins!
    LD E, B
    LD D, 0
    LD IX, RAM_HITS
    ADD IX, DE
    LD A, (IX+0)
    CP $FF
    JR NZ, .has_fb
    ; Unchecked row -> 4 empty dots (tile 12)
    LD (HL), 12
    INC HL
    LD (HL), 12
    INC HL
    LD (HL), 12
    INC HL
    LD (HL), 12
    INC HL
    JR .fb_end
.has_fb:
    ; Put A Red HITs (13), then BLOWs White ○ (14), then empty dots (12) up to 4!
    LD D, A                 ; D = hits
    LD IX, RAM_BLOWS
    LD A, B
    LD C, A
    PUSH DE
    LD E, C
    LD D, 0
    ADD IX, DE
    POP DE
    LD E, (IX+0)            ; E = blows
    LD C, 4
.fp_l:
    LD A, D
    OR A
    JR Z, .fp_blw
    DEC D
    LD (HL), 13             ; Red ● HIT
    JR .fp_nx
.fp_blw:
    LD A, E
    OR A
    JR Z, .fp_emp
    DEC E
    LD (HL), 14             ; White ○ BLOW
    JR .fp_nx
.fp_emp:
    LD (HL), 12             ; Empty dot
.fp_nx:
    INC HL
    DEC C
    JR NZ, .fp_l
.fb_end:
    LD (HL), 7              ; col 21 right border
    POP HL

    POP BC
    INC B
    LD A, B
    CP 10
    JP C, .dr_l

    ; 5) Draw Right Panel: 6-Color Palette Capsules (Rows 3..8, cols 23..30) + Pin Key (Rows 10..15)
    ;    Row 3: Color 1 (16,17) + Bank0 128..133 ("RED")
    LD A, 16
    LD (RAM_PNT + 3*32 + 23), A
    INC A
    LD (RAM_PNT + 3*32 + 24), A
    LD HL, RAM_PNT + 3*32 + 25
    LD A, 128
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 4: Color 2 (18,19) + Bank0 134..139 ("BLUE")
    LD A, 18
    LD (RAM_PNT + 4*32 + 23), A
    INC A
    LD (RAM_PNT + 4*32 + 24), A
    LD HL, RAM_PNT + 4*32 + 25
    LD A, 134
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 5: Color 3 (20,21) + Bank0 140..145 ("GREEN")
    LD A, 20
    LD (RAM_PNT + 5*32 + 23), A
    INC A
    LD (RAM_PNT + 5*32 + 24), A
    LD HL, RAM_PNT + 5*32 + 25
    LD A, 140
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 6: Color 4 (22,23) + Bank0 146..151 ("YELLOW")
    LD A, 22
    LD (RAM_PNT + 6*32 + 23), A
    INC A
    LD (RAM_PNT + 6*32 + 24), A
    LD HL, RAM_PNT + 6*32 + 25
    LD A, 146
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 7: Color 5 (24,25) + Bank0 152..157 ("MAGENTA")
    LD A, 24
    LD (RAM_PNT + 7*32 + 23), A
    INC A
    LD (RAM_PNT + 7*32 + 24), A
    LD HL, RAM_PNT + 7*32 + 25
    LD A, 152
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 8: Color 6 (26,27) + Bank1 128..133 ("CYAN")
    LD A, 26
    LD (RAM_PNT + 8*32 + 23), A
    INC A
    LD (RAM_PNT + 8*32 + 24), A
    LD HL, RAM_PNT + 8*32 + 25
    LD A, 128
    LD B, 6
    CALL FILL_SEQ_N

    ;    Row 10: "PIN KEY:" (Bank1 136..143)
    LD HL, RAM_PNT + 10*32 + 23
    LD A, 136
    LD B, 8
    CALL FILL_SEQ_N
    ;    Row 11: Red ● (13) + "HIT=EXACT" (Bank1 144..150)
    LD A, 13
    LD (RAM_PNT + 11*32 + 23), A
    LD HL, RAM_PNT + 11*32 + 24
    LD A, 144
    LD B, 7
    CALL FILL_SEQ_N
    ;    Row 12: White ○ (14) + "BLOW=COL" (Bank1 152..158)
    LD A, 14
    LD (RAM_PNT + 12*32 + 23), A
    LD HL, RAM_PNT + 12*32 + 24
    LD A, 152
    LD B, 7
    CALL FILL_SEQ_N
    ;    Row 14: Dynamic Best Try / Wins (Bank1 160..167)
    LD HL, RAM_PNT + 14*32 + 23
    LD A, 160
    LD B, 8
    CALL FILL_SEQ_N
    ;    Row 15: "4 HIT = WIN!" (Bank1 168..175)
    LD HL, RAM_PNT + 15*32 + 23
    LD A, 168
    LD B, 8
    CALL FILL_SEQ_N

    ; 6) Render Dynamic 60-Col Slim Font Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_BEST_PANEL_SLIM
    CALL RENDER_STATUS_ROWS_SLIM

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Map color 0..6 -> Left Tile ID (0->10 empty socket, 1..6->16,18,20,22,24,26)
COLOR_TO_TILE_L:
    OR A
    LD A, 10
    RET Z
    DEC A
    ADD A, A
    ADD A, 16
    RET

; Wait: preserve A when non-zero! Fix:
; (Oops! Caught that before assembling! Let's write COLOR_TO_TILE_L cleanly right below!)
"""

# Let's double check COLOR_TO_TILE_L cleanly by fixing it directly in the string!
def make_mastermind_z80_clean():
    s = make_mastermind_z80()
    bad = """COLOR_TO_TILE_L:
    OR A
    LD A, 10
    RET Z
    DEC A
    ADD A, A
    ADD A, 16
    RET

; Wait: preserve A when non-zero! Fix:
; (Oops! Caught that before assembling! Let's write COLOR_TO_TILE_L cleanly right below!)"""
    good = """COLOR_TO_TILE_L:
    OR A
    JR NZ, .ct_c
    LD A, 10
    RET
.ct_c:
    DEC A
    ADD A, A
    ADD A, 16
    RET"""
    assert bad in s
    s = s.replace(bad, good)
    s += """
RENDER_TOP_HUD_SLIM:
    ; Exact tile-aligned multi-color 60-Col Slim HUD (Zero color bleed!):
    ;   col 0..7   (x=4):   MASTERMIND  (White $F1)
    ;   col 8..14  (x=64):  TRY:01/10   (Cyan  $71)
    ;   col 15..23 (x=120): MODE:UNIQUE (Yellow $B1)
    ;   col 24..31 (x=192): STREAK:00   (Green $31)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    ; TRY:XX/10 at x=64 (col 8)
    LD DE, RAM_STR_BUF
    LD HL, STR_TRY_L
    CALL APP_STR_DE
    LD A, (G_CUR_ROW)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_SL10
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    ; MODE:UNIQUE / CLASSIC at x=120 (col 15)
    LD A, (G_MODE)
    OR A
    LD HL, STR_M_UNQ
    JR Z, .rm1
    LD HL, STR_M_CLS
.rm1:
    LD B, 120
    CALL SLIM_DRAW_STR

    ; STREAK:XX at x=192 (col 24)
    LD DE, RAM_STR_BUF
    LD HL, STR_STK_L
    CALL APP_STR_DE
    LD A, (G_STREAK)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 192
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 7*8
    LD A, $71               ; Cyan TRY:01/10
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 15)*8
    LD BC, 9*8
    LD A, $B1               ; Bright Yellow MODE
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 24)*8
    LD BC, 8*8
    LD A, $31               ; Light Green STREAK
    CALL VDP_FILLVM
    EI
    RET

RENDER_BEST_PANEL_SLIM:
    ; Bank 1 tiles 160..167 (8 tiles = 64B): "BEST: --" or "BEST: 04 TRY"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_BEST_L
    CALL APP_STR_DE
    LD A, (G_BEST)
    OR A
    JR NZ, .rb_num
    LD HL, STR_DASH2
    CALL APP_STR_DE
    JR .rb_up
.rb_num:
    CALL APP_DEC2_DE
    LD HL, STR_TRYS
    CALL APP_STR_DE
.rb_up:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 160*8
    LD BC, 64
    LD A, $71
    CALL SLIM_UPLOAD_N
    RET

RENDER_STATUS_ROWS_SLIM:
    ; --- Row 18 (Bank 2 128..159): Primary Status / Win / Loss Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    CP 1
    JR NZ, .rs_chk2
    ; WON!
    LD HL, STR_WIN_1
    CALL APP_STR_DE
    LD A, (G_CUR_ROW)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_WIN_2
    CALL APP_STR_DE
    LD C, $31               ; Light Green victory!
    JR .rs_up18
.rs_chk2:
    CP 2
    JR NZ, .rs_play
    ; LOST!
    LD HL, STR_LOSE
    CALL APP_STR_DE
    LD C, $91               ; Light Red reveal notice
    JR .rs_up18
.rs_play:
    LD A, (G_ERR_FLAG)
    OR A
    JR Z, .rs_norm
    LD HL, STR_ERR_INC
    CALL APP_STR_DE
    LD C, $91               ; Light Red warning
    JR .rs_up18
.rs_norm:
    LD HL, STR_TURN_1
    CALL APP_STR_DE
    LD A, (G_CUR_ROW)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_TURN_2
    CALL APP_STR_DE
    LD C, $B1               ; Bright Yellow active prompt
.rs_up18:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 19 (Bank 2 160..191): Last Guess Numeric Breakdown ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LAST_ROW)
    CP $FF
    JR NZ, .r19_has
    LD HL, STR_NO_LAST
    CALL APP_STR_DE
    LD C, $E1               ; Gray hint
    JR .r19_up
.r19_has:
    LD HL, STR_LAST_1
    CALL APP_STR_DE
    LD A, (G_LAST_ROW)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_LAST_2
    CALL APP_STR_DE
    LD A, (G_LAST_HIT)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_LAST_3
    CALL APP_STR_DE
    LD A, (G_LAST_BLW)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_LAST_4
    CALL APP_STR_DE
    LD C, $71               ; Cyan breakdown
.r19_up:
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

    ; --- Row 20 (Bank 2 192..223): Mode & Rules ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_MODE)
    OR A
    LD HL, STR_RULE_UNQ
    JR Z, .r20_s
    LD HL, STR_RULE_CLS
.r20_s:
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD BC, 256
    LD A, $E1               ; Clean light gray rule bar
    CALL SLIM_UPLOAD_N
    RET

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine (Supports Arbitrary Tile Strip Widths!)
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

; Upload BC bytes of RAM_SLIM to PGT at DE and fill PCT at DE+$2000 with color A!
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

; ============================================================================
; Sprites: 16x8 Active Slot Bracket Frame (2 sprites: '[' + ']')
; ============================================================================
MM_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end

    ; Y = (5 + G_CUR_ROW)*8 - 1
    LD A, (G_CUR_ROW)
    ADD A, 5
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD B, A
    ; X = (5 + G_CUR_SLOT*3)*8
    LD A, (G_CUR_SLOT)
    LD C, A
    ADD A, C
    ADD A, C
    ADD A, 5
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    ; Blink color: Bright Yellow ($0B) <-> Cyan ($07)
    LD A, (V_FRAME)
    AND 16
    LD D, $0B
    JR Z, .sc1
    LD D, $07
.sc1:
    ; Sprite 0: Left bracket '['
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), D
    INC HL
    ; Sprite 1: Right bracket ']'
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), D
    INC HL

.sat_end:
    LD (HL), $D0
    RET

MM_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 12
    OTIR
    RET

; ============================================================================
; Input ([ARW], [SPACE]/[Z], Direct [1]..[6], [M] Mode, [R] Reset), PSG, RNG, VDP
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
    LD (V_KEY_NUM), A

    ; Row 0: Direct digits '1'..'6' (bits 1..6, active low!)
    XOR A
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (V_KEY_NUM), A
    JR .dn_num
.n2: BIT 2, B
    JR NZ, .n3
    LD A, 2
    LD (V_KEY_NUM), A
    JR .dn_num
.n3: BIT 3, B
    JR NZ, .n4
    LD A, 3
    LD (V_KEY_NUM), A
    JR .dn_num
.n4: BIT 4, B
    JR NZ, .n5
    LD A, 4
    LD (V_KEY_NUM), A
    JR .dn_num
.n5: BIT 5, B
    JR NZ, .n6
    LD A, 5
    LD (V_KEY_NUM), A
    JR .dn_num
.n6: BIT 6, B
    JR NZ, .dn_num
    LD A, 6
    LD (V_KEY_NUM), A
.dn_num:

    ; Row 8: Arrows + SPACE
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
    ; Row 5: Z
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    ; Row 4: M (bit 2), R (bit 7)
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
    ; Joystick 1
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

MM_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 5
    JP Z, .s5
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Error / Defeat low buzz
    LD A, 4
    LD E, $B0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    ; Peg pop / BLOW chime
    LD A, 4
    LD E, $54
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; HIT bright chime
    LD A, 4
    LD E, $34
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    ; Victory rising arpeggio!
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $24
    JR .vg
.v2: LD E, $2E
    JR .vg
.v1: LD E, $3A
.vg:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s5:
    ; 0 HIT / 0 BLOW dull thud
    LD A, 4
    LD E, $20
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s6:
    ; Cursor tick
    LD A, 4
    LD E, $28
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
    ADD A, 23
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
STR_TITLE:     DB "MASTERMIND", 0
STR_TRY_L:     DB "TRY:", 0
STR_SL10:      DB "/10", 0
STR_M_UNQ:     DB "MODE:UNIQUE", 0
STR_M_CLS:     DB "MODE:CLASSIC", 0
STR_STK_L:     DB "STREAK:", 0

STR_HDR_VAULT: DB "SECRET CODE VAULT", 0
STR_HDR_PAL:   DB "COLORS [1-6]", 0
STR_COL_1:     DB "RED", 0
STR_COL_2:     DB "BLUE", 0
STR_COL_3:     DB "GREEN", 0
STR_COL_4:     DB "YELLOW", 0
STR_COL_5:     DB "MAGENTA", 0
STR_COL_6:     DB "CYAN", 0
STR_PIN_HDR:   DB "PIN KEY:", 0
STR_PIN_HIT:   DB "HIT=EXACT", 0
STR_PIN_BLW:   DB "BLOW=COL", 0
STR_BEST_L:    DB "BEST: ", 0
STR_DASH2:     DB "--", 0
STR_TRYS:      DB " TRY", 0
STR_GOAL_WIN:  DB "4 HIT = WIN!", 0

STR_TURN_1:    DB "ROW ", 0
STR_TURN_2:    DB ": PICK 4 PEGS [1-6 / UP-DN] & [SPACE] TO CHECK!", 0
STR_ERR_INC:   DB "FILL ALL 4 PEG SLOTS BEFORE CHECKING YOUR GUESS!", 0
STR_WIN_1:     DB "CODE CRACKED IN ", 0
STR_WIN_2:     DB " TRIES!! PRESS [SPACE] FOR NEW CODE!", 0
STR_LOSE:      DB "OUT OF TRIES! SECRET CODE REVEALED -- [SPACE] RETRY!", 0

STR_NO_LAST:   DB "DEDUCE THE 4-PEG SECRET CODE WITHIN 10 ATTEMPTS!", 0
STR_LAST_1:    DB "LAST GUESS #", 0
STR_LAST_2:    DB ":  ", 0
STR_LAST_3:    DB " HIT (EXACT)  +  ", 0
STR_LAST_4:    DB " BLOW (COLOR ONLY)", 0

STR_RULE_UNQ:  DB "RULE: UNIQUE (NO DUPLICATES) -- [M] SWITCH TO CLASSIC", 0
STR_RULE_CLS:  DB "RULE: CLASSIC (DUPLICATES OK) -- [M] SWITCH TO UNIQUE", 0
STR_GUIDE:     DB "[L/R] SLOT  [U/D,1-6] PEG  [SPACE] CHECK  [M] MODE  [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/mastermind_assets/mm_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/mastermind_assets/mm_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/mastermind_assets/mm_pct.bin"
"""
    return s

def build_mastermind():
    src = make_mastermind_z80_clean()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_mastermind.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_mastermind.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_mastermind.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_mastermind()
