#!/usr/bin/env python3
"""
PJ06 #10-5 FUTSAL (MSX1 Single-Screen 3v3 Indoor Royal-Blue Arena Showcase, 32KB Flat ROM)
Pure MSX1 TMS9918A SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, 60fps, Zero Color Clash):
  - Single-Screen 256x168 Royal-Blue & Light-Blue Indoor Futsal Court (ZERO scrolling stutter!)
  - Iconic D-Shaped 6m Futsal Penalty Arcs, 10m Marks, Red/White Striped Goal Cages & Padded Dasher Boards
  - 6 Players (3v3: GK + Pivot + Winger per team = 12 player sprites + Ball + Arrow + Spark = 15 sprites total!)
  - Authentic Indoor Futsal Mechanics:
      * [X] Laser-Guided 1-2 Give-and-Go Pass straight to your outfield partner (auto-switches control!)
      * [SPACE]/[Z] Blazing Toe-Poke Shot (aimed Up/Down) or Quick Lunge Steal on Defense
      * Elastic Padded Dasher-Wall Bank Rebounds with Golden Spark & PSG Thump SFX!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_futsal_z80():
    return """; PJ06 #10-5 FUTSAL (Single-Screen 3v3 Indoor Royal-Blue Arena, 32KB Flat ROM)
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
V_KEY_ACT   EQU $D007   ; [SPACE]/[Z]: Toe-Poke Shot / Steal
V_KEY_PASS  EQU $D008   ; [X]: Laser 1-2 Partner Pass / Switch
V_KEY_NEW   EQU $D009   ; [N]: New Match
V_OLD_ACT   EQU $D00A
V_OLD_PASS  EQU $D00B
V_OLD_NEW   EQU $D00C

; State: 0=KICKOFF, 1=PLAYING, 2=GOAL_CELEB, 3=FULL_TIME
G_STATE     EQU $D010
G_P_GOALS   EQU $D011
G_C_GOALS   EQU $D012
G_TIME_SEC  EQU $D013   ; 90..0 seconds (01:30 fast indoor futsal match!)
G_TIME_F    EQU $D014
G_WAIT_TMR  EQU $D015
G_ACTIVE    EQU $D016   ; Controlled YOU outfielder: 1 or 2!
G_MSG_ID    EQU $D017   ; 0=CONTROLS, 1=KICKOFF, 2=YOU_GOAL, 3=CPU_GOAL, 4=FULL_TIME
G_AI_IDX    EQU $D018

; Weighted Low-Bounce Futsal Ball (direct 8-bit Screen Sprite Coords: X=0..247, Y=16..175!)
B_X         EQU $D020
B_Y         EQU $D021
B_VX        EQU $D022   ; signed 1/4 px/f
B_VY        EQU $D023   ; signed 1/4 px/f
B_SUB_X     EQU $D024
B_SUB_Y     EQU $D025
B_OWNER     EQU $D026   ; $FF = loose, 0..5 = carrier
B_KICK_CD   EQU $D027
SPK_TMR     EQU $D028   ; Wall-Bank / Power-Shot Spark timer
SPK_X       EQU $D029
SPK_Y       EQU $D02A

; 6 Players x 8 bytes = 48B ($D040..$D06F):
;   +0 X, +1 Y, +2 FACE(0=R,1=L), +3 ROLE(0=GK,1=PIVOT,2=WINGER), +4 TEAM(0=YOU,1=CPU), +5 ANIM, +6 STUN, +7 PAD
RAM_PL      EQU $D040

TMP_0       EQU $D080
TMP_1       EQU $D081
TMP_2       EQU $D082
TMP_3       EQU $D083
SFX_TMR     EQU $D08E
SFX_TYPE    EQU $D08F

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
    LD B, $E2               ; SCREEN 2 + 16x16 HARDWARE LAYERED SPRITES + VBlank IRQ!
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

    ; Upload Bank-Split Indoor Royal-Blue Futsal Court Tilesets (160 tiles = 1280B per bank) + SGT!
    LD HL, DATA_B0_PGT
    LD DE, VRAM_PGT0
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_B0_PCT
    LD DE, VRAM_PCT0
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_B1_PGT
    LD DE, VRAM_PGT1
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_B1_PCT
    LD DE, VRAM_PCT1
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_B2_PGT
    LD DE, VRAM_PGT2
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_B2_PCT
    LD DE, VRAM_PCT2
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 1024
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $47
    LD (V_RNG), A
    LD A, $9D
    LD (V_RNG2), A

    CALL FUT_NEW_MATCH

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL FUT_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL FUT_CHECK_NEW
    CALL FUT_TICK
    CALL FUT_BUILD_SAT
    CALL FUT_PSG_UPDATE
    JP MAIN_LOOP

