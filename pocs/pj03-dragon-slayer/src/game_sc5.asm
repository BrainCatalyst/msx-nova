; =============================================================================
; src/game_sc5.asm - Dragon Slayer (PC-88 LEVEL 2.0) for MSX2 SCREEN 5 (256x212)
;   Fast 16x16 HMMM Block-Scroll (1 HMMM + 11 edge tiles) + Mode 2 HW Sprites!
;   Mapped in Bank 1 (0x6000 - 0x7FFF)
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

MON_MAX         equ 12
MON_SIZE        equ 8

GameLoadStage:
    ld (VarStage), a
    add a, 8 : ld (0x7800), a
    ld hl, 0xA000 : ld de, RamMap : ld bc, 8000 : ldir
    ld a, 3 : ld (0x7800), a

    ld a, 5 : ld (VarPx), a : ld (VarPy), a
    ld (VarHomeX), a : ld (VarHomeY), a
    xor a
    ld (VarCrowns), a : ld (VarDragDead), a : ld (VarFreezeTurns), a
    ld (VarIndPos), a : ld (VarIndTick), a : ld (VarFxTimer), a : ld (VarRetSet), a
    ld a, 200 : ld (VarDragHp), a

    ld a, 1 : ld (VarGhostAct), a
    ld a, 9 : ld (VarGhostX), a : ld a, 8 : ld (VarGhostY), a

    ld hl, RamMonsters : ld de, RamMonsters + 1 : ld bc, MON_MAX * MON_SIZE - 1
    ld (hl), 0 : ldir
    call SpawnMonstersInitial
    call VdpClearScreen
    call UiDrawStaticHud
    call UiUpdateHud
    call RenderViewportFull
    call SpritesUpdateAll
    call SoundStartFanfare
    ret

; PC-88 1D horizontal wrap (x=-1->79,y-1; x=80->0,y+1), NO vertical wrap!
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

; Full 11x11 BG tile redraw (16x16 HMMM, X=0..175, Y=16..191)
RenderViewportFull:
    ld a, (VarPy) : sub 5 : ld (VarVpY), a
    ld hl, 16 : ld (VarScrY), hl
    ld a, 11 : ld (VarVpRowCnt), a
.row_lp:
    ld a, (VarPx) : sub 5 : ld (VarVpX), a
    ld hl, 0 : ld (VarScrX), hl
    ld b, 11
.col_lp:
    push bc
    ld a, (VarVpX) : ld b, a : ld a, (VarVpY) : ld c, a
    call MapGetTileSafe
    ld hl, (VarScrX) : ld de, (VarScrY) : call BlitTileHMMM
    ld hl, (VarScrX) : ld de, 16 : add hl, de : ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc : djnz .col_lp
    ld hl, (VarScrY) : ld de, 16 : add hl, de : ld (VarScrY), hl
    ld a, (VarVpY) : inc a : ld (VarVpY), a
    ld a, (VarVpRowCnt) : dec a : ld (VarVpRowCnt), a
    jr nz, .row_lp
    jp VdpWaitCmd

; Fast 1-block HMMM scroll + 11 edge tiles only!
; Because Hero/Ghost/Monsters are Mode 2 HW Sprites, NO erase or LMMM needed!!
ScrollViewportHMMM:
    ld a, b : or a : jp z, .chk_v
    cp 1 : jr z, .sc_right
    ; Left (dx=-1): shift 160x176 RIGHT by 16px (DIX=1)
    ld hl, 158 : ld (RamCmd+0), hl : ld hl, 16 : ld (RamCmd+2), hl
    ld hl, 174 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 160 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld a, 0x04 : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 0 : ld a, (VarPx) : sub 5 : jr .draw_col
.sc_right:
    ld hl, 16 : ld (RamCmd+0), hl : ld hl, 16 : ld (RamCmd+2), hl
    ld hl, 0  : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 160 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 160 : ld a, (VarPx) : add a, 5
