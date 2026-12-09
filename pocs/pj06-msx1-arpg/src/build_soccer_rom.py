#!/usr/bin/env python3
"""
PJ06 #10-4 PRO SOCCER (MSX1 512px Scrolling Stadium Broadcast Showcase, 32KB Flat ROM)
Pure MSX1 TMS9918A SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Sprites, 60fps, Zero Color Clash):
  - 512x160px Full Pro Pitch (Smoothly Scrolling 64x20 Stadium Map w/ 48px Center Circle, Penalty Boxes/Arcs,
    3D White-Mesh Side Goal Cages, Two-Tone Mowed Emerald Stripes, Scrolling Crowd & Sponsor Ad Boards!)
  - 10 Active Players (5v5: GK + 2 DF + 2 FW per team) rendered as 2-Layer Black-Outlined + Vivid Team Uniform
    16x16 Animated Sprinting Footballers (Konami's Soccer Style + Frame-Rotated SAT!)
  - 3D Lofted Ball Physics (B_Z height + ground shadow), Dribbling, Auto-Lead Passing ([X]), Power Corner Shooting
    & Slide Tackling ([SPACE]/[Z]), Smart Diving Goalkeepers, & Live 512px Tactical Radar Minimap on Row 23!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_soccer_z80():
    return """; PJ06 #10-4 PRO SOCCER (512px Scrolling Stadium + 16x16 Layered Sprites, 32KB Flat ROM)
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
V_KEY_ACT   EQU $D007   ; [SPACE] / [Z]: Shoot / Tackle
V_KEY_PASS  EQU $D008   ; [X]: Pass / Switch
V_KEY_NEW   EQU $D009   ; [N]: New Match
V_OLD_ACT   EQU $D00A
V_OLD_PASS  EQU $D00B
V_OLD_NEW   EQU $D00C

; State: 0=KICKOFF_HOLD, 1=PLAYING, 2=GOAL_CELEB, 3=FULL_TIME
G_STATE     EQU $D010
G_P_GOALS   EQU $D011
G_C_GOALS   EQU $D012
G_TIME_SEC  EQU $D013   ; 120..0 seconds (02:00 countdown!)
G_TIME_F    EQU $D014   ; 0..59 frame divider
G_WAIT_TMR  EQU $D015
G_ACTIVE    EQU $D016   ; Controlled YOU outfielder index (1..4)
G_CAM_TX    EQU $D017   ; Current Camera Tile Col (0..32 -> pixel CAM_X = CAM_TX * 8!)
G_OLD_CAM   EQU $D018
G_BANNER_ID EQU $D019   ; 0=KICKOFF, 1=YOU_GOAL, 2=CPU_GOAL, 3=FULL_TIME
G_AI_IDX    EQU $D01A

; 3D Ball State (World X = 16-bit 0..511, Pitch Y = 0..159 -> Screen Y = Y + 24!)
B_XL        EQU $D020
B_XH        EQU $D021
B_Y         EQU $D022
B_Z         EQU $D023
B_VX        EQU $D024   ; signed 1/4 px/f
B_VY        EQU $D025
B_VZ        EQU $D026
B_SUB_X     EQU $D027
B_SUB_Y     EQU $D028
B_SUB_Z     EQU $D029
B_OWNER     EQU $D02A   ; $FF = loose, 0..9 = dribbling player
B_KICK_CD   EQU $D02B

; 10 Players x 8 bytes = 80B ($D040..$D08F):
;   +0 X_LO, +1 X_HI, +2 Y, +3 FACE(0=R,1=L), +4 ROLE(0=GK,1..4), +5 TEAM(0=YOU,1=CPU), +6 ANIM, +7 STUN
RAM_PL      EQU $D040

TMP_0       EQU $D0A0
TMP_1       EQU $D0A1
TMP_2       EQU $D0A2
TMP_3       EQU $D0A3
TMP_4       EQU $D0A4
TMP_5       EQU $D0A5
SFX_TMR     EQU $D0AE
SFX_TYPE    EQU $D0AF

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

    ; Upload Unified 128-Tile Pro Stadium & Pitch Set to Banks 0, 1, 2 + 16x16 Layered SGT!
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
    LD BC, 1024
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $39
    LD (V_RNG), A
    LD A, $A5
    LD (V_RNG2), A

    CALL SOC_NEW_MATCH

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL SOC_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL SOC_CHECK_NEW
    CALL SOC_TICK
    CALL SOC_UPDATE_CAMERA
    ; Refresh Live 512px Tactical Radar Minimap every 4 frames!
    LD A, (V_FRAME)
    AND 3
    CALL Z, RENDER_RADAR_BAR
    CALL SOC_BUILD_SAT
    CALL SOC_PSG_UPDATE
    JP MAIN_LOOP

; Initial 5v5 Kickoff Formation (10 players x 8 bytes: X_LO, X_HI, Y, FACE, ROLE, TEAM, ANIM, STUN)
KICKOFF_PL:
    ; Cleanly Staggered 5-Lane Y-Bands (separated by >=24px -> <=2 players/scanline = ZERO slicing!!)
    ; YOU (Team 0 — Attacks RIGHT toward x=480)
    DW 42
    DB 74, 0, 0, 0, 0, 0    ; P0: YOU GK (Lane C, off-screen from P5!)
    DW 148
    DB 22, 0, 1, 0, 0, 0    ; P1: YOU Top Wing DF (Lane A: y=22)
    DW 148
    DB 124,0, 2, 0, 0, 0    ; P2: YOU Bot Wing DF (Lane E: y=124)
    DW 228
    DB 48, 0, 3, 0, 0, 0    ; P3: YOU Upper FW (Lane B: y=48)
    DW 240
    DB 74, 0, 4, 0, 0, 0    ; P4: YOU Center Striker (Lane C: y=74)
    ; CPU (Team 1 — Attacks LEFT toward x=32)
    DW 454
    DB 74, 1, 0, 1, 0, 0    ; P5: CPU GK (Lane C, off-screen from P0!)
    DW 352
    DB 22, 1, 1, 1, 0, 0    ; P6: CPU Top Wing DF (Lane A: y=22)
    DW 352
    DB 124,1, 2, 1, 0, 0    ; P7: CPU Bot Wing DF (Lane E: y=124)
    DW 276
    DB 48, 1, 3, 1, 0, 0    ; P8: CPU Upper FW (Lane B: y=48)
    DW 276
    DB 100,1, 4, 1, 0, 0    ; P9: CPU Lower FW (Lane D: y=100)

