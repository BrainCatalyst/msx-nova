; =============================================================================
; main.asm - SHARD OF THE ECLIPSE (Chapters 1 & 2 Playable - 256KB ASCII8)
;   Target: MSX2 (V9938, 128KB VRAM, C-BIOS compatible)
;   Banks (8KB each, padded to 256KB = 32 banks):
;     0: Core Engine, VDP, UI, Map, Sound (0x4000-0x5FFF)
;     1: Menus, Shops, Inn & Battle for 12 Enemies (0x6000-0x7FFF)
;     2: Palette, Font, 18 Icons, 21 Tiles, 3-Layer Hero Sprites (0x8000-0x9FFF)
;     3: Battle BG PLAINS Part 1 (8192B)
;     4: Battle BG PLAINS Part 2 (3648B) + SLIME (2048B) + DIRE WOLF (2048B)
;     5: Battle BG DUNGEON Part 1 (8192B)
;     6: Battle BG DUNGEON Part 2 (3648B) + SKELETON (3200B)
;     7: BOG LURKER (3200B) + STONE WARDEN (4608B)
;     8: Chapter 1 Maps x5 (Maps 0..4, 5120B)
;     9: Battle BG CAVERN Part 1 (8192B)
;    10: Battle BG CAVERN Part 2 (3648B) + CAVE BAT (2048B) + WISP (2048B)
;    11: Battle BG TOWER Part 1 (8192B)
;    12: Battle BG TOWER Part 2 (3648B) + IRON GOLEM (3200B)
;    13: DARK KNIGHT (3200B) + CINDER WYRM (4608B)
;    14: MIRAGE WITCH (4608B)
;    15: CRYPT LORD (4608B)
;    16: Chapter 2 Maps x6 (Maps 5..10, 6144B)
; =============================================================================

    OUTPUT "build/shard_of_the_eclipse.rom"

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

    ; Initial player state (SOLIS SANCTUM at 15, 17)
    ld a, 15
    ld (VarPlayerX), a
    ld a, 17
    ld (VarPlayerY), a
    xor a
    ld (VarFacingDir), a
    ld a, 1
    ld (VarLv), a
    ld hl, 24
    ld (VarHp), hl
    ld (VarMaxHp), hl
    ld hl, 6
    ld (VarMp), hl
    ld (VarMaxMp), hl
    call RecalcStats
    ld hl, 0
    ld (VarExp), hl
    ld hl, 60
    ld (VarGold), hl
    ld a, 2
    ld (VarPotions), a
    ld a, 1
    ld (VarAntidotes), a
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

    call UiUploadFontAndIcons
    call MapUploadTiles
    call ShowTitleScreen
    ld a, (VarCheatMode)
    or a
    call nz, ApplyCheatInit

    call UiDrawFramesBoth
    call UiDrawStatusAll
    call UiUpdateAreaHeader
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    call MapDrawViewportFull

    ld a, (VarCheatMode)
    or a
    ld hl, MsgWelcome
    jr z, .show_w
    ld hl, MsgCheatStart
.show_w:
    call UiShowMessage4

    call HeroInitSprites
    call VdpDisplayOn

; -----------------------------------------------------------------------------
; Main Loop
; -----------------------------------------------------------------------------
MainLoop:
    call WaitVSync
    call SoundUpdate

    ld a, (VarRngSeed)
    inc a
    ld (VarRngSeed), a

    ld a, (VarBumpCooldown)
    or a
    jr z, .no_cd
    dec a
    ld (VarBumpCooldown), a
.no_cd:

    ld a, (VarCheatMode)
    or a
    call nz, HandleCheatHotkeys

    call ReadInputRow8

    bit 0, a
    jr z, .no_space
    ld b, a
    ld a, (VarPrevSpace)
    or a
    ld a, b
    jr nz, .after_space
    ld a, 1
    ld (VarPrevSpace), a
    call OpenFieldMenu
    jp MainLoop
.no_space:
    push af
    xor a
    ld (VarPrevSpace), a
    pop af
.after_space:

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

    ; Torch step decay (redraw viewport if darkness returns!)
    ld a, (VarTorchSteps)
    or a
    jr z, .no_tdec
    dec a
    ld (VarTorchSteps), a
    jr nz, .no_tdec
    call UiUpdateStateText
    call MapDrawViewportFull
.no_tdec:
    call UiUpdateFooterRow

    ; Poison tick (-2 HP every 4 steps)
    ld a, (VarPoisoned)
    or a
    jr z, .after_ptick
    ld a, (VarPoisonTick)
    inc a
    and 0x03
    ld (VarPoisonTick), a
    jr nz, .after_ptick
    ld hl, (VarHp)
    ld de, 3
    or a
    sbc hl, de
    jr c, .after_ptick
    ld hl, (VarHp)
    dec hl
    dec hl
    ld (VarHp), hl
    call UiUpdateHpMp
.after_ptick:

    pop de
    ld a, d
    cp 2
    jr nz, .chk_enc
    ld a, (VarPoisoned)
    or a
    jr nz, .chk_enc
    ld a, 1
    ld (VarPoisoned), a
    ld a, 4
    call SoundPlaySfx
    call UiUpdateStateText
    ld hl, MsgPoison
    call UiShowMessage4

