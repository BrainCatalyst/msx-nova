#!/usr/bin/env python3
"""
PJ06 WAVE 4 #1 (NEW) — SLITHERLINK: NIKOLI LOOP LOGIC (build/pj06_nikoli_slitherlink.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, 60fps, 0 Color Clash, max_spr/line = 1):
  - Authentic Nikoli Signature Pencil Puzzle (NOT Picross / Nonogram / Sudoku!):
      * 5x5 Clue Grid (6x6 White Dot Lattice, 16x16 tiles = 128x128px on cols 1..16, rows 0..15)
      * Huge 16x16 dynamic numerals (0..3): White (open), Emerald (exact match), Crimson (exceeded!)
      * Real-time Z80 Single Closed Loop Validator (Vertex degree 0/2 + Graph walk connectivity!)
      * High-Density 4x8 Half-Width Font Sidebar (26 chars/line) & Bottom Console (60 chars/line)
      * 5 Loop-Verified Nikoli Puzzles (FIRST LOOP, STAIRCASE, S-CURVE, CROSSROAD, GRAND LOOP)!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 5 Authentic 5x5 Slitherlink Puzzles:
# Defined by (name12, inside_region_5x5, clue_mask_5x5)
# Where '#' = cell inside the single closed loop; 'X' in mask = show exact clue number!
PUZZLES_DEF = [
    ("01 FIRSTLOOP", [
        "###..",
        "####.",
        ".####",
        "..###",
        "..##.",
    ], [
        "X.X.X",
        ".X.X.",
        "X.X.X",
        ".X.X.",
        "X.X.X",
    ]),
    ("02 STAIRCASE", [
        "##...",
        "###..",
        ".###.",
        "..###",
        "...##",
    ], [
        "XX..X",
        "X.XX.",
        ".X.X.",
        ".XX.X",
        "X..XX",
    ]),
    ("03 SERPENT  ", [
        "#####",
        "....#",
        "#####",
        "#....",
        "#####",
    ], [
        "X.X.X",
        "X.XX.",
        ".X.X.",
        ".XX.X",
        "X.X.X",
    ]),
    ("04 CITADEL  ", [
        ".###.",
        "#####",
        "##.##",
        "#####",
        ".###.",
    ], [
        "X.X.X",
        ".X.X.",
        "X.X.X",
        ".X.X.",
        "X.X.X",
    ]),
    ("05 LABYRINTH", [
        "###.#",
        "#.#.#",
        "#.###",
        "#....",
        "#####",
    ], [
        "X.XXX",
        ".X.X.",
        "XX.XX",
        ".X.X.",
        "XXX.X",
    ]),
]


def compile_puzzles():
    """Verify every puzzle's inside-region yields ONE simple closed loop & compute exact clues!"""
    compiled = []
    for idx, (name, reg, mask) in enumerate(PUZZLES_DEF):
        assert len(name) == 12
        inside = [[1 if reg[y][x] == '#' else 0 for x in range(5)] for y in range(5)]
        # Wait: Citadel had a hole in center (2,2) -> that makes TWO loops! Check connectivity!
        h_e = [[0] * 5 for _ in range(6)]
        v_e = [[0] * 6 for _ in range(5)]
        for y in range(6):
            for x in range(5):
                a = inside[y - 1][x] if y > 0 else 0
                b = inside[y][x] if y < 5 else 0
                h_e[y][x] = a ^ b
        for y in range(5):
            for x in range(6):
                a = inside[y][x - 1] if x > 0 else 0
                b = inside[y][x] if x < 5 else 0
                v_e[y][x] = a ^ b

        # Verify every vertex has degree 0 or 2 AND all edges form ONE single connected loop!
        adj = {}
        tot_edges = 0
        for y in range(6):
            for x in range(5):
                if h_e[y][x]:
                    tot_edges += 1
                    adj.setdefault((x, y), []).append((x + 1, y))
                    adj.setdefault((x + 1, y), []).append((x, y))
        for y in range(5):
            for x in range(6):
                if v_e[y][x]:
                    tot_edges += 1
                    adj.setdefault((x, y), []).append((x, y + 1))
                    adj.setdefault((x, y + 1), []).append((x, y))
        assert tot_edges >= 4, f"Puzzle {name}: too few edges"
        for v, nbs in adj.items():
            assert len(nbs) == 2, f"Puzzle {name}: vertex {v} degree={len(nbs)} != 2"
        # Walk loop from first vertex
        start = next(iter(adj))
        prev, cur = None, start
        walk = 0
        while True:
            nbs = adj[cur]
            nxt = nbs[0] if nbs[0] != prev else nbs[1]
            prev, cur = cur, nxt
            walk += 1
            if cur == start:
                break
        assert walk == tot_edges, f"Puzzle {name}: MULTIPLE LOOPS ({walk} != {tot_edges})!"

        # Compute 25 clue bytes (0..3 or 0xFF blank)
        clues = []
        for y in range(5):
            for x in range(5):
                if mask[y][x] == 'X':
                    cnt = h_e[y][x] + h_e[y + 1][x] + v_e[y][x] + v_e[y][x + 1]
                    clues.append(cnt)
                else:
                    clues.append(0xFF)
        print(f"Verified Nikoli Slitherlink #{idx+1} ({name.strip()}): {tot_edges} edges, 1 single closed loop, {sum(1 for c in clues if c!=0xFF)} clues")
        compiled.append((name, clues, h_e, v_e))
    return compiled


