; ============================================================================
; NOVA: HITOFUDE 8-IN-1 — Extra 5 Modes Engine (Modes 3..7)
;   MODE 3: RUNE TOGGLE  (5x5 Lights Out, 20 verified stages)
;   MODE 4: ICE SLIDE    (5x5 Ice Floor Slide to Goal, 20 verified stages)
;   MODE 5: 2D RUBIK     (5x5 Row/Col Loop Shift, 20 verified stages)
;   MODE 6: SAME RUNE    (5x5 SameGame Connected Elimination, 20 verified boards)
;   MODE 7: RUNE MERGE   (5x5 2048-Style 1->9 Rune Merge, procedural)
; ============================================================================

; Shared RAM aliases inside 0xC580..0xC5FF (non-overlapping with Mode 0/1/2)
M_GOAL      EQU 0xC580      ; Goal cell (ICE SLIDE)
M_CUR       EQU 0xC581      ; Cursor cell 0..24 (Modes 3..6)
M_HEAD      EQU 0xC582      ; BFS head / scratch
M_TAIL      EQU 0xC583      ; BFS tail / scratch
M_MOVED     EQU 0xC584      ; Merge moved flag / scratch
M_MAXR      EQU 0xC585      ; Merge max rank (1..9)
M_GRID      EQU 0xC590      ; 25 bytes: 5x5 board state
M_AUX       EQU 0xC5B0      ; 25 bytes: visited / scratch
M_Q         EQU 0xC5D0      ; 25 bytes: BFS queue
M_LINE      EQU 0xC5E9      ; 5 bytes: 2048 line scratch
M_LINE2     EQU 0xC5EE      ; 5 bytes: 2048 compacted line scratch

; ============================================================================
; 16-bit LFSR RNG (used by RUNE MERGE)
; ============================================================================
RNG_NEXT:
    LD HL, (RNG_SEED)
    LD A, H
    OR L
    JR NZ, RN_OK
    LD HL, 0xACE1
RN_OK:
    ; True 16-bit Galois LFSR (x^16 + x^14 + x^13 + x^11 + 1 -> 0xB400) + FRAME_CNT mix
    SRL H
    RR L
    JR NC, RN_NOXOR
    LD A, H
    XOR 0xB4
    LD H, A
RN_NOXOR:
    LD A, (FRAME_CNT)
    XOR L
    LD L, A
    LD (RNG_SEED), HL
    XOR H                   ; Mix high & low bytes for uniform low bits!
    RET

; Unpack 4-byte LE bitmask at (HL) into M_GRID[0..24] (0 or 1)
UNPACK_MASK25_TO_GRID:
    LD DE, M_GRID
    LD B, 3                 ; 3 full bytes = 24 bits
UM25_BYTE:
    PUSH BC
    LD C, (HL)
    INC HL
    LD B, 8
UM25_BIT:
    LD A, C
    AND 1
    LD (DE), A
    INC DE
    SRL C
    DJNZ UM25_BIT
    POP BC
    DJNZ UM25_BYTE
    ; Bit 24 = bit 0 of 4th byte
    LD A, (HL)
    AND 1
    LD (DE), A
    RET

; ============================================================================
; MODE 3: RUNE TOGGLE (5x5 Lights Out — 20 Stages)
; ============================================================================
START_STAGE_TOG:
    ; Ptr = TOG_DATA + CUR_STAGE * 4
    LD A, (CUR_STAGE)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, TOG_DATA
    ADD HL, DE
    CALL UNPACK_MASK25_TO_GRID

    LD A, 12
    LD (M_CUR), A
    CALL RESET_COMMON_COUNTERS
    CALL TOG_RECOUNT
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

; PATH_LEN = number of OFF (0) cells (25 = ALL OFF = WIN!)
TOG_RECOUNT:
    LD HL, M_GRID
    LD B, 25
    LD C, 0
TR_L:
    LD A, (HL)
    OR A
    JR NZ, TR_N
    INC C
TR_N:
    INC HL
    DJNZ TR_L
    LD A, C
    LD (PATH_LEN), A
    RET

TOG_FLIP_CELL_A:
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    XOR 1
    LD (HL), A
    RET

