#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#4) — BACKGAMMON 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Authentic Backgammon on MSX1 SCREEN 2:
  - Full 24 points (12 top + 12 bottom, 2x6 tapered red/gold spikes) + Center Bar + Bear-Off Tray
    fitting exact 32x16 upper playfield with ZERO color clash!
  - Large 16x16 (2x2 tile) Dice 1..6 (Active White / Used Dim Gray) with rolling animation
  - Complete rules: standard 15-checker setup, Doubles (4 moves!), Hit & Bar Re-entry,
    exact & higher-die Bear-Off, automatic blocked-turn pass, live Pip Count race (167 -> 0)!
  - Intuitive UX: Legal-source Cyan rail markers, real-time Yellow Destination Preview sprite,
    [S] Swap active die, [M] 1P-CPU / 2P-VS toggle, [R] Reset
  - Strategic Z80 CPU AI: Hit priority, Make-Point (2-checker safety/prime), Blot protection,
    Bear-Off rush, and avoiding exposed blots & breaking safe anchors!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_backgammon_z80():
    return """; PJ06 BACKGAMMON 8x8 — Classic Backgammon (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_PTS     EQU $C800   ; 26B signed point counts [1..24]: +1..+15=White(YOU), -1..-15=Red(CPU)
RAM_PNT     EQU $CA00   ; 512B upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CC00   ; 32B SAT buffer (4 sprites + $D0)

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_KEY_L     EQU $D002
V_KEY_R     EQU $D003
V_KEY_U     EQU $D004
V_KEY_D     EQU $D005
V_KEY_ACT   EQU $D006
V_KEY_SWAP  EQU $D007
V_KEY_MODE  EQU $D008
V_KEY_RST   EQU $D009
V_OLD_ACT   EQU $D00A
V_OLD_SWAP  EQU $D00B
V_OLD_MODE  EQU $D00C
V_OLD_RST   EQU $D00D
V_REP_TMR   EQU $D00E

G_TURN      EQU $D010   ; 1=White(YOU, 24->1), 2=Red(CPU/2P, 1->24)
G_MODE      EQU $D011   ; 0=1P-CPU, 1=2P-VS
G_STATE     EQU $D012   ; 0=WAIT_ROLL, 1=ROLLING, 2=HUMAN_PLAY, 3=CPU_WAIT, 4=GAME_OVER
G_BAR_W     EQU $D013   ; White checkers on Bar
G_BAR_R     EQU $D014   ; Red checkers on Bar
G_OFF_W     EQU $D015   ; White checkers borne off (15 = WIN!)
G_OFF_R     EQU $D016   ; Red checkers borne off (15 = WIN!)
G_PIP_W_LO  EQU $D017   ; 16-bit White pip count
G_PIP_W_HI  EQU $D018
G_PIP_R_LO  EQU $D019   ; 16-bit Red pip count
G_PIP_R_HI  EQU $D01A

G_ROLL_TMR  EQU $D01B
G_CPU_TMR   EQU $D01C
DICE_V0     EQU $D01D   ; Displayed die 0 (1..6)
DICE_V1     EQU $D01E   ; Displayed die 1 (1..6)
DICE_REM    EQU $D020   ; 4B remaining dice slots [0..3] (0=used)
DICE_SEL    EQU $D024   ; Active die slot index (0..3)
DICE_LEFT   EQU $D025   ; Count of unused dice (0..4)

CUR_PT      EQU $D026   ; Selected source point (1..24, or 25=W-Bar, 0=R-Bar)
PRV_DST     EQU $D027   ; Preview destination ($00=none, 1..24, or $FE=BEAR OFF)
PRV_SLOT    EQU $D028   ; Which DICE_REM slot executes PRV_DST
HUD_DIRTY   EQU $D029

; AI scratch
AI_BEST_SRC EQU $D030
AI_BEST_SLT EQU $D031
AI_BEST_DST EQU $D032
AI_BEST_LO  EQU $D033
AI_BEST_HI  EQU $D034
AI_CUR_SRC  EQU $D035
AI_CUR_SLT  EQU $D036
AI_CUR_DST  EQU $D037
AI_HIT_FLG  EQU $D038

SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F
TW_ACTIVE   EQU $D040
TW_IDX      EQU $D041
TW_X        EQU $D042
TW_TMR      EQU $D043
LOG_BUF_0   EQU $D050
LOG_BUF_1   EQU $D084
LOG_BUF_2   EQU $D0B8

TMP_0       EQU $D100
TMP_1       EQU $D101
TMP_2       EQU $D102
TMP_3       EQU $D103
TMP_4       EQU $D104
TMP_5       EQU $D105
NUM_STR     EQU $D110
DYN_MSG     EQU $D120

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
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1024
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

    CALL BG_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BG_BLIT_SAT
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
    CALL BG_CHECK_CTRL
    CALL BG_TICK_STATE
    CALL BG_BUILD_SAT
    CALL BG_PSG_UPDATE
    JP MAIN_LOOP

BG_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $8B
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A          ; 0 = 1P vs CPU
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL BG_NEW_MATCH
    RET

BG_NEW_MATCH:
    LD HL, RAM_PTS
    LD DE, RAM_PTS + 1
    LD BC, 25
    LD (HL), 0
    LDIR

    ; Standard Backgammon 15-checker setup!
    ; White (YOU, moves 24 -> 1): pt24=+2, pt13=+5, pt8=+3, pt6=+5
    LD A, 2
    LD (RAM_PTS + 24), A
    LD A, 5
    LD (RAM_PTS + 13), A
    LD A, 3
    LD (RAM_PTS + 8), A
    LD A, 5
    LD (RAM_PTS + 6), A

    ; Red (CPU, moves 1 -> 24): pt1=-2, pt12=-5, pt17=-3, pt19=-5
    LD A, $FE               ; -2
    LD (RAM_PTS + 1), A
    LD A, $FB               ; -5
    LD (RAM_PTS + 12), A
    LD A, $FD               ; -3
    LD (RAM_PTS + 17), A
    LD A, $FB               ; -5
    LD (RAM_PTS + 19), A

    XOR A
    LD (G_BAR_W), A
    LD (G_BAR_R), A
    LD (G_OFF_W), A
    LD (G_OFF_R), A
    LD (G_STATE), A         ; 0 = WAIT_ROLL
    LD (DICE_REM), A
    LD (DICE_REM + 1), A
    LD (DICE_REM + 2), A
    LD (DICE_REM + 3), A
    LD (DICE_LEFT), A
    LD (DICE_SEL), A
    LD (PRV_DST), A
    LD A, 1
    LD (G_TURN), A          ; White (YOU) rolls first!
    LD (DICE_V0), A
    LD A, 6
    LD (DICE_V1), A
    LD A, 13
    LD (CUR_PT), A

    CALL BG_CALC_PIPS
    CALL BG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

BG_CHECK_CTRL:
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
    CALL BG_NEW_MATCH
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
    JR Z, .m1
    LD HL, MSG_M2P
    JR .mg
.m1:
    LD HL, MSG_M1P
.mg:
    CALL LOG_PUSH
    CALL BG_NEW_MATCH
    RET

; State Machine: 0=WAIT_ROLL, 1=ROLLING, 2=HUMAN_PLAY, 3=CPU_WAIT, 4=GAME_OVER
BG_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, BG_ST_WAIT_ROLL
    CP 1
    JP Z, BG_ST_ROLLING
    CP 2
    JP Z, BG_ST_HUMAN
    CP 3
    JP Z, BG_ST_CPU
    ; State 4: GAME_OVER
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
    CALL BG_NEW_MATCH
    RET

; State 0: Wait for player to press SPACE to roll (or CPU auto-rolls!)
BG_ST_WAIT_ROLL:
    LD A, (G_MODE)
    OR A
    JR NZ, .wr_hum
    LD A, (G_TURN)
    CP 2
    JR NZ, .wr_hum
    ; CPU auto-roll!
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    LD A, (HL)
    OR A
    JR NZ, .wr_cd
    LD A, 10
    LD (HL), A
    RET
.wr_cd:
    DEC (HL)
    RET NZ
    JR .start_roll
.wr_hum:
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
.start_roll:
    LD A, 1
    LD (G_STATE), A
    LD A, 12
    LD (G_ROLL_TMR), A
    LD A, 5
    CALL PLAY_SFX
    RET

; State 1: Rolling Dice Animation (12 frames -> settle dice & check legal moves!)
BG_ST_ROLLING:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    ; Animate faces every 2 frames
    LD A, (G_ROLL_TMR)
    AND 1
    JR NZ, .rl_dec
    CALL RAND_DIE
    LD (DICE_V0), A
    CALL NEXT_RNG
    CALL RAND_DIE
    LD (DICE_V1), A
    CALL BG_RENDER_FULL
    LD A, 6
    CALL PLAY_SFX
.rl_dec:
    LD HL, G_ROLL_TMR
    DEC (HL)
    RET NZ

    ; Dice settled! Populate DICE_REM[0..3]
    LD A, (DICE_V0)
    LD (DICE_REM), A
    LD B, A
    LD A, (DICE_V1)
    LD (DICE_REM + 1), A
    CP B
    JR Z, .rl_dbl
    XOR A
    LD (DICE_REM + 2), A
    LD (DICE_REM + 3), A
    LD A, 2
    LD (DICE_LEFT), A
    JR .rl_lg
.rl_dbl:
    ; DOUBLES! 4 moves!
    LD (DICE_REM + 2), A
    LD (DICE_REM + 3), A
    LD A, 4
    LD (DICE_LEFT), A
.rl_lg:
    XOR A
    LD (DICE_SEL), A
    CALL BUILD_ROLL_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH
    LD A, 3
    CALL PLAY_SFX
    CALL BG_BEGIN_STEP
    RET

; Helper: Generate random die 1..6 using V_RNG
RAND_DIE:
    LD A, (V_RNG)
    AND 7
    CP 6
    JR C, .rd_o
    SUB 6
.rd_o:
    INC A
    RET

; After rolling or executing a step, prepare next step or end turn!
BG_BEGIN_STEP:
    ; Check win first!
    LD A, (G_OFF_W)
    CP 15
    JP NC, BG_WIN_WHITE
    LD A, (G_OFF_R)
    CP 15
    JP NC, BG_WIN_RED

    ; Any dice left?
    LD A, (DICE_LEFT)
    OR A
    JP Z, BG_SWITCH_TURN

    ; Make sure DICE_SEL points to a non-zero remaining die
    CALL ENSURE_VALID_DIE_SEL

    ; Check if ANY legal move exists for current player with remaining dice!
    CALL FIND_FIRST_LEGAL_SRC
    CP $FF
    JR NZ, .has_mv
    ; Blocked! No legal moves!
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_BLK
    CALL LOG_PUSH
    JP BG_SWITCH_TURN

.has_mv:
    LD (CUR_PT), A          ; Auto-snap cursor to first legal source!
    LD A, (G_MODE)
    OR A
    JR NZ, .to_hum
    LD A, (G_TURN)
    CP 2
    JR NZ, .to_hum
    ; CPU turn!
    LD A, 3
    LD (G_STATE), A
    LD A, 16
    LD (G_CPU_TMR), A
    XOR A
    LD (PRV_DST), A
    CALL BG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.to_hum:
    LD A, 2
    LD (G_STATE), A
    CALL BG_UPDATE_PREVIEW
    CALL BG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

BG_SWITCH_TURN:
    XOR A
    LD (DICE_LEFT), A
    LD (DICE_REM), A
    LD (DICE_REM + 1), A
    LD (DICE_REM + 2), A
    LD (DICE_REM + 3), A
    LD (PRV_DST), A
    LD (G_STATE), A         ; 0 = WAIT_ROLL
    LD (G_CPU_TMR), A
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    CALL BG_CALC_PIPS
    CALL BG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

BG_WIN_WHITE:
    LD A, 4
    LD (G_STATE), A
    XOR A
    LD (PRV_DST), A
    CALL BG_CALC_PIPS
    CALL BG_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_WIN_W
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

BG_WIN_RED:
    LD A, 4
    LD (G_STATE), A
    XOR A
    LD (PRV_DST), A
    CALL BG_CALC_PIPS
    CALL BG_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_WIN_R
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; State 2: Human Source Selection, Die Swap [S], and Move Execution [SPACE]
BG_ST_HUMAN:
    ; Swap active die [S]
    LD A, (V_KEY_SWAP)
    LD B, A
    LD A, (V_OLD_SWAP)
    LD C, A
    LD A, B
    LD (V_OLD_SWAP), A
    OR A
    JR Z, .hm_mv
    LD A, C
    OR A
    JR NZ, .hm_mv
    CALL SWAP_DIE_SEL
    CALL BG_UPDATE_PREVIEW
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.hm_mv:
    ; If player has checkers on Bar -> cursor stays locked on Bar!
    LD A, (G_TURN)
    CP 1
    JR NZ, .hm_br
    LD A, (G_BAR_W)
    OR A
    JR Z, .hm_dir
    LD A, 25
    LD (CUR_PT), A
    JP .hm_act
.hm_br:
    LD A, (G_BAR_R)
    OR A
    JR Z, .hm_dir
    XOR A
    LD (CUR_PT), A
    JP .hm_act

.hm_dir:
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
    JR .hm_act
.has_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_d
    DEC A
    LD (V_REP_TMR), A
    JR .hm_act
.do_d:
    LD A, 8
    LD (V_REP_TMR), A
    ; Visual left/right navigation depends on top row (13..24 -> +1 right) vs bot row (12..1 -> -1 right)
    LD A, (CUR_PT)
    CP 13
    JR C, .bot_nav
    ; Top row (13..24)
    LD A, (V_KEY_R)
    OR A
    JR Z, .tn_l
    LD A, (CUR_PT)
    INC A
    CP 25
    JR C, .set_c
    LD A, 13
    JR .set_c
.tn_l:
    LD A, (V_KEY_L)
    OR A
    JR Z, .tn_ud
    LD A, (CUR_PT)
    DEC A
    CP 13
    JR NC, .set_c
    LD A, 24
    JR .set_c
.tn_ud:
    ; Jump to mirrored bottom point: 25 - CUR_PT
    LD A, 25
    LD HL, CUR_PT
    SUB (HL)
    JR .set_c

.bot_nav:
    ; Bottom row (12..1: left=12, right=1)
    LD A, (V_KEY_R)
    OR A
    JR Z, .bn_l
    LD A, (CUR_PT)
    DEC A
    OR A
    JR NZ, .set_c
    LD A, 12
    JR .set_c
.bn_l:
    LD A, (V_KEY_L)
    OR A
    JR Z, .bn_ud
    LD A, (CUR_PT)
    INC A
    CP 13
    JR C, .set_c
    LD A, 1
    JR .set_c
.bn_ud:
    ; Jump to mirrored top point: 25 - CUR_PT
    LD A, 25
    LD HL, CUR_PT
    SUB (HL)

.set_c:
    LD (CUR_PT), A
    CALL BG_UPDATE_PREVIEW
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A

.hm_act:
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
    CALL BG_UPDATE_PREVIEW
    LD A, (PRV_DST)
    OR A
    JR NZ, .do_hm_mv
    LD A, 2
    CALL PLAY_SFX
    RET
.do_hm_mv:
    LD A, (CUR_PT)
    LD B, A
    LD A, (PRV_DST)
    LD C, A
    LD A, (PRV_SLOT)
    CALL BG_EXEC_MOVE
    CALL BG_BEGIN_STEP
    RET

; State 3: CPU Wait & Strategic Move Execution
BG_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    LD A, (AI_BEST_SRC)
    CP $FF
    JP Z, BG_SWITCH_TURN
    LD B, A
    LD (CUR_PT), A
    LD A, (AI_BEST_DST)
    LD C, A
    LD A, (AI_BEST_SLT)
    CALL BG_EXEC_MOVE
    CALL BG_BEGIN_STEP
    RET

; ============================================================================
; Core Backgammon Rules: CAN_MOVE_ONE, ALL_IN_HOME, BG_EXEC_MOVE
; ============================================================================
; ALL_IN_HOME: A=player (1=White, 2=Red) -> A=1 if all 15 checkers in home board, else 0
ALL_IN_HOME:
    CP 1
    JR NZ, .ah_r
    LD A, (G_BAR_W)
    OR A
    JR NZ, .ah_no
    LD HL, RAM_PTS + 7
    LD B, 18            ; pts 7..24 must have no positive (White) checkers
.ah_wl:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .ah_wn
    BIT 7, A
    JR Z, .ah_no        ; positive = White outside home!
.ah_wn:
    DJNZ .ah_wl
    LD A, 1
    RET
.ah_r:
    LD A, (G_BAR_R)
    OR A
    JR NZ, .ah_no
    LD HL, RAM_PTS + 1
    LD B, 18            ; pts 1..18 must have no negative (Red) checkers
.ah_rl:
    LD A, (HL)
    INC HL
    BIT 7, A
    JR NZ, .ah_no       ; negative = Red outside home!
    DJNZ .ah_rl
    LD A, 1
    RET
.ah_no:
    XOR A
    RET

; CAN_MOVE_ONE: B=src (0..25), C=die (1..6), A=player (1 or 2)
; Returns: A = 0 (illegal), 1..24 (dest pt), or $FE (BEAR OFF!)
CAN_MOVE_ONE:
    CP 1
    JP NZ, .cm_red

    ; --- WHITE (YOU: 24 -> 1, Bar=25) ---
    LD A, (G_BAR_W)
    OR A
    JR Z, .cm_w_norm
    ; Must enter from Bar (src == 25)!
    LD A, B
    CP 25
    JP NZ, .cm_no
    LD A, 25
    SUB C               ; dst = 25 - die (19..24)
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    CP $FE              ; -2 or lower -> blocked by Red!
    JP Z, .cm_no
    BIT 7, A
    JP Z, .cm_ok_e
    CP $FF              ; exactly -1 (Red blot) -> HIT OK!
    JP Z, .cm_ok_e
    JP .cm_no

.cm_w_norm:
    LD A, B
    OR A
    JP Z, .cm_no
    CP 25
    JP NC, .cm_no
    LD E, B
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .cm_no
    BIT 7, A
    JP NZ, .cm_no       ; belongs to Red!
    ; Check dst = B - C
    LD A, B
    SUB C
    JR Z, .cm_w_bo      ; exact bear-off!
    JR C, .cm_w_bo_hi   ; overshot bear-off -> only legal if no White checker higher than B!
    ; Normal destination A (1..23)
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    BIT 7, A
    JP Z, .cm_ok_e      ; empty or White
    CP $FF              ; -1 = Red blot -> HIT OK!
    JP Z, .cm_ok_e
    JP .cm_no

.cm_w_bo:
    LD A, 1
    CALL ALL_IN_HOME
    OR A
    JP Z, .cm_no
    LD A, $FE
    RET
.cm_w_bo_hi:
    LD A, 1
    CALL ALL_IN_HOME
    OR A
    JP Z, .cm_no
    ; Check pts (B+1)..6 for any White checker!
    LD A, B
    INC A
.wbh_l:
    CP 7
    JR NC, .wbh_ok
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD D, (HL)
    LD A, D
    OR A
    JR Z, .wbh_n
    BIT 7, A
    JP Z, .cm_no        ; higher White checker exists!
.wbh_n:
    LD A, E
    INC A
    JR .wbh_l
.wbh_ok:
    LD A, $FE
    RET

.cm_red:
    ; --- RED (CPU/2P: 1 -> 24, Bar=0) ---
    LD A, (G_BAR_R)
    OR A
    JR Z, .cm_r_norm
    LD A, B
    OR A
    JP NZ, .cm_no
    LD E, C             ; dst = die (1..6)
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    BIT 7, A
    JP NZ, .cm_ok_e     ; Red point
    CP 2
    JP C, .cm_ok_e      ; 0 (empty) or 1 (White blot -> HIT!)
    JP .cm_no

.cm_r_norm:
    LD A, B
    OR A
    JP Z, .cm_no
    CP 25
    JP NC, .cm_no
    LD E, B
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    BIT 7, A
    JP Z, .cm_no        ; not Red!
    LD A, B
    ADD A, C
    CP 25
    JR Z, .cm_r_bo
    JR NC, .cm_r_bo_hi
    ; Normal destination A (2..24)
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    BIT 7, A
    JP NZ, .cm_ok_e
    CP 2
    JP C, .cm_ok_e
    JP .cm_no

.cm_r_bo:
    LD A, 2
    CALL ALL_IN_HOME
    OR A
    JP Z, .cm_no
    LD A, $FE
    RET
.cm_r_bo_hi:
    LD A, 2
    CALL ALL_IN_HOME
    OR A
    JP Z, .cm_no
    ; Check pts 19..(B-1) for any Red checker!
    LD A, 19
.rbh_l:
    CP B
    JR NC, .rbh_ok
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD D, (HL)
    BIT 7, D
    JP NZ, .cm_no       ; higher (further from 25) Red checker exists!
    LD A, E
    INC A
    JR .rbh_l
.rbh_ok:
    LD A, $FE
    RET

.cm_ok_e:
    LD A, E
    RET
.cm_no:
    XOR A
    RET

; Execute validated move: B=src (0..25), C=dst (1..24 or $FE), A=die_slot (0..3)
BG_EXEC_MOVE:
    ; Consume die slot A
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD (HL), 0
    LD HL, DICE_LEFT
    DEC (HL)
    XOR A
    LD (AI_HIT_FLG), A

    LD A, (G_TURN)
    CP 1
    JR NZ, .ex_red

    ; --- Execute White Move ---
    LD A, B
    CP 25
    JR NZ, .ex_ws
    LD HL, G_BAR_W
    DEC (HL)
    JR .ex_wd
.ex_ws:
    LD E, B
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    DEC (HL)
.ex_wd:
    LD A, C
    CP $FE
    JR NZ, .ex_wp
    LD HL, G_OFF_W
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    JR .ex_done
.ex_wp:
    LD E, C
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    CP $FF              ; Hit Red blot!
    JR NZ, .ex_wnh
    LD (HL), 1
    LD HL, G_BAR_R
    INC (HL)
    LD A, 1
    LD (AI_HIT_FLG), A
    LD A, 3
    CALL PLAY_SFX
    JR .ex_done
.ex_wnh:
    INC (HL)
    LD A, 1
    CALL PLAY_SFX
    JR .ex_done

.ex_red:
    ; --- Execute Red Move ---
    LD A, B
    OR A
    JR NZ, .ex_rs
    LD HL, G_BAR_R
    DEC (HL)
    JR .ex_rd
.ex_rs:
    LD E, B
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    INC (HL)            ; negative count approaches 0
.ex_rd:
    LD A, C
    CP $FE
    JR NZ, .ex_rp
    LD HL, G_OFF_R
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    JR .ex_done
.ex_rp:
    LD E, C
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    CP 1                ; Hit White blot!
    JR NZ, .ex_rnh
    LD (HL), $FF
    LD HL, G_BAR_W
    INC (HL)
    LD A, 1
    LD (AI_HIT_FLG), A
    LD A, 3
    CALL PLAY_SFX
    JR .ex_done
.ex_rnh:
    DEC (HL)            ; negative count grows
    LD A, 1
    CALL PLAY_SFX

.ex_done:
    PUSH BC
    CALL BG_CALC_PIPS
    POP BC
    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH
    RET

; Ensure DICE_SEL points to a non-zero slot in DICE_REM[0..3]
ENSURE_VALID_DIE_SEL:
    LD A, (DICE_SEL)
    AND 3
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ
    XOR A
.evs_l:
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .evs_f
    LD A, E
    INC A
    CP 4
    JR C, .evs_l
    RET
.evs_f:
    LD A, E
    LD (DICE_SEL), A
    RET

; Swap DICE_SEL to next remaining non-zero die slot
SWAP_DIE_SEL:
    LD A, (DICE_SEL)
    LD B, 4
.sw_l:
    INC A
    AND 3
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .sw_f
    LD A, E
    DJNZ .sw_l
    RET
.sw_f:
    LD A, E
    LD (DICE_SEL), A
    RET

; Update PRV_DST & PRV_SLOT for CUR_PT (tries DICE_SEL first, then any remaining die!)
BG_UPDATE_PREVIEW:
    XOR A
    LD (PRV_DST), A
    LD A, (DICE_LEFT)
    OR A
    RET Z
    ; Try active slot first
    LD A, (DICE_SEL)
    CALL .try_slot
    RET NZ
    ; Fallback: try other slots 0..3
    XOR A
.up_l:
    PUSH AF
    CALL .try_slot
    JR NZ, .up_ok
    POP AF
    INC A
    CP 4
    JR C, .up_l
    RET
.up_ok:
    POP AF
    RET
.try_slot:
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD C, A             ; die
    LD A, (CUR_PT)
    LD B, A
    PUSH DE
    LD A, (G_TURN)
    CALL CAN_MOVE_ONE
    POP DE
    OR A
    RET Z
    LD (PRV_DST), A
    LD A, E
    LD (PRV_SLOT), A
    LD A, 1
    OR A                ; NZ = found!
    RET

; Find first legal source point (0..25) for G_TURN -> A ($FF if none!)
FIND_FIRST_LEGAL_SRC:
    LD A, (G_TURN)
    CP 1
    JR NZ, .ff_r
    LD A, (G_BAR_W)
    OR A
    JR Z, .ff_w24
    LD B, 25
    CALL SRC_HAS_ANY_MOVE
    RET NZ
    LD A, $FF
    RET
.ff_w24:
    LD B, 24
.ff_wl:
    CALL SRC_HAS_ANY_MOVE
    RET NZ
    DJNZ .ff_wl
    LD A, $FF
    RET
.ff_r:
    LD A, (G_BAR_R)
    OR A
    JR Z, .ff_r1
    LD B, 0
    CALL SRC_HAS_ANY_MOVE
    RET NZ
    LD A, $FF
    RET
.ff_r1:
    LD B, 1
.ff_rl:
    CALL SRC_HAS_ANY_MOVE
    RET NZ
    INC B
    LD A, B
    CP 25
    JR C, .ff_rl
    LD A, $FF
    RET

; Does source point B have at least 1 legal move? -> NZ with A=B if yes, Z if no!
SRC_HAS_ANY_MOVE:
    PUSH BC
    LD E, 0
.shm_l:
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .shm_n
    LD C, A
    PUSH DE
    PUSH BC
    LD A, (G_TURN)
    CALL CAN_MOVE_ONE
    POP BC
    POP DE
    OR A
    JR NZ, .shm_yes
.shm_n:
    INC E
    LD A, E
    CP 4
    JR C, .shm_l
    POP BC
    XOR A               ; Z = none
    RET
.shm_yes:
    POP BC
    LD A, B
    OR 1                ; ensure NZ, then restore A=B!
    LD A, B
    RET

; ============================================================================
; Strategic Z80 Backgammon CPU AI (for Red: 1 -> 24, Bar=0, Home=19..24)
; Evaluates every legal (src, die_slot) pair and picks best strategic move!
; ============================================================================
CPU_CHOOSE_MOVE:
    LD A, $FF
    LD (AI_BEST_SRC), A
    LD A, $00
    LD (AI_BEST_LO), A
    LD A, $83           ; -32000
    LD (AI_BEST_HI), A

    XOR A               ; slot = 0..3
.ai_slp:
    LD (AI_CUR_SLT), A
    LD E, A
    LD D, 0
    LD HL, DICE_REM
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .ai_snx
    LD (TMP_5), A       ; die value

    LD B, 0             ; src = 0..24 (0=Bar!)
.ai_plp:
    LD A, B
    LD (AI_CUR_SRC), A
    LD A, (TMP_5)
    LD C, A
    LD A, 2             ; Red CPU
    PUSH BC
    CALL CAN_MOVE_ONE
    POP BC
    OR A
    JP Z, .ai_pnx
    LD (AI_CUR_DST), A

    ; --- Score candidate move (src=AI_CUR_SRC, dst=AI_CUR_DST) into signed HL ---
    LD HL, 0

    ; 1) Bar entry priority (+120)
    LD A, (AI_CUR_SRC)
    OR A
    JR NZ, .ev_bo
    LD DE, 120
    ADD HL, DE
.ev_bo:
    ; 2) Bear-Off rush (+95)
    LD A, (AI_CUR_DST)
    CP $FE
    JR NZ, .ev_dst
    LD DE, 95
    ADD HL, DE
    JP .ev_src

.ev_dst:
    ; Inspect destination RAM_PTS[dst]
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD C, (HL)          ; C = current signed count at dst
    LD HL, 0
    ; Restore bar bonus if src==0
    LD A, (AI_CUR_SRC)
    OR A
    JR NZ, .ev_d2
    LD DE, 120
    ADD HL, DE
.ev_d2:
    ; Hit White blot (C == +1)? -> +95 (+35 extra in Red home 19..24!)
    LD A, C
    CP 1
    JR NZ, .ev_mk
    LD DE, 95
    ADD HL, DE
    LD A, (AI_CUR_DST)
    CP 19
    JR C, .ev_src
    LD DE, 35
    ADD HL, DE
    JR .ev_src

.ev_mk:
    ; Make a safe 2-checker point (C == -1)? -> +80 (+35 extra in home 19..24!)
    CP $FF
    JR NZ, .ev_emp
    LD DE, 80
    ADD HL, DE
    LD A, (AI_CUR_DST)
    CP 19
    JR C, .ev_src
    LD DE, 35
    ADD HL, DE
    JR .ev_src

.ev_emp:
    ; Landing on empty point (C == 0) creates exposed blot! (-45 penalty)
    OR A
    JR NZ, .ev_st
    LD DE, 45
    OR A
    SBC HL, DE
    JR .ev_src
.ev_st:
    ; Stacking onto already-safe Red point (C <= -2): mild +15
    LD DE, 15
    ADD HL, DE

.ev_src:
    ; Inspect source RAM_PTS[src] (if src != 0)
    LD A, (AI_CUR_SRC)
    OR A
    JR Z, .ev_adv
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    POP HL
    ; Escaping our own lone blot (A == -1) -> +45!
    CP $FF
    JR NZ, .ev_brk
    LD DE, 45
    ADD HL, DE
    JR .ev_adv
.ev_brk:
    ; Breaking a safe 2-point anchor (A == -2) -> -38 penalty!
    CP $FE
    JR NZ, .ev_adv
    LD DE, 38
    OR A
    SBC HL, DE

.ev_adv:
    ; Advance bonus: favor bringing furthest checkers (small src) & home points + small RNG
    LD A, 25
    LD DE, AI_CUR_SRC
    EX DE, HL
    SUB (HL)
    EX DE, HL
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (V_RNG)
    AND 7
    LD E, A
    ADD HL, DE

    ; Signed compare HL > AI_BEST
    LD A, (AI_BEST_LO)
    LD E, A
    LD A, (AI_BEST_HI)
    LD D, A
    PUSH HL
    OR A
    SBC HL, DE
    JP M, .ai_nb
    POP HL
    LD A, L
    LD (AI_BEST_LO), A
    LD A, H
    LD (AI_BEST_HI), A
    LD A, (AI_CUR_SRC)
    LD (AI_BEST_SRC), A
    LD A, (AI_CUR_SLT)
    LD (AI_BEST_SLT), A
    LD A, (AI_CUR_DST)
    LD (AI_BEST_DST), A
    JR .ai_pnx
.ai_nb:
    POP HL

.ai_pnx:
    INC B
    LD A, B
    CP 25
    JP C, .ai_plp

.ai_snx:
    LD A, (AI_CUR_SLT)
    INC A
    CP 4
    JP C, .ai_slp
    RET

; ============================================================================
; Calculate Live 16-bit Pip Counts (G_PIP_W, G_PIP_R)
; ============================================================================
BG_CALC_PIPS:
    ; White pips = G_BAR_W * 25 + sum(pt * RAM_PTS[pt] for White)
    LD HL, 0
    LD A, (G_BAR_W)
    OR A
    JR Z, .pw_l0
    LD B, A
    LD DE, 25
.pw_b: ADD HL, DE
    DJNZ .pw_b
.pw_l0:
    LD B, 1
.pw_lp:
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR Z, .pw_n
    BIT 7, A
    JR NZ, .pw_n
    LD C, A
.pw_a:
    ADD HL, DE
    DEC C
    JR NZ, .pw_a
.pw_n:
    INC B
    LD A, B
    CP 25
    JR C, .pw_lp
    LD A, L
    LD (G_PIP_W_LO), A
    LD A, H
    LD (G_PIP_W_HI), A

    ; Red pips = G_BAR_R * 25 + sum((25-pt) * (-RAM_PTS[pt]) for Red)
    LD HL, 0
    LD A, (G_BAR_R)
    OR A
    JR Z, .pr_l0
    LD B, A
    LD DE, 25
.pr_b: ADD HL, DE
    DJNZ .pr_b
.pr_l0:
    LD B, 1
.pr_lp:
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    POP HL
    BIT 7, A
    JR Z, .pr_n
    NEG
    LD C, A
    LD A, 25
    SUB B
    LD E, A
    LD D, 0
.pr_a:
    ADD HL, DE
    DEC C
    JR NZ, .pr_a
.pr_n:
    INC B
    LD A, B
    CP 25
    JR C, .pr_lp
    LD A, L
    LD (G_PIP_R_LO), A
    LD A, H
    LD (G_PIP_R_HI), A
    RET

; ============================================================================
; Render Upper Playfield (32x16): 24 Points + Center Bar + Bear-Off Tray + 2x2 Dice
; ============================================================================
BG_RENDER_FULL:
    ; 1) Clear board interior to Black (0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Outer right margin (cols 28..31) subtle dark backdrop (113)
    LD B, 16
    LD HL, RAM_PNT + 28
.rm_l:
    LD (HL), 113
    INC HL
    LD (HL), 113
    INC HL
    LD (HL), 113
    INC HL
    LD (HL), 113
    LD DE, 29
    ADD HL, DE
    DJNZ .rm_l

    ; 2) Top & Bottom Gold Rails (row 0 & row 15, cols 0..27 = tile 2)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 27
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 15*32
    LD DE, RAM_PNT + 15*32 + 1
    LD BC, 27
    LD (HL), 2
    LDIR

    ; Left/Right vertical board borders (col 0 & col 27, rows 1..14 = tile 1)
    LD B, 14
    LD HL, RAM_PNT + 32
.vb_l:
    LD (HL), 1
    LD DE, 27
    ADD HL, DE
    LD (HL), 1
    LD DE, 5
    ADD HL, DE
    DJNZ .vb_l

    ; Center Bar pillar (cols 13..14, rows 1..14 = tile 3)
    LD B, 14
    LD HL, RAM_PNT + 32 + 13
.cb_l:
    LD (HL), 3
    INC HL
    LD (HL), 3
    LD DE, 31
    ADD HL, DE
    DJNZ .cb_l

    ; 3) Draw all 24 Points (Tapered Spikes + Stacked Checkers + Legal Rail Dots!)
    LD B, 1             ; pt = 1..24
.rp_lp:
    PUSH BC
    CALL RENDER_ONE_POINT
    POP BC
    INC B
    LD A, B
    CP 25
    JR C, .rp_lp

    ; 4) Draw Bar Checkers (White top rows 1..6 cols 13..14, Red bot rows 14..9 cols 13..14)
    LD A, (G_BAR_W)
    OR A
    JR Z, .rb_r
    LD C, A
    CP 6
    JR C, .rb_w1
    LD C, 6
.rb_w1:
    LD B, 1
.rb_wl:
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 13
    ADD HL, DE
    LD (HL), 56
    INC HL
    LD (HL), 57
    INC B
    DEC C
    JR NZ, .rb_wl
.rb_r:
    LD A, (G_BAR_R)
    OR A
    JR Z, .r_trays
    LD C, A
    CP 6
    JR C, .rb_r1
    LD C, 6
.rb_r1:
    LD B, 14
.rb_rl:
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 13
    ADD HL, DE
    LD (HL), 60
    INC HL
    LD (HL), 61
    DEC B
    DEC C
    JR NZ, .rb_rl

.r_trays:
    ; 5) Bear-Off Trays on right (cols 29..30: Red rows 1..6, White rows 14..9)
    ; Red Bear-Off Tray (top)
    LD A, (G_OFF_R)
    LD C, A             ; remaining count to fill
    LD B, 6
    LD HL, RAM_PNT + 1*32 + 29
.rt_lp:
    LD A, C
    OR A
    JR Z, .rt_e1
    DEC C
    LD (HL), 6          ; Red bar
    JR .rt_c2
.rt_e1:
    LD (HL), 4
.rt_c2:
    INC HL
    LD A, C
    OR A
    JR Z, .rt_e2
    DEC C
    LD (HL), 6
    JR .rt_n
.rt_e2:
    LD (HL), 4
.rt_n:
    LD DE, 31
    ADD HL, DE
    DJNZ .rt_lp

    ; White Bear-Off Tray (bottom)
    LD A, (G_OFF_W)
    LD C, A
    LD B, 6
    LD HL, RAM_PNT + 14*32 + 29
.wt_lp:
    LD A, C
    OR A
    JR Z, .wt_e1
    DEC C
    LD (HL), 5          ; White bar
    JR .wt_c2
.wt_e1:
    LD (HL), 4
.wt_c2:
    INC HL
    LD A, C
    OR A
    JR Z, .wt_e2
    DEC C
    LD (HL), 5
    JR .wt_n
.wt_e2:
    LD (HL), 4
.wt_n:
    LD DE, $FFDF        ; -33 (up 1 row, back 1 col)
    ADD HL, DE
    DJNZ .wt_lp

    ; 6) Large 2x2 Dice in Center Band (rows 7..8):
    ;    White turn -> right half cols 17 & 20; Red turn -> left half cols 4 & 7
    LD A, (G_TURN)
    CP 1
    LD B, 17
    JR Z, .dc_pos
    LD B, 4
.dc_pos:
    LD (TMP_4), A       ; save turn
    ; Die 0 at (col=B, row=7)
    LD A, (DICE_V0)
    LD C, A
    ; Active if DICE_REM[0] != 0 or DICE_REM[2] != 0 or ROLLING
    LD A, (G_STATE)
    CP 1
    JR Z, .d0_act
    LD A, (DICE_REM)
    LD HL, DICE_REM + 2
    OR (HL)
    JR NZ, .d0_act
    XOR A               ; dim
    JR .d0_dr
.d0_act:
    LD A, 1             ; bright active
.d0_dr:
    PUSH BC
    CALL DRAW_DIE_2X2
    POP BC

    ; Die 1 at (col=B+3, row=7)
    LD A, B
    ADD A, 3
    LD B, A
    LD A, (DICE_V1)
    LD C, A
    LD A, (G_STATE)
    CP 1
    JR Z, .d1_act
    LD A, (DICE_REM + 1)
    LD HL, DICE_REM + 3
    OR (HL)
    JR NZ, .d1_act
    XOR A
    JR .d1_dr
.d1_act:
    LD A, 1
.d1_dr:
    CALL DRAW_DIE_2X2

    ; Blit full 512B RAM_PNT -> VRAM_PNT
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Draw 2x2 Die at (col=B, row=7), face=C (1..6), active=A (1=bright 64.., 0=dim 88..)
DRAW_DIE_2X2:
    OR A
    LD A, 88
    JR Z, .dd_b
    LD A, 64
.dd_b:
    DEC C               ; 0..5
    SLA C
    SLA C               ; *4
    ADD A, C
    LD C, A             ; base tile
    LD L, B
    LD H, 0
    LD DE, RAM_PNT + 7*32
    ADD HL, DE
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    LD DE, 31
    ADD HL, DE
    INC C
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    RET

; Render Point B (1..24): Spike background + Checkers + Rail Legal Indicator!
RENDER_ONE_POINT:
    LD A, B
    LD (TMP_0), A       ; pt (1..24)
    ; Compute col (1..25) & is_top (1 if pt>=13, 0 if pt<=12)
    CALL PT_TO_COL
    LD (TMP_1), A       ; col
    LD A, (TMP_0)
    CP 13
    LD A, 0
    JR C, .rp_isb
    LD A, 1
.rp_isb:
    LD (TMP_2), A       ; is_top (1=top rows 1..6, 0=bot rows 14..9)

    ; Fetch signed checker count -> TMP_3 (abs count), TMP_4 (owner: 0=none, 1=White, 2=Red)
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_PTS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .rp_em
    BIT 7, A
    JR NZ, .rp_rd
    LD (TMP_3), A
    LD A, 1
    LD (TMP_4), A
    JR .rp_dr
.rp_rd:
    NEG
    LD (TMP_3), A
    LD A, 2
    LD (TMP_4), A
    JR .rp_dr
.rp_em:
    XOR A
    LD (TMP_3), A
    LD (TMP_4), A

.rp_dr:
    ; Legal-source dot on top/bottom rail if HUMAN_PLAY & SRC_HAS_ANY_MOVE!
    LD A, (G_STATE)
    CP 2
    JR NZ, .rp_s0
    LD A, (TMP_0)
    LD B, A
    CALL SRC_HAS_ANY_MOVE
    JR Z, .rp_s0
    ; Put cyan indicator tile 7 on row 0 (top) or row 15 (bot)!
    LD A, (TMP_2)
    OR A
    LD HL, RAM_PNT + 15*32
    JR Z, .rp_rdot
    LD HL, RAM_PNT
.rp_rdot:
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 7
    INC HL
    LD (HL), 7

.rp_s0:
    ; Draw 6 vertical slices (slice s = 0..5 from rail inward!)
    LD B, 0
.rp_sl:
    ; Screen row = (1 + s) if is_top else (14 - s)
    LD A, (TMP_2)
    OR A
    JR Z, .rp_brw
    LD A, 1
    ADD A, B
    JR .rp_rset
.rp_brw:
    LD A, 14
    SUB B
.rp_rset:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE          ; HL = PNT target (left half of 2-tile point)

    ; Is a checker present at slice B? (B < TMP_3)
    LD A, (TMP_3)
    CP B
    JR Z, .rp_spk
    JR C, .rp_spk
    ; Checker! If B==5 && TMP_3 > 6 -> use '+' stacked checker (+2)
    LD A, (TMP_4)
    CP 1
    LD C, 56            ; White norm
    JR Z, .rp_cp
    LD C, 60            ; Red norm
.rp_cp:
    LD A, B
    CP 5
    JR NZ, .rp_wc
    LD A, (TMP_3)
    CP 7
    JR C, .rp_wc
    INC C
    INC C               ; 58 (White+) or 62 (Red+)
.rp_wc:
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    JR .rp_sn

.rp_spk:
    ; Spike slice!
    ; Downward (is_top=1): slice index = B (0..5), Red=8..19, Gold=20..31
    ; Upward   (is_top=0): slice index = 5-B (5..0), Red=32..43, Gold=44..55
    LD A, (TMP_0)
    AND 1
    LD D, A             ; color parity (0=Red, 1=Gold)
    LD A, (TMP_2)
    OR A
    JR Z, .sp_up
    ; Downward
    LD A, D
    OR A
    LD C, 8
    JR Z, .sp_d1
    LD C, 20
.sp_d1:
    LD A, B
    ADD A, A
    ADD A, C
    JR .sp_wr
.sp_up:
    LD A, D
    OR A
    LD C, 32
    JR Z, .sp_u1
    LD C, 44
.sp_u1:
    LD A, 5
    SUB B
    ADD A, A
    ADD A, C
.sp_wr:
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

.rp_sn:
    INC B
    LD A, B
    CP 6
    JR C, .rp_sl
    RET

; Map point A (1..24, or 0/25=Bar) -> PNT column (1..25, Bar=13)
PT_TO_COL:
    OR A
    JR Z, .pc_bar
    CP 25
    JR Z, .pc_bar
    CP 13
    JR C, .pc_bot
    ; Top row: 13..18 -> cols 1,3,5,7,9,11; 19..24 -> cols 15,17,19,21,23,25
    SUB 13
    CP 6
    JR C, .pc_tl
    SUB 6
    ADD A, A
    ADD A, 15
    RET
.pc_tl:
    ADD A, A
    INC A
    RET
.pc_bot:
    ; Bot row: 12..7 -> cols 1,3,5,7,9,11; 6..1 -> cols 15,17,19,21,23,25
    CP 7
    JR C, .pc_br
    LD B, A
    LD A, 12
    SUB B
    ADD A, A
    INC A
    RET
.pc_br:
    LD B, A
    LD A, 6
    SUB B
    ADD A, A
    ADD A, 15
    RET
.pc_bar:
    LD A, 13
    RET

; Build SAT: Source Cursor (Sprites 0,1) + Destination Preview (Sprites 2,3)
BG_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JR NZ, .sat_end     ; Show cursors only during HUMAN_PLAY!

    ; Source Cursor (16x8 Cyan/White) at CUR_PT rail edge
    LD A, (CUR_PT)
    CALL PT_TO_CURSOR_XY ; D=x_px, E=y_px
    LD A, (V_FRAME)
    AND 16
    LD C, $07
    JR Z, .sc_ok
    LD C, $0F
.sc_ok:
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

    ; Destination Preview Target (16x8 Yellow/Light Green!)
    LD A, (PRV_DST)
    OR A
    JR Z, .sat_end
    CP $FE
    JR NZ, .dp_pt
    ; Bear-off preview on right tray (x=29*8=232, y=14*8=112 for White, y=1*8=8 for Red)
    LD D, 232
    LD A, (G_TURN)
    CP 1
    LD E, 112
    JR Z, .dp_dr
    LD E, 8
    JR .dp_dr
.dp_pt:
    CALL PT_TO_CURSOR_XY
.dp_dr:
    LD A, (V_FRAME)
    AND 8
    LD C, $0B           ; Bright Yellow
    JR Z, .dc_ok
    LD C, $03           ; Light Green pulse
.dc_ok:
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 2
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
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL

.sat_end:
    LD (HL), $D0
    RET

; Map pt A (0..25) -> sprite pixel (D=x, E=y) preserving HL!
PT_TO_CURSOR_XY:
    PUSH HL
    LD B, A
    CALL PT_TO_COL
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A             ; x = col * 8
    LD A, B
    OR A
    JR Z, .cy_rb
    CP 25
    JR Z, .cy_wb
    CP 13
    JR C, .cy_bot
    LD E, 8             ; top row 1 = 8px
    POP HL
    RET
.cy_bot:
    LD E, 112           ; bot row 14 = 112px
    POP HL
    RET
.cy_wb:
    LD E, 8
    POP HL
    RET
.cy_rb:
    LD E, 112
    POP HL
    RET

BG_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; Dynamic Logs (Roll & Move)
; ============================================================================
BUILD_ROLL_LOG:
    LD HL, MSG_RL_W
    LD A, (G_TURN)
    CP 1
    JR Z, .brl1
    LD HL, MSG_RL_R
.brl1:
    LD DE, DYN_MSG
.brl_c:
    LD A, (HL)
    OR A
    JR Z, .brl_d
    LD (DE), A
    INC HL
    INC DE
    JR .brl_c
.brl_d:
    LD A, (DICE_V0)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (DICE_V1)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, (DICE_V0)
    LD HL, DICE_V1
    CP (HL)
    JR NZ, .brl_e
    LD HL, STR_DBL
.brl_db:
    LD A, (HL)
    OR A
    JR Z, .brl_e
    LD (DE), A
    INC HL
    INC DE
    JR .brl_db
.brl_e:
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

; B=src, C=dst
BUILD_MOVE_LOG:
    PUSH BC
    LD HL, MSG_MV_W
    LD A, (G_TURN)
    CP 1
    JR Z, .bml1
    LD HL, MSG_MV_R
.bml1:
    LD DE, DYN_MSG
.bml_c:
    LD A, (HL)
    OR A
    JR Z, .bml_s
    LD (DE), A
    INC HL
    INC DE
    JR .bml_c
.bml_s:
    POP BC
    PUSH BC
    LD A, B
    OR A
    JR Z, .bml_sb
    CP 25
    JR Z, .bml_sb
    CALL APPEND_DEC2_DE
    JR .bml_ar
.bml_sb:
    LD HL, STR_BAR
    CALL APPEND_STR_DE
.bml_ar:
    LD HL, STR_ARR
    CALL APPEND_STR_DE
    POP BC
    LD A, C
    CP $FE
    JR NZ, .bml_dp
    LD HL, STR_OFF
    CALL APPEND_STR_DE
    JR .bml_ht
.bml_dp:
    CALL APPEND_DEC2_DE
.bml_ht:
    LD A, (AI_HIT_FLG)
    OR A
    JR Z, .bml_en
    LD HL, STR_HIT
    CALL APPEND_STR_DE
.bml_en:
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

APPEND_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APPEND_STR_DE

APPEND_DEC2_DE:
    PUSH DE
    CALL FMT_DEC2
    POP DE
    LD HL, NUM_STR
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    LD A, (HL)
    LD (DE), A
    INC DE
    RET

; ============================================================================
; Bank 2 HUD (PIP / OFF / TURN / DICE / BAR / MODE)
; ============================================================================
HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_PIP
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_OFF_L
    LD B, 88
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_TURN
    LD B, 160
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_DICE
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_BAR_L
    LD B, 88
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_MODE
    LD B, 160
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    ; Clear Row 1 & Row 2 dynamic slots
    LD HL, RAM_HUD_PGT + 256 + 32
    LD DE, RAM_HUD_PGT + 256 + 33
    LD BC, 55
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD DE, RAM_HUD_PGT + 256 + 113
    LD BC, 47
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 192
    LD DE, RAM_HUD_PGT + 256 + 193
    LD BC, 47
    LD (HL), 0
    LDIR

    LD HL, RAM_HUD_PGT + 512 + 32
    LD DE, RAM_HUD_PGT + 512 + 33
    LD BC, 55
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 112
    LD DE, RAM_HUD_PGT + 512 + 113
    LD BC, 47
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 192
    LD DE, RAM_HUD_PGT + 512 + 193
    LD BC, 47
    LD (HL), 0
    LDIR

    ; Row 1: PIP (WWW-RRR), OFF (WW-RR), TURN
    LD HL, (G_PIP_W_LO)
    CALL FMT_DEC3_16
    LD HL, NUM_STR
    LD B, 32
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_HYP
    LD B, 50
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, (G_PIP_R_LO)
    CALL FMT_DEC3_16
    LD HL, NUM_STR
    LD B, 56
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_OFF_W)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_HYP
    LD B, 126
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_OFF_R)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 132
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 4
    JR Z, .ht_go
    OR A
    JR Z, .ht_rl
    LD A, (G_TURN)
    CP 1
    JR NZ, .ht_r
    LD HL, STR_T_WHT
    JR .ht_d
.ht_r:
    LD A, (G_MODE)
    OR A
    JR NZ, .ht_r2
    LD HL, STR_T_CPU
    JR .ht_d
.ht_r2:
    LD HL, STR_T_RED
    JR .ht_d
.ht_rl:
    LD HL, STR_T_ROLL
    JR .ht_d
.ht_go:
    LD HL, STR_T_END
.ht_d:
    LD B, 192
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: DICE (remaining count & values), BAR (W-R), MODE
    LD A, (DICE_LEFT)
    OR A
    JR NZ, .hd_v
    LD HL, STR_ROLL_Q
    LD B, 34
    LD C, 18
    CALL HUD_DRAW_STR
    JR .hb_dr
.hd_v:
    LD A, (DICE_V0)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, '-'
    LD (NUM_STR + 1), A
    LD A, (DICE_V1)
    ADD A, '0'
    LD (NUM_STR + 2), A
    LD A, ' '
    LD (NUM_STR + 3), A
    LD A, '('
    LD (NUM_STR + 4), A
    LD A, (DICE_LEFT)
    ADD A, '0'
    LD (NUM_STR + 5), A
    LD A, ')'
    LD (NUM_STR + 6), A
    XOR A
    LD (NUM_STR + 7), A
    LD HL, NUM_STR
    LD B, 34
    LD C, 18
    CALL HUD_DRAW_STR

.hb_dr:
    LD A, (G_BAR_W)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_HYP
    LD B, 126
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_BAR_R)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 132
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
    LD B, 192
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 2
    CALL HUD_UPLOAD_ROWS
    RET

; Format 16-bit HL (0..999) into 3-char ASCII NUM_STR
FMT_DEC3_16:
    LD B, '0'
    LD DE, 100
.f16_h:
    OR A
    SBC HL, DE
    JR C, .f16_h2
    INC B
    JR .f16_h
.f16_h2:
    ADD HL, DE
    LD C, '0'
    LD DE, 10
.f16_t:
    OR A
    SBC HL, DE
    JR C, .f16_t2
    INC C
    JR .f16_t
.f16_t2:
    ADD HL, DE
    LD A, L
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

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_SWAP), A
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
    ; Row 5: Z=bit7, X=bit5, S=bit0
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
    JR NZ, .nsw
    LD A, 1
    LD (V_KEY_SWAP), A
.nsw:
    ; Row 4: R=bit7, M=bit2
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

BG_PSG_UPDATE:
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
    CP 5
    JP Z, .s5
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
.s1: ; crisp checker clack
    LD A, 4
    LD E, $4A
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3: ; bright hit / settle chime
    LD A, 4
    LD E, $2A
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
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
.s5: ; dice rattle
    LD A, 4
    LD E, $66
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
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

STR_TITLE:     DB "BACKGAMMON 8X8", 0
STR_BADGE:     DB "[TABLETOP #4]", 0
STR_PIP:       DB "PIP", 0
STR_OFF_L:     DB "OFF", 0
STR_TURN:      DB "TURN", 0
STR_DICE:      DB "DICE", 0
STR_BAR_L:     DB "BAR", 0
STR_MODE:      DB "MODE", 0
STR_HYP:       DB "-", 0
STR_ROLL_Q:    DB "[SPACE]", 0
STR_T_WHT:     DB "WHITE", 0
STR_T_RED:     DB "RED", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_ROLL:    DB "ROLL!", 0
STR_T_END:     DB "FINISH", 0
STR_M_CPU:     DB "1P-CPU", 0
STR_M_2P:      DB "2P-VS", 0
STR_DBL:       DB " DOUBLES X4", 0
STR_BAR:       DB "BAR", 0
STR_OFF:       DB "OFF", 0
STR_ARR:       DB "->", 0
STR_HIT:       DB " *HIT*", 0
STR_KEY_GUIDE: DB "[ARROWS]SEL [SP]ROLL/MV [S]SWAP [M]2P [R]RST", 0

MSG_B1:        DB "> BACKGAMMON 8X8 (FULL RULES + STRATEGIC AI) READY!", 0
MSG_B2:        DB "> WHITE (YOU) MOVES 24->1 (BOTTOM RIGHT HOME).", 0
MSG_B3:        DB "> PRESS [SPACE] TO ROLL DICE! [S] SWAPS DIE!", 0
MSG_RL_W:      DB "> WHITE ROLLED ", 0
MSG_RL_R:      DB "> RED ROLLED ", 0
MSG_MV_W:      DB "> WHITE: ", 0
MSG_MV_R:      DB "> RED: ", 0
MSG_BLK:       DB "> NO LEGAL MOVES! TURN PASSED!", 0
MSG_WIN_W:     DB "> WHITE BEARS OFF ALL 15! YOU WIN! [SP]NEW", 0
MSG_WIN_R:     DB "> RED BEARS OFF ALL 15! CPU WINS! [SP]NEW", 0
MSG_RST:       DB "> BOARD RESET! PRESS [SPACE] TO ROLL!", 0
MSG_M1P:       DB "> MODE: 1P (WHITE) VS CPU (RED)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/bg_assets/bg_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/bg_assets/bg_pgt.bin"
    ORG $6800
DATA_PCT:
    INCBIN "build/bg_assets/bg_pct.bin"
"""

def build_backgammon():
    src = make_backgammon_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_backgammon.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_backgammon.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_backgammon.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_backgammon()
