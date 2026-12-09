; src/core/vdp_asm.s
; VDP TMS9918A High-Speed OUTI Transfer, SAT Flicker Rotation & H_TIMI Hook

    .module vdp_asm

    .globl _ram_pnt
    .globl _ram_sat
    .globl _logical_sprites
    .globl _dtq
    .globl _dtq_count
    .globl _frame_cnt
    .globl _vblank_flag
    .globl _debug_cpu_meter
    .globl _backdrop_color
    .globl _psg_tick_60hz

    .globl _vdp_init_screen2
    .globl _vdp_install_htimi
    .globl _vdp_wait_vblank
    .globl _vdp_write_reg
    .globl _vdp_write_vram
    .globl _vdp_fill_vram
    .globl _vdp_set_border_color

VDP_DATA  = 0x98
VDP_CTRL  = 0x99
H_TIMI    = 0xFD9F

    .area _DATA
_htimi_old:
    .ds 5

    .area _CODE

; Macro: 16x OUTI unrolled burst (256 T-states for 16 bytes)
.macro OUTI16
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
    outi
.endm

; Set VRAM Write Address in HL
_vdp_set_wr_addr:
    ld a, l
    out (VDP_CTRL), a
    ld a, h
    or #0x40
    out (VDP_CTRL), a
    ret

; void vdp_write_reg(uint8_t reg, uint8_t val)
; __sdcccall(1): A = reg, L = val
_vdp_write_reg:
    di
    ld b, a
    ld a, l
    out (VDP_CTRL), a
    ld a, b
    or #0x80
    out (VDP_CTRL), a
    ei
    ret

; void vdp_set_border_color(uint8_t color)
; __sdcccall(1): A = color
_vdp_set_border_color:
    out (VDP_CTRL), a
    ld a, #0x87
    out (VDP_CTRL), a
    ret

; void vdp_init_screen2(void)
_vdp_init_screen2:
    di
    ; Reg 0: Mode 2 (M3=1) -> 0x02
    ld a, #0x02
    out (VDP_CTRL), a
    ld a, #0x80
    out (VDP_CTRL), a
    ; Reg 1: 16K, Display ON, VBlank IRQ ON, 16x16 Sprite (SI=1), Mag=0 -> 0xE2
    ld a, #0xE2
    out (VDP_CTRL), a
    ld a, #0x81
    out (VDP_CTRL), a
    ; Reg 2: PNT = 0x1800 -> 0x06
    ld a, #0x06
    out (VDP_CTRL), a
    ld a, #0x82
    out (VDP_CTRL), a
    ; Reg 3: CT = 0x2000 (all 3 banks) -> 0xFF
    ld a, #0xFF
    out (VDP_CTRL), a
    ld a, #0x83
    out (VDP_CTRL), a
    ; Reg 4: PGT = 0x0000 (all 3 banks) -> 0x03
    ld a, #0x03
    out (VDP_CTRL), a
    ld a, #0x84
    out (VDP_CTRL), a
    ; Reg 5: SAT = 0x1B00 -> 0x36
    ld a, #0x36
    out (VDP_CTRL), a
    ld a, #0x85
    out (VDP_CTRL), a
    ; Reg 6: SGT = 0x3800 -> 0x07
    ld a, #0x07
    out (VDP_CTRL), a
    ld a, #0x86
    out (VDP_CTRL), a
    ; Reg 7: Backdrop color
    ld a, (_backdrop_color)
    out (VDP_CTRL), a
    ld a, #0x87
    out (VDP_CTRL), a
    ei
    ret

; void vdp_write_vram(uint16_t vram_addr, const uint8_t *src, uint16_t len)
; __sdcccall(1): HL = vram_addr, DE = src, stack+2 = len
_vdp_write_vram:
    di
    call _vdp_set_wr_addr
    pop hl              ; ret addr
    pop bc              ; len (cleans 2-byte stack arg)
    push hl             ; restore ret addr
    ex de, hl           ; HL = src
    ld a, b
    or c
    jr z, _vwv_done
_vwv_loop:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    dec bc
    ld a, b
    or c
    jr nz, _vwv_loop
_vwv_done:
    ei
    ret

; void vdp_fill_vram(uint16_t vram_addr, uint8_t val, uint16_t len)
; __sdcccall(1): HL = vram_addr, stack+2 = val (byte), stack+3..4 = len
_vdp_fill_vram:
    pop bc
    dec sp
    pop af              ; A = val (stack packed)
    pop de              ; DE = len
    push bc
    ld c, a
    di
    call _vdp_set_wr_addr
    ld a, d
    or e
    jr z, _vfv_done
_vfv_loop:
    ld a, c
    out (VDP_DATA), a
    dec de
    ld a, d
    or e
    jr nz, _vfv_loop
_vfv_done:
    ei
    ret

