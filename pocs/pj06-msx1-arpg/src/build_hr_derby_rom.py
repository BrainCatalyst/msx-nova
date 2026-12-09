#!/usr/bin/env python3
"""
PJ06 #10-1A HOME RUN DERBY (MSX1 Night Stadium 3D Arcade Showcase, 32KB Flat ROM)
Pure MSX1 TMS9918A SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, 60fps, Zero Color Clash):
  - Dedicated Behind-the-Plate 3D Night Stadium Panorama:
      * Midnight Starry Sky + Twin Halogen Floodlight Towers + Live Centerfield Jumbotron
      * Upper-Deck Night Crowd + 100M/122M/100M Outfield Wall + 64x24 Smooth Elliptical 3D Mound
      * Giant 32x48 Foreground Pro Slugger (100% BG Tiles — Ready & Explosive Swing Poses, 0 sprites!)
      * 3-Pose Layered 16x24 Mound Pitcher + 5-Stage 3D Zooming Seamed Baseball (2x2 -> 10x10!)
      * 2D Sweet-Spot Meet Reticle ([UP/DN/LT/RT] + [SPACE]) + 5 Pitch Types (Fast/Fork/Curve/Slider/Meatball)
      * Hit-Stop Bat-Crack Starburst + 3D Soaring Ball Arc into Night Sky + Multi-Color Stadium Fireworks!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_hr_derby_z80():
    return """; PJ06 #10-1A HOME RUN DERBY (MSX1 Night Stadium 3D Showcase, 32KB Flat ROM)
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

RAM_PNT     EQU $CA00
RAM_SAT_BUF EQU $CD00
RAM_SLIM    EQU $CE00
RAM_STR_BUF EQU $CF00

V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_U     EQU $D003
V_KEY_D     EQU $D004
V_KEY_L     EQU $D005
V_KEY_R     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_NEW   EQU $D008
V_OLD_ACT   EQU $D009
V_OLD_NEW   EQU $D00A

; State: 0=READY_WINDUP, 1=PITCH_3D, 2=HIT_FLIGHT, 3=RESULT_HOLD, 4=DERBY_OVER
G_STATE     EQU $D010
G_BALL_NUM  EQU $D011   ; 1..10
G_HR_CNT    EQU $D012   ; 0..10
G_STREAK    EQU $D013   ; consecutive HRs!
G_MAX_DIST  EQU $D014   ; max HR distance in meters (0..160)
G_LAST_DIST EQU $D015   ; last hit distance in meters
G_PTS_LO    EQU $D016   ; 16-bit score
G_PTS_HI    EQU $D017
G_WAIT_TMR  EQU $D018
G_PITCH_TYP EQU $D019   ; 0=FAST, 1=FORK, 2=CURVE, 3=SLIDER, 4=MEATBALL
G_PIT_POSE  EQU $D01A   ; 0=Set, 1=Windup, 2=Release
G_SWING_TMR EQU $D01B   ; >0 = Slugger BG in Explosive Swing Pose!
G_HITSTOP   EQU $D01C   ; 4-frame dramatic impact freeze!
G_CRACK_TMR EQU $D01D   ; starburst spark timer
G_FW_TMR    EQU $D01E   ; Night Sky Fireworks timer (64 frames!)
G_RES_TYPE  EQU $D01F   ; 0=READY, 1=STRIKE, 2=FOUL, 3=SHORT_WALL, 4=HOME_RUN, 5=MONSTER_HR, 6=OVER
G_IS_HR     EQU $D020
G_SLUG_BG   EQU $D021   ; cached BG slugger pose (0=ready, 1=swing)

; 2D Meet Reticle Position (16x16 top-left inside Strike Zone: X=102..138, Y=96..126)
M_X         EQU $D024
M_Y         EQU $D025

; 3D Ball Kinematics
P_DEPTH     EQU $D030   ; 0 (mound) .. 66 (catcher), sweet spot = 56!
P_SPD       EQU $D031   ; depth step in 1/4 units per frame
P_SUB_D     EQU $D032
P_TX        EQU $D033   ; target X at plate (108..132)
P_TY        EQU $D034   ; target Y at plate (102..120)
B_X         EQU $D035   ; current screen sprite X
B_Y         EQU $D036   ; current screen sprite Y
B_VX        EQU $D037   ; hit flight velocity X (1/4 px/f signed)
B_VY        EQU $D038   ; hit flight velocity Y (1/4 px/f signed, negative = up!)
B_SUB_X     EQU $D039
B_SUB_Y     EQU $D03A
B_FLT_TMR   EQU $D03B
B_CRACK_X   EQU $D03C
B_CRACK_Y   EQU $D03D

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
    LD B, $E2               ; SCREEN 2 + 16x16 HARDWARE SPRITES + VBlank IRQ!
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

    ; Upload all 3 Bank-Split Stadium Tilesets + 16x16 Layered SGT once!
    LD HL, DATA_B0_PGT
    LD DE, VRAM_PGT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B0_PCT
    LD DE, VRAM_PCT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B1_PGT
    LD DE, VRAM_PGT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B1_PCT
    LD DE, VRAM_PCT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B2_PGT
    LD DE, VRAM_PGT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B2_PCT
    LD DE, VRAM_PCT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 1280
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $6B
    LD (V_RNG), A
    LD A, $C7
    LD (V_RNG2), A

    CALL HRD_NEW_DERBY

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL HRD_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL HRD_CHECK_NEW
    CALL HRD_TICK
    CALL HRD_SYNC_SLUGGER_BG
    CALL HRD_BUILD_SAT
    CALL HRD_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Derby Initialization & Next Pitch Setup
; ============================================================================
HRD_NEW_DERBY:
    LD A, 1
    LD (G_BALL_NUM), A
    XOR A
    LD (G_HR_CNT), A
    LD (G_STREAK), A
    LD (G_MAX_DIST), A
    LD (G_LAST_DIST), A
    LD (G_PTS_LO), A
    LD (G_PTS_HI), A
    LD (G_FW_TMR), A
    LD (G_CRACK_TMR), A
    LD (G_HITSTOP), A
    LD (G_SWING_TMR), A
    LD A, $FF
    LD (G_SLUG_BG), A
    LD A, 120
    LD (M_X), A
    LD A, 110
    LD (M_Y), A
    CALL RENDER_NIGHT_STADIUM
    CALL HRD_PREPARE_PITCH
    RET

