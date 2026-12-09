; =============================================================================
; dq1_battle.asm - Phase 5 Complete 40-Monster FC DQ1 Battle Engine (Bank 4)
;   - All 40 FC DQ1 Monsters (39 unique + True Dragonlord Form 2)
;   - 15 Base 64x64 Shapes + 40 x 16-byte Color LUTs (16-bit LUT offset)
;   - Enemy Spells & Breath AI (Gira, Begirama, Fire Breath, Strong Fire, Hoimi)
;   - Per-Battle PSG 3ch BGM (Normal Battle / Boss Battle / Ending Theme)
; =============================================================================

BattleEntry:
    ld (VarEnemyId), a
    xor a
    ld (VarDisplayPage), a
    ld e, 0x1F
    ld a, 2
    call VdpWriteReg
    xor a
    ld (VarEnemyAsleep), a

    ; Hide Hero hardware sprites during battle
    xor a
    ld hl, 0x7600
    call VdpSetWriteAddr
    ld a, 0xD8
    out (VDP_DATA), a

.load_enemy:
    ; Load 10-byte enemy record:
    ;   db HP, ATK, DEF, EXP, GOLD, FLAGS(b0=caveBG,b1=boss), SHAPE_BANK, SPELL_AI : dw PTR
    ld a, (VarEnemyId)
    ld l, a
    ld h, 0
    add hl, hl              ; * 2
    ld d, h
    ld e, l
    add hl, hl              ; * 4
    add hl, hl              ; * 8
    add hl, de              ; * 10
    ld de, Dq1EnemyTbl
    add hl, de
    ld a, (hl)
    ld (VarEnemyHp), a
    ld (VarEnemyMaxHp), a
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
    ld (VarBattleBgId), a
    inc hl
    ld a, (hl)
    ld (VarMonBank), a
    inc hl
    ld a, (hl)
    ld (VarEnemySpellAi), a
    inc hl
    ld a, (hl)
    ld (VarMonPtr), a
    inc hl
    ld a, (hl)
    ld (VarMonPtr + 1), a

    ; Start Battle BGM (5=Normal Battle, 6=Boss/Dragonlord Battle)
    ld a, (VarBattleBgId)
    bit 1, a
    ld a, 5
    jr z, .set_bgm
    ld a, 6
.set_bgm:
    call SoundPlayBgm

    ; Copy 16-byte Color LUT for VarEnemyId (0..39) from Bank 3 into RamActiveLut!
    ld a, 3
    ld (0x7800), a
    ld a, (VarEnemyId)
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl              ; 16-bit HL = VarEnemyId * 16 (supports up to 40+ monsters!)
    ld de, MonLutTable
    add hl, de
    ld de, RamActiveLut
    ld bc, 16
    ldir

    call BatWipeIn
    call BatUploadBgAndMonLut
    call BatDrawBg
    call BatDrawMon

    call UiClearMsgBoth
    call BatGetEnemyNameHL
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrAppear
    ld b, 136
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 35
    call BatWaitFrames

.turn_lp:
    xor a
    ld (VarBatCursor), a
.cmd_lp:
    call BatDrawCmdMenu
.cmd_wait:
    call WaitVSync
    call SoundUpdate
    ; Cheat F2 = Instant Win in Battle!
    call ReadInputRow6
    bit 6, a
    jr z, .no_f2
    call BatWaitRelease
    jp .win
.no_f2:
    call ReadInputRow8
    or a
    jr z, .cmd_wait
    bit 0, a
    jr nz, .exec_cmd
    bit 5, a
    jr nz, .mv_ud
    bit 6, a
    jr nz, .mv_ud
    bit 4, a
    jr nz, .mv_lr
    bit 7, a
    jr nz, .mv_lr
    jr .cmd_wait
.mv_ud:
    ld a, (VarBatCursor)
    xor 2
    jr .upd_c
.mv_lr:
    ld a, (VarBatCursor)
    xor 1
.upd_c:
    ld (VarBatCursor), a
    ld a, 1
    call SoundPlaySfx
    call BatWaitRelease
    jr .cmd_lp

.exec_cmd:
    call BatWaitRelease
    ld a, (VarBatCursor)
    or a
    jr z, .act_fight
    dec a
    jp z, .act_spell
    dec a
    jp z, .act_run
    jp .act_item

