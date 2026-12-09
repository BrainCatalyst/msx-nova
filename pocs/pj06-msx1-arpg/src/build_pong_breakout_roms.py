#!/usr/bin/env python3
"""
PJ06 CLASSIC ARCADE — PONG & BREAKOUT ROM BUILDER
Builds TWO independent verified 32KB Flat MSX1 SCREEN 2 ROMs:
  1) build/pj06_pong.rom     — Classic Monochrome CRT PONG (Giant 3x5 Retro Score Digits, 1P vs CPU / 2P Local, Dynamic Spin, First to 11)
  2) build/pj06_breakout.rom — Classic Arcade BREAKOUT (3 Handcrafted Stages, 6 Color-Coded Brick Tiers + 2-Hit Steel, 8-Angle Deflection)
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler


COMMON_HDR = r"""; --- MSX1 BIOS & Hardware Ports ---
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
"""

COMMON_TAIL = r"""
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

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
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

EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Write null-terminated string HL to RAM_PNT at (col=B, row=C), adding tile offset D (0 or 96 or 160)
PNT_STR:
    PUSH DE
    PUSH HL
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
    LD DE, RAM_PNT
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP HL                  ; HL = string
    POP BC                  ; B = tile offset (was D)
.ps_lp:
    LD A, (HL)
    OR A
    RET Z
    CP ' '
    JR Z, .ps_sp
    ADD A, B
    JR .ps_wr
.ps_sp:
    XOR A
.ps_wr:
    LD (DE), A
    INC HL
    INC DE
    JR .ps_lp
