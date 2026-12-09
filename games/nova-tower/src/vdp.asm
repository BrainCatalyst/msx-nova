; ==============================================================================
; VDP SCREEN 2 Driver & 3-Area Screen Layout Initializer
; ==============================================================================

; --- Initialize SCREEN 2 (TMS9918 Graphics II Mode) ---
VDP_INIT_SCREEN2:
    CALL DISSCR             ; Disable screen during setup

    ; Set VDP Mode Register 0 ($02 = SCREEN 2)
    LD B, $02
    LD C, $00
    CALL WRTVDP

    ; Set VDP Mode Register 1 ($E2 = 16KB VRAM, Screen Enabled, 16x16 Sprites)
    LD B, $E2
    LD C, $01
    CALL WRTVDP

    ; Pattern Name Table Base: $1800 (Reg 2 = $06 -> $1800)
    LD B, $06
    LD C, $02
    CALL WRTVDP

    ; Color Table Base: $2000 (Reg 3 = $FF -> $2000, 3 blocks of 2KB)
    LD B, $FF
    LD C, $03
    CALL WRTVDP

    ; Pattern Generator Base: $0000 (Reg 4 = $03 -> $0000, 3 blocks of 2KB)
    LD B, $03
    LD C, $04
    CALL WRTVDP

    ; Sprite Attribute Table Base: $1B00 (Reg 5 = $36 -> $1B00)
    LD B, $36
    LD C, $05
    CALL WRTVDP

    ; Sprite Pattern Generator Base: $3800 (Reg 6 = $07 -> $3800)
    LD B, $07
    LD C, $06
    CALL WRTVDP

    ; Text / Border Colors: Black border
    LD B, $01
    LD C, $07
    CALL WRTVDP

    ; Clear Pattern Name Table (768 bytes with 0)
    LD HL, VRAM_PAT_NAME
    LD BC, 768
    LD A, 0
    CALL FILVRM

    ; Initialize Pattern Name Table for 3 blocks (0..255, 0..255, 0..255)
    CALL VDP_INIT_NAME_TABLE

    ; Enable screen display
    CALL ENASCR
    RET

; --- Fill 3 Name Table Blocks with 0..255 sequentially ---
VDP_INIT_NAME_TABLE:
    ; Block 0: Lines 0..7 (256 chars)
    ; Block 1: Lines 8..15 (256 chars)
    ; Block 2: Lines 16..23 (256 chars)
    LD HL, VRAM_PAT_NAME
    LD D, 3                 ; 3 blocks
.block_loop:
    LD E, 0                 ; character code 0..255
.char_loop:
    LD A, E
    CALL VDP_POKE
    INC HL
    INC E
    LD A, E
    OR A
    JR NZ, .char_loop
    DEC D
    JR NZ, .block_loop
    RET

; --- Helper: Write Byte A to VRAM at HL ---
VDP_POKE:
    PUSH BC
    PUSH AF
    ; Set VRAM address for write (low byte, then high byte with bit 6 set)
    LD A, L
    OUT ($99), A
    LD A, H
    OR $40                  ; Write mode bit
    OUT ($99), A
    POP AF
    OUT ($98), A            ; Write data
    POP BC
    RET

; --- Helper: Copy RAM buffer (HL) to VRAM (DE), length BC ---
VDP_WRITE_BLOCK:
    LD A, E
    OUT ($99), A
    LD A, D
    OR $40
    OUT ($99), A
.write_loop:
    LD A, (HL)
    OUT ($98), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .write_loop
    RET

; --- Print Fixed Status Text to Status Area (Cols 22..31, Rows 0..21) ---
; Prints static UI labels: FLOOR, HP, ATK, DEF, GOLD, KEYS, etc.
VDP_DRAW_STATUS_FRAME:
    ; Status area border and labels
    RET
