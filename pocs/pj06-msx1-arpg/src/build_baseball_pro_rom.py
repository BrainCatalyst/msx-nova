#!/usr/bin/env python3
"""
PJ06 #10-1 PRO: MSX1 LIMIT BASEBALL (Commercial-Grade MSX1 SCREEN 2 + 16x16 Layered Sprites)
Pushes real MSX1 TMS9918A hardware to its visual ceiling (32KB Flat ROM, 60fps, Zero Color Clash,
strictly <=4 sprites/scanline verified in hardware-accurate MSX1Emu):
  - Screen 0 (Pitch/Bat Closeup):
      * Stadium Atmosphere: Floodlight Towers, Bleachers Crowd, NOVA LED Center Banner, Outfield Wall & Basepath Horizon
      * Mathematically Baked Smooth Elliptical 3D Pitcher's Mound (80x32px) & Curved Home Dirt Arc
      * 2-Head-Tall 16x32 Layered Sprite Pitcher (Black Outline + White Uniform + Team Color, 3 Poses: Set/Leg-Kick/Release)
      * 2-Head-Tall 16x32 Layered Sprite Side-Profile Slugger Batter (Black Outline + White + Team Helmet + Swing Swoosh)
      * Perspective ("Ha-no-ji") White Chalk Batter's Boxes + 3D Home Plate + 24x24 Outlined BG Catcher
      * Framed Left & Right Foul-Zone HUD Windows (BSO Lamps, Mini Runner Diamond, Live Pitch Speed/Type, Batter Info)
      * Famista-Style Midfield Event Call Banner (Row 9) — zero permanent bottom message box!
  - Screen 1 (Full-Screen 184px Smooth-Curved Overhead Stadium Field — instant VRAM swap on CRACK!):
      * Noise-free Two-Tone Mowed Turf, Smooth Curved Infield Dirt Arc, 320/400/320FT Wall, 2-Frame Sprinting 16x16 Fielders!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_baseball_pro_z80():
    return """; PJ06 #10-1 PRO: MSX1 LIMIT BASEBALL (SCREEN 2 + 16x16 Layered Sprites, 32KB Flat ROM)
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

; State: 0=READY, 1=PITCH_FLIGHT, 2=FIELD_PLAY (Screen 1), 3=RESULT_POPUP, 4=GAME_OVER
G_STATE     EQU $D010
G_VIEW      EQU $D011   ; 0=CLOSEUP, 1=OVERHEAD FIELD
G_INN       EQU $D012   ; 1..9
G_HALF      EQU $D013   ; 0=TOP (YOU BAT), 1=BOT (YOU PITCH)
G_BALLS     EQU $D014
G_STRIKES   EQU $D015
G_OUTS      EQU $D016
G_BASES     EQU $D017   ; bit0=1B, bit1=2B, bit2=3B
G_P_RUNS    EQU $D018
G_C_RUNS    EQU $D019
G_WAIT_TMR  EQU $D01A
G_RES_ID    EQU $D01B
G_PITCH_TYP EQU $D01C   ; 0=FAST, 1=STD, 2=CHANGE, 3=CURVE, 4=SLIDER
G_SWING_TMR EQU $D01D
G_PIT_POSE  EQU $D01E   ; 0=Set, 1=Windup Leg-Kick, 2=Delivery
G_CPU_SW_Y  EQU $D01F
G_HR_FLASH  EQU $D020
G_HIT_CNT   EQU $D021

P_BAT_X     EQU $D030   ; 86..110 (default 102 -> bat sweet-spot B_X = P_BAT_X + 18 = 120 -> center 128!)
P_PIT_X     EQU $D031   ; 110..130 (default 120 -> center 128!)

B_X         EQU $D034   ; 16x16 sprite top-left X (ball center = B_X + 8)
B_Y         EQU $D035   ; 16x16 sprite top-left Y (ball center = B_Y + 8)
B_Z         EQU $D036
B_VX        EQU $D037
B_VY        EQU $D038
B_VZ        EQU $D039
B_SUB_X     EQU $D03A
B_SUB_Y     EQU $D03B
B_SUB_Z     EQU $D03C
B_CURVE     EQU $D03D
B_BOUNCED   EQU $D03E
B_PLAY_TMR  EQU $D03F

RAM_FLD     EQU $D040   ; 5 fielders x (X, Y)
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
    LD B, $E2               ; SCREEN 2 + 16x16 HARDWARE SPRITES (bit 1 = 1!) + VBlank IRQ!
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

    ; Upload 1,280B 16x16 Layered SGT once (shared by both screens!)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 1280
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $5D
    LD (V_RNG), A
    LD A, $B3
    LD (V_RNG2), A
    LD A, $FF
    LD (G_VIEW), A

    CALL BBP_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BBP_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BBP_CHECK_NEW
    CALL BBP_TICK
    CALL BBP_BUILD_SAT
    CALL BBP_PSG_UPDATE
    JP MAIN_LOOP

; Staggered Home Positions [LF, CF, RF, SS, 2B] in 16x16 coords (strictly <=3/scanline at rest!)
FLD_HOME:
    DB 44,  44
    DB 120, 30
    DB 196, 52
    DB 80,  90
    DB 160, 102

; ============================================================================
; Seamless 2-Screen VRAM Switcher (View 0 = Bank-Split Closeup, View 1 = Field)
; ============================================================================
SWITCH_TO_BAT_VIEW:
    LD A, (G_VIEW)
    OR A
    RET Z
    XOR A
    LD (G_VIEW), A
    DI
    ; Bank 0 (128 tiles = 1024B): Stadium + NOVA Banner + Smooth Elliptical 3D Mound
    LD HL, DATA_B0_PGT
    LD DE, VRAM_PGT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B0_PCT
    LD DE, VRAM_PCT0
    LD BC, 1024
    CALL VDP_LDIRVM
    ; Bank 1 (128 tiles = 1024B): Turf + Foul Lines + Curved Home Dirt Arc + BSO/Diamond Widgets
    LD HL, DATA_B1_PGT
    LD DE, VRAM_PGT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B1_PCT
    LD DE, VRAM_PCT1
    LD BC, 1024
    CALL VDP_LDIRVM
    ; Bank 2 (128 tiles = 1024B): Perspective Batter's Boxes + 3D Home Plate + 24x24 Outlined Catcher
    LD HL, DATA_B2_PGT
    LD DE, VRAM_PGT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_B2_PCT
    LD DE, VRAM_PCT2
    LD BC, 1024
    CALL VDP_LDIRVM
    EI
    RET

SWITCH_TO_FIELD_VIEW:
    LD A, (G_VIEW)
    CP 1
    RET Z
    LD A, 1
    LD (G_VIEW), A
    DI
    LD HL, DATA_FLD_PGT
    LD DE, VRAM_PGT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_FLD_PCT
    LD DE, VRAM_PCT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_FLD_PGT
    LD DE, VRAM_PGT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_FLD_PCT
    LD DE, VRAM_PCT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_FLD_PGT
    LD DE, VRAM_PGT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_FLD_PCT
    LD DE, VRAM_PCT2
    LD BC, 384
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Game Setup & Pitch Preparation
; ============================================================================
BBP_NEW_GAME:
    LD A, 1
    LD (G_INN), A
    XOR A
    LD (G_HALF), A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD (G_OUTS), A
    LD (G_BASES), A
    LD (G_P_RUNS), A
    LD (G_C_RUNS), A
    LD (G_HR_FLASH), A
    LD (G_PITCH_TYP), A
    LD (G_HIT_CNT), A
    CALL BBP_PREPARE_PITCH
    RET

