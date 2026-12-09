#!/usr/bin/env python3
"""
PJ06 #10-1B BASEBALL (Option B — Catcher-Behind 3D Perspective + 4-Scale Zooming Ball + 2D Meet!)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, Zero Permanent Bottom Message Box — 96% Pure Playfield!):
  - Screen 0 (Catcher-Behind 3D Perspective Bat/Pitch View):
      * Night-Game Stadium Sky + Twin Glowing Floodlights + Crowd Stands + Green Fence + Batter's Eye!
      * Far Mound Pitcher (16x24 BG 3-pose Windup -> Delivery, ZERO sprites!)
      * Huge 24x48 Foreground Batter (18 BG tiles Ready -> Explosive Full Swing, ZERO sprites!)
      * Transparent 32x32px 3D Strike Zone hovering over Wide Home Plate!
      * 4-Stage Zooming Baseball (2x2 -> 4x4 -> 6x6 -> 8x8 Seamed Impact Ball!) with real vertical
        FORKBALL drop, CURVEBALL diagonal break, SLIDER horizontal break, FASTBALL & CHANGEUP!
      * Full 2D Meet Reticle (UP/DOWN/LEFT/RIGHT across the Strike Zone!) — nail high heat or diving forks!
      * Compact Corner Scoreboard Overlay (Mini 1B/2B/3B Diamond + Green/Yellow/Red BSO Lamps!)
  - Screen 1 (Full-Screen 184px Overhead Stadium Field — instant VRAM swap on CRACK!):
      * Watch your 2D sweet-spot blast soar over the 400FT wall with 5 chasing fielders, then swap right back!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_baseball_b_z80():
    return """; PJ06 #10-1B BASEBALL (Option B — Catcher-Behind 3D Perspective + 2D Meet + 2-Screen Switch!)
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

; State: 0=READY, 1=PITCH_ZOOM, 2=FIELD_PLAY, 3=RESULT_POPUP, 4=GAME_OVER
G_STATE     EQU $D010
G_VIEW      EQU $D011   ; 0 = 3D BEHIND-CATCHER, 1 = 184px FIELD
G_INN       EQU $D012
G_HALF      EQU $D013   ; 0=TOP (YOU BAT), 1=BOT (YOU PITCH)
G_BALLS     EQU $D014
G_STRIKES   EQU $D015
G_OUTS      EQU $D016
G_BASES     EQU $D017
G_P_RUNS    EQU $D018
G_C_RUNS    EQU $D019
G_WAIT_TMR  EQU $D01A
G_RES_ID    EQU $D01B
G_PITCH_TYP EQU $D01C   ; 0=FASTBALL, 1=FORKBALL, 2=CURVEBALL, 3=SLIDER, 4=CHANGEUP
G_SWING_TMR EQU $D01D
G_PIT_POSE  EQU $D01E   ; 0=Set, 1=Windup, 2=Release
G_BAT_POSE  EQU $D01F   ; 0=Ready, 1=Swing
G_CPU_SW_D  EQU $D020   ; CPU swing trigger Depth (38..46 or $FF)
G_HR_FLASH  EQU $D021

; 2D Meet / Pitch Target Reticle inside 3D Strike Zone (X=104..144, Y=104..140; SZ = 112..143, 112..143!)
P_CUR_X     EQU $D030
P_CUR_Y     EQU $D031

; 3D Pitch Depth (0 = Pitcher Mound -> 48 = Home Plate Impact!) + Screen X, Y + 2D Break!
B_DEPTH     EQU $D032   ; 0..48
B_DSPD      EQU $D033   ; Depth advance speed (1..2 per frame via accumulator)
B_SUB_D     EQU $D02F
B_X         EQU $D034   ; Screen X (or Field X)
B_Y         EQU $D035   ; Screen Y (or Field Y)
B_Z         EQU $D036   ; Field Height Z
B_VX        EQU $D037   ; Signed 1/8 px/f
B_VY        EQU $D038   ; Signed 1/8 px/f
B_VZ        EQU $D039
B_SUB_X     EQU $D03A
B_SUB_Y     EQU $D03B
B_SUB_Z     EQU $D03C
B_BRK_X     EQU $D03D   ; Signed horizontal break (Curve/Slider)
B_BRK_Y     EQU $D03E   ; Signed vertical drop (Forkball / Curve!)
B_BOUNCED   EQU $D03F
B_PLAY_TMR  EQU $D04A

