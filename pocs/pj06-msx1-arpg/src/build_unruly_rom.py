#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #26 — UNRULY 86 (build/pj06_unruly.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Binairo / Takuzu Puzzle (3 Verified Stages!)
  - [ARROWS]:Move, [Z]:Toggle White/Black, [X]:Clear,
    Real-Time Check: No 3-in-a-Row & Equal 3 White / 3 Black per Row & Col!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 6x6 Binairo Solutions + Given Mask ('1'=White, '2'=Black, '.'=Empty)
UNRULY_STAGES = [
    # Stage 1
    (
        [
            "121212",
            "212121",
            "112212",
            "221121",
            "122112",
            "211221",
        ],
        [
            "1.1..2",
            ".1..2.",
            "1.2...",
            "...1.1",
            ".2..1.",
            "2..2.1",
        ],
    ),
    # Stage 2
    (
        [
            "112122",
            "221211",
            "121221",
            "212112",
            "122121",
            "211212",
        ],
        [
            "1...22",
            ".2.2..",
            "..1..1",
            "2..1..",
            ".22...",
            "2..2.2",
        ],
    ),
    # Stage 3
    (
        [
            "211212",
            "122121",
            "212112",
            "121221",
            "221121",
            "112212",
        ],
        [
            "2.1..2",
            ".2..2.",
            "..2.1.",
            ".2..2.",
            "2.1..1",
            "1..2.2",
        ],
    ),
]


def build_ur_levels():
    blob = bytearray()
    for sol, giv in UNRULY_STAGES:
        for r in range(6):
            row = sol[r]
            assert row.count("1") == 3 and row.count("2") == 3
            assert "111" not in row and "222" not in row
        for c in range(6):
            col = "".join(sol[r][c] for r in range(6))
            assert col.count("1") == 3 and col.count("2") == 3
            assert "111" not in col and "222" not in col
        for r in range(6):
            for c in range(6):
                ch = giv[r][c]
                if ch == ".":
                    blob.append(0)
                else:
                    assert ch == sol[r][c]
                    blob.append(int(ch))
    out_dir = os.path.join(BASE_DIR, "build", "puzzle6_assets")
    with open(os.path.join(out_dir, "ur_levels.bin"), "wb") as f:
        f.write(blob)


def make_unruly_z80():
    build_ur_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
U_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
FILLED_CNT  EQU $C505       ; 0..36
TRIP_ERR    EQU $C506
BAL_ERR     EQU $C507
W_CNT       EQU $C508
B_CNT       EQU $C509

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

FIXED       EQU $C540       ; 36B (0, 1, 2)
GRID        EQU $C570       ; 36B (0=empty, 1=white, 2=black)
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
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 168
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
    CALL UR_UPDATE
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
    LD DE, FIXED
    LD BC, 36
    LDIR
    LD HL, FIXED
    LD DE, GRID
    LD BC, 36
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
    XOR A
    LD (TRIP_ERR), A
    LD (BAL_ERR), A
    LD (FILLED_CNT), A

    ; Count FILLED_CNT
    LD HL, GRID
    LD B, 36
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

    ; Check 6 rows
    LD B, 6
    LD C, 0
.rk_y:
    PUSH BC
    LD A, C
    CALL MUL6_A
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    XOR A
    LD (W_CNT), A
    LD (B_CNT), A
    LD B, 6
.rk_x:
    LD A, (HL)
    CP 1
    JR NZ, .rk_2
    LD IX, W_CNT
    INC (IX+0)
    JR .rk_n
.rk_2:
    CP 2
    JR NZ, .rk_n
    LD IX, B_CNT
    INC (IX+0)
.rk_n:
    INC HL
    DJNZ .rk_x
    LD A, (W_CNT)
    CP 4
    JR NC, .rk_be
    LD A, (B_CNT)
    CP 4
    JR C, .rk_tr
.rk_be:
    LD HL, BAL_ERR
    INC (HL)
.rk_tr:
    ; Check 3-in-a-row in row C (indices 0..3)
    LD A, C
    CALL MUL6_A
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD B, 4
.rt_l:
    LD A, (HL)
    OR A
    JR Z, .rt_n
    INC HL
    CP (HL)
    JR NZ, .rt_n2
    INC HL
    CP (HL)
    JR NZ, .rt_n3
    LD IX, TRIP_ERR
    INC (IX+0)
.rt_n3:
    DEC HL
.rt_n2:
    DEC HL
.rt_n:
    INC HL
    DJNZ .rt_l
    POP BC
    INC C
    DJNZ .rk_y

    ; Check 6 cols
    LD B, 6
    LD C, 0
