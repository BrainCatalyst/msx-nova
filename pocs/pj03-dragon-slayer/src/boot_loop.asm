; =============================================================================
; src/boot_loop.asm - Shared ROM Header, Slot Init, & Main Loop (Bank 0)
; =============================================================================

    ORG 0x4000
RomHeader:
    db "AB"
    dw Init
    dw 0, 0, 0, 0, 0, 0

Init:
    di
    ld sp, 0xF200
    ; Initialize ASCII8 MegaROM mapper banks 0, 1, 2, 3
    xor a : ld (0x6000), a : inc a : ld (0x6800), a : inc a : ld (0x7000), a : inc a : ld (0x7800), a
    ; Enable Page 2 (0x8000-0xBFFF) to match Page 1 slot (C-BIOS & MSX1/2 safe)
    call RSLREG : rrca : rrca : and 0x03 : ld c, a : ld b, 0
    ld hl, EXPTBL : add hl, bc : ld a, (hl) : and 0x80 : or c : ld c, a
    bit 7, a : jr z, .ne
    ld hl, SLTTBL : ld a, c : and 0x03 : ld e, a : ld d, 0 : add hl, de
    ld a, (hl) : and 0x0C : or c : ld c, a
.ne: ld a, c : ld h, 0x80 : call ENASLT : di

    ; Clear RAM variables (0xE000 - 0xE3FF)
    ld hl, 0xE000 : ld de, 0xE001 : ld bc, 0x03FF : ld (hl), 0 : ldir
    call SoundInit
    call VdpInit
    call VdpShowTitle

    ; Initial Hero Stats (PC-88 LEVEL 2.0)
    ld hl, 100 : ld (VarHp), hl : ld (VarMaxHp), hl
    ld hl, 12  : ld (VarStr), hl : ld hl, 40 : ld (VarMag), hl
    ld hl, 0   : ld (VarExp), hl : ld (VarGold), hl
    xor a : ld (VarItem), a : ld a, 0x5A : ld (VarRng), a
    ld a, (VarStage) : call GameLoadStage

MainLoop:
    call WaitVSync
    call SoundUpdate
    ld a, (VarRng) : add a, 17 : ld (VarRng), a
    call GameTickIndicator

    ld a, (VarMoveCd) : or a : jr z, .ri
    dec a : ld (VarMoveCd), a : jr .cm
.ri:
    call ReadInputCombined
    bit 0, a : jr z, .nsp
    ld b, a : ld a, (VarPrevSp) : or a : ld a, b : jr nz, .cd
    ld a, 1 : ld (VarPrevSp), a : call GameSwapItem : jr .cm
.nsp: push af : xor a : ld (VarPrevSp), a : pop af
.cd:
    bit 5, a : jr nz, .gu : bit 6, a : jr nz, .gd
    bit 4, a : jr nz, .gl : bit 7, a : jr nz, .gr : jr .cm
.gu: ld b, 0  : ld c, -1 : jr .mv
.gd: ld b, 0  : ld c, 1  : jr .mv
.gl: ld b, -1 : ld c, 0  : jr .mv
.gr: ld b, 1  : ld c, 0
.mv: ld a, 2 : ld (VarMoveCd), a : call GameTryMove
.cm: call CheckMagicKeys : jp MainLoop
