#!/usr/bin/env python3
"""
PJ06 PUYO PUYO 16x16 COMPLETE EDITION (build/pj06_puyo.rom)
MSX1 SCREEN 2 (256x192, Full-Height 24 Rows = Official 6x12 Board at 16x16px, 32KB Flat ROM)

Complete Arcade Feature Set:
  - 5 Classic Compile Colors (Red, Green, Blue, Yellow, Purple) + Ojama Nuisance Puyo
  - Style-A 14x14 Plump Bottom-Heavy Mochi + 4px Slender Pinched Jelly Necks (80 dynamic tiles)
  - Interactive Title / Mode Select Screen:
      * COLORS: 4 (STANDARD) / 5 (HARD) / 3 (CHAIN LAB)
      * SPEED:  LV 1 (EASY) / LV 3 (NORMAL) / LV 5 (FAST)
      * OJAMA:  OFF (ZEN ENDLESS) / ON (PERIODIC OJAMA RAIN & OFFSET)
  - Refined Compile Game Feel:
      * CW ([Z/SPACE/UP]) & CCW ([C/SHIFT]) Rotation + Wall-Kick + Floor-Kick + Quick-Turn
      * 12-Frame Lock Grace Delay + Chigiri Split-Drop Gravity + Hard Drop ([X])
      * Exact 4-Connected Orthogonal BFS Group Clear + Adjacent Ojama Popping
      * Authentic Chain Multiplier Table (1x..160x) + ALL CLEAR (+2100 PTS) Bonus
      * Pause ([P]), Title Return ([ESC]), BATANKYU! Game Over Summary & RAM Hi-Score
  - 2-Channel Cheerful Puyo PSG BGM (Melody Ch.A + Bass Ch.B) + Dedicated Ch.C SFX
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
from z80asm import Z80Assembler
from build_col_gun_roms import COMMON_HEADER, COMMON_SUBS

PUYO_VARS = """
; Puyo Complete Edition variables ($DD2A..$DD37 & $DD92..$DDF0)
P_ROT       EQU $DD2A       ; 0=SUB top, 1=SUB right, 2=SUB bot, 3=SUB left
N2_G0       EQU $DD2B       ; Next-2 Axis (N2_G1 uses P_G2)

; Mode & Config (persisted across games in $DD98..$DDBF)
G_MODE      EQU $DD98       ; 0=TITLE, 1=PLAY, 2=PAUSE, 3=OVER
CFG_COLORS  EQU $DD99       ; 3, 4, or 5 (default 4)
CFG_SPEED   EQU $DD9A       ; 0=LV1, 1=LV3, 2=LV5
CFG_OJAMA   EQU $DD9B       ; 0=OFF, 1=ON
MENU_CUR    EQU $DD9C       ; 0=COLORS, 1=SPEED, 2=OJAMA
G_LOCK_TMR  EQU $DD9D       ; 12-frame lock grace delay
G_OJ_CNT    EQU $DD9E       ; Drops since last chain (for OJAMA ON)
G_ALLCLR    EQU $DD9F       ; All-Clear count
HI_SCORE    EQU $DDA0       ; 2B persistent high score (10pt units)
HI_CHAIN    EQU $DDA2       ; 1B persistent best chain

; Extra Key States (CCW, Pause, ESC)
V_KEY_CCW   EQU $DDA4
V_KEY_CCW_O EQU $DDA5
V_KEY_P     EQU $DDA6
V_KEY_P_O   EQU $DDA7
V_KEY_ESC   EQU $DDA8
V_KEY_ESC_O EQU $DDA9
V_KEY_U_O   EQU $DDAA
V_KEY_D_O   EQU $DDAB
V_KEY_L_O   EQU $DDAC
V_KEY_R_O   EQU $DDAD
G_BGM_STEP  EQU $DDAE       ; 0..15 melody step
"""


def make_puyo_z80():
    return f"""; PJ06 PUYO PUYO 16x16 COMPLETE EDITION (5 Colors, Slender Necks, Title, CW/CCW, Lock Delay, All-Clear)
{COMMON_HEADER}
{PUYO_VARS}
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
    LD B, $E0               ; SCREEN 2, Display ON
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
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    ; Load Puyo Complete tiles 0..127 (1024B) into ALL 3 BANKS
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 1024
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Cold boot defaults (preserved across restarts!)
    XOR A
    LD (HI_SCORE), A
    LD (HI_SCORE + 1), A
    LD (HI_CHAIN), A
    LD (CFG_SPEED), A       ; LV 1
    LD (CFG_OJAMA), A       ; OJAMA OFF
    LD (MENU_CUR), A
    LD A, 4
    LD (CFG_COLORS), A      ; 4 COLORS (Standard)
    LD A, $4B
    LD (V_RNG), A

    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL PUYO_RENDER_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    LD A, (G_MODE)
    OR A
    JR Z, .hud_t
    CALL PUYO_DRAW_HUD_STATS
    JR .no_hud
.hud_t:
    CALL TITLE_DRAW_PANEL
.no_hud:

    CALL READ_INPUT
    CALL READ_EXTRA_KEYS

    LD A, (G_MODE)
    OR A
    JR Z, .m_title
    CP 1
    JR Z, .m_play
    CP 2
    JR Z, .m_pause
    CALL OVER_UPDATE
    JR .m_snd
.m_title:
    CALL TITLE_UPDATE
    JR .m_snd
.m_play:
    CALL PUYO_UPDATE
    JR .m_snd
.m_pause:
    CALL PAUSE_UPDATE
.m_snd:
    CALL PUYO_PSG_UPDATE
    JP MAIN_LOOP

; Read extra MSX keys: C (row3 b0) / SHIFT (row6 b0) = CCW, P (row4 b5) = Pause, ESC (row7 b2)
READ_EXTRA_KEYS:
    XOR A
    LD (V_KEY_CCW), A
    LD (V_KEY_P), A
    LD (V_KEY_ESC), A
    LD A, 3
    CALL SNSMAT
    BIT 0, A                ; 'C'
    JR NZ, .rk1
    LD A, 1
    LD (V_KEY_CCW), A
.rk1:
    LD A, 6
    CALL SNSMAT
    BIT 0, A                ; 'SHIFT'
    JR NZ, .rk2
    LD A, 1
    LD (V_KEY_CCW), A
.rk2:
    LD A, 4
    CALL SNSMAT
    BIT 5, A                ; 'P'
    JR NZ, .rk3
    LD A, 1
    LD (V_KEY_P), A