RAM_FLD     EQU $D040   ; 5 fielders x (X, Y) = $D040..$D049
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

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $6D
    LD (V_RNG), A
    LD A, $95
    LD (V_RNG2), A
    LD A, $FF
    LD (G_VIEW), A

    CALL BBB_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BBB_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BBB_CHECK_NEW
    CALL BBB_TICK
    CALL BBB_BUILD_SAT
    CALL BBB_PSG_UPDATE
    JP MAIN_LOOP

FLD_HOME:
    DB 48,  52
    DB 120, 40
    DB 192, 52
    DB 84,  102
    DB 156, 102

; ============================================================================
; Seamless 2-Screen VRAM Tileset Switcher (Mode 0 = 3D Behind-Catcher, Mode 1 = 184px Field)
; ============================================================================
SWITCH_TO_3D_VIEW:
    LD A, (G_VIEW)
    OR A
    RET Z
    XOR A
    LD (G_VIEW), A
    DI
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT0
    LD BC, 768
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT0
    LD BC, 768
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT1
    LD BC, 768
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT1
    LD BC, 768
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PGT
    LD DE, VRAM_PGT2
    LD BC, 768
    CALL VDP_LDIRVM
    LD HL, DATA_BAT_PCT
    LD DE, VRAM_PCT2
    LD BC, 768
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
BBB_NEW_GAME:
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
    CALL BBB_PREPARE_PITCH
    RET

BBB_PREPARE_PITCH:
    CALL SWITCH_TO_3D_VIEW
    LD HL, FLD_HOME
    LD DE, RAM_FLD
    LD BC, 10
    LDIR
    LD A, 124               ; Center 2D Meet Reticle dead center of 3D Strike Zone!
    LD (P_CUR_X), A
    LD A, 124
    LD (P_CUR_Y), A
    XOR A
    LD (G_STATE), A
    LD (G_SWING_TMR), A
    LD (G_PIT_POSE), A
    LD (G_BAT_POSE), A
    LD (B_DEPTH), A
    LD (B_Z), A
    LD (B_BOUNCED), A
    LD (B_PLAY_TMR), A
    LD A, 124
    LD (B_X), A
    LD A, 76
    LD (B_Y), A
    LD A, (G_HALF)
    OR A
    JR NZ, .pp_p
    LD A, 40
    LD (G_WAIT_TMR), A
    JR .pp_r
.pp_p:
    XOR A
    LD (G_WAIT_TMR), A
.pp_r:
    CALL RENDER_3D_SCREEN
    RET

BBB_CHECK_NEW:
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
    CALL BBB_NEW_GAME
    RET

; ============================================================================
; Main State Machine (2D Meet Reticle + 4-Scale Zooming Pitch + 184px Field!)
; ============================================================================
BBB_TICK:
    LD A, (G_SWING_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (G_SWING_TMR), A
    JR NZ, .t1
    ; Swing finished -> return FG Batter BG back to Ready pose if still in 3D view!
    LD A, (G_VIEW)
    OR A
    JR NZ, .t1
    XOR A
    LD (G_BAT_POSE), A
    CALL STAMP_FG_BATTER_VRAM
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
    JP Z, ST_PITCH_ZOOM
    CP 2
    JP Z, ST_FIELD_PLAY
    CP 3
    JP Z, ST_RESULT_POPUP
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
    CALL BBB_NEW_GAME
    RET

MOVE_2D_CURSOR:
    ; Smooth 2px/f 2D cursor inside 3D Strike Zone & surrounding ball zone (X=102..146, Y=102..144)!
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (P_CUR_X)
    CP 104
    JR C, .mr
    SUB 2
    LD (P_CUR_X), A
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (P_CUR_X)
    CP 144
    JR NC, .mu
    ADD A, 2
    LD (P_CUR_X), A
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (P_CUR_Y)
    CP 104
    JR C, .md
    SUB 2
    LD (P_CUR_Y), A
.md:
    LD A, (V_KEY_D)
    OR A
    RET Z
    LD A, (P_CUR_Y)
    CP 142
    RET NC
    ADD A, 2
    LD (P_CUR_Y), A
    RET

ST_READY:
    CALL MOVE_2D_CURSOR
    LD A, (G_HALF)
    OR A
    JR NZ, .sr_p

    ; TOP (YOU BAT): CPU Pitcher winds up -> throws with real 2D break!
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    LD A, (HL)
    CP 16
    JR NZ, .sr_c
    LD A, 1
    LD (G_PIT_POSE), A
    CALL STAMP_FAR_PITCHER_VRAM
    RET
.sr_c:
    OR A
    RET NZ
    CALL LAUNCH_CPU_3D_PITCH
    RET

.sr_p:
    ; BOT (YOU PITCH): Aim 2D Reticle anywhere in/around Strike Zone + [SPACE] to deliver!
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
    CALL LAUNCH_PLAYER_3D_PITCH
    RET

LAUNCH_CPU_3D_PITCH:
    LD A, 2
    LD (G_PIT_POSE), A
    CALL STAMP_FAR_PITCHER_VRAM
    LD A, 124
    LD (B_X), A
    LD A, 76
    LD (B_Y), A
    XOR A
    LD (B_DEPTH), A
    LD (B_SUB_D), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_BRK_X), A
    LD (B_BRK_Y), A

    ; Random 3D pitch type (0=FASTBALL, 1=FORKBALL, 2=CURVEBALL, 3=SLIDER, 4=CHANGEUP)
    CALL NEXT_RNG
    AND 7
    CP 5
    JR C, .lt
    SUB 3
