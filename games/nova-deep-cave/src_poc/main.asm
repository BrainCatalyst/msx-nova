; ============================================================================
; NOVA: DEEP CAVE (MSX1 Deckbuilder Roguelite PoC: B1F - B10F)
; Main Entry, Hardware Init, 60Hz Loop, Input Reader & State Machine
; ============================================================================
        ORG 0x4000

        ; MSX ROM Cartridge Header
        DB "AB"
        DW ENTRY_INIT
        DW 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000

        INCLUDE "defs.asm"

ENTRY_INIT:
        DI
        CALL MAP_ROM_PAGE2

        ; Clear RAM work area
        LD HL, RAM_START
        LD DE, RAM_START + 1
        LD BC, RAM_END - RAM_START
        LD (HL), 0
        LDIR

        ; Initial PRNG seed from Z80 R register
        LD A, R
        XOR 0xA5
        OR 0x01
        LD H, A
        LD A, R
        XOR 0x3C
        OR 0x01
        LD L, A
        LD (RNG_SEED), HL

        ; Initialize MSX1 SCREEN 2 (3 independent banks, C-BIOS safe)
        LD A, 2
        CALL BIOS_CHGMOD
        CALL BIOS_DISSCR
        CALL BIOS_CLRSPR
        CALL BIOS_GICINI

        LD B, 0x02 ; R#0: Graphics II
        LD C, 0
        CALL BIOS_WRTVDP
        LD B, 0x06 ; R#2: Name Table = 0x1800
        LD C, 2
        CALL BIOS_WRTVDP
        LD B, 0xFF ; R#3: Color Table = 0x2000..0x37FF (3 banks)
        LD C, 3
        CALL BIOS_WRTVDP
        LD B, 0x03 ; R#4: Pattern Table = 0x0000..0x17FF (3 banks)
        LD C, 4
        CALL BIOS_WRTVDP
        LD B, 0x36 ; R#5: SAT = 0x1B00
        LD C, 5
        CALL BIOS_WRTVDP
        LD B, 0x07 ; R#6: SPT = 0x3800
        LD C, 6
        CALL BIOS_WRTVDP
        LD B, 0xF1 ; R#7: White on Black
        LD C, 7
        CALL BIOS_WRTVDP

        ; Upload common tiles, colors, and sprites
        CALL UPLOAD_ALL_COMMON_TILES
        LD HL, VRAM_CT0
        LD BC, 6144
        LD A, 0xF1
        CALL BIOS_FILVRM
        CALL UPLOAD_TILE_COLORS

        LD HL, ASSETS_SPRITES
        LD DE, VRAM_SPT
        LD BC, 128
        CALL BIOS_LDIRVM

        ; Enter Title Screen
        LD A, ST_TITLE
        LD (GAME_STATE), A
        CALL DRAW_TITLE
        CALL BIOS_ENASCR
        EI

; ============================================================================
; Main 60Hz VBlank Loop
; ============================================================================
MAIN_LOOP:
        HALT
        LD HL, FRAME_CNT
        INC (HL)
        LD A, (HL)
        AND 0x10
        RRCA
        RRCA
        RRCA
        RRCA
        LD (ANIM_PHASE), A

        CALL READ_INPUT

        LD A, (GAME_STATE)
        CP ST_TITLE
        JR Z, .DO_TITLE
        CP ST_PLAY
        JR Z, .DO_PLAY
        CP ST_REWARD
        JR Z, .DO_REWARD
        CP ST_ALTAR
        JR Z, .DO_ALTAR
        CP ST_BOSS_CLEAR
        JR Z, .DO_BOSS_CLR
        CP ST_GAMEOVER
        JR Z, .DO_END
        CP ST_VICTORY
        JR Z, .DO_END
        JR MAIN_LOOP

.DO_TITLE:
        CALL RNG_NEXT
        ; Start on Z (bit0) or SPACE/RETURN (bit4)
        LD A, (INPUT_BTN_TRIG)
        AND 0x11
        JP Z, MAIN_LOOP
        LD HL, (RNG_SEED)
        LD A, R
        XOR H
        OR 0x01
        LD H, A
        LD (RNG_SEED), HL
        CALL START_NEW_RUN
        JP MAIN_LOOP

