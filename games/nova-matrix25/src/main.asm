; ============================================================================
; NOVA: HITOFUDE 8-IN-1 — Rune Path Tactics Collection (NOVA: RUNE MATRIX Series)
;   MODE 0: ONE-STROKE   (86 Canonical 5x5 Hamiltonian Stages from 5x5HITOFUDE.jpg)
;   MODE 1: RUNE LINK    (30 5x5 Full-Coverage Pair-Connection / Numberlink Stages)
;   MODE 2: RUNE CIRCUIT (30 5x5 Spanning-Tree Pipe-Rotation / NetWalk Stages)
;   MODE 3: RUNE TOGGLE  (20 5x5 Lights Out Stages)
;   MODE 4: ICE SLIDE    (20 5x5 Ice Floor Slide Stages)
;   MODE 5: 2D RUBIK     (20 5x5 Row/Col Loop Shift Stages)
;   MODE 6: SAME RUNE    (20 5x5 SameGame Connected Elimination Boards)
;   MODE 7: RUNE MERGE   (Procedural 5x5 2048-Style 1->9 Rune Merge)
; Target: MSX1 (TMS9918A SCREEN 2, Z80A, PSG AY-3-8910), 32KB Flat ROM, C-BIOS safe
; ============================================================================

; --- MSX1 BIOS Entry Points ---
ENASLT      EQU 0x0024
WRTVDP      EQU 0x0047
WRTVRM      EQU 0x004D
FILVRM      EQU 0x0056
LDIRVM      EQU 0x005C
CHGMOD      EQU 0x005F
GICINI      EQU 0x0090
WRTPSG      EQU 0x0093
GTSTCK      EQU 0x00D5
GTTRIG      EQU 0x00D8
RSLREG      EQU 0x0138
SNSMAT      EQU 0x0141

; --- MSX1 System Variables ---
EXPTBL      EQU 0xFCC1
SLTTBL      EQU 0xFCC5
JIFFY       EQU 0xFC9E
CLIKSW      EQU 0xF3DB

; --- VRAM Addresses (SCREEN 2) ---
VRAM_PAT0   EQU 0x0000
VRAM_PAT1   EQU 0x0800
VRAM_PAT2   EQU 0x1000
VRAM_NAME   EQU 0x1800
VRAM_SAT    EQU 0x1B00
VRAM_COL0   EQU 0x2000
VRAM_COL1   EQU 0x2800
VRAM_COL2   EQU 0x3000
VRAM_SPAT   EQU 0x3800

; --- Game States & Modes ---
ST_TITLE    EQU 0
ST_PLAY     EQU 1
ST_CLEAR    EQU 2
ST_MEDALS   EQU 3
ST_PASS     EQU 4

MODE_OS     EQU 0           ; ONE-STROKE (86 stages)
MODE_LINK   EQU 1           ; RUNE LINK (30 stages)
MODE_CIRC   EQU 2           ; RUNE CIRCUIT (30 stages)
MODE_TOG    EQU 3           ; RUNE TOGGLE (20 stages)
MODE_ICE    EQU 4           ; ICE SLIDE (20 stages)
MODE_RUB    EQU 5           ; 2D RUBIK (20 stages)
MODE_SAME   EQU 6           ; SAME RUNE (20 stages)
MODE_MERGE  EQU 7           ; RUNE MERGE (procedural)

; --- Sprite Pattern Indices (16x16 mode = slot * 4) ---
SPR_HEAD        EQU 0
SPR_NEXT        EQU 4
SPR_HINT        EQU 8
SPR_NOVA_G_IDLE EQU 12
SPR_NOVA_C_IDLE EQU 16
SPR_NOVA_G_WINK EQU 20
SPR_NOVA_C_WINK EQU 24
SPR_NOVA_G_JOY  EQU 28
SPR_NOVA_C_JOY  EQU 32

; --- RAM Variables (0xC000..0xC6FF) ---
GAME_STATE  EQU 0xC000
CUR_STAGE   EQU 0xC001      ; Active mode's stage index
NUM_CP      EQU 0xC002      ; OS: 3..9
START_DIR   EQU 0xC003
GOAL_DIR    EQU 0xC004
PATH_LEN    EQU 0xC005      ; OS: 1..25 | LINK: filled 0..25 | CIRC: powered 1..25
NEXT_CP     EQU 0xC006      ; OS: 2..NUM_CP+1
CLEARED_CNT EQU 0xC007      ; OS cleared count
SCR_DIRTY   EQU 0xC008
FRAME_CNT   EQU 0xC009
PREV_DIR    EQU 0xC00A
DIR_HOLD    EQU 0xC00B
PREV_KEYS   EQU 0xC00C      ; b0=SPC/Z, b1=R, b2=H, b3=Q, b4=E, b5=M, b6=X/U, b7=ESC
HINT_CELL   EQU 0xC00D
HINT_TIMER  EQU 0xC00E
BGM_MUTED   EQU 0xC00F
BGM_POS     EQU 0xC010
BGM_TICK    EQU 0xC011
SFX_ID      EQU 0xC012
SFX_TICK    EQU 0xC013
MSG_ID      EQU 0xC014
MSG_TIMER   EQU 0xC015
MOVE_LO     EQU 0xC016
MOVE_HI     EQU 0xC017
TMP_CELL    EQU 0xC018
TMP_CONN    EQU 0xC019
TMP_R       EQU 0xC01A
TMP_C       EQU 0xC01B
TMP_VAL     EQU 0xC01C
TITLE_CUR   EQU 0xC01D      ; 0=ONE-STROKE, 1=RUNE LINK, 2=RUNE CIRCUIT
CHEER_TMR   EQU 0xC01E
GAME_MODE   EQU 0xC01F      ; Active mode 0/1/2

; Per-mode saved stage indices (8 bytes: 0xC0E0..0xC0E7) & cleared counts (8 bytes: 0xC0E8..0xC0EF)
ST_IDX_OS   EQU 0xC0E0
CLR_CNT_TBL EQU 0xC0E8
RNG_SEED    EQU 0xC0F8      ; 2-byte LFSR seed
NEW_CLR_BMP EQU 0xC600      ; 32 bytes cleared bitmaps for Modes 3..7 (4B each)

; ONE-STROKE Buffers (0xC020..0xC0DF)
CP_CELLS    EQU 0xC020      ; 9 bytes
SOL_CELLS   EQU 0xC030      ; 25 bytes
CELL_CP     EQU 0xC050      ; 25 bytes
CELL_VIS    EQU 0xC070      ; 25 bytes
PATH_STACK  EQU 0xC090      ; 25 bytes
CLEARED_BMP EQU 0xC0B0      ; 11 bytes (OS 86 bits)
SAT_BUF     EQU 0xC0C0      ; 24 bytes

; RUNE LINK & RUNE CIRCUIT Mode Buffers (0xC100..0xC1FF & 0xC500..0xC5FF)
LK_NUM_PAIRS  EQU 0xC100    ; 4..5
LK_CUR_CELL   EQU 0xC101    ; 0..24
LK_ACT_PAIR   EQU 0xC102    ; 0=free cursor, 1..5=drawing pair k
LK_DONE_CNT   EQU 0xC103    ; 0..5 completed pairs
LK_EP_A       EQU 0xC104    ; 5 bytes
LK_EP_B       EQU 0xC109    ; 5 bytes
LK_PAIR_DONE  EQU 0xC10E    ; 5 bytes (0/1)
LK_PAIR_LEN   EQU 0xC113    ; 5 bytes (0..25)
LK_CELL_EP    EQU 0xC120    ; 25 bytes (0 or 1..5)
LK_CELL_OWN   EQU 0xC140    ; 25 bytes (0 or 1..5)
LK_CELL_CONN  EQU 0xC160    ; 25 bytes (4-bit conn mask)
LK_CLR_BMP    EQU 0xC180    ; 4 bytes (30 stages)
CC_CLR_BMP    EQU 0xC184    ; 4 bytes (30 stages)

; RUNE CIRCUIT Buffers (shared non-overlapping area 0xC500..0xC5FF)
LK_STACKS     EQU 0xC500    ; 5 * 25 = 125 bytes (0xC500..0xC57C)
CC_SRC_CELL   EQU 0xC580
CC_CUR_CELL   EQU 0xC581
CC_BFS_HEAD   EQU 0xC582
CC_BFS_TAIL   EQU 0xC583
CC_PIPE       EQU 0xC590    ; 25 bytes (4-bit pipe mask)
CC_PWR        EQU 0xC5B0    ; 25 bytes (0/1 powered)
CC_BFS_Q      EQU 0xC5D0    ; 25 bytes (BFS queue)

SCR_BUF       EQU 0xC200    ; 768 bytes (0xC200..0xC4FF)

; ============================================================================
; ROM Header (0x4000)
; ============================================================================
    ORG 0x4000

    DB "AB"
    DW ENTRY
    DW 0, 0, 0, 0, 0, 0

; ============================================================================
; Entry Point & Initialization
; ============================================================================
ENTRY:
    DI
    CALL MAP_ROM_PAGE2
    XOR A
    LD (CLIKSW), A
    EI

    ; Clear RAM 0xC000..0xC1FF & 0xC500..0xC6FF
    LD HL, 0xC000
    LD DE, 0xC001
    LD BC, 0x01FF
    LD (HL), 0
    LDIR
    LD HL, 0xC500
    LD DE, 0xC501
    LD BC, 0x01FF
    LD (HL), 0
    LDIR
    LD HL, 0xACE1
    LD (RNG_SEED), HL

    LD A, 0xFF
    LD (HINT_CELL), A

    CALL GICINI
    LD A, 2
    CALL CHGMOD

    LD B, 0xE2              ; 16KB, Display ON, VBlank INT ON, 16x16 sprites
    LD C, 1
    CALL WRTVDP
    LD B, 0xF1              ; Pure Black Backdrop
    LD C, 7
    CALL WRTVDP

    CALL LOAD_VRAM_ASSETS

    XOR A
    LD (GAME_STATE), A
    LD (TITLE_CUR), A
    LD (GAME_MODE), A
    CALL DRAW_TITLE_SCREEN

; ============================================================================
; Main Loop (60Hz / 50Hz VBlank synced)
; ============================================================================
MAIN_LOOP:
    CALL WAIT_VBLANK
    LD HL, FRAME_CNT
    INC (HL)

    CALL UPDATE_AUDIO
    CALL READ_INPUT

    LD A, (GAME_STATE)
    CP ST_TITLE
    JR Z, ML_TITLE
    CP ST_PLAY
    JR Z, ML_PLAY
    CP ST_CLEAR
    JR Z, ML_CLEAR
    CP ST_MEDALS
    JR Z, ML_MEDALS
    CALL UPDATE_PASSWORD
    JR ML_FLUSH

ML_MEDALS:
    CALL UPDATE_MEDALS
    JR ML_FLUSH

ML_TITLE:
    CALL UPDATE_TITLE
    JR ML_FLUSH

ML_PLAY:
    ; Global ESC returns to 3-in-1 Title Screen from any mode!
    BIT 7, E
    JR Z, ML_PLAY_DISP
    LD A, 2
    CALL PLAY_SFX
    CALL ENTER_TITLE
    JR ML_FLUSH

ML_PLAY_DISP:
    CALL DISPATCH_UPDATE_PLAY
    JR ML_FLUSH

ML_CLEAR:
    BIT 7, E                ; ESC -> Title
    JR Z, ML_CLR_RUN
    LD A, 2
    CALL PLAY_SFX
    CALL ENTER_TITLE
    JR ML_FLUSH
ML_CLR_RUN:
    CALL UPDATE_CLEAR

ML_FLUSH:
    LD A, (SCR_DIRTY)
    OR A
    JR Z, ML_SPR
    CALL FLUSH_SCREEN
    XOR A
    LD (SCR_DIRTY), A
ML_SPR:
    CALL UPDATE_SPRITES
    JR MAIN_LOOP

ENTER_TITLE:
    ; Save active mode's stage index & restore Bank 1/2 checkpoint tiles
    CALL SAVE_MODE_STAGE
    CALL RESTORE_BANK12_TILES
    LD A, ST_TITLE
    LD (GAME_STATE), A
    LD A, 0xFF
    LD (HINT_CELL), A
    CALL DRAW_TITLE_SCREEN
    RET

; ============================================================================
; Map ROM Page 2 (0x8000..0xBFFF) to Page 1 Slot (C-BIOS safe)
; ============================================================================
MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND 0x03
    LD C, A
    LD B, 0
    LD HL, EXPTBL
    ADD HL, BC
    LD A, (HL)
    AND 0x80
    OR C
    LD C, A
    LD A, C
    AND 0x03
    LD E, A
    LD D, 0
    LD HL, SLTTBL
    ADD HL, DE
    LD A, (HL)
    AND 0x0C
    OR C
    LD HL, 0x8000
    CALL ENASLT
    RET

WAIT_VBLANK:
    LD A, (JIFFY)
    LD B, A
WV_LOOP:
    HALT
    LD A, (JIFFY)
    CP B
    JR Z, WV_LOOP
    RET

LOAD_VRAM_ASSETS:
    LD HL, BANK0_PATTERNS
    LD DE, VRAM_PAT0
    LD BC, 2048
    CALL LDIRVM
    LD HL, BANK0_COLORS
    LD DE, VRAM_COL0
    LD BC, 2048
    CALL LDIRVM

    LD HL, BANK12_PATTERNS
    LD DE, VRAM_PAT1
    LD BC, 2048
    CALL LDIRVM
    LD HL, BANK12_PATTERNS
    LD DE, VRAM_PAT2
    LD BC, 2048
    CALL LDIRVM

    LD HL, BANK12_COLORS
    LD DE, VRAM_COL1
    LD BC, 2048
    CALL LDIRVM
    LD HL, BANK12_COLORS
    LD DE, VRAM_COL2
    LD BC, 2048
    CALL LDIRVM

    LD HL, SPRITE_PATTERNS
    LD DE, VRAM_SPAT
    LD BC, 288
    CALL LDIRVM

    LD HL, VRAM_SAT
    LD BC, 128
    LD A, 0xD0
    CALL FILVRM
    RET

; ============================================================================
; Input Reading
; D = direction (0=none, 1=U, 2=R, 3=D, 4=L)
; E = action edges: b0=SPC/Z/TrigA, b1=R, b2=H, b3=Q, b4=E, b5=M, b6=X/U/TrigB, b7=ESC
; ============================================================================
READ_INPUT:
    XOR A
    CALL GTSTCK
    OR A
    JR NZ, RI_HAVE_STK
    LD A, 1
    CALL GTSTCK
RI_HAVE_STK:
    LD B, 0
    CP 1
    JR NZ, RI_S2
    LD B, 1
    JR RI_DIR_DONE
RI_S2:
    CP 3
    JR NZ, RI_S3
    LD B, 2
    JR RI_DIR_DONE
RI_S3:
    CP 5
    JR NZ, RI_S4
    LD B, 3
    JR RI_DIR_DONE
RI_S4:
    CP 7
    JR NZ, RI_DIR_DONE
    LD B, 4

