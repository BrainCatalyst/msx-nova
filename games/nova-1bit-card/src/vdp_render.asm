; ============================================================================
; NOVA: CRIMSON ECLIPSE — TMS9918A SCREEN 2 Renderer, Card Composer & HUD
; ============================================================================

; Initialize SCREEN 2 (Graphics II), 3 banks, font, icons, sprites
VDP_INIT:
    XOR A
    LD (SYS_CLIKSW), A      ; Disable key click sound
    LD A, 15
    LD (SYS_FORCLR), A
    LD A, 1
    LD (SYS_BAKCLR), A
    LD (SYS_BDRCLR), A
    LD A, 2
    CALL BIOS_CHGMOD        ; Switch to SCREEN 2

    ; Ensure 16x16 unmagnified sprites (R1 = 0xE2) and Border Black (R7 = 0x01)
    LD B, 0xE2
    LD C, 1
    CALL BIOS_WRTVDP
    LD B, 0x01
    LD C, 7
    CALL BIOS_WRTVDP

    ; Clear all PGT (0x0000..0x17FF) and set CT (0x2000..0x37FF) to COL_WHITE
    LD HL, VRAM_PGT0
    LD BC, 0x1800
    XOR A
    CALL BIOS_FILVRM

    LD HL, VRAM_CT0
    LD BC, 0x1800
    LD A, COL_WHITE
    CALL BIOS_FILVRM

    ; Upload Font (0x20..0x5F) and Icons (0x01..0x1F) to all 3 banks
    LD DE, VRAM_PGT0 + (0x20 * 8)
    CALL .load_font
    LD DE, VRAM_PGT1 + (0x20 * 8)
    CALL .load_font
    LD DE, VRAM_PGT2 + (0x20 * 8)
    CALL .load_font

    LD DE, VRAM_PGT0 + (0x01 * 8)
    CALL .load_icons
    LD DE, VRAM_PGT1 + (0x01 * 8)
    CALL .load_icons
    LD DE, VRAM_PGT2 + (0x01 * 8)
    CALL .load_icons

    ; Upload 16x16 Sprite Patterns to SPGT (0x3800)
    LD HL, SPRITES_BIN
    LD DE, VRAM_SPGT
    LD BC, 224              ; 7 sprites * 32 bytes
    CALL BIOS_LDIRVM

    CALL VDP_HIDE_SPRITES
    RET

.load_font:
    LD HL, FONT_BIN
    LD BC, 512
    JP BIOS_LDIRVM

.load_icons:
    LD HL, ICONS_BIN
    LD BC, 248
    JP BIOS_LDIRVM

; Clear Pattern Name Table to 0x00 (black space)
VDP_CLS:
    LD HL, VRAM_PNT
    LD BC, 768
    XOR A
    CALL BIOS_FILVRM
    RET

; Hide all hardware sprites (SAT[0].Y = 0xD0)
VDP_HIDE_SPRITES:
    LD HL, SAT_SHADOW
    LD B, 32
.lp:
    LD (HL), 0xD0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    DJNZ .lp
    JP VDP_FLUSH_SAT

; Copy SAT_SHADOW (128B) to VRAM_SAT (0x1B00)
VDP_FLUSH_SAT:
    LD HL, SAT_SHADOW
    LD DE, VRAM_SAT
    LD BC, 128
    JP BIOS_LDIRVM

; Print NUL-terminated string at (B=col 0..31, C=row 0..23), HL=str
; Note: uses bank's standard font tiles 0x20..0x5F
VDP_PRINT:
    PUSH HL
    CALL VDP_CALC_PNT       ; DE = VRAM_PNT + C*32 + B
    POP HL
.lp:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    PUSH DE
    EX DE, HL
    CALL BIOS_WRTVRM
    POP DE
    POP HL
    INC HL
    INC DE
    JR .lp

; Print 2-digit decimal number A (0..99) at (B=col, C=row)
VDP_PRINT_NUM2:
    PUSH AF
    CALL VDP_CALC_PNT       ; DE = PNT addr
    POP AF
    LD H, 0                 ; tens
.div10:
    CP 10
    JR C, .done10
    SUB 10
    INC H
    JR .div10
