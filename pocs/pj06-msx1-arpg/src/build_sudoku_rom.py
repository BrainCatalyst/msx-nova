#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #5 — SUDOKU 86 / SOLO (build/pj06_sudoku.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 9x9 Sudoku / Solo w/ Bold 3x3 Dividers & Color-Coded Fixed(Yellow) / Input(Blue) / Conflict(Red)!
  - 3 Verified Classic Puzzles, [ARROWS]:Move, [Z]:Cycle 1..9, [1-9]:Direct Entry, [X]:Clear,
    Real-Time Row/Col/3x3 Duplicate Check & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Classic 9x9 Sudoku Puzzles (verified 100% valid & solvable at build time!)
SUDOKU_PUZZLES = [
    # Stage 1 (Easy/Classic)
    [
        "530070000",
        "600195000",
        "098000060",
        "800060003",
        "400803001",
        "700020006",
        "060000280",
        "000419005",
        "000080079",
    ],
    # Stage 2 (Medium)
    [
        "000260701",
        "680070090",
        "190004500",
        "820100040",
        "004602900",
        "050003028",
        "009300074",
        "040050036",
        "703018000",
    ],
    # Stage 3 (Hard)
    [
        "020608000",
        "580009700",
        "000040000",
        "370000500",
        "600000004",
        "008000013",
        "000020000",
        "009800036",
        "000306090",
    ],
]


