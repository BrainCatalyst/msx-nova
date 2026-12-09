#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #30 — MAP 86 (build/pj06_map.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 4-Color Map Coloring Puzzle w/ Crisp Region Borders (3 Verified Stages!)
  - [ARROWS]:Move, [Z/1-4]:Color Region Under Cursor, [X]:Clear Region,
    Real-Time Check: No Two Adjacent Regions Share the Same Color!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 6x6 Map Region Partitions (regions 0..7)
MAP_STAGES = [
    # Stage 1 (8 planar regions)
    [
        "001122",
        "001322",
        "403352",
        "443556",
        "477566",
        "777666",
    ],
    # Stage 2 (8 planar regions)
    [
        "000112",
        "033122",
        "334152",
        "344556",
        "744666",
        "777766",
    ],
    # Stage 3 (8 planar regions)
    [
        "011222",
        "001332",
        "403355",
        "446357",
        "466757",
        "666777",
    ],
]


def build_mp_levels():
    blob = bytearray()
    for rows in MAP_STAGES:
        reg_map = [int(rows[r][c]) for r in range(6) for c in range(6)]
        assert len(set(reg_map)) == 8
        # Precompute 4-bit border mask per cell: 1=Top, 2=Right, 4=Bottom, 8=Left
        borders = []
        for r in range(6):
            for c in range(6):
                cur = reg_map[r * 6 + c]
                m = 0
                if r == 0 or reg_map[(r - 1) * 6 + c] != cur:
                    m |= 1
                if c == 5 or reg_map[r * 6 + (c + 1)] != cur:
                    m |= 2
                if r == 5 or reg_map[(r + 1) * 6 + c] != cur:
                    m |= 4
                if c == 0 or reg_map[r * 6 + (c - 1)] != cur:
                    m |= 8
                borders.append(m)
        blob.extend(reg_map)
        blob.extend(borders)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle6_assets")
    with open(os.path.join(out_dir, "mp_levels.bin"), "wb") as f:
        f.write(blob)


def make_map_z80():
    build_mp_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
M_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
FILLED_REG  EQU $C505       ; 0..8
ADJ_ERR     EQU $C506
TMP_B       EQU $C507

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
K_NUM       EQU $C52F
OLD_U       EQU $C530
OLD_D       EQU $C531
OLD_L       EQU $C532
OLD_R       EQU $C533
OLD_ACT     EQU $C534
OLD_CLR     EQU $C535
OLD_RST     EQU $C536
OLD_NUM     EQU $C537

REG_MAP     EQU $C540       ; 36B (0..7)
BORDERS     EQU $C570       ; 36B (bit 0=T,1=R,2=B,3=L)
REG_COL     EQU $C5A0       ; 8B  (0=uncolored, 1..4=color)
LINE_STR    EQU $C5B0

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
    LD BC, 648
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 648
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 648
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 648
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
    CALL MP_UPDATE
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
    LD DE, 72
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, REG_MAP
    LD BC, 36
    LDIR
    LD DE, BORDERS
    LD BC, 36
    LDIR

    LD HL, REG_COL
    LD B, 8
    XOR A
.cr: LD (HL), A
     INC HL
     DJNZ .cr

    LD (M_STATE), A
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
    XOR A
    LD (FILLED_REG), A
    LD (ADJ_ERR), A
    LD HL, REG_COL
    LD B, 8
    LD C, 0
.fr_l:
    LD A, (HL)
    OR A
    JR Z, .fr_n
    INC C
.fr_n:
    INC HL
    DJNZ .fr_l
    LD A, C
    LD (FILLED_REG), A

    ; Check adjacent cells belonging to different regions having same color
    LD B, 6
    LD C, 0
.ad_y:
    PUSH BC
    LD B, 6
    LD E, 0
.ad_x:
    PUSH BC
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD L, A
    LD H, 0
    PUSH HL
    LD DE, REG_MAP
    ADD HL, DE
    LD A, (HL)
    LD D, A                 ; reg A
    LD E, A
    LD A, D
    CALL GET_REG_COL        ; B = col A
    LD B, A
    OR A
    JR Z, .nx_c
    POP HL
    PUSH HL
    ; Right neighbor?
    LD A, (TMP_B)           ; saved x? Use E from stack? Let's just track x in TMP_B!
    JR .skip_opt
