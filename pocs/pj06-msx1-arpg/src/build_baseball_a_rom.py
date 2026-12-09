#!/usr/bin/env python3
"""
PJ06 #10-1A BASEBALL (Option A — Famista-Style 2-Screen Seamless Switch, MSX1 SCREEN 2)
Zero Permanent Bottom Message Box (96% Pure Playfield — Rows 1..23 = 184px!):
  - Screen 0 (Pitch/Bat Closeup):
      * 116px Wide Pitching Lane (Mound y=40 -> Large 24x16 Home Plate y=156!)
      * Large 24x24 BG Pitcher (3-pose animation: Ready -> Leg-Kick Windup -> Delivery, 0 sprites!)
      * Large 16x24 BG Catcher crouched behind Home Plate (0 sprites!)
      * Large 16x24 Sprite Batter (2x3 sprites = max 2/scanline, ZERO flicker!) + 16px Long Wooden Bat!
      * Compact Corner Scoreboard Overlay (Mini 1B/2B/3B Diamond + Green/Yellow/Red BSO Lamps!)
  - Screen 1 (Full-Screen 184px Overhead Stadium Field — instant VRAM swap on CRACK!):
      * Massive Rows 1..23 Stadium with 320/400/320FT Wall, 2-Tone Grass, Symmetric Dirt Diamond,
        3D Ball+Shadow & 5 Dynamic Chasing Fielders, then seamless return to Pitch/Bat Closeup!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_baseball_a_z80():
    return """; PJ06 #10-1A BASEBALL (Option A — Famista 2-Screen Seamless Switch, 32KB Flat ROM)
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

; State: 0=READY, 1=PITCH_FLIGHT, 2=FIELD_PLAY (Screen 1!), 3=RESULT_POPUP, 4=GAME_OVER
G_STATE     EQU $D010
G_VIEW      EQU $D011   ; 0 = BAT/PITCH CLOSEUP, 1 = FULL 184px FIELD!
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
G_PIT_POSE  EQU $D01E   ; 0=Ready, 1=Windup Leg-Kick, 2=Delivery
G_CPU_SW_Y  EQU $D01F
G_HR_FLASH  EQU $D020

P_BAT_X     EQU $D030   ; Batter X (80..112 in Closeup View -> bat spans +16..+32 across 24px Home Plate!)
P_PIT_X     EQU $D031   ; Pitch release X (114..134)

B_X         EQU $D034
B_Y         EQU $D035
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

    ; Upload SGT once (shared by both views!)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $53
    LD (V_RNG), A
    LD A, $B9
    LD (V_RNG2), A
    LD A, $FF
    LD (G_VIEW), A          ; force initial VRAM tileset upload!

    CALL BBA_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BBA_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BBA_CHECK_NEW
    CALL BBA_TICK
    CALL BBA_BUILD_SAT
    CALL BBA_PSG_UPDATE
    JP MAIN_LOOP

; Full-Screen 184px Fielder Home Positions [LF, CF, RF, SS, 2B]
FLD_HOME:
    DB 48,  52
    DB 120, 40
    DB 192, 52
    DB 84,  102
    DB 156, 102

; ============================================================================
; Seamless 2-Screen VRAM Tileset Switcher (Mode 0 = Closeup, Mode 1 = 184px Field!)
; ============================================================================
SWITCH_TO_BAT_VIEW:
    LD A, (G_VIEW)
    OR A
    RET Z
    XOR A
    LD (G_VIEW), A
    DI
    ; Upload 64 Bat-View tiles (512B) to Bank 0, 1, 2 (leaves Top Row 224..255 & Popup 192..223 FREE!)
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT2
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT2
    LD BC, 512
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
BBA_NEW_GAME:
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
    CALL BBA_PREPARE_PITCH
    RET

