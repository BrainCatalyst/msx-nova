#!/usr/bin/env python3
"""
PJ06 Falling Puzzle MSX1 32KB Flat ROM Builder
Builds 2 complete MSX1 SCREEN 2 Falling Puzzle ROMs sharing Bank 2 Proportional Slim HUD
+ 16-byte zero-drop Typewriter Message Log + PSG Sound:
  1) build/pj06_tetris.rom  — 7-Tetromino Tetris with Ghost Piece, NEXT preview, Hard Drop, 1..4 Line Clear
  2) build/pj06_drmario.rom — 3-Color Virus Dr. Mario with 2-segment Capsules, Match-4 H/V Clear & Gravity Cascade
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# Common MSX1 Boot + VDP + Bank 2 Proportional Slim HUD + 16B Typewriter + PSG core
COMMON_HEADER = """
; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000

; --- RAM ($C000-$D4FF) ---
RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 bitmap mirror
RAM_BOARD   EQU $C800       ; 256B board grid (10x16=160B or 8x15=120B)
RAM_MARK    EQU $C900       ; 256B match-4 clear mask (Dr. Mario)
RAM_PNT_BUF EQU $D000       ; 512B 32x16 playfield PNT buffer

; --- Shared Variables ($D200-$D3FF) ---
VAR_BASE    EQU $D200
V_FRAME     EQU $D200
V_RNG       EQU $D201
V_KEY_L     EQU $D202
V_KEY_R     EQU $D203
V_KEY_D     EQU $D204
V_KEY_ROT   EQU $D205
V_KEY_ROT_O EQU $D206
V_KEY_DRP   EQU $D207
V_KEY_DRP_O EQU $D208
V_DAS_L     EQU $D209
V_DAS_R     EQU $D20A

G_SCORE     EQU $D210       ; 2B (units of 10 pts)
G_LINES     EQU $D212       ; Lines (Tetris) or Virus Left (Dr. Mario)
G_LEVEL     EQU $D213
G_DROP_TMR  EQU $D214
G_DROP_SPD  EQU $D215
G_DIRTY     EQU $D216       ; 1 = rebuild & blit PNT
HUD_DIRTY   EQU $D217

; Active Piece / Capsule
P_TYPE      EQU $D218       ; Tetris: 0..6 | Dr.Mario: color1 (0..2)
P_NEXT      EQU $D219       ; Tetris: 0..6 | Dr.Mario: next color1
P_NEXT2     EQU $D21A       ; Dr.Mario: next color2
P_COL2      EQU $D21B       ; Dr.Mario: active color2 (0..2)
P_ROT       EQU $D21C       ; 0..3
P_X         EQU $D21D       ; board col
P_Y         EQU $D21E       ; board row
P_GHOST_Y   EQU $D21F       ; Tetris ghost Y

; PSG
SFX_TMR     EQU $D224
SFX_TYPE    EQU $D225
BGM_TMR     EQU $D226
BGM_IDX     EQU $D227

; 16-Byte Zero-Drop Typewriter Log
TW_ACTIVE   EQU $D228
TW_IDX      EQU $D229
TW_X        EQU $D22A
TW_TMR      EQU $D22B
LOG_BUF_0   EQU $D230       ; 52B
LOG_BUF_1   EQU $D264       ; 52B
LOG_BUF_2   EQU $D298       ; 52B

TMP_0       EQU $D300
TMP_1       EQU $D301
TMP_2       EQU $D302
TMP_3       EQU $D303
TMP_4       EQU $D304
NUM_STR     EQU $D310
"""

COMMON_SUBS = """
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

BLIT_PNT_PLAYFIELD:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; Simple Galois LFSR PRNG -> A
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

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_D), A
    LD (V_KEY_ROT), A
    LD (V_KEY_DRP), A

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
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 5, B                ; UP = Rotate
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_ROT), A
.nu:
    BIT 0, B                ; SPACE = Rotate
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ROT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z = Rotate
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ROT), A
.nz:
    BIT 5, B                ; X = Hard Drop
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_DRP), A
.nx:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 5
    JR Z, .jd
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_ROT), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ROT), A
    RET

; --- Bank 2 Proportional Slim Font HUD & 16B Typewriter ---
HUD_INIT_STATIC:
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR
    DI
    LD A, $E1
    LD HL, VRAM_PCT2
    LD BC, 2048
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 6*256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM

    LD A, $FF
    LD C, 0
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 33
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 56
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 63
    CALL HUD_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 196
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_KEY_GUIDE
    LD B, 8
    LD C, 57
    CALL HUD_DRAW_STR

    LD HL, RAM_HUD_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HLINE:
    PUSH AF
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD B, 32
.hlp:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    DJNZ .hlp
    RET

