; PJ06 COLUMNS 16x16 (Ancient Greek Marble Temple + 6x11 Faceted Gemstones + 3-Bank HUD)

; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

; --- RAM ($C000-$DFFF) ---
; 3 banks x 2048B mirror; Side Panel tiles 128..255 live at +$0400..+$07FF per bank
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (6144B)
RAM_PNT_BUF EQU $D800       ; 768B full 32x24 PNT ($D800-$DAFF)
RAM_BOARD   EQU $DB00       ; Board cells (Columns: 66B, Gunpey: 50B)
RAM_NEXTROW EQU $DB80       ; Gunpey incoming row (5B)
RAM_MARK    EQU $DC00       ; Match mask / Gunpey LIT mask / Puyo pop mask (72B)
RAM_LIT     EQU $DC00       ; Alias for Gunpey LIT mask
RAM_LREACH  EQU $DC50       ; Gunpey Left-wall reachability (66B) / Puyo BFS VISITED (72B)
RAM_RREACH  EQU $DCA0       ; Gunpey Right-wall reachability (66B) / Puyo BFS QUEUE (72B)
RAM_VISITED EQU $DC50
RAM_QUEUE   EQU $DCA0

; --- Shared Variables ($DD00-$DDDF) ---
VAR_BASE    EQU $DD00
V_FRAME     EQU $DD00
V_RNG       EQU $DD01
V_KEY_L     EQU $DD02
V_KEY_R     EQU $DD03
V_KEY_U     EQU $DD04
V_KEY_D     EQU $DD05
V_KEY_A     EQU $DD06       ; Z / SPACE / Trig A (Cycle or Swap)
V_KEY_A_O   EQU $DD07
V_KEY_B     EQU $DD08       ; X / Trig B (Hard Drop or Manual Rise)
V_KEY_B_O   EQU $DD09
V_DAS_L     EQU $DD0A
V_DAS_R     EQU $DD0B
V_DAS_U     EQU $DD0C
V_DAS_D     EQU $DD0D

G_SCORE     EQU $DD10       ; 2B (units of 10 pts)
G_STAT1     EQU $DD12       ; Columns: JEWELS (2B) / Gunpey: LINES (2B)
G_STAT2     EQU $DD14       ; Columns: LEVEL (1B)  / Gunpey: STAGE (1B)
G_STAT3     EQU $DD15       ; Columns: CHAIN (1B)  / Gunpey: PANELS (2B at DD15-DD16)
G_STATE     EQU $DD17       ; Columns: 0=PLAY,1=FLASH / Gunpey: 0=PLAY,1=OVER
G_TIMER     EQU $DD18       ; Gravity / Rise timer (2B for Gunpey)
G_SPEED     EQU $DD1A       ; Drop / Rise threshold (2B)
G_DIRTY     EQU $DD1C       ; 1 = rebuild & blit PNT
HUD_DIRTY   EQU $DD1D       ; 1 = redraw numeric HUD
G_FLASH_TMR EQU $DD1E       ; Columns flash countdown / Gunpey LIT countdown
G_EXTRA1    EQU $DD1F       ; Columns next magic threshold / Gunpey LIT count
G_EXTRA2    EQU $DD20       ; Columns max chain / Gunpey branch bonus
G_DANGER    EQU $DD21       ; Gunpey danger timer

; Active Piece (Columns) / Cursor (Gunpey)
P_X         EQU $DD22
P_Y         EQU $DD23
P_G0        EQU $DD24       ; Top gem
P_G1        EQU $DD25       ; Mid gem
P_G2        EQU $DD26       ; Bot gem
N_G0        EQU $DD27       ; Next top
N_G1        EQU $DD28       ; Next mid
N_G2        EQU $DD29       ; Next bot

; PSG
SFX_TMR     EQU $DD2C
SFX_TYPE    EQU $DD2D
BGM_TMR     EQU $DD2E
BGM_IDX     EQU $DD2F

; 16-Byte Zero-Drop Typewriter Log (panel x 0..127, y 0..191)
TW_ACTIVE   EQU $DD30
TW_IDX      EQU $DD31
TW_X        EQU $DD32
TW_Y        EQU $DD33
TW_TMR      EQU $DD34
LOG_BUF_0   EQU $DD38       ; 30B
LOG_BUF_1   EQU $DD56       ; 30B
LOG_BUF_2   EQU $DD74       ; 30B

