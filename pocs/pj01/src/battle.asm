; =============================================================================
; battle.asm - Chapters 1 & 2 Menus, Shops, Inn & Window-in-Window Battle (Bank 1)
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
    jr z, .pressed
    in a, (0xAA)
    and 0xF0
    or 5
    out (0xAA), a
    in a, (0xA9)
    bit 5, a
    jr z, .pressed
    xor a
    ret
.pressed:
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
; Field Command Menu (2x3: TALK / SPELL / STATUS / SEARCH / ITEM / EQUIP)
; =============================================================================
OpenFieldMenu:
    ld a, 3
    call SoundPlaySfx
    xor a
    ld (VarMenuCursor), a
    call WaitKeysRelease

.menu_loop:
    call DrawFieldMenu
.wait_input:
    call WaitVSync
    call SoundUpdate
    call ReadCancelKey
    jr nz, .close_menu
    call ReadInputRow8
    or a
    jr z, .wait_input

    bit 0, a
    jr nz, .select_item
    bit 5, a
    jr nz, .mv_v
    bit 6, a
    jr nz, .mv_v
    bit 4, a
    jr nz, .mv_left
    bit 7, a
    jr nz, .mv_right
    jr .wait_input

.mv_v:
    ld a, (VarMenuCursor)
    cp 3
    jr c, .to_bot
    sub 3
    jr .upd_cur
.to_bot:
    add a, 3
    jr .upd_cur
.mv_left:
    ld a, (VarMenuCursor)
    or a
    jr z, .w_l
    cp 3
    jr z, .w_l
    dec a
    jr .upd_cur
.w_l:
    add a, 2
    jr .upd_cur
.mv_right:
    ld a, (VarMenuCursor)
    cp 2
    jr z, .w_r
    cp 5
    jr z, .w_r
    inc a
    jr .upd_cur
.w_r:
    sub 2
