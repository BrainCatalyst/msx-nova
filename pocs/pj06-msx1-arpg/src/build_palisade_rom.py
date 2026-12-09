#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #32 — PALISADE 86 (build/pj06_palisade.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Region-Division Edge Puzzle (4 Regions of Size 4, 3 Stages!)
  - [ARROWS]:Move, [Z]:Toggle Wall-Draw Lock -> [ARROWS]:Toggle Edge Between Cells,
    Real-Time Check: Clue Wall Counts (0..3) & BFS Region Size == 4!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 4x4 Palisade Stages: 4x4 region IDs (0..3, each size 4) + Clue Mask ('.' or '0'..'3')
PALISADE_STAGES = [
    # Stage 1
    (
        [
            "0011",
            "0011",
            "2233",
            "2233",
        ],
        [
            "2..2",
            ".2..",
            "..2.",
            "2..2",
        ],
    ),
    # Stage 2
    (
        [
            "0001",
            "0211",
            "2213",
            "2333",
        ],
        [
            "2.3.",
            "3..2",
            ".2.3",
            "3..2",
        ],
    ),
    # Stage 3
    (
        [
            "0111",
            "0012",
            "0322",
            "3332",
        ],
        [
            "?.?.",
            ".?.?",
            "?.?.",
            ".?.?",
        ],
    ),
]


def build_pl_levels():
    blob = bytearray()
    for reg_rows, clue_rows in PALISADE_STAGES:
        regs = [int(reg_rows[r][c]) for r in range(4) for c in range(4)]
        for k in range(4):
            assert regs.count(k) == 4
        clues = []
        for r in range(4):
            for c in range(4):
                ch = clue_rows[r][c]
                if ch == ".":
                    clues.append(255)
                else:
                    cur = regs[r * 4 + c]
                    w = 0
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = r + dr, c + dc
                        if not (0 <= nr < 4 and 0 <= nc < 4) or regs[nr * 4 + nc] != cur:
                            w += 1
                    if ch != "?":
                        assert w == int(ch), f"Clue mismatch at {(r,c)}: expected {w}, got {ch}"
                    clues.append(w)
        blob.extend(clues)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle7_assets")
    with open(os.path.join(out_dir, "pl_levels.bin"), "wb") as f:
        f.write(blob)


def make_palisade_z80():
    build_pl_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
P_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
WALL_LOCK   EQU $C505
CLUE_ERR    EQU $C506
REG_ERR     EQU $C507
Q_HEAD      EQU $C508
Q_TAIL      EQU $C509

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

CLUES       EQU $C540       ; 16B (255=none, 0..3)
WALLS       EQU $C550       ; 16B (bit 0=U, 1=R, 2=D, 3=L; outer borders fixed=1)
VISITED     EQU $C560       ; 16B
BFS_Q       EQU $C570       ; 20B
LINE_STR    EQU $C590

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
    LD BC, 144
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 144
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 144
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 144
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
    CALL PL_UPDATE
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
    LD DE, 16
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUES
    LD BC, 16
    LDIR

    ; Init WALLS with outer perimeter walls set
    LD B, 4
    LD C, 0
.iw_y:
    PUSH BC
    LD B, 4
    LD E, 0
.iw_x:
    XOR A
    LD D, A
    LD A, C
    OR A
    JR NZ, .nw1
    SET 0, D
.nw1:
    CP 3
    JR NZ, .nw2
    SET 2, D
.nw2:
    LD A, E
    OR A
    JR NZ, .nw3
    SET 3, D
.nw3:
    CP 3
    JR NZ, .nw4
    SET 1, D
.nw4:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, WALLS
    ADD HL, DE
    POP DE
    LD (HL), D
    INC E
    DJNZ .iw_x
    POP BC
    INC C
    DJNZ .iw_y

    XOR A
    LD (P_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (WALL_LOCK), A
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
    LD (CLUE_ERR), A
    LD (REG_ERR), A

    ; 1) Check clue wall counts
    LD B, 16
    LD DE, 0
.ce_l:
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    CP 255
    JR Z, .ce_n
    LD C, A                 ; target
    LD HL, WALLS
    ADD HL, DE
    LD A, (HL)
    ; Popcount of bits 0..3
    PUSH BC
    LD B, 4
    LD C, 0
.pc:
    RRCA
    JR NC, .pc_n
    INC C
.pc_n:
    DJNZ .pc
    LD A, C
    POP BC
    CP C
    JR Z, .ce_n
    LD HL, CLUE_ERR
    INC (HL)
.ce_n:
    INC E
    DJNZ .ce_l

    ; 2) BFS every cell -> every region must have size 4
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 15
    LD (HL), 0
    LDIR

    LD B, 16
    LD C, 0
.bf_outer:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .bf_nx
    LD (HL), 1
    LD A, C
    LD (BFS_Q), A
    XOR A
    LD (Q_HEAD), A
    INC A
    LD (Q_TAIL), A
.bf_in:
    LD A, (Q_HEAD)
    LD HL, Q_TAIL
    CP (HL)
    JR Z, .bf_dn
    LD E, A
    LD D, 0
    INC A
    LD (Q_HEAD), A
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)
    CALL ENQ_PL_NEI
    JR .bf_in
.bf_dn:
    LD A, (Q_TAIL)
    CP 4
    JR Z, .bf_nx
    LD HL, REG_ERR
    INC (HL)
.bf_nx:
    POP BC
    INC C
    DJNZ .bf_outer

    LD A, (CLUE_ERR)
    LD HL, REG_ERR
    ADD A, (HL)
    OR A
    JR Z, .win_m
    XOR A
    JP SET_MSG_A
