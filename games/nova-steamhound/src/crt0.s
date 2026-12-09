;; =========================================================================
;; crt0.s - MSX Cartridge ROM Startup for SDCC
;; Target: MSX1 (Z80) Cartridge ROM (0x4000)
;; =========================================================================

    .module crt0
    .globl  _main
    .globl  init_rom
    .globl  l__INITIALIZER
    .globl  s__INITIALIZED
    .globl  s__INITIALIZER

    .area   _CODE

    ;; MSX ROM Header (16 bytes: 0x4000 - 0x400F)
    .db     0x41, 0x42      ; 'AB' magic ID
    .dw     init_rom        ; Init execution address (0x4010)
    .dw     0x0000          ; Statement handler (none)
    .dw     0x0000          ; Device handler (none)
    .dw     0x0000          ; Text handler (none)
    .dw     0x0000, 0x0000, 0x0000 ; Reserved (6 bytes)

init_rom:
    di
    ;; Direct test: Set VDP Reg 7 to 0x04 (dark blue) immediately
    ld      a, #0x04
    out     (0x99), a
    ld      a, #0x87
    out     (0x99), a

    ;; Initialize stack pointer to safe upper RAM (0xE000)
    ld      sp, #0xE000

    ;; Enable Page 2 (0x8000-0xBFFF) with same slot as Page 1 for 32KB ROM
    call    0x0138          ;; RSLREG: read primary slot in A
    rrca
    rrca
    and     #0x03           ;; Primary slot of Page 1
    ld      c, a
    ld      b, #0
    ld      hl, #0xFCC1     ;; EXPTBL
    add     hl, bc
    ld      a, (hl)
    and     #0x80
    or      c
    ld      c, a            ;; c = slot ID (bit 7 set if expanded)
    jr      z, 1$           ;; if not expanded, skip subslot lookup
    inc     hl
    inc     hl
    inc     hl
    inc     hl              ;; hl points to SLTSL (0xFCC5 + slot)
    ld      a, (hl)
    and     #0x0C           ;; Bits 2-3 contain secondary slot of Page 1
    or      c
    ld      c, a
1$:
    ld      a, c            ;; A = target slot ID
    ld      h, #0x80        ;; Target page 2 (0x8000)
    call    0x0024          ;; ENASLT
    ei

    ;; Initialize C global variables (_INITIALIZED from _INITIALIZER)
    ld      bc, #l__INITIALIZER
    ld      a, b
    or      c
    jr      z, init_globals_done
    ld      de, #s__INITIALIZED
    ld      hl, #s__INITIALIZER
    ldir
init_globals_done:

    ;; Call C main function
    call    _main

    ;; In case main returns, freeze cleanly
freeze:
    ei
    halt
    jr      freeze

;; Area declarations
    .area   _HOME
    .area   _INITIALIZER
    .area   _GSINIT
    .area   _GSFINAL
    .area   _DATA
    .area   _INITIALIZED
    .area   _BSS
    .area   _HEAP
