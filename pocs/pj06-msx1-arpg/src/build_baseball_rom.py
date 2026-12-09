#!/usr/bin/env python3
"""
PJ06 #10 Sports Games (#10-1) — BASEBALL (MSX1 SCREEN 2, 32x24 + 60-Col Slim Font, 32KB Flat ROM)
Authentic Two-Way MSX1 Pro Baseball (YOU BAT & YOU PITCH, 3-Inning Game + Extra Innings!):
  - Unified Full-Stadium Diamond View: Two-tone mowed emerald outfield, 320/400/320FT HR wall,
    crowd bleachers, 45-degree chalk foul lines, warm dirt infield, 1B/2B/3B base bags w/ live
    runner figures, pitcher's mound, home plate & batter's boxes — ZERO TMS9918A color clash!
  - Real 3D Ball Physics (bx, by, bz, vx, vy, vz):
      * Batting: Move in batter's box [L/R] + time [SPACE] swing (Pull Left / Center Bomb / Push Right)
      * Pitching: Position on rubber [L/R] + [U] Fastball / [D] Changeup + mid-flight [L/R] Curve/Slider!
      * Dynamic 5-Fielder Chase AI (LF, CF, RF, SS, 2B) — Fly Outs, Ground Outs, Fouls,
        Singles, Doubles, Triples, Walks, Strikeouts, and 400FT Wall-Clearing HOME RUNS!!
  - Full 60-Column Proportional Slim Font HUD (Top Scoreboard, Play-by-Play Announcer,
    Count/Runners/Pitch Tactical Bar, and Inning-by-Inning Line Score)!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_baseball_z80():
    return """; PJ06 #10-1 BASEBALL — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_U     EQU $D003
V_KEY_D     EQU $D004
V_KEY_L     EQU $D005
V_KEY_R     EQU $D006
V_KEY_ACT   EQU $D007   ; SPACE / Z / Trig
V_KEY_NEW   EQU $D008   ; N key
V_OLD_ACT   EQU $D009
V_OLD_NEW   EQU $D00A

; Game State:
;   0 = READY_PITCH (waiting for pitcher delivery)
;   1 = PITCH_FLIGHT (ball flying from mound to home plate!)
;   2 = BALL_IN_PLAY (ball hit into diamond/outfield, fielders chasing!)
;   3 = PLAY_RESULT (pause banner showing call/hit/HR/out, auto-advances!)
;   4 = GAME_OVER (SPACE/N starts new 3-inning game!)
G_STATE     EQU $D010
G_INN       EQU $D011   ; Current inning (1..9, 3-inning standard + extras!)
G_HALF      EQU $D012   ; 0 = TOP (YOU BAT), 1 = BOT (YOU PITCH)
G_BALLS     EQU $D013   ; 0..3
G_STRIKES   EQU $D014   ; 0..2
G_OUTS      EQU $D015   ; 0..2
G_BASES     EQU $D016   ; bit0=1B, bit1=2B, bit2=3B
G_P_RUNS    EQU $D017   ; Total Player runs
G_C_RUNS    EQU $D018   ; Total CPU runs
G_WAIT_TMR  EQU $D019   ; Countdown timer in READY/RESULT states
G_RESULT_ID EQU $D01A   ; Banner message ID (0..15)
G_PITCH_TYP EQU $D01B   ; 0=FASTBALL, 1=NORMAL, 2=CHANGEUP, 3=CURVE, 4=SLIDER
G_SWING_TMR EQU $D01C   ; Batter swing animation frames (0=ready, 1..12=swinging!)
G_PITCH_TMR EQU $D01D   ; Pitcher throw pose frames
G_CPU_SW_Y  EQU $D01E   ; CPU batter swing trigger Y (when YOU pitch)
G_HR_FLASH  EQU $D01F   ; Home run celebratory strobe timer

; Inning Line Scores (Innings 1, 2, 3+)
RAM_INN_P   EQU $D020   ; 4 bytes (idx 0=Inn1, 1=Inn2, 2=Inn3+)
RAM_INN_C   EQU $D024   ; 4 bytes

; Actor Positions (screen pixels X=0..248, Y=0..184)
P_BAT_X     EQU $D030   ; Batter X (110..138)
P_PIT_X     EQU $D031   ; Pitcher X (116..132)

; 3D Ball Physics (8.4 fixed-point / integer px + subpixel accumulators!)
B_X         EQU $D034   ; Ball pixel X
B_Y         EQU $D035   ; Ball pixel Y
B_Z         EQU $D036   ; Ball height Z (0=ground, >0=airborne!)
B_VX        EQU $D037   ; Signed velocity X (-32..+32, in 1/8 px/f)
B_VY        EQU $D038   ; Signed velocity Y (-32..+32, in 1/8 px/f)
B_VZ        EQU $D039   ; Signed velocity Z (in 1/4 px/f)
B_SUB_X     EQU $D03A   ; Fractional X accumulator (0..7)
B_SUB_Y     EQU $D03B   ; Fractional Y accumulator (0..7)
B_SUB_Z     EQU $D03C   ; Fractional Z accumulator (0..3)
B_CURVE     EQU $D03D   ; Signed horizontal curve break during pitch (-2..+2)
B_BOUNCED   EQU $D03E   ; 0=in flight (fly ball!), 1=bounced on ground!
B_PLAY_TMR  EQU $D03F   ; Ball-in-play ticks (0..180)

; 5 Dynamic Fielders: [LF, CF, RF, SS, 2B] -> X, Y pairs (10 bytes)
RAM_FLD     EQU $D040   ; 5 x (X, Y) = $D040..$D049

TMP_0       EQU $D050
TMP_1       EQU $D051
TMP_2       EQU $D052
TMP_3       EQU $D053
SFX_TMR     EQU $D05E
SFX_TYPE    EQU $D05F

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

    ; Upload 48 Baseball BG tiles (384B) identically to Bank 0, 1, 2!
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

    LD A, $49
    LD (V_RNG), A
    LD A, $C3
    LD (V_RNG2), A

    ; Pre-render Static Row 23 Control Guide (Bank 2 tiles 224..255)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N

    CALL BB_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BB_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BB_CHECK_NEW
    CALL BB_TICK_STATE
    CALL BB_BUILD_SAT
    CALL BB_PSG_UPDATE
    JP MAIN_LOOP

; Default Fielder Home Positions [LF, CF, RF, SS, 2B]
FLD_HOME:
    DB 52,  52              ; LF (Left Field)
    DB 124, 42              ; CF (Center Field)
    DB 196, 52              ; RF (Right Field)
    DB 88,  84              ; SS (Shortstop)
    DB 160, 84              ; 2B (Second Baseman)

