; =============================================================================
; map.asm - 12x12 Tile Bank, Half-Tile Offset Viewport, Darkness & Smooth Scroll
; =============================================================================

MAP_W   equ 32
MAP_H   equ 32

; -----------------------------------------------------------------------------
; MapUploadTiles: Upload 21 12x12 tiles to VRAM Page 2 (Y=512..523)
;   21 tiles fit in row 0: 21 * 12 = 252px (<= 256px)
; -----------------------------------------------------------------------------
MapUploadTiles:
    ld a, 2
    ld (0x7000), a          ; Bank 2

    ld de, TileData
    ld b, 0                 ; tile id 0..20
.tile_loop:
    push bc
    ld a, b
    add a, a
    ld c, a
    add a, a
    add a, c                ; A = tile_id * 6
    ld (VarTileXByte), a

    ld hl, 0                ; Y offset in Page 2 (0..11)
    ld b, 12
.tline:
    push bc
    push hl
    push de
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld a, (VarTileXByte)
    ld c, a
    ld b, 0
    add hl, bc
    ld a, 1
    call VdpSetWriteAddr
    pop de
    ld b, 6
.t6b:
    ld a, (de)
    out (VDP_DATA), a
    inc de
    djnz .t6b
    pop hl
    inc hl
    pop bc
    djnz .tline

    pop bc
    inc b
    ld a, b
    cp 21
    jr nz, .tile_loop
    ret

; -----------------------------------------------------------------------------
; MapGetTileAt: Get tile byte at (B=X, C=Y) from RamMapData. Returns A
; -----------------------------------------------------------------------------
MapGetTileAt:
    ld a, b
    cp MAP_W
    jr nc, .oob
    ld a, c
    cp MAP_H
    jr nc, .oob
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl              ; *32
    ld e, b
    ld d, 0
    add hl, de
    ld de, RamMapData
    add hl, de
    ld a, (hl)
    ret
.oob:
    ld a, 0x41              ; blocked tree
    ret

; -----------------------------------------------------------------------------
; MapGetVisTileAt: Visual tile ID (0..20) at (B=X, C=Y), applying 5x5 darkness
;   mask in ASHEN MINE (Maps 5 & 6) when VarTorchSteps == 0
; -----------------------------------------------------------------------------
MapGetVisTileAt:
    ld a, (VarCurrentMap)
    cp 5
    jr z, .chk_dark
    cp 6
    jr nz, .normal_vis
.chk_dark:
    ld a, (VarTorchSteps)
    or a
    jr nz, .normal_vis
    ; Check |B - VarPlayerX| <= 2
    ld a, (VarPlayerX)
    sub b
    jr nc, .dx_pos
    neg
.dx_pos:
    cp 3
    jr nc, .ret_dark
    ; Check |C - VarPlayerY| <= 2
    ld a, (VarPlayerY)
    sub c
    jr nc, .dy_pos
    neg
.dy_pos:
    cp 3
    jr nc, .ret_dark
.normal_vis:
    call MapGetTileAt
    and 0x3F
    ret
.ret_dark:
    ld a, 20                ; tile_darkness
    ret

; -----------------------------------------------------------------------------
; MapSetTileAt: Write tile byte A at (B=X, C=Y) in RamMapData
; -----------------------------------------------------------------------------
MapSetTileAt:
    push af
    ld a, b
    cp MAP_W
    jr nc, .soob
    ld a, c
    cp MAP_H
    jr nc, .soob
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld e, b
    ld d, 0
    add hl, de
    ld de, RamMapData
    add hl, de
    pop af
    ld (hl), a
    ret
.soob:
    pop af
    ret

; -----------------------------------------------------------------------------
; MapLoadById: Load Map A (0..4=B8, 5..10=B16, 11..13=B20) into RamMapData
; -----------------------------------------------------------------------------
MapLoadById:
    ld (VarCurrentMap), a
    xor a
    ld (VarCryptPuzzle), a
    ld a, (VarCurrentMap)
    cp 5
    jr nc, .chk_ch2
    ld b, a
    ld a, 8
    ld (0x7800), a
    ld a, b
    jr .do_copy
