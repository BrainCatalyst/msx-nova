; ============================================================================
; ANCHORZ FIELD MSX2 — 32KB Flat ROM Startup (C-BIOS & Real MSX2 Compatible)
; Maps Page 2 (0x8000-0xBFFF) to the cartridge slot via ENASLT before C init.
; ============================================================================
        .module crt0_rom
        .globl  _main
        .globl  l__DATA
        .globl  s__DATA
        .globl  l__BSS
        .globl  s__BSS
        .globl  l__INITIALIZER
        .globl  s__INITIALIZED
        .globl  s__INITIALIZER

        .area   _HEADER (ABS)
        .org    0x4000
        .db     'A', 'B'
        .dw     _rom_start
        .dw     0x0000
        .dw     0x0000
        .dw     0x0000
        .dw     0x0000
        .dw     0x0000
        .dw     0x0000

        .area   _CODE
_rom_start:
        di
        ld      sp, #0xF380

        ; Map Page 2 (0x8000-0xBFFF) to the same slot as Page 1 (0x4000-0x7FFF)
        call    0x0138          ; RSLREG -> A = primary slot register
        rrca
        rrca
        and     #0x03           ; A = primary slot of Page 1 (0..3)
        ld      c, a
        ld      b, #0
        ld      hl, #0xFCC1     ; EXPTBL
        add     hl, bc
        ld      a, (hl)         ; bit 7 = expanded slot flag
        and     #0x80
        or      c
        ld      c, a
        inc     hl
        inc     hl
        inc     hl
        inc     hl              ; SLTTBL + primary slot (0xFCC5 + pslot)
        ld      a, (hl)         ; bits 3-2 = secondary slot of Page 1
        and     #0x0C
        or      c               ; A = full slot ID (FxxxSSPP)
        ld      h, #0x80        ; Target = Page 2 (0x8000)
        call    0x0024          ; ENASLT

        ; Zero _DATA section (SDCC Z80 uninitialized globals)
        ld      bc, #l__DATA
        ld      a, b
        or      c
        jr      z, skip_data
        ld      hl, #s__DATA
        ld      (hl), #0
        dec     bc
        ld      a, b
        or      c
        jr      z, skip_data
        ld      de, #s__DATA + 1
        ldir
skip_data:

        ; Zero _BSS section
        ld      bc, #l__BSS
        ld      a, b
        or      c
        jr      z, skip_bss
        ld      hl, #s__BSS
        ld      (hl), #0
        dec     bc
        ld      a, b
        or      c
        jr      z, skip_bss
        ld      de, #s__BSS + 1
        ldir
skip_bss:

        ; Copy _INITIALIZER -> _INITIALIZED
        ld      bc, #l__INITIALIZER
        ld      a, b
        or      c
        jr      z, skip_init
        ld      hl, #s__INITIALIZER
        ld      de, #s__INITIALIZED
        ldir
skip_init:

        ei
        call    _main
_halt_loop:
        halt
        jr      _halt_loop

        .area   _GSINIT
        .area   _GSFINAL
        .area   _HOME
        .area   _INITIALIZER
        .area   _DATA
        .area   _INITIALIZED
        .area   _BSS
        .area   _HEAP