; --- たたかう ---
.act_fight:
    call BatNextRand
    and 0x0F
    jr nz, .norm_hit
    call BatNextRand
    and 0x03
    ld b, a
    ld a, (VarStr)
    add a, b
    ld (VarLastDmg), a
    ld hl, StrCritAtk
    jr .apply_hero_dmg
.norm_hit:
    ld a, (VarEnemyDef)
    srl a
    ld b, a
    ld a, (VarStr)
    sub b
    jr nc, .ok_m1
    ld a, 1
.ok_m1:
    or a
    jr nz, .ok_m2
    inc a
.ok_m2:
    ld b, a
    call BatNextRand
    and 0x03
    dec a
    add a, b
    jp p, .pos_d
    ld a, 1
.pos_d:
    or a
    jr nz, .nz_d
    inc a
.nz_d:
    ld c, a
    ld a, (VarEnemyId)
    cp 2                    ; Metal Slime takes 1 damage
    ld a, c
    jr nz, .st_d
    ld a, 1
.st_d:
    ld (VarLastDmg), a
    ld hl, StrHeroAtk

.apply_hero_dmg:
    push hl
    ld a, 3
    call SoundPlaySfx
    call BatSlashEffect
    call BatBlinkMon
    pop hl
    call BatShowDmgLine

    ld a, (VarEnemyHp)
    ld b, a
    ld a, (VarLastDmg)
    ld c, a
    ld a, b
    sub c
    jp z, .win
    jp c, .win
    ld (VarEnemyHp), a
    jp .enemy_turn

; --- じゅもん ---
.act_spell:
    xor a
    ld (VarSubCursor), a
.sp_lp:
    call BatDrawSpellMenu
.sp_wait:
    call WaitVSync
    call SoundUpdate
    call BatReadCancel
    jp nz, .turn_lp
    call ReadInputRow8
    or a
    jr z, .sp_wait
    bit 0, a
    jr nz, .sp_ok
    bit 5, a
    jr nz, .sp_ud
    bit 6, a
    jr nz, .sp_ud
    bit 4, a
    jr nz, .sp_lr
    bit 7, a
    jr nz, .sp_lr
    jr .sp_wait
.sp_ud:
    ld a, (VarSubCursor)
    xor 2
    jr .sp_upd
.sp_lr:
    ld a, (VarSubCursor)
    xor 1
.sp_upd:
    ld (VarSubCursor), a
    ld a, 1
    call SoundPlaySfx
    call BatWaitRelease
    jr .sp_lp

.sp_ok:
    call BatWaitRelease
    ld a, (VarSubCursor)
    ld e, a
    ld d, 0
    ld hl, BatSpellCosts
    add hl, de
    ld b, (hl)
    ld a, (VarMp)
    cp b
    jr nc, .sp_has_mp
    ld a, 2
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrNoMp
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .turn_lp
.sp_has_mp:
    sub b
    ld (VarMp), a
    call UiUpdateDynamicStats
    ld a, (VarSubCursor)
    or a
    jr z, .sp_hoimi
    dec a
    jr z, .sp_gira
    dec a
    jr z, .sp_rariho
    call BatSpellFlash
    call BatNextRand
    and 0x07
    add a, 58
    ld (VarLastDmg), a
    ld hl, StrCastBegi
    jp .apply_hero_dmg
.sp_hoimi:
    ld a, 5
    call SoundPlaySfx
    call BatNextRand
    and 0x07
    add a, 25
    call BatHealHeroA
    call UiUpdateDynamicStats
    call UiClearMsgBoth
    ld hl, StrCastBHoim
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .enemy_turn
.sp_gira:
    call BatSpellFlash
    call BatNextRand
    and 0x07
    add a, 10
    ld (VarLastDmg), a
    ld hl, StrCastGira
    jp .apply_hero_dmg
.sp_rariho:
    call BatSpellFlash
    ld a, 1
    ld (VarEnemyAsleep), a
    call UiClearMsgBoth
    ld hl, StrCastRari
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld hl, StrAsleep
    ld b, 8
    ld c, 176
    ld a, 1
    call UiPrintStr10Both
    ld b, 35
    call BatWaitFrames
    jp .enemy_turn