.done10:
    PUSH AF
    LD A, H
    OR A
    JR NZ, .has_ten
    LD A, ' '
    JR .wr_ten
.has_ten:
    ADD A, '0'
.wr_ten:
    PUSH DE
    EX DE, HL
    CALL BIOS_WRTVRM
    POP DE
    INC DE
    POP AF
    ADD A, '0'
    EX DE, HL
    CALL BIOS_WRTVRM
    RET

; Print 5-digit decimal number HL (0..65535) at (B=col, C=row)
VDP_PRINT_NUM5:
    PUSH HL
    CALL VDP_CALC_PNT       ; DE = PNT addr
    POP HL
    LD IX, .POW10
    LD B, 5
.dloop:
    PUSH BC
    LD C, (IX+0)
    LD B, (IX+1)            ; BC = power of 10
    INC IX
    INC IX
    XOR A                   ; digit count
.sublp:
    OR A
    SBC HL, BC
    JR C, .sub_done
    INC A
    JR .sublp
.sub_done:
    ADD HL, BC
    ADD A, '0'
    PUSH HL
    PUSH DE
    EX DE, HL
    CALL BIOS_WRTVRM
    POP DE
    POP HL
    INC DE
    POP BC
    DJNZ .dloop
    RET
.POW10:
    DW 10000, 1000, 100, 10, 1

; Compute DE = VRAM_PNT + C*32 + B
VDP_CALC_PNT:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = C * 32
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, VRAM_PNT
    ADD HL, DE
    EX DE, HL
    RET

; Set tile color in CT for tile A across Bank C (0..2), value = E
VDP_SET_TILE_COL:
    ; Bank offset: C * 0x0800
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = tile * 8
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A                ; C * 8 -> high byte offset (0x00, 0x08, 0x10)
    ADD A, 0x20             ; VRAM_CT0 high byte
    ADD A, H
    LD H, A
    LD BC, 8
    LD A, E
    JP BIOS_FILVRM

; ----------------------------------------------------------------------------
; Setup Fixed PNT Layout for 3x3 Board (Each card slot maps to fixed 42 tiles)
;   Bank 0 (Rows 1..7):  Slots 0,1,2 -> tiles 0x80..0xA9, 0xAA..0xD3, 0xD4..0xFD
;   Bank 1 (Rows 9..15): Slots 3,4,5 -> tiles 0x80..0xA9, 0xAA..0xD3, 0xD4..0xFD
;   Bank 2 (Rows 17..23):Slots 6,7,8 -> tiles 0x80..0xA9, 0xAA..0xD3, 0xD4..0xFD
; ----------------------------------------------------------------------------
VDP_SETUP_BOARD_PNT:
    CALL VDP_CLS
    LD A, 0                 ; slot 0..8
.slot_lp:
    PUSH AF
    CALL .write_slot_pnt
    POP AF
    INC A
    CP 9
    JR C, .slot_lp

    ; Draw Static HUD Frame & Labels (Cols 18..31)
    LD B, 19
    LD C, 1
    LD HL, STR_HUD_NOVA
    CALL VDP_PRINT

    LD B, 19
    LD C, 2
    LD HL, STR_HUD_HP
    CALL VDP_PRINT

    LD B, 19
    LD C, 3
    LD HL, STR_HUD_WPN
    CALL VDP_PRINT

    LD B, 19
    LD C, 4
    LD HL, STR_HUD_SOUL
    CALL VDP_PRINT

    LD B, 19
    LD C, 6
    LD HL, STR_HUD_PACT
    CALL VDP_PRINT

    LD B, 19
    LD C, 10
    LD HL, STR_HUD_TGT
    CALL VDP_PRINT

    LD B, 19
    LD C, 16
    LD HL, STR_HUD_LOG
    CALL VDP_PRINT

    LD B, 18
    LD C, 20
    LD HL, STR_HUD_CTRL1
    CALL VDP_PRINT

    LD B, 18
    LD C, 21
    LD HL, STR_HUD_CTRL2
    CALL VDP_PRINT

    LD B, 19
    LD C, 23
    LD HL, STR_HUD_TRN
    CALL VDP_PRINT
    RET

; Helper: write 6x7 fixed tile indices to PNT for slot A (0..8)
.write_slot_pnt:
    ; Compute row_idx = A / 3, col_idx = A % 3
    LD B, 0
