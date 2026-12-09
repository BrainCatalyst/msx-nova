; ============================================================================
; NOVA: HOLLOW CRYPT - VDP, 4x6 Narrow Font Engine, Pixel Bars, Refined HUD
;                      and Enclosed 4-Line 56-Char Typewriter Message Log
; ============================================================================

UPLOAD_ALL_COMMON_TILES:
        LD HL, ASSETS_TILES_COMMON
        LD DE, VRAM_PGT0
        LD BC, 2048
        CALL BIOS_LDIRVM
        LD HL, ASSETS_TILES_COMMON
        LD DE, VRAM_PGT1
        LD BC, 2048
        CALL BIOS_LDIRVM
        LD HL, ASSETS_TILES_COMMON
        LD DE, VRAM_PGT2
        LD BC, 2048
        CALL BIOS_LDIRVM
        RET

; Upload compact per-line SCREEN 2 Color Table ([tid, c0..c7]..., 0xFF) to all 3 CT banks
UPLOAD_TILE_COLORS:
        LD HL, ASSETS_TILE_COLORS
.UTC_LP:
        LD A, (HL)
        CP 0xFF
        RET Z
        INC HL
        PUSH HL ; save pointer to 8 color bytes
        ; Compute offset = tid * 8 -> (TEMP_DE)
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD (TEMP_DE), HL
        ; Bank 0
        LD DE, VRAM_CT0
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        ; Bank 1
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT1
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        ; Bank 2
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT2
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        POP HL
        LD DE, 8
        ADD HL, DE
        JR .UTC_LP

; Get current biome index (0..3): 4F mode = P_FLOOR & 3; 99F mode = P_FLOOR / 25
GET_BIOME_IDX:
        LD A, (GAME_MODE)
        OR A
        JR NZ, .GB_99
        LD A, (P_FLOOR)
        AND 0x03
        RET
.GB_99:
        LD A, (P_FLOOR)
        LD B, 0
.GB_DIV:
        CP 25
        JR C, .GB_RET
        SUB 25
        INC B
        LD C, B
        LD A, B
        CP 3
        JR Z, .GB_CAP
        LD A, (P_FLOOR)
        ; simpler: compare thresholds 25, 50, 75
.GB_CAP:
        LD A, 3
        RET
.GB_RET:
        LD A, B
        RET

; Clean threshold-based biome lookup for 99F mode
GET_BIOME_SAFE:
        LD A, (GAME_MODE)
        OR A
        JR NZ, .GBS_99
        LD A, (P_FLOOR)
        AND 0x03
        RET
.GBS_99:
        LD A, (P_FLOOR)
        CP 25
        JR C, .GBS_0
        CP 50
        JR C, .GBS_1
        CP 75
        JR C, .GBS_2
        LD A, 3
        RET
.GBS_0:
        XOR A
        RET
.GBS_1:
        LD A, 1
        RET
.GBS_2:
        LD A, 2
        RET

; Upload 16 biome wall tiles (0x80..0x8F = 128B) to all 3 PGT banks
UPLOAD_BIOME_WALLS:
        CALL GET_BIOME_SAFE
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, ASSETS_BIOMES
        ADD HL, DE
        PUSH HL
        LD DE, VRAM_PGT0 + (0x80 * 8)
        LD BC, 128
        CALL BIOS_LDIRVM
        POP HL
        PUSH HL
        LD DE, VRAM_PGT1 + (0x80 * 8)
        LD BC, 128
        CALL BIOS_LDIRVM
        POP HL
        PUSH HL
        LD DE, VRAM_PGT2 + (0x80 * 8)
        LD BC, 128
        CALL BIOS_LDIRVM

        ; Upload the same 16 biome wall tiles into DIM_WALL_TBL slots with Color #14 Gray (0xE1)!
        POP HL

        LD B, 16
        LD C, 0 ; index 0..15
.UBW_DIM_LP:
        PUSH BC
        PUSH HL
        ; Lookup dim tile ID for Bank 1 & 2 from DIM_WALL_TBL[C]
        LD E, C
        LD D, 0
        LD IX, DIM_WALL_TBL
        ADD IX, DE
        LD A, (IX+0) ; dim_id for Bank 1 & 2
        LD (TEMP_A), A
        ; Bank 0 uses 0xE3 when C == 15 (since 0x69 is used by Minimap in Bank 0)
        LD A, C
        CP 15
        LD A, (TEMP_A)
        JR NZ, .UBW_B0ID
        LD A, 0xE3
.UBW_B0ID:
        ; Compute Bank 0 offset = A * 8 -> DE
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        PUSH HL ; save tile_off_b0
        EX DE, HL ; DE = VRAM_PGT0 + tile_off_b0
        POP BC    ; BC = tile_off_b0 (save for CT0)
        POP HL    ; HL = src pattern
        PUSH HL
        PUSH BC
        LD BC, 8
        CALL BIOS_LDIRVM
        POP HL    ; tile_off_b0
        LD DE, VRAM_CT0
        ADD HL, DE
        LD BC, 8
        LD A, 0xE1 ; MSX1 Palette #14 Gray on Black!
        CALL BIOS_FILVRM

        ; Bank 1 & Bank 2 use (TEMP_A)
        LD A, (TEMP_A)
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD (TEMP_DE), HL ; save tile_off_b12

        ; Upload Bank 1 PGT & CT (0xE1)
        LD DE, VRAM_PGT1
        ADD HL, DE
        EX DE, HL
        POP HL ; src pattern
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT1
        ADD HL, DE
        LD BC, 8
        LD A, 0xE1
        CALL BIOS_FILVRM

        ; Upload Bank 2 PGT & CT (0xE1)
        LD HL, (TEMP_DE)
        LD DE, VRAM_PGT2
        ADD HL, DE
        EX DE, HL
        POP HL ; src pattern
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT2
        ADD HL, DE
        LD BC, 8
        LD A, 0xE1
        CALL BIOS_FILVRM

        POP HL
        LD DE, 8
        ADD HL, DE ; next wall pattern
        POP BC
        INC C
        DEC B
        JP NZ, .UBW_DIM_LP

        ; Apply biome-specific SCREEN 2 colors to lit walls (0x80..0x8F) & secret wall (0xC9)!
        CALL GET_BIOME_SAFE
        ADD A, A
        ADD A, A
        ADD A, A ; *8
        LD E, A
        LD D, 0
        LD HL, BIOME_WALL_CT
        ADD HL, DE
        LD (TEMP_HL), HL ; 8-byte color pattern for this biome
        ; Upload 16 lit wall tiles (0x80..0x8F) across all 3 CT banks
        LD B, 16
        LD C, 0x80
.UBW_WCT_LP:
        PUSH BC
        LD L, C
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD (TEMP_DE), HL
        LD DE, VRAM_CT0
        ADD HL, DE
        EX DE, HL
        LD HL, (TEMP_HL)
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT1
        ADD HL, DE
        EX DE, HL
        LD HL, (TEMP_HL)
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT2
        ADD HL, DE
        EX DE, HL
        LD HL, (TEMP_HL)
        LD BC, 8
        CALL BIOS_LDIRVM
        POP BC
        INC C
        DJNZ .UBW_WCT_LP
        ; Also color T_CRACK (0xC9) to match current biome lit wall!
        LD HL, (TEMP_HL)
        LD DE, VRAM_CT0 + (T_CRACK * 8)
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_HL)
        LD DE, VRAM_CT1 + (T_CRACK * 8)
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_HL)
        LD DE, VRAM_CT2 + (T_CRACK * 8)
        LD BC, 8
        CALL BIOS_LDIRVM
        RET