; --- どうぐ (やくそう) ---
.act_item:
    ld a, (VarHerbs)
    or a
    jr nz, .use_herb
    ld a, 2
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrHerbNo
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .turn_lp
.use_herb:
    dec a
    ld (VarHerbs), a
    ld a, 30
    call BatHealHeroA
    call UiUpdateDynamicStats
    ld a, 5
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrHerbOk
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .enemy_turn

; --- にげる ---
.act_run:
    ld a, (VarBattleBgId)
    bit 1, a                ; Boss flag?
    jr nz, .no_flee
    call BatNextRand
    and 0x03
    jr z, .run_fail
    ld a, 1
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrRunOk
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .exit_battle
.no_flee:
    ld a, 2
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrNoFleeBoss
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .turn_lp
.run_fail:
    call UiClearMsgBoth
    ld hl, StrRunFail
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames

; --- ENEMY TURN (with Spells & Fire Breath AI!) ---
.enemy_turn:
    ld a, (VarEnemyAsleep)
    or a
    jr z, .e_awake
    call BatNextRand
    and 0x03
    jr z, .e_wake
    call UiClearMsgBoth
    ld hl, StrSleeping
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .turn_lp
.e_wake:
    xor a
    ld (VarEnemyAsleep), a
    call UiClearMsgBoth
    ld hl, StrWokeUp
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld b, 25
    call BatWaitFrames

.e_awake:
    ld a, (VarEnemySpellAi)
    or a
    jp z, .e_phys
    ; 25% chance to use signature spell/breath (50% for True Dragonlord AI=4)
    ld b, a
    call BatNextRand
    ld c, a
    ld a, b
    cp 4
    jr z, .chk_dl_ai
    ld a, c
    and 0x03
    jp nz, .e_phys
    ld a, b
    cp 1
    jr z, .e_gira
    cp 2
    jr z, .e_begi
    cp 3
    jr z, .e_fire
    cp 5
    jr z, .e_heal
    jp .e_phys
