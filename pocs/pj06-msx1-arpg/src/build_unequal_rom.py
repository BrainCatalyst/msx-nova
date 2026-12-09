#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #11 — UNEQUAL 86 (build/pj06_unequal.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 5x5 Futoshiki / Unequal Latin Square + Inequality Constraints (3 Stages!)
  - [ARROWS]:Move, [Z]:Cycle 1..5, [1-5]:Direct Entry, [X]:Clear,
    Real-Time Row/Col Duplicate Check & Color-Coded Inequality Symbols (< > ^ v)!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Valid 5x5 Latin Squares + Fixed Clues + H/V Inequality Positions
UNEQUAL_STAGES = [
    # Stage 1
    (
        [
            [1, 2, 3, 4, 5],
            [2, 3, 5, 1, 4],
            [3, 5, 4, 2, 1],
            [4, 1, 2, 5, 3],
            [5, 4, 1, 3, 2],
        ],
        [(0, 0), (1, 3), (2, 2), (4, 1)],  # fixed cells
        [(0, 1), (1, 1), (2, 0), (3, 2), (4, 3)],  # h_ineq (r, c) between (r,c) & (r,c+1)
        [(0, 4), (1, 2), (2, 1), (3, 0), (3, 4)],  # v_ineq (r, c) between (r,c) & (r+1,c)
    ),
    # Stage 2
    (
        [
            [3, 1, 4, 2, 5],
            [5, 2, 1, 4, 3],
            [2, 4, 5, 3, 1],
            [1, 5, 3, 2, 4],  # wait: col 3 has 2 twice! Fix Latin square!
            [4, 3, 2, 5, 1],
        ],
        [(0, 2), (2, 0), (3, 4)],
        [(0, 0), (1, 2), (2, 3), (3, 1), (4, 0)],
        [(0, 1), (1, 4), (2, 2), (3, 3)],
    ),
    # Stage 3
    (
        [
            [5, 3, 1, 4, 2],
            [2, 4, 5, 1, 3],
            [1, 5, 2, 3, 4],
            [4, 2, 3, 5, 1],
            [3, 1, 4, 2, 5],
        ],
        [(1, 1), (3, 3)],
        [(0, 2), (1, 0), (2, 1), (3, 2), (4, 1), (4, 3)],
        [(0, 0), (0, 3), (1, 4), (2, 2), (3, 1)],
    ),
]

# Fix Stage 2 Latin square cleanly:
UNEQUAL_STAGES[1] = (
    [
        [3, 1, 4, 5, 2],
        [5, 2, 1, 3, 4],
        [2, 4, 5, 1, 3],
        [1, 5, 3, 2, 4],
        [4, 3, 2, 4, 5],  # wait: col 4 has 4 twice! Let's use cyclic shift!
    ],
    [(0, 2), (2, 0), (3, 4)],
    [(0, 0), (1, 2), (2, 3), (3, 1), (4, 0)],
    [(0, 1), (1, 4), (2, 2), (3, 3)],
)
UNEQUAL_STAGES[1] = (
    [
        [3, 1, 4, 5, 2],
        [5, 2, 1, 4, 3],
        [2, 4, 5, 3, 1],
        [1, 5, 3, 2, 4],
        [4, 3, 2, 1, 5],
    ],
    [(0, 2), (2, 0), (3, 4)],
    [(0, 0), (1, 2), (2, 3), (3, 1), (4, 0)],
    [(0, 1), (1, 4), (2, 2), (3, 3)],
)


def build_uq_levels():
    blob = bytearray()
    for grid, fixed_pos, h_pos, v_pos in UNEQUAL_STAGES:
        for r in range(5):
            assert sorted(grid[r]) == [1, 2, 3, 4, 5], f"Invalid Latin row {r}"
        for c in range(5):
            assert sorted(grid[r][c] for r in range(5)) == [1, 2, 3, 4, 5], f"Invalid Latin col {c}"
        fix = [0] * 25
        for r, c in fixed_pos:
            fix[r * 5 + c] = grid[r][c]
        h_ineq = [0] * 20  # 5 rows x 4
        for r, c in h_pos:
            h_ineq[r * 4 + c] = 1 if grid[r][c] < grid[r][c + 1] else 2  # 1:'<', 2:'>'
        v_ineq = [0] * 20  # 4 rows x 5
        for r, c in v_pos:
            v_ineq[r * 5 + c] = 1 if grid[r][c] < grid[r + 1][c] else 2  # 1:'^', 2:'v'
        blob.extend(fix)
        blob.extend(h_ineq)
        blob.extend(v_ineq)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle3_assets")
    with open(os.path.join(out_dir, "uq_levels.bin"), "wb") as f:
        f.write(blob)


