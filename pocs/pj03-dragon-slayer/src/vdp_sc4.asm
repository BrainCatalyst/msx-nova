; =============================================================================
; src/vdp_sc4.asm - MSX2 V9938 SCREEN 4 Backend (256x192, Palette + Mode 2 Sprites)
;   - 60fps Name Table scroll (484B/step) + R#14=0 safe VRAM writes
;   - Mode 2 per-line color HW Sprites (SAT 0x1E00, Color 0x1C00, 0xD8, 8/line)
;   - 4-frame Hero walking animation (GetHeroSpriteId -> slots 0..3)
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99
VDP_PAL     equ 0x9A

VRAM_PAT0   equ 0x0000
VRAM_PAT1   equ 0x0800
VRAM_PAT2   equ 0x1000
VRAM_NAME   equ 0x1800
VRAM_SCOL   equ 0x1C00  ; Mode 2 Sprite Color Table (512B)
VRAM_SAT    equ 0x1E00  ; Mode 2 SAT (128B, terminator 0xD8)
VRAM_COL0   equ 0x2000
VRAM_COL1   equ 0x2800
VRAM_COL2   equ 0x3000
VRAM_SPAT   equ 0x3800  ; Sprite Pattern Table (2048B)

VdpWriteReg:
    out (VDP_CTRL), a
    ld a, c : or 0x80 : out (VDP_CTRL), a : ret

VdpSetWriteAddr:
    xor a : out (VDP_CTRL), a
    ld a, 0x8E : out (VDP_CTRL), a        ; R#14 = 0 (preserves BC/DE/HL!)
    ld a, l : out (VDP_CTRL), a
    ld a, h : and 0x3F : or 0x40 : out (VDP_CTRL), a : ret

VdpWriteBlock:
    call VdpSetWriteAddr
.lp:
    ld a, (de) : out (VDP_DATA), a : inc de : dec bc
    ld a, b : or c : jr nz, .lp : ret

VdpFill:
    push af : call VdpSetWriteAddr : pop af : ld d, a
.lp:
    ld a, d : out (VDP_DATA), a : dec bc
    ld a, b : or c : jr nz, .lp : ret

VdpLoadPalette:
    xor a : ld c, 16 : call VdpWriteReg
    ld b, 32 : ld c, VDP_PAL : otir : ret