HRD_PREPARE_PITCH:
    XOR A
    LD (G_STATE), A
    LD (G_PIT_POSE), A
    LD (G_SWING_TMR), A
    LD (G_IS_HR), A
    LD (G_RES_TYPE), A
    LD (P_DEPTH), A
    LD (P_SUB_D), A
    LD (B_FLT_TMR), A
    LD A, 120
    LD (B_X), A
    LD A, 62
    LD (B_Y), A
    LD A, 44                ; 44..18 Set, 17..1 High Leg-Kick Windup -> 0 Release!
    LD (G_WAIT_TMR), A
    ; Pre-select next pitch type so player gets realistic variety (Meatball on Ball #1 for awesome feel!)
    LD A, (G_BALL_NUM)
    CP 1
    JR NZ, .pp_rng
    LD A, 4                 ; Ball 1 = Hanging Meatball / Fastball invite!
    JR .pp_set
.pp_rng:
    CALL NEXT_RNG
    AND 7
    CP 5
    JR C, .pp_set
    SUB 3
.pp_set:
    LD (G_PITCH_TYP), A
    CALL RENDER_TOP_BAR
    CALL RENDER_JUMBOTRON
    CALL RENDER_LOWER_PANELS
    RET

HRD_CHECK_NEW:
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
    CALL HRD_NEW_DERBY
    RET

; ============================================================================
; Main 60fps State Machine
; ============================================================================
HRD_TICK:
    ; Hit-stop dramatic freeze!
    LD A, (G_HITSTOP)
    OR A
    JR Z, .no_hs
    DEC A
    LD (G_HITSTOP), A
    RET
.no_hs:
    LD A, (G_SWING_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (G_SWING_TMR), A
.t1:
    LD A, (G_CRACK_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (G_CRACK_TMR), A
.t2:
    LD A, (G_FW_TMR)
    OR A
    JR Z, .t3
    DEC A
    LD (G_FW_TMR), A
.t3:
    ; Always allow responsive 2D Meet Reticle movement during Ready & Pitch!
    LD A, (G_STATE)
    CP 2
    JR NC, .st_disp
    CALL MOVE_MEET_RETICLE

.st_disp:
    LD A, (G_STATE)
    OR A
    JP Z, ST_WINDUP
    CP 1
    JP Z, ST_PITCH_3D
    CP 2
    JP Z, ST_HIT_FLIGHT
    CP 3
    JP Z, ST_RESULT_HOLD
    ; State 4: DERBY_OVER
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
    CALL HRD_NEW_DERBY
    RET

MOVE_MEET_RETICLE:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (M_X)
    CP 104
    JR C, .mr
    SUB 2
    LD (M_X), A
.mr: LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (M_X)
    CP 136
    JR NC, .mu
    ADD A, 2
    LD (M_X), A
.mu: LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (M_Y)
    CP 96
    JR C, .md
    SUB 2
    LD (M_Y), A
.md: LD A, (V_KEY_D)
    OR A
    RET Z
    LD A, (M_Y)
    CP 124
    RET NC
    ADD A, 2
    LD (M_Y), A
    RET

; --- State 0: Pitcher Windup ---
ST_WINDUP:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    LD A, (HL)
    CP 18
    JR NZ, .w1
    LD A, 1                 ; High Leg-Kick Windup!
    LD (G_PIT_POSE), A
    RET
.w1:
    OR A
    RET NZ
    ; Release 3D Pitch!!
    LD A, 2
    LD (G_PIT_POSE), A
    XOR A
    LD (P_DEPTH), A
    LD (P_SUB_D), A
    ; Target inside Strike Zone (P_TX = 108..131, P_TY = 102..118)
    LD A, (G_PITCH_TYP)
    CP 4
    JR NZ, .wt_r
    ; Hanging Meatball right down the heart!
    LD A, 120
    LD (P_TX), A
    LD A, 110
    LD (P_TY), A
    LD A, 5                 ; smooth juicy 1.25 depth/frame (~46 frames to sweet spot!)
    LD (P_SPD), A
    JR .wt_go
.wt_r:
    CALL NEXT_RNG
    AND 15
    ADD A, 112              ; 112..127 (tight hittable zone!)
    LD (P_TX), A
    CALL NEXT_RNG
    AND 15
    ADD A, 102              ; 102..117
    LD (P_TY), A
    LD A, (G_PITCH_TYP)
    OR A
    JR NZ, .ws1
    LD A, 7                 ; 151 KM/H Fastball (1.75 depth/frame!)
    JR .wss
.ws1: CP 1
    JR NZ, .ws2
    LD A, 6                 ; 136 KM/H Forkball Drop!
    JR .wss
.ws2: CP 2
    JR NZ, .ws3
    LD A, 5                 ; 122 KM/H Curveball!
    JR .wss
.ws3:
    LD A, 6                 ; 134 KM/H Slider!
.wss:
    LD (P_SPD), A
.wt_go:
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_JUMBOTRON
    CALL RENDER_LOWER_PANELS
    RET

; --- State 1: 3D PITCH FLIGHT (P_DEPTH: 0 -> 66) ---
ST_PITCH_3D:
    ; Advance P_DEPTH by P_SPD/4
    LD A, (P_SUB_D)
    LD HL, P_SPD
    ADD A, (HL)
    LD B, A
    AND 3
    LD (P_SUB_D), A
    LD A, B
    SRL A
    SRL A
    LD HL, P_DEPTH
    ADD A, (HL)
    LD (HL), A

    ; Project 3D (Mound 120,62 -> Target P_TX,P_TY) linearly with depth/64 + Pitch-Type 2D Break!
    ; X = 120 + ((P_TX - 120) * P_DEPTH) / 64
    LD A, (P_TX)
    SUB 120
    LD B, A                 ; signed dx (-16..+16)
    LD A, (P_DEPTH)
    CALL MUL_SIGNED_BY_DEPTH64
    ADD A, 120
    LD C, A                 ; base projected X

    ; Add late horizontal Curve (+8) / Slider (-8) break when P_DEPTH >= 32!
    LD A, (P_DEPTH)
    CP 32
    JR C, .px_ok
    SUB 32
    SRL A
    SRL A                   ; 0..8 px late break!
    LD B, A
    LD A, (G_PITCH_TYP)
    CP 2                    ; Curveball breaks RIGHT
    JR NZ, .px_sl
    LD A, C
    ADD A, B
    LD C, A
    JR .px_ok
.px_sl:
    CP 3                    ; Slider slices LEFT
    JR NZ, .px_ok
    LD A, C
    SUB B
    LD C, A
.px_ok:
    LD A, C
    LD (B_X), A

    ; Y = 62 + ((P_TY - 62) * P_DEPTH) / 64 + Parabolic Arc / Forkball Late Drop!
    LD A, (P_TY)
    SUB 62                  ; positive dy (~40..56)
    LD B, A
    LD A, (P_DEPTH)
    CALL MUL_SIGNED_BY_DEPTH64
    ADD A, 62
    LD C, A
    ; Forkball drops +10px late when P_DEPTH >= 36; Curveball arcs up slightly at mid-flight!
    LD A, (G_PITCH_TYP)
    CP 1
    JR NZ, .py_cv
    LD A, (P_DEPTH)
    CP 36
    JR C, .py_ok
    SUB 36
    SRL A
    SRL A
    ADD A, C
    LD C, A
    JR .py_ok
.py_cv:
    CP 2
    JR NZ, .py_ok
    LD A, (P_DEPTH)
    CP 40
    JR NC, .py_ok
    ; Gentle rainbow rise -4px at mid-flight
    LD A, C
    SUB 4
    LD C, A
.py_ok:
    LD A, C
    LD (B_Y), A

    ; Check Swing Trigger ([SPACE] or [Z] edge)
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .p_chk_pass
    LD A, C
    OR A
    JR NZ, .p_chk_pass
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .p_chk_pass

    ; SWING!! Trigger Giant 32x48 BG Slugger Swing Pose!
    LD A, 18
    LD (G_SWING_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_DERBY_CONTACT
    RET C

.p_chk_pass:
    LD A, (P_DEPTH)
    CP 66
    RET C
    ; Missed / Taken Pitch -> STRIKE!
    XOR A
    LD (G_STREAK), A
    LD (G_LAST_DIST), A
    LD A, 1                 ; STRIKE!!
    LD (G_RES_TYPE), A
    LD A, 2
    CALL PLAY_SFX
    JP ENTER_RESULT_HOLD

; Signed 8-bit B * unsigned A (0..66) >> 6 -> signed result in A
MUL_SIGNED_BY_DEPTH64:
    LD E, A                 ; E = depth (0..66)
    LD A, B
    OR A
    RET Z
    LD D, 0                 ; sign flag
    BIT 7, A
    JR Z, .mp
    NEG
    LD D, 1
.mp:
    ; Compute HL = A * E (A <= 64, E <= 66 -> fits in 16 bits cleanly!)
    LD HL, 0
    LD B, A
    LD A, E
    LD E, A
    LD A, D
    PUSH AF
    LD D, 0
.ml: ADD HL, DE
    DJNZ .ml
    ; Divide HL by 64 (shift right 6: H<<2 | L>>6)
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP BC                  ; B = sign flag
    BIT 0, B
    RET Z
    NEG
    RET

; ============================================================================
; 2D Sweet-Spot & Timing Contact Evaluator -> 3D Soaring Launch!!
; ============================================================================
CHECK_DERBY_CONTACT:
    ; Timing window: P_DEPTH in 46..64 (Sweet spot = 56!)
    LD A, (P_DEPTH)
    CP 46
    JP C, .dc_miss
    CP 65
    JP NC, .dc_miss
    SUB 56
    LD (TMP_2), A           ; signed timing offset (-10..+8): early=pull left, late=push right!
    JR NC, .dt_p
    NEG
.dt_p:
    LD (TMP_0), A           ; |dt| (0..10)

    ; 2D Meet Error: |M_X - B_X| and |M_Y - B_Y|
    LD A, (B_X)
    LD HL, M_X
    SUB (HL)
    JR NC, .dx_p
    NEG
.dx_p:
    CP 14
    JP NC, .dc_miss
    LD B, A                 ; |dx| (0..13)

    LD A, (B_Y)
    LD HL, M_Y
    SUB (HL)
    JR NC, .dy_p
    NEG
.dy_p:
    CP 14
    JP NC, .dc_miss
    ADD A, B                ; total 2D radial error (0..26)
    LD HL, TMP_0
    ADD A, (HL)             ; total combined error = |dx| + |dy| + |dt| (0..36)
    LD (TMP_1), A

    ; Save Crack Starburst position!
    LD A, (B_X)
    LD (B_CRACK_X), A
    LD A, (B_Y)
    LD (B_CRACK_Y), A
    LD A, 10
    LD (G_CRACK_TMR), A
    LD A, 4
    LD (G_HITSTOP), A       ; 4-frame visceral arcade Hit-Stop!!

    ; Launch direction X = signed timing * 2
    LD A, (TMP_2)
    ADD A, A
    LD (B_VX), A

    ; Evaluate Distance (Meters!) & HR Tier!
    LD A, (TMP_1)
    CP 22
    JR NC, .dc_foul
    CP 15
    JR NC, .dc_short
    ; HOME RUN!! Compute exact distance = 152 - error * 3 (range: 110M..152M!!)
    LD B, A
    ADD A, A
    ADD A, B                ; error * 3 (0..42)
    LD B, A
    LD A, 152
    SUB B
    LD (G_LAST_DIST), A
    ; Update Max Distance!
    LD HL, G_MAX_DIST
    CP (HL)
    JR C, .no_mx
    LD (HL), A
.no_mx:
    LD A, 1
    LD (G_IS_HR), A
    LD HL, G_HR_CNT
    INC (HL)
    LD HL, G_STREAK
    INC (HL)
    ; Score = distance + streak * 50!
    LD A, (G_LAST_DIST)
    CALL ADD_SCORE_A
    LD A, (G_STREAK)
    DEC A
    JR Z, .no_st
    LD B, A
.st_lp:
    PUSH BC
    LD A, 50
    CALL ADD_SCORE_A
    POP BC
    DJNZ .st_lp
.no_st:
    LD A, (G_LAST_DIST)
    CP 135
    LD A, 4                 ; HOME RUN!!
    JR C, .set_hr_t
    LD A, 5                 ; MONSTER BLAST!!
.set_hr_t:
    LD (G_RES_TYPE), A
    LD A, $EC               ; High soaring velocity Y (-20/4 = -5 px/f -> rockets straight into Night Sky!!)
    LD (B_VY), A
    JR .dc_launch

.dc_short:
    ; Warning track flyout (86M..99M)!
    LD B, A
    LD A, 114
    SUB B
    LD (G_LAST_DIST), A
    XOR A
    LD (G_IS_HR), A
    LD (G_STREAK), A
    LD A, 3                 ; SHORT / WALL!
    LD (G_RES_TYPE), A
    LD A, $F4               ; lower trajectory -> hits Outfield Wall!
    LD (B_VY), A
    JR .dc_launch

.dc_foul:
    XOR A
    LD (G_IS_HR), A
    LD (G_STREAK), A
    LD (G_LAST_DIST), A
    LD A, 2                 ; FOUL BALL!
    LD (G_RES_TYPE), A
    LD A, 18                ; slice sharp foul!
    LD (B_VX), A
    LD A, $F0
    LD (B_VY), A

.dc_launch:
    XOR A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_FLT_TMR), A
    LD A, 2                 ; Enter State 2: 3D SOARING BALL FLIGHT!!
    LD (G_STATE), A
    LD A, 1                 ; Explosive Bat CRACK!
    CALL PLAY_SFX
    SCF
    RET

.dc_miss:
    OR A
    RET

; --- State 2: 3D SOARING BALL ARC INTO NIGHT SKY + FIREWORKS!! ---
ST_HIT_FLIGHT:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, B_FLT_TMR
    INC (HL)

    ; Recede P_DEPTH from 56 -> 0 so the ball SHRINKS in true 3D perspective (10x10 -> 2x2)!!
    LD A, (P_DEPTH)
    CP 2
    JR C, .hf_d0
    SUB 2
    LD (P_DEPTH), A
.hf_d0:
    ; Move B_X += B_VX/4
    LD A, (B_SUB_X)
    LD HL, B_VX
    ADD A, (HL)
    LD B, A
    AND 3
    LD (B_SUB_X), A
    LD A, B
    SRA A
    SRA A
    LD HL, B_X
    ADD A, (HL)
    LD (HL), A

    ; Move B_Y += B_VY/4 (parabolic arc with gentle gravity!)
    LD A, (B_SUB_Y)
    LD HL, B_VY
    ADD A, (HL)
    LD B, A
    AND 3
    LD (B_SUB_Y), A
    LD A, B
    SRA A
    SRA A
    LD HL, B_Y
    ADD A, (HL)
    LD (HL), A

    ; Gentle gravity pull on B_VY every 4 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .hf_chk
    LD HL, B_VY
    INC (HL)

.hf_chk:
    ; Did a Home Run soar over the Outfield Wall into the Night Sky (B_Y <= 36)?
    LD A, (G_IS_HR)
    OR A
    JR Z, .hf_nonhr
    LD A, (B_Y)
    CP 36
    JR C, .hf_boom
    LD A, (B_FLT_TMR)
    CP 30
    RET C
.hf_boom:
    ; IGNITE NIGHT SKY STADIUM FIREWORKS + JUMBOTRON CELEBRATION!!
    LD A, 64
    LD (G_FW_TMR), A
    LD A, 4                 ; Triumphant PSG HR Fanfare!
    CALL PLAY_SFX
    JP ENTER_RESULT_HOLD

.hf_nonhr:
    LD A, (B_FLT_TMR)
    CP 24
    RET C
    LD A, 2
    CALL PLAY_SFX
    JP ENTER_RESULT_HOLD

ENTER_RESULT_HOLD:
    LD A, 3
    LD (G_STATE), A
    LD A, 68
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    CALL RENDER_JUMBOTRON
    CALL RENDER_LOWER_PANELS
    RET

ST_RESULT_HOLD:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    ; Advance to next pitch (1..10) or Derby Complete!
    LD A, (G_BALL_NUM)
    CP 10
    JR NC, .derby_end
    INC A
    LD (G_BALL_NUM), A
    JP HRD_PREPARE_PITCH

.derby_end:
    LD A, 4
    LD (G_STATE), A
    LD A, 6                 ; DERBY OVER!
    LD (G_RES_TYPE), A
    LD A, 64
    LD (G_FW_TMR), A
    LD A, 4
    CALL PLAY_SFX
    CALL RENDER_JUMBOTRON
    CALL RENDER_LOWER_PANELS
    RET

ADD_SCORE_A:
    LD HL, G_PTS_LO
    ADD A, (HL)
    LD (HL), A
    RET NC
    INC HL
    INC (HL)
    RET

; ============================================================================
; GIANT 32x48 BG SLUGGER ANIMATOR (Zero Sprites! Swaps Ready <-> Explosive Swing in VRAM!)
; ============================================================================
HRD_SYNC_SLUGGER_BG:
    LD A, (G_SWING_TMR)
    OR A
    LD B, 0
    JR Z, .ss1
    LD B, 1
.ss1:
    LD A, (G_SLUG_BG)
    CP B
    RET Z
    LD A, B
    LD (G_SLUG_BG), A
    OR A
    JR NZ, .ss_sw
    LD C, 72                ; Ready Upper (Bank 1 tiles 72..87)
    LD D, 24                ; Ready Lower (Bank 2 tiles 24..31)
    JR .ss_go
.ss_sw:
    LD C, 88                ; Swing Upper (Bank 1 tiles 88..103)
    LD D, 32                ; Swing Lower (Bank 2 tiles 32..39)
.ss_go:
    PUSH DE                 ; Preserve D (Lower Half Bank 2 base tile 24 or 32) across PNT_ROW_HL!
    ; Stamp 4x4 Upper Half at Rows 12..15, cols 5..8
    LD B, 12
.su_r:
    PUSH BC
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 5
    ADD HL, DE
    POP BC
    LD A, C
    PUSH BC
    LD B, 4
    CALL FILL_SEQ_N
    POP BC
    LD C, A
    INC B
    LD A, B
    CP 16
    JR C, .su_r
    ; Stamp 4x2 Lower Half at Rows 16..17, cols 5..8
    POP DE
    LD A, D
    LD HL, RAM_PNT + 16*32 + 5
    LD B, 4
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 17*32 + 5
    LD B, 4
    CALL FILL_SEQ_N

    ; Blit Rows 12..17 cleanly to VRAM PNT!
    DI
    LD HL, RAM_PNT + 12*32
    LD DE, VRAM_PNT + 12*32
    LD BC, 192
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; FULL NIGHT STADIUM PANORAMA RENDERER (3 Bank-Split Zones = 256x192!)
; ============================================================================
RENDER_NIGHT_STADIUM:
    ; Row 0: Slim-Font Stadium Header (Bank 0 224..255)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Rows 1..4: Midnight Starry Night Sky + Twin Floodlight Towers + Live Centerfield Jumbotron!
    LD B, 1
.sky_r:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.sky_c:
    ; Alternating stars
    LD A, C
    ADD A, B
    AND 7
    CP 1
    LD A, 2
    JR Z, .sks
    CP 5
    LD A, 3
    JR Z, .sks
    LD A, 1
.sks:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .sky_c
    INC B
    LD A, B
    CP 5
    JR C, .sky_r

    ; Skyline roof trim on Row 4
    LD HL, RAM_PNT + 4*32
    LD DE, RAM_PNT + 4*32 + 1
    LD BC, 31
    LD (HL), 26
    LDIR

    ; Twin Glowing Floodlight Towers: Left (cols 2..3, Rows 1..4) & Right (cols 28..29, Rows 1..4)
    LD A, 4
    LD (RAM_PNT + 1*32 + 2), A
    LD (RAM_PNT + 1*32 + 28), A
    LD A, 5
    LD (RAM_PNT + 1*32 + 3), A
    LD (RAM_PNT + 1*32 + 29), A
    LD B, 2
.flp:
    LD A, B
    CALL PNT_ROW_HL
    PUSH HL
    LD DE, 2
    ADD HL, DE
    LD (HL), 6
    INC HL
    LD (HL), 7
    POP HL
    LD DE, 28
    ADD HL, DE
    LD (HL), 6
    INC HL
    LD (HL), 7
    INC B
    LD A, B
    CP 5
    JR C, .flp

    ; HUGE LIVE CENTERFIELD JUMBOTRON (Rows 1..4, cols 10..21 — slim-font rows 2..3 = tiles 128..147!)
    LD HL, RAM_PNT + 1*32 + 10
    LD (HL), 8
    INC HL
    LD B, 10
.jt: LD (HL), 9
    INC HL
    DJNZ .jt
    LD (HL), 10

    LD HL, RAM_PNT + 2*32 + 10
    LD (HL), 11
    INC HL
    LD A, 128
    LD B, 10
    CALL FILL_SEQ_N
    LD (HL), 12

    LD HL, RAM_PNT + 3*32 + 10
    LD (HL), 11
    INC HL
    LD A, 138
    LD B, 10
    CALL FILL_SEQ_N
    LD (HL), 12

    LD HL, RAM_PNT + 4*32 + 10
    LD (HL), 13
    INC HL
    LD B, 10
.jb: LD (HL), 14
    INC HL
    DJNZ .jb
    LD (HL), 15

    ; Row 5: Upper-Deck Night Crowd Bleachers!
    LD HL, RAM_PNT + 5*32
    LD B, 32
.ncr:
    LD A, B
    AND 1
    ADD A, 16
    LD (HL), A
    INC HL
    DJNZ .ncr

    ; Rows 6..7: Deep-Green Padded Outfield Wall (100M / 122M / 100M) + Dark Batter's Eye + Warning Track!
    LD HL, RAM_PNT + 6*32
    LD DE, RAM_PNT + 6*32 + 1
    LD BC, 31
    LD (HL), 18
    LDIR
    LD HL, RAM_PNT + 7*32
    LD DE, RAM_PNT + 7*32 + 1
    LD BC, 31
    LD (HL), 19
    LDIR
    ; Center Batter's Eye (cols 12..19)
    LD HL, RAM_PNT + 6*32 + 12
    LD B, 8
.be6: LD (HL), 20
    INC HL
    DJNZ .be6
    LD HL, RAM_PNT + 7*32 + 12
    LD B, 8
.be7: LD (HL), 21
    INC HL
    DJNZ .be7
    ; Distance markers: 100M (cols 3..6), 122M (cols 14..17), 100M (cols 25..28)
    LD A, 22
    LD (RAM_PNT + 6*32 + 3), A
    LD (RAM_PNT + 6*32 + 14), A
    LD (RAM_PNT + 6*32 + 25), A
    LD A, 23
    LD (RAM_PNT + 6*32 + 4), A
    LD (RAM_PNT + 6*32 + 5), A
    LD (RAM_PNT + 6*32 + 26), A
    LD (RAM_PNT + 6*32 + 27), A
    LD A, 24
    LD (RAM_PNT + 6*32 + 15), A
    LD (RAM_PNT + 6*32 + 16), A
    LD A, 25
    LD (RAM_PNT + 6*32 + 6), A
    LD (RAM_PNT + 6*32 + 17), A
    LD (RAM_PNT + 6*32 + 28), A

    ; Rows 8..14: Clean Mowed Two-Tone Emerald Turf (Bank 1 tiles 1 & 2!)
    LD B, 8
.gr:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.gc:
    LD A, C
    AND 2
    LD A, 1
    JR Z, .gs
    LD A, 2
.gs: LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .gc
    INC B
    LD A, B
    CP 15
    JR C, .gr

    ; Smooth Baked 64x24 Elliptical 3D Mound (Rows 8..10, cols 12..19, Bank 1 tiles 16..39!)
    LD A, 16
    LD B, 8
.mdr:
    PUSH AF
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 12
    ADD HL, DE
    POP AF
    PUSH BC
    LD B, 8
    CALL FILL_SEQ_N
    POP BC
    INC B
    LD C, A
    LD A, B
    CP 11
    LD A, C
    JR C, .mdr

    ; 3D Transparent Strike-Zone Frame on Turf (Rows 12..14, cols 13..18)!
    LD A, 4
    LD (RAM_PNT + 12*32 + 13), A
    LD A, 5
    LD (RAM_PNT + 12*32 + 14), A
    LD (RAM_PNT + 12*32 + 15), A
    LD A, 6
    LD (RAM_PNT + 12*32 + 16), A
    LD (RAM_PNT + 12*32 + 17), A
    LD A, 7
    LD (RAM_PNT + 12*32 + 18), A
    ; Vertical edges & subtle 3x3 zone inner dots on Rows 13..14
    LD B, 13
.szv:
    LD A, B
    CALL PNT_ROW_HL
    PUSH HL
    LD DE, 13
    ADD HL, DE
    LD (HL), 8
    INC HL
    LD (HL), 10
    INC HL
    INC HL
    LD (HL), 11
    INC HL
    INC HL
    LD (HL), 9
    POP HL
    INC B
    LD A, B
    CP 15
    JR C, .szv

    ; Row 15: Smooth Baked Curved Grass-to-Dirt Arc (Bank 1 tiles 40..71)!
    LD HL, RAM_PNT + 15*32
    LD A, 40
    LD B, 32
    CALL FILL_SEQ_N

    ; Rows 16..23: Clean Solid Warm Ochre Home Dirt (Bank 2 tile 1)
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 8*32 - 1
    LD (HL), 1
    LDIR

    ; Strike-Zone Bottom Edge on Dirt (Row 16, cols 13..18)
    LD A, 10
    LD (RAM_PNT + 16*32 + 13), A
    LD A, 11
    LD (RAM_PNT + 16*32 + 14), A
    LD (RAM_PNT + 16*32 + 15), A
    LD (RAM_PNT + 16*32 + 16), A
    LD (RAM_PNT + 16*32 + 17), A
    LD A, 12
    LD (RAM_PNT + 16*32 + 18), A

    ; 32x16 3D Beveled Home Plate (Rows 19..20, cols 14..17, Bank 2 tiles 16..23)
    LD HL, RAM_PNT + 19*32 + 14
    LD A, 16
    LD B, 4
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32 + 14
    LD A, 20
    LD B, 4
    CALL FILL_SEQ_N

    ; Lower-Left (cols 0..7) & Lower-Right (cols 24..31) Framed Telemetry HUD Panels (Rows 19..23)!
    LD HL, RAM_PNT + 19*32 + 0
    CALL PUT_F_TOP8
    LD HL, RAM_PNT + 19*32 + 24
    CALL PUT_F_TOP8
    LD HL, RAM_PNT + 23*32 + 0
    CALL PUT_F_BOT8
    LD HL, RAM_PNT + 23*32 + 24
    CALL PUT_F_BOT8
    LD HL, RAM_PNT + 20*32 + 0
    LD A, 128
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 21*32 + 0
    LD A, 134
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 22*32 + 0
    LD A, 140
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 20*32 + 24
    LD A, 146
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 21*32 + 24
    LD A, 152
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 22*32 + 24
    LD A, 158
    CALL PUT_SLIM6

    ; Full initial PNT blit + sync Giant BG Slugger Ready Pose!
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    CALL HRD_SYNC_SLUGGER_BG
    RET

PUT_F_TOP8:
    LD (HL), 2
    INC HL
    LD B, 6
.p1: LD (HL), 3
    INC HL
    DJNZ .p1
    LD (HL), 4
    RET
PUT_F_BOT8:
    LD (HL), 7
    INC HL
    LD B, 6
.p2: LD (HL), 8
    INC HL
    DJNZ .p2
    LD (HL), 9
    RET
PUT_SLIM6:
    LD (HL), 5
    INC HL
    LD B, 6
    CALL FILL_SEQ_N
    LD (HL), 6
    RET

; ============================================================================
; Top Scoreboard + Live Centerfield Jumbotron + Lower Telemetry Panels
; ============================================================================
RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_HRD
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_BALL
    CALL APP_STR_DE
    LD A, (G_BALL_NUM)
    CALL APP_DEC2_DE
    LD HL, STR_SL10
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 60
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_HR
    CALL APP_STR_DE
    LD A, (G_HR_CNT)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 118
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_MAX
    CALL APP_STR_DE
    LD A, (G_MAX_DIST)
    CALL APP_DEC3_DE
    LD A, 'M'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 162
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_PT
    CALL APP_STR_DE
    LD HL, (G_PTS_LO)
    CALL APP_DEC4_HL_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 214
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 7)*8
    LD BC, 7*8
    LD A, $F1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 14)*8
    LD BC, 6*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 20)*8
    LD BC, 6*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 26)*8
    LD BC, 6*8
    LD A, $B1
    CALL VDP_FILLVM
    EI
    RET

