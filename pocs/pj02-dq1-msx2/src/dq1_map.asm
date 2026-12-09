; =============================================================================
; dq1_map.asm - Phase 6 FC-Authentic 10x10 Tile Engine (16x15 Viewport = 160x150)
;   + Direct ROM Streaming 120x120 Alefgard Overworld (Banks 16 & 17)
;   + 32x32 Interiors, 28 Tiles, 12-Map BG NPCs, Darkness & 6px+4px Smooth Scroll
; =============================================================================

; -----------------------------------------------------------------------------
; MapUploadTiles: Upload 28 10x10 tiles (1,400B) to VRAM Page 2 (Y=512..531)
;   Row 0 (tiles 0..24):  X = col*10, Y = 512..521
;   Row 1 (tiles 25..27): X = col*10, Y = 522..531
; -----------------------------------------------------------------------------
MapUploadTiles:
    ld a, 2
    ld (0x7000), a

    ld de, TileData
    ld b, 0
.t_lp:
    push bc
    ld a, b
    cp 25
    jr c, .row0
    sub 25
    ld l, 10
    jr .calc_x
.row0:
    ld l, 0
.calc_x:
    push hl
    ; col * 5 bytes (10px in 4bpp = 5 bytes!)
    ld c, a
    add a, a
    add a, a
    add a, c
    ld (VarTileXByte), a
    pop hl
    ld h, 0

    ld b, 10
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
    ld b, 5
.t5b:
    ld a, (de)
    out (VDP_DATA), a
    inc de
    djnz .t5b
    pop hl
    inc hl
    pop bc
    djnz .tline

    pop bc
    inc b
    ld a, b
    cp 36
    jr nz, .t_lp
    ret

; Input: A = tile ID (0..27) -> Output: HL = srcX, DE = srcY
MapTileSrcXY:
    cp 25
    jr c, .r0
    sub 25
    ld de, 522
    jr .mul10
.r0:
    ld de, 512
.mul10:
    ld l, a
    ld h, 0
    add hl, hl              ; *2
    push de
    ld d, h
    ld e, l
    add hl, hl              ; *4
    add hl, hl              ; *8
    add hl, de              ; *10
    pop de
    ret

; -----------------------------------------------------------------------------
; MapGetTileAt: Read tile byte at (B=X, C=Y)
;   Map 1 (Alefgard 120x120): Direct ROM stream from Bank 16 (Y=0..67) / Bank 17 (Y=68..119)
;   Other Maps (32x32):       Read from RamMapData (0xC200)
; -----------------------------------------------------------------------------
MapGetTileAt:
    ld a, (VarCurrentMap)
    cp 1
    jr z, .get_120
    ld a, b
    cp 32
    jr nc, .oob
    ld a, c
    cp 32
    jr nc, .oob
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl              ; * 32
    ld e, b
    ld d, 0
    add hl, de
    ld de, RamMapData
    add hl, de
    ld a, (hl)
    ret

.get_120:
    ld a, b
    cp 120
    jr nc, .oob
    ld a, c
    cp 120
    jr nc, .oob
    ; Dynamic Rainbow Bridge at exact FC strait (64, 49)!
    cp 49
    jr nz, .no_rb
    ld a, b
    cp 64
    jr nz, .no_rb
    ld a, (VarStoryFlags)
    bit 2, a
    jr z, .no_rb
    ld a, 0x03              ; BRIDGE (passable!)
    ret
.no_rb:
    ld a, c
    cp 68
    jr nc, .b17
    ld d, 16
    jr .calc120
.b17:
    sub 68
    ld d, 17
.calc120:
    push de
    ld l, a
    ld h, 0
    add hl, hl              ; *2
    add hl, hl              ; *4
    add hl, hl              ; *8
    ld d, h
    ld e, l                 ; DE = row*8
    add hl, hl              ; *16
    add hl, hl              ; *32
    add hl, hl              ; *64
    add hl, hl              ; *128
    or a
    sbc hl, de              ; HL = row*120
    ld e, b
    ld d, 0
    add hl, de
    ld de, 0xA000
    add hl, de
    pop de
    ld a, d
    ld (0x7800), a
    ld a, (hl)
    ret
.oob:
    ld a, 0x42              ; blocked sea
    ret

