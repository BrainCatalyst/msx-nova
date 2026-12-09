#!/usr/bin/env python3
"""
PJ06 SOKOBAN 16x16 COMPLETE EDITION (build/pj06_sokoban.rom)
MSX1 SCREEN 2 (256x192, Full 16x11 Playfield at 16x16px + Bottom 2-Row Slim-Font HUD, 32KB Flat ROM)

Features:
  - ALL 68 Solver-Verified Curated Stages from 42_soko (NOVICE / NORMAL / TRICKY / EXPERT / MASTER)
  - Zero-Color-Clash 16x16 Industrial Warehouse Tiles (Void, Brick Wall, Wood Floor, Glowing Goal,
    Reinforced Crate, Emerald Locked-On-Goal Crate) + 2-Layer 16x16 4-Way Worker Sprite (max_spr=2)
  - Interactive Title / Stage & Tier Select Screen ([L/R] Stage 01..68, [U/D] Difficulty Tier, [Z] Start)
  - 512-Step Deep Undo Stack ([Z/SPACE/U]), Instant Retry ([X/R]), Quick Stage Switch ([Q/E]), [ESC] Title
  - Live Optimal PAR Push Tracking, Per-Stage Clear & PAR Records in RAM
  - Cheerful 2-Channel Warehouse PSG BGM ([M] toggle) + Dedicated Ch.C SFX
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler


def make_sokoban_z80():
    return r"""; PJ06 SOKOBAN 16x16 COMPLETE EDITION (68 Curated Stages, 512-Step Undo, 2ch BGM, 0 Color Clash)
; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_HUD_P  EQU $1600       ; Bank 2 tiles 192..255 (rows 22..23 = 512B)
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_HUD_C  EQU $3600       ; Bank 2 PCT tiles 192..255 (512B)
VRAM_SGT    EQU $3800

; --- RAM ($C000-$DFFF) ---
RAM_HUD_PGT EQU $C000       ; 512B (Row 22: $C000..$C0FF, Row 23: $C100..$C1FF)
RAM_PNT_BUF EQU $C400       ; 768B full 32x24 PNT buffer
RAM_BOARD   EQU $D000       ; 176B (16x11 unpacked board: bit4=BOX, low3=0 void/1 wall/2 floor/3 goal)
RAM_UNDO    EQU $D200       ; 512B (512-step undo stack: bit7=pushed, bits0..1=dir)
RAM_CLEARED EQU $D400       ; 68B per-stage flags (bit0=cleared, bit1=PAR achieved)

; --- Variables ($DD00-$DD60) ---
V_FRAME     EQU $DD00
V_KEY_L     EQU $DD02
V_KEY_R     EQU $DD03
V_KEY_U     EQU $DD04
V_KEY_D     EQU $DD05
V_KEY_A     EQU $DD06       ; Z / SPACE / U (Start / Undo / Next)
V_KEY_B     EQU $DD07       ; X / R (Retry)
V_KEY_Q     EQU $DD08       ; Q (Prev stage)
V_KEY_E     EQU $DD09       ; E (Next stage)
V_KEY_M     EQU $DD0A       ; M (BGM toggle)
V_KEY_ESC   EQU $DD0B       ; ESC (Title)

V_OLD_L     EQU $DD0C
V_OLD_R     EQU $DD0D
V_OLD_U     EQU $DD0E
V_OLD_D     EQU $DD0F
V_OLD_A     EQU $DD10
V_OLD_B     EQU $DD11
V_OLD_Q     EQU $DD12
V_OLD_E     EQU $DD13
V_OLD_M     EQU $DD14
V_OLD_ESC   EQU $DD15
V_DAS_L     EQU $DD16
V_DAS_R     EQU $DD17
V_DAS_U     EQU $DD18
V_DAS_D     EQU $DD19

G_MODE      EQU $DD20       ; 0=TITLE, 1=PLAY, 2=STAGE_CLEAR
G_STAGE     EQU $DD21       ; 0..67
STG_W       EQU $DD22
STG_H       EQU $DD23
STG_PAR     EQU $DD24
STG_TIER    EQU $DD25
STG_OX      EQU $DD26       ; (16 - W) / 2
STG_OY      EQU $DD27       ; (11 - H) / 2
PL_X        EQU $DD28       ; 0..STG_W-1
PL_Y        EQU $DD29       ; 0..STG_H-1
PL_DIR      EQU $DD2A       ; 0=DOWN, 1=UP, 2=LEFT, 3=RIGHT
G_STEPS     EQU $DD2C       ; 2B
G_PUSHES    EQU $DD2E       ; 2B
G_BOX_OK    EQU $DD30
G_BOX_TOT   EQU $DD31
UNDO_SP     EQU $DD32       ; 2B (0..512)
G_CLR_CNT   EQU $DD34       ; Total stages cleared (0..68)
G_BGM_ON    EQU $DD35       ; 1=ON, 0=OFF
G_DIRTY     EQU $DD36       ; 1=rebuild & blit PNT
HUD_DIRTY   EQU $DD37       ; 1=redraw & upload 2-row HUD
SFX_TMR     EQU $DD38
SFX_TYPE    EQU $DD39
BGM_TMR     EQU $DD3A
BGM_STEP    EQU $DD3B

