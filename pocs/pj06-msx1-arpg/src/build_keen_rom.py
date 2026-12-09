#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #12 — KEEN 86 (build/pj06_keen.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Calcudoku / KenKen w/ Bold Cage Borders & Arithmetic Targets (+ - * /)
  - 24x24px (3x3 Tile) Cells w/ 4x8 Cage Labels,
    [ARROWS]:Move, [Z]:Cycle 1..4, [1-4]:Direct Entry, [X]:Clear & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

KEEN_LABELS = [
    "1+", "2+", "3+", "4+", "5+", "6+", "7+", "8+", "9+",
    "1-", "2-", "3-", "2*", "3*", "4*", "6*", "8*", "12*",
    "2/", "3/", "4/",
]
# Note: "12*" is 3 chars -> we keep 2-char targets (products <= 8: 2*, 3*, 4*, 6*, 8*; sums <= 9)!
LABEL_IDX = {lbl: 20 + i for i, lbl in enumerate(KEEN_LABELS)}

# 3 Verified 4x4 Keen Stages: (grid, list of (op_char, [(r,c), ...]))
KEEN_STAGES = [
    # Stage 1
    (
        [
            [1, 2, 3, 4],
            [2, 1, 4, 3],
            [3, 4, 1, 2],
            [4, 3, 2, 1],
        ],
        [
            ("/", [(0, 0), (1, 0)]),   # 2/
            ("-", [(0, 1), (0, 2)]),   # 1-
            ("+", [(0, 3), (1, 3)]),   # 7+
            ("*", [(1, 1), (1, 2)]),   # 4*
            ("+", [(2, 0), (3, 0)]),   # 7+
            ("*", [(2, 1), (2, 2)]),   # 4*
            ("-", [(2, 3), (3, 3)]),   # 1-
            ("+", [(3, 1), (3, 2)]),   # 5+
        ],
    ),
    # Stage 2
    (
        [
            [4, 1, 2, 3],
            [2, 3, 4, 1],
            [1, 4, 3, 2],
            [3, 2, 1, 4],
        ],
        [
            ("-", [(0, 0), (1, 0)]),   # 2-
            ("+", [(0, 1), (0, 2)]),   # 3+
            ("/", [(0, 3), (1, 3)]),   # 3/
            ("*", [(1, 1), (2, 1)]),   # 12* -> wait! Let's use '+' for (1,1)+(2,1)=7+!
            ("*", [(1, 2), (2, 2)]),   # 12* -> let's use '-' = 1-!
            ("+", [(2, 0), (3, 0)]),   # 4+
            ("-", [(2, 3), (3, 3)]),   # 2-
            ("+", [(3, 1), (3, 2)]),   # 3+
        ],
    ),
    # Stage 3
    (
        [
            [2, 4, 1, 3],
            [3, 1, 2, 4],
            [4, 2, 3, 1],
            [1, 3, 4, 2],
        ],
        [
            ("+", [(0, 0), (0, 1)]),   # 6+
            ("/", [(0, 2), (1, 2)]),   # 2/
            ("-", [(0, 3), (1, 3)]),   # 1-
            ("*", [(1, 0), (2, 0)]),   # 12* -> use '+' = 7+!
            ("*", [(1, 1), (2, 1)]),   # 2*
            ("*", [(2, 2), (2, 3)]),   # 3*
            ("+", [(3, 0), (3, 1)]),   # 4+
            ("/", [(3, 2), (3, 3)]),   # 2/
        ],
    ),
]

# Replace the 3 *12 cages with 2-char ops (+ or -):
KEEN_STAGES[1][1][3] = ("+", [(1, 1), (2, 1)])  # 7+
KEEN_STAGES[1][1][4] = ("-", [(1, 2), (2, 2)])  # 1-
KEEN_STAGES[2][1][3] = ("+", [(1, 0), (2, 0)])  # 7+


