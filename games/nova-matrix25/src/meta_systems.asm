; ============================================================================
; NOVA: MATRIX 25 — Achievements (16 Medals) & 12-Char Base32 Password System
;   RAM Usage (0xC620..0xC65F):
;     ACH_FLAGS     (2B): 16-bit unlocked medal bitmask (Bit 0..15)
;     ACH_NEW_FLAG  (1B): 1 if a new medal was unlocked on the latest clear
;     ACH_HINT_USED (1B): 1 if hint was used on current stage
;     ACH_STREAK    (1B): Consecutive no-hint stage clears
;     MEDAL_PAGE    (1B): 0 = Medals 1..8, 1 = Medals 9..16
;     PW_BUF       (12B): 12 Base32 symbol indices (0..31)
;     PW_WORK      (12B): Scratch buffer for scramble/decode
;     PW_CUR        (1B): Cursor position 0..11 on password screen
;     PW_STATUS     (1B): 0=ready, 1=loaded OK, 2=invalid password
; ============================================================================

ACH_FLAGS     EQU 0xC620    ; 2 bytes (LO = bits 0..7, HI = bits 8..15)
ACH_NEW_FLAG  EQU 0xC622
ACH_HINT_USED EQU 0xC623
ACH_STREAK    EQU 0xC624
MEDAL_PAGE    EQU 0xC625
PW_CUR        EQU 0xC626
PW_STATUS     EQU 0xC627
PW_BUF        EQU 0xC630    ; 12 bytes (0..31)
PW_WORK       EQU 0xC640    ; 12 bytes (0..31)

; 32-character Base32 alphabet (omits ambiguous 0, 1, I, L, O)
PW_ALPHABET:
    DB "23456789ABCDEFGHJKMNPQRSTUVWXYZ+"

; ============================================================================
; ACHIEVEMENT ENGINE (Event-driven hook called from TRIGGER_STAGE_WIN)
; ============================================================================
CHECK_ACHIEVEMENTS:
    XOR A
    LD (ACH_NEW_FLAG), A

    ; Update no-hint streak
    LD A, (ACH_HINT_USED)
    OR A
    JR Z, CA_STREAK_INC
    XOR A
    LD (ACH_STREAK), A
    JR CA_BIT0
CA_STREAK_INC:
    LD A, (ACH_STREAK)
    CP 255
    JR Z, CA_BIT0
    INC A
    LD (ACH_STREAK), A

CA_BIT0:
    ; Bit 0: FIRST CLEAR (always true on stage win)
    LD A, 0
    CALL ACH_UNLOCK_BIT

    ; Bit 1: 1-STROKE 10+ clears
    LD A, (CLR_CNT_TBL + 0)
    CP 10
    JR C, CA_BIT2
    LD A, 1
    CALL ACH_UNLOCK_BIT
CA_BIT2:
    ; Bit 2: 1-STROKE ALL 86 clears
    LD A, (CLR_CNT_TBL + 0)
    CP NUM_STAGES
    JR C, CA_BIT3
    LD A, 2
    CALL ACH_UNLOCK_BIT
CA_BIT3:
    ; Bit 3: RUNE LINK 10+ clears
    LD A, (CLR_CNT_TBL + 1)
    CP 10
    JR C, CA_BIT4
    LD A, 3
    CALL ACH_UNLOCK_BIT
CA_BIT4:
    ; Bit 4: CIRCUIT 10+ clears
    LD A, (CLR_CNT_TBL + 2)
    CP 10
    JR C, CA_BIT5
    LD A, 4
    CALL ACH_UNLOCK_BIT
CA_BIT5:
    ; Bit 5: TOGGLE 10+ clears
    LD A, (CLR_CNT_TBL + 3)
    CP 10
    JR C, CA_BIT6
    LD A, 5
    CALL ACH_UNLOCK_BIT
CA_BIT6:
    ; Bit 6: ICE SLIDE 10+ clears
    LD A, (CLR_CNT_TBL + 4)
    CP 10
    JR C, CA_BIT7
    LD A, 6
    CALL ACH_UNLOCK_BIT
CA_BIT7:
    ; Bit 7: 2D RUBIK 10+ clears
    LD A, (CLR_CNT_TBL + 5)
    CP 10
    JR C, CA_BIT8
    LD A, 7
    CALL ACH_UNLOCK_BIT
