; =============================================================================
; src/game.asm - Dragon Slayer (PC-88 LEVEL 2.0) Core Engine for MSX2 SCREEN 7
;   Mapped in Bank 1 (0x6000 - 0x7FFF)
;   Uses V9938 HMMM (11x11 tiles 32x16) + LMMM (unlimited 4-color sprites!)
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

; -----------------------------------------------------------------------------
; GameLoadStage: A = stage index (0..19 -> Bank 8..27)
; -----------------------------------------------------------------------------
GameLoadStage:
    ld (VarStage), a
    add a, 8
    ld (0x7800), a          ; Map stage bank at 0xA000..0xBFFF
    ld hl, 0xA000
    ld de, RamMap
    ld bc, 8000
    ldir
    ld a, 3
    ld (0x7800), a

    ld a, 5
    ld (VarPx), a
    ld (VarPy), a
    ld (VarHomeX), a
    ld (VarHomeY), a
    xor a
    ld (VarCrowns), a
    ld (VarDragDead), a
    ld (VarFreezeTurns), a
    ld (VarIndPos), a
    ld (VarIndTick), a
    ld (VarFxTimer), a
    ld (VarRetSet), a
    ld a, 200
    ld (VarDragHp), a

    ld a, 1 : ld (VarGhostAct), a
    ld a, 12 : ld (VarGhostX), a
    ld a, 12 : ld (VarGhostY), a

    ld hl, RamMonsters
    ld de, RamMonsters + 1
    ld bc, MON_MAX * MON_SIZE - 1
    ld (hl), 0
    ldir

    call SpawnMonstersInitial
    call VdpClearScreen
    call UiDrawStaticHud
    call UiUpdateHud
    call RenderViewportFull
    call SoundStartFanfare
    ret

; -----------------------------------------------------------------------------
; WrapCoords: B = x, C = y -> applies PC-88 1D horizontal wrap (x=-1 -> 79,y-1;
;   x=80 -> 0,y+1), but DOES NOT wrap vertically (y<0 or y>=100 -> CF=1 OOB!).
; -----------------------------------------------------------------------------
WrapCoords:
    ld a, b
    cp 200                  ; negative? (200..255)
    jr nc, .x_neg
    cp 80
    jr c, .chk_y
    sub 80
    ld b, a
    inc c
    jr .chk_y
.x_neg:
    add a, 80
    ld b, a
    dec c
.chk_y:
    ld a, c
    cp 100                  ; 0..99 -> valid
    jr c, .valid
    scf                     ; CF=1: vertical out-of-bounds (no vertical wrap!)
    ret
.valid:
    or a                    ; CF=0: valid
    ret

; -----------------------------------------------------------------------------
; MapGetAddr: B = x, C = y -> HL = RamMap + y*80 + x (caller ensures valid y)
; -----------------------------------------------------------------------------
MapGetAddr:
    call WrapCoords
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *16
    ld d, h : ld e, l
    add hl, hl : add hl, hl ; *64
    add hl, de              ; *80
    ld e, b : ld d, 0
    add hl, de
    ld de, RamMap
    add hl, de
    ret

MapGetTileSafe:
    call WrapCoords
    jr c, .oob
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *16
    ld d, h : ld e, l
    add hl, hl : add hl, hl ; *64
    add hl, de              ; *80
    ld e, b : ld d, 0
    add hl, de
    ld de, RamMap
    add hl, de
    ld a, (hl)
    cp 24
    ret c
    xor a
    ret
.oob:
    ld a, TILE_WALL
    ret

; -----------------------------------------------------------------------------
; RenderViewportFull: Draw 11x11 tiles (32x16 HMMM) + Hero, Ghost, Monsters, FX (LMMM)
;   Viewport: X = 0..351, Y = 16..191
; -----------------------------------------------------------------------------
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
    ld a, (VarVpX) : ld b, a
    ld a, (VarVpY) : ld c, a
    call MapGetTileSafe
    ld hl, (VarScrX)
    ld de, (VarScrY)
    call BlitTileHMMM
    ld hl, (VarScrX)
    ld de, 32
    add hl, de
    ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc
    djnz .col_lp

    ld hl, (VarScrY)
    ld de, 16
    add hl, de
    ld (VarScrY), hl
    ld a, (VarVpY) : inc a : ld (VarVpY), a
    ld a, (VarVpRowCnt) : dec a : ld (VarVpRowCnt), a
    jr nz, .row_lp

RenderSpritesOverlay:
    ; Overlay Hero at center (DX = 160, DY = 96) via LMMM!
    ld a, (VarItem)
    cp TILE_SWORD
    ld a, 1                 ; hero_sword (4-color)
    jr z, .h_go
    xor a                   ; hero_nosword (4-color)