RI_DIR_DONE:
    LD A, (PREV_DIR)
    CP B
    JR Z, RI_SAME_DIR
    LD A, B
    LD (PREV_DIR), A
    XOR A
    LD (DIR_HOLD), A
    LD D, B
    JR RI_KEYS

RI_SAME_DIR:
    LD D, 0
    LD A, B
    OR A
    JR Z, RI_KEYS
    LD A, (DIR_HOLD)
    INC A
    LD (DIR_HOLD), A
    CP 14
    JR C, RI_KEYS
    LD A, 8
    LD (DIR_HOLD), A
    LD D, B

RI_KEYS:
    PUSH DE
    LD C, 0

    ; b0: SPACE / TrigA / Z
    XOR A
    CALL GTTRIG
    OR A
    JR NZ, RI_K_SPC
    LD A, 1
    CALL GTTRIG
    OR A
    JR NZ, RI_K_SPC
    LD A, 5
    CALL SNSMAT
    BIT 7, A                ; Z
    JR NZ, RI_K_R
RI_K_SPC:
    SET 0, C

RI_K_R:
    LD A, 4                 ; Row 4: R(7), Q(6), M(2)
    CALL SNSMAT
    BIT 7, A
    JR NZ, RI_K_Q
    SET 1, C
RI_K_Q:
    BIT 6, A
    JR NZ, RI_K_M
    SET 3, C
RI_K_M:
    BIT 2, A
    JR NZ, RI_K_H
    SET 5, C

RI_K_H:
    LD A, 3                 ; Row 3: H(5), E(2)
    CALL SNSMAT
    BIT 5, A
    JR NZ, RI_K_E
    SET 2, C
RI_K_E:
    BIT 2, A
    JR NZ, RI_K_UX
    SET 4, C

RI_K_UX:
    ; b6: X / U / Joy TrigB
    LD A, 3
    CALL GTTRIG
    OR A
    JR NZ, RI_K_UX_SET
    LD A, 5
    CALL SNSMAT
    BIT 5, A                ; X
    JR Z, RI_K_UX_SET
    BIT 2, A                ; U
    JR NZ, RI_K_ESC
RI_K_UX_SET:
    SET 6, C

RI_K_ESC:
    LD A, 7                 ; Row 7: ESC(2)
    CALL SNSMAT
    BIT 2, A
    JR NZ, RI_K_DONE
    SET 7, C

RI_K_DONE:
    LD A, (PREV_KEYS)
    CPL
    AND C
    LD E, A
    LD A, C
    LD (PREV_KEYS), A

    ; Global M key: toggle BGM mute
    BIT 5, E
    JR Z, RI_RET
    LD A, (BGM_MUTED)
    XOR 1
    LD (BGM_MUTED), A
    OR A
    JR Z, RI_M_REDRAW
    CALL PSG_SILENCE_BGM
RI_M_REDRAW:
    LD A, (GAME_STATE)
    OR A
    JR Z, RI_RET
    CALL DRAW_SIDE_HUD
    LD A, 1
    LD (SCR_DIRTY), A

RI_RET:
    POP BC
    LD D, B
    RET

; ============================================================================
; Screen Buffer & Common Helpers
; ============================================================================
CLEAR_SCR_BUF:
    LD HL, SCR_BUF
    LD DE, SCR_BUF + 1
    LD BC, 767
    LD (HL), 0
    LDIR
    LD A, 1
    LD (SCR_DIRTY), A
    RET

FLUSH_SCREEN:
    LD HL, SCR_BUF
    LD DE, VRAM_NAME
    LD BC, 768
    CALL LDIRVM
    RET

CALC_SCR_ADDR:
    PUSH DE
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
    LD DE, SCR_BUF
    ADD HL, DE
    POP DE
    RET

PRINT_STR:
    PUSH HL
    PUSH BC
    CALL CALC_SCR_ADDR
PS_LOOP:
    LD A, (DE)
    OR A
    JR Z, PS_DONE
    LD (HL), A
    INC HL
    INC DE
    JR PS_LOOP
PS_DONE:
    POP BC
    POP HL
    RET

PRINT_DEC2:
    PUSH HL
    PUSH BC
    PUSH AF
    CALL CALC_SCR_ADDR
    POP AF
    LD B, '0'
PD2_TENS:
    CP 10
    JR C, PD2_ONES
    SUB 10
    INC B
    JR PD2_TENS
PD2_ONES:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    POP BC
    POP HL
    RET

PRINT_DEC3:
    PUSH HL
    PUSH DE
    PUSH BC
    EX DE, HL
    CALL CALC_SCR_ADDR
    LD B, '0'
PD3_H:
    LD A, D
    OR A
    JR NZ, PD3_HSUB
    LD A, E
    CP 100
    JR C, PD3_HDONE
PD3_HSUB:
    LD A, E
    SUB 100
    LD E, A
    LD A, D
    SBC A, 0
    LD D, A
    INC B
    JR PD3_H
PD3_HDONE:
    LD (HL), B
    INC HL
    LD A, E
    LD B, '0'
PD3_T:
    CP 10
    JR C, PD3_TDONE
    SUB 10
    INC B
    JR PD3_T
PD3_TDONE:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    POP BC
    POP DE
    POP HL
    RET

; Dispatch active gameplay update for GAME_MODE (0..7)
DISPATCH_UPDATE_PLAY:
    LD A, (GAME_MODE)
    ADD A, A
    LD C, A
    LD B, 0
    LD HL, PLAY_DISP_TBL
    ADD HL, BC
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    JP (HL)

PLAY_DISP_TBL:
    DW UPDATE_PLAY_OS, UPDATE_PLAY_LINK, UPDATE_PLAY_CIRC
    DW UPDATE_PLAY_TOG, UPDATE_PLAY_ICE, UPDATE_PLAY_RUB
    DW UPDATE_PLAY_SAME, UPDATE_PLAY_MERGE

; Return max stage count for active GAME_MODE in A
GET_MAX_STAGES:
    LD A, (GAME_MODE)
    LD C, A
    LD B, 0
    LD HL, MAX_STAGES_TBL
    ADD HL, BC
    LD A, (HL)
    RET

MAX_STAGES_TBL:
    DB NUM_STAGES, 30, 30, 20, 20, 20, 20, 4

; Save CUR_STAGE into ST_IDX_OS / ST_IDX_LK / ST_IDX_CC
SAVE_MODE_STAGE:
    LD A, (GAME_MODE)
    LD E, A
    LD D, 0
    LD HL, ST_IDX_OS
    ADD HL, DE
    LD A, (CUR_STAGE)
    LD (HL), A
    RET

; Load CUR_STAGE from ST_IDX_OS / ST_IDX_LK / ST_IDX_CC
LOAD_MODE_STAGE:
    LD A, (GAME_MODE)
    LD E, A
    LD D, 0
    LD HL, ST_IDX_OS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_STAGE), A
    RET

; Increment 16-bit MOVE_LO (capped at 999)
INC_MOVE_COUNT:
    LD HL, (MOVE_LO)
    INC HL
    LD A, H
    CP 3
    JR C, IMC_OK
    LD A, L
    CP 0xE7
    JR C, IMC_OK
    LD HL, 999
IMC_OK:
    LD (MOVE_LO), HL
    RET

; ============================================================================
; CELESTIAL NOVA SANCTUM BANNER (Rows 2..5 — Exact NOVA: RUNE MATRIX Style!)
; ============================================================================
DRAW_NOVA_SANCTUM:
    LD A, (FRAME_CNT)
    RRCA
    RRCA
    RRCA
    AND 0x03
    LD C, A

    LD A, 0x89
    LD (SCR_BUF + (2 * 32) + 7), A
    LD (SCR_BUF + (2 * 32) + 24), A
    LD A, 0x8A
    LD (SCR_BUF + (2 * 32) + 11), A
    LD (SCR_BUF + (2 * 32) + 20), A

    LD A, C
    OR A
    LD B, 0x84
    JR Z, DNS_TW1
    CP 2
    LD B, 0x86
    JR Z, DNS_TW1
    LD B, 0x85
DNS_TW1:
    LD A, B
    LD (SCR_BUF + (2 * 32) + 9), A
    LD (SCR_BUF + (2 * 32) + 22), A

    LD A, (GAME_STATE)
    CP ST_CLEAR
    JP Z, DNS_CLEAR_POSE

    LD A, 0x7C
    LD (SCR_BUF + (3 * 32) + 8), A
    LD (SCR_BUF + (3 * 32) + 23), A

    LD A, C
    AND 1
    ADD A, 0x7D
    LD (SCR_BUF + (3 * 32) + 11), A
    LD (SCR_BUF + (3 * 32) + 20), A

    LD A, C
    AND 1
    ADD A, A
    ADD A, 0x74
    LD (SCR_BUF + (2 * 32) + 13), A
    INC A
    LD (SCR_BUF + (2 * 32) + 18), A

    LD A, 0x78
    ADD A, C
    LD (SCR_BUF + (3 * 32) + 9), A
    LD (SCR_BUF + (3 * 32) + 10), A
    LD (SCR_BUF + (3 * 32) + 12), A
    LD A, 0x7B
    SUB C
    LD (SCR_BUF + (3 * 32) + 19), A
    LD (SCR_BUF + (3 * 32) + 21), A
    LD (SCR_BUF + (3 * 32) + 22), A

    LD A, 0x82
    LD (SCR_BUF + (3 * 32) + 13), A
    LD A, 0x83
    LD (SCR_BUF + (3 * 32) + 18), A

    LD A, (CHEER_TMR)
    OR A
    JR NZ, DNS_CHEER_BODY

    LD A, C
    AND 1
    ADD A, 0x68
    LD (SCR_BUF + (2 * 32) + 14), A
    LD A, 0x60
    LD (SCR_BUF + (2 * 32) + 15), A
    LD A, 0x61
    LD (SCR_BUF + (2 * 32) + 16), A
    LD A, 0x6A
    LD (SCR_BUF + (2 * 32) + 17), A

    LD A, 0x70
    LD (SCR_BUF + (3 * 32) + 14), A
    LD A, 0x62
    LD (SCR_BUF + (3 * 32) + 15), A
    LD A, 0x63
    LD (SCR_BUF + (3 * 32) + 16), A
    LD A, 0x6B
    LD (SCR_BUF + (3 * 32) + 17), A

    LD A, 0x71
    LD (SCR_BUF + (4 * 32) + 14), A
    LD A, 0x64
    LD (SCR_BUF + (4 * 32) + 15), A
    LD A, 0x65
    LD (SCR_BUF + (4 * 32) + 16), A
    LD A, 0x6D
    LD (SCR_BUF + (4 * 32) + 17), A
    JP DNS_ROW4_PILLARS

DNS_CHEER_BODY:
    LD A, 0x6E
    LD (SCR_BUF + (2 * 32) + 14), A
    LD A, 0x60
    LD (SCR_BUF + (2 * 32) + 15), A
    LD A, 0x61
    LD (SCR_BUF + (2 * 32) + 16), A
    LD A, 0x6C
    LD (SCR_BUF + (2 * 32) + 17), A

    LD A, 0x70
    LD (SCR_BUF + (3 * 32) + 14), A
    LD A, 0x62
    LD (SCR_BUF + (3 * 32) + 15), A
    LD A, 0x63
    LD (SCR_BUF + (3 * 32) + 16), A
    LD A, 0x6B
    LD (SCR_BUF + (3 * 32) + 17), A

    LD A, 0x71
    LD (SCR_BUF + (4 * 32) + 14), A
    LD A, 0x66
    LD (SCR_BUF + (4 * 32) + 15), A
    LD A, 0x67
    LD (SCR_BUF + (4 * 32) + 16), A
    LD A, 0x72
    LD (SCR_BUF + (4 * 32) + 17), A
    JP DNS_ROW4_PILLARS

DNS_CLEAR_POSE:
    LD A, 0x81
    LD (SCR_BUF + (3 * 32) + 8), A
    LD (SCR_BUF + (3 * 32) + 11), A
    LD (SCR_BUF + (3 * 32) + 20), A
    LD (SCR_BUF + (3 * 32) + 23), A
    LD A, 0x80
    LD (SCR_BUF + (3 * 32) + 9), A
    LD (SCR_BUF + (3 * 32) + 10), A
    LD (SCR_BUF + (3 * 32) + 12), A
    LD (SCR_BUF + (3 * 32) + 13), A
    LD (SCR_BUF + (3 * 32) + 18), A
    LD (SCR_BUF + (3 * 32) + 19), A
    LD (SCR_BUF + (3 * 32) + 21), A
    LD (SCR_BUF + (3 * 32) + 22), A

    LD A, (FRAME_CNT)
    BIT 3, A
    JR NZ, DNS_CLR_LAND
    LD A, 0x84
    LD (SCR_BUF + (2 * 32) + 13), A
    LD (SCR_BUF + (2 * 32) + 18), A
    LD A, 0x6E
    LD (SCR_BUF + (2 * 32) + 14), A
    LD A, 0x66
    LD (SCR_BUF + (4 * 32) + 15), A
    LD A, 0x67
    LD (SCR_BUF + (4 * 32) + 16), A
    LD A, 0x72
    LD (SCR_BUF + (4 * 32) + 17), A
    JR DNS_CLR_COMMON
DNS_CLR_LAND:
    LD A, 0x6F
    LD (SCR_BUF + (2 * 32) + 13), A
    LD (SCR_BUF + (2 * 32) + 18), A
    LD A, 0x68
    LD (SCR_BUF + (2 * 32) + 14), A
    LD A, 0x64
    LD (SCR_BUF + (4 * 32) + 15), A
    LD A, 0x65
    LD (SCR_BUF + (4 * 32) + 16), A
    LD A, 0x6D
    LD (SCR_BUF + (4 * 32) + 17), A
DNS_CLR_COMMON:
    LD A, 0x60
    LD (SCR_BUF + (2 * 32) + 15), A
    LD A, 0x61
    LD (SCR_BUF + (2 * 32) + 16), A
    LD A, 0x6C
    LD (SCR_BUF + (2 * 32) + 17), A
    LD A, 0x70
    LD (SCR_BUF + (3 * 32) + 14), A
    LD A, 0x62
    LD (SCR_BUF + (3 * 32) + 15), A
    LD A, 0x63
    LD (SCR_BUF + (3 * 32) + 16), A
    LD A, 0x6B
    LD (SCR_BUF + (3 * 32) + 17), A
    LD A, 0x71
    LD (SCR_BUF + (4 * 32) + 14), A

DNS_ROW4_PILLARS:
    LD A, 0x8C
    LD (SCR_BUF + (4 * 32) + 8), A
    LD (SCR_BUF + (4 * 32) + 23), A
    LD A, 0x8B
    LD (SCR_BUF + (5 * 32) + 8), A
    LD (SCR_BUF + (5 * 32) + 23), A

    LD A, 0x87
    LD (SCR_BUF + (4 * 32) + 13), A
    LD A, 0x88
    LD (SCR_BUF + (4 * 32) + 18), A

    LD A, C
    XOR 2
    OR A
    LD B, 0x84
    JR Z, DNS_TW2
    CP 2
    LD B, 0x86
    JR Z, DNS_TW2
    LD B, 0x85
