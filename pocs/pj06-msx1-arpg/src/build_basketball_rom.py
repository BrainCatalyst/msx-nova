#!/usr/bin/env python3
"""
PJ06 #10-6 PRO BASKETBALL (MSX1 384px Full-Court Hardwood Arena Showcase, 32KB Flat ROM)
Pure MSX1 TMS9918A SCREEN 2 (256x192, VDP Reg 1 = $E2 16x16 Layered Hardware Sprites, 60fps, Zero Color Clash):
  - 384x160 (48x20) Horizontal Scrolling Pro NBA Hardwood Arena:
      * Warm Golden Hardwood Planks, Royal-Blue & Crimson-Red Painted Keys, Smooth 3-Point Arcs, Center Medallion
      * Elevated 3D Glass Backboards, Red/Orange Rims & Hanging White String Nets at Both Ends!
      * Live 24-Second Shot Clock + 02:00 Game Clock + Scrolling Courtside Crowd & LED Press Boards
  - 8 Players (4v4 Full-Court: PG/SG/SF/C per side) rendered as 2-Layer Black-Outlined + Royal Blue / Crimson Red
    16x16 Athletic Basketballers with Visible Dribble Bounce, Jump-Shot Elevation, Automatic Slam Dunks,
    2PT/3PT Arc Detection, Shot-Blocking, Rim-Clang Rebounding, & Crisp Chest Passing!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_basketball_z80():
    return """; PJ06 #10-6 PRO BASKETBALL (384px Hardwood Arena + Jump Shots & Dunks, 32KB Flat ROM)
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
V_KEY_ACT   EQU $D007   ; [SPACE]/[Z]: Jump Shot / Slam Dunk / Block-Steal
V_KEY_PASS  EQU $D008   ; [X]: Chest Pass / Switch
V_KEY_NEW   EQU $D009   ; [N]: New Game
V_OLD_ACT   EQU $D00A
V_OLD_PASS  EQU $D00B
V_OLD_NEW   EQU $D00C

; State: 0=TIPOFF_HOLD, 1=PLAYING, 2=SHOT_FLIGHT, 3=SCORE_HOLD, 4=GAME_OVER
G_STATE     EQU $D010
G_P_PTS     EQU $D011
G_C_PTS     EQU $D012
G_TIME_SEC  EQU $D013   ; 120..0 game clock
G_TIME_F    EQU $D014
G_SHOT_CLK  EQU $D015   ; 24..0 shot clock!
G_WAIT_TMR  EQU $D016
G_ACTIVE    EQU $D017   ; Controlled YOU player (0..3)
G_CAM_TX    EQU $D018   ; 0..16 (384px court -> CAM_X = CAM_TX * 8 = 0..128)
G_OLD_CAM   EQU $D019
G_MSG_ID    EQU $D01A   ; 0=CTRL, 1=TIPOFF, 2=2PT, 3=3PT, 4=DUNK, 5=CPU_SCR, 6=BLOCK, 7=CLANG, 8=SHOTCLK, 9=OVER
G_AI_IDX    EQU $D01B
G_SHOT_TEAM EQU $D01C   ; 0=YOU shooting right, 1=CPU shooting left
G_SHOT_VAL  EQU $D01D   ; 2 or 3 points!
G_SHOT_MAKE EQU $D01E   ; 1=Swish Make, 0=Rim Clang Miss!
G_SHOT_DUNK EQU $D01F   ; 1=Slam Dunk!
G_SWISH_TMR EQU $D020
G_SWISH_X   EQU $D021
G_SWISH_Y   EQU $D022

; 3D Basketball State (World X = 16-bit 0..383, Court Y = 0..159 -> Screen Y = Y + 24!)
B_XL        EQU $D024
B_XH        EQU $D025
B_Y         EQU $D026
B_Z         EQU $D027   ; 0..48 loft height!
B_VX        EQU $D028   ; signed 1/4 px/f
B_VY        EQU $D029
B_VZ        EQU $D02A
B_SUB_X     EQU $D02B
B_SUB_Y     EQU $D02C
B_SUB_Z     EQU $D02D
B_OWNER     EQU $D02E   ; $FF = loose/in-air, 0..7 = dribbling player
B_KICK_CD   EQU $D02F
B_FLT_TMR   EQU $D030
B_FLT_TOT   EQU $D031   ; total frames to reach rim!
B_START_XL  EQU $D032
B_START_XH  EQU $D033
B_START_Y   EQU $D034
B_TGT_XL    EQU $D035
B_TGT_XH    EQU $D036
B_TGT_Y     EQU $D037

; 8 Players x 8 bytes = 64B ($D040..$D07F):
;   +0 X_LO, +1 X_HI, +2 Y, +3 FACE(0=R,1=L), +4 ROLE(0=PG,1=SG,2=SF,3=C), +5 TEAM(0=YOU,1=CPU), +6 ANIM, +7 JUMP_TMR
RAM_PL      EQU $D040

TMP_0       EQU $D090
TMP_1       EQU $D091
TMP_2       EQU $D092
TMP_3       EQU $D093
TMP_4       EQU $D094
TMP_5       EQU $D095
SFX_TMR     EQU $D09E
SFX_TYPE    EQU $D09F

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

    ; Upload 176-Tile Pro NBA Hardwood Arena (1408B) identically to Banks 0, 1, 2 + SGT!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 1408
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 1024
    CALL VDP_LDIRVM
    CALL PSG_INIT
    EI

    LD A, $5A
    LD (V_RNG), A
    LD A, $B1
    LD (V_RNG2), A

    CALL BBK_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BBK_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BBK_CHECK_NEW
    CALL BBK_TICK
    CALL BBK_UPDATE_CAMERA
    CALL BBK_BUILD_SAT
    CALL BBK_PSG_UPDATE
    JP MAIN_LOOP

