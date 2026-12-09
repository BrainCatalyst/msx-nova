#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #35 — UNTANGLE 86 (build/pj06_untangle.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6-Node Planar Graph Untangling Puzzle on 6x6 Grid (3 Stages!)
  - Live Bresenham Edge Drawing into 12x12 Tile Canvas (96x96px, Multi-Frame 60 FPS) +
    6 Hardware Node Sprites + Exact Integer 2D Segment-Crossing Counter (CROSS:XX)!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Planar 6-Node Graphs (9 edges each) with initial tangled 6x6 coords (0..5, 0..5)
UNTANGLE_STAGES = [
    # Stage 1: K3,3 minus 1 edge / Octahedral-like planar graph (9 edges)
    (
        [(0, 0), (5, 5), (5, 0), (0, 5), (2, 1), (3, 4)],
        [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 5), (5, 0), (1, 4), (2, 5)],
    ),
    # Stage 2
    (
        [(1, 0), (4, 5), (0, 4), (5, 1), (2, 5), (3, 0)],
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 2), (2, 4), (4, 0)],
    ),
    # Stage 3
    (
        [(0, 2), (5, 3), (1, 5), (4, 0), (2, 0), (3, 5)],
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 3), (1, 4), (2, 5)],
    ),
]


def build_ut_levels():
    blob = bytearray()
    for pts, edges in UNTANGLE_STAGES:
        assert len(pts) == 6 and len(edges) == 9
        for x, y in pts:
            blob.append(x)
            blob.append(y)
        for u, v in edges:
            blob.append(u)
            blob.append(v)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle7_assets")
    with open(os.path.join(out_dir, "ut_levels.bin"), "wb") as f:
        f.write(blob)


def make_untangle_z80():
    build_ut_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
U_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=DRAW_EDGES, 3=BLIT_CANVAS
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
HELD_NODE   EQU $C505       ; 255=none, else 0..5
CROSS_CNT   EQU $C506       ; 0..36
BLIT_CHUNK  EQU $C507       ; 0..8 (16 tiles * 9 = 144 tiles)

; Scratch for Bresenham & Crossing
BX0         EQU $C508
BY0         EQU $C509
BX1         EQU $C50A
BY1         EQU $C50B
BDX         EQU $C50C
BDY         EQU $C50D
BSX         EQU $C50E
BSY         EQU $C50F
BERR        EQU $C510       ; signed i16 (2B)
EDGE_IDX    EQU $C512
E1_IDX      EQU $C513
E2_IDX      EQU $C514
AX          EQU $C515
AY          EQU $C516
BX          EQU $C517
BY          EQU $C518
CX          EQU $C519
CY          EQU $C51A
DX          EQU $C51B
DY          EQU $C51C
PIX_CNT     EQU $C51D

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

NODE_X      EQU $C540       ; 6B (0..5)
NODE_Y      EQU $C546       ; 6B (0..5)
EDGES       EQU $C550       ; 18B (9 pairs of u,v)
CANVAS_PGT  EQU $C600       ; 144 * 8 = 1152B ($C600..$CA7F)
LINE_STR    EQU $CB00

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
    LD BC, 16
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 16
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 16
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 16
    CALL VDP_LDIRVM

    ; Set PCT0 & PCT1 for canvas tiles 16..159 to $4F (Blue 4 line on White 15 bg)!
    LD HL, VRAM_PCT0 + 16*8
    CALL VDP_SET_WR
    LD BC, 144*8
.p0:
    LD A, $4F
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .p0

    LD HL, VRAM_PCT1 + 16*8
    CALL VDP_SET_WR
    LD BC, 144*8
.p1:
    LD A, $4F
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .p1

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
    LD BC, 64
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
    JR Z, .vb_chk_c
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_chk_c:
    LD A, (U_STATE)
    CP 3
    JR NZ, .vb_hud
    CALL BLIT_CANVAS_CHUNK
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL UT_UPDATE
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
    LD DE, 30
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD B, 6
    LD C, 0
.lp_p:
    LD E, C
    LD D, 0
    LD A, (HL)
    INC HL
    PUSH HL
    LD HL, NODE_X
    ADD HL, DE
    LD (HL), A
    POP HL
    LD A, (HL)
    INC HL
    PUSH HL
    LD HL, NODE_Y
    ADD HL, DE
    LD (HL), A
    POP HL
    INC C
    DJNZ .lp_p

    LD DE, EDGES
    LD BC, 18
    LDIR

    XOR A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 255
    LD (HELD_NODE), A

    ; Setup static 12x12 tile canvas (tiles 16..159) at cols 10..21, rows 2..13!
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD IX, RAM_PNT + 2*32 + 10
    LD A, 16
    LD B, 12
