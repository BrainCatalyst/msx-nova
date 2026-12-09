#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #15 — DOMINOSA 86 (build/pj06_dominosa.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 5x4 Dominosa Domino-Pairing Puzzle (Digits 0..3 -> 10 Unique Pairs 00..33!)
  - Joined Cream Domino Tile Visuals + Live 10-Pair Checklist (White/Green/Red),
    [ARROWS]:Move, [Z]:Pair Right, [X]:Pair Down, [R]:Reset & 60-Col HUD!
"""
import os
import random
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Valid 5x4 Domino Tilings -> assign all 10 unique pairs (0..3, 0..3) deterministically!
DOMINO_TILINGS = [
    # Stage 1: mix of H and V dominoes
    [
        ((0, 0), (0, 1)), ((0, 2), (1, 2)), ((0, 3), (0, 4)),
        ((1, 0), (2, 0)), ((1, 1), (2, 1)), ((1, 3), (1, 4)),
        ((2, 2), (2, 3)), ((2, 4), (3, 4)), ((3, 0), (3, 1)), ((3, 2), (3, 3)),
    ],
    # Stage 2
    [
        ((0, 0), (1, 0)), ((0, 1), (0, 2)), ((0, 3), (1, 3)), ((0, 4), (1, 4)),
        ((1, 1), (1, 2)), ((2, 0), (2, 1)), ((2, 2), (3, 2)), ((2, 3), (2, 4)),
        ((3, 0), (3, 1)), ((3, 3), (3, 4)),
    ],
    # Stage 3
    [
        ((0, 0), (0, 1)), ((0, 2), (0, 3)), ((0, 4), (1, 4)),
        ((1, 0), (2, 0)), ((1, 1), (1, 2)), ((1, 3), (2, 3)),
        ((2, 1), (2, 2)), ((2, 4), (3, 4)), ((3, 0), (3, 1)), ((3, 2), (3, 3)),
    ],
]


def build_dm_levels():
    pairs = [(i, j) for i in range(4) for j in range(i, 4)]
    assert len(pairs) == 10
    blob = bytearray()
    for si, tiling in enumerate(DOMINO_TILINGS):
        assert len(tiling) == 10
        used = set()
        for (r1, c1), (r2, c2) in tiling:
            assert abs(r1 - r2) + abs(c1 - c2) == 1
            assert (r1, c1) not in used and (r2, c2) not in used
            used.add((r1, c1))
            used.add((r2, c2))
        assert len(used) == 20
        rng = random.Random(3030 + si * 91)
        shuffled = list(pairs)
        rng.shuffle(shuffled)
        grid = [0] * 20
        for ((r1, c1), (r2, c2)), (a, b) in zip(tiling, shuffled):
            if rng.randint(0, 1):
                a, b = b, a
            grid[r1 * 5 + c1] = a
            grid[r2 * 5 + c2] = b
        blob.extend(grid)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle3_assets")
    with open(os.path.join(out_dir, "dm_levels.bin"), "wb") as f:
        f.write(blob)


def make_dominosa_z80():
    build_dm_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
D_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..4
CUR_Y       EQU $C504       ; 0..3
DOMINO_CNT  EQU $C505       ; 0..10
DUP_ERR     EQU $C506
UNIQ_OK     EQU $C507
TMP_A       EQU $C508
TMP_B       EQU $C509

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
K_HPAIR     EQU $C52C
K_VPAIR     EQU $C52D
K_RST       EQU $C52E
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_HPAIR   EQU $C533
OLD_VPAIR   EQU $C534
OLD_RST     EQU $C535

DIGITS      EQU $C540       ; 20B (0..3)
LINK        EQU $C560       ; 20B (0=none, 1=R, 2=L, 3=D, 4=U)
PAIR_CNT    EQU $C580       ; 10B (count for 00..33)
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
    LD BC, 888
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 888
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 888
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 888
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
    CALL DM_UPDATE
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
    LD DE, DIGITS
    LD BC, 20
    LDIR

    LD HL, LINK
    LD DE, LINK + 1
    LD BC, 19
    LD (HL), 0
    LDIR

    XOR A
    LD (D_STATE), A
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
    LD HL, PAIR_CNT
    LD DE, PAIR_CNT + 1
    LD BC, 9
    LD (HL), 0
    LDIR
    XOR A
    LD (DOMINO_CNT), A
    LD (DUP_ERR), A
    LD (UNIQ_OK), A

    LD E, 0                 ; idx = 0..19
    LD B, 20
.ev_l:
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD A, (HL)
    CP 1                    ; Right partner at idx+1
    JR Z, .p_r
    CP 3                    ; Down partner at idx+5
    JR Z, .p_d
    JR .ev_n
.p_r:
    LD A, E
    INC A
    JR .cnt_p
.p_d:
    LD A, E
    ADD A, 5
.cnt_p:
    LD (TMP_A), A           ; partner idx
    LD HL, DIGITS
    ADD HL, DE
    LD C, (HL)              ; d1
    PUSH DE
    LD E, A
    LD HL, DIGITS
    ADD HL, DE
    LD A, (HL)              ; d2
    POP DE
    ; Sort (C, A) so C <= A
    CP C
    JR NC, .ord_ok
    LD H, C
    LD C, A
    LD A, H
.ord_ok:
    SUB C
    LD (TMP_B), A           ; A - C
    LD A, C
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, PAIR_OFF
    ADD HL, DE
    LD A, (HL)
    LD HL, TMP_B
    ADD A, (HL)             ; pair_idx = 0..9!
    LD E, A
    LD HL, PAIR_CNT
    ADD HL, DE
    INC (HL)
    LD HL, DOMINO_CNT
    INC (HL)
    POP DE
.ev_n:
    INC E
    DJNZ .ev_l

    ; Count DUP_ERR and UNIQ_OK across 10 pairs
    LD HL, PAIR_CNT
    LD B, 10
.ck_p:
    LD A, (HL)
    CP 1
    JR Z, .p_ok
    CP 2
    JR C, .p_nx
    LD A, (DUP_ERR)
    INC A
    LD (DUP_ERR), A
    JR .p_nx
.p_ok:
    LD A, (UNIQ_OK)
    INC A
    LD (UNIQ_OK), A
.p_nx:
    INC HL
    DJNZ .ck_p

    LD A, (DUP_ERR)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "DUPLICATE DOMINO!! EACH PAIR 00..33 CAN APPEAR ONCE!"
    JP SET_MSG_A
.ck_w:
    LD A, (DOMINO_CNT)
    CP 10
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "DOMINOSA SOLVED!! ALL 10 PAIRS UNIQUE! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

PAIR_OFF: DB 0, 4, 7, 9

; Render 5x4 grid (cols 3..12, rows 3..10) + 10-pair checklist (cols 16..27, rows 3..11)!
RENDER_BOARD:
    ; 1) 5x4 Grid
    LD IX, RAM_PNT + 3*32 + 3
    LD DE, 0
    LD B, 4
.rb_y:
    PUSH BC
    LD B, 5
.rb_x:
    LD HL, DIGITS
    ADD HL, DE
    LD C, (HL)              ; 0..3
    LD HL, LINK
    ADD HL, DE
    LD A, (HL)              ; 0=unpaired, 1..4=R/L/D/U
    OR A
    JR NZ, .is_lnk
    LD A, C
    ADD A, A
    ADD A, A
    INC A                   ; 1..16 (unpaired)
    JR .wr4
.is_lnk:
    DEC A                   ; 0..3
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; 0, 16, 32, 48
    LD H, A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, H
    ADD A, 17               ; 17..80 (joined cream!)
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

    ; 2) 10-Pair Checklist in 2 columns x 5 rows at (col 17, row 3..11) and (col 21, row 3..11)
    LD B, 10
    LD C, 0
.ck_dr:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, PAIR_CNT
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .c_w
    CP 1
    JR Z, .c_g
    LD A, C
    ADD A, 101              ; Red dup 101..110
    JR .c_put
.c_w:
    LD A, C
    ADD A, 81               ; White unused 81..90
    JR .c_put
.c_g:
    LD A, C
    ADD A, 91               ; Green ok 91..100
.c_put:
    ; Position: if C < 5 -> row 3 + C*2, col 17; else -> row 3 + (C-5)*2, col 21
    PUSH AF
    LD A, C
    CP 5
    JR C, .col1
    SUB 5
    LD E, 21
    JR .calc_p
.col1:
    LD E, 17
.calc_p:
    ADD A, A
    ADD A, 3
    LD L, A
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
    POP BC
    INC C
    DJNZ .ck_dr

    LD A, 1
    LD (BG_READY), A
    RET

DM_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .dm_s
    JP INIT_STAGE
.dm_s:
    LD A, (D_STATE)
    CP 2
    JR Z, .st_ev
    CP 3
    JR Z, .st_rn
    OR A
    JR Z, .play
.next_chk:
    LD A, (K_HPAIR)
    LD HL, OLD_HPAIR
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
    LD (D_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (DUP_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (DOMINO_CNT)
    CP 10
    JR NZ, .rn_ok
    LD A, 1
    LD (D_STATE), A
    RET
.rn_ok:
    XOR A
    LD (D_STATE), A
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
    JR Z, .ck_hp
    LD A, (CUR_Y)
    CP 3
    JR NC, .ck_hp
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_hp:
    LD A, (K_HPAIR)
    LD HL, OLD_HPAIR
    CALL EDGE_KEY
    OR A
    JR Z, .ck_vp
    LD A, (CUR_X)
    CP 4
    RET NC
    CALL GET_CUR_IDX
    LD B, A                 ; idx1
    LD C, A
    INC C                   ; idx2 = idx1 + 1
    ; If already paired H (LINK[idx1]==1), unlink both!
    LD E, B
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .un_both
    ; Unlink any existing pairs on idx1 and idx2, then link H (1, 2)
    LD A, B
    CALL UNLINK_CELL_A
    LD A, C
    CALL UNLINK_CELL_A
    LD E, B
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD (HL), 1
    LD E, C
    LD HL, LINK
    ADD HL, DE
    LD (HL), 2
    JR .re

.ck_vp:
    LD A, (K_VPAIR)
    LD HL, OLD_VPAIR
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_Y)
    CP 3
    RET NC
    CALL GET_CUR_IDX
    LD B, A
    ADD A, 5
    LD C, A
    LD E, B
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD A, (HL)
    CP 3
    JR Z, .un_both
    LD A, B
    CALL UNLINK_CELL_A
    LD A, C
    CALL UNLINK_CELL_A
    LD E, B
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD (HL), 3
    LD E, C
    LD HL, LINK
    ADD HL, DE
    LD (HL), 4
    JR .re

.un_both:
    LD A, B
    CALL UNLINK_CELL_A
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (D_STATE), A
    RET

; Unlink cell A and its current partner (preserves B, C)
UNLINK_CELL_A:
    PUSH BC
    LD E, A
    LD D, 0
    LD HL, LINK
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ul_ex
    LD (HL), 0
    ; Find partner: 1->+1, 2->-1, 3->+5, 4->-5
    CP 1
    JR Z, .p_p1
    CP 2
    JR Z, .p_m1
    CP 3
    JR Z, .p_p5
    LD A, E
    SUB 5
    JR .clr_p
.p_p1:
    LD A, E
    INC A
    JR .clr_p
.p_m1:
    LD A, E
    DEC A
    JR .clr_p
.p_p5:
    LD A, E
    ADD A, 5
.clr_p:
    LD E, A
    LD HL, LINK
    ADD HL, DE
    LD (HL), 0
.ul_ex:
    POP BC
    RET

GET_CUR_IDX:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_Y
    ADD A, (HL)             ; y*5
    LD HL, CUR_X
    ADD A, (HL)
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (D_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 3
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
    JP NZ, DM_R17
    BIT 1, (HL)
    JP NZ, DM_R18
    BIT 2, (HL)
    JP NZ, DM_R20L
    BIT 3, (HL)
    JP NZ, DM_R20R
    RET
DM_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (DOMINO_CNT)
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
DM_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (UNIQ_OK)
    LD HL, LINE_STR + 7
    CALL FMT2_A_HL
    LD A, (DUP_ERR)
    LD HL, LINE_STR + 15
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
DM_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
DM_R20R:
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
    LD (K_HPAIR), A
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
    LD (K_HPAIR), A
.r6:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_VPAIR), A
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

STR_R17_STATIC: DB "DOMINOSA STG:1/3 PAIRS:00/10                            ", 0
STR_R18_STATIC: DB "PAIRS : UNIQUE:00 DUPS:00 [00..33]                      ", 0
TPL_R17_DYN:    DB " STG:1/3 PAIRS:00/10            ", 0
TPL_R18_DYN:    DB "UNIQUE:00 DUPS:00 [00..33]      ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:PAIR RIGHT  [X]:PAIR DOWN  [R]:RESET   ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PAIR ADJACENT DIGITS INTO ALL 10 UNIQUE DOMINOES 00..33!", 0
M_1:            DB "DUPLICATE DOMINO!! EACH PAIR 00..33 CAN APPEAR ONCE!    ", 0
M_2:            DB "DOMINOSA SOLVED!! ALL 10 PAIRS UNIQUE! [Z]:NEXT [R]:TRY ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle3_assets/dm_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle3_assets/dm_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle3_assets/dm_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle3_assets/dm_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle3_assets/dm_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle3_assets/dm_levels.bin"
"""


def build_dominosa():
    src = make_dominosa_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_dominosa.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_dominosa.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_dominosa.rom (DOMINOSA 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_dominosa()