.draw_col:
    ld (VarScrX), hl : ld (VarVpX), a
    ld a, (VarPy) : sub 5 : ld (VarVpY), a
    ld hl, 16 : ld (VarScrY), hl : ld b, 11
.dc_lp:
    push bc
    ld a, (VarVpX) : ld b, a : ld a, (VarVpY) : ld c, a
    call MapGetTileSafe
    ld hl, (VarScrX) : ld de, (VarScrY) : call BlitTileHMMM
    ld hl, (VarScrY) : ld de, 16 : add hl, de : ld (VarScrY), hl
    ld a, (VarVpY) : inc a : ld (VarVpY), a
    pop bc : djnz .dc_lp
    jp VdpWaitCmd
.chk_v:
    ld a, c : cp 1 : jr z, .sc_down
    ; Up (dy=-1): shift 176x160 DOWN by 16px (DIY=1)
    ld hl, 0 : ld (RamCmd+0), hl : ld hl, 175 : ld (RamCmd+2), hl
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 191 : ld (RamCmd+6), hl
    ld hl, 176 : ld (RamCmd+8), hl : ld hl, 160 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld a, 0x08 : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 16 : ld a, (VarPy) : sub 5 : jr .draw_row
.sc_down:
    ld hl, 0 : ld (RamCmd+0), hl : ld hl, 32 : ld (RamCmd+2), hl
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 176 : ld (RamCmd+8), hl : ld hl, 160 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 176 : ld a, (VarPy) : add a, 5
.draw_row:
    ld (VarScrY), hl : ld (VarVpY), a
    ld a, (VarPx) : sub 5 : ld (VarVpX), a
    ld hl, 0 : ld (VarScrX), hl : ld b, 11
.dr_lp:
    push bc
    ld a, (VarVpX) : ld b, a : ld a, (VarVpY) : ld c, a
    call MapGetTileSafe
    ld hl, (VarScrX) : ld de, (VarScrY) : call BlitTileHMMM
    ld hl, (VarScrX) : ld de, 16 : add hl, de : ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc : djnz .dr_lp
    jp VdpWaitCmd

; Mode 2 HW Sprites (SAT at 0x7600, Color Table at 0x7400)
SpritesUpdateAll:
    call VdpWaitCmd
    ld ix, BufSat
    xor a : ld (VarSprIdx), a

    ; Sprite 0: Hero at center (X=80, Y=95 -> tile 5,5 at Y=16+80=96, minus 1)
    ld a, (VarItem) : cp TILE_SWORD : ld a, 1 : jr z, .hs : xor a
.hs:
    ld b, 80 : ld c, 95 : call AddMode2Sprite

    ; Sprite 1: Indicator runner at bottom-right (X=180 + IndPos*4, Y=175)
    ld a, (VarIndPos) : add a, a : add a, a : add a, 180 : ld b, a
    ld c, 175 : ld a, 15 : call AddMode2Sprite

    ; FX (Zound!)
    ld a, (VarFxTimer) : or a : jr z, .nfx
    ld a, (VarFxX) : ld b, a : ld a, (VarFxY) : ld c, a : ld a, 3 : call AddMode2Sprite
.nfx:
    ; Ghost
    ld a, (VarGhostAct) : or a : jr z, .ng
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    call WorldToScreenXY : jr c, .ng
    ld a, 2 : call AddMode2Sprite
.ng:
    ; Active Monsters (Mode 2 HW Sprites: 8/line, zero VRAM copy cost!)
    ld iy, RamMonsters : ld b, MON_MAX
.ml:
    push bc
    ld a, (iy+0) : or a : jr z, .mnx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreenXY : jr c, .mnx
    ld a, (iy+5) : call AddMode2Sprite