DNS_TW2:
    LD A, B
    LD (SCR_BUF + (4 * 32) + 11), A
    LD (SCR_BUF + (4 * 32) + 20), A
    LD (SCR_BUF + (5 * 32) + 10), A
    LD (SCR_BUF + (5 * 32) + 21), A

    LD A, (GAME_STATE)
    CP ST_TITLE
    RET Z
    LD A, C
    AND 1
    LD A, 0x85
    JR Z, DNS_PED
    LD A, 0x84
DNS_PED:
    LD (SCR_BUF + (5 * 32) + 15), A
    LD (SCR_BUF + (5 * 32) + 16), A
    RET

; ============================================================================
; 8-IN-1 TITLE SCREEN — Unified NOVA Series Title Layout
; ============================================================================
DRAW_TITLE_SCREEN:
    CALL CLEAR_SCR_BUF

    ; --- Unified NOVA Series Ornate Outer Border (Rows 0..23, Cols 0..31) ---
    LD HL, SCR_BUF
    LD (HL), 0x01
    INC HL
    LD B, 30
DTS_TOP:
    LD (HL), 0x02
    INC HL
    DJNZ DTS_TOP
    LD (HL), 0x03
    LD A, 0x09                  ; Gold Top Frame Center Gem
    LD (SCR_BUF + 15), A
    LD (SCR_BUF + 16), A

    LD HL, SCR_BUF + 32
    LD DE, 31
    LD B, 22
DTS_SIDE:
    LD (HL), 0x04
    ADD HL, DE
    LD (HL), 0x05
    INC HL
    DJNZ DTS_SIDE

    LD HL, SCR_BUF + (23 * 32)
    LD (HL), 0x06
    INC HL
    LD B, 30
DTS_BOT:
    LD (HL), 0x07
    INC HL
    DJNZ DTS_BOT
    LD (HL), 0x08

    CALL DRAW_NOVA_SANCTUM

    ; Glowing Cyan Rune Diamond Emblem (Cols 15..16, Rows 5..6)
    LD A, 0x90
    LD (SCR_BUF + (5 * 32) + 15), A
    LD A, 0x91
    LD (SCR_BUF + (5 * 32) + 16), A
    LD A, 0x92
    LD (SCR_BUF + (6 * 32) + 15), A
    LD A, 0x93
    LD (SCR_BUF + (6 * 32) + 16), A

    ; --- Unified Title Logo & Subtitle Plate (Rows 7..9) ---
    LD B, 5
    LD C, 7
    LD DE, STR_TITLE_LOGO       ; ♦  NOVA: MATRIX 25  ♦
    CALL PRINT_STR
    LD B, 4
    LD C, 8
    LD DE, STR_TITLE_SUB        ; 8-IN-1 5X5 RUNE PUZZLES
    CALL PRINT_STR

    ; Row 9: Ornate Divider with Center Gold Gems (Cols 2..29)
    LD HL, SCR_BUF + (9 * 32) + 2
    LD B, 28
DTS_DIV1:
    LD (HL), 0x02
    INC HL
    DJNZ DTS_DIV1
    LD A, 0x09
    LD (SCR_BUF + (9 * 32) + 15), A
    LD (SCR_BUF + (9 * 32) + 16), A

    ; Row 18: Keycap Action Bar (Z:START  H:MEDAL  R:PASS)
    LD B, 3
    LD C, 18
    LD DE, STR_TITLE_PROMPT
    CALL PRINT_STR

    ; --- Unified NOVA Series Credits Footer (Rows 20..22) ---
    LD HL, SCR_BUF + (20 * 32) + 2
    LD B, 28
DTS_DIV2:
    LD (HL), 0x07
    INC HL
    DJNZ DTS_DIV2

    LD B, 5
    LD C, 21
    LD DE, STR_CREDIT_1         ; (C)2026 BRAIN CATALYST
    CALL PRINT_STR
    LD B, 2
    LD C, 22
    LD DE, STR_CREDIT_2         ; TAK.H / ALL RIGHTS RESERVED.
    CALL PRINT_STR

    CALL DRAW_TITLE_MENU
    RET

DRAW_TITLE_MENU:
    ; 2-Column 8-in-1 Menu inside frame (Rows 11..14, Left x=3, Right x=17)
    LD B, 3
    LD C, 11
    LD DE, STR_MENU_M0
    CALL PRINT_STR
    LD C, 12
    LD DE, STR_MENU_M1
    CALL PRINT_STR
    LD C, 13
    LD DE, STR_MENU_M2
    CALL PRINT_STR
    LD C, 14
    LD DE, STR_MENU_M3
    CALL PRINT_STR

    LD B, 17
    LD C, 11
    LD DE, STR_MENU_M4
    CALL PRINT_STR
    LD C, 12
    LD DE, STR_MENU_M5
    CALL PRINT_STR
    LD C, 13
    LD DE, STR_MENU_M6
    CALL PRINT_STR
    LD C, 14
    LD DE, STR_MENU_M7
    CALL PRINT_STR

    ; Clear all 8 cursor positions (cols 2 & 16 on rows 11..14)
    XOR A
    LD (SCR_BUF + (11 * 32) + 2), A
    LD (SCR_BUF + (12 * 32) + 2), A
    LD (SCR_BUF + (13 * 32) + 2), A
    LD (SCR_BUF + (14 * 32) + 2), A
    LD (SCR_BUF + (11 * 32) + 16), A
    LD (SCR_BUF + (12 * 32) + 16), A
    LD (SCR_BUF + (13 * 32) + 16), A
    LD (SCR_BUF + (14 * 32) + 16), A

    ; Place Gold arrow (0x0D) at TITLE_CUR (0..7)
    LD A, (TITLE_CUR)
    LD B, 2
    CP 4
    JR C, DTM_ROW
    LD B, 16
    SUB 4
DTM_ROW:
    ADD A, 11
    LD C, A
    CALL CALC_SCR_ADDR
    LD (HL), 0x0D

    ; Clear inner rows 16..17 (Cols 1..30 only, preserving side border!)
    LD HL, SCR_BUF + (16 * 32) + 1
    LD B, 30
DTM_CL16:
    LD (HL), 0
    INC HL
    DJNZ DTM_CL16
    LD HL, SCR_BUF + (17 * 32) + 1
    LD B, 30
DTM_CL17:
    LD (HL), 0
    INC HL
    DJNZ DTM_CL17

    ; Row 16: STAGE XX/YY  (Q/E:STAGE)
    LD B, 4
    LD C, 16
    LD DE, STR_T_STG
    CALL PRINT_STR
    LD A, (TITLE_CUR)
    LD E, A
    LD D, 0
    LD HL, ST_IDX_OS
    ADD HL, DE
    LD A, (HL)
    INC A
    LD B, 10
    LD C, 16
    CALL PRINT_DEC2
    LD A, (TITLE_CUR)
    LD (GAME_MODE), A
    CALL GET_MAX_STAGES
    LD B, 13
    LD C, 16
    CALL PRINT_DEC2

    ; Row 17: 28-char 1-line rule summary for highlighted mode (Cols 2..29)
    LD A, (TITLE_CUR)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RULE_STR_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 2
    LD C, 17
    CALL PRINT_STR

    LD A, 1
    LD (SCR_DIRTY), A
    RET

UPDATE_TITLE:
    LD A, (FRAME_CNT)
    AND 7
    JR NZ, UT_INP
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A

UT_INP:
    ; UP/DOWN moves within 4-row column; LEFT/RIGHT switches columns (XOR 4)
    LD A, D
    CP 1
    JR Z, UT_UP
    CP 3
    JR Z, UT_DOWN
    CP 2
    JR Z, UT_COL
    CP 4
    JR Z, UT_COL
    JR UT_QE

UT_UP:
    LD A, (TITLE_CUR)
    LD B, A
    AND 0x03
    DEC A
    AND 0x03
    LD C, A
    LD A, B
    AND 0x04
    OR C
    LD (TITLE_CUR), A
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_TITLE_MENU
    RET

UT_DOWN:
    LD A, (TITLE_CUR)
    LD B, A
    AND 0x03
    INC A
    AND 0x03
    LD C, A
    LD A, B
    AND 0x04
    OR C
    LD (TITLE_CUR), A
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_TITLE_MENU
    RET

UT_COL:
    LD A, (TITLE_CUR)
    XOR 4
    LD (TITLE_CUR), A
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_TITLE_MENU
    RET

UT_QE:
    BIT 3, E
    JR NZ, UT_PREV
    BIT 4, E
    JR NZ, UT_NEXT
    JR UT_START

UT_PREV:
    LD A, (TITLE_CUR)
    LD (GAME_MODE), A
    CALL LOAD_MODE_STAGE
    CALL GET_MAX_STAGES
    LD B, A
    LD A, (CUR_STAGE)
    OR A
    JR NZ, UT_PDEC
    LD A, B
UT_PDEC:
    DEC A
    LD (CUR_STAGE), A
    CALL SAVE_MODE_STAGE
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_TITLE_MENU
    RET

UT_NEXT:
    LD A, (TITLE_CUR)
    LD (GAME_MODE), A
    CALL LOAD_MODE_STAGE
    CALL GET_MAX_STAGES
    LD B, A
    LD A, (CUR_STAGE)
    INC A
    CP B
    JR C, UT_NSET
    XOR A
UT_NSET:
    LD (CUR_STAGE), A
    CALL SAVE_MODE_STAGE
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_TITLE_MENU
    RET

UT_START:
    BIT 2, E                ; H -> Medals / Achievements screen
    JR Z, UT_CHK_PW
    LD A, 1
    CALL PLAY_SFX
    JP ENTER_MEDALS_SCREEN
UT_CHK_PW:
    BIT 1, E                ; R -> Password Save/Load screen
    JR Z, UT_CHK_GO
    LD A, 1
    CALL PLAY_SFX
    JP ENTER_PASS_SCREEN
UT_CHK_GO:
    BIT 0, E
    RET Z
    LD A, (TITLE_CUR)
    LD (GAME_MODE), A
    CALL LOAD_MODE_STAGE
    LD A, 3
    CALL PLAY_SFX
    CALL START_ACTIVE_MODE_STAGE
    RET

; Dispatch stage loader based on GAME_MODE (0..7)
START_ACTIVE_MODE_STAGE:
    XOR A
    LD (ACH_HINT_USED), A
    LD A, (GAME_MODE)
    ADD A, A
    LD C, A
    LD B, 0
    LD HL, START_DISP_TBL
    ADD HL, BC
    LD A, (HL)
    INC HL
    LD H, (HL)
    LD L, A
    JP (HL)

START_DISP_TBL:
    DW START_STAGE_OS, START_STAGE_LINK, START_STAGE_CIRC
    DW START_STAGE_TOG, START_STAGE_ICE, START_STAGE_RUB
    DW START_STAGE_SAME, START_STAGE_MERGE

; ============================================================================
; MODE 0: ONE-STROKE ENGINE (86 Canonical 5x5 Hamiltonian Stages)
; ============================================================================
START_STAGE_OS:
    LD A, (CUR_STAGE)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    LD DE, STAGE_DATA
    ADD HL, DE

    LD A, (HL)
    LD (NUM_CP), A
    INC HL
    LD A, (HL)
    LD B, A
    AND 0x03
    LD (GOAL_DIR), A
    LD A, B
    RRCA
    RRCA
    AND 0x03
    LD (START_DIR), A
    INC HL

    LD DE, CP_CELLS
    LD BC, 9
    LDIR
    LD DE, SOL_CELLS
    LD BC, 25
    LDIR

    LD HL, CELL_CP
    LD DE, CELL_CP + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    LD A, (NUM_CP)
    LD B, A
    LD C, 1
    LD HL, CP_CELLS
SS_CP_LOOP:
    LD A, (HL)
    CP 25
    JR NC, SS_CP_SKIP
    PUSH HL
    LD E, A
    LD D, 0
    LD HL, CELL_CP
    ADD HL, DE
    LD (HL), C
    POP HL
SS_CP_SKIP:
    INC HL
    INC C
    DJNZ SS_CP_LOOP

    CALL RESET_OS_STATE
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

RESET_OS_STATE:
    LD HL, CELL_VIS
    LD DE, CELL_VIS + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    LD A, (CP_CELLS)
    LD (PATH_STACK), A
    LD E, A
    LD D, 0
    LD HL, CELL_VIS
    ADD HL, DE
    LD (HL), 1

    LD A, 1
    LD (PATH_LEN), A
    LD A, 2
    LD (NEXT_CP), A
    XOR A
    LD (MOVE_LO), A
    LD (MOVE_HI), A
    LD (MSG_ID), A
    LD (MSG_TIMER), A
    LD (HINT_TIMER), A
    LD (CHEER_TMR), A
    LD A, 0xFF
    LD (HINT_CELL), A
    RET

UPDATE_PLAY_OS:
    CALL TICK_PLAY_ANIM_AND_TIMERS

    BIT 3, E                ; Q = prev stage
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E                ; E = next stage
    JP NZ, NEXT_STAGE_COMMON

    BIT 1, E                ; R = retry
    JR Z, UPO_H
    CALL RESET_OS_STATE
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET
UPO_H:
    BIT 2, E                ; H = smart hint
    JR Z, UPO_UNDO
    CALL APPLY_SMART_HINT_OS
    RET
UPO_UNDO:
    LD A, E
    AND 0x41                ; Z/SPC or X/U
    JR Z, UPO_DIR
    CALL DO_UNDO_STEP_OS
    RET
UPO_DIR:
    LD A, D
    OR A
    RET Z
    CALL TRY_MOVE_OS
    RET

TRY_MOVE_OS:
    LD B, D
    LD A, (PATH_LEN)
    DEC A
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD A, (HL)
    CALL STEP_CELL_DIR      ; Input: A=cell, B=dir(1..4) -> C=nbr, Carry=1 if OOB
    JP C, TMO_BLOCKED

    ; Smooth backtrack
    LD A, (PATH_LEN)
    CP 2
    JR C, TMO_VIS
    SUB 2
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD A, (HL)
    CP C
    JR NZ, TMO_VIS
    CALL DO_UNDO_STEP_OS
    RET

TMO_VIS:
    LD E, C
    LD D, 0
    LD HL, CELL_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    JP NZ, TMO_BLOCKED

    LD HL, CELL_CP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, TMO_ADV

    LD B, A
    LD A, (NEXT_CP)
    CP B
    JR NZ, TMO_WRONG

    LD A, (NUM_CP)
    CP B
    JR NZ, TMO_ADV_CP
    LD A, (PATH_LEN)
    CP 24
    JR NZ, TMO_NOT_FULL

TMO_ADV_CP:
    LD A, (NEXT_CP)
    INC A
    LD (NEXT_CP), A
    CALL COMMIT_STEP_OS
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    LD A, 16
    LD (CHEER_TMR), A
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

TMO_ADV:
    CALL COMMIT_STEP_OS
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

TMO_WRONG:
    LD A, 1
    JP SHOW_TEMP_MSG_BUZZ
