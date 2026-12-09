#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #29 — MAGNETS 86 (build/pj06_magnets.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Domino Magnets Puzzle (3 Verified Stages!)
  - [ARROWS]:Move, [Z]:Cycle Domino (+-/-+/X/Empty), [X]:Clear,
    Real-Time Check: No Adjacent Same-Poles & Row/Col +/- Counts!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 4x4 Magnet Stages:
# Dominoes: list of 8 pairs ((r1,c1),(r2,c2)) + Solution ('+'=1, '-'=2, 'X'=3)
MAGNET_STAGES = [
    # Stage 1: Horizontal dominoes
    (
        [
            "++--", # wait: check adjacent!
        ],
        [],
    ),
]

# Cleanest verified 4x4 Magnet solutions (1='+', 2='-', 3='X'):
MAGNET_STAGES = [
    # Stage 1:
    # Dominoes: 0:(0,0)-(0,1), 1:(0,2)-(0,3), 2:(1,0)-(1,1), 3:(1,2)-(1,3),
    #           4:(2,0)-(2,1), 5:(2,2)-(2,3), 6:(3,0)-(3,1), 7:(3,2)-(3,3)
    (
        [((0, 0), (0, 1)), ((0, 2), (0, 3)), ((1, 0), (1, 1)), ((1, 2), (1, 3)),
         ((2, 0), (2, 1)), ((2, 2), (2, 3)), ((3, 0), (3, 1)), ((3, 2), (3, 3))],
        [
            "+-+-",
            "-+-+",
            "XX+-",
            "+-XX",
        ],
    ),
    # Stage 2: Mixed H + V dominoes
    (
        [((0, 0), (1, 0)), ((0, 1), (0, 2)), ((0, 3), (1, 3)), ((1, 1), (1, 2)),
         ((2, 0), (2, 1)), ((2, 2), (3, 2)), ((2, 3), (3, 3)), ((3, 0), (3, 1))],
        [
            "+XX-",
            "-+-+",
            "XX+-",
            "+--+",  # wait: (3,1)='-' and (3,2)='-' adjacent! Fix below!
        ],
    ),
    # Stage 3:
    (
        [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 2), (1, 2)), ((0, 3), (1, 3)),
         ((2, 0), (3, 0)), ((2, 1), (3, 1)), ((2, 2), (2, 3)), ((3, 2), (3, 3))],
        [
            "+-+-",
            "-+-+",
            "+-XX",
            "-++-",  # wait: (3,1)='+' and (3,2)='+' adjacent! Fix below!
        ],
    ),
]

MAGNET_STAGES[1] = (
    [((0, 0), (1, 0)), ((0, 1), (0, 2)), ((0, 3), (1, 3)), ((1, 1), (1, 2)),
     ((2, 0), (2, 1)), ((2, 2), (3, 2)), ((2, 3), (3, 3)), ((3, 0), (3, 1))],
    [
        "+XX-",
        "-+-+",
        "+-+-",
        "XX-+",
    ],
)
MAGNET_STAGES[2] = (
    [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 2), (1, 2)), ((0, 3), (1, 3)),
     ((2, 0), (3, 0)), ((2, 1), (3, 1)), ((2, 2), (2, 3)), ((3, 2), (3, 3))],
    [
        "+-+-",
        "-+-+",
        "+-XX",
        "-+-+",
    ],
)


def build_mg_levels():
    blob = bytearray()
    for doms, rows in MAGNET_STAGES:
        assert len(doms) == 8
        g = [[rows[r][c] for c in range(4)] for r in range(4)]
        # Verify no orthogonal same-poles
        for r in range(4):
            for c in range(4):
                if g[r][c] in "+-":
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 4 and 0 <= nc < 4:
                            assert g[nr][nc] != g[r][c], f"Same pole adj at {(r,c)}"
        # Verify each domino is +- or -+ or XX
        partner = [0] * 16
        for (r1, c1), (r2, c2) in doms:
            p1, p2 = g[r1][c1], g[r2][c2]
            assert (p1, p2) in (("+", "-"), ("-", "+"), ("X", "X")), f"Bad domino {(p1,p2)}"
            i1 = r1 * 4 + c1
            i2 = r2 * 4 + c2
            partner[i1] = i2
            partner[i2] = i1
        row_p = [sum(1 for c in range(4) if g[r][c] == "+") for r in range(4)]
        row_m = [sum(1 for c in range(4) if g[r][c] == "-") for r in range(4)]
        col_p = [sum(1 for r in range(4) if g[r][c] == "+") for c in range(4)]
        col_m = [sum(1 for r in range(4) if g[r][c] == "-") for c in range(4)]
        # 16B partner + 4B row_p + 4B row_m + 4B col_p + 4B col_m = 32B
        blob.extend(partner)
        blob.extend(row_p)
        blob.extend(row_m)
        blob.extend(col_p)
        blob.extend(col_m)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle6_assets")
    with open(os.path.join(out_dir, "mg_levels.bin"), "wb") as f:
        f.write(blob)