# Fix Puzzle 4 (Citadel) to be a single connected simple loop (C-shape fortress, no inner hole!)
PUZZLES_DEF[3] = (
    "04 CITADEL  ",
    [
        ".####",
        "#####",
        "##...",
        "#####",
        ".####",
    ],
    [
        "X.X.X",
        ".X.X.",
        "X.XX.",
        ".X.X.",
        "X.X.X",
    ],
)


def emit_puzzles_asm(compiled):
    lines = ["PUZ_DATA:"]
    for name, clues, _, _ in compiled:
        lines.append(f'    DB "{name}", 0')
        lines.append("    DB " + ",".join(f"${c:02X}" for c in clues))
    return "\n".join(lines)


def make_slitherlink_z80(compiled):
    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B  ($C000..$C2FF)
RAM_SAT     EQU $C300       ; 128B  ($C300..$C37F)
H_EDGES     EQU $C400       ; 30B   (6 rows x 5 cols: 0=empty, 1=fence, 2=X)
V_EDGES     EQU $C420       ; 30B   (5 rows x 6 cols: 0=empty, 1=fence, 2=X)
CUR_CLUES   EQU $C440       ; 25B   (5x5: 0..3 or $FF=blank)
PUZ_NAME    EQU $C460       ; 13B   (12 chars + null)
VTX_DEG     EQU $C470       ; 36B   (6x6 vertex degrees)

V_FRAME     EQU $C500
CUR_PUZ     EQU $C502       ; 0..4
CUR_OR      EQU $C503       ; 0=HORIZ, 1=VERT
CUR_X       EQU $C504       ; 0..4 (if H) or 0..5 (if V)
CUR_Y       EQU $C505       ; 0..5 (if H) or 0..4 (if V)
SOLVED      EQU $C506       ; 0=PLAY, 1=CLEAR!
TOT_EDGES   EQU $C507
CLUES_OK    EQU $C508
CLUES_TOT   EQU $C509
LOOP_OK     EQU $C50A       ; 0=OPEN/INVALID, 1=SINGLE CLOSED LOOP!
G_DIRTY     EQU $C50B

SFX_TMR     EQU $C510
SFX_TYPE    EQU $C511

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_A         EQU $C524       ; Z (Toggle Cyan Fence)
K_B         EQU $C525       ; X (Toggle Crimson X-mark)
K_SW        EQU $C526       ; SPACE / C (Flip Horiz <-> Vert Bracket)
K_N         EQU $C527       ; N (Next Puzzle)
K_RST       EQU $C528       ; R (Reset Puzzle)
OLD_L       EQU $C530
OLD_R       EQU $C531
OLD_U       EQU $C532
OLD_D       EQU $C533
OLD_A       EQU $C534
OLD_B       EQU $C535
OLD_SW      EQU $C536
OLD_N       EQU $C537
OLD_RST     EQU $C538

TMP_0       EQU $C540
TMP_1       EQU $C541
TMP_2       EQU $C542
TMP_3       EQU $C543
TMP_4       EQU $C544
TMP_5       EQU $C545
CUR_VX      EQU $C546
CUR_VY      EQU $C547
PRV_VX      EQU $C548
PRV_VY      EQU $C549
ST_VX       EQU $C54A
ST_VY       EQU $C54B
WALK_CNT    EQU $C54C
T4_BANK     EQU $C550
T4_TID      EQU $C551
T4_COL      EQU $C552
T4_ROW      EQU $C553
T4_ATTR     EQU $C554
T4_BUF      EQU $C560       ; 8B tile scratch
LINE_STR    EQU $C570       ; 64B dynamic formatted string scratch

NUM_PUZS    EQU 5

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
    LD B, $E2               ; SCREEN 2 + 16x16 HW Sprites!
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

    ; Load base board tiles (0..63) to ALL 3 SCREEN 2 Banks!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 512              ; 64 tiles x 8B
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 512
    CALL VDP_LDIRVM

    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 512
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $3F
    LD (HL), 0
    LDIR

    XOR A
    LD (CUR_PUZ), A
    CALL LOAD_PUZZLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_dr
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_ALL
    CALL BLIT_PNT_FULL