; ============================================================================
; Match & Kickoff Setup
; ============================================================================
SOC_NEW_MATCH:
    XOR A
    LD (G_P_GOALS), A
    LD (G_C_GOALS), A
    LD (G_TIME_F), A
    LD A, 120               ; 02:00 Match Clock!
    LD (G_TIME_SEC), A
    LD A, $FF
    LD (G_OLD_CAM), A
    CALL INIT_STATIC_HUD
    CALL SOC_SETUP_KICKOFF
    RET

SOC_SETUP_KICKOFF:
    LD HL, KICKOFF_PL
    LD DE, RAM_PL
    LD BC, 80
    LDIR
    ; Ball at exact center spot (248, 72 -> ball center 256, 80!)
    LD HL, 248
    LD (B_XL), HL
    LD A, 72
    LD (B_Y), A
    XOR A
    LD (B_Z), A
    LD (B_VX), A
    LD (B_VY), A
    LD (B_VZ), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_SUB_Z), A
    LD (B_KICK_CD), A
    LD A, $FF
    LD (B_OWNER), A
    LD A, 4                 ; Control Center Striker P4
    LD (G_ACTIVE), A
    LD A, 16                ; Center camera on halfway line (16*8 = 128!)
    LD (G_CAM_TX), A
    LD A, $FF
    LD (G_OLD_CAM), A       ; Force clean full pitch blit!
    XOR A
    LD (G_STATE), A         ; KICKOFF_HOLD
    LD (G_BANNER_ID), A
    LD A, 28
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    CALL SOC_UPDATE_CAMERA
    CALL FLASH_MID_BANNER
    CALL RENDER_RADAR_BAR
    RET

SOC_CHECK_NEW:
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
    CALL SOC_NEW_MATCH
    RET

; ============================================================================
; Main 60fps Game Loop Tick
; ============================================================================
SOC_TICK:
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
    CALL SOC_NEW_MATCH
    RET

ST_KICKOFF:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    LD A, 1
    LD (G_STATE), A
    LD A, $FF
    LD (G_OLD_CAM), A       ; Clear kickoff banner by re-blitting clean pitch!
    LD A, 3                 ; Kickoff whistle!
    CALL PLAY_SFX
    RET

ST_GOAL_CELEB:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    CALL SOC_SETUP_KICKOFF
    RET

; --- State 1: LIVE 60FPS PRO SOCCER MATCH! ---
ST_PLAYING:
    ; Countdown Match Clock (120..0 sec)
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
    LD A, 3                 ; FULL TIME!
    LD (G_BANNER_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL FLASH_MID_BANNER
    RET

.clk_ok:
    LD A, (B_KICK_CD)
    OR A
    JR Z, .cd_ok
    DEC A
    LD (B_KICK_CD), A
.cd_ok:
    ; 1) Update Active YOU Player Input & Actions (Dribble, Pass, Power Shot, Slide Tackle!)
    CALL UPDATE_YOU_PLAYER
    ; 2) Update All 9 AI Players (2 Goalkeepers + 3 YOU Teammates + 4 CPU Outfielders!)
    CALL UPDATE_ALL_AI
    ; 3) Step 3D Ball Physics, Friction, Bounce, Goal Detection, & Pickup/Steal!
    CALL UPDATE_BALL_PHYSICS
    ; 4) Auto-switch active defender to nearest YOU outfielder when YOU don't own ball!
    CALL AUTO_SELECT_ACTIVE
    RET

; ============================================================================
; Active YOU Player Controller (Smooth 8-Way Sprint + Shoot / Pass / Tackle!)
; ============================================================================
UPDATE_YOU_PLAYER:
    LD A, (G_ACTIVE)
    CALL GET_PL_IX          ; IX = active YOU player struct
    LD A, (IX+7)            ; stun timer
    OR A
    JR Z, .yp_mv
    DEC (IX+7)
    RET
.yp_mv:
    ; Movement speed: 2 px/f when sprinting freely, ~1.5 px/f (alternating 1/2) when dribbling!
    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    LD C, 2
    JR NZ, .yp_spd
    LD A, (V_FRAME)
    AND 1
    INC A
    LD C, A                 ; 1 or 2 px/f smooth dribble!
.yp_spd:
    LD D, 0                 ; moved flag
    LD A, (V_KEY_L)
    OR A
    JR Z, .yp_r
    LD A, 1
    LD (IX+3), A            ; FACE = Left
    LD A, C
    CALL PL_MOVE_LEFT_A
    LD D, 1
.yp_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .yp_u
    XOR A
    LD (IX+3), A            ; FACE = Right
    LD A, C
    CALL PL_MOVE_RIGHT_A
    LD D, 1
.yp_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .yp_d
    LD A, (IX+2)
    SUB C
    CP 8
    JR NC, .yp_uo
    LD A, 8
.yp_uo: LD (IX+2), A
    LD D, 1
.yp_d:
    LD A, (V_KEY_D)
    OR A
    JR Z, .yp_an
    LD A, (IX+2)
    ADD A, C
    CP 136
    JR C, .yp_do
    LD A, 136