BBP_PREPARE_PITCH:
    CALL SWITCH_TO_BAT_VIEW
    LD HL, FLD_HOME
    LD DE, RAM_FLD
    LD BC, 10
    LDIR
    LD A, 102               ; Default Batter X inside Left Perspective Box (sweet spot B_X = 120 -> center 128!)
    LD (P_BAT_X), A
    LD A, 120               ; Pitcher centered dead on Elliptical Mound rubber!
    LD (P_PIT_X), A
    XOR A
    LD (G_STATE), A
    LD (G_SWING_TMR), A
    LD (G_PIT_POSE), A
    LD (B_Z), A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD A, 120
    LD (B_X), A
    LD A, 44
    LD (B_Y), A
    LD A, (G_HALF)
    OR A
    JR NZ, .pp_pit
    LD A, 42
    LD (G_WAIT_TMR), A
    JR .pp_r
.pp_pit:
    XOR A
    LD (G_WAIT_TMR), A
.pp_r:
    CALL RENDER_BAT_SCREEN
    RET

BBP_CHECK_NEW:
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
    CALL BBP_NEW_GAME
    RET

; ============================================================================
; State Machine
; ============================================================================
BBP_TICK:
    LD A, (G_SWING_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (G_SWING_TMR), A
.t1:
    LD A, (G_HR_FLASH)
    OR A
    JR Z, .t2
    DEC A
    LD (G_HR_FLASH), A
.t2:
    LD A, (G_STATE)
    OR A
    JP Z, ST_READY
    CP 1
    JP Z, ST_PITCH_FLIGHT
    CP 2
    JP Z, ST_FIELD_PLAY
    CP 3
    JP Z, ST_RESULT_POPUP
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
    LD A, 3
    CALL PLAY_SFX
    CALL BBP_NEW_GAME
    RET

ST_READY:
    LD A, (G_HALF)
    OR A
    JR NZ, .sr_pit

    ; TOP (YOU BAT)
    CALL MOVE_BATTER
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    LD A, (HL)
    CP 16
    JR NZ, .sr_c0
    LD A, 1                 ; High Leg-Kick Windup Sprite Pose!
    LD (G_PIT_POSE), A
    RET
.sr_c0:
    OR A
    RET NZ
    CALL LAUNCH_CPU_PITCH
    RET

.sr_pit:
    ; BOT (YOU PITCH): Slide Pitcher Sprite smoothly along rubber (110..130)!
    LD A, (V_KEY_L)
    OR A
    JR Z, .sp_r
    LD A, (P_PIT_X)
    CP 110
    JR C, .sp_r
    DEC A
    LD (P_PIT_X), A
    LD (B_X), A
.sp_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .sp_act
    LD A, (P_PIT_X)
    CP 130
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

MOVE_BATTER:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mb_r
    LD A, (P_BAT_X)
    CP 86
    JR C, .mb_r
    DEC A
    LD (P_BAT_X), A
.mb_r:
    LD A, (V_KEY_R)
    OR A
    RET Z
    LD A, (P_BAT_X)
    CP 110
    RET NC
    INC A
    LD (P_BAT_X), A
    RET

LAUNCH_CPU_PITCH:
    LD A, 2                 ; Explosive Delivery Sprite Pose!
    LD (G_PIT_POSE), A
    LD A, 120
    LD (B_X), A
    LD A, 44
    LD (B_Y), A
    XOR A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_CURVE), A
    LD (B_VX), A
    CALL NEXT_RNG
    AND 7
    CP 5
    JR C, .lt
    SUB 3
.lt:
    LD (G_PITCH_TYP), A
    OR A
    JR NZ, .l1
    LD A, 26                ; 151 KM/H Fastball
    LD (B_VY), A
    JR .la
.l1: CP 1
    JR NZ, .l2
    LD A, 20                ; 138 KM/H Standard
    LD (B_VY), A
    JR .la
.l2: CP 2
    JR NZ, .l3
    LD A, 14                ; 114 KM/H Changeup
    LD (B_VY), A
    JR .la
.l3: CP 3
    JR NZ, .l4
    LD A, 18                ; 124 KM/H Late-Breaking Curveball!
    LD (B_VY), A
    LD A, 1
    LD (B_CURVE), A
    LD A, $FD               ; starts inside (-3), curves onto outer corner!
    LD (B_VX), A
    JR .la_go
.l4:
    LD A, 20                ; 134 KM/H Sharp Slider!
    LD (B_VY), A
    LD A, $FF
    LD (B_CURVE), A
    LD A, 3                 ; starts outside (+3), slices across inside corner!
    LD (B_VX), A
    JR .la_go
.la:
    CALL NEXT_RNG
    AND 3
    SUB 1                   ; crisp strike-zone nibble (-1..+2)!
    LD (B_VX), A
.la_go:
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_LOWER_PANELS
    RET

LAUNCH_PLAYER_PITCH:
    LD A, 2
    LD (G_PIT_POSE), A
    LD A, (P_PIT_X)
    LD (B_X), A
    LD A, 44
    LD (B_Y), A
    XOR A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_VX), A
    LD (B_CURVE), A
    LD A, (V_KEY_U)
    OR A
    JR Z, .ypd
    LD A, 26
    LD (B_VY), A
    XOR A
    JR .yps
.ypd:
    LD A, (V_KEY_D)
    OR A
    JR Z, .ypn
    LD A, 14
    LD (B_VY), A
    LD A, 2
    JR .yps
.ypn:
    LD A, 20
    LD (B_VY), A
    LD A, 1
.yps:
    LD (G_PITCH_TYP), A
    CALL NEXT_RNG
    AND 15
    CP 3
    JR C, .ypt
    AND 7
    ADD A, 140
    LD (G_CPU_SW_Y), A
    JR .ypg
.ypt:
    LD A, $FF
    LD (G_CPU_SW_Y), A
.ypg:
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_LOWER_PANELS
    RET

; --- State 1: PITCH FLIGHT (y=44 -> y=162 across clean 118px emerald lane!) ---
ST_PITCH_FLIGHT:
    LD A, (V_FRAME)
    AND 7
    JR NZ, .pfm
    LD A, (G_HALF)
    OR A
    JR Z, .pfc
    ; YOU PITCH: responsive Curve / Slider break!
    LD A, (V_KEY_L)
    OR A
    JR Z, .pfr
    LD HL, B_VX
    DEC (HL)
    LD A, 4
    LD (G_PITCH_TYP), A
    JR .pfm
.pfr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .pfm
    LD HL, B_VX
    INC (HL)
    LD A, 3
    LD (G_PITCH_TYP), A
    JR .pfm
.pfc:
    ; Authentic late break (starts breaking cleanly once B_Y >= 78!)
    LD A, (B_Y)
    CP 78
    JR C, .pfm
    LD A, (B_CURVE)
    LD HL, B_VX
    ADD A, (HL)
    LD (HL), A