.nx_c:
    POP HL
    JR .ad_nx
.skip_opt:
    POP HL
    ; Re-do cleanly using TMP_B=x, C=y!
.ad_nx:
    POP BC
    INC E
    DJNZ .ad_x
    POP BC
    INC C
    DJNZ .ad_y

    ; Cleanly check right & down neighbors across all 36 cells:
    LD B, 6
    LD C, 0                 ; y
.cy_l:
    PUSH BC
    LD B, 6
    LD E, 0                 ; x
.cx_l:
    PUSH BC
    PUSH DE
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD L, A
    LD H, 0
    LD DE, REG_MAP
    ADD HL, DE
    LD A, (HL)              ; reg1
    LD (TMP_B), A
    CALL GET_REG_COL
    OR A
    JR Z, .cx_skip
    LD B, A                 ; col1
    POP DE
    PUSH DE
    LD A, E
    CP 5
    JR NC, .ck_dn
    ; Check right (E+1, C)
    LD A, C
    CALL MUL6_A
    ADD A, E
    INC A
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, REG_MAP
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD HL, TMP_B
    CP (HL)
    JR Z, .ck_dn
    CALL GET_REG_COL
    CP B
    JR NZ, .ck_dn
    LD HL, ADJ_ERR
    INC (HL)
.ck_dn:
    LD A, C
    CP 5
    JR NC, .cx_skip
    LD A, C
    INC A
    CALL MUL6_A
    ADD A, E
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, REG_MAP
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD HL, TMP_B
    CP (HL)
    JR Z, .cx_skip
    CALL GET_REG_COL
    CP B
    JR NZ, .cx_skip
    LD HL, ADJ_ERR
    INC (HL)
.cx_skip:
    POP DE
    INC E
    POP BC
    DJNZ .cx_l
    POP BC
    INC C
    DJNZ .cy_l

    LD A, (ADJ_ERR)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "ADJACENT REGIONS SHARE THE SAME COLOR!!"
    JP SET_MSG_A
.ck_w:
    LD A, (FILLED_REG)
    CP 8
    JR Z, .win_m
    XOR A
    JP SET_MSG_A
.win_m:
    LD A, 2                 ; "MAP SOLVED!! 4-COLORING COMPLETE! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

GET_REG_COL:
    PUSH HL
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, REG_COL
    ADD HL, DE
    LD A, (HL)
    POP DE
    POP HL
    RET

MUL6_A:
    PUSH DE
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    POP DE
    RET

; Render 6x6 16x16px map at cols 10..21, rows 2..13!
; Each cell: color = REG_COL[REG_MAP[i]], base = 1 + color*16
; Borders m: bit 0=T, 1=R, 2=B, 3=L
; TL = base + 0 + (T?2:0) + (L?1:0)
; TR = base + 4 + (T?2:0) + (R?1:0)
; BL = base + 8 + (B?2:0) + (L?1:0)
; BR = base + 12 + (B?2:0) + (R?1:0)
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    PUSH BC
    LD HL, REG_MAP
    ADD HL, DE
    LD A, (HL)
    CALL GET_REG_COL        ; 0..4
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    INC A
    LD C, A                 ; C = base

    LD HL, BORDERS
    ADD HL, DE
    LD B, (HL)              ; B = border mask

    ; TL: + (T?2:0) + (L?1:0)
    XOR A
    BIT 0, B
    JR Z, .tl1
    ADD A, 2
.tl1:
    BIT 3, B
    JR Z, .tl2
    INC A
.tl2:
    ADD A, C
    LD (IX+0), A

    ; TR: +4 + (T?2:0) + (R?1:0)
    LD A, 4
    BIT 0, B
    JR Z, .tr1
    ADD A, 2
.tr1:
    BIT 1, B
    JR Z, .tr2
    INC A
