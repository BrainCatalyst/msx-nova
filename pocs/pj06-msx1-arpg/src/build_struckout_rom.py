#!/usr/bin/env python3
"""
PJ06 #10-1B STRUCK OUT 9 (MSX1 TV Variety Show 3x3 Target Pitching Showcase, 32KB Flat ROM)
Pure MSX1 TMS9918A SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, 60fps, Zero Color Clash):
  - TV-Studio Night Arena with Overhead Spotlights, Stage Trusses & Live Flashing Center LED Marquee
  - Huge 3x3 Riveted Steel Target Board (Nine 32x32px Glossy Color-Coded Numbered Panels '1'..'9'!)
  - Authentic 2-Panel DOUBLE-KNOCK ("2-Mai Nuki") Seam Mechanic when hitting seams at 152 KM/H Red-Hot Timing!
  - Physical Panel Shattering in VRAM (blasts open into Dark Hollow Steel-Mesh Cavities + 4 Flying Shard Sprites!)
  - 2-Step Arcade Control: 2D Target Aim ([ARROWS] + [SPACE]) -> Vertical Pro Timing Gauge ([SPACE]) -> 3D Shrinking Seamed Pitch!
  - Live Arena Wind Compensation, 12-Ball Visual Ball Rack, Back-View Layered Pro Pitcher, & Perfect Clear Fanfare!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_struckout_z80():
    return """; PJ06 #10-1B STRUCK OUT 9 (MSX1 TV Variety Show 3x3 Pitching Showcase, 32KB Flat ROM)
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

; State: 0=AIM, 1=GAUGE_TIMING, 2=PITCH_FLIGHT_3D, 3=SHATTER_HOLD, 4=GAME_OVER
G_STATE     EQU $D010
G_BALLS     EQU $D011   ; 12..0 remaining balls
G_LEFT      EQU $D012   ; 9..0 remaining standing panels
G_SCORE_LO  EQU $D013
G_SCORE_HI  EQU $D014
G_DOUBLES   EQU $D015   ; 2-panel Double-Knock counter!
G_WIND      EQU $D016   ; signed wind drift (-4..+4 px at board!)
G_VELO_TIER EQU $D017   ; 0=152KM RED-HOT, 1=142KM HOT, 2=130KM GOOD, 3=108KM MISS
G_MARQ_ID   EQU $D018   ; 0=READY, 1=TIMING, 2=THROW, 3=HIT1, 4=DOUBLE_KNOCK, 5=MISS, 6=ALREADY, 7=PERFECT, 8=OVER
G_LAST_PAN  EQU $D019   ; 1..9 last panel hit
G_WAIT_TMR  EQU $D01A
G_SHARD_TMR EQU $D01B   ; flying shattered board shards timer (28..0)
G_PIT_POSE  EQU $D01C   ; 0=Set, 1=Follow-Through!
G_CLEAR_FL  EQU $D01D   ; 1=Perfect Clear!

; Aim Reticle (16x16 sprite top-left -> center = A_X+8, A_Y+8; Board = X 80..175, Y 40..135 -> A_X 72..167, A_Y 32..127)
A_X         EQU $D020
A_Y         EQU $D021

; Vertical Timing Gauge Pointer (Y = 36..124, Sweet Spot Center = 80!)
GAUGE_Y     EQU $D022
GAUGE_DIR   EQU $D023   ; 0=down (+3), 1=up (-3)

; 3D Ball Flight (Foreground 120,140 -> Target T_X,T_Y as P_DEPTH 0..64!)
P_DEPTH     EQU $D024
P_SPD       EQU $D025
T_X         EQU $D026   ; final impact sprite X
T_Y         EQU $D027   ; final impact sprite Y
B_X         EQU $D028
B_Y         EQU $D029
SHARD_X     EQU $D02A
SHARD_Y     EQU $D02B
SHARD_D     EQU $D02C   ; expansion radius

RAM_PANELS  EQU $D030   ; 9 bytes: 1=standing, 0=knocked out!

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

    ; Upload Unified TV-Studio & 32x32 Panel Tileset (128 tiles = 1024B) identically to Banks 0, 1, 2!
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
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 1280
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $4D
    LD (V_RNG), A
    LD A, $95
    LD (V_RNG2), A

    CALL SO_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL SO_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL SO_CHECK_NEW
    CALL SO_TICK
    CALL SO_BUILD_SAT
    CALL SO_PSG_UPDATE
    JP MAIN_LOOP

; 9 Panel Layout Table: [Col0, Row0, BorderBaseTile, DigitBaseTile]
; Board Panels: Cols 10,14,18; Rows 5,9,13; Corners(1,3,7,9)=32(Gold), Edges(2,4,6,8)=40(Cyan), Center(5)=48(Crimson)!
PANEL_DEF:
    DB 10, 5,  32, 64       ; Panel 1 (Gold)
    DB 14, 5,  40, 68       ; Panel 2 (Cyan)
    DB 18, 5,  32, 72       ; Panel 3 (Gold)
    DB 10, 9,  40, 76       ; Panel 4 (Cyan)
    DB 14, 9,  48, 80       ; Panel 5 (Crimson Bullseye!)
    DB 18, 9,  40, 84       ; Panel 6 (Cyan)
    DB 10, 13, 32, 88       ; Panel 7 (Gold)
    DB 14, 13, 40, 92       ; Panel 8 (Cyan)
    DB 18, 13, 32, 96       ; Panel 9 (Gold)

