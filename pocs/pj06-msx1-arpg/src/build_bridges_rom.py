#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #8 — BRIDGES 86 (build/pj06_bridges.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 7x7 Bridges / Hashiwokakero Logic Puzzle (3 Verified Stages!)
  - Islands (1..8, Cream/Green/Red), 1x/2x Horizontal & Vertical Bridges,
    [Z] on Island to Lock -> [ARROWS] to Cycle Bridge (0->1->2->0),
    No-Crossing Check, BFS All-Islands Connectivity Check & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 7x7 Bridges Stages: list of ((r1,c1), (r2,c2), count) edges
BRIDGES_STAGES = [
    # Stage 1 (8 islands)
    [
        ((0, 0), (0, 3), 2),
        ((0, 3), (0, 6), 1),
        ((0, 0), (3, 0), 1),
        ((0, 6), (2, 6), 2),
        ((3, 0), (3, 3), 2),
        ((0, 3), (3, 3), 1),
        ((3, 3), (6, 3), 1),
        ((2, 6), (6, 6), 1),
        ((6, 0), (6, 3), 2),
        ((6, 3), (6, 6), 2),
        ((3, 0), (6, 0), 1),
    ],
    # Stage 2 (9 islands)
    [
        ((0, 1), (0, 5), 2),
        ((0, 1), (2, 1), 1),
        ((0, 5), (2, 5), 2),
        ((2, 1), (2, 3), 2),
        ((2, 3), (2, 5), 1),
        ((2, 3), (4, 3), 2),
        ((4, 0), (4, 3), 1),
        ((4, 3), (4, 6), 2),
        ((4, 0), (6, 0), 2),
        ((4, 6), (6, 6), 1),
        ((6, 0), (6, 4), 1),
        ((6, 4), (6, 6), 2),
    ],
    # Stage 3 (10 islands)
    [
        ((0, 0), (0, 2), 1),
        ((0, 2), (0, 6), 2),
        ((0, 0), (4, 0), 2),
        ((0, 2), (2, 2), 1),
        ((2, 2), (2, 4), 2),
        ((2, 4), (2, 6), 1),
        ((0, 6), (2, 6), 1),
        ((2, 4), (5, 4), 2),
        ((4, 0), (4, 2), 1),
        ((4, 0), (6, 0), 1),
        ((4, 2), (6, 2), 2),
        ((6, 0), (6, 2), 1),
        ((6, 2), (6, 6), 2),
        ((2, 6), (6, 6), 1),
    ],
]


def build_br_levels():
    blob = bytearray()
    for edges in BRIDGES_STAGES:
        islands = {}
        h_used = set()
        v_used = set()
        adj = {}
        for (r1, c1), (r2, c2), cnt in edges:
            assert cnt in (1, 2)
            assert (r1 == r2) != (c1 == c2)
            if r1 > r2 or c1 > c2:
                r1, c1, r2, c2 = r2, c2, r1, c1
            islands[(r1, c1)] = islands.get((r1, c1), 0) + cnt
            islands[(r2, c2)] = islands.get((r2, c2), 0) + cnt
            adj.setdefault((r1, c1), []).append((r2, c2))
            adj.setdefault((r2, c2), []).append((r1, c1))
            if r1 == r2:
                for c in range(c1 + 1, c2):
                    assert (r1, c) not in v_used and (r1, c) not in islands
                    h_used.add((r1, c))
            else:
                for r in range(r1 + 1, r2):
                    assert (r, c1) not in h_used and (r, c1) not in islands
                    v_used.add((r, c1))
        # Verify all islands connected
        start = next(iter(islands))
        q = [start]
        vis = {start}
        while q:
            u = q.pop()
            for v in adj.get(u, []):
                if v not in vis:
                    vis.add(v)
                    q.append(v)
        assert len(vis) == len(islands), "Disconnected Bridges stage!"
        grid = [0] * 49
        for (r, c), deg in islands.items():
            assert 1 <= deg <= 8
            grid[r * 7 + c] = deg
        blob.extend(grid)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle2_assets")
    with open(os.path.join(out_dir, "br_levels.bin"), "wb") as f:
        f.write(blob)