.div3:
    CP 3
    JR C, .got_rc
    SUB 3
    INC B
    JR .div3
.got_rc:
    ; B = row_idx (0..2), A = col_idx (0..2)
    ; Starting tile index = 0x80 + col_idx * 42
    LD C, A                 ; save col_idx
    LD D, 0x80
    OR A
    JR Z, .t_ok
    LD E, A
.add42:
    LD A, D
    ADD A, 42
    LD D, A
    DEC E
    JR NZ, .add42
.t_ok:
    ; D = start tile index (0x80 / 0xAA / 0xD4)
    ; Starting screen row = row_idx * 8 + 1
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    INC A
    LD (TMP_ROW), A
    ; Starting screen col = col_idx * 6
    LD A, C
    ADD A, A
    ADD A, C                ; *3
    ADD A, A                ; *6
    LD (TMP_COL), A

    LD B, 7                 ; 7 tile rows
.row_lp:
    PUSH BC
    PUSH DE
    LD A, (TMP_COL)
    LD B, A
    LD A, (TMP_ROW)
    LD C, A
    CALL VDP_CALC_PNT       ; DE = PNT start of this card row
    POP HL                  ; H = current tile index (was D)
    LD A, H
    LD B, 6                 ; 6 tile cols
.col_lp:
    PUSH AF
    PUSH DE
    EX DE, HL
    CALL BIOS_WRTVRM
    POP DE
    POP AF
    INC A
    INC DE
    DJNZ .col_lp
    LD D, A                 ; save next tile index in D
    LD A, (TMP_ROW)
    INC A
    LD (TMP_ROW), A
    POP BC
    DJNZ .row_lp
    RET

; ----------------------------------------------------------------------------
; Render ALL dirty cards on the 3x3 board
; ----------------------------------------------------------------------------
VDP_RENDER_DIRTY_CARDS:
    LD A, 0
.lp:
    PUSH AF
    CALL GET_SLOT_PTR       ; IX = BOARD[A]
    LD A, (IX+OFF_DIRTY)
    OR A
    JR Z, .skip
    XOR A
    LD (IX+OFF_DIRTY), A
    POP AF
    PUSH AF
    CALL VDP_RENDER_CARD
.skip:
    POP AF
    INC A
    CP 9
    JR C, .lp
    RET

; ----------------------------------------------------------------------------
; Compose & Upload 1 Card (6x7 tiles = 42 tiles) for Slot A (0..8)
; ----------------------------------------------------------------------------
VDP_RENDER_CARD:
    LD (TMP_SLOT), A
    CALL GET_SLOT_PTR       ; IX = &BOARD[slot]

    ; 1. Clear CARD_PGT_BUF (336B = 0x00)
    LD HL, CARD_PGT_BUF
    LD DE, CARD_PGT_BUF + 1
    LD BC, 335
    LD (HL), 0
    LDIR

    ; 2. Determine base frame color: COL_RED if FLG_RED & not FLG_OPEN, else COL_WHITE
    LD A, (IX+OFF_FLAGS)
    BIT 2, A                ; FLG_OPEN?
    JR NZ, .use_white
    BIT 0, A                ; FLG_RED?
    JR NZ, .use_red
.use_white:
    LD A, COL_WHITE
    JR .set_col
.use_red:
    LD A, COL_RED
.set_col:
    LD (TMP_COLOR), A

    ; Fill CARD_CT_BUF (336B) with base frame color
    LD HL, CARD_CT_BUF
    LD DE, CARD_CT_BUF + 1
    LD BC, 335
    LD (HL), A
    LDIR

    ; 3. Stamp Ornate Gothic Tarot Frame from TAROT_FRAME_BIN (10 tiles)
    LD A, 0
    LD DE, CARD_PGT_BUF + (0*8)
    CALL .copy_frame_tile
    LD A, 1
    LD DE, CARD_PGT_BUF + (1*8)
    CALL .copy_frame_tile
    LD A, 1
    LD DE, CARD_PGT_BUF + (2*8)
    CALL .copy_frame_tile
    LD A, 1
    LD DE, CARD_PGT_BUF + (3*8)
    CALL .copy_frame_tile
    LD A, 1
    LD DE, CARD_PGT_BUF + (4*8)
    CALL .copy_frame_tile
    LD A, 2
    LD DE, CARD_PGT_BUF + (5*8)
    CALL .copy_frame_tile

    ; Rows 1..4: Carved Left Pillar & Right Pillar
    LD DE, CARD_PGT_BUF + (6*8)
    LD B, 4