; ============================================================================
; Game Setup & Next Throw Preparation
; ============================================================================
SO_NEW_GAME:
    LD A, 12
    LD (G_BALLS), A
    LD A, 9
    LD (G_LEFT), A
    XOR A
    LD (G_SCORE_LO), A
    LD (G_SCORE_HI), A
    LD (G_DOUBLES), A
    LD (G_VELO_TIER), A
    LD (G_SHARD_TMR), A
    LD (G_CLEAR_FL), A
    LD (G_LAST_PAN), A
    ; Stand all 9 panels up!
    LD HL, RAM_PANELS
    LD B, 9
.sp_up:
    LD (HL), 1
    INC HL
    DJNZ .sp_up
    ; Default Aim dead-center on Crimson Panel #5 (center = 128, 88 -> top-left = 120, 80)!
    LD A, 120
    LD (A_X), A
    LD A, 80
    LD (A_Y), A
    CALL RENDER_ARENA_BASE
    CALL SO_PREPARE_THROW
    RET

SO_PREPARE_THROW:
    XOR A
    LD (G_STATE), A
    LD (G_MARQ_ID), A
    LD (G_PIT_POSE), A
    LD (G_SHARD_TMR), A
    LD (P_DEPTH), A
    LD A, 80                ; Center gauge pointer
    LD (GAUGE_Y), A
    XOR A
    LD (GAUGE_DIR), A
    ; Pick subtle Arena Wind (-3..+3 px) — Calm (0) on first throw for instant clarity!
    LD A, (G_BALLS)
    CP 12
    JR NZ, .pw_rng
    XOR A
    JR .pw_set
.pw_rng:
    CALL NEXT_RNG
    AND 7
    CP 7
    JR C, .pw_ok
    LD A, 3
.pw_ok:
    SUB 3                   ; -3..+3 px!
.pw_set:
    LD (G_WIND), A
    CALL RENDER_TOP_BAR
    CALL RENDER_MARQUEE
    CALL RENDER_LEFT_TELEMETRY
    CALL UPDATE_BALL_RACK
    RET

SO_CHECK_NEW:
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
    CALL SO_NEW_GAME
    RET