.lt:
    LD (G_PITCH_TYP), A
    ; Base trajectory from Mound (124,76) toward Zone Center (124,124) over ~40 frames -> vy = +10 (1.25 px/f)
    OR A
    JR NZ, .l1
    ; 0: FASTBALL (fast depth zoom 11/8, high heat!)
    LD A, 11
    LD (B_DSPD), A
    LD A, 11
    LD (B_VY), A
    JR .la
.l1: CP 1
    JR NZ, .l2
    ; 1: FORKBALL (starts middle-high, DIVES DOWN hard into low zone / dirt!!)
    LD A, 9
    LD (B_DSPD), A
    LD A, 7
    LD (B_VY), A
    LD A, 2                 ; strong downward fork drop!
    LD (B_BRK_Y), A
    JR .la
.l2: CP 2
    JR NZ, .l3
    ; 2: CURVEBALL (loops down & right!)
    LD A, 8
    LD (B_DSPD), A
    LD A, 7
    LD (B_VY), A
    LD A, 1
    LD (B_BRK_X), A
    LD A, 1
    LD (B_BRK_Y), A
    JR .la
.l3: CP 3
    JR NZ, .l4
    ; 3: SLIDER (sharp horizontal cut LEFT!)
    LD A, 9
    LD (B_DSPD), A
    LD A, 10
    LD (B_VY), A
    LD A, $FF
    LD (B_BRK_X), A
    JR .la
.l4:
    ; 4: CHANGEUP (slow floaty zoom!)
    LD A, 6
    LD (B_DSPD), A
    LD A, 7
    LD (B_VY), A
.la:
    ; Slight aim scatter (-4..+3 in B_VX)
    CALL NEXT_RNG
    AND 7
    SUB 4
    LD (B_VX), A
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    RET

LAUNCH_PLAYER_3D_PITCH:
    LD A, 2
    LD (G_PIT_POSE), A
    CALL STAMP_FAR_PITCHER_VRAM
    LD A, 124
    LD (B_X), A
    LD A, 76
    LD (B_Y), A
    XOR A
    LD (B_DEPTH), A
    LD (B_SUB_D), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_BRK_X), A
    LD (B_BRK_Y), A
    LD (G_PITCH_TYP), A     ; starts as FASTBALL until steered mid-flight!
    LD A, 10
    LD (B_DSPD), A
    ; Aim initial VX/VY toward 2D target reticle (P_CUR_X, P_CUR_Y)!
    LD A, (P_CUR_X)
    SUB 124
    SRA A
    SRA A
    LD (B_VX), A
    LD A, (P_CUR_Y)
    SUB 76
    SRL A
    SRL A                   ; ~12 -> 1.5 px/f
    LD (B_VY), A
    ; CPU batter swing depth (38..45 or take $FF)
    CALL NEXT_RNG
    AND 15
    CP 3
    JR C, .ctk
    AND 7
    ADD A, 38
    LD (G_CPU_SW_D), A
    JR .cgo
.ctk:
    LD A, $FF
    LD (G_CPU_SW_D), A
.cgo:
    LD A, 1
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    RET

; --- State 1: 3D ZOOMING PITCH FLIGHT (Depth 0 -> 48!) ---
ST_PITCH_ZOOM:
    ; Advance Depth B_DEPTH (0..48) using 1/8 fixed-point B_DSPD
    LD A, (B_SUB_D)
    LD HL, B_DSPD
    ADD A, (HL)
    LD B, A
    AND 7
    LD (B_SUB_D), A
    LD A, B
    SRL A
    SRL A
    SRL A
    LD HL, B_DEPTH
    ADD A, (HL)
    LD (HL), A

    ; Apply 2D Pitch Break every 4 frames (stronger in second half for authentic late bite!)
    LD A, (V_FRAME)
    AND 3
    JR NZ, .pz_mv
    LD A, (G_HALF)
    OR A
    JR Z, .pz_cb
    ; YOU PITCH: Live mid-flight 2D steering ([DOWN]=FORKBALL, [L]=SLIDER, [R]=CURVE)!
    LD A, (V_KEY_D)
    OR A
    JR Z, .pz_pl
    LD HL, B_VY
    INC (HL)
    INC (HL)
    LD A, 1
    LD (G_PITCH_TYP), A     ; FORKBALL!
