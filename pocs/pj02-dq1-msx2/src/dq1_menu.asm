; =============================================================================
; dq1_menu.asm - Phase 3 Title, Smart Action, All-12-Map Events, Tiered Shop QoL,
;   Field Spells (Remira/Rura/Hoimi/Toheros) & Full Campaign Cheats (Bank 1)
; =============================================================================

NextRand:
    ld a, (VarRngSeed)
    or a
    jr nz, .ok
    ld a, 0x5A
.ok:
    ld b, a
    rrca
    rrca
    rrca
    xor b
    rrca
    xor b
    ld (VarRngSeed), a
    ret

ReadCancelKey:
    in a, (0xAA)
    and 0xF0
    or 7
    out (0xAA), a
    in a, (0xA9)
    bit 2, a
    jr z, .pr
    in a, (0xAA)
    and 0xF0
    or 5
    out (0xAA), a
    in a, (0xA9)
    bit 5, a
    jr z, .pr
    xor a
    ret
.pr:
    ld a, 1
    or a
    ret

WaitKeysRelease:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    and 0xF1
    jr nz, WaitKeysRelease
    call ReadCancelKey
    jr nz, WaitKeysRelease
    ret

; =============================================================================
; Title Screen (SPACE: New Game / P: Fukkatsu no Jumon / C or F1: Cheat Mode)
; =============================================================================
ShowTitleScreen:
    xor a                   ; BGM 0: Title Overture!
    call SoundPlayBgm
.redraw:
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

    ld hl, 16
    ld (RamVdpCmd + 0), hl
    ld hl, 44
    ld (RamVdpCmd + 2), hl
    ld hl, 224
    ld (RamVdpCmd + 4), hl
    ld hl, 2
    ld (RamVdpCmd + 6), hl
    ld a, 0x44
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 100
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ld hl, StrTitle1
    ld b, 38
    ld c, 58
    ld a, 1
    call UiPrintStr10Both

    ld hl, StrTitle2
    ld b, 18
    ld c, 78
    xor a
    call UiPrintStr10Both

    ld hl, StrTitlePw
    ld b, 6
    ld c, 134
    ld a, 1
    call UiPrintStr10Both

    ld hl, StrTitle4
    ld b, 20
    ld c, 174
    xor a
    call UiPrintStrBoth

    call VdpDisplayOn
    call WaitKeysRelease
.wait:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    bit 0, a
    jr nz, .norm
    in a, (0xAA)
    and 0xF0
    or 4
    out (0xAA), a
    in a, (0xA9)
    bit 5, a                ; P key
    jr z, .try_pw
    in a, (0xAA)
    and 0xF0
    or 3
    out (0xAA), a
    in a, (0xA9)
    bit 0, a                ; C key
    jr z, .cheat
    call ReadInputRow6
    bit 5, a                ; F1
    jr nz, .cheat
    jr .wait
.try_pw:
    call CallPasswordLoad
    or a
    jp z, .redraw
    xor a
    ld (VarCheatMode), a
    jp .go
.cheat:
    ld a, 1
    ld (VarCheatMode), a
    jp .go
.norm:
    xor a
    ld (VarCheatMode), a
    ld a, 5
    call SoundPlaySfx
    call WaitKeysRelease
    ; Skippable Opening Prologue (10x10 JP font)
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
    ld hl, StrPro1
    ld b, 12
    ld c, 32
    xor a
    call UiPrintStr10Both
    ld hl, StrPro2
    ld b, 12
    ld c, 52
    xor a
    call UiPrintStr10Both
    ld hl, StrPro3
    ld b, 12
    ld c, 72
    xor a
    call UiPrintStr10Both
    ld hl, StrPro4
    ld b, 12
    ld c, 102
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrPro5
    ld b, 12
    ld c, 122
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrPro6
    ld b, 18
    ld c, 168
    xor a
    call UiPrintStr10Both
.pro_w:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    bit 0, a
    jr z, .pro_w
    ld a, 5
    call SoundPlaySfx
    call WaitKeysRelease
    ret
.go:
    ld a, 5
    call SoundPlaySfx
    call WaitKeysRelease
    ret

; =============================================================================
; Smart Action Button (べんりボタン: SPACE)
; =============================================================================
HandleSmartAction:
    call GetFrontCoords
    push bc
    call NpcFindAt
    pop bc
    jr nc, .chk_tile
    jp TalkToNpcHL