UPDATE_PLAY_TOG:
    CALL TICK_PLAY_ANIM_AND_TIMERS
    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E
    JR Z, UPT_PRESS
    LD A, 2
    CALL PLAY_SFX
    JP START_STAGE_TOG

UPT_PRESS:
    BIT 0, E                ; Z/SPACE: toggle cross!
    JR Z, UPT_DIR
    LD A, (M_CUR)
    CALL TOG_FLIP_CELL_A
    ; Toggle 4 orthogonal neighbors (dirs 1..4)
    LD B, 1
UPT_NL:
    PUSH BC
    LD A, (M_CUR)
    CALL STEP_CELL_DIR
    JR C, UPT_NN
    LD A, C
    CALL TOG_FLIP_CELL_A
UPT_NN:
    POP BC
    INC B
    LD A, B
    CP 5
    JR C, UPT_NL

    CALL INC_MOVE_COUNT
    CALL TOG_RECOUNT
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPT_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D
    LD A, (M_CUR)
    CALL STEP_CELL_DIR
    RET C
    LD A, C
    LD (M_CUR), A
    LD A, 1
    CALL PLAY_SFX
    RET

; ============================================================================
; MODE 4: ICE SLIDE (5x5 Ice Floor Slide to Goal — 20 Stages)
; ============================================================================
START_STAGE_ICE:
    ; Ptr = ICE_DATA + CUR_STAGE * 6
    LD A, (CUR_STAGE)
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L
    ADD HL, HL              ; *4
    ADD HL, DE              ; *6
    LD DE, ICE_DATA
    ADD HL, DE

    LD A, (HL)              ; start
    LD (M_CUR), A
    INC HL
    LD A, (HL)              ; goal
    LD (M_GOAL), A
    INC HL
    CALL UNPACK_MASK25_TO_GRID ; rocks (1=rock, 0=ice)

    CALL RESET_COMMON_COUNTERS
    LD A, 1
    LD (PATH_LEN), A
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

UPDATE_PLAY_ICE:
    CALL TICK_PLAY_ANIM_AND_TIMERS
    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E
    JR Z, UPI_DIR
    LD A, 2
    CALL PLAY_SFX
    JP START_STAGE_ICE

UPI_DIR:
    LD A, D
    OR A
    RET Z
    ; Slide from M_CUR in direction D (1..4) until OOB or rock
    LD A, (M_CUR)
    LD (TMP_VAL), A         ; Save original pos
UPI_SLIDE:
    LD B, D
    LD A, (M_CUR)
    CALL STEP_CELL_DIR      ; C = next cell, Carry=1 if OOB
    JR C, UPI_STOP
    LD E, C
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, UPI_STOP         ; Hit rock!
    LD A, C
    LD (M_CUR), A
    LD D, B                 ; Restore dir D
    JR UPI_SLIDE

UPI_STOP:
    LD A, (M_CUR)
    LD B, A
    LD A, (TMP_VAL)
    CP B
    JR Z, UPI_BUZZ          ; Didn't move
    CALL INC_MOVE_COUNT
    LD A, (M_GOAL)
    CP B
    JR NZ, UPI_MOVED
    LD A, 25
    LD (PATH_LEN), A
    JP TRIGGER_STAGE_WIN
UPI_MOVED:
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET
UPI_BUZZ:
    LD A, 4
    CALL PLAY_SFX
    RET

; ============================================================================
; MODE 5: 2D RUBIK (5x5 Row/Col Loop Shift — 20 Stages)
; ============================================================================
START_STAGE_RUB:
    ; Ptr = RUB_DATA + CUR_STAGE * 25
    LD A, (CUR_STAGE)
    CALL MUL25_HL
    LD DE, RUB_DATA
    ADD HL, DE
    LD DE, M_GRID
    LD BC, 25
    LDIR

    LD A, 12
    LD (M_CUR), A
    CALL RESET_COMMON_COUNTERS
    CALL RUB_RECOUNT
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

; Multiply A by 25 -> HL
MUL25_HL:
    LD L, A
    LD H, 0
    LD D, H
    LD E, L                 ; *1
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    LD B, H
    LD C, L                 ; *8
    ADD HL, HL              ; *16
    ADD HL, BC              ; *24
    ADD HL, DE              ; *25
    RET

