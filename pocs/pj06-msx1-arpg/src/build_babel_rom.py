#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — TOWER OF BABEL 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Full-Height 24-Row Left 22x24 Vertical Tower + Right 10x24 3-Bank Information Panel!
Authentic Namco Tower of Babel mechanics:
  - NO jumping: walk into 1-tile-high L-Blocks/steps to step up automatically; build staircases!
  - Lift, carry overhead, stack, & drop golden L-Blocks [Z/X/SPACE]
  - Gravity on L-Blocks (drop onto Batas Guardians to crush them for +200!)
  - Climbing emerald vines, Stamina Power counter, Sacred Crystals, Instant Retry [R], 3 tall 22x24 floors!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# Reuse the exact proven 3-bank Right-Side Panel (cols 22..31, tiles 32..111 per bank) from PJ06 #7!
SHARED_SIDE_AND_SYS = """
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
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    CP 4
    JR Z, .s4
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Lift/Place L-Block
    LD A, 4
    LD E, $50
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3: ; Crystal / Clear fanfare
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4: ; Step up 1-block stair
    LD A, 4
    LD E, $68
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 7
    CALL PSG_OUT
    RET
.s6: ; Typewriter tick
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

# 3 Tall Vertical 22x24 Babylonian Tower Floors (cols 0..21 playable/border, cols 22..31 = Right Side Panel!)
# Legend: '.'=0 empty, '#'=1 masonry, 'L'=2 L-Block, 'H'=3 vine, 'D'=4 Exit Door, 'C'=5 Crystal, '='=6 Pillar, 'P'=Indy, 'B'=Batas
FLOORS = [
    # Floor 1: STAIR OF BABEL — Build 2-step L-Stone staircases at bottom AND summit!
    [
        "======================",
        "=....................=",
        "=................D...=",
        "=..............#####.=",
        "=..............#.....=",
        "=.....L..L..L..#.....=",
        "=....H##########.....=",
        "=....H...............=",
        "=....H......C........=",
        "=....H...L..B........=",
        "=....##########H.....=",
        "=..............H.....=",
        "=..............H.....=",
        "=......L....L..H.....=",
        "=....H##########.....=",
        "=....H...............=",
        "=....H...............=",
        "=....H..L............=",
        "=..#######...........=",
        "=..............#####.=",
        "=..............#.....=",
        "=..P..L..L..L..#.....=",
        "=####################=",
        "======================",
    ],
    # Floor 2: TWIN PILLARS (Every vine H pierces its upper platform cleanly!)
    [
        "======================",
        "=....................=",
        "=...D................=",
        "=.#####..............=",
        "=.....#..............=",
        "=.....#...L..........=",
        "=.....#######H.......=",
        "=............H.......=",
        "=......C.....H.......=",
        "=......L..B..H.......=",
        "=...H#########.......=",
        "=...H................=",
        "=...H.........L......=",
        "=...H......######....=",
        "=...H......#.........=",
        "=...H..L...#.........=",
        "=.########.#.........=",
        "=..........#...B.....=",
        "=..........######H...=",
        "=................H...=",
        "=....L......L....H...=",
        "=.P..L......L....H...=",
        "=####################=",
        "======================",
    ],
    # Floor 3: HANGING GARDENS (Every vine H pierces its upper platform cleanly!)
    [
        "======================",
        "=....................=",
        "=.........D..........=",
        "=.......#####........=",
        "=....................=",
        "=....L.........L.....=",
        "=..H####.....####H...=",
        "=..H.............H...=",
        "=..H....C...C....H...=",
        "=..H....B........H...=",
        "=..H..#########..H...=",
        "=..H.............H...=",
        "=..H..L.......L..H...=",
        "=.#####H.....H#####..=",
        "=......H.....H.......=",
        "=......H..B..H.......=",
        "=......H#####H.......=",
        "=......H.....H.......=",
        "=...L..H.....H..L....=",
        "=.#####H.....H#####..=",
        "=......H.....H.......=",
        "=..P...H.L.L.H.......=",
        "=####################=",
        "======================",
    ],
]

def encode_floors():
    # Each floor: 16B header (pl_x, pl_y, en_cnt, en0_x, en0_y, en1_x, en1_y, pad...) + 768B full 32x24 PNT!
    ch_map = {'.': 0, '#': 1, 'L': 2, 'H': 3, 'D': 4, 'C': 5, '=': 6, 'P': 0, 'B': 0}
    out = bytearray()
    for fi, rows in enumerate(FLOORS):
        assert len(rows) == 24
        pl_x, pl_y = 24, 168
        enemies = []
        pnt = bytearray(768)
        for r, line in enumerate(rows):
            assert len(line) == 22, f"Floor {fi} row {r} len={len(line)}"
            for c, ch in enumerate(line):
                if ch == 'P':
                    pl_x, pl_y = c * 8, r * 8
                elif ch == 'B':
                    enemies.append((c * 8, r * 8))
                pnt[r*32 + c] = ch_map[ch]
            # Right 10-col 3-bank Side Panel tiles (32..111 per bank)
            rib = r & 7
            base_tid = 32 + rib * 10
            for c in range(10):
                pnt[r*32 + 22 + c] = base_tid + c
        hdr = bytearray(16)
        hdr[0] = pl_x
        hdr[1] = pl_y
        hdr[2] = min(2, len(enemies))
        for ei in range(2):
            if ei < len(enemies):
                hdr[3 + ei*2] = enemies[ei][0]
                hdr[4 + ei*2] = enemies[ei][1]
        out.extend(hdr)
        out.extend(pnt)
    return bytes(out)

def make_babel_z80():
    return f"""; PJ06 BABEL 8x8 — Full-Height 24-Row Vertical Tower + Right 3-Bank Side Panel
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

