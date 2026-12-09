; ============================================================================
; NOVA: DEEP CAVE (PoC) - VDP, 4x6 Narrow Font, Deckbuilder HUD, Intent Bar,
;                         V-Detail Inspector, Menus, LOS Renderer & Popups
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

UPLOAD_TILE_COLORS:
        LD HL, ASSETS_TILE_COLORS
.UTC_LP:
        LD A, (HL)
        CP 0xFF
        RET Z
        INC HL
        PUSH HL
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD (TEMP_DE), HL
        LD DE, VRAM_CT0
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT1
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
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

; Biome index (0..3): B1-3F=0, B4-6F=1, B7-9F=2, B10F=3
GET_BIOME_IDX:
        LD A, (P_FLOOR)
        CP 3
        JR C, .GB0
        CP 6
        JR C, .GB1
        CP 9
        JR C, .GB2
        LD A, 3
        RET
.GB0:
        XOR A
        RET
.GB1:
        LD A, 1
        RET
.GB2:
        LD A, 2
        RET

UPLOAD_BIOME_WALLS:
        CALL GET_BIOME_IDX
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
        POP HL

        ; Upload dim walls (Color #14 Gray) into DIM_WALL_TBL
        LD B, 16
        LD C, 0
.UBW_DIM:
        PUSH BC
        PUSH HL
        LD E, C
        LD D, 0
        LD IX, DIM_WALL_TBL
        ADD IX, DE
        LD A, (IX+0)
        LD (TEMP_A), A
        LD A, C
        CP 15
        LD A, (TEMP_A)
        JR NZ, .UBW_B0
        LD A, 0xE3
.UBW_B0:
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        PUSH HL
        EX DE, HL
        POP BC
        POP HL
        PUSH HL
        PUSH BC
        LD BC, 8
        CALL BIOS_LDIRVM
        POP HL
        LD DE, VRAM_CT0
        ADD HL, DE
        LD BC, 8
        LD A, 0xE1
        CALL BIOS_FILVRM

        LD A, (TEMP_A)
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD (TEMP_DE), HL
        LD DE, VRAM_PGT1
        ADD HL, DE
        EX DE, HL
        POP HL
        PUSH HL
        LD BC, 8
        CALL BIOS_LDIRVM
        LD HL, (TEMP_DE)
        LD DE, VRAM_CT1
        ADD HL, DE
        LD BC, 8
        LD A, 0xE1
        CALL BIOS_FILVRM

        LD HL, (TEMP_DE)
        LD DE, VRAM_PGT2
        ADD HL, DE
        EX DE, HL
        POP HL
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
        ADD HL, DE
        POP BC
        INC C
        DEC B
        JP NZ, .UBW_DIM

        ; Apply biome-specific SCREEN 2 colors to lit walls (0x80..0x8F)
        CALL GET_BIOME_IDX
        ADD A, A
        ADD A, A
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, BIOME_WALL_CT
        ADD HL, DE
        LD (TEMP_HL), HL
        LD B, 16
        LD C, 0x80
.UBW_CT:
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
        DJNZ .UBW_CT
        RET

GET_LIGHT_RADIUS:
        LD A, (P_TORCH)
        OR A
        JR Z, .GL0
        CP 11
        JR C, .GLL
        CP 21
        JR C, .GLM
        LD A, 6
        RET
.GLM:
        LD A, 5
        RET
.GLL:
        LD A, 3
        RET
.GL0:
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

; 8x8 ASCII print at VRAM_PNT addr DE (null-terminated HL)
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
        JR C, .O2
        SUB 10
        INC B
        JR .D10
.O2:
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
        JR NZ, .S100
        LD A, L
        CP 100
        JR C, .O100
.S100:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .D100
.O100:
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
        JR C, .F1000
        INC B
        JR .D1000
.F1000:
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
; 4x6 NARROW FONT BITMAP ENGINE (2 chars per 8x8 tile)
; ============================================================================
GET_GLYPH4_PTR:
        SUB 0x20
        JR NC, .G1
        XOR A
.G1:
        CP 64
        JR C, .G2
        XOR A
.G2:
        LD L, A
        LD H, 0
        ADD HL, HL
        LD D, H
        LD E, L
        ADD HL, HL
        ADD HL, DE
        LD DE, ASSETS_FONT4X6
        ADD HL, DE
        RET

COMPOSE_PAIR_TO_VRAM:
        PUSH IX
        PUSH DE
        LD A, B
        CALL GET_GLYPH4_PTR
        LD (TEMP_HL), HL
        LD A, C
        CALL GET_GLYPH4_PTR
        EX DE, HL
        LD HL, (TEMP_HL)
        LD IX, TILE_SCRATCH
        LD (IX+0), 0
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
        LD A, (LOG_ROW_FLAG)
        OR A
        LD A, 0x00
        JR Z, .CP_S7
        LD A, 0xFF
.CP_S7:
        LD (TILE_SCRATCH + 7), A
        POP DE
        PUSH DE
        LD HL, TILE_SCRATCH
        LD BC, 8
        CALL BIOS_LDIRVM
        POP DE
        POP IX
        RET

DRAW_NARROW_STR:
        XOR A
        LD (LOG_ROW_FLAG), A
.DNS_LP:
        PUSH BC
        LD A, (HL)
        OR A
        JR Z, .DNS_PB
        LD B, A
        INC HL
        LD A, (HL)
        OR A
        JR Z, .DNS_PR
        LD C, A
        INC HL
        JR .DNS_EM
.DNS_PR:
        LD C, ' '
        JR .DNS_EM
.DNS_PB:
        LD B, ' '
        LD C, ' '
.DNS_EM:
        PUSH HL
        CALL COMPOSE_PAIR_TO_VRAM
        POP HL
        PUSH HL
        LD HL, 8
        ADD HL, DE
        EX DE, HL
        POP HL
        POP BC
        DJNZ .DNS_LP
        RET

; 40-Pixel Smooth 1-Bit Bar Graph (A=cur, TEMP_A=max, DE=VRAM PGT start)
DRAW_BAR40:
        OR A
        JR Z, .BZ
        LD L, A
        LD H, 0
        ADD HL, HL
        PUSH HL
        ADD HL, HL
        PUSH HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        POP BC
        ADD HL, BC
        POP BC
        ADD HL, BC
        LD A, (TEMP_A)
        OR A
        JR Z, .BZ
        LD B, 0
        LD C, A
.BD_LP:
        LD A, H
        OR A
        JR NZ, .BD_S
        LD A, L
        CP C
        JR C, .BD_D
.BD_S:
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
.BD_D:
        LD A, B
        JR .BDR
.BZ:
        XOR A
.BDR:
        LD B, A
        LD A, 38
        SUB B
        LD (TEMP_B), A
        LD C, 0
.BT_LP:
        PUSH BC
        PUSH DE
        LD A, C
        CP 0
        JR Z, .BT0
        CP 4
        JR Z, .BT4
        LD B, 8
        CALL GEN_BAR_BYTE
        LD (TEMP_C), A
        LD A, 0xFF
        LD (TEMP_D), A
        JR .BTW
.BT0:
        LD B, 7
        CALL GEN_BAR_BYTE
        SRL A
        OR 0x80
        LD (TEMP_C), A
        LD A, 0x7F
        LD (TEMP_D), A
        JR .BTW
.BT4:
        LD B, 7
        CALL GEN_BAR_BYTE
        AND 0xFE
        OR 0x01
        LD (TEMP_C), A
        LD A, 0xFE
        LD (TEMP_D), A
.BTW:
        LD HL, TILE_SCRATCH
        LD (HL), 0
        INC HL
        LD A, (TEMP_D)
        LD (HL), A
        INC HL
        LD A, (TEMP_C)
        LD (HL), A
        INC HL
        LD (HL), A
        INC HL
        LD (HL), A
        INC HL
        LD (HL), A
        INC HL
        LD A, (TEMP_D)
        LD (HL), A
        INC HL
        LD (HL), 0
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

GEN_BAR_BYTE:
        XOR A
        LD D, 0x80
.GB_LP:
        LD E, A
        LD A, (TEMP_B)
        OR A
        JR Z, .GB_F
        DEC A
        LD (TEMP_B), A
        LD A, E
        JR .GB_N
.GB_F:
        LD A, E
        OR D
.GB_N:
        SRL D
        DJNZ .GB_LP
        RET

BUF_DEC2:
        LD B, 0
.BD2_L:
        CP 10
        JR C, .BD2_W
        SUB 10
        INC B
        JR .BD2_L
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

; Copy null-terminated string HL -> DE (returns DE pointing to NUL)
STR_CPY_DE:
        LD A, (HL)
        OR A
        JR Z, .SCD_END
        LD (DE), A
        INC HL
        INC DE
        JR STR_CPY_DE
.SCD_END:
        XOR A
        LD (DE), A
        RET

; ============================================================================
; Title, Menus, Game Over & Victory Screens (8x8 ASCII)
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
        LD DE, VRAM_PNT + 5*32 + 8
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_1
        LD DE, VRAM_PNT + 8*32 + 3
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_2
        LD DE, VRAM_PNT + 10*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_3
        LD DE, VRAM_PNT + 14*32 + 2
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_4
        LD DE, VRAM_PNT + 16*32 + 2
        CALL VRAM_PRINT_STR
        LD HL, STR_TITLE_5
        LD DE, VRAM_PNT + 19*32 + 3
        CALL VRAM_PRINT_STR
        RET

DRAW_REWARD_MENU:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES

        LD HL, STR_RWD_HDR
        LD DE, VRAM_PNT + 2*32 + 2
        CALL VRAM_PRINT_STR

        ; Print 3 reward card options (Rows 5, 9, 13)
        LD C, 0
.DRM_LP:
        PUSH BC
        ; Row = 5 + C*4
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, 5
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PNT + 2
        ADD HL, DE
        EX DE, HL ; DE = VRAM row start + col 2

        ; Cursor '>' if C == MENU_CUR
        LD A, (MENU_CUR)
        CP C
        LD A, ' '
        JR NZ, .DRM_NC
        LD A, '>'
.DRM_NC:
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        INC DE

        ; Lookup card_id = REWARD_CARDS[C]
        LD L, C
        LD H, 0
        LD BC, REWARD_CARDS
        ADD HL, BC
        LD A, (HL)
        LD (TEMP_A), A ; card_id

        ; Print "[MP] NAME"
        PUSH DE
        CALL GET_CARD_STATS ; B = mp
        POP DE
        LD A, '['
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        LD A, B
        ADD A, '0'
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        LD A, ']'
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        INC DE

        ; Print Card Name
        LD A, (TEMP_A)
        CALL GET_CARD_NAME_PTR
        PUSH DE
        CALL VRAM_PRINT_STR
        POP DE

        ; Print Card Desc on next row (+32 - 4)
        LD HL, 32
        ADD HL, DE
        EX DE, HL
        LD A, (TEMP_A)
        CALL GET_CARD_DESC_BASE_PTR
        CALL VRAM_PRINT_STR

        POP BC
        INC C
        LD A, C
        CP 3
        JR C, .DRM_LP

        ; Option 3: SKIP (+10 SHARDS) at Row 17
        LD DE, VRAM_PNT + 17*32 + 2
        LD A, (MENU_CUR)
        CP 3
        LD A, ' '
        JR NZ, .DRM_NS
        LD A, '>'
.DRM_NS:
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        INC DE
        LD HL, STR_RWD_SKIP
        CALL VRAM_PRINT_STR

        LD HL, STR_RWD_HLP
        LD DE, VRAM_PNT + 21*32 + 4
        CALL VRAM_PRINT_STR
        RET

DRAW_ALTAR_MENU:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES

        LD HL, STR_ALT_HDR
        LD DE, VRAM_PNT + 2*32 + 9
        CALL VRAM_PRINT_STR

        ; Show current SHARDS at Row 4
        LD HL, STR_ALT_SHD
        LD DE, VRAM_PNT + 4*32 + 9
        CALL VRAM_PRINT_STR
        LD HL, (P_SHARDS)
        LD DE, VRAM_PNT + 4*32 + 17
        CALL VRAM_PRINT_DEC3

        LD A, (ALTAR_SUB)
        OR A
        JR NZ, .DAM_PICK

        ; Main Altar Options (0=PURGE, 1=UPGRADE, 2=LEAVE)
        LD HL, STR_ALT_OPT0
        LD DE, VRAM_PNT + 8*32 + 5
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_OPT1
        LD DE, VRAM_PNT + 10*32 + 5
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_OPT2
        LD DE, VRAM_PNT + 12*32 + 5
        CALL VRAM_PRINT_STR

        ; Draw cursor
        LD A, (MENU_CUR)
        ADD A, A
        ADD A, 8
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PNT + 3
        ADD HL, DE
        LD A, '>'
        CALL BIOS_WRTVRM
        RET

.DAM_PICK:
        ; Card Picker Header at Row 6
        CP 1
        LD HL, STR_ALT_PICK_P
        JR Z, .DAMP_H
        LD HL, STR_ALT_PICK_U
.DAMP_H:
        LD DE, VRAM_PNT + 6*32 + 2
        CALL VRAM_PRINT_STR

        ; List up to 6 deck cards starting at ALTAR_SCROLL (Rows 8, 10, 12, 14, 16, 18)
        LD C, 0
.DAMP_LP:
        LD A, (ALTAR_SCROLL)
        ADD A, C
        LD B, A ; deck_idx
        LD A, (DECK_COUNT)
        CP B
        JR Z, .DAMP_DN
        JR C, .DAMP_DN

        PUSH BC
        ; Row = 8 + C*2
        LD A, C
        ADD A, A
        ADD A, 8
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PNT + 2
        ADD HL, DE
        EX DE, HL

        ; Cursor '>' if B == MENU_CUR
        LD A, (MENU_CUR)
        CP B
        LD A, ' '
        JR NZ, .DAMP_NC
        LD A, '>'
.DAMP_NC:
        PUSH DE
        EX DE, HL
        CALL BIOS_WRTVRM
        POP DE
        INC DE
        INC DE

        ; Load card_byte = DECK_MASTER[B]
        LD L, B
        LD H, 0
        LD BC, DECK_MASTER
        ADD HL, BC
        LD A, (HL)
        LD (TEMP_A), A ; card_byte

        ; Print Name
        CALL GET_CARD_NAME_PTR
        CALL VRAM_PRINT_STR
        ; Print '+' if upgraded
        LD A, (TEMP_A)
        BIT 6, A
        JR Z, .DAMP_NX
        LD A, '+'
        EX DE, HL
        CALL BIOS_WRTVRM
.DAMP_NX:
        POP BC
        INC C
        LD A, C
        CP 6
        JR C, .DAMP_LP
.DAMP_DN:
        RET

STR_ALT_SHD:    DB "SHARDS: ", 0

DRAW_BOSS_CLEAR_MENU:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES

        LD HL, STR_BC_HDR
        LD DE, VRAM_PNT + 4*32 + 3
        CALL VRAM_PRINT_STR
        LD HL, STR_BC_SUB
        LD DE, VRAM_PNT + 7*32 + 7
        CALL VRAM_PRINT_STR

        LD HL, STR_BC_OPT0
        LD DE, VRAM_PNT + 10*32 + 3
        CALL VRAM_PRINT_STR
        LD HL, STR_BC_DESC0
        LD DE, VRAM_PNT + 11*32 + 4
        CALL VRAM_PRINT_STR

        LD HL, STR_BC_OPT1
        LD DE, VRAM_PNT + 14*32 + 3
        CALL VRAM_PRINT_STR
        LD HL, STR_BC_DESC1
        LD DE, VRAM_PNT + 15*32 + 4
        CALL VRAM_PRINT_STR

        LD A, (MENU_CUR)
        OR A
        JR Z, .DBC0
        LD HL, VRAM_PNT + 14*32 + 1
        JR .DBCW
.DBC0:
        LD HL, VRAM_PNT + 10*32 + 1
.DBCW:
        LD A, '>'
        CALL BIOS_WRTVRM
        RET

DRAW_GAMEOVER:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES
        LD HL, STR_GAMEOVER
        LD DE, VRAM_PNT + 6*32 + 3
        CALL VRAM_PRINT_STR
        CALL DRAW_RUN_SUMMARY
        RET

DRAW_VICTORY:
        CALL UPLOAD_ALL_COMMON_TILES
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES
        LD A, (BOSS_OUTCOME)
        OR A
        LD HL, STR_VIC_RET
        JR Z, .DV_PR
        LD HL, STR_VIC_DEEP
.DV_PR:
        LD DE, VRAM_PNT + 6*32 + 3
        CALL VRAM_PRINT_STR
        CALL DRAW_RUN_SUMMARY
        RET

DRAW_RUN_SUMMARY:
        LD HL, STR_SUM_FLR
        LD DE, VRAM_PNT + 10*32 + 6
        CALL VRAM_PRINT_STR
        LD A, (P_FLOOR)
        INC A
        LD DE, VRAM_PNT + 10*32 + 22
        CALL VRAM_PRINT_DEC2
        LD HL, VRAM_PNT + 10*32 + 24
        LD A, 'F'
        CALL BIOS_WRTVRM

        LD HL, STR_SUM_TRN
        LD DE, VRAM_PNT + 12*32 + 6
        CALL VRAM_PRINT_STR
        LD HL, (P_TURNS)
        LD DE, VRAM_PNT + 12*32 + 21
        CALL VRAM_PRINT_DEC4

        LD HL, STR_SUM_KIL
        LD DE, VRAM_PNT + 14*32 + 6
        CALL VRAM_PRINT_STR
        LD HL, (P_KILLS)
        LD DE, VRAM_PNT + 14*32 + 21
        CALL VRAM_PRINT_DEC3

        LD HL, STR_SUM_CRD
        LD DE, VRAM_PNT + 16*32 + 6
        CALL VRAM_PRINT_STR
        LD HL, (P_CARDS_TOTAL)
        LD DE, VRAM_PNT + 16*32 + 21
        CALL VRAM_PRINT_DEC4

        LD HL, STR_PRESS_RET
        LD DE, VRAM_PNT + 20*32 + 3
        CALL VRAM_PRINT_STR
        RET

; ============================================================================
; HUD Frame & Live Deckbuilder HUD Updater
; ============================================================================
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
        ; Vertical divider col 21
        LD B, 19
        LD HL, VRAM_PNT + 21
.VLP:
        PUSH BC
        PUSH HL
        LD A, T_VDIV
        CALL BIOS_WRTVRM
        POP HL
        LD DE, 32
        ADD HL, DE
        POP BC
        DJNZ .VLP

        ; Row 0: Floor Name (0xD0..0xD9)
        LD HL, VRAM_PNT + 22
        LD A, 0xD0
        LD B, 10
        CALL PNT_FILL_SEQ

        ; Rows 1..6: Ornamental Status Box (Deck/Pile Info)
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
.MBX:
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
        DJNZ .MBX

        ; Box interior dynamic tiles (Bank 0: 0x60..0x7F)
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

        ; Row 7: HP
        LD HL, VRAM_PNT + 7*32 + 22
        LD A, T_ICO_HP
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 7*32 + 23
        LD A, 0xDA
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 8: MP
        LD HL, VRAM_PNT + 8*32 + 22
        LD A, T_ICO_MP
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 8*32 + 23
        LD A, 0xD0
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 9: TORCH
        LD HL, VRAM_PNT + 9*32 + 22
        LD A, T_ICO_LT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 9*32 + 23
        LD A, 0xD9
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 11: SHARDS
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

        ; Row 13: ATK & DEF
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

        ; Row 14: Weapon
        LD HL, VRAM_PNT + 14*32 + 22
        LD A, T_ICO_WPN
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 14*32 + 23
        LD A, 0xF3
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 15: Relic
        LD HL, VRAM_PNT + 15*32 + 22
        LD A, T_ICO_RLC
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 15*32 + 23
        LD A, 0x60
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Rows 16..18: Hand Slots [Z], [X], [C]
        LD HL, VRAM_PNT + 16*32 + 22
        LD A, T_ICO_SPL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 16*32 + 23
        LD A, 0x60
        LD B, 9
        CALL PNT_FILL_SEQ

        LD HL, VRAM_PNT + 17*32 + 22
        LD A, T_ICO_POT
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 17*32 + 23
        LD A, 0x6A
        LD B, 9
        CALL PNT_FILL_SEQ

        LD HL, VRAM_PNT + 18*32 + 22
        LD A, T_ICO_OIL
        CALL BIOS_WRTVRM
        LD HL, VRAM_PNT + 18*32 + 23
        LD A, 0x73
        LD B, 9
        CALL PNT_FILL_SEQ

        ; Row 19: Bottom box top frame + Turn counter (0x7C..0x7F)
        LD HL, VRAM_PNT + 19*32
        LD BC, 32
        LD A, T_HDIV
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 19*32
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

        ; Rows 20..23: Enclosed 4-Line 56-Char Box (Row 20=Intent, 21..23=Log)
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

UPDATE_HUD:
        ; 1. Floor Name (Row 0): "B01F RUINED CRYPT"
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
        EX DE, HL
        CALL GET_BIOME_IDX
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, BIOME_NAMES
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        CALL STR_CPY_DE
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0xD0 * 8)
        LD B, 10
        CALL DRAW_NARROW_STR

        ; 2. Top-Right Box: Deck & Pile Status Card
        ; Row 2 (0x60..0x67): "DEPTH  B01 / B10"
        LD HL, LOG_FMT_BUF
        LD DE, STR_BX_DPT
        EX DE, HL
        CALL STR_CPY_DE
        EX DE, HL
        LD A, (P_FLOOR)
        INC A
        CALL BUF_DEC2
        LD (HL), '/'
        INC HL
        LD (HL), 'B'
        INC HL
        LD (HL), '1'
        INC HL
        LD (HL), '0'
        INC HL
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x60 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 3 (0x68..0x6F): "DK:05  DS:00    "
        LD HL, LOG_FMT_BUF
        LD (HL), 'D'
        INC HL
        LD (HL), 'K'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (DRAW_COUNT)
        CALL BUF_DEC2
        LD (HL), ' '
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 'D'
        INC HL
        LD (HL), 'S'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (DISCARD_COUNT)
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x68 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 4 (0x70..0x77): "DECK:08 PLAY:00 "
        LD HL, LOG_FMT_BUF
        LD (HL), 'D'
        INC HL
        LD (HL), 'E'
        INC HL
        LD (HL), 'C'
        INC HL
        LD (HL), 'K'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (DECK_COUNT)
        CALL BUF_DEC2
        LD (HL), ' '
        INC HL
        LD (HL), 'P'
        INC HL
        LD (HL), 'L'
        INC HL
        LD (HL), 'Y'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (P_CARDS_TURN)
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT0 + (0x70 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; Row 5 (0x78..0x7F): "SPC:END   V:INFO"
        LD HL, STR_BX_HLP
        LD DE, VRAM_PGT0 + (0x78 * 8)
        LD B, 8
        CALL DRAW_NARROW_STR

        ; 3. HP / MP / TORCH Bars
        LD A, (P_MAX_HP)
        LD (TEMP_A), A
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

        LD A, (P_MAX_MP)
        LD (TEMP_A), A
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

        LD A, (P_MAX_TORCH)
        LD (TEMP_A), A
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

        ; 4. SHARDS
        LD HL, (P_SHARDS)
        CALL FMT_DEC3_STR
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

        ; 5. ATK & DEF
        LD A, (P_ATK)
        LD HL, STR_SCRATCH
        LD (HL), ' '
        INC HL
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xED * 8)
        LD B, 3
        CALL DRAW_NARROW_STR

        LD A, (P_DEF)
        LD HL, STR_SCRATCH
        LD (HL), ' '
        INC HL
        CALL BUF_DEC2
        LD (HL), 0
        LD HL, STR_SCRATCH
        LD DE, VRAM_PGT1 + (0xF0 * 8)
        LD B, 3
        CALL DRAW_NARROW_STR

        ; 6. Weapon (OAK STAFF)
        LD HL, STR_WPN_OAK
        LD DE, VRAM_PGT1 + (0xF3 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 7. Relic Summary (first owned relic + "+N" if multiple)
        CALL FMT_RELIC_HUD
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT1 + (0x60 * 8)
        LD B, 9
        CALL DRAW_NARROW_STR

        ; 8. Hand Slots [Z] (0x60..0x68), [X] (0x6A..0x72), [C] (0x73..0x7B) in Bank 2
        LD A, 0
        LD B, 'Z'
        LD DE, VRAM_PGT2 + (0x60 * 8)
        CALL DRAW_HAND_SLOT_HUD

        LD A, 1
        LD B, 'X'
        LD DE, VRAM_PGT2 + (0x6A * 8)
        CALL DRAW_HAND_SLOT_HUD

        LD A, 2
        LD B, 'C'
        LD DE, VRAM_PGT2 + (0x73 * 8)
        CALL DRAW_HAND_SLOT_HUD

        ; 9. Turn Counter (Row 19: 0x7C..0x7F)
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

STR_BX_DPT:     DB "DEPTH  B", 0
STR_BX_HLP:     DB "SPC:END   V:INFO", 0

; Format 18-char hand slot A (0..2), key char B ('Z'/'X'/'C'), to VRAM PGT DE
; Also sets Bank 2 Color Table: 0xF1 (White) if playable, 0xE1 (Gray) if empty or MP < cost!
DRAW_HAND_SLOT_HUD:
        PUSH DE
        ; Fill LOG_FMT_BUF[0..17] with spaces
        LD HL, LOG_FMT_BUF
        LD C, 18
.DHS_SP:
        LD (HL), ' '
        INC HL
        DEC C
        JR NZ, .DHS_SP
        LD (HL), 0

        ; Write " [K]"
        LD HL, LOG_FMT_BUF + 1
        LD (HL), '['
        INC HL
        LD (HL), B
        INC HL
        LD (HL), ']'

        ; Lookup HAND_SLOTS[A]
        LD E, A
        LD D, 0
        LD HL, HAND_SLOTS
        ADD HL, DE
        LD A, (HL)
        CP CARD_EMPTY
        JR NZ, .DHS_HAS
        ; Empty slot -> " ---" + Gray color (0xE1)
        LD HL, LOG_FMT_BUF + 5
        LD (HL), '-'
        INC HL
        LD (HL), '-'
        INC HL
        LD (HL), '-'
        LD A, 0xE1
        LD (TEMP_C), A
        JR .DHS_DRAW

.DHS_HAS:
        ; card_byte = DECK_MASTER[A]
        LD E, A
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A ; card_byte

        ; Copy card name at LOG_FMT_BUF + 4
        CALL GET_CARD_NAME_PTR
        LD DE, LOG_FMT_BUF + 4
.DHS_CP:
        LD A, (HL)
        OR A
        JR Z, .DHS_UPG
        LD (DE), A
        INC HL
        INC DE
        JR .DHS_CP
.DHS_UPG:
        LD A, (TEMP_A)
        BIT 6, A
        JR Z, .DHS_MP
        LD A, '+'
        LD (DE), A
.DHS_MP:
        LD A, (TEMP_A)
        CALL GET_CARD_STATS ; B = mp cost
        LD A, B
        ADD A, '0'
        LD (LOG_FMT_BUF + 17), A
        ; Check if P_MP >= cost -> 0xF1 White, else 0xE1 Gray
        LD A, (P_MP)
        CP B
        LD A, 0xF1
        JR NC, .DHS_COL
        LD A, 0xE1
.DHS_COL:
        LD (TEMP_C), A

.DHS_DRAW:
        POP DE
        PUSH DE ; save VRAM_PGT2 dest for CT2 update
        LD HL, LOG_FMT_BUF
        LD B, 9
        CALL DRAW_NARROW_STR
        ; Update Bank 2 Color Table (VRAM_CT2 = VRAM_PGT2 + 0x2000) for 9 tiles (72B)
        POP HL
        LD DE, 0x2000
        ADD HL, DE
        LD BC, 72
        LD A, (TEMP_C)
        CALL BIOS_FILVRM
        RET

; Format Relic HUD string into LOG_FMT_BUF
FMT_RELIC_HUD:
        LD A, (P_RELICS)
        OR A
        JR NZ, .FRH_HAS
        LD HL, STR_NO_RELIC
        LD DE, LOG_FMT_BUF
        CALL STR_CPY_DE
        RET
.FRH_HAS:
        ; Count bits & find first owned relic index
        LD B, 0 ; count
        LD C, 0xFF ; first idx
        LD D, 0 ; idx 0..3
.FRH_LP:
        RRCA
        JR NC, .FRH_NB
        INC B
        LD E, A
        LD A, C
        CP 0xFF
        JR NZ, .FRH_R
        LD C, D
.FRH_R:
        LD A, E
.FRH_NB:
        INC D
        LD E, A
        LD A, D
        CP 4
        LD A, E
        JR C, .FRH_LP

        PUSH BC ; B=count, C=first idx
        LD HL, LOG_FMT_BUF
        LD (HL), ' '
        INC HL
        EX DE, HL
        LD A, C
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, RELIC_NAME_PTRS
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        CALL STR_CPY_DE
        POP BC
        LD A, B
        CP 2
        RET C
        ; Append " +N"
        DEC A
        EX DE, HL
        LD (HL), ' '
        INC HL
        LD (HL), '+'
        INC HL
        ADD A, '0'
        LD (HL), A
        INC HL
        LD (HL), 0
        RET

; Helper: card_byte A -> HL = card name pointer
GET_CARD_NAME_PTR:
        AND 0x3F
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, CARD_NAME_PTRS
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        RET

GET_CARD_DESC_BASE_PTR:
        AND 0x3F
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, CARD_DESC_BASE
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        RET

GET_CARD_DESC_PTR:
        BIT 6, A
        JR Z, GET_CARD_DESC_BASE_PTR
        AND 0x3F
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, CARD_DESC_UPG
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        RET

; ============================================================================
; Bottom 4-Line Box: Row 20 Fixed Enemy Intent Bar + Rows 21..23 Scroll Log
;                    AND V-Key 4-Line Card/Relic Detail Inspector!
; ============================================================================
UPDATE_INTENT_BAR:
        LD A, (DETAIL_MODE)
        OR A
        RET NZ ; don't overwrite V-detail view

        ; Clear INTENT_BUF (56 spaces)
        LD HL, INTENT_BUF
        LD DE, INTENT_BUF + 1
        LD BC, LOG_LINE_LEN - 1
        LD (HL), ' '
        LDIR

        CALL FIND_VIS_ENEMY
        JR C, .UIB_HAS
        ; No visible enemy
        LD HL, STR_INTENT_NONE
        LD DE, INTENT_BUF
.UIB_CP0:
        LD A, (HL)
        OR A
        JP Z, .UIB_REND
        LD (DE), A
        INC HL
        INC DE
        JR .UIB_CP0

.UIB_HAS:
        ; Format: "<ENEMY> HP:XX/YY [NEXT: ATK ZZ]" (or DEF +ZZ / CHARGE!)
        LD DE, INTENT_BUF
        ; Enemy name
        LD A, (IX+1)
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, ENEMY_NAME_PTRS
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        CALL STR_CPY_DE

        ; " HP:"
        EX DE, HL
        LD (HL), ' '
        INC HL
        LD (HL), 'H'
        INC HL
        LD (HL), 'P'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (IX+4)
        CALL BUF_DEC2
        LD (HL), '/'
        INC HL
        LD A, (IX+5)
        CALL BUF_DEC2

        ; If enemy has cur_def > 0, append " DF:XX"
        LD A, (IX+7)
        OR A
        JR Z, .UIB_NXT
        LD (HL), ' '
        INC HL
        LD (HL), 'D'
        INC HL
        LD (HL), 'F'
        INC HL
        LD (HL), ':'
        INC HL
        LD A, (IX+7)
        CALL BUF_DEC2

.UIB_NXT:
        ; Append " [NEXT: "
        EX DE, HL
        LD HL, STR_INT_PFX
        CALL STR_CPY_DE
        EX DE, HL

        LD A, (IX+8) ; next_act
        CP ACT_DEF
        JR Z, .UIB_DEF
        CP ACT_CHARGE
        JR Z, .UIB_CHG
        ; ATK or HEAVY
        LD (HL), 'A'
        INC HL
        LD (HL), 'T'
        INC HL
        LD (HL), 'K'
        INC HL
        LD (HL), ' '
        INC HL
        LD A, (IX+9)
        CALL BUF_DEC2
        LD (HL), ']'
        JR .UIB_REND

.UIB_DEF:
        LD (HL), 'D'
        INC HL
        LD (HL), 'E'
        INC HL
        LD (HL), 'F'
        INC HL
        LD (HL), '+'
        INC HL
        LD A, (IX+9)
        CALL BUF_DEC2
        LD (HL), ']'
        JR .UIB_REND

.UIB_CHG:
        EX DE, HL
        LD HL, STR_INT_CHG
        CALL STR_CPY_DE

.UIB_REND:
        XOR A
        LD (LOG_ROW_FLAG), A
        LD HL, INTENT_BUF
        LD DE, VRAM_PGT2 + (0x20 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        RET

STR_INT_PFX:    DB " [NEXT: ", 0
STR_INT_CHG:    DB "CHARGE -> ATK 18!]", 0

; V-Key Detail Inspector: renders [Z], [X], [C] with middle-6-line inverted card badges!
RENDER_DETAIL_VIEW:
        ; Line 0 (Row 20 -> 0x20..0x3B): [Z]
        LD A, 0
        LD B, 'Z'
        CALL FMT_DETAIL_CARD_LINE
        PUSH AF ; save Carry (1=invert 8-tile badge, 0=empty gray)
        XOR A
        LD (LOG_ROW_FLAG), A
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0x20 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        POP AF
        LD HL, VRAM_CT2 + (0x20 * 8)
        CALL APPLY_DETAIL_BADGE_CT

        ; Line 1 (Row 21 -> 0x3C..0x57): [X]
        LD A, 1
        LD B, 'X'
        CALL FMT_DETAIL_CARD_LINE
        PUSH AF
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0x3C * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        POP AF
        LD HL, VRAM_CT2 + (0x3C * 8)
        CALL APPLY_DETAIL_BADGE_CT

        ; Line 2 (Row 22 -> 0xD0..0xEB): [C]
        LD A, 2
        LD B, 'C'
        CALL FMT_DETAIL_CARD_LINE
        PUSH AF
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0xD0 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        POP AF
        LD HL, VRAM_CT2 + (0xD0 * 8)
        CALL APPLY_DETAIL_BADGE_CT

        ; Line 3 (Row 23 -> 0x58..0x5F, 0xEC..0xFF): Relics list!
        CALL FMT_DETAIL_RELIC_LINE
        LD A, 1
        LD (LOG_ROW_FLAG), A
        LD HL, LOG_FMT_BUF
        LD DE, VRAM_PGT2 + (0x58 * 8)
        LD B, 8
        CALL LOG_RENDER_BUF_LINE
        LD HL, LOG_FMT_BUF + 16
        LD DE, VRAM_PGT2 + (0xEC * 8)
        LD B, 20
        CALL LOG_RENDER_BUF_LINE
        RET

; Middle-6-scanline inverted badge color table (top/bottom 1px black for crisp row separation!)
BADGE_INV_CT:
        DB 0xF1, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0xF1

; Apply 8-tile badge Color Table at VRAM_CT2 addr HL (Carry=1 -> Inverted Badge, Carry=0 -> Gray)
APPLY_DETAIL_BADGE_CT:
        JR C, .ADB_INV
        LD BC, 64
        LD A, 0xE1
        CALL BIOS_FILVRM
        RET
.ADB_INV:
        EX DE, HL ; DE = VRAM_CT2 dest
        LD B, 8
.ADB_LP:
        PUSH BC
        PUSH DE
        LD HL, BADGE_INV_CT
        LD BC, 8
        CALL BIOS_LDIRVM
        POP HL
        LD DE, 8
        ADD HL, DE
        EX DE, HL
        POP BC
        DJNZ .ADB_LP
        RET

; Restore normal White-on-Black (0xF1) Color Table for bottom log Rows 20..22
RESTORE_LOG_CT:
        LD HL, VRAM_CT2 + (0x20 * 8)
        LD BC, 64
        LD A, 0xF1
        CALL BIOS_FILVRM
        LD HL, VRAM_CT2 + (0x3C * 8)
        LD BC, 64
        LD A, 0xF1
        CALL BIOS_FILVRM
        LD HL, VRAM_CT2 + (0xD0 * 8)
        LD BC, 64
        LD A, 0xF1
        CALL BIOS_FILVRM
        RET

; Format 56-char fixed-width detail line: [0..15]=16-char card badge, [17..55]=description
; Returns Carry=1 if card present, Carry=0 if empty slot
FMT_DETAIL_CARD_LINE:
        PUSH AF
        PUSH BC
        ; Fill LOG_FMT_BUF[0..55] with spaces
        LD HL, LOG_FMT_BUF
        LD DE, LOG_FMT_BUF + 1
        LD BC, 55
        LD (HL), ' '
        LDIR
        POP BC
        POP AF

        LD HL, LOG_FMT_BUF
        LD (HL), '['
        INC HL
        LD (HL), B
        INC HL
        LD (HL), ']'
        INC HL
        LD (HL), ' '

        LD L, A
        LD H, 0
        LD BC, HAND_SLOTS
        ADD HL, BC
        LD A, (HL)
        CP CARD_EMPTY
        JR NZ, .FDC_HAS
        LD HL, STR_DET_EMP
        LD DE, LOG_FMT_BUF + 4
.FDC_EC:
        LD A, (HL)
        OR A
        JR Z, .FDC_ER
        LD (DE), A
        INC HL
        INC DE
        JR .FDC_EC
.FDC_ER:
        OR A ; Carry=0 (empty)
        RET

.FDC_HAS:
        LD L, A
        LD H, 0
        LD BC, DECK_MASTER
        ADD HL, BC
        LD A, (HL)
        LD (TEMP_A), A
        CALL GET_CARD_NAME_PTR
        LD DE, LOG_FMT_BUF + 4
.FDC_NC:
        LD A, (HL)
        OR A
        JR Z, .FDC_UP
        LD (DE), A
        INC HL
        INC DE
        JR .FDC_NC
.FDC_UP:
        LD A, (TEMP_A)
        BIT 6, A
        JR Z, .FDC_DS
        LD A, '+'
        LD (DE), A
.FDC_DS:
        ; Description starts cleanly at col 17 (1 space after 16-char inverted badge!)
        LD A, (TEMP_A)
        CALL GET_CARD_DESC_PTR
        LD DE, LOG_FMT_BUF + 17
.FDC_DC:
        LD A, (HL)
        OR A
        JR Z, .FDC_OK
        LD (DE), A
        INC HL
        INC DE
        JR .FDC_DC
.FDC_OK:
        SCF ; Carry=1 (has card -> invert badge!)
        RET

FMT_DETAIL_RELIC_LINE:
        ; Pad LOG_FMT_BUF with 56 spaces first
        LD HL, LOG_FMT_BUF
        LD DE, LOG_FMT_BUF + 1
        LD BC, 55
        LD (HL), ' '
        LDIR
        LD DE, LOG_FMT_BUF
        LD HL, STR_DET_RLC
        CALL STR_CPY_DE
        LD A, (P_RELICS)
        OR A
        JR NZ, .FDR_LP
        LD HL, STR_DET_NONE
        CALL STR_CPY_DE
        RET
.FDR_LP:
        LD C, 0
.FDR_B:
        LD A, (P_RELICS)
        LD B, C
        INC B
.FDR_SH:
        RRCA
        DJNZ .FDR_SH
        JR NC, .FDR_NX
        PUSH BC
        LD A, C
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, RELIC_NAME_PTRS
        ADD HL, BC
        LD A, (HL)
        INC HL
        LD H, (HL)
        LD L, A
        CALL STR_CPY_DE
        LD A, ' '
        LD (DE), A
        INC DE
        POP BC
.FDR_NX:
        INC C
        LD A, C
        CP 4
        JR C, .FDR_B
        RET

STR_DET_EMP:    DB "(EMPTY SLOT)", 0
STR_DET_RLC:    DB "RELICS: ", 0
STR_DET_NONE:   DB "NONE (DEFEAT B4F/B8F ELITE)", 0

; ============================================================================
; 3-Line Scroll Message Log (Rows 21..23, instant & crisp)
; ============================================================================
LOG_CLEAR:
        LD HL, LOG_BUF
        LD DE, LOG_BUF + 1
        LD BC, (LOG_LINE_LEN * 3) - 1
        LD (HL), ' '
        LDIR
        CALL LOG_REDRAW_ALL
        RET

LOG_PUSH_FMT:
        PUSH IX
        LD DE, LOG_FMT_BUF
        LD B, 55
.LPF_L:
        LD A, (HL)
        OR A
        JR Z, .LPF_E
        INC HL
        CP '%'
        JR Z, .LPF_EN
        CP '#'
        JR Z, .LPF_NM
        LD (DE), A
        INC DE
        DJNZ .LPF_L
        JR .LPF_E
.LPF_EN:
        PUSH HL
        LD A, (FMT_ENEMY_ID)
        CP 5
        JR C, .LPF_EO
        XOR A
.LPF_EO:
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
.LPF_EC:
        LD A, (HL)
        OR A
        JR Z, .LPF_ED
        LD (DE), A
        INC HL
        INC DE
        DEC B
        JR Z, .LPF_EF
        JR .LPF_EC
.LPF_ED:
        POP HL
        JR .LPF_L
.LPF_EF:
        POP HL
        JR .LPF_E
.LPF_NM:
        PUSH HL
        LD A, (FMT_NUM)
        LD C, 0
.LPF_10:
        CP 10
        JR C, .LPF_1
        SUB 10
        INC C
        JR .LPF_10
.LPF_1:
        LD H, A
        LD A, C
        OR A
        JR Z, .LPF_O
        ADD A, '0'
        LD (DE), A
        INC DE
        DEC B
        JR Z, .LPF_NF
.LPF_O:
        LD A, H
        ADD A, '0'
        LD (DE), A
        INC DE
        DEC B
        JR Z, .LPF_NF
        POP HL
        JR .LPF_L
.LPF_NF:
        POP HL
.LPF_E:
        XOR A
        LD (DE), A
        POP IX
        LD HL, LOG_FMT_BUF

LOG_PUSH:
        PUSH HL
        ; Scroll rows 1..2 -> 0..1
        LD HL, LOG_BUF + LOG_LINE_LEN
        LD DE, LOG_BUF
        LD BC, LOG_LINE_LEN * 2
        LDIR
        ; Clear row 2 (56 spaces)
        LD HL, LOG_BUF + (LOG_LINE_LEN * 2)
        LD DE, LOG_BUF + (LOG_LINE_LEN * 2) + 1
        LD BC, LOG_LINE_LEN - 1
        LD (HL), ' '
        LDIR
        ; Copy new string
        POP HL
        LD DE, LOG_BUF + (LOG_LINE_LEN * 2)
        LD B, 0
.LP_CP:
        LD A, (HL)
        OR A
        JR Z, .LP_DN
        LD (DE), A
        INC HL
        INC DE
        INC B
        LD A, B
        CP LOG_LINE_LEN
        JR C, .LP_CP
.LP_DN:
        LD A, (DETAIL_MODE)
        OR A
        RET NZ
        CALL LOG_REDRAW_ALL
        RET

LOG_REDRAW_ALL:
        CALL RESTORE_LOG_CT
        XOR A
        LD (LOG_ROW_FLAG), A
        ; Row 21 -> 0x3C..0x57
        LD HL, LOG_BUF
        LD DE, VRAM_PGT2 + (0x3C * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        ; Row 22 -> 0xD0..0xEB
        LD HL, LOG_BUF + LOG_LINE_LEN
        LD DE, VRAM_PGT2 + (0xD0 * 8)
        LD B, 28
        CALL LOG_RENDER_BUF_LINE
        ; Row 23 -> 0x58..0x5F + 0xEC..0xFF (bottom border scanline 7)
        LD A, 1
        LD (LOG_ROW_FLAG), A
        LD HL, LOG_BUF + (LOG_LINE_LEN * 2)
        LD DE, VRAM_PGT2 + (0x58 * 8)
        LD B, 8
        CALL LOG_RENDER_BUF_LINE
        LD HL, LOG_BUF + (LOG_LINE_LEN * 2) + 16
        LD DE, VRAM_PGT2 + (0xEC * 8)
        LD B, 20
        CALL LOG_RENDER_BUF_LINE
        RET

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

FMT_DEC3_STR:
        LD DE, STR_SCRATCH
        LD B, 0
.F3_100:
        LD A, H
        OR A
        JR NZ, .F3_S
        LD A, L
        CP 100
        JR C, .F3_O
.F3_S:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .F3_100
.F3_O:
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        EX DE, HL
        LD A, E
        CALL BUF_DEC2
        RET

FMT_DEC4_AT_DE:
        LD B, 0
.F4_1000:
        PUSH DE
        LD DE, 1000
        OR A
        SBC HL, DE
        POP DE
        JR C, .F4_F
        INC B
        JR .F4_1000
.F4_F:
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
        JR NZ, .F4_S
        LD A, L
        CP 100
        JR C, .F4_O
.F4_S:
        PUSH DE
        LD DE, 100
        OR A
        SBC HL, DE
        POP DE
        INC B
        JR .F4_100
.F4_O:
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
; Wall-Occluded Bresenham LOS + Room Renderer + Sprites + Floating Popups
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

COMPUTE_FOV:
        ; Demote previous 0xFF -> 18 (remembered dim memory)
        LD HL, VIS_MAP
        LD BC, PF_SIZE
.CF_P1:
        LD A, (HL)
        CP 0xFF
        JR NZ, .CF_NX
        LD (HL), 18
.CF_NX:
        INC HL
        DEC BC
        LD A, B
        OR C
        JR NZ, .CF_P1

        ; Mark NOVA tile lit
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        CALL GET_VIS_PTR
        LD (HL), 0xFF

        ; Cast Bresenham LOS within light radius R
        CALL GET_LIGHT_RADIUS
        LD (TEMP_D), A
        LD E, 0
.CF_Y:
        LD A, (P_Y)
        SUB E
        JR NC, .CF_DY
        NEG
.CF_DY:
        LD B, A
        LD A, (TEMP_D)
        CP B
        JR C, .CF_YN
        LD D, 0
.CF_X:
        LD A, (P_X)
        SUB D
        JR NC, .CF_DX
        NEG
.CF_DX:
        ADD A, B
        JR Z, .CF_XN
        LD C, A
        LD A, (TEMP_D)
        CP C
        JR C, .CF_XN
        PUSH BC
        PUSH DE
        CALL CHECK_LOS_RAY
        POP DE
        POP BC
        JR NC, .CF_XN
        LD A, E
        CALL GET_VIS_PTR
        LD (HL), 0xFF
.CF_XN:
        INC D
        LD A, D
        CP PF_W
        JR C, .CF_X
.CF_YN:
        INC E
        LD A, E
        CP PF_H
        JR C, .CF_Y
        RET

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
        JR NC, .LPX
        NEG
        LD C, 0xFF
        JR .LSX
.LPX:
        LD C, 1
.LSX:
        LD (LOS_DX), A
        LD A, C
        LD (LOS_SX), A
        LD A, (P_Y)
        LD (LOS_Y0), A
        LD C, A
        LD A, E
        SUB C
        JR NC, .LPY
        NEG
        LD C, 0xFF
        JR .LSY
.LPY:
        LD C, 1
.LSY:
        LD (LOS_DY), A
        LD A, C
        LD (LOS_SY), A
        LD A, (LOS_DX)
        LD B, A
        LD A, (LOS_DY)
        LD C, A
        LD A, B
        SUB C
        LD (LOS_ERR), A
.L_ST:
        LD A, (LOS_ERR)
        ADD A, A
        LD B, A
        LD A, (LOS_DY)
        ADD A, B
        JP M, .L_CY
        JR Z, .L_CY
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
.L_CY:
        LD A, (LOS_DX)
        SUB B
        JP M, .L_AT
        JR Z, .L_AT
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
.L_AT:
        LD A, (LOS_X0)
        LD D, A
        LD HL, LOS_TX
        CP (HL)
        JR NZ, .L_OP
        LD A, (LOS_Y0)
        LD E, A
        LD HL, LOS_TY
        CP (HL)
        JR NZ, .L_OP
        SCF
        RET
.L_OP:
        LD A, (LOS_Y0)
        LD E, A
        CALL GET_GRID_PTR
        LD A, (HL)
        LD C, A
        AND 0xF0
        CP 0x80
        JR Z, .L_BK
        LD A, C
        CP T_PILLAR
        JR Z, .L_BK
        JP .L_ST
.L_BK:
        OR A
        RET

RENDER_ROOM:
        CALL COMPUTE_FOV
        LD B, 0
.Y_LP:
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
        LD (VIS_ROW_PTR), HL

        LD C, 0
.X_LP:
        PUSH BC
        LD HL, (VIS_ROW_PTR)
        LD A, (HL)
        INC HL
        LD (VIS_ROW_PTR), HL
        OR A
        JR NZ, .R_SN
        LD A, T_VOID
        JR .R_WR
.R_SN:
        CP 0xFF
        JR Z, .R_VS
        LD HL, (TEMP_HL)
        LD A, (HL)
        LD D, A
        AND 0xF0
        CP 0x80
        JR Z, .R_DW
        LD A, D
        CP T_PILLAR
        JR NZ, .R_DK
        LD A, B
        CP 8
        LD A, 0xE3
        JR C, .R_WR
        LD A, 0x69
        JR .R_WR
.R_DK:
        CP T_DOT1
        JR Z, .R_FL
        CP T_DOT2
        JR Z, .R_FL
        LD A, D
        JR .R_WR
.R_FL:
        LD A, T_FLOOR
        JR .R_WR
.R_DW:
        LD A, D
        AND 0x0F
        CP 15
        JR NZ, .R_DT
        LD A, B
        CP 8
        LD A, 0xE3
        JR C, .R_WR
        LD A, 0x69
        JR .R_WR
.R_DT:
        LD E, A
        LD D, 0
        LD HL, DIM_WALL_TBL
        ADD HL, DE
        LD A, (HL)
        JR .R_WR
.R_VS:
        LD HL, (TEMP_HL)
        LD A, (HL)
.R_WR:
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
        JP C, .X_LP
        POP BC
        INC B
        LD A, B
        CP PF_H
        JP C, .Y_LP

RENDER_ENEMIES_ONLY:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.E_LP:
        LD A, (IX+0)
        OR A
        JR Z, .E_NX
        LD D, (IX+2)
        LD A, (IX+3)
        CALL GET_VIS_PTR
        LD A, (HL)
        CP 0xFF
        JR Z, .E_DR
        BIT 1, (IX+12)
        JR Z, .E_NX
        LD D, (IX+2)
        INC D
        LD A, (IX+3)
        INC A
        CALL GET_VIS_PTR
        LD A, (HL)
        CP 0xFF
        JR NZ, .E_NX
.E_DR:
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
        BIT 1, (IX+12)
        JR NZ, .E_BS
        LD A, (IX+13)
        ADD A, A
        ADD A, T_MON_BASE
        LD C, A
        LD A, (ANIM_PHASE)
        ADD A, C
        PUSH BC
        CALL BIOS_WRTVRM
        POP BC
        JR .E_NX
.E_BS:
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
.E_NX:
        LD DE, 16
        ADD IX, DE
        DJNZ .E_LP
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
        LD (HL), 0x03 ; Light Green NOVA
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
        ADD A, 7
        LD (HL), A
        INC HL
        LD (HL), 0x0B ; Lt Yellow slash/fx
        INC HL
.NO_FX:
        LD IX, POP0_TIMER
        LD C, 16
        CALL EMIT_POPUP_OAM
        LD IX, POP1_TIMER
        LD C, 19
        CALL EMIT_POPUP_OAM

        LD (HL), 0xD0
        LD HL, OAM_SHADOW
        LD DE, VRAM_SAT
        LD BC, 36
        CALL BIOS_LDIRVM
        RET

EMIT_POPUP_OAM:
        LD A, (IX+0)
        OR A
        RET Z
        DEC A
        LD (IX+0), A
        LD B, A
        LD A, 24
        SUB B
        SRL A
        SRL A
        LD B, A
        LD A, (IX+2)
        SUB B
        JR NC, .EY
        XOR A
.EY:
        DEC A
        LD D, A
        LD E, (IX+1)
        LD B, (IX+3)
.EM:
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
        DJNZ .EM
        RET

; SPAWN_POPUP: A=val(1..99), B=sign('-'/'+' ), C=slot(0/1), D=tx, E=ty
SPAWN_POPUP:
        PUSH IX
        PUSH IY
        PUSH AF
        PUSH BC
        PUSH DE
        LD A, C
        OR A
        JR NZ, .S1
        LD IY, POP0_TIMER
        LD A, 16
        JR .SO
.S1:
        LD IY, POP1_TIMER
        LD A, 19
.SO:
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_SPT
        ADD HL, DE
        LD (TEMP_DE), HL
        POP DE
        LD A, D
        ADD A, A
        ADD A, A
        ADD A, A
        CP 152
        JR C, .SX
        LD A, 152
.SX:
        LD (IY+1), A
        LD A, E
        ADD A, A
        ADD A, A
        ADD A, A
        CP 8
        JR C, .SY
        SUB 7
.SY:
        LD (IY+2), A
        LD (IY+0), 24
        POP BC
        POP AF
        ; Format "-XX " into LOG_FMT_BUF
        LD HL, LOG_FMT_BUF
        LD (HL), B
        INC HL
        CP 10
        JR C, .SD1
        CALL BUF_DEC2
        LD (HL), ' '
        INC HL
        LD (HL), 0
        LD (IY+3), 2
        JR .SDR
.SD1:
        ADD A, '0'
        LD (HL), A
        INC HL
        LD (HL), ' '
        INC HL
        LD (HL), 0
        LD (IY+3), 1
.SDR:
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