; Staggered 3v3 Indoor Futsal Kickoff Formation (Screen Coords! Separated Y lanes -> ZERO kickoff slicing!)
KICKOFF_PL:
    ; YOU (Team 0 — Attacks RIGHT toward x=236 Goal; Gold Uniform, Green GK!)
    DB 22,  76, 0, 0, 0, 0, 0, 0   ; P0: YOU GK (staggered y=76 -> ZERO kickoff overlap!)
    DB 110, 92, 0, 1, 0, 0, 0, 0   ; P1: YOU Pivot (at center spot y=92!)
    DB 74,  48, 0, 2, 0, 0, 0, 0   ; P2: YOU Winger (upper lane y=48)
    ; CPU (Team 1 — Attacks LEFT toward x=18 Goal; Crimson Red Uniform, White GK!)
    DB 218, 108,1, 0, 1, 0, 0, 0   ; P3: CPU GK (staggered y=108 -> ZERO kickoff overlap!)
    DB 142, 66, 1, 1, 1, 0, 0, 0   ; P4: CPU Striker (upper-mid lane y=66)
    DB 166, 130,1, 2, 1, 0, 0, 0   ; P5: CPU Fixo/Defender (lower lane y=130)

; ============================================================================
; Match & Kickoff Setup
; ============================================================================
FUT_NEW_MATCH:
    XOR A
    LD (G_P_GOALS), A
    LD (G_C_GOALS), A
    LD (G_TIME_F), A
    LD A, 90                ; Fast 01:30 Indoor Arena Match!
    LD (G_TIME_SEC), A
    CALL RENDER_ARENA_STATIC
    CALL FUT_SETUP_KICKOFF
    RET

FUT_SETUP_KICKOFF:
    LD HL, KICKOFF_PL
    LD DE, RAM_PL
    LD BC, 48
    LDIR
    ; Ball at exact center spot (120, 92 -> ball center 128, 100!)
    LD A, 120
    LD (B_X), A
    LD A, 92
    LD (B_Y), A
    XOR A
    LD (B_VX), A
    LD (B_VY), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_KICK_CD), A
    LD (SPK_TMR), A
    LD A, $FF
    LD (B_OWNER), A
    LD A, 1                 ; Control Pivot P1 at center spot
    LD (G_ACTIVE), A
    XOR A
    LD (G_STATE), A         ; KICKOFF
    LD A, 1                 ; "KICK OFF!!"
    LD (G_MSG_ID), A
    LD A, 24
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET

FUT_CHECK_NEW:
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
    CALL FUT_NEW_MATCH
    RET

; ============================================================================
; 60fps State Machine
; ============================================================================
FUT_TICK:
    LD A, (SPK_TMR)
    OR A
    JR Z, .t0
    DEC A
    LD (SPK_TMR), A
.t0:
    LD A, (G_STATE)
    OR A
    JR Z, ST_KICKOFF
    CP 1
    JP Z, ST_PLAYING
    CP 2
    JR Z, ST_GOAL_CELEB
    ; State 3: FULL_TIME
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
    CALL FUT_NEW_MATCH
    RET

ST_KICKOFF:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    LD A, 1
    LD (G_STATE), A
    XOR A                   ; Normal controls bar
    LD (G_MSG_ID), A
    LD A, 3                 ; Whistle!
    CALL PLAY_SFX
    CALL RENDER_BOTTOM_BAR
    RET

ST_GOAL_CELEB:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    CALL FUT_SETUP_KICKOFF
    RET

; --- State 1: NON-STOP FAST-PACED 3V3 INDOOR FUTSAL ---
ST_PLAYING:
    ; Countdown Match Clock (01:30 -> 00:00)
    LD HL, G_TIME_F
    INC (HL)
    LD A, (HL)
    CP 60
    JR C, .clk_ok
    XOR A
    LD (HL), A
    LD HL, G_TIME_SEC
    LD A, (HL)
    OR A
    JR Z, .full_time
    DEC (HL)
    CALL RENDER_TOP_BAR
    LD A, (G_TIME_SEC)
    OR A
    JR NZ, .clk_ok
