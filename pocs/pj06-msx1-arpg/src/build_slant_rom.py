#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #7 — SLANT 86 (build/pj06_slant.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Slant / Gokigen Naname Logic Puzzle (3 Verified Stages!)
  - 7x7 Intersection Clues (White/Green/Red), Union-Find Cycle/Loop Detection,
    [Z/SPACE]:Toggle '/' -> '\\' -> Empty, [X]:Clear, & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Deterministic Acyclic 6x6 Slant Solutions + Partial Clue Masks
SLANT_MASKS = [
    [
        "1.2.1.1",
        ".3.2.3.",
        "2.2.2.2",
        ".3.2.3.",
        "2.2.2.2",
        ".2.3.3.",
        "1.1.2.0",
    ],
    [
        "1.12.1.",
        ".2.2.31",
        "2.2.3.1",
        "13.2.2.",
        ".2.23.2",
        "1.3.2.2",
        ".1.2.11",
    ],
    [
        "1.1.1.1",
        ".23.23.",
        "2.2.3.1",
        ".3.2.2.",
        "1.23.2.",
        ".2.2.31",
        "0.2.1.1",
    ],
]


def build_sl_levels():
    import random
    blob = bytearray()
    for stg_idx, mask_str in enumerate(SLANT_MASKS):
        rng = random.Random(2026 + stg_idx * 77)
        parent = list(range(49))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        deg = [0] * 49
        for r in range(6):
            for c in range(6):
                opts = ["/", "\\"]
                rng.shuffle(opts)
                chosen = None
                for ch in opts:
                    if ch == "/":
                        u, v = (r + 1) * 7 + c, r * 7 + (c + 1)
                    else:
                        u, v = r * 7 + c, (r + 1) * 7 + (c + 1)
                    ru, rv = find(u), find(v)
                    if ru != rv:
                        chosen = (u, v, ru, rv)
                        break
                assert chosen is not None, f"Failed acyclic Slant at {(r, c)}"
                u, v, ru, rv = chosen
                deg[u] += 1
                deg[v] += 1
                parent[ru] = rv

        clues = []
        for r in range(7):
            for c in range(7):
                if mask_str[r][c] == ".":
                    clues.append(255)
                else:
                    clues.append(deg[r * 7 + c])
        blob.extend(clues)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle2_assets")
    with open(os.path.join(out_dir, "sl_levels.bin"), "wb") as f:
        f.write(blob)


def make_slant_z80():
    build_sl_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
S_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
FILLED_CNT  EQU $C505       ; 0..36
LOOP_ERR    EQU $C506
CLUE_ERR    EQU $C507
TMP_A       EQU $C508
TMP_U       EQU $C509
TMP_V       EQU $C50A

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