.chk_enc:
    ld a, (VarNoEnc)
    or a
    jp nz, MainLoop
    ld a, (VarCurrentMap)
    or a
    jp z, MainLoop
    cp 2
    jp z, MainLoop

    ld a, (VarStepCount)
    inc a
    ld (VarStepCount), a
    cp 14
    jp c, MainLoop
    xor a
    ld (VarStepCount), a
    call NextRand
    and 1
    ld b, a                 ; B = 0 or 1
    ld a, (VarCurrentMap)
    cp 1
    jr z, .enc_overworld
    cp 5
    jr c, .enc_keep         ; Maps 3,4 -> 2,3
    cp 7
    jr c, .enc_mine         ; Maps 5,6 -> 5,6
    cp 9
    jr c, .enc_tower        ; Maps 7,8 -> 8,9
    cp 11
    jr nc, .enc_citadel     ; Maps 11,12,13 -> 12,13
    ; Maps 9,10 (Ancient Crypt) -> 2 (Skeleton) or 9 (Dark Knight)
    ld a, b
    or a
    ld a, 2
    jr z, .do_enc
    ld a, 9
    jr .do_enc
.enc_citadel:
    ld a, b
    add a, 12               ; 12=SHADOW FIEND, 13=VOID WYVERN
    jr .do_enc
.enc_overworld:
    ld a, (VarPlayerY)
    cp 6
    jr c, .enc_north
    ld a, b                 ; South Vale: 0=SLIME, 1=DIRE WOLF
    jr .do_enc
.enc_north:
    ld a, b
    or a
    ld a, 5                 ; North Highlands: 5=CAVE BAT or 8=WISP
    jr z, .do_enc
    ld a, 8
    jr .do_enc
.enc_keep:
    ld a, b
    add a, 2
    jr .do_enc
.enc_mine:
    ld a, b
    add a, 5
    jr .do_enc
.enc_tower:
    ld a, b
    add a, 8
.do_enc:
    call StartBattle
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

; -----------------------------------------------------------------------------
; CheckMapWarp: 6 bytes/entry (SrcMap, SrcX, SrcY, DstMap, DstX, DstY)
; -----------------------------------------------------------------------------
CheckMapWarp:
    ld hl, WarpTable
.w_lp:
    ld a, (hl)
    cp 0xFF
    jr z, .w_none
    ld b, a
    ld a, (VarCurrentMap)
    cp b
    jr nz, .w_next
    inc hl
    ld b, (hl)
    ld a, (VarPlayerX)
    cp b
    jr nz, .w_skip5
    inc hl
    ld b, (hl)
    ld a, (VarPlayerY)
    cp b
    jr nz, .w_skip4
    inc hl
    ld a, (hl)
    inc hl
    ld b, (hl)
    inc hl
    ld c, (hl)
    push bc
    call MapLoadById
    pop bc
    ld a, b
    ld (VarPlayerX), a
    ld a, c
    ld (VarPlayerY), a
    xor a
    ld (VarStepCount), a
    ld a, 3
    call SoundPlaySfx
    call UiUpdateAreaHeader
    call UiUpdateFooterRow
    call MapDrawViewportFull
    call UiClearMsgBoth
    ld a, 1
    ret
.w_next:
    ld de, 6
    add hl, de
    jr .w_lp
.w_skip5:
    ld de, 5
    add hl, de
    jr .w_lp
.w_skip4:
    ld de, 4
    add hl, de
    jr .w_lp
.w_none:
    xor a
    ret

WarpTable:
    ; Chapter 1 Warps
    db 0, 15, 21,  1,  8, 10
    db 0, 16, 21,  1,  8, 10
    db 1,  8,  9,  0, 15, 20
    db 1,  8, 19,  2, 15, 20
    db 1, 23, 19,  3, 15, 27
    db 2, 15, 21,  1,  8, 20
    db 2, 16, 21,  1,  8, 20
    db 3, 15, 28,  1, 23, 20
    db 3, 22,  8,  4, 22,  9
    db 4, 22,  8,  3, 22,  9
    ; Chapter 2 Warps: Ashen Mine (5,6), Mist Tower (7,8), Ancient Crypt (9,10)
    db 1,  6,  3,  5, 15, 27
    db 5, 15, 28,  1,  6,  4
    db 5, 23, 12,  6, 23, 13
    db 6, 23, 12,  5, 23, 13
    db 1, 25,  3,  7, 15, 26
    db 7, 15, 27,  1, 25,  4
    db 7, 20, 11,  8, 20, 12
    db 8, 20, 11,  7, 20, 12
    db 1,  5, 27,  9, 15, 26
    db 9, 15, 27,  1,  5, 26
    db 9, 15,  7, 10, 15, 24
    db 10, 15, 25,  9, 15,  8
    ; Chapter 3/4 Warps: Sanctum <-> Dark Citadel B1F <-> B2F <-> Throne
    db 0, 15, 14, 11, 15, 26
    db 11, 15, 27, 0, 15, 15
    db 11, 15,  8, 12, 15, 25
    db 12, 15, 26, 11, 15,  9
    db 12, 15,  8, 13, 15, 25
    db 13, 15, 26, 12, 15,  9
    db 0xFF

; -----------------------------------------------------------------------------
; GetFrontCoords / TryUnlockFrontDoor
; -----------------------------------------------------------------------------
GetFrontCoords:
    ld a, (VarPlayerX)
    ld b, a
    ld a, (VarPlayerY)
    ld c, a
    ld a, (VarFacingDir)
    or a
    jr z, .fc_up
    dec a
    jr z, .fc_down
    dec a
    jr z, .fc_left
    inc b
    ret