; Staggered 4v4 NBA Tip-Off Formation (Cleanly separated Y lanes -> ZERO Tip-Off slicing!)
TIPOFF_PL:
    ; YOU (Team 0 — Attacks RIGHT toward x=346 Red-Key Hoop; Royal Blue Jerseys!)
    DW 172
    DB 62, 0, 0, 0, 0, 0    ; P0: YOU PG (staggered y=62 -> ZERO tip-off overlap!)
    DW 142
    DB 24, 0, 1, 0, 0, 0    ; P1: YOU SG (Top 3PT Wing)
    DW 142
    DB 124,0, 2, 0, 0, 0    ; P2: YOU SF (Bottom 3PT Wing)
    DW 104
    DB 98, 0, 3, 0, 0, 0    ; P3: YOU C  (Paint Anchor)
    ; CPU (Team 1 — Attacks LEFT toward x=30 Blue-Key Hoop; Crimson Red Jerseys!)
    DW 200
    DB 80, 1, 0, 1, 0, 0    ; P4: CPU PG (staggered y=80 -> ZERO tip-off overlap!)
    DW 232
    DB 24, 1, 1, 1, 0, 0    ; P5: CPU SG (Top Wing)
    DW 232
    DB 124,1, 2, 1, 0, 0    ; P6: CPU SF (Bottom Wing)
    DW 268
    DB 44, 1, 3, 1, 0, 0    ; P7: CPU C  (Paint Anchor)

; ============================================================================
; Game Setup, Tip-Off & Possession Inbound
; ============================================================================
BBK_NEW_GAME:
    XOR A
    LD (G_P_PTS), A
    LD (G_C_PTS), A
    LD (G_TIME_F), A
    LD (G_SWISH_TMR), A
    LD A, 120               ; 02:00 Arena Clock!
    LD (G_TIME_SEC), A
    LD A, 24                ; 24-Second Shot Clock!
    LD (G_SHOT_CLK), A
    CALL INIT_STATIC_HUD
    CALL BBK_SETUP_TIPOFF
    RET

BBK_SETUP_TIPOFF:
    LD HL, TIPOFF_PL
    LD DE, RAM_PL
    LD BC, 64
    LDIR
    LD HL, 184              ; Center-court medallion (184 + 8 = 192!)
    LD (B_XL), HL
    LD A, 72
    LD (B_Y), A
    LD A, 34                ; High Tip-Off Ball floating cleanly above both PGs!
    LD (B_Z), A
    XOR A
    LD (B_VX), A
    LD (B_VY), A
    LD (B_VZ), A
    LD (B_SUB_X), A
    LD (B_SUB_Y), A
    LD (B_SUB_Z), A
    LD (B_KICK_CD), A
    LD (G_ACTIVE), A        ; Control YOU PG (P0)
    LD A, $FF
    LD (B_OWNER), A
    LD A, 24
    LD (G_SHOT_CLK), A
    LD A, 8                 ; Center camera on halfway line (8*8 = 64 -> shows x=64..319!)
    LD (G_CAM_TX), A
    LD A, $FF
    LD (G_OLD_CAM), A
    XOR A
    LD (G_STATE), A         ; TIPOFF_HOLD
    LD A, 1
    LD (G_MSG_ID), A
    LD A, 24
    LD (G_WAIT_TMR), A
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    CALL BBK_UPDATE_CAMERA
    RET

; Inbound after Made Basket: Team A (0=YOU, 1=CPU) gets possession in backcourt!
BBK_INBOUND_TEAM_A:
    PUSH AF
    LD HL, TIPOFF_PL
    LD DE, RAM_PL
    LD BC, 64
    LDIR
    POP AF
    OR A
    JR NZ, .ib_cpu
    ; YOU Inbound at x=76, y=72 -> P0 carries!
    LD HL, 76
    LD (RAM_PL + 0), HL
    LD A, 72
    LD (RAM_PL + 2), A
    XOR A
    LD (B_OWNER), A
    LD (G_ACTIVE), A
    JR .ib_go
.ib_cpu:
    ; CPU Inbound at x=300, y=72 -> P4 carries!
    LD HL, 300
    LD (RAM_PL + 4*8 + 0), HL
    LD A, 72
    LD (RAM_PL + 4*8 + 2), A
    LD A, 4
    LD (B_OWNER), A
    XOR A
    LD (G_ACTIVE), A
.ib_go:
    LD A, 24
    LD (G_SHOT_CLK), A
    LD A, 1
    LD (G_STATE), A
    XOR A
    LD (G_MSG_ID), A
    LD (B_Z), A
    LD (B_KICK_CD), A
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET

BBK_CHECK_NEW:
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
    CALL BBK_NEW_GAME
    RET

; ============================================================================
; 60fps State Machine
; ============================================================================
BBK_TICK:
    LD A, (G_SWISH_TMR)
    OR A
    JR Z, .t0
    DEC A
    LD (G_SWISH_TMR), A
.t0:
    ; Tick down all 8 players' JUMP_TMR smoothly!
    LD B, 8
    LD IX, RAM_PL
.jt_l:
    LD A, (IX+7)
    OR A
    JR Z, .jt_n
    DEC (IX+7)
.jt_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .jt_l

    LD A, (G_STATE)
    OR A
    JR Z, ST_TIPOFF
    CP 1
    JP Z, ST_PLAYING
    CP 2
    JP Z, ST_SHOT_FLIGHT
    CP 3
    JR Z, ST_SCORE_HOLD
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
    CALL BBK_NEW_GAME
    RET

