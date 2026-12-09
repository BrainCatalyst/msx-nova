#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #18 — SIGNPOST 86 (build/pj06_signpost.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Signpost 8-Direction Arrow Chain Puzzle (3 Verified Stages!)
  - 24x24px (3x3 Tile) Cells w/ 4x8 Number Labels (01..16) + 8-Way Arrows,
    [Z] on Numbered Cell to Link -> Move along Arrow -> [Z] to Chain Next Number,
    [X]:Unlink & 60-Col HUD!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 8 Directions: 0=U, 1=UR, 2=R, 3=DR, 4=D, 5=DL, 6=L, 7=UL
DIR_VEC = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def calc_dir(r1, c1, r2, c2):
    dr = r2 - r1
    dc = c2 - c1
    assert (dr, dc) != (0, 0)
    # Must align along one of 8 rays
    if dr == 0:
        return 2 if dc > 0 else 6
    if dc == 0:
        return 4 if dr > 0 else 0
    assert abs(dr) == abs(dc), f"Not 8-aligned: {(r1,c1)} -> {(r2,c2)}"
    if dr < 0 and dc > 0:
        return 1
    if dr > 0 and dc > 0:
        return 3
    if dr > 0 and dc < 0:
        return 5
    return 7


# 3 Verified 4x4 Hamiltonian Paths (16 cells, every step 8-ray aligned!)
SIGNPOST_PATHS = [
    # Stage 1: 16 unique cells, every consecutive pair aligned on 8 rays!
    [
        (0, 0), (0, 3), (3, 3), (3, 0), (1, 0), (1, 2), (3, 2), (2, 1),
        (2, 0), (0, 2), (1, 3), (2, 3), (2, 2), (1, 1), (0, 1), (3, 1),
    ],
    # Stage 2
    [
        (0, 0), (2, 2), (2, 0), (0, 2), (1, 3), (3, 1), (3, 0), (1, 0),
        (1, 2), (0, 1), (2, 1), (1, 1), (3, 3), (3, 2), (2, 3), (0, 3),
    ],
    # Stage 3
    [
        (3, 0), (0, 3), (0, 0), (3, 3), (1, 1), (1, 3), (2, 3), (2, 1),
        (0, 1), (0, 2), (2, 2), (3, 1), (2, 0), (1, 0), (1, 2), (3, 2),
    ],
]


def build_sp_levels():
    blob = bytearray()
    for path in SIGNPOST_PATHS:
        assert len(path) == 16 and len(set(path)) == 16
        arrows = [255] * 16
        fixed = [0] * 16
        for i in range(15):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            arrows[r1 * 4 + c1] = calc_dir(r1, c1, r2, c2)
        sr, sc = path[0]
        er, ec = path[15]
        fixed[sr * 4 + sc] = 1
        fixed[er * 4 + ec] = 16
        blob.extend(arrows)
        blob.extend(fixed)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle4_assets")
    with open(os.path.join(out_dir, "sp_levels.bin"), "wb") as f:
        f.write(blob)


def make_signpost_z80():
    build_sp_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
S_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
SRC_IDX     EQU $C505       ; 255=none, else 0..15
LINKED_CNT  EQU $C506       ; 2..16
TMP_A       EQU $C507
TMP_B       EQU $C508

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