.rk3:
    LD A, 7
    CALL SNSMAT
    BIT 2, A                ; 'ESC'
    RET NZ
    LD A, 1
    LD (V_KEY_ESC), A
    RET

; Edge-detect helper: input A=cur, HL=prev_addr -> returns A=1 on rising edge, else 0
EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Random Puyo in 1..CFG_COLORS (3, 4, or 5)
RAND_PUYO:
    CALL NEXT_RNG
    LD B, A
    LD A, (CFG_COLORS)
    LD C, A
    LD A, B
.rp_mod:
    CP C
    JR C, .rp_ok
    SUB C
    JR .rp_mod
.rp_ok:
    INC A
    RET

; ============================================================================
; STATE 0: INTERACTIVE TITLE & MODE SELECT SCREEN
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_STATE), A
    LD (TW_ACTIVE), A
    LD (V_KEY_A_O), A
    LD (V_KEY_B_O), A
    LD (V_KEY_U_O), A
    LD (V_KEY_D_O), A
    LD (V_KEY_L_O), A
    LD (V_KEY_R_O), A

    ; Populate left 6x12 castle board with a lively 5-color connected showcase!
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, TITLE_SHOWCASE
    LD DE, RAM_BOARD + 36   ; bottom 6 rows (rows 6..11 = 36 bytes)
    LD BC, 36
    LDIR

    ; Set up Title Side Panel Colors
    CALL SIDE16_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + $0400
    LD BC, 1024
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    EI

    ; Row 1: White title + Cyan badge
    LD A, 1
    LD B, 0
    LD D, 11
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 1
    LD B, 11
    LD D, 5
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 3: HI-SCORE Cyan, Row 4: Yellow
    LD A, 3
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 4
    LD B, 0
    LD D, 16
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 7: MODE SELECT Cyan
    LD A, 7
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Rows 9, 11, 13: Menu rows (Yellow/White updated dynamically)
    LD A, 9
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 11
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 13
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    ; Row 15: PRESS START Yellow
    LD A, 15
    LD B, 0
    LD D, 16
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 18: GUIDE Cyan, Row 21: White active log
    LD A, 18
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 21
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL

    ; Static Title chrome
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 19
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 49
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 137
    CALL SIDE16_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_FPS
    LD B, 90
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_HISCORE
    LD B, 6
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_BESTC
    LD B, 76
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_MODESEL
    LD B, 6
    LD C, 57
    CALL SIDE16_DRAW_STR
    LD HL, STR_START
    LD B, 10
    LD C, 121
    CALL SIDE16_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 6
    LD C, 145
    CALL SIDE16_DRAW_STR

    CALL TITLE_DRAW_PANEL
    LD HL, MSG_T1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_T2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_T3
    CALL LOG_PUSH
    LD A, 1
    LD (G_DIRTY), A
    RET

TITLE_DRAW_PANEL:
    ; Hi-Score & Best Chain (Row 4)
    LD B, 0
    LD D, 16
    LD C, 32
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD HL, (HI_SCORE)
    CALL FMT_DEC5_ZERO
    LD HL, NUM_STR
    LD B, 6
    LD C, 33
    CALL SIDE16_DRAW_STR
    LD A, (HI_CHAIN)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 76
    LD C, 33
    CALL SIDE16_DRAW_STR
    LD HL, STR_CHNX
    LD B, 88
    LD C, 33
    CALL SIDE16_DRAW_STR

    ; Clear Menu Rows (rows 9..13 -> y=72..111)
    LD B, 0
    LD D, 16
    LD C, 72
    LD E, 40
    CALL SIDE16_CLEAR_RECT

    ; Highlight selected menu row in Yellow ($B1), others White ($F1)
    LD A, (MENU_CUR)
    CP 0
    LD E, $F1
    JR NZ, .c0
    LD E, $B1
.c0:
    LD A, 9
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL
    LD A, (MENU_CUR)
    CP 1
    LD E, $F1
    JR NZ, .c1
    LD E, $B1
.c1:
    LD A, 11
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL
    LD A, (MENU_CUR)
    CP 2
    LD E, $F1
    JR NZ, .c2
    LD E, $B1
.c2:
    LD A, 13
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL

    ; Draw '>' cursor arrow at selected row
    LD A, (MENU_CUR)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; *16
    ADD A, 73               ; 73, 89, 105
    LD C, A
    LD B, 4
    LD HL, STR_ARROW
    CALL SIDE16_DRAW_STR

    ; Option 0: COLORS
    LD A, (CFG_COLORS)
    CP 3
    LD HL, STR_OPT_C3
    JR Z, .dc0
    CP 5
    LD HL, STR_OPT_C5
    JR Z, .dc0
    LD HL, STR_OPT_C4
.dc0:
    LD B, 14
    LD C, 73
    CALL SIDE16_DRAW_STR

    ; Option 1: SPEED
    LD A, (CFG_SPEED)
    OR A
    LD HL, STR_OPT_S1
    JR Z, .dc1
    CP 1
    LD HL, STR_OPT_S3
    JR Z, .dc1
    LD HL, STR_OPT_S5
.dc1:
    LD B, 14
    LD C, 89
    CALL SIDE16_DRAW_STR

    ; Option 2: OJAMA
    LD A, (CFG_OJAMA)
    OR A
    LD HL, STR_OPT_O0
    JR Z, .dc2
    LD HL, STR_OPT_O1
.dc2:
    LD B, 14
    LD C, 105
    CALL SIDE16_DRAW_STR

    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    RET

TITLE_UPDATE:
    ; UP / DOWN moves menu cursor
    LD A, (V_KEY_U)
    LD HL, V_KEY_U_O
    CALL EDGE_KEY
    OR A
    JR Z, .tu_d
    LD A, (MENU_CUR)
    OR A
    JR NZ, .tu_u1
    LD A, 3
.tu_u1:
    DEC A
    LD (MENU_CUR), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_d:
    LD A, (V_KEY_D)
    LD HL, V_KEY_D_O
    CALL EDGE_KEY
    OR A
    JR Z, .tu_lr
    LD A, (MENU_CUR)
    INC A
    CP 3
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD (MENU_CUR), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_lr:
    LD A, (V_KEY_L)
    LD HL, V_KEY_L_O
    CALL EDGE_KEY
    LD D, A                 ; D=1 if LEFT pressed
    LD A, (V_KEY_R)
    LD HL, V_KEY_R_O
    CALL EDGE_KEY
    LD E, A                 ; E=1 if RIGHT pressed
    OR D
    JR Z, .tu_go
    ; Directional cycle selected option (D=LEFT dec, E=RIGHT inc)
    LD A, (MENU_CUR)
    OR A
    JR Z, .chg_c
    CP 1
    JR Z, .chg_s
    LD A, (CFG_OJAMA)
    XOR 1
    LD (CFG_OJAMA), A
    JR .chg_dn
