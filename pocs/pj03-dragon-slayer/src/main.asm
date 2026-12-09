; =============================================================================
; src/main.asm - DRAGON SLAYER (PC-8801 LEVEL 2.0 -> MSX2 SCREEN 7 Port)
;   Target: MSX2 (V9938 SCREEN 7 512x212 / 16 colors / 128KB VRAM / C-BIOS)
;   Format: 256KB ASCII8 MegaROM (32 Banks x 8KB)
;     Bank 0 (0x4000-0x5FFF): ROM Header, Init, Title, Input, V9938/PSG Driver
;     Bank 1 (0x6000-0x7FFF): Core Game Logic (HMMM/LMMM, L2.0 Rules, 8 Spells)
;     Bank 2 (0x8000-0x9FFF): 24 x 32x16 Tiles (6144B), Font (512B), Palette, Strings
;     Bank 3 (0xA000-0xBFFF): 16 x 32x16 4-Color Sprites (4096B)
;     Bank 8..27 (0xA000-0xBFFF): All 20 Authentic PC-88 MAZEs (80x100 each!)
; =============================================================================

    OUTPUT "build/ds_sc7_opt.rom"

ENASLT      equ 0x0024
RSLREG      equ 0x0138
EXPTBL      equ 0xFCC1
SLTTBL      equ 0xFCC5

; =============================================================================
; BANK 0 (0x4000 - 0x5FFF)
; =============================================================================
    ORG 0x4000

RomHeader:
    db "AB"
    dw Init
    dw 0, 0, 0, 0, 0, 0

Init:
    di
    ld sp, 0xF200

    xor a : ld (0x6000), a
    inc a : ld (0x6800), a
    inc a : ld (0x7000), a
    inc a : ld (0x7800), a

    call RSLREG
    rrca : rrca : and 0x03
    ld c, a : ld b, 0
    ld hl, EXPTBL : add hl, bc
    ld a, (hl) : and 0x80 : or c : ld c, a
    bit 7, a : jr z, .no_exp
    ld hl, SLTTBL
    ld a, c : and 0x03 : ld e, a : ld d, 0 : add hl, de
    ld a, (hl) : and 0x0C : or c : ld c, a
.no_exp:
    ld a, c : ld h, 0x80 : call ENASLT
    di

    ; Clear work RAM (0xE000..0xE3FF)
    ld hl, 0xE000 : ld de, 0xE001 : ld bc, 0x03FF : ld (hl), 0 : ldir

    call VdpInitScreen7
    call SoundInit
    call VdpClearScreen
    call VdpUploadAtlas
    call VdpDisplayOn

    call ShowTitleScreen

    ; Initial Hero Stats
    ld hl, 100 : ld (VarHp), hl : ld (VarMaxHp), hl
    ld hl, 12  : ld (VarStr), hl
    ld hl, 40  : ld (VarMag), hl
    ld hl, 0   : ld (VarExp), hl : ld (VarGold), hl
    xor a      : ld (VarItem), a
    ld a, 0x5A : ld (VarRng), a

    ld a, (VarStage)
    call GameLoadStage

; -----------------------------------------------------------------------------
; Main Loop (60Hz VSync)
; -----------------------------------------------------------------------------
MainLoop:
    call WaitVSync
    call SoundUpdate

    ld a, (VarRng) : add a, 17 : ld (VarRng), a
    call GameTickIndicator

    ld a, (VarMoveCd) : or a : jr z, .read_inp
    dec a : ld (VarMoveCd), a
    jr .chk_magic

.read_inp:
    call ReadKeyRow8
    bit 0, a
    jr z, .no_sp
    ld b, a
    ld a, (VarPrevSp) : or a : ld a, b : jr nz, .chk_dir
    ld a, 1 : ld (VarPrevSp), a
    call GameSwapItem
    jr .chk_magic
.no_sp:
    push af : xor a : ld (VarPrevSp), a : pop af

.chk_dir:
    bit 5, a : jr nz, .go_up
    bit 6, a : jr nz, .go_dn
    bit 4, a : jr nz, .go_lt
    bit 7, a : jr nz, .go_rt
    jr .chk_magic