BBA_PREPARE_PITCH:
    CALL SWITCH_TO_BAT_VIEW
    LD HL, FLD_HOME
    LD DE, RAM_FLD
    LD BC, 10
    LDIR
    LD A, 96                ; Large 16x24 Batter in Left Box -> bat sweet spot spans x=112..136!
    LD (P_BAT_X), A
    LD A, 122
    LD (P_PIT_X), A
    XOR A
    LD (G_STATE), A
    LD (G_SWING_TMR), A
    LD (G_PIT_POSE), A
    LD (B_Z), A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD A, 122
    LD (B_X), A
    LD A, 40
    LD (B_Y), A
    LD A, (G_HALF)
    OR A
    JR NZ, .pp_pit
    LD A, 42                ; Windup cadence: 42..16 ready, 15..1 Leg-Kick windup -> 0 Release!
    LD (G_WAIT_TMR), A
    JR .pp_r
.pp_pit:
    XOR A
    LD (G_WAIT_TMR), A
.pp_r:
    CALL RENDER_BAT_SCREEN
    RET

BBA_CHECK_NEW:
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
    CALL BBA_NEW_GAME
    RET

; ============================================================================
; Main State Machine
; ============================================================================
BBA_TICK:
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
    CALL BBA_NEW_GAME
    RET

ST_READY:
    LD A, (G_HALF)
    OR A
    JR NZ, .sr_pit

    ; TOP (YOU BAT): Smooth Batter Left/Right movement in wide batter's box (82..110)!
    CALL MOVE_BATTER
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    LD A, (HL)
    CP 16
    JR NZ, .sr_c0
    ; Enter High Leg-Kick Windup Pose (Pose 1)!!
    LD A, 1
    LD (G_PIT_POSE), A
    CALL STAMP_PITCHER_POSE_VRAM
    RET
.sr_c0:
    OR A
    RET NZ
    ; RELEASE PITCH (Pose 2)!!
    CALL LAUNCH_CPU_PITCH
    RET

.sr_pit:
    ; BOT (YOU PITCH): Position release X (110..136) + [SPACE] to deliver!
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
    CP 136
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
    CP 82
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
    LD A, 2
    LD (G_PIT_POSE), A
    CALL STAMP_PITCHER_POSE_VRAM
    LD A, 122
    LD (B_X), A
    LD A, 40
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
    LD A, 26                ; Fastball (3.25 px/f across 116px = 35 frames = crisp readable pro speed!)
    LD (B_VY), A
    JR .la
.l1: CP 1
    JR NZ, .l2
    LD A, 20                ; Standard
    LD (B_VY), A
    JR .la
.l2: CP 2
    JR NZ, .l3
    LD A, 14                ; Slow Changeup!
    LD (B_VY), A
    JR .la
.l3: CP 3
    JR NZ, .l4
    LD A, 18                ; Curveball (breaks RIGHT +1)
    LD (B_VY), A
    LD A, 1
    LD (B_CURVE), A
    JR .la
.l4:
    LD A, 20                ; Slider (breaks LEFT -1)
    LD (B_VY), A
    LD A, $FF
    LD (B_CURVE), A
.la:
    CALL NEXT_RNG
    AND 7
    SUB 3
    LD (B_VX), A
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    RET

LAUNCH_PLAYER_PITCH:
    LD A, 2
    LD (G_PIT_POSE), A
    CALL STAMP_PITCHER_POSE_VRAM
    LD A, (P_PIT_X)
    LD (B_X), A
    LD A, 40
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
    ADD A, 150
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
    CALL RENDER_TOP_BAR
    RET

; --- State 1: PITCH_FLIGHT across 116px Closeup Lane (y=40 -> y=166) ---
ST_PITCH_FLIGHT:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .pfm
    LD A, (G_HALF)
    OR A
    JR Z, .pfc
    ; YOU PITCH: live mid-flight Curve / Slider bend!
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
    CP 108
    JR C, .pf_pass
    CP 140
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
    ; Catcher glove at y >= 170!
    LD A, (B_Y)
    CP 170
    RET C

    ; Wide 24px Home Plate Strike Zone: X = 111..136!
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .st_str
    LD A, (B_X)
    CP 111
    JR C, .st_bal
    CP 137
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

; Precision Closeup Bat Contact (Wide Home Plate y=144..166, Bat Sweet-Spot = P_BAT_X + 26!)
CHECK_CLOSEUP_CONTACT:
    LD A, (B_Y)
    CP 144
    JP C, .cc_m
    CP 167
    JP NC, .cc_m
    LD A, (P_BAT_X)
    ADD A, 26               ; Bat sweet-spot X center over 24px Home Plate!
    LD B, A
    LD A, (B_X)
    SUB B
    JR NC, .cc_p
    NEG
