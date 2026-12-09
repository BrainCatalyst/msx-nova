#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #9 — MOSAIC 86 (build/pj06_mosaic.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 8x8 Mosaic / Fill-a-Pix Pixel-Art Logic Puzzle (3 Stages!)
  - Shade cells [Z] or mark white [X], 3x3 Neighborhood Sum Check,
    Satisfied Clues turn Green, Pixel-Art Reveal on Solve & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Pixel-Art 8x8 Targets + Partial Clue Masks ('#' = shaded pixel, '?' = clue shown)
MOSAIC_STAGES = [
    # Stage 1: Heart
    (
        [
            ".##..##.",
            "########",
            "########",
            "########",
            ".######.",
            "..####..",
            "...##...",
            "........",
        ],
        [
            "??.??.??",
            "?.????.?",
            ".??..??.",
            "??.??.??",
            ".??????.",
            "??.??.??",
            ".??..??.",
            "??.??.??",
        ],
    ),
    # Stage 2: Classic Alien
    (
        [
            "..#..#..",
            "...##...",
            "..####..",
            ".##..##.",
            "########",
            "#.####.#",
            "#.#..#.#",
            "...##...",
        ],
        [
            "??.??.??",
            "?.????.?",
            "??.??.??",
            ".??????.",
            "??.??.??",
            "?.????.?",
            "??.??.??",
            ".??..??.",
        ],
    ),
    # Stage 3: Crown
    (
        [
            "#..##..#",
            "##.##.##",
            "########",
            "########",
            "########",
            ".######.",
            ".######.",
            "........",
        ],
        [
            "??.??.??",
            ".??????.",
            "??.??.??",
            "?.????.?",
            "??.??.??",
            ".??????.",
            "??.??.??",
            "?.????.?",
        ],
    ),
]


def build_mo_levels():
    blob = bytearray()
    for art, mask in MOSAIC_STAGES:
        clues = []
        clue_cnt = 0
        for r in range(8):
            for c in range(8):
                if mask[r][c] == "?":
                    s = sum(
                        1
                        for dr in (-1, 0, 1)
                        for dc in (-1, 0, 1)
                        if 0 <= r + dr < 8 and 0 <= c + dc < 8 and art[r + dr][c + dc] == "#"
                    )
                    clues.append(s)
                    clue_cnt += 1
                else:
                    clues.append(255)
        assert clue_cnt > 10
        blob.extend(clues)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle2_assets")
    with open(os.path.join(out_dir, "mo_levels.bin"), "wb") as f:
        f.write(blob)


def make_mosaic_z80():
    build_mo_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
M_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..7
CUR_Y       EQU $C504       ; 0..7
CLUE_TOT    EQU $C505
CLUE_OK     EQU $C506
SHADE_CNT   EQU $C507
TMP_X       EQU $C508
TMP_Y       EQU $C509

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

CLUES       EQU $C540       ; 64B (0..9 or 255=none)
BOARD       EQU $C590       ; 64B (0=empty, 1=shaded, 2=white mark)
SUM_GRID    EQU $C5E0       ; 64B (0..9)
LINE_STR    EQU $C630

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
    LD BC, 1440
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1440
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1440
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1440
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
    CALL MO_UPDATE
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
    LD DE, 64
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUES
    LD BC, 64
    LDIR

    LD HL, BOARD
    LD DE, BOARD + 1
    LD BC, 63
    LD (HL), 0
    LDIR

    ; Count total clues
    LD HL, CLUES
    LD B, 64
    LD C, 0
.ct_l:
    LD A, (HL)
    CP 255
    JR Z, .ct_n
    INC C
.ct_n:
    INC HL
    DJNZ .ct_l
    LD A, C
    LD (CLUE_TOT), A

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
    CALL EVAL_PART1
    JP EVAL_PART2

EVAL_PART1:
    XOR A
    LD (CLUE_OK), A
    LD (SHADE_CNT), A

    LD HL, BOARD
    LD B, 64
    LD C, 0
.sc_l:
    LD A, (HL)
    CP 1
    JR NZ, .sc_n
    INC C
.sc_n:
    INC HL
    DJNZ .sc_l
    LD A, C
    LD (SHADE_CNT), A

    LD C, 0                 ; start row 0, 4 rows (0..3)
    LD B, 4
    JR EVAL_ROWS_CB

EVAL_PART2:
    LD C, 4                 ; start row 4, 4 rows (4..7)
    LD B, 4
    CALL EVAL_ROWS_CB

    LD A, (CLUE_OK)
    LD HL, CLUE_TOT
    CP (HL)
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 1                 ; "MOSAIC COMPLETE!! PIXEL ART REVEALED! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

EVAL_ROWS_CB:
.ev_y:
    PUSH BC
    LD B, 8
    LD E, 0                 ; x
