#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #16 — PEARL 86 (build/pj06_pearl.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Masyu / Pearl Single-Loop Logic Puzzle (3 Verified Stages!)
  - [ARROWS]:Move, [Z]:Lock/Unlock Snake-Draw Mode (Arrow toggles edge & steps!),
    [X]:Clear Cell Edges, Real-Time Degree/White-Pearl/Black-Pearl/Single-Loop Check!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Valid 6x6 Masyu Loops (list of cycle vertices) + White(1)/Black(2) Pearl Placements
PEARL_STAGES = [
    # Stage 1: Clean outer + inner bend loop
    (
        [
            (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5),
            (1, 5), (2, 5), (2, 4), (2, 3), (1, 3), (1, 2),
            (1, 1), (2, 1), (3, 1), (3, 2), (3, 3), (3, 4),
            (3, 5), (4, 5), (5, 5), (5, 4), (5, 3), (5, 2),
            (5, 1), (5, 0), (4, 0), (3, 0), (2, 0), (1, 0),
        ],
        [(0, 2), (1, 4), (4, 5), (5, 2), (3, 0)],  # candidate white
        [(0, 0), (0, 5), (5, 5), (5, 0)],          # candidate black
    ),
    # Stage 2
    (
        [
            (0, 0), (0, 1), (0, 2), (1, 2), (1, 3), (0, 3),
            (0, 4), (0, 5), (1, 5), (2, 5), (3, 5), (4, 5),
            (5, 5), (5, 4), (4, 4), (3, 4), (3, 3), (4, 3),
            (5, 3), (5, 2), (5, 1), (5, 0), (4, 0), (3, 0),
            (3, 1), (2, 1), (2, 0), (1, 0),
        ],
        [(0, 1), (2, 5), (3, 5), (5, 1), (4, 0)],
        [(0, 0), (0, 5), (5, 5), (5, 0)],
    ),
    # Stage 3
    (
        [
            (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (1, 5),
            (2, 5), (3, 5), (4, 5), (4, 4), (5, 4), (5, 3),
            (5, 2), (5, 1), (4, 1), (4, 0), (3, 0), (2, 0),
            (1, 0), (1, 1),
        ],
        [(0, 2), (0, 3), (2, 5), (5, 2), (2, 0)],
        [(1, 5), (5, 4), (5, 1), (1, 0)],
    ),
]


def build_pr_levels():
    blob = bytearray()
    for cyc, w_cands, b_cands in PEARL_STAGES:
        n = len(cyc)
        masks = {}
        for i, (r, c) in enumerate(cyc):
            pr, pc = cyc[(i - 1) % n]
            nr, nc = cyc[(i + 1) % n]
            assert abs(r - pr) + abs(c - pc) == 1
            assert abs(r - nr) + abs(c - nc) == 1
            m = 0
            for rr, cc in ((pr, pc), (nr, nc)):
                if rr < r:
                    m |= 1
                elif cc > c:
                    m |= 2
                elif rr > r:
                    m |= 4
                elif cc < c:
                    m |= 8
            masks[(r, c)] = m
        assert len(masks) == n

        # Automatically filter/verify white & black pearls that satisfy Masyu rules on this cycle!
        grid = [0] * 36
        pearl_cnt = 0
        for r, c in w_cands:
            if (r, c) in masks and masks[(r, c)] in (5, 10):
                i = cyc.index((r, c))
                m_prev = masks[cyc[(i - 1) % n]]
                m_next = masks[cyc[(i + 1) % n]]
                if m_prev not in (5, 10) or m_next not in (5, 10):
                    grid[r * 6 + c] = 1
                    pearl_cnt += 1
        for r, c in b_cands:
            if (r, c) in masks and masks[(r, c)] in (3, 6, 9, 12):
                i = cyc.index((r, c))
                m_prev = masks[cyc[(i - 1) % n]]
                m_next = masks[cyc[(i + 1) % n]]
                if m_prev in (5, 10) and m_next in (5, 10):
                    grid[r * 6 + c] = 2
                    pearl_cnt += 1
        assert pearl_cnt >= 4, f"Too few valid pearls: {pearl_cnt}"
        blob.extend(grid)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle4_assets")
    with open(os.path.join(out_dir, "pr_levels.bin"), "wb") as f:
        f.write(blob)


def make_pearl_z80():
    build_pr_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
P_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EV1, 3=EV2, 4=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
DRAW_LOCK   EQU $C505       ; 0=free, 1=snake draw mode
LINE_CNT    EQU $C506       ; cells with edges > 0
DEG_ERR     EQU $C507
PEARL_ERR   EQU $C508
LOOP_OK     EQU $C509
Q_HEAD      EQU $C50A
Q_TAIL      EQU $C50B
TMP_A       EQU $C50C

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

PEARLS      EQU $C540       ; 36B (0=none, 1=white, 2=black)
GRID        EQU $C570       ; 36B (bitmask 0..15: 1=U, 2=R, 4=D, 8=L)
VISITED     EQU $C5A0       ; 36B
BFS_Q       EQU $C5D0       ; 40B
LINE_STR    EQU $C600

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
    LD BC, 1544
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1544
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1544
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1544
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
    CALL PR_UPDATE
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
    LD DE, PEARLS
    LD BC, 36
    LDIR

    LD HL, GRID
    LD DE, GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    XOR A
    LD (P_STATE), A
    LD (DRAW_LOCK), A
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
    XOR A
    LD (LINE_CNT), A
    LD (DEG_ERR), A
    LD (PEARL_ERR), A
    LD (LOOP_OK), A

    ; 1) Degree & Pearl Rule Check across 36 cells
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
    CALL GET_GRID_A
    OR A
    JR Z, .chk_p0
    LD HL, LINE_CNT
    INC (HL)
    CALL POPCNT_A           ; A = 1..4
    CP 2
    JR Z, .deg_ok
    LD HL, DEG_ERR
    INC (HL)
    JR .ev_nx