; void vdp_install_htimi(void)
_vdp_install_htimi:
    di
    ld hl, #H_TIMI
    ld de, #_htimi_old
    ld bc, #5
    ldir
    ld a, #0xC3         ; JP
    ld (H_TIMI), a
    ld hl, #_htimi_isr
    ld (H_TIMI + 1), hl
    ei
    ret

; void vdp_wait_vblank(void)
_vdp_wait_vblank:
    xor a
    ld (_vblank_flag), a
    ei
_vwvb_loop:
    halt
    ld a, (_vblank_flag)
    or a
    jr z, _vwvb_loop
    ret

; ============================================================================
; H_TIMI VBLANK Interrupt Service Routine (60Hz)
; ============================================================================
_htimi_isr:
    push af
    push bc
    push de
    push hl
    push ix
    push iy

    ; Reset CPU Meter border color to backdrop_color
    ld a, (_debug_cpu_meter)
    or a
    jr z, _skip_border_reset
    ld a, (_backdrop_color)
    out (VDP_CTRL), a
    ld a, #0x87
    out (VDP_CTRL), a
_skip_border_reset:

    ; Increment frame_cnt
    ld hl, #_frame_cnt
    inc (hl)

    ; 1. Build ram_sat[128] from logical_sprites[32] with +7 (mod 32) flicker rotation
    ld a, (_frame_cnt)
    ld b, a
    add a, a
    add a, a
    add a, a
    sub b               ; A = frame_cnt * 7
    and #31
    ld c, a             ; C = current logical sprite index
    ld b, #32           ; 32 sprites
    ld de, #_ram_sat
_sat_build_loop:
    ld l, c
    ld h, #0
    add hl, hl
    add hl, hl
    add hl, hl          ; * 8 bytes per SpriteObj
    ld ix, #_logical_sprites
    ex de, hl
    add ix, de          ; IX = &logical_sprites[c]
    ex de, hl           ; DE = &ram_sat[out]
    ld a, 4(ix)         ; active flag
    or a
    jr z, _sat_inactive
    ld a, 0(ix)         ; y
    ld (de), a
    inc de
    ld a, 1(ix)         ; x
    ld (de), a
    inc de
    ld a, 2(ix)         ; pattern
    ld (de), a
    inc de
    ld a, 3(ix)         ; color
    ld (de), a
    inc de
    jr _sat_next
_sat_inactive:
    ld a, #0xD1         ; hide below screen (209, not 208 terminator)
    ld (de), a
    inc de
    xor a
    ld (de), a
    inc de
    ld (de), a
    inc de
    ld (de), a
    inc de
_sat_next:
    ld a, c
    add a, #7
    and #31
    ld c, a
    djnz _sat_build_loop

    ; Transfer ram_sat (128 bytes = 8 * OUTI16) to VRAM 0x1B00
    ld hl, #0x1B00
    call _vdp_set_wr_addr
    ld hl, #_ram_sat
    ld c, #VDP_DATA
    ld b, #0
    ld d, #8
_sat_outi_loop:
    OUTI16
    dec d
    jr nz, _sat_outi_loop

    ; 2. Dynamic BG Tile Pool Transfer (dtq, capped at 512 bytes total = 256B PGT + 256B CT)
    ld a, (_dtq_count)
    or a
    jr z, _dtq_done
    ld b, a
    ld ix, #_dtq
_dtq_loop:
    push bc
    ld a, 10(ix)        ; active
    or a
    jr z, _dtq_next_pop

    ; Transfer PGT
    ld l, 0(ix)
    ld h, 1(ix)
    call _vdp_set_wr_addr
    ld l, 4(ix)
    ld h, 5(ix)
    ld b, 8(ix)         ; byte_len
    ld c, #VDP_DATA
    otir

    ; Transfer CT
    ld l, 2(ix)
    ld h, 3(ix)
    call _vdp_set_wr_addr
    ld l, 6(ix)
    ld h, 7(ix)
    ld b, 8(ix)
    ld c, #VDP_DATA
    otir

    ld 10(ix), #0       ; mark consumed
_dtq_next_pop:
    ld de, #32
    add ix, de
    pop bc
    djnz _dtq_loop
    xor a
    ld (_dtq_count), a
_dtq_done:

    ; 3. Transfer Active PNT (704 bytes = 44 * OUTI16) to VRAM 0x1840
    ld hl, #0x1840
    call _vdp_set_wr_addr
    ld hl, #(_ram_pnt + 64)
    ld c, #VDP_DATA
    ld b, #0
    ld d, #44
_pnt_outi_loop:
    OUTI16
    dec d
    jr nz, _pnt_outi_loop

    ; 4. Update 60Hz PSG Driver
    call _psg_tick_60hz

    ; Signal main loop
    ld a, #1
    ld (_vblank_flag), a

    pop iy
    pop ix
    pop hl
    pop de
    pop bc
    pop af
    jp _htimi_old