.cc_p:
    CP 15                   ; generous 30px bat barrel reach, with inner 6px CRUSHED sweet spot!
    JP NC, .cc_m

    LD (TMP_0), A           ; precision offset (0..14)
    LD A, (B_Y)
    SUB 155                 ; timing (-11..+11): early=pull left, late=push right!
    ADD A, A
    LD (B_VX), A

    LD A, (TMP_0)
    CP 6
    JR C, .cc_hr
    CP 10
    JR C, .cc_ld
    LD A, $F3               ; grounder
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
    LD A, $E4               ; CRUSHED MOONSHOT -> 400FT OVER WALL!
    LD (B_VY), A
    LD A, 13
    LD (B_VZ), A

.cc_sw:
    ; SEAMLESSLY SWAP TO FULL-SCREEN 184px OVERHEAD FIELD VIEW!!
    LD A, 120
    LD (B_X), A
    LD A, 166               ; Home Plate Y in 184px Full Field View!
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
    LD A, 1                 ; Bat CRACK!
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

    ; 3D Ball Gravity (zero signed overflow)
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
    ; Foul check (45-deg lines from (120, 168))
    LD A, (B_Y)
    CP 168
    JR NC, .f_foul
    LD B, A
    LD A, 174
    SUB B
    LD C, A
    LD A, (B_X)
    SUB 120
    JR NC, .f_p
    NEG
.f_p:
    CP C
    JR NC, .f_foul

    ; HOME RUN!! Clears Outfield Wall at Row 2 (B_Y < 18)!
    LD A, (B_Y)
    CP 18
    JR C, .f_hr

    ; Chase with all 5 Fielders!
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
.fxp: CP 7
    JR NC, .fcn
    INC HL
    LD A, (B_Y)
    SUB (HL)
    DEC HL
    JR NC, .fyp
    NEG