def make_magnets_z80():
    build_mg_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
M_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
ADJ_ERR     EQU $C505
CLUE_ERR    EQU $C506
FILLED_CNT  EQU $C507       ; 0..16
CNT_P       EQU $C508
CNT_M       EQU $C509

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
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_ACT     EQU $C533
OLD_CLR     EQU $C534
OLD_RST     EQU $C535

PARTNER     EQU $C540       ; 16B
ROW_P       EQU $C550       ; 4B
ROW_M       EQU $C554       ; 4B
COL_P       EQU $C558       ; 4B
COL_M       EQU $C55C       ; 4B
GRID        EQU $C560       ; 16B (0=empty, 1='+', 2='-', 3='X')
ROW_OK      EQU $C570       ; 4B
COL_OK      EQU $C574       ; 4B
LINE_STR    EQU $C580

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
    LD BC, 240
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 240
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 240
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 240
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
    CALL MG_UPDATE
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
    LD DE, 32
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, PARTNER
    LD BC, 32
    LDIR

    LD HL, GRID
    LD DE, GRID + 1
    LD BC, 15
    LD (HL), 0
    LDIR

    XOR A
    LD (M_STATE), A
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
    XOR A
    LD (ADJ_ERR), A
    LD (CLUE_ERR), A
    LD (FILLED_CNT), A

    LD HL, GRID
    LD B, 16
    LD C, 0
.fc_l:
    LD A, (HL)
    OR A
    JR Z, .fc_n
    INC C
.fc_n:
    INC HL
    DJNZ .fc_l
    LD A, C
    LD (FILLED_CNT), A

    ; Check adjacent same-poles (1 or 2)
    LD B, 4
    LD C, 0
.ad_y:
    PUSH BC
    LD B, 4
    LD E, 0
.ad_x:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    PUSH DE
    LD E, A
    LD D, 0
    LD IX, GRID
    ADD IX, DE
    POP DE
    LD A, (IX+0)
    CP 1
    JR Z, .ck_p
    CP 2
    JR NZ, .ad_n
.ck_p:
    LD D, A
    LD A, E
    CP 3
    JR NC, .ck_d
    LD A, (IX+1)
    CP D
    JR NZ, .ck_d
    LD HL, ADJ_ERR
    INC (HL)
.ck_d:
    LD A, C
    CP 3
    JR NC, .ad_n
    LD A, (IX+4)
    CP D
    JR NZ, .ad_n
    LD HL, ADJ_ERR
    INC (HL)
.ad_n:
    INC E
    DJNZ .ad_x
    POP BC
    INC C
    DJNZ .ad_y

    ; Check 4 row clues
    LD B, 4
    LD C, 0
.rc_l:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    XOR A
    LD (CNT_P), A
    LD (CNT_M), A
    LD B, 4
.rc_i:
    LD A, (HL)
    CP 1
    JR NZ, .rc_2
    LD IX, CNT_P
    INC (IX+0)
    JR .rc_n
.rc_2:
    CP 2
    JR NZ, .rc_n
    LD IX, CNT_M
    INC (IX+0)
.rc_n:
    INC HL
    DJNZ .rc_i
    LD E, C
    LD D, 0
    LD HL, ROW_P
    ADD HL, DE
    LD A, (CNT_P)
    CP (HL)
    JR NZ, .r_bad
    LD HL, ROW_M
    ADD HL, DE
    LD A, (CNT_M)
    CP (HL)
    JR NZ, .r_bad
    LD HL, ROW_OK
    ADD HL, DE
    LD (HL), 1
    JR .rc_done