.chg_c:
    LD A, (CFG_COLORS)
    BIT 0, D
    JR NZ, .cc_dec
    INC A
    CP 6
    JR C, .cc_ok
    LD A, 3
    JR .cc_ok
.cc_dec:
    DEC A
    CP 3
    JR NC, .cc_ok
    LD A, 5
.cc_ok:
    LD (CFG_COLORS), A
    JR .chg_dn
.chg_s:
    LD A, (CFG_SPEED)
    BIT 0, D
    JR NZ, .cs_dec
    INC A
    CP 3
    JR C, .cs_ok
    XOR A
    JR .cs_ok
.cs_dec:
    OR A
    JR NZ, .cs_d1
    LD A, 3
.cs_d1:
    DEC A
.cs_ok:
    LD (CFG_SPEED), A
.chg_dn:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_go:
    LD A, (V_KEY_A)
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 3
    CALL PLAY_SFX
    JP START_NEW_GAME

; ============================================================================
; START NEW GAME (STATE 1: PLAY)
; ============================================================================
START_NEW_GAME:
    ; Clear game-only variables ($DD10..$DD37), preserving HI_SCORE & CFG_*!
    LD HL, G_SCORE
    LD DE, G_SCORE + 1
    LD BC, 38
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    XOR A
    LD (G_LOCK_TMR), A
    LD (G_OJ_CNT), A
    LD (G_ALLCLR), A
    LD A, 1
    LD (G_MODE), A          ; PLAY!

    ; Starting stage & drop speed from CFG_SPEED (0->LV1/34F, 1->LV3/24F, 2->LV5/16F)
    LD A, (CFG_SPEED)
    OR A
    JR NZ, .sp1
    LD A, 1
    LD (G_STAT2), A
    LD A, 34
    JR .sp_set
.sp1:
    CP 1
    JR NZ, .sp2
    LD A, 3
    LD (G_STAT2), A
    LD A, 24
    JR .sp_set
.sp2:
    LD A, 5
    LD (G_STAT2), A
    LD A, 16
.sp_set:
    LD (G_SPEED), A

    ; Seed initial NEXT and NEXT2 pairs
    CALL RAND_PUYO
    LD (N_G0), A
    CALL RAND_PUYO
    LD (N_G1), A
    CALL RAND_PUYO
    LD (N2_G0), A
    CALL RAND_PUYO
    LD (P_G2), A

    CALL PUYO_INIT_PLAY_PANEL
    CALL PUYO_SPAWN
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

PUYO_SPAWN:
    LD A, (N_G0)
    LD (P_G0), A
    LD A, (N_G1)
    LD (P_G1), A
    LD A, (N2_G0)
    LD (N_G0), A
    LD A, (P_G2)
    LD (N_G1), A
    CALL RAND_PUYO
    LD (N2_G0), A
    CALL RAND_PUYO
    LD (P_G2), A

    LD A, 2
    LD (P_X), A
    LD A, 1
    LD (P_Y), A
    XOR A
    LD (P_ROT), A
    LD (G_LOCK_TMR), A

    ; Check spawn death at iconic Red 'X' cell (col=2, row=0) -> BATANKYU!
    LD A, (RAM_BOARD + 2)
    OR A
    JR Z, .sp_ok
    JP ENTER_GAME_OVER
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

ENTER_GAME_OVER:
    LD A, 3
    LD (G_MODE), A          ; STATE_OVER
    XOR A
    LD (G_STATE), A
    ; Update persistent HI_SCORE
    LD HL, (G_SCORE)
    LD DE, (HI_SCORE)
    OR A
    SBC HL, DE
    JR C, .go_hc
    LD HL, (G_SCORE)
    LD (HI_SCORE), HL
.go_hc:
    LD A, (G_EXTRA2)
    LD B, A
    LD A, (HI_CHAIN)
    CP B
    JR NC, .go_snd
    LD A, B
    LD (HI_CHAIN), A
.go_snd:
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_OVER1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_OVER2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_OVER3
    CALL LOG_PUSH
    RET

OVER_UPDATE:
    LD A, (V_KEY_A)
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    JR Z, .ov_b
    JP START_NEW_GAME
.ov_b:
    LD A, (V_KEY_B)
    LD HL, V_KEY_B_O
    CALL EDGE_KEY
    LD D, A
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    OR D
    RET Z
    JP ENTER_TITLE

PAUSE_UPDATE:
    LD A, (V_KEY_P)
    LD HL, V_KEY_P_O
    CALL EDGE_KEY
    OR A
    JR Z, .pu_e
    LD A, 1
    LD (G_MODE), A
    CALL PLAY_SFX
    LD HL, MSG_RESUME
    CALL LOG_PUSH
    RET
.pu_e:
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    RET Z
    JP ENTER_TITLE