.fc_up:
    dec c
    ret
.fc_down:
    inc c
    ret
.fc_left:
    dec b
    ret

TryUnlockFrontDoor:
    call GetFrontCoords
    push bc
    call MapGetTileAt
    pop bc
    cp 0xC7
    jr nz, .fail
    ld a, (VarKeys)
    or a
    jr z, .fail
    dec a
    ld (VarKeys), a
    ld a, 0x05
    call MapSetTileAt
    ld a, (VarCurrentMap)
    cp 3
    jr z, .d_m3
    cp 4
    jr z, .d_m4
    cp 6
    jr z, .d_m6
    ; Map 11 (Dark Citadel B1F)
    ld a, (VarFlags3)
    or 0x08
    ld (VarFlags3), a
    jr .d_ok
.d_m6:
    ld a, (VarFlags2)
    or 0x02
    ld (VarFlags2), a
    jr .d_ok
.d_m3:
    ld a, (VarFlags)
    or 0x10
    ld (VarFlags), a
    jr .d_ok
.d_m4:
    ld a, (VarFlags)
    or 0x20
    ld (VarFlags), a
.d_ok:
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgDoorUnlocked
    call UiShowMessage4
    ld a, 1
    ret
.fail:
    xor a
    ret

; -----------------------------------------------------------------------------
; HandleInspect: Map-aware interactions (Ch1 & Ch2)
; -----------------------------------------------------------------------------
HandleInspect:
    call GetFrontCoords
    push bc
    call MapGetTileAt
    pop bc
    ld d, a
    and 0xC0
    cp 0xC0
    jp nz, .nothing
    ld a, d
    and 0x3F
    cp 11
    jp z, .ev_brazier
    cp 16
    jp z, .ev_altar
    cp 15
    jp z, .ev_counter
    cp 8
    jp z, .ev_chest
    cp 7
    jp z, .ev_door
    cp 19
    jp z, .ev_boss
    cp 9
    jp z, .ev_monolith
.nothing:
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgNothing
    jp UiShowMessage4

.ev_brazier:
    push bc
    xor a
    ld (VarPoisoned), a
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    ld a, 5
    call SoundPlaySfx
    call UiUpdateHpMp
    call UiUpdateStateText
    pop bc
    ; Ancient Crypt B1F (Map 9) West (X=8) -> North (X=15) Brazier Puzzle
    ld a, (VarCurrentMap)
    cp 9
    jr nz, .br_norm
    ld a, (VarFlags2)
    bit 5, a
    jr nz, .br_norm
    ld a, b
    cp 8
    jr z, .br_west
    ; North brazier
    ld a, (VarCryptPuzzle)
    cp 1
    jr nz, .br_wrong
    ld a, (VarFlags2)
    or 0x20
    ld (VarFlags2), a
    ld b, 15
    ld c, 11
    ld a, 0x05
    call MapSetTileAt
    call MapDrawViewportFull
    ld hl, MsgCryptSealOpen
    jp UiShowMessage4
.br_west:
    ld a, 1
    ld (VarCryptPuzzle), a
    ld hl, MsgCryptWestLit
    jp UiShowMessage4
.br_wrong:
    xor a
    ld (VarCryptPuzzle), a
    ld hl, MsgCryptWrong
    jp UiShowMessage4
.br_norm:
    ld hl, MsgBrazier
    jp UiShowMessage4

.ev_altar:
    ld a, (VarShards)
    cp 7
    jr nz, .al_not3
    ld a, (VarFlags3)
    bit 0, a
    jr nz, .al_already
    or 0x01
    ld (VarFlags3), a
    ld b, 15
    ld c, 14
    ld a, 0x0C
    call MapSetTileAt
    call MapDrawViewportFull
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgAltarOpenCitadel
    jp UiShowMessage4
.al_already:
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgAltarAll3
    jp UiShowMessage4
.al_not3:
    ld a, 3
    call SoundPlaySfx
    bit 0, a
    ld hl, MsgAltarBefore
    jr z, .al_sh
    ld hl, MsgAltarAfter
.al_sh:
    jp UiShowMessage4

.ev_counter:
    ld a, b
    cp 12
    jp z, OpenInnMenu
    cp 19
    jp z, OpenItemShopMenu
    jp OpenArmoryMenu

.ev_chest:
    push bc
    ld a, 0x11
    call MapSetTileAt
    call MapDrawViewportFull
    pop bc
    ld a, 5
    call SoundPlaySfx

    ld a, (VarCurrentMap)
    cp 2
    jp z, .ch_linden
    cp 3
    jp z, .ch_b1f
    cp 4
    jp z, .ch_b2f
    cp 5
    jp z, .ch_mine
    cp 7
    jp z, .ch_tower
    cp 11
    jr z, .ch_citadel_b1
    cp 12
    jr z, .ch_citadel_b2
    ; Map 10 (Ancient Crypt B2F): SUNBLADE + SUN ELIXIR (MaxHP +30)
    ld a, (VarFlags2)
    or 0x80
    ld (VarFlags2), a
    ld a, 3
    ld (VarWpnId), a
    ld hl, (VarMaxHp)
    ld de, 30
    add hl, de
    ld (VarMaxHp), hl
    ld (VarHp), hl
    call RecalcStats
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    ld hl, MsgChestSunblade
    jp UiShowMessage4