.chk_ch2:
    cp 11
    jr nc, .load_ch3
    sub 5
    ld b, a
    ld a, 16
    ld (0x7800), a
    ld a, b
    jr .do_copy
.load_ch3:
    sub 11
    ld b, a
    ld a, 20
    ld (0x7800), a
    ld a, b
.do_copy:
    add a, a
    add a, a
    add a, 0xA0
    ld h, a
    ld l, 0
    ld de, RamMapData
    ld bc, 1024
    ldir

    ; Apply persistent world flags
    ld a, (VarCurrentMap)
    or a
    jp z, .fl_map0
    cp 1
    jp z, .fl_map1
    cp 2
    jp z, .fl_map2
    cp 3
    jp z, .fl_map3
    cp 4
    jp z, .fl_map4
    cp 5
    jp z, .fl_map5
    cp 6
    jp z, .fl_map6
    cp 7
    jp z, .fl_map7
    cp 8
    jp z, .fl_map8
    cp 9
    jp z, .fl_map9
    cp 10
    jp z, .fl_map10
    cp 11
    jp z, .fl_map11
    cp 12
    jp z, .fl_map12
    ret

.fl_map0:
    ld a, (VarFlags3)
    bit 0, a
    ret z
    ld b, 15
    ld c, 14
    ld a, 0x0C              ; Dark Citadel stairs opened
    jp MapSetTileAt

.fl_map1:
    ld a, (VarFlags)
    bit 6, a
    ret z
    ld b, 15
    ld c, 5
    ld a, 0x05
    call MapSetTileAt
    ld b, 16
    ld c, 5
    ld a, 0x05
    jp MapSetTileAt

.fl_map2:
    ld a, (VarFlags)
    bit 0, a
    ret z
    ld b, 11
    ld c, 19
    ld a, 0x11
    jp MapSetTileAt

.fl_map3:
    ld a, (VarFlags)
    bit 1, a
    jr z, .fl3_c2
    ld b, 8
    ld c, 20
    ld a, 0x11
    call MapSetTileAt
.fl3_c2:
    ld a, (VarFlags)
    bit 2, a
    jr z, .fl3_d1
    ld b, 23
    ld c, 20
    ld a, 0x11
    call MapSetTileAt
.fl3_d1:
    ld a, (VarFlags)
    bit 4, a
    ret z
    ld b, 15
    ld c, 14
    ld a, 0x05
    jp MapSetTileAt

.fl_map4:
    ld a, (VarFlags)
    bit 3, a
    jr z, .fl4_d2
    ld b, 9
    ld c, 18
    ld a, 0x11
    call MapSetTileAt
.fl4_d2:
    ld a, (VarFlags)
    bit 5, a
    jr z, .fl4_boss
    ld b, 15
    ld c, 12
    ld a, 0x05
    call MapSetTileAt
.fl4_boss:
    ld a, (VarFlags)
    bit 6, a
    ret z
    ld b, 15
    ld c, 7
    ld a, 0x05
    jp MapSetTileAt

.fl_map5:
    ld a, (VarFlags2)
    bit 0, a
    ret z
    ld b, 9
    ld c, 18
    ld a, 0x11
    jp MapSetTileAt

.fl_map6:
    ld a, (VarFlags2)
    bit 1, a
    jr z, .fl6_boss
    ld b, 15
    ld c, 12
    ld a, 0x05
    call MapSetTileAt
.fl6_boss:
    ld a, (VarFlags2)
    bit 2, a
    ret z
    ld b, 15
    ld c, 7
    ld a, 0x05
    jp MapSetTileAt

.fl_map7:
    ld a, (VarFlags2)
    bit 3, a
    ret z
    ld b, 11
    ld c, 11
    ld a, 0x11
    jp MapSetTileAt

.fl_map8:
    ld a, (VarFlags2)
    bit 4, a
    ret z
    ld b, 15
    ld c, 7
    ld a, 0x05
    jp MapSetTileAt