CA_BIT8:
    ; Bit 8: SAME RUNE 10+ clears
    LD A, (CLR_CNT_TBL + 6)
    CP 10
    JR C, CA_BIT9
    LD A, 8
    CALL ACH_UNLOCK_BIT
CA_BIT9:
    ; Bit 9: BIT LAB ALL 4 rules cleared
    LD A, (CLR_CNT_TBL + 7)
    CP 4
    JR C, CA_BIT10
    LD A, 9
    CALL ACH_UNLOCK_BIT
CA_BIT10:
    ; Bit 10: ALL 8 MODES (at least 1 clear in every mode 0..7)
    LD HL, CLR_CNT_TBL
    LD B, 8
CA_B10_L:
    LD A, (HL)
    OR A
    JR Z, CA_BIT11
    INC HL
    DJNZ CA_B10_L
    LD A, 10
    CALL ACH_UNLOCK_BIT
CA_BIT11:
    ; Compute total clears across all 8 modes -> HL
    CALL CALC_TOTAL_CLEARS
    LD A, H
    OR A
    JR NZ, CA_B11_YES
    LD A, L
    CP 25
    JR C, CA_BIT13
CA_B11_YES:
    LD A, 11                ; 25+ total clears
    CALL ACH_UNLOCK_BIT
    CALL CALC_TOTAL_CLEARS
    LD A, H
    OR A
    JR NZ, CA_B12_YES
    LD A, L
    CP 100
    JR C, CA_BIT13
CA_B12_YES:
    LD A, 12                ; 100+ total clears
    CALL ACH_UNLOCK_BIT
CA_BIT13:
    ; Bit 13: NO-HINT x5 streak
    LD A, (ACH_STREAK)
    CP 5
    JR C, CA_BIT14
    LD A, 13
    CALL ACH_UNLOCK_BIT
CA_BIT14:
    ; Bit 14: SWIFT SOLVE (<= 10 moves in any non-ONE-STROKE mode)
    LD A, (GAME_MODE)
    OR A
    JR Z, CA_BIT15
    LD A, (MOVE_HI)
    OR A
    JR NZ, CA_BIT15
    LD A, (MOVE_LO)
    CP 11
    JR NC, CA_BIT15
    LD A, 14
    CALL ACH_UNLOCK_BIT
CA_BIT15:
    ; Bit 15: MATRIX SAGE (12+ medals unlocked)
    CALL COUNT_UNLOCKED_MEDALS
    CP 12
    RET C
    LD A, 15
    CALL ACH_UNLOCK_BIT
    RET

; Unlock achievement bit A (0..15); sets ACH_NEW_FLAG=1 if newly unlocked
ACH_UNLOCK_BIT:
    PUSH BC
    PUSH HL
    LD HL, ACH_FLAGS
    CP 8
    JR C, AUB_LO
    SUB 8
    INC HL
AUB_LO:
    CALL BIT_MASK_A
    LD B, A
    AND (HL)
    JR NZ, AUB_DONE         ; Already unlocked
    LD A, B
    OR (HL)
    LD (HL), A
    LD A, 1
    LD (ACH_NEW_FLAG), A
AUB_DONE:
    POP HL
    POP BC
    RET

; Return unlocked medal count (0..16) in A
COUNT_UNLOCKED_MEDALS:
    PUSH BC
    PUSH DE
    PUSH HL
    LD E, 0
    LD HL, ACH_FLAGS
    LD C, 2
CUM_BYTE:
    LD A, (HL)
    INC HL
    LD B, 8
CUM_BIT:
    SRL A
    JR NC, CUM_NB
    INC E
CUM_NB:
    DJNZ CUM_BIT
    DEC C
    JR NZ, CUM_BYTE
    LD A, E
    POP HL
    POP DE
    POP BC
    RET

; Sum CLR_CNT_TBL[0..7] -> HL (0..240)
CALC_TOTAL_CLEARS:
    PUSH BC
    PUSH DE
    LD HL, 0
    LD DE, CLR_CNT_TBL
    LD B, 8
CTC_L:
    LD A, (DE)
    ADD A, L
    LD L, A
    JR NC, CTC_NC
    INC H