def make_bridges_z80():
    build_br_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
B_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..6
CUR_Y       EQU $C504       ; 0..6
LOCKED      EQU $C505       ; 0=free, 1=island locked
ISL_CNT     EQU $C506       ; total islands
ISL_OK      EQU $C507       ; satisfied islands
CONN_OK     EQU $C508       ; 1 if all islands connected
DIR_DX      EQU $C509       ; signed -1/0/1
DIR_DY      EQU $C50A       ; signed -1/0/1
TGT_X       EQU $C50B
TGT_Y       EQU $C50C
Q_HEAD      EQU $C50D
Q_TAIL      EQU $C50E
TMP_A       EQU $C50F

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

ISLANDS     EQU $C540       ; 49B (0=sea, 1..8=island target)
H_BRIDGE    EQU $C580       ; 49B (0..2)
V_BRIDGE    EQU $C5C0       ; 49B (0..2)
DEG_NOW     EQU $C600       ; 49B
VISITED     EQU $C640       ; 49B
BFS_Q       EQU $C680       ; 50B
LINE_STR    EQU $C6C0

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
    LD BC, 896
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 896
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 896
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 896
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
    CALL BR_UPDATE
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
    LD DE, ISLANDS
    LD BC, 49
    LDIR

    LD HL, H_BRIDGE
    LD DE, H_BRIDGE + 1
    LD BC, 48
    LD (HL), 0
    LDIR
    LD HL, V_BRIDGE
    LD DE, V_BRIDGE + 1
    LD BC, 48
    LD (HL), 0
    LDIR

    ; Count ISL_CNT
    LD HL, ISLANDS
    LD B, 49
    LD C, 0
.ic_l:
    LD A, (HL)
    OR A
    JR Z, .ic_n
    INC C
.ic_n:
    INC HL
    DJNZ .ic_l
    LD A, C
    LD (ISL_CNT), A

    XOR A
    LD (B_STATE), A
    LD (LOCKED), A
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
    LD HL, DEG_NOW
    LD DE, DEG_NOW + 1
    LD BC, 48
    LD (HL), 0
    LDIR
    XOR A
    LD (ISL_OK), A
    LD (CONN_OK), A

    ; Compute DEG_NOW for each island by summing H_BRIDGE(L/R) & V_BRIDGE(U/D)
    LD B, 7
    LD C, 0                 ; y = 0..6
.dg_y:
    PUSH BC
    LD B, 7
    LD E, 0                 ; x = 0..6
.dg_x:
    PUSH BC
    LD A, C
    CALL MUL7_A
    ADD A, E
    LD (TMP_A), A
    CALL GET_ISL_A
    OR A
    JR Z, .dg_nx
    LD B, 0                 ; sum = 0
    ; Left
    LD A, E
    OR A
    JR Z, .dg_r
    LD A, (TMP_A)
    DEC A
    CALL GET_HB_A
    ADD A, B
    LD B, A
.dg_r:
    LD A, E
    CP 6
    JR NC, .dg_u
    LD A, (TMP_A)
    INC A
    CALL GET_HB_A
    ADD A, B
    LD B, A
.dg_u:
    LD A, C
    OR A
    JR Z, .dg_d
    LD A, (TMP_A)
    SUB 7
    CALL GET_VB_A
    ADD A, B
    LD B, A
.dg_d:
    LD A, C
    CP 6
    JR NC, .dg_sv
    LD A, (TMP_A)
    ADD A, 7
    CALL GET_VB_A
    ADD A, B
    LD B, A
.dg_sv:
    PUSH DE
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    LD HL, DEG_NOW
    ADD HL, DE
    LD (HL), B
    LD HL, ISLANDS
    ADD HL, DE
    LD A, (HL)
    CP B
    JR NZ, .dg_no
    LD HL, ISL_OK
    INC (HL)
.dg_no:
    POP DE