TMP_0       EQU $DE00
TMP_1       EQU $DE01
TMP_2       EQU $DE02
TMP_3       EQU $DE03
TMP_4       EQU $DE04
TMP_5       EQU $DE05
TMP_6       EQU $DE06
TMP_7       EQU $DE07
NUM_STR     EQU $DE10

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI
    LD A, 2
    CALL CHGMOD
    DI
    LD B, $02
    LD C, 0
    CALL VDP_WR_REG
    LD B, $E0               ; SCREEN 2, Display ON, 8x8 sprites (unused)
    LD C, 1
    CALL VDP_WR_REG
    LD B, $06
    LD C, 2
    CALL VDP_WR_REG
    LD B, $FF
    LD C, 3
    CALL VDP_WR_REG
    LD B, $03
    LD C, 4
    CALL VDP_WR_REG
    LD B, $36
    LD C, 5
    CALL VDP_WR_REG
    LD B, $07
    LD C, 6
    CALL VDP_WR_REG
    LD B, $01
    LD C, 7
    CALL VDP_WR_REG
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    ; Load Columns playfield tiles 0..127 (1024B) into ALL 3 BANKS
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1024
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 1024
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL COL_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL COL_RENDER_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL COL_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL COL_UPDATE
    CALL PSG_UPDATE
    JP MAIN_LOOP

MOD6:
    CP 6
    RET C
    SUB 6
    JR MOD6

RAND_GEM:
    CALL NEXT_RNG
    CALL MOD6
    INC A                   ; 1..6
    RET

COL_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00D0
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 65               ; 6x11 = 66 cells
    LD (HL), 0
    LDIR
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 65
    LD (HL), 0
    LDIR
    LD A, $5A
    LD (V_RNG), A
    LD A, 1
    LD (G_STAT2), A         ; LEVEL = 1
    LD A, 34
    LD (G_SPEED), A
    LD A, 24
    LD (G_EXTRA1), A        ; Next Magic Jewel at 24 jewels

    CALL COL_GEN_NEXT
    CALL COL_SPAWN
    CALL COL_INIT_SIDE_PANEL
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

COL_GEN_NEXT:
    ; Check if Magic Jewel milestone reached
    LD HL, (G_STAT1)
    LD A, (G_EXTRA1)
    LD E, A
    LD A, H
    OR A
    JR NZ, .do_mag
    LD A, L
    CP E
    JR C, .gen_norm
.do_mag:
    LD A, (G_EXTRA1)
    ADD A, 24
    LD (G_EXTRA1), A
    LD A, 7
    LD (N_G0), A
    LD (N_G1), A
    LD (N_G2), A
    RET
.gen_norm:
    CALL RAND_GEM
    LD (N_G0), A
    CALL RAND_GEM
    LD (N_G1), A
    CALL RAND_GEM
    LD (N_G2), A
    RET

COL_SPAWN:
    LD A, (N_G0)
    LD (P_G0), A
    LD A, (N_G1)
    LD (P_G1), A
    LD A, (N_G2)
    LD (P_G2), A
    CALL COL_GEN_NEXT
    LD A, 2                 ; center-left col (0..5)
    LD (P_X), A
    LD A, 2                 ; bottom gem at row 2 (top=0, mid=1, bot=2)
    LD (P_Y), A
    ; Check spawn collision at (2, 0..2) -> board reset if full
    LD A, (RAM_BOARD + 2)
    OR A
    JR NZ, .reset_b
    LD A, (RAM_BOARD + 8)
    OR A
    JR NZ, .reset_b
    LD A, (RAM_BOARD + 14)
    OR A
    JR Z, .sp_ok
.reset_b:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 65
    LD (HL), 0
    LDIR
    LD HL, MSG_RESET
    CALL LOG_PUSH
.sp_ok:
    LD A, (P_G2)
    CP 7
    JR NZ, .sp_end
    LD A, 5
    CALL PLAY_SFX
    LD HL, MSG_MAGIC
    CALL LOG_PUSH
.sp_end:
    LD A, 1
    LD (G_DIRTY), A
    RET

; Side Panel Layout (cols 16..31 -> panel x 0..127, y 0..191)
COL_INIT_SIDE_PANEL:
    CALL SIDE16_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + $0400
    LD BC, 1024
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + $0400
    LD BC, 1024
    CALL VDP_FILLVM
    EI

    ; Row 1: Title White + [60FPS] Cyan
    LD A, 1
    LD B, 0
    LD D, 11
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 1
    LD B, 11
    LD D, 5
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 3: NEXT Yellow (cols 0..6) & SCORE Cyan (cols 7..15)
    LD A, 3
    LD B, 0
    LD D, 7
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 3
    LD B, 7
    LD D, 9
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Rows 4, 7, 10 right side: Numeric Values Yellow
    LD A, 4
    LD B, 7
    LD D, 9
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 6
    LD B, 7
    LD D, 9
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 7
    LD B, 7
    LD D, 9
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 9
    LD B, 7
    LD D, 9
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 10
    LD B, 7
    LD D, 9
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 13: CONTROLS Cyan
    LD A, 13
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 18: TEMPLE LOG Cyan
    LD A, 18
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 21: Active typewriter line White
    LD A, 21
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL

    ; Dividers
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 19
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 99
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 139
    CALL SIDE16_DRAW_HLINE

    ; Static strings
    LD HL, STR_TITLE
    LD B, 6
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_FPS
    LD B, 90
    LD C, 9
    CALL SIDE16_DRAW_STR

    LD HL, STR_NEXT
    LD B, 14
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_SCORE
    LD B, 60
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_JEWELS
    LD B, 60
    LD C, 49
    CALL SIDE16_DRAW_STR
    LD HL, STR_LVLCHN
    LD B, 60
    LD C, 73
    CALL SIDE16_DRAW_STR

    LD HL, STR_CTRL
    LD B, 6
    LD C, 105
    CALL SIDE16_DRAW_STR
    LD HL, STR_K1
    LD B, 6
    LD C, 116
    CALL SIDE16_DRAW_STR
    LD HL, STR_K2
    LD B, 6
    LD C, 126
    CALL SIDE16_DRAW_STR

    LD HL, STR_LOGHDR
    LD B, 6
    LD C, 145
    CALL SIDE16_DRAW_STR

    CALL SIDE16_UPLOAD_ALL
    RET