CTC_NC:
    INC DE
    DJNZ CTC_L
    POP DE
    POP BC
    RET

; ============================================================================
; MEDALS / ACHIEVEMENTS SCREEN (ST_MEDALS = 3)
; ============================================================================
ENTER_MEDALS_SCREEN:
    XOR A
    LD (MEDAL_PAGE), A
    LD A, ST_MEDALS
    LD (GAME_STATE), A
    CALL DRAW_MEDALS_SCREEN
    RET

DRAW_MEDALS_SCREEN:
    CALL CLEAR_SCR_BUF
    ; Row 0 Header
    LD B, 1
    LD C, 0
    LD DE, STR_MDL_HDR
    CALL PRINT_STR
    CALL COUNT_UNLOCKED_MEDALS
    LD B, 8
    LD C, 0
    CALL PRINT_DEC2

    ; Row 1 divider
    LD HL, SCR_BUF + 32
    LD B, 32
DMS_DIV:
    LD (HL), 0x02
    INC HL
    DJNZ DMS_DIV

    CALL DRAW_NOVA_SANCTUM

    ; Row 6: Page indicator
    LD B, 2
    LD C, 6
    LD DE, STR_MDL_PG1
    LD A, (MEDAL_PAGE)
    OR A
    JR Z, DMS_PGP
    LD DE, STR_MDL_PG2
DMS_PGP:
    CALL PRINT_STR

    ; Rows 8..15: 8 medals for active page
    LD A, (MEDAL_PAGE)
    OR A
    LD C, 0
    JR Z, DMS_ST0
    LD C, 8
DMS_ST0:
    LD B, 8                 ; 8 items
DMS_ROW_L:
    PUSH BC                 ; B = remaining, C = medal index 0..15
    ; Screen row = 8 + (8 - B) = 16 - B
    LD A, 16
    SUB B
    LD D, A                 ; D = screen row (8..15)

    ; Check if medal C is unlocked -> Carry=1 if unlocked
    LD A, C
    LD HL, ACH_FLAGS
    CP 8
    JR C, DMS_CHK_LO
    SUB 8
    INC HL
DMS_CHK_LO:
    CALL BIT_MASK_A
    AND (HL)
    PUSH AF                 ; Save Z flag (NZ = unlocked)

    ; Print status icon at (1, D)
    PUSH BC
    LD B, 1
    LD C, D
    CALL CALC_SCR_ADDR
    POP BC
    POP AF
    JR Z, DMS_LOCKED
    LD (HL), 0x0E           ; Emerald checkmark
    JR DMS_NAME
DMS_LOCKED:
    LD (HL), '-'

DMS_NAME:
    ; Print medal string from ACH_STR_TBL[C] at (3, D)
    LD A, C
    ADD A, A
    LD E, A
    LD A, D
    LD (TMP_R), A           ; Save screen row
    LD D, 0
    LD HL, ACH_STR_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 3
    LD A, (TMP_R)
    LD C, A
    CALL PRINT_STR

    POP BC
    INC C
    DJNZ DMS_ROW_L

    ; Row 17: Total clears summary
    LD B, 4
    LD C, 17
    LD DE, STR_MDL_TOT
    CALL PRINT_STR
    CALL CALC_TOTAL_CLEARS
    LD B, 18
    LD C, 17
    CALL PRINT_DEC3

    ; Row 20 & 22: Controls
    LD B, 2
    LD C, 20
    LD DE, STR_MDL_CTRL1
    CALL PRINT_STR
    LD B, 2
    LD C, 22
    LD DE, STR_MDL_CTRL2
    CALL PRINT_STR

    LD A, 1
    LD (SCR_DIRTY), A
    RET

UPDATE_MEDALS:
    LD A, (FRAME_CNT)
    AND 7
    JR NZ, UM_INP
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A
UM_INP:
    ; ESC or X -> back to Title
    LD A, E
    AND 0xC0
    JR Z, UM_PASS
    LD A, 2
    CALL PLAY_SFX
    CALL ENTER_TITLE
    RET
UM_PASS:
    ; R -> jump straight to Password screen
    BIT 1, E
    JR Z, UM_PG
    LD A, 1
    CALL PLAY_SFX
    JP ENTER_PASS_SCREEN
