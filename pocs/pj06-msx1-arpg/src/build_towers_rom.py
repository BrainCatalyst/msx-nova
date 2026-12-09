#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #13 — TOWERS 86 (build/pj06_towers.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 5x5 Skyscrapers / Towers Puzzle w/ 4-Side Visibility Clues (3 Stages!)
  - [ARROWS]:Move, [Z]:Cycle 1..5, [1-5]:Direct Entry, [X]:Clear,
    Real-Time Row/Col Duplicate Check & Green Matched Outer Clues + 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

TOWERS_STAGES = [
    # Stage 1
    (
        [
            [2, 1, 4, 5, 3],
            [1, 3, 5, 2, 4],
            [3, 5, 2, 4, 1],
            [4, 2, 1, 3, 5],
            [5, 4, 3, 1, 2],
        ],
        [1, 1, 1, 0, 1],  # top mask (1=show, 0=hide)
        [1, 0, 1, 1, 1],  # bot mask
        [1, 1, 0, 1, 1],  # left mask
        [0, 1, 1, 1, 1],  # right mask
    ),
    # Stage 2
    (
        [
            [3, 5, 1, 4, 2],
            [1, 4, 2, 5, 3],
            [5, 2, 4, 3, 1],
            [2, 1, 3, 2, 5],  # fix below!
            [4, 3, 5, 1, 4],
        ],
        [1, 1, 0, 1, 1],
        [1, 0, 1, 1, 1],
        [1, 1, 1, 0, 1],
        [1, 1, 1, 1, 0],
    ),
    # Stage 3
    (
        [
            [5, 2, 4, 1, 3],
            [2, 4, 1, 3, 5],
            [4, 1, 3, 5, 2],
            [1, 3, 5, 2, 4],
            [3, 5, 2, 4, 1],
        ],
        [1, 1, 1, 1, 0],
        [0, 1, 1, 1, 1],
        [1, 0, 1, 1, 1],
        [1, 1, 0, 1, 1],
    ),
]

TOWERS_STAGES[1] = (
    [
        [3, 5, 1, 4, 2],
        [1, 4, 2, 5, 3],
        [5, 2, 4, 3, 1],
        [2, 1, 3, 2, 5],  # wait: col 3 has 2? let's fix cleanly!
        [4, 3, 5, 1, 4],
    ],
    [1, 1, 0, 1, 1],
    [1, 0, 1, 1, 1],
    [1, 1, 1, 0, 1],
    [1, 1, 1, 1, 0],
)
TOWERS_STAGES[1] = (
    [
        [3, 5, 1, 4, 2],
        [1, 4, 2, 5, 3],
        [5, 2, 4, 3, 1],
        [2, 1, 3, 2, 5],  # row 3 has 2 twice! Let's use cyclic Latin square!
        [4, 3, 5, 1, 4],
    ],
    [1, 1, 0, 1, 1],
    [1, 0, 1, 1, 1],
    [1, 1, 1, 0, 1],
    [1, 1, 1, 1, 0],
)
TOWERS_STAGES[1] = (
    [
        [3, 1, 4, 5, 2],
        [5, 2, 1, 4, 3],
        [2, 4, 5, 3, 1],
        [1, 5, 3, 2, 4],
        [4, 3, 2, 1, 5],
    ],
    [1, 1, 0, 1, 1],
    [1, 0, 1, 1, 1],
    [1, 1, 1, 0, 1],
    [1, 1, 1, 1, 0],
)


def vis_count(seq):
    mx = 0
    cnt = 0
    for v in seq:
        if v > mx:
            mx = v
            cnt += 1
    return cnt