ARROWS      EQU $C540       ; 16B (0..7 or 255=goal)
FIXED       EQU $C550       ; 16B (0, 1, 16)
NUMS        EQU $C560       ; 16B (0=unassigned, 1..16)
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
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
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
    CALL SP_UPDATE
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
    LD DE, 32
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, ARROWS
    LD BC, 16
    LDIR
    LD DE, FIXED
    LD BC, 16
    LDIR

    LD HL, FIXED
    LD DE, NUMS
    LD BC, 16
    LDIR

    XOR A
    LD (S_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 255
    LD (SRC_IDX), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL COUNT_LINKED
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

COUNT_LINKED:
    LD HL, NUMS
    LD B, 16
    LD C, 0
.cl_l:
    LD A, (HL)
    OR A
    JR Z, .cl_n
    INC C
.cl_n:
    INC HL
    DJNZ .cl_l
    LD A, C
    LD (LINKED_CNT), A
    RET

; Render 4x4 24x24px (3x3 tile) Signpost cells at cols 10..21, rows 2..13!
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
    LD HL, NUMS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .unlinked
    ; Linked/Fixed -> Cream fill + Cream borders + Label 30..46
    LD (IX+1), 54           ; T_C
    LD (IX+2), 48           ; TR_C
    LD (IX+32), 56          ; L_C
    LD (IX+34), 58          ; R_C
    LD (IX+64), 50          ; BL_C
    LD (IX+65), 60          ; B_C
    LD (IX+66), 52          ; BR_C
    ADD A, 30
    LD (IX+0), A
    JR .dr_arr
.unlinked:
    LD (IX+1), 53           ; T_W
    LD (IX+2), 47           ; TR_W
    LD (IX+32), 55          ; L_W
    LD (IX+34), 57          ; R_W
    LD (IX+64), 49          ; BL_W
    LD (IX+65), 59          ; B_W
    LD (IX+66), 51          ; BR_W
    LD (IX+0), 13           ; "--"

.dr_arr:
    LD HL, ARROWS
    ADD HL, DE
    LD A, (HL)
    CP 255
    JR Z, .is_flg
    ADD A, 4                ; 4..11
    JR .wr_c
.is_flg:
    LD A, 12                ; Goal Flag
.wr_c:
    LD (IX+33), A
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

SP_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .sp_s
    JP INIT_STAGE
.sp_s:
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
    CALL COUNT_LINKED
    CALL RENDER_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (LINKED_CNT)
    CP 16
    JR Z, .win
    XOR A
    LD (S_STATE), A
    RET
.win:
    LD A, 1
    LD (S_STATE), A
    LD A, 2                 ; "SIGNPOST SOLVED!! 01->16 CHAIN COMPLETE! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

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
    JR Z, .ck_act
    LD A, (CUR_Y)
    CP 3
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
    JP Z, .ck_clr
    CALL GET_CUR_IDX
    LD (TMP_A), A
    LD A, (SRC_IDX)
    CP 255
    JR NZ, .has_src
    ; Select SRC if NUMS[cur] is 1..15!
    LD A, (TMP_A)
    LD E, A
    LD D, 0
    LD HL, NUMS
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    CP 16
    RET Z
    LD A, (TMP_A)
    LD (SRC_IDX), A
    LD A, 1
    CALL PLAY_SFX
    RET

.has_src:
    ; Clicking same cell cancels lock
    LD B, A
    LD A, (TMP_A)
    CP B
    JR NZ, .try_link
    LD A, 255
    LD (SRC_IDX), A
    RET

.try_link:
    ; Check if TMP_A lies on SRC_IDX's arrow ray!
    CALL IS_ON_ARROW_RAY    ; returns A=1 if valid, else 0
    OR A
    JR NZ, .ray_ok
    LD A, 1                 ; "INVALID TARGET!! FOLLOW THE ARROW DIRECTION!"
    CALL SET_MSG_A
    LD A, 255
    LD (SRC_IDX), A
    RET
.ray_ok:
    ; SRC_NUM + 1
    LD A, (SRC_IDX)
    LD E, A
    LD D, 0
    LD HL, NUMS
    ADD HL, DE
    LD A, (HL)
    INC A
    LD B, A                 ; next_num = 2..16
    ; Check target NUMS[TMP_A] is 0 or == B (for 16)!
    LD A, (TMP_A)
    LD E, A
    LD HL, NUMS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .assign_n
    CP B
    JR Z, .assign_n
    LD A, 1
    CALL SET_MSG_A
    LD A, 255
    LD (SRC_IDX), A
    RET
.assign_n:
    LD (HL), B
    LD A, B
    CP 16
    JR Z, .end_chain
    LD A, (TMP_A)
    LD (SRC_IDX), A
    JR .re_ok
.end_chain:
    LD A, 255
    LD (SRC_IDX), A
.re_ok:
    XOR A
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (S_STATE), A
    RET

.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 255
    LD (SRC_IDX), A
    CALL GET_CUR_IDX
    LD E, A
    LD D, 0
    LD HL, FIXED
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ                  ; Cannot clear fixed 1 or 16!
    LD HL, NUMS
    ADD HL, DE
    LD (HL), 0
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (S_STATE), A
    RET

; Check if TMP_A lies on the 8-dir ray from SRC_IDX -> returns A=1 if yes, 0 if no
IS_ON_ARROW_RAY:
    LD A, (SRC_IDX)
    LD E, A
    LD D, 0
    LD HL, ARROWS
    ADD HL, DE
    LD A, (HL)              ; dir = 0..7
    ADD A, A
    LD E, A
    LD HL, DIR_DX_DY
    ADD HL, DE
    LD B, (HL)              ; dx (-1,0,1)
    INC HL
    LD C, (HL)              ; dy (-1,0,1)

    ; Current coords of SRC_IDX -> D=x, E=y
    LD A, (SRC_IDX)
    LD H, A
    AND 3
    LD D, A
    LD A, H
    SRL A
    SRL A
    LD E, A
.ray_st:
    LD A, D
    ADD A, B
    CP 4
    JR NC, .ray_no
    LD D, A
    LD A, E
    ADD A, C
    CP 4
    JR NC, .ray_no
    LD E, A
    ; idx = E*4 + D
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, TMP_A
    CP (HL)
    JR NZ, .ray_st
    LD A, 1
    RET
.ray_no:
    XOR A
    RET

DIR_DX_DY:
    DB 0, $FF, 1, $FF, 1, 0, 1, 1, 0, 1, $FF, 1, $FF, 0, $FF, $FF

GET_CUR_IDX:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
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
    LD A, (SRC_IDX)
    CP 255
    LD A, 11                ; Yellow when free
    JR Z, .sc
    LD A, 8                 ; Red when linking!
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
    JP NZ, SP_R17
    BIT 1, (HL)
    JP NZ, SP_R18
    BIT 2, (HL)
    JP NZ, SP_R20L
    BIT 3, (HL)
    JP NZ, SP_R20R
    RET
SP_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (LINKED_CNT)
    LD HL, LINE_STR + 16
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SP_R18:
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
SP_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SP_R20R:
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

STR_R17_STATIC: DB "SIGNPOSTSTG:1/3 LINKED:02/16                            ", 0
STR_R18_STATIC: DB "CHAIN : 01 -> 16 PATH  [4X4]                            ", 0
TPL_R17_DYN:    DB " STG:1/3 LINKED:02/16           ", 0
TPL_R18_DYN:    DB "01 -> 16 PATH  [4X4]            ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:PICK/LINK  [X]:UNLINK  [R]:RESET       ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PRESS [Z] ON A NUMBER, MOVE ALONG ARROW, [Z] TO LINK!   ", 0
M_1:            DB "INVALID TARGET!! FOLLOW THE ARROW DIRECTION!            ", 0
M_2:            DB "SIGNPOST SOLVED!! 01->16 CHAIN COMPLETE! [Z]:NEXT       ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle4_assets/sp_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle4_assets/sp_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle4_assets/sp_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle4_assets/sp_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle4_assets/sp_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle4_assets/sp_levels.bin"
"""


def build_signpost():
    src = make_signpost_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_signpost.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_signpost.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_signpost.rom (SIGNPOST 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_signpost()