UM_PG:
    ; Q/E or LEFT/RIGHT -> toggle page 0/1
    LD A, E
    AND 0x18
    JR NZ, UM_FLIP
    LD A, D
    CP 2
    JR Z, UM_FLIP
    CP 4
    JR Z, UM_FLIP
    RET
UM_FLIP:
    LD A, (MEDAL_PAGE)
    XOR 1
    LD (MEDAL_PAGE), A
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_MEDALS_SCREEN
    RET

; ============================================================================
; 12-CHAR BASE32 PASSWORD ENGINE (60-bit: 56-bit state + 4-bit checksum + XOR)
;   Symbol layout before scramble (each 5-bit, 0..31):
;     W[0]  = CLR[0] & 0x1F               (Mode 0 low 5b)
;     W[1]  = (CLR[0]>>5) | (CLR[7]<<2)   (Mode 0 hi 2b + Mode 7 3b)
;     W[2]  = CLR[1] & 0x1F               (Mode 1: 0..30)
;     W[3]  = CLR[2] & 0x1F               (Mode 2: 0..30)
;     W[4]  = CLR[3] & 0x1F               (Mode 3: 0..20)
;     W[5]  = CLR[4] & 0x1F               (Mode 4: 0..20)
;     W[6]  = CLR[5] & 0x1F               (Mode 5: 0..20)
;     W[7]  = CLR[6] & 0x1F               (Mode 6: 0..20)
;     W[8]  = ACH_LO & 0x1F               (Medals 0..4)
;     W[9]  = (ACH_LO>>5) | ((ACH_HI&3)<<3) (Medals 5..9)
;     W[10] = (ACH_HI>>2) & 0x1F          (Medals 10..14)
;     W[11] = ((ACH_HI>>7)&1) | (CHK<<1)  (Medal 15 + 4-bit Checksum!)
; ============================================================================

; Compute 4-bit checksum over PW_WORK[0..10] + (PW_WORK[11] & 1) -> A (0..15)
PW_CALC_CHECKSUM:
    LD HL, PW_WORK
    LD B, 11
    LD C, 5                 ; Initial seed = 5 (so all-zero state != 0)
    LD D, 1                 ; Position weight 1..11
PCC_L:
    ; C = (C * 3 + (HL) + D) & 0x0F
    LD A, C
    ADD A, A
    ADD A, C
    ADD A, (HL)
    ADD A, D
    AND 0x0F
    LD C, A
    INC HL
    INC D
    DJNZ PCC_L
    ; Mix in bit 0 of PW_WORK[11]
    LD A, (HL)
    AND 1
    ADD A, C
    AND 0x0F
    RET

; XOR-scramble (or unscramble) PW_WORK[0..10] using 4-bit key in A -> writes to DE (12B)
PW_SCRAMBLE_TO_DE:
    LD C, A                 ; C = 4-bit key (0..15)
    LD HL, PW_WORK
    LD B, 11
    LD A, 7                 ; Running offset: 7, 12, 17, 22, ...
    LD (TMP_VAL), A
PST_L:
    LD A, (TMP_VAL)
    ADD A, C
    AND 0x1F
    XOR (HL)
    LD (DE), A
    LD A, (TMP_VAL)
    ADD A, 5
    LD (TMP_VAL), A
    INC HL
    INC DE
    DJNZ PST_L
    ; Copy symbol 11 (contains key + bit15) unmodified
    LD A, (HL)
    LD (DE), A
    RET

; Encode current RAM state -> PW_BUF[0..11]
PW_ENCODE_CURRENT:
    ; W[0] = CLR[0] & 0x1F
    LD A, (CLR_CNT_TBL + 0)
    AND 0x1F
    LD (PW_WORK + 0), A
    ; W[1] = (CLR[0] >> 5) | ((CLR[7] & 7) << 2)
    LD A, (CLR_CNT_TBL + 0)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    AND 0x03
    LD B, A
    LD A, (CLR_CNT_TBL + 7)
    AND 0x07
    ADD A, A
    ADD A, A
    OR B
    LD (PW_WORK + 1), A
    ; W[2..7] = CLR[1..6]
    LD HL, CLR_CNT_TBL + 1
    LD DE, PW_WORK + 2
    LD B, 6