; Live Centerfield Jumbotron (Bank 0 tiles 128..137 Row 2, 138..147 Row 3 — 80px wide!)
RENDER_JUMBOTRON:
    ; Row 2 Line 1
    CALL SLIM_CLEAR_ROW
    LD A, (G_RES_TYPE)
    OR A
    JR NZ, .j_res
    ; Ready / Pitching -> Show Pitch Type or READY!
    LD A, (G_STATE)
    OR A
    JR NZ, .j_pt
    LD HL, STR_J_RDY
    LD C, $31
    JR .j_u1
.j_pt:
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, J_PT_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD C, $71
    JR .j_u1
.j_res:
    CP 1
    JR NZ, .jr2
    LD HL, STR_J_STR
    LD C, $91
    JR .j_u1
.jr2: CP 2
    JR NZ, .jr3
    LD HL, STR_J_FOUL
    LD C, $E1
    JR .j_u1
.jr3: CP 3
    JR NZ, .jr4
    LD HL, STR_J_SHORT
    LD C, $91
    JR .j_u1
.jr4: CP 4
    JR NZ, .jr5
    LD HL, STR_J_HR
    LD C, $B1
    JR .j_u1
.jr5: CP 5
    JR NZ, .jr6
    LD HL, STR_J_MON
    LD C, $B1
    JR .j_u1
