;; =========================================================================
;; vdp_asm.s - Pure Z80 TMS9918A VDP Low-level I/O (__sdcccall 0)
;; =========================================================================

    .module vdp_asm
    .globl  _vdp_write_data
    .globl  _vdp_fill

    .area   _CODE

;; void vdp_write_data(uint16_t vram_addr, const uint8_t *src, uint16_t len) __sdcccall(0)
_vdp_write_data:
    ld      iy, #2
    add     iy, sp
    ld      c, 4(iy)        ; len low
    ld      b, 5(iy)        ; len high
    ld      a, b
    or      c
    ret     z

    di
    ld      a, 0(iy)        ; addr low
    out     (0x99), a
    nop
    nop
    ld      a, 1(iy)        ; addr high
    and     #0x3F
    or      #0x40
    out     (0x99), a

    ld      l, 2(iy)        ; src low
    ld      h, 3(iy)        ; src high

1$:
    ld      a, (hl)
    inc     hl
    out     (0x98), a
    nop
    nop
    dec     bc
    ld      a, b
    or      c
    jr      nz, 1$

    ei
    ret

;; void vdp_fill(uint16_t vram_addr, uint8_t val, uint16_t len) __sdcccall(0)
_vdp_fill:
    ld      iy, #2
    add     iy, sp
    ld      c, 4(iy)        ; len low
    ld      b, 5(iy)        ; len high
    ld      a, b
    or      c
    ret     z

    di
    ld      a, 0(iy)        ; addr low
    out     (0x99), a
    nop
    nop
    ld      a, 1(iy)        ; addr high
    and     #0x3F
    or      #0x40
    out     (0x99), a

    ld      e, 2(iy)        ; val

2$:
    ld      a, e
    out     (0x98), a
    nop
    nop
    dec     bc
    ld      a, b
    or      c
    jr      nz, 2$

    ei
    ret
