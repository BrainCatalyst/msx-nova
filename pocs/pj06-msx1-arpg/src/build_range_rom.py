#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #14 — RANGE 86 (build/pj06_range.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Kuromasu / Range Visibility Logic Puzzle (3 Verified Stages!)
  - Shade black cells [Z] or mark white [X],
    Real-Time 4-Way White Visibility Count, No-Adjacent-Black Check,
    White-Region BFS Connectivity Check & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 6x6 Range Stages: ('#' = shaded black in solution, '?' = clue shown)
RANGE_STAGES = [
    # Stage 1
    (
        [
            ".#....",
            "....#.",
            "..#...",
            "#....#",
            "...#..",
            ".#....",
        ],
        [
            "?..?.?",
            ".?...?.",  # 7 chars? fix to 6 chars!
            "?..?.?",
            ".??...",
            "?...??",
            "?.?..?",
        ],
    ),
    # Stage 2
    (
        [
            "#...#.",
            "..#...",
            "....#.",
            ".#....",
            "...#..",
            "#....#",
        ],
        [
            ".??..?",
            "?..?.?",
            ".?..?.",
            "?.?..?",
            "??...?",
            ".?.?..",
        ],
    ),
    # Stage 3
    (
        [
            "..#...",
            "#....#",
            "..#...",
            "....#.",
            ".#....",
            "...#..",
        ],
        [
            "?..?..",
            ".??..?",
            "?.?.?.",
            "?..?.?",
            "..?.?.",
            "??...?",
        ],
    ),
]
RANGE_STAGES[0][1][1] = ".?...?"  # 6 chars!


def build_rg_levels():
    blob = bytearray()
    for black_art, mask in RANGE_STAGES:
        # 1) Verify no adjacent black cells
        for r in range(6):
            assert len(black_art[r]) == 6 and len(mask[r]) == 6
            for c in range(6):
                if black_art[r][c] == "#":
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 6 and 0 <= nc < 6:
                            assert black_art[nr][nc] != "#", f"Adjacent black at {(r, c)}"
        # 2) Verify white cells connected
        whites = [(r, c) for r in range(6) for c in range(6) if black_art[r][c] != "#"]
        q = [whites[0]]
        vis = {whites[0]}
        while q:
            r, c = q.pop()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 6 and 0 <= nc < 6 and black_art[nr][nc] != "#" and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append((nr, nc))
        assert len(vis) == len(whites), "Disconnected white cells in Range stage"

        # 3) Compute visibility clues (2..11)
        clues = []
        for r in range(6):
            for c in range(6):
                if mask[r][c] == "?" and black_art[r][c] != "#":
                    cnt = 1
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = r + dr, c + dc
                        while 0 <= nr < 6 and 0 <= nc < 6 and black_art[nr][nc] != "#":
                            cnt += 1
                            nr += dr
                            nc += dc
                    assert 2 <= cnt <= 11, f"Range clue out of 2..11: {cnt}"
                    clues.append(cnt)
                else:
                    clues.append(0)
        blob.extend(clues)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle3_assets")
    with open(os.path.join(out_dir, "rg_levels.bin"), "wb") as f:
        f.write(blob)


def make_range_z80():
    build_rg_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
R_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EV1, 3=EV2, 4=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
SHADE_CNT   EQU $C505
CLUE_TOT    EQU $C506
CLUE_OK     EQU $C507
ADJ_ERR     EQU $C508
CONN_ERR    EQU $C509
WHITE_TOT   EQU $C50A
Q_HEAD      EQU $C50B
Q_TAIL      EQU $C50C
TMP_A       EQU $C50D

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
K_MARK      EQU $C52D
K_RST       EQU $C52E
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_ACT     EQU $C533
OLD_MARK    EQU $C534
OLD_RST     EQU $C535

CLUES       EQU $C540       ; 36B (0=none, 2..11)
BOARD       EQU $C570       ; 36B (0=white, 1=shaded, 2=dot mark)
ERR_GRID    EQU $C5A0       ; 36B
VIS_GRID    EQU $C5D0       ; 36B (current visible white cells)
VISITED     EQU $C600       ; 36B
BFS_Q       EQU $C630       ; 40B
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
    LD BC, 832
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 832
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 832
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 832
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
    CALL RG_UPDATE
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
    LD DE, 36
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUES
    LD BC, 36
    LDIR

    LD HL, BOARD
    LD DE, BOARD + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    LD HL, CLUES
    LD B, 36
    LD C, 0