PEC_CL:
    LD A, (HL)
    AND 0x1F
    LD (DE), A
    INC HL
    INC DE
    DJNZ PEC_CL

    ; W[8] = ACH_LO & 0x1F
    LD A, (ACH_FLAGS + 0)
    AND 0x1F
    LD (PW_WORK + 8), A
    ; W[9] = (ACH_LO >> 5) | ((ACH_HI & 3) << 3)
    LD A, (ACH_FLAGS + 0)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    AND 0x07
    LD B, A
    LD A, (ACH_FLAGS + 1)
    AND 0x03
    ADD A, A
    ADD A, A
    ADD A, A
    OR B
    LD (PW_WORK + 9), A
    ; W[10] = (ACH_HI >> 2) & 0x1F
    LD A, (ACH_FLAGS + 1)
    SRL A
    SRL A
    AND 0x1F
    LD (PW_WORK + 10), A
    ; W[11] bit 0 = (ACH_HI >> 7) & 1
    LD A, (ACH_FLAGS + 1)
    RLCA
    AND 1
    LD (PW_WORK + 11), A

    ; Compute 4-bit checksum and pack into W[11] bits 1..4
    CALL PW_CALC_CHECKSUM   ; A = chk (0..15)
    LD C, A
    ADD A, A
    LD HL, PW_WORK + 11
    OR (HL)
    LD (HL), A

    ; Scramble PW_WORK -> PW_BUF using key C
    LD A, C
    LD DE, PW_BUF
    CALL PW_SCRAMBLE_TO_DE
    RET

; Decode & validate PW_BUF[0..11]; returns Carry=0 on success, Carry=1 on invalid
PW_DECODE_AND_APPLY:
    ; Copy PW_BUF -> PW_WORK first, then unscramble in-place into PW_WORK
    LD HL, PW_BUF
    LD DE, PW_WORK
    LD BC, 12
    LDIR

    LD A, (PW_WORK + 11)
    SRL A
    AND 0x0F                ; A = embedded checksum/key (0..15)
    LD (TMP_CONN), A        ; Save expected key
    LD DE, PW_WORK
    CALL PW_SCRAMBLE_TO_DE  ; XOR is self-inverse!

    ; Verify checksum
    CALL PW_CALC_CHECKSUM
    LD B, A
    LD A, (TMP_CONN)
    CP B
    JP NZ, PDA_FAIL

    ; Range-validate mode clear counts before modifying RAM!
    ; M0 = W[0] | ((W[1] & 3) << 5) <= 86
    LD A, (PW_WORK + 1)
    AND 0x03
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (PW_WORK + 0)
    OR B
    CP NUM_STAGES + 1
    JP NC, PDA_FAIL
    LD (TMP_R), A           ; Save M0

    ; M7 = (W[1] >> 2) & 7 <= 4
    LD A, (PW_WORK + 1)
    SRL A
    SRL A
    AND 0x07
    CP 5
    JP NC, PDA_FAIL
    LD (TMP_C), A           ; Save M7

    ; M1..M2 <= 30, M3..M6 <= 20
    LD A, (PW_WORK + 2)
    CP 31
    JP NC, PDA_FAIL
    LD A, (PW_WORK + 3)
    CP 31
    JP NC, PDA_FAIL
    LD HL, PW_WORK + 4
    LD B, 4