; Play-mode Side Panel Chrome (cols 16..31 -> panel x 0..127, y 0..191)
PUYO_INIT_PLAY_PANEL:
    CALL SIDE16_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + $0400
    LD BC, 1024
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    EI

    ; Row 1: Title White + [60FPS] Cyan
    LD A, 1
    LD B, 0
    LD D, 11
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 1
    LD B, 11
    LD D, 5
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 3: NEXT Yellow (0..4), NEXT2 Cyan (5..9), SCORE Cyan (10..15)
    LD A, 3
    LD B, 0
    LD D, 5
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 3
    LD B, 5
    LD D, 11
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Right Stats (cols 10..15 -> x=80..127)
    LD A, 4
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 6
    LD B, 10
    LD D, 6
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 7
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 9
    LD B, 10
    LD D, 6
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 10
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 11: STAGE + MODE badge Cyan/Yellow
    LD A, 11
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 13: CONTROLS Cyan
    LD A, 13
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 18: PUYO LOG Cyan
    LD A, 18
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 21: Active typewriter line White
    LD A, 21
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL

    ; Dividers
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 19
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 99
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 139
    CALL SIDE16_DRAW_HLINE

    ; Static strings
    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_FPS
    LD B, 90
    LD C, 9
    CALL SIDE16_DRAW_STR

    LD HL, STR_NEXT
    LD B, 12
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_NEXT2
    LD B, 44
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_SCORE
    LD B, 80
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_POPPED
    LD B, 80
    LD C, 49
    CALL SIDE16_DRAW_STR
    LD HL, STR_MAXCHN
    LD B, 80
    LD C, 73
    CALL SIDE16_DRAW_STR
    LD HL, STR_STAGE
    LD B, 6
    LD C, 89
    CALL SIDE16_DRAW_STR

    ; Color count badge beside STAGE (e.g. "4C" / "5C" / "3C")
    LD A, (CFG_COLORS)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, 'C'
    LD (NUM_STR + 1), A
    LD A, 0
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    LD B, 56
    LD C, 89
    CALL SIDE16_DRAW_STR

    LD HL, STR_CTRL
    LD B, 6
    LD C, 105
    CALL SIDE16_DRAW_STR
    LD HL, STR_K1
    LD B, 6
    LD C, 116
    CALL SIDE16_DRAW_STR
    LD HL, STR_K2
    LD B, 6
    LD C, 126
    CALL SIDE16_DRAW_STR

    LD HL, STR_LOGHDR
    LD B, 6
    LD C, 145
    CALL SIDE16_DRAW_STR

    CALL SIDE16_UPLOAD_ALL
    RET

PUYO_DRAW_HUD_STATS:
    LD B, 10
    LD D, 6
    LD C, 32
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 10
    LD D, 6
    LD C, 56
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 10
    LD D, 6
    LD C, 80
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 4
    LD D, 3
    LD C, 88
    LD E, 8
    CALL SIDE16_CLEAR_RECT

    LD HL, (G_SCORE)
    CALL FMT_DEC5_ZERO
    LD HL, NUM_STR
    LD B, 80
    LD C, 33
    CALL SIDE16_DRAW_STR

    LD HL, (G_STAT1)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 80
    LD C, 57
    CALL SIDE16_DRAW_STR

    LD A, (G_EXTRA2)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 80
    LD C, 81
    CALL SIDE16_DRAW_STR
    LD HL, STR_CHNX
    LD B, 92
    LD C, 81
    CALL SIDE16_DRAW_STR

    LD A, (G_STAT2)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 36
    LD C, 89
    CALL SIDE16_DRAW_STR

    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    RET

; Helper: Board ptr = row*6 + col (row in A, col in C) -> HL
PUYO_CELL_PTR:
    LD H, A
    ADD A, A
    ADD A, H
    ADD A, A
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    RET

; Compute SUB puyo coords from (P_X, P_Y, P_ROT) -> (B = sub_x, C = sub_y)
PUYO_GET_SUB:
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    LD A, (P_ROT)
    OR A
    JR NZ, .gs1
    DEC C                   ; ROT 0: above
    RET
.gs1:
    CP 1
    JR NZ, .gs2
    INC B                   ; ROT 1: right
    RET
.gs2:
    CP 2
    JR NZ, .gs3
    INC C                   ; ROT 2: below
    RET
.gs3:
    DEC B                   ; ROT 3: left
    RET

PUYO_CELL_OK:
    LD A, B
    CP 6
    JR NC, .co_no
    LD A, C
    CP $FF
    JR Z, .co_ok
    CP 12
    JR NC, .co_no
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR NZ, .co_no
.co_ok:
    XOR A
    RET
.co_no:
    OR 1
    RET

PUYO_CHECK_FIT:
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL PUYO_CELL_OK
    RET NZ
    CALL PUYO_GET_SUB
    CALL PUYO_CELL_OK
    RET

; Try rotating by delta A (+1 CW or +3 CCW) with Wall-Kick, Floor-Kick & Quick-Turn!
PUYO_TRY_ROTATE:
    LD (TMP_5), A           ; delta (+1 or +3)
    LD A, (P_ROT)
    LD (TMP_6), A           ; save old rot
    LD A, (P_X)
    LD (TMP_7), A           ; save old X
    LD A, (P_Y)
    LD (TMP_4), A           ; save old Y

    LD A, (TMP_6)
    LD B, A
    LD A, (TMP_5)
    ADD A, B
    AND 3
    LD (P_ROT), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Wall-kick left (-1)
    LD HL, P_X
    DEC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Wall-kick right (+1)
    LD A, (TMP_7)
    INC A
    LD (P_X), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Floor-kick up (-1)
    LD A, (TMP_7)
    LD (P_X), A
    LD A, (TMP_4)
    OR A
    JR Z, .rk_qt
    DEC A
    LD (P_Y), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
.rk_qt:
    ; Quick-Turn (flip 180 deg when squeezed in 1-wide chute!)
    LD A, (TMP_4)
    LD (P_Y), A
    LD A, (TMP_6)
    XOR 2
    LD (P_ROT), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Revert all
    LD A, (TMP_6)
    LD (P_ROT), A
    LD A, (TMP_7)
    LD (P_X), A
    LD A, (TMP_4)
    LD (P_Y), A
    RET
.rk_ok:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET

PUYO_UPDATE:
    ; Check Pause [P] or Title [ESC]
    LD A, (V_KEY_P)
    LD HL, V_KEY_P_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_esc
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    CALL PLAY_SFX
    LD HL, MSG_PAUSE
    CALL LOG_PUSH
    RET
.chk_esc:
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_fl
    JP ENTER_TITLE

.chk_fl:
    LD A, (G_STATE)
    OR A
    JP NZ, PUYO_UPDATE_FLASH

    ; 1) Clockwise Rotate [Z / SPACE / UP]
    LD A, (V_KEY_A)
    LD B, A
    LD A, (V_KEY_U)
    OR B
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_ccw
    LD A, 1
    CALL PUYO_TRY_ROTATE

    ; 2) Counter-Clockwise Rotate [C / SHIFT]
.chk_ccw:
    LD A, (V_KEY_CCW)
    LD HL, V_KEY_CCW_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_drop
    LD A, 3
    CALL PUYO_TRY_ROTATE

    ; 3) Hard Drop [X]
.chk_drop:
    LD A, (V_KEY_B)
    LD HL, V_KEY_B_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_lr
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .hd_lp
    LD HL, P_Y
    DEC (HL)
    JP PUYO_LOCK_PAIR

    ; 4) Left / Right DAS Movement
.chk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .nl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mvl
    CP 8
    JR C, .chk_r
    AND 3
    JR NZ, .chk_r
