#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE #34 — UNDEAD 86 (build/pj06_undead.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Classic 4x4 Ghost/Vampire/Zombie Mirror-Maze Puzzle (3 Verified Stages!)
  - [ARROWS]:Move, [Z]:Cycle G/V/Z, [X]:Clear,
    Real-Time Raycast Through '/' and '\' Mirrors w/ Direct vs Reflected Visibility!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL

# 3 Verified 4x4 Undead Stages: '/', '\', 'G'=1, 'V'=2, 'Z'=3
UNDEAD_STAGES = [
    [
        "/G.V".replace(".", "Z"),
        "V\\ZG",
        "G/V\\",
        "ZV\\G",
    ],
    [
        "\\V/G",
        "GZ\\V",
        "V/GZ",
        "Z\\V/",
    ],
    [
        "GV/Z",
        "/Z\\G",
        "\\VG/",
        "ZG\\V",
    ],
]


def raycast_undead(grid, sx, sy, dx, dy):
    x, y = sx, sy
    reflected = False
    cnt = 0
    for _ in range(32):
        x += dx
        y += dy
        if not (0 <= x < 4 and 0 <= y < 4):
            break
        v = grid[y * 4 + x]
        if v == 4:      # '/' mirror: (dx,dy) -> (-dy, -dx)
            dx, dy = -dy, -dx
            reflected = True
        elif v == 5:    # '\' mirror: (dx,dy) -> (dy, dx)
            dx, dy = dy, dx
            reflected = True
        elif v == 1:    # Ghost: visible ONLY if reflected
            if reflected:
                cnt += 1
        elif v == 2:    # Vampire: visible ONLY if NOT reflected
            if not reflected:
                cnt += 1
        elif v == 3:    # Zombie: ALWAYS visible
            cnt += 1
    return min(cnt, 4)


def build_ud_levels():
    cmap = {"G": 1, "V": 2, "Z": 3, "/": 4, "\\": 5}
    blob = bytearray()
    for rows in UNDEAD_STAGES:
        grid = [cmap[rows[r][c]] for r in range(4) for c in range(4)]
        # Initial board has mirrors (4,5) and 0 for monsters
        init_g = [v if v >= 4 else 0 for v in grid]
        # 16 clues: Top(4: c=0..3), Bot(4: c=0..3), Left(4: r=0..3), Right(4: r=0..3)
        top_c = [raycast_undead(grid, c, -1, 0, 1) for c in range(4)]
        bot_c = [raycast_undead(grid, c, 4, 0, -1) for c in range(4)]
        lft_c = [raycast_undead(grid, -1, r, 1, 0) for r in range(4)]
        rgt_c = [raycast_undead(grid, 4, r, -1, 0) for r in range(4)]
        ng = grid.count(1)
        nv = grid.count(2)
        nz = grid.count(3)
        # 16B init_g + 16B clues + 3B counts + 1B pad = 36B
        blob.extend(init_g)
        blob.extend(top_c + bot_c + lft_c + rgt_c)
        blob.extend([ng, nv, nz, 0])
    out_dir = os.path.join(BASE_DIR, "build", "puzzle7_assets")
    with open(os.path.join(out_dir, "ud_levels.bin"), "wb") as f:
        f.write(blob)


def make_undead_z80():
    build_ud_levels()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
U_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..3
CUR_Y       EQU $C504       ; 0..3
CLUE_ERR    EQU $C505
CNT_ERR     EQU $C506
CUR_G       EQU $C507
CUR_V       EQU $C508
CUR_Z       EQU $C509
RAY_X       EQU $C50A
RAY_Y       EQU $C50B
RAY_DX      EQU $C50C
RAY_DY      EQU $C50D
REFL_FLAG   EQU $C50E
SEEN_CNT    EQU $C50F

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

FIXED       EQU $C540       ; 16B (0, 4='/', 5='\')
CLUES       EQU $C550       ; 16B (T4, B4, L4, R4)
TGT_G       EQU $C560
TGT_V       EQU $C561
TGT_Z       EQU $C562
GRID        EQU $C570       ; 16B (0=empty, 1=G, 2=V, 3=Z, 4='/', 5='\')
CLUE_OK     EQU $C580       ; 16B
LINE_STR    EQU $C5A0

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
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 208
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
    CALL UD_UPDATE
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
    LD DE, FIXED
    LD BC, 35               ; FIXED(16) + CLUES(16) + TGT_G/V/Z(3)
    LDIR
    LD HL, FIXED
    LD DE, GRID
    LD BC, 16
    LDIR

    XOR A
    LD (U_STATE), A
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

; Raycast from (RAY_X, RAY_Y) with (RAY_DX, RAY_DY) -> SEEN_CNT
DO_RAYCAST:
    XOR A
    LD (REFL_FLAG), A
    LD (SEEN_CNT), A
    LD B, 20
.rc_l:
    LD A, (RAY_X)
    LD HL, RAY_DX
    ADD A, (HL)
    CP 4
    RET NC
    LD (RAY_X), A
    LD C, A
    LD A, (RAY_Y)
    LD HL, RAY_DY
    ADD A, (HL)
    CP 4
    RET NC
    LD (RAY_Y), A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    CP 4
    JR Z, .m_sl
    CP 5
    JR Z, .m_bs
    CP 1
    JR Z, .is_g
    CP 2
    JR Z, .is_v
    CP 3
    JR Z, .is_z
    JR .rc_n
.is_g:
    LD A, (REFL_FLAG)
    OR A
    JR Z, .rc_n
    JR .inc_s
.is_v:
    LD A, (REFL_FLAG)
    OR A
    JR NZ, .rc_n
.is_z:
.inc_s:
    LD HL, SEEN_CNT
    INC (HL)
.rc_n:
    DJNZ .rc_l
    RET

.m_sl:  ; '/' -> dx'=-dy, dy'=-dx
    LD A, (RAY_DY)
    NEG
    LD D, A
    LD A, (RAY_DX)
    NEG
    LD (RAY_DY), A
    LD A, D
    LD (RAY_DX), A
    LD A, 1
    LD (REFL_FLAG), A
    DJNZ .rc_l
    RET
.m_bs:  ; '\' -> dx'=dy, dy'=dx
    LD A, (RAY_DY)
    LD D, A
    LD A, (RAY_DX)
    LD (RAY_DY), A
    LD A, D
    LD (RAY_DX), A
    LD A, 1
    LD (REFL_FLAG), A
    DJNZ .rc_l
    RET

EVAL_BOARD:
    XOR A
    LD (CLUE_ERR), A
    LD (CNT_ERR), A
    LD (CUR_G), A
    LD (CUR_V), A
    LD (CUR_Z), A

    LD HL, GRID
    LD B, 16
.cm_l:
    LD A, (HL)
    CP 1
    JR NZ, .c2
    LD IX, CUR_G
    INC (IX+0)
    JR .cm_n
.c2: CP 2
     JR NZ, .c3
     LD IX, CUR_V
     INC (IX+0)
     JR .cm_n
.c3: CP 3
     JR NZ, .cm_n
     LD IX, CUR_Z
     INC (IX+0)
.cm_n:
    INC HL
    DJNZ .cm_l

    LD A, (CUR_G)
    LD HL, TGT_G
    CP (HL)
    JR NZ, .ce_bad
    LD A, (CUR_V)
    LD HL, TGT_V
    CP (HL)
    JR NZ, .ce_bad
    LD A, (CUR_Z)
    LD HL, TGT_Z
    CP (HL)
    JR Z, .ce_ok
.ce_bad:
    LD A, 1
    LD (CNT_ERR), A
.ce_ok:

    ; Check all 16 clues: Top(0..3), Bot(4..7), Left(8..11), Right(12..15)
    LD C, 0
.t4:
    LD A, C
    LD (RAY_X), A
    LD A, $FF
    LD (RAY_Y), A
    XOR A
    LD (RAY_DX), A
    INC A
    LD (RAY_DY), A
    CALL CHK_CLUE_C
    INC C
    LD A, C
    CP 4
    JR C, .t4
.b4:
    LD A, C
    SUB 4
    LD (RAY_X), A
    LD A, 4
    LD (RAY_Y), A
    XOR A
    LD (RAY_DX), A
    LD A, $FF
    LD (RAY_DY), A
    CALL CHK_CLUE_C
    INC C
    LD A, C
    CP 8
    JR C, .b4
.l4:
    LD A, $FF
    LD (RAY_X), A
    LD A, C
    SUB 8
    LD (RAY_Y), A
    LD A, 1
    LD (RAY_DX), A
    XOR A
    LD (RAY_DY), A
    CALL CHK_CLUE_C
    INC C
    LD A, C
    CP 12
    JR C, .l4
.r4:
    LD A, 4
    LD (RAY_X), A
    LD A, C
    SUB 12
    LD (RAY_Y), A
    LD A, $FF
    LD (RAY_DX), A
    XOR A
    LD (RAY_DY), A
    CALL CHK_CLUE_C
    INC C
    LD A, C
    CP 16
    JR C, .r4

    LD A, (CLUE_ERR)
    LD HL, CNT_ERR
    ADD A, (HL)
    OR A
    JR Z, .win_m
    XOR A
    JP SET_MSG_A
.win_m:
    LD A, 1                 ; "UNDEAD SOLVED!! ALL SIGHT CLUES MATCH! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

CHK_CLUE_C:
    PUSH BC
    CALL DO_RAYCAST
    POP BC
    LD E, C
    LD D, 0
    LD HL, CLUES
    ADD HL, DE
    LD A, (SEEN_CNT)
    CP (HL)
    JR Z, .cc_ok
    LD HL, CLUE_OK
    ADD HL, DE
    LD (HL), 0
    LD HL, CLUE_ERR
    INC (HL)
    RET
.cc_ok:
    LD HL, CLUE_OK
    ADD HL, DE
    LD (HL), 1
    RET

; Render 4x4 24x24px cells at cols 10..21, rows 2..13 + 16 border sight clues!
RENDER_BOARD:
    ; Top(row 1) & Bot(row 14) clues at cols 11, 14, 17, 20
    LD C, 0
.rt_l:
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 11
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 1*32
    ADD HL, DE
    PUSH HL
    LD A, C
    CALL GET_CLUE_TILE
    POP HL
    LD (HL), A

    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 11
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 14*32
    ADD HL, DE
    PUSH HL
    LD A, C
    ADD A, 4
    CALL GET_CLUE_TILE
    POP HL
    LD (HL), A
    INC C
    LD A, C
    CP 4
    JR C, .rt_l

    ; Left(col 9) & Right(col 22) clues at rows 3, 6, 9, 12
    LD C, 0
.rl_l:
    LD A, C
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 3
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 9
    ADD HL, DE
    PUSH HL
    LD A, C
    ADD A, 8
    CALL GET_CLUE_TILE
    POP HL
    LD (HL), A
    LD DE, 13
    ADD HL, DE
    PUSH HL
    LD A, C
    ADD A, 12
    CALL GET_CLUE_TILE
    POP HL
    LD (HL), A
    INC C
    LD A, C
    CP 4
    JR C, .rl_l

    ; Render 4x4 24x24px cells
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

    LD (IX+0), 8
    LD (IX+1), 1
    LD (IX+2), 2
    LD (IX+32), 3
    LD (IX+34), 4
    LD (IX+64), 5
    LD (IX+65), 6
    LD (IX+66), 7

    LD A, C
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 0..5 -> icon 9..14
    ADD A, 9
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

GET_CLUE_TILE:
    LD E, A
    LD D, 0
    LD HL, CLUES
    ADD HL, DE
    LD B, (HL)
    LD HL, CLUE_OK
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, B
    JR NZ, .g_ok
    ADD A, 15
    RET
.g_ok:
    ADD A, 20
    RET

UD_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ud_s
    JP INIT_STAGE
.ud_s:
    LD A, (U_STATE)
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
    LD (U_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (CLUE_ERR)
    LD HL, CNT_ERR
    ADD A, (HL)
    OR A
    JR Z, .win
    XOR A
    LD (U_STATE), A
    RET
.win:
    LD A, 1
    LD (U_STATE), A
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
    JR Z, .ck_clr
    CALL CUR_EDIT_HL
    OR A
    RET NZ
    LD A, (HL)
    INC A
    AND 3
    LD (HL), A
    JR .re
.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    CALL CUR_EDIT_HL
    OR A
    RET NZ
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (U_STATE), A
    RET

CUR_EDIT_HL:
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, FIXED
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ
    LD HL, GRID
    ADD HL, DE
    XOR A
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (U_STATE)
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
    LD (IY+3), 11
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
    JP NZ, UD_R17
    BIT 1, (HL)
    JP NZ, UD_R18
    BIT 2, (HL)
    JP NZ, UD_R20L
    BIT 3, (HL)
    JP NZ, UD_R20R
    RET
UD_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (CUR_G)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD A, (TGT_G)
    ADD A, '0'
    LD (LINE_STR + 10), A
    LD A, (CUR_V)
    ADD A, '0'
    LD (LINE_STR + 14), A
    LD A, (TGT_V)
    ADD A, '0'
    LD (LINE_STR + 16), A
    LD A, (CUR_Z)
    ADD A, '0'
    LD (LINE_STR + 20), A
    LD A, (TGT_Z)
    ADD A, '0'
    LD (LINE_STR + 22), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
UD_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (CLUE_ERR)
    LD HL, LINE_STR + 9
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
UD_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
UD_R20R:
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

STR_R17_STATIC: DB "UNDEAD  STG:1/3 G:0/0 V:0/0 Z:0/0                       ", 0
STR_R18_STATIC: DB "MIRROR: CLUE-ERR:00  [4X4]                              ", 0
TPL_R17_DYN:    DB "STG:1/3 G:0/0 V:0/0 Z:0/0       ", 0
TPL_R18_DYN:    DB "CLUE-ERR:00  [4X4]              ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:G/V/Z  [X]:CLEAR  [R]:RESET            ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "G=MIRROR ONLY, V=DIRECT ONLY, Z=ALWAYS SEEN!            ", 0
M_1:            DB "UNDEAD SOLVED!! ALL SIGHT CLUES MATCH! [Z]:NEXT         ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/puzzle7_assets/ud_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle7_assets/ud_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle7_assets/ud_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle7_assets/ud_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle7_assets/ud_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle7_assets/ud_levels.bin"
"""


def build_undead():
    src = make_undead_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_undead.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_undead.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_undead.rom (UNDEAD 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_undead()