.pil_lp:
    PUSH BC
    PUSH DE
    LD A, 3
    CALL .copy_frame_tile
    POP HL
    LD BC, 40
    ADD HL, BC
    PUSH HL
    EX DE, HL
    LD A, 4
    CALL .copy_frame_tile
    POP HL
    LD BC, 8
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .pil_lp

    ; Row 5: Nameplate Ribbon Tails (tile 30 left, tile 35 right)
    LD A, 5
    LD DE, CARD_PGT_BUF + (30*8)
    CALL .copy_frame_tile
    LD A, 6
    LD DE, CARD_PGT_BUF + (35*8)
    CALL .copy_frame_tile

    ; Row 6: BL rosette (36), Bottom filigree rail (37..40), BR rosette (41)
    LD A, 7
    LD DE, CARD_PGT_BUF + (36*8)
    CALL .copy_frame_tile
    LD A, 8
    LD DE, CARD_PGT_BUF + (37*8)
    CALL .copy_frame_tile
    LD A, 8
    LD DE, CARD_PGT_BUF + (38*8)
    CALL .copy_frame_tile
    LD A, 8
    LD DE, CARD_PGT_BUF + (39*8)
    CALL .copy_frame_tile
    LD A, 8
    LD DE, CARD_PGT_BUF + (40*8)
    CALL .copy_frame_tile
    LD A, 9
    LD DE, CARD_PGT_BUF + (41*8)
    CALL .copy_frame_tile

    ; 4. Copy 4x4 Portrait (128B PGT + 16B Red Mask) into tiles rows 1..4, cols 1..4
    LD A, (IX+OFF_CID)
    ; Offset = CID * 144 = CID * 128 + CID * 16
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    PUSH HL                 ; save *16
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    ADD HL, HL              ; *128
    POP DE
    ADD HL, DE              ; *144
    LD DE, PORTRAITS_BIN
    ADD HL, DE              ; HL = portrait PGT start (128B), HL+128 = red mask (16B)
    PUSH HL                 ; save portrait ptr

    ; Copy 4 rows of 4 tiles into CARD_PGT_BUF at tile indices (r+1)*6 + 1
    LD DE, CARD_PGT_BUF + (7 * 8) ; tile 7 = row 1, col 1
    LD B, 4
.prow_lp:
    PUSH BC
    LD BC, 32               ; 4 tiles * 8 bytes
    LDIR
    ; Skip 2 border tiles (16 bytes) in destination
    EX DE, HL
    LD BC, 16
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .prow_lp

    ; Apply 16-byte Red Mask to CARD_CT_BUF for the 4x4 portrait tiles
    POP HL
    LD DE, 128
    ADD HL, DE              ; HL = 16-byte red mask
    LD DE, CARD_CT_BUF + (7 * 8)
    LD B, 4                 ; 4 portrait rows
.m_row:
    PUSH BC
    LD B, 4                 ; 4 portrait cols
.m_col:
    PUSH BC
    LD C, (HL)              ; C = 8-bit red mask for this tile
    INC HL
    LD B, 8
.m_bit:
    RLC C
    JR NC, .m_wht
    LD A, COL_RED
    JR .m_st
.m_wht:
    LD A, COL_WHITE
.m_st:
    LD (DE), A
    INC DE
    DJNZ .m_bit
    POP BC
    DJNZ .m_col
    ; Skip 2 border tiles (16 bytes) in CT
    EX DE, HL
    LD BC, 16
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .m_row

    ; 5. Draw Top-Right 2-Digit Value into Row 0, Cols 3..4 (tiles 3 & 4)
    LD A, (IX+OFF_VAL)
    LD H, 0
.vdiv10:
    CP 10
    JR C, .vdone10
    SUB 10
    INC H
    JR .vdiv10
