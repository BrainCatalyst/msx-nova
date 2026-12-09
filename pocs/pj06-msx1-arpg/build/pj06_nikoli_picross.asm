; --- MSX1 BIOS & Hardware Ports ---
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

RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
BOARD_CUR   EQU $C300       ; 100B (10x10 player state: 0=empty, 1=filled, 2=X-mark)
BOARD_TGT   EQU $C380       ; 100B (10x10 target solution: 0/1)
ROW_CLUES   EQU $C400       ; 40B  (10 rows x 4 bytes)
COL_CLUES   EQU $C440       ; 40B  (10 cols x 4 bytes)
ROW_DONE    EQU $C480       ; 10B  (1 if row matches target!)
COL_DONE    EQU $C490       ; 10B  (1 if col matches target!)
PUZ_TITLE   EQU $C4A0       ; 7B   (6 chars + null)

V_FRAME     EQU $C500
CUR_STG     EQU $C502       ; 0..5
CUR_X       EQU $C503       ; 0..9
CUR_Y       EQU $C504       ; 0..9
SOLVED_FLG  EQU $C505       ; 1 = puzzle complete!
REM_CELLS   EQU $C506       ; remaining unfilled target cells (0..100)
WRONG_FILLS EQU $C507       ; extra wrong fills count
G_DIRTY     EQU $C508
REP_TMR     EQU $C509

SFX_TMR     EQU $C510
SFX_TYPE    EQU $C511

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_A         EQU $C524       ; Z / SPACE (Fill / Next when solved)
K_B         EQU $C525       ; X (X-Mark)
K_N         EQU $C526       ; N (Next Puzzle)
K_RKEY      EQU $C527       ; R (Reset)
OLD_A       EQU $C528
OLD_B       EQU $C529
OLD_N       EQU $C52A
OLD_R       EQU $C52B

TMP_0       EQU $C530
TMP_1       EQU $C531
TMP_2       EQU $C532
NUM_STR     EQU $C540