.h_go:
    ld hl, 160
    ld de, 96
    call BlitSpriteLMMM

    ; Overlay Thief Ghost if visible in 11x11 viewport
    ld a, (VarGhostAct)
    or a
    jr z, .no_ghost
    ld a, (VarGhostX) : ld b, a
    ld a, (VarGhostY) : ld c, a
    call WorldToScreen7XY
    jr c, .no_ghost
    ld a, 2                 ; ghost (4-color)
    call BlitSpriteLMMM
.no_ghost:

    ; Overlay all active monsters visible in viewport
    ld iy, RamMonsters
    ld b, MON_MAX
.m_lp:
    push bc
    ld a, (iy+0)
    or a
    jr z, .m_nx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreen7XY
    jr c, .m_nx
    ld a, (iy+5)
    call BlitSpriteLMMM
.m_nx:
    ld de, MON_SIZE
    add iy, de
    pop bc
    djnz .m_lp

    ; Overlay Zound! Attack FX if active
    ld a, (VarFxTimer)
    or a
    jr z, .no_fx
    ld hl, (VarFxX)
    ld de, (VarFxY)
    ld a, 3
    call BlitSpriteLMMM
.no_fx:
    jp VdpWaitCmd

; EraseSpritesOldBG: Restore BG tiles under Hero/Ghost/Monsters BEFORE HMMM block scroll
EraseSpritesOldBG:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a
    call MapGetTileSafe
    ld hl, 160 : ld de, 96 : call BlitTileHMMM
    ld a, (VarGhostAct) : or a : jr z, .eg_m
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    push bc : call WorldToScreen7XY : pop bc : jr c, .eg_m
    push hl : push de : call MapGetTileSafe : pop de : pop hl : call BlitTileHMMM
.eg_m:
    ld iy, RamMonsters : ld b, MON_MAX
.em_lp:
    push bc
    ld a, (iy+0) : or a : jr z, .em_nx
    ld b, (iy+1) : ld c, (iy+2)
    push bc : call WorldToScreen7XY : pop bc : jr c, .em_nx
    push hl : push de : call MapGetTileSafe : pop de : pop hl : call BlitTileHMMM
.em_nx:
    ld de, MON_SIZE : add iy, de : pop bc : djnz .em_lp
    ret

; ScrollViewportHMMM: Fast 1-block HMMM shift + 11 edge tiles only!
;   Input: B = dx (-1,0,1), C = dy (-1,0,1); VarPx/VarPy already updated!
ScrollViewportHMMM:
    ld a, b : or a : jp z, .chk_v
    cp 1 : jr z, .sc_right
    ; Left (dx=-1): shift viewport RIGHT by 32px using DIX=1
    ld hl, 318 : ld (RamCmd+0), hl : ld hl, 16 : ld (RamCmd+2), hl
    ld hl, 350 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 320 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld a, 0x04 : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 0 : ld a, (VarPx) : sub 5 : jr .draw_col
.sc_right:
    ld hl, 32 : ld (RamCmd+0), hl : ld hl, 16 : ld (RamCmd+2), hl
    ld hl, 0  : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 320 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 320 : ld a, (VarPx) : add a, 5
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
    jp RenderSpritesOverlay
.chk_v:
    ld a, c : cp 1 : jr z, .sc_down
    ; Up (dy=-1): shift viewport DOWN by 16px using DIY=1
    ld hl, 0 : ld (RamCmd+0), hl : ld hl, 175 : ld (RamCmd+2), hl
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 191 : ld (RamCmd+6), hl
    ld hl, 352 : ld (RamCmd+8), hl : ld hl, 160 : ld (RamCmd+10), hl
    xor a : ld (RamCmd+12), a : ld a, 0x08 : ld (RamCmd+13), a
    ld a, 0xD0 : ld (RamCmd+14), a : ld hl, RamCmd : call VdpExecCmd
    ld hl, 16 : ld a, (VarPy) : sub 5 : jr .draw_row
.sc_down:
    ld hl, 0 : ld (RamCmd+0), hl : ld hl, 32 : ld (RamCmd+2), hl
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 352 : ld (RamCmd+8), hl : ld hl, 160 : ld (RamCmd+10), hl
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
    ld hl, (VarScrX) : ld de, 32 : add hl, de : ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc : djnz .dr_lp
    jp RenderSpritesOverlay

; WorldToScreen7XY: B=wx, C=wy -> if inside 11x11 viewport: HL=DX (0..320), DE=DY (16..176), CF=0
WorldToScreen7XY:
    ; No vertical wrap: dy = c - (VarPy - 5) must be 0..10
    ld a, (VarPy) : sub 5 : ld d, a
    ld a, c : sub d
    cp 11 : jr c, .dy_in
    scf : ret