.ev_x:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD (TMP_X), A
    PUSH DE
    LD D, 0
    LD E, A
    LD HL, CLUES
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 255
    JR Z, .ev_nx
    LD (TMP_Y), A           ; target clue 0..9
    CALL COUNT_3X3_EC       ; A = 0..9
    PUSH DE
    LD B, A
    LD A, (TMP_X)
    LD E, A
    LD D, 0
    LD HL, SUM_GRID
    ADD HL, DE
    LD (HL), B
    LD A, (TMP_Y)
    CP B
    JR NZ, .ev_no
    LD HL, CLUE_OK
    INC (HL)
.ev_no:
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

; Count 3x3 shaded cells around (E=x, C=y) -> returns A
COUNT_3X3_EC:
    PUSH DE
    LD H, 0                 ; sum
    ; dr = -1..1
    LD A, C
    OR A
    JR Z, .r0
    DEC A
    CALL SUM_ROW_A_E
.r0:
    LD A, C
    CALL SUM_ROW_A_E
    LD A, C
    CP 7
    JR NC, .dn
    INC A
    CALL SUM_ROW_A_E
.dn:
    LD A, H
    POP DE
    RET

; Add shaded cells in row A at cols (E-1, E, E+1) to H (preserves C, E!)
SUM_ROW_A_E:
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD B, A                 ; center idx
    LD A, E
    OR A
    JR Z, .sr_c
    LD A, B
    DEC A
    CALL ADD_SHADED_H
.sr_c:
    LD A, B
    CALL ADD_SHADED_H
    LD A, E
    CP 7
    RET NC
    LD A, B
    INC A
ADD_SHADED_H:
    PUSH DE
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    POP HL
    CP 1
    JR NZ, .ash_n
    INC H
.ash_n:
    POP DE
    RET

; Render 8x8 16x16px grid at cols 8..23, rows 0..15!
RENDER_BOARD:
    LD IX, RAM_PNT + 8
    LD DE, 0
    LD B, 8
.rb_y:
    PUSH BC
    LD B, 8
.rb_x:
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    CP 255
    JR NZ, .has_cl
    ; No clue: 1(unshaded), 5(shaded), 9(mark)
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    INC A
    JR .wr4
.has_cl:
    LD C, A                 ; clue 0..9
    LD HL, SUM_GRID
    ADD HL, DE
    LD A, (HL)
    CP C
    JR Z, .cl_ok
    ; Unmatched clue: 13+c*4 (unshaded) or 53+c*4 (shaded)
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    LD A, C
    JR Z, .uc_sh
    ADD A, A
    ADD A, A
    ADD A, 13
    JR .wr4
.uc_sh:
    ADD A, A
    ADD A, A
    ADD A, 53
    JR .wr4
.cl_ok:
    ; Matched Green clue: 93+c*4 (unshaded) or 133+c*4 (shaded)
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1
    LD A, C
    JR Z, .mc_sh
    ADD A, A
    ADD A, A
    ADD A, 93
    JR .wr4
.mc_sh:
    ADD A, A
    ADD A, A
    ADD A, 133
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
    LD DE, 48               ; 64 - 16 = 48!
    ADD IX, DE
    POP DE
    POP BC
    DEC B
    JP NZ, .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

MO_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .mo_s
    JP INIT_STAGE
.mo_s:
    LD A, (M_STATE)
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
    LD (M_STATE), A
    RET

.st_ev2:
    CALL EVAL_PART2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (M_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (CLUE_OK)
    LD HL, CLUE_TOT
    CP (HL)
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
    CP 7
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
    CP 7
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
    CALL GET_CUR_HL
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
    LD (M_STATE), A
    RET

.ck_mk:
    LD A, (K_MARK)
    LD HL, OLD_MARK
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_HL
    LD A, (HL)
    CP 2
    JR Z, .clr_c
    LD (HL), 2
    JR .re

GET_CUR_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (M_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 7            ; Cyan Cursor Frame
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
    JP NZ, MO_R17
    BIT 1, (HL)
    JP NZ, MO_R18
    BIT 2, (HL)
    JP NZ, MO_R20L
    BIT 3, (HL)
    JP NZ, MO_R20R
    RET
MO_R17:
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
MO_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (SHADE_CNT)
    LD HL, LINE_STR + 7
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MO_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
MO_R20R:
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

STR_R17_STATIC: DB "MOSAIC  STG:1/3 CLUES:00/00                             ", 0
STR_R18_STATIC: DB "FILLPIX SHADED:00   [3X3 NEIGHBORS]                     ", 0
TPL_R17_DYN:    DB "STG:1/3 CLUES:00/00             ", 0
TPL_R18_DYN:    DB "SHADED:00   [3X3 NEIGHBORS]     ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:SHADE  [X]:WHITE DOT  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "SHADE 3X3 AREAS TO MATCH EVERY CLUE! GREEN = MATCHED!   ", 0
M_1:            DB "MOSAIC COMPLETE!! PIXEL ART REVEALED! [Z]:NEXT [R]:RETRY", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle2_assets/mo_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle2_assets/mo_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle2_assets/mo_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle2_assets/mo_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle2_assets/mo_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle2_assets/mo_levels.bin"
"""


def build_mosaic():
    src = make_mosaic_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_mosaic.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_mosaic.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_mosaic.rom (MOSAIC 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_mosaic()