RAM_PGT_MIR EQU $C000       ; 6KB 3-bank side-panel mirror ($C000..$D7FF)
RAM_FLOOR   EQU $D800       ; 768B active 32x24 tower PNT ($D800..$DAFF)
RAM_SAT_BUF EQU $DB00       ; 48B SAT buffer
RAM_ENEMIES EQU $DB40       ; 2 Batas x 8B (active, x, y, dx, pad...)

VAR_BASE    EQU $DC00
V_FRAME     EQU $DC00
V_RNG       EQU $DC01
V_KEY_L     EQU $DC02
V_KEY_R     EQU $DC03
V_KEY_U     EQU $DC04
V_KEY_D     EQU $DC05
V_KEY_ACT   EQU $DC06       ; Z/X/SPACE = Lift / Place L-Block
V_KEY_RETRY EQU $DC07       ; R = Retry Floor
V_OLD_ACT   EQU $DC08
V_OLD_RETRY EQU $DC09

PL_X        EQU $DC10
PL_Y        EQU $DC11
PL_DIR      EQU $DC12       ; 0=Right, 1=Left
PL_CARRY    EQU $DC13       ; 1=Carrying L-Block overhead!
PL_STATE    EQU $DC14       ; 0=Walk, 1=Vine, 2=Fall
GRAV_TMR    EQU $DC15
STEP_CD     EQU $DC16       ; Smooth rhythm cooldown for stair step-up

G_FLOOR     EQU $DC20       ; 0..2
G_POWER     EQU $DC21       ; 0..64 stamina
G_LIVES     EQU $DC22
G_SCORE     EQU $DC24
HUD_DIRTY   EQU $DC26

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

    ; Load crisp Babylonian 8x8 tile patterns into ALL 3 banks (Bank 0..2)!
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

    CALL BAB_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL BAB_BUILD_SAT
    DI
    CALL BAB_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL BAB_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL BAB_CHECK_RETRY
    CALL BAB_UPDATE_PLAYER
    CALL BAB_UPDATE_GRAVITY
    CALL BAB_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

BAB_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $011F
    LD (HL), 0
    LDIR
    LD A, $3C
    LD (V_RNG), A
    LD A, 3
    LD (G_LIVES), A
    XOR A
    LD (G_FLOOR), A
    CALL BAB_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    CALL BAB_LOAD_FLOOR
    RET

BAB_LOAD_FLOOR:
    XOR A
    LD (PL_CARRY), A
    LD (PL_DIR), A
    LD (PL_STATE), A
    LD (GRAV_TMR), A
    LD A, 64
    LD (G_POWER), A

    ; Floor ptr = DATA_FLOORS + G_FLOOR * 784
    LD HL, DATA_FLOORS
    LD A, (G_FLOOR)
    OR A
    JR Z, .fl_p
    LD B, A
    LD DE, 784