; ============================================================================
; New 3-Inning Game Setup & Reset Positions
; ============================================================================
BB_NEW_GAME:
    LD A, 1
    LD (G_INN), A
    XOR A
    LD (G_HALF), A          ; Top 1st (YOU BAT!)
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD (G_OUTS), A
    LD (G_BASES), A
    LD (G_P_RUNS), A
    LD (G_C_RUNS), A
    LD (G_HR_FLASH), A
    LD (RAM_INN_P), A
    LD (RAM_INN_P+1), A
    LD (RAM_INN_P+2), A
    LD (RAM_INN_C), A
    LD (RAM_INN_C+1), A
    LD (RAM_INN_C+2), A
    CALL BB_PREPARE_PITCH
    RET

BB_RESET_FIELDERS:
    LD HL, FLD_HOME
    LD DE, RAM_FLD
    LD BC, 10
    LDIR
    LD A, 114
    LD (P_BAT_X), A         ; Right-handed batter in Left Batter's Box!
    LD A, 120
    LD (P_PIT_X), A         ; Centered on Pitcher's Mound (col 15)!
    RET

BB_PREPARE_PITCH:
    CALL BB_RESET_FIELDERS
    XOR A
    LD (G_STATE), A         ; READY_PITCH
    LD (G_SWING_TMR), A
    LD (G_PITCH_TMR), A
    LD (B_Z), A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD A, 124
    LD (B_X), A
    LD A, 104
    LD (B_Y), A
    LD A, (G_HALF)
    OR A
    JR NZ, .pp_you_pit
    ; Top: YOU BAT -> CPU winds up for 35 frames then pitches!
    LD A, 35
    LD (G_WAIT_TMR), A
    XOR A
    LD (G_RESULT_ID), A     ; "YOUR AT-BAT! [L/R] POSITION + [SPACE] SWING!"
    JR .pp_ren
.pp_you_pit:
    ; Bottom: YOU PITCH -> wait for [SPACE] to deliver!
    XOR A
    LD (G_WAIT_TMR), A
    LD A, 1
    LD (G_RESULT_ID), A     ; "YOUR PITCH! [U] FAST/[D] SLOW + [SPACE] THROW!"
.pp_ren:
    CALL BB_RENDER_FULL
    RET

; ============================================================================
; Controls & State Machine
; ============================================================================
BB_CHECK_NEW:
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
    LD A, 3
    CALL PLAY_SFX
    CALL BB_NEW_GAME
    RET

BB_TICK_STATE:
    ; Decay swing & pitch & HR flash timers
    LD A, (G_SWING_TMR)
    OR A
    JR Z, .ns1
    DEC A
    LD (G_SWING_TMR), A
.ns1:
    LD A, (G_PITCH_TMR)
    OR A
    JR Z, .ns2
    DEC A
    LD (G_PITCH_TMR), A
.ns2:
    LD A, (G_HR_FLASH)
    OR A
    JR Z, .ns3
    DEC A
    LD (G_HR_FLASH), A
.ns3:
    LD A, (G_STATE)
    OR A
    JP Z, BB_ST_READY
    CP 1
    JP Z, BB_ST_PITCH_FLIGHT
    CP 2
    JP Z, BB_ST_BALL_IN_PLAY
    CP 3
    JP Z, BB_ST_RESULT
    ; State 4: GAME_OVER -> SPACE starts new game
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
    LD A, 3
    CALL PLAY_SFX
    CALL BB_NEW_GAME
    RET

; --- State 0: READY_PITCH ---
BB_ST_READY:
    LD A, (G_HALF)
    OR A
    JR NZ, .sr_pit

    ; TOP (YOU BAT): Move Batter [L/R] inside box (110..136) while CPU winds up!
    CALL MOVE_PLAYER_BATTER
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    ; CPU Throws! Pick random pitch type (0=FAST, 1=NORMAL, 2=CHANGE, 3=CURVE-L, 4=SLIDER-R)
    CALL LAUNCH_CPU_PITCH
    RET

.sr_pit:
    ; BOT (YOU PITCH): Move Pitcher on rubber [L/R] (116..132) & press [SPACE] to throw!
    LD A, (V_KEY_L)
    OR A
    JR Z, .sp_r
    LD A, (P_PIT_X)
    CP 116
    JR C, .sp_r
    DEC A
    LD (P_PIT_X), A
    LD (B_X), A
.sp_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .sp_act
    LD A, (P_PIT_X)
    CP 132
    JR NC, .sp_act
    INC A
    LD (P_PIT_X), A
    LD (B_X), A
.sp_act:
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
    CALL LAUNCH_PLAYER_PITCH
    RET

MOVE_PLAYER_BATTER:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mb_r
    LD A, (P_BAT_X)
    CP 110
    JR C, .mb_r
    DEC A
    LD (P_BAT_X), A
.mb_r:
    LD A, (V_KEY_R)
    OR A
    RET Z
    LD A, (P_BAT_X)
    CP 136
    RET NC
    INC A
    LD (P_BAT_X), A
    RET

LAUNCH_CPU_PITCH:
    LD A, 124
    LD (B_X), A
    LD A, 104
    LD (B_Y), A
    XOR A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_CURVE), A
    LD (B_VX), A
    LD A, 14
    LD (G_PITCH_TMR), A

    ; Random pitch type 0..4
    CALL NEXT_RNG
    AND 7
    CP 5
    JR C, .lp_t
    SUB 3
.lp_t:
    LD (G_PITCH_TYP), A
    OR A
    JR NZ, .lp1
    ; 0: FASTBALL (vy=18, slight corner aim)
    LD A, 18
    LD (B_VY), A
    JR .lp_aim
.lp1: CP 1
    JR NZ, .lp2
    ; 1: NORMAL (vy=13)
    LD A, 13
    LD (B_VY), A
    JR .lp_aim
.lp2: CP 2
    JR NZ, .lp3
    ; 2: CHANGEUP (vy=9)
    LD A, 9
    LD (B_VY), A
    JR .lp_aim
.lp3: CP 3
    JR NZ, .lp4
    ; 3: CURVEBALL (vy=12, breaks RIGHT +1!)
    LD A, 12
    LD (B_VY), A
    LD A, 1
    LD (B_CURVE), A
    JR .lp_aim
.lp4:
    ; 4: SLIDER (vy=13, breaks LEFT -1!)
    LD A, 13
    LD (B_VY), A
    LD A, $FF
    LD (B_CURVE), A

.lp_aim:
    ; Slight aim variation (-3..+3 in B_VX) so some pitches paint corners or are balls!
    CALL NEXT_RNG
    AND 7
    SUB 3
    LD (B_VX), A
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_COUNT_ROW
    RET