.full_time:
    LD A, 3
    LD (G_STATE), A
    LD A, 4                 ; FULL TIME!
    LD (G_MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL RENDER_BOTTOM_BAR
    RET

.clk_ok:
    LD A, (B_KICK_CD)
    OR A
    JR Z, .cd_ok
    DEC A
    LD (B_KICK_CD), A
.cd_ok:
    CALL UPDATE_YOU_FUTSAL
    CALL UPDATE_AI_FUTSAL
    CALL UPDATE_FUTSAL_BALL
    CALL AUTO_SELECT_YOU
    RET

; ============================================================================
; Controlled YOU Futsal Player (Fast 8-Way Sprint, Toe-Poke Shot, & Laser 1-2 Pass!)
; ============================================================================
UPDATE_YOU_FUTSAL:
    LD A, (G_ACTIVE)
    CALL GET_PL_IX
    ; Crisp Futsal speed: 2 px/f sprinting, alternating 1/2 px/f dribbling!
    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    LD C, 2
    JR NZ, .yspd
    LD A, (V_FRAME)
    AND 1
    INC A
    LD C, A
.yspd:
    LD D, 0
    LD A, (V_KEY_L)
    OR A
    JR Z, .yr
    LD A, 1
    LD (IX+2), A
    LD A, (IX+0)
    SUB C
    CP 22
    JR NC, .yl_o
    LD A, 22
.yl_o: LD (IX+0), A
    LD D, 1
.yr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .yu
    XOR A
    LD (IX+2), A
    LD A, (IX+0)
    ADD A, C
    CP 220
    JR C, .yr_o
    LD A, 220
.yr_o: LD (IX+0), A
    LD D, 1
.yu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .yd
    LD A, (IX+1)
    SUB C
    CP 26
    JR NC, .yu_o
    LD A, 26
.yu_o: LD (IX+1), A
    LD D, 1
.yd:
    LD A, (V_KEY_D)
    OR A
    JR Z, .yan
    LD A, (IX+1)
    ADD A, C
    CP 160
    JR C, .yd_o
    LD A, 160
.yd_o: LD (IX+1), A
    LD D, 1
.yan:
    LD A, D
    OR A
    JR Z, .yact
    INC (IX+5)

.yact:
    ; [SPACE]/[Z] Edge: Blazing Toe-Poke Shot (when dribbling) OR Quick Lunge Steal (on defense)!
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JP Z, .ychk_x
    LD A, C
    OR A
    JP NZ, .ychk_x

    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    JR NZ, .y_steal

    ; BLAZING FUTSAL TOE-POKE SHOT!!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 8
    LD (B_KICK_CD), A
    LD A, 22                ; Blazing 5.5 px/f rocket!
    LD (B_VX), A
    ; Aim Y with [UP]/[DOWN] into Top Corner / Bottom Corner / Wall-Bank Angle!
    LD A, (V_KEY_U)
    OR A
    JR Z, .sd
    LD A, $F2               ; sharp upward corner/bank shot (-3.5 px/f)!
    LD (B_VY), A
    JR .s_fx
.sd:
    LD A, (V_KEY_D)
    OR A
    JR Z, .sc
    LD A, 14                ; sharp downward corner/bank shot (+3.5 px/f)!
    LD (B_VY), A
    JR .s_fx
.sc:
    ; Auto-aim smoothly toward Right Goal Mouth center (Y=92)!
    LD A, 92
    SUB (IX+1)
    SRA A
    SRA A
    LD (B_VY), A
.s_fx:
    LD A, (B_X)
    LD (SPK_X), A
    LD A, (B_Y)
    LD (SPK_Y), A
    LD A, 6
    LD (SPK_TMR), A
    LD A, 1
    CALL PLAY_SFX
    RET

.y_steal:
    ; QUICK FUTSAL LUNGE STEAL!
    LD A, (IX+2)
    OR A
    JR NZ, .st_l
    LD A, (IX+0)
    ADD A, 8
    CP 220
    JR C, .st_s
    LD A, 220
    JR .st_s
.st_l:
    LD A, (IX+0)
    SUB 8
    CP 22
    JR NC, .st_s
    LD A, 22
.st_s:
    LD (IX+0), A
    CALL DIST_PL_BALL
    CP 22
    RET NC
    LD A, (G_ACTIVE)
    LD (B_OWNER), A
    LD A, 8
    LD (B_KICK_CD), A
    LD A, 6
    CALL PLAY_SFX
    RET

.ychk_x:
    ; [X] Edge: LASER 1-2 GIVE-AND-GO PASS DIRECTLY TO YOUR OUTFIELD PARTNER (AND SWITCH CONTROL)!!
    LD A, (V_KEY_PASS)
    LD B, A
    LD A, (V_OLD_PASS)
    LD C, A
    LD A, B
    LD (V_OLD_PASS), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    ; Compute partner index: 1 <-> 2 (XOR 3!)
    LD A, (G_ACTIVE)
    XOR 3
    LD (TMP_0), A           ; TMP_0 = partner index!

    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    JR Z, .laser_pass
    ; Not dribbling -> Instant manual switch to partner!
    LD A, (TMP_0)
    LD (G_ACTIVE), A
    LD A, 6
    CALL PLAY_SFX
    RET

.laser_pass:
    ; Aim straight from carrier (B_X, B_Y) to partner (IY+0, IY+1)!
    LD A, (TMP_0)
    CALL GET_PL_IX          ; IX = target partner!
    LD A, (IX+0)
    LD HL, B_X
    SUB (HL)                ; signed dx to partner
    SRA A
    SRA A                   ; scaled velocity!
    CALL CLAMP_PASS_V
    LD (B_VX), A
    LD A, (IX+1)
    LD HL, B_Y
    SUB (HL)                ; signed dy to partner
    SRA A
    SRA A
    CALL CLAMP_PASS_V
    LD (B_VY), A
    LD A, $FF
    LD (B_OWNER), A
    LD A, 8
    LD (B_KICK_CD), A
    ; Switch active control immediately to receiver for instant 1-2 one-timer!!
    LD A, (TMP_0)
    LD (G_ACTIVE), A
    LD A, 6
    CALL PLAY_SFX
    RET

CLAMP_PASS_V:
    ; Keep signed velocity lively (-18..+18)
    BIT 7, A
    JR NZ, .cp_n
    CP 18
    RET C
    LD A, 18
    RET
.cp_n:
    CP $EE
    RET NC
    LD A, $EE
    RET

; ============================================================================
; Smart 3v3 Indoor Futsal AI (2 Goalkeepers + 1 YOU Partner + 2 CPU Outfielders!)
; ============================================================================
UPDATE_AI_FUTSAL:
    ; Goalkeepers P0 (Left x=22) & P3 (Right x=218)
    LD A, 0
    CALL UPDATE_GK_A
    LD A, 3
    CALL UPDATE_GK_A

    ; Outfielders 1, 2 (whichever != G_ACTIVE) and CPU 4, 5
    LD B, 1
.ai_l:
    LD A, B
    CP 3
    JR Z, .ai_n
    LD HL, G_ACTIVE
    CP (HL)
    JR Z, .ai_n
    PUSH BC
    LD (G_AI_IDX), A
    CALL STEP_AI_PLAYER
    POP BC
.ai_n:
    INC B
    LD A, B
    CP 6
    JR C, .ai_l
    RET

UPDATE_GK_A:
    PUSH AF
    CALL GET_PL_IX
    ; Track Ball Y smoothly inside Futsal Goal Mouth (Y = 72..112)!
    LD A, (B_Y)
    CP 72
    JR NC, .g1
    LD A, 72
.g1: CP 112
    JR C, .g2
    LD A, 112
.g2:
    CP (IX+1)
    JR Z, .g_chk
    JR C, .g_up
    INC (IX+1)
    JR .g_chk
.g_up:
    DEC (IX+1)
.g_chk:
    POP AF
    LD B, A
    LD A, (B_OWNER)
    CP B
    RET NZ
    ; Quick Futsal GK Throw-Out!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 10
    LD (B_KICK_CD), A
    LD A, B
    OR A
    LD A, 16                ; YOU GK throws RIGHT
    JR Z, .gt
    LD A, $F0               ; CPU GK throws LEFT
.gt:
    LD (B_VX), A
    CALL NEXT_RNG
    AND 15
    SUB 7
    LD (B_VY), A
    LD A, 6
    CALL PLAY_SFX
    RET

STEP_AI_PLAYER:
    LD A, (G_AI_IDX)
    CALL GET_PL_IX
    LD A, (V_FRAME)
    AND 1
    RET NZ

    ; Is this CPU player carrying the ball?
    LD A, (B_OWNER)
    LD HL, G_AI_IDX
    CP (HL)
    JR NZ, .no_car

    ; CPU CARRIER: Drive LEFT toward YOU's Left Goal (x=18, y=92) and SHOOT when x < 110!
    LD A, 1
    LD (IX+2), A
    LD A, (IX+0)
    SUB 2
    CP 26
    JR NC, .ccx
    LD A, 26
.ccx: LD (IX+0), A
    INC (IX+5)
    LD A, (IX+1)
    CP 92
    JR Z, .cs
    JR C, .cd
    DEC (IX+1)
    JR .cs
.cd: INC (IX+1)
.cs:
    LD A, (IX+0)
    CP 108
    RET NC
    ; CPU RIPS FUTSAL SHOT ON LEFT GOAL!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 10
    LD (B_KICK_CD), A
    LD A, $EC               ; -5 px/f rocket!
    LD (B_VX), A
    CALL NEXT_RNG
    AND 15
    SUB 7
    LD (B_VY), A
    LD A, 1
    CALL PLAY_SFX
    RET

.no_car:
    ; YOU Partner AI (Team 0): Makes awesome overlapping runs on the OPPOSITE wing from active player!
    LD A, (IX+4)
    OR A
    JR NZ, .cpu_ai

    ; Target X = clamp(B_X + 36, 54..202); Target Y = opposite half (if B_Y < 92 -> 132, else 48)!
    LD A, (B_X)
    ADD A, 36
    CP 202
    JR C, .yx1
    LD A, 202
.yx1:
    LD B, A
    LD A, (B_Y)
    CP 92
    LD C, 48
    JR NC, .ymv
    LD C, 132
.ymv:
    JR MOVE_IX_TO_BC

.cpu_ai:
    ; CPU Striker (P4) always presses Ball; CPU Fixo (P5) guards lower defense / intercepts!
    LD A, (G_AI_IDX)
    CP 4
    JR Z, .c_press
    ; P5 Fixo holds defensive slot (X = max(135, B_X + 26), Y = opposite wing)
    LD A, (B_X)
    ADD A, 28
    CP 204
    JR C, .fx1
    LD A, 204
.fx1: CP 132
    JR NC, .fx2
    LD A, 132
.fx2: LD B, A
    LD A, (B_Y)
    CP 92
    LD C, 132
    JR C, .fxm
    LD C, 52
.fxm:
    JR MOVE_IX_TO_BC

.c_press:
    LD A, (B_X)
    LD B, A
    LD A, (B_Y)
    LD C, A
    ; fall through to MOVE_IX_TO_BC

MOVE_IX_TO_BC:
    LD A, (IX+0)
    CP B
    JR Z, .my
    JR C, .mr
    DEC (IX+0)
    LD A, 1
    LD (IX+2), A
    INC (IX+5)
    JR .my
.mr:
    INC (IX+0)
    XOR A
    LD (IX+2), A
    INC (IX+5)
.my:
    LD A, (IX+1)
    CP C
    RET Z
    JR C, .md
    DEC (IX+1)
    RET
.md:
    INC (IX+1)
    RET

; ============================================================================
; Weighted Futsal Ball Physics + ELASTIC WALL-BANK REBOUNDS + Goal Check!
; ============================================================================
UPDATE_FUTSAL_BALL:
    LD A, (B_OWNER)
    CP $FF
    JR Z, .free_b

    ; Attached cleanly ahead of carrier's boots
    CALL GET_PL_IX
    LD A, (IX+2)
    OR A
    LD B, 7
    JR Z, .bx_o
    LD B, $F9               ; -7
.bx_o:
    LD A, (IX+0)
    ADD A, B
    LD (B_X), A
    LD A, (IX+1)
    ADD A, 3
    LD (B_Y), A
    JP .chk_grab

.free_b:
    ; Advance X += B_VX/4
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

    ; Advance Y += B_VY/4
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

    ; ELASTIC TOP / BOTTOM PADDED DASHER-WALL BANK REBOUND!! (Y <= 22 or Y >= 162!)
    LD A, (B_Y)
    CP 22
    JR NC, .chk_bot_w
    LD A, 22
    LD (B_Y), A
    LD HL, B_VY
    LD A, (HL)
    NEG
    LD (HL), A
    CALL TRIGGER_WALL_SPARK
    JR .chk_lr_w
.chk_bot_w:
    CP 162
    JR C, .chk_lr_w
    LD A, 162
    LD (B_Y), A
    LD HL, B_VY
    LD A, (HL)
    NEG
    LD (HL), A
    CALL TRIGGER_WALL_SPARK

.chk_lr_w:
    ; CHECK RIGHT GOAL (YOU SCORE!! X >= 229 & Y in 72..114!) OR END-WALL BANK REBOUND!
    LD A, (B_X)
    CP 229
    JR C, .chk_left_w
    LD A, (B_Y)
    CP 72
    JR C, .bnc_r
    CP 115
    JR NC, .bnc_r
    ; GOAL!! YOU SCORE!!
    LD HL, G_P_GOALS
    INC (HL)
    LD A, 2
    LD (G_STATE), A
    LD (G_MSG_ID), A        ; "GOAL!! YOU SCORE!!"
    LD A, 68
    LD (G_WAIT_TMR), A
    LD A, 4
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET
.bnc_r:
    LD A, 226
    LD (B_X), A
    LD HL, B_VX
    LD A, (HL)
    NEG
    LD (HL), A
    CALL TRIGGER_WALL_SPARK
    JR .fric

.chk_left_w:
    CP 14
    JR NC, .fric
    LD A, (B_Y)
    CP 72
    JR C, .bnc_l
    CP 115
    JR NC, .bnc_l
    ; GOAL!! CPU SCORES!!
    LD HL, G_C_GOALS
    INC (HL)
    LD A, 2
    LD (G_STATE), A
    LD A, 3                 ; "GOAL!! CPU SCORES!"
    LD (G_MSG_ID), A
    LD A, 68
    LD (G_WAIT_TMR), A
    LD A, 2
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET
.bnc_l:
    LD A, 17
    LD (B_X), A
    LD HL, B_VX
    LD A, (HL)
    NEG
    LD (HL), A
    CALL TRIGGER_WALL_SPARK

.fric:
    ; Crisp Futsal Floor Friction (slower decay than grass -> slick indoor court glide!)
    LD A, (V_FRAME)
    AND 15
    JR NZ, .chk_grab
    LD HL, B_VX
    CALL DECAY_S
    LD HL, B_VY
    CALL DECAY_S

.chk_grab:
    LD A, (B_KICK_CD)
    OR A
    RET NZ
    LD B, 0
.gl:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    CP 11
    JR NC, .gn
    POP BC
    LD A, (B_OWNER)
    CP B
    RET Z
    CP $FF
    JR Z, .gtake
    ; Steal only from opposing team!
    PUSH BC
    CALL GET_PL_IX
    LD C, (IX+4)
    POP BC
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    LD A, (IX+4)
    CP C
    POP BC
    RET Z
    LD A, 10
    LD (B_KICK_CD), A
.gtake:
    LD A, B
    LD (B_OWNER), A
    LD A, 6
    CALL PLAY_SFX
    RET
.gn:
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .gl
    RET

TRIGGER_WALL_SPARK:
    LD A, (B_X)
    LD (SPK_X), A
    LD A, (B_Y)
    LD (SPK_Y), A
    LD A, 7
    LD (SPK_TMR), A
    LD A, 6
    CALL PLAY_SFX
    RET

DECAY_S:
    LD A, (HL)
    OR A
    RET Z
    BIT 7, A
    JR Z, .dp
    INC (HL)
    RET
.dp: DEC (HL)
    RET

AUTO_SELECT_YOU:
    LD A, (B_OWNER)
    CP 1
    JR Z, .as_s
    CP 2
    JR Z, .as_s
    RET
.as_s:
    LD (G_ACTIVE), A
    RET

; ============================================================================
; STATIC INDOOR ARENA RENDERER + SCOREBOARD & BOTTOM ACTION RIBBON
; ============================================================================
RENDER_ARENA_STATIC:
    ; Row 0: Top Scoreboard (Bank 0 224..255)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Row 1: Indoor Arena Overhead Spotlights (cols 3, 10, 21, 28) & Spectators!
    LD HL, RAM_PNT + 1*32
    LD B, 32
.r1:
    LD A, B
    AND 1
    ADD A, 4
    LD (HL), A
    INC HL
    DJNZ .r1
    LD A, 3
    LD (RAM_PNT + 1*32 + 3), A
    LD (RAM_PNT + 1*32 + 10), A
    LD (RAM_PNT + 1*32 + 21), A
    LD (RAM_PNT + 1*32 + 28), A

    ; Rows 2..22: Full 32x21 = 672B Baked Royal-Blue Indoor Futsal Court!
    LD HL, DATA_MAP
    LD DE, RAM_PNT + 2*32
    LD BC, 672
    LDIR

    ; Row 23: Dynamic Action & Goal Ribbon (Bank 2 tiles 192..223)
    LD HL, RAM_PNT + 23*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_FUT
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU
    CALL APP_STR_DE
    LD A, (G_P_GOALS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 72
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_GOALS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 134
    CALL SLIM_DRAW_STR

    ; MM:SS countdown
    LD DE, RAM_STR_BUF
    LD A, (G_TIME_SEC)
    LD B, '0'
.tm: CP 60
    JR C, .ts
    SUB 60
    INC B
    JR .tm
.ts:
    LD C, A
    LD A, '0'
    LD (DE), A
    INC DE
    LD A, B
    LD (DE), A
    INC DE
    LD A, ':'
    LD (DE), A
    INC DE
    LD A, C
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 204
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $71
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 9)*8
    LD BC, 7*8
    LD A, $B1               ; YOU = Gold!
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 16)*8
    LD BC, 8*8
    LD A, $91               ; CPU = Red!
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 24)*8
    LD BC, 8*8
    LD A, $F1               ; Timer = White!
    CALL VDP_FILLVM
    EI
    RET

