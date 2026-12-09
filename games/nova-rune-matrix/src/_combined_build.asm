; =============================================================================
; NOVA: RUNE MATRIX — MSX1 Isometric 25-Bit XOR Tactical Puzzle & Survival ROM
; Target Hardware : MSX1 Standard (Z80A @ 3.58MHz / TMS9918A SCREEN 1 / AY-3-8910 / 16KB RAM)
; Cartridge Format: 32KB Standard Plain ROM ($4000 - $BFFF, Page 1 & 2)
; =============================================================================
; Complete Specification Implementation:
;   1. SCREEN 1 (256x192, 32x24 tiles, single 256-char PGT at $0000, 32-byte CT at $2000,
;      Name Table at $1800, SAT at $1B00, SPT at $3800), 100% English UI.
;   2. 25-Bit Board Model (uint32_t LE in RAM), 12 Line Clear Masks (5 Horizontal, 5 Vertical,
;      2 Diagonal), 5 Piece Types / 18 Rotation Forms in 3x3 local bounding box.
;   3. Strict Turn Resolution Flow:
;      a) board ^= piece_mask
;      b) board |= anchor_mask
;      c) Simultaneous 12-line detection (clear_mask, lines_cleared)
;      d) Flash animation & board &= ~clear_mask; board |= anchor_mask
;      e) Imp Banish Check (Endless Mode: (clear_mask & enemy_bit) != 0)
;   4. Puzzle Mode (30 DFS-verified stages):
;      - 3..6 open hand cards, free card selection (C / TAB), 90-deg form rotation (X / M / Joy2),
;      - 6-deep Undo stack (U / BS), instant Retry (R), Sealed Pillars (blocked_mask) &
;      - Eternal Flames (anchor_mask), Stage Clear (board == anchor_mask) & Failed prompts.
;   5. Endless Survival Mode:
;      - CURRENT / NEXT / STOCK (1-per-turn swap via X / M / Joy2),
;      - MOVES counter (Start 10, Cap 20; -1 per turn; Single +1/100pt, Double +3/400pt,
;        Triple +6/1200pt, Quad +12/5000pt, All Clear +3/2000pt, Imp Banished +2/500pt),
;      - Imp AI: Spawns every 4th turn (max 2 on board) on empty outer perimeter (16 cells),
;        moves 1 orthogonal step after each player turn and XOR-inverts destination rune!
;   6. Hardware Sprites & VSYNC Rotation:
;      - Sprites #0..#2: 16x16 Cursor Preview (Cyan=Turn ON, Magenta=Toggle OFF, Red/Blink=Invalid)
;      - Sprites #3..#4: 16x16 Imps (2-frame wing animation + VSYNC attribute swap between
;        #3 and #4 every frame to prevent 5th-sprite dropout on a shared scanline).
; =============================================================================

VDP_DATA        EQU $98
VDP_CTRL        EQU $99
PSG_REG         EQU $A0
PSG_WR          EQU $A1
PSG_RD          EQU $A2

; MSX BIOS Entry Points
RSLREG          EQU $0138
ENASLT          EQU $0024
SNSMAT          EQU $0141
GTSTCK          EQU $00D5
GTTRIG          EQU $00D8

; VRAM Layout (SCREEN 1, 16KB VRAM)
VRAM_PGT        EQU $0000       ; Pattern Generator Table ($0000..$07FF: 256 chars x 8 bytes)
VRAM_NAMETBL    EQU $1800       ; Pattern Name Table ($1800..$1AFF: 32x24 = 768 bytes)
VRAM_SAT        EQU $1B00       ; Sprite Attribute Table ($1B00..$1B7F: 32 x 4 bytes)
VRAM_CT         EQU $2000       ; Color Table ($2000..$201F: 32 bytes, 1 byte per 8 chars)
VRAM_SPT        EQU $3800       ; Sprite Pattern Generator Table ($3800..$3FFF)

; Input Bitmasks (VAR_INPUT / VAR_INPUT_EDGE)
IN_UP           EQU $01         ; Up    -> logical y - 1 (screen Top-Left)
IN_DOWN         EQU $02         ; Down  -> logical y + 1 (screen Bottom-Right)
IN_LEFT         EQU $04         ; Left  -> logical x - 1 (screen Bottom-Left)
IN_RIGHT        EQU $08         ; Right -> logical x + 1 (screen Top-Right)
IN_BTN_A        EQU $10         ; SPACE / Z / Joy Btn 1 -> Place piece / Confirm
IN_BTN_B        EQU $20         ; X / M / SHIFT / Joy Btn 2 -> Rotate (Puzzle) / Stock Swap (Endless)
IN_KEY_C        EQU $40         ; C / TAB -> Cycle Hand Selection (Puzzle)
IN_KEY_U        EQU $80         ; U / BS  -> Undo 1 Move (Puzzle)

; Auxiliary Input Bitmask (VAR_INPUT_AUX / VAR_INPUT_AUX_EDGE)
AUX_KEY_R       EQU $01         ; R -> Retry Stage (Puzzle) / Restart
AUX_KEY_ESC     EQU $02         ; ESC -> Return to Title Screen

; Game States (VAR_STATE)
STATE_TITLE     EQU 0           ; Title Screen & Mode / Stage Selection
STATE_PLAY      EQU 1           ; Active Gameplay (Puzzle or Endless)
STATE_FLASH     EQU 2           ; Line Clear Flash Animation (16 frames)
STATE_STAGE_CLR EQU 3           ; Puzzle Mode Stage Clear Banner
STATE_GAMEOVER  EQU 4           ; Endless Mode Game Over / All 30 Stages Conquered

; Game Modes (VAR_MODE)
MODE_PUZZLE     EQU 0           ; Puzzle Mode (30 Stages)
MODE_ENDLESS    EQU 1           ; Endless Survival Mode

; Isometric Tile Base Characters (each cell state uses 4 consecutive chars: TL, TR, BL, BR)
TILE_ISO_UNLIT  EQU 128         ; Group 16: Light Blue on Dark Blue (0x54)
TILE_ISO_LIT    EQU 136         ; Group 17: Cyan on Dark Blue (0x74)
TILE_ISO_ANCHOR EQU 144         ; Group 18: Light Yellow on Dark Red (0xB6)
TILE_ISO_PILLAR EQU 152         ; Group 19: Gray on Black (0xE1, +8px column)
TILE_ISO_FLASH  EQU 160         ; Group 20: White on Cyan (0xF7)

; Sprite Pattern Indices (16x16 mode: pattern index = slot * 4)
SPR_PAT_ON              EQU 0   ; Hollow diamond ring (turns unlit cell ON -> Cyan)
SPR_PAT_OFF             EQU 4   ; Crossed diamond ring (toggles lit cell OFF -> Magenta)
SPR_PAT_INVALID         EQU 8   ; Invalid / Blocked cross marker (Red / Gray)
SPR_PAT_IMP0            EQU 12  ; Imp Wings Up
SPR_PAT_IMP1            EQU 16  ; Imp Wings Down
SPR_PAT_NOVA_GOLD_IDLE  EQU 20  ; NOVA 16x16 Gold/Ivory Overlay (Idle: Tiara, Face, Brooch, Belt)
SPR_PAT_NOVA_CYAN_IDLE  EQU 24  ; NOVA 16x16 Cyan/Emerald Overlay (Idle: Tiara Gem, 3-Color Eyes, Brooch Gem)
SPR_PAT_NOVA_GOLD_CAST  EQU 28  ; NOVA 16x16 Gold/Ivory Overlay (Staff-Swing Cast)
SPR_PAT_NOVA_CYAN_CAST  EQU 32  ; NOVA 16x16 Cyan/Emerald Overlay (Staff-Swing Cast)
SPR_PAT_NOVA_GOLD_WINK  EQU 36  ; NOVA 16x16 Gold/Ivory Overlay (1-Line Clear: Wink Smile ^ v o & Cheer)
SPR_PAT_NOVA_CYAN_WINK  EQU 40  ; NOVA 16x16 Cyan/Emerald Overlay (1-Line Clear: Wink Smile ^ v o & Cheer)
SPR_PAT_NOVA_GOLD_JOY   EQU 44  ; NOVA 16x16 Gold/Ivory Overlay (Multi-Line & Stage Clear: Beaming Banzai ^ v ^)
SPR_PAT_NOVA_CYAN_JOY   EQU 48  ; NOVA 16x16 Cyan/Emerald Overlay (Multi-Line & Stage Clear: Beaming Banzai ^ v ^)
SPR_PAT_NOVA_GOLD_LEFT  EQU 52  ; NOVA 16x16 Gold/Ivory Overlay (1-Time Turn 90-deg Left Profile)
SPR_PAT_NOVA_CYAN_LEFT  EQU 56  ; NOVA 16x16 Cyan/Emerald Overlay (1-Time Turn 90-deg Left Profile)
SPR_PAT_NOVA_GOLD_RIGHT EQU 60  ; NOVA 16x16 Gold/Ivory Overlay (1-Time Turn 270-deg Right Profile)
SPR_PAT_NOVA_CYAN_RIGHT EQU 64  ; NOVA 16x16 Cyan/Emerald Overlay (1-Time Turn 270-deg Right Profile)

; TMS9918A Color Codes
COL_TRANS       EQU 0
COL_BLACK       EQU 1
COL_MED_GREEN   EQU 2
COL_LGT_GREEN   EQU 3
COL_DRK_BLUE    EQU 4
COL_LGT_BLUE    EQU 5
COL_DRK_RED     EQU 6
COL_CYAN        EQU 7
COL_MED_RED     EQU 8
COL_LGT_RED     EQU 9
COL_DRK_YELLOW  EQU 10
COL_LGT_YELLOW  EQU 11
COL_DRK_GREEN   EQU 12
COL_MAGENTA     EQU 13
COL_GRAY        EQU 14
COL_WHITE       EQU 15

; Sound Effect IDs (VAR_SFX_ID)
SFX_NONE        EQU 0
SFX_CURSOR      EQU 1
SFX_ROTATE      EQU 2
SFX_PLACE       EQU 3
SFX_CLEAR_1     EQU 4
SFX_CLEAR_MULTI EQU 5
SFX_IMP_BANISH  EQU 6
SFX_IMP_MOVE    EQU 7
SFX_STAGE_CLEAR EQU 8
SFX_ERROR       EQU 9
SFX_GAMEOVER    EQU 10
SFX_UNDO        EQU 11

; =============================================================================
; RAM Workspace ($C000 - $C7FF = 2KB, well within 16KB MSX1 Main RAM)
; =============================================================================
RAM_NAMETBL     EQU $C000       ; 768 bytes ($C000..$C2FF): Shadow Pattern Name Table (32x24)
RAM_SAT         EQU $C300       ; 128 bytes ($C300..$C37F): Shadow Sprite Attribute Table (32x4)
RAM_UNDO_STACK  EQU $C380       ; 48 bytes  ($C380..$C3AF): 6 entries x 8 bytes:
                                ;   +0..+3: board (uint32_t)
                                ;   +4    : used_hand_mask (uint8_t)
                                ;   +5    : selected_hand_idx (uint8_t)
                                ;   +6    : moves_done (uint8_t)
                                ;   +7    : current_form (uint8_t)

; Core 25-Bit Board Masks (32-bit Little-Endian uint32_t)
VAR_BOARD       EQU $C400       ; 4 bytes: Active 25-bit board state
VAR_BLOCKED     EQU $C404       ; 4 bytes: Sealed Pillar mask (blocked_mask)
VAR_ANCHOR      EQU $C408       ; 4 bytes: Eternal Flame mask (anchor_mask)
VAR_CLEAR_MASK  EQU $C40C       ; 4 bytes: Detected 5-in-a-row line clear mask
VAR_PIECE_MASK  EQU $C410       ; 4 bytes: Current cursor piece 25-bit mask
VAR_ENEMY_MASK  EQU $C414       ; 4 bytes: Active Imp 25-bit mask (Endless Mode)
VAR_TMP_MASK    EQU $C418       ; 4 bytes: Temporary 32-bit mask scratch

; General Game State & Input Variables
VAR_STATE       EQU $C420       ; Current STATE_*
VAR_MODE        EQU $C421       ; 0 = MODE_PUZZLE, 1 = MODE_ENDLESS
VAR_FRAME       EQU $C422       ; 60Hz frame counter
VAR_NT_DIRTY    EQU $C423       ; 1 = Flush RAM_NAMETBL (768B) to VRAM on VBlank
VAR_INPUT       EQU $C424       ; Current directional + button state
VAR_INPUT_PREV  EQU $C425       ; Previous frame input state
VAR_INPUT_EDGE  EQU $C426       ; Rising-edge input state
VAR_INPUT_AUX   EQU $C427       ; Current aux keys (R / ESC)
VAR_AUX_PREV    EQU $C428       ; Previous aux keys
VAR_AUX_EDGE    EQU $C429       ; Rising-edge aux keys
VAR_RNG_SEED    EQU $C42A       ; 16-bit LFSR random seed ($C42A..$C42B)
VAR_TITLE_CUR   EQU $C42C       ; Title menu cursor (0 = PUZZLE, 1 = ENDLESS)
VAR_STAGE_IDX   EQU $C42D       ; Current Puzzle stage index (0..29 -> Stage 1..30)

; Cursor & Active Piece Variables
VAR_CUR_X       EQU $C430       ; Cursor logical X (0..4)
VAR_CUR_Y       EQU $C431       ; Cursor logical Y (0..4)
VAR_CUR_PID     EQU $C432       ; Current active piece ID (0..4)
VAR_CUR_FORM    EQU $C433       ; Current active form index (0..17)
VAR_CUR_VALID   EQU $C434       ; 1 = All 3 cells in 0..4 and not hitting blocked_mask
VAR_PT0_CELL    EQU $C435       ; Cell index 0..24 of cursor point 0 ($FF if out of bounds)
VAR_PT1_CELL    EQU $C436       ; Cell index 0..24 of cursor point 1 ($FF if out of bounds)
VAR_PT2_CELL    EQU $C437       ; Cell index 0..24 of cursor point 2 ($FF if out of bounds)

; Puzzle Mode Hand & Undo State
VAR_HAND_COUNT  EQU $C438       ; Total hand cards N for this stage (3..6)
VAR_HAND_PIECES EQU $C439       ; 6 bytes ($C439..$C43E): Piece ID (0..4) of each hand slot
VAR_HAND_USED   EQU $C43F       ; Bitmask (bits 0..5) of used hand cards
VAR_HAND_SEL    EQU $C440       ; Currently selected hand slot index (0..N-1)
VAR_MOVES_DONE  EQU $C441       ; Number of pieces placed so far in current puzzle stage
VAR_PUZ_FAILED  EQU $C442       ; 1 = All hand cards used & board != anchor_mask

; Endless Mode State
VAR_END_CUR_FRM EQU $C444       ; Endless CURRENT form (0..17)
VAR_END_NXT_FRM EQU $C445       ; Endless NEXT form (0..17)
VAR_END_STK_FRM EQU $C446       ; Endless STOCK form (0..17, or $FF if empty)
VAR_STK_SWAPPED EQU $C447       ; 1 = Already used STOCK swap on this turn
VAR_MOVES_LEFT  EQU $C448       ; Remaining MOVES (Init 10, Max 20, 0 = Game Over)
VAR_TURN_COUNT  EQU $C449       ; 16-bit turn counter ($C449..$C44A)
VAR_LINES_TOTAL EQU $C44B       ; 16-bit total lines cleared ($C44B..$C44C)
VAR_SCORE_BCD   EQU $C44D       ; 6 bytes ($C44D..$C452): 6-digit score (1 byte per digit 0..9, MSB first!)
VAR_LINES_TURN  EQU $C453       ; Lines cleared on the current turn (0..12)
VAR_IMPS_KILLED EQU $C454       ; Imps banished on the current turn (0..2)
VAR_FLASH_TMR   EQU $C455       ; Animation timer for line clear flash / stage clear banner
VAR_CAST_TMR    EQU $C456       ; NOVA staff full-swing cast timer (12..1 -> 0)

; Imp AI State (Max 2 active Imps on board)
VAR_IMP0_ACTIVE EQU $C458       ; 1 = Imp 0 is alive on board
VAR_IMP0_CELL   EQU $C459       ; Imp 0 cell index (0..24)
VAR_IMP1_ACTIVE EQU $C45A       ; 1 = Imp 1 is alive on board
VAR_IMP1_CELL   EQU $C45B       ; Imp 1 cell index (0..24)

; Sound & Music Engine State
VAR_SFX_ID      EQU $C460       ; Active SFX ID
VAR_SFX_TMR     EQU $C461       ; Active SFX frame counter
VAR_BGM_TICK    EQU $C462       ; BGM tempo sub-tick counter
VAR_BGM_STEP    EQU $C463       ; BGM note index (0..31)
VAR_BGM_MUTE    EQU $C464       ; 0 = BGM ON

; Scratch Registers in RAM
TMP_B0          EQU $C470
TMP_B1          EQU $C471
TMP_B2          EQU $C472
TMP_B3          EQU $C473
TMP_W0          EQU $C474       ; 2 bytes
TMP_W1          EQU $C476       ; 2 bytes
TMP_CAND_LIST   EQU $C478       ; 16 bytes ($C478..$C487): Candidate cells for Imp spawn/move

; =============================================================================
; MSX ROM Header at $4000
; =============================================================================
    ORG $4000
    DB "AB"
    DW rom_init
    DW 0, 0, 0, 0, 0, 0

; =============================================================================
; Boot & Hardware Initialization
; =============================================================================
rom_init:
    DI
    LD SP, $F380

    ; Map Page 2 ($8000-$BFFF) to the same cartridge slot as Page 1 ($4000-$7FFF)
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD B, 0
    LD HL, $FCC1
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    INC HL
    INC HL
    INC HL
    INC HL
    LD A, (HL)
    AND $0C
    OR C
    LD H, $80
    CALL ENASLT

    DI
    CALL psg_Silence

    ; Clear RAM Workspace ($C000..$C7FF)
    LD HL, $C000
    LD DE, $C001
    LD BC, $07FF
    LD (HL), 0
    LDIR

    ; Initialize Non-Zero RNG Seed
    LD HL, $A53C
    LD (VAR_RNG_SEED), HL

    ; Initialize TMS9918A VDP to SCREEN 1 (256x192, 32x24 tiles, 16x16 sprites)
    CALL vdp_InitScreen1

    ; Enter Title Screen State
    CALL enter_TitleState

    EI

; =============================================================================
; Main 60Hz VSYNC Loop
; =============================================================================
main_loop:
    EI
    HALT
    DI

    ; 1. Flush Sprite Attribute Table (32B) & Dirty Name Table (768B) together right after VBlank!
    CALL vdp_FlushVBlank
    CALL vdp_FlushNameTableIfDirty

    ; 2. Advance 60Hz Frame Counter & Stir RNG
    LD HL, VAR_FRAME
    INC (HL)
    CALL rng_Stir

    ; 3. Read Keyboard + Joystick 1 Input
    CALL input_Read

    ; 4. Update PSG BGM & Sound Effects
    CALL sound_Update

    ; 5. Dispatch Current Game State
    LD A, (VAR_STATE)
    CP STATE_TITLE
    JP Z, update_TitleState
    CP STATE_PLAY
    JP Z, update_PlayState
    CP STATE_FLASH
    JP Z, update_FlashState
    CP STATE_STAGE_CLR
    JP Z, update_StageClearState
    JP update_GameOverState

; =============================================================================
; TMS9918A VDP Initialization (SCREEN 1) & Fast VBlank DMA
; =============================================================================
vdp_SetReg:
    OUT (VDP_CTRL), A
    LD A, E
    OR $80
    OUT (VDP_CTRL), A
    RET

vdp_SetWriteAddr:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    AND $3F
    OR $40
    OUT (VDP_CTRL), A
    RET

vdp_WriteBlock:
    EX DE, HL
    CALL vdp_SetWriteAddr
    EX DE, HL
.loop:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .loop
    RET

vdp_FillVRAM:
    CALL vdp_SetWriteAddr
.loop:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .loop
    RET