.ch_citadel_b1:
    ld a, b
    cp 15
    jr nc, .ch_cit_aegis
    ld a, (VarFlags3)
    or 0x02
    ld (VarFlags3), a
    ld a, 3
    ld (VarArmId), a
    call RecalcStats
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    ld hl, MsgChestSolisMail
    jp UiShowMessage4
.ch_cit_aegis:
    ld a, (VarFlags3)
    or 0x04
    ld (VarFlags3), a
    ld a, 3
    ld (VarShdId), a
    call RecalcStats
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    ld hl, MsgChestAegisShld
    jp UiShowMessage4

.ch_citadel_b2:
    ld a, (VarFlags3)
    or 0x10
    ld (VarFlags3), a
    ld a, (VarHiPotions)
    add a, 2
    cp 9
    jr c, .cb2_hp
    ld a, 9
.cb2_hp:
    ld (VarHiPotions), a
    ld a, (VarEthers)
    add a, 2
    cp 9
    jr c, .cb2_et
    ld a, 9
.cb2_et:
    ld (VarEthers), a
    call UiUpdateDynamicStats
    ld hl, MsgChestTower
    jp UiShowMessage4

.ch_b2f:
    ld a, (VarFlags)
    or 0x08
    ld (VarFlags), a
    ld hl, VarHiPotions
    inc (hl)
    ld hl, VarEthers
    inc (hl)
    call UiUpdateDynamicStats
    ld hl, MsgChestB2F
    jp UiShowMessage4

.ch_mine:
    ld a, (VarFlags2)
    or 0x01
    ld (VarFlags2), a
    ld a, (VarTorches)
    add a, 2
    cp 9
    jr c, .tm_ok
    ld a, 9
.tm_ok:
    ld (VarTorches), a
    ld hl, VarKeys
    inc (hl)
    call UiUpdateDynamicStats
    ld hl, MsgChestMine
    jp UiShowMessage4

.ch_tower:
    ld a, (VarFlags2)
    or 0x08
    ld (VarFlags2), a
    ld a, (VarEthers)
    add a, 2
    cp 9
    jr c, .tw_ok
    ld a, 9
.tw_ok:
    ld (VarEthers), a
    ld hl, VarHiPotions
    inc (hl)
    call UiUpdateDynamicStats
    ld hl, MsgChestTower
    jp UiShowMessage4

.ch_linden:
    ld a, (VarFlags)
    or 0x01
    ld (VarFlags), a
    ld hl, (VarGold)
    ld de, 40
    add hl, de
    ld (VarGold), hl
    call UiUpdateDynamicStats
    ld hl, MsgChestLinden
    jp UiShowMessage4

.ch_b1f:
    ld a, b
    cp 15
    jr nc, .ch_b1f_east
    ld a, (VarFlags)
    or 0x02
    ld (VarFlags), a
    ld hl, VarKeys
    inc (hl)
    call UiUpdateDynamicStats
    ld hl, MsgChestKey
    jp UiShowMessage4
.ch_b1f_east:
    ld a, (VarFlags)
    or 0x04
    ld (VarFlags), a
    ld a, (VarPotions)
    add a, 2
    cp 9
    jr c, .p_ok
    ld a, 9
.p_ok:
    ld (VarPotions), a
    call UiUpdateDynamicStats
    ld hl, MsgChestPotions
    jp UiShowMessage4

.ev_door:
    call TryUnlockFrontDoor
    or a
    ret nz
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgDoor
    jp UiShowMessage4

.ev_boss:
    ld a, (VarCurrentMap)
    cp 4
    ld a, 4
    jr z, .go_boss
    ld a, (VarCurrentMap)
    cp 6
    ld a, 7
    jr z, .go_boss
    ld a, (VarCurrentMap)
    cp 8
    ld a, 10
    jr z, .go_boss
    ld a, (VarCurrentMap)
    cp 13
    ld a, 14
    jr z, .go_boss
    ld a, 11
.go_boss:
    jp StartBattle

.ev_monolith:
    ld a, 3
    call SoundPlaySfx
    ld a, (VarCurrentMap)
    or a
    ld hl, MsgMonoSanctum
    jr z, .m_sh
    cp 2
    ld hl, MsgMonoLinden
    jr z, .m_sh
    cp 5
    ld hl, MsgMonoMine
    jr z, .m_sh
    cp 9
    ld hl, MsgMonoCrypt
    jr z, .m_sh
    ld hl, MsgMonoNorthClear
.m_sh:
    jp UiShowMessage4

; -----------------------------------------------------------------------------
; Input & 3-Layer Hero Sprites
; -----------------------------------------------------------------------------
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

ApplyCheatInit:
    ld a, 15
    ld (VarLv), a
    ld a, 3
    ld (VarWpnId), a
    ld (VarArmId), a
    ld (VarShdId), a
    ld a, 7
    ld (VarShards), a
    ld a, 1
    ld (VarFlags3), a
    ld (VarNoEnc), a
    xor a
    call MapLoadById
CheatFullRestore:
    ld hl, 300
    ld (VarMaxHp), hl
    ld (VarHp), hl
    ld hl, 120
    ld (VarMaxMp), hl
    ld (VarMp), hl
    call RecalcStats
    ld hl, 9999
    ld (VarGold), hl
    ld b, 6
    ld hl, VarPotions