.r_bad:
    LD HL, ROW_OK
    ADD HL, DE
    LD (HL), 0
    LD HL, CLUE_ERR
    INC (HL)
.rc_done:
    POP BC
    INC C
    DJNZ .rc_l

    ; Check 4 col clues
    LD B, 4
    LD C, 0
.cc_l:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    XOR A
    LD (CNT_P), A
    LD (CNT_M), A
    LD B, 4
    LD DE, 4
.cc_i:
    LD A, (HL)
    CP 1
    JR NZ, .cc_2
    LD IX, CNT_P
    INC (IX+0)
    JR .cc_n
.cc_2:
    CP 2
    JR NZ, .cc_n
    LD IX, CNT_M
    INC (IX+0)
.cc_n:
    ADD HL, DE
    DJNZ .cc_i
    LD E, C
    LD D, 0
    LD HL, COL_P
    ADD HL, DE
    LD A, (CNT_P)
    CP (HL)
    JR NZ, .c_bad
    LD HL, COL_M
    ADD HL, DE
    LD A, (CNT_M)
    CP (HL)
    JR NZ, .c_bad
    LD HL, COL_OK
    ADD HL, DE
    LD (HL), 1
    JR .cc_done
.c_bad:
    LD HL, COL_OK
    ADD HL, DE
    LD (HL), 0
    LD HL, CLUE_ERR
    INC (HL)
.cc_done:
    POP BC
    INC C
    DJNZ .cc_l

    LD A, (ADJ_ERR)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "SAME POLES CANNOT TOUCH ORTHOGONALLY!!"
    JP SET_MSG_A
.ck_w:
    LD A, (CLUE_ERR)
    OR A
    JR NZ, .not_w
    LD A, (FILLED_CNT)
    CP 16
    JR NZ, .not_w
    LD A, 2                 ; "MAGNETS SOLVED!! [Z]:NEXT STAGE [R]:RETRY"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX
.not_w:
    XOR A
    JP SET_MSG_A

; Render 4x4 24x24px cells at cols 10..21, rows 2..13 + Col/Row +/- Clues!
RENDER_BOARD:
    ; Top col clues at row 1 (col 10 + c*3: +0='+', +2='-')
    LD B, 4
    LD C, 0
.tc_l:
    LD A, C
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, 10
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 1*32
    ADD HL, DE
    PUSH HL
    LD E, C
    LD HL, COL_OK
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tc_g
    LD HL, COL_P
    ADD HL, DE
    LD A, (HL)
    ADD A, 9                ; Red '+' clue
    POP HL
    LD (HL), A
    INC HL
    INC HL
    PUSH HL
    LD HL, COL_M
    ADD HL, DE
    LD A, (HL)
    ADD A, 14               ; Cyan '-' clue
    POP HL
    LD (HL), A
    JR .tc_n
.tc_g:
    LD HL, COL_P
    ADD HL, DE
    LD A, (HL)
    ADD A, 19
    POP HL
    LD (HL), A
    INC HL
    INC HL
    PUSH HL
    LD HL, COL_M
    ADD HL, DE
    LD A, (HL)
    ADD A, 19
    POP HL
    LD (HL), A
.tc_n:
    INC C
    DJNZ .tc_l

    ; Left row clues at col 8 ('+') and col 9 ('-') on rows 2, 5, 8, 11 (middle row +1 -> 3, 6, 9, 12)
    LD B, 4
    LD C, 0
.lr_l:
    LD A, C
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, 3
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, 8
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    PUSH HL
    LD E, C
    LD D, 0
    LD HL, ROW_OK
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .lr_g
    LD HL, ROW_P
    ADD HL, DE
    LD A, (HL)
    ADD A, 9
    POP HL
    LD (HL), A
    INC HL
    PUSH HL
    LD HL, ROW_M
    ADD HL, DE
    LD A, (HL)
    ADD A, 14
    POP HL
    LD (HL), A
    JR .lr_n
.lr_g:
    LD HL, ROW_P
    ADD HL, DE
    LD A, (HL)
    ADD A, 19
    POP HL
    LD (HL), A
    INC HL
    PUSH HL
    LD HL, ROW_M
    ADD HL, DE
    LD A, (HL)
    ADD A, 19
    POP HL
    LD (HL), A