.ck_x:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    XOR A
    LD (W_CNT), A
    LD (B_CNT), A
    LD DE, 6
    LD B, 6
.ck_y:
    LD A, (HL)
    CP 1
    JR NZ, .ck_2
    LD IX, W_CNT
    INC (IX+0)
    JR .ck_n
.ck_2:
    CP 2
    JR NZ, .ck_n
    LD IX, B_CNT
    INC (IX+0)
.ck_n:
    ADD HL, DE
    DJNZ .ck_y
    LD A, (W_CNT)
    CP 4
    JR NC, .ck_be
    LD A, (B_CNT)
    CP 4
    JR C, .ck_tr
.ck_be:
    LD HL, BAL_ERR
    INC (HL)
.ck_tr:
    LD E, C
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD B, 4
    LD DE, 6
.ct_l:
    LD A, (HL)
    OR A
    JR Z, .ct_n
    PUSH HL
    ADD HL, DE
    CP (HL)
    JR NZ, .ct_p
    ADD HL, DE
    CP (HL)
    JR NZ, .ct_p
    LD IX, TRIP_ERR
    INC (IX+0)
.ct_p:
    POP HL
.ct_n:
    ADD HL, DE
    DJNZ .ct_l
    POP BC
    INC C
    DJNZ .ck_x

    LD A, (TRIP_ERR)
    OR A
    JR Z, .ck_b
    LD A, 1                 ; "NO 3 IN A ROW ALLOWED!!"
    JP SET_MSG_A
.ck_b:
    LD A, (BAL_ERR)
    OR A
    JR Z, .ck_w
    LD A, 2                 ; "ROW/COL EXCEEDS 3 OF SAME COLOR!!"
    JP SET_MSG_A
.ck_w:
    LD A, (FILLED_CNT)
    CP 36
    JR Z, .win_m
    XOR A
    JP SET_MSG_A
.win_m:
    LD A, 3                 ; "UNRULY SOLVED!! [Z]:NEXT STAGE [R]:RETRY"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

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
    LD HL, FIXED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .not_f
    ; Fixed 1->13, 2->17
    CP 1
    LD A, 13
    JR Z, .wr4
    LD A, 17
    JR .wr4
.not_f:
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 0->1, 1->5, 2->9
    ADD A, A
    ADD A, A
    INC A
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

UR_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ur_s
    JP INIT_STAGE
.ur_s:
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
    LD A, (TRIP_ERR)
    LD HL, BAL_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 36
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
    JR Z, .ck_clr
    CALL CUR_EDIT_HL
    OR A
    RET NZ
    LD A, (HL)
    INC A
    CP 3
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
    CALL CUR_EDIT_HL
    OR A
    RET NZ
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (U_STATE), A
    RET

CUR_EDIT_HL:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, FIXED
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ
    LD HL, GRID
    ADD HL, DE
    XOR A
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (U_STATE)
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
    JP NZ, UR_R17
    BIT 1, (HL)
    JP NZ, UR_R18
    BIT 2, (HL)
    JP NZ, UR_R20L
    BIT 3, (HL)
    JP NZ, UR_R20R
    RET
UR_R17:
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
UR_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (TRIP_ERR)
    LD HL, LINE_STR + 5
    CALL FMT2_A_HL
    LD A, (BAL_ERR)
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
UR_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
UR_R20R:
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

STR_R17_STATIC: DB "UNRULY  STG:1/3 FILLED:00/36                            ", 0
STR_R18_STATIC: DB "TAKUZU: TRIP:00 BAL:00  [6X6]                           ", 0
TPL_R17_DYN:    DB "STG:1/3 FILLED:00/36            ", 0
TPL_R18_DYN:    DB "TRIP:00 BAL:00  [6X6]           ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:WHITE/BLACK  [X]:CLEAR  [R]:RESET      ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3
M_0:            DB "BALANCE 3 WHITE & 3 BLACK PER ROW/COL! NO 3 IN A ROW!   ", 0
M_1:            DB "NO 3 IN A ROW ALLOWED!! CHECK ADJACENT CELLS!           ", 0
M_2:            DB "ROW/COL EXCEEDS 3 OF SAME COLOR!!                       ", 0
M_3:            DB "UNRULY SOLVED!! [Z]:NEXT STAGE [R]:RETRY                ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle6_assets/ur_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle6_assets/ur_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle6_assets/ur_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle6_assets/ur_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle6_assets/ur_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle6_assets/ur_levels.bin"
"""


def build_unruly():
    src = make_unruly_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_unruly.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_unruly.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_unruly.rom (UNRULY 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_unruly()