.jr6:
    LD HL, STR_J_OVER
    LD C, $31
.j_u1:
    PUSH BC
    LD B, 10
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 128*8
    LD A, C
    LD BC, 80
    CALL SLIM_UPLOAD_N

    ; Row 3 Line 2 (Distance / Speed / Rank!)
    CALL SLIM_CLEAR_ROW
    LD A, (G_RES_TYPE)
    CP 6
    JR Z, .j2_ov
    CP 3
    JR NC, .j2_dist
    ; Show Speed or Ready hint
    LD A, (G_STATE)
    OR A
    JR Z, .j2_hint
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, J_SPD_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD C, $F1
    JR .j_u2
.j2_hint:
    LD HL, STR_J_AIM
    LD C, $F1
    JR .j_u2
.j2_dist:
    LD DE, RAM_STR_BUF
    LD HL, STR_DIST_P
    CALL APP_STR_DE
    LD A, (G_LAST_DIST)
    CALL APP_DEC3_DE
    LD HL, STR_DIST_M
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD C, $71
    JR .j_u2
.j2_ov:
    LD DE, RAM_STR_BUF
    LD HL, STR_FINAL_HR
    CALL APP_STR_DE
    LD A, (G_HR_CNT)
    CALL APP_DEC2_DE
    LD HL, STR_FINAL_GO
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD C, $B1
.j_u2:
    PUSH BC
    LD B, 8
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 138*8
    LD A, C
    LD BC, 80
    CALL SLIM_UPLOAD_N
    RET