; ============================================================================
; Main 60fps State Machine
; ============================================================================
SO_TICK:
    LD A, (G_SHARD_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (G_SHARD_TMR), A
    LD HL, SHARD_D
    INC (HL)
    INC (HL)
.t1:
    LD A, (G_STATE)
    OR A
    JP Z, ST_AIM
    CP 1
    JP Z, ST_GAUGE_TIMING
    CP 2
    JP Z, ST_PITCH_FLIGHT
    CP 3
    JP Z, ST_SHATTER_HOLD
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
    CALL SO_NEW_GAME
    RET

; --- State 0: 2D TARGET AIM OVER ALL 9 PANELS (AND SEAMS FOR 2-PANEL DOUBLE-KNOCK!) ---
ST_AIM:
    LD A, (V_KEY_L)
    OR A
    JR Z, .ar
    LD A, (A_X)
    CP 74
    JR C, .ar
    SUB 2
    LD (A_X), A
.ar: LD A, (V_KEY_R)
    OR A
    JR Z, .au
    LD A, (A_X)
    CP 166
    JR NC, .au
    ADD A, 2
    LD (A_X), A
.au: LD A, (V_KEY_U)
    OR A
    JR Z, .ad
    LD A, (A_Y)
    CP 34
    JR C, .ad
    SUB 2
    LD (A_Y), A
.ad: LD A, (V_KEY_D)
    OR A
    JR Z, .aa
    LD A, (A_Y)
    CP 126
    JR NC, .aa
    ADD A, 2
    LD (A_Y), A
.aa:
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
    ; Lock Aim & Start Vertical Pro Timing Gauge!!
    LD A, 1
    LD (G_STATE), A
    LD (G_MARQ_ID), A
    LD A, 36                ; Start needle at top of gauge sweeping fast through Red-Hot Bullseye!
    LD (GAUGE_Y), A
    XOR A
    LD (GAUGE_DIR), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_MARQUEE
    CALL RENDER_LEFT_TELEMETRY
    RET

; --- State 1: VERTICAL PRO TIMING & VELOCITY GAUGE ---
ST_GAUGE_TIMING:
    ; Sweep GAUGE_Y cleanly between 36 and 124 (Red-Hot Bullseye = 76..86, center = 80!)
    LD A, (GAUGE_DIR)
    OR A
    JR NZ, .g_up
    LD A, (GAUGE_Y)
    ADD A, 4
    CP 124
    JR C, .g_sd
    LD A, 124
    LD (GAUGE_Y), A
    LD A, 1
    LD (GAUGE_DIR), A
    JR .g_act
.g_sd:
    LD (GAUGE_Y), A
    JR .g_act
.g_up:
    LD A, (GAUGE_Y)
    SUB 4
    CP 36
    JR NC, .g_su
    LD A, 36
    LD (GAUGE_Y), A
    XOR A
    LD (GAUGE_DIR), A
    JR .g_act
.g_su:
    LD (GAUGE_Y), A

.g_act:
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

    ; RELEASE PITCH!! Evaluate Timing Precision from |GAUGE_Y - 80|!
    LD A, (GAUGE_Y)
    SUB 80
    JR NC, .gd_p
    NEG
.gd_p:
    CP 8
    JR C, .tier0            ; RED-HOT BULLSEYE (152 KM/H LASER — ZERO SCATTER + DOUBLE-KNOCK UNLOCKED!)
    CP 18
    JR C, .tier1            ; HOT GOLD (142 KM/H — ±2px)
    CP 30
    JR C, .tier2            ; GOOD CYAN (130 KM/H — ±5px)
    ; Outer Gray (108 KM/H — ±10px scatter!)
    LD A, 3
    LD (G_VELO_TIER), A
    LD A, 3
    LD (P_SPD), A
    LD B, 10
    JR .calc_tgt
.tier2:
    LD A, 2
    LD (G_VELO_TIER), A
    LD A, 4
    LD (P_SPD), A
    LD B, 5
    JR .calc_tgt
.tier1:
    LD A, 1
    LD (G_VELO_TIER), A
    LD A, 4
    LD (P_SPD), A
    LD B, 2
    JR .calc_tgt
.tier0:
    XOR A
    LD (G_VELO_TIER), A
    LD A, 5                 ; Blazing 152 KM/H Laser!
    LD (P_SPD), A
    LD B, 0

.calc_tgt:
    ; Final Impact Target = Aim + Arena Wind + Timing Scatter!
    LD A, (A_X)
    LD HL, G_WIND
    ADD A, (HL)
    LD C, A
    LD A, B
    OR A
    JR Z, .no_scx
    CALL NEXT_RNG
    AND 7
    SUB 3
    ADD A, C
    LD C, A
.no_scx:
    LD A, C
    LD (T_X), A

    LD A, (A_Y)
    LD C, A
    LD A, B
    OR A
    JR Z, .no_scy
    CALL NEXT_RNG
    AND 7
    SUB 3
    ADD A, C
    LD C, A
.no_scy:
    LD A, C
    LD (T_Y), A

    ; Consume 1 Ball & Launch 3D Shrinking Baseball from Foreground (120, 140)!
    LD HL, G_BALLS
    DEC (HL)
    LD A, 1
    LD (G_PIT_POSE), A      ; Pitcher whips into Follow-Through!
    XOR A
    LD (P_DEPTH), A
    LD A, 120
    LD (B_X), A
    LD A, 140
    LD (B_Y), A
    LD A, 2
    LD (G_STATE), A
    LD (G_MARQ_ID), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_MARQUEE
    CALL RENDER_LEFT_TELEMETRY
    CALL UPDATE_BALL_RACK
    RET

; --- State 2: 3D SHRINKING SEAMED BASEBALL FLIGHT (Foreground 120,140 -> Board T_X,T_Y!) ---
ST_PITCH_FLIGHT:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (P_DEPTH)
    LD HL, P_SPD
    ADD A, (HL)
    CP 64
    JR C, .pf_ok
    LD A, 64
.pf_ok:
    LD (P_DEPTH), A

    ; Project X = 120 + ((T_X - 120) * P_DEPTH) / 64
    LD A, (T_X)
    SUB 120
    LD B, A
    LD A, (P_DEPTH)
    CALL MUL_S8_D64
    ADD A, 120
    LD (B_X), A

    ; Project Y = 140 + ((T_Y - 140) * P_DEPTH) / 64
    LD A, (T_Y)
    SUB 140
    LD B, A
    LD A, (P_DEPTH)
    CALL MUL_S8_D64
    ADD A, 140
    LD (B_Y), A

    LD A, (P_DEPTH)
    CP 64
    RET C

    ; IMPACT ON THE 3x3 STEEL BOARD!! Evaluate Single Hit OR 2-Panel DOUBLE-KNOCK!!
    CALL RESOLVE_BOARD_IMPACT
    RET

MUL_S8_D64:
    LD E, A
    LD A, B
    OR A
    RET Z
    LD D, 0
    BIT 7, A
    JR Z, .mp
    NEG
    LD D, 1
.mp:
    LD HL, 0
    LD B, A
    LD A, D
    PUSH AF
    LD D, 0
.ml: ADD HL, DE
    DJNZ .ml
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP BC
    BIT 0, B
    RET Z
    NEG
    RET

; ============================================================================
; 3x3 BOARD IMPACT & 2-PANEL DOUBLE-KNOCK ("2-MAI NUKI") EVALUATOR!!
; ============================================================================
RESOLVE_BOARD_IMPACT:
    ; Impact center = (T_X + 8, T_Y + 8)
    LD A, (T_X)
    ADD A, 8
    LD (TMP_0), A           ; IX
    LD A, (T_Y)
    ADD A, 8
    LD (TMP_1), A           ; IY

    ; Check board bounds: IX in 80..175, IY in 40..135
    LD A, (TMP_0)
    CP 80
    JP C, .hit_miss
    CP 176
    JP NC, .hit_miss
    LD A, (TMP_1)
    CP 40
    JP C, .hit_miss
    CP 136
    JP NC, .hit_miss

    ; Compute Col (0..2) = (IX - 80) >> 5, Row (0..2) = (IY - 40) >> 5
    LD A, (TMP_0)
    SUB 80
    LD (TMP_2), A           ; rel_x (0..95)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A                 ; B = col (0..2)

    LD A, (TMP_1)
    SUB 40
    LD (TMP_3), A           ; rel_y (0..95)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A                 ; C = row (0..2)

    ; Primary Panel ID = row*3 + col (0..8)
    ADD A, A
    ADD A, C
    ADD A, B
    LD D, A                 ; D = primary panel 0..8
    LD E, $FF               ; E = secondary panel ($FF = none)

    ; DOUBLE-KNOCK CHECK: Red-Hot 152 KM/H Laser (G_VELO_TIER == 0) hitting within ±5px of an interior seam!
    LD A, (G_VELO_TIER)
    OR A
    JR NZ, .no_dk
    ; Check horizontal seam X=32 (between col 0 & 1) or X=64 (between col 1 & 2)
    LD A, (TMP_2)
    SUB 32
    JR NC, .hx1p
    NEG
.hx1p:
    CP 6
    JR NC, .chk_hx2
    ; Seam between col 0 and col 1!
    LD A, C
    ADD A, A
    ADD A, C
    LD D, A                 ; row*3 + 0
    INC A
    LD E, A                 ; row*3 + 1
    JR .no_dk
.chk_hx2:
    LD A, (TMP_2)
    SUB 64
    JR NC, .hx2p
    NEG
.hx2p:
    CP 6
    JR NC, .chk_vy1
    ; Seam between col 1 and col 2!
    LD A, C
    ADD A, A
    ADD A, C
    INC A
    LD D, A                 ; row*3 + 1
    INC A
    LD E, A                 ; row*3 + 2
    JR .no_dk
.chk_vy1:
    LD A, (TMP_3)
    SUB 32
    JR NC, .vy1p
    NEG
.vy1p:
    CP 6
    JR NC, .chk_vy2
    ; Seam between row 0 and row 1!
    LD D, B                 ; 0*3 + col
    LD A, B
    ADD A, 3
    LD E, A                 ; 1*3 + col
    JR .no_dk
.chk_vy2:
    LD A, (TMP_3)
    SUB 64
    JR NC, .vy2p
    NEG
.vy2p:
    CP 6
    JR NC, .no_dk
    ; Seam between row 1 and row 2!
    LD A, B
    ADD A, 3
    LD D, A                 ; 1*3 + col
    ADD A, 3
    LD E, A                 ; 2*3 + col

.no_dk:
    ; Knock down Primary D (and Secondary E if != $FF)! Count new knockdowns in B!
    LD B, 0
    LD A, D
    CALL TRY_KNOCK_PANEL_A
    JR NC, .nk1
    INC B
    LD A, D
    INC A
    LD (G_LAST_PAN), A
.nk1:
    LD A, E
    CP $FF
    JR Z, .nk2
    CALL TRY_KNOCK_PANEL_A
    JR NC, .nk2
    INC B
.nk2:
    LD A, B
    OR A
    JR Z, .hit_already

    ; SHATTER EFFECT!! Launch 4 Flying Panel Shards + Smash Starburst!
    LD A, (T_X)
    LD (SHARD_X), A
    LD A, (T_Y)
    LD (SHARD_Y), A
    LD A, 2
    LD (SHARD_D), A
    LD A, 26
    LD (G_SHARD_TMR), A

    LD A, B
    CP 2
    JR NC, .is_dk
    ; Single Panel Smash (+200 pts, Center #5 = +300!)
    LD A, (G_LAST_PAN)
    CP 5
    LD HL, 300
    JR Z, .s_add
    LD HL, 200
.s_add:
    CALL ADD_SCORE_HL
    LD A, 3                 ; PANEL #N SMASH!!
    LD (G_MARQ_ID), A
    LD A, 1                 ; Board Smash SFX!
    CALL PLAY_SFX
    JR .done_hit

.is_dk:
    ; 2-PANEL DOUBLE KNOCK!! (+600 BONUS!!)
    LD HL, G_DOUBLES
    INC (HL)
    LD HL, 600
    CALL ADD_SCORE_HL
    LD A, 4                 ; DOUBLE KNOCK!!
    LD (G_MARQ_ID), A
    LD A, 4                 ; Celebratory Fanfare!
    CALL PLAY_SFX
    JR .done_hit

.hit_already:
    LD A, 6                 ; THROUGH OPEN HOLE!
    LD (G_MARQ_ID), A
    LD A, 2
    CALL PLAY_SFX
    JR .done_hit

.hit_miss:
    LD A, 5                 ; OFF THE FRAME!!
    LD (G_MARQ_ID), A
    LD A, 2
    CALL PLAY_SFX

.done_hit:
    LD A, 3
    LD (G_STATE), A
    LD A, 52
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    CALL RENDER_MARQUEE
    CALL RENDER_LEFT_TELEMETRY
    RET

; Try to knock down panel A (0..8). Returns Carry=1 if it was standing (and flips it to cavity in VRAM!)
TRY_KNOCK_PANEL_A:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, RAM_PANELS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .tk_no
    LD (HL), 0
    LD HL, G_LEFT
    DEC (HL)
    LD A, E
    CALL STAMP_PANEL_VRAM_A
    POP DE
    POP BC
    SCF
    RET
.tk_no:
    POP DE
    POP BC
    OR A
    RET

ST_SHATTER_HOLD:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ

    ; Check PERFECT CLEAR (all 9 panels down!)
    LD A, (G_LEFT)
    OR A
    JR Z, .perfect_clear

    ; Check Out of Balls!
    LD A, (G_BALLS)
    OR A
    JP NZ, SO_PREPARE_THROW

    ; Game Over (out of balls)
    LD A, 4
    LD (G_STATE), A
    LD A, 8                 ; GAME OVER!
    LD (G_MARQ_ID), A
    LD A, 2
    CALL PLAY_SFX
    CALL RENDER_MARQUEE
    RET

.perfect_clear:
    ; PERFECT CLEAR!! Bonus +500 + Remaining Balls * 200!!
    LD A, 1
    LD (G_CLEAR_FL), A
    LD HL, 500
    CALL ADD_SCORE_HL
    LD A, (G_BALLS)
    OR A
    JR Z, .pc_go
    LD B, A
.pc_b:
    PUSH BC
    LD HL, 200
    CALL ADD_SCORE_HL
    POP BC
    DJNZ .pc_b
.pc_go:
    LD A, 4
    LD (G_STATE), A
    LD A, 7                 ; PERFECT CLEAR!!
    LD (G_MARQ_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_MARQUEE
    RET

ADD_SCORE_HL:
    EX DE, HL
    LD HL, (G_SCORE_LO)
    ADD HL, DE
    LD (G_SCORE_LO), HL
    RET

; ============================================================================
; FULL TV-STUDIO ARENA & 3x3 PANEL RENDERER
; ============================================================================
RENDER_ARENA_BASE:
    ; Row 0: Slim-Font Broadcast Header (Bank 0 224..255)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Rows 1..17: Deep TV Arena Navy (tile 1)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 17*32 - 1
    LD (HL), 1
    LDIR

    ; Row 1: Overhead Stage Trusses (tile 3) + Twin Studio Spotlights (cols 2, 5, 26, 29 = tile 2)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD A, 2
    LD (RAM_PNT + 1*32 + 2), A
    LD (RAM_PNT + 1*32 + 5), A
    LD (RAM_PNT + 1*32 + 26), A
    LD (RAM_PNT + 1*32 + 29), A

    ; Row 3 Wings: Studio Crowd + Stage Lights!
    LD HL, RAM_PNT + 3*32
    LD B, 8
.cw1: LD (HL), 15
    INC HL
    DJNZ .cw1
    LD HL, RAM_PNT + 3*32 + 24
    LD B, 8
.cw2: LD (HL), 15
    INC HL
    DJNZ .cw2

    ; Center TV Studio LED Marquee (Rows 1..3, cols 8..23 — Row 2 uses Bank 0 slim tiles 128..141!)
    LD HL, RAM_PNT + 1*32 + 8
    LD (HL), 7
    INC HL
    LD B, 14
.mt: LD (HL), 8
    INC HL
    DJNZ .mt
    LD (HL), 9

    LD HL, RAM_PNT + 2*32 + 8
    LD (HL), 10
    INC HL
    LD A, 128
    LD B, 14
    CALL FILL_SEQ_N
    LD (HL), 11

    LD HL, RAM_PNT + 3*32 + 8
    LD (HL), 12
    INC HL
    LD B, 14
.mb: LD (HL), 13
    INC HL
    DJNZ .mb
    LD (HL), 14

    ; Rows 18..23: Clean Two-Tone Emerald Arena Turf (tiles 4 & 5!)
    LD B, 18
.tr:
    LD A, B
    CALL PNT_ROW_HL
    LD C, 0
.tc:
    LD A, C
    AND 2
    LD A, 4
    JR Z, .ts
    LD A, 5
.ts: LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 32
    JR C, .tc
    INC B
    LD A, B
    CP 24
    JR C, .tr

    ; RIVETED STEEL 3x3 TARGET BOARD FRAME (Rows 4..17, cols 9..22!)
    LD HL, RAM_PNT + 4*32 + 9
    LD (HL), 16
    INC HL
    LD B, 12
.bt: LD (HL), 17
    INC HL
    DJNZ .bt
    LD (HL), 18

    LD B, 5
.bp:
    LD A, B
    CALL PNT_ROW_HL
    PUSH HL
    LD DE, 9
    ADD HL, DE
    LD (HL), 19             ; Left Steel Post
    POP HL
    LD DE, 22
    ADD HL, DE
    LD (HL), 20             ; Right Steel Post
    INC B
    LD A, B
    CP 17
    JR C, .bp

    LD HL, RAM_PNT + 17*32 + 9
    LD (HL), 21
    INC HL
    LD B, 12
.bb: LD (HL), 22
    INC HL
    DJNZ .bb
    LD (HL), 23

    ; Steel Support Stand Legs (Rows 18..19, cols 10 & 21) on Emerald Turf!
    LD A, 24
    LD (RAM_PNT + 18*32 + 10), A
    LD (RAM_PNT + 19*32 + 10), A
    LD (RAM_PNT + 18*32 + 21), A
    LD (RAM_PNT + 19*32 + 21), A

    ; Stamp ALL 9 Huge 32x32 Glossy Numbered Panels into RAM_PNT!
    XOR A
.all_p:
    PUSH AF
    CALL STAMP_PANEL_PNT_A
    POP AF
    INC A
    CP 9
    JR C, .all_p

    ; LEFT TELEMETRY & WIND WINDOW (Rows 8..14, cols 0..7 — 100% inside Bank 1!)
    LD HL, RAM_PNT + 8*32 + 0
    LD (HL), 7
    INC HL
    LD B, 6
.lt: LD (HL), 8
    INC HL
    DJNZ .lt
    LD (HL), 9
    LD HL, RAM_PNT + 14*32 + 0
    LD (HL), 12
    INC HL
    LD B, 6
.lb: LD (HL), 13
    INC HL
    DJNZ .lb
    LD (HL), 14
    ; 5 Slim-Font Rows inside Left Panel (Bank 1 tiles 128..157)
    LD HL, RAM_PNT + 9*32 + 0
    LD A, 128
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 10*32 + 0
    LD A, 134
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 11*32 + 0
    LD A, 140
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 12*32 + 0
    LD A, 146
    CALL PUT_SLIM6
    LD HL, RAM_PNT + 13*32 + 0
    LD A, 152
    CALL PUT_SLIM6

    ; RIGHT VERTICAL PRO TIMING & VELOCITY GAUGE (Rows 4..17, cols 25..28!)
    LD HL, RAM_PNT + 4*32 + 25
    LD (HL), 7
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), 9
    LD HL, RAM_PNT + 17*32 + 25
    LD (HL), 12
    INC HL
    LD (HL), 13
    INC HL
    LD (HL), 13
    INC HL
    LD (HL), 14
    ; Populate colored timing zones on Rows 5..16!
    LD HL, GAUGE_ZONE_TBL
    LD B, 5
.gz_l:
    LD C, (HL)
    INC HL
    PUSH HL
    PUSH BC
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 25
    ADD HL, DE
    POP BC
    LD (HL), 10             ; Frame Left
    INC HL
    LD (HL), C              ; Colored Gauge Bar!
    INC HL
    LD (HL), 0              ; Black track for glowing Needle Sprite!
    INC HL
    LD (HL), 11             ; Frame Right
    POP HL
    INC B
    LD A, B
    CP 17
    JR C, .gz_l

    ; BOTTOM VISUAL 12-BALL RACK (Rows 20..22, cols 9..22!)
    LD HL, RAM_PNT + 20*32 + 9
    LD (HL), 7
    INC HL
    LD B, 12
.rt: LD (HL), 8
    INC HL
    DJNZ .rt
    LD (HL), 9
    LD HL, RAM_PNT + 22*32 + 9
    LD (HL), 12
    INC HL
    LD B, 12
.rb: LD (HL), 13
    INC HL
    DJNZ .rb
    LD (HL), 14
    LD A, 10
    LD (RAM_PNT + 21*32 + 9), A
    LD A, 11
    LD (RAM_PNT + 21*32 + 22), A

    ; Blit full initial screen to VRAM!
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

GAUGE_ZONE_TBL:
    DB 25, 25, 26, 26, 27, 28, 28, 27, 26, 26, 25, 25

PUT_SLIM6:
    LD (HL), 10
    INC HL
    LD B, 6
    CALL FILL_SEQ_N
    LD (HL), 11
    RET

; Stamp 4x4 Panel A (0..8) into RAM_PNT (either Standing Glossy Numbered Plate OR Dark Knocked-Out Cavity!)
STAMP_PANEL_PNT_A:
    LD E, A
    LD D, 0
    LD HL, RAM_PANELS
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A           ; 1=standing, 0=knocked out

    ; Lookup PANEL_DEF[E*4]
    LD A, E
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PANEL_DEF
    ADD HL, DE
    LD C, (HL)              ; col0
    INC HL
    LD B, (HL)              ; row0
    INC HL
    LD D, (HL)              ; border_base
    INC HL
    LD E, (HL)              ; digit_base

    LD A, (TMP_0)
    OR A
    JR NZ, .sp_st
    ; Knocked-Out Dark Cavity! Border=56..63, Inner=100!
    LD D, 56
    LD E, 100
.sp_st:
    ; Row 0: [D][D+1][D+1][D+2]
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    POP BC
    PUSH DE
    LD E, C
    LD D, 0
    ADD HL, DE
    POP DE
    LD A, D
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    ; Row 1: [D+3][inner TL][inner TR][D+4]
    INC B
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    POP BC
    PUSH DE
    LD E, C
    LD D, 0
    ADD HL, DE
    POP DE
    LD A, D
    ADD A, 3
    LD (HL), A
    INC HL
    LD A, (TMP_0)
    OR A
    JR NZ, .r1_d
    LD (HL), 100
    INC HL
    LD (HL), 100
    JR .r1_e
.r1_d:
    LD (HL), E
    INC HL
    LD A, E
    INC A
    LD (HL), A
.r1_e:
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A

    ; Row 2: [D+3][inner BL][inner BR][D+4]
    INC B
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    POP BC
    PUSH DE
    LD E, C
    LD D, 0
    ADD HL, DE
    POP DE
    LD A, D
    ADD A, 3
    LD (HL), A
    INC HL
    LD A, (TMP_0)
    OR A
    JR NZ, .r2_d
    LD (HL), 100
    INC HL
    LD (HL), 100
    JR .r2_e
.r2_d:
    LD A, E
    ADD A, 2
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
.r2_e:
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A

    ; Row 3: [D+5][D+6][D+6][D+7]
    INC B
    PUSH BC
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    POP BC
    PUSH DE
    LD E, C
    LD D, 0
    ADD HL, DE
    POP DE
    LD A, D
    ADD A, 5
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    RET

STAMP_PANEL_VRAM_A:
    CALL STAMP_PANEL_PNT_A
    ; Refresh board rows 5..16 cleanly in VRAM (384B — ultra fast!)
    DI
    LD HL, RAM_PNT + 5*32
    LD DE, VRAM_PNT + 5*32
    LD BC, 384
    CALL VDP_LDIRVM
    EI
    RET

UPDATE_BALL_RACK:
    LD HL, RAM_PNT + 21*32 + 10
    LD A, (G_BALLS)
    LD B, A
    LD C, 12
.br_l:
    LD A, B
    OR A
    JR Z, .br_u
    DEC B
    LD (HL), 29             ; Lit White Baseball
    JR .br_n
.br_u:
    LD (HL), 30             ; Dim Used Slot
.br_n:
    INC HL
    DEC C
    JR NZ, .br_l
    DI
    LD HL, RAM_PNT + 21*32 + 10
    LD DE, VRAM_PNT + 21*32 + 10
    LD BC, 12
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Top Broadcast Bar, Live Center LED Marquee, & Left Telemetry Window
; ============================================================================
RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_BALLS
    CALL APP_STR_DE
    LD A, (G_BALLS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 78
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_LEFT
    CALL APP_STR_DE
    LD A, (G_LEFT)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 134
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_PTS
    CALL APP_STR_DE
    LD HL, (G_SCORE_LO)
    CALL APP_DEC4_HL_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 192
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 9)*8
    LD BC, 7*8
    LD A, $F1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 16)*8
    LD BC, 7*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 23)*8
    LD BC, 9*8
    LD A, $31
    CALL VDP_FILLVM
    EI
    RET

