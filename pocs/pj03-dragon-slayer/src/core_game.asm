; =============================================================================
; src/core_game.asm - Shared Dragon Slayer (PC-88 LEVEL 2.0) Game Engine
;   Shared across all 4 editions (SC2 MSX1, SC4, SC5, SC7 MSX2) in Bank 1!
;   Features:
;     - 20 authentic PC-88 mazes (80x100, Banks 8..27)
;     - PC-88 1D horizontal wrap (x=-1->79,y-1; x=80->0,y+1), NO vertical wrap
;     - 2-frame Hero walking animation (VarHeroStep 0/1 x Sword/No-Sword = 4F)
;     - Gravestone monster spawning (up to 16 active monsters)
;     - Thief Ghost item-stealing & drop AI (LEVEL 2.0 floor-Cross rule)
;     - 3x3 Dragon boss -> 4 Crowns -> Stage Clear / All 20 Mazes Ending
;     - 8 LEVEL 2.0 spells (J, R, M, C, X, Z, L, F)
; =============================================================================

GameLoadStage:
    ld (VarStage), a
    add a, 8 : ld (0x7800), a
    ld hl, 0xA000 : ld de, RamMap : ld bc, 8000 : ldir
    ld a, 3 : ld (0x7800), a

    ld a, 5 : ld (VarPx), a : ld (VarPy), a
    ld (VarHomeX), a : ld (VarHomeY), a
    xor a
    ld (VarCrowns), a : ld (VarDragDead), a : ld (VarFreezeTurns), a
    ld (VarIndPos), a : ld (VarIndTick), a : ld (VarFxTimer), a
    ld (VarRetSet), a : ld (VarGhostCarry), a : ld (VarGhostSteps), a
    ld (VarSprRot), a : ld (VarSpawnTick), a : ld (VarHeroStep), a

    ; Dragon HP scales with stage (180 + stage*2, capped at 250)
    ld a, (VarStage) : add a, a : add a, 180
    cp 250 : jr c, .dhp_ok : ld a, 250
.dhp_ok:
    ld (VarDragHp), a

    ; Place Thief Ghost near (10, 9)
    ld a, 1 : ld (VarGhostAct), a
    ld a, 10 : ld (VarGhostX), a : ld a, 9 : ld (VarGhostY), a

    ; Clear all 16 monster slots & populate initial wave
    ld hl, RamMonsters : ld de, RamMonsters + 1 : ld bc, MON_MAX * MON_SIZE - 1
    ld (hl), 0 : ldir
    call SpawnMonstersInitial

    call VdpDrawHudStatic
    call VdpUpdateHud
    call VdpDrawFieldFull
    call SoundStartFanfare
    ret

; PC-88 1D horizontal wrap ONLY, NO vertical wrap!
WrapCoords:
    ld a, b
    cp 200 : jr nc, .x_neg
    cp 80  : jr c, .chk_y
    sub 80 : ld b, a : inc c : jr .chk_y
.x_neg:
    add a, 80 : ld b, a : dec c
.chk_y:
    ld a, c : cp 100 : jr c, .valid
    scf : ret
.valid:
    or a : ret

MapGetAddr:
    call WrapCoords
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld d, h : ld e, l : add hl, hl : add hl, hl : add hl, de
    ld e, b : ld d, 0 : add hl, de
    ld de, RamMap : add hl, de : ret

MapGetTileSafe:
    call WrapCoords : jr c, .oob
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld d, h : ld e, l : add hl, hl : add hl, hl : add hl, de
    ld e, b : ld d, 0 : add hl, de
    ld de, RamMap : add hl, de
    ld a, (hl) : cp 24 : ret c
    xor a : ret
.oob:
    ld a, TILE_WALL : ret

; IsInViewport: B=wx, C=wy -> CF=0 if in 11x11 viewport (returns B=rel_x, C=rel_y), else CF=1
IsInViewport:
    ld a, (VarPy) : sub 5 : ld d, a
    ld a, c : sub d : cp 11 : jr c, .dy_ok
    scf : ret
.dy_ok:
    ld e, a
    ld a, (VarPx) : sub 5 : jr nc, .x0 : add a, 80
.x0:
    ld d, a : ld a, b : sub d : jr nc, .dx0 : add a, 80
.dx0:
    cp 11 : jr nc, .out
    ld b, a : ld c, e
    or a : ret