TMP_0       EQU $DE00
TMP_1       EQU $DE01
TMP_2       EQU $DE02
TMP_3       EQU $DE03
TMP_4       EQU $DE04
TMP_5       EQU $DE05
TMP_6       EQU $DE06
NUM_STR     EQU $DE10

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
    LD B, $E2               ; SCREEN 2, Display ON, 16x16 Hardware Sprites!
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

    ; Load Playfield PGT/PCT (tiles 0..127 = 1024B) into ALL 3 BANKS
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

    ; Load 16x16 2-Layer Worker Sprites (256B -> VRAM_SGT)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Cold boot RAM init
    LD HL, RAM_CLEARED
    LD DE, RAM_CLEARED + 1
    LD BC, 67
    LD (HL), 0
    LDIR
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $40
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_BGM_ON), A        ; BGM ON by default

    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    CALL SOKO_UPDATE_SAT
    LD HL, V_FRAME
    INC (HL)

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL SOKO_RENDER_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL SOKO_DRAW_HUD
.no_hud:

    CALL READ_INPUTS

    ; Global [M] BGM toggle
    LD A, (V_KEY_M)
    LD HL, V_OLD_M
    CALL EDGE_KEY
    OR A
    JR Z, .m_disp
    LD A, (G_BGM_ON)
    XOR 1
    LD (G_BGM_ON), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
.m_disp:
    LD A, (G_MODE)
    OR A
    JR Z, .st_title
    CP 1
    JR Z, .st_play
    CALL CLEAR_UPDATE
    JR .st_snd
.st_title:
    CALL TITLE_UPDATE
    JR .st_snd
.st_play:
    CALL PLAY_UPDATE
.st_snd:
    CALL SOKO_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; STATE 0: INTERACTIVE TITLE & 68-STAGE SELECT (LIVE WAREHOUSE PREVIEW!)
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

TITLE_UPDATE:
    ; [L] Prev stage, [R] Next stage (wraps 0..67)
    LD A, (V_KEY_L)
    LD HL, V_OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .tu_r
    LD A, (G_STAGE)
    OR A
    JR NZ, .tu_l1
    LD A, 68
.tu_l1:
    DEC A
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.tu_r:
    LD A, (V_KEY_R)
    LD HL, V_OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .tu_u
    LD A, (G_STAGE)
    INC A
    CP 68
    JR C, .tu_r1
    XOR A
.tu_r1:
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.tu_u:
    ; [U] Prev Difficulty Tier
    LD A, (V_KEY_U)
    LD HL, V_OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .tu_d
    LD A, (STG_TIER)
    OR A
    JR NZ, .tu_u1
    LD A, 5
.tu_u1:
    DEC A
    LD E, A
    LD D, 0
    LD HL, TIER_START_TBL
    ADD HL, DE
    LD A, (HL)
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.tu_d:
    ; [D] Next Difficulty Tier
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .tu_go
    LD A, (STG_TIER)
    INC A
    CP 5
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD E, A
    LD D, 0
    LD HL, TIER_START_TBL
    ADD HL, DE
    LD A, (HL)
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.tu_go:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (G_MODE), A
    CALL SOKO_LOAD_STAGE
    LD A, 3
    CALL PLAY_SFX
    RET

; ============================================================================
; STATE 1: PLAY MODE (4-WAY MOVE + PUSH + 512-STEP UNDO + RETRY + STAGE JUMP)
; ============================================================================
PLAY_UPDATE:
    ; [ESC] Return to Title / Stage Select
    LD A, (V_KEY_ESC)
    LD HL, V_OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .pu_retry
    JP ENTER_TITLE

.pu_retry:
    ; [X / R] Instant Retry
    LD A, (V_KEY_B)
    LD HL, V_OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .pu_undo
    CALL SOKO_LOAD_STAGE
    LD A, 5
    CALL PLAY_SFX
    RET

.pu_undo:
    ; [Z / SPACE / U] Deep Undo (up to 512 moves!)
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .pu_q
    CALL SOKO_DO_UNDO
    RET

.pu_q:
    ; [Q] Prev Stage
    LD A, (V_KEY_Q)
    LD HL, V_OLD_Q
    CALL EDGE_KEY
    OR A
    JR Z, .pu_e
    LD A, (G_STAGE)
    OR A
    JR NZ, .pq1
    LD A, 68
.pq1:
    DEC A
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET

.pu_e:
    ; [E] Next Stage
    LD A, (V_KEY_E)
    LD HL, V_OLD_E
    CALL EDGE_KEY
    OR A
    JR Z, .pu_mv
    LD A, (G_STAGE)
    INC A
    CP 68
    JR C, .pe1
    XOR A