.ct_l:
    LD A, (HL)
    OR A
    JR Z, .ct_n
    INC C
.ct_n:
    INC HL
    DJNZ .ct_l
    LD A, C
    LD (CLUE_TOT), A

    XOR A
    LD (R_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL EVAL_PART1
    CALL EVAL_PART2
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

EVAL_PART1:
    LD HL, ERR_GRID
    LD DE, ERR_GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    XOR A
    LD (SHADE_CNT), A
    LD (CLUE_OK), A
    LD (ADJ_ERR), A
    LD (CONN_ERR), A

    ; 1) Shaded count, adjacent black check & 4-way visibility for clues
    LD B, 6
    LD C, 0
.ev_y:
    PUSH BC
    LD B, 6
    LD E, 0
.ev_x:
    PUSH BC
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD (TMP_A), A
    CALL GET_BOARD_A
    CP 1
    JR NZ, .not_sh
    LD HL, SHADE_CNT
    INC (HL)
    ; Check right & down adjacency
    LD A, E
    CP 5
    JR NC, .ad_dn
    LD A, (TMP_A)
    INC A
    CALL GET_BOARD_A
    CP 1
    JR NZ, .ad_dn
    LD A, (TMP_A)
    CALL MARK_ERR_A
    INC A
    CALL MARK_ERR_A
.ad_dn:
    LD A, C
    CP 5
    JR NC, .ev_nx
    LD A, (TMP_A)
    ADD A, 6
    CALL GET_BOARD_A
    CP 1
    JR NZ, .ev_nx
    LD A, (TMP_A)
    CALL MARK_ERR_A
    ADD A, 6
    CALL MARK_ERR_A
    JR .ev_nx

.not_sh:
    PUSH DE
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    LD HL, CLUES
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .ev_nx
    LD H, A                 ; target clue 2..11
    CALL CALC_VIS_EC        ; A = visible white count
    PUSH DE
    LD B, A
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    LD HL, VIS_GRID
    ADD HL, DE
    LD (HL), B
    LD A, H
    CP B
    JR NZ, .cl_no
    LD HL, CLUE_OK
    INC (HL)
.cl_no:
    POP DE

.ev_nx:
    INC E
    POP BC
    DEC B
    JP NZ, .ev_x
    POP BC
    INC C
    DEC B
    JP NZ, .ev_y
    RET

EVAL_PART2:
    ; White-region BFS connectivity check
    LD A, 36
    LD HL, SHADE_CNT
    SUB (HL)
    LD (WHITE_TOT), A
    OR A
    JR NZ, .bfs_find
    LD A, 1
    LD (CONN_ERR), A
    JR .eval_msg

.bfs_find:
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    LD HL, BOARD
    LD B, 36
    LD C, 0
.f0:
    LD A, (HL)
    CP 1
    JR NZ, .f0_ok
    INC HL
    INC C
    DJNZ .f0
.f0_ok:
    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A
    LD A, C
    LD (BFS_Q), A
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1

.bfs_lp:
    LD A, (Q_HEAD)
    LD HL, Q_TAIL
    CP (HL)
    JR Z, .bfs_dn
    LD E, A
    LD D, 0
    INC A
    LD (Q_HEAD), A
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)
    CALL ENQ_WHITE_NEI
    JR .bfs_lp
.bfs_dn:
    LD A, (Q_TAIL)
    LD HL, WHITE_TOT
    CP (HL)
    JR Z, .eval_msg
    LD A, 1
    LD (CONN_ERR), A

.eval_msg:
    LD A, (ADJ_ERR)
    OR A
    JR Z, .ck_con
    LD A, 1                 ; "SHADED CELLS CANNOT TOUCH HORIZ OR VERT!"
    JP SET_MSG_A