; PATH_LEN = cells matching home row (M_GRID[r*5+c] == r+1)
RUB_RECOUNT:
    LD HL, M_GRID
    LD C, 0                 ; matched count
    LD D, 1                 ; target row value 1..5
RR_ROW:
    LD B, 5
RR_COL:
    LD A, (HL)
    CP D
    JR NZ, RR_NM
    INC C
RR_NM:
    INC HL
    DJNZ RR_COL
    INC D
    LD A, D
    CP 6
    JR C, RR_ROW
    LD A, C
    LD (PATH_LEN), A
    RET

UPDATE_PLAY_RUB:
    CALL TICK_PLAY_ANIM_AND_TIMERS
    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E
    JR Z, UPR_ROW
    LD A, 2
    CALL PLAY_SFX
    JP START_STAGE_RUB

UPR_ROW:
    BIT 0, E                ; Z/SPACE: shift current ROW right by 1
    JR Z, UPR_COL
    LD A, (M_CUR)
    CALL CELL_TO_RC         ; H = row (0..4)
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, H                ; row * 5
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE              ; HL -> row[0]
    ; Save row[4], shift 3->4, 2->3, 1->2, 0->1, put saved at 0
    LD DE, 4
    ADD HL, DE              ; HL -> row[4]
    LD C, (HL)              ; C = old row[4]
    LD B, 4
UPR_RSH:
    DEC HL
    LD A, (HL)
    INC HL
    LD (HL), A
    DEC HL
    DJNZ UPR_RSH
    LD (HL), C
    JR UPR_AFTER_SHIFT

UPR_COL:
    BIT 6, E                ; X/U: shift current COL down by 1
    JR Z, UPR_DIR
    LD A, (M_CUR)
    CALL CELL_TO_RC         ; L = col (0..4)
    LD E, L
    LD D, 0
    LD HL, M_GRID + 20
    ADD HL, DE              ; HL -> (row 4, col)
    LD C, (HL)              ; C = old bottom
    LD B, 4
UPR_CSH:
    PUSH HL
    LD DE, -5
    ADD HL, DE
    LD A, (HL)
    POP HL
    LD (HL), A
    LD DE, -5
    ADD HL, DE
    DJNZ UPR_CSH
    LD (HL), C

UPR_AFTER_SHIFT:
    CALL INC_MOVE_COUNT
    CALL RUB_RECOUNT
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPR_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D
    LD A, (M_CUR)
    CALL STEP_CELL_DIR
    RET C
    LD A, C
    LD (M_CUR), A
    LD A, 1
    CALL PLAY_SFX
    RET

; ============================================================================
; MODE 6: SAME RUNE (5x5 SameGame Connected Elimination — 20 Clearable Boards)
; ============================================================================
START_STAGE_SAME:
    LD A, (CUR_STAGE)
    CALL MUL25_HL
    LD DE, SAME_DATA
    ADD HL, DE
    LD DE, M_GRID
    LD BC, 25
    LDIR

    LD A, 12
    LD (M_CUR), A
    CALL RESET_COMMON_COUNTERS
    CALL SAME_RECOUNT
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

; PATH_LEN = cleared (0) cell count (25 = ALL CLEAR!)
SAME_RECOUNT:
    LD HL, M_GRID
    LD B, 25
    LD C, 0
SR_L:
    LD A, (HL)
    OR A
    JR NZ, SR_N
    INC C
SR_N:
    INC HL
    DJNZ SR_L
    LD A, C
    LD (PATH_LEN), A
    RET

UPDATE_PLAY_SAME:
    CALL TICK_PLAY_ANIM_AND_TIMERS
    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E
    JR Z, UPS_POP
    LD A, 2
    CALL PLAY_SFX
    JP START_STAGE_SAME

UPS_POP:
    BIT 0, E                ; Z/SPACE: clear connected group >= 2!
    JP Z, UPS_DIR
    LD A, (M_CUR)
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, UPS_BUZZ          ; Empty cell
    LD (TMP_CONN), A        ; Target color (1..4)

    ; BFS to collect connected component into M_Q[0..M_TAIL-1]
    LD HL, M_AUX
    LD DE, M_AUX + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    LD A, (M_CUR)
    LD (M_Q), A
    LD E, A
    LD D, 0
    LD HL, M_AUX
    ADD HL, DE
    LD (HL), 1
    XOR A
    LD (M_HEAD), A
    LD A, 1
    LD (M_TAIL), A

