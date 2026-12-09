; =============================================================================
; dq1_main.asm - PJ02 Dragon Quest 1 MSX2 Full Alefgard Campaign (Phase 3)
;   Target: MSX2 (V9938 SCREEN 5, 128KB VRAM, PSG 3ch, C-BIOS compatible)
;   Bank Map (8KB x 32 banks = 256KB ASCII8):
;     Bank 0  (0x4000-0x5FFF): Core Engine, VDP, Drop-Shadow JP UI, 64x64/32x32 Map, PSG
;     Bank 1  (0x6000-0x7FFF): Title, Smart Action, All-12-Map Events, Tiered Shop, Cheats
;     Bank 2  (0x8000-0x9FFF): Palette, Refined 8x8 JP Font, 28 Tiles, 2-Layer Sprites, Strings
;     Bank 3  (0xA000-0xBFFF): Maps P1 (6 maps: 0,2,3,4,5,6) + 14 Monster 16B LUTs
;     Bank 4  (0x6000-0x7FFF): DQ1 Battle Engine (14 Monsters, Bosses, Dragonlord 2-Form, Ending)
;     Bank 5  (0x6000-0x7FFF): FC/MSX Compatible 120-bit Fukkatsu no Jumon
;     Bank 6  (0xA000-0xBFFF): Field Battle BG Part 1 (8,192B)
;     Bank 7  (0xA000-0xBFFF): Field Battle BG Part 2 + Slime Base + Drakee Base
;     Bank 8  (0xA000-0xBFFF): Cave Battle BG Part 1 (8,192B)
;     Bank 9  (0xA000-0xBFFF): Cave Battle BG Part 2 + Skeleton Base + Golem Base
;     Bank 10 (0xA000-0xBFFF): Alefgard 64x64 Overworld (4,096B) + Dragon Base + Boss Base
;     Bank 11 (0xA000-0xBFFF): Maps P2 (5 maps: 7,8,9,10,11)
;     Banks 12..31: 20 Banks (160KB) FREE!
; =============================================================================

    OUTPUT "build/dq1_msx2_proto.rom"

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
    ld sp, 0xF380

    xor a
    ld (0x6000), a
    inc a
    ld (0x6800), a
    inc a
    ld (0x7000), a
    inc a
    ld (0x7800), a

    call RSLREG
    rrca
    rrca
    and 0x03
    ld c, a
    ld b, 0
    ld hl, EXPTBL
    add hl, bc
    ld a, (hl)
    and 0x80
    or c
    ld c, a
    bit 7, a
    jr z, .no_exp
    ld hl, SLTTBL
    ld a, c
    and 0x03
    ld e, a
    ld d, 0
    add hl, de
    ld a, (hl)
    and 0x0C
    or c
    ld c, a
.no_exp:
    ld a, c
    ld h, 0x80
    call ENASLT
    di

    ld hl, 0xC000
    ld de, 0xC001
    ld bc, 0x00FF
    ld (hl), 0
    ldir

    ; Initial Hero state (ラダトーム城 2F 玉座の間: 王様(14,14)の目の前!)
    ld a, 14
    ld (VarPlayerX), a
    ld a, 15
    ld (VarPlayerY), a
    xor a
    ld (VarFacingDir), a
    ld a, 1
    ld (VarLv), a
    ld (VarMsgSpeed), a
    ld (VarWpnId), a
    ld (VarArmId), a
    xor a
    ld (VarShdId), a
    ld hl, 15
    ld (VarHp), hl
    ld (VarMaxHp), hl
    ld hl, 6
    ld (VarMp), hl
    ld (VarMaxMp), hl
    ld hl, 120
    ld (VarGold), hl
    ld hl, 0
    ld (VarExp), hl
    call RecalcHeroStats
    ld a, 1
    ld (VarKeys), a
    ld a, 2
    ld (VarHerbs), a
    ld (VarTorches), a
    ld a, 0xA5
    ld (VarRngSeed), a

    xor a
    call MapLoadById

    call VdpInitScreen5
    call SoundInit

    ld a, 2
    ld (0x7000), a
    ld hl, PaletteData
    call VdpLoadPalette

    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), hl
    ld hl, 256
    ld (RamVdpCmd + 4), hl
    ld hl, 512
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    call UiUploadFontJp
    call MapUploadTiles
    call ShowTitleScreen

    ld a, (VarCheatMode)
    or a
    jr z, .init_ui
    ld a, 1
    ld (VarCheatNoDark), a
    ld (VarHasRainbowDrop), a
    ld a, 6
    ld (VarKeys), a
    ld (VarTorches), a
    ld (VarHerbs), a
    ld hl, 2000
    ld (VarGold), hl