.mvl:
    LD HL, P_X
    DEC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .mlo
    LD HL, P_X
    INC (HL)
    JR .chk_r
.mlo:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_r
.nl:
    XOR A
    LD (V_DAS_L), A

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .nr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mvr
    CP 8
    JR C, .chk_g
    AND 3
    JR NZ, .chk_g
.mvr:
    LD HL, P_X
    INC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .mro
    LD HL, P_X
    DEC (HL)
    JR .chk_g
.mro:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_g
.nr:
    XOR A
    LD (V_DAS_R), A

    ; 5) Gravity with 12-Frame Lock Grace Delay!
.chk_g:
    LD HL, G_TIMER
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_SPEED)
    JR Z, .cgc
    LD A, 3
.cgc:
    CP (HL)
    JR NC, .chk_grace
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .gro
    LD HL, P_Y
    DEC (HL)
    ; Resting on floor/stack -> run lock grace timer (12 frames, instant if holding DOWN)
    LD A, (V_KEY_D)
    OR A
    JP NZ, PUYO_LOCK_PAIR
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 12
    JP NC, PUYO_LOCK_PAIR
    RET
.gro:
    XOR A
    LD (G_LOCK_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.chk_grace:
    ; If already resting on stack, tick lock grace timer each frame
    LD A, (G_LOCK_TMR)
    OR A
    RET Z
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    LD HL, P_Y
    DEC (HL)
    JR Z, .gr_air
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 12
    JP NC, PUYO_LOCK_PAIR
    RET
.gr_air:
    XOR A
    LD (G_LOCK_TMR), A
    RET

; Lock Pair + Chigiri Gravity + 4-Connected BFS Check
PUYO_LOCK_PAIR:
    LD A, (P_Y)
    CP 12
    JR NC, .lp_sub
    LD C, A
    LD A, (P_X)
    LD B, A
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (P_G0)
    LD (HL), A
.lp_sub:
    CALL PUYO_GET_SUB
    LD A, C
    CP 12
    JR NC, .lp_grav
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (P_G1)
    LD (HL), A

.lp_grav:
    CALL PUYO_GRAVITY
    XOR A
    LD (G_STAT3), A
    CALL PUYO_FIND_GROUPS
    OR A
    JR Z, .no_pop
    ; Offset Ojama timer on any pop!
    XOR A
    LD (G_OJ_CNT), A
    LD A, 1
    LD (G_STAT3), A
    LD (G_STATE), A
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD HL, MSG_CH1
    CALL LOG_PUSH
    RET
.no_pop:
    LD A, 2
    CALL PLAY_SFX
    ; Optional Periodic Ojama Rain when CFG_OJAMA == 1
    LD A, (CFG_OJAMA)
    OR A
    JR Z, .do_sp
    LD HL, G_OJ_CNT
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .do_sp
    LD (HL), 0
    CALL DROP_OJAMA_RAIN
.do_sp:
    CALL PUYO_SPAWN
    RET

; Drop 2 Ojama Puyos (type 6) into top empty columns and settle gravity
DROP_OJAMA_RAIN:
    LD B, 2
.dor_lp:
    PUSH BC
.dor_try:
    CALL NEXT_RNG
    AND 7
    CP 6
    JR NC, .dor_try
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .dor_sk
    LD (HL), 6              ; Ojama Puyo!
.dor_sk:
    POP BC
    DJNZ .dor_lp
    CALL PUYO_GRAVITY
    LD HL, MSG_OJAMA
    CALL LOG_PUSH
    RET

; Pop Flash -> Clear -> Gravity -> All-Clear Check -> Multi-Chain Cascade!
PUYO_UPDATE_FLASH:
    LD HL, G_FLASH_TMR
    DEC (HL)
    LD A, (HL)
    AND 3
    JR NZ, .fl_chk
    LD A, 1
    LD (G_DIRTY), A
.fl_chk:
    LD A, (G_FLASH_TMR)
    OR A
    RET NZ

    ; Clear marked cells and count popped Puyos -> TMP_1
    XOR A
    LD (TMP_1), A
    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 72
.cl_lp:
    LD A, (DE)
    OR A
    JR Z, .cl_nx
    XOR A
    LD (HL), A
    LD (DE), A
    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
.cl_nx:
    INC HL
    INC DE
    DJNZ .cl_lp

    ; Update Popped count & Stage
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, (G_STAT1)
    ADD HL, DE
    LD (G_STAT1), HL
    ; Dynamic speed scaling from Popped count + initial CFG_SPEED
    LD A, L
    LD B, 1
.lv_lp:
    CP 24
    JR C, .lv_dn
    SUB 24
    INC B
    JR .lv_lp
.lv_dn:
    LD A, (CFG_SPEED)
    ADD A, A                ; 0, 2, or 4
    ADD A, B
    LD (G_STAT2), A
    ADD A, A
    LD B, A
    LD A, 36
    SUB B
    CP 8
    JR NC, .sp_ok
    LD A, 8
.sp_ok:
    LD (G_SPEED), A

    ; Authentic Chain Multiplier Score: popped_count * CHAIN_MULT_TBL[chain-1] (in 10pt units)
    LD A, (G_STAT3)
    DEC A
    CP 8
    JR C, .cm_ok
    LD A, 7
.cm_ok:
    LD E, A
    LD D, 0
    LD HL, CHAIN_MULT_TBL
    ADD HL, DE
    LD B, (HL)              ; multiplier (1, 8, 16, 32, 64, 96, 128, 160)
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, (G_SCORE)
.sc_lp:
    ADD HL, DE
    DJNZ .sc_lp
    LD (G_SCORE), HL

    ; Track Max Chain
    LD A, (G_STAT3)
    LD B, A
    LD A, (G_EXTRA2)
    CP B
    JR NC, .do_gr
    LD A, B
    LD (G_EXTRA2), A

.do_gr:
    CALL PUYO_GRAVITY
    LD A, 1
    LD (HUD_DIRTY), A
    LD (G_DIRTY), A

    ; Re-check 4-connected groups for next Chain link!
    CALL PUYO_FIND_GROUPS
    OR A
    JR Z, .chk_allclr
    LD HL, G_STAT3
    INC (HL)
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_STAT3)
    CP 2
    LD HL, MSG_CH2
    JR Z, .ch_m
    CP 3
    LD HL, MSG_CH3
    JR Z, .ch_m
    LD HL, MSG_CH4
.ch_m:
    CALL LOG_PUSH
    RET