.fyp: CP 7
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
    LD A, 4                 ; FOUL BALL!
    LD (G_RES_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

.f_hr:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 4
    CALL ADVANCE_BASES_N
    LD A, 45
    LD (G_HR_FLASH), A
    LD A, 9                 ; HOME RUN!! OVER THE 400FT WALL!!
    LD (G_RES_ID), A
    LD A, 4
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

.f_caught:
    LD A, (B_BOUNCED)
    OR A
    JR Z, .f_fly
    LD A, (B_Y)
    CP 92
    JR C, .f_hit
    LD A, (B_PLAY_TMR)
    CP 38
    JR NC, .f_hit
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 6                 ; GROUND OUT!
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT
.f_fly:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 5                 ; FLY OUT!
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT

.f_hit:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, (B_Y)
    CP 38
    JR C, .fh3
    CP 68
    JR C, .fh2
    LD A, 1
    CALL ADVANCE_BASES_N
    LD A, 7                 ; SINGLE!
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.fh2:
    LD A, 2
    CALL ADVANCE_BASES_N
    LD A, 8                 ; DOUBLE!!
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.fh3:
    LD A, 3
    CALL ADVANCE_BASES_N
    LD A, 10                ; TRIPLE!!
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
    LD A, 11                ; 3 OUTS -- SIDE RETIRED!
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
    CALL UPDATE_BAT_CORNER_BOARD
    JR .sr_pop
.sr_f:
    CALL RENDER_FIELD_SCREEN
.sr_pop:
    CALL FLASH_CALL_BANNER
    RET

ST_RESULT_POPUP:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ

    ; Walk-off check in Bot 3+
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
    JP C, BBA_PREPARE_PITCH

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
    JP BBA_PREPARE_PITCH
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
    JP BBA_PREPARE_PITCH

.end_gm:
    LD A, 4
    LD (G_STATE), A
    LD A, 12                ; FINAL!
    LD (G_RES_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL FLASH_CALL_BANNER
    RET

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
; SCREEN 0 RENDERER: Famista-Style Pitch/Bat Closeup (Rows 1..23 = 184px!!)
; ============================================================================
RENDER_BAT_SCREEN:
    ; Rows 1..16: Two-Tone Mowed Emerald Grass!
    LD B, 1
.bg_r:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.bg_c:
    LD A, C
    AND 2
    LD A, 2
    JR Z, .bg_s
    LD A, 3
.bg_s:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .bg_c
    INC B
    LD A, B
    CP 17
    JR C, .bg_r

    ; Warm Dirt Mound Circle (Rows 2..6, cols 12..19)!
    LD B, 2
.md_l:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 12
    ADD HL, DE
    PUSH BC
    LD B, 8
.md_f: LD (HL), 4
    INC HL
    DJNZ .md_f
    POP BC
    INC B
    LD A, B
    CP 7
    JR C, .md_l
    ; Pitching Rubber on Row 5 cols 14..16
    LD A, 5
    LD (RAM_PNT + 5*32 + 14), A
    LD (RAM_PNT + 5*32 + 15), A
    LD (RAM_PNT + 5*32 + 16), A

    ; Warm Dirt Home Plate Area (Rows 17..23, cols 0..31)!
    LD HL, RAM_PNT + 17*32
    LD DE, RAM_PNT + 17*32 + 1
    LD BC, 7*32 - 1
    LD (HL), 4
    LDIR

    ; Wide Chalk Foul Lines fanning upward from Batter's Box edges (Rows 1..16)!
    LD B, 1
.cf_l:
    LD A, B
    CALL PNT_ROW_HL
    ; Left line slopes from col 0 (Row 9) -> col 7 (Row 16)
    LD A, B
    CP 9
    JR C, .cf_n
    SUB 9
    LD E, A
    LD D, 0
    PUSH HL
    ADD HL, DE
    LD (HL), 52
    POP HL
    ; Right line slopes from col 31 (Row 9) -> col 24 (Row 16)
    LD A, 40
    SUB B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 53
.cf_n:
    INC B
    LD A, B
    CP 17
    JR C, .cf_l

    ; Left Batter's Box (cols 9..13, Rows 17..21) & Right Batter's Box (cols 17..21, Rows 17..21)!
    ; Top horizontal lines (Row 17)
    LD A, 9
    LD (RAM_PNT + 17*32 + 9), A
    LD A, 8
    LD (RAM_PNT + 17*32 + 10), A
    LD (RAM_PNT + 17*32 + 11), A
    LD (RAM_PNT + 17*32 + 12), A
    LD A, 49
    LD (RAM_PNT + 17*32 + 13), A
    LD A, 9
    LD (RAM_PNT + 17*32 + 17), A
    LD A, 8
    LD (RAM_PNT + 17*32 + 18), A
    LD (RAM_PNT + 17*32 + 19), A
    LD (RAM_PNT + 17*32 + 20), A
    LD A, 49
    LD (RAM_PNT + 17*32 + 21), A
    ; Vertical walls (Rows 18..20)
    LD B, 18
.bx_v:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 9
    ADD HL, DE
    LD (HL), 6
    LD DE, 4
    ADD HL, DE
    LD (HL), 7
    LD DE, 4
    ADD HL, DE
    LD (HL), 6
    LD DE, 4
    ADD HL, DE
    LD (HL), 7
    INC B
    LD A, B
    CP 21
    JR C, .bx_v
    ; Bottom horizontal lines (Row 21)
    LD A, 50
    LD (RAM_PNT + 21*32 + 9), A
    LD A, 8
    LD (RAM_PNT + 21*32 + 10), A
    LD (RAM_PNT + 21*32 + 11), A
    LD (RAM_PNT + 21*32 + 12), A
    LD A, 51
    LD (RAM_PNT + 21*32 + 13), A
    LD A, 50
    LD (RAM_PNT + 21*32 + 17), A
    LD A, 8
    LD (RAM_PNT + 21*32 + 18), A
    LD (RAM_PNT + 21*32 + 19), A
    LD (RAM_PNT + 21*32 + 20), A
    LD A, 51
    LD (RAM_PNT + 21*32 + 21), A

    ; LARGE 24x16 WHITE HOME PLATE (Rows 19..20, cols 14..16, tiles 10..15)!
    LD A, 10
    LD (RAM_PNT + 19*32 + 14), A
    LD A, 11
    LD (RAM_PNT + 19*32 + 15), A
    LD A, 12
    LD (RAM_PNT + 19*32 + 16), A
    LD A, 13
    LD (RAM_PNT + 20*32 + 14), A
    LD A, 14
    LD (RAM_PNT + 20*32 + 15), A
    LD A, 15
    LD (RAM_PNT + 20*32 + 16), A

    ; LARGE 16x24 CATCHER crouched behind Home Plate (Rows 21..23, cols 14..15, tiles 43..48)!
    LD A, 43
    LD (RAM_PNT + 21*32 + 14), A
    LD A, 44
    LD (RAM_PNT + 21*32 + 15), A
    LD A, 45
    LD (RAM_PNT + 22*32 + 14), A
    LD A, 46
    LD (RAM_PNT + 22*32 + 15), A
    LD A, 47
    LD (RAM_PNT + 23*32 + 14), A
    LD A, 48
    LD (RAM_PNT + 23*32 + 15), A

    ; LARGE 24x24 PITCHER on Mound (Rows 2..4, cols 14..16)
    CALL STAMP_PITCHER_POSE_PNT

    ; Compact Corner Scoreboard Overlay (Rows 2..6, cols 25..30)
    CALL DRAW_CORNER_BOARD_PNT

    ; Top 1-Row 60-Col Slim Font Bar (Row 0, Bank 0 224..255)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    CALL RENDER_TOP_BAR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Stamp 24x24 Pitcher (3x3 tiles) into RAM_PNT at Rows 2..4, cols 14..16!
STAMP_PITCHER_POSE_PNT:
    LD A, (G_PIT_POSE)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, B                ; pose * 9
    ADD A, 16               ; base tile: 16, 25, or 34
    LD HL, RAM_PNT + 2*32 + 14
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 30
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 30
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    RET

STAMP_PITCHER_POSE_VRAM:
    CALL STAMP_PITCHER_POSE_PNT
    DI
    LD HL, RAM_PNT + 2*32
    LD DE, VRAM_PNT + 2*32
    LD BC, 96
    CALL VDP_LDIRVM
    EI
    RET

DRAW_CORNER_BOARD_PNT:
    ; Black 6x5 corner box (Rows 2..6, cols 25..30)
    LD B, 2
.cb_l:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 25
    ADD HL, DE
    PUSH BC
    LD B, 6
.cb_f: LD (HL), 0
    INC HL
    DJNZ .cb_f
    POP BC
    INC B
    LD A, B
    CP 7
    JR C, .cb_l

    ; Mini Runner Diamond (Rows 2..3, cols 26..29)
    LD A, (G_BASES)
    BIT 1, A
    LD C, 54
    JR Z, .mb2
    LD C, 55
.mb2: LD A, C
    LD (RAM_PNT + 2*32 + 27), A
    LD A, (G_BASES)
    BIT 2, A
    LD C, 54
    JR Z, .mb3
    LD C, 55
.mb3: LD A, C
    LD (RAM_PNT + 3*32 + 26), A
    LD A, (G_BASES)
    BIT 0, A
    LD C, 54
    JR Z, .mb1
    LD C, 55
.mb1: LD A, C
    LD (RAM_PNT + 3*32 + 28), A

    ; Row 4: B + 3 Green Lamps (56/59)
    LD A, 60
    LD (RAM_PNT + 4*32 + 25), A
    LD A, (G_BALLS)
    LD B, A
    LD C, 56
    LD HL, RAM_PNT + 4*32 + 26
    LD D, 3
    CALL FILL_LAMPS_D

    ; Row 5: S + 2 Yellow Lamps (57/59)
    LD A, 61
    LD (RAM_PNT + 5*32 + 25), A
    LD A, (G_STRIKES)
    LD B, A
    LD C, 57
    LD HL, RAM_PNT + 5*32 + 26
    LD D, 2
    CALL FILL_LAMPS_D

    ; Row 6: O + 2 Red Lamps (58/59)
    LD A, 62
    LD (RAM_PNT + 6*32 + 25), A
    LD A, (G_OUTS)
    LD B, A
    LD C, 58
    LD HL, RAM_PNT + 6*32 + 26
    LD D, 2
    CALL FILL_LAMPS_D
    RET

FILL_LAMPS_D:
    ; Fill D slots at HL: first B lit with C, rest unlit (59)
.flp:
    LD A, B
    OR A
    JR Z, .flu
    DEC B
    LD (HL), C
    JR .fln
.flu:
    LD (HL), 59
.fln:
    INC HL
    DEC D
    JR NZ, .flp
    RET

UPDATE_BAT_CORNER_BOARD:
    CALL DRAW_CORNER_BOARD_PNT
    DI
    LD HL, RAM_PNT + 2*32
    LD DE, VRAM_PNT + 2*32
    LD BC, 160
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; SCREEN 1 RENDERER: Full-Screen 184px Overhead Stadium Field (Rows 1..23!!)
; ============================================================================
RENDER_FIELD_SCREEN:
    ; Row 1: Stadium Crowd Bleachers
    LD HL, RAM_PNT + 1*32
    LD B, 16
.fcr: LD (HL), 8
    INC HL
    LD (HL), 9
    INC HL
    DJNZ .fcr

    ; Row 2: Green Outfield Wall + 320 / 400 / 320 Distance Markers!
    LD HL, RAM_PNT + 2*32
    LD DE, RAM_PNT + 2*32 + 1
    LD BC, 31
    LD (HL), 10
    LDIR
    LD A, 24
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 25
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 26
    LD (RAM_PNT + 2*32 + 4), A
    LD A, 27
    LD (RAM_PNT + 2*32 + 14), A
    LD A, 26
    LD (RAM_PNT + 2*32 + 15), A
    LD A, 26
    LD (RAM_PNT + 2*32 + 16), A
    LD A, 24
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 25
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 26
    LD (RAM_PNT + 2*32 + 29), A

    ; Rows 3..23: Massive 21-Row Two-Tone Mowed Outfield Emerald Grass!
    LD B, 3
.fgr:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.fgc:
    LD A, C
    AND 2
    LD A, 4
    JR Z, .fgs
    LD A, 5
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

    ; Warning Track Dirt (Row 3)
    LD HL, RAM_PNT + 3*32
    LD DE, RAM_PNT + 3*32 + 1
    LD BC, 31
    LD (HL), 7
    LDIR

    ; Symmetric Dirt Infield Diamond (Rows 11..22, centered on col 15!)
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
.fiff: LD (HL), 6
    INC HL
    DJNZ .fiff
    POP BC
    POP HL
    INC B
    LD A, B
    CP 23
    JR C, .fif

    ; Inner Emerald Diamond Lawn (Rows 14..18)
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
.figf: LD (HL), 23
    INC HL
    DJNZ .figf
    POP BC
    POP HL
    INC B
    LD A, B
    CP 19
    JR C, .fig

    ; Mound (Row 16 col 15) + Home Plate (Row 21 col 15)
    LD A, 6
    LD (RAM_PNT + 15*32 + 15), A
    LD (RAM_PNT + 16*32 + 14), A
    LD (RAM_PNT + 16*32 + 16), A
    LD (RAM_PNT + 17*32 + 15), A
    LD A, 18
    LD (RAM_PNT + 16*32 + 15), A
    LD A, 19
    LD (RAM_PNT + 21*32 + 15), A

    ; 45-deg Chalk Foul Lines (Rows 6..20 radiating from Home (21, 15))!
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

    ; 1B (16,20), 2B (12,15), 3B (16,10) — Empty (16) or Occupied Runner (17)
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

    ; Top 1-Row Scoreboard (Row 0)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    CALL RENDER_TOP_BAR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

F_INFIELD_SPANS:
    DB 13, 5    ; Row 11
    DB 11, 9    ; Row 12 (2B)
    DB 10, 11   ; Row 13
    DB 9,  13   ; Row 14
    DB 9,  13   ; Row 15
    DB 9,  13   ; Row 16 (3B=10, 1B=20)
    DB 10, 11   ; Row 17
    DB 11, 9    ; Row 18
    DB 12, 7    ; Row 19
    DB 13, 5    ; Row 20
    DB 13, 5    ; Row 21 (Home)
    DB 11, 9    ; Row 22

F_INNER_GRASS:
    DB 14, 3    ; Row 14
    DB 13, 5    ; Row 15
    DB 12, 7    ; Row 16
    DB 13, 5    ; Row 17
    DB 14, 3    ; Row 18

; ============================================================================
; Compact 1-Row Top Scoreboard (Row 0 ONLY!) + Event-Only Popup Call Banner (Row 22)!
; ============================================================================
RENDER_TOP_BAR:
    ; col 0..7   (x=4):   PRO A 1T   (Yellow $B1)
    ; col 8..13  (x=64):  YOU:00     (Cyan   $71)
    ; col 14..19 (x=112): CPU:00     (Red    $91)
    ; col 20..31 (x=160): FASTBALL / YOUR PITCH (White $F1)
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_TOP_A
    CALL APP_STR_DE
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
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU
    CALL APP_STR_DE
    LD A, (G_P_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_RUNS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 112
    CALL SLIM_DRAW_STR

    ; Right slot: Live Pitch Type (or BAT/PITCH role)
    LD A, (G_PITCH_TYP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PITCH_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 160
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 6*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 14)*8
    LD BC, 6*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 20)*8
    LD BC, 12*8
    LD A, $F1
    CALL VDP_FILLVM
    EI
    RET

; Flash 1-Row Call Banner on Row 22 (Bank 2 tiles 192..223) ONLY during play call!
FLASH_CALL_BANNER:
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
    LD B, 24
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    ; Stamp Row 22 PNT directly in VRAM so playfield restores on next pitch!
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

PITCH_TBL:
    DW STR_P0, STR_P1, STR_P2, STR_P3, STR_P4

; ============================================================================
; Sprites:
;   View 0 (Closeup): Large 16x24 Batter (2x3 sprites, strictly 2/scanline!) + 16px Bat + 6x6 Ball!
;   View 1 (Field):   Small 4x4 Ball + Shadow + 5 Dynamic Fielders!
; ============================================================================
BBA_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_VIEW)
    OR A
    JP NZ, .sat_field

    ; --- VIEW 0: CLOSEUP SPRITES ---
    ; 1) Large 6x6 Baseball (Sprite 0) + Shadow (Sprite 1)
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 14             ; 6x6 Large Baseball!
    INC HL
    LD (HL), $0F            ; Pure White
    INC HL

    ; Shadow offset 4px below during flight
    LD A, (G_STATE)
    CP 1
    JR NZ, .no_ps
    LD A, (B_Y)
    ADD A, 4
    LD (HL), A
    INC HL
    LD A, (B_X)
    ADD A, 2
    LD (HL), A
    INC HL
    LD (HL), 15
    INC HL
    LD (HL), $01
    INC HL