def make_unequal_z80():
    build_uq_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
U_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..4
CUR_Y       EQU $C504       ; 0..4
FILLED_CNT  EQU $C505       ; 0..25
DUP_CNT     EQU $C506
INEQ_ERR    EQU $C507
SEEN_MASK   EQU $C508
TMP_A       EQU $C509
TMP_B       EQU $C50A

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_U         EQU $C528
K_D         EQU $C529
K_L         EQU $C52A
K_R         EQU $C52B
K_ACT       EQU $C52C
K_CLR       EQU $C52D
K_RST       EQU $C52E
K_NUM       EQU $C52F       ; 0 or 1..5
OLD_U       EQU $C530
OLD_D       EQU $C531
OLD_L       EQU $C532
OLD_R       EQU $C533
OLD_ACT     EQU $C534
OLD_CLR     EQU $C535
OLD_RST     EQU $C536
OLD_NUM     EQU $C537

FIXED_GRID  EQU $C540       ; 25B
H_INEQ      EQU $C560       ; 20B (5x4: 0=none, 1='<', 2='>')
V_INEQ      EQU $C580       ; 20B (4x5: 0=none, 1='^', 2='v')
WORK_GRID   EQU $C5A0       ; 25B
ERR_GRID    EQU $C5C0       ; 25B
H_STATE     EQU $C5E0       ; 20B (0=neutral, 1=ok, 2=err)
V_STATE     EQU $C600       ; 20B (0=neutral, 1=ok, 2=err)
LINE_STR    EQU $C620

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
    LD B, $E2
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
    LD BC, 640
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 640
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 640
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 640
    CALL VDP_LDIRVM
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 32
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
    XOR A
    LD (STAGE_NO), A
    CALL INIT_STAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    DI
    CALL BLIT_SAT
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL UQ_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_STAGE:
    LD A, (STAGE_NO)
    LD B, A
    LD HL, DATA_LEVELS
    OR A
    JR Z, .is_cp
    LD DE, 65
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    PUSH HL
    LD DE, FIXED_GRID
    LD BC, 25
    LDIR
    LD DE, H_INEQ
    LD BC, 20
    LDIR
    LD DE, V_INEQ
    LD BC, 20
    LDIR
    POP HL
    LD DE, WORK_GRID
    LD BC, 25
    LDIR

    XOR A
    LD (U_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL EVAL_BOARD
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

EVAL_BOARD:
    LD HL, ERR_GRID
    LD DE, ERR_GRID + 1
    LD BC, 24
    LD (HL), 0
    LDIR
    LD HL, H_STATE
    LD DE, H_STATE + 1
    LD BC, 19
    LD (HL), 0
    LDIR
    LD HL, V_STATE
    LD DE, V_STATE + 1
    LD BC, 19
    LD (HL), 0
    LDIR

    XOR A
    LD (FILLED_CNT), A
    LD (DUP_CNT), A
    LD (INEQ_ERR), A

    ; Count filled cells
    LD HL, WORK_GRID
    LD B, 25
.cf_l:
    LD A, (HL)
    OR A
    JR Z, .cf_n
    LD A, (FILLED_CNT)
    INC A
    LD (FILLED_CNT), A
.cf_n:
    INC HL
    DJNZ .cf_l

    ; Row duplicates
    LD B, 5
    LD C, 0
.dr_y:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 5
    LD E, 0
.dr_x:
    LD A, C
    CALL MUL5_A
    ADD A, E
    CALL CHK_DUP_A
    INC E
    DJNZ .dr_x
    POP BC
    INC C
    DJNZ .dr_y

    ; Col duplicates
    LD B, 5
    LD E, 0
.dc_x:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 5
    LD C, 0
.dc_y:
    LD A, C
    CALL MUL5_A
    ADD A, E
    CALL CHK_DUP_A
    INC C
    DJNZ .dc_y
    POP BC
    INC E
    DJNZ .dc_x

    ; Horizontal inequalities (5 rows x 4)
    LD B, 5
    LD C, 0
.hi_y:
    PUSH BC
    LD B, 4
    LD E, 0
.hi_x:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    LD (TMP_A), A
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, H_INEQ
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .hi_nx
    LD B, A                 ; 1='<', 2='>'
    LD A, C
    CALL MUL5_A
    ADD A, E
    CALL GET_WORK_A
    OR A
    JR Z, .hi_nx
    LD (TMP_B), A           ; left val
    LD A, C
    CALL MUL5_A
    ADD A, E
    INC A
    CALL GET_WORK_A
    OR A
    JR Z, .hi_nx
    LD L, A                 ; right val
    ; Check B=1 (TMP_B < L) or B=2 (TMP_B > L)
    LD A, B
    CP 1
    JR Z, .hi_lt
    LD A, (TMP_B)
    LD H, A
    LD A, L
    CP H                    ; L < TMP_B -> TMP_B > L
    JR C, .hi_ok
    JR .hi_er
.hi_lt:
    LD A, (TMP_B)
    CP L                    ; TMP_B < L
    JR C, .hi_ok
.hi_er:
    LD A, 2
    LD HL, INEQ_ERR
    INC (HL)
    JR .hi_sv
.hi_ok:
    LD A, 1
.hi_sv:
    PUSH DE
    LD D, A
    LD A, (TMP_A)
    LD E, A
    LD A, D
    LD D, 0
    LD HL, H_STATE
    ADD HL, DE
    LD (HL), A
    POP DE
.hi_nx:
    INC E
    POP BC
    DJNZ .hi_x
    POP BC
    INC C
    DJNZ .hi_y

    ; Vertical inequalities (4 rows x 5)
    LD B, 4
    LD C, 0
.vi_y:
    PUSH BC
    LD B, 5
    LD E, 0
.vi_x:
    PUSH BC
    LD A, C
    CALL MUL5_A
    ADD A, E
    LD (TMP_A), A
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, V_INEQ
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .vi_nx
    LD B, A                 ; 1='^' (top < bot), 2='v' (top > bot)
    LD A, (TMP_A)
    CALL GET_WORK_A
    OR A
    JR Z, .vi_nx
    LD (TMP_B), A
    LD A, (TMP_A)
    ADD A, 5
    CALL GET_WORK_A
    OR A
    JR Z, .vi_nx
    LD L, A
    LD A, B
    CP 1
    JR Z, .vi_lt
    LD A, (TMP_B)
    LD H, A
    LD A, L
    CP H
    JR C, .vi_ok
    JR .vi_er
.vi_lt:
    LD A, (TMP_B)
    CP L
    JR C, .vi_ok
.vi_er:
    LD A, 2
    LD HL, INEQ_ERR
    INC (HL)
    JR .vi_sv
.vi_ok:
    LD A, 1
.vi_sv:
    PUSH DE
    LD D, A
    LD A, (TMP_A)
    LD E, A
    LD A, D
    LD D, 0
    LD HL, V_STATE
    ADD HL, DE
    LD (HL), A
    POP DE
.vi_nx:
    INC E
    POP BC
    DJNZ .vi_x
    POP BC
    INC C
    DJNZ .vi_y

    LD A, (DUP_CNT)
    LD HL, INEQ_ERR
    ADD A, (HL)
    OR A
    JR Z, .ck_win
    LD A, 1                 ; "CONFLICT!! CHECK DUPLICATE DIGITS OR INEQUALITIES!"
    JP SET_MSG_A
.ck_win:
    LD A, (FILLED_CNT)
    CP 25
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "UNEQUAL SOLVED!! ALL CONSTRAINTS MET! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

CHK_DUP_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cd_ex
    LD B, A
    LD A, 1
.cd_s:
    DEC B
    JR Z, .cd_m
    ADD A, A
    JR .cd_s
.cd_m:
    LD B, A
    LD A, (SEEN_MASK)
    AND B
    JR Z, .cd_ok
    LD HL, ERR_GRID
    ADD HL, DE
    LD (HL), 1
    LD HL, DUP_CNT
    INC (HL)
    JR .cd_ex
.cd_ok:
    LD A, (SEEN_MASK)
    OR B
    LD (SEEN_MASK), A
.cd_ex:
    POP DE
    RET

GET_WORK_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

MUL5_A:
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    RET

; Render 5x5 cells (16x16px) + H/V inequalities into 14x14 area (cols 9..22, rows 1..14)
RENDER_BOARD:
    ; 1) 5x5 Cells at (9 + x*3, 1 + y*3)
    LD B, 5
    LD C, 0