.c_it:
    ld (hl), 9
    inc hl
    djnz .c_it
    xor a
    ld (VarPoisoned), a
    ld a, 255
    ld (VarTorchSteps), a
    ret

HandleCheatHotkeys:
    call ReadInputRow6
    and 0xE0
    ld b, a
    ld a, (VarPrevRow6)
    xor b
    and b
    ld c, a
    ld a, b
    ld (VarPrevRow6), a
    ld a, c
    or a
    ret z
    bit 5, a
    jr nz, .ch_warp
    bit 6, a
    jr nz, .ch_enc
    call CheatFullRestore
    call UiUpdateDynamicStats
    call UiUpdateEquipNames
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgCheatHeal
    jp UiShowMessage4
.ch_enc:
    ld a, (VarNoEnc)
    xor 1
    ld (VarNoEnc), a
    ld a, 3
    call SoundPlaySfx
    ld a, (VarNoEnc)
    or a
    ld hl, MsgCheatEncOn
    jr z, .ce_m
    ld hl, MsgCheatEncOff
.ce_m:
    jp UiShowMessage4
.ch_warp:
    ld a, (VarCheatWarp)
    inc a
    cp 8
    jr c, .cw_ok
    xor a
.cw_ok:
    ld (VarCheatWarp), a
    ld e, a
    add a, a
    add a, e
    ld e, a
    ld d, 0
    ld hl, CheatWarpTbl
    add hl, de
    ld a, (hl)
    inc hl
    ld b, (hl)
    inc hl
    ld c, (hl)
    push bc
    call MapLoadById
    pop bc
    ld a, b
    ld (VarPlayerX), a
    ld a, c
    ld (VarPlayerY), a
    ld a, 3
    call SoundPlaySfx
    call UiUpdateAreaHeader
    call UiUpdateFooterRow
    call MapDrawViewportFull
    ld hl, MsgCheatWarp
    jp UiShowMessage4

CheatWarpTbl:
    db  0, 15, 17
    db  1, 15, 15
    db  4, 15,  9
    db  6, 15,  9
    db  8, 15,  9
    db 10, 15, 12
    db 11, 15, 25
    db 13, 15,  9

HeroInitSprites:
    ld a, 2
    ld (0x7000), a
    xor a
    ld hl, 0x7800
    ld de, HeroPatData
    ld bc, 768
    call VdpWriteBytes

    xor a
    ld hl, 0x7600
    ld de, InitialSAT
    ld bc, 16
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

    ld l, b
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld de, HeroColData
    add hl, de
    ex de, hl

    push bc
    ld a, 2
    ld (0x7000), a
    xor a
    ld hl, 0x7400
    ld bc, 48
    call VdpWriteBytes
    pop bc

    ld a, b
    add a, a
    add a, b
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
    add a, 4
    push af
    xor a
    ld hl, 0x760A
    call VdpSetWriteAddr
    pop af
    out (VDP_DATA), a
    ret

InitialSAT:
    db 69, 76, 24, 0
    db 69, 76, 28, 0
    db 69, 76, 32, 0
    db 0xD8, 0, 0, 0

; -----------------------------------------------------------------------------
; Bank 0 Modules & Messages
; -----------------------------------------------------------------------------
    INCLUDE "src/vdp.asm"
    INCLUDE "src/ui.asm"
    INCLUDE "src/map.asm"
    INCLUDE "src/sound.asm"

    ASSERT $ <= 0x6000, "Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

; =============================================================================
; BANK 1 (0x6000 - 0x7FFF): Menus, Shops, Inn & Window-in-Window Battle
; =============================================================================
    ORG 0x6000
    INCLUDE "src/battle.asm"
    ASSERT $ <= 0x8000, "Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

; =============================================================================
; BANK 2 (0x8000 - 0x9FFF): Common Graphics & Field Messages (always mapped!)
; =============================================================================
    ORG 0x8000
    INCLUDE "assets/palette.inc"
FontData:       INCBIN "assets/font6x8.bin"
IconData:       INCBIN "assets/icons8x8.bin"
TileData:       INCBIN "assets/tiles12x12.bin"
HeroPatData:    INCBIN "assets/hero_pat.bin"
HeroColData:    INCBIN "assets/hero_col.bin"

MsgWelcome:
    dw .l1, .l2, .l3, 0
.l1: db "SHARD OF THE ECLIPSE - CH 1 & 2", 0
.l2: db "RECLAIM ALL 3 SUNSTONE SHARDS:", 0
.l3: db "DAWN, NOON, AND DUSK!", 0

MsgAltarBefore:
    dw .l1, .l2, 0, 0
.l1: db "ELDER: 'GEAR UP IN LINDEN TOWN,", 0
.l2: db "THEN CLAIM DAWN IN SUNKEN KEEP!'", 0

MsgAltarAfter:
    dw .l1, .l2, 0, 0
.l1: db "ELDER: 'CROSS THE NORTH BRIDGE TO", 0
.l2: db "ASHEN MINE & MIST TOWER FOR SHARDS!'", 0

MsgAltarOpenCitadel:
    dw .l1, .l2, .l3, 0