.pz_pl:
    LD A, (V_KEY_L)
    OR A
    JR Z, .pz_pr
    LD HL, B_VX
    DEC (HL)
    LD A, 3
    LD (G_PITCH_TYP), A     ; SLIDER!
.pz_pr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .pz_mv
    LD HL, B_VX
    INC (HL)
    LD A, 2
    LD (G_PITCH_TYP), A     ; CURVE!
    JR .pz_mv

.pz_cb:
    ; Late-breaking CPU pitch once B_DEPTH >= 16!
    LD A, (B_DEPTH)
    CP 16
    JR C, .pz_mv
    LD A, (B_BRK_X)
    LD HL, B_VX
    ADD A, (HL)
    LD (HL), A
    LD A, (B_BRK_Y)
    LD HL, B_VY
    ADD A, (HL)
    LD (HL), A

.pz_mv:
    CALL STEP_BALL_XY

    LD A, (G_HALF)
    OR A
    JR NZ, .pz_cpu

    ; TOP (YOU BAT): Move 2D Meet Reticle + [SPACE] SWING!
    CALL MOVE_2D_CURSOR
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .pz_pass
    LD A, C
    OR A
    JR NZ, .pz_pass
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .pz_pass
    ; TRIGGER HUGE 24x48 FG BATTER SWING!!
    LD A, 12
    LD (G_SWING_TMR), A
    LD A, 1
    LD (G_BAT_POSE), A
    CALL STAMP_FG_BATTER_VRAM
    LD A, 6
    CALL PLAY_SFX
    CALL CHECK_2D_MEET_CONTACT
    RET C
    JR .pz_pass

.pz_cpu:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (B_DEPTH)
    LD HL, G_CPU_SW_D
    CP (HL)
    JR C, .pz_pass
    LD A, (HL)
    CP $FF
    JR Z, .pz_pass
    ; CPU only swings if ball is near Strike Zone!
    LD A, (B_X)
    CP 104
    JR C, .pz_pass
    CP 148
    JR NC, .pz_pass
    LD A, (B_Y)
    CP 104
    JR C, .pz_pass
    CP 148
    JR NC, .pz_pass
    LD A, $FF
    LD (G_CPU_SW_D), A
    LD A, 12
    LD (G_SWING_TMR), A
    LD A, 1
    LD (G_BAT_POSE), A
    CALL STAMP_FG_BATTER_VRAM
    LD A, 6
    CALL PLAY_SFX
    ; CPU aims near center -> check contact
    CALL CHECK_2D_MEET_CONTACT
    RET C

.pz_pass:
    ; Ball crossed Home Plate (B_DEPTH >= 48)?
    LD A, (B_DEPTH)
    CP 48
    RET C

    ; Evaluate 3D Strike Zone (X=110..144, Y=110..144 — 34x34px authentic 2D box!)
    LD A, (G_SWING_TMR)
    OR A
    JR NZ, .z_str
    LD A, (B_X)
    CP 110
    JR C, .z_bal
    CP 145
    JR NC, .z_bal
    LD A, (B_Y)
    CP 110
    JR C, .z_bal
    CP 145
    JR NC, .z_bal
.z_str:
    LD HL, G_STRIKES
    INC (HL)
    LD A, (HL)
    CP 3
    JR NC, .z_k
    LD A, 0
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.z_k:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD A, 1
    LD (G_RES_ID), A
    LD A, 2
    CALL PLAY_SFX
    JP RECORD_OUT
.z_bal:
    LD HL, G_BALLS
    INC (HL)
    LD A, (HL)
    CP 4
    JR NC, .z_bb
    LD A, 2
    LD (G_RES_ID), A
    LD A, 6
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP
.z_bb:
    XOR A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    CALL ADVANCE_WALK
    LD A, 3
    LD (G_RES_ID), A
    LD A, 3
    CALL PLAY_SFX
    JP SHOW_RESULT_POPUP

; TRUE 2D MEET CONTACT CHECK (Depth 36..47 + |B_X - P_CUR_X| <= 12 + |B_Y - P_CUR_Y| <= 12!)
CHECK_2D_MEET_CONTACT:
    LD A, (B_DEPTH)
    CP 36
    JP C, .m2_no
    CP 48
    JP NC, .m2_no

    LD A, (B_X)
    LD HL, P_CUR_X
    SUB (HL)
    JR NC, .m2x
    NEG