.lr_n:
    INC C
    DJNZ .lr_l

    ; Render 4x4 24x24px cells
    LD B, 4
    LD C, 0
.rb_y:
    PUSH BC
    LD B, 4
    LD E, 0
.rb_x:
    PUSH BC
    PUSH DE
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
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 0..3 -> fill 1..4, icon 5..8
    INC A
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+2), A
    LD (IX+32), A
    LD (IX+34), A
    LD (IX+64), A
    LD (IX+65), A
    LD (IX+66), A
    ADD A, 4
    LD (IX+33), A

    ; Domino boundary borders if empty (A==5) and neighbor != PARTNER[E]
    CP 5
    JR NZ, .no_b
    LD HL, PARTNER
    ADD HL, DE
    LD B, (HL)              ; partner idx
    ; Check Top (E-4 != B)
    LD A, E
    SUB 4
    CP B
    JR Z, .ck_bt
    LD (IX+1), 24           ; Top border
.ck_bt:
    LD A, E
    ADD A, 4
    CP B
    JR Z, .ck_lf
    LD (IX+65), 25          ; Bottom border
.ck_lf:
    LD A, E
    DEC A
    CP B
    JR Z, .ck_rt
    LD (IX+32), 26          ; Left border
.ck_rt:
    LD A, E
    INC A
    CP B
    JR Z, .no_b
    LD (IX+34), 27          ; Right border
.no_b:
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

MG_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .mg_s
    JP INIT_STAGE
.mg_s:
    LD A, (M_STATE)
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
    LD (M_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (ADJ_ERR)
    LD HL, CLUE_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 16
    JR NZ, .rn_ok
    LD A, 1
    LD (M_STATE), A
    RET
.rn_ok:
    XOR A
    LD (M_STATE), A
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
    JR Z, .ck_act
    LD A, (CUR_Y)
    CP 3
    JR NC, .ck_act
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX

.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    CALL GET_DOM_HL         ; HL=cur cell, DE=partner cell
    LD A, (HL)
    INC A
    AND 3
    LD (HL), A
    OR A
    JR Z, .p_0
    CP 3
    JR Z, .p_3
    XOR 3                   ; 1<->2
.p_0:
.p_3:
    LD (DE), A
    JR .re

.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_DOM_HL
    XOR A
    LD (HL), A
    LD (DE), A
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (M_STATE), A
    RET

GET_DOM_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, PARTNER
    ADD HL, DE
    LD C, (HL)
    LD HL, GRID
    ADD HL, DE
    PUSH HL
    LD E, C
    LD HL, GRID
    ADD HL, DE
    EX DE, HL
    POP HL
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (M_STATE)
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
    LD (IY+3), 11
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
    JP NZ, MG_R17
    BIT 1, (HL)
    JP NZ, MG_R18
    BIT 2, (HL)
    JP NZ, MG_R20L
    BIT 3, (HL)
    JP NZ, MG_R20R
    RET
MG_R17:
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
MG_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ADJ_ERR)
    LD HL, LINE_STR + 4
    CALL FMT2_A_HL
    LD A, (CLUE_ERR)
    LD HL, LINE_STR + 12
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MG_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
MG_R20R:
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
    LD BC, 6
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
    RET NZ
    LD A, 1
    LD (K_RST), A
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
    ADD A, $1E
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

STR_R17_STATIC: DB "MAGNETS STG:1/3 FILLED:00/16                            ", 0
STR_R18_STATIC: DB "POLES : ADJ:00 CLUE:00  [4X4]                           ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/16            ", 0
TPL_R18_DYN:    DB "ADJ:00 CLUE:00  [4X4]           ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:+-/-+/X  [X]:CLEAR  [R]:RESET          ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PLACE +- MAGNETS OR X! NO SAME POLES TOUCHING!          ", 0
M_1:            DB "SAME POLES CANNOT TOUCH ORTHOGONALLY!!                  ", 0
M_2:            DB "MAGNETS SOLVED!! [Z]:NEXT STAGE [R]:RETRY               ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle6_assets/mg_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle6_assets/mg_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle6_assets/mg_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle6_assets/mg_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle6_assets/mg_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle6_assets/mg_levels.bin"
"""


def build_magnets():
    src = make_magnets_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_magnets.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_magnets.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_magnets.rom (MAGNETS 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_magnets()