.go_up: ld b, 0  : ld c, -1 : jr .do_mv
.go_dn: ld b, 0  : ld c, 1  : jr .do_mv
.go_lt: ld b, -1 : ld c, 0  : jr .do_mv
.go_rt: ld b, 1  : ld c, 0
.do_mv:
    ld a, 2 : ld (VarMoveCd), a
    call GameTryMove

.chk_magic:
    call CheckMagicKeys
    jp MainLoop

; -----------------------------------------------------------------------------
; ShowTitleScreen: SCREEN 7 High-Res Title with Brick Border & 4-Color Hero/Dragon
; -----------------------------------------------------------------------------
ShowTitleScreen:
    call VdpClearScreen

    ; Top & bottom brick wall strips (16 tiles x 32px = 512px!)
    xor a
.tb_lp:
    push af
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *32
    push hl
    ld de, 16 : ld a, 1 : call BlitTileHMMM
    pop hl
    ld de, 180 : ld a, 1 : call BlitTileHMMM
    pop af
    inc a : cp 16 : jr nz, .tb_lp

    ; Showcase 4-color Hero (left) & Dragon Head/Body (right)
    ld hl, 96  : ld de, 56 : ld a, 1 : call BlitSpriteLMMM   ; Hero w/ sword
    ld hl, 384 : ld de, 56 : ld a, 7 : call BlitTileHMMM     ; Dragon head
    ld hl, 384 : ld de, 72 : ld a, 10: call BlitTileHMMM     ; Dragon body
    call VdpWaitCmd

    ld b, 24 : ld c, 52  : ld de, StrTitle1 : ld a, 11 : call PrintStr
    ld b, 19 : ld c, 70  : ld de, StrTitle2 : ld a, 15 : call PrintStr
    ld b, 17 : ld c, 84  : ld de, StrTitle3 : ld a, 7  : call PrintStr
    ld b, 21 : ld c, 114 : ld de, StrTitle4 : ld a, 11 : call PrintStr
    ld b, 19 : ld c, 136 : ld de, StrTitle5 : ld a, 15 : call PrintStr
    ld b, 17 : ld c, 154 : ld de, StrTitle6 : ld a, 14 : call PrintStr

    call SoundStartFanfare
    xor a : ld (VarStage), a
.t_lp:
    call WaitVSync
    call SoundUpdate
    ld a, (VarStage) : inc a : ld l, a : ld h, 0
    ld b, 35 : ld c, 114 : call PrintNum5

    call ReadKeyRow8
    bit 0, a : jr nz, .t_start
    bit 5, a : jr nz, .t_up
    bit 6, a : jr nz, .t_dn
    jr .t_lp
.t_up:
    ld a, (VarStage) : inc a : cp 20 : jr c, .tu_ok : xor a
.tu_ok:
    ld (VarStage), a
    ld a, 1 : call SoundPlaySfx
    ld b, 10
.tw1: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .tw1
    jr .t_lp
.t_dn:
    ld a, (VarStage) : dec a : cp 20 : jr c, .td_ok : ld a, 19
.td_ok:
    ld (VarStage), a
    ld a, 1 : call SoundPlaySfx
    ld b, 10
.tw2: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .tw2
    jr .t_lp
.t_start:
    ld a, 1 : ld (VarPrevSp), a
    ret

; -----------------------------------------------------------------------------
; Keyboard Matrix Readers (MSX PPI 0xAA / 0xA9)
; -----------------------------------------------------------------------------
ReadKeyRow:
    ld b, a
    in a, (0xAA) : and 0xF0 : or b : out (0xAA), a
    in a, (0xA9) : cpl : ret

ReadKeyRow8:
    ld a, 8 : jr ReadKeyRow

CheckMagicKeys:
    ld a, (VarMgcCd) : or a : jr z, .cm_go
    dec a : ld (VarMgcCd), a : ret
.cm_go:
    ld a, 3 : call ReadKeyRow
    bit 7, a : jr nz, .m_j
    bit 0, a : jr nz, .m_c
    bit 3, a : jr nz, .m_f

    ld a, 4 : call ReadKeyRow
    bit 7, a : jr nz, .m_r
    bit 2, a : jr nz, .m_m
    bit 1, a : jr nz, .m_l

    ld a, 5 : call ReadKeyRow
    bit 5, a : jr nz, .m_x
    bit 7, a : jr nz, .m_z
    ret