; Biome Lit Wall Per-Line Color Tables (B1 Crypt=#15, B2 Cavern=#7/#15, B3 Keep=#11, B4 Sanctum=#9)
BIOME_WALL_CT:
        DB 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1 ; B1F Crypt (White #15)
        DB 0x71, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0x71 ; B2F Cavern (Cyan/White #7/#15)
        DB 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1 ; B3F Keep (Light Yellow #11)
        DB 0x91, 0x91, 0x91, 0x91, 0x91, 0x91, 0x91, 0x91 ; B4F Sanctum (Light Red #9)

; 16 Universal Free Tile IDs for Color #14 Gray Dim Walls (index 15 uses 0xE3 in Bank 0)
DIM_WALL_TBL:
        DB 0x0D, 0x0E, 0x9D, 0x9E, 0xA5, 0xA6, 0xA7, 0xA8
        DB 0xAF, 0xCA, 0xCB, 0xCC, 0xCD, 0xCE, 0xCF, 0x69

; Progressive Lantern Radius (Option C): returns Manhattan radius R in A
;   LT 21..30 -> 6, LT 11..20 -> 5, LT 1..10 -> 3, LT 0 -> 2
GET_LIGHT_RADIUS:
        LD A, (P_TORCH)
        OR A
        JR Z, .GLR_0
        CP 11
        JR C, .GLR_LOW
        CP 21
        JR C, .GLR_MID
        LD A, 6
        RET
.GLR_MID:
        LD A, 5
        RET
.GLR_LOW:
        LD A, 3
        RET
.GLR_0:
        LD A, 2
        RET

CLEAR_SCREEN:
        LD HL, VRAM_PNT
        LD BC, 768
        LD A, T_VOID
        CALL BIOS_FILVRM
        RET

HIDE_SPRITES:
        LD HL, VRAM_SAT
        LD A, 0xD0
        CALL BIOS_WRTVRM
        RET

; Standard 8x8 ASCII print (for Title / Game Over / Victory / Altar)
VRAM_PRINT_STR:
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
        JR VRAM_PRINT_STR

VRAM_PRINT_DEC2:
        LD B, 0
.D10:
        CP 10
        JR C, .OUT2
        SUB 10
        INC B
        JR .D10
.OUT2:
        PUSH AF
        LD A, B
        ADD A, '0'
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

VRAM_PRINT_DEC3:
        LD B, 0
.D100:
        LD A, H
        OR A
        JR NZ, .SUB100
        LD A, L
        CP 100
        JR C, .OUT100
.SUB100:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .D100
.OUT100:
        LD A, B
        ADD A, '0'
        PUSH HL
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        POP HL
        INC DE
        LD A, L
        JR VRAM_PRINT_DEC2

VRAM_PRINT_DEC4:
        LD B, 0
.D1000:
        PUSH DE
        LD DE, 1000
        OR A
        SBC HL, DE
        POP DE
        JR C, .FIX1000
        INC B
        JR .D1000
.FIX1000:
        PUSH DE
        LD DE, 1000
        ADD HL, DE
        POP DE
        LD A, B
        ADD A, '0'
        PUSH HL
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        POP HL
        INC DE
        JR VRAM_PRINT_DEC3

; ============================================================================
; 4x6 NARROW FONT BITMAP ENGINE (2 chars per 8x8 tile -> 4px pitch!)
; ============================================================================
; Lookup 4x6 glyph pointer for ASCII char A -> HL = &ASSETS_FONT4X6[(A-0x20)*6]
GET_GLYPH4_PTR:
        SUB 0x20
        JR NC, .G4_OK1
        XOR A
.G4_OK1:
        CP 64
        JR C, .G4_OK2
        XOR A
.G4_OK2:
        ; HL = A * 6 = A*2 + A*4
        LD L, A
        LD H, 0
        ADD HL, HL ; *2
        LD D, H
        LD E, L
        ADD HL, HL ; *4
        ADD HL, DE ; *6
        LD DE, ASSETS_FONT4X6
        ADD HL, DE
        RET

; Compose 1 dynamic 8x8 tile from 2 ASCII chars (B=left, C=right) into TILE_SCRATCH
; and upload to VRAM PGT address DE. If (LOG_ROW_FLAG)!=0, sets scanline 7 = 0xFF.
COMPOSE_PAIR_TO_VRAM:
        PUSH IX
        PUSH DE
        ; Left glyph -> HL
        LD A, B
        CALL GET_GLYPH4_PTR
        LD (TEMP_HL), HL
        ; Right glyph -> HL
        LD A, C
        CALL GET_GLYPH4_PTR
        EX DE, HL ; DE = right glyph
        LD HL, (TEMP_HL) ; HL = left glyph
        LD IX, TILE_SCRATCH
        ; Scanline 0: top 1px padding (clean vertical alignment)
        LD (IX+0), 0
        ; Scanlines 1..6: 6 rows of 4x6 glyph (left in bits 7..4, right in bits 3..0)
        LD B, 6
.CP_LP:
        LD A, (DE)
        RRCA
        RRCA
        RRCA
        RRCA
        AND 0x0F
        OR (HL)
        LD (IX+1), A
        INC HL
        INC DE
        INC IX
        DJNZ .CP_LP
        ; Scanline 7: 0x00 or 0xFF (bottom border line for Row 23)
        LD A, (LOG_ROW_FLAG)
        OR A
        LD A, 0x00
        JR Z, .CP_S7
        LD A, 0xFF
.CP_S7:
        LD (TILE_SCRATCH + 7), A
        ; Upload 8 bytes to VRAM PGT at DE
        POP DE
        PUSH DE
        LD HL, TILE_SCRATCH
        LD BC, 8
        CALL BIOS_LDIRVM
        POP DE
        POP IX
        RET

; Render null-terminated string HL into B consecutive dynamic tiles starting at VRAM PGT DE
DRAW_NARROW_STR:
        XOR A
        LD (LOG_ROW_FLAG), A
.DNS_LP:
        PUSH BC
        ; Fetch left char (or space if NUL)
        LD A, (HL)
        OR A
        JR Z, .DNS_PAD_BOTH
        LD B, A
        INC HL
        LD A, (HL)
        OR A
        JR Z, .DNS_PAD_R
        LD C, A
        INC HL
        JR .DNS_EMIT
.DNS_PAD_R:
        LD C, ' '
        JR .DNS_EMIT
.DNS_PAD_BOTH:
        LD B, ' '
        LD C, ' '
.DNS_EMIT:
        PUSH HL
        CALL COMPOSE_PAIR_TO_VRAM
        POP HL
        ; DE += 8
        PUSH HL
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP HL
        POP BC
        DJNZ .DNS_LP
        RET

; ============================================================================
; 40-Pixel Smooth 1-Bit Bar Graph Renderer (5 consecutive tiles = 40px wide)
; Input: A = current value, B = max value, DE = VRAM PGT start of 5 bar tiles
; ============================================================================
DRAW_BAR40:
        ; Compute filled pixels = min(38, (A * 38) / B)
        LD C, B ; C = max
        OR A
        JR Z, .BAR_ZERO
        LD L, A
        LD H, 0
        ; HL = A * 38 = A*32 + A*4 + A*2
        ADD HL, HL ; *2
        PUSH HL
        ADD HL, HL ; *4
        PUSH HL
        ADD HL, HL ; *8
        ADD HL, HL ; *16
        ADD HL, HL ; *32
        POP BC ; *4
        ADD HL, BC
        POP BC ; *2
        ADD HL, BC
        ; Divide HL by max (TEMP_A = max)
        LD A, (TEMP_A) ; wait: use saved C! Let's save max in TEMP_A before mul
        JR .BAR_DIV
.BAR_ZERO:
        XOR A
        JR .BAR_DRAW
.BAR_DIV:
        ; Repeated subtraction (max <= 38 iterations, super fast!)
        LD B, 0 ; quotient
        LD C, A ; divisor
        OR A
        JR Z, .BAR_ZERO
.BD_LP:
        LD A, H
        OR A
        JR NZ, .BD_SUB
        LD A, L
        CP C
        JR C, .BD_DONE
.BD_SUB:
        PUSH DE
        LD E, C
        LD D, 0
        OR A
        SBC HL, DE
        POP DE
        INC B
        LD A, B
        CP 38
        JR C, .BD_LP
.BD_DONE:
        LD A, B

.BAR_DRAW:
        ; Drain from LEFT (empty pixels on left, filled pixels on right): empty = 38 - filled
        LD B, A
        LD A, 38
        SUB B
        LD (TEMP_B), A ; remaining empty px on left
        LD C, 0 ; tile index 0..4
.BT_LP:
        PUSH BC
        PUSH DE
        ; Compute interior bits for this 8px tile
        ; Tile 0: bit7=border(1), bits 6..0 = 7 interior px
        ; Tiles 1..3: bits 7..0 = 8 interior px
        ; Tile 4: bits 7..1 = 7 interior px, bit0=border(1)
        LD A, C
        CP 0
        JR Z, .BT_T0
        CP 4
        JR Z, .BT_T4
        ; Middle tile (1..3): 8 interior px
        LD B, 8
        CALL GEN_BAR_BYTE ; returns fill mask in A
        LD (TEMP_C), A    ; fill row
        LD A, 0xFF        ; top/bot border
        LD (TEMP_D), A
        JR .BT_WRITE
.BT_T0:
        LD B, 7
        CALL GEN_BAR_BYTE
        SRL A ; shift right 1 to leave bit7 for left border
        OR 0x80
        LD (TEMP_C), A
        LD A, 0x7F ; rounded left corner top/bot
        LD (TEMP_D), A
        JR .BT_WRITE
.BT_T4:
        LD B, 7
        CALL GEN_BAR_BYTE
        AND 0xFE
        OR 0x01 ; right border bit0
        LD (TEMP_C), A
        LD A, 0xFE ; rounded right corner top/bot
        LD (TEMP_D), A
.BT_WRITE:
        LD HL, TILE_SCRATCH
        LD (HL), 0x00 ; row 0 blank
        INC HL
        LD A, (TEMP_D)
        LD (HL), A    ; row 1 top border
        INC HL
        LD A, (TEMP_C)
        LD (HL), A    ; row 2 fill
        INC HL
        LD (HL), A    ; row 3 fill
        INC HL
        LD (HL), A    ; row 4 fill
        INC HL
        LD (HL), A    ; row 5 fill
        INC HL
        LD A, (TEMP_D)
        LD (HL), A    ; row 6 bottom border
        INC HL
        LD (HL), 0x00 ; row 7 blank

        POP DE
        PUSH DE
        LD HL, TILE_SCRATCH
        LD BC, 8
        CALL BIOS_LDIRVM
        POP DE
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP BC
        INC C
        LD A, C
        CP 5
        JR C, .BT_LP
        RET

; Helper: consume up to B empty pixels from (TEMP_B) on left, filling remaining pixels on right
GEN_BAR_BYTE:
        XOR A
        LD D, 0x80
.GB_LP:
        LD E, A
        LD A, (TEMP_B)
        OR A
        JR Z, .GB_FILL
        DEC A
        LD (TEMP_B), A
        LD A, E ; leave bit 0 (empty on left)
        JR .GB_NX
.GB_FILL:
        LD A, E
        OR D    ; set bit 1 (filled on right)
.GB_NX:
        SRL D
        DJNZ .GB_LP
        RET

; Helper to write 2-digit decimal of A into (HL), advancing HL by 2
BUF_DEC2:
        LD B, 0
.BD2_LP:
        CP 10
        JR C, .BD2_W
        SUB 10
        INC B
        JR .BD2_LP
.BD2_W:
        LD C, A
        LD A, B
        ADD A, '0'
        LD (HL), A
        INC HL
        LD A, C
        ADD A, '0'
        LD (HL), A
        INC HL
        RET

; Format "   XX/YY" right-aligned in 8 narrow chars (12px gap from bar) into STR_SCRATCH
FMT_RATIO:
        PUSH BC
        LD HL, STR_SCRATCH
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        CALL BUF_DEC2
        LD (HL), '/'
        INC HL
        POP BC
        LD A, B
        CALL BUF_DEC2
        LD (HL), 0
        RET

; ============================================================================
; Title / Game Over / Victory Screens (Restores standard 8x8 ASCII in Bank 2)
; ============================================================================
DRAW_TITLE:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES

        LD HL, VRAM_PNT + 2*32 + 2
        LD BC, 28
        LD A, T_WALL
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 21*32 + 2
        LD BC, 28
        LD A, T_WALL
        CALL BIOS_FILVRM

        LD HL, STR_TITLE_0
        LD DE, VRAM_PNT + 4*32 + 7
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_1
        LD DE, VRAM_PNT + 6*32 + 9
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_2
        LD DE, VRAM_PNT + 8*32 + 5
        CALL VRAM_PRINT_STR

        LD HL, STR_MODE_4F
        LD DE, VRAM_PNT + 11*32 + 9
        CALL VRAM_PRINT_STR
        LD HL, STR_MODE_99F
        LD DE, VRAM_PNT + 13*32 + 9
        CALL VRAM_PRINT_STR

        LD HL, STR_TITLE_3
        LD DE, VRAM_PNT + 16*32 + 6
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_4
        LD DE, VRAM_PNT + 17*32 + 5
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_START
        LD DE, VRAM_PNT + 19*32 + 5
        CALL VRAM_PRINT_STR

DRAW_TITLE_CURSOR:
        LD HL, VRAM_PNT + 11*32 + 7
        LD A, ' '
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 13*32 + 7
        LD A, ' '
        CALL BIOS_WRTVRM
        LD A, (TITLE_CUR)
        OR A
        JR NZ, .DTC_99
        LD HL, VRAM_PNT + 11*32 + 7
        JR .DTC_WR
.DTC_99:
        LD HL, VRAM_PNT + 13*32 + 7
.DTC_WR:
        LD A, '>'
        CALL BIOS_WRTVRM
        RET

DRAW_GAMEOVER:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES
        LD HL, STR_GAMEOVER
        LD DE, VRAM_PNT + 8*32 + 8
        CALL VRAM_PRINT_STR
        CALL DRAW_RUN_SUMMARY
        RET

DRAW_VICTORY:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES
        LD HL, STR_VICTORY
        LD DE, VRAM_PNT + 8*32 + 8
        CALL VRAM_PRINT_STR
        CALL DRAW_RUN_SUMMARY
        RET

DRAW_RUN_SUMMARY:
        LD HL, STR_SUM_TURNS
        LD DE, VRAM_PNT + 12*32 + 9
        CALL VRAM_PRINT_STR
        LD HL, (P_TURNS)
        LD DE, VRAM_PNT + 12*32 + 16
        CALL VRAM_PRINT_DEC4

        LD HL, STR_SUM_KILLS
        LD DE, VRAM_PNT + 14*32 + 9
        CALL VRAM_PRINT_STR
        LD HL, (P_KILLS)
        LD DE, VRAM_PNT + 14*32 + 16
        CALL VRAM_PRINT_DEC3

        LD HL, STR_PRESS_RETRY
        LD DE, VRAM_PNT + 18*32 + 6
        CALL VRAM_PRINT_STR
        RET

; ============================================================================
; Refined HUD Frame & Name Table Binding (Ornamental Frames + Dynamic Slots)
; ============================================================================
; Write B consecutive tile IDs starting from A to VRAM Name Table HL
PNT_FILL_SEQ:
        PUSH BC
        PUSH HL
        PUSH AF
        CALL BIOS_WRTVRM
        POP AF
        POP HL
        INC A
        INC HL
        POP BC
        DJNZ PNT_FILL_SEQ
        RET

DRAW_HUD_FRAME:
        CALL CLEAR_SCREEN

        ; Vertical divider at col 21, rows 0..18
        LD B, 19
        LD HL, VRAM_PNT + 21
.VLOOP:
        PUSH BC
        PUSH HL
        LD A, T_VDIV
        CALL BIOS_WRTVRM
        POP HL
        LD DE, 32
        ADD HL, DE
        POP BC
        DJNZ .VLOOP

        ; Row 0: Floor Name dynamic tiles 0xD0..0xD9 (Bank 0)
        LD HL, VRAM_PNT + 0*32 + 22
        LD A, 0xD0
        LD B, 10
        CALL PNT_FILL_SEQ

        ; Rows 1..6: Ornamental Minimap Box (Cols 22..31)
        LD HL, VRAM_PNT + 1*32 + 22
        LD A, T_BOX_TL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 1*32 + 23
        LD BC, 8
        LD A, T_BOX_TOP
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 1*32 + 31
        LD A, T_BOX_TR
        CALL BIOS_WRTVRM

        LD HL, VRAM_PNT + 6*32 + 22
        LD A, T_BOX_BL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 6*32 + 23
        LD BC, 8
        LD A, T_BOX_BOT
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 6*32 + 31
        LD A, T_BOX_BR
        CALL BIOS_WRTVRM

        LD B, 4
        LD HL, VRAM_PNT + 2*32 + 22
.MBOX:
        PUSH BC
        PUSH HL
        LD A, T_BOX_L
        CALL BIOS_WRTVRM
        POP HL
        PUSH HL
        LD DE, 9
        ADD HL, DE
        LD A, T_BOX_R
        CALL BIOS_WRTVRM
        POP HL
        LD DE, 32
        ADD HL, DE
        POP BC
        DJNZ .MBOX

        ; Bind dynamic Bank 0 tiles 0x60..0x7F inside the 8x4 box (4F: Room-Corridor Minimap, 99F: Status Card)
        LD HL, VRAM_PNT + 2*32 + 23
        LD A, 0x60
        LD B, 8
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 3*32 + 23
        LD A, 0x68
        LD B, 8
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 4*32 + 23
        LD A, 0x70
        LD B, 8
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 5*32 + 23
        LD A, 0x78
        LD B, 8
        CALL PNT_FILL_SEQ

.HUD_ROW7:
        ; Row 7 (Bank 0): HP Icon + 5 Bar Tiles (0xDA..0xDE) + 4 Num Tiles (0xDF..0xE2)
        LD HL, VRAM_PNT + 7*32 + 22
        LD A, T_ICO_HP
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 7*32 + 23
        LD A, 0xDA
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 8 (Bank 1): MP Icon + 5 Bar Tiles (0xD0..0xD4) + 4 Num Tiles (0xD5..0xD8)
        LD HL, VRAM_PNT + 8*32 + 22
        LD A, T_ICO_MP
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 8*32 + 23
        LD A, 0xD0
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 9 (Bank 1): LT Icon + 5 Bar Tiles (0xD9..0xDD) + 4 Num Tiles (0xDE..0xE1)
        LD HL, VRAM_PNT + 9*32 + 22
        LD A, T_ICO_LT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 9*32 + 23
        LD A, 0xD9
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 11 (Bank 1): SHD Icon + 8 Narrow Tiles (0xE5..0xEC)
        LD HL, VRAM_PNT + 11*32 + 22
        LD A, T_ICO_SHD
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 11*32 + 23
        LD A, 0xE5
        LD B, 8
        CALL PNT_FILL_SEQ

        ; Row 12: Divider
        LD HL, VRAM_PNT + 12*32 + 22
        LD BC, 10
        LD A, T_HDIV
        CALL BIOS_FILVRM

        ; Row 13 (Bank 1): Sword Icon + 3 tiles (0xED..0xEF) + Shield Icon + 3 tiles (0xF0..0xF2)
        LD HL, VRAM_PNT + 13*32 + 22
        LD A, T_ICO_ATK
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 13*32 + 23
        LD A, 0xED
        LD B, 3
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 13*32 + 26
        LD A, T_ICO_DEF
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 13*32 + 27
        LD A, 0xF0
        LD B, 3
        CALL PNT_FILL_SEQ

        ; Row 14 (Bank 1): Weapon Icon + 9 Narrow Tiles (0xF3..0xFB)
        LD HL, VRAM_PNT + 14*32 + 22
        LD A, T_ICO_WPN
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 14*32 + 23
        LD A, 0xF3
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 15 (Bank 1): Relic Icon + 9 Narrow Tiles (0x60..0x68)
        LD HL, VRAM_PNT + 15*32 + 22
        LD A, T_ICO_RLC
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 15*32 + 23
        LD A, 0x60
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 16 (Bank 2): Spell Icon + 9 Narrow Tiles (0x60..0x68)
        LD HL, VRAM_PNT + 16*32 + 22
        LD A, T_ICO_SPL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 16*32 + 23
        LD A, 0x60
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 17 (Bank 2): Potion Icon + 9 Narrow Tiles (0x6A..0x72)
        LD HL, VRAM_PNT + 17*32 + 22
        LD A, T_ICO_POT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 17*32 + 23
        LD A, 0x6A
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 18 (Bank 2): Oil Icon + 9 Narrow Tiles (0x73..0x7B)
        LD HL, VRAM_PNT + 18*32 + 22
        LD A, T_ICO_OIL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 18*32 + 23
        LD A, 0x73
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 19 (Bank 2): Enclosed Message Box Top Frame + Turn Counter (0x7C..0x7F)
        LD HL, VRAM_PNT + 19*32
        LD BC, 32
        LD A, T_HDIV
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 19*32 + 0
        LD A, T_MBOX_TL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 19*32 + 21
        LD A, T_TJUNC
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 19*32 + 27
        LD A, 0x7C
        LD B, 4
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 19*32 + 31
        LD A, T_MBOX_TR
        CALL BIOS_WRTVRM

        ; Rows 20..23: Enclosed 4-Line 56-Char Message Log Frame & Tile IDs
        ; Row 20: Left, Prompt, 0x20..0x3B (28 tiles), Blank, Right
        LD HL, VRAM_PNT + 20*32 + 0
        LD A, T_BOX_L
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 20*32 + 1
        LD A, T_PROMPT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 20*32 + 2
        LD A, 0x20
        LD B, 28
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 20*32 + 31
        LD A, T_BOX_R
        CALL BIOS_WRTVRM

        ; Row 21: Left, Prompt, 0x3C..0x57 (28 tiles), Blank, Right
        LD HL, VRAM_PNT + 21*32 + 0
        LD A, T_BOX_L
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 21*32 + 1
        LD A, T_PROMPT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 21*32 + 2
        LD A, 0x3C
        LD B, 28
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 21*32 + 31
        LD A, T_BOX_R
        CALL BIOS_WRTVRM

        ; Row 22: Left, Prompt, 0xD0..0xEB (28 tiles), Blank, Right
        LD HL, VRAM_PNT + 22*32 + 0
        LD A, T_BOX_L
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 22*32 + 1
        LD A, T_PROMPT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 22*32 + 2
        LD A, 0xD0
        LD B, 28
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 22*32 + 31
        LD A, T_BOX_R
        CALL BIOS_WRTVRM

        ; Row 23 (Bottom closed border): BL, Prompt+Bot, 0x58..0x5F (8) + 0xEC..0xFF (20), BotBlank, BR
        LD HL, VRAM_PNT + 23*32 + 0
        LD A, T_MBOX_BL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 23*32 + 1
        LD A, T_PROMPT_BOT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 23*32 + 2
        LD A, 0x58
        LD B, 8
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 23*32 + 10
        LD A, 0xEC
        LD B, 20
        CALL PNT_FILL_SEQ
        LD HL, VRAM_PNT + 23*32 + 30
        LD A, T_MBOX_BOTB
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 23*32 + 31
        LD A, T_MBOX_BR
        CALL BIOS_WRTVRM
        RET

; ============================================================================
; Live HUD Updater (Dynamic Narrow Text + Smooth 40px Bars + Key Icons)
; ============================================================================
UPDATE_HUD:
        ; 1. Floor Name (Row 0, Bank 0 0xD0..0xD9, 20 narrow chars)
        LD A, (GAME_MODE)
        OR A
        JR NZ, .FN_99F
        LD A, (P_FLOOR)
        AND 0x03
        LD B, A
        LD HL, FLOOR_NAMES_FULL
        OR A
        JR Z, .FN_OK
.FN_LP:
        LD DE, 21
        ADD HL, DE
        DJNZ .FN_LP
.FN_OK:
        LD DE, VRAM_PGT0 + (0xD0 * 8)
        LD B, 10
        CALL DRAW_NARROW_STR
        JR .BOX_UPDATE

.FN_99F:
        ; Format "B01F ABYSS CRYPT   " in LOG_FMT_BUF
        LD HL, LOG_FMT_BUF
        LD (HL), 'B'
        INC HL
        LD A, (P_FLOOR)
        INC A
        CALL BUF_DEC2
        LD (HL), 'F'
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 'A'
        INC HL
        LD (HL), 'B'
        INC HL
        LD (HL), 'Y'
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), ' '
        INC HL
        EX DE, HL ; DE = dest for biome name
        CALL GET_BIOME_SAFE
        ADD A, A
        ADD A, A
        ADD A, A ; *8
        LD C, A
        LD B, 0
        LD HL, ABYSS_BIOME_STR
        ADD HL, BC
        LD BC, 8
        LDIR ; includes NUL
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0xD0 * 8)
        LD B, 10
        CALL DRAW_NARROW_STR

.BOX_UPDATE:
        ; 2. Ornamental Box: 8x4 Minimap (4F Mode) OR LV/EXP/DEPTH/KILLS Card (99F Mode)
        LD A, (GAME_MODE)
        OR A
        JP NZ, .BOX_99F
        ; Dynamic Room-Corridor-Room 8x4 Minimap rendered into Bank 0 tiles 0x60..0x7F!
        ; Step 1: Draw crisp continuous 1px N/S/W/E corridor lines to center (x=3, y=3) -> ZERO gaps!
        ; Step 2: Overlay distinct room silhouettes (Corridor-only, 4x4 Hollow Room, 5x5 Solid Current,
        ;         6x6 Double-Core Boss/Exit, 5x5 Diamond Altar) with clean interior cutout!
        LD C, 0
.MM_LP:
        PUSH BC
        ; Clear 8-byte TILE_SCRATCH
        LD HL, TILE_SCRATCH
        LD B, 8
        XOR A
.MM_CLR:
        LD (HL), A
        INC HL
        DJNZ .MM_CLR

        ; Fetch room record into IX: +0=doors, +1=locks, +2=boss_lock, +3=type, +4=flags, +7=seed
        LD A, C
        CALL GET_ROOM_PTR
        PUSH HL
        POP IX
        BIT 0, (IX+4) ; visited?
        JP Z, .MM_UPLOAD

        ; --- STEP 1: Continuous 1px corridor lines ONLY toward VISITED neighbors (zero spoilers!) ---
        ; North (BIT 0): neighbor = C - 8
        BIT 0, (IX+0)
        JR Z, .MMC_S
        LD A, C
        SUB 8
        CALL CHK_ROOM_VISITED
        JR Z, .MMC_S
        LD A, 0x10
        LD (TILE_SCRATCH+0), A
        LD (TILE_SCRATCH+1), A
        LD (TILE_SCRATCH+2), A
        LD (TILE_SCRATCH+3), A
.MMC_S:
        ; South (BIT 1): neighbor = C + 8
        BIT 1, (IX+0)
        JR Z, .MMC_W
        LD A, C
        ADD A, 8
        CALL CHK_ROOM_VISITED
        JR Z, .MMC_W
        LD A, (TILE_SCRATCH+3)
        OR 0x10
        LD (TILE_SCRATCH+3), A
        LD A, 0x10
        LD (TILE_SCRATCH+4), A
        LD (TILE_SCRATCH+5), A
        LD (TILE_SCRATCH+6), A
        LD (TILE_SCRATCH+7), A
.MMC_W:
        ; West (BIT 2): neighbor = C - 1
        BIT 2, (IX+0)
        JR Z, .MMC_E
        LD A, C
        DEC A
        CALL CHK_ROOM_VISITED
        JR Z, .MMC_E
        LD A, (TILE_SCRATCH+3)
        OR 0xF0
        LD (TILE_SCRATCH+3), A
.MMC_E:
        ; East (BIT 3): neighbor = C + 1
        BIT 3, (IX+0)
        JR Z, .MM_ROOM_SHAPE
        LD A, C
        INC A
        CALL CHK_ROOM_VISITED
        JR Z, .MM_ROOM_SHAPE
        LD A, (TILE_SCRATCH+3)
        OR 0x1F
        LD (TILE_SCRATCH+3), A

        ; --- STEP 2: Overlay distinct room body (masks interior so corridors terminate cleanly at wall!) ---
.MM_ROOM_SHAPE:
        LD A, (P_ROOM)
        CP C
        JR NZ, .MM_NOTCUR
        ; CURRENT ROOM: 3x3 bright dot if Corridor Room, bold 5x5 solid square if Full Room!
        CALL IS_CORRIDOR_ROOM
        JR NC, .MM_CUR_ROOM
        LD A, (TILE_SCRATCH+2)
        OR 0x38
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        OR 0x38
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        OR 0x38
        LD (TILE_SCRATCH+4), A
        JP .MM_UPLOAD
.MM_CUR_ROOM:
        LD A, (TILE_SCRATCH+1)
        OR 0x7C
        LD (TILE_SCRATCH+1), A
        LD A, (TILE_SCRATCH+2)
        OR 0x7C
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        OR 0x7C
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        OR 0x7C
        LD (TILE_SCRATCH+4), A
        LD A, (TILE_SCRATCH+5)
        OR 0x7C
        LD (TILE_SCRATCH+5), A
        ; If current room is a Split Room, invert 1px divider line inside the 5x5 solid block!
        LD A, (IX+6)
        AND 0x0F
        JP Z, .MM_UPLOAD
        CALL MM_APPLY_SPLIT_INV
        JP .MM_UPLOAD

.MM_NOTCUR:
        LD A, (IX+3) ; room_type
        CP RT_EXIT
        JR NZ, .MM_CHKALT
        ; BOSS / EXIT ROOM: unmistakable 7x7 double-framed core (rows 0..6, bits 7..1 = 0xFE / 0x82 / 0xBA)
        LD A, (TILE_SCRATCH+1)
        AND 0x81
        OR 0x7E
        LD (TILE_SCRATCH+1), A
        LD A, (TILE_SCRATCH+2)
        AND 0x81
        OR 0x42
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0x81
        OR 0x5A
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0x81
        OR 0x5A
        LD (TILE_SCRATCH+4), A
        LD A, (TILE_SCRATCH+5)
        AND 0x81
        OR 0x42
        LD (TILE_SCRATCH+5), A
        LD A, (TILE_SCRATCH+6)
        AND 0x81
        OR 0x7E
        LD (TILE_SCRATCH+6), A
        JP .MM_UPLOAD

.MM_CHKALT:
        CP RT_ALTAR
        JR NZ, .MM_CHKVAL
        ; ALTAR ROOM: crisp 5x5 diamond (rows 1..5, centered at bit4)
        LD A, (TILE_SCRATCH+1)
        OR 0x10
        LD (TILE_SCRATCH+1), A
        LD A, (TILE_SCRATCH+2)
        AND 0xC7
        OR 0x38
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0x83
        OR 0x6C
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0xC7
        OR 0x38
        LD (TILE_SCRATCH+4), A
        LD A, (TILE_SCRATCH+5)
        OR 0x10
        LD (TILE_SCRATCH+5), A
        JP .MM_UPLOAD

.MM_CHKVAL:
        CP RT_VAULT
        JR Z, .MM_HOLLOW_ROOM
        CP RT_KEY
        JR Z, .MM_HOLLOW_ROOM
        CP RT_BOSSKEY
        JR Z, .MM_HOLLOW_ROOM
        ; Corridor room (matches CARVE_CORRIDOR_ROOM 100%!) -> pure 1px corridor line!
        CALL IS_CORRIDOR_ROOM
        JP C, .MM_UPLOAD

.MM_HOLLOW_ROOM:
        ; Clean 5x5 hollow room (rows 1..5, cols 6..2 = 0x7C outer, 0x44 sides; interior cleanly cut out!)
        LD A, (TILE_SCRATCH+1)
        AND 0x83
        OR 0x7C
        LD (TILE_SCRATCH+1), A
        LD A, (TILE_SCRATCH+2)
        AND 0x83
        OR 0x44
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0x83
        OR 0x44
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0x83
        OR 0x44
        LD (TILE_SCRATCH+4), A
        LD A, (TILE_SCRATCH+5)
        AND 0x83
        OR 0x7C
        LD (TILE_SCRATCH+5), A
        ; If visited Split Room, draw crisp 1px divider (/ \ - |) inside the 5x5 room frame!
        LD A, (IX+6)
        AND 0x0F
        JR Z, .MM_UPLOAD
        CALL MM_APPLY_SPLIT_LINE

.MM_UPLOAD:
        ; Upload TILE_SCRATCH (8 bytes) to VRAM_PGT0 + ((0x60 + C) * 8)
        POP BC
        PUSH BC
        LD A, C
        ADD A, 0x60
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PGT0
        ADD HL, DE
        EX DE, HL
        LD HL, TILE_SCRATCH
        LD BC, 8
        CALL BIOS_LDIRVM
        POP BC
        INC C
        LD A, C
        CP 32
        JP C, .MM_LP
        JP .HUD_BARS

.BOX_99F:
        ; Row 2 (0x60..0x67): "LV 01  EXP 00/10"
        LD HL, LOG_FMT_BUF
        LD (HL), 'L'
        INC HL
        LD (HL), 'V'
        INC HL
        LD (HL), ' '
        INC HL
        LD A, (P_LV)
        CALL BUF_DEC2
        LD (HL), ' '
        INC HL
        LD (HL), 'E'
        INC HL
        LD (HL), 'X'
        INC HL
        LD (HL), 'P'
        INC HL
        LD (HL), ' '
        INC HL
        LD A, (P_EXP)
        CALL BUF_DEC2
        LD (HL), '/'
        INC HL
        LD A, (P_NEXT_EXP)
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x60 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 3 (0x68..0x6F): "DEPTH  B01 / B99"
        LD HL, LOG_FMT_BUF
        LD (HL), 'D'
        INC HL
        LD (HL), 'E'
        INC HL
        LD (HL), 'P'
        INC HL
        LD (HL), 'T'
        INC HL
        LD (HL), 'H'
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 'B'
        INC HL
        LD A, (P_FLOOR)
        INC A
        CALL BUF_DEC2
        LD (HL), ' '
        INC HL
        LD (HL), '/'
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 'B'
        INC HL
        LD (HL), '9'
        INC HL
        LD (HL), '9'
        INC HL
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x68 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 4 (0x70..0x77): "ZONE:  CRYPT    "
        LD HL, LOG_FMT_BUF
        LD (HL), 'Z'
        INC HL
        LD (HL), 'O'
        INC HL
        LD (HL), 'N'
        INC HL
        LD (HL), 'E'
        INC HL
        LD (HL), ':'
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        EX DE, HL
        CALL GET_BIOME_SAFE
        ADD A, A
        ADD A, A
        ADD A, A
        LD C, A
        LD B, 0
        LD HL, ABYSS_BIOME_STR
        ADD HL, BC
        LD BC, 8
        LDIR
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x70 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 5 (0x78..0x7F): "KILLS: 000      "
        LD HL, (P_KILLS)
        CALL FMT_DEC3_STR ; STR_SCRATCH[0..2]
        LD HL, LOG_FMT_BUF
        LD (HL), 'K'
        INC HL
        LD (HL), 'I'
        INC HL
        LD (HL), 'L'
        INC HL
        LD (HL), 'L'
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), ':'
        INC HL
        LD (HL), ' '
        INC HL
        LD A, (STR_SCRATCH)
        LD (HL), A
        INC HL
        LD A, (STR_SCRATCH+1)
        LD (HL), A
        INC HL
        LD A, (STR_SCRATCH+2)
        LD (HL), A
        INC HL
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x78 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

.HUD_BARS:

        ; 3. HP Bar + Ratio (Row 7, Bank 0: Bar 0xDA..0xDE, Num 0xDF..0xE2)
        LD A, (P_MAX_HP)
        LD (TEMP_A), A
        LD B, A
        LD A, (P_HP)
        LD DE, VRAM_PGT0 + (0xDA * 8)
        CALL DRAW_BAR40
        LD A, (P_HP)
        LD HL, P_MAX_HP
        LD B, (HL)
        CALL FMT_RATIO
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT0 + (0xDF * 8)
        LD B, 4
        CALL DRAW_NARROW_STR

        ; 4. MP Bar + Ratio (Row 8, Bank 1: Bar 0xD0..0xD4, Num 0xD5..0xD8)
        LD A, (P_MAX_MP)
        LD (TEMP_A), A
        LD B, A
        LD A, (P_MP)
        LD DE, VRAM_PGT1 + (0xD0 * 8)
        CALL DRAW_BAR40
        LD A, (P_MP)
        LD HL, P_MAX_MP
        LD B, (HL)
        CALL FMT_RATIO
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xD5 * 8)
        LD B, 4
        CALL DRAW_NARROW_STR

        ; 5. LT (Torch) Bar + Ratio (Row 9, Bank 1: Bar 0xD9..0xDD, Num 0xDE..0xE1)
        LD A, (P_MAX_TORCH)
        LD (TEMP_A), A
        LD B, A
        LD A, (P_TORCH)
        LD DE, VRAM_PGT1 + (0xD9 * 8)
        CALL DRAW_BAR40
        LD A, (P_TORCH)
        LD HL, P_MAX_TORCH
        LD B, (HL)
        CALL FMT_RATIO
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xDE * 8)
        LD B, 4
        CALL DRAW_NARROW_STR

        ; 6. KEY Row (Row 10, Cols 22..31): up to 7 key icons, or [KEY] xNN if >= 8
        LD HL, VRAM_PNT + 10*32 + 22
        LD BC, 10
        LD A, T_VOID
        CALL BIOS_FILVRM
        LD A, (P_KEYS)
        OR A
        JR Z, .KEY_BOSS
        CP 8
        JR NC, .KEY_COMPACT
        ; Draw A key icons starting at Col 22
        LD B, A
        LD HL, VRAM_PNT + 10*32 + 22