.upd_cur:
    ld (VarMenuCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .menu_loop

.close_menu:
    call WaitKeysRelease
    call UiClearMsgBoth
    ret

.select_item:
    call WaitKeysRelease
    ld a, (VarMenuCursor)
    or a
    jr z, .cmd_talk
    dec a
    jr z, .cmd_spell
    dec a
    jr z, .cmd_status
    dec a
    jr z, .cmd_search
    dec a
    jr z, .cmd_item
    jr .cmd_equip

.cmd_talk:
    jp HandleInspect

.cmd_status:
    ld hl, MsgStatusDetail
    jp UiShowMessage4

.cmd_equip:
    ld hl, MsgEquipDetail
    jp UiShowMessage4

.cmd_spell:
    xor a
    call OpenSpellSubmenu
    or a
    jp z, .menu_loop
    ret

.cmd_item:
    xor a
    call OpenItemSubmenu
    or a
    jp z, .menu_loop
    ret

.cmd_search:
    jp HandleInspect

DrawFieldMenu:
    call UiClearMsgBoth
    ld hl, StrMenuTitle
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStrBoth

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
    ld b, 8
    or a
    jr z, .x_ok
    ld b, 88
    dec a
    jr z, .x_ok
    ld b, 168
.x_ok:
    ld a, c
    or a
    ld c, 178
    jr z, .y_ok
    ld c, 192
.y_ok:
    ld a, (VarMenuCursor)
    cp d
    jr nz, .not_sel
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, '>'
    call UiDrawCharBoth
    pop bc
    ld a, 1
    jr .pr_lbl
.not_sel:
    xor a
.pr_lbl:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, FieldMenuLabels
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
    cp 6
    jr nz, .lp
    ret

; =============================================================================
; LINDEN TOWN Facilities: INN, ITEM SHOP, ARMORY (Tier 1 & Ch2 Tier 2)
; =============================================================================
RunMenu2x2:
    ld (VarSubDrawPtr), hl
    xor a
    ld (VarSubCursor), a
    call WaitKeysRelease
.m2_lp:
    ld hl, (VarSubDrawPtr)
    call .m2_call
.m2_wait:
    call WaitVSync
    call SoundUpdate
    call ReadCancelKey
    jr nz, .m2_can
    call ReadInputRow8
    or a
    jr z, .m2_wait
    bit 0, a
    jr nz, .m2_ok
    bit 4, a
    jr nz, .m2_lr
    bit 7, a
    jr nz, .m2_lr
    bit 5, a
    jr nz, .m2_ud
    bit 6, a
    jr nz, .m2_ud
    jr .m2_wait
.m2_lr:
    ld a, (VarSubCursor)
    xor 1
    jr .m2_mv
.m2_ud:
    ld a, (VarSubCursor)
    xor 2
.m2_mv:
    ld (VarSubCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .m2_lp
.m2_can:
    call WaitKeysRelease
    ld a, 0xFF
    ret
.m2_ok:
    call WaitKeysRelease
    ld a, (VarSubCursor)
    ret
.m2_call:
    jp (hl)

TrySpendGold:
    ld hl, (VarGold)
    or a
    sbc hl, de
    ret c
    ld (VarGold), hl
    ret

; --- INN (10G) ---
OpenInnMenu:
    ld hl, DrawInnMenu
    call RunMenu2x2
    cp 0
    jr nz, .inn_bye
    ld de, 10
    call TrySpendGold
    jr c, .inn_poor
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    xor a
    ld (VarPoisoned), a
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgInnRested
    jp UiShowMessage4
.inn_poor:
    ld a, 2
    call SoundPlaySfx
    ld hl, MsgNoGold
    jp UiShowMessage4
.inn_bye:
    ld hl, MsgShopBye
    jp UiShowMessage4

DrawInnMenu:
    call UiClearMsgBoth
    ld hl, StrInnTitle
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStrBoth
    ld hl, InnLabels
    jp Draw4GridLabels

; --- ITEM SHOP ---
OpenItemShopMenu:
    ld hl, DrawItemShopMenu
    call RunMenu2x2
    cp 0xFF
    jr z, .is_bye
    or a
    jr z, .buy_potn
    dec a
    jr z, .buy_anti
    dec a
    jr z, .buy_torch
    jr .buy_key
.buy_potn:
    ld de, 15
    ld hl, VarPotions
    jr .do_buy_item
.buy_anti:
    ld de, 20
    ld hl, VarAntidotes
    jr .do_buy_item
.buy_torch:
    ld de, 25
    ld hl, VarTorches
    jr .do_buy_item
.buy_key:
    ld de, 40
    ld hl, VarKeys
.do_buy_item:
    push hl
    call TrySpendGold
    pop hl
    jr c, .is_poor
    ld a, (hl)
    cp 9
    jr nc, .is_full
    inc (hl)
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgBoughtOk
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jr OpenItemShopMenu
.is_full:
    ld hl, (VarGold)
    add hl, de
    ld (VarGold), hl
    ld hl, MsgBagFull
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jr OpenItemShopMenu
.is_poor:
    ld a, 2
    call SoundPlaySfx
    ld hl, MsgNoGold
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jr OpenItemShopMenu
.is_bye:
    ld hl, MsgShopBye
    jp UiShowMessage4

DrawItemShopMenu:
    call UiClearMsgBoth
    ld hl, StrItemShopTitle
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStrBoth
    ld hl, ItemShopLabels
    jp Draw4GridLabels

; --- ARMORY (Tier 1 before DAWN SHARD / Tier 2 after DAWN SHARD) ---
OpenArmoryMenu:
    ld hl, DrawArmoryMenu
    call RunMenu2x2
    cp 0xFF
    jp z, .ar_bye
    cp 3
    jp z, .ar_bye
    ld b, a                 ; 0=weapon, 1=armor, 2=shield
    ld a, (VarShards)
    bit 0, a
    jr nz, .ar_tier2
    ; Tier 1 (IRON SWD 80G, SCALE MAIL 90G, IRON SHD 70G)
    ld a, b
    or a
    jr z, .t1_swd
    dec a
    jr z, .t1_arm
    ld a, (VarShdId)
    cp 1
    jp nc, .ar_owned
    ld de, 70
    call TrySpendGold
    jp c, .ar_poor
    ld a, 1
    ld (VarShdId), a
    jp .ar_done
.t1_swd:
    ld a, (VarWpnId)
    cp 1
    jp nc, .ar_owned
    ld de, 80
    call TrySpendGold
    jp c, .ar_poor
    ld a, 1
    ld (VarWpnId), a
    jp .ar_done
.t1_arm:
    ld a, (VarArmId)
    cp 1
    jr nc, .ar_owned
    ld de, 90
    call TrySpendGold
    jr c, .ar_poor
    ld a, 1
    ld (VarArmId), a
    jr .ar_done

.ar_tier2:
    ; Tier 2 (STEEL SWD 240G, PLATE ARM 260G, TOWER SHD 200G)
    ld a, b
    or a
    jr z, .t2_swd
    dec a
    jr z, .t2_arm
    ld a, (VarShdId)
    cp 2
    jr nc, .ar_owned
    ld de, 200
    call TrySpendGold
    jr c, .ar_poor
    ld a, 2
    ld (VarShdId), a
    jr .ar_done
.t2_swd:
    ld a, (VarWpnId)
    cp 2
    jr nc, .ar_owned
    ld de, 240
    call TrySpendGold
    jr c, .ar_poor
    ld a, 2
    ld (VarWpnId), a
    jr .ar_done
.t2_arm:
    ld a, (VarArmId)
    cp 2
    jr nc, .ar_owned
    ld de, 260
    call TrySpendGold
    jr c, .ar_poor
    ld a, 2
    ld (VarArmId), a
.ar_done:
    call RecalcStats
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgEquippedOk
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jp OpenArmoryMenu
.ar_owned:
    ld hl, MsgAlreadyOwn
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jp OpenArmoryMenu
.ar_poor:
    ld a, 2
    call SoundPlaySfx
    ld hl, MsgNoGold
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    jp OpenArmoryMenu
.ar_bye:
    ld hl, MsgShopBye
    jp UiShowMessage4

DrawArmoryMenu:
    call UiClearMsgBoth
    ld hl, StrArmoryTitle
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStrBoth
    ld a, (VarShards)
    bit 0, a
    ld hl, ArmoryLabels
    jr z, .ar_lbl_ok
    ld hl, ArmoryLabelsCh2
.ar_lbl_ok:
    ; fall through to Draw4GridLabels

Draw4GridLabels:
    ld (VarTmpTablePtr), hl
    ld d, 0
.g4_lp:
    push de
    ld a, d
    and 1
    ld b, 8
    jr z, .g4_x
    ld b, 130
.g4_x:
    ld a, d
    and 2
    ld c, 178
    jr z, .g4_y
    ld c, 192
.g4_y:
    ld a, (VarSubCursor)
    cp d
    jr nz, .g4_ns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, '>'
    call UiDrawCharBoth
    pop bc
    ld a, 1
    jr .g4_pr
.g4_ns:
    xor a
.g4_pr:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, (VarTmpTablePtr)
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
    jr nz, .g4_lp
    ret

; =============================================================================
; 2x3 Submenu Navigator (ITEM & SPELL)
; =============================================================================
RunSubmenu2x3:
    ld (VarSubDrawPtr), hl
    xor a
    ld (VarSubCursor), a
    call WaitKeysRelease
.sub_lp:
    ld hl, (VarSubDrawPtr)
    call .call_hl
.sub_wait:
    call WaitVSync
    call SoundUpdate
    call ReadCancelKey
    jr nz, .sub_cancel
    call ReadInputRow8
    or a
    jr z, .sub_wait
    bit 0, a
    jr nz, .sub_ok
    bit 4, a
    jr nz, .sub_lr
    bit 7, a
    jr nz, .sub_lr
    bit 5, a
    jr nz, .sub_up
    bit 6, a
    jr nz, .sub_dn
    jr .sub_wait
.sub_lr:
    ld a, (VarSubCursor)
    xor 1
    jr .sub_mv
.sub_up:
    ld a, (VarSubCursor)
    sub 2
    jr nc, .sub_mv
    add a, 6
    jr .sub_mv
.sub_dn:
    ld a, (VarSubCursor)
    add a, 2
    cp 6
    jr c, .sub_mv
    sub 6
.sub_mv:
    ld (VarSubCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .sub_lp
.sub_cancel:
    call WaitKeysRelease
    ld a, 0xFF
    ret
.sub_ok:
    call WaitKeysRelease
    ld a, (VarSubCursor)
    ret
.call_hl:
    jp (hl)

; --- ITEM Submenu ---
OpenItemSubmenu:
    ld (VarInBattleSub), a
    ld hl, DrawItemSubmenu
    call RunSubmenu2x3
    cp 0xFF
    jr nz, .exec_item
    xor a
    ret
.exec_item:
    ld e, a
    ld d, 0
    ld hl, VarPotions
    add hl, de
    ld a, (hl)
    or a
    jr nz, .has_item
    ld hl, MsgNoneLeft
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    ld a, (VarInBattleSub)
    jr OpenItemSubmenu
.has_item:
    ld a, e
    or a
    jr z, .it_potion
    dec a
    jr z, .it_hipot
    dec a
    jr z, .it_ether
    dec a
    jr z, .it_anti
    dec a
    jr z, .it_torch
    jp .it_key
.it_potion:
    dec (hl)
    ld a, 40
    call ApplyHeroHeal
    ld a, 5
    call SoundPlaySfx
    call UiUpdateDynamicStats
    ld hl, MsgUsePotion
    call UiShowMessage4
    ld a, 1
    ret
.it_hipot:
    dec (hl)
    ld a, 120
    call ApplyHeroHeal
    ld a, 5
    call SoundPlaySfx
    call UiUpdateDynamicStats
    ld hl, MsgUseHiPot
    call UiShowMessage4
    ld a, 1
    ret
.it_ether:
    dec (hl)
    ld a, 25
    call ApplyHeroMp
    ld a, 5
    call SoundPlaySfx
    call UiUpdateHpMp
    ld hl, MsgUseEther
    call UiShowMessage4
    ld a, 1
    ret
.it_anti:
    dec (hl)
    xor a
    ld (VarPoisoned), a
    ld a, 5
    call SoundPlaySfx
    call UiUpdateStateText
    ld hl, MsgUseAnti
    call UiShowMessage4
    ld a, 1
    ret
.it_torch:
    ld a, (VarInBattleSub)
    or a
    jr nz, .not_in_battle
    dec (hl)
    ld a, 100
    ld (VarTorchSteps), a
    ld a, 5
    call SoundPlaySfx
    call UiUpdateDynamicStats
    call MapDrawViewportFull
    ld hl, MsgUseTorch
    call UiShowMessage4
    ld a, 1
    ret
.it_key:
    ld a, (VarInBattleSub)
    or a
    jr nz, .not_in_battle
    call TryUnlockFrontDoor
    or a
    jr nz, .key_ok
    ld hl, MsgNoDoorHere
    call UiShowMessage4
.key_ok:
    ld a, 1
    ret
.not_in_battle:
    ld hl, MsgCantBattle
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    ld a, (VarInBattleSub)
    jp OpenItemSubmenu

DrawItemSubmenu:
    call UiClearMsgBoth
    ld hl, StrItemTitle
    ld b, 8
    ld c, 160
    ld a, 1
    call UiPrintStrBoth
    ld d, 0
.ilp:
    push de
    ld a, d
    and 1
    ld b, 8
    jr z, .ix
    ld b, 130
.ix:
    ld a, d
    srl a
    ld c, a
    add a, a
    add a, c
    add a, a
    add a, a
    add a, 172
    ld c, a
    ld a, (VarSubCursor)
    cp d
    jr nz, .ins
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, '>'
    call UiDrawCharBoth
    pop bc
    ld a, 1
    jr .ipr
.ins:
    xor a
.ipr:
    push af
    push bc
    ld l, d
    ld h, 0
    add hl, hl
    ld de, ItemSubLabels
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    pop bc
    pop af
    push af
    push bc
    push af
    ld a, b
    add a, 8
    ld b, a
    pop af
    call UiPrintStrBoth
    pop bc
    pop af
    push af
    ld a, b
    add a, 68
    ld b, a
    pop af
    pop de
    push de
    push bc
    push af
    ld e, d
    ld d, 0
    ld hl, VarPotions
    add hl, de
    ld a, (hl)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    pop af
    pop bc
    ld hl, Buf2Str
    call UiPrintStrBoth
    pop de
    inc d
    ld a, d
    cp 6
    jr nz, .ilp
    ret

; --- SPELL Submenu ---
OpenSpellSubmenu:
    ld (VarInBattleSub), a
    ld hl, DrawSpellSubmenu
    call RunSubmenu2x3
    cp 0xFF
    jr nz, .chk_spell
    xor a
    ret
.chk_spell:
    ld e, a
    ld d, 0
    ld hl, SpellReqLv
    add hl, de
    ld b, (hl)
    ld a, (VarLv)
    cp b
    jr nc, .chk_mp
    ld hl, MsgNotLearned
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    ld a, (VarInBattleSub)
    jr OpenSpellSubmenu
.chk_mp:
    ld hl, SpellMpCost
    add hl, de
    ld b, (hl)
    ld a, (VarMp)
    cp b
    jr nc, .cast_ok
    ld hl, MsgNoMp
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    ld a, (VarInBattleSub)
    jr OpenSpellSubmenu
.cast_ok:
    ld a, (VarInBattleSub)
    or a
    jr nz, .spend_mp
    ld a, e
    cp 1
    jr z, .only_battle
    cp 3
    jr z, .only_battle
    cp 4
    jr z, .only_battle
    jr .spend_mp
.only_battle:
    ld hl, MsgOnlyBattle
    call UiShowMessage4
    ld b, 25
    call WaitFrames
    ld a, (VarInBattleSub)
    jp OpenSpellSubmenu
.spend_mp:
    ld a, (VarMp)
    sub b
    ld (VarMp), a
    call UiUpdateHpMp
    ld a, e
    or a
    jr z, .sp_heal
    dec a
    jr z, .sp_spark
    dec a
    jr z, .sp_cure
    dec a
    jr z, .sp_ward
    dec a
    jr z, .sp_blaze
    jr .sp_mend
.sp_heal:
    ld a, (VarLv)
    add a, a
    add a, 30
    call ApplyHeroHeal
    ld a, 5
    call SoundPlaySfx
    call UiUpdateHpMp
    ld hl, MsgCastHeal
    call UiShowMessage4
    ld a, 1
    ret
.sp_spark:
    ld a, (VarLv)
    add a, 22
    ld (VarLastDmg), a
    ld a, 2
    ret
.sp_cure:
    xor a
    ld (VarPoisoned), a
    ld a, 5
    call SoundPlaySfx
    call UiUpdateStateText
    ld hl, MsgCastCure
    call UiShowMessage4
    ld a, 1
    ret
.sp_ward:
    ld a, 1
    ld (VarWardActive), a
    ld a, 5
    call SoundPlaySfx
    call UiUpdateStateText
    ld hl, MsgCastWard
    call UiShowMessage4
    ld a, 1
    ret
.sp_blaze:
    ld a, (VarLv)
    add a, a
    add a, 55
    ld (VarLastDmg), a
    ld a, 2
    ret
.sp_mend:
    ld a, (VarLv)
    ld b, a
    add a, a
    add a, b
    add a, 110
    call ApplyHeroHeal
    ld a, 5
    call SoundPlaySfx
    call UiUpdateHpMp
    ld hl, MsgCastMend
    call UiShowMessage4
    ld a, 1
    ret

DrawSpellSubmenu:
    call UiClearMsgBoth
    ld hl, StrSpellTitle
    ld b, 8
    ld c, 160
    ld a, 1
    call UiPrintStrBoth
    ld d, 0
.slp:
    push de
    ld a, d
    and 1
    ld b, 8
    jr z, .sx
    ld b, 130
.sx:
    ld a, d
    srl a
    ld c, a
    add a, a
    add a, c
    add a, a
    add a, a
    add a, 172
    ld c, a
    ld a, (VarSubCursor)
    cp d
    jr nz, .sns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, '>'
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
    ld de, SpellSubLabels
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
    cp 6
    jr nz, .slp
    ret

; =============================================================================
; Window in Window Battle System (Chapters 1 & 2: 12 Enemies incl. 4 Bosses)
; =============================================================================
StartBattle:
    ld (VarEnemyId), a
    xor a
    ld (VarDisplayPage), a
    ld e, 0x1F
    ld a, 2
    call VdpWriteReg
    xor a
    ld (VarWardActive), a
    call UiUpdateStateText

    ; Load 9-byte enemy record (dw HP, db ATK, DEF, EXP, GOLD, FLAGS, SIZE, BANK)
    ld a, (VarEnemyId)
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld e, a
    ld d, 0
    add hl, de
    ld de, EnemyStatsTbl
    add hl, de
    ld a, (hl)
    ld (VarEnemyHp), a
    inc hl
    ld a, (hl)
    ld (VarEnemyHp + 1), a
    inc hl
    ld a, (hl)
    ld (VarEnemyAtk), a
    inc hl
    ld a, (hl)
    ld (VarEnemyDef), a
    inc hl
    ld a, (hl)
    ld (VarEnemyExp), a
    inc hl
    ld a, (hl)
    ld (VarEnemyGold), a
    inc hl
    ld a, (hl)
    ld (VarEnemyFlags), a
    inc hl
    ld a, (hl)
    ld (VarEnemySize), a
    inc hl
    ld a, (hl)
    ld (VarEnemyBank), a

    xor a
    ld hl, 0x7600
    call VdpSetWriteAddr
    ld a, 0xD8
    out (VDP_DATA), a

    call BattleWipeIn
    call BattleUploadAssets
    call BattleDrawBg
    call BattleDrawMonster

    ld a, (VarEnemyId)
    add a, a
    ld e, a
    ld d, 0
    ld hl, EnemyEncMsgs
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    call UiShowMessage4
    ld b, 35
    call WaitFrames

.battle_turn:
    xor a
    ld (VarBattleCursor), a
.cmd_loop:
    call DrawBattleMenu
.cmd_wait:
    call WaitVSync
    call SoundUpdate
    ld a, (VarCheatMode)
    or a
    jr z, .cw_no_f2
    call ReadInputRow6
    bit 6, a
    jr z, .cw_no_f2
    call WaitKeysRelease
    jp .enemy_defeated
.cw_no_f2:
    call ReadInputRow8
    or a
    jr z, .cmd_wait
    bit 0, a
    jr nz, .cmd_exec
    bit 5, a
    jr nz, .b_updown
    bit 6, a
    jr nz, .b_updown
    bit 4, a
    jr nz, .b_leftright
    bit 7, a
    jr nz, .b_leftright
    jr .cmd_wait
.b_updown:
    ld a, (VarBattleCursor)
    xor 2
    jr .b_cur
.b_leftright:
    ld a, (VarBattleCursor)
    xor 1
.b_cur:
    ld (VarBattleCursor), a
    ld a, 1
    call SoundPlaySfx
    call WaitKeysRelease
    jr .cmd_loop

.cmd_exec:
    call WaitKeysRelease
    ld a, (VarBattleCursor)
    or a
    jr z, .act_fight
    dec a
    jp z, .act_spell
    dec a
    jp z, .act_item
    jp .act_run

; --- FIGHT ---
.act_fight:
    call NextRand
    and 0x0F
    jr nz, .norm_hit
    call NextRand
    and 0x03
    ld b, a
    ld a, (VarStr)
    add a, b
    ld (VarLastDmg), a
    ld hl, MsgCritHit
    jr .apply_p_dmg
.norm_hit:
    ld a, (VarEnemyDef)
    srl a
    ld b, a
    ld a, (VarStr)
    sub b
    jr nc, .ok_min
    ld a, 1
.ok_min:
    or a
    jr nz, .ok_min2
    inc a
.ok_min2:
    ld b, a
    call NextRand
    and 0x03
    dec a
    add a, b
    jp p, .pos_dmg
    ld a, 1
.pos_dmg:
    or a
    jr nz, .ok_d
    inc a
.ok_d:
    ld (VarLastDmg), a
    ld hl, MsgHeroAttack

.apply_p_dmg:
    push hl
    ld a, 3
    call SoundPlaySfx
    call BattleBlinkEnemy
    pop hl
    call BattleShowDmgMsg

    ld hl, (VarEnemyHp)
    ld a, (VarLastDmg)
    ld e, a
    ld d, 0
    or a
    sbc hl, de
    jp z, .enemy_defeated
    jp c, .enemy_defeated
    ld (VarEnemyHp), hl
    jp .enemy_turn

; --- SPELL ---
.act_spell:
    ld a, 1
    call OpenSpellSubmenu
    or a
    jp z, .battle_turn
    cp 2
    jr z, .spell_atk
    ld b, 30
    call WaitFrames
    jp .enemy_turn
.spell_atk:
    ld hl, MsgCastAtkSpell
    jr .apply_p_dmg

; --- ITEM ---
.act_item:
    ld a, 1
    call OpenItemSubmenu
    or a
    jp z, .battle_turn
    ld b, 30
    call WaitFrames
    jp .enemy_turn

; --- RUN ---
.act_run:
    ld a, (VarEnemyFlags)
    bit 1, a
    jr nz, .run_boss
    call NextRand
    and 0x03
    jr z, .run_fail
    ld a, 1
    call SoundPlaySfx
    ld hl, MsgRunOk
    call UiShowMessage4
    ld b, 30
    call WaitFrames
    jp .exit_battle
.run_boss:
    ld hl, MsgNoFleeBoss
    call UiShowMessage4
    ld b, 30
    call WaitFrames
    jp .battle_turn
.run_fail:
    ld hl, MsgRunFail
    call UiShowMessage4
    ld b, 30
    call WaitFrames

; --- ENEMY TURN ---
.enemy_turn:
    ld a, (VarDef)
    srl a
    ld b, a
    ld a, (VarEnemyAtk)
    sub b
    jr nc, .e_ok
    ld a, 1
.e_ok:
    or a
    jr nz, .e_ok2
    inc a
.e_ok2:
    ld b, a
    call NextRand
    and 0x03
    dec a
    add a, b
    jp p, .e_pos
    ld a, 1
.e_pos:
    or a
    jr nz, .e_nz
    inc a
.e_nz:
    ; Boss special elemental attack (+33% damage, 25% chance if flags bit 5 set)
    ld hl, MsgEnemyAttack
    ld c, a
    ld a, (VarEnemyFlags)
    bit 5, a
    ld a, c
    jr z, .chk_ward
    call NextRand
    and 0x03
    ld a, c
    jr nz, .chk_ward
    ld hl, MsgEnemySpecial
    ld a, (VarShdId)
    cp 3                    ; AEGIS SHLD blocks elemental surge!
    ld a, c
    jr z, .chk_ward
    ld b, a
    srl b
    srl b
    add a, b
.chk_ward:
    ld b, a
    ld a, (VarWardActive)
    or a
    ld a, b
    jr z, .no_ward
    srl b
    srl b
    sub b
    jr nz, .no_ward
    inc a
.no_ward:
    ld (VarLastDmg), a

    push hl
    ld a, 4
    call SoundPlaySfx
    call BattleFlashRed
    pop hl
    call BattleShowDmgMsg

    ld a, (VarEnemyFlags)
    bit 0, a
    jr z, .no_e_pois
    ld a, (VarPoisoned)
    or a
    jr nz, .no_e_pois
    call NextRand
    and 0x03
    jr nz, .no_e_pois
    ld a, 1
    ld (VarPoisoned), a
    call UiUpdateStateText
.no_e_pois:

    ld hl, (VarHp)
    ld a, (VarLastDmg)
    ld e, a
    ld d, 0
    or a
    sbc hl, de
    jr z, .hero_fallen
    jr c, .hero_fallen
    ld (VarHp), hl
    call UiUpdateHpMp
    ld b, 30
    call WaitFrames
    jp .battle_turn

; --- DEFEAT SEQUENCE ---
.hero_fallen:
    ld hl, 0
    ld (VarHp), hl
    call UiUpdateHpMp
    call SoundMuteBgm
    ld a, 6
    call SoundPlaySfx
    ld d, 0x40
    ld e, 0x00
    call VdpSetPal1
    call BattleDefeatCurtain
    ld d, 0x20
    ld e, 0x00
    call VdpSetPal1
    ld hl, StrYouFallen
    ld b, 30
    ld c, 70
    ld a, 1
    call UiPrintStrBoth
    ld hl, MsgHeroFallen
    call UiShowMessage4
    ld b, 48
.def_w:
    push bc
    call WaitVSync
    call SoundUpdate
    call SoundMuteBgm
    pop bc
    djnz .def_w
    call WaitKeysRelease
.def_sp:
    call WaitVSync
    call ReadInputRow8
    bit 0, a
    jr z, .def_sp
    call WaitKeysRelease
    ld d, 0x01
    ld e, 0x00
    call VdpSetPal1

    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    xor a
    ld (VarPoisoned), a
    ld a, 0
    call MapLoadById
    call UiUpdateAreaHeader
    ld a, 15
    ld (VarPlayerX), a
    ld a, 17
    ld (VarPlayerY), a
    call UiUpdateDynamicStats
    jp .exit_battle

; --- VICTORY & LEVEL UP ---
.enemy_defeated:
    ld hl, 0
    ld (VarEnemyHp), hl
    call BattleDrawBg
    ld a, 5
    call SoundPlaySfx

    ld a, (VarEnemyExp)
    ld e, a
    ld d, 0
    ld hl, (VarExp)
    add hl, de
    ld (VarExp), hl

    ld a, (VarEnemyGold)
    ld e, a
    ld hl, (VarGold)
    add hl, de
    ld (VarGold), hl

    ld hl, MsgVictory
    call UiShowMessage4
    ld b, 45
    call WaitFrames

    ld a, (VarEnemyFlags)
    bit 1, a
    jp z, .chk_lv
    ld a, (VarEnemyId)
    cp 4
    jr z, .boss_warden
    cp 7
    jr z, .boss_wyrm
    cp 10
    jr z, .boss_witch
    cp 11
    jr z, .boss_crypt
    ; Final Boss: MALAKOR (14) -> ENDING!
    ld hl, MsgMalakorDef
    call UiShowMessage4
    ld b, 90
    call WaitFrames
    jp ShowEndingScreen
.boss_crypt:
    ld a, (VarFlags2)
    or 0x40
    ld (VarFlags2), a
    ld b, 15
    ld c, 10
    ld a, 0x05
    call MapSetTileAt
    ld hl, MsgCryptLordDef
    jr .boss_msg
.boss_warden:
    ld a, (VarFlags)
    or 0x40
    ld (VarFlags), a
    ld a, (VarShards)
    or 1
    ld (VarShards), a
    call UiUpdateShards
    ld b, 15
    ld c, 7
    ld a, 0x05
    call MapSetTileAt
    ld hl, MsgDawnShardGot
    jr .boss_msg
.boss_wyrm:
    ld a, (VarFlags2)
    or 0x04
    ld (VarFlags2), a
    ld a, (VarShards)
    or 2
    ld (VarShards), a
    call UiUpdateShards
    ld b, 15
    ld c, 7
    ld a, 0x05
    call MapSetTileAt
    ld hl, MsgNoonShardGot
    jr .boss_msg
.boss_witch:
    ld a, (VarFlags2)
    or 0x10
    ld (VarFlags2), a
    ld a, (VarShards)
    or 4
    ld (VarShards), a
    call UiUpdateShards
    ld b, 15
    ld c, 7
    ld a, 0x05
    call MapSetTileAt
    ld hl, MsgDuskShardGot
.boss_msg:
    push hl
    ld a, 5
    call SoundPlaySfx
    pop hl
    call UiShowMessage4
    ld b, 80
    call WaitFrames

.chk_lv:
    ld a, (VarLv)
    cp 15
    jr nc, .done_lv
    dec a
    add a, a
    ld e, a
    ld d, 0
    ld hl, LvExpReqTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld hl, (VarExp)
    or a
    sbc hl, de
    jr c, .done_lv
    ; Level Up!
    ld a, (VarLv)
    inc a
    ld (VarLv), a
    dec a
    add a, a
    ld e, a
    ld d, 0
    ld hl, LvMaxHpTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld a, (VarFlags2)
    bit 7, a
    jr z, .no_elix
    ld bc, 30
    add hl, bc
.no_elix:
    ld (VarMaxHp), hl
    ld (VarHp), hl
    ld a, (VarLv)
    dec a
    ld e, a
    ld d, 0
    ld hl, LvMaxMpTbl
    add hl, de
    ld l, (hl)
    ld h, 0
    ld (VarMaxMp), hl
    ld (VarMp), hl
    call RecalcStats
    ld a, 5
    call SoundPlaySfx
    ld hl, MsgLevelUpGen
    call UiShowMessage4
    ld b, 50
    call WaitFrames
    jr .chk_lv
.done_lv:
    call UiUpdateDynamicStats

.exit_battle:
    xor a
    ld (VarWardActive), a
    call UiUpdateStateText
    call MapDrawViewportFull
    call HeroInitSprites
    call UiClearMsgBoth
    call WaitKeysRelease
    ret

; -----------------------------------------------------------------------------
; Battle Helpers
; -----------------------------------------------------------------------------
WaitFrames:
    push bc
.wf:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .wf
    pop bc
    ret

BattleDefeatCurtain:
    ld hl, 0
    ld b, 13
.cur_lp:
    push bc
    push hl
    ld de, 0
    ld (RamVdpCmd + 0), de
    ld (RamVdpCmd + 2), hl
    ld de, 168
    ld (RamVdpCmd + 4), de
    ld de, 12
    ld (RamVdpCmd + 6), de
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    call WaitVSync
    call SoundUpdate
    call SoundMuteBgm
    call WaitVSync
    call SoundUpdate
    call SoundMuteBgm
    pop hl
    ld de, 12
    add hl, de
    pop bc
    djnz .cur_lp
    ret

BattleWipeIn:
    ld de, WipeRects
    ld b, 4
.w_lp:
    push bc
    ld hl, RamVdpCmd
    ld bc, 8
    ex de, hl
    ldir
    ex de, hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    push de
    ld hl, RamVdpCmd
    call VdpHMMV
    ld b, 3
    call WaitFrames
    pop de
    pop bc
    djnz .w_lp
    ret

WipeRects:
    dw 0, 0, 168, 38
    dw 0, 118, 168, 38
    dw 0, 38, 168, 40
    dw 0, 78, 168, 40

; Upload active battle BG (bits 2-4 = 0..4: PLAINS/DUNGEON/CAVERN/TOWER/CITADEL)
BattleUploadAssets:
    ld a, (VarEnemyFlags)
    rrca
    rrca
    and 0x07
    ld e, a
    ld d, 0
    ld hl, BgBankTbl
    add hl, de
    ld a, (hl)
    ld (VarCurAssetBank), a
    ld hl, 0xA000
    ld (VarCurAssetPtr), hl

    ld de, 832
    ld b, 148
.bg_line:
    push bc
    push de
    ex de, hl
    ld bc, 512
    or a
    sbc hl, bc
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld a, 1
    call VdpSetWriteAddr

    ld b, 80
.bg_byte:
    ld a, (VarCurAssetBank)
    ld (0x7800), a
    ld hl, (VarCurAssetPtr)
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    ld a, h
    cp 0xC0
    jr nz, .no_wrap
    ld hl, 0xA000
    ld a, (VarCurAssetBank)
    inc a
    ld (VarCurAssetBank), a
.no_wrap:
    ld (VarCurAssetPtr), hl
    djnz .bg_byte

    pop de
    inc de
    pop bc
    djnz .bg_line

    ld a, (VarEnemyBank)
    ld (0x7800), a
    ld a, (VarEnemyId)
    add a, a
    ld e, a
    ld d, 0
    ld hl, EnemyPtrTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)

    ld a, (VarEnemySize)
    ld b, a
    srl a
    ld c, a
    ld hl, 832
.mon_line:
    push bc
    push de
    push hl
    ld de, 512
    or a
    sbc hl, de
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, 80
    add hl, de
    ld a, 1
    call VdpSetWriteAddr
    pop hl
    pop de
    pop bc
    push bc
    push hl
    ld b, c
.mon_b:
    ld a, (de)
    out (VDP_DATA), a
    inc de
    djnz .mon_b
    pop hl
    inc hl
    pop bc
    djnz .mon_line
    ret

BgBankTbl: db 3, 5, 9, 11, 17

BattleDrawBg:
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 832
    ld (RamVdpCmd + 2), hl
    ld hl, 4
    ld (RamVdpCmd + 4), hl
    ld hl, 4
    ld (RamVdpCmd + 6), hl
    ld hl, 160
    ld (RamVdpCmd + 8), hl
    ld hl, 148
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

BattleSetupMonCoords:
    ld a, (VarEnemySize)
    cp 64
    jr z, .sz64
    cp 80
    jr z, .sz80
    ld hl, 36
    ld (RamVdpCmd + 4), hl
    ld hl, 26
    ld (RamVdpCmd + 6), hl
    ld hl, 96
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    ret
.sz80:
    ld hl, 44
    ld (RamVdpCmd + 4), hl
    ld hl, 34
    ld (RamVdpCmd + 6), hl
    ld hl, 80
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    ret
.sz64:
    ld hl, 52
    ld (RamVdpCmd + 4), hl
    ld hl, 42
    ld (RamVdpCmd + 6), hl
    ld hl, 64
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    ret

BattleDrawMonster:
    ld hl, 160
    ld (RamVdpCmd + 0), hl
    ld hl, 832
    ld (RamVdpCmd + 2), hl
    call BattleSetupMonCoords
    jp VdpLMMM_Buf

BattleEraseMonsterRect:
    call BattleSetupMonCoords
    ld hl, (RamVdpCmd + 4)
    ld de, 4
    or a
    sbc hl, de
    ld (RamVdpCmd + 0), hl
    ld hl, (RamVdpCmd + 6)
    ld de, 832 - 4
    add hl, de
    ld (RamVdpCmd + 2), hl
    jp VdpHMMM_Buf

BattleBlinkEnemy:
    ld b, 3
.bl_lp:
    push bc
    call BattleEraseMonsterRect
    ld b, 2
    call WaitFrames
    call BattleDrawMonster
    ld b, 2
    call WaitFrames
    pop bc
    djnz .bl_lp
    ret

BattleFlashRed:
    ld d, 0x61
    ld e, 0x01
    call VdpSetPal1
    ld b, 2
    call WaitFrames
    ld d, 0x01
    ld e, 0x00
    jp VdpSetPal1

DrawBattleMenu:
    call UiClearMsgBoth
    ld a, (VarEnemyId)
    add a, a
    ld e, a
    ld d, 0
    ld hl, EnemyPromptTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStrBoth

    ld d, 0
.blp:
    push de
    ld a, d
    and 1
    ld b, 16
    jr z, .bx
    ld b, 128
.bx:
    ld a, d
    and 2
    ld c, 180
    jr z, .by
    ld c, 194
.by:
    ld a, (VarBattleCursor)
    cp d
    jr nz, .bns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, '>'
    call UiDrawCharBoth
    pop bc
    ld a, 1
    jr .bpr
.bns:
    xor a
.bpr:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, BattleCmdLabels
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
    jr nz, .blp
    ret

BattleShowDmgMsg:
    push hl
    call UiClearMsgBoth
    pop hl
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStrBoth
    ld a, (VarLastDmg)
    ld de, Buf2Str
    call UiFmt2
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 8
    ld c, 174
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrDmgSuffix
    ld b, 26
    ld c, 174
    xor a
    jp UiPrintStrBoth

ApplyHeroHeal:
    ld e, a
    ld d, 0
    ld hl, (VarHp)
    add hl, de
    ld de, (VarMaxHp)
    or a
    sbc hl, de
    jr nc, .cap
    add hl, de
    ld (VarHp), hl
    ret
.cap:
    ld (VarHp), de
    ret

ApplyHeroMp:
    ld e, a
    ld d, 0
    ld hl, (VarMp)
    add hl, de
    ld de, (VarMaxMp)
    or a
    sbc hl, de
    jr nc, .mcap
    add hl, de
    ld (VarMp), hl
    ret
.mcap:
    ld (VarMp), de
    ret

; =============================================================================
; Chapters 1 & 2 Data Tables & Strings (Bank 1)
; =============================================================================
; 9B/enemy: dw HP, db ATK, DEF, EXP, GOLD, FLAGS(b0=pois,b1=boss,b2-4=BG,b5=elem), SIZE, BANK
EnemyStatsTbl:
    dw  12 : db  6,  2,   5,   8, 0x00, 64,  4  ; 0: SLIME (Plains)
    dw  18 : db  9,  3,   9,  14, 0x00, 64,  4  ; 1: DIRE WOLF (Plains)
    dw  26 : db 13,  6,  16,  22, 0x04, 80,  6  ; 2: SKELETON (Dungeon)
    dw  34 : db 15,  7,  24,  30, 0x05, 80,  7  ; 3: BOG LURKER (Dungeon+Pois)
    dw  95 : db 20, 12,  80, 120, 0x06, 96,  7  ; 4: STONE WARDEN (Boss/Dungeon)
    dw  42 : db 22,  9,  34,  42, 0x09, 64, 10  ; 5: CAVE BAT (Cavern+Pois)
    dw  65 : db 28, 20,  52,  65, 0x08, 80, 12  ; 6: IRON GOLEM (Cavern)
    dw 180 : db 38, 18, 160, 220, 0x2A, 96, 13  ; 7: CINDER WYRM (Boss/Cavern/Fire)
    dw  48 : db 26, 12,  42,  55, 0x0C, 64, 10  ; 8: WISP (Tower)
    dw  72 : db 34, 18,  68,  85, 0x0C, 80, 13  ; 9: DARK KNIGHT (Tower)
    dw 165 : db 40, 16, 180, 240, 0x2E, 96, 14  ; 10: MIRAGE WITCH (Boss/Tower/Bolt)
    dw 240 : db 46, 24, 240, 250, 0x26, 96, 15  ; 11: CRYPT LORD (Boss/Dungeon/Cleave)
    dw 110 : db 44, 22, 110, 130, 0x11, 80, 18  ; 12: SHADOW FIEND (Citadel+Pois)
    dw 135 : db 48, 24, 145, 160, 0x10, 80, 19  ; 13: VOID WYVERN (Citadel)
    dw 420 : db 56, 28, 255, 255, 0x32, 96, 19  ; 14: MALAKOR (Final Boss/Citadel)

EnemyPtrTbl:
    dw MonSlimeData, MonWolfData, MonSkelData, MonLurkerData, MonWardenData
    dw MonBatData, MonGolemData, MonWyrmData, MonWispData, MonDKnightData
    dw MonWitchData, MonCryptLordData
    dw MonFiendData, MonWyvernData, MonMalakorData

LvExpReqTbl:
    dw 15, 45, 100, 190, 320, 500, 740, 1050, 1450, 1950, 2550, 3250, 4100, 5100
LvMaxHpTbl:
    dw 24, 32, 42, 54, 68, 82, 98, 115, 132, 150, 170, 192, 215, 240, 270
LvMaxMpTbl:
    db  6, 10, 14, 18, 24, 30, 36,  44,  52,  60,  70,  80,  92, 104, 120

FieldMenuLabels:
    dw StrM_Talk, StrM_Spell, StrM_Status, StrM_Search, StrM_Item, StrM_Equip
StrMenuTitle: db "COMMAND (SPACE:OK  X/ESC:BACK)", 0
StrM_Talk:    db "TALK", 0
StrM_Spell:   db "SPELL", 0
StrM_Status:  db "STATUS", 0
StrM_Search:  db "SEARCH", 0
StrM_Item:    db "ITEM", 0
StrM_Equip:   db "EQUIP", 0

StrInnTitle:      db "LINDEN INN: REST FOR 10 GOLD?", 0
InnLabels:        dw StrInnYes, StrInnNo, StrInnNo, StrInnNo
StrInnYes:        db "YES (10G)", 0
StrInnNo:         db "LEAVE", 0

StrItemShopTitle: db "ITEM SHOP (SPACE:BUY X:EXIT)", 0
ItemShopLabels:   dw StrIS1, StrIS2, StrIS3, StrIS4
StrIS1:           db "POTION   15G", 0
StrIS2:           db "ANTIDOTE 20G", 0
StrIS3:           db "TORCH    25G", 0
StrIS4:           db "IRON KEY 40G", 0

StrArmoryTitle:   db "ARMORY (SPACE:BUY  X:EXIT)", 0
ArmoryLabels:     dw StrAR1, StrAR2, StrAR3, StrAR4
StrAR1:           db "IRON SWD 80G", 0
StrAR2:           db "SCALEMAL 90G", 0
StrAR3:           db "IRON SHD 70G", 0
StrAR4:           db "LEAVE", 0
ArmoryLabelsCh2:  dw StrAR21, StrAR22, StrAR23, StrAR4
StrAR21:          db "STEELSWD240G", 0
StrAR22:          db "PLATEARM260G", 0
StrAR23:          db "TOWERSHD200G", 0

StrItemTitle: db "ITEM (SPACE:USE  X/ESC:BACK)", 0
ItemSubLabels:
    dw StrI_Potn, StrI_HiPot, StrI_Ether, StrI_Anti, StrI_Torch, StrI_Key
StrI_Potn:    db "POTION  x", 0
StrI_HiPot:   db "HI-POTN x", 0
StrI_Ether:   db "ETHER   x", 0
StrI_Anti:    db "ANTIDOTEx", 0
StrI_Torch:   db "TORCH   x", 0
StrI_Key:     db "IRON KEYx", 0

StrSpellTitle: db "SPELL (SPACE:CAST  X/ESC:BACK)", 0
SpellSubLabels:
    dw StrS_Heal, StrS_Spark, StrS_Cure, StrS_Ward, StrS_Blaze, StrS_Mend
StrS_Heal:    db "HEAL   3MP", 0
StrS_Spark:   db "SPARK  4MP", 0
StrS_Cure:    db "CURE   4MP", 0
StrS_Ward:    db "WARD   5MP", 0
StrS_Blaze:   db "BLAZE  8MP", 0
StrS_Mend:    db "MEND  10MP", 0
SpellReqLv:   db 2, 4, 6, 8, 10, 12
SpellMpCost:  db 3, 4, 4, 5, 8, 10

BattleCmdLabels:
    dw StrB_Fight, StrB_Spell, StrB_Item, StrB_Run
StrB_Fight:   db "FIGHT", 0
StrB_Spell:   db "SPELL", 0
StrB_Item:    db "ITEM", 0
StrB_Run:     db "RUN", 0

EnemyPromptTbl:
    dw StrP_0, StrP_1, StrP_2, StrP_3, StrP_4
    dw StrP_5, StrP_6, StrP_7, StrP_8, StrP_9, StrP_10, StrP_11
    dw StrP_12, StrP_13, StrP_14
StrP_0:  db "SLIME BLOCKS YOUR PATH!", 0
StrP_1:  db "DIRE WOLF SNARLS FIERCELY!", 0
StrP_2:  db "SKELETON RAISES ITS BLADE!", 0
StrP_3:  db "BOG LURKER DRIPS WITH VENOM!", 0
StrP_4:  db "STONE WARDEN GUARDS THE SHARD!", 0
StrP_5:  db "CAVE BAT SWOOPS FROM THE DARK!", 0
StrP_6:  db "IRON GOLEM CRACKS THE FLOOR!", 0
StrP_7:  db "CINDER WYRM ROARS IN FLAMES!", 0
StrP_8:  db "WISP PULSES WITH ARCANE COLD!", 0
StrP_9:  db "DARK KNIGHT POINTS ITS LANCE!", 0
StrP_10: db "MIRAGE WITCH WEAVES LIGHTNING!", 0
StrP_11: db "CRYPT LORD GUARDS THE SUNBLADE!", 0

EnemyEncMsgs:
    dw MsgEnc0, MsgEnc1, MsgEnc2, MsgEnc3, MsgEnc4
    dw MsgEnc5, MsgEnc6, MsgEnc7, MsgEnc8, MsgEnc9, MsgEnc10, MsgEnc11
    dw MsgEnc12, MsgEnc13, MsgEnc14
MsgEnc0:  dw .a, .b, 0, 0
.a: db "A BLUE SLIME EMERGED!", 0
.b: db "PREPARE FOR BATTLE!", 0
MsgEnc1:  dw .a, .b, 0, 0
.a: db "A DIRE WOLF LEAPT FROM BRUSH!", 0
.b: db "ITS FANGS GLEAM IN THE DUSK!", 0
MsgEnc2:  dw .a, .b, 0, 0
.a: db "A SKELETON WARRIOR APPEARED!", 0
.b: db "ITS EYES GLOW WITH MALICE!", 0
MsgEnc3:  dw .a, .b, 0, 0
.a: db "A BOG LURKER ROSE FROM MIRE!", 0
.b: db "BEWARE ITS TOXIC CLAWS!", 0
MsgEnc4:  dw .a, .b, 0, 0
.a: db "THE STONE WARDEN AWAKENS!", 0
.b: db "'NONE SHALL CLAIM DAWN SHARD!'", 0
MsgEnc5:  dw .a, .b, 0, 0
.a: db "A CAVE BAT DARTED AT YOU!", 0
.b: db "WATCH OUT FOR VENOMOUS FANGS!", 0
MsgEnc6:  dw .a, .b, 0, 0
.a: db "AN IRON GOLEM BLOCKS THE WAY!", 0
.b: db "ITS ARMOR RESISTS BLADES!", 0
MsgEnc7:  dw .a, .b, 0, 0
.a: db "CINDER WYRM AWAKENS IN MAGMA!", 0
.b: db "'BURN BEFORE THE NOON SHARD!'", 0
MsgEnc8:  dw .a, .b, 0, 0
.a: db "A PHANTOM WISP DRIFTS NEAR!", 0
.b: db "EERIE FROST FILLS THE TOWER!", 0
MsgEnc9:  dw .a, .b, 0, 0
.a: db "A DARK KNIGHT BARS YOUR PATH!", 0
.b: db "ITS CRIMSON VISOR BURNS!", 0
MsgEnc10: dw .a, .b, 0, 0
.a: db "MIRAGE WITCH DESCENDS IN MIST!", 0
.b: db "'THE DUSK SHARD IS MINE!'", 0
MsgEnc11: dw .a, .b, 0, 0
.a: db "THE CRYPT LORD RISES!", 0
.b: db "'PROVE WORTHY OF SUNBLADE!'", 0

StrDmgSuffix:    db " DAMAGE!", 0
MsgHeroAttack:   db "ALDRIC STRIKES THE ENEMY!", 0
MsgCritHit:      db "CRITICAL HIT!!", 0
MsgCastAtkSpell: db "ARCANE MAGIC ENGULFS THE FOE!", 0
MsgEnemyAttack:  db "THE MONSTER STRIKES ALDRIC!", 0
MsgEnemySpecial: db "FIERCE ELEMENTAL BLAST!!", 0
StrYouFallen:    db "YOU HAVE FALLEN...", 0

MsgVictory:
    dw .l1, .l2, 0, 0
.l1: db "VICTORY! THE FOE COLLAPSES.", 0
.l2: db "GAINED EXP AND GOLD!", 0

MsgDawnShardGot:
    dw .l1, .l2, .l3, 0
.l1: db "STONE WARDEN CRUMBLES TO DUST!", 0
.l2: db "OBTAINED THE DAWN SHARD!!", 0
.l3: db "NORTH BRIDGE & STEEL GEAR UNLOCKED!", 0

MsgNoonShardGot:
    dw .l1, .l2, .l3, 0
.l1: db "CINDER WYRM FALLS INTO ASHES!", 0
.l2: db "OBTAINED THE NOON SHARD!!", 0
.l3: db "THE SECOND SUNSTONE SHARD GLOWS!", 0

MsgDuskShardGot:
    dw .l1, .l2, .l3, 0
.l1: db "MIRAGE WITCH FADES INTO MIST!", 0
.l2: db "OBTAINED THE DUSK SHARD!!", 0
.l3: db "RETURN TO SANCTUM WHEN READY!", 0

MsgCryptLordDef:
    dw .l1, .l2, 0, 0
.l1: db "THE CRYPT LORD BOWS IN DEFEAT!", 0
.l2: db "THE SUNBLADE CHEST IS NOW UNGUARDED!", 0

MsgLevelUpGen:
    dw .l1, .l2, 0, 0
.l1: db "LEVEL UP! ALDRIC GREW STRONGER!", 0
.l2: db "HP & MP RESTORED! CHECK SPELLS.", 0

MsgRunOk:      dw .l1, 0, 0, 0
.l1: db "ALDRIC FLED SAFELY!", 0
MsgRunFail:    dw .l1, 0, 0, 0
.l1: db "COULD NOT ESCAPE!", 0
MsgNoFleeBoss: dw .l1, 0, 0, 0
.l1: db "CANNOT FLEE FROM THE GUARDIAN!", 0

MsgHeroFallen:
    dw .l1, .l2, .l3, 0
.l1: db "ALDRIC HAS FALLEN IN BATTLE...", 0
.l2: db "DARKNESS CLAIMS THE VALE.", 0
.l3: db "PRESS SPACE TO AWAKEN AT SANCTUM.", 0

MsgStatusDetail:
    dw .l1, .l2, 0, 0
.l1: db "LV2 HEAL LV4 SPARK LV6 CURE", 0
.l2: db "LV8 WARD LV10 BLAZE LV12 MEND", 0

MsgEquipDetail:
    dw .l1, .l2, 0, 0
.l1: db "LINDEN ARMORY UPGRADES AFTER DAWN!", 0
.l2: db "SUNBLADE LIES IN ANCIENT CRYPT!", 0

MsgInnRested:  dw .l1, .l2, 0, 0
.l1: db "YOU RESTED AT LINDEN INN.", 0
.l2: db "HP, MP & STATUS FULLY RESTORED!", 0
MsgShopBye:    dw .l1, 0, 0, 0
.l1: db "SAFE TRAVELS, YOUNG KNIGHT.", 0
MsgNoGold:     dw .l1, 0, 0, 0
.l1: db "NOT ENOUGH GOLD!", 0
MsgBoughtOk:   dw .l1, 0, 0, 0
.l1: db "THANK YOU! ITEM ADDED TO PACK.", 0
MsgBagFull:    dw .l1, 0, 0, 0
.l1: db "YOU CANNOT CARRY MORE (MAX 9)!", 0
MsgEquippedOk: dw .l1, 0, 0, 0
.l1: db "PURCHASED AND EQUIPPED!", 0
MsgAlreadyOwn: dw .l1, 0, 0, 0
.l1: db "YOU ALREADY OWN BETTER/THIS GEAR!", 0

MsgNotLearned: dw .l1, 0, 0, 0
.l1: db "SPELL NOT LEARNED YET!", 0
MsgNoMp:       dw .l1, 0, 0, 0
.l1: db "NOT ENOUGH MP!", 0
MsgOnlyBattle: dw .l1, 0, 0, 0
.l1: db "CAN ONLY BE CAST IN BATTLE!", 0
MsgCantBattle: dw .l1, 0, 0, 0
.l1: db "CANNOT USE THIS IN BATTLE!", 0
MsgNoneLeft:   dw .l1, 0, 0, 0
.l1: db "NONE REMAINING!", 0
MsgNoDoorHere: dw .l1, 0, 0, 0
.l1: db "NO LOCKED IRON DOOR IN FRONT.", 0

MsgUsePotion:  dw .l1, 0, 0, 0
.l1: db "USED POTION! HP +40.", 0
MsgUseHiPot:   dw .l1, 0, 0, 0
.l1: db "USED HI-POTION! HP +120.", 0
MsgUseEther:   dw .l1, 0, 0, 0
.l1: db "USED ETHER! MP +25.", 0
MsgUseAnti:    dw .l1, 0, 0, 0
.l1: db "USED ANTIDOTE! POISON CURED.", 0
MsgUseTorch:   dw .l1, 0, 0, 0
.l1: db "LIT A TORCH! BRIGHT FOR 100 STEPS.", 0
MsgCastHeal:   dw .l1, 0, 0, 0
.l1: db "CAST HEAL! HP RESTORED.", 0
MsgCastCure:   dw .l1, 0, 0, 0
.l1: db "CAST CURE! POISON PURIFIED.", 0
MsgCastWard:   dw .l1, 0, 0, 0
.l1: db "CAST WARD! DAMAGE REDUCED 25%.", 0
MsgCastMend:   dw .l1, 0, 0, 0
.l1: db "CAST MEND! HP GREATLY RESTORED.", 0

StrP_12: db "SHADOW FIEND LUNGES AT YOU!", 0
StrP_13: db "VOID WYVERN SCREAMS IN FURY!", 0
StrP_14: db "MALAKOR WIELDS THE ECLIPSE!", 0
MsgEnc12: dw .a, .b, 0, 0
.a: db "A SHADOW FIEND MATERIALIZED!", 0
.b: db "ABYSSAL FLAMES SURROUND YOU!", 0
MsgEnc13: dw .a, .b, 0, 0
.a: db "A VOID WYVERN SWOOPED DOWN!", 0
.b: db "ITS SCALES DEFLECT WEAK BLOWS!", 0
MsgEnc14: dw .a, .b, 0, 0
.a: db "ECLIPSE LORD MALAKOR RISES!!", 0
.b: db "'THE SUNSTONE SHALL PERISH!'", 0
; (Title/Ending/Malakor strings moved to Bank 2)

ShowTitleScreen:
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
    ld hl, 96
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, StrTitleMain
    ld b, 62
    ld c, 58
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrTitleSub
    ld b, 34
    ld c, 74
    xor a
    call UiPrintStrBoth
    ld a, 12
    ld b, 108
    ld c, 114
    call UiDrawIconBoth
    ld a, 13
    ld b, 124
    ld c, 114
    call UiDrawIconBoth
    ld a, 14
    ld b, 140
    ld c, 114
    call UiDrawIconBoth
    ld hl, StrTitlePrompt
    ld b, 52
    ld c, 148
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrTitleCopy
    ld b, 44
    ld c, 184
    xor a
    call UiPrintStrBoth
    call VdpDisplayOn
    call WaitKeysRelease
.t_wait:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    bit 0, a
    jr nz, .t_norm
    in a, (0xAA)
    and 0xF0
    or 3
    out (0xAA), a
    in a, (0xA9)
    bit 0, a
    jr z, .t_cheat
    call ReadInputRow6
    bit 5, a
    jr nz, .t_cheat
    jr .t_wait
.t_cheat:
    ld a, 1
    ld (VarCheatMode), a
    jr .t_go
.t_norm:
    xor a
    ld (VarCheatMode), a
.t_go:
    ld a, 5
    call SoundPlaySfx
    call WaitKeysRelease
    ret

ShowEndingScreen:
    call SoundMuteBgm
    ld d, 0x01
    ld e, 0x00
    call VdpSetPal1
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
    ld hl, 24
    ld (RamVdpCmd + 2), hl
    ld hl, 224
    ld (RamVdpCmd + 4), hl
    ld hl, 2
    ld (RamVdpCmd + 6), hl
    ld a, 0x44
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 176
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld a, 12
    ld b, 108
    ld c, 36
    call UiDrawIconBoth
    ld a, 13
    ld b, 124
    ld c, 36
    call UiDrawIconBoth
    ld a, 14
    ld b, 140
    ld c, 36
    call UiDrawIconBoth
    ld hl, StrEnd1
    ld b, 46
    ld c, 54
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrEnd2
    ld b, 22
    ld c, 76
    xor a
    call UiPrintStrBoth
    ld hl, StrEnd3
    ld b, 22
    ld c, 90
    xor a
    call UiPrintStrBoth
    ld hl, StrEnd4
    ld b, 22
    ld c, 104
    xor a
    call UiPrintStrBoth
    ld hl, StrEnd5
    ld b, 40
    ld c, 132
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrEnd6
    ld b, 58
    ld c, 154
    xor a
    call UiPrintStrBoth
    ld a, 5
    call SoundPlaySfx
.end_halt:
    call WaitVSync
    call SoundUpdate
    jr .end_halt