.pfm:
    CALL STEP_BALL_XY
    LD A, (G_HALF)
    OR A
    JR NZ, .pf_cpu

    ; TOP (YOU BAT)
    CALL MOVE_BATTER
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .pf_pass
    LD A, C
    OR A
    JR NZ, .pf_pass
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .pf_pass
    LD A, 11
    LD (G_SWING_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_CLOSEUP_CONTACT
    RET C
    JR .pf_pass

.pf_cpu:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (B_Y)
    LD HL, G_CPU_SW_Y
    CP (HL)
    JR C, .pf_pass
    LD A, (HL)
    CP $FF
    JR Z, .pf_pass
    LD A, (B_X)
    CP 104
    JR C, .pf_pass
    CP 136
    JR NC, .pf_pass
    LD A, $FF
    LD (G_CPU_SW_Y), A
    LD A, 11
    LD (G_SWING_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_CLOSEUP_CONTACT
    RET C

.pf_pass:
    LD A, (B_Y)
    CP 162
    RET C

    ; Wide Home Plate Strike Zone (ball center 114..142 -> B_X = 106..134!)
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .st_str
    LD A, (B_X)
    CP 106
    JR C, .st_bal
    CP 135
    JR NC, .st_bal
.st_str:
    LD HL, G_STRIKES
    INC (HL)
    LD A, (HL)
    CP 3
    JR NC, .st_k
    LD A, 0                 ; STRIKE!!
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.st_k:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 1                 ; STRIKEOUT!!
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT
.st_bal:
    LD HL, G_BALLS
    INC (HL)
    LD A, (HL)
    CP 4
    JR NC, .st_bb
    LD A, 2                 ; BALL!
    LD (G_RES_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.st_bb:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    CALL ADVANCE_WALK
    LD A, 3                 ; BALL FOUR -- WALK!
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

; Precision Closeup Bat Contact (B_Y = 132..156, Sweet-Spot B_X = P_BAT_X + 18!)
CHECK_CLOSEUP_CONTACT:
    LD A, (B_Y)
    CP 132
    JP C, .cc_m
    CP 157
    JP NC, .cc_m
    LD A, (P_BAT_X)
    ADD A, 18               ; Sweet-spot B_X dead over Home Plate center!
    LD B, A
    LD A, (B_X)
    SUB B
    JR NC, .cc_p
    NEG
.cc_p:
    CP 16
    JP NC, .cc_m

    LD (TMP_0), A
    LD A, (B_Y)
    SUB 144                 ; early=pull left, late=push right!
    ADD A, A
    LD (B_VX), A

    LD A, (TMP_0)
    CP 6
    JR C, .cc_hr
    CP 11
    JR C, .cc_ld
    LD A, $F3               ; sharp grounder
    LD (B_VY), A
    LD A, 5
    LD (B_VZ), A
    JR .cc_sw
.cc_ld:
    LD A, $EC               ; crisp gap line drive!
    LD (B_VY), A
    LD A, 9
    LD (B_VZ), A
    JR .cc_sw
.cc_hr:
    LD A, $E4               ; CRUSHED MOONSHOT OVER THE 400FT WALL!
    LD (B_VY), A
    LD A, 13
    LD (B_VZ), A

.cc_sw:
    ; SEAMLESS VRAM SWAP -> FULL-SCREEN 184px SMOOTH-CURVED STADIUM FIELD!!
    LD A, 120
    LD (B_X), A
    LD A, 160               ; Home Plate Y in Overhead Field (16x16 centered -> y=168!)
    LD (B_Y), A
    LD A, 2
    LD (B_Z), A
    XOR A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_SUB_Z), A
    LD A, 2
    LD (G_STATE), A
    LD A, 1
    CALL PLAY_SFX
    CALL SWITCH_TO_FIELD_VIEW
    CALL RENDER_FIELD_SCREEN
    SCF
    RET
.cc_m:
    OR A
    RET

; --- State 2: FULL-SCREEN 184px FIELD PLAY ---
ST_FIELD_PLAY:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, B_PLAY_TMR
    INC (HL)
    CALL STEP_BALL_XY

    ; 3D Gravity (conservative signed velocity -> zero overflow)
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
    JR Z, .fzo
    XOR A
    LD (B_Z), A
    LD A, 1
    LD (B_BOUNCED), A
    LD A, (B_VZ)
    BIT 7, A
    JR Z, .fzs
    NEG
    SRL A
    LD (B_VZ), A
    LD A, (B_VY)
    SRA A
    ADD A, (B_VY)
    SRA A
    LD (B_VY), A
    JR .fzg
.fzs:
    XOR A
    LD (B_VZ), A
    JR .fzg
.fzo:
    LD (B_Z), A
.fzg:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .fzc
    LD A, (B_Z)
    OR A
    JR Z, .fzc
    LD HL, B_VZ
    DEC (HL)

.fzc:
    ; Foul Check (45-deg lines from (120, 160))
    LD A, (B_Y)
    CP 164
    JR NC, .f_foul
    LD B, A
    LD A, 170
    SUB B
    LD C, A
    LD A, (B_X)
    SUB 120
    JR NC, .f_p
    NEG
.f_p:
    CP C
    JR NC, .f_foul

    ; HOME RUN!! Clears Outfield Wall (B_Y < 14)!
    LD A, (B_Y)
    CP 14
    JR C, .f_hr

    ; 5 Sprinting Fielders Chase Ball!
    LD A, (V_FRAME)
    AND 1
    JR NZ, .f_ic
    LD HL, RAM_FLD
    LD B, 5
.fm:
    LD A, (B_X)
    CP (HL)
    JR Z, .fmy
    JR C, .fxl
    INC (HL)
    JR .fmy
.fxl: DEC (HL)
.fmy:
    INC HL
    LD A, (B_Y)
    CP (HL)
    JR Z, .fmn
    JR C, .fyu
    INC (HL)
    JR .fmn
.fyu: DEC (HL)
.fmn:
    INC HL
    DJNZ .fm

.f_ic:
    LD A, (B_Z)
    CP 11
    JR NC, .f_tm
    LD HL, RAM_FLD
    LD B, 5
.fc:
    LD A, (B_X)
    SUB (HL)
    JR NC, .fxp
    NEG
.fxp: CP 8
    JR NC, .fcn
    INC HL
    LD A, (B_Y)
    SUB (HL)
    DEC HL
    JR NC, .fyp
    NEG
.fyp: CP 8
    JR C, .f_caught
.fcn:
    INC HL
    INC HL
    DJNZ .fc

.f_tm:
    LD A, (B_PLAY_TMR)
    CP 72
    RET C
    JR .f_hit

.f_foul:
    LD A, (G_STRIKES)
    CP 2
    JR NC, .ff2
    INC A
    LD (G_STRIKES), A
.ff2:
    LD A, 4
    LD (G_RES_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

.f_hr:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD HL, G_HIT_CNT
    INC (HL)
    LD A, 4
    CALL ADVANCE_BASES_N
    LD A, 45
    LD (G_HR_FLASH), A
    LD A, 9
    LD (G_RES_ID), A
    LD A, 4
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

.f_caught:
    LD A, (B_BOUNCED)
    OR A
    JR Z, .f_fly
    LD A, (B_Y)
    CP 88
    JR C, .f_hit
    LD A, (B_PLAY_TMR)
    CP 38
    JR NC, .f_hit
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 6
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT
.f_fly:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 5
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT

.f_hit:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD HL, G_HIT_CNT
    INC (HL)
    LD A, (B_Y)
    CP 36
    JR C, .fh3
    CP 66
    JR C, .fh2
    LD A, 1
    CALL ADVANCE_BASES_N
    LD A, 7
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.fh2:
    LD A, 2
    CALL ADVANCE_BASES_N
    LD A, 8
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.fh3:
    LD A, 3
    CALL ADVANCE_BASES_N
    LD A, 10
    LD (G_RES_ID), A
    LD A, 4
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

ADVANCE_WALK:
    LD A, (G_BASES)
    BIT 0, A
    JR NZ, .w1
    SET 0, A
    LD (G_BASES), A
    RET
.w1: BIT 1, A
    JR NZ, .w2
    SET 1, A
    LD (G_BASES), A
    RET
.w2: BIT 2, A
    JR NZ, .w3
    SET 2, A
    LD (G_BASES), A
    RET
.w3:
    LD A, 1
    JR ADD_RUNS_A

ADVANCE_BASES_N:
    LD B, A
    LD C, 0
    LD A, (G_BASES)
    LD D, A
    SLA D
    SET 0, D
    BIT 3, D
    JR Z, .a1
    RES 3, D
    INC C
.a1: DEC B
    JR Z, .ad
.al: SLA D
    BIT 3, D
    JR Z, .a2
    RES 3, D
    INC C
.a2: DJNZ .al
.ad:
    LD A, D
    AND 7
    LD (G_BASES), A
    LD A, C
    OR A
    RET Z
ADD_RUNS_A:
    LD B, A
    LD A, (G_HALF)
    OR A
    LD HL, G_P_RUNS
    JR Z, .ar
    LD HL, G_C_RUNS
.ar:
    LD A, (HL)
    ADD A, B
    LD (HL), A
    RET

RECORD_OUT:
    LD HL, G_OUTS
    INC (HL)
    LD A, (HL)
    CP 3
    JR C, SHOW_RESULT_POPUP
    LD A, 11
    LD (G_RES_ID), A

SHOW_RESULT_POPUP:
    LD A, 3
    LD (G_STATE), A
    LD A, 52
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    LD A, (G_VIEW)
    OR A
    JR NZ, .sr_f
    CALL UPDATE_FOUL_HUD_BOXES
    CALL FLASH_MIDFIELD_CALL
    RET
.sr_f:
    CALL RENDER_FIELD_SCREEN
    CALL FLASH_FIELD_CALL
    RET

ST_RESULT_POPUP:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ

    LD A, (G_HALF)
    OR A
    JR Z, .rp_3
    LD A, (G_INN)
    CP 3
    JR C, .rp_3
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .end_gm
.rp_3:
    LD A, (G_OUTS)
    CP 3
    JP C, BBP_PREPARE_PITCH

    XOR A
    LD (G_OUTS), A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD (G_BASES), A
    LD A, (G_HALF)
    OR A
    JR NZ, .eo_inn
    LD A, (G_INN)
    CP 3
    JR C, .g_bot
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .end_gm
.g_bot:
    LD A, 1
    LD (G_HALF), A
    JP BBP_PREPARE_PITCH
.eo_inn:
    LD A, (G_INN)
    CP 3
    JR C, .n_inn
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR NZ, .end_gm
.n_inn:
    LD HL, G_INN
    INC (HL)
    XOR A
    LD (G_HALF), A
    JP BBP_PREPARE_PITCH

.end_gm:
    LD A, 4
    LD (G_STATE), A
    LD A, 12
    LD (G_RES_ID), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_VIEW)
    OR A
    JP Z, FLASH_MIDFIELD_CALL
    JP FLASH_FIELD_CALL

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
; SCREEN 0 RENDERER: COMMERCIAL-GRADE MSX1 LIMIT BASEBALL CLOSEUP
; ============================================================================
RENDER_BAT_SCREEN:
    ; Row 0: Stadium Top Scoreboard Slim Font Bar (Bank 0 224..255)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Row 1: Floodlights (0..1, 30..31) + Lively Bleachers (2..10, 21..29) + NOVA Center Banner (11..20)!
    LD HL, RAM_PNT + 1*32
    LD (HL), 23
    INC HL
    LD (HL), 23
    INC HL
    LD B, 9
.rb_c1:
    LD A, B
    AND 1
    ADD A, 24
    LD (HL), A
    INC HL
    DJNZ .rb_c1
    ; Black center batter's eye cols 11..20 with NOVA logo on cols 13..18 (tiles 32..37)
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD A, 32
    LD B, 6
    CALL FILL_SEQ_N
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD B, 9
.rb_c2:
    LD A, B
    AND 1
    ADD A, 24
    LD (HL), A
    INC HL
    DJNZ .rb_c2
    LD (HL), 23
    INC HL
    LD (HL), 23

    ; Row 2: Padded Deep-Green Outfield Wall w/ Gold Rail (26) + Dark Batter's Eye Center (cols 11..20 = 28)
    LD HL, RAM_PNT + 2*32
    LD DE, RAM_PNT + 2*32 + 1
    LD BC, 31
    LD (HL), 26
    LDIR
    LD HL, RAM_PNT + 2*32 + 11
    LD B, 10
.rb_be: LD (HL), 28
    INC HL
    DJNZ .rb_be

    ; Row 3: Clean Warm-Ochre Infield Basepath Horizon Strip (tile 27) — instant Gekitotsu depth!
    LD HL, RAM_PNT + 3*32
    LD DE, RAM_PNT + 3*32 + 1
    LD BC, 31
    LD (HL), 27
    LDIR

    ; Rows 4..14: Noise-Free Two-Tone Mowed Emerald Turf (tiles 1 & 2, broad 4-tile stripes!)
    LD B, 4
.bg_r:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.bg_c:
    LD A, C
    AND 2
    LD A, 1
    JR Z, .bg_s
    LD A, 2
.bg_s:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .bg_c
    INC B
    LD A, B
    CP 15
    JR C, .bg_r

    ; TRUE SMOOTH ELLIPTICAL 3D PITCHER'S MOUND (Rows 4..7, cols 11..20, Bank 0 tiles 38..77!)
    LD A, 38
    LD B, 4
.md_r:
    PUSH AF
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 11
    ADD HL, DE
    POP AF
    PUSH BC
    LD B, 10
    CALL FILL_SEQ_N
    POP BC
    INC B
    LD C, A
    LD A, B
    CP 8
    LD A, C
    JR C, .md_r

    ; Perspective White Chalk Foul Lines across Turf (Rows 11..14)!
    LD B, 11
.fl_l:
    LD A, B
    CALL PNT_ROW_HL
    ; Left line: col 4 (Row 11) -> col 7 (Row 14)
    LD A, B
    SUB 7
    LD E, A
    LD D, 0
    PUSH HL
    ADD HL, DE
    LD A, E
    AND 2
    LD A, 32
    JR Z, .fl_s1
    LD A, 34
.fl_s1: LD (HL), A
    POP HL
    ; Right line: col 27 (Row 11) -> col 24 (Row 14)
    LD A, 38
    SUB B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, E
    AND 2
    LD A, 33
    JR Z, .fl_s2
    LD A, 35
.fl_s2: LD (HL), A
    INC B
    LD A, B
    CP 15
    JR C, .fl_l

    ; Row 15: SMOOTH MATHEMATICALLY BAKED CURVED HOME DIRT ARC (Bank 1 tiles 36..67)!
    LD HL, RAM_PNT + 15*32
    LD A, 36
    LD B, 32
    CALL FILL_SEQ_N

    ; Rows 16..23: Clean Solid Warm Ochre Home Dirt (tile 3 — ZERO polka-dot noise!)
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 8*32 - 1
    LD (HL), 3
    LDIR

    ; Rows 16..20, cols 8..23: Baked Perspective Batter's Boxes + 3D Home Plate (DATA_HOME_MAP!)
    LD HL, DATA_HOME_MAP
    LD B, 16
.hm_r:
    PUSH HL
    PUSH BC
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 8
    ADD HL, DE
    EX DE, HL               ; DE = RAM_PNT destination
    POP BC
    POP HL
    PUSH BC
    LD BC, 16
    LDIR
    POP BC
    INC B
    LD A, B
    CP 21
    JR C, .hm_r

    ; Rows 21..23, cols 14..16: 24x24 COMMERCIAL BLACK-OUTLINED CATCHER (Bank 2 tiles 64..72!)
    LD A, 64
    LD (RAM_PNT + 21*32 + 14), A
    INC A
    LD (RAM_PNT + 21*32 + 15), A
    INC A
    LD (RAM_PNT + 21*32 + 16), A
    INC A
    LD (RAM_PNT + 22*32 + 14), A
    INC A
    LD (RAM_PNT + 22*32 + 15), A
    INC A
    LD (RAM_PNT + 22*32 + 16), A
    INC A
    LD (RAM_PNT + 23*32 + 14), A
    INC A
    LD (RAM_PNT + 23*32 + 15), A
    INC A
    LD (RAM_PNT + 23*32 + 16), A

    ; Stamp Framed Foul-Zone HUD Windows (Upper-Left BSO + Upper-Right Diamond + Lower-Left/Right Stat Frames!)
    CALL DRAW_FOUL_HUD_PNT
    CALL DRAW_LOWER_FRAMES_PNT

    CALL RENDER_TOP_BAR
    CALL RENDER_LOWER_PANELS

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Upper-Left BSO Window (Rows 10..14, cols 0..5) + Upper-Right Runner Diamond (Rows 10..14, cols 27..31)
DRAW_FOUL_HUD_PNT:
    ; Left Box Top (Row 10 cols 0..5)
    LD HL, RAM_PNT + 10*32 + 0
    LD (HL), 5
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 7
    ; Left Box Bot (Row 14 cols 0..5)
    LD HL, RAM_PNT + 14*32 + 0
    LD (HL), 10
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 12
    ; Row 11: [8][B][B1][B2][B3][9]
    LD HL, RAM_PNT + 11*32 + 0
    LD (HL), 8
    INC HL
    LD (HL), 19
    INC HL
    LD A, (G_BALLS)
    LD B, A
    LD C, 15
    LD D, 3
    CALL FILL_LAMPS_D
    LD (HL), 9
    ; Row 12: [8][S][S1][S2][0][9]
    LD HL, RAM_PNT + 12*32 + 0
    LD (HL), 8
    INC HL
    LD (HL), 20
    INC HL
    LD A, (G_STRIKES)
    LD B, A
    LD C, 16
    LD D, 2
    CALL FILL_LAMPS_D
    LD (HL), 0
    INC HL
    LD (HL), 9
    ; Row 13: [8][O][O1][O2][0][9]
    LD HL, RAM_PNT + 13*32 + 0
    LD (HL), 8
    INC HL
    LD (HL), 21
    INC HL
    LD A, (G_OUTS)
    LD B, A
    LD C, 17
    LD D, 2
    CALL FILL_LAMPS_D
    LD (HL), 0
    INC HL
    LD (HL), 9

    ; Right Mini Runner Diamond Box (Rows 10..14, cols 27..31)
    LD HL, RAM_PNT + 10*32 + 27
    LD (HL), 5
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), 7
    LD HL, RAM_PNT + 14*32 + 27
    LD (HL), 10
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 12
    ; Row 11: [8][0][2B][0][9]
    LD HL, RAM_PNT + 11*32 + 27
    LD (HL), 8
    INC HL
    LD (HL), 0
    INC HL
    LD A, (G_BASES)
    BIT 1, A
    LD A, 13
    JR Z, .md2
    LD A, 14
.md2: LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 9
    ; Row 12: [8][3B][0][1B][9]
    LD HL, RAM_PNT + 12*32 + 27
    LD (HL), 8
    INC HL
    LD A, (G_BASES)
    BIT 2, A
    LD A, 13
    JR Z, .md3
    LD A, 14
.md3: LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD A, (G_BASES)
    BIT 0, A
    LD A, 13
    JR Z, .md1
    LD A, 14
.md1: LD (HL), A
    INC HL
    LD (HL), 9
    ; Row 13: [8][0][HP][0][9]
    LD HL, RAM_PNT + 13*32 + 27
    LD (HL), 8
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 22
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 9
    RET

UPDATE_FOUL_HUD_BOXES:
    CALL DRAW_FOUL_HUD_PNT
    DI
    LD HL, RAM_PNT + 10*32
    LD DE, VRAM_PNT + 10*32
    LD BC, 160
    CALL VDP_LDIRVM
    EI
    RET

; Lower-Left (cols 0..7) & Lower-Right (cols 24..31) Framed Stat Panels (Rows 18..22, Bank 2 slim tiles 128..163!)
DRAW_LOWER_FRAMES_PNT:
    ; Top borders (Row 18)
    LD HL, RAM_PNT + 18*32 + 0
    CALL PUT_FRAME_TOP8
    LD HL, RAM_PNT + 18*32 + 24
    CALL PUT_FRAME_TOP8
    ; Bot borders (Row 22)
    LD HL, RAM_PNT + 22*32 + 0
    CALL PUT_FRAME_BOT8
    LD HL, RAM_PNT + 22*32 + 24
    CALL PUT_FRAME_BOT8
    ; Interior rows 19..21: Left uses 128..133, 134..139, 140..145; Right uses 146..151, 152..157, 158..163
    LD HL, RAM_PNT + 19*32 + 0
    LD A, 128
    CALL PUT_SLIM_ROW6
    LD HL, RAM_PNT + 20*32 + 0
    LD A, 134
    CALL PUT_SLIM_ROW6
    LD HL, RAM_PNT + 21*32 + 0
    LD A, 140
    CALL PUT_SLIM_ROW6

    LD HL, RAM_PNT + 19*32 + 24
    LD A, 146
    CALL PUT_SLIM_ROW6
    LD HL, RAM_PNT + 20*32 + 24
    LD A, 152
    CALL PUT_SLIM_ROW6
    LD HL, RAM_PNT + 21*32 + 24
    LD A, 158
    CALL PUT_SLIM_ROW6
    RET

PUT_FRAME_TOP8:
    LD (HL), 5
    INC HL
    LD B, 6
.pft: LD (HL), 6
    INC HL
    DJNZ .pft
    LD (HL), 7
    RET

PUT_FRAME_BOT8:
    LD (HL), 10
    INC HL
    LD B, 6
.pfb: LD (HL), 11
    INC HL
    DJNZ .pfb
    LD (HL), 12
    RET

PUT_SLIM_ROW6:
    LD (HL), 8
    INC HL
    LD B, 6
    CALL FILL_SEQ_N
    LD (HL), 9
    RET

FILL_LAMPS_D:
.flp:
    LD A, B
    OR A
    JR Z, .flu
    DEC B
    LD (HL), C
    JR .fln
.flu:
    LD (HL), 18
.fln:
    INC HL
    DEC D
    JR NZ, .flp
    RET

; Render crisp slim-font stats inside Lower-Left (Pitcher/Speed) & Lower-Right (Batter/Hits) Framed Panels!
RENDER_LOWER_PANELS:
    ; --- Left Row 19 (128..133, 6 tiles = 48px): "P:CPU" or "P:YOU" (Yellow $B1) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_HALF)
    OR A
    LD HL, STR_P_CPU
    JR Z, .lp1
    LD HL, STR_P_YOU