.m2x:
    CP 13
    JP NC, .m2_no
    LD (TMP_0), A           ; |dx|

    LD A, (B_Y)
    LD HL, P_CUR_Y
    SUB (HL)
    JR NC, .m2y
    NEG
.m2y:
    CP 13
    JP NC, .m2_no
    LD (TMP_1), A           ; |dy|

    ; Combined 2D meet precision = |dx| + |dy| (0..24)!
    LD HL, TMP_0
    ADD A, (HL)
    LD (TMP_2), A

    ; Pull/Push direction from Depth timing (B_DEPTH - 42)!
    LD A, (B_DEPTH)
    SUB 42
    ADD A, A
    LD (B_VX), A

    ; 2D Sweet-spot (dx+dy <= 8) -> CRUSHED 400FT HOME RUN!
    LD A, (TMP_2)
    CP 9
    JR C, .m2_hr
    CP 16
    JR C, .m2_ld
    LD A, $F3
    LD (B_VY), A
    LD A, 5
    LD (B_VZ), A
    JR .m2_go
.m2_ld:
    LD A, $EC
    LD (B_VY), A
    LD A, 9
    LD (B_VZ), A
    JR .m2_go
.m2_hr:
    LD A, $E4
    LD (B_VY), A
    LD A, 13
    LD (B_VZ), A

.m2_go:
    ; SEAMLESSLY SWAP FROM 3D PERSPECTIVE TO FULL 184px OVERHEAD FIELD!!
    LD A, 120
    LD (B_X), A
    LD A, 166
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
.m2_no:
    OR A
    RET

; --- State 2: FULL 184px FIELD PLAY (Identical Proven 3D Physics & 5-Fielder Chase!) ---
ST_FIELD_PLAY:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, B_PLAY_TMR
    INC (HL)
    CALL STEP_BALL_XY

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

    LD A, (B_Y)
    CP 18
    JR C, .f_hr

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
    LD A, 4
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
    CP 92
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
    LD A, (B_Y)
    CP 38
    JR C, .fh3
    CP 68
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
    CALL UPDATE_3D_CORNER_BOARD
    JR .sr_p
.sr_f:
    CALL RENDER_FIELD_SCREEN
.sr_p:
    CALL FLASH_CALL_BANNER
    RET

ST_RESULT_POPUP:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    LD A, (G_HALF)
    OR A
    JR Z, .rp3
    LD A, (G_INN)
    CP 3
    JR C, .rp3
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .endg
.rp3:
    LD A, (G_OUTS)
    CP 3
    JP C, BBB_PREPARE_PITCH
    XOR A
    LD (G_OUTS), A
    LD (G_BALLS), A
    LD (G_STRIKES), A
    LD (G_BASES), A
    LD A, (G_HALF)
    OR A
    JR NZ, .eoi
    LD A, (G_INN)
    CP 3
    JR C, .gb
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR C, .endg
.gb:
    LD A, 1
    LD (G_HALF), A
    JP BBB_PREPARE_PITCH
.eoi:
    LD A, (G_INN)
    CP 3
    JR C, .ni
    LD A, (G_P_RUNS)
    LD HL, G_C_RUNS
    CP (HL)
    JR NZ, .endg
.ni:
    LD HL, G_INN
    INC (HL)
    XOR A
    LD (G_HALF), A
    JP BBB_PREPARE_PITCH
.endg:
    LD A, 4
    LD (G_STATE), A
    LD A, 12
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
; SCREEN 0 RENDERER: Night-Game Catcher-Behind 3D Perspective (Rows 1..23!!)
; ============================================================================
RENDER_3D_SCREEN:
    ; Rows 1..4: Night Stadium Sky (tile 2) + Twin Glowing Floodlights (tile 3)!
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 4*32 - 1
    LD (HL), 2
    LDIR
    ; Left Floodlight Bank (Rows 2..3, cols 4..6) & Right Bank (Rows 2..3, cols 25..27)
    LD A, 3
    LD (RAM_PNT + 2*32 + 4), A
    LD (RAM_PNT + 2*32 + 5), A
    LD (RAM_PNT + 2*32 + 6), A
    LD (RAM_PNT + 2*32 + 25), A
    LD (RAM_PNT + 2*32 + 26), A
    LD (RAM_PNT + 2*32 + 27), A

    ; Row 5: Stadium Upper Bleachers (tile 4)
    LD HL, RAM_PNT + 5*32
    LD DE, RAM_PNT + 5*32 + 1
    LD BC, 31
    LD (HL), 4
    LDIR

    ; Rows 6..7: Green Outfield Fence (tile 5) + Dark Center Batter's Eye (tile 6, cols 12..19)!
    LD HL, RAM_PNT + 6*32
    LD DE, RAM_PNT + 6*32 + 1
    LD BC, 63
    LD (HL), 5
    LDIR
    LD HL, RAM_PNT + 6*32 + 12
    LD B, 8
