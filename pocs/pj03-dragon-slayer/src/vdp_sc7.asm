; =============================================================================
; src/vdp_sc7.asm - MSX2 V9938 SCREEN 7 Backend (512x212 / 16-color)
;   - 32x16 HMMM 1-block scroll + 11 edge tiles + 4-color LMMM overlays
;   - 4-frame Hero walking animation (GetHeroSpriteId -> slots 0..3)
;   - 20-col PC-88 style HUD + 32x16 item icon + 320x100 1:1 radar map
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99
VDP_PAL     equ 0x9A
VDP_IREG    equ 0x9B

VdpWriteReg:
    out (VDP_CTRL), a
    ld a, c : or 0x80 : out (VDP_CTRL), a : ret

VdpWaitCmd:
    ld a, 2 : ld c, 15 : call VdpWriteReg
.w: in a, (VDP_CTRL) : bit 0, a : jr nz, .w
    xor a : ld c, 15 : jp VdpWriteReg

VdpExecCmd:
    push hl
    call VdpWaitCmd
    ld a, 32 : ld c, 17 : call VdpWriteReg
    pop hl
    ld b, 15 : ld c, VDP_IREG : otir : ret

VdpSetWriteXY:
    push hl
    add hl, hl : add hl, hl
    ld a, h : and 0x07 : ld c, 14 : call VdpWriteReg
    pop hl
    ld a, d : out (VDP_CTRL), a
    ld a, l : and 0x3F : or 0x40 : out (VDP_CTRL), a : ret

VdpLoadPalette:
    xor a : ld c, 16 : call VdpWriteReg
    ld b, 32 : ld c, VDP_PAL : otir : ret

VdpFillRect:
    xor a : ld (RamCmd + 13), a
    ld a, 0xC0 : ld (RamCmd + 14), a
    ld hl, RamCmd : jp VdpExecCmd

VdpClearScreen:
    ld hl, 0   : ld (RamCmd + 4), hl
    ld hl, 0   : ld (RamCmd + 6), hl
    ld hl, 512 : ld (RamCmd + 8), hl
    ld hl, 212 : ld (RamCmd + 10), hl
    ld a, 0x11 : ld (RamCmd + 12), a
    call VdpFillRect : jp VdpWaitCmd

VdpInit:
    ld a, 0x0A : ld c, 0  : call VdpWriteReg  ; G6 (SCREEN 7: 512x212 16c)
    ld a, 0x00 : ld c, 1  : call VdpWriteReg  ; Display OFF
    ld a, 0x1F : ld c, 2  : call VdpWriteReg  ; Page 0
    ld a, 0x01 : ld c, 7  : call VdpWriteReg  ; Border = Black (1)
    ld a, 0x0A : ld c, 8  : call VdpWriteReg  ; 128KB VRAM, Sprites OFF
    ld a, 0x80 : ld c, 9  : call VdpWriteReg  ; 212 lines, 60Hz
    xor a : ld c, 14 : call VdpWriteReg
    xor a : ld c, 15 : call VdpWriteReg
    xor a : ld c, 18 : call VdpWriteReg
    xor a : ld c, 23 : call VdpWriteReg

    ld a, 2 : ld (0x7000), a
    ld hl, PaletteData : call VdpLoadPalette

    ; Upload 24 tiles (32x16) to Page 1 Y=256..287
    ld ix, Tile32x16Data
    xor a
.t_lp:
    push af
    ld b, a : and 0x0F : add a, a : add a, a : add a, a : add a, a : ld d, a
    ld a, b : and 0x10 : ld l, a : ld h, 1
    call .upload_one_32x16
    pop af : inc a : cp 24 : jr nz, .t_lp

    ; Upload 16 4-color sprites (32x16) from Bank 3 to Page 1 Y=288..303
    ld a, 3 : ld (0x7800), a
    ld ix, Spr32x16Data
    xor a
.s_lp:
    push af
    add a, a : add a, a : add a, a : add a, a : ld d, a
    ld hl, 288
    call .upload_one_32x16
    pop af : inc a : cp 16 : jr nz, .s_lp

    call VdpClearScreen
    ld a, 0x40 : ld c, 1 : jp VdpWriteReg

.upload_one_32x16:
    ld b, 16
.u_row:
    push bc : push hl : push de
    call VdpSetWriteXY
    ld b, 16
.u_col:
    ld a, (ix+0) : out (VDP_DATA), a : inc ix : djnz .u_col
    pop de : pop hl : inc hl : pop bc : djnz .u_row : ret

WaitVSync:
    ld a, 2 : ld c, 15 : call VdpWriteReg
.w0: in a, (VDP_CTRL) : bit 6, a : jr nz, .w0
.w1: in a, (VDP_CTRL) : bit 6, a : jr z, .w1
    xor a : ld c, 15 : jp VdpWriteReg