.chk_p0:
    LD A, (TMP_A)
    CALL GET_PEARL_A
    OR A
    JR Z, .ev_nx
    LD HL, PEARL_ERR
    INC (HL)
    JR .ev_nx

.deg_ok:
    LD A, (TMP_A)
    CALL GET_PEARL_A
    OR A
    JR Z, .ev_nx
    CP 1
    JR Z, .chk_wp
    ; Black pearl (2): must bend (mask in 3,6,9,12) & both neighbors must go straight!
    LD A, (TMP_A)
    CALL GET_GRID_A
    CP 5
    JR Z, .bp_bad
    CP 10
    JR Z, .bp_bad
    ; Check each of the 2 connected neighbors is straight (5 or 10)
    CALL CHK_BLK_NEI_EC
    OR A
    JR NZ, .ev_nx
.bp_bad:
    LD HL, PEARL_ERR
    INC (HL)
    JR .ev_nx

.chk_wp:
    ; White pearl (1): must go straight (5 or 10) & >=1 neighbor bends!
    LD A, (TMP_A)
    CALL GET_GRID_A
    CP 5
    JR Z, .wp_str
    CP 10
    JR Z, .wp_str
    JR .bp_bad
.wp_str:
    CALL CHK_WHT_NEI_EC
    OR A
    JR Z, .bp_bad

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

; Return A=1 if both connected neighbors of (TMP_A) are straight (5 or 10), else 0
CHK_BLK_NEI_EC:
    LD A, (TMP_A)
    CALL GET_GRID_A
    LD H, A                 ; mask
    BIT 0, H
    JR Z, .cb_r
    LD A, (TMP_A)
    SUB 6
    CALL GET_GRID_A
    CP 5
    JR NZ, .cb_no
.cb_r:
    BIT 1, H
    JR Z, .cb_d
    LD A, (TMP_A)
    INC A
    CALL GET_GRID_A
    CP 10
    JR NZ, .cb_no
.cb_d:
    BIT 2, H
    JR Z, .cb_l
    LD A, (TMP_A)
    ADD A, 6
    CALL GET_GRID_A
    CP 5
    JR NZ, .cb_no
.cb_l:
    BIT 3, H
    JR Z, .cb_ok
    LD A, (TMP_A)
    DEC A
    CALL GET_GRID_A
    CP 10
    JR NZ, .cb_no
.cb_ok:
    LD A, 1
    RET
.cb_no:
    XOR A
    RET

; Return A=1 if at least one connected neighbor of (TMP_A) bends (not 5 and not 10)
CHK_WHT_NEI_EC:
    LD A, (TMP_A)
    CALL GET_GRID_A
    CP 5
    JR Z, .cw_ud
    ; L+R
    LD A, (TMP_A)
    DEC A
    CALL GET_GRID_A
    CP 10
    JR NZ, .cw_yes
    LD A, (TMP_A)
    INC A
    CALL GET_GRID_A
    CP 10
    JR NZ, .cw_yes
    XOR A
    RET