.no_dr:
    CALL UPDATE_SAT
    CALL BLIT_SAT
    EI

    CALL READ_INPUTS
    CALL HANDLE_INPUTS
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; PUZZLE LOADER (5 x 38B PUZZLES: 13B NAME + 25B CLUES)
; ============================================================================
LOAD_PUZZLE:
    LD HL, H_EDGES
    LD DE, H_EDGES + 1
    LD BC, 29
    LD (HL), 0
    LDIR
    LD HL, V_EDGES
    LD DE, V_EDGES + 1
    LD BC, 29
    LD (HL), 0
    LDIR

    XOR A
    LD (CUR_OR), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (SOLVED), A

    ; Offset = CUR_PUZ * 38
    LD A, (CUR_PUZ)
    LD B, A
    LD HL, PUZ_DATA
    LD DE, 38
    OR A
    JR Z, .lp_ok
.lp_ad:
    ADD HL, DE
    DJNZ .lp_ad
.lp_ok:
    LD DE, PUZ_NAME
    LD BC, 13
    LDIR
    LD DE, CUR_CLUES
    LD BC, 25
    LDIR

    CALL VALIDATE_BOARD
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; REAL-TIME Z80 SINGLE CLOSED LOOP & CLUE VALIDATOR!
; ============================================================================
VALIDATE_BOARD:
    ; 1) Count total fences & vertex degrees (6x6 = 36 bytes)
    LD HL, VTX_DEG
    LD DE, VTX_DEG + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    XOR A
    LD (TOT_EDGES), A
    LD (LOOP_OK), A

    ; Scan H_EDGES (y=0..5, x=0..4) -> increments deg(x,y) and deg(x+1,y)
    XOR A
    LD (TMP_0), A           ; y
.vh_y:
    XOR A
    LD (TMP_1), A           ; x
.vh_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, B                ; y * 5
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .vh_nx
    LD HL, TOT_EDGES
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL INC_VTX_CB         ; deg(x, y)++
    INC C
    CALL INC_VTX_CB         ; deg(x+1, y)++
.vh_nx:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .vh_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .vh_y

    ; Scan V_EDGES (y=0..4, x=0..5) -> increments deg(x,y) and deg(x,y+1)
    XOR A
    LD (TMP_0), A           ; y
.vv_y:
    XOR A
    LD (TMP_1), A           ; x
.vv_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A                ; *2
    ADD A, B                ; *3
    ADD A, A                ; *6
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .vv_nx
    LD HL, TOT_EDGES
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL INC_VTX_CB         ; deg(x, y)++
    INC B
    CALL INC_VTX_CB         ; deg(x, y+1)++
.vv_nx:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .vv_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .vv_y

    ; 2) Count satisfied clues vs total clues!
    XOR A
    LD (CLUES_OK), A
    LD (CLUES_TOT), A
    XOR A
    LD (TMP_0), A           ; cy=0..4
.vc_y:
    XOR A
    LD (TMP_1), A           ; cx=0..4
.vc_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, CUR_CLUES
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .vc_nx
    LD (TMP_2), A           ; target clue 0..3
    LD HL, CLUES_TOT
    INC (HL)
    LD A, (TMP_1)
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL CELL_FENCE_CNT     ; A = count of fences around (C=cx, B=cy)
    LD HL, TMP_2
    CP (HL)
    JR NZ, .vc_nx
    LD HL, CLUES_OK
    INC (HL)
.vc_nx:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .vc_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .vc_y

    ; 3) Verify EVERY vertex has degree 0 or 2, and find start vertex!
    LD A, (TOT_EDGES)
    CP 4
    JP C, .not_sol
    LD HL, VTX_DEG
    LD B, 36
    LD C, 0                 ; index 0..35
    LD A, $FF
    LD (TMP_3), A           ; first degree-2 vertex index
.vd_l:
    LD A, (HL)
    OR A
    JR Z, .vd_ok
    CP 2
    JP NZ, .not_sol         ; Branching or open dead-end!
    LD A, (TMP_3)
    CP $FF
    JR NZ, .vd_ok
    LD A, C
    LD (TMP_3), A
.vd_ok:
    INC HL
    INC C
    DJNZ .vd_l

    LD A, (TMP_3)
    CP $FF
    JP Z, .not_sol

    ; 4) Walk the closed loop from start vertex and verify WALK_CNT == TOT_EDGES!
    ; Convert index TMP_3 -> (ST_VX, ST_VY)
    LD B, 0
.dv6:
    CP 6
    JR C, .dv6_d
    SUB 6
    INC B
    JR .dv6
.dv6_d:
    LD (ST_VX), A
    LD (CUR_VX), A
    LD A, B
    LD (ST_VY), A
    LD (CUR_VY), A
    LD A, $FF
    LD (PRV_VX), A
    LD (PRV_VY), A
    XOR A
    LD (WALK_CNT), A