"""


# ============================================================================
# 1) CLASSIC PONG (build/pj06_pong.rom)
# ============================================================================
def make_pong_z80():
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000       ; 768B

V_FRAME     EQU $C400
G_MODE      EQU $C402       ; 0=TITLE, 1=SERVE, 2=PLAY, 3=MATCH_OVER
G_OPT       EQU $C403       ; 0=1P EASY, 1=1P NORM, 2=1P PRO, 3=2P LOCAL
P1_Y        EQU $C404       ; 16..152 (paddle top Y, height=32)
P2_Y        EQU $C405
P1_SCR      EQU $C406       ; 0..11
P2_SCR      EQU $C407
BALL_X      EQU $C408       ; 8..242 (ball left X, size=6)
BALL_Y      EQU $C409       ; 16..178
BALL_VX     EQU $C40A       ; signed (-4..+4)
BALL_VY     EQU $C40B       ; signed (-4..+4)
BALL_SUBX   EQU $C40C       ; fractional accumulator for smooth rallies
BALL_SPD    EQU $C40D       ; 0..2 speed boost from rally hits
RALLY_CNT   EQU $C40E
SERVE_TMR   EQU $C40F
SERVE_DIR   EQU $C410       ; 0=right, 1=left
G_DIRTY     EQU $C411
SFX_TMR     EQU $C412
SFX_TYPE    EQU $C413

K_U1        EQU $C420       ; P1 Up (UP arrow or W)
K_D1        EQU $C421       ; P1 Down (DOWN arrow or S)
K_U2        EQU $C422       ; P2 Up (UP arrow in 2P)
K_D2        EQU $C423       ; P2 Down (DOWN arrow in 2P)
K_L         EQU $C424
K_R         EQU $C425
K_A         EQU $C426       ; SPACE / Z
K_ESC       EQU $C427
OLD_L       EQU $C428
OLD_R       EQU $C429
OLD_A       EQU $C42A
OLD_ESC     EQU $C42B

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites!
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

    ; Load PGT/PCT into all 3 SCREEN 2 banks
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $30
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_OPT), A           ; Default 1P NORMAL
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_drt
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_COURT_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_drt:
    CALL READ_INPUTS
    LD A, (K_ESC)
    LD HL, OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .disp
    CALL ENTER_TITLE
    JR .snd
.disp:
    LD A, (G_MODE)
    OR A
    JR Z, .m_ttl
    CP 1
    JR Z, .m_srv
    CP 2
    JR Z, .m_ply
    CALL OVER_UPDATE
    JR .snd
.m_ttl:
    CALL TITLE_UPDATE
    JR .snd
.m_srv:
    CALL SERVE_UPDATE
    JR .snd
.m_ply:
    CALL PLAY_UPDATE
.snd:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (P1_SCR), A
    LD (P2_SCR), A
    LD A, 80
    LD (P1_Y), A
    LD (P2_Y), A
    LD A, 125
    LD (BALL_X), A
    LD A, 93
    LD (BALL_Y), A
    LD A, 1
    LD (G_DIRTY), A
    RET

START_MATCH:
    XOR A
    LD (P1_SCR), A
    LD (P2_SCR), A
    LD (SERVE_DIR), A
    LD A, 80
    LD (P1_Y), A
    LD (P2_Y), A
    CALL RESET_SERVE
    RET

RESET_SERVE:
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    LD A, 45
    LD (SERVE_TMR), A
    LD A, 125
    LD (BALL_X), A
    LD A, (V_FRAME)
    AND $3F
    ADD A, 64
    LD (BALL_Y), A
    XOR A
    LD (BALL_SPD), A
    LD (RALLY_CNT), A
    LD A, (SERVE_DIR)
    OR A
    LD A, 2
    JR Z, .rs1
    LD A, $FE               ; -2
.rs1:
    LD (BALL_VX), A
    LD A, (V_FRAME)
    AND 1
    LD A, 1
    JR Z, .rs2
    LD A, $FF               ; -1
.rs2:
    LD (BALL_VY), A
    RET

TITLE_UPDATE:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .tr
    LD A, (G_OPT)
    DEC A
    AND 3
    LD (G_OPT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.tr:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ta
    LD A, (G_OPT)
    INC A
    AND 3
    LD (G_OPT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.ta:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 2
    CALL PLAY_SFX
    CALL START_MATCH
    RET

SERVE_UPDATE:
    CALL MOVE_PADDLES
    LD HL, SERVE_TMR
    DEC (HL)
    RET NZ
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    CALL PLAY_SFX
    RET

OVER_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 2
    CALL PLAY_SFX
    CALL START_MATCH
    RET

MOVE_PADDLES:
    ; P1 Left Paddle (UP/DOWN in 1P, W/S in 2P)
    LD A, (K_U1)
    OR A
    JR Z, .p1d
    LD A, (P1_Y)
    CP 19
    JR C, .p2_go
    SUB 3
    LD (P1_Y), A
    JR .p2_go
.p1d:
    LD A, (K_D1)
    OR A
    JR Z, .p2_go
    LD A, (P1_Y)
    CP 149
    JR NC, .p2_go
    ADD A, 3
    LD (P1_Y), A

.p2_go:
    LD A, (G_OPT)
    CP 3
    JR Z, .p2_human

    ; CPU AI Paddle (speed depends on EASY=1, NORM=2, PRO=3)
    LD A, (G_OPT)
    INC A                   ; 1, 2, or 3 px/frame!
    LD B, A
    LD A, (G_OPT)
    OR A
    JR NZ, .cpu_tk
    LD A, (V_FRAME)
    AND 1
    RET NZ                  ; Easy CPU reacts half-rate
.cpu_tk:
    LD A, (P2_Y)
    ADD A, 14               ; paddle center Y
    LD C, A
    LD A, (BALL_Y)
    ADD A, 3
    CP C
    JR C, .cpu_up
    SUB C
    CP 4
    RET C
    LD A, (P2_Y)
    CP 149
    RET NC
    ADD A, B
    LD (P2_Y), A
    RET
.cpu_up:
    LD A, C
    LD C, A
    LD A, (BALL_Y)
    ADD A, 3
    LD D, A
    LD A, C
    SUB D
    CP 4
    RET C
    LD A, (P2_Y)
    CP 19
    RET C
    SUB B
    LD (P2_Y), A
    RET

.p2_human:
    LD A, (K_U2)
    OR A
    JR Z, .p2d
    LD A, (P2_Y)
    CP 19
    RET C
    SUB 3
    LD (P2_Y), A
    RET
.p2d:
    LD A, (K_D2)
    OR A
    RET Z
    LD A, (P2_Y)
    CP 149
    RET NC
    ADD A, 3
    LD (P2_Y), A
    RET

PLAY_UPDATE:
    CALL MOVE_PADDLES

    ; Move Ball X with rally speed bonus!
    LD A, (BALL_VX)
    LD B, A
    LD A, (BALL_X)
    ADD A, B
    LD (BALL_X), A

    ; Extra 1px X boost on high rallies (every other frame when BALL_SPD>=1, every frame when >=2)
    LD A, (BALL_SPD)
    OR A
    JR Z, .mv_y
    CP 2
    JR NC, .x_bst
    LD A, (V_FRAME)
    AND 1
    JR NZ, .mv_y
.x_bst:
    LD A, (BALL_VX)
    BIT 7, A
    LD A, (BALL_X)
    JR Z, .xb_p
    DEC A
    JR .xb_s
.xb_p:
    INC A
.xb_s:
    LD (BALL_X), A

.mv_y:
    LD A, (BALL_VY)
    LD B, A
    LD A, (BALL_Y)
    ADD A, B
    LD (BALL_Y), A

    ; Top Wall Bounce (Y <= 16)
    CP 17
    JR NC, .chk_bot
    LD A, 17
    LD (BALL_Y), A
    LD A, (BALL_VY)
    NEG
    LD (BALL_VY), A
    LD A, 1
    CALL PLAY_SFX
    JR .chk_p1
.chk_bot:
    CP 177
    JR C, .chk_p1
    LD A, 176
    LD (BALL_Y), A
    LD A, (BALL_VY)
    NEG
    LD (BALL_VY), A
    LD A, 1
    CALL PLAY_SFX

.chk_p1:
    ; Left Paddle X=[18..24] (ball moving left: BALL_VX < 0)
    LD A, (BALL_VX)
    BIT 7, A
    JR Z, .chk_p2
    LD A, (BALL_X)
    CP 25
    JR NC, .chk_p2
    CP 14
    JP C, .score_p2
    ; Check Y overlap: P1_Y - 5 <= BALL_Y <= P1_Y + 32
    LD A, (P1_Y)
    LD B, A
    LD A, (BALL_Y)
    ADD A, 5
    CP B
    JR C, .chk_p2
    LD A, B
    ADD A, 32
    LD C, A
    LD A, (BALL_Y)
    CP C
    JR NC, .chk_p2
    ; HIT P1 PADDLE!
    LD A, 25
    LD (BALL_X), A
    LD A, 2
    LD (BALL_VX), A
    LD A, (P1_Y)
    CALL APPLY_PADDLE_SPIN
    CALL BUMP_RALLY
    LD A, 2
    CALL PLAY_SFX
    RET

.chk_p2:
    ; Right Paddle X=[230..236] (ball moving right: BALL_VX > 0)
    LD A, (BALL_VX)
    BIT 7, A
    JR NZ, .chk_miss
    LD A, (BALL_X)
    CP 225
    JR C, .chk_miss
    CP 237
    JP NC, .score_p1
    LD A, (P2_Y)
    LD B, A
    LD A, (BALL_Y)
    ADD A, 5
    CP B
    JR C, .chk_miss
    LD A, B
    ADD A, 32
    LD C, A
    LD A, (BALL_Y)
    CP C
    JR NC, .chk_miss
    ; HIT P2 PADDLE!
    LD A, 224
    LD (BALL_X), A
    LD A, $FE               ; -2
    LD (BALL_VX), A
    LD A, (P2_Y)
    CALL APPLY_PADDLE_SPIN
    CALL BUMP_RALLY
    LD A, 2
    CALL PLAY_SFX
    RET

.chk_miss:
    LD A, (BALL_X)
    CP 8
    JP C, .score_p2
    CP 244
    RET C

.score_p1:
    LD HL, P1_SCR
    INC (HL)
    LD A, 1
    LD (SERVE_DIR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (P1_SCR)
    CP 11
    JP C, RESET_SERVE
    LD A, 3
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

.score_p2:
    LD HL, P2_SCR
    INC (HL)
    XOR A
    LD (SERVE_DIR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (P2_SCR)
    CP 11
    JP C, RESET_SERVE
    LD A, 3
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; Dynamic bounce angle based on strike offset = (BALL_Y + 3) - paddle_Y (0..32) -> BALL_VY in {-3,-2,-1,+1,+2,+3}
APPLY_PADDLE_SPIN:
    LD B, A
    LD A, (BALL_Y)
    ADD A, 3
    SUB B
    JR C, .sp_top
    CP 6
    JR C, .sp_top
    CP 12
    JR C, .sp_u2
    CP 16
    JR C, .sp_u1
    CP 20
    JR C, .sp_d1
    CP 26
    JR C, .sp_d2
    LD A, 3
    LD (BALL_VY), A
    RET
.sp_top:
    LD A, $FD               ; -3
    LD (BALL_VY), A
    RET
.sp_u2:
    LD A, $FE               ; -2
    LD (BALL_VY), A
    RET
.sp_u1:
    LD A, $FF               ; -1
    LD (BALL_VY), A
    RET
.sp_d1:
    LD A, 1
    LD (BALL_VY), A
    RET
.sp_d2:
    LD A, 2
    LD (BALL_VY), A
    RET

BUMP_RALLY:
    LD HL, RALLY_CNT
    INC (HL)
    LD A, (HL)
    CP 4
    JR C, .br0
    CP 10
    JR C, .br1
    LD A, 2
    LD (BALL_SPD), A
    RET
.br1:
    LD A, 1
    LD (BALL_SPD), A
    RET
.br0:
    XOR A
    LD (BALL_SPD), A
    RET

; ============================================================================
; COURT & GIANT RETRO 3x5 SCOREBOARD RENDERER
; ============================================================================
RENDER_COURT_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Top Wall (row 1) & Bottom Wall (row 22)
    LD HL, RAM_PNT + 1*32
    LD B, 32
.tw:
    LD (HL), 1
    INC HL
    DJNZ .tw
    LD HL, RAM_PNT + 22*32
    LD B, 32
.bw:
    LD (HL), 2
    INC HL
    DJNZ .bw

    ; Dashed Center Net (col 15, rows 2..21)
    LD HL, RAM_PNT + 2*32 + 15
    LD DE, 32
    LD B, 20
.nt:
    LD (HL), 3
    ADD HL, DE
    DJNZ .nt

    ; Top Minimal Header (row 0)
    LD HL, STR_P1
    LD B, 2
    LD C, 0
    LD D, 0
    CALL PNT_STR
    LD A, (G_OPT)
    CP 3
    LD HL, STR_CPU
    JR NZ, .rc_p2
    LD HL, STR_P2
.rc_p2:
    LD B, 26
    LD C, 0
    LD D, 0
    CALL PNT_STR
    LD HL, STR_HDR
    LD B, 10
    LD C, 0
    LD D, 96
    CALL PNT_STR

    ; Giant 3x5 Atari-style Score Digits! P1 at cols 6..12, P2 at cols 19..25 (rows 3..7)
    LD A, (P1_SCR)
    LD B, 7
    CALL DRAW_BIG_SCORE2
    LD A, (P2_SCR)
    LD B, 19
    CALL DRAW_BIG_SCORE2

    ; Mode overlays (TITLE or MATCH OVER)
    LD A, (G_MODE)
    OR A
    JR Z, .rc_ttl
    CP 3
    RET NZ
    ; Match Over Banner
    LD A, (P1_SCR)
    CP 11
    LD HL, STR_WIN_P1
    JR NC, .rc_wo
    LD HL, STR_WIN_P2
.rc_wo:
    LD B, 9
    LD C, 12
    LD D, 160               ; Amber!
    CALL PNT_STR
    LD HL, STR_REMATCH
    LD B, 6
    LD C, 15
    LD D, 96
    CALL PNT_STR
    RET

.rc_ttl:
    LD HL, STR_TITLE
    LD B, 10
    LD C, 10
    LD D, 96
    CALL PNT_STR
    ; Selected Mode
    LD A, (G_OPT)
    OR A
    LD HL, STR_OPT0
    JR Z, .ro_p
    CP 1
    LD HL, STR_OPT1
    JR Z, .ro_p
    CP 2
    LD HL, STR_OPT2
    JR Z, .ro_p
    LD HL, STR_OPT3
.ro_p:
    LD B, 8
    LD C, 13
    LD D, 160               ; Amber highlight!
    CALL PNT_STR
    LD HL, STR_START
    LD B, 6
    LD C, 16
    LD D, 96
    CALL PNT_STR
    LD HL, STR_CTRL
    LD B, 4
    LD C, 23
    LD D, 0
    CALL PNT_STR
    RET

; Draw 2-digit big 3x5 score A (0..11) starting at col B, row 3
DRAW_BIG_SCORE2:
    PUSH AF
    PUSH BC
    CP 10
    JR C, .bs_u
    ; Draw '1' at col B, then (A-10) at col B+4
    LD A, 1
    CALL DRAW_BIG_DIGIT
    POP BC
    POP AF
    SUB 10
    LD E, A
    LD A, B
    ADD A, 4
    LD B, A
    LD A, E
    CALL DRAW_BIG_DIGIT
    RET
.bs_u:
    POP BC
    POP AF
    LD E, A
    LD A, B
    ADD A, 2
    LD B, A
    LD A, E
    CALL DRAW_BIG_DIGIT
    RET

; Draw 1 big 3x5 digit A (0..9) at col B, row 3 (using tile 4 White or 5 Amber on match point!)
DRAW_BIG_DIGIT:
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E                ; *5 bytes per digit
    LD E, A
    LD D, 0
    LD HL, BIG_DIGIT_TBL
    ADD HL, DE
    LD D, 5                 ; 5 rows (rows 3..7)
    LD C, 3
.bd_r:
    PUSH HL
    PUSH BC
    PUSH DE
    LD A, (HL)              ; 3-bit row mask (bits 2,1,0)
    PUSH AF
    ; PNT addr = RAM_PNT + C*32 + B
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
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    BIT 2, A
    JR Z, .bd1
    LD (HL), 4
.bd1:
    INC HL
    BIT 1, A
    JR Z, .bd2
    LD (HL), 4
.bd2:
    INC HL
    BIT 0, A
    JR Z, .bd3
    LD (HL), 4
.bd3:
    POP DE
    POP BC
    POP HL
    INC HL
    INC C
    DEC D
    JR NZ, .bd_r
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; P1 Paddle (2 stacked 16x16 sprites = 6x32px, x=16, White $0F)
    LD A, (P1_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, 16
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

    LD A, (P1_Y)
    ADD A, 15
    OUT (VDP_DATA), A
    LD A, 16
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

    ; P2 Paddle (x=232, White $0F)
    LD A, (P2_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, 232
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

    LD A, (P2_Y)
    ADD A, 15
    OUT (VDP_DATA), A
    LD A, 232
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

    ; Ball (pat 4 -> sprite #1 in 16x16 mode, Amber on rally speed>=2 else Crisp White!)
    LD A, (BALL_Y)
    SUB 6
    OUT (VDP_DATA), A
    LD A, (BALL_X)
    SUB 5
    OUT (VDP_DATA), A
    LD A, 4
    OUT (VDP_DATA), A
    LD A, (BALL_SPD)
    CP 2
    LD A, 15
    JR C, .bc
    LD A, 11                ; Amber glow at max rally speed!
.bc:
    OUT (VDP_DATA), A

    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    LD HL, K_U1
    LD DE, K_U1 + 1
    LD BC, 7
    LD (HL), 0
    LDIR

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r81
    LD A, 1
    LD (K_A), A
.r81:
    BIT 4, B
    JR NZ, .r82
    LD A, 1
    LD (K_L), A
.r82:
    BIT 5, B
    JR NZ, .r83
    LD A, 1
    LD (K_U2), A
    LD A, (G_OPT)
    CP 3
    JR Z, .r83
    LD A, 1
    LD (K_U1), A
.r83:
    BIT 6, B
    JR NZ, .r84
    LD A, 1
    LD (K_D2), A
    LD A, (G_OPT)
    CP 3
    JR Z, .r84
    LD A, 1
    LD (K_D1), A
.r84:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    ; Row 5: b0=S, b4=W, b7=Z
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 4, B
    JR NZ, .r51
    LD A, 1
    LD (K_U1), A
.r51:
    BIT 0, B
    JR NZ, .r52
    LD A, 1
    LD (K_D1), A
.r52:
    BIT 7, B
    JR NZ, .r7
    LD A, 1
    LD (K_A), A
.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (K_ESC), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.ju: LD A, 1
     LD (K_U1), A
     JR .jt
.jd: LD A, 1
     LD (K_D1), A
     JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 3
    LD A, 14
    JR Z, .st
    LD A, 4
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .s1               ; Wall blip (low tone)
    CP 2
    JR Z, .s2               ; Paddle hit (classic high Pong beep!)
    ; Score buzz (low long tone)
    LD A, 0
    LD E, $FE
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s1:
    LD A, 0
    LD E, $AA
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s2:
    LD A, 0
    LD E, $55
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.soff:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

BIG_DIGIT_TBL:
    DB 7,5,5,5,7            ; 0
    DB 2,2,2,2,2            ; 1
    DB 7,1,7,4,7            ; 2
    DB 7,1,7,1,7            ; 3
    DB 5,5,7,1,1            ; 4
    DB 7,4,7,1,7            ; 5
    DB 7,4,7,5,7            ; 6
    DB 7,1,1,1,1            ; 7
    DB 7,5,7,5,7            ; 8
    DB 7,5,7,1,7            ; 9

STR_P1:         DB "P1", 0
STR_P2:         DB "P2", 0
STR_CPU:        DB "CPU", 0
STR_HDR:        DB "CLASSIC PONG", 0
STR_TITLE:      DB "FIRST TO 11!", 0
STR_OPT0:       DB "< 1P VS CPU EASY >", 0
STR_OPT1:       DB "< 1P VS CPU NORM >", 0
STR_OPT2:       DB "< 1P VS CPU PRO  >", 0
STR_OPT3:       DB "< 2P LOCAL MATCH >", 0
STR_START:      DB "PRESS [SPACE / Z]", 0
STR_CTRL:       DB "P1:W/S  P2:UP/DN  ESC:MENU", 0
STR_WIN_P1:     DB "PLAYER 1 WINS!!", 0
STR_WIN_P2:     DB "PLAYER 2 WINS!!", 0
STR_REMATCH:    DB "PRESS [SPACE] REMATCH", 0
""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/arcade4_assets/pong_pgt.bin"
DATA_PCT:
    INCBIN "build/arcade4_assets/pong_pct.bin"
DATA_SGT:
    INCBIN "build/arcade4_assets/pong_sgt.bin"
"""


