#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #19 — INERTIA 86 (build/pj06_inertia.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 7x7 Inertia Ice-Sliding Gem-Collection Puzzle (3 BFS-Verified Stages!)
  - Smooth 30-tile/s Ice Sliding Animation, Walls, Stop Pads, Gems & Mines,
    [ARROWS]:Slide until Wall/Stop Pad, [R]:Retry & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 BFS-Verified 7x7 Inertia Stages: '.'=Ice, '#'=Wall, 'S'=Stop, 'G'=Gem, 'M'=Mine, 'P'=Start(Stop)
INERTIA_STAGES = [
    # Stage 1 (4 Gems)
    [
        "P..G..#",
        ".#....M",
        "...S...",
        "G.#...G",
        "..M..#.",
        ".S...G.",
        "#......",
    ],
    # Stage 2 (5 Gems)
    [
        "P...G.#",
        ".#.M...",
        "G..S..G",
        ".#...#.",
        "...M...",
        "G..#..G",
        "#..S...",
    ],
    # Stage 3 (5 Gems)
    [
        "#..G..P",
        ".....#.",
        "G..S.M.",
        "..#..G.",
        "..M...#",
        "G..S..G",
        ".......",
    ],
]


def verify_inertia(rows):
    char_map = {".": 0, "#": 1, "S": 2, "P": 2, "G": 3, "M": 4}
    grid = []
    gems = {}
    sx, sy = 0, 0
    for r in range(7):
        assert len(rows[r]) == 7
        for c in range(7):
            ch = rows[r][c]
            if ch == "P":
                sx, sy = c, r
            elif ch == "G":
                gems[(r, c)] = len(gems)
            grid.append(char_map[ch])
    n_gems = len(gems)
    full_mask = (1 << n_gems) - 1

    from collections import deque
    q = deque([(sx, sy, 0)])
    vis = {(sx, sy, 0)}
    solved = False
    while q:
        x, y, mask = q.popleft()
        if mask == full_mask:
            solved = True
            break
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            cx, cy, cm = x, y, mask
            dead = False
            while True:
                nx, ny = cx + dx, cy + dy
                if not (0 <= nx < 7 and 0 <= ny < 7):
                    break
                cell = grid[ny * 7 + nx]
                if cell == 1:  # Wall
                    break
                cx, cy = nx, ny
                if cell == 4:  # Mine
                    dead = True
                    break
                if cell == 3:  # Gem
                    cm |= (1 << gems[(cy, cx)])
                if cell == 2:  # Stop pad
                    break
            if not dead and (cx, cy, cm) not in vis:
                vis.add((cx, cy, cm))
                q.append((cx, cy, cm))
    assert solved, f"Unsolvable Inertia stage: {rows}"
    return grid, sx, sy, n_gems


def build_in_levels():
    blob = bytearray()
    for stg in INERTIA_STAGES:
        grid, sx, sy, ng = verify_inertia(stg)
        blob.extend(grid)
        blob.append(sx)
        blob.append(sy)
        blob.append(ng)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle4_assets")
    with open(os.path.join(out_dir, "in_levels.bin"), "wb") as f:
        f.write(blob)


def make_inertia_z80():
    build_in_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
I_STATE     EQU $C502       ; 0=IDLE, 1=SOLVED, 2=DEAD, 3=SLIDING
PLR_X       EQU $C503       ; 0..6
PLR_Y       EQU $C504       ; 0..6
DIR_DX      EQU $C505       ; signed
DIR_DY      EQU $C506       ; signed
SLIDE_TMR   EQU $C507
GEMS_LEFT   EQU $C508
GEMS_TOT    EQU $C509
MOVES       EQU $C50A       ; u16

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
K_RST       EQU $C52D
OLD_U       EQU $C52E
OLD_D       EQU $C52F
OLD_L       EQU $C530
OLD_R       EQU $C531
OLD_ACT     EQU $C532
OLD_RST     EQU $C533

GRID        EQU $C540       ; 49B (0=ice, 1=wall, 2=stop, 3=gem, 4=mine)
LINE_STR    EQU $C580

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
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 168
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 168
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
    CALL IN_UPDATE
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
    LD DE, 52
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, GRID
    LD BC, 49
    LDIR
    LD A, (HL)
    LD (PLR_X), A
    INC HL
    LD A, (HL)
    LD (PLR_Y), A
    INC HL
    LD A, (HL)
    LD (GEMS_TOT), A
    LD (GEMS_LEFT), A

    XOR A
    LD (I_STATE), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (MOVES), HL
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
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
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 0..4 -> base = 1 + a*4
    ADD A, A
    ADD A, A
    INC A
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    INC DE
    INC IX
    INC IX
    DJNZ .rb_x
    PUSH DE
    LD DE, 50
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

IN_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .in_s
    JP INIT_STAGE
.in_s:
    LD A, (I_STATE)
    OR A
    JR Z, .idle
    CP 3
    JP Z, .sliding
    CP 1
    RET NZ
    ; Solved -> [Z] next stage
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

.idle:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, $FF
    LD (DIR_DX), A
    XOR A
    LD (DIR_DY), A
    JR .start_slide
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_u
    LD A, 1
    LD (DIR_DX), A
    XOR A
    LD (DIR_DY), A
    JR .start_slide