def build_kn_levels():
    blob = bytearray()
    op_map = {"+": 0, "-": 1, "*": 2, "/": 3}
    for grid, cages in KEEN_STAGES:
        assert len(cages) == 8
        for r in range(4):
            assert sorted(grid[r]) == [1, 2, 3, 4]
        for c in range(4):
            assert sorted(grid[r][c] for r in range(4)) == [1, 2, 3, 4]
        cage_id = [255] * 16
        cage_op = [0] * 8
        cage_tgt = [0] * 8
        cage_lbl = [0] * 16
        for ki, (op, cells) in enumerate(cages):
            vals = [grid[r][c] for (r, c) in cells]
            if op == "+":
                tgt = sum(vals)
            elif op == "*":
                tgt = 1
                for v in vals:
                    tgt *= v
            elif op == "-":
                assert len(vals) == 2
                tgt = abs(vals[0] - vals[1])
            elif op == "/":
                assert len(vals) == 2
                hi, lo = max(vals), min(vals)
                assert hi % lo == 0
                tgt = hi // lo
            lbl = f"{tgt}{op}"
            assert lbl in LABEL_IDX, f"Missing Keen label tile for {lbl}"
            for r, c in cells:
                assert cage_id[r * 4 + c] == 255
                cage_id[r * 4 + c] = ki
            # Put label on top-leftmost cell of cage
            tl_r, tl_c = min(cells)
            cage_lbl[tl_r * 4 + tl_c] = LABEL_IDX[lbl]
            cage_op[ki] = op_map[op]
            cage_tgt[ki] = tgt
        assert all(x != 255 for x in cage_id)
        blob.extend(cage_id)
        blob.extend(cage_op)
        blob.extend(cage_tgt)
        blob.extend(cage_lbl)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle3_assets")
    with open(os.path.join(out_dir, "kn_levels.bin"), "wb") as f:
        f.write(blob)


def make_keen_z80():
    build_kn_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
K_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
FILLED_CNT  EQU $C505       ; 0..16
DUP_CNT     EQU $C506
CAGE_ERR    EQU $C507
SEEN_MASK   EQU $C508
TMP_A       EQU $C509
TMP_B       EQU $C50A
C_CNT       EQU $C50B
C_VAL0      EQU $C50C
C_VAL1      EQU $C50D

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
K_NUM       EQU $C52F       ; 0 or 1..4
OLD_U       EQU $C530
OLD_D       EQU $C531
OLD_L       EQU $C532
OLD_R       EQU $C533
OLD_ACT     EQU $C534
OLD_CLR     EQU $C535
OLD_RST     EQU $C536
OLD_NUM     EQU $C537

CAGE_ID     EQU $C540       ; 16B
CAGE_OP     EQU $C550       ; 8B (0=+, 1=-, 2=*, 3=/)
CAGE_TGT    EQU $C558       ; 8B
CAGE_LBL    EQU $C560       ; 16B (0 or tile 20..40)
WORK_GRID   EQU $C570       ; 16B (0..4)
ERR_GRID    EQU $C580       ; 16B
LINE_STR    EQU $C5A0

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
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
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
    CALL KN_UPDATE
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
    LD DE, 48
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CAGE_ID
    LD BC, 48
    LDIR

    LD HL, WORK_GRID
    LD DE, WORK_GRID + 1
    LD BC, 15
    LD (HL), 0
    LDIR

    XOR A
    LD (K_STATE), A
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
    LD BC, 15
    LD (HL), 0
    LDIR
    XOR A
    LD (FILLED_CNT), A
    LD (DUP_CNT), A
    LD (CAGE_ERR), A

    LD HL, WORK_GRID
    LD B, 16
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

    ; Row & Col duplicates (4x4)
    LD B, 4
    LD C, 0
.dr_y:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 4
    LD E, 0
.dr_x:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    CALL CHK_DUP_A
    INC E
    DJNZ .dr_x
    POP BC
    INC C
    DJNZ .dr_y

    LD B, 4
    LD E, 0
.dc_x:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 4
    LD C, 0
.dc_y:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    CALL CHK_DUP_A
    INC C
    DJNZ .dc_y
    POP BC
    INC E
    DJNZ .dc_x

    ; Check all 8 cages
    LD C, 0                 ; k = 0..7
.cg_lp:
    XOR A
    LD (C_CNT), A
    LD B, 16
    LD E, 0                 ; idx = 0..15
.cg_sc:
    LD D, 0
    LD HL, CAGE_ID
    ADD HL, DE
    LD A, (HL)
    CP C
    JR NZ, .cg_nx
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .cg_skip          ; incomplete cage -> skip math check
    LD A, (C_CNT)
    OR A
    JR NZ, .sv1
    LD A, (HL)
    LD (C_VAL0), A
    JR .sv_ok
.sv1:
    LD A, (HL)
    LD (C_VAL1), A