.fl_lp:
    ADD HL, DE
    DJNZ .fl_lp
.fl_p:
    LD A, (HL)
    LD (PL_X), A
    INC HL
    LD A, (HL)
    LD (PL_Y), A
    INC HL
    LD A, (HL)
    LD B, A
    INC HL
    LD IX, RAM_ENEMIES
    LD C, 2
.en_i:
    LD A, B
    OR A
    JR Z, .en_z
    DEC B
    LD (IX+0), 1
    LD A, (HL)
    LD (IX+1), A
    INC HL
    LD A, (HL)
    LD (IX+2), A
    INC HL
    LD (IX+3), 1        ; dx = +1
    JR .en_n
.en_z:
    LD (IX+0), 0
    INC HL
    INC HL
.en_n:
    LD DE, 8
    ADD IX, DE
    DEC C
    JR NZ, .en_i
    LD DE, 9
    ADD HL, DE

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

    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_FLR
    CALL LOG_PUSH
    RET

; Helper: GET_TILE_RC(B=col 0..21, C=row 0..23) -> A=tile (preserves BC)
GET_TILE_RC:
    LD A, C
    CP 24
    JR C, .gt1
    LD A, 6
    RET
.gt1:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 31
    ADD A, L
    LD L, A
    LD DE, RAM_FLOOR
    ADD HL, DE
    LD A, (HL)
    RET

; Helper: SET_TILE_RC(B=col, C=row, A=tile)
SET_TILE_RC:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 31
    ADD A, L
    LD L, A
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

; Helper: IS_SOLID(A) -> Z if solid (1=Masonry, 2=L-Stone |_, 7=L-Stone _|, 6=Pillar)
IS_SOLID:
    CP 1
    RET Z
    CP 2
    RET Z
    CP 7
    RET Z
    CP 6
    RET

; Helper: IS_LSTONE(A) -> Z if L-Stone (2 or 7)
IS_LSTONE:
    CP 2
    RET Z
    CP 7
    RET

BAB_CHECK_RETRY:
    LD A, (V_KEY_RETRY)
    LD B, A
    LD A, (V_OLD_RETRY)
    LD C, A
    LD A, B
    LD (V_OLD_RETRY), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD HL, MSG_RETRY
    CALL LOG_PUSH
    CALL BAB_LOAD_FLOOR
    RET

BAB_PLAYER_DIE:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_o
    LD A, 3
.pd_o:
    LD (G_LIVES), A
    LD HL, MSG_DIE
    CALL LOG_PUSH
    CALL BAB_LOAD_FLOOR
    RET

BAB_UPDATE_PLAYER:
    LD A, (STEP_CD)
    OR A
    JR Z, .nsc
    DEC A
    LD (STEP_CD), A
.nsc:
    ; Compute Indy center tile (B=tx, C=ty)
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A

    ; 1) Crystal / Exit Arch pickup check!
    CALL GET_TILE_RC
    CP 5
    JR NZ, .chk_door
    XOR A
    CALL SET_TILE_RC
    LD A, 64
    LD (G_POWER), A
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_CRYS
    CALL LOG_PUSH
    JR .chk_grav
.chk_door:
    CP 4
    JR NZ, .chk_grav
    ; FLOOR CLEAR!
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, (G_FLOOR)
    INC A
    CP 3
    JR C, .fl_o
    XOR A
.fl_o:
    LD (G_FLOOR), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CLR
    CALL LOG_PUSH
    CALL BAB_LOAD_FLOOR
    RET

.chk_grav:
    ; Supported if center OR feet touch Vine (3), OR aligned to 8px Y with Solid/Vine below!
    CALL GET_TILE_RC
    CP 3
    JR Z, .on_supp
    PUSH BC
    LD A, (PL_Y)
    ADD A, 7
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    POP BC
    CP 3
    JR Z, .on_supp
    LD A, (PL_Y)
    AND 7
    JR NZ, .do_fall
    INC C
    CALL GET_TILE_RC
    DEC C
    CP 1
    JR Z, .on_supp
    CP 2
    JR Z, .on_supp
    CP 7
    JR Z, .on_supp
    CP 3
    JR Z, .on_supp
    CP 6
    JR Z, .on_supp