UPS_BFS:
    LD A, (M_TAIL)
    LD B, A
    LD A, (M_HEAD)
    CP B
    JR NC, UPS_BFS_DONE
    LD E, A
    LD D, 0
    INC A
    LD (M_HEAD), A
    LD HL, M_Q
    ADD HL, DE
    LD A, (HL)
    LD (TMP_CELL), A

    LD B, 1
UPS_DIRL:
    PUSH BC
    LD A, (TMP_CELL)
    CALL STEP_CELL_DIR
    JR C, UPS_DN
    LD E, C
    LD D, 0
    LD HL, M_AUX
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, UPS_DN
    LD HL, M_GRID
    ADD HL, DE
    LD A, (TMP_CONN)
    CP (HL)
    JR NZ, UPS_DN
    ; Match! Mark visited & enqueue
    LD HL, M_AUX
    ADD HL, DE
    LD (HL), 1
    LD A, (M_TAIL)
    LD E, A
    INC A
    LD (M_TAIL), A
    LD HL, M_Q
    ADD HL, DE
    LD (HL), C
UPS_DN:
    POP BC
    INC B
    LD A, B
    CP 5
    JR C, UPS_DIRL
    JR UPS_BFS

UPS_BFS_DONE:
    LD A, (M_TAIL)
    CP 2
    JR C, UPS_BUZZ          ; Need >= 2 connected!

    ; Clear all cells in M_Q[0..M_TAIL-1]
    LD B, A
    LD HL, M_Q
UPS_CLR:
    LD E, (HL)
    LD D, 0
    PUSH HL
    LD HL, M_GRID
    ADD HL, DE
    LD (HL), 0
    POP HL
    INC HL
    DJNZ UPS_CLR

    CALL SAME_APPLY_GRAVITY
    CALL INC_MOVE_COUNT
    CALL SAME_RECOUNT
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    LD A, (M_TAIL)
    CP 4
    JR C, UPS_SFX
    LD A, 14
    LD (CHEER_TMR), A
UPS_SFX:
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPS_BUZZ:
    LD A, 4
    CALL PLAY_SFX
    RET

UPS_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D
    LD A, (M_CUR)
    CALL STEP_CELL_DIR
    RET C
    LD A, C
    LD (M_CUR), A
    LD A, 1
    CALL PLAY_SFX
    RET

; Gravity Down per column + Compact non-empty columns Left
SAME_APPLY_GRAVITY:
    ; 1. Gravity Down for cols 0..4
    LD C, 0
SAG_COL:
    ; Pack non-zero entries in col C from bottom (row 4) upward
    LD B, 4                 ; write_row = 4
    LD D, 4                 ; read_row = 4
SAG_RL:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C                ; read_row*5 + col
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    POP DE
    OR A
    JR Z, SAG_RN
    ; Write A to (B, C)
    PUSH AF
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, C
    LD E, A
    PUSH DE
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    POP DE
    POP AF
    LD (HL), A
    DEC B
SAG_RN:
    DEC D
    JP P, SAG_RL
    ; Fill remaining rows 0..B with 0
SAG_ZL:
    LD A, B
    OR A
    JP M, SAG_CN
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, C
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD (HL), 0
    DEC B
    JR SAG_ZL
SAG_CN:
    INC C
    LD A, C
    CP 5
    JR C, SAG_COL

    ; 2. Compact non-empty columns Left (a col is non-empty iff bottom row (4, c) != 0)
    LD B, 0                 ; write_col = 0
    LD C, 0                 ; read_col = 0
SAG_CL:
    LD E, C
    LD D, 0
    LD HL, M_GRID + 20
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, SAG_CLN
    ; Copy col C to col B if B != C
    LD A, B
    CP C
    JR Z, SAG_CBINC
    PUSH BC
    LD D, 5                 ; 5 rows
    LD E, 0                 ; row offset 0,5,10,15,20