.sv_ok:
    LD A, (C_CNT)
    INC A
    LD (C_CNT), A
.cg_nx:
    INC E
    DJNZ .cg_sc

    ; Evaluate 2-cell cage C (C_VAL0, C_VAL1)
    LD D, 0
    LD E, C
    LD HL, CAGE_OP
    ADD HL, DE
    LD A, (HL)              ; 0=+, 1=-, 2=*, 3=/
    LD B, A
    LD HL, CAGE_TGT
    ADD HL, DE
    LD D, (HL)              ; D = target
    LD A, B
    OR A
    JR Z, .op_add
    CP 1
    JR Z, .op_sub
    CP 2
    JR Z, .op_mul
    ; Div: max(v0,v1) / min(v0,v1) == D
    LD A, (C_VAL0)
    LD E, A
    LD A, (C_VAL1)
    CP E
    JR C, .dv_ok
    LD H, A
    LD A, E
    LD E, H                 ; E=hi, A=lo
.dv_ok:
    ; Check E == A * D
    LD B, D
    LD H, A
    XOR A
.dv_m:
    ADD A, H
    DJNZ .dv_m
    CP E
    JR Z, .cg_skip
    JR .cg_bad

.op_add:
    LD A, (C_VAL0)
    LD HL, C_VAL1
    ADD A, (HL)
    CP D
    JR Z, .cg_skip
    JR .cg_bad

.op_sub:
    LD A, (C_VAL0)
    LD HL, C_VAL1
    SUB (HL)
    BIT 7, A
    JR Z, .sb_p
    NEG
.sb_p:
    CP D
    JR Z, .cg_skip
    JR .cg_bad

.op_mul:
    LD A, (C_VAL0)
    LD B, A
    LD A, (C_VAL1)
    LD E, A
    XOR A
.ml_l:
    ADD A, E
    DJNZ .ml_l
    CP D
    JR Z, .cg_skip

.cg_bad:
    LD HL, CAGE_ERR
    INC (HL)
    ; Mark all cells in cage C in ERR_GRID
    LD B, 16
    LD E, 0
.mk_l:
    LD D, 0
    LD HL, CAGE_ID
    ADD HL, DE
    LD A, (HL)
    CP C
    JR NZ, .mk_n
    LD HL, ERR_GRID
    ADD HL, DE
    LD (HL), 1
.mk_n:
    INC E
    DJNZ .mk_l

.cg_skip:
    INC C
    LD A, C
    CP 8
    JP C, .cg_lp

    LD A, (DUP_CNT)
    LD HL, CAGE_ERR
    ADD A, (HL)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "CONFLICT!! CHECK DUPLICATE DIGITS OR CAGE MATH!"
    JP SET_MSG_A
.ck_w:
    LD A, (FILLED_CNT)
    CP 16
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "KEEN SOLVED!! ALL CAGES & LATIN SQUARE VALID! [Z]:NEXT"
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

; Render 4x4 24x24px (3x3 tile) Keen Cells at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD B, 4
    LD C, 0                 ; y = 0..3
.rb_y:
    PUSH BC
    LD B, 4
    LD E, 0                 ; x = 0..3
.rb_x:
    PUSH BC
    PUSH DE
    ; IX = RAM_PNT + (2+y*3)*32 + (10+x*3)
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 10
    LD D, 0
    LD E, A
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    PUSH HL
    POP IX
    POP DE
    PUSH DE

    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    LD (TMP_A), A           ; idx = 0..15
    LD E, A
    LD D, 0
    LD HL, CAGE_ID
    ADD HL, DE
    LD A, (HL)
    LD (TMP_B), A           ; cur_cage

    ; Top edge bold? (y==0 or CAGE_ID[idx-4] != cur_cage) -> B=1 if bold else 0
    LD A, C
    OR A
    JR Z, .tb
    LD A, (TMP_A)
    SUB 4
    LD E, A
    LD HL, CAGE_ID
    ADD HL, DE
    LD A, (HL)
    LD HL, TMP_B
    CP (HL)
    JR NZ, .tb
    LD B, 0
    JR .ck_l
.tb:
    LD B, 1