.ck_con:
    LD A, (CONN_ERR)
    OR A
    JR Z, .ck_win
    LD A, 2                 ; "WHITE REGION SPLIT!! ALL WHITE CELLS MUST CONNECT!"
    JP SET_MSG_A
.ck_win:
    LD A, (CLUE_OK)
    LD HL, CLUE_TOT
    CP (HL)
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 3                 ; "RANGE SOLVED!! ALL CLUES MET & CONNECTED! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

; Count visible white cells from (E=x, C=y) -> returns A (1 + 4 rays)
CALC_VIS_EC:
    PUSH BC
    PUSH DE
    LD B, 1                 ; self
    ; Left
    LD A, E
.vl:
    OR A
    JR Z, .vr_s
    DEC A
    PUSH AF
    CALL GET_XY_AC
    CP 1
    JR Z, .vl_st
    INC B
    POP AF
    JR .vl
.vl_st:
    POP AF
.vr_s:
    LD A, E
.vr:
    CP 5
    JR NC, .vu_s
    INC A
    PUSH AF
    CALL GET_XY_AC
    CP 1
    JR Z, .vr_st
    INC B
    POP AF
    JR .vr
.vr_st:
    POP AF
.vu_s:
    LD A, C
.vu:
    OR A
    JR Z, .vd_s
    DEC A
    PUSH AF
    CALL GET_AE_Y
    CP 1
    JR Z, .vu_st
    INC B
    POP AF
    JR .vu
.vu_st:
    POP AF
.vd_s:
    LD A, C
.vd:
    CP 5
    JR NC, .v_dn
    INC A
    PUSH AF
    CALL GET_AE_Y
    CP 1
    JR Z, .vd_st
    INC B
    POP AF
    JR .vd
.vd_st:
    POP AF
.v_dn:
    LD A, B
    POP DE
    POP BC
    RET

; Return BOARD[C*6 + A] (preserves B, C, E)
GET_XY_AC:
    PUSH DE
    LD D, A
    LD A, C
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, D
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

; Return BOARD[A*6 + E] (preserves B, C, E)
GET_AE_Y:
    PUSH DE
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

ENQ_WHITE_NEI:
    LD B, 0
.ew_d:
    CP 6
    JR C, .ew_o
    SUB 6
    INC B
    JR .ew_d
.ew_o:
    LD C, A
    LD A, B
    CALL MUL6_A
    ADD A, C
    LD E, A
    LD A, C
    OR A
    JR Z, .ew_r
    LD A, E
    DEC A
    CALL TRY_ENQ_W
.ew_r:
    LD A, C
    CP 5
    JR NC, .ew_u
    LD A, E
    INC A
    CALL TRY_ENQ_W
.ew_u:
    LD A, B
    OR A
    JR Z, .ew_dn
    LD A, E
    SUB 6
    CALL TRY_ENQ_W
.ew_dn:
    LD A, B
    CP 5
    RET NC
    LD A, E
    ADD A, 6
    JP TRY_ENQ_W

TRY_ENQ_W:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tw_ex
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .tw_ex
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1
    LD A, (Q_TAIL)
    LD C, A
    INC A
    LD (Q_TAIL), A
    LD A, E
    LD E, C
    LD D, 0
    LD HL, BFS_Q
    ADD HL, DE
    LD (HL), A
.tw_ex:
    POP DE
    POP BC
    RET

MARK_ERR_A:
    PUSH AF
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, ERR_GRID
    ADD HL, DE
    LD (HL), 1
    LD A, 1
    LD (ADJ_ERR), A
    POP DE
    POP AF
    RET

GET_BOARD_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

MUL6_A:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    RET

; Render 6x6 16x16px grid at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .no_cl
    ; Clue 2..11 -> compare VIS_GRID vs CLUES
    LD C, A
    LD HL, VIS_GRID
    ADD HL, DE
    LD A, (HL)
    CP C
    JR Z, .cl_ok_v
    LD A, C
    SUB 2                   ; 0..9
    ADD A, A
    ADD A, A
    ADD A, 17               ; Cream 17..56
    JR .wr4
.cl_ok_v:
    LD A, C
    SUB 2
    ADD A, A
    ADD A, A
    ADD A, 57               ; Green 57..96
    JR .wr4