.do_fall:
    LD A, 2
    LD (PL_STATE), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    ADD A, 2
    CP 176
    JR C, .fy_s
    LD A, 176
.fy_s:
    LD (PL_Y), A
    RET

.on_supp:
    XOR A
    LD (PL_STATE), A

    ; 2) L-Stone Lift / Place / Stack ([Z/X/SPACE] edge-triggered!)
    LD A, (V_KEY_ACT)
    LD D, A
    LD A, (V_OLD_ACT)
    LD E, A
    LD A, D
    LD (V_OLD_ACT), A
    OR A
    JR Z, .mv_ud
    LD A, E
    OR A
    JR NZ, .mv_ud
    CALL BAB_LBLOCK_ACTION
    RET

.mv_ud:
    ; UP: Climb Vine (center OR feet on Vine 3), OR step up 1-block L-Stone/Masonry ahead!
    LD A, (V_KEY_U)
    OR A
    JP Z, .mv_dn
    CALL GET_TILE_RC
    CP 3
    JR Z, .cl_u
    PUSH BC
    LD A, (PL_Y)
    ADD A, 7
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    POP BC
    CP 3
    JR NZ, .try_step_up
.cl_u:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    JP Z, .mv_lr
    LD A, (TMP_0)
    LD (PL_Y), A
    LD A, 1
    LD (PL_STATE), A
    RET

.try_step_up:
    LD A, (STEP_CD)
    OR A
    JP NZ, .mv_lr
    LD A, (PL_Y)
    AND 7
    JP NZ, .mv_lr
    LD A, (PL_DIR)
    OR A
    LD A, 1
    JR Z, .su_d
    LD A, $FF
.su_d:
    LD (TMP_1), A   ; save dx safely across GET_TILE_RC!
    PUSH BC
    ADD A, B
    LD B, A
    CALL GET_TILE_RC
    CP 1
    JR Z, .su_ok1
    CALL IS_LSTONE
    JR Z, .su_ok1
    POP BC
    JP .mv_lr
.su_ok1:
    DEC C
    CALL GET_TILE_RC
    CALL IS_SOLID
    JR Z, .su_no
    LD A, (TMP_1)
    LD D, A
    LD A, B
    SUB D
    LD B, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    JR Z, .su_no
    LD A, (PL_CARRY)
    OR A
    JR Z, .su_go
    LD A, (TMP_1)
    ADD A, B
    LD B, A
    DEC C
    CALL GET_TILE_RC
    CALL IS_SOLID
    JR Z, .su_no
.su_go:
    POP BC
    LD A, (PL_Y)
    SUB 8
    LD (PL_Y), A
    LD A, (TMP_1)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, 10
    LD (STEP_CD), A
    LD A, 4
    CALL PLAY_SFX
    RET
.su_no:
    POP BC
    JR .mv_lr

.mv_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .mv_lr
    CALL GET_TILE_RC
    CP 3
    JR Z, .cl_d
    INC C
    CALL GET_TILE_RC
    DEC C
    CP 3
    JR NZ, .mv_lr
.cl_d:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    JR Z, .mv_lr
    LD A, (PL_Y)
    INC A
    LD (PL_Y), A
    LD A, 1
    LD (PL_STATE), A
    RET

.mv_lr:
    ; Clean Left/Right walk (stops cleanly next to L-Stones so [Z/SP] lifts/stacks & [UP] steps up!)
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_Y)
    AND 7
    JR Z, .ml_c
    CP 4
    JR C, .ml_yu
    LD HL, PL_Y
    INC (HL)
    JR .ml_c
.ml_yu:
    LD HL, PL_Y
    DEC (HL)
.ml_c:
    LD A, (PL_X)
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    RET Z
    LD A, (TMP_0)
    LD (PL_X), A
    RET

.mv_r:
    LD A, (V_KEY_R)
    OR A
    RET Z
    XOR A
    LD (PL_DIR), A
    LD A, (PL_Y)
    AND 7
    JR Z, .mr_c
    CP 4
    JR C, .mr_yu
    LD HL, PL_Y
    INC (HL)
    JR .mr_c