.no_ps:
    ; 2) Large 16x24 Batter (6 stacked 8x8 sprites: 2 cols x 3 rows -> max 2 sprites/scanline!)
    ;    Colors: Top (Helmet/Bat) = Cyan/Red, Mid (Jersey) = White, Bot (Pants/Cleats) = Dark Blue!
    LD A, (G_HALF)
    OR A
    LD C, $07               ; YOU Batting = Bright Cyan Helmet
    JR Z, .bc1
    LD C, $08               ; CPU Batting = Red Helmet
.bc1:
    LD A, (G_SWING_TMR)
    OR A
    LD B, 0                 ; Patterns 0..5 (Ready)
    JR Z, .bp1
    LD B, 6                 ; Patterns 6..11 (FULL SWING!)
.bp1:
    ; Row 0 (Y = 140)
    LD D, 139
    LD A, (P_BAT_X)
    LD E, A
    CALL PUT_PAIR_SPR
    ; Row 1 (Y = 148) — Crisp White Jersey!
    LD D, 147
    LD C, $0F
    CALL PUT_PAIR_SPR
    ; Row 2 (Y = 156) — Dark Blue Pants/Cleats!
    LD D, 155
    LD C, $04
    CALL PUT_PAIR_SPR

    ; 3) Extended 16px Long Wooden Bat (2 sprites across Home Plate when Swinging!)
    LD A, (G_SWING_TMR)
    OR A
    JP Z, .sat_done
    LD (HL), 147
    INC HL
    LD A, (P_BAT_X)
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), 12             ; Bat Left
    INC HL
    LD (HL), $0B            ; Bright Yellow Wood
    INC HL
    LD (HL), 147
    INC HL
    LD A, (P_BAT_X)
    ADD A, 24
    LD (HL), A
    INC HL
    LD (HL), 13             ; Bat Right Barrel!
    INC HL
    LD (HL), $0B
    INC HL
    JP .sat_done