.pe1:
    LD (G_STAGE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET

.pu_mv:
    ; 4-way movement with crisp DAS (initial trigger + repeat every 6 frames after 10F)
    LD A, (V_KEY_D)
    OR A
    JR Z, .nd
    LD HL, V_DAS_D
    CALL DAS_TICK
    OR A
    JR Z, .chk_u
    LD A, 0                 ; DIR 0 = DOWN
    JP SOKO_TRY_MOVE
.nd:
    XOR A
    LD (V_DAS_D), A

.chk_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .nu
    LD HL, V_DAS_U
    CALL DAS_TICK
    OR A
    JR Z, .chk_l
    LD A, 1                 ; DIR 1 = UP
    JP SOKO_TRY_MOVE
.nu:
    XOR A
    LD (V_DAS_U), A

.chk_l:
    LD A, (V_KEY_L)
    OR A
    JR Z, .nl
    LD HL, V_DAS_L
    CALL DAS_TICK
    OR A
    JR Z, .chk_r
    LD A, 2                 ; DIR 2 = LEFT
    JP SOKO_TRY_MOVE
.nl:
    XOR A
    LD (V_DAS_L), A

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .nr
    LD HL, V_DAS_R
    CALL DAS_TICK
    OR A
    RET Z
    LD A, 3                 ; DIR 3 = RIGHT
    JP SOKO_TRY_MOVE
.nr:
    XOR A
    LD (V_DAS_R), A
    RET

DAS_TICK:
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .dt_yes
    CP 10
    JR C, .dt_no
    SUB 10
.dt_mod:
    CP 6
    JR C, .dt_m2
    SUB 6
    JR .dt_mod
.dt_m2:
    OR A
    JR Z, .dt_yes
.dt_no:
    XOR A
    RET
.dt_yes:
    LD A, 1
    RET

; ============================================================================
; STATE 2: STAGE CLEAR BANNER ([Z/SPACE] NEXT, [X/R] RETRY, [ESC] TITLE)
; ============================================================================
CLEAR_UPDATE:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .cu_r
    LD A, (G_STAGE)
    INC A
    CP 68
    JR C, .cu_nx
    XOR A
.cu_nx:
    LD (G_STAGE), A
    LD A, 1
    LD (G_MODE), A
    CALL SOKO_LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.cu_r:
    LD A, (V_KEY_B)
    LD HL, V_OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .cu_esc
    LD A, 1
    LD (G_MODE), A
    CALL SOKO_LOAD_STAGE
    LD A, 5
    CALL PLAY_SFX
    RET
.cu_esc:
    LD A, (V_KEY_ESC)
    LD HL, V_OLD_ESC
    CALL EDGE_KEY
    OR A
    RET Z
    JP ENTER_TITLE

; ============================================================================
; CORE SOKOBAN ENGINE: LOAD 68-STAGE DATA, MOVE, PUSH, 512-STEP UNDO, CLEAR
; ============================================================================
; Compute board ptr HL = RAM_BOARD + (C * 16) + B   (B = x 0..15, C = y 0..10)
CELL_PTR:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; y * 16
    ADD A, B                ; + x
    LD L, A
    LD H, RAM_BOARD / 256
    RET

; Unpack stage G_STAGE (0..67) from DATA_STAGES into RAM_BOARD
SOKO_LOAD_STAGE:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 175
    LD (HL), 0
    LDIR

    ; Look up 16-bit offset from DATA_STAGES[G_STAGE * 2]
    LD A, (G_STAGE)
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, DATA_STAGES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD HL, DATA_STAGES
    ADD HL, DE              ; HL -> stage header (w, h, par, tier, px, py, nibbles...)

    LD A, (HL)
    LD (STG_W), A
    LD B, A
    LD A, 16
    SUB B
    SRL A
    LD (STG_OX), A
    INC HL

    LD A, (HL)
    LD (STG_H), A
    LD B, A
    LD A, 11
    SUB B
    SRL A
    LD (STG_OY), A
    INC HL

    LD A, (HL)
    LD (STG_PAR), A
    INC HL
    LD A, (HL)
    LD (STG_TIER), A
    INC HL
    LD A, (HL)
    LD (PL_X), A
    INC HL
    LD A, (HL)
    LD (PL_Y), A
    INC HL

    ; Unpack W*H nibbles (hi nibble first, lo nibble second) into RAM_BOARD[y*16 + x]
    XOR A
    LD (TMP_0), A           ; y = 0..STG_H-1
    LD (TMP_2), A           ; nibble phase (0=read byte & hi, 1=lo)
.unp_y:
    XOR A
    LD (TMP_1), A           ; x = 0..STG_W-1
.unp_x:
    LD A, (TMP_2)
    OR A
    JR NZ, .unp_lo
    LD A, (HL)
    INC HL
    LD (TMP_3), A
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD B, A
    LD A, 1
    LD (TMP_2), A
    JR .unp_st
.unp_lo:
    LD A, (TMP_3)
    AND $0F
    LD B, A
    XOR A
    LD (TMP_2), A
.unp_st:
    LD A, B
    CP 4
    JR Z, .u_bf
    CP 5
    JR Z, .u_bg
    JR .u_wr
.u_bf:
    LD A, $12
    JR .u_wr
.u_bg:
    LD A, $13
.u_wr:
    PUSH HL
    PUSH AF
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL CELL_PTR
    POP AF
    LD (HL), A
    POP HL

    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
    LD B, A
    LD A, (STG_W)
    CP B
    JR NZ, .unp_x

    LD A, (TMP_0)
    INC A
    LD (TMP_0), A
    LD B, A
    LD A, (STG_H)
    CP B
    JR NZ, .unp_y

    XOR A
    LD (PL_DIR), A
    LD HL, 0
    LD (G_STEPS), HL
    LD (G_PUSHES), HL
    LD (UNDO_SP), HL

    CALL SOKO_COUNT_BOXES
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

; Scan RAM_BOARD (176B) -> G_BOX_TOT & G_BOX_OK
SOKO_COUNT_BOXES:
    LD HL, RAM_BOARD
    LD B, 176
    LD D, 0
    LD E, 0
.cb_lp:
    LD A, (HL)
    BIT 4, A
    JR Z, .cb_nx
    INC D
    CP $13
    JR NZ, .cb_nx
    INC E
.cb_nx:
    INC HL
    DJNZ .cb_lp
    LD A, D
    LD (G_BOX_TOT), A
    LD A, E
    LD (G_BOX_OK), A
    RET

; Direction deltas: DIR 0=D(0,+1), 1=U(0,-1), 2=L(-1,0), 3=R(+1,0)
GET_DIR_DELTA:
    OR A
    JR NZ, .gd1
    LD B, 0
    LD C, 1
    RET
.gd1:
    CP 1
    JR NZ, .gd2
    LD B, 0
    LD C, $FF
    RET
.gd2:
    CP 2
    JR NZ, .gd3
    LD B, $FF
    LD C, 0
    RET
.gd3:
    LD B, 1
    LD C, 0
    RET

; Attempt move in direction A (0..3)
SOKO_TRY_MOVE:
    LD (PL_DIR), A
    LD (TMP_0), A
    CALL GET_DIR_DELTA      ; B=dx, C=dy
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A

    LD A, (PL_X)
    ADD A, B
    LD (TMP_3), A           ; nx
    LD B, A
    LD A, (STG_W)
    CP B
    RET Z
    RET C
    LD A, (PL_Y)
    ADD A, C
    LD (TMP_4), A           ; ny
    LD C, A
    LD A, (STG_H)
    CP C
    RET Z
    RET C

    LD A, (TMP_3)
    LD B, A
    LD A, (TMP_4)
    LD C, A
    CALL CELL_PTR
    LD A, (HL)
    CP 2
    JP Z, .mv_walk
    CP 3
    JP Z, .mv_walk
    BIT 4, A
    RET Z                   ; Wall/Void blocked

    ; Check cell behind box: (bx, by) = (nx + dx, ny + dy)
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_3)
    ADD A, B
    LD (TMP_5), A           ; bx
    LD B, A
    LD A, (STG_W)
    CP B
    RET Z
    RET C
    LD A, (TMP_2)
    LD C, A
    LD A, (TMP_4)
    ADD A, C
    LD (TMP_6), A           ; by
    LD C, A
    LD A, (STG_H)
    CP C
    RET Z
    RET C

    LD A, (TMP_5)
    LD B, A
    LD A, (TMP_6)
    LD C, A
    CALL CELL_PTR
    LD A, (HL)
    CP 2
    JR Z, .do_push
    CP 3
    JR Z, .do_push
    RET