.init_ui:
    ; Clear both display pages (Page 0 & 1) so no Title/Prologue text remains in the 4px viewport margins!
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), hl
    ld hl, 256
    ld (RamVdpCmd + 4), hl
    ld hl, 512
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    call SoundPlayMapBgm
    call UiDrawFramesBoth
    call UiDrawStatusAll
    call MapDrawViewportFull

    ld a, (VarCheatMode)
    or a
    ld hl, MsgGrpWelcome
    jr z, .sw
    ld hl, MsgGrpCheatStart
.sw:
    call UiShowMessage4

    call HeroInitSprites
    call VdpDisplayOn

; -----------------------------------------------------------------------------
; Main Loop
; -----------------------------------------------------------------------------
MainLoop:
    call WaitVSync
    call SoundUpdate
    call NpcUpdateTick

    ld a, (VarRngSeed)
    inc a
    ld (VarRngSeed), a

    ld a, (VarBumpCooldown)
    or a
    jr z, .no_cd
    dec a
    ld (VarBumpCooldown), a
.no_cd:

    call HandleCheatHotkeys
    call ReadInputRow8

    bit 0, a
    jr z, .no_space
    ld b, a
    ld a, (VarPrevSpace)
    or a
    ld a, b
    jr nz, .after_sp
    ld a, 1
    ld (VarPrevSpace), a
    call HandleSmartAction
    jp MainLoop
.no_space:
    push af
    xor a
    ld (VarPrevSpace), a
    pop af
.after_sp:

    bit 5, a
    jr nz, .try_up
    bit 6, a
    jr nz, .try_down
    bit 4, a
    jr nz, .try_left
    bit 7, a
    jr nz, .try_right
    jp MainLoop

.try_up:
    xor a
    ld (VarFacingDir), a
    ld a, (VarPlayerX)
    ld b, a
    ld a, (VarPlayerY)
    dec a
    ld c, a
    xor a
    jr .try_move

.try_down:
    ld a, 1
    ld (VarFacingDir), a
    ld a, (VarPlayerX)
    ld b, a
    ld a, (VarPlayerY)
    inc a
    ld c, a
    ld a, 1
    jr .try_move

.try_left:
    ld a, 2
    ld (VarFacingDir), a
    ld a, (VarPlayerX)
    dec a
    ld b, a
    ld a, (VarPlayerY)
    ld c, a
    ld a, 2
    jr .try_move

.try_right:
    ld a, 3
    ld (VarFacingDir), a
    ld a, (VarPlayerX)
    inc a
    ld b, a
    ld a, (VarPlayerY)
    ld c, a
    ld a, 3

.try_move:
    push af
    push bc
    call HeroUpdateSprite
    pop bc
    push bc
    call NpcFindAt
    pop bc
    jp c, .blocked
    call MapGetTileAt
    rlca
    rlca
    and 0x03
    cp 1
    jp z, .blocked
    cp 3
    jp z, .blocked
    push af
    pop de
    pop af
    push de
    push af
    ld a, 1
    call SoundPlaySfx
    pop af
    call MapScrollStep

    call CheckMapWarp
    or a
    jr z, .no_warp
    pop de
    jp MainLoop
.no_warp:

    ; Torch / Remira step decay
    ld a, (VarTorchSteps)
    or a
    jr z, .no_tdec
    dec a
    ld (VarTorchSteps), a
    cp 60
    jr z, .t_redr
    or a
    jr nz, .no_tdec
.t_redr:
    call MapDrawViewportFull
.no_tdec:

    ; Toheros step decay
    ld a, (VarToherosSteps)
    or a
    jr z, .no_toh
    dec a
    ld (VarToherosSteps), a