LAUNCH_PLAYER_PITCH:
    LD A, (P_PIT_X)
    LD (B_X), A
    LD A, 104
    LD (B_Y), A
    XOR A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_VX), A
    LD (B_CURVE), A
    LD A, 14
    LD (G_PITCH_TMR), A

    ; Speed: [UP] = Fastball (18), [DOWN] = Changeup (9), else Normal (13)
    LD A, (V_KEY_U)
    OR A
    JR Z, .yp_d
    LD A, 18
    LD (B_VY), A
    XOR A                   ; 0=FASTBALL
    JR .yp_s
.yp_d:
    LD A, (V_KEY_D)
    OR A
    JR Z, .yp_n
    LD A, 9
    LD (B_VY), A
    LD A, 2                 ; 2=CHANGEUP
    JR .yp_s
.yp_n:
    LD A, 13
    LD (B_VY), A
    LD A, 1                 ; 1=NORMAL
.yp_s:
    LD (G_PITCH_TYP), A

    ; CPU batter chooses a realistic swing trigger Y (133..143) or takes pitch ($FF)!
    CALL NEXT_RNG
    AND 15
    CP 3
    JR C, .yp_take
    AND 7
    ADD A, 134
    LD (G_CPU_SW_Y), A
    JR .yp_go
.yp_take:
    LD A, $FF
    LD (G_CPU_SW_Y), A
.yp_go:
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_COUNT_ROW
    RET

; --- State 1: PITCH_FLIGHT ---
BB_ST_PITCH_FLIGHT:
    ; Apply horizontal pitch break every 4 frames!
    LD A, (V_FRAME)
    AND 3
    JR NZ, .pf_mv
    LD A, (G_HALF)
    OR A
    JR Z, .pf_cpu_brk
    ; YOU PITCH: steer [L/R] mid-flight to bend CURVE / SLIDER!!
    LD A, (V_KEY_L)
    OR A
    JR Z, .pf_pr
    LD HL, B_VX
    DEC (HL)
    LD A, 4
    LD (G_PITCH_TYP), A     ; SLIDER
    JR .pf_mv
.pf_pr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .pf_mv
    LD HL, B_VX
    INC (HL)
    LD A, 3
    LD (G_PITCH_TYP), A     ; CURVE
    JR .pf_mv
.pf_cpu_brk:
    LD A, (B_CURVE)
    LD HL, B_VX
    ADD A, (HL)
    LD (HL), A