.mnx:
    ld de, MON_SIZE : add iy, de : pop bc : djnz .ml

    ld (ix+0), 0xD8 : ld (ix+1), 0 : ld (ix+2), 0 : ld (ix+3), 0
    ld hl, VRAM_SAT : ld de, BufSat : ld bc, 80 : jp VdpWriteBlockP0

AddMode2Sprite:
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
    ld bc, 16 : call VdpWriteBlockP0
    pop hl : pop bc
    ret

WorldToScreenXY:
    ld a, (VarPy) : sub 5 : ld d, a
    ld a, c : sub d : cp 11 : jr c, .dy_ok
    scf : ret
.dy_ok:
    add a, a : add a, a : add a, a : add a, a : add a, 15 : ld e, a
    ld a, (VarPx) : sub 5 : jr nc, .x0 : add a, 80
.x0:
    ld d, a : ld a, b : sub d : jr nc, .dx0 : add a, 80
.dx0:
    cp 11 : jr nc, .out
    add a, a : add a, a : add a, a : add a, a : ld b, a : ld c, e
    or a : ret
.out:
    scf : ret

UiDrawStaticHud:
    ; Cyan divider at X=176..177
    ld hl, 176 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 2 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x77 : ld (RamCmd+12), a : call VdpFillRect

    ld b, 0  : ld c, 4   : ld de, StrTopBanner : ld a, 11 : call PrintStr
    ld b, 0  : ld c, 198 : ld de, StrBotHint   : ld a, 15 : call PrintStr
    ld b, 23 : ld c, 18  : ld de, StrLblStg    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 30  : ld de, StrLblHp     : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 42  : ld de, StrLblStr    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 54  : ld de, StrLblMag    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 66  : ld de, StrLblExp    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 78  : ld de, StrLblGld    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 90  : ld de, StrLblCrw    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 106 : ld de, StrLblItm    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 138 : ld de, StrLblMgc    : ld a, 11 : call PrintStr
    ld b, 23 : ld c, 148 : ld de, StrMagic1    : ld a, 7  : call PrintStr
    ld b, 23 : ld c, 158 : ld de, StrMagic2    : ld a, 7  : call PrintStr

    ; Indicator green track bar at X=180..248, Y=190
    ld hl, 180 : ld (RamCmd+4), hl : ld hl, 190 : ld (RamCmd+6), hl
    ld hl, 68 : ld (RamCmd+8), hl : ld hl, 2 : ld (RamCmd+10), hl
    ld a, 0x33 : ld (RamCmd+12), a : jp VdpFillRect

UiUpdateHud:
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 27 : ld c, 18 : call PrintNum5
    ld hl, (VarHp)   : ld b, 27 : ld c, 30 : call PrintNum5
    ld hl, (VarStr)  : ld b, 27 : ld c, 42 : call PrintNum5
    ld hl, (VarMag)  : ld b, 27 : ld c, 54 : call PrintNum5
    ld hl, (VarExp)  : ld b, 27 : ld c, 66 : call PrintNum5
    ld hl, (VarGold) : ld b, 27 : ld c, 78 : call PrintNum5

    ld a, (VarCrowns) : add a, '0' : ld (BufNumStr), a
    ld a, '/' : ld (BufNumStr+1), a : ld a, '4' : ld (BufNumStr+2), a
    xor a : ld (BufNumStr+3), a
    ld b, 28 : ld c, 90 : ld de, BufNumStr : ld a, 15 : call PrintStr

    ; Real 16x16 item tile icon at (X=184, Y=118) + name at col 26
    ld a, (VarItem) : ld hl, 184 : ld de, 118 : call BlitTileHMMM
    ld a, (VarItem) : ld de, StrItmNone
    cp TILE_SWORD  : jr nz, .i1 : ld de, StrItmSword  : jr .ip