.do_push:
    SET 4, (HL)             ; Place box at (bx, by)
    LD D, (HL)              ; Save new box cell ($12 or $13)
    LD A, (TMP_3)
    LD B, A
    LD A, (TMP_4)
    LD C, A
    CALL CELL_PTR
    RES 4, (HL)             ; Remove box from (nx, ny)

    LD A, (TMP_3)
    LD (PL_X), A
    LD A, (TMP_4)
    LD (PL_Y), A

    LD HL, (G_STEPS)
    INC HL
    LD (G_STEPS), HL
    LD HL, (G_PUSHES)
    INC HL
    LD (G_PUSHES), HL

    LD A, (TMP_0)
    OR $80                  ; bit7=1 (pushed box)
    CALL UNDO_PUSH

    PUSH DE
    CALL SOKO_COUNT_BOXES
    POP DE
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A

    ; Check Stage Clear!
    LD A, (G_BOX_OK)
    LD B, A
    LD A, (G_BOX_TOT)
    CP B
    JR Z, .stg_clear

    LD A, D
    CP $13
    LD A, 3                 ; Goal snap sparkle chime
    JR Z, .ps_snd
    LD A, 2                 ; Crate push thud
.ps_snd:
    CALL PLAY_SFX
    RET

.stg_clear:
    LD A, 2
    LD (G_MODE), A          ; STAGE_CLEAR!
    LD A, (G_STAGE)
    LD E, A
    LD D, 0
    LD HL, RAM_CLEARED
    ADD HL, DE
    LD A, (HL)
    BIT 0, A
    JR NZ, .sc_par
    SET 0, (HL)
    LD HL, G_CLR_CNT
    INC (HL)
.sc_par:
    LD HL, (G_PUSHES)
    LD A, H
    OR A
    JR NZ, .sc_snd
    LD A, (STG_PAR)
    CP L
    JR C, .sc_snd
    LD A, (G_STAGE)
    LD E, A
    LD D, 0
    LD HL, RAM_CLEARED
    ADD HL, DE
    SET 1, (HL)
.sc_snd:
    LD A, 4                 ; Stage clear fanfare
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.mv_walk:
    LD A, (TMP_3)
    LD (PL_X), A
    LD A, (TMP_4)
    LD (PL_Y), A
    LD HL, (G_STEPS)
    INC HL
    LD (G_STEPS), HL
    LD A, (TMP_0)           ; bit7=0 (walk only)
    CALL UNDO_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 6                 ; Soft footstep click
    CALL PLAY_SFX
    RET

; Push entry byte A onto 512-byte RAM_UNDO stack (safe no-op if full at 512)
UNDO_PUSH:
    LD C, A                 ; preserve entry byte in C
    LD HL, (UNDO_SP)
    LD A, H
    CP 2
    RET NC                  ; >= 512 -> full
    LD DE, RAM_UNDO
    PUSH HL
    ADD HL, DE
    LD (HL), C
    POP HL
    INC HL
    LD (UNDO_SP), HL
    RET