HUD_CLEAR_STRIP:
.csr:
    PUSH BC
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT + 8
    ADD HL, DE
    LD B, 30
.csc:
    LD (HL), 0
    LD DE, 8
    ADD HL, DE
    DJNZ .csc
    POP BC
    INC C
    DJNZ .csr
    RET

HUD_UPLOAD_ROWS:
    PUSH BC
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    EX DE, HL
    DI
    CALL VDP_SET_WR
    EX DE, HL
    POP AF
    LD C, VDP_DATA
.ur:
    LD B, 0
    OTIR
    DEC A
    JR NZ, .ur
    EI
    RET

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SCORE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_STAT2
    LD B, 136
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_LINES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 178
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_LEVEL
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_LEVEL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_SUBINFO
    LD B, 136
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL PLOT_SLIM_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

PLOT_SLIM_CHAR:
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
    CP 248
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
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD A, B
    AND $F8
    ADD A, L
    LD L, A
    JR NC, .pn
    INC H
.pn:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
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

LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 8
    LD C, 49
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 8
    LD (TW_X), A
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 52
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 52
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 51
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
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    AND $F8
    CP 248
    JR C, .u16
    LD A, 240
.u16:
    LD D, A
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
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
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0F
    JR NZ, .bd
    LD A, (BGM_IDX)
    INC A
    AND 7
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 5
    CALL PSG_OUT
    JR .su
.bd:
    CP 10
    JR NZ, .su
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.su:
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
    LD E, $60
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s1: ; Rotate / move tick
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; Line / Virus Clear chime!
    LD A, 4
    LD E, $24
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

BGM_NOTES:
    DB $A0, $7E, $8E, $97, $8E, $7E, $AA, $97
"""

# ============================================================================
# 1. TETRIS 32KB ROM SOURCE
# ============================================================================
def make_tetris_z80():
    # 7 Tetrominoes x 4 rotations x 4 cells (dx, dy) = 224 bytes!
    # Format per rotation: 8 bytes (dx0, dy0, dx1, dy1, dx2, dy2, dx3, dy3)
    SHAPES = [
        # I (tile 3: Cyan)
        [[(0,1),(1,1),(2,1),(3,1)], [(2,0),(2,1),(2,2),(2,3)], [(0,2),(1,2),(2,2),(3,2)], [(1,0),(1,1),(1,2),(1,3)]],
        # O (tile 4: Yellow)
        [[(1,0),(2,0),(1,1),(2,1)]]*4,
        # T (tile 5: Magenta)
        [[(1,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(2,1),(1,2)], [(1,0),(0,1),(1,1),(1,2)]],
        # S (tile 6: Green)
        [[(1,0),(2,0),(0,1),(1,1)], [(1,0),(1,1),(2,1),(2,2)], [(1,1),(2,1),(0,2),(1,2)], [(0,0),(0,1),(1,1),(1,2)]],
        # Z (tile 7: Red)
        [[(0,0),(1,0),(1,1),(2,1)], [(2,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(1,2),(2,2)], [(1,0),(0,1),(1,1),(0,2)]],
        # J (tile 8: Blue)
        [[(0,0),(0,1),(1,1),(2,1)], [(1,0),(2,0),(1,1),(1,2)], [(0,1),(1,1),(2,1),(2,2)], [(1,0),(1,1),(0,2),(1,2)]],
        # L (tile 9: Orange/DkYel)
        [[(2,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(1,2),(2,2)], [(0,1),(1,1),(2,1),(0,2)], [(0,0),(1,0),(1,1),(1,2)]],
    ]
    shape_lines = []
    for si, rots in enumerate(SHAPES):
        for ri, cells in enumerate(rots):
            vals = ",".join(f"{x},{y}" for x, y in cells)
            shape_lines.append(f"    DB {vals}")
    shape_asm = "\n".join(shape_lines)

    return f"""; PJ06 TETRIS 8x8 — MSX1 SCREEN 2 32KB Flat ROM
{COMMON_HEADER}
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
    ; Hide sprites ($D0)
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p
    CALL PSG_INIT
    EI

    CALL TET_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL TET_RENDER_PNT
    DI
    CALL BLIT_PNT_PLAYFIELD
    EI
