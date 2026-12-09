#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #28 — RECTANGLES 86 (build/pj06_rectangles.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 6x6 Shikaku Rectangle-Division Puzzle (3 Verified Stages!)
  - [ARROWS]:Move, [Z]:Set Anchor Corner -> Move -> [Z]:Draw Rectangle, [X]:Delete Rect,
    Checks 1 Clue per Rect & Area == Clue & Full 36-Cell Coverage!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 6x6 Shikaku Stages: list of (r, c, clue_val)
RECT_STAGES = [
    # Stage 1:
    # (0..1, 0..2)=6 at (0,1)
    # (0..2, 3..3)=3 at (1,3)
    # (0..1, 4..5)=4 at (0,5)
    # (2..3, 0..1)=4 at (2,0)
    # (2..3, 2..2)=2 at (3,2)
    # (2..5, 4..5)=8 at (4,4)
    # (3..5, 3..3)=3 at (4,3)
    # (4..5, 0..2)=6 at (5,1)
    [(0, 1, 6), (1, 3, 3), (0, 5, 4), (2, 0, 4), (3, 2, 2), (4, 4, 8), (4, 3, 3), (5, 1, 6)],
    # Stage 2:
    # (0..0, 0..3)=4 at (0,1)
    # (0..2, 4..5)=6 at (1,5)
    # (1..2, 0..2)=6 at (1,1)
    # (1..3, 3..3)=3 at (2,3)
    # (3..5, 0..1)=6 at (4,0)
    # (3..4, 4..5)=4 at (3,4)
    # (4..5, 2..3)=4 at (5,2)
    # (3..3, 2..2)=1? No, clues are 2..9! Let's use (3..5, 2..2)=3 at (4,2), (4..5, 3..3)=2 at (5,3) -> wait:
    # Let's tile 6x6 cleanly with clues 2..9:
    # (0..0, 0..3)=4, (0..2, 4..5)=6, (1..2, 0..1)=4, (1..3, 2..3)=6, (3..5, 0..1)=6, (3..4, 4..5)=4, (4..5, 2..3)=4, (5..5, 4..5)=2 -> sum = 4+6+4+6+6+4+4+2 = 36!
    [(0, 1, 4), (1, 5, 6), (1, 0, 4), (2, 2, 6), (4, 0, 6), (3, 4, 4), (5, 2, 4), (5, 5, 2)],
    # Stage 3:
    # (0..2, 0..2)=9, (0..1, 3..5)=6, (2..3, 3..5)=6, (3..5, 0..1)=6, (3..5, 2..2)=3, (4..5, 3..5)=6 -> sum = 9+6+6+6+3+6 = 36!
    [(1, 1, 9), (0, 4, 6), (2, 4, 6), (4, 0, 6), (4, 2, 3), (5, 4, 6)],
]


def build_rc_levels():
    blob = bytearray()
    for clues in RECT_STAGES:
        g = [0] * 36
        tot = 0
        for r, c, v in clues:
            assert 2 <= v <= 9
            g[r * 6 + c] = v
            tot += v
        assert tot == 36
        blob.extend(g)
    out_dir = os.path.join(BASE_DIR, "build", "puzzle6_assets")
    with open(os.path.join(out_dir, "rc_levels.bin"), "wb") as f:
        f.write(blob)


def make_rectangles_z80():
    build_rc_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
R_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
ANC_X       EQU $C505       ; 255=none, else 0..5
ANC_Y       EQU $C506       ; 0..5
FILLED_CNT  EQU $C507       ; 0..36
NEXT_COL    EQU $C508       ; 1..5
X0          EQU $C509
Y0          EQU $C50A
X1          EQU $C50B
Y1          EQU $C50C
AREA        EQU $C50D
CLUE_CNT    EQU $C50E
CLUE_VAL    EQU $C50F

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

CLUES       EQU $C540       ; 36B (0 or 2..9)
RECT_ID     EQU $C570       ; 36B (0=empty, 1..20=rect id)
RECT_COL    EQU $C5A0       ; 36B (0=white, 1..5=color)
LINE_STR    EQU $C5D0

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
    LD BC, 1740
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1740
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1740
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1740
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
    CALL RC_UPDATE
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
    LD DE, 36
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, CLUES
    LD BC, 36
    LDIR

    LD HL, RECT_ID
    LD DE, RECT_ID + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    LD HL, RECT_COL
    LD DE, RECT_COL + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    XOR A
    LD (R_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (FILLED_CNT), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    INC A
    LD (NEXT_COL), A
    LD A, 255
    LD (ANC_X), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

COUNT_FILLED:
    LD HL, RECT_ID
    LD B, 36
    LD C, 0
.cf_l:
    LD A, (HL)
    OR A
    JR Z, .cf_n
    INC C
.cf_n:
    INC HL
    DJNZ .cf_l
    LD A, C
    LD (FILLED_CNT), A
    RET

MUL6_A:
    PUSH DE
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    POP DE
    RET

; Render 6x6 16x16px grid at cols 10..21, rows 2..13!
; Tile = 1 + (col*9 + di)*4, where di = 0 if clue==0 else clue-1
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    PUSH BC
    LD HL, RECT_COL
    ADD HL, DE
    LD A, (HL)              ; 0..5
    ; A*9 = A*8 + A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD C, A
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)              ; 0 or 2..9
    OR A
    JR Z, .di0
    DEC A
.di0:
    ADD A, C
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

RC_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .rc_s
    JP INIT_STAGE
.rc_s:
    LD A, (R_STATE)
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
    CALL COUNT_FILLED
    CALL RENDER_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (FILLED_CNT)
    CP 36
    JR Z, .win
    XOR A
    LD (R_STATE), A
    RET