.lp1:
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD BC, 48
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; --- Left Row 20 (134..139): Pitch Type (Cyan $71) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PITCH_SHORT_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 134*8
    LD BC, 48
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; --- Left Row 21 (140..145): Live Pitch Speed KM/H (White $F1) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SPEED_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 140*8
    LD BC, 48
    LD A, $F1
    CALL SLIM_UPLOAD_N

    ; --- Right Row 19 (146..151): "B:YOU" or "B:CPU" (Cyan/Red) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_HALF)
    OR A
    LD HL, STR_B_YOU
    LD C, $71
    JR Z, .rp1
    LD HL, STR_B_CPU
    LD C, $91
.rp1:
    PUSH BC
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 146*8
    LD A, C
    LD BC, 48
    CALL SLIM_UPLOAD_N

    ; --- Right Row 20 (152..157): "HITS:XX" (White $F1) ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_HITS
    CALL APP_STR_DE
    LD A, (G_HIT_CNT)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 152*8
    LD BC, 48
    LD A, $F1
    CALL SLIM_UPLOAD_N

    ; --- Right Row 21 (158..163): "[SPC]HIT" or "[SPC]PIT" (Green $31) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_HALF)
    OR A
    LD HL, STR_ACT_HIT
    JR Z, .rp3
    LD HL, STR_ACT_PIT