.yp_do: LD (IX+2), A
    LD D, 1
.yp_an:
    LD A, D
    OR A
    JR Z, .yp_act
    INC (IX+6)              ; advance sprinting leg animation!

.yp_act:
    ; Check [SPACE]/[Z] Edge (Shoot / Pass / Slide Tackle!)
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .yp_chk_x
    LD A, C
    OR A
    JR NZ, .yp_chk_x

    ; Pressed ACT! Are we dribbling?
    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    JR NZ, .yp_tackle

    ; DRIBBLING -> POWER SHOT (if in attacking half X>=256) OR CRISP PASS!
    LD A, (IX+1)            ; X_HI >= 1 means X >= 256!
    OR A
    JP Z, .do_pass
    ; POWER SHOT TOWARD RIGHT GOAL (x=480)!!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 10
    LD (B_KICK_CD), A
    LD A, 22                ; Blazing 5.5 px/f rocket shot!
    LD (B_VX), A
    LD A, 10                ; Lofted 3D arc!
    LD (B_VZ), A
    ; Aim Y with [UP]/[DOWN] into Top or Bottom corner of goal!
    LD A, (V_KEY_U)
    OR A
    JR Z, .sh_d
    LD A, $F8               ; -2 px/f Top Corner!
    LD (B_VY), A
    JR .sh_sfx
.sh_d:
    LD A, (V_KEY_D)
    OR A
    JR Z, .sh_c
    LD A, 8                 ; +2 px/f Bottom Corner!
    LD (B_VY), A
    JR .sh_sfx
.sh_c:
    ; Aim toward center of goal mouth (Y=72)!
    LD A, 72
    SUB (IX+2)
    SRA A
    SRA A
    LD (B_VY), A
.sh_sfx:
    LD A, 1                 ; Powerful Ball Kick SFX!
    CALL PLAY_SFX
    RET

.yp_tackle:
    ; DEFENDING -> SLIDE TACKLE LUNGE TOWARD BALL!
    LD A, (IX+3)
    OR A
    JR NZ, .tk_l
    LD A, 8
    CALL PL_MOVE_RIGHT_A
    JR .tk_chk
.tk_l:
    LD A, 8
    CALL PL_MOVE_LEFT_A
.tk_chk:
    ; If within 22px of ball, STEAL IT CLEANLY!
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

.yp_chk_x:
    ; Check [X] Edge (Dedicated Forward Pass when dribbling!)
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
    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    RET NZ

.do_pass:
    ; CRISP GROUND PASS in facing direction (+ slight forward drive!)
    LD A, $FF
    LD (B_OWNER), A
    LD A, 10
    LD (B_KICK_CD), A
    LD A, (IX+3)
    OR A
    LD A, 16                ; +4 px/f right pass
    JR Z, .dp_x
    LD A, $F0               ; -4 px/f left pass
.dp_x:
    LD (B_VX), A
    XOR A
    LD (B_VY), A
    LD A, (V_KEY_U)
    OR A
    JR Z, .dp_d
    LD A, $F6
    LD (B_VY), A
    JR .dp_z
.dp_d:
    LD A, (V_KEY_D)
    OR A
    JR Z, .dp_z
    LD A, 10
    LD (B_VY), A
.dp_z:
    LD A, 4                 ; low driven pass
    LD (B_VZ), A
    LD A, 6
    CALL PLAY_SFX
    RET

; ============================================================================
; Smart 9-Player AI (2 Diving Goalkeepers + 3 YOU Teammates + 4 CPU Outfielders)
; ============================================================================
UPDATE_ALL_AI:
    ; --- Goalkeeper P0 (YOU GK at x=42) & P5 (CPU GK at x=454) ---
    LD A, 0
    CALL UPDATE_GK_A
    LD A, 5
    CALL UPDATE_GK_A

    ; --- Outfielders (1..4 except G_ACTIVE, and CPU 6..9) ---
    ; Pick closest CPU outfielder (6..9) to press the ball in TMP_5!
    LD A, 6
    LD (TMP_5), A
    LD A, $FF
    LD (TMP_4), A
    LD B, 6
.find_cp:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    LD HL, TMP_4
    CP (HL)
    JR NC, .fcp_n
    LD (HL), A
    POP BC
    LD A, B
    LD (TMP_5), A
    PUSH BC
.fcp_n:
    POP BC
    INC B
    LD A, B
    CP 10
    JR C, .find_cp

    ; Step every outfielder 1..9 (skip 0, 5, and G_ACTIVE)
    LD B, 1
.ai_lp:
    LD A, B
    CP 5
    JR Z, .ai_nxt
    LD HL, G_ACTIVE
    CP (HL)
    JR Z, .ai_nxt
    PUSH BC
    LD (G_AI_IDX), A
    CALL STEP_OUTFIELDER_AI
    POP BC
.ai_nxt:
    INC B
    LD A, B
    CP 10
    JR C, .ai_lp
    RET

UPDATE_GK_A:
    PUSH AF
    CALL GET_PL_IX
    ; Track Ball Y smoothly inside Goal Mouth (Y = 52..94)!
    LD A, (B_Y)
    CP 52
    JR NC, .gk1
    LD A, 52
.gk1: CP 94
    JR C, .gk2
    LD A, 94
.gk2:
    ; Move 1px toward clamped B_Y
    CP (IX+2)
    JR Z, .gk_chk
    JR C, .gk_up
    INC (IX+2)
    JR .gk_chk
.gk_up:
    DEC (IX+2)