RENDER_BOTTOM_BAR:
    CALL SLIM_CLEAR_ROW
    LD A, (G_MSG_ID)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, MSG_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    EX DE, HL
    PUSH BC
    LD B, 10
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

MSG_TBL:
    DW STR_M0
    DB $71
    DW STR_M1
    DB $31
    DW STR_M2
    DB $B1
    DW STR_M3
    DB $91
    DW STR_M4
    DB $F1

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (ONLY 15 SPRITES TOTAL + FRAME ROTATION!)
; ============================================================================
FUT_BUILD_SAT:
    LD HL, RAM_SAT_BUF

    ; 1) Priority #0: Crisp White Weighted Futsal Ball!
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 40
    INC HL
    LD (HL), $0F
    INC HL

    ; 2) Priority #1: Wall-Bank / Power-Shot Golden Spark (when active!)
    LD A, (SPK_TMR)
    OR A
    JR Z, .no_spk
    LD A, (SPK_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (SPK_X)
    LD (HL), A
    INC HL
    LD (HL), 44
    INC HL
    LD (HL), $0B
    INC HL
.no_spk:
    ; 3) Priority #2: Bouncing Cyan Active Indicator Arrow above G_ACTIVE!
    LD A, (G_ACTIVE)
    CALL GET_PL_IX
    LD A, (V_FRAME)
    SRL A
    SRL A
    AND 2
    LD B, A
    LD A, (IX+1)
    SUB 10
    SUB B
    LD (HL), A
    INC HL
    LD A, (IX+0)
    LD (HL), A
    INC HL
    LD (HL), 48
    INC HL
    LD (HL), $07
    INC HL

    ; 4) All 6 2-Layer Black-Outlined + High-Contrast Futsal Players (Frame-Rotated!)
    LD A, (V_FRAME)
    AND 3
    LD C, A
    LD B, 6