; Lower-Left (Pitch/Speed/Streak) & Lower-Right (Last Dist/Rank/Controls) Framed Panels!
RENDER_LOWER_PANELS:
    ; L0 (128..133): Pitch Type
    CALL SLIM_CLEAR_ROW
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, J_PT_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD BC, 48
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; L1 (134..139): Speed
    CALL SLIM_CLEAR_ROW
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, J_SPD_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 134*8
    LD BC, 48
    LD A, $F1
    CALL SLIM_UPLOAD_N

    ; L2 (140..145): STREAK xN
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_STRK
    CALL APP_STR_DE
    LD A, (G_STREAK)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 140*8
    LD BC, 48
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; R0 (146..151): LAST:XXXM
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_LAST
    CALL APP_STR_DE
    LD A, (G_LAST_DIST)
    CALL APP_DEC3_DE
    LD A, 'M'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 146*8
    LD BC, 48
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; R1 (152..157): AIM [ARROWS]
    CALL SLIM_CLEAR_ROW
    LD HL, STR_CTRL1
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 152*8
    LD BC, 48
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; R2 (158..163): [SPC]SWING
    CALL SLIM_CLEAR_ROW
    LD HL, STR_CTRL2
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 158*8
    LD BC, 48
    LD A, $31
    CALL SLIM_UPLOAD_N
    RET

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (STRICTLY <= 4 SPRITES/SCANLINE!)
; ============================================================================
HRD_BUILD_SAT:
    LD HL, RAM_SAT_BUF

    ; 1) 5-STAGE 3D ZOOMING BASEBALL (Priority #0!)
    LD A, (G_STATE)
    CP 1
    JR Z, .draw_ball
    CP 2
    JR NZ, .skip_ball
.draw_ball:
    ; Map P_DEPTH to Zoom Pattern: 0..14->72, 15..28->76, 29..42->80, 43..51->84, 52+->88+92(Red Seams!)
    LD A, (P_DEPTH)
    CP 52
    JR NC, .b_z4
    CP 43
    LD B, 84
    JR NC, .b_1l
    CP 29
    LD B, 80
    JR NC, .b_1l
    CP 15
    LD B, 76
    JR NC, .b_1l
    LD B, 72
.b_1l:
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $0F
    INC HL
    JR .skip_ball
.b_z4:
    ; HUGE 10x10 SEAMED IMPACT BASEBALL (Red Seams Top + Crisp White Sphere Base!)
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 92             ; Red Baseball Seams!
    INC HL
    LD (HL), $08            ; Vivid Red
    INC HL
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 88             ; 10x10 White Sphere!
    INC HL
    LD (HL), $0F
    INC HL

.skip_ball:
    ; 2) BAT-CRACK STARBURST SPARK (when G_CRACK_TMR > 0!)
    LD A, (G_CRACK_TMR)
    OR A
    JR Z, .no_cr
    LD A, (B_CRACK_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_CRACK_X)
    LD (HL), A
    INC HL
    LD (HL), 100            ; Impact Starburst!
    INC HL
    LD A, (V_FRAME)
    AND 2
    LD A, $0B               ; Flash Gold / White!
    JR Z, .crc
    LD A, $0F