# ============================================================================
# 2) CLASSIC BREAKOUT (build/pj06_breakout.rom)
# ============================================================================
def make_breakout_z80():
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000       ; 768B
RAM_BRICKS  EQU $C300       ; 84B (14 cols x 6 rows; 0=empty, 1..6=color tier, 7=steel 2-hit, 8=cracked steel)

V_FRAME     EQU $C400
G_MODE      EQU $C402       ; 0=TITLE, 1=SERVE, 2=PLAY, 3=CLEAR, 4=GAMEOVER
G_STAGE     EQU $C403       ; 0..2 (3 stages looping)
G_LIVES     EQU $C404
G_SCORE     EQU $C406       ; 2B
G_HISCORE   EQU $C408       ; 2B
G_BRK_LEFT  EQU $C40A
G_COMBO     EQU $C40B
PAD_X       EQU $C40C       ; 16..208 (32px wide paddle!)
BALL_X      EQU $C40D       ; 16..235
BALL_Y      EQU $C40E       ; 24..188
BALL_VX     EQU $C40F       ; signed (-3..+3)
BALL_VY     EQU $C410       ; signed (-3..+3)
G_DIRTY     EQU $C411
SFX_TMR     EQU $C412
SFX_TYPE    EQU $C413
SFX_NOTE    EQU $C414

