#!/usr/bin/env python3
"""
PJ06 SOKOBAN 8x8 EDITION (build/pj06_sokoban_8x8.rom)
MSX1 SCREEN 2 (256x192, 3-Window RPG/Puzzle Layout: Left 16x14 Viewport at 8x8px +
Right 112x128 Information Window + Bottom 256x64 Bank-2 Typewriter Message Window, 32KB Flat ROM)

Features:
  - ALL 68 Solver-Verified Curated Stages from 42_soko (reuses build/soko_assets/soko_stages.bin)
  - 3-Window Architecture:
      1) Left Framed Warehouse Viewport (cols 0..17, rows 0..15): crisp 8x8 bricks, crates, goals,
         emerald locked crates + 2-layer 8x8 Hardware Sprite Worker (max_spr=2, 4 directions)
      2) Right Information Window (cols 18..31, rows 0..15): 112x128px slim-font stats + live 8x8 Legend tiles
      3) Bottom Message Window (cols 0..31, rows 16..23, Bank 2): 256x64px 4-line 60-col Typewriter Log + Controls
  - Full 512-Step Deep Undo ([Z/SPACE/U]), Instant Retry ([X/R]), Stage/Tier Select, PAR tracking, 2ch BGM ([M])
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler


def make_sokoban_8x8_z80():
    return r"""; PJ06 SOKOBAN 8x8 EDITION (3-Window Layout: Playfield + Info Window + Message Log, 68 Stages)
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
VRAM_PGT2   EQU $1000       ; Bank 2: ALL 256 tiles (0..255) = 256x64px Bottom Message Window!
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000       ; Bank 2 PCT: 2048B
VRAM_SGT    EQU $3800

; --- RAM ($C000-$DFFF) ---
; Right Info Window (14 cols x 16 rows = 112 tiles in Bank 0 + 112 tiles in Bank 1 = 1792B)
; Stored at $C000..$C37F (Bank 0 tiles 128..239) and $C400..$C77F (Bank 1 tiles 128..239)
RAM_INFO_B0 EQU $C000       ; 896B (Bank 0 tiles 128..239 -> VRAM $0400..$077F)
RAM_INFO_B1 EQU $C400       ; 896B (Bank 1 tiles 128..239 -> VRAM $0C00..$0F7F)
RAM_MSG_PGT EQU $C800       ; 2048B (Bank 2 tiles 0..255 -> VRAM $1000..$17FF)
RAM_PNT_BUF EQU $D000       ; 768B full 32x24 PNT mirror
RAM_BOARD   EQU $D300       ; 176B (16x11 unpacked board: bit4=BOX, low3=0..3)
RAM_UNDO    EQU $D400       ; 512B (512-step deep undo stack)
RAM_CLEARED EQU $D600       ; 68B per-stage flags (bit0=cleared, bit1=PAR)

; 4-Line 60-Column Typewriter Message Buffers (4 x 60B = 240B)
LOG_BUF_0   EQU $D700       ; 60B (Row 17, y=10)
LOG_BUF_1   EQU $D73C       ; 60B (Row 18, y=18)
LOG_BUF_2   EQU $D778       ; 60B (Row 19, y=26)
LOG_BUF_3   EQU $D7B4       ; 60B (Row 20, y=34 - active typewriter)

; --- Variables ($DD00-$DD5F) ---
V_FRAME     EQU $DD00
V_KEY_L     EQU $DD02
V_KEY_R     EQU $DD03
V_KEY_U     EQU $DD04
V_KEY_D     EQU $DD05
V_KEY_A     EQU $DD06       ; Z / SPACE / U
V_KEY_B     EQU $DD07       ; X / R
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
STG_OX      EQU $DD26       ; 1 + (16 - W)/2  (inside framed cols 1..16)
STG_OY      EQU $DD27       ; 1 + (14 - H)/2  (inside framed rows 1..14)
PL_X        EQU $DD28
PL_Y        EQU $DD29
PL_DIR      EQU $DD2A       ; 0=DOWN, 1=UP, 2=LEFT, 3=RIGHT
G_STEPS     EQU $DD2C       ; 2B
G_PUSHES    EQU $DD2E       ; 2B
G_BOX_OK    EQU $DD30
G_BOX_TOT   EQU $DD31
UNDO_SP     EQU $DD32       ; 2B
G_CLR_CNT   EQU $DD34
G_BGM_ON    EQU $DD35
G_DIRTY     EQU $DD36       ; 1=rebuild & blit PNT
INFO_DIRTY  EQU $DD37       ; 1=redraw & upload Right Info Window
SFX_TMR     EQU $DD38
SFX_TYPE    EQU $DD39
BGM_TMR     EQU $DD3A
BGM_STEP    EQU $DD3B