.crc: LD (HL), A
    INC HL
.no_cr:

    ; 3) 2D SWEET-SPOT MEET RETICLE (visible during Ready & Pitch!)
    LD A, (G_STATE)
    CP 2
    JR NC, .no_mt
    LD A, (M_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (M_X)
    LD (HL), A
    INC HL
    LD (HL), 96             ; 16x16 Meet Reticle!
    INC HL
    LD A, (G_SWING_TMR)
    OR A
    LD A, $07               ; Cyan while aiming
    JR Z, .mtc
    LD A, $0B               ; Gold flash on swing!
.mtc: LD (HL), A
    INC HL
.no_mt:

    ; 4) EXTENDED WHITE BAT SWOOSH (sweeps from Slugger hands into Strike Zone! Ball+Crack+Bat <= 4/line!)
    LD A, (G_SWING_TMR)
    CP 10
    JR C, .no_bs
    LD A, (M_Y)
    DEC A
    LD (HL), A
    INC HL
    LD (HL), 78             ; Sweeps cleanly from Slugger's outstretched hands into the Strike Zone!
    INC HL
    LD (HL), 116
    INC HL
    LD (HL), $0F
    INC HL
.no_bs:

    ; 5) MOUND 16x24 LAYERED PITCHER (Y=52 Top, Y=68 Bot, X=120 -> 3 sprites/scanline!)
    LD A, (G_PIT_POSE)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A                ; pose * 24
    LD B, A
    LD E, 120
    LD C, $08               ; Classic Red Team Pitcher!
    LD D, 51
    CALL EMIT_3L_16
    LD D, 67
    CALL EMIT_3L_16

    ; 6) NIGHT SKY MULTI-COLOR STADIUM FIREWORKS (when G_FW_TMR > 0! Staggered Y in Night Sky y=10..34 -> <=4/line!)
    LD A, (G_FW_TMR)
    OR A
    JR Z, .sat_end
    LD A, (V_FRAME)
    AND 4
    LD B, 104               ; FW_A star
    JR Z, .fwp
    LD B, 108               ; FW_B expanded radial burst!
