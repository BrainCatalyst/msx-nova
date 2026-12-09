;; =========================================================================
;; bios.s - MSX BIOS Wrappers for SDCC (__sdcccall 0)
;; =========================================================================

    .module bios
    .globl  _msx_get_stick
    .globl  _msx_get_trigger
    .globl  _msx_snsmat
    .globl  _msx_chgmod
    .globl  _msx_wrtvdp
    .globl  _msx_gicini
    .globl  _msx_wrtpsg
    .globl  _msx_rdpsg

    BIOS_CHGMOD = 0x005F
    BIOS_WRTVDP = 0x0047
    BIOS_GICINI = 0x0090
    BIOS_WRTPSG = 0x0093
    BIOS_RDPSG  = 0x0096
    BIOS_GTSTCK = 0x00D5
    BIOS_GTTRIG = 0x00D8
    BIOS_SNSMAT = 0x0141

    .area   _CODE

;; void msx_chgmod(uint8_t mode) __sdcccall(0)
_msx_chgmod:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)
    call    BIOS_CHGMOD
    ret

;; void msx_wrtvdp(uint8_t reg, uint8_t val) __sdcccall(0)
_msx_wrtvdp:
    ld      iy, #2
    add     iy, sp
    ld      c, 0(iy)        ; reg
    ld      b, 2(iy)        ; val
    call    BIOS_WRTVDP
    ret

;; uint8_t msx_get_stick(uint8_t id) __sdcccall(0)
_msx_get_stick:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)
    call    BIOS_GTSTCK
    ld      l, a
    ret

;; uint8_t msx_get_trigger(uint8_t id) __sdcccall(0)
_msx_get_trigger:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)
    call    BIOS_GTTRIG
    ld      l, a
    ret

;; uint8_t msx_snsmat(uint8_t row) __sdcccall(0)
_msx_snsmat:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)
    call    BIOS_SNSMAT
    ld      l, a
    ret

;; void msx_gicini(void) __sdcccall(0)
_msx_gicini:
    call    BIOS_GICINI
    ret

;; void msx_wrtpsg(uint8_t reg, uint8_t val) __sdcccall(0)
_msx_wrtpsg:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)        ; reg
    ld      e, 1(iy)        ; val
    call    BIOS_WRTPSG
    ret

;; uint8_t msx_rdpsg(uint8_t reg) __sdcccall(0)
_msx_rdpsg:
    ld      iy, #2
    add     iy, sp
    ld      a, 0(iy)        ; reg
    call    BIOS_RDPSG
    ld      l, a
    ret