.fl_map9:
    ld a, (VarFlags2)
    bit 5, a
    ret z
    ld b, 15
    ld c, 11
    ld a, 0x05
    jp MapSetTileAt

.fl_map10:
    ld a, (VarFlags2)
    bit 6, a
    jr z, .fl10_ch
    ld b, 15
    ld c, 10
    ld a, 0x05
    call MapSetTileAt
.fl10_ch:
    ld a, (VarFlags2)
    bit 7, a
    ret z
    ld b, 15
    ld c, 7
    ld a, 0x11
    jp MapSetTileAt

.fl_map11:
    ld a, (VarFlags3)
    bit 1, a
    jr z, .fl11_c2
    ld b, 9
    ld c, 16
    ld a, 0x11
    call MapSetTileAt
.fl11_c2:
    ld a, (VarFlags3)
    bit 2, a
    jr z, .fl11_dr
    ld b, 22
    ld c, 16
    ld a, 0x11
    call MapSetTileAt
.fl11_dr:
    ld a, (VarFlags3)
    bit 3, a
    ret z
    ld b, 15
    ld c, 13
    ld a, 0x05
    jp MapSetTileAt

.fl_map12:
    ld a, (VarFlags3)
    bit 4, a
    ret z
    ld b, 9
    ld c, 12
    ld a, 0x11
    jp MapSetTileAt

; -----------------------------------------------------------------------------
; MapDrawViewportFull: Draw 15x13 half-offset viewport onto Page 0 & Page 1
; -----------------------------------------------------------------------------
MapDrawViewportFull:
    ld a, 2
    ld (0x7000), a

    ld a, (VarPlayerY)
    sub 6
    ld (VarMapRowY), a
    xor a
    ld (VarScreenDY), a
    ld b, 13
.row_loop:
    push bc
    call .draw_row
    ld a, (VarMapRowY)
    inc a
    ld (VarMapRowY), a
    ld a, (VarScreenDY)
    add a, 12
    ld (VarScreenDY), a
    pop bc
    djnz .row_loop
    ret

.draw_row:
    ; Left half-tile (col = -7, DX = 0, NX = 6, SX += 6)
    ld a, (VarPlayerX)
    sub 7
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld de, 6
    add hl, de
    ld a, (VarScreenDY)
    ld c, a
    ld d, 0
    ld e, 6
    call .blit_tile_both

    ; Middle 13 full tiles (col = -6 .. +6, DX = 6..150)
    ld a, (VarPlayerX)
    sub 6
    ld (VarMapColX), a
    ld d, 6
    ld b, 13
.mid_loop:
    push bc
    push de
    ld a, (VarMapColX)
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    pop de
    push de
    ld a, (VarScreenDY)
    ld c, a
    ld e, 12
    call .blit_tile_both
    pop de
    pop bc
    ld a, d
    add a, 12
    ld d, a
    ld a, (VarMapColX)
    inc a
    ld (VarMapColX), a
    djnz .mid_loop

    ; Right half-tile (col = +7, DX = 162, NX = 6)
    ld a, (VarPlayerX)
    add a, 7
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld a, (VarScreenDY)
    ld c, a
    ld d, 162
    ld e, 6
    jp .blit_tile_both

.blit_tile_both:
    ld (RamVdpCmd + 0), hl
    ld hl, 512
    ld (RamVdpCmd + 2), hl
    ld l, d
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld l, c
    ld h, 0
    ld (RamVdpCmd + 6), hl
    ld l, e
    ld h, 0
    ld (RamVdpCmd + 8), hl
    ld hl, 12
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf
    ld hl, (RamVdpCmd + 6)
    ld de, 256
    add hl, de
    ld (RamVdpCmd + 6), hl
    jp VdpHMMM_Buf

MapGetPageBases:
    ld a, (VarDisplayPage)
    or a
    jr nz, .disp1
    ld hl, 0
    ld de, 256
    ret
.disp1:
    ld hl, 256
    ld de, 0
    ret