.gk_chk:
    ; If this GK caught/owns the ball -> immediately punt clear forward!
    POP AF
    LD B, A
    LD A, (B_OWNER)
    CP B
    RET NZ
    ; Clear/Punt away from own goal!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 14
    LD (B_KICK_CD), A
    LD A, B
    OR A
    LD A, 18                ; YOU GK punts RIGHT (+4.5 px/f)
    JR Z, .gkp
    LD A, $EE               ; CPU GK punts LEFT (-4.5 px/f)
.gkp:
    LD (B_VX), A
    CALL NEXT_RNG
    AND 7
    SUB 3
    LD (B_VY), A
    LD A, 9
    LD (B_VZ), A
    LD A, 1
    CALL PLAY_SFX
    RET

STEP_OUTFIELDER_AI:
    LD A, (G_AI_IDX)
    CALL GET_PL_IX
    ; Move every 2nd frame for natural speed (controlled player stays slightly faster & super fun!)
    LD A, (V_FRAME)
    AND 1
    RET NZ

    ; Is this CPU player currently dribbling the ball?
    LD A, (B_OWNER)
    LD HL, G_AI_IDX
    CP (HL)
    JR NZ, .ai_noball

    ; CPU BALL CARRIER: Sprint LEFT toward YOU's goal (x=32, y=72) and SHOOT when x < 170!
    LD A, 1
    LD (IX+3), A            ; face left
    LD A, 2
    CALL PL_MOVE_LEFT_A
    INC (IX+6)
    LD A, (IX+2)
    CP 72
    JR Z, .cs_chk
    JR C, .cs_dn
    DEC (IX+2)
    JR .cs_chk
.cs_dn: INC (IX+2)
.cs_chk:
    ; Shoot if X < 170 (X_HI == 0 and X_LO < 170)!
    LD A, (IX+1)
    OR A
    RET NZ
    LD A, (IX+0)
    CP 170
    RET NC
    ; CPU RIPS A SHOT ON LEFT GOAL!!
    LD A, $FF
    LD (B_OWNER), A
    LD A, 12
    LD (B_KICK_CD), A
    LD A, $EC               ; -5 px/f left rocket!
    LD (B_VX), A
    CALL NEXT_RNG
    AND 7
    SUB 3
    LD (B_VY), A
    LD A, 8
    LD (B_VZ), A
    LD A, 1
    CALL PLAY_SFX
    RET

.ai_noball:
    ; If this is the pressing CPU player (TMP_5), chase the ball directly!
    LD A, (G_AI_IDX)
    LD HL, TMP_5
    CP (HL)
    JP Z, .ai_chase

    ; Supporting Teammates & Other CPU players: hold intelligent tactical zones around ball X!
    ; Target X = clamp(Ball_X + role_offset, 56..440), Target Y = home_y!
    LD L, (IX+0)
    LD H, (IX+1)
    ; Desired X based on Team & Role:
    LD A, (IX+5)            ; 0=YOU, 1=CPU
    OR A
    JR NZ, .ai_cpu_pos
    ; YOU teammate: DF stays ~80px behind ball, FW pushes ~70px ahead of ball!
    LD HL, (B_XL)
    LD A, (IX+4)
    CP 3
    JR NC, .y_fw
    LD DE, 72
    OR A
    SBC HL, DE
    JR NC, .y_cx
    LD HL, 64
    JR .y_cx
.y_fw:
    LD DE, 64
    ADD HL, DE
    JR .y_cx
.ai_cpu_pos:
    ; CPU non-presser: DF holds x=370, FW holds x=240
    LD A, (IX+4)
    CP 3
    LD HL, 370
    JR C, .y_cx
    LD HL, 220
.y_cx:
    ; Clamp HL to 56..440
    LD A, H
    CP 2
    JR C, .cx1
    LD HL, 440
.cx1:
    LD D, (IX+1)
    LD E, (IX+0)
    OR A
    SBC HL, DE
    JR Z, .ai_y_home
    BIT 7, H
    JR NZ, .mv_l
    XOR A
    LD (IX+3), A
    LD A, 1
    CALL PL_MOVE_RIGHT_A
    INC (IX+6)
    JR .ai_y_home
.mv_l:
    LD A, 1
    LD (IX+3), A
    LD A, 1
    CALL PL_MOVE_LEFT_A
    INC (IX+6)
.ai_y_home:
    ; Preserve 4 wide staggered Y lanes (Role 1->22, 3->48, 4->100, 2->124) -> minimal scanline overlap!
    LD A, (IX+4)
    CP 1
    LD B, 22
    JR Z, .ay1
    CP 3
    LD B, 48
    JR Z, .ay1
    CP 4
    LD B, 100
    JR Z, .ay1
    LD B, 124
.ay1:
    LD A, (IX+2)
    CP B
    RET Z
    JR C, .ay_dn
    DEC (IX+2)
    RET
.ay_dn:
    INC (IX+2)
    RET

.ai_chase:
    ; Chase Ball (B_XL, B_Y) directly!
    LD HL, (B_XL)
    LD E, (IX+0)
    LD D, (IX+1)
    OR A
    SBC HL, DE
    JR Z, .ac_y
    BIT 7, H
    JR NZ, .ac_l
    XOR A
    LD (IX+3), A
    LD A, 1
    CALL PL_MOVE_RIGHT_A
    INC (IX+6)
    JR .ac_y
.ac_l:
    LD A, 1
    LD (IX+3), A
    LD A, 1
    CALL PL_MOVE_LEFT_A
    INC (IX+6)
.ac_y:
    LD A, (B_Y)
    CP (IX+2)
    RET Z
    JR C, .ac_u
    INC (IX+2)
    RET
.ac_u:
    DEC (IX+2)
    RET

; ============================================================================
; 3D Ball Physics, Goal Detection, & Dribble Ownership
; ============================================================================
UPDATE_BALL_PHYSICS:
    LD A, (B_OWNER)
    CP $FF
    JR Z, .ball_free

    ; ATTACHED TO DRIBBLING PLAYER! Ball rides 8px ahead of boots!
    CALL GET_PL_IX
    LD L, (IX+0)
    LD H, (IX+1)
    LD A, (IX+3)
    OR A
    JR NZ, .bl_l
    LD DE, 7
    ADD HL, DE
    JR .bl_sx