.pf_mv:
    CALL STEP_BALL_XY

    LD A, (G_HALF)
    OR A
    JR NZ, .pf_cpu_bat

    ; TOP (YOU BAT): Allow batter positioning + [SPACE] SWING!
    CALL MOVE_PLAYER_BATTER
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .pf_chk_pass
    LD A, C
    OR A
    JR NZ, .pf_chk_pass
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .pf_chk_pass
    ; SWING!!
    LD A, 10
    LD (G_SWING_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_BAT_CONTACT
    RET C                   ; Carry set -> HIT! Transitioned to BALL_IN_PLAY!
    JR .pf_chk_pass

.pf_cpu_bat:
    ; BOT (CPU BATS): CPU tracks ball slightly & swings at G_CPU_SW_Y if close to zone!
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (B_Y)
    LD HL, G_CPU_SW_Y
    CP (HL)
    JR C, .pf_chk_pass
    LD A, (HL)
    CP $FF
    JR Z, .pf_chk_pass
    ; Only swing if ball is reasonably near plate (112..138)
    LD A, (B_X)
    CP 110
    JR C, .pf_chk_pass
    CP 140
    JR NC, .pf_chk_pass
    ; CPU swings!
    LD A, $FF
    LD (G_CPU_SW_Y), A
    LD A, 10
    LD (G_SWING_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_BAT_CONTACT
    RET C

.pf_chk_pass:
    ; Did pitch reach Catcher (B_Y >= 148)?
    LD A, (B_Y)
    CP 148
    RET C

    ; Evaluate Swing-and-Miss vs Called Strike vs Ball!
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .call_strike     ; Swung and missed -> STRIKE!
    ; Strike zone X = 117..135!
    LD A, (B_X)
    CP 117
    JR C, .call_ball
    CP 136
    JR NC, .call_ball
.call_strike:
    LD HL, G_STRIKES
    INC (HL)
    LD A, (HL)
    CP 3
    JR NC, .strikeout
    LD A, 2                 ; "STRIKE!!"
    LD (G_RESULT_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE
.strikeout:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 3                 ; "STRIKE THREE -- YOU'RE OUT!!"
    LD (G_RESULT_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_ONE_OUT

.call_ball:
    LD HL, G_BALLS
    INC (HL)
    LD A, (HL)
    CP 4
    JR NC, .walk_batter
    LD A, 4                 ; "BALL!"
    LD (G_RESULT_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE
.walk_batter:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    CALL ADVANCE_WALK
    LD A, 5                 ; "BALL FOUR -- TAKE YOUR BASE!"
    LD (G_RESULT_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE

; Check Bat Contact at moment of swing! Returns Carry SET if ball was hit!
CHECK_BAT_CONTACT:
    ; Sweet-spot Y window: 128..146 (ideal = 137)
    LD A, (B_Y)
    CP 128
    JR C, .cb_miss
    CP 147
    JR NC, .cb_miss
    ; Check horizontal distance |B_X - (P_BAT_X + 10)| <= 13!
    LD A, (P_BAT_X)
    ADD A, 10
    LD B, A                 ; bat sweet-spot X
    LD A, (B_X)
    SUB B
    JR NC, .cb_p
    NEG
.cb_p:
    CP 14
    JR NC, .cb_miss

    ; CONTACT!! Compute launch angle & power from timing (B_Y - 137) and offset A!
    LD (TMP_0), A           ; horizontal miss (0..13)
    LD A, (B_Y)
    SUB 137                 ; signed timing (-9..+9): negative=early (pull Left!), positive=late (push Right!)
    ; B_VX = timing * 2 (signed -18..+18)
    ADD A, A
    LD (B_VX), A

    ; Launch speed & height: crisp sweet-spot (TMP_0 <= 5) launches DEEP CRUSHED DRIVE / HOME RUN!!
    LD A, (TMP_0)
    CP 5
    JR C, .cb_bomb
    CP 9
    JR C, .cb_line
    ; Weak contact -> grounder or pop-up
    LD A, $F4               ; vy = -12
    LD (B_VY), A
    LD A, 5                 ; low hop vz = +5
    LD (B_VZ), A
    JR .cb_go
.cb_line:
    LD A, $EE               ; vy = -18 (crisp line drive!)
    LD (B_VY), A
    LD A, 9                 ; mid-arc vz = +9
    LD (B_VZ), A
    JR .cb_go
.cb_bomb:
    LD A, $E6               ; vy = -26 (ROCKET TO DEEP OUTFIELD / OVER THE 400FT WALL!)
    LD (B_VY), A
    CALL NEXT_RNG
    AND 3
    ADD A, 12               ; soaring home-run arc vz = 12..15 (peaks ~48px, never overflows!)
    LD (B_VZ), A

.cb_go:
    LD A, 2
    LD (B_Z), A
    XOR A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_SUB_Z), A
    LD A, 2
    LD (G_STATE), A         ; BALL_IN_PLAY!
    LD A, 6                 ; "CRACK!! BALL IS IN PLAY!!"
    LD (G_RESULT_ID), A
    LD A, 1                 ; Crisp wooden bat CRACK SFX!
    CALL PLAY_SFX
    CALL RENDER_BANNER_ONLY
    SCF
    RET
.cb_miss:
    OR A
    RET

; --- State 2: BALL_IN_PLAY (3D Trajectory + 5 Dynamic Fielders Chasing!) ---
BB_ST_BALL_IN_PLAY:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, B_PLAY_TMR
    INC (HL)

    CALL STEP_BALL_XY

    ; 3D Gravity on B_Z (signed 1/4 px/f, zero signed overflow!)
    LD A, (B_SUB_Z)
    LD HL, B_VZ
    ADD A, (HL)
    LD B, A
    AND 3
    LD (B_SUB_Z), A
    LD A, B
    SRA A
    SRA A
    LD HL, B_Z
    ADD A, (HL)
    BIT 7, A
    JR Z, .bz_ok
    ; Ball hit the grass! Bounce & mark B_BOUNCED = 1!
    XOR A
    LD (B_Z), A
    LD A, 1
    LD (B_BOUNCED), A
    ; Dampen B_VZ to small hop
    LD A, (B_VZ)
    BIT 7, A
    JR Z, .bz_st
    NEG
    SRL A
    LD (B_VZ), A
    ; Friction slow-down on grass!
    LD A, (B_VY)
    SRA A
    ADD A, (B_VY)
    SRA A
    LD (B_VY), A
    JR .bz_gr
.bz_st:
    XOR A
    LD (B_VZ), A
    JR .bz_gr
.bz_ok:
    LD (B_Z), A
.bz_gr:
    ; Apply gravity every 3 frames (-1 to B_VZ)
    LD A, (V_FRAME)
    AND 3
    JR NZ, .bz_chk
    LD A, (B_Z)
    OR A
    JR Z, .bz_chk
    LD HL, B_VZ
    DEC (HL)

.bz_chk:
    ; 1) Check FOUL BALL! (Diamond 45-deg foul lines radiate from Home Plate (124, 140)!)
    ;    Fair territory requires |B_X - 124| <= (144 - B_Y) + 8!
    LD A, (B_Y)
    CP 140
    JR NC, .hit_foul
    LD B, A
    LD A, 148
    SUB B                   ; max fair |dx|
    LD C, A
    LD A, (B_X)
    SUB 124
    JR NC, .cf_p
    NEG
.cf_p:
    CP C
    JR NC, .hit_foul

    ; 2) Check HOME RUN!! (Ball clears Green Outfield Wall at B_Y <= 26!)
    LD A, (B_Y)
    CP 26
    JR C, .hit_homerun

    ; 3) Move all 5 Fielders toward Ball (1 px every 2 frames so hits can pierce gaps!)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .fld_chk
    LD HL, RAM_FLD
    LD B, 5
.fm_l:
    LD A, (B_X)
    CP (HL)
    JR Z, .fm_y
    JR C, .fm_xl
    INC (HL)
    JR .fm_y
.fm_xl:
    DEC (HL)
.fm_y:
    INC HL
    LD A, (B_Y)
    CP (HL)
    JR Z, .fm_nx
    JR C, .fm_yu
    INC (HL)
    JR .fm_nx
.fm_yu:
    DEC (HL)
.fm_nx:
    INC HL
    DJNZ .fm_l

.fld_chk:
    ; 4) Check if any Fielder caught/fielded the ball! (|fx - bx| <= 6 && |fy - by| <= 6 && B_Z <= 10!)
    LD A, (B_Z)
    CP 11
    JR NC, .chk_tmr
    LD HL, RAM_FLD
    LD B, 5
.fc_l:
    LD A, (B_X)
    SUB (HL)
    JR NC, .fc_xp
    NEG
.fc_xp:
    CP 7
    JR NC, .fc_nx
    INC HL
    LD A, (B_Y)
    SUB (HL)
    DEC HL
    JR NC, .fc_yp
    NEG
.fc_yp:
    CP 7
    JR C, .ball_fielded
.fc_nx:
    INC HL
    INC HL
    DJNZ .fc_l

.chk_tmr:
    ; If ball slowed down or play ran 65 frames -> Award hit based on ball depth!
    LD A, (B_PLAY_TMR)
    CP 65
    RET C
    JR .award_base_hit

.hit_foul:
    ; Foul ball: adds strike if strikes < 2!
    LD A, (G_STRIKES)
    CP 2
    JR NC, .hf_2
    INC A
    LD (G_STRIKES), A
.hf_2:
    LD A, 7                 ; "FOUL BALL!"
    LD (G_RESULT_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE

.hit_homerun:
    ; HOME RUN!! Score 1 + all baserunners!
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 4
    CALL ADVANCE_BASES_N
    LD A, 45
    LD (G_HR_FLASH), A
    LD A, 12                ; "HOME RUN!! OVER THE 400FT WALL!!"
    LD (G_RESULT_ID), A
    LD A, 4                 ; Stadium Victory Fanfare!
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE

.ball_fielded:
    ; Caught before bounce -> FLY OUT! Caught quickly in infield (B_Y >= 78 && timer < 34) -> GROUND OUT!
    ; Otherwise ball rolled deep into outfield -> BASE HIT!
    LD A, (B_BOUNCED)
    OR A
    JR Z, .fly_out
    LD A, (B_Y)
    CP 78
    JR C, .award_base_hit
    LD A, (B_PLAY_TMR)
    CP 36
    JR NC, .award_base_hit
    ; GROUND OUT!
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 9                 ; "GROUND OUT AT FIRST!"
    LD (G_RESULT_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_ONE_OUT

.fly_out:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 8                 ; "FLY BALL CAUGHT -- OUT!"
    LD (G_RESULT_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_ONE_OUT

.award_base_hit:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    ; Depth determines Single (B_Y >= 64), Double (40..63), Triple (< 40)!
    LD A, (B_Y)
    CP 40
    JR C, .hit_3b
    CP 64
    JR C, .hit_2b
    LD A, 1
    CALL ADVANCE_BASES_N
    LD A, 10                ; "BASE HIT!! CLEAN SINGLE!"
    LD (G_RESULT_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE
.hit_2b:
    LD A, 2
    CALL ADVANCE_BASES_N
    LD A, 11                ; "GAP SHOT!! STAND-UP DOUBLE!!"
    LD (G_RESULT_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE
.hit_3b:
    LD A, 3
    CALL ADVANCE_BASES_N
    LD A, 13                ; "DEEP TO THE WALL!! TRIPLE!!"
    LD (G_RESULT_ID), A
    LD A, 4
    CALL PLAY_SFX
    JP ENTER_RESULT_PAUSE

; Advance runners on Walk (only forced runners advance!)
ADVANCE_WALK:
    LD A, (G_BASES)
    BIT 0, A
    JR NZ, .aw1
    SET 0, A
    LD (G_BASES), A
    RET
.aw1:
    BIT 1, A
    JR NZ, .aw2
    SET 1, A
    LD (G_BASES), A
    RET
.aw2:
    BIT 2, A
    JR NZ, .aw3
    SET 2, A
    LD (G_BASES), A
    RET
.aw3:
    ; Bases loaded walk -> 1 RUN SCORES!
    LD A, 1
    CALL SCORE_RUNS_A
    RET

; Advance batter + all runners by A bases (1=1B, 2=2B, 3=3B, 4=HR)!
ADVANCE_BASES_N:
    LD B, A                 ; steps (1..4)
    LD C, 0                 ; runs scored
    ; Put batter at bit 0 step 1, shift existing runners!
    LD A, (G_BASES)
    LD D, A
    ; Step 1: shift left, batter enters bit0
    SLA D
    SET 0, D
    BIT 3, D
    JR Z, .ab_s1
    RES 3, D
    INC C
.ab_s1:
    DEC B
    JR Z, .ab_dn
.ab_lp:
    SLA D
    BIT 3, D
    JR Z, .ab_s2
    RES 3, D
    INC C
.ab_s2:
    DJNZ .ab_lp
.ab_dn:
    ; If HR (D bit3 was set on 4th shift), D is already 0!
    LD A, D
    AND 7
    LD (G_BASES), A
    LD A, C
    OR A
    RET Z
    CALL SCORE_RUNS_A
    RET

SCORE_RUNS_A:
    LD B, A                 ; runs to add
    ; Inning slot index = min(G_INN - 1, 2)
    LD A, (G_INN)
    DEC A
    CP 2
    JR C, .sr_i
    LD A, 2
.sr_i:
    LD E, A
    LD D, 0
    LD A, (G_HALF)
    OR A
    JR NZ, .sr_c
    LD HL, G_P_RUNS
    LD A, (HL)
    ADD A, B
    LD (HL), A
    LD HL, RAM_INN_P
    ADD HL, DE
    LD A, (HL)
    ADD A, B
    LD (HL), A
    RET
.sr_c:
    LD HL, G_C_RUNS
    LD A, (HL)
    ADD A, B
    LD (HL), A
    LD HL, RAM_INN_C
    ADD HL, DE
    LD A, (HL)
    ADD A, B
    LD (HL), A
    RET

RECORD_ONE_OUT:
    LD HL, G_OUTS
    INC (HL)
    LD A, (HL)
    CP 3
    JR C, ENTER_RESULT_PAUSE
    ; 3 OUTS -> Side Retired! (handled cleanly when RESULT pause finishes!)
    LD A, 14                ; "3 OUTS -- CHANGE SIDES!!"
    LD (G_RESULT_ID), A
    ; Fall through to ENTER_RESULT_PAUSE

ENTER_RESULT_PAUSE:
    LD A, 3
    LD (G_STATE), A
    LD A, 55                ; ~0.9 sec call display
    LD (G_WAIT_TMR), A
    CALL BB_RENDER_FULL
    RET

; --- State 3: PLAY_RESULT ---
BB_ST_RESULT:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ

    ; Check Walk-Off Victory in Bottom of 3rd+ (CPU leads after scoring in Bot 3+!)
    LD A, (G_HALF)
    OR A
    JR Z, .rs_chk_3o
    LD A, (G_INN)
    CP 3
    JR C, .rs_chk_3o
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .end_game_now     ; CPU walked off!

.rs_chk_3o:
    LD A, (G_OUTS)
    CP 3
    JP C, BB_PREPARE_PITCH

    ; 3 Outs -> Advance Half-Inning!
    XOR A
    LD (G_OUTS), A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD (G_BASES), A

    LD A, (G_HALF)
    OR A
    JR NZ, .end_of_inn
    ; End of Top Half: if Inn >= 3 & CPU already leads -> Game Over!
    LD A, (G_INN)
    CP 3
    JR C, .go_bot
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .end_game_now
.go_bot:
    LD A, 1
    LD (G_HALF), A
    JP BB_PREPARE_PITCH

.end_of_inn:
    ; End of Bottom Half: if Inn >= 3 & scores not tied -> Game Over!
    LD A, (G_INN)
    CP 3
    JR C, .next_inn
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR NZ, .end_game_now
.next_inn:
    LD HL, G_INN
    INC (HL)
    XOR A
    LD (G_HALF), A
    JP BB_PREPARE_PITCH

.end_game_now:
    LD A, 4
    LD (G_STATE), A
    LD A, 15                ; Final Score Banner!
    LD (G_RESULT_ID), A
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    LD A, 4
    JR NC, .eg_s
    LD A, 2
.eg_s:
    CALL PLAY_SFX
    CALL BB_RENDER_FULL
    RET

; Advance Ball X & Y by signed 1/8 px/f velocities (B_VX, B_VY)
STEP_BALL_XY:
    LD A, (B_SUB_X)
    LD HL, B_VX
    ADD A, (HL)
    LD B, A
    AND 7
    LD (B_SUB_X), A
    LD A, B
    SRA A
    SRA A
    SRA A
    LD HL, B_X
    ADD A, (HL)
    LD (HL), A

    LD A, (B_SUB_Y)
    LD HL, B_VY
    ADD A, (HL)
    LD B, A
    AND 7
    LD (B_SUB_Y), A
    LD A, B
    SRA A
    SRA A
    SRA A
    LD HL, B_Y
    ADD A, (HL)
    LD (HL), A
    RET

; ============================================================================
; Full-Screen 32x24 Stadium Diamond Renderer + 60-Col Slim Font Scoreboard!
; ============================================================================
BB_RENDER_FULL:
    ; 1) Clear PNT to Dark Slate (0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails: Row 1 (thick scoreboard rail), Row 19 (stadium/status divider)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Row 2: Stadium Crowd Bleachers (alternating tiles 8 & 9!)
    LD HL, RAM_PNT + 2*32
    LD B, 16
.cr_l:
    LD (HL), 8
    INC HL
    LD (HL), 9
    INC HL
    DJNZ .cr_l

    ; Row 3: Green Outfield Wall (tile 10) + Distance Markers 320 / 400 / 320!
    LD HL, RAM_PNT + 3*32
    LD DE, RAM_PNT + 3*32 + 1
    LD BC, 31
    LD (HL), 10
    LDIR
    ; Left 320 (cols 2..4), Center 400 (cols 14..16), Right 320 (cols 27..29)
    LD A, 24
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 25
    LD (RAM_PNT + 3*32 + 3), A
    LD A, 26
    LD (RAM_PNT + 3*32 + 4), A
    LD A, 27
    LD (RAM_PNT + 3*32 + 14), A
    LD A, 26
    LD (RAM_PNT + 3*32 + 15), A
    LD (RAM_PNT + 3*32 + 16), A
    LD A, 24
    LD (RAM_PNT + 3*32 + 27), A
    LD A, 25
    LD (RAM_PNT + 3*32 + 28), A
    LD A, 26
    LD (RAM_PNT + 3*32 + 29), A

    ; Rows 4..18: Two-Tone Mowed Outfield Emerald Grass Stripes (cols 0..31)!
    LD B, 4
.gr_r:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.gr_c:
    LD A, C
    AND 2                   ; 2-tile vertical mowing stripes!
    LD A, 4
    JR Z, .gr_s
    LD A, 5
.gr_s:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .gr_c
    INC B
    LD A, B
    CP 19
    JR C, .gr_r

    ; Warning Track Dirt directly inside Outfield Wall (Row 4)!
    LD HL, RAM_PNT + 4*32
    LD DE, RAM_PNT + 4*32 + 1
    LD BC, 31
    LD (HL), 7
    LDIR

    ; Warm Terracotta Infield Dirt Diamond (Rows 9..18)!
    ; Tapered diamond: Row 9 (13..18), 10 (11..20), 11 (10..21), 12 (9..22),
    ; 13 (8..23), 14 (9..22), 15 (10..21), 16 (11..20), 17 (12..19), 18 (10..21)
    LD HL, INFIELD_SPANS
    LD B, 8
.if_l:
    LD C, (HL)              ; start col
    INC HL
    LD D, (HL)              ; width
    INC HL
    PUSH HL
    PUSH BC
    PUSH DE                 ; PRESERVE D (width) across PNT_ROW_HL!
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    LD B, D
    LD E, C
    LD D, 0
    ADD HL, DE
.if_f:
    LD (HL), 6              ; Warm Infield Dirt
    INC HL
    DJNZ .if_f
    POP BC
    POP HL
    INC B
    LD A, B
    CP 19
    JR C, .if_l

    ; Emerald Inner Diamond Lawn (Rows 11..15 inside dirt basepaths!)
    LD HL, INNER_GRASS
    LD B, 11
.ig_l:
    LD C, (HL)
    INC HL
    LD D, (HL)
    INC HL
    PUSH HL
    PUSH BC
    PUSH DE                 ; PRESERVE D (width) across PNT_ROW_HL!
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    LD B, D
    LD E, C
    LD D, 0
    ADD HL, DE
.ig_f:
    LD (HL), 23             ; Inner Emerald Lawn
    INC HL
    DJNZ .ig_f
    POP BC
    POP HL
    INC B
    LD A, B
    CP 16
    JR C, .ig_l

    ; Pitcher's Mound Dirt Circle + Centered White Pitching Rubber (Row 13, col 15)!
    LD A, 6
    LD (RAM_PNT + 12*32 + 15), A
    LD (RAM_PNT + 13*32 + 14), A
    LD (RAM_PNT + 13*32 + 16), A
    LD (RAM_PNT + 14*32 + 15), A
    LD A, 18
    LD (RAM_PNT + 13*32 + 15), A

    ; 45-Degree White Chalk Foul Lines radiating from Home Plate (Row 17, col 15/16) up to Wall Row 5!
    LD B, 5                 ; Rows 5..16
.fl_l:
    LD A, B
    CALL PNT_ROW_HL
    ; Left foul col = 15 - (17 - B) = B - 2
    LD A, B
    SUB 2
    LD E, A
    LD D, 0
    PUSH HL
    ADD HL, DE
    LD A, B
    CP 13
    LD A, 12                ; '\' on grass
    JR C, .fl_1
    LD A, 14                ; '\' on dirt
.fl_1:
    LD (HL), A
    POP HL
    ; Right foul col = 15 + (17 - B) = 32 - B
    LD A, 32
    SUB B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, B
    CP 13
    LD A, 13                ; '/' on grass
    JR C, .fl_2
    LD A, 15                ; '/' on dirt
.fl_2:
    LD (HL), A
    INC B
    LD A, B
    CP 17
    JR C, .fl_l

    ; Backstop Netting on Row 18 edges (cols 0..9 & 21..31)
    LD HL, RAM_PNT + 18*32
    LD B, 10
.bs1: LD (HL), 22
    INC HL
    DJNZ .bs1
    LD HL, RAM_PNT + 18*32 + 21
    LD B, 11
.bs2: LD (HL), 22
    INC HL
    DJNZ .bs2

    ; Home Plate & Batter's Boxes (Row 17, cols 14, 15, 16)!
    LD A, 20
    LD (RAM_PNT + 17*32 + 14), A
    LD A, 19
    LD (RAM_PNT + 17*32 + 15), A
    LD A, 21
    LD (RAM_PNT + 17*32 + 16), A

    ; Exact 45-deg Diamond Bases: 1B (13,19), 2B (9,15), 3B (13,11) — Empty (16) or Runner (17)!
    LD A, (G_BASES)
    BIT 0, A
    LD C, 16
    JR Z, .b1_s
    LD C, 17
.b1_s:
    LD A, C
    LD (RAM_PNT + 13*32 + 19), A

    LD A, (G_BASES)
    BIT 1, A
    LD C, 16
    JR Z, .b2_s
    LD C, 17
.b2_s:
    LD A, C
    LD (RAM_PNT + 9*32 + 15), A

    LD A, (G_BASES)
    BIT 2, A
    LD C, 16
    JR Z, .b3_s
    LD C, 17
.b3_s:
    LD A, C
    LD (RAM_PNT + 13*32 + 11), A

    ; Assign 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top Stadium Scoreboard
    ;   Row 20 (Bank 2 128..159): Play-by-Play Announcer
    ;   Row 21 (Bank 2 160..191): Live Count, Runners & Pitch Type
    ;   Row 22 (Bank 2 192..223): 3-Inning Line Score
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 22*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_BANNER_ONLY
    CALL RENDER_COUNT_ROW
    CALL RENDER_LINESCORE_ROW

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

INFIELD_SPANS:
    DB 13, 5                ; Row 8
    DB 11, 9                ; Row 9
    DB 10, 11               ; Row 10
    DB 9,  13               ; Row 11
    DB 9,  13               ; Row 12
    DB 10, 11               ; Row 13
    DB 11, 9                ; Row 14
    DB 12, 7                ; Row 15
    DB 13, 5                ; Row 16
    DB 13, 5                ; Row 17
    DB 11, 9                ; Row 18

INNER_GRASS:
    DB 14, 3                ; Row 11
    DB 13, 5                ; Row 12
    DB 12, 7                ; Row 13
    DB 13, 5                ; Row 14
    DB 14, 3                ; Row 15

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
; Dynamic 60-Col Slim Font Scoreboard & Play-by-Play Rows (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; col 0..7   (x=4):   BASEBALL (White  $F1)
    ; col 8..13  (x=64):  INN:1T   (Yellow $B1)
    ; col 14..19 (x=112): YOU:00   (Cyan   $71)
    ; col 20..25 (x=160): CPU:00   (Red    $91)
    ; col 26..31 (x=208): OUT:0    (Green  $31)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_INN
    CALL APP_STR_DE
    LD A, (G_INN)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, (G_HALF)
    OR A
    LD A, 'T'
    JR Z, .th_h
    LD A, 'B'
.th_h:
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU
    CALL APP_STR_DE
    LD A, (G_P_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 112
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 160
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_OUT
    CALL APP_STR_DE
    LD A, (G_OUTS)
    ADD A, '0'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 208
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 6*8
    LD A, $B1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 14)*8
    LD BC, 6*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 20)*8
    LD BC, 6*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 26)*8
    LD BC, 6*8
    LD A, $31
    CALL VDP_FILLVM
    EI
    RET

RENDER_BANNER_ONLY:
    CALL SLIM_CLEAR_ROW
    LD A, (G_RESULT_ID)
    CP 15
    JR NZ, .rb_tbl
    ; Game Over Final Banner!
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    LD HL, STR_WIN
    LD C, $31
    JR NC, .rb_go
    LD HL, STR_LOSE
    LD C, $91
    JR .rb_go
.rb_tbl:
    ; Look up string pointer & color from RES_TABLE (3B per entry: ptr lo, hi, color)!
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RES_TABLE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    EX DE, HL
.rb_go:
    PUSH BC
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

RES_TABLE:
    DW STR_R0
    DB $31
    DW STR_R1
    DB $71
    DW STR_R2
    DB $B1
    DW STR_R3
    DB $91
    DW STR_R4
    DB $31
    DW STR_R5
    DB $31
    DW STR_R6
    DB $B1
    DW STR_R7
    DB $E1
    DW STR_R8
    DB $91
    DW STR_R9
    DB $91
    DW STR_R10
    DB $31
    DW STR_R11
    DB $71
    DW STR_R12
    DB $B1
    DW STR_R13
    DB $71
    DW STR_R14
    DB $B1

RENDER_COUNT_ROW:
    ; Row 21: "COUNT: B0-S0   BASES: ---   PITCH: FASTBALL"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_CNT1
    CALL APP_STR_DE
    LD A, (G_BALLS)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_CNT2
    CALL APP_STR_DE
    LD A, (G_STRIKES)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_BS_L
    CALL APP_STR_DE
    LD A, (G_BASES)
    LD B, A
    BIT 0, B
    LD A, '-'
    JR Z, .b1c
    LD A, '1'
.b1c: LD (DE), A
    INC DE
    BIT 1, B
    LD A, '-'
    JR Z, .b2c
    LD A, '2'
.b2c: LD (DE), A
    INC DE
    BIT 2, B
    LD A, '-'
    JR Z, .b3c
    LD A, '3'
.b3c: LD (DE), A
    INC DE
    LD HL, STR_PT_L
    CALL APP_STR_DE
    LD A, (G_PITCH_TYP)
    ADD A, A
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, PITCH_NAMES
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    POP DE
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD BC, 256
    LD A, $71
    CALL SLIM_UPLOAD_N
    RET

PITCH_NAMES:
    DW STR_PN0, STR_PN1, STR_PN2, STR_PN3, STR_PN4

RENDER_LINESCORE_ROW:
    ; Row 22: "LINE SCORE -- YOU: 0-0-0  CPU: 0-0-0  (3-INN PRO)"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_LS1
    CALL APP_STR_DE
    LD A, (RAM_INN_P)
    CALL APP_DIG1_DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (RAM_INN_P+1)
    CALL APP_DIG1_DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (RAM_INN_P+2)
    CALL APP_DIG1_DE
    LD HL, STR_LS2
    CALL APP_STR_DE
    LD A, (RAM_INN_C)
    CALL APP_DIG1_DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (RAM_INN_C+1)
    CALL APP_DIG1_DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (RAM_INN_C+2)
    CALL APP_DIG1_DE
    LD HL, STR_LS3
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

APP_DIG1_DE:
    CP 9
    JR C, .d1o
    LD A, 9
.d1o:
    ADD A, '0'
    LD (DE), A
    INC DE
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

; ============================================================================
; Sprites (Strictly <= 3 per scanline! Ball, Shadow, Batter+Bat, Pitcher, Catcher, 5 Fielders)
; ============================================================================
BB_BUILD_SAT:
    LD HL, RAM_SAT_BUF

    ; Team Colors: YOU = Bright Cyan ($07) / White, CPU = Bright Red ($08)
    LD A, (G_HALF)
    OR A
    JR NZ, .c_bot
    LD D, $07               ; Batting team = YOU (Cyan)
    LD E, $08               ; Fielding team = CPU (Red)
    JR .c_ok
.c_bot:
    LD D, $08               ; Batting team = CPU (Red)
    LD E, $07               ; Fielding team = YOU (Cyan)
.c_ok:
    LD A, E
    LD (TMP_0), A           ; TMP_0 = fielding color
    LD A, D
    LD (TMP_1), A           ; TMP_1 = batting color

    ; 1) Baseball (Sprite 0 — elevated by B_Z!)
    LD A, (B_Y)
    LD B, A
    LD A, (B_Z)
    SRL A
    LD C, A
    LD A, B
    SUB C
    CP 16
    JR NC, .by_ok
    LD A, 16
.by_ok:
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 5              ; Baseball sprite!
    INC HL
    LD A, (G_HR_FLASH)
    AND 4
    LD A, $0F               ; Pure White
    JR Z, .bc_o
    LD A, $0B               ; Flash Gold on Home Run!
.bc_o:
    LD (HL), A
    INC HL

    ; 2) Ground Shadow (Sprite 1 — visible whenever B_Z > 0!)
    LD A, (B_Z)
    OR A
    JR Z, .no_sh
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 6              ; Shadow oval
    INC HL
    LD (HL), $01            ; Black
    INC HL
.no_sh:

    ; 3) Pitcher (Sprite 2 — at (P_PIT_X, 100))
    LD (HL), 99
    INC HL
    LD A, (P_PIT_X)
    LD (HL), A
    INC HL
    LD A, (G_PITCH_TMR)
    OR A
    LD A, 0
    JR Z, .ps_r
    LD A, 1                 ; Delivery pose!
.ps_r:
    LD (HL), A
    INC HL
    LD A, (TMP_0)           ; Fielding team color
    LD (HL), A
    INC HL

    ; 4) Batter (Sprite 3 — at (P_BAT_X, 134)) + Extended Bat (Sprite 4 when swinging!)
    LD (HL), 133
    INC HL
    LD A, (P_BAT_X)
    LD (HL), A
    INC HL
    LD A, (G_SWING_TMR)
    OR A
    LD A, 2                 ; Ready
    JR Z, .bs_r
    LD A, 3                 ; Swinging!
.bs_r:
    LD (HL), A
    INC HL
    LD A, (TMP_1)           ; Batting team color
    LD (HL), A
    INC HL

    LD A, (G_SWING_TMR)
    OR A
    JR Z, .no_bat
    LD (HL), 133
    INC HL
    LD A, (P_BAT_X)
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 4              ; Extended Yellow Bat!
    INC HL
    LD (HL), $0B
    INC HL
.no_bat:

    ; 5) Catcher (Sprite 5 — crouched behind Home Plate at (124, 144))
    LD (HL), 143
    INC HL
    LD (HL), 120
    INC HL
    LD (HL), 8
    INC HL
    LD A, (TMP_0)
    LD (HL), A
    INC HL

    ; 6) 5 Dynamic Fielders (LF, CF, RF, SS, 2B — spread across outfield & infield scanlines!)
    LD DE, RAM_FLD
    LD B, 5