.chk_allclr:
    ; Check ALL CLEAR (ZENKESHI): all 72 board cells == 0!
    LD HL, RAM_BOARD
    LD B, 72
    XOR A
.ac_lp:
    OR (HL)
    INC HL
    DJNZ .ac_lp
    OR A
    JR NZ, .fl_done
    ; ALL CLEAR BONUS +2100 PTS (+210 in 10pt units!)
    LD HL, (G_SCORE)
    LD DE, 210
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_ALLCLR
    INC (HL)
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_ALLCLR
    CALL LOG_PUSH

.fl_done:
    XOR A
    LD (G_STATE), A
    CALL PUYO_SPAWN
    RET

PUYO_GRAVITY:
    LD C, 0
.gr_col:
    LD D, 11
    LD E, 11
.gr_rd:
    LD A, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .gr_sk
    LD B, A
    LD A, D
    CP E
    JR Z, .gr_mv
    CALL PUYO_CELL_PTR
    LD (HL), B
    LD A, E
    CALL PUYO_CELL_PTR
    LD (HL), 0
.gr_mv:
    DEC D
.gr_sk:
    LD A, E
    OR A
    JR Z, .gr_nc
    DEC E
    JR .gr_rd
.gr_nc:
    INC C
    LD A, C
    CP 6
    JR C, .gr_col
    RET

; ============================================================================
; EXACT 4-CONNECTED ORTHOGONAL BFS ON 6x12 BOARD (5 COLORS 1..5 + OJAMA 6)
; ============================================================================
PUYO_FIND_GROUPS:
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, RAM_VISITED
    LD DE, RAM_VISITED + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    XOR A
    LD (TMP_0), A

    LD B, 0
.fg_lp:
    PUSH BC
    LD C, B
    LD B, 0
    LD HL, RAM_VISITED
    ADD HL, BC
    LD A, (HL)
    OR A
    JP NZ, .fg_nx
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (HL)
    OR A
    JP Z, .fg_nx
    CP 6                    ; Skip Ojama (type 6) as BFS seed; 1..5 are colors!
    JP NC, .fg_nx

    LD (TMP_1), A
    LD HL, RAM_VISITED
    ADD HL, BC
    LD (HL), 1
    LD A, C
    LD (RAM_QUEUE), A
    XOR A
    LD (TMP_2), A
    LD A, 1
    LD (TMP_3), A

.bfs_lp:
    LD A, (TMP_2)
    LD B, A
    LD A, (TMP_3)
    CP B
    JR Z, .bfs_done
    LD E, B
    LD D, 0
    LD HL, RAM_QUEUE
    ADD HL, DE
    LD A, (HL)
    LD (TMP_4), A
    LD HL, TMP_2
    INC (HL)

    LD D, 0
.dv6:
    CP 6
    JR C, .dv6_d
    SUB 6
    INC D
    JR .dv6
.dv6_d:
    LD E, A

    LD A, E
    OR A
    JR Z, .nb_r
    LD A, (TMP_4)
    DEC A
    CALL BFS_TRY_NB
.nb_r:
    LD A, E
    CP 5
    JR NC, .nb_u
    LD A, (TMP_4)
    INC A
    CALL BFS_TRY_NB
.nb_u:
    LD A, D
    OR A
    JR Z, .nb_d
    LD A, (TMP_4)
    SUB 6
    CALL BFS_TRY_NB
.nb_d:
    LD A, D
    CP 11
    JR NC, .bfs_lp
    LD A, (TMP_4)
    ADD A, 6
    CALL BFS_TRY_NB
    JR .bfs_lp

.bfs_done:
    LD A, (TMP_3)
    CP 4
    JR C, .fg_nx
    LD A, 1
    LD (TMP_0), A
    LD A, (TMP_3)
    LD B, A
    LD HL, RAM_QUEUE
.mk_q:
    PUSH BC
    PUSH HL
    LD C, (HL)
    LD B, 0
    LD HL, RAM_MARK
    ADD HL, BC
    LD (HL), 1
    LD A, C
    CALL POP_ADJ_OJAMA
    POP HL
    POP BC
    INC HL
    DJNZ .mk_q

.fg_nx:
    POP BC
    INC B
    LD A, B
    CP 72
    JP C, .fg_lp

    LD A, (TMP_0)
    RET

BFS_TRY_NB:
    PUSH DE
    LD C, A
    LD B, 0
    LD HL, RAM_VISITED
    ADD HL, BC
    LD A, (HL)
    OR A
    JR NZ, .btn_ret
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (TMP_1)
    CP (HL)
    JR NZ, .btn_ret
    LD HL, RAM_VISITED
    ADD HL, BC
    LD (HL), 1
    LD A, (TMP_3)
    LD E, A
    LD D, 0
    LD HL, RAM_QUEUE
    ADD HL, DE
    LD (HL), C
    LD HL, TMP_3
    INC (HL)
.btn_ret:
    POP DE
    RET

POP_ADJ_OJAMA:
    LD (TMP_5), A
    LD D, 0
.od6:
    CP 6
    JR C, .od6d
    SUB 6
    INC D
    JR .od6
.od6d:
    LD E, A
    LD A, E
    OR A
    JR Z, .oj_r
    LD A, (TMP_5)
    DEC A
    CALL MARK_IF_OJAMA
.oj_r:
    LD A, E
    CP 5
    JR NC, .oj_u
    LD A, (TMP_5)
    INC A
    CALL MARK_IF_OJAMA
.oj_u:
    LD A, D
    OR A
    JR Z, .oj_d
    LD A, (TMP_5)
    SUB 6
    CALL MARK_IF_OJAMA
.oj_d:
    LD A, D
    CP 11
    RET NC
    LD A, (TMP_5)
    ADD A, 6
    CALL MARK_IF_OJAMA
    RET

MARK_IF_OJAMA:
    LD C, A
    LD B, 0
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (HL)
    CP 6                    ; Ojama = 6!
    RET NZ
    LD HL, RAM_MARK
    ADD HL, BC
    LD (HL), 1
    RET

; ============================================================================
; 5-COLOR SLENDER-NECK QUADRANT RENDERER (Colors 1..5 -> Tiles 32..111)
; ============================================================================
STAMP_PUYO_ISO:
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; base (32, 48, 64, 80, 96)
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    ADD A, 4
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    ADD A, 4
    LD (HL), A
    INC HL
    ADD A, 4
    LD (HL), A
    RET