SAG_CPY:
    PUSH DE
    LD A, E
    ADD A, C
    LD L, A
    LD H, 0
    LD DE, M_GRID
    ADD HL, DE
    LD A, (HL)
    LD (HL), 0
    POP DE
    PUSH AF
    PUSH DE
    LD A, E
    ADD A, B
    LD L, A
    LD H, 0
    LD DE, M_GRID
    ADD HL, DE
    POP DE
    POP AF
    LD (HL), A
    LD A, E
    ADD A, 5
    LD E, A
    DEC D
    JR NZ, SAG_CPY
    POP BC
SAG_CBINC:
    INC B
SAG_CLN:
    INC C
    LD A, C
    CP 5
    JR C, SAG_CL
    RET

; ============================================================================
; MODE 7: 2048 (Classic 5x5 Number Merge — 4 Goal Challenges via Q/E!)
;   CUR_STAGE 0 = GOAL 256  (rank 8)
;   CUR_STAGE 1 = GOAL 512  (rank 9)
;   CUR_STAGE 2 = GOAL 1024 (rank 10)
;   CUR_STAGE 3 = GOAL 2048 (rank 11)
;   Grid values: 0 = empty, 1..11 = 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048
; ============================================================================
T2048_GOAL_TBL:
    DB 8, 9, 10, 11

; Dynamically load 44 2048 tiles (11 ranks x 2x2 = 352B) into VRAM 0xC4..0xEF (Banks 1 & 2)
LOAD_2048_TILES:
    LD HL, T2048_PATTERNS
    LD DE, VRAM_PAT1 + (0xC4 * 8)
    LD BC, 352
    CALL LDIRVM
    LD HL, T2048_PATTERNS
    LD DE, VRAM_PAT2 + (0xC4 * 8)
    LD BC, 352
    CALL LDIRVM
    LD HL, T2048_COLORS
    LD DE, VRAM_COL1 + (0xC4 * 8)
    LD BC, 352
    CALL LDIRVM
    LD HL, T2048_COLORS
    LD DE, VRAM_COL2 + (0xC4 * 8)
    LD BC, 352
    CALL LDIRVM
    RET

RESTORE_BANK12_TILES:
    LD HL, BANK12_PATTERNS + (0xC4 * 8)
    LD DE, VRAM_PAT1 + (0xC4 * 8)
    LD BC, 384
    CALL LDIRVM
    LD HL, BANK12_PATTERNS + (0xC4 * 8)
    LD DE, VRAM_PAT2 + (0xC4 * 8)
    LD BC, 384
    CALL LDIRVM
    LD HL, BANK12_COLORS + (0xC4 * 8)
    LD DE, VRAM_COL1 + (0xC4 * 8)
    LD BC, 384
    CALL LDIRVM
    LD HL, BANK12_COLORS + (0xC4 * 8)
    LD DE, VRAM_COL2 + (0xC4 * 8)
    LD BC, 384
    CALL LDIRVM
    RET

START_STAGE_MERGE:
    CALL LOAD_2048_TILES
    CALL RESET_COMMON_COUNTERS

    ; Clear 5x5 board
    LD HL, M_GRID
    LD DE, M_GRID + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    ; Set goal rank from T2048_GOAL_TBL[CUR_STAGE] (8=256, 9=512, 10=1024, 11=2048)
    LD A, (CUR_STAGE)
    LD E, A
    LD D, 0
    LD HL, T2048_GOAL_TBL
    ADD HL, DE
    LD A, (HL)
    LD (M_GOAL), A

    ; Spawn 2 initial tiles (2 or 4)
    CALL MERGE_SPAWN_ONE
    CALL MERGE_SPAWN_ONE
    CALL MERGE_RECOUNT_MAX
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

; Spawn a 2 (rank 1, ~90%) or 4 (rank 2, ~10%) on a random empty cell
MERGE_SPAWN_ONE:
    LD HL, M_GRID
    LD DE, M_Q
    LD B, 25
    LD C, 0
    LD A, 0
MSO_SCAN:
    PUSH AF
    LD A, (HL)
    OR A
    JR NZ, MSO_SN
    POP AF
    PUSH AF
    LD (DE), A
    INC DE
    INC C