.out:
    scf : ret

; GetHeroSpriteId: A = 0..3 (No-sword A/B or Sword A/B via VarHeroStep)
GetHeroSpriteId:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .sw
    ld a, (VarHeroStep) : and 1 : ret
.sw:
    ld a, (VarHeroStep) : and 1 : add a, 2 : ret

GameTryMove:
    push bc
    ld a, (VarPx) : add a, b : ld b, a
    ld a, (VarPy) : add a, c : ld c, a
    call WrapCoords : jr c, .mv_oob
    ld d, b : ld e, c : pop bc : jr .mv_ok
.mv_oob:
    pop bc : jp .blocked_snd
.mv_ok:
    push bc : push de : call FindMonsterAt : pop de : pop bc
    jr c, .no_mb : jp CombatHeroAttackMon
.no_mb:
    push bc : push de : ld b, d : ld c, e : call MapGetTileSafe : pop de : pop bc
    cp TILE_DRAG_AURA : jp z, CombatAttackDragon
    cp TILE_DRAG_HEAD : jr c, .nd : cp TILE_DRAG_TAIL + 1 : jp c, CombatAttackDragon
.nd:
    cp TILE_WALL : jr nz, .nw
    ld a, (VarItem) : cp TILE_RING : jp nz, .blocked_snd
    ld a, d : add a, b : ld h, a : ld a, e : add a, c : ld l, a
    push bc : push de : ld b, h : ld c, l : call WrapCoords
    jr c, .poob
    ld h, b : ld l, c : push hl : call MapGetTileSafe : pop hl : pop de : pop bc
    cp TILE_FLOOR : jp nz, .blocked_snd
    push de : ld b, h : ld c, l : call MapGetAddr : ld (hl), TILE_WALL : pop de
    push de : ld b, d : ld c, e : call MapGetAddr : ld (hl), TILE_FLOOR : pop de
    ld a, (VarHeroStep) : xor 1 : ld (VarHeroStep), a
    ld a, d : ld (VarPx), a : ld a, e : ld (VarPy), a
    ld a, 3 : call SoundPlaySfx
    jp VdpDrawFieldFull
.poob:
    pop de : pop bc : jp .blocked_snd
.nw:
    cp TILE_CHEST : jr nz, .nc
    ld a, (VarItem) : cp TILE_KEY : jp nz, .blocked_snd
    push de : ld b, d : ld c, e : call MapGetAddr
    ld a, (VarRng) : and 3 : ld c, TILE_PSTONE : jr z, .cs
    ld c, TILE_GOLD : dec a : jr z, .cs : ld c, TILE_POTION
.cs: ld (hl), c : pop de : ld a, 3 : call SoundPlaySfx
    ld de, StrMsgChest : call VdpShowMsg : jp VdpDrawFieldFull
.nc:
    cp TILE_GRAVE : jp z, .blocked_snd
    cp TILE_GATE  : jp z, .blocked_snd
    cp TILE_ROCK  : jp z, .blocked_snd
    cp TILE_CRACK : jp z, .blocked_snd

.do_step:
    push bc : push de : call VdpPreStepErase : pop de : pop bc
    ld a, (VarHeroStep) : xor 1 : ld (VarHeroStep), a
    ld a, d : ld (VarPx), a : ld a, e : ld (VarPy), a
    push bc
    ld a, 1 : call SoundPlaySfx

    ld b, d : ld c, e : call MapGetAddr : ld a, (hl)
    cp TILE_GOLD : jr nz, .cp1
    ld (hl), TILE_FLOOR : ld hl, (VarGold) : ld de, 50 : add hl, de : ld (VarGold), hl
    ld a, 3 : call SoundPlaySfx : pop bc
    call VdpScrollField
    call VdpRedrawCenterTile
    jp VdpUpdateHud
.cp1:
    cp TILE_POTION : jr nz, .cp2
    ld (hl), TILE_FLOOR : ld hl, (VarMag) : ld de, 15 : add hl, de : ld (VarMag), hl
    ld a, 3 : call SoundPlaySfx : pop bc
    call VdpScrollField
    call VdpRedrawCenterTile
    jp VdpUpdateHud
.cp2:
    cp TILE_WARP : jr nz, .cp3
    pop bc
    ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 5 : call SoundPlaySfx : ld de, StrMsgWarp : call VdpShowMsg
    call VdpDrawFieldFull : jp VdpUpdateHud