.chk_tile:
    ; Check Rainbow Drop at exact FC Rimuldar West Cape (65, 49) facing West (64, 49)!
    ld a, (VarCurrentMap)
    cp 1
    jr nz, .chk_t_norm
    ld a, (VarPlayerX)
    cp 65
    jr nz, .chk_t_norm
    ld a, (VarPlayerY)
    cp 49
    jr nz, .chk_t_norm
    ld a, (VarHasRainbowDrop)
    or a
    jr z, .chk_t_norm
    ld a, (VarStoryFlags)
    or 0x04
    ld (VarStoryFlags), a
    call MapDrawViewportFull
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpBridge
    jp UiShowMessage4
.chk_t_norm:
    push bc
    call MapGetTileAt
    pop bc
    ld d, a
    and 0xC0
    cp 0xC0
    jp nz, OpenFieldMenu
    ld a, d
    and 0x3F
    cp 7
    jp z, ActionDoor
    cp 8
    jp z, ActionChest
    cp 9
    jp z, ActionSign
    cp 17
    jp z, ActionCounter
    jp OpenFieldMenu

; =============================================================================
; All-12-Map BG NPC Dialogue & Boss/Story Event Dispatcher
; =============================================================================
TalkToNpcHL:
    ld de, 7
    add hl, de
    ld a, (hl)              ; MsgId (0..14)
    push af
    ld a, 3
    call SoundPlaySfx
    pop af
    or a
    jp z, .talk_king
    cp 2
    jp z, .talk_princess
    cp 5
    jp z, .talk_inn
    cp 6
    jp z, OpenShopMenu
    cp 9
    jp z, .talk_keyshop
    cp 10
    jp z, .talk_sage
    cp 11
    jp z, .boss_dragon
    cp 12
    jp z, .boss_golem
    cp 13
    jp z, .boss_axeknight
    cp 14
    jp z, .boss_dragonlord
    ; Standard dialogue lookup
    add a, a
    ld e, a
    ld d, 0
    ld hl, NpcMsgTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    jp UiShowMessage4

.talk_king:
    ld a, (VarCarryPrincess)
    or a
    jr z, .king_pw
    ; Princess Gwaelin returned to Tantegel Castle!
    xor a
    ld (VarCarryPrincess), a
    ld a, (VarStoryFlags)
    or 0x20                 ; Mark Princess Gwaelin rescued!
    ld (VarStoryFlags), a
    call HeroUpdateSprite
    call UiUpdateFooterRow
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpKingRescue
    call UiShowMessage4
    ld b, 55
    call MenuWaitFrames
.king_pw:
    jp CallPasswordShow

.talk_princess:
    ld a, 1
    ld (VarCarryPrincess), a
    ld a, 0xFE
    ld (RamNpcList + 9), a  ; Hide Princess NPC immediately when picked up!
    call HeroUpdateSprite
    call MapDrawViewportFull
    call UiUpdateFooterRow
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpPrincess
    jp UiShowMessage4

.talk_inn:
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpInn
    jp UiShowMessage4

.talk_keyshop:
    ld a, 6
    ld (VarKeys), a
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpKeyShop
    jp UiShowMessage4

.talk_sage:
    ld a, 1
    ld (VarHasRainbowDrop), a
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpShrine
    jp UiShowMessage4

.boss_dragon:
    ld a, 35                ; ドラゴン (Swamp Cave Boss)
    jp CallBattle
.boss_golem:
    ld a, 26                ; ゴーレム (Cantlin Gate Boss)
    jp CallBattle
.boss_axeknight:
    ld a, 33                ; あくまのきし (Hauksness Boss)
    jp CallBattle
.boss_dragonlord:
    ld a, 38                ; りゅうおう変身前 -> 真の竜王(39) -> エンディング!
    jp CallBattle

; =============================================================================
; Tiered Weapon/Armor Shop QoL (Stat-Delta Preview + Instant Equip + Trade-In)
;   Map 2 (ラダトーム): Tier 1 (Club / Copper Sword / Leather Armor / Small Shield)
;   Map 7/8 (リムルダール/メルキド): Tier 2 (Broad / Flame Sword / Magic Armor / Silver Shield)
; =============================================================================
OpenShopMenu:
    xor a
    ld (VarShopCursor), a
    call WaitKeysRelease
.sh_lp:
    call DrawShopMenu