.mr_yu:
    LD HL, PL_Y
    DEC (HL)
.mr_c:
    LD A, (PL_X)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    RET Z
    LD A, (PL_X)
    INC A
    LD (PL_X), A
    RET

; Lift / Place / Stack L-Stone in front of Indy! (B=tx, C=ty)
BAB_LBLOCK_ACTION:
    LD A, (PL_DIR)
    OR A
    LD A, 1
    JR Z, .la_d
    LD A, $FF
.la_d:
    LD (TMP_1), A   ; save dx safely across GET_TILE_RC!
    ADD A, B
    LD B, A
    LD A, (PL_CARRY)
    OR A
    JR NZ, .la_place

    ; --- LIFT L-STONE (2 or 7) ---
    CALL GET_TILE_RC
    CALL IS_LSTONE
    RET NZ
    DEC C
    CALL GET_TILE_RC
    CALL IS_SOLID
    RET Z
    LD A, (TMP_1)
    LD D, A
    LD A, B
    SUB D
    LD B, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    RET Z
    LD A, (TMP_1)
    ADD A, B
    LD B, A
    INC C
    XOR A
    CALL SET_TILE_RC
    LD A, 1
    LD (PL_CARRY), A
    CALL DEC_POWER
    LD A, 1
    CALL PLAY_SFX
    RET

    ; --- PLACE / STACK L-STONE (|_ facing Right, _| facing Left!) ---
.la_place:
    CALL GET_TILE_RC
    OR A
    JR Z, .lp_do
    DEC C
    CALL GET_TILE_RC
    OR A
    RET NZ
.lp_do:
    LD A, (PL_DIR)
    OR A
    LD A, 2
    JR Z, .lp_st
    LD A, 7
.lp_st:
    CALL SET_TILE_RC
    XOR A
    LD (PL_CARRY), A
    CALL DEC_POWER
    LD A, 1
    CALL PLAY_SFX
    RET

DEC_POWER:
    LD A, (G_POWER)
    OR A
    RET Z
    DEC A
    LD (G_POWER), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Gravity for L-Blocks (runs every 5 frames, bottom-to-top rows 21..1!)
BAB_UPDATE_GRAVITY:
    LD HL, GRAV_TMR
    INC (HL)
    LD A, (HL)
    CP 5
    RET C
    XOR A
    LD (HL), A
    LD C, 21
.bg_r:
    LD B, 1
.bg_c:
    PUSH BC
    CALL GET_TILE_RC
    CALL IS_LSTONE
    JP NZ, .bg_n
    LD (TMP_1), A
    INC C
    CALL GET_TILE_RC
    DEC C
    OR A
    JP NZ, .bg_n
    ; Check if Indy is directly below -> do not fall onto Indy's head
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    JR NZ, .bg_en
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD D, A
    LD A, C
    INC A
    CP D
    JR Z, .bg_n
.bg_en:
    ; Check if a Batas Guardian is directly below -> CRUSH (+200)!
    INC C
    PUSH IX
    LD IX, RAM_ENEMIES
    LD D, 2
.bg_el:
    LD A, (IX+0)
    OR A
    JR Z, .bg_en2
    LD A, (IX+1)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    JR NZ, .bg_en2
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP C
    JR NZ, .bg_en2
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_CRUSH
    CALL LOG_PUSH
.bg_en2:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .bg_el
    POP IX
    DEC C
    ; Drop L-Stone 1 row down (preserving |_ or _| orientation!)
    XOR A
    CALL SET_TILE_RC
    INC C
    LD A, (TMP_1)
    CALL SET_TILE_RC
    DEC C
.bg_n:
    POP BC
    INC B
    LD A, B
    CP 21
    JP C, .bg_c
    DEC C
    LD A, C
    OR A
    JP NZ, .bg_r
    RET

; Update Batas Guardians (patrol platforms, turn at walls/ledges!)
BAB_UPDATE_ENEMIES:
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD IX, RAM_ENEMIES
    LD D, 2