K_L         EQU $C420
K_R         EQU $C421
K_A         EQU $C422
K_ESC       EQU $C423
OLD_A       EQU $C424
OLD_ESC     EQU $C425
OLD_BX      EQU $C428
OLD_BY      EQU $C429
HIT_DONE    EQU $C42A
NUM_STR     EQU $C430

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites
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

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $38
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_BRK_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.nd:
    CALL READ_INPUTS
    LD A, (K_ESC)
    LD HL, OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .dp
    CALL ENTER_TITLE
    JR .sn
.dp:
    LD A, (G_MODE)
    OR A
    JR Z, .mt
    CP 1
    JR Z, .ms
    CP 2
    JR Z, .mp
    CALL END_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.ms:
    CALL SERVE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    CALL LOAD_STAGE
    LD A, 112
    LD (PAD_X), A
    LD A, 125
    LD (BALL_X), A
    LD A, 166
    LD (BALL_Y), A
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    XOR A
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    CALL LOAD_STAGE
    CALL RESET_BALL
    RET

LOAD_STAGE:
    LD A, (G_STAGE)
    LD B, A
    ; Stage index mod 3
.ls_m:
    CP 3
    JR C, .ls_ok
    SUB 3
    JR .ls_m
.ls_ok:
    LD L, A
    LD H, 0
    ; *84 = *64 + *16 + *4
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    LD D, H
    LD E, L                 ; DE = *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    PUSH HL
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    POP BC
    ADD HL, BC              ; *80
    ADD HL, DE              ; *84
    LD DE, STAGE_DATA
    ADD HL, DE
    LD DE, RAM_BRICKS
    LD BC, 84
    LDIR

    ; Count active bricks
    LD HL, RAM_BRICKS
    LD B, 84
    LD C, 0