.sh_wait:
    call WaitVSync
    call SoundUpdate
    call ReadCancelKey
    jr nz, .sh_exit
    call ReadInputRow8
    or a
    jr z, .sh_wait
    bit 0, a
    jr nz, .sh_buy
    bit 5, a
    jr nz, .sh_ud
    bit 6, a
    jr nz, .sh_ud
    bit 4, a
    jr nz, .sh_lr
    bit 7, a
    jr nz, .sh_lr
    jr .sh_wait
.sh_ud:
    ld a, (VarShopCursor)
    xor 2
    jr .sh_mv
.sh_lr:
    ld a, (VarShopCursor)
    xor 1
.sh_mv:
    ld (VarShopCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .sh_lp

.sh_exit:
    call WaitKeysRelease
    jp UiClearMsgBoth

.sh_buy:
    call WaitKeysRelease
    ld a, (VarCurrentMap)
    cp 7
    jr nc, .buy_tier2
    ; Tier 1 (ラダトーム)
    ld a, (VarShopCursor)
    or a
    jr z, .b1_0
    dec a
    jr z, .b1_1
    dec a
    jr z, .b1_2
    ld a, (VarShdId)
    cp 1
    jp nc, .sh_same
    ld de, 90
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, 1
    ld (VarShdId), a
    jp .sh_done
.b1_0:
    ld a, (VarWpnId)
    cp 2
    jp nc, .sh_same
    ld de, 60
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, (VarWpnId)
    call ShopTradeInWpn
    ld a, 2
    ld (VarWpnId), a
    jp .sh_done
.b1_1:
    ld a, (VarWpnId)
    cp 3
    jp nc, .sh_same
    ld de, 180
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, (VarWpnId)
    call ShopTradeInWpn
    ld a, 3
    ld (VarWpnId), a
    jp .sh_done
.b1_2:
    ld a, (VarArmId)
    cp 2
    jp nc, .sh_same
    ld de, 70
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, 2
    ld (VarArmId), a
    jp .sh_done

.buy_tier2:
    ; Tier 2 (リムルダール / メルキド: Broad=5, Flame=6, MagicArmor=6, SilverShield=3)
    ld a, (VarShopCursor)
    or a
    jr z, .b2_0
    dec a
    jr z, .b2_1
    dec a
    jr z, .b2_2
    ld a, (VarShdId)
    cp 3
    jp nc, .sh_same
    ld de, 14800
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, 3
    ld (VarShdId), a
    jp .sh_done
.b2_0:
    ld a, (VarWpnId)
    cp 5
    jp nc, .sh_same
    ld de, 1500
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, (VarWpnId)
    call ShopTradeInWpn
    ld a, 5
    ld (VarWpnId), a
    jp .sh_done
.b2_1:
    ld a, (VarWpnId)
    cp 6
    jp nc, .sh_same
    ld de, 9800
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, (VarWpnId)
    call ShopTradeInWpn
    ld a, 6
    ld (VarWpnId), a
    jp .sh_done
.b2_2:
    ld a, (VarArmId)
    cp 6
    jp nc, .sh_same
    ld de, 7700
    call ShopTrySpend
    jp c, .sh_nogold
    ld a, 6
    ld (VarArmId), a

.sh_done:
    call RecalcHeroStats
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrShopOk1
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrShopOk2
    ld b, 8
    ld c, 176
    xor a
    call UiPrintStrBoth
    ld b, 35
    call MenuWaitFrames
    jp .sh_lp

.sh_nogold:
    ld a, 2
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrShopNoG
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStrBoth
    ld b, 25
    call MenuWaitFrames
    jp .sh_lp

.sh_same:
    ld a, 2
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrShopSame
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStrBoth
    ld b, 25
    call MenuWaitFrames
    jp .sh_lp

ShopTrySpend:
    ld hl, (VarGold)
    or a
    sbc hl, de
    ret c
    ld (VarGold), hl
    ret

ShopTradeInWpn:
    cp 1
    ld de, 5
    jr z, .add_g
    cp 2
    ld de, 30
    jr z, .add_g
    cp 3
    ld de, 90
    jr z, .add_g
    cp 5
    ld de, 750
    ret nz
.add_g:
    ld hl, (VarGold)
    add hl, de
    ld (VarGold), hl
    ret

DrawShopMenu:
    call UiClearMsgBoth
    ld hl, StrShopHdr
    ld b, 8
    ld c, 160
    ld a, 1
    call UiPrintStrBoth

    ld a, (VarCurrentMap)
    cp 7
    ld hl, ShopItemLblTbl
    jr c, .tbl_ok
    ld hl, ShopHiLblTbl
.tbl_ok:
    ld (VarTmpShopTbl), hl

    ld d, 0
.slp:
    push de
    ld a, d
    and 1
    ld b, 6
    jr z, .sx
    ld b, 130
.sx:
    ld a, d
    and 2
    ld c, 172
    jr z, .sy
    ld c, 184
.sy:
    ld a, (VarShopCursor)
    cp d
    jr nz, .sns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, 0xFC
    call UiDrawCharBoth
    pop bc
    ld a, 1
    jr .spr
.sns:
    xor a
.spr:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, (VarTmpShopTbl)
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    pop af
    call UiPrintStrBoth
    pop de
    inc d
    ld a, d
    cp 4
    jr nz, .slp

    ; Live Stat-Delta Comparison (こうげき/しゅび: CUR -> NEW)
    ld a, (VarShopCursor)
    cp 2
    jr nc, .delta_def
    ld hl, StrDeltaAtk
    ld b, 8
    ld c, 198
    ld a, 1
    call UiPrintStrBoth
    ld a, (VarStr)
    call .print_stat_cur
    ld a, (VarLv)
    add a, a
    add a, 2
    ld b, a
    ld a, (VarCurrentMap)
    cp 7
    jr nc, .t2_w
    ld a, (VarShopCursor)
    or a
    ld a, 4
    jr z, .w_ok
    ld a, 10
    jr .w_ok
.t2_w:
    ld a, (VarShopCursor)
    or a
    ld a, 20
    jr z, .w_ok
    ld a, 28
.w_ok:
    add a, b
    jp .print_stat_new

.delta_def:
    ld hl, StrDeltaDef
    ld b, 8
    ld c, 198
    ld a, 1
    call UiPrintStrBoth
    ld a, (VarDef)
    call .print_stat_cur
    ld a, (VarLv)
    add a, 2
    ld b, a
    ld a, (VarCurrentMap)
    cp 7
    jr nc, .t2_d
    ld a, (VarShopCursor)
    cp 2
    jr z, .d1_arm
    ld a, (VarArmId)
    ld e, a
    ld d, 0
    ld hl, Dq1ArmDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    add a, 4
    jp .print_stat_new
.d1_arm:
    ld a, (VarShdId)
    ld e, a
    ld d, 0
    ld hl, Dq1ShdDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    add a, 4
    jp .print_stat_new
.t2_d:
    ld a, (VarShopCursor)
    cp 2
    jr z, .d2_arm
    ld a, (VarArmId)
    ld e, a
    ld d, 0
    ld hl, Dq1ArmDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    add a, 20
    jp .print_stat_new
.d2_arm:
    ld a, (VarShdId)
    ld e, a
    ld d, 0
    ld hl, Dq1ShdDefTbl
    add hl, de
    ld a, (hl)
    add a, b
    add a, 24
    jp .print_stat_new

.print_stat_cur:
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 88
    ld c, 198
    xor a
    call UiPrintStrBoth
    ld hl, StrArrow
    ld b, 112
    ld c, 198
    xor a
    jp UiPrintStrBoth

.print_stat_new:
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 144
    ld c, 198
    ld a, 1
    jp UiPrintStrBoth

ShopItemLblTbl: dw StrShopItem0, StrShopItem1, StrShopItem2, StrShopItem3
ShopHiLblTbl:   dw StrShopHi0, StrShopHi1, StrShopHi2, StrShopHi3

MenuWaitFrames:
    push bc
.lp:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .lp
    pop bc
    ret

; =============================================================================
; Interactive Tile Actions (Door, Chest incl. Erdrick's Gear, Sign/Rainbow Bridge)
; =============================================================================
ActionDoor:
    ld a, (VarKeys)
    or a
    jr z, .locked
    dec a
    ld (VarKeys), a
    ld a, (VarCurrentMap)
    or a
    jr z, .door_m0
    cp 12
    jr nc, .door_brick
    ld a, 0x05
    jr .door_set
.door_m0:
    ld a, (VarStoryFlags)
    or 0x10                 ; Remember Tantegel 2F throne door unlocked!
    ld (VarStoryFlags), a
.door_brick:
    ld a, 0x06
.door_set:
    call MapSetTileAt
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpDoorOpen
    jp UiShowMessage4
.locked:
    ld a, 2
    call SoundPlaySfx
    ld hl, MsgGrpDoorLocked
    jp UiShowMessage4

ActionChest:
    ld a, 19
    call MapSetTileAt
    ; Special Chests: Map 9 (Hauksness -> Erdrick's Armor), Map 10 (Charlock -> Erdrick's Sword)!
    ld a, (VarCurrentMap)
    cp 9
    jr z, .ch_roto_arm
    cp 10
    jr z, .ch_roto_swd
    ld hl, VarKeys
    inc (hl)
    ld hl, VarTorches
    inc (hl)
    ld hl, (VarGold)
    ld de, 120
    add hl, de
    ld (VarGold), hl
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpChest
    jp UiShowMessage4
.ch_roto_arm:
    ld a, 7                 ; ロトのよろい (+28 DEF!)
    ld (VarArmId), a
    call RecalcHeroStats
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpRotoArm
    jp UiShowMessage4
.ch_roto_swd:
    ld a, 7                 ; ロトのつるぎ (+40 ATK!)
    ld (VarWpnId), a
    call RecalcHeroStats
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpRotoSwd
    jp UiShowMessage4

ActionSign:
    ; If on Overworld (Map 1) near Rimuldar west cape (X >= 40) with Rainbow Drop -> Build Rainbow Bridge!
    ld a, (VarCurrentMap)
    cp 1
    jr nz, .norm_sign
    ld a, (VarPlayerX)
    cp 40
    jr c, .norm_sign
    ld a, (VarHasRainbowDrop)
    or a
    jr z, .norm_sign
    ; Build Rainbow Bridge across strait (36..41, 33)!
    ld a, (VarStoryFlags)
    or 0x04
    ld (VarStoryFlags), a
    ld b, 36
.rb_lp:
    push bc
    ld c, 33
    ld a, 0x03
    call MapSetTileAt
    pop bc
    inc b
    ld a, b
    cp 42
    jr nz, .rb_lp
    call MapDrawViewportFull
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpBridge
    jp UiShowMessage4
.norm_sign:
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgGrpSign
    jp UiShowMessage4

ActionCounter:
    ld a, (VarCurrentMap)
    cp 7
    jr z, .c_m7
    ld a, b
    cp 15
    jr c, .cnt_inn
    jp OpenShopMenu
.c_m7:
    ld a, b
    cp 15
    jr c, .c_key
    jp OpenShopMenu
.c_key:
    ld a, 6
    ld (VarKeys), a
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpKeyShop
    jp UiShowMessage4
.cnt_inn:
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpInn
    jp UiShowMessage4

; =============================================================================
; 2x3 Japanese Command Menu
; =============================================================================
OpenFieldMenu:
    ld a, 3
    call SoundPlaySfx
    xor a
    ld (VarMenuCursor), a
    call WaitKeysRelease

.m_lp:
    call DrawFieldMenu
.m_wait:
    call WaitVSync
    call SoundUpdate
    call ReadCancelKey
    jr nz, .m_close
    call ReadInputRow8
    or a
    jr z, .m_wait
    bit 0, a
    jr nz, .m_ok
    bit 5, a
    jr nz, .mv_v
    bit 6, a
    jr nz, .mv_v
    bit 4, a
    jr nz, .mv_l
    bit 7, a
    jr nz, .mv_r
    jr .m_wait

.mv_v:
    ld a, (VarMenuCursor)
    cp 3
    jr c, .to_bot
    sub 3
    jr .upd
.to_bot:
    add a, 3
    jr .upd
.mv_l:
    ld a, (VarMenuCursor)
    or a
    jr z, .wl
    cp 3
    jr z, .wl
    dec a
    jr .upd
.wl:
    add a, 2
    jr .upd
.mv_r:
    ld a, (VarMenuCursor)
    cp 2
    jr z, .wr
    cp 5
    jr z, .wr
    inc a
    jr .upd
.wr:
    sub 2
.upd:
    ld (VarMenuCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .m_lp

.m_close:
    call WaitKeysRelease
    jp UiClearMsgBoth

.m_ok:
    call WaitKeysRelease
    ld a, (VarMenuCursor)
    or a
    jp z, .cmd_talk
    dec a
    jp z, .cmd_spell
    dec a
    jp z, .cmd_status
    dec a
    jp z, .cmd_item
    dec a
    jp z, .cmd_search
    jp .cmd_speed

.cmd_talk:
    call GetFrontCoords
    call NpcFindAt
    jp c, TalkToNpcHL
    ld hl, MsgGrpNoNpc
    jp UiShowMessage4

.cmd_spell:
    ; Dark caves -> レミーラ / Overworld -> ルーラ (return to Tantegel!) / Else -> ホイミ
    call MapIsDark
    jr c, .cast_remira
    ld a, (VarCurrentMap)
    cp 1
    jr z, .cast_rura
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpHoimi
    jp UiShowMessage4
.cast_remira:
    ld a, 120
    ld (VarTorchSteps), a
    call MapDrawViewportFull
    call UiUpdateFooterRow
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpRemira
    jp UiShowMessage4
.cast_rura:
    ld a, (VarStoryFlags)
    or 0x10                 ; Ensure Tantegel 2F door is open on Rura!
    ld (VarStoryFlags), a
    xor a                   ; Warp to Map 0 (ラダトーム城 2F 玉座の間)
    call MapLoadById
    ld a, 14
    ld (VarPlayerX), a
    ld a, 15
    ld (VarPlayerY), a
    xor a
    ld (VarFacingDir), a
    call HeroUpdateSprite
    call UiUpdateAreaHeader
    call UiUpdateFooterRow
    call MapDrawViewportFull
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpRura
    jp UiShowMessage4

.cmd_status:
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgGrpStatus
    jp UiShowMessage4

.cmd_item:
    ; On Overworld (Map 1) -> cast トヘロス (128 steps repel!) if torch not needed
    ld a, (VarCurrentMap)
    cp 1
    jr nz, .it_torch
    ld a, 128
    ld (VarToherosSteps), a
    call UiUpdateFooterRow
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpTohero
    jp UiShowMessage4
.it_torch:
    ld a, (VarTorches)
    or a
    jr z, .no_torch
    dec a
    ld (VarTorches), a
    ld a, 60
    ld (VarTorchSteps), a
    call MapDrawViewportFull
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpUseTorch
    jp UiShowMessage4
.no_torch:
    ld a, 2
    call SoundPlaySfx
    ld hl, MsgGrpNoTorch
    jp UiShowMessage4

.cmd_search:
    call GetFrontCoords
    push bc
    call MapGetTileAt
    pop bc
    ld d, a
    and 0xC0
    cp 0xC0
    jr nz, .sr_none
    ld a, d
    and 0x3F
    cp 7
    jp z, ActionDoor
    cp 8
    jp z, ActionChest
    cp 9
    jp z, ActionSign
    cp 17
    jp z, ActionCounter
.sr_none:
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgGrpNothing
    jp UiShowMessage4

.cmd_speed:
    ld a, (VarMsgSpeed)
    inc a
    and 0x03
    ld (VarMsgSpeed), a
    add a, a
    ld e, a
    ld d, 0
    ld hl, SpeedMsgTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld a, 3
    call SoundPlaySfx
    jp UiShowMessage4

DrawFieldMenu:
    call UiClearMsgBoth
    ld hl, StrCmdTitle
    ld b, 8
    ld c, 160
    ld a, 1
    call UiPrintStr10Both

    ld d, 0
.lp:
    push de
    ld a, d
    ld c, 0
    cp 3
    jr c, .rc
    sub 3
    inc c
.rc:
    ld b, 6
    or a
    jr z, .xok
    ld b, 86
    dec a
    jr z, .xok
    ld b, 166
.xok:
    ld a, c
    or a
    ld c, 176
    jr z, .yok
    ld c, 192
.yok:
    ld a, (VarMenuCursor)
    cp d
    jr nz, .nsel
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, 0xFC
    call UiDrawChar10Both
    pop bc
    ld a, 1
    jr .pr
.nsel:
    xor a
.pr:
    push af
    ld a, b
    add a, 10
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, CmdLabelTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    pop af
    call UiPrintStr10Both
    pop de
    inc d
    ld a, d
    cp 6
    jr nz, .lp
    ret

; =============================================================================
; Cheat Hotkeys (F1:All 12 Maps Warp, F2:Darkness, F3:Carry, F4:LV20+Erdrick, F5:Enc)
; =============================================================================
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

    in a, (0xAA)
    and 0xF0
    or 7
    out (0xAA), a
    in a, (0xA9)
    cpl
    ld e, a
    and 0x01
    ld b, a
    ld a, (VarPrevF4)
    xor b
    and b
    ld d, a
    ld a, b
    ld (VarPrevF4), a
    ld a, d
    or a
    jp nz, .ch_f4

    ld a, e
    and 0x02
    ld b, a
    ld a, (VarPrevF5)
    xor b
    and b
    ld d, a
    ld a, b
    ld (VarPrevF5), a
    ld a, d
    or a
    jp nz, .ch_f5

    ld a, c
    or a
    ret z
    bit 5, a
    jr nz, .ch_f1
    bit 6, a
    jr nz, .ch_f2
    ld a, (VarCarryPrincess)
    xor 1
    ld (VarCarryPrincess), a
    call HeroUpdateSprite
    call UiUpdateFooterRow
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpCheatCarry
    jp UiShowMessage4

.ch_f2:
    ld a, (VarCheatNoDark)
    xor 1
    ld (VarCheatNoDark), a
    call MapDrawViewportFull
    call UiUpdateFooterRow
    ld a, 3
    call SoundPlaySfx
    ld a, (VarCheatNoDark)
    or a
    ld hl, MsgGrpCheatDark1
    jr z, .f2_m
    ld hl, MsgGrpCheatDark0
.f2_m:
    jp UiShowMessage4

.ch_f1:
    ; Cycle across ALL 14 Campaign Maps (0..13, incl. Tantegel 2F/1F/B1)!
    ld a, (VarCurrentMap)
    inc a
    cp 14
    jr c, .m_ok
    xor a
.m_ok:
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
    ld a, 0                 ; Face UP toward landmarks/bosses
    ld (VarFacingDir), a
    call HeroUpdateSprite
    call UiUpdateAreaHeader
    call UiUpdateFooterRow
    call SoundPlayMapBgm
    call MapDrawViewportFull
    ld a, 3
    call SoundPlaySfx
    ld hl, MsgGrpCheatWarp
    jp UiShowMessage4

.ch_f4:
    ; LV20 + Erdrick's Sword/Armor + Silver Shield + Rainbow Drop + 20,000G + Full!
    ld a, 20
    ld (VarLv), a
    ld a, 7
    ld (VarWpnId), a
    ld (VarArmId), a
    ld a, 3
    ld (VarShdId), a
    ld a, 1
    ld (VarHasRainbowDrop), a
    ld a, 6
    ld (VarKeys), a
    ld (VarHerbs), a
    ld (VarTorches), a
    ld hl, 180
    ld (VarMaxHp), hl
    ld (VarHp), hl
    ld hl, 100
    ld (VarMaxMp), hl
    ld (VarMp), hl
    ld hl, 20000
    ld (VarGold), hl
    call RecalcHeroStats
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgGrpCheatFull
    jp UiShowMessage4

.ch_f5:
    ld a, (VarNoEnc)
    xor 1
    ld (VarNoEnc), a
    ld a, 3
    call SoundPlaySfx
    call UiClearMsgBoth
    ld a, (VarNoEnc)
    or a
    ld hl, StrEncOn
    jr z, .f5_p
    ld hl, StrEncOff
.f5_p:
    ld b, 8
    ld c, 162
    ld a, 1
    jp UiPrintStrBoth

CheatWarpTbl:
    db  0, 14, 15           ; Map 0: ラダトーム城 2F (玉座の間)
    db  1, 43, 44           ; Map 1: アレフガルド (実機120x120 ラダトーム城前)
    db  2, 15, 20           ; Map 2: ラダトームの町
    db  3, 15, 25           ; Map 3: ロトの洞窟
    db  4, 15, 20           ; Map 4: ガライの町
    db  5, 15, 20           ; Map 5: マイラの村
    db  6, 15, 13           ; Map 6: 沼地の洞窟 (Dragon & Princess!)
    db  7, 15, 20           ; Map 7: リムルダールの町
    db  8, 15, 21           ; Map 8: メルキドの町 (Golem!)
    db  9, 19, 15           ; Map 9: ドムドーラ廃墟 (Axe Knight!)
    db 10, 15, 25           ; Map 10: 竜王の城 B1F (Erdrick's Sword!)
    db 11, 15, 12           ; Map 11: 竜王の城 玉座 (Dragonlord!)
    db 12, 12, 27           ; Map 12: ラダトーム城 1F (実機30x30!)
    db 13, 12, 15           ; Map 13: ラダトーム城 B1 (太陽の石!)

; =============================================================================
; Message Pointer Groups & Shop Strings (Bank 1)
; =============================================================================
CmdLabelTbl:
    dw StrCmd0, StrCmd1, StrCmd2, StrCmd3, StrCmd4, StrCmd5

NpcMsgTbl:
    dw MsgGrpKingRescue, MsgGrpSoldier, MsgGrpPrincess
    dw MsgGrpTown1, MsgGrpTown2, MsgGrpInn, MsgGrpInn
    dw MsgGrpGarai, MsgGrpMaira, MsgGrpKeyShop, MsgGrpShrine

SpeedMsgTbl:
    dw MsgGrpSpd0, MsgGrpSpd1, MsgGrpSpd2, MsgGrpSpd3

MsgGrpWelcome:    dw MsgWelcome1, MsgWelcome2, MsgWelcome3, 0
MsgGrpCheatStart: dw MsgCheat1, MsgCheat2, MsgCheat3, 0
MsgGrpSoldier:    dw MsgSoldier1, MsgSoldier2, MsgSoldier3, 0
MsgGrpPrincess:   dw MsgPrincess1, MsgPrincess2, MsgPrincess3, 0
MsgGrpTown1:      dw MsgTown1A, MsgTown1B, MsgTown1C, 0
MsgGrpTown2:      dw MsgTown2A, MsgTown2B, MsgTown2C, 0
MsgGrpInn:        dw MsgInn1, MsgInn2, 0, 0
MsgGrpGarai:      dw MsgGarai1, MsgGarai2, 0, 0
MsgGrpMaira:      dw MsgMaira1, MsgMaira2, 0, 0
MsgGrpKeyShop:    dw MsgKeyShop1, MsgKeyShop2, 0, 0
MsgGrpShrine:     dw MsgShrine1, MsgShrine2, 0, 0
MsgGrpBridge:     dw MsgBridge1, MsgBridge2, 0, 0
MsgGrpRotoArm:    dw MsgRotoArm1, MsgRotoArm2, 0, 0
MsgGrpRotoSwd:    dw MsgRotoSwd1, MsgRotoSwd2, 0, 0
MsgGrpKingRescue: dw MsgKingRescue1, MsgKingRescue2, 0, 0
MsgGrpSign:       dw MsgSign1, MsgSign2, 0, 0
MsgGrpChest:      dw MsgChest1, MsgChest2, 0, 0
MsgGrpDoorOpen:   dw MsgDoorOpen, 0, 0, 0
MsgGrpDoorLocked: dw MsgDoorLocked, 0, 0, 0
MsgGrpNothing:    dw MsgNothing, 0, 0, 0
MsgGrpNoNpc:      dw MsgNoNpc, 0, 0, 0
MsgGrpUseTorch:   dw MsgUseTorch, 0, 0, 0
MsgGrpNoTorch:    dw MsgNoTorch, 0, 0, 0
MsgGrpRemira:     dw MsgCastRemira, 0, 0, 0
MsgGrpHoimi:      dw MsgCastHoimi, 0, 0, 0
MsgGrpRura:       dw MsgCastRura, 0, 0, 0
MsgGrpTohero:     dw MsgCastTohero, 0, 0, 0
MsgGrpStatus:     dw MsgStatus1, MsgStatus2, MsgStatus3, 0
MsgGrpSpd0:       dw MsgSpeed0, 0, 0, 0
MsgGrpSpd1:       dw MsgSpeed1, 0, 0, 0
MsgGrpSpd2:       dw MsgSpeed2, 0, 0, 0
MsgGrpSpd3:       dw MsgSpeed3, 0, 0, 0
MsgGrpCheatDark0: dw MsgCheatDark0, 0, 0, 0
MsgGrpCheatDark1: dw MsgCheatDark1, 0, 0, 0
MsgGrpCheatCarry: dw MsgCheatCarry, 0, 0, 0
MsgGrpCheatWarp:  dw MsgCheatWarp, 0, 0, 0
MsgGrpCheatFull:  dw MsgCheatFull, 0, 0, 0

    INCLUDE "assets/dq1_shop_strings.inc"