BlitTileHMMM:
    push af
    ld (RamCmd + 4), hl : ld (RamCmd + 6), de
    pop af
    ld b, a : and 0x0F : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld (RamCmd + 0), hl
    ld a, b : and 0x10 : ld l, a : ld h, 1
    ld (RamCmd + 2), hl
    ld hl, 32 : ld (RamCmd + 8), hl
    ld hl, 16 : ld (RamCmd + 10), hl
    xor a : ld (RamCmd + 12), a : ld (RamCmd + 13), a
    ld a, 0xD0 : ld (RamCmd + 14), a
    ld hl, RamCmd : jp VdpExecCmd

BlitSpriteLMMM:
    push af
    ld (RamCmd + 4), hl : ld (RamCmd + 6), de
    pop af
    and 0x0F : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld (RamCmd + 0), hl
    ld hl, 288 : ld (RamCmd + 2), hl
    ld hl, 32 : ld (RamCmd + 8), hl
    ld hl, 16 : ld (RamCmd + 10), hl
    xor a : ld (RamCmd + 12), a : ld (RamCmd + 13), a
    ld a, 0x98 : ld (RamCmd + 14), a
    ld hl, RamCmd : jp VdpExecCmd

PrintStr:
    ld (VarTxtFg), a
    ld a, b : add a, a : add a, a : ld (VarTxtXb), a
    ld a, c : ld (VarTxtY), a
    call VdpWaitCmd
    ld a, 2 : ld (0x7000), a
.ch_lp:
    ld a, (de) : or a : ret z
    inc de : push de
    sub 32 : and 0x3F : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl
    ld de, Font8x8Data : add hl, de
    ld a, (VarTxtY) : ld e, a
    ld b, 8
.row_lp:
    push bc : push hl : push de
    ld l, e : ld h, 0 : ld a, (VarTxtXb) : ld d, a
    call VdpSetWriteXY
    pop de : pop hl
    ld c, (hl) : inc hl
    ld b, 4
.px_lp:
    ld a, 0x11
    rlc c : jr nc, .hi0
    ld a, (VarTxtFg) : rlca : rlca : rlca : rlca : or 0x01
.hi0:
    rlc c : jr nc, .lo0
    and 0xF0 : ld d, a : ld a, (VarTxtFg) : or d
.lo0:
    out (VDP_DATA), a : djnz .px_lp
    inc e : pop bc : djnz .row_lp
    ld a, (VarTxtXb) : add a, 4 : ld (VarTxtXb), a
    pop de : jr .ch_lp

PrintNum5:
    push bc : push de
    ld de, BufNumStr
    ld bc, 10000 : call .dig
    ld bc, 1000  : call .dig
    ld bc, 100   : call .dig
    ld bc, 10    : call .dig
    ld a, l : add a, '0' : ld (de), a : inc de
    xor a : ld (de), a
    pop de : pop bc
    ld de, BufNumStr : ld a, 15 : jp PrintStr
.dig:
    ld a, '0' - 1
.dl: inc a : or a : sbc hl, bc : jr nc, .dl
    add hl, bc : ld (de), a : inc de : ret

; =============================================================================
; Unified VDP Interface Implementation (MSX2 SCREEN 7)
; =============================================================================
WorldToScreen7XY:
    call IsInViewport : ret c
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld de, 16 : add hl, de : push hl
    ld l, b : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    pop de : or a : ret

VdpPreStepErase:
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

VdpDrawFieldFull:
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
    ld hl, (VarScrX) : ld de, 32 : add hl, de : ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc : djnz .col_lp
    ld hl, (VarScrY) : ld de, 16 : add hl, de : ld (VarScrY), hl
    ld a, (VarVpY) : inc a : ld (VarVpY), a
    ld a, (VarVpRowCnt) : dec a : ld (VarVpRowCnt), a
    jr nz, .row_lp

RenderSpritesOverlay:
    call GetHeroSpriteId
    ld hl, 160 : ld de, 96 : call BlitSpriteLMMM

    ld a, (VarGhostAct) : or a : jr z, .ng
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    call WorldToScreen7XY : jr c, .ng
    ld a, SPR_GHOST : call BlitSpriteLMMM
.ng:
    ld iy, RamMonsters : ld b, MON_MAX
.ml:
    push bc
    ld a, (iy+0) : or a : jr z, .mnx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreen7XY : jr c, .mnx
    ld a, (iy+5) : call BlitSpriteLMMM