.cp3:
    cp TILE_HOME : jp nz, .step_fast
    ld hl, (VarGold) : ld de, 100 : or a : sbc hl, de : jr c, .no_gb
    ld (VarGold), hl
    ld hl, (VarMaxHp) : ld de, 10 : add hl, de : ld (VarMaxHp), hl
.no_gb:
    ld hl, (VarMaxHp) : ld (VarHp), hl
    ld a, (VarItem) : cp TILE_PSTONE : jr nz, .cc
    xor a : ld (VarItem), a : ld hl, (VarStr) : ld de, 5 : add hl, de : ld (VarStr), hl
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgStrUp : call VdpShowMsg
    pop bc : call VdpScrollField : jp VdpUpdateHud
.cc:
    cp TILE_CROWN : jr nz, .hh
    xor a : ld (VarItem), a : ld a, (VarCrowns) : inc a : ld (VarCrowns), a
    ld a, 6 : call SoundPlaySfx : ld de, StrMsgCrown : call VdpShowMsg
    ld a, (VarCrowns) : cp 4 : jr c, .hsc
    pop bc
    ld a, (VarStage) : inc a : cp 20 : jr c, .ns
    call VdpShowEnding
    xor a
.ns: jp GameLoadStage
.hh:
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgHeal : call VdpShowMsg
.hsc:
    pop bc : call VdpScrollField : jp VdpUpdateHud
.step_fast:
    pop bc
    jp VdpScrollField
.blocked_snd:
    ld a, 2 : jp SoundPlaySfx

GameSwapItem:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a : call MapGetAddr : ld a, (hl)
    cp TILE_FLOOR  : jr z, .sw : cp TILE_SWORD  : jr z, .sw : cp TILE_KEY   : jr z, .sw
    cp TILE_CROSS  : jr z, .sw : cp TILE_PSTONE : jr z, .sw : cp TILE_RING  : jr z, .sw
    cp TILE_CROWN  : jr z, .sw : ld a, 2 : jp SoundPlaySfx
.sw:
    ld b, a : ld a, (VarItem) : ld (hl), a : ld a, b : ld (VarItem), a
    ld a, 3 : call SoundPlaySfx
    call VdpRedrawCenterTile
    call VdpUpdateHud
    jp VdpUpdateEntities

CombatHeroAttackMon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .hsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp VdpShowMsg
.hsw:
    ld a, (iy+1) : ld (VarFxWx), a : ld a, (iy+2) : ld (VarFxWy), a
    ld a, 10 : ld (VarFxTimer), a
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a : ld a, (iy+3) : sub b : jr c, .md : jr z, .md
    ld (iy+3), a : ld a, (iy+4) : call ApplyHeroDamage
    ld a, 1 : ld (VarVpDirty), a
    call VdpUpdateHud : jp VdpUpdateEntities
.md:
    ld (iy+0), 0 : ld e, (iy+7) : ld d, 0 : ld hl, (VarExp) : add hl, de : ld (VarExp), hl
    ld hl, (VarMaxHp) : inc hl : inc hl : ld (VarMaxHp), hl
    ld b, (iy+1) : ld c, (iy+2) : call MapGetAddr
    ld a, (hl) : cp TILE_FLOOR : jr nz, .mdd : ld (hl), TILE_GOLD
.mdd:
    ld de, StrMsgKill : call VdpShowMsg
    call VdpDrawFieldFull : jp VdpUpdateHud

CombatAttackDragon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .dsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp VdpShowMsg
.dsw:
    ld a, d : ld (VarFxWx), a : ld a, e : ld (VarFxWy), a
    ld a, 12 : ld (VarFxTimer), a
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a : ld a, (VarDragHp) : sub b : jr c, .dd : jr z, .dd
    ld (VarDragHp), a : ld a, 18 : call ApplyHeroDamage
    ld a, 1 : ld (VarVpDirty), a
    ld de, StrMsgDragHit : call VdpShowMsg : call VdpUpdateHud : jp VdpUpdateEntities
.dd:
    ld a, 1 : ld (VarDragDead), a : ld hl, RamMap : ld bc, 8000