.i1: cp TILE_KEY   : jr nz, .i2 : ld de, StrItmKey    : jr .ip
.i2: cp TILE_CROSS : jr nz, .i3 : ld de, StrItmCross  : jr .ip
.i3: cp TILE_PSTONE: jr nz, .i4 : ld de, StrItmPStone : jr .ip
.i4: cp TILE_RING  : jr nz, .i5 : ld de, StrItmRing   : jr .ip
.i5: cp TILE_CROWN : jr nz, .ip : ld de, StrItmCrown
.ip:
    ld b, 26 : ld c, 122 : ld a, 15 : jp PrintStr

UiShowMsg:
    push de
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 196 : ld (RamCmd+6), hl
    ld hl, 256 : ld (RamCmd+8), hl : ld hl, 12 : ld (RamCmd+10), hl
    ld a, 0x11 : ld (RamCmd+12), a : call VdpFillRect
    pop de
    ld b, 0 : ld c, 198 : ld a, 11 : jp PrintStr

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
    ld a, 3 : call SoundPlaySfx
    ld a, d : ld (VarPx), a : ld a, e : ld (VarPy), a
    call RenderViewportFull : jp SpritesUpdateAll
.poob:
    pop de : pop bc : jp .blocked_snd
.nw:
    cp TILE_CHEST : jr nz, .nc
    ld a, (VarItem) : cp TILE_KEY : jp nz, .blocked_snd
    push de : ld b, d : ld c, e : call MapGetAddr
    ld a, (VarRng) : and 3 : ld c, TILE_PSTONE : jr z, .cs
    ld c, TILE_GOLD : dec a : jr z, .cs : ld c, TILE_POTION
.cs: ld (hl), c : pop de : ld a, 3 : call SoundPlaySfx
    ld de, StrMsgChest : call UiShowMsg : jp RenderViewportFull
.nc:
    cp TILE_GRAVE : jp z, .blocked_snd
    cp TILE_GATE  : jp z, .blocked_snd
    cp TILE_ROCK  : jp z, .blocked_snd
    cp TILE_CRACK : jp z, .blocked_snd
.do_step:
    ld a, d : ld (VarPx), a : ld a, e : ld (VarPy), a
    push bc
    ld a, 1 : call SoundPlaySfx
    ld b, d : ld c, e : call MapGetAddr : ld a, (hl)
    cp TILE_GOLD : jr nz, .cp1
    ld (hl), TILE_FLOOR : ld hl, (VarGold) : ld de, 50 : add hl, de : ld (VarGold), hl
    ld a, 3 : call SoundPlaySfx : pop bc
    call ScrollViewportHMMM
    ld a, TILE_FLOOR : ld hl, 80 : ld de, 96 : call BlitTileHMMM
    call SpritesUpdateAll : jp UiUpdateHud
.cp1:
    cp TILE_POTION : jr nz, .cp2
    ld (hl), TILE_FLOOR : ld hl, (VarMag) : ld de, 15 : add hl, de : ld (VarMag), hl
    ld a, 3 : call SoundPlaySfx : pop bc
    call ScrollViewportHMMM
    ld a, TILE_FLOOR : ld hl, 80 : ld de, 96 : call BlitTileHMMM
    call SpritesUpdateAll : jp UiUpdateHud
.cp2:
    cp TILE_WARP : jr nz, .cp3
    pop bc
    ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 5 : call SoundPlaySfx : ld de, StrMsgWarp : call UiShowMsg
    call RenderViewportFull : call SpritesUpdateAll : jp UiUpdateHud
.cp3:
    cp TILE_HOME : jr nz, .step_fast
    ld hl, (VarMaxHp) : ld (VarHp), hl
    ld a, (VarItem) : cp TILE_PSTONE : jr nz, .cc
    xor a : ld (VarItem), a : ld hl, (VarStr) : ld de, 5 : add hl, de : ld (VarStr), hl
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgStrUp : call UiShowMsg
    pop bc : call ScrollViewportHMMM : call SpritesUpdateAll : jp UiUpdateHud