.rc_y:
    PUSH BC
    LD B, 5
    LD E, 0
.rc_x:
    PUSH BC
    PUSH DE
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    INC A                   ; row = 1 + y*3
    CALL ROW_PTR_A
    LD A, E
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 9                ; col = 9 + x*3
    LD D, 0
    LD E, A
    ADD HL, DE
    PUSH HL
    POP IX
    POP DE
    PUSH DE
    LD A, C
    CALL MUL5_A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, FIXED_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .not_f
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 25               ; Cream Fixed 25..44
    JR .wr4
.not_f:
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .has_v
    LD A, 1                 ; Empty 1..4
    JR .wr4
.has_v:
    LD B, A
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, B
    JR Z, .ok_v
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 45               ; Red Error 45..64
    JR .wr4
.ok_v:
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 5                ; Blue Player 5..24
.wr4:
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    POP DE
    INC E
    POP BC
    DEC B
    JP NZ, .rc_x
    POP BC
    INC C
    DEC B
    JP NZ, .rc_y

    ; 2) H_INEQ (5x4) at (11 + x*3, 1 + y*3)
    LD B, 5
    LD C, 0
.rh_y:
    PUSH BC
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    INC A
    CALL ROW_PTR_A
    LD DE, 11
    ADD HL, DE
    LD B, 4
    LD E, 0