VdpInit:
    ld a, 0x04 : ld c, 0  : call VdpWriteReg  ; M4=1 (SCREEN 4 / Graphic 3)
    ld a, 0x02 : ld c, 1  : call VdpWriteReg  ; Disp OFF, 16x16 sprites
    ld a, 0x06 : ld c, 2  : call VdpWriteReg  ; Name Table = 0x1800
    ld a, 0xFF : ld c, 3  : call VdpWriteReg  ; Color Table = 0x2000
    ld a, 0x03 : ld c, 4  : call VdpWriteReg  ; Pattern Table = 0x0000
    ld a, 0x3F : ld c, 5  : call VdpWriteReg  ; SAT = 0x1E00 (Color = 0x1C00)
    ld a, 0x07 : ld c, 6  : call VdpWriteReg  ; SPAT = 0x3800
    ld a, 0x01 : ld c, 7  : call VdpWriteReg  ; Border = Black (1)
    ld a, 0x08 : ld c, 8  : call VdpWriteReg  ; 128KB VRAM, Sprites ON
    ld a, 0x00 : ld c, 9  : call VdpWriteReg  ; 192 lines, 60Hz
    xor a : ld c, 10 : call VdpWriteReg
    xor a : ld c, 11 : call VdpWriteReg
    xor a : ld c, 14 : call VdpWriteReg
    xor a : ld c, 15 : call VdpWriteReg
    xor a : ld c, 18 : call VdpWriteReg
    xor a : ld c, 23 : call VdpWriteReg

    ld hl, 0x0000 : ld bc, 0x4000 : xor a : call VdpFill
    ld hl, VRAM_NAME : ld bc, 768 : ld a, 128 : call VdpFill
    ld hl, VRAM_SAT  : ld bc, 128 : ld a, 0xD8 : call VdpFill

    ld a, 2 : ld (0x7000), a
    ld hl, PaletteData : call VdpLoadPalette

    ld hl, VRAM_PAT0 : call .up_tp
    ld hl, VRAM_PAT1 : call .up_tp
    ld hl, VRAM_PAT2 : call .up_tp
    ld hl, VRAM_COL0 : call .up_tc
    ld hl, VRAM_COL1 : call .up_tc
    ld hl, VRAM_COL2 : call .up_tc

    ld hl, VRAM_PAT0 + 0x0400 : call .up_fp
    ld hl, VRAM_PAT1 + 0x0400 : call .up_fp
    ld hl, VRAM_PAT2 + 0x0400 : call .up_fp
    ld hl, VRAM_COL0 + 0x0400 : ld bc, 512 : ld a, 0xF1 : call VdpFill
    ld hl, VRAM_COL1 + 0x0400 : ld bc, 512 : ld a, 0xF1 : call VdpFill
    ld hl, VRAM_COL2 + 0x0400 : ld bc, 512 : ld a, 0xF1 : call VdpFill

    ld hl, VRAM_PAT0 + 0x0600 : call .up_fp
    ld hl, VRAM_PAT1 + 0x0600 : call .up_fp
    ld hl, VRAM_PAT2 + 0x0600 : call .up_fp
    ld hl, VRAM_COL0 + 0x0600 : ld bc, 512 : ld a, 0xB1 : call VdpFill
    ld hl, VRAM_COL1 + 0x0600 : ld bc, 512 : ld a, 0xB1 : call VdpFill
    ld hl, VRAM_COL2 + 0x0600 : ld bc, 512 : ld a, 0xB1 : call VdpFill

    ld hl, VRAM_PAT0 + 0x0300 : ld bc, 32 : ld a, 0xFF : call VdpFill
    ld hl, VRAM_PAT1 + 0x0300 : ld bc, 32 : ld a, 0xFF : call VdpFill
    ld hl, VRAM_PAT2 + 0x0300 : ld bc, 32 : ld a, 0xFF : call VdpFill
    ld hl, VRAM_COL0 + 0x0300 : ld bc, 8 : ld a, 0x31 : call VdpFill
    ld hl, VRAM_COL1 + 0x0300 : ld bc, 8 : ld a, 0x31 : call VdpFill
    ld hl, VRAM_COL2 + 0x0300 : ld bc, 8 : ld a, 0x31 : call VdpFill
    ld hl, VRAM_COL0 + 0x0308 : ld bc, 8 : ld a, 0x41 : call VdpFill
    ld hl, VRAM_COL1 + 0x0308 : ld bc, 8 : ld a, 0x41 : call VdpFill
    ld hl, VRAM_COL2 + 0x0308 : ld bc, 8 : ld a, 0x41 : call VdpFill
    ld hl, VRAM_COL0 + 0x0310 : ld bc, 8 : ld a, 0x81 : call VdpFill
    ld hl, VRAM_COL1 + 0x0310 : ld bc, 8 : ld a, 0x81 : call VdpFill
    ld hl, VRAM_COL2 + 0x0310 : ld bc, 8 : ld a, 0x81 : call VdpFill
    ld hl, VRAM_COL0 + 0x0318 : ld bc, 8 : ld a, 0xF1 : call VdpFill
    ld hl, VRAM_COL1 + 0x0318 : ld bc, 8 : ld a, 0xF1 : call VdpFill
    ld hl, VRAM_COL2 + 0x0318 : ld bc, 8 : ld a, 0xF1 : call VdpFill

    ld hl, VRAM_SPAT : ld de, SprM2PatData : ld bc, 512 : call VdpWriteBlock
    ld a, 0x42 : ld c, 1 : jp VdpWriteReg

.up_tp: ld de, Sc4TilePatData : ld bc, 768 : jp VdpWriteBlock
.up_tc: ld de, Sc4TileColData : ld bc, 768 : jp VdpWriteBlock
.up_fp: ld de, Font8x8Data    : ld bc, 512 : jp VdpWriteBlock

WaitVSync:
    ld a, 2 : ld c, 15 : call VdpWriteReg
.w0: in a, (VDP_CTRL) : bit 6, a : jr nz, .w0
.w1: in a, (VDP_CTRL) : bit 6, a : jr z, .w1
    xor a : ld c, 15 : jp VdpWriteReg

PrintStr:
    push af
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld a, l : or b : ld l, a
    ld a, h : add a, 0x18 : ld h, a
    call VdpSetWriteAddr
    pop bc
.lp:
    ld a, (de) : or a : ret z
    sub 32 : and 0x3F : add a, b
    out (VDP_DATA), a
    inc de : jr .lp

DrawTile2x2:
    push af
    ld l, c : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl
    ld a, l : or b : ld l, a
    ld a, h : add a, 0x18 : ld h, a
    pop af
    add a, a : add a, a
    push af : push hl : call VdpSetWriteAddr : pop hl : pop af
    out (VDP_DATA), a : inc a : out (VDP_DATA), a : inc a
    push af : ld de, 32 : add hl, de : call VdpSetWriteAddr : pop af
    out (VDP_DATA), a : inc a : out (VDP_DATA), a : ret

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
    ld de, BufNumStr : ld a, 128 : jp PrintStr
.dig:
    ld a, '0' - 1
.dl: inc a : or a : sbc hl, bc : jr nc, .dl
    add hl, bc : ld (de), a : inc de : ret

