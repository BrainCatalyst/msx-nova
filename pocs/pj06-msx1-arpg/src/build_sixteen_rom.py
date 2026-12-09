#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #23 — SIXTEEN 86 (build/pj06_sixteen.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Toroidal Row/Col Wrap-Around Slide Puzzle (3 Solvable Stages!)
  - [ARROWS]:Move, [Z]:Toggle Shift Lock -> [ARROWS]:Shift Row/Col Toroidally,
    [R]:Reset & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# Each stage defined as sequence of ('R', row, dir) or ('C', col, dir) shifts from 1..16
SIXTEEN_SHUFFLES = [
    [('R', 0, 1), ('C', 1, 1), ('R', 2, -1), ('C', 3, -1)],
    [('R', 1, 1), ('C', 0, 1), ('R', 3, -1), ('C', 2, -1), ('R', 0, 1), ('C', 3, 1)],
    [('C', 1, 1), ('R', 1, -1), ('C', 2, -1), ('R', 2, 1), ('C', 0, 1), ('R', 3, -1), ('C', 3, 1), ('R', 0, -1)],
]


def build_sx_levels():
    blob = bytearray()
    for moves in SIXTEEN_SHUFFLES:
        g = list(range(1, 17))
        for kind, idx, d in moves:
            if kind == 'R':
                row = [g[idx * 4 + c] for c in range(4)]
                if d > 0:
                    row = [row[-1]] + row[:-1]
                else:
                    row = row[1:] + [row[0]]
                for c in range(4):
                    g[idx * 4 + c] = row[c]
            else:
                col = [g[r * 4 + idx] for r in range(4)]
                if d > 0:
                    col = [col[-1]] + col[:-1]
                else:
                    col = col[1:] + [col[0]]
                for r in range(4):
                    g[r * 4 + idx] = col[r]
        assert g != list(range(1, 17))
        blob.extend(g)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle5_assets")
    with open(os.path.join(out_dir, "sx_levels.bin"), "wb") as f:
        f.write(blob)


def make_sixteen_z80():
    build_sx_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
S_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
SHIFT_LOCK  EQU $C505       ; 0=MOVE, 1=SHIFT ROW/COL
OK_CNT      EQU $C506       ; 0..16
MOVES       EQU $C507       ; u16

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