.ck_l:
    POP DE
    PUSH DE
    ; Left edge bold? (x==0 or CAGE_ID[idx-1] != cur_cage) -> H=1 if bold else 0
    LD A, E
    OR A
    JR Z, .lb
    LD A, (TMP_A)
    DEC A
    LD E, A
    LD D, 0
    LD HL, CAGE_ID
    ADD HL, DE
    LD A, (HL)
    LD HL, TMP_B
    CP (HL)
    JR NZ, .lb
    LD H, 0
    JR .dr_edges
.lb:
    LD H, 1
.dr_edges:
    ; Top-left (IX+0): label tile if CAGE_LBL[idx]!=0, else combo 16..19!
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    LD HL, CAGE_LBL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .wr_tl
    ; 16 + (1-B)*2 + (1-H)
    LD A, B
    OR A
    JR NZ, .t_b
    LD A, H
    OR A
    LD A, 18                ; HT+VB
    JR NZ, .wr_tl
    LD A, 19                ; HT+VT
    JR .wr_tl
.t_b:
    LD A, H
    OR A
    LD A, 16                ; HB+VB
    JR NZ, .wr_tl
    LD A, 17                ; HB+VT
.wr_tl:
    LD (IX+0), A

    ; Top row (IX+1, IX+2): 10=HB, 11=HT
    LD A, B
    OR A
    LD A, 10
    JR NZ, .wt
    LD A, 11
.wt:
    LD (IX+1), A
    LD (IX+2), A

    ; Left col (IX+32, IX+64): 12=VB, 13=VT
    LD A, H
    OR A
    LD A, 12
    JR NZ, .wl
    LD A, 13
.wl:
    LD (IX+32), A
    LD (IX+64), A

    ; Right/Bottom interior (IX+34, IX+65, IX+66)
    LD (IX+34), 1
    LD (IX+65), 1
    LD (IX+66), 1

    ; Center digit (IX+33)
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .has_d
    LD A, 1
    JR .wc
.has_d:
    LD B, A
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, B
    JR Z, .ok_d
    ADD A, 5                ; Red 6..9
    JR .wc
.ok_d:
    INC A                   ; Blue 2..5
.wc:
    LD (IX+33), A

    POP DE
    INC E
    POP BC
    DEC B
    JP NZ, .rb_x
    POP BC
    INC C
    DEC B
    JP NZ, .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

KN_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .kn_s
    JP INIT_STAGE
.kn_s:
    LD A, (K_STATE)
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
    LD (K_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (DUP_CNT)
    LD HL, CAGE_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 16
    JR NZ, .rn_ok
    LD A, 1
    LD (K_STATE), A
    RET
.rn_ok:
    XOR A
    LD (K_STATE), A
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
    CP 3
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
    CP 3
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
    CALL GET_CUR_HL
    LD (HL), B
    JR .re
.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    CALL GET_CUR_HL
    LD A, (HL)
    INC A
    CP 5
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
    CALL GET_CUR_HL
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (K_STATE), A
    RET

GET_CUR_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (K_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 3
    LD (IY+0), A
    LD A, (CUR_X)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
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
    JP NZ, KN_R17
    BIT 1, (HL)
    JP NZ, KN_R18
    BIT 2, (HL)
    JP NZ, KN_R20L
    BIT 3, (HL)
    JP NZ, KN_R20R
    RET
KN_R17:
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
KN_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DUP_CNT)
    LD HL, LINE_STR + 5
    CALL FMT2_A_HL
    LD A, (CAGE_ERR)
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
KN_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
KN_R20R:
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
     RET NZ
     LD A, 4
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

STR_R17_STATIC: DB "KEEN    STG:1/3 FILLED:00/16                            ", 0
STR_R18_STATIC: DB "CALCU : DUPS:00 CAGE:00  [4X4]                          ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/16            ", 0
TPL_R18_DYN:    DB "DUPS:00 CAGE:00  [4X4]          ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-4]:ENTER  [X]:CLEAR  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "FILL 1-4 PER ROW/COL & MATCH EVERY CAGE ARITHMETIC!     ", 0
M_1:            DB "CONFLICT!! CHECK DUPLICATE DIGITS OR CAGE TARGETS!      ", 0
M_2:            DB "KEEN SOLVED!! ALL CAGES & LATIN SQUARE VALID! [Z]:NEXT  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle3_assets/kn_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle3_assets/kn_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle3_assets/kn_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle3_assets/kn_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle3_assets/kn_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle3_assets/kn_levels.bin"
"""


def build_keen():
    src = make_keen_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_keen.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_keen.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_keen.rom (KEEN 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_keen()