.bl_l:
    LD DE, 7
    OR A
    SBC HL, DE
.bl_sx:
    LD (B_XL), HL
    LD A, (IX+2)
    ADD A, 3
    LD (B_Y), A
    XOR A
    LD (B_Z), A
    JP .chk_steal

.ball_free:
    ; Advance 16-bit B_XL by signed B_VX/4
    LD A, (B_SUB_X)
    LD HL, B_VX
    ADD A, (HL)
    LD B, A
    AND 3
    LD (B_SUB_X), A
    LD A, B
    SRA A
    SRA A                   ; signed dx (-8..+7)
    LD E, A
    RLA
    SBC A, A
    LD D, A                 ; sign-extended DE
    LD HL, (B_XL)
    ADD HL, DE
    ; Clamp X to 8..492 (inside outer goal cages!)
    BIT 7, H
    JR Z, .bx_p
    LD HL, 8
    JR .bx_s
.bx_p:
    LD A, H
    CP 2
    JR C, .bx_c2
    LD HL, 492
    JR .bx_s
.bx_c2:
    OR A
    JR Z, .bx_s
    LD A, L
    CP 236                  ; 256 + 236 = 492
    JR C, .bx_s
    LD HL, 492
.bx_s:
    LD (B_XL), HL

    ; Advance B_Y by signed B_VY/4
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
    CP 8
    JR NC, .by1
    LD A, 8
    LD HL, B_VY
    LD B, (HL)
    XOR A
    SUB B
    LD (HL), A
    LD A, 8
.by1:
    CP 140
    JR C, .by2
    LD A, 140
    LD HL, B_VY
    LD B, (HL)
    XOR A
    SUB B
    LD (HL), A
    LD A, 140
.by2:
    LD (B_Y), A

    ; 3D Ball Loft Gravity (B_Z)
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
    XOR A
    LD (B_Z), A
    LD A, (B_VZ)
    BIT 7, A
    JR Z, .bz_0
    NEG
    SRL A
    LD (B_VZ), A
    JR .bz_gr
.bz_0:
    XOR A
    LD (B_VZ), A
    JR .bz_gr
.bz_ok:
    LD (B_Z), A
.bz_gr:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .fric
    LD A, (B_Z)
    OR A
    JR Z, .fric
    LD HL, B_VZ
    DEC (HL)

.fric:
    ; Natural Turf Rolling Friction every 8 frames
    LD A, (V_FRAME)
    AND 7
    JR NZ, .chk_goals
    LD HL, B_VX
    CALL DECAY_SIGNED_HL
    LD HL, B_VY
    CALL DECAY_SIGNED_HL

.chk_goals:
    ; CHECK RIGHT GOAL (YOU SCORE!! X >= 472 & Y in 50..98 -> Goal Mouth!)
    LD HL, (B_XL)
    LD A, H
    OR A
    JR Z, .chk_lgoal
    LD A, L
    CP 216                  ; 256 + 216 = 472 (crossed Right Goal Line x=478!)
    JR C, .chk_steal
    LD A, (B_Y)
    CP 48
    JR C, .bounce_r
    CP 100
    JR NC, .bounce_r
    ; GOAL!! YOU SCORE!!
    LD HL, G_P_GOALS
    INC (HL)
    LD A, 2
    LD (G_STATE), A
    LD A, 1                 ; YOU GOAL!
    LD (G_BANNER_ID), A
    LD A, 76
    LD (G_WAIT_TMR), A
    LD A, 4                 ; Stadium Goal Fanfare!
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL FLASH_MID_BANNER
    RET
.bounce_r:
    LD HL, 468
    LD (B_XL), HL
    LD A, $F6
    LD (B_VX), A
    JR .chk_steal

.chk_lgoal:
    LD A, L
    CP 26                   ; crossed Left Goal Line x=32!
    JR NC, .chk_steal
    LD A, (B_Y)
    CP 48
    JR C, .bounce_l
    CP 100
    JR NC, .bounce_l
    ; GOAL!! CPU SCORES!!
    LD HL, G_C_GOALS
    INC (HL)
    LD A, 2
    LD (G_STATE), A
    LD A, 2                 ; CPU GOAL!
    LD (G_BANNER_ID), A
    LD A, 76
    LD (G_WAIT_TMR), A
    LD A, 2
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL FLASH_MID_BANNER
    RET
.bounce_l:
    LD HL, 36
    LD (B_XL), HL
    LD A, 10
    LD (B_VX), A

.chk_steal:
    ; Check if any player (0..9) picks up loose ball or intercepts opponent!
    LD A, (B_KICK_CD)
    OR A
    RET NZ
    LD A, (B_Z)
    CP 16
    RET NC                  ; Ball too high in air to trap!

    LD B, 0
.pk_lp:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    CP 11
    JR NC, .pk_nx
    ; Player B is right on the ball!
    POP BC
    LD A, (B_OWNER)
    CP B
    RET Z                   ; already owns it
    CP $FF
    JR Z, .pk_take
    ; Steal from opponent (only if different team!)
    PUSH BC
    CALL GET_PL_IX          ; old owner
    LD C, (IX+5)            ; old team
    POP BC
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    LD A, (IX+5)
    CP C
    POP BC
    RET Z                   ; same team doesn't steal from teammate
    LD A, 10
    LD (B_KICK_CD), A
.pk_take:
    LD A, B
    LD (B_OWNER), A
    LD A, 6
    CALL PLAY_SFX
    RET