.l1: db "THE SUNSTONE SHINES AS ONE!!", 0
.l2: db "A STAIRCASE TO THE DARK CITADEL", 0
.l3: db "HAS OPENED IN THE SANCTUM FLOOR!", 0

MsgAltarAll3:
    dw .l1, .l2, 0, 0
.l1: db "ELDER: 'DESCEND THE SANCTUM STAIRS", 0
.l2: db "AND VANQUISH ECLIPSE LORD MALAKOR!'", 0

MsgMonoSanctum:
    dw .l1, .l2, 0, 0
.l1: db "SOUTH: VALE OF SOLIS & LINDEN TOWN.", 0
.l2: db "SW BEYOND TOWN: ANCIENT CRYPT.", 0

MsgMonoLinden:
    dw .l1, .l2, 0, 0
.l1: db "W:INN  N:ARMORY  E:ITEM SHOP", 0
.l2: db "KEEP EAST, CRYPT SW, MINE/TOWER N.", 0

MsgMonoNorthClear:
    dw .l1, .l2, 0, 0
.l1: db "WEST: ASHEN MINE (BRING TORCHES!)", 0
.l2: db "EAST: MIST TOWER (MAGIC FOES!)", 0

MsgMonoMine:
    dw .l1, .l2, 0, 0
.l1: db "PITCH DARKNESS SHROUDS THE MINE.", 0
.l2: db "USE A TORCH TO LIGHT THE FLOOR!", 0

MsgMonoCrypt:
    dw .l1, .l2, 0, 0
.l1: db "INSCRIPTION: 'LIGHT WEST FIRST,", 0
.l2: db "THEN NORTH TO BREAK THE SEAL.'", 0

MsgCryptWestLit:
    dw .l1, .l2, 0, 0
.l1: db "WEST BRAZIER FLARES GOLDEN!", 0
.l2: db "NOW INSPECT THE NORTH BRAZIER.", 0

MsgCryptWrong:
    dw .l1, .l2, 0, 0
.l1: db "THE SEAL REMAINS FASTENED.", 0
.l2: db "HINT: TOUCH WEST BRAZIER FIRST!", 0

MsgCryptSealOpen:
    dw .l1, .l2, 0, 0
.l1: db "A RUMBLE SHAKES THE CRYPT!", 0
.l2: db "THE SEAL TO B2F HAS SHATTERED!", 0

MsgPoison:
    dw .l1, .l2, 0, 0
.l1: db "STEPPED INTO THE TOXIC MIRE!", 0
.l2: db "ALDRIC IS AFFLICTED WITH POISON.", 0

MsgBrazier:
    dw .l1, .l2, 0, 0
.l1: db "THE SACRED BRAZIER WARMS YOU.", 0
.l2: db "HP/MP FULL & POISON PURIFIED!", 0

MsgChestLinden:
    dw .l1, 0, 0, 0
.l1: db "HIDDEN STASH! OBTAINED 40 GOLD!", 0

MsgChestKey:
    dw .l1, 0, 0, 0
.l1: db "CHEST OPENED! OBTAINED IRON KEY!", 0

MsgChestPotions:
    dw .l1, 0, 0, 0
.l1: db "CHEST OPENED! OBTAINED 2 POTIONS!", 0

MsgChestB2F:
    dw .l1, 0, 0, 0
.l1: db "ROYAL CHEST! HI-POTION & ETHER!", 0

MsgChestMine:
    dw .l1, 0, 0, 0
.l1: db "MINE CHEST! 2 TORCHES & IRON KEY!", 0

MsgChestTower:
    dw .l1, 0, 0, 0
.l1: db "TOWER CHEST! 2 ETHERS & HI-POTION!", 0

MsgChestSunblade:
    dw .l1, .l2, 0, 0
.l1: db "OBTAINED LEGENDARY SUNBLADE (+32)!", 0
.l2: db "DRANK SUN ELIXIR: MAX HP +30!!", 0

MsgChestSolisMail:
    dw .l1, .l2, 0, 0
.l1: db "OBTAINED SACRED SOLIS MAIL (+26)!", 0
.l2: db "DIVINE RADIANCE PROTECTS ALDRIC!", 0

MsgChestAegisShld:
    dw .l1, .l2, 0, 0
.l1: db "OBTAINED AEGIS SHIELD (+20)!", 0
.l2: db "BLOCKS ENEMY ELEMENTAL SURGES!", 0

MsgDoor:
    dw .l1, 0, 0, 0
.l1: db "LOCKED IRON DOOR! NEEDS IRON KEY.", 0

MsgDoorUnlocked:
    dw .l1, 0, 0, 0
.l1: db "USED IRON KEY! DOOR UNLOCKED.", 0

MsgNothing:
    dw .l1, 0, 0, 0
.l1: db "NOTHING UNUSUAL CATCHES YOUR EYE.", 0

MsgMalakorDef:
    dw .l1, .l2, .l3, 0