ST_TIPOFF:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    ; Drop tip-off ball cleanly into YOU PG's hands!
    LD A, 1
    LD (G_STATE), A
    XOR A
    LD (B_OWNER), A
    LD (B_Z), A
    LD (G_MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    CALL RENDER_BOTTOM_BAR
    RET

ST_SCORE_HOLD:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_WAIT_TMR
    DEC (HL)
    RET NZ
    ; Give ball to opposing team after made basket!
    LD A, (G_SHOT_TEAM)
    XOR 1
    CALL BBK_INBOUND_TEAM_A
    RET

; --- State 1: LIVE 60FPS FULL-COURT BASKETBALL ---
ST_PLAYING:
    ; Game Clock & 24-Second Shot Clock!
    LD HL, G_TIME_F
    INC (HL)
    LD A, (HL)
    CP 60
    JR C, .clk_ok
    XOR A
    LD (HL), A
    ; Game clock
    LD HL, G_TIME_SEC
    LD A, (HL)
    OR A
    JR Z, .gm_over
    DEC (HL)
    ; 24-sec Shot Clock
    LD HL, G_SHOT_CLK
    LD A, (HL)
    OR A
    JR Z, .sc_vio
    DEC (HL)
    CALL RENDER_TOP_BAR
    LD A, (G_TIME_SEC)
    OR A
    JR NZ, .clk_ok
.gm_over:
    LD A, 4
    LD (G_STATE), A
    LD A, 9                 ; FINAL BUZZER!
    LD (G_MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL RENDER_BOTTOM_BAR
    RET
.sc_vio:
    ; 24-Second Shot Clock Violation -> Turnover!
    LD A, 8
    LD (G_MSG_ID), A
    LD A, 2
    CALL PLAY_SFX
    LD A, (B_OWNER)
    CP 4
    LD A, 1
    JR C, .sc_t
    XOR A
.sc_t:
    CALL BBK_INBOUND_TEAM_A
    RET

.clk_ok:
    LD A, (B_KICK_CD)
    OR A
    JR Z, .cd_ok
    DEC A
    LD (B_KICK_CD), A
.cd_ok:
    CALL UPDATE_YOU_PLAYER
    CALL UPDATE_ALL_AI
    CALL UPDATE_LOOSE_OR_DRIBBLE_BALL
    CALL AUTO_SELECT_ACTIVE
    RET

; ============================================================================
; Controlled YOU Basketball Player (Dribble, Jump Shot, Slam Dunk, Block/Steal, Chest Pass!)
; ============================================================================
UPDATE_YOU_PLAYER:
    LD A, (G_ACTIVE)
    CALL GET_PL_IX
    ; Crisp Basketball Sprint Speed (2 px/f!)
    LD D, 0
    LD A, (V_KEY_L)
    OR A
    JR Z, .yr
    LD A, 1
    LD (IX+3), A
    LD A, 2
    CALL PL_LEFT_A
    LD D, 1
.yr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .yu
    XOR A
    LD (IX+3), A
    LD A, 2
    CALL PL_RIGHT_A
    LD D, 1
.yu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .yd
    LD A, (IX+2)
    SUB 2
    CP 8
    JR NC, .yu_o
    LD A, 8
.yu_o: LD (IX+2), A
    LD D, 1
.yd:
    LD A, (V_KEY_D)
    OR A
    JR Z, .yan
    LD A, (IX+2)
    ADD A, 2
    CP 136
    JR C, .yd_o
    LD A, 136
.yd_o: LD (IX+2), A
    LD D, 1
.yan:
    LD A, D
    OR A
    JR Z, .yact
    INC (IX+6)

.yact:
    ; [SPACE]/[Z] Edge: JUMP SHOT / SLAM DUNK (on offense) OR JUMP BLOCK / STEAL (on defense)!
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
    JR NZ, .y_defend

    ; --- YOU SHOOT!! Launch Jump Shot OR Automatic SLAM DUNK if inside the Red Painted Key!! ---
    LD A, 0                 ; YOU shooting RIGHT toward Red-Key Hoop (346, 62)!
    CALL LAUNCH_SHOT_TEAM_A
    RET

.y_defend:
    ; ON DEFENSE -> JUMP BLOCK / STEAL!!
    LD A, 16
    LD (IX+7), A            ; Leap into Jump-Block Pose!
    LD A, 6
    CALL PLAY_SFX
    CALL DIST_PL_BALL
    CP 22
    RET NC
    ; Steal clean from CPU carrier!
    LD A, (G_ACTIVE)
    LD (B_OWNER), A
    LD A, 10
    LD (B_KICK_CD), A
    LD A, 24
    LD (G_SHOT_CLK), A
    LD A, 3
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    RET

.ychk_x:
    ; [X] Edge: CRISP CHEST PASS to next YOU teammate (0->1->2->3->0)!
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

    LD A, (G_ACTIVE)
    INC A
    AND 3
    LD (TMP_0), A           ; next YOU teammate index (0..3)

    LD A, (B_OWNER)
    LD B, A
    LD A, (G_ACTIVE)
    CP B
    JR Z, .chest_pass
    ; On defense -> instant manual player switch!
    LD A, (TMP_0)
    LD (G_ACTIVE), A
    LD A, 6
    CALL PLAY_SFX
    RET

.chest_pass:
    ; Instant crisp chest pass right to teammate TMP_0!
    LD A, (TMP_0)
    LD (B_OWNER), A
    LD (G_ACTIVE), A
    LD A, 6
    CALL PLAY_SFX
    RET

; ============================================================================
; LAUNCH 3D PARABOLIC JUMP SHOT OR SLAM DUNK! (A = 0 YOU -> Right Hoop, A = 1 CPU -> Left Hoop)
; ============================================================================
LAUNCH_SHOT_TEAM_A:
    LD (G_SHOT_TEAM), A
    LD A, 18
    LD (IX+7), A            ; Leap into Elevated Jump-Shot / Slam-Dunk Pose!
    XOR A
    LD (IX+3), A            ; YOU faces right
    LD A, (G_SHOT_TEAM)
    OR A
    JR Z, .ls_y
    LD A, 1
    LD (IX+3), A            ; CPU faces left
.ls_y:
    ; Save shot start position
    LD L, (IX+0)
    LD H, (IX+1)
    LD (B_START_XL), HL
    LD (B_XL), HL
    LD A, (IX+2)
    LD (B_START_Y), A
    LD (B_Y), A

    ; Target Hoop Rim coordinates: Right=(346, 56), Left=(26, 56)!
    LD A, (G_SHOT_TEAM)
    OR A
    JR NZ, .ls_lh
    LD HL, 346
    LD (B_TGT_XL), HL
    ; Check SLAM DUNK (inside Red Painted Key: X >= 292 and Y in 44..102!)
    LD A, (IX+1)
    OR A
    JR Z, .ls_3chk_y        ; X < 256 -> definitely 3-Pointer!
    LD A, (IX+0)
    CP 36                   ; 256 + 36 = 292!
    JR C, .ls_2or3_y
    LD A, (IX+2)
    CP 44
    JR C, .ls_2pt
    CP 102
    JR NC, .ls_2pt
    ; AUTOMATIC SLAM DUNK!!
    LD A, 1
    LD (G_SHOT_DUNK), A
    LD (G_SHOT_MAKE), A     ; Dunks ALWAYS slam home!
    LD A, 2
    LD (G_SHOT_VAL), A
    LD A, 14                ; Fast explosive 14-frame rim slam!
    LD (B_FLT_TOT), A
    JP .ls_go

.ls_2or3_y:
    ; Outside 3PT arc if X < 276 (X_LO < 20) OR corner wing (Y < 26 or Y > 122)!
    CP 20                   ; 256 + 20 = 276
    JR C, .ls_3chk_y
    LD A, (IX+2)
    CP 26
    JR C, .ls_3chk_y
    CP 122
    JR NC, .ls_3chk_y
    JR .ls_2pt

.ls_lh:
    LD HL, 26
    LD (B_TGT_XL), HL
    LD A, (IX+1)
    OR A
    JR NZ, .ls_3chk_y       ; X >= 256 -> deep 3PT
    LD A, (IX+0)
    CP 92
    JR NC, .ls_3chk_y       ; outside Left 3PT arc!
    CP 72
    JR NC, .ls_2pt
    LD A, (IX+2)
    CP 44
    JR C, .ls_2pt
    CP 102
    JR NC, .ls_2pt
    ; CPU Slam Dunk!
    LD A, 1
    LD (G_SHOT_DUNK), A
    LD (G_SHOT_MAKE), A
    LD A, 2
    LD (G_SHOT_VAL), A
    LD A, 14
    LD (B_FLT_TOT), A
    JR .ls_go

.ls_3chk_y:
    ; 3-POINTER ATTEMPT!! (~65% make rate -> super exciting arcade NBA feel!)
    XOR A
    LD (G_SHOT_DUNK), A
    LD A, 3
    LD (G_SHOT_VAL), A
    LD A, 32                ; High dramatic 32-frame rainbow 3-point arc!
    LD (B_FLT_TOT), A
    CALL NEXT_RNG
    AND 15
    CP 11                   ; 11/16 (~69%) clean swish!
    JR C, .ls_mk
    XOR A
    LD (G_SHOT_MAKE), A
    JR .ls_go

.ls_2pt:
    ; MID-RANGE JUMPER!! (~80% make rate!)
    XOR A
    LD (G_SHOT_DUNK), A
    LD A, 2
    LD (G_SHOT_VAL), A
    LD A, 24                ; Crisp 24-frame jump shot arc!
    LD (B_FLT_TOT), A
    CALL NEXT_RNG
    AND 15
    CP 13                   ; 13/16 (~81%) swish!
    JR C, .ls_mk
    XOR A
    LD (G_SHOT_MAKE), A
    JR .ls_go

.ls_mk:
    LD A, 1
    LD (G_SHOT_MAKE), A

.ls_go:
    LD A, 56                ; Rim target Y (elevated above court!)
    LD (B_TGT_Y), A
    XOR A
    LD (B_FLT_TMR), A
    LD A, $FF
    LD (B_OWNER), A
    LD A, 2                 ; State 2 = SHOT_FLIGHT!
    LD (G_STATE), A
    LD A, 6
    CALL PLAY_SFX
    RET

; --- State 2: TRUE 3D PARABOLIC SHOT ARC TO THE RIM!! ---
ST_SHOT_FLIGHT:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, B_FLT_TMR
    INC (HL)
    LD A, (HL)
    LD B, A                 ; B = t (1..TOT)
    LD A, (B_FLT_TOT)
    LD C, A                 ; C = TOT (14, 24, or 32)

    ; Interpolate X = START_X + ((TGT_X - START_X) * t) / TOT
    ; Simplify cleanly with fixed 1/32 step scaling: pct = (t * 32) / TOT (0..32)!
    PUSH BC
    LD A, B
    CALL COMPUTE_PCT32      ; returns A = 0..32!
    LD (TMP_0), A
    POP BC

    ; Ball X = START_X + ((TGT_X - START_X) * pct32) >> 5
    LD HL, (B_TGT_XL)
    LD DE, (B_START_XL)
    OR A
    SBC HL, DE              ; signed dx (-350..+350)
    LD A, (TMP_0)
    CALL SCALE_HL_BY_PCT32
    LD DE, (B_START_XL)
    ADD HL, DE
    LD (B_XL), HL

    ; Ball Y = START_Y + ((TGT_Y - START_Y) * pct32) >> 5
    LD A, (B_TGT_Y)
    LD HL, B_START_Y
    SUB (HL)                ; signed dy
    LD L, A
    RLA
    SBC A, A
    LD H, A
    LD A, (TMP_0)
    CALL SCALE_HL_BY_PCT32
    LD A, (B_START_Y)
    ADD A, L
    LD (B_Y), A

    ; True Parabolic Loft Height B_Z = 14 + (pct * (32 - pct)) >> 3 (peaks +46px high mid-arc!!)
    LD A, (TMP_0)
    LD B, A
    LD A, 32
    SUB B
    ; multiply A * B (max 16*16 = 256 -> clean 16-bit shift!)
    LD HL, 0
    LD E, A
    LD D, 0
    LD A, B
    OR A
    JR Z, .bz_0
.bzm: ADD HL, DE
    DJNZ .bzm
.bz_0:
    ; >> 3
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    ADD A, 12
    LD (B_Z), A

    ; If Slam Dunk, glide the dunker straight toward the rim too!!
    LD A, (G_SHOT_DUNK)
    OR A
    JR Z, .chk_arr
    LD A, (G_SHOT_TEAM)
    OR A
    JR NZ, .dk_c
    LD A, (G_ACTIVE)
    JR .dk_m
.dk_c:
    LD A, 4
.dk_m:
    CALL GET_PL_IX
    LD HL, (B_XL)
    LD (IX+0), L
    LD (IX+1), H
    LD A, (B_Y)
    ADD A, 12
    LD (IX+2), A
    LD A, 12
    LD (IX+7), A

.chk_arr:
    LD A, (B_FLT_TMR)
    LD HL, B_FLT_TOT
    CP (HL)
    RET C

    ; BALL REACHED THE ORANGE RIM!! SWISH OR RIM-CLANG REBOUND?!
    LD A, (G_SHOT_MAKE)
    OR A
    JR Z, .rim_clang

    ; SWISH!! SCORE POINTS!!
    LD A, (G_SHOT_TEAM)
    OR A
    JR NZ, .cpu_sc
    LD A, (G_SHOT_VAL)
    LD HL, G_P_PTS
    ADD A, (HL)
    LD (HL), A
    ; Pick celebratory message (Dunk / 3PT / 2PT)
    LD A, (G_SHOT_DUNK)
    OR A
    JR NZ, .m_dk
    LD A, (G_SHOT_VAL)
    CP 3
    LD A, 2                 ; 2PT SWISH
    JR C, .m_set
    LD A, 3                 ; 3-POINTER!!
    JR .m_set
.m_dk:
    LD A, 4                 ; SLAM DUNK!!
    JR .m_set
.cpu_sc:
    LD A, (G_SHOT_VAL)
    LD HL, G_C_PTS
    ADD A, (HL)
    LD (HL), A
    LD A, 5                 ; CPU SCORES!
.m_set:
    LD (G_MSG_ID), A
    ; Trigger Swish Spark at Rim!
    LD HL, (B_TGT_XL)
    LD A, L
    LD (G_SWISH_X), A
    LD A, 60
    LD (G_SWISH_Y), A
    LD A, 14
    LD (G_SWISH_TMR), A
    LD A, 3                 ; SCORE_HOLD
    LD (G_STATE), A
    LD A, 56
    LD (G_WAIT_TMR), A
    LD A, 4                 ; Swish / Dunk Crowd Cheer!
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET

.rim_clang:
    ; RIM CLANG!! Pop ball back into paint for a LIVE REBOUND BATTLE!!
    LD A, 24
    LD (G_SHOT_CLK), A
    LD A, 1
    LD (G_STATE), A
    LD A, 7                 ; "RIM CLANG! REBOUND!"
    LD (G_MSG_ID), A
    LD A, (G_SHOT_TEAM)
    OR A
    LD A, $F4               ; bounce left off right rim
    JR Z, .rc_x
    LD A, 12                ; bounce right off left rim
.rc_x:
    LD (B_VX), A
    CALL NEXT_RNG
    AND 7
    SUB 3
    LD (B_VY), A
    LD A, 8
    LD (B_VZ), A
    LD A, 12
    LD (B_KICK_CD), A
    LD A, 2                 ; Metallic Rim Clang SFX!
    CALL PLAY_SFX
    CALL RENDER_TOP_BAR
    CALL RENDER_BOTTOM_BAR
    RET

; Compute (A * 32) / C -> A (0..32)
COMPUTE_PCT32:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = A * 32
    LD E, C
    LD D, 0
    LD B, 0
.div:
    OR A
    SBC HL, DE
    JR C, .dv_d
    INC B
    JR .div
.dv_d:
    LD A, B
    CP 33
    RET C
    LD A, 32
    RET

; Signed HL * A (0..32) >> 5 -> signed HL
SCALE_HL_BY_PCT32:
    OR A
    JR NZ, .snz
    LD HL, 0
    RET
.snz:
    LD C, 0
    BIT 7, H
    JR Z, .sp
    ; Negate HL
    LD C, 1
    LD B, A
    XOR A
    SUB L
    LD L, A
    LD A, 0
    SBC A, H
    LD H, A
    LD A, B
.sp:
    PUSH BC                 ; save sign C
    EX DE, HL               ; DE = |HL|
    LD HL, 0
    LD B, A
.sm: ADD HL, DE
    DJNZ .sm
    ; >> 5
    LD B, 5
.sr: SRL H
    RR L
    DJNZ .sr
    POP BC
    BIT 0, C
    RET Z
    XOR A
    SUB L
    LD L, A
    LD A, 0
    SBC A, H
    LD H, A
    RET

; ============================================================================
; Smart 7-Player NBA AI (3 YOU Teammates + 4 CPU Players)
; ============================================================================
UPDATE_ALL_AI:
    ; Pick closest CPU player (4..7) to guard ball in TMP_5
    LD A, 4
    LD (TMP_5), A
    LD A, $FF
    LD (TMP_4), A
    LD B, 4
.fc:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    LD HL, TMP_4
    CP (HL)
    JR NC, .fcn
    LD (HL), A
    POP BC
    LD A, B
    LD (TMP_5), A
    PUSH BC
.fcn: POP BC
    INC B
    LD A, B
    CP 8
    JR C, .fc

    LD B, 0
.al:
    LD A, B
    LD HL, G_ACTIVE
    CP (HL)
    JR Z, .an
    PUSH BC
    LD (G_AI_IDX), A
    CALL STEP_BBK_AI
    POP BC
.an:
    INC B
    LD A, B
    CP 8
    JR C, .al
    RET

STEP_BBK_AI:
    LD A, (G_AI_IDX)
    CALL GET_PL_IX
    LD A, (V_FRAME)
    AND 1
    RET NZ

    ; Is this CPU player carrying the basketball?
    LD A, (B_OWNER)
    LD HL, G_AI_IDX
    CP (HL)
    JR NZ, .no_b

    ; CPU CARRIER: Drive LEFT toward Blue-Key Hoop (x=26) & Shoot Jumper/Dunk when X < 116!
    LD A, 1
    LD (IX+3), A
    LD A, 2
    CALL PL_LEFT_A
    INC (IX+6)
    LD A, (IX+2)
    CP 72
    JR Z, .cs
    JR C, .cd
    DEC (IX+2)
    JR .cs
.cd: INC (IX+2)
.cs:
    LD A, (IX+1)
    OR A
    RET NZ
    LD A, (IX+0)
    CP 116
    RET NC
    ; CPU SHOOTS JUMP SHOT / DUNK!!
    LD A, 1
    CALL LAUNCH_SHOT_TEAM_A
    RET

.no_b:
    ; Pressing CPU defender chases ball!
    LD A, (G_AI_IDX)
    LD HL, TMP_5
    CP (HL)
    JR Z, .chase

    ; Spacing Lanes: Role 1->y=24 (Top 3PT), Role 2->y=124 (Bot 3PT), Role 3->y=96 (Paint), Role 0->y=72
    LD A, (IX+5)            ; 0=YOU teammate, 1=CPU
    OR A
    JR NZ, .cpu_sp
    ; YOU teammates space out into attacking half!
    LD HL, (B_XL)
    LD DE, 48
    ADD HL, DE
    JR .sp_go
.cpu_sp:
    LD HL, (B_XL)
    LD DE, 48
    OR A
    SBC HL, DE
    JR NC, .sp_go
    LD HL, 60
.sp_go:
    ; Clamp X to 40..336
    LD A, H
    CP 2
    JR C, .sp_c2
    LD HL, 336
.sp_c2:
    LD E, (IX+0)
    LD D, (IX+1)
    OR A
    SBC HL, DE
    JR Z, .sp_y
    BIT 7, H
    JR NZ, .sp_l
    XOR A
    LD (IX+3), A
    LD A, 1
    CALL PL_RIGHT_A
    INC (IX+6)
    JR .sp_y
.sp_l:
    LD A, 1
    LD (IX+3), A
    LD A, 1
    CALL PL_LEFT_A
    INC (IX+6)
.sp_y:
    LD A, (IX+4)
    CP 1
    LD B, 24
    JR Z, .sy
    CP 2
    LD B, 124
    JR Z, .sy
    CP 3
    LD B, 96
    JR Z, .sy
    LD B, 72
.sy:
    LD A, (IX+2)
    CP B
    RET Z
    JR C, .syd
    DEC (IX+2)
    RET
.syd: INC (IX+2)
    RET

.chase:
    LD HL, (B_XL)
    LD E, (IX+0)
    LD D, (IX+1)
    OR A
    SBC HL, DE
    JR Z, .cy
    BIT 7, H
    JR NZ, .cl
    XOR A
    LD (IX+3), A
    LD A, 1
    CALL PL_RIGHT_A
    INC (IX+6)
    JR .cy
.cl:
    LD A, 1
    LD (IX+3), A
    LD A, 1
    CALL PL_LEFT_A
    INC (IX+6)
.cy:
    LD A, (B_Y)
    CP (IX+2)
    RET Z
    JR C, .cu
    INC (IX+2)
    RET
.cu: DEC (IX+2)
    RET

; ============================================================================
; Dribbling Bounce & Loose Rebound Ball Physics!
; ============================================================================
UPDATE_LOOSE_OR_DRIBBLE_BALL:
    LD A, (B_OWNER)
    CP $FF
    JR Z, .b_loose

    ; DRIBBLING: Ball bounces rhythmically (0..6px) next to carrier's hand!!
    CALL GET_PL_IX
    LD L, (IX+0)
    LD H, (IX+1)
    LD A, (IX+3)
    OR A
    JR NZ, .dl
    LD DE, 8
    ADD HL, DE
    JR .dsx
.dl:
    LD DE, 8
    OR A
    SBC HL, DE
.dsx:
    LD (B_XL), HL
    LD A, (IX+2)
    ADD A, 3
    LD (B_Y), A
    ; Triangle-wave dribble bounce height (0..6px!)
    LD A, (V_FRAME)
    AND 15
    CP 8
    JR C, .db_o
    LD B, A
    LD A, 15
    SUB B
.db_o:
    LD (B_Z), A
    JP .chk_grab

.b_loose:
    ; Rebound ball flies/bounces with gravity!
    LD A, (B_SUB_X)
    LD HL, B_VX
    ADD A, (HL)
    LD B, A
    AND 3
    LD (B_SUB_X), A
    LD A, B
    SRA A
    SRA A
    LD E, A
    RLA
    SBC A, A
    LD D, A
    LD HL, (B_XL)
    ADD HL, DE
    BIT 7, H
    JR Z, .bx1
    LD HL, 30
.bx1:
    LD A, H
    OR A
    JR Z, .bxs
    LD A, L
    CP 96                   ; 256 + 96 = 352
    JR C, .bxs
    LD HL, 352
.bxs:
    LD (B_XL), HL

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
    CP 10
    JR NC, .by1
    LD A, 10
.by1: CP 138
    JR C, .by2
    LD A, 138
.by2: LD (B_Y), A

    ; Gravity on B_Z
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
    JR Z, .bzo
    XOR A
    LD (B_Z), A
    LD A, (B_VZ)
    BIT 7, A
    JR Z, .bz0
    NEG
    SRL A
    LD (B_VZ), A
    JR .bzg
.bz0: XOR A
    LD (B_VZ), A
    JR .bzg
.bzo: LD (B_Z), A
.bzg:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .chk_grab
    LD A, (B_Z)
    OR A
    JR Z, .chk_grab
    LD HL, B_VZ
    DEC (HL)

.chk_grab:
    LD A, (B_KICK_CD)
    OR A
    RET NZ
    LD A, (B_Z)
    CP 16
    RET NC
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
    JR Z, .gt
    ; Steal only from opposite team
    PUSH BC
    CALL GET_PL_IX
    LD C, (IX+5)
    POP BC
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    LD A, (IX+5)
    CP C
    POP BC
    RET Z
    LD A, 12
    LD (B_KICK_CD), A
    LD A, 24
    LD (G_SHOT_CLK), A
.gt:
    LD A, B
    LD (B_OWNER), A
    LD A, 6
    CALL PLAY_SFX
    RET
.gn:
    POP BC
    INC B
    LD A, B
    CP 8
    JR C, .gl
    RET

AUTO_SELECT_ACTIVE:
    LD A, (B_OWNER)
    CP 4
    JR NC, .an
    LD (G_ACTIVE), A
    RET
.an:
    LD A, (V_FRAME)
    AND 7
    RET NZ
    LD A, $FF
    LD (TMP_4), A
    LD B, 0
.al:
    PUSH BC
    LD A, B
    CALL GET_PL_IX
    CALL DIST_PL_BALL
    LD HL, TMP_4
    CP (HL)
    JR NC, .nx
    LD (HL), A
    POP BC
    LD A, B
    LD (G_ACTIVE), A
    PUSH BC
.nx: POP BC
    INC B
    LD A, B
    CP 4
    JR C, .al
    RET

; ============================================================================
; 384px Horizontal Scrolling Hardwood Camera (48x20 Map -> 32x20 Viewport!)
; ============================================================================
BBK_UPDATE_CAMERA:
    ; Desired CAM_X = clamp(BALL_X - 120, 0..128) -> CAM_TX = CAM_X >> 3 (0..16!)
    LD HL, (B_XL)
    LD DE, 120
    OR A
    SBC HL, DE
    JR NC, .cp
    LD HL, 0
    JR .ct
.cp:
    LD A, H
    OR A
    JR NZ, .cmax
    LD A, L
    CP 128
    JR C, .ct
.cmax:
    LD HL, 128
.ct:
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 17
    JR C, .co
    LD A, 16
.co:
    LD (G_CAM_TX), A
    LD HL, G_OLD_CAM
    CP (HL)
    RET Z
    LD (HL), A

    ; Scroll Row 1 Arena Crowd & Row 2 LED Press Boards!
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 2*32
    LD C, A
    LD B, 32
.st:
    LD A, C
    AND 1
    ADD A, 3
    LD (HL), A
    INC HL
    LD A, C
    SRL A
    AND 3
    ADD A, 5
    LD (DE), A
    INC DE
    INC C
    DJNZ .st

    ; Copy 20 Rows x 32 Cols from 48x20 DATA_MAP + row*48 + CAM_TX into RAM_PNT + 3*32!
    LD A, (G_CAM_TX)
    LD E, A
    LD D, 0
    LD HL, DATA_MAP
    ADD HL, DE
    LD DE, RAM_PNT + 3*32
    LD B, 20
.sm:
    PUSH BC
    PUSH HL
    LD BC, 32
    LDIR
    POP HL
    LD BC, 48
    ADD HL, BC
    POP BC
    DJNZ .sm

    DI
    LD HL, RAM_PNT + 1*32
    LD DE, VRAM_PNT + 1*32
    LD BC, 704
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Top Arena Scoreboard (w/ 24S Shot Clock!) & Row 23 Dynamic Action Ribbon
; ============================================================================
INIT_STATIC_HUD:
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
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

RENDER_TOP_BAR:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_NBA
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU
    CALL APP_STR_DE
    LD A, (G_P_PTS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 58
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU
    CALL APP_STR_DE
    LD A, (G_C_PTS)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 114
    CALL SLIM_DRAW_STR

    ; 24-Second Shot Clock ("24S")
    LD DE, RAM_STR_BUF
    LD A, (G_SHOT_CLK)
    CALL APP_DEC2_DE
    LD A, 'S'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 174
    CALL SLIM_DRAW_STR

    ; 02:00 Game Clock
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
    LD B, 212
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $B1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 7)*8
    LD BC, 7*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 14)*8
    LD BC, 7*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 21)*8
    LD BC, 5*8
    LD A, $B1               ; Gold 24S Shot Clock!
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 26)*8
    LD BC, 6*8
    LD A, $F1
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
    LD B, 8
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
    DB $31
    DW STR_M4
    DB $B1
    DW STR_M5
    DB $91
    DW STR_M6
    DB $71
    DW STR_M7
    DB $E1
    DW STR_M8
    DB $91
    DW STR_M9
    DB $F1