.dy_in:
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *16
    ld de, 16 : add hl, de
    push hl

    ld a, (VarPx) : sub 5
    jr nc, .x0_ok : add a, 80
.x0_ok:
    ld d, a
    ld a, b : sub d
    jr nc, .dx_ok : add a, 80
.dx_ok:
    cp 11 : jr nc, .out_pop
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *32
    pop de
    or a : ret
.out_pop:
    pop hl
    scf : ret

; -----------------------------------------------------------------------------
; UiDrawStaticHud: Top banner, Right 20-col PC-88 style HUD (X=352..511), Bottom bar
; -----------------------------------------------------------------------------
UiDrawStaticHud:
    ; Vertical divider bar at X=352..355 (4px cyan line)
    ld hl, 352 : ld (RamCmd+4), hl
    ld hl, 16  : ld (RamCmd+6), hl
    ld hl, 4   : ld (RamCmd+8), hl
    ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x77 : ld (RamCmd+12), a
    call VdpFillRect

    ; Top Banner (Y=4)
    ld b, 1  : ld c, 4   : ld de, StrTopBanner : ld a, 11 : call PrintStr
    ; Bottom Hint (Y=198)
    ld b, 1  : ld c, 198 : ld de, StrBotHint   : ld a, 15 : call PrintStr

    ; Right HUD labels (X_col = 46..62 -> X = 368..496)
    ld b, 46 : ld c, 20  : ld de, StrLblStg : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 32  : ld de, StrLblHp  : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 44  : ld de, StrLblStr : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 56  : ld de, StrLblMag : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 68  : ld de, StrLblExp : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 80  : ld de, StrLblGld : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 92  : ld de, StrLblCrw : ld a, 11 : call PrintStr

    ld b, 46 : ld c, 108 : ld de, StrLblItm : ld a, 11 : call PrintStr

    ; Full 8-Spell Reference (PC-88 LEVEL 2.0)
    ld b, 46 : ld c, 132 : ld de, StrLblMgc : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 142 : ld de, StrMagic1 : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 151 : ld de, StrMagic2 : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 160 : ld de, StrMagic3 : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 169 : ld de, StrMagic4 : ld a, 7  : call PrintStr
    ret

; -----------------------------------------------------------------------------
; UiUpdateHud: Refresh stats, 32x16 actual Item graphic, and Indicator runner
; -----------------------------------------------------------------------------
UiUpdateHud:
    ld a, (VarStage) : inc a : ld l, a : ld h, 0
    ld b, 55 : ld c, 20 : call PrintNum5

    ld hl, (VarHp)   : ld b, 55 : ld c, 32 : call PrintNum5
    ld hl, (VarStr)  : ld b, 55 : ld c, 44 : call PrintNum5
    ld hl, (VarMag)  : ld b, 55 : ld c, 56 : call PrintNum5
    ld hl, (VarExp)  : ld b, 55 : ld c, 68 : call PrintNum5
    ld hl, (VarGold) : ld b, 55 : ld c, 80 : call PrintNum5

    ; Crowns (0/4)
    ld a, (VarCrowns) : add a, '0' : ld (BufNumStr), a
    ld a, '/' : ld (BufNumStr+1), a
    ld a, '4' : ld (BufNumStr+2), a
    xor a     : ld (BufNumStr+3), a
    ld b, 57 : ld c, 92 : ld de, BufNumStr : ld a, 15 : call PrintStr

    ; Equipped Item Name (col 52, Y=112) + Real 32x16 Tile Icon at (X=368, Y=114)!
    ld a, (VarItem)
    ld de, StrItmNone
    cp TILE_SWORD  : jr nz, .i1 : ld de, StrItmSword  : jr .i_pr
.i1: cp TILE_KEY   : jr nz, .i2 : ld de, StrItmKey    : jr .i_pr
.i2: cp TILE_CROSS : jr nz, .i3 : ld de, StrItmCross  : jr .i_pr
.i3: cp TILE_PSTONE: jr nz, .i4 : ld de, StrItmPStone : jr .i_pr
.i4: cp TILE_RING  : jr nz, .i5 : ld de, StrItmRing   : jr .i_pr
.i5: cp TILE_CROWN : jr nz, .i_pr : ld de, StrItmCrown
.i_pr:
    ld b, 52 : ld c, 116 : ld a, 15 : call PrintStr

    ; Blit real 32x16 item graphic from Page 1 atlas into HUD box (X=368, Y=112)
    ld a, (VarItem)
    ld hl, 368
    ld de, 112
    call BlitTileHMMM

    jp UiDrawIndicator

