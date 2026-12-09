; ============================================================================
; NOVA: HOLLOW CRYPT (MSX1 32KB Flat ROM) - Main Entry & State Machine
; ============================================================================
        ORG 0x4000

        ; MSX ROM Cartridge Header
        DB "AB"
        DW ENTRY_INIT
        DW 0x0000
        DW 0x0000
        DW 0x0000
        DW 0x0000
        DW 0x0000
        DW 0x0000

        INCLUDE "defs.asm"

ENTRY_INIT:
        DI
        ; Map Page 2 (0x8000-0xBFFF) to the same cartridge slot as Page 1 (0x4000-0x7FFF)
        ; Required on real MSX1/MSX2/MSX2+ & openMSX C-BIOS for 32KB ROMs!
        CALL MAP_ROM_PAGE2

        ; Clear game RAM (0xC000 - 0xCDFF)
        LD HL, RAM_START
        LD DE, RAM_START + 1
        LD BC, RAM_END - RAM_START
        LD (HL), 0
        LDIR

        ; Seed PRNG initially using Z80 refresh register R + constant
        LD A, R
        XOR 0xA5
        LD H, A
        LD A, R
        XOR 0x3C
        LD L, A
        LD (RNG_SEED), HL

        ; Initialize MSX1 SCREEN 2 via CHGMOD(2) + explicit 3-bank VDP registers
        LD A, 2
        CALL BIOS_CHGMOD
        CALL BIOS_DISSCR
        CALL BIOS_CLRSPR
        CALL BIOS_GICINI

        ; Force TMS9918A SCREEN 2 true 3-bank mode (C-BIOS & MSX1 guaranteed)
        LD B, 0x02 ; R#0: M3=1 (Graphics II)
        LD C, 0
        CALL BIOS_WRTVDP
        LD B, 0x06 ; R#2: Name Table = 0x1800
        LD C, 2
        CALL BIOS_WRTVDP
        LD B, 0xFF ; R#3: Color Table = 0x2000..0x37FF (3 independent banks)
        LD C, 3
        CALL BIOS_WRTVDP
        LD B, 0x03 ; R#4: Pattern Table = 0x0000..0x17FF (3 independent banks)
        LD C, 4
        CALL BIOS_WRTVDP
        LD B, 0x36 ; R#5: Sprite Attribute Table = 0x1B00
        LD C, 5
        CALL BIOS_WRTVDP
        LD B, 0x07 ; R#6: Sprite Pattern Table = 0x3800
        LD C, 6
        CALL BIOS_WRTVDP
        LD B, 0xF1 ; R#7: White/Black backdrop
        LD C, 7
        CALL BIOS_WRTVDP

        ; Upload 256 common 1-bit tiles to all 3 Pattern Generator Banks
        CALL UPLOAD_ALL_COMMON_TILES

        ; Fill all 3 Color Table Banks with 0xF1 (White FG on Black BG), then apply SCREEN 2 tile colors!
        LD HL, VRAM_CT0
        LD BC, 6144
        LD A, 0xF1
        CALL BIOS_FILVRM
        CALL UPLOAD_TILE_COLORS

        ; Upload 8x8 Hardware Sprites to VRAM_SPT (0x3800)
        LD HL, ASSETS_SPRITES
        LD DE, VRAM_SPT
        LD BC, 128
        CALL BIOS_LDIRVM

        ; Initialize PSG & start game (skip title screen when SKIP_TITLE != 0)
        CALL PSG_INIT
        LD A, SKIP_TITLE
        OR A
        JR Z, .INIT_TITLE
        CALL START_NEW_GAME
        JR .INIT_DONE
.INIT_TITLE:
        LD A, ST_TITLE
        LD (GAME_STATE), A
        CALL DRAW_TITLE
.INIT_DONE:
        CALL BIOS_ENASCR
        EI

; ============================================================================
; Main 60Hz VBlank Game Loop
; ============================================================================
MAIN_LOOP:
        HALT
        ; Increment frame counter & animation phase
        LD HL, FRAME_CNT
        INC (HL)
        LD A, (HL)
        AND 0x10
        RRCA
        RRCA
        RRCA
        RRCA
        LD (ANIM_PHASE), A

        ; Update input & PSG sound
        CALL READ_INPUT
        CALL PSG_TICK

        ; State Machine Dispatch
        LD A, (GAME_STATE)
        CP ST_TITLE
        JR Z, .ST_TITLE
        CP ST_PLAY
        JR Z, .ST_PLAY
        CP ST_FLIP
        JR Z, .ST_FLIP
        CP ST_ALTAR
        JR Z, .ST_ALTAR
        CP ST_FLOOR
        JR Z, .ST_FLOOR
        CP ST_GAMEOVER
        JR Z, .ST_END
        CP ST_VICTORY
        JR Z, .ST_END
        JR MAIN_LOOP