TW_ACTIVE   EQU $DD40
TW_IDX      EQU $DD41
TW_X        EQU $DD42
TW_Y        EQU $DD43
TW_TMR      EQU $DD44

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
    LD B, $E0               ; SCREEN 2, Display ON, 8x8 Hardware Sprites!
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

    ; Load Playfield 8x8 PGT/PCT (tiles 0..127 = 1024B) into Bank 0 & Bank 1
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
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

    ; Load 8x8 2-Layer Worker Sprites (64B -> VRAM_SGT)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Cold boot RAM clear
    LD HL, RAM_CLEARED
    LD DE, RAM_CLEARED + 1
    LD BC, 67
    LD (HL), 0
    LDIR
    LD HL, LOG_BUF_0
    LD DE, LOG_BUF_0 + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $48
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_BGM_ON), A

    CALL INIT_INFO_COLORS
    CALL INIT_MSG_WINDOW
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
    CALL MSG_TICK
    LD A, (INFO_DIRTY)
    OR A
    JR Z, .no_info
    XOR A
    LD (INFO_DIRTY), A
    CALL INFO_DRAW_ALL
.no_info:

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
    LD (INFO_DIRTY), A
    CALL PLAY_SFX
    LD A, (G_BGM_ON)
    OR A
    LD HL, MSG_BGM_ON
    JR NZ, .bm_p
    LD HL, MSG_BGM_OFF
.bm_p:
    CALL MSG_PUSH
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
; STATE 0: TITLE & 68-STAGE SELECT
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    CALL SOKO_LOAD_STAGE
    LD HL, MSG_T0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_T1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_T2
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_T3
    CALL MSG_PUSH
    LD A, 1
    LD (G_DIRTY), A
    LD (INFO_DIRTY), A
    RET

TITLE_UPDATE:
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
    LD HL, MSG_P1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_P2
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    RET

; ============================================================================
; STATE 1: PLAY MODE
; ============================================================================
PLAY_UPDATE:
    LD A, (V_KEY_ESC)
    LD HL, V_OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .pu_retry
    JP ENTER_TITLE

.pu_retry:
    LD A, (V_KEY_B)
    LD HL, V_OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .pu_undo
    CALL SOKO_LOAD_STAGE
    LD HL, MSG_RETRY
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET

.pu_undo:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .pu_q
    CALL SOKO_DO_UNDO
    RET

.pu_q:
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
    LD HL, MSG_STG_CHG
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET

.pu_e:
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
    LD HL, MSG_STG_CHG
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET

.pu_mv:
    LD A, (V_KEY_D)
    OR A
    JR Z, .nd
    LD HL, V_DAS_D
    CALL DAS_TICK
    OR A
    JR Z, .chk_u
    LD A, 0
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
    LD A, 1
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
    LD A, 2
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
    LD A, 3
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
; STATE 2: STAGE CLEAR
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
    LD HL, MSG_NEXT_STG
    CALL MSG_PUSH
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
    LD HL, MSG_RETRY
    CALL MSG_PUSH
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
; CORE SOKOBAN ENGINE (IDENTICAL 68-STAGE LOGIC & 512-STEP UNDO)
; ============================================================================
CELL_PTR:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    RET

SOKO_LOAD_STAGE:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 175
    LD (HL), 0
    LDIR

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
    ADD HL, DE

    LD A, (HL)
    LD (STG_W), A
    LD B, A
    LD A, 16
    SUB B
    SRL A
    INC A                   ; +1 for left viewport frame col 0!
    LD (STG_OX), A
    INC HL

    LD A, (HL)
    LD (STG_H), A
    LD B, A
    LD A, 14
    SUB B
    SRL A
    INC A                   ; +1 for top viewport frame row 0!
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

    XOR A
    LD (TMP_0), A
    LD (TMP_2), A
.unp_y:
    XOR A
    LD (TMP_1), A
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
    LD (INFO_DIRTY), A
    RET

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