MapSetTileAt:
    push af
    ld a, (VarCurrentMap)
    cp 1
    jr z, .soob             ; 120x120 overworld is ROM-streamed (Rainbow Bridge is dynamic)
    ld a, b
    cp 32
    jr nc, .soob
    ld a, c
    cp 32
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
; BG-Based NPC Engine (RamNpcList: up to 8 NPCs x 8 bytes)
; -----------------------------------------------------------------------------
NpcFindAt:
    ld hl, RamNpcList
.lp:
    ld a, (hl)
    cp 0xFF
    jr z, .none
    inc hl
    ld a, (hl)
    cp b
    jr nz, .nx7
    inc hl
    ld a, (hl)
    cp c
    jr nz, .nx6
    dec hl
    dec hl
    scf
    ret
.nx7:
    ld de, 7
    add hl, de
    jr .lp
.nx6:
    ld de, 6
    add hl, de
    jr .lp
.none:
    or a
    ret

NpcLoadForMap:
    ld a, (VarCurrentMap)
    add a, a
    ld e, a
    ld d, 0
    ld hl, MapNpcPtrTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld de, RamNpcList
.cp_lp:
    ld a, (hl)
    ld (de), a
    cp 0xFF
    ret z
    inc hl
    inc de
    ld bc, 7
    ldir
    jr .cp_lp

MapNpcPtrTbl:
    dw NpcDataM0, NpcDataM1, NpcDataM2, NpcDataM3
    dw NpcDataM4, NpcDataM5, NpcDataM6, NpcDataM7
    dw NpcDataM8, NpcDataM9, NpcDataM10, NpcDataM11
    dw NpcDataM12, NpcDataM13

NpcDataM0:
    db 0, 14, 14, 22, 0, 14, 14, 0
    db 1, 13, 17, 23, 0, 13, 17, 1
    db 2, 17, 17, 23, 0, 17, 17, 1
    db 0xFF
NpcDataM1:
    db 0xFF
NpcDataM2:
    db 0, 15, 16, 24, 1, 15, 16, 3
    db 1, 12, 19, 30, 1, 12, 19, 4
    db 2, 11, 12, 26, 0, 11, 12, 5
    db 3, 20, 12, 26, 0, 20, 12, 6
    db 0xFF
NpcDataM3:
    db 0xFF
NpcDataM4:
    db 0, 15, 15, 29, 1, 15, 15, 7
    db 0xFF
NpcDataM5:
    db 0, 14, 16, 31, 1, 14, 16, 8
    db 1, 11, 14, 26, 0, 11, 14, 5
    db 0xFF
NpcDataM6:
    db 0, 15, 12, 23, 0, 15, 12, 11
    db 1, 15,  9, 25, 0, 15,  9,  2
    db 0xFF
NpcDataM7:
    db 0, 11, 11, 26, 0, 11, 11,  9
    db 1, 20, 11, 26, 0, 20, 11,  6
    db 2, 15, 14, 30, 0, 15, 14, 10
    db 0xFF
NpcDataM8:
    db 0, 15, 20, 23, 0, 15, 20, 12
    db 1, 20, 11, 26, 0, 20, 11,  6
    db 2, 11, 12, 26, 0, 11, 12,  5
    db 0xFF
NpcDataM9:
    db 0, 19, 13, 29, 0, 19, 13, 13
    db 0xFF
NpcDataM10:
    db 0xFF
NpcDataM11:
    db 0, 15,  9, 32, 0, 15,  9, 14
    db 0xFF
NpcDataM12:
    db 0, 10, 25, 23, 0, 10, 25, 1
    db 1, 13, 25, 23, 0, 13, 25, 1
    db 2, 25,  2, 30, 0, 25,  2, 5
    db 3, 21, 27, 26, 0, 21, 27, 9
    db 4, 11, 13, 31, 1, 11, 13, 3
    db 5, 20, 12, 24, 1, 20, 12, 4
    db 0xFF
NpcDataM13:
    db 0, 16, 16, 30, 0, 16, 16, 10
    db 0xFF

NpcUpdateTick:
    ld a, (VarNpcTick)
    inc a
    ld (VarNpcTick), a
    cp 48
    ret c
    xor a
    ld (VarNpcTick), a

    ld hl, RamNpcList
    xor a
    ld (VarNpcMoved), a