; Live Center TV LED Marquee (Bank 0 tiles 128..141 = 14 tiles = 112px!)
RENDER_MARQUEE:
    CALL SLIM_CLEAR_ROW
    LD A, (G_MARQ_ID)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, MARQ_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    EX DE, HL
    PUSH BC
    LD B, 8
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 128*8
    LD A, C
    LD BC, 112
    CALL SLIM_UPLOAD_N
    RET

MARQ_TBL:
    DW STR_M0
    DB $71
    DW STR_M1
    DB $B1
    DW STR_M2
    DB $F1
    DW STR_M3
    DB $31
    DW STR_M4
    DB $B1
    DW STR_M5
    DB $91
    DW STR_M6
    DB $E1
    DW STR_M7
    DB $B1
    DW STR_M8
    DB $91

; Left Framed Telemetry & Wind Window (Bank 1 tiles 128..157, 6 tiles x 5 rows!)
RENDER_LEFT_TELEMETRY:
    ; Row 9 (128..133): WIND: L-2 / R+2 / CALM
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_WIND
    CALL APP_STR_DE
    LD A, (G_WIND)
    OR A
    JR NZ, .wnz
    LD A, '0'
    LD (DE), A
    INC DE
    JR .wdn
.wnz:
    BIT 7, A
    JR Z, .wpos
    NEG
    LD B, A
    LD A, 'L'
    LD (DE), A
    INC DE
    LD A, B
    ADD A, '0'
    LD (DE), A
    INC DE
    JR .wdn