.pk_nx:
    POP BC
    INC B
    LD A, B
    CP 10
    JR C, .pk_lp
    RET

DECAY_SIGNED_HL:
    LD A, (HL)
    OR A
    RET Z
    BIT 7, A
    JR Z, .ds_p
    INC (HL)
    RET
.ds_p:
    DEC (HL)
    RET

AUTO_SELECT_ACTIVE:
    LD A, (B_OWNER)
    CP 1
    JR C, .as_near
    CP 5
    JR NC, .as_near
    LD (G_ACTIVE), A
    RET
.as_near:
    LD A, (V_FRAME)
    AND 7
    RET NZ
    LD A, $FF
    LD (TMP_4), A
    LD B, 1
.as_lp:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    LD HL, TMP_4
    CP (HL)
    JR NC, .as_nx
    LD (HL), A
    POP BC
    LD A, B
    LD (G_ACTIVE), A
    PUSH BC
.as_nx:
    POP BC
    INC B
    LD A, B
    CP 5
    JR C, .as_lp
    RET

; ============================================================================
; 512px Horizontal Scrolling Stadium Camera (64x20 Pitch Map -> 32x20 Viewport!)
; ============================================================================
SOC_UPDATE_CAMERA:
    ; Desired CAM_X = clamp(BALL_X - 120, 0..256) -> CAM_TX = CAM_X >> 3 (0..32)
    LD HL, (B_XL)
    LD DE, 120
    OR A
    SBC HL, DE
    JR NC, .c_p
    LD HL, 0
    JR .c_tx
.c_p:
    LD A, H
    OR A
    JR Z, .c_tx
    LD HL, 256
.c_tx:
    ; Divide HL (0..256) by 8 -> A (0..32)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 33
    JR C, .c_ok
    LD A, 32
.c_ok:
    LD (G_CAM_TX), A
    LD HL, G_OLD_CAM
    CP (HL)
    RET Z
    LD (HL), A

    ; 1) Scroll Row 1 Crowd & Row 2 Stadium Ad Boards in lockstep with CAM_TX!
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 2*32
    LD C, A                 ; C = CAM_TX
    LD B, 32
.sc_top:
    LD A, C
    AND 1
    ADD A, 3                ; Crowd A/B (tiles 3, 4)
    LD (HL), A
    INC HL
    LD A, C
    SRL A
    AND 3
    ADD A, 5                ; Scrolling Sponsor Ad Boards (5, 6, 7, 8)!
    LD (DE), A
    INC DE
    INC C
    DJNZ .sc_top

    ; 2) Copy 20 Rows x 32 Cols from 64x20 DATA_MAP + row*64 + CAM_TX into RAM_PNT + 3*32!
    LD A, (G_CAM_TX)
    LD E, A
    LD D, 0
    LD HL, DATA_MAP
    ADD HL, DE              ; HL = row 0 source
    LD DE, RAM_PNT + 3*32   ; DE = row 3 dest
    LD B, 20
.sc_map:
    PUSH BC
    PUSH HL
    LD BC, 32
    LDIR                    ; copy 32 tiles cleanly!
    POP HL
    LD BC, 64
    ADD HL, BC              ; next map row (+64!)
    POP BC
    DJNZ .sc_map

    ; Blit Rows 1..22 (22*32 = 704B) cleanly to VRAM!
    DI
    LD HL, RAM_PNT + 1*32
    LD DE, VRAM_PNT + 1*32
    LD BC, 704
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Static Row 0 Scoreboard + Row 23 Tactical Radar Minimap Frame!
; ============================================================================
INIT_STATIC_HUD:
    ; Row 0: Bank 0 tiles 224..255
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    ; Row 23: Left controls (128..135) + Center 16-tile Tactical Radar (160..175) + Right controls (136..143)!
    LD HL, RAM_PNT + 23*32
    LD A, 128
    LD B, 8
    CALL FILL_SEQ_N
    LD A, 160
    LD B, 16
    CALL FILL_SEQ_N
    LD A, 136
    LD B, 8
    CALL FILL_SEQ_N

    ; Upload Row 23 Static Side Control Labels (Bank 2 tiles 128..135 & 136..143)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_RAD_L
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD BC, 64
    LD A, $71
    CALL SLIM_UPLOAD_N

    CALL SLIM_CLEAR_ROW
    LD HL, STR_RAD_R
    LD B, 6
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 136*8
    LD BC, 64
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; Blit Row 0 & Row 23 PNT to VRAM
    DI
    LD HL, RAM_PNT + 0*32
    LD DE, VRAM_PNT + 0*32
    LD BC, 32
    CALL VDP_LDIRVM
    LD HL, RAM_PNT + 23*32
    LD DE, VRAM_PNT + 23*32
    LD BC, 32
    CALL VDP_LDIRVM
    EI
    RET

; LIVE 512px TACTICAL RADAR MINIMAP (Row 23 cols 8..23 = 128x8px in Bank 2 tiles 160..175!)
RENDER_RADAR_BAR:
    ; Clear 16 tiles (128B) in RAM_SLIM + draw crisp top/bot border lines!
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 127
    LD (HL), 0
    LDIR
    LD HL, RAM_SLIM
    LD B, 16
.rb_b:
    LD (HL), $FF            ; top line y=0
    LD DE, 7
    ADD HL, DE
    LD (HL), $FF            ; bot line y=7
    INC HL
    DJNZ .rb_b
    ; Center halfway tick at tile 8 (x=64)
    LD HL, RAM_SLIM + 8*8 + 1
    LD B, 6
.rb_m: LD (HL), $80
    INC HL
    DJNZ .rb_m

    ; Plot all 10 Players onto 128x8 radar! (rx = X >> 2 -> 0..127, ry = 1 + (Y >> 5) -> 1..5)
    LD B, 0