CLUES       EQU $C540       ; 49B (0..4 or 255=none)
BOARD       EQU $C580       ; 36B (0=empty, 1='/', 2='\')
ERR_GRID    EQU $C5B0       ; 36B (0=ok, 1=in loop)
NODE_DEG    EQU $C5E0       ; 49B
PARENT      EQU $C620       ; 49B Union-Find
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
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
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
    CALL SL_UPDATE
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
    LD DE, 49
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUES
    LD BC, 49
    LDIR

    LD HL, BOARD
    LD DE, BOARD + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    ; Pre-fill RAM_PNT with BG=0 and static H/V grid lines around 13x13 board (cols 9..21, rows 1..13)!
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    LD B, 7
    LD C, 0
.gl_y:
    PUSH BC
    ; Row 1 + C*2: H-lines at cols 10,12,14,16,18,20
    LD A, C
    ADD A, A
    INC A
    CALL ROW_PTR_A
    LD DE, 10
    ADD HL, DE
    LD B, 6
.gl_hx:
    LD (HL), 4              ; SL_HLINE
    INC HL
    INC HL
    DJNZ .gl_hx
    POP BC
    LD A, C
    CP 6
    JR NC, .gl_nx
    PUSH BC
    ; Row 2 + C*2: V-lines at cols 9,11,13,15,17,19,21
    LD A, C
    ADD A, A
    ADD A, 2
    CALL ROW_PTR_A
    LD DE, 9
    ADD HL, DE
    LD B, 7
.gl_vx:
    LD (HL), 5              ; SL_VLINE
    INC HL
    INC HL
    DJNZ .gl_vx
    POP BC
.gl_nx:
    INC C
    DJNZ .gl_y

    XOR A
    LD (S_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    CALL EVAL_BOARD
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

ROW_PTR_A:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    RET

EVAL_BOARD:
    LD HL, ERR_GRID
    LD DE, ERR_GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    LD HL, NODE_DEG
    LD DE, NODE_DEG + 1
    LD BC, 48
    LD (HL), 0
    LDIR
    ; Init Union-Find PARENT[i] = i (0..48)
    LD HL, PARENT
    XOR A
    LD B, 49
.uf_i:
    LD (HL), A
    INC HL
    INC A
    DJNZ .uf_i

    XOR A
    LD (FILLED_CNT), A
    LD (LOOP_ERR), A
    LD (CLUE_ERR), A

    ; Scan 6x6 cells -> update NODE_DEG & Union-Find cycle check
    LD B, 6
    LD C, 0                 ; y = 0..5
.ev_y:
    PUSH BC
    LD B, 6
    LD E, 0                 ; x = 0..5
.ev_x:
    PUSH BC
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD (TMP_A), A
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .ev_nx
    LD HL, FILLED_CNT
    INC (HL)
    CP 1
    JR Z, .is_fwd
    ; '\' connects (x, y) and (x+1, y+1)
    LD A, C
    CALL MUL7_A
    ADD A, E
    LD (TMP_U), A
    ADD A, 8                ; (y+1)*7 + (x+1) = u + 8!
    LD (TMP_V), A
    JR .do_uv
.is_fwd:
    ; '/' connects (x, y+1) and (x+1, y)
    LD A, C
    INC A
    CALL MUL7_A
    ADD A, E
    LD (TMP_U), A
    LD A, C
    CALL MUL7_A
    ADD A, E
    INC A
    LD (TMP_V), A
.do_uv:
    ; Increment NODE_DEG[u] and NODE_DEG[v]
    PUSH DE
    LD A, (TMP_U)
    LD E, A
    LD D, 0
    LD HL, NODE_DEG
    ADD HL, DE
    INC (HL)
    LD A, (TMP_V)
    LD E, A
    LD HL, NODE_DEG
    ADD HL, DE
    INC (HL)
    ; Union-Find check
    LD A, (TMP_U)
    CALL UF_FIND_A
    LD B, A
    LD A, (TMP_V)
    CALL UF_FIND_A
    CP B
    JR NZ, .uf_join
    LD A, 1
    LD (LOOP_ERR), A
    LD A, (TMP_A)
    LD E, A
    LD HL, ERR_GRID
    ADD HL, DE
    LD (HL), 1
    JR .uv_dn
.uf_join:
    LD E, A
    LD D, 0
    LD HL, PARENT
    ADD HL, DE
    LD (HL), B
.uv_dn:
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

    ; Count mismatched clues
    LD B, 49
    LD HL, CLUES
    LD DE, NODE_DEG
.cm_l:
    LD A, (HL)
    CP 255
    JR Z, .cm_n
    LD C, A
    LD A, (DE)
    CP C
    JR Z, .cm_n
    LD A, (CLUE_ERR)
    INC A
    LD (CLUE_ERR), A
.cm_n:
    INC HL
    INC DE
    DJNZ .cm_l

    LD A, (LOOP_ERR)
    OR A
    JR Z, .ck_win
    LD A, 1                 ; "LOOP DETECTED!! SLANTS CANNOT FORM A CLOSED LOOP!"
    JP SET_MSG_A
.ck_win:
    LD A, (CLUE_ERR)
    OR A
    JR NZ, .not_w
    LD A, (FILLED_CNT)
    CP 36
    JR NZ, .not_w
    LD A, 2                 ; "SLANT SOLVED!! ALL CLUES MET & NO LOOPS! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX
.not_w:
    XOR A
    JP SET_MSG_A

UF_FIND_A:
    LD D, 0
.uf_l:
    LD E, A
    LD HL, PARENT
    ADD HL, DE
    LD E, (HL)
    CP E
    RET Z
    LD A, E
    JR .uf_l

MUL6_A:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    RET

MUL7_A:
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB D
    RET

; Render 7x7 intersection clues & 6x6 slant cells into 13x13 board (cols 9..21, rows 1..13)
RENDER_BOARD:
    ; 1) 7x7 Nodes at (9 + c*2, 1 + r*2)
    LD IX, CLUES
    LD IY, NODE_DEG
    LD B, 7
    LD C, 0
.rn_y:
    PUSH BC
    LD A, C
    ADD A, A
    INC A
    CALL ROW_PTR_A
    LD DE, 9
    ADD HL, DE
    LD B, 7
.rn_x:
    LD A, (IX+0)
    CP 255
    JR NZ, .has_cl
    LD A, 6                 ; SL_DOT
    JR .wr_n
.has_cl:
    LD D, A                 ; clue 0..4
    LD A, (IY+0)            ; deg
    CP D
    JR Z, .n_ok
    JR NC, .n_ov
    LD A, D
    ADD A, 7                ; White 7..11
    JR .wr_n
.n_ok:
    LD A, D
    ADD A, 12               ; Green 12..16
    JR .wr_n
.n_ov:
    LD A, D
    ADD A, 17               ; Red 17..21
.wr_n:
    LD (HL), A
    INC HL
    INC HL
    INC IX
    INC IY
    DJNZ .rn_x
    POP BC
    INC C
    DJNZ .rn_y

    ; 2) 6x6 Slant Cells at (10 + c*2, 2 + r*2)
    LD IX, BOARD
    LD IY, ERR_GRID
    LD B, 6
    LD C, 0