.wpos:
    LD B, A
    LD A, 'R'
    LD (DE), A
    INC DE
    LD A, B
    ADD A, '0'
    LD (DE), A
    INC DE
.wdn:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 48
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; Row 10 (134..139): Live Pitch Speed KM/H!
    CALL SLIM_CLEAR_ROW
    LD A, (G_VELO_TIER)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, VELO_TBL
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 134*8
    LD BC, 48
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; Row 11 (140..145): 2X KNOCK COUNT!
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_2X
    CALL APP_STR_DE
    LD A, (G_DOUBLES)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 140*8
    LD BC, 48
    LD A, $31
    CALL SLIM_UPLOAD_N

    ; Row 12 (146..151): SEAM=2X!
    CALL SLIM_CLEAR_ROW
    LD HL, STR_SEAM
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 146*8
    LD BC, 48
    LD A, $F1
    CALL SLIM_UPLOAD_N

    ; Row 13 (152..157): [SPC]ACT
    CALL SLIM_CLEAR_ROW
    LD HL, STR_SPC
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 152*8
    LD BC, 48
    LD A, $31
    CALL SLIM_UPLOAD_N
    RET

VELO_TBL:
    DW STR_V0, STR_V1, STR_V2, STR_V3

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (STRICTLY <= 4 SPRITES/SCANLINE!)
; ============================================================================
SO_BUILD_SAT:
    LD HL, RAM_SAT_BUF

    ; 1) 5-STAGE 3D SHRINKING SEAMED BASEBALL (when G_STATE == 2!)
    LD A, (G_STATE)
    CP 2
    JR NZ, .no_ball
    ; P_DEPTH: 0..11 -> 10x10 Seamed (16+20), 12..25 -> 8x8 (12), 26..40 -> 6x6 (8), 41..54 -> 4x4 (4), 55+ -> 2x2 (0)
    LD A, (P_DEPTH)
    CP 12
    JR C, .b_big
    CP 26
    LD B, 12
    JR C, .b_1l
    CP 41
    LD B, 8
    JR C, .b_1l
    CP 55
    LD B, 4
    JR C, .b_1l
    LD B, 0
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
    JR .no_ball