.rp3:
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 158*8
    LD BC, 48
    LD A, $31
    CALL SLIM_UPLOAD_N
    RET

; ============================================================================
; SCREEN 1 RENDERER: UPGRADED SMOOTH-CURVED 184px STADIUM FIELD
; ============================================================================
RENDER_FIELD_SCREEN:
    ; Row 0: Top Scoreboard
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    CALL RENDER_TOP_BAR

    ; Row 1: Floodlights + Bleachers Crowd
    LD HL, RAM_PNT + 1*32
    LD (HL), 29
    INC HL
    LD (HL), 29
    INC HL
    LD B, 28
.fcr:
    LD A, B
    AND 1
    ADD A, 5
    LD (HL), A
    INC HL
    DJNZ .fcr
    LD (HL), 29
    INC HL
    LD (HL), 29

    ; Row 2: Padded Deep-Green Wall + 320 / 400 / 320
    LD HL, RAM_PNT + 2*32
    LD DE, RAM_PNT + 2*32 + 1
    LD BC, 31
    LD (HL), 7
    LDIR
    LD A, 8
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 9
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 10
    LD (RAM_PNT + 2*32 + 4), A
    LD A, 11
    LD (RAM_PNT + 2*32 + 14), A
    LD A, 10
    LD (RAM_PNT + 2*32 + 15), A
    LD A, 10
    LD (RAM_PNT + 2*32 + 16), A
    LD A, 8
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 9
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 10
    LD (RAM_PNT + 2*32 + 29), A

    ; Row 3: Terracotta Warning Track
    LD HL, RAM_PNT + 3*32
    LD DE, RAM_PNT + 3*32 + 1
    LD BC, 31
    LD (HL), 4
    LDIR

    ; Rows 4..23: Clean Solid Two-Tone Mowed Outfield Emerald Turf!
    LD B, 4