.np_lp:
    ld a, (hl)
    cp 0xFF
    jr z, .np_done
    push hl
    ld de, 4
    add hl, de
    ld a, (hl)
    cp 1
    jr nz, .np_next
    call NextRand
    and 0x03
    ld e, a
    pop hl
    push hl
    inc hl
    ld b, (hl)
    inc hl
    ld c, (hl)
    ld a, e
    or a
    jr z, .d_u
    dec a
    jr z, .d_d
    dec a
    jr z, .d_l
    inc b
    jr .chk_mv
.d_u:
    dec c
    jr .chk_mv
.d_d:
    inc c
    jr .chk_mv
.d_l:
    dec b
.chk_mv:
    pop hl
    push hl
    ld de, 5
    add hl, de
    ld a, (hl)
    sub b
    jr nc, .hx_p
    neg
.hx_p:
    cp 3
    jr nc, .np_next
    inc hl
    ld a, (hl)
    sub c
    jr nc, .hy_p
    neg
.hy_p:
    cp 3
    jr nc, .np_next
    ld a, (VarPlayerX)
    cp b
    jr nz, .not_hero
    ld a, (VarPlayerY)
    cp c
    jr z, .np_next
.not_hero:
    push bc
    call MapGetTileAt
    pop bc
    and 0xC0
    jr nz, .np_next
    push bc
    call NpcFindAt
    pop bc
    jr c, .np_next
    pop hl
    push hl
    inc hl
    ld (hl), b
    inc hl
    ld (hl), c
    ld a, 1
    ld (VarNpcMoved), a
.np_next:
    pop hl
    ld de, 8
    add hl, de
    jr .np_lp
.np_done:
    ld a, (VarNpcMoved)
    or a
    ret z
    jp MapDrawViewportFull

; -----------------------------------------------------------------------------
; MapIsDark: Returns Carry SET if current map is a dark dungeon (Maps 3, 6, 10)
; -----------------------------------------------------------------------------
MapIsDark:
    ld a, (VarCurrentMap)
    cp 3
    jr z, .yes
    cp 6
    jr z, .yes
    cp 10
    jr z, .yes
    or a
    ret
.yes:
    scf
    ret

; -----------------------------------------------------------------------------
; MapGetVisTileAt: Visual tile ID (0..27) at (B=X, C=Y)
; -----------------------------------------------------------------------------
MapGetVisTileAt:
    call MapIsDark
    jr nc, .chk_npc
    ld a, (VarCheatNoDark)
    or a
    jr nz, .chk_npc
    ld a, (VarTorchSteps)
    or a
    ld e, 2
    jr z, .got_r
    cp 61
    ld e, 3
    jr c, .got_r
    ld e, 4
.got_r:
    ld a, (VarPlayerX)
    sub b
    jr nc, .dx_p
    neg
.dx_p:
    cp e
    jr nc, .ret_dark
    ld a, (VarPlayerY)
    sub c
    jr nc, .dy_p
    neg
.dy_p:
    cp e
    jr nc, .ret_dark

.chk_npc:
    push bc
    call NpcFindAt
    pop bc
    jr nc, .normal_tile
    inc hl
    inc hl
    inc hl
    ld a, (hl)
    ret

.normal_tile:
    call MapGetTileAt
    and 0x3F
    ret

.ret_dark:
    ld a, 20
    ret

; -----------------------------------------------------------------------------
; MapLoadById: Load Map A (0..11)
;   Map 1 -> 120x120 Alefgard (direct ROM Banks 16 & 17, 0 RAM copy!)
;   Maps 0,2..6 -> Bank 3 -> RamMapData (1,024B)
;   Maps 7..11  -> Bank 11 -> RamMapData (1,024B)
; -----------------------------------------------------------------------------
MapLoadById:
    ld (VarCurrentMap), a
    cp 1
    jr nz, .load_32
    ld a, 120
    ld (VarMapSize), a
    jp NpcLoadForMap

.load_32:
    ld a, 32
    ld (VarMapSize), a
    ld a, (VarCurrentMap)
    cp 7
    jr nc, .from_b11
    or a
    jr z, .b3_idx
    dec a
.b3_idx:
    ld b, a
    ld a, 3
    ld (0x7800), a
    ld a, b
    jr .copy_1k
.from_b11:
    sub 7
    ld b, a
    ld a, 11
    ld (0x7800), a
    ld a, b