.b_big:
    ; Foreground 10x10 Seamed Baseball (Red Seams + White Sphere)
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 20             ; Red Seams
    INC HL
    LD (HL), $08
    INC HL
    LD A, (B_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (B_X)
    LD (HL), A
    INC HL
    LD (HL), 16             ; White Sphere
    INC HL
    LD (HL), $0F
    INC HL
.no_ball:

    ; 2) SHATTERED BOARD SHARDS & IMPACT STARBURST (when G_SHARD_TMR > 0!)
    LD A, (G_SHARD_TMR)
    OR A
    JP Z, .no_sh
    CP 20
    JR C, .sh_fly
    ; Initial Impact Starburst (frames 26..20)!
    LD A, (SHARD_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHARD_X)
    LD (HL), A
    INC HL
    LD (HL), 40             ; Impact Starburst!
    INC HL
    LD (HL), $0F
    INC HL
.sh_fly:
    ; 4 Flying Shattered Board Shards (Upper pair + Lower pair = strictly <= 2 per scanline!)
    LD A, (SHARD_D)
    LD B, A                 ; expansion delta (2..54)
    ; Shard 1: Up-Left (White)
    LD A, (SHARD_Y)
    SUB B
    CP 8
    JR NC, .s1o
    LD A, 8
.s1o:
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHARD_X)
    SUB B
    LD (HL), A
    INC HL
    LD (HL), 32
    INC HL
    LD (HL), $0F
    INC HL
    ; Shard 2: Up-Right (Gold)
    LD A, (SHARD_Y)
    SUB B
    CP 8
    JR NC, .s2o
    LD A, 8