vdp_InitScreen1:
    ; Clear all 16KB VRAM first
    LD HL, $0000
    LD BC, $4000
    LD D, $00
    CALL vdp_FillVRAM

    ; Configure TMS9918A Registers for SCREEN 1:
    ; R0 = $00 (M3=0, External VDP off)
    XOR A
    LD E, 0
    CALL vdp_SetReg
    ; R1 = $E2 (16KB VRAM, Display ON, VBlank IRQ ON, M1=0, M2=0, 16x16 Sprites, Mag=0)
    LD A, $E2
    LD E, 1
    CALL vdp_SetReg
    ; R2 = $06 (Name Table at $1800 = 6 * $0400)
    LD A, $06
    LD E, 2
    CALL vdp_SetReg
    ; R3 = $80 (Color Table at $2000 = $80 * $0040)
    LD A, $80
    LD E, 3
    CALL vdp_SetReg
    ; R4 = $00 (Pattern Generator Table at $0000 = 0 * $0800)
    XOR A
    LD E, 4
    CALL vdp_SetReg
    ; R5 = $36 (Sprite Attribute Table at $1B00 = $36 * $0080)
    LD A, $36
    LD E, 5
    CALL vdp_SetReg
    ; R6 = $07 (Sprite Pattern Generator Table at $3800 = 7 * $0800)
    LD A, $07
    LD E, 6
    CALL vdp_SetReg
    ; R7 = $F1 (Foreground White, Backdrop Black)
    LD A, $F1
    LD E, 7
    CALL vdp_SetReg

    ; Upload 2048-byte Pattern Generator Table to $0000
    LD HL, PGT_DATA
    LD DE, VRAM_PGT
    LD BC, 2048
    CALL vdp_WriteBlock

    ; Upload 32-byte Color Table to $2000
    LD HL, CT_DATA
    LD DE, VRAM_CT
    LD BC, 32
    CALL vdp_WriteBlock

    ; Upload 576-byte Sprite Pattern Table (18 x 16x16 patterns) to $3800
    LD HL, SPT_DATA
    LD DE, VRAM_SPT
    LD BC, 576
    CALL vdp_WriteBlock

    ; Hide board sprites (#0..#4) initially while keeping NOVA overlay slots (#5..#6) ready
    CALL spr_HideAll
    RET

vdp_FlushVBlank:
    ; Read VDP Status Register to acknowledge VBlank interrupt
    IN A, (VDP_CTRL)

    ; Always flush 7 active hardware sprites (#0..#4 board + #5..#6 NOVA overlay) + #7 $D0 terminator (32 bytes)
    LD HL, VRAM_SAT
    CALL vdp_SetWriteAddr
    LD HL, RAM_SAT
    LD B, 32
.sat_loop:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DJNZ .sat_loop
    RET

; Flush Shadow Name Table (768 bytes) to VRAM immediately when VAR_NT_DIRTY == 1
; (Safe during active display because LD A,(HL) / OUT ($98),A / INC HL / DEC DE / LD A,D / OR E / JR NZ is 49 T-states > 29 T-states)
vdp_FlushNameTableIfDirty:
    LD A, (VAR_NT_DIRTY)
    OR A
    RET Z
    XOR A
    LD (VAR_NT_DIRTY), A

    LD HL, VRAM_NAMETBL
    CALL vdp_SetWriteAddr
    LD HL, RAM_NAMETBL
    LD DE, 768
.nt_loop:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC DE
    LD A, D
    OR E
    JR NZ, .nt_loop
    RET

; =============================================================================
; Keyboard & Joystick 1 Unified Input Reader (Section 4.4)
; =============================================================================
; Maps:
;   - Cursor Keys / Joystick 1 Directions -> IN_UP, IN_DOWN, IN_LEFT, IN_RIGHT
;   - Trigger A: SPACE / Z / Joy Button 1 -> IN_BTN_A
;   - Trigger B: X / M / SHIFT / Joy Button 2 -> IN_BTN_B
;   - Aux Keys : C / TAB -> IN_KEY_C
;                U / BS  -> IN_KEY_U
;                R       -> AUX_KEY_R
;                ESC     -> AUX_KEY_ESC
; =============================================================================
input_Read:
    LD A, (VAR_INPUT)
    LD (VAR_INPUT_PREV), A
    LD A, (VAR_INPUT_AUX)
    LD (VAR_AUX_PREV), A

    LD D, 0                     ; D accumulates VAR_INPUT
    LD E, 0                     ; E accumulates VAR_INPUT_AUX

    ; --- Row 8: SPACE(bit0), LEFT(bit4), UP(bit5), DOWN(bit6), RIGHT(bit7) ---
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .no_space
    SET 4, D                    ; IN_BTN_A
.no_space:
    BIT 5, B
    JR NZ, .no_up
    SET 0, D                    ; IN_UP
.no_up:
    BIT 6, B
    JR NZ, .no_down
    SET 1, D                    ; IN_DOWN
.no_down:
    BIT 4, B
    JR NZ, .no_left
    SET 2, D                    ; IN_LEFT
.no_left:
    BIT 7, B
    JR NZ, .no_right
    SET 3, D                    ; IN_RIGHT
.no_right:

    ; --- Row 5: Z(bit7), X(bit5), U(bit2), R(bit7? Wait: MSX matrix Row 4 & Row 5!) ---
    ; Let's check exact MSX International/Japanese Keyboard Matrix (SNSMAT):
    ; Row 3: C(bit0), D(bit1), E(bit2), F(bit3), G(bit4), H(bit5), I(bit6), J(bit7)
    ; Row 4: K(bit0), L(bit1), M(bit2), N(bit3), O(bit4), P(bit5), Q(bit6), R(bit7)
    ; Row 5: S(bit0), T(bit1), U(bit2), V(bit3), W(bit4), X(bit5), Y(bit6), Z(bit7)
    ; Row 6: SHIFT(bit0), CTRL(bit1), GRAPH(bit2)
    ; Row 7: ESC(bit2), TAB(bit3), STOP(bit4), BS(bit5), SELECT(bit6), RETURN(bit7)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                    ; Z -> Trigger A
    JR NZ, .no_z
    SET 4, D
.no_z:
    BIT 5, B                    ; X -> Trigger B
    JR NZ, .no_x
    SET 5, D
.no_x:
    BIT 2, B                    ; U -> Undo
    JR NZ, .no_u
    SET 7, D
.no_u:

    ; --- Row 4: M(bit2), Q(bit6), R(bit7) ---
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B                    ; M -> Trigger B
    JR NZ, .no_m
    SET 5, D
.no_m:
    BIT 7, B                    ; R -> Retry
    JR NZ, .no_r
    SET 0, E
.no_r:
    BIT 6, B                    ; Q -> Quit to Title Screen
    JR NZ, .no_q
    SET 1, E
.no_q:

    ; --- Row 3: C(bit0) ---
    LD A, 3
    CALL SNSMAT
    BIT 0, A                    ; C -> Hand Select
    JR NZ, .no_c
    SET 6, D
.no_c:

    ; --- Row 6: SHIFT(bit0) ---
    LD A, 6
    CALL SNSMAT
    BIT 0, A                    ; SHIFT -> Trigger B
    JR NZ, .no_shift
    SET 5, D
.no_shift:

    ; --- Row 7: TAB(bit3), BS(bit5) ---
    LD A, 7
    CALL SNSMAT
    LD B, A
    BIT 3, B                    ; TAB -> Hand Select
    JR NZ, .no_tab
    SET 6, D
.no_tab:
    BIT 5, B                    ; BS -> Undo
    JR NZ, .no_bs
    SET 7, D
.no_bs:

    ; --- Joystick 1 Directions (GTSTCK A=1) ---
    PUSH DE
    LD A, 1
    CALL GTSTCK
    POP DE
    OR A
    JR Z, .joy_btns
    CP 1
    JR NZ, .j_not1
    SET 0, D                    ; UP
    JR .joy_btns
.j_not1:
    CP 2
    JR NZ, .j_not2
    SET 0, D                    ; UP + RIGHT
    SET 3, D
    JR .joy_btns
.j_not2:
    CP 3
    JR NZ, .j_not3
    SET 3, D                    ; RIGHT
    JR .joy_btns
.j_not3:
    CP 4
    JR NZ, .j_not4
    SET 1, D                    ; DOWN + RIGHT
    SET 3, D
    JR .joy_btns
.j_not4:
    CP 5
    JR NZ, .j_not5
    SET 1, D                    ; DOWN
    JR .joy_btns
.j_not5:
    CP 6
    JR NZ, .j_not6
    SET 1, D                    ; DOWN + LEFT
    SET 2, D
    JR .joy_btns
.j_not6:
    CP 7
    JR NZ, .j_not7
    SET 2, D                    ; LEFT
    JR .joy_btns
.j_not7:
    CP 8
    JR NZ, .joy_btns
    SET 0, D                    ; UP + LEFT
    SET 2, D

.joy_btns:
    ; Joystick 1 Trigger 1 (GTTRIG A=1)
    PUSH DE
    LD A, 1
    CALL GTTRIG
    POP DE
    OR A
    JR Z, .joy_trig2
    SET 4, D                    ; IN_BTN_A
.joy_trig2:
    ; Joystick 1 Trigger 2 (GTTRIG A=3)
    PUSH DE
    LD A, 3
    CALL GTTRIG
    POP DE
    OR A
    JR Z, .store_input
    SET 5, D                    ; IN_BTN_B

.store_input:
    LD A, D
    LD (VAR_INPUT), A
    LD HL, VAR_INPUT_PREV
    LD B, (HL)
    LD A, B
    CPL
    AND D
    LD (VAR_INPUT_EDGE), A

    LD A, E
    LD (VAR_INPUT_AUX), A
    LD HL, VAR_AUX_PREV
    LD B, (HL)
    LD A, B
    CPL
    AND E
    LD (VAR_AUX_EDGE), A
    RET

; =============================================================================
; 16-Bit Galois LFSR Pseudo-Random Number Generator
; =============================================================================
rng_Stir:
    LD HL, (VAR_RNG_SEED)
    LD A, H
    OR L
    JR NZ, .ok
    LD HL, $A53C
.ok:
    LD A, (VAR_INPUT)
    XOR L
    LD L, A
    ADD HL, HL
    JR NC, .no_xor
    LD A, H
    XOR $B4
    LD H, A
    LD A, L
    XOR $00
    LD L, A
.no_xor:
    LD (VAR_RNG_SEED), HL
    RET

; Returns random byte in A (0..255)
rng_NextByte:
    CALL rng_Stir
    LD A, (VAR_RNG_SEED)
    LD HL, VAR_FRAME
    XOR (HL)
    RET

; Returns random form 0..19 in A
rng_NextForm18:
    PUSH BC
    CALL rng_NextByte
    LD C, 20
    ; Compute A mod 20
.mod18:
    CP C
    JR C, .got
    SUB C
    JR .mod18
.got:
    POP BC
    RET

; =============================================================================
; 32-Bit (25-Bit) Bitwise Mask Operations (Little-Endian uint32_t in RAM)
; =============================================================================
; Clear 32-bit variable at (HL)
mask32_Zero:
    XOR A
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    RET

; Copy 32-bit variable from (HL) to (DE)
mask32_Copy:
    LD BC, 4
    LDIR
    RET

; (DE) ^= (HL) (32-bit XOR)
mask32_Xor:
    LD B, 4
.loop:
    LD A, (DE)
    XOR (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .loop
    RET

; (DE) |= (HL) (32-bit OR)
mask32_Or:
    LD B, 4
.loop:
    LD A, (DE)
    OR (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .loop
    RET

; (DE) &= ~(HL) (32-bit AND NOT)
mask32_AndNot:
    LD B, 4
.loop:
    LD A, (HL)
    CPL
    LD C, A
    LD A, (DE)
    AND C
    LD (DE), A
    INC HL
    INC DE
    DJNZ .loop
    RET

; Check if ((DE) & (HL)) == 0. Returns Z=1 if zero (no overlap), Z=0 if non-zero.
mask32_TestOverlap:
    LD B, 4
    LD C, 0
.loop:
    LD A, (DE)
    AND (HL)
    OR C
    LD C, A
    INC HL
    INC DE
    DJNZ .loop
    LD A, C
    OR A
    RET

; Check if ((DE) & (HL)) == (HL). Returns Z=1 if all bits of (HL) are set in (DE)!
mask32_TestContains:
    LD B, 4
.loop:
    LD A, (DE)
    AND (HL)
    CP (HL)
    RET NZ
    INC HL
    INC DE
    DJNZ .loop
    XOR A                       ; Set Z=1
    RET

; Check if 32-bit (DE) == (HL). Returns Z=1 if equal.
mask32_Equals:
    LD B, 4
.loop:
    LD A, (DE)
    CP (HL)
    RET NZ
    INC HL
    INC DE
    DJNZ .loop
    XOR A                       ; Set Z=1
    RET

; Test if bit A (0..24) is set in 32-bit variable at (DE).
; Input: A = bit index (0..24), DE = pointer to 32-bit mask.
; Output: Z=0 (NZ) if bit is 1, Z=1 if bit is 0. Preserves BC, DE, HL.
mask32_TestBit:
    PUSH BC
    PUSH DE
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL                  ; HL = bit_idx * 4
    LD BC, CELL_BIT_MASK_TABLE
    ADD HL, BC                  ; HL -> 4-byte bit mask
    CALL mask32_TestOverlap
    POP HL
    POP DE
    POP BC
    RET

; Or bit A (0..24) into 32-bit variable at (DE). Preserves BC, DE, HL.
mask32_SetBit:
    PUSH BC
    PUSH DE
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD BC, CELL_BIT_MASK_TABLE
    ADD HL, BC
    CALL mask32_Or
    POP HL
    POP DE
    POP BC
    RET

; Xor bit A (0..24) into 32-bit variable at (DE). Preserves BC, DE, HL.
mask32_XorBit:
    PUSH BC
    PUSH DE
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD BC, CELL_BIT_MASK_TABLE
    ADD HL, BC
    CALL mask32_Xor
    POP HL
    POP DE
    POP BC
    RET

; =============================================================================
; Section 2.3: Piece Mask Computation & Placement Validation
; =============================================================================
; Uses VAR_CUR_X (0..4), VAR_CUR_Y (0..4), VAR_CUR_FORM (0..17).
; Computes:
;   - VAR_PT0_CELL, VAR_PT1_CELL, VAR_PT2_CELL (each 0..24, or $FF if out of bounds)
;   - VAR_PIECE_MASK (32-bit mask of valid points)
;   - VAR_CUR_VALID (1 if all 3 points are in [0..4]x[0..4] AND (piece_mask & blocked_mask) == 0)
; =============================================================================
cursor_UpdatePieceMask:
    ; --- Mode A: Automatically clamp (VAR_CUR_X, VAR_CUR_Y) to FORM_BOUNDS_TABLE[VAR_CUR_FORM] ---
    ; This guarantees all 3 runes of the active piece always stay 100% inside the 5x5 board!
    LD A, (VAR_CUR_FORM)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL                  ; * 4
    LD DE, FORM_BOUNDS_TABLE
    ADD HL, DE                  ; HL -> (min_bx, max_bx, min_by, max_by)

    ; Clamp VAR_CUR_X to [min_bx .. max_bx]
    LD B, (HL)                  ; B = min_bx
    INC HL
    LD C, (HL)                  ; C = max_bx
    INC HL
    LD A, (VAR_CUR_X)
    CP B
    JR NC, .x_min_ok
    LD A, B
.x_min_ok:
    CP C
    JR C, .x_max_ok
    JR Z, .x_max_ok
    LD A, C
.x_max_ok:
    LD (VAR_CUR_X), A

    ; Clamp VAR_CUR_Y to [min_by .. max_by]
    LD B, (HL)                  ; B = min_by
    INC HL
    LD C, (HL)                  ; C = max_by
    LD A, (VAR_CUR_Y)
    CP B
    JR NC, .y_min_ok
    LD A, B
.y_min_ok:
    CP C
    JR C, .y_max_ok
    JR Z, .y_max_ok
    LD A, C
.y_max_ok:
    LD (VAR_CUR_Y), A

    LD HL, VAR_PIECE_MASK
    CALL mask32_Zero

    ; Look up FORM_DELTA_TABLE + VAR_CUR_FORM * 6
    LD A, (VAR_CUR_FORM)
    LD L, A
    LD H, 0
    ADD HL, HL                  ; * 2
    LD D, H
    LD E, L
    ADD HL, HL                  ; * 4
    ADD HL, DE                  ; * 6
    LD DE, FORM_DELTA_TABLE
    ADD HL, DE                  ; HL -> 6 signed delta bytes (sdx0, sdy0, sdx1, sdy1, sdx2, sdy2)

    LD A, 1
    LD (TMP_B0), A              ; TMP_B0 = all_in_bounds flag (starts 1)

    ; Point 0
    CALL .eval_point
    LD (VAR_PT0_CELL), A
    ; Point 1
    CALL .eval_point
    LD (VAR_PT1_CELL), A
    ; Point 2
    CALL .eval_point
    LD (VAR_PT2_CELL), A

    ; Check if all 3 points were in bounds
    LD A, (TMP_B0)
    OR A
    JR Z, .invalid

    ; Check if (VAR_PIECE_MASK & VAR_BLOCKED) == 0
    LD DE, VAR_PIECE_MASK
    LD HL, VAR_BLOCKED
    CALL mask32_TestOverlap
    JR NZ, .invalid

    LD A, 1
    LD (VAR_CUR_VALID), A
    RET

.invalid:
    XOR A
    LD (VAR_CUR_VALID), A
    RET

; Helper: reads (sdx, sdy) from (HL), advances HL by 2, returns cell_idx (0..24) or $FF in A
.eval_point:
    LD A, (VAR_CUR_X)
    ADD A, (HL)                 ; x = cur_x + (dx - 1)
    INC HL
    CP 5
    JR NC, .pt_oob_x
    LD B, A                     ; B = x (0..4)

    LD A, (VAR_CUR_Y)
    ADD A, (HL)                 ; y = cur_y + (dy - 1)
    INC HL
    CP 5
    JR NC, .pt_oob_y

    ; cell_idx = y * 5 + x
    LD C, A
    ADD A, A                    ; y * 2
    ADD A, A                    ; y * 4
    ADD A, C                    ; y * 5
    ADD A, B                    ; y * 5 + x
    PUSH HL
    PUSH AF
    LD DE, VAR_PIECE_MASK
    CALL mask32_SetBit
    POP AF
    POP HL
    RET

.pt_oob_x:
    INC HL
.pt_oob_y:
    XOR A
    LD (TMP_B0), A              ; Mark out-of-bounds
    LD A, $FF
    RET

; =============================================================================
; Section 4.1: Isometric 5x5 Board Renderer (render_board_iso)
; =============================================================================
; Renders all 25 isometric cells to RAM_NAMETBL in < 1.5ms and sets VAR_NT_DIRTY=1.
; Priority order for each cell i in 0..24:
;   1. If STATE_FLASH and bit i in VAR_CLEAR_MASK -> TILE_ISO_FLASH (160..163)
;   2. Else if bit i in VAR_BLOCKED               -> TILE_ISO_PILLAR (152..155)
;   3. Else if bit i in VAR_ANCHOR                -> TILE_ISO_ANCHOR (144..147)
;   4. Else if bit i in VAR_BOARD                 -> TILE_ISO_LIT (136..139)
;   5. Else                                       -> TILE_ISO_UNLIT (128..131)
; =============================================================================
render_board_iso:
    ; Draw static outer diamond tips & 3D stone pedestal skirt first
    LD HL, OUTER_RIM_TABLE
    LD B, OUTER_RIM_COUNT
.rim_loop:
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD A, (HL)
    INC HL
    PUSH HL
    LD HL, RAM_NAMETBL
    ADD HL, DE
    LD (HL), A
    POP HL
    DJNZ .rim_loop

    ; Loop over all 25 cells (bit 0..24)
    LD C, 0                     ; C = cell index 0..24
.cell_loop:
    ; Determine tile base for cell C
    LD A, (VAR_STATE)
    CP STATE_FLASH
    JR NZ, .not_flash
    ; During flash state, blink clear_mask cells every 2 frames
    LD A, (VAR_FRAME)
    BIT 1, A
    JR NZ, .not_flash
    LD A, C
    LD DE, VAR_CLEAR_MASK
    CALL mask32_TestBit
    JR Z, .not_flash
    LD B, TILE_ISO_FLASH
    JR .draw_cell

.not_flash:
    LD A, C
    LD DE, VAR_BLOCKED
    CALL mask32_TestBit
    JR Z, .not_blocked
    LD B, TILE_ISO_PILLAR
    JR .draw_cell

.not_blocked:
    LD A, C
    LD DE, VAR_ANCHOR
    CALL mask32_TestBit
    JR Z, .not_anchor
    LD B, TILE_ISO_ANCHOR
    JR .draw_cell

.not_anchor:
    LD A, C
    LD DE, VAR_BOARD
    CALL mask32_TestBit
    JR Z, .unlit
    LD B, TILE_ISO_LIT
    JR .draw_cell

.unlit:
    LD B, TILE_ISO_UNLIT

.draw_cell:
    ; Look up Name Table offset from CELL_NT_OFFSET_TABLE[C]
    LD L, C
    LD H, 0
    ADD HL, HL
    LD DE, CELL_NT_OFFSET_TABLE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)                  ; DE = Name Table offset (0..767)
    LD HL, RAM_NAMETBL
    ADD HL, DE                  ; HL -> TL char (col+1, row+0)

    LD A, B
    LD (HL), A                  ; TL (base + 0)
    INC HL
    INC A
    LD (HL), A                  ; TR (base + 1)
    LD DE, 31
    ADD HL, DE                  ; Advance to BL (col+1, row+1)
    INC A
    LD (HL), A                  ; BL (base + 2)
    INC HL
    INC A
    LD (HL), A                  ; BR (base + 3)

    INC C
    LD A, C
    CP 25
    JR C, .cell_loop

    ; Also render the animated Celestial Nova Sanctum Reactor in the upper altar space (Rows 2..6, Cols 6..25)!
    CALL render_upper_sanctum

    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

; =============================================================================
; Upper Altar Space Animation: NOVA the Rune Sorceress (Rows 2..5, Cols 6..25)
; =============================================================================
; Renders NOVA (24x24 multi-color character at Cols 14..16, Rows 2..4) and her
; astral conduit wings (Cols 8..23):
;   1) Piece Placement (`VAR_CAST_TMR > 0`): Full Staff-Swing Action!
;      - Frames 12..8: Wind-up (staff raised high with sparkles)
;      - Frames 7..1 : Full Downward Staff Slash + Golden Rune Shockwave Arc!
;   2) 5-Rune Line Clear (`STATE_FLASH` / `STATE_STAGE_CLR`):
;      - NOVA performs a 360-degree Pirouette Spin (Front -> Left -> Back -> Right)
;        with a spinning golden staff vortex & shockwave beams!
;   3) Normal Gameplay Idle:
;      - NOVA breathes/bobs gently while holding her star-tipped magic staff.
render_upper_sanctum:
    ; Phase index P in 0..3 (advances every 8 frames)
    LD A, (VAR_FRAME)
    RRCA
    RRCA
    RRCA
    AND 3
    LD C, A                     ; C = phase 0..3

    ; --- Row 2 (Cols 7..24): Starfield Canopy & Twinkling Astral Stars ---
    LD A, 200
    LD (RAM_NAMETBL + (2 * 32) + 7), A
    LD (RAM_NAMETBL + (2 * 32) + 24), A
    LD A, 201
    LD (RAM_NAMETBL + (2 * 32) + 11), A
    LD (RAM_NAMETBL + (2 * 32) + 20), A

    ; Twinkling golden star pair at Col 9 & Col 22
    LD A, C
    OR A
    LD B, 194
    JR Z, .got_tw1
    CP 2
    LD B, 199
    JR Z, .got_tw1
    LD B, 195