.wk_l:
    ; Try 4 neighbors (R, L, D, U) from (CUR_VX, CUR_VY) avoiding (PRV_VX, PRV_VY)!
    ; Check Right: CUR_VX < 5 and H_EDGES[CUR_VY*5 + CUR_VX] == 1
    LD A, (CUR_VX)
    CP 5
    JR NC, .tr_l
    INC A
    LD C, A                 ; nx = vx + 1
    LD A, (CUR_VY)
    LD B, A                 ; ny = vy
    CALL IS_PREV_CB
    JR Z, .tr_l
    LD A, (CUR_VY)
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, CUR_VX
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .step_cb
.tr_l:
    ; Check Left: CUR_VX > 0 and H_EDGES[CUR_VY*5 + CUR_VX - 1] == 1
    LD A, (CUR_VX)
    OR A
    JR Z, .tr_d
    DEC A
    LD C, A
    LD A, (CUR_VY)
    LD B, A
    CALL IS_PREV_CB
    JR Z, .tr_d
    LD A, (CUR_VY)
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .step_cb
.tr_d:
    ; Check Down: CUR_VY < 5 and V_EDGES[CUR_VY*6 + CUR_VX] == 1
    LD A, (CUR_VY)
    CP 5
    JR NC, .tr_u
    INC A
    LD B, A
    LD A, (CUR_VX)
    LD C, A
    CALL IS_PREV_CB
    JR Z, .tr_u
    LD A, (CUR_VY)
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, A
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .step_cb
.tr_u:
    ; Check Up: CUR_VY > 0 and V_EDGES[(CUR_VY-1)*6 + CUR_VX] == 1
    LD A, (CUR_VY)
    OR A
    JR Z, .not_sol
    DEC A
    LD B, A
    LD A, (CUR_VX)
    LD C, A
    CALL IS_PREV_CB
    JR Z, .not_sol
    LD A, B
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, A
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .not_sol

.step_cb:
    LD A, (CUR_VX)
    LD (PRV_VX), A
    LD A, (CUR_VY)
    LD (PRV_VY), A
    LD A, C
    LD (CUR_VX), A
    LD A, B
    LD (CUR_VY), A
    LD HL, WALK_CNT
    INC (HL)
    LD A, (HL)
    CP 62
    JR NC, .not_sol
    ; Back at start?
    LD A, (CUR_VX)
    LD HL, ST_VX
    CP (HL)
    JP NZ, .wk_l
    LD A, (CUR_VY)
    LD HL, ST_VY
    CP (HL)
    JP NZ, .wk_l

    ; Verify SINGLE loop (WALK_CNT == TOT_EDGES)!
    LD A, (WALK_CNT)
    LD HL, TOT_EDGES
    CP (HL)
    JR NZ, .not_sol
    LD A, 1
    LD (LOOP_OK), A

    ; Check ALL clues satisfied!
    LD A, (CLUES_OK)
    LD HL, CLUES_TOT
    CP (HL)
    JR NZ, .not_sol
    LD A, 1
    LD (SOLVED), A
    RET
.not_sol:
    XOR A
    LD (SOLVED), A
    RET

; Return Z set if C==PRV_VX and B==PRV_VY
IS_PREV_CB:
    LD A, (PRV_VX)
    CP C
    RET NZ
    LD A, (PRV_VY)
    CP B
    RET

; Increment VTX_DEG[B*6 + C]
INC_VTX_CB:
    LD A, B
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, VTX_DEG
    ADD HL, DE
    INC (HL)
    RET

; Return A = fence count around cell (C=cx, B=cy)
CELL_FENCE_CNT:
    PUSH BC
    XOR A
    LD D, A                 ; acc
    ; Top H[B*5 + C]
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, C
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP 1
    JR NZ, .c1
    INC D
.c1:
    ; Bottom H[(B+1)*5 + C]
    LD A, E
    ADD A, 5
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP 1
    JR NZ, .c2
    INC D
.c2:
    ; Left V[B*6 + C]
    LD A, B
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, C
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP 1
    JR NZ, .c3
    INC D
.c3:
    ; Right V[B*6 + C + 1]
    INC E
    PUSH DE
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP 1
    JR NZ, .c4
    INC D
.c4:
    LD A, D
    POP BC
    RET

; ============================================================================
; INPUT HANDLER
; ============================================================================
HANDLE_INPUTS:
    ; [N] Next Puzzle
    LD A, (K_N)
    LD HL, OLD_N
    CALL EDGE_KEY
    OR A
    JR Z, .hi_r
    LD A, (CUR_PUZ)
    INC A
    CP NUM_PUZS
    JR C, .np_s
    XOR A
.np_s:
    LD (CUR_PUZ), A
    CALL LOAD_PUZZLE
    LD A, 2
    CALL PLAY_SFX
    RET