.ls_cnt:
    LD A, (HL)
    OR A
    JR Z, .ls_n
    INC C
.ls_n:
    INC HL
    DJNZ .ls_cnt
    LD A, C
    LD (G_BRK_LEFT), A
    LD A, 1
    LD (G_DIRTY), A
    RET

RESET_BALL:
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    XOR A
    LD (G_COMBO), A
    LD A, 112
    LD (PAD_X), A
    LD A, 125
    LD (BALL_X), A
    LD A, 166
    LD (BALL_Y), A
    LD A, 2
    LD (BALL_VX), A
    LD A, $FE               ; -2
    LD (BALL_VY), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 2
    CALL PLAY_SFX
    CALL START_GAME
    RET

END_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (G_MODE)
    CP 3
    JR Z, .eu_nx
    CALL START_GAME
    RET
.eu_nx:
    LD HL, G_STAGE
    INC (HL)
    CALL LOAD_STAGE
    CALL RESET_BALL
    RET

MOVE_PADDLE:
    LD A, (K_L)
    OR A
    JR Z, .mpr
    LD A, (PAD_X)
    CP 19
    RET C
    SUB 3
    LD (PAD_X), A
    RET
.mpr:
    LD A, (K_R)
    OR A
    RET Z
    LD A, (PAD_X)
    CP 205
    RET NC
    ADD A, 3
    LD (PAD_X), A
    RET