MSO_SN:
    POP AF
    INC A
    INC HL
    DJNZ MSO_SCAN

    LD A, C
    OR A
    RET Z                   ; Board full

    PUSH BC
    CALL RNG_NEXT
    POP BC
MSO_MOD:
    CP C
    JR C, MSO_GOT
    SUB C
    JR MSO_MOD
MSO_GOT:
    LD E, A
    LD D, 0
    LD HL, M_Q
    ADD HL, DE
    LD C, (HL)              ; C = chosen empty cell

    ; 10% chance of 4 (rank 2), 90% chance of 2 (rank 1)
    CALL RNG_NEXT
    CP 26                   ; 26 / 256 ~= 10.1%
    LD A, 1
    JR NC, MSO_PUT
    LD A, 2
MSO_PUT:
    LD E, C
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD (HL), A
    RET

; Compute max rank (1..11) on board -> M_MAXR & PATH_LEN
MERGE_RECOUNT_MAX:
    LD HL, M_GRID
    LD B, 25
    LD C, 1
MRM_L:
    LD A, (HL)
    CP C
    JR C, MRM_N
    LD C, A
MRM_N:
    INC HL
    DJNZ MRM_L
    LD A, C
    LD (M_MAXR), A
    LD (PATH_LEN), A
    RET

; Check if any legal 2048 move remains (empty cell OR equal orthogonal neighbors)
; Returns A = 1 if playable, A = 0 if game over (no moves left)
T2048_HAS_MOVES:
    ; 1. Any empty cell?
    LD HL, M_GRID
    LD B, 25
THM_EMP:
    LD A, (HL)
    OR A
    JR Z, THM_YES
    INC HL
    DJNZ THM_EMP

    ; 2. Any horizontal adjacent equal pair? (5 rows x 4 pairs)
    LD HL, M_GRID
    LD C, 5
THM_HR:
    LD B, 4
THM_HC:
    LD A, (HL)
    INC HL
    CP (HL)
    JR Z, THM_YES
    DJNZ THM_HC
    INC HL                  ; Advance past last cell of row
    DEC C
    JR NZ, THM_HR

    ; 3. Any vertical adjacent equal pair? (cells 0..19 vs +5)
    LD HL, M_GRID
    LD DE, M_GRID + 5
    LD B, 20
THM_VC:
    LD A, (DE)
    CP (HL)
    JR Z, THM_YES
    INC HL
    INC DE
    DJNZ THM_VC

    XOR A                   ; No moves left!
    RET
THM_YES:
    LD A, 1
    RET

; Standard 2048 line slide & merge on M_LINE[0..4] -> M_LINE2[0..4]; sets M_MOVED=1 if changed
MERGE_SLIDE_LINE:
    ; 1. Compact non-zeros into M_LINE2
    LD HL, M_LINE2
    LD B, 5
MSL_Z1:
    LD (HL), 0
    INC HL
    DJNZ MSL_Z1

    LD HL, M_LINE
    LD DE, M_LINE2
    LD B, 5
MSL_C1:
    LD A, (HL)
    OR A
    JR Z, MSL_C1N
    LD (DE), A
    INC DE
MSL_C1N:
    INC HL
    DJNZ MSL_C1

    ; 2. Merge adjacent equal ranks once per pair (capped at rank 11 = 2048)
    LD HL, M_LINE2
    LD B, 4
MSL_MG:
    LD A, (HL)
    OR A
    JR Z, MSL_MGN
    INC HL
    CP (HL)
    JR NZ, MSL_MG2
    ; Equal! Upgrade left cell to A+1 (max 11), clear right cell
    INC A
    CP 12
    JR C, MSL_CAPOK
    LD A, 11
MSL_CAPOK:
    DEC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    JR MSL_MGN
MSL_MG2:
    DEC HL
MSL_MGN:
    INC HL
    DJNZ MSL_MG

    ; 3. Compact M_LINE2 into M_AUX[0..4]
    LD HL, M_AUX
    LD B, 5
MSL_Z2:
    LD (HL), 0
    INC HL
    DJNZ MSL_Z2

    LD HL, M_LINE2
    LD DE, M_AUX
    LD B, 5
MSL_C2:
    LD A, (HL)
    OR A
    JR Z, MSL_C2N
    LD (DE), A
    INC DE