; ============================================================================
; 16x16 HARDWARE LAYERED SPRITES (Jump-Shot Elevation + Dribble Bounce + Swish Spark!)
; ============================================================================
BBK_BUILD_SAT:
    LD A, (G_CAM_TX)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (TMP_0), HL          ; CAM_X (0..128)

    LD HL, RAM_SAT_BUF

    ; 1) Priority #0: 3D Orange-Red Basketball ($06 Dark Red-Orange pops cleanly on golden hardwood!)
    PUSH HL
    LD HL, (B_XL)
    LD DE, (TMP_0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .nb_sk
    LD A, L
    LD (TMP_2), A
    POP HL
    LD A, (B_Z)
    SRL A
    LD B, A
    LD A, (B_Y)
    ADD A, 24
    SUB B
    CP 16
    JR NC, .by_o
    LD A, 16
.by_o:
    DEC A
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 48             ; Basketball sprite!
    INC HL
    LD (HL), $06            ; Rich Basketball Orange-Brown!
    INC HL
    ; Ground Shadow when lofted high (B_Z > 8)
    LD A, (B_Z)
    CP 9
    JR C, .sw_chk
    LD A, (B_Y)
    ADD A, 24
    DEC A
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 52
    INC HL
    LD (HL), $01
    INC HL
    JR .sw_chk
.nb_sk:
    POP HL

.sw_chk:
    ; 2) Swish / Rim-Rattle Spark!
    LD A, (G_SWISH_TMR)
    OR A
    JR Z, .arr_s
    PUSH HL
    LD L, 0
    LD A, (G_SHOT_TEAM)
    OR A
    JR NZ, .sw_l
    LD HL, 346
    JR .sw_x