.fs_l:
    LD A, (DE)              ; X
    LD C, A
    INC DE
    LD A, (DE)              ; Y
    INC DE
    DEC A
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 7              ; Fielder
    INC HL
    LD A, (TMP_0)
    LD (HL), A
    INC HL
    DJNZ .fs_l

    LD (HL), $D0
    RET

BB_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 48
    OTIR
    RET

; ============================================================================
; Input, PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_NEW), A

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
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
    BIT 7, A                ; Z
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    LD A, 4
    CALL SNSMAT
    BIT 3, A                ; N
    JR NZ, .nn
    LD A, 1
    LD (V_KEY_NEW), A
.nn:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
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

BB_PSG_UPDATE:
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
    ; SFX 2: Umpire Out/Strike Buzz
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
    ; Crisp Wooden Bat CRACK (Noise + Punch!)
    LD A, 6
    LD E, 12
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s3:
    ; Base Hit Chime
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
    ; HOME RUN / VICTORY STADIUM ORGAN FANFARE!!
    LD A, (SFX_TMR)
    CP 16
    JR NC, .v1
    CP 10
    JR NC, .v2
    CP 5
    JR NC, .v3
    LD E, $1C
    JR .vg
.v3: LD E, $24
    JR .vg
.v2: LD E, $2D
    JR .vg