; -----------------------------------------------------------------------------
; UiDrawIndicator: Draw bottom-right time-limited turn indicator (X=368..495, Y=176..191)
; -----------------------------------------------------------------------------
UiDrawIndicator:
    ; Clear indicator track (X=368, Y=176, W=128, H=16) with dark blue (0x44)
    ld hl, 368 : ld (RamCmd+4), hl
    ld hl, 176 : ld (RamCmd+6), hl
    ld hl, 128 : ld (RamCmd+8), hl
    ld hl, 16  : ld (RamCmd+10), hl
    ld a, 0x44 : ld (RamCmd+12), a
    call VdpFillRect

    ; Draw green progress bar (Y=189, H=3, W = (VarIndPos+1)*8)
    ld a, (VarIndPos) : inc a
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl ; *8
    ld (RamCmd+8), hl
    ld hl, 368 : ld (RamCmd+4), hl
    ld hl, 189 : ld (RamCmd+6), hl
    ld hl, 3   : ld (RamCmd+10), hl
    ld a, 0x33 : ld (RamCmd+12), a
    call VdpFillRect

    ; Blit indicator runner sprite (id 15) at X = 368 + VarIndPos*6, Y = 176
    ld a, (VarIndPos)
    ld b, a
    add a, a                ; *2
    ld c, a
    add a, a                ; *4
    add a, c                ; *6
    ld l, a : ld h, 0
    ld de, 368
    add hl, de
    ld de, 176
    ld a, 15                ; indicator runner (4-color)
    call BlitSpriteLMMM
    jp VdpWaitCmd

UiShowMsg:
    ; Clear bottom message bar (Y=196..207) then print DE at col 1, Y=198
    push de
    ld hl, 0   : ld (RamCmd+4), hl
    ld hl, 196 : ld (RamCmd+6), hl
    ld hl, 512 : ld (RamCmd+8), hl
    ld hl, 12  : ld (RamCmd+10), hl
    ld a, 0x11 : ld (RamCmd+12), a
    call VdpFillRect
    pop de
    ld b, 1 : ld c, 198 : ld a, 11 : jp PrintStr

; -----------------------------------------------------------------------------
; GameTryMove: B = dx (-1,0,1), C = dy (-1,0,1)
; -----------------------------------------------------------------------------
GameTryMove:
    push bc
    ld a, (VarPx) : add a, b : ld b, a
    ld a, (VarPy) : add a, c : ld c, a
    call WrapCoords
    jr c, .mv_oob
    ld d, b : ld e, c
    pop bc
    jr .mv_ok
.mv_oob:
    pop bc
    jp .blocked_snd
.mv_ok:

    ; 1. Monster bump -> Combat
    push bc : push de
    call FindMonsterAt
    pop de : pop bc
    jr c, .no_mon_bump
    jp CombatHeroAttackMon
.no_mon_bump:

    ; 2. Check target tile
    push bc : push de
    ld b, d : ld c, e
    call MapGetTileSafe
    pop de : pop bc

    ; Dragon (4, 7..11)
    cp TILE_DRAG_AURA : jp z, CombatAttackDragon
    cp TILE_DRAG_HEAD : jr c, .not_drag
    cp TILE_DRAG_TAIL + 1 : jp c, CombatAttackDragon
.not_drag:

    ; Wall (1): pushable if holding RING (17)
    cp TILE_WALL
    jr nz, .not_wall
    ld a, (VarItem)
    cp TILE_RING
    jp nz, .blocked_snd
    ld a, d : add a, b : ld h, a
    ld a, e : add a, c : ld l, a
    push bc : push de
    ld b, h : ld c, l
    call WrapCoords
    jr c, .push_oob
    ld h, b : ld l, c
    push hl
    call MapGetTileSafe
    pop hl : pop de : pop bc
    jr .push_chk
.push_oob:
    pop de : pop bc
    jp .blocked_snd
.push_chk:
    cp TILE_FLOOR
    jp nz, .blocked_snd
    push de
    ld b, h : ld c, l
    call MapGetAddr
    ld (hl), TILE_WALL
    pop de
    push de
    ld b, d : ld c, e
    call MapGetAddr
    ld (hl), TILE_FLOOR
    pop de
    ld a, 3 : call SoundPlaySfx
    jr .do_step

.not_wall:
    ; Chest (6): openable if holding KEY (14)
    cp TILE_CHEST
    jr nz, .not_chest
    ld a, (VarItem)
    cp TILE_KEY
    jp nz, .blocked_snd
    push de
    ld b, d : ld c, e
    call MapGetAddr
    ld a, (VarRng) : and 3
    ld c, TILE_PSTONE : jr z, .ch_set
    ld c, TILE_GOLD : dec a : jr z, .ch_set
    ld c, TILE_POTION