.mnx:
    ld de, MON_SIZE : add iy, de : pop bc : djnz .ml

    ld a, (VarFxTimer) : or a : jr z, .nfx
    ld a, (VarFxWx) : ld b, a : ld a, (VarFxWy) : ld c, a
    call WorldToScreen7XY : jr c, .nfx
    ld a, SPR_ZOUND : call BlitSpriteLMMM
.nfx:
    jp VdpWaitCmd

VdpScrollField:
    ld a, b : or a : jp z, .chk_v
    cp 1 : jr z, .sc_right
    ; Left (dx=-1): shift 320x176 RIGHT by 32px (DIX=1)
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
    ; Up (dy=-1): shift 352x160 DOWN by 16px (DIY=1)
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

VdpRedrawCenterTile:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a
    call MapGetTileSafe
    ld hl, 160 : ld de, 96 : call BlitTileHMMM
    call GetHeroSpriteId
    ld hl, 160 : ld de, 96 : call BlitSpriteLMMM
    jp VdpWaitCmd

VdpUpdateEntities:
    ld a, (VarVpDirty) : or a : ret z
    xor a : ld (VarVpDirty), a
    jp VdpDrawFieldFull

VdpDrawHudStatic:
    call VdpClearScreen
    ld hl, 352 : ld (RamCmd+4), hl : ld hl, 16  : ld (RamCmd+6), hl
    ld hl, 4   : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x77 : ld (RamCmd+12), a : call VdpFillRect

    ld b, 1  : ld c, 4   : ld de, StrTopBanner : ld a, 11 : call PrintStr
    ld b, 1  : ld c, 198 : ld de, StrBotHint   : ld a, 15 : call PrintStr
    ld b, 46 : ld c, 20  : ld de, StrLblStg    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 32  : ld de, StrLblHp     : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 44  : ld de, StrLblStr    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 56  : ld de, StrLblMag    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 68  : ld de, StrLblExp    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 80  : ld de, StrLblGld    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 92  : ld de, StrLblCrw    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 108 : ld de, StrLblItm    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 132 : ld de, StrLblMgc    : ld a, 11 : call PrintStr
    ld b, 46 : ld c, 142 : ld de, StrMagic7_1  : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 151 : ld de, StrMagic7_2  : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 160 : ld de, StrMagic7_3  : ld a, 7  : call PrintStr
    ld b, 46 : ld c, 169 : ld de, StrMagic7_4  : ld a, 7  : call PrintStr
    ret

VdpUpdateHud:
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 55 : ld c, 20 : call PrintNum5
    ld hl, (VarHp)   : ld b, 55 : ld c, 32 : call PrintNum5
    ld hl, (VarStr)  : ld b, 55 : ld c, 44 : call PrintNum5
    ld hl, (VarMag)  : ld b, 55 : ld c, 56 : call PrintNum5
    ld hl, (VarExp)  : ld b, 55 : ld c, 68 : call PrintNum5
    ld hl, (VarGold) : ld b, 55 : ld c, 80 : call PrintNum5

    ld a, (VarCrowns) : add a, '0' : ld (BufNumStr), a
    ld a, '/' : ld (BufNumStr+1), a : ld a, '4' : ld (BufNumStr+2), a
    xor a : ld (BufNumStr+3), a
    ld b, 57 : ld c, 92 : ld de, BufNumStr : ld a, 15 : call PrintStr

    ld a, (VarItem) : ld de, StrItmNone
    cp TILE_SWORD  : jr nz, .i1 : ld de, StrItmSword  : jr .ip
.i1: cp TILE_KEY   : jr nz, .i2 : ld de, StrItmKey    : jr .ip
.i2: cp TILE_CROSS : jr nz, .i3 : ld de, StrItmCross  : jr .ip
.i3: cp TILE_PSTONE: jr nz, .i4 : ld de, StrItmPStone : jr .ip
.i4: cp TILE_RING  : jr nz, .i5 : ld de, StrItmRing   : jr .ip
.i5: cp TILE_CROWN : jr nz, .ip : ld de, StrItmCrown
.ip:
    ld b, 52 : ld c, 116 : ld a, 15 : call PrintStr
    ld a, (VarItem) : ld hl, 368 : ld de, 112 : call BlitTileHMMM
    jp VdpUpdateIndicator

VdpUpdateIndicator:
    ld hl, 368 : ld (RamCmd+4), hl : ld hl, 176 : ld (RamCmd+6), hl
    ld hl, 128 : ld (RamCmd+8), hl : ld hl, 16  : ld (RamCmd+10), hl
    ld a, 0x44 : ld (RamCmd+12), a : call VdpFillRect
    ld a, (VarIndPos) : inc a : ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl
    ld (RamCmd+8), hl : ld hl, 368 : ld (RamCmd+4), hl
    ld hl, 189 : ld (RamCmd+6), hl : ld hl, 3 : ld (RamCmd+10), hl
    ld a, 0x33 : ld (RamCmd+12), a : call VdpFillRect
    ld a, (VarIndPos) : add a, a : ld c, a : add a, a : add a, c
    ld l, a : ld h, 0 : ld de, 368 : add hl, de
    ld de, 176 : ld a, SPR_INDICATOR : call BlitSpriteLMMM
    jp VdpWaitCmd