TMO_NOT_FULL:
    LD A, 2
    JP SHOW_TEMP_MSG_BUZZ
TMO_BLOCKED:
    LD A, 4
    CALL PLAY_SFX
    RET

COMMIT_STEP_OS:
    LD A, (HINT_CELL)
    CP C
    JR NZ, CSO_NOH
    LD A, 0xFF
    LD (HINT_CELL), A
    XOR A
    LD (HINT_TIMER), A
CSO_NOH:
    LD A, (PATH_LEN)
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD (HL), C
    INC A
    LD (PATH_LEN), A
    LD B, A
    LD E, C
    LD D, 0
    LD HL, CELL_VIS
    ADD HL, DE
    LD (HL), B
    JP INC_MOVE_COUNT

DO_UNDO_STEP_OS:
    LD A, (PATH_LEN)
    CP 2
    RET C
    DEC A
    LD (PATH_LEN), A
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD C, (HL)
    LD E, C
    LD D, 0
    LD HL, CELL_VIS
    ADD HL, DE
    LD (HL), 0
    LD HL, CELL_CP
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, DUSO_D
    LD A, (NEXT_CP)
    DEC A
    LD (NEXT_CP), A
DUSO_D:
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

APPLY_SMART_HINT_OS:
    LD A, 1
    LD (ACH_HINT_USED), A
    LD A, (PATH_LEN)
    LD B, A
    LD HL, PATH_STACK
    LD DE, SOL_CELLS
ASH_CMP:
    LD A, (DE)
    CP (HL)
    JR NZ, ASH_DIV
    INC HL
    INC DE
    DJNZ ASH_CMP
    LD A, (PATH_LEN)
    CP 25
    RET NC
    LD E, A
    LD D, 0
    LD HL, SOL_CELLS
    ADD HL, DE
    LD A, (HL)
    LD (HINT_CELL), A
    LD A, 120
    LD (HINT_TIMER), A
    LD A, 4
    LD (MSG_ID), A
    LD A, 90
    LD (MSG_TIMER), A
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_DIALOG_TEXT
    RET
ASH_DIV:
    CALL DO_UNDO_STEP_OS
    LD A, 5
    LD (MSG_ID), A
    LD A, 90
    LD (MSG_TIMER), A
    CALL DRAW_DIALOG_TEXT
    RET

; ============================================================================
; MODE 1: RUNE LINK ENGINE (30 Verified 5x5 Pair-Connection / Numberlink Stages)
; ============================================================================
START_STAGE_LINK:
    ; Pointer to LINK_DATA + CUR_STAGE * 11
    LD A, (CUR_STAGE)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L                 ; *1
    ADD HL, HL              ; *2
    ADD HL, DE              ; *3
    ADD HL, HL              ; *6
    ADD HL, HL              ; *12
    OR A
    SBC HL, DE              ; *11
    LD DE, LINK_DATA
    ADD HL, DE

    LD A, (HL)
    LD (LK_NUM_PAIRS), A
    INC HL

    ; Clear LK_CELL_EP[0..24]
    PUSH HL
    LD HL, LK_CELL_EP
    LD DE, LK_CELL_EP + 1
    LD BC, 24
    LD (HL), 0
    LDIR
    POP HL

    ; Load up to 5 pairs (epA, epB)
    LD B, 5
    LD C, 0                 ; pair idx 0..4
SSL_PL:
    LD A, (HL)              ; epA
    INC HL
    PUSH HL
    LD E, C
    LD D, 0
    LD HL, LK_EP_A
    ADD HL, DE
    LD (HL), A
    CP 25
    JR NC, SSL_SKIP_A
    LD E, A
    LD HL, LK_CELL_EP
    ADD HL, DE
    LD A, C
    INC A
    LD (HL), A              ; 1..5
SSL_SKIP_A:
    POP HL

    LD A, (HL)              ; epB
    INC HL
    PUSH HL
    LD E, C
    LD D, 0
    LD HL, LK_EP_B
    ADD HL, DE
    LD (HL), A
    CP 25
    JR NC, SSL_SKIP_B
    LD E, A
    LD HL, LK_CELL_EP
    ADD HL, DE
    LD A, C
    INC A
    LD (HL), A              ; 1..5
SSL_SKIP_B:
    POP HL

    INC C
    DJNZ SSL_PL

    CALL RESET_LINK_STATE
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

RESET_LINK_STATE:
    LD HL, LK_CELL_OWN
    LD DE, LK_CELL_OWN + 1
    LD BC, 24
    LD (HL), 0
    LDIR
    LD HL, LK_CELL_CONN
    LD DE, LK_CELL_CONN + 1
    LD BC, 24
    LD (HL), 0
    LDIR
    LD HL, LK_PAIR_DONE
    LD DE, LK_PAIR_DONE + 1
    LD BC, 9                ; LK_PAIR_DONE(5) + LK_PAIR_LEN(5)
    LD (HL), 0
    LDIR

    LD A, (LK_EP_A)         ; Start cursor on Pair 1 endpoint A
    LD (LK_CUR_CELL), A
    XOR A
    LD (LK_ACT_PAIR), A
    LD (LK_DONE_CNT), A
    LD (MOVE_LO), A
    LD (MOVE_HI), A
    LD (MSG_ID), A
    LD (MSG_TIMER), A
    LD (CHEER_TMR), A
    LD A, 0xFF
    LD (HINT_CELL), A
    CALL LINK_RECOUNT_FILLED
    RET

; Clear all cells & stack belonging to pair A (1..5)
LINK_CLEAR_PAIR:
    PUSH BC
    PUSH DE
    PUSH HL
    LD C, A                 ; C = pair 1..5
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_DONE
    ADD HL, DE
    LD (HL), 0
    LD HL, LK_PAIR_LEN
    ADD HL, DE
    LD (HL), 0

    ; Scan all 25 cells and clear any cell owned by pair C
    LD B, 25
    LD HL, LK_CELL_OWN
    LD DE, LK_CELL_CONN
LCP_LOOP:
    LD A, (HL)
    CP C
    JR NZ, LCP_NEXT
    LD (HL), 0
    XOR A
    LD (DE), A
LCP_NEXT:
    INC HL
    INC DE
    DJNZ LCP_LOOP

    CALL LINK_RECOUNT_FILLED
    POP HL
    POP DE
    POP BC
    RET

; Recompute PATH_LEN (filled cells count 0..25) and LK_DONE_CNT (completed pairs)
LINK_RECOUNT_FILLED:
    ; Count cells where LK_CELL_OWN[i] != 0 OR LK_CELL_EP[i] != 0
    LD B, 25
    LD C, 0
    LD HL, LK_CELL_OWN
    LD DE, LK_CELL_EP
LRF_L:
    LD A, (DE)
    OR (HL)
    JR Z, LRF_N
    INC C
LRF_N:
    INC HL
    INC DE
    DJNZ LRF_L
    LD A, C
    LD (PATH_LEN), A

    ; Count completed pairs
    LD A, (LK_NUM_PAIRS)
    LD B, A
    LD C, 0
    LD HL, LK_PAIR_DONE
LRF_P:
    LD A, (HL)
    OR A
    JR Z, LRF_PN
    INC C
LRF_PN:
    INC HL
    DJNZ LRF_P
    LD A, C
    LD (LK_DONE_CNT), A
    RET

; Get pointer to LK_STACKS + (pair-1)*25 -> HL (Input: A = pair 1..5)
LINK_GET_STACK_PTR:
    PUSH BC
    PUSH DE
    DEC A
    LD L, A
    LD H, 0
    LD D, H
    LD E, L                 ; *1
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    LD B, H
    LD C, L                 ; BC = *8
    ADD HL, HL              ; *16
    ADD HL, BC              ; *24
    ADD HL, DE              ; *25
    LD DE, LK_STACKS
    ADD HL, DE
    POP DE
    POP BC
    RET

UPDATE_PLAY_LINK:
    CALL TICK_PLAY_ANIM_AND_TIMERS

    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON

    BIT 1, E                ; R = retry
    JR Z, UPL_CHK_ACT
    CALL RESET_LINK_STATE
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_CHK_ACT:
    LD A, (LK_ACT_PAIR)
    OR A
    JP NZ, UPL_DRAWING

    ; --- FREE CURSOR MODE ---
    BIT 0, E                ; Z/SPACE: grab endpoint to start drawing
    JR Z, UPL_FREE_CLR
    LD A, (LK_CUR_CELL)
    LD E, A
    LD D, 0
    LD HL, LK_CELL_EP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, UPL_FREE_BUZZ     ; Not an endpoint!
    ; Start drawing pair A!
    LD (LK_ACT_PAIR), A
    CALL LINK_CLEAR_PAIR    ; Clear old path for this pair
    LD A, (LK_ACT_PAIR)
    PUSH AF
    CALL LINK_GET_STACK_PTR ; HL -> stack
    LD A, (LK_CUR_CELL)
    LD (HL), A
    LD E, A
    LD D, 0
    LD HL, LK_CELL_OWN
    ADD HL, DE
    POP AF
    LD (HL), A              ; Own start endpoint
    DEC A
    LD E, A
    LD HL, LK_PAIR_LEN
    ADD HL, DE
    LD (HL), 1
    CALL LINK_RECOUNT_FILLED
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_FREE_BUZZ:
    LD A, 4
    CALL PLAY_SFX
    RET

UPL_FREE_CLR:
    BIT 6, E                ; X/U: erase pair under cursor
    JR Z, UPL_FREE_DIR
    LD A, (LK_CUR_CELL)
    LD E, A
    LD D, 0
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    CALL LINK_CLEAR_PAIR
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_FREE_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D
    LD A, (LK_CUR_CELL)
    CALL STEP_CELL_DIR
    RET C
    LD A, C
    LD (LK_CUR_CELL), A
    LD A, 1
    CALL PLAY_SFX
    RET

    ; --- DRAWING PAIR MODE (LK_ACT_PAIR = 1..5) ---
UPL_DRAWING:
    BIT 0, E                ; Z/SPACE: cancel current stroke & release cursor
    JR Z, UPL_DR_UNDO
    LD A, (LK_ACT_PAIR)
    CALL LINK_CLEAR_PAIR
    XOR A
    LD (LK_ACT_PAIR), A
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_DR_UNDO:
    BIT 6, E                ; X/U: undo 1 step (or exit if len==1)
    JR Z, UPL_DR_DIR
    CALL LINK_POP_STEP
    RET