.no_pnt:
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    CALL READ_INPUT
    CALL TET_UPDATE
    CALL PSG_UPDATE
    JP MAIN_LOOP

TET_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 159
    LD (HL), 0
    LDIR
    LD A, $53
    LD (V_RNG), A
    LD A, 1
    LD (G_LEVEL), A
    LD A, 36
    LD (G_DROP_SPD), A
    CALL NEXT_RNG
    CALL MOD7
    LD (P_NEXT), A
    CALL TET_SPAWN

    CALL HUD_INIT_STATIC
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

MOD7:
    CP 7
    RET C
    SUB 7
    JR MOD7

TET_SPAWN:
    LD A, (P_NEXT)
    LD (P_TYPE), A
    CALL NEXT_RNG
    CALL MOD7
    LD (P_NEXT), A
    XOR A
    LD (P_ROT), A
    LD (P_Y), A
    LD A, 3
    LD (P_X), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    ; Board topped out -> clean reset in PoC
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 159
    LD (HL), 0
    LDIR
    LD HL, MSG_RESET
    CALL LOG_PUSH
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

TET_UPDATE:
    ; Rotate [Z/SPACE/UP] edge
    LD A, (V_KEY_ROT)
    LD B, A
    LD A, (V_KEY_ROT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ROT_O), A
    LD A, C
    OR A
    JR Z, .chk_drp
    LD A, (P_ROT)
    LD B, A
    INC A
    AND 3
    LD (P_ROT), A
    CALL TET_CHECK_FIT
    JR Z, .rot_ok
    LD A, B
    LD (P_ROT), A
    JR .chk_drp
.rot_ok:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.chk_drp:
    ; Hard Drop [X] edge
    LD A, (V_KEY_DRP)
    LD B, A
    LD A, (V_KEY_DRP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_DRP_O), A
    LD A, C
    OR A
    JR Z, .chk_lr
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .hd_lp
    LD HL, P_Y
    DEC (HL)
    CALL TET_LOCK_AND_CLEAR
    RET

.chk_lr:
    ; Left / Right with crisp DAS repeat
    LD A, (V_KEY_L)
    OR A
    JR Z, .nl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mv_l
    CP 8
    JR C, .chk_r
    AND 3
    JR NZ, .chk_r
.mv_l:
    LD HL, P_X
    DEC (HL)
    CALL TET_CHECK_FIT
    JR Z, .ml_ok
    LD HL, P_X
    INC (HL)
    JR .chk_r
.ml_ok:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_r
.nl:
    XOR A
    LD (V_DAS_L), A

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .nr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mv_r
    CP 8
    JR C, .chk_grav
    AND 3
    JR NZ, .chk_grav
.mv_r:
    LD HL, P_X
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .mr_ok
    LD HL, P_X
    DEC (HL)
    JR .chk_grav
.mr_ok:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_grav
.nr:
    XOR A
    LD (V_DAS_R), A

.chk_grav:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .cg_c
    LD A, 3                 ; Soft drop!
.cg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .gr_ok
    LD HL, P_Y
    DEC (HL)
    CALL TET_LOCK_AND_CLEAR
    RET
.gr_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

; Get pointer to 4 (dx,dy) pairs for current (P_TYPE, P_ROT) -> IX
GET_SHAPE_IX:
    LD A, (P_TYPE)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (P_ROT)
    ADD A, B                ; type*4 + rot (0..27)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *8
    LD DE, TET_SHAPES
    ADD HL, DE
    PUSH HL
    POP IX
    RET

; Check if current piece at (P_X, P_Y, P_ROT) fits in 10x16 RAM_BOARD. Returns Z=fits, NZ=blocked.
TET_CHECK_FIT:
    CALL GET_SHAPE_IX
    LD B, 4
.cf_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    CP 10                   ; Also catches negative wrap (>= 10)!
    JR NC, .cf_no
    LD C, A                 ; col 0..9
    LD A, (P_Y)
    ADD A, (IX+1)
    CP 16
    JR NC, .cf_no
    ; RAM_BOARD + row*10 + col
    LD E, A
    ADD A, A                ; *2
    LD D, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, D                ; *10
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .cf_no
    INC IX
    INC IX
    DJNZ .cf_lp
    XOR A
    RET
.cf_no:
    OR 1
    RET

TET_LOCK_AND_CLEAR:
    CALL GET_SHAPE_IX
    LD A, (P_TYPE)
    ADD A, 3                ; tile 3..9
    LD (TMP_0), A
    LD B, 4