.cc:
    cp TILE_CROWN : jr nz, .hh
    xor a : ld (VarItem), a : ld a, (VarCrowns) : inc a : ld (VarCrowns), a
    ld a, 6 : call SoundPlaySfx : ld de, StrMsgCrown : call UiShowMsg
    ld a, (VarCrowns) : cp 4 : jr c, .hsc
    pop bc : ld a, (VarStage) : inc a : cp 20 : jr c, .ns : xor a
.ns: jp GameLoadStage
.hh:
    ld a, 3 : call SoundPlaySfx : ld de, StrMsgHeal : call UiShowMsg
.hsc:
    pop bc : call ScrollViewportHMMM : call SpritesUpdateAll : jp UiUpdateHud
.step_fast:
    pop bc
    call ScrollViewportHMMM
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
    ld a, (hl) : ld hl, 80 : ld de, 96 : call BlitTileHMMM
    ld a, 3 : call SoundPlaySfx
    call UiUpdateHud : jp SpritesUpdateAll

CombatHeroAttackMon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .hsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp UiShowMsg
.hsw:
    ld b, (iy+1) : ld c, (iy+2) : call WorldToScreenXY : jr c, .nfx
    ld a, b : ld (VarFxX), a : ld a, c : ld (VarFxY), a : ld a, 12 : ld (VarFxTimer), a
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
    call RenderViewportFull : call UiUpdateHud : jp SpritesUpdateAll

CombatAttackDragon:
    ld a, (VarItem) : cp TILE_SWORD : jr z, .dsw
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgNoSword : jp UiShowMsg
.dsw:
    ld a, 80 : ld (VarFxX), a : ld a, 79 : ld (VarFxY), a : ld a, 14 : ld (VarFxTimer), a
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
    call RenderViewportFull : call UiUpdateHud : jp SpritesUpdateAll

ApplyHeroDamage:
    ld b, a : ld a, (VarItem) : cp TILE_CROSS : ret z
    ld hl, (VarHp) : ld e, b : ld d, 0 : or a : sbc hl, de
    jr c, .hd : jr z, .hd : ld (VarHp), hl : ret
.hd:
    ld hl, (VarMaxHp) : srl h : rr l : ld a, l : or h : jr nz, .ho : ld hl, 20
.ho: ld (VarHp), hl : ld a, (VarHomeX) : ld (VarPx), a : ld a, (VarHomeY) : ld (VarPy), a
    ld a, 2 : call SoundPlaySfx : ld de, StrMsgDead : call UiShowMsg : jp RenderViewportFull

GameTickIndicator:
    ld a, (VarFxTimer) : or a : jr z, .nf
    dec a : ld (VarFxTimer), a : call z, SpritesUpdateAll
.nf:
    ld a, (VarIndTick) : inc a : ld (VarIndTick), a : cp 6 : ret c
    xor a : ld (VarIndTick), a
    ld a, (VarIndPos) : inc a : cp 16 : jr c, .io
    xor a : ld (VarIndPos), a : call EnemyTurnUpdate : jp SpritesUpdateAll
.io: ld (VarIndPos), a : jp SpritesUpdateAll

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

    ld a, (VarGhostAct) : or a : ret z
    ld a, (VarGhostX) : ld d, a : ld a, (VarGhostY) : ld e, a
    ld a, (VarRng) : and 3 : jr z, .gr : dec a : jr z, .gll : dec a : jr z, .gd
    dec e : jr .gc
.gr: inc d : jr .gc
.gll: dec d : jr .gc
.gd: inc e
.gc:
    push de : ld b, d : ld c, e : call MapGetTileSafe : pop de
    cp TILE_CROSS : ret z : cp TILE_WALL : ret z : cp TILE_ROCK : ret z
    ld b, d : ld c, e : call WrapCoords : ret c
    ld a, b : ld (VarGhostX), a : ld a, c : ld (VarGhostY), a : ret

