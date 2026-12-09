#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action (GRAND FINALE) — EGGERLAND 8x8 Rev 2 (MSX1 SCREEN 2 32KB Flat ROM)
TRUE 4-Way Half-Tile (4px X & 4px Y) Engine for HAL Laboratory Eggerland / Adventures of Lolo:
  - Lolo moves in crisp 4px (half-tile) increments in ALL 4 directions (Up/Down/Left/Right)
  - Emerald Framers: 4-way 4px half-tile pushing rendered via 15 4x4 Quadrant Composite BG Tiles
    (tiles 17..31) — ZERO color clash, ZERO sprite limit, pixel-exact at (0,0)/(4,0)/(0,4)/(4,4)!
  - Pushable Eggs: 4-way 4px half-tile pushing on hardware sprites; push into Water -> Egg Bridge!
  - Medusa Deadly Gaze: Authentic half-tile line-of-sight! Even a half-offset Emerald or Egg
    blocks Medusa's gaze, while stepping half-tile into her sightline unshielded petrifies Lolo!
  - 3 solvable classic castle rooms + Instant Retry [R]
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# 3 Classic 15x13 Eggerland Rooms (placed at cols 8..22, rows 1..13 inside 32x16)
# Legend: '.'=0 floor, '#'=1 wall, '~'=2 water, 'E'=Emerald Framer (entity!), 'H'=4 Heart Framer,
#         'D'=5 Locked Exit Door, 'T'=6 Closed Treasure Chest,
#         'P'=Lolo, 'S'=Snakey (type 0), 'M'=Medusa (type 1), 'A'=Alma (type 2)
ROOMS = [
    # Room 1: RIVER OF EGGS (Half-tile Emerald & Egg push -> Egg Bridge across River!)
    [
        "#########D#####",
        "#......~......#",
        "#..H...~...T..#",
        "#......~......#",
        "#..##..~..##..#",
        "#......~......#",
        "#....S.~..H...#",
        "#......~......#",
        "#..E...~......#",
        "#......~......#",
        "#..P...~...H..#",
        "#......~......#",
        "###############",
    ],
    # Room 2: MEDUSA GAZE (Push Emerald half-tile or full-tile to shield Medusa's deadly gaze!)
    [
        "#######D#######",
        "#.............#",
        "#..H...T...H..#",
        "#.............#",
        "#..###...###..#",
        "#.............#",
        "#......M......#",
        "#.............#",
        "#....E...E....#",
        "#.............#",
        "#..H...P...H..#",
        "#.............#",
        "###############",
    ],
    # Room 3: CASTLE FINALE (Medusa shield + Egg Bridge + Alma dodge!)
    [
        "#########D#####",
        "#......~......#",
        "#..M...~...T..#",
        "#......~......#",
        "#..E...~..H...#",
        "#......~......#",
        "#....S.~......#",
        "#..##..~..##..#",
        "#......~......#",
        "#..H...~...A..#",
        "#..P...~......#",
        "#......~...H..#",
        "###############",
    ],
]

def encode_rooms():
    # Each room: 32B header + 512B static map = 544B
    # Header:
    #   [0]=pl_x, [1]=pl_y, [2]=hearts_tot, [3]=en_cnt,
    #   [4..12]=3 enemies x (type,x,y),
    #   [13]=chest_col, [14]=chest_row, [15]=door_col,
    #   [16]=em_cnt, [17..28]=6 emeralds x (x,y), [29..31]=0
    ch_map = {'.': 0, '#': 1, '~': 2, 'E': 0, 'H': 4, 'D': 5, 'T': 6, 'P': 0, 'S': 0, 'M': 0, 'A': 0}
    out = bytearray()
    for ri, rows in enumerate(ROOMS):
        assert len(rows) == 13
        pl_x, pl_y = 11*8, 11*8
        hearts = 0
        chest_c, chest_r = 19, 3
        door_c = 15
        enemies = []
        emeralds = []
        grid = bytearray(512)
        for i in range(512):
            grid[i] = 10  # outer castle border
        for r_idx, line in enumerate(rows):
            assert len(line) == 15
            row = r_idx + 1
            for c_idx, ch in enumerate(line):
                col = c_idx + 8
                if ch == 'P':
                    pl_x, pl_y = col * 8, row * 8
                elif ch == 'S':
                    enemies.append((0, col * 8, row * 8))
                elif ch == 'M':
                    enemies.append((1, col * 8, row * 8))
                elif ch == 'A':
                    enemies.append((2, col * 8, row * 8))
                elif ch == 'E':
                    emeralds.append((col * 8, row * 8))
                elif ch == 'H':
                    hearts += 1
                elif ch == 'T':
                    chest_c, chest_r = col, row
                elif ch == 'D':
                    door_c = col
                grid[row*32 + col] = ch_map[ch]
        hdr = bytearray(32)
        hdr[0] = pl_x
        hdr[1] = pl_y
        hdr[2] = hearts
        hdr[3] = min(3, len(enemies))
        for ei in range(3):
            if ei < len(enemies):
                hdr[4 + ei*3] = enemies[ei][0]
                hdr[5 + ei*3] = enemies[ei][1]
                hdr[6 + ei*3] = enemies[ei][2]
        hdr[13] = chest_c
        hdr[14] = chest_r
        hdr[15] = door_c
        hdr[16] = min(6, len(emeralds))
        for mi in range(6):
            if mi < len(emeralds):
                hdr[17 + mi*2] = emeralds[mi][0]
                hdr[18 + mi*2] = emeralds[mi][1]
        out.extend(hdr)
        out.extend(grid)
    return bytes(out)