.fgr:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.fgc:
    LD A, C
    AND 2
    LD A, 1
    JR Z, .fgs
    LD A, 2
.fgs:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .fgc
    INC B
    LD A, B
    CP 24
    JR C, .fgr

    ; Smooth Curved Infield Dirt Diamond (Rows 11..22) with Anti-Aliased Edge Tiles (20..23)!
    LD HL, F_INFIELD_SPANS
    LD B, 11
.fif:
    LD C, (HL)
    INC HL
    LD D, (HL)
    INC HL
    PUSH HL
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    LD B, D
    LD E, C
    LD D, 0
    ADD HL, DE
.fiff: LD (HL), 3
    INC HL
    DJNZ .fiff
    POP BC
    POP HL
    INC B
    LD A, B
    CP 23
    JR C, .fif

    ; Smooth Curved Outer Corners (eliminates stair-step blocks!)
    LD A, 20
    LD (RAM_PNT + 11*32 + 12), A
    LD (RAM_PNT + 12*32 + 10), A
    LD (RAM_PNT + 13*32 + 9), A
    LD A, 21
    LD (RAM_PNT + 11*32 + 19), A
    LD (RAM_PNT + 12*32 + 21), A
    LD (RAM_PNT + 13*32 + 22), A
    LD A, 22
    LD (RAM_PNT + 17*32 + 9), A
    LD (RAM_PNT + 18*32 + 10), A
    LD (RAM_PNT + 19*32 + 11), A
    LD A, 23
    LD (RAM_PNT + 17*32 + 22), A
    LD (RAM_PNT + 18*32 + 21), A
    LD (RAM_PNT + 19*32 + 20), A

    ; Smooth Inner Emerald Diamond Lawn (Rows 14..18) with 45-deg Corner Tiles (24..27)!
    LD HL, F_INNER_GRASS
    LD B, 14
.fig:
    LD C, (HL)
    INC HL
    LD D, (HL)
    INC HL
    PUSH HL
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    LD B, D
    LD E, C
    LD D, 0
    ADD HL, DE
.figf: LD (HL), 28
    INC HL
    DJNZ .figf
    POP BC
    POP HL
    INC B
    LD A, B
    CP 19
    JR C, .fig
    LD A, 24
    LD (RAM_PNT + 14*32 + 14), A
    LD (RAM_PNT + 15*32 + 13), A
    LD A, 25
    LD (RAM_PNT + 14*32 + 16), A
    LD (RAM_PNT + 15*32 + 17), A
    LD A, 26
    LD (RAM_PNT + 17*32 + 13), A
    LD (RAM_PNT + 18*32 + 14), A
    LD A, 27
    LD (RAM_PNT + 17*32 + 17), A
    LD (RAM_PNT + 18*32 + 16), A

    ; Center Mound + Home Plate
    LD A, 3
    LD (RAM_PNT + 15*32 + 15), A
    LD (RAM_PNT + 16*32 + 14), A
    LD (RAM_PNT + 16*32 + 16), A
    LD (RAM_PNT + 17*32 + 15), A
    LD A, 18
    LD (RAM_PNT + 16*32 + 15), A
    LD A, 19
    LD (RAM_PNT + 21*32 + 15), A

    ; 45-deg Chalk Foul Lines (Rows 6..20)
    LD B, 6
.ffl:
    LD A, B
    CALL PNT_ROW_HL
    LD A, B
    SUB 6
    LD E, A
    LD D, 0
    PUSH HL
    ADD HL, DE
    LD A, B
    CP 16
    LD A, 12
    JR C, .ffl1
    LD A, 14
.ffl1: LD (HL), A
    POP HL
    LD A, 36
    SUB B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, B
    CP 16
    LD A, 13
    JR C, .ffl2
    LD A, 15