.fwp:
    ; Burst 1: Left Sky (44, 14) Gold
    LD (HL), 13
    INC HL
    LD (HL), 44
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $0B
    INC HL
    ; Burst 2: Mid-Left Sky (66, 26) Cyan
    LD (HL), 25
    INC HL
    LD (HL), 66
    INC HL
    LD A, B
    XOR 12                  ; alternate phase (104 <-> 108)
    LD (HL), A
    INC HL
    LD (HL), $07
    INC HL
    ; Burst 3: Mid-Right Sky (178, 16) Bright Red
    LD (HL), 15
    INC HL
    LD (HL), 178
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $09
    INC HL
    ; Burst 4: Right Sky (202, 28) Pure White
    LD (HL), 27
    INC HL
    LD (HL), 202
    INC HL
    LD A, B
    XOR 12
    LD (HL), A
    INC HL
    LD (HL), $0F
    INC HL

.sat_end:
    LD (HL), $D0
    RET

EMIT_3L_16:
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $01
    INC HL
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD A, B
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD A, B
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), $0F
    INC HL
    LD A, B
    ADD A, 12
    LD B, A
    RET

HRD_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 64
    OTIR
    RET

; ============================================================================
; Shared Helpers (Slim Font, Decimal Formatters, Input, PSG, RNG, VDP)
; ============================================================================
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

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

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
.sp1: CP 64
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
.shl: SRL H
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
.a2: CP 10
    JR C, .a2o
    SUB 10
    INC B
    JR .a2
