#!/usr/bin/env python3
"""
PJ06 #7 Babylonian Castle Saga MSX1 SCREEN 2 32KB Flat ROM Builder (Rev 2 — Authentic Mechanics!)
Builds BOTH ROMs with Full-Height 24-Row Left 22x24 Playfield + Right 10x24 3-Bank Side Panel:
  1) build/pj06_druaga.rom — DRUAGA 8X8 (Authentic Tower of Druaga):
     - Genuine DFS-generated 21x21 winding pillar labyrinths (3 distinct solvable floors!)
     - Smooth auto-aligning corridor movement (zero corner snagging!)
     - Hold [Z/SPACE] to draw Sword (walk with sword out to slay; release to raise Shield!)
     - 3 Floor-Specific Treasure Riddles (謎解き):
         * F1: Slay 3 Slimes -> Copper Mattock ([X] smash inner maze walls!)
         * F2: Smash any inner wall with Mattock -> Jet Boots (fast walk!)
         * F3: Touch the Locked Door BEFORE grabbing the Key -> Dragon Slayer!
     - Golden Key -> Open Door -> Next Floor
  2) build/pj06_kai.rom — KAI 8X8 (Authentic Quest of Ki):
     - Continuous Hold-to-Float Levitation ([Z/SPACE/UP] held = smooth upward buoyancy, NO mashing!)
     - Gentle low-gravity drift, ceiling/wall bounce, 3 vertical brick-labyrinth tower floors!
"""
import os, sys, random

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

SHARED_SIDE_AND_SYS = """
; --- Right 10-Col (80x192px) 3-Bank Side Panel Canvas (tiles 32..111 per bank) ---
SIDE_CALC_ADDR:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, E
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

SIDE_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0100
    LD DE, RAM_PGT_MIR + $0101
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0900
    LD DE, RAM_PGT_MIR + $0901
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1100
    LD DE, RAM_PGT_MIR + $1101
    LD BC, 639
    LD (HL), 0
    LDIR
    RET

SIDE_UPLOAD_BANK:
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    INC A
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 1
    LD H, A
    LD L, 0
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    LD B, 128
    OTIR
    EI
    RET

SIDE_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
.scr_x:
    LD (HL), 0
    ADD HL, DE
    DJNZ .scr_x
    POP DE
    POP BC
    INC C
    DEC E
    JR NZ, .scr_y
    RET

SIDE_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl
    RET

SIDE_SET_ROW_COL:
    PUSH DE
    LD C, A
    AND 7
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L
    ADD A, 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND $18
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A
    POP DE
    LD A, E
    LD BC, 80
    DI
    CALL VDP_FILLVM
    EI
    RET

SIDE_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE_DRAW_STR

SIDE_PLOT_CHAR:
    SUB 32
    JR NC, .o1
    XOR A
.o1:
    CP 64
    JR C, .o2
    XOR A
.o2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, B
    CP 74
    JR NC, .sd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.sr:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .shd
    LD E, A
.shl:
    SRL H
    RR L
    DEC E
    JR NZ, .shl
.shd:
    PUSH HL
    CALL SIDE_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 72
    JR NC, .nr2
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .sr
    POP BC
.sd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

SIDE_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE_CALC_ADDR
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    POP HL
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 24
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 24
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 23
.lsc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .lsc
    XOR A
    LD (DE), A
    RET

LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 4
    LD C, 137
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 4
    LD (TW_X), A
    LD A, 137
    LD (TW_Y), A
    RET

LOG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ
    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_2
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
    POP AF
    CP ' '
    RET Z
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, 6
    CALL PLAY_SFX
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
    RET

MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD HL, EXPTBL
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    BIT 7, C
    JR Z, .de
    LD HL, SLTTBL
    LD A, C
    AND $03
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    AND $0C
    OR C
    LD C, A
.de:
    LD A, C
    LD H, $80
    CALL ENASLT
    RET

VDP_WR_REG:
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

VDP_SET_WR:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    OR $40
    OUT (VDP_CTRL), A
    RET

VDP_LDIRVM:
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
.lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

VDP_FILLVM:
    LD D, A
    CALL VDP_SET_WR
.lp:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

NEXT_RNG:
    LD A, (V_RNG)
    OR A
    JR NZ, .r1
    LD A, $A7
.r1:
    SRL A
    JR NC, .r2
    XOR $B8
.r2:
    LD (V_RNG), A
    RET

FMT_DEC2:
    LD B, '0'
.f2: CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

FMT_DEC3:
    LD B, '0'
.f3h: CP 100
    JR C, .f3t
    SUB 100
    INC B
    JR .f3h
.f3t:
    LD C, '0'
.f3t2: CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t2
.f3o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

PSG_OUT:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    JR Z, .stw
    LD A, 8
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    LD A, 4
    LD E, $68
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $1C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $28
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET
"""

