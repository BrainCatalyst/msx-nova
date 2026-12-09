; =============================================================================
; map.asm - MSX1 8x8 Tile Bank, 21x17 Viewport, Darkness & Instant Scroll
; =============================================================================

MAP_W   equ 32
MAP_H   equ 32

; -----------------------------------------------------------------------------
; MapUploadTiles: Upload 21 8x8 tiles to pattern 235..255 in Banks 0, 1, 2
;   Each tile in TileData is 16 bytes: 8B PGT + 8B PCT
; -----------------------------------------------------------------------------
MapUploadTiles:
    ld a, 2
    ld (0x7000), a          ; Bank 2

    ld de, TileData
    ld b, 21                ; 21 tiles (pattern 235..255)
    ld c, 235
.t_lp:
    push bc
    ; Bank 0, 1, 2 PGT offset = C * 8
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl              ; HL = C * 8
    push hl                 ; save pat offset

    ; Write PGT to Bank 0 (0x0000), Bank 1 (0x0800), Bank 2 (0x1000)
    call .write_3banks
    pop hl
    push hl
    ld bc, 0x2000
    add hl, bc              ; PCT offset
    call .write_3banks
    pop hl
    pop bc
    inc c
    djnz .t_lp
    ret

.write_3banks:
    ; DE points to 8 bytes. Write to HL, HL+0x0800, HL+0x1000. Advance DE by 8.
    push de
    call VdpSetWriteAddr
    ex de, hl
    ld b, 8
.w0:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .w0
    ex de, hl               ; DE = original + 8
    pop de
    push de
    ld bc, 0x0800
    add hl, bc
    call VdpSetWriteAddr
    ex de, hl
    ld b, 8
.w1:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .w1
    ex de, hl
    pop de
    ld bc, 0x0800
    add hl, bc
    call VdpSetWriteAddr
    ex de, hl
    ld b, 8
.w2:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .w2
    ex de, hl               ; DE advanced by 8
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
; MapGetVisTileAt: Visual pattern ID (235..255) at (B=X, C=Y)
;   Applies 5x5 darkness mask in ASHEN MINE (Maps 5 & 6) when VarTorchSteps == 0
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
    ld a, (VarPlayerX)
    sub b
    jr nc, .dx_pos
    neg
.dx_pos:
    cp 3
    jr nc, .ret_dark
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
    add a, 235
    ret
.ret_dark:
    ld a, 235 + 20          ; tile_darkness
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
    ld a, 0x0C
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
; MapDrawViewportFull: Draw 21x17 8x8 tiles to PNT (cols 0..20, rows 0..16)
;   Hero centered at (10, 8) -> screen (80, 64)
; -----------------------------------------------------------------------------
MapDrawViewportFull:
    ld a, (VarPlayerY)
    sub 8
    ld (VarMapRowY), a
    ld hl, 0x1800           ; PNT row 0, col 0
    ld b, 17
.row_lp:
    push bc
    push hl
    call VdpSetWriteAddr
    ld a, (VarPlayerX)
    sub 10
    ld (VarMapColX), a
    ld b, 21
.col_lp:
    push bc
    ld a, (VarMapColX)
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    out (VDP_DATA), a
    ld a, (VarMapColX)
    inc a
    ld (VarMapColX), a
    pop bc
    djnz .col_lp
    pop hl
    ld de, 32
    add hl, de
    ld a, (VarMapRowY)
    inc a
    ld (VarMapRowY), a
    pop bc
    djnz .row_lp
    ret

; -----------------------------------------------------------------------------
; MapScrollStep: Move player 1 tile in direction A (0=U,1=D,2=L,3=R) & redraw
; -----------------------------------------------------------------------------
MapScrollStep:
    or a
    jr z, .mv_u
    dec a
    jr z, .mv_d
    dec a
    jr z, .mv_l
    ld hl, VarPlayerX
    inc (hl)
    jr .mv_done
.mv_u:
    ld hl, VarPlayerY
    dec (hl)
    jr .mv_done
.mv_d:
    ld hl, VarPlayerY
    inc (hl)
    jr .mv_done
.mv_l:
    ld hl, VarPlayerX
    dec (hl)
.mv_done:
    call HeroToggleFrame
    call WaitVSync
    call MapDrawViewportFull
    ; 4-frame step cadence so 8px movement feels natural (15 tiles/sec)
    ld b, 3
.step_w:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .step_w
    ret