NUM_PUZ     EQU 6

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
    LD B, $E2               ; SCREEN 2, 16x16 Cursor Sprite!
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

    ; Load identical Unified Tileset into Bank 0, Bank 1, and Bank 2 (full-height 24-row layout!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 32               ; 1 x 16x16 cursor frame
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $40
    LD (HL), 0
    LDIR

    XOR A
    LD (CUR_STG), A
    CALL LOAD_PUZZLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_bl
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_FULL_PNT
    CALL BLIT_PNT_FULL
.no_bl:
    EI

    CALL READ_INPUTS
    CALL HANDLE_INPUTS
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; PUZZLE LOADER (6 x 186B PUZZLES IN ROM -> RAM)
; ============================================================================
LOAD_PUZZLE:
    XOR A
    LD (SOLVED_FLG), A
    LD (CUR_X), A
    LD (CUR_Y), A
    ; Clear player board
    LD HL, BOARD_CUR
    LD DE, BOARD_CUR + 1
    LD BC, 99
    LD (HL), 0
    LDIR

    ; Compute puzzle offset = CUR_STG * 186
    LD A, (CUR_STG)
    LD B, A
    LD HL, DATA_PUZ
    LD DE, 186
    OR A
    JR Z, .lp_ok
.lp_ad:
    ADD HL, DE
    DJNZ .lp_ad
.lp_ok:
    ; Copy 100B target grid, 40B row clues, 40B col clues, 6B title
    LD DE, BOARD_TGT
    LD BC, 100
    LDIR
    LD DE, ROW_CLUES
    LD BC, 40
    LDIR
    LD DE, COL_CLUES
    LD BC, 40
    LDIR
    LD DE, PUZ_TITLE
    LD BC, 6
    LDIR
    XOR A
    LD (PUZ_TITLE + 6), A

    CALL EVAL_BOARD
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; EVALUATE ALL 10 ROWS & 10 COLS FOR COMPLETION + SOLVED CHECK!
; ============================================================================
EVAL_BOARD:
    XOR A
    LD (REM_CELLS), A
    LD (WRONG_FILLS), A

    LD A, 0
    LD (TMP_0), A           ; y = 0..9
.ry_lp:
    LD A, (TMP_0)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D                ; y * 10
    LD E, A
    LD D, 0
    LD IX, BOARD_CUR
    ADD IX, DE
    LD IY, BOARD_TGT
    ADD IY, DE

    LD B, 10
    LD C, 1                 ; row_match = 1
.rx_lp:
    LD A, (IX+0)
    CP 1                    ; player filled?
    LD D, 0
    JR NZ, .rx_0
    LD D, 1
.rx_0:
    LD A, (IY+0)            ; target 0/1
    CP D
    JR Z, .rx_ok
    LD C, 0
    OR A
    JR Z, .rx_wr
    LD HL, REM_CELLS
    INC (HL)
    JR .rx_ok
.rx_wr:
    LD HL, WRONG_FILLS
    INC (HL)
.rx_ok:
    INC IX
    INC IY
    DJNZ .rx_lp

    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, ROW_DONE
    ADD HL, DE
    LD (HL), C

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 10
    JR C, .ry_lp

    ; Check each col x = 0..9
    XOR A
    LD (TMP_0), A
.cx_lp:
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD IX, BOARD_CUR
    ADD IX, DE
    LD IY, BOARD_TGT
    ADD IY, DE
    LD B, 10
    LD C, 1                 ; col_match = 1
    LD DE, 10
.cy_lp:
    LD A, (IX+0)
    CP 1
    LD H, 0
    JR NZ, .cy_0
    LD H, 1
.cy_0:
    LD A, (IY+0)
    CP H
    JR Z, .cy_ok
    LD C, 0
.cy_ok:
    ADD IX, DE
    ADD IY, DE
    DJNZ .cy_lp

    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, COL_DONE
    ADD HL, DE
    LD (HL), C

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 10
    JR C, .cx_lp

    ; Solved when REM_CELLS == 0 AND WRONG_FILLS == 0!
    LD A, (REM_CELLS)
    LD HL, WRONG_FILLS
    OR (HL)
    RET NZ
    LD A, (SOLVED_FLG)
    OR A
    RET NZ
    LD A, 1
    LD (SOLVED_FLG), A
    LD A, 4                 ; Victory fanfare!
    CALL PLAY_SFX
    RET

; ============================================================================
; INPUTS & CONTROLS
; ============================================================================
HANDLE_INPUTS:
    ; [R] Reset current puzzle
    LD A, (K_RKEY)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .hi_n
    CALL LOAD_PUZZLE
    LD A, 1
    CALL PLAY_SFX
    RET
.hi_n:
    ; [N] Next puzzle
    LD A, (K_N)
    LD HL, OLD_N
    CALL EDGE_KEY
    OR A
    JR Z, .hi_sl
    CALL NEXT_PUZZLE
    RET
.hi_sl:
    ; If SOLVED, [Z] advances to next puzzle!
    LD A, (SOLVED_FLG)
    OR A
    JR Z, .hi_mv
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    CALL NEXT_PUZZLE
    RET

.hi_mv:
    ; Arrow cursor movement with smooth 7-frame auto-repeat!
    LD A, (K_L)
    LD HL, K_R
    OR (HL)
    LD HL, K_U
    OR (HL)
    LD HL, K_D
    OR (HL)
    OR A
    JR NZ, .mv_dn
    XOR A
    LD (REP_TMR), A
    JR .hi_ac
.mv_dn:
    LD A, (REP_TMR)
    OR A
    JR Z, .mv_go
    DEC A
    LD (REP_TMR), A
    JR .hi_ac
.mv_go:
    LD A, 7
    LD (REP_TMR), A
    LD A, (K_L)
    OR A
    JR Z, .mv_r
    LD A, (CUR_X)
    OR A
    JR Z, .mv_u
    DEC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    JR .mv_u
.mv_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_u
    LD A, (CUR_X)
    CP 9
    JR NC, .mv_u
    INC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
.mv_u:
    LD A, (K_U)
    OR A
    JR Z, .mv_d
    LD A, (CUR_Y)
    OR A
    JR Z, .hi_ac
    DEC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    JR .hi_ac
.mv_d:
    LD A, (K_D)
    OR A
    JR Z, .hi_ac
    LD A, (CUR_Y)
    CP 9
    JR NC, .hi_ac
    INC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.hi_ac:
    ; [Z] / SPACE: Toggle FILL (0/2 -> 1, 1 -> 0)!
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .hi_b
    CALL GET_CUR_CELL_HL
    LD A, (HL)
    CP 1
    LD A, 1
    JR NZ, .st_f
    XOR A
.st_f:
    LD (HL), A
    LD A, 2
    CALL PLAY_SFX
    CALL EVAL_BOARD
    LD A, 1
    LD (G_DIRTY), A
    RET

.hi_b:
    ; [X]: Toggle X-MARK (0/1 -> 2, 2 -> 0)!
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_CELL_HL
    LD A, (HL)
    CP 2
    LD A, 2
    JR NZ, .st_x
    XOR A
.st_x:
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    CALL EVAL_BOARD
    LD A, 1
    LD (G_DIRTY), A
    RET

GET_CUR_CELL_HL:
    LD A, (CUR_Y)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, BOARD_CUR
    ADD HL, DE
    RET

NEXT_PUZZLE:
    LD A, (CUR_STG)
    INC A
    CP NUM_PUZ
    JR C, .np_s
    XOR A
.np_s:
    LD (CUR_STG), A
    CALL LOAD_PUZZLE
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; 16x16 HARDWARE CURSOR SPRITE (ONLY 1 ACTIVE -> max_spr/line = 1!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, (SOLVED_FLG)
    OR A
    JR NZ, .us_off
    ; Y = (4 + CUR_Y * 2) * 8 = 32 + CUR_Y * 16
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 32
    DEC A
    OUT (VDP_DATA), A
    ; X = (8 + CUR_X * 2) * 8 = 64 + CUR_X * 16
    LD A, (CUR_X)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 64
    OUT (VDP_DATA), A
    XOR A                   ; pat 0
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 8
    LD A, 15                ; Bright White cursor
    JR Z, .us_c
    LD A, 11                ; Warm Amber pulse!
.us_c:
    OUT (VDP_DATA), A
.us_off:
    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; FULL-HEIGHT 24-ROW PNT RENDERER (CLUES + 160x160 GRID + RIGHT STATUS STRIP)
; ============================================================================
RENDER_FULL_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Top-Left Header Corner (cols 0..7, rows 0..3)
    LD HL, STR_HDR
    LD B, 0
    LD C, 0
    LD D, 0
    CALL PNT_STR

    LD HL, STR_STG
    LD B, 0
    LD C, 1
    LD D, 96
    CALL PNT_STR
    LD A, (CUR_STG)
    ADD A, '1'
    LD (RAM_PNT + 1*32 + 4), A
    LD A, '/' + 96
    LD (RAM_PNT + 1*32 + 5), A
    LD A, '6' + 96
    LD (RAM_PNT + 1*32 + 6), A

    ; Show Solved Picture Title OR Remaining count on Row 2!
    LD A, (SOLVED_FLG)
    OR A
    JR Z, .hd_rm
    LD HL, PUZ_TITLE
    LD B, 0
    LD C, 2
    LD D, 0
    CALL PNT_STR
    LD HL, STR_CLR
    LD B, 0
    LD C, 3
    LD D, 0
    CALL PNT_STR
    JR .dr_cc
.hd_rm:
    LD HL, STR_REM
    LD B, 0
    LD C, 2
    LD D, 96
    CALL PNT_STR
    LD A, (REM_CELLS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 4
    LD C, 2
    LD D, 0
    CALL PNT_STR

.dr_cc:
    ; 2) Top Column Clues (cols 8..27, rows 0..3 -> 10 cols x 4 rows!)
    XOR A
    LD (TMP_0), A           ; x = 0..9
.cc_x:
    ; Pick digit color mode for col x: Emerald (2) if COL_DONE[x], Amber (1) if CUR_X==x, else White (0)!
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, COL_DONE
    ADD HL, DE
    LD A, (HL)
    OR A
    LD C, 2                 ; Emerald solved!
    JR NZ, .cc_cm
    LD A, (CUR_X)
    CP E
    LD C, 1                 ; Amber active crosshair!
    JR Z, .cc_cm
    LD C, 0                 ; Crisp White
.cc_cm:
    LD A, C
    LD (TMP_2), A           ; color mode (0=W, 1=A, 2=E)

    ; Pointer to 4 clue bytes for col x: COL_CLUES + x*4
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, COL_CLUES
    ADD IX, DE

    LD B, 0                 ; clue slot r = 0..3 -> PNT row r, col = 8 + x*2
.cc_r:
    LD A, (IX+0)
    CP $FF
    JR Z, .cc_rn
    CALL MAP_CLUE_TILE      ; A = tile ID for clue number (0..10) in color mode TMP_2!
    PUSH AF
    ; PNT addr = r*32 + 8 + x*2
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_0)
    ADD A, A
    ADD A, 8
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A
.cc_rn:
    INC IX
    INC B
    LD A, B
    CP 4
    JR C, .cc_r

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 10
    JR C, .cc_x

    ; 3) Left Row Clues (cols 0..7, rows 4..23 -> 10 rows x 4 slots @ cols 0, 2, 4, 6!)
    XOR A
    LD (TMP_0), A           ; y = 0..9