.lk_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .lk_lp

    ; Check full lines (rows 0..15)
    XOR A
    LD (TMP_1), A           ; cleared count
    LD D, 15                ; start from bottom row 15
.cl_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E                ; row*10
    LD L, A
    LD H, RAM_BOARD / 256
    LD B, 10
.cl_chk:
    LD A, (HL)
    OR A
    JR Z, .cl_next
    INC HL
    DJNZ .cl_chk
    ; Row D is FULL! Shift rows 0..D-1 down by 1!
    LD HL, TMP_1
    INC (HL)
    LD A, D
    OR A
    JR Z, .cl_top0
    LD E, A                 ; E = row to shift into
.sh_row:
    ; Copy 10 bytes from row E-1 to row E (preserving D and E)
    PUSH BC
    PUSH DE
    LD A, E
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, RAM_BOARD / 256   ; DE = dst
    SUB 10
    LD L, A
    LD H, RAM_BOARD / 256   ; HL = src
    LD BC, 10
    LDIR
    POP DE
    POP BC
    DEC E
    JR NZ, .sh_row
.cl_top0:
    LD HL, RAM_BOARD
    LD B, 10
.z0: LD (HL), 0
    INC HL
    DJNZ .z0
    JR .cl_row              ; re-check same row D!
.cl_next:
    LD A, D
    OR A
    JR Z, .cl_done
    DEC D
    JR .cl_row

.cl_done:
    LD A, (TMP_1)
    OR A
    JR Z, .no_clr
    ; Update lines & score!
    LD B, A
    LD A, (G_LINES)
    ADD A, B
    LD (G_LINES), A
    LD HL, (G_SCORE)
    LD E, B
    LD D, 0
    SLA E
    SLA E
    SLA E                   ; lines * 8 -> +80 pts/line
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, B
    CP 4
    LD HL, MSG_TETRIS
    JR Z, .cl_msg
    LD HL, MSG_LINE
.cl_msg:
    CALL LOG_PUSH
    JR .do_sp
.no_clr:
    LD A, 2
    CALL PLAY_SFX
.do_sp:
    CALL TET_SPAWN
    RET

; Render 32x16 RAM_PNT_BUF (Left info panel + Center 10x16 Well + Ghost + Active + Right NEXT panel!)
TET_RENDER_PNT:
    ; Clear PNT buf to 0
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Draw Well Walls (col 10 & col 21) and Board Cells (cols 11..20)
    LD HL, RAM_BOARD
    LD DE, RAM_PNT_BUF + 10
    LD B, 16
.rp_r:
    PUSH BC
    LD A, 2                 ; Wall
    LD (DE), A
    INC DE
    LD B, 10
.rp_c:
    LD A, (HL)
    OR A
    JR NZ, .rp_blk
    LD A, 1                 ; Subtle well grid dot
.rp_blk:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .rp_c
    LD A, 2                 ; Right Wall
    LD (DE), A
    EX DE, HL
    LD BC, 21               ; next row col 10 (32 - 11 = 21)
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .rp_r

    ; Compute Ghost Piece Y!
    LD A, (P_Y)
    PUSH AF
.gh_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .gh_lp
    LD HL, P_Y
    DEC (HL)
    LD A, (HL)
    LD (P_GHOST_Y), A
    POP AF
    LD (P_Y), A

    ; Draw Ghost Piece (tile 10)
    LD A, (P_GHOST_Y)
    LD (TMP_4), A
    LD A, 10
    CALL TET_STAMP_PIECE

    ; Draw Active Piece (tile P_TYPE+3)
    LD A, (P_Y)
    LD (TMP_4), A
    LD A, (P_TYPE)
    ADD A, 3
    CALL TET_STAMP_PIECE

    ; Draw Right NEXT Preview Box (cols 23..28, rows 2..7)
    LD HL, RAM_PNT_BUF + 2*32 + 23
    LD (HL), 13
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 14
    LD B, 4
    LD HL, RAM_PNT_BUF + 3*32 + 23
.nb_v:
    LD (HL), 12
    LD DE, 5
    ADD HL, DE
    LD (HL), 12
    LD DE, 27
    ADD HL, DE
    DJNZ .nb_v
    LD HL, RAM_PNT_BUF + 7*32 + 23
    LD (HL), 15
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 16

    ; Stamp NEXT Piece inside preview box at (col 24, row 3)!
    LD A, (P_NEXT)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; type * 32 (rot 0)
    LD DE, TET_SHAPES
    ADD HL, DE
    PUSH HL
    POP IX
    LD A, (P_NEXT)
    ADD A, 3
    LD (TMP_0), A
    LD B, 4