.ck_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_d
    XOR A
    LD (DIR_DX), A
    LD A, $FF
    LD (DIR_DY), A
    JR .start_slide
.ck_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    XOR A
    LD (DIR_DX), A
    LD A, 1
    LD (DIR_DY), A

.start_slide:
    ; Only slide if first step is inside 7x7 and not Wall(1)
    CALL CAN_STEP_NEXT
    OR A
    RET Z
    LD HL, (MOVES)
    INC HL
    LD (MOVES), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 3
    LD (I_STATE), A
    LD A, 1
    LD (SLIDE_TMR), A
    LD A, 1
    CALL PLAY_SFX
    RET

.sliding:
    LD A, (SLIDE_TMR)
    DEC A
    LD (SLIDE_TMR), A
    RET NZ
    LD A, 2
    LD (SLIDE_TMR), A

    CALL CAN_STEP_NEXT
    OR A
    JR Z, .stop_now

    ; Advance PLR_X, PLR_Y
    LD A, (DIR_DX)
    LD HL, PLR_X
    ADD A, (HL)
    LD (HL), A
    LD A, (DIR_DY)
    LD HL, PLR_Y
    ADD A, (HL)
    LD (HL), A

    ; Inspect cell
    CALL GET_PLR_HL
    LD A, (HL)
    CP 4                    ; Mine!
    JR Z, .hit_mine
    CP 3                    ; Gem!
    JR Z, .got_gem
    CP 2                    ; Stop Pad!
    JR Z, .stop_now
    RET

.got_gem:
    LD (HL), 0              ; remove gem
    LD HL, GEMS_LEFT
    DEC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    CALL RENDER_BOARD
    LD A, 3
    CALL PLAY_SFX
    LD A, (GEMS_LEFT)
    OR A
    RET NZ
    LD A, 1
    LD (I_STATE), A
    LD A, 2                 ; "ALL GEMS COLLECTED!! [Z]:NEXT [R]:RETRY"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

.hit_mine:
    LD A, 2
    LD (I_STATE), A
    LD A, 1                 ; "BOOM!! HIT A MINE!! PRESS [R] TO RETRY!"
    CALL SET_MSG_A
    LD A, 5
    JP PLAY_SFX

.stop_now:
    XOR A
    LD (I_STATE), A
    RET

; Returns A=1 if (PLR_X+DIR_DX, PLR_Y+DIR_DY) is in 0..6 and != Wall(1), else 0
CAN_STEP_NEXT:
    LD A, (PLR_X)
    LD HL, DIR_DX
    ADD A, (HL)
    CP 7
    JR NC, .cs_no
    LD B, A
    LD A, (PLR_Y)
    LD HL, DIR_DY
    ADD A, (HL)
    CP 7
    JR NC, .cs_no
    CALL MUL7_A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .cs_no
    LD A, 1
    RET
.cs_no:
    XOR A
    RET

GET_PLR_HL:
    LD A, (PLR_Y)
    CALL MUL7_A
    LD HL, PLR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    RET

MUL7_A:
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB D
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (PLR_Y)
    ADD A, A
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (PLR_X)
    ADD A, A
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD A, (I_STATE)
    CP 2
    LD A, 15                ; White ball
    JR NZ, .sc
    LD A, 8                 ; Red when hit mine
.sc:
    LD (IY+3), A
    LD (IY+4), $D0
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
    JP NZ, IN_R17
    BIT 1, (HL)
    JP NZ, IN_R18
    BIT 2, (HL)
    JP NZ, IN_R20L
    BIT 3, (HL)
    JP NZ, IN_R20R
    RET
IN_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (GEMS_LEFT)
    LD HL, LINE_STR + 13
    CALL FMT2_A_HL
    LD HL, (MOVES)
    LD DE, LINE_STR + 19
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
IN_R18:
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
IN_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
IN_R20R:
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
FMT3_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET
FMT_DIV_DE:
    LD B, '0'
.fl:
    OR A
    SBC HL, DE
    JR C, .fo
    INC B
    JR .fl
.fo:
    ADD HL, DE
    LD (IX+0), B
    INC IX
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

STR_R17_STATIC: DB "INERTIA STG:1/3 GEMS:00 MV:000                          ", 0
STR_R18_STATIC: DB "ICE   : SLIDE TO WALL/STOP [7X7]                        ", 0
TPL_R17_DYN:    DB "STG:1/3 GEMS:00 MV:000          ", 0
TPL_R18_DYN:    DB "SLIDE TO WALL/STOP [7X7]        ", 0
STR_CTRL:       DB "ARROWS:SLIDE  [R]:RETRY STAGE                           ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "COLLECT ALL GEMS ON ICE! AVOID RED MINES!               ", 0
M_1:            DB "BOOM!! HIT A MINE!! PRESS [R] TO RETRY STAGE!           ", 0
M_2:            DB "ALL GEMS COLLECTED!! ICE CLEARED! [Z]:NEXT [R]:RETRY    ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle4_assets/in_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle4_assets/in_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle4_assets/in_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle4_assets/in_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle4_assets/in_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle4_assets/in_levels.bin"
"""


def build_inertia():
    src = make_inertia_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_inertia.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_inertia.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_inertia.rom (INERTIA 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_inertia()