.be_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JR Z, .be_n
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (TMP_0), A
    ; Check wall ahead
    LD B, A
    LD A, (IX+3)
    BIT 7, A
    JR NZ, .be_wl
    LD A, B
    ADD A, 7
    LD B, A
.be_wl:
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD C, A
    CALL GET_TILE_RC
    CALL IS_SOLID
    JR Z, .be_rev
    ; Check floor support ahead
    INC C
    CALL GET_TILE_RC
    DEC C
    OR A
    JR Z, .be_rev
    LD A, (TMP_0)
    LD (IX+1), A
    JR .be_hit
.be_rev:
    LD A, (IX+3)
    NEG
    LD (IX+3), A
.be_hit:
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .bdx
    NEG
.bdx:
    CP 6
    JR NC, .be_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .bdy
    NEG
.bdy:
    CP 6
    JR NC, .be_n
    POP DE
    CALL BAB_PLAYER_DIE
    RET
.be_n:
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .be_lp
    RET

BAB_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Indy (White $0F)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_STATE)
    CP 1
    JR NZ, .ip_w
    LD A, (PL_Y)
    AND 4
    LD C, 4
    JR Z, .ip_s
    LD C, 5
    JR .ip_s
.ip_w:
    LD A, (PL_DIR)
    ADD A, A
    LD C, A
    LD A, (PL_X)
    AND 4
    JR Z, .ip_s
    INC C
.ip_s:
    LD (HL), C
    INC HL
    LD (HL), $0F
    INC HL

    ; Optional Sprite 1: Carried L-Block Overhead (Bright Yellow $0B)!
    LD A, (PL_CARRY)
    OR A
    JR Z, .sk_lb
    LD A, (PL_Y)
    SUB 9
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), $0B
    INC HL
.sk_lb:
    ; Batas Guardians (Light Red $09)
    LD IX, RAM_ENEMIES
    LD B, 2
.bs_lp:
    LD A, (IX+0)
    OR A
    JR Z, .bs_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 8
    LD C, 7
    JR Z, .bs_p
    LD C, 8
.bs_p:
    LD (HL), C
    INC HL
    LD (HL), $09
    INC HL
.bs_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .bs_lp
    LD (HL), $D0
    RET

BAB_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

BAB_INIT_SIDE_PANEL:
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
    LD HL, STR_POWER
    LD B, 4
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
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

BAB_DRAW_HUD_STATS:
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
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_POWER)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 89
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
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
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_RETRY), A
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
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
.nx:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RETRY), A
.nrt:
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
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

{SHARED_SIDE_AND_SYS}

STR_TITLE:  DB "BABEL 8X8", 0
STR_BADGE:  DB "[22X24]", 0
STR_FLOOR:  DB "FLOOR", 0
STR_POWER:  DB "POWER", 0
STR_SCORE:  DB "SCORE", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "TOWER LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[ARW] STEP", 0
STR_K2:     DB "[Z/SP]LBLK", 0
STR_K3:     DB "[R] RETRY", 0

MSG_B1:     DB "> TOWER BABEL", 0
MSG_B2:     DB "> STACK L-BLK!", 0
MSG_FLR:    DB "> REACH DOOR!", 0
MSG_CRYS:   DB "> CRYSTAL +300", 0
MSG_CRUSH:  DB "> BATAS CRUSH!", 0
MSG_CLR:    DB "> FLOOR CLEAR!", 0
MSG_DIE:    DB "> OUCH! RETRY", 0
MSG_RETRY:  DB "> FLOOR RESET", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/babel_assets/babel_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/babel_assets/babel_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/babel_assets/babel_pct.bin"
    ORG $6800
DATA_FLOORS:
    INCBIN "build/babel_assets/babel_floors.bin"
"""

def build_babel():
    fl_bin = encode_floors()
    fl_path = os.path.join(BASE_DIR, "build", "babel_assets", "babel_floors.bin")
    os.makedirs(os.path.dirname(fl_path), exist_ok=True)
    with open(fl_path, "wb") as f:
        f.write(fl_bin)
    src = make_babel_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_babel.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_babel.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_babel.rom: {len(rom)}B (used {used}B / 32768B, floors={len(fl_bin)}B)")

if __name__ == "__main__":
    build_babel()