SERVE_UPDATE:
    CALL MOVE_PADDLE
    LD A, (PAD_X)
    ADD A, 13
    LD (BALL_X), A
    LD A, 166
    LD (BALL_Y), A
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    RET

PLAY_UPDATE:
    CALL MOVE_PADDLE
    XOR A
    LD (HIT_DONE), A

    ; --- PHASE 1: X-AXIS SWEEP (Prevents tunneling & row-wiping along horizontal seams!) ---
    LD A, (BALL_X)
    LD (OLD_BX), A
    LD B, A
    LD A, (BALL_VX)
    ADD A, B
    LD (BALL_X), A
    CP 16
    JR NC, .chk_rw
    LD A, 16
    LD (BALL_X), A
    LD A, (BALL_VX)
    NEG
    LD (BALL_VX), A
    LD A, 1
    CALL PLAY_SFX
    JR .phase_y
.chk_rw:
    CP 235
    JR C, .chk_bx
    LD A, 234
    LD (BALL_X), A
    LD A, (BALL_VX)
    NEG
    LD (BALL_VX), A
    LD A, 1
    CALL PLAY_SFX
    JR .phase_y

.chk_bx:
    ; Probe leading horizontal edge (BALL_X+4 if VX>=0, else BALL_X) at BOTH top (BALL_Y) & bottom (BALL_Y+4)
    LD A, (BALL_VX)
    BIT 7, A
    LD A, (BALL_X)
    JR NZ, .bx_l
    ADD A, 4
.bx_l:
    LD B, A
    LD A, (BALL_Y)
    LD C, A
    PUSH BC
    CALL PROBE_BRICK_BC
    POP BC
    OR A
    JR NZ, .bx_hit
    LD A, C
    ADD A, 4
    LD C, A
    CALL PROBE_BRICK_BC
    OR A
    JR Z, .phase_y
.bx_hit:
    ; Undo X step so ball is NEVER embedded inside brick, flip ONLY VX!
    LD A, (OLD_BX)
    LD (BALL_X), A
    LD A, (BALL_VX)
    NEG
    LD (BALL_VX), A
    LD A, 1
    LD (HIT_DONE), A
    CALL APPLY_BRICK_HIT

    ; --- PHASE 2: Y-AXIS SWEEP ---
.phase_y:
    LD A, (BALL_Y)
    LD (OLD_BY), A
    LD B, A
    LD A, (BALL_VY)
    ADD A, B
    LD (BALL_Y), A
    CP 24
    JR NC, .chk_by
    LD A, 24
    LD (BALL_Y), A
    LD A, (BALL_VY)
    NEG
    LD (BALL_VY), A
    LD A, 1
    CALL PLAY_SFX
    JP BRK_CHK_PAD

.chk_by:
    ; Always probe Y leading edge so the ball NEVER embeds inside a brick (even if X hit on same frame!)
    LD A, (BALL_VY)
    BIT 7, A
    LD A, (BALL_Y)
    JR NZ, .by_u
    ADD A, 4
.by_u:
    LD C, A
    LD A, (BALL_X)
    LD B, A
    PUSH BC
    CALL PROBE_BRICK_BC
    POP BC
    OR A
    JR NZ, .by_hit
    LD A, B
    ADD A, 4
    LD B, A
    CALL PROBE_BRICK_BC
    OR A
    JP Z, BRK_CHK_PAD
.by_hit:
    ; Undo Y step so ball cleanly rebounds OUTSIDE brick row (eliminates row-seam wiping & vertical drilling!)
    LD B, A                 ; preserve brick_type across HIT_DONE check
    LD A, (OLD_BY)
    LD (BALL_Y), A
    LD A, (BALL_VY)
    NEG
    LD (BALL_VY), A
    LD A, (HIT_DONE)
    OR A
    RET NZ                  ; Already broke 1 brick on X this frame -> pure corner bounce!
    LD A, B
    CALL APPLY_BRICK_HIT
    RET

; Probe pixel (B=x, C=y) against 14x6 brick grid (X=16..239, Y=40..87).
; Returns A=brick_type (1..8) and HL=RAM_BRICKS ptr if hit, else A=0.
PROBE_BRICK_BC:
    LD A, C
    CP 40
    JR C, .pb_no
    CP 88
    JR NC, .pb_no
    SUB 40
    SRL A
    SRL A
    SRL A                   ; row 0..5
    LD D, A
    LD A, B
    SUB 16
    JR C, .pb_no
    SRL A
    SRL A
    SRL A
    SRL A                   ; col 0..13
    CP 14
    JR NC, .pb_no
    LD B, A
    ; idx = D*14 + B
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB E
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RAM_BRICKS
    ADD HL, DE
    LD A, (HL)
    RET
.pb_no:
    XOR A
    RET

; Break or crack brick at HL (type in A = 1..8)
APPLY_BRICK_HIT:
    LD B, A
    CP 7                    ; Steel 2-hit brick?
    JR NZ, .ab_kill
    LD (HL), 8              ; Crack it!
    LD A, 1
    LD (G_DIRTY), A
    LD A, 1
    CALL PLAY_SFX
    RET
.ab_kill:
    LD (HL), 0
    LD A, 1
    LD (G_DIRTY), A
    LD A, B
    CP 7
    JR C, .ab_sc
    LD A, 2                 ; Steel worth 50pt!