; -----------------------------------------------------------------------------
; MapScrollStep: 6px x 2-frame smooth scroll (or spotlight redraw in darkness)
; -----------------------------------------------------------------------------
MapScrollStep:
    ld (VarMoveDir), a
    ; In dark maps without torch, redraw 5x5 spotlight cleanly after step
    ld a, (VarCurrentMap)
    cp 5
    jr z, .chk_dark_mv
    cp 6
    jr nz, .normal_scroll
.chk_dark_mv:
    ld a, (VarTorchSteps)
    or a
    jr nz, .normal_scroll
    ld a, (VarMoveDir)
    or a
    jr z, .dk_u
    dec a
    jr z, .dk_d
    dec a
    jr z, .dk_l
    ld hl, VarPlayerX
    inc (hl)
    jr .dk_redraw
.dk_u:
    ld hl, VarPlayerY
    dec (hl)
    jr .dk_redraw
.dk_d:
    ld hl, VarPlayerY
    inc (hl)
    jr .dk_redraw
.dk_l:
    ld hl, VarPlayerX
    dec (hl)
.dk_redraw:
    call HeroToggleFrame
    call MapDrawViewportFull
    call WaitVSync
    jp VdpFlipPage

.normal_scroll:
    ld a, (VarMoveDir)
    cp 0
    jp z, .scroll_up
    cp 1
    jp z, .scroll_down
    cp 2
    jp z, .scroll_left

.scroll_right:
    ld a, (VarPlayerX)
    inc a
    ld (VarPlayerX), a
    call .shift_left_6
    ld a, (VarPlayerX)
    add a, 6
    ld b, a
    ld c, 6
    ld d, 162
    call .draw_col_6px_back
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    call .shift_left_6
    ld a, (VarPlayerX)
    add a, 7
    ld b, a
    ld c, 0
    ld d, 162
    call .draw_col_6px_back
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

.scroll_left:
    ld a, (VarPlayerX)
    dec a
    ld (VarPlayerX), a
    call .shift_right_6
    ld a, (VarPlayerX)
    sub 6
    ld b, a
    ld c, 0
    ld d, 0
    call .draw_col_6px_back
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    call .shift_right_6
    ld a, (VarPlayerX)
    sub 7
    ld b, a
    ld c, 6
    ld d, 0
    call .draw_col_6px_back
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

.scroll_down:
    ld a, (VarPlayerY)
    inc a
    ld (VarPlayerY), a
    call .shift_up_6
    ld a, (VarPlayerY)
    add a, 6
    ld b, a
    ld c, 0
    ld d, 150
    call .draw_row_6px_back
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    call .shift_up_6
    ld a, (VarPlayerY)
    add a, 6
    ld b, a
    ld c, 6
    ld d, 150
    call .draw_row_6px_back
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

.scroll_up:
    ld a, (VarPlayerY)
    dec a
    ld (VarPlayerY), a
    call .shift_down_6
    ld a, (VarPlayerY)
    sub 6
    ld b, a
    ld c, 6
    ld d, 0
    call .draw_row_6px_back
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    call .shift_down_6
    ld a, (VarPlayerY)
    sub 6
    ld b, a
    ld c, 0
    ld d, 0
    call .draw_row_6px_back
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

.shift_left_6:
    call MapGetPageBases
    ld (RamVdpCmd + 2), hl
    ld (RamVdpCmd + 6), de
    ld hl, 6
    ld (RamVdpCmd + 0), hl
    ld hl, 0
    ld (RamVdpCmd + 4), hl
    ld hl, 162
    ld (RamVdpCmd + 8), hl
    ld hl, 156
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

.shift_right_6:
    call MapGetPageBases
    ld (RamVdpCmd + 2), hl
    ld (RamVdpCmd + 6), de
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 6
    ld (RamVdpCmd + 4), hl
    ld hl, 162
    ld (RamVdpCmd + 8), hl
    ld hl, 156
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

.shift_up_6:
    call MapGetPageBases
    push de
    ld de, 6
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop de
    ld (RamVdpCmd + 6), de
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 0
    ld (RamVdpCmd + 4), hl
    ld hl, 168
    ld (RamVdpCmd + 8), hl
    ld hl, 150
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