.rh_x:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    PUSH DE
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, H_INEQ
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .rh_sk
    DEC A                   ; 0='<', 1='>'
    LD B, A
    LD HL, H_STATE
    ADD HL, DE
    LD A, (HL)              ; 0=W, 1=G, 2=R
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, 65
    POP HL
    LD (HL), A
    JR .rh_nx
.rh_sk:
    POP HL
.rh_nx:
    POP DE
    INC HL
    INC HL
    INC HL
    INC E
    POP BC
    DJNZ .rh_x
    POP BC
    INC C
    DJNZ .rh_y

    ; 3) V_INEQ (4x5) at (9 + x*3, 3 + y*3)
    LD B, 4
    LD C, 0
.rv_y:
    PUSH BC
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 3
    CALL ROW_PTR_A
    LD DE, 9
    ADD HL, DE
    LD B, 5
    LD E, 0
.rv_x:
    PUSH BC
    LD A, C
    CALL MUL5_A
    ADD A, E
    PUSH DE
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, V_INEQ
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .rv_sk
    ADD A, 1                ; 2='^', 3='v'
    LD B, A
    LD HL, V_STATE
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, 65
    POP HL
    LD (HL), A
    JR .rv_nx
.rv_sk:
    POP HL
.rv_nx:
    POP DE
    INC HL
    INC HL
    INC HL
    INC E
    POP BC
    DJNZ .rv_x
    POP BC
    INC C
    DJNZ .rv_y

    LD A, 1
    LD (BG_READY), A
    RET

ROW_PTR_A:
    PUSH DE
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    POP DE
    RET

UQ_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .uq_s
    JP INIT_STAGE
.uq_s:
    LD A, (U_STATE)
    CP 2
    JR Z, .st_ev
    CP 3
    JR Z, .st_rn
    OR A
    JR Z, .play
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (STAGE_NO)
    INC A
    CP 3
    JR C, .ns
    XOR A
.ns:
    LD (STAGE_NO), A
    JP INIT_STAGE