.ab_sc:
    LD B, A
    LD A, 7
    SUB B
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, (G_SCORE)
    ADD HL, DE
    LD (G_SCORE), HL
    LD DE, (G_HISCORE)
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR C, .ab_nh
    LD (G_HISCORE), HL
.ab_nh:
    LD HL, G_COMBO
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD HL, G_BRK_LEFT
    DEC (HL)
    RET NZ
    LD A, 3
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

BRK_CHK_PAD:
    ; Paddle sits at Y = 172..177, X = [PAD_X .. PAD_X+31]
    LD A, (BALL_VY)
    BIT 7, A
    JP NZ, .chk_drop        ; Only bounce when falling downward
    LD A, (BALL_Y)
    CP 167
    JP C, .chk_drop
    CP 177
    JP NC, .chk_drop
    LD A, (PAD_X)
    LD B, A
    LD A, (BALL_X)
    ADD A, 4
    CP B
    JP C, .chk_drop
    LD A, B
    ADD A, 32
    LD C, A
    LD A, (BALL_X)
    CP C
    JP NC, .chk_drop
    ; BOUNCE OFF PADDLE with 8-zone angle deflection!
    LD A, 167
    LD (BALL_Y), A
    XOR A
    LD (G_COMBO), A
    LD A, (BALL_X)
    ADD A, 2
    SUB B                   ; 0..32
    CP 6
    JR C, .pa_l3
    CP 12
    JR C, .pa_l2
    CP 16
    JR C, .pa_l1
    CP 20
    JR C, .pa_r1
    CP 26
    JR C, .pa_r2
    LD A, 3
    LD (BALL_VX), A
    LD A, $FE
    LD (BALL_VY), A
    JR .pa_sfx
.pa_l3:
    LD A, $FD               ; -3
    LD (BALL_VX), A
    LD A, $FE
    LD (BALL_VY), A
    JR .pa_sfx
.pa_l2:
    LD A, $FE               ; -2
    LD (BALL_VX), A
    LD A, $FE
    LD (BALL_VY), A
    JR .pa_sfx
.pa_l1:
    LD A, $FF               ; -1
    LD (BALL_VX), A
    LD A, $FD               ; -3 (steep)
    LD (BALL_VY), A
    JR .pa_sfx
.pa_r1:
    LD A, 1
    LD (BALL_VX), A
    LD A, $FD
    LD (BALL_VY), A
    JR .pa_sfx
.pa_r2:
    LD A, 2
    LD (BALL_VX), A
    LD A, $FE
    LD (BALL_VY), A
.pa_sfx:
    LD A, 2
    CALL PLAY_SFX
    RET

.chk_drop:
    LD A, (BALL_Y)
    CP 186
    RET C
    ; Lost Ball!
    LD A, 5
    CALL PLAY_SFX
    LD HL, G_LIVES
    DEC (HL)
    JR Z, .go_over
    CALL RESET_BALL
    RET
.go_over:
    LD A, 4
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

RENDER_BRK_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Top HUD Rows 0..1
    LD HL, STR_1UP
    LD B, 2
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 2
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HI
    LD B, 12
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_HISCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 12
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_STG
    LD B, 21
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_STAGE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 23
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_BALL
    LD B, 26
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_LIVES)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 1
    LD D, 0
    CALL PNT_STR

    ; Architectural Arcade Court Frame (row 2 top, cols 1 & 30 sides)
    LD HL, RAM_PNT + 2*32 + 1
    LD (HL), 3
    INC HL
    LD B, 28
.bf_t:
    LD (HL), 1
    INC HL
    DJNZ .bf_t
    LD (HL), 4

    LD D, 3
.bf_s:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT + 1
    ADD HL, BC
    LD (HL), 2
    LD BC, 29
    ADD HL, BC
    LD (HL), 2
    INC D
    LD A, D
    CP 24
    JR C, .bf_s

    ; Stamp 14x6 Bricks (screen rows 5..10, cols 2..29)
    LD HL, RAM_BRICKS
    LD C, 5                 ; screen row 5..10
.br_y:
    PUSH BC
    LD E, 2                 ; screen col 2..28
    LD B, 14
.br_x:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .br_sk
    DEC A                   ; 0..7
    ADD A, A
    ADD A, 8                ; tile_id = 8 + (type-1)*2
    PUSH HL
    PUSH BC
    PUSH DE
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    POP DE
    POP BC
    POP HL
.br_sk:
    INC E
    INC E
    DJNZ .br_x
    POP BC
    INC C
    LD A, C
    CP 11
    JR C, .br_y

    ; State Banners
    LD A, (G_MODE)
    OR A
    JR Z, .bm_ttl
    CP 1
    JR Z, .bm_srv
    CP 3
    JR Z, .bm_clr
    CP 4
    JR Z, .bm_ovr
    RET
.bm_ttl:
    LD HL, STR_BTITLE
    LD B, 8
    LD C, 14
    LD D, 0
    CALL PNT_STR
    LD HL, STR_BSTART
    LD B, 7
    LD C, 16
    LD D, 96
    CALL PNT_STR
    RET
.bm_srv:
    LD HL, STR_LAUNCH
    LD B, 8
    LD C, 15
    LD D, 96
    CALL PNT_STR
    RET
.bm_clr:
    LD HL, STR_CLEAR
    LD B, 10
    LD C, 14
    LD D, 0
    CALL PNT_STR
    LD HL, STR_NEXT
    LD B, 7
    LD C, 16
    LD D, 96
    CALL PNT_STR
    RET