COL_DRAW_HUD_STATS:
    ; Clear Score (row 4), Jewels (row 7), Level/Chain (row 10) on right half (cols 7..15)
    LD B, 7
    LD D, 9
    LD C, 32
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 7
    LD D, 9
    LD C, 56
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 7
    LD D, 9
    LD C, 80
    LD E, 8
    CALL SIDE16_CLEAR_RECT

    LD HL, (G_SCORE)
    CALL FMT_DEC5_ZERO
    LD HL, NUM_STR
    LD B, 60
    LD C, 33
    CALL SIDE16_DRAW_STR

    LD HL, (G_STAT1)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 60
    LD C, 57
    CALL SIDE16_DRAW_STR

    LD A, (G_STAT2)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 60
    LD C, 81
    CALL SIDE16_DRAW_STR

    LD HL, STR_SEP
    LD B, 78
    LD C, 81
    CALL SIDE16_DRAW_STR

    LD A, (G_EXTRA2)
    INC A                   ; Display max chain (min 1X)
    CALL FMT_DEC2
    LD HL, NUM_STR + 1      ; 1 digit
    LD B, 92
    LD C, 81
    CALL SIDE16_DRAW_STR
    LD HL, STR_X
    LD B, 98
    LD C, 81
    CALL SIDE16_DRAW_STR

    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    RET

; Helper: Board offset = row*6 + col (row in A, col in C) -> HL
COL_CELL_PTR:
    LD H, A
    ADD A, A                ; *2
    ADD A, H                ; *3
    ADD A, A                ; *6
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    RET

; Check if pillar fits at (P_X, P_Y) -> Z if fits, NZ if blocked
COL_CHECK_FIT:
    LD A, (P_X)
    CP 6
    JR NC, .cf_no
    LD C, A
    LD A, (P_Y)
    CP 11
    JR NC, .cf_no
    ; Check P_Y, P_Y-1, P_Y-2 (if >= 0)
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR NZ, .cf_no
    LD A, (P_Y)
    OR A
    JR Z, .cf_ok
    DEC A
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR NZ, .cf_no
    LD A, (P_Y)
    CP 2
    JR C, .cf_ok
    SUB 2
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR NZ, .cf_no
.cf_ok:
    XOR A
    RET
.cf_no:
    OR 1
    RET

COL_UPDATE:
    LD A, (G_STATE)
    OR A
    JP NZ, COL_UPDATE_FLASH

    ; Cycle jewels on Z / SPACE / UP edge
    LD A, (V_KEY_A)
    LD B, A
    LD A, (V_KEY_U)
    OR B
    LD B, A
    LD A, (V_KEY_A_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_A_O), A
    LD A, C
    OR A
    JR Z, .chk_drop
    ; Cycle: G2 -> G0, G0 -> G1, G1 -> G2
    LD A, (P_G2)
    LD B, A
    LD A, (P_G1)
    LD (P_G2), A
    LD A, (P_G0)
    LD (P_G1), A
    LD A, B
    LD (P_G0), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.chk_drop:
    LD A, (V_KEY_B)
    LD B, A
    LD A, (V_KEY_B_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_B_O), A
    LD A, C
    OR A
    JR Z, .chk_lr
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL COL_CHECK_FIT
    JR Z, .hd_lp
    LD HL, P_Y
    DEC (HL)
    JP COL_LOCK_PILLAR

.chk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .nl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mvl
    CP 8
    JR C, .chk_r
    AND 3
    JR NZ, .chk_r
.mvl:
    LD HL, P_X
    DEC (HL)
    CALL COL_CHECK_FIT
    JR Z, .mlo
    LD HL, P_X
    INC (HL)
    JR .chk_r
.mlo:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_r
.nl:
    XOR A
    LD (V_DAS_L), A

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .nr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mvr
    CP 8
    JR C, .chk_g
    AND 3
    JR NZ, .chk_g
.mvr:
    LD HL, P_X
    INC (HL)
    CALL COL_CHECK_FIT
    JR Z, .mro
    LD HL, P_X
    DEC (HL)
    JR .chk_g
.mro:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_g
.nr:
    XOR A
    LD (V_DAS_R), A

.chk_g:
    LD HL, G_TIMER
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_SPEED)
    JR Z, .cgc
    LD A, 3