.ch_set:
    ld (hl), c
    pop de
    ld a, 3 : call SoundPlaySfx
    ld de, StrMsgChest : call UiShowMsg
    jp RenderViewportFull

.not_chest:
    cp TILE_GRAVE : jp z, .blocked_snd
    cp TILE_GATE  : jp z, .blocked_snd
    cp TILE_ROCK  : jp z, .blocked_snd
    cp TILE_CRACK : jp z, .blocked_snd

.do_step:
    push bc : push de
    call EraseSpritesOldBG
    pop de : pop bc
    ld a, d : ld (VarPx), a
    ld a, e : ld (VarPy), a
    push bc
    ld a, 1 : call SoundPlaySfx

    ld b, d : ld c, e
    call MapGetAddr
    ld a, (hl)

    cp TILE_GOLD
    jr nz, .chk_pot
    ld (hl), TILE_FLOOR
    ld hl, (VarGold) : ld de, 50 : add hl, de : ld (VarGold), hl
    ld a, 3 : call SoundPlaySfx
    pop bc
    call ScrollViewportHMMM
    jp UiUpdateHud

.chk_pot:
    cp TILE_POTION
    jr nz, .chk_warp
    ld (hl), TILE_FLOOR
    ld hl, (VarMag) : ld de, 15 : add hl, de : ld (VarMag), hl
    ld a, 3 : call SoundPlaySfx
    pop bc
    call ScrollViewportHMMM
    jp UiUpdateHud

.chk_warp:
    cp TILE_WARP
    jr nz, .chk_home
    pop bc
    ld a, (VarHomeX) : ld (VarPx), a
    ld a, (VarHomeY) : ld (VarPy), a
    ld a, 5 : call SoundPlaySfx
    ld de, StrMsgWarp : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

.chk_home:
    cp TILE_HOME
    jr nz, .step_scroll_only
    ld hl, (VarMaxHp) : ld (VarHp), hl
    ld a, (VarItem)
    cp TILE_PSTONE
    jr nz, .chk_deliv_crw
    xor a : ld (VarItem), a
    ld hl, (VarStr) : ld de, 5 : add hl, de : ld (VarStr), hl
    ld a, 3 : call SoundPlaySfx
    ld de, StrMsgStrUp : call UiShowMsg
    pop bc
    call ScrollViewportHMMM
    jp UiUpdateHud
.chk_deliv_crw:
    cp TILE_CROWN
    jr nz, .home_heal
    xor a : ld (VarItem), a
    ld a, (VarCrowns) : inc a : ld (VarCrowns), a
    ld a, 6 : call SoundPlaySfx
    ld de, StrMsgCrown : call UiShowMsg
    ld a, (VarCrowns) : cp 4 : jr c, .home_scroll
    pop bc
    ld a, (VarStage) : inc a : cp 20 : jr c, .next_stg : xor a
.next_stg:
    jp GameLoadStage
.home_heal:
    ld a, 3 : call SoundPlaySfx
    ld de, StrMsgHeal : call UiShowMsg
.home_scroll:
    pop bc
    call ScrollViewportHMMM
    jp UiUpdateHud

.step_scroll_only:
    pop bc
    call ScrollViewportHMMM
    ret

.blocked_snd:
    ld a, 2 : jp SoundPlaySfx

; -----------------------------------------------------------------------------
; GameSwapItem (SPACE)
; -----------------------------------------------------------------------------
GameSwapItem:
    ld a, (VarPx) : ld b, a
    ld a, (VarPy) : ld c, a
    call MapGetAddr
    ld a, (hl)
    cp TILE_FLOOR  : jr z, .do_swap
    cp TILE_SWORD  : jr z, .do_swap
    cp TILE_KEY    : jr z, .do_swap
    cp TILE_CROSS  : jr z, .do_swap
    cp TILE_PSTONE : jr z, .do_swap
    cp TILE_RING   : jr z, .do_swap
    cp TILE_CROWN  : jr z, .do_swap
    ld a, 2 : jp SoundPlaySfx
.do_swap:
    ld b, a
    ld a, (VarItem)
    ld (hl), a
    ld a, b
    ld (VarItem), a
    ld a, 3 : call SoundPlaySfx
    call RenderViewportFull
    jp UiUpdateHud

; -----------------------------------------------------------------------------
; CombatHeroAttackMon: IY = monster struct
; -----------------------------------------------------------------------------
CombatHeroAttackMon:
    ld a, (VarItem)
    cp TILE_SWORD
    jr z, .has_sw
    ld a, 2 : call SoundPlaySfx
    ld de, StrMsgNoSword : jp UiShowMsg