.fp_l:
    PUSH BC
    LD A, C
    CP 6
    JR C, .fp_i
    SUB 6
.fp_i:
    CALL GET_PL_IX
    ; Pattern base: GK(0)->32; Outfield FACE=0->0/8, FACE=1->16/24
    LD A, (IX+3)
    OR A
    LD D, 32
    JR Z, .fp_c
    LD A, (IX+2)
    OR A
    LD D, 0
    JR Z, .fp_f
    LD D, 16
.fp_f:
    LD A, (IX+5)
    AND 4
    JR Z, .fp_c
    LD A, D
    ADD A, 8
    LD D, A
.fp_c:
    ; High-Contrast Indoor Royal-Blue Court Jersey Colors:
    ;   YOU Outfield = Bright Gold ($0B), YOU GK = Bright Green ($03)
    ;   CPU Outfield = Vivid Red ($08),   CPU GK = Pure White ($0F)
    LD A, (IX+4)
    OR A
    JR NZ, .fc_cpu
    LD A, (IX+3)
    OR A
    LD E, $03
    JR Z, .fp_em
    LD E, $0B
    JR .fp_em
.fc_cpu:
    LD A, (IX+3)
    OR A
    LD E, $0F
    JR Z, .fp_em
    LD E, $08
.fp_em:
    LD A, (IX+1)
    DEC A
    ; Layer 0: Crisp Black Outline + Hair + Shorts + Indoor Shoes ($01)
    LD (HL), A
    INC HL
    LD B, (IX+0)
    LD (HL), B
    INC HL
    LD (HL), D
    INC HL
    LD (HL), $01
    INC HL
    ; Layer 1: High-Contrast Team Uniform (E)
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL

    POP BC
    INC C
    LD A, C
    CP 6
    JR C, .fp_w
    XOR A
    LD C, A
