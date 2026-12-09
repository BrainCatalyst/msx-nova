; =============================================================================
; src/vdp_sc5.asm - MSX2 V9938 SCREEN 5 Backend (256x212 / 16-color)
;   - 16x16 HMMM 1-block scroll (1 HMMM + 11 edge tiles)
;   - Mode 2 per-line color HW Sprites (SAT 0x7600, Color 0x7400, 0xD8, rotating)
;   - 4-frame Hero walking animation (GetHeroSpriteId -> slots 0..3)
;   - 1:1 80x100 pixel radar map
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99
VDP_PAL     equ 0x9A
VDP_IREG    equ 0x9B

VRAM_SCOL   equ 0x7400  ; Mode 2 Sprite Color Table (512B)
VRAM_SAT    equ 0x7600  ; Mode 2 SAT (128B)
VRAM_SPAT   equ 0x7800  ; Sprite Pattern Table (2048B)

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
    add hl, hl
    ld a, h : and 0x07 : ld c, 14 : call VdpWriteReg
    pop hl
    ld a, l : rrca : and 0x80 : or d : out (VDP_CTRL), a
    ld a, l : srl a : and 0x3F : or 0x40 : out (VDP_CTRL), a : ret

VdpSetWriteP0:
    ld a, h : rlca : rlca : and 0x03 : ld c, 14 : call VdpWriteReg
    ld a, l : out (VDP_CTRL), a
    ld a, h : and 0x3F : or 0x40 : out (VDP_CTRL), a : ret

VdpWriteBlockP0:
    call VdpSetWriteP0
.lp:
    ld a, (de) : out (VDP_DATA), a : inc de : dec bc
    ld a, b : or c : jr nz, .lp : ret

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
    ld hl, 256 : ld (RamCmd + 8), hl
    ld hl, 212 : ld (RamCmd + 10), hl
    ld a, 0x11 : ld (RamCmd + 12), a
    call VdpFillRect : jp VdpWaitCmd

VdpHideSprites:
    call VdpWaitCmd
    ld hl, VRAM_SAT : call VdpSetWriteP0
    ld b, 128 : ld a, 0xD8
.hs: out (VDP_DATA), a : djnz .hs : ret

VdpInit:
    ld a, 0x06 : ld c, 0  : call VdpWriteReg  ; G4 (SCREEN 5: 256x212 16c)
    ld a, 0x02 : ld c, 1  : call VdpWriteReg  ; Disp OFF, 16x16 sprites
    ld a, 0x1F : ld c, 2  : call VdpWriteReg  ; Page 0
    ld a, 0xEF : ld c, 5  : call VdpWriteReg  ; SAT = 0x7600 (Color = 0x7400)
    ld a, 0x0F : ld c, 6  : call VdpWriteReg  ; SPAT = 0x7800
    ld a, 0x01 : ld c, 7  : call VdpWriteReg  ; Border = Black (1)
    ld a, 0x08 : ld c, 8  : call VdpWriteReg  ; 128KB VRAM, Sprites ON
    ld a, 0x80 : ld c, 9  : call VdpWriteReg  ; 212 lines, 60Hz
    xor a : ld c, 11 : call VdpWriteReg
    xor a : ld c, 14 : call VdpWriteReg
    xor a : ld c, 15 : call VdpWriteReg
    xor a : ld c, 18 : call VdpWriteReg
    xor a : ld c, 23 : call VdpWriteReg

    ld a, 2 : ld (0x7000), a
    ld hl, PaletteData : call VdpLoadPalette

    ; Upload 24 x 16x16 tiles (3072B) to Page 1 (Y=256..287)
    ld ix, Sc5TileData
    xor a
.t_lp:
    push af
    ld b, a : and 0x0F : add a, a : add a, a : add a, a : ld d, a
    ld a, b : and 0x10 : ld l, a : ld h, 1
    ld b, 16
.u_row:
    push bc : push hl : push de
    call VdpSetWriteXY
    ld b, 8
.u_col:
    ld a, (ix+0) : out (VDP_DATA), a : inc ix : djnz .u_col
    pop de : pop hl : inc hl : pop bc : djnz .u_row
    pop af : inc a : cp 24 : jr nz, .t_lp

    ld hl, VRAM_SPAT : ld de, SprM2PatData : ld bc, 512 : call VdpWriteBlockP0
    call VdpHideSprites
    call VdpClearScreen
    ld a, 0x42 : ld c, 1 : jp VdpWriteReg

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
    add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld (RamCmd + 0), hl
    ld a, b : and 0x10 : ld l, a : ld h, 1
    ld (RamCmd + 2), hl
    ld hl, 16 : ld (RamCmd + 8), hl
    ld hl, 16 : ld (RamCmd + 10), hl
    xor a : ld (RamCmd + 12), a : ld (RamCmd + 13), a
    ld a, 0xD0 : ld (RamCmd + 14), a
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
; Unified VDP Interface Implementation (MSX2 SCREEN 5)
; =============================================================================
VdpPreStepErase:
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
    ld hl, (VarScrX) : ld de, 16 : add hl, de : ld (VarScrX), hl
    ld a, (VarVpX) : inc a : ld (VarVpX), a
    pop bc : djnz .col_lp
    ld hl, (VarScrY) : ld de, 16 : add hl, de : ld (VarScrY), hl
    ld a, (VarVpY) : inc a : ld (VarVpY), a
    ld a, (VarVpRowCnt) : dec a : ld (VarVpRowCnt), a
    jr nz, .row_lp
    call VdpWaitCmd
    jp VdpUpdateEntities