.DO_PLAY:
        CALL TICK_PLAY
        LD A, (GAME_STATE)
        CP ST_PLAY
        JP NZ, MAIN_LOOP
        LD A, (FRAME_CNT)
        AND 0x0F
        CALL Z, RENDER_ENEMIES_ONLY
        CALL UPDATE_SPRITES
        JP MAIN_LOOP

.DO_REWARD:
        CALL TICK_REWARD
        JP MAIN_LOOP

.DO_ALTAR:
        CALL TICK_ALTAR
        JP MAIN_LOOP

.DO_BOSS_CLR:
        CALL TICK_BOSS_CLEAR
        JP MAIN_LOOP

.DO_END:
        LD A, (INPUT_BTN_TRIG)
        AND 0x11
        JP Z, MAIN_LOOP
        LD A, ST_TITLE
        LD (GAME_STATE), A
        CALL DRAW_TITLE
        JP MAIN_LOOP

; ============================================================================
; Map Page 2 (0x8000-0xBFFF) to same slot as Page 1 (0x4000-0x7FFF)
; ============================================================================
MAP_ROM_PAGE2:
        CALL BIOS_RSLREG
        RRCA
        RRCA
        AND 0x03
        LD C, A
        LD HL, 0xFCC1
        LD B, 0
        ADD HL, BC
        LD A, (HL)
        AND 0x80
        OR C
        LD C, A
        BIT 7, A
        JR Z, .MRP_GO
        INC HL
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        AND 0x0C
        OR C
.MRP_GO:
        LD H, 0x80
        CALL BIOS_ENASLT
        RET

; ============================================================================
; 16-bit Xorshift PRNG -> A = random byte (0..255)
; ============================================================================
RNG_NEXT:
        PUSH HL
        PUSH DE
        LD HL, (RNG_SEED)
        LD A, H
        OR L
        JR NZ, .RN_OK
        LD HL, 0xACE1
.RN_OK:
        ; x ^= x << 7 (approx: shift & xor)
        LD A, H
        RRA
        LD A, L
        RRA
        XOR H
        LD H, A
        LD A, L
        ADD A, A
        XOR L
        LD L, A
        ; classic 16-bit LFSR step
        LD A, H
        XOR 0xB4
        LD D, H
        LD E, L
        ADD HL, HL
        JR NC, .RN_NC
        LD A, H
        XOR 0xB4
        LD H, A
        LD A, L
        XOR 0x2D
        LD L, A
.RN_NC:
        LD (RNG_SEED), HL
        LD A, L
        XOR H
        POP DE
        POP HL
        RET

; ============================================================================
; Input Reader (C-BIOS & Real MSX1 Safe)
; INPUT_BTN bits:
;   bit 0: Z (Play Hand Slot 1 / Confirm)
;   bit 1: X (Play Hand Slot 2 / Cancel)
;   bit 2: C (Play Hand Slot 3)
;   bit 3: V (Toggle Card & Relic Detail View)
;   bit 4: SPACE / S / RETURN (End Turn / Confirm)
; ============================================================================
READ_INPUT:
        XOR A
        CALL BIOS_GTSTCK
        OR A
        JR NZ, .GOT_STK
        LD A, 1
        CALL BIOS_GTSTCK
.GOT_STK:
        LD B, 0
        CP 1
        JR NZ, .NU
        LD B, 1
        JR .D_DONE
.NU:
        CP 3
        JR NZ, .NR
        LD B, 2
        JR .D_DONE
.NR:
        CP 5
        JR NZ, .ND
        LD B, 3
        JR .D_DONE
.ND:
        CP 7
        JR NZ, .D_DONE
        LD B, 4
.D_DONE:
        LD A, B
        LD (INPUT_DIR), A
        OR A
        JR NZ, .D_HELD
        XOR A
        LD (DIR_PREV), A
        LD (DIR_HOLD_CNT), A
        LD (INPUT_DIR_TRIG), A
        JR .READ_BTNS