.hi_r:
    ; [R] Reset Puzzle
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .hi_sw
    CALL LOAD_PUZZLE
    LD A, 1
    CALL PLAY_SFX
    RET
.hi_sw:
    ; [SPACE / C] Toggle Horizontal <-> Vertical Edge Cursor!
    LD A, (K_SW)
    LD HL, OLD_SW
    CALL EDGE_KEY
    OR A
    JR Z, .hi_mv
    LD A, (CUR_OR)
    XOR 1
    LD (CUR_OR), A
    ; Clamp CUR_X/CUR_Y to new orientation bounds (H: x<=4,y<=5; V: x<=5,y<=4)
    OR A
    JR NZ, .cl_v
    LD A, (CUR_X)
    CP 5
    JR C, .sw_dn
    LD A, 4
    LD (CUR_X), A
    JR .sw_dn
.cl_v:
    LD A, (CUR_Y)
    CP 5
    JR C, .sw_dn
    LD A, 4
    LD (CUR_Y), A
.sw_dn:
    LD A, 1
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.hi_mv:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .m_r
    LD A, (CUR_X)
    OR A
    JR Z, .m_r
    DEC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.m_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .m_u
    LD A, (CUR_OR)
    OR A
    LD B, 4                 ; max X for H
    JR Z, .mr_c
    LD B, 5                 ; max X for V
.mr_c:
    LD A, (CUR_X)
    CP B
    JR NC, .m_u
    INC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.m_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .m_d
    LD A, (CUR_Y)
    OR A
    JR Z, .m_d
    DEC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.m_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .hi_a
    LD A, (CUR_OR)
    OR A
    LD B, 5                 ; max Y for H
    JR Z, .md_c
    LD B, 4                 ; max Y for V
.md_c:
    LD A, (CUR_Y)
    CP B
    JR NC, .hi_a
    INC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A
    RET

.hi_a:
    ; [Z] Toggle Cyan Fence Line (0/2 -> 1, 1 -> 0)!
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .hi_b
    CALL GET_CUR_EDGE_PTR
    LD A, (HL)
    CP 1
    JR Z, .clr_e
    LD (HL), 1
    JR .ed_ch
.clr_e:
    LD (HL), 0
.ed_ch:
    CALL VALIDATE_BOARD
    LD A, (SOLVED)
    OR A
    LD A, 4
    JR NZ, .ed_sf
    LD A, 2
.ed_sf:
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.hi_b:
    ; [X] Toggle Crimson X-Mark (0/1 -> 2, 2 -> 0)!
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_EDGE_PTR
    LD A, (HL)
    CP 2
    JR Z, .clr_x
    LD (HL), 2
    JR .ex_ch
.clr_x:
    LD (HL), 0
.ex_ch:
    CALL VALIDATE_BOARD
    LD A, 1
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

GET_CUR_EDGE_PTR:
    LD A, (CUR_OR)
    OR A
    JR NZ, .ge_v
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, B                ; y * 5
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    RET
.ge_v:
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A                ; y * 6
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    RET

; ============================================================================
; FULL SCREEN RENDERER (5x5 LATTICE + HIGH-DENSITY 4x8 SIDEBAR & BOTTOM BAR!)
; ============================================================================
RENDER_ALL:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Draw 6x6 Lattice Dots at (1 + c*3, r*3) for c=0..5, r=0..5 (rows 0..15!)
    XOR A
    LD (TMP_0), A           ; r=0..5
.dr_r:
    XOR A
    LD (TMP_1), A           ; c=0..5
.dr_c:
    LD A, (TMP_1)
    LD B, A
    ADD A, A
    ADD A, B
    INC A                   ; col = 1 + c*3
    LD B, A
    LD A, (TMP_0)
    LD C, A
    ADD A, A
    ADD A, C                ; row = r*3
    LD C, A
    CALL PNT_ADDR_BC
    LD (HL), 2              ; SL_DOT
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .dr_c
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .dr_r

    ; 2) Draw 6x5 Horizontal Edges (2 tiles wide at col=2+x*3..3+x*3, row=y*3)
    XOR A
    LD (TMP_0), A           ; y=0..5
.dh_y:
    XOR A
    LD (TMP_1), A           ; x=0..4
.dh_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, H_EDGES
    ADD HL, DE
    LD A, (HL)
    OR A
    LD D, 3                 ; Empty guide
    JR Z, .dh_t
    CP 2
    LD D, 5                 ; X-mark
    JR Z, .dh_t
    LD A, (SOLVED)
    OR A
    LD D, 4                 ; Cyan fence
    JR Z, .dh_t
    LD D, 9                 ; Emerald cleared loop!