MSL_C2N:
    INC HL
    DJNZ MSL_C2

    ; 4. Detect change vs original M_LINE[0..4] & copy back to M_LINE2
    LD HL, M_LINE
    LD DE, M_AUX
    LD B, 5
MSL_CMP:
    LD A, (DE)
    CP (HL)
    JR Z, MSL_CS
    LD A, 1
    LD (M_MOVED), A
MSL_CS:
    INC HL
    INC DE
    DJNZ MSL_CMP

    LD HL, M_AUX
    LD DE, M_LINE2
    LD BC, 5
    LDIR
    RET

UPDATE_PLAY_MERGE:
    CALL TICK_PLAY_ANIM_AND_TIMERS
    BIT 3, E                ; Q = prev goal challenge
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E                ; E = next goal challenge
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E                ; R = fresh 2048 board
    JR Z, UPM_DIR
    LD A, 2
    CALL PLAY_SFX
    JP START_STAGE_MERGE

UPM_DIR:
    LD A, D
    OR A
    RET Z

    XOR A
    LD (M_MOVED), A
    LD A, (M_MAXR)
    PUSH AF                 ; Save old max rank

    ; Process 5 lines according to dir D (1=U, 2=R, 3=D, 4=L)
    LD C, 0
UPM_LINE:
    PUSH BC
    PUSH DE
    CALL MERGE_EXTRACT_LINE
    CALL MERGE_SLIDE_LINE
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    CALL MERGE_STORE_LINE
    POP DE
    POP BC
    INC C
    LD A, C
    CP 5
    JR C, UPM_LINE

    POP BC                  ; B = old max rank
    LD A, (M_MOVED)
    OR A
    JR Z, UPM_BUZZ

    CALL MERGE_SPAWN_ONE
    CALL INC_MOVE_COUNT
    CALL MERGE_RECOUNT_MAX

    ; Goal reached -> Stage Clear!
    LD A, (M_GOAL)
    LD C, A
    LD A, (M_MAXR)
    CP C
    JP NC, TRIGGER_STAGE_WIN

    ; Check for Game Over (no legal moves left)
    PUSH BC
    CALL T2048_HAS_MOVES
    POP BC
    OR A
    JR NZ, UPM_ALIVE
    LD A, 7                 ; "NO MOVES! PRESS R RETRY!"
    LD (MSG_ID), A
    LD A, 250
    LD (MSG_TIMER), A
    LD A, 4
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPM_ALIVE:
    LD A, (M_MAXR)
    CP B
    JR Z, UPM_TICK
    LD A, 14                ; New highest tile -> NOVA Wink Cheer!
    LD (CHEER_TMR), A
    LD A, 3
    JR UPM_SFX
UPM_TICK:
    LD A, 1
UPM_SFX:
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET
UPM_BUZZ:
    LD A, 4
    CALL PLAY_SFX
    RET

; Clean self-contained extract/store preserving D in TMP_VAL:
MERGE_EXTRACT_LINE:
    LD A, D
    LD (TMP_VAL), A
    LD B, 0
MEL2_L:
    PUSH BC
    LD A, (TMP_VAL)
    CALL MERGE_CELL_IDX_A   ; A=dir, C=line, B=k -> A=cell
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    POP BC
    LD E, B
    LD D, 0
    LD HL, M_LINE
    ADD HL, DE
    LD (HL), A
    INC B
    LD A, B
    CP 5
    JR C, MEL2_L
    RET

MERGE_STORE_LINE:
    LD A, D
    LD (TMP_VAL), A
    LD B, 0
MSL2_L:
    LD E, B
    LD D, 0
    LD HL, M_LINE2
    ADD HL, DE
    LD A, (HL)
    PUSH AF
    PUSH BC
    LD A, (TMP_VAL)
    CALL MERGE_CELL_IDX_A
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    POP BC
    POP AF
    LD (HL), A
    INC B
    LD A, B
    CP 5
    JR C, MSL2_L
    RET

; Input: A=dir(1=U,2=R,3=D,4=L), C=line(0..4), B=k(0..4) -> A = r*5+c
MERGE_CELL_IDX_A:
    CP 1                    ; UP: r=k, c=line
    JR NZ, MCIA_R
    LD H, B
    LD L, C
    JR MCIA_CALC