# ============================================================================
# 1. TOWER OF DRUAGA 8X8 (Rev 2: True DFS Winding Maze + 3 Floor Riddles + Hold Sword / Shield!)
# ============================================================================
def make_druaga_z80():
    # Generate 3 TRUE DFS Recursive-Backtracker 9x9-cell Labyrinths inside 21x21 (rows 1..21, cols 0..20)!
    # Cells sit at odd coordinates inside maze: r in {2,4,6,8,10,12,14,16,18,20}?
    # Let's use 19x19 (cols 1..19, rows 2..20) with outer wall at col 0, 20 and row 1, 21:
    #   Corridor cells: col in {1,3,5,7,9,11,13,15,17,19} (10 cols) x row in {2,4,6,8,10,12,14,16,18,20} (10 rows)!
    #   Pillars: even cols {2,4..18} x odd rows {3,5..19} = tile 4 (Gold-capped pillars!)
    #   Walls between adjacent corridor cells: tile 3 (Breakable ochre walls!) or 0/1 (carved passage!)
    def build_true_maze(seed):
        rng = random.Random(1000 + seed * 77)
        g = [[3]*22 for _ in range(24)]
        for r in range(24):
            g[r][21] = 0
        for c in range(22):
            g[0][c] = 0; g[22][c] = 0; g[23][c] = 0
        # Outer indestructible blue masonry border (row 1, 21; col 0, 20)
        for c in range(21):
            g[1][c] = 2; g[21][c] = 2
        for r in range(1, 22):
            g[r][0] = 2; g[r][20] = 2
        # Place Gold-capped Pillars at every intersection (even col, odd row)
        for r in range(3, 21, 2):
            for c in range(2, 20, 2):
                g[r][c] = 4

        # Carve genuine winding spanning-tree labyrinth across 10x10 cells!
        vis = [[False]*10 for _ in range(10)]
        stack = [(4, 9)]  # Start at bottom-center (col_idx=4 -> col 9, row_idx=9 -> row 20)
        vis[9][4] = True
        g[20][9] = 0
        while stack:
            cx, cy = stack[-1]
            dirs = [(1,0),(-1,0),(0,1),(0,-1)]
            rng.shuffle(dirs)
            carved = False
            for dx, dy in dirs:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < 10 and 0 <= ny < 10 and not vis[ny][nx]:
                    vis[ny][nx] = True
                    # Carve wall between (cx,cy) and (nx,ny)
                    wx = 1 + cx*2 + dx
                    wy = 2 + cy*2 + dy
                    g[wy][wx] = 1
                    g[2 + ny*2][1 + nx*2] = 0
                    stack.append((nx, ny))
                    carved = True
                    break
            if not carved:
                stack.pop()

        # Add 8 extra strategic loops (like real Druaga so players can kite Knights & Slimes!)
        for _ in range(8):
            cx = rng.randint(1, 8)
            cy = rng.randint(1, 8)
            if rng.random() < 0.5:
                g[2 + cy*2][1 + cx*2 + 1] = 1
            else:
                g[2 + cy*2 + 1][1 + cx*2] = 1

        # Place Golden Key (tile 5) and Locked Tower Door (tile 6) in distinct maze pockets!
        if seed == 0:
            g[4][17] = 5   # Key upper-right dead-end pocket
            g[2][9] = 6    # Locked Door top-center
        elif seed == 1:
            g[6][3] = 5    # Key upper-left pocket
            g[2][17] = 6   # Locked Door top-right
        else:
            g[8][17] = 5   # Key mid-right pocket
            g[2][3] = 6    # Locked Door top-left
        return g

    floor_asms = []
    for fi in range(3):
        g = build_true_maze(fi)
        lines = []
        for r in range(24):
            rib = r & 7
            base_tid = 32 + rib * 10
            row_vals = g[r] + [base_tid + c for c in range(10)]
            lines.append("    DB " + ",".join(str(v) for v in row_vals))
        floor_asms.append(f"DATA_FLOOR_{fi}:\n" + "\n".join(lines))
    floors_block = "\n".join(floor_asms)

    return f"""; PJ06 DRUAGA 8x8 (Rev 2) — True 21x21 Labyrinth + 3 Floor Riddles + Hold Sword / Shield!
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

RAM_PGT_MIR EQU $C000
RAM_FLOOR   EQU $D800       ; 768B active 32x24 labyrinth PNT
RAM_SAT_BUF EQU $DB00
RAM_ENEMIES EQU $DB80       ; 5 enemies x 8B (ACT, X, Y, DIR, TYPE, HP, TMR, COL)

VAR_BASE    EQU $DC00
V_FRAME     EQU $DC00
V_RNG       EQU $DC01
V_KEY_L     EQU $DC02
V_KEY_R     EQU $DC03
V_KEY_U     EQU $DC04
V_KEY_D     EQU $DC05
V_KEY_SWD   EQU $DC06       ; HELD = Sword Drawn! Released = Shield Raised!
V_KEY_MTK   EQU $DC07
V_KEY_MTK_O EQU $DC08

PL_X        EQU $DC10       ; pixel X (aligned to 8px corridor grid)
PL_Y        EQU $DC11       ; pixel Y
PL_DIR      EQU $DC12       ; 0=R, 1=L, 2=U, 3=D
PL_SWD_OUT  EQU $DC13       ; 1=Sword drawn, 0=Shield raised!
PL_INV      EQU $DC14

G_SCORE     EQU $DC20
G_FLOOR     EQU $DC22       ; 1..3
G_HAS_KEY   EQU $DC23
G_MATTOCK   EQU $DC24       ; wall breaks left (starts 0; Floor 1 chest grants 3!)
G_BOOTS     EQU $DC25       ; Floor 2 chest grants Jet Boots (fast walk!)
G_SLAYER    EQU $DC26       ; Floor 3 chest grants Dragon Slayer!
G_KILLS     EQU $DC27       ; Floor 1 riddle counter (3 kills -> Chest!)
G_CHEST_ST  EQU $DC28       ; 0=hidden, 1=spawned, 2=opened
G_LIVES     EQU $DC29
HUD_DIRTY   EQU $DC2A

SFX_TMR     EQU $DC2B
SFX_TYPE    EQU $DC2C
TW_ACTIVE   EQU $DC30
TW_IDX      EQU $DC31
TW_X        EQU $DC32
TW_Y        EQU $DC33
TW_TMR      EQU $DC34
LOG_BUF_0   EQU $DC40
LOG_BUF_1   EQU $DC58
LOG_BUF_2   EQU $DC70

TMP_0       EQU $DD00
TMP_1       EQU $DD01
TMP_2       EQU $DD02
TMP_3       EQU $DD03
TMP_5       EQU $DD05
NUM_STR     EQU $DD10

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
    LD B, $E0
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
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL DRU_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL DRU_BUILD_SAT
    DI
    CALL DRU_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL DRU_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL DRU_UPDATE_PLAYER
    CALL DRU_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

DRU_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $5A
    LD (V_RNG), A
    LD A, 1
    LD (G_FLOOR), A
    LD A, 3
    LD (G_LIVES), A
    CALL DRU_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    CALL DRU_LOAD_FLOOR
    RET

DRU_LOAD_FLOOR:
    XOR A
    LD (G_HAS_KEY), A
    LD (G_KILLS), A
    LD (G_CHEST_ST), A
    LD (PL_SWD_OUT), A
    LD A, 72                ; col 9, row 20 (guaranteed open maze start!)
    LD (PL_X), A
    LD A, 160
    LD (PL_Y), A
    LD A, 2                 ; facing UP
    LD (PL_DIR), A
    LD A, 35
    LD (PL_INV), A

    LD A, (G_FLOOR)
    DEC A
.fm_m:
    CP 3
    JR C, .fm_ok
    SUB 3
    JR .fm_m
.fm_ok:
    LD B, A
    LD HL, DATA_FLOOR_0
    OR A
    JR Z, .fm_cp
    LD HL, DATA_FLOOR_1
    CP 1
    JR Z, .fm_cp
    LD HL, DATA_FLOOR_2
.fm_cp:
    LD DE, RAM_FLOOR
    LD BC, 768
    LDIR
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_FLOOR
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    EI

    ; Spawn 5 Enemies on guaranteed odd-col / even-row corridor cells!
    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 40
    LDIR
    LD A, 1
    LD (HUD_DIRTY), A
    ; Display Floor-Specific Treasure Riddle Hint in Tower Log!
    LD A, (G_FLOOR)
    CP 1
    LD HL, MSG_RID_1
    JR Z, .fl_m
    CP 2
    LD HL, MSG_RID_2
    JR Z, .fl_m
    LD HL, MSG_RID_3
.fl_m:
    CALL LOG_PUSH
    RET

; 5 Enemies on valid corridor coords (col in 1,3,5..19 -> x=8,24..152; row in 2,4..20 -> y=16,32..160)
EN_INIT_TBL:
    DB 1,  24,  48, 0, 0, 1, 10, $02    ; Green Slime 1 (col 3, row 6)
    DB 1, 120,  64, 1, 0, 1, 20, $02    ; Green Slime 2 (col 15, row 8)
    DB 1,  40, 128, 0, 0, 1, 30, $03    ; Light-Green Slime 3 (col 5, row 16)
    DB 1, 104,  96, 2, 1, 2, 15, $05    ; Blue Knight (col 13, row 12)
    DB 1,  72,  32, 3, 2, 1, 40, $0D    ; Druaga Mage (col 9, row 4)

DRU_GET_TILE:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND $1F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_FLOOR
    ADD HL, DE
    LD A, (HL)
    RET

DRU_SET_TILE_RC:
    PUSH AF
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
    PUSH HL
    LD DE, RAM_FLOOR
    ADD HL, DE
    POP DE
    POP AF
    LD (HL), A
    PUSH AF
    LD HL, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    POP AF
    OUT (VDP_DATA), A
    EI
    RET

DRU_IS_SOLID:
    CP 2
    RET Z
    CP 3
    RET Z
    CP 4
    RET Z
    CP 6
    RET

; Check if 8x8 tile at pixel (B=x, C=y) is walkable (not 2,3,4,6) -> Z if blocked
DRU_CAN_MOVE:
    PUSH BC
    INC B
    INC C
    CALL DRU_GET_TILE
    CALL DRU_IS_SOLID
    POP BC
    RET Z
    PUSH BC
    LD A, B
    ADD A, 6
    LD B, A
    INC C
    CALL DRU_GET_TILE
    CALL DRU_IS_SOLID
    POP BC
    RET Z
    PUSH BC
    INC B
    LD A, C
    ADD A, 6
    LD C, A
    CALL DRU_GET_TILE
    CALL DRU_IS_SOLID
    POP BC
    RET Z
    PUSH BC
    LD A, B
    ADD A, 6
    LD B, A
    LD A, C
    ADD A, 6
    LD C, A
    CALL DRU_GET_TILE
    CALL DRU_IS_SOLID
    POP BC
    RET

; Spawn Hidden Treasure Chest at center corridor (col 9, row 10 -> x=72, y=80)!
DRU_SPAWN_CHEST:
    LD A, (G_CHEST_ST)
    OR A
    RET NZ
    LD A, 1
    LD (G_CHEST_ST), A
    PUSH BC
    PUSH DE
    LD B, 9
    LD C, 10
    LD A, 8
    CALL DRU_SET_TILE_RC
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CHEST
    CALL LOG_PUSH
    POP DE
    POP BC
    RET

DRU_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    ; Authentic Druaga: HOLD [Z/SPACE] to keep Sword Drawn! Release to raise Shield!
    LD A, (V_KEY_SWD)
    LD (PL_SWD_OUT), A
    OR A
    JR Z, .chk_mtk
    CALL DRU_SWORD_HIT

.chk_mtk:
    ; Copper Mattock Wall-Smash [X] edge!
    LD A, (V_KEY_MTK)
    LD B, A
    LD A, (V_KEY_MTK_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_MTK_O), A
    LD A, C
    OR A
    JR Z, .mv_chk
    LD A, (G_MATTOCK)
    OR A
    JR Z, .mv_chk
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD C, A
    LD A, (PL_DIR)
    OR A
    JR NZ, .m1
    INC B
    JR .m_go
.m1: CP 1
    JR NZ, .m2
    DEC B
    JR .m_go
.m2: CP 2
    JR NZ, .m3
    DEC C
    JR .m_go
.m3: INC C
.m_go:
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    CALL DRU_GET_TILE
    POP BC
    CP 3                    ; Only breakable inner labyrinth wall!
    JR NZ, .mv_chk
    XOR A
    CALL DRU_SET_TILE_RC
    LD HL, G_MATTOCK
    DEC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_SMASH
    CALL LOG_PUSH
    ; Floor 2 Riddle: Smashing an inner wall spawns the Jet Boots Chest!
    LD A, (G_FLOOR)
    CP 2
    JR NZ, .mv_chk
    CALL DRU_SPAWN_CHEST

.mv_chk:
    ; Walk speed: normal = every 2 frames; Jet Boots = every frame!
    LD A, (G_BOOTS)
    OR A
    JR NZ, .mv_go
    LD A, (V_FRAME)
    AND 1
    JP NZ, .chk_items
.mv_go:
    ; Smooth auto-aligning corridor movement (nudges perpendicular axis toward 8px grid!)
    LD A, (V_KEY_R)
    OR A
    JR Z, .mvl
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    INC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL DRU_CAN_MOVE
    JR NZ, .do_x
    ; Auto-nudge Y toward nearest 8px corridor!
    LD A, (PL_Y)
    AND 7
    JP Z, .chk_door_riddle
    CP 4
    JR C, .ny_u
    LD HL, PL_Y
    INC (HL)
    JP .chk_items
.ny_u:
    LD HL, PL_Y
    DEC (HL)
    JP .chk_items
.do_x:
    LD A, B
    LD (PL_X), A
    JP .chk_items

.mvl:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mvu
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    DEC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL DRU_CAN_MOVE
    JR NZ, .do_x
    LD A, (PL_Y)
    AND 7
    JP Z, .chk_door_riddle
    CP 4
    JR C, .ny_u
    LD HL, PL_Y
    INC (HL)
    JP .chk_items

.mvu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .mvd
    LD A, 2
    LD (PL_DIR), A
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    DEC A
    LD C, A
    CALL DRU_CAN_MOVE
    JR NZ, .do_y
    ; Auto-nudge X toward nearest 8px corridor!
    LD A, (PL_X)
    AND 7
    JR Z, .chk_door_riddle
    CP 4
    JR C, .nx_l
    LD HL, PL_X
    INC (HL)
    JR .chk_items
.nx_l:
    LD HL, PL_X
    DEC (HL)
    JR .chk_items
.do_y:
    LD A, C
    LD (PL_Y), A
    JR .chk_items

.mvd:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_items
    LD A, 3
    LD (PL_DIR), A
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    INC A
    LD C, A
    CALL DRU_CAN_MOVE
    JR NZ, .do_y
    LD A, (PL_X)
    AND 7
    JR Z, .chk_door_riddle
    CP 4
    JR C, .nx_l
    LD HL, PL_X
    INC (HL)
    JR .chk_items

.chk_door_riddle:
    ; Floor 3 Riddle: Touching the Locked Door (tile 6) BEFORE grabbing the Key spawns the Dragon Slayer Chest!
    LD A, (G_FLOOR)
    CP 3
    JR NZ, .chk_items
    LD A, (G_HAS_KEY)
    OR A
    JR NZ, .chk_items
    ; Check if tile at (B+4, C+4) is Locked Door (6)
    LD A, B
    ADD A, 4
    LD B, A
    LD A, C
    ADD A, 4
    LD C, A
    CALL DRU_GET_TILE
    CP 6
    JR NZ, .chk_items
    CALL DRU_SPAWN_CHEST

.chk_items:
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL DRU_GET_TILE
    CP 5
    JR Z, .got_key
    CP 8
    JP Z, .got_chest
    CP 7
    RET NZ
    ; Floor Clear!
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_FLOOR
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL DRU_LOAD_FLOOR
    RET

.got_key:
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD C, A
    XOR A
    CALL DRU_SET_TILE_RC
    LD A, 1
    LD (G_HAS_KEY), A
    LD HL, RAM_FLOOR
    LD DE, 0
.od_lp:
    LD A, (HL)
    CP 6
    JR Z, .od_f
    INC HL
    INC DE
    LD A, D
    CP 3
    JR C, .od_lp
    JR .od_done
.od_f:
    LD (HL), 7
    LD HL, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    LD A, 7
    OUT (VDP_DATA), A
    EI
.od_done:
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_KEY
    CALL LOG_PUSH
    RET

.got_chest:
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD C, A
    XOR A
    CALL DRU_SET_TILE_RC
    LD A, 2
    LD (G_CHEST_ST), A
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    ; Floor-specific Treasure Reward!
    LD A, (G_FLOOR)
    CP 1
    JR NZ, .ch_f2
    LD A, 3
    LD (G_MATTOCK), A
    LD HL, MSG_T_MTK
    CALL LOG_PUSH
    RET
.ch_f2:
    CP 2
    JR NZ, .ch_f3
    LD A, 1
    LD (G_BOOTS), A
    LD HL, MSG_T_BOOT
    CALL LOG_PUSH
    RET
.ch_f3:
    LD A, 1
    LD (G_SLAYER), A
    LD HL, MSG_T_SLY
    CALL LOG_PUSH
    RET

DRU_SWORD_HIT:
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD A, (PL_DIR)
    OR A
    JR NZ, .s1
    LD A, B
    ADD A, 8
    LD B, A
    JR .s_sc
.s1: CP 1
    JR NZ, .s2
    LD A, B
    SUB 8
    LD B, A
    JR .s_sc
.s2: CP 2
    JR NZ, .s3
    LD A, C
    SUB 8
    LD C, A
    JR .s_sc
.s3:
    LD A, C
    ADD A, 8
    LD C, A
.s_sc:
    LD IX, RAM_ENEMIES
    LD D, 5
.sh_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sh_n
    LD A, B
    SUB (IX+1)
    JR NC, .sdx
    NEG
.sdx:
    CP 8
    JR NC, .sh_n
    LD A, C
    SUB (IX+2)
    JR NC, .sdy
    NEG
.sdy:
    CP 8
    JR NC, .sh_n
    ; Slay enemy (Dragon Slayer kills in 1 hit!)
    LD A, (G_SLAYER)
    OR A
    JR NZ, .sh_k
    DEC (IX+5)
    JR NZ, .sh_n
.sh_k:
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    ; Floor 1 Riddle: Slay 3 Slimes/Enemies -> Spawn Copper Mattock Chest!
    LD A, (G_FLOOR)
    CP 1
    JR NZ, .sh_n
    LD HL, G_KILLS
    INC (HL)
    LD A, (HL)
    CP 3
    JR NZ, .sh_n
    CALL DRU_SPAWN_CHEST
.sh_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .sh_lp
    RET

DRU_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD D, 5
.ue_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JP Z, .ue_n
    LD A, (V_FRAME)
    AND 3
    JR NZ, .ue_col
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, (IX+3)
    OR A
    JR NZ, .ed1
    INC B
    JR .ed_chk
.ed1: CP 1
    JR NZ, .ed2
    DEC B
    JR .ed_chk
.ed2: CP 2
    JR NZ, .ed3
    DEC C
    JR .ed_chk
.ed3: INC C
.ed_chk:
    CALL DRU_CAN_MOVE
    JR Z, .ed_turn
    LD (IX+1), B
    LD (IX+2), C
    JR .ue_col
.ed_turn:
    CALL NEXT_RNG
    AND 3
    LD (IX+3), A

.ue_col:
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .edx
    NEG
.edx:
    CP 6
    JR NC, .ue_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .edy
    NEG
.edy:
    CP 6
    JR NC, .ue_n
    ; If Sword is SHEATHED (Shield raised!), bounce Slime/Mage off shield!
    LD A, (PL_SWD_OUT)
    OR A
    JR NZ, .ue_hit
    LD A, (IX+4)
    CP 1                    ; Knights pierce shield if unguarded, Slimes/Mages bounce!
    JR Z, .ue_hit
    LD A, (IX+3)
    XOR 1
    LD (IX+3), A
    LD A, 1
    CALL PLAY_SFX
    JR .ue_n
.ue_hit:
    LD A, (PL_INV)
    OR A
    JR NZ, .ue_n
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pl_ok
    LD A, 3
.pl_ok:
    LD (G_LIVES), A
    LD A, 50
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH

.ue_n:
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JP NZ, .ue_lp
    RET

DRU_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_p
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_DIR)
    LD (HL), A
    INC HL
    LD (HL), $0B            ; Gold Knight Gil!
    INC HL
.sk_p:
    LD A, (PL_SWD_OUT)
    OR A
    JR Z, .no_sw
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD A, (PL_DIR)
    OR A
    JR NZ, .sw1
    LD A, B
    ADD A, 8
    LD B, A
    JR .sw_w
.sw1: CP 1
    JR NZ, .sw2
    LD A, B
    SUB 8
    LD B, A
    JR .sw_w
.sw2: CP 2
    JR NZ, .sw3
    LD A, C
    SUB 8
    LD C, A
    JR .sw_w
.sw3:
    LD A, C
    ADD A, 8
    LD C, A
.sw_w:
    LD A, C
    DEC A
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD A, (PL_DIR)
    ADD A, 4
    LD (HL), A
    INC HL
    LD A, (G_SLAYER)
    OR A
    LD A, $0F               ; White Sword
    JR Z, .swc
    LD A, $07               ; Glowing Cyan Dragon Slayer!
.swc:
    LD (HL), A
    INC HL
.no_sw:
    LD IX, RAM_ENEMIES
    LD B, 5
.se_lp:
    LD A, (IX+0)
    OR A
    JR Z, .se_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+4)
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, (IX+7)
    LD (HL), A
    INC HL
.se_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .se_lp
    LD (HL), $D0
    RET

DRU_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

DRU_INIT_SIDE_PANEL:
    CALL SIDE_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 640
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 640
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 640
    CALL VDP_FILLVM
    EI

    LD A, 1
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 4
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 5
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 7
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 19
    LD E, $71
    CALL SIDE_SET_ROW_COL

    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 24
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 98
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 148
    CALL SIDE_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 4
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_FLOOR
    LD B, 4
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 4
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_EQUIP
    LD B, 4
    LD C, 81
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 4
    LD C, 105
    CALL SIDE_DRAW_STR
    LD HL, STR_CTRL
    LD B, 4
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 4
    LD C, 163
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 4
    LD C, 172
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 4
    LD C, 181
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DRU_DRAW_HUD_STATS:
    LD B, 0
    LD D, 9
    LD C, 40
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 64
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 88
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_FLOOR)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_HAS_KEY)
    OR A
    LD HL, STR_NOKEY
    JR Z, .ek
    LD HL, STR_KEYOK
.ek:
    LD B, 4
    LD C, 89
    CALL SIDE_DRAW_STR
    LD A, (G_MATTOCK)
    OR A
    JR Z, .up_b
    LD HL, STR_MTK
    LD B, 36
    LD C, 89
    CALL SIDE_DRAW_STR
.up_b:
    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_SWD), A
    LD (V_KEY_MTK), A
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_SWD), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_SWD), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_MTK), A
.nx:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_SWD), A
.jt2:
    LD A, 3
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_MTK), A
    RET

{SHARED_SIDE_AND_SYS}

STR_TITLE:  DB "DRUAGA 8X8", 0
STR_BADGE:  DB "[MAZE/60]", 0
STR_FLOOR:  DB "FLOOR", 0
STR_SCORE:  DB "SCORE", 0
STR_EQUIP:  DB "KEY / ITEM", 0
STR_NOKEY:  DB "NO KEY", 0
STR_KEYOK:  DB "[KEY]", 0
STR_MTK:    DB "[MTK]", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "RIDDLE LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[ARW] MAZE", 0
STR_K2:     DB "HOLD[Z]SWD", 0
STR_K3:     DB "[X] MATTOCK", 0

MSG_B1:     DB "> DRUAGA MAZE", 0
MSG_B2:     DB "> SOLVE RIDDLE!", 0
MSG_RID_1:  DB "> F1:SLAY 3 FOE", 0
MSG_RID_2:  DB "> F2:SMASH WALL", 0
MSG_RID_3:  DB "> F3:TOUCH DOOR", 0
MSG_KEY:    DB "> DOOR OPENED!", 0
MSG_CHEST:  DB "> CHEST APPEARS", 0
MSG_T_MTK:  DB "> GOT MATTOCK!", 0
MSG_T_BOOT: DB "> GOT JETBOOTS!", 0
MSG_T_SLY:  DB "> DRAGONSLAYER!", 0
MSG_SMASH:  DB "> WALL SMASHED!", 0
MSG_HIT:    DB "> HIT! USE SHLD", 0
MSG_CLEAR:  DB "> FLOOR CLEAR!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/druaga_assets/druaga_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/druaga_assets/druaga_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/druaga_assets/druaga_pct.bin"

    ORG $8000
{floors_block}
"""

