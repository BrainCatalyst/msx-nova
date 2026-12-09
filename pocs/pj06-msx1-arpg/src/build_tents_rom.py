#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #4 — TENTS 86 (build/pj06_tents.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Tents & Trees Logic Puzzle (3 Verified Stages!)
  - Trees + Row/Column Clue Digits (turn Green when satisfied!),
    Place Tents ([Z/SPACE]) or Grass Marks ([X]), No Adjacent Tents (incl. diagonal),
    1-to-1 Tree-Tent Matching & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# Each 6x6 Tents stage defined by explicit Tree positions & valid Tent positions (automatically derives exact row/col clues & checks 0-adjacency!):
TN_SOLUTIONS = [
    # Stage 1: 7 trees & 7 tents (non-touching, each tent ortho-adjacent to its tree)
    ([(0, 1), (0, 4), (2, 0), (2, 3), (3, 5), (4, 1), (5, 3)],
     [(0, 0), (0, 5), (2, 1), (2, 4), (4, 5), (4, 0), (5, 2)]),
    # Stage 2: 6 trees & 6 tents
    ([(0, 2), (1, 0), (1, 5), (3, 2), (4, 4), (5, 1)],
     [(0, 1), (2, 0), (0, 5), (3, 3), (4, 5), (5, 0)]),
    # Stage 3: 7 trees & 7 tents (all non-touching!)
    ([(0, 0), (0, 3), (2, 2), (2, 5), (4, 0), (4, 3), (5, 5)],
     [(0, 1), (0, 4), (2, 1), (3, 5), (5, 0), (4, 2), (5, 4)]),
]


def build_tn_levels():
    blob = bytearray()
    for trees, tents in TN_SOLUTIONS:
        assert len(trees) == len(tents)
        # Verify 1-to-1 ortho adjacency & no two tents touch (even diagonally)
        tset = set(tents)
        assert len(tset) == len(tents)
        for i, (tr, tc) in enumerate(trees):
            sr, sc = tents[i]
            assert abs(tr - sr) + abs(tc - sc) == 1, f"Tree {(tr,tc)} not adjacent to tent {(sr,sc)}"
        for r, c in tents:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) != (0, 0):
                        assert (r + dr, c + dc) not in tset, f"Touching tents at {(r,c)} and {(r+dr,c+dc)}"
        row_clues = [sum(1 for (tr, tc) in tents if tr == r) for r in range(6)]
        col_clues = [sum(1 for (tr, tc) in tents if tc == c) for c in range(6)]
        # Record: 36B grid (0=empty, 2=tree) + 6B row_clues + 6B col_clues + 1B tree_cnt = 49B!
        g = [0] * 36
        for (tr, tc) in trees:
            g[tr * 6 + tc] = 2
        blob.extend(g)
        blob.extend(row_clues)
        blob.extend(col_clues)
        blob.append(len(trees))
    out_dir = os.path.join(BASE_DIR, "build", "puzzle1_assets")
    with open(os.path.join(out_dir, "tn_levels.bin"), "wb") as f:
        f.write(blob)


def make_tents_z80():
    build_tn_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
T_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
TREE_CNT    EQU $C505
TENT_CNT    EQU $C506
ADJ_ERR     EQU $C507
CLUE_OK     EQU $C508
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
K_MARK      EQU $C52D
K_RST       EQU $C52E
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_ACT     EQU $C533
OLD_MARK    EQU $C534
OLD_RST     EQU $C535