.sw_l: LD HL, 26
.sw_x:
    LD DE, (TMP_0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .sw_sk
    LD A, L
    LD (TMP_2), A
    POP HL
    LD (HL), 78
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 60
    INC HL
    LD (HL), $0F
    INC HL
    JR .arr_s
.sw_sk:
    POP HL

.arr_s:
    ; 3) Active YOU Player Cyan Arrow!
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
    JR NZ, .na_sk
    LD A, L
    LD (TMP_2), A
    POP HL
    LD A, (IX+7)            ; elevate arrow if player is mid-jump!
    SRL A
    LD B, A
    LD A, (IX+2)
    ADD A, 13
    SUB B
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), 56
    INC HL
    LD (HL), $07
    INC HL
    JR .pl_sat
.na_sk:
    POP HL

.pl_sat:
    ; 4) All 8 Visible 2-Layer Black-Outlined + Royal Blue/Red Basketballers (Frame-Rotated!)
    LD A, (V_FRAME)
    AND 7
    LD C, A
    LD B, 8
.ps_l:
    PUSH BC
    LD A, C
    AND 7
    CALL GET_PL_IX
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
    LD (TMP_2), A
    POP HL

    ; Pick pose: Jump-Shot/Dunk (IX+7 > 0 -> pat 32/40), else Running 2-frame (0/8 Right, 16/24 Left)!
    LD A, (IX+7)
    OR A
    JR Z, .ps_run
    LD A, (IX+3)
    OR A
    LD D, 32                ; BB_JUMP_R
    JR Z, .ps_col
    LD D, 40                ; BB_JUMP_L
    JR .ps_col