# ============================================================================
# 2. QUEST OF KAI 8X8 (Rev 2: Continuous Hold-to-Float Levitation — NO Mashing!)
# ============================================================================
def make_kai_z80():
    def build_kai_floor(fi):
        g = [[0]*22 for _ in range(24)]
        for c in range(21):
            g[1][c] = 2; g[22][c] = 2
        for r in range(1, 23):
            g[r][0] = 2; g[r][20] = 2
        if fi == 0:
            for c in range(1, 15): g[18][c] = 1
            for c in range(6, 20): g[14][c] = 1
            for c in range(1, 14): g[10][c] = 1
            for c in range(7, 20): g[6][c] = 1
            for c in range(16, 19): g[19][c] = 3
            for c in range(2, 5): g[15][c] = 3
            for c in range(15, 18): g[11][c] = 3
            g[21][12] = 4; g[21][13] = 4
            g[13][10] = 4
            g[9][4] = 5
            g[17][3] = 8
            g[5][16] = 6
        elif fi == 1:
            for r in range(6, 22): g[r][10] = 1
            g[13][10] = 0; g[14][10] = 0
            for c in range(1, 8): g[17][c] = 3
            for c in range(3, 10): g[12][c] = 3
            for c in range(1, 7): g[7][c] = 3
            for c in range(12, 19): g[17][c] = 3
            for c in range(11, 18): g[11][c] = 3
            for c in range(13, 20): g[6][c] = 1
            g[21][6] = 4; g[21][7] = 4
            g[6][3] = 5
            g[21][17] = 8
            g[5][16] = 6
        else:
            for c in range(4, 17): g[18][c] = 3
            for c in range(1, 9): g[14][c] = 1
            for c in range(12, 20): g[14][c] = 1
            for c in range(5, 16): g[10][c] = 3
            for c in range(2, 19): g[6][c] = 1
            g[6][10] = 0; g[6][11] = 0
            g[21][9] = 4; g[21][10] = 4; g[21][11] = 4
            g[13][17] = 5
            g[13][3] = 8
            g[5][4] = 6
        return g

    floor_asms = []
    for fi in range(3):
        g = build_kai_floor(fi)
        lines = []
        for r in range(24):
            rib = r & 7
            base_tid = 32 + rib * 10
            row_vals = g[r] + [base_tid + c for c in range(10)]
            lines.append("    DB " + ",".join(str(v) for v in row_vals))
        floor_asms.append(f"DATA_FLOOR_{fi}:\n" + "\n".join(lines))
    floors_block = "\n".join(floor_asms)

    return f"""; PJ06 KAI 8x8 (Rev 2) — Continuous Hold-to-Float Levitation (Authentic Quest of Ki!)
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

RAM_PGT_MIR EQU $C000
RAM_FLOOR   EQU $D800
RAM_SAT_BUF EQU $DB00
RAM_ENEMIES EQU $DB80

VAR_BASE    EQU $DC00
V_FRAME     EQU $DC00
V_RNG       EQU $DC01
V_KEY_L     EQU $DC02
V_KEY_R     EQU $DC03
V_KEY_FLT   EQU $DC04       ; HELD = Smooth Continuous Levitation!

PL_X        EQU $DC10
PL_Y        EQU $DC11
PL_VY       EQU $DC12       ; signed buoyant velocity (-18..+16)
PL_DIR      EQU $DC13
PL_ON_GND   EQU $DC14
PL_INV      EQU $DC15

G_SCORE     EQU $DC20
G_FLOOR     EQU $DC22
G_HAS_KEY   EQU $DC23
G_LIVES     EQU $DC24
HUD_DIRTY   EQU $DC25

SFX_TMR     EQU $DC2A
SFX_TYPE    EQU $DC2B
TW_ACTIVE   EQU $DC30
TW_IDX      EQU $DC31
TW_X        EQU $DC32
TW_Y        EQU $DC33
TW_TMR      EQU $DC34
LOG_BUF_0   EQU $DC40
LOG_BUF_1   EQU $DC58
LOG_BUF_2   EQU $DC70

TMP_0       EQU $DD00
TMP_1       EQU $DD01
TMP_2       EQU $DD02
TMP_3       EQU $DD03
TMP_5       EQU $DD05
NUM_STR     EQU $DD10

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
    LD B, $E0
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
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL KAI_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL KAI_BUILD_SAT
    DI
    CALL KAI_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL KAI_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL KAI_UPDATE_PLAYER
    CALL KAI_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

KAI_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $4E
    LD (V_RNG), A
    LD A, 1
    LD (G_FLOOR), A
    LD A, 3
    LD (G_LIVES), A
    CALL KAI_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    CALL KAI_LOAD_FLOOR
    RET

KAI_LOAD_FLOOR:
    XOR A
    LD (G_HAS_KEY), A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD A, 20
    LD (PL_X), A
    LD A, 168
    LD (PL_Y), A
    LD A, 1
    LD (PL_ON_GND), A
    LD A, 40
    LD (PL_INV), A

    LD A, (G_FLOOR)
    DEC A
.fm_m:
    CP 3
    JR C, .fm_ok
    SUB 3
    JR .fm_m
.fm_ok:
    LD HL, DATA_FLOOR_0
    OR A
    JR Z, .fm_cp
    LD HL, DATA_FLOOR_1
    CP 1
    JR Z, .fm_cp
    LD HL, DATA_FLOOR_2
.fm_cp:
    LD DE, RAM_FLOOR
    LD BC, 768
    LDIR
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_FLOOR
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    EI

    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 32
    LDIR
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_FLR
    CALL LOG_PUSH
    RET

EN_INIT_TBL:
    DB 1,  80, 136,  1,  16, 112, 0, $02
    DB 1, 112, 104, $FF, 56, 148, 1, $0D
    DB 1,  64,  72,  1,  16, 104, 2, $07
    DB 1, 100,  40, $FF, 64, 148, 1, $09

KAI_GET_TILE:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND $1F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_FLOOR
    ADD HL, DE
    LD A, (HL)
    RET

KAI_SET_TILE_RC:
    PUSH AF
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
    PUSH HL
    LD DE, RAM_FLOOR
    ADD HL, DE
    POP DE
    POP AF
    LD (HL), A
    PUSH AF
    LD HL, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    POP AF
    OUT (VDP_DATA), A
    EI
    RET

KAI_IS_SOLID:
    CP 1
    RET Z
    CP 2
    RET Z
    CP 3
    RET

KAI_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    ; Horizontal steering with brick-wall collision
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    DEC A
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL KAI_GET_TILE
    CALL KAI_IS_SOLID
    JR Z, .chk_flt
    LD HL, PL_X
    DEC (HL)
    JR .chk_flt
.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_flt
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    ADD A, 8
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL KAI_GET_TILE
    CALL KAI_IS_SOLID
    JR Z, .chk_flt
    LD HL, PL_X
    INC (HL)

.chk_flt:
    ; ========================================================================
    ; AUTHENTIC QUEST OF KI CONTINUOUS LEVITATION (HOLD [Z/SPACE/UP] TO FLOAT!)
    ; No button mashing! Smooth upward buoyancy while held, gentle drift when released!
    ; ========================================================================
    LD A, (V_KEY_FLT)
    OR A
    JR Z, .grav_fall
    ; Floating UP! Accelerate gently upward (-2 per frame, clamped >= -18)
    XOR A
    LD (PL_ON_GND), A
    LD A, (PL_VY)
    SUB 2
    BIT 7, A
    JR Z, .sv_v
    CP $EE                  ; -18 max smooth float climb speed!
    JR NC, .sv_v
    LD A, $EE
    JR .sv_v

.grav_fall:
    ; Released -> gentle low-gravity downward drift (+1 per frame, clamped <= +14)
    LD A, (PL_VY)
    INC A
    BIT 7, A
    JR NZ, .sv_v
    CP 14
    JR C, .sv_v
    LD A, 14
.sv_v:
    LD (PL_VY), A
    ; Integrate Y (PL_VY / 8 pixels per frame; gentle 1..2 px/frame levitation!)
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_Y)
    ADD A, B
    LD (PL_Y), A

    ; Ceiling bounce check when floating UP (PL_VY < 0)
    LD A, (PL_VY)
    BIT 7, A
    JR Z, .chk_land
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL KAI_GET_TILE
    CALL KAI_IS_SOLID
    JR NZ, .chk_items
    LD A, (PL_Y)
    AND $F8
    ADD A, 8
    LD (PL_Y), A
    LD A, 6                 ; Soft Quest of Ki ceiling bounce!
    LD (PL_VY), A
    JR .chk_items

.chk_land:
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL KAI_GET_TILE
    CALL KAI_IS_SOLID
    JR NZ, .in_air
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    JR .chk_items
.in_air:
    XOR A
    LD (PL_ON_GND), A

.chk_items:
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL KAI_GET_TILE
    CP 4
    JR Z, .hit_spike
    CP 5
    JR Z, .got_key
    CP 8
    JP Z, .got_chest
    CP 7
    RET NZ
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_FLOOR
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL KAI_LOAD_FLOOR
    RET

.hit_spike:
    LD A, (PL_INV)
    OR A
    RET NZ
    CALL KAI_HURT
    RET

.got_key:
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD C, A
    XOR A
    CALL KAI_SET_TILE_RC
    LD A, 1
    LD (G_HAS_KEY), A
    LD HL, RAM_FLOOR
    LD DE, 0
.od_lp:
    LD A, (HL)
    CP 6
    JR Z, .od_f
    INC HL
    INC DE
    LD A, D
    CP 3
    JR C, .od_lp
    JR .od_d
.od_f:
    LD (HL), 7
    LD HL, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    LD A, 7
    OUT (VDP_DATA), A
    EI
.od_d:
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_KEY
    CALL LOG_PUSH
    RET

.got_chest:
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND $1F
    LD C, A
    XOR A
    CALL KAI_SET_TILE_RC
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_CHEST
    CALL LOG_PUSH
    RET

KAI_HURT:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .kh_ok
    LD A, 3
.kh_ok:
    LD (G_LIVES), A
    LD A, 20
    LD (PL_X), A
    LD A, 168
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 50
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

KAI_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 4
.ke_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ke_n
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ke_col
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    CP (IX+4)
    JR C, .ke_rev
    CP (IX+5)
    JR C, .ke_col
.ke_rev:
    LD A, (IX+3)
    NEG
    LD (IX+3), A
.ke_col:
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .kdx
    NEG
.kdx:
    CP 6
    JR NC, .ke_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .kdy
    NEG
.kdy:
    CP 6
    JR NC, .ke_n
    LD A, (PL_INV)
    OR A
    JR NZ, .ke_n
    CALL KAI_HURT
.ke_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ke_lp
    RET

KAI_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_p
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (PL_ON_GND)
    OR A
    JR NZ, .k_w
    INC B                   ; Levitating pose!
.k_w:
    LD (HL), B
    INC HL
    LD (HL), $0F
    INC HL
.sk_p:
    LD IX, RAM_ENEMIES
    LD B, 4
.se_lp:
    LD A, (IX+0)
    OR A
    JR Z, .se_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+6)
    ADD A, 4
    LD (HL), A
    INC HL
    LD A, (IX+7)
    LD (HL), A
    INC HL
.se_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .se_lp
    LD (HL), $D0
    RET

KAI_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

KAI_INIT_SIDE_PANEL:
    CALL SIDE_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 640
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 640
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 640
    CALL VDP_FILLVM
    EI

    LD A, 1
    LD E, $D1
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 4
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 5
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 7
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 19
    LD E, $71
    CALL SIDE_SET_ROW_COL

    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 24
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 98
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 148
    CALL SIDE_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 4
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_FLOOR
    LD B, 4
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 4
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_KEYST
    LD B, 4
    LD C, 81
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 4
    LD C, 105
    CALL SIDE_DRAW_STR
    LD HL, STR_CTRL
    LD B, 4
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 4
    LD C, 163
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 4
    LD C, 172
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 4
    LD C, 181
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

KAI_DRAW_HUD_STATS:
    LD B, 0
    LD D, 9
    LD C, 40
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 64
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 88
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_FLOOR)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_HAS_KEY)
    OR A
    LD HL, STR_NOKEY
    JR Z, .ek
    LD HL, STR_KEYOK
.ek:
    LD B, 8
    LD C, 89
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_FLT), A
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 5, B                ; HOLD UP = Float!
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_FLT), A
.nu:
    BIT 0, B                ; HOLD SPACE = Float!
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_FLT), A
.ns:
    LD A, 5
    CALL SNSMAT
    BIT 7, A                ; HOLD Z = Float!
    JR NZ, .nj
    LD A, 1
    LD (V_KEY_FLT), A
.nj:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_FLT), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_FLT), A
    RET

{SHARED_SIDE_AND_SYS}

STR_TITLE:  DB "KAI 8X8", 0
STR_BADGE:  DB "[FLOAT]", 0
STR_FLOOR:  DB "FLOOR", 0
STR_SCORE:  DB "SCORE", 0
STR_KEYST:  DB "TOWER KEY", 0
STR_NOKEY:  DB "NEED KEY", 0
STR_KEYOK:  DB "OPEN!", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "QUEST LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R] DRIFT", 0
STR_K2:     DB "HOLD [Z/UP]", 0
STR_K3:     DB "TO FLOAT!", 0

MSG_B1:     DB "> QUEST OF KI", 0
MSG_B2:     DB "> HOLD TO FLOAT", 0
MSG_FLR:    DB "> GET KEY+EXIT", 0
MSG_KEY:    DB "> DOOR OPENED!", 0
MSG_CHEST:  DB "> CHEST +500!", 0
MSG_HIT:    DB "> OUCH! RETRY", 0
MSG_CLEAR:  DB "> FLOOR CLEAR!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/druaga_assets/kai_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/druaga_assets/kai_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/druaga_assets/kai_pct.bin"

    ORG $8000
{floors_block}
"""

def build_druaga_kai():
    for fname, src in [("pj06_druaga.rom", make_druaga_z80()), ("pj06_kai.rom", make_kai_z80())]:
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_druaga_kai()