MCIA_R:
    CP 2                    ; RIGHT: r=line, c=4-k
    JR NZ, MCIA_D
    LD H, C
    LD A, 4
    SUB B
    LD L, A
    JR MCIA_CALC
MCIA_D:
    CP 3                    ; DOWN: r=4-k, c=line
    JR NZ, MCIA_L
    LD A, 4
    SUB B
    LD H, A
    LD L, C
    JR MCIA_CALC
MCIA_L:
    ; LEFT: r=line, c=k
    LD H, C
    LD L, B
MCIA_CALC:
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, H
    ADD A, L
    RET

RESET_COMMON_COUNTERS:
    XOR A
    LD (MOVE_LO), A
    LD (MOVE_HI), A
    LD (MSG_ID), A
    LD (MSG_TIMER), A
    LD (CHEER_TMR), A
    LD A, 0xFF
    LD (HINT_CELL), A
    RET

; ============================================================================
; CELL RENDERERS FOR MODES 3..7 (Called from DRAW_ONE_CELL_DISPATCH)
; Input: TMP_CELL = 0..24, B = x0, C = y0
; ============================================================================
DOC_MODE_EXTRA:
    LD A, (GAME_MODE)
    CP 3
    JP Z, DOC_M_TOG
    CP 4
    JP Z, DOC_M_ICE
    CP 5
    JP Z, DOC_M_RUB
    CP 6
    JP Z, DOC_M_SAME
    JP DOC_M_MERGE

DOC_M_TOG:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, DOC_PUT_EMPTY
    LD A, 0xFC              ; ON = Emerald Crystal
    JP DOC_PUT_2X2

DOC_M_ICE:
    LD A, (TMP_CELL)
    LD E, A
    LD A, (M_CUR)
    CP E
    JR NZ, DMI_G
    LD A, 0xFC              ; Player = Emerald Crystal
    JP DOC_PUT_2X2
DMI_G:
    LD A, (M_GOAL)
    CP E
    JR NZ, DMI_R
    LD A, 0x0F              ; Goal = Gold 4-way star!
    LD (TMP_CONN), A
    LD D, 0x70
    JP DRAW_CONDUIT_QUAD
DMI_R:
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, DOC_PUT_EMPTY
    LD A, 0x0F              ; Rock = Cyan 4-way pillar!
    LD (TMP_CONN), A
    LD D, 0x60
    JP DRAW_CONDUIT_QUAD

DOC_M_RUB:
    LD A, (TMP_CELL)
    CALL CELL_TO_RC         ; H = home row 0..4
    LD A, H
    INC A
    LD (TMP_R), A           ; TMP_R = home row value (1..5)
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)              ; value 1..5
    CP 1
    JP Z, DOC_PUT_GREEN1
    LD D, A
    LD A, (TMP_R)
    CP D
    LD A, D
    JP Z, DOC_PUT_GOLD_CP   ; In home row -> Radiant Gold!
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 0xA0             ; Out of home row -> Crisp White!
    JP DOC_PUT_2X2

DOC_M_SAME:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, DOC_PUT_EMPTY
    CP 1
    JP Z, DOC_PUT_GREEN1
    CP 2
    JR NZ, DMS_3
    LD A, 0xA4              ; White 2
    JP DOC_PUT_2X2
DMS_3:
    CP 3
    JR NZ, DMS_4
    LD A, 0xC8              ; Gold 3
    JP DOC_PUT_2X2
DMS_4:
    LD A, 0xFC              ; Emerald Crystal
    JP DOC_PUT_2X2

; --- Mode 7: 2048 Classic Number Tile Renderer (0xC4..0xEF, 11 ranks x 2x2) ---
DOC_M_MERGE:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, M_GRID
    ADD HL, DE
    LD A, (HL)              ; 0=empty, 1..11 = 2..2048
    OR A
    JP Z, DOC_PUT_EMPTY
    DEC A                   ; 0..10
    ADD A, A
    ADD A, A                ; * 4
    ADD A, 0xC4             ; base tile 0xC4..0xEC
    JP DOC_PUT_2X2
