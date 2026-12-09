#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#2) — RENJU 8x8 (15x15 Board, MSX1 SCREEN 2 32KB Flat ROM)
Authentic Renju / Gomoku on MSX1 SCREEN 2 showcasing 8x8 single-tile high-density playfield:
  - Full 15x15 (225 intersections) Kaya-wood board in 120x120px (1 intersection = 1x1 8x8 tile!)
  - Column labels A..O below board, Black/White emblems + turn star on side panels, Bank 2 HUD
  - Complete Renju rules for Black: Overline (6+), Double-Four (4-4), Double-Three (3-3) forbidden detection
    (Exact-5 always takes precedence over forbidden moves!), plus live red-X cursor warning!
  - Rule toggle [F]: RENJU (forbidden ON) <-> GOMOKU (free 5+); Mode toggle [M]: 1P-CPU <-> 2P-VS
  - Smart Z80 4-axis Offense/Defense Pattern-Evaluating CPU AI (blocks open-3/4, builds 4-3 combos!)
  - Winning 5-in-a-row BG highlight (zero sprite-limit flicker!) + Last-Move red center sprite marker
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_renju_z80():
    return """; PJ06 RENJU 8x8 — 15x15 Classic Renju / Gomoku (MSX1 SCREEN 2 32KB Flat ROM)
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

RAM_HUD_PGT EQU $C000   ; 2048B Bank 2 HUD
RAM_BOARD   EQU $C800   ; 256B board (16-col stride: addr = $C800 | (r<<4) | c)
                        ;   0=empty, 1=Black, 2=White, 3=WinBlack, 4=WinWhite
RAM_PNT     EQU $C900   ; 512B upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CB00   ; 16B SAT buffer (2 sprites + $D0)

VAR_BASE    EQU $CB20
V_FRAME     EQU $CB20
V_RNG       EQU $CB21
V_KEY_L     EQU $CB22
V_KEY_R     EQU $CB23
V_KEY_U     EQU $CB24
V_KEY_D     EQU $CB25
V_KEY_ACT   EQU $CB26
V_KEY_MODE  EQU $CB27
V_KEY_RULE  EQU $CB28
V_KEY_RST   EQU $CB29
V_OLD_ACT   EQU $CB2A
V_OLD_MODE  EQU $CB2B
V_OLD_RULE  EQU $CB2C
V_OLD_RST   EQU $CB2D
V_REP_TMR   EQU $CB2E

CUR_R       EQU $CB30   ; 0..14
CUR_C       EQU $CB31   ; 0..14
CUR_FORB    EQU $CB32   ; 0=OK, 1=6+, 2=4-4, 3=3-3
G_TURN      EQU $CB33   ; 1=Black, 2=White
G_MODE      EQU $CB34   ; 0=1P-CPU, 1=2P-VS
G_RULE      EQU $CB35   ; 0=RENJU (Black forbidden ON), 1=GOMOKU (Free)
G_STATE     EQU $CB36   ; 0=INPUT, 1=CPU_WAIT, 2=GAME_OVER
G_MOVES     EQU $CB37   ; Total stones placed (0..225)
G_LAST_R    EQU $CB38   ; $FF = none
G_LAST_C    EQU $CB39
G_CPU_TMR   EQU $CB3A
HUD_DIRTY   EQU $CB3B

; Line scan & Forbidden/AI scratch
LN_LEN      EQU $CB40
LN_OPEN     EQU $CB41
LN_JF       EQU $CB42   ; forward jump-contiguous stone count (after 1 gap)
LN_JB       EQU $CB43   ; backward jump-contiguous stone count (after 1 gap)
LN_JOF      EQU $CB44   ; forward jump end open (0/1)
LN_JOB      EQU $CB45   ; backward jump end open (0/1)
LN_OF       EQU $CB46   ; forward immediate end open (0/1)
LN_OB       EQU $CB47   ; backward immediate end open (0/1)

FB_FIVE     EQU $CB48
FB_OVL      EQU $CB49
FB_FOURS    EQU $CB4A
FB_THREES   EQU $CB4B

AI_BEST_R   EQU $CB4C
AI_BEST_C   EQU $CB4D
AI_BEST_LO  EQU $CB4E
AI_BEST_HI  EQU $CB4F
AI_CUR_R    EQU $CB50
AI_CUR_C    EQU $CB51
AI_PLR      EQU $CB52
AI_OPP      EQU $CB53
AI_FOURS    EQU $CB54
AI_THREES   EQU $CB55
AI_IS_DEF   EQU $CB56
AI_ECOL     EQU $CB57

SFX_TMR     EQU $CB58
SFX_TYPE    EQU $CB59
TW_ACTIVE   EQU $CB5A
TW_IDX      EQU $CB5B
TW_X        EQU $CB5C
TW_TMR      EQU $CB5D
LOG_BUF_0   EQU $CB60
LOG_BUF_1   EQU $CB94
LOG_BUF_2   EQU $CBC8

TMP_0       EQU $CC00
TMP_1       EQU $CC01
TMP_2       EQU $CC02
TMP_3       EQU $CC03
TMP_4       EQU $CC04
TMP_5       EQU $CC05
TMP_6       EQU $CC06
TMP_7       EQU $CC07
TMP_8       EQU $CC08
NUM_STR     EQU $CC10
DYN_MSG     EQU $CC20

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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL RNJ_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL RNJ_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL RNJ_CHECK_CTRL
    CALL RNJ_TICK_STATE
    CALL RNJ_BUILD_SAT
    CALL RNJ_PSG_UPDATE
    JP MAIN_LOOP

RNJ_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00DF
    LD (HL), 0
    LDIR
    LD A, $6D
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A          ; 0 = 1P vs CPU
    LD (G_RULE), A          ; 0 = RENJU (forbidden ON)
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL RNJ_NEW_MATCH
    RET

RNJ_NEW_MATCH:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD A, 7
    LD (CUR_R), A           ; Start cursor at Tengen H8 (7,7)
    LD (CUR_C), A
    XOR A
    LD (CUR_FORB), A
    LD (G_STATE), A
    LD (G_MOVES), A
    LD A, 1
    LD (G_TURN), A          ; Black goes first
    LD A, $FF
    LD (G_LAST_R), A
    LD (G_LAST_C), A

    CALL RNJ_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

RNJ_CHECK_CTRL:
    ; Reset [R]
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
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL RNJ_NEW_MATCH
    RET
.chk_m:
    ; Mode Toggle [M]
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    JR Z, .chk_f
    LD A, C
    OR A
    JR NZ, .chk_f
    LD A, (G_MODE)
    XOR 1
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .m_cpu
    LD HL, MSG_M2P
    JR .m_go
.m_cpu:
    LD HL, MSG_M1P
.m_go:
    CALL LOG_PUSH
    CALL RNJ_NEW_MATCH
    RET
.chk_f:
    ; Rule Toggle [F]: RENJU <-> GOMOKU
    LD A, (V_KEY_RULE)
    LD B, A
    LD A, (V_OLD_RULE)
    LD C, A
    LD A, B
    LD (V_OLD_RULE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_RULE)
    XOR 1
    LD (G_RULE), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .f_rnj
    LD HL, MSG_FGOM
    JR .f_go
.f_rnj:
    LD HL, MSG_FRNJ
.f_go:
    CALL LOG_PUSH
    CALL RNJ_UPDATE_CUR_FORB
    LD A, 1
    LD (HUD_DIRTY), A
    RET

RNJ_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, RNJ_ST_INPUT
    CP 1
    JP Z, RNJ_ST_CPU
    ; State 2: GAME_OVER -> wait for Action button to start rematch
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
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL RNJ_NEW_MATCH
    RET

RNJ_ST_INPUT:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .has_dir
    XOR A
    LD (V_REP_TMR), A
    JR .chk_act
.has_dir:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_mv
    DEC A
    LD (V_REP_TMR), A
    JR .chk_act
.do_mv:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    OR A
    JR NZ, .ml_d
    LD A, 15
.ml_d:
    DEC A
    LD (CUR_C), A
    JR .mv_ok
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    CP 15
    JR C, .mr_s
    XOR A
.mr_s:
    LD (CUR_C), A
    JR .mv_ok
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    OR A
    JR NZ, .mu_d
    LD A, 15
.mu_d:
    DEC A
    LD (CUR_R), A
    JR .mv_ok
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    CP 15
    JR C, .md_s
    XOR A
.md_s:
    LD (CUR_R), A
.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    CALL RNJ_UPDATE_CUR_FORB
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

    ; Check empty at (CUR_R, CUR_C)
    LD A, (CUR_R)
    LD B, A
    LD A, (CUR_C)
    LD C, A
    CALL GET_CELL
    OR A
    JR NZ, .ill_buzz

    ; Check Renju Forbidden move for Black!
    CALL RNJ_UPDATE_CUR_FORB
    LD A, (CUR_FORB)
    OR A
    JR Z, .ok_put
    ; Blocked forbidden move! Log exact reason!
    LD B, A
    LD A, 2
    CALL PLAY_SFX
    LD A, B
    CP 1
    JR Z, .f_ovl
    CP 2
    JR Z, .f_44
    LD HL, MSG_NG33
    JR .f_lg
.f_ovl:
    LD HL, MSG_NG6
    JR .f_lg
.f_44:
    LD HL, MSG_NG44
.f_lg:
    CALL LOG_PUSH
    RET
.ill_buzz:
    LD A, 2
    CALL PLAY_SFX
    RET
.ok_put:
    LD A, (CUR_R)
    LD B, A
    LD A, (CUR_C)
    LD C, A
    CALL RNJ_PLACE_STONE
    RET

RNJ_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    LD A, (AI_BEST_R)
    LD (CUR_R), A
    LD B, A
    LD A, (AI_BEST_C)
    LD (CUR_C), A
    LD C, A
    CALL RNJ_PLACE_STONE
    RET

; Place stone of G_TURN at (B=r, C=c), check win/draw, switch turn!
RNJ_PLACE_STONE:
    LD A, B
    LD (G_LAST_R), A
    LD A, C
    LD (G_LAST_C), A
    LD A, (G_TURN)
    CALL SET_CELL

    LD HL, G_MOVES
    INC (HL)
    LD A, 1
    CALL PLAY_SFX

    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH

    ; Check 5-in-a-row win at (G_LAST_R, G_LAST_C)!
    LD A, (G_LAST_R)
    LD B, A
    LD A, (G_LAST_C)
    LD C, A
    LD A, (G_TURN)
    CALL CHECK_AND_MARK_WIN
    OR A
    JR Z, .no_win

    ; WIN!
    LD A, 2
    LD (G_STATE), A
    CALL RNJ_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_TURN)
    CP 1
    JR NZ, .w_wht
    LD HL, MSG_WIN_B
    JR .w_lg
.w_wht:
    LD HL, MSG_WIN_W
.w_lg:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.no_win:
    ; Check full board draw (225 moves)
    LD A, (G_MOVES)
    CP 225
    JR C, .next_turn
    LD A, 2
    LD (G_STATE), A
    CALL RNJ_RENDER_FULL
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_DRAW
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.next_turn:
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    LD A, (G_MODE)
    OR A
    JR NZ, .to_inp
    LD A, (G_TURN)
    CP 2
    JR NZ, .to_inp
    LD A, 1
    LD (G_STATE), A
    LD A, 12
    LD (G_CPU_TMR), A
    JR .fin_put
.to_inp:
    XOR A
    LD (G_STATE), A
    CALL RNJ_UPDATE_CUR_FORB
.fin_put:
    CALL RNJ_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Update CUR_FORB for current cursor position
RNJ_UPDATE_CUR_FORB:
    XOR A
    LD (CUR_FORB), A
    LD A, (G_STATE)
    OR A
    RET NZ
    LD A, (G_RULE)
    OR A
    RET NZ              ; Gomoku mode -> no forbidden moves!
    LD A, (G_TURN)
    CP 1
    RET NZ              ; White never has forbidden moves!
    LD A, (CUR_R)
    LD B, A
    LD A, (CUR_C)
    LD C, A
    CALL GET_CELL
    OR A
    RET NZ              ; Occupied cell -> not forbidden, just occupied
    CALL CHECK_FORBIDDEN
    LD (CUR_FORB), A
    RET

; ============================================================================
; Board Access Helpers (16-col stride: $C800 | (r<<4) | c)
; GET_CELL: B=r, C=c -> A=val (preserves B,C,D,E)
; ============================================================================
GET_CELL:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    RET

; SET_CELL: B=r, C=c, A=val (preserves B,C,D,E)
SET_CELL:
    PUSH AF
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    POP AF
    LD (HL), A
    RET

; ============================================================================
; SCAN_LINE: Analyze 1 axis (D=dr, E=dc) around (B=r, C=c) as color A (1 or 2)
; Outputs:
;   LN_LEN  = 1 + fwd_contig + bwd_contig
;   LN_OPEN = LN_OF + LN_OB (0..2)
;   LN_OF/LN_OB = immediate end open (0/1)
;   LN_JF/LN_JB = stones after 1 empty gap on + / - side
;   LN_JOF/LN_JOB = whether far end of jump group is open (0/1)
; Preserves: none except IX/IY
; ============================================================================
SCAN_LINE:
    LD (TMP_0), A       ; target color
    LD A, B
    LD (TMP_1), A       ; r0
    LD A, C
    LD (TMP_2), A       ; c0
    LD A, D
    LD (TMP_3), A       ; dr
    LD A, E
    LD (TMP_4), A       ; dc

    ; --- Forward pass (+dr, +dc) ---
    CALL .scan_one_dir
    LD A, (TMP_5)
    LD (TMP_8), A       ; save fwd_contig
    LD A, (TMP_6)
    LD (LN_OF), A
    LD A, (TMP_7)
    LD (LN_JF), A
    LD A, (LN_JOF)
    LD (LN_JOF), A

    ; --- Backward pass (-dr, -dc) ---
    LD A, (TMP_3)
    NEG
    LD D, A
    LD A, (TMP_4)
    NEG
    LD E, A
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_2)
    LD C, A
    LD A, (LN_JOF)
    PUSH AF             ; save fwd LN_JOF
    CALL .scan_one_dir
    LD A, (LN_JOF)
    LD (LN_JOB), A
    POP AF
    LD (LN_JOF), A

    LD A, (TMP_5)       ; bwd_contig
    LD HL, TMP_8        ; fwd_contig
    ADD A, (HL)
    INC A               ; +1 for center stone
    LD (LN_LEN), A

    LD A, (TMP_6)
    LD (LN_OB), A
    LD HL, LN_OF
    ADD A, (HL)
    LD (LN_OPEN), A

    LD A, (TMP_7)
    LD (LN_JB), A
    RET

; Internal helper: scan along (D=dr, E=dc) from (B=r0, C=c0)
; Returns: TMP_5=contig, TMP_6=end_open(0/1), TMP_7=jump_contig, LN_JOF=jump_end_open(0/1)
.scan_one_dir:
    XOR A
    LD (TMP_5), A
    LD (TMP_6), A
    LD (TMP_7), A
    LD (LN_JOF), A
.sd_lp1:
    LD A, B
    ADD A, D
    LD B, A
    CP 15
    RET NC              ; hit board edge -> closed
    LD A, C
    ADD A, E
    LD C, A
    CP 15
    RET NC
    CALL GET_CELL
    LD HL, TMP_0
    CP (HL)
    JR NZ, .sd_gap
    LD HL, TMP_5
    INC (HL)
    JR .sd_lp1
.sd_gap:
    OR A
    RET NZ              ; blocked by opponent stone
    LD A, 1
    LD (TMP_6), A       ; immediate end is open!
    ; Look past this 1 empty gap for jump-four / jump-three!
.sd_lp2:
    LD A, B
    ADD A, D
    LD B, A
    CP 15
    RET NC
    LD A, C
    ADD A, E
    LD C, A
    CP 15
    RET NC
    CALL GET_CELL
    LD HL, TMP_0
    CP (HL)
    JR NZ, .sd_jend
    LD HL, TMP_7
    INC (HL)
    JR .sd_lp2
.sd_jend:
    OR A
    RET NZ
    LD A, 1
    LD (LN_JOF), A      ; jump group's far end is also open!
    RET

AXES_4:
    DB 0, 1,  1, 0,  1, 1,  1, $FF

; ============================================================================
; CHECK_FORBIDDEN: Check if Black (1) placing at empty (B=r, C=c) is forbidden!
; Returns: A = 0 (legal), 1 (Overline 6+), 2 (Double-Four 4-4), 3 (Double-Three 3-3)
; ============================================================================
CHECK_FORBIDDEN:
    LD A, B
    LD (AI_CUR_R), A
    LD A, C
    LD (AI_CUR_C), A
    XOR A
    LD (FB_FIVE), A
    LD (FB_OVL), A
    LD (FB_FOURS), A
    LD (FB_THREES), A

    LD IX, AXES_4
    LD B, 4
.cf_lp:
    PUSH BC
    LD D, (IX+0)
    LD E, (IX+1)
    LD A, (AI_CUR_R)
    LD B, A
    LD A, (AI_CUR_C)
    LD C, A
    LD A, 1             ; Black
    CALL SCAN_LINE

    ; Exact 5 takes precedence over ALL forbidden rules!
    LD A, (LN_LEN)
    CP 5
    JR NZ, .cf_ov
    LD A, 1
    LD (FB_FIVE), A
    JP .cf_n
.cf_ov:
    ; Overline (6+)?
    CP 6
    JR C, .cf_f4
    LD A, 1
    LD (FB_OVL), A
    JP .cf_n
.cf_f4:
    ; Check Straight Four (len==4 && open>=1)
    CP 4
    JR NZ, .cf_jf
    LD A, (LN_OPEN)
    OR A
    JR Z, .cf_jf
    LD HL, FB_FOURS
    INC (HL)
    JP .cf_n
.cf_jf:
    ; Check Jump Four on forward side: (LN_JF > 0 && LN_LEN + LN_JF == 4)
    LD A, (LN_JF)
    OR A
    JR Z, .cf_jb
    LD HL, LN_LEN
    ADD A, (HL)
    CP 4
    JR NZ, .cf_jb
    LD HL, FB_FOURS
    INC (HL)
.cf_jb:
    ; Check Jump Four on backward side: (LN_JB > 0 && LN_LEN + LN_JB == 4)
    LD A, (LN_JB)
    OR A
    JR Z, .cf_t3
    LD HL, LN_LEN
    ADD A, (HL)
    CP 4
    JR NZ, .cf_t3
    LD HL, FB_FOURS
    INC (HL)
    JP .cf_n
.cf_t3:
    ; Check Straight Open Three (len==3 && open==2)
    LD A, (LN_LEN)
    CP 3
    JR NZ, .cf_jt
    LD A, (LN_OPEN)
    CP 2
    JR NZ, .cf_jt
    ; Must not be adjacent-blocked into overline (jump stones == 0)
    LD A, (LN_JF)
    LD HL, LN_JB
    OR (HL)
    JR NZ, .cf_n
    LD HL, FB_THREES
    INC (HL)
    JR .cf_n
.cf_jt:
    ; Check Jump Open Three forward: LN_JF > 0 && LN_LEN + LN_JF == 3 && LN_OB == 1 && LN_JOF == 1
    LD A, (LN_JF)
    OR A
    JR Z, .cf_jtb
    LD HL, LN_LEN
    ADD A, (HL)
    CP 3
    JR NZ, .cf_jtb
    LD A, (LN_OB)
    OR A
    JR Z, .cf_jtb
    LD A, (LN_JOF)
    OR A
    JR Z, .cf_jtb
    LD HL, FB_THREES
    INC (HL)
    JR .cf_n
.cf_jtb:
    ; Check Jump Open Three backward: LN_JB > 0 && LN_LEN + LN_JB == 3 && LN_OF == 1 && LN_JOB == 1
    LD A, (LN_JB)
    OR A
    JR Z, .cf_n
    LD HL, LN_LEN
    ADD A, (HL)
    CP 3
    JR NZ, .cf_n
    LD A, (LN_OF)
    OR A
    JR Z, .cf_n
    LD A, (LN_JOB)
    OR A
    JR Z, .cf_n
    LD HL, FB_THREES
    INC (HL)

.cf_n:
    INC IX
    INC IX
    POP BC
    DEC B
    JP NZ, .cf_lp

    ; Final forbidden decision:
    LD A, (FB_FIVE)
    OR A
    JR Z, .cf_r1
    XOR A               ; Exact 5 wins -> NOT forbidden!
    RET
.cf_r1:
    LD A, (FB_OVL)
    OR A
    JR Z, .cf_r2
    LD A, 1             ; Overline (6+)
    RET
.cf_r2:
    LD A, (FB_FOURS)
    CP 2
    JR C, .cf_r3
    LD A, 2             ; Double-Four (4-4)
    RET
.cf_r3:
    LD A, (FB_THREES)
    CP 2
    JR C, .cf_ok
    LD A, 3             ; Double-Three (3-3)
    RET
.cf_ok:
    XOR A
    RET

; ============================================================================
; CHECK_AND_MARK_WIN: Check if stone placed at (B=r, C=c) of color A wins!
; If win -> marks winning stones as 3 (Black) or 4 (White) and returns A=1, else A=0
; ============================================================================
CHECK_AND_MARK_WIN:
    LD (AI_PLR), A
    LD A, B
    LD (AI_CUR_R), A
    LD A, C
    LD (AI_CUR_C), A

    LD IX, AXES_4
    LD B, 4
.cw_lp:
    PUSH BC
    LD D, (IX+0)
    LD E, (IX+1)
    LD A, (AI_CUR_R)
    LD B, A
    LD A, (AI_CUR_C)
    LD C, A
    LD A, (AI_PLR)
    CALL SCAN_LINE

    LD A, (LN_LEN)
    CP 5
    JR C, .cw_n
    ; In RENJU mode, Black requires exact 5 (though forbidden check already blocked 6+)
    LD A, (G_RULE)
    OR A
    JR NZ, .cw_yes
    LD A, (AI_PLR)
    CP 1
    JR NZ, .cw_yes
    LD A, (LN_LEN)
    CP 5
    JR NZ, .cw_n

.cw_yes:
    ; Highlight winning line along (IX+0, IX+1)!
    LD A, (AI_PLR)
    ADD A, 2            ; 3=WinBlack, 4=WinWhite
    LD (TMP_8), A
    LD A, (AI_CUR_R)
    LD B, A
    LD A, (AI_CUR_C)
    LD C, A
    LD A, (TMP_8)
    CALL SET_CELL
    ; Mark forward
    LD D, (IX+0)
    LD E, (IX+1)
    CALL .mark_dir
    ; Mark backward
    LD A, (IX+0)
    NEG
    LD D, A
    LD A, (IX+1)
    NEG
    LD E, A
    LD A, (AI_CUR_R)
    LD B, A
    LD A, (AI_CUR_C)
    LD C, A
    CALL .mark_dir
    POP BC
    LD A, 1
    RET

.cw_n:
    INC IX
    INC IX
    POP BC
    DEC B
    JP NZ, .cw_lp
    XOR A
    RET

.mark_dir:
.md_lp:
    LD A, B
    ADD A, D
    LD B, A
    CP 15
    RET NC
    LD A, C
    ADD A, E
    LD C, A
    CP 15
    RET NC
    CALL GET_CELL
    LD HL, AI_PLR
    CP (HL)
    RET NZ
    LD A, (TMP_8)
    CALL SET_CELL
    JR .md_lp

; ============================================================================
; Smart Z80 4-Axis Offense/Defense Pattern-Evaluating Renju CPU AI
; Scans all 225 cells (skipping isolated cells >2 away from any stone)
; Stores best (r, c) in AI_BEST_R, AI_BEST_C
; ============================================================================
CPU_CHOOSE_MOVE:
    ; If board is empty -> play Tengen (7, 7)!
    LD A, (G_MOVES)
    OR A
    JR NZ, .ai_go
    LD A, 7
    LD (AI_BEST_R), A
    LD (AI_BEST_C), A
    RET

.ai_go:
    LD A, (G_TURN)
    LD (AI_PLR), A
    XOR 3
    LD (AI_OPP), A
    XOR A
    LD (AI_BEST_LO), A
    LD (AI_BEST_HI), A
    LD A, 7
    LD (AI_BEST_R), A
    LD (AI_BEST_C), A

    LD B, 0             ; r = 0..14
.ai_rlp:
    LD C, 0             ; c = 0..14
.ai_clp:
    PUSH BC
    CALL GET_CELL
    OR A
    JP NZ, .ai_sk       ; Occupied -> skip

    ; Fast proximity check: skip if no stone in 5x5 neighborhood!
    CALL HAS_NEIGHBOR
    OR A
    JP Z, .ai_sk

    ; Evaluate OFFENSE (AI_PLR) + DEFENSE (AI_OPP)
    LD A, B
    LD (AI_CUR_R), A
    LD A, C
    LD (AI_CUR_C), A
    XOR A
    LD (AI_IS_DEF), A
    LD A, (AI_PLR)
    CALL AI_EVAL_CELL   ; -> HL = offense score
    PUSH HL

    LD A, 1
    LD (AI_IS_DEF), A
    LD A, (AI_OPP)
    CALL AI_EVAL_CELL   ; -> HL = defense score
    POP DE
    ADD HL, DE          ; HL = offense + defense

    ; Add Center proximity bonus: (14 - |r-7| - |c-7|) + (RNG & 3)
    LD A, (AI_CUR_R)
    SUB 7
    JR NC, .dr_p
    NEG
.dr_p:
    LD D, A
    LD A, (AI_CUR_C)
    SUB 7
    JR NC, .dc_p
    NEG
.dc_p:
    ADD A, D
    LD D, A
    LD A, 14
    SUB D
    JR NC, .cb_ok
    XOR A
.cb_ok:
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (V_RNG)
    AND 3
    LD E, A
    ADD HL, DE

    ; Unsigned compare HL >= AI_BEST
    LD A, (AI_BEST_LO)
    LD E, A
    LD A, (AI_BEST_HI)
    LD D, A
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR C, .ai_sk
    LD A, L
    LD (AI_BEST_LO), A
    LD A, H
    LD (AI_BEST_HI), A
    LD A, (AI_CUR_R)
    LD (AI_BEST_R), A
    LD A, (AI_CUR_C)
    LD (AI_BEST_C), A

.ai_sk:
    POP BC
    INC C
    LD A, C
    CP 15
    JP C, .ai_clp
    INC B
    LD A, B
    CP 15
    JP C, .ai_rlp
    RET

; Check if any stone exists within Chebyshev distance 2 of (B=r, C=c) -> A=1 yes, 0 no
; Preserves B, C!
HAS_NEIGHBOR:
    PUSH BC
    ; r_min = max(0, B-2), r_max = min(14, B+2)
    LD A, B
    SUB 2
    JR NC, .hn_r0
    XOR A
.hn_r0:
    LD D, A             ; cur_r
    LD A, B
    ADD A, 2
    CP 15
    JR C, .hn_r1
    LD A, 14
.hn_r1:
    LD (TMP_0), A       ; r_max
    LD A, C
    SUB 2
    JR NC, .hn_c0
    XOR A
.hn_c0:
    LD (TMP_1), A       ; c_min
    LD A, C
    ADD A, 2
    CP 15
    JR C, .hn_c1
    LD A, 14
.hn_c1:
    LD (TMP_2), A       ; c_max
.hn_rl:
    LD A, (TMP_1)
    LD E, A             ; cur_c
.hn_cl:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR E
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .hn_yes
    INC E
    LD A, (TMP_2)
    CP E
    JR NC, .hn_cl
    INC D
    LD A, (TMP_0)
    CP D
    JR NC, .hn_rl
    POP BC
    XOR A
    RET
.hn_yes:
    POP BC
    LD A, 1
    RET

; Evaluate 4-axis pattern score for placing color A at (AI_CUR_R, AI_CUR_C) -> HL
AI_EVAL_CELL:
    LD (AI_ECOL), A     ; eval_color (safe from SCAN_LINE's TMP_8!)
    LD HL, 0
    PUSH HL             ; accumulator on stack!
    XOR A
    LD (AI_FOURS), A
    LD (AI_THREES), A

    LD IX, AXES_4
    LD B, 4
.ae_lp:
    PUSH BC
    LD D, (IX+0)
    LD E, (IX+1)
    LD A, (AI_CUR_R)
    LD B, A
    LD A, (AI_CUR_C)
    LD C, A
    LD A, (AI_ECOL)
    CALL SCAN_LINE

    LD DE, 0            ; axis score
    LD A, (LN_LEN)
    CP 5
    JR C, .ae_4
    ; 5-in-a-row! Offense=12000, Defense=5500
    LD A, (AI_IS_DEF)
    OR A
    LD DE, 12000
    JP Z, .ae_add
    LD DE, 5500
    JP .ae_add
.ae_4:
    CP 4
    JR NZ, .ae_3
    LD A, (LN_OPEN)
    CP 2
    JR NZ, .ae_4c
    ; Open Four (unstoppable!) Offense=2000, Defense=1400
    LD HL, AI_FOURS
    INC (HL)
    LD A, (AI_IS_DEF)
    OR A
    LD DE, 2000
    JP Z, .ae_add
    LD DE, 1400
    JP .ae_add
.ae_4c:
    CP 1
    JP NZ, .ae_add
    ; Closed Four (forcing!)
    LD HL, AI_FOURS
    INC (HL)
    LD DE, 220
    JP .ae_add
.ae_3:
    CP 3
    JR NZ, .ae_2
    LD A, (LN_OPEN)
    CP 2
    JR NZ, .ae_3c
    ; Open Three! Offense=280, Defense=360 (must block!)
    LD HL, AI_THREES
    INC (HL)
    LD A, (AI_IS_DEF)
    OR A
    LD DE, 280
    JP Z, .ae_add
    LD DE, 360
    JP .ae_add
.ae_3c:
    CP 1
    JR NZ, .ae_jf_chk
    LD DE, 32
    JR .ae_jf_chk
.ae_2:
    CP 2
    JR NZ, .ae_jf_chk
    LD A, (LN_OPEN)
    CP 2
    JR NZ, .ae_2c
    LD DE, 48
    JR .ae_jf_chk
.ae_2c:
    CP 1
    JR NZ, .ae_jf_chk
    LD DE, 10

.ae_jf_chk:
    ; Bonus for Jump-Four (LN_LEN + LN_JF == 4 or + LN_JB == 4)
    LD A, (LN_JF)
    OR A
    JR Z, .ae_jb_chk
    LD HL, LN_LEN
    ADD A, (HL)
    CP 4
    JR NZ, .ae_j3f
    LD HL, AI_FOURS
    INC (HL)
    LD HL, 180
    ADD HL, DE
    EX DE, HL
    JR .ae_jb_chk
.ae_j3f:
    CP 3
    JR NZ, .ae_jb_chk
    LD A, (LN_OB)
    LD HL, LN_JOF
    AND (HL)
    JR Z, .ae_jb_chk
    LD HL, AI_THREES
    INC (HL)
    LD HL, 210
    ADD HL, DE
    EX DE, HL
.ae_jb_chk:
    LD A, (LN_JB)
    OR A
    JR Z, .ae_add
    LD HL, LN_LEN
    ADD A, (HL)
    CP 4
    JR NZ, .ae_add
    LD HL, AI_FOURS
    INC (HL)
    LD HL, 180
    ADD HL, DE
    EX DE, HL

.ae_add:
    POP BC
    POP HL
    ADD HL, DE
    PUSH HL
    INC IX
    INC IX
    DEC B
    JP NZ, .ae_lp

    POP HL              ; total 4-axis score
    ; Combo bonuses: Four+Three or Double-Four = winning fork (+900)!
    LD A, (AI_FOURS)
    OR A
    JR Z, .ae_c33
    CP 2
    JR NC, .ae_fk
    LD A, (AI_THREES)
    OR A
    JR Z, .ae_c33
.ae_fk:
    LD DE, 900
    ADD HL, DE
    RET
.ae_c33:
    ; Double-Three fork (+550)!
    LD A, (AI_THREES)
    CP 2
    RET C
    LD DE, 550
    ADD HL, DE
    RET

; ============================================================================
; Render Upper Playfield (32x16): 15x15 Board (cols 8..22, rows 0..14) + Labels + Panels
; ============================================================================
RNJ_RENDER_FULL:
    ; 1) Fill backdrop with tile 14
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 14
    LDIR

    ; 2) Left/Right vertical board wood borders (col 7 & col 23, rows 0..14)
    LD B, 15
    LD HL, RAM_PNT + 7
.br_lp:
    LD (HL), 15
    LD DE, 16
    ADD HL, DE
    LD (HL), 15
    LD DE, 16
    ADD HL, DE
    DJNZ .br_lp

    ; 3) Column labels A..O along row 15, cols 8..22 (tiles 16..30)
    LD HL, RAM_PNT + 15*32 + 8
    LD B, 15
    LD A, 16
.cl_lb:
    LD (HL), A
    INC HL
    INC A
    DJNZ .cl_lb

    ; 4) Side Panel Emblems (Left=Black 32..35, Right=White 36..39)
    LD A, 32
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 33
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 34
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 35
    LD (RAM_PNT + 3*32 + 3), A

    LD A, 36
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 37
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 38
    LD (RAM_PNT + 3*32 + 27), A
    LD A, 39
    LD (RAM_PNT + 3*32 + 28), A

    ; Dividers (row 5)
    LD HL, RAM_PNT + 5*32 + 1
    LD B, 5
.dl1: LD (HL), 41
    INC HL
    DJNZ .dl1
    LD HL, RAM_PNT + 5*32 + 26
    LD B, 5
.dl2: LD (HL), 41
    INC HL
    DJNZ .dl2

    ; Active turn star (tile 40)
    LD A, (G_STATE)
    CP 2
    JR Z, .no_st
    LD A, (G_TURN)
    CP 1
    JR NZ, .ws
    LD A, 40
    LD (RAM_PNT + 2*32 + 5), A
    JR .no_st
.ws:
    LD A, 40
    LD (RAM_PNT + 2*32 + 26), A
.no_st:

    ; If Renju Rule ON -> show small Red 'X' badge on Black's left panel (row 7, col 3)
    LD A, (G_RULE)
    OR A
    JR NZ, .no_fb
    LD A, 42
    LD (RAM_PNT + 7*32 + 3), A
.no_fb:

    ; 5) Render 15x15 Board (rows 0..14, cols 0..14 -> PNT cols 8..22)
    LD B, 0             ; r
.rb_rl:
    LD C, 0             ; c
.rb_cl:
    CALL GET_CELL
    OR A
    JR NZ, .rb_st
    ; Empty intersection -> determine corner/edge/hoshi/cross tile (0..9)
    CALL GET_EMPTY_TILE
    JR .rb_wr
.rb_st:
    ; 1->10(Blk), 2->11(Wht), 3->12(WinBlk), 4->13(WinWht)
    ADD A, 9
.rb_wr:
    PUSH AF
    ; PNT addr = RAM_PNT + B*32 + 8 + C
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, 8
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A

    INC C
    LD A, C
    CP 15
    JR C, .rb_cl
    INC B
    LD A, B
    CP 15
    JR C, .rb_rl

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Return tile ID (0..9) for empty intersection (B=r, C=c), preserves B, C!
GET_EMPTY_TILE:
    LD A, B
    OR A
    JR Z, .ge_top
    CP 14
    JR Z, .ge_bot
    LD A, C
    OR A
    JR Z, .ge_lft
    CP 14
    JR Z, .ge_rgt
    ; Check 5 Hoshi star points: (7,7), (3,3), (3,11), (11,3), (11,11)
    LD A, B
    CP 7
    JR NZ, .ge_h4
    LD A, C
    CP 7
    JR NZ, .ge_mid
    LD A, 9
    RET
.ge_h4:
    CP 3
    JR Z, .ge_hc
    CP 11
    JR NZ, .ge_mid
.ge_hc:
    LD A, C
    CP 3
    JR Z, .ge_hs
    CP 11
    JR NZ, .ge_mid
.ge_hs:
    LD A, 9
    RET
.ge_mid:
    XOR A               ; 0 = '+'
    RET
.ge_top:
    LD A, C
    OR A
    JR NZ, .ge_t2
    LD A, 1             ; TL
    RET
.ge_t2:
    CP 14
    JR NZ, .ge_t3
    LD A, 2             ; TR
    RET
.ge_t3:
    LD A, 5             ; Top edge
    RET
.ge_bot:
    LD A, C
    OR A
    JR NZ, .ge_b2
    LD A, 3             ; BL
    RET
.ge_b2:
    CP 14
    JR NZ, .ge_b3
    LD A, 4             ; BR
    RET
.ge_b3:
    LD A, 6             ; Bottom edge
    RET
.ge_lft:
    LD A, 7             ; Left edge
    RET
.ge_rgt:
    LD A, 8             ; Right edge
    RET

; Dynamic Move Log: "> BLACK PLAYED H08!"
BUILD_MOVE_LOG:
    LD HL, MSG_PL_B
    LD A, (G_TURN)
    CP 1
    JR Z, .bml_cp
    LD HL, MSG_PL_W
.bml_cp:
    LD DE, DYN_MSG
.bml_lp:
    LD A, (HL)
    OR A
    JR Z, .bml_xy
    LD (DE), A
    INC HL
    INC DE
    JR .bml_lp
.bml_xy:
    LD A, (G_LAST_C)
    ADD A, 'A'
    LD (DE), A
    INC DE
    ; Display row 15..1 (standard Renju) or 01..15 (top=15, bottom=1 or top=01..15 -> 01..15 crisp!)
    LD A, (G_LAST_R)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

; Build SAT: Sprite 0 = 8x8 Cursor (Red X if forbidden!), Sprite 1 = Last-Move Red Dot
RNJ_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JR Z, .sat_lm       ; Hide cursor on Game Over

    ; Sprite 0: Cursor at (64 + CUR_C*8, CUR_R*8)
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    LD A, (CUR_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 64
    LD (HL), A
    INC HL
    LD A, (CUR_FORB)
    OR A
    JR Z, .c_norm
    ; Forbidden cell -> Red 'X' sprite!
    LD (HL), 1
    INC HL
    LD (HL), $08
    INC HL
    JR .sat_lm
.c_norm:
    LD (HL), 0
    INC HL
    LD A, (V_FRAME)
    AND 16
    LD C, $07           ; Bright Cyan
    JR Z, .c_col
    LD C, $0F           ; White pulse
.c_col:
    LD (HL), C
    INC HL

.sat_lm:
    ; Sprite 1: Last-Move Marker on last placed stone
    LD A, (G_LAST_R)
    CP $FF
    JR Z, .sat_e
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    LD A, (G_LAST_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 64
    LD (HL), A
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), $08        ; Crisp Red marker!
    INC HL

.sat_e:
    LD (HL), $D0
    RET

RNJ_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 12
    OTIR
    RET

; ============================================================================
; Bank 2 HUD
; ============================================================================
HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_MOVE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_TURN
    LD B, 76
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_RULE
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_CUR
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_LAST
    LD B, 76
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_MODE
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 104
    LD DE, RAM_HUD_PGT + 256 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 184
    LD DE, RAM_HUD_PGT + 256 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 104
    LD DE, RAM_HUD_PGT + 512 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 184
    LD DE, RAM_HUD_PGT + 512 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    ; Row 1: MOVE, TURN, RULE (or Forbidden NG warning!)
    LD A, (G_MOVES)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 2
    JR Z, .ht_go
    LD A, (G_TURN)
    CP 1
    JR NZ, .ht_w
    LD HL, STR_T_BLK
    JR .ht_d
.ht_w:
    LD A, (G_MODE)
    OR A
    JR NZ, .ht_w2
    LD HL, STR_T_CPU
    JR .ht_d
.ht_w2:
    LD HL, STR_T_WHT
    JR .ht_d
.ht_go:
    LD HL, STR_T_END
.ht_d:
    LD B, 106
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (CUR_FORB)
    OR A
    JR Z, .hr_nm
    CP 1
    JR Z, .hr_6
    CP 2
    JR Z, .hr_44
    LD HL, STR_NG33
    JR .hr_d
.hr_6:
    LD HL, STR_NG6
    JR .hr_d
.hr_44:
    LD HL, STR_NG44
    JR .hr_d
.hr_nm:
    LD A, (G_RULE)
    OR A
    JR NZ, .hr_gm
    LD HL, STR_R_RNJ
    JR .hr_d
.hr_gm:
    LD HL, STR_R_GOM
.hr_d:
    LD B, 184
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: CUR coord, LAST coord, MODE
    LD A, (CUR_C)
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, (CUR_R)
    INC A
    CALL FMT_DEC2_AT1
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_LAST_R)
    CP $FF
    JR NZ, .hl_xy
    LD HL, STR_DASH
    JR .hl_d
.hl_xy:
    LD A, (G_LAST_C)
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, (G_LAST_R)
    INC A
    CALL FMT_DEC2_AT1
    LD HL, NUM_STR
.hl_d:
    LD B, 106
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_MODE)
    OR A
    JR NZ, .hm_2p
    LD HL, STR_M_CPU
    JR .hm_d
.hm_2p:
    LD HL, STR_M_2P
.hm_d:
    LD B, 184
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 2
    CALL HUD_UPLOAD_ROWS
    RET

FMT_DEC2_AT1:
    LD B, '0'
.f2a: CP 10
    JR C, .f2ao
    SUB 10
    INC B
    JR .f2a
.f2ao:
    ADD A, '0'
    LD HL, NUM_STR + 1
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RULE), A
    LD (V_KEY_RST), A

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
    ; Row 4: R = bit 7, M = bit 2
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
    ; Row 3: F = bit 3
    LD A, 3
    CALL SNSMAT
    BIT 3, A
    JR NZ, .nrl
    LD A, 1
    LD (V_KEY_RULE), A
.nrl:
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

RNJ_PSG_UPDATE:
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
.s1: ; crisp wood stone clack
    LD A, 4
    LD E, $52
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
    LD E, $2E
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $1C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $24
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
    RET

HUD_INIT_STATIC:
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR
    DI
    LD A, $E1
    LD HL, VRAM_PCT2
    LD BC, 2048
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 16*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 21*8
    LD BC, 10*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 6*256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $FF
    LD C, 0
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 33
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 56
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 63
    CALL HUD_DRAW_HLINE
    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 174
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_KEY_GUIDE
    LD B, 8
    LD C, 57
    CALL HUD_DRAW_STR
    LD HL, RAM_HUD_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HLINE:
    PUSH AF
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD B, 32
.hlp:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    DJNZ .hlp
    RET

HUD_CLEAR_STRIP:
.csr:
    PUSH BC
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT + 8
    ADD HL, DE
    LD B, 30
.csc:
    LD (HL), 0
    LD DE, 8
    ADD HL, DE
    DJNZ .csc
    POP BC
    INC C
    DJNZ .csr
    RET

HUD_UPLOAD_ROWS:
    PUSH BC
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    EX DE, HL
    DI
    CALL VDP_SET_WR
    EX DE, HL
    POP AF
    LD C, VDP_DATA
.ur:
    LD B, 0
    OTIR
    DEC A
    JR NZ, .ur
    EI
    RET

HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL PLOT_SLIM_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

PLOT_SLIM_CHAR:
    SUB 32
    JR NC, .o1
    XOR A
.o1:
    CP 64
    JR C, .o2
    XOR A
.o2:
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
    JR NC, .sd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.sr:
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
    PUSH HL
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD A, B
    AND $F8
    ADD A, L
    LD L, A
    JR NC, .pn
    INC H
.pn:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .sr
    POP BC
.sd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 8
    LD C, 49
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 8
    LD (TW_X), A
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 52
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 52
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 51
.lsc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .lsc
    XOR A
    LD (DE), A
    RET

LOG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ
    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_2
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    AND $F8
    CP 248
    JR C, .u16
    LD A, 240
.u16:
    LD D, A
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    POP AF
    CP ' '
    RET Z
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, 6
    CALL PLAY_SFX
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
    RET

FMT_DEC2:
    LD B, '0'
.f2: CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

FMT_DEC3:
    LD B, '0'
.f3h: CP 100
    JR C, .f3t
    SUB 100
    INC B
    JR .f3h
.f3t:
    LD C, '0'
.f3t2: CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t2
.f3o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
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
    LD A, 6
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

STR_TITLE:     DB "RENJU 8X8", 0
STR_BADGE:     DB "[TABLETOP #2]", 0
STR_MOVE:      DB "MOVE", 0
STR_TURN:      DB "TURN", 0
STR_RULE:      DB "RULE", 0
STR_CUR:       DB "CUR", 0
STR_LAST:      DB "LAST", 0
STR_MODE:      DB "MODE", 0
STR_DASH:      DB "---", 0
STR_T_BLK:     DB "BLACK", 0
STR_T_WHT:     DB "WHITE", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_END:     DB "FINISH", 0
STR_R_RNJ:     DB "RENJU", 0
STR_R_GOM:     DB "GOMOKU", 0
STR_NG33:      DB "NG:3-3", 0
STR_NG44:      DB "NG:4-4", 0
STR_NG6:       DB "NG:6+", 0
STR_M_CPU:     DB "1P-CPU", 0
STR_M_2P:      DB "2P-VS", 0
STR_KEY_GUIDE: DB "[ARROWS]MV [Z/X/SP]PUT [M]1P/2P [F]RULE [R]RST", 0

MSG_B1:        DB "> RENJU 8X8 (15X15 BOARD + FORBIDDEN RULES) READY!", 0
MSG_B2:        DB "> BLACK FORBIDDEN: 3-3 / 4-4 / 6+ (PRESS [F] TO TOGGLE)", 0
MSG_B3:        DB "> START AT TENGEN H08! MAKE 5 IN A ROW TO WIN!", 0
MSG_PL_B:      DB "> BLACK PLAYED ", 0
MSG_PL_W:      DB "> WHITE PLAYED ", 0
MSG_NG33:      DB "> FORBIDDEN! BLACK DOUBLE-THREE (3-3) BLOCKED!", 0
MSG_NG44:      DB "> FORBIDDEN! BLACK DOUBLE-FOUR (4-4) BLOCKED!", 0
MSG_NG6:       DB "> FORBIDDEN! BLACK OVERLINE (6+) BLOCKED!", 0
MSG_WIN_B:     DB "> FIVE IN A ROW! BLACK WINS! PRESS SPACE TO REMATCH.", 0
MSG_WIN_W:     DB "> FIVE IN A ROW! WHITE WINS! PRESS SPACE TO REMATCH.", 0
MSG_DRAW:      DB "> FULL BOARD DRAW! PRESS SPACE TO REMATCH.", 0
MSG_RST:       DB "> BOARD RESET! NEW MATCH STARTED!", 0
MSG_M1P:       DB "> MODE: 1P (BLACK) VS CPU (WHITE)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0
MSG_FRNJ:      DB "> RULE: RENJU (BLACK 3-3 / 4-4 / 6+ FORBIDDEN)!", 0
MSG_FGOM:      DB "> RULE: FREE GOMOKU (NO FORBIDDEN MOVES)!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/renju_assets/renju_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/renju_assets/renju_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/renju_assets/renju_pct.bin"
"""

def build_renju():
    src = make_renju_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_renju.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_renju.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_renju.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_renju()