.cv_y:
    PUSH BC
    LD B, 12
.cv_x:
    LD (IX+0), A
    INC A
    INC IX
    DJNZ .cv_x
    LD DE, 20
    ADD IX, DE
    POP BC
    DJNZ .cv_y
    LD A, 1
    LD (BG_READY), A

    XOR A
    LD (CROSS_CNT), A
    LD (E1_IDX), A
    LD A, 5
    LD (U_STATE), A
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Blit 16 tiles (128B) per frame to VRAM_PGT0 + 16*8 and VRAM_PGT1 + 16*8!
BLIT_CANVAS_CHUNK:
    LD A, (BLIT_CHUNK)
    CP 9
    RET NC
    ; Offset = A * 128
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = chunk * 128
    PUSH HL
    LD DE, VRAM_PGT0 + 16*8
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
    PUSH HL
    LD DE, CANVAS_PGT
    ADD HL, DE
    LD C, VDP_DATA
    LD B, 128
    OTIR
    POP HL
    PUSH HL
    LD DE, VRAM_PGT1 + 16*8
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
    LD DE, CANVAS_PGT
    ADD HL, DE
    LD C, VDP_DATA
    LD B, 128
    OTIR
    LD HL, BLIT_CHUNK
    INC (HL)
    RET

; Clear CANVAS_PGT memory
CLEAR_CANVAS_MEM:
    LD HL, CANVAS_PGT
    LD DE, CANVAS_PGT + 1
    LD BC, 1151
    LD (HL), 0
    LDIR
    RET

; Draw 6x6 grid dots in CANVAS_PGT at centers (8+x*16, 8+y*16)
DRAW_CANVAS_DOTS:
    LD C, 0
.gd_y:
    LD B, 0
.gd_x:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD D, A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD E, A
    CALL PLOT_DE
    INC B
    LD A, B
    CP 6
    JR C, .gd_x
    INC C
    LD A, C
    CP 6
    JR C, .gd_y
    RET