UPL_DR_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D                 ; dir 1..4
    LD A, (LK_CUR_CELL)
    CALL STEP_CELL_DIR      ; C = target neighbor
    JP C, UPL_DR_BUZZ

    ; Check smooth backtrack: len >= 2 and C == stack[len-2]
    LD A, (LK_ACT_PAIR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_LEN
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, UPL_DR_CHK_TGT
    SUB 2
    PUSH AF
    LD A, (LK_ACT_PAIR)
    CALL LINK_GET_STACK_PTR
    POP AF
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    CP C
    JR NZ, UPL_DR_CHK_TGT
    CALL LINK_POP_STEP
    RET

UPL_DR_CHK_TGT:
    ; Check if C is matching partner endpoint!
    LD E, C
    LD D, 0
    LD HL, LK_CELL_EP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, UPL_DR_EMPTY
    ; It's an endpoint: must match LK_ACT_PAIR and NOT already owned!
    LD B, A
    LD A, (LK_ACT_PAIR)
    CP B
    JP NZ, UPL_DR_BUZZ
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    JP NZ, UPL_DR_BUZZ

    ; PARTNER ENDPOINT REACHED -> COMPLETE PAIR!
    CALL LINK_PUSH_CELL_C
    LD A, (LK_ACT_PAIR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_DONE
    ADD HL, DE
    LD (HL), 1
    XOR A
    LD (LK_ACT_PAIR), A
    CALL LINK_RECOUNT_FILLED
    CALL INC_MOVE_COUNT

    ; Check WIN: LK_DONE_CNT == LK_NUM_PAIRS AND PATH_LEN == 25
    LD A, (LK_NUM_PAIRS)
    LD B, A
    LD A, (LK_DONE_CNT)
    CP B
    JR NZ, UPL_PAIR_CHEER
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    ; All pairs linked, but empty cells remain!
    LD A, 2
    LD (MSG_ID), A
    LD A, 90
    LD (MSG_TIMER), A

UPL_PAIR_CHEER:
    LD A, 16
    LD (CHEER_TMR), A
    LD A, 3
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_DR_EMPTY:
    ; Must be unowned
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, UPL_DR_BUZZ
    CALL LINK_PUSH_CELL_C
    CALL LINK_RECOUNT_FILLED
    CALL INC_MOVE_COUNT
    LD A, 1
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPL_DR_BUZZ:
    LD A, 4
    CALL PLAY_SFX
    RET

; Push cell C onto active pair's stack, connect prev <-> C in LK_CELL_CONN
LINK_PUSH_CELL_C:
    LD A, (LK_CUR_CELL)
    LD B, A                 ; B = prev cell
    ; Connect B -> C and C -> B in LK_CELL_CONN
    CALL LINK_CONNECT_PAIR_BC

    ; Append C to stack[len]
    LD A, (LK_ACT_PAIR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_LEN
    ADD HL, DE
    LD A, (HL)              ; old len
    INC (HL)                ; len++
    PUSH AF
    LD A, (LK_ACT_PAIR)
    CALL LINK_GET_STACK_PTR
    POP AF
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), C

    ; Mark LK_CELL_OWN[C] = LK_ACT_PAIR
    LD E, C
    LD D, 0
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD A, (LK_ACT_PAIR)
    LD (HL), A

    LD A, C
    LD (LK_CUR_CELL), A
    RET

; Pop 1 step from active pair's stack
LINK_POP_STEP:
    LD A, (LK_ACT_PAIR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_LEN
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR NC, LPS_DO_POP
    ; Length 1 -> cancel drawing mode
    LD A, (LK_ACT_PAIR)
    CALL LINK_CLEAR_PAIR
    XOR A
    LD (LK_ACT_PAIR), A
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

LPS_DO_POP:
    DEC A
    LD (HL), A              ; len--
    PUSH AF
    LD A, (LK_ACT_PAIR)
    CALL LINK_GET_STACK_PTR
    POP AF
    LD E, A
    LD D, 0
    ADD HL, DE
    LD C, (HL)              ; C = popped tip
    DEC HL
    LD B, (HL)              ; B = new tip

    ; Clear C ownership & connections, and clear B's arm toward C
    LD E, C
    LD D, 0
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD (HL), 0
    LD HL, LK_CELL_CONN
    ADD HL, DE
    LD (HL), 0
    CALL LINK_DISCONNECT_BC

    LD A, B
    LD (LK_CUR_CELL), A
    CALL LINK_RECOUNT_FILLED
    LD A, 2
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

; Connect adjacent cells B and C in LK_CELL_CONN (preserves B, C)
LINK_CONNECT_PAIR_BC:
    PUSH BC
    ; Find dir from B to C (0=U,1=R,2=D,3=L) -> D, opposite -> E
    CALL DIR_B_TO_C         ; D = dir(B->C), E = opp(C->B)
    LD A, D
    CALL BIT_MASK_A         ; A = 1 << D
    LD L, B
    LD H, 0
    PUSH DE
    LD DE, LK_CELL_CONN
    ADD HL, DE
    OR (HL)
    LD (HL), A
    POP DE
    LD A, E
    CALL BIT_MASK_A
    LD L, C
    LD H, 0
    LD DE, LK_CELL_CONN
    ADD HL, DE
    OR (HL)
    LD (HL), A
    POP BC
    RET

; Disconnect B's arm toward C in LK_CELL_CONN (preserves B, C)
LINK_DISCONNECT_BC:
    PUSH BC
    CALL DIR_B_TO_C         ; D = dir(B->C)
    LD A, D
    CALL BIT_MASK_A
    CPL
    LD L, B
    LD H, 0
    LD DE, LK_CELL_CONN
    ADD HL, DE
    AND (HL)
    LD (HL), A
    POP BC
    RET

; Input: B, C adjacent cells. Output: D = dir(B->C) 0..3, E = opposite dir (D^2)
DIR_B_TO_C:
    LD A, B
    SUB 5
    CP C
    JR NZ, DBC_R
    LD D, 0
    LD E, 2
    RET
DBC_R:
    LD A, B
    INC A
    CP C
    JR NZ, DBC_D
    LD D, 1
    LD E, 3
    RET
DBC_D:
    LD A, B
    ADD A, 5
    CP C
    JR NZ, DBC_L
    LD D, 2
    LD E, 0
    RET
DBC_L:
    LD D, 3
    LD E, 1
    RET

BIT_MASK_A:
    PUSH BC
    LD B, A
    LD A, 1
BMA_L:
    DEC B
    JP M, BMA_D
    ADD A, A
    JR BMA_L
BMA_D:
    POP BC
    RET

; ============================================================================
; MODE 2: RUNE CIRCUIT ENGINE (30 Verified 5x5 Spanning-Tree NetWalk Stages)
; ============================================================================
; Dynamically load 16 special directional Emerald Power Source tiles into VRAM 0xC4..0xD3
LOAD_CIRC_SRC_TILES:
    LD HL, CIRCSRC_PATTERNS
    LD DE, VRAM_PAT1 + (0xC4 * 8)
    LD BC, 128
    CALL LDIRVM
    LD HL, CIRCSRC_PATTERNS
    LD DE, VRAM_PAT2 + (0xC4 * 8)
    LD BC, 128
    CALL LDIRVM
    LD HL, CIRCSRC_COLORS
    LD DE, VRAM_COL1 + (0xC4 * 8)
    LD BC, 128
    CALL LDIRVM
    LD HL, CIRCSRC_COLORS
    LD DE, VRAM_COL2 + (0xC4 * 8)
    LD BC, 128
    CALL LDIRVM
    RET

START_STAGE_CIRC:
    CALL LOAD_CIRC_SRC_TILES
    ; Pointer to CIRC_DATA + CUR_STAGE * 26
    LD A, (CUR_STAGE)
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L                 ; DE = *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    LD B, H
    LD C, L                 ; BC = *8
    ADD HL, HL              ; *16
    ADD HL, BC              ; *24
    ADD HL, DE              ; *26
    LD DE, CIRC_DATA
    ADD HL, DE

    LD A, (HL)
    LD (CC_SRC_CELL), A
    LD (CC_CUR_CELL), A
    INC HL

    LD DE, CC_PIPE
    LD BC, 25
    LDIR

    XOR A
    LD (MOVE_LO), A
    LD (MOVE_HI), A
    LD (MSG_ID), A
    LD (MSG_TIMER), A
    LD (CHEER_TMR), A
    LD A, 0xFF
    LD (HINT_CELL), A

    CALL CIRC_CALC_POWER
    LD A, ST_PLAY
    LD (GAME_STATE), A
    CALL DRAW_GAME_SCREEN
    RET

; Real-time 25-cell Z80 BFS from CC_SRC_CELL -> populates CC_PWR[0..24] and PATH_LEN
CIRC_CALC_POWER:
    LD HL, CC_PWR
    LD DE, CC_PWR + 1
    LD BC, 24
    LD (HL), 0
    LDIR

    LD A, (CC_SRC_CELL)
    LD (CC_BFS_Q), A
    LD E, A
    LD D, 0
    LD HL, CC_PWR
    ADD HL, DE
    LD (HL), 1

    XOR A
    LD (CC_BFS_HEAD), A
    LD A, 1
    LD (CC_BFS_TAIL), A
    LD (PATH_LEN), A

CCP_LOOP:
    LD A, (CC_BFS_TAIL)
    LD B, A
    LD A, (CC_BFS_HEAD)
    CP B
    RET NC                  ; Queue empty -> BFS done!

    ; Pop u = CC_BFS_Q[head++]
    LD E, A
    LD D, 0
    INC A
    LD (CC_BFS_HEAD), A
    LD HL, CC_BFS_Q
    ADD HL, DE
    LD A, (HL)
    LD (TMP_CELL), A        ; u

    ; Load pipe mask of u into TMP_CONN
    LD E, A
    LD HL, CC_PIPE
    ADD HL, DE
    LD A, (HL)
    LD (TMP_CONN), A

    ; Check all 4 directions d = 0(U), 1(R), 2(D), 3(L)
    LD B, 0                 ; B = d (0..3)
CCP_DIR:
    PUSH BC
    LD A, B
    CALL BIT_MASK_A
    LD C, A                 ; C = (1 << d)
    LD A, (TMP_CONN)
    AND C
    JR Z, CCP_DNEXT         ; u has no pipe in dir d

    ; Step from u in dir (d + 1) -> C = neighbor v
    LD A, (TMP_CELL)
    INC B                   ; STEP_CELL_DIR expects 1..4
    CALL STEP_CELL_DIR
    JR C, CCP_DNEXT         ; Out of bounds

    ; Save neighbor v in TMP_VAL so POP BC doesn't clobber it!
    LD A, C
    LD (TMP_VAL), A

    ; Check if v is already powered
    LD E, A
    LD D, 0
    LD HL, CC_PWR
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, CCP_DNEXT

    ; Check if v has opposite pipe bit ((d ^ 2))
    POP BC
    PUSH BC
    LD A, B
    XOR 2
    CALL BIT_MASK_A
    LD B, A
    LD HL, CC_PIPE
    ADD HL, DE
    LD A, (HL)
    AND B
    JR Z, CCP_DNEXT

    ; Power v and enqueue!
    LD HL, CC_PWR
    ADD HL, DE
    LD (HL), 1
    LD A, (CC_BFS_TAIL)
    LD E, A
    LD D, 0
    INC A
    LD (CC_BFS_TAIL), A
    LD HL, CC_BFS_Q
    ADD HL, DE
    LD A, (TMP_VAL)
    LD (HL), A
    LD HL, PATH_LEN
    INC (HL)

CCP_DNEXT:
    POP BC
    INC B
    LD A, B
    CP 4
    JR C, CCP_DIR
    JP CCP_LOOP

UPDATE_PLAY_CIRC:
    CALL TICK_PLAY_ANIM_AND_TIMERS

    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    BIT 4, E
    JP NZ, NEXT_STAGE_COMMON

    BIT 1, E                ; R = retry
    JR Z, UPC_ROT_CW
    LD A, 2
    CALL PLAY_SFX
    CALL START_STAGE_CIRC
    RET

UPC_ROT_CW:
    BIT 0, E                ; Z/SPACE: rotate 90 deg CW
    JR Z, UPC_ROT_CCW
    LD A, (CC_CUR_CELL)
    LD E, A
    LD D, 0
    LD HL, CC_PIPE
    ADD HL, DE
    LD A, (HL)
    ; CW: ((m << 1) | (m >> 3)) & 0x0F
    LD B, A
    ADD A, A
    BIT 3, B
    JR Z, UPC_CW_S
    OR 1
UPC_CW_S:
    AND 0x0F
    LD (HL), A
    JR UPC_AFTER_ROT

UPC_ROT_CCW:
    BIT 6, E                ; X/U: rotate 90 deg CCW
    JR Z, UPC_DIR
    LD A, (CC_CUR_CELL)
    LD E, A
    LD D, 0
    LD HL, CC_PIPE
    ADD HL, DE
    LD A, (HL)
    ; CCW: ((m >> 1) | (m << 3)) & 0x0F
    LD B, A
    SRL A
    BIT 0, B
    JR Z, UPC_CCW_S
    OR 0x08
UPC_CCW_S:
    AND 0x0F
    LD (HL), A

UPC_AFTER_ROT:
    CALL INC_MOVE_COUNT
    LD A, (PATH_LEN)
    PUSH AF                 ; Save old powered count
    CALL CIRC_CALC_POWER
    POP BC                  ; B = old powered count
    LD A, (PATH_LEN)
    CP 25
    JP Z, TRIGGER_STAGE_WIN
    ; If powered count jumped by >= 2, play chime + NOVA wink!
    SUB B
    CP 2
    JR C, UPC_TICK_SFX
    LD A, 12
    LD (CHEER_TMR), A
    LD A, 3
    JR UPC_PSFX
UPC_TICK_SFX:
    LD A, 1
UPC_PSFX:
    CALL PLAY_SFX
    CALL DRAW_BOARD_AND_HUD
    RET

UPC_DIR:
    LD A, D
    OR A
    RET Z
    LD B, D
    LD A, (CC_CUR_CELL)
    CALL STEP_CELL_DIR
    RET C
    LD A, C
    LD (CC_CUR_CELL), A
    LD A, 1
    CALL PLAY_SFX
    RET

; ============================================================================
; SHARED PLAY / CLEAR / STAGE NAVIGATION HELPERS
; ============================================================================
TICK_PLAY_ANIM_AND_TIMERS:
    PUSH DE
    LD A, (CHEER_TMR)
    OR A
    JR Z, TP_A8
    DEC A
    LD (CHEER_TMR), A
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A
    JR TP_T
TP_A8:
    LD A, (FRAME_CNT)
    AND 7
    JR NZ, TP_T
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A
TP_T:
    LD A, (MSG_TIMER)
    OR A
    JR Z, TP_HT
    DEC A
    LD (MSG_TIMER), A
    JR NZ, TP_HT
    XOR A
    LD (MSG_ID), A
    CALL DRAW_DIALOG_TEXT
TP_HT:
    LD A, (HINT_TIMER)
    OR A
    JR Z, TP_RET
    DEC A
    LD (HINT_TIMER), A
    JR NZ, TP_RET
    LD A, 0xFF
    LD (HINT_CELL), A
TP_RET:
    POP DE
    RET

SHOW_TEMP_MSG_BUZZ:
    LD (MSG_ID), A
    LD A, 90
    LD (MSG_TIMER), A
    LD A, 4
    CALL PLAY_SFX
    CALL DRAW_DIALOG_TEXT
    RET

TRIGGER_STAGE_WIN:
    LD A, ST_CLEAR
    LD (GAME_STATE), A
    LD A, (CUR_STAGE)
    CALL MARK_STAGE_CLEARED
    CALL CHECK_ACHIEVEMENTS
    LD A, 5
    CALL PLAY_SFX
    LD A, (ACH_NEW_FLAG)
    OR A
    LD A, 3
    JR Z, TSW_MSG
    LD A, 6                 ; NEW MEDAL UNLOCKED!
TSW_MSG:
    LD (MSG_ID), A
    LD A, 0xFF
    LD (HINT_CELL), A
    CALL DRAW_NOVA_SANCTUM
    CALL DRAW_BOARD_AND_HUD
    RET

PREV_STAGE_COMMON:
    CALL GET_MAX_STAGES
    LD B, A
    LD A, (CUR_STAGE)
    OR A
    JR NZ, PSC_D
    LD A, B
PSC_D:
    DEC A
    LD (CUR_STAGE), A
    CALL SAVE_MODE_STAGE
    LD A, 1
    CALL PLAY_SFX
    JP START_ACTIVE_MODE_STAGE

NEXT_STAGE_COMMON:
    CALL GET_MAX_STAGES
    LD B, A
    LD A, (CUR_STAGE)
    INC A
    CP B
    JR C, NSC_S
    XOR A
NSC_S:
    LD (CUR_STAGE), A
    CALL SAVE_MODE_STAGE
    LD A, 1
    CALL PLAY_SFX
    JP START_ACTIVE_MODE_STAGE

UPDATE_CLEAR:
    LD A, (FRAME_CNT)
    AND 7
    JR NZ, UC_INP
    CALL DRAW_NOVA_SANCTUM
    LD A, 1
    LD (SCR_DIRTY), A
UC_INP:
    LD A, E
    AND 0x11                ; SPACE/Z or E -> next stage
    JP NZ, NEXT_STAGE_COMMON
    BIT 1, E                ; R -> replay
    JR Z, UC_Q
    LD A, 1
    CALL PLAY_SFX
    JP START_ACTIVE_MODE_STAGE
UC_Q:
    BIT 3, E
    JP NZ, PREV_STAGE_COMMON
    RET

; Step from cell A (0..24) in dir B (1=U,2=R,3=D,4=L) -> C = new cell, Carry=1 if OOB
STEP_CELL_DIR:
    CALL CELL_TO_RC         ; H=row, L=col
    LD A, B
    CP 1
    JR NZ, SCD_R
    LD A, H
    OR A
    JR Z, SCD_OOB
    DEC H
    JR SCD_OK
SCD_R:
    CP 2
    JR NZ, SCD_D
    LD A, L
    CP 4
    JR Z, SCD_OOB
    INC L
    JR SCD_OK
SCD_D:
    CP 3
    JR NZ, SCD_L
    LD A, H
    CP 4
    JR Z, SCD_OOB
    INC H
    JR SCD_OK
SCD_L:
    LD A, L
    OR A
    JR Z, SCD_OOB
    DEC L
SCD_OK:
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, H
    ADD A, L
    LD C, A
    OR A                    ; Clear carry
    RET
SCD_OOB:
    SCF
    RET

; ============================================================================
; PER-MODE CLEARED BITMAP HELPERS
; ============================================================================
GET_CLR_BMP_BASE:
    LD A, (GAME_MODE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CLR_BMP_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, (GAME_MODE)
    LD C, A
    LD B, 0
    LD HL, CLR_CNT_TBL
    ADD HL, BC
    RET

CLR_BMP_TBL:
    DW CLEARED_BMP, LK_CLR_BMP, CC_CLR_BMP
    DW NEW_CLR_BMP + 0, NEW_CLR_BMP + 4, NEW_CLR_BMP + 8
    DW NEW_CLR_BMP + 12, NEW_CLR_BMP + 16

MARK_STAGE_CLEARED:
    PUSH AF
    CALL GET_CLR_BMP_BASE   ; DE = bmp, HL = cnt ptr
    POP AF
    PUSH HL                 ; Save cnt ptr
    LD B, A
    AND 0x07
    LD C, A
    LD A, B
    SRL A
    SRL A
    SRL A
    LD L, A
    LD H, 0
    ADD HL, DE
    LD A, 1
MSC_SH:
    DEC C
    JP M, MSC_T
    ADD A, A
    JR MSC_SH
MSC_T:
    LD B, A
    AND (HL)
    JR NZ, MSC_ALREADY
    LD A, B
    OR (HL)
    LD (HL), A
    POP HL
    INC (HL)
    RET
MSC_ALREADY:
    POP HL
    RET

; ============================================================================
; UNIFIED GAME SCREEN RENDERING (ALL 3 MODES!)
; ============================================================================
DRAW_GAME_SCREEN:
    CALL CLEAR_SCR_BUF

    ; Row 0 Header
    LD B, 1
    LD C, 0
    LD DE, STR_HDR_L
    CALL PRINT_STR
    LD A, (CUR_STAGE)
    INC A
    LD B, 7
    LD C, 0
    CALL PRINT_DEC2

    LD A, (GAME_MODE)
    CP MODE_MERGE
    JR NZ, DGS_H_NORM
    LD A, (CUR_STAGE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BIT_HDR_TBL
    JR DGS_H_LOAD
DGS_H_NORM:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, HDR_STR_TBL
DGS_H_LOAD:
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 10
    LD C, 0
    CALL PRINT_STR

    LD A, (GAME_MODE)
    CP MODE_MERGE
    LD DE, STR_HDR_R
    JR NZ, DGS_HR
    LD A, (CUR_STAGE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, T2048_HDR_RTBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
DGS_HR:
    LD B, 28
    LD C, 0
    CALL PRINT_STR

    ; Row 1 divider
    LD HL, SCR_BUF + 32
    LD B, 32
DGS_DIV:
    LD (HL), 0x02
    INC HL
    DJNZ DGS_DIV

    CALL DRAW_NOVA_SANCTUM
    CALL DRAW_DIALOG_FRAME
    CALL DRAW_BOARD_AND_HUD
    RET

DRAW_DIALOG_FRAME:
    LD HL, SCR_BUF + (19 * 32)
    LD (HL), 0x01
    INC HL
    LD B, 30
DDF_T:
    LD (HL), 0x02
    INC HL
    DJNZ DDF_T
    LD (HL), 0x03
    LD A, 0x09
    LD (SCR_BUF + (19 * 32) + 15), A
    LD (SCR_BUF + (19 * 32) + 16), A

    LD A, 0x04
    LD (SCR_BUF + (20 * 32) + 0), A
    LD (SCR_BUF + (21 * 32) + 0), A
    LD (SCR_BUF + (22 * 32) + 0), A
    LD A, 0x05
    LD (SCR_BUF + (20 * 32) + 31), A
    LD (SCR_BUF + (21 * 32) + 31), A
    LD (SCR_BUF + (22 * 32) + 31), A

    LD HL, SCR_BUF + (23 * 32)
    LD (HL), 0x06
    INC HL
    LD B, 30
DDF_B:
    LD (HL), 0x07
    INC HL
    DJNZ DDF_B
    LD (HL), 0x08

    ; Mode-specific keycap action bar on Row 22
    LD A, (GAME_MODE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, KEYBAR_STR_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 1
    LD C, 22
    CALL PRINT_STR
    RET

DRAW_BOARD_AND_HUD:
    LD A, (PATH_LEN)
    LD B, 26
    LD C, 0
    CALL PRINT_DEC2

    CALL DRAW_BOARD_FRAME
    CALL DRAW_ALL_CELLS
    CALL DRAW_SIDE_HUD
    CALL DRAW_DIALOG_TEXT
    LD A, 1
    LD (SCR_DIRTY), A
    RET

DRAW_BOARD_FRAME:
    LD B, 10
    LD C, 7
    CALL CALC_SCR_ADDR
    LD (HL), 0x10
    INC HL
    LD B, 10
DBF_T:
    LD (HL), 0x11
    INC HL
    DJNZ DBF_T
    LD (HL), 0x12

    LD B, 10
    LD C, 18
    CALL CALC_SCR_ADDR
    LD (HL), 0x15
    INC HL
    LD B, 10
DBF_B:
    LD (HL), 0x16
    INC HL
    DJNZ DBF_B
    LD (HL), 0x17

    LD C, 8
    LD A, 10
DBF_S:
    PUSH AF
    LD B, 10
    CALL CALC_SCR_ADDR
    LD (HL), 0x13
    LD B, 21
    CALL CALC_SCR_ADDR
    LD (HL), 0x14
    INC C
    POP AF
    DEC A
    JR NZ, DBF_S

    ; Only ONE-STROKE mode draws outer Start/Goal edge portals!
    LD A, (GAME_MODE)
    CP MODE_OS
    RET NZ

    LD A, (CP_CELLS)
    LD B, A
    LD A, (START_DIR)
    LD C, A
    XOR A
    CALL DRAW_EDGE_PORTAL

    LD A, (NUM_CP)
    DEC A
    LD E, A
    LD D, 0
    LD HL, CP_CELLS
    ADD HL, DE
    LD B, (HL)
    LD A, (GOAL_DIR)
    LD C, A
    LD A, 1
    CALL DRAW_EDGE_PORTAL
    RET

DRAW_EDGE_PORTAL:
    LD (TMP_VAL), A
    LD A, B
    CALL CELL_TO_RC
    LD A, C
    CP 0
    JR NZ, DEP_R
    LD A, L
    ADD A, A
    ADD A, 11
    LD B, A
    LD C, 7
    CALL CALC_SCR_ADDR
    LD A, (TMP_VAL)
    OR A
    LD A, 0x18
    JR Z, DEP_PUT_H
    LD A, 0x1A
    JR DEP_PUT_H
DEP_R:
    CP 1
    JR NZ, DEP_D
    LD B, 21
    LD A, H
    ADD A, A
    ADD A, 8
    LD C, A
    CALL CALC_SCR_ADDR
    LD A, (TMP_VAL)
    OR A
    LD A, 0xE4
    JR Z, DEP_PUT_V
    LD A, 0xE6
    JR DEP_PUT_V
DEP_D:
    CP 2
    JR NZ, DEP_L
    LD A, L
    ADD A, A
    ADD A, 11
    LD B, A
    LD C, 18
    CALL CALC_SCR_ADDR
    LD A, (TMP_VAL)
    OR A
    LD A, 0xE8
    JR Z, DEP_PUT_H
    LD A, 0xEA
    JR DEP_PUT_H
DEP_L:
    LD B, 10
    LD A, H
    ADD A, A
    ADD A, 8
    LD C, A
    CALL CALC_SCR_ADDR
    LD A, (TMP_VAL)
    OR A
    LD A, 0x1C
    JR Z, DEP_PUT_V
    LD A, 0x1E
DEP_PUT_V:
    LD (HL), A
    LD DE, 32
    ADD HL, DE
    INC A
    LD (HL), A
    RET
DEP_PUT_H:
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    RET

; ============================================================================
; 5x5 CELL RENDERING DISPATCH (ALL 3 MODES!)
; ============================================================================
DRAW_ALL_CELLS:
    XOR A
DAC_L:
    PUSH AF
    CALL DRAW_ONE_CELL_DISPATCH
    POP AF
    INC A
    CP 25
    JR C, DAC_L
    RET

DRAW_ONE_CELL_DISPATCH:
    LD (TMP_CELL), A
    CALL CELL_TO_RC         ; H=row, L=col
    LD A, L
    ADD A, A
    ADD A, 11
    LD B, A                 ; B = x0
    LD A, H
    ADD A, A
    ADD A, 8
    LD C, A                 ; C = y0

    LD A, (GAME_MODE)
    CP MODE_OS
    JR Z, DOC_MODE_OS
    CP MODE_LINK
    JP Z, DOC_MODE_LINK
    CP MODE_CIRC
    JP Z, DOC_MODE_CIRC
    JP DOC_MODE_EXTRA

; --- Mode 0: ONE-STROKE Cell Renderer ---
DOC_MODE_OS:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, CELL_CP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, DOC_OS_CP

    LD HL, CELL_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, DOC_PUT_EMPTY
    LD (TMP_VAL), A
    CALL COMPUTE_CONN_MASK_OS
    LD A, (GAME_STATE)
    CP ST_CLEAR
    LD D, 0x60
    JP NZ, DRAW_CONDUIT_QUAD
    LD D, 0x70
    JP DRAW_CONDUIT_QUAD

DOC_OS_CP:
    LD (TMP_VAL), A
    CP 1
    JR Z, DOC_PUT_GREEN1
    LD HL, CELL_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, (TMP_VAL)
    JR NZ, DOC_PUT_GOLD_CP
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 0xA0
    JP DOC_PUT_2X2
DOC_PUT_GOLD_CP:
    SUB 2
    ADD A, A
    ADD A, A
    ADD A, 0xC4
    JP DOC_PUT_2X2
DOC_PUT_GREEN1:
    LD A, 0xA0
    JP DOC_PUT_2X2
DOC_PUT_EMPTY:
    LD A, 0x80
    JP DOC_PUT_2X2

; --- Mode 1: RUNE LINK Cell Renderer ---
DOC_MODE_LINK:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, LK_CELL_EP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, DOC_LK_EP

    ; Non-endpoint cell: check LK_CELL_OWN
    LD HL, LK_CELL_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, DOC_PUT_EMPTY
    LD (TMP_VAL), A         ; owner pair 1..5
    LD HL, LK_CELL_CONN
    ADD HL, DE
    LD A, (HL)
    LD (TMP_CONN), A

    ; Choose conduit color: Gold (0x70) if clear or pair done; Cyan (0x60) if active pair; Blue (0xEC) otherwise
    LD A, (GAME_STATE)
    CP ST_CLEAR
    LD D, 0x70
    JP Z, DRAW_CONDUIT_QUAD
    LD A, (TMP_VAL)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_DONE
    ADD HL, DE
    LD A, (HL)
    OR A
    LD D, 0x70
    JP NZ, DRAW_CONDUIT_QUAD
    LD A, (LK_ACT_PAIR)
    LD E, A
    LD A, (TMP_VAL)
    CP E
    LD D, 0x60
    JP Z, DRAW_CONDUIT_QUAD
    LD D, 0xEC
    JP DRAW_CONDUIT_QUAD

DOC_LK_EP:
    ; Endpoint k (1..5): if pair k done -> Gold (or Green 1), else White (or Green 1)
    LD (TMP_VAL), A
    CP 1
    JR Z, DOC_PUT_GREEN1
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_PAIR_DONE
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, (TMP_VAL)
    JR NZ, DOC_PUT_GOLD_CP
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 0xA0
    JP DOC_PUT_2X2

; --- Mode 2: RUNE CIRCUIT Cell Renderer ---
DOC_MODE_CIRC:
    LD A, (TMP_CELL)
    LD E, A
    LD D, 0
    LD HL, CC_PIPE
    ADD HL, DE
    LD A, (HL)
    LD (TMP_CONN), A

    LD A, (CC_SRC_CELL)
    CP E
    JR NZ, DOC_CC_PIPE
    LD D, 0xC4              ; Special directional Emerald Power Source Core!
    JR DRAW_CONDUIT_QUAD

DOC_CC_PIPE:
    LD A, (GAME_STATE)
    CP ST_CLEAR
    JR NZ, DOC_CC_CHK_PWR
    LD D, 0x70              ; Gold on Clear
    JR DRAW_CONDUIT_QUAD
DOC_CC_CHK_PWR:
    LD HL, CC_PWR
    ADD HL, DE
    LD A, (HL)
    OR A
    LD D, 0x60              ; Powered Cyan
    JR NZ, DRAW_CONDUIT_QUAD
    LD D, 0xEC              ; Unpowered Light Blue

; Draw 2x2 conduit quadrant tiles at (B, C) using TMP_CONN and base tile D (0x60/0x70/0xEC)
DRAW_CONDUIT_QUAD:
    CALL CALC_SCR_ADDR      ; HL -> TL
    LD A, (TMP_CONN)
    LD E, 0
    BIT 0, A
    JR Z, DCQ_TL1
    SET 1, E
DCQ_TL1:
    BIT 3, A
    JR Z, DCQ_TL2
    SET 0, E
DCQ_TL2:
    LD A, D
    ADD A, E
    LD (HL), A
    INC HL

    LD A, (TMP_CONN)
    LD E, 4
    BIT 0, A
    JR Z, DCQ_TR1
    SET 1, E
DCQ_TR1:
    BIT 1, A
    JR Z, DCQ_TR2
    SET 0, E
DCQ_TR2:
    LD A, D
    ADD A, E
    LD (HL), A

    PUSH BC
    LD BC, 31
    ADD HL, BC
    POP BC

    LD A, (TMP_CONN)
    LD E, 8
    BIT 2, A
    JR Z, DCQ_BL1
    SET 1, E
DCQ_BL1:
    BIT 3, A
    JR Z, DCQ_BL2
    SET 0, E
DCQ_BL2:
    LD A, D
    ADD A, E
    LD (HL), A
    INC HL

    LD A, (TMP_CONN)
    LD E, 12
    BIT 2, A
    JR Z, DCQ_BR1
    SET 1, E
DCQ_BR1:
    BIT 1, A
    JR Z, DCQ_BR2
    SET 0, E
DCQ_BR2:
    LD A, D
    ADD A, E
    LD (HL), A
    RET

DOC_PUT_2X2:
    PUSH AF
    CALL CALC_SCR_ADDR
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

; ONE-STROKE 4-bit connection mask computation
COMPUTE_CONN_MASK_OS:
    PUSH BC
    PUSH DE
    XOR A
    LD (TMP_CONN), A
    LD A, (TMP_VAL)
    CP 1
    JR NZ, CCM_PREV
    LD A, (START_DIR)
    CALL SET_DIR_BIT
    JR CCM_NEXT
CCM_PREV:
    SUB 2
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD A, (HL)
    CALL ADD_NEIGHBOR_DIR
CCM_NEXT:
    LD A, (PATH_LEN)
    LD B, A
    LD A, (TMP_VAL)
    CP B
    JR NC, CCM_GOAL
    LD E, A
    LD D, 0
    LD HL, PATH_STACK
    ADD HL, DE
    LD A, (HL)
    CALL ADD_NEIGHBOR_DIR
    JR CCM_DONE
CCM_GOAL:
    LD A, (GAME_STATE)
    CP ST_CLEAR
    JR NZ, CCM_DONE
    LD A, (TMP_VAL)
    CP 25
    JR NZ, CCM_DONE
    LD A, (GOAL_DIR)
    CALL SET_DIR_BIT
CCM_DONE:
    POP DE
    POP BC
    RET

SET_DIR_BIT:
    CALL BIT_MASK_A
    LD HL, TMP_CONN
    OR (HL)
    LD (HL), A
    RET

ADD_NEIGHBOR_DIR:
    LD B, A
    LD A, (TMP_CELL)
    SUB 5
    CP B
    JR NZ, AND_R
    XOR A
    JP SET_DIR_BIT
AND_R:
    LD A, (TMP_CELL)
    INC A
    CP B
    JR NZ, AND_D
    LD A, 1
    JP SET_DIR_BIT
AND_D:
    LD A, (TMP_CELL)
    ADD A, 5
    CP B
    JR NZ, AND_L
    LD A, 2
    JP SET_DIR_BIT
AND_L:
    LD A, 3
    JP SET_DIR_BIT

; ============================================================================
; LEFT & RIGHT FLOATING HUD SIDE PANELS
; ============================================================================
DRAW_SIDE_HUD:
    ; --- Left Panel top stat (mode-dependent via table!) ---
    LD A, (GAME_MODE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SIDE_LBL_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 2
    LD C, 8
    CALL PRINT_STR

    LD A, (GAME_MODE)
    CP MODE_OS
    JP Z, DSH_OS_VAL
    CP MODE_LINK
    JR Z, DSH_LK_VAL
    CP MODE_ICE
    JR Z, DSH_ICE_VAL
    CP MODE_MERGE
    JR Z, DSH_MRG_VAL

    ; Modes 2,3,5,6: show ♦ XX (PATH_LEN)
    LD B, 2
    LD C, 9
    CALL CALC_SCR_ADDR
    LD (HL), 0x0C
    LD A, (PATH_LEN)
    LD B, 4
    LD C, 9
    CALL PRINT_DEC2
    JP DSH_COMMON_L

DSH_LK_VAL:
    LD B, 2
    LD C, 9
    CALL CALC_SCR_ADDR
    LD (HL), 0x0C
    INC HL
    LD (HL), ' '
    INC HL
    LD A, (LK_DONE_CNT)
    ADD A, '0'
    LD (HL), A
    INC HL
    LD (HL), '/'
    INC HL
    LD A, (LK_NUM_PAIRS)
    ADD A, '0'
    LD (HL), A
    JP DSH_COMMON_L

DSH_ICE_VAL:
    LD B, 2
    LD C, 9
    CALL CALC_SCR_ADDR
    LD A, (GAME_STATE)
    CP ST_CLEAR
    JR Z, DSH_NCLR
    LD (HL), 0x0C
    INC HL
    LD (HL), ' '
    INC HL
    LD (HL), 'G'
    INC HL
    LD (HL), 'O'
    INC HL
    LD (HL), '!'
    JP DSH_COMMON_L

DSH_MRG_VAL:
    ; Show actual max 2048 tile value ("   2".."2048") at (2, 9)
    LD A, (M_MAXR)
    OR A
    JR NZ, DMV_OK
    LD A, 1
DMV_OK:
    DEC A                   ; 0..10
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E                ; * 5
    LD E, A
    LD D, 0
    LD HL, T2048_VAL_STRS
    ADD HL, DE
    EX DE, HL
    LD B, 2
    LD C, 9
    CALL PRINT_STR
    JP DSH_COMMON_L

DSH_OS_VAL:
    LD B, 2
    LD C, 9
    CALL CALC_SCR_ADDR
    LD A, (GAME_STATE)
    CP ST_CLEAR
    JR Z, DSH_NCLR
    LD (HL), 0x0C
    INC HL
    LD (HL), ' '
    INC HL
    LD (HL), '#'
    INC HL
    LD A, (NEXT_CP)
    ADD A, '0'
    LD (HL), A
    INC HL
    LD (HL), ' '
    JR DSH_COMMON_L
DSH_NCLR:
    LD (HL), 0x0E
    INC HL
    LD (HL), ' '
    INC HL
    LD (HL), 'O'
    INC HL
    LD (HL), 'K'
    INC HL
    LD (HL), '!'

DSH_COMMON_L:
    LD B, 2
    LD C, 11
    LD DE, STR_SIDE_MODE
    CALL PRINT_STR
    LD A, (GAME_MODE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MODE_SHORT_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 2
    LD C, 12
    CALL PRINT_STR

    LD B, 2
    LD C, 15
    LD DE, STR_SIDE_MOVE
    CALL PRINT_STR
    LD HL, (MOVE_LO)
    LD B, 2
    LD C, 16
    CALL PRINT_DEC3

    ; --- Right Panel ---
    LD B, 24
    LD C, 8
    LD DE, STR_SIDE_CLR
    CALL PRINT_STR
    CALL GET_CLR_BMP_BASE   ; HL = cleared count ptr
    LD A, (HL)
    LD B, 24
    LD C, 9
    CALL PRINT_DEC2
    LD B, 26
    LD C, 9
    CALL CALC_SCR_ADDR
    LD (HL), '/'
    CALL GET_MAX_STAGES
    LD B, 27
    LD C, 9
    CALL PRINT_DEC2

    ; 5-Segment Cyan Rune Energy Gauge
    LD B, 24
    LD C, 11
    LD DE, STR_SIDE_RUNE
    CALL PRINT_STR
    LD B, 24
    LD C, 12
    CALL CALC_SCR_ADDR
    LD A, (PATH_LEN)
    LD D, A
    LD B, 5
DSH_BAR:
    LD A, D
    CP 5
    JR C, DSH_BEMP
    LD (HL), 0x0A
    SUB 5
    LD D, A
    JR DSH_BNXT
DSH_BEMP:
    LD (HL), 0x0B
    LD D, 0
DSH_BNXT:
    INC HL
    DJNZ DSH_BAR

    LD B, 24
    LD C, 15
    LD DE, STR_SIDE_BGM
    CALL PRINT_STR
    LD A, (BGM_MUTED)
    OR A
    LD DE, STR_ON
    JR Z, DSH_BGMP
    LD DE, STR_OFF
DSH_BGMP:
    LD B, 25
    LD C, 16
    CALL PRINT_STR
    RET

; ============================================================================
; ORNATE DIALOG BOX TEXT (Rows 20 & 21)
; ============================================================================
DRAW_DIALOG_TEXT:
    LD HL, SCR_BUF + (20 * 32) + 1
    LD B, 30
DDT_C1:
    LD (HL), 0
    INC HL
    DJNZ DDT_C1
    LD HL, SCR_BUF + (21 * 32) + 1
    LD B, 30
DDT_C2:
    LD (HL), 0
    INC HL
    DJNZ DDT_C2

    LD A, (MSG_ID)
    OR A
    JR NZ, DDT_CUSTOM
    LD A, (GAME_MODE)
    CP MODE_MERGE
    JR NZ, DDT_M0_N
    LD A, (CUR_STAGE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BIT_MSG0_TBL
    JR DDT_M0_L
DDT_M0_N:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG0_STR_TBL
DDT_M0_L:
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    JR DDT_P20

DDT_CUSTOM:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG_TABLE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
DDT_P20:
    LD B, 3
    LD C, 20
    CALL PRINT_STR

    ; Row 21: Mode-specific Gold ♦ Hint line
    LD A, (GAME_MODE)
    CP MODE_MERGE
    JR NZ, DDT_H_N
    LD A, (CUR_STAGE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BIT_HINT_TBL
    JR DDT_H_L
DDT_H_N:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, HINT_STR_TBL
DDT_H_L:
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD B, 2
    LD C, 21
    CALL PRINT_STR
    LD A, (GAME_MODE)
    CP MODE_OS
    JR NZ, DDT_DONE
    LD A, (NUM_CP)
    ADD A, '0'
    LD (SCR_BUF + (21 * 32) + 17), A

DDT_DONE:
    LD A, 1
    LD (SCR_DIRTY), A
    RET

; ============================================================================
; HARDWARE SPRITES
; ============================================================================
UPDATE_SPRITES:
    ; #0 & #1: NOVA 2-Layer Overlay
    LD A, (GAME_STATE)
    CP ST_CLEAR
    JR Z, US_NOVA_JOY
    LD A, (CHEER_TMR)
    OR A
    JR NZ, US_NOVA_WINK
    LD B, SPR_NOVA_G_IDLE
    LD C, SPR_NOVA_C_IDLE
    LD E, 17
    JR US_SET_NOVA
US_NOVA_WINK:
    LD B, SPR_NOVA_G_WINK
    LD C, SPR_NOVA_C_WINK
    LD E, 16
    JR US_SET_NOVA
US_NOVA_JOY:
    LD B, SPR_NOVA_G_JOY
    LD C, SPR_NOVA_C_JOY
    LD A, (FRAME_CNT)
    BIT 3, A
    LD E, 16
    JR Z, US_SET_NOVA
    LD E, 17

US_SET_NOVA:
    LD HL, SAT_BUF
    LD (HL), E
    INC HL
    LD (HL), 120
    INC HL
    LD (HL), B
    INC HL
    LD (HL), 0x0B
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 120
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 0x07
    INC HL

    LD A, (GAME_STATE)
    CP ST_PLAY
    JR Z, US_BOARD
    CP ST_CLEAR
    JR Z, US_BOARD
    LD (HL), 0xD0
    JP US_FLUSH

US_BOARD:
    ; #2: Active Cursor Cell (hidden in RUNE MERGE)
    LD A, (GAME_MODE)
    CP MODE_MERGE
    JR NZ, US_C_CHK
    LD (HL), 0xC8
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    JP US_NO_TGT
US_C_CHK:
    CP MODE_OS
    JR NZ, US_C_LK
    LD A, (PATH_LEN)
    DEC A
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, PATH_STACK
    ADD HL, DE
    LD A, (HL)
    POP HL
    JR US_PUT_CUR
US_C_LK:
    CP MODE_LINK
    JR NZ, US_C_CC
    LD A, (LK_CUR_CELL)
    JR US_PUT_CUR
US_C_CC:
    ; Modes 2..6 all store cursor at 0xC581 (CC_CUR_CELL == M_CUR)!
    LD A, (CC_CUR_CELL)

US_PUT_CUR:
    CALL CELL_TO_SPR_BC     ; B = Y, C = X
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), SPR_HEAD
    INC HL
    LD A, (GAME_STATE)
    CP ST_CLEAR
    LD A, 0x0B
    JR Z, US_HCOL
    LD A, (FRAME_CNT)
    BIT 3, A
    LD A, 0x0F
    JR Z, US_HCOL
    LD A, 0x07
US_HCOL:
    LD (HL), A
    INC HL

    ; #3: Target Halo (OS = NEXT_CP, LINK = Partner EP, ICE = M_GOAL)
    LD A, (GAME_STATE)
    CP ST_PLAY
    JR NZ, US_NO_TGT
    LD A, (GAME_MODE)
    CP MODE_OS
    JR Z, US_TGT_OS
    CP MODE_LINK
    JR Z, US_TGT_LK
    CP MODE_ICE
    JR NZ, US_NO_TGT
    LD A, (M_GOAL)
    JR US_PUT_TGT

US_TGT_OS:
    LD A, (NEXT_CP)
    DEC A
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, CP_CELLS
    ADD HL, DE
    LD A, (HL)
    POP HL
    JR US_PUT_TGT

US_TGT_LK:
    LD A, (LK_ACT_PAIR)
    OR A
    JR Z, US_NO_TGT
    ; Show halo on whichever endpoint (EP_A or EP_B) is NOT stack[0]!
    PUSH HL
    CALL LINK_GET_STACK_PTR
    LD B, (HL)              ; B = start endpoint
    LD A, (LK_ACT_PAIR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, LK_EP_A
    ADD HL, DE
    LD A, (HL)
    CP B
    JR NZ, US_LK_GOT_TGT
    LD HL, LK_EP_B
    ADD HL, DE
    LD A, (HL)
US_LK_GOT_TGT:
    POP HL

US_PUT_TGT:
    CALL CELL_TO_SPR_BC
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), SPR_NEXT
    INC HL
    LD A, (FRAME_CNT)
    BIT 4, A
    LD A, 0x09
    JR Z, US_NCOL
    LD A, 0x0B
US_NCOL:
    LD (HL), A
    INC HL
    JR US_CHK_HINT

US_NO_TGT:
    LD (HL), 0xC8
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL

US_CHK_HINT:
    LD A, (HINT_CELL)
    CP 25
    JR NC, US_TERM
    LD B, A
    LD A, (FRAME_CNT)
    AND 0x08
    JR Z, US_TERM
    LD A, B
    CALL CELL_TO_SPR_BC
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), SPR_HINT
    INC HL
    LD (HL), 0x0B
    INC HL

US_TERM:
    LD (HL), 0xD0

US_FLUSH:
    LD HL, SAT_BUF
    LD DE, VRAM_SAT
    LD BC, 24
    CALL LDIRVM
    RET

; Convert cell A (0..24) to sprite Y in B, X in C (preserves HL)
CELL_TO_SPR_BC:
    PUSH HL
    CALL CELL_TO_RC         ; H=row, L=col
    LD A, H
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 63
    LD B, A
    LD A, L
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 88
    LD C, A
    POP HL
    RET

CELL_TO_RC:
    LD H, 0
CTR_L:
    CP 5
    JR C, CTR_DONE
    SUB 5
    INC H
    JR CTR_L
CTR_DONE:
    LD L, A
    RET

; ============================================================================
; PSG AY-3-8910 AUDIO ENGINE
; ============================================================================
PLAY_SFX:
    LD (SFX_ID), A
    XOR A
    LD (SFX_TICK), A
    RET

PSG_SILENCE_BGM:
    LD A, 8
    LD E, 0
    CALL WRTPSG
    LD A, 9
    LD E, 0
    CALL WRTPSG
    RET

UPDATE_AUDIO:
    LD A, 7
    LD E, 0xB8
    CALL WRTPSG

    LD A, (SFX_ID)
    OR A
    JP Z, UA_BGM
    LD B, A
    LD A, (SFX_TICK)
    INC A
    LD (SFX_TICK), A
    LD C, A

    LD A, B
    CP 1
    JR NZ, UA_SFX2
    LD A, C
    CP 4
    JP NC, UA_SFX_OFF
    LD HL, 160
    LD D, 11
    JP UA_SFX_PLAY
UA_SFX2:
    CP 2
    JR NZ, UA_SFX3
    LD A, C
    CP 5
    JP NC, UA_SFX_OFF
    LD HL, 280
    LD D, 10
    JP UA_SFX_PLAY
UA_SFX3:
    CP 3
    JR NZ, UA_SFX4
    LD A, C
    CP 12
    JP NC, UA_SFX_OFF
    CP 6
    JR C, UA_S3_A
    LD HL, 142
    LD D, 12
    JP UA_SFX_PLAY
UA_S3_A:
    LD HL, 190
    LD D, 12
    JP UA_SFX_PLAY
UA_SFX4:
    CP 4
    JR NZ, UA_SFX5
    LD A, C
    CP 8
    JP NC, UA_SFX_OFF
    LD HL, 680
    LD D, 11
    JP UA_SFX_PLAY
UA_SFX5:
    LD A, C
    CP 28
    JP NC, UA_SFX_OFF
    CP 20
    JR NC, UA_S5_4
    CP 13
    JR NC, UA_S5_3
    CP 7
    JR NC, UA_S5_2
    LD HL, 214
    LD D, 13
    JP UA_SFX_PLAY
UA_S5_2:
    LD HL, 170
    LD D, 13
    JP UA_SFX_PLAY
UA_S5_3:
    LD HL, 142
    LD D, 13
    JP UA_SFX_PLAY
UA_S5_4:
    LD HL, 107
    LD D, 14

UA_SFX_PLAY:
    LD A, 4
    LD E, L
    CALL WRTPSG
    LD A, 5
    LD E, H
    CALL WRTPSG
    LD A, 10
    LD E, D
    CALL WRTPSG
    JR UA_BGM

UA_SFX_OFF:
    XOR A
    LD (SFX_ID), A
    LD A, 10
    LD E, 0
    CALL WRTPSG

UA_BGM:
    LD A, (GAME_STATE)
    CP ST_TITLE
    JR Z, UA_BGM_Q
    LD A, (BGM_MUTED)
    OR A
    JR NZ, UA_BGM_Q

    LD A, (BGM_TICK)
    OR A
    JR Z, UA_NEXT_NOTE
    DEC A
    LD (BGM_TICK), A
    CP 4
    RET NC
    LD A, 8
    LD E, 5
    CALL WRTPSG
    RET

UA_BGM_Q:
    CALL PSG_SILENCE_BGM
    RET

UA_NEXT_NOTE:
    LD A, 12
    LD (BGM_TICK), A
    LD A, (BGM_POS)
    LD B, A
    INC A
    AND 0x0F
    LD (BGM_POS), A

    LD E, B
    LD D, 0
    LD HL, BGM_LEAD
    ADD HL, DE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, 0
    CALL WRTPSG
    LD A, 1
    LD E, D
    CALL WRTPSG
    LD A, 8
    LD E, 7
    CALL WRTPSG

    LD E, B
    LD D, 0
    LD HL, BGM_BASS
    ADD HL, DE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, D
    OR E
    JR Z, UA_BASS_OFF
    LD A, 2
    CALL WRTPSG
    LD A, 3
    LD E, D
    CALL WRTPSG
    LD A, 9
    LD E, 5
    CALL WRTPSG
    RET
UA_BASS_OFF:
    LD A, 9
    LD E, 0
    CALL WRTPSG
    RET

; ============================================================================
; STRINGS & MUSIC DATA (8-in-1 NOVA: RUNE MATRIX Series)
; ============================================================================
STR_TITLE_LOGO:   DB 0x0C, "  NOVA: MATRIX 25  ", 0x0C, 0
STR_TITLE_SUB:    DB "8-IN-1 5X5 RUNE PUZZLES", 0
STR_MENU_M0:      DB "1.ONE-STROKE", 0
STR_MENU_M1:      DB "2.RUNE LINK ", 0
STR_MENU_M2:      DB "3.CIRCUIT   ", 0
STR_MENU_M3:      DB "4.TOGGLE    ", 0
STR_MENU_M4:      DB "5.ICE SLIDE ", 0
STR_MENU_M5:      DB "6.2D RUBIK  ", 0
STR_MENU_M6:      DB "7.SAME RUNE ", 0
STR_MENU_M7:      DB "8.2048      ", 0
STR_T_STG:        DB "STAGE   /   (Q/E:STAGE)", 0

STR_RULE_M0:      DB "1-STROKE: 1->N & ALL 25!    ", 0
STR_RULE_M1:      DB "LINK PAIRS 1-5, FILL ALL 25!", 0
STR_RULE_M2:      DB "ROTATE PIPES TO POWER ALL 25", 0
STR_RULE_M3:      DB "LIGHTS OUT: TURN ALL OFF!   ", 0
STR_RULE_M4:      DB "SLIDE ON ICE TO GOLD STAR!  ", 0
STR_RULE_M5:      DB "SHIFT ROWS/COLS: SORT 1-5!  ", 0
STR_RULE_M6:      DB "CLEAR GROUPS OF 2+ RUNES!   ", 0
STR_RULE_M7:      DB "SLIDE & MERGE TO REACH 2048!", 0
RULE_STR_TBL:
    DW STR_RULE_M0, STR_RULE_M1, STR_RULE_M2, STR_RULE_M3
    DW STR_RULE_M4, STR_RULE_M5, STR_RULE_M6, STR_RULE_M7

STR_TITLE_PROMPT: DB 0x88, ":START  ", 0x8A, ":MEDAL  ", 0x89, ":PASS", 0
STR_CREDIT_1:     DB "(C)2026 BRAIN CATALYST", 0
STR_CREDIT_2:     DB "TAK.H / ALL RIGHTS RESERVED.", 0

STR_HDR_L:        DB "STAGE ", 0
STR_HDR_M0:       DB 0x0C, "NOVA:1-STROKE", 0x0C, 0
STR_HDR_M1:       DB 0x0C, "NOVA:RUNELINK", 0x0C, 0
STR_HDR_M2:       DB 0x0C, "NOVA:CIRCUIT ", 0x0C, 0
STR_HDR_M3:       DB 0x0C, "NOVA:TOGGLE  ", 0x0C, 0
STR_HDR_M4:       DB 0x0C, "NOVA:ICESLIDE", 0x0C, 0
STR_HDR_M5:       DB 0x0C, "NOVA:2DRUBIK ", 0x0C, 0
STR_HDR_M6:       DB 0x0C, "NOVA:SAMERUNE", 0x0C, 0
STR_HDR_M7:       DB 0x0C, "NOVA:2048    ", 0x0C, 0
HDR_STR_TBL:
    DW STR_HDR_M0, STR_HDR_M1, STR_HDR_M2, STR_HDR_M3
    DW STR_HDR_M4, STR_HDR_M5, STR_HDR_M6, STR_HDR_M7
STR_BHDR_0:       DB 0x0C, "NOVA:2048-256", 0x0C, 0
STR_BHDR_1:       DB 0x0C, "NOVA:2048-512", 0x0C, 0
STR_BHDR_2:       DB 0x0C, "NOVA:2048-1K ", 0x0C, 0
STR_BHDR_3:       DB 0x0C, "NOVA:2048-2K ", 0x0C, 0
BIT_HDR_TBL:
    DW STR_BHDR_0, STR_BHDR_1, STR_BHDR_2, STR_BHDR_3
STR_HDR_R:        DB "/25", 0
STR_HDR_R8:       DB "/08", 0
STR_HDR_R9:       DB "/09", 0
STR_HDR_R10:      DB "/10", 0
STR_HDR_R11:      DB "/11", 0
T2048_HDR_RTBL:
    DW STR_HDR_R8, STR_HDR_R9, STR_HDR_R10, STR_HDR_R11
T2048_VAL_STRS:
    DB "   2", 0, "   4", 0, "   8", 0, "  16", 0, "  32", 0, "  64", 0
    DB " 128", 0, " 256", 0, " 512", 0, "1024", 0, "2048", 0

STR_SIDE_NEXT:    DB "NEXT", 0
STR_SIDE_PAIR:    DB "LINK", 0
STR_SIDE_PWR:     DB "POWR", 0
STR_SIDE_OFF:     DB "OFF ", 0
STR_SIDE_GOAL:    DB "GOAL", 0
STR_SIDE_SORT:    DB "SORT", 0
STR_SIDE_DONE:    DB "DONE", 0
STR_SIDE_RANK:    DB "MAX ", 0
SIDE_LBL_TBL:
    DW STR_SIDE_NEXT, STR_SIDE_PAIR, STR_SIDE_PWR, STR_SIDE_OFF
    DW STR_SIDE_GOAL, STR_SIDE_SORT, STR_SIDE_DONE, STR_SIDE_RANK

STR_SIDE_MODE:    DB "MODE", 0
STR_M0_SHORT:     DB "1-ST", 0
STR_M1_SHORT:     DB "LINK", 0
STR_M2_SHORT:     DB "CIRC", 0
STR_M3_SHORT:     DB "TOGL", 0
STR_M4_SHORT:     DB "ICE ", 0
STR_M5_SHORT:     DB "RUBK", 0
STR_M6_SHORT:     DB "SAME", 0
STR_M7_SHORT:     DB "2048", 0
MODE_SHORT_TBL:
    DW STR_M0_SHORT, STR_M1_SHORT, STR_M2_SHORT, STR_M3_SHORT
    DW STR_M4_SHORT, STR_M5_SHORT, STR_M6_SHORT, STR_M7_SHORT

STR_SIDE_MOVE:    DB "MOVE", 0
STR_SIDE_CLR:     DB "CLEAR", 0
STR_SIDE_RUNE:    DB "RUNES", 0
STR_SIDE_BGM:     DB "BGM", 0
STR_ON:           DB "ON ", 0
STR_OFF:          DB "OFF", 0

; Row 22 Ornate Action Bars
STR_KEYBAR_OS:
    DB 0x88, 0x9D, 0x98, 0x92, 0x99, " "
    DB 0x89, 0x9A, 0x93, 0x9C, 0x9A, 0x9E, " "
    DB 0x8A, 0x95, 0x96, 0x98, 0x9C, " "
    DB 0x8B, 0x8C, 0x9B, 0x9C, 0x94, " "
    DB 0x8D, 0x91, 0x94, 0x97, 0

STR_KEYBAR_LK:
    DB 0x88, 0x92, 0x9A, 0x90, 0x94, " "
    DB 0x8F, 0x9D, 0x98, 0x92, 0x99, " "
    DB 0x89, 0x9A, 0x93, 0x9C, 0x9A, 0x9E, " "
    DB 0x8B, 0x8C, 0x9B, 0x9C, 0x94, " "
    DB 0x8D, 0x91, 0x94, 0x97, 0

STR_KEYBAR_CC:
    DB 0x88, 0x9C, 0x9D, 0x9A, 0x98, " "
    DB 0x8F, 0x90, 0x98, 0x9C, 0x96, " "
    DB 0x89, 0x9A, 0x93, 0x9C, 0x9A, 0x9E, " "
    DB 0x8B, 0x8C, 0x9B, 0x9C, 0x94, " "
    DB 0x8D, 0x91, 0x94, 0x97, 0

; Generic Action Bar for Modes 3..7: (Z)ACT (X)SUB (R)RETRY (Q)(E)STG (M)BGM
STR_KEYBAR_EX:
    DB 0x88, 0x90, 0x9F, 0x9C, "  "
    DB 0x8F, 0x9B, 0x9D, 0x91, "  "
    DB 0x89, 0x9A, 0x93, 0x9C, 0x9A, 0x9E, " "
    DB 0x8B, 0x8C, 0x9B, 0x9C, 0x94, " "
    DB 0x8D, 0x91, 0x94, 0x97, 0

KEYBAR_STR_TBL:
    DW STR_KEYBAR_OS, STR_KEYBAR_LK, STR_KEYBAR_CC, STR_KEYBAR_EX
    DW STR_KEYBAR_EX, STR_KEYBAR_EX, STR_KEYBAR_EX, STR_KEYBAR_EX

STR_HINT_OS:      DB 0x0C, "HINT: LINK 1->N & ALL 25!", 0
STR_HINT_LK:      DB 0x0C, "Z:GRAB NUMBER  ESC:TITLE ", 0
STR_HINT_CC:      DB 0x0C, "Z:ROTATE CW  X:CCW  ESC  ", 0
STR_HINT_TG:      DB 0x0C, "Z:TOGGLE CROSS  ESC:TITLE", 0
STR_HINT_IC:      DB 0x0C, "ARROWS:SLIDE   ESC:TITLE ", 0
STR_HINT_RB:      DB 0x0C, "Z:ROW->  X:COL-DN  ESC   ", 0
STR_HINT_SM:      DB 0x0C, "Z:CLEAR 2+ GROUP  ESC    ", 0
STR_HINT_MG:      DB 0x0C, "ARROWS:SLIDE  Q/E:GOAL   ", 0
HINT_STR_TBL:
    DW STR_HINT_OS, STR_HINT_LK, STR_HINT_CC, STR_HINT_TG
    DW STR_HINT_IC, STR_HINT_RB, STR_HINT_SM, STR_HINT_MG

STR_BHINT_0:      DB 0x0C, "ARROWS:SLIDE  Q/E:GOAL   ", 0
STR_BHINT_1:      DB 0x0C, "ARROWS:SLIDE  Q/E:GOAL   ", 0
STR_BHINT_2:      DB 0x0C, "ARROWS:SLIDE  Q/E:GOAL   ", 0
STR_BHINT_3:      DB 0x0C, "ARROWS:SLIDE  Q/E:GOAL   ", 0
BIT_HINT_TBL:
    DW STR_BHINT_0, STR_BHINT_1, STR_BHINT_2, STR_BHINT_3

STR_MSG_OS0:      DB "NOVA: TRACE ALL 25 RUNES!", 0
STR_MSG_LK0:      DB "NOVA: LINK ALL PAIRS!    ", 0
STR_MSG_CC0:      DB "NOVA: POWER ALL 25 RUNES!", 0
STR_MSG_TG0:      DB "NOVA: TURN ALL RUNES OFF!", 0
STR_MSG_IC0:      DB "NOVA: SLIDE TO GOLD STAR!", 0
STR_MSG_RB0:      DB "NOVA: SORT ROWS 1 TO 5!  ", 0
STR_MSG_SM0:      DB "NOVA: CLEAR ALL 25 RUNES!", 0
STR_MSG_MG0:      DB "NOVA: MERGE TILES TO 256!", 0
STR_BMSG_1:       DB "NOVA: MERGE TILES TO 512!", 0
STR_BMSG_2:       DB "NOVA: MERGE TILES TO 1024", 0
STR_BMSG_3:       DB "NOVA: MERGE TILES TO 2048", 0
BIT_MSG0_TBL:
    DW STR_MSG_MG0, STR_BMSG_1, STR_BMSG_2, STR_BMSG_3
MSG0_STR_TBL:
    DW STR_MSG_OS0, STR_MSG_LK0, STR_MSG_CC0, STR_MSG_TG0
    DW STR_MSG_IC0, STR_MSG_RB0, STR_MSG_SM0, STR_MSG_MG0

STR_MSG_1:        DB "NOVA: FOLLOW NUMBER ORDER!", 0
STR_MSG_2:        DB "NOVA: FILL ALL 25 FIRST! ", 0
STR_MSG_3:        DB "STAGE CLEAR! PRESS ", 0x88, "/SPC ", 0
STR_MSG_4:        DB "NOVA: FOLLOW FLASH RUNE! ", 0
STR_MSG_5:        DB "TIME REWOUND (1 STEP)!   ", 0
STR_MSG_NOMOVE:   DB "NO MOVES! PRESS R RETRY! ", 0

MSG_TABLE:
    DW STR_MSG_OS0, STR_MSG_1, STR_MSG_2, STR_MSG_3, STR_MSG_4, STR_MSG_5, STR_MSG_MEDAL, STR_MSG_NOMOVE

BGM_LEAD:
    DW 428, 381, 320, 285, 254, 285, 320, 381
    DW 480, 428, 381, 320, 285, 320, 381, 428
BGM_BASS:
    DW 856, 0, 856, 0, 640, 0, 640, 0
    DW 960, 0, 856, 0, 640, 0, 856, 0

; ============================================================================
; INCLUDED EXTRA MODES, META SYSTEMS, ASSETS & 8-IN-1 STAGE BANKS
; ============================================================================
    INCLUDE "modes_extra.asm"
    INCLUDE "meta_systems.asm"
    INCLUDE "../build/assets_data.inc"
    INCLUDE "../build/puzzles_data.inc"

ROM_END:
    DS 0xC000 - ROM_END, 0xFF