.ps_run:
    LD A, (IX+3)
    OR A
    LD D, 0
    JR Z, .ps_f
    LD D, 16
.ps_f:
    LD A, (IX+6)
    AND 4
    JR Z, .ps_col
    LD A, D
    ADD A, 8
    LD D, A
.ps_col:
    ; YOU = Vivid Royal Blue ($04), CPU = Vivid Crimson Red ($08) — razor contrast on golden hardwood!
    LD A, (IX+5)
    OR A
    LD E, $04
    JR Z, .ps_em
    LD E, $08
.ps_em:
    ; Elevate player Y visually during Jump-Shot / Slam-Dunk / Block (`IX+7 >> 1` px up!)
    LD A, (IX+7)
    SRL A
    LD B, A
    LD A, (IX+2)
    ADD A, 23
    SUB B
    LD B, A
    ; Layer 0: Crisp Black Outline + Hair + High-Tops ($01)
    LD (HL), B
    INC HL
    LD A, (TMP_2)
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), $01
    INC HL
    ; Layer 1: Team Jersey & Shorts (E)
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
    DEC B
    JP NZ, .ps_l

    LD (HL), $D0
    RET

BBK_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 84
    OTIR
    RET

; ============================================================================
; Player & Geometry Helpers + Shared Slim Font / Input / PSG / RNG / VDP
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

