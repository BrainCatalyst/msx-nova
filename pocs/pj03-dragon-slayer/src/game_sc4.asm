; =============================================================================
; src/game_sc4.asm - Dragon Slayer (PC-88 LEVEL 2.0) Full Engine for MSX2 SCREEN 4
;   - 60fps Name Table scrolling (484B/step) + Mode 2 per-line color HW Sprites
;   - Authentic PC-88 1D horizontal wrap (no vertical wrap)
;   - Gravestone automatic monster spawning (up to 16 active monsters!)
;   - Thief Ghost item-stealing & drop AI (LEVEL 2.0 floor-Cross blocking rule!)
;   - Sprite priority rotation (zero permanent dropout even in dense swarms!)
;   - Real 16x16 equipped item icon in HUD + dynamic indicator progress gauge
;   - All 20 authentic PC-88 stages + Victory Ending
; =============================================================================

TILE_FLOOR      equ 0
TILE_WALL       equ 1
TILE_HOME       equ 2
TILE_GRAVE      equ 3
TILE_DRAG_AURA  equ 4
TILE_GATE       equ 5
TILE_CHEST      equ 6
TILE_DRAG_HEAD  equ 7
TILE_DRAG_LWING equ 8
TILE_DRAG_RWING equ 9
TILE_DRAG_BODY  equ 10
TILE_DRAG_TAIL  equ 11
TILE_SWORD      equ 12
TILE_GOLD       equ 13
TILE_KEY        equ 14
TILE_CROSS      equ 15
TILE_PSTONE     equ 16
TILE_RING       equ 17
TILE_CROWN      equ 18
TILE_POTION     equ 19
TILE_ROCK       equ 20
TILE_CRACK      equ 21
TILE_WARP       equ 22
TILE_SKEL       equ 23

MON_MAX         equ 16
MON_SIZE        equ 8

; -----------------------------------------------------------------------------
; GameLoadStage: A = stage index (0..19 -> Bank 8..27)
; -----------------------------------------------------------------------------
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
    ld (VarSprRot), a : ld (VarSpawnTick), a

    ; Dragon HP scales with stage (180 + stage*3, capped at 250)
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

    call UiDrawStaticHud
    call UiUpdateHud
    call MapDrawViewport
    call SpritesUpdateAll
    call SoundStartFanfare
    ret

; -----------------------------------------------------------------------------
; WrapCoords: PC-88 1D horizontal wrap (x=-1->79,y-1; x=80->0,y+1), NO vertical wrap!
; -----------------------------------------------------------------------------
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

; -----------------------------------------------------------------------------
; MapDrawViewport: 11x11 Name Table rewrite (484 bytes total = <1ms!)
; -----------------------------------------------------------------------------
MapDrawViewport:
    ld a, (VarPy) : sub 5 : ld (VarVpY), a
    ld a, 1 : ld (VarScrRow), a
    ld a, 11 : ld (VarVpRowCnt), a
.row_lp:
    ld a, (VarScrRow) : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld de, VRAM_NAME : add hl, de
    push hl

    ld a, (VarPx) : sub 5 : ld b, a
    ld a, (VarVpY) : ld c, a
    ld de, BufRowTop : ld ix, BufRowBot
    ld a, 11
.col_lp:
    push af : push bc : push de
    call MapGetTileSafe
    add a, a : add a, a
    pop de
    ld (de), a : inc de : inc a
    ld (de), a : inc de : inc a
    ld (ix+0), a : inc ix : inc a
    ld (ix+0), a : inc ix
    pop bc : inc b : pop af
    dec a : jr nz, .col_lp

    pop hl : push hl
    ld de, BufRowTop : ld bc, 22 : call VdpWriteBlock
    pop hl : ld de, 32 : add hl, de
    ld de, BufRowBot : ld bc, 22 : call VdpWriteBlock

    ld a, (VarVpY) : inc a : ld (VarVpY), a
    ld a, (VarScrRow) : add a, 2 : ld (VarScrRow), a
    ld a, (VarVpRowCnt) : dec a : ld (VarVpRowCnt), a
    jr nz, .row_lp
    ret

; -----------------------------------------------------------------------------
; SpritesUpdateAll: Mode 2 HW Sprites with priority rotation for swarm safety!
; -----------------------------------------------------------------------------
SpritesUpdateAll:
    ld ix, BufSat
    xor a : ld (VarSprIdx), a

    ; Sprite 0: Hero at viewport center (X=80, Y=87)
    ld a, (VarItem) : cp TILE_SWORD : ld a, 1 : jr z, .hs : xor a