.chk_dl_ai:
    ld a, c
    and 0x01
    jp nz, .e_phys
    ; True Dragonlord Strong Fire Breath (34..49 dmg, reduced by Erdrick's Armor!)
    call BatNextRand
    and 0x0F
    add a, 34
    ld hl, StrMonFire
    jr .e_magic_dmg

.e_gira:
    call BatNextRand
    and 0x07
    add a, 5
    ld hl, StrMonGira
    jr .e_magic_dmg
.e_begi:
    call BatNextRand
    and 0x0F
    add a, 16
    ld hl, StrMonBegi
    jr .e_magic_dmg
.e_fire:
    call BatNextRand
    and 0x07
    add a, 16
    ld hl, StrMonFire
.e_magic_dmg:
    ; Erdrick's Armor (VarArmId == 7) or Magic Armor (6) reduces spell/breath dmg by 1/3!
    ld b, a
    ld a, (VarArmId)
    cp 6
    ld a, b
    jr c, .em_nodr
    srl a
    add a, b
    srl a                   ; ~75% / 67% dmg
.em_nodr:
    ld (VarLastDmg), a
    push hl
    ld a, 8                 ; Fire/Spell SFX
    call SoundPlaySfx
    call BatFlashRed
    call UiClearMsgBoth
    call BatGetEnemyNameHL
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    pop hl
    ld b, 118
    ld c, 162
    xor a
    call UiPrintStr10Both
    jp .e_apply_dmg

.e_heal:
    ld a, (VarEnemyMaxHp)
    srl a
    ld b, a
    ld a, (VarEnemyHp)
    cp b
    jr nc, .e_phys          ; only heal below 50% HP
    add a, 18
    ld (VarEnemyHp), a
    ld a, 5
    call SoundPlaySfx
    call UiClearMsgBoth
    call BatGetEnemyNameHL
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrMonHeal
    ld b, 118
    ld c, 162
    xor a
    call UiPrintStr10Both
    ld b, 30
    call BatWaitFrames
    jp .turn_lp

.e_phys:
    ld a, (VarDef)
    srl a
    ld b, a
    ld a, (VarEnemyAtk)
    sub b
    jr nc, .ea_ok
    ld a, 1
.ea_ok:
    or a
    jr nz, .ea_nz
    inc a
.ea_nz:
    ld b, a
    call BatNextRand
    and 0x03
    dec a
    add a, b
    jp p, .ea_pos
    ld a, 1
.ea_pos:
    or a
    jr nz, .ea_st
    inc a
.ea_st:
    ld (VarLastDmg), a

    ld a, 4
    call SoundPlaySfx
    call BatFlashRed

    call UiClearMsgBoth
    call BatGetEnemyNameHL
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrMonAtk
    ld b, 136
    ld c, 162
    xor a
    call UiPrintStr10Both

.e_apply_dmg:
    call BatPrintDmgOnLine2

    ld hl, (VarHp)
    ld a, (VarLastDmg)
    ld e, a
    ld d, 0
    or a
    sbc hl, de
    jr z, .hero_dead
    jr c, .hero_dead
    ld (VarHp), hl
    call UiUpdateDynamicStats
    ld b, 30
    call BatWaitFrames
    jp .turn_lp

; --- DEFEAT ---
.hero_dead:
    ld hl, 0
    ld (VarHp), hl
    call UiUpdateDynamicStats
    call SoundMuteBgm
    ld a, 6
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrLose1
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrLose2
    ld b, 8
    ld c, 176
    xor a
    call UiPrintStr10Both
    ld b, 60
    call BatWaitFrames
    ld hl, (VarMaxHp)
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld (VarMp), hl
    ld a, (VarStoryFlags)
    or 0x10                 ; Ensure Tantegel 2F door is open on defeat respawn!
    ld (VarStoryFlags), a
    xor a
    call MapLoadById
    ld a, 14
    ld (VarPlayerX), a
    ld a, 15
    ld (VarPlayerY), a
    xor a
    ld (VarFacingDir), a
    call UiUpdateAreaHeader
    call UiUpdateDynamicStats
    jp .exit_battle

; --- VICTORY, BOSS FLAGS, DRAGONLORD 2-FORM & ENDING! ---
.win:
    call BatDrawBg
    ld a, 7                 ; Victory fanfare SFX!
    call SoundPlaySfx

    ; Check Dragonlord Form 1 (38) -> Transform into True Dragonlord (39)!!
    ld a, (VarEnemyId)
    cp 38
    jr nz, .not_dl1
    call BatSpellFlash
    call UiClearMsgBoth
    ld hl, StrDlTrans1
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrDlTrans2
    ld b, 8
    ld c, 176
    xor a
    call UiPrintStr10Both
    ld b, 60
    call BatWaitFrames
    ld a, 39                ; True Dragonlord!
    ld (VarEnemyId), a
    xor a
    ld (VarEnemyAsleep), a
    jp .load_enemy

.not_dl1:
    ; Check True Dragonlord (39) -> ENDING SCREEN!!
    cp 39
    jp z, ShowEndingScreen

    ; Set Story Boss Flags: 35=Dragon(b0), 26=Golem(b1), 33=AxeKnight(b3)
    cp 35
    jr nz, .chk_b26
    ld a, (VarStoryFlags)
    or 0x01
    ld (VarStoryFlags), a
    ld a, 0xFE
    ld (RamNpcList + 1), a
    jr .award
.chk_b26:
    cp 26
    jr nz, .chk_b33
    ld a, (VarStoryFlags)
    or 0x02
    ld (VarStoryFlags), a
    ld a, 0xFE
    ld (RamNpcList + 1), a
    jr .award
.chk_b33:
    cp 33
    jr nz, .award
    ld a, (VarStoryFlags)
    or 0x08
    ld (VarStoryFlags), a
    ld a, 0xFE
    ld (RamNpcList + 1), a

.award:
    ld a, (VarEnemyExp)
    ld e, a
    ld d, 0
    ld hl, (VarExp)
    add hl, de
    ld (VarExp), hl

    ld a, (VarEnemyGold)
    ld e, a
    ld d, 0
    ld hl, (VarGold)
    add hl, de
    ld (VarGold), hl

    call UiClearMsgBoth
    ld hl, StrWin1
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrWin2
    ld b, 8
    ld c, 176
    xor a
    call UiPrintStr10Both
    call UiUpdateDynamicStats
    ld b, 45
    call BatWaitFrames

.chk_lv:
    ld a, (VarLv)
    cp 20
    jr nc, .exit_battle
    dec a
    add a, a
    ld e, a
    ld d, 0
    ld hl, Dq1ExpCurve
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld hl, (VarExp)
    or a
    sbc hl, de
    jr c, .exit_battle
    ld a, (VarLv)
    inc a
    ld (VarLv), a
    ld hl, (VarMaxHp)
    ld de, 8
    add hl, de
    ld (VarMaxHp), hl
    ld (VarHp), hl
    ld hl, (VarMaxMp)
    ld de, 4
    add hl, de
    ld (VarMaxMp), hl
    ld (VarMp), hl
    call RecalcHeroStats
    call UiUpdateDynamicStats
    ld a, 7                 ; Level-Up fanfare!
    call SoundPlaySfx
    call UiClearMsgBoth
    ld hl, StrLvUp1
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrLvUp2
    ld b, 8
    ld c, 176
    xor a
    call UiPrintStr10Both
    ld b, 50
    call BatWaitFrames
    jr .chk_lv

.exit_battle:
    call SoundPlayMapBgm
    call MapDrawViewportFull
    call HeroInitSprites
    call UiClearMsgBoth
    call BatWaitRelease
    ret

; =============================================================================
; ENDING SCREEN (Dragonlord Defeated! + Triumphant PSG 3ch Ending Theme!)
; =============================================================================
ShowEndingScreen:
    ld a, 7                 ; BGM 7: Ending Theme!
    call SoundPlayBgm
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
    ld hl, 28
    ld (RamVdpCmd + 2), hl
    ld hl, 224
    ld (RamVdpCmd + 4), hl
    ld hl, 2
    ld (RamVdpCmd + 6), hl
    ld a, 0x44
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 180
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ld hl, StrEnd1
    ld b, 36
    ld c, 46
    ld a, 1
    call UiPrintStr10Both

    ld hl, StrEnd2
    ld b, 16
    ld c, 70
    xor a
    call UiPrintStr10Both

    ld hl, StrEnd3
    ld b, 24
    ld c, 94
    xor a
    call UiPrintStr10Both

    ld hl, StrEnd4
    ld b, 12
    ld c, 110
    xor a
    call UiPrintStr10Both

    ld hl, StrEnd5
    ld b, 12
    ld c, 142
    ld a, 1
    call UiPrintStr10Both

    ld hl, StrEnd6
    ld b, 16
    ld c, 160
    xor a
    call UiPrintStr10Both

    ld a, 7
    call SoundPlaySfx
.halt:
    call WaitVSync
    call SoundUpdate
    jr .halt

; =============================================================================
; Graphics Upload (Page 2 Y=540..687) + 16-Byte LUT Runtime Color Swap
; =============================================================================
BatUploadBgAndMonLut:
    ld a, (VarBattleBgId)
    and 0x01
    ld a, 6
    jr z, .bg_b
    ld a, 8
.bg_b:
    ld (VarCurAssetBank), a
    ld hl, 0xA000
    ld (VarCurAssetPtr), hl

    ld de, 540
    ld b, 148
.bg_ln:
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
.bg_px:
    ld a, (VarCurAssetBank)
    ld (0x7800), a
    ld hl, (VarCurAssetPtr)
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    ld a, h
    cp 0xC0
    jr nz, .no_w
    ld hl, 0xA000
    ld a, (VarCurAssetBank)
    inc a
    ld (VarCurAssetBank), a
.no_w:
    ld (VarCurAssetPtr), hl
    djnz .bg_px

    pop de
    inc de
    pop bc
    djnz .bg_ln

    ld a, (VarMonBank)
    ld (0x7800), a
    ld de, (VarMonPtr)
    ld hl, 540
    ld b, 64
.mon_ln:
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
    ld b, 32
.mon_px:
    ld a, (de)
    inc de
    push bc
    ld c, a
    rrca
    rrca
    rrca
    rrca
    and 0x0F
    ld hl, RamActiveLut
    add a, l
    ld l, a
    ld a, (hl)
    rlca
    rlca
    rlca
    rlca
    and 0xF0
    ld b, a
    ld a, c
    and 0x0F
    ld hl, RamActiveLut
    add a, l
    ld l, a
    ld a, (hl)
    or b
    out (VDP_DATA), a
    pop bc
    djnz .mon_px
    pop hl
    inc hl
    pop bc
    djnz .mon_ln
    ret

; =============================================================================
; Visual Effects & Battle UI Helpers
; =============================================================================
BatWipeIn:
    ld de, .rects
    ld b, 4
.lp:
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
    call BatWaitFrames
    pop de
    pop bc
    djnz .lp
    ret
.rects:
    dw 0, 0, 168, 38
    dw 0, 118, 168, 38
    dw 0, 38, 168, 40
    dw 0, 78, 168, 40

BatDrawBg:
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 540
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

BatDrawMon:
    ld hl, 160
    ld (RamVdpCmd + 0), hl
    ld hl, 540
    ld (RamVdpCmd + 2), hl
    ld hl, 52
    ld (RamVdpCmd + 4), hl
    ld hl, 36
    ld (RamVdpCmd + 6), hl
    ld hl, 64
    ld (RamVdpCmd + 8), hl
    ld hl, 64
    ld (RamVdpCmd + 10), hl
    jp VdpLMMM_Buf

BatEraseMon:
    ld hl, 48
    ld (RamVdpCmd + 0), hl
    ld hl, 572
    ld (RamVdpCmd + 2), hl
    ld hl, 52
    ld (RamVdpCmd + 4), hl
    ld hl, 36
    ld (RamVdpCmd + 6), hl
    ld hl, 64
    ld (RamVdpCmd + 8), hl
    ld hl, 64
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

BatSlashEffect:
    ld hl, 60
    ld de, 46
    ld b, 6
.sl_lp:
    push bc
    push hl
    push de
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), de
    ld hl, 8
    ld (RamVdpCmd + 4), hl
    ld hl, 8
    ld (RamVdpCmd + 6), hl
    ld a, 0x33
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    call WaitVSync
    pop de
    pop hl
    ld bc, 8
    add hl, bc
    ex de, hl
    add hl, bc
    ex de, hl
    pop bc
    djnz .sl_lp
    jp BatDrawBg