SOKO_TRY_MOVE:
    LD (PL_DIR), A
    LD (TMP_0), A
    CALL GET_DIR_DELTA
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A

    LD A, (PL_X)
    ADD A, B
    LD (TMP_3), A
    LD B, A
    LD A, (STG_W)
    CP B
    RET Z
    RET C
    LD A, (PL_Y)
    ADD A, C
    LD (TMP_4), A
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
    RET Z

    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_3)
    ADD A, B
    LD (TMP_5), A
    LD B, A
    LD A, (STG_W)
    CP B
    RET Z
    RET C
    LD A, (TMP_2)
    LD C, A
    LD A, (TMP_4)
    ADD A, C
    LD (TMP_6), A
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
    SET 4, (HL)
    LD D, (HL)
    LD A, (TMP_3)
    LD B, A
    LD A, (TMP_4)
    LD C, A
    CALL CELL_PTR
    RES 4, (HL)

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
    OR $80
    CALL UNDO_PUSH

    PUSH DE
    CALL SOKO_COUNT_BOXES
    POP DE
    LD A, 1
    LD (G_DIRTY), A
    LD (INFO_DIRTY), A

    LD A, (G_BOX_OK)
    LD B, A
    LD A, (G_BOX_TOT)
    CP B
    JR Z, .stg_clear

    LD A, D
    CP $13
    JR NZ, .ps_nrm
    LD HL, MSG_GOAL_OK
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    RET
.ps_nrm:
    LD A, 2
    CALL PLAY_SFX
    RET

.stg_clear:
    LD A, 2
    LD (G_MODE), A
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
    JR NZ, .sc_nopar
    LD A, (STG_PAR)
    CP L
    JR C, .sc_nopar
    LD A, (G_STAGE)
    LD E, A
    LD D, 0
    LD HL, RAM_CLEARED
    ADD HL, DE
    SET 1, (HL)
    LD HL, MSG_CLR_PAR
    CALL MSG_PUSH_INSTANT
    JR .sc_msg2
.sc_nopar:
    LD HL, MSG_CLR_OK
    CALL MSG_PUSH_INSTANT
.sc_msg2:
    LD HL, MSG_CLR_NEXT
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (INFO_DIRTY), A
    RET

.mv_walk:
    LD A, (TMP_3)
    LD (PL_X), A
    LD A, (TMP_4)
    LD (PL_Y), A
    LD HL, (G_STEPS)
    INC HL
    LD (G_STEPS), HL
    LD A, (TMP_0)
    CALL UNDO_PUSH
    LD A, 1
    LD (INFO_DIRTY), A
    LD A, 6
    CALL PLAY_SFX
    RET

UNDO_PUSH:
    LD C, A
    LD HL, (UNDO_SP)
    LD A, H
    CP 2
    RET NC
    LD DE, RAM_UNDO
    PUSH HL
    ADD HL, DE
    LD (HL), C
    POP HL
    INC HL
    LD (UNDO_SP), HL
    RET

SOKO_DO_UNDO:
    LD HL, (UNDO_SP)
    LD A, H
    OR L
    RET Z
    DEC HL
    LD (UNDO_SP), HL
    LD DE, RAM_UNDO
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A
    AND 3
    LD (PL_DIR), A
    CALL GET_DIR_DELTA
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A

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
    RES 4, (HL)
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CELL_PTR
    SET 4, (HL)
    LD HL, (G_PUSHES)
    DEC HL
    LD (G_PUSHES), HL
    CALL SOKO_COUNT_BOXES
    LD A, 1
    LD (G_DIRTY), A

.un_pl:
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
    LD (INFO_DIRTY), A
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; PLAYFIELD (8x8) + 2-LAYER 8x8 HARDWARE SPRITE RENDERER
; ============================================================================
SOKO_UPDATE_SAT:
    ; Screen X = (STG_OX + PL_X) * 8
    LD A, (STG_OX)
    LD B, A
    LD A, (PL_X)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    ; Screen Y = (STG_OY + PL_Y) * 8 - 1
    LD A, (STG_OY)
    LD C, A
    LD A, (PL_Y)
    ADD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD C, A
    ; Pattern base = PL_DIR * 2 (Layer 0 = pat, Layer 1 = pat + 1)
    LD A, (PL_DIR)
    ADD A, A
    LD D, A

    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    LD A, 15                ; White hardhat + face
    OUT (VDP_DATA), A
    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    INC A
    OUT (VDP_DATA), A
    LD A, 14                ; Soft Gray overalls + boots (monotone worker)
    OUT (VDP_DATA), A
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

SOKO_RENDER_PNT:
    ; 1) Clear top 16 rows (512B) to VOID (0)
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; 2) Left Viewport Cyan/Blue Frame (cols 0..17, rows 0..15)
    LD HL, RAM_PNT_BUF
    LD (HL), 8              ; TL
    INC HL
    LD B, 16
.fr_t:
    LD (HL), 6              ; H
    INC HL
    DJNZ .fr_t
    LD (HL), 9              ; TR

    LD D, 1