.KEY_LP:
        PUSH BC
        PUSH HL
        LD A, T_ICO_KEY
        CALL BIOS_WRTVRM
        POP HL
        INC HL
        POP BC
        DJNZ .KEY_LP
        JR .KEY_BOSS
.KEY_COMPACT:
        ; Col 22 = Key icon, Cols 23..25 = "X08" (0xE2..0xE4)
        PUSH AF
        LD HL, VRAM_PNT + 10*32 + 22
        LD A, T_ICO_KEY
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 10*32 + 23
        LD A, 0xE2
        LD B, 3
        CALL PNT_FILL_SEQ
        POP AF
        LD HL, STR_SCRATCH
        LD (HL), 'X'
        INC HL
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xE2 * 8)
        LD B, 3
        CALL DRAW_NARROW_STR
.KEY_BOSS:
        LD A, (P_BOSS_KEY)
        OR A
        JR Z, .UPD_SHD
        LD HL, VRAM_PNT + 10*32 + 31
        LD A, T_BOSSKEY
        CALL BIOS_WRTVRM

.UPD_SHD:
        ; 7. SHARDS (Row 11, Bank 1: 0xE5..0xEC -> "045 SHARDS")
        LD HL, (P_SHARDS)
        CALL FMT_DEC3_STR ; writes 3 digits to STR_SCRATCH
        LD HL, STR_SCRATCH + 3
        LD (HL), ' '
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), 'H'
        INC HL
        LD (HL), 'A'
        INC HL
        LD (HL), 'R'
        INC HL
        LD (HL), 'D'
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xE5 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; 8. ATK & DEF (Row 13, Bank 1: 0xED..0xEF and 0xF0..0xF2)
        CALL GET_TOTAL_ATK
        LD HL, STR_SCRATCH
        LD (HL), ' '
        INC HL
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xED * 8)
        LD B, 3
        CALL DRAW_NARROW_STR

        CALL GET_TOTAL_DEF
        LD HL, STR_SCRATCH
        LD (HL), ' '
        INC HL
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xF0 * 8)
        LD B, 3
        CALL DRAW_NARROW_STR

        ; 9. Weapon Full Name (Row 14, Bank 1: 0xF3..0xFB, 17B stride)
        LD A, (P_WPN)
        LD B, A
        LD HL, WPN_NAMES_FULL
        OR A
        JR Z, .WN_OK