.win_m:
    LD A, 1                 ; "PALISADE SOLVED!! 4 REGIONS OF 4! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

ENQ_PL_NEI:
    LD E, A
    LD D, 0
    LD HL, WALLS
    ADD HL, DE
    LD B, (HL)
    ; U (bit 0)
    BIT 0, B
    JR NZ, .pr
    LD A, E
    SUB 4
    CALL TRY_PL_E
.pr:
    BIT 1, B
    JR NZ, .pd
    LD A, E
    INC A
    CALL TRY_PL_E
.pd:
    BIT 2, B
    JR NZ, .pl
    LD A, E
    ADD A, 4
    CALL TRY_PL_E
.pl:
    BIT 3, B
    RET NZ
    LD A, E
    DEC A
    JP TRY_PL_E

TRY_PL_E:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tp_x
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
.tp_x:
    POP DE
    POP BC
    RET

; Render 4x4 24x24px cells at cols 10..21, rows 2..13!
RENDER_BOARD:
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
    LD HL, WALLS
    ADD HL, DE
    LD B, (HL)

    LD (IX+0), 14
    LD (IX+2), 15
    LD (IX+64), 16
    LD (IX+66), 17

    BIT 0, B
    LD A, 6
    JR Z, .w0
    INC A
.w0: LD (IX+1), A

    BIT 1, B
    LD A, 12
    JR Z, .w1
    INC A
.w1: LD (IX+34), A

    BIT 2, B
    LD A, 8
    JR Z, .w2
    INC A
.w2: LD (IX+65), A

    BIT 3, B
    LD A, 10
    JR Z, .w3
    INC A
.w3: LD (IX+32), A

    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    CP 255
    JR Z, .c_e
    ADD A, 2
    JR .c_w
.c_e:
    LD A, 1
.c_w:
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

PL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .pl_s
    JP INIT_STAGE
.pl_s:
    LD A, (P_STATE)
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
    LD (P_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (CLUE_ERR)
    LD HL, REG_ERR
    ADD A, (HL)
    OR A
    JR Z, .win
    XOR A
    LD (P_STATE), A
    RET
.win:
    LD A, 1
    LD (P_STATE), A
    RET

.play:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_dir
    LD A, (WALL_LOCK)
    XOR 1
    LD (WALL_LOCK), A
    LD A, 1
    CALL PLAY_SFX

.ck_dir:
    LD A, (WALL_LOCK)
    OR A
    JR NZ, .wall_mode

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
    RET Z
    LD A, (CUR_Y)
    CP 3
    RET NC
    INC A
    LD (CUR_Y), A
    LD A, 1
    JP PLAY_SFX

.wall_mode:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .wl_r
    LD A, (CUR_X)
    OR A
    RET Z
    CALL CUR_WALL_HL
    LD A, (HL)
    XOR 8
    LD (HL), A
    DEC HL
    LD A, (HL)
    XOR 2
    LD (HL), A
    JR .wl_done
.wl_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .wl_u
    LD A, (CUR_X)
    CP 3
    RET NC
    CALL CUR_WALL_HL
    LD A, (HL)
    XOR 2
    LD (HL), A
    INC HL
    LD A, (HL)
    XOR 8
    LD (HL), A
    JR .wl_done
.wl_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .wl_d
    LD A, (CUR_Y)
    OR A
    RET Z
    CALL CUR_WALL_HL
    LD A, (HL)
    XOR 1
    LD (HL), A
    LD DE, 4
    OR A
    SBC HL, DE
    LD A, (HL)
    XOR 4
    LD (HL), A
    JR .wl_done
.wl_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_Y)
    CP 3
    RET NC
    CALL CUR_WALL_HL
    LD A, (HL)
    XOR 4
    LD (HL), A
    LD DE, 4
    ADD HL, DE
    LD A, (HL)
    XOR 1
    LD (HL), A
.wl_done:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (P_STATE), A
    RET

CUR_WALL_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, WALLS
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (P_STATE)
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
    LD A, (WALL_LOCK)
    OR A
    LD A, 11
    JR Z, .sc
    LD A, 8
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
    JP NZ, PL_R17
    BIT 1, (HL)
    JP NZ, PL_R18
    BIT 2, (HL)
    JP NZ, PL_R20L
    BIT 3, (HL)
    JP NZ, PL_R20R
    RET
PL_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (CLUE_ERR)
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
PL_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (REG_ERR)
    LD HL, LINE_STR + 8
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
PL_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
PL_R20R:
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
    LD BC, 5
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
    BIT 7, A
    JR NZ, .r6
    LD A, 1
    LD (K_ACT), A
.r6:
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

STR_R17_STATIC: DB "PALISADESTG:1/3 CLUE-ERR:00                             ", 0
STR_R18_STATIC: DB "DIVIDE: REG-ERR:00  [4X4]                               ", 0
TPL_R17_DYN:    DB " STG:1/3 CLUE-ERR:00            ", 0
TPL_R18_DYN:    DB "REG-ERR:00  [4X4]               ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:WALL LOCK+ARROWS  [R]:RESET            ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "DIVIDE 4X4 INTO 4 REGIONS OF 4 CELLS! MATCH CLUES!      ", 0
M_1:            DB "PALISADE SOLVED!! 4 REGIONS OF 4! [Z]:NEXT [R]:RETRY    ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle7_assets/pl_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle7_assets/pl_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle7_assets/pl_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle7_assets/pl_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle7_assets/pl_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle7_assets/pl_levels.bin"
"""


def build_palisade():
    src = make_palisade_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_palisade.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_palisade.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_palisade.rom (PALISADE 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_palisade()