.dg_nx:
    INC E
    POP BC
    DEC B
    JP NZ, .dg_x
    POP BC
    INC C
    DEC B
    JP NZ, .dg_y

    ; BFS connectivity across islands + bridges!
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 48
    LD (HL), 0
    LDIR
    LD HL, ISLANDS
    LD B, 49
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
    LD A, 1
    LD (TMP_A), A           ; reached_islands = 1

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
    CALL ENQ_CONN_A
    JR .bfs_lp
.bfs_dn:
    LD A, (TMP_A)
    LD HL, ISL_CNT
    CP (HL)
    JR NZ, .ck_w
    LD A, 1
    LD (CONN_OK), A

.ck_w:
    LD A, (ISL_OK)
    LD HL, ISL_CNT
    CP (HL)
    JR NZ, .not_w
    LD A, (CONN_OK)
    OR A
    JR Z, .not_w
    LD A, 2                 ; "BRIDGES SOLVED!! ALL ISLANDS LINKED! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX
.not_w:
    XOR A
    JP SET_MSG_A

; Enqueue connected cells from cell A (walk across H_BRIDGE / V_BRIDGE)
ENQ_CONN_A:
    LD B, 0
.ec_d:
    CP 7
    JR C, .ec_o
    SUB 7
    INC B
    JR .ec_d
.ec_o:
    LD C, A                 ; C=x, B=y
    LD A, B
    CALL MUL7_A
    ADD A, C
    LD E, A                 ; E=idx
    ; Left
    LD A, C
    OR A
    JR Z, .ec_r
    LD A, E
    DEC A
    CALL GET_HB_A
    OR A
    JR Z, .ec_r
    LD A, E
    DEC A
    CALL TRY_ENQ_BR
.ec_r:
    LD A, C
    CP 6
    JR NC, .ec_u
    LD A, E
    INC A
    CALL GET_HB_A
    OR A
    JR Z, .ec_u
    LD A, E
    INC A
    CALL TRY_ENQ_BR
.ec_u:
    LD A, B
    OR A
    JR Z, .ec_dn
    LD A, E
    SUB 7
    CALL GET_VB_A
    OR A
    JR Z, .ec_dn
    LD A, E
    SUB 7
    CALL TRY_ENQ_BR
.ec_dn:
    LD A, B
    CP 6
    RET NC
    LD A, E
    ADD A, 7
    CALL GET_VB_A
    OR A
    RET Z
    LD A, E
    ADD A, 7
    JP TRY_ENQ_BR

TRY_ENQ_BR:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tb_ex
    LD (HL), 1
    LD HL, ISLANDS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .tb_q
    LD HL, TMP_A
    INC (HL)
.tb_q:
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
.tb_ex:
    POP DE
    POP BC
    RET

GET_ISL_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, ISLANDS
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET
GET_HB_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, H_BRIDGE
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET
GET_VB_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, V_BRIDGE
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

MUL7_A:
    PUSH DE
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB D
    POP DE
    RET

; Render 7x7 16x16px grid at cols 9..22, rows 1..14!
RENDER_BOARD:
    LD IX, RAM_PNT + 1*32 + 9
    LD DE, 0
    LD B, 7
.rb_y:
    PUSH BC
    LD B, 7
.rb_x:
    LD HL, ISLANDS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .not_isl
    ; Island 1..8 -> compare DEG_NOW vs ISLANDS
    LD C, A
    LD HL, DEG_NOW
    ADD HL, DE
    LD A, (HL)
    CP C
    JR Z, .isl_g
    JR NC, .isl_r
    LD A, C
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 5                ; Cream 5..36
    JR .wr4
.isl_g:
    LD A, C
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 37               ; Green 37..68
    JR .wr4
.isl_r:
    LD A, C
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 69               ; Red 69..100
.wr4:
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    JR .rb_nx

.not_isl:
    LD HL, H_BRIDGE
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ck_vb
    ; H-Bridge 1 or 2 -> tile 1 or 2 across all 4!
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    JR .rb_nx
.ck_vb:
    LD HL, V_BRIDGE
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .sea
    ADD A, 2                ; V-Bridge 3 or 4 across all 4!
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    JR .rb_nx
.sea:
    XOR A
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
.rb_nx:
    INC DE
    INC IX
    INC IX
    DEC B
    JP NZ, .rb_x
    PUSH DE
    LD DE, 50               ; 64 - 14 = 50!
    ADD IX, DE
    POP DE
    POP BC
    DEC B
    JP NZ, .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