.hs:
    ld b, 80 : ld c, 87 : call AddMode2Sprite

    ; Sprite 1: Indicator runner at bottom-right (X=176 + IndPos*4, Y=167)
    ld a, (VarIndPos) : add a, a : add a, a : add a, 176 : ld b, a
    ld c, 167 : ld a, 15 : call AddMode2Sprite

    ; Attack FX (Zound!)
    ld a, (VarFxTimer) : or a : jr z, .no_fx
    ld a, (VarFxX) : ld b, a : ld a, (VarFxY) : ld c, a : ld a, 3 : call AddMode2Sprite
.no_fx:

    ; Thief Ghost
    ld a, (VarGhostAct) : or a : jr z, .no_g
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    call WorldToScreenXY : jr c, .no_g
    ld a, 2 : call AddMode2Sprite
.no_g:

    ; Active Monsters with rotating start index (prevents permanent >8/line dropout)
    ld a, (VarSprRot) : inc a : and 0x0F : ld (VarSprRot), a
    ld c, a                 ; C = current monster index (0..15)
    ld b, MON_MAX
.m_lp:
    push bc
    ; IY = RamMonsters + C * 8
    ld l, c : ld h, 0 : add hl, hl : add hl, hl : add hl, hl
    ld de, RamMonsters : add hl, de : push hl : pop iy
    ld a, (iy+0) : or a : jr z, .m_nx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreenXY : jr c, .m_nx
    ld a, (iy+5) : call AddMode2Sprite
.m_nx:
    pop bc
    inc c : ld a, c : and 0x0F : ld c, a
    djnz .m_lp

    ; Terminate Mode 2 SAT with 0xD8
    ld (ix+0), 0xD8 : ld (ix+1), 0 : ld (ix+2), 0 : ld (ix+3), 0
    ld hl, VRAM_SAT : ld de, BufSat : ld bc, 96 : jp VdpWriteBlock

AddMode2Sprite:
    ; Guard max 22 sprites
    ld h, a
    ld a, (VarSprIdx) : cp 22 : ret nc
    ld a, h
    ld (ix+0), c : ld (ix+1), b
    push af
    add a, a : add a, a : ld (ix+2), a : ld (ix+3), 0
    ld de, 4 : add ix, de
    pop af
    push bc : push hl
    ld l, a : ld h, 0 : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld de, SprM2ColData : add hl, de : ex de, hl
    ld a, (VarSprIdx) : inc a : ld (VarSprIdx), a : dec a
    ld l, a : ld h, 0 : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld bc, VRAM_SCOL : add hl, bc
    ld a, 2 : ld (0x7000), a
    ld bc, 16 : call VdpWriteBlock
    pop hl : pop bc
    ret

WorldToScreenXY:
    ld a, (VarPy) : sub 5 : ld d, a
    ld a, c : sub d : cp 11 : jr c, .dy_ok
    scf : ret
.dy_ok:
    add a, a : add a, a : add a, a : add a, a : add a, 7 : ld e, a
    ld a, (VarPx) : sub 5 : jr nc, .x0 : add a, 80
.x0:
    ld d, a : ld a, b : sub d : jr nc, .dx0 : add a, 80
.dx0:
    cp 11 : jr nc, .out
    add a, a : add a, a : add a, a : add a, a : ld b, a : ld c, e
    or a : ret
.out:
    scf : ret

; -----------------------------------------------------------------------------
; HUD Drawing (Compact 10-col right panel + real 16x16 Item Icon + Indicator bar)
; -----------------------------------------------------------------------------
UiDrawStaticHud:
    ld b, 0  : ld c, 0  : ld de, StrTopBanner : ld a, 192 : call PrintStr
    ld b, 0  : ld c, 23 : ld de, StrBotHint   : ld a, 128 : call PrintStr
    ld b, 23 : ld c, 1  : ld de, StrLblStg    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 3  : ld de, StrLblHp     : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 5  : ld de, StrLblStr    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 7  : ld de, StrLblMag    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 9  : ld de, StrLblExp    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 11 : ld de, StrLblGld    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 13 : ld de, StrLblCrw    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 15 : ld de, StrLblItm    : ld a, 192 : call PrintStr
    ld b, 23 : ld c, 19 : ld de, StrMagic1    : ld a, 128 : call PrintStr
    ld b, 23 : ld c, 20 : ld de, StrMagic2    : ld a, 128 : call PrintStr
    ret