.copy_1k:
    add a, a
    add a, a
    add a, 0xA0
    ld h, a
    ld l, 0
    ld de, RamMapData
    ld bc, 1024
    ldir
    call NpcLoadForMap

    ld a, (VarCurrentMap)
    or a
    jr z, .chk_m0
    cp 6
    jr z, .chk_m6
    cp 8
    jr z, .chk_m8
    cp 9
    jr z, .chk_m9
    ret
.chk_m0:
    ; Keep Tantegel 2F throne-room door (15, 18) open once unlocked or after defeat/Rura!
    ld a, (VarStoryFlags)
    bit 4, a
    ret z
    ld b, 15
    ld c, 18
    ld a, 0x06
    jp MapSetTileAt
.chk_m6:
    ld a, (VarStoryFlags)
    bit 0, a
    jr z, .chk_m6_pr
    ld a, 0xFE
    ld (RamNpcList + 1), a  ; Dragon defeated -> hide Dragon
.chk_m6_pr:
    ld a, (VarCarryPrincess)
    or a
    jr nz, .hide_pr
    ld a, (VarStoryFlags)
    bit 5, a                ; Princess already rescued?
    ret z
.hide_pr:
    ld a, 0xFE
    ld (RamNpcList + 9), a  ; Hide Princess Gwaelin NPC in Swamp Cave!
    ret
.chk_m8:
    ld a, (VarStoryFlags)
    bit 1, a
    ret z
    ld a, 0xFE
    ld (RamNpcList + 1), a
    ret
.chk_m9:
    ld a, (VarStoryFlags)
    bit 3, a
    ret z
    ld a, 0xFE
    ld (RamNpcList + 1), a
    ret

; -----------------------------------------------------------------------------
; MapDrawViewportFull: 16x15 Grid of 10x10 Tiles = 160x150 at (X=4..163, Y=2..151)
;   Hero stands on col 8 (X=84..93), row 7 (Y=72..81)!
; -----------------------------------------------------------------------------
MapDrawViewportFull:
    ld a, 2
    ld (0x7000), a

    ld a, (VarPlayerY)
    sub 7
    ld (VarMapRowY), a
    ld a, 2
    ld (VarScreenDY), a
    ld b, 15
.row_lp:
    push bc
    call .draw_row
    ld a, (VarMapRowY)
    inc a
    ld (VarMapRowY), a
    ld a, (VarScreenDY)
    add a, 10
    ld (VarScreenDY), a
    pop bc
    djnz .row_lp
    ret

.draw_row:
    ld a, (VarPlayerX)
    sub 8
    ld (VarMapColX), a
    ld d, 4
    ld b, 16
.mid_lp:
    push bc
    push de
    ld a, (VarMapColX)
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    call MapTileSrcXY
    pop bc                  ; B = dstX
    push bc
    ld a, (VarScreenDY)
    ld c, a
    call .blit_both10
    pop de
    pop bc
    ld a, d
    add a, 10
    ld d, a
    ld a, (VarMapColX)
    inc a
    ld (VarMapColX), a
    djnz .mid_lp
    ret

.blit_both10:
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), de
    ld l, b
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld l, c
    ld h, 0
    ld (RamVdpCmd + 6), hl
    ld hl, 10
    ld (RamVdpCmd + 8), hl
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
    jr nz, .p1
    ld hl, 0
    ld de, 256
    ret
.p1:
    ld hl, 256
    ld de, 0
    ret

; -----------------------------------------------------------------------------
; MapScrollStep: Butter-Smooth 2-Step Even-X HMMM Scroll (6px + 4px = 10px!)
; -----------------------------------------------------------------------------
MapScrollStep:
    ld (VarMoveDir), a
    call MapIsDark
    jr nc, .norm_sc
    ld a, (VarCheatNoDark)
    or a
    jr nz, .norm_sc
    ld a, (VarMoveDir)
    or a
    jr z, .dk_u
    dec a
    jr z, .dk_d
    dec a
    jr z, .dk_l
    ld hl, VarPlayerX
    inc (hl)
    jr .dk_dr
.dk_u:
    ld hl, VarPlayerY
    dec (hl)
    jr .dk_dr
.dk_d:
    ld hl, VarPlayerY
    inc (hl)
    jr .dk_dr