.s2o:
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHARD_X)
    ADD A, B
    LD (HL), A
    INC HL
    LD (HL), 36
    INC HL
    LD (HL), $0B
    INC HL
    ; Shard 3: Down-Left (Gold)
    LD A, (SHARD_Y)
    ADD A, B
    CP 150
    JR C, .s3o
    LD A, 150
.s3o:
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHARD_X)
    SUB B
    LD (HL), A
    INC HL
    LD (HL), 36
    INC HL
    LD (HL), $0B
    INC HL
    ; Shard 4: Down-Right (White)
    LD A, (SHARD_Y)
    ADD A, B
    CP 150
    JR C, .s4o
    LD A, 150
.s4o:
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHARD_X)
    ADD A, B
    LD (HL), A
    INC HL
    LD (HL), 32
    INC HL
    LD (HL), $0F
    INC HL
    JP .draw_pit

.no_sh:
    ; 3) 2D TARGET AIM RETICLE (Visible during Aim, Timing, and Flight!)
    LD A, (G_STATE)
    CP 3
    JR NC, .draw_pit
    LD A, (A_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (A_X)
    LD (HL), A
    INC HL
    LD (HL), 24             ; Pro Target Reticle!
    INC HL
    ; Blink crisp Black ($01) <-> Pure White ($0F) so Reticle pops 100% on Gold, Cyan, Red #5, and Dark Cavities!
    LD A, (V_FRAME)
    AND 4
    LD A, $01
    JR Z, .ac1
    LD A, $0F
.ac1:
    LD (HL), A
    INC HL

    ; 4) VERTICAL TIMING GAUGE POINTER ARROW (x=214 pointing cleanly at col 26 bar!)
    LD A, (GAUGE_Y)
    DEC A
    LD (HL), A
    INC HL
    LD (HL), 214
    INC HL
    LD (HL), 28             ; Glowing Left-Pointing Arrow!
    INC HL
    LD A, (G_STATE)
    CP 1
    LD A, $0B               ; Bright Gold when actively sweeping!
    JR Z, .gc1
    LD A, $0F