UiUpdateHud:
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 26 : ld c, 1 : call PrintNum5
    ld hl, (VarHp)   : ld b, 26 : ld c, 4  : call PrintNum5
    ld hl, (VarStr)  : ld b, 26 : ld c, 6  : call PrintNum5
    ld hl, (VarMag)  : ld b, 26 : ld c, 8  : call PrintNum5
    ld hl, (VarExp)  : ld b, 26 : ld c, 10 : call PrintNum5
    ld hl, (VarGold) : ld b, 26 : ld c, 12 : call PrintNum5

    ld a, (VarCrowns) : add a, '0' : ld (BufNumStr), a
    ld a, '/' : ld (BufNumStr+1), a : ld a, '4' : ld (BufNumStr+2), a
    xor a : ld (BufNumStr+3), a
    ld b, 28 : ld c, 13 : ld de, BufNumStr : ld a, 128 : call PrintStr

    ; Real 16x16 Item Tile Graphic at col 23, row 16 (2x2 chars!) + name at col 26, row 16
    ld a, (VarItem) : ld b, 23 : ld c, 16 : call DrawTile2x2
    ld a, (VarItem) : ld de, StrItmNone
    cp TILE_SWORD  : jr nz, .i1 : ld de, StrItmSword  : jr .ip
.i1: cp TILE_KEY   : jr nz, .i2 : ld de, StrItmKey    : jr .ip
.i2: cp TILE_CROSS : jr nz, .i3 : ld de, StrItmCross  : jr .ip
.i3: cp TILE_PSTONE: jr nz, .i4 : ld de, StrItmPStone : jr .ip
.i4: cp TILE_RING  : jr nz, .i5 : ld de, StrItmRing   : jr .ip
.i5: cp TILE_CROWN : jr nz, .ip : ld de, StrItmCrown
.ip:
    ld b, 26 : ld c, 16 : ld a, 128 : call PrintStr
    jp UiDrawIndicatorBar

; Dynamic Indicator Progress Gauge on row 22 (cols 22..30)
UiDrawIndicatorBar:
    ld hl, VRAM_NAME + 22*32 + 22
    call VdpSetWriteAddr
    ld a, (VarIndPos) : srl a : inc a : ld b, a ; 1..8 green bars
    ld c, 9
.bl:
    ld a, b : or a : jr z, .b_off
    dec b : ld a, 96 : jr .b_out
.b_off:
    ld a, 97
.b_out:
    out (VDP_DATA), a
    dec c : jr nz, .bl
    ret

UiShowMsg:
    ld b, 0 : ld c, 23 : ld a, 192 : jp PrintStr

; -----------------------------------------------------------------------------
; GameTryMove
; -----------------------------------------------------------------------------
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
    ld a, 3 : call SoundPlaySfx : jr .do_step
.poob:
    pop de : pop bc : jp .blocked_snd
.nw:
    cp TILE_CHEST : jr nz, .nc
    ld a, (VarItem) : cp TILE_KEY : jp nz, .blocked_snd
    push de : ld b, d : ld c, e : call MapGetAddr
    ld a, (VarRng) : and 3 : ld c, TILE_PSTONE : jr z, .cs
    ld c, TILE_GOLD : dec a : jr z, .cs : ld c, TILE_POTION
.cs: ld (hl), c : pop de : ld a, 3 : call SoundPlaySfx
    ld de, StrMsgChest : call UiShowMsg : jp MapDrawViewport
.nc:
    cp TILE_GRAVE : jp z, .blocked_snd
    cp TILE_GATE  : jp z, .blocked_snd
    cp TILE_ROCK  : jp z, .blocked_snd
    cp TILE_CRACK : jp z, .blocked_snd
.do_step:
    ld a, d : ld (VarPx), a : ld a, e : ld (VarPy), a
    ld a, 1 : call SoundPlaySfx
    ld b, d : ld c, e : call MapGetAddr : ld a, (hl)
    cp TILE_GOLD : jr nz, .cp1
    ld (hl), TILE_FLOOR : ld hl, (VarGold) : ld de, 50 : add hl, de : ld (VarGold), hl
    ld a, 3 : call SoundPlaySfx : jp .ast