.fr_s:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF
    ADD HL, BC
    LD (HL), 7              ; V left (col 0)
    LD BC, 17
    ADD HL, BC
    LD (HL), 7              ; V right (col 17)
    INC D
    LD A, D
    CP 15
    JR C, .fr_s

    LD HL, RAM_PNT_BUF + 15*32
    LD (HL), 10             ; BL
    INC HL
    LD B, 16
.fr_b:
    LD (HL), 6              ; H
    INC HL
    DJNZ .fr_b
    LD (HL), 11             ; BR

    ; 3) Stamp 8x8 active stage cells inside cols 1..16, rows 1..14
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
    CP $12
    JR Z, .t4
    CP $13
    JR Z, .t5
    JR .t_go
.t4: LD A, 4
     JR .t_go
.t5: LD A, 5
.t_go:
    PUSH AF
    LD A, (STG_OY)
    LD C, A
    LD A, (TMP_0)
    ADD A, C
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; screen_row * 32
    LD A, (STG_OX)
    LD B, A
    LD A, (TMP_1)
    ADD A, B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A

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

    ; 4) Map Right Information Window (cols 18..31, rows 0..15) -> Bank 0/1 tiles 128..239
    LD D, 0                 ; row 0..15
.ri_r:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 18
    ADD HL, BC
    LD A, D
    AND 7                   ; row_in_bank 0..7
    ; tile_id = 128 + row_in_bank * 14
    ADD A, A                ; *2
    LD C, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, A                ; *16
    SUB C                   ; *14
    OR $80                  ; +128
    LD B, 14
.ri_c:
    LD (HL), A
    INC HL
    INC A
    DJNZ .ri_c
    INC D
    LD A, D
    CP 16
    JR C, .ri_r

    ; Overlay 4 LIVE 8x8 colored Legend Icons inside Right Information Window!
    ; Row 12: col 19 = BOX (4), col 25 = GOAL (3)
    ; Row 13: col 19 = LOCK (5), col 25 = WALL (1)
    LD A, 4
    LD (RAM_PNT_BUF + 12*32 + 19), A
    LD A, 3
    LD (RAM_PNT_BUF + 12*32 + 25), A
    LD A, 5
    LD (RAM_PNT_BUF + 13*32 + 19), A
    LD A, 1
    LD (RAM_PNT_BUF + 13*32 + 25), A

    ; 5) Map Bottom Message Window (cols 0..31, rows 16..23) -> Bank 2 tiles 0..255!
    LD HL, RAM_PNT_BUF + 16*32
    XOR A
    LD B, 0                 ; 256 tiles!
.bm_lp:
    LD (HL), A
    INC HL
    INC A
    DJNZ .bm_lp
    RET

; ============================================================================
; RIGHT INFORMATION WINDOW ENGINE (14 cols x 16 rows = 112x128px, tiles 128..239)
; ============================================================================
; Set PCT color E for Info Window row A (0..15), start col B (0..13), count D (1..14)
INFO_SET_ROW_COL:
    PUSH DE
    LD C, A                 ; save row 0..15
    AND 7                   ; row_in_bank 0..7
    ADD A, A                ; *2
    LD E, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, A                ; *16
    SUB E                   ; *14
    OR $80                  ; +128
    ADD A, B                ; first tile_id
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0400..$0778)
    BIT 3, C
    LD A, VRAM_PCT0 / 256
    JR Z, .irc_b0
    LD A, VRAM_PCT1 / 256
.irc_b0:
    ADD A, H
    LD H, A
    POP DE                  ; D=count, E=color
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A                ; count * 8
    LD C, A
    LD B, 0
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

INIT_INFO_COLORS:
    ; Calm Monochrome UI: Soft Gray ($E1) default for frames, dividers, and static labels;
    ; Crisp White ($F1) ONLY for Title, Section Header, and live numeric values!
    LD HL, VRAM_PCT0 + $0400
    LD BC, 896
    LD A, $E1
    DI
    CALL VDP_FILLVM
    LD HL, VRAM_PCT1 + $0400
    LD BC, 896
    LD A, $E1
    CALL VDP_FILLVM
    EI

    ; Row 1: Title White (0..9), [60F] Gray (10..13)
    LD A, 1
    LD B, 0
    LD D, 10
    LD E, $F1
    CALL INFO_SET_ROW_COL

    ; Live numeric value columns (cols 6..13) in Crisp White ($F1) for clear hierarchy
    LD A, 3
    LD B, 6
    LD D, 8
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 4
    LD B, 6
    LD D, 8
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 6
    LD B, 6
    LD D, 8
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 8
    LD B, 6
    LD D, 8
    LD E, $F1
    CALL INFO_SET_ROW_COL

    ; Row 11: TILE LEGEND Header White ($F1)
    LD A, 11
    LD B, 0
    LD D, 14
    LD E, $F1
    CALL INFO_SET_ROW_COL
    RET