.dk_l:
    ld hl, VarPlayerX
    dec (hl)
.dk_dr:
    call HeroToggleFrame
    call MapDrawViewportFull
    call WaitVSync
    jp VdpFlipPage

.norm_sc:
    ld a, (VarMoveDir)
    cp 0
    jp z, .sc_up
    cp 1
    jp z, .sc_dn
    cp 2
    jp z, .sc_lf

; Right (+1 tile): shift left 6px + draw 6px, then shift left 4px + draw 4px
.sc_rt:
    ld a, (VarPlayerX)
    inc a
    ld (VarPlayerX), a
    ld a, 6
    call .shift_l
    ld a, (VarPlayerX)
    add a, 7                ; new rightmost column
    ld b, a
    ld c, 0                 ; srcOff = 0
    ld d, 158               ; dstX = 158 (W=6)
    ld e, 6
    call .draw_col
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    ld a, 4
    call .shift_l
    ld a, (VarPlayerX)
    add a, 7
    ld b, a
    ld c, 6                 ; srcOff = 6
    ld d, 160               ; dstX = 160 (W=4)
    ld e, 4
    call .draw_col
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

; Left (-1 tile): shift right 6px + draw 6px, then shift right 4px + draw 4px
.sc_lf:
    ld a, (VarPlayerX)
    dec a
    ld (VarPlayerX), a
    ld a, 6
    call .shift_r
    ld a, (VarPlayerX)
    sub 8                   ; new leftmost column
    ld b, a
    ld c, 4                 ; srcOff = 4 (right 6px of tile)
    ld d, 4                 ; dstX = 4 (W=6)
    ld e, 6
    call .draw_col
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    ld a, 4
    call .shift_r
    ld a, (VarPlayerX)
    sub 8
    ld b, a
    ld c, 0                 ; srcOff = 0 (left 4px of tile)
    ld d, 4                 ; dstX = 4 (W=4)
    ld e, 4
    call .draw_col
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

; Down (+1 tile): shift up 6px + draw 6px, then shift up 4px + draw 4px
.sc_dn:
    ld a, (VarPlayerY)
    inc a
    ld (VarPlayerY), a
    ld a, 6
    call .shift_u
    ld a, (VarPlayerY)
    add a, 7                ; new bottom row
    ld b, a
    ld c, 0                 ; srcOff = 0
    ld d, 146               ; dstY = 146 (H=6)
    ld e, 6
    call .draw_row_strip
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    ld a, 4
    call .shift_u
    ld a, (VarPlayerY)
    add a, 7
    ld b, a
    ld c, 6                 ; srcOff = 6
    ld d, 148               ; dstY = 148 (H=4)
    ld e, 4
    call .draw_row_strip
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

; Up (-1 tile): shift down 6px + draw 6px, then shift down 4px + draw 4px
.sc_up:
    ld a, (VarPlayerY)
    dec a
    ld (VarPlayerY), a
    ld a, 6
    call .shift_d
    ld a, (VarPlayerY)
    sub 7                   ; new top row
    ld b, a
    ld c, 4                 ; srcOff = 4 (bottom 6px)
    ld d, 2                 ; dstY = 2 (H=6)
    ld e, 6
    call .draw_row_strip
    call HeroToggleFrame
    call WaitVSync
    call VdpFlipPage
    ld a, 4
    call .shift_d
    ld a, (VarPlayerY)
    sub 7
    ld b, a
    ld c, 0                 ; srcOff = 0 (top 4px)
    ld d, 2                 ; dstY = 2 (H=4)
    ld e, 4
    call .draw_row_strip
    call HeroToggleFrame
    call WaitVSync
    jp VdpFlipPage

; Shift viewport left by A pixels (4 or 6)
.shift_l:
    push af
    call MapGetPageBases
    inc hl
    inc hl                  ; srcY = base + 2
    inc de
    inc de                  ; dstY = base + 2
    ld (RamVdpCmd + 2), hl
    ld (RamVdpCmd + 6), de
    pop af
    ld b, a
    add a, 4                ; srcX = 4 + A
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 4
    ld (RamVdpCmd + 4), hl
    ld a, 160
    sub b                   ; W = 160 - A
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 8), hl
    ld hl, 150
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