BatBlinkMon:
    ld b, 3
.lp:
    push bc
    call BatEraseMon
    ld b, 2
    call BatWaitFrames
    call BatDrawMon
    ld b, 2
    call BatWaitFrames
    pop bc
    djnz .lp
    ret

BatSpellFlash:
    ld a, 5
    call SoundPlaySfx
    ld b, 2
.lp:
    push bc
    ld d, 0x77
    ld e, 0x07
    call VdpSetPal1
    ld b, 2
    call BatWaitFrames
    ld d, 0x01
    ld e, 0x00
    call VdpSetPal1
    ld b, 2
    call BatWaitFrames
    pop bc
    djnz .lp
    ret

BatFlashRed:
    ld d, 0x71
    ld e, 0x01
    call VdpSetPal1
    ld b, 3
    call BatWaitFrames
    ld d, 0x01
    ld e, 0x00
    jp VdpSetPal1

BatDrawCmdMenu:
    call UiClearMsgBoth
    ld hl, StrBatHdr
    ld b, 8
    ld c, 162
    ld a, 1
    call UiPrintStr10Both
    ld d, 0
.lp:
    push de
    ld a, d
    and 1
    ld b, 16
    jr z, .bx
    ld b, 128
.bx:
    ld a, d
    and 2
    ld c, 178
    jr z, .by
    ld c, 192
