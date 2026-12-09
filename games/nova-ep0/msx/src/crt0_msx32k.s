; -----------------------------------------------------------------------------
; crt0_msx32k.s - Minimal 32KB MSX1 Cartridge ROM startup (0x4000 - 0xBFFF)
; Compatible with 16KB RAM MSX1 machines (RAM at 0xC000 - 0xFFFF).
; -----------------------------------------------------------------------------
        .module crt0
        .globl  _main
        .globl  s__BSS
        .globl  l__BSS
        .globl  s__INITIALIZER
        .globl  s__INITIALIZED
        .globl  l__INITIALIZER

        .area   _HEADER (ABS)
        .org    0x4000

        ; MSX ROM Cartridge Header (16 bytes: 0x4000..0x400F)
        .db     'A','B'
        .dw     init_rom
        .dw     0x0000          ; STATEMENT
        .dw     0x0000          ; DEVICE
        .dw     0x0000          ; TEXT
        .dw     0x0000
        .dw     0x0000
        .dw     0x0000

        .area   _CODE
init_rom:
        di
        ; Map Page 2 (0x8000-0xBFFF) to the same slot as Page 1 (0x4000-0x7FFF)
        call    0x0138          ; RSLREG: A = primary slot register
        rrca
        rrca
        and     #0x03           ; A = primary slot of Page 1 (0..3)
        ld      c, a
        ld      hl, #0xFCC1     ; EXPTBL
        add     a, l
        ld      l, a
        ld      a, (hl)         ; bit 7 set if expanded
        and     #0x80
        or      c
        ld      c, a            ; C = slot ID (without subslot yet)
        bit     7, a
        jr      z, no_subslot

        ; Read secondary slot register for this primary slot
        inc     l               ; SLTTBL is at 0xFCC5..0xFCC8 (FCC1 + 4)
        inc     l
        inc     l
        inc     l
        ld      a, (hl)
        and     #0x0C           ; Page 1 subslot bits (bits 2-3)
        or      c
        ld      c, a

no_subslot:
        ld      a, c
        ld      h, #0x80        ; Page 2
        call    0x0024          ; ENASLT

        ; Initialize RAM globals (_DATA / _BSS)
        ; (Keep BIOS stack around 0xF380 or set clean stack at 0xF100)
        ld      sp, #0xF100
        ei

        ; Zero _BSS if needed
        ld      hl, #s__BSS
        ld      bc, #l__BSS
        ld      a, b
        or      c
        jr      z, skip_bss
        ld      d, h
        ld      e, l
        inc     de
        ld      (hl), #0
        dec     bc
        ld      a, b
        or      c
        jr      z, skip_bss
        ldir
skip_bss:
        ; Copy _INITIALIZER (ROM) -> _INITIALIZED (RAM)
        ld      hl, #s__INITIALIZER
        ld      de, #s__INITIALIZED
        ld      bc, #l__INITIALIZER
        ld      a, b
        or      c
        jr      z, skip_init
        ldir
skip_init:
        call    gsinit
        call    _main

halt_loop:
        halt
        jr      halt_loop

        .area   _HOME
        .area   _CODE
        .area   _INITIALIZER
        .area   _GSINIT
gsinit::
        .area   _GSFINAL
        ret
        .area   _DATA
        .area   _INITIALIZED
        .area   _BSEG
        .area   _BSS
        .area   _HEAP
