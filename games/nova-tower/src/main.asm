; ==============================================================================
; Tower of the Sorcerer (魔塔) - MSX MegaROM Cartridge Full Port
; Target: MSX1 / MSX2 (Z80 3.58MHz / TMS9918 SCREEN 2 / 16KB RAM / PSG)
; Mapper: ASCII 16KB MegaROM (128KB, 8 Banks of 16KB)
; ==============================================================================

    INCLUDE "msx_bios.inc"

; ==============================================================================
; BANK 0: Core Engine & Main Loop (Fixed at $4000 - $7FFF)
; ==============================================================================
    BANK 0
    ORG $4000

; --- MSX Standard ROM Cartridge Header ---
ROM_HEADER:
    DB  "AB"                ; MSX ROM Cartridge Identification
    DW  START_ENTRY         ; Execution Init Entry Point
    DW  0                   ; CALL Statement Handler
    DW  0                   ; Basic Device Handler
    DW  0                   ; Basic Program Entry
    DB  0, 0, 0, 0, 0, 0    ; Reserved

; --- Main Entry Point ---
START_ENTRY:
    ; Initialize Stack in MSX RAM
    LD SP, RAM_STACK_TOP
    
    ; Disable Key Click Sound
    XOR A
    LD (CLIKSW), A
    
    ; Switch Bank 3 (Graphics) to Page 2 ($8000) and upload Tile Patterns to VRAM
    LD A, 3
    LD (BANK_REG_PAGE2), A
    
    ; Initialize VDP SCREEN 2
    CALL VDP_INIT_SCREEN2
    
    ; Upload Tile Pattern Generator Table (0x0000 - 0x17FF) from Bank 3
    LD HL, BANK3_TILES_PATTERN
    LD DE, VRAM_PAT_GEN
    LD BC, 6144
    CALL VDP_WRITE_BLOCK
    
    ; Upload Color Table (0x2000 - 0x37FF) from Bank 3
    LD HL, BANK3_TILES_COLOR
    LD DE, VRAM_COLOR_TAB
    LD BC, 6144
    CALL VDP_WRITE_BLOCK
    
    ; Initialize Sound Driver (PSG)
    CALL PSG_INIT
    
    ; Initialize Game State (New Game)
    CALL INIT_NEW_GAME
    
    ; Switch to Bank 1 (Logic) and Bank 2 (Maps) to Load Floor 1
    LD A, 2
    LD (BANK_REG_PAGE2), A
    
    ; Load Floor 1 (1F)
    LD A, 1
    CALL LOAD_FLOOR

; --- Main Game Loop ---
MAIN_GAME_LOOP:
    ; 1. Wait for V-Blank interrupt
    CALL WAIT_VBLANK
    
    ; 2. Update PSG Sound Driver
    CALL PSG_UPDATE
    
    ; 3. Handle Monster Encyclopedia / Book of Monsters
    CALL BOOK_OF_MONSTERS_UPDATE
    
    ; 4. Update Player Movement and Interaction
    CALL PLAYER_UPDATE
    
    ; 5. Update Status UI Panel
    CALL VDP_DRAW_STATUS_FRAME
    
    JR MAIN_GAME_LOOP

; --- Helper: Wait for V-Blank Interrupt via JIFFY ---
WAIT_VBLANK:
    LD HL, JIFFY
    LD A, (HL)
.wait_loop:
    CP (HL)
    JR Z, .wait_loop
    RET

; --- Initialize New Game State ---
INIT_NEW_GAME:
    ; 1. Clear 880-byte progress flags (all 0 = intact)
    LD HL, RAM_PROGRESS_FLAGS
    LD BC, 880
    XOR A
.clear_flags:
    LD (HL), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .clear_flags

    ; 2. Initialize Player Status:
    ; HP: 1000 (32-bit: $03E8, $0000)
    LD HL, 1000
    LD (RAM_PLAYER_STATE), HL
    LD HL, 0
    LD (RAM_PLAYER_STATE + 2), HL
    
    ; ATK: 100
    LD HL, 100
    LD (RAM_PLAYER_STATE + 4), HL
    
    ; DEF: 100
    LD HL, 100
    LD (RAM_PLAYER_STATE + 6), HL
    
    ; GOLD: 0, EXP: 0
    LD HL, 0
    LD (RAM_PLAYER_STATE + 8), HL
    LD (RAM_PLAYER_STATE + 10), HL
    
    ; Keys: Yellow=1, Blue=0, Red=0
    LD A, 1
    LD (RAM_PLAYER_STATE + 12), A
    XOR A
    LD (RAM_PLAYER_STATE + 13), A
    LD (RAM_PLAYER_STATE + 14), A
    
    ; Floor: 1F, Pos: (5, 10), Direction: 0 (Down)
    LD A, 1
    LD (RAM_PLAYER_STATE + 15), A
    LD A, 5
    LD (RAM_PLAYER_STATE + 16), A
    LD A, 10
    LD (RAM_PLAYER_STATE + 17), A
    XOR A
    LD (RAM_PLAYER_STATE + 18), A
    RET

; Include Bank 0 Core Modules
    INCLUDE "vdp.asm"
    INCLUDE "map_renderer.asm"
    INCLUDE "sound_psg.asm"

; ==============================================================================
; BANK 1: Core Logic, Battle Engine, Progress & Event VM ($8000 - $BFFF)
; ==============================================================================
    BANK 1
    ORG $8000

    INCLUDE "battle.asm"
    INCLUDE "floor_manager.asm"
    INCLUDE "player.asm"
    INCLUDE "book_of_monsters.asm"
    INCLUDE "event_vm.asm"

; ==============================================================================
; BANK 2: 51 Floors Maps & Monster Parameter Tables ($8000 - $BFFF)
; ==============================================================================
    BANK 2
    ORG $8000

    INCLUDE "generated/data_maps.asm"
    INCLUDE "generated/data_monsters.asm"

; ==============================================================================
; BANK 3: SCREEN 2 Graphic Patterns & Color Tables ($8000 - $BFFF)
; ==============================================================================
    BANK 3
    ORG $8000

BANK3_TILES_PATTERN:
    INCBIN "../build/assets/tiles_pattern.bin"

BANK3_TILES_COLOR:
    INCBIN "../build/assets/tiles_color.bin"

; ==============================================================================
; BANKS 4..7: Reserved / Expansion Audio & Extra Stage Assets ($8000 - $BFFF)
; ==============================================================================
    BANK 4
    ORG $8000
    DB "BANK 4 EXPANSION", 0

    BANK 5
    ORG $8000
    DB "BANK 5 EXPANSION", 0

    BANK 6
    ORG $8000
    DB "BANK 6 EXPANSION", 0

    BANK 7
    ORG $8000
    DB "BANK 7 EXPANSION", 0