; Pop last move from RAM_UNDO and cleanly revert player & box!
SOKO_DO_UNDO:
    LD HL, (UNDO_SP)
    LD A, H
    OR L
    RET Z                   ; stack empty
    DEC HL
    LD (UNDO_SP), HL
    LD DE, RAM_UNDO
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A           ; saved entry (bit7=pushed, bits0..1=dir)
    AND 3
    LD (PL_DIR), A
    CALL GET_DIR_DELTA      ; B=dx, C=dy
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A

    ; If pushed (bit7 == 1), pull box from (PL_X+dx, PL_Y+dy) back to (PL_X, PL_Y)
    LD A, (TMP_0)
    BIT 7, A
    JR Z, .un_pl
    LD A, (PL_X)
    ADD A, B
    LD B, A
    LD A, (PL_Y)
    ADD A, C
    LD C, A
    CALL CELL_PTR
    RES 4, (HL)             ; remove box from pushed destination
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CELL_PTR
    SET 4, (HL)             ; restore box to player's current cell
    LD HL, (G_PUSHES)
    DEC HL
    LD (G_PUSHES), HL
    CALL SOKO_COUNT_BOXES
    LD A, 1
    LD (G_DIRTY), A

.un_pl:
    ; Step player backward: PL_X -= dx, PL_Y -= dy
    LD A, (TMP_1)
    LD B, A
    LD A, (PL_X)
    SUB B
    LD (PL_X), A
    LD A, (TMP_2)
    LD C, A
    LD A, (PL_Y)
    SUB C
    LD (PL_Y), A
    LD HL, (G_STEPS)
    DEC HL
    LD (G_STEPS), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 5                 ; undo blip
    CALL PLAY_SFX
    RET

; ============================================================================
; RENDERERS: 16x11 PLAYFIELD (PNT) + 2-LAYER 16x16 WORKER SPRITE + 2-ROW HUD
; ============================================================================
SOKO_UPDATE_SAT:
    ; Screen X = (STG_OX + PL_X) * 16
    LD A, (STG_OX)
    LD B, A
    LD A, (PL_X)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    ; Screen Y = (STG_OY + PL_Y) * 16 - 1
    LD A, (STG_OY)
    LD C, A
    LD A, (PL_Y)
    ADD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD C, A
    ; Pattern base = PL_DIR * 8 (Layer 0 = pat, Layer 1 = pat + 4)
    LD A, (PL_DIR)
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A

    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; Sprite 0: White ($0F) hardhat + face + gloves
    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A
    ; Sprite 1: Cyan ($07) overalls + boots
    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    ADD A, 4
    OUT (VDP_DATA), A
    LD A, 7
    OUT (VDP_DATA), A
    ; End of SAT
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

; Stamp 2x2 block starting at base tile A at screen (col=B, row=C) into RAM_PNT_BUF
STAMP_2X2:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row * 32
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    RET

SOKO_RENDER_PNT:
    ; 1) Fill rows 0..21 with VOID 16x16 tiles (0..3)
    LD C, 0                 ; cell y = 0..10
.fv_y:
    LD B, 0                 ; cell x = 0..15
.fv_x:
    PUSH BC
    SLA B
    SLA C
    XOR A                   ; tile 0..3 (VOID)
    CALL STAMP_2X2
    POP BC
    INC B
    LD A, B
    CP 16
    JR C, .fv_x
    INC C
    LD A, C
    CP 11
    JR C, .fv_y

    ; 2) Draw active stage cells centered at (STG_OX, STG_OY)
    XOR A
    LD (TMP_0), A           ; y = 0..STG_H-1
.rd_y:
    XOR A
    LD (TMP_1), A           ; x = 0..STG_W-1
.rd_x:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL CELL_PTR
    LD A, (HL)
    ; Map cell byte -> base tile (0,4,8,12,16,20)
    CP 0
    JR Z, .t_0
    CP 1
    JR Z, .t_4
    CP 2
    JR Z, .t_8
    CP 3
    JR Z, .t_12
    CP $12
    JR Z, .t_16
    LD A, 20                ; $13 BOX_ON_GOAL
    JR .t_go
.t_0:  LD A, 0
       JR .t_go
.t_4:  LD A, 4
       JR .t_go
.t_8:  LD A, 8
       JR .t_go
.t_12: LD A, 12
       JR .t_go
.t_16: LD A, 16
.t_go:
    PUSH AF
    LD A, (STG_OX)
    LD B, A
    LD A, (TMP_1)
    ADD A, B
    ADD A, A
    LD B, A                 ; screen col = (OX + x)*2
    LD A, (STG_OY)
    LD C, A
    LD A, (TMP_0)
    ADD A, C
    ADD A, A
    LD C, A                 ; screen row = (OY + y)*2
    POP AF
    CALL STAMP_2X2

    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
    LD B, A
    LD A, (STG_W)
    CP B
    JR NZ, .rd_x

    LD A, (TMP_0)
    INC A
    LD (TMP_0), A
    LD B, A
    LD A, (STG_H)
    CP B
    JR NZ, .rd_y

    ; 3) Populate bottom 2 HUD rows (rows 22..23) with Bank 2 tiles 192..255
    LD HL, RAM_PNT_BUF + 22*32
    LD A, 192
    LD B, 64