.bm_ovr:
    LD HL, STR_OVER
    LD B, 11
    LD C, 14
    LD D, 0
    CALL PNT_STR
    LD HL, STR_RETRY
    LD B, 7
    LD C, 16
    LD D, 96
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; Paddle Left (16x6, White $0F)
    LD A, 171
    OUT (VDP_DATA), A
    LD A, (PAD_X)
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A
    ; Paddle Right (16x6, White $0F)
    LD A, 171
    OUT (VDP_DATA), A
    LD A, (PAD_X)
    ADD A, 16
    OUT (VDP_DATA), A
    LD A, 4
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A
    ; Paddle Center Amber Bumper
    LD A, 171
    OUT (VDP_DATA), A
    LD A, (PAD_X)
    ADD A, 8
    OUT (VDP_DATA), A
    LD A, 8
    OUT (VDP_DATA), A
    LD A, 11
    OUT (VDP_DATA), A
    ; Ball (pat 12 = sprite #3, Crisp White $0F)
    LD A, (BALL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (BALL_X)
    OUT (VDP_DATA), A
    LD A, 12
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    XOR A
    LD (K_L), A
    LD (K_R), A
    LD (K_A), A
    LD (K_ESC), A
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
.r1:
    BIT 4, B
    JR NZ, .r2
    LD A, 1
    LD (K_L), A
.r2:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r7
    LD A, 1
    LD (K_A), A
.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (K_ESC), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 18
    JR Z, .st
    CP 5
    LD A, 14
    JR Z, .st
    LD A, 5
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 3
    JR Z, .s3               ; Brick break (rising combo chime!)
    CP 4
    JR Z, .s4               ; Stage clear fanfare
    CP 5
    JR Z, .s5               ; Lost ball drop
    CP 2
    JR Z, .s2               ; Paddle bounce
    ; Wall/Steel clink
    LD A, 0
    LD E, $70
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s2:
    LD A, 0
    LD E, $98
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, (G_COMBO)
    AND 7
    ADD A, A
    ADD A, A
    LD B, A
    LD A, $68
    SUB B
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s4:
    LD A, C
    ADD A, $20
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s5:
    LD A, 14
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $90
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.so:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

FMT_DEC4:
    LD IX, NUM_STR
    LD DE, 1000
    CALL .fd
    LD DE, 100
    CALL .fd
    LD DE, 10
    CALL .fd
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    RET
.fd:
    LD B, '0'
.fl:
    OR A
    SBC HL, DE
    JR C, .fo
    INC B
    JR .fl
.fo:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

; 3 Handcrafted 14x6 Breakout Stages (0=empty, 1=Red..6=White, 7=Steel 2-hit)
STAGE_DATA:
    ; Stage 1: Classic Rainbow Wall
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 3,3,3,3,3,3,3,3,3,3,3,3,3,3
    DB 4,4,4,4,4,4,4,4,4,4,4,4,4,4
    DB 5,5,5,5,5,5,5,5,5,5,5,5,5,5
    DB 6,6,6,6,6,6,6,6,6,6,6,6,6,6
    ; Stage 2: Steel Fortress Gate
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1
    DB 2,0,2,2,2,2,2,2,2,2,2,2,0,2
    DB 3,0,3,3,3,3,3,3,3,3,3,3,0,3
    DB 4,0,4,4,4,0,0,0,0,4,4,4,0,4
    DB 5,0,5,5,5,5,5,5,5,5,5,5,0,5
    DB 7,7,7,0,0,7,7,7,7,0,0,7,7,7
    ; Stage 3: Diamond Vault
    DB 0,0,0,0,1,1,1,1,1,1,0,0,0,0
    DB 0,0,2,2,2,7,7,7,7,2,2,2,0,0
    DB 0,3,3,3,3,3,3,3,3,3,3,3,3,0
    DB 4,4,4,7,4,4,4,4,4,4,7,4,4,4
    DB 0,5,5,5,5,5,5,5,5,5,5,5,5,0
    DB 0,0,6,6,6,6,6,6,6,6,6,6,0,0

STR_1UP:        DB "1UP", 0
STR_HI:         DB "HIGH", 0
STR_STG:        DB "STG", 0
STR_BALL:       DB "BALL", 0
STR_BTITLE:     DB "CLASSIC BREAKOUT", 0
STR_BSTART:     DB "PRESS [SPACE / Z]", 0
STR_LAUNCH:     DB "[SPACE] LAUNCH!!", 0
STR_CLEAR:      DB "STAGE CLEAR!", 0
STR_NEXT:       DB "PRESS [SPACE] NEXT", 0
STR_OVER:       DB "GAME OVER", 0
STR_RETRY:      DB "PRESS [SPACE] RETRY", 0
""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/arcade4_assets/brk_pgt.bin"
DATA_PCT:
    INCBIN "build/arcade4_assets/brk_pct.bin"
DATA_SGT:
    INCBIN "build/arcade4_assets/brk_sgt.bin"
"""


def build_both():
    for name, fn in [("pj06_pong", make_pong_z80), ("pj06_breakout", make_breakout_z80)]:
        src = fn()
        with open(os.path.join(BASE_DIR, "build", f"{name}.asm"), "w") as f:
            f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        with open(os.path.join(BASE_DIR, "build", f"{name}.rom"), "wb") as f:
            f.write(rom)
        c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
        d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
        tot = c_end + d_end
        print(f"Built {name}.rom: 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_both()