.sat_field:
    ; --- VIEW 1: FULL 184px FIELD SPRITES ---
    ; Ball elevated by B_Z
    LD A, (B_Y)
    LD B, A
    LD A, (B_Z)
    SRL A
    LD C, A
    LD A, B
    SUB C
    CP 10
    JR NC, .fby
    LD A, 10
.fby:
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 17             ; 4x4 Overhead Ball
    INC HL
    LD A, (G_HR_FLASH)
    AND 4
    LD A, $0F
    JR Z, .fbc
    LD A, $0B
.fbc:
    LD (HL), A
    INC HL

    ; Shadow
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
    LD (HL), 15
    INC HL
    LD (HL), $01
    INC HL
.fnsh:
    ; 5 Dynamic Fielders
    LD A, (G_HALF)
    OR A
    LD C, $08               ; CPU Fielding = Red
    JR Z, .ffc
    LD C, $07               ; YOU Fielding = Cyan
.ffc:
    LD DE, RAM_FLD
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
    LD (HL), 16             ; Fielder sprite
    INC HL
    LD (HL), C
    INC HL
    DJNZ .ffsl

.sat_done:
    LD (HL), $D0
    RET

; Emit 2 side-by-side 8x8 sprites at (E, D) and (E+8, D) with patterns B, B+1 and color C!
PUT_PAIR_SPR:
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    INC B
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    INC B
    RET