.D_HELD:
        LD C, A
        LD A, (DIR_PREV)
        CP C
        JR Z, .D_SAME
        LD A, C
        LD (DIR_PREV), A
        LD (INPUT_DIR_TRIG), A
        XOR A
        LD (DIR_HOLD_CNT), A
        JR .READ_BTNS
.D_SAME:
        LD HL, DIR_HOLD_CNT
        INC (HL)
        LD A, (HL)
        CP 8
        JR C, .D_NO
        LD A, 5
        LD (HL), A
        LD A, C
        LD (INPUT_DIR_TRIG), A
        JR .READ_BTNS
.D_NO:
        XOR A
        LD (INPUT_DIR_TRIG), A

.READ_BTNS:
        XOR A
        LD (BTN_ACCUM), A

        ; Space (GTTRIG 0) or Joy1 Trig A (GTTRIG 1) -> bit 4 (End Turn / Confirm)
        XOR A
        CALL BIOS_GTTRIG
        OR A
        JR NZ, .SET_B4
        LD A, 1
        CALL BIOS_GTTRIG
        OR A
        JR Z, .CHK_R7
.SET_B4:
        LD HL, BTN_ACCUM
        SET 4, (HL)

.CHK_R7:
        ; Matrix Row 7: bit7 = RETURN -> bit 4
        LD A, 7
        CALL BIOS_SNSMAT
        CPL
        BIT 7, A
        JR Z, .CHK_R5
        LD HL, BTN_ACCUM
        SET 4, (HL)

.CHK_R5:
        ; Matrix Row 5: b7=Z, b5=X, b3=V, b0=S
        LD A, 5
        CALL BIOS_SNSMAT
        CPL
        LD HL, BTN_ACCUM
        BIT 7, A
        JR Z, .R5_X
        SET 0, (HL) ; Z
.R5_X:
        BIT 5, A
        JR Z, .R5_V
        SET 1, (HL) ; X
.R5_V:
        BIT 3, A
        JR Z, .R5_S
        SET 3, (HL) ; V
.R5_S:
        BIT 0, A
        JR Z, .CHK_R3
        SET 4, (HL) ; S (End Turn)

.CHK_R3:
        ; Matrix Row 3: b0=C
        LD A, 3
        CALL BIOS_SNSMAT
        CPL
        BIT 0, A
        JR Z, .SAVE_BTN
        LD HL, BTN_ACCUM
        SET 2, (HL) ; C

.SAVE_BTN:
        LD A, (INPUT_BTN)
        LD (INPUT_BTN_PREV), A
        LD C, A
        LD A, (BTN_ACCUM)
        LD (INPUT_BTN), A
        LD B, A
        LD A, C
        CPL
        AND B
        LD (INPUT_BTN_TRIG), A

        ; Debug F1..F4 (Row 6: b5=F1, b6=F2, b7=F3; Row 7: b0=F4)
        XOR A
        LD (TEMP_A), A
        LD A, 6
        CALL BIOS_SNSMAT
        CPL
        LD HL, TEMP_A
        BIT 5, A
        JR Z, .DF2
        SET 0, (HL)
.DF2:
        BIT 6, A
        JR Z, .DF3
        SET 1, (HL)
.DF3:
        BIT 7, A
        JR Z, .DF4
        SET 2, (HL)
.DF4:
        LD A, 7
        CALL BIOS_SNSMAT
        CPL
        LD HL, TEMP_A
        BIT 0, A
        JR Z, .DSAVE
        SET 3, (HL)
.DSAVE:
        LD A, (DBG_BTN)
        LD (DBG_BTN_PREV), A
        LD C, A
        LD A, (TEMP_A)
        LD (DBG_BTN), A
        LD B, A
        LD A, C
        CPL
        AND B
        LD (DBG_BTN_TRIG), A
        RET

; Include submodules
        INCLUDE "vdp_hud.asm"
        INCLUDE "dungeon.asm"
        INCLUDE "deck.asm"
        INCLUDE "gameplay.asm"
        INCLUDE "data.asm"