VdpShowMsg:
    push de
    ld hl, 0   : ld (RamCmd+4), hl : ld hl, 196 : ld (RamCmd+6), hl
    ld hl, 512 : ld (RamCmd+8), hl : ld hl, 12  : ld (RamCmd+10), hl
    ld a, 0x11 : ld (RamCmd+12), a : call VdpFillRect
    pop de
    ld b, 1 : ld c, 198 : ld a, 11 : jp PrintStr

VdpDrawRadarMap:
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 16 : ld (RamCmd+6), hl
    ld hl, 352 : ld (RamCmd+8), hl : ld hl, 176 : ld (RamCmd+10), hl
    ld a, 0x44 : ld (RamCmd+12), a : call VdpFillRect : call VdpWaitCmd
    xor a : ld (VarTmpY), a
.my:
    ld a, (VarTmpY) : add a, 54 : ld l, a : ld h, 0 : ld d, 8 : call VdpSetWriteXY
    ld a, (VarTmpY) : ld c, a : ld b, 0 : call MapGetAddr : ld b, 80
.mx:
    ld a, (hl) : inc hl
    cp TILE_FLOOR : ld c, 0x44 : jr z, .em
    cp TILE_WALL  : ld c, 0x33 : jr z, .em
    cp TILE_HOME  : ld c, 0xFF : jr z, .em
    cp TILE_DRAG_BODY : ld c, 0x88 : jr z, .em
    ld c, 0xBB
.em: ld a, c : out (VDP_DATA), a : out (VDP_DATA), a : djnz .mx
    ld a, (VarTmpY) : inc a : ld (VarTmpY), a : cp 100 : jr nz, .my
    ld b, 80
.mw: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .mw
    ret

VdpShowTitle:
    call VdpClearScreen
    xor a
.tb:
    push af
    ld l, a : ld h, 0 : add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    push hl : ld a, 1 : ld de, 16 : call BlitTileHMMM : pop hl
    ld a, 1 : ld de, 176 : call BlitTileHMMM
    pop af : inc a : cp 16 : jr nz, .tb
    ld a, 12 : ld hl, 64  : ld de, 48 : call BlitTileHMMM
    ld a, 18 : ld hl, 416 : ld de, 48 : call BlitTileHMMM
    ld a, 7  : ld hl, 240 : ld de, 84 : call BlitTileHMMM
    ld b, 24 : ld c, 48  : ld de, StrTitle1 : ld a, 11 : call PrintStr
    ld b, 20 : ld c, 64  : ld de, StrTitle2 : ld a, 15 : call PrintStr
    ld b, 22 : ld c, 112 : ld de, StrTitle4 : ld a, 11 : call PrintStr
    ld b, 20 : ld c, 136 : ld de, StrTitle5 : ld a, 15 : call PrintStr
    ld b, 18 : ld c, 154 : ld de, StrTitle6 : ld a, 7  : call PrintStr
    call SoundStartFanfare : xor a : ld (VarStage), a
.tl:
    call WaitVSync : call SoundUpdate
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 35 : ld c, 112 : call PrintNum5
    call ReadInputCombined
    bit 0, a : jr nz, .ts : bit 5, a : jr nz, .tu : bit 6, a : jr nz, .td : jr .tl
.tu: ld a, (VarStage) : inc a : cp 20 : jr c, .tuo : xor a
.tuo: ld (VarStage), a : ld a, 1 : call SoundPlaySfx
    ld b, 10
.tw1: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .tw1 : jr .tl
.td: ld a, (VarStage) : dec a : cp 20 : jr c, .tdo : ld a, 19
.tdo: ld (VarStage), a : ld a, 1 : call SoundPlaySfx
    ld b, 10
.tw2: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .tw2 : jr .tl
.ts: ld a, 1 : ld (VarPrevSp), a : jp VdpClearScreen

VdpShowEnding:
    call VdpClearScreen
    ld b, 22 : ld c, 64  : ld de, StrEnd1 : ld a, 11 : call PrintStr
    ld b, 19 : ld c, 88  : ld de, StrEnd2 : ld a, 15 : call PrintStr
    ld b, 20 : ld c, 120 : ld de, StrEnd3 : ld a, 11 : call PrintStr
    call SoundStartFanfare
.el:
    call WaitVSync : call SoundUpdate
    call ReadInputCombined : bit 0, a : jr z, .el
    ret