.rc_y:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, 2
    CALL ROW_PTR_A
    LD DE, 10
    ADD HL, DE
    LD B, 6
.rc_x:
    LD A, (IX+0)
    OR A
    JR NZ, .has_sl
    LD A, 1                 ; SL_EMP
    JR .wr_c
.has_sl:
    LD D, A
    LD A, (IY+0)
    OR A
    LD A, D
    JR Z, .sl_ok
    ADD A, 21               ; Red loop slash 22..23
    JR .wr_c
.sl_ok:
    INC A                   ; Blue slash 2..3
.wr_c:
    LD (HL), A
    INC HL
    INC HL
    INC IX
    INC IY
    DJNZ .rc_x
    POP BC
    INC C
    DJNZ .rc_y

    LD A, 1
    LD (BG_READY), A
    RET

SL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .sl_s
    JP INIT_STAGE
.sl_s:
    LD A, (S_STATE)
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
    LD (S_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (LOOP_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (CLUE_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 36
    JR NZ, .rn_ok
    LD A, 1
    LD (S_STATE), A
    RET
.rn_ok:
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
    CALL GET_CUR_HL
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
    CALL GET_CUR_HL
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (S_STATE), A
    RET

GET_CUR_HL:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (S_STATE)
    CP 1
    JR Z, .off
    ; 8x8 box at (10 + CUR_X*2, 2 + CUR_Y*2)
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
    LD (IY+3), 8            ; Bright Red 8x8 Box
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
    JP NZ, SL_R17
    BIT 1, (HL)
    JP NZ, SL_R18
    BIT 2, (HL)
    JP NZ, SL_R20L
    BIT 3, (HL)
    JP NZ, SL_R20R
    RET
SL_R17:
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
SL_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (CLUE_ERR)
    LD HL, LINE_STR + 6
    CALL FMT2_A_HL
    LD A, (LOOP_ERR)
    OR A
    JR Z, .r18_o
    LD A, 'E'
    LD (LINE_STR + 15), A
    LD A, 'R'
    LD (LINE_STR + 16), A
    LD A, 'R'
    LD (LINE_STR + 17), A
.r18_o:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SL_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SL_R20R:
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

STR_R17_STATIC: DB "SLANT   STG:1/3 SLANTS:00/36                            ", 0
STR_R18_STATIC: DB "GOKIGEN CLUES:00 LOOPS:OK   [6X6]                       ", 0
TPL_R17_DYN:    DB "STG:1/3 SLANTS:00/36            ", 0
TPL_R18_DYN:    DB "CLUES:00 LOOPS:OK   [6X6]       ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:SLANT  [X]:CLEAR  [R]:RESET STAGE      ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PLACE / OR \\ TO MATCH NODE CLUES! NO CLOSED LOOPS!      ", 0
M_1:            DB "LOOP DETECTED!! SLANTS CANNOT FORM A CLOSED LOOP!       ", 0
M_2:            DB "SLANT SOLVED!! ALL CLUES MET & NO LOOPS! [Z]:NEXT       ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle2_assets/sl_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle2_assets/sl_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle2_assets/sl_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle2_assets/sl_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle2_assets/sl_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle2_assets/sl_levels.bin"
"""


def build_slant():
    src = make_slant_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_slant.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_slant.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_slant.rom (SLANT 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_slant()