.cp1:
    cp TILE_POTION : jr nz, .cp2
    ld (hl), TILE_FLOOR : ld hl, (VarMag) : ld de, 15 : add hl, de : ld (VarMag), hl
    ld a, 3 : call SoundPlaySfx : jp .ast
.cp2:
    cp TILE_WARP : jr nz, .cp3
    ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 5 : call SoundPlaySfx : ld de, StrMsgWarp : call UiShowMsg : jp .ast
.cp3:
    cp TILE_HOME : jr nz, .ast_fast
    ; Home: full HP restore + Gold converts to MaxHP bonus!
    ld hl, (VarGold) : ld de, 100 : or a : sbc hl, de : jr c, .no_gb
    ld (VarGold), hl
    ld hl, (VarMaxHp) : ld de, 10 : add hl, de : ld (VarMaxHp), hl
.no_gb:
    ld hl, (VarMaxHp) : ld (VarHp), hl
    ld a, (VarItem) : cp TILE_PSTONE : jr nz, .cc
    xor a : ld (VarItem), a : ld hl, (VarStr) : ld de, 5 : add hl, de : ld (VarStr), hl
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgStrUp : call UiShowMsg : jp .ast
.cc:
    cp TILE_CROWN : jr nz, .hh
    xor a : ld (VarItem), a : ld a, (VarCrowns) : inc a : ld (VarCrowns), a
    ld a, 6 : call SoundPlaySfx : ld de, StrMsgCrown : call UiShowMsg
    ld a, (VarCrowns) : cp 4 : jr c, .ast
    ; 4 Crowns -> Next stage or All 20 Stages Victory!
    ld a, (VarStage) : inc a : cp 20 : jr c, .ns
    call ShowEndingScreen
    xor a
.ns: jp GameLoadStage
.hh:
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgHeal : call UiShowMsg
.ast:
    call UiUpdateHud
.ast_fast:
    call MapDrawViewport
    jp SpritesUpdateAll
.blocked_snd:
    ld a, 2 : jp SoundPlaySfx

GameSwapItem:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a : call MapGetAddr : ld a, (hl)
    cp TILE_FLOOR : jr z, .sw : cp TILE_SWORD : jr z, .sw : cp TILE_KEY : jr z, .sw
    cp TILE_CROSS : jr z, .sw : cp TILE_PSTONE : jr z, .sw : cp TILE_RING : jr z, .sw
    cp TILE_CROWN : jr z, .sw : ld a, 2 : jp SoundPlaySfx
.sw:
    ld b, a : ld a, (VarItem) : ld (hl), a : ld a, b : ld (VarItem), a
    ld a, 3 : call SoundPlaySfx
    call MapDrawViewport : call UiUpdateHud : jp SpritesUpdateAll

; -----------------------------------------------------------------------------
; Combat
; -----------------------------------------------------------------------------
CombatHeroAttackMon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .hsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp UiShowMsg
.hsw:
    ld b, (iy+1) : ld c, (iy+2) : call WorldToScreenXY : jr c, .nfx
    ld a, b : ld (VarFxX), a : ld a, c : ld (VarFxY), a : ld a, 10 : ld (VarFxTimer), a
.nfx:
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a : ld a, (iy+3) : sub b : jr c, .md : jr z, .md
    ld (iy+3), a : ld a, (iy+4) : call ApplyHeroDamage
    call UiUpdateHud : jp SpritesUpdateAll
.md:
    ld (iy+0), 0 : ld e, (iy+7) : ld d, 0 : ld hl, (VarExp) : add hl, de : ld (VarExp), hl
    ld hl, (VarMaxHp) : inc hl : inc hl : ld (VarMaxHp), hl
    ld b, (iy+1) : ld c, (iy+2) : call MapGetAddr
    ld a, (hl) : cp TILE_FLOOR : jr nz, .mdd : ld (hl), TILE_GOLD
.mdd:
    ld de, StrMsgKill : call UiShowMsg
    call MapDrawViewport : call UiUpdateHud : jp SpritesUpdateAll

CombatAttackDragon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .dsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp UiShowMsg
.dsw:
    ld a, 80 : ld (VarFxX), a : ld a, 71 : ld (VarFxY), a : ld a, 12 : ld (VarFxTimer), a
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a : ld a, (VarDragHp) : sub b : jr c, .dd : jr z, .dd
    ld (VarDragHp), a : ld a, 18 : call ApplyHeroDamage
    ld de, StrMsgDragHit : call UiShowMsg : call UiUpdateHud : jp SpritesUpdateAll