.m_j: ld a, 0 : jr .do_m
.m_r: ld a, 1 : jr .do_m
.m_m: ld a, 2 : jr .do_m
.m_c: ld a, 3 : jr .do_m
.m_x: ld a, 4 : jr .do_m
.m_z: ld a, 5 : jr .do_m
.m_l: ld a, 6 : jr .do_m
.m_f: ld a, 7
.do_m:
    push af : ld a, 20 : ld (VarMgcCd), a : pop af
    jp GameCastMagic

    INCLUDE "src/vdp.asm"

    ASSERT $ <= 0x6000, "Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

; =============================================================================
; BANK 1 (0x6000 - 0x7FFF): Core Game Logic
; =============================================================================
    ORG 0x6000
    INCLUDE "src/game.asm"
    ASSERT $ <= 0x8000, "Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

; =============================================================================
; BANK 2 (0x8000 - 0x9FFF): 32x16 Tiles (6144B), Font (512B), Palette, Strings
; =============================================================================
    ORG 0x8000
Tile32x16Data:  INCBIN "assets/tiles32x16.bin"
Font8x8Data:    INCBIN "assets/font_8x8.bin"
PaletteData:    INCBIN "assets/palette.bin"

StrTitle1:      db "DRAGON SLAYER", 0
StrTitle2:      db "PC-8801 LEVEL 2.0 PORT", 0
StrTitle3:      db "MSX2 SCREEN 7 (512x212 16C)", 0
StrTitle4:      db "START STAGE:", 0
StrTitle5:      db "UP/DN:STAGE   SPACE:PLAY", 0
StrTitle6:      db "SOURCE: DS20.D88 (ALL 20 MAZES)", 0

StrTopBanner:   db "DRAGON SLAYER LEVEL 2.0  [MSX2 SCREEN 7 / DS20.D88]", 0
StrBotHint:     db "ARROWS:MOVE  SPACE:PICK/DROP  J/R/M/C/X/Z/L/F:MAGIC         ", 0

StrLblStg:      db "STAGE", 0
StrLblHp:       db "HP", 0
StrLblStr:      db "STR", 0
StrLblMag:      db "MAG", 0
StrLblExp:      db "EXP", 0
StrLblGld:      db "GOLD", 0
StrLblCrw:      db "CROWN", 0
StrLblItm:      db "EQUIP ITEM", 0
StrLblMgc:      db "MAGIC SPELLS", 0
StrMagic1:      db "J:JUMP  R:RET ", 0
StrMagic2:      db "M:MAP   C:CHG ", 0
StrMagic3:      db "X:BRK   Z:FRZ ", 0
StrMagic4:      db "L:HEAL  F:FLSH", 0

StrItmNone:     db "NONE    ", 0
StrItmSword:    db "SWORD   ", 0
StrItmKey:      db "KEY     ", 0
StrItmCross:    db "CROSS   ", 0
StrItmPStone:   db "P.STONE ", 0
StrItmRing:     db "RING    ", 0
StrItmCrown:    db "CROWN   ", 0

StrMsgNoSword:  db "EQUIP SWORD TO ATTACK MONSTERS!", 0
StrMsgKill:     db "MONSTER DEFEATED! EXP & MAX HP UP!", 0
StrMsgDragHit:  db "STRUCK THE DRAGON!", 0
StrMsgDragDie:  db "DRAGON SLAIN! 4 CROWNS APPEARED IN ITS LAIR!", 0
StrMsgChest:    db "OPENED TREASURE CHEST WITH KEY!", 0
StrMsgWarp:     db "WARPED BACK TO HOME!", 0
StrMsgStrUp:    db "POWER STONE DELIVERED AT HOME! STR +5!", 0
StrMsgCrown:    db "CROWN DELIVERED TO HOME!", 0
StrMsgHeal:     db "HP FULLY RESTORED!", 0
StrMsgDead:     db "DEFEATED! REVIVED AT HOME WITH HALF HP...", 0
StrMsgCrownMgc: db "CANNOT CAST MAGIC WHILE CARRYING A CROWN!", 0
StrMsgNoMag:    db "NOT ENOUGH MAGIC POWER!", 0
StrMsgJump:     db "CAST JUMP -> RETURNED TO HOME!", 0
StrMsgRetSet:   db "RETURN POINT MARKED!", 0
StrMsgRetGo:    db "CAST RETURN -> TELEPORTED TO MARKED POINT!", 0
StrMsgMap:      db "80x100 MAP (GREEN=WALL WHITE=HOME RED=DRAGON)", 0
StrMsgChange:   db "CAST CHANGE -> ADJACENT WALLS CLEARED!", 0
StrMsgBreak:    db "CAST BREAK -> ROCKS/CHESTS SHATTERED!", 0
StrMsgFreeze:   db "CAST FREEZE -> MONSTERS FROZEN!", 0
StrMsgFlash:    db "CAST FLASH -> ALL VISIBLE MONSTERS CLEARED!", 0

    ASSERT $ <= 0xA000, "Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