BOARD       EQU $C540       ; 36B (0=Empty, 1=Tent, 2=Tree, 3=GrassMark)
ROW_CLUE    EQU $C570       ; 6B
COL_CLUE    EQU $C576       ; 6B
ROW_NOW     EQU $C580       ; 6B
COL_NOW     EQU $C586       ; 6B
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
    CALL TENTS_UPDATE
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
    LD DE, BOARD
    LD BC, 36
    LDIR
    LD DE, ROW_CLUE
    LD BC, 6
    LDIR
    LD DE, COL_CLUE
    LD BC, 6
    LDIR
    LD A, (HL)
    LD (TREE_CNT), A

    XOR A
    LD (T_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    CALL EVAL_AND_RENDER
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

EVAL_AND_RENDER:
    ; Clear ROW_NOW & COL_NOW
    LD HL, ROW_NOW
    LD DE, ROW_NOW + 1
    LD BC, 11
    LD (HL), 0
    LDIR
    XOR A
    LD (TENT_CNT), A
    LD (ADJ_ERR), A

    LD B, 6
    LD C, 0                 ; y = 0..5
.ev_y:
    PUSH BC
    LD B, 6
    LD E, 0                 ; x = 0..5
.ev_x:
    PUSH BC
    PUSH DE
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD L, A
    LD H, 0
    LD DE, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 1                    ; Tent?
    JR NZ, .ev_nx
    LD HL, TENT_CNT
    INC (HL)
    ; Increment ROW_NOW[C] and COL_NOW[E]
    POP DE
    PUSH DE
    LD L, C
    LD H, 0
    LD BC, ROW_NOW
    ADD HL, BC
    INC (HL)
    LD L, E
    LD H, 0
    LD BC, COL_NOW
    ADD HL, BC
    INC (HL)
    ; Check 8-neighbor tent collision!
    CALL CHECK_TENT_ADJ_EC
    OR A
    JR Z, .ev_nx
    LD A, 1
    LD (ADJ_ERR), A
.ev_nx:
    POP DE
    INC E
    POP BC
    DJNZ .ev_x
    POP BC
    INC C
    DJNZ .ev_y

    ; Check all 6 row clues & 6 col clues match!
    LD A, 1
    LD (CLUE_OK), A
    LD B, 12
    LD HL, ROW_CLUE
    LD DE, ROW_NOW
.cc_l:
    LD A, (DE)
    CP (HL)
    JR Z, .cc_n
    XOR A
    LD (CLUE_OK), A
.cc_n:
    INC HL
    INC DE
    DJNZ .cc_l

    LD A, (ADJ_ERR)
    OR A
    JR Z, .ck_win
    LD A, 1                 ; "TENTS CANNOT TOUCH EACH OTHER (EVEN DIAGONALLY)!"
    CALL SET_MSG_A
    JP RENDER_BOARD
.ck_win:
    LD A, (CLUE_OK)
    OR A
    JR Z, .not_yet
    LD A, (TENT_CNT)
    LD HL, TREE_CNT
    CP (HL)
    JR NZ, .not_yet
    ; Also verify every tree has an adjacent tent!
    CALL CHECK_ALL_TREES_HAVE_TENT
    OR A
    JR Z, .not_yet
    LD A, 1
    LD (T_STATE), A
    LD A, 2                 ; "CAMP COMPLETE!! ALL TENTS MATCHED! [Z]:NEXT [R]:RETRY!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JP RENDER_BOARD
.not_yet:
    LD A, 0
    CALL SET_MSG_A
    JP RENDER_BOARD

; Check if any 8-neighbor of (E=x, C=y) is also a Tent (1) -> returns A=1 if touching!
CHECK_TENT_ADJ_EC:
    ; Check (x+1,y), (x-1,y+1), (x,y+1), (x+1,y+1)
    LD A, E
    CP 5
    JR NC, .ca_d
    LD A, C
    CALL MUL6_A
    ADD A, E
    INC A
    CALL IS_TENT_A
    OR A
    RET NZ
.ca_d:
    LD A, C
    CP 5
    JR NC, .ca_ok
    LD A, E
    OR A
    JR Z, .ca_dc
    LD A, C
    INC A
    CALL MUL6_A
    ADD A, E
    DEC A
    CALL IS_TENT_A
    OR A
    RET NZ
.ca_dc:
    LD A, C
    INC A
    CALL MUL6_A
    ADD A, E
    CALL IS_TENT_A
    OR A
    RET NZ
    LD A, E
    CP 5
    JR NC, .ca_ok
    LD A, C
    INC A
    CALL MUL6_A
    ADD A, E
    INC A
    CALL IS_TENT_A
    OR A
    RET NZ
.ca_ok:
    XOR A
    RET

CHECK_ALL_TREES_HAVE_TENT:
    LD B, 6
    LD C, 0
.ct_y:
    PUSH BC
    LD B, 6
    LD E, 0
.ct_x:
    PUSH BC
    PUSH DE
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD L, A
    LD H, 0
    LD DE, BOARD
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR NZ, .ct_nx
    POP DE
    PUSH DE
    ; Check 4 ortho neighbors for Tent (1)
    LD A, E
    OR A
    JR Z, .t_r
    LD A, C
    CALL MUL6_A
    ADD A, E
    DEC A
    CALL IS_TENT_A
    OR A
    JR NZ, .ct_nx
.t_r:
    LD A, E
    CP 5
    JR NC, .t_u
    LD A, C
    CALL MUL6_A
    ADD A, E
    INC A
    CALL IS_TENT_A
    OR A
    JR NZ, .ct_nx
.t_u:
    LD A, C
    OR A
    JR Z, .t_d
    LD A, C
    DEC A
    CALL MUL6_A
    ADD A, E
    CALL IS_TENT_A
    OR A
    JR NZ, .ct_nx
.t_d:
    LD A, C
    CP 5
    JR NC, .ct_fail
    LD A, C
    INC A
    CALL MUL6_A
    ADD A, E
    CALL IS_TENT_A
    OR A
    JR Z, .ct_fail
.ct_nx:
    POP DE
    INC E
    POP BC
    DJNZ .ct_x
    POP BC
    INC C
    DJNZ .ct_y
    LD A, 1
    RET
.ct_fail:
    POP DE
    POP BC
    POP BC
    XOR A
    RET

IS_TENT_A:
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, BOARD
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 1
    LD A, 1
    RET Z
    XOR A
    RET

MUL6_A:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    RET

; Render 6x6 16x16px grid at cols 10..21, rows 2..13 + Col Clues (row 1) + Row Clues (col 9)!
RENDER_BOARD:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Col Clues on row 1, cols 10, 12, 14, 16, 18, 20
    LD B, 6
    LD C, 0
.rc_l:
    LD E, C
    LD D, 0
    LD HL, COL_CLUE
    ADD HL, DE
    LD A, (HL)
    LD HL, COL_NOW
    ADD HL, DE
    CP (HL)
    JR Z, .rc_g
    ADD A, 14               ; White clue digit (14..18)
    JR .rc_w
.rc_g:
    ADD A, 19               ; Green satisfied clue digit (19..23)!
.rc_w:
    LD E, C
    SLA E
    LD D, 0
    LD HL, RAM_PNT + 1*32 + 10
    ADD HL, DE
    LD (HL), A
    INC C
    DJNZ .rc_l

    ; Row Clues on col 9, rows 2, 4, 6, 8, 10, 12
    LD B, 6
    LD C, 0
.rr_l:
    LD E, C
    LD D, 0
    LD HL, ROW_CLUE
    ADD HL, DE
    LD A, (HL)
    LD HL, ROW_NOW
    ADD HL, DE
    CP (HL)
    JR Z, .rr_g
    ADD A, 14
    JR .rr_w
.rr_g:
    ADD A, 19
.rr_w:
    PUSH AF
    LD A, C
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 9
    ADD HL, DE
    POP AF
    LD (HL), A
    INC C
    DJNZ .rr_l

    ; 6x6 Grid Cells
    LD B, 6
    LD C, 0
.rb_y:
    PUSH BC
    LD B, 6
    LD E, 0
.rb_x:
    PUSH BC
    PUSH DE
    LD A, C
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    ADD A, A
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
    CALL MUL6_A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .dr_e
    CP 1
    JR Z, .dr_tn
    CP 2
    JR Z, .dr_tr
    ; Grass Mark (3)
    LD (IX+0), 13
    LD (IX+1), 2
    LD (IX+32), 3
    LD (IX+33), 4
    JR .rb_nx
.dr_e:
    LD (IX+0), 1
    LD (IX+1), 2
    LD (IX+32), 3
    LD (IX+33), 4
    JR .rb_nx
.dr_tr:
    LD (IX+0), 5
    LD (IX+1), 6
    LD (IX+32), 7
    LD (IX+33), 8
    JR .rb_nx
.dr_tn:
    LD (IX+0), 9
    LD (IX+1), 10
    LD (IX+32), 11
    LD (IX+33), 12
.rb_nx:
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

TENTS_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .tu_s
    JP INIT_STAGE
.tu_s:
    LD A, (T_STATE)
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
    CALL GET_CUR_HL
    LD A, (HL)
    CP 2
    RET Z                   ; Tree!
    CP 1
    JR Z, .clr_t
    LD (HL), 1
    JR .re
.clr_t:
    LD (HL), 0
.re:
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2
    CALL PLAY_SFX
    JP EVAL_AND_RENDER

.ck_mk:
    LD A, (K_MARK)
    LD HL, OLD_MARK
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_HL
    LD A, (HL)
    CP 2
    RET Z
    CP 3
    JR Z, .clr_t
    LD (HL), 3
    JR .re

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
    LD A, (T_STATE)
    OR A
    JR NZ, .off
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
    LD (IY+3), 11           ; Bright Yellow Cursor!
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
    JP NZ, TN_R17
    BIT 1, (HL)
    JP NZ, TN_R18
    BIT 2, (HL)
    JP NZ, TN_R20L
    BIT 3, (HL)
    JP NZ, TN_R20R
    RET
TN_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (TENT_CNT)
    LD HL, LINE_STR + 14
    CALL FMT2_A_HL
    LD A, (TREE_CNT)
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
TN_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ADJ_ERR)
    OR A
    JR Z, .r18_o
    LD A, 'E'
    LD (LINE_STR + 10), A
    LD A, 'R'
    LD (LINE_STR + 11), A
    LD A, 'R'
    LD (LINE_STR + 12), A
.r18_o:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
TN_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
TN_R20R:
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

STR_R17_STATIC: DB "TENTS   STG:1/3 TENTS:00/00                             ", 0
STR_R18_STATIC: DB "FIELD : ADJACENT:OK  [6X6 TENTS]                        ", 0
TPL_R17_DYN:    DB "STG:1/3 TENTS:00/00             ", 0
TPL_R18_DYN:    DB "ADJACENT:OK  [6X6 TENTS]        ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:TENT  [X]:GRASS  [R]:RESET STAGE       ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PLACE A TENT [Z] NEXT TO EACH TREE! NO TOUCHING TENTS!  ", 0
M_1:            DB "TENTS CANNOT TOUCH EACH OTHER (NOT EVEN DIAGONALLY)!!   ", 0
M_2:            DB "CAMP COMPLETE!! ALL TENTS MATCHED!! [Z]:NEXT [R]:RETRY  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle1_assets/tn_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle1_assets/tn_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle1_assets/tn_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle1_assets/tn_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle1_assets/tn_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle1_assets/tn_levels.bin"
"""


def build_tents():
    src = make_tents_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_tents.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_tents.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_tents.rom (TENTS 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_tents()