.cgc:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL COL_CHECK_FIT
    JR Z, .gro
    LD HL, P_Y
    DEC (HL)
    JP COL_LOCK_PILLAR
.gro:
    LD A, 1
    LD (G_DIRTY), A
    RET

COL_LOCK_PILLAR:
    ; Write P_G2 at (P_X, P_Y), P_G1 at (P_X, P_Y-1), P_G0 at (P_X, P_Y-2)
    LD A, (P_X)
    LD C, A
    LD A, (P_Y)
    CALL COL_CELL_PTR
    LD A, (P_G2)
    LD (HL), A
    LD A, (P_Y)
    OR A
    JR Z, .lk_chk
    DEC A
    CALL COL_CELL_PTR
    LD A, (P_G1)
    LD (HL), A
    LD A, (P_Y)
    CP 2
    JR C, .lk_chk
    SUB 2
    CALL COL_CELL_PTR
    LD A, (P_G0)
    LD (HL), A

.lk_chk:
    XOR A
    LD (G_STAT3), A         ; current chain = 0
    ; Check Magic Jewel!
    LD A, (P_G2)
    CP 7
    JR NZ, .norm_m
    CALL COL_DO_MAGIC_MARK
    LD A, 1
    LD (G_STAT3), A
    LD (G_STATE), A
    LD A, 24
    LD (G_FLASH_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD HL, MSG_MAGCLR
    CALL LOG_PUSH
    RET

.norm_m:
    CALL COL_FIND_MATCHES
    OR A
    JR Z, .no_m
    LD A, 1
    LD (G_STAT3), A
    LD (G_STATE), A
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD HL, MSG_MATCH
    CALL LOG_PUSH
    RET
.no_m:
    LD A, 2
    CALL PLAY_SFX
    CALL COL_SPAWN
    RET

; Mark all Magic Jewels (7) + all gems matching the color directly below (P_X, P_Y+1)
COL_DO_MAGIC_MARK:
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 65
    LD (HL), 0
    LDIR
    ; Determine target color below P_Y
    LD A, (P_Y)
    CP 10
    JR NC, .mg_flr
    INC A
    LD C, A
    LD A, (P_X)
    LD B, A
    LD A, C
    LD C, B
    CALL COL_CELL_PTR
    LD A, (HL)
    JR .mg_have
.mg_flr:
    LD A, 1                 ; default Ruby if landed on floor
.mg_have:
    LD (TMP_0), A
    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 66
.mg_lp:
    LD A, (HL)
    CP 7
    JR Z, .mg_hit
    LD C, A
    LD A, (TMP_0)
    OR A
    JR Z, .mg_nx
    CP C
    JR NZ, .mg_nx
.mg_hit:
    LD A, 1
    LD (DE), A
.mg_nx:
    INC HL
    INC DE
    DJNZ .mg_lp
    RET

; Flash -> Clear -> Gravity -> Re-Check Cascade Chain!
COL_UPDATE_FLASH:
    LD HL, G_FLASH_TMR
    DEC (HL)
    LD A, (HL)
    AND 3
    JR NZ, .fl_chk
    LD A, 1
    LD (G_DIRTY), A         ; toggle sparkle phase every 4 frames
.fl_chk:
    LD A, (G_FLASH_TMR)
    OR A
    RET NZ

    ; Clear all marked cells and count them -> TMP_1
    XOR A
    LD (TMP_1), A
    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 66
.cl_lp:
    LD A, (DE)
    OR A
    JR Z, .cl_nx
    XOR A
    LD (HL), A
    LD (DE), A
    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
.cl_nx:
    INC HL
    INC DE
    DJNZ .cl_lp

    ; Update Jewels count & Score += count * 3 * chain (in 10pt units -> 30pt per gem * chain)
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, (G_STAT1)
    ADD HL, DE
    LD (G_STAT1), HL
    ; Level = 1 + (jewels / 20), speed = max(10, 36 - level*2)
    LD A, L
    LD B, 1
.lv_lp:
    CP 20
    JR C, .lv_dn
    SUB 20
    INC B
    JR .lv_lp
.lv_dn:
    LD A, B
    LD (G_STAT2), A
    ADD A, A
    LD B, A
    LD A, 36
    SUB B
    CP 10
    JR NC, .sp_st
    LD A, 10
.sp_st:
    LD (G_SPEED), A

    ; Score bonus = TMP_1 * 3 * G_STAT3
    LD A, (TMP_1)
    LD E, A
    ADD A, A
    ADD A, E                ; count * 3
    LD E, A
    LD D, 0
    LD A, (G_STAT3)
    LD B, A
    LD HL, (G_SCORE)
.sc_lp:
    ADD HL, DE
    DJNZ .sc_lp
    LD (G_SCORE), HL

    ; Track Peak Chain
    LD A, (G_STAT3)
    DEC A
    LD B, A
    LD A, (G_EXTRA2)
    CP B
    JR NC, .grav_go
    LD A, B
    LD (G_EXTRA2), A

.grav_go:
    CALL COL_GRAVITY
    LD A, 1
    LD (HUD_DIRTY), A
    LD (G_DIRTY), A

    ; Re-check matches for Cascade Chain!
    CALL COL_FIND_MATCHES
    OR A
    JR Z, .end_fl
    LD HL, G_STAT3
    INC (HL)
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CHAIN
    CALL LOG_PUSH
    RET
.end_fl:
    XOR A
    LD (G_STATE), A
    CALL COL_SPAWN
    RET

; Column-by-column gravity compaction (6 cols x 11 rows)
COL_GRAVITY:
    LD C, 0                 ; col 0..5
.gr_col:
    LD D, 10                ; write_row = 10 down to 0
    LD E, 10                ; read_row  = 10 down to 0
.gr_rd:
    LD A, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .gr_sk
    LD B, A
    LD A, D
    CP E
    JR Z, .gr_mv
    CALL COL_CELL_PTR
    LD (HL), B
    LD A, E
    CALL COL_CELL_PTR
    LD (HL), 0
.gr_mv:
    DEC D
.gr_sk:
    LD A, E
    OR A
    JR Z, .gr_nc
    DEC E
    JR .gr_rd
.gr_nc:
    INC C
    LD A, C
    CP 6
    JR C, .gr_col
    RET

; 4-Axis (H, V, Diag \, Diag /) 3-in-a-row Match Finder on 6x11 Board
; Returns A = 1 if any match found, 0 otherwise; populates RAM_MARK
COL_FIND_MATCHES:
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 65
    LD (HL), 0
    LDIR
    XOR A
    LD (TMP_0), A           ; found flag

    ; 1) Horizontal: rows 0..10, cols 0..3 (step +1)
    LD D, 0