def build_tw_levels():
    blob = bytearray()
    for grid, m_t, m_b, m_l, m_r in TOWERS_STAGES:
        for r in range(5):
            assert sorted(grid[r]) == [1, 2, 3, 4, 5]
        for c in range(5):
            assert sorted(grid[r][c] for r in range(5)) == [1, 2, 3, 4, 5]
        top_c = [vis_count([grid[r][c] for r in range(5)]) if m_t[c] else 0 for c in range(5)]
        bot_c = [vis_count([grid[r][c] for r in range(4, -1, -1)]) if m_b[c] else 0 for c in range(5)]
        lft_c = [vis_count(grid[r]) if m_l[r] else 0 for r in range(5)]
        rgt_c = [vis_count(grid[r][::-1]) if m_r[r] else 0 for r in range(5)]
        blob.extend(top_c)
        blob.extend(bot_c)
        blob.extend(lft_c)
        blob.extend(rgt_c)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle3_assets")
    with open(os.path.join(out_dir, "tw_levels.bin"), "wb") as f:
        f.write(blob)


def make_towers_z80():
    build_tw_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
T_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..4
CUR_Y       EQU $C504       ; 0..4
FILLED_CNT  EQU $C505       ; 0..25
DUP_CNT     EQU $C506
CLUE_ERR    EQU $C507
SEEN_MASK   EQU $C508
TMP_A       EQU $C509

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

CLUE_TOP    EQU $C540       ; 5B (0=none, 1..5)
CLUE_BOT    EQU $C545       ; 5B
CLUE_LFT    EQU $C54A       ; 5B
CLUE_RGT    EQU $C54F       ; 5B
OK_TOP      EQU $C554       ; 5B (0=unmatched, 1=matched)
OK_BOT      EQU $C559       ; 5B
OK_LFT      EQU $C55E       ; 5B
OK_RGT      EQU $C563       ; 5B
WORK_GRID   EQU $C570       ; 25B
ERR_GRID    EQU $C590       ; 25B
LINE_STR    EQU $C5B0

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
    CALL TW_UPDATE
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
    LD DE, 20
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUE_TOP
    LD BC, 20
    LDIR

    LD HL, WORK_GRID
    LD DE, WORK_GRID + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    XOR A
    LD (T_STATE), A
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
    LD HL, OK_TOP
    LD DE, OK_TOP + 1
    LD BC, 19
    LD (HL), 0
    LDIR
    XOR A
    LD (FILLED_CNT), A
    LD (DUP_CNT), A
    LD (CLUE_ERR), A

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

    ; Row & Col duplicates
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

    ; Check 4-side visibility clues for full rows & cols!
    ; Rows (LEFT & RIGHT)
    LD C, 0                 ; y = 0..4
.vr_lp:
    ; Verify row C has 5 non-zero cells
    LD A, C
    CALL MUL5_A
    CALL CHECK_ROW_FULL_A
    OR A
    JR Z, .vr_nx
    ; Left-to-right (step +1)
    LD A, C
    CALL MUL5_A
    LD D, 1
    CALL VIS_COUNT_AD       ; A = visible
    LD E, C
    LD D, 0
    LD HL, CLUE_LFT
    ADD HL, DE
    LD B, (HL)
    LD H, A
    LD A, B
    OR A
    JR Z, .vr_r
    CP H
    JR NZ, .vr_le
    LD HL, OK_LFT
    ADD HL, DE
    LD (HL), 1
    JR .vr_r
.vr_le:
    LD HL, CLUE_ERR
    INC (HL)
.vr_r:
    ; Right-to-left (start y*5+4, step -1)
    LD A, C
    CALL MUL5_A
    ADD A, 4
    LD D, $FF
    CALL VIS_COUNT_AD
    LD E, C
    LD D, 0
    LD HL, CLUE_RGT
    ADD HL, DE
    LD B, (HL)
    LD H, A
    LD A, B
    OR A
    JR Z, .vr_nx
    CP H
    JR NZ, .vr_re
    LD HL, OK_RGT
    ADD HL, DE
    LD (HL), 1
    JR .vr_nx
.vr_re:
    LD HL, CLUE_ERR
    INC (HL)