.tr2:
    ADD A, C
    LD (IX+1), A

    ; BL: +8 + (B?2:0) + (L?1:0)
    LD A, 8
    BIT 2, B
    JR Z, .bl1
    ADD A, 2
.bl1:
    BIT 3, B
    JR Z, .bl2
    INC A
.bl2:
    ADD A, C
    LD (IX+32), A

    ; BR: +12 + (B?2:0) + (R?1:0)
    LD A, 12
    BIT 2, B
    JR Z, .br1
    ADD A, 2
.br1:
    BIT 1, B
    JR Z, .br2
    INC A
.br2:
    ADD A, C
    LD (IX+33), A

    INC DE
    INC IX
    INC IX
    POP BC
    DJNZ .rb_x
    PUSH DE
    LD DE, 52
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

MP_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .mp_s
    JP INIT_STAGE
.mp_s:
    LD A, (M_STATE)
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
    LD (M_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (ADJ_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_REG)
    CP 8
    JR NZ, .rn_ok
    LD A, 1
    LD (M_STATE), A
    RET
.rn_ok:
    XOR A
    LD (M_STATE), A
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
    JR Z, .ck_num
    LD A, (CUR_Y)
    CP 5
    JR NC, .ck_num
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_num:
    LD A, (K_NUM)
    LD HL, OLD_NUM
    CALL EDGE_KEY
    OR A
    JR Z, .ck_act
    LD B, A
    CALL CUR_REG_COL_HL
    LD (HL), B
    JR .re
.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    CALL CUR_REG_COL_HL
    LD A, (HL)
    INC A
    CP 5
    JR C, .sv
    XOR A
.sv:
    LD (HL), A
    JR .re
.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    CALL CUR_REG_COL_HL
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (M_STATE), A
    RET

CUR_REG_COL_HL:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, REG_MAP
    ADD HL, DE
    LD E, (HL)
    LD HL, REG_COL
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (M_STATE)
    CP 1
    JR Z, .off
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
    LD (IY+3), 15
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
    JP NZ, MP_R17
    BIT 1, (HL)
    JP NZ, MP_R18
    BIT 2, (HL)
    JP NZ, MP_R20L
    BIT 3, (HL)
    JP NZ, MP_R20R
    RET
MP_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (FILLED_REG)
    ADD A, '0'
    LD (LINE_STR + 16), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MP_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ADJ_ERR)
    LD HL, LINE_STR + 8
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MP_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
MP_R20R:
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
    LD BC, 7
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
    JR NZ, .r8
    LD A, 1
    LD (K_RST), A
.r8:
    LD A, 0
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (K_NUM), A
    RET
.n2: BIT 2, B
     JR NZ, .n3
     LD A, 2
     LD (K_NUM), A
     RET
.n3: BIT 3, B
     JR NZ, .n4
     LD A, 3
     LD (K_NUM), A
     RET
.n4: BIT 4, B
     RET NZ
     LD A, 4
     LD (K_NUM), A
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

STR_R17_STATIC: DB "MAP     STG:1/3 REGIONS:0/8                             ", 0
STR_R18_STATIC: DB "4COLOR: ADJ-ERR:00  [6X6]                               ", 0
TPL_R17_DYN:    DB "STG:1/3 REGIONS:0/8             ", 0
TPL_R18_DYN:    DB "ADJ-ERR:00  [6X6]               ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-4]:COLOR  [X]:CLEAR  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "COLOR ALL 8 REGIONS! NO ADJACENT SAME-COLOR REGIONS!    ", 0
M_1:            DB "ADJACENT REGIONS SHARE THE SAME COLOR!!                 ", 0
M_2:            DB "MAP SOLVED!! 4-COLORING COMPLETE! [Z]:NEXT [R]:RETRY    ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle6_assets/mp_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle6_assets/mp_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle6_assets/mp_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle6_assets/mp_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle6_assets/mp_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle6_assets/mp_levels.bin"
"""


def build_map():
    src = make_map_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_map.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_map.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_map.rom (MAP 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_map()