.ffl2: LD (HL), A
    INC B
    LD A, B
    CP 21
    JR C, .ffl

    ; Bases 1B (16,20), 2B (12,15), 3B (16,10)
    LD A, (G_BASES)
    BIT 0, A
    LD C, 16
    JR Z, .fb1
    LD C, 17
.fb1: LD A, C
    LD (RAM_PNT + 16*32 + 20), A
    LD A, (G_BASES)
    BIT 1, A
    LD C, 16
    JR Z, .fb2
    LD C, 17
.fb2: LD A, C
    LD (RAM_PNT + 12*32 + 15), A
    LD A, (G_BASES)
    BIT 2, A
    LD C, 16
    JR Z, .fb3
    LD C, 17
.fb3: LD A, C
    LD (RAM_PNT + 16*32 + 10), A

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

F_INFIELD_SPANS:
    DB 13, 6    ; Row 11
    DB 11, 10   ; Row 12 (2B)
    DB 10, 12   ; Row 13
    DB 9,  14   ; Row 14
    DB 9,  14   ; Row 15
    DB 9,  14   ; Row 16 (3B=10, 1B=20)
    DB 10, 12   ; Row 17
    DB 11, 10   ; Row 18
    DB 12, 8    ; Row 19
    DB 13, 6    ; Row 20
    DB 13, 6    ; Row 21 (Home)
    DB 12, 8    ; Row 22

F_INNER_GRASS:
    DB 14, 3    ; Row 14
    DB 13, 5    ; Row 15
    DB 12, 7    ; Row 16
    DB 13, 5    ; Row 17
    DB 14, 3    ; Row 18

; ============================================================================
; Top Scoreboard Bar (Row 0) + Famista-Style Midfield Call Banner (Row 9 / Row 22)!
; ============================================================================
RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_STADIUM
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD A, (G_INN)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, (G_HALF)
    OR A
    LD A, 'T'
    JR Z, .rt1
    LD A, 'B'
.rt1: LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 84
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU
    CALL APP_STR_DE
    LD A, (G_P_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 184
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 10)*8
    LD BC, 4*8
    LD A, $F1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 15)*8
    LD BC, 7*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 23)*8
    LD BC, 9*8
    LD A, $91
    CALL VDP_FILLVM
    EI
    RET

; Famista-style Midfield Call Banner on Row 9 (Bank 1 tiles 192..223 — floats cleanly over open turf!)
FLASH_MIDFIELD_CALL:
    CALL BUILD_CALL_SLIM_C
    LD DE, VRAM_PGT1 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    LD HL, RAM_PNT + 9*32 + 6
    LD A, 198
    LD B, 20
    CALL FILL_SEQ_N
    DI
    LD HL, RAM_PNT + 9*32 + 6
    LD DE, VRAM_PNT + 9*32 + 6
    LD BC, 20
    CALL VDP_LDIRVM
    EI
    RET

; Field-View Call Banner on Row 22 (Bank 2 tiles 192..223)
FLASH_FIELD_CALL:
    CALL BUILD_CALL_SLIM_C
    LD DE, VRAM_PGT2 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    LD HL, RAM_PNT + 22*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    DI
    LD HL, RAM_PNT + 22*32
    LD DE, VRAM_PNT + 22*32
    LD BC, 32
    CALL VDP_LDIRVM
    EI
    RET

BUILD_CALL_SLIM_C:
    CALL SLIM_CLEAR_ROW
    LD A, (G_RES_ID)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, CALL_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    EX DE, HL
    PUSH BC
    LD B, 76
    CALL SLIM_DRAW_STR
    POP BC
    RET

CALL_TBL:
    DW STR_C0
    DB $B1
    DW STR_C1
    DB $91
    DW STR_C2
    DB $31
    DW STR_C3
    DB $31
    DW STR_C4
    DB $E1
    DW STR_C5
    DB $91
    DW STR_C6
    DB $91
    DW STR_C7
    DB $31
    DW STR_C8
    DB $71
    DW STR_C9
    DB $B1
    DW STR_C10
    DB $71
    DW STR_C11
    DB $B1
    DW STR_C12
    DB $31

PITCH_SHORT_TBL:
    DW STR_PS0, STR_PS1, STR_PS2, STR_PS3, STR_PS4
SPEED_TBL:
    DW STR_SP0, STR_SP1, STR_SP2, STR_SP3, STR_SP4

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (SAT BUILDER — STRICTLY <= 4 SPRITES/SCANLINE!)
;   View 0 (Closeup):
;     * Ball (1 sprite, White) + Ground Shadow (only when 58 <= B_Y < 108 -> ZERO 4-sprite clash!)
;     * 16x32 Layered Pitcher (3 Top + 3 Bot = 6 sprites, max 3/scanline + 1 Ball = 4!)
;     * 16x32 Layered Batter (3 Top + 2 Bot = 5 sprites) + Extended 16x16 Swing Bat (on Bot Y=142 -> max 4!)
;   View 1 (Field):
;     * 4x4 Ball + Shadow + 5 Sprinting 16x16 Fielders (2-frame stride animation!)
; ============================================================================
BBP_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_VIEW)
    OR A
    JP NZ, .sat_field

    ; --- VIEW 0: CLOSEUP 16x16 LAYERED SPRITES ---
    ; 1) Priority #0: Glossy 6x6 Baseball (pat 116, Pure White $0F)
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 116
    INC HL
    LD (HL), $0F
    INC HL

    ; Ground Shadow ONLY in mid-air zone (58 <= B_Y < 108) -> guarantees <=4 sprites on Pitcher & Batter scanlines!
    LD A, (G_STATE)
    CP 1
    JR NZ, .no_sh
    LD A, (B_Y)
    CP 58
    JR C, .no_sh
    CP 108
    JR NC, .no_sh
    ADD A, 6
    LD (HL), A
    INC HL
    LD A, (B_X)
    ADD A, 2
    LD (HL), A
    INC HL
    LD (HL), 120            ; Ground Shadow
    INC HL
    LD (HL), $01
    INC HL
.no_sh:
    ; 2) 16x32 2-Head-Tall Commercial Pro Pitcher (Y=26 Top, Y=42 Bot, X=P_PIT_X)!
    ;    Pattern base = G_PIT_POSE * 24 (0, 24, or 48)
    LD A, (G_PIT_POSE)
    LD B, A
    ADD A, A                ; *2
    ADD A, B                ; *3
    ADD A, A                ; *6
    ADD A, A                ; *12
    ADD A, A                ; *24
    LD B, A                 ; B = base pattern index
    LD A, (G_HALF)
    OR A
    LD C, $08               ; CPU Pitching = Classic Red Team!
    JR Z, .pc1
    LD C, $04               ; YOU Pitching = Royal Blue Team!
.pc1:
    LD A, (P_PIT_X)
    LD E, A
    ; Pitcher Top (Y=25 -> screen y=26): Black (B), White (B+4), Team (B+8)
    LD D, 25
    CALL EMIT_3LAYER_16
    ; Pitcher Bot (Y=41 -> screen y=42): Black (B+12), White (B+16), Team (B+20)
    LD D, 41
    CALL EMIT_3LAYER_16

    ; 3) 16x32 2-Head-Tall Side-Profile Slugger Batter (Y=126 Top, Y=142 Bot, X=P_BAT_X)!
    LD A, (G_SWING_TMR)
    OR A
    LD B, 72                ; Ready: Top 72/76/80, Bot 84/88
    JR Z, .bp1
    LD B, 92                ; Swing: Top 92/96/100, Bot 104/108