.dd:
    ld a, 1 : ld (VarDragDead), a : ld hl, RamMap : ld bc, 8000
.cl: ld a, (hl) : cp TILE_DRAG_AURA : jr z, .ccr
    cp TILE_DRAG_HEAD : jr c, .cnx : cp TILE_DRAG_TAIL+1 : jr nc, .cnx
    ld (hl), TILE_FLOOR : jr .cnx
.ccr: ld (hl), TILE_CROWN
.cnx: inc hl : dec bc : ld a, b : or c : jr nz, .cl
    ld a, 6 : call SoundPlaySfx : ld de, StrMsgDragDie : call UiShowMsg
    call MapDrawViewport : call UiUpdateHud : jp SpritesUpdateAll

ApplyHeroDamage:
    ld b, a : ld a, (VarItem) : cp TILE_CROSS : ret z
    ld hl, (VarHp) : ld e, b : ld d, 0 : or a : sbc hl, de
    jr c, .hd : jr z, .hd : ld (VarHp), hl : ret
.hd:
    ld hl, (VarMaxHp) : srl h : rr l : ld a, l : or h : jr nz, .ho : ld hl, 20
.ho: ld (VarHp), hl : ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgDead : call UiShowMsg : jp MapDrawViewport

; -----------------------------------------------------------------------------
; Indicator & Enemy Turn (Gravestone Spawning + Thief Ghost Stealing!)
; -----------------------------------------------------------------------------
GameTickIndicator:
    ld a, (VarFxTimer) : or a : jr z, .nf
    dec a : ld (VarFxTimer), a
.nf:
    ld a, (VarIndTick) : inc a : ld (VarIndTick), a : cp 5 : ret c
    xor a : ld (VarIndTick), a
    ld a, (VarIndPos) : inc a : cp 16 : jr c, .io
    xor a : ld (VarIndPos), a
    call EnemyTurnUpdate
    call TrySpawnFromGravestone
    call UiDrawIndicatorBar
    jp SpritesUpdateAll
.io:
    ld (VarIndPos), a
    call UiDrawIndicatorBar
    jp SpritesUpdateAll

EnemyTurnUpdate:
    ld a, (VarFreezeTurns) : or a : jr z, .nfr
    dec a : ld (VarFreezeTurns), a : ret
.nfr:
    ; 1. Move all active monsters (blocked by walls & floor CROSS!)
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
    ld a, (iy+4) : call ApplyHeroDamage : call UiUpdateHud : jr .enx
.nh:
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    cp TILE_FLOOR : jr z, .mo : cp TILE_GOLD : jr z, .mo : cp TILE_POTION : jr z, .mo
    jr .enx
.mo:
    ld b, d : ld c, e : call WrapCoords : jr c, .enx
    ld (iy+1), b : ld (iy+2), c
.enx:
    ld de, MON_SIZE : add iy, de : pop bc : djnz .el

    ; 2. Thief Ghost AI (LEVEL 2.0: chases hero to steal held item, flees & drops it,
    ;    cannot cross floor CROSS tile 15!)
    ld a, (VarGhostAct) : or a : ret z
    ld a, (VarGhostX) : ld d, a : ld a, (VarGhostY) : ld e, a

    ; If carrying a stolen item: flee 6 steps then drop on empty floor!
    ld a, (VarGhostCarry) : or a : jr z, .g_chase
    ld a, (VarGhostSteps) : inc a : ld (VarGhostSteps), a : cp 6 : jr c, .g_flee
    ; Try to drop stolen item on current ghost tile if floor
    push de : ld b, d : ld c, e : call MapGetAddr : ld a, (hl)
    cp TILE_FLOOR : jr nz, .g_nodrop
    ld a, (VarGhostCarry) : ld (hl), a
    xor a : ld (VarGhostCarry), a : ld (VarGhostSteps), a
    call MapDrawViewport
.g_nodrop:
    pop de : jr .g_rand

.g_flee:
    ; Move away from hero
    ld a, (VarPx) : cp d : jr z, .gf_y : jr c, .gf_r : dec d : jr .g_chk
.gf_r: inc d : jr .g_chk
.gf_y: ld a, (VarPy) : cp e : jr c, .gf_d : dec e : jr .g_chk
.gf_d: inc e : jr .g_chk