; Compute RAM address in RAM_INFO_B0/B1 for (B = x 0..111, C = y 0..127) -> HL
INFO_CALC_ADDR:
    LD A, C
    AND $38                 ; row_in_bank * 8
    RRCA
    RRCA
    RRCA                    ; row_in_bank (0..7)
    ADD A, A                ; *2
    LD E, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, A                ; *16
    SUB E                   ; *14 (0..98)
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F                 ; col (0..13)
    ADD A, E                ; local tile index (0..111)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *8 (0..888)
    LD A, C
    AND 7
    OR L
    LD L, A
    BIT 6, C                ; y >= 64 -> Bank 1 ($C400), else Bank 0 ($C000)
    LD A, RAM_INFO_B0 / 256
    JR Z, .ica0
    LD A, RAM_INFO_B1 / 256
.ica0:
    ADD A, H
    LD H, A
    RET

; Plot 1 slim-font char A at Info Window (B = x 0..111, C = y 0..127), advance B
INFO_PLOT_CHAR:
    SUB 32
    JR NC, .i1
    XOR A
.i1:
    CP 64
    JR C, .i2
    XOR A
.i2:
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
    CP 106
    JR NC, .idn
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.ir_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .ishd
    LD E, A
.ish:
    SRL H
    RR L
    DEC E
    JR NZ, .ish
.ishd:
    PUSH HL
    CALL INFO_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .inr
    LD A, B
    CP 104
    JR NC, .inr
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.inr:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .ir_lp
    POP BC
.idn:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

INFO_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL INFO_PLOT_CHAR
    POP HL
    INC HL
    JR INFO_DRAW_STR

INFO_DRAW_HLINE:
    ; Draw horizontal line across cols 1..12 at y=C, byte pattern A
    LD (TMP_5), A
    LD B, 8
    CALL INFO_CALC_ADDR
    LD B, 12
    LD DE, 8
    LD A, (TMP_5)
.ihl:
    LD (HL), A
    ADD HL, DE
    DJNZ .ihl
    RET