.dh_t:
    PUSH DE
    LD A, (TMP_1)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2                ; col = 2 + x*3
    LD B, A
    LD A, (TMP_0)
    LD C, A
    ADD A, A
    ADD A, C                ; row = y*3
    LD C, A
    CALL PNT_ADDR_BC
    POP DE
    LD (HL), D
    INC HL
    LD (HL), D
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .dh_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .dh_y

    ; 3) Draw 5x6 Vertical Edges (2 tiles tall at col=1+x*3, row=1+y*3..2+y*3)
    XOR A
    LD (TMP_0), A           ; y=0..4
.dv_y:
    XOR A
    LD (TMP_1), A           ; x=0..5
.dv_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, V_EDGES
    ADD HL, DE
    LD A, (HL)
    OR A
    LD D, 6                 ; V Empty guide
    JR Z, .dv_t
    CP 2
    LD D, 8                 ; V X-mark
    JR Z, .dv_t
    LD A, (SOLVED)
    OR A
    LD D, 7                 ; V Cyan fence
    JR Z, .dv_t
    LD D, 10                ; V Emerald cleared loop!
.dv_t:
    PUSH DE
    LD A, (TMP_1)
    LD B, A
    ADD A, A
    ADD A, B
    INC A                   ; col = 1 + x*3
    LD B, A
    LD A, (TMP_0)
    LD C, A
    ADD A, A
    ADD A, C
    INC A                   ; row = 1 + y*3
    LD C, A
    CALL PNT_ADDR_BC
    POP DE
    LD (HL), D
    LD BC, 32
    ADD HL, BC
    LD (HL), D
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .dv_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .dv_y

    ; 4) Draw 5x5 Huge 16x16 Clue Numerals (White / Emerald / Crimson)!
    XOR A
    LD (TMP_0), A           ; cy=0..4
.dc_y:
    XOR A
    LD (TMP_1), A           ; cx=0..4
.dc_x:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, CUR_CLUES
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .dc_nx
    LD (TMP_2), A           ; digit 0..3
    LD A, (TMP_1)
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL CELL_FENCE_CNT     ; A = actual fence count
    LD HL, TMP_2
    CP (HL)
    LD D, 0                 ; White (under)
    JR C, .dc_st
    LD D, 1                 ; Emerald (exact!)
    JR Z, .dc_st
    LD D, 2                 ; Crimson (too many!)
.dc_st:
    ; base tile = 16 + state*16 + digit*4
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, (TMP_2)
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 16
    PUSH AF
    LD A, (TMP_1)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2                ; col = 2 + cx*3
    LD B, A
    LD A, (TMP_0)
    LD C, A
    ADD A, A
    ADD A, C
    INC A                   ; row = 1 + cy*3
    LD C, A
    CALL PNT_ADDR_BC
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD BC, 31
    ADD HL, BC
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
.dc_nx:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .dc_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 5
    JR C, .dc_y

    ; 5) Sidebar Separator (col 18, rows 0..15) & Brass Divider (row 16)
    LD C, 0
.vs_l:
    PUSH BC
    LD B, 18
    CALL PNT_ADDR_BC
    LD (HL), 11
    POP BC
    INC C
    LD A, C
    CP 16
    JR C, .vs_l

    LD HL, RAM_PNT + 16*32
    LD B, 32
.bd_l: LD (HL), 1
       INC HL
       DJNZ .bd_l

    ; 6) High-Density 4x8 Half-Width Right Sidebar (cols 19..31, rows 0..15 -> 26 chars/line!)
    ; Bank 0 (rows 0..7): allocate dynamic tids starting at 64
    LD A, 64
    LD (T4_TID), A
    XOR A
    LD (T4_BANK), A

    LD HL, STR_HDR1
    LD B, 19
    LD C, 0
    LD E, $71               ; Cyan title
    CALL PUT_STR4

    LD HL, STR_HDR2
    LD B, 19
    LD C, 1
    LD E, $E1               ; Silver subtitle
    CALL PUT_STR4

    LD HL, PUZ_NAME
    LD B, 19
    LD C, 3
    LD E, $F1               ; White stage name
    CALL PUT_STR4

    ; Row 4: EDGES:XX  CLUES:XX/XX
    CALL BUILD_STATS_STR
    LD HL, LINE_STR
    LD B, 19
    LD C, 4
    LD E, $F1
    CALL PUT_STR4

    ; Row 5: LOOP STATUS
    LD A, (LOOP_OK)
    OR A
    LD HL, STR_LP_OP
    LD E, $E1
    JR Z, .lp_p
    LD HL, STR_LP_OK
    LD E, $31
.lp_p:
    LD B, 19
    LD C, 5
    CALL PUT_STR4

    ; Row 7: CURSOR MODE
    LD A, (CUR_OR)
    OR A
    LD HL, STR_MD_H
    JR Z, .md_p
    LD HL, STR_MD_V
