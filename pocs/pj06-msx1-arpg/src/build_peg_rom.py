#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#20 — Finale!) — PEG SOLITAIRE (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Tactile Carved Walnut Marble Peg Solitaire (32KB Flat ROM, Locked 60fps, Zero TMS9918A Color Clash):
  - 3 Mathematically Verified 1-Peg Solvable Board Presets ([M]):
      0: ENGLISH 33  (Classic 33-Hole British Cross, 32 pegs, Center (3,3) Genius Target!)
      1: EURO 37     (Classic 37-Hole French Octagon, 36 pegs, (2,3) empty -> (4,3) Mirror Target!)
      2: DIAMOND 25  (25-Hole Diamond, 24 pegs, Center (3,3) Genius Target!)
  - Full-Size 16x16 Carved Wooden Sockets & Glossy 3D Sapphire Marbles on Emerald Baize Felt,
    with physical Left & Right Marble Gutters visually accumulating up to 36 captured marbles!
  - Instant Visual Guidance: Picking up a peg turns it Bright Gold and lights every legal
    2-step orthogonal landing socket Bright Emerald Green; auto-follows landed peg for fluid chaining!
  - Unlimited Full-History [U] Undo Stack (even after running out of moves!), live Legal Jump counter,
    official Genius/Master/Expert/Good ranking, and per-mode Best Pegs Remaining tracker!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_peg_z80():
    return """; PJ06 #9-20 PEG SOLITAIRE — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; 7x7 Board (49 bytes): 0=invalid wood corner, 1=empty socket, 2=peg marble!
RAM_BOARD   EQU $C000   ; 49B board cells (r*7 + c)
RAM_UNDO    EQU $C100   ; 128B Undo stack (up to 40 moves x 3B: from_idx, mid_idx, to_idx)

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_KEY_U     EQU $D001
V_KEY_D     EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_ACT   EQU $D005   ; SPACE / Z / Trig
V_KEY_UNDO  EQU $D006   ; U key
V_KEY_MODE  EQU $D007   ; M key
V_KEY_RST   EQU $D008   ; R / N key
V_OLD_ACT   EQU $D009
V_OLD_UNDO  EQU $D00A
V_OLD_MODE  EQU $D00B
V_OLD_RST   EQU $D00C
V_REP_TMR   EQU $D00D

G_MODE      EQU $D010   ; 0=ENGLISH 33, 1=EURO 37, 2=DIAMOND 25
G_STATE     EQU $D011   ; 0=ACTIVE, 1=STUCK_OR_WON (undo still allowed!)
G_CUR_R     EQU $D012   ; Cursor row 0..6
G_CUR_C     EQU $D013   ; Cursor col 0..6
G_HAS_SEL   EQU $D014   ; 0=none, 1=peg selected
G_SEL_R     EQU $D015   ; Selected peg row
G_SEL_C     EQU $D016   ; Selected peg col
G_PEG_CNT   EQU $D017   ; Remaining pegs on board
G_CAPTURED  EQU $D018   ; Captured marbles in side gutters (= moves made!)
G_LEGAL_CNT EQU $D019   ; Total legal jumps available on board
G_GOAL_IDX  EQU $D01A   ; Target 1-peg cell index (24 for (3,3), 31 for (4,3))
G_BANNER    EQU $D01B   ; 0=ready, 1=picked, 2=jumped, 3=undone, 4=no_jump, 5=finished
G_BEST_0    EQU $D01C   ; Best pegs remaining: English 33
G_BEST_1    EQU $D01D   ; Best pegs remaining: Euro 37
G_BEST_2    EQU $D01E   ; Best pegs remaining: Diamond 25
G_LAST_DR   EQU $D01F

TMP_0       EQU $D028
TMP_1       EQU $D029
TMP_2       EQU $D02A
TMP_3       EQU $D02B
TMP_4       EQU $D02C
TMP_5       EQU $D02D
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

    ; Upload 48 Peg Solitaire BG tiles (384B) identically to Bank 0, 1, 2!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    XOR A
    LD (G_MODE), A
    LD A, 32
    LD (G_BEST_0), A
    LD A, 36
    LD (G_BEST_1), A
    LD A, 24
    LD (G_BEST_2), A

    ; Pre-render Static Row 23 Control Guide (Bank 2 tiles 224..255)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N

    CALL PG_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL PG_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL PG_CHECK_HOTKEYS
    CALL PG_HANDLE_CURSOR
    CALL PG_HANDLE_ACTION
    CALL PG_BUILD_SAT
    CALL PG_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; 3 Mathematically Verified 1-Peg Solvable 7x7 Board Templates (49 bytes each)
;   0 = invalid wood corner, 1 = empty socket, 2 = sapphire peg marble
; ============================================================================
BOARD_ENG33:                ; 33 holes, 32 pegs, (3,3) empty & Genius target (idx 24)!
    DB 0,0,2,2,2,0,0
    DB 0,0,2,2,2,0,0
    DB 2,2,2,2,2,2,2
    DB 2,2,2,1,2,2,2
    DB 2,2,2,2,2,2,2
    DB 0,0,2,2,2,0,0
    DB 0,0,2,2,2,0,0

BOARD_EURO37:               ; 37 holes, 36 pegs, (2,3) empty -> (4,3) symmetric target (idx 31)!
    DB 0,0,2,2,2,0,0
    DB 0,2,2,2,2,2,0
    DB 2,2,2,1,2,2,2
    DB 2,2,2,2,2,2,2
    DB 2,2,2,2,2,2,2
    DB 0,2,2,2,2,2,0
    DB 0,0,2,2,2,0,0

BOARD_DIA25:                ; 25 holes, 24 pegs, (3,3) empty & Genius target (idx 24)!
    DB 0,0,0,2,0,0,0
    DB 0,0,2,2,2,0,0
    DB 0,2,2,2,2,2,0
    DB 2,2,2,1,2,2,2
    DB 0,2,2,2,2,2,0
    DB 0,0,2,2,2,0,0
    DB 0,0,0,2,0,0,0

; ============================================================================
; New Game Setup for Active Board Mode
; ============================================================================
PG_NEW_GAME:
    LD A, (G_MODE)
    OR A
    JR NZ, .m1
    LD HL, BOARD_ENG33
    LD A, 32
    LD B, 24                ; Goal (3,3)
    LD C, 1                 ; Start cursor on jumpable peg (1,3)!
    JR .m_go
.m1:
    CP 1
    JR NZ, .m2
    LD HL, BOARD_EURO37
    LD A, 36
    LD B, 31                ; Goal (4,3)
    LD C, 0                 ; Start cursor on jumpable peg (0,3)!
    JR .m_go
.m2:
    LD HL, BOARD_DIA25
    LD A, 24
    LD B, 24                ; Goal (3,3)
    LD C, 1                 ; Start cursor on jumpable peg (1,3)!
.m_go:
    LD (G_PEG_CNT), A
    LD A, B
    LD (G_GOAL_IDX), A
    LD A, C
    LD (G_CUR_R), A
    LD A, 3
    LD (G_CUR_C), A

    LD DE, RAM_BOARD
    LD BC, 49
    LDIR

    XOR A
    LD (G_STATE), A
    LD (G_HAS_SEL), A
    LD (G_CAPTURED), A
    LD (G_BANNER), A
    CALL PG_ANALYZE_BOARD
    CALL PG_RENDER_FULL
    RET

; ============================================================================
; Board Helpers: Cell Lookup, Legal Jump Verification & Full Board Scan
; ============================================================================
; Compute board index = B*7 + C -> A, and HL = &RAM_BOARD[idx]
RC_TO_BOARD_HL:
    LD A, B
    ADD A, A                ; 2B
    ADD A, A                ; 4B
    ADD A, B                ; 5B
    ADD A, B                ; 6B
    ADD A, B                ; 7B
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    RET

; Check if jumping from (G_SEL_R, G_SEL_C) to (B, C) is a legal orthogonal 2-step jump!
;   Returns Carry Clear (OR A; A=1) if legal, plus D = mid_r, E = mid_c; else A = 0!
IS_LEGAL_JUMP_FROM_SEL:
    ; Destination (B, C) must be empty socket (1)!
    PUSH BC
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP BC
    CP 1
    JR NZ, .ij_no

    ; Check same row (B == G_SEL_R) & |C - G_SEL_C| == 2, OR same col & |B - G_SEL_R| == 2!
    LD A, (G_SEL_R)
    CP B
    JR NZ, .ij_chk_col
    ; Same row! Check |C - G_SEL_C| == 2
    LD A, (G_SEL_C)
    SUB C
    CP 2
    JR Z, .ij_h_ok
    CP $FE                  ; -2
    JR NZ, .ij_no
.ij_h_ok:
    ; mid_r = B, mid_c = (C + G_SEL_C) >> 1
    LD D, B
    LD A, (G_SEL_C)
    ADD A, C
    SRL A
    LD E, A
    JR .ij_chk_mid

.ij_chk_col:
    LD A, (G_SEL_C)
    CP C
    JR NZ, .ij_no
    LD A, (G_SEL_R)
    SUB B
    CP 2
    JR Z, .ij_v_ok
    CP $FE
    JR NZ, .ij_no
.ij_v_ok:
    LD E, C
    LD A, (G_SEL_R)
    ADD A, B
    SRL A
    LD D, A

.ij_chk_mid:
    ; Midpoint (D, E) MUST contain a peg (2)!
    PUSH DE
    LD B, D
    LD C, E
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP DE
    CP 2
    JR NZ, .ij_no
    LD A, 1
    RET
.ij_no:
    XOR A
    RET

; Check if peg at (B, C) has AT LEAST ONE legal jump -> A = count (0..4)!
COUNT_PEG_JUMPS_BC:
    PUSH BC
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP BC
    CP 2
    JR Z, .cp_go
    XOR A
    RET
.cp_go:
    LD A, B
    LD (TMP_0), A           ; r
    LD A, C
    LD (TMP_1), A           ; c
    XOR A
    LD (TMP_2), A           ; count

    ; UP: r >= 2, (r-1,c)==2 && (r-2,c)==1
    LD A, (TMP_0)
    CP 2
    JR C, .cp_dn
    DEC A
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 2
    JR NZ, .cp_dn
    LD A, (TMP_0)
    SUB 2
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 1
    JR NZ, .cp_dn
    LD HL, TMP_2
    INC (HL)

.cp_dn:
    ; DOWN: r <= 4, (r+1,c)==2 && (r+2,c)==1
    LD A, (TMP_0)
    CP 5
    JR NC, .cp_lf
    INC A
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 2
    JR NZ, .cp_lf
    LD A, (TMP_0)
    ADD A, 2
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 1
    JR NZ, .cp_lf
    LD HL, TMP_2
    INC (HL)

.cp_lf:
    ; LEFT: c >= 2, (r,c-1)==2 && (r,c-2)==1
    LD A, (TMP_1)
    CP 2
    JR C, .cp_rt
    DEC A
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 2
    JR NZ, .cp_rt
    LD A, (TMP_1)
    SUB 2
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 1
    JR NZ, .cp_rt
    LD HL, TMP_2
    INC (HL)

.cp_rt:
    ; RIGHT: c <= 4, (r,c+1)==2 && (r,c+2)==1
    LD A, (TMP_1)
    CP 5
    JR NC, .cp_end
    INC A
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 2
    JR NZ, .cp_end
    LD A, (TMP_1)
    ADD A, 2
    LD C, A
    LD A, (TMP_0)
    LD B, A
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 1
    JR NZ, .cp_end
    LD HL, TMP_2
    INC (HL)

.cp_end:
    LD A, (TMP_2)
    RET

; Scan entire 7x7 board -> compute G_PEG_CNT, G_LEGAL_CNT, update G_BEST & G_STATE!
PG_ANALYZE_BOARD:
    XOR A
    LD (G_PEG_CNT), A
    LD (G_LEGAL_CNT), A
    LD B, 0
.an_r:
    LD C, 0
.an_c:
    PUSH BC
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    CP 2
    JR NZ, .an_nx
    LD HL, G_PEG_CNT
    INC (HL)
    POP BC
    PUSH BC
    CALL COUNT_PEG_JUMPS_BC
    LD HL, G_LEGAL_CNT
    ADD A, (HL)
    LD (HL), A
.an_nx:
    POP BC
    INC C
    LD A, C
    CP 7
    JR C, .an_c
    INC B
    LD A, B
    CP 7
    JR C, .an_r

    ; Update per-mode Best Pegs Remaining!
    LD A, (G_MODE)
    LD E, A
    LD D, 0
    LD HL, G_BEST_0
    ADD HL, DE
    LD A, (G_PEG_CNT)
    CP (HL)
    JR NC, .an_st
    LD (HL), A

.an_st:
    LD A, (G_LEGAL_CNT)
    OR A
    JR NZ, .an_act
    ; Zero legal jumps left -> Round Complete (Win or Stuck)!
    LD A, 1
    LD (G_STATE), A
    LD A, 5
    LD (G_BANNER), A
    XOR A
    LD (G_HAS_SEL), A
    RET
.an_act:
    XOR A
    LD (G_STATE), A
    RET

; ============================================================================
; Controls: [M] Mode, [R/N] Restart, [U] Undo, [ARW] Cursor, [SPACE/Z] Pick/Jump
; ============================================================================
PG_CHECK_HOTKEYS:
    ; [M] Cycle Board Mode (English 33 -> Euro 37 -> Diamond 25)
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    JR Z, .hk_rst
    LD A, C
    OR A
    JR NZ, .hk_rst
    LD A, (G_MODE)
    INC A
    CP 3
    JR C, .m_ok
    XOR A
.m_ok:
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    CALL PG_NEW_GAME
    RET

.hk_rst:
    ; [R] or [N] Restart Current Board
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .hk_undo
    LD A, C
    OR A
    JR NZ, .hk_undo
    LD A, 3
    CALL PLAY_SFX
    CALL PG_NEW_GAME
    RET

.hk_undo:
    ; [U] Full-History Undo (works anytime, even from Stuck/Finished state!)
    LD A, (V_KEY_UNDO)
    LD B, A
    LD A, (V_OLD_UNDO)
    LD C, A
    LD A, B
    LD (V_OLD_UNDO), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    LD A, (G_CAPTURED)
    OR A
    JR NZ, .do_undo
    LD A, 2
    CALL PLAY_SFX
    RET
.do_undo:
    DEC A
    LD (G_CAPTURED), A
    ; Offset = A * 3 into RAM_UNDO
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RAM_UNDO
    ADD HL, DE
    LD A, (HL)              ; from_idx -> restore peg (2)
    LD (TMP_0), A
    INC HL
    LD A, (HL)              ; mid_idx  -> restore jumped peg (2)
    LD (TMP_1), A
    INC HL
    LD A, (HL)              ; to_idx   -> restore empty hole (1)
    LD (TMP_2), A

    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 2
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 2
    LD A, (TMP_2)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 1

    ; Move cursor back to restored from_idx (divmod 7)!
    LD A, (TMP_0)
    LD B, 0
.ud_dm:
    CP 7
    JR C, .ud_dmo
    SUB 7
    INC B
    JR .ud_dm
.ud_dmo:
    LD (G_CUR_C), A
    LD A, B
    LD (G_CUR_R), A
    XOR A
    LD (G_HAS_SEL), A
    LD A, 3
    LD (G_BANNER), A        ; "MOVE UNDONE!"
    LD A, 3
    CALL PLAY_SFX
    CALL PG_ANALYZE_BOARD
    CALL PG_RENDER_FULL
    RET

PG_HANDLE_CURSOR:
    LD A, (G_STATE)
    OR A
    RET NZ

    LD A, (V_KEY_U)
    LD HL, V_KEY_D
    OR (HL)
    LD HL, V_KEY_L
    OR (HL)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .mv_dn
    XOR A
    LD (V_REP_TMR), A
    RET
.mv_dn:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .mv_go
    DEC A
    LD (V_REP_TMR), A
    RET
.mv_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A

    LD A, (V_KEY_U)
    OR A
    JR Z, .c_dn
    LD A, B
    OR A
    JR Z, .c_dn
    DEC B
    JR .c_try
.c_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .c_lf
    LD A, B
    CP 6
    JR NC, .c_lf
    INC B
    JR .c_try
.c_lf:
    LD A, (V_KEY_L)
    OR A
    JR Z, .c_rt
    LD A, C
    OR A
    JR Z, .c_rt
    DEC C
    JR .c_try
.c_rt:
    LD A, (V_KEY_R)
    OR A
    RET Z
    LD A, C
    CP 6
    RET NC
    INC C

.c_try:
    ; Only allow landing on valid board holes (RAM_BOARD[B,C] != 0)!
    PUSH BC
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP BC
    OR A
    RET Z
    LD A, B
    LD (G_CUR_R), A
    LD A, C
    LD (G_CUR_C), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_CURSOR_INSPECTOR
    RET

PG_HANDLE_ACTION:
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

    ; If Round Over -> SPACE restarts current board cleanly!
    LD A, (G_STATE)
    OR A
    JR Z, .ac_play
    LD A, 3
    CALL PLAY_SFX
    CALL PG_NEW_GAME
    RET

.ac_play:
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    PUSH BC
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP BC
    CP 2
    JR Z, .ac_on_peg
    CP 1
    JR Z, .ac_on_hole
    RET

.ac_on_peg:
    ; Clicking already-selected peg -> deselect!
    LD A, (G_HAS_SEL)
    OR A
    JR Z, .ac_pick
    LD A, (G_SEL_R)
    CP B
    JR NZ, .ac_pick
    LD A, (G_SEL_C)
    CP C
    JR NZ, .ac_pick
    XOR A
    LD (G_HAS_SEL), A
    LD (G_BANNER), A
    LD A, 6
    CALL PLAY_SFX
    CALL PG_RENDER_FULL
    RET

.ac_pick:
    ; Check if this peg has at least 1 legal jump!
    PUSH BC
    CALL COUNT_PEG_JUMPS_BC
    POP BC
    OR A
    JR NZ, .ac_pick_ok
    ; Peg has no legal jump -> buzz & inform!
    LD A, 4
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    CALL PG_RENDER_FULL
    RET
.ac_pick_ok:
    LD A, 1
    LD (G_HAS_SEL), A
    LD A, B
    LD (G_SEL_R), A
    LD A, C
    LD (G_SEL_C), A
    LD A, 1
    LD (G_BANNER), A        ; "PEG SELECTED! JUMP TO A GREEN RING!"
    LD A, 3
    CALL PLAY_SFX
    CALL PG_RENDER_FULL
    RET

.ac_on_hole:
    ; Empty socket: if a peg is selected & (B,C) is a legal jump target -> EXECUTE JUMP!!
    LD A, (G_HAS_SEL)
    OR A
    RET Z
    PUSH BC
    CALL IS_LEGAL_JUMP_FROM_SEL ; -> A=1 if legal, D=mid_r, E=mid_c!
    POP BC
    OR A
    JR NZ, .exec_jump
    LD A, 2
    CALL PLAY_SFX
    RET

.exec_jump:
    ; Save move to RAM_UNDO[G_CAPTURED * 3]: (from_idx, mid_idx, to_idx)!
    ; Compute to_idx (B,C), mid_idx (D,E), from_idx (G_SEL_R, G_SEL_C)
    PUSH DE                 ; mid (D,E)
    PUSH BC                 ; to  (B,C)
    CALL RC_TO_BOARD_HL
    LD (HL), 2              ; landed peg!
    LD A, E                 ; to_idx from RC_TO_BOARD_HL (Wait: E was index!)
    LD (TMP_5), A           ; to_idx
    POP BC
    POP DE
    PUSH BC
    LD B, D
    LD C, E
    CALL RC_TO_BOARD_HL
    LD (HL), 1              ; jumped peg captured -> empty!
    LD A, E
    LD (TMP_4), A           ; mid_idx
    LD A, (G_SEL_R)
    LD B, A
    LD A, (G_SEL_C)
    LD C, A
    CALL RC_TO_BOARD_HL
    LD (HL), 1              ; source socket -> empty!
    LD A, E
    LD (TMP_3), A           ; from_idx
    POP BC                  ; to (B,C)

    ; Push (TMP_3, TMP_4, TMP_5) onto RAM_UNDO!
    LD A, (G_CAPTURED)
    LD D, A
    ADD A, A
    ADD A, D
    LD E, A
    LD D, 0
    LD HL, RAM_UNDO
    ADD HL, DE
    LD A, (TMP_3)
    LD (HL), A
    INC HL
    LD A, (TMP_4)
    LD (HL), A
    INC HL
    LD A, (TMP_5)
    LD (HL), A
    LD HL, G_CAPTURED
    INC (HL)

    ; Auto-select landed peg if it can chain-jump immediately!
    XOR A
    LD (G_HAS_SEL), A
    LD A, 2
    LD (G_BANNER), A        ; "NICE JUMP! MARBLE CAPTURED!"

    CALL PG_ANALYZE_BOARD
    LD A, (G_STATE)
    OR A
    JR Z, .ej_cont
    ; Finished! Play victory fanfare if <= 1 peg, else soft end tone!
    LD A, (G_PEG_CNT)
    CP 2
    LD A, 4
    JR C, .ej_sf
    LD A, 2
.ej_sf:
    CALL PLAY_SFX
    CALL PG_RENDER_FULL
    RET

.ej_cont:
    ; If landed peg (G_CUR_R, G_CUR_C) can jump again -> auto-keep it selected for snappy chaining!
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL COUNT_PEG_JUMPS_BC
    OR A
    JR Z, .ej_ns
    LD A, 1
    LD (G_HAS_SEL), A
    LD A, (G_CUR_R)
    LD (G_SEL_R), A
    LD A, (G_CUR_C)
    LD (G_SEL_C), A
.ej_ns:
    LD A, 1
    CALL PLAY_SFX
    CALL PG_RENDER_FULL
    RET

; ============================================================================
; Full-Screen 32x24 Carved Walnut Board + Marble Gutters + 60-Col Slim Font!
; ============================================================================
PG_RENDER_FULL:
    ; 1) Clear PNT to Dark Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails: Row 1 (thick top rail), Row 18 (board/status divider), Row 22 (guide divider)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 18*32
    LD DE, RAM_PNT + 18*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Fill Emerald Green Baize Tabletop (Rows 2..17, cols 1..30)
    LD B, 2
.fl_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL
    PUSH HL
    POP DE
    INC DE
    PUSH BC
    LD (HL), 4
    LD BC, 29
    LDIR
    POP BC
    INC B
    LD A, B
    CP 18
    JR C, .fl_l

    ; Draw Carved Walnut Tray Frame (cols 8..23, Rows 2..17)!
    LD A, 10
    LD (RAM_PNT + 2*32 + 8), A      ; TL corner
    LD A, 11
    LD (RAM_PNT + 2*32 + 23), A     ; TR corner
    LD A, 12
    LD (RAM_PNT + 17*32 + 8), A     ; BL corner
    LD A, 13
    LD (RAM_PNT + 17*32 + 23), A    ; BR corner
    LD HL, RAM_PNT + 2*32 + 9
    LD B, 14
.tb_t:
    LD (HL), 6                      ; Top bevel rim
    INC HL
    DJNZ .tb_t
    LD HL, RAM_PNT + 17*32 + 9
    LD B, 14
.tb_b:
    LD (HL), 7                      ; Bottom bevel rim
    INC HL
    DJNZ .tb_b
    LD B, 3
.tb_s:
    LD A, B
    CALL PNT_ROW_HL
    LD DE, 8
    ADD HL, DE
    LD (HL), 8                      ; Left rim
    LD DE, 15
    ADD HL, DE
    LD (HL), 9                      ; Right rim
    INC B
    LD A, B
    CP 17
    JR C, .tb_s

    ; 2) Draw Left & Right Carved Side Marble Gutters (18 slots each = 36 captured marbles!)
    ;    Left Gutter:  cols 3 & 5, Rows 5..13 (9 rows x 2 cols = 18 slots: idx 0..17)
    ;    Right Gutter: cols 26 & 28, Rows 5..13 (9 rows x 2 cols = 18 slots: idx 18..35)
    XOR A
    LD (TMP_0), A           ; slot index 0..35
    LD B, 5                 ; row 5..13
.gt_l:
    LD A, B
    CALL PNT_ROW_HL
    PUSH HL
    LD DE, 3
    ADD HL, DE
    CALL DRAW_GUTTER_SLOT   ; col 3
    INC HL
    INC HL
    CALL DRAW_GUTTER_SLOT   ; col 5
    POP HL
    LD DE, 26
    ADD HL, DE
    CALL DRAW_GUTTER_SLOT   ; col 26
    INC HL
    INC HL
    CALL DRAW_GUTTER_SLOT   ; col 28
    INC B
    LD A, B
    CP 14
    JR C, .gt_l

    ; 3) Draw 7x7 Full-Size 16x16 Wooden Board Cells (Rows 3..16, cols 9..22)!
    LD B, 0
.bd_r:
    LD C, 0
.bd_c:
    PUSH BC
    CALL RC_TO_BOARD_HL     ; HL = &RAM_BOARD[B,C], E = idx
    LD A, (HL)
    LD D, E                 ; save cell idx in D
    POP BC
    PUSH BC

    OR A
    JR NZ, .bd_val
    ; Invalid board corner -> Carved Walnut Wood Panel (tile 5 x 2x2)!
    LD A, 5
    CALL PUT_SOLID_2X2_BC
    JR .bd_nx

.bd_val:
    CP 2
    JR Z, .bd_peg
    ; Empty Socket (1): Check if legal jump destination from selected peg!
    LD A, (G_HAS_SEL)
    OR A
    JR Z, .bd_chk_goal
    PUSH BC
    PUSH DE
    CALL IS_LEGAL_JUMP_FROM_SEL
    POP DE
    POP BC
    OR A
    JR Z, .bd_chk_goal
    ; Bright Emerald-Green Jump Target Ring (32..35)!
    LD A, 32
    CALL PUT_16X16_BC
    JR .bd_nx

.bd_chk_goal:
    ; Is this the Golden 1-Peg Target Star hole?
    LD A, (G_GOAL_IDX)
    CP D
    LD A, 16                ; Standard Empty Wooden Socket
    JR NZ, .bd_emp
    LD A, 20                ; Golden Target Star Socket!
.bd_emp:
    CALL PUT_16X16_BC
    JR .bd_nx

.bd_peg:
    ; Peg (2): Check Champion 1-Peg Victory!
    LD A, (G_PEG_CNT)
    CP 1
    JR NZ, .bd_chk_sel
    LD A, 36                ; Champion Crowned Ruby-Gold Victory Marble!
    CALL PUT_16X16_BC
    JR .bd_nx

.bd_chk_sel:
    ; Selected Peg -> Bright Gold Marble (28..31), else Royal Sapphire Marble (24..27)!
    LD A, (G_HAS_SEL)
    OR A
    JR Z, .bd_sap
    LD A, (G_SEL_R)
    CP B
    JR NZ, .bd_sap
    LD A, (G_SEL_C)
    CP C
    JR NZ, .bd_sap
    LD A, 28                ; Selected Bright Gold Marble!
    CALL PUT_16X16_BC
    JR .bd_nx
.bd_sap:
    LD A, 24                ; Glossy Sapphire Marble!
    CALL PUT_16X16_BC

.bd_nx:
    POP BC
    INC C
    LD A, C
    CP 7
    JR C, .bd_c
    INC B
    LD A, B
    CP 7
    JR C, .bd_r

    ; 4) Assign 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 19 (Bank 2 128..159): Primary Status Banner
    ;   Row 20 (Bank 2 160..191): Live Cursor & Jump Guide
    ;   Row 21 (Bank 2 192..223): Board Mode & Remaining Legal Jumps
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 19*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_STATUS_ROWS
    CALL RENDER_CURSOR_INSPECTOR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Draw one gutter slot at (HL): filled marble (15) if slot_idx < G_CAPTURED else empty channel (14)
DRAW_GUTTER_SLOT:
    LD A, (TMP_0)
    LD D, A
    INC A
    LD (TMP_0), A
    LD A, (G_CAPTURED)
    CP D
    JR Z, .gs_e
    JR C, .gs_e
    LD (HL), 15             ; Captured gleaming Sapphire marble!
    RET
.gs_e:
    LD (HL), 14             ; Empty dark gutter slot
    RET

; Stamp 2x2 solid tile A at board cell (B, C) -> screen row 3+B*2, col 9+C*2
PUT_SOLID_2X2_BC:
    PUSH AF
    LD A, B
    ADD A, A
    ADD A, 3
    CALL PNT_ROW_HL
    LD A, C
    ADD A, A
    ADD A, 9
    LD E, A
    LD D, 0
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC HL
    LD (HL), A
    RET

; Stamp 2x2 sequential 16x16 tile (A, A+1 / A+2, A+3) at board cell (B, C)
PUT_16X16_BC:
    PUSH AF
    LD A, B
    ADD A, A
    ADD A, 3
    CALL PNT_ROW_HL
    LD A, C
    ADD A, A
    ADD A, 9
    LD E, A
    LD D, 0
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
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
; Dynamic 60-Col Slim Font HUD & Tactical Status Rows (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; col 0..11  (x=4):   PEG SOLITAIRE (White  $F1)
    ; col 12..18 (x=96):  PEGS:32       (Cyan   $71)
    ; col 19..25 (x=152): MOVES:00      (Yellow $B1)
    ; col 26..31 (x=208): BEST:01       (Green  $31)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_PEGS
    CALL APP_STR_DE
    LD A, (G_PEG_CNT)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 96
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_MOVES
    CALL APP_STR_DE
    LD A, (G_CAPTURED)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 152
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_BEST
    CALL APP_STR_DE
    PUSH DE
    LD A, (G_MODE)
    LD E, A
    LD D, 0
    LD HL, G_BEST_0
    ADD HL, DE
    LD A, (HL)
    POP DE
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 208
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 12)*8
    LD BC, 7*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 19)*8
    LD BC, 7*8
    LD A, $B1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 26)*8
    LD BC, 6*8
    LD A, $31
    CALL VDP_FILLVM
    EI
    RET

RENDER_STATUS_ROWS:
    ; --- Row 19 (Bank 2 128..159): Primary Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_BANNER)
    OR A
    JR NZ, .sb1
    LD HL, STR_BN_0
    CALL APP_STR_DE
    LD C, $31
    JP .sb_up
.sb1: CP 1
    JR NZ, .sb2
    LD HL, STR_BN_1
    CALL APP_STR_DE
    LD C, $B1
    JP .sb_up
.sb2: CP 2
    JR NZ, .sb3
    LD HL, STR_BN_2
    CALL APP_STR_DE
    LD C, $31
    JP .sb_up
.sb3: CP 3
    JR NZ, .sb4
    LD HL, STR_BN_3
    CALL APP_STR_DE
    LD C, $71
    JP .sb_up
.sb4: CP 4
    JR NZ, .sb5
    LD HL, STR_BN_4
    CALL APP_STR_DE
    LD C, $91
    JP .sb_up
.sb5:
    ; Finished (Win or Stuck)! Determine Official Peg Solitaire Rank!
    LD A, (G_PEG_CNT)
    CP 1
    JR NZ, .rnk_2
    ; Check if lone peg is sitting in the Golden Target Goal hole!
    PUSH DE
    LD A, (G_GOAL_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    CP 2
    LD HL, STR_RK_GEN
    LD C, $31
    JR Z, .rnk_go
    LD HL, STR_RK_MAS
    LD C, $31
    JR .rnk_go
.rnk_2:
    CP 2
    LD HL, STR_RK_EXP
    LD C, $71
    JR Z, .rnk_go
    CP 3
    LD HL, STR_RK_GOD
    LD C, $B1
    JR Z, .rnk_go
    ; 4+ pegs remaining -> Stuck!
    LD HL, STR_RK_STK1
    CALL APP_STR_DE
    LD A, (G_PEG_CNT)
    CALL APP_DEC2_DE
    LD HL, STR_RK_STK2
    CALL APP_STR_DE
    LD C, $91
    JR .sb_up
.rnk_go:
    PUSH BC
    CALL APP_STR_DE
    POP BC
.sb_up:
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

    ; --- Row 21 (Bank 2 192..223): Board Mode + Legal Jumps + Captured ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_MD_PRE
    CALL APP_STR_DE
    LD A, (G_MODE)
    OR A
    LD HL, STR_MD_0
    JR Z, .md_s
    CP 1
    LD HL, STR_MD_1
    JR Z, .md_s
    LD HL, STR_MD_2
.md_s:
    CALL APP_STR_DE
    LD HL, STR_MD_JMP
    CALL APP_STR_DE
    LD A, (G_LEGAL_CNT)
    CALL APP_DEC2_DE
    LD HL, STR_MD_UND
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

; Row 20 (Bank 2 160..191): Live Cursor Cell Inspector!
RENDER_CURSOR_INSPECTOR:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    OR A
    JR Z, .ci_act
    LD HL, STR_CI_END
    CALL APP_STR_DE
    LD C, $B1
    JP .ci_up

.ci_act:
    ; Print coordinate "CELL A1: " (col A..G, row 1..7)
    LD HL, STR_CI_PRE
    CALL APP_STR_DE
    LD A, (G_CUR_C)
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, (G_CUR_R)
    ADD A, '1'
    LD (DE), A
    INC DE

    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    PUSH DE
    CALL RC_TO_BOARD_HL
    LD A, (HL)
    POP DE
    CP 2
    JR Z, .ci_peg

    ; Empty hole: check if legal jump target from selected peg!
    LD A, (G_HAS_SEL)
    OR A
    JR Z, .ci_emp
    PUSH DE
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL IS_LEGAL_JUMP_FROM_SEL
    POP DE
    OR A
    JR Z, .ci_emp
    LD HL, STR_CI_JMP
    CALL APP_STR_DE
    LD C, $31
    JR .ci_up
.ci_emp:
    LD HL, STR_CI_EMP
    CALL APP_STR_DE
    LD C, $E1
    JR .ci_up

.ci_peg:
    ; Count jumps for hovered peg!
    PUSH DE
    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    CALL COUNT_PEG_JUMPS_BC
    POP DE
    OR A
    JR Z, .ci_nop
    LD HL, STR_CI_PK1
    CALL APP_STR_DE
    LD C, $71
    JR .ci_up
.ci_nop:
    LD HL, STR_CI_NOP
    CALL APP_STR_DE
    LD C, $E1
.ci_up:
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
; 60-Column Proportional Slim Font Engine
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

; ============================================================================
; Sprites: 4-Corner 16x16 Blinking Selector Brackets (Yellow/White)
; ============================================================================
PG_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end

    ; Base Y = (3 + G_CUR_R*2)*8 - 1, Base X = (9 + G_CUR_C*2)*8
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A                 ; Y
    LD A, (G_CUR_C)
    ADD A, A
    ADD A, 9
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A                 ; X
    LD A, (V_FRAME)
    AND 16
    LD C, $0B               ; Bright Yellow
    JR Z, .sc_o
    LD C, $0F               ; Pure White
.sc_o:
    ; TL (0)
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    ; TR (1)
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    ; BL (2)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    ; BR (3)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL

.sat_end:
    LD (HL), $D0
    RET

PG_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; Input ([ARW], [SPACE]/[Z], [U] Undo, [M] Mode, [R]/[N] Restart), PSG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_UNDO), A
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
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 2, B                ; U (Row 5 bit 2 = Undo!)
    JR NZ, .nuk
    LD A, 1
    LD (V_KEY_UNDO), A
.nuk:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B                ; M (Row 4 bit 2 = Mode!)
    JR NZ, .nm
    LD A, 1
    LD (V_KEY_MODE), A
.nm:
    BIT 3, B                ; N (Row 4 bit 3 = Restart!)
    JR NZ, .nn
    LD A, 1
    LD (V_KEY_RST), A
.nn:
    BIT 7, B                ; R (Row 4 bit 7 = Restart!)
    JR NZ, .nrs
    LD A, 1
    LD (V_KEY_RST), A
.nrs:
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
    LD (V_KEY_U), A
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

PG_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Buzz
    LD A, 4
    LD E, $B8
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    ; Crisp wooden marble hop clack!
    LD A, 4
    LD E, $44
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    ; Pick / Undo chime
    LD A, 4
    LD E, $32
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    ; Genius 1-Peg Victory Fanfare!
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
.s6:
    LD A, 4
    LD E, $24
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
    LD A, 6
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
STR_TITLE:     DB "PEG SOLITAIRE", 0
STR_PEGS:      DB "PEGS:", 0
STR_MOVES:     DB "MOVES:", 0
STR_BEST:      DB "BEST:", 0

STR_BN_0:      DB "JUMP OVER ADJACENT PEGS! GOAL: 1 PEG ON STAR!", 0
STR_BN_1:      DB "PEG LIFTED! MOVE TO A GREEN RING & PRESS [SPACE]!", 0
STR_BN_2:      DB "PEG CAPTURED! KEEP JUMPING TOWARD 1 PEG!", 0
STR_BN_3:      DB "LAST JUMP UNDONE! TRY A NEW SEQUENCE!", 0
STR_BN_4:      DB "THAT PEG HAS NO LEGAL JUMP! PICK ANOTHER PEG!", 0

STR_RK_GEN:    DB "GENIUS!! 1 PEG ON THE GOLDEN STAR!! PERFECT!!", 0
STR_RK_MAS:    DB "MASTER!! 1 PEG REMAINING!! AMAZING SOLVE!!", 0
STR_RK_EXP:    DB "EXPERT!! ONLY 2 PEGS LEFT -- [U] UNDO OR [SPACE]", 0
STR_RK_GOD:    DB "GOOD!! 3 PEGS REMAINING -- [U] UNDO OR [SPACE]", 0
STR_RK_STK1:   DB "NO MORE JUMPS (", 0
STR_RK_STK2:   DB " PEGS LEFT) -- [U] UNDO OR [SPACE]", 0

STR_CI_PRE:    DB "HOLE ", 0
STR_CI_JMP:    DB " -- LEGAL LANDING! PRESS [SPACE] TO JUMP!", 0
STR_CI_EMP:    DB " -- EMPTY SOCKET (PICK A PEG TO JUMP HERE)", 0
STR_CI_PK1:    DB " -- JUMPABLE PEG! [SPACE] TO LIFT UP", 0
STR_CI_NOP:    DB " -- PEG (NO ADJACENT JUMP AVAILABLE YET)", 0
STR_CI_END:    DB "PRESS [U] TO UNDO BACKTRACK OR [SPACE] TO RESTART!", 0

STR_MD_PRE:    DB "BOARD: ", 0
STR_MD_0:      DB "ENGLISH 33", 0
STR_MD_1:      DB "EUROPEAN 37", 0
STR_MD_2:      DB "DIAMOND 25", 0
STR_MD_JMP:    DB "  --  LEGAL JUMPS: ", 0
STR_MD_UND:    DB "  ([M] BOARD)", 0

STR_GUIDE:     DB "[ARW] MOVE  [SPACE] JUMP  [U] UNDO  [M] BOARD  [R] RESET", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/peg_assets/peg_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/peg_assets/peg_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/peg_assets/peg_pct.bin"
"""

def build_peg():
    src = make_peg_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_pegsolitaire.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_pegsolitaire.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_pegsolitaire.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_peg()