.rc_y:
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, ROW_DONE
    ADD HL, DE
    LD A, (HL)
    OR A
    LD C, 2
    JR NZ, .rc_cm
    LD A, (CUR_Y)
    CP E
    LD C, 1
    JR Z, .rc_cm
    LD C, 0
.rc_cm:
    LD A, C
    LD (TMP_2), A

    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, ROW_CLUES
    ADD IX, DE

    LD B, 0                 ; slot s = 0..3 -> PNT col = s*2, row = 4 + y*2
.rc_s:
    LD A, (IX+0)
    CP $FF
    JR Z, .rc_sn
    CALL MAP_CLUE_TILE
    PUSH AF
    LD A, (TMP_0)
    ADD A, A
    ADD A, 4                ; row = 4 + y*2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A                ; col = s * 2 (clean 1-tile spacing!)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A
.rc_sn:
    INC IX
    INC B
    LD A, B
    CP 4
    JR C, .rc_s

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 10
    JR C, .rc_y

    ; 4) Render HUGE 10x10 Grid of 16x16px Cells (cols 8..27, rows 4..23)!
    LD IX, BOARD_CUR
    XOR A
    LD (TMP_0), A           ; y = 0..9
.gr_y:
    XOR A
    LD (TMP_1), A           ; x = 0..9