.ST_TITLE:
        ; Churn PRNG every frame + mix Z80 R register so every run is genuinely unique!
        CALL RNG_NEXT
        ; Mode selection with Up / Down
        LD A, (INPUT_DIR_TRIG)
        CP 1 ; Up
        JR Z, .T_TOG
        CP 3 ; Down
        JR NZ, .T_CHK_START
.T_TOG:
        LD A, (TITLE_CUR)
        XOR 1
        LD (TITLE_CUR), A
        CALL DRAW_TITLE_CURSOR
        LD A, SFX_STEP
        CALL PSG_PLAY_SFX
.T_CHK_START:
        LD A, (INPUT_BTN_TRIG)
        AND 0x01
        JP Z, MAIN_LOOP
        ; Mix R register into RNG_SEED at exact moment player presses Start
        LD HL, (RNG_SEED)
        LD A, R
        XOR H
        LD H, A
        LD (RNG_SEED), HL
        LD A, (TITLE_CUR)
        LD (GAME_MODE), A
        LD A, SFX_UNLOCK
        CALL PSG_PLAY_SFX
        CALL START_NEW_GAME
        JP MAIN_LOOP

.ST_PLAY:
        CALL TICK_PLAY
        LD A, (GAME_STATE)
        CP ST_PLAY
        JP NZ, MAIN_LOOP
        CALL LOG_TYPE_TICK
        LD A, (FRAME_CNT)
        AND 0x0F
        CALL Z, RENDER_ENEMIES_ONLY
        CALL UPDATE_SPRITES
        JP MAIN_LOOP

.ST_FLIP:
        CALL TICK_FLIP
        JP MAIN_LOOP

.ST_ALTAR:
        CALL TICK_ALTAR
        CALL LOG_TYPE_TICK
        JP MAIN_LOOP

.ST_FLOOR:
        CALL TICK_FLOOR_TRANS
        JP MAIN_LOOP

.ST_END:
        LD A, (INPUT_BTN_TRIG)
        AND 0x01
        JP Z, MAIN_LOOP
        LD A, SKIP_TITLE
        OR A
        JR Z, .END_TO_TITLE
        CALL START_NEW_GAME
        JP MAIN_LOOP
.END_TO_TITLE:
        LD A, ST_TITLE
        LD (GAME_STATE), A
        CALL DRAW_TITLE
        JP MAIN_LOOP

; ============================================================================
; Map Page 2 (0x8000-0xBFFF) to same cartridge slot as Page 1 (0x4000-0x7FFF)
; Supports both primary and expanded subslots on MSX1/MSX2/MSX2+ & C-BIOS.
; ============================================================================
MAP_ROM_PAGE2:
        CALL BIOS_RSLREG ; bits 3..2 = Page 1 primary slot
        RRCA
        RRCA
        AND 0x03
        LD C, A
        LD HL, 0xFCC1    ; EXPTBL
        LD B, 0
        ADD HL, BC
        LD A, (HL)       ; bit 7 = expanded slot flag
        AND 0x80
        OR C
        LD C, A
        BIT 7, A
        JR Z, .MRP_GO
        INC HL
        INC HL
        INC HL
        INC HL           ; SLTTBL (0xFCC5 + primary)
        LD A, (HL)       ; bits 3..2 = Page 1 secondary slot
        AND 0x0C
        OR C
.MRP_GO:
        LD H, 0x80       ; Page 2 (0x8000-0xBFFF)
        CALL BIOS_ENASLT
        RET

; ============================================================================
; Input Reader (C-BIOS & MSX1 BIOS Safe: never keeps state in B across BIOS)
; ============================================================================
READ_INPUT:
        ; Read Keyboard Stick (0) and Joy 1 (1)
        XOR A
        CALL BIOS_GTSTCK
        OR A
        JR NZ, .GOT_STK
        LD A, 1
        CALL BIOS_GTSTCK
.GOT_STK:
        LD B, 0
        CP 1
        JR NZ, .NOT_U
        LD B, 1
        JR .DIR_DONE
.NOT_U:
        CP 3
        JR NZ, .NOT_R
        LD B, 2
        JR .DIR_DONE
.NOT_R:
        CP 5
        JR NZ, .NOT_D
        LD B, 3
        JR .DIR_DONE
.NOT_D:
        CP 7
        JR NZ, .DIR_DONE
        LD B, 4
.DIR_DONE:
        LD A, B
        LD (INPUT_DIR), A
        OR A
        JR NZ, .DIR_HELD
        XOR A
        LD (DIR_PREV), A
        LD (DIR_HOLD_CNT), A
        LD (INPUT_DIR_TRIG), A
        JR .READ_BTNS