.be1: LD (HL), 6
    INC HL
    DJNZ .be1
    LD HL, RAM_PNT + 7*32 + 12
    LD B, 8
.be2: LD (HL), 6
    INC HL
    DJNZ .be2

    ; Rows 8..16: Perspective Two-Tone Emerald Grass Field (tiles 7/8)!
    LD B, 8
.g3_r:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.g3_c:
    LD A, C
    AND 2
    LD A, 7
    JR Z, .g3_s
    LD A, 8
.g3_s:
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .g3_c
    INC B
    LD A, B
    CP 17
    JR C, .g3_r

    ; Far Pitcher's Mound Dirt Hill (Rows 10..11, cols 13..18) + Rubber (Row 10, cols 15..16)!
    LD HL, RAM_PNT + 10*32 + 13
    LD B, 6
.m31: LD (HL), 9
    INC HL
    DJNZ .m31
    LD HL, RAM_PNT + 11*32 + 12
    LD B, 8
.m32: LD (HL), 9
    INC HL
    DJNZ .m32
    LD A, 10
    LD (RAM_PNT + 11*32 + 15), A
    LD (RAM_PNT + 11*32 + 16), A

    ; Rows 17..23: Foreground Warm Dirt Home Plate Area (tile 9) + Wide Home Plate (Row 20, cols 14..17)!
    LD HL, RAM_PNT + 17*32
    LD DE, RAM_PNT + 17*32 + 1
    LD BC, 7*32 - 1
    LD (HL), 9
    LDIR
    LD A, 11
    LD (RAM_PNT + 20*32 + 14), A
    LD (RAM_PNT + 20*32 + 15), A
    LD (RAM_PNT + 20*32 + 16), A
    LD (RAM_PNT + 20*32 + 17), A

    ; TRANSPARENT 32x32px 3D STRIKE ZONE BOX (Rows 14..17, cols 14..17)!
    LD A, 12
    LD (RAM_PNT + 14*32 + 14), A    ; TL
    LD A, 14
    LD (RAM_PNT + 14*32 + 15), A
    LD (RAM_PNT + 14*32 + 16), A
    LD A, 13
    LD (RAM_PNT + 14*32 + 17), A    ; TR
    LD A, 18
    LD (RAM_PNT + 15*32 + 14), A
    LD (RAM_PNT + 16*32 + 14), A
    LD A, 19
    LD (RAM_PNT + 15*32 + 17), A
    LD (RAM_PNT + 16*32 + 17), A
    LD A, 83
    LD (RAM_PNT + 15*32 + 15), A    ; Subtle inner crosshair dots
    LD (RAM_PNT + 15*32 + 16), A
    LD (RAM_PNT + 16*32 + 15), A
    LD (RAM_PNT + 16*32 + 16), A
    LD A, 15
    LD (RAM_PNT + 17*32 + 14), A    ; BL (on dirt!)
    LD A, 17
    LD (RAM_PNT + 17*32 + 15), A
    LD (RAM_PNT + 17*32 + 16), A
    LD A, 16
    LD (RAM_PNT + 17*32 + 17), A    ; BR

    ; Stamp Far Mound Pitcher (16x24 at Rows 8..10, cols 15..16)
    CALL STAMP_FAR_PITCHER_PNT
    ; Stamp HUGE 24x48 Foreground Batter (Rows 14..19, cols 8..10)
    CALL STAMP_FG_BATTER_PNT
    ; Stamp Compact Corner Scoreboard Box (Rows 8..12, cols 25..30)
    CALL DRAW_3D_CORNER_PNT

    ; Row 0: 1-Row Top Scoreboard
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

STAMP_FAR_PITCHER_PNT:
    LD A, (G_PIT_POSE)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A                ; pose * 6
    ADD A, 20               ; tiles 20, 26, or 32
    LD HL, RAM_PNT + 8*32 + 15
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    RET

STAMP_FAR_PITCHER_VRAM:
    CALL STAMP_FAR_PITCHER_PNT
    DI
    LD HL, RAM_PNT + 8*32
    LD DE, VRAM_PNT + 8*32
    LD BC, 96
    CALL VDP_LDIRVM
    EI
    RET