.nx_lp:
    LD A, (IX+1)
    ADD A, 3                ; row 3..6
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *32
    LD A, (IX+0)
    ADD A, 24               ; col 24..27
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .nx_lp
    RET

; Stamp current piece at (P_X, TMP_4) with tile A into RAM_PNT_BUF (offset col +11)
TET_STAMP_PIECE:
    LD (TMP_0), A
    CALL GET_SHAPE_IX
    LD B, 4
.st_lp:
    LD A, (TMP_4)
    ADD A, (IX+1)
    CP 16
    JR NC, .st_n
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (P_X)
    ADD A, (IX+0)
    ADD A, 11
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.st_n:
    INC IX
    INC IX
    DJNZ .st_lp
    RET

{COMMON_SUBS}

STR_TITLE:     DB "TETRIS 8X8", 0
STR_BADGE:     DB "[60FPS]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_STAT2:     DB "LINES", 0
STR_LEVEL:     DB "LEVEL", 0
STR_SUBINFO:   DB "NEXT PIECE ->", 0
STR_KEY_GUIDE: DB "[L/R]MOVE  [Z/UP]ROTATE  [D]SOFT  [X]HARD DROP", 0

MSG_B1:        DB "> TETRIS 8X8 (MSX1 SCREEN 2) READY.", 0
MSG_B2:        DB "> GHOST PIECE & NEXT PREVIEW ACTIVE.", 0
MSG_B3:        DB "> CLEAR 4 LINES AT ONCE FOR TETRIS BONUS!", 0
MSG_LINE:      DB "> LINE CLEARED! KEEP STACKING CLEAN!", 0
MSG_TETRIS:    DB "> TETRIS!! 4 LINES CLEARED! HUGE BONUS!", 0
MSG_RESET:     DB "> WELL FULL! BOARD CLEARED FOR NEXT RUN.", 0

TET_SHAPES:
{shape_asm}

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/puzzle_assets/tet_pgt.bin"
DATA_PCT:
    INCBIN "build/puzzle_assets/tet_pct.bin"
"""

# ============================================================================
# 2. DR. MARIO 32KB ROM SOURCE
# ============================================================================
def make_drmario_z80():
    # Bottle: 8 cols x 15 rows (RAM_BOARD[row*8 + col], 120 bytes)
    # Values: 0=empty, 3=RedVirus, 4=YelVirus, 5=CynVirus, 6=RedCap, 7=YelCap, 8=CynCap
    # Color ID = (val - 3) % 3  -> 0=Red, 1=Yel, 2=Cyan!
    return f"""; PJ06 DR. MARIO 8x8 — MSX1 SCREEN 2 32KB Flat ROM
{COMMON_HEADER}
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
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p
    CALL PSG_INIT
    EI

    CALL DRM_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL DRM_RENDER_PNT
    DI
    CALL BLIT_PNT_PLAYFIELD
    EI
.no_pnt:
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    CALL READ_INPUT
    CALL DRM_UPDATE
    CALL PSG_UPDATE
    JP MAIN_LOOP

MOD3:
    CP 3
    RET C
    SUB 3
    JR MOD3

DRM_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $7D
    LD (V_RNG), A
    LD A, 1
    LD (G_LEVEL), A
    LD A, 34
    LD (G_DROP_SPD), A
    CALL DRM_SETUP_STAGE
    CALL HUD_INIT_STATIC
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

DRM_SETUP_STAGE:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 119
    LD (HL), 0
    LDIR
    ; Spawn 10 + Level*2 Viruses in rows 6..14
    LD A, (G_LEVEL)
    ADD A, A
    ADD A, 8
    LD (G_LINES), A         ; G_LINES = VIRUS LEFT!
    LD B, A
.sv_lp:
    PUSH BC
.sv_try:
    CALL NEXT_RNG
    AND 7
    LD C, A                 ; col 0..7
    CALL NEXT_RNG
    AND 7
    ADD A, 7                ; row 7..14
    ADD A, A
    ADD A, A
    ADD A, A                ; *8
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .sv_try
    CALL NEXT_RNG
    CALL MOD3
    ADD A, 3                ; tile 3, 4, 5 (Red/Yel/Cyan Virus)
    LD (HL), A
    POP BC
    DJNZ .sv_lp

    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT2), A
    CALL DRM_SPAWN
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