.fh_r:
    LD E, 0
.fh_c:
    LD A, D
    LD C, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .fh_nc
    LD B, A
    INC HL
    CP (HL)
    JR NZ, .fh_nc
    INC HL
    CP (HL)
    JR NZ, .fh_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    DEC HL
    LD (HL), 1
    DEC HL
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.fh_nc:
    INC E
    LD A, E
    CP 4
    JR C, .fh_c
    INC D
    LD A, D
    CP 11
    JR C, .fh_r

    ; 2) Vertical: rows 0..8, cols 0..5 (step +6)
    LD D, 0
.fv_r:
    LD E, 0
.fv_c:
    LD A, D
    LD C, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .fv_nc
    LD B, A
    LD A, L
    ADD A, 6
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fv_nc
    LD A, L
    ADD A, 6
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fv_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    LD A, L
    SUB 6
    LD L, A
    LD (HL), 1
    SUB 6
    LD L, A
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.fv_nc:
    INC E
    LD A, E
    CP 6
    JR C, .fv_c
    INC D
    LD A, D
    CP 9
    JR C, .fv_r

    ; 3) Diagonal \ (down-right): rows 0..8, cols 0..3 (step +7)
    LD D, 0
.fd1_r:
    LD E, 0
.fd1_c:
    LD A, D
    LD C, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .fd1_nc
    LD B, A
    LD A, L
    ADD A, 7
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fd1_nc
    LD A, L
    ADD A, 7
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fd1_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    LD A, L
    SUB 7
    LD L, A
    LD (HL), 1
    SUB 7
    LD L, A
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.fd1_nc:
    INC E
    LD A, E
    CP 4
    JR C, .fd1_c
    INC D
    LD A, D
    CP 9
    JR C, .fd1_r

    ; 4) Diagonal / (down-left): rows 0..8, cols 2..5 (step +5)
    LD D, 0
.fd2_r:
    LD E, 2
.fd2_c:
    LD A, D
    LD C, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .fd2_nc
    LD B, A
    LD A, L
    ADD A, 5
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fd2_nc
    LD A, L
    ADD A, 5
    LD L, A
    LD A, (HL)
    CP B
    JR NZ, .fd2_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    LD A, L
    SUB 5
    LD L, A
    LD (HL), 1
    SUB 5
    LD L, A
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.fd2_nc:
    INC E
    LD A, E
    CP 6
    JR C, .fd2_c
    INC D
    LD A, D
    CP 9
    JR C, .fd2_r

    LD A, (TMP_0)
    RET

; Convert gem ID (1..7) in A -> base tile ID (20..44)
GEM_TO_TILE:
    DEC A
    ADD A, A
    ADD A, A                ; (gem-1)*4
    ADD A, 20
    RET

; Render Full 32x24 PNT Buffer
COL_RENDER_PNT:
    CALL FILL_PNT_SIDE16

    ; Row 0: Doric Capitals (cols 0-1 & 14-15) + Gold Frieze Cornice (cols 2..13)
    LD HL, RAM_PNT_BUF
    LD (HL), 4
    INC HL
    LD (HL), 5
    INC HL
    LD B, 12
.r0:
    LD (HL), 6
    INC HL
    DJNZ .r0
    LD (HL), 4
    INC HL
    LD (HL), 5

    ; Rows 1..22: Fluted Greek Marble Pillars (cols 0-1 & 14-15) + Well Grid Dots
    LD D, 1