.cw_ud:
    LD A, (TMP_A)
    SUB 6
    CALL GET_GRID_A
    CP 5
    JR NZ, .cw_yes
    LD A, (TMP_A)
    ADD A, 6
    CALL GET_GRID_A
    CP 5
    JR NZ, .cw_yes
    XOR A
    RET
.cw_yes:
    LD A, 1
    RET

EVAL_PART2:
    ; Single-loop BFS connectivity check across all cells with GRID[i] > 0
    LD A, (LINE_CNT)
    OR A
    JR Z, .ev_msg
    LD A, (DEG_ERR)
    OR A
    JR NZ, .ev_msg

    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    LD HL, GRID
    LD B, 36
    LD C, 0
.f0:
    LD A, (HL)
    OR A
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
    CALL ENQ_LINE_NEI
    JR .bfs_lp
.bfs_dn:
    LD A, (Q_TAIL)
    LD HL, LINE_CNT
    CP (HL)
    JR NZ, .ev_msg
    LD A, 1
    LD (LOOP_OK), A

.ev_msg:
    LD A, (DEG_ERR)
    OR A
    JR NZ, .m_ing
    LD A, (PEARL_ERR)
    OR A
    JR NZ, .m_ing
    LD A, (LOOP_OK)
    OR A
    JR Z, .m_ing
    LD A, 1                 ; "PEARL SOLVED!! SINGLE LOOP VALID! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX
.m_ing:
    XOR A
    JP SET_MSG_A

ENQ_LINE_NEI:
    LD C, A
    CALL GET_GRID_A
    LD B, A
    BIT 0, B
    JR Z, .el_r
    LD A, C
    SUB 6
    CALL TRY_ENQ_L
.el_r:
    BIT 1, B
    JR Z, .el_d
    LD A, C
    INC A
    CALL TRY_ENQ_L
.el_d:
    BIT 2, B
    JR Z, .el_l
    LD A, C
    ADD A, 6
    CALL TRY_ENQ_L
.el_l:
    BIT 3, B
    RET Z
    LD A, C
    DEC A
    JP TRY_ENQ_L

TRY_ENQ_L:
    PUSH BC
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tl_ex
    LD (HL), 1
    LD A, (Q_TAIL)
    LD C, A
    INC A
    LD (Q_TAIL), A
    LD A, E
    LD E, C
    LD HL, BFS_Q
    ADD HL, DE
    LD (HL), A
.tl_ex:
    POP BC
    RET

POPCNT_A:
    LD D, A
    LD A, 0
    BIT 0, D
    JR Z, .p1
    INC A
.p1: BIT 1, D
     JR Z, .p2
     INC A
.p2: BIT 2, D
     JR Z, .p3
     INC A
.p3: BIT 3, D
     RET Z
     INC A
     RET

GET_GRID_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

GET_PEARL_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, PEARLS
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
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 0..15
    ADD A, A
    ADD A, A
    INC A                   ; 1 + m*4
    LD C, A
    LD HL, PEARLS
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, C
    JR Z, .wr4
    CP 1
    JR Z, .is_w
    ADD A, 64               ; wait: 1=white (+64), 2=black (+128)!
.is_w:
    ; Wait: let's branch cleanly!
    LD HL, PEARLS
    ADD HL, DE
    LD A, (HL)
    CP 1
    LD A, C
    JR NZ, .is_b
    ADD A, 64
    JR .wr4
.is_b:
    ADD A, 128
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
    DJNZ .rb_x
    PUSH DE
    LD DE, 52
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

PR_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .pr_s
    JP INIT_STAGE
.pr_s:
    LD A, (P_STATE)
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
    LD (P_STATE), A
    RET