STAMP_FG_BATTER_PNT:
    LD A, (G_BAT_POSE)
    OR A
    LD A, 38                ; Ready (38..55)
    JR Z, .fb_g
    LD A, 56                ; Swing (56..73)
.fb_g:
    LD HL, RAM_PNT + 14*32 + 8
    LD B, 6                 ; 6 rows x 3 cols = 18 tiles!
.fb_l:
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
    DJNZ .fb_l
    RET

STAMP_FG_BATTER_VRAM:
    CALL STAMP_FG_BATTER_PNT
    DI
    LD HL, RAM_PNT + 14*32
    LD DE, VRAM_PNT + 14*32
    LD BC, 192
    CALL VDP_LDIRVM
    EI
    RET

DRAW_3D_CORNER_PNT:
    LD B, 8
.c3_l:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 25
    ADD HL, DE
    PUSH BC
    LD B, 6
.c3_f: LD (HL), 0
    INC HL
    DJNZ .c3_f
    POP BC
    INC B
    LD A, B
    CP 13
    JR C, .c3_l

    ; Mini Diamond (Rows 8..9)
    LD A, (G_BASES)
    BIT 1, A
    LD C, 74
    JR Z, .m3b2
    LD C, 75
.m3b2: LD A, C
    LD (RAM_PNT + 8*32 + 27), A
    LD A, (G_BASES)
    BIT 2, A
    LD C, 74
    JR Z, .m3b3
    LD C, 75
.m3b3: LD A, C
    LD (RAM_PNT + 9*32 + 26), A
    LD A, (G_BASES)
    BIT 0, A
    LD C, 74
    JR Z, .m3b1
    LD C, 75
.m3b1: LD A, C
    LD (RAM_PNT + 9*32 + 28), A

    ; Row 10: B + 3 Lamps (76/79)
    LD A, 80
    LD (RAM_PNT + 10*32 + 25), A
    LD A, (G_BALLS)
    LD B, A
    LD C, 76
    LD HL, RAM_PNT + 10*32 + 26
    LD D, 3
    CALL FILL_LAMPS_D

    ; Row 11: S + 2 Lamps (77/79)
    LD A, 81
    LD (RAM_PNT + 11*32 + 25), A
    LD A, (G_STRIKES)
    LD B, A
    LD C, 77
    LD HL, RAM_PNT + 11*32 + 26
    LD D, 2
    CALL FILL_LAMPS_D

    ; Row 12: O + 2 Lamps (78/79)
    LD A, 82
    LD (RAM_PNT + 12*32 + 25), A
    LD A, (G_OUTS)
    LD B, A
    LD C, 78
    LD HL, RAM_PNT + 12*32 + 26
    LD D, 2
    CALL FILL_LAMPS_D
    RET

FILL_LAMPS_D:
.flp:
    LD A, B
    OR A
    JR Z, .flu
    DEC B
    LD (HL), C
    JR .fln
.flu: LD (HL), 79
.fln: INC HL
    DEC D
    JR NZ, .flp
    RET

UPDATE_3D_CORNER_BOARD:
    CALL DRAW_3D_CORNER_PNT
    DI
    LD HL, RAM_PNT + 8*32
    LD DE, VRAM_PNT + 8*32
    LD BC, 160
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; SCREEN 1 RENDERER: Full 184px Overhead Stadium Field (Shared Architecture!)
; ============================================================================
RENDER_FIELD_SCREEN:
    LD HL, RAM_PNT + 1*32
    LD B, 16
.fcr: LD (HL), 8
    INC HL
    LD (HL), 9
    INC HL
    DJNZ .fcr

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
.fgs: LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .fgc
    INC B
    LD A, B
    CP 24
    JR C, .fgr

    LD HL, RAM_PNT + 3*32
    LD DE, RAM_PNT + 3*32 + 1
    LD BC, 31
    LD (HL), 7
    LDIR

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

    LD A, 6
    LD (RAM_PNT + 15*32 + 15), A
    LD (RAM_PNT + 16*32 + 14), A
    LD (RAM_PNT + 16*32 + 16), A
    LD (RAM_PNT + 17*32 + 15), A
    LD A, 18
    LD (RAM_PNT + 16*32 + 15), A
    LD A, 19
    LD (RAM_PNT + 21*32 + 15), A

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
    DB 13, 5
    DB 11, 9
    DB 10, 11
    DB 9,  13
    DB 9,  13
    DB 9,  13
    DB 10, 11
    DB 11, 9
    DB 12, 7
    DB 13, 5
    DB 13, 5
    DB 11, 9