.pil_lp:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF
    ADD HL, BC
    LD (HL), 2
    INC HL
    LD (HL), 3
    INC HL
    LD B, 12
.wg_lp:
    LD (HL), 1
    INC HL
    DJNZ .wg_lp
    LD (HL), 2
    INC HL
    LD (HL), 3
    INC D
    LD A, D
    CP 23
    JR C, .pil_lp

    ; Row 23: Pillar Bases (0-1 & 14-15) + Marble Plinth (2..13)
    LD HL, RAM_PNT_BUF + 23*32
    LD (HL), 8
    INC HL
    LD (HL), 9
    INC HL
    LD B, 12
.r23:
    LD (HL), 7
    INC HL
    DJNZ .r23
    LD (HL), 8
    INC HL
    LD (HL), 9

    ; Draw 6x11 Board Gems (each 16x16 at screen col=2+c*2, row=1+r*2)
    LD D, 0                 ; board row 0..10
.br_lp:
    LD E, 0                 ; board col 0..5
.bc_lp:
    PUSH DE
    LD A, D
    LD C, E
    CALL COL_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .bc_sk
    ; Check if flashing in STATE_FLASH
    LD B, A
    LD A, (G_STATE)
    OR A
    JR Z, .bc_gem
    LD H, RAM_MARK / 256
    LD A, (HL)
    OR A
    JR Z, .bc_gem
    LD A, (G_FLASH_TMR)
    AND 4
    LD A, 48
    JR Z, .bc_st
    LD A, 52
    JR .bc_st
.bc_gem:
    LD A, B
    CALL GEM_TO_TILE
.bc_st:
    LD C, D
    SLA C
    INC C                   ; screen row = 1 + r*2
    LD B, E
    SLA B
    INC B
    INC B                   ; screen col = 2 + c*2
    CALL STAMP_2X2
.bc_sk:
    POP DE
    INC E
    LD A, E
    CP 6
    JR C, .bc_lp
    INC D
    LD A, D
    CP 11
    JR C, .br_lp

    ; Draw Active Falling 3-Gem Pillar (only in STATE_PLAY)
    LD A, (G_STATE)
    OR A
    JR NZ, .draw_next
    LD A, (P_X)
    ADD A, A
    ADD A, 2
    LD (TMP_6), A           ; screen col
    ; Bottom gem at P_Y
    LD A, (P_Y)
    CP 11
    JR NC, .ap1
    ADD A, A
    INC A
    LD C, A
    LD A, (TMP_6)
    LD B, A
    LD A, (P_G2)
    CALL GEM_TO_TILE
    CALL STAMP_2X2
.ap1:
    LD A, (P_Y)
    OR A
    JR Z, .draw_next
    DEC A
    ADD A, A
    INC A
    LD C, A
    LD A, (TMP_6)
    LD B, A
    LD A, (P_G1)
    CALL GEM_TO_TILE
    CALL STAMP_2X2
    LD A, (P_Y)
    CP 2
    JR C, .draw_next
    SUB 2
    ADD A, A
    INC A
    LD C, A
    LD A, (TMP_6)
    LD B, A
    LD A, (P_G0)
    CALL GEM_TO_TILE
    CALL STAMP_2X2

.draw_next:
    ; Overlay Golden Framed 16x16 NEXT Pedestal in Right Panel (cols 17..20, rows 4..11)
    LD HL, RAM_PNT_BUF + 4*32 + 17
    LD (HL), 16
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 17
    LD D, 5
.nx_fr:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 17
    ADD HL, BC
    LD (HL), 15
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 15
    INC D
    LD A, D
    CP 11
    JR C, .nx_fr
    LD HL, RAM_PNT_BUF + 11*32 + 17
    LD (HL), 18
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 19

    ; Stamp 3 FULL 16x16 NEXT Jewels at col 18, rows 5, 7, 9
    LD A, (N_G0)
    CALL GEM_TO_TILE
    LD B, 18
    LD C, 5
    CALL STAMP_2X2
    LD A, (N_G1)
    CALL GEM_TO_TILE
    LD B, 18
    LD C, 7
    CALL STAMP_2X2
    LD A, (N_G2)
    CALL GEM_TO_TILE
    LD B, 18
    LD C, 9
    CALL STAMP_2X2
    RET


MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD HL, EXPTBL
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    BIT 7, C
    JR Z, .de
    LD HL, SLTTBL
    LD A, C
    AND $03
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    AND $0C
    OR C
    LD C, A
.de:
    LD A, C
    LD H, $80
    CALL ENASLT
    RET

VDP_WR_REG:
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

VDP_SET_WR:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    OR $40
    OUT (VDP_CTRL), A
    RET

VDP_LDIRVM:
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
.lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

VDP_FILLVM:
    LD D, A
    CALL VDP_SET_WR
.lp:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    RET

NEXT_RNG:
    LD A, (V_RNG)
    OR A
    JR NZ, .r1
    LD A, $A7
.r1:
    SRL A
    JR NC, .r2
    XOR $B8
.r2:
    LD (V_RNG), A
    RET