PL_LEFT_A:
    LD E, A
    LD D, 0
    LD L, (IX+0)
    LD H, (IX+1)
    OR A
    SBC HL, DE
    JR C, .c
    LD A, H
    OR A
    JR NZ, .s
    LD A, L
    CP 28
    JR NC, .s
.c: LD HL, 28
.s: LD (IX+0), L
    LD (IX+1), H
    RET

PL_RIGHT_A:
    LD E, A
    LD D, 0
    LD L, (IX+0)
    LD H, (IX+1)
    ADD HL, DE
    LD A, H
    OR A
    JR Z, .s
    CP 2
    JR NC, .c
    LD A, L
    CP 88                   ; 256 + 88 = 344
    JR C, .s
.c: LD HL, 344
.s: LD (IX+0), L
    LD (IX+1), H
    RET

DIST_PL_BALL:
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, (B_XL)
    OR A
    SBC HL, DE
    BIT 7, H
    JR Z, .p
    XOR A
    SUB L
    LD L, A
    LD A, 0
    SBC A, H
    LD H, A
.p: LD A, H
    OR A
    LD A, 250
    RET NZ
    LD B, L
    LD A, (IX+2)
    LD HL, B_Y
    SUB (HL)
    JR NC, .y
    NEG
.y: ADD A, B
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