.hp_lp:
    LD (HL), A
    INC HL
    INC A
    DJNZ .hp_lp
    RET

; ============================================================================
; 2-ROW (256x16px) BANK-2 SLIM-FONT HUD RENDERER (tiles 192..255 = 512B)
; ============================================================================
; Set PCT color E for HUD tile range: start_tile_offset A (0..63), count D (1..32), color E
HUD_SET_COLS:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; offset * 8
    LD BC, VRAM_HUD_C
    ADD HL, BC
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A                ; count * 8 (8..256)
    LD C, A
    LD B, 0
    OR A
    JR NZ, .hsc_go
    LD B, 1                 ; 32 * 8 = 256
.hsc_go:
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

; Plot 1 slim-font char A at HUD (B = x 0..255, C = y 0..15), advance B
HUD_PLOT_CHAR:
    SUB 32
    JR NC, .h1
    XOR A
.h1:
    CP 64
    JR C, .h2
    XOR A
.h2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)              ; char width
    LD (TMP_2), A
    INC HL                  ; HL -> 6 glyph rows
    LD A, B
    CP 250
    JR NC, .hdn
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A           ; bit shift 0..7
    LD D, 6
.hr_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .hsh_d
    LD E, A
.hsh:
    SRL H
    RR L
    DEC E
    JR NZ, .hsh
.hsh_d:
    PUSH HL                 ; save shifted D=left, E=right
    ; Addr = RAM_HUD_PGT + ((C & 8) ? 256 : 0) + ((B >> 3) * 8) + (C & 7)
    LD A, B
    AND $F8
    LD E, A
    LD A, C
    AND 7
    OR E
    LD L, A
    LD A, C
    AND 8
    LD H, RAM_HUD_PGT / 256
    JR Z, .hr0
    INC H
.hr0:
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .hnr
    LD A, B
    CP 248
    JR NC, .hnr
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.hnr:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .hr_lp
    POP BC
.hdn:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL HUD_PLOT_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

SOKO_DRAW_HUD:
    ; 1) Clear 512B HUD bitmap mirror
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; 2) Draw crisp 1px full-width top divider at y=0 of Row 22 (every 8th byte of $C000..$C0FF)
    LD HL, RAM_HUD_PGT
    LD B, 32
    LD DE, 8