STAMP_PUYO_CONN:
    LD A, B
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_6), A
    XOR A
    LD (TMP_7), A
    LD A, D
    OR A
    JR Z, .spc_d
    DEC A
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_d
    LD A, (TMP_7)
    OR 1
    LD (TMP_7), A
.spc_d:
    LD A, D
    CP 11
    JR NC, .spc_l
    INC A
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_l
    LD A, (TMP_7)
    OR 2
    LD (TMP_7), A
.spc_l:
    LD A, E
    OR A
    JR Z, .spc_r
    LD C, E
    DEC C
    LD A, D
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_r
    LD A, (TMP_7)
    OR 4
    LD (TMP_7), A
.spc_r:
    LD A, E
    CP 5
    JR NC, .spc_wr
    LD C, E
    INC C
    LD A, D
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_wr
    LD A, (TMP_7)
    OR 8
    LD (TMP_7), A

.spc_wr:
    LD A, D
    ADD A, A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    ADD A, A
    ADD A, 2
    LD C, A
    LD B, 0
    ADD HL, BC
    LD BC, RAM_PNT_BUF
    ADD HL, BC

    LD A, (TMP_7)
    LD C, A

    ; TL
    LD A, (TMP_6)
    BIT 0, C
    JR Z, .tl_nl
    INC A
.tl_nl:
    BIT 2, C
    JR Z, .tl_st
    ADD A, 2
.tl_st:
    LD (HL), A
    INC HL
    ; TR
    LD A, (TMP_6)
    ADD A, 4
    BIT 0, C
    JR Z, .tr_nr
    INC A
.tr_nr:
    BIT 3, C
    JR Z, .tr_st
    ADD A, 2
.tr_st:
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    ; BL
    LD A, (TMP_6)
    ADD A, 8
    BIT 1, C
    JR Z, .bl_nl
    INC A
.bl_nl:
    BIT 2, C
    JR Z, .bl_st
    ADD A, 2
.bl_st:
    LD (HL), A
    INC HL
    ; BR
    LD A, (TMP_6)
    ADD A, 12
    BIT 1, C
    JR Z, .br_nr
    INC A
.br_nr:
    BIT 3, C
    JR Z, .br_st
    ADD A, 2
.br_st:
    LD (HL), A
    RET

PUYO_RENDER_PNT:
    CALL FILL_PNT_SIDE16

    ; Castle Brick Pillars + Grid Dots
    LD D, 0
.wl_lp:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF
    ADD HL, BC
    LD (HL), 2
    INC HL
    LD (HL), 3
    INC HL
    LD B, 12
.wg_lp:
    LD (HL), 1
    INC HL
    DJNZ .wg_lp
    LD (HL), 3
    INC HL
    LD (HL), 2
    INC D
    LD A, D
    CP 24
    JR C, .wl_lp

    ; Red 'X' Spawn Marker (only in PLAY/PAUSE/OVER)
    LD A, (G_MODE)
    OR A
    JR Z, .dr_brd
    LD A, 4
    LD B, 6
    LD C, 0
    CALL STAMP_2X2

.dr_brd:
    ; Draw 6x12 Board Puyos with Dynamic Slender-Neck Merging
    LD D, 0
.br_lp:
    LD E, 0
.bc_lp:
    PUSH DE
    LD A, D
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .bc_sk
    LD B, A
    LD A, (G_STATE)
    OR A
    JR Z, .bc_py
    LD H, RAM_MARK / 256
    LD A, (HL)
    OR A
    JR Z, .bc_py
    LD A, (G_FLASH_TMR)
    AND 4
    LD A, 24
    JR Z, .bc_st2
    LD A, 28
    JR .bc_st2
.bc_py:
    LD A, B
    CP 6                    ; Ojama = 6 -> tiles 20..23
    JR NZ, .bc_conn
    LD A, 20
.bc_st2:
    LD C, D
    SLA C
    LD B, E
    SLA B
    INC B
    INC B
    CALL STAMP_2X2
    JR .bc_sk
.bc_conn:
    CALL STAMP_PUYO_CONN
.bc_sk:
    POP DE
    INC E
    LD A, E
    CP 6
    JR C, .bc_lp
    INC D
    LD A, D
    CP 12
    JR C, .br_lp

    ; Only draw falling pair & NEXT boxes when NOT in Title Screen!
    LD A, (G_MODE)
    OR A
    RET Z
    CP 1
    JR NZ, .draw_next
    LD A, (G_STATE)
    OR A
    JR NZ, .draw_next

    LD A, (P_Y)
    CP 12
    JR NC, .dp_sub
    ADD A, A
    LD C, A
    LD A, (P_X)
    ADD A, A
    ADD A, 2
    LD B, A
    LD A, (P_G0)
    CALL STAMP_PUYO_ISO
.dp_sub:
    CALL PUYO_GET_SUB
    LD A, C
    CP 12
    JR NC, .draw_next
    ADD A, A
    LD C, A
    LD A, B
    ADD A, A
    ADD A, 2
    LD B, A
    LD A, (P_G1)
    CALL STAMP_PUYO_ISO

.draw_next:
    ; Cyan-Framed 16x16 NEXT Box (cols 17..20, rows 4..9)
    LD HL, RAM_PNT_BUF + 4*32 + 17
    LD (HL), 16
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 17
    LD D, 5
.nx_fr:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 17
    ADD HL, BC
    LD (HL), 15
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 15
    INC D
    LD A, D
    CP 9
    JR C, .nx_fr
    LD HL, RAM_PNT_BUF + 9*32 + 17
    LD (HL), 18
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 19

    LD A, (N_G1)
    LD B, 18
    LD C, 5
    CALL STAMP_PUYO_ISO
    LD A, (N_G0)
    LD B, 18
    LD C, 7
    CALL STAMP_PUYO_ISO

    LD A, (P_G2)
    LD B, 22
    LD C, 5
    CALL STAMP_PUYO_ISO
    LD A, (N2_G0)
    LD B, 22
    LD C, 7
    CALL STAMP_PUYO_ISO
    RET