.cl: ld a, (hl) : cp TILE_DRAG_AURA : jr z, .ccr
    cp TILE_DRAG_HEAD : jr c, .cnx : cp TILE_DRAG_TAIL+1 : jr nc, .cnx
    ld (hl), TILE_FLOOR : jr .cnx
.ccr: ld (hl), TILE_CROWN
.cnx: inc hl : dec bc : ld a, b : or c : jr nz, .cl
    ld a, 6 : call SoundPlaySfx : ld de, StrMsgDragDie : call VdpShowMsg
    call VdpDrawFieldFull : jp VdpUpdateHud

ApplyHeroDamage:
    ld b, a : ld a, (VarItem) : cp TILE_CROSS : ret z
    ld hl, (VarHp) : ld e, b : ld d, 0 : or a : sbc hl, de
    jr c, .hd : jr z, .hd : ld (VarHp), hl : ret
.hd:
    ld hl, (VarMaxHp) : srl h : rr l : ld a, l : or h : jr nz, .ho : ld hl, 20
.ho: ld (VarHp), hl : ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgDead : call VdpShowMsg : jp VdpDrawFieldFull

GameTickIndicator:
    ld a, (VarFxTimer) : or a : jr z, .nf
    dec a : ld (VarFxTimer), a : jr nz, .nf
    ld a, 1 : ld (VarVpDirty), a
    call VdpUpdateEntities
.nf:
    ld a, (VarIndTick) : inc a : ld (VarIndTick), a : cp 5 : ret c
    xor a : ld (VarIndTick), a
    ld a, (VarIndPos) : inc a : cp 16 : jr c, .io
    xor a : ld (VarIndPos), a
    xor a : ld (VarVpDirty), a
    call EnemyTurnUpdate
    call TrySpawnFromGravestone
    call VdpUpdateIndicator
    jp VdpUpdateEntities
.io:
    ld (VarIndPos), a
    jp VdpUpdateIndicator

EnemyTurnUpdate:
    ld a, (VarFreezeTurns) : or a : jr z, .nfr
    dec a : ld (VarFreezeTurns), a : ret
.nfr:
    ld iy, RamMonsters : ld b, MON_MAX
.el:
    push bc
    ld a, (iy+0) : or a : jr z, .enx
    ld d, (iy+1) : ld e, (iy+2)
    ld a, (VarPx) : cp d : jr z, .cy : jr c, .gl : inc d : jr .tm
.gl: dec d : jr .tm
.cy: ld a, (VarPy) : cp e : jr z, .enx : jr c, .gu : inc e : jr .tm
.gu: dec e
.tm:
    ld a, (VarPx) : cp d : jr nz, .nh : ld a, (VarPy) : cp e : jr nz, .nh
    ld a, (iy+4) : call ApplyHeroDamage : call VdpUpdateHud
    ld a, 1 : ld (VarVpDirty), a : jr .enx
.nh:
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    cp TILE_FLOOR : jr z, .mo : cp TILE_GOLD : jr z, .mo : cp TILE_POTION : jr z, .mo
    jr .enx
.mo:
    ld b, d : ld c, e : call WrapCoords : jr c, .enx
    ld (iy+1), b : ld (iy+2), c
    call IsInViewport : jr c, .enx
    ld a, 1 : ld (VarVpDirty), a
.enx:
    ld de, MON_SIZE : add iy, de : pop bc : djnz .el

    ; Thief Ghost AI
    ld a, (VarGhostAct) : or a : ret z
    ld a, (VarGhostX) : ld d, a : ld a, (VarGhostY) : ld e, a

    ld a, (VarGhostCarry) : or a : jr z, .g_chase
    ld a, (VarGhostSteps) : inc a : ld (VarGhostSteps), a : cp 6 : jr c, .g_flee
    push de : ld b, d : ld c, e : call MapGetAddr : ld a, (hl)
    cp TILE_FLOOR : jr nz, .g_nodrop
    ld a, (VarGhostCarry) : ld (hl), a
    xor a : ld (VarGhostCarry), a : ld (VarGhostSteps), a
    ld a, 1 : ld (VarVpDirty), a
    call VdpDrawFieldFull
.g_nodrop:
    pop de : jr .g_rand

.g_flee:
    ld a, (VarPx) : cp d : jr z, .gf_y : jr c, .gf_r : dec d : jr .g_chk
.gf_r: inc d : jr .g_chk
.gf_y: ld a, (VarPy) : cp e : jr c, .gf_d : dec e : jr .g_chk
.gf_d: inc e : jr .g_chk

