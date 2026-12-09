; =============================================================================
; vdp.asm - V9938 SCREEN 5 Low-level Driver (C-BIOS compatible)
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99
VDP_PAL     equ 0x9A
VDP_IND     equ 0x9B

; -----------------------------------------------------------------------------
; VdpWriteReg: Write value E to VDP Register A
; -----------------------------------------------------------------------------
VdpWriteReg:
    ld c, a
    ld a, e
    out (VDP_CTRL), a
    ld a, c
    or 0x80
    out (VDP_CTRL), a
    ret

; -----------------------------------------------------------------------------
; VdpWaitCmd: Wait until VDP command completes (S#2 bit 0 == 0)
; -----------------------------------------------------------------------------
VdpWaitCmd:
    push af
    ld a, 2
    out (VDP_CTRL), a
    ld a, 0x80 + 15
    out (VDP_CTRL), a
.wait:
    in a, (VDP_CTRL)
    rrca
    jr c, .wait
    xor a
    out (VDP_CTRL), a
    ld a, 0x80 + 15
    out (VDP_CTRL), a
    pop af
    ret

; -----------------------------------------------------------------------------
; VdpSetWriteAddr: Set 17-bit VRAM write address (A = bit16, HL = bit15..0)
; -----------------------------------------------------------------------------
VdpSetWriteAddr:
    ; R#14 = ((A & 1) << 2) | (HL >> 14)
    push af
    push bc
    rlca
    rlca
    and 0x04
    ld c, a
    ld a, h
    rlca
    rlca
    and 0x03
    or c
    out (VDP_CTRL), a
    ld a, 0x80 + 14
    out (VDP_CTRL), a
    ld a, l
    out (VDP_CTRL), a
    ld a, h
    and 0x3F
    or 0x40
    out (VDP_CTRL), a
    pop bc
    pop af
    ret

; -----------------------------------------------------------------------------
; VdpInitScreen5: Initialize V9938 into SCREEN 5 (256x212, 16 colors, SprMode2)
; -----------------------------------------------------------------------------
VdpInitScreen5:
    ; Use BIOS CHGMOD (0x005F) to initialize all V9938/V9958 registers cleanly for SCREEN 5
    ld a, 5
    call 0x005F
    di
    ; R#1 = 0x22 (Display OFF during init, IE0=1, 16x16 sprites)
    ld e, 0x22
    ld a, 1
    call VdpWriteReg
    ; R#2 = 0x1F (Page 0 display)
    ld e, 0x1F
    ld a, 2
    call VdpWriteReg
    ; R#5 = 0xEF, R#11 = 0x00 (SAT at 0x07600, Color at 0x07400)
    ld e, 0xEF
    ld a, 5
    call VdpWriteReg
    ld e, 0x00
    ld a, 11
    call VdpWriteReg
    ; R#6 = 0x0F (SPGT at 0x07800)
    ld e, 0x0F
    ld a, 6
    call VdpWriteReg
    ; R#7 = 0x11 (Border color = 1)
    ld e, 0x11
    ld a, 7
    call VdpWriteReg
    ; R#8 = 0x08 (VR=1 64Kx4, SPD=0 Sprites ON, TP=0)
    ld e, 0x08
    ld a, 8
    call VdpWriteReg
    ; R#9 = 0x80 (212 lines, NTSC)
    ld e, 0x80
    ld a, 9
    call VdpWriteReg
    ; Clear entire 128KB VRAM using HMMV (0,0)-(256,1024) with color 0x11
    xor a
    ld (VarDisplayPage), a
    ret

; -----------------------------------------------------------------------------
; VdpDisplayOn: Enable display + VSYNC IRQ
; -----------------------------------------------------------------------------
VdpDisplayOn:
    ld e, 0xEF
    ld a, 5
    call VdpWriteReg
    ld e, 0x00
    ld a, 11
    call VdpWriteReg
    ld e, 0x0F
    ld a, 6
    call VdpWriteReg
    ld e, 0x08              ; VR=1, SPD=0 (Sprites ON)
    ld a, 8
    call VdpWriteReg
    ld e, 0x42              ; BL=1, IE0=0 (polling VSYNC), SI=1 (16x16)
    ld a, 1
    call VdpWriteReg
    ret

; -----------------------------------------------------------------------------
; VdpLoadPalette: Load 16 colors from HL (32 bytes)
; -----------------------------------------------------------------------------
VdpLoadPalette:
    xor a
    out (VDP_CTRL), a
    ld a, 0x80 + 16
    out (VDP_CTRL), a
    ld c, VDP_PAL
    ld b, 32
.loop:
    outi
    jr nz, .loop
    ret

; -----------------------------------------------------------------------------
; VdpFillRect: HMMV rectangle fill
; Input: HL = ptr to 7-byte block: DX(2), DY(2), NX(2), NY(2), COL(1) -> 9 bytes!
; Wait: standard HMMV uses R#36..R#46:
;   DX(2), DY(2), NX(2), NY(2), CLR(1), ARG(1=0), CMD(1=0xC0)
; Let's pass HL = pointer to 9 bytes (DX, DY, NX, NY, CLR)
; -----------------------------------------------------------------------------
VdpHMMV:
    push bc
    call VdpWaitCmd
    ld a, 36
    out (VDP_CTRL), a
    ld a, 0x80 + 17
    out (VDP_CTRL), a
    ld c, VDP_IND
    ld b, 9
.loop:
    outi
    jr nz, .loop
    xor a
    out (VDP_IND), a        ; ARG = 0
    ld a, 0xC0              ; CMD = HMMV
    out (VDP_IND), a
    pop bc
    ret

; -----------------------------------------------------------------------------
; VdpHMMM: High-speed VRAM->VRAM copy
; Input: HL = ptr to 12-byte params:
;   SX(2), SY(2), DX(2), DY(2), NX(2), NY(2)
; -----------------------------------------------------------------------------
VdpHMMM:
    push bc
    call VdpWaitCmd
    ld a, 32
    out (VDP_CTRL), a
    ld a, 0x80 + 17
    out (VDP_CTRL), a
    ld c, VDP_IND
    ld b, 12
.loop:
    outi
    jr nz, .loop
    xor a
    out (VDP_IND), a        ; Dummy CLR (R#44)
    out (VDP_IND), a        ; ARG = 0 (R#45)
    ld a, 0xD0              ; CMD = HMMM (R#46)
    out (VDP_IND), a
    pop bc
    ret

; -----------------------------------------------------------------------------
; VdpLMMM_Buf: Logical VRAM->VRAM copy with color 0 transparent (TPSET = 0x98)
; -----------------------------------------------------------------------------
VdpLMMM_Buf:
    ld hl, RamVdpCmd
    push bc
    call VdpWaitCmd
    ld a, 32
    out (VDP_CTRL), a
    ld a, 0x80 + 17
    out (VDP_CTRL), a
    ld c, VDP_IND
    ld b, 12
.l_loop:
    outi
    jr nz, .l_loop
    xor a
    out (VDP_IND), a        ; Dummy CLR (R#44)
    out (VDP_IND), a        ; ARG = 0 (R#45)
    ld a, 0x98              ; CMD = LMMM + TIMP (color 0 transparent)
    out (VDP_IND), a
    pop bc
    ret

; -----------------------------------------------------------------------------
; VdpSetPal1: Set palette 1 to RB=D, G=E (for red damage flash)
; -----------------------------------------------------------------------------
VdpSetPal1:
    ld a, 1
    out (VDP_CTRL), a
    ld a, 0x80 + 16
    out (VDP_CTRL), a
    ld a, d
    out (VDP_PAL), a
    ld a, e
    out (VDP_PAL), a
    ret

; -----------------------------------------------------------------------------
; VdpHMMM_Inline: Copy using RAM cmd buffer at RamVdpCmd (12 bytes)
; -----------------------------------------------------------------------------
VdpHMMM_Buf:
    ld hl, RamVdpCmd
    jp VdpHMMM

; -----------------------------------------------------------------------------
; VdpWriteBytes: Copy BC bytes from DE to VRAM (A:HL)
; -----------------------------------------------------------------------------
VdpWriteBytes:
    call VdpWaitCmd
    call VdpSetWriteAddr
    ex de, hl
.loop:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    dec bc
    ld a, b
    or c
    jr nz, .loop
    ret

; -----------------------------------------------------------------------------
; VdpFlipPage: Toggle VarDisplayPage (0 <-> 1) and update R#2
; -----------------------------------------------------------------------------
VdpFlipPage:
    ld a, (VarDisplayPage)
    xor 1
    ld (VarDisplayPage), a
    or a
    ld e, 0x1F
    jr z, .page0
    ld e, 0x3F
.page0:
    ld a, 2
    jp VdpWriteReg

; -----------------------------------------------------------------------------
; WaitVSync: Wait for 1 VBLANK using JIFFY (0xFC9E) or HALT
; -----------------------------------------------------------------------------
WaitVSync:
    push af
    ld a, 2
    out (VDP_CTRL), a
    ld a, 0x80 + 15
    out (VDP_CTRL), a
.w_out:
    in a, (VDP_CTRL)
    and 0x40                ; S#2 bit6 = VR (VBLANK)
    jr nz, .w_out
.w_in:
    in a, (VDP_CTRL)
    and 0x40
    jr z, .w_in
    xor a
    out (VDP_CTRL), a
    ld a, 0x80 + 15
    out (VDP_CTRL), a
    pop af
    ret