.by:
    ld a, (VarBatCursor)
    cp d
    jr nz, .ns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, 0xFC
    call UiDrawChar10Both
    pop bc
    ld a, 1
    jr .pr
.ns:
    xor a
.pr:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, BatCmdTbl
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
    cp 4
    jr nz, .lp
    ret

BatDrawSpellMenu:
    call UiClearMsgBoth
    ld d, 0
.lp:
    push de
    ld a, d
    and 1
    ld b, 12
    jr z, .bx
    ld b, 132
.bx:
    ld a, d
    and 2
    ld c, 170
    jr z, .by
    ld c, 186
.by:
    ld a, (VarSubCursor)
    cp d
    jr nz, .ns
    push bc
    ld a, 1
    ld (VarCurTextColor), a
    ld a, 0xFC
    call UiDrawChar10Both
    pop bc
    ld a, 1
    jr .pr
.ns:
    xor a
.pr:
    push af
    ld a, b
    add a, 8
    ld b, a
    ld l, d
    ld h, 0
    add hl, hl
    ld de, BatSpellTbl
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
    cp 4
    jr nz, .lp
    ret

BatShowDmgLine:
    push hl
    call UiClearMsgBoth
    pop hl
    ld b, 8
    ld c, 162
    xor a
    call UiPrintStr10Both
    call BatPrintDmgOnLine2
    ld b, 30
    jp BatWaitFrames

