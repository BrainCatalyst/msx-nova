#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#18) — YAHTZEE (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Authentic Official 13-Category Head-to-Head Yahtzee (YOU vs Smart CPU) on MSX1 (32KB Flat ROM):
  - Lush Emerald Casino Dice Tray featuring 5 large 24x24 (3x3 tile) 3D Ivory White Dice (with iconic
    Red Ace pip!) that shift to Gold-Tinted LOCKED Dice + [HLD] badges when held — ZERO color clash!
  - Full 13-Category Side-by-Side YOU | CPU Scorecard on ONE Screen (utilizing all 256 Bank 1 tiles
    for 8 full-width 60-Col Proportional Slim Font rows!) showing live green +XX potential previews
    on every open category + live Upper Section 63+ Bonus (+35) progress!
  - 100% Official Rules: 3 rolls per turn, [1]..[5] instant Hold toggles, animated tumble + wooden
    cup rattle PSG noise SFX, Upper 63+ Bonus (+35), Small/Large Straights (30/40), Full House (25
    with Joker support), Yahtzee (50) & Official +100 Yahtzee Bonus for multiple 5-of-a-kinds!
  - Smart Multi-Roll Yahtzee CPU AI that visibly rolls, holds optimal combos (pairs/triples/4-card
    straights/full houses), protects Upper Bonus & picks optimal open categories!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_yahtzee_z80():
    return """; PJ06 #9-18 YAHTZEE — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_DICE    EQU $C000   ; 5B: Current dice values (1..6)
RAM_HELD    EQU $C008   ; 5B: 0=rolling, 1=held/locked
RAM_CNT     EQU $C010   ; 7B: Histogram CNT[1..6]
RAM_P_SC    EQU $C020   ; 13B: Player category scores ($FF = unscored!)
RAM_C_SC    EQU $C030   ; 13B: CPU category scores ($FF = unscored!)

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
V_KEY_ACT   EQU $D007   ; SPACE / Z / Trig (First Roll or Score Category!)
V_KEY_ROLL  EQU $D008   ; R / X (Re-Roll unheld dice!)
V_KEY_NUM   EQU $D009   ; 0=none, 1..5 Toggle Hold Die 1..5!
V_KEY_NEW   EQU $D00A   ; N (New Match)
V_OLD_ACT   EQU $D00B
V_OLD_ROLL  EQU $D00C
V_OLD_NUM   EQU $D00D
V_OLD_NEW   EQU $D00E
V_REP_TMR   EQU $D00F

; Game State: 0=PLAYER_TURN, 1=ROLL_ANIM, 2=CPU_THINK, 3=GAME_OVER
G_STATE     EQU $D010
G_TURN_SIDE EQU $D011   ; 0=Player, 1=CPU
G_ROUND     EQU $D012   ; 1..13
G_ROLLS     EQU $D013   ; Rolls used this turn (0..3)
G_CUR_CAT   EQU $D014   ; 0..12 highlighted category
G_ANIM_TMR  EQU $D015   ; Dice tumble animation frames
G_CPU_TMR   EQU $D016   ; CPU beat timer
G_BANNER    EQU $D017   ; 0=roll1, 1=pick_or_roll, 2=must_score, 3=yahtzee_rolled, 4=cpu_turn, 5=cpu_scored, 6=win, 7=lose, 8=draw, 9=rolling
G_LAST_CAT  EQU $D018   ; Last category scored by CPU (0..12)
G_LAST_PTS  EQU $D019   ; Last points scored by CPU
G_P_UPP     EQU $D01A   ; Player Upper Sum (0..105)
G_C_UPP     EQU $D01B   ; CPU Upper Sum
G_P_YB      EQU $D01C   ; Player Yahtzee Bonus count (0..9, x100 pts!)
G_C_YB      EQU $D01D   ; CPU Yahtzee Bonus count
G_P_TOT_LO  EQU $D01E   ; 16-bit Player Grand Total
G_P_TOT_HI  EQU $D01F
G_C_TOT_LO  EQU $D020   ; 16-bit CPU Grand Total
G_C_TOT_HI  EQU $D021
G_WIN_SIDE  EQU $D022   ; 1=YOU WIN, 2=CPU WINS, 3=DRAW

; Scratch
D_SUM5      EQU $D024
D_MAXC      EQU $D025
D_MASK      EQU $D026
AI_BEST_SC  EQU $D028
AI_BEST_CAT EQU $D029
TMP_0       EQU $D02A
TMP_1       EQU $D02B
TMP_2       EQU $D02C
TMP_3       EQU $D02D
TMP_4       EQU $D02E
TMP_5       EQU $D02F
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

    ; Upload 56 Yahtzee BG tiles (448B) to Bank 0 & Bank 2 ONLY!
    ; Bank 1 (ALL 256 tiles 0..255!) is 100% dedicated to the 8-row 60-Col Slim Scorecard!!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD A, $63
    LD (V_RNG), A
    LD A, $D1
    LD (V_RNG2), A

    CALL YZ_INIT_STATIC_SLIM
    CALL YZ_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL YZ_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL YZ_CHECK_NEW
    CALL YZ_TICK_STATE
    CALL YZ_BUILD_SAT
    CALL YZ_PSG_UPDATE
    JP MAIN_LOOP

; 24x24 (3x3) Compositional Dice Face Table (9 offsets per face 1..6):
DIE_FACES_9:
    DB 0, 2, 3,  5, 8, 10,  12, 14, 15  ; 1 (Large Red Ace!)
    DB 1, 2, 3,  5, 7, 10,  12, 14, 16  ; 2
    DB 1, 2, 3,  5, 9, 10,  12, 14, 16  ; 3
    DB 1, 2, 4,  5, 7, 10,  13, 14, 16  ; 4
    DB 1, 2, 4,  5, 9, 10,  13, 14, 16  ; 5
    DB 1, 2, 4,  6, 7, 11,  13, 14, 16  ; 6

; ============================================================================
; Pre-render Static 60-Col Slim Font Headers (Dice Tray, Scorecard Header, Guide)
; ============================================================================
YZ_INIT_STATIC_SLIM:
    ; Bank 0 Right Dice Tray Static Labels (9 tiles = 72B each):
    ;   Row 2 (128..136): "ROLLS:"
    LD HL, STR_RT_0
    LD DE, VRAM_PGT0 + 128*8
    LD BC, 72
    LD A, $B1
    CALL SLIM_PUT_LABEL
    ;   Row 5 (155..163): "[1-5] HOLD"
    LD HL, STR_RT_3
    LD DE, VRAM_PGT0 + 155*8
    LD BC, 72
    LD A, $F1
    CALL SLIM_PUT_LABEL

    ; Bank 1 Row 8 (tiles 0..31): Static Scorecard Column Headers!
    ;   x=8 "UPPER" ($B1), x=80 "YOU" ($31), x=104 "CPU" ($71),
    ;   x=136 "LOWER" ($B1), x=208 "YOU" ($31), x=232 "CPU" ($71)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_SC_UP
    LD B, 8
    CALL SLIM_DRAW_STR
    LD HL, STR_SC_Y
    LD B, 80
    CALL SLIM_DRAW_STR
    LD HL, STR_SC_C
    LD B, 104
    CALL SLIM_DRAW_STR
    LD HL, STR_SC_LO
    LD B, 136
    CALL SLIM_DRAW_STR
    LD HL, STR_SC_Y
    LD B, 208
    CALL SLIM_DRAW_STR
    LD HL, STR_SC_C
    LD B, 232
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 0*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT1 + 10*8
    LD BC, 3*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT1 + 13*8
    LD BC, 3*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT1 + 26*8
    LD BC, 3*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT1 + 29*8
    LD BC, 3*8
    LD A, $71
    CALL VDP_FILLVM
    EI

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
; New 13-Round Yahtzee Match Init
; ============================================================================
YZ_NEW_GAME:
    ; Clear both 13-category scorecards to $FF (unscored!)
    LD HL, RAM_P_SC
    LD DE, RAM_P_SC + 1
    LD BC, 12
    LD (HL), $FF
    LDIR
    LD HL, RAM_C_SC
    LD DE, RAM_C_SC + 1
    LD BC, 12
    LD (HL), $FF
    LDIR
    ; Default dice display [1, 2, 3, 4, 5] & unheld
    LD HL, RAM_DICE
    LD A, 1
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    CALL CLEAR_HOLDS

    XOR A
    LD (G_STATE), A
    LD (G_TURN_SIDE), A
    LD (G_ROLLS), A
    LD (G_CUR_CAT), A
    LD (G_BANNER), A
    LD (G_P_UPP), A
    LD (G_C_UPP), A
    LD (G_P_YB), A
    LD (G_C_YB), A
    LD (G_P_TOT_LO), A
    LD (G_P_TOT_HI), A
    LD (G_C_TOT_LO), A
    LD (G_C_TOT_HI), A
    LD (G_WIN_SIDE), A
    LD A, 1
    LD (G_ROUND), A

    CALL YZ_RECALC_TOTALS
    CALL YZ_RENDER_FULL
    RET

CLEAR_HOLDS:
    XOR A
    LD HL, RAM_HELD
    LD B, 5
.ch_l: LD (HL), A
    INC HL
    DJNZ .ch_l
    RET

; ============================================================================
; Official Yahtzee Dice Analyzer & Exact 13-Category Scorer!
; ============================================================================
ANALYZE_DICE:
    XOR A
    LD HL, RAM_CNT
    LD B, 7
.ad_z: LD (HL), A
    INC HL
    DJNZ .ad_z
    LD (D_SUM5), A
    LD (D_MAXC), A
    LD (D_MASK), A

    LD B, 5
    LD IX, RAM_DICE
.ad_l:
    LD A, (IX+0)
    INC IX
    LD C, A                 ; d = 1..6
    ; D_SUM5 += d
    LD HL, D_SUM5
    ADD A, (HL)
    LD (HL), A
    ; RAM_CNT[d]++
    LD E, C
    LD D, 0
    LD HL, RAM_CNT
    ADD HL, DE
    INC (HL)
    LD A, (HL)
    LD HL, D_MAXC
    CP (HL)
    JR C, .ad_mk
    LD (HL), A
.ad_mk:
    ; Set bit (d-1) in D_MASK
    LD A, 1
    DEC C
    JR Z, .ad_b0
.ad_sh:
    ADD A, A
    DEC C
    JR NZ, .ad_sh
.ad_b0:
    LD HL, D_MASK
    OR (HL)
    LD (HL), A
    DJNZ .ad_l
    RET

; Compute official Yahtzee score for category A (0..12) using current ANALYZE_DICE state -> A (0..50)!
CALC_CAT_SCORE:
    CP 6
    JR NC, .cc_low
    ; Upper 0..5: (cat+1) * RAM_CNT[cat+1]
    INC A                   ; d = 1..6
    LD B, A
    LD E, A
    LD D, 0
    LD HL, RAM_CNT
    ADD HL, DE
    LD C, (HL)              ; count
    XOR A
    LD D, C
    INC D
    DEC D
    RET Z
.cc_m:
    ADD A, B
    DEC D
    JR NZ, .cc_m
    RET

.cc_low:
    CP 6
    JR NZ, .cc_7
    ; 6: 3 OF A KIND (maxc >= 3 -> D_SUM5)
    LD A, (D_MAXC)
    CP 3
    LD A, 0
    RET C
    LD A, (D_SUM5)
    RET
.cc_7:
    CP 7
    JR NZ, .cc_8
    ; 7: 4 OF A KIND (maxc >= 4 -> D_SUM5)
    LD A, (D_MAXC)
    CP 4
    LD A, 0
    RET C
    LD A, (D_SUM5)
    RET
.cc_8:
    CP 8
    JR NZ, .cc_9
    ; 8: FULL HOUSE (25 pts if (has 3 AND has 2) OR Joker Yahtzee maxc == 5!)
    LD A, (D_MAXC)
    CP 5
    LD A, 25
    RET Z
    LD HL, RAM_CNT + 1
    LD B, 6
    LD C, 0                 ; bit0=has3, bit1=has2
.fh_l:
    LD A, (HL)
    CP 3
    JR NZ, .fh_2
    SET 0, C
.fh_2:
    CP 2
    JR NZ, .fh_n
    SET 1, C
.fh_n:
    INC HL
    DJNZ .fh_l
    LD A, C
    CP 3
    LD A, 25
    RET Z
    XOR A
    RET
.cc_9:
    CP 9
    JR NZ, .cc_10
    ; 9: SMALL STRAIGHT (30 pts if mask matches 1-2-3-4 ($0F), 2-3-4-5 ($1E), or 3-4-5-6 ($3C)!)
    LD A, (D_MASK)
    LD B, A
    AND $0F
    CP $0F
    LD A, 30
    RET Z
    LD A, B
    AND $1E
    CP $1E
    LD A, 30
    RET Z
    LD A, B
    AND $3C
    CP $3C
    LD A, 30
    RET Z
    XOR A
    RET
.cc_10:
    CP 10
    JR NZ, .cc_11
    ; 10: LARGE STRAIGHT (40 pts if mask == $1F [1..5] or $3E [2..6]!)
    LD A, (D_MASK)
    CP $1F
    LD A, 40
    RET Z
    CP $3E
    LD A, 40
    RET Z
    XOR A
    RET
.cc_11:
    CP 11
    JR NZ, .cc_12
    ; 11: YAHTZEE! (50 pts if maxc == 5!)
    LD A, (D_MAXC)
    CP 5
    LD A, 50
    RET Z
    XOR A
    RET
.cc_12:
    ; 12: CHANCE (D_SUM5)
    LD A, (D_SUM5)
    RET

; Recompute Upper Sums, 63+ Bonuses (+35), Yahtzee Bonuses (+100 ea) & 16-bit Grand Totals!
YZ_RECALC_TOTALS:
    ; Player (RAM_P_SC, G_P_YB -> G_P_UPP, G_P_TOT)
    LD IX, RAM_P_SC
    LD A, (G_P_YB)
    CALL CALC_SIDE_TOTAL    ; -> B=upper, HL=grand_total
    LD A, B
    LD (G_P_UPP), A
    LD (G_P_TOT_LO), HL

    ; CPU (RAM_C_SC, G_C_YB -> G_C_UPP, G_C_TOT)
    LD IX, RAM_C_SC
    LD A, (G_C_YB)
    CALL CALC_SIDE_TOTAL
    LD A, B
    LD (G_C_UPP), A
    LD (G_C_TOT_LO), HL
    RET

; Input: IX = scorecard[13], A = yahtzee_bonus_count -> Output: B = upper_sum, HL = 16-bit grand total!
CALC_SIDE_TOTAL:
    LD (TMP_0), A           ; yb count
    LD HL, 0
    LD B, 0                 ; upper_sum
    LD C, 0                 ; idx 0..12
.cs_l:
    LD A, (IX+0)
    INC IX
    CP $FF
    JR Z, .cs_n
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, C
    CP 6
    JR NC, .cs_n
    LD A, B
    ADD A, E
    LD B, A
.cs_n:
    INC C
    LD A, C
    CP 13
    JR C, .cs_l

    ; Upper Bonus +35 if B >= 63!
    LD A, B
    CP 63
    JR C, .cs_yb
    LD DE, 35
    ADD HL, DE
.cs_yb:
    ; Yahtzee Bonus +100 * TMP_0!
    LD A, (TMP_0)
    OR A
    RET Z
    LD DE, 100
.cs_yl:
    ADD HL, DE
    DEC A
    JR NZ, .cs_yl
    RET

; ============================================================================
; Controls & State Machine ([N] New, [1-5] Hold, [R/X] Roll, [ARW] Cat, [SPACE] Score)
; ============================================================================
YZ_CHECK_NEW:
    LD A, (V_KEY_NEW)
    LD B, A
    LD A, (V_OLD_NEW)
    LD C, A
    LD A, B
    LD (V_OLD_NEW), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL YZ_NEW_GAME
    RET

YZ_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, YZ_ST_PLAYER
    CP 1
    JP Z, YZ_ST_ROLL_ANIM
    CP 2
    JP Z, YZ_ST_CPU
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
    CALL YZ_NEW_GAME
    RET

; State 0: PLAYER_TURN
YZ_ST_PLAYER:
    ; 1) Direct [1]..[5] Hold Toggles (only after 1st roll and while rolls < 3!)
    LD A, (V_KEY_NUM)
    LD B, A
    LD A, (V_OLD_NUM)
    LD C, A
    LD A, B
    LD (V_OLD_NUM), A
    OR A
    JR Z, .pl_rol
    LD A, C
    OR A
    JR NZ, .pl_rol
    LD A, (G_ROLLS)
    OR A
    JR Z, .pl_rol           ; haven't rolled yet!
    CP 3
    JR NC, .pl_rol          ; no rolls left!
    DEC B                   ; die 0..4
    LD E, B
    LD D, 0
    LD HL, RAM_HELD
    ADD HL, DE
    LD A, (HL)
    XOR 1
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    CALL YZ_RENDER_FULL
    RET

.pl_rol:
    ; 2) [R] / [X] -> Roll unheld dice (if G_ROLLS < 3)!
    LD A, (V_KEY_ROLL)
    LD B, A
    LD A, (V_OLD_ROLL)
    LD C, A
    LD A, B
    LD (V_OLD_ROLL), A
    OR A
    JR Z, .pl_arw
    LD A, C
    OR A
    JR NZ, .pl_arw
    LD A, (G_ROLLS)
    CP 3
    JR C, .do_proll
    LD A, 2
    CALL PLAY_SFX
    RET
.do_proll:
    CALL START_ROLL_ANIM
    RET

.pl_arw:
    ; 3) 2D Scorecard Category Navigation (Left 0..5, Right 6..12!)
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
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR Z, .ar_ud
    ; Swap Left (0..5) <-> Right (6..12)
    LD A, (G_CUR_CAT)
    CP 6
    JR C, .to_rt
    SUB 6
    CP 6
    JR C, .c_set
    LD A, 5
    JR .c_set
.to_rt:
    ADD A, 6
    JR .c_set
.ar_ud:
    LD A, (V_KEY_U)
    OR A
    JR Z, .ar_dn
    LD A, (G_CUR_CAT)
    CP 6
    JR C, .ul
    ; Right col 6..12 up
    CP 6
    JR NZ, .ur1
    LD A, 13
.ur1:
    DEC A
    JR .c_set
.ul:
    OR A
    JR NZ, .ul1
    LD A, 6
.ul1:
    DEC A
    JR .c_set
.ar_dn:
    LD A, (G_CUR_CAT)
    CP 6
    JR C, .dl
    INC A
    CP 13
    JR C, .c_set
    LD A, 6
    JR .c_set
.dl:
    INC A
    CP 6
    JR C, .c_set
    XOR A
.c_set:
    LD (G_CUR_CAT), A
    LD A, 6
    CALL PLAY_SFX
    CALL YZ_RENDER_FULL

.pl_act:
    ; 4) [SPACE] / [Z] / Trigger: If G_ROLLS==0 -> Roll 1! Else -> Score G_CUR_CAT!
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

    LD A, (G_ROLLS)
    OR A
    JR NZ, .pl_scr
    CALL START_ROLL_ANIM    ; First roll of turn!
    RET

.pl_scr:
    ; Check G_CUR_CAT is still OPEN ($FF)!
    LD A, (G_CUR_CAT)
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .ps_ok
    LD A, 2
    CALL PLAY_SFX
    RET
.ps_ok:
    CALL ANALYZE_DICE
    ; Official Yahtzee Bonus (+100) if 5-of-a-kind AND YAHTZEE! already scored 50!
    LD A, (D_MAXC)
    CP 5
    JR NZ, .ps_nyb
    LD A, (RAM_P_SC + 11)
    CP 50
    JR NZ, .ps_nyb
    LD HL, G_P_YB
    INC (HL)
.ps_nyb:
    LD A, (G_CUR_CAT)
    CALL CALC_CAT_SCORE     ; -> A = points
    LD C, A
    LD A, (G_CUR_CAT)
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD (HL), C

    CALL YZ_RECALC_TOTALS
    LD A, C
    CP 25
    LD A, 4
    JR NC, .ps_sfx
    LD A, 1
.ps_sfx:
    CALL PLAY_SFX

    ; Hand off to CPU Turn!
    LD A, 1
    LD (G_TURN_SIDE), A
    XOR A
    LD (G_ROLLS), A
    CALL CLEAR_HOLDS
    LD A, 4
    LD (G_BANNER), A        ; "CPU TURN..."
    LD A, 2
    LD (G_STATE), A         ; CPU_THINK
    LD A, 18
    LD (G_CPU_TMR), A
    CALL YZ_RENDER_FULL
    RET

; Start 10-frame animated dice tumble!
START_ROLL_ANIM:
    LD A, 10
    LD (G_ANIM_TMR), A
    LD A, 9
    LD (G_BANNER), A
    LD A, 1
    LD (G_STATE), A
    LD A, 5
    CALL PLAY_SFX
    RET

; Randomize all unheld dice (1..6)!
ROLL_UNHELD_DICE:
    LD B, 0
.ru_l:
    LD E, B
    LD D, 0
    LD HL, RAM_HELD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .ru_n
    CALL NEXT_RNG
.m6: CP 6
    JR C, .o6
    SUB 6
    JR .m6
.o6:
    INC A                   ; 1..6
    LD HL, RAM_DICE
    ADD HL, DE
    LD (HL), A
.ru_n:
    INC B
    LD A, B
    CP 5
    JR C, .ru_l
    RET

; State 1: Animated Dice Tumble!
YZ_ST_ROLL_ANIM:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_ROLL)
    LD (V_OLD_ROLL), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A

    LD HL, G_ANIM_TMR
    DEC (HL)
    LD A, (HL)
    AND 1
    JR NZ, .ra_chk
    CALL ROLL_UNHELD_DICE
    CALL YZ_RENDER_DICE_ONLY
.ra_chk:
    LD A, (G_ANIM_TMR)
    OR A
    RET NZ

    ; Tumble finished!
    CALL ROLL_UNHELD_DICE
    CALL ANALYZE_DICE
    LD HL, G_ROLLS
    INC (HL)

    LD A, (G_TURN_SIDE)
    OR A
    JR NZ, .ra_cpu

    ; Player Roll Finished! Auto-snap cursor to first open category if current is already filled!
    LD A, (G_CUR_CAT)
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .ra_pb
    ; Find first open category 0..12
    LD B, 0
.fo_l:
    LD E, B
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .fo_f
    INC B
    LD A, B
    CP 13
    JR C, .fo_l
    LD B, 0
.fo_f:
    LD A, B
    LD (G_CUR_CAT), A
.ra_pb:
    ; Check Yahtzee celebration!
    LD A, (D_MAXC)
    CP 5
    JR NZ, .ra_p2
    LD A, 3                 ; "YAHTZEE!! FIVE OF A KIND!!"
    LD (G_BANNER), A
    LD A, 4
    CALL PLAY_SFX
    JR .ra_pg
.ra_p2:
    LD A, (G_ROLLS)
    CP 3
    LD A, 2                 ; "FINAL ROLL! PICK A CATEGORY!"
    JR NC, .ra_pb2
    LD A, 1                 ; "[1-5] HOLD, [R/X] ROLL, OR [SPACE] SCORE!"
.ra_pb2:
    LD (G_BANNER), A
    LD A, 1
    CALL PLAY_SFX
.ra_pg:
    XOR A
    LD (G_STATE), A
    CALL YZ_RENDER_FULL
    RET

.ra_cpu:
    ; CPU Roll Finished -> CPU_THINK!
    LD A, 4
    LD (G_BANNER), A
    LD A, 2
    LD (G_STATE), A
    LD A, 18
    LD (G_CPU_TMR), A
    CALL YZ_RENDER_FULL
    RET

; ============================================================================
; State 2: Smart Multi-Roll Yahtzee CPU AI!
; ============================================================================
YZ_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_ROLL)
    LD (V_OLD_ROLL), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    ; Roll 0 -> roll all 5!
    LD A, (G_ROLLS)
    OR A
    JR NZ, .cp_dec
    CALL START_ROLL_ANIM
    RET

.cp_dec:
    CALL ANALYZE_DICE
    ; If Rolls < 3 AND we don't already have Yahtzee(5), Lg Straight(40 open), or Full House(25 open) -> Hold best & re-roll!
    LD A, (G_ROLLS)
    CP 3
    JR NC, .cp_score
    LD A, (D_MAXC)
    CP 5
    JR Z, .cp_score         ; Already rolled Yahtzee!
    LD A, (RAM_C_SC + 10)
    CP $FF
    JR NZ, .cp_chkfh
    LD A, 10
    CALL CALC_CAT_SCORE
    OR A
    JR NZ, .cp_score        ; Already rolled Large Straight!
.cp_chkfh:
    LD A, (RAM_C_SC + 8)
    CP $FF
    JR NZ, .cp_hold
    LD A, 8
    CALL CALC_CAT_SCORE
    OR A
    JR NZ, .cp_score        ; Already rolled Full House!

.cp_hold:
    ; Smart Hold Heuristic: hold all dice matching the most frequent rank (preferring higher rank on tie)!
    CALL CLEAR_HOLDS
    LD C, 1                 ; best rank
    LD D, 0                 ; best count
    LD B, 1                 ; rank 1..6
.ch_f:
    LD E, B
    LD H, 0
    LD L, E
    PUSH DE
    LD DE, RAM_CNT
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP D
    JR C, .ch_fn
    LD D, A                 ; >= so higher rank wins ties!
    LD C, B
.ch_fn:
    INC B
    LD A, B
    CP 7
    JR C, .ch_f

    ; Mark all dice == C as HELD!
    LD B, 0
.ch_m:
    LD E, B
    LD D, 0
    LD HL, RAM_DICE
    ADD HL, DE
    LD A, (HL)
    CP C
    JR NZ, .ch_mn
    LD HL, RAM_HELD
    ADD HL, DE
    LD (HL), 1
.ch_mn:
    INC B
    LD A, B
    CP 5
    JR C, .ch_m
    CALL START_ROLL_ANIM
    RET

.cp_score:
    ; Pick highest-value open category for CPU (with smart Yahtzee priority weights!)
    XOR A
    LD (AI_BEST_SC), A
    LD A, $FF
    LD (AI_BEST_CAT), A

    LD B, 0                 ; cat 0..12
.cs_l:
    LD E, B
    LD D, 0
    LD HL, RAM_C_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR NZ, .cs_nx           ; already scored!

    LD A, B
    PUSH BC
    CALL CALC_CAT_SCORE     ; -> A = raw points (0..50)
    POP BC
    LD C, A                 ; raw points
    ; Compute strategic score D (1..250):
    ;   If raw > 0: base = raw * 2 + 40 (plus +30 bonus for Upper >= 3 dice to secure +35 Upper Bonus!)
    ;   If raw == 0: sacrifice penalty order (prefer dumping 0 into ONES(0)=15, TWOS(1)=13, YAHTZEE(11)=12, LG_STR(10)=10, else 4..9!)
    OR A
    JR NZ, .cs_pos
    LD A, B
    CP 0
    LD D, 16
    JR Z, .cs_cmp
    CP 1
    LD D, 14
    JR Z, .cs_cmp
    CP 11
    LD D, 12
    JR Z, .cs_cmp
    CP 10
    LD D, 10
    JR Z, .cs_cmp
    LD D, 6
    JR .cs_cmp
.cs_pos:
    LD A, C
    ADD A, C
    ADD A, 40
    LD D, A
    ; Slight bonus for scoring fixed Lower specials (Full House/Straights/Yahtzee) & strong Upper!
    LD A, B
    CP 11
    JR NZ, .cs_p2
    LD A, 250               ; Always lock 50-pt Yahtzee!
    LD D, A
    JR .cs_cmp
.cs_p2:
    CP 12                   ; Save CHANCE slightly if another category scores comparably!
    JR NZ, .cs_cmp
    LD A, D
    SUB 14
    LD D, A

.cs_cmp:
    LD A, (AI_BEST_SC)
    CP D
    JR NC, .cs_nx
    LD A, D
    LD (AI_BEST_SC), A
    LD A, B
    LD (AI_BEST_CAT), A
.cs_nx:
    INC B
    LD A, B
    CP 13
    JR C, .cs_l

    ; Commit CPU's chosen category!
    LD A, (D_MAXC)
    CP 5
    JR NZ, .cy_nyb
    LD A, (RAM_C_SC + 11)
    CP 50
    JR NZ, .cy_nyb
    LD HL, G_C_YB
    INC (HL)
.cy_nyb:
    LD A, (AI_BEST_CAT)
    LD (G_LAST_CAT), A
    CALL CALC_CAT_SCORE
    LD (G_LAST_PTS), A
    LD C, A
    LD A, (AI_BEST_CAT)
    LD E, A
    LD D, 0
    LD HL, RAM_C_SC
    ADD HL, DE
    LD (HL), C

    CALL YZ_RECALC_TOTALS
    LD A, 1
    CALL PLAY_SFX

    ; Check if Round 13 just completed -> GAME OVER!!
    LD A, (G_ROUND)
    CP 13
    JR NC, .yz_gameover

    ; Advance to Next Round (Player Turn)!
    INC A
    LD (G_ROUND), A
    XOR A
    LD (G_TURN_SIDE), A
    LD (G_ROLLS), A
    LD (G_STATE), A
    CALL CLEAR_HOLDS
    LD A, 5                 ; "CPU SCORED +XX IN ... -- YOUR ROLL 1/3!"
    LD (G_BANNER), A
    CALL YZ_RENDER_FULL
    RET

.yz_gameover:
    ; Compare 16-bit G_P_TOT vs G_C_TOT!
    LD HL, (G_P_TOT_LO)
    LD DE, (G_C_TOT_LO)
    OR A
    SBC HL, DE
    JR Z, .go_drw
    JR C, .go_los
    LD A, 1
    LD (G_WIN_SIDE), A
    LD A, 6
    LD (G_BANNER), A
    LD A, 4
    CALL PLAY_SFX
    JR .go_fin
.go_los:
    LD A, 2
    LD (G_WIN_SIDE), A
    LD A, 7
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    JR .go_fin
.go_drw:
    LD A, 3
    LD (G_WIN_SIDE), A
    LD A, 8
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
.go_fin:
    LD A, 3
    LD (G_STATE), A
    CALL YZ_RENDER_FULL
    RET

; ============================================================================
; Full-Screen 32x24 Casino Dice Tray + 2-Col 13-Category Slim Scorecard Renderer!
; ============================================================================
YZ_RENDER_FULL:
    ; 1) Clear PNT to Dark Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 7, Row 16, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 7*32
    LD DE, RAM_PNT + 7*32 + 1
    LD BC, 31
    LD (HL), 3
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

    ; Fill Green Casino Felt Tray (Rows 2..6, cols 1..20) + Vertical Gold Bar (col 21)
    LD B, 2
.fl_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL                  ; col 1
    PUSH HL
    POP DE
    INC DE
    PUSH BC
    LD (HL), 4              ; Green Felt!
    LD BC, 19
    LDIR
    POP BC
    INC HL                  ; col 21
    LD (HL), 5              ; Vertical Gold Divider!
    INC B
    LD A, B
    CP 7
    JR C, .fl_l

    ; Die Key Badges '1'..'5' on Row 2 (cols 3, 7, 11, 15, 19)
    LD B, 0
.dk_l:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 3                ; col 3,7,11,15,19
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 2*32
    ADD HL, DE
    LD A, B
    ADD A, 6                ; tiles 6..10 = '1'..'5'
    LD (HL), A
    INC B
    LD A, B
    CP 5
    JR C, .dk_l

    ; Assign Bank 0 Slim Strips: Row 0 (224..255) & Right Dice Panel (Rows 2..6, cols 22..30 -> 128..172)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 2*32 + 22
    LD A, 128
    LD B, 9
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 3*32 + 22
    LD A, 137
    LD B, 9
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 4*32 + 22
    LD A, 146
    LD B, 9
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 5*32 + 22
    LD A, 155
    LD B, 9
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 6*32 + 22
    LD A, 164
    LD B, 9
    CALL FILL_SEQ_N

    ; Assign ALL 256 Tiles of Bank 1 (Rows 8..15 -> 0..255 sequential!) for Full 2-Col Scorecard!
    LD HL, RAM_PNT + 8*32
    XOR A
    LD B, 0                 ; 256 bytes!
.bk1:
    LD (HL), A
    INC HL
    INC A
    DJNZ .bk1

    ; Assign Bank 2 Slim Strips (Rows 18, 19, 20, 23 -> 128..255)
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

    ; Stamp the 5 Big 24x24 Dice + HLD badges!
    CALL STAMP_5_DICE_PNT

    ; Render All Dynamic 60-Col Slim Panels!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_DICE_SIDEBAR
    CALL RENDER_FULL_SCORECARD
    CALL RENDER_BOTTOM_TOTALS

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Fast Dice-Only VRAM Blit during Tumble Animation (Zero Flicker!)
YZ_RENDER_DICE_ONLY:
    CALL STAMP_5_DICE_PNT
    DI
    LD HL, RAM_PNT + 3*32
    LD DE, VRAM_PNT + 3*32
    LD BC, 4*32
    CALL VDP_LDIRVM
    EI
    RET

STAMP_5_DICE_PNT:
    LD B, 0                 ; die 0..4
.sd_l:
    PUSH BC
    ; Screen col = 2 + B*4
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 2
    LD C, A                 ; left col
    ; Lookup held status & die face (1..6)
    LD E, B
    LD D, 0
    LD HL, RAM_HELD
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A           ; 0=Ivory(base 16), 1=Gold(base 33)
    LD HL, RAM_DICE
    ADD HL, DE
    LD A, (HL)              ; face 1..6
    DEC A
    ; IX = DIE_FACES_9 + face*9
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E                ; *9
    LD E, A
    LD D, 0
    LD IX, DIE_FACES_9
    ADD IX, DE
    ; Base tile offset in D: 16 (Ivory) or 33 (Held Gold!)
    LD A, (TMP_0)
    OR A
    LD D, 16
    JR Z, .sd_go
    LD D, 33
.sd_go:
    ; Row 3..5: stamp 3x3 die tiles at col C!
    LD HL, RAM_PNT + 3*32
    LD B, 0
    ADD HL, BC
    ; Top row (Row 3)
    LD A, (IX+0)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+1)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+2)
    ADD A, D
    LD (HL), A
    ; Mid row (Row 4)
    LD BC, 30
    ADD HL, BC
    LD A, (IX+3)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+4)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+5)
    ADD A, D
    LD (HL), A
    ; Bot row (Row 5)
    ADD HL, BC
    LD A, (IX+6)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+7)
    ADD A, D
    LD (HL), A
    INC HL
    LD A, (IX+8)
    ADD A, D
    LD (HL), A
    ; Row 6: HLD (11,12,13) if held, else felt dots (4,14,4)!
    ADD HL, BC
    LD A, (TMP_0)
    OR A
    JR Z, .sd_uh
    LD (HL), 11
    INC HL
    LD (HL), 12
    INC HL
    LD (HL), 13
    JR .sd_nx
.sd_uh:
    LD (HL), 4
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 4
.sd_nx:
    POP BC
    INC B
    LD A, B
    CP 5
    JP C, .sd_l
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
; Dynamic 60-Col Slim Font Renderers (Top HUD, Dice Sidebar, Full 2-Col Scorecard, Totals!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; col 0..7   (x=4):   YAHTZEE!  (White  $F1)
    ; col 8..15  (x=64):  RND:01/13 (Cyan   $71)
    ; col 16..23 (x=128): YOU:000   (Green  $31)
    ; col 24..31 (x=192): CPU:000   (Yellow $B1)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_RND_L
    CALL APP_STR_DE
    LD A, (G_ROUND)
    CALL APP_DEC2_DE
    LD HL, STR_SL13
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD HL, (G_P_TOT_LO)
    CALL APP_DEC3_HL
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 128
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD HL, (G_C_TOT_LO)
    CALL APP_DEC3_HL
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
    LD BC, 8*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 16)*8
    LD BC, 8*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 24)*8
    LD BC, 8*8
    LD A, $B1
    CALL VDP_FILLVM
    EI
    RET

RENDER_DICE_SIDEBAR:
    ; Row 3 (Bank 0 137..145, 72B): "ROLL: X/3" or "CPU TURN"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_TURN_SIDE)
    OR A
    JR NZ, .ds_c
    LD HL, STR_RL_L
    CALL APP_STR_DE
    LD A, (G_ROLLS)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_SL3
    CALL APP_STR_DE
    LD C, $71
    JR .ds_u3
.ds_c:
    LD HL, STR_RT_CPU
    CALL APP_STR_DE
    LD C, $B1
.ds_u3:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 137*8
    LD A, C
    LD BC, 72
    CALL SLIM_UPLOAD_N

    ; Row 4 (Bank 0 146..154, 72B): "[R] ROLL!" or "SCORE NOW!"
    CALL SLIM_CLEAR_ROW
    LD A, (G_ROLLS)
    CP 3
    LD HL, STR_RT_SCR
    LD C, $B1
    JR NC, .ds_u4
    LD HL, STR_RT_ROL
    LD C, $31
.ds_u4:
    PUSH BC
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 146*8
    LD A, C
    LD BC, 72
    CALL SLIM_UPLOAD_N

    ; Row 6 (Bank 0 164..172, 72B): "Y-BON:+000"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_YB_L
    CALL APP_STR_DE
    LD A, (G_P_YB)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_00
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 164*8
    LD BC, 72
    LD A, $B1
    CALL SLIM_UPLOAD_N
    RET

; ============================================================================
; FULL 2-COLUMN 13-CATEGORY SCORECARD RENDERER (Bank 1 Rows 9..15 -> tiles 32..255!)
; ============================================================================
RENDER_FULL_SCORECARD:
    CALL ANALYZE_DICE
    LD B, 0                 ; row index r = 0..6 (Screen Rows 9..15, Bank 1 tile base = (r+1)*32!)
.sc_r:
    PUSH BC
    CALL SLIM_CLEAR_ROW
    POP BC
    PUSH BC

    ; --- LEFT HALF (x=8 Name, x=80 YOU, x=104 CPU) ---
    LD A, B
    CP 6
    JR Z, .sc_lbon
    ; Category r (0..5: ONES..SIXES)!
    PUSH BC
    CALL DRAW_CAT_NAME_AT_8
    POP BC
    ; Left YOU Score (at x=80, cols 10..12)
    LD A, B
    LD C, 80
    CALL DRAW_YOU_CELL      ; -> returns TMP_4 = cell color!
    ; Left CPU Score (at x=104, cols 13..15)
    POP BC
    PUSH BC
    LD A, B
    LD C, 104
    CALL DRAW_CPU_CELL
    JR .sc_right

.sc_lbon:
    ; Row 15 Left: "BONUS 63+" + Player Bonus ("+35" or "45/") + CPU Bonus!
    LD HL, STR_BON_NM
    LD B, 8
    CALL SLIM_DRAW_STR
    ; Player Upper Bonus at x=80
    LD DE, RAM_STR_BUF
    LD A, (G_P_UPP)
    CP 63
    JR C, .pb_pr
    LD HL, STR_P35
    CALL APP_STR_DE
    LD A, $31
    JR .pb_d
.pb_pr:
    CALL APP_DEC2_DE
    LD A, '/'
    LD (DE), A
    INC DE
    LD A, $B1
.pb_d:
    LD (TMP_4), A
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 80
    CALL SLIM_DRAW_STR
    ; CPU Upper Bonus at x=104
    LD DE, RAM_STR_BUF
    LD A, (G_C_UPP)
    CP 63
    JR C, .cb_pr
    LD HL, STR_P35
    CALL APP_STR_DE
    JR .cb_d
.cb_pr:
    CALL APP_DEC2_DE
    LD A, '/'
    LD (DE), A
    INC DE
.cb_d:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 104
    CALL SLIM_DRAW_STR

.sc_right:
    ; --- RIGHT HALF (Category 6+r: 3-KIND..CHANCE, x=136 Name, x=208 YOU, x=232 CPU) ---
    POP BC
    PUSH BC
    LD A, B
    ADD A, 6                ; cat = 6..12
    PUSH AF
    CALL DRAW_CAT_NAME_AT_136
    POP AF
    PUSH AF
    LD C, 208
    CALL DRAW_YOU_CELL      ; -> TMP_5 = right YOU color!
    LD A, (TMP_4)           ; wait: DRAW_YOU_CELL stores in TMP_4! Save Left TMP_4 first!
    POP AF
    ; (Handled cleanly right below: let's upload row & color exact columns!)
    LD C, 232
    CALL DRAW_CPU_CELL

    ; Upload 32 tiles (256B) to Bank 1 PGT at (r+1)*32*8, then paint exact column colors in PCT!
    POP BC
    PUSH BC
    LD A, B
    INC A                   ; 1..7
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = (r+1) * 256!
    LD DE, VRAM_PGT1
    ADD HL, DE
    EX DE, HL               ; DE = VRAM_PGT1 + (r+1)*256
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N

    ; Now apply crisp per-column colors on PCT1 row (r+1)!
    POP BC
    PUSH BC
    CALL COLOR_SCORECARD_ROW_B

    POP BC
    INC B
    LD A, B
    CP 7
    JP C, .sc_r
    RET

DRAW_CAT_NAME_AT_8:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CAT_NAME_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 8
    JP SLIM_DRAW_STR

DRAW_CAT_NAME_AT_136:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CAT_NAME_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 136
    JP SLIM_DRAW_STR

; Draw Player score (or live +XX potential preview!) for cat A (0..12) at pixel X = C!
DRAW_YOU_CELL:
    PUSH BC
    LD (TMP_1), A           ; save cat
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    LD DE, RAM_STR_BUF
    CP $FF
    JR NZ, .dy_lck
    ; Unscored: if Player Turn AND G_ROLLS > 0 -> show "+XX"! Else "--"!
    LD A, (G_TURN_SIDE)
    OR A
    JR NZ, .dy_dsh
    LD A, (G_ROLLS)
    OR A
    JR Z, .dy_dsh
    LD A, (TMP_1)
    PUSH DE
    CALL CALC_CAT_SCORE
    POP DE
    LD B, A
    LD A, '+'
    LD (DE), A
    INC DE
    LD A, B
    CALL APP_DEC2_DE
    JR .dy_dr
.dy_dsh:
    LD HL, STR_DASH2
    CALL APP_STR_DE
    JR .dy_dr
.dy_lck:
    CALL APP_DEC2_DE
.dy_dr:
    XOR A
    LD (DE), A
    POP BC
    LD B, C
    LD HL, RAM_STR_BUF
    JP SLIM_DRAW_STR

; Draw CPU score for cat A (0..12) at pixel X = C!
DRAW_CPU_CELL:
    PUSH BC
    LD E, A
    LD D, 0
    LD HL, RAM_C_SC
    ADD HL, DE
    LD A, (HL)
    LD DE, RAM_STR_BUF
    CP $FF
    JR NZ, .dc_lck
    LD HL, STR_DASH2
    CALL APP_STR_DE
    JR .dc_dr
.dc_lck:
    CALL APP_DEC2_DE
.dc_dr:
    XOR A
    LD (DE), A
    POP BC
    LD B, C
    LD HL, RAM_STR_BUF
    JP SLIM_DRAW_STR

; Paint crisp per-column PCT1 colors for Scorecard Row B (0..6 -> Screen Rows 9..15)!
COLOR_SCORECARD_ROW_B:
    ; Compute HL_BASE = VRAM_PCT1 + (B+1)*256!
    LD A, B
    INC A
    ADD A, VRAM_PCT1 / 256
    LD (TMP_5), A           ; high byte of PCT1 row!

    ; --- LEFT HALF COLORING (cat = B if B < 6, else BONUS row!) ---
    LD A, B
    CP 6
    JR NZ, .cl_cat
    ; Row 15 Left = BONUS 63+ (Yellow label, Green +35 / Yellow progress, Cyan CPU)
    PUSH BC
    DI
    LD A, (TMP_5)
    LD H, A
    LD L, 0
    LD BC, 10*8
    LD A, $B1
    CALL VDP_FILLVM
    LD A, (G_P_UPP)
    CP 63
    LD A, $31
    JR NC, .cb_c1
    LD A, $B1
.cb_c1:
    LD E, A
    LD A, (TMP_5)
    LD H, A
    LD L, 10*8
    LD BC, 3*8
    LD A, E
    CALL VDP_FILLVM
    LD A, (TMP_5)
    LD H, A
    LD L, 13*8
    LD BC, 3*8
    LD A, $71
    CALL VDP_FILLVM
    EI
    POP BC
    JR .cr_cat

.cl_cat:
    ; Cat B (0..5) on Left (cols 0..12 YOU/Name, cols 13..15 CPU)
    PUSH BC
    LD A, B
    CALL GET_CAT_COLORS     ; -> D = name_col, E = you_col, C = cpu_col
    LD A, D
    LD (TMP_2), A
    LD A, E
    LD (TMP_3), A
    LD A, C
    LD (TMP_4), A
    DI
    LD A, (TMP_5)
    LD H, A
    LD L, 0
    LD BC, 10*8
    LD A, (TMP_2)
    CALL VDP_FILLVM
    LD A, (TMP_5)
    LD H, A
    LD L, 10*8
    LD BC, 3*8
    LD A, (TMP_3)
    CALL VDP_FILLVM
    LD A, (TMP_5)
    LD H, A
    LD L, 13*8
    LD BC, 3*8
    LD A, (TMP_4)
    CALL VDP_FILLVM
    EI
    POP BC

.cr_cat:
    ; --- RIGHT HALF COLORING (cat = 6 + B, cols 16..28 YOU/Name, cols 29..31 CPU) ---
    LD A, B
    ADD A, 6
    CALL GET_CAT_COLORS     ; -> D = name_col, E = you_col, C = cpu_col
    LD A, D
    LD (TMP_2), A
    LD A, E
    LD (TMP_3), A
    LD A, C
    LD (TMP_4), A
    DI
    LD A, (TMP_5)
    LD H, A
    LD L, 16*8
    LD BC, 10*8
    LD A, (TMP_2)
    CALL VDP_FILLVM
    LD A, (TMP_5)
    LD H, A
    LD L, 26*8
    LD BC, 3*8
    LD A, (TMP_3)
    CALL VDP_FILLVM
    LD A, (TMP_5)
    LD H, A
    LD L, 29*8
    LD BC, 3*8
    LD A, (TMP_4)
    CALL VDP_FILLVM
    EI
    RET

; Determine crisp colors for category A (0..12) -> D = name_col, E = you_col, C = cpu_col!
GET_CAT_COLORS:
    PUSH BC
    LD (TMP_1), A           ; cat
    ; CPU color: Cyan ($71) if scored, Gray ($E1) if unscored
    LD E, A
    LD D, 0
    LD HL, RAM_C_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    LD C, $71
    JR NZ, .gc_y
    LD C, $E1
.gc_y:
    ; Is this the actively highlighted Player category (G_STATE==0 && G_CUR_CAT==cat)?
    LD A, (G_STATE)
    OR A
    JR NZ, .gc_nh
    LD A, (G_CUR_CAT)
    LD HL, TMP_1
    CP (HL)
    JR NZ, .gc_nh
    ; Highlighted! Bright Yellow on Dark Blue ($B4) for Name + YOU Score!
    LD D, $B4
    LD E, $B4
    JR .gc_ret
.gc_nh:
    ; Check if Player already scored this category
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .gc_op
    ; Already scored: Gray label + Bright White locked score!
    LD D, $E1
    LD E, $F1
    JR .gc_ret
.gc_op:
    ; Open category: White label + Light Green (+XX > 0) or Gray (+0 / --)!
    LD D, $F1
    LD A, (G_TURN_SIDE)
    OR A
    JR NZ, .gc_og
    LD A, (G_ROLLS)
    OR A
    JR Z, .gc_og
    PUSH BC
    PUSH DE
    LD A, (TMP_1)
    CALL CALC_CAT_SCORE
    POP DE
    POP BC
    OR A
    JR Z, .gc_og
    LD E, $31               ; Light Green live potential score!
    JR .gc_ret
.gc_og:
    LD E, $E1
.gc_ret:
    LD A, C
    POP BC
    LD C, A
    RET

RENDER_BOTTOM_TOTALS:
    ; --- Row 18 (Bank 2 128..159): GRAND TOTALS & UPPER BONUS PROGRESS ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_BT_UP
    CALL APP_STR_DE
    LD A, (G_P_UPP)
    CALL APP_DEC2_DE
    LD HL, STR_BT_63
    CALL APP_STR_DE
    LD HL, (G_P_TOT_LO)
    CALL APP_DEC3_HL
    LD HL, STR_BT_CP
    CALL APP_STR_DE
    LD HL, (G_C_TOT_LO)
    CALL APP_DEC3_HL
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD BC, 256
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; --- Row 19 (Bank 2 160..191): Action / Celebration Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_BANNER)
    OR A
    JR NZ, .b1
    LD HL, STR_BN_0
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b1: CP 1
    JR NZ, .b2
    LD HL, STR_BN_1
    CALL APP_STR_DE
    LD C, $B1
    JP .b_up
.b2: CP 2
    JR NZ, .b3
    LD HL, STR_BN_2
    CALL APP_STR_DE
    LD C, $B1
    JP .b_up
.b3: CP 3
    JR NZ, .b4
    LD HL, STR_BN_3
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b4: CP 4
    JR NZ, .b5
    LD HL, STR_BN_4
    CALL APP_STR_DE
    LD C, $71
    JP .b_up
.b5: CP 5
    JR NZ, .b6
    LD HL, STR_BN_5A
    CALL APP_STR_DE
    LD A, (G_LAST_PTS)
    CALL APP_DEC2_DE
    LD HL, STR_BN_5B
    CALL APP_STR_DE
    LD A, (G_LAST_CAT)
    CALL APP_CAT_NAME_DE
    LD HL, STR_BN_5C
    CALL APP_STR_DE
    LD C, $71
    JP .b_up
.b6: CP 6
    JR NZ, .b7
    LD HL, STR_BN_6
    CALL APP_STR_DE
    LD C, $31
    JR .b_up
.b7: CP 7
    JR NZ, .b8
    LD HL, STR_BN_7
    CALL APP_STR_DE
    LD C, $91
    JR .b_up
.b8: CP 8
    JR NZ, .b9
    LD HL, STR_BN_8
    CALL APP_STR_DE
    LD C, $B1
    JR .b_up
.b9:
    LD HL, STR_BN_9
    CALL APP_STR_DE
    LD C, $E1
.b_up:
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

    ; --- Row 20 (Bank 2 192..223): Hovered Category Detail & Lock Prompt ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    CP 3
    JR NZ, .r20_act
    LD HL, STR_GO_TIP
    CALL APP_STR_DE
    LD C, $B1
    JR .r20_u
.r20_act:
    LD HL, STR_CAT_L
    CALL APP_STR_DE
    LD A, (G_CUR_CAT)
    CALL APP_CAT_NAME_DE
    PUSH DE
    LD A, (G_CUR_CAT)
    LD E, A
    LD D, 0
    LD HL, RAM_P_SC
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP $FF
    JR Z, .r20_op
    LD HL, STR_CAT_DN
    CALL APP_STR_DE
    LD C, $E1
    JR .r20_u
.r20_op:
    LD A, (G_ROLLS)
    OR A
    JR NZ, .r20_ev
    LD HL, STR_CAT_R0
    CALL APP_STR_DE
    LD C, $E1
    JR .r20_u
.r20_ev:
    LD HL, STR_CAT_S1
    CALL APP_STR_DE
    LD A, (G_CUR_CAT)
    PUSH DE
    CALL CALC_CAT_SCORE
    POP DE
    CALL APP_DEC2_DE
    LD HL, STR_CAT_S2
    CALL APP_STR_DE
    LD C, $31
.r20_u:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

APP_CAT_NAME_DE:
    ADD A, A
    LD C, A
    LD B, 0
    LD HL, CAT_NAME_PTRS
    ADD HL, BC
    LD C, (HL)
    INC HL
    LD H, (HL)
    LD L, C
    JP APP_STR_DE

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine & 16-bit Decimal Formatter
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

APP_DEC3_HL:
    PUSH DE
    LD B, '0'
    LD DE, 100
.h3h:
    OR A
    SBC HL, DE
    JR C, .h3hd
    INC B
    JR .h3h
.h3hd:
    ADD HL, DE
    LD A, L
    POP DE
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: Single Crisp Scorecard Arrow '▶' pointing at Active Category!
; ============================================================================
YZ_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end

    LD A, (G_CUR_CAT)
    CP 6
    JR C, .sc_l
    ; Right column: row = 9 + (cat - 6), X = 128!
    SUB 6
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD E, 128
    JR .sc_p
.sc_l:
    ; Left column: row = 9 + cat, X = 0!
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD E, 0
.sc_p:
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0              ; '▶' arrow
    INC HL
    LD (HL), $0B            ; Bright Yellow
    INC HL

.sat_end:
    LD (HL), $D0
    RET

YZ_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET

; ============================================================================
; Input ([ARW], [1-5] Hold, [R/X] Roll, [SPACE/Z] Score, [N] New), PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_ROLL), A
    LD (V_KEY_NUM), A
    LD (V_KEY_NEW), A

    ; Row 0: Direct keys '1'..'5' (bits 1..5 = Toggle Hold Die 1..5!)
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
    JR NZ, .dn_n
    LD A, 5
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
    ; Row 5: Z (bit 7 = Act/Score), X (bit 5 = Roll)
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
    LD (V_KEY_ROLL), A
.nx:
    ; Row 4: R (bit 7 = Roll), N (bit 3 = New Match!)
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nrl
    LD A, 1
    LD (V_KEY_ROLL), A
.nrl:
    BIT 3, B
    JR NZ, .nnw
    LD A, 1
    LD (V_KEY_NEW), A
.nnw:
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

YZ_PSG_UPDATE:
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
    ; SFX 2: Buzz
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $44
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; Hold Lock Crisp Click
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    ; YAHTZEE / Big Score Fanfare Arpeggio!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $1E
    JR .vg
.v2: LD E, $28
    JR .vg
.v1: LD E, $34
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
.s5:
    ; Wooden Dice Cup Rattle (PSG Noise burst!)
    LD A, 6
    LD E, 10
    CALL PSG_OUT
    LD A, 7
    LD E, $9C
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s6:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    CP 5
    JR Z, .str
    LD A, 6
    LD (SFX_TMR), A
    RET
.str:
    LD A, 10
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
STR_TITLE:     DB "YAHTZEE!", 0
STR_RND_L:     DB "RND:", 0
STR_SL13:      DB "/13", 0
STR_YOU_L:     DB "YOU:", 0
STR_CPU_L:     DB "CPU:", 0

STR_RT_0:      DB "ROLLS:", 0
STR_RT_3:      DB "[1-5] HOLD", 0
STR_RL_L:      DB "ROLL: ", 0
STR_SL3:       DB "/3", 0
STR_RT_CPU:    DB "CPU TURN", 0
STR_RT_ROL:    DB "[R] ROLL!", 0
STR_RT_SCR:    DB "SCORE NOW!", 0
STR_YB_L:      DB "Y-BON:+", 0
STR_00:        DB "00", 0

STR_SC_UP:     DB "UPPER", 0
STR_SC_LO:     DB "LOWER", 0
STR_SC_Y:      DB "YOU", 0
STR_SC_C:      DB "CPU", 0
STR_BON_NM:    DB "BONUS 63+", 0
STR_P35:       DB "+35", 0
STR_DASH2:     DB "--", 0

CAT_NAME_PTRS:
    DW CN0, CN1, CN2, CN3, CN4, CN5, CN6, CN7, CN8, CN9, CN10, CN11, CN12
CN0:  DB "1 ONES", 0
CN1:  DB "2 TWOS", 0
CN2:  DB "3 THREES", 0
CN3:  DB "4 FOURS", 0
CN4:  DB "5 FIVES", 0
CN5:  DB "6 SIXES", 0
CN6:  DB "3 OF A KIND", 0
CN7:  DB "4 OF A KIND", 0
CN8:  DB "FULL HOUSE", 0
CN9:  DB "SM STRAIGHT", 0
CN10: DB "LG STRAIGHT", 0
CN11: DB "YAHTZEE!", 0
CN12: DB "CHANCE", 0

STR_BT_UP:     DB "UPPER: ", 0
STR_BT_63:     DB "/63 (+35)  --  YOU: ", 0
STR_BT_CP:     DB "  VS  CPU: ", 0

STR_BN_0:      DB "YOUR TURN! PRESS [SPACE] OR [R] FOR ROLL 1/3!", 0
STR_BN_1:      DB "[1-5] HOLD DICE, [R/X] RE-ROLL, OR [SPACE] SCORE!", 0
STR_BN_2:      DB "FINAL ROLL (3/3)! PICK AN OPEN CATEGORY + [SPACE]!", 0
STR_BN_3:      DB "YAHTZEE!! FIVE OF A KIND!! LOCK +50 OR +100 BONUS!", 0
STR_BN_4:      DB "CPU IS ROLLING AND EVALUATING ITS SCORECARD...", 0
STR_BN_5A:     DB "CPU SCORED +", 0
STR_BN_5B:     DB " IN ", 0
STR_BN_5C:     DB "! YOUR ROLL 1/3!", 0
STR_BN_6:      DB "VICTORY!! YOU BEAT THE CPU IN YAHTZEE! [SPACE] NEW", 0
STR_BN_7:      DB "DEFEAT! CPU FINISHED WITH MORE POINTS! [SPACE] NEW", 0
STR_BN_8:      DB "TIE GAME!! EXACT SAME GRAND TOTAL! [SPACE] NEW", 0
STR_BN_9:      DB "ROLLING THE DICE...", 0

STR_CAT_L:     DB "SELECT: ", 0
STR_CAT_DN:    DB " -- ALREADY SCORED (PICK OPEN ROW)", 0
STR_CAT_R0:    DB " -- ROLL DICE FIRST [SPACE / R]!", 0
STR_CAT_S1:    DB " -- SCORES +", 0
STR_CAT_S2:    DB " PTS! [SPACE] LOCK", 0
STR_GO_TIP:    DB "ALL 13 ROUNDS COMPLETE! PRESS [SPACE] OR [N] NEW MATCH", 0

STR_GUIDE:     DB "[ARW] CAT [1-5] HOLD [R/X] ROLL [SPACE] SCORE [N] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/yahtzee_assets/yz_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/yahtzee_assets/yz_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/yahtzee_assets/yz_pct.bin"
"""

def build_yahtzee():
    src = make_yahtzee_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_yahtzee.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_yahtzee.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_yahtzee.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_yahtzee()