.g_chase:
    ; If hero holds an item, chase hero; else wander randomly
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
    ; Contact with Hero while hero holds an item -> STEAL IT (even Cross or Crown in L2.0!)
    ld a, (VarPx) : cp d : jr nz, .g_tile
    ld a, (VarPy) : cp e : jr nz, .g_tile
.g_steal:
    ld a, (VarGhostCarry) : or a : ret nz
    ld a, (VarItem) : or a : ret z
    ld (VarGhostCarry), a
    xor a : ld (VarItem), a : ld (VarGhostSteps), a
    ld a, 7 : call SoundPlaySfx
    ld de, StrMsgSteal : call UiShowMsg
    jp UiUpdateHud

.g_tile:
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    ; LEVEL 2.0 RULE: Ghost CANNOT step on floor CROSS (15) or walls!
    cp TILE_CROSS : ret z : cp TILE_WALL : ret z : cp TILE_ROCK : ret z
    ld b, d : ld c, e : call WrapCoords : ret c
    ld a, b : ld (VarGhostX), a : ld a, c : ld (VarGhostY), a : ret

; -----------------------------------------------------------------------------
; TrySpawnFromGravestone: Every 2 enemy turns, scan viewport area for a GRAVE (3)
;   and spawn a stage-scaled monster on an adjacent empty floor if a slot is free!
; -----------------------------------------------------------------------------
TrySpawnFromGravestone:
    ld a, (VarDragDead) : or a : ret nz   ; No more spawns after Dragon dies!
    ld a, (VarSpawnTick) : inc a : ld (VarSpawnTick), a : and 1 : ret nz

    ; Find free monster slot -> IY
    ld iy, RamMonsters : ld b, MON_MAX
.fs_lp:
    ld a, (iy+0) : or a : jr z, .found_slot
    ld de, MON_SIZE : add iy, de : djnz .fs_lp
    ret                     ; All 16 slots full
.found_slot:
    ; Sample 6 random offsets within +-8 tiles of hero looking for TILE_GRAVE (3)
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
    ; Try spawning 1 tile south of gravestone (d, e+1) if empty floor (blocked if walled/crossed!)
    inc e
    ld b, d : ld c, e : call WrapCoords : ret c
    ld d, b : ld e, c
    push de : call MapGetTileSafe : pop de
    cp TILE_FLOOR : ret nz
    ; Populate monster from Stage-scaled template (9 monster types: spr 6..14)
    ld a, (VarRng) : and 7 : ld c, a
    ld a, (VarStage) : srl a : add a, c
    cp 9 : jr c, .mt_ok : ld a, 8
.mt_ok:
    ld l, a : ld h, 0 : add hl, hl : add hl, hl ; 4 bytes/type: hp, str, spr, exp
    ld bc, MonTypeTable : add hl, bc
    ld (iy+0), 1
    ld (iy+1), d : ld (iy+2), e
    ld a, (hl) : ld (iy+3), a : inc hl ; hp
    ld a, (hl) : ld (iy+4), a : inc hl ; str
    ld a, (hl) : ld (iy+5), a : inc hl ; spr_id (6..14)
    ld (iy+6), 15
    ld a, (hl) : ld (iy+7), a          ; exp
    ret

; 9 Monster Types (hp, str, spr_id, exp)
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

; -----------------------------------------------------------------------------
; Magic System (PC-88 LEVEL 2.0 8 Spells: J, R, M, C, X, Z, L, F)
; -----------------------------------------------------------------------------
GameCastMagic:
    ld b, a : ld a, (VarItem) : cp TILE_CROWN : jr nz, .ok
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgCrownMgc : jp UiShowMsg
.ok:
    ld a, b
    cp 0 : jp z, MagicJump   : cp 1 : jp z, MagicReturn
    cp 2 : jp z, MagicMap    : cp 3 : jp z, MagicChange
    cp 4 : jp z, MagicBreak  : cp 5 : jp z, MagicFreeze
    cp 6 : jp z, MagicHeal   : jp MagicFlash

SpendMag:
    ld hl, (VarMag) : or a : sbc hl, de : jr c, .nm
    ld (VarMag), hl : ld a, 5 : call SoundPlaySfx : or a : ret
.nm: ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoMag : call UiShowMsg : scf : ret