.gc1:
    LD (HL), A
    INC HL

.draw_pit:
    ; 5) FOREGROUND BACK-VIEW PRO PITCHER (Bottom-Left Turf x=24, y=156..187 -> ZERO overlap w/ board or ball!)
    LD A, (G_PIT_POSE)
    OR A
    LD B, 44                ; Pose 0: Ready Back-View (#18)
    JR Z, .pp1
    LD B, 68                ; Pose 1: Whipped Follow-Through!
.pp1:
    LD E, 24
    LD C, $04               ; Royal Blue Pro Cap & Sleeves!
    LD D, 155
    CALL EMIT_3L_16
    LD D, 171
    CALL EMIT_3L_16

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

SO_BLIT_SAT:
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

SO_PSG_UPDATE:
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
    ; Crisp Board Smash Noise + Punch!
    LD A, 6
    LD E, 8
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

STR_TITLE:     DB "STRUCK OUT 9", 0
STR_BALLS:     DB "BALL:", 0
STR_LEFT:      DB "LEFT:", 0
STR_PTS:       DB "PTS:", 0

STR_M0:        DB "AIM PANEL + [SPC]!", 0
STR_M1:        DB "HIT RED SWEET SPOT!", 0
STR_M2:        DB "FASTBALL RELEASE!!", 0
STR_M3:        DB "DIRECT SMASH!! +200", 0
STR_M4:        DB "DOUBLE KNOCK!! +600", 0
STR_M5:        DB "OFF THE STEEL FRAME!", 0
STR_M6:        DB "THROUGH OPEN PANEL!", 0
STR_M7:        DB "PERFECT CLEAR!! 9/9!", 0
STR_M8:        DB "GAME OVER! [SPC]NEW", 0

STR_WIND:      DB "WIND:", 0
STR_2X:        DB "2X:", 0
STR_SEAM:      DB "SEAM=2X", 0
STR_SPC:       DB "[SPC]GO", 0

STR_V0:        DB "152 KM/H", 0
STR_V1:        DB "142 KM/H", 0
STR_V2:        DB "130 KM/H", 0
STR_V3:        DB "108 KM/H", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/struckout_assets/so_sgt.bin"
    ORG $6800
DATA_PGT:
    INCBIN "build/struckout_assets/so_pgt.bin"
DATA_PCT:
    INCBIN "build/struckout_assets/so_pct.bin"
"""

def build_struckout():
    src = make_struckout_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_struckout.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_struckout.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_struckout.rom (STRUCK OUT 9): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_struckout()