; =============================================================================
; Unified VDP Interface Implementation (MSX2 SCREEN 4)
; =============================================================================
VdpPreStepErase:
    ret

VdpScrollField:
VdpDrawFieldFull:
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
    jp VdpUpdateEntities

VdpRedrawCenterTile:
    ld a, (VarPx) : ld b, a : ld a, (VarPy) : ld c, a
    call MapGetTileSafe
    ld b, 10 : ld c, 11 : jp DrawTile2x2

VdpUpdateEntities:
    ld ix, BufSat
    xor a : ld (VarSprIdx), a

    call GetHeroSpriteId
    ld b, 80 : ld c, 87 : call AddMode2Sprite

    ld a, (VarIndPos) : add a, a : add a, a : add a, 176 : ld b, a
    ld c, 167 : ld a, SPR_INDICATOR : call AddMode2Sprite

    ld a, (VarFxTimer) : or a : jr z, .no_fx
    ld a, (VarFxWx) : ld b, a : ld a, (VarFxWy) : ld c, a
    call WorldToScreenXY : jr c, .no_fx
    ld a, SPR_ZOUND : call AddMode2Sprite
.no_fx:
    ld a, (VarGhostAct) : or a : jr z, .no_g
    ld a, (VarGhostX) : ld b, a : ld a, (VarGhostY) : ld c, a
    call WorldToScreenXY : jr c, .no_g
    ld a, SPR_GHOST : call AddMode2Sprite
.no_g:
    ld a, (VarSprRot) : inc a : and 0x0F : ld (VarSprRot), a
    ld c, a : ld b, MON_MAX
.m_lp:
    push bc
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

    ld (ix+0), 0xD8 : ld (ix+1), 0 : ld (ix+2), 0 : ld (ix+3), 0
    ld hl, VRAM_SAT : ld de, BufSat : ld bc, 96 : jp VdpWriteBlock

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
    ld bc, 16 : call VdpWriteBlock
    pop hl : pop bc : ret

WorldToScreenXY:
    call IsInViewport : ret c
    ld a, b : add a, a : add a, a : add a, a : add a, a : ld b, a
    ld a, c : add a, a : add a, a : add a, a : add a, a : add a, 7 : ld c, a
    or a : ret

VdpDrawHudStatic:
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

VdpUpdateHud:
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
    jp VdpUpdateIndicator

VdpUpdateIndicator:
    ld hl, VRAM_NAME + 22*32 + 22
    call VdpSetWriteAddr
    ld a, (VarIndPos) : srl a : inc a : ld b, a
    ld c, 9
.bl:
    ld a, b : or a : jr z, .b_off
    dec b : ld a, 96 : jr .b_out
.b_off:
    ld a, 97
.b_out:
    out (VDP_DATA), a : dec c : jr nz, .bl
    jp VdpUpdateEntities

VdpShowMsg:
    ld b, 0 : ld c, 23 : ld a, 192 : jp PrintStr

VdpDrawRadarMap:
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
    ld b, 75
.mw: push bc : call WaitVSync : call SoundUpdate : pop bc : djnz .mw
    ret

VdpShowTitle:
    ld hl, VRAM_SAT : ld bc, 128 : ld a, 0xD8 : call VdpFill
    ld hl, VRAM_NAME : ld bc, 768 : ld a, 128 : call VdpFill
    xor a
.tb:
    push af
    add a, a : ld b, a : ld c, 2 : ld a, 1 : call DrawTile2x2
    pop af : push af
    add a, a : ld b, a : ld c, 20 : ld a, 1 : call DrawTile2x2
    pop af : inc a : cp 16 : jr nz, .tb
    ld a, 12 : ld b, 4  : ld c, 6  : call DrawTile2x2
    ld a, 18 : ld b, 26 : ld c, 6  : call DrawTile2x2
    ld a, 7  : ld b, 15 : ld c, 10 : call DrawTile2x2
    ld b, 9 : ld c, 6  : ld de, StrTitle1 : ld a, 192 : call PrintStr
    ld b, 5 : ld c, 8  : ld de, StrTitle2 : ld a, 128 : call PrintStr
    ld b, 6 : ld c, 13 : ld de, StrTitle4 : ld a, 192 : call PrintStr
    ld b, 4 : ld c, 16 : ld de, StrTitle5 : ld a, 128 : call PrintStr
    ld b, 3 : ld c, 18 : ld de, StrTitle6 : ld a, 128 : call PrintStr
    call SoundStartFanfare : xor a : ld (VarStage), a
.tl:
    call WaitVSync : call SoundUpdate
    ld a, (VarStage) : inc a : ld l, a : ld h, 0 : ld b, 19 : ld c, 13 : call PrintNum5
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
.ts: ld a, 1 : ld (VarPrevSp), a
    ld hl, VRAM_NAME : ld bc, 768 : ld a, 128 : jp VdpFill

VdpShowEnding:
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