.has_sw:
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreen7XY
    jr c, .no_fxpos
    ld (VarFxX), hl
    ld (VarFxY), de
    ld a, 12 : ld (VarFxTimer), a
.no_fxpos:
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a
    ld a, (iy+3) : sub b
    jr c, .mon_die
    jr z, .mon_die
    ld (iy+3), a
    ld a, (iy+4)
    call ApplyHeroDamage
    call RenderViewportFull
    jp UiUpdateHud

.mon_die:
    ld (iy+0), 0
    ld e, (iy+7) : ld d, 0
    ld hl, (VarExp) : add hl, de : ld (VarExp), hl
    ld hl, (VarMaxHp) : inc hl : inc hl : ld (VarMaxHp), hl
    ld b, (iy+1) : ld c, (iy+2)
    call MapGetAddr
    ld a, (hl) : cp TILE_FLOOR : jr nz, .m_done
    ld (hl), TILE_GOLD
.m_done:
    ld de, StrMsgKill : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

; -----------------------------------------------------------------------------
; CombatAttackDragon
; -----------------------------------------------------------------------------
CombatAttackDragon:
    ld a, (VarItem)
    cp TILE_SWORD
    jr z, .d_sw
    ld a, 2 : call SoundPlaySfx
    ld de, StrMsgNoSword : jp UiShowMsg
.d_sw:
    ld hl, 160 : ld (VarFxX), hl
    ld hl, 80  : ld (VarFxY), hl
    ld a, 14 : ld (VarFxTimer), a
    ld a, 4 : call SoundPlaySfx
    ld a, (VarStr) : ld b, a
    ld a, (VarDragHp) : sub b
    jr c, .drag_die
    jr z, .drag_die
    ld (VarDragHp), a
    ld a, 18 : call ApplyHeroDamage
    ld de, StrMsgDragHit : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

.drag_die:
    ld a, 1 : ld (VarDragDead), a
    ld hl, RamMap
    ld bc, 8000
.cl_lp:
    ld a, (hl)
    cp TILE_DRAG_AURA : jr z, .cl_crw
    cp TILE_DRAG_HEAD : jr c, .cl_nx
    cp TILE_DRAG_TAIL + 1 : jr nc, .cl_nx
    ld (hl), TILE_FLOOR
    jr .cl_nx
.cl_crw:
    ld (hl), TILE_CROWN
.cl_nx:
    inc hl : dec bc
    ld a, b : or c : jr nz, .cl_lp
    ld a, 6 : call SoundPlaySfx
    ld de, StrMsgDragDie : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

ApplyHeroDamage:
    ld b, a
    ld a, (VarItem) : cp TILE_CROSS : ret z
    ld hl, (VarHp) : ld e, b : ld d, 0 : or a : sbc hl, de
    jr c, .hero_dead
    jr z, .hero_dead
    ld (VarHp), hl
    ret
.hero_dead:
    ld hl, (VarMaxHp) : srl h : rr l
    ld a, l : or h : jr nz, .hd_ok
    ld hl, 20
.hd_ok:
    ld (VarHp), hl
    ld a, (VarHomeX) : ld (VarPx), a
    ld a, (VarHomeY) : ld (VarPy), a
    ld a, 2 : call SoundPlaySfx
    ld de, StrMsgDead : jp UiShowMsg

; -----------------------------------------------------------------------------
; GameTickIndicator
; -----------------------------------------------------------------------------
GameTickIndicator:
    ld a, (VarFxTimer)
    or a
    jr z, .no_fxd
    dec a
    ld (VarFxTimer), a
    call z, RenderViewportFull
.no_fxd:
    ld a, (VarIndTick)
    inc a
    ld (VarIndTick), a
    cp 6
    ret c
    xor a
    ld (VarIndTick), a

    xor a : ld (VarVpDirty), a
    ld a, (VarIndPos)
    inc a
    cp 16
    jr c, .ind_ok
    xor a
    ld (VarIndPos), a
    call EnemyTurnUpdate
    ld a, (VarVpDirty)
    or a
    call nz, RenderViewportFull
    jp UiDrawIndicator
.ind_ok:
    ld (VarIndPos), a
    jp UiDrawIndicator

; -----------------------------------------------------------------------------
; EnemyTurnUpdate (LEVEL 2.0 Cross Rule!)
; -----------------------------------------------------------------------------
EnemyTurnUpdate:
    ld a, (VarFreezeTurns)
    or a
    jr z, .not_frozen
    dec a : ld (VarFreezeTurns), a
    ret
.not_frozen:

    ld iy, RamMonsters
    ld b, MON_MAX