.no_cl:
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .dr_sh
    CP 2
    JR Z, .dr_mk
    LD A, 1                 ; White 1..4
    JR .wr4
.dr_mk:
    LD A, 13                ; White dot 13..16
    JR .wr4
.dr_sh:
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 5                 ; Shaded 5..8
    JR Z, .wr4
    LD A, 9                 ; Red error 9..12
.wr4:
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    INC DE
    INC IX
    INC IX
    DEC B
    JP NZ, .rb_x
    PUSH DE
    LD DE, 52
    ADD IX, DE
    POP DE
    POP BC
    DEC B
    JP NZ, .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

RG_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .rg_s
    JP INIT_STAGE
.rg_s:
    LD A, (R_STATE)
    CP 2
    JR Z, .st_ev1
    CP 3
    JR Z, .st_ev2
    CP 4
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

.st_ev1:
    CALL EVAL_PART1
    LD A, 3
    LD (R_STATE), A
    RET

.st_ev2:
    CALL EVAL_PART2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (R_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (ADJ_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (CONN_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (CLUE_OK)
    LD HL, CLUE_TOT
    CP (HL)
    JR NZ, .rn_ok
    LD A, 1
    LD (R_STATE), A
    RET
.rn_ok:
    XOR A
    LD (R_STATE), A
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
    CP 5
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
    CP 5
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
    JR Z, .ck_mk
    CALL GET_CUR_IDX
    LD E, A
    LD D, 0
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ                  ; Clue cell cannot be shaded!
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .clr_c
    LD (HL), 1
    JR .re
.clr_c:
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (R_STATE), A
    RET

.ck_mk:
    LD A, (K_MARK)
    LD HL, OLD_MARK
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_IDX
    LD E, A
    LD D, 0
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR Z, .clr_c
    LD (HL), 2
    JR .re

GET_CUR_IDX:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (R_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 8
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
    JP NZ, RG_R17
    BIT 1, (HL)
    JP NZ, RG_R18
    BIT 2, (HL)
    JP NZ, RG_R20L
    BIT 3, (HL)
    JP NZ, RG_R20R
    RET
RG_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (CLUE_OK)
    LD HL, LINE_STR + 14
    CALL FMT2_A_HL
    LD A, (CLUE_TOT)
    LD HL, LINE_STR + 17
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
RG_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (SHADE_CNT)
    LD HL, LINE_STR + 7
    CALL FMT2_A_HL
    LD A, (CONN_ERR)
    OR A
    JR Z, .r18_c
    LD A, 'S'
    LD (LINE_STR + 16), A
    LD A, 'P'
    LD (LINE_STR + 17), A
    LD A, 'L'
    LD (LINE_STR + 18), A
    LD A, 'I'
    LD (LINE_STR + 19), A
    LD A, 'T'
    LD (LINE_STR + 20), A
.r18_c:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
RG_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
RG_R20R:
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
    LD (K_MARK), A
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

STR_R17_STATIC: DB "RANGE   STG:1/3 CLUES:00/00                             ", 0
STR_R18_STATIC: DB "KURO  : SHADED:00 WHITE:OK   [6X6]                      ", 0
TPL_R17_DYN:    DB "STG:1/3 CLUES:00/00             ", 0
TPL_R18_DYN:    DB "SHADED:00 WHITE:OK   [6X6]      ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:SHADE  [X]:WHITE DOT  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3
M_0:            DB "SHADE CELLS SO VISIBLE WHITE MATCHES EACH CLUE NUMBER!  ", 0
M_1:            DB "ERROR!! SHADED CELLS CANNOT TOUCH HORIZ OR VERT!        ", 0
M_2:            DB "ERROR!! WHITE REGION SPLIT! ALL WHITE MUST CONNECT!     ", 0
M_3:            DB "RANGE SOLVED!! ALL CLUES MET & CONNECTED! [Z]:NEXT      ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle3_assets/rg_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle3_assets/rg_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle3_assets/rg_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle3_assets/rg_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle3_assets/rg_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle3_assets/rg_levels.bin"
"""


def build_range():
    src = make_range_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_range.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_range.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_range.rom (RANGE 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_range()