GRID        EQU $C540       ; 16B (1..16)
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
    LD BC, 400
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 400
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 400
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 400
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
    CALL SX_UPDATE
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
    LD DE, 16
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, GRID
    LD BC, 16
    LDIR

    XOR A
    LD (S_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (SHIFT_LOCK), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (MOVES), HL
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL COUNT_OK
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

COUNT_OK:
    LD HL, GRID
    LD B, 16
    LD C, 1
    LD D, 0
.co_l:
    LD A, (HL)
    CP C
    JR NZ, .co_n
    INC D
.co_n:
    INC HL
    INC C
    DJNZ .co_l
    LD A, D
    LD (OK_CNT), A
    RET

; Render 4x4 24x24px cells at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD B, 4
    LD C, 0
.rb_y:
    PUSH BC
    LD B, 4
    LD E, 0
.rb_x:
    PUSH BC
    PUSH DE
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    LD B, A
    ADD A, A
    ADD A, B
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
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 1..16
    LD B, A
    INC E
    CP E                    ; matches target 1..16?
    JR Z, .is_ok
    ; White box (1..8) + Label 17..32
    LD (IX+0), 8
    LD (IX+1), 1
    LD (IX+2), 2
    LD (IX+32), 3
    LD (IX+34), 4
    LD (IX+64), 5
    LD (IX+65), 6
    LD (IX+66), 7
    LD A, B
    ADD A, 16
    LD (IX+33), A
    JR .nx
.is_ok:
    ; Cream box (9..16) + Label 33..48
    LD (IX+0), 16
    LD (IX+1), 9
    LD (IX+2), 10
    LD (IX+32), 11
    LD (IX+34), 12
    LD (IX+64), 13
    LD (IX+65), 14
    LD (IX+66), 15
    LD A, B
    ADD A, 32
    LD (IX+33), A
.nx:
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

SX_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .sx_s
    JP INIT_STAGE
.sx_s:
    LD A, (S_STATE)
    CP 2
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

.st_rn:
    CALL COUNT_OK
    CALL RENDER_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (OK_CNT)
    CP 16
    JR Z, .win
    XOR A
    LD (S_STATE), A
    RET
.win:
    LD A, 1
    LD (S_STATE), A
    LD A, 1                 ; "SIXTEEN SOLVED!! 01..16 ALIGNED! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

.play:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_dir
    LD A, (SHIFT_LOCK)
    XOR 1
    LD (SHIFT_LOCK), A
    LD A, 1
    CALL PLAY_SFX

.ck_dir:
    LD A, (SHIFT_LOCK)
    OR A
    JR NZ, .shift_mode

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
    CP 3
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
    RET Z
    LD A, (CUR_Y)
    CP 3
    RET NC
    INC A
    LD (CUR_Y), A
    LD A, 1
    JP PLAY_SFX

.shift_mode:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .sh_r
    CALL SHIFT_ROW_L
    JR .sh_done
.sh_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .sh_u
    CALL SHIFT_ROW_R
    JR .sh_done
.sh_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .sh_d
    CALL SHIFT_COL_U
    JR .sh_done
.sh_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    CALL SHIFT_COL_D
.sh_done:
    LD HL, (MOVES)
    INC HL
    LD (MOVES), HL
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (S_STATE), A
    RET

SHIFT_ROW_L:
    CALL ROW_HL
    LD A, (HL)
    LD B, A
    INC HL
    LD A, (HL)
    DEC HL
    LD (HL), A
    INC HL
    INC HL
    LD A, (HL)
    DEC HL
    LD (HL), A
    INC HL
    INC HL
    LD A, (HL)
    DEC HL
    LD (HL), A
    INC HL
    LD (HL), B
    LD A, (CUR_X)
    DEC A
    AND 3
    LD (CUR_X), A
    RET

SHIFT_ROW_R:
    CALL ROW_HL
    INC HL
    INC HL
    INC HL
    LD A, (HL)
    LD B, A
    DEC HL
    LD A, (HL)
    INC HL
    LD (HL), A
    DEC HL
    DEC HL
    LD A, (HL)
    INC HL
    LD (HL), A
    DEC HL
    DEC HL
    LD A, (HL)
    INC HL
    LD (HL), A
    DEC HL
    LD (HL), B
    LD A, (CUR_X)
    INC A
    AND 3
    LD (CUR_X), A
    RET

SHIFT_COL_U:
    CALL COL_HL
    LD A, (HL)
    LD B, A
    LD DE, 4
    ADD HL, DE
    LD A, (HL)
    SBC HL, DE
    LD (HL), A
    ADD HL, DE
    ADD HL, DE
    LD A, (HL)
    SBC HL, DE
    LD (HL), A
    ADD HL, DE
    ADD HL, DE
    LD A, (HL)
    SBC HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    LD A, (CUR_Y)
    DEC A
    AND 3
    LD (CUR_Y), A
    RET

SHIFT_COL_D:
    CALL COL_HL
    LD DE, 12
    ADD HL, DE
    LD A, (HL)
    LD B, A
    LD DE, 4
    OR A
    SBC HL, DE
    LD A, (HL)
    ADD HL, DE
    LD (HL), A
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    LD A, (HL)
    ADD HL, DE
    LD (HL), A
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    LD A, (HL)
    ADD HL, DE
    LD (HL), A
    OR A
    SBC HL, DE
    LD (HL), B
    LD A, (CUR_Y)
    INC A
    AND 3
    LD (CUR_Y), A
    RET

ROW_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    RET
COL_HL:
    LD A, (CUR_X)
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (S_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 3
    LD (IY+0), A
    LD A, (CUR_X)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD (IY+1), A
    LD (IY+2), 0
    LD A, (SHIFT_LOCK)
    OR A
    LD A, 11
    JR Z, .sc
    LD A, 8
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
    JP NZ, SX_R17
    BIT 1, (HL)
    JP NZ, SX_R18
    BIT 2, (HL)
    JP NZ, SX_R20L
    BIT 3, (HL)
    JP NZ, SX_R20R
    RET
SX_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (OK_CNT)
    LD HL, LINE_STR + 11
    CALL FMT2_A_HL
    LD HL, (MOVES)
    LD DE, LINE_STR + 20
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SX_R18:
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
SX_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SX_R20R:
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

STR_R17_STATIC: DB "SIXTEEN STG:1/3 OK:00/16 MV:000                         ", 0
STR_R18_STATIC: DB "TORUS : WRAP-AROUND 01..16 [4X4]                        ", 0
TPL_R17_DYN:    DB "STG:1/3 OK:00/16 MV:000         ", 0
TPL_R18_DYN:    DB "WRAP-AROUND 01..16 [4X4]        ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:SHIFT LOCK+ARROWS  [R]:RESET           ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "SHIFT ROWS & COLS TOROIDALLY TO ALIGN 01..16!           ", 0
M_1:            DB "SIXTEEN SOLVED!! 01..16 ALIGNED! [Z]:NEXT [R]:RETRY     ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle5_assets/sx_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle5_assets/sx_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle5_assets/sx_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle5_assets/sx_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle5_assets/sx_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle5_assets/sx_levels.bin"
"""


def build_sixteen():
    src = make_sixteen_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_sixteen.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_sixteen.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_sixteen.rom (SIXTEEN 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_sixteen()