BBA_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 48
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

BBA_PSG_UPDATE:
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

STR_TOP_A:     DB "PRO-A ", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0
STR_P0:        DB "FASTBALL", 0
STR_P1:        DB "STANDARD", 0
STR_P2:        DB "CHANGEUP", 0
STR_P3:        DB "CURVEBALL", 0
STR_P4:        DB "SLIDER", 0

STR_C0:        DB "STRIKE!!", 0
STR_C1:        DB "STRIKE THREE -- OUT!!", 0
STR_C2:        DB "BALL!", 0
STR_C3:        DB "BALL FOUR -- WALK!!", 0
STR_C4:        DB "FOUL BALL!", 0
STR_C5:        DB "FLY BALL CAUGHT -- OUT!!", 0
STR_C6:        DB "GROUND OUT AT FIRST!!", 0
STR_C7:        DB "BASE HIT!! CLEAN SINGLE!!", 0
STR_C8:        DB "GAP SHOT!! STAND-UP DOUBLE!!", 0
STR_C9:        DB "HOME RUN!! OVER THE 400FT WALL!!", 0
STR_C10:       DB "DEEP TO THE WALL!! TRIPLE!!", 0
STR_C11:       DB "THREE OUTS -- CHANGE SIDES!!", 0
STR_C12:       DB "GAME OVER!! PRESS [SPACE] NEW GAME!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/baseball_a_assets/bba_sgt.bin"
    ORG $6400
DATA_BAT_PGT:
    INCBIN "build/baseball_a_assets/bba_bat_pgt.bin"
DATA_BAT_PCT:
    INCBIN "build/baseball_a_assets/bba_bat_pct.bin"
DATA_FLD_PGT:
    INCBIN "build/baseball_a_assets/bba_fld_pgt.bin"
DATA_FLD_PCT:
    INCBIN "build/baseball_a_assets/bba_fld_pct.bin"
"""

def build_baseball_a():
    src = make_baseball_a_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_a.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_a.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_baseball_a.rom (Option A): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_baseball_a()