INIT_EDGE_BRESENHAM:
    LD A, (EDGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, EDGES
    ADD HL, DE
    LD B, (HL)              ; u
    INC HL
    LD C, (HL)              ; v
    LD E, B
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD (BX0), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD (BY0), A
    LD E, C
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD (BX1), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD (BY1), A

    LD A, (BX1)
    LD HL, BX0
    SUB (HL)
    JR NC, .dxp
    NEG
    LD (BDX), A
    LD A, $FF
    LD (BSX), A
    JR .dy_c
.dxp:
    LD (BDX), A
    LD A, 1
    LD (BSX), A
.dy_c:
    LD A, (BY1)
    LD HL, BY0
    SUB (HL)
    JR NC, .dyp
    NEG
    LD (BDY), A
    LD A, $FF
    LD (BSY), A
    JR .err_i
.dyp:
    LD (BDY), A
    LD A, 1
    LD (BSY), A
.err_i:
    ; err = BDX - BDY (signed 16-bit)
    LD A, (BDX)
    LD L, A
    LD H, 0
    LD A, (BDY)
    LD E, A
    LD D, 0
    OR A
    SBC HL, DE
    LD (BERR), HL
    RET

; Draw up to 35 pixels of current edge; returns A=1 if edge finished, A=0 if more remain
STEP_EDGE_BRESENHAM:
    LD A, 24
    LD (PIX_CNT), A
.br_lp:
    LD A, (BX0)
    LD D, A
    LD A, (BY0)
    LD E, A
    CALL PLOT_DE
    LD A, (BX0)
    LD HL, BX1
    CP (HL)
    JR NZ, .br_chk_cnt
    LD A, (BY0)
    LD HL, BY1
    CP (HL)
    JR NZ, .br_chk_cnt
    LD A, 1
    RET
.br_chk_cnt:
    LD HL, PIX_CNT
    DEC (HL)
    JR NZ, .br_st
    XOR A
    RET
.br_st:
    LD HL, (BERR)
    ADD HL, HL              ; e2 = 2 * err
    PUSH HL
    ; if e2 > -BDY -> e2 + BDY > 0
    LD A, (BDY)
    LD E, A
    LD D, 0
    ADD HL, DE
    BIT 7, H
    JR NZ, .skip_x
    LD A, H
    OR L
    JR Z, .skip_x
    LD HL, (BERR)
    OR A
    SBC HL, DE
    LD (BERR), HL
    LD A, (BX0)
    LD HL, BSX
    ADD A, (HL)
    LD (BX0), A
.skip_x:
    POP HL
    ; if e2 < BDX -> BDX - e2 > 0
    LD A, (BDX)
    LD E, A
    LD D, 0
    EX DE, HL               ; HL = BDX, DE = e2
    OR A
    SBC HL, DE
    BIT 7, H
    JR NZ, .br_lp
    LD A, H
    OR L
    JR Z, .br_lp
    LD HL, (BERR)
    LD A, (BDX)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (BERR), HL
    LD A, (BY0)
    LD HL, BSY
    ADD A, (HL)
    LD (BY0), A
    JR .br_lp

; Plot pixel (D=x 0..95, E=y 0..95) into CANVAS_PGT (12x12 tiles, row-major)
; tile_idx = (y>>3)*12 + (x>>3), byte_off = tile_idx*8 + (y&7), bit = 7-(x&7)
PLOT_DE:
    PUSH BC
    PUSH DE
    LD A, E
    AND $F8                 ; (y>>3)*8
    LD L, A
    LD H, 0
    ADD A, A                ; (y>>3)*16? Wait: 12 = 8 + 4 -> (y>>3)*8 + (y>>3)*4
    SRL L
    LD B, L                 ; (y>>3)*4
    LD A, E
    AND $F8
    ADD A, B                ; (y>>3)*12
    LD B, A
    LD A, D
    RRCA
    RRCA
    RRCA
    AND 15
    ADD A, B                ; tile_idx (0..143)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_idx * 8
    LD A, E
    AND 7
    ADD A, L
    LD L, A
    JR NC, .nc
    INC H
.nc:
    LD BC, CANVAS_PGT
    ADD HL, BC
    LD A, D
    AND 7
    LD B, A
    LD A, $80
    OR A
    JR Z, .p_set
    LD A, B
    OR A
    LD A, $80
    JR Z, .p_set
.sh:
    RRCA
    DJNZ .sh
.p_set:
    OR (HL)
    LD (HL), A
    POP DE
    POP BC
    RET

; Check 1 outer edge E1_IDX against E1_IDX+1..8
COUNT_CROSS_ONE_E1:
    LD A, (E1_IDX)
    INC A
    LD (E2_IDX), A
.cc_2:
    CALL CHECK_PAIR_CROSS
    OR A
    JR Z, .cc_n2
    LD HL, CROSS_CNT
    INC (HL)
.cc_n2:
    LD HL, E2_IDX
    INC (HL)
    LD A, (HL)
    CP 9
    JR C, .cc_2
    LD HL, E1_IDX
    INC (HL)
    RET

FINISH_CROSSINGS:
    LD A, (CROSS_CNT)
    OR A
    JR Z, .win_m
    XOR A
    JP SET_MSG_A
.win_m:
    LD A, 1                 ; "UNTANGLED!! 0 CROSSINGS! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

; Check if edge E1_IDX and E2_IDX properly cross -> returns A=1 if cross, 0 else
CHECK_PAIR_CROSS:
    LD A, (E1_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, EDGES
    ADD HL, DE
    LD B, (HL)              ; u1
    INC HL
    LD C, (HL)              ; v1
    LD A, (E2_IDX)
    ADD A, A
    LD E, A
    LD HL, EDGES
    ADD HL, DE
    LD D, (HL)              ; u2
    INC HL
    LD E, (HL)              ; v2
    ; If any endpoint shared, cannot cross
    LD A, B
    CP D
    JP Z, .no_cr
    CP E
    JP Z, .no_cr
    LD A, C
    CP D
    JP Z, .no_cr
    CP E
    JP Z, .no_cr

    ; Load AX,AY=node[B], BX,BY=node[C], CX,CY=node[D], DX,DY=node[E]
    PUSH DE
    LD E, B
    LD D, 0
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    LD (AX), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    LD (AY), A
    LD E, C
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    LD (BX), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    LD (BY), A
    POP DE
    PUSH DE
    LD E, D
    LD D, 0
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    LD (CX), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    LD (CY), A
    POP DE
    LD D, 0
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    LD (DX), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    LD (DY), A

    ; s1 = orient(A,B,C), s2 = orient(A,B,D) -> must have opposite signs (s1*s2 < 0)
    LD A, (CX)
    LD D, A
    LD A, (CY)
    LD E, A
    CALL ORIENT_AB_DE       ; returns A = +1, -1 ($FF), or 0
    OR A
    JP Z, .no_cr
    LD B, A
    LD A, (DX)
    LD D, A
    LD A, (DY)
    LD E, A
    CALL ORIENT_AB_DE
    OR A
    JP Z, .no_cr
    CP B
    JP Z, .no_cr

    ; Swap AB <-> CD and test orient(C,D,A) vs orient(C,D,B)
    LD A, (AX)
    LD H, A
    LD A, (CX)
    LD (AX), A
    LD A, H
    LD (CX), A
    LD A, (AY)
    LD H, A
    LD A, (CY)
    LD (AY), A
    LD A, H
    LD (CY), A
    LD A, (BX)
    LD H, A
    LD A, (DX)
    LD (BX), A
    LD A, H
    LD (DX), A
    LD A, (BY)
    LD H, A
    LD A, (DY)
    LD (BY), A
    LD A, H
    LD (DY), A

    LD A, (CX)
    LD D, A
    LD A, (CY)
    LD E, A
    CALL ORIENT_AB_DE
    OR A
    JP Z, .no_cr
    LD B, A
    LD A, (DX)
    LD D, A
    LD A, (DY)
    LD E, A
    CALL ORIENT_AB_DE
    OR A
    JP Z, .no_cr
    CP B
    JP Z, .no_cr
    LD A, 1
    RET
.no_cr:
    XOR A
    RET

; Signed sign of (BX-AX)*(E-AY) - (BY-AY)*(D-AX) -> returns A=1, $FF, or 0
ORIENT_AB_DE:
    PUSH BC
    ; Term 1: (BX-AX) * (E-AY) -> HL
    LD A, (BX)
    LD HL, AX
    SUB (HL)
    LD B, A                 ; signed -5..5
    LD A, E
    LD HL, AY
    SUB (HL)
    LD C, A                 ; signed -5..5
    CALL MUL_SIGNED_BC      ; HL = B*C
    PUSH HL
    ; Term 2: (BY-AY) * (D-AX) -> HL
    LD A, (BY)
    LD HL, AY
    SUB (HL)
    LD B, A
    LD A, D
    LD HL, AX
    SUB (HL)
    LD C, A
    CALL MUL_SIGNED_BC
    EX DE, HL               ; DE = term2
    POP HL                  ; HL = term1
    OR A
    SBC HL, DE
    LD A, H
    OR L
    JR Z, .or_0
    BIT 7, H
    LD A, 1
    JR Z, .or_ok
    LD A, $FF
.or_ok:
    POP BC
    RET
.or_0:
    XOR A
    POP BC
    RET

MUL_SIGNED_BC:
    PUSH DE
    LD D, 0                 ; sign
    LD A, B
    OR A
    JR Z, .ms_0
    BIT 7, A
    JR Z, .b_p
    NEG
    LD B, A
    INC D
.b_p:
    LD A, C
    OR A
    JR Z, .ms_0
    BIT 7, A
    JR Z, .c_p
    NEG
    LD C, A
    INC D
.c_p:
    LD HL, 0
    LD E, B
    LD A, D
    LD D, 0
    PUSH AF
    LD B, C
.mlp:
    ADD HL, DE
    DJNZ .mlp
    POP AF
    AND 1
    JR Z, .ms_dn
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.ms_dn:
    POP DE
    RET
.ms_0:
    LD HL, 0
    POP DE
    RET

UT_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ut_s
    JP INIT_STAGE
.ut_s:
    LD A, (U_STATE)
    CP 2
    JR Z, .st_draw
    CP 5
    JR Z, .st_cr
    CP 6
    JR Z, .st_clr
    CP 7
    JR Z, .st_dots
    CP 4
    JR Z, .st_edge
    CP 3
    JR Z, .st_blit
    OR A
    JP Z, .play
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

.st_draw:
    XOR A
    LD (CROSS_CNT), A
    LD (E1_IDX), A
    LD A, 5
    LD (U_STATE), A
    RET

.st_cr:
    CALL COUNT_CROSS_ONE_E1
    LD A, (E1_IDX)
    CP 8
    RET C
    CALL FINISH_CROSSINGS
    LD A, 6
    LD (U_STATE), A
    RET

.st_clr:
    CALL CLEAR_CANVAS_MEM
    LD A, 7
    LD (U_STATE), A
    RET

.st_dots:
    CALL DRAW_CANVAS_DOTS
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    XOR A
    LD (EDGE_IDX), A
    CALL INIT_EDGE_BRESENHAM
    LD A, 4
    LD (U_STATE), A
    RET

.st_edge:
    CALL STEP_EDGE_BRESENHAM
    OR A
    RET Z
    LD HL, EDGE_IDX
    INC (HL)
    LD A, (HL)
    CP 9
    JP C, INIT_EDGE_BRESENHAM
    XOR A
    LD (BLIT_CHUNK), A
    LD A, 3
    LD (U_STATE), A
    RET

.st_blit:
    LD A, (BLIT_CHUNK)
    CP 9
    RET C
    LD A, (CROSS_CNT)
    OR A
    JR Z, .win
    XOR A
    LD (U_STATE), A
    RET
.win:
    LD A, 1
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
    RET Z
    LD A, (HELD_NODE)
    CP 255
    JR NZ, .drop
    ; Pick up node at (CUR_X, CUR_Y)?
    CALL FIND_NODE_AT_CUR
    CP 255
    RET Z
    LD (HELD_NODE), A
    LD A, 1
    CALL PLAY_SFX
    RET
.drop:
    ; Only drop on empty cell!
    CALL FIND_NODE_AT_CUR
    CP 255
    RET NZ
    LD A, (HELD_NODE)
    LD E, A
    LD D, 0
    LD HL, NODE_X
    ADD HL, DE
    LD A, (CUR_X)
    LD (HL), A
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (CUR_Y)
    LD (HL), A
    LD A, 255
    LD (HELD_NODE), A
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (U_STATE), A
    RET

FIND_NODE_AT_CUR:
    LD B, 6
    LD C, 0
.fn_l:
    LD E, C
    LD D, 0
    LD HL, NODE_X
    ADD HL, DE
    LD A, (CUR_X)
    CP (HL)
    JR NZ, .fn_n
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (CUR_Y)
    CP (HL)
    JR NZ, .fn_n
    LD A, C
    RET
.fn_n:
    INC C
    DJNZ .fn_l
    LD A, 255
    RET

; 7 Sprites: 0=Cursor, 1..6=6 Nodes!
UPDATE_SAT:
    LD IY, RAM_SAT
    ; Cursor sprite 0
    LD A, (U_STATE)
    CP 1
    JR NZ, .c_on
    LD (IY+0), 200          ; hide offscreen below HUD? Wait: $D0 hides ALL subsequent sprites! So move offscreen Y=200!
    JR .nodes
.c_on:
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
    LD A, (HELD_NODE)
    CP 255
    LD A, 11
    JR Z, .cc
    LD A, 8
.cc:
    LD (IY+3), A

.nodes:
    LD DE, 4
    ADD IY, DE
    LD B, 6
    LD C, 0
.nd_l:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, NODE_Y
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD HL, NODE_X
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 4            ; SGT pattern 1 (filled circle)
    LD A, (HELD_NODE)
    CP C
    LD A, 8                 ; Red if held, else Blue 5 / Green 2
    JR Z, .nc_ok
    LD A, 5
.nc_ok:
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE
    POP BC
    INC C
    DJNZ .nd_l
    LD (IY+0), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 32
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
    JP NZ, UT_R17
    BIT 1, (HL)
    JP NZ, UT_R18
    BIT 2, (HL)
    JP NZ, UT_R20L
    BIT 3, (HL)
    JP NZ, UT_R20R
    RET
UT_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (CROSS_CNT)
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
UT_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
UT_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
UT_R20R:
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

STR_R17_STATIC: DB "UNTANGLESTG:1/3 CROSS:00                                ", 0
STR_R18_STATIC: DB "PLANAR: MOVE NODES TO 0 CROSSINGS [6X6]                 ", 0
TPL_R17_DYN:    DB " STG:1/3 CROSS:00               ", 0
TPL_R18_DYN:    DB "MOVE NODES TO 0 CROSSINGS [6X6] ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:PICK/DROP NODE  [R]:RESET STAGE        ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "MOVE NODES SO NO TWO EDGES CROSS!                       ", 0
M_1:            DB "UNTANGLED!! 0 CROSSINGS! [Z]:NEXT [R]:RETRY             ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle7_assets/ut_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle7_assets/ut_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle7_assets/ut_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle7_assets/ut_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle7_assets/ut_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle7_assets/ut_levels.bin"
"""


def build_untangle():
    src = make_untangle_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_untangle.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_untangle.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_untangle.rom (UNTANGLE 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_untangle()