.l1: db "MALAKOR SHATTERS INTO ASHES!!", 0
.l2: db "THE ECLIPSE CURSE IS BROKEN!", 0
.l3: db "LIGHT FLOODS THE VALE OF SOLIS!", 0
StrTitleMain:   db "SHARD OF THE ECLIPSE", 0
StrTitleSub:    db "MSX2 SCREEN 5 DARK FANTASY JRPG", 0
StrTitlePrompt: db "SPACE:PLAY   C:CHEAT MODE", 0
MsgCheatStart:  dw .a, .b, .c, 0
.a: db "CHEAT MODE ACTIVE! LV15 / ALL GEAR", 0
.b: db "F1:BOSS WARP  F2:ENC ON/OFF", 0
.c: db "F3:FULL HEAL  (BATTLE F2:INSTA-WIN)", 0
MsgCheatHeal:   dw .a, 0, 0, 0
.a: db "CHEAT: HP/MP FULL & ITEMS x9!", 0
MsgCheatEncOff: dw .a, 0, 0, 0
.a: db "CHEAT: RANDOM ENCOUNTERS OFF", 0
MsgCheatEncOn:  dw .a, 0, 0, 0
.a: db "CHEAT: RANDOM ENCOUNTERS ON", 0
MsgCheatWarp:   dw .a, 0, 0, 0
.a: db "CHEAT: WARPED TO NEXT TEST AREA!", 0
StrTitleCopy:   db "(C) 2026 SHARD PROJECT - C-BIOS", 0
StrEnd1: db "DAWN RETURNS TO SOLIS!", 0
StrEnd2: db "WITH MALAKOR VANQUISHED, THE", 0
StrEnd3: db "REUNITED SUNSTONE SHINES AGAIN", 0
StrEnd4: db "ACROSS THE VALE OF SOLIS.", 0
StrEnd5: db "THANK YOU FOR PLAYING!", 0
StrEnd6: db "SHARD OF THE ECLIPSE - FIN", 0

    ASSERT $ <= 0xA000, "Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

; =============================================================================
; BANK 3 (0xA000 - 0xBFFF): Battle BG PLAINS Part 1 (8192B)
; =============================================================================
    ORG 0xA000
BgPlainsPart1:  INCBIN "assets/bg_plains.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 3 overflow!"