DRM_SPAWN:
    LD A, (P_NEXT)
    LD (P_TYPE), A
    LD A, (P_NEXT2)
    LD (P_COL2), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT2), A
    XOR A
    LD (P_ROT), A           ; 0=Horizontal (col1 at X,Y; col2 at X+1,Y), 1=Vertical (col1 at X,Y; col2 at X,Y-1)
    LD (P_Y), A
    LD A, 3
    LD (P_X), A
    CALL DRM_CHECK_FIT
    JR Z, .sp_o
    ; Bottle full -> restart stage
    CALL DRM_SETUP_STAGE
    LD HL, MSG_RESET
    CALL LOG_PUSH
.sp_o:
    LD A, 1
    LD (G_DIRTY), A
    RET

; Check if 2-cell capsule at (P_X, P_Y, P_ROT) fits in 8x15 bottle. Z=fits, NZ=blocked.
DRM_CHECK_FIT:
    ; Cell 1: (P_X, P_Y)
    LD A, (P_X)
    CP 8
    JR NC, .dc_no
    LD B, A
    LD A, (P_Y)
    CP 15
    JR NC, .dc_no
    CALL DRM_CELL_FREE
    JR NZ, .dc_no

    ; Cell 2: depends on P_ROT & 1 (0=X+1,Y; 1=X,Y-1)
    LD A, (P_ROT)
    AND 1
    JR NZ, .dc_v
    LD A, (P_X)
    INC A
    CP 8
    JR NC, .dc_no
    LD B, A
    LD A, (P_Y)
    CALL DRM_CELL_FREE
    RET
.dc_v:
    LD A, (P_Y)
    OR A
    JR Z, .dc_ok            ; top cell above bottle neck allowed on row 0
    DEC A
    LD B, A
    LD A, (P_X)
    LD C, A
    LD A, B
    LD B, C
    CALL DRM_CELL_FREE
    RET
.dc_ok:
    XOR A
    RET
.dc_no:
    OR 1
    RET

; B=col (0..7), A=row (0..14) -> Z if RAM_BOARD[row*8+col]==0
DRM_CELL_FREE:
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    RET

DRM_UPDATE:
    ; Rotate [Z/SPACE/UP]: toggles H <-> V and swaps colors every 2 rotations!
    LD A, (V_KEY_ROT)
    LD B, A
    LD A, (V_KEY_ROT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ROT_O), A
    LD A, C
    OR A
    JR Z, .d_drp
    LD A, (P_ROT)
    LD B, A
    INC A
    AND 3
    LD (P_ROT), A
    CALL DRM_CHECK_FIT
    JR Z, .dr_ok
    LD A, B
    LD (P_ROT), A
    JR .d_drp
.dr_ok:
    ; Swap colors on even transitions (full 4-way capsule rotation!)
    LD A, (P_ROT)
    AND 1
    JR NZ, .dr_snd
    LD A, (P_TYPE)
    LD B, A
    LD A, (P_COL2)
    LD (P_TYPE), A
    LD A, B
    LD (P_COL2), A
.dr_snd:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.d_drp:
    ; Hard drop [X]
    LD A, (V_KEY_DRP)
    LD B, A
    LD A, (V_KEY_DRP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_DRP_O), A
    LD A, C
    OR A
    JR Z, .d_lr
.dhd:
    LD HL, P_Y
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dhd
    LD HL, P_Y
    DEC (HL)
    CALL DRM_LOCK_AND_MATCH
    RET

.d_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .dnl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .dml
    CP 8
    JR C, .dnr_c
    AND 3
    JR NZ, .dnr_c
.dml:
    LD HL, P_X
    DEC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dmlo
    LD HL, P_X
    INC (HL)
    JR .dnr_c
.dmlo:
    LD A, 1
    LD (G_DIRTY), A
    JR .dnr_c
.dnl:
    XOR A
    LD (V_DAS_L), A

.dnr_c:
    LD A, (V_KEY_R)
    OR A
    JR Z, .dnr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .dmr
    CP 8
    JR C, .dgrav
    AND 3
    JR NZ, .dgrav
.dmr:
    LD HL, P_X
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dmro
    LD HL, P_X
    DEC (HL)
    JR .dgrav
.dmro:
    LD A, 1
    LD (G_DIRTY), A
    JR .dgrav
.dnr:
    XOR A
    LD (V_DAS_R), A

.dgrav:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .dg_c
    LD A, 3