.win:
    LD A, 1
    LD (R_STATE), A
    LD A, 2                 ; "RECTANGLES SOLVED!! [Z]:NEXT STAGE [R]:RETRY"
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
    JR Z, .ck_act
    LD A, (CUR_Y)
    CP 5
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
    LD A, (ANC_X)
    CP 255
    JR NZ, .has_anc
    LD A, (CUR_X)
    LD (ANC_X), A
    LD A, (CUR_Y)
    LD (ANC_Y), A
    LD A, 1
    CALL PLAY_SFX
    RET

.has_anc:
    ; Compute X0..X1, Y0..Y1
    LD B, A
    LD A, (CUR_X)
    CP B
    JR NC, .x_ok
    LD (X0), A
    LD A, B
    LD (X1), A
    JR .do_y
.x_ok:
    LD (X1), A
    LD A, B
    LD (X0), A
.do_y:
    LD A, (ANC_Y)
    LD B, A
    LD A, (CUR_Y)
    CP B
    JR NC, .y_ok
    LD (Y0), A
    LD A, B
    LD (Y1), A
    JR .chk_rect
.y_ok:
    LD (Y1), A
    LD A, B
    LD (Y0), A

.chk_rect:
    LD A, 255
    LD (ANC_X), A
    XOR A
    LD (AREA), A
    LD (CLUE_CNT), A
    LD (CLUE_VAL), A

    LD A, (Y0)
    LD C, A
.cr_y:
    LD A, (X0)
    LD B, A
.cr_x:
    LD A, C
    CALL MUL6_A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RECT_ID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .bad_r           ; Overlaps existing rect!
    LD HL, AREA
    INC (HL)
    LD HL, CLUES
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cr_n
    LD HL, CLUE_CNT
    INC (HL)
    LD (CLUE_VAL), A
.cr_n:
    INC B
    LD A, (X1)
    CP B
    JR NC, .cr_x
    INC C
    LD A, (Y1)
    CP C
    JR NC, .cr_y

    ; Valid iff CLUE_CNT == 1 and AREA == CLUE_VAL!
    LD A, (CLUE_CNT)
    CP 1
    JR NZ, .bad_r
    LD A, (AREA)
    LD HL, CLUE_VAL
    CP (HL)
    JR Z, .place_r
.bad_r:
    LD A, 1                 ; "INVALID RECT!! MUST COVER EXACTLY 1 CLUE = AREA!"
    CALL SET_MSG_A
    LD A, 5
    JP PLAY_SFX

.place_r:
    ; Assign new rect ID (1..20) and NEXT_COL (1..5)
    LD A, (NEXT_COL)
    LD D, A
    INC A
    CP 6
    JR C, .nc_ok
    LD A, 1
.nc_ok:
    LD (NEXT_COL), A
    LD A, (Y0)
    LD C, A
.pr_y:
    LD A, (X0)
    LD B, A
.pr_x:
    LD A, C
    CALL MUL6_A
    ADD A, B
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, RECT_ID
    ADD HL, DE
    LD (HL), 1
    LD HL, RECT_COL
    ADD HL, DE
    POP DE
    PUSH DE
    LD (HL), D
    POP DE
    INC B
    LD A, (X1)
    CP B
    JR NC, .pr_x
    INC C
    LD A, (Y1)
    CP C
    JR NC, .pr_y
    XOR A
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (R_STATE), A
    RET

.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 255
    LD (ANC_X), A
    ; Clear single cell or all cells with same RECT_COL? Clear connected RECT_COL if >0!
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, RECT_COL
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD C, A                 ; target col
    LD HL, RECT_COL
    LD DE, RECT_ID
    LD B, 36
.cl_l:
    LD A, (HL)
    CP C
    JR NZ, .cl_n
    XOR A
    LD (HL), A
    LD (DE), A
.cl_n:
    INC HL
    INC DE
    DJNZ .cl_l
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (R_STATE), A
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (R_STATE)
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
    LD A, (ANC_X)
    CP 255
    LD A, 8
    JR Z, .sc
    LD A, 11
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
    JP NZ, RC_R17
    BIT 1, (HL)
    JP NZ, RC_R18
    BIT 2, (HL)
    JP NZ, RC_R20L
    BIT 3, (HL)
    JP NZ, RC_R20R
    RET
RC_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (FILLED_CNT)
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
RC_R18:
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
RC_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
RC_R20R:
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

STR_R17_STATIC: DB "RECTS   STG:1/3 COVERED:00/36                           ", 0
STR_R18_STATIC: DB "SHIKAKU: 1 CLUE PER RECT = AREA [6X6]                   ", 0
TPL_R17_DYN:    DB "STG:1/3 COVERED:00/36           ", 0
TPL_R18_DYN:    DB " 1 CLUE PER RECT = AREA [6X6]   ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:CORNER/DRAW  [X]:CLEAR  [R]:RESET      ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "PRESS [Z] AT CORNER, MOVE TO OPPOSITE, [Z] TO DRAW!     ", 0
M_1:            DB "INVALID RECT!! MUST COVER EXACTLY 1 CLUE = AREA!        ", 0
M_2:            DB "RECTANGLES SOLVED!! [Z]:NEXT STAGE [R]:RETRY            ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle6_assets/rc_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle6_assets/rc_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle6_assets/rc_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle6_assets/rc_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle6_assets/rc_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle6_assets/rc_levels.bin"
"""


def build_rectangles():
    src = make_rectangles_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_rectangles.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_rectangles.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_rectangles.rom (RECTANGLES 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_rectangles()
