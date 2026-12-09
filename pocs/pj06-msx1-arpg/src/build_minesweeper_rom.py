#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#14) — MINESWEEPER (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Definitive MSX1 Tactical Minesweeper on TMS9918A SCREEN 2 (32KB Flat ROM):
  - 3 Classic Difficulties ([M] toggle): EASY (9x9, 10 mines), NORMAL (16x12, 30 mines), EXPERT (24x15, 60 mines)
    — all centered inside a 3D metallic bezel with ZERO TMS9918A color clash!
  - Embossed 3D covered buttons, crisp Red pennant flags (on 3D gray buttons), classic color-coded digits 1..8
    on high-contrast recessed dark slate, spiked naval mines, red explosion tile, and wrong-flag 'X' markers!
  - Guaranteed First-Click 3x3 Safe Zone (first dig ALWAYS opens a lush zero-cascade, never an instant loss!).
  - Full 8-Neighbor Iterative BFS Flood-Fill (handles up to full 360-cell Expert boards with zero stack risk!).
  - Pro Chord Reveal: pressing [SPACE] on a revealed number whose adjacent flags match automatically opens
    all remaining unflagged neighbors!
  - Live 60Hz Seconds Timer (0..999s) + Per-Difficulty Best Time records + 60-Col Proportional Slim Font HUD!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_minesweeper_z80():
    return """; PJ06 #9-14 MINESWEEPER — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Grid cell encoding (512B at $C000, indexed by r*32 + c, r=0..14, c=0..23):
;   bits 0..3 = adjacent mine count (0..8)
;   bit 4 ($10) = HAS_MINE
;   bit 5 ($20) = REVEALED
;   bit 6 ($40) = FLAGGED
;   bit 7 ($80) = DETONATED
RAM_GRID    EQU $C000   ; 512B Minefield
RAM_Q       EQU $C200   ; 1024B BFS Queue (up to 512 (r,c) pairs)
RAM_BEST    EQU $C600   ; 6B: 3x 16-bit Best Times (EASY, NORMAL, EXPERT; 0=none)

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007   ; SPACE / Z / Trig (Dig / Chord)
V_KEY_FLG   EQU $D008   ; F / X (Toggle Flag)
V_KEY_MODE  EQU $D009   ; M (Cycle Difficulty)
V_KEY_RST   EQU $D00A   ; R (New Board)
V_OLD_ACT   EQU $D00B
V_OLD_FLG   EQU $D00C
V_OLD_MODE  EQU $D00D
V_OLD_RST   EQU $D00E
V_REP_TMR   EQU $D00F

; Game State: 0=READY (pre-first-dig), 1=PLAYING, 2=WON, 3=LOST
G_STATE     EQU $D010
G_MODE      EQU $D011   ; 0=EASY(9x9,10), 1=NORMAL(16x12,30), 2=EXPERT(24x15,60)
G_COLS      EQU $D012
G_ROWS      EQU $D013
G_MINES     EQU $D014
G_OFF_C     EQU $D015   ; Screen col offset for centering
G_OFF_R     EQU $D016   ; Screen row offset for centering
G_CUR_R     EQU $D017
G_CUR_C     EQU $D018
G_FLAGS     EQU $D019   ; Number of flags currently placed
G_SAFE_LO   EQU $D01A   ; 16-bit remaining unrevealed safe cells!
G_SAFE_HI   EQU $D01B
G_SUB_SEC   EQU $D01C   ; 0..59 frame counter for 1-second timer
G_TIME_LO   EQU $D01D   ; 16-bit elapsed seconds (0..999)
G_TIME_HI   EQU $D01E
G_BOOM_R    EQU $D01F   ; Detonated mine coords
G_BOOM_C    EQU $D020

; BFS Queue & Scratch
Q_HEAD      EQU $D024   ; 2B pointer in $C200..$C5FF
Q_TAIL      EQU $D026   ; 2B pointer in $C200..$C5FF
BFS_R       EQU $D028
BFS_C       EQU $D029
TMP_0       EQU $D02A
TMP_1       EQU $D02B
TMP_2       EQU $D02C
TMP_3       EQU $D02D
TMP_4       EQU $D02E
TMP_5       EQU $D02F
SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F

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

    ; Upload 32 Minesweeper BG tiles (256B) to Bank 0, 1, 2 (tiles 128..255 FREE in ALL banks!)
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
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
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

    ; Init Best Times (0 = none), RNG seed, start in NORMAL (16x12, 30 mines)
    LD HL, RAM_BEST
    LD DE, RAM_BEST + 1
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_MODE), A
    LD A, $49
    LD (V_RNG), A
    LD A, $E1
    LD (V_RNG2), A

    ; Pre-render Static Row 23 Control Guide (Bank 2 tiles 224..255)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N

    CALL MS_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL MS_BLIT_SAT
    EI

    CALL MS_TICK_TIMER
    CALL READ_INPUT
    CALL MS_CHECK_SYS_KEYS
    CALL MS_TICK_GAME
    CALL MS_BUILD_SAT
    CALL MS_PSG_UPDATE
    JP MAIN_LOOP

; Difficulty Presets Table (8 bytes per mode: cols, rows, mines, off_c, off_r, safe_lo, safe_hi, pad)
MODE_PRESETS:
    DB 9,  9,  10, 11, 6,  71,  0, 0    ; 0: EASY   (9x9=81, 10 mines, 71 safe)
    DB 16, 12, 30, 8,  4, 162,  0, 0    ; 1: NORMAL (16x12=192, 30 mines, 162 safe)
    DB 24, 15, 60, 4,  3,  44,  1, 0    ; 2: EXPERT (24x15=360, 60 mines, 300=256+44 safe)

NEIGH_DR: DB $FF, $FF, $FF, $00, $00, $01, $01, $01
NEIGH_DC: DB $FF, $00, $01, $FF, $01, $FF, $00, $01

; ============================================================================
; New Board Init (Ready State — Mines Placed Safely on First Dig!)
; ============================================================================
MS_NEW_GAME:
    ; Clear 512B RAM_GRID
    LD HL, RAM_GRID
    LD DE, RAM_GRID + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Load preset parameters for G_MODE (0..2)
    LD A, (G_MODE)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MODE_PRESETS
    ADD HL, DE
    LD A, (HL)
    LD (G_COLS), A
    INC HL
    LD A, (HL)
    LD (G_ROWS), A
    INC HL
    LD A, (HL)
    LD (G_MINES), A
    INC HL
    LD A, (HL)
    LD (G_OFF_C), A
    INC HL
    LD A, (HL)
    LD (G_OFF_R), A
    INC HL
    LD A, (HL)
    LD (G_SAFE_LO), A
    INC HL
    LD A, (HL)
    LD (G_SAFE_HI), A

    XOR A
    LD (G_STATE), A         ; 0 = READY
    LD (G_FLAGS), A
    LD (G_SUB_SEC), A
    LD (G_TIME_LO), A
    LD (G_TIME_HI), A

    ; Center cursor in middle of active grid!
    LD A, (G_ROWS)
    SRL A
    LD (G_CUR_R), A
    LD A, (G_COLS)
    SRL A
    LD (G_CUR_C), A

    CALL MS_RENDER_FULL
    RET

; ============================================================================
; Real-Time 60Hz Seconds Timer (Runs Only During G_STATE == 1)
; ============================================================================
MS_TICK_TIMER:
    LD A, (G_STATE)
    CP 1
    RET NZ
    LD HL, G_SUB_SEC
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    ; Increment 16-bit G_TIME up to 999
    LD HL, (G_TIME_LO)
    LD DE, 999
    OR A
    SBC HL, DE
    RET NC                  ; cap at 999s
    LD HL, (G_TIME_LO)
    INC HL
    LD (G_TIME_LO), HL
    CALL RENDER_TOP_HUD_SLIM
    RET

; ============================================================================
; Helper: GET_CELL_HL(B=r, C=c) -> HL = &RAM_GRID[r*32 + c] (preserves BC, DE!)
; ============================================================================
GET_CELL_HL:
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, L
    OR C
    LD L, A
    LD A, H
    ADD A, RAM_GRID / 256
    LD H, A
    RET

; ============================================================================
; Guaranteed First-Click Safe Minefield Generator (3x3 Clear Around G_CUR_R/C!)
; ============================================================================
GEN_MINES_SAFE:
    LD A, (G_MINES)
    LD D, A                 ; D = mines left to place
.gm_l:
    ; Pick random r in 0..G_ROWS-1
    CALL NEXT_RNG
    LD HL, G_ROWS
    LD E, (HL)
.mr: CP E
    JR C, .mro
    SUB E
    JR .mr
.mro:
    LD B, A
    ; Pick random c in 0..G_COLS-1
    CALL NEXT_RNG
    LD HL, G_COLS
    LD E, (HL)
.mc: CP E
    JR C, .mco
    SUB E
    JR .mc
.mco:
    LD C, A

    ; Reject if inside 3x3 safe zone around (G_CUR_R, G_CUR_C)!
    LD A, (G_CUR_R)
    SUB B
    JR NC, .drp
    NEG
.drp:
    CP 2
    JR NC, .chk_dup         ; |dr| >= 2 -> outside safe zone!
    LD A, (G_CUR_C)
    SUB C
    JR NC, .dcp
    NEG
.dcp:
    CP 2
    JR C, .gm_l             ; |dr|<=1 AND |dc|<=1 -> inside safe zone, reroll!

.chk_dup:
    CALL GET_CELL_HL
    BIT 4, (HL)
    JR NZ, .gm_l            ; already has mine -> reroll!
    SET 4, (HL)             ; place MINE!
    DEC D
    JR NZ, .gm_l

    ; Compute exact 8-neighbor mine counts (0..8) for every cell!
    LD B, 0                 ; r = 0..G_ROWS-1
.cn_r:
    LD C, 0                 ; c = 0..G_COLS-1
.cn_c:
    CALL GET_CELL_HL
    BIT 4, (HL)
    JR NZ, .cn_nc           ; mine cell itself doesn't need count
    PUSH HL
    LD D, 0                 ; mine count = 0
    LD E, 0                 ; dir = 0..7
.cn_d:
    PUSH BC
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DR
    ADD HL, DE
    LD A, (HL)
    ADD A, B                ; nr = r + dr
    LD HL, G_ROWS
    CP (HL)
    JR NC, .cn_dn           ; out of bounds
    LD (TMP_0), A           ; save nr
    POP DE
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DC
    ADD HL, DE
    LD A, (HL)
    ADD A, C                ; nc = c + dc
    LD HL, G_COLS
    CP (HL)
    JR NC, .cn_dn
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL GET_CELL_HL
    BIT 4, (HL)
    JR Z, .cn_dn
    POP DE
    INC D                   ; neighbor has mine!
    PUSH DE
.cn_dn:
    POP DE
    POP BC
    INC E
    LD A, E
    CP 8
    JR C, .cn_d
    POP HL
    LD A, (HL)
    AND $F0                 ; preserve flags (e.g. player may have flagged before first dig!)
    OR D
    LD (HL), A
.cn_nc:
    INC C
    LD A, (G_COLS)
    CP C
    JR NZ, .cn_c
    INC B
    LD A, (G_ROWS)
    CP B
    JR NZ, .cn_r
    RET

; ============================================================================
; Iterative 8-Neighbor Zero-Flood-Fill BFS Reveal!
;   Input: B = r, C = c
; ============================================================================
REVEAL_CELL_BFS:
    CALL GET_CELL_HL
    LD A, (HL)
    BIT 5, A
    RET NZ                  ; already revealed
    BIT 6, A
    RET NZ                  ; flagged (protected!)
    BIT 4, A
    JR Z, .rc_safe

    ; DETONATED MINE!!
    SET 7, (HL)             ; DETONATED!
    SET 5, (HL)
    LD A, B
    LD (G_BOOM_R), A
    LD A, C
    LD (G_BOOM_C), A
    LD A, 3
    LD (G_STATE), A         ; LOST!
    LD A, 5
    CALL PLAY_SFX
    RET

.rc_safe:
    ; Initialize BFS Queue
    LD HL, RAM_Q
    LD (Q_HEAD), HL
    LD (Q_TAIL), HL
    CALL BFS_ENQUEUE_BC     ; marks REVEALED, decrements G_SAFE, enqueues!

.bfs_loop:
    ; While Q_HEAD != Q_TAIL
    LD HL, (Q_HEAD)
    LD DE, (Q_TAIL)
    OR A
    SBC HL, DE
    JR Z, .bfs_done

    ; Pop (r, c) from Q_HEAD
    LD HL, (Q_HEAD)
    LD B, (HL)
    INC HL
    LD C, (HL)
    INC HL
    LD (Q_HEAD), HL

    ; Only expand 8 neighbors if this cell's adjacent mine count == 0!
    CALL GET_CELL_HL
    LD A, (HL)
    AND $0F
    JR NZ, .bfs_loop

    LD A, B
    LD (BFS_R), A
    LD A, C
    LD (BFS_C), A

    LD E, 0                 ; dir 0..7
.bfs_d:
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DR
    ADD HL, DE
    LD A, (BFS_R)
    ADD A, (HL)
    LD HL, G_ROWS
    CP (HL)
    JR NC, .bfs_dn
    LD B, A                 ; nr
    POP DE
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DC
    ADD HL, DE
    LD A, (BFS_C)
    ADD A, (HL)
    LD HL, G_COLS
    CP (HL)
    JR NC, .bfs_dn
    LD C, A                 ; nc
    CALL GET_CELL_HL
    LD A, (HL)
    BIT 5, A
    JR NZ, .bfs_dn          ; already revealed
    BIT 6, A
    JR NZ, .bfs_dn          ; flagged
    BIT 4, A
    JR NZ, .bfs_dn          ; mine
    CALL BFS_ENQUEUE_BC
.bfs_dn:
    POP DE
    INC E
    LD A, E
    CP 8
    JR C, .bfs_d
    JP .bfs_loop

.bfs_done:
    ; Check Victory: 16-bit G_SAFE == 0!
    LD HL, (G_SAFE_LO)
    LD A, H
    OR L
    RET NZ
    ; VICTORY!!
    LD A, 2
    LD (G_STATE), A
    CALL AUTO_FLAG_WIN_MINES
    CALL UPDATE_BEST_TIME
    LD A, 4
    CALL PLAY_SFX
    RET

; Mark (B, C) as REVEALED, decrement 16-bit G_SAFE, push (B, C) onto Q_TAIL!
BFS_ENQUEUE_BC:
    CALL GET_CELL_HL
    SET 5, (HL)
    LD HL, (G_SAFE_LO)
    DEC HL
    LD (G_SAFE_LO), HL
    LD HL, (Q_TAIL)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (Q_TAIL), HL
    RET

AUTO_FLAG_WIN_MINES:
    LD B, 0
.af_r:
    LD C, 0
.af_c:
    CALL GET_CELL_HL
    BIT 4, (HL)
    JR Z, .af_n
    SET 6, (HL)
.af_n:
    INC C
    LD A, (G_COLS)
    CP C
    JR NZ, .af_c
    INC B
    LD A, (G_ROWS)
    CP B
    JR NZ, .af_r
    LD A, (G_MINES)
    LD (G_FLAGS), A
    RET

UPDATE_BEST_TIME:
    ; Ensure winning time is at least 1s so 0 stays "no record"
    LD HL, (G_TIME_LO)
    LD A, H
    OR L
    JR NZ, .ub_nz
    INC HL
    LD (G_TIME_LO), HL
.ub_nz:
    LD A, (G_MODE)
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, RAM_BEST
    ADD IX, DE
    LD E, (IX+0)
    LD D, (IX+1)
    LD A, D
    OR E
    JR Z, .ub_set
    ; Compare new HL < old DE
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    RET NC
.ub_set:
    LD (IX+0), L
    LD (IX+1), H
    RET

; ============================================================================
; Controls & State Machine ([ARW], [SPACE] Dig/Chord, [F/X] Flag, [M] Mode, [R] New)
; ============================================================================
MS_CHECK_SYS_KEYS:
    ; [R] New Board
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .ck_m
    LD A, C
    OR A
    JR NZ, .ck_m
    LD A, 1
    CALL PLAY_SFX
    CALL MS_NEW_GAME
    RET
.ck_m:
    ; [M] Cycle Difficulty (0 -> 1 -> 2 -> 0)
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_MODE)
    INC A
    CP 3
    JR C, .m_ok
    XOR A
.m_ok:
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    CALL MS_NEW_GAME
    RET

MS_TICK_GAME:
    LD A, (G_STATE)
    CP 2
    JR C, MS_ST_ACTIVE
    ; State 2 (WON) or 3 (LOST): SPACE starts a fresh board!
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL MS_NEW_GAME
    RET

MS_ST_ACTIVE:
    ; 1) Cursor movement across G_ROWS x G_COLS!
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .mv_d
    XOR A
    LD (V_REP_TMR), A
    JR .act_flg
.mv_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .mv_go
    DEC A
    LD (V_REP_TMR), A
    JR .act_flg
.mv_go:
    LD A, 5
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, (G_CUR_C)
    OR A
    JR NZ, .ml1
    LD A, (G_COLS)
.ml1:
    DEC A
    LD (G_CUR_C), A
    JR .mv_ok
.mv_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mv_u
    LD A, (G_CUR_C)
    INC A
    LD HL, G_COLS
    CP (HL)
    JR C, .mr1
    XOR A
.mr1:
    LD (G_CUR_C), A
    JR .mv_ok
.mv_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .mv_dn
    LD A, (G_CUR_R)
    OR A
    JR NZ, .mu1
    LD A, (G_ROWS)
.mu1:
    DEC A
    LD (G_CUR_R), A
    JR .mv_ok
.mv_dn:
    LD A, (G_CUR_R)
    INC A
    LD HL, G_ROWS
    CP (HL)
    JR C, .md1
    XOR A
.md1:
    LD (G_CUR_R), A
.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_CURSOR_ROW_SLIM

.act_flg:
    ; 2) [F] or [X] -> Toggle Flag on covered cell!
    LD A, (V_KEY_FLG)
    LD B, A
    LD A, (V_OLD_FLG)
    LD C, A
    LD A, B
    LD (V_OLD_FLG), A
    OR A
    JR Z, .act_dig
    LD A, C
    OR A
    JR NZ, .act_dig

    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL GET_CELL_HL
    BIT 5, (HL)
    JR NZ, .act_dig         ; can't flag an already-revealed cell!
    BIT 6, (HL)
    JR NZ, .unflg
    SET 6, (HL)
    LD HL, G_FLAGS
    INC (HL)
    JR .flg_dn
.unflg:
    RES 6, (HL)
    LD HL, G_FLAGS
    DEC (HL)
.flg_dn:
    LD A, 3
    CALL PLAY_SFX
    CALL MS_RENDER_FULL
    RET

.act_dig:
    ; 3) [SPACE] / [Z] / Trigger -> Dig or Pro Chord Reveal!
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    ; If G_STATE == 0 (first dig!): generate guaranteed 3x3 safe minefield!
    LD A, (G_STATE)
    OR A
    JR NZ, .dg_play
    ; Clear flag on first-dig cell if player happened to flag it
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL GET_CELL_HL
    BIT 6, (HL)
    JP NZ, .dg_err
    CALL GEN_MINES_SAFE
    LD A, 1
    LD (G_STATE), A
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL REVEAL_CELL_BFS
    LD A, 1
    CALL PLAY_SFX
    CALL MS_RENDER_FULL
    RET

.dg_play:
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL GET_CELL_HL
    LD A, (HL)
    BIT 6, A
    JP NZ, .dg_err          ; flagged -> protected!
    BIT 5, A
    JR NZ, .dg_chord        ; already revealed -> try Pro Chord Reveal!
    CALL REVEAL_CELL_BFS
    LD A, (G_STATE)
    CP 1
    JR NZ, .dg_rnd          ; Win/Loss already played SFX
    LD A, 1
    CALL PLAY_SFX
.dg_rnd:
    CALL MS_RENDER_FULL
    RET

.dg_chord:
    ; Pro Chord Reveal: count adjacent flags around (G_CUR_R, G_CUR_C)!
    AND $0F
    OR A
    JP Z, .dg_err           ; empty '0' cell has nothing to chord
    LD (TMP_5), A           ; required flag count
    LD D, 0                 ; adj_flags = 0
    LD E, 0
.ch_c1:
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DR
    ADD HL, DE
    LD A, (G_CUR_R)
    ADD A, (HL)
    LD HL, G_ROWS
    CP (HL)
    JR NC, .ch_n1
    LD B, A
    POP DE
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DC
    ADD HL, DE
    LD A, (G_CUR_C)
    ADD A, (HL)
    LD HL, G_COLS
    CP (HL)
    JR NC, .ch_n1
    LD C, A
    CALL GET_CELL_HL
    BIT 6, (HL)
    JR Z, .ch_n1
    POP DE
    INC D
    PUSH DE
.ch_n1:
    POP DE
    INC E
    LD A, E
    CP 8
    JR C, .ch_c1

    ; Compare adj_flags (D) == required (TMP_5)
    LD A, (TMP_5)
    CP D
    JP NZ, .dg_err

    ; Chord matches! Open all 8 unrevealed, unflagged neighbors!
    LD E, 0
.ch_c2:
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DR
    ADD HL, DE
    LD A, (G_CUR_R)
    ADD A, (HL)
    LD HL, G_ROWS
    CP (HL)
    JR NC, .ch_n2
    LD B, A
    POP DE
    PUSH DE
    LD L, E
    LD H, 0
    LD DE, NEIGH_DC
    ADD HL, DE
    LD A, (G_CUR_C)
    ADD A, (HL)
    LD HL, G_COLS
    CP (HL)
    JR NC, .ch_n2
    LD C, A
    CALL REVEAL_CELL_BFS
    LD A, (G_STATE)
    CP 1
    JR NZ, .ch_brk          ; Won or Lost!
.ch_n2:
    POP DE
    INC E
    LD A, E
    CP 8
    JR C, .ch_c2
    LD A, 1
    CALL PLAY_SFX
    CALL MS_RENDER_FULL
    RET
.ch_brk:
    POP DE
    CALL MS_RENDER_FULL
    RET

.dg_err:
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; Full-Screen 32x24 Centered Bezel Minefield Renderer + 60-Col Slim Font!
; ============================================================================
MS_RENDER_FULL:
    ; 1) Clear PNT to Dark Navy Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 19)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Assign Full-Width 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 20 (Bank 2 128..159): Live Status / Win / Boom Banner
    ;   Row 21 (Bank 2 160..191): Cursor Telemetry & Chord Hint
    ;   Row 22 (Bank 2 192..223): Mode & Best Time Record
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 22*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; 2) Draw Centered 3D Metallic Bezel around Minefield!
    ;    Top bezel row = G_OFF_R - 1, cols = (G_OFF_C - 1) .. (G_OFF_C + G_COLS)
    LD A, (G_OFF_R)
    DEC A
    CALL PNT_ROW_HL
    LD A, (G_OFF_C)
    DEC A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 4              ; TL
    INC HL
    LD A, (G_COLS)
    LD B, A
.bt_l:
    LD (HL), 5              ; H
    INC HL
    DJNZ .bt_l
    LD (HL), 6              ; TR

    ;    Bottom bezel row = G_OFF_R + G_ROWS
    LD A, (G_OFF_R)
    LD HL, G_ROWS
    ADD A, (HL)
    CALL PNT_ROW_HL
    LD A, (G_OFF_C)
    DEC A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 8              ; BL
    INC HL
    LD A, (G_COLS)
    LD B, A
.bb_l:
    LD (HL), 5              ; H
    INC HL
    DJNZ .bb_l
    LD (HL), 9              ; BR

    ; 3) Render Every Cell (r = 0..G_ROWS-1, c = 0..G_COLS-1) + Left/Right Bezel V-bars!
    LD B, 0
.rg_r:
    PUSH BC
    LD A, (G_OFF_R)
    ADD A, B
    CALL PNT_ROW_HL
    LD A, (G_OFF_C)
    DEC A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 7              ; Left V-bar
    INC HL

    LD C, 0
.rg_c:
    PUSH HL
    CALL GET_CELL_HL
    LD A, (HL)
    CALL CELL_TO_TILE       ; -> A = tile ID (10..24)
    POP HL
    LD (HL), A
    INC HL
    INC C
    LD A, (G_COLS)
    CP C
    JR NZ, .rg_c

    LD (HL), 7              ; Right V-bar
    POP BC
    INC B
    LD A, (G_ROWS)
    CP B
    JR NZ, .rg_r

    ; 4) Render Dynamic 60-Col Slim Font Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_STATUS_ROWS_SLIM
    CALL RENDER_CURSOR_ROW_SLIM

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Map cell byte A (using G_STATE) -> tile ID (10..24)!
CELL_TO_TILE:
    BIT 7, A
    JR NZ, .ct_boom         ; Detonated mine (22)!
    LD D, A
    LD A, (G_STATE)
    CP 3
    JR Z, .ct_lost
    CP 2
    JR Z, .ct_won
    ; Normal READY / PLAYING state:
    BIT 5, D
    JR NZ, .ct_rev
    BIT 6, D
    LD A, 11                ; Red Flag
    RET NZ
    LD A, 10                ; Covered 3D Button
    RET
.ct_rev:
    LD A, D
    AND $0F
    ADD A, 12               ; 0->12, 1..8->13..20
    RET
.ct_boom:
    LD A, 22                ; Red Explosion Mine!
    RET
.ct_won:
    BIT 4, D
    LD A, 24                ; Defused Green Victory Flag!
    RET NZ
    LD A, D
    AND $0F
    ADD A, 12
    RET
.ct_lost:
    ; Game Over (LOST): reveal all unflagged mines (21) & mark wrong flags (23)!
    BIT 6, D
    JR Z, .cl_nf
    BIT 4, D
    LD A, 11                ; Correct Red Flag
    RET NZ
    LD A, 23                ; Wrong Flag 'X'!
    RET
.cl_nf:
    BIT 4, D
    LD A, 21                ; Unexploded Mine!
    RET NZ
    BIT 5, D
    JR NZ, .ct_rev
    LD A, 10                ; Unopened safe button
    RET

PNT_ROW_HL:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    RET

; ============================================================================
; Dynamic 60-Col Slim Font HUD & Telemetry Rows (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; Exact tile-aligned multi-color Top HUD:
    ;   col 0..9   (x=4):   MINESWEEPER (White  $F1)
    ;   col 10..17 (x=80):  MINES:030   (Red    $91)
    ;   col 18..24 (x=144): TIME:000S   (Cyan   $71)
    ;   col 25..31 (x=200): LV:NORM     (Yellow $B1)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    ; MINES:XXX (signed remaining = G_MINES - G_FLAGS!) at x=80 (col 10)
    LD DE, RAM_STR_BUF
    LD HL, STR_MN_L
    CALL APP_STR_DE
    LD A, (G_MINES)
    LD HL, G_FLAGS
    SUB (HL)
    JR NC, .mn_pos
    NEG
    LD B, A
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, B
    CALL APP_DEC2_DE
    JR .mn_dn
.mn_pos:
    CALL APP_DEC3_A
.mn_dn:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 80
    CALL SLIM_DRAW_STR

    ; TIME:XXXS at x=144 (col 18)
    LD DE, RAM_STR_BUF
    LD HL, STR_TM_L
    CALL APP_STR_DE
    LD HL, (G_TIME_LO)
    CALL APP_DEC3_HL
    LD A, 'S'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 144
    CALL SLIM_DRAW_STR

    ; LV:EASY / NORM / EXPT at x=200 (col 25)
    LD A, (G_MODE)
    OR A
    LD HL, STR_LV_E
    JR Z, .lv_ok
    CP 1
    LD HL, STR_LV_N
    JR Z, .lv_ok
    LD HL, STR_LV_X
.lv_ok:
    LD B, 200
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 10)*8
    LD BC, 8*8
    LD A, $91               ; Light Red MINES
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 18)*8
    LD BC, 7*8
    LD A, $71               ; Cyan TIME
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 25)*8
    LD BC, 7*8
    LD A, $B1               ; Bright Yellow LEVEL
    CALL VDP_FILLVM
    EI
    RET

RENDER_STATUS_ROWS_SLIM:
    ; --- Row 20 (Bank 2 128..159): Live Status / Victory / Explosion Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .rs_1
    LD HL, STR_ST_RDY
    CALL APP_STR_DE
    LD C, $B1
    JR .rs_up20
.rs_1:
    CP 1
    JR NZ, .rs_2
    LD HL, STR_ST_SWP
    CALL APP_STR_DE
    LD HL, (G_SAFE_LO)
    CALL APP_DEC3_HL
    LD HL, STR_ST_FLG
    CALL APP_STR_DE
    LD A, (G_FLAGS)
    CALL APP_DEC2_DE
    LD A, '/'
    LD (DE), A
    INC DE
    LD A, (G_MINES)
    CALL APP_DEC2_DE
    LD C, $71
    JR .rs_up20
.rs_2:
    CP 2
    JR NZ, .rs_3
    LD HL, STR_ST_W1
    CALL APP_STR_DE
    LD HL, (G_TIME_LO)
    CALL APP_DEC3_HL
    LD HL, STR_ST_W2
    CALL APP_STR_DE
    LD C, $31               ; Light Green VICTORY!
    JR .rs_up20
.rs_3:
    LD HL, STR_ST_L1
    CALL APP_STR_DE
    LD A, (G_BOOM_C)
    INC A
    CALL APP_DEC2_DE
    LD A, ','
    LD (DE), A
    INC DE
    LD A, (G_BOOM_R)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_ST_L2
    CALL APP_STR_DE
    LD C, $91               ; Light Red BOOM!
.rs_up20:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 22 (Bank 2 192..223): Mode Info & Best Time ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_MODE)
    OR A
    LD HL, STR_MD_E
    JR Z, .rm_s
    CP 1
    LD HL, STR_MD_N
    JR Z, .rm_s
    LD HL, STR_MD_X
.rm_s:
    CALL APP_STR_DE
    ; Lookup RAM_BEST[G_MODE]
    LD A, (G_MODE)
    ADD A, A
    LD C, A
    LD B, 0
    LD IX, RAM_BEST
    ADD IX, BC
    LD L, (IX+0)
    LD H, (IX+1)
    LD A, H
    OR L
    JR NZ, .rb_has
    LD HL, STR_B_NONE
    CALL APP_STR_DE
    JR .rb_dn
.rb_has:
    CALL APP_DEC3_HL
    LD A, 'S'
    LD (DE), A
    INC DE
.rb_dn:
    LD HL, STR_M_NEXT
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD BC, 256
    LD A, $E1
    CALL SLIM_UPLOAD_N
    RET

; Row 21 (Bank 2 160..191): Live Cursor Telemetry & Chord Hint!
RENDER_CURSOR_ROW_SLIM:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_POS_L
    CALL APP_STR_DE
    LD A, (G_CUR_C)
    INC A
    CALL APP_DEC2_DE
    LD A, ','
    LD (DE), A
    INC DE
    LD A, (G_CUR_R)
    INC A
    CALL APP_DEC2_DE
    LD HL, STR_POS_M
    CALL APP_STR_DE

    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL GET_CELL_HL
    LD A, (HL)
    BIT 7, A
    JR NZ, .rc_boom
    BIT 5, A
    JR NZ, .rc_rev
    BIT 6, A
    JR NZ, .rc_flg
    LD HL, STR_C_COV
    CALL APP_STR_DE
    LD C, $E1
    JR .rc_up
.rc_boom:
    LD HL, STR_C_BOOM
    CALL APP_STR_DE
    LD C, $91
    JR .rc_up
.rc_flg:
    LD HL, STR_C_FLG
    CALL APP_STR_DE
    LD C, $91
    JR .rc_up
.rc_rev:
    AND $0F
    OR A
    JR NZ, .rc_num
    LD HL, STR_C_EMP
    CALL APP_STR_DE
    LD C, $71
    JR .rc_up
.rc_num:
    LD B, A                 ; digit 1..8
    LD A, '['
    LD (DE), A
    INC DE
    LD A, B
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_C_CH1
    CALL APP_STR_DE
    LD A, B
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_C_CH2
    CALL APP_STR_DE
    LD C, $B1               ; Bright Yellow Chord Hint!
.rc_up:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 160*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine & 16-bit Decimal Formatter
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

SLIM_UPLOAD_N:
    DI
    PUSH AF
    PUSH BC
    PUSH DE
    LD HL, RAM_SLIM
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP BC
    POP AF
    CALL VDP_FILLVM
    EI
    RET

SLIM_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SLIM_PLOT_CHAR
    POP HL
    INC HL
    JR SLIM_DRAW_STR

SLIM_PLOT_CHAR:
    SUB 32
    JR NC, .sp1
    XOR A
.sp1:
    CP 64
    JR C, .sp2
    XOR A
.sp2:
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
    JR NC, .spd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD C, 1
    LD D, 6
.spr:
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
    LD A, B
    AND $F8
    ADD A, C
    LD E, A
    LD A, H
    LD H, RAM_SLIM / 256
    LD D, L
    LD L, E
    OR (HL)
    LD (HL), A
    LD A, D
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    ADD A, 8
    LD L, A
    LD A, D
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .spr
    POP BC
.spd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    JR NC, .sp_ok
    LD A, 250
.sp_ok:
    LD B, A
    RET

APP_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APP_STR_DE

APP_DEC2_DE:
    LD B, '0'
.a2t: CP 10
    JR C, .a2o
    SUB 10
    INC B
    JR .a2t
.a2o:
    ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_A:
    LD B, '0'
.a3h: CP 100
    JR C, .a3t
    SUB 100
    INC B
    JR .a3h
.a3t:
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; Format 16-bit HL (0..999) as 3 decimal digits into (DE++)!
APP_DEC3_HL:
    PUSH DE
    LD B, '0'
    LD DE, 100
.h3h:
    OR A
    SBC HL, DE
    JR C, .h3hd
    INC B
    JR .h3h
.h3hd:
    ADD HL, DE
    LD A, L
    POP DE
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: Single High-Contrast Blinking 8x8 Square Frame Cursor (Zero Limit Risk!)
; ============================================================================
MS_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JR NC, .sat_end

    ; Y = (G_OFF_R + G_CUR_R)*8 - 1
    LD A, (G_OFF_R)
    LD DE, G_CUR_R
    EX DE, HL
    ADD A, (HL)
    EX DE, HL
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    ; X = (G_OFF_C + G_CUR_C)*8
    LD A, (G_OFF_C)
    LD DE, G_CUR_C
    EX DE, HL
    ADD A, (HL)
    EX DE, HL
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 0              ; Hollow 8x8 frame
    INC HL
    ; Blink Bright Yellow ($0B) <-> Magenta ($0D) — pops over BOTH Gray buttons & Black floor!
    LD A, (V_FRAME)
    AND 16
    LD A, $0B
    JR Z, .sc1
    LD A, $0D
.sc1:
    LD (HL), A
    INC HL
.sat_end:
    LD (HL), $D0
    RET

MS_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET

; ============================================================================
; Input ([ARW], [SPACE]/[Z] Dig, [F]/[X] Flag, [M] Mode, [R] New), PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_FLG), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A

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
    ; Row 5: Z (bit 7 = Dig), X (bit 5 = Flag)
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
    LD (V_KEY_FLG), A
.nx:
    ; Row 3: F (bit 3 = Flag)
    LD A, 3
    CALL SNSMAT
    BIT 3, A
    JR NZ, .nf
    LD A, 1
    LD (V_KEY_FLG), A
.nf:
    ; Row 4: M (bit 2 = Mode), R (bit 7 = Reset)
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .nm
    LD A, 1
    LD (V_KEY_MODE), A
.nm:
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    ; Joystick 1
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

MS_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 5
    JP Z, .s5
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Buzz
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $C0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s1:
    ; Dig pop
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; Flag crisp click
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    ; Victory arpeggio!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $20
    JR .vg
.v2: LD E, $2A
    JR .vg
.v1: LD E, $36
.vg:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s5:
    ; BOOM Mine Detonation (PSG Noise + Bass!)
    LD A, 6
    LD E, 28
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 4
    CALL PSG_OUT
    LD A, 10
    LD E, 14
    CALL PSG_OUT
    RET
.s6:
    ; Soft cursor tick
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $22
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 3
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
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
    CP 4
    JR Z, .stl
    CP 5
    JR Z, .stl
    LD A, 5
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 18
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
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
    LD HL, V_RNG2
    ADD A, (HL)
    ADD A, 29
    LD (HL), A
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

; ============================================================================
; 60-Column Slim-Font Strings
; ============================================================================
STR_TITLE:     DB "MINESWEEPER", 0
STR_MN_L:      DB "MINES:", 0
STR_TM_L:      DB "TIME:", 0
STR_LV_E:      DB "LV:EASY", 0
STR_LV_N:      DB "LV:NORM", 0
STR_LV_X:      DB "LV:EXPT", 0

STR_ST_RDY:    DB "READY! FIRST DIG IS GUARANTEED SAFE (3X3 CLEAR)!", 0
STR_ST_SWP:    DB "SWEEPING... SAFE LEFT: ", 0
STR_ST_FLG:    DB "  --  FLAGS: ", 0
STR_ST_W1:     DB "FIELD CLEARED IN ", 0
STR_ST_W2:     DB "S!! ALL MINES DEFUSED! [SPACE] NEW", 0
STR_ST_L1:     DB "BOOM!! MINE DETONATED AT (", 0
STR_ST_L2:     DB ")! [SPACE] RETRY", 0

STR_POS_L:     DB "POS: (", 0
STR_POS_M:     DB ")  CELL: ", 0
STR_C_COV:     DB "COVERED -- [SPACE] DIG / [F/X] FLAG", 0
STR_C_BOOM:    DB "DETONATED MINE! [SPACE] RETRY", 0
STR_C_FLG:     DB "FLAGGED -- PROTECTED! [F/X] UNFLAG", 0
STR_C_EMP:     DB "CLEAR [0] -- NO ADJACENT MINES", 0
STR_C_CH1:     DB "] -- [SPACE] CHORD IF ", 0
STR_C_CH2:     DB " FLAGS!", 0

STR_MD_E:      DB "EASY (9X9, 10 MINES)  --  BEST: ", 0
STR_MD_N:      DB "NORMAL (16X12, 30 MINES) -- BEST: ", 0
STR_MD_X:      DB "EXPERT (24X15, 60 MINES) -- BEST: ", 0
STR_B_NONE:    DB "---", 0
STR_M_NEXT:    DB "  [M] NEXT", 0
STR_GUIDE:     DB "[ARW] MOVE [SPACE] DIG/CHORD [F/X] FLAG [M] MODE [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/minesweeper_assets/ms_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/minesweeper_assets/ms_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/minesweeper_assets/ms_pct.bin"
"""

def build_minesweeper():
    src = make_minesweeper_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_minesweeper.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_minesweeper.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_minesweeper.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_minesweeper()