F_INNER_GRASS:
    DB 14, 3
    DB 13, 5
    DB 12, 7
    DB 13, 5
    DB 14, 3

; ============================================================================
; Top 1-Row Scoreboard & Event-Only Call Popup Banner
; ============================================================================
RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_TOP_B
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
;   View 0 (3D Behind-Catcher): 4-Stage Zooming Ball (2x2->4x4->6x6->8x8 Seamed!)
;                               + 16x16 2D Meet Reticle + Bat Blur across Zone!
;   View 1 (184px Field):       Small Ball + Shadow + 5 Dynamic Fielders!
; ============================================================================
BBB_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_VIEW)
    OR A
    JP NZ, .sat_field

    ; 1) 4-Stage Zooming Baseball (Sprite 0 — visible during PITCH_ZOOM!)
    LD A, (G_STATE)
    CP 1
    JR NZ, .no_zb
    LD A, (B_Y)
    SUB 4
    LD (HL), A
    INC HL
    LD A, (B_X)
    SUB 4
    LD (HL), A
    INC HL
    ; Map B_DEPTH (0..48) -> Sprite Pattern 0 (2x2), 1 (4x4), 2 (6x6), 3 (8x8 Seamed!)
    LD A, (B_DEPTH)
    CP 12
    LD C, 0
    JR C, .zp
    CP 24
    LD C, 1
    JR C, .zp
    CP 36
    LD C, 2
    JR C, .zp
    LD C, 3                 ; IMPACT 8x8 SEAMED BASEBALL!!
.zp:
    LD (HL), C
    INC HL
    LD (HL), $0F            ; Pure White!
    INC HL
.no_zb:

    ; 2) 16x16 2D Meet Reticle / Pitch Target (4 corner brackets centered on P_CUR_X, P_CUR_Y!)
    LD A, (P_CUR_Y)
    SUB 8
    LD D, A                 ; top Y
    LD A, (P_CUR_X)
    SUB 8
    LD E, A                 ; left X
    LD A, (V_FRAME)
    AND 8
    LD C, $0B               ; Bright Yellow
    JR Z, .rc1
    LD C, $07               ; Cyan pulse
.rc1:
    ; TL (4), TR (5), BL (6), BR (7) — strictly 2 sprites per scanline!
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), C
    INC HL
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), C
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), C
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), C
    INC HL

    ; 3) Bat Swing Blur Streak right across P_CUR_Y during swing frames!
    LD A, (G_SWING_TMR)
    OR A
    JP Z, .sat_dn
    LD A, (P_CUR_Y)
    SUB 4
    LD (HL), A
    INC HL
    LD (HL), 112
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), $0B
    INC HL
    LD A, (P_CUR_Y)
    SUB 4
    LD (HL), A
    INC HL
    LD (HL), 120
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), $0B
    INC HL
    JP .sat_dn

.sat_field:
    ; View 1: 184px Overhead Field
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
.fby: DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 1              ; 4x4 Ball
    INC HL
    LD A, (G_HR_FLASH)
    AND 4
    LD A, $0F
    JR Z, .fbc
    LD A, $0B
.fbc: LD (HL), A
INC HL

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
    LD (HL), 9              ; Shadow
    INC HL
    LD (HL), $01
    INC HL
.fnsh:
    LD A, (G_HALF)
    OR A
    LD C, $08
    JR Z, .ffc
    LD C, $07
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
    LD (HL), 10             ; Fielder
    INC HL
    LD (HL), C
    INC HL
    DJNZ .ffsl

.sat_dn:
    LD (HL), $D0
    RET

BBB_BLIT_SAT:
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

BBB_PSG_UPDATE:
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

STR_TOP_B:     DB "PRO-B ", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0
STR_P0:        DB "FASTBALL", 0
STR_P1:        DB "FORKBALL", 0
STR_P2:        DB "CURVEBALL", 0
STR_P3:        DB "SLIDER", 0
STR_P4:        DB "CHANGEUP", 0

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
    INCBIN "build/baseball_b_assets/bbb_sgt.bin"
    ORG $6400
DATA_BAT_PGT:
    INCBIN "build/baseball_b_assets/bbb_bat_pgt.bin"
DATA_BAT_PCT:
    INCBIN "build/baseball_b_assets/bbb_bat_pct.bin"
DATA_FLD_PGT:
    INCBIN "build/baseball_b_assets/bbb_fld_pgt.bin"
DATA_FLD_PCT:
    INCBIN "build/baseball_b_assets/bbb_fld_pct.bin"
"""

def build_baseball_b():
    src = make_baseball_b_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_b.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_baseball_b.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_baseball_b.rom (Option B): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_baseball_b()