.vdone10:
    PUSH AF                 ; ones
    LD A, H
    OR A
    JR Z, .skip_ten
    ADD A, '0'
    LD DE, CARD_PGT_BUF + (3 * 8)
    CALL .stamp_char_top
.skip_ten:
    POP AF
    ADD A, '0'
    LD DE, CARD_PGT_BUF + (4 * 8)
    CALL .stamp_char_top

    ; 6a. Draw Attribute Icon into Row 0, Col 1 (tile 1)
    LD A, (IX+OFF_TYPE)
    LD HL, .TYPE_ICON_TBL
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    LD DE, CARD_PGT_BUF + (1 * 8)
    CALL .stamp_icon_top

    ; 6b. Draw Skill/Trait Icon into Row 0, Col 2 (tile 2)
    LD A, (IX+OFF_CID)
    LD E, A
    LD D, 0
    LD HL, CARD_TRAIT_TBL
    ADD HL, DE
    LD A, (HL)
    LD DE, CARD_PGT_BUF + (2 * 8)
    CALL .stamp_icon_top
    ; Highlight Cursed skill icon in RED even on white-framed cards!
    LD A, (IX+OFF_FLAGS)
    BIT 1, A                ; FLG_CURSED?
    JR Z, .no_curse_col
    LD HL, CARD_CT_BUF + (2 * 8) + 1
    LD B, 7
.cc_lp:
    LD (HL), COL_RED
    INC HL
    DJNZ .cc_lp