; Read full directional + Z/SPACE (A) + X (B) inputs
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_A), A
    LD (V_KEY_B), A

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_A), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_A), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_B), A
.nx:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 5
    JR Z, .jd
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_A), A
.jt2:
    LD A, 2
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_B), A
    RET

; ============================================================================
; 16-COL (128x192px) 3-BANK SIDE-PANEL BITMAP CANVAS (tiles 128..255)
; Screen cols 16..31 map to panel_x 0..127, panel_y 0..191
; ============================================================================

; Compute RAM address for (B = panel_x 0..127, C = panel_y 0..191) -> HL
; tile_id = 128 + ((C & $38) << 1) + (B >> 3)
SIDE16_CALC_ADDR:
    LD A, C
    AND $38                 ; row_in_bank * 8 (0..56)
    ADD A, A                ; row_in_bank * 16 (0..112)
    OR $80                  ; + 128 (128..240)
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F                 ; tile_col (0..15)
    ADD A, E                ; tile_id (128..255)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0400..$07F8)
    LD A, C
    AND 7
    OR L
    LD L, A                 ; + line_in_tile
    LD A, C
    AND $C0                 ; bank << 6
    RRCA
    RRCA
    RRCA                    ; bank * 8 ($00, $08, $10)
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

SIDE16_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0400
    LD DE, RAM_PGT_MIR + $0401
    LD BC, 1023
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0C00
    LD DE, RAM_PGT_MIR + $0C01
    LD BC, 1023
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1400
    LD DE, RAM_PGT_MIR + $1401
    LD BC, 1023
    LD (HL), 0
    LDIR
    RET

SIDE16_UPLOAD_ALL:
    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    LD A, 2
    CALL SIDE16_UPLOAD_BANK
    RET

; Upload 1 bank (A = 0, 1, or 2) of side-panel PGT (tiles 128..255 = 4x256B = 1024B)
SIDE16_UPLOAD_BANK:
    ADD A, A
    ADD A, A
    ADD A, A                ; bank * 8 ($00, $08, $10)
    LD D, A
    ADD A, $04              ; VRAM_H = $04, $0C, $14
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 4
    LD H, A
    LD L, 0
    LD C, VDP_DATA
    LD D, 4                 ; 4 * 256 = 1024B
.ub_lp:
    LD B, 0
    OTIR
    DEC D
    JR NZ, .ub_lp
    EI
    RET

; Clear rect: B = start_col (0..15), D = num_cols, C = start_y (0..191), E = height_px
SIDE16_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE16_CALC_ADDR
    LD B, D
    LD DE, 8
.scr_x:
    LD (HL), 0
    ADD HL, DE
    DJNZ .scr_x
    POP DE
    POP BC
    INC C
    DEC E
    JR NZ, .scr_y
    RET

; Draw horizontal 1px line: B = start_col (0..15), D = num_cols, C = y, A = pattern
SIDE16_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE16_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl_lp:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl_lp
    RET

; Set VRAM PCT color for row A (0..23), start_col B (0..15), num_cols D (1..16), color E
SIDE16_SET_ROW_COL:
    PUSH DE
    LD C, A
    AND 7                   ; row_in_bank 0..7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; * 16
    OR $80                  ; + 128
    ADD A, B                ; first tile_id
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0400..$07F8)
    LD A, C
    AND $18                 ; bank * 8 ($00, $08, $10)
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A
    POP DE                  ; D = num_cols (1..16), E = color
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A                ; num_cols * 8 (8..128)
    LD C, A
    LD B, 0
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

SIDE16_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE16_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE16_DRAW_STR

; Plot 1 slim-font char A at panel (B = x 0..127, C = y 0..191), advance B
SIDE16_PLOT_CHAR:
    SUB 32
    JR NC, .o1
    XOR A
.o1:
    CP 64
    JR C, .o2
    XOR A
.o2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, B
    CP 122
    JR NC, .sd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.sr:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .shd
    LD E, A
.shl:
    SRL H
    RR L
    DEC E
    JR NZ, .shl
.shd:
    PUSH HL
    CALL SIDE16_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 120
    JR NC, .nr2
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .sr
    POP BC
.sd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

SIDE16_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE16_CALC_ADDR
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    POP HL
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 30
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 30
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 29
.lsc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .lsc
    XOR A
    LD (DE), A
    RET

; 3-Line Typewriter Log in Bank 2 Side Panel (rows 19, 20, 21 -> y=153, 162, 171)
LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 0
    LD D, 16
    LD C, 152
    LD E, 32
    CALL SIDE16_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 153
    CALL SIDE16_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 161
    CALL SIDE16_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 6
    LD C, 169
    CALL SIDE16_DRAW_STR
    LD A, 2
    CALL SIDE16_UPLOAD_BANK
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD B, 0
    LD D, 16
    LD C, 152
    LD E, 32
    CALL SIDE16_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 153
    CALL SIDE16_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 161
    CALL SIDE16_DRAW_STR
    LD A, 2
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 6
    LD (TW_X), A
    LD A, 169
    LD (TW_Y), A
    RET