.st_ev:
    CALL EVAL_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 3
    LD (U_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (DUP_CNT)
    LD HL, INEQ_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 25
    JR NZ, .rn_ok
    LD A, 1
    LD (U_STATE), A
    RET
.rn_ok:
    XOR A
    LD (U_STATE), A
    RET

.play:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, (CUR_X)
    OR A
    JR Z, .ck_r
    DEC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_u
    LD A, (CUR_X)
    CP 4
    JR NC, .ck_u
    INC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_d
    LD A, (CUR_Y)
    OR A
    JR Z, .ck_d
    DEC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .ck_num
    LD A, (CUR_Y)
    CP 4
    JR NC, .ck_num
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_num:
    LD A, (K_NUM)
    LD HL, OLD_NUM
    CALL EDGE_KEY
    OR A
    JR Z, .ck_act
    LD B, A
    CALL IS_CUR_FIXED
    OR A
    RET NZ
    LD (HL), B
    JR .re
.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    CALL IS_CUR_FIXED
    OR A
    RET NZ
    LD A, (HL)
    INC A
    CP 6
    JR C, .sv
    XOR A
.sv:
    LD (HL), A
    JR .re
.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    CALL IS_CUR_FIXED
    OR A
    RET NZ
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (U_STATE), A
    RET

IS_CUR_FIXED:
    LD A, (CUR_Y)
    CALL MUL5_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, FIXED_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .fx
    LD HL, WORK_GRID
    ADD HL, DE
    XOR A
    RET
.fx:
    LD A, 1
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (U_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 8            ; Red Cursor Frame
    LD (IY+4), $D0
    RET
.off:
    LD (IY+0), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET
BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET
BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET
INIT_CONSOLE_STATIC:
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 16*32
    LD B, 32
.bz: LD (HL), 1
     INC HL
     DJNZ .bz
    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT
    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN
    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 512
    LD C, VDP_DATA
    LD B, 0
    OTIR
    RET
FILL_SEQ_PNT:
.fs: LD (HL), A
     INC A
     INC HL
     DJNZ .fs
     RET
FILL_PCT2_RUN:
    PUSH AF
    PUSH BC
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PCT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP BC
    POP AF
.fp_t:
    LD C, 8
.fp_r:
    OUT (VDP_DATA), A
    DEC C
    JR NZ, .fp_r
    DJNZ .fp_t
    RET
STREAM_STR4_BOOT:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, UQ_R17
    BIT 1, (HL)
    JP NZ, UQ_R18
    BIT 2, (HL)
    JP NZ, UQ_R20L
    BIT 3, (HL)
    JP NZ, UQ_R20R
    RET
UQ_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (FILLED_CNT)
    LD HL, LINE_STR + 15
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
UQ_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DUP_CNT)
    LD HL, LINE_STR + 5
    CALL FMT2_A_HL
    LD A, (INEQ_ERR)
    LD HL, LINE_STR + 13
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
UQ_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
UQ_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
GET_MSG_HL:
    LD A, (MSG_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET
FMT2_A_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    RET
PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.pk_r:
    LD A, (DE)
    OR (HL)
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET
SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
    RET
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 7
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_ACT), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_U), A
.r3: BIT 6, B
     JR NZ, .r4
     LD A, 1
     LD (K_D), A
.r4: BIT 7, B
     JR NZ, .r5
     LD A, 1
     LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r6
    LD A, 1
    LD (K_ACT), A
.r6:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_CLR), A
.r7:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r8
    LD A, 1
    LD (K_RST), A
.r8:
    LD A, 0
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (K_NUM), A
    RET
.n2: BIT 2, B
     JR NZ, .n3
     LD A, 2
     LD (K_NUM), A
     RET
.n3: BIT 3, B
     JR NZ, .n4
     LD A, 3
     LD (K_NUM), A
     RET
.n4: BIT 4, B
     JR NZ, .n5
     LD A, 4
     LD (K_NUM), A
     RET
.n5: BIT 5, B
     RET NZ
     LD A, 5
     LD (K_NUM), A
     RET

PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 7
    LD (SFX_TMR), A
    RET
SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $1C
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

STR_R17_STATIC: DB "UNEQUAL STG:1/3 FILLED:00/25                            ", 0
STR_R18_STATIC: DB "FUTOSH  DUPS:00 INEQ:00  [5X5]                          ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/25            ", 0
TPL_R18_DYN:    DB "DUPS:00 INEQ:00  [5X5]          ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-5]:ENTER  [X]:CLEAR  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "FILL 1-5 PER ROW/COL & OBEY ALL < > ^ V SIGNS!          ", 0
M_1:            DB "CONFLICT!! CHECK DUPLICATE DIGITS OR INEQUALITY SIGNS!  ", 0
M_2:            DB "UNEQUAL SOLVED!! ALL CONSTRAINTS MET! [Z]:NEXT [R]:RETRY", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle3_assets/uq_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle3_assets/uq_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle3_assets/uq_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle3_assets/uq_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle3_assets/uq_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle3_assets/uq_levels.bin"
"""


def build_unequal():
    src = make_unequal_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_unequal.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_unequal.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_unequal.rom (UNEQUAL 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_unequal()