.shift_down_6:
    call MapGetPageBases
    ld (RamVdpCmd + 2), hl
    ld hl, 6
    add hl, de
    ld (RamVdpCmd + 6), hl
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 0
    ld (RamVdpCmd + 4), hl
    ld hl, 168
    ld (RamVdpCmd + 8), hl
    ld hl, 150
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

.draw_col_6px_back:
    ld a, 2
    ld (0x7000), a
    ld a, b
    ld (VarTmpX), a
    ld a, c
    ld (VarTmpOff), a
    ld a, d
    ld (VarTmpDX), a

    call MapGetPageBases
    ld (VarTmpBaseY), de

    ld a, (VarPlayerY)
    sub 6
    ld (VarMapRowY), a
    ld b, 13
    ld c, 0
.col_lp:
    push bc
    ld a, (VarTmpX)
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld a, (VarTmpOff)
    ld e, a
    ld d, 0
    add hl, de
    ld (RamVdpCmd + 0), hl
    ld hl, 512
    ld (RamVdpCmd + 2), hl
    ld a, (VarTmpDX)
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 4), hl
    pop bc
    push bc
    ld l, c
    ld h, 0
    ld de, (VarTmpBaseY)
    add hl, de
    ld (RamVdpCmd + 6), hl
    ld hl, 6
    ld (RamVdpCmd + 8), hl
    ld hl, 12
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf

    ld a, (VarMapRowY)
    inc a
    ld (VarMapRowY), a
    pop bc
    ld a, c
    add a, 12
    ld c, a
    djnz .col_lp
    ret

.draw_row_6px_back:
    ld a, 2
    ld (0x7000), a
    ld a, b
    ld (VarTmpY), a
    ld a, c
    ld (VarTmpOff), a
    ld a, d
    ld (VarTmpDY), a

    call MapGetPageBases
    ld a, (VarTmpDY)
    ld l, a
    ld h, 0
    add hl, de
    ld (VarTmpBaseY), hl

    ld a, (VarPlayerX)
    sub 7
    ld b, a
    ld a, (VarTmpY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld de, 6
    add hl, de
    ld (RamVdpCmd + 0), hl
    ld a, (VarTmpOff)
    ld l, a
    ld h, 0
    ld de, 512
    add hl, de
    ld (RamVdpCmd + 2), hl
    ld hl, 0
    ld (RamVdpCmd + 4), hl
    ld hl, (VarTmpBaseY)
    ld (RamVdpCmd + 6), hl
    ld hl, 6
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf

    ld a, (VarPlayerX)
    sub 6
    ld (VarMapColX), a
    ld d, 6
    ld b, 13
.row_mid:
    push bc
    push de
    ld a, (VarMapColX)
    ld b, a
    ld a, (VarTmpY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld (RamVdpCmd + 0), hl
    ld a, (VarTmpOff)
    ld l, a
    ld h, 0
    ld de, 512
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop de
    push de
    ld l, d
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld hl, (VarTmpBaseY)
    ld (RamVdpCmd + 6), hl
    ld hl, 12
    ld (RamVdpCmd + 8), hl
    ld hl, 6
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf
    pop de
    pop bc
    ld a, d
    add a, 12
    ld d, a
    ld a, (VarMapColX)
    inc a
    ld (VarMapColX), a
    djnz .row_mid

    ld a, (VarPlayerX)
    add a, 7
    ld b, a
    ld a, (VarTmpY)
    ld c, a
    call MapGetVisTileAt
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    ld d, h
    ld e, l
    add hl, hl
    add hl, de
    ld (RamVdpCmd + 0), hl
    ld a, (VarTmpOff)
    ld l, a
    ld h, 0
    ld de, 512
    add hl, de
    ld (RamVdpCmd + 2), hl
    ld hl, 162
    ld (RamVdpCmd + 4), hl
    ld hl, (VarTmpBaseY)
    ld (RamVdpCmd + 6), hl
    ld hl, 6
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf
