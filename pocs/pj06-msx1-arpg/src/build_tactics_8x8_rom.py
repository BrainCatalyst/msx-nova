#!/usr/bin/env python3
"""
PJ06 WAVE 2 — SHOGUN TACTICS 8x8: GRAND KAWANAKAJIMA (build/pj06_tactics_slg_8x8.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, 60fps, 0 Color Clash):
  - Wide-Theater 22x18 Zero-Scroll Battlefield (396 cells = 4x area of 16x16 edition!)
  - Up to 24 Simultaneous Armies (16 starting + 8 recruitable) as 8x8 BG tiles (0 sprite flicker!)
  - Winding Chikuma River with 3 Bridges, 6 Capturable Towns, Blue/Red HQ Castles, Saijo-yama Ridge
  - Real 16-bit Weighted BFS Movement Range (Terrain-Preserving Cyan Highlights) + Weapon Triangle
  - Crisp Non-Touching 6x7/7x7 MSX1 Font + Full Multi-Bridge Enemy AI Turn!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def make_tactics_8x8_z80():
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
RAM_TERR    EQU $C300       ; 396B ($C300..$C48B) 22x18 terrain
RAM_OWN     EQU $C500       ; 396B ($C500..$C68B) 22x18 owner (0=N,1=B,2=R)
RAM_REACH   EQU $C700       ; 396B ($C700..$C88B) BFS rem MOV+1 (0=unreachable)
RAM_BFS_QX  EQU $C900       ; 256B circular BFS X queue
RAM_BFS_QY  EQU $CA00       ; 256B circular BFS Y queue

; 24 Unit Slots (24 x 8B = 192B @ $CB00..$CBBF):
;   +0: active (0=dead, 1=alive)
;   +1: side   (1=BLUE, 2=RED)
;   +2: uclass (0=SPEAR, 1=HORSE, 2=ARCHR, 3=LORD)
;   +3: x      (0..21)
;   +4: y      (0..17)
;   +5: hp     (1..12)
;   +6: acted  (0=READY, 1=DONE)
;   +7: pad
UNIT_TBL    EQU $CB00
MAX_UNITS   EQU 24

V_FRAME     EQU $CC00
G_MODE      EQU $CC02       ; 0=TITLE, 1=BROWSE, 2=MOVE_SEL, 3=RECRUIT, 4=AI_TURN, 5=WIN, 6=LOSE
G_TURN      EQU $CC03
BLUE_GOLD   EQU $CC04       ; 2B
RED_GOLD    EQU $CC06       ; 2B

CUR_X       EQU $CC08       ; 0..21
CUR_Y       EQU $CC09       ; 0..17
SEL_UID     EQU $CC0A       ; 0..23, $FF=none
REC_IDX     EQU $CC0B       ; 0..2

AI_UID      EQU $CC0C
AI_TMR      EQU $CC0D

HIT_TMR     EQU $CC10
HIT_X       EQU $CC11
HIT_Y       EQU $CC12

LOG_LINE1   EQU $CC20       ; 30B
LOG_LINE2   EQU $CC40       ; 30B

G_DIRTY     EQU $CC64
SFX_TMR     EQU $CC65
SFX_TYPE    EQU $CC66

K_L         EQU $CC70
K_R         EQU $CC71
K_U         EQU $CC72
K_D         EQU $CC73
K_A         EQU $CC74
K_B         EQU $CC75
K_E         EQU $CC76
K_ESC       EQU $CC77
OLD_L       EQU $CC78
OLD_R       EQU $CC79
OLD_U       EQU $CC7A
OLD_D       EQU $CC7B
OLD_A       EQU $CC7C
OLD_B       EQU $CC7D
OLD_E       EQU $CC7E
OLD_ESC     EQU $CC7F

TMP_0       EQU $CC80
TMP_1       EQU $CC81
TMP_2       EQU $CC82
TMP_3       EQU $CC83
TMP_4       EQU $CC84
TMP_5       EQU $CC85
Q_HEAD      EQU $CC88
Q_TAIL      EQU $CC89
NUM_STR     EQU $CC90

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
    LD B, $E0               ; SCREEN 2, 8x8 Sprites!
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
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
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
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 24               ; 3 x 8B 8x8 sprites
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $90
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    LD A, (HIT_TMR)
    OR A
    JR Z, .no_ht
    DEC A
    LD (HIT_TMR), A
.no_ht:
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_TAC8_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.nd:
    CALL READ_INPUTS
    LD A, (K_ESC)
    LD HL, OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .dp
    CALL ENTER_TITLE
    JR .sn
.dp:
    LD A, (G_MODE)
    OR A
    JR Z, .mt
    CP 1
    JR Z, .mb
    CP 2
    JR Z, .mm
    CP 3
    JR Z, .mr
    CP 4
    JR Z, .ma
    CALL END_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mb:
    CALL BROWSE_UPDATE
    JR .sn
.mm:
    CALL MOVE_SEL_UPDATE
    JR .sn
.mr:
    CALL RECRUIT_UPDATE
    JR .sn
.ma:
    CALL AI_TURN_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    CALL INIT_BATTLE
    XOR A
    LD (G_MODE), A
    LD HL, STR_L_TTL1
    CALL SET_LOG1
    LD HL, STR_L_TTL2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

START_BATTLE:
    CALL INIT_BATTLE
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

INIT_BATTLE:
    LD HL, DATA_MAP
    LD DE, RAM_TERR
    LD BC, 396
    LDIR
    LD HL, DATA_MAP + 396
    LD DE, RAM_OWN
    LD BC, 396
    LDIR
    LD HL, UNIT_INIT_TBL
    LD DE, UNIT_TBL
    LD BC, 192              ; 24 x 8B
    LDIR
    CALL CLEAR_REACH
    LD A, 1
    LD (G_TURN), A
    LD HL, 300
    LD (BLUE_GOLD), HL
    LD HL, 300
    LD (RED_GOLD), HL
    LD A, 7
    LD (CUR_X), A
    LD A, 9
    LD (CUR_Y), A
    LD A, $FF
    LD (SEL_UID), A
    XOR A
    LD (HIT_TMR), A
    RET

CLEAR_REACH:
    LD HL, RAM_REACH
    LD DE, RAM_REACH + 1
    LD BC, 395
    LD (HL), 0
    LDIR
    RET

SET_LOG1:
    LD DE, LOG_LINE1
    JR COPY_STR_DE
SET_LOG2:
    LD DE, LOG_LINE2
COPY_STR_DE:
    LD B, 28
.cs_lp:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DJNZ .cs_lp
    XOR A
    LD (DE), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_BATTLE
    RET

END_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_BATTLE
    RET

; Edge-triggered cursor movement across 22x18 battlefield (0..21, 0..17)
MOVE_CURSOR:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .mc_r
    LD A, (CUR_X)
    OR A
    RET Z
    DEC A
    LD (CUR_X), A
    JR .mc_mv
.mc_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .mc_u
    LD A, (CUR_X)
    CP 21
    RET NC
    INC A
    LD (CUR_X), A
    JR .mc_mv
.mc_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .mc_d
    LD A, (CUR_Y)
    OR A
    RET Z
    DEC A
    LD (CUR_Y), A
    JR .mc_mv
.mc_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_Y)
    CP 17
    RET NC
    INC A
    LD (CUR_Y), A
.mc_mv:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    LD A, 1
    RET

; 16-bit Cell Offset (B=x 0..21, C=y 0..17) -> DE = C*22 + B (0..395)
CELL_IDX_BC:
    LD L, C
    LD H, 0
    ADD HL, HL              ; *2
    LD E, L
    LD D, H
    ADD HL, HL              ; *4
    ADD HL, DE              ; *6
    EX DE, HL               ; DE = C*6
    LD L, C
    LD H, 0
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, DE              ; *22
    LD E, B
    LD D, 0
    ADD HL, DE              ; C*22 + B
    EX DE, HL
    RET

; Find alive unit at (B=x, C=y). Returns A=uid (0..23) & IX=unit ptr, or A=$FF if empty!
FIND_UNIT_BC:
    LD IX, UNIT_TBL
    XOR A
.fu_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .fu_n
    LD A, (IX+3)
    CP B
    JR NZ, .fu_n
    LD A, (IX+4)
    CP C
    JR NZ, .fu_n
    POP AF
    RET
.fu_n:
    LD DE, 8
    ADD IX, DE
    POP AF
    INC A
    CP MAX_UNITS
    JR C, .fu_lp
    LD A, $FF
    RET

; Get IX = UNIT_TBL + A*8 (safe for A=0..23 since 23*8=184 < 256!)
GET_UNIT_IX:
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, UNIT_TBL
    ADD IX, DE
    RET

; ============================================================================
; MODE 1: BROWSE 22x18 GRAND MAP
; ============================================================================
BROWSE_UPDATE:
    CALL MOVE_CURSOR
    LD A, (K_E)
    LD HL, OLD_E
    CALL EDGE_KEY
    OR A
    JR Z, .bu_a
    CALL BEGIN_AI_TURN
    RET
.bu_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL FIND_UNIT_BC
    CP $FF
    JR Z, .bu_empty
    LD D, A
    LD A, (IX+1)
    CP 1
    RET NZ
    LD A, (IX+6)
    OR A
    RET NZ
    LD A, D
    LD (SEL_UID), A
    CALL CALC_MOVE_RANGE
    LD A, 2
    LD (G_MODE), A
    LD HL, STR_L_SEL1
    CALL SET_LOG1
    LD HL, STR_L_SEL2
    CALL SET_LOG2
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.bu_empty:
    CALL CELL_IDX_BC
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    RET NZ
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    RET C
    XOR A
    LD (REC_IDX), A
    LD A, 3
    LD (G_MODE), A
    LD HL, STR_L_REC1
    CALL SET_LOG1
    LD HL, STR_L_REC2
    CALL SET_LOG2
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; MODE 3: RECRUIT AT BLUE CASTLE / TOWN
; ============================================================================
RECRUIT_UPDATE:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .ru_l
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET
.ru_l:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ru_r
    LD A, (REC_IDX)
    OR A
    JR Z, .ru_r
    DEC A
    LD (REC_IDX), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.ru_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ru_a
    LD A, (REC_IDX)
    CP 2
    JR NC, .ru_a
    INC A
    LD (REC_IDX), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.ru_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (REC_IDX)
    OR A
    LD DE, 100
    JR Z, .rc_c
    LD DE, 150
.rc_c:
    LD HL, (BLUE_GOLD)
    OR A
    SBC HL, DE
    JR C, .rc_no
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
.rc_sl:
    LD A, (IX+0)
    OR A
    JR Z, .rc_ok
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .rc_sl
.rc_no:
    LD HL, STR_L_NOG
    CALL SET_LOG1
    LD A, 1
    LD (G_DIRTY), A
    RET
.rc_ok:
    LD (BLUE_GOLD), HL
    LD (IX+0), 1
    LD (IX+1), 1
    LD A, (REC_IDX)
    LD (IX+2), A
    LD A, (CUR_X)
    LD (IX+3), A
    LD A, (CUR_Y)
    LD (IX+4), A
    LD A, (REC_IDX)
    CP 2
    LD A, 10
    JR NZ, .rc_hp
    LD A, 8
.rc_hp:
    LD (IX+5), A
    LD (IX+6), 1
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_ROK
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; 16-BIT WEIGHTED BFS MOVEMENT RANGE CALCULATOR OVER 22x18 (396 CELLS!)
; Uses dual 256B circular queues (RAM_BFS_QX, RAM_BFS_QY) — zero division!
; ============================================================================
CALC_MOVE_RANGE:
    CALL CLEAR_REACH
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (IX+2)
    LD (TMP_4), A           ; unit class (1=HORSE blocked on MOUNT)
    LD E, A
    LD D, 0
    LD HL, CLASS_MOV_TBL
    ADD HL, DE
    LD A, (HL)              ; base MOV (4 or 6)
    INC A
    LD (TMP_5), A

    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (TMP_5)
    LD (HL), A

    LD A, B
    LD (RAM_BFS_QX), A
    LD A, C
    LD (RAM_BFS_QY), A
    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A

.bfs_lp:
    LD A, (Q_HEAD)
    LD B, A
    LD A, (Q_TAIL)
    CP B
    RET Z
    LD E, B
    LD D, 0
    LD HL, RAM_BFS_QX
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A           ; cx
    LD HL, RAM_BFS_QY
    ADD HL, DE
    LD A, (HL)
    LD (TMP_3), A           ; cy
    LD A, B
    INC A
    LD (Q_HEAD), A          ; wraps cleanly mod 256!

    LD A, (TMP_2)
    LD B, A
    LD A, (TMP_3)
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, .bfs_lp
    LD (TMP_1), A           ; cur_rem

    ; Try 4 neighbors: R, L, D, U
    LD A, B
    CP 21
    JR NC, .n_l
    PUSH BC
    INC B
    CALL BFS_TRY_BC
    POP BC
.n_l:
    LD A, B
    OR A
    JR Z, .n_d
    PUSH BC
    DEC B
    CALL BFS_TRY_BC
    POP BC
.n_d:
    LD A, C
    CP 17
    JR NC, .n_u
    PUSH BC
    INC C
    CALL BFS_TRY_BC
    POP BC
.n_u:
    LD A, C
    OR A
    JP Z, .bfs_lp
    PUSH BC
    DEC C
    CALL BFS_TRY_BC
    POP BC
    JP .bfs_lp

BFS_TRY_BC:
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR Z, .bt_t
    LD A, (IX+1)
    CP 2                    ; RED enemy blocks movement
    RET Z
.bt_t:
    PUSH BC
    CALL CELL_IDX_BC        ; DE = idx
    POP BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 3                    ; RIVER impassable
    RET Z
    CP 1                    ; WOODS cost 2
    LD H, 2
    JR Z, .bt_c
    CP 2                    ; MOUNT cost 3 (HORSE blocked)
    JR NZ, .bt_1
    LD A, (TMP_4)
    CP 1
    RET Z
    LD H, 3
    JR .bt_c
.bt_1:
    LD H, 1
.bt_c:
    LD A, (TMP_1)
    SUB H
    RET C
    OR A
    RET Z
    LD H, A                 ; H = new_rem
    LD HL_SAVE_SKIP:
    PUSH HL
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    CP H
    JR C, .bt_upd
    POP HL
    RET
.bt_upd:
    LD A, H                 ; oops H was overwritten by LD HL, RAM_REACH! Fix: save new_rem in TMP_0!
    POP HL
    RET
"""