.div_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .div_lp

    LD A, (G_MODE)
    OR A
    JP Z, .hud_title
    CP 2
    JP Z, .hud_clear

    ; --- PLAY MODE HUD ---
    ; Row 22 Colors: cols 0..12 Yellow ($B1), cols 13..20 White ($F1), cols 21..25 Cyan ($71), cols 26..31 Green ($31)
    LD A, 0
    LD D, 13
    LD E, $B1
    CALL HUD_SET_COLS
    LD A, 13
    LD D, 8
    LD E, $F1
    CALL HUD_SET_COLS
    LD A, 21
    LD D, 5
    LD E, $71
    CALL HUD_SET_COLS
    LD A, 26
    LD D, 6
    LD E, $31
    CALL HUD_SET_COLS
    ; Row 23 Color: Light Gray ($E1)
    LD A, 32
    LD D, 32
    LD E, $E1
    CALL HUD_SET_COLS

    ; Row 22 text (y=2)
    LD HL, STR_STG
    LD B, 2
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (G_STAGE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_OF68
    CALL HUD_DRAW_STR
    CALL GET_TIER_STR
    CALL HUD_DRAW_STR

    ; PUSH XXX/XXX at x=104
    LD HL, STR_PUSH
    LD B, 104
    LD C, 2
    CALL HUD_DRAW_STR
    LD HL, (G_PUSHES)
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    CALL HUD_DRAW_STR
    LD A, (STG_PAR)
    LD L, A
    LD H, 0
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR

    ; STP XXX at x=168
    LD HL, STR_STP
    LD B, 168
    LD C, 2
    CALL HUD_DRAW_STR
    LD HL, (G_STEPS)
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR

    ; BOX X/X at x=210
    LD HL, STR_BOX
    LD B, 210
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (G_BOX_OK)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, '/'
    LD (NUM_STR + 1), A
    LD A, (G_BOX_TOT)
    ADD A, '0'
    LD (NUM_STR + 2), A
    XOR A
    LD (NUM_STR + 3), A
    LD HL, NUM_STR
    CALL HUD_DRAW_STR

    ; Row 23 text (y=9)
    LD HL, STR_PLAY_KEYS
    LD B, 4
    LD C, 9
    CALL HUD_DRAW_STR
    JP .hud_upload

.hud_title:
    ; --- TITLE / 68-STAGE SELECT HUD ---
    ; Row 22: cols 0..5 White ($F1), 6..18 Yellow ($B1), 19..24 Cyan ($71), 25..31 Green ($31)
    LD A, 0
    LD D, 6
    LD E, $F1
    CALL HUD_SET_COLS
    LD A, 6
    LD D, 13
    LD E, $B1
    CALL HUD_SET_COLS
    LD A, 19
    LD D, 6
    LD E, $71
    CALL HUD_SET_COLS
    LD A, 25
    LD D, 7
    LD E, $31
    CALL HUD_SET_COLS
    ; Row 23: Bright White ($F1)
    LD A, 32
    LD D, 32
    LD E, $F1
    CALL HUD_SET_COLS

    LD HL, STR_LOGO
    LD B, 2
    LD C, 2
    CALL HUD_DRAW_STR

    LD HL, STR_STG
    LD B, 50
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (G_STAGE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_OF68
    CALL HUD_DRAW_STR
    CALL GET_TIER_STR
    CALL HUD_DRAW_STR

    LD HL, STR_PAR
    LD B, 154
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (STG_PAR)
    LD L, A
    LD H, 0
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR

    LD HL, STR_CLR
    LD B, 202
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (G_CLR_CNT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_OF68S
    CALL HUD_DRAW_STR

    ; Row 23 controls + BGM indicator
    LD HL, STR_TITLE_KEYS
    LD B, 6
    LD C, 9
    CALL HUD_DRAW_STR
    LD A, (G_BGM_ON)
    OR A
    LD HL, STR_BGM_ON
    JR NZ, .ht_b
    LD HL, STR_BGM_OFF
.ht_b:
    CALL HUD_DRAW_STR
    JP .hud_upload

.hud_clear:
    ; --- STAGE CLEAR HUD ---
    LD A, 0
    LD D, 32
    LD E, $31               ; Bright Emerald Row 22
    CALL HUD_SET_COLS
    LD A, 32
    LD D, 32
    LD E, $B1               ; Bright Gold Row 23
    CALL HUD_SET_COLS

    LD HL, STR_STG_CLR1
    LD B, 4
    LD C, 2
    CALL HUD_DRAW_STR
    LD A, (G_STAGE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_STG_CLR2
    CALL HUD_DRAW_STR
    LD HL, (G_PUSHES)
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_PAR_P
    CALL HUD_DRAW_STR
    LD A, (STG_PAR)
    LD L, A
    LD H, 0
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL HUD_DRAW_STR
    LD HL, STR_RPAR
    CALL HUD_DRAW_STR

    ; Show PAR BONUS badge if G_PUSHES <= STG_PAR!
    LD A, (G_STAGE)
    LD E, A
    LD D, 0
    LD HL, RAM_CLEARED
    ADD HL, DE
    BIT 1, (HL)
    JR Z, .hc_r23
    LD HL, STR_PAR_STAR
    CALL HUD_DRAW_STR

.hc_r23:
    LD HL, STR_CLR_KEYS
    LD B, 26
    LD C, 9
    CALL HUD_DRAW_STR

.hud_upload:
    ; Upload 512B RAM_HUD_PGT -> VRAM_HUD_P ($1600) in 2 OTIR bursts!
    LD HL, VRAM_HUD_P
    DI
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    EI
    RET

GET_TIER_STR:
    LD A, (STG_TIER)
    OR A
    LD HL, STR_T0
    RET Z
    CP 1
    LD HL, STR_T1
    RET Z
    CP 2
    LD HL, STR_T2
    RET Z
    CP 3
    LD HL, STR_T3
    RET Z
    LD HL, STR_T4
    RET

; ============================================================================
; INPUT POLLING (MSX KEYBOARD MATRIX + JOYSTICK PORT 1)
; ============================================================================
EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

READ_INPUTS:
    LD HL, V_KEY_L
    LD DE, V_KEY_L + 1
    LD BC, 9
    LD (HL), 0
    LDIR

    ; Row 8: SPACE(b0), LEFT(b4), UP(b5), DOWN(b6), RIGHT(b7)
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r81
    LD A, 1
    LD (V_KEY_A), A
.r81:
    BIT 4, B
    JR NZ, .r82
    LD A, 1
    LD (V_KEY_L), A
.r82:
    BIT 5, B
    JR NZ, .r83
    LD A, 1
    LD (V_KEY_U), A
.r83:
    BIT 6, B
    JR NZ, .r84
    LD A, 1
    LD (V_KEY_D), A
.r84:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (V_KEY_R), A

.r5: ; Row 5: U(b2), X(b5), Z(b7)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r51
    LD A, 1
    LD (V_KEY_A), A
.r51:
    BIT 2, B
    JR NZ, .r52
    LD A, 1
    LD (V_KEY_A), A
.r52:
    BIT 5, B
    JR NZ, .r4
    LD A, 1
    LD (V_KEY_B), A

.r4: ; Row 4: M(b2), Q(b6), R(b7)
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .r41
    LD A, 1
    LD (V_KEY_M), A
.r41:
    BIT 6, B
    JR NZ, .r42
    LD A, 1
    LD (V_KEY_Q), A
.r42:
    BIT 7, B
    JR NZ, .r3
    LD A, 1
    LD (V_KEY_B), A

.r3: ; Row 3: E(b2)
    LD A, 3
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r7
    LD A, 1
    LD (V_KEY_E), A

.r7: ; Row 7: ESC(b2)
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (V_KEY_ESC), A

.joy:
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
    JR .jt1
.ju: LD A, 1
     LD (V_KEY_U), A
     JR .jt1
.jr: LD A, 1
     LD (V_KEY_R), A
     JR .jt1
.jd: LD A, 1
     LD (V_KEY_D), A
     JR .jt1
.jl: LD A, 1
     LD (V_KEY_L), A
.jt1:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_A), A
.jt2:
    LD A, 2
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_B), A
    RET

; ============================================================================
; 2-CHANNEL CHEERFUL WAREHOUSE PSG BGM (Ch.A Melody + Ch.B Bass) + Ch.C SFX
; ============================================================================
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

; SFX: 1=select, 2=push thud, 3=goal lock chime, 4=clear fanfare, 5=undo/retry, 6=footstep
PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    JR Z, .sf6
    CP 4
    JR Z, .sf4
    CP 3
    JR Z, .sf3
    LD A, 6
    LD (SFX_TMR), A
    RET
.sf6:
    LD A, 2
    LD (SFX_TMR), A
    RET
.sf3:
    LD A, 12
    LD (SFX_TMR), A
    RET
.sf4:
    LD A, 20
    LD (SFX_TMR), A
    RET

SOKO_PSG_UPDATE:
    LD A, (G_BGM_ON)
    OR A
    JR Z, .bgm_mute
    LD A, (G_MODE)
    CP 2
    JR Z, .bgm_mute

    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0F                 ; relaxed rhythmic 16-frame puzzle groove
    JR NZ, .bgm_env
    LD A, (BGM_STEP)
    INC A
    AND 15
    LD (BGM_STEP), A
    LD E, A
    LD D, 0
    LD HL, SOKO_MEL_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 5
    CALL PSG_OUT
    ; Ch.B walking bass
    LD A, (BGM_STEP)
    SRL A
    LD E, A
    LD D, 0
    LD HL, SOKO_BASS_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 4
    CALL PSG_OUT
    JR .sfx_go
.bgm_env:
    CP 10
    JR NZ, .sfx_go
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    JR .sfx_go
.bgm_mute:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT

.sfx_go:
    LD A, (SFX_TMR)
    OR A
    JP Z, .s_off
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    CP 5
    JP Z, .s5
    ; Type 2: wooden crate push thud
    LD A, 4
    LD E, $90
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; crisp select tick
    LD A, 4
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; sparkling goal-lock rising chime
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
.s4: ; stage clear victory arpeggio
    LD A, C
    ADD A, $18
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
.s5: ; undo / retry chirp
    LD A, 4
    LD E, $68
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s6: ; light footstep
    LD A, 4
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.s_off:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

; ============================================================================
; LOW-LEVEL MSX1 HELPERS
; ============================================================================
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

VDP_FILLVM:
    LD D, A
    CALL VDP_SET_WR
.lp:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    RET

FMT_DEC3:
    PUSH BC
    LD IX, NUM_STR
    LD DE, 100
    CALL .f3d
    LD DE, 10
    CALL .f3d
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    POP BC
    RET
.f3d:
    LD B, '0'
.f3l:
    OR A
    SBC HL, DE
    JR C, .f3o
    INC B
    JR .f3l
.f3o:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

FMT_DEC2:
    PUSH BC
    LD B, '0'
.f2: CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    POP BC
    RET

; ============================================================================
; DATA TABLES & BINARY ASSETS
; ============================================================================
; First stage index of each Difficulty Tier (0..4) in curated_all
TIER_START_TBL:
    DB 0, 11, 24, 41, 56

SOKO_MEL_LO:
    DB $55, $40, $2B, $40, $55, $71, $55, $7E
    DB $55, $40, $1F, $2B, $40, $55, $71, $97
SOKO_BASS_LO:
    DB $AA, $87, $71, $AA, $97, $7E, $71, $AA

STR_LOGO:       DB "SOKOBAN", 0
STR_STG:        DB "STG ", 0
STR_OF68:       DB "/68 ", 0
STR_OF68S:      DB "/68", 0
STR_PUSH:       DB "PUSH ", 0
STR_SLASH:      DB "/", 0
STR_STP:        DB "STP ", 0
STR_BOX:        DB "BOX ", 0
STR_PAR:        DB "PAR ", 0
STR_CLR:        DB "CLR ", 0

STR_T0:         DB "[NOVICE]", 0
STR_T1:         DB "[NORMAL]", 0
STR_T2:         DB "[TRICKY]", 0
STR_T3:         DB "[EXPERT]", 0
STR_T4:         DB "[MASTER]", 0

STR_TITLE_KEYS: DB "[L/R]STG [U/D]TIER [Z]START [M]BGM:", 0
STR_BGM_ON:     DB "ON", 0
STR_BGM_OFF:    DB "OFF", 0
STR_PLAY_KEYS:  DB "[ARROWS]MOVE [Z]UNDO [X]RETRY [Q/E]STG [ESC]MENU", 0

STR_STG_CLR1:   DB "STAGE ", 0
STR_STG_CLR2:   DB " CLEAR! PUSH ", 0
STR_PAR_P:      DB " (PAR ", 0
STR_RPAR:       DB ")", 0
STR_PAR_STAR:   DB " *PAR!*", 0
STR_CLR_KEYS:   DB "[Z/SPACE] NEXT STAGE   [X] RETRY   [ESC] MENU", 0

    ORG $5A00
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
DATA_SGT:
    INCBIN "build/soko_assets/soko_sgt.bin"
DATA_STAGES:
    INCBIN "build/soko_assets/soko_stages.bin"

    ORG $8000
DATA_PGT:
    INCBIN "build/soko_assets/soko_pgt.bin"
DATA_PCT:
    INCBIN "build/soko_assets/soko_pct.bin"
"""


def build_sokoban():
    src = make_sokoban_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_sokoban.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_sokoban.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_sokoban.rom: {len(rom)}B (used {used}B / 32768B = {used/32768*100:.1f}%)")


if __name__ == "__main__":
    build_sokoban()
