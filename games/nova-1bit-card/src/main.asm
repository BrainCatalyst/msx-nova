; ============================================================================
; NOVA: CRIMSON ECLIPSE — MSX1 32KB Flat ROM Main Entry & State Machine
; Target: MSX1 (TMS9918A SCREEN 2, Z80A, PSG AY-3-8910, C-BIOS Compatible)
; ============================================================================

    ORG 0x4000

; --- MSX ROM Header (16 bytes) ---
    DB "AB"                 ; Cartridge signature
    DW INIT                 ; Entry point
    DW 0, 0, 0, 0, 0, 0     ; Reserved

    INCLUDE "constants.asm"

; ----------------------------------------------------------------------------
; Entry Point (INIT)
; ----------------------------------------------------------------------------
INIT:
    DI
    LD SP, 0xF380           ; Safe stack below BIOS system vars

    ; Clear Game RAM (0xC000..0xC4FF)
    LD HL, RAM_BASE
    LD DE, RAM_BASE + 1
    LD BC, 0x04FF
    LD (HL), 0
    LDIR

    ; Seed PRNG
    LD HL, 0x5A3D
    LD (VAR_RNG_L), HL

    EI
    CALL VDP_INIT
    CALL PSG_INIT

    LD A, ST_TITLE
    LD (VAR_STATE), A
    CALL DRAW_TITLE_SCREEN

; ----------------------------------------------------------------------------
; Main 60Hz VBlank-Synchronized Game Loop
; ----------------------------------------------------------------------------
MAIN_LOOP:
    ; Wait for next VBlank via MSX BIOS JIFFY counter (C-BIOS compatible)
    LD HL, SYS_JIFFY
    LD A, (HL)
.wait_vb:
    HALT
    CP (HL)
    JR Z, .wait_vb

    ; Increment frame counter & mix into PRNG
    LD HL, (VAR_FRAME)
    INC HL
    LD (VAR_FRAME), HL

    CALL PSG_UPDATE
    CALL READ_INPUT

    ; State machine dispatch
    LD A, (VAR_STATE)
    CP ST_TITLE
    JP Z, .st_title
    CP ST_PACT_SEL
    JP Z, .st_pact
    CP ST_INPUT
    JP Z, .st_input
    CP ST_FLOOR_CLR
    JP Z, .st_flr_clr
    ; ST_VICTORY or ST_GAME_OVER
    JP .st_end

.st_title:
    CALL RNG_NEXT           ; Vary seed by player timing
    LD A, (VAR_KEY_TRIG)
    BIT 4, A                ; Space / Trig A
    JP Z, MAIN_LOOP
    LD A, SFX_CURSOR
    CALL PSG_PLAY_SFX
    XOR A
    LD (PL_PACT_ID), A
    LD A, ST_PACT_SEL
    LD (VAR_STATE), A
    CALL DRAW_PACT_SCREEN
    JP MAIN_LOOP

.st_pact:
    LD A, (VAR_KEY_TRIG)
    BIT 2, A                ; Left
    JR NZ, .pact_prev
    BIT 3, A                ; Right
    JR NZ, .pact_next
    BIT 4, A                ; Confirm
    JP Z, MAIN_LOOP
    LD A, SFX_PACT
    CALL PSG_PLAY_SFX
    CALL GAME_NEW_RUN
    LD A, ST_INPUT
    LD (VAR_STATE), A
    CALL FLOOR_INIT
    JP MAIN_LOOP

.pact_prev:
    LD A, (PL_PACT_ID)
    OR A
    JR NZ, .pdec
    LD A, 3
.pdec:
    DEC A
    LD (PL_PACT_ID), A
    LD A, SFX_CURSOR
    CALL PSG_PLAY_SFX
    CALL DRAW_PACT_CHOICE
    JP MAIN_LOOP

.pact_next:
    LD A, (PL_PACT_ID)
    INC A
    CP 3
    JR C, .pinc_ok
    XOR A
.pinc_ok:
    LD (PL_PACT_ID), A
    LD A, SFX_CURSOR
    CALL PSG_PLAY_SFX
    CALL DRAW_PACT_CHOICE
    JP MAIN_LOOP

.st_input:
    CALL HANDLE_GAME_INPUT
    ; Keep cursor blinking & FX animating every frame
    LD A, (VAR_STATE)
    CP ST_INPUT
    JP NZ, MAIN_LOOP
    CALL VDP_UPDATE_SPRITES
    JP MAIN_LOOP

.st_flr_clr:
    LD A, (VAR_SUBSTATE)
    DEC A
    LD (VAR_SUBSTATE), A
    JP NZ, MAIN_LOOP
    LD A, ST_INPUT
    LD (VAR_STATE), A
    CALL FLOOR_INIT
    JP MAIN_LOOP

.st_end:
    LD A, (VAR_KEY_TRIG)
    BIT 4, A
    JP Z, MAIN_LOOP
    LD A, SFX_CURSOR
    CALL PSG_PLAY_SFX
    LD A, ST_TITLE
    LD (VAR_STATE), A
    CALL DRAW_TITLE_SCREEN
    JP MAIN_LOOP

; ----------------------------------------------------------------------------
; Include Modules & Data
; ----------------------------------------------------------------------------
    INCLUDE "psg.asm"
    INCLUDE "vdp_render.asm"
    INCLUDE "game_logic.asm"
    INCLUDE "data.asm"