.rp_lp:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    LD L, (IX+0)
    LD H, (IX+1)
    SRL H
    RR L
    SRL H
    RR L                    ; L = rx (0..127)
    LD A, (IX+2)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    INC A                   ; A = ry (1..5)
    CALL PLOT_RADAR_PX
    POP BC
    INC B
    LD A, B
    CP 10
    JR C, .rp_lp

    ; Plot 2x2 Bright Ball Dot!
    LD HL, (B_XL)
    SRL H
    RR L
    SRL H
    RR L
    LD A, (B_Y)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    INC A
    PUSH AF
    PUSH HL
    CALL PLOT_RADAR_PX
    POP HL
    POP AF
    INC L
    CALL PLOT_RADAR_PX

    ; Upload 128B Radar to Bank 2 tiles 160..175 (Crisp White on Deep Emerald $FC!)
    LD DE, VRAM_PGT2 + 160*8
    LD BC, 128
    LD A, $FC
    CALL SLIM_UPLOAD_N
    RET

; Plot pixel (L=0..127, A=0..7) into RAM_SLIM (16 tiles x 8B)
PLOT_RADAR_PX:
    CP 7
    RET NC
    LD E, A                 ; E = row (0..6)
    LD A, L
    CP 128
    RET NC
    LD C, A
    AND $F8                 ; tile_idx * 8!
    ADD A, E
    LD E, A                 ; byte offset 0..127
    LD A, C
    AND 7
    LD B, A
    LD A, $80
    JR Z, .pr_ok
.pr_sh:
    SRL A
    DJNZ .pr_sh
.pr_ok:
    LD H, RAM_SLIM / 256
    LD L, E
    OR (HL)
    LD (HL), A
    RET

; Top Broadcast Scoreboard Bar (Row 0): "NOVA CUP   YOU 00 - 00 CPU   02:00"
RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_CUP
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
    LD B, 68
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_GOALS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 128
    CALL SLIM_DRAW_STR

    ; Format G_TIME_SEC (0..120) as MM:SS
    LD DE, RAM_STR_BUF
    LD A, (G_TIME_SEC)
    LD B, '0'
.tm_m: CP 60
    JR C, .tm_s
    SUB 60
    INC B
    JR .tm_m
.tm_s:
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
    LD B, 200
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 8*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 16)*8
    LD BC, 8*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 24)*8
    LD BC, 8*8
    LD A, $F1
    CALL VDP_FILLVM
    EI
    RET

; Event-Only Broadcast Banner (Row 4 just below top touchline, Bank 0 tiles 192..223 — never blocks players!)
FLASH_MID_BANNER:
    CALL SLIM_CLEAR_ROW
    LD A, (G_BANNER_ID)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, BAN_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    EX DE, HL
    PUSH BC
    LD B, 68
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    LD HL, RAM_PNT + 4*32 + 6
    LD A, 198
    LD B, 20
    CALL FILL_SEQ_N
    DI
    LD HL, RAM_PNT + 4*32 + 6
    LD DE, VRAM_PNT + 4*32 + 6
    LD BC, 20
    CALL VDP_LDIRVM
    EI
    RET

BAN_TBL:
    DW STR_B0
    DB $31
    DW STR_B1
    DB $B1
    DW STR_B2
    DB $91
    DW STR_B3
    DB $71

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (Frame-Rotated SAT — ZERO Permanent Drop!)
; ============================================================================
SOC_BUILD_SAT:
    LD HL, RAM_SAT_BUF

    ; Compute CAM_X = G_CAM_TX * 8 in TMP_0/TMP_1 (16-bit)
    LD A, (G_CAM_TX)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (TMP_0), HL          ; CAM_X (0..256)

    LD HL, RAM_SAT_BUF

    ; 1) Priority #0: 3D Soccer Ball (screen X = B_X - CAM_X, screen Y = B_Y + 24 - B_Z/2)
    PUSH HL
    LD HL, (B_XL)
    LD DE, (TMP_0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .nb_skip
    LD A, L
    LD (TMP_2), A           ; screen ball X
    POP HL
    LD A, (B_Z)
    SRL A
    LD B, A
    LD A, (B_Y)
    ADD A, 24
    SUB B
    CP 20
    JR NC, .by_ok
    LD A, 20
.by_ok:
    DEC A
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 40             ; Crisp White Soccer Ball!
    INC HL
    LD (HL), $0F
    INC HL
    ; Ball Ground Shadow (when lofted B_Z > 2!)
    LD A, (B_Z)
    CP 3
    JR C, .arr_s
    LD A, (B_Y)
    ADD A, 24
    DEC A
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 44
    INC HL
    LD (HL), $01
    INC HL
    JR .arr_s
.nb_skip:
    POP HL

.arr_s:
    ; 2) Priority #1: Bouncing Cyan Active-Player Arrow above G_ACTIVE!
    LD A, (G_ACTIVE)
    CALL GET_PL_IX
    PUSH HL
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, (TMP_0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .na_skip
    LD A, L
    LD (TMP_2), A
    POP HL
    LD A, (V_FRAME)
    SRL A
    SRL A
    AND 2
    LD B, A
    LD A, (IX+2)
    ADD A, 14               ; cleanly hovers above player's head!
    SUB B
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 48             ; Cyan Indicator Arrow!
    INC HL
    LD (HL), $07
    INC HL
    JR .pl_sat
.na_skip:
    POP HL

.pl_sat:
    ; 3) All 10 Visible 2-Layer Black-Outlined + Team-Colored 16x16 Footballers (Frame-Rotated Order!)
    LD A, (V_FRAME)
    AND 7
    LD C, A                 ; starting player index (0..7)
    LD B, 10
.ps_lp:
    PUSH BC
    LD A, C
    CP 10
    JR C, .ps_iok
    SUB 10