.no_toh:
    call UiUpdateFooterRow

    ; Swamp damage (-1 HP, min 1; negated by Erdrick's Armor id=7!)
    pop de
    ld a, d
    cp 2
    jr nz, .chk_enc
    ld a, (VarArmId)
    cp 7
    jr z, .chk_enc          ; ロトのよろい disables swamp damage!
    ld hl, (VarHp)
    ld de, 2
    or a
    sbc hl, de
    jr c, .chk_enc
    ld hl, (VarHp)
    dec hl
    ld (VarHp), hl
    ld a, 4
    call SoundPlaySfx
    call UiUpdateDynamicStats

    ; Random Encounter check (Overworld Map 1 & Dark Caves 3, 6, 10)
.chk_enc:
    ld a, (VarNoEnc)
    or a
    jp nz, MainLoop
    ld a, (VarToherosSteps)
    or a
    jp nz, MainLoop
    ld a, (VarCurrentMap)
    cp 1
    jr z, .enc_step
    call MapIsDark
    jp nc, MainLoop
.enc_step:
    ld a, (VarStepCount)
    inc a
    ld (VarStepCount), a
    cp 10
    jp c, MainLoop
    xor a
    ld (VarStepCount), a
    ; 7-Zone Regional FC DQ1 Encounter Tables (covering ALL 36 non-boss monsters!)
    call NextRand
    and 0x07
    ld e, a
    ld d, 0
    ld a, (VarCurrentMap)
    cp 1
    jr z, .enc_field
    cp 3
    ld hl, EncTblCave1
    jr z, .enc_pick
    cp 6
    ld hl, EncTblCave2
    jr z, .enc_pick
    ld hl, EncTblCharlock
    jr .enc_pick
.enc_field:
    ; 120x120 FC Alefgard regional quadrants (split at X=60, Y=60)
    ld a, (VarPlayerY)
    cp 60
    jr nc, .enc_south
    ld a, (VarPlayerX)
    cp 60
    ld hl, EncTblNW
    jr c, .enc_pick
    ld hl, EncTblNE
    jr .enc_pick
.enc_south:
    ld a, (VarPlayerX)
    cp 60
    ld hl, EncTblSW
    jr c, .enc_pick
    ld hl, EncTblSE
.enc_pick:
    add hl, de
    ld a, (hl)
    call CallBattle
    jp MainLoop

.blocked:
    pop af
    ld a, (VarBumpCooldown)
    or a
    jp nz, MainLoop
    ld a, 12
    ld (VarBumpCooldown), a
    ld a, 2
    call SoundPlaySfx
    jp MainLoop

EncTblNW:       db  0,  1,  3,  6,  9,  4, 12, 19 ; Slime..Skeleton
EncTblNE:       db  9,  4, 12,  5, 19, 10, 13, 22 ; Wizard..Wolf
EncTblSE:       db 22, 25, 20, 23, 28, 21, 31, 29 ; Wolf,Goldman..MagiChimera
EncTblSW:       db  2, 14, 32, 24, 30, 35, 11, 33 ; MetalSlime..Archmage/AxeKnight
EncTblCave1:    db  6,  9, 12, 15,  7, 17,  5, 19 ; Erdrick Cave
EncTblCave2:    db 12, 15,  7, 17, 10,  8, 16, 18 ; Swamp Cave
EncTblCharlock: db  2, 24, 30, 11, 36, 27, 34, 37 ; Charlock B1F (up to RedDragon!)

; -----------------------------------------------------------------------------
; Bank 0 Trampolines
; -----------------------------------------------------------------------------
CallBattle:
    push af
    ld a, 4
    ld (0x6800), a
    pop af
    call BattleEntry
    ld a, 1
    ld (0x6800), a
    ret

CallPasswordShow:
    ld a, 5
    ld (0x6800), a
    call PwShowKingPassword
    ld a, 1
    ld (0x6800), a
    ret

CallPasswordLoad:
    ld a, 5
    ld (0x6800), a
    call PwLoadScreen
    push af
    ld a, 1
    ld (0x6800), a
    pop af
    ret

; -----------------------------------------------------------------------------
; RecalcHeroStats
; -----------------------------------------------------------------------------
RecalcHeroStats:
    ld a, (VarLv)
    add a, a
    add a, 2
    ld b, a
    ld a, (VarWpnId)
    ld e, a
    ld d, 0
    ld hl, Dq1WpnAtkTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld (VarStr), a

    ld a, (VarLv)
    add a, 2
    ld b, a
    ld a, (VarArmId)
    ld e, a
    ld d, 0
    ld hl, Dq1ArmDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld b, a
    ld a, (VarShdId)
    ld e, a
    ld hl, Dq1ShdDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld (VarDef), a
    ret

Dq1WpnAtkTbl: db 0, 2, 4, 10, 15, 20, 28, 40
Dq1ArmDefTbl: db 0, 2, 4, 10, 16, 24, 24, 28
Dq1ShdDefTbl: db 0, 4, 10, 20

; -----------------------------------------------------------------------------
; CheckMapWarp: 7 bytes/entry (SrcMap, SrcX, SrcY, DstMap, DstX, DstY, DstDir)
;   Full 12-Map Alefgard Network!
; -----------------------------------------------------------------------------
CheckMapWarp:
    ; Perimeter exit from Map 12 (ラダトーム城 1F 30x30) -> Alefgard (43, 44)!
    ld a, (VarCurrentMap)
    cp 12
    jr nz, .chk_wtbl
    ld a, (VarPlayerX)
    or a
    jr z, .exit_t1f
    cp 31
    jr z, .exit_t1f
    ld a, (VarPlayerY)
    or a
    jr z, .exit_t1f
    cp 31
    jr nz, .chk_wtbl
.exit_t1f:
    ld a, 1
    ld b, 43
    ld c, 44
    ld d, 1
    jr .do_warp
.chk_wtbl:
    ld hl, WarpTable
.w_lp:
    ld a, (hl)
    cp 0xFF
    jr z, .w_none
    ld b, a
    ld a, (VarCurrentMap)
    cp b
    jr nz, .w_sk7
    inc hl
    ld b, (hl)
    ld a, (VarPlayerX)
    cp b
    jr nz, .w_sk6
    inc hl
    ld b, (hl)
    ld a, (VarPlayerY)
    cp b
    jr nz, .w_sk5
    inc hl
    ld a, (hl)
    inc hl
    ld b, (hl)
    inc hl
    ld c, (hl)
    inc hl
    ld d, (hl)
.do_warp:
    push de
    push bc
    call MapLoadById
    pop bc
    pop de
    ld a, b
    ld (VarPlayerX), a
    ld a, c
    ld (VarPlayerY), a
    ld a, d
    ld (VarFacingDir), a
    xor a
    ld (VarStepCount), a
    ld a, 3
    call SoundPlaySfx
    call HeroUpdateSprite
    call SoundPlayMapBgm
    call UiUpdateAreaHeader
    call UiUpdateFooterRow
    call MapDrawViewportFull
    call UiClearMsgBoth
    ld a, 1
    ret
.w_sk7:
    ld de, 7
    add hl, de
    jr .w_lp
.w_sk6:
    ld de, 6
    add hl, de
    jr .w_lp
.w_sk5:
    ld de, 5
    add hl, de
    jr .w_lp
.w_none:
    xor a
    ret

WarpTable:
    ; Exact 120x120 FC Alefgard Coordinates + Authentic 3-Floor Tantegel Castle!
    ; Map 0 (ラダトーム城 2F) <-> Map 12 (1F) <-> Map 13 (B1) & Map 1 (43, 43)
    db  0, 19, 19,  12,  9,  8,  3
    db 12,  8,  8,   0, 18, 19,  2
    db 12, 30, 30,  13, 12, 15,  3
    db 13, 11, 15,  12, 29, 30,  2
    db  1, 43, 43,  12, 12, 29,  0
    ; Map 2 (ラダトームの町) <-> Map 1 (48, 41)
    db  1, 48, 41,   2, 15, 22,  0
    db  2, 15, 23,   1, 48, 42,  1
    db  2, 16, 23,   1, 48, 42,  1
    ; Map 3 (ロトの洞窟 / 岩山の洞窟) <-> Map 1 (28, 12) & (29, 57)
    db  1, 28, 12,   3, 15, 25,  0
    db  1, 29, 57,   3, 15, 25,  0
    db  3, 15, 26,   1, 28, 13,  1
    ; Map 4 (ガライの町) <-> Map 1 (2, 2)
    db  1,  2,  2,   4, 15, 21,  0
    db  4, 15, 22,   1,  2,  3,  1
    db  4, 16, 22,   1,  2,  3,  1
    ; Map 5 (マイラの村) <-> Map 1 (104, 10)
    db  1,104, 10,   5, 15, 21,  0
    db  5, 15, 22,   1,104, 11,  1
    db  5, 16, 22,   1,104, 11,  1
    ; Map 6 (沼地の洞窟) <-> Map 1 (104, 44) & (104, 49)
    db  1,104, 44,   6, 15, 25,  0
    db  1,104, 49,   6, 15, 25,  0
    db  6, 15, 26,   1,104, 45,  1
    ; Map 7 (リムルダールの町) <-> Map 1 (102, 72)
    db  1,102, 72,   7, 15, 22,  0
    db  7, 15, 23,   1,102, 73,  1
    db  7, 16, 23,   1,102, 73,  1
    ; Map 8 (メルキドの町) <-> Map 1 (73, 102)
    db  1, 73,102,   8, 15, 22,  0
    db  8, 15, 23,   1, 73,103,  1
    db  8, 16, 23,   1, 73,103,  1
    ; Map 9 (ドムドーラ廃墟) <-> Map 1 (25, 89)
    db  1, 25, 89,   9, 15, 21,  0
    db  9, 15, 22,   1, 25, 90,  1
    db  9, 16, 22,   1, 25, 90,  1
    ; Map 10 (竜王の城 B1F) <-> Map 1 (48, 48) <-> Map 11 (玉座)
    db  1, 48, 48,  10, 15, 25,  0
    db 10, 15, 26,   1, 48, 49,  1
    db 10, 15,  8,  11, 15, 24,  0
    db 11, 15, 25,  10, 15,  9,  1
    db 0xFF

; -----------------------------------------------------------------------------
; GetFrontCoords, Input & 2-Layer Hero Sprites
; -----------------------------------------------------------------------------
GetFrontCoords:
    ld a, (VarPlayerX)
    ld b, a
    ld a, (VarPlayerY)
    ld c, a
    ld a, (VarFacingDir)
    or a
    jr z, .up
    dec a
    jr z, .dn
    dec a
    jr z, .lf
    inc b
    ret
.up:
    dec c
    ret
.dn:
    inc c
    ret
.lf:
    dec b
    ret

ReadInputRow8:
    in a, (0xAA)
    and 0xF0
    or 8
    out (0xAA), a
    in a, (0xA9)
    cpl
    ret

ReadInputRow6:
    in a, (0xAA)
    and 0xF0
    or 6
    out (0xAA), a
    in a, (0xA9)
    cpl
    ret

HeroInitSprites:
    ld a, 2
    ld (0x7000), a
    xor a
    ld hl, 0x7800
    ld de, HeroPatData
    ld bc, 1024
    call VdpWriteBytes

    xor a
    ld hl, 0x7600
    ld de, InitialSAT
    ld bc, 12
    call VdpWriteBytes
    jp HeroUpdateSprite

HeroToggleFrame:
    ld a, (VarHeroFrame)
    xor 1
    ld (VarHeroFrame), a

HeroUpdateSprite:
    ld a, (VarFacingDir)
    add a, a
    ld b, a
    ld a, (VarHeroFrame)
    and 1
    or b
    ld b, a
    ld a, (VarCarryPrincess)
    or a
    jr z, .no_carry
    ld a, b
    add a, 8
    ld b, a
.no_carry:
    ld l, b
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, HeroColData
    add hl, de
    ex de, hl

    push bc
    ld a, 2
    ld (0x7000), a
    xor a
    ld hl, 0x7400
    ld bc, 32
    call VdpWriteBytes
    pop bc

    ld a, b
    add a, a
    add a, a
    add a, a
    push af
    xor a
    ld hl, 0x7602
    call VdpSetWriteAddr
    pop af
    out (VDP_DATA), a
    add a, 4
    push af
    xor a
    ld hl, 0x7606
    call VdpSetWriteAddr
    pop af
    out (VDP_DATA), a
    ret

InitialSAT:
    db 69, 81, 0, 0
    db 69, 81, 4, 0
    db 0xD8, 0, 0, 0

; -----------------------------------------------------------------------------
; Bank 0 Modules
; -----------------------------------------------------------------------------
    INCLUDE "src/vdp.asm"
    INCLUDE "src/dq1_ui.asm"
    INCLUDE "src/dq1_map.asm"
    INCLUDE "src/sound.asm"

    ASSERT $ <= 0x6000, "Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

; =============================================================================
; BANK 1 (0x6000 - 0x7FFF)
; =============================================================================
    ORG 0x6000
    INCLUDE "src/dq1_menu.asm"
    ASSERT $ <= 0x8000, "Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

; =============================================================================
; BANK 2 (0x8000 - 0x9FFF)
; =============================================================================
    ORG 0x8000
    INCLUDE "assets/dq1_palette.inc"
FontData:       INCBIN "assets/dq1_font8x8.bin"
TileData:       INCBIN "assets/dq1_tiles10x10.bin"
HeroPatData:    INCBIN "assets/dq1_hero_pat.bin"
HeroColData:    INCBIN "assets/dq1_hero_col.bin"
    INCLUDE "assets/dq1_strings.inc"
    ASSERT $ <= 0xA000, "Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

; =============================================================================
; BANK 3 (0xA000 - 0xBFFF): Maps P1 (6 maps) + 14 Monster 16B LUTs
; =============================================================================
    ORG 0xA000
MapsP1Data:     INCBIN "assets/dq1_maps_p1.bin"
    INCLUDE "assets/dq1_mon_luts.inc"
    ASSERT $ <= 0xC000, "Bank 3 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 4 (0x6000 - 0x7FFF): Battle Engine (14 Monsters, Bosses, Ending)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0x6000
    INCLUDE "src/dq1_battle.asm"
    ASSERT $ <= 0x8000, "Bank 4 overflow!"
    ds 0x8000 - $, 0xFF

; =============================================================================
; BANK 5 (0x6000 - 0x7FFF): FC/MSX Compatible Fukkatsu no Jumon
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0x6000
    INCLUDE "src/dq1_password.asm"
    ASSERT $ <= 0x8000, "Bank 5 overflow!"
    ds 0x8000 - $, 0xFF

; =============================================================================
; BANK 6 (0xA000 - 0xBFFF): Field Battle BG Part 1 (8,192B)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
BgFieldPart1:   INCBIN "assets/dq1_bg_field.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 6 overflow!"

; =============================================================================
; BANK 7 (0xA000 - 0xBFFF): Field BG Part 2 + Slime Base + Drakee Base
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
BgFieldPart2:   INCBIN "assets/dq1_bg_field.bin", 8192, 3648
MonSlimeBase:   INCBIN "assets/dq1_mon_slime.bin"
MonDrakeeBase:  INCBIN "assets/dq1_mon_drakee.bin"
    ASSERT $ <= 0xC000, "Bank 7 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 8 (0xA000 - 0xBFFF): Cave Battle BG Part 1 (8,192B)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
BgCavePart1:    INCBIN "assets/dq1_bg_cave.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 8 overflow!"

; =============================================================================
; BANK 9 (0xA000 - 0xBFFF): Cave BG Part 2 + Skeleton Base + Golem Base
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
BgCavePart2:    INCBIN "assets/dq1_bg_cave.bin", 8192, 3648
MonSkelBase:    INCBIN "assets/dq1_mon_skel.bin"
MonGolemBase:   INCBIN "assets/dq1_mon_golem.bin"
    ASSERT $ <= 0xC000, "Bank 9 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 10 (0xA000 - 0xBFFF): Alefgard 64x64 (4,096B) + Dragon + Boss (8,192B!)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
Overworld64:    INCBIN "assets/dq1_overworld64.bin"
MonDragonBase:  INCBIN "assets/dq1_mon_dragon.bin"
MonBossBase:    INCBIN "assets/dq1_mon_boss.bin"
    ASSERT $ <= 0xC000, "Bank 10 overflow!"

; =============================================================================
; BANK 11 (0xA000 - 0xBFFF): Maps P2 (5 maps: 7,8,9,10,11 = 5,120B)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
MapsP2Data:     INCBIN "assets/dq1_maps_p2.bin"
    ASSERT $ <= 0xC000, "Bank 11 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 12 (0xA000 - 0xBFFF): 10x10 Refined JP Font (4,500B) + 256B Map Table
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
Font10Data:     INCBIN "assets/dq1_font10x10.bin"
    INCLUDE "assets/dq1_font10_map.inc"
    ASSERT $ <= 0xC000, "Bank 12 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 13 (0xA000 - 0xBFFF): 4 Monster Shapes (Ghost, Scorpion, Meda, Droll)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
MonGhostBase:    INCBIN "assets/dq1_mon_ghost.bin"
MonScorpionBase: INCBIN "assets/dq1_mon_scorpion.bin"
MonMedaBase:     INCBIN "assets/dq1_mon_meda.bin"
MonDrollBase:    INCBIN "assets/dq1_mon_droll.bin"
    ASSERT $ <= 0xC000, "Bank 13 overflow!"

; =============================================================================
; BANK 14 (0xA000 - 0xBFFF): 4 Monster Shapes (Wolf, Chimera, Knight, Wizard)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
MonWolfBase:     INCBIN "assets/dq1_mon_wolf.bin"
MonChimeraBase:  INCBIN "assets/dq1_mon_chimera.bin"
MonKnightBase:   INCBIN "assets/dq1_mon_knight.bin"
MonWizardBase:   INCBIN "assets/dq1_mon_wizard.bin"
    ASSERT $ <= 0xC000, "Bank 14 overflow!"

; =============================================================================
; BANK 15 (0xA000 - 0xBFFF): True Dragonlord (2KB) + PSG 3ch 8-Song BGM Data
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
MonTrueDLBase:   INCBIN "assets/dq1_mon_truedl.bin"
    INCLUDE "assets/dq1_bgm_data.inc"
    ASSERT $ <= 0xC000, "Bank 15 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 16 (0xA000 - 0xBFFF): Real FC 120x120 Alefgard Rows 0..67 (8,160B)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
Alefgard120_P1:  INCBIN "assets/dq1_alefgard120.bin", 0, 8160
    ASSERT $ <= 0xC000, "Bank 16 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 17 (0xA000 - 0xBFFF): Real FC 120x120 Alefgard Rows 68..119 (6,240B)
; =============================================================================
    OUTPUT "build/dq1_msx2_proto.rom", a
    ORG 0xA000
Alefgard120_P2:  INCBIN "assets/dq1_alefgard120.bin", 8160, 6240
    ASSERT $ <= 0xC000, "Bank 17 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; RAM Work Area (0xC000+)
; =============================================================================
VarDisplayPage   equ 0xC000
VarPlayerX       equ 0xC001
VarPlayerY       equ 0xC002
VarHeroFrame     equ 0xC003
VarFacingDir     equ 0xC004
VarCarryPrincess equ 0xC005
VarPrevSpace     equ 0xC006
VarFontColor     equ 0xC007
VarFontBaseY     equ 0xC008  ; 2B
VarFontXByte     equ 0xC00A
VarCurTextColor  equ 0xC00B
VarTileXByte     equ 0xC00C
VarMapRowY       equ 0xC00D
VarMapColX       equ 0xC00E
VarMoveDir       equ 0xC00F
VarTmpX          equ 0xC010
VarTmpY          equ 0xC011
VarTmpOff        equ 0xC012
VarTmpDX         equ 0xC013
VarTmpDY         equ 0xC014
VarTmpBaseY      equ 0xC015  ; 2B
VarScreenDY      equ 0xC017
VarBgmPos        equ 0xC018
VarBgmTick       equ 0xC019
VarSfxType       equ 0xC01A
VarSfxTick       equ 0xC01B
VarBumpCooldown  equ 0xC01C
VarMsgSpeed      equ 0xC01D
RamVdpCmd        equ 0xC01E  ; 12 bytes

VarLv            equ 0xC02A
VarHp            equ 0xC02B  ; 2B
VarMaxHp         equ 0xC02D  ; 2B
VarMp            equ 0xC02F  ; 2B
VarMaxMp         equ 0xC031  ; 2B
VarExp           equ 0xC033  ; 2B
VarGold          equ 0xC035  ; 2B
VarKeys          equ 0xC037
VarHerbs         equ 0xC038
VarTorches       equ 0xC039
VarTorchSteps    equ 0xC03A
VarRngSeed       equ 0xC03B
VarMenuCursor    equ 0xC03C
VarFmtNZ         equ 0xC03D
VarCurrentMap    equ 0xC03E
VarCheatMode     equ 0xC03F
VarCheatNoDark   equ 0xC040
VarPrevRow6      equ 0xC041
VarPrevF4        equ 0xC042
VarNpcTick       equ 0xC043
VarNpcMoved      equ 0xC044
VarStr           equ 0xC045
VarDef           equ 0xC046
VarWpnId         equ 0xC047
VarArmId         equ 0xC048
VarShdId         equ 0xC049
VarNoEnc         equ 0xC04A
VarStepCount     equ 0xC04B
VarPrevF5        equ 0xC04C
VarHasLastPw     equ 0xC04D
VarPrevFontRow   equ 0xC04E
VarFontShadow    equ 0xC04F

BufHpStr         equ 0xC050  ; 8B
BufMpStr         equ 0xC058  ; 8B
Buf2Str          equ 0xC060  ; 4B
Buf6Str          equ 0xC064  ; 8B
BufPosStr        equ 0xC06C  ; 10B
VarMapSize       equ 0xC076
VarStoryFlags    equ 0xC077  ; b0=Dragon, b1=Golem, b2=RainbowBridge, b3=AxeKnight
VarToherosSteps  equ 0xC078
VarHasRainbowDrop equ 0xC079
VarTmpShopTbl    equ 0xC07A  ; 2B
VarFont10Src     equ 0xC07C  ; 2B
VarPrev10Hi      equ 0xC07E
VarPrev10Lo      equ 0xC07F
VarFontShadowLo  equ 0xC0A2
VarPwLen         equ 0xC0A3
VarPwCursor      equ 0xC0A4

; Battle & Password Buffers (RamActiveLut 16-byte aligned at 0xC080!)
RamActiveLut     equ 0xC080  ; 16B
VarEnemyId       equ 0xC090
VarEnemyHp       equ 0xC091
VarEnemyAtk      equ 0xC092
VarEnemyDef      equ 0xC093
VarEnemyExp      equ 0xC094
VarEnemyGold     equ 0xC095
VarBattleBgId    equ 0xC096
VarMonBank       equ 0xC097
VarMonPtr        equ 0xC098  ; 2B
VarCurAssetBank  equ 0xC09A
VarCurAssetPtr   equ 0xC09B  ; 2B
VarBatCursor     equ 0xC09D
VarSubCursor     equ 0xC09E
VarLastDmg       equ 0xC09F
VarEnemyAsleep   equ 0xC0A0
VarShopCursor    equ 0xC0A1

RamPwBytes       equ 0xC0B0  ; 15B
RamPwCodes       equ 0xC0C0  ; 20B
RamPwTmp         equ 0xC0D4  ; 20B
RamPwDispStr     equ 0xC0E8  ; 24B

RamNpcList       equ 0xC100  ; 16 NPCs x 8B = 128B
; Phase 5 Battle AI & PSG 3ch Sequencer State (0xC180..0xC19F)
VarEnemyMaxHp    equ 0xC180
VarEnemySpellAi  equ 0xC181
VarBgmId         equ 0xC182
VarBgmMuted      equ 0xC183
VarBgmCurVolA    equ 0xC184
VarBgmCurVolB    equ 0xC185
VarBgmTempo      equ 0xC186  ; 11B contiguous song header mirror!
VarBgmLenMask    equ 0xC187
VarBgmVolA       equ 0xC188
VarBgmVolB       equ 0xC189
VarBgmVolC       equ 0xC18A
VarBgmPtrA       equ 0xC18B  ; 2B
VarBgmPtrB       equ 0xC18D  ; 2B
VarBgmPtrC       equ 0xC18F  ; 2B

RamMapData       equ 0xC200  ; Up to 64x64 = 4,096B (0xC200..0xD1FF)