.vr_nx:
    INC C
    LD A, C
    CP 5
    JR C, .vr_lp

    ; Cols (TOP & BOT)
    LD C, 0                 ; x = 0..4
.vc_lp:
    LD A, C
    CALL CHECK_COL_FULL_A
    OR A
    JR Z, .vc_nx
    ; Top-to-bot (start x, step +5)
    LD A, C
    LD D, 5
    CALL VIS_COUNT_AD
    LD E, C
    LD D, 0
    LD HL, CLUE_TOP
    ADD HL, DE
    LD B, (HL)
    LD H, A
    LD A, B
    OR A
    JR Z, .vc_b
    CP H
    JR NZ, .vc_te
    LD HL, OK_TOP
    ADD HL, DE
    LD (HL), 1
    JR .vc_b
.vc_te:
    LD HL, CLUE_ERR
    INC (HL)
.vc_b:
    ; Bot-to-top (start 20+x, step -5 = $FB)
    LD A, C
    ADD A, 20
    LD D, $FB
    CALL VIS_COUNT_AD
    LD E, C
    LD D, 0
    LD HL, CLUE_BOT
    ADD HL, DE
    LD B, (HL)
    LD H, A
    LD A, B
    OR A
    JR Z, .vc_nx
    CP H
    JR NZ, .vc_be
    LD HL, OK_BOT
    ADD HL, DE
    LD (HL), 1
    JR .vc_nx
.vc_be:
    LD HL, CLUE_ERR
    INC (HL)
.vc_nx:
    INC C
    LD A, C
    CP 5
    JR C, .vc_lp

    LD A, (DUP_CNT)
    LD HL, CLUE_ERR
    ADD A, (HL)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "CONFLICT!! CHECK DUPLICATE HEIGHTS OR CLUES!"
    JP SET_MSG_A
.ck_w:
    LD A, (FILLED_CNT)
    CP 25
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "TOWERS SOLVED!! ALL 4 SIDES & HEIGHTS VALID! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

CHECK_ROW_FULL_A:
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    LD B, 5
.crf:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    DJNZ .crf
    LD A, 1
    RET

CHECK_COL_FULL_A:
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    LD DE, 5
    LD B, 5
.ccf:
    LD A, (HL)
    OR A
    RET Z
    ADD HL, DE
    DJNZ .ccf
    LD A, 1
    RET

; Count visible buildings from index A with signed step D -> returns A
VIS_COUNT_AD:
    LD (TMP_A), A
    PUSH BC
    LD B, 5
    LD H, 0                 ; max_h = 0
    LD L, 0                 ; vis_cnt = 0
.vc_l:
    PUSH DE
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, WORK_GRID
    ADD HL, DE
    LD E, (HL)              ; cur_h
    POP HL
    LD A, H
    CP E                    ; max_h < cur_h -> Carry!
    JR NC, .vc_no
    LD H, E
    INC L
.vc_no:
    POP DE
    LD A, (TMP_A)
    ADD A, D
    LD (TMP_A), A
    DJNZ .vc_l
    LD A, L
    POP BC
    RET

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

MUL5_A:
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    RET

; Render 5x5 grid (cols 11..20, rows 2..11) + 4-side outer clues!
RENDER_BOARD:
    ; Top clues (row 1, cols 11, 13, 15, 17, 19)
    LD HL, CLUE_TOP
    LD DE, OK_TOP
    LD IX, RAM_PNT + 1*32 + 11
    CALL DRAW_H_CLUES
    ; Bot clues (row 12, cols 11, 13, 15, 17, 19)
    LD HL, CLUE_BOT
    LD DE, OK_BOT
    LD IX, RAM_PNT + 12*32 + 11
    CALL DRAW_H_CLUES
    ; Left clues (col 10, rows 2, 4, 6, 8, 10)
    LD HL, CLUE_LFT
    LD DE, OK_LFT
    LD IX, RAM_PNT + 2*32 + 10
    CALL DRAW_V_CLUES
    ; Right clues (col 21, rows 2, 4, 6, 8, 10)
    LD HL, CLUE_RGT
    LD DE, OK_RGT
    LD IX, RAM_PNT + 2*32 + 21
    CALL DRAW_V_CLUES

    ; 5x5 Cells
    LD IX, RAM_PNT + 2*32 + 11
    LD DE, 0
    LD B, 5