.a2o: ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_DE:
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
    JR APP_DEC2_DE

APP_DEC4_HL_DE:
    PUSH DE
    LD DE, 1000
    CALL .sub16
    POP DE
    LD (DE), A
    INC DE
    PUSH DE
    LD DE, 100
    CALL .sub16
    POP DE
    LD (DE), A
    INC DE
    PUSH DE
    LD DE, 10
    CALL .sub16
    POP DE
    LD (DE), A
    INC DE
    LD A, L
    ADD A, '0'
    LD (DE), A
    INC DE
    RET
.sub16:
    LD B, '0'
.slp:
    OR A
    SBC HL, DE
    JR C, .sdn
    INC B
    JR .slp
.sdn:
    ADD HL, DE
    LD A, B
    RET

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
.nr: BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd: BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu: BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl: BIT 0, B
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
    BIT 3, A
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

HRD_PSG_UPDATE:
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
    LD A, 6
    LD E, 10
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 10
    LD E, 14
    CALL PSG_OUT
    RET
.s3:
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
    LD A, (SFX_TMR)
    CP 18
    JR NC, .v1
    CP 12
    JR NC, .v2
    CP 6
    JR NC, .v3
    LD E, $18
    JR .vg
.v3: LD E, $20
    JR .vg
.v2: LD E, $2A
    JR .vg
.v1: LD E, $34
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
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 6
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
.stl: LD A, 24
    LD (SFX_TMR), A
    RET
.stw: LD A, 2
    LD (SFX_TMR), A
    RET

NEXT_RNG:
    LD A, (V_RNG)
    OR A
    JR NZ, .r1
    LD A, $A7
.r1: SRL A
    JR NC, .r2
    XOR $B8
.r2: LD (V_RNG), A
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
.de: LD A, C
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
.lp: LD A, (HL)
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
.lp: LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

J_PT_TBL:
    DW STR_PT0, STR_PT1, STR_PT2, STR_PT3, STR_PT4
J_SPD_TBL:
    DW STR_SP0, STR_SP1, STR_SP2, STR_SP3, STR_SP4

STR_HRD:       DB "HR DERBY", 0
STR_BALL:      DB "B:", 0
STR_SL10:      DB "/10", 0
STR_HR:        DB "HR:", 0
STR_MAX:       DB "MAX:", 0
STR_PT:        DB "P:", 0

STR_PT0:       DB "FASTBALL", 0
STR_PT1:       DB "FORKBALL", 0
STR_PT2:       DB "CURVE", 0
STR_PT3:       DB "SLIDER", 0
STR_PT4:       DB "MEATBALL", 0

STR_SP0:       DB "151 KM/H", 0
STR_SP1:       DB "136 KM/H", 0
STR_SP2:       DB "122 KM/H", 0
STR_SP3:       DB "134 KM/H", 0
STR_SP4:       DB "118 KM/H", 0

STR_J_RDY:     DB "GET READY!", 0
STR_J_AIM:     DB "AIM + [SPC]", 0
STR_J_STR:     DB "STRIKE!!", 0
STR_J_FOUL:    DB "FOUL BALL!", 0
STR_J_SHORT:   DB "WALL HIT!!", 0
STR_J_HR:      DB "HOME RUN!!", 0
STR_J_MON:     DB "MONSTER HR!", 0
STR_J_OVER:    DB "DERBY OVER!", 0
STR_DIST_P:    DB "DIST: ", 0
STR_DIST_M:    DB "M!!", 0
STR_FINAL_HR:  DB "TOTAL ", 0
STR_FINAL_GO:  DB " HR!", 0

STR_STRK:      DB "FIRE:X", 0
STR_LAST:      DB "HIT:", 0
STR_CTRL1:     DB "2D AIM", 0
STR_CTRL2:     DB "[SPC]HIT", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/hr_derby_assets/hrd_sgt.bin"
    ORG $6800
DATA_B0_PGT:
    INCBIN "build/hr_derby_assets/hrd_b0_pgt.bin"
DATA_B0_PCT:
    INCBIN "build/hr_derby_assets/hrd_b0_pct.bin"
DATA_B1_PGT:
    INCBIN "build/hr_derby_assets/hrd_b1_pgt.bin"
DATA_B1_PCT:
    INCBIN "build/hr_derby_assets/hrd_b1_pct.bin"
DATA_B2_PGT:
    INCBIN "build/hr_derby_assets/hrd_b2_pgt.bin"
DATA_B2_PCT:
    INCBIN "build/hr_derby_assets/hrd_b2_pct.bin"
"""

def build_hr_derby():
    src = make_hr_derby_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_hr_derby.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_hr_derby.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_hr_derby.rom (HOME RUN DERBY): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_hr_derby()