BatPrintDmgOnLine2:
    ld a, (VarLastDmg)
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 8
    ld c, 178
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrDmgTail
    ld b, 38
    ld c, 178
    xor a
    jp UiPrintStr10Both

BatGetEnemyNameHL:
    ld a, (VarEnemyId)
    add a, a
    ld e, a
    ld d, 0
    ld hl, Dq1EnemyNameTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ret

BatHealHeroA:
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

BatWaitFrames:
    push bc
.lp:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .lp
    pop bc
    ret

BatNextRand:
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

BatReadCancel:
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

BatWaitRelease:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    and 0xF1
    jr nz, BatWaitRelease
    call BatReadCancel
    jr nz, BatWaitRelease
    ret

; =============================================================================
; Complete 40 FC DQ1 Monsters (39 unique + True Dragonlord Form 2)
;   Format (10B): db HP, ATK, DEF, EXP, GOLD, FLAGS(b0=caveBG,b1=boss), BANK, AI : dw PTR
;   AI: 0=Phys, 1=Gira, 2=Begirama, 3=Fire, 4=StrongFire(DL2), 5=Hoimi
; =============================================================================
Dq1EnemyTbl:
    ; Slime family (0..2)
    db   3,   5,   3,   1,   1, 0x00,  7, 0 : dw MonSlimeBase    ;  0: スライム
    db   4,   7,   3,   1,   2, 0x00,  7, 0 : dw MonSlimeBase    ;  1: スライムベス
    db   4,  10, 255, 115,   6, 0x01,  7, 1 : dw MonSlimeBase    ;  2: メタルスライム
    ; Drakee family (3..5)
    db   6,   9,   6,   2,   3, 0x00,  7, 0 : dw MonDrakeeBase   ;  3: ドラキー
    db  15,  14,  14,   5,  12, 0x00,  7, 1 : dw MonDrakeeBase   ;  4: メイジドラキー
    db  20,  22,  26,  11,  20, 0x01,  7, 1 : dw MonDrakeeBase   ;  5: ドラキーマ
    ; Ghost family (6..8)
    db   7,  11,   8,   3,   5, 0x00, 13, 0 : dw MonGhostBase    ;  6: ゴースト
    db  23,  18,  20,   8,  18, 0x01, 13, 1 : dw MonGhostBase    ;  7: メトロゴースト
    db  36,  40,  38,  18,  70, 0x01, 13, 1 : dw MonGhostBase    ;  8: ヘルゴースト
    ; Wizard family (9..11)
    db  13,  11,  12,   4,  12, 0x00, 14, 1 : dw MonWizardBase   ;  9: まほうつかい
    db  30,  28,  22,  13,  35, 0x01, 14, 1 : dw MonWizardBase   ; 10: まどうし
    db  65,  80,  70,  50, 165, 0x01, 14, 2 : dw MonWizardBase   ; 11: だいまどう
    ; Scorpion family (12..14)
    db  20,  18,  16,   6,  16, 0x00, 13, 0 : dw MonScorpionBase ; 12: おおさそり
    db  22,  36,  42,  14,  40, 0x00, 13, 0 : dw MonScorpionBase ; 13: てつのさそり
    db  36,  60,  90,  26, 110, 0x00, 13, 0 : dw MonScorpionBase ; 14: しのさそり
    ; Meda family (15..16)
    db  22,  20,  18,   7,  16, 0x01, 13, 0 : dw MonMedaBase     ; 15: メーダ
    db  35,  47,  40,  20,  85, 0x01, 13, 5 : dw MonMedaBase     ; 16: メーダロード
    ; Droll family (17..18)
    db  25,  24,  24,  10,  25, 0x01, 13, 0 : dw MonDrollBase    ; 17: ドロル
    db  38,  52,  50,  22,  90, 0x01, 13, 1 : dw MonDrollBase    ; 18: ドロルメイジ
    ; Skeleton family (19..21)
    db  30,  28,  22,  11,  30, 0x01,  9, 0 : dw MonSkelBase     ; 19: がいこつ
    db  36,  44,  34,  17,  60, 0x00,  9, 5 : dw MonSkelBase     ; 20: しりょう
    db  46,  68,  56,  28, 120, 0x01,  9, 5 : dw MonSkelBase     ; 21: しりょうのきし
    ; Lycanthrope family (22..24)
    db  34,  40,  30,  16,  50, 0x00, 14, 0 : dw MonWolfBase     ; 22: リカント
    db  38,  50,  36,  20,  80, 0x00, 14, 0 : dw MonWolfBase     ; 23: リカントマムル
    db  60,  86,  70,  40, 155, 0x01, 14, 0 : dw MonWolfBase     ; 24: キラーリカント
    ; Golem family (25..27)
    db  50,  48,  40,   6, 200, 0x00,  9, 0 : dw MonGolemBase    ; 25: ゴールドマン
    db  70, 120,  60,   5,  10, 0x02,  9, 0 : dw MonGolemBase    ; 26: ゴーレム (BOSS)
    db 160, 100,  40,  65, 140, 0x01,  9, 0 : dw MonGolemBase    ; 27: ストーンマン
    ; Chimera family (28..30)
    db  42,  56,  48,  24, 100, 0x00, 14, 0 : dw MonChimeraBase  ; 28: キメラ
    db  58,  78,  68,  34, 140, 0x00, 14, 1 : dw MonChimeraBase  ; 29: メイジキメラ
    db  65,  86,  80,  43, 160, 0x01, 14, 3 : dw MonChimeraBase  ; 30: スターキメラ
    ; Armored Knight family (31..34)
    db  55,  76,  78,  33, 130, 0x00, 14, 0 : dw MonKnightBase   ; 31: よろいのきし
    db  50,  79,  64,  37, 150, 0x00,  9, 0 : dw MonSkelBase     ; 32: かげのきし (FC準拠がいこつ系統!)
    db  70,  94,  82,  54, 165, 0x03, 14, 0 : dw MonKnightBase   ; 33: あくまのきし (BOSS)
    db  90, 105,  86,  70, 140, 0x01, 14, 2 : dw MonKnightBase   ; 34: しにがみのきし
    ; Dragon family (35..37)
    db  65,  88,  74,  45, 160, 0x03, 10, 3 : dw MonDragonBase   ; 35: ドラゴン (BOSS)
    db  70,  98,  84,  60, 150, 0x01, 10, 3 : dw MonDragonBase   ; 36: キースドラゴン
    db 100, 120,  90, 100, 140, 0x01, 10, 3 : dw MonDragonBase   ; 37: ダースドラゴン
    ; Dragonlord Form 1 & Form 2 (38..39)
    db 100,  90,  75, 255, 255, 0x03, 10, 2 : dw MonBossBase     ; 38: りゅうおう (FINAL 1)
    db 130, 140, 200, 255, 255, 0x03, 15, 4 : dw MonTrueDLBase   ; 39: りゅうおう(しん) (FINAL 2)

Dq1EnemyNameTbl:
    dw StrMon0, StrMon1, StrMon2, StrMon3, StrMon4, StrMon5, StrMon6, StrMon7
    dw StrMon8, StrMon9, StrMon10, StrMon11, StrMon12, StrMon13, StrMon14, StrMon15
    dw StrMon16, StrMon17, StrMon18, StrMon19, StrMon20, StrMon21, StrMon22, StrMon23
    dw StrMon24, StrMon25, StrMon26, StrMon27, StrMon28, StrMon29, StrMon30, StrMon31
    dw StrMon32, StrMon33, StrMon34, StrMon35, StrMon36, StrMon37, StrMon38, StrMon39

BatCmdTbl:
    dw StrBatCmd0, StrBatCmd1, StrBatCmd2, StrBatCmd3

BatSpellTbl:
    dw StrSp0, StrSp1, StrSp2, StrSp3
BatSpellCosts: db 4, 2, 2, 5

Dq1ExpCurve:
    dw 7, 23, 47, 110, 220, 450, 800, 1300, 2000, 2900
    dw 4000, 5500, 7500, 10000, 13000, 16000, 19000, 22000, 26000

    INCLUDE "assets/dq1_battle_strings.inc"