.DIR_HELD:
        LD C, A
        LD A, (DIR_PREV)
        CP C
        JR Z, .DIR_SAME
        LD A, C
        LD (DIR_PREV), A
        LD (INPUT_DIR_TRIG), A
        XOR A
        LD (DIR_HOLD_CNT), A
        JR .READ_BTNS
.DIR_SAME:
        LD HL, DIR_HOLD_CNT
        INC (HL)
        LD A, (HL)
        CP 12
        JR C, .DIR_NO_TRIG
        LD A, 8
        LD (HL), A
        LD A, C
        LD (INPUT_DIR_TRIG), A
        JR .READ_BTNS
.DIR_NO_TRIG:
        XOR A
        LD (INPUT_DIR_TRIG), A

.READ_BTNS:
        ; Accumulate in RAM (BTN_ACCUM) so BIOS calls can freely clobber B/C/DE/HL
        XOR A
        LD (BTN_ACCUM), A

        ; Space (GTTRIG 0) or Joy1 Trig A (GTTRIG 1) -> bit 0
        XOR A
        CALL BIOS_GTTRIG
        OR A
        JR NZ, .SET_B0
        LD A, 1
        CALL BIOS_GTTRIG
        OR A
        JR Z, .CHK_ROW7
.SET_B0:
        LD HL, BTN_ACCUM
        SET 0, (HL)

.CHK_ROW7:
        ; Matrix Row 7: RETURN = bit 7 -> also bit 0
        LD A, 7
        CALL BIOS_SNSMAT
        CPL
        BIT 7, A
        JR Z, .CHK_ROW5
        LD HL, BTN_ACCUM
        SET 0, (HL)

.CHK_ROW5:
        ; Real MSX1 Matrix Row 5: bit7=Z, bit6=Y, bit5=X, bit4=W, bit3=V, bit2=U, bit1=T, bit0=S
        LD A, 5
        CALL BIOS_SNSMAT
        CPL
        LD HL, BTN_ACCUM
        BIT 7, A ; Z (Spell / Confirm)
        JR Z, .CHK_X
        SET 0, (HL)
.CHK_X:
        BIT 5, A ; X (Potion)
        JR Z, .CHK_V
        SET 1, (HL)
.CHK_V:
        BIT 3, A ; V (Cycle Spell)
        JR Z, .CHK_S
        SET 3, (HL)
.CHK_S:
        BIT 0, A ; S (Wait 1 turn)
        JR Z, .CHK_T
        SET 4, (HL)
.CHK_T:
        BIT 1, A ; T (Toggle Vision Mode: Memory vs Glow)
        JR Z, .CHK_JB
        SET 5, (HL)

.CHK_JB:
        ; Joy1 Trig B (GTTRIG 3) -> bit 1 (Potion)
        LD A, 3
        CALL BIOS_GTTRIG
        OR A
        JR Z, .CHK_ROW3
        LD HL, BTN_ACCUM
        SET 1, (HL)

.CHK_ROW3:
        ; Real MSX1 Matrix Row 3: bit0=C (Oil Flask)
        LD A, 3
        CALL BIOS_SNSMAT
        CPL
        BIT 0, A
        JR Z, .SAVE_BTN
        LD HL, BTN_ACCUM
        SET 2, (HL)

.SAVE_BTN:
        LD A, (INPUT_BTN)
        LD (INPUT_BTN_PREV), A
        LD C, A
        LD A, (BTN_ACCUM)
        LD (INPUT_BTN), A
        LD B, A
        ; Trigger = now & ~prev
        LD A, C
        CPL
        AND B
        LD (INPUT_BTN_TRIG), A

        ; Read Debug Function Keys F1..F5 (Row 6: bit5=F1, bit6=F2, bit7=F3; Row 7: bit0=F4, bit1=F5)
        XOR A
        LD (TEMP_A), A
        LD A, 6
        CALL BIOS_SNSMAT
        CPL
        LD HL, TEMP_A
        BIT 5, A ; F1
        JR Z, .DF2
        SET 0, (HL)
.DF2:
        BIT 6, A ; F2
        JR Z, .DF3
        SET 1, (HL)
.DF3:
        BIT 7, A ; F3
        JR Z, .DF45
        SET 2, (HL)
.DF45:
        LD A, 7
        CALL BIOS_SNSMAT
        CPL
        LD HL, TEMP_A
        BIT 0, A ; F4
        JR Z, .DF5
        SET 3, (HL)
.DF5:
        BIT 1, A ; F5
        JR Z, .DSAVE
        SET 4, (HL)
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
        INCLUDE "dungeon_gen.asm"
        INCLUDE "gameplay.asm"
        INCLUDE "psg.asm"
        INCLUDE "data_tables.asm"