.dg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dg_o
    LD HL, P_Y
    DEC (HL)
    CALL DRM_LOCK_AND_MATCH
    RET
.dg_o:
    LD A, 1
    LD (G_DIRTY), A
    RET

; Lock capsule into RAM_BOARD, then loop Match-4 Clear + Gravity Cascade!
DRM_LOCK_AND_MATCH:
    ; Cell 1: P_TYPE + 6 (capsule tile 6..8)
    LD A, (P_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (P_X)
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (P_TYPE)
    ADD A, 6
    LD (HL), A

    ; Cell 2
    LD A, (P_ROT)
    AND 1
    JR NZ, .lk_v
    INC HL
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A
    JR .match_loop
.lk_v:
    LD A, (P_Y)
    OR A
    JR Z, .match_loop
    LD A, L
    SUB 8
    LD L, A
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A

.match_loop:
    ; Clear RAM_MARK (120 bytes)
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 119
    LD (HL), 0
    LDIR
    XOR A
    LD (TMP_0), A           ; match found flag

    ; --- Scan Horizontal 4-in-a-row (rows 0..14, cols 0..4) ---
    LD D, 0                 ; row
.mh_r:
    LD E, 0                 ; col
.mh_c:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    CALL GET_CELL_COL       ; A = 0..2 or $FF if empty
    CP $FF
    JR Z, .mh_nc
    LD B, A                 ; target color
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    ; 4-IN-A-ROW HORIZONTAL! Mark 4 cells in RAM_MARK!
    LD H, RAM_MARK / 256
    LD (HL), 1
    DEC L
    LD (HL), 1
    DEC L
    LD (HL), 1
    DEC L
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.mh_nc:
    INC E
    LD A, E
    CP 5
    JR C, .mh_c
    INC D
    LD A, D
    CP 15
    JR C, .mh_r

    ; --- Scan Vertical 4-in-a-row (rows 0..11, cols 0..7) ---
    LD D, 0
.mv_r:
    LD E, 0
.mv_c:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    CALL GET_CELL_COL
    CP $FF
    JR Z, .mv_nc
    LD B, A
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    ; 4-IN-A-ROW VERTICAL!
    LD H, RAM_MARK / 256
    LD (HL), 1
    LD A, L
    SUB 8
    LD L, A
    LD (HL), 1
    SUB 8
    LD L, A
    LD (HL), 1
    SUB 8
    LD L, A
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.mv_nc:
    INC E
    LD A, E
    CP 8
    JR C, .mv_c
    INC D
    LD A, D
    CP 12
    JR C, .mv_r

    ; Any matches?
    LD A, (TMP_0)
    OR A
    JP Z, .match_done

    ; Clear marked cells & count cleared viruses!
    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 120
.clr_lp:
    LD A, (DE)
    OR A
    JR Z, .clr_n
    LD A, (HL)
    CP 6                    ; 3..5 = Virus!
    JR NC, .clr_cap
    LD A, (G_LINES)
    OR A
    JR Z, .clr_cap
    DEC A
    LD (G_LINES), A
.clr_cap:
    LD (HL), 0
.clr_n:
    INC HL
    INC DE
    DJNZ .clr_lp

    ; Gravity Cascade: drop unsupported capsules (tiles 6..8) down!
.grav_pass:
    XOR A
    LD (TMP_1), A
    LD L, 111               ; row 13 col 7 down to 0
.gp_lp:
    LD H, RAM_BOARD / 256
    LD A, (HL)
    CP 6                    ; Capsule? (Viruses 3..5 stay floating!)
    JR C, .gp_n
    LD B, A
    LD A, L
    ADD A, 8
    LD E, A
    LD D, RAM_BOARD / 256
    LD A, (DE)
    OR A
    JR NZ, .gp_n
    LD A, B
    LD (DE), A
    LD (HL), 0
    LD A, 1
    LD (TMP_1), A
.gp_n:
    LD A, L
    OR A
    JR Z, .gp_end
    DEC L
    JR .gp_lp
.gp_end:
    LD A, (TMP_1)
    OR A
    JR NZ, .grav_pass

    ; Award score & log, then loop for chain combos!
    LD HL, (G_SCORE)
    LD DE, 20               ; +200 pts!
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_MATCH
    CALL LOG_PUSH
    JP .match_loop

.match_done:
    ; Check Stage Clear (VIRUS == 0)!
    LD A, (G_LINES)
    OR A
    JR NZ, .do_sp
    LD HL, G_LEVEL
    INC (HL)
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL DRM_SETUP_STAGE
    RET
.do_sp:
    CALL DRM_SPAWN
    RET

; Input HL -> RAM_BOARD cell; Output A = 0(Red), 1(Yel), 2(Cyn), or $FF(empty)
GET_CELL_COL:
    LD A, (HL)
    OR A
    JR Z, .gc_e
    SUB 3
    CP 3
    RET C
    SUB 3
    RET
.gc_e:
    LD A, $FF
    RET

DRM_RENDER_PNT:
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Bottle Neck at row 0 (cols 13 & 18)
    LD A, 2
    LD (RAM_PNT_BUF + 13), A
    LD (RAM_PNT_BUF + 18), A
    LD (RAM_PNT_BUF + 11), A
    LD (RAM_PNT_BUF + 12), A
    LD (RAM_PNT_BUF + 19), A
    LD (RAM_PNT_BUF + 20), A

    ; Draw 8x15 Bottle (rows 1..15, cols 12..19; walls at col 11 & 20)
    LD HL, RAM_BOARD
    LD DE, RAM_PNT_BUF + 32 + 11
    LD B, 15
.dr_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 8
.dr_c:
    LD A, (HL)
    OR A
    JR NZ, .dr_v
    LD A, 1
.dr_v:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .dr_c
    LD A, 2
    LD (DE), A
    EX DE, HL
    LD BC, 23
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .dr_r

    ; Stamp Active 2-Segment Capsule
    LD A, (P_Y)
    INC A                   ; screen row 1..15
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (P_X)
    ADD A, 12
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (P_TYPE)
    ADD A, 6
    LD (HL), A

    LD A, (P_ROT)
    AND 1
    JR NZ, .ds_v
    INC HL
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A
    JR .ds_panels
.ds_v:
    LD DE, 32
    OR A
    SBC HL, DE
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A

.ds_panels:
    ; Left Panel: 3 Virus Specimen Display (col 4, rows 4, 7, 10)
    LD A, 3
    LD (RAM_PNT_BUF + 4*32 + 4), A
    LD A, 4
    LD (RAM_PNT_BUF + 7*32 + 4), A
    LD A, 5
    LD (RAM_PNT_BUF + 10*32 + 4), A

    ; Right Panel: NEXT Capsule Preview Box (cols 23..28, rows 3..6)
    LD HL, RAM_PNT_BUF + 3*32 + 23
    LD (HL), 13
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 14
    LD HL, RAM_PNT_BUF + 4*32 + 23
    LD (HL), 12
    LD A, (P_NEXT)
    ADD A, 6
    LD (RAM_PNT_BUF + 4*32 + 25), A
    LD A, (P_NEXT2)
    ADD A, 6
    LD (RAM_PNT_BUF + 4*32 + 26), A
    LD A, 12
    LD (RAM_PNT_BUF + 4*32 + 28), A
    LD HL, RAM_PNT_BUF + 5*32 + 23
    LD (HL), 15
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 16
    RET

{COMMON_SUBS}

STR_TITLE:     DB "DR. NOVA 8X8", 0
STR_BADGE:     DB "[60FPS]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_STAT2:     DB "VIRUS", 0
STR_LEVEL:     DB "STAGE", 0
STR_SUBINFO:   DB "NEXT CAPSULE ->", 0
STR_KEY_GUIDE: DB "[L/R]MOVE  [Z/UP]ROTATE  [D]FAST  [X]DROP", 0

MSG_B1:        DB "> DR. NOVA 8X8 (MSX1 SCREEN 2) READY.", 0
MSG_B2:        DB "> LINE UP 4 OF THE SAME COLOR TO CLEAR!", 0
MSG_B3:        DB "> ERADICATE ALL RED/YEL/CYAN VIRUSES!", 0
MSG_MATCH:     DB "> 4-IN-A-ROW MATCH! VIRUS CLEARED! +200!", 0
MSG_CLEAR:     DB "> ALL VIRUSES CLEARED! ADVANCING STAGE!", 0
MSG_RESET:     DB "> BOTTLE FULL! RESTARTING STAGE.", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/puzzle_assets/drm_pgt.bin"
DATA_PCT:
    INCBIN "build/puzzle_assets/drm_pct.bin"
"""

def build_puzzle_all():
    for fname, src in [("pj06_tetris.rom", make_tetris_z80()), ("pj06_drmario.rom", make_drmario_z80())]:
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_puzzle_all()