PDA_RCHK:
    LD A, (HL)
    CP 21
    JP NC, PDA_FAIL
    INC HL
    DJNZ PDA_RCHK

    ; === VALID PASSWORD! Apply state to RAM ===
    ; Clear existing clear bitmaps & counts
    LD HL, CLEARED_BMP
    LD DE, CLEARED_BMP + 1
    LD BC, 10
    LD (HL), 0
    LDIR
    LD HL, LK_CLR_BMP
    LD DE, LK_CLR_BMP + 1
    LD BC, 7
    LD (HL), 0
    LDIR
    LD HL, NEW_CLR_BMP
    LD DE, NEW_CLR_BMP + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, CLR_CNT_TBL
    LD DE, CLR_CNT_TBL + 1
    LD BC, 7
    LD (HL), 0
    LDIR

    ; Apply per-mode clear counts (mark stages 0..cnt-1 cleared & set ST_IDX_OS)
    LD A, (TMP_R)
    LD B, 0
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 2)
    LD B, 1
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 3)
    LD B, 2
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 4)
    LD B, 3
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 5)
    LD B, 4
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 6)
    LD B, 5
    CALL PW_APPLY_MODE_CLR
    LD A, (PW_WORK + 7)
    LD B, 6
    CALL PW_APPLY_MODE_CLR
    LD A, (TMP_C)
    LD B, 7
    CALL PW_APPLY_MODE_CLR

    ; Reconstruct ACH_FLAGS (16-bit)
    ; ACH_LO = W[8] | ((W[9] & 7) << 5)
    LD A, (PW_WORK + 9)
    AND 0x07
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (PW_WORK + 8)
    OR B
    LD (ACH_FLAGS + 0), A

    ; ACH_HI = ((W[9] >> 3) & 3) | ((W[10] & 0x1F) << 2) | ((W[11] & 1) << 7)
    LD A, (PW_WORK + 9)
    SRL A
    SRL A
    SRL A
    AND 0x03
    LD B, A
    LD A, (PW_WORK + 10)
    ADD A, A
    ADD A, A
    OR B
    LD B, A
    LD A, (PW_WORK + 11)
    AND 1
    JR Z, PDA_NO15
    SET 7, B
PDA_NO15:
    LD A, B
    LD (ACH_FLAGS + 1), A

    OR A                    ; Clear carry = SUCCESS
    RET

PDA_FAIL:
    SCF                     ; Set carry = INVALID
    RET

; Helper: for mode B (0..7), mark stages 0..A-1 cleared and set ST_IDX_OS[B]
PW_APPLY_MODE_CLR:
    PUSH AF
    LD A, B
    LD (GAME_MODE), A
    POP AF
    OR A
    JR Z, PAMC_SET0
    LD C, A                 ; C = count to mark
    XOR A                   ; stage 0..C-1
PAMC_L:
    PUSH AF
    PUSH BC
    CALL MARK_STAGE_CLEARED
    POP BC
    POP AF
    INC A
    CP C
    JR C, PAMC_L
    ; Set saved stage index to min(C, max-1)
    PUSH BC
    CALL GET_MAX_STAGES
    DEC A
    POP BC
    CP C
    JR C, PAMC_STORE
    LD A, C
    JR PAMC_STORE
PAMC_SET0:
    XOR A
PAMC_STORE:
    LD E, B
    LD D, 0
    LD HL, ST_IDX_OS
    ADD HL, DE
    LD (HL), A
    RET

; ============================================================================
; PASSWORD SCREEN (ST_PASS = 4)
; ============================================================================
ENTER_PASS_SCREEN:
    CALL PW_ENCODE_CURRENT
    XOR A
    LD (PW_CUR), A
    LD (PW_STATUS), A
    LD A, ST_PASS
    LD (GAME_STATE), A
    CALL DRAW_PASS_SCREEN
    RET

DRAW_PASS_SCREEN:
    CALL CLEAR_SCR_BUF
    ; Row 0 Header
    LD B, 1
    LD C, 0
    LD DE, STR_PW_HDR
    CALL PRINT_STR

    ; Row 1 divider
    LD HL, SCR_BUF + 32
    LD B, 32
DPS_DIV:
    LD (HL), 0x02
    INC HL
    DJNZ DPS_DIV

    CALL DRAW_NOVA_SANCTUM

    LD B, 4
    LD C, 7
    LD DE, STR_PW_SUB
    CALL PRINT_STR

    ; Row 10: Print 12 Base32 chars as XXXX-XXXX-XXXX at cols 9..22
    LD B, 0                 ; idx 0..11