.md_p:
    LD B, 19
    LD C, 7
    LD E, $B1               ; Amber active mode
    CALL PUT_STR4

    ; Bank 1 (rows 8..15): reset tid allocator to 64 for Bank 1!
    LD A, 64
    LD (T4_TID), A
    LD A, 1
    LD (T4_BANK), A

    LD HL, STR_RL0
    LD B, 19
    LD C, 9
    LD E, $B1
    CALL PUT_STR4
    LD HL, STR_RL1
    LD B, 19
    LD C, 10
    LD E, $E1
    CALL PUT_STR4
    LD HL, STR_RL2
    LD B, 19
    LD C, 11
    LD E, $E1
    CALL PUT_STR4
    LD HL, STR_RL3
    LD B, 19
    LD C, 12
    LD E, $E1
    CALL PUT_STR4
    LD HL, STR_RL4
    LD B, 19
    LD C, 13
    LD E, $31
    CALL PUT_STR4
    LD HL, STR_RL5
    LD B, 19
    LD C, 14
    LD E, $91
    CALL PUT_STR4

    ; Bank 2 (rows 17..23): reset tid allocator to 64 for Bank 2! (up to 60 chars/line!)
    LD A, 64
    LD (T4_TID), A
    LD A, 2
    LD (T4_BANK), A

    LD A, (SOLVED)
    OR A
    JR Z, .b_play
    LD HL, STR_CLEAR
    LD B, 1
    LD C, 18
    LD E, $31               ; Glowing Emerald victory!
    CALL PUT_STR4
    JR .b_ctrl
.b_play:
    LD HL, STR_PLAY
    LD B, 1
    LD C, 18
    LD E, $F1
    CALL PUT_STR4
.b_ctrl:
    LD HL, STR_CTRL1
    LD B, 1
    LD C, 20
    LD E, $E1
    CALL PUT_STR4
    LD HL, STR_CTRL2
    LD B, 1
    LD C, 22
    LD E, $71
    CALL PUT_STR4
    RET

; Format "EDGES:XX  CLUES:XX/XX" into LINE_STR
BUILD_STATS_STR:
    LD HL, STR_ST_PFX
    LD DE, LINE_STR
    LD BC, 22
    LDIR
    LD A, (TOT_EDGES)
    LD HL, LINE_STR + 6
    CALL PUT_2DIG_HL
    LD A, (CLUES_OK)
    LD HL, LINE_STR + 16
    CALL PUT_2DIG_HL
    LD A, (CLUES_TOT)
    LD HL, LINE_STR + 19
    CALL PUT_2DIG_HL
    RET

PUT_2DIG_HL:
    LD B, '0'
.p2:
    CP 10
    JR C, .p2_d
    SUB 10
    INC B
    JR .p2
.p2_d:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    RET

; ============================================================================
; SHARED HIGH-DENSITY 4x8 HALF-WIDTH TEXT RENDERER INTO VRAM BANK 0/1/2
;   Input: HL=null-terminated ASCII, B=col, C=row, E=color attr, T4_BANK, T4_TID
; ============================================================================
PUT_STR4:
    LD A, B
    LD (T4_COL), A
    LD A, C
    LD (T4_ROW), A
    LD A, E
    LD (T4_ATTR), A
.ps_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A                 ; left char
    LD A, (HL)
    OR A
    JR Z, .ps_sp
    INC HL
    LD E, A                 ; right char
    JR .ps_pk
.ps_sp:
    LD E, ' '
.ps_pk:
    PUSH HL                 ; save string ptr
    ; Look up left glyph ptr -> IX, right glyph ptr -> IY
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
    POP IX

    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    POP IY

    ; Pack 8 rows into T4_BUF
    LD HL, T4_BUF
    LD B, 8