.em_lp:
    push bc
    ld a, (iy+0) : or a : jr z, .em_next
    ld d, (iy+1) : ld e, (iy+2)
    ld a, (VarPx) : cp d : jr z, .chk_y : jr c, .go_l
    inc d : jr .try_m
.go_l: dec d : jr .try_m
.chk_y:
    ld a, (VarPy) : cp e : jr z, .em_next : jr c, .go_u
    inc e : jr .try_m
.go_u: dec e
.try_m:
    ld a, (VarPx) : cp d : jr nz, .not_hit_h
    ld a, (VarPy) : cp e : jr nz, .not_hit_h
    ld a, (iy+4)
    call ApplyHeroDamage
    call UiUpdateHud
    ld a, 1 : ld (VarVpDirty), a
    jr .em_next
.not_hit_h:
    push de
    ld b, d : ld c, e
    call MapGetTileSafe
    pop de
    cp TILE_FLOOR  : jr z, .m_ok
    cp TILE_GOLD   : jr z, .m_ok
    cp TILE_POTION : jr z, .m_ok
    jr .em_next             ; Blocked by walls or floor CROSS (15)!
.m_ok:
    ld b, d : ld c, e
    call WrapCoords
    jr c, .em_next
    ld (iy+1), b : ld (iy+2), c
    call WorldToScreen7XY
    jr c, .em_next
    ld a, 1 : ld (VarVpDirty), a
.em_next:
    ld de, MON_SIZE : add iy, de
    pop bc : djnz .em_lp

    ; Thief Ghost (also blocked by floor CROSS in LEVEL 2.0)
    ld a, (VarGhostAct) : or a : ret z
    ld a, (VarGhostX) : ld d, a
    ld a, (VarGhostY) : ld e, a
    ld a, (VarRng) : and 3
    jr z, .g_r : dec a : jr z, .g_l : dec a : jr z, .g_d
    dec e : jr .g_chk
.g_r: inc d : jr .g_chk
.g_l: dec d : jr .g_chk
.g_d: inc e
.g_chk:
    push de
    ld b, d : ld c, e
    call MapGetTileSafe
    pop de
    cp TILE_CROSS : ret z
    cp TILE_WALL  : ret z
    cp TILE_ROCK  : ret z
    ld b, d : ld c, e
    call WrapCoords
    ret c
    ld a, b : ld (VarGhostX), a
    ld a, c : ld (VarGhostY), a
    call WorldToScreen7XY
    ret c
    ld a, 1 : ld (VarVpDirty), a
    ret

FindMonsterAt:
    ld iy, RamMonsters
    ld b, MON_MAX
.lp:
    ld a, (iy+0) : or a : jr z, .nx
    ld a, (iy+1) : cp d : jr nz, .nx
    ld a, (iy+2) : cp e : jr nz, .nx
    or a : ret
.nx:
    push de : ld de, MON_SIZE : add iy, de : pop de
    djnz .lp
    scf : ret

SpawnMonstersInitial:
    ld hl, InitMonTable
    ld de, RamMonsters
    ld bc, 12 * MON_SIZE
    ldir
    ret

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

; -----------------------------------------------------------------------------
; Magic System (PC-88 LEVEL 2.0 8 Spells: J, R, M, C, X, Z, L, F)
; -----------------------------------------------------------------------------
GameCastMagic:
    ld b, a
    ld a, (VarItem) : cp TILE_CROWN : jr nz, .m_ok
    ld a, 2 : call SoundPlaySfx
    ld de, StrMsgCrownMgc : jp UiShowMsg
.m_ok:
    ld a, b
    cp 0 : jp z, MagicJump
    cp 1 : jp z, MagicReturn
    cp 2 : jp z, MagicMap
    cp 3 : jp z, MagicChange
    cp 4 : jp z, MagicBreak
    cp 5 : jp z, MagicFreeze
    cp 6 : jp z, MagicHeal
    jp MagicFlash

SpendMag:
    ld hl, (VarMag) : or a : sbc hl, de
    jr c, .no_mag
    ld (VarMag), hl
    ld a, 5 : call SoundPlaySfx
    or a : ret
.no_mag:
    ld a, 2 : call SoundPlaySfx
    ld de, StrMsgNoMag : call UiShowMsg
    scf : ret

MagicJump:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarHomeX) : ld (VarPx), a
    ld a, (VarHomeY) : ld (VarPy), a
    ld de, StrMsgJump : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

MagicReturn:
    ld de, 10 : call SpendMag : ret c
    ld a, (VarRetSet) : or a : jr nz, .do_ret
    ld a, 1 : ld (VarRetSet), a
    ld a, (VarPx) : ld (VarRetX), a
    ld a, (VarPy) : ld (VarRetY), a
    ld de, StrMsgRetSet : call UiShowMsg
    jp UiUpdateHud