; =============================================================================
; BANK 4: PLAINS Part 2 (3648B) + SLIME (2048B) + WOLF (2048B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgPlainsPart2:  INCBIN "assets/bg_plains.bin", 8192, 3648
MonSlimeData:   INCBIN "assets/mon_slime.bin"
MonWolfData:    INCBIN "assets/mon_wolf.bin"
    ASSERT $ <= 0xC000, "Bank 4 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 5: Battle BG DUNGEON Part 1 (8192B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgDungeonPart1: INCBIN "assets/bg_dungeon.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 5 overflow!"

; =============================================================================
; BANK 6: DUNGEON Part 2 (3648B) + SKELETON (3200B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgDungeonPart2: INCBIN "assets/bg_dungeon.bin", 8192, 3648
MonSkelData:    INCBIN "assets/mon_skel.bin"
    ASSERT $ <= 0xC000, "Bank 6 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 7: BOG LURKER (3200B) + STONE WARDEN (4608B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MonLurkerData:  INCBIN "assets/mon_lurker.bin"
MonWardenData:  INCBIN "assets/mon_warden.bin"
    ASSERT $ <= 0xC000, "Bank 7 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 8: Chapter 1 Maps x5 (5120B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MapsCh1Data:    INCBIN "assets/maps_ch1.bin"
    ASSERT $ <= 0xC000, "Bank 8 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 9: Battle BG CAVERN Part 1 (8192B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgCavernPart1:  INCBIN "assets/bg_cavern.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 9 overflow!"

; =============================================================================
; BANK 10: CAVERN Part 2 (3648B) + CAVE BAT (2048B) + WISP (2048B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgCavernPart2:  INCBIN "assets/bg_cavern.bin", 8192, 3648
MonBatData:     INCBIN "assets/mon_bat.bin"
MonWispData:    INCBIN "assets/mon_wisp.bin"
    ASSERT $ <= 0xC000, "Bank 10 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 11: Battle BG TOWER Part 1 (8192B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgTowerPart1:   INCBIN "assets/bg_tower.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 11 overflow!"

; =============================================================================
; BANK 12: TOWER Part 2 (3648B) + IRON GOLEM (3200B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgTowerPart2:   INCBIN "assets/bg_tower.bin", 8192, 3648
MonGolemData:   INCBIN "assets/mon_golem.bin"
    ASSERT $ <= 0xC000, "Bank 12 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 13: DARK KNIGHT (3200B) + CINDER WYRM (4608B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MonDKnightData: INCBIN "assets/mon_dknight.bin"
MonWyrmData:    INCBIN "assets/mon_wyrm.bin"
    ASSERT $ <= 0xC000, "Bank 13 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 14: MIRAGE WITCH (4608B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MonWitchData:   INCBIN "assets/mon_witch.bin"
    ASSERT $ <= 0xC000, "Bank 14 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 15: CRYPT LORD (4608B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MonCryptLordData: INCBIN "assets/mon_cryptlord.bin"
    ASSERT $ <= 0xC000, "Bank 15 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 16: Chapter 2 Maps x6 (Maps 5..10, 6144B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MapsCh2Data:    INCBIN "assets/maps_ch2.bin"
    ASSERT $ <= 0xC000, "Bank 16 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 17: Battle BG CITADEL Part 1 (8192B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgCitadelPart1: INCBIN "assets/bg_citadel.bin", 0, 8192
    ASSERT $ <= 0xC000, "Bank 17 overflow!"

; =============================================================================
; BANK 18: CITADEL Part 2 (3648B) + SHADOW FIEND (3200B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
BgCitadelPart2: INCBIN "assets/bg_citadel.bin", 8192, 3648
MonFiendData:   INCBIN "assets/mon_fiend.bin"
    ASSERT $ <= 0xC000, "Bank 18 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 19: VOID WYVERN (3200B) + MALAKOR (4608B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MonWyvernData:  INCBIN "assets/mon_wyvern.bin"
MonMalakorData: INCBIN "assets/mon_malakor.bin"
    ASSERT $ <= 0xC000, "Bank 19 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; BANK 20: Chapter 3/4 Maps x3 (Maps 11..13, 3072B)
; =============================================================================
    OUTPUT "build/shard_of_the_eclipse.rom", a
    ORG 0xA000
MapsCh3Data:    INCBIN "assets/maps_ch3.bin"
    ASSERT $ <= 0xC000, "Bank 20 overflow!"
    ds 0xC000 - $, 0xFF

; =============================================================================
; RAM Work Area (0xC000+)
; =============================================================================
VarDisplayPage  equ 0xC000
VarPlayerX      equ 0xC001
VarPlayerY      equ 0xC002
VarHeroFrame    equ 0xC003
VarFacingDir    equ 0xC004
VarPoisoned     equ 0xC005
VarPrevSpace    equ 0xC006
VarFontColor    equ 0xC007
VarFontBaseY    equ 0xC008
VarFontXByte    equ 0xC00A
VarCurTextColor equ 0xC00B
VarTileXByte    equ 0xC00C
VarMapRowY      equ 0xC00D
VarMapColX      equ 0xC00E
VarMoveDir      equ 0xC00F
VarTmpX         equ 0xC010
VarTmpY         equ 0xC011
VarTmpOff       equ 0xC012
VarTmpDX        equ 0xC013
VarTmpDY        equ 0xC014
VarTmpBaseY     equ 0xC015
VarScreenDY     equ 0xC017
VarBgmPos       equ 0xC018
VarBgmTick      equ 0xC019
VarSfxType      equ 0xC01A
VarSfxTick      equ 0xC01B
VarBumpCooldown equ 0xC01C
VarShards       equ 0xC01D
RamVdpCmd       equ 0xC01E  ; 12 bytes

VarLv           equ 0xC02A
VarHp           equ 0xC02B  ; 2B
VarMaxHp        equ 0xC02D  ; 2B
VarMp           equ 0xC02F  ; 2B
VarMaxMp        equ 0xC031  ; 2B
VarStr          equ 0xC033
VarDef          equ 0xC034
VarExp          equ 0xC035  ; 2B
VarGold         equ 0xC037  ; 2B
VarPotions      equ 0xC039
VarHiPotions    equ 0xC03A
VarEthers       equ 0xC03B
VarAntidotes    equ 0xC03C
VarTorches      equ 0xC03D
VarKeys         equ 0xC03E

VarTorchSteps   equ 0xC03F
VarPoisonTick   equ 0xC040
VarStepCount    equ 0xC041
VarRngSeed      equ 0xC042
VarMenuCursor   equ 0xC043
VarSubCursor    equ 0xC044
VarSubDrawPtr   equ 0xC045  ; 2B
VarInBattleSub  equ 0xC047
VarBattleCursor equ 0xC048
VarEnemyId      equ 0xC049
VarEnemyHp      equ 0xC04A  ; 2B (16-bit for Boss HP 420)
VarEnemyAtk     equ 0xC04C
VarEnemyDef     equ 0xC04C
VarEnemyExp     equ 0xC04D
VarEnemyGold    equ 0xC04E
VarLastDmg      equ 0xC04F
VarWardActive   equ 0xC050
VarCurAssetBank equ 0xC051
VarCurAssetPtr  equ 0xC052  ; 2B
VarFmtNZ        equ 0xC054
BufHpStr        equ 0xC055  ; 8B
BufMpStr        equ 0xC05D  ; 8B
BufLvStr        equ 0xC065  ; 3B
Buf2Str         equ 0xC068  ; 3B
Buf6Str         equ 0xC06B  ; 7B
BufPosStr       equ 0xC072  ; 7B

VarCurrentMap   equ 0xC079
VarFlags        equ 0xC07A  ; Ch1 flags
VarWpnId        equ 0xC07B  ; 0=RUST, 1=IRON, 2=STEEL, 3=SUNBLADE
VarArmId        equ 0xC07C  ; 0=CLOTH, 1=SCALE, 2=PLATE
VarShdId        equ 0xC07D  ; 0=WOOD, 1=IRON, 2=TOWER
VarEnemyFlags   equ 0xC07E
VarEnemySize    equ 0xC07F
VarEnemyBank    equ 0xC080
VarTmpTablePtr  equ 0xC081  ; 2B
VarFlags2       equ 0xC083  ; Ch2 flags: b0=MineCh b1=MineDoor b2=Wyrm b3=TowerCh b4=Witch b5=CryptSeal b6=CryptLord b7=Sunblade
VarCryptPuzzle  equ 0xC084  ; 0=none, 1=West brazier lit
VarFlags3       equ 0xC085  ; Ch3 flags: b0=CitadelOpen b1=SolisMail b2=AegisShld b3=CitDoor b4=CitSupply
VarCheatMode    equ 0xC086
VarNoEnc        equ 0xC087
VarCheatWarp    equ 0xC088
VarPrevRow6     equ 0xC089

RamMapData      equ 0xC200