DPS_CH_L:
    PUSH BC
    LD A, B
    CALL PW_IDX_TO_COL      ; A = screen col
    LD B, A
    LD C, 10
    CALL CALC_SCR_ADDR      ; HL -> screen pos
    POP BC
    PUSH BC
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, PW_BUF
    ADD HL, DE
    LD E, (HL)              ; symbol 0..31
    LD HL, PW_ALPHABET
    ADD HL, DE
    LD A, (HL)
    POP HL
    LD (HL), A
    POP BC
    INC B
    LD A, B
    CP 12
    JR C, DPS_CH_L

    ; Hyphens at cols 13 and 18 on row 10
    LD A, '-'
    LD (SCR_BUF + (10 * 32) + 13), A
    LD (SCR_BUF + (10 * 32) + 18), A

    ; Row 11: Gold cursor marker under active PW_CUR
    LD A, (PW_CUR)
    CALL PW_IDX_TO_COL
    LD B, A
    LD C, 11
    CALL CALC_SCR_ADDR
    LD (HL), 0x0C           ; Gold diamond pointer

    ; Row 14: Status message
    LD A, (PW_STATUS)
    OR A
    LD DE, STR_PW_ST0
    JR Z, DPS_STP
    CP 1
    LD DE, STR_PW_ST1
    JR Z, DPS_STP
    LD DE, STR_PW_ST2
DPS_STP:
    LD B, 2
    LD C, 14
    CALL PRINT_STR

    ; Row 17: Live progress summary (CLEARS:XXX  MEDALS:XX/16)
    LD B, 3
    LD C, 17
    LD DE, STR_PW_SUM
    CALL PRINT_STR
    CALL CALC_TOTAL_CLEARS
    LD B, 10
    LD C, 17
    CALL PRINT_DEC3
    CALL COUNT_UNLOCKED_MEDALS
    LD B, 21
    LD C, 17
    CALL PRINT_DEC2

    ; Rows 20 & 22: Controls
    LD B, 2
    LD C, 20
    LD DE, STR_PW_CTRL1
    CALL PRINT_STR
    LD B, 2
    LD C, 22
    LD DE, STR_PW_CTRL2
    CALL PRINT_STR

    LD A, 1
    LD (SCR_DIRTY), A
    RET

; Convert PW index A (0..11) -> screen column (9..12, 14..17, 19..22)
PW_IDX_TO_COL:
    LD C, A
    ADD A, 9
    LD B, A
    LD A, C
    CP 4
    JR C, PITC_R
    INC B
    CP 8
    JR C, PITC_R
    INC B
PITC_R:
    LD A, B
    RET

UPDATE_PASSWORD:
    LD A, (FRAME_CNT)
    AND 7
    JR NZ, UPW_INP
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A
UPW_INP:
    ; ESC -> back to Title
    BIT 7, E
    JR Z, UPW_REGEN
    LD A, 2
    CALL PLAY_SFX
    CALL ENTER_TITLE
    RET
UPW_REGEN:
    ; R -> regenerate from current RAM state
    BIT 1, E
    JR Z, UPW_LOAD
    CALL PW_ENCODE_CURRENT
    XOR A
    LD (PW_STATUS), A
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_PASS_SCREEN
    RET
UPW_LOAD:
    ; Z/SPACE -> decode & apply password!
    BIT 0, E
    JR Z, UPW_DIR
    CALL PW_DECODE_AND_APPLY
    JR C, UPW_BAD
    LD A, 1
    LD (PW_STATUS), A
    LD A, 5                 ; Victory chime!
    CALL PLAY_SFX
    CALL DRAW_PASS_SCREEN
    RET
UPW_BAD:
    LD A, 2
    LD (PW_STATUS), A
    LD A, 4                 ; Buzz!
    CALL PLAY_SFX
    CALL DRAW_PASS_SCREEN
    RET
UPW_DIR:
    LD A, D
    OR A
    RET Z
    CP 4                    ; LEFT
    JR Z, UPW_LEFT
    CP 2                    ; RIGHT
    JR Z, UPW_RIGHT
    CP 1                    ; UP (next char)
    JR Z, UPW_UP
    CP 3                    ; DOWN (prev char)
    JR Z, UPW_DOWN
    RET

UPW_LEFT:
    LD A, (PW_CUR)
    OR A
    JR NZ, UPW_LD
    LD A, 12
UPW_LD:
    DEC A
    LD (PW_CUR), A
    JR UPW_TICK
UPW_RIGHT:
    LD A, (PW_CUR)
    INC A
    CP 12
    JR C, UPW_RS
    XOR A
UPW_RS:
    LD (PW_CUR), A
    JR UPW_TICK