LOG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ
    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_2
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE16_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE16_UPLOAD_16B
    POP AF
    CP ' '
    RET Z
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, 6
    CALL PLAY_SFX
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
    RET

; Format 16-bit HL into 5-digit decimal + trailing '0' (for 10pt score) -> NUM_STR
FMT_DEC5_ZERO:
    LD IX, NUM_STR
    LD DE, 10000
    CALL .fd_dig
    LD DE, 1000
    CALL .fd_dig
    LD DE, 100
    CALL .fd_dig
    LD DE, 10
    CALL .fd_dig
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), '0'
    LD (IX+2), 0
    RET
.fd_dig:
    LD B, '0'
.fd_lp:
    OR A
    SBC HL, DE
    JR C, .fd_ov
    INC B
    JR .fd_lp
.fd_ov:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

FMT_DEC3:
    LD IX, NUM_STR
    LD DE, 100
    CALL .f3_d
    LD DE, 10
    CALL .f3_d
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    RET
.f3_d:
    LD B, '0'
.f3_l:
    OR A
    SBC HL, DE
    JR C, .f3_o
    INC B
    JR .f3_l
.f3_o:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

FMT_DEC2:
    LD B, '0'
.f2: CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

; Fill right 16 cols (cols 16..31) of RAM_PNT_BUF with side panel tiles 128..255
FILL_PNT_SIDE16:
    LD HL, RAM_PNT_BUF
    LD D, 0
.fp_r:
    XOR A
    LD B, 16
.fp_l:
    LD (HL), A
    INC HL
    DJNZ .fp_l
    LD A, D
    AND 7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR $80
    LD B, 16
.fp_rt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_rt
    INC D
    LD A, D
    CP 24
    JR C, .fp_r
    RET

; Stamp 2x2 (16x16) block starting at base tile A into RAM_PNT_BUF at (col=B, row=C)
STAMP_2X2:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row * 32
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A              ; TL
    INC HL
    INC A
    LD (HL), A              ; TR
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A              ; BL
    INC HL
    INC A
    LD (HL), A              ; BR
    RET

PSG_OUT:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

; SFX types: 1=cycle/swap, 2=lock/rise, 3=match/clear, 4=chain/branch, 5=magic/danger, 6=typewriter
PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    JR Z, .stw
    CP 4
    JR Z, .sch
    CP 3
    JR Z, .scl
    LD A, 7
    LD (SFX_TMR), A
    RET
.sch:
    LD A, 16
    LD (SFX_TMR), A
    RET
.scl:
    LD A, 12
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

PSG_UPDATE:
    ; Subtle baroque/circuit pulse BGM on Ch.A
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0F
    JR NZ, .bd
    LD A, (BGM_IDX)
    INC A
    AND 7
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 4
    CALL PSG_OUT
    JR .su
.bd:
    CP 10
    JR NZ, .su
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.su:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD C, A                 ; remaining timer for pitch sweep
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    CP 5
    JP Z, .s5
    ; Type 2: lock/rise thud
    LD A, 4
    LD E, $78
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s1: ; crisp cycle/swap chime
    LD A, 4
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; sparkling match/clear rising arpeggio
    LD A, C
    ADD A, A
    ADD A, $18
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4: ; chain / branch fanfare
    LD A, C
    ADD A, $12
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s5: ; magic / danger alert
    LD A, C
    AND 2
    LD E, $50
    JR Z, .s5o
    LD E, $30
.s5o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s6: ; typewriter click
    LD A, 4
    LD E, $28
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

BGM_NOTES:
    DB $97, $7E, $71, $64, $71, $7E, $8E, $AA


STR_TITLE:  DB "COLUMNS 16X16", 0
STR_FPS:    DB "[60FPS]", 0
STR_NEXT:   DB "NEXT", 0
STR_SCORE:  DB "SCORE", 0
STR_JEWELS: DB "JEWELS", 0
STR_LVLCHN: DB "LV / MAX", 0
STR_SEP:    DB "/", 0
STR_X:      DB "X", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R]MOVE [Z/U]CYC", 0
STR_K2:     DB "[D]SOFT   [X]DROP", 0
STR_LOGHDR: DB "TEMPLE LOG", 0

MSG_B1:     DB "> 6X11 TEMPLE READY", 0
MSG_B2:     DB "> MATCH 3 ANY AXIS!", 0
MSG_B3:     DB "> MAGIC AT 24 GEMS!", 0
MSG_MATCH:  DB "> JEWEL MATCH! +30", 0
MSG_CHAIN:  DB "> CASCADE CHAIN!!", 0
MSG_MAGIC:  DB "> MAGIC JEWEL HERE!", 0
MSG_MAGCLR: DB "> PRISM BURST CLEAR!", 0
MSG_RESET:  DB "> TEMPLE FULL! RESET", 0

    ORG $6800
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/col_gun_assets/col_pgt.bin"
DATA_PCT:
    INCBIN "build/col_gun_assets/col_pct.bin"
