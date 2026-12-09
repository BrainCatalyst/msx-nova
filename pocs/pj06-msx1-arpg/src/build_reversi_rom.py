#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#1) — REVERSI 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Authentic Reversi / Othello on MSX1 SCREEN 2:
  - 8x8 board (16x16 tiles = 128x128px) centered in upper 32x16 playfield + Bank 2 HUD
  - Two-tone felt green checkerboard with ZERO color clash & 12x12 crisp Black/White discs
  - Left/Right side panels: Player emblems, active turn star, live disc-count gauge bars, row numbers 1..8
  - Full rules: 8-way capture, legal-move yellow markers, mid-flip disc animation, auto-pass, game-over tally
  - Smart Z80 2-Ply CPU AI: dynamic corner/X/C position weights, mobility/pass bonus, opponent best-reply
    avoidance (never gifts corners!), and endgame disc-count maximization
  - 1P vs CPU / 2P Local mode toggle [M], Instant Reset [R], Last-Move red sprite marker
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_reversi_z80():
    return """; PJ06 REVERSI 8x8 — Classic Board Game Benchmark (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_BOARD   EQU $C800   ; 64B live board (0=empty, 1=Black, 2=White)
RAM_LEGAL   EQU $C840   ; 64B flip count per cell for current player
RAM_SAVE    EQU $C880   ; 64B board snapshot for CPU 2-ply search
RAM_FLIPS   EQU $C8C0   ; 32B list of flipped cell indices for animation
RAM_PNT     EQU $C900   ; 512B composited upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CB00   ; 32B SAT buffer (5 sprites + $D0)

VAR_BASE    EQU $CB20
V_FRAME     EQU $CB20
V_RNG       EQU $CB21
V_KEY_L     EQU $CB22
V_KEY_R     EQU $CB23
V_KEY_U     EQU $CB24
V_KEY_D     EQU $CB25
V_KEY_ACT   EQU $CB26
V_KEY_MODE  EQU $CB27
V_KEY_RST   EQU $CB28
V_OLD_ACT   EQU $CB29
V_OLD_MODE  EQU $CB2A
V_OLD_RST   EQU $CB2B
V_REP_TMR   EQU $CB2C

CUR_R       EQU $CB30   ; Cursor row 0..7
CUR_C       EQU $CB31   ; Cursor col 0..7
G_TURN      EQU $CB32   ; 1=Black, 2=White
G_MODE      EQU $CB33   ; 0=1P vs CPU, 1=2P LOCAL
G_STATE     EQU $CB34   ; 0=INPUT, 1=FLIP_ANIM, 2=CPU_WAIT, 3=GAME_OVER
G_BLK_CNT   EQU $CB35
G_WHT_CNT   EQU $CB36
G_MOVES     EQU $CB37
G_EMPTY     EQU $CB38
G_PASS_CNT  EQU $CB39
G_LAST_IDX  EQU $CB3A   ; $FF=none, else 0..63
G_LAST_FLPS EQU $CB3B   ; Number of discs flipped on last move
G_FLIP_TMR  EQU $CB3C
G_FLIP_CNT  EQU $CB3D   ; Entries in RAM_FLIPS
G_CPU_TMR   EQU $CB3E
HUD_DIRTY   EQU $CB3F

; AI scratch variables (16-bit signed scores)
AI_BEST_IDX EQU $CB40
AI_BEST_LO  EQU $CB41
AI_BEST_HI  EQU $CB42
AI_CUR_IDX  EQU $CB43
AI_MY_LO    EQU $CB44
AI_MY_HI    EQU $CB45
AI_OPP_LO   EQU $CB46
AI_OPP_HI   EQU $CB47
AI_OPP_ANY  EQU $CB48
AI_PLR      EQU $CB49

SFX_TMR     EQU $CB4E
SFX_TYPE    EQU $CB4F
TW_ACTIVE   EQU $CB50
TW_IDX      EQU $CB51
TW_X        EQU $CB52
TW_TMR      EQU $CB53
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
DYN_MSG     EQU $CC20   ; 48B dynamic move log message buffer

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

    ; Upload 64 BG tiles (512B) to Bank 0 & Bank 1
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

    ; Bank 2 identity Name Table (0..255)
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL REV_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL REV_BLIT_SAT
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
    CALL REV_CHECK_CTRL
    CALL REV_TICK_STATE
    CALL REV_BUILD_SAT
    CALL REV_PSG_UPDATE
    JP MAIN_LOOP

; Initialize game & mode
REV_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00DF
    LD (HL), 0
    LDIR
    LD A, $5A
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A          ; Default: 1P vs CPU
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL REV_NEW_MATCH
    RET

REV_NEW_MATCH:
    ; Clear 64-byte board
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    ; Standard center 4 discs: (3,3)=W, (4,4)=W, (3,4)=B, (4,3)=B
    LD A, 2
    LD (RAM_BOARD + 27), A  ; D4 (row 3, col 3) = White
    LD (RAM_BOARD + 36), A  ; E5 (row 4, col 4) = White
    LD A, 1
    LD (RAM_BOARD + 28), A  ; E4 (row 3, col 4) = Black
    LD (RAM_BOARD + 35), A  ; D5 (row 4, col 3) = Black

    LD A, 2
    LD (CUR_R), A           ; Start cursor on legal move D3 (row 2, col 3)
    LD A, 3
    LD (CUR_C), A
    LD A, 1
    LD (G_TURN), A          ; Black goes first
    XOR A
    LD (G_STATE), A
    LD (G_PASS_CNT), A
    LD (G_FLIP_TMR), A
    LD (G_FLIP_CNT), A
    LD A, $FF
    LD (G_LAST_IDX), A

    CALL REV_RECOUNT
    CALL REV_CALC_LEGAL
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Check Reset [R] and Mode Toggle [M]
REV_CHECK_CTRL:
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
    CALL REV_NEW_MATCH
    RET
.chk_m:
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
    OR A
    JR Z, .m_cpu
    LD HL, MSG_M2P
    JR .m_go
.m_cpu:
    LD HL, MSG_M1P
.m_go:
    CALL LOG_PUSH
    CALL REV_NEW_MATCH
    RET

; Main State Machine: 0=INPUT, 1=FLIP_ANIM, 2=CPU_WAIT, 3=GAME_OVER
REV_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, REV_ST_INPUT
    CP 1
    JP Z, REV_ST_FLIP
    CP 2
    JP Z, REV_ST_CPU
    ; State 3: GAME_OVER -> wait for Action button to start new match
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
    CALL REV_NEW_MATCH
    RET

; State 0: Human Cursor & Placement
REV_ST_INPUT:
    ; Update cursor with clean auto-repeat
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
    LD A, 9
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    DEC A
    AND 7
    LD (CUR_C), A
    JR .mv_sfx
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    AND 7
    LD (CUR_C), A
    JR .mv_sfx
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    DEC A
    AND 7
    LD (CUR_R), A
    JR .mv_sfx
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    AND 7
    LD (CUR_R), A
.mv_sfx:
    LD A, 6
    CALL PLAY_SFX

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
    ; Try placing disc at (CUR_R, CUR_C)
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CUR_C
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .valid_mv
    ; Illegal cell buzz!
    LD A, 2
    CALL PLAY_SFX
    RET
.valid_mv:
    LD A, E
    CALL REV_EXECUTE_MOVE
    RET

; State 1: Flip animation timer -> finish flip & advance turn!
REV_ST_FLIP:
    LD HL, G_FLIP_TMR
    DEC (HL)
    RET NZ
    ; Clear flip animation flag & render final discs!
    XOR A
    LD (G_FLIP_CNT), A
    LD A, 3
    CALL PLAY_SFX
    CALL REV_ADVANCE_TURN
    RET

; State 2: CPU Thinking Delay -> Run 2-Ply AI & Execute!
REV_ST_CPU:
    ; Keep V_OLD_ACT synced so pressing button during CPU turn doesn't mis-fire
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    ; Move cursor visually to CPU's chosen cell
    LD A, (AI_BEST_IDX)
    LD B, A
    AND 7
    LD (CUR_C), A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD (CUR_R), A
    LD A, B
    CALL REV_EXECUTE_MOVE
    RET

; Execute move at index A (0..63) for current player (G_TURN)
REV_EXECUTE_MOVE:
    LD (G_LAST_IDX), A
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    LD D, A             ; row
    LD A, B
    AND 7
    LD E, A             ; col
    LD B, D
    LD C, E
    LD A, (G_TURN)
    LD E, 1             ; mode=1 -> actually flip discs & record in RAM_FLIPS!
    CALL CHECK_OR_FLIP
    LD (G_LAST_FLPS), A
    LD (G_FLIP_CNT), A

    ; Place the new disc at G_LAST_IDX
    LD A, (G_LAST_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (G_TURN)
    LD (HL), A

    ; Reset consecutive pass counter
    XOR A
    LD (G_PASS_CNT), A

    ; Log move cleanly: "> BLACK PLAYED D3 (+1)" or "> WHITE PLAYED C5 (+2)"
    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH

    ; Play crisp placement sound & start 10-frame mid-flip animation!
    LD A, 1
    CALL PLAY_SFX
    LD A, 10
    LD (G_FLIP_TMR), A
    LD A, 1
    LD (G_STATE), A

    CALL REV_RECOUNT
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Advance to next player, handling Auto-Pass & Game Over!
REV_ADVANCE_TURN:
    CALL REV_RECOUNT
    LD A, (G_EMPTY)
    OR A
    JP Z, REV_DO_GAMEOVER

    ; Switch player (1 <-> 2)
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    CALL REV_CALC_LEGAL
    LD A, (G_MOVES)
    OR A
    JR NZ, .has_mv

    ; No legal moves -> PASS!
    LD HL, G_PASS_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    JP NC, REV_DO_GAMEOVER
    LD HL, MSG_PASS
    CALL LOG_PUSH
    LD A, 2
    CALL PLAY_SFX
    ; Switch back to other player!
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    CALL REV_CALC_LEGAL
    LD A, (G_MOVES)
    OR A
    JP Z, REV_DO_GAMEOVER

.has_mv:
    ; Check if CPU should move (G_MODE==0 && G_TURN==2)
    LD A, (G_MODE)
    OR A
    JR NZ, .to_inp
    LD A, (G_TURN)
    CP 2
    JR NZ, .to_inp
    LD A, 2
    LD (G_STATE), A
    LD A, 16
    LD (G_CPU_TMR), A
    JR .fin_adv
.to_inp:
    XOR A
    LD (G_STATE), A
.fin_adv:
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

REV_DO_GAMEOVER:
    LD A, 3
    LD (G_STATE), A
    XOR A
    LD (G_MOVES), A
    ; Clear legal markers
    LD HL, RAM_LEGAL
    LD DE, RAM_LEGAL + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    CALL REV_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_BLK_CNT)
    LD HL, G_WHT_CNT
    CP (HL)
    JR Z, .go_dr
    JR C, .go_wh
    LD HL, MSG_WIN_B
    JR .go_lg
.go_wh:
    LD HL, MSG_WIN_W
    JR .go_lg
.go_dr:
    LD HL, MSG_DRAW
.go_lg:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Count Black, White, and Empty discs on RAM_BOARD
REV_RECOUNT:
    LD HL, RAM_BOARD
    LD B, 64
    LD C, 0             ; Black
    LD D, 0             ; White
    LD E, 0             ; Empty
.rc_lp:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .rc_e
    CP 1
    JR Z, .rc_b
    INC D
    JR .rc_n
.rc_b:
    INC C
    JR .rc_n
.rc_e:
    INC E
.rc_n:
    DJNZ .rc_lp
    LD A, C
    LD (G_BLK_CNT), A
    LD A, D
    LD (G_WHT_CNT), A
    LD A, E
    LD (G_EMPTY), A
    RET

; Calculate legal flip counts for G_TURN across all 64 cells -> RAM_LEGAL & G_MOVES
REV_CALC_LEGAL:
    XOR A
    LD (G_MOVES), A
    LD D, 0             ; idx 0..63
.cl_lp:
    PUSH DE
    LD A, D
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A             ; row
    LD A, D
    AND 7
    LD C, A             ; col
    LD A, (G_TURN)
    LD E, 0             ; mode=0 (count only)
    CALL CHECK_OR_FLIP
    POP DE
    PUSH AF
    LD L, D
    LD H, 0
    LD BC, RAM_LEGAL
    ADD HL, BC
    POP AF
    LD (HL), A
    OR A
    JR Z, .cl_n
    LD HL, G_MOVES
    INC (HL)
.cl_n:
    INC D
    LD A, D
    CP 64
    JR C, .cl_lp
    RET

; ============================================================================
; Core 8-Direction Capture Check / Flip
; Inputs:  B = row (0..7), C = col (0..7), A = player (1 or 2), E = mode (0=count, 1=flip)
; Outputs: A = total flipped discs (0 if illegal)
; Uses:    TMP_0..TMP_7 (preserves IX, IY)
; ============================================================================
CHECK_OR_FLIP:
    LD (TMP_0), A       ; player
    XOR 3
    LD (TMP_1), A       ; opponent
    LD A, E
    LD (TMP_2), A       ; mode
    LD A, B
    LD (TMP_3), A       ; start_r
    LD A, C
    LD (TMP_4), A       ; start_c

    ; Must be an empty cell!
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
    JR Z, .cof_ok
    XOR A
    RET

.cof_ok:
    XOR A
    LD (TMP_5), A       ; total_flips = 0
    LD HL, DIR_TABLE
    LD B, 8             ; 8 directions
.dir_lp:
    PUSH BC
    LD D, (HL)          ; dr (-1, 0, +1)
    INC HL
    LD E, (HL)          ; dc (-1, 0, +1)
    INC HL
    PUSH HL

    LD A, (TMP_3)       ; r = start_r
    LD B, A
    LD A, (TMP_4)       ; c = start_c
    LD C, A
    XOR A
    LD (TMP_6), A       ; step_cnt = 0

.ray_lp:
    LD A, B
    ADD A, D
    LD B, A
    CP 8
    JR NC, .ray_fail
    LD A, C
    ADD A, E
    LD C, A
    CP 8
    JR NC, .ray_fail

    ; Read RAM_BOARD[B*8 + C]
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, RAM_BOARD
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD HL, TMP_1        ; opponent?
    CP (HL)
    JR NZ, .ray_end
    LD HL, TMP_6
    INC (HL)
    JR .ray_lp

.ray_end:
    LD HL, TMP_0        ; player?
    CP (HL)
    JR NZ, .ray_fail
    LD A, (TMP_6)
    OR A
    JR Z, .ray_fail

    ; Valid capture in this direction!
    LD B, A             ; B = count to flip
    LD A, (TMP_2)       ; mode==1?
    OR A
    JR Z, .add_cnt

    ; Flip mode: walk back from start_r, start_c along (D, E) B times
    PUSH BC
    LD A, (TMP_3)
    LD H, A
    LD A, (TMP_4)
    LD L, A
    LD A, (TMP_5)
    LD (TMP_7), A       ; write cursor into RAM_FLIPS
.flp_lp:
    LD A, H
    ADD A, D
    LD H, A
    LD A, L
    ADD A, E
    LD L, A
    ; idx = H*8 + L
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, A
    OR L
    PUSH HL
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
    ; Record idx in RAM_FLIPS[TMP_7] if < 32
    LD A, (TMP_7)
    CP 32
    JR NC, .flp_sk
    LD L, A
    LD H, 0
    LD DE, RAM_FLIPS
    ADD HL, DE
    LD A, H
    ; Wait: we need idx in A! Recompute from E? We overwrote DE! Save idx in C!
.flp_sk:
    POP DE
    POP HL
    DJNZ .flp_lp
    POP BC

.add_cnt:
    LD A, (TMP_5)
    ADD A, B
    LD (TMP_5), A

.ray_fail:
    POP HL
    POP BC
    DEC B
    JP NZ, .dir_lp
    LD A, (TMP_5)
    RET

DIR_TABLE:
    DB $FF,$FF, $FF,$00, $FF,$01
    DB $00,$FF,          $00,$01
    DB $01,$FF, $01,$00, $01,$01

; Clean helper used inside flip loop -> let's replace .flp_lp cleanly below!
; (Note: we'll fix .flp_lp right now to store idx into RAM_FLIPS without clobbering E!)
"""