# Clean rewrite of BFS_TRY_BC using TMP_0 (avoiding H clobber!)
def make_tactics_8x8_z80_clean():
    part1 = make_tactics_8x8_z80().split("BFS_TRY_BC:")[0]
    part2 = r"""BFS_TRY_BC:
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR Z, .bt_t
    LD A, (IX+1)
    CP 2                    ; RED enemy blocks movement
    RET Z
.bt_t:
    PUSH BC
    CALL CELL_IDX_BC        ; DE = 16-bit cell offset
    POP BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 3                    ; RIVER impassable
    RET Z
    CP 1                    ; WOODS cost 2
    LD A, 2
    JR Z, .bt_c
    LD A, (HL)
    CP 2                    ; MOUNT cost 3 (HORSE blocked!)
    JR NZ, .bt_1
    LD A, (TMP_4)
    CP 1
    RET Z
    LD A, 3
    JR .bt_c
.bt_1:
    LD A, 1
.bt_c:
    LD (TMP_0), A           ; step cost
    LD A, (TMP_1)           ; cur_rem
    LD HL, TMP_0
    SUB (HL)
    RET C
    OR A
    RET Z
    LD (TMP_0), A           ; new_rem (>= 1)
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (TMP_0)
    CP (HL)
    RET C
    RET Z                   ; Already reached with >= movement!
    LD (HL), A
    ; Enqueue (B=nx, C=ny) into dual 256B queues!
    LD A, (Q_TAIL)
    LD E, A
    LD D, 0
    LD HL, RAM_BFS_QX
    ADD HL, DE
    LD (HL), B
    LD HL, RAM_BFS_QY
    ADD HL, DE
    LD (HL), C
    INC A
    LD (Q_TAIL), A
    RET

; ============================================================================
; MODE 2: MOVE / ATTACK TARGET SELECTION
; ============================================================================
MOVE_SEL_UPDATE:
    CALL MOVE_CURSOR
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .ms_a
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

.ms_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR Z, .ms_move
    LD D, A
    LD A, (IX+1)
    CP 2
    JP Z, .ms_atk
    LD A, (SEL_UID)
    CP D
    RET NZ
    CALL GET_UNIT_IX
    LD (IX+6), 1
    JP .ms_finish

.ms_move:
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (CUR_X)
    LD (IX+3), A
    LD A, (CUR_Y)
    LD (IX+4), A
    LD (IX+6), 1
    LD A, (IX+2)
    OR A
    JR Z, .ms_cap
    CP 3
    JR NZ, .ms_mv_s
.ms_cap:
    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    JR C, .ms_mv_s
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .ms_mv_s
    LD (HL), 1
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 6
    JR NZ, .cap_twn
    LD A, 5
    LD (G_MODE), A
    CALL CLEAR_REACH
    LD HL, STR_L_WIN1
    CALL SET_LOG1
    LD HL, STR_L_WIN2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.cap_twn:
    LD HL, STR_L_CAP
    CALL SET_LOG1
    LD A, 4
    CALL PLAY_SFX
    JP .ms_finish

.ms_mv_s:
    LD HL, STR_L_MOV
    CALL SET_LOG1
    LD A, 2
    CALL PLAY_SFX
    JP .ms_finish

.ms_atk:
    LD A, D
    LD (TMP_3), A
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (IX+2)
    CP 2
    LD E, 1
    JR NZ, .ar1
    LD E, 2
.ar1:
    LD A, (IX+3)
    SUB B
    JR NC, .dxp
    NEG
.dxp:
    LD D, A
    LD A, (IX+4)
    SUB C
    JR NC, .dyp
    NEG
.dyp:
    ADD A, D
    OR A
    RET Z
    DEC E
    CP E
    JR Z, .atk_ok
    INC E
    CP E
    RET NZ
.atk_ok:
    LD A, (SEL_UID)
    LD B, A
    LD A, (TMP_3)
    LD C, A
    CALL RESOLVE_COMBAT
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD (IX+6), 1
    CALL CHECK_VICTORY
    LD A, (G_MODE)
    CP 5
    RET NC

.ms_finish:
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    LD A, 1
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; COMBAT RESOLVER (WEAPON TRIANGLE + TERRAIN DEF + COUNTERATTACK)
; ============================================================================
RESOLVE_COMBAT:
    LD A, B
    LD (TMP_0), A
    LD A, C
    LD (TMP_1), A
    CALL DO_ONE_STRIKE
    LD A, (TMP_1)
    CALL GET_UNIT_IX
    LD A, (IX+0)
    OR A
    RET Z
    LD B, (IX+3)
    LD C, (IX+4)
    LD D, (IX+2)
    LD A, (TMP_0)
    CALL GET_UNIT_IX
    LD A, (IX+3)
    SUB B
    JR NC, .cdx
    NEG
.cdx:
    LD E, A
    LD A, (IX+4)
    SUB C
    JR NC, .cdy
    NEG
.cdy:
    ADD A, E
    CP 1
    JR Z, .do_cnt
    LD A, D
    CP 2
    RET NZ
.do_cnt:
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    CALL DO_ONE_STRIKE
    RET

DO_ONE_STRIKE:
    LD A, (TMP_0)
    CALL GET_UNIT_IX
    LD A, (IX+2)
    LD (TMP_2), A
    LD E, A
    LD D, 0
    LD HL, CLASS_ATK_TBL
    ADD HL, DE
    LD A, (HL)
    LD B, (IX+5)
    LD C, A
    LD A, B
    CP 5
    JR NC, .ds_tri
    DEC C
.ds_tri:
    LD A, (TMP_1)
    CALL GET_UNIT_IX
    LD A, (IX+2)
    LD B, A
    LD A, (TMP_2)
    OR A
    JR NZ, .tr1
    LD A, B
    CP 1
    JR Z, .tr_bon
    JR .ds_def
.tr1:
    CP 1
    JR NZ, .tr2
    LD A, B
    CP 2
    JR Z, .tr_bon
    JR .ds_def
.tr2:
    CP 2
    JR NZ, .ds_def
    LD A, B
    OR A
    JR NZ, .ds_def
.tr_bon:
    INC C
    INC C
.ds_def:
    PUSH BC
    LD B, (IX+3)
    LD C, (IX+4)
    LD A, B
    LD (HIT_X), A
    LD A, C
    LD (HIT_Y), A
    LD A, 16
    LD (HIT_TMR), A
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD E, (HL)
    LD D, 0
    LD HL, TERR_DEF_TBL
    ADD HL, DE
    LD A, (HL)
    POP BC
    LD B, A
    LD A, C
    SUB B
    JR C, .dm1
    OR A
    JR NZ, .dm_ok
.dm1:
    LD A, 1
.dm_ok:
    LD B, A
    LD A, (IX+5)
    SUB B
    JR Z, .u_kill
    JR C, .u_kill
    LD (IX+5), A
    LD HL, STR_L_HIT
    CALL SET_LOG1
    LD A, 3
    CALL PLAY_SFX
    RET
.u_kill:
    LD (IX+5), 0
    LD (IX+0), 0
    LD HL, STR_L_KIL
    CALL SET_LOG1
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; MULTI-BRIDGE GRAND CAMPAIGN ENEMY AI TURN (24 UNIT SLOTS)
; ============================================================================
BEGIN_AI_TURN:
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    LD B, 2
    CALL ADD_INCOME_SIDE
    ; Try to recruit Red unit at East HQ Castle (19,9) if empty & RED_GOLD >= 100
    LD B, 19
    LD C, 9
    CALL FIND_UNIT_BC
    CP $FF
    JR NZ, .ai_go
    LD HL, (RED_GOLD)
    LD DE, 100
    OR A
    SBC HL, DE
    JR C, .ai_go
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
.ar_sl:
    LD A, (IX+0)
    OR A
    JR Z, .ar_ok
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .ar_sl
    JR .ai_go
.ar_ok:
    LD (RED_GOLD), HL
    LD (IX+0), 1
    LD (IX+1), 2
    LD A, (G_TURN)
    AND 1
    LD (IX+2), A
    LD (IX+3), 19
    LD (IX+4), 9
    LD (IX+5), 10
    LD (IX+6), 1
.ai_go:
    LD B, 2
    CALL REFRESH_SIDE_B
    XOR A
    LD (AI_UID), A
    LD A, 8
    LD (AI_TMR), A
    LD A, 4
    LD (G_MODE), A
    LD HL, STR_L_AI1
    CALL SET_LOG1
    LD HL, STR_L_AI2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

AI_TURN_UPDATE:
    LD HL, AI_TMR
    DEC (HL)
    RET NZ
    LD (HL), 8
.ai_nx:
    LD A, (AI_UID)
    CP MAX_UNITS
    JP NC, END_AI_TURN
    CALL GET_UNIT_IX
    LD A, (IX+0)
    OR A
    JR Z, .ai_sk
    LD A, (IX+1)
    CP 2
    JR NZ, .ai_sk
    LD A, (IX+6)
    OR A
    JR NZ, .ai_sk
    CALL AI_ACT_UNIT
    LD HL, AI_UID
    INC (HL)
    CALL CHECK_VICTORY
    LD A, 1
    LD (G_DIRTY), A
    RET
.ai_sk:
    LD HL, AI_UID
    INC (HL)
    JR .ai_nx

AI_ACT_UNIT:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD (IX+6), 1
    CALL AI_TRY_ATTACK
    OR A
    RET NZ
    ; Advance up to 3 tiles across closest bridge (North y=3, Central y=9, South y=14) toward Blue HQ (2,8)!
    LD D, 3
.am_lp:
    PUSH DE
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD B, (IX+3)
    LD C, (IX+4)
    LD A, B
    CP 11
    JR C, .tg_hq
    LD A, C
    CP 6
    LD E, 3                 ; North Bridge (10,3)
    JR C, .tg_g
    CP 12
    LD E, 9                 ; Central Bridge (10,9)
    JR C, .tg_g
    LD E, 14                ; South Bridge (11,14)
    JR .tg_g
.tg_hq:
    LD E, 8                 ; Blue HQ Castle (2,8)
.tg_g:
    ; Prefer moving LEFT if passable, else vertically toward bridge/HQ Y!
    LD A, B
    CP 3
    JR C, .try_v
    PUSH BC
    DEC B
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .try_v
    DEC B
    JR .do_st
.try_v:
    LD A, C
    CP E
    JR Z, .no_st
    JR C, .tr_dn
    PUSH BC
    DEC C
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .no_st
    DEC C
    JR .do_st
.tr_dn:
    PUSH BC
    INC C
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .no_st
    INC C
.do_st:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD (IX+3), B
    LD (IX+4), C
    LD A, (IX+2)
    OR A
    JR Z, .ac_c
    CP 3
    JR NZ, .no_st
.ac_c:
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    JR C, .no_st
    LD HL, RAM_OWN
    ADD HL, DE
    LD (HL), 2
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 6
    JR NZ, .no_st
    LD A, 6
    LD (G_MODE), A
    LD HL, STR_L_LOS1
    CALL SET_LOG1
    LD HL, STR_L_LOS2
    CALL SET_LOG2
.no_st:
    POP DE
    DEC D
    JP NZ, .am_lp
    CALL AI_TRY_ATTACK
    RET

AI_CAN_STEP_BC:
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR NZ, .acs_no
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 3
    JR Z, .acs_no
    CP 2
    JR Z, .acs_no
    LD A, 1
    RET
.acs_no:
    XOR A
    RET

AI_TRY_ATTACK:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD B, (IX+3)
    LD C, (IX+4)
    LD A, (IX+2)
    CP 2
    LD D, 1
    JR NZ, .at_s
    LD D, 2
.at_s:
    LD IX, UNIT_TBL
    XOR A
.at_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .at_n
    LD A, (IX+1)
    CP 1
    JR NZ, .at_n
    LD A, (IX+3)
    SUB B
    JR NC, .adx
    NEG
.adx:
    LD E, A
    LD A, (IX+4)
    SUB C
    JR NC, .ady
    NEG
.ady:
    ADD A, E
    CP D
    JR Z, .at_hit
    JR C, .at_hit
.at_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    POP AF
    INC A
    CP MAX_UNITS
    JR C, .at_lp
    XOR A
    RET
.at_hit:
    POP AF
    LD C, A
    LD A, (AI_UID)
    LD B, A
    CALL RESOLVE_COMBAT
    LD A, 1
    RET

END_AI_TURN:
    LD HL, G_TURN
    INC (HL)
    LD B, 1
    CALL ADD_INCOME_SIDE
    LD B, 1
    CALL REFRESH_SIDE_B
    LD A, (G_MODE)
    CP 5
    RET NC
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

; 16-bit scan over 396 cells for side B (+100G per owned Town/Castle)
ADD_INCOME_SIDE:
    LD A, B
    LD (TMP_0), A
    LD HL, RAM_OWN
    LD DE, 0
    LD BC, 396
.ai_in:
    LD A, (TMP_0)
    CP (HL)
    JR NZ, .ai_n2
    PUSH HL
    LD HL, 100
    ADD HL, DE
    EX DE, HL
    POP HL
.ai_n2:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .ai_in
    LD A, (TMP_0)
    CP 1
    JR NZ, .in_r
    LD HL, (BLUE_GOLD)
    ADD HL, DE
    LD (BLUE_GOLD), HL
    RET
.in_r:
    LD HL, (RED_GOLD)
    ADD HL, DE
    LD (RED_GOLD), HL
    RET

REFRESH_SIDE_B:
    LD IX, UNIT_TBL
    LD C, MAX_UNITS
.rs_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .rs_n
    LD A, (IX+1)
    CP B
    JR NZ, .rs_n
    LD (IX+6), 0
    PUSH BC
    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC
    POP BC
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP B
    JR NZ, .rs_n
    LD A, (IX+5)
    ADD A, 2
    CP 10
    JR C, .rs_h
    LD A, 10
.rs_h:
    LD (IX+5), A
.rs_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC C
    JR NZ, .rs_lp
    RET

CHECK_VICTORY:
    LD A, (G_MODE)
    CP 5
    RET NC
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
    LD D, 0
    LD E, 0
.cv_lp:
    LD A, (IX+0)
    OR A
    JR Z, .cv_n
    LD A, (IX+1)
    CP 1
    JR NZ, .cv_r
    INC D
    JR .cv_n
.cv_r:
    INC E
.cv_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .cv_lp
    LD A, E
    OR A
    JR NZ, .cv_l
    LD A, 5
    LD (G_MODE), A
    LD HL, STR_L_WIN1
    CALL SET_LOG1
    LD HL, STR_L_WIN2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    RET
.cv_l:
    LD A, D
    OR A
    RET NZ
    LD A, 6
    LD (G_MODE), A
    LD HL, STR_L_LOS1
    CALL SET_LOG1
    LD HL, STR_L_LOS2
    CALL SET_LOG2
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; 3-WINDOW 22x18 GRAND BATTLEFIELD + INSPECTOR + LOG RENDERER (8x8 TILES!)
; ============================================================================
RENDER_TAC8_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Stamp 22x18 Battlefield directly into cols 0..21, rows 0..17 (1 tile per cell!)
    LD C, 0                 ; y = 0..17
.ry:
    LD B, 0                 ; x = 0..21
.rx:
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    PUSH BC
    CP $FF
    JR Z, .dr_terr
    LD A, (IX+6)
    OR A
    JR NZ, .du_dn
    LD A, (IX+1)
    CP 1
    LD D, 96                ; BLUE 8x8 unit
    JR Z, .du_cl
    LD D, 100               ; RED 8x8 unit
    JR .du_cl
.du_dn:
    LD D, 104               ; DONE 8x8 unit
.du_cl:
    LD A, (IX+2)
    ADD A, D
    JR .stamp_1

.dr_terr:
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .dr_t2
    ; Terrain-preserving Cyan-highlighted 8x8 tile (20..25)!
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 20                ; MOVE_PLAIN
    JR Z, .stamp_1
    LD A, (HL)
    CP 1
    LD A, 21                ; MOVE_WOODS
    JR Z, .stamp_1
    LD A, (HL)
    CP 2
    LD A, 22                ; MOVE_MOUNT
    JR Z, .stamp_1
    LD A, (HL)
    CP 4
    LD A, 23                ; MOVE_BRIDGE
    JR Z, .stamp_1
    LD A, (HL)
    CP 5
    LD A, 24                ; MOVE_TOWN
    JR Z, .stamp_1
    LD A, 25                ; MOVE_CASTLE
    JR .stamp_1

.dr_t2:
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    JR Z, .dr_twn
    CP 6
    JR Z, .dr_cas
    ADD A, 8                ; 0=8, 1=9, 2=10, 3=11, 4=12!
    JR .stamp_1
.dr_twn:
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    ADD A, 13               ; 13=N, 14=B, 15=R
    JR .stamp_1
.dr_cas:
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    LD A, 16
    JR Z, .stamp_1
    LD A, 17

.stamp_1:
    POP BC
    PUSH BC
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; C * 32
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A

    POP BC
    INC B
    LD A, B
    CP 22
    JP C, .rx
    INC C
    LD A, C
    CP 18
    JP C, .ry

    ; 2) Window Borders (Vertical col 22 rows 0..17, Bottom box rows 18..23!)
    LD HL, RAM_PNT + 22
    LD DE, 32
    LD B, 18
.vb_lp:
    LD (HL), 2
    ADD HL, DE
    DJNZ .vb_lp

    LD HL, RAM_PNT + 18*32
    LD (HL), 3
    INC HL
    LD B, 30
.bb_t:
    LD (HL), 1
    INC HL
    DJNZ .bb_t
    LD (HL), 4
    LD A, 7
    LD (RAM_PNT + 18*32 + 22), A

    LD HL, RAM_PNT + 23*32
    LD (HL), 5
    INC HL
    LD B, 30
.bb_b:
    LD (HL), 1
    INC HL
    DJNZ .bb_b
    LD (HL), 6

    LD HL, RAM_PNT + 19*32
    LD B, 4
.bb_s:
    LD (HL), 2
    LD DE, 31
    ADD HL, DE
    LD (HL), 2
    INC HL
    DJNZ .bb_s

    ; 3) Right Tactical Inspector Panel (cols 23..31, rows 0..17)
    LD HL, STR_TURN
    LD B, 23
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_TURN)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 29
    LD C, 0
    LD D, 0
    CALL PNT_STR

    LD A, (G_MODE)
    CP 4
    LD HL, STR_P_BL
    JR NZ, .ph_w
    LD HL, STR_P_RD
.ph_w:
    LD B, 23
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_GOLD
    LD B, 23
    LD C, 3
    LD D, 96
    CALL PNT_STR
    LD HL, (BLUE_GOLD)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 27
    LD C, 4
    LD D, 0
    CALL PNT_STR

    LD HL, STR_TERR
    LD B, 23
    LD C, 6
    LD D, 96
    CALL PNT_STR
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A
    LD E, A
    LD D, 0
    LD HL, TERR_NAME_TBL
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD B, 23
    LD C, 7
    LD D, 0
    CALL PNT_STR

    LD HL, STR_DEF
    LD B, 23
    LD C, 8
    LD D, 96
    CALL PNT_STR
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, TERR_DEF_TBL
    ADD HL, DE
    LD A, (HL)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 8
    LD D, 0
    CALL PNT_STR

    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL FIND_UNIT_BC
    CP $FF
    JP Z, .no_ui
    LD A, (IX+1)
    CP 1
    LD HL, STR_U_BL
    JR Z, .ui_s
    LD HL, STR_U_RD
.ui_s:
    LD B, 23
    LD C, 10
    LD D, 96
    CALL PNT_STR
    LD E, (IX+2)
    LD D, 0
    LD HL, CLASS_NAME_TBL
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD B, 23
    LD C, 11
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HP
    LD B, 23
    LD C, 13
    LD D, 96
    CALL PNT_STR
    LD A, (IX+5)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 27
    LD C, 13
    LD D, 0
    CALL PNT_STR

    LD HL, STR_ATK
    LD B, 23
    LD C, 14
    LD D, 96
    CALL PNT_STR
    LD E, (IX+2)
    LD D, 0
    LD HL, CLASS_ATK_TBL
    ADD HL, DE
    LD A, (HL)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 14
    LD D, 0
    CALL PNT_STR

    LD A, (IX+6)
    OR A
    LD HL, STR_RDY
    JR Z, .ui_st
    LD HL, STR_DON
.ui_st:
    LD B, 23
    LD C, 16
    LD D, 0
    CALL PNT_STR
    JR .dr_log

.no_ui:
    LD HL, STR_KEYS1
    LD B, 23
    LD C, 12
    LD D, 96
    CALL PNT_STR
    LD HL, STR_KEYS2
    LD B, 23
    LD C, 14
    LD D, 96
    CALL PNT_STR
    LD HL, STR_KEYS3
    LD B, 23
    LD C, 16
    LD D, 96
    CALL PNT_STR

.dr_log:
    LD HL, LOG_LINE1
    LD B, 2
    LD C, 19
    LD D, 0
    CALL PNT_STR
    LD HL, LOG_LINE2
    LD B, 2
    LD C, 21
    LD D, 96
    CALL PNT_STR

    LD A, (G_MODE)
    CP 3
    RET NZ
    LD A, (REC_IDX)
    OR A
    LD HL, STR_REC_0
    JR Z, .dr_rc
    CP 1
    LD HL, STR_REC_1
    JR Z, .dr_rc
    LD HL, STR_REC_2
.dr_rc:
    LD B, 2
    LD C, 21
    LD D, 0
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; Sprite 0: 8x8 Tactical Cursor Reticle
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 16
    LD A, 11
    JR Z, .sc0
    LD A, 15
.sc0:
    OUT (VDP_DATA), A

    ; Sprite 1: Selected Unit Frame
    LD A, (SEL_UID)
    CP $FF
    JR Z, .s_hit
    CALL GET_UNIT_IX
    LD A, (IX+4)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+3)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, 1
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

.s_hit:
    ; Sprite 2: Combat Impact Slash
    LD A, (HIT_TMR)
    OR A
    JR Z, .s_end
    LD A, (HIT_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (HIT_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, 2
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 2
    LD A, 8
    JR Z, .shc
    LD A, 15
.shc:
    OUT (VDP_DATA), A

.s_end:
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 7
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
.r1:
    BIT 4, B
    JR NZ, .r2
    LD A, 1
    LD (K_L), A
.r2:
    BIT 5, B
    JR NZ, .r3
    LD A, 1
    LD (K_U), A
.r3:
    BIT 6, B
    JR NZ, .r4
    LD A, 1
    LD (K_D), A
.r4:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_A), A
.r5x:
    BIT 5, B
    JR NZ, .r3e
    LD A, 1
    LD (K_B), A
.r3e:
    LD A, 3
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r7
    LD A, 1
    LD (K_E), A
.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (K_ESC), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    JR .jt
.ju: LD A, 1
     LD (K_U), A
     JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jd: LD A, 1
     LD (K_D), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 18
    JR Z, .st
    CP 5
    LD A, 20
    JR Z, .st
    LD A, 6
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_ok
    CP 3
    JR Z, .s_hit
    CP 4
    JR Z, .s_fan
    CP 5
    JR Z, .s_kil
    LD A, 0
    LD E, $68
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_ok:
    LD A, 0
    LD E, $44
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_hit:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 18
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_fan:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $18
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_kil:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 26
    CALL PSG_OUT
    LD A, 8
    LD E, 12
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

FMT_DEC4:
    LD IX, NUM_STR
    LD DE, 1000
    CALL .fd
    LD DE, 100
    CALL .fd
    LD DE, 10
    CALL .fd
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    RET
.fd:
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

; Grand-Theater Movement & Combat Tables (0=SPEAR, 1=HORSE, 2=ARCHR, 3=LORD)
CLASS_MOV_TBL:  DB 4, 6, 4, 4
CLASS_ATK_TBL:  DB 5, 6, 5, 7
TERR_DEF_TBL:   DB 0, 1, 2, 0, 0, 2, 3

TERR_NAME_TBL:
    DB "PLAIN ", 0
    DB "WOODS ", 0
    DB "MOUNT ", 0
    DB "RIVER ", 0
    DB "BRIDGE", 0
    DB "TOWN  ", 0
    DB "CASTLE", 0

CLASS_NAME_TBL:
    DB "SPEAR ", 0
    DB "HORSE ", 0
    DB "ARCHER", 0
    DB "LORD  ", 0

; 24 Unit Slots (16 Starting: 8 BLUE vs 8 RED + 8 Recruit Slots!)
UNIT_INIT_TBL:
    ; BLUE ARMY (0..7)
    DB 1, 1, 3,  2,  8, 12, 0, 0  ; 0: BLUE LORD at West HQ (2,8)
    DB 1, 1, 0,  6,  3, 10, 0, 0  ; 1: BLUE SPEAR North Bridge
    DB 1, 1, 1,  7,  2, 10, 0, 0  ; 2: BLUE HORSE North Flank
    DB 1, 1, 2,  5,  5,  8, 0, 0  ; 3: BLUE ARCHER North-Center
    DB 1, 1, 0,  7,  9, 10, 0, 0  ; 4: BLUE SPEAR Central Bridge
    DB 1, 1, 2,  6, 10,  8, 0, 0  ; 5: BLUE ARCHER Center-South
    DB 1, 1, 0,  6, 14, 10, 0, 0  ; 6: BLUE SPEAR South Bridge
    DB 1, 1, 1,  7, 15, 10, 0, 0  ; 7: BLUE HORSE South Flank
    ; RED ARMY (8..15)
    DB 1, 2, 3, 19,  9, 12, 0, 0  ; 8: RED LORD at East HQ (19,9)
    DB 1, 2, 0, 14,  3, 10, 0, 0  ; 9: RED SPEAR North Bridge
    DB 1, 2, 1, 15,  2, 10, 0, 0  ; 10: RED HORSE North Flank
    DB 1, 2, 2, 15,  5,  8, 0, 0  ; 11: RED ARCHER North-Center
    DB 1, 2, 0, 13,  9, 10, 0, 0  ; 12: RED SPEAR Central Bridge
    DB 1, 2, 2, 14,  8,  8, 0, 0  ; 13: RED ARCHER Center-North
    DB 1, 2, 0, 15, 14, 10, 0, 0  ; 14: RED SPEAR South Bridge
    DB 1, 2, 1, 14, 15, 10, 0, 0  ; 15: RED HORSE South Flank
    ; 8 Recruitable Slots (16..23)
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0
    DB 0, 0, 0,  0,  0,  0, 0, 0

STR_TURN:       DB "TURN", 0
STR_P_BL:       DB "BLUE TURN", 0
STR_P_RD:       DB "RED TURN ", 0
STR_GOLD:       DB "GOLD", 0
STR_TERR:       DB "TERRAIN", 0
STR_DEF:        DB "DEF +", 0
STR_U_BL:       DB "BLUE UNIT", 0
STR_U_RD:       DB "RED UNIT ", 0
STR_HP:         DB "HP ", 0
STR_ATK:        DB "ATK ", 0
STR_RDY:        DB "READY", 0
STR_DON:        DB "DONE ", 0
STR_KEYS1:      DB "Z:SELECT", 0
STR_KEYS2:      DB "X:CANCEL", 0
STR_KEYS3:      DB "E:ENDTRN", 0

STR_L_TTL1:     DB "SHOGUN 8X8: GRAND CAMPAIGN", 0
STR_L_TTL2:     DB "PRESS [SPACE/Z] TO COMMAND!", 0
STR_L_B1:       DB "YOUR TURN! SELECT UNIT/BASE", 0
STR_L_B2:       DB "[Z]ACT  [X]BACK  [E]END TURN", 0
STR_L_SEL1:     DB "UNIT READY! CYAN=MOVE RANGE", 0
STR_L_SEL2:     DB "[Z]MOVE/ATTACK  [X]CANCEL", 0
STR_L_REC1:     DB "RECRUIT AT BASE (< / >):", 0
STR_L_REC2:     DB "[Z]HIRE  [X]CANCEL", 0
STR_REC_0:      DB ">SPEAR 100  HORSE 150  ARCH", 0
STR_REC_1:      DB " SPEAR 100 >HORSE 150  ARCH", 0
STR_REC_2:      DB " SPEAR 100  HORSE 150 >ARCH", 0
STR_L_NOG:      DB "NEED MORE GOLD OR MAX UNITS", 0
STR_L_ROK:      DB "REINFORCEMENT RECRUITED!", 0
STR_L_MOV:      DB "SQUAD ADVANCED TO POSITION!", 0
STR_L_CAP:      DB "TOWN CAPTURED! +100G / TURN", 0
STR_L_HIT:      DB "CLASH OF STEEL! ENEMY HIT!", 0
STR_L_KIL:      DB "ENEMY SQUAD ROUTED!", 0
STR_L_AI1:      DB "RED CLAN ADVANCES ON RIVER!", 0
STR_L_AI2:      DB "HOLD THE THREE BRIDGES...", 0
STR_L_WIN1:     DB "VICTORY! RED CLAN DEFEATED!", 0
STR_L_WIN2:     DB "PRESS [SPACE/Z] NEW BATTLE", 0
STR_L_LOS1:     DB "DEFEAT! BLUE CLAN FALLEN...", 0
STR_L_LOS2:     DB "PRESS [SPACE/Z] TO RETRY", 0
""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave2_assets/tac8_pgt.bin"
DATA_PCT:
    INCBIN "build/wave2_assets/tac8_pct.bin"
DATA_SGT:
    INCBIN "build/wave2_assets/tac8_sgt.bin"
DATA_MAP:
    INCBIN "build/wave2_assets/tac8_map.bin"
"""
    return part1 + part2


def build_tactics_8x8():
    src = make_tactics_8x8_z80_clean()
    with open(os.path.join(BASE_DIR, "build", "pj06_tactics_slg_8x8.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_tactics_slg_8x8.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_tactics_slg_8x8.rom: 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_tactics_8x8()