.WN_LP:
        LD DE, 17
        ADD HL, DE
        DJNZ .WN_LP
.WN_OK:
        LD DE, VRAM_PGT1 + (0xF3 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 10. Relic Full Name (Row 15, Bank 1: 0x60..0x68, 17B stride)
        LD A, (P_RELIC)
        LD B, A
        LD HL, RLC_NAMES_FULL
        OR A
        JR Z, .RN_OK
.RN_LP:
        LD DE, 17
        ADD HL, DE
        DJNZ .RN_LP
.RN_OK:
        LD DE, VRAM_PGT1 + (0x60 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 11. Active Spell (Row 16, Bank 2: Icon + 9 Narrow Tiles 0x60..0x68)
        LD A, (P_CUR_SPELL)
        LD B, A
        LD HL, SPELL_HUD_FULL
        OR A
        JR Z, .SN_OK
.SN_LP:
        LD DE, 19
        ADD HL, DE
        DJNZ .SN_LP
.SN_OK:
        LD DE, VRAM_PGT2 + (0x60 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 12. Potions (Row 17, Bank 2: 0x6A..0x72 -> " [X] POTION     01")
        LD HL, STR_HUD_POT_FMT
        LD DE, LOG_FMT_BUF
        LD BC, 16
        LDIR
        LD A, (P_POTIONS)
        LD HL, LOG_FMT_BUF + 16
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0x6A * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 13. Oils (Row 18, Bank 2: 0x73..0x7B -> " [C] OIL        01")
        LD HL, STR_HUD_OIL_FMT
        LD DE, LOG_FMT_BUF
        LD BC, 16
        LDIR
        LD A, (P_OILS)
        LD HL, LOG_FMT_BUF + 16
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0x73 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 14. Turn Counter (Row 19, Bank 2: 0x7C..0x7F -> "TRN 0009")
        LD HL, STR_SCRATCH
        LD (HL), 'T'
        INC HL
        LD (HL), 'R'
        INC HL
        LD (HL), 'N'
        INC HL
        LD (HL), ' '
        INC HL
        EX DE, HL
        LD HL, (P_TURNS)
        CALL FMT_DEC4_AT_DE
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT2 + (0x7C * 8)
        LD B, 4
        CALL DRAW_NARROW_STR
        RET

; Format 16-bit HL (0..999) into STR_SCRATCH[0..2]
FMT_DEC3_STR:
        LD DE, STR_SCRATCH
        LD B, 0
.F3_100:
        LD A, H
        OR A
        JR NZ, .F3_SUB
        LD A, L
        CP 100
        JR C, .F3_OUT
.F3_SUB:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .F3_100
.F3_OUT:
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        EX DE, HL
        LD A, E
        CALL BUF_DEC2
        RET

; Format 16-bit HL (0..9999) at DE (null terminated)
FMT_DEC4_AT_DE:
        LD B, 0
.F4_1000:
        PUSH DE
        LD DE, 1000
        OR A
        SBC HL, DE
        POP DE
        JR C, .F4_FIX
        INC B
        JR .F4_1000
.F4_FIX:
        PUSH DE
        LD DE, 1000
        ADD HL, DE
        POP DE
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        LD B, 0
.F4_100:
        LD A, H
        OR A
        JR NZ, .F4_S100
        LD A, L
        CP 100
        JR C, .F4_O100
.F4_S100:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .F4_100
.F4_O100:
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        EX DE, HL
        LD A, E
        CALL BUF_DEC2
        LD (HL), 0
        RET

; ============================================================================
; 4-Line 56-Char Narrow Message Log with Typewriter + Auto Line-Feed on Complete
; ============================================================================
LOG_CLEAR:
        LD HL, LOG_BUF
        LD DE, LOG_BUF + 1
        LD BC, (LOG_LINE_LEN * 4) - 1
        LD (HL), ' '
        LDIR
        XOR A
        LD (LOG_TYPE_POS), A
        LD (LOG_TYPE_LEN), A
        LD A, 1
        LD (LOG_ROW3_BLANK), A
        CALL LOG_REDRAW_ALL
        RET

; Scroll LOG_BUF rows 1..3 -> 0..2, clear row 3, redraw history & blank Row 23
LOG_FEED_BLANK_LINE:
        LD HL, LOG_BUF + LOG_LINE_LEN
        LD DE, LOG_BUF
        LD BC, LOG_LINE_LEN * 3
        LDIR
        LD HL, LOG_BUF + (LOG_LINE_LEN * 3)
        LD DE, LOG_BUF + (LOG_LINE_LEN * 3) + 1
        LD BC, LOG_LINE_LEN - 1
        LD (HL), ' '
        LDIR
        LD A, 1
        LD (LOG_ROW3_BLANK), A
        CALL LOG_REDRAW_HISTORY
        CALL LOG_CLEAR_ROW3_VRAM
        RET

; Immediately finish any in-progress typewriter line and feed 1 blank line
LOG_FLUSH_TYPING:
        LD A, (LOG_TYPE_POS)
        LD B, A
        LD A, (LOG_TYPE_LEN)
        CP B
        RET Z
        RET C
        LD (LOG_TYPE_POS), A
        CALL LOG_FEED_BLANK_LINE
        RET

; Format template string HL replacing '%' with enemy name (FMT_ENEMY_ID) and '#' with decimal (FMT_NUM)
; Preserves IX.
LOG_PUSH_FMT:
        PUSH IX
        LD DE, LOG_FMT_BUF
        LD B, 55 ; max output chars
.LPF_LP:
        LD A, (HL)
        OR A
        JR Z, .LPF_END
        INC HL
        CP '%'
        JR Z, .LPF_ENEMY
        CP '#'
        JR Z, .LPF_NUM
        LD (DE), A
        INC DE
        DJNZ .LPF_LP
        JR .LPF_END

.LPF_ENEMY:
        PUSH HL
        LD A, (FMT_ENEMY_ID)
        CP 14
        JR C, .LPF_EOK
        XOR A
.LPF_EOK:
        ADD A, A
        LD L, A
        LD H, 0
        LD IX, ENEMY_NAME_PTRS
        PUSH DE
        EX DE, HL
        ADD IX, DE
        POP DE
        LD L, (IX+0)
        LD H, (IX+1)
.LPF_ECP:
        LD A, (HL)
        OR A
        JR Z, .LPF_EDN
        LD (DE), A
        INC HL
        INC DE
        DEC B
        JR Z, .LPF_EDN_FULL
        JR .LPF_ECP
.LPF_EDN:
        POP HL
        JR .LPF_LP
.LPF_EDN_FULL:
        POP HL
        JR .LPF_END

.LPF_NUM:
        PUSH HL
        LD A, (FMT_NUM)
        LD C, 0
.LPF_D10:
        CP 10
        JR C, .LPF_D1
        SUB 10
        INC C
        JR .LPF_D10
.LPF_D1:
        LD H, A ; remainder (ones)
        LD A, C
        OR A
        JR Z, .LPF_ONES
        ADD A, '0'
        LD (DE), A
        INC DE
        DEC B
        JR Z, .LPF_NDN_FULL
.LPF_ONES:
        LD A, H
        ADD A, '0'
        LD (DE), A
        INC DE
        DEC B
        JR Z, .LPF_NDN_FULL
        POP HL
        JR .LPF_LP
.LPF_NDN_FULL:
        POP HL

.LPF_END:
        XOR A
        LD (DE), A
        POP IX
        LD HL, LOG_FMT_BUF
        ; fall through to LOG_PUSH

; Push null-terminated string at HL to Row 23 with typewriter animation!
LOG_PUSH:
        PUSH HL
        ; If Row 23 currently holds text (not blank), scroll it up first so it is preserved!
        LD A, (LOG_ROW3_BLANK)
        OR A
        JR NZ, .LP_NO_SHIFT
        LD HL, LOG_BUF + LOG_LINE_LEN
        LD DE, LOG_BUF
        LD BC, LOG_LINE_LEN * 3
        LDIR
.LP_NO_SHIFT:
        ; Clear row 3 (56 spaces)
        LD HL, LOG_BUF + (LOG_LINE_LEN * 3)
        LD DE, LOG_BUF + (LOG_LINE_LEN * 3) + 1
        LD BC, LOG_LINE_LEN - 1
        LD (HL), ' '
        LDIR
        ; Copy new string into row 3 and measure length
        POP HL
        LD DE, LOG_BUF + (LOG_LINE_LEN * 3)
        LD B, 0
.LP_CP:
        LD A, (HL)
        OR A
        JR Z, .LP_DONE
        LD (DE), A
        INC HL
        INC DE
        INC B
        LD A, B
        CP LOG_LINE_LEN
        JR C, .LP_CP
.LP_DONE:
        LD A, B
        LD (LOG_TYPE_LEN), A
        XOR A
        LD (LOG_TYPE_POS), A
        LD (LOG_ROW3_BLANK), A

        ; Redraw history Rows 20..22 immediately + clear Row 23 for typewriter
        CALL LOG_REDRAW_HISTORY
        CALL LOG_CLEAR_ROW3_VRAM
        RET

LOG_REDRAW_ALL:
        CALL LOG_REDRAW_HISTORY
        CALL LOG_RENDER_ROW3_FULL
        RET

LOG_REDRAW_HISTORY:
        XOR A
        LD (LOG_ROW_FLAG), A
        ; Row 20 -> Bank 2 tiles 0x20..0x3B (28 tiles)
        LD HL, LOG_BUF
        LD DE, VRAM_PGT2 + (0x20 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        ; Row 21 -> Bank 2 tiles 0x3C..0x57 (28 tiles)
        LD HL, LOG_BUF + LOG_LINE_LEN
        LD DE, VRAM_PGT2 + (0x3C * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        ; Row 22 -> Bank 2 tiles 0xD0..0xEB (28 tiles)
        LD HL, LOG_BUF + (LOG_LINE_LEN * 2)
        LD DE, VRAM_PGT2 + (0xD0 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        RET

; Render B tiles (2*B chars) from fixed-width buffer HL to VRAM PGT DE
LOG_RENDER_BUF_LINE:
        PUSH BC
        LD B, (HL)
        INC HL
        LD C, (HL)
        INC HL
        PUSH HL
        CALL COMPOSE_PAIR_TO_VRAM
        POP HL
        PUSH HL
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP HL
        POP BC
        DJNZ LOG_RENDER_BUF_LINE
        RET

LOG_CLEAR_ROW3_VRAM:
        ; Fill Row 23 dynamic tiles (0x58..0x5F and 0xEC..0xFF) with blank + bottom border (0xFF on scanline 7)
        LD A, 1
        LD (LOG_ROW_FLAG), A
        LD B, 8
        LD DE, VRAM_PGT2 + (0x58 * 8)
.CR3_A:
        PUSH BC
        LD B, ' '
        LD C, ' '
        CALL COMPOSE_PAIR_TO_VRAM
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP BC
        DJNZ .CR3_A
        LD B, 20
        LD DE, VRAM_PGT2 + (0xEC * 8)
.CR3_B:
        PUSH BC
        LD B, ' '
        LD C, ' '
        CALL COMPOSE_PAIR_TO_VRAM
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP BC
        DJNZ .CR3_B
        RET

LOG_RENDER_ROW3_FULL:
        LD A, 1
        LD (LOG_ROW_FLAG), A
        LD HL, LOG_BUF + (LOG_LINE_LEN * 3)
        LD DE, VRAM_PGT2 + (0x58 * 8)
        LD B, 8
        CALL LOG_RENDER_BUF_LINE
        LD HL, LOG_BUF + (LOG_LINE_LEN * 3) + 16
        LD DE, VRAM_PGT2 + (0xEC * 8)
        LD B, 20
        CALL LOG_RENDER_BUF_LINE
        RET

; Called every VBlank (60Hz): types 1 character per frame into Row 23,
; and upon completing the line, feeds 1 blank line so Row 23 is ready for next event!
LOG_TYPE_TICK:
        LD A, (LOG_TYPE_POS)
        LD B, A
        LD A, (LOG_TYPE_LEN)
        CP B
        RET Z
        RET C
        ; Advance LOG_TYPE_POS by 1
        INC B
        LD A, B
        LD (LOG_TYPE_POS), A
        ; Determine which tile index (0..27) was just updated: tile = (pos - 1) >> 1
        DEC A
        SRL A
        LD C, A
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, LOG_BUF + (LOG_LINE_LEN * 3)
        ADD HL, DE
        LD B, (HL)
        INC HL
        LD A, (LOG_TYPE_POS)
        AND 1
        JR Z, .LTT_EVEN
        LD C, ' '
        JR .LTT_VRAM
.LTT_EVEN:
        LD C, (HL)
.LTT_VRAM:
        LD A, (LOG_TYPE_POS)
        DEC A
        SRL A
        CP 8
        JR NC, .LTT_HI
        ADD A, 0x58
        JR .LTT_ADDR
.LTT_HI:
        SUB 8
        ADD A, 0xEC
.LTT_ADDR:
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PGT2
        ADD HL, DE
        EX DE, HL
        LD A, 1
        LD (LOG_ROW_FLAG), A
        CALL COMPOSE_PAIR_TO_VRAM

        ; Check if we just finished typing the last character -> auto line-feed!
        LD A, (LOG_TYPE_POS)
        LD B, A
        LD A, (LOG_TYPE_LEN)
        CP B
        RET NZ
        CALL LOG_FEED_BLANK_LINE
        RET

; ============================================================================
; Room Renderer (21x19 Playfield + Torch Darkness FoW + Animated Enemies)
; ============================================================================
CLEAR_VIS_MAP:
        LD HL, VIS_MAP
        LD DE, VIS_MAP + 1
        LD BC, PF_SIZE - 1
        LD (HL), 0
        LDIR
        LD A, 0xFF
        LD (VIS_LAST_X), A
        LD (VIS_LAST_Y), A
        RET

; ============================================================================
; COMPUTE_FOV: Wall-Occluded Line-of-Sight (Bresenham) + Memory / 18-Step Glow
;   - VIS_MAP[i] == 0    : Unseen (pitch black T_VOID -> ZERO spoilers!)
;   - VIS_MAP[i] == 1..18: Dim / Remembered (Memory) or Fading Glow (decays on move only)
;   - VIS_MAP[i] == 0xFF : Currently illuminated by NOVA lantern (clear LOS <= R)
; ============================================================================
COMPUTE_FOV:
        ; Decay Glow ONLY when NOVA actually moves to a different tile (no decay during combat/wait!)
        LD A, (VIS_LAST_X)
        CP 0xFF
        JR Z, .CF_SYNC_POS
        LD B, A
        LD A, (P_X)
        CP B
        JR NZ, .CF_MOVED
        LD A, (VIS_LAST_Y)
        LD B, A
        LD A, (P_Y)
        CP B
        JR NZ, .CF_MOVED
        XOR A
        JR .CF_NO_DEC
.CF_MOVED:
        LD A, (P_X)
        LD (VIS_LAST_X), A
        LD A, (P_Y)
        LD (VIS_LAST_Y), A
        LD A, (VISION_MODE) ; 1 = decay glow by 1, 0 = permanent memory
        JR .CF_NO_DEC
.CF_SYNC_POS:
        LD A, (P_X)
        LD (VIS_LAST_X), A
        LD A, (P_Y)
        LD (VIS_LAST_Y), A
        XOR A
.CF_NO_DEC:
        LD D, A ; D = 1 if NOVA moved in Glow Mode (decay 1..18 -> 0..17)

        ; Pass 1: Demote previous 0xFF -> 18, and decay 1..18 only when D == 1
        LD HL, VIS_MAP
        LD BC, PF_SIZE
.CF_P1:
        LD A, (HL)
        OR A
        JR Z, .CF_P1NX
        CP 0xFF
        JR NZ, .CF_P1DEC
        LD (HL), 18 ; start 18-step phosphorescent glow / permanent memory
        JR .CF_P1NX
.CF_P1DEC:
        LD E, A
        LD A, D
        OR A
        JR Z, .CF_P1NX
        DEC E
        LD (HL), E
.CF_P1NX:
        INC HL
        DEC BC
        LD A, B
        OR C
        JR NZ, .CF_P1

        ; Mark NOVA tile itself as 0xFF
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        CALL GET_VIS_PTR
        LD (HL), 0xFF

        ; Pass 2: Cast Wall-Occluded Bresenham LOS to every tile within Manhattan radius R!
        CALL GET_LIGHT_RADIUS
        LD (TEMP_D), A ; R (2..6)

        LD E, 0 ; ty = 0..18
.CF_YLP:
        ; Quick Y-range prune: |ty - P_Y| <= R
        LD A, (P_Y)
        SUB E
        JR NC, .CF_DY
        NEG
.CF_DY:
        LD B, A
        LD A, (TEMP_D)
        CP B
        JR C, .CF_YNX ; |dy| > R -> skip entire row!

        LD D, 0 ; tx = 0..20
.CF_XLP:
        LD A, (P_X)
        SUB D
        JR NC, .CF_DX
        NEG
.CF_DX:
        ADD A, B ; |dx| + |dy|
        JR Z, .CF_XNX ; skip (P_X, P_Y)
        LD C, A
        LD A, (TEMP_D)
        CP C
        JR C, .CF_XNX ; Manhattan dist > R

        ; Cast Bresenham ray from (P_X, P_Y) to (D=tx, E=ty) -> Carry=1 if visible!
        PUSH BC
        PUSH DE
        CALL CHECK_LOS_RAY
        POP DE
        POP BC
        JR NC, .CF_XNX
        ; Visible! Mark VIS_MAP[ty*21 + tx] = 0xFF
        LD A, E
        CALL GET_VIS_PTR
        LD (HL), 0xFF
.CF_XNX:
        INC D
        LD A, D
        CP PF_W
        JR C, .CF_XLP
.CF_YNX:
        INC E
        LD A, E
        CP PF_H
        JR C, .CF_YLP
        RET

; Helper: HL = &VIS_MAP[A*21 + D] (preserves DE)
GET_VIS_PTR:
        PUSH DE
        PUSH DE
        CALL MUL21
        POP DE
        LD E, D
        LD D, 0
        ADD HL, DE
        LD DE, VIS_MAP
        ADD HL, DE
        POP DE
        RET

; Integer Bresenham Line-of-Sight from (P_X, P_Y) to target (D=tx, E=ty).
; Returns Carry=1 if clear LOS (target itself can be a wall so wall faces light up!),
; Carry=0 if an intermediate opaque tile blocks the ray.
; Uses GEN_DIST+6..+15 as scratch (free during gameplay!).
LOS_X0  EQU GEN_DIST + 6
LOS_Y0  EQU GEN_DIST + 7
LOS_TX  EQU GEN_DIST + 8
LOS_TY  EQU GEN_DIST + 9
LOS_DX  EQU GEN_DIST + 10
LOS_DY  EQU GEN_DIST + 11
LOS_SX  EQU GEN_DIST + 12
LOS_SY  EQU GEN_DIST + 13
LOS_ERR EQU GEN_DIST + 14 ; signed 8-bit error (dx, dy <= 6 so never overflows!)

CHECK_LOS_RAY:
        LD A, D
        LD (LOS_TX), A
        LD A, E
        LD (LOS_TY), A
        LD A, (P_X)
        LD (LOS_X0), A
        LD C, A
        LD A, D
        SUB C
        JR NC, .LR_PX
        NEG
        LD C, 0xFF ; sx = -1
        JR .LR_SX
.LR_PX:
        LD C, 1    ; sx = +1
.LR_SX:
        LD (LOS_DX), A
        LD A, C
        LD (LOS_SX), A

        LD A, (P_Y)
        LD (LOS_Y0), A
        LD C, A
        LD A, E
        SUB C
        JR NC, .LR_PY
        NEG
        LD C, 0xFF ; sy = -1
        JR .LR_SY
.LR_PY:
        LD C, 1    ; sy = +1
.LR_SY:
        LD (LOS_DY), A
        LD A, C
        LD (LOS_SY), A

        ; err = dx - dy
        LD A, (LOS_DX)
        LD B, A
        LD A, (LOS_DY)
        LD C, A
        LD A, B
        SUB C
        LD (LOS_ERR), A

.LR_STEP:
        ; e2 = err * 2 (signed)
        LD A, (LOS_ERR)
        ADD A, A
        LD B, A ; B = e2

        ; if e2 > -dy (i.e. e2 + dy > 0 -> signed): err -= dy; x0 += sx
        LD A, (LOS_DY)
        ADD A, B ; A = e2 + dy (signed)
        JP M, .LR_CHKY ; negative -> skip X step
        JR Z, .LR_CHKY ; zero -> skip X step
        LD A, (LOS_ERR)
        LD C, A
        LD A, (LOS_DY)
        LD E, A
        LD A, C
        SUB E
        LD (LOS_ERR), A
        LD A, (LOS_X0)
        LD C, A
        LD A, (LOS_SX)
        ADD A, C
        LD (LOS_X0), A

.LR_CHKY:
        ; if e2 < dx (i.e. dx - e2 > 0 -> signed): err += dx; y0 += sy
        LD A, (LOS_DX)
        SUB B ; A = dx - e2 (signed)
        JP M, .LR_AT
        JR Z, .LR_AT
        LD A, (LOS_ERR)
        LD C, A
        LD A, (LOS_DX)
        ADD A, C
        LD (LOS_ERR), A
        LD A, (LOS_Y0)
        LD C, A
        LD A, (LOS_SY)
        ADD A, C
        LD (LOS_Y0), A

.LR_AT:
        ; Reached target (LOS_TX, LOS_TY)? -> VISIBLE!
        LD A, (LOS_X0)
        LD D, A
        LD HL, LOS_TX
        CP (HL)
        JR NZ, .LR_CHK_OPQ
        LD A, (LOS_Y0)
        LD E, A
        LD HL, LOS_TY
        CP (HL)
        JR NZ, .LR_CHK_OPQ
        SCF
        RET

.LR_CHK_OPQ:
        ; Intermediate cell (D=x0, E=y0): check if opaque (wall 0x80..0x8F, pillar, secret wall, locked doors)!
        LD A, (LOS_Y0)
        LD E, A
        CALL GET_GRID_PTR
        LD A, (HL)
        LD C, A
        AND 0xF0
        CP 0x80
        JR Z, .LR_BLK
        LD A, C
        CP T_PILLAR
        JR Z, .LR_BLK
        CP T_CRACK
        JR Z, .LR_BLK
        CP T_DOOR_KEY
        JR Z, .LR_BLK
        CP T_DOOR_BOSS
        JR Z, .LR_BLK
        JP .LR_STEP

.LR_BLK:
        OR A ; Carry = 0 (blocked!)
        RET

RENDER_ROOM:
        CALL COMPUTE_FOV

        LD B, 0 ; y = 0..18
.Y_LOOP:
        PUSH BC
        LD H, 0
        LD L, B
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PNT
        ADD HL, DE
        LD (TEMP_DE), HL

        LD A, B
        CALL MUL21
        PUSH HL
        LD DE, ROOM_GRID
        ADD HL, DE
        LD (TEMP_HL), HL
        POP HL
        LD DE, VIS_MAP
        ADD HL, DE
        LD (GEN_DIST + 16), HL ; pointer into VIS_MAP row!

        LD C, 0 ; x = 0..20
.X_LOOP:
        PUSH BC
        LD HL, (GEN_DIST + 16)
        LD A, (HL) ; VIS_MAP state: 0=unseen, 1..18=dim/glow, 0xFF=lit LOS
        INC HL
        LD (GEN_DIST + 16), HL
        OR A
        JR NZ, .RR_SEEN
        LD A, T_VOID ; pitch black unseen!
        JP .WRITE_TILE
.RR_SEEN:
        CP 0xFF
        JP Z, .VISIBLE

        ; Dim / Remembered / Phosphorescent Glow (1..18): Gray #14 normal biome walls!
        LD HL, (TEMP_HL)
        LD A, (HL)
        LD D, A
        AND 0xF0
        CP 0x80
        JR Z, .DIM_WALL
        LD A, D
        CP T_CRACK
        JR NZ, .DIM_CHK_PIL
        LD A, 0x0D
        JR .WRITE_TILE
.DIM_CHK_PIL:
        CP T_PILLAR
        JR NZ, .DIM_CHK_DEC
        LD A, B
        CP 8
        LD A, 0xE3
        JR C, .WRITE_TILE
        LD A, 0x69
        JR .WRITE_TILE
.DIM_CHK_DEC:
        CP T_DOT1
        JR C, .DIM_KEEP
        CP T_PEBBLE + 1
        JR NC, .DIM_KEEP
        LD A, T_FLOOR
        JR .WRITE_TILE
.DIM_KEEP:
        LD A, D
        CP T_CHEST_C
        JR Z, .DIM_HIDE
        CP T_CHEST_O
        JR Z, .DIM_HIDE
        CP T_KEY
        JR C, .DIM_STRUCT
        CP T_SHARD + 1
        JR C, .DIM_HIDE
.DIM_STRUCT:
        LD A, D
        JR .WRITE_TILE
.DIM_HIDE:
        LD A, T_FLOOR
        JR .WRITE_TILE

.DIM_WALL:
        LD A, D
        AND 0x0F
        CP 15
        JR NZ, .DW_TBL
        LD A, B
        CP 8
        LD A, 0xE3
        JR C, .WRITE_TILE
        LD A, 0x69
        JR .WRITE_TILE
.DW_TBL:
        LD E, A
        LD D, 0
        LD HL, DIM_WALL_TBL
        ADD HL, DE
        LD A, (HL)
        JR .WRITE_TILE

.VISIBLE:
        LD HL, (TEMP_HL)
        LD A, (HL)
.WRITE_TILE:
        LD HL, (TEMP_DE)
        CALL BIOS_WRTVRM
        LD HL, (TEMP_HL)
        INC HL
        LD (TEMP_HL), HL
        LD HL, (TEMP_DE)
        INC HL
        LD (TEMP_DE), HL
        POP BC
        INC C
        LD A, C
        CP PF_W
        JP C, .X_LOOP

        POP BC
        INC B
        LD A, B
        CP PF_H
        JP C, .Y_LOOP

RENDER_ENEMIES_ONLY:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.E_LOOP:
        LD A, (IX+0)
        OR A
        JR Z, .E_NEXT
        ; Enemy is ONLY visible when its tile has VIS_MAP == 0xFF (clear Wall-LOS inside lantern light!)
        LD D, (IX+2)
        LD A, (IX+3)
        CALL GET_VIS_PTR
        LD A, (HL)
        CP 0xFF
        JR NZ, .E_NEXT
.E_VIS:
        LD H, 0
        LD L, (IX+3)
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD E, (IX+2)
        LD D, 0
        ADD HL, DE
        LD DE, VRAM_PNT
        ADD HL, DE
        LD A, (IX+1)
        CP 10
        JR NC, .DRAW_BOSS
        ADD A, A
        ADD A, T_MON_BASE
        LD C, A
        LD A, (ANIM_PHASE)
        ADD A, C
        PUSH BC
        CALL BIOS_WRTVRM
        POP BC
        JR .E_NEXT
.DRAW_BOSS:
        PUSH BC
        PUSH HL
        LD A, T_BOSS_TL
        CALL BIOS_WRTVRM
        POP HL
        INC HL
        PUSH HL
        LD A, T_BOSS_TL + 1
        CALL BIOS_WRTVRM
        POP HL
        LD DE, 31
        ADD HL, DE
        PUSH HL
        LD A, T_BOSS_TL + 2
        CALL BIOS_WRTVRM
        POP HL
        INC HL
        LD A, T_BOSS_TL + 3
        CALL BIOS_WRTVRM
        POP BC
.E_NEXT:
        LD DE, 16
        ADD IX, DE
        DJNZ .E_LOOP
        RET

UPDATE_SPRITES:
        LD HL, OAM_SHADOW
        LD A, (P_Y)
        ADD A, A
        ADD A, A
        ADD A, A
        DEC A
        LD (HL), A
        INC HL
        LD A, (P_X)
        ADD A, A
        ADD A, A
        ADD A, A
        LD (HL), A
        INC HL
        LD A, (P_DIR)
        ADD A, A
        LD B, A
        LD A, (P_STEP_ANIM)
        AND 1
        ADD A, B
        LD (HL), A
        INC HL
        LD (HL), 0x03 ; NOVA Theme Color: Light Green #3!
        INC HL

        LD A, (FX_TIMER)
        OR A
        JR Z, .NO_FX
        DEC A
        LD (FX_TIMER), A
        LD A, (FX_Y)
        ADD A, A
        ADD A, A
        ADD A, A
        DEC A
        LD (HL), A
        INC HL
        LD A, (FX_X)
        ADD A, A
        ADD A, A
        ADD A, A
        LD (HL), A
        INC HL
        LD A, (FX_TYPE)
        LD B, A
        ADD A, 7
        LD (HL), A
        INC HL
        ; FX Sprite Color: 1=Spark (Cyan #7), 2=Slash (Lt Yellow #11), other=Hit (Lt Red #9)
        LD A, B
        CP 1
        LD A, 0x07
        JR Z, .FX_COL
        LD A, B
        CP 2
        LD A, 0x0B
        JR Z, .FX_COL
        LD A, 0x09
.FX_COL:
        LD (HL), A
        INC HL
.NO_FX:
        ; Emit Floating Damage/Heal Popup Slot 0 (Enemy/Target, SPT patterns 16..18)
        LD IX, POP0_TIMER
        LD C, 16
        CALL EMIT_POPUP_OAM

        ; Emit Floating Damage/Heal Popup Slot 1 (NOVA, SPT patterns 19..21)
        LD IX, POP1_TIMER
        LD C, 19
        CALL EMIT_POPUP_OAM

        LD (HL), 0xD0
        LD HL, OAM_SHADOW
        LD DE, VRAM_SAT
        LD BC, 36
        CALL BIOS_LDIRVM
        RET

; Emit 1..3 OAM sprites for popup slot at IX (pat0 in C, IX+3 = sprite count 1..3), advancing HL
EMIT_POPUP_OAM:
        LD A, (IX+0) ; timer
        OR A
        RET Z
        DEC A
        LD (IX+0), A
        ; rise = (24 - timer) >> 2 (rises smoothly 0..6 px over 24 frames)
        LD B, A
        LD A, 24
        SUB B
        SRL A
        SRL A
        LD B, A ; rise
        LD A, (IX+2) ; base Y
        SUB B
        JR NC, .EPO_YOK
        XOR A
.EPO_YOK:
        DEC A ; TMS9918A Y is y-1
        LD D, A      ; D = sprite Y
        LD E, (IX+1) ; E = sprite X
        LD A, (IX+3) ; count: 1, 2, or 3 sprites
        CP 1
        JR Z, .EPO_ONE
        ; 2 or 3 sprites (up to 4 digits: 16px or 24px wide)
        LD B, A
.EPO_MULTI:
        LD (HL), D
        INC HL
        LD (HL), E
        INC HL
        LD (HL), C
        INC HL
        LD (HL), 0x0F
        INC HL
        LD A, E
        ADD A, 8
        LD E, A
        INC C
        DJNZ .EPO_MULTI
        RET
.EPO_ONE:
        ; 1-digit: main White sprite + 1px Black drop-shadow sprite at (E+1, D+1)
        LD (HL), D
        INC HL
        LD (HL), E
        INC HL
        LD (HL), C
        INC HL
        LD (HL), 0x0F
        INC HL
        LD A, D
        INC A
        LD (HL), A
        INC HL
        LD A, E
        INC A
        LD (HL), A
        INC HL
        LD (HL), C
        INC HL
        LD (HL), 0x01
        INC HL
        RET

; ============================================================================
; SPAWN_POPUP (8-bit A=1..99) & SPAWN_POPUP16 (16-bit HL=1..9999):
;   Compose signed floating number ("-4", "+12", "-256", "+9999") into SPT!
;   Inputs: HL (or A) = value (1..9999), B = sign ("-" or "+"),
;           C = slot (0=enemy, 1=NOVA), D = tile X (0..20), E = tile Y (0..18)
;   Preserves IX, IY.
; ============================================================================
SPAWN_POPUP:
        LD L, A
        LD H, 0
SPAWN_POPUP16:
        PUSH IX
        PUSH IY
        PUSH HL ; 16-bit value
        PUSH BC ; B=sign, C=slot
        PUSH DE ; D=tx, E=ty

        ; Select slot RAM pointer -> IY, and SPT base pattern -> A (16 or 19)
        LD A, C
        OR A
        JR NZ, .SP_S1
        LD IY, POP0_TIMER
        LD A, 16
        JR .SP_SOK
.SP_S1:
        LD IY, POP1_TIMER
        LD A, 19
.SP_SOK:
        ; Compute VRAM_SPT + (pat0 * 8) -> HL
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_SPT
        ADD HL, DE
        LD (TEMP_DE), HL ; save SPT VRAM dest

        POP DE ; D=tx, E=ty
        ; Pixel X = min(D * 8, 144) so 4-digit (24px) never clips into right HUD!
        LD A, D
        ADD A, A
        ADD A, A
        ADD A, A
        CP 145
        JR C, .SP_XOK
        LD A, 144
.SP_XOK:
        LD (IY+1), A
        ; Stagger Y slightly between slot 0 (enemy: E*8 - 7) and slot 1 (NOVA: E*8 - 14)
        ; so even simultaneous 4-digit popups never exceed TMS9918A 4-sprites-per-line limit!
        LD A, E
        ADD A, A
        ADD A, A
        ADD A, A
        LD B, A
        POP HL ; H=sign, L=slot (was pushed as BC)
        PUSH HL
        LD A, L
        OR A
        LD A, B
        JR NZ, .SP_YNOVA
        CP 8
        JR NC, .SP_YE_SUB
        LD A, 8
        JR .SP_YWR
.SP_YE_SUB:
        SUB 7
        JR .SP_YWR
.SP_YNOVA:
        CP 15
        JR NC, .SP_YN_SUB
        LD A, 8
        JR .SP_YWR
.SP_YN_SUB:
        SUB 14
.SP_YWR:
        LD (IY+2), A
        LD (IY+0), 24 ; 24 frames (~0.4s) duration

        POP BC ; B = sign char ("-" or "+")
        POP HL ; HL = 16-bit value (1..9999)
        PUSH BC ; save sign

        ; Convert HL (0..9999) into 4 ASCII digits at STR_SCRATCH[0..3]
        LD DE, STR_SCRATCH
        LD B, 0
.SP_1000:
        PUSH DE
        LD DE, 1000
        OR A
        SBC HL, DE
        POP DE
        JR C, .SP_1000_DN
        INC B
        JR .SP_1000
.SP_1000_DN:
        PUSH DE
        LD DE, 1000
        ADD HL, DE
        POP DE
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE

        LD B, 0
.SP_100:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        JR C, .SP_100_DN
        INC B
        JR .SP_100
.SP_100_DN:
        PUSH DE
        LD DE, 100
        ADD HL, DE
        POP DE
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE

        LD A, L
        LD B, 0
.SP_10:
        CP 10
        JR C, .SP_10_DN
        SUB 10
        INC B
        JR .SP_10
.SP_10_DN:
        LD C, A
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        LD A, C
        ADD A, '0'
        LD (DE), A

        ; Build compact string into LOG_FMT_BUF: [sign, significant digits..., " ", NUL]
        POP BC ; B = sign
        LD HL, LOG_FMT_BUF
        LD (HL), B
        INC HL
        LD DE, STR_SCRATCH
        LD B, 3 ; skip up to 3 leading zeros
.SP_LZ:
        LD A, (DE)
        CP '0'
        JR NZ, .SP_COPY_DIGS
        INC DE
        DJNZ .SP_LZ
.SP_COPY_DIGS:
        INC B ; remaining digits = 1..4
        LD C, B ; C = digit count (1..4)
.SP_CD_LP:
        LD A, (DE)
        LD (HL), A
        INC DE
        INC HL
        DJNZ .SP_CD_LP
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 0

        ; Sprite count = (1 + digit_count + 1) >> 1:
        ;   1 digit -> 1 sprite; 2 or 3 digits -> 2 sprites; 4 digits -> 3 sprites!
        LD A, C
        ADD A, 2
        SRL A
        LD (IY+3), A

        ; Render (IY+3) narrow-font sprite tiles from LOG_FMT_BUF to (TEMP_DE)
        LD HL, LOG_FMT_BUF
        LD DE, (TEMP_DE)
        LD B, (IY+3)
        CALL DRAW_NARROW_STR

        POP IY
        POP IX
        RET

MUL21:
        LD H, 0
        LD L, A
        LD D, H
        LD E, L
        ADD HL, HL
        ADD HL, HL
        ADD HL, DE
        ADD HL, HL
        ADD HL, HL
        ADD HL, DE
        RET

; Helper: HL = &FLOOR_GRAPH[A * 8] (preserves DE)
GET_ROOM_PTR:
        PUSH DE
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, FLOOR_GRAPH
        ADD HL, DE
        POP DE
        RET

; Helper: Z=0 (NZ) if room A (0..31) has visited bit set, Z=1 otherwise (preserves BC, DE, IX)
CHK_ROOM_VISITED:
        CP 32
        JR NC, .CRV_NO
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        AND 0x01
        RET
.CRV_NO:
        XOR A
        RET

; Draw 1px white divider inside 5x5 hollow minimap room (A = split_mode 1..4)
MM_APPLY_SPLIT_LINE:
        CP 1
        JR Z, .MSL_D1
        CP 2
        JR Z, .MSL_D2
        CP 3
        JR Z, .MSL_H
        ; Mode 4 (|): col bit4 (0x10) on rows 2..4
        LD A, (TILE_SCRATCH+2)
        OR 0x10
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        OR 0x10
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        OR 0x10
        LD (TILE_SCRATCH+4), A
        RET
.MSL_H: ; Mode 3 (-): row 3 = 0x7C
        LD A, (TILE_SCRATCH+3)
        OR 0x7C
        LD (TILE_SCRATCH+3), A
        RET
.MSL_D1: ; Mode 1 (/): (2,bit3=0x08), (3,bit4=0x10), (4,bit5=0x20)
        LD A, (TILE_SCRATCH+2)
        OR 0x08
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        OR 0x10
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        OR 0x20
        LD (TILE_SCRATCH+4), A
        RET
.MSL_D2: ; Mode 2 (\): (2,bit5=0x20), (3,bit4=0x10), (4,bit3=0x08)
        LD A, (TILE_SCRATCH+2)
        OR 0x20
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        OR 0x10
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        OR 0x08
        LD (TILE_SCRATCH+4), A
        RET

; Carve 1px dark divider inside 5x5 solid current minimap room (A = split_mode 1..4)
MM_APPLY_SPLIT_INV:
        CP 1
        JR Z, .MSI_D1
        CP 2
        JR Z, .MSI_D2
        CP 3
        JR Z, .MSI_H
        LD A, (TILE_SCRATCH+2)
        AND 0xEF
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0xEF
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0xEF
        LD (TILE_SCRATCH+4), A
        RET
.MSI_H:
        LD A, (TILE_SCRATCH+3)
        AND 0xC7
        LD (TILE_SCRATCH+3), A
        RET
.MSI_D1:
        LD A, (TILE_SCRATCH+2)
        AND 0xF7
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0xEF
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0xDF
        LD (TILE_SCRATCH+4), A
        RET
.MSI_D2:
        LD A, (TILE_SCRATCH+2)
        AND 0xDF
        LD (TILE_SCRATCH+2), A
        LD A, (TILE_SCRATCH+3)
        AND 0xEF
        LD (TILE_SCRATCH+3), A
        LD A, (TILE_SCRATCH+4)
        AND 0xF7
        LD (TILE_SCRATCH+4), A
        RET