; Shift viewport right by A pixels (4 or 6)
.shift_r:
    push af
    call MapGetPageBases
    inc hl
    inc hl
    inc de
    inc de
    ld (RamVdpCmd + 2), hl
    ld (RamVdpCmd + 6), de
    pop af
    ld b, a
    ld hl, 4
    ld (RamVdpCmd + 0), hl
    add a, 4                ; dstX = 4 + A
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld a, 160
    sub b
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 8), hl
    ld hl, 150
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

; Shift viewport up by A pixels (4 or 6)
.shift_u:
    push af
    call MapGetPageBases
    pop af
    ld b, a
    add a, 2                ; srcY = base + 2 + A
    ld c, a
    push de
    ld e, c
    ld d, 0
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop de
    inc de
    inc de                  ; dstY = base + 2
    ld (RamVdpCmd + 6), de
    ld hl, 4
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 4), hl
    ld hl, 160
    ld (RamVdpCmd + 8), hl
    ld a, 150
    sub b
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

; Shift viewport down by A pixels (4 or 6)
.shift_d:
    push af
    call MapGetPageBases
    pop af
    ld b, a
    inc hl
    inc hl                  ; srcY = base + 2
    ld (RamVdpCmd + 2), hl
    add a, 2                ; dstY = base + 2 + A
    ld l, a
    ld h, 0
    add hl, de
    ld (RamVdpCmd + 6), hl
    ld hl, 4
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 4), hl
    ld hl, 160
    ld (RamVdpCmd + 8), hl
    ld a, 150
    sub b
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

; Draw 15-tile vertical strip: B=mapX, C=srcOffX, D=dstX, E=width(4 or 6)
.draw_col:
    ld a, b
    ld (VarTmpX), a
    ld a, c
    ld (VarTmpOff), a
    ld a, d
    ld (VarTmpDX), a
    ld a, e
    ld (VarTmpDY), a        ; reuse VarTmpDY as strip width!
    call MapGetPageBases
    ld (VarTmpBaseY), de
    ld a, (VarPlayerY)
    sub 7
    ld (VarMapRowY), a
    ld b, 15
    ld c, 2                 ; dstY starts at 2
.c_lp:
    push bc
    ld a, (VarTmpX)
    ld b, a
    ld a, (VarMapRowY)
    ld c, a
    call MapGetVisTileAt
    call MapTileSrcXY
    ld (RamVdpCmd + 2), de
    ld a, (VarTmpOff)
    ld e, a
    ld d, 0
    add hl, de
    ld (RamVdpCmd + 0), hl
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
    ld a, (VarTmpDY)
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 8), hl
    ld hl, 10
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf
    ld a, (VarMapRowY)
    inc a
    ld (VarMapRowY), a
    pop bc
    ld a, c
    add a, 10
    ld c, a
    djnz .c_lp
    ret

; Draw 16-tile horizontal strip: B=mapY, C=srcOffY, D=dstY, E=height(4 or 6)
.draw_row_strip:
    ld a, b
    ld (VarTmpY), a
    ld a, c
    ld (VarTmpOff), a
    ld a, e
    ld (VarTmpDX), a        ; reuse VarTmpDX as strip height!
    push de
    call MapGetPageBases
    pop bc                  ; B = dstY
    ld l, b
    ld h, 0
    add hl, de
    ld (VarTmpBaseY), hl

    ld a, (VarPlayerX)
    sub 8
    ld (VarMapColX), a
    ld d, 4                 ; dstX starts at 4
    ld b, 16
.r_lp:
    push bc
    push de
    ld a, (VarMapColX)
    ld b, a
    ld a, (VarTmpY)
    ld c, a
    call MapGetVisTileAt
    call MapTileSrcXY
    ld (RamVdpCmd + 0), hl
    ld a, (VarTmpOff)
    ld l, a
    ld h, 0
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop de
    push de
    ld l, d
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld hl, (VarTmpBaseY)
    ld (RamVdpCmd + 6), hl
    ld hl, 10
    ld (RamVdpCmd + 8), hl
    ld a, (VarTmpDX)
    ld l, a
    ld h, 0
    ld (RamVdpCmd + 10), hl
    call VdpHMMM_Buf
    pop de
    pop bc
    ld a, d
    add a, 10
    ld d, a
    ld a, (VarMapColX)
    inc a
    ld (VarMapColX), a
    djnz .r_lp
    ret