FindMonsterAt:
    ld iy, RamMonsters : ld b, MON_MAX
.lp: ld a, (iy+0) : or a : jr z, .nx
    ld a, (iy+1) : cp d : jr nz, .nx : ld a, (iy+2) : cp e : jr nz, .nx : or a : ret
.nx: push de : ld de, MON_SIZE : add iy, de : pop de : djnz .lp : scf : ret

SpawnMonstersInitial:
    ld hl, InitMonTable : ld de, RamMonsters : ld bc, 12 * MON_SIZE : ldir : ret

InitMonTable:
    db 1,  8,  5, 18,  4,  6, 15,  5
    db 1,  7,  8, 20,  5,  7,  3,  6
    db 1,  3,  7, 22,  5,  8, 13,  8
    db 1,  9,  3, 24,  6,  9, 11,  8
    db 1, 14,  8, 24,  6, 10,  9, 10
    db 1, 18, 12, 28,  7, 11, 14, 12
    db 1, 24, 15, 32,  8, 12, 13, 12
    db 1, 12, 22, 28,  7,  9, 11, 10
    db 1, 32, 24, 45, 11, 11, 14, 18
    db 1, 45, 30, 55, 14, 13,  7, 25
    db 1,  2, 12, 20,  5,  6, 15,  6
    db 1, 10, 14, 30,  8, 14,  8, 15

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
    ld de, StrMsgJump : call UiShowMsg : call RenderViewportFull : call SpritesUpdateAll : jp UiUpdateHud

MagicReturn:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarRetSet) : or a : jr nz, .dr
    ld a, 1 : ld (VarRetSet), a : ld a, (VarPx) : ld (VarRetX), a : ld a, (VarPy) : ld (VarRetY), a
    ld de, StrMsgRetSet : call UiShowMsg : jp UiUpdateHud
.dr: ld a, (VarRetX) : ld (VarPx), a : ld a, (VarRetY) : ld (VarPy), a
    ld de, StrMsgRetGo : call UiShowMsg : call RenderViewportFull : call SpritesUpdateAll : jp UiUpdateHud

; Exact 1:1 80x100 Radar Map on SCREEN 5 (160x100 px inside viewport!)
MagicMap:
    ld de, 5 : call SpendMag : ret c
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 176 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x44 : ld (RamCmd+12), a : call VdpFillRect : call VdpWaitCmd

    xor a : ld (VarTmpY), a
.my:
    ld a, (VarTmpY) : add a, 54 : ld l, a : ld h, 0 : ld d, 4 : call VdpSetWriteXY
    ld a, (VarTmpY) : ld c, a : ld b, 0 : call MapGetAddr : ld b, 80
.mx:
    ld a, (hl) : inc hl
    cp TILE_FLOOR : ld c, 0x44 : jr z, .em
    cp TILE_WALL  : ld c, 0x33 : jr z, .em
    cp TILE_HOME  : ld c, 0xFF : jr z, .em
    cp TILE_DRAG_BODY : ld c, 0x88 : jr z, .em
    ld c, 0xBB
.em: ld a, c : out (VDP_DATA), a : djnz .mx
    ld a, (VarTmpY) : inc a : ld (VarTmpY), a : cp 100 : jr nz, .my

    ld de, StrMsgMap : call UiShowMsg
    ld b, 80
.mw: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .mw
    call RenderViewportFull : call SpritesUpdateAll : jp UiUpdateHud

MagicChange:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .cw
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .cw
    ld de, StrMsgChange : call UiShowMsg : call RenderViewportFull : jp UiUpdateHud
.cw: call WrapCoords : ret c : call MapGetAddr : ld a, (hl) : cp TILE_WALL : ret nz : ld (hl), TILE_FLOOR : ret

MagicBreak:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .bk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .bk
    ld de, StrMsgBreak : call UiShowMsg : call RenderViewportFull : jp UiUpdateHud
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