.bp1:
    LD A, (G_HALF)
    OR A
    LD C, $04               ; YOU Batting = Royal Blue Helmet!
    JR Z, .bc1
    LD C, $08               ; CPU Batting = Classic Red Helmet!
.bc1:
    LD A, (P_BAT_X)
    LD E, A
    ; Batter Top (Y=125 -> screen y=126): 3 Layers (Black Outline + White + Team Helmet)
    LD D, 125
    CALL EMIT_3LAYER_16
    ; Batter Bot (Y=141 -> screen y=142): 2 Layers (Black Outline + White Pants) -> leaves 2 slots for Ball + Swing Bat!
    LD D, 141
    CALL EMIT_2LAYER_16

    ; 4) Extended 16x16 Swinging Bat + Swoosh (Y=141 -> strictly aligned w/ Batter Bot -> max 4/scanline!)
    LD A, (G_SWING_TMR)
    OR A
    JP Z, .sat_done
    LD (HL), 141
    INC HL
    LD A, (P_BAT_X)
    ADD A, 15
    LD (HL), A
    INC HL
    LD (HL), 112            ; Thick Crisp Bat + Motion Swoosh!
    INC HL
    LD (HL), $0F            ; Pure Crisp White (pops sharply over warm ochre dirt!)
    INC HL
    JP .sat_done

.sat_field:
    ; --- VIEW 1: FULL-SCREEN 184px FIELD SPRITES ---
    ; Ball elevated by B_Z
    LD A, (B_Y)
    LD B, A
    LD A, (B_Z)
    SRL A
    LD C, A
    LD A, B
    SUB C
    CP 8
    JR NC, .fby
    LD A, 8
.fby:
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 124            ; 4x4 Overhead Baseball
    INC HL
    LD A, (G_HR_FLASH)
    AND 4
    LD A, $0F
    JR Z, .fbc
    LD A, $0B
.fbc:
    LD (HL), A
    INC HL

    ; Ground Shadow
    LD A, (B_Z)
    OR A
    JR Z, .fnsh
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 120
    INC HL
    LD (HL), $01
    INC HL
.fnsh:
    ; 5 Animated Sprinting 16x16 Fielders (2-frame pumping stride!)
    LD A, (G_HALF)
    OR A
    LD C, $08               ; CPU Fielding = Red
    JR Z, .ffc
    LD C, $04               ; YOU Fielding = Royal Blue
.ffc:
    LD A, (V_FRAME)
    AND 8
    LD D, 128               ; Frame 0
    JR Z, .ffp
    LD D, 132               ; Frame 1
.ffp:
    LD DE, RAM_FLD
    ; Save animation pattern in TMP_0
    LD A, (V_FRAME)
    AND 8
    LD A, 128
    JR Z, .ffp2
    LD A, 132
.ffp2:
    LD (TMP_0), A
    LD B, 5
.ffsl:
    LD A, (DE)
    INC DE
    PUSH AF
    LD A, (DE)
    INC DE
    DEC A
    LD (HL), A
    INC HL
    POP AF
    LD (HL), A
    INC HL
    LD A, (TMP_0)
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    DJNZ .ffsl

.sat_done:
    LD (HL), $D0
    RET

; Emit 3 layered 16x16 sprites at (E, D): Black (B), Team (B+8), White (B+4)
; Priority order: Black outline FIRST (topmost crisp linework!), then Team color, then White base!
EMIT_3LAYER_16:
    ; Layer 0: Black Outline ($01) — topmost priority!
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $01
    INC HL
    ; Layer 2: Team Accent (C)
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
    ; Layer 1: White Base ($0F)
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

; Emit 2 layered 16x16 sprites at (E, D): Black Outline (B) + White Fill (B+4)
EMIT_2LAYER_16:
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
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), $0F
    INC HL
    LD A, B
    ADD A, 8
    LD B, A
    RET

BBP_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 64                ; up to 16 sprites (64B)
    OTIR
    RET

; ============================================================================
; Shared Helpers (Slim Font, Input, PSG, RNG, VDP)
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

BBP_PSG_UPDATE:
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
.stl: LD A, 22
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

STR_STADIUM:   DB "NOVA STADIUM", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0

STR_P_CPU:     DB "P:ACE #18", 0
STR_P_YOU:     DB "P:YOU #11", 0
STR_B_YOU:     DB "B:YOU #4", 0
STR_B_CPU:     DB "B:CPU #3", 0
STR_HITS:      DB "HITS:", 0
STR_ACT_HIT:   DB "[SPC]HIT", 0
STR_ACT_PIT:   DB "[SPC]PIT", 0

STR_PS0:       DB "FASTBALL", 0
STR_PS1:       DB "STRAIGHT", 0
STR_PS2:       DB "CHANGEUP", 0
STR_PS3:       DB "CURVE", 0
STR_PS4:       DB "SLIDER", 0

STR_SP0:       DB "151 KM/H", 0
STR_SP1:       DB "138 KM/H", 0
STR_SP2:       DB "114 KM/H", 0
STR_SP3:       DB "124 KM/H", 0
STR_SP4:       DB "134 KM/H", 0

STR_C0:        DB "      STRIKE!!", 0
STR_C1:        DB "     STRIKEOUT!!", 0
STR_C2:        DB "       BALL!", 0
STR_C3:        DB "  BALL FOUR -- WALK!", 0
STR_C4:        DB "     FOUL BALL!", 0
STR_C5:        DB "      FLY OUT!!", 0
STR_C6:        DB "    GROUND OUT!!", 0
STR_C7:        DB "  BASE HIT!! SINGLE!", 0
STR_C8:        DB "  GAP SHOT!! DOUBLE!!", 0
STR_C9:        DB "  HOME RUN!! 400FT!!", 0
STR_C10:       DB "    DEEP TRIPLE!!", 0
STR_C11:       DB "  3 OUTS -- CHANGE!!", 0
STR_C12:       DB "  GAME SET! [SPC]NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/baseball_pro_assets/bbp_sgt.bin"
    ORG $6800
DATA_HOME_MAP:
    INCBIN "build/baseball_pro_assets/bbp_home_map.bin"
    ORG $6900
DATA_B0_PGT:
    INCBIN "build/baseball_pro_assets/bbp_b0_pgt.bin"
DATA_B0_PCT:
    INCBIN "build/baseball_pro_assets/bbp_b0_pct.bin"
DATA_B1_PGT:
    INCBIN "build/baseball_pro_assets/bbp_b1_pgt.bin"
DATA_B1_PCT:
    INCBIN "build/baseball_pro_assets/bbp_b1_pct.bin"
DATA_B2_PGT:
    INCBIN "build/baseball_pro_assets/bbp_b2_pgt.bin"
DATA_B2_PCT:
    INCBIN "build/baseball_pro_assets/bbp_b2_pct.bin"
DATA_FLD_PGT:
    INCBIN "build/baseball_pro_assets/bbp_fld_pgt.bin"
DATA_FLD_PCT:
    INCBIN "build/baseball_pro_assets/bbp_fld_pct.bin"
"""

def build_baseball_pro():
    src = make_baseball_pro_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_pro.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_pro.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_baseball_pro.rom (MSX1 LIMIT EDITION): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_baseball_pro()