; =============================================================================
; BANK 3 (0xA000 - 0xBFFF): 16 x 32x16 4-Color Sprites (4096B)
; =============================================================================
    ORG 0xA000
Spr32x16Data:   INCBIN "assets/sprites32x16.bin"
    ASSERT $ <= 0xC000, "Bank 3 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 4..7 (Reserved)
; =============================================================================
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 4
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 5
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 6
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 7

; =============================================================================
; BANK 8..27: All 20 Authentic PC-88 MAZEs (80x100 = 8000B each)
; =============================================================================
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze01.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze02.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze03.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze04.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze05.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze06.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze07.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze08.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze09.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze10.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze11.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze12.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze13.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze14.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze15.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze16.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze17.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze18.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze19.bin" : ds 0xC000 - $, 0xFF
    OUTPUT "build/ds_sc7_opt.rom", a : ORG 0xA000 : INCBIN "assets/maze20.bin" : ds 0xC000 - $, 0xFF

; =============================================================================
; RAM Map (0xC000 - 0xF200)
; =============================================================================
RamMap          equ 0xC000  ; 8000 bytes (0xC000..0xDF3F)

VarStage        equ 0xE000
VarPx           equ 0xE001
VarPy           equ 0xE002
VarHomeX        equ 0xE003
VarHomeY        equ 0xE004
VarItem         equ 0xE005
VarCrowns       equ 0xE006
VarDragDead     equ 0xE007
VarDragHp       equ 0xE008
VarFreezeTurns  equ 0xE009
VarIndPos       equ 0xE00A
VarIndTick      equ 0xE00B
VarMoveCd       equ 0xE00C
VarMgcCd        equ 0xE00D
VarPrevSp       equ 0xE00E
VarRng          equ 0xE00F
VarHp           equ 0xE010  ; 2B
VarMaxHp        equ 0xE012  ; 2B
VarStr          equ 0xE014  ; 2B
VarMag          equ 0xE016  ; 2B
VarExp          equ 0xE018  ; 2B
VarGold         equ 0xE01A  ; 2B
VarGhostAct     equ 0xE01C
VarGhostX       equ 0xE01D
VarGhostY       equ 0xE01E
VarFxTimer      equ 0xE01F
VarFxX          equ 0xE020  ; 2B (DX 0..320)
VarFxY          equ 0xE022  ; 2B (DY 16..176)
VarRetSet       equ 0xE024
VarRetX         equ 0xE025
VarRetY         equ 0xE026
VarSfxType      equ 0xE027
VarSfxTick      equ 0xE028
VarBgmActive    equ 0xE029
VarBgmPos       equ 0xE02A
VarBgmTick      equ 0xE02B
VarVpX          equ 0xE02C
VarVpY          equ 0xE02D
VarVpRowCnt     equ 0xE02E
VarScrX         equ 0xE030  ; 2B
VarScrY         equ 0xE032  ; 2B
VarTxtFg        equ 0xE034
VarTxtXb        equ 0xE035
VarTxtY         equ 0xE036
VarTmpY         equ 0xE037
VarVpDirty      equ 0xE038

BufNumStr       equ 0xE040  ; 8B
RamCmd          equ 0xE050  ; 15B VDP command buffer
RamMonsters     equ 0xE100  ; 64B (8 x 8B)