.g_chase:
    ld a, (VarItem) : or a : jr z, .g_rand
    ld a, (VarPx) : cp d : jr z, .gc_y : jr c, .gc_l : inc d : jr .g_chk
.gc_l: dec d : jr .g_chk
.gc_y: ld a, (VarPy) : cp e : jr z, .g_steal : jr c, .gc_u : inc e : jr .g_chk
.gc_u: dec e : jr .g_chk

.g_rand:
    ld a, (VarRng) : and 3
    jr z, .gr : dec a : jr z, .gll : dec a : jr z, .gd
    dec e : jr .g_chk
.gr: inc d : jr .g_chk
.gll: dec d : jr .g_chk
.gd: inc e

.g_chk:
    ld a, (VarPx) : cp d : jr nz, .g_tile
    ld a, (VarPy) : cp e : jr nz, .g_tile
.g_steal:
    ld a, (VarGhostCarry) : or a : ret nz
    ld a, (VarItem) : or a : ret z
    ld (VarGhostCarry), a
    xor a : ld (VarItem), a : ld (VarGhostSteps), a
    ld a, 7 : call SoundPlaySfx
    ld de, StrMsgSteal : call VdpShowMsg
    jp VdpUpdateHud

.g_tile:
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    cp TILE_CROSS : ret z : cp TILE_WALL : ret z : cp TILE_ROCK : ret z
    ld b, d : ld c, e : call WrapCoords : ret c
    ld a, b : ld (VarGhostX), a : ld a, c : ld (VarGhostY), a
    call IsInViewport : ret c
    ld a, 1 : ld (VarVpDirty), a
    ret

TrySpawnFromGravestone:
    ld a, (VarDragDead) : or a : ret nz
    ld a, (VarSpawnTick) : inc a : ld (VarSpawnTick), a : and 1 : ret nz

    ld iy, RamMonsters : ld b, MON_MAX
.fs_lp:
    ld a, (iy+0) : or a : jr z, .found_slot
    ld de, MON_SIZE : add iy, de : djnz .fs_lp
    ret
.found_slot:
    ld b, 6
.gr_lp:
    push bc
    ld a, (VarRng) : add a, 37 : ld (VarRng), a
    and 0x0F : sub 8 : ld c, a
    ld a, (VarPx) : add a, c : ld d, a
    ld a, (VarRng) : rrca : rrca : and 0x0F : sub 8 : ld c, a
    ld a, (VarPy) : add a, c : ld e, a
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    cp TILE_GRAVE : jr z, .got_grave
    pop bc : djnz .gr_lp
    ret
.got_grave:
    pop bc
    inc e
    ld b, d : ld c, e : call WrapCoords : ret c
    ld d, b : ld e, c
    push de : call MapGetTileSafe : pop de
    cp TILE_FLOOR : ret nz
    ld a, (VarRng) : and 7 : ld c, a
    ld a, (VarStage) : srl a : add a, c
    cp 9 : jr c, .mt_ok : ld a, 8
.mt_ok:
    ld l, a : ld h, 0 : add hl, hl : add hl, hl
    ld bc, MonTypeTable : add hl, bc
    ld (iy+0), 1
    ld (iy+1), d : ld (iy+2), e
    ld a, (hl) : ld (iy+3), a : inc hl
    ld a, (hl) : ld (iy+4), a : inc hl
    ld a, (hl) : ld (iy+5), a : inc hl
    ld (iy+6), 15
    ld a, (hl) : ld (iy+7), a
    ld a, 1 : ld (VarVpDirty), a
    ret

MonTypeTable:
    db 16,  4,  6,  5   ; Skeleton
    db 22,  6,  7,  8   ; Dino
    db 28,  7,  8, 10   ; Gargoyle
    db 24,  6,  9,  9   ; Slime
    db 34,  9, 10, 14   ; Eyeball
    db 44, 11, 11, 18   ; Reaper
    db 30,  8, 12, 12   ; Bat
    db 56, 14, 13, 24   ; Knight
    db 72, 18, 14, 32   ; Demon

FindMonsterAt:
    ld iy, RamMonsters : ld b, MON_MAX
.lp: ld a, (iy+0) : or a : jr z, .nx
    ld a, (iy+1) : cp d : jr nz, .nx : ld a, (iy+2) : cp e : jr nz, .nx : or a : ret