def make_eggerland_z80():
    return """; PJ06 EGGERLAND 8x8 Rev 2 — TRUE 4-Way Half-Tile (4px X/Y) Engine (MSX1 SCREEN 2 32KB ROM)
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

RAM_HUD_PGT EQU $C000   ; 2048B Bank 2 HUD
RAM_MAP     EQU $C800   ; 512B (16x32 static room tiles, no Emeralds)
RAM_SAT_BUF EQU $CA00   ; 48B SAT buffer
RAM_ENEMIES EQU $CA40   ; 3 enemies x 8B (active, type, x, y, state, timer, sx, sy)
RAM_EMERALDS EQU $CA60  ; 6 emeralds x 4B (active, x, y, pad)
RAM_PNT     EQU $CD00   ; 512B composited Name Table (static + 4x4 Emerald tiles 17..31)

VAR_BASE    EQU $CB00
V_FRAME     EQU $CB00
V_RNG       EQU $CB01
V_KEY_L     EQU $CB02
V_KEY_R     EQU $CB03
V_KEY_U     EQU $CB04
V_KEY_D     EQU $CB05
V_KEY_FIRE  EQU $CB06
V_KEY_RETRY EQU $CB07
V_OLD_FIRE  EQU $CB08
V_OLD_RETRY EQU $CB09

PL_X        EQU $CB10
PL_Y        EQU $CB11
PL_MV_TMR   EQU $CB12
PL_VX       EQU $CB13
PL_VY       EQU $CB14
PL_FAC_X    EQU $CB15
PL_FAC_Y    EQU $CB16

SHOT_ACT    EQU $CB18
SHOT_X      EQU $CB19
SHOT_Y      EQU $CB1A
SHOT_VX     EQU $CB1B
SHOT_VY     EQU $CB1C

BRG_ACT     EQU $CB1E
BRG_COL     EQU $CB1F
BRG_ROW     EQU $CB20
BRG_TMR     EQU $CB21

CHEST_COL   EQU $CB22
CHEST_ROW   EQU $CB23
DOOR_COL    EQU $CB24

G_ROOM      EQU $CB26
G_HEARTS    EQU $CB27
G_HTOT      EQU $CB28
G_SHOTS     EQU $CB29
G_LIVES     EQU $CB2A
G_SCORE     EQU $CB2C
HUD_DIRTY   EQU $CB2E

SFX_TMR     EQU $CB2F
SFX_TYPE    EQU $CB30
TW_ACTIVE   EQU $CB32
TW_IDX      EQU $CB33
TW_X        EQU $CB34
TW_TMR      EQU $CB35
LOG_BUF_0   EQU $CB40
LOG_BUF_1   EQU $CB74
LOG_BUF_2   EQU $CBA8

TMP_0       EQU $CC00
TMP_1       EQU $CC01
TMP_2       EQU $CC02
TMP_3       EQU $CC03
TMP_4       EQU $CC04
TMP_5       EQU $CC05
TMP_6       EQU $CC06
TMP_7       EQU $CC07
TMP_8       EQU $CC08
TMP_9       EQU $CC09
NUM_STR     EQU $CC10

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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL EGG_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL EGG_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL EGG_CHECK_RETRY
    CALL EGG_UPDATE_PLAYER
    CALL EGG_UPDATE_SHOT
    CALL EGG_UPDATE_BRIDGE
    CALL EGG_UPDATE_ENEMIES
    CALL EGG_CHECK_MEDUSA
    CALL EGG_BUILD_SAT
    CALL EGG_PSG_UPDATE
    JP MAIN_LOOP

EGG_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $49
    LD (V_RNG), A
    LD A, 5
    LD (G_LIVES), A
    XOR A
    LD (G_ROOM), A
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL EGG_LOAD_ROOM
    RET

EGG_LOAD_ROOM:
    XOR A
    LD (PL_MV_TMR), A
    LD (SHOT_ACT), A
    LD (BRG_ACT), A
    LD (G_HEARTS), A
    LD (G_SHOTS), A
    LD (PL_FAC_Y), A
    LD A, 1
    LD (PL_FAC_X), A

    ; Room ptr = DATA_ROOMS + G_ROOM * 544
    LD HL, DATA_ROOMS
    LD A, (G_ROOM)
    OR A
    JR Z, .rm_p
    LD B, A
    LD DE, 544
.rm_lp:
    ADD HL, DE
    DJNZ .rm_lp
.rm_p:
    LD A, (HL)
    LD (PL_X), A
    INC HL
    LD A, (HL)
    LD (PL_Y), A
    INC HL
    LD A, (HL)
    LD (G_HTOT), A
    INC HL
    LD A, (HL)
    LD B, A
    INC HL
    LD IX, RAM_ENEMIES
    LD C, 3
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
    LD (IX+6), A
    INC HL
    LD A, (HL)
    LD (IX+3), A
    LD (IX+7), A
    INC HL
    LD (IX+4), 0
    LD (IX+5), 0
    JR .en_n
.en_z:
    LD (IX+0), 0
    INC HL
    INC HL
    INC HL
.en_n:
    LD DE, 8
    ADD IX, DE
    DEC C
    JR NZ, .en_i

    LD A, (HL)
    LD (CHEST_COL), A
    INC HL
    LD A, (HL)
    LD (CHEST_ROW), A
    INC HL
    LD A, (HL)
    LD (DOOR_COL), A
    INC HL

    ; Load up to 6 Emerald Framers into RAM_EMERALDS
    LD A, (HL)
    LD B, A
    INC HL
    LD IY, RAM_EMERALDS
    LD C, 6
.em_i:
    LD A, B
    OR A
    JR Z, .em_z
    DEC B
    LD (IY+0), 1
    LD A, (HL)
    LD (IY+1), A
    INC HL
    LD A, (HL)
    LD (IY+2), A
    INC HL
    LD (IY+3), 0
    JR .em_n
.em_z:
    LD (IY+0), 0
    INC HL
    INC HL
.em_n:
    LD DE, 4
    ADD IY, DE
    DEC C
    JR NZ, .em_i

    ; Skip 3 padding bytes in 32B header
    INC HL
    INC HL
    INC HL

    LD DE, RAM_MAP
    LD BC, 512
    LDIR

    ; Render full room (static + 4x4 Emerald composite tiles) to VRAM_PNT
    CALL EGG_RENDER_FULL

    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Composite RAM_MAP + RAM_EMERALDS -> RAM_PNT and upload to VRAM_PNT!
EGG_RENDER_FULL:
    CALL EGG_COMPOSE_PNT
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Fast partial upload (rows 1..13 = 416B) when pushing an Emerald!
EGG_RENDER_EMERALDS:
    CALL EGG_COMPOSE_PNT
    DI
    LD HL, RAM_PNT + 32
    LD DE, VRAM_PNT + 32
    LD BC, 416
    CALL VDP_LDIRVM
    EI
    RET

EGG_COMPOSE_PNT:
    LD HL, RAM_MAP
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD IY, RAM_EMERALDS
    LD A, 6
.ec_lp:
    PUSH AF
    LD A, (IY+0)
    OR A
    JR Z, .ec_n
    LD B, (IY+1)
    LD C, (IY+2)
    CALL EM_PLOT_QUAD
    LD B, (IY+1)
    LD A, B
    ADD A, 4
    LD B, A
    LD C, (IY+2)
    CALL EM_PLOT_QUAD
    LD B, (IY+1)
    LD C, (IY+2)
    LD A, C
    ADD A, 4
    LD C, A
    CALL EM_PLOT_QUAD
    LD B, (IY+1)
    LD A, B
    ADD A, 4
    LD B, A
    LD C, (IY+2)
    LD A, C
    ADD A, 4
    LD C, A
    CALL EM_PLOT_QUAD
.ec_n:
    LD DE, 4
    ADD IY, DE
    POP AF
    DEC A
    JR NZ, .ec_lp
    RET

; Plot one 4x4 Emerald quadrant at pixel (B=px, C=py) into RAM_PNT!
EM_PLOT_QUAD:
    ; Compute quadrant bit index = ((py>>2)&1)*2 + ((px>>2)&1)
    LD A, C
    RRCA
    RRCA
    AND 1
    ADD A, A
    LD D, A
    LD A, B
    RRCA
    RRCA
    AND 1
    OR D
    LD E, A
    LD D, 0
    LD HL, QUAD_BITS
    ADD HL, DE
    LD D, (HL)          ; D = bitmask (1, 2, 4, or 8)

    ; Tile offset = (py>>3)*32 + (px>>3)
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 15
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
    AND 31
    ADD A, L
    LD L, A
    LD BC, RAM_PNT
    ADD HL, BC
    LD A, (HL)
    OR $10              ; base tile 16 + mask
    OR D
    LD (HL), A
    RET

QUAD_BITS:
    DB 1, 2, 4, 8

GET_MAP_TILE:
    LD A, C
    CP 16
    JR C, .gm1
    LD A, 1
    RET
.gm1:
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
    LD DE, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    RET

SET_MAP_TILE:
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
    LD DE, RAM_MAP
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

; Helper: Convert pixel (B=x, C=y) corner to tile and fetch RAM_MAP tile -> A
GET_PX_TILE:
    PUSH BC
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    POP BC
    RET

; Check if 8x8 box at (B=x, C=y) overlaps ONLY Floor (0) in RAM_MAP -> Z if clear, NZ if blocked!
BOX_ONLY_FLOOR:
    CALL GET_PX_TILE
    OR A
    RET NZ
    LD A, B
    ADD A, 7
    LD B, A
    CALL GET_PX_TILE
    OR A
    JR NZ, .bof_no
    LD A, C
    ADD A, 7
    LD C, A
    CALL GET_PX_TILE
    OR A
    JR NZ, .bof_no
    LD A, B
    SUB 7
    LD B, A
    CALL GET_PX_TILE
    OR A
    RET
.bof_no:
    LD A, 1
    OR A
    RET

; Check if 8x8 box at (B=x, C=y) is passable for Lolo (no Wall 1, Water 2, Door 5, Chest 6, Border 10)
; Returns Z if passable, NZ if blocked! Preserves B, C!
BOX_PLAYER_OK:
    PUSH BC
    CALL .bpo_pt
    JR NZ, .bpo_no
    LD A, B
    ADD A, 7
    LD B, A
    CALL .bpo_pt
    JR NZ, .bpo_no
    LD A, C
    ADD A, 7
    LD C, A
    CALL .bpo_pt
    JR NZ, .bpo_no
    LD A, B
    SUB 7
    LD B, A
    CALL .bpo_pt
    JR NZ, .bpo_no
    POP BC
    XOR A
    RET
.bpo_no:
    POP BC
    LD A, 1
    OR A
    RET
.bpo_pt:
    CALL GET_PX_TILE
    OR A                ; 0 = floor
    RET Z
    CP 4                ; 4 = heart
    RET Z
    CP 7                ; 7 = open chest
    RET Z
    CP 8                ; 8 = floating egg bridge
    RET Z
    CP 9                ; 9 = open exit door
    RET Z
    LD A, 1
    OR A
    RET

; Check if 8x8 Egg box at (B=x, C=y) touches Water (2) without hitting solid wall/chest/door!
; Returns Z with D=water_col, E=water_row if splashable, NZ otherwise!
BOX_EGG_WATER:
    XOR A
    LD (TMP_8), A       ; found_water flag
    PUSH BC
    CALL .bew_pt
    JR NZ, .bew_no
    LD A, B
    ADD A, 7
    LD B, A
    CALL .bew_pt
    JR NZ, .bew_no
    LD A, C
    ADD A, 7
    LD C, A
    CALL .bew_pt
    JR NZ, .bew_no
    LD A, B
    SUB 7
    LD B, A
    CALL .bew_pt
    JR NZ, .bew_no
    POP BC
    LD A, (TMP_8)
    OR A
    JR Z, .bew_nw
    LD A, (TMP_6)
    LD D, A
    LD A, (TMP_7)
    LD E, A
    XOR A               ; Z = splash!
    RET
.bew_no:
    POP BC
.bew_nw:
    LD A, 1
    OR A                ; NZ = cannot splash
    RET
.bew_pt:
    CALL GET_PX_TILE
    OR A                ; Floor 0 ok
    RET Z
    CP 2                ; Water 2 -> record tile!
    JR NZ, .bew_bad
    LD A, 1
    LD (TMP_8), A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 31
    LD (TMP_6), A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 15
    LD (TMP_7), A
    XOR A
    RET
.bew_bad:
    LD A, 1
    OR A
    RET

; Find active Emerald overlapping 8x8 box (B=x, C=y), skipping index A ($FF=none)
; Returns Z with IY=ptr, A=idx if found; NZ if none! Preserves B, C!
FIND_EMERALD_OVERLAP:
    LD (TMP_8), A       ; skip_idx
    LD IY, RAM_EMERALDS
    XOR A               ; idx = 0
.femo_lp:
    PUSH AF
    LD HL, TMP_8
    CP (HL)
    JR Z, .femo_n
    LD A, (IY+0)
    OR A
    JR Z, .femo_n
    LD A, B
    SUB (IY+1)
    JR NC, .femo_x
    NEG
.femo_x:
    CP 8
    JR NC, .femo_n
    LD A, C
    SUB (IY+2)
    JR NC, .femo_y
    NEG
.femo_y:
    CP 8
    JR NC, .femo_n
    POP AF              ; A = idx
    CP A                ; Z = found!
    RET
.femo_n:
    LD DE, 4
    ADD IY, DE
    POP AF
    INC A
    CP 6
    JR C, .femo_lp
    LD A, 1
    OR A                ; NZ = not found
    RET

; Find active Enemy/Egg (state 0 or 1) overlapping 8x8 box (B=x, C=y), skipping index A ($FF=none)
; Returns Z with IX=ptr, A=idx if found; NZ if none! Preserves B, C!
FIND_ENEMY_OVERLAP:
    LD (TMP_8), A
    LD IX, RAM_ENEMIES
    XOR A
.feno_lp:
    PUSH AF
    LD HL, TMP_8
    CP (HL)
    JR Z, .feno_n
    LD A, (IX+0)
    OR A
    JR Z, .feno_n
    LD A, (IX+4)
    CP 2                ; respawning -> invisible
    JR Z, .feno_n
    LD A, B
    SUB (IX+2)
    JR NC, .feno_x
    NEG
.feno_x:
    CP 8
    JR NC, .feno_n
    LD A, C
    SUB (IX+3)
    JR NC, .feno_y
    NEG
.feno_y:
    CP 8
    JR NC, .feno_n
    POP AF
    CP A                ; Z = found!
    RET
.feno_n:
    LD DE, 8
    ADD IX, DE
    POP AF
    INC A
    CP 3
    JR C, .feno_lp
    LD A, 1
    OR A
    RET

EGG_CHECK_RETRY:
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
    CALL EGG_LOAD_ROOM
    RET

EGG_PLAYER_DIE:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_o
    LD A, 5
.pd_o:
    LD (G_LIVES), A
    CALL EGG_LOAD_ROOM
    RET

EGG_ROOM_CLEAR:
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, (G_ROOM)
    INC A
    CP 3
    JR C, .rc_o
    XOR A
.rc_o:
    LD (G_ROOM), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CLR
    CALL LOG_PUSH
    CALL EGG_LOAD_ROOM
    RET

EGG_UPDATE_PLAYER:
    ; Fire Magic Egg Shot [Z/X/SPACE]
    LD A, (V_KEY_FIRE)
    LD B, A
    LD A, (V_OLD_FIRE)
    LD C, A
    LD A, B
    LD (V_OLD_FIRE), A
    OR A
    JR Z, .mv_chk
    LD A, C
    OR A
    JR NZ, .mv_chk
    LD A, (SHOT_ACT)
    OR A
    JR NZ, .mv_chk
    LD A, (G_SHOTS)
    OR A
    JR Z, .mv_chk
    DEC A
    LD (G_SHOTS), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD (SHOT_ACT), A
    LD A, (PL_X)
    LD (SHOT_X), A
    LD A, (PL_Y)
    LD (SHOT_Y), A
    LD A, (PL_FAC_X)
    ADD A, A
    LD (SHOT_VX), A
    LD A, (PL_FAC_Y)
    ADD A, A
    LD (SHOT_VY), A
    LD A, 1
    CALL PLAY_SFX

.mv_chk:
    LD A, (PL_MV_TMR)
    OR A
    JR Z, .mv_new
    DEC A
    LD (PL_MV_TMR), A
    LD A, (PL_X)
    LD HL, PL_VX
    ADD A, (HL)
    LD (PL_X), A
    LD A, (PL_Y)
    LD HL, PL_VY
    ADD A, (HL)
    LD (PL_Y), A
    RET

.mv_new:
    LD D, 0
    LD E, 0
    LD A, (V_KEY_L)
    OR A
    JR Z, .k_r
    LD D, $FF
    JR .k_go
.k_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .k_u
    LD D, 1
    JR .k_go
.k_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .k_d
    LD E, $FF
    JR .k_go
.k_d:
    LD A, (V_KEY_D)
    OR A
    RET Z
    LD E, 1

.k_go:
    LD A, D
    LD (PL_FAC_X), A
    LD (TMP_4), A       ; dx (-1, 0, +1)
    LD A, E
    LD (PL_FAC_Y), A
    LD (TMP_5), A       ; dy (-1, 0, +1)

    ; Compute dx*4 and dy*4 -> TMP_0, TMP_1
    LD A, D
    ADD A, A
    ADD A, A
    LD (TMP_0), A       ; dx4
    LD A, E
    ADD A, A
    ADD A, A
    LD (TMP_1), A       ; dy4

    ; Lolo half-step target (B=nx, C=ny)
    LD A, (PL_X)
    LD HL, TMP_0
    ADD A, (HL)
    LD B, A
    LD A, (PL_Y)
    LD HL, TMP_1
    ADD A, (HL)
    LD C, A

    ; 1) Static tile passability check at (nx, ny)
    CALL BOX_PLAYER_OK
    RET NZ

    ; 2) Check Enemy / Pushable Egg overlap at (nx, ny)!
    LD A, $FF
    CALL FIND_ENEMY_OVERLAP
    JP NZ, .chk_em
    ; Overlaps Enemy/Egg IX (idx in A)!
    LD (TMP_9), A
    LD A, (IX+4)
    CP 1
    RET NZ              ; Solid awake enemy blocks walk
    ; Require perpendicular alignment for clean half-tile Egg push!
    LD A, (TMP_4)
    OR A
    JR Z, .eg_al_v
    LD A, (PL_Y)
    CP (IX+3)
    RET NZ
    JR .eg_push
.eg_al_v:
    LD A, (PL_X)
    CP (IX+2)
    RET NZ
.eg_push:
    ; Egg destination (B=ex, C=ey) = (IX+2)+dx4, (IX+3)+dy4
    PUSH BC
    LD A, (IX+2)
    LD HL, TMP_0
    ADD A, (HL)
    LD B, A
    LD A, (IX+3)
    LD HL, TMP_1
    ADD A, (HL)
    LD C, A
    ; Check other enemies & emeralds at Egg dest
    PUSH IX
    LD A, (TMP_9)
    CALL FIND_ENEMY_OVERLAP
    POP IX
    JR Z, .eg_blk
    LD A, $FF
    CALL FIND_EMERALD_OVERLAP
    JR Z, .eg_blk
    ; Check if Egg dest is all Floor -> slide Egg 4px!
    PUSH BC
    CALL BOX_ONLY_FLOOR
    POP BC
    JR NZ, .eg_wat
    LD (IX+2), B
    LD (IX+3), C
    POP BC              ; restore Lolo (nx, ny)
    LD A, 5
    CALL PLAY_SFX
    JP .do_step
.eg_wat:
    ; Check if Egg dest splashes into Water!
    CALL BOX_EGG_WATER
    JR NZ, .eg_blk
    ; SPLASH! Create Floating Egg Bridge at tile (D, E)!
    PUSH BC
    LD B, D
    LD C, E
    LD A, 8
    CALL SET_MAP_TILE
    LD A, 1
    LD (BRG_ACT), A
    LD A, B
    LD (BRG_COL), A
    LD A, C
    LD (BRG_ROW), A
    LD A, 255
    LD (BRG_TMR), A
    POP BC
    POP BC              ; restore Lolo (nx, ny)
    LD (IX+4), 2        ; Respawn state
    LD (IX+5), 220
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_BRG
    CALL LOG_PUSH
    JP .do_step
.eg_blk:
    POP BC
    RET

.chk_em:
    ; 3) Check Pushable Emerald Framer overlap at (nx, ny)!
    LD A, $FF
    CALL FIND_EMERALD_OVERLAP
    JP NZ, .do_step
    LD (TMP_9), A       ; em_idx
    ; Require perpendicular alignment for clean 4px half-tile Emerald push!
    LD A, (TMP_4)
    OR A
    JR Z, .em_al_v
    LD A, (PL_Y)
    CP (IY+2)
    RET NZ
    JR .em_push
.em_al_v:
    LD A, (PL_X)
    CP (IY+1)
    RET NZ
.em_push:
    PUSH BC
    LD A, (IY+1)
    LD HL, TMP_0
    ADD A, (HL)
    LD B, A
    LD A, (IY+2)
    LD HL, TMP_1
    ADD A, (HL)
    LD C, A
    ; Emerald destination must be ONLY Empty Floor, no other Emerald, no Enemy/Egg!
    PUSH BC
    CALL BOX_ONLY_FLOOR
    POP BC
    JR NZ, .em_blk
    PUSH IY
    LD A, (TMP_9)
    CALL FIND_EMERALD_OVERLAP
    POP IY
    JR Z, .em_blk
    LD A, $FF
    CALL FIND_ENEMY_OVERLAP
    JR Z, .em_blk
    ; Push Emerald 4px (half-tile) & redraw 4x4 composite BG!
    LD (IY+1), B
    LD (IY+2), C
    CALL EGG_RENDER_EMERALDS
    POP BC
    LD A, 5
    CALL PLAY_SFX
    JR .do_step
.em_blk:
    POP BC
    RET

.do_step:
    ; Check pickups (Heart 4, Open Chest 7, Open Door 9) on all 4 corners of Lolo (nx, ny)
    CALL CHECK_LOLO_PICKUPS
    LD A, (TMP_4)
    LD (PL_VX), A
    LD A, (TMP_5)
    LD (PL_VY), A
    LD A, 4             ; 4 frames x 1px = 4px (1 half-tile!)
    LD (PL_MV_TMR), A
    RET

; Check 4 corners of (B=nx, C=ny) for Heart(4), Open Chest(7), Open Door(9)
CHECK_LOLO_PICKUPS:
    PUSH BC
    CALL .clp_pt
    LD A, B
    ADD A, 7
    LD B, A
    CALL .clp_pt
    LD A, C
    ADD A, 7
    LD C, A
    CALL .clp_pt
    LD A, B
    SUB 7
    LD B, A
    CALL .clp_pt
    POP BC
    RET
.clp_pt:
    PUSH BC
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CP 4
    JR NZ, .clp_ch
    ; Collect Heart!
    XOR A
    CALL SET_MAP_TILE
    LD HL, G_HEARTS
    INC (HL)
    LD A, (G_SHOTS)
    ADD A, 2
    LD (G_SHOTS), A
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, (G_HEARTS)
    LD HL, G_HTOT
    CP (HL)
    JR NZ, .clp_dn
    LD A, (CHEST_COL)
    LD B, A
    LD A, (CHEST_ROW)
    LD C, A
    LD A, 7             ; Open Jewel Chest!
    CALL SET_MAP_TILE
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CHEST
    CALL LOG_PUSH
    JR .clp_dn
.clp_ch:
    CP 7
    JR NZ, .clp_dr
    ; Grab Jewel -> Vanish Enemies & Open Exit Door!
    XOR A
    CALL SET_MAP_TILE
    LD IX, RAM_ENEMIES
    LD D, 3
.vn_lp:
    LD (IX+0), 0
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .vn_lp
    LD A, (DOOR_COL)
    LD B, A
    LD C, 1
    LD A, 9
    CALL SET_MAP_TILE
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_DOOR
    CALL LOG_PUSH
    JR .clp_dn
.clp_dr:
    CP 9
    JR NZ, .clp_dn
    POP BC
    POP BC              ; pop .clp_pt caller
    POP BC              ; pop CHECK_LOLO_PICKUPS saved BC
    POP HL              ; pop CHECK_LOLO_PICKUPS caller (.do_step)
    JP EGG_ROOM_CLEAR
.clp_dn:
    POP BC
    RET

; Update Magic Egg Shot (blocked by walls & half-tile Emeralds; turns Snakey/Alma into Egg!)
EGG_UPDATE_SHOT:
    LD A, (SHOT_ACT)
    OR A
    RET Z
    LD A, (SHOT_X)
    LD HL, SHOT_VX
    ADD A, (HL)
    LD (SHOT_X), A
    LD A, (SHOT_Y)
    LD HL, SHOT_VY
    ADD A, (HL)
    LD (SHOT_Y), A

    ; Check static obstacle at shot center
    LD A, (SHOT_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (SHOT_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CP 1
    JR Z, .sh_k
    CP 5
    JR Z, .sh_k
    CP 6
    JR Z, .sh_k
    CP 10
    JR Z, .sh_k

    ; Check Emerald Framer collision!
    LD A, (SHOT_X)
    LD B, A
    LD A, (SHOT_Y)
    LD C, A
    LD A, $FF
    CALL FIND_EMERALD_OVERLAP
    JR Z, .sh_k

    ; Check Enemy hit!
    LD A, $FF
    CALL FIND_ENEMY_OVERLAP
    RET NZ
    ; Hit Enemy IX! Medusa (type 1) is stone -> blocks shot!
    LD A, (IX+1)
    CP 1
    JR Z, .sh_k
    XOR A
    LD (SHOT_ACT), A
    LD A, (IX+4)
    OR A
    JR NZ, .sh_bl
    LD (IX+4), 1        ; Turn into Pushable Egg!
    LD (IX+5), 250
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_EGG
    CALL LOG_PUSH
    RET
.sh_bl:
    LD (IX+4), 2        ; Blast Egg away -> Respawn!
    LD (IX+5), 200
    LD A, 2
    CALL PLAY_SFX
    RET
.sh_k:
    XOR A
    LD (SHOT_ACT), A
    RET

; Update Floating Egg Bridge timer
EGG_UPDATE_BRIDGE:
    LD A, (BRG_ACT)
    OR A
    RET Z
    LD HL, BRG_TMR
    DEC (HL)
    RET NZ
    XOR A
    LD (BRG_ACT), A
    LD A, (BRG_COL)
    LD B, A
    LD A, (BRG_ROW)
    LD C, A
    LD A, 2
    CALL SET_MAP_TILE
    ; If Lolo overlaps the sinking bridge -> splash!
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    RET NZ
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    RET NZ
    LD HL, MSG_SINK
    CALL LOG_PUSH
    CALL EGG_PLAYER_DIE
    RET

; Update Enemies (Egg hatch timer, Respawn timer, Alma 4px half-tile patrol!)
EGG_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD D, 3
.eu_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JP Z, .eu_n
    LD A, (IX+4)
    CP 1
    JP Z, .eu_egg
    CP 2
    JP Z, .eu_rsp
    ; Normal state: Alma (type 2) patrols in 4px half-tile steps!
    LD A, (IX+1)
    CP 2
    JP NZ, .eu_n
    LD A, (V_FRAME)
    AND 7
    JP NZ, .eu_hit
    LD B, (IX+2)
    LD C, (IX+3)
    LD A, (PL_Y)
    CP C
    JR Z, .al_x
    JR C, .al_u
    LD A, C
    ADD A, 4
    LD C, A
    CALL ALMA_CAN_STEP
    JR NZ, .al_x
    LD (IX+3), C
    JR .eu_hit
.al_u:
    LD A, C
    SUB 4
    LD C, A
    CALL ALMA_CAN_STEP
    JR NZ, .al_x
    LD (IX+3), C
    JR .eu_hit
.al_x:
    LD B, (IX+2)
    LD C, (IX+3)
    LD A, (PL_X)
    CP B
    JR Z, .eu_hit
    JR C, .al_l
    LD A, B
    ADD A, 4
    LD B, A
    CALL ALMA_CAN_STEP
    JR NZ, .eu_hit
    LD (IX+2), B
    JR .eu_hit
.al_l:
    LD A, B
    SUB 4
    LD B, A
    CALL ALMA_CAN_STEP
    JR NZ, .eu_hit
    LD (IX+2), B
.eu_hit:
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .ahx
    NEG
.ahx:
    CP 6
    JR NC, .eu_n
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .ahy
    NEG
.ahy:
    CP 6
    JR NC, .eu_n
    POP DE
    LD HL, MSG_ALMA
    CALL LOG_PUSH
    CALL EGG_PLAYER_DIE
    RET

.eu_egg:
    DEC (IX+5)
    JR NZ, .eu_n
    LD (IX+4), 0
    JR .eu_n

.eu_rsp:
    DEC (IX+5)
    JR NZ, .eu_n
    LD A, (IX+6)
    LD (IX+2), A
    LD A, (IX+7)
    LD (IX+3), A
    LD (IX+4), 0

.eu_n:
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JP NZ, .eu_lp
    RET

ALMA_CAN_STEP:
    PUSH BC
    CALL BOX_ONLY_FLOOR
    POP BC
    RET NZ
    PUSH BC
    LD A, $FF
    CALL FIND_EMERALD_OVERLAP
    POP BC
    JR Z, .acs_no
    XOR A
    RET
.acs_no:
    LD A, 1
    OR A
    RET

; Authentic Half-Tile Medusa Line-of-Sight Deadly Gaze Check!
; Even a 4px half-tile Emerald or Egg overlapping Medusa's sightline blocks her gaze!
EGG_CHECK_MEDUSA:
    LD IX, RAM_ENEMIES
    XOR A               ; med_idx = 0
.md_lp:
    PUSH AF
    LD (TMP_9), A       ; med_idx
    LD A, (IX+0)
    OR A
    JP Z, .md_n
    LD A, (IX+1)
    CP 1                ; Must be Medusa (type 1)!
    JP NZ, .md_n
    LD A, (IX+2)
    LD (TMP_0), A       ; mx
    LD A, (IX+3)
    LD (TMP_1), A       ; my

    ; 1) Horizontal sightline: |PL_Y - my| < 8
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .md_hy
    NEG
.md_hy:
    CP 8
    JR NC, .md_vchk
    ; Walk B=cx from mx toward PL_X in steps of +/-4px
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD A, (PL_X)
    CP B
    JR Z, .md_zap
    LD E, 4
    JR NC, .md_hlp
    LD E, $FC           ; -4
.md_hlp:
    LD A, B
    ADD A, E
    LD B, A
    ; Reached Lolo? |B - PL_X| < 8 -> ZAP!
    LD A, (PL_X)
    SUB B
    JR NC, .md_hx
    NEG
.md_hx:
    CP 8
    JR C, .md_zap
    CALL MED_BLOCKED_PX
    JR Z, .md_vchk      ; Blocked by Wall / Half-Tile Emerald / Half-Tile Egg!
    JR .md_hlp

.md_vchk:
    ; 2) Vertical sightline: |PL_X - mx| < 8
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .md_vx
    NEG
.md_vx:
    CP 8
    JR NC, .md_n
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD A, (PL_Y)
    CP C
    JR Z, .md_zap
    LD E, 4
    JR NC, .md_vlp
    LD E, $FC           ; -4
.md_vlp:
    LD A, C
    ADD A, E
    LD C, A
    LD A, (PL_Y)
    SUB C
    JR NC, .md_vy
    NEG
.md_vy:
    CP 8
    JR C, .md_zap
    CALL MED_BLOCKED_PX
    JR Z, .md_n
    JR .md_vlp

.md_zap:
    POP AF
    LD HL, MSG_MED
    CALL LOG_PUSH
    CALL EGG_PLAYER_DIE
    RET

.md_n:
    LD DE, 8
    ADD IX, DE
    POP AF
    INC A
    CP 3
    JP C, .md_lp
    RET

; Is 8x8 ray probe at pixel (B=cx, C=cy) blocked by opaque tile, Emerald, or other Enemy/Egg?
; Returns Z if blocked, NZ if clear! Preserves B, C, E, IX!
MED_BLOCKED_PX:
    PUSH BC
    PUSH DE
    PUSH IX
    ; Check static tile at (B, C) and (B+7, C+7)
    CALL GET_PX_TILE
    CALL .mb_st
    JR Z, .mb_yes
    LD A, B
    ADD A, 7
    LD B, A
    LD A, C
    ADD A, 7
    LD C, A
    CALL GET_PX_TILE
    CALL .mb_st
    JR Z, .mb_yes
    POP IX
    POP DE
    POP BC
    ; Check Emerald overlap at (B, C)
    PUSH BC
    PUSH DE
    PUSH IX
    LD A, $FF
    CALL FIND_EMERALD_OVERLAP
    JR Z, .mb_yes
    ; Check other Enemy/Egg overlap at (B, C)
    LD A, (TMP_9)
    CALL FIND_ENEMY_OVERLAP
    JR Z, .mb_yes
    POP IX
    POP DE
    POP BC
    LD A, 1
    OR A                ; NZ = clear
    RET
.mb_yes:
    POP IX
    POP DE
    POP BC
    XOR A               ; Z = blocked!
    RET
.mb_st:
    CP 1
    RET Z
    CP 5
    RET Z
    CP 6
    RET Z
    CP 7
    RET Z
    CP 9
    RET Z
    CP 10
    RET Z
    LD A, 1
    OR A
    RET

EGG_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Lolo (Bright Cyan $07)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 8
    LD C, 0
    JR Z, .lp_s
    LD C, 1
.lp_s:
    LD (HL), C
    INC HL
    LD (HL), $07
    INC HL

    ; Sprites 1..3: Enemies / Pushable Eggs
    LD IX, RAM_ENEMIES
    LD B, 3
.es_lp:
    LD A, (IX+0)
    OR A
    JR Z, .es_n
    LD A, (IX+4)
    CP 2
    JR Z, .es_n
    LD A, (IX+3)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+2)
    LD (HL), A
    INC HL
    LD A, (IX+4)
    CP 1
    JR NZ, .es_nm
    LD (HL), 5
    INC HL
    LD (HL), $0F
    INC HL
    JR .es_n
.es_nm:
    LD A, (IX+1)
    ADD A, 2
    LD (HL), A
    INC HL
    LD A, (IX+1)
    OR A
    LD C, $03
    JR Z, .es_c
    CP 1
    LD C, $0D
    JR Z, .es_c
    LD C, $09
.es_c:
    LD (HL), C
    INC HL
.es_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .es_lp

    ; Sprite 4: Magic Shot
    LD A, (SHOT_ACT)
    OR A
    JR Z, .sat_e
    LD A, (SHOT_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHOT_X)
    LD (HL), A
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), $07
    INC HL

.sat_e:
    LD (HL), $D0
    RET

EGG_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_ROOM
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_HEART
    LD B, 76
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SHOT
    LD B, 160
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_LIVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_SCORE
    LD B, 76
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 15
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD DE, RAM_HUD_PGT + 256 + 113
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 192
    LD DE, RAM_HUD_PGT + 256 + 193
    LD BC, 15
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 15
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 112
    LD DE, RAM_HUD_PGT + 512 + 113
    LD BC, 31
    LD (HL), 0
    LDIR

    LD A, (G_ROOM)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_HEARTS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    LD B, 124
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_HTOT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 130
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_SHOTS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 192
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 112
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 127
    LD C, 18
    CALL HUD_DRAW_STR

    DI
    LD HL, VRAM_PGT2 + 256 + 40
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 40
    LD C, VDP_DATA
    LD B, 16
    OTIR
    LD HL, VRAM_PGT2 + 256 + 112
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD C, VDP_DATA
    LD B, 32
    OTIR
    LD HL, VRAM_PGT2 + 256 + 192
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 192
    LD C, VDP_DATA
    LD B, 16
    OTIR
    LD HL, VRAM_PGT2 + 512 + 40
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 512 + 40
    LD C, VDP_DATA
    LD B, 16
    OTIR
    LD HL, VRAM_PGT2 + 512 + 112
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 512 + 112
    LD C, VDP_DATA
    LD B, 32
    OTIR
    EI
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_FIRE), A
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
    LD (V_KEY_FIRE), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_FIRE), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_FIRE), A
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
    LD (V_KEY_FIRE), A
    RET

EGG_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    CP 5
    JP Z, .s5
    LD A, 4
    LD E, $A0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $34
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
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $1E
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s5:
    LD A, 4
    LD E, $70
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 8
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
    LD BC, 16*8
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
    LD B, 176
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

STR_TITLE:     DB "EGGERLAND 8X8", 0
STR_BADGE:     DB "[4PX HALF]", 0
STR_ROOM:      DB "ROOM", 0
STR_HEART:     DB "HEART", 0
STR_SLASH:     DB "/", 0
STR_SHOT:      DB "SHOT", 0
STR_LIVES:     DB "LIVES", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_KEY_GUIDE: DB "[ARROWS]4PX MOVE/PUSH  [Z/X/SP]SHOT  [R]RETRY", 0

MSG_B1:        DB "> EGGERLAND 8X8 (4-WAY 4PX HALF-TILE ENGINE)!", 0
MSG_B2:        DB "> PUSH EMERALDS & EGGS 4PX IN ALL 4 DIRECTIONS!", 0
MSG_B3:        DB "> HALF-TILE EMERALDS BLOCK MEDUSA! [R]RETRY", 0
MSG_EGG:       DB "> ENEMY EGGED! PUSH 4PX OR INTO RIVER!", 0
MSG_BRG:       DB "> EGG BRIDGE FLOATING! CROSS THE RIVER!", 0
MSG_CHEST:     DB "> ALL HEARTS! TREASURE CHEST UNLOCKED!", 0
MSG_DOOR:      DB "> JEWEL TAKEN! EXIT DOOR OPENED!", 0
MSG_MED:       DB "> MEDUSA GAZE! SHIELD HER WITH EMERALD!", 0
MSG_ALMA:      DB "> CAUGHT BY ALMA! RETRYING ROOM...", 0
MSG_SINK:      DB "> EGG BRIDGE SANK! RETRYING ROOM...", 0
MSG_CLR:       DB "> ROOM CLEAR! +1000 BONUS! NEXT CHAMBER!", 0
MSG_RETRY:     DB "> ROOM RESET! TRY ANOTHER STRATEGY!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/egg_assets/egg_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/egg_assets/egg_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/egg_assets/egg_pct.bin"
    ORG $6800
DATA_ROOMS:
    INCBIN "build/egg_assets/egg_rooms.bin"
"""

def build_eggerland():
    rm_bin = encode_rooms()
    rm_path = os.path.join(BASE_DIR, "build", "egg_assets", "egg_rooms.bin")
    os.makedirs(os.path.dirname(rm_path), exist_ok=True)
    with open(rm_path, "wb") as f:
        f.write(rm_bin)
    src = make_eggerland_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_eggerland.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_eggerland.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_eggerland.rom (Rev 2): {len(rom)}B (used {used}B / 32768B, rooms={len(rm_bin)}B)")

if __name__ == "__main__":
    build_eggerland()