UPW_UP:
    LD A, (PW_CUR)
    LD E, A
    LD D, 0
    LD HL, PW_BUF
    ADD HL, DE
    LD A, (HL)
    INC A
    AND 0x1F
    LD (HL), A
    XOR A
    LD (PW_STATUS), A
    JR UPW_TICK
UPW_DOWN:
    LD A, (PW_CUR)
    LD E, A
    LD D, 0
    LD HL, PW_BUF
    ADD HL, DE
    LD A, (HL)
    DEC A
    AND 0x1F
    LD (HL), A
    XOR A
    LD (PW_STATUS), A
UPW_TICK:
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_PASS_SCREEN
    RET

; ============================================================================
; MEDAL & PASSWORD STRINGS
; ============================================================================
STR_MDL_HDR:   DB "MEDALS   /16   NOVA:MATRIX 25", 0
STR_MDL_PG1:   DB "PAGE 1/2   (Q/E OR L/R:PAGE)", 0
STR_MDL_PG2:   DB "PAGE 2/2   (Q/E OR L/R:PAGE)", 0
STR_MDL_TOT:   DB "TOTAL CLEARS:    /230", 0
STR_MDL_CTRL1: DB "Q/E:SWITCH PAGE  R:PASSWORD", 0
STR_MDL_CTRL2: DB "ESC OR X: RETURN TO TITLE  ", 0

STR_ACH_00:    DB "01 FIRST STEP  CLEAR 1 STG ", 0
STR_ACH_01:    DB "02 1-STROKE 10 CLEAR 10 M1 ", 0
STR_ACH_02:    DB "03 PATH LEGEND ALL 86 M1!  ", 0
STR_ACH_03:    DB "04 LINK ADEPT  CLEAR 10 M2 ", 0
STR_ACH_04:    DB "05 CIRCUIT PRO CLEAR 10 M3 ", 0
STR_ACH_05:    DB "06 LIGHTS OUT  CLEAR 10 M4 ", 0
STR_ACH_06:    DB "07 ICE RUNNER  CLEAR 10 M5 ", 0
STR_ACH_07:    DB "08 RUBIK SAGE  CLEAR 10 M6 ", 0
STR_ACH_08:    DB "09 RUNE BREAKER CLEAR 10 M7", 0
STR_ACH_09:    DB "10 2048 MASTER ALL 4 M8!   ", 0
STR_ACH_10:    DB "11 ALL 8 MODES 1+ IN ALL 8 ", 0
STR_ACH_11:    DB "12 25 CLEARS   TOTAL 25 STG", 0
STR_ACH_12:    DB "13 CENTURION   TOTAL 100!  ", 0
STR_ACH_13:    DB "14 PURE MIND   5X NO-HINT  ", 0
STR_ACH_14:    DB "15 SWIFT SOLVE <=10 MOVES! ", 0
STR_ACH_15:    DB "16 MATRIX SAGE 12+ MEDALS! ", 0

ACH_STR_TBL:
    DW STR_ACH_00, STR_ACH_01, STR_ACH_02, STR_ACH_03
    DW STR_ACH_04, STR_ACH_05, STR_ACH_06, STR_ACH_07
    DW STR_ACH_08, STR_ACH_09, STR_ACH_10, STR_ACH_11
    DW STR_ACH_12, STR_ACH_13, STR_ACH_14, STR_ACH_15

STR_PW_HDR:    DB "PASSWORD  NOVA: MATRIX 25", 0
STR_PW_SUB:    DB "12-CHAR BASE32 SAVE CODE", 0
STR_PW_ST0:    DB "EDIT CODE & PRESS Z TO LOAD", 0
STR_PW_ST1:    DB "RESTORED! PROGRESS LOADED! ", 0
STR_PW_ST2:    DB "INVALID CODE! CHECK CHARS! ", 0
STR_PW_SUM:    DB "CLEARS:    MEDALS:  /16", 0
STR_PW_CTRL1:  DB "L/R:POS  U/D:CHAR  Z:LOAD  ", 0
STR_PW_CTRL2:  DB "R:REGEN CURRENT  ESC:TITLE ", 0
STR_MSG_MEDAL: DB "NEW MEDAL UNLOCKED! Z/SPC", 0