.gr_x:
    LD A, (IX+0)
    OR A
    JR Z, .cl_em
    CP 2
    JR Z, .cl_xm
    ; Filled cell: Emerald glow (16) if SOLVED, else Electric Cyan (8)!
    LD A, (SOLVED_FLG)
    OR A
    LD A, 8
    JR Z, .cl_go
    LD A, 16
    JR .cl_go
.cl_em:
    ; Use bold Brass top-seam empty cell (20) on row 5 for instant 5x5 visual grouping!
    LD A, (TMP_0)
    CP 5
    LD A, 4
    JR NZ, .cl_go
    LD A, 20
    JR .cl_go
.cl_xm:
    LD A, 12
.cl_go:
    LD C, A                 ; save base tile (4, 8, 12, 16, or 20) in C!
    LD A, (TMP_0)
    ADD A, A
    ADD A, 4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_1)
    ADD A, A
    ADD A, 8
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    ; Write 2x2 tiles (TL, TR, BL, BR)
    LD A, C
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A

    INC IX
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 10
    JP C, .gr_x
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 10
    JP C, .gr_y

    ; 5) Right Status Strip (cols 29..31: crisp controls legend!)
    LD HL, STR_R0
    LD B, 29
    LD C, 5
    LD D, 96
    CALL PNT_STR
    LD HL, STR_R1
    LD B, 29
    LD C, 8
    LD D, 96
    CALL PNT_STR
    LD HL, STR_R2
    LD B, 29
    LD C, 11
    LD D, 96
    CALL PNT_STR
    LD HL, STR_R3
    LD B, 29
    LD C, 14
    LD D, 96
    CALL PNT_STR
    RET