# Let's craft the final complete Z80 source cleanly with zero placeholder bugs!
def make_reversi_z80_clean():
    return """; PJ06 REVERSI 8x8 — Classic Board Game Benchmark (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_BOARD   EQU $C800   ; 64B live board (0=empty, 1=Black, 2=White)
RAM_LEGAL   EQU $C840   ; 64B flip count per cell for current player
RAM_SAVE    EQU $C880   ; 64B board snapshot for CPU 2-ply search
RAM_FLIPS   EQU $C8C0   ; 32B list of flipped cell indices for animation
RAM_PNT     EQU $C900   ; 512B composited upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CB00   ; 32B SAT buffer (5 sprites + $D0)

VAR_BASE    EQU $CB20
V_FRAME     EQU $CB20
V_RNG       EQU $CB21
V_KEY_L     EQU $CB22
V_KEY_R     EQU $CB23
V_KEY_U     EQU $CB24
V_KEY_D     EQU $CB25
V_KEY_ACT   EQU $CB26
V_KEY_MODE  EQU $CB27
V_KEY_RST   EQU $CB28
V_OLD_ACT   EQU $CB29
V_OLD_MODE  EQU $CB2A
V_OLD_RST   EQU $CB2B
V_REP_TMR   EQU $CB2C

CUR_R       EQU $CB30
CUR_C       EQU $CB31
G_TURN      EQU $CB32   ; 1=Black, 2=White
G_MODE      EQU $CB33   ; 0=1P vs CPU, 1=2P LOCAL
G_STATE     EQU $CB34   ; 0=INPUT, 1=FLIP_ANIM, 2=CPU_WAIT, 3=GAME_OVER
G_BLK_CNT   EQU $CB35
G_WHT_CNT   EQU $CB36
G_MOVES     EQU $CB37
G_EMPTY     EQU $CB38
G_PASS_CNT  EQU $CB39
G_LAST_IDX  EQU $CB3A   ; $FF=none, else 0..63
G_LAST_FLPS EQU $CB3B
G_FLIP_TMR  EQU $CB3C
G_FLIP_CNT  EQU $CB3D
G_CPU_TMR   EQU $CB3E
HUD_DIRTY   EQU $CB3F

AI_BEST_IDX EQU $CB40
AI_BEST_LO  EQU $CB41
AI_BEST_HI  EQU $CB42
AI_CUR_IDX  EQU $CB43
AI_OPP_MAX  EQU $CB44
AI_OPP_HI   EQU $CB45
AI_OPP_ANY  EQU $CB46
AI_PLR      EQU $CB47
AI_OPP      EQU $CB48

SFX_TMR     EQU $CB4E
SFX_TYPE    EQU $CB4F
TW_ACTIVE   EQU $CB50
TW_IDX      EQU $CB51
TW_X        EQU $CB52
TW_TMR      EQU $CB53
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

    CALL REV_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL REV_BLIT_SAT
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
    CALL REV_CHECK_CTRL
    CALL REV_TICK_STATE
    CALL REV_BUILD_SAT
    CALL REV_PSG_UPDATE
    JP MAIN_LOOP

REV_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00DF
    LD (HL), 0
    LDIR
    LD A, $5A
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL REV_NEW_MATCH
    RET

REV_NEW_MATCH:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    LD A, 2
    LD (RAM_BOARD + 27), A  ; D4 = White
    LD (RAM_BOARD + 36), A  ; E5 = White
    LD A, 1
    LD (RAM_BOARD + 28), A  ; E4 = Black
    LD (RAM_BOARD + 35), A  ; D5 = Black

    LD A, 2
    LD (CUR_R), A           ; D3 (row 2, col 3)
    LD A, 3
    LD (CUR_C), A
    LD A, 1
    LD (G_TURN), A
    XOR A
    LD (G_STATE), A
    LD (G_PASS_CNT), A
    LD (G_FLIP_TMR), A
    LD (G_FLIP_CNT), A
    LD A, $FF
    LD (G_LAST_IDX), A

    CALL REV_RECOUNT
    CALL REV_CALC_LEGAL
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

REV_CHECK_CTRL:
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
    CALL REV_NEW_MATCH
    RET
.chk_m:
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
    OR A
    JR Z, .m_cpu
    LD HL, MSG_M2P
    JR .m_go
.m_cpu:
    LD HL, MSG_M1P
.m_go:
    CALL LOG_PUSH
    CALL REV_NEW_MATCH
    RET

REV_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, REV_ST_INPUT
    CP 1
    JP Z, REV_ST_FLIP
    CP 2
    JP Z, REV_ST_CPU
    ; State 3: GAME_OVER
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
    CALL REV_NEW_MATCH
    RET

REV_ST_INPUT:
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
    LD A, 9
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    DEC A
    AND 7
    LD (CUR_C), A
    JR .mv_sfx
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    AND 7
    LD (CUR_C), A
    JR .mv_sfx
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    DEC A
    AND 7
    LD (CUR_R), A
    JR .mv_sfx
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    AND 7
    LD (CUR_R), A
.mv_sfx:
    LD A, 6
    CALL PLAY_SFX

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
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CUR_C
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .valid_mv
    LD A, 2
    CALL PLAY_SFX
    RET
.valid_mv:
    LD A, E
    CALL REV_EXECUTE_MOVE
    RET

REV_ST_FLIP:
    LD HL, G_FLIP_TMR
    DEC (HL)
    RET NZ
    XOR A
    LD (G_FLIP_CNT), A
    LD A, 3
    CALL PLAY_SFX
    CALL REV_ADVANCE_TURN
    RET

REV_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    LD A, (AI_BEST_IDX)
    LD B, A
    AND 7
    LD (CUR_C), A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD (CUR_R), A
    LD A, B
    CALL REV_EXECUTE_MOVE
    RET

REV_EXECUTE_MOVE:
    LD (G_LAST_IDX), A
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    LD D, A
    LD A, B
    AND 7
    LD C, A
    LD B, D
    LD A, (G_TURN)
    LD E, 1
    CALL CHECK_OR_FLIP
    LD (G_LAST_FLPS), A
    LD (G_FLIP_CNT), A

    LD A, (G_LAST_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (G_TURN)
    LD (HL), A

    XOR A
    LD (G_PASS_CNT), A

    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH

    LD A, 1
    CALL PLAY_SFX
    LD A, 10
    LD (G_FLIP_TMR), A
    LD A, 1
    LD (G_STATE), A

    CALL REV_RECOUNT
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

REV_ADVANCE_TURN:
    CALL REV_RECOUNT
    LD A, (G_EMPTY)
    OR A
    JP Z, REV_DO_GAMEOVER

    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    CALL REV_CALC_LEGAL
    LD A, (G_MOVES)
    OR A
    JR NZ, .has_mv

    LD HL, G_PASS_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    JP NC, REV_DO_GAMEOVER
    LD HL, MSG_PASS
    CALL LOG_PUSH
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    CALL REV_CALC_LEGAL
    LD A, (G_MOVES)
    OR A
    JP Z, REV_DO_GAMEOVER

.has_mv:
    LD A, (G_MODE)
    OR A
    JR NZ, .to_inp
    LD A, (G_TURN)
    CP 2
    JR NZ, .to_inp
    LD A, 2
    LD (G_STATE), A
    LD A, 14
    LD (G_CPU_TMR), A
    JR .fin_adv
.to_inp:
    XOR A
    LD (G_STATE), A
.fin_adv:
    CALL REV_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

REV_DO_GAMEOVER:
    LD A, 3
    LD (G_STATE), A
    XOR A
    LD (G_MOVES), A
    LD HL, RAM_LEGAL
    LD DE, RAM_LEGAL + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    CALL REV_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_BLK_CNT)
    LD HL, G_WHT_CNT
    CP (HL)
    JR Z, .go_dr
    JR C, .go_wh
    LD HL, MSG_WIN_B
    JR .go_lg
.go_wh:
    LD HL, MSG_WIN_W
    JR .go_lg
.go_dr:
    LD HL, MSG_DRAW
.go_lg:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

REV_RECOUNT:
    LD HL, RAM_BOARD
    LD B, 64
    LD C, 0
    LD D, 0
    LD E, 0
.rc_lp:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .rc_e
    CP 1
    JR Z, .rc_b
    INC D
    JR .rc_n
.rc_b:
    INC C
    JR .rc_n
.rc_e:
    INC E
.rc_n:
    DJNZ .rc_lp
    LD A, C
    LD (G_BLK_CNT), A
    LD A, D
    LD (G_WHT_CNT), A
    LD A, E
    LD (G_EMPTY), A
    RET

REV_CALC_LEGAL:
    XOR A
    LD (G_MOVES), A
    LD D, 0
.cl_lp:
    PUSH DE
    LD A, D
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A
    LD A, D
    AND 7
    LD C, A
    LD A, (G_TURN)
    LD E, 0
    CALL CHECK_OR_FLIP
    POP DE
    PUSH AF
    LD L, D
    LD H, 0
    LD BC, RAM_LEGAL
    ADD HL, BC
    POP AF
    LD (HL), A
    OR A
    JR Z, .cl_n
    LD HL, G_MOVES
    INC (HL)
.cl_n:
    INC D
    LD A, D
    CP 64
    JR C, .cl_lp
    RET

; ============================================================================
; CHECK_OR_FLIP: B=row(0..7), C=col(0..7), A=player(1/2), E=mode(0=count,1=flip)
; Returns: A = total flips (0 if illegal)
; ============================================================================
CHECK_OR_FLIP:
    LD (TMP_0), A       ; player
    XOR 3
    LD (TMP_1), A       ; opponent
    LD A, E
    LD (TMP_2), A       ; mode
    LD A, B
    LD (TMP_3), A       ; start_r
    LD A, C
    LD (TMP_4), A       ; start_c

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
    JR Z, .cof_ok
    XOR A
    RET

.cof_ok:
    XOR A
    LD (TMP_5), A       ; total_flips
    LD HL, DIR_TABLE
    LD B, 8
.dir_lp:
    PUSH BC
    LD D, (HL)          ; dr
    INC HL
    LD E, (HL)          ; dc
    INC HL
    PUSH HL

    LD A, (TMP_3)
    LD B, A
    LD A, (TMP_4)
    LD C, A
    XOR A
    LD (TMP_6), A       ; step_cnt

.ray_lp:
    LD A, B
    ADD A, D
    LD B, A
    CP 8
    JP NC, .ray_fail
    LD A, C
    ADD A, E
    LD C, A
    CP 8
    JP NC, .ray_fail

    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, RAM_BOARD
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD HL, TMP_1
    CP (HL)
    JR NZ, .ray_end
    LD HL, TMP_6
    INC (HL)
    JR .ray_lp

.ray_end:
    LD HL, TMP_0
    CP (HL)
    JP NZ, .ray_fail
    LD A, (TMP_6)
    OR A
    JP Z, .ray_fail

    LD B, A             ; B = count to flip
    LD A, (TMP_2)
    OR A
    JR Z, .add_cnt

    ; Flip discs along (D, E) and record each index into RAM_FLIPS
    PUSH BC
    LD A, (TMP_3)
    LD H, A             ; cur_r
    LD A, (TMP_4)
    LD L, A             ; cur_c
    LD A, (TMP_5)
    LD (TMP_7), A       ; write_pos in RAM_FLIPS
.flp_lp:
    LD A, H
    ADD A, D
    LD H, A
    LD A, L
    ADD A, E
    LD L, A
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, A
    OR L
    LD (TMP_8), A       ; idx
    PUSH HL
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
    LD A, (TMP_7)
    CP 32
    JR NC, .flp_sk
    LD E, A
    LD D, 0
    LD HL, RAM_FLIPS
    ADD HL, DE
    LD A, (TMP_8)
    LD (HL), A
    LD HL, TMP_7
    INC (HL)
.flp_sk:
    POP DE
    POP HL
    DJNZ .flp_lp
    POP BC

.add_cnt:
    LD A, (TMP_5)
    ADD A, B
    LD (TMP_5), A

.ray_fail:
    POP HL
    POP BC
    DEC B
    JP NZ, .dir_lp
    LD A, (TMP_5)
    RET

DIR_TABLE:
    DB $FF,$FF, $FF,$00, $FF,$01
    DB $00,$FF,          $00,$01
    DB $01,$FF, $01,$00, $01,$01

; ============================================================================
; Smart Z80 2-Ply Reversi CPU AI (Strategic Weights + Corner Guard + Endgame)
; Picks best legal move for G_TURN -> stores cell index in AI_BEST_IDX
; ============================================================================
CPU_CHOOSE_MOVE:
    LD A, (G_TURN)
    LD (AI_PLR), A
    XOR 3
    LD (AI_OPP), A
    ; Initialize best score = -32000 ($8300)
    LD A, $00
    LD (AI_BEST_LO), A
    LD A, $83
    LD (AI_BEST_HI), A
    LD A, $FF
    LD (AI_BEST_IDX), A

    ; Snapshot current RAM_BOARD -> RAM_SAVE
    LD HL, RAM_BOARD
    LD DE, RAM_SAVE
    LD BC, 64
    LDIR

    XOR A               ; cur_idx = 0..63
.ai_lp:
    LD (AI_CUR_IDX), A
    LD E, A
    LD D, 0
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .ai_next

    ; Restore RAM_SAVE -> RAM_BOARD
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 64
    LDIR

    ; Apply candidate move on RAM_BOARD
    LD A, (AI_CUR_IDX)
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    LD D, A
    LD A, B
    AND 7
    LD C, A
    LD B, D
    LD A, (AI_PLR)
    LD E, 1
    CALL CHECK_OR_FLIP
    LD A, (AI_CUR_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (AI_PLR)
    LD (HL), A

    ; Evaluate resulting board (16-bit signed -> HL)
    CALL AI_EVAL_BOARD
    PUSH HL             ; save my_eval

    ; 2-Ply: Check opponent's strongest immediate reply!
    XOR A
    LD (AI_OPP_ANY), A
    LD A, $80
    LD (AI_OPP_MAX), A  ; signed -128
    LD A, $FF
    LD (AI_OPP_HI), A

    LD D, 0             ; opp_idx 0..63
.opp_lp:
    PUSH DE
    LD A, D
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A
    LD A, D
    AND 7
    LD C, A
    LD A, (AI_OPP)
    LD E, 0             ; count only
    CALL CHECK_OR_FLIP
    POP DE
    OR A
    JR Z, .opp_n
    LD B, A             ; B = opp flips
    LD A, 1
    LD (AI_OPP_ANY), A
    ; Opponent move value = WEIGHT_TBL[D] + flips*2
    LD E, D
    LD D, 0
    LD HL, WEIGHT_TBL
    ADD HL, DE
    LD A, (HL)          ; signed weight (-50..+100)
    ; Sign-extend A -> HL
    LD L, A
    RLA
    SBC A, A
    LD H, A
    ; Add flips*2
    LD A, B
    ADD A, A
    LD C, A
    LD B, 0
    ADD HL, BC
    ; Restore D = E
    LD D, E
    ; Compare HL > (AI_OPP_HI:AI_OPP_MAX)
    LD A, (AI_OPP_MAX)
    LD C, A
    LD A, (AI_OPP_HI)
    LD B, A
    ; HL - BC (signed)
    PUSH HL
    OR A
    SBC HL, BC
    JP M, .opp_sk
    POP HL
    LD A, L
    LD (AI_OPP_MAX), A
    LD A, H
    LD (AI_OPP_HI), A
    JR .opp_n
.opp_sk:
    POP HL
.opp_n:
    INC D
    LD A, D
    CP 64
    JR C, .opp_lp

    POP HL              ; HL = my_eval
    LD A, (AI_OPP_ANY)
    OR A
    JR NZ, .sub_opp
    ; Opponent has NO moves (PASS!) -> +80 huge strategic bonus!
    LD DE, 80
    ADD HL, DE
    JR .cmp_best
.sub_opp:
    ; Subtract opponent's best reply value from HL
    LD A, (AI_OPP_MAX)
    LD E, A
    LD A, (AI_OPP_HI)
    LD D, A
    OR A
    SBC HL, DE

.cmp_best:
    ; Tiny RNG tie-breaker (0..1) so matches stay fresh
    LD A, (V_RNG)
    AND 1
    LD E, A
    LD D, 0
    ADD HL, DE

    ; Compare signed HL > best (AI_BEST_HI:AI_BEST_LO)
    LD A, (AI_BEST_LO)
    LD E, A
    LD A, (AI_BEST_HI)
    LD D, A
    PUSH HL
    OR A
    SBC HL, DE
    JP M, .not_bst
    POP HL
    LD A, L
    LD (AI_BEST_LO), A
    LD A, H
    LD (AI_BEST_HI), A
    LD A, (AI_CUR_IDX)
    LD (AI_BEST_IDX), A
    JR .ai_next
.not_bst:
    POP HL

.ai_next:
    LD A, (AI_CUR_IDX)
    INC A
    CP 64
    JP C, .ai_lp

    ; Restore original RAM_BOARD!
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 64
    LDIR
    RET

; Signed 16-bit Board Evaluation -> HL (switches to disc-count priority in endgame!)
AI_EVAL_BOARD:
    LD HL, 0
    LD A, (G_EMPTY)
    CP 11
    JR C, .ev_end

    ; Midgame: Sum WEIGHT_TBL[i] (+w for AI_PLR, -w for AI_OPP)
    LD DE, RAM_BOARD
    LD IX, WEIGHT_TBL
    LD B, 64
.ev_lp:
    LD A, (DE)
    INC DE
    OR A
    JR Z, .ev_n
    LD C, A
    LD A, (IX+0)        ; signed weight
    PUSH DE
    LD E, A
    RLA
    SBC A, A
    LD D, A             ; DE = sign-extended weight
    LD A, (AI_PLR)
    CP C
    JR NZ, .ev_sub
    ADD HL, DE
    JR .ev_p
.ev_sub:
    OR A
    SBC HL, DE
.ev_p:
    POP DE
.ev_n:
    INC IX
    DJNZ .ev_lp
    RET

.ev_end:
    ; Endgame (<=10 empties): pure disc difference x 8!
    LD DE, RAM_BOARD
    LD B, 64
.ee_lp:
    LD A, (DE)
    INC DE
    OR A
    JR Z, .ee_n
    LD C, A
    LD A, (AI_PLR)
    CP C
    JR NZ, .ee_sub
    PUSH DE
    LD DE, 8
    ADD HL, DE
    POP DE
    JR .ee_n
.ee_sub:
    PUSH DE
    LD DE, 8
    OR A
    SBC HL, DE
    POP DE
.ee_n:
    DJNZ .ee_lp
    RET

; Classic Othello 8x8 Strategic Weight Table (signed 8-bit: Corners +100, X -45, C -20, Edges +12)
WEIGHT_TBL:
    DB  100, $EC,  12,   6,   6,  12, $EC, 100
    DB  $EC, $D3, $FC, $FE, $FE, $FC, $D3, $EC
    DB   12, $FC,   4,   2,   2,   4, $FC,  12
    DB    6, $FE,   2,   1,   1,   2, $FE,   6
    DB    6, $FE,   2,   1,   1,   2, $FE,   6
    DB   12, $FC,   4,   2,   2,   4, $FC,  12
    DB  $EC, $D3, $FC, $FE, $FE, $FC, $D3, $EC
    DB  100, $EC,  12,   6,   6,  12, $EC, 100

; ============================================================================
; Render Upper Playfield (32x16): Side Panels + 8x8 Board (2x2 tiles/cell)
; ============================================================================
REV_RENDER_FULL:
    ; 1) Fill background with dark backdrop tile 40
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 40
    LDIR

    ; 2) Left/Right board trim & row numbers 1..8 (col 7 = digits 56..63, col 24 = trim 41)
    LD B, 8
    LD HL, RAM_PNT + 7
    LD A, 56
.rn_lp:
    LD (HL), A
    INC A
    LD DE, 64
    ADD HL, DE
    DJNZ .rn_lp

    LD B, 16
    LD HL, RAM_PNT + 24
.tr_lp:
    LD (HL), 41
    LD DE, 32
    ADD HL, DE
    DJNZ .tr_lp

    ; 3) Left Side Panel (BLACK Emblem at rows 2..3, cols 2..3)
    LD A, 45
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 46
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 47
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 48
    LD (RAM_PNT + 3*32 + 3), A

    ; Right Side Panel (WHITE Emblem at rows 2..3, cols 27..28)
    LD A, 49
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 50
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 51
    LD (RAM_PNT + 3*32 + 27), A
    LD A, 52
    LD (RAM_PNT + 3*32 + 28), A

    ; Dividers (row 5)
    LD HL, RAM_PNT + 5*32 + 1
    LD B, 5
.dl1: LD (HL), 55
    INC HL
    DJNZ .dl1
    LD HL, RAM_PNT + 5*32 + 26
    LD B, 5
.dl2: LD (HL), 55
    INC HL
    DJNZ .dl2

    ; Turn indicator stars (row 2, col 5 for Black; row 2, col 26 for White)
    LD A, (G_STATE)
    CP 3
    JR Z, .no_star
    LD A, (G_TURN)
    CP 1
    JR NZ, .w_star
    LD A, 53
    LD (RAM_PNT + 2*32 + 5), A
    JR .no_star
.w_star:
    LD A, 53
    LD (RAM_PNT + 2*32 + 26), A
.no_star:

    ; 4) Live Disc Count Vertical Gauges (8 levels, rows 14 down to 7, 1 bar = 4 discs, max 8)
    ; Black gauge at cols 2..3
    LD A, (G_BLK_CNT)
    ADD A, 3
    RRCA
    RRCA
    AND 15
    CP 9
    JR C, .bg_ok
    LD A, 8
.bg_ok:
    LD C, A             ; filled rows
    LD B, 8
    LD HL, RAM_PNT + 14*32 + 2
.bg_lp:
    LD A, C
    OR A
    JR Z, .bg_em
    DEC C
    LD A, 42            ; Cyan filled bar
    JR .bg_wr
.bg_em:
    LD A, 44            ; Empty gauge slot
.bg_wr:
    LD (HL), A
    INC HL
    LD (HL), A
    DEC HL
    LD DE, $FFE0        ; -32 (up 1 row)
    ADD HL, DE
    DJNZ .bg_lp

    ; White gauge at cols 27..28
    LD A, (G_WHT_CNT)
    ADD A, 3
    RRCA
    RRCA
    AND 15
    CP 9
    JR C, .wg_ok
    LD A, 8
.wg_ok:
    LD C, A
    LD B, 8
    LD HL, RAM_PNT + 14*32 + 27
.wg_lp:
    LD A, C
    OR A
    JR Z, .wg_em
    DEC C
    LD A, 43            ; White filled bar
    JR .wg_wr
.wg_em:
    LD A, 44
.wg_wr:
    LD (HL), A
    INC HL
    LD (HL), A
    DEC HL
    LD DE, $FFE0
    ADD HL, DE
    DJNZ .wg_lp

    ; 5) Render 8x8 Board Cells into cols 8..23, rows 0..15 (2x2 tiles per cell!)
    XOR A               ; idx = 0..63
.bd_lp:
    LD (TMP_0), A
    LD E, A
    LD D, 0
    ; Determine cell visual state:
    ;   If flipping (G_FLIP_CNT > 0 and idx in RAM_FLIPS) -> state 4 (flip mid-frame)
    CALL IS_FLIPPING_IDX
    JR Z, .st_flp
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .st_blk
    CP 2
    JR Z, .st_wht
    ; Empty: show legal marker if RAM_LEGAL[idx] > 0 AND human turn (G_STATE == 0)
    LD A, (G_STATE)
    OR A
    JR NZ, .st_emp
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .st_emp
    LD A, 4             ; Legal move tile offset (+4)
    JR .got_st
.st_emp:
    XOR A               ; Empty (+0)
    JR .got_st
.st_blk:
    LD A, 8             ; Black disc (+8)
    JR .got_st
.st_wht:
    LD A, 12            ; White disc (+12)
    JR .got_st
.st_flp:
    LD A, 16            ; Flip mid-frame (+16)

.got_st:
    LD (TMP_1), A       ; state offset (0,4,8,12,16)
    ; Compute parity = (r + c) & 1 -> add 20 if odd!
    LD A, (TMP_0)
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    LD C, A             ; C = r
    LD A, B
    AND 7
    LD B, A             ; B = c
    ADD A, C
    AND 1
    LD A, (TMP_1)
    JR Z, .par_ok
    ADD A, 20
.par_ok:
    LD (TMP_1), A       ; base tile ID (TL)

    ; PNT addr = RAM_PNT + (r*2)*32 + (8 + c*2) = RAM_PNT + r*64 + c*2 + 8
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL          ; r * 64
    LD A, B
    ADD A, A
    ADD A, 8
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE

    LD A, (TMP_1)
    LD (HL), A          ; TL
    INC HL
    INC A
    LD (HL), A          ; TR
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A          ; BL
    INC HL
    INC A
    LD (HL), A          ; BR

    LD A, (TMP_0)
    INC A
    CP 64
    JP C, .bd_lp

    ; Blit full 512B RAM_PNT to VRAM_PNT
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Check if index E is in RAM_FLIPS[0..G_FLIP_CNT-1] -> Z if yes, NZ if no (preserves DE)
IS_FLIPPING_IDX:
    LD A, (G_FLIP_CNT)
    OR A
    JR Z, .ifi_no
    LD B, A
    LD HL, RAM_FLIPS
    LD A, E
.ifi_lp:
    CP (HL)
    RET Z               ; Z = found!
    INC HL
    DJNZ .ifi_lp
.ifi_no:
    LD A, 1
    OR A                ; NZ = not found
    RET

; Build dynamic move log string in DYN_MSG: "> BLACK PLAYED D3 (+1)!"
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
    LD A, (G_LAST_IDX)
    AND 7
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, (G_LAST_IDX)
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, '1'
    LD (DE), A
    INC DE
    LD A, ' '
    LD (DE), A
    INC DE
    LD A, '('
    LD (DE), A
    INC DE
    LD A, '+'
    LD (DE), A
    INC DE
    LD A, (G_LAST_FLPS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD A, (HL)
    CP '0'
    JR Z, .bml_d1
    LD (DE), A
    INC DE
.bml_d1:
    INC HL
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, ')'
    LD (DE), A
    INC DE
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

; Build SAT: 4-corner 16x16 cursor brackets + Last-Move center red marker!
REV_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Cursor pixel coords: x = 64 + CUR_C*16, y = CUR_R*16
    LD A, (CUR_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 64
    LD D, A             ; cur_x
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A             ; cur_y

    ; Cursor color: Bright Cyan ($07) on legal cell, Light Yellow ($0B) on normal, blinking slightly
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD BC, CUR_C
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (CUR_C)
    OR B
    PUSH HL
    LD L, A
    LD H, 0
    LD BC, RAM_LEGAL
    ADD HL, BC
    LD A, (HL)
    POP HL
    OR A
    LD C, $0E           ; Soft gray on illegal cell
    JR Z, .cc_ok
    LD A, (V_FRAME)
    AND 16
    LD C, $07           ; Bright Cyan on legal cell
    JR Z, .cc_ok
    LD C, $0F           ; Pulse White
.cc_ok:
    ; Hide cursor during Game Over
    LD A, (G_STATE)
    CP 3
    JR Z, .sat_lm

    ; Sprite 0: TL (cur_x, cur_y)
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

    ; Sprite 1: TR (cur_x+8, cur_y)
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

    ; Sprite 2: BL (cur_x, cur_y+8)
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

    ; Sprite 3: BR (cur_x+8, cur_y+8)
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

.sat_lm:
    ; Sprite 4: Last-Move Marker (Red $08 dot centered on last placed disc!)
    LD A, (G_LAST_IDX)
    CP $FF
    JR Z, .sat_e
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 3            ; y + 4 - 1
    LD (HL), A
    INC HL
    LD A, B
    AND 7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 68           ; 64 + x + 4
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), $08        ; Crisp Medium Red dot!
    INC HL

.sat_e:
    LD (HL), $D0
    RET

REV_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

; ============================================================================
; Bank 2 HUD (Labels + Partial Fast Numeric Updates)
; ============================================================================
HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_BLK
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_WHT
    LD B, 76
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_TURN
    LD B, 148
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_MOVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_LAST
    LD B, 76
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_MODE
    LD B, 148
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    ; Clear dynamic fields on Row 1 (y=10) & Row 2 (y=18)
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD DE, RAM_HUD_PGT + 256 + 113
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 176
    LD DE, RAM_HUD_PGT + 256 + 177
    LD BC, 63
    LD (HL), 0
    LDIR

    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 112
    LD DE, RAM_HUD_PGT + 512 + 113
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 176
    LD DE, RAM_HUD_PGT + 512 + 177
    LD BC, 63
    LD (HL), 0
    LDIR

    ; Row 1: BLACK count, WHITE count, TURN
    LD A, (G_BLK_CNT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_WHT_CNT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 3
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
    LD B, 178
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: MOVES count, LAST coord, MODE
    LD A, (G_MOVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_LAST_IDX)
    CP $FF
    JR NZ, .hl_xy
    LD HL, STR_DASH
    JR .hl_d
.hl_xy:
    LD B, A
    AND 7
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, '1'
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
.hl_d:
    LD B, 112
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
    LD B, 178
    LD C, 18
    CALL HUD_DRAW_STR

    ; Upload Row 1 & Row 2 (512B) cleanly
    LD A, 1
    LD B, 2
    CALL HUD_UPLOAD_ROWS
    RET

; ============================================================================
; Input, PSG Audio & Standard PJ06 Library Routines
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

REV_PSG_UPDATE:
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
    ; Type 2: low buzz (illegal / pass)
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
.s1: ; crisp disc snap
    LD A, 4
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s3: ; bright flip chime
    LD A, 4
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s4: ; victory fanfare note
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
.s6: ; soft cursor / typewriter tick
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

STR_TITLE:     DB "REVERSI 8X8", 0
STR_BADGE:     DB "[TABLETOP #1]", 0
STR_BLK:       DB "BLACK", 0
STR_WHT:       DB "WHITE", 0
STR_TURN:      DB "TURN", 0
STR_MOVES:     DB "MOVES", 0
STR_LAST:      DB "LAST", 0
STR_MODE:      DB "MODE", 0
STR_DASH:      DB "--", 0
STR_T_BLK:     DB "BLACK", 0
STR_T_WHT:     DB "WHITE", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_END:     DB "FINISH", 0
STR_M_CPU:     DB "1P-CPU", 0
STR_M_2P:      DB "2P-VS", 0
STR_KEY_GUIDE: DB "[ARROWS]MOVE  [Z/X/SP]PLACE  [M]1P/2P  [R]RESET", 0

MSG_B1:        DB "> REVERSI 8X8 (2-PLY STRATEGIC CPU AI) READY!", 0
MSG_B2:        DB "> YELLOW DOTS = LEGAL MOVES. RED DOT = LAST MOVE.", 0
MSG_B3:        DB "> BLACK GOES FIRST! PLACE YOUR DISC!", 0
MSG_PL_B:      DB "> BLACK PLAYED ", 0
MSG_PL_W:      DB "> WHITE PLAYED ", 0
MSG_PASS:      DB "> NO LEGAL MOVES! PASSING TURN...", 0
MSG_WIN_B:     DB "> GAME OVER! BLACK WINS! PRESS SPACE TO REMATCH.", 0
MSG_WIN_W:     DB "> GAME OVER! WHITE WINS! PRESS SPACE TO REMATCH.", 0
MSG_DRAW:      DB "> GAME OVER! DRAW MATCH! PRESS SPACE TO REMATCH.", 0
MSG_RST:       DB "> BOARD RESET! NEW MATCH STARTED!", 0
MSG_M1P:       DB "> MODE: 1P (BLACK) VS CPU (WHITE)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/rev_assets/rev_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/rev_assets/rev_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/rev_assets/rev_pct.bin"
"""

def build_reversi():
    src = make_reversi_z80_clean()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_reversi.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_reversi.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_reversi.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_reversi()