BR_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .br_s
    JP INIT_STAGE
.br_s:
    LD A, (B_STATE)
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
    LD (B_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (ISL_OK)
    LD HL, ISL_CNT
    CP (HL)
    JR NZ, .rn_ok
    LD A, (CONN_OK)
    OR A
    JR Z, .rn_ok
    LD A, 1
    LD (B_STATE), A
    RET
.rn_ok:
    XOR A
    LD (B_STATE), A
    RET

.play:
    LD A, (LOCKED)
    OR A
    JR Z, .play_free
    JP .locked_mode
.play_free:

    ; Free cursor mode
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
    CP 6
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
    CP 6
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
    LD A, (CUR_Y)
    CALL MUL7_A
    LD HL, CUR_X
    ADD A, (HL)
    CALL GET_ISL_A
    OR A
    RET Z
    LD A, 1
    LD (LOCKED), A
    LD A, 1
    CALL PLAY_SFX
    RET

.locked_mode:
    ; [Z] or [X] unlocks
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR NZ, .unlock
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    JR NZ, .unlock
    ; Direction builds bridge!
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .lk_r
    LD A, $FF
    LD (DIR_DX), A
    XOR A
    LD (DIR_DY), A
    JR .try_br
.lk_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .lk_u
    LD A, 1
    LD (DIR_DX), A
    XOR A
    LD (DIR_DY), A
    JR .try_br
.lk_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .lk_d
    XOR A
    LD (DIR_DX), A
    LD A, $FF
    LD (DIR_DY), A
    JR .try_br
.lk_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    XOR A
    LD (DIR_DX), A
    LD A, 1
    LD (DIR_DY), A
.try_br:
    XOR A
    LD (LOCKED), A
    CALL BUILD_BRIDGE_DIR
    OR A
    RET Z
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (B_STATE), A
    RET
.unlock:
    XOR A
    LD (LOCKED), A
    RET

; Scan from (CUR_X, CUR_Y) in direction (DIR_DX, DIR_DY) to find target island.
; Returns A=1 if bridge cycled, A=0 if blocked.
BUILD_BRIDGE_DIR:
    LD A, (CUR_X)
    LD (TGT_X), A
    LD A, (CUR_Y)
    LD (TGT_Y), A
    LD C, 0                 ; step count
.scan:
    LD A, (DIR_DX)
    LD HL, TGT_X
    ADD A, (HL)
    CP 7
    JR NC, .fail
    LD (HL), A
    LD A, (DIR_DY)
    LD HL, TGT_Y
    ADD A, (HL)
    CP 7
    JR NC, .fail
    LD (HL), A
    INC C
    LD A, (TGT_Y)
    CALL MUL7_A
    LD HL, TGT_X
    ADD A, (HL)
    LD B, A
    CALL GET_ISL_A
    OR A
    JR NZ, .found_isl
    ; Sea cell: ensure no perpendicular bridge crosses it!
    LD A, (DIR_DX)
    OR A
    JR Z, .chk_perp_h
    LD A, B
    CALL GET_VB_A
    OR A
    JR NZ, .cross_err
    JR .scan
.chk_perp_h:
    LD A, B
    CALL GET_HB_A
    OR A
    JR NZ, .cross_err
    JR .scan

.cross_err:
    LD A, 1                 ; "CANNOT CROSS ANOTHER BRIDGE!"
    CALL SET_MSG_A
.fail:
    XOR A
    RET

.found_isl:
    LD A, C
    CP 2
    JR C, .fail             ; adjacent islands have 0 sea cells between (rare/invalid)
    ; Cycle bridge value along sea cells from CUR -> TGT (C-1 cells)
    LD A, (CUR_X)
    LD (TGT_X), A
    LD A, (CUR_Y)
    LD (TGT_Y), A
    DEC C                   ; C = number of sea cells
    PUSH BC
    ; Read current value at first sea cell
    LD A, (DIR_DX)
    LD HL, TGT_X
    ADD A, (HL)
    LD (HL), A
    LD A, (DIR_DY)
    LD HL, TGT_Y
    ADD A, (HL)
    LD (HL), A
    LD A, (TGT_Y)
    CALL MUL7_A
    LD HL, TGT_X
    ADD A, (HL)
    LD B, A
    LD A, (DIR_DX)
    OR A
    JR Z, .rd_v
    LD A, B
    CALL GET_HB_A
    JR .nx_v
.rd_v:
    LD A, B
    CALL GET_VB_A
.nx_v:
    INC A
    CP 3
    JR C, .sv_v
    XOR A
.sv_v:
    LD D, A                 ; D = new bridge count (0, 1, 2)
    POP BC
    ; Reset TGT to CUR and write D to all C sea cells
    LD A, (CUR_X)
    LD (TGT_X), A
    LD A, (CUR_Y)
    LD (TGT_Y), A
.wr_lp:
    LD A, (DIR_DX)
    LD HL, TGT_X
    ADD A, (HL)
    LD (HL), A
    LD A, (DIR_DY)
    LD HL, TGT_Y
    ADD A, (HL)
    LD (HL), A
    LD A, (TGT_Y)
    CALL MUL7_A
    LD HL, TGT_X
    ADD A, (HL)
    LD E, A
    LD A, (DIR_DX)
    OR A
    JR Z, .wr_v
    PUSH DE
    LD A, D
    LD D, 0
    LD HL, H_BRIDGE
    ADD HL, DE
    LD (HL), A
    POP DE
    JR .wr_nx
.wr_v:
    PUSH DE
    LD A, D
    LD D, 0
    LD HL, V_BRIDGE
    ADD HL, DE
    LD (HL), A
    POP DE
.wr_nx:
    DEC C
    JR NZ, .wr_lp
    LD A, 1
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (B_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD A, (LOCKED)
    OR A
    LD A, 11                ; Yellow when free
    JR Z, .sc
    LD A, 8                 ; Bright Red when locked onto island!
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
    JP NZ, BR_R17
    BIT 1, (HL)
    JP NZ, BR_R18
    BIT 2, (HL)
    JP NZ, BR_R20L
    BIT 3, (HL)
    JP NZ, BR_R20R
    RET
BR_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (ISL_OK)
    LD HL, LINE_STR + 16
    CALL FMT2_A_HL
    LD A, (ISL_CNT)
    LD HL, LINE_STR + 19
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
BR_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (CONN_OK)
    OR A
    JR Z, .r18_n
    LD A, 'O'
    LD (LINE_STR + 8), A
    LD A, 'K'
    LD (LINE_STR + 9), A
    LD A, ' '
    LD (LINE_STR + 10), A
.r18_n:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
BR_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
BR_R20R:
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

STR_R17_STATIC: DB "BRIDGES STG:1/3 ISLANDS:00/00                           ", 0
STR_R18_STATIC: DB "HASHI : NETWORK:NO   [7X7]                              ", 0
TPL_R17_DYN:    DB "STG:1/3 ISLANDS:00/00           ", 0
TPL_R18_DYN:    DB "NETWORK:NO   [7X7 HASHI]        ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:LOCK+DIR BRIDGE  [X]:CANCEL  [R]:RESET ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PRESS [Z] ON ISLAND, THEN [ARROW] TO LINK 1 OR 2 BRIDGES", 0
M_1:            DB "BLOCKED!! BRIDGES CANNOT CROSS OTHER BRIDGES OR ISLANDS!", 0
M_2:            DB "BRIDGES SOLVED!! ALL ISLANDS LINKED! [Z]:NEXT [R]:RETRY ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle2_assets/br_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle2_assets/br_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle2_assets/br_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle2_assets/br_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle2_assets/br_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle2_assets/br_levels.bin"
"""


def build_bridges():
    src = make_bridges_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_bridges.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_bridges.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_bridges.rom (BRIDGES 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_bridges()