def verify_sudoku(rows):
    g = [[int(ch) for ch in r] for r in rows]
    # Check initial clues have no conflicts & verify a full solution exists!
    for r in range(9):
        vals = [g[r][c] for c in range(9) if g[r][c] != 0]
        assert len(vals) == len(set(vals)), f"Row {r} duplicate"
    for c in range(9):
        vals = [g[r][c] for r in range(9) if g[r][c] != 0]
        assert len(vals) == len(set(vals)), f"Col {c} duplicate"
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            vals = [g[br + dr][bc + dc] for dr in range(3) for dc in range(3) if g[br + dr][bc + dc] != 0]
            assert len(vals) == len(set(vals)), f"Box {(br,bc)} duplicate"

    def solve():
        best = None
        best_cands = None
        for r in range(9):
            for c in range(9):
                if g[r][c] == 0:
                    used = set(g[r]) | {g[rr][c] for rr in range(9)} | {
                        g[(r // 3) * 3 + dr][(c // 3) * 3 + dc] for dr in range(3) for dc in range(3)
                    }
                    cands = [d for d in range(1, 10) if d not in used]
                    if not cands:
                        return False
                    if best is None or len(cands) < len(best_cands):
                        best, best_cands = (r, c), cands
        if best is None:
            return True
        r, c = best
        for d in best_cands:
            g[r][c] = d
            if solve():
                return True
            g[r][c] = 0
        return False

    assert solve(), "Unsolvable Sudoku puzzle"
    return [int(ch) for r in rows for ch in r]


def build_sudoku_levels():
    blob = bytearray()
    for puz in SUDOKU_PUZZLES:
        blob.extend(verify_sudoku(puz))
    out_dir = os.path.join(BASE_DIR, "build", "puzzle1_assets")
    with open(os.path.join(out_dir, "su_levels.bin"), "wb") as f:
        f.write(blob)


def make_sudoku_z80():
    build_sudoku_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
S_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED
CUR_X       EQU $C503       ; 0..8
CUR_Y       EQU $C504       ; 0..8
FILLED_CNT  EQU $C505       ; 0..81
ERR_CNT     EQU $C506
TMP_X       EQU $C507
TMP_Y       EQU $C508
TMP_V       EQU $C509
BOX_X0      EQU $C50A
BOX_Y0      EQU $C50B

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
K_NUM       EQU $C52F       ; 0 or 1..9 direct digit key
OLD_U       EQU $C530
OLD_D       EQU $C531
OLD_L       EQU $C532
OLD_R       EQU $C533
OLD_ACT     EQU $C534
OLD_CLR     EQU $C535
OLD_RST     EQU $C536
OLD_NUM     EQU $C537

FIXED_GRID  EQU $C540       ; 81B (0=editable, 1..9=given)
WORK_GRID   EQU $C5A0       ; 81B (0=empty, 1..9=current)
ERR_GRID    EQU $C600       ; 81B (0=ok, 1=conflict)
LINE_STR    EQU $C660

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
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 320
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
    CALL SU_UPDATE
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
    LD DE, 81
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    PUSH HL
    LD DE, FIXED_GRID
    LD BC, 81
    LDIR
    POP HL
    LD DE, WORK_GRID
    LD BC, 81
    LDIR

    XOR A
    LD (S_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    ; Pre-clear RAM_PNT & draw 3x3 bold dividers once per stage!
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 5*32 + 10
    LD B, 11
.hd1: LD (HL), 3
      INC HL
      DJNZ .hd1
    LD HL, RAM_PNT + 9*32 + 10
    LD B, 11
.hd2: LD (HL), 3
      INC HL
      DJNZ .hd2
    LD B, 11
    LD HL, RAM_PNT + 2*32 + 13
    LD DE, 32
.vd1: LD (HL), 2
      ADD HL, DE
      DJNZ .vd1
    LD B, 11
    LD HL, RAM_PNT + 2*32 + 17
.vd2: LD (HL), 2
      ADD HL, DE
      DJNZ .vd2
    LD A, 4
    LD (RAM_PNT + 5*32 + 13), A
    LD (RAM_PNT + 5*32 + 17), A
    LD (RAM_PNT + 9*32 + 13), A
    LD (RAM_PNT + 9*32 + 17), A

    CALL EVAL_ONLY
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

EVAL_ONLY:
    CALL EVAL_PASS1
    JP EVAL_PASS2

EVAL_PASS1:
    LD HL, ERR_GRID
    LD DE, ERR_GRID + 1
    LD BC, 80
    LD (HL), 0
    LDIR
    ; Clear ROW_CNT(81), COL_CNT(81), BOX_CNT(81) -> 279B at $C690..$C7A7!
    LD HL, $C690
    LD DE, $C691
    LD BC, 279
    LD (HL), 0
    LDIR
    XOR A
    LD (FILLED_CNT), A
    LD (ERR_CNT), A

    ; Pass 1 (O(81)): tally ROW_CNT, COL_CNT, BOX_CNT (C=y, E=x preserved!)
    LD B, 9
    LD C, 0
.p1_y:
    PUSH BC
    LD A, C
    CALL MUL9_A
    LD (BOX_X0), A          ; ROW_BASE = y*9
    LD A, C
    CALL DIV3_MUL3_A
    LD (BOX_Y0), A          ; BOX_ROW_BASE = (y/3)*3
    LD B, 9
    LD E, 0
.p1_x:
    PUSH BC
    LD A, (BOX_X0)
    ADD A, E
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, WORK_GRID
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .p1_nx
    DEC A                   ; d = val - 1 (0..8)
    LD (TMP_V), A
    LD HL, FILLED_CNT
    INC (HL)
    ; ROW_CNT[ROW_BASE + d]++
    LD A, (BOX_X0)
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, $C690
    ADD HL, DE
    INC (HL)
    ; COL_CNT[E*9 + d]++
    POP DE
    PUSH DE
    LD A, E
    CALL MUL9_A
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    LD DE, $C6F0
    ADD HL, DE
    INC (HL)
    ; BOX_CNT[(BOX_ROW_BASE + x/3)*9 + d]++
    POP DE
    LD A, E
    CP 3
    JR C, .p1_b0
    CP 6
    JR C, .p1_b1
    LD A, 2
    JR .p1_b2
.p1_b0: XOR A
        JR .p1_b2
.p1_b1: LD A, 1
.p1_b2:
    LD HL, BOX_Y0
    ADD A, (HL)
    CALL MUL9_A
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, $C750
    ADD HL, DE
    INC (HL)
    POP DE
.p1_nx:
    INC E
    POP BC
    DJNZ .p1_x
    POP BC
    INC C
    DJNZ .p1_y
    RET

EVAL_PASS2:
    ; Pass 2 (O(81)): mark ERR_GRID if any count >= 2!
    LD B, 9
    LD C, 0
.p2_y:
    PUSH BC
    LD A, C
    CALL MUL9_A
    LD (BOX_X0), A
    LD A, C
    CALL DIV3_MUL3_A
    LD (BOX_Y0), A
    LD B, 9
    LD E, 0
.p2_x:
    PUSH BC
    LD A, (BOX_X0)
    ADD A, E
    LD (TMP_X), A
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, WORK_GRID
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .p2_nx
    DEC A
    LD (TMP_V), A
    LD A, (BOX_X0)
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, $C690
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 2
    JR NC, .p2_err
    LD A, E
    CALL MUL9_A
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, $C6F0
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 2
    JR NC, .p2_err
    LD A, E
    CP 3
    JR C, .p2_b0
    CP 6
    JR C, .p2_b1
    LD A, 2
    JR .p2_b2
.p2_b0: XOR A
        JR .p2_b2
.p2_b1: LD A, 1
.p2_b2:
    LD HL, BOX_Y0
    ADD A, (HL)
    CALL MUL9_A
    LD HL, TMP_V
    ADD A, (HL)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, $C750
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 2
    JR C, .p2_nx
.p2_err:
    LD A, (TMP_X)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, ERR_GRID
    ADD HL, DE
    POP DE
    LD (HL), 1
    LD HL, ERR_CNT
    INC (HL)
.p2_nx:
    INC E
    POP BC
    DEC B
    JP NZ, .p2_x
    POP BC
    INC C
    DEC B
    JP NZ, .p2_y

    LD A, (ERR_CNT)
    OR A
    JR Z, .ck_s
    LD A, 1                 ; "DUPLICATE DIGIT IN ROW, COL, OR 3X3 BOX!"
    JP SET_MSG_A
.ck_s:
    LD A, (FILLED_CNT)
    CP 81
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "SUDOKU SOLVED!! ALL 81 CELLS VALID! [Z]:NEXT [R]:RETRY"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

; Returns A = (C/3)*3 + (E/3) (preserves C, E!)
CALC_BOX_A:
    LD A, C
    CALL DIV3_MUL3_A
    LD B, A
    LD A, E
    CP 3
    JR C, .cb0
    CP 6
    JR C, .cb1
    LD A, 2
    ADD A, B
    RET
.cb0: LD A, B
      RET
.cb1: LD A, B
      INC A
      RET

DIV3_MUL3_A:
    CP 3
    JR C, .d0
    CP 6
    JR C, .d3
    LD A, 6
    RET
.d0: XOR A
     RET
.d3: LD A, 3
     RET

GET_WORK_A:
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, WORK_GRID
    ADD HL, DE
    POP DE
    LD A, (HL)
    RET

MUL9_A:
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, D
    RET

; Render 81 Sudoku cells fast via SU_ROW_PTRS + SU_COL_OFF + linear cell_idx!
RENDER_BOARD:
    XOR A
    LD (TMP_V), A           ; cell_idx = 0..80
    LD B, 9
    LD C, 0                 ; y = 0..8
.rb_y:
    PUSH BC
    LD A, C
    ADD A, A
    LD L, A
    LD H, 0
    LD DE, SU_ROW_PTRS
    ADD HL, DE
    LD A, (HL)
    LD (TMP_X), A
    INC HL
    LD A, (HL)
    LD (TMP_Y), A           ; (TMP_X/TMP_Y) = row base ptr in RAM_PNT

    LD B, 9
    LD C, 0                 ; x = 0..8
.rb_x:
    PUSH BC
    LD A, (TMP_V)
    LD E, A
    LD D, 0
    INC A
    LD (TMP_V), A
    LD HL, FIXED_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .not_fix
    ADD A, 4                ; Fixed Given Digit: tiles 5..13!
    JR .wr_c
.not_fix:
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .has_v
    LD A, 1                 ; Empty white cell!
    JR .wr_c
.has_v:
    LD B, A
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, B
    JR Z, .ok_v
    ADD A, 22               ; Red Error Digit: tiles 23..31!
    JR .wr_c
.ok_v:
    ADD A, 13               ; Blue Player Digit: tiles 14..22!
.wr_c:
    PUSH AF
    LD HL, SU_COL_OFF
    LD B, 0
    ADD HL, BC              ; BC = x (0..8)
    LD A, (HL)
    LD HL, (TMP_X)
    ADD A, L
    LD L, A
    JR NC, .rb_nc
    INC H
.rb_nc:
    POP AF
    LD (HL), A
    POP BC
    INC C
    DJNZ .rb_x
    POP BC
    INC C
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

SU_ROW_PTRS:
    DW RAM_PNT + 2*32 + 10
    DW RAM_PNT + 3*32 + 10
    DW RAM_PNT + 4*32 + 10
    DW RAM_PNT + 6*32 + 10
    DW RAM_PNT + 7*32 + 10
    DW RAM_PNT + 8*32 + 10
    DW RAM_PNT + 10*32 + 10
    DW RAM_PNT + 11*32 + 10
    DW RAM_PNT + 12*32 + 10
SU_COL_OFF:
    DB 0, 1, 2, 4, 5, 6, 8, 9, 10

; Map 0..8 -> 0..10 skipping 3x3 divider slots (3 and 7)
MAP_COORD_A:
    CP 3
    RET C
    CP 6
    JR C, .mc1
    ADD A, 2
    RET
.mc1:
    INC A
    RET

SU_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .su_s
    JP INIT_STAGE
.su_s:
    LD A, (S_STATE)
    CP 2
    JR Z, .st_p1
    CP 3
    JR Z, .st_p2
    CP 4
    JR Z, .st_ren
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

.st_p1:
    CALL EVAL_PASS1
    LD A, 3
    LD (S_STATE), A
    RET

.st_p2:
    CALL EVAL_PASS2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (S_STATE), A
    RET

.st_ren:
    CALL RENDER_BOARD
    LD A, (ERR_CNT)
    OR A
    JR NZ, .ren_ok
    LD A, (FILLED_CNT)
    CP 81
    JR NZ, .ren_ok
    LD A, 1
    LD (S_STATE), A
    RET
.ren_ok:
    XOR A
    LD (S_STATE), A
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
    CP 8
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
    CP 8
    JR NC, .ck_num
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_num:
    ; Direct number key 1..9!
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
    JR .recalc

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
    CP 10
    JR C, .sv
    XOR A
.sv:
    LD (HL), A
    JR .recalc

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
.recalc:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (S_STATE), A
    RET

; Returns A=1 if current cell is fixed, else A=0 and HL=&WORK_GRID[cur]!
IS_CUR_FIXED:
    LD A, (CUR_Y)
    CALL MUL9_A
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
    LD A, (S_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    CALL MAP_COORD_A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    CALL MAP_COORD_A
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 8            ; Bright Red 8x8 Cursor Box!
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
    JP NZ, SU_R17
    BIT 1, (HL)
    JP NZ, SU_R18
    BIT 2, (HL)
    JP NZ, SU_R20L
    BIT 3, (HL)
    JP NZ, SU_R20R
    RET
SU_R17:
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
SU_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ERR_CNT)
    LD HL, LINE_STR + 10
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SU_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SU_R20R:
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
    ; Direct number keys 1..7 (Row 0 bits 1..7) & 8..9 (Row 1 bits 0..1)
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
     JR NZ, .n6
     LD A, 5
     LD (K_NUM), A
     RET
.n6: BIT 6, B
     JR NZ, .n7
     LD A, 6
     LD (K_NUM), A
     RET
.n7: BIT 7, B
     JR NZ, .n8
     LD A, 7
     LD (K_NUM), A
     RET
.n8:
    LD A, 1
    CALL SNSMAT
    BIT 0, A
    JR NZ, .n9
    LD A, 8
    LD (K_NUM), A
    RET
.n9: BIT 1, A
     RET NZ
     LD A, 9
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

STR_R17_STATIC: DB "SUDOKU  STG:1/3 FILLED:00/81                            ", 0
STR_R18_STATIC: DB "SOLO  : CONFLICTS:00  [9X9]                             ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/81            ", 0
TPL_R18_DYN:    DB "CONFLICTS:00  [9X9 SOLO]        ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-9]:ENTER  [X]:CLEAR  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "FILL 1-9 IN EVERY ROW, COL & 3X3 BOX! [Z] OR [1-9]!     ", 0
M_1:            DB "CONFLICT!! DUPLICATE DIGIT IN ROW, COL, OR 3X3 BOX!     ", 0
M_2:            DB "SUDOKU SOLVED!! ALL 81 CELLS VALID! [Z]:NEXT [R]:RETRY  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle1_assets/su_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle1_assets/su_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle1_assets/su_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle1_assets/su_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle1_assets/su_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle1_assets/su_levels.bin"
"""


def build_sudoku():
    src = make_sudoku_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_sudoku.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_sudoku.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_sudoku.rom (SUDOKU 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_sudoku()