.no_curse_col:

    ; 7. Draw Inverted Tarot Nameplate Banner (Row 5, tiles 31..34)
    LD A, (IX+OFF_CID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, CARD_DEFS + 8
    ADD HL, DE
    LD DE, CARD_PGT_BUF + (31 * 8)
    LD B, 4
.nm_lp:
    PUSH BC
    LD A, (HL)
    INC HL
    PUSH HL
    PUSH DE
    CALL .stamp_char_full
    POP DE
    POP HL
    EX DE, HL
    LD BC, 8
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .nm_lp

    ; Apply Inverted Banner Color (COL_INV_R or COL_INV_W) to rows 0..6 of tiles 31..34
    LD A, (TMP_COLOR)
    CP COL_RED
    LD C, COL_INV_R
    JR Z, .inv_ok
    LD C, COL_INV_W
.inv_ok:
    LD HL, CARD_CT_BUF + (31 * 8)
    LD B, 4
.inv_t:
    PUSH BC
    LD B, 7
.inv_r:
    LD (HL), C
    INC HL
    DJNZ .inv_r
    INC HL
    POP BC
    DJNZ .inv_t

    ; 8. Upload CARD_PGT_BUF & CARD_CT_BUF (336B each) to VRAM for TMP_SLOT
    LD A, (TMP_SLOT)
    ; row_idx = A / 3 (bank 0..2), col_idx = A % 3
    LD B, 0
.sdiv3:
    CP 3
    JR C, .sgot
    SUB 3
    INC B
    JR .sdiv3
.sgot:
    ; B = bank (0..2), A = col_idx (0..2)
    ; tile offset inside bank = (0x80 + col_idx * 42) * 8
    LD C, A
    LD L, 0x80
    LD H, 0
    OR A
    JR Z, .toff_ok
.tadd42:
    LD DE, 42
    ADD HL, DE
    DEC A
    JR NZ, .tadd42
.toff_ok:
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; HL = byte offset within bank (0x0400 / 0x0550 / 0x06A0)
    ; Add bank base (B * 0x0800)
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, H
    LD H, A                 ; HL = VRAM PGT dst
    PUSH HL
    EX DE, HL
    LD HL, CARD_PGT_BUF
    LD BC, 336
    CALL BIOS_LDIRVM

    POP HL
    LD A, H
    ADD A, 0x20             ; +0x2000 -> VRAM CT dst
    LD H, A
    EX DE, HL
    LD HL, CARD_CT_BUF
    LD BC, 336
    CALL BIOS_LDIRVM
    RET

; Helper: OR font char A into tile DE (shifted down 1px under top border, full 7px tall)
.stamp_char_top:
    SUB 0x20
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, FONT_BIN
    ADD HL, BC
    ; Copy full 7 rows (0..6) of glyph into rows 1..7 of tile DE
    INC DE
    LD B, 7
.sct_lp:
    LD A, (DE)
    OR (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .sct_lp
    RET

; Helper: Copy Tarot Frame tile A (0..9) into DE (8 bytes)
.copy_frame_tile:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, TAROT_FRAME_BIN
    ADD HL, BC
    LD BC, 8
    LDIR
    RET

; Helper: OR icon ID A (1..19) into tile DE (rows 1..7)
.stamp_icon_top:
    DEC A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, ICONS_BIN
    ADD HL, BC
    INC DE
    LD B, 7
.ot_lp:
    LD A, (DE)
    OR (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .ot_lp
    RET

; Helper: Copy full 8x8 font char A into tile DE
.stamp_char_full:
    SUB 0x20
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, FONT_BIN
    ADD HL, BC
    LD BC, 8
    LDIR
    RET

.TYPE_ICON_TBL:
    DB 0x0A                 ; PLAYER -> Staff
    DB 0x04                 ; ENEMY  -> Skull
    DB 0x05                 ; BOSS   -> Crown
    DB 0x02                 ; WEAPON -> Sword
    DB 0x06                 ; POTION -> Vial
    DB 0x07                 ; TRAP   -> Thorn
    DB 0x0B                 ; SHRINE -> Chest

; ----------------------------------------------------------------------------
; Update Right-Side HUD (Top Bar + NOVA Stats + Pact + Target Inspect + Log)
; ----------------------------------------------------------------------------
VDP_UPDATE_HUD:
    ; Top Header (Row 0): "DEPTH X/3  DK:XX  SC:XXXXX"
    LD B, 0
    LD C, 0
    LD HL, STR_HUD_DEPTH
    CALL VDP_PRINT

    LD A, (PL_FLOOR)
    ADD A, '0'
    LD HL, VRAM_PNT + 6
    CALL BIOS_WRTVRM
    LD A, '/'
    LD HL, VRAM_PNT + 7
    CALL BIOS_WRTVRM
    LD A, '3'
    LD HL, VRAM_PNT + 8
    CALL BIOS_WRTVRM

    LD B, 11
    LD C, 0
    LD HL, STR_HUD_DECK
    CALL VDP_PRINT
    LD A, (DECK_COUNT)
    LD B, 14
    LD C, 0
    CALL VDP_PRINT_NUM2

    LD B, 18
    LD C, 0
    LD HL, STR_HUD_SCR
    CALL VDP_PRINT
    LD HL, (PL_SCORE)
    LD B, 21
    LD C, 0
    CALL VDP_PRINT_NUM5

    ; NOVA HP: "XX/XX" at (23, 2)
    LD A, (PL_HP)
    LD B, 23
    LD C, 2
    CALL VDP_PRINT_NUM2
    LD A, '/'
    LD HL, VRAM_PNT + (2*32) + 25
    CALL BIOS_WRTVRM
    LD A, (PL_MAX_HP)
    LD B, 26
    LD C, 2
    CALL VDP_PRINT_NUM2

    ; NOVA Weapon ATK at (23, 3)
    LD A, (PL_WPN_ATK)
    LD B, 23
    LD C, 3
    CALL VDP_PRINT_NUM2

    ; NOVA Souls: "X/9" at (23, 4)
    LD A, (PL_SOULS)
    LD B, 23
    LD C, 4
    CALL VDP_PRINT_NUM2
    LD A, '/'
    LD HL, VRAM_PNT + (4*32) + 25
    CALL BIOS_WRTVRM
    LD A, '9'
    LD HL, VRAM_PNT + (4*32) + 26
    CALL BIOS_WRTVRM

    ; Pact Beast Name at (19, 7)
    LD A, (PL_PACT_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PACT_NAME_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 19
    LD C, 7
    CALL VDP_PRINT

    ; Target Inspect (Row 11: Name, Row 12: Type + Val)
    LD A, (VAR_CUR_POS)
    CP 9
    JR NC, .no_tgt
    CALL GET_SLOT_PTR       ; IX = target slot
    LD A, (IX+OFF_CID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, CARD_DEFS + 8
    ADD HL, DE
    LD B, 19
    LD C, 11
    CALL VDP_PRINT

    LD A, (IX+OFF_TYPE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, STR_TYPE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 19
    LD C, 12
    CALL VDP_PRINT

    LD A, (IX+OFF_VAL)
    LD B, 26
    LD C, 12
    CALL VDP_PRINT_NUM2
    JR .hud_log
.no_tgt:
    LD B, 19
    LD C, 11
    LD HL, STR_NONE
    CALL VDP_PRINT

.hud_log:
    ; Action Log lines at (18, 17) and (18, 18)
    LD B, 18
    LD C, 17
    LD HL, LOG_LINE1
    CALL VDP_PRINT

    LD B, 18
    LD C, 18
    LD HL, LOG_LINE2
    CALL VDP_PRINT

    ; Turn Count at (24, 23)
    LD HL, (PL_TURNS)
    LD B, 24
    LD C, 23
    CALL VDP_PRINT_NUM5
    RET

; ----------------------------------------------------------------------------
; Update Hardware Sprites (Red 4-Corner Selection Cursor + Slash/Burst FX)
; ----------------------------------------------------------------------------
VDP_UPDATE_SPRITES:
    LD A, (VAR_CUR_POS)
    CP 9
    JP NC, VDP_HIDE_SPRITES

    ; Compute pixel (X, Y) of card slot A
    CALL .slot_to_xy        ; B = X, C = Y
    ; Blink color between COL_RED (8) and COL_LRED (9)
    LD A, (VAR_FRAME)
    AND 0x10
    LD A, 8
    JR Z, .col_ok
    LD A, 9
.col_ok:
    LD E, A                 ; E = cursor color

    LD HL, SAT_SHADOW
    ; Spr 0: Top-Left (X, Y-1)
    LD A, C
    DEC A
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), 0              ; Pattern 0 (TL)
    INC HL
    LD (HL), E
    INC HL

    ; Spr 1: Top-Right (X+32, Y-1)
    LD A, C
    DEC A
    LD (HL), A
    INC HL
    LD A, B
    ADD A, 32
    LD (HL), A
    INC HL
    LD (HL), 4              ; Pattern 4 (TR)
    INC HL
    LD (HL), E
    INC HL

    ; Spr 2: Bottom-Left (X, Y+39)
    LD A, C
    ADD A, 39
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), 8              ; Pattern 8 (BL)
    INC HL
    LD (HL), E
    INC HL

    ; Spr 3: Bottom-Right (X+32, Y+39)
    LD A, C
    ADD A, 39
    LD (HL), A
    INC HL
    LD A, B
    ADD A, 32
    LD (HL), A
    INC HL
    LD (HL), 12             ; Pattern 12 (BR)
    INC HL
    LD (HL), E
    INC HL

    ; Spr 4: Action Effect (Slash / Burst) if VAR_ANIM_TMR > 0
    LD A, (VAR_ANIM_TMR)
    OR A
    JR Z, .no_fx
    DEC A
    LD (VAR_ANIM_TMR), A
    PUSH HL
    LD A, (VAR_ANIM_POS)
    CALL .slot_to_xy        ; B=X, C=Y
    POP HL
    LD A, C
    ADD A, 19               ; center Y
    LD (HL), A
    INC HL
    LD A, B
    ADD A, 16               ; center X
    LD (HL), A
    INC HL
    LD A, (VAR_ANIM_TYP)
    CP 2
    JR Z, .fx_burst
    LD A, (VAR_ANIM_TMR)
    AND 4
    LD A, 16                ; SLASH_0
    JR Z, .fx_pat
    LD A, 20                ; SLASH_1
    JR .fx_pat
.fx_burst:
    LD A, 24                ; BURST
.fx_pat:
    LD (HL), A
    INC HL
    LD (HL), 9              ; Light Red
    INC HL
    JR .end_sat

.no_fx:
    LD (HL), 0xD0           ; Terminate SAT
    JP VDP_FLUSH_SAT

.end_sat:
    LD (HL), 0xD0
    JP VDP_FLUSH_SAT

; Helper: Slot A (0..8) -> B = pixel X (0,48,96), C = pixel Y (8,72,136)
.slot_to_xy:
    LD D, 0
.d3:
    CP 3
    JR C, .got
    SUB 3
    INC D
    JR .d3
.got:
    ; D = row (0..2), A = col (0..2)
    ; X = col * 48
    LD B, 0
    OR A
    JR Z, .xok
.xadd:
    LD C, A
    LD A, B
    ADD A, 48
    LD B, A
    LD A, C
    DEC A
    JR NZ, .xadd
.xok:
    ; Y = row * 64 + 8
    LD A, D
    RRCA
    RRCA                    ; * 64 (since D in 0..2)
    ADD A, 8
    LD C, A
    RET

; ----------------------------------------------------------------------------
; Screen Drawers: Title, Pact Select, Floor Clear, Victory, Game Over
; ----------------------------------------------------------------------------
DRAW_TITLE_SCREEN:
    CALL VDP_HIDE_SPRITES
    CALL VDP_CLS

    ; Color Bank 0 red for dramatic crimson title bar on row 6
    LD B, 13
    LD C, 5
    LD HL, STR_TITLE1
    CALL VDP_PRINT

    LD B, 8
    LD C, 7
    LD HL, STR_TITLE2
    CALL VDP_PRINT

    LD B, 6
    LD C, 10
    LD HL, STR_TITLE3
    CALL VDP_PRINT

    LD B, 6
    LD C, 15
    LD HL, STR_PRESS
    CALL VDP_PRINT

    LD B, 5
    LD C, 21
    LD HL, STR_COPY
    CALL VDP_PRINT
    RET

DRAW_PACT_SCREEN:
    CALL VDP_HIDE_SPRITES
    CALL VDP_CLS

    LD B, 7
    LD C, 3
    LD HL, STR_SEL_HDR
    CALL VDP_PRINT

    LD B, 5
    LD C, 20
    LD HL, STR_SEL_HLP
    CALL VDP_PRINT

    CALL DRAW_PACT_CHOICE
    RET

DRAW_PACT_CHOICE:
    ; Display selected Pact Beast Name & Description
    LD A, (PL_PACT_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PACT_NAME_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 9
    LD C, 9
    CALL VDP_PRINT

    LD A, (PL_PACT_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PACT_DESC_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 5
    LD C, 12
    CALL VDP_PRINT
    RET

DRAW_FLOOR_CLEAR_SCREEN:
    CALL VDP_HIDE_SPRITES
    CALL VDP_CLS
    LD B, 9
    LD C, 9
    LD HL, STR_FLR_CLR
    CALL VDP_PRINT
    LD B, 9
    LD C, 12
    LD HL, STR_FLR_HEAL
    CALL VDP_PRINT
    RET

DRAW_END_SCREEN:
    ; A = 1 for Victory, 0 for Game Over
    PUSH AF
    CALL VDP_HIDE_SPRITES
    CALL VDP_CLS
    POP AF
    OR A
    JR Z, .is_go
    LD B, 8
    LD C, 6
    LD HL, STR_VICTORY
    CALL VDP_PRINT
    JR .show_stats
.is_go:
    LD B, 8
    LD C, 6
    LD HL, STR_GAMEOVER
    CALL VDP_PRINT
.show_stats:
    LD B, 7
    LD C, 10
    LD HL, STR_FINAL_SC
    CALL VDP_PRINT
    LD HL, (PL_SCORE)
    LD B, 20
    LD C, 10
    CALL VDP_PRINT_NUM5

    LD B, 11
    LD C, 13
    LD HL, STR_RANK
    CALL VDP_PRINT

    ; Compute Rank char (S/A/B/C) from PL_SCORE
    LD HL, (PL_SCORE)
    LD DE, 2500
    OR A
    SBC HL, DE
    JR NC, .rk_s
    LD HL, (PL_SCORE)
    LD DE, 1800
    OR A
    SBC HL, DE
    JR NC, .rk_a
    LD HL, (PL_SCORE)
    LD DE, 1200
    OR A
    SBC HL, DE
    JR NC, .rk_b
    LD A, 'C'
    JR .rk_wr
.rk_s:
    LD A, 'S'
    JR .rk_wr
.rk_a:
    LD A, 'A'
    JR .rk_wr
.rk_b:
    LD A, 'B'
.rk_wr:
    LD HL, VRAM_PNT + (13*32) + 17
    CALL BIOS_WRTVRM

    LD B, 6
    LD C, 18
    LD HL, STR_RETRY
    CALL VDP_PRINT
    RET