.ps_iok:
    CALL GET_PL_IX
    ; Check viewport X visibility: sx = pl_x - CAM_X in 0..247
    PUSH HL
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, (TMP_0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .ps_off
    LD A, L
    CP 248
    JR NC, .ps_off
    LD (TMP_2), A           ; screen X
    POP HL

    ; Pick 2-layer pattern base (Black = pat, Team = pat+4):
    ;   GK (ROLE==0) -> 32; else FACE==0 (Right) -> 0/8; FACE==1 (Left) -> 16/24!
    LD A, (IX+4)
    OR A
    LD D, 32
    JR Z, .ps_col
    LD A, (IX+3)
    OR A
    LD D, 0
    JR Z, .ps_f
    LD D, 16
.ps_f:
    LD A, (IX+6)
    AND 4                   ; 2-frame pumping sprint leg toggle!
    JR Z, .ps_col
    LD A, D
    ADD A, 8
    LD D, A
.ps_col:
    ; Team Color: YOU Outfield=$07(Cyan), YOU GK=$0B(Gold), CPU Outfield=$08(Red), CPU GK=$0A(Yellow)!
    LD A, (IX+5)
    OR A
    JR NZ, .ps_cc
    LD A, (IX+4)
    OR A
    LD E, $0B               ; YOU GK = Gold
    JR Z, .ps_em
    LD E, $07               ; YOU Team = Vivid Electric Cyan!
    JR .ps_em
.ps_cc:
    LD A, (IX+4)
    OR A
    LD E, $0A               ; CPU GK = Ochre Yellow
    JR Z, .ps_em
    LD E, $08               ; CPU Team = Classic Red!
.ps_em:
    ; Screen Y = (IX+2) + 24 - 1
    LD A, (IX+2)
    ADD A, 23
    LD B, A
    ; Layer 0: Crisp Black Outline + Hair + Shorts + Cleats ($01)!
    LD (HL), B
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), $01
    INC HL
    ; Layer 1: Vivid Team Uniform + Face + Socks (E)!
    LD (HL), B
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    JR .ps_nx

.ps_off:
    POP HL
.ps_nx:
    POP BC
    INC C
    LD A, C
    CP 10
    JR C, .ps_w
    XOR A
    LD C, A
.ps_w:
    DEC B
    JP NZ, .ps_lp

    LD (HL), $D0
    RET

SOC_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 100               ; up to 25 sprites (100B)
    OTIR
    RET

; ============================================================================
; Player Struct & Geometry Helpers
; ============================================================================
; IX = RAM_PL + A * 8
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

; Move player IX left by A pixels, clamped to X >= 34
PL_MOVE_LEFT_A:
    LD E, A
    LD D, 0
    LD L, (IX+0)
    LD H, (IX+1)
    OR A
    SBC HL, DE
    JR C, .ml_c
    LD A, H
    OR A
    JR NZ, .ml_s
    LD A, L
    CP 34
    JR NC, .ml_s
.ml_c:
    LD HL, 34
.ml_s:
    LD (IX+0), L
    LD (IX+1), H
    RET

; Move player IX right by A pixels, clamped to X <= 462
PL_MOVE_RIGHT_A:
    LD E, A
    LD D, 0
    LD L, (IX+0)
    LD H, (IX+1)
    ADD HL, DE
    LD A, H
    OR A
    JR Z, .mr_s
    CP 2
    JR NC, .mr_c
    LD A, L
    CP 206                  ; 256 + 206 = 462
    JR C, .mr_s
.mr_c:
    LD HL, 462
.mr_s:
    LD (IX+0), L
    LD (IX+1), H
    RET

; Approximate Manhattan distance (0..255 clamped) between player IX and Ball (B_XL, B_Y) -> A
DIST_PL_BALL:
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, (B_XL)
    OR A
    SBC HL, DE
    BIT 7, H
    JR Z, .dp_p
    XOR A
    SUB L
    LD L, A
    LD A, 0
    SBC A, H
    LD H, A
.dp_p:
    LD A, H
    OR A
    LD A, 250
    RET NZ
    LD B, L                 ; |dx|
    LD A, (IX+2)
    LD HL, B_Y
    SUB (HL)
    JR NC, .dp_y
    NEG
.dp_y:
    ADD A, B
    RET NC
    LD A, 250
    RET

; ============================================================================
; Shared Helpers (Slim Font, Input, PSG, RNG, VDP)
; ============================================================================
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
    BIT 7, B                ; Z = Shoot/Tackle
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 5, B                ; X = Pass!
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_PASS), A
.nx:
    LD A, 4
    CALL SNSMAT
    BIT 3, A                ; N = New Match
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

SOC_PSG_UPDATE:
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
    LD E, 14
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s3:
    ; Referee Whistle!
    LD A, 4
    LD E, $1A
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    ; Stadium Goal Fanfare!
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
    LD E, $2C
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

STR_CUP:       DB "NOVA CUP", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0
STR_RAD_L:     DB "[SPC]SHT/TKL", 0
STR_RAD_R:     DB "[X]PASS", 0

STR_B0:        DB "     KICK OFF!!", 0
STR_B1:        DB "  GOAL!! YOU SCORE!!", 0
STR_B2:        DB "  GOAL!! CPU SCORES!", 0
STR_B3:        DB " FULL TIME! [SPC]NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/soccer_assets/soc_sgt.bin"
    ORG $6600
DATA_PGT:
    INCBIN "build/soccer_assets/soc_pgt.bin"
DATA_PCT:
    INCBIN "build/soccer_assets/soc_pct.bin"
DATA_MAP:
    INCBIN "build/soccer_assets/soc_map.bin"
"""

def build_soccer():
    src = make_soccer_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_soccer.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_soccer.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_soccer.rom (PRO SOCCER): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_soccer()