.v1: LD E, $38
.vg:
    LD A, 4
    CALL PSG_OUT
    LD A, 7
    LD E, $B8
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
    LD E, $26
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 5
    CALL PSG_OUT
    RET
.soff:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    LD A, 22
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
STR_TITLE:     DB "BASEBALL", 0
STR_INN:       DB "INN:", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0
STR_OUT:       DB "OUT:", 0

STR_R0:        DB "YOUR AT-BAT! [L/R] BOX + [SPACE] SWING!", 0
STR_R1:        DB "YOUR PITCH! [U] FAST/[D] SLOW + [SPACE] THROW!", 0
STR_R2:        DB "STRIKE!! WATCH THE CORNERS!", 0
STR_R3:        DB "STRIKE THREE -- BATTER OUT!!", 0
STR_R4:        DB "BALL! OUTSIDE THE STRIKE ZONE!", 0
STR_R5:        DB "BALL FOUR -- BASE ON BALLS (WALK)!", 0
STR_R6:        DB "CRACK!! HIGH DRIVE INTO THE OUTFIELD!!", 0
STR_R7:        DB "FOUL BALL! JUST OUTSIDE THE CHALK LINE!", 0
STR_R8:        DB "FLY BALL CAUGHT BY THE FIELDER -- OUT!!", 0
STR_R9:        DB "CLEAN INFIELD STOP -- GROUND OUT AT 1B!", 0
STR_R10:       DB "BASE HIT!! CLEAN SINGLE INTO THE OUTFIELD!", 0
STR_R11:       DB "GAP SHOT!! STAND-UP DOUBLE TO DEEP GRASS!!", 0
STR_R12:       DB "HOME RUN!! CRUSHED OVER THE 400FT WALL!!", 0
STR_R13:       DB "OFF THE OUTFIELD WALL!! LEGS OUT A TRIPLE!!", 0
STR_R14:       DB "THREE OUTS -- SIDE RETIRED! SWITCH SIDES!", 0
STR_WIN:       DB "BALLGAME!! YOU WIN THE 3-INNING PRO MATCH! [SPACE]", 0
STR_LOSE:      DB "FINAL! CPU TAKES THE GAME! PRESS [SPACE] REMATCH", 0

STR_CNT1:      DB "COUNT: B", 0
STR_CNT2:      DB "-S", 0
STR_BS_L:      DB "   BASES:", 0
STR_PT_L:      DB "   PITCH:", 0
STR_PN0:       DB "FASTBALL", 0
STR_PN1:       DB "STANDARD", 0
STR_PN2:       DB "CHANGEUP", 0
STR_PN3:       DB "CURVEBALL", 0
STR_PN4:       DB "SLIDER", 0

STR_LS1:       DB "LINE SCORE -- YOU:", 0
STR_LS2:       DB "   CPU:", 0
STR_LS3:       DB "   (3-INN PRO)", 0

STR_GUIDE:     DB "[L/R] AIM/CURVE [U/D] SPEED [SPACE] SWING/PITCH [N] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/baseball_assets/bb_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/baseball_assets/bb_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/baseball_assets/bb_pct.bin"
"""

def build_baseball():
    src = make_baseball_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_baseball.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_baseball.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_baseball.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_baseball()