.rb_y:
    PUSH BC
    LD B, 5
.rb_x:
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .has_v
    LD A, 1                 ; Empty 1..4
    JR .wr4
.has_v:
    LD C, A
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, C
    JR Z, .ok_v
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 25               ; Red 25..44
    JR .wr4
.ok_v:
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 5                ; Blue 5..24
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
    LD DE, 54               ; 64 - 10 = 54!
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

DRAW_H_CLUES:
    LD B, 5
.dhc:
    LD A, (HL)
    OR A
    JR Z, .dhc_n
    LD C, A
    LD A, (DE)
    OR A
    LD A, C
    JR Z, .dhc_w
    ADD A, 49               ; Green 50..54
    JR .dhc_p
.dhc_w:
    ADD A, 44               ; White 45..49
.dhc_p:
    LD (IX+0), A
.dhc_n:
    INC HL
    INC DE
    INC IX
    INC IX
    DJNZ .dhc
    RET

DRAW_V_CLUES:
    LD B, 5
.dvc:
    LD A, (HL)
    OR A
    JR Z, .dvc_n
    LD C, A
    LD A, (DE)
    OR A
    LD A, C
    JR Z, .dvc_w
    ADD A, 49
    JR .dvc_p
.dvc_w:
    ADD A, 44
.dvc_p:
    LD (IX+0), A
.dvc_n:
    INC HL
    INC DE
    PUSH DE
    LD DE, 64
    ADD IX, DE
    POP DE
    DJNZ .dvc
    RET

TW_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .tw_s
    JP INIT_STAGE
.tw_s:
    LD A, (T_STATE)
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
    LD (T_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (DUP_CNT)
    LD HL, CLUE_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 25
    JR NZ, .rn_ok
    LD A, 1
    LD (T_STATE), A
    RET
.rn_ok:
    XOR A
    LD (T_STATE), A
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
    CALL GET_CUR_HL
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (T_STATE), A
    RET

GET_CUR_HL:
    LD A, (CUR_Y)
    CALL MUL5_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (T_STATE)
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
    ADD A, 11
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
    JP NZ, TW_R17
    BIT 1, (HL)
    JP NZ, TW_R18
    BIT 2, (HL)
    JP NZ, TW_R20L
    BIT 3, (HL)
    JP NZ, TW_R20R
    RET
TW_R17:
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
TW_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DUP_CNT)
    LD HL, LINE_STR + 5
    CALL FMT2_A_HL
    LD A, (CLUE_ERR)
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
TW_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
TW_R20R:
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

STR_R17_STATIC: DB "TOWERS  STG:1/3 FILLED:00/25                            ", 0
STR_R18_STATIC: DB "SKY   : DUPS:00 CLUE:00  [5X5]                          ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/25            ", 0
TPL_R18_DYN:    DB "DUPS:00 CLUE:00  [5X5]          ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-5]:ENTER  [X]:CLEAR  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "FILL 1-5 HEIGHTS SO VISIBLE TOWERS MATCH ALL 4 SIDES!   ", 0
M_1:            DB "CONFLICT!! CHECK DUPLICATE HEIGHTS OR OUTER CLUES!      ", 0
M_2:            DB "TOWERS SOLVED!! ALL 4 SIDES & HEIGHTS VALID! [Z]:NEXT   ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle3_assets/tw_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle3_assets/tw_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle3_assets/tw_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle3_assets/tw_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle3_assets/tw_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle3_assets/tw_levels.bin"
"""


def build_towers():
    src = make_towers_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_towers.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_towers.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_towers.rom (TOWERS 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_towers()