.st_ev2:
    CALL EVAL_PART2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (P_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (DEG_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (PEARL_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (LOOP_OK)
    OR A
    JR Z, .rn_ok
    LD A, 1
    LD (P_STATE), A
    RET
.rn_ok:
    XOR A
    LD (P_STATE), A
    RET

.play:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    LD A, (DRAW_LOCK)
    XOR 1
    LD (DRAW_LOCK), A
    LD A, 1
    CALL PLAY_SFX
    RET

.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    JR Z, .ck_dir
    XOR A
    LD (DRAW_LOCK), A
    CALL CLEAR_CUR_EDGES
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (P_STATE), A
    RET

.ck_dir:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, (CUR_X)
    OR A
    JR Z, .ck_r
    LD B, 8                 ; Left bit
    LD C, 2                 ; Right bit for neighbor
    LD D, $FF               ; dx = -1
    LD E, 0                 ; dy = 0
    JR .mv_dir
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_u
    LD A, (CUR_X)
    CP 5
    JR NC, .ck_u
    LD B, 2
    LD C, 8
    LD D, 1
    LD E, 0
    JR .mv_dir
.ck_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_d
    LD A, (CUR_Y)
    OR A
    JR Z, .ck_d
    LD B, 1
    LD C, 4
    LD D, 0
    LD E, $FF
    JR .mv_dir
.ck_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_Y)
    CP 5
    RET NC
    LD B, 4
    LD C, 1
    LD D, 0
    LD E, 1

.mv_dir:
    LD A, (DRAW_LOCK)
    OR A
    JR Z, .just_mv
    ; Toggle edge B on current cell and edge C on target cell!
    PUSH DE
    CALL GET_CUR_IDX
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    XOR B
    LD (HL), A
    POP DE
    PUSH DE
    ; Move cursor
    LD A, (CUR_X)
    ADD A, D
    LD (CUR_X), A
    LD A, (CUR_Y)
    ADD A, E
    LD (CUR_Y), A
    CALL GET_CUR_IDX
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    XOR C
    LD (HL), A
    POP DE
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (P_STATE), A
    RET

.just_mv:
    LD A, (CUR_X)
    ADD A, D
    LD (CUR_X), A
    LD A, (CUR_Y)
    ADD A, E
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
    RET

CLEAR_CUR_EDGES:
    CALL GET_CUR_IDX
    LD (TMP_A), A
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD B, (HL)
    LD (HL), 0
    BIT 0, B
    JR Z, .cc_r
    LD A, (TMP_A)
    SUB 6
    LD E, A
    LD HL, GRID
    ADD HL, DE
    RES 2, (HL)
.cc_r:
    BIT 1, B
    JR Z, .cc_d
    LD A, (TMP_A)
    INC A
    LD E, A
    LD HL, GRID
    ADD HL, DE
    RES 3, (HL)
.cc_d:
    BIT 2, B
    JR Z, .cc_l
    LD A, (TMP_A)
    ADD A, 6
    LD E, A
    LD HL, GRID
    ADD HL, DE
    RES 0, (HL)
.cc_l:
    BIT 3, B
    RET Z
    LD A, (TMP_A)
    DEC A
    LD E, A
    LD HL, GRID
    ADD HL, DE
    RES 1, (HL)
    RET

GET_CUR_IDX:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (P_STATE)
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
    LD A, (DRAW_LOCK)
    OR A
    LD A, 11                ; Yellow when free
    JR Z, .sc
    LD A, 8                 ; Bright Red when snake-drawing!
.sc:
    LD (IY+3), A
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
    JP NZ, PR_R17
    BIT 1, (HL)
    JP NZ, PR_R18
    BIT 2, (HL)
    JP NZ, PR_R20L
    BIT 3, (HL)
    JP NZ, PR_R20R
    RET
PR_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (LINE_CNT)
    LD HL, LINE_STR + 14
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
PR_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PEARL_ERR)
    LD HL, LINE_STR + 6
    CALL FMT2_A_HL
    LD A, (LOOP_OK)
    OR A
    JR Z, .r18_o
    LD A, 'O'
    LD (LINE_STR + 15), A
    LD A, 'K'
    LD (LINE_STR + 16), A
.r18_o:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
PR_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
PR_R20R:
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

STR_R17_STATIC: DB "PEARL   STG:1/3 CELLS:00                                ", 0
STR_R18_STATIC: DB "MASYU : PEARL:00 LOOP:NO   [6X6]                        ", 0
TPL_R17_DYN:    DB "STG:1/3 CELLS:00                ", 0
TPL_R18_DYN:    DB "PEARL:00 LOOP:NO   [6X6]        ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:DRAW MODE+ARROWS  [X]:CLEAR  [R]:RESET ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "DRAW 1 LOOP THRU ALL PEARLS! O:STRAIGHT+BEND  *:BEND+STR", 0
M_1:            DB "PEARL SOLVED!! SINGLE LOOP VALID! [Z]:NEXT [R]:RETRY    ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle4_assets/pr_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle4_assets/pr_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle4_assets/pr_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle4_assets/pr_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle4_assets/pr_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle4_assets/pr_levels.bin"
"""


def build_pearl():
    src = make_pearl_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_pearl.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_pearl.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_pearl.rom (PEARL 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_pearl()