.do_ret:
    ld a, (VarRetX) : ld (VarPx), a
    ld a, (VarRetY) : ld (VarPy), a
    ld de, StrMsgRetGo : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud

; High-Res Full 80x100 Radar Map on SCREEN 7! (each tile = 4x1.6 -> 320x100 px inside viewport!)
MagicMap:
    ld de, 5 : call SpendMag : ret c
    ; Clear viewport area (X=0..351, Y=16..191) to dark blue (0x44)
    ld hl, 0   : ld (RamCmd+4), hl
    ld hl, 16  : ld (RamCmd+6), hl
    ld hl, 352 : ld (RamCmd+8), hl
    ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x44 : ld (RamCmd+12), a
    call VdpFillRect
    call VdpWaitCmd

    ; Draw full 80x100 map at (X=16 + x*4, Y=54 + y) -> 320x100 px exact 1:1!
    xor a : ld (VarTmpY), a
.my_lp:
    ld a, (VarTmpY) : add a, 54 : ld l, a : ld h, 0
    ld d, 8                 ; X_byte = 8 (X = 16)
    call VdpSetWriteXY

    ld a, (VarTmpY) : ld c, a
    ld b, 0
    call MapGetAddr         ; HL = RamMap + y*80
    ld b, 80
.mx_lp:
    ld a, (hl) : inc hl
    cp TILE_FLOOR : jr z, .c_fl
    cp TILE_WALL  : jr z, .c_wl
    cp TILE_HOME  : jr z, .c_hm
    cp TILE_DRAG_BODY : jr z, .c_dr
    cp TILE_CROWN : jr z, .c_cr
    ld a, 0xBB              ; yellow for items/objects
    jr .emit
.c_fl: ld a, 0x44 : jr .emit
.c_wl: ld a, 0x33 : jr .emit
.c_hm: ld a, 0xFF : jr .emit
.c_dr: ld a, 0x88 : jr .emit
.c_cr: ld a, 0x77
.emit:
    out (VDP_DATA), a
    out (VDP_DATA), a       ; 4 pixels wide per map tile!
    djnz .mx_lp

    ld a, (VarTmpY) : inc a : ld (VarTmpY), a
    cp 100 : jr nz, .my_lp

    ld de, StrMsgMap : call UiShowMsg
    ld b, 90
.mp_w:
    push bc : call WaitVSync : call SoundUpdate : pop bc
    djnz .mp_w
    call RenderViewportFull
    jp UiUpdateHud

MagicChange:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .clr_w
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .clr_w
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .clr_w
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .clr_w
    ld de, StrMsgChange : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud
.clr_w:
    ld a, b : cp 80 : ret nc
    ld a, c : cp 100 : ret nc
    call MapGetAddr
    ld a, (hl) : cp TILE_WALL : ret nz
    ld (hl), TILE_FLOOR : ret

MagicBreak:
    ld de, 15 : call SpendMag : ret c
    ld a, (VarPx) : dec a : ld b, a : ld a, (VarPy) : ld c, a : call .brk
    ld a, (VarPx) : inc a : ld b, a : ld a, (VarPy) : ld c, a : call .brk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : dec a : ld c, a : call .brk
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : inc a : ld c, a : call .brk
    ld de, StrMsgBreak : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud
.brk:
    ld a, b : cp 80 : ret nc
    ld a, c : cp 100 : ret nc
    call MapGetAddr
    ld a, (hl) : cp TILE_ROCK : jr z, .db : cp TILE_CHEST : jr z, .db : ret
.db: ld (hl), TILE_FLOOR : ret

MagicFreeze:
    ld de, 20 : call SpendMag : ret c
    ld a, 12 : ld (VarFreezeTurns), a
    ld de, StrMsgFreeze : call UiShowMsg
    jp UiUpdateHud

MagicHeal:
    ld de, 20 : call SpendMag : ret c
    ld hl, (VarMaxHp) : ld (VarHp), hl
    ld de, StrMsgHeal : call UiShowMsg
    jp UiUpdateHud

MagicFlash:
    ld de, 30 : call SpendMag : ret c
    ld iy, RamMonsters
    ld b, MON_MAX
.fl_lp:
    push bc
    ld a, (iy+0) : or a : jr z, .fl_nx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreen7XY
    jr c, .fl_nx
    ld (iy+0), 0
.fl_nx:
    ld de, MON_SIZE : add iy, de
    pop bc : djnz .fl_lp
    ld de, StrMsgFlash : call UiShowMsg
    call RenderViewportFull
    jp UiUpdateHud
