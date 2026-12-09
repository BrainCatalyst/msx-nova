; src/core/crt0_msx.s
; MSX1 32KB Plain ROM Cartridge Header, Page 2 Slot Mapper & Startup (0x4000)

    .module crt0_msx
    .globl _main
    .globl l__INITIALIZER
    .globl s__INITIALIZED
    .globl s__INITIALIZER

RSLREG = 0x0138
ENASLT = 0x0024
EXPTBL = 0xFCC1
SLTTBL = 0xFCC5

    .area _HEADER (ABS)
    .org 0x4000
    .db 0x41, 0x42          ; MSX Cartridge ID 'AB'
    .dw _rom_start          ; Init address (0x4010)
    .dw 0x0000              ; Statement
    .dw 0x0000              ; Device
    .dw 0x0000              ; Text
    .ds 6                   ; Reserved

    .org 0x4010
_rom_start:
    di
    ld sp, #0xF000          ; CPU Stack at 0xE800-0xEFFF (Page 3 RAM)

    ; Map Page 2 (0x8000-0xBFFF) to the same slot as Page 1 (0x4000-0x7FFF)
    call RSLREG             ; A = primary slot register
    rrca
    rrca
    and #0x03               ; A = Page 1 primary slot (0..3)
    ld c, a
    ld b, #0
    ld hl, #EXPTBL
    add hl, bc
    ld a, (hl)
    and #0x80               ; bit 7 = expanded slot flag
    or c
    ld c, a
    inc hl
    inc hl
    inc hl
    inc hl                  ; HL = SLTTBL + primary_slot (0xFCC5 + slot)
    ld a, (hl)
    and #0x0C               ; bits 3..2 = Page 1 secondary slot
    or c                    ; A = full slot ID (E000SSPP)
    ld h, #0x80             ; Select Page 2 (0x8000-0xBFFF)
    call ENASLT

    ; Copy initialized RAM data from ROM (now Page 2 is mapped!)
    ld bc, #l__INITIALIZER
    ld a, b
    or c
    jr z, _skip_init
    ld de, #s__INITIALIZED
    ld hl, #s__INITIALIZER
    ldir
_skip_init:
    ei
    call _main
_halt_loop:
    halt
    jr _halt_loop

    .area _HOME
    .area _CODE
    .area _INITIALIZER
    .area _GSINIT
    .area _GSFINAL
    .area _DATA
    .area _INITIALIZED
    .area _BSEG
    .area _BSS
    .area _HEAP