; Map clue value A (0..10) + color mode TMP_2 (0=White, 1=Amber, 2=Emerald) -> tile ID!
MAP_CLUE_TILE:
    CP 10
    JR Z, .mc_10
    LD E, A
    LD A, (TMP_2)
    OR A
    JR Z, .mc_w
    CP 1
    JR Z, .mc_a
    LD A, 208               ; Emerald digits 208..217
    ADD A, E
    RET
.mc_w:
    LD A, '0'               ; White digits 48..57
    ADD A, E
    RET
.mc_a:
    LD A, 192               ; Amber digits 192..201
    ADD A, E
    RET
.mc_10:
    LD A, (TMP_2)
    ADD A, 24               ; 24=White 10, 25=Amber 10, 26=Emerald 10!
    RET

FMT_DEC2:
    LD B, '0'
.f2_l:
    CP 10
    JR C, .f2_o
    SUB 10
    INC B
    JR .f2_l
.f2_o:
    ADD A, '0'
    LD (NUM_STR + 1), A
    LD A, B
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 2), A
    RET

; ============================================================================
; INPUTS & PSG CHIMES
; ============================================================================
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
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_B), A
.r5z:
    BIT 7, B
    JR NZ, .r4n
    LD A, 1
    LD (K_A), A
.r4n:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 3, B                ; Row 4 bit 3 = 'N'
    JR NZ, .r4r
    LD A, 1
    LD (K_N), A
.r4r:
    BIT 7, B                ; Row 4 bit 7 = 'R'
    JR NZ, .joy
    LD A, 1
    LD (K_RKEY), A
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
    LD A, 24
    JR Z, .st
    LD A, 5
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
    JR Z, .s_fl
    CP 3
    JR Z, .s_mk
    CP 4
    JR Z, .s_wn
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $50
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_fl:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $2C
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_mk:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $68
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_wn:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $16
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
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

STR_HDR:        DB "PICROSS", 0
STR_STG:        DB "STG ", 0
STR_REM:        DB "REM ", 0
STR_CLR:        DB "CLEAR! ", 0
STR_R0:         DB "Z:F", 0
STR_R1:         DB "X:X", 0
STR_R2:         DB "N:>", 0
STR_R3:         DB "R:0", 0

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

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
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

EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Write null-terminated string HL to RAM_PNT at (col=B, row=C), adding tile offset D (0 or 96 or 160)
PNT_STR:
    PUSH DE
    PUSH HL
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP HL                  ; HL = string
    POP BC                  ; B = tile offset (was D)
.ps_lp:
    LD A, (HL)
    OR A
    RET Z
    CP ' '
    JR Z, .ps_sp
    ADD A, B
    JR .ps_wr
.ps_sp:
    XOR A
.ps_wr:
    LD (DE), A
    INC HL
    INC DE
    JR .ps_lp

    ORG $8000
DATA_PGT:
    INCBIN "build/wave4_assets/pc_pgt.bin"
DATA_PCT:
    INCBIN "build/wave4_assets/pc_pct.bin"
DATA_SGT:
    INCBIN "build/wave4_assets/pc_sgt.bin"
DATA_PUZ:
    INCBIN "build/wave4_assets/pc_puz.bin"