.nx: push de : ld de, MON_SIZE : add iy, de : pop de : djnz .lp : scf : ret

SpawnMonstersInitial:
    ld hl, InitMonTable : ld de, RamMonsters : ld bc, 8 * MON_SIZE : ldir : ret

InitMonTable:
    db 1,  8,  5, 18,  4,  6, 15,  5
    db 1,  7,  8, 20,  5,  7,  3,  6
    db 1, 14,  8, 24,  6, 10,  9, 10
    db 1, 18, 12, 28,  7, 11, 14, 12
    db 1, 24, 15, 32,  8, 12, 13, 12
    db 1, 12, 22, 28,  7,  9, 11, 10
    db 1, 32, 24, 45, 11, 11, 14, 18
    db 1, 45, 30, 55, 14, 13,  7, 25

GameCastMagic:
    ld b, a : ld a, (VarItem) : cp TILE_CROWN : jr nz, .ok
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgCrownMgc : jp VdpShowMsg
.ok:
    ld a, b
    cp 0 : jp z, MagicJump   : cp 1 : jp z, MagicReturn
    cp 2 : jp z, MagicMap    : cp 3 : jp z, MagicChange
    cp 4 : jp z, MagicBreak  : cp 5 : jp z, MagicFreeze
    cp 6 : jp z, MagicHeal   : jp MagicFlash

SpendMag:
    ld hl, (VarMag) : or a : sbc hl, de : jr c, .nm
    ld (VarMag), hl : ld a, 5 : call SoundPlaySfx : or a : ret
.nm: ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoMag : call VdpShowMsg : scf : ret

MagicJump:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld de, StrMsgJump : call VdpShowMsg : call VdpDrawFieldFull : jp VdpUpdateHud

MagicReturn:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarRetSet) : or a : jr nz, .dr
    ld a, 1 : ld (VarRetSet), a : ld a, (VarPx) : ld (VarRetX), a : ld a, (VarPy) : ld (VarRetY), a
    ld de, StrMsgRetSet : call VdpShowMsg : jp VdpUpdateHud
.dr: ld a, (VarRetX) : ld (VarPx), a : ld a, (VarRetY) : ld (VarPy), a
    ld de, StrMsgRetGo : call VdpShowMsg : call VdpDrawFieldFull : jp VdpUpdateHud

MagicMap:
    ld de, 5 : call SpendMag : ret c
    ld de, StrMsgMap : call VdpShowMsg
    call VdpDrawRadarMap
    call VdpDrawFieldFull : jp VdpUpdateHud

MagicChange:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .cw
    ld de, StrMsgChange : call VdpShowMsg : call VdpDrawFieldFull : jp VdpUpdateHud
.cw: call WrapCoords : ret c : call MapGetAddr : ld a, (hl) : cp TILE_WALL : ret nz : ld (hl), TILE_FLOOR : ret

MagicBreak:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .bk
    ld de, StrMsgBreak : call VdpShowMsg : call VdpDrawFieldFull : jp VdpUpdateHud
.bk: call WrapCoords : ret c : call MapGetAddr : ld a, (hl) : cp TILE_ROCK : jr z, .db : cp TILE_CHEST : jr z, .db : ret
.db: ld (hl), TILE_FLOOR : ret

MagicFreeze:
    ld de, 20 : call SpendMag : ret c : ld a, 12 : ld (VarFreezeTurns), a
    ld de, StrMsgFreeze : call VdpShowMsg : jp VdpUpdateHud

MagicHeal:
    ld de, 20 : call SpendMag : ret c : ld hl, (VarMaxHp) : ld (VarHp), hl
    ld de, StrMsgHeal : call VdpShowMsg : jp VdpUpdateHud

MagicFlash:
    ld de, 30 : call SpendMag : ret c
    ld iy, RamMonsters : ld b, MON_MAX
.fl: push bc : ld a, (iy+0) : or a : jr z, .fn
    ld b, (iy+1) : ld c, (iy+2) : call IsInViewport : jr c, .fn : ld (iy+0), 0
.fn: ld de, MON_SIZE : add iy, de : pop bc : djnz .fl
    ld de, StrMsgFlash : call VdpShowMsg
    call VdpDrawFieldFull : jp VdpUpdateHud