; ============================================================================
; 2-CHANNEL CHEERFUL PUYO PSG BGM (Ch.A Melody + Ch.B Bass) + Ch.C SFX
; ============================================================================
PUYO_PSG_UPDATE:
    ; Mute BGM during Pause (G_MODE == 2) or Game Over (G_MODE == 3)
    LD A, (G_MODE)
    CP 2
    JR C, .bgm_go
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    JR .sfx_only
.bgm_go:
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0B                 ; upbeat 12-frame tempo!
    JR NZ, .bgm_env
    LD A, (G_BGM_STEP)
    INC A
    AND 15
    LD (G_BGM_STEP), A
    LD E, A
    LD D, 0
    ; Ch.A Melody (period lo/hi from PUYO_MEL_LO/HI)
    LD HL, PUYO_MEL_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, (G_BGM_STEP)
    LD E, A
    LD D, 0
    LD HL, PUYO_MEL_HI
    ADD HL, DE
    LD E, (HL)
    LD A, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 6
    CALL PSG_OUT
    ; Ch.B Bassline (changes every 2 steps)
    LD A, (G_BGM_STEP)
    SRL A
    LD E, A
    LD D, 0
    LD HL, PUYO_BASS_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 5
    CALL PSG_OUT
    JR .sfx_only
.bgm_env:
    CP 8
    JR NZ, .sfx_only
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT

.sfx_only:
    LD A, (SFX_TMR)
    OR A
    JP Z, .p_soff
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .ps6
    CP 1
    JP Z, .ps1
    CP 3
    JP Z, .ps3
    CP 4
    JP Z, .ps4
    CP 5
    JP Z, .ps5
    ; Type 2: soft lock thud
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.ps1: ; rotate / menu chime
    LD A, 4
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.ps3: ; pop chime
    LD A, C
    ADD A, A
    ADD A, $20
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.ps4: ; rising chain fanfare (pitch climbs higher with G_STAT3!)
    LD A, (G_STAT3)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, $44
    SUB B
    ADD A, C
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.ps5: ; BATANKYU descending slide
    LD A, 16
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.ps6: ; typewriter click
    LD A, 4
    LD E, $28
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.p_soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

{COMMON_SUBS}

; Authentic Chain Multiplier Table (1x, 8x, 16x, 32x, 64x, 96x, 128x, 160x)
CHAIN_MULT_TBL:
    DB 1, 8, 16, 32, 64, 96, 128, 160

; 16-Step Upbeat Puyo Melody (C5-E5-G5-A5-G5-E5-D5-F5...)
PUYO_MEL_LO:
    DB $AA, $87, $71, $64, $71, $87, $97, $7E
    DB $71, $64, $55, $64, $71, $87, $97, $AA
PUYO_MEL_HI:
    DB 0, 0, 0, 0, 0, 0, 0, 0
    DB 0, 0, 0, 0, 0, 0, 0, 0
PUYO_BASS_LO:
    DB $55, $2B, $40, $7E, $55, $2B, $1F, $55

; Live 5-Color Showcase on Title Screen (rows 6..11 -> 36 bytes: all 5 colors + Ojama!)
TITLE_SHOWCASE:
    DB 0, 0, 0, 0, 0, 0     ; Row 6
    DB 0, 5, 0, 0, 4, 0     ; Row 7: Purple + Yellow tops
    DB 0, 5, 5, 0, 4, 6     ; Row 8: Purple L-blob + Yellow + Ojama!
    DB 3, 3, 0, 2, 4, 4     ; Row 9: Blue pair + Green + Yellow L-blob!
    DB 1, 2, 2, 2, 3, 5     ; Row 10: Red + Green L-blob + Blue + Purple
    DB 1, 1, 2, 3, 3, 5     ; Row 11: Red L-blob + Green + Blue L-blob + Purple pair

STR_TITLE:  DB "PUYO PUYO 16X16", 0
STR_FPS:    DB "[60FPS]", 0
STR_HISCORE:DB "HI-SCORE", 0
STR_BESTC:  DB "BEST", 0
STR_MODESEL:DB "MODE SELECT", 0
STR_ARROW:  DB ">", 0
STR_OPT_C3: DB "COLORS: 3 (LAB)", 0
STR_OPT_C4: DB "COLORS: 4 (STD)", 0
STR_OPT_C5: DB "COLORS: 5 (HARD)", 0
STR_OPT_S1: DB "SPEED : LV1 EASY", 0
STR_OPT_S3: DB "SPEED : LV3 NORM", 0
STR_OPT_S5: DB "SPEED : LV5 FAST", 0
STR_OPT_O0: DB "OJAMA : OFF", 0
STR_OPT_O1: DB "OJAMA : ON", 0
STR_START:  DB "[Z/SPACE] START!", 0

STR_NEXT:   DB "NEXT", 0
STR_NEXT2:  DB "NEXT2", 0
STR_SCORE:  DB "SCORE", 0
STR_POPPED: DB "POPPED", 0
STR_MAXCHN: DB "MAX CHN", 0
STR_CHNX:   DB " CHN", 0
STR_STAGE:  DB "STG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[Z]CW [C]CCW [X]DRP", 0
STR_K2:     DB "[P]PAUSE [ESC]TITLE", 0
STR_LOGHDR: DB "PUYO LOG", 0

MSG_T1:     DB "> 5 COLORS + SLENDER", 0
MSG_T2:     DB "> [U/D]SEL [L/R]CHG", 0
MSG_T3:     DB "> PRESS [Z] TO PLAY!", 0

MSG_B1:     DB "> 6X12 COMPLETE ED!", 0
MSG_B2:     DB "> LINK 4 SAME COLOR!", 0
MSG_B3:     DB "> CHAIN FOR BIG PTS!", 0
MSG_CH1:    DB "> 1 CHAIN! EI!!", 0
MSG_CH2:    DB "> 2 CHAIN! FIRE!!", 0
MSG_CH3:    DB "> 3 CHAIN! ICE STORM!", 0
MSG_CH4:    DB "> 4+ CHAIN! BAYOEN!!", 0
MSG_ALLCLR: DB "> ALL CLEAR!! +2100!", 0
MSG_OJAMA:  DB "> OJAMA INCOMING!!", 0
MSG_PAUSE:  DB "> PAUSED [P] RESUME", 0
MSG_RESUME: DB "> GAME RESUMED!", 0
MSG_OVER1:  DB "> BATANKYU! OVER!!", 0
MSG_OVER2:  DB "> [Z/SPACE] RETRY", 0
MSG_OVER3:  DB "> [X/ESC] MODE SEL", 0

    ORG $6E00
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/col_gun_assets/puyo_pgt.bin"
DATA_PCT:
    INCBIN "build/col_gun_assets/puyo_pct.bin"
"""


def build_puyo():
    src = make_puyo_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_puyo.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_puyo.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_puyo.rom: {len(rom)}B (used {used}B / 32768B = {used/32768*100:.1f}%)")


if __name__ == "__main__":
    build_puyo()