VdpScrollField:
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
    call VdpWaitCmd : jp VdpUpdateEntities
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
    call VdpWaitCmd : jp VdpUpdateEntities

VdpRedrawCenterTile:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a
    call MapGetTileSafe
    ld hl, 80 : ld de, 96 : call BlitTileHMMM : jp VdpWaitCmd

VdpUpdateEntities:
    call VdpWaitCmd
    ld ix, BufSat
    xor a : ld (VarSprIdx), a

    call GetHeroSpriteId
    ld b, 80 : ld c, 95 : call AddMode2Sprite

    ld a, (VarIndPos) : add a, a : add a, a : add a, 180 : ld b, a
    ld c, 175 : ld a, SPR_INDICATOR : call AddMode2Sprite

    ld a, (VarFxTimer) : or a : jr z, .nfx
    ld a, (VarFxWx) : ld b, a : ld a, (VarFxWy) : ld c, a
    call WorldToScreenXY : jr c, .nfx
    ld a, SPR_ZOUND : call AddMode2Sprite
.nfx:
    ld a, (VarGhostAct) : or a : jr z, .ng
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    call WorldToScreenXY : jr c, .ng
    ld a, SPR_GHOST : call AddMode2Sprite
.ng:
    ld a, (VarSprRot) : inc a : and 0x0F : ld (VarSprRot), a
    ld c, a : ld b, MON_MAX
.ml:
    push bc
    ld l, c : ld h, 0 : add hl, hl : add hl, hl : add hl, hl
    ld de, RamMonsters : add hl, de : push hl : pop iy
    ld a, (iy+0) : or a : jr z, .mnx
    ld b, (iy+1) : ld c, (iy+2)
    call WorldToScreenXY : jr c, .mnx
    ld a, (iy+5) : call AddMode2Sprite
.mnx:
    pop bc
    inc c : ld a, c : and 0x0F : ld c, a
    djnz .ml

    ld (ix+0), 0xD8 : ld (ix+1), 0 : ld (ix+2), 0 : ld (ix+3), 0
    ld hl, VRAM_SAT : ld de, BufSat : ld bc, 96 : jp VdpWriteBlockP0

AddMode2Sprite:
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
    ld bc, 16 : call VdpWriteBlockP0
    pop hl : pop bc : ret

WorldToScreenXY:
    call IsInViewport : ret c
    ld a, b : add a, a : add a, a : add a, a : add a, a : ld b, a
    ld a, c : add a, a : add a, a : add a, a : add a, a : add a, 15 : ld c, a
    or a : ret

VdpDrawHudStatic:
    call VdpClearScreen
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

    ld hl, 180 : ld (RamCmd+4), hl : ld hl, 190 : ld (RamCmd+6), hl
    ld hl, 68 : ld (RamCmd+8), hl : ld hl, 2 : ld (RamCmd+10), hl
    ld a, 0x33 : ld (RamCmd+12), a : jp VdpFillRect

VdpUpdateHud:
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

VdpUpdateIndicator:
    jp VdpUpdateEntities

VdpShowMsg:
    push de
    ld hl, 0 : ld (RamCmd+4), hl : ld hl, 196 : ld (RamCmd+6), hl
    ld hl, 256 : ld (RamCmd+8), hl : ld hl, 12 : ld (RamCmd+10), hl
    ld a, 0x11 : ld (RamCmd+12), a : call VdpFillRect
    pop de
    ld b, 0 : ld c, 198 : ld a, 11 : jp PrintStr

VdpDrawRadarMap:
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
    ld b, 80
.mw: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .mw
    ret

VdpShowTitle:
    call VdpHideSprites
    call VdpClearScreen
    xor a
.tb:
    push af
    ld l, a : ld h, 0 : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    push hl : ld a, 1 : ld de, 16 : call BlitTileHMMM : pop hl
    ld a, 1 : ld de, 176 : call BlitTileHMMM
    pop af : inc a : cp 16 : jr nz, .tb
    ld a, 12 : ld hl, 32  : ld de, 48 : call BlitTileHMMM
    ld a, 18 : ld hl, 208 : ld de, 48 : call BlitTileHMMM
    ld a, 7  : ld hl, 120 : ld de, 84 : call BlitTileHMMM
    ld b, 9 : ld c, 48  : ld de, StrTitle1 : ld a, 11 : call PrintStr
    ld b, 5 : ld c, 64  : ld de, StrTitle2 : ld a, 15 : call PrintStr
    ld b, 6 : ld c, 112 : ld de, StrTitle4 : ld a, 11 : call PrintStr
    ld b, 4 : ld c, 136 : ld de, StrTitle5 : ld a, 15 : call PrintStr
    ld b, 3 : ld c, 154 : ld de, StrTitle6 : ld a, 7  : call PrintStr
    call SoundStartFanfare : xor a : ld (VarStage), a
.tl:
    call WaitVSync : call SoundUpdate
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 19 : ld c, 112 : call PrintNum5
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
    call VdpHideSprites
    call VdpClearScreen
    ld b, 6 : ld c, 64  : ld de, StrEnd1 : ld a, 11 : call PrintStr
    ld b, 4 : ld c, 88  : ld de, StrEnd2 : ld a, 15 : call PrintStr
    ld b, 5 : ld c, 120 : ld de, StrEnd3 : ld a, 11 : call PrintStr
    call SoundStartFanfare
.el:
    call WaitVSync : call SoundUpdate
    call ReadInputCombined : bit 0, a : jr z, .el
    ret