.fp_w:
    DJNZ .fp_l

    LD (HL), $D0
    RET

FUT_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 64
    OTIR
    RET

; ============================================================================
; Helpers (Player Struct, Distance, Slim Font, Input, PSG, RNG, VDP)
; ============================================================================
GET_PL_IX:
    PUSH DE
    LD E, A
    LD D, 0
    SLA E
    SLA E
    SLA E
    LD IX, RAM_PL
    ADD IX, DE
    POP DE
    RET

DIST_PL_BALL:
    LD A, (IX+0)
    LD HL, B_X
    SUB (HL)
    JR NC, .dx
    NEG
.dx: LD B, A
    LD A, (IX+1)
    LD HL, B_Y
    SUB (HL)
    JR NC, .dy
    NEG
.dy: ADD A, B
    RET NC
    LD A, 250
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

READ_INPUT:
    XOR A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_PASS), A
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
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_PASS), A
.nx:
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
    CP 2
    JR Z, .jur
    CP 3
    JR Z, .jr
    CP 4
    JR Z, .jdr
    CP 5
    JR Z, .jd
    CP 6
    JR Z, .jdl
    CP 7
    JR Z, .jl
    CP 8
    JR Z, .jul
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jur: LD A, 1
    LD (V_KEY_U), A
    LD (V_KEY_R), A
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jdr: LD A, 1
    LD (V_KEY_D), A
    LD (V_KEY_R), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
    JR .jt