.got_tw1:
    LD A, B
    LD (RAM_NAMETBL + (2 * 32) + 9), A
    LD (RAM_NAMETBL + (2 * 32) + 22), A

    ; Clear NOVA's 4x3 character box surroundings first (Cols 13..18, Rows 2..4)
    XOR A
    LD (RAM_NAMETBL + (2 * 32) + 13), A
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD (RAM_NAMETBL + (2 * 32) + 17), A
    LD (RAM_NAMETBL + (2 * 32) + 18), A
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    ; Check if we are in STATE_FLASH (5-in-a-Row Line Clear Spin!) or STATE_STAGE_CLR
    LD A, (VAR_STATE)
    CP STATE_FLASH
    JP Z, .nova_spin_action
    CP STATE_STAGE_CLR
    JP Z, .nova_spin_action

    ; --- Normal Conduit Wings on Row 3 (Cols 8..13 and 18..23) & Cyan Floating Rune Arch (Row 2, Cols 13 & 18) ---
    LD A, 188                   ; Left & Right Astral Pylons
    LD (RAM_NAMETBL + (3 * 32) + 8), A
    LD (RAM_NAMETBL + (3 * 32) + 23), A

    LD A, C
    AND 1
    ADD A, 189                  ; Orbiting Magenta Rune Sigils at Col 11 & Col 20
    LD (RAM_NAMETBL + (3 * 32) + 11), A
    LD (RAM_NAMETBL + (3 * 32) + 20), A

    ; Glowing Cyan Rune Arch flanking NOVA's hood at Row 2, Col 13 & Col 18!
    LD A, C
    ADD A, A
    ADD A, 176                  ; Pulsing Cyan Rune Sigils (176..183)
    LD (RAM_NAMETBL + (2 * 32) + 13), A
    INC A
    LD (RAM_NAMETBL + (2 * 32) + 18), A

    ; Flowing Magenta Conduit Rays
    LD A, 184
    ADD A, C
    LD (RAM_NAMETBL + (3 * 32) + 9), A
    LD (RAM_NAMETBL + (3 * 32) + 10), A
    LD (RAM_NAMETBL + (3 * 32) + 12), A
    LD A, 187
    SUB C
    LD (RAM_NAMETBL + (3 * 32) + 19), A
    LD (RAM_NAMETBL + (3 * 32) + 21), A
    LD (RAM_NAMETBL + (3 * 32) + 22), A

    LD A, 192                   ; Golden Halo Rune Wings at Row 3, Col 13 & Col 18
    LD (RAM_NAMETBL + (3 * 32) + 13), A
    LD A, 193
    LD (RAM_NAMETBL + (3 * 32) + 18), A

    ; Check if NOVA is performing her Full Staff-Swing Placement Action (VAR_CAST_TMR > 0)!
    LD A, (VAR_CAST_TMR)
    OR A
    JP Z, .nova_idle_pose

    ; --- NOVA POSE B: FULL STAFF-SWING ACTION (16x24 Centered on Cols 15..16, Arms/Staff on Cols 14 & 17) ---
    CP 8
    JP C, .staff_slash_down

    ; Phase 1 of Swing (VAR_CAST_TMR = 12..8): Wind-up! Diamond Staff raised high + Summoning Hand Burst!
    LD A, 254                   ; Raised Right Hand Blazing Rune Burst (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Rounded Emerald Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113                   ; 16px Rounded Emerald Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 236                   ; Ornate Diamond Staff Raised High Over Head (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240                   ; Right Wide Bell Sleeve (Col 14, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114                   ; 16px Emerald Robe Torso Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115                   ; 16px Emerald Robe Torso Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235                   ; Left Hand & Bell Sleeve Gripping Raised Staff (Col 17, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241                   ; Left Emerald Skirt Flare (Col 14, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; 16px Action Stance Emerald Skirt Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; 16px Action Stance Emerald Skirt Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 242                   ; Right Emerald Skirt Flare (Col 17, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_CAST
    LD D, SPR_PAT_NOVA_CYAN_CAST
    CALL spr_SetNovaOverlay
    JP .row4_arch

.staff_slash_down:
    ; Phase 2 of Swing (VAR_CAST_TMR = 7..1): Full Downward Diamond-Staff Slash + Golden Rune Shockwave Arc!
    LD A, 233                   ; Summoning Right Hand + Floating Runes (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Rounded Emerald Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113                   ; 16px Rounded Emerald Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 194                   ; Bright Golden Star Trail where staff swung from (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240                   ; Right Wide Bell Sleeve (Col 14, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114                   ; 16px Emerald Robe Torso Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115                   ; 16px Emerald Robe Torso Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 237                   ; Full Diagonal Diamond-Staff Slash! (Col 17, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241                   ; Left Emerald Skirt Flare (Col 14, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; 16px Action Stance Emerald Skirt Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; 16px Action Stance Emerald Skirt Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 238                   ; Golden Rune Shockwave Arc Burst at Staff Impact! (Col 17, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_CAST
    LD D, SPR_PAT_NOVA_CYAN_CAST
    CALL spr_SetNovaOverlay
    JP .row4_arch

.nova_idle_pose:
    ; --- NOVA POSE A: 2-HEAD-TALL HOODED SUMMONER (16x24 Centered on Cols 15..16 + Arms/Staff on Cols 14 & 17) ---
    ; Alternating floating rune shimmer above her raised 5-finger right hand (232 / 233 at Col 14, Row 2)
    LD A, C
    AND 1
    ADD A, 232
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Rounded Emerald Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113                   ; 16px Rounded Emerald Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 234                   ; Ornate Open-Diamond Summoner Staff Head (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240                   ; Wide Draping Green Bell Sleeve under Raised Right Hand (Col 14, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114                   ; 16px Emerald Cloak Collar & Torso Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115                   ; 16px Emerald Cloak Collar & Torso Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235                   ; Left Hand & Gold-Trimmed Bell Sleeve Gripping Staff (Col 17, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241                   ; Outer Left Flared Emerald Skirt (Col 14, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 116                   ; 16px Pleated Emerald Skirt & Left Boot (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 117                   ; 16px Pleated Emerald Skirt & Right Boot (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 239                   ; Summoner Staff Lower Shaft & Rune Spark (Col 17, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_IDLE
    LD D, SPR_PAT_NOVA_CYAN_IDLE
    CALL spr_SetNovaOverlay
    JP .row4_arch

.nova_spin_action:
    ; --- NOVA POSE C (CANDIDATE E: TIERED CELEBRATION ANIMATION!) ---
    ; Tier 1 (1-Line Clear: STATE_FLASH with VAR_LINES_TURN == 1):
    ;   - NO dizzy spinning! NOVA faces 0-deg Front, does a cute little hop, and gives a
    ;     Wink & Smile (`^ v o`) with a Right-Hand Fist-Pump/Cheer and Raised Diamond Staff!
    ; Tier 2 (Multi-Line Clear VAR_LINES_TURN >= 2, OR Stage Clear STATE_STAGE_CLR):
    ;   - Performs ONE graceful turn ("クルッ") at the start, then immediately faces 0-deg Front
    ;     and bounces up & down ("ぴょん！ぴょん！") in a Double-Hand Banzai Joy Jump with a
    ;     Beaming Arch-Eye Smile (`^ v ^`)!
    ;
    ; High-Energy Shockwave Beams across Row 3 (Cols 8..13 and 18..23)
    LD A, 167                   ; Flash Node Orb
    LD (RAM_NAMETBL + (3 * 32) + 8), A
    LD (RAM_NAMETBL + (3 * 32) + 11), A
    LD (RAM_NAMETBL + (3 * 32) + 20), A
    LD (RAM_NAMETBL + (3 * 32) + 23), A
    LD A, 166                   ; Shockwave Beam
    LD (RAM_NAMETBL + (3 * 32) + 9), A
    LD (RAM_NAMETBL + (3 * 32) + 10), A
    LD (RAM_NAMETBL + (3 * 32) + 12), A
    LD (RAM_NAMETBL + (3 * 32) + 13), A
    LD (RAM_NAMETBL + (3 * 32) + 18), A
    LD (RAM_NAMETBL + (3 * 32) + 19), A
    LD (RAM_NAMETBL + (3 * 32) + 21), A
    LD (RAM_NAMETBL + (3 * 32) + 22), A

    ; Check if we are in STATE_STAGE_CLR (90-frame Stage Clear banner)
    LD A, (VAR_STATE)
    CP STATE_STAGE_CLR
    JR Z, .stage_clr_choreo

    ; In STATE_FLASH (16..1): check if 1-Line Clear or Multi-Line Clear (2+)
    LD A, (VAR_LINES_TURN)
    CP 2
    JP C, .tier1_wink_cheer     ; VAR_LINES_TURN == 1 -> Tier 1: Front Wink & Cheer Hop!

    ; Multi-Line Clear (VAR_LINES_TURN >= 2, VAR_FLASH_TMR = 16..1):
    ;   Frames 16..15: 90-deg Left Turn
    ;   Frames 14..13: 270-deg Right Turn
    ;   Frames 12..1 : Front Beaming Banzai Joy Jump (`^ v ^`)!
    LD A, (VAR_FLASH_TMR)
    CP 15
    JP NC, .turn_left_profile
    CP 13
    JP NC, .turn_right_profile
    JP .tier2_banzai_joy_jump

.stage_clr_choreo:
    ; Stage Clear Celebration (VAR_FLASH_TMR = 90..0):
    ;   Frames 90..85 (6 frames): 1-Time Turn Left Profile
    ;   Frames 84..79 (6 frames): 1-Time Turn Right Profile
    ;   Frames 78..0  (All remaining time!): Front Beaming Banzai Joy Jump ("ぴょん！ぴょん！" `^ v ^`)!
    LD A, (VAR_FLASH_TMR)
    CP 85
    JP NC, .turn_left_profile
    CP 79
    JP NC, .turn_right_profile
    JP .tier2_banzai_joy_jump

.tier1_wink_cheer:
    ; --- TIER 1 (1-LINE CLEAR): FRONT WINK & FIST-PUMP CHEER HOP (`^ v o`) ---
    ; Sparkle stars flanking her hood at Row 2, Col 13 & Col 18
    LD A, 194
    LD (RAM_NAMETBL + (2 * 32) + 13), A
    LD (RAM_NAMETBL + (2 * 32) + 18), A

    ; Hop up by 1px during middle of flash (VAR_FLASH_TMR = 14..7)
    LD A, (VAR_FLASH_TMR)
    CP 15
    JR NC, .wink_landed
    CP 7
    JR C, .wink_landed

    ; Wink Hop Peak (Y_attr = 16): Right Hand Fist-Pump Burst (254), Diamond Staff Raised (236), Jumping Skirt (118,119)
    LD A, 254                   ; Right Hand Fist-Pump Starburst (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Front Emerald Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113                   ; 16px Front Emerald Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 236                   ; Diamond Staff Held High (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240                   ; Wide Green Bell Sleeve (Col 14, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114                   ; 16px Front Emerald Torso Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115                   ; 16px Front Emerald Torso Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235                   ; Left Hand & Sleeve Gripping Staff (Col 17, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; Jumping Emerald Skirt & Tucked Boots Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; Jumping Emerald Skirt & Tucked Boots Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 242
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_WINK
    LD D, SPR_PAT_NOVA_CYAN_WINK
    LD E, 16                    ; Y_attr = 16 (1px hop lift!)
    CALL spr_SetNovaOverlayY
    JP .row4_arch

.wink_landed:
    ; Wink Cheer Landed Pose (Y_attr = 17):
    LD A, 232                   ; Raised Cheering Hand + Rune (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 234                   ; Diamond Staff Top (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 116                   ; Standing Pleated Skirt & Boots Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 117                   ; Standing Pleated Skirt & Boots Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 239
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_WINK
    LD D, SPR_PAT_NOVA_CYAN_WINK
    CALL spr_SetNovaOverlay
    JP .row4_arch

.tier2_banzai_joy_jump:
    ; --- TIER 2 (MULTI-LINE & STAGE CLEAR): BEAMING BANZAI JOY JUMP ("ぴょん！ぴょん！" `^ v ^`) ---
    ; Alternating Golden Starbursts & Rune Rings around her raised Banzai hands (Col 13 & Col 18, Row 2)
    LD A, (VAR_FRAME)
    BIT 2, A
    JR NZ, .joy_High_jump

    ; Banzai Jump Peak ("ぴょん！" — Y_attr = 16, Both Arms & Diamond Staff Raised High, Tucked Jumping Boots!)
    LD A, 194                   ; Golden Starburst at Col 13 & Col 18, Row 2
    LD (RAM_NAMETBL + (2 * 32) + 13), A
    LD (RAM_NAMETBL + (2 * 32) + 18), A
    LD A, 254                   ; Raised Right Banzai Hand Starburst (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Front Emerald Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113                   ; 16px Front Emerald Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 236                   ; Raised Left Banzai Hand + Diamond Staff High! (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240                   ; Wide Green Bell Sleeve (Col 14, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114                   ; 16px Front Emerald Torso Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115                   ; 16px Front Emerald Torso Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235                   ; Left Bell Sleeve & Raised Staff (Col 17, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241                   ; Flared Left Emerald Skirt (Col 14, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; Jumping Emerald Skirt & Tucked Boots Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; Jumping Emerald Skirt & Tucked Boots Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 242                   ; Flared Right Emerald Skirt (Col 17, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_JOY
    LD D, SPR_PAT_NOVA_CYAN_JOY
    LD E, 16                    ; Y_attr = 16 (1px Banzai Jump lift!)
    CALL spr_SetNovaOverlayY
    JP .row4_arch

.joy_High_jump:
    ; Banzai Landing Bounce (Y_attr = 17, Both Arms Cheering, Pleated Skirt & Boots):
    LD A, 251                   ; Golden Rune Ring at Col 13 & Col 18, Row 2
    LD (RAM_NAMETBL + (2 * 32) + 13), A
    LD (RAM_NAMETBL + (2 * 32) + 18), A
    LD A, 232                   ; Open 5-Finger Banzai Right Hand + Rune (Col 14, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 113
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 236                   ; Raised Left Hand + Diamond Staff High (Col 17, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 240
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 114
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 115
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 235
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 241
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 116                   ; Standing Pleated Skirt & Boots Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 117                   ; Standing Pleated Skirt & Boots Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 239
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_JOY
    LD D, SPR_PAT_NOVA_CYAN_JOY
    CALL spr_SetNovaOverlay
    JP .row4_arch

.turn_right_profile:
    ; 1-Time Turn Flourish (270-deg Right Profile Hood + Backslash Staff)
    LD A, 251
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 112                   ; 16px Right-Profile Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 247                   ; 16px Right-Profile Pointed Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 250                   ; Spinning Staff \ at Col 17, Row 2
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 250                   ; Spinning Staff \ at Col 14, Row 3
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 246                   ; Right-Profile Swirling Emerald Cloak Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 245                   ; Right-Profile Swirling Emerald Cloak Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 250                   ; Spinning Staff \ at Col 17, Row 3
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 250                   ; Spinning Staff \ at Col 14, Row 4
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; Swirling Emerald Skirt Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; Swirling Emerald Skirt Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 238                   ; Golden Rune Burst (Col 17, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_RIGHT
    LD D, SPR_PAT_NOVA_CYAN_RIGHT
    CALL spr_SetNovaOverlay
    JP .row4_arch

.turn_left_profile:
    ; 1-Time Turn Flourish (90-deg Left Profile Hood + Slash Staff)
    LD A, 248                   ; Spinning Staff / at Col 14, Row 2
    LD (RAM_NAMETBL + (2 * 32) + 14), A
    LD A, 243                   ; 16px Left-Profile Pointed Hood Left (Col 15, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 15), A
    LD A, 244                   ; 16px Left-Profile Hood Right (Col 16, Row 2)
    LD (RAM_NAMETBL + (2 * 32) + 16), A
    LD A, 251
    LD (RAM_NAMETBL + (2 * 32) + 17), A

    LD A, 248                   ; Spinning Staff / at Col 14, Row 3
    LD (RAM_NAMETBL + (3 * 32) + 14), A
    LD A, 245                   ; Left-Profile Swirling Emerald Cloak Left (Col 15, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 15), A
    LD A, 246                   ; Left-Profile Swirling Emerald Cloak Right (Col 16, Row 3)
    LD (RAM_NAMETBL + (3 * 32) + 16), A
    LD A, 248                   ; Spinning Staff / at Col 17, Row 3
    LD (RAM_NAMETBL + (3 * 32) + 17), A

    LD A, 238                   ; Golden Rune Burst (Col 14, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 14), A
    LD A, 118                   ; Swirling Emerald Skirt Left (Col 15, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 15), A
    LD A, 119                   ; Swirling Emerald Skirt Right (Col 16, Row 4)
    LD (RAM_NAMETBL + (4 * 32) + 16), A
    LD A, 248                   ; Spinning Staff / at Col 17, Row 4
    LD (RAM_NAMETBL + (4 * 32) + 17), A

    LD B, SPR_PAT_NOVA_GOLD_LEFT
    LD D, SPR_PAT_NOVA_CYAN_LEFT
    CALL spr_SetNovaOverlay

.row4_arch:
    ; --- Row 4 & Row 5: Sanctum Pillars & Pedestal under NOVA (Row 5, Cols 15..16) ---
    LD A, 203
    LD (RAM_NAMETBL + (4 * 32) + 8), A
    LD (RAM_NAMETBL + (4 * 32) + 23), A
    LD A, 202
    LD (RAM_NAMETBL + (5 * 32) + 8), A
    LD (RAM_NAMETBL + (5 * 32) + 23), A

    ; Twinkling counter-phase stars at Row 4, Col 11 & Col 20, and Row 5, Col 10 & Col 21
    LD A, C
    XOR 2
    OR A
    LD B, 194
    JR Z, .got_tw2
    CP 2
    LD B, 199
    JR Z, .got_tw2
    LD B, 195
.got_tw2:
    LD A, B
    LD (RAM_NAMETBL + (4 * 32) + 11), A
    LD (RAM_NAMETBL + (4 * 32) + 20), A
    LD (RAM_NAMETBL + (5 * 32) + 10), A
    LD (RAM_NAMETBL + (5 * 32) + 21), A

    ; Glowing Magic Pedestal under NOVA's feet at Row 5, Cols 13..18
    LD A, 196
    LD (RAM_NAMETBL + (4 * 32) + 13), A
    LD A, 197
    LD (RAM_NAMETBL + (4 * 32) + 18), A
    LD A, C
    AND 1
    JR NZ, .feed_pulse
    LD A, 195
    LD (RAM_NAMETBL + (5 * 32) + 15), A
    LD (RAM_NAMETBL + (5 * 32) + 16), A
    RET
.feed_pulse:
    LD A, 194
    LD (RAM_NAMETBL + (5 * 32) + 15), A
    LD (RAM_NAMETBL + (5 * 32) + 16), A
    RET

; =============================================================================
; Section 4.2: Hardware Sprite Manager (#0..#4 Board, #5..#6 NOVA 4-Color Overlay)
; =============================================================================
; Sets NOVA's 16x16 Dual-Layer Overlay Sprites #5 (Gold/Ivory 11) and #6 (Cyan 7)
; at X = 120 (Cols 15..16), Y_attr = 17 (Screen Y = 18..33, y = 2..17 of NOVA).
; Input: B = Gold pattern index, D = Cyan pattern index. Preserves C.
spr_SetNovaOverlay:
    LD E, 17                    ; Default Y_attr = 17 -> displays at Screen Y = 18 (Row 2 + 2px)
spr_SetNovaOverlayY:
    LD HL, RAM_SAT + 20         ; Sprite #5 (Gold/Ivory layer)
    LD (HL), E                  ; Y_attr = E (17 = normal, 16 = 1px jump lift!)
    INC HL
    LD (HL), 120                ; X = 120 (Col 15..16)
    INC HL
    LD (HL), B                  ; Pattern = B (SPR_PAT_NOVA_GOLD_*)
    INC HL
    LD (HL), COL_LGT_YELLOW     ; Color = 11 (Light Yellow / Gold / Ivory)
    INC HL
    ; Sprite #6 (Cyan / Emerald Gem & Eyes layer)
    LD (HL), E                  ; Y_attr = E
    INC HL
    LD (HL), 120                ; X = 120
    INC HL
    LD (HL), D                  ; Pattern = D (SPR_PAT_NOVA_CYAN_*)
    INC HL
    LD (HL), COL_CYAN           ; Color = 7 (Glowing Cyan / Emerald Jewel)
    INC HL
    ; Sprite #7 (RAM_SAT + 28): Hardware SAT Terminator ($D0)
    LD (HL), $D0
    RET

; Hides Board Sprites #0..#4 by parking them off-screen at Y = $C8 (200)
; WITHOUT placing a $D0 terminator at #0, so NOVA's Overlay Sprites #5..#6 remain visible!
spr_HideAll:
    LD HL, RAM_SAT
    LD B, 5
.loop:
    LD (HL), $C8                ; Y = 200 (off-screen bottom, VDP continues to #5..#6!)
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    DJNZ .loop
    ; Initialize NOVA Overlay Sprites #5..#6 to Idle Pose by default + $D0 at #7
    LD B, SPR_PAT_NOVA_GOLD_IDLE
    LD D, SPR_PAT_NOVA_CYAN_IDLE
    JP spr_SetNovaOverlay

; Updates Hardware Sprites #0..#2 (Cursor Preview) and #3..#4 (Imps with VSYNC slot swap)
spr_UpdateGameplay:
    ; --- 1. Sprites #0..#2: 3-Rune Cursor Preview ---
    LD HL, VAR_PT0_CELL
    LD DE, RAM_SAT
    LD B, 3
.cur_loop:
    PUSH BC
    PUSH HL
    LD A, (HL)                  ; A = cell index 0..24 or $FF
    CP $FF
    JR Z, .hide_cur_spr

    ; Look up pixel (sx, sy) from CELL_SPRITE_XY_TABLE[cell]
    LD C, A
    LD L, A
    LD H, 0
    ADD HL, HL
    LD BC, CELL_SPRITE_XY_TABLE
    ADD HL, BC
    LD B, (HL)                  ; B = Sprite X
    INC HL
    LD C, (HL)                  ; C = Sprite Y

    ; Write Y and X to SAT entry at (DE)
    LD A, C
    LD (DE), A                  ; +0: Y
    INC DE
    LD A, B
    LD (DE), A                  ; +1: X
    INC DE

    ; Determine Pattern & Color based on validity and target cell state
    POP HL
    PUSH HL
    LD A, (HL)                  ; cell index 0..24
    LD C, A
    LD A, (VAR_CUR_VALID)
    OR A
    JR Z, .cur_invalid

    ; Valid placement: check if cell C is already lit in VAR_BOARD (or VAR_ANCHOR)
    LD A, C
    PUSH DE
    LD DE, VAR_ANCHOR
    CALL mask32_TestBit
    POP DE
    JR NZ, .cur_on_anchor

    LD A, C
    PUSH DE
    LD DE, VAR_BOARD
    CALL mask32_TestBit
    POP DE
    JR NZ, .cur_invert_off

    ; Empty square -> Turns ON (Cyan / White pulsing)
    LD A, SPR_PAT_ON
    LD (DE), A                  ; +2: Pattern
    INC DE
    LD A, (VAR_FRAME)
    BIT 3, A
    LD A, COL_CYAN
    JR Z, .store_col
    LD A, COL_WHITE
    JR .store_col

.cur_on_anchor:
    ; Anchor square -> Stays ON (Light Yellow)
    LD A, SPR_PAT_ON
    LD (DE), A
    INC DE
    LD A, COL_LGT_YELLOW
    JR .store_col

.cur_invert_off:
    ; Lit square -> Toggles OFF (Magenta / Light Red pulsing)
    LD A, SPR_PAT_OFF
    LD (DE), A
    INC DE
    LD A, (VAR_FRAME)
    BIT 3, A
    LD A, COL_MAGENTA
    JR Z, .store_col
    LD A, COL_LGT_RED
    JR .store_col

.cur_invalid:
    ; Invalid placement (overlaps pillar or another point is OOB): blink Gray / Med Red
    LD A, SPR_PAT_INVALID
    LD (DE), A
    INC DE
    LD A, (VAR_FRAME)
    BIT 2, A
    LD A, COL_GRAY
    JR Z, .store_col
    LD A, COL_MED_RED
.store_col:
    LD (DE), A                  ; +3: Color
    INC DE
    JR .next_cur_spr

.hide_cur_spr:
    ; Out-of-bounds point: park sprite off-screen at Y = $C8 (200) without $D0 terminator!
    LD A, $C8
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE

.next_cur_spr:
    POP HL
    INC HL
    POP BC
    DEC B
    JP NZ, .cur_loop

    ; --- 2. Sprites #3 & #4: Endless Mode Imps with VSYNC Slot Rotation ---
    ; Section 4.2: Swap attribute order of Imp 0 and Imp 1 every frame so if all 5 sprites
    ; share a horizontal scanline, the 5th sprite alternates at 60Hz instead of dropping!
    LD A, (VAR_FRAME)
    AND 1
    JR NZ, .swap_imps

    ; Even frame: #3 = Imp 0, #4 = Imp 1
    LD A, (VAR_IMP0_ACTIVE)
    LD B, A
    LD A, (VAR_IMP0_CELL)
    LD C, A
    CALL .write_imp_spr         ; writes to #3 (DE = RAM_SAT + 12)
    LD A, (VAR_IMP1_ACTIVE)
    LD B, A
    LD A, (VAR_IMP1_CELL)
    LD C, A
    CALL .write_imp_spr         ; writes to #4 (DE = RAM_SAT + 16)
    JR .terminate_sat

.swap_imps:
    ; Odd frame: #3 = Imp 1, #4 = Imp 0
    LD A, (VAR_IMP1_ACTIVE)
    LD B, A
    LD A, (VAR_IMP1_CELL)
    LD C, A
    CALL .write_imp_spr         ; writes to #3
    LD A, (VAR_IMP0_ACTIVE)
    LD B, A
    LD A, (VAR_IMP0_CELL)
    LD C, A
    CALL .write_imp_spr         ; writes to #4

.terminate_sat:
    ; Keep NOVA Overlay Sprites #5 & #6 intact at RAM_SAT + 20..27; place $D0 terminator at Sprite #7 (RAM_SAT + 28)
    LD A, $D0
    LD (RAM_SAT + 28), A
    RET

; Helper: writes Imp sprite at (DE), advances DE by 4. Input: B=active, C=cell_idx
.write_imp_spr:
    LD A, B
    OR A
    JR Z, .imp_inactive

    ; Look up (sx, sy) from CELL_SPRITE_XY_TABLE[C]
    LD L, C
    LD H, 0
    ADD HL, HL
    LD BC, CELL_SPRITE_XY_TABLE
    ADD HL, BC
    LD B, (HL)                  ; B = sx
    INC HL
    LD C, (HL)                  ; C = sy

    ; Bob up by 3 pixels so the Imp hovers menacingly above the rune tile!
    LD A, C
    SUB 3
    LD (DE), A                  ; +0: Y
    INC DE
    LD A, B
    LD (DE), A                  ; +1: X
    INC DE

    ; 2-frame wing flap animation every 16 frames
    LD A, (VAR_FRAME)
    BIT 4, A
    LD A, SPR_PAT_IMP0
    JR Z, .got_imp_pat
    LD A, SPR_PAT_IMP1
.got_imp_pat:
    LD (DE), A                  ; +2: Pattern
    INC DE
    LD A, COL_LGT_RED           ; Fiery Crimson Imp
    LD (DE), A                  ; +3: Color
    INC DE
    RET

.imp_inactive:
    LD A, $C8                   ; Park off-screen at Y=200
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE
    RET

; =============================================================================
; Text, Number & Mini-Grid UI Drawing Helpers (RAM_NAMETBL)
; =============================================================================
; Clear entire 32x24 Name Table buffer with char 0
ui_ClearScreen:
    LD HL, RAM_NAMETBL
    LD DE, RAM_NAMETBL + 1
    LD BC, 767
    LD (HL), 0
    LDIR
    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

; Compute RAM_NAMETBL address for (B=col, C=row) -> HL
ui_GetAddr:
    PUSH DE
    LD L, C
    LD H, 0
    ADD HL, HL                  ; * 2
    ADD HL, HL                  ; * 4
    ADD HL, HL                  ; * 8
    ADD HL, HL                  ; * 16
    ADD HL, HL                  ; * 32
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_NAMETBL
    ADD HL, DE
    POP DE
    RET

; Draw NUL-terminated ASCII string from (DE) at (B=col, C=row)
ui_PrintStr:
    CALL ui_GetAddr
.loop:
    LD A, (DE)
    OR A
    RET Z
    LD (HL), A
    INC HL
    INC DE
    JR .loop

; Clear and redraw the Ornate Framed Message & Hint Window at Rows 19..23 (Cols 0..31)
ui_ClearFooter:
    ; 1. Clear Rows 19..23 first
    LD HL, RAM_NAMETBL + (19 * 32)
    LD DE, RAM_NAMETBL + (19 * 32) + 1
    LD BC, (5 * 32) - 1
    LD (HL), 0
    LDIR

    ; 2. Draw Ornate Frame Top Border on Row 19:
    ;    Col 0 = TL Corner (1), Cols 1..14 = Top Double Line (2), Col 15..16 = Gold Center Gem (252),
    ;    Cols 17..30 = Top Double Line (2), Col 31 = TR Corner (3)
    LD HL, RAM_NAMETBL + (19 * 32)
    LD (HL), 1                  ; Ornate TL Corner
    INC HL
    LD B, 30
    LD A, 2                     ; Double Top Line
.top_f:
    LD (HL), A
    INC HL
    DJNZ .top_f
    LD (HL), 3                  ; Ornate TR Corner
    LD A, 252                   ; Gold Center Gem on top frame
    LD (RAM_NAMETBL + (19 * 32) + 15), A
    LD (RAM_NAMETBL + (19 * 32) + 16), A

    ; 3. Draw Left (4) & Right (5) Double Borders on Rows 20, 21, 22
    LD A, 4
    LD (RAM_NAMETBL + (20 * 32) + 0), A
    LD (RAM_NAMETBL + (21 * 32) + 0), A
    LD (RAM_NAMETBL + (22 * 32) + 0), A
    LD A, 5
    LD (RAM_NAMETBL + (20 * 32) + 31), A
    LD (RAM_NAMETBL + (21 * 32) + 31), A
    LD (RAM_NAMETBL + (22 * 32) + 31), A

    ; 4. Draw Ornate Frame Bottom Border on Row 23:
    ;    Col 0 = BL Corner (6), Cols 1..30 = Bottom Double Line (7), Col 31 = BR Corner (204)
    LD HL, RAM_NAMETBL + (23 * 32)
    LD (HL), 6                  ; Ornate BL Corner
    INC HL
    LD B, 30
    LD A, 7                     ; Double Bottom Line
.bot_f:
    LD (HL), A
    INC HL
    DJNZ .bot_f
    LD (HL), 204                ; Ornate BR Corner (Light Blue on Black)

    ; 5. Draw Stage Hint / Tactical Advice on Row 21 (inside the message box)
    CALL ui_DrawContextHint

    ; 6. Draw Controls Bar on Row 22 (inside the message box at Col 1..30)
    LD A, (VAR_MODE)
    OR A
    JR NZ, .endless_ctrl_bar
    LD B, 1
    LD C, 22
    LD DE, STR_BOX_CTRL_PUZ
    CALL ui_PrintStr
    JR .done_box
.endless_ctrl_bar:
    LD B, 1
    LD C, 22
    LD DE, STR_BOX_CTRL_END
    CALL ui_PrintStr
.done_box:
    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

; Renders context-sensitive Tactical Hint on Row 21 (Cols 2..30) inside the Ornate Message Window
ui_DrawContextHint:
    LD A, (VAR_MODE)
    OR A
    JR NZ, .endless_hint

    ; Puzzle Mode Context Hints based on stage progression & gimmicks:
    ; Check if stage has both Sealed Pillars and Eternal Flames
    LD DE, VAR_BLOCKED
    LD HL, VAR_BLOCKED
    CALL mask32_TestOverlap
    JR Z, .no_pillars
    LD DE, VAR_ANCHOR
    LD HL, VAR_ANCHOR
    CALL mask32_TestOverlap
    JR Z, .only_pillars
    ; Both Pillars & Eternal Flames!
    LD DE, STR_HINT_BOTH
    JR .print_hint
.only_pillars:
    LD DE, STR_HINT_PILLAR
    JR .print_hint
.no_pillars:
    LD DE, VAR_ANCHOR
    LD HL, VAR_ANCHOR
    CALL mask32_TestOverlap
    JR Z, .pure_stage
    LD DE, STR_HINT_FLAME
    JR .print_hint
.pure_stage:
    ; Pure logic stage (Stages 1..5, 11..12): alternate hint by stage number
    LD A, (VAR_STAGE_IDX)
    AND 1
    LD DE, STR_HINT_TUT1
    JR Z, .print_hint
    LD DE, STR_HINT_TUT2
    JR .print_hint

.endless_hint:
    ; Endless Mode dynamic tactical hint:
    ; If an Imp is active on board, remind player to banish it with a 5-rune line!
    LD A, (VAR_IMP0_ACTIVE)
    LD B, A
    LD A, (VAR_IMP1_ACTIVE)
    OR B
    JR Z, .end_combo_hint
    LD DE, STR_HINT_END_IMP
    JR .print_hint
.end_combo_hint:
    LD DE, STR_HINT_END_CMB

.print_hint:
    LD B, 2
    LD C, 21
    JP ui_PrintStr

; Print 2-digit number in A (0..99) at (HL) in RAM_NAMETBL
ui_Print2Digits:
    LD B, '0'
.tens:
    CP 10
    JR C, .ones
    SUB 10
    INC B
    JR .tens
.ones:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    INC HL
    RET

; Print 16-bit number in HL (0..9999) as 4 digits at (DE) in RAM_NAMETBL
ui_Print4Digits:
    LD BC, 1000
    CALL .digit
    LD BC, 100
    CALL .digit
    LD BC, 10
    CALL .digit
    LD A, L
    ADD A, '0'
    LD (DE), A
    INC DE
    RET
.digit:
    LD A, '0' - 1
.dloop:
    INC A
    OR A
    SBC HL, BC
    JR NC, .dloop
    ADD HL, BC
    LD (DE), A
    INC DE
    RET

; Draw a 3x3 Mini-Grid of Form A (0..17, or $FF for empty) at (B=col, C=row)
; Uses:
;   TMP_B0 = empty dot char (8=Cyan, 16=Selected Yellow, 24=Used Gray)
;   TMP_B1 = filled rune char (9=Cyan, 17=Selected Yellow, 25=Used Gray)
ui_DrawMiniGrid3x3:
    PUSH AF
    CALL ui_GetAddr             ; HL -> top-left of 3x3 mini-grid
    ; Fill 3x3 with empty dot char first
    LD A, (TMP_B0)
    LD DE, 30
    LD B, 3
.clr_r:
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    ADD HL, DE
    DJNZ .clr_r

    POP AF
    CP $FF
    RET Z                       ; Leave empty if form is $FF

    ; Look up FORM_DELTA_TABLE + form * 6
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, DE                  ; * 6
    LD DE, FORM_DELTA_TABLE
    ADD HL, DE
    EX DE, HL                   ; DE -> 6 signed deltas (dx-1, dy-1)
    POP HL
    ; Rewind HL by 96 bytes to top-left of 3x3 mini-grid
    LD BC, -96
    ADD HL, BC

    LD B, 3
.pt_loop:
    PUSH BC
    PUSH HL
    LD A, (DE)                  ; sdx in [-1..+1]
    INC DE
    ADD A, 1                    ; dx in [0..2]
    LD C, A
    LD A, (DE)                  ; sdy in [-1..+1]
    INC DE
    ADD A, 1                    ; dy in [0..2]
    ; offset = dy * 32 + dx
    ADD A, A                    ; * 2
    ADD A, A                    ; * 4
    ADD A, A                    ; * 8
    ADD A, A                    ; * 16
    ADD A, A                    ; * 32
    ADD A, C
    LD C, A
    LD B, 0
    ADD HL, BC
    LD A, (TMP_B1)
    LD (HL), A
    POP HL
    POP BC
    DJNZ .pt_loop
    RET

; =============================================================================
; Section 4.3: Consolidated Top Status Bar (Row 0..1) & Clean Card Side Panels
; =============================================================================
; Row 0 holds ALL numerical counters (STAGE, STEP, MOVES, LINES, SCORE, IMPS)
; so the Left & Right side panels (Cols 0..5, Cols 26..31) are 100% dedicated to Cards!
ui_DrawHeader:
    ; Clear Row 0 first
    LD HL, RAM_NAMETBL
    LD DE, RAM_NAMETBL + 1
    LD BC, 31
    LD (HL), 0
    LDIR

    ; Row 1: Decorative horizontal divider line across cols 0..31
    LD HL, RAM_NAMETBL + 32
    LD B, 32
    LD A, 2                     ; Top border line
.div_loop:
    LD (HL), A
    INC HL
    DJNZ .div_loop

    LD A, (VAR_MODE)
    CP MODE_ENDLESS
    JR Z, .endless_hdr

    ; --- Puzzle Mode Consolidated Top Status Bar (Row 0) ---
    ; Col 1..8 : "STAGE 01"
    ; Col 12..19: "NOVA" emblem / title
    ; Col 23..30: "STEP 0/3"
    LD B, 1
    LD C, 0
    LD DE, STR_HDR_PUZ_L        ; "STAGE "
    CALL ui_PrintStr
    LD HL, RAM_NAMETBL + 7
    LD A, (VAR_STAGE_IDX)
    INC A
    CALL ui_Print2Digits

    LD B, 10
    LD C, 0
    LD DE, STR_HDR_NOVA         ; "*NOVA:MATRIX*"
    CALL ui_PrintStr

    LD B, 24
    LD C, 0
    LD DE, STR_HDR_STEP         ; "STEP "
    CALL ui_PrintStr
    LD HL, RAM_NAMETBL + 29
    LD A, (VAR_MOVES_DONE)
    ADD A, '0'
    LD (HL), A
    INC HL
    LD (HL), '/'
    INC HL
    LD A, (VAR_HAND_COUNT)
    ADD A, '0'
    LD (HL), A
    RET

.endless_hdr:
    ; --- Endless Mode Consolidated Top Status Bar (Row 0) ---
    ; Col 0..7 : "MOV:10/20" (or "MOVES:10")
    ; Col 10..17: "LIN:0000"
    ; Col 19..22: "I:0" (Imp skull icon + count)
    ; Col 24..31: "SC:000000" -> Wait: let's fit all 32 cols cleanly:
    ; Col 0..7 : "MOV:10  "
    ; Col 8..16: "LIN:0000 "
    ; Col 17..20: "[skull]0/2"
    ; Col 22..31: "SCR:000000"
    LD B, 0
    LD C, 0
    LD DE, STR_HDR_END_MOV      ; "MOV:"
    CALL ui_PrintStr
    LD HL, RAM_NAMETBL + 4
    LD A, (VAR_MOVES_LEFT)
    CALL ui_Print2Digits

    LD B, 8
    LD C, 0
    LD DE, STR_HDR_END_LIN      ; "LIN:"
    CALL ui_PrintStr
    LD DE, RAM_NAMETBL + 12
    LD HL, (VAR_LINES_TOTAL)
    CALL ui_Print4Digits

    ; Imp Skull Icon (char 104) + count at Col 18..20
    LD A, 104
    LD (RAM_NAMETBL + 18), A
    LD A, (VAR_IMP0_ACTIVE)
    LD B, A
    LD A, (VAR_IMP1_ACTIVE)
    ADD A, B
    ADD A, '0'
    LD (RAM_NAMETBL + 19), A

    LD B, 22
    LD C, 0
    LD DE, STR_HDR_END_SCR      ; "SCR:"
    CALL ui_PrintStr
    CALL ui_UpdateScoreDigits
    RET

ui_UpdateScoreDigits:
    LD HL, VAR_SCORE_BCD
    LD DE, RAM_NAMETBL + 26
    LD B, 6
.sloop:
    LD A, (HL)
    ADD A, '0'
    LD (DE), A
    INC HL
    INC DE
    DJNZ .sloop
    RET

; Add BC points (in 100-pt units: e.g. C=1 -> +100, C=4 -> +400, C=12 -> +1200, C=50 -> +5000)
; to 6-digit VAR_SCORE_BCD (digits 0..5, where digit 3 is hundreds, digit 4 is tens=0, digit 5 is ones=0)
score_AddHundreds:
    ; C = hundreds count to add
    LD A, C
    OR A
    RET Z
.add_loop:
    PUSH BC
    LD HL, VAR_SCORE_BCD + 3    ; Hundreds digit
    LD B, 4                     ; Propagate carry up through digits 3, 2, 1, 0
.carry_loop:
    LD A, (HL)
    INC A
    CP 10
    JR C, .no_carry
    SUB 10
    LD (HL), A
    DEC HL
    DJNZ .carry_loop
    JR .next_hundred
.no_carry:
    LD (HL), A
.next_hundred:
    POP BC
    DEC C
    JR NZ, .add_loop
    RET

; =============================================================================
; Puzzle Mode Left & Right Side Panels — 100% Dedicated to Hand Cards!
; =============================================================================
ui_DrawPuzzlePanels:
    CALL ui_DrawHeader

    ; --- Clear Left Panel (Cols 0..5, Rows 2..18) & Right Panel (Cols 26..31, Rows 2..18) ---
    LD C, 2
.clr_panels_loop:
    LD B, 0
    CALL ui_GetAddr
    XOR A
    LD B, 6
.clr_l:
    LD (HL), A
    INC HL
    DJNZ .clr_l
    LD DE, 20
    ADD HL, DE
    LD B, 6
.clr_r:
    LD (HL), A
    INC HL
    DJNZ .clr_r
    INC C
    LD A, C
    CP 19
    JR C, .clr_panels_loop

    ; --- Left Panel Header ("HAND") & Right Panel Header ("HAND+" when N > 3) ---
    LD B, 1
    LD C, 2
    LD DE, STR_PUZ_HAND
    CALL ui_PrintStr

    LD A, (VAR_HAND_COUNT)
    CP 4
    JR C, .no_right_hdr
    LD B, 27
    LD C, 2
    LD DE, STR_PUZ_HAND
    CALL ui_PrintStr
.no_right_hdr:

    ; --- Render Hand Cards (Up to 6 cards, each 100% SEPARATED with its own 1..6 number & '>' cursor!) ---
    ; Cards 0, 1, 2 (1..3): Stacked vertically on Left Panel at Rows 4, 8, 12
    ; Cards 3, 4, 5 (4..6): Stacked vertically on Right Panel at Rows 4, 8, 12 (aligned with Left Panel!)
    LD C, 0                     ; C = hand card index 0..5
.hand_loop:
    LD A, (VAR_HAND_COUNT)
    CP C
    JP Z, .hand_done
    JP C, .hand_done

    ; Determine panel side (C < 3 -> Left Panel, C >= 3 -> Right Panel)
    LD A, C
    CP 3
    JR NC, .right_card
    ; Left Panel card (C = 0, 1, 2):
    ; row = 4 + C * 4 (Rows 4, 8, 12), label_col = 0, grid_col = 2
    ADD A, A
    ADD A, A                    ; C * 4
    ADD A, 4
    LD (TMP_B2), A              ; row
    LD B, 0                     ; B = label_col
    LD A, 2
    LD (TMP_B3), A              ; TMP_B3 = grid_col
    JR .got_card_pos

.right_card:
    ; Right Panel card (C = 3, 4, 5):
    ; row = 4 + (C - 3) * 4 (Rows 4, 8, 12), label_col = 26, grid_col = 28
    SUB 3
    ADD A, A
    ADD A, A                    ; (C - 3) * 4
    ADD A, 4
    LD (TMP_B2), A              ; row
    LD B, 26                    ; B = label_col
    LD A, 28
    LD (TMP_B3), A              ; TMP_B3 = grid_col

.got_card_pos:
    ; Check if card C is already used (bit C of VAR_HAND_USED)
    PUSH BC
    LD A, (VAR_HAND_USED)
    LD B, C
    INC B
.shift_used:
    DEC B
    JR Z, .test_used
    RRCA
    JR .shift_used
.test_used:
    AND 1
    POP BC
    JR NZ, .card_used

    ; Not used: check if card C == VAR_HAND_SEL
    LD A, (VAR_HAND_SEL)
    CP C
    JR Z, .card_selected

    ; Normal available card:
    PUSH BC
    LD A, (TMP_B2)
    INC A
    LD C, A
    CALL ui_GetAddr
    POP BC
    LD (HL), 0
    INC HL
    LD A, C
    ADD A, '1'
    LD (HL), A

    LD A, 8
    LD (TMP_B0), A
    LD A, 9
    LD (TMP_B1), A
    JR .draw_card_grid

.card_selected:
    ; Selected active card:
    PUSH BC
    LD A, (TMP_B2)
    INC A
    LD C, A
    CALL ui_GetAddr
    POP BC
    LD (HL), 18                 ; Yellow cursor arrow '>'
    INC HL
    LD A, C
    ADD A, '1'
    LD (HL), A

    LD A, 16
    LD (TMP_B0), A
    LD A, 17
    LD (TMP_B1), A
    JR .draw_card_grid

.card_used:
    ; Used card:
    PUSH BC
    LD A, (TMP_B2)
    INC A
    LD C, A
    CALL ui_GetAddr
    POP BC
    LD (HL), '-'
    INC HL
    LD A, C
    ADD A, '1'
    LD (HL), A

    LD A, 24
    LD (TMP_B0), A
    LD A, 25
    LD (TMP_B1), A

.draw_card_grid:
    PUSH BC
    LD A, (VAR_HAND_SEL)
    CP C
    JR NZ, .default_form
    LD A, (VAR_CUR_FORM)
    JR .got_card_form
.default_form:
    LD HL, VAR_HAND_PIECES
    LD E, C
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    LD HL, PIECE_FORM_START_TABLE
    LD E, A
    ADD HL, DE
    LD A, (HL)
.got_card_form:
    LD E, A
    LD A, (TMP_B3)
    LD B, A
    LD A, (TMP_B2)
    LD C, A
    LD A, E
    CALL ui_DrawMiniGrid3x3
    POP BC

    INC C
    JP .hand_loop

.hand_done:
    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

; =============================================================================
; Endless Mode Left & Right Side Panels — 100% Dedicated to STOCK & NEXT Cards!
; =============================================================================
ui_DrawEndlessPanels:
    CALL ui_DrawHeader

    ; --- Clear Left Panel (Cols 0..5, Rows 2..18) & Right Panel (Cols 26..31, Rows 2..18) ---
    LD C, 2
.clr_end_panels:
    LD B, 0
    CALL ui_GetAddr
    XOR A
    LD B, 6
.ce_l:
    LD (HL), A
    INC HL
    DJNZ .ce_l
    LD DE, 20
    ADD HL, DE
    LD B, 6
.ce_r:
    LD (HL), A
    INC HL
    DJNZ .ce_r
    INC C
    LD A, C
    CP 19
    JR C, .clr_end_panels

    ; --- Left Panel (Cols 0..5): STOCK Card & Moves Energy Gauge ---
    LD B, 0
    LD C, 4
    LD DE, STR_END_STOCK
    CALL ui_PrintStr

    ; STOCK 3x3 mini-grid at (Col 1, Row 6..8)
    LD A, (VAR_STK_SWAPPED)
    OR A
    JR NZ, .stk_dim
    LD A, 16                    ; Highlighted Yellow mini-grid
    LD (TMP_B0), A
    LD A, 17
    LD (TMP_B1), A
    JR .draw_stk
.stk_dim:
    LD A, 24                    ; Dim Gray if swap already used this turn
    LD (TMP_B0), A
    LD A, 25
    LD (TMP_B1), A
.draw_stk:
    LD B, 1
    LD C, 6
    LD A, (VAR_END_STK_FRM)
    CALL ui_DrawMiniGrid3x3

    ; Moves Energy Gauge Bar under STOCK at (Col 0..4, Row 11)
    LD B, 0
    LD C, 11
    CALL ui_GetAddr
    LD A, (VAR_MOVES_LEFT)
    LD C, A
    LD B, 5
.bar_loop:
    LD A, C
    OR A
    JR Z, .bar_empty
    LD (HL), 10                 ; Full gauge bar tile
    SUB 4
    JR NC, .bar_ok
    XOR A
.bar_ok:
    LD C, A
    JR .bar_next
.bar_empty:
    LD (HL), 11                 ; Empty gauge bar tile
.bar_next:
    INC HL
    DJNZ .bar_loop

    ; --- Right Panel (Cols 26..31): NEXT Card ---
    LD B, 27
    LD C, 4
    LD DE, STR_END_NEXT
    CALL ui_PrintStr

    LD A, 8                     ; Cyan mini-grid
    LD (TMP_B0), A
    LD A, 9
    LD (TMP_B1), A
    LD B, 27
    LD C, 6
    LD A, (VAR_END_NXT_FRM)
    CALL ui_DrawMiniGrid3x3

    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

; =============================================================================
; Title Screen State (STATE_TITLE) — Unified NOVA Series Title Layout
; =============================================================================
enter_TitleState:
    LD A, STATE_TITLE
    LD (VAR_STATE), A
    CALL spr_HideAll
    CALL ui_ClearScreen

    ; --- Unified NOVA Series Ornate Outer Border (Rows 0..23, Cols 0..31) ---
    ; Row 0: Ornate TL + Double Top + Center Gold Gems (Cols 15..16) + Ornate TR
    LD HL, RAM_NAMETBL
    LD (HL), 1
    INC HL
    LD B, 30
.ts_top:
    LD (HL), 2
    INC HL
    DJNZ .ts_top
    LD (HL), 3
    LD A, 252                   ; Gold Top Frame Center Gem
    LD (RAM_NAMETBL + 15), A
    LD (RAM_NAMETBL + 16), A

    ; Rows 1..22: Double Left (Col 0) & Double Right (Col 31)
    LD HL, RAM_NAMETBL + 32
    LD DE, 31
    LD B, 22
.ts_side:
    LD (HL), 4
    ADD HL, DE
    LD (HL), 5
    INC HL
    DJNZ .ts_side

    ; Row 23: Ornate BL + Double Bottom + Ornate BR (204)
    LD HL, RAM_NAMETBL + (23 * 32)
    LD (HL), 6
    INC HL
    LD B, 30
.ts_bot:
    LD (HL), 7
    INC HL
    DJNZ .ts_bot
    LD (HL), 204

    ; Render the animated Celestial Nova Sanctum Reactor at Rows 2..5
    CALL render_upper_sanctum

    ; Glowing Cyan Rune Diamond Emblem (Cols 15..16, Rows 5..6)
    LD A, 136
    LD (RAM_NAMETBL + (5 * 32) + 15), A
    INC A
    LD (RAM_NAMETBL + (5 * 32) + 16), A
    INC A
    LD (RAM_NAMETBL + (6 * 32) + 15), A
    INC A
    LD (RAM_NAMETBL + (6 * 32) + 16), A

    ; --- Unified Title Logo & Subtitle Plate (Rows 7..9) ---
    LD B, 5
    LD C, 7
    LD DE, STR_TITLE_LOGO       ; ♦ NOVA: RUNE MATRIX ♦
    CALL ui_PrintStr
    LD B, 5
    LD C, 8
    LD DE, STR_TITLE_SUB        ; ISOMETRIC XOR TACTICS
    CALL ui_PrintStr

    ; Row 9: Ornate Divider with Center Gold Gems (Cols 2..29)
    LD HL, RAM_NAMETBL + (9 * 32) + 2
    LD B, 28
.ts_div1:
    LD (HL), 2
    INC HL
    DJNZ .ts_div1
    LD A, 252
    LD (RAM_NAMETBL + (9 * 32) + 15), A
    LD (RAM_NAMETBL + (9 * 32) + 16), A

    ; Rule summary & Keycap Prompt (Rows 15..18)
    LD B, 3
    LD C, 15
    LD DE, STR_TITLE_RULE1
    CALL ui_PrintStr
    LD B, 3
    LD C, 16
    LD DE, STR_TITLE_RULE2
    CALL ui_PrintStr
    LD B, 4
    LD C, 18
    LD DE, STR_TITLE_PROMPT
    CALL ui_PrintStr

    ; --- Unified NOVA Series Credits Footer (Rows 20..22) ---
    LD HL, RAM_NAMETBL + (20 * 32) + 2
    LD B, 28
.ts_div2:
    LD (HL), 7
    INC HL
    DJNZ .ts_div2

    LD B, 5
    LD C, 21
    LD DE, STR_CREDIT_1         ; (C)2026 BRAIN CATALYST
    CALL ui_PrintStr
    LD B, 2
    LD C, 22
    LD DE, STR_CREDIT_2         ; TAK.H / ALL RIGHTS RESERVED.
    CALL ui_PrintStr

    CALL ui_DrawTitleMenu
    RET

ui_DrawTitleMenu:
    ; Option 0: PUZZLE MODE  (ST.01/30) on Row 11
    LD B, 6
    LD C, 11
    LD DE, STR_MENU_PUZZLE
    CALL ui_PrintStr
    LD HL, RAM_NAMETBL + (11 * 32) + 23
    LD A, (VAR_STAGE_IDX)
    INC A
    CALL ui_Print2Digits

    ; Option 1: ENDLESS MODE (SURVIVAL) on Row 13
    LD B, 6
    LD C, 13
    LD DE, STR_MENU_ENDLESS
    CALL ui_PrintStr

    ; Draw selection cursor arrow '>' (char 18)
    LD A, (VAR_TITLE_CUR)
    OR A
    JR NZ, .cur_endless
    LD A, 18
    LD (RAM_NAMETBL + (11 * 32) + 4), A
    XOR A
    LD (RAM_NAMETBL + (13 * 32) + 4), A
    JR .done_cur
.cur_endless:
    XOR A
    LD (RAM_NAMETBL + (11 * 32) + 4), A
    LD A, 18
    LD (RAM_NAMETBL + (13 * 32) + 4), A
.done_cur:
    LD A, 1
    LD (VAR_NT_DIRTY), A
    RET

update_TitleState:
    ; Animate the Sanctum Reactor on the Title Screen every 8 frames!
    LD A, (VAR_FRAME)
    AND 7
    JR NZ, .no_title_anim
    CALL render_upper_sanctum
    LD A, 136
    LD (RAM_NAMETBL + (5 * 32) + 15), A
    INC A
    LD (RAM_NAMETBL + (5 * 32) + 16), A
    LD A, 1
    LD (VAR_NT_DIRTY), A
.no_title_anim:
    LD A, (VAR_INPUT_EDGE)
    LD B, A

    ; Up / Down toggles between Puzzle Mode (0) and Endless Mode (1)
    AND IN_UP | IN_DOWN
    JR Z, .chk_left_right
    LD A, (VAR_TITLE_CUR)
    XOR 1
    LD (VAR_TITLE_CUR), A
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL ui_DrawTitleMenu
    JP main_loop

.chk_left_right:
    ; Left / Right selects starting Stage (01..30) when cursor is on PUZZLE MODE
    LD A, (VAR_TITLE_CUR)
    OR A
    JR NZ, .chk_start
    BIT 2, B                    ; IN_LEFT
    JR Z, .chk_right
    LD A, (VAR_STAGE_IDX)
    OR A
    JR NZ, .dec_st
    LD A, NUM_PUZZLE_STAGES
.dec_st:
    DEC A
    LD (VAR_STAGE_IDX), A
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL ui_DrawTitleMenu
    JP main_loop

.chk_right:
    BIT 3, B                    ; IN_RIGHT
    JR Z, .chk_start
    LD A, (VAR_STAGE_IDX)
    INC A
    CP NUM_PUZZLE_STAGES
    JR C, .inc_st
    XOR A
.inc_st:
    LD (VAR_STAGE_IDX), A
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL ui_DrawTitleMenu
    JP main_loop

.chk_start:
    BIT 4, B                    ; IN_BTN_A (SPACE / Z / Joy 1)
    JP Z, main_loop

    LD A, SFX_PLACE
    CALL sound_PlaySFX

    LD A, (VAR_TITLE_CUR)
    LD (VAR_MODE), A
    OR A
    JR NZ, .start_endless
    CALL puzzle_InitStage
    JP main_loop
.start_endless:
    CALL endless_InitGame
    JP main_loop

; =============================================================================
; Section 3.1: Puzzle Mode Initialization & Stage Loader
; =============================================================================
puzzle_InitStage:
    LD A, MODE_PUZZLE
    LD (VAR_MODE), A
    LD A, STATE_PLAY
    LD (VAR_STATE), A

    ; Clear Imps & Clear Mask
    XOR A
    LD (VAR_IMP0_ACTIVE), A
    LD (VAR_IMP1_ACTIVE), A
    LD (VAR_HAND_USED), A
    LD (VAR_HAND_SEL), A
    LD (VAR_MOVES_DONE), A
    LD (VAR_PUZ_FAILED), A
    LD HL, VAR_CLEAR_MASK
    CALL mask32_Zero
    LD HL, VAR_ENEMY_MASK
    CALL mask32_Zero

    ; Look up Stage Record Pointer from STAGE_PTR_TABLE[VAR_STAGE_IDX]
    LD A, (VAR_STAGE_IDX)
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, STAGE_PTR_TABLE
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL                   ; HL -> Stage Record (13 + N bytes)

    ; +0..+3: init_board -> VAR_BOARD
    LD DE, VAR_BOARD
    CALL mask32_Copy
    ; +4..+7: blocked_mask -> VAR_BLOCKED
    LD DE, VAR_BLOCKED
    CALL mask32_Copy
    ; +8..+11: anchor_mask -> VAR_ANCHOR
    LD DE, VAR_ANCHOR
    CALL mask32_Copy
    ; Ensure board |= anchor_mask
    PUSH HL
    LD DE, VAR_BOARD
    LD HL, VAR_ANCHOR
    CALL mask32_Or
    POP HL

    ; +12: N (hand count 3..6)
    LD A, (HL)
    INC HL
    LD (VAR_HAND_COUNT), A
    LD B, A
    LD C, 0
    LD DE, VAR_HAND_PIECES
.copy_hand:
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .copy_hand

    ; Center cursor at (2, 2)
    LD A, 2
    LD (VAR_CUR_X), A
    LD (VAR_CUR_Y), A

    ; Load first hand piece & its initial form
    CALL puzzle_SyncSelectedCard

    ; Render Full Screen
    CALL ui_ClearScreen
    CALL ui_ClearFooter
    CALL ui_DrawPuzzlePanels
    CALL render_board_iso
    CALL spr_UpdateGameplay

    ; Footer welcome prompt inside Ornate Message Box (Row 20)
    LD B, 3
    LD C, 20
    LD DE, STR_MSG_PUZ_START
    CALL ui_PrintStr
    RET

; Sets VAR_CUR_PID and VAR_CUR_FORM from VAR_HAND_PIECES[VAR_HAND_SEL]
puzzle_SyncSelectedCard:
    LD A, (VAR_HAND_SEL)
    LD E, A
    LD D, 0
    LD HL, VAR_HAND_PIECES
    ADD HL, DE
    LD A, (HL)                  ; piece ID 0..4
    LD (VAR_CUR_PID), A
    LD E, A
    LD HL, PIECE_FORM_START_TABLE
    ADD HL, DE
    LD A, (HL)
    LD (VAR_CUR_FORM), A
    CALL cursor_UpdatePieceMask
    RET

; Advance VAR_HAND_SEL to the next unused hand card (wrapping around 0..N-1)
puzzle_SelectNextUnusedCard:
    LD A, (VAR_HAND_COUNT)
    LD B, A                     ; Max N attempts
    LD A, (VAR_HAND_SEL)
    LD C, A
.loop:
    INC C
    LD A, (VAR_HAND_COUNT)
    CP C
    JR NZ, .no_wrap
    LD C, 0
.no_wrap:
    ; Test bit C of VAR_HAND_USED
    PUSH BC
    LD A, (VAR_HAND_USED)
    LD B, C
    INC B
.shift:
    DEC B
    JR Z, .tested
    RRCA
    JR .shift
.tested:
    AND 1
    POP BC
    JR Z, .found_unused
    DJNZ .loop
    RET
.found_unused:
    LD A, C
    LD (VAR_HAND_SEL), A
    CALL puzzle_SyncSelectedCard
    RET

; Save current state onto 6-deep Undo stack at RAM_UNDO_STACK[VAR_MOVES_DONE * 8]
puzzle_PushUndo:
    LD A, (VAR_MOVES_DONE)
    CP 6
    RET NC
    ADD A, A
    ADD A, A
    ADD A, A                    ; * 8
    LD E, A
    LD D, 0
    LD HL, RAM_UNDO_STACK
    ADD HL, DE
    EX DE, HL                   ; DE -> 8-byte Undo slot
    LD HL, VAR_BOARD
    CALL mask32_Copy            ; +0..+3: board
    LD A, (VAR_HAND_USED)
    LD (DE), A                  ; +4: used mask
    INC DE
    LD A, (VAR_HAND_SEL)
    LD (DE), A                  ; +5: selected hand card
    INC DE
    LD A, (VAR_MOVES_DONE)
    LD (DE), A                  ; +6: moves done
    INC DE
    LD A, (VAR_CUR_FORM)
    LD (DE), A                  ; +7: current form
    RET

; Pop 1 move from Undo stack
puzzle_PopUndo:
    LD A, (VAR_MOVES_DONE)
    OR A
    RET Z
    DEC A
    LD (VAR_MOVES_DONE), A
    ADD A, A
    ADD A, A
    ADD A, A                    ; * 8
    LD E, A
    LD D, 0
    LD HL, RAM_UNDO_STACK
    ADD HL, DE                  ; HL -> 8-byte Undo slot
    LD DE, VAR_BOARD
    CALL mask32_Copy
    LD A, (HL)
    LD (VAR_HAND_USED), A
    INC HL
    LD A, (HL)
    LD (VAR_HAND_SEL), A
    INC HL
    INC HL                      ; skip +6
    LD A, (HL)
    LD (VAR_CUR_FORM), A
    XOR A
    LD (VAR_PUZ_FAILED), A

    ; Sync piece ID & cursor mask
    LD A, (VAR_HAND_SEL)
    LD E, A
    LD D, 0
    LD HL, VAR_HAND_PIECES
    ADD HL, DE
    LD A, (HL)
    LD (VAR_CUR_PID), A
    CALL cursor_UpdatePieceMask

    LD A, SFX_UNDO
    CALL sound_PlaySFX
    CALL ui_ClearFooter
    LD B, 6
    LD C, 20
    LD DE, STR_MSG_UNDONE
    CALL ui_PrintStr
    CALL ui_DrawPuzzlePanels
    CALL render_board_iso
    CALL spr_UpdateGameplay
    RET

; =============================================================================
; Section 3.2: Endless Mode Initialization & Imp AI
; =============================================================================
endless_InitGame:
    LD A, MODE_ENDLESS
    LD (VAR_MODE), A
    LD A, STATE_PLAY
    LD (VAR_STATE), A

    ; Clear masks
    LD HL, VAR_BOARD
    CALL mask32_Zero
    LD HL, VAR_BLOCKED
    CALL mask32_Zero
    LD HL, VAR_ANCHOR
    CALL mask32_Zero
    LD HL, VAR_CLEAR_MASK
    CALL mask32_Zero
    LD HL, VAR_ENEMY_MASK
    CALL mask32_Zero

    ; Start with 4 subtle symmetric corner runes lit on the board for immediate tactical action
    ; Bits 6 (1,1), 8 (3,1), 16 (1,3), 18 (3,3) -> 0x0050140
    LD A, $40
    LD (VAR_BOARD + 0), A
    LD A, $01
    LD (VAR_BOARD + 1), A
    LD A, $05
    LD (VAR_BOARD + 2), A

    ; Initialize Moves (10), Stock ($FF = empty), Score (000000), Lines (0), Turns (0)
    LD A, 10
    LD (VAR_MOVES_LEFT), A
    LD A, $FF
    LD (VAR_END_STK_FRM), A
    XOR A
    LD (VAR_STK_SWAPPED), A
    LD (VAR_IMP0_ACTIVE), A
    LD (VAR_IMP1_ACTIVE), A
    LD HL, 0
    LD (VAR_TURN_COUNT), HL
    LD (VAR_LINES_TOTAL), HL
    LD HL, VAR_SCORE_BCD
    LD B, 6
.clr_scr:
    LD (HL), 0
    INC HL
    DJNZ .clr_scr

    ; Draw initial CURRENT and NEXT forms from all 18 forms
    CALL rng_NextForm18
    LD (VAR_END_CUR_FRM), A
    LD (VAR_CUR_FORM), A
    CALL rng_NextForm18
    LD (VAR_END_NXT_FRM), A

    ; Center cursor at (2, 2)
    LD A, 2
    LD (VAR_CUR_X), A
    LD (VAR_CUR_Y), A
    CALL cursor_UpdatePieceMask

    CALL ui_ClearScreen
    CALL ui_ClearFooter
    CALL ui_DrawEndlessPanels
    CALL render_board_iso
    CALL spr_UpdateGameplay

    LD B, 3
    LD C, 20
    LD DE, STR_MSG_END_START
    CALL ui_PrintStr
    RET

; Rebuild VAR_ENEMY_MASK from VAR_IMP0_ACTIVE/CELL and VAR_IMP1_ACTIVE/CELL
endless_RebuildEnemyMask:
    LD HL, VAR_ENEMY_MASK
    CALL mask32_Zero
    LD A, (VAR_IMP0_ACTIVE)
    OR A
    JR Z, .chk1
    LD A, (VAR_IMP0_CELL)
    LD DE, VAR_ENEMY_MASK
    CALL mask32_SetBit
.chk1:
    LD A, (VAR_IMP1_ACTIVE)
    OR A
    RET Z
    LD A, (VAR_IMP1_CELL)
    LD DE, VAR_ENEMY_MASK
    CALL mask32_SetBit
    RET

; Section 3.2: Imp Movement & Spawning after player placement + line clear
endless_StepImps:
    CALL endless_RebuildEnemyMask

    ; 1. Move each surviving Imp 1 orthogonal step and XOR-invert destination rune
    LD A, (VAR_IMP0_ACTIVE)
    OR A
    JR Z, .move_imp1
    LD A, (VAR_IMP0_CELL)
    CALL .move_one_imp
    LD (VAR_IMP0_CELL), A
    CALL endless_RebuildEnemyMask

.move_imp1:
    LD A, (VAR_IMP1_ACTIVE)
    OR A
    JR Z, .check_spawn
    LD A, (VAR_IMP1_CELL)
    CALL .move_one_imp
    LD (VAR_IMP1_CELL), A
    CALL endless_RebuildEnemyMask

.check_spawn:
    ; 2. Spawn 1 Imp every 4th turn (turn_count % 4 == 0), max 2 active Imps
    LD A, (VAR_TURN_COUNT)
    AND 3
    RET NZ                      ; Only on multiples of 4 (4, 8, 12, ...)

    ; Find an empty Imp slot (Imp 0 or Imp 1)
    LD A, (VAR_IMP0_ACTIVE)
    OR A
    JR Z, .find_spawn_cell
    LD A, (VAR_IMP1_ACTIVE)
    OR A
    RET NZ                      ; Both Imp slots already active (max 2)

.find_spawn_cell:
    ; Section 3.2: From the 16 outer perimeter cells, collect those where ((board | enemy_mask) & bit) == 0
    LD HL, PERIMETER_16_TABLE
    LD DE, TMP_CAND_LIST
    LD B, 16
    LD C, 0                     ; C = candidate count
.perim_loop:
    PUSH BC
    PUSH HL
    PUSH DE
    LD A, (HL)                  ; cell index 0..24
    LD (TMP_B0), A
    LD DE, VAR_BOARD
    CALL mask32_TestBit
    JR NZ, .perim_skip
    LD A, (TMP_B0)
    LD DE, VAR_ENEMY_MASK
    CALL mask32_TestBit
    JR NZ, .perim_skip

    ; Valid empty perimeter square!
    POP DE
    LD A, (TMP_B0)
    LD (DE), A
    INC DE
    POP HL
    POP BC
    INC C
    JR .perim_next

.perim_skip:
    POP DE
    POP HL
    POP BC
.perim_next:
    INC HL
    DJNZ .perim_loop

    ; Any candidate found?
    LD A, C
    OR A
    RET Z

    ; Pick a random index in 0..C-1
    PUSH BC
    CALL rng_NextByte
    POP BC
.mod_c:
    CP C
    JR C, .got_idx
    SUB C
    JR .mod_c
.got_idx:
    LD E, A
    LD D, 0
    LD HL, TMP_CAND_LIST
    ADD HL, DE
    LD B, (HL)                  ; B = chosen perimeter cell index

    ; Assign to Imp 0 or Imp 1
    LD A, (VAR_IMP0_ACTIVE)
    OR A
    JR NZ, .spawn_in_1
    LD A, 1
    LD (VAR_IMP0_ACTIVE), A
    LD A, B
    LD (VAR_IMP0_CELL), A
    JP endless_RebuildEnemyMask
.spawn_in_1:
    LD A, 1
    LD (VAR_IMP1_ACTIVE), A
    LD A, B
    LD (VAR_IMP1_CELL), A
    JP endless_RebuildEnemyMask

; Helper: moves Imp currently at cell A (0..24) to a random valid 4-neighbor not occupied by another Imp,
; and XOR-inverts VAR_BOARD at the new cell! Returns new cell in A.
.move_one_imp:
    LD (TMP_B1), A              ; Current cell
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL                  ; * 4
    LD DE, ADJACENT_4_TABLE
    ADD HL, DE                  ; HL -> 4 neighbor cell bytes

    LD DE, TMP_CAND_LIST
    LD B, 4
    LD C, 0                     ; C = valid neighbor count
.nbr_loop:
    LD A, (HL)
    INC HL
    CP $FF
    JR Z, .nbr_next
    ; Check that no other Imp is at neighbor A
    PUSH BC
    PUSH HL
    PUSH DE
    LD (TMP_B0), A
    LD DE, VAR_ENEMY_MASK
    CALL mask32_TestBit
    POP DE
    POP HL
    POP BC
    JR NZ, .nbr_next
    LD A, (TMP_B0)
    LD (DE), A
    INC DE
    INC C
.nbr_next:
    DJNZ .nbr_loop

    ; If C == 0 (surrounded on all 4 sides), stay in place without moving
    LD A, C
    OR A
    JR NZ, .pick_nbr
    LD A, (TMP_B1)
    RET

.pick_nbr:
    PUSH BC
    CALL rng_NextByte
    POP BC
.mod_nbr:
    CP C
    JR C, .got_nbr
    SUB C
    JR .mod_nbr
.got_nbr:
    LD E, A
    LD D, 0
    LD HL, TMP_CAND_LIST
    ADD HL, DE
    LD A, (HL)                  ; A = destination cell (0..24)
    PUSH AF
    ; Section 3.2 Step 4: "移動先マスに到着した瞬間、board ^= new_enemy_bit を実行し、
    ; そのマスのルーン状態（ON/OFF）を反転させる"
    LD DE, VAR_BOARD
    CALL mask32_XorBit
    POP AF
    RET

; =============================================================================
; Active Gameplay State Update (STATE_PLAY)
; =============================================================================
update_PlayState:
    ; Check ESC -> Return to Title
    LD A, (VAR_AUX_EDGE)
    BIT 1, A                    ; AUX_KEY_ESC
    JR Z, .chk_retry
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL enter_TitleState
    JP main_loop

.chk_retry:
    ; Check R -> Retry Stage (Puzzle) or Restart (Endless)
    BIT 0, A                    ; AUX_KEY_R
    JR Z, .chk_undo
    LD A, SFX_UNDO
    CALL sound_PlaySFX
    LD A, (VAR_MODE)
    OR A
    JR NZ, .retry_endless
    CALL puzzle_InitStage
    JP main_loop
.retry_endless:
    CALL endless_InitGame
    JP main_loop

.chk_undo:
    ; Check U / BS -> Undo 1 Move (Puzzle Mode only)
    LD A, (VAR_INPUT_EDGE)
    BIT 7, A                    ; IN_KEY_U
    JR Z, .chk_if_failed
    LD A, (VAR_MODE)
    OR A
    JP NZ, .chk_if_failed
    CALL puzzle_PopUndo
    JP main_loop

.chk_if_failed:
    ; If Puzzle Mode is in FAILED state (all cards used, board != anchor_mask),
    ; wait for U (Undo) or R (Retry) or Trigger B (Undo shortcut)
    LD A, (VAR_MODE)
    OR A
    JR NZ, .chk_dirs
    LD A, (VAR_PUZ_FAILED)
    OR A
    JR Z, .chk_dirs
    LD A, (VAR_INPUT_EDGE)
    BIT 5, A                    ; Trigger B also undoes when failed
    JP Z, main_loop
    CALL puzzle_PopUndo
    JP main_loop

.chk_dirs:
    ; --- Section 4.4: 45-Degree Isometric D-Pad Mapping (with Mode A Bounding-Box Clamping) ---
    ; UP    -> y - 1
    ; DOWN  -> y + 1
    ; LEFT  -> x - 1
    ; RIGHT -> x + 1
    LD A, (VAR_INPUT_EDGE)
    AND IN_UP | IN_DOWN | IN_LEFT | IN_RIGHT
    JR Z, .chk_key_c

    LD B, A
    LD A, (VAR_CUR_X)
    LD D, A                     ; D = old cur_x
    LD A, (VAR_CUR_Y)
    LD E, A                     ; E = old cur_y

    BIT 0, B                    ; IN_UP -> y - 1
    JR Z, .no_up
    LD A, (VAR_CUR_Y)
    OR A
    JR Z, .no_up
    DEC A
    LD (VAR_CUR_Y), A
.no_up:
    BIT 1, B                    ; IN_DOWN -> y + 1
    JR Z, .no_down
    LD A, (VAR_CUR_Y)
    CP 4
    JR NC, .no_down
    INC A
    LD (VAR_CUR_Y), A
.no_down:
    BIT 2, B                    ; IN_LEFT -> x - 1
    JR Z, .no_left
    LD A, (VAR_CUR_X)
    OR A
    JR Z, .no_left
    DEC A
    LD (VAR_CUR_X), A
.no_left:
    BIT 3, B                    ; IN_RIGHT -> x + 1
    JR Z, .no_right
    LD A, (VAR_CUR_X)
    CP 4
    JR NC, .no_right
    INC A
    LD (VAR_CUR_X), A
.no_right:

    PUSH DE
    CALL cursor_UpdatePieceMask
    POP DE

    ; Did (VAR_CUR_X, VAR_CUR_Y) actually change after bounding-box clamping?
    LD A, (VAR_CUR_X)
    CP D
    JR NZ, .moved_ok
    LD A, (VAR_CUR_Y)
    CP E
    JR Z, .chk_key_c
.moved_ok:
    LD A, SFX_CURSOR
    CALL sound_PlaySFX

.chk_key_c:
    ; --- Aux Key C / TAB: Cycle Hand Selection (Puzzle Mode) ---
    LD A, (VAR_INPUT_EDGE)
    BIT 6, A                    ; IN_KEY_C
    JR Z, .chk_btn_b
    LD A, (VAR_MODE)
    OR A
    JR NZ, .chk_btn_b
    CALL puzzle_SelectNextUnusedCard
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL ui_DrawPuzzlePanels

.chk_btn_b:
    ; --- Trigger B (X / M / SHIFT / Joy2): Rotate (Puzzle) or Stock Swap (Endless) ---
    LD A, (VAR_INPUT_EDGE)
    BIT 5, A                    ; IN_BTN_B
    JR Z, .chk_btn_a
    LD A, (VAR_MODE)
    OR A
    JR NZ, .btn_b_endless

    ; Puzzle Mode: Cycle rotation form within current Piece ID
    LD A, (VAR_CUR_PID)
    LD E, A
    LD D, 0
    LD HL, PIECE_FORM_START_TABLE
    ADD HL, DE
    LD B, (HL)                  ; B = start form
    LD HL, PIECE_FORM_COUNT_TABLE
    ADD HL, DE
    LD A, (HL)
    ADD A, B                    ; A = start + count (end form)
    LD C, A
    LD A, (VAR_CUR_FORM)
    INC A
    CP C
    JR C, .rot_ok
    LD A, B
.rot_ok:
    LD (VAR_CUR_FORM), A
    CALL cursor_UpdatePieceMask
    LD A, SFX_ROTATE
    CALL sound_PlaySFX
    CALL ui_DrawPuzzlePanels
    JR .chk_btn_a

.btn_b_endless:
    ; Endless Mode: Swap CURRENT and STOCK (max once per turn)
    LD A, (VAR_STK_SWAPPED)
    OR A
    JR Z, .do_swap
    LD A, SFX_ERROR
    CALL sound_PlaySFX
    JR .chk_btn_a
.do_swap:
    LD A, 1
    LD (VAR_STK_SWAPPED), A
    LD A, (VAR_END_STK_FRM)
    CP $FF
    JR NZ, .swap_existing
    ; First time STOCK is empty: move CURRENT to STOCK, promote NEXT to CURRENT, roll new NEXT
    LD A, (VAR_END_CUR_FRM)
    LD (VAR_END_STK_FRM), A
    LD A, (VAR_END_NXT_FRM)
    LD (VAR_END_CUR_FRM), A
    LD (VAR_CUR_FORM), A
    CALL rng_NextForm18
    LD (VAR_END_NXT_FRM), A
    JR .swap_done
.swap_existing:
    ; Swap CURRENT and STOCK
    LD B, A
    LD A, (VAR_END_CUR_FRM)
    LD (VAR_END_STK_FRM), A
    LD A, B
    LD (VAR_END_CUR_FRM), A
    LD (VAR_CUR_FORM), A
.swap_done:
    CALL cursor_UpdatePieceMask
    LD A, SFX_ROTATE
    CALL sound_PlaySFX
    CALL ui_DrawEndlessPanels

.chk_btn_a:
    ; --- Trigger A (SPACE / Z / Joy1): Confirm Piece Placement ---
    LD A, (VAR_INPUT_EDGE)
    BIT 4, A                    ; IN_BTN_A
    JP Z, .refresh_sprites

    ; Validate placement
    LD A, (VAR_CUR_VALID)
    OR A
    JR NZ, .valid_place
    LD A, SFX_ERROR
    CALL sound_PlaySFX
    JP .refresh_sprites

.valid_place:
    ; Trigger NOVA's 12-frame Full Staff-Swing Placement Animation!
    LD A, 12
    LD (VAR_CAST_TMR), A

    ; Save Undo snapshot if in Puzzle Mode
    LD A, (VAR_MODE)
    OR A
    CALL Z, puzzle_PushUndo

    ; =========================================================================
    ; Section 2.4: Strict 1-Turn Placement, XOR Inversion & Line Clear Detection
    ; =========================================================================
    ; 1. board ^= piece_mask
    LD DE, VAR_BOARD
    LD HL, VAR_PIECE_MASK
    CALL mask32_Xor

    ; 2. board |= anchor_mask
    LD DE, VAR_BOARD
    LD HL, VAR_ANCHOR
    CALL mask32_Or

    ; 3. Simultaneous detection of all 12 lines
    LD HL, VAR_CLEAR_MASK
    CALL mask32_Zero
    XOR A
    LD (VAR_LINES_TURN), A

    LD HL, LINES_MASK_TABLE
    LD B, 12
.line_loop:
    PUSH BC
    PUSH HL
    LD DE, VAR_BOARD
    CALL mask32_TestContains
    POP HL
    JR NZ, .line_not_formed

    ; Line formed! clear_mask |= LINES[i], lines_cleared++
    PUSH HL
    LD DE, VAR_CLEAR_MASK
    CALL mask32_Or
    POP HL
    LD A, (VAR_LINES_TURN)
    INC A
    LD (VAR_LINES_TURN), A

.line_not_formed:
    LD DE, 4
    ADD HL, DE
    POP BC
    DJNZ .line_loop

    ; Did any line clear trigger?
    LD A, (VAR_LINES_TURN)
    OR A
    JR Z, .no_lines_cleared

    ; Enter STATE_FLASH for 16 frames to flash clear_mask before removing the lines!
    LD A, STATE_FLASH
    LD (VAR_STATE), A
    LD A, 16
    LD (VAR_FLASH_TMR), A
    LD A, (VAR_LINES_TURN)
    CP 1
    LD A, SFX_CLEAR_1
    JR Z, .play_clr_sfx
    LD A, SFX_CLEAR_MULTI
.play_clr_sfx:
    CALL sound_PlaySFX
    CALL render_board_iso
    CALL spr_UpdateGameplay
    JP main_loop

.no_lines_cleared:
    ; 0 lines cleared: immediately finish turn resolution
    LD A, SFX_PLACE
    CALL sound_PlaySFX
    CALL turn_CompleteAfterClear
    JP main_loop

.refresh_sprites:
    ; Tick NOVA's Staff-Swing Cast Timer if active (every frame for crisp 60fps swing!)
    LD A, (VAR_CAST_TMR)
    OR A
    JR Z, .no_cast_tick
    DEC A
    LD (VAR_CAST_TMR), A
    CALL render_upper_sanctum
    LD A, 1
    LD (VAR_NT_DIRTY), A
    JR .skip_sanctum_anim

.no_cast_tick:
    ; Animate NOVA & the upper Sanctum every 8 frames during active play
    LD A, (VAR_FRAME)
    AND 7
    JR NZ, .skip_sanctum_anim
    CALL render_upper_sanctum
    LD A, 1
    LD (VAR_NT_DIRTY), A
.skip_sanctum_anim:
    CALL spr_UpdateGameplay
    JP main_loop

; =============================================================================
; Line Clear Flash Animation State (STATE_FLASH)
; =============================================================================
update_FlashState:
    CALL render_board_iso
    CALL spr_UpdateGameplay

    LD HL, VAR_FLASH_TMR
    DEC (HL)
    JP NZ, main_loop

    ; Flash complete! Execute Section 2.4 Step 4:
    ; board &= ~clear_mask; board |= anchor_mask;
    LD DE, VAR_BOARD
    LD HL, VAR_CLEAR_MASK
    CALL mask32_AndNot

    LD DE, VAR_BOARD
    LD HL, VAR_ANCHOR
    CALL mask32_Or

    LD A, STATE_PLAY
    LD (VAR_STATE), A
    CALL turn_CompleteAfterClear
    JP main_loop

; =============================================================================
; Post-Placement & Post-Line-Clear Turn Completion (Puzzle & Endless Modes)
; =============================================================================
turn_CompleteAfterClear:
    LD A, (VAR_MODE)
    OR A
    JP NZ, .endless_turn_end

    ; =========================================================================
    ; Section 3.1: Puzzle Mode Turn Completion
    ; =========================================================================
    ; Mark VAR_HAND_SEL as used in VAR_HAND_USED
    LD A, (VAR_HAND_SEL)
    LD B, A
    INC B
    LD A, 1
.shift_mark:
    DEC B
    JR Z, .do_mark
    ADD A, A
    JR .shift_mark
.do_mark:
    LD HL, VAR_HAND_USED
    OR (HL)
    LD (HL), A

    ; Increment moves done
    LD HL, VAR_MOVES_DONE
    INC (HL)
    LD A, (HL)
    LD HL, VAR_HAND_COUNT
    CP (HL)
    JR NC, .all_hand_used

    ; Still have hand cards remaining: select next unused card
    CALL puzzle_SelectNextUnusedCard
    CALL ui_ClearFooter
    LD A, (VAR_LINES_TURN)
    OR A
    JR Z, .puz_placed_msg
    LD B, 6
    LD C, 20
    LD DE, STR_MSG_LINE_CLR
    CALL ui_PrintStr
    JR .puz_redraw
.puz_placed_msg:
    LD B, 4
    LD C, 20
    LD DE, STR_MSG_PUZ_CAST
    CALL ui_PrintStr
.puz_redraw:
    CALL ui_DrawPuzzlePanels
    CALL render_board_iso
    CALL spr_UpdateGameplay
    RET

.all_hand_used:
    ; All N hand cards used! Check if VAR_BOARD == VAR_ANCHOR
    LD DE, VAR_BOARD
    LD HL, VAR_ANCHOR
    CALL mask32_Equals
    JR Z, .puzzle_stage_clear

    ; FAILED: board != anchor_mask
    LD A, 1
    LD (VAR_PUZ_FAILED), A
    LD A, SFX_ERROR
    CALL sound_PlaySFX
    CALL ui_ClearFooter
    LD B, 2
    LD C, 20
    LD DE, STR_MSG_PUZ_FAIL
    CALL ui_PrintStr
    CALL ui_DrawPuzzlePanels
    CALL render_board_iso
    CALL spr_UpdateGameplay
    RET

.puzzle_stage_clear:
    ; STAGE CLEAR!
    LD A, STATE_STAGE_CLR
    LD (VAR_STATE), A
    LD A, 90
    LD (VAR_FLASH_TMR), A
    LD A, SFX_STAGE_CLEAR
    CALL sound_PlaySFX
    CALL spr_HideAll
    CALL ui_ClearFooter
    LD B, 3
    LD C, 20
    LD DE, STR_MSG_STAGE_CLR
    CALL ui_PrintStr
    CALL ui_DrawPuzzlePanels
    CALL render_board_iso
    RET

    ; =========================================================================
    ; Section 3.2: Endless Mode Turn Completion
    ; =========================================================================
.endless_turn_end:
    ; 1. Check Imp Banishment: (clear_mask & enemy_bit) != 0
    XOR A
    LD (VAR_IMPS_KILLED), A
    LD A, (VAR_LINES_TURN)
    OR A
    JR Z, .no_imp_banish

    ; Test Imp 0
    LD A, (VAR_IMP0_ACTIVE)
    OR A
    JR Z, .test_imp1_banish
    LD A, (VAR_IMP0_CELL)
    LD DE, VAR_CLEAR_MASK
    CALL mask32_TestBit
    JR Z, .test_imp1_banish
    XOR A
    LD (VAR_IMP0_ACTIVE), A
    LD HL, VAR_IMPS_KILLED
    INC (HL)

.test_imp1_banish:
    LD A, (VAR_IMP1_ACTIVE)
    OR A
    JR Z, .after_banish_chk
    LD A, (VAR_IMP1_CELL)
    LD DE, VAR_CLEAR_MASK
    CALL mask32_TestBit
    JR Z, .after_banish_chk
    XOR A
    LD (VAR_IMP1_ACTIVE), A
    LD HL, VAR_IMPS_KILLED
    INC (HL)

.after_banish_chk:
    LD A, (VAR_IMPS_KILLED)
    OR A
    JR Z, .no_imp_banish
    LD A, SFX_IMP_BANISH
    CALL sound_PlaySFX

.no_imp_banish:
    ; 2. Update MOVES (-1 base cost, then add Line Clear + All Clear + Imp Banish bonuses, capped at 20)
    ;    and update SCORE!
    LD A, (VAR_MOVES_LEFT)
    DEC A
    LD (VAR_MOVES_LEFT), A

    ; Add total lines cleared
    LD A, (VAR_LINES_TURN)
    LD E, A
    LD D, 0
    LD HL, (VAR_LINES_TOTAL)
    ADD HL, DE
    LD (VAR_LINES_TOTAL), HL

    ; Look up Line Clear Recovery & Score from Section 3.2:
    ;   0 lines: +0 moves / 0 pts
    ;   1 line : +1 move  / 100 pts
    ;   2 lines: +3 moves / 400 pts
    ;   3 lines: +6 moves / 1200 pts
    ;   4+lines: +12 moves / 5000 pts
    CALL ui_ClearFooter
    LD A, (VAR_LINES_TURN)
    OR A
    JR NZ, .has_end_lines
    LD B, 3
    LD C, 20
    LD DE, STR_MSG_END_CAST
    CALL ui_PrintStr
    JR .chk_imp_bonus
.has_end_lines:
    CP 1
    JR NZ, .chk_double
    ; SINGLE: +1 move, +100 pts
    LD B, 1
    LD C, 1
    LD DE, STR_MSG_SINGLE
    JR .apply_line_reward
.chk_double:
    CP 2
    JR NZ, .chk_triple
    ; DOUBLE: +3 moves, +400 pts
    LD B, 3
    LD C, 4
    LD DE, STR_MSG_DOUBLE
    JR .apply_line_reward
.chk_triple:
    CP 3
    JR NZ, .quadruple
    ; TRIPLE: +6 moves, +1200 pts
    LD B, 6
    LD C, 12
    LD DE, STR_MSG_TRIPLE
    JR .apply_line_reward
.quadruple:
    ; QUADRUPLE: +12 moves, +5000 pts
    LD B, 12
    LD C, 50
    LD DE, STR_MSG_QUAD

.apply_line_reward:
    PUSH DE
    LD A, (VAR_MOVES_LEFT)
    ADD A, B
    LD (VAR_MOVES_LEFT), A
    CALL score_AddHundreds
    POP DE
    LD B, 4
    LD C, 20
    CALL ui_PrintStr

    ; Check ALL CLEAR bonus (board == 0 after line clear!): +3 moves / +2000 pts
    LD DE, VAR_BOARD
    LD HL, VAR_BOARD
    CALL mask32_TestOverlap
    JR NZ, .chk_imp_bonus
    LD A, (VAR_MOVES_LEFT)
    ADD A, 3
    LD (VAR_MOVES_LEFT), A
    LD C, 20
    CALL score_AddHundreds
    LD B, 2
    LD C, 21
    LD DE, STR_MSG_ALLCLR
    CALL ui_PrintStr

.chk_imp_bonus:
    ; Check Imp Banished bonus (+2 moves / +500 pts per imp)
    LD A, (VAR_IMPS_KILLED)
    OR A
    JR Z, .cap_moves
    LD B, A
.imp_b_loop:
    PUSH BC
    LD A, (VAR_MOVES_LEFT)
    ADD A, 2
    LD (VAR_MOVES_LEFT), A
    LD C, 5
    CALL score_AddHundreds
    POP BC
    DJNZ .imp_b_loop
    LD B, 2
    LD C, 21
    LD DE, STR_MSG_BANISH
    CALL ui_PrintStr

.cap_moves:
    ; Cap MOVES at 20
    LD A, (VAR_MOVES_LEFT)
    CP 21
    JR C, .moves_capped
    LD A, 20
    LD (VAR_MOVES_LEFT), A
.moves_capped:

    ; 3. Advance Turn Counter & Run Imp Movement + Spawning AI
    LD HL, (VAR_TURN_COUNT)
    INC HL
    LD (VAR_TURN_COUNT), HL
    CALL endless_StepImps

    ; 4. Advance NEXT -> CURRENT, roll new NEXT, reset STOCK swap flag
    XOR A
    LD (VAR_STK_SWAPPED), A
    LD A, (VAR_END_NXT_FRM)
    LD (VAR_END_CUR_FRM), A
    LD (VAR_CUR_FORM), A
    CALL rng_NextForm18
    LD (VAR_END_NXT_FRM), A
    CALL cursor_UpdatePieceMask

    ; 5. Redraw Board & UI Panels
    CALL ui_DrawEndlessPanels
    CALL render_board_iso
    CALL spr_UpdateGameplay

    ; 6. Game Over Check: MOVES == 0 after turn resolution
    LD A, (VAR_MOVES_LEFT)
    OR A
    RET NZ

    ; Enter GAME OVER state
    LD A, STATE_GAMEOVER
    LD (VAR_STATE), A
    LD A, SFX_GAMEOVER
    CALL sound_PlaySFX
    CALL ui_ClearFooter
    LD B, 2
    LD C, 20
    LD DE, STR_MSG_GAMEOVER
    CALL ui_PrintStr
    RET

; =============================================================================
; Stage Clear Banner State (STATE_STAGE_CLR) & Game Over State (STATE_GAMEOVER)
; =============================================================================
update_StageClearState:
    ; Keep NOVA spinning in celebration during STATE_STAGE_CLR!
    CALL render_upper_sanctum
    LD A, 1
    LD (VAR_NT_DIRTY), A

    ; Wait for Trigger A or timer expiry to advance to next stage
    LD A, (VAR_INPUT_EDGE)
    BIT 4, A                    ; IN_BTN_A
    JR NZ, .next_stage

    LD HL, VAR_FLASH_TMR
    LD A, (HL)
    OR A
    JP Z, main_loop
    DEC (HL)
    JP main_loop

.next_stage:
    LD A, (VAR_STAGE_IDX)
    INC A
    CP NUM_PUZZLE_STAGES
    JR NC, .all_stages_done
    LD (VAR_STAGE_IDX), A
    CALL puzzle_InitStage
    JP main_loop

.all_stages_done:
    ; All 30 stages conquered!
    XOR A
    LD (VAR_STAGE_IDX), A
    LD A, STATE_GAMEOVER
    LD (VAR_STATE), A
    CALL ui_ClearFooter
    LD B, 2
    LD C, 20
    LD DE, STR_MSG_ALL_STAGES
    CALL ui_PrintStr
    JP main_loop

update_GameOverState:
    LD A, (VAR_AUX_EDGE)
    BIT 1, A                    ; ESC -> Title
    JR NZ, .to_title
    BIT 0, A                    ; R -> Restart
    JR NZ, .restart_mode

    LD A, (VAR_INPUT_EDGE)
    BIT 4, A                    ; Trigger A -> Title
    JP Z, main_loop
.to_title:
    LD A, SFX_CURSOR
    CALL sound_PlaySFX
    CALL enter_TitleState
    JP main_loop
.restart_mode:
    LD A, (VAR_MODE)
    OR A
    JR NZ, .re_endless
    CALL puzzle_InitStage
    JP main_loop
.re_endless:
    CALL endless_InitGame
    JP main_loop

; =============================================================================
; AY-3-8910 3-Channel PSG BGM & Sound Effects Synthesizer
; =============================================================================
psg_Write:
    OUT (PSG_REG), A
    LD A, C
    OUT (PSG_WR), A
    RET

psg_Silence:
    ; Enable Tone A, B, C, disable Noise on Mixer (Reg 7 = $38)
    LD A, 7
    LD C, $38
    CALL psg_Write
    ; Set Volumes A, B, C to 0
    LD A, 8
    LD C, 0
    CALL psg_Write
    LD A, 9
    LD C, 0
    CALL psg_Write
    LD A, 10
    LD C, 0
    CALL psg_Write
    RET

; Trigger SFX ID in A
sound_PlaySFX:
    LD (VAR_SFX_ID), A
    XOR A
    LD (VAR_SFX_TMR), A
    RET

sound_Update:
    ; --- 1. Channel A & B Mystical Arpeggio BGM during Gameplay ---
    LD A, (VAR_STATE)
    CP STATE_TITLE
    JR NZ, .bgm_play
    ; Quiet crystal chord on Title
    LD A, 8
    LD C, 0
    CALL psg_Write
    LD A, 9
    LD C, 0
    CALL psg_Write
    JR .update_sfx

.bgm_play:
    LD A, (VAR_BGM_TICK)
    INC A
    CP 12                       ; Advance note every 12 frames (5 notes/sec)
    JR C, .save_tick
    XOR A
    LD (VAR_BGM_TICK), A

    LD A, (VAR_BGM_STEP)
    INC A
    AND 15
    LD (VAR_BGM_STEP), A
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, BGM_NOTE_TABLE
    ADD HL, DE
    LD C, (HL)                  ; Fine period
    INC HL
    LD B, (HL)                  ; Coarse period
    LD A, 0
    CALL psg_Write
    LD A, 1
    LD C, B
    CALL psg_Write
    LD A, 8
    LD C, 7                     ; Gentle mystical volume 7 on Ch A
    CALL psg_Write
    JR .update_sfx

.save_tick:
    LD (VAR_BGM_TICK), A
    ; Gently decay Ch A envelope on tick 8
    CP 8
    JR NZ, .update_sfx
    LD A, 8
    LD C, 5
    CALL psg_Write

.update_sfx:
    ; --- 2. Channel C Sound Effects ---
    LD A, (VAR_SFX_ID)
    OR A
    RET Z

    LD HL, VAR_SFX_TMR
    LD B, (HL)
    INC (HL)

    CP SFX_CURSOR
    JR Z, .sfx_cursor
    CP SFX_ROTATE
    JR Z, .sfx_rotate
    CP SFX_PLACE
    JR Z, .sfx_place
    CP SFX_CLEAR_1
    JR Z, .sfx_clear1
    CP SFX_CLEAR_MULTI
    JR Z, .sfx_clear_multi
    CP SFX_IMP_BANISH
    JR Z, .sfx_banish
    CP SFX_STAGE_CLEAR
    JR Z, .sfx_stage_clr
    CP SFX_ERROR
    JR Z, .sfx_error
    CP SFX_UNDO
    JR Z, .sfx_undo
    JR .sfx_gameover

.sfx_cursor:
    LD A, B
    CP 3
    JP NC, .sfx_stop
    LD HL, 140
    JR .play_ch_c_vol11

.sfx_rotate:
    LD A, B
    CP 4
    JP NC, .sfx_stop
    LD HL, 110
    JR .play_ch_c_vol11

.sfx_place:
    LD A, B
    CP 6
    JP NC, .sfx_stop
    LD HL, 220
    JR .play_ch_c_vol12

.sfx_undo:
    LD A, B
    CP 6
    JP NC, .sfx_stop
    LD HL, 260
    JR .play_ch_c_vol11

.sfx_error:
    LD A, B
    CP 10
    JP NC, .sfx_stop
    LD HL, 640
    JR .play_ch_c_vol12

.sfx_clear1:
    LD A, B
    CP 16
    JP NC, .sfx_stop
    ; Rising crystal chime
    LD A, 18
    SUB B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    JR .play_ch_c_vol13

.sfx_clear_multi:
    LD A, B
    CP 20
    JP NC, .sfx_stop
    ; High dual-octave fanfare chime
    LD A, 22
    SUB B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    JR .play_ch_c_vol14

.sfx_banish:
    LD A, B
    CP 18
    JP NC, .sfx_stop
    LD A, B
    ADD A, 8
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    JR .play_ch_c_vol14

.sfx_stage_clr:
    LD A, B
    CP 28
    JP NC, .sfx_stop
    LD A, 32
    SUB B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    JR .play_ch_c_vol14

.sfx_gameover:
    LD A, B
    CP 32
    JP NC, .sfx_stop
    LD A, B
    ADD A, 16
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    JR .play_ch_c_vol12

.play_ch_c_vol11:
    LD D, 11
    JR .out_ch_c
.play_ch_c_vol12:
    LD D, 12
    JR .out_ch_c
.play_ch_c_vol13:
    LD D, 13
    JR .out_ch_c
.play_ch_c_vol14:
    LD D, 14
.out_ch_c:
    LD A, 4
    LD C, L
    CALL psg_Write
    LD A, 5
    LD C, H
    CALL psg_Write
    LD A, 10
    LD C, D
    JP psg_Write

.sfx_stop:
    XOR A
    LD (VAR_SFX_ID), A
    LD A, 10
    LD C, 0
    JP psg_Write

; 16-Note Pentatonic Rune Matrix Arpeggio Table (12-bit periods for AY-3-8910)
BGM_NOTE_TABLE:
    DW 428, 381, 320, 285, 254, 285, 320, 381
    DW 480, 428, 381, 320, 285, 320, 381, 428

; =============================================================================
; English UI Strings (Section 1.1 & Section 4.3)
; =============================================================================
STR_HEADER_TITLE:   DB "NOVA:RUNE MATRIX", 0
STR_HDR_PUZ_L:      DB "STAGE ", 0
STR_HDR_NOVA:       DB 253, "NOVA:MATRIX", 253, 0
STR_HDR_STEP:       DB "STEP ", 0

STR_HDR_END_MOV:    DB "MOV:", 0
STR_HDR_END_LIN:    DB "LIN:", 0
STR_HDR_END_SCR:    DB "SCR:", 0

STR_PUZ_HAND:       DB "HAND", 0
STR_END_STOCK:      DB "STOCK", 0
STR_END_NEXT:       DB "NEXT", 0

; Ornate Message Window Control Bars (Row 22, Cols 1..30 = 30 chars: fits FULL words!)
; "(Z)PLACE (X)TURN (C)CARD (U)UNDO (R)RETRY" = 6+1+5+1+5+1+5+1+6 = 31? Wait:
; Let's check exact length:
;   (Z)PLACE = 6 chars (Col 1..6)
;   (X)TURN  = 5 chars (Col 8..12)
;   (C)CARD  = 5 chars (Col 14..18)
;   (U)UNDO  = 5 chars (Col 20..24)
;   (R)RETRY = 6 chars (Col 25..30) -> 6 + 1 + 5 + 1 + 5 + 1 + 5 + 0/1 + 6 = 30 chars!
; Look at that: starting at Col 1 inside the border (Cols 1..30 = 30 chars):
;   Col 1..6  : (Z)PLACE (6)
;   Col 7     : ' '
;   Col 8..12 : (X)TURN  (5)
;   Col 13    : ' '
;   Col 14..18: (C)CARD  (5)
;   Col 19    : ' '
;   Col 20..24: (U)UNDO  (5)
;   Col 25..30: (R)RETRY (6) (since Keycap Badge R has a built-in 1px black margin!)
STR_BOX_CTRL_PUZ:   DB 208, 225, 222, 216, 217, 219, " ", 209, 229, 230, 227, 223, " ", 210, 217, 216, 227, 218, " ", 211, 230, 223, 218, 224, 212, 227, 219, 229, 227, 231, 0
STR_BOX_CTRL_END:   DB " ", 208, 225, 222, 216, 217, 219, "   ", 209, 228, 229, 224, 217, 221, "    ", 213, 226, 230, 220, 229, 0

; Context-Sensitive Tactical Hints inside Ornate Message Window (Row 21, Cols 2..29)
STR_HINT_TUT1:      DB 253, "HINT: FORM 5-IN-A-ROW LINE!", 0
STR_HINT_TUT2:      DB 253, "HINT: CENTER (2,2) X4 LINES", 0
STR_HINT_FLAME:     DB 253, "FLAME: ALWAYS ON! USE IN 5!", 0
STR_HINT_PILLAR:    DB 253, "PILLAR: BLOCKS PLACE & LINE", 0
STR_HINT_BOTH:      DB 253, "USE FLAME & AVOID PILLARS! ", 0
STR_HINT_END_IMP:   DB 253, "CLEAR LINE ON IMP: +2 MOVES", 0
STR_HINT_END_CMB:   DB 253, "2+ LINES RESTORE BIG MOVES!", 0

STR_TITLE_BANNER1:  DB "======================", 0
STR_TITLE_LOGO:     DB 253, " NOVA: RUNE MATRIX ", 253, 0
STR_TITLE_SUB:      DB "ISOMETRIC XOR TACTICS", 0
STR_MENU_PUZZLE:    DB "PUZZLE MODE  (ST.  /30)", 0
STR_MENU_ENDLESS:   DB "ENDLESS MODE (SURVIVAL)", 0
STR_TITLE_RULE1:    DB "PLACE 3-RUNE PIECES TO XOR", 0
STR_TITLE_RULE2:    DB "FORM 5-IN-A-ROW TO BANISH!", 0
STR_TITLE_PROMPT:   DB "PRESS ", 208, " OR SPACE TO START", 0
STR_CREDIT_1:       DB "(C)2026 BRAIN CATALYST", 0
STR_CREDIT_2:       DB "TAK.H / ALL RIGHTS RESERVED.", 0

STR_MSG_PUZ_START:  DB "NOVA: CLEAR ALL RUNES!   ", 0
STR_MSG_PUZ_CAST:   DB "NOVA CASTS RUNE MATRIX!  ", 0
STR_MSG_END_START:  DB "NOVA: BANISH THE IMPS!   ", 0
STR_MSG_END_CAST:   DB "RUNE MATRIX INVOKED!     ", 0
STR_MSG_LINE_CLR:   DB "5-RUNE LINE! NOVA CHEERS", 0
STR_MSG_UNDONE:     DB "TIME REWOUND (1 STEP)  ", 0
STR_MSG_PUZ_FAIL:   DB "FAILED! ", 211, " UNDO / ", 212, " RETRY ", 0
STR_MSG_STAGE_CLR:  DB "STAGE CLEAR! PRESS ", 208, "/SPC", 0
STR_MSG_SINGLE:     DB "SINGLE LINE! +1 MOVE    ", 0
STR_MSG_DOUBLE:     DB "DOUBLE! +3 MOVES +400PT ", 0
STR_MSG_TRIPLE:     DB "TRIPLE! +6 MOVES +1200PT", 0
STR_MSG_QUAD:       DB "QUADRUPLE! +12 MOVES!!  ", 0
STR_MSG_ALLCLR:     DB 253, "ALL CLEAR! +3 MOVES +2000!", 0
STR_MSG_BANISH:     DB 253, "IMP BANISHED! +2 MOV +500!", 0
STR_MSG_GAMEOVER:   DB "GAME OVER! ", 212, " RETRY / ", 213, " QUIT", 0
STR_MSG_ALL_STAGES: DB "ALL 30 STAGES CONQUERED!!", 0

; =============================================================================
; Auto-generated Lookup Tables by build.py
; =============================================================================

CELL_BIT_MASK_TABLE:
    DB $01, $00, $00, $00 ; bit 0
    DB $02, $00, $00, $00 ; bit 1
    DB $04, $00, $00, $00 ; bit 2
    DB $08, $00, $00, $00 ; bit 3
    DB $10, $00, $00, $00 ; bit 4
    DB $20, $00, $00, $00 ; bit 5
    DB $40, $00, $00, $00 ; bit 6
    DB $80, $00, $00, $00 ; bit 7
    DB $00, $01, $00, $00 ; bit 8
    DB $00, $02, $00, $00 ; bit 9
    DB $00, $04, $00, $00 ; bit 10
    DB $00, $08, $00, $00 ; bit 11
    DB $00, $10, $00, $00 ; bit 12
    DB $00, $20, $00, $00 ; bit 13
    DB $00, $40, $00, $00 ; bit 14
    DB $00, $80, $00, $00 ; bit 15
    DB $00, $00, $01, $00 ; bit 16
    DB $00, $00, $02, $00 ; bit 17
    DB $00, $00, $04, $00 ; bit 18
    DB $00, $00, $08, $00 ; bit 19
    DB $00, $00, $10, $00 ; bit 20
    DB $00, $00, $20, $00 ; bit 21
    DB $00, $00, $40, $00 ; bit 22
    DB $00, $00, $80, $00 ; bit 23
    DB $00, $00, $00, $01 ; bit 24

LINES_MASK_TABLE:
    DB $1F, $00, $00, $00 ; line 0
    DB $E0, $03, $00, $00 ; line 1
    DB $00, $7C, $00, $00 ; line 2
    DB $00, $80, $0F, $00 ; line 3
    DB $00, $00, $F0, $01 ; line 4
    DB $21, $84, $10, $00 ; line 5
    DB $42, $08, $21, $00 ; line 6
    DB $84, $10, $42, $00 ; line 7
    DB $08, $21, $84, $00 ; line 8
    DB $10, $42, $08, $01 ; line 9
    DB $41, $10, $04, $01 ; line 10
    DB $10, $11, $11, $00 ; line 11

CELL_NT_OFFSET_TABLE:
    DW $00EF ; (0,0) col=15 row=7
    DW $0111 ; (1,0) col=17 row=8
    DW $0133 ; (2,0) col=19 row=9
    DW $0155 ; (3,0) col=21 row=10
    DW $0177 ; (4,0) col=23 row=11
    DW $010D ; (0,1) col=13 row=8
    DW $012F ; (1,1) col=15 row=9
    DW $0151 ; (2,1) col=17 row=10
    DW $0173 ; (3,1) col=19 row=11
    DW $0195 ; (4,1) col=21 row=12
    DW $012B ; (0,2) col=11 row=9
    DW $014D ; (1,2) col=13 row=10
    DW $016F ; (2,2) col=15 row=11
    DW $0191 ; (3,2) col=17 row=12
    DW $01B3 ; (4,2) col=19 row=13
    DW $0149 ; (0,3) col=9 row=10
    DW $016B ; (1,3) col=11 row=11
    DW $018D ; (2,3) col=13 row=12
    DW $01AF ; (3,3) col=15 row=13
    DW $01D1 ; (4,3) col=17 row=14
    DW $0167 ; (0,4) col=7 row=11
    DW $0189 ; (1,4) col=9 row=12
    DW $01AB ; (2,4) col=11 row=13
    DW $01CD ; (3,4) col=13 row=14
    DW $01EF ; (4,4) col=15 row=15

CELL_SPRITE_XY_TABLE:
    DB $78, $37 ; (0,0) px=112 py=56
    DB $88, $3F ; (1,0) px=128 py=64
    DB $98, $47 ; (2,0) px=144 py=72
    DB $A8, $4F ; (3,0) px=160 py=80
    DB $B8, $57 ; (4,0) px=176 py=88
    DB $68, $3F ; (0,1) px=96 py=64
    DB $78, $47 ; (1,1) px=112 py=72
    DB $88, $4F ; (2,1) px=128 py=80
    DB $98, $57 ; (3,1) px=144 py=88
    DB $A8, $5F ; (4,1) px=160 py=96
    DB $58, $47 ; (0,2) px=80 py=72
    DB $68, $4F ; (1,2) px=96 py=80
    DB $78, $57 ; (2,2) px=112 py=88
    DB $88, $5F ; (3,2) px=128 py=96
    DB $98, $67 ; (4,2) px=144 py=104
    DB $48, $4F ; (0,3) px=64 py=80
    DB $58, $57 ; (1,3) px=80 py=88
    DB $68, $5F ; (2,3) px=96 py=96
    DB $78, $67 ; (3,3) px=112 py=104
    DB $88, $6F ; (4,3) px=128 py=112
    DB $38, $57 ; (0,4) px=48 py=88
    DB $48, $5F ; (1,4) px=64 py=96
    DB $58, $67 ; (2,4) px=80 py=104
    DB $68, $6F ; (3,4) px=96 py=112
    DB $78, $77 ; (4,4) px=112 py=120

OUTER_RIM_COUNT EQU 30
OUTER_RIM_TABLE:
    DW $00EE
    DB $A8
    DW $010C
    DB $A8
    DW $012A
    DB $A8
    DW $0148
    DB $A8
    DW $0166
    DB $A8
    DW $00F1
    DB $A9
    DW $0113
    DB $A9
    DW $0135
    DB $A9
    DW $0157
    DB $A9
    DW $0179
    DB $A9
    DW $0186
    DB $AA
    DW $01A7
    DB $AC
    DW $01A8
    DB $AA
    DW $01C9
    DB $AC
    DW $01CA
    DB $AA
    DW $01EB
    DB $AC
    DW $01EC
    DB $AA
    DW $020D
    DB $AC
    DW $020E
    DB $AA
    DW $022F
    DB $AC
    DW $0199
    DB $AB
    DW $01B8
    DB $AD
    DW $01B7
    DB $AB
    DW $01D6
    DB $AD
    DW $01D5
    DB $AB
    DW $01F4
    DB $AD
    DW $01F3
    DB $AB
    DW $0212
    DB $AD
    DW $0211
    DB $AB
    DW $0230
    DB $AD

PIECE_FORM_START_TABLE:
    DB 0, 2, 6, 8, 16
PIECE_FORM_COUNT_TABLE:
    DB 2, 4, 2, 8, 4

; Each form has 3 points: (dx0-1, dy0-1, dx1-1, dy1-1, dx2-1, dy2-1) in [-1..+1]
FORM_DELTA_TABLE:
    DB $FF, $00, $00, $00, $01, $00 ; Form 00 (Piece 0.0)
    DB $00, $FF, $00, $00, $00, $01 ; Form 01 (Piece 0.1)
    DB $FF, $FF, $FF, $00, $00, $00 ; Form 02 (Piece 1.0)
    DB $00, $FF, $01, $FF, $00, $00 ; Form 03 (Piece 1.1)
    DB $00, $00, $01, $00, $01, $01 ; Form 04 (Piece 1.2)
    DB $00, $00, $FF, $01, $00, $01 ; Form 05 (Piece 1.3)
    DB $FF, $FF, $00, $00, $01, $01 ; Form 06 (Piece 2.0)
    DB $01, $FF, $00, $00, $FF, $01 ; Form 07 (Piece 2.1)
    DB $FF, $FF, $00, $00, $01, $00 ; Form 08 (Piece 3.0)
    DB $01, $FF, $00, $FF, $FF, $00 ; Form 09 (Piece 3.1)
    DB $00, $FF, $00, $00, $01, $01 ; Form 10 (Piece 3.2)
    DB $00, $FF, $01, $00, $01, $01 ; Form 11 (Piece 3.3)
    DB $FF, $00, $00, $00, $01, $01 ; Form 12 (Piece 3.4)
    DB $01, $00, $00, $01, $FF, $01 ; Form 13 (Piece 3.5)
    DB $FF, $FF, $00, $00, $00, $01 ; Form 14 (Piece 3.6)
    DB $FF, $FF, $FF, $00, $00, $01 ; Form 15 (Piece 3.7)
    DB $00, $FF, $FF, $00, $01, $00 ; Form 16 (Piece 4.0)
    DB $00, $FF, $01, $00, $00, $01 ; Form 17 (Piece 4.1)
    DB $FF, $00, $01, $00, $00, $01 ; Form 18 (Piece 4.2)
    DB $00, $FF, $FF, $00, $00, $01 ; Form 19 (Piece 4.3)

; Bounding-box valid cursor range for each form: (min_bx, max_bx, min_by, max_by)
FORM_BOUNDS_TABLE:
    DB 1, 3, 0, 4 ; Form 00 (Piece 0.0)
    DB 0, 4, 1, 3 ; Form 01 (Piece 0.1)
    DB 1, 4, 1, 4 ; Form 02 (Piece 1.0)
    DB 0, 3, 1, 4 ; Form 03 (Piece 1.1)
    DB 0, 3, 0, 3 ; Form 04 (Piece 1.2)
    DB 1, 4, 0, 3 ; Form 05 (Piece 1.3)
    DB 1, 3, 1, 3 ; Form 06 (Piece 2.0)
    DB 1, 3, 1, 3 ; Form 07 (Piece 2.1)
    DB 1, 3, 1, 4 ; Form 08 (Piece 3.0)
    DB 1, 3, 1, 4 ; Form 09 (Piece 3.1)
    DB 0, 3, 1, 3 ; Form 10 (Piece 3.2)
    DB 0, 3, 1, 3 ; Form 11 (Piece 3.3)
    DB 1, 3, 0, 3 ; Form 12 (Piece 3.4)
    DB 1, 3, 0, 3 ; Form 13 (Piece 3.5)
    DB 1, 4, 1, 3 ; Form 14 (Piece 3.6)
    DB 1, 4, 1, 3 ; Form 15 (Piece 3.7)
    DB 1, 3, 1, 4 ; Form 16 (Piece 4.0)
    DB 0, 3, 1, 3 ; Form 17 (Piece 4.1)
    DB 1, 3, 0, 3 ; Form 18 (Piece 4.2)
    DB 1, 4, 1, 3 ; Form 19 (Piece 4.3)

PERIMETER_16_TABLE:
    DB 0, 1, 2, 3, 4, 5, 9, 10, 14, 15, 19, 20, 21, 22, 23, 24

ADJACENT_4_TABLE:
    DB $FF, $05, $FF, $01 ; cell 0 (0,0)
    DB $FF, $06, $00, $02 ; cell 1 (1,0)
    DB $FF, $07, $01, $03 ; cell 2 (2,0)
    DB $FF, $08, $02, $04 ; cell 3 (3,0)
    DB $FF, $09, $03, $FF ; cell 4 (4,0)
    DB $00, $0A, $FF, $06 ; cell 5 (0,1)
    DB $01, $0B, $05, $07 ; cell 6 (1,1)
    DB $02, $0C, $06, $08 ; cell 7 (2,1)
    DB $03, $0D, $07, $09 ; cell 8 (3,1)
    DB $04, $0E, $08, $FF ; cell 9 (4,1)
    DB $05, $0F, $FF, $0B ; cell 10 (0,2)
    DB $06, $10, $0A, $0C ; cell 11 (1,2)
    DB $07, $11, $0B, $0D ; cell 12 (2,2)
    DB $08, $12, $0C, $0E ; cell 13 (3,2)
    DB $09, $13, $0D, $FF ; cell 14 (4,2)
    DB $0A, $14, $FF, $10 ; cell 15 (0,3)
    DB $0B, $15, $0F, $11 ; cell 16 (1,3)
    DB $0C, $16, $10, $12 ; cell 17 (2,3)
    DB $0D, $17, $11, $13 ; cell 18 (3,3)
    DB $0E, $18, $12, $FF ; cell 19 (4,3)
    DB $0F, $FF, $FF, $15 ; cell 20 (0,4)
    DB $10, $FF, $14, $16 ; cell 21 (1,4)
    DB $11, $FF, $15, $17 ; cell 22 (2,4)
    DB $12, $FF, $16, $18 ; cell 23 (3,4)
    DB $13, $FF, $17, $FF ; cell 24 (4,4)

; --- SCREEN 1 Pattern Generator Table (2048 bytes) ---
PGT_DATA:
    DB $00, $00, $00, $00, $00, $00, $00, $00, $3F, $7F, $63, $67, $64, $60, $60, $60
    DB $FF, $00, $FF, $00, $00, $00, $00, $00, $FC, $FE, $C6, $E6, $26, $06, $06, $06
    DB $60, $60, $60, $60, $60, $60, $60, $60, $06, $06, $06, $06, $06, $06, $06, $06
    DB $60, $60, $60, $64, $67, $63, $7F, $3F, $00, $00, $00, $00, $00, $FF, $00, $FF
    DB $00, $00, $00, $18, $18, $00, $00, $00, $18, $3C, $7E, $FF, $FF, $7E, $3C, $18
    DB $FF, $00, $7E, $7E, $7E, $7E, $00, $FF, $FF, $00, $00, $18, $18, $00, $00, $FF
    DB $18, $3C, $7E, $DB, $FF, $7E, $3C, $18, $AA, $55, $AA, $55, $AA, $55, $AA, $55
    DB $FF, $FF, $00, $00, $00, $00, $FF, $FF, $06, $06, $06, $26, $E6, $C6, $FE, $FC
    DB $00, $00, $00, $18, $18, $00, $00, $00, $18, $3C, $7E, $DB, $DB, $7E, $3C, $18
    DB $10, $18, $1C, $1E, $1C, $18, $10, $00, $08, $18, $38, $78, $38, $18, $08, $00
    DB $18, $3C, $7E, $FF, $7E, $3C, $18, $00, $3C, $7E, $FF, $FF, $7E, $3C, $18, $3C
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $18, $24, $24, $18, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $18, $3C, $3C, $18, $18, $00, $18, $00
    DB $66, $66, $24, $00, $00, $00, $00, $00, $24, $7E, $24, $24, $7E, $24, $00, $00
    DB $18, $3E, $60, $3C, $06, $7C, $18, $00, $62, $64, $08, $10, $26, $46, $00, $00
    DB $38, $44, $38, $72, $4C, $44, $3A, $00, $18, $18, $10, $00, $00, $00, $00, $00
    DB $0C, $18, $30, $30, $30, $18, $0C, $00, $30, $18, $0C, $0C, $0C, $18, $30, $00
    DB $00, $24, $18, $7E, $18, $24, $00, $00, $00, $18, $18, $7E, $18, $18, $00, $00
    DB $00, $00, $00, $00, $00, $18, $18, $30, $00, $00, $00, $7E, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $18, $18, $00, $02, $04, $08, $18, $20, $40, $80, $00
    DB $3C, $66, $CE, $D6, $E6, $CC, $78, $00, $18, $38, $78, $18, $18, $18, $7E, $00
    DB $3C, $66, $06, $1C, $70, $C6, $FE, $00, $7C, $C6, $06, $3C, $06, $C6, $7C, $00
    DB $0E, $1E, $36, $66, $FE, $06, $0F, $00, $FE, $C0, $FC, $06, $06, $C6, $7C, $00
    DB $3C, $60, $C0, $FC, $C6, $C6, $7C, $00, $FE, $C6, $0C, $18, $30, $30, $30, $00
    DB $3C, $66, $66, $3C, $66, $66, $3C, $00, $3C, $66, $66, $3E, $06, $0C, $78, $00
    DB $00, $18, $18, $00, $18, $18, $00, $00, $00, $18, $18, $00, $18, $18, $30, $00
    DB $0C, $18, $30, $60, $30, $18, $0C, $00, $00, $00, $7E, $00, $7E, $00, $00, $00
    DB $30, $18, $0C, $06, $0C, $18, $30, $00, $3C, $66, $0C, $18, $18, $00, $18, $00
    DB $3C, $66, $DE, $DE, $DE, $C0, $7C, $00, $18, $3C, $66, $C6, $FE, $C6, $E7, $00
    DB $FC, $66, $66, $7C, $66, $66, $FC, $00, $3C, $66, $C0, $C0, $C0, $66, $3C, $00
    DB $F8, $6C, $66, $66, $66, $6C, $F8, $00, $FE, $62, $60, $7C, $60, $62, $FE, $00
    DB $FE, $62, $60, $7C, $60, $60, $F0, $00, $3C, $66, $C0, $CE, $C6, $66, $3E, $00
    DB $E7, $C6, $C6, $FE, $C6, $C6, $E7, $00, $7E, $18, $18, $18, $18, $18, $7E, $00
    DB $1F, $06, $06, $06, $C6, $C6, $7C, $00, $E6, $6C, $78, $70, $78, $6C, $E6, $00
    DB $F0, $60, $60, $60, $60, $62, $FE, $00, $C3, $E7, $FF, $DB, $C3, $C3, $E7, $00
    DB $C6, $E6, $F6, $DE, $CE, $C6, $E6, $00, $3C, $66, $C3, $C3, $C3, $66, $3C, $00
    DB $FC, $66, $66, $7C, $60, $60, $F0, $00, $3C, $66, $C3, $C3, $CF, $6C, $36, $00
    DB $FC, $66, $66, $7C, $6C, $66, $E7, $00, $3C, $66, $60, $3C, $06, $66, $3C, $00
    DB $FE, $99, $18, $18, $18, $18, $3C, $00, $E7, $C6, $C6, $C6, $C6, $C6, $7C, $00
    DB $E7, $C6, $C6, $6C, $6C, $38, $10, $00, $C3, $C3, $C3, $DB, $FF, $E7, $C3, $00
    DB $E7, $C6, $6C, $38, $6C, $C6, $E7, $00, $E7, $C6, $6C, $38, $18, $18, $3C, $00
    DB $FE, $86, $0C, $18, $30, $62, $FE, $00, $3E, $30, $30, $30, $30, $30, $3E, $00
    DB $00, $7E, $7E, $7E, $7E, $7E, $7E, $00, $7C, $0C, $0C, $0C, $0C, $0C, $7C, $00
    DB $10, $38, $6C, $C6, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $FF
    DB $FF, $00, $3C, $7E, $7E, $3C, $00, $FF, $FF, $00, $FF, $00, $00, $FF, $00, $FF
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $3C, $7E, $DB, $FF, $FF, $7E, $66, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $0F, $3F, $70, $60, $E0, $E0, $E0, $70, $F0, $FC, $0E, $06, $07, $07, $07, $0E
    DB $70, $7C, $FF, $FB, $DF, $DF, $5F, $1F, $0E, $3E, $FF, $DF, $FB, $FB, $FA, $F8
    DB $3F, $7E, $7E, $EE, $EE, $FE, $1C, $00, $FC, $7E, $7E, $77, $77, $7F, $38, $00
    DB $3F, $7D, $F7, $EE, $7C, $3F, $38, $00, $FC, $BE, $77, $77, $3E, $FC, $1C, $00
    DB $18, $3C, $66, $C3, $C3, $66, $3C, $18, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0C, $31, $C3, $06, $0D, $1B, $35, $C0, $30, $8C, $C3, $60, $B0, $D8, $AC
    DB $35, $1B, $0D, $06, $C3, $31, $0C, $03, $AC, $D8, $B0, $60, $C3, $8C, $30, $C0
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0D, $33, $C7, $0F, $1F, $3E, $7D, $C0, $B0, $CC, $E3, $F0, $F8, $7C, $BE
    DB $7D, $3E, $1F, $0F, $C7, $33, $0D, $03, $BE, $7C, $F8, $F0, $E3, $CC, $B0, $C0
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0D, $35, $CD, $1B, $37, $6F, $5D, $C0, $B0, $AC, $B3, $D8, $EC, $F6, $BA
    DB $7F, $3F, $1F, $0F, $C7, $33, $0D, $03, $FE, $FC, $F8, $F0, $E3, $CC, $B0, $C0
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0F, $3F, $FB, $7F, $6B, $6B, $7F, $C0, $F0, $FC, $DF, $FE, $D6, $D6, $FE
    DB $6B, $6B, $6B, $7F, $FF, $3F, $0F, $03, $D6, $D6, $D6, $FE, $FF, $FC, $F0, $C0
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0F, $3F, $FF, $1F, $3F, $7F, $FF, $C0, $F0, $FC, $FF, $F8, $FC, $FE, $FF
    DB $FF, $7F, $3F, $1F, $FF, $3F, $0F, $03, $FF, $FE, $FC, $F8, $FF, $FC, $F0, $C0
    DB $1F, $3F, $7F, $FF, $FF, $7F, $3F, $1F, $F8, $FC, $FE, $FF, $FF, $FE, $FC, $F8
    DB $AA, $55, $FF, $FF, $FF, $FF, $55, $AA, $3C, $7E, $FF, $FF, $FF, $FF, $7E, $3C
    DB $00, $00, $00, $00, $03, $0D, $35, $CA, $00, $00, $00, $00, $C0, $B0, $AC, $53
    DB $CA, $35, $0D, $03, $41, $30, $0C, $03, $53, $AC, $B0, $C0, $82, $0C, $30, $C0
    DB $40, $30, $0C, $03, $00, $00, $00, $00, $02, $0C, $30, $C0, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $04, $00, $38, $24, $38, $20, $20, $04, $20, $00, $54, $38, $10, $10, $10, $20
    DB $00, $08, $38, $24, $38, $2C, $24, $00, $00, $10, $44, $6C, $54, $6C, $44, $00
    DB $02, $00, $1C, $20, $18, $04, $38, $08, $40, $00, $24, $34, $2C, $24, $00, $10
    DB $00, $04, $10, $38, $54, $10, $10, $00, $00, $20, $08, $1C, $2A, $08, $08, $00
    DB $00, $00, $CC, $33, $CC, $33, $00, $00, $00, $00, $66, $99, $66, $99, $00, $00
    DB $00, $00, $33, $CC, $33, $CC, $00, $00, $00, $00, $99, $66, $99, $66, $00, $00
    DB $18, $3C, $66, $DB, $DB, $66, $3C, $18, $00, $18, $24, $5A, $5A, $24, $18, $00
    DB $00, $24, $18, $7E, $7E, $18, $24, $00, $03, $0C, $30, $C0, $00, $00, $00, $00
    DB $00, $03, $0C, $38, $38, $0C, $03, $00, $00, $C0, $30, $1C, $1C, $30, $C0, $00
    DB $00, $18, $18, $7E, $18, $18, $00, $00, $00, $00, $18, $24, $18, $00, $00, $00
    DB $01, $03, $07, $0C, $18, $30, $60, $C0, $80, $C0, $E0, $30, $18, $0C, $06, $03
    DB $18, $24, $42, $99, $99, $42, $24, $18, $00, $00, $00, $18, $18, $00, $00, $00
    DB $00, $00, $00, $10, $00, $00, $00, $00, $00, $04, $00, $00, $00, $20, $00, $00
    DB $00, $10, $38, $10, $00, $00, $00, $00, $18, $18, $18, $18, $18, $18, $18, $18
    DB $06, $06, $06, $26, $E6, $C6, $FE, $FC, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $7C, $82, $F6, $EE, $DE, $82, $7C, $00, $7C, $BA, $D6, $EE, $D6, $BA, $7C, $00
    DB $7C, $C6, $BE, $BE, $BE, $C6, $7C, $00, $7C, $BA, $BA, $BA, $BA, $C6, $7C, $00
    DB $7C, $86, $BA, $86, $B6, $BA, $7C, $00, $7C, $C6, $BA, $BA, $B2, $CA, $7C, $00
    DB $7C, $EE, $D6, $BA, $82, $BA, $7C, $00, $7C, $86, $BA, $86, $BA, $86, $7C, $00
    DB $00, $38, $6C, $FE, $C6, $C6, $00, $00, $00, $7C, $C0, $C0, $C0, $7C, $00, $00
    DB $00, $F8, $CC, $C6, $CC, $F8, $00, $00, $00, $FE, $C0, $F8, $C0, $FE, $00, $00
    DB $00, $7E, $18, $18, $18, $7E, $00, $00, $00, $C6, $CC, $F0, $CC, $C6, $00, $00
    DB $00, $C0, $C0, $C0, $C0, $FE, $00, $00, $00, $C6, $E6, $F6, $DE, $C6, $00, $00
    DB $00, $7C, $C6, $C6, $C6, $7C, $00, $00, $00, $FC, $C6, $FC, $C0, $C0, $00, $00
    DB $00, $7C, $C6, $C6, $CE, $7E, $03, $00, $00, $FC, $C6, $FC, $CC, $C6, $00, $00
    DB $00, $7C, $C0, $7C, $06, $FC, $00, $00, $00, $FE, $18, $18, $18, $18, $00, $00
    DB $00, $C6, $C6, $C6, $C6, $7C, $00, $00, $00, $C6, $6C, $38, $18, $18, $00, $00
    DB $06, $19, $20, $52, $76, $3C, $18, $03, $0D, $32, $04, $52, $76, $3C, $18, $03
    DB $18, $3C, $66, $DB, $66, $3C, $98, $18, $D8, $F8, $FC, $FE, $DE, $9C, $18, $18
    DB $38, $7C, $D6, $7C, $38, $70, $E0, $C0, $C0, $F0, $7C, $3F, $1B, $0F, $26, $48
    DB $49, $2A, $1C, $FF, $7F, $3E, $1C, $08, $98, $98, $18, $18, $18, $10, $00, $00
    DB $3F, $7F, $7B, $7D, $3F, $1F, $07, $03, $03, $07, $0F, $1F, $3F, $1F, $00, $00
    DB $C0, $E0, $F0, $F8, $FC, $F8, $00, $00, $1F, $3F, $73, $E1, $01, $01, $01, $19
    DB $E0, $F8, $FC, $FE, $FE, $FE, $FC, $F8, $1F, $3F, $7F, $FB, $F3, $7F, $3F, $1F
    DB $F8, $FC, $FE, $FF, $FB, $F0, $F8, $FC, $E0, $F8, $CC, $86, $80, $80, $80, $98
    DB $03, $06, $0C, $18, $30, $60, $C0, $80, $00, $00, $00, $FF, $FF, $00, $00, $00
    DB $80, $C0, $60, $30, $18, $0C, $06, $03, $18, $66, $42, $99, $99, $42, $66, $18
    DB $FF, $00, $FF, $18, $3C, $18, $00, $00, $00, $18, $3C, $7E, $3C, $18, $00, $00
    DB $24, $7E, $FF, $7E, $3C, $18, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00

; --- SCREEN 1 Color Table (32 bytes) ---
CT_DATA:
    DB $51, $71, $B1, $E1, $F1, $F1, $B1, $B1, $F1, $F1, $F1, $F1, $71, $91, $21, $D1
    DB $51, $71, $B1, $E1, $F1, $51, $71, $D1, $B1, $51, $71, $51, $51, $B1, $21, $B1

; --- Sprite Pattern Generator Table (576 bytes) ---
SPT_DATA:
    DB $00, $01, $07, $1F, $39, $73, $E7, $E7, $E7, $73, $39, $1F, $07, $01, $00, $00
    DB $00, $80, $E0, $F8, $9C, $CE, $E7, $E7, $E7, $CE, $9C, $F8, $E0, $80, $00, $00
    DB $00, $01, $06, $19, $36, $63, $C1, $C3, $C1, $63, $36, $19, $06, $01, $00, $00
    DB $00, $80, $60, $98, $6C, $C6, $83, $C3, $83, $C6, $6C, $98, $60, $80, $00, $00
    DB $00, $00, $00, $0C, $1E, $0F, $07, $03, $07, $0F, $1E, $0C, $00, $00, $00, $00
    DB $00, $00, $00, $30, $78, $F0, $E0, $C0, $E0, $F0, $78, $30, $00, $00, $00, $00
    DB $10, $38, $9F, $FF, $7D, $7F, $3C, $1F, $3F, $0F, $1F, $18, $30, $00, $00, $00
    DB $08, $1C, $F9, $FE, $B6, $FE, $3C, $F8, $F8, $F0, $F8, $18, $0C, $00, $00, $00
    DB $00, $10, $18, $1F, $3D, $3F, $7C, $FF, $EF, $8F, $0F, $0C, $18, $00, $00, $00
    DB $00, $08, $18, $F8, $B4, $FC, $3E, $FF, $FE, $F1, $F0, $30, $18, $00, $00, $00
    DB $06, $1E, $23, $23, $2B, $17, $03, $0C, $06, $02, $04, $04, $04, $0E, $0E, $04
    DB $60, $78, $C4, $C4, $D4, $E8, $C0, $30, $60, $40, $20, $20, $20, $70, $70, $20
    DB $01, $01, $00, $08, $04, $00, $00, $00, $01, $01, $00, $00, $00, $01, $01, $00
    DB $80, $80, $00, $10, $20, $00, $00, $00, $80, $80, $00, $00, $00, $80, $80, $00
    DB $0E, $1E, $23, $23, $2B, $17, $03, $0C, $06, $02, $02, $02, $04, $0E, $0E, $08
    DB $70, $78, $C4, $C4, $D4, $E8, $C0, $30, $60, $40, $10, $10, $20, $70, $70, $10
    DB $81, $41, $00, $08, $04, $00, $00, $00, $81, $01, $00, $00, $00, $01, $01, $00
    DB $81, $82, $00, $10, $20, $00, $00, $00, $81, $80, $00, $00, $00, $80, $80, $00
    DB $06, $1E, $2F, $23, $2F, $16, $03, $0C, $06, $02, $04, $04, $04, $0E, $0E, $04
    DB $60, $78, $C4, $C4, $D4, $68, $C0, $30, $60, $40, $20, $20, $20, $70, $70, $20
    DB $81, $01, $00, $00, $00, $00, $00, $00, $01, $01, $00, $00, $00, $01, $01, $00
    DB $81, $80, $00, $10, $20, $00, $00, $00, $80, $80, $00, $00, $00, $80, $80, $00
    DB $0E, $1E, $2F, $23, $2F, $16, $03, $0C, $06, $02, $04, $04, $0E, $0E, $04, $00
    DB $70, $78, $F4, $C4, $F4, $68, $C0, $30, $60, $40, $20, $20, $70, $70, $20, $00
    DB $81, $41, $00, $00, $00, $00, $00, $00, $81, $01, $00, $00, $01, $01, $00, $00
    DB $81, $82, $00, $00, $00, $00, $00, $00, $81, $80, $00, $00, $80, $80, $00, $00
    DB $0C, $19, $1D, $07, $27, $1E, $0C, $07, $0C, $0C, $04, $04, $02, $0D, $0D, $04
    DB $00, $80, $80, $80, $80, $80, $00, $00, $00, $00, $80, $80, $40, $E0, $E0, $40
    DB $02, $06, $00, $18, $18, $00, $00, $00, $10, $00, $00, $00, $00, $02, $02, $00
    DB $01, $02, $00, $00, $00, $00, $00, $00, $02, $00, $00, $00, $00, $00, $00, $00
    DB $00, $01, $01, $01, $01, $01, $00, $00, $00, $00, $01, $01, $02, $07, $07, $02
    DB $30, $98, $B8, $E0, $E4, $78, $30, $E0, $30, $30, $20, $20, $40, $B0, $B0, $20
    DB $80, $40, $00, $00, $00, $00, $00, $00, $40, $00, $00, $00, $00, $00, $00, $00
    DB $40, $60, $00, $18, $18, $00, $00, $00, $08, $00, $00, $00, $00, $40, $40, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00

; =============================================================================
; Auto-generated by generate_stages.py — 30 Verified Puzzle Stages
; Format per stage (13 + N bytes):
;   +0..+3  : init_board (uint32_t LE, 25-bit mask)
;   +4..+7  : blocked_mask (uint32_t LE, 25-bit mask)
;   +8..+11 : anchor_mask (uint32_t LE, 25-bit mask)
;   +12     : N (uint8_t, hand size 3..6)
;   +13..   : hand[0..N-1] (uint8_t piece IDs 0..4)
; =============================================================================
NUM_PUZZLE_STAGES EQU 30

STAGE_PTR_TABLE:
    DW STAGE_DATA_01
    DW STAGE_DATA_02
    DW STAGE_DATA_03
    DW STAGE_DATA_04
    DW STAGE_DATA_05
    DW STAGE_DATA_06
    DW STAGE_DATA_07
    DW STAGE_DATA_08
    DW STAGE_DATA_09
    DW STAGE_DATA_10
    DW STAGE_DATA_11
    DW STAGE_DATA_12
    DW STAGE_DATA_13
    DW STAGE_DATA_14
    DW STAGE_DATA_15
    DW STAGE_DATA_16
    DW STAGE_DATA_17
    DW STAGE_DATA_18
    DW STAGE_DATA_19
    DW STAGE_DATA_20
    DW STAGE_DATA_21
    DW STAGE_DATA_22
    DW STAGE_DATA_23
    DW STAGE_DATA_24
    DW STAGE_DATA_25
    DW STAGE_DATA_26
    DW STAGE_DATA_27
    DW STAGE_DATA_28
    DW STAGE_DATA_29
    DW STAGE_DATA_30

; Stage 01 [TUTORIAL-1] N=3 Win=6/27000 (0.02%) Sol: P0(F0@(3,1)) -> P0(F0@(2,2)) -> P0(F0@(1,3))
STAGE_DATA_01:
    DB $60, $44, $0C, $00, $00, $00, $00, $00, $00, $00, $00, $00, $03, $00, $00, $00
; Stage 02 [TUTORIAL-2] N=3 Win=6/27000 (0.02%) Sol: P0(F0@(3,0)) -> P0(F0@(2,2)) -> P0(F1@(2,1))
STAGE_DATA_02:
    DB $03, $44, $42, $00, $00, $00, $00, $00, $00, $00, $00, $00, $03, $00, $00, $00
; Stage 03 [TUTORIAL-3] N=3 Win=16/16200 (0.10%) Sol: P0(F0@(1,2)) -> P0(F1@(2,1)) -> P2(F6@(2,2))
STAGE_DATA_03:
    DB $85, $0C, $00, $01, $00, $00, $00, $00, $00, $00, $00, $00, $03, $00, $00, $02
; Stage 04 [TUTORIAL-4] N=3 Win=18/57600 (0.03%) Sol: P0(F0@(1,0)) -> P0(F0@(3,4)) -> P1(F3@(2,3))
STAGE_DATA_04:
    DB $83, $4C, $80, $01, $00, $00, $00, $00, $00, $00, $00, $00, $03, $00, $00, $01
; Stage 05 [TUTORIAL-5] N=3 Win=10/43200 (0.02%) Sol: P0(F0@(1,0)) -> P0(F0@(3,4)) -> P4(F18@(2,2))
STAGE_DATA_05:
    DB $83, $54, $80, $01, $00, $00, $00, $00, $00, $00, $00, $00, $03, $00, $00, $04
; Stage 06 [INITIATE-ANCHOR] N=3 Win=6/20736 (0.03%) Sol: P1(F5@(1,3)) -> P2(F6@(1,1)) -> P2(F6@(2,2))
STAGE_DATA_06:
    DB $28, $A5, $A1, $01, $00, $00, $00, $00, $00, $00, $00, $01, $03, $01, $02, $02
; Stage 07 [INITIATE-ANCHOR] N=3 Win=10/138240 (0.01%) Sol: P0(F0@(1,3)) -> P1(F5@(3,0)) -> P3(F13@(2,3))
STAGE_DATA_07:
    DB $C2, $28, $BC, $01, $00, $00, $00, $00, $00, $00, $80, $00, $03, $00, $01, $03
; Stage 08 [INITIATE-PILLAR] N=3 Win=6/42282 (0.01%) Sol: P0(F0@(2,0)) -> P0(F1@(2,3)) -> P1(F3@(2,3))
STAGE_DATA_08:
    DB $C8, $38, $23, $00, $00, $00, $80, $00, $00, $00, $00, $00, $03, $00, $00, $01
; Stage 09 [INITIATE-PILLAR] N=3 Win=12/66062 (0.02%) Sol: P1(F2@(3,1)) -> P2(F6@(3,3)) -> P3(F9@(1,4))
STAGE_DATA_09:
    DB $CE, $38, $B2, $01, $00, $02, $00, $00, $00, $00, $00, $00, $03, $01, $02, $03
; Stage 10 [INITIATE-PILLAR] N=3 Win=8/30294 (0.03%) Sol: P0(F1@(4,1)) -> P2(F7@(1,2)) -> P3(F12@(3,3))
STAGE_DATA_10:
    DB $80, $08, $09, $00, $02, $00, $00, $00, $00, $00, $00, $00, $03, $00, $02, $03
; Stage 11 [ADEPT-PURE] N=4 Win=102/2654208 (0.00%) Sol: P1(F3@(0,1)) -> P2(F7@(1,1)) -> P4(F17@(2,2)) -> P4(F18@(3,3))
STAGE_DATA_11:
    DB $F8, $58, $78, $01, $00, $00, $00, $00, $00, $00, $00, $00, $04, $01, $02, $04, $04
; Stage 12 [ADEPT-PURE] N=4 Win=196/1658880 (0.01%) Sol: P0(F0@(3,0)) -> P1(F3@(1,1)) -> P2(F7@(1,2)) -> P4(F19@(1,2))
STAGE_DATA_12:
    DB $9A, $0C, $0E, $00, $00, $00, $00, $00, $00, $00, $00, $00, $04, $00, $01, $02, $04
; Stage 13 [ADEPT-MIXED] N=4 Win=410/3920800 (0.01%) Sol: P1(F2@(1,1)) -> P2(F7@(2,2)) -> P3(F11@(1,2)) -> P3(F13@(1,3))
STAGE_DATA_13:
    DB $71, $10, $20, $00, $00, $04, $00, $00, $40, $00, $00, $00, $04, $01, $02, $03, $03
; Stage 14 [ADEPT-MIXED] N=4 Win=643/8433216 (0.01%) Sol: P3(F8@(1,1)) -> P3(F12@(3,1)) -> P4(F16@(2,2)) -> P4(F16@(2,3))
STAGE_DATA_14:
    DB $55, $2B, $4F, $01, $02, $00, $00, $00, $00, $00, $04, $00, $04, $03, $03, $04, $04
; Stage 15 [ADEPT-PILLARS] N=4 Win=231/961632 (0.02%) Sol: P2(F6@(2,3)) -> P3(F9@(2,3)) -> P4(F17@(0,2)) -> P4(F19@(3,2))
STAGE_DATA_15:
    DB $21, $25, $97, $00, $40, $00, $08, $00, $20, $00, $00, $00, $04, $02, $03, $04, $04
; Stage 16 [ADEPT-PILLARS] N=4 Win=303/1958400 (0.02%) Sol: P0(F0@(2,2)) -> P4(F16@(1,4)) -> P1(F2@(4,2)) -> P4(F17@(3,3))
STAGE_DATA_16:
    DB $08, $F8, $A6, $01, $41, $00, $00, $00, $00, $20, $00, $00, $04, $00, $01, $04, $04
; Stage 17 [MAGUS-4] N=4 Win=89/3776000 (0.00%) Sol: P3(F8@(3,1)) -> P4(F16@(1,1)) -> P4(F17@(2,3)) -> P4(F19@(2,3))
STAGE_DATA_17:
    DB $73, $02, $52, $01, $08, $00, $08, $00, $30, $00, $00, $00, $04, $03, $04, $04, $04
; Stage 18 [MAGUS-4] N=4 Win=2735/10315250 (0.03%) Sol: P1(F2@(2,1)) -> P1(F4@(1,0)) -> P1(F5@(3,2)) -> P3(F13@(3,3))
STAGE_DATA_18:
    DB $D0, $72, $94, $01, $01, $00, $20, $00, $40, $00, $10, $00, $04, $01, $01, $01, $03
; Stage 19 [MAGUS-4] N=4 Win=106/611524 (0.02%) Sol: P0(F0@(3,0)) -> P4(F17@(3,1)) -> P4(F18@(1,3)) -> P0(F1@(0,1))
STAGE_DATA_19:
    DB $CB, $5D, $32, $00, $00, $00, $05, $00, $40, $08, $00, $00, $04, $00, $00, $04, $04
; Stage 20 [MAGUS-5A] N=5 Win=27464/22463168 (0.12%) Sol: P1(F2@(1,1)) -> P2(F6@(1,1)) -> P2(F6@(1,1)) -> P3(F11@(1,1)) -> P4(F18@(2,1))
STAGE_DATA_20:
    DB $3C, $11, $42, $00, $00, $08, $00, $00, $04, $00, $00, $00, $05, $01, $02, $02, $03, $04
; Stage 21 [MAGUS-5A] N=5 Win=68039/175843008 (0.04%) Sol: P0(F0@(1,0)) -> P1(F2@(2,1)) -> P1(F4@(1,1)) -> P4(F17@(0,3)) -> P4(F17@(1,3))
STAGE_DATA_21:
    DB $57, $60, $12, $00, $00, $80, $00, $00, $10, $00, $00, $00, $05, $00, $01, $01, $04, $04
; Stage 22 [MAGUS-5A] N=5 Win=4072/30294016 (0.01%) Sol: P2(F6@(1,1)) -> P2(F6@(2,1)) -> P3(F11@(0,3)) -> P4(F18@(3,1)) -> P4(F16@(3,2))
STAGE_DATA_22:
    DB $B3, $17, $38, $01, $04, $00, $00, $00, $20, $00, $00, $00, $05, $02, $02, $03, $04, $04
; Stage 23 [MAGUS-5B] N=5 Win=18450/22861824 (0.08%) Sol: P0(F0@(1,0)) -> P2(F6@(1,1)) -> P3(F12@(2,0)) -> P3(F13@(2,3)) -> P2(F7@(2,2))
STAGE_DATA_23:
    DB $11, $6D, $70, $01, $00, $02, $80, $00, $01, $00, $00, $00, $05, $00, $02, $02, $03, $03
; Stage 24 [MAGUS-5B] N=5 Win=1105/5694156 (0.02%) Sol: P0(F0@(1,0)) -> P0(F0@(3,0)) -> P0(F0@(1,3)) -> P4(F18@(3,1)) -> P2(F7@(3,1))
STAGE_DATA_24:
    DB $93, $82, $97, $00, $00, $08, $00, $01, $00, $00, $01, $00, $05, $00, $00, $00, $02, $04
; Stage 25 [ARCHMAGE-5] N=5 Win=4660/7040000 (0.07%) Sol: P0(F0@(1,1)) -> P2(F7@(2,1)) -> P3(F9@(1,4)) -> P4(F18@(2,1)) -> P0(F0@(2,1))
STAGE_DATA_25:
    DB $49, $0B, $9F, $01, $14, $20, $00, $00, $00, $00, $88, $00, $05, $00, $00, $02, $03, $04
; Stage 26 [ARCHMAGE-5] N=5 Win=8225/27131904 (0.03%) Sol: P1(F2@(1,1)) -> P2(F7@(1,1)) -> P3(F10@(0,1)) -> P4(F17@(3,3)) -> P4(F19@(4,1))
STAGE_DATA_26:
    DB $F5, $EE, $A7, $00, $00, $10, $10, $01, $01, $00, $20, $00, $05, $01, $02, $03, $04, $04
; Stage 27 [ARCHMAGE-5] N=5 Win=11793/3479560 (0.34%) Sol: P0(F0@(1,1)) -> P0(F0@(1,3)) -> P2(F6@(3,2)) -> P3(F8@(1,4)) -> P4(F17@(1,2))
STAGE_DATA_27:
    DB $01, $B4, $7A, $00, $04, $09, $00, $00, $00, $20, $10, $00, $05, $00, $00, $02, $03, $04
; Stage 28 [GRANDMASTER-6] N=6 Win=268829/1128692968 (0.02%) Sol: P2(F6@(1,1)) -> P3(F8@(2,1)) -> P3(F8@(2,2)) -> P4(F16@(1,2)) -> P4(F19@(1,3)) -> P4(F17@(0,3))
STAGE_DATA_28:
    DB $D3, $AC, $C8, $01, $20, $40, $04, $00, $00, $04, $08, $00, $06, $02, $03, $03, $04, $04, $04
; Stage 29 [GRANDMASTER-6] N=6 Win=720/7560000 (0.01%) Sol: P0(F1@(4,2)) -> P2(F7@(2,1)) -> P2(F7@(3,2)) -> P2(F7@(2,3)) -> P2(F7@(3,3)) -> P3(F8@(2,1))
STAGE_DATA_29:
    DB $42, $28, $E8, $00, $00, $90, $01, $00, $40, $00, $80, $00, $06, $00, $02, $02, $02, $02, $03
; Stage 30 [GRANDMASTER-6] N=6 Win=15940/34898820 (0.05%) Sol: P0(F0@(1,0)) -> P2(F6@(1,2)) -> P2(F7@(1,1)) -> P2(F7@(3,3)) -> P3(F11@(3,2)) -> P4(F16@(3,4))
STAGE_DATA_30:
    DB $C2, $89, $5A, $01, $10, $10, $20, $00, $80, $00, $40, $00, $06, $00, $02, $02, $02, $03, $04