.pk_r:
    LD A, (IY+0)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    OR (IX+0)
    LD (HL), A
    INC HL
    INC IX
    INC IY
    DJNZ .pk_r

    ; Compute VRAM PGT destination: bank*$0800 + T4_TID*8
    LD A, (T4_TID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (T4_BANK)
    ADD A, A
    ADD A, A
    ADD A, A                ; bank * 8 ($00, $08, $10)
    ADD A, H
    LD D, A
    LD E, L                 ; DE = VRAM PGT dst!
    PUSH DE
    LD HL, T4_BUF
    LD BC, 8
    CALL VDP_LDIRVM
    POP DE
    ; VRAM PCT destination = DE + $2000
    LD A, D
    ADD A, $20
    LD H, A
    LD L, E
    CALL VDP_SET_WR
    LD A, (T4_ATTR)
    LD B, 8
.wr_c:
    OUT (VDP_DATA), A
    DJNZ .wr_c

    ; Write T4_TID into RAM_PNT[T4_ROW*32 + T4_COL]
    LD A, (T4_COL)
    LD B, A
    LD A, (T4_ROW)
    LD C, A
    CALL PNT_ADDR_BC
    LD A, (T4_TID)
    LD (HL), A
    INC A
    LD (T4_TID), A
    LD HL, T4_COL
    INC (HL)
    POP HL                  ; restore string ptr
    JP .ps_l

PNT_ADDR_BC:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    RET

; ============================================================================
; HARDWARE SPRITE EDGE CURSOR (1x 16x16 HW SPRITE -> max_spr/line = 1!)
; ============================================================================
UPDATE_SAT:
    LD A, (CUR_OR)
    OR A
    JR NZ, .us_v
    ; HORIZ edge (CUR_X=0..4, CUR_Y=0..5): x = (2 + CUR_X*3)*8, y = (CUR_Y*3)*8 - 1
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A                ; y*24
    DEC A
    LD (RAM_SAT + 0), A
    LD A, (CUR_X)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A                ; (2 + x*3)*8
    LD (RAM_SAT + 1), A
    LD A, 0                 ; Pattern 0 (H bracket)
    JR .us_fin
.us_v:
    ; VERT edge (CUR_X=0..5, CUR_Y=0..4): x = (1 + CUR_X*3)*8 - 1, y = (1 + CUR_Y*3)*8 - 1
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (RAM_SAT + 0), A
    LD A, (CUR_X)
    LD B, A
    ADD A, A
    ADD A, B
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (RAM_SAT + 1), A
    LD A, 4                 ; Pattern 1 (V bracket)
.us_fin:
    LD (RAM_SAT + 2), A
    LD A, 11                ; Warm Amber
    LD (RAM_SAT + 3), A
    LD A, $D0
    LD (RAM_SAT + 4), A
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 8
    JP VDP_LDIRVM

; ============================================================================
; INPUTS & PSG SFX
; ============================================================================
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 8
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_SW), A            ; SPACE = Flip H/V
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
    JR NZ, .r5x
    LD A, 1
    LD (K_A), A             ; Z = Fence
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_B), A             ; X = X-mark
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4n
    LD A, 1
    LD (K_SW), A            ; C = Flip H/V
.r4n:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 3, B
    JR NZ, .r4r
    LD A, 1
    LD (K_N), A             ; N = Next
.r4r:
    BIT 7, B
    JR NZ, .joy
    LD A, 1
    LD (K_RST), A           ; R = Reset
.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    RET
.ju: LD A, 1
     LD (K_U), A
     RET
.jr: LD A, 1
     LD (K_R), A
     RET
.jd: LD A, 1
     LD (K_D), A
     RET
.jl: LD A, 1
     LD (K_L), A
     RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 22
    JR Z, .st
    LD A, 5
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s2
    CP 4
    JR Z, .s4
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $55
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s2:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $2C
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $14
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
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

STR_HDR1:   DB "SLITHERLINK 5X5", 0
STR_HDR2:   DB "NIKOLI LOOP LOGIC PUZZLE", 0
STR_ST_PFX: DB "EDGES:00  CLUES:00/00", 0
STR_LP_OP:  DB "LOOP : OPEN / INCOMPLETE", 0
STR_LP_OK:  DB "LOOP : SINGLE CLOSED LOOP!", 0
STR_MD_H:   DB "CURSOR: HORIZONTAL  [SPC]", 0
STR_MD_V:   DB "CURSOR: VERTICAL    [SPC]", 0
STR_RL0:    DB "=== NIKOLI RULES ===", 0
STR_RL1:    DB "DRAW ONE SINGLE CLOSED", 0
STR_RL2:    DB "LOOP AROUND THE DOTS.", 0
STR_RL3:    DB "CLUE = FENCES ON CELL.", 0
STR_RL4:    DB "GREEN NUM = EXACT MATCH", 0
STR_RL5:    DB "RED NUM   = TOO MANY!", 0
STR_PLAY:   DB "CONNECT DOTS INTO ONE CONTINUOUS LOOP WITHOUT BRANCHES!", 0
STR_CLEAR:  DB "PUZZLE SOLVED!! SINGLE CLOSED LOOP VERIFIED! [N]:NEXT!", 0
STR_CTRL1:  DB "ARROWS:MOVE  [SPACE/C]:FLIP H/V  [Z]:FENCE  [X]:MARK X", 0
STR_CTRL2:  DB "[R]:RESET BOARD   [N]:NEXT PUZZLE (5 NIKOLI STAGES)", 0

""" + emit_puzzles_asm(compiled) + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave4_assets/sl_pgt.bin"
DATA_PCT:
    INCBIN "build/wave4_assets/sl_pct.bin"
DATA_SGT:
    INCBIN "build/wave4_assets/sl_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave4_assets/font4x8.bin"
"""


def build_slitherlink():
    compiled = compile_puzzles()
    src = make_slitherlink_z80(compiled)
    with open(os.path.join(BASE_DIR, "build", "pj06_nikoli_slitherlink.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_nikoli_slitherlink.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_nikoli_slitherlink.rom: 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")
    return compiled


if __name__ == "__main__":
    build_slitherlink()