.jdl: LD A, 1
    LD (V_KEY_D), A
    LD (V_KEY_L), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.jul: LD A, 1
    LD (V_KEY_U), A
    LD (V_KEY_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

FUT_PSG_UPDATE:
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
    LD E, $18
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
    LD E, $26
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

STR_FUT:       DB "FUTSAL 3V3", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0

STR_M0:        DB "ARROWS:RUN   [SPC]SHOOT/TKL   [X]1-2 PASS   [N]NEW", 0
STR_M1:        DB "             KICK OFF!! WALL BANKING ON!!", 0
STR_M2:        DB "             GOAL!! YOU SCORE!! NICE SHOT!!", 0
STR_M3:        DB "             GOAL!! CPU SCORES!! FIGHT BACK!", 0
STR_M4:        DB "             FULL TIME!! PRESS [SPACE] REMATCH!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/futsal_assets/fut_sgt.bin"
    ORG $6600
DATA_MAP:
    INCBIN "build/futsal_assets/fut_map.bin"
    ORG $6A00
DATA_B0_PGT:
    INCBIN "build/futsal_assets/fut_b0_pgt.bin"
DATA_B0_PCT:
    INCBIN "build/futsal_assets/fut_b0_pct.bin"
DATA_B1_PGT:
    INCBIN "build/futsal_assets/fut_b1_pgt.bin"
DATA_B1_PCT:
    INCBIN "build/futsal_assets/fut_b1_pct.bin"
DATA_B2_PGT:
    INCBIN "build/futsal_assets/fut_b2_pgt.bin"
DATA_B2_PCT:
    INCBIN "build/futsal_assets/fut_b2_pct.bin"
"""

def build_futsal():
    src = make_futsal_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_futsal.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_futsal.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_futsal.rom (FUTSAL 3V3): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_futsal()