INFO_DRAW_ALL:
    ; Clear both 896B Info Window banks
    LD HL, RAM_INFO_B0
    LD DE, RAM_INFO_B0 + 1
    LD BC, 895
    LD (HL), 0
    LDIR
    LD HL, RAM_INFO_B1
    LD DE, RAM_INFO_B1 + 1
    LD BC, 895
    LD (HL), 0
    LDIR

    ; Outer top/bottom borders (y=2 & y=125) and section dividers (y=19, y=83)
    LD A, $FF
    LD C, 2
    CALL INFO_DRAW_HLINE
    LD A, $FF
    LD C, 125
    CALL INFO_DRAW_HLINE
    LD A, $AA
    LD C, 19
    CALL INFO_DRAW_HLINE
    LD A, $AA
    LD C, 83
    CALL INFO_DRAW_HLINE

    ; Row 0 embedded badge
    LD HL, STR_INFO_HDR
    LD B, 4
    LD C, 9
    CALL INFO_DRAW_STR
    LD HL, STR_60F
    LD B, 82
    LD C, 9
    CALL INFO_DRAW_STR

    ; Row 3: STAGE XX/68
    LD HL, STR_STAGE
    LD B, 6
    LD C, 25
    CALL INFO_DRAW_STR
    LD A, (G_STAGE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 52
    LD C, 25
    CALL INFO_DRAW_STR
    LD HL, STR_OF68
    CALL INFO_DRAW_STR

    ; Row 4: TIER [NOVICE]
    LD HL, STR_TIER
    LD B, 6
    LD C, 33
    CALL INFO_DRAW_STR
    CALL GET_TIER_STR
    LD B, 52
    LD C, 33
    CALL INFO_DRAW_STR

    ; Row 6: PUSH XXX/XXX
    LD HL, STR_PUSH
    LD B, 6
    LD C, 49
    CALL INFO_DRAW_STR
    LD HL, (G_PUSHES)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 52
    LD C, 49
    CALL INFO_DRAW_STR
    LD HL, STR_SLASH
    CALL INFO_DRAW_STR
    LD A, (STG_PAR)
    LD L, A
    LD H, 0
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    ; Row 7: STEPS XXX
    LD HL, STR_STEPS
    LD B, 6
    LD C, 57
    CALL INFO_DRAW_STR
    LD HL, (G_STEPS)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 52
    LD C, 57
    CALL INFO_DRAW_STR

    ; Row 8: CRATE X / X
    LD HL, STR_CRATE
    LD B, 6
    LD C, 65
    CALL INFO_DRAW_STR
    LD A, (G_BOX_OK)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, ' '
    LD (NUM_STR + 1), A
    LD A, '/'
    LD (NUM_STR + 2), A
    LD A, ' '
    LD (NUM_STR + 3), A
    LD A, (G_BOX_TOT)
    ADD A, '0'
    LD (NUM_STR + 4), A
    XOR A
    LD (NUM_STR + 5), A
    LD HL, NUM_STR
    LD B, 52
    LD C, 65
    CALL INFO_DRAW_STR

    ; Row 9: CLEAR XX/68
    LD HL, STR_CLEAR
    LD B, 6
    LD C, 73
    CALL INFO_DRAW_STR
    LD A, (G_CLR_CNT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 52
    LD C, 73
    CALL INFO_DRAW_STR
    LD HL, STR_OF68
    CALL INFO_DRAW_STR

    ; Row 11: LEGEND header + Row 12-13 labels beside real 8x8 icon tiles (cols 19 & 25 -> panel x=8 & 56)!
    LD HL, STR_LEGEND
    LD B, 6
    LD C, 89
    CALL INFO_DRAW_STR
    LD HL, STR_L_BOX
    LD B, 18
    LD C, 97
    CALL INFO_DRAW_STR
    LD HL, STR_L_GOAL
    LD B, 66
    LD C, 97
    CALL INFO_DRAW_STR
    LD HL, STR_L_LOCK
    LD B, 18
    LD C, 105
    CALL INFO_DRAW_STR
    LD HL, STR_L_WALL
    LD B, 66
    LD C, 105
    CALL INFO_DRAW_STR

    ; Row 14: UNDO + BGM status
    LD HL, STR_UBGM
    LD B, 6
    LD C, 113
    CALL INFO_DRAW_STR
    LD A, (G_BGM_ON)
    OR A
    LD HL, STR_ON
    JR NZ, .ib_o
    LD HL, STR_OFF
.ib_o:
    CALL INFO_DRAW_STR

    ; Upload Bank 0 (896B -> $0400) & Bank 1 (896B -> $0C00)
    LD HL, RAM_INFO_B0
    LD DE, VRAM_PGT0 + $0400
    LD BC, 896
    DI
    CALL VDP_LDIRVM
    LD HL, RAM_INFO_B1
    LD DE, VRAM_PGT1 + $0400
    LD BC, 896
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; BOTTOM MESSAGE WINDOW ENGINE (Bank 2: 256x64px, 4-Line 60-Col Typewriter!)
; ============================================================================
MSG_SET_ROW_COL:
    ; Set Bank 2 row A (0..7 -> screen rows 16..23) full 32 cols (256B) to color E
    LD H, A
    LD L, 0                 ; row * 256
    LD BC, VRAM_PCT2
    ADD HL, BC
    LD BC, 256
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

INIT_MSG_WINDOW:
    ; Calm Monochrome Message Window:
    ;   Rows 0..3, 5..7: Soft Gray ($E1)
    ;   Row 0 header cols 1..9 ('MESSAGE LOG'): Crisp White ($F1)
    ;   Row 4 (active newest typewriter line): Crisp White ($F1)
    LD HL, VRAM_PCT2
    LD BC, 2048
    LD A, $E1
    DI
    CALL VDP_FILLVM
    ; Highlight 'MESSAGE LOG' header (row 0 cols 1..9 -> 72B at VRAM_PCT2 + 8)
    LD HL, VRAM_PCT2 + 8
    LD BC, 72
    LD A, $F1
    CALL VDP_FILLVM
    EI
    ; Highlight active newest typewriter line (Bank 2 row 4) in Crisp White ($F1)
    LD A, 4
    LD E, $F1
    CALL MSG_SET_ROW_COL

    CALL MSG_REDRAW_CHROME
    CALL MSG_UPLOAD_ALL
    RET

MSG_REDRAW_CHROME:
    ; Clear 2048B Bank 2 mirror
    LD HL, RAM_MSG_PGT
    LD DE, RAM_MSG_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR

    ; Top horizontal line at y=3 (cols 0..31 -> $C803 + col*8)
    LD HL, RAM_MSG_PGT + 3
    LD B, 32
    LD DE, 8
.mt_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mt_lp

    ; Embedded header label "MESSAGE LOG" cleanly over left of row 0 (clear cols 1..9 first)
    LD HL, RAM_MSG_PGT + 8
    LD B, 72
.mcl:
    LD (HL), 0
    INC HL
    DJNZ .mcl
    LD HL, STR_MSG_HDR
    LD B, 10
    LD C, 1
    CALL MSG_DRAW_STR

    ; Subtle dotted divider at row 5 (y=44 -> $CD04 + col*8)
    LD HL, RAM_MSG_PGT + 5*256 + 4
    LD B, 32
    LD DE, 8
.md_lp:
    LD (HL), $AA
    ADD HL, DE
    DJNZ .md_lp

    ; Controls footer bar on row 6 (y=49)
    LD HL, STR_CONTROLS
    LD B, 6
    LD C, 49
    CALL MSG_DRAW_STR

    ; Bottom horizontal line at row 7 (y=60 -> $CF04 + col*8)
    LD HL, RAM_MSG_PGT + 7*256 + 4
    LD B, 32
    LD DE, 8
.mb_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mb_lp
    RET

; Plot 1 slim-font char A at Message Window (B = x 0..255, C = y 0..63), advance B
MSG_PLOT_CHAR:
    SUB 32
    JR NC, .m1
    XOR A
.m1:
    CP 64
    JR C, .m2
    XOR A
.m2:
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
    CP 250
    JR NC, .mdn
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.mr_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .mshd
    LD E, A
.msh:
    SRL H
    RR L
    DEC E
    JR NZ, .msh
.mshd:
    PUSH HL
    ; Bank 2 addr = RAM_MSG_PGT ($C800) + ((C >> 3) << 8) + (B & $F8) + (C & 7)
    LD A, C
    AND $38
    RRCA
    RRCA
    RRCA
    ADD A, RAM_MSG_PGT / 256
    LD H, A
    LD A, B
    AND $F8
    LD E, A
    LD A, C
    AND 7
    OR E
    LD L, A
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .mnr
    LD A, B
    CP 248
    JR NC, .mnr
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.mnr:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .mr_lp
    POP BC
.mdn:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

MSG_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL MSG_PLOT_CHAR
    POP HL
    INC HL
    JR MSG_DRAW_STR

MSG_UPLOAD_ALL:
    LD HL, VRAM_PGT2
    DI
    CALL VDP_SET_WR
    LD HL, RAM_MSG_PGT
    LD C, VDP_DATA
    LD D, 8                 ; 8 * 256 = 2048B
.mu_lp:
    LD B, 0
    OTIR
    DEC D
    JR NZ, .mu_lp
    EI
    RET

; Upload 16 bytes (2 adjacent tiles) for typewriter char at (B=x, C=y)
MSG_UPLOAD_16B:
    LD A, C
    AND $38
    RRCA
    RRCA
    RRCA
    LD D, A                 ; row 0..7
    LD A, B
    AND $F8
    LD L, A                 ; tile_col * 8
    LD A, D
    ADD A, VRAM_PGT2 / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, RAM_MSG_PGT / 256
    LD H, A
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

MSG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 180              ; shift lines 1..3 up to 0..2 (3 x 60B)
    LDIR
    POP HL
    LD DE, LOG_BUF_3
    LD BC, 59
.msc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .msc
    XOR A
    LD (DE), A
    RET

MSG_CLEAR_LINES:
    ; Clear rows 1..4 of RAM_MSG_PGT (4 x 256B = 1024B at $C900..$CCFF)
    LD HL, RAM_MSG_PGT + 256
    LD DE, RAM_MSG_PGT + 257
    LD BC, 1023
    LD (HL), 0
    LDIR
    RET

MSG_PUSH_INSTANT:
    CALL MSG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    CALL MSG_CLEAR_LINES
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 10
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 18
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 6
    LD C, 26
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_3
    LD B, 6
    LD C, 34
    CALL MSG_DRAW_STR
    ; Upload rows 1..4 (1024B -> VRAM_PGT2 + $0100)
    LD HL, RAM_MSG_PGT + 256
    LD DE, VRAM_PGT2 + 256
    LD BC, 1024
    DI
    CALL VDP_LDIRVM
    EI
    RET

MSG_PUSH:
    CALL MSG_SHIFT_IN
    CALL MSG_CLEAR_LINES
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 10
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 18
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 6
    LD C, 26
    CALL MSG_DRAW_STR
    LD HL, RAM_MSG_PGT + 256
    LD DE, VRAM_PGT2 + 256
    LD BC, 1024
    DI
    CALL VDP_LDIRVM
    EI
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 6
    LD (TW_X), A
    LD A, 34
    LD (TW_Y), A
    RET

MSG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ
    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_3
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD A, (TW_Y)
    LD C, A
    POP AF
    CALL MSG_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL MSG_UPLOAD_16B
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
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
; INPUTS, PSG, LOW-LEVEL HELPERS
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

.r5:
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

.r4:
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

.r3:
    LD A, 3
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r7
    LD A, 1
    LD (V_KEY_E), A

.r7:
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
    AND $0F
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
.s1:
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
.s3:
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
.s4:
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
.s5:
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
.s6:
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
TIER_START_TBL:
    DB 0, 11, 24, 41, 56

SOKO_MEL_LO:
    DB $55, $40, $2B, $40, $55, $71, $55, $7E
    DB $55, $40, $1F, $2B, $40, $55, $71, $97
SOKO_BASS_LO:
    DB $AA, $87, $71, $AA, $97, $7E, $71, $AA

STR_INFO_HDR:   DB "SOKOBAN 8X8", 0
STR_60F:        DB "[60F]", 0
STR_STAGE:      DB "STAGE", 0
STR_OF68:       DB "/68", 0
STR_TIER:       DB "TIER", 0
STR_PUSH:       DB "PUSH", 0
STR_SLASH:      DB "/", 0
STR_STEPS:      DB "STEPS", 0
STR_CRATE:      DB "CRATE", 0
STR_CLEAR:      DB "CLEAR", 0
STR_LEGEND:     DB "TILE LEGEND", 0
STR_L_BOX:      DB "CRATE", 0
STR_L_GOAL:     DB "GOAL", 0
STR_L_LOCK:     DB "LOCK", 0
STR_L_WALL:     DB "WALL", 0
STR_UBGM:       DB "UNDO:512 BGM:", 0
STR_ON:         DB "ON", 0
STR_OFF:        DB "OFF", 0

STR_T0:         DB "[NOVICE]", 0
STR_T1:         DB "[NORMAL]", 0
STR_T2:         DB "[TRICKY]", 0
STR_T3:         DB "[EXPERT]", 0
STR_T4:         DB "[MASTER]", 0

STR_MSG_HDR:    DB "MESSAGE LOG", 0
STR_CONTROLS:   DB "[ARROWS]MOVE [Z]UNDO [X]RETRY [Q/E]STG [M]BGM [ESC]MENU", 0

MSG_T0:         DB "> WELCOME TO SOKOBAN 8X8 (68 CURATED STAGES)!", 0
MSG_T1:         DB "> [LEFT/RIGHT] PICK STAGE 01-68, [UP/DOWN] TIER.", 0
MSG_T2:         DB "> PUSH ALL YELLOW CRATES ONTO THE RED TARGET PADS.", 0
MSG_T3:         DB "> PRESS [Z / SPACE] TO START THE SELECTED WAREHOUSE!", 0

MSG_P1:         DB "> WAREHOUSE READY! AIM FOR OPTIMAL PAR PUSHES.", 0
MSG_P2:         DB "> USE [Z] FOR 512-STEP UNDO OR [X] TO INSTANT RETRY.", 0
MSG_GOAL_OK:    DB "> NICE! CRATE LOCKED ONTO TARGET PAD!", 0
MSG_RETRY:      DB "> WAREHOUSE RESET! TRY A FRESH ROUTE.", 0
MSG_STG_CHG:    DB "> LOADED NEW WAREHOUSE STAGE!", 0
MSG_NEXT_STG:   DB "> MOVING TO NEXT WAREHOUSE STAGE! GOOD LUCK!", 0
MSG_BGM_ON:     DB "> WAREHOUSE 2CH PSG BGM: ENABLED.", 0
MSG_BGM_OFF:    DB "> WAREHOUSE 2CH PSG BGM: MUTED.", 0
MSG_CLR_PAR:    DB "> STAGE CLEAR!! OPTIMAL *PAR PUSH* ACHIEVED!!", 0
MSG_CLR_OK:     DB "> STAGE CLEAR!! ALL CRATES LOCKED IN PLACE!", 0
MSG_CLR_NEXT:   DB "> PRESS [Z/SPACE] NEXT STAGE, [X] RETRY, [ESC] MENU.", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
DATA_SGT:
    INCBIN "build/soko_assets/soko8_sgt.bin"
DATA_STAGES:
    INCBIN "build/soko_assets/soko_stages.bin"

    ORG $8000
DATA_PGT:
    INCBIN "build/soko_assets/soko8_pgt.bin"
DATA_PCT:
    INCBIN "build/soko_assets/soko8_pct.bin"
"""


def build_sokoban_8x8():
    src = make_sokoban_8x8_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_sokoban_8x8.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_sokoban_8x8.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_sokoban_8x8.rom: {len(rom)}B (used {used}B / 32768B = {used/32768*100:.1f}%)")


if __name__ == "__main__":
    build_sokoban_8x8()