BBK_PSG_UPDATE:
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
    LD A, 6
    LD E, 16
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 10
    LD E, 12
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
    LD E, $28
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

STR_NBA:       DB "NOVA NBA", 0
STR_YOU:       DB "YOU:", 0
STR_CPU:       DB "CPU:", 0

STR_M0:        DB "ARROWS:RUN  [SPC]SHOT/DUNK/BLK  [X]PASS  [N]NEW", 0
STR_M1:        DB "             TIP OFF!! FAST BREAK TIME!!", 0
STR_M2:        DB "             CLEAN JUMPER!! SWISH!! +2 PTS!!", 0
STR_M3:        DB "             DOWNTOWN 3-POINTER!! SWISH!! +3!!", 0
STR_M4:        DB "             MONSTER SLAM DUNK!! +2 PTS!!", 0
STR_M5:        DB "             CPU SCORES!! PUSH THE PACE!!", 0
STR_M6:        DB "             REJECTED!! BLOCKED SHOT!!", 0
STR_M7:        DB "             RIM CLANG!! FIGHT FOR REBOUND!!", 0
STR_M8:        DB "             24-SEC SHOT CLOCK VIOLATION!!", 0
STR_M9:        DB "             FINAL BUZZER!! [SPACE] REMATCH!!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/basketball_assets/bbk_sgt.bin"
    ORG $6600
DATA_PGT:
    INCBIN "build/basketball_assets/bbk_pgt.bin"
DATA_PCT:
    INCBIN "build/basketball_assets/bbk_pct.bin"
DATA_MAP:
    INCBIN "build/basketball_assets/bbk_map.bin"
"""

def build_basketball():
    src = make_basketball_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_basketball.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_basketball.rom"), "wb") as f:
        f.write(rom)
    print(f"Built pj06_basketball.rom (PRO BASKETBALL): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_basketball()