MagicJump:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld de, StrMsgJump : call UiShowMsg : call MapDrawViewport : call UiUpdateHud : jp SpritesUpdateAll

MagicReturn:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarRetSet) : or a : jr nz, .dr
    ld a, 1 : ld (VarRetSet), a : ld a, (VarPx) : ld (VarRetX), a : ld a, (VarPy) : ld (VarRetY), a
    ld de, StrMsgRetSet : call UiShowMsg : jp UiUpdateHud
.dr: ld a, (VarRetX) : ld (VarPx), a : ld a, (VarRetY) : ld (VarPy), a
    ld de, StrMsgRetGo : call UiShowMsg : call MapDrawViewport : call UiUpdateHud : jp SpritesUpdateAll

MagicMap:
    ld de, 5 : call SpendMag : ret c
    xor a : ld (VarTmpY), a
.my: ld a, (VarTmpY) : add a, 2 : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld de, VRAM_NAME + 1 : add hl, de : call VdpSetWriteAddr
    xor a : ld (VarTmpX), a
.mx: ld a, (VarTmpX) : add a, a : add a, a : ld b, a
    ld a, (VarTmpY) : ld c, a : add a, a : add a, a : add a, c : ld c, a
    call MapGetTileSafe
    cp TILE_WALL : ld a, 96 : jr z, .mo
    cp TILE_DRAG_BODY : ld a, 98 : jr z, .mo
    cp TILE_HOME : ld a, 99 : jr z, .mo : ld a, 97
.mo: out (VDP_DATA), a
    ld a, (VarTmpX) : inc a : ld (VarTmpX), a : cp 20 : jr nz, .mx
    ld a, (VarTmpY) : inc a : ld (VarTmpY), a : cp 20 : jr nz, .my
    ld de, StrMsgMap : call UiShowMsg
    ld b, 75
.mw: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .mw
    call MapDrawViewport : jp UiUpdateHud

MagicChange:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .cw
    ld de, StrMsgChange : call UiShowMsg : call MapDrawViewport : jp UiUpdateHud
.cw: call WrapCoords : ret c : call MapGetAddr : ld a, (hl) : cp TILE_WALL : ret nz : ld (hl), TILE_FLOOR : ret

MagicBreak:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .bk
    ld de, StrMsgBreak : call UiShowMsg : call MapDrawViewport : jp UiUpdateHud
.bk: call WrapCoords : ret c : call MapGetAddr : ld a, (hl) : cp TILE_ROCK : jr z, .db : cp TILE_CHEST : jr z, .db : ret
.db: ld (hl), TILE_FLOOR : ret

MagicFreeze:
    ld de, 20 : call SpendMag : ret c : ld a, 12 : ld (VarFreezeTurns), a
    ld de, StrMsgFreeze : call UiShowMsg : jp UiUpdateHud

MagicHeal:
    ld de, 20 : call SpendMag : ret c : ld hl, (VarMaxHp) : ld (VarHp), hl
    ld de, StrMsgHeal : call UiShowMsg : jp UiUpdateHud

MagicFlash:
    ld de, 30 : call SpendMag : ret c
    ld iy, RamMonsters : ld b, MON_MAX
.fl: push bc : ld a, (iy+0) : or a : jr z, .fn
    ld b, (iy+1) : ld c, (iy+2) : call WorldToScreenXY : jr c, .fn : ld (iy+0), 0
.fn: ld de, MON_SIZE : add iy, de : pop bc : djnz .fl
    ld de, StrMsgFlash : call UiShowMsg : call UiUpdateHud : jp SpritesUpdateAll

; -----------------------------------------------------------------------------
; ShowEndingScreen: All 20 Stages Conquered!
; -----------------------------------------------------------------------------
ShowEndingScreen:
    ld hl, VRAM_SAT : ld bc, 128 : ld a, 0xD8 : call VdpFill
    ld hl, VRAM_NAME : ld bc, 768 : ld a, 128 : call VdpFill
    ld b, 6 : ld c, 7  : ld de, StrEnd1 : ld a, 192 : call PrintStr
    ld b, 4 : ld c, 10 : ld de, StrEnd2 : ld a, 128 : call PrintStr
    ld b, 5 : ld c, 14 : ld de, StrEnd3 : ld a, 192 : call PrintStr
    call SoundStartFanfare
.el:
    call WaitVSync : call SoundUpdate
    call ReadInputCombined : bit 0, a : jr z, .el
    ret
