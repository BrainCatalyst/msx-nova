; PJ06 PUYO PUYO 16x16 COMPLETE EDITION (5 Colors, Slender Necks, Title, CW/CCW, Lock Delay, All-Clear)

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


; Puyo Complete Edition variables ($DD2A..$DD37 & $DD92..$DDF0)
P_ROT       EQU $DD2A       ; 0=SUB top, 1=SUB right, 2=SUB bot, 3=SUB left
N2_G0       EQU $DD2B       ; Next-2 Axis (N2_G1 uses P_G2)

; Mode & Config (persisted across games in $DD98..$DDBF)
G_MODE      EQU $DD98       ; 0=TITLE, 1=PLAY, 2=PAUSE, 3=OVER
CFG_COLORS  EQU $DD99       ; 3, 4, or 5 (default 4)
CFG_SPEED   EQU $DD9A       ; 0=LV1, 1=LV3, 2=LV5
CFG_OJAMA   EQU $DD9B       ; 0=OFF, 1=ON
MENU_CUR    EQU $DD9C       ; 0=COLORS, 1=SPEED, 2=OJAMA
G_LOCK_TMR  EQU $DD9D       ; 12-frame lock grace delay
G_OJ_CNT    EQU $DD9E       ; Drops since last chain (for OJAMA ON)
G_ALLCLR    EQU $DD9F       ; All-Clear count
HI_SCORE    EQU $DDA0       ; 2B persistent high score (10pt units)
HI_CHAIN    EQU $DDA2       ; 1B persistent best chain

; Extra Key States (CCW, Pause, ESC)
V_KEY_CCW   EQU $DDA4
V_KEY_CCW_O EQU $DDA5
V_KEY_P     EQU $DDA6
V_KEY_P_O   EQU $DDA7
V_KEY_ESC   EQU $DDA8
V_KEY_ESC_O EQU $DDA9
V_KEY_U_O   EQU $DDAA
V_KEY_D_O   EQU $DDAB
V_KEY_L_O   EQU $DDAC
V_KEY_R_O   EQU $DDAD
G_BGM_STEP  EQU $DDAE       ; 0..15 melody step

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
    LD B, $E0               ; SCREEN 2, Display ON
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

    ; Load Puyo Complete tiles 0..127 (1024B) into ALL 3 BANKS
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

    ; Cold boot defaults (preserved across restarts!)
    XOR A
    LD (HI_SCORE), A
    LD (HI_SCORE + 1), A
    LD (HI_CHAIN), A
    LD (CFG_SPEED), A       ; LV 1
    LD (CFG_OJAMA), A       ; OJAMA OFF
    LD (MENU_CUR), A
    LD A, 4
    LD (CFG_COLORS), A      ; 4 COLORS (Standard)
    LD A, $4B
    LD (V_RNG), A

    CALL ENTER_TITLE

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
    CALL PUYO_RENDER_PNT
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
    LD A, (G_MODE)
    OR A
    JR Z, .hud_t
    CALL PUYO_DRAW_HUD_STATS
    JR .no_hud
.hud_t:
    CALL TITLE_DRAW_PANEL
.no_hud:

    CALL READ_INPUT
    CALL READ_EXTRA_KEYS

    LD A, (G_MODE)
    OR A
    JR Z, .m_title
    CP 1
    JR Z, .m_play
    CP 2
    JR Z, .m_pause
    CALL OVER_UPDATE
    JR .m_snd
.m_title:
    CALL TITLE_UPDATE
    JR .m_snd
.m_play:
    CALL PUYO_UPDATE
    JR .m_snd
.m_pause:
    CALL PAUSE_UPDATE
.m_snd:
    CALL PUYO_PSG_UPDATE
    JP MAIN_LOOP

; Read extra MSX keys: C (row3 b0) / SHIFT (row6 b0) = CCW, P (row4 b5) = Pause, ESC (row7 b2)
READ_EXTRA_KEYS:
    XOR A
    LD (V_KEY_CCW), A
    LD (V_KEY_P), A
    LD (V_KEY_ESC), A
    LD A, 3
    CALL SNSMAT
    BIT 0, A                ; 'C'
    JR NZ, .rk1
    LD A, 1
    LD (V_KEY_CCW), A
.rk1:
    LD A, 6
    CALL SNSMAT
    BIT 0, A                ; 'SHIFT'
    JR NZ, .rk2
    LD A, 1
    LD (V_KEY_CCW), A
.rk2:
    LD A, 4
    CALL SNSMAT
    BIT 5, A                ; 'P'
    JR NZ, .rk3
    LD A, 1
    LD (V_KEY_P), A
.rk3:
    LD A, 7
    CALL SNSMAT
    BIT 2, A                ; 'ESC'
    RET NZ
    LD A, 1
    LD (V_KEY_ESC), A
    RET

; Edge-detect helper: input A=cur, HL=prev_addr -> returns A=1 on rising edge, else 0
EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Random Puyo in 1..CFG_COLORS (3, 4, or 5)
RAND_PUYO:
    CALL NEXT_RNG
    LD B, A
    LD A, (CFG_COLORS)
    LD C, A
    LD A, B
.rp_mod:
    CP C
    JR C, .rp_ok
    SUB C
    JR .rp_mod
.rp_ok:
    INC A
    RET

; ============================================================================
; STATE 0: INTERACTIVE TITLE & MODE SELECT SCREEN
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_STATE), A
    LD (TW_ACTIVE), A
    LD (V_KEY_A_O), A
    LD (V_KEY_B_O), A
    LD (V_KEY_U_O), A
    LD (V_KEY_D_O), A
    LD (V_KEY_L_O), A
    LD (V_KEY_R_O), A

    ; Populate left 6x12 castle board with a lively 5-color connected showcase!
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, TITLE_SHOWCASE
    LD DE, RAM_BOARD + 36   ; bottom 6 rows (rows 6..11 = 36 bytes)
    LD BC, 36
    LDIR

    ; Set up Title Side Panel Colors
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

    ; Row 1: White title + Cyan badge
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
    ; Row 3: HI-SCORE Cyan, Row 4: Yellow
    LD A, 3
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 4
    LD B, 0
    LD D, 16
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 7: MODE SELECT Cyan
    LD A, 7
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Rows 9, 11, 13: Menu rows (Yellow/White updated dynamically)
    LD A, 9
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 11
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    LD A, 13
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL
    ; Row 15: PRESS START Yellow
    LD A, 15
    LD B, 0
    LD D, 16
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 18: GUIDE Cyan, Row 21: White active log
    LD A, 18
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 21
    LD B, 0
    LD D, 16
    LD E, $F1
    CALL SIDE16_SET_ROW_COL

    ; Static Title chrome
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 19
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 49
    CALL SIDE16_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 14
    LD C, 137
    CALL SIDE16_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_FPS
    LD B, 90
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_HISCORE
    LD B, 6
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_BESTC
    LD B, 76
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_MODESEL
    LD B, 6
    LD C, 57
    CALL SIDE16_DRAW_STR
    LD HL, STR_START
    LD B, 10
    LD C, 121
    CALL SIDE16_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 6
    LD C, 145
    CALL SIDE16_DRAW_STR

    CALL TITLE_DRAW_PANEL
    LD HL, MSG_T1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_T2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_T3
    CALL LOG_PUSH
    LD A, 1
    LD (G_DIRTY), A
    RET

TITLE_DRAW_PANEL:
    ; Hi-Score & Best Chain (Row 4)
    LD B, 0
    LD D, 16
    LD C, 32
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD HL, (HI_SCORE)
    CALL FMT_DEC5_ZERO
    LD HL, NUM_STR
    LD B, 6
    LD C, 33
    CALL SIDE16_DRAW_STR
    LD A, (HI_CHAIN)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 76
    LD C, 33
    CALL SIDE16_DRAW_STR
    LD HL, STR_CHNX
    LD B, 88
    LD C, 33
    CALL SIDE16_DRAW_STR

    ; Clear Menu Rows (rows 9..13 -> y=72..111)
    LD B, 0
    LD D, 16
    LD C, 72
    LD E, 40
    CALL SIDE16_CLEAR_RECT

    ; Highlight selected menu row in Yellow ($B1), others White ($F1)
    LD A, (MENU_CUR)
    CP 0
    LD E, $F1
    JR NZ, .c0
    LD E, $B1
.c0:
    LD A, 9
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL
    LD A, (MENU_CUR)
    CP 1
    LD E, $F1
    JR NZ, .c1
    LD E, $B1
.c1:
    LD A, 11
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL
    LD A, (MENU_CUR)
    CP 2
    LD E, $F1
    JR NZ, .c2
    LD E, $B1
.c2:
    LD A, 13
    LD B, 0
    LD D, 16
    CALL SIDE16_SET_ROW_COL

    ; Draw '>' cursor arrow at selected row
    LD A, (MENU_CUR)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; *16
    ADD A, 73               ; 73, 89, 105
    LD C, A
    LD B, 4
    LD HL, STR_ARROW
    CALL SIDE16_DRAW_STR

    ; Option 0: COLORS
    LD A, (CFG_COLORS)
    CP 3
    LD HL, STR_OPT_C3
    JR Z, .dc0
    CP 5
    LD HL, STR_OPT_C5
    JR Z, .dc0
    LD HL, STR_OPT_C4
.dc0:
    LD B, 14
    LD C, 73
    CALL SIDE16_DRAW_STR

    ; Option 1: SPEED
    LD A, (CFG_SPEED)
    OR A
    LD HL, STR_OPT_S1
    JR Z, .dc1
    CP 1
    LD HL, STR_OPT_S3
    JR Z, .dc1
    LD HL, STR_OPT_S5
.dc1:
    LD B, 14
    LD C, 89
    CALL SIDE16_DRAW_STR

    ; Option 2: OJAMA
    LD A, (CFG_OJAMA)
    OR A
    LD HL, STR_OPT_O0
    JR Z, .dc2
    LD HL, STR_OPT_O1
.dc2:
    LD B, 14
    LD C, 105
    CALL SIDE16_DRAW_STR

    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    RET

TITLE_UPDATE:
    ; UP / DOWN moves menu cursor
    LD A, (V_KEY_U)
    LD HL, V_KEY_U_O
    CALL EDGE_KEY
    OR A
    JR Z, .tu_d
    LD A, (MENU_CUR)
    OR A
    JR NZ, .tu_u1
    LD A, 3
.tu_u1:
    DEC A
    LD (MENU_CUR), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_d:
    LD A, (V_KEY_D)
    LD HL, V_KEY_D_O
    CALL EDGE_KEY
    OR A
    JR Z, .tu_lr
    LD A, (MENU_CUR)
    INC A
    CP 3
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD (MENU_CUR), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_lr:
    LD A, (V_KEY_L)
    LD HL, V_KEY_L_O
    CALL EDGE_KEY
    LD D, A                 ; D=1 if LEFT pressed
    LD A, (V_KEY_R)
    LD HL, V_KEY_R_O
    CALL EDGE_KEY
    LD E, A                 ; E=1 if RIGHT pressed
    OR D
    JR Z, .tu_go
    ; Directional cycle selected option (D=LEFT dec, E=RIGHT inc)
    LD A, (MENU_CUR)
    OR A
    JR Z, .chg_c
    CP 1
    JR Z, .chg_s
    LD A, (CFG_OJAMA)
    XOR 1
    LD (CFG_OJAMA), A
    JR .chg_dn
.chg_c:
    LD A, (CFG_COLORS)
    BIT 0, D
    JR NZ, .cc_dec
    INC A
    CP 6
    JR C, .cc_ok
    LD A, 3
    JR .cc_ok
.cc_dec:
    DEC A
    CP 3
    JR NC, .cc_ok
    LD A, 5
.cc_ok:
    LD (CFG_COLORS), A
    JR .chg_dn
.chg_s:
    LD A, (CFG_SPEED)
    BIT 0, D
    JR NZ, .cs_dec
    INC A
    CP 3
    JR C, .cs_ok
    XOR A
    JR .cs_ok
.cs_dec:
    OR A
    JR NZ, .cs_d1
    LD A, 3
.cs_d1:
    DEC A
.cs_ok:
    LD (CFG_SPEED), A
.chg_dn:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_go:
    LD A, (V_KEY_A)
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 3
    CALL PLAY_SFX
    JP START_NEW_GAME

; ============================================================================
; START NEW GAME (STATE 1: PLAY)
; ============================================================================
START_NEW_GAME:
    ; Clear game-only variables ($DD10..$DD37), preserving HI_SCORE & CFG_*!
    LD HL, G_SCORE
    LD DE, G_SCORE + 1
    LD BC, 38
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    XOR A
    LD (G_LOCK_TMR), A
    LD (G_OJ_CNT), A
    LD (G_ALLCLR), A
    LD A, 1
    LD (G_MODE), A          ; PLAY!

    ; Starting stage & drop speed from CFG_SPEED (0->LV1/34F, 1->LV3/24F, 2->LV5/16F)
    LD A, (CFG_SPEED)
    OR A
    JR NZ, .sp1
    LD A, 1
    LD (G_STAT2), A
    LD A, 34
    JR .sp_set
.sp1:
    CP 1
    JR NZ, .sp2
    LD A, 3
    LD (G_STAT2), A
    LD A, 24
    JR .sp_set
.sp2:
    LD A, 5
    LD (G_STAT2), A
    LD A, 16
.sp_set:
    LD (G_SPEED), A

    ; Seed initial NEXT and NEXT2 pairs
    CALL RAND_PUYO
    LD (N_G0), A
    CALL RAND_PUYO
    LD (N_G1), A
    CALL RAND_PUYO
    LD (N2_G0), A
    CALL RAND_PUYO
    LD (P_G2), A

    CALL PUYO_INIT_PLAY_PANEL
    CALL PUYO_SPAWN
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

PUYO_SPAWN:
    LD A, (N_G0)
    LD (P_G0), A
    LD A, (N_G1)
    LD (P_G1), A
    LD A, (N2_G0)
    LD (N_G0), A
    LD A, (P_G2)
    LD (N_G1), A
    CALL RAND_PUYO
    LD (N2_G0), A
    CALL RAND_PUYO
    LD (P_G2), A

    LD A, 2
    LD (P_X), A
    LD A, 1
    LD (P_Y), A
    XOR A
    LD (P_ROT), A
    LD (G_LOCK_TMR), A

    ; Check spawn death at iconic Red 'X' cell (col=2, row=0) -> BATANKYU!
    LD A, (RAM_BOARD + 2)
    OR A
    JR Z, .sp_ok
    JP ENTER_GAME_OVER
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

ENTER_GAME_OVER:
    LD A, 3
    LD (G_MODE), A          ; STATE_OVER
    XOR A
    LD (G_STATE), A
    ; Update persistent HI_SCORE
    LD HL, (G_SCORE)
    LD DE, (HI_SCORE)
    OR A
    SBC HL, DE
    JR C, .go_hc
    LD HL, (G_SCORE)
    LD (HI_SCORE), HL
.go_hc:
    LD A, (G_EXTRA2)
    LD B, A
    LD A, (HI_CHAIN)
    CP B
    JR NC, .go_snd
    LD A, B
    LD (HI_CHAIN), A
.go_snd:
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_OVER1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_OVER2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_OVER3
    CALL LOG_PUSH
    RET

OVER_UPDATE:
    LD A, (V_KEY_A)
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    JR Z, .ov_b
    JP START_NEW_GAME
.ov_b:
    LD A, (V_KEY_B)
    LD HL, V_KEY_B_O
    CALL EDGE_KEY
    LD D, A
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    OR D
    RET Z
    JP ENTER_TITLE

PAUSE_UPDATE:
    LD A, (V_KEY_P)
    LD HL, V_KEY_P_O
    CALL EDGE_KEY
    OR A
    JR Z, .pu_e
    LD A, 1
    LD (G_MODE), A
    CALL PLAY_SFX
    LD HL, MSG_RESUME
    CALL LOG_PUSH
    RET
.pu_e:
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    RET Z
    JP ENTER_TITLE

; Play-mode Side Panel Chrome (cols 16..31 -> panel x 0..127, y 0..191)
PUYO_INIT_PLAY_PANEL:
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
    ; Row 3: NEXT Yellow (0..4), NEXT2 Cyan (5..9), SCORE Cyan (10..15)
    LD A, 3
    LD B, 0
    LD D, 5
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 3
    LD B, 5
    LD D, 11
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Right Stats (cols 10..15 -> x=80..127)
    LD A, 4
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 6
    LD B, 10
    LD D, 6
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 7
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    LD A, 9
    LD B, 10
    LD D, 6
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    LD A, 10
    LD B, 10
    LD D, 6
    LD E, $B1
    CALL SIDE16_SET_ROW_COL
    ; Row 11: STAGE + MODE badge Cyan/Yellow
    LD A, 11
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 13: CONTROLS Cyan
    LD A, 13
    LD B, 0
    LD D, 16
    LD E, $71
    CALL SIDE16_SET_ROW_COL
    ; Row 18: PUYO LOG Cyan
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
    LD B, 4
    LD C, 9
    CALL SIDE16_DRAW_STR
    LD HL, STR_FPS
    LD B, 90
    LD C, 9
    CALL SIDE16_DRAW_STR

    LD HL, STR_NEXT
    LD B, 12
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_NEXT2
    LD B, 44
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_SCORE
    LD B, 80
    LD C, 25
    CALL SIDE16_DRAW_STR
    LD HL, STR_POPPED
    LD B, 80
    LD C, 49
    CALL SIDE16_DRAW_STR
    LD HL, STR_MAXCHN
    LD B, 80
    LD C, 73
    CALL SIDE16_DRAW_STR
    LD HL, STR_STAGE
    LD B, 6
    LD C, 89
    CALL SIDE16_DRAW_STR

    ; Color count badge beside STAGE (e.g. "4C" / "5C" / "3C")
    LD A, (CFG_COLORS)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, 'C'
    LD (NUM_STR + 1), A
    LD A, 0
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    LD B, 56
    LD C, 89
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

PUYO_DRAW_HUD_STATS:
    LD B, 10
    LD D, 6
    LD C, 32
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 10
    LD D, 6
    LD C, 56
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 10
    LD D, 6
    LD C, 80
    LD E, 8
    CALL SIDE16_CLEAR_RECT
    LD B, 4
    LD D, 3
    LD C, 88
    LD E, 8
    CALL SIDE16_CLEAR_RECT

    LD HL, (G_SCORE)
    CALL FMT_DEC5_ZERO
    LD HL, NUM_STR
    LD B, 80
    LD C, 33
    CALL SIDE16_DRAW_STR

    LD HL, (G_STAT1)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 80
    LD C, 57
    CALL SIDE16_DRAW_STR

    LD A, (G_EXTRA2)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 80
    LD C, 81
    CALL SIDE16_DRAW_STR
    LD HL, STR_CHNX
    LD B, 92
    LD C, 81
    CALL SIDE16_DRAW_STR

    LD A, (G_STAT2)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 36
    LD C, 89
    CALL SIDE16_DRAW_STR

    LD A, 0
    CALL SIDE16_UPLOAD_BANK
    LD A, 1
    CALL SIDE16_UPLOAD_BANK
    RET

; Helper: Board ptr = row*6 + col (row in A, col in C) -> HL
PUYO_CELL_PTR:
    LD H, A
    ADD A, A
    ADD A, H
    ADD A, A
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    RET

; Compute SUB puyo coords from (P_X, P_Y, P_ROT) -> (B = sub_x, C = sub_y)
PUYO_GET_SUB:
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    LD A, (P_ROT)
    OR A
    JR NZ, .gs1
    DEC C                   ; ROT 0: above
    RET
.gs1:
    CP 1
    JR NZ, .gs2
    INC B                   ; ROT 1: right
    RET
.gs2:
    CP 2
    JR NZ, .gs3
    INC C                   ; ROT 2: below
    RET
.gs3:
    DEC B                   ; ROT 3: left
    RET

PUYO_CELL_OK:
    LD A, B
    CP 6
    JR NC, .co_no
    LD A, C
    CP $FF
    JR Z, .co_ok
    CP 12
    JR NC, .co_no
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR NZ, .co_no
.co_ok:
    XOR A
    RET
.co_no:
    OR 1
    RET

PUYO_CHECK_FIT:
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL PUYO_CELL_OK
    RET NZ
    CALL PUYO_GET_SUB
    CALL PUYO_CELL_OK
    RET

; Try rotating by delta A (+1 CW or +3 CCW) with Wall-Kick, Floor-Kick & Quick-Turn!
PUYO_TRY_ROTATE:
    LD (TMP_5), A           ; delta (+1 or +3)
    LD A, (P_ROT)
    LD (TMP_6), A           ; save old rot
    LD A, (P_X)
    LD (TMP_7), A           ; save old X
    LD A, (P_Y)
    LD (TMP_4), A           ; save old Y

    LD A, (TMP_6)
    LD B, A
    LD A, (TMP_5)
    ADD A, B
    AND 3
    LD (P_ROT), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Wall-kick left (-1)
    LD HL, P_X
    DEC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Wall-kick right (+1)
    LD A, (TMP_7)
    INC A
    LD (P_X), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Floor-kick up (-1)
    LD A, (TMP_7)
    LD (P_X), A
    LD A, (TMP_4)
    OR A
    JR Z, .rk_qt
    DEC A
    LD (P_Y), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
.rk_qt:
    ; Quick-Turn (flip 180 deg when squeezed in 1-wide chute!)
    LD A, (TMP_4)
    LD (P_Y), A
    LD A, (TMP_6)
    XOR 2
    LD (P_ROT), A
    CALL PUYO_CHECK_FIT
    JR Z, .rk_ok
    ; Revert all
    LD A, (TMP_6)
    LD (P_ROT), A
    LD A, (TMP_7)
    LD (P_X), A
    LD A, (TMP_4)
    LD (P_Y), A
    RET
.rk_ok:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET

PUYO_UPDATE:
    ; Check Pause [P] or Title [ESC]
    LD A, (V_KEY_P)
    LD HL, V_KEY_P_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_esc
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    CALL PLAY_SFX
    LD HL, MSG_PAUSE
    CALL LOG_PUSH
    RET
.chk_esc:
    LD A, (V_KEY_ESC)
    LD HL, V_KEY_ESC_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_fl
    JP ENTER_TITLE

.chk_fl:
    LD A, (G_STATE)
    OR A
    JP NZ, PUYO_UPDATE_FLASH

    ; 1) Clockwise Rotate [Z / SPACE / UP]
    LD A, (V_KEY_A)
    LD B, A
    LD A, (V_KEY_U)
    OR B
    LD HL, V_KEY_A_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_ccw
    LD A, 1
    CALL PUYO_TRY_ROTATE

    ; 2) Counter-Clockwise Rotate [C / SHIFT]
.chk_ccw:
    LD A, (V_KEY_CCW)
    LD HL, V_KEY_CCW_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_drop
    LD A, 3
    CALL PUYO_TRY_ROTATE

    ; 3) Hard Drop [X]
.chk_drop:
    LD A, (V_KEY_B)
    LD HL, V_KEY_B_O
    CALL EDGE_KEY
    OR A
    JR Z, .chk_lr
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .hd_lp
    LD HL, P_Y
    DEC (HL)
    JP PUYO_LOCK_PAIR

    ; 4) Left / Right DAS Movement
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
    CALL PUYO_CHECK_FIT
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
    CALL PUYO_CHECK_FIT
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

    ; 5) Gravity with 12-Frame Lock Grace Delay!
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
    JR NC, .chk_grace
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    JR Z, .gro
    LD HL, P_Y
    DEC (HL)
    ; Resting on floor/stack -> run lock grace timer (12 frames, instant if holding DOWN)
    LD A, (V_KEY_D)
    OR A
    JP NZ, PUYO_LOCK_PAIR
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 12
    JP NC, PUYO_LOCK_PAIR
    RET
.gro:
    XOR A
    LD (G_LOCK_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.chk_grace:
    ; If already resting on stack, tick lock grace timer each frame
    LD A, (G_LOCK_TMR)
    OR A
    RET Z
    LD HL, P_Y
    INC (HL)
    CALL PUYO_CHECK_FIT
    LD HL, P_Y
    DEC (HL)
    JR Z, .gr_air
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 12
    JP NC, PUYO_LOCK_PAIR
    RET
.gr_air:
    XOR A
    LD (G_LOCK_TMR), A
    RET

; Lock Pair + Chigiri Gravity + 4-Connected BFS Check
PUYO_LOCK_PAIR:
    LD A, (P_Y)
    CP 12
    JR NC, .lp_sub
    LD C, A
    LD A, (P_X)
    LD B, A
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (P_G0)
    LD (HL), A
.lp_sub:
    CALL PUYO_GET_SUB
    LD A, C
    CP 12
    JR NC, .lp_grav
    LD A, C
    LD C, B
    CALL PUYO_CELL_PTR
    LD A, (P_G1)
    LD (HL), A

.lp_grav:
    CALL PUYO_GRAVITY
    XOR A
    LD (G_STAT3), A
    CALL PUYO_FIND_GROUPS
    OR A
    JR Z, .no_pop
    ; Offset Ojama timer on any pop!
    XOR A
    LD (G_OJ_CNT), A
    LD A, 1
    LD (G_STAT3), A
    LD (G_STATE), A
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    LD HL, MSG_CH1
    CALL LOG_PUSH
    RET
.no_pop:
    LD A, 2
    CALL PLAY_SFX
    ; Optional Periodic Ojama Rain when CFG_OJAMA == 1
    LD A, (CFG_OJAMA)
    OR A
    JR Z, .do_sp
    LD HL, G_OJ_CNT
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .do_sp
    LD (HL), 0
    CALL DROP_OJAMA_RAIN
.do_sp:
    CALL PUYO_SPAWN
    RET

; Drop 2 Ojama Puyos (type 6) into top empty columns and settle gravity
DROP_OJAMA_RAIN:
    LD B, 2
.dor_lp:
    PUSH BC
.dor_try:
    CALL NEXT_RNG
    AND 7
    CP 6
    JR NC, .dor_try
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .dor_sk
    LD (HL), 6              ; Ojama Puyo!
.dor_sk:
    POP BC
    DJNZ .dor_lp
    CALL PUYO_GRAVITY
    LD HL, MSG_OJAMA
    CALL LOG_PUSH
    RET

; Pop Flash -> Clear -> Gravity -> All-Clear Check -> Multi-Chain Cascade!
PUYO_UPDATE_FLASH:
    LD HL, G_FLASH_TMR
    DEC (HL)
    LD A, (HL)
    AND 3
    JR NZ, .fl_chk
    LD A, 1
    LD (G_DIRTY), A
.fl_chk:
    LD A, (G_FLASH_TMR)
    OR A
    RET NZ

    ; Clear marked cells and count popped Puyos -> TMP_1
    XOR A
    LD (TMP_1), A
    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 72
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

    ; Update Popped count & Stage
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, (G_STAT1)
    ADD HL, DE
    LD (G_STAT1), HL
    ; Dynamic speed scaling from Popped count + initial CFG_SPEED
    LD A, L
    LD B, 1
.lv_lp:
    CP 24
    JR C, .lv_dn
    SUB 24
    INC B
    JR .lv_lp
.lv_dn:
    LD A, (CFG_SPEED)
    ADD A, A                ; 0, 2, or 4
    ADD A, B
    LD (G_STAT2), A
    ADD A, A
    LD B, A
    LD A, 36
    SUB B
    CP 8
    JR NC, .sp_ok
    LD A, 8
.sp_ok:
    LD (G_SPEED), A

    ; Authentic Chain Multiplier Score: popped_count * CHAIN_MULT_TBL[chain-1] (in 10pt units)
    LD A, (G_STAT3)
    DEC A
    CP 8
    JR C, .cm_ok
    LD A, 7
.cm_ok:
    LD E, A
    LD D, 0
    LD HL, CHAIN_MULT_TBL
    ADD HL, DE
    LD B, (HL)              ; multiplier (1, 8, 16, 32, 64, 96, 128, 160)
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, (G_SCORE)
.sc_lp:
    ADD HL, DE
    DJNZ .sc_lp
    LD (G_SCORE), HL

    ; Track Max Chain
    LD A, (G_STAT3)
    LD B, A
    LD A, (G_EXTRA2)
    CP B
    JR NC, .do_gr
    LD A, B
    LD (G_EXTRA2), A

.do_gr:
    CALL PUYO_GRAVITY
    LD A, 1
    LD (HUD_DIRTY), A
    LD (G_DIRTY), A

    ; Re-check 4-connected groups for next Chain link!
    CALL PUYO_FIND_GROUPS
    OR A
    JR Z, .chk_allclr
    LD HL, G_STAT3
    INC (HL)
    LD A, 20
    LD (G_FLASH_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_STAT3)
    CP 2
    LD HL, MSG_CH2
    JR Z, .ch_m
    CP 3
    LD HL, MSG_CH3
    JR Z, .ch_m
    LD HL, MSG_CH4
.ch_m:
    CALL LOG_PUSH
    RET

.chk_allclr:
    ; Check ALL CLEAR (ZENKESHI): all 72 board cells == 0!
    LD HL, RAM_BOARD
    LD B, 72
    XOR A
.ac_lp:
    OR (HL)
    INC HL
    DJNZ .ac_lp
    OR A
    JR NZ, .fl_done
    ; ALL CLEAR BONUS +2100 PTS (+210 in 10pt units!)
    LD HL, (G_SCORE)
    LD DE, 210
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_ALLCLR
    INC (HL)
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_ALLCLR
    CALL LOG_PUSH

.fl_done:
    XOR A
    LD (G_STATE), A
    CALL PUYO_SPAWN
    RET

PUYO_GRAVITY:
    LD C, 0
.gr_col:
    LD D, 11
    LD E, 11
.gr_rd:
    LD A, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .gr_sk
    LD B, A
    LD A, D
    CP E
    JR Z, .gr_mv
    CALL PUYO_CELL_PTR
    LD (HL), B
    LD A, E
    CALL PUYO_CELL_PTR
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

; ============================================================================
; EXACT 4-CONNECTED ORTHOGONAL BFS ON 6x12 BOARD (5 COLORS 1..5 + OJAMA 6)
; ============================================================================
PUYO_FIND_GROUPS:
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    LD HL, RAM_VISITED
    LD DE, RAM_VISITED + 1
    LD BC, 71
    LD (HL), 0
    LDIR
    XOR A
    LD (TMP_0), A

    LD B, 0
.fg_lp:
    PUSH BC
    LD C, B
    LD B, 0
    LD HL, RAM_VISITED
    ADD HL, BC
    LD A, (HL)
    OR A
    JP NZ, .fg_nx
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (HL)
    OR A
    JP Z, .fg_nx
    CP 6                    ; Skip Ojama (type 6) as BFS seed; 1..5 are colors!
    JP NC, .fg_nx

    LD (TMP_1), A
    LD HL, RAM_VISITED
    ADD HL, BC
    LD (HL), 1
    LD A, C
    LD (RAM_QUEUE), A
    XOR A
    LD (TMP_2), A
    LD A, 1
    LD (TMP_3), A

.bfs_lp:
    LD A, (TMP_2)
    LD B, A
    LD A, (TMP_3)
    CP B
    JR Z, .bfs_done
    LD E, B
    LD D, 0
    LD HL, RAM_QUEUE
    ADD HL, DE
    LD A, (HL)
    LD (TMP_4), A
    LD HL, TMP_2
    INC (HL)

    LD D, 0
.dv6:
    CP 6
    JR C, .dv6_d
    SUB 6
    INC D
    JR .dv6
.dv6_d:
    LD E, A

    LD A, E
    OR A
    JR Z, .nb_r
    LD A, (TMP_4)
    DEC A
    CALL BFS_TRY_NB
.nb_r:
    LD A, E
    CP 5
    JR NC, .nb_u
    LD A, (TMP_4)
    INC A
    CALL BFS_TRY_NB
.nb_u:
    LD A, D
    OR A
    JR Z, .nb_d
    LD A, (TMP_4)
    SUB 6
    CALL BFS_TRY_NB
.nb_d:
    LD A, D
    CP 11
    JR NC, .bfs_lp
    LD A, (TMP_4)
    ADD A, 6
    CALL BFS_TRY_NB
    JR .bfs_lp

.bfs_done:
    LD A, (TMP_3)
    CP 4
    JR C, .fg_nx
    LD A, 1
    LD (TMP_0), A
    LD A, (TMP_3)
    LD B, A
    LD HL, RAM_QUEUE
.mk_q:
    PUSH BC
    PUSH HL
    LD C, (HL)
    LD B, 0
    LD HL, RAM_MARK
    ADD HL, BC
    LD (HL), 1
    LD A, C
    CALL POP_ADJ_OJAMA
    POP HL
    POP BC
    INC HL
    DJNZ .mk_q

.fg_nx:
    POP BC
    INC B
    LD A, B
    CP 72
    JP C, .fg_lp

    LD A, (TMP_0)
    RET

BFS_TRY_NB:
    PUSH DE
    LD C, A
    LD B, 0
    LD HL, RAM_VISITED
    ADD HL, BC
    LD A, (HL)
    OR A
    JR NZ, .btn_ret
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (TMP_1)
    CP (HL)
    JR NZ, .btn_ret
    LD HL, RAM_VISITED
    ADD HL, BC
    LD (HL), 1
    LD A, (TMP_3)
    LD E, A
    LD D, 0
    LD HL, RAM_QUEUE
    ADD HL, DE
    LD (HL), C
    LD HL, TMP_3
    INC (HL)
.btn_ret:
    POP DE
    RET

POP_ADJ_OJAMA:
    LD (TMP_5), A
    LD D, 0
.od6:
    CP 6
    JR C, .od6d
    SUB 6
    INC D
    JR .od6
.od6d:
    LD E, A
    LD A, E
    OR A
    JR Z, .oj_r
    LD A, (TMP_5)
    DEC A
    CALL MARK_IF_OJAMA
.oj_r:
    LD A, E
    CP 5
    JR NC, .oj_u
    LD A, (TMP_5)
    INC A
    CALL MARK_IF_OJAMA
.oj_u:
    LD A, D
    OR A
    JR Z, .oj_d
    LD A, (TMP_5)
    SUB 6
    CALL MARK_IF_OJAMA
.oj_d:
    LD A, D
    CP 11
    RET NC
    LD A, (TMP_5)
    ADD A, 6
    CALL MARK_IF_OJAMA
    RET

MARK_IF_OJAMA:
    LD C, A
    LD B, 0
    LD HL, RAM_BOARD
    ADD HL, BC
    LD A, (HL)
    CP 6                    ; Ojama = 6!
    RET NZ
    LD HL, RAM_MARK
    ADD HL, BC
    LD (HL), 1
    RET

; ============================================================================
; 5-COLOR SLENDER-NECK QUADRANT RENDERER (Colors 1..5 -> Tiles 32..111)
; ============================================================================
STAMP_PUYO_ISO:
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; base (32, 48, 64, 80, 96)
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    ADD A, 4
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    ADD A, 4
    LD (HL), A
    INC HL
    ADD A, 4
    LD (HL), A
    RET

STAMP_PUYO_CONN:
    LD A, B
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_6), A
    XOR A
    LD (TMP_7), A
    LD A, D
    OR A
    JR Z, .spc_d
    DEC A
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_d
    LD A, (TMP_7)
    OR 1
    LD (TMP_7), A
.spc_d:
    LD A, D
    CP 11
    JR NC, .spc_l
    INC A
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_l
    LD A, (TMP_7)
    OR 2
    LD (TMP_7), A
.spc_l:
    LD A, E
    OR A
    JR Z, .spc_r
    LD C, E
    DEC C
    LD A, D
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_r
    LD A, (TMP_7)
    OR 4
    LD (TMP_7), A
.spc_r:
    LD A, E
    CP 5
    JR NC, .spc_wr
    LD C, E
    INC C
    LD A, D
    CALL PUYO_CELL_PTR
    LD A, (HL)
    CP B
    JR NZ, .spc_wr
    LD A, (TMP_7)
    OR 8
    LD (TMP_7), A

.spc_wr:
    LD A, D
    ADD A, A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    ADD A, A
    ADD A, 2
    LD C, A
    LD B, 0
    ADD HL, BC
    LD BC, RAM_PNT_BUF
    ADD HL, BC

    LD A, (TMP_7)
    LD C, A

    ; TL
    LD A, (TMP_6)
    BIT 0, C
    JR Z, .tl_nl
    INC A
.tl_nl:
    BIT 2, C
    JR Z, .tl_st
    ADD A, 2
.tl_st:
    LD (HL), A
    INC HL
    ; TR
    LD A, (TMP_6)
    ADD A, 4
    BIT 0, C
    JR Z, .tr_nr
    INC A
.tr_nr:
    BIT 3, C
    JR Z, .tr_st
    ADD A, 2
.tr_st:
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    ; BL
    LD A, (TMP_6)
    ADD A, 8
    BIT 1, C
    JR Z, .bl_nl
    INC A
.bl_nl:
    BIT 2, C
    JR Z, .bl_st
    ADD A, 2
.bl_st:
    LD (HL), A
    INC HL
    ; BR
    LD A, (TMP_6)
    ADD A, 12
    BIT 1, C
    JR Z, .br_nr
    INC A
.br_nr:
    BIT 3, C
    JR Z, .br_st
    ADD A, 2
.br_st:
    LD (HL), A
    RET

PUYO_RENDER_PNT:
    CALL FILL_PNT_SIDE16

    ; Castle Brick Pillars + Grid Dots
    LD D, 0
.wl_lp:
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
    LD (HL), 3
    INC HL
    LD (HL), 2
    INC D
    LD A, D
    CP 24
    JR C, .wl_lp

    ; Red 'X' Spawn Marker (only in PLAY/PAUSE/OVER)
    LD A, (G_MODE)
    OR A
    JR Z, .dr_brd
    LD A, 4
    LD B, 6
    LD C, 0
    CALL STAMP_2X2

.dr_brd:
    ; Draw 6x12 Board Puyos with Dynamic Slender-Neck Merging
    LD D, 0
.br_lp:
    LD E, 0
.bc_lp:
    PUSH DE
    LD A, D
    LD C, E
    CALL PUYO_CELL_PTR
    LD A, (HL)
    OR A
    JR Z, .bc_sk
    LD B, A
    LD A, (G_STATE)
    OR A
    JR Z, .bc_py
    LD H, RAM_MARK / 256
    LD A, (HL)
    OR A
    JR Z, .bc_py
    LD A, (G_FLASH_TMR)
    AND 4
    LD A, 24
    JR Z, .bc_st2
    LD A, 28
    JR .bc_st2
.bc_py:
    LD A, B
    CP 6                    ; Ojama = 6 -> tiles 20..23
    JR NZ, .bc_conn
    LD A, 20
.bc_st2:
    LD C, D
    SLA C
    LD B, E
    SLA B
    INC B
    INC B
    CALL STAMP_2X2
    JR .bc_sk
.bc_conn:
    CALL STAMP_PUYO_CONN
.bc_sk:
    POP DE
    INC E
    LD A, E
    CP 6
    JR C, .bc_lp
    INC D
    LD A, D
    CP 12
    JR C, .br_lp

    ; Only draw falling pair & NEXT boxes when NOT in Title Screen!
    LD A, (G_MODE)
    OR A
    RET Z
    CP 1
    JR NZ, .draw_next
    LD A, (G_STATE)
    OR A
    JR NZ, .draw_next

    LD A, (P_Y)
    CP 12
    JR NC, .dp_sub
    ADD A, A
    LD C, A
    LD A, (P_X)
    ADD A, A
    ADD A, 2
    LD B, A
    LD A, (P_G0)
    CALL STAMP_PUYO_ISO
.dp_sub:
    CALL PUYO_GET_SUB
    LD A, C
    CP 12
    JR NC, .draw_next
    ADD A, A
    LD C, A
    LD A, B
    ADD A, A
    ADD A, 2
    LD B, A
    LD A, (P_G1)
    CALL STAMP_PUYO_ISO

.draw_next:
    ; Cyan-Framed 16x16 NEXT Box (cols 17..20, rows 4..9)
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
    CP 9
    JR C, .nx_fr
    LD HL, RAM_PNT_BUF + 9*32 + 17
    LD (HL), 18
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 14
    INC HL
    LD (HL), 19

    LD A, (N_G1)
    LD B, 18
    LD C, 5
    CALL STAMP_PUYO_ISO
    LD A, (N_G0)
    LD B, 18
    LD C, 7
    CALL STAMP_PUYO_ISO

    LD A, (P_G2)
    LD B, 22
    LD C, 5
    CALL STAMP_PUYO_ISO
    LD A, (N2_G0)
    LD B, 22
    LD C, 7
    CALL STAMP_PUYO_ISO
    RET

; ============================================================================
; 2-CHANNEL CHEERFUL PUYO PSG BGM (Ch.A Melody + Ch.B Bass) + Ch.C SFX
; ============================================================================
PUYO_PSG_UPDATE:
    ; Mute BGM during Pause (G_MODE == 2) or Game Over (G_MODE == 3)
    LD A, (G_MODE)
    CP 2
    JR C, .bgm_go
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    JR .sfx_only
.bgm_go:
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0B                 ; upbeat 12-frame tempo!
    JR NZ, .bgm_env
    LD A, (G_BGM_STEP)
    INC A
    AND 15
    LD (G_BGM_STEP), A
    LD E, A
    LD D, 0
    ; Ch.A Melody (period lo/hi from PUYO_MEL_LO/HI)
    LD HL, PUYO_MEL_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, (G_BGM_STEP)
    LD E, A
    LD D, 0
    LD HL, PUYO_MEL_HI
    ADD HL, DE
    LD E, (HL)
    LD A, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 6
    CALL PSG_OUT
    ; Ch.B Bassline (changes every 2 steps)
    LD A, (G_BGM_STEP)
    SRL A
    LD E, A
    LD D, 0
    LD HL, PUYO_BASS_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 5
    CALL PSG_OUT
    JR .sfx_only
.bgm_env:
    CP 8
    JR NZ, .sfx_only
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT

.sfx_only:
    LD A, (SFX_TMR)
    OR A
    JP Z, .p_soff
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .ps6
    CP 1
    JP Z, .ps1
    CP 3
    JP Z, .ps3
    CP 4
    JP Z, .ps4
    CP 5
    JP Z, .ps5
    ; Type 2: soft lock thud
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.ps1: ; rotate / menu chime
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
.ps3: ; pop chime
    LD A, C
    ADD A, A
    ADD A, $20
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
.ps4: ; rising chain fanfare (pitch climbs higher with G_STAT3!)
    LD A, (G_STAT3)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, $44
    SUB B
    ADD A, C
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
.ps5: ; BATANKYU descending slide
    LD A, 16
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.ps6: ; typewriter click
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
.p_soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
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


; Authentic Chain Multiplier Table (1x, 8x, 16x, 32x, 64x, 96x, 128x, 160x)
CHAIN_MULT_TBL:
    DB 1, 8, 16, 32, 64, 96, 128, 160

; 16-Step Upbeat Puyo Melody (C5-E5-G5-A5-G5-E5-D5-F5...)
PUYO_MEL_LO:
    DB $AA, $87, $71, $64, $71, $87, $97, $7E
    DB $71, $64, $55, $64, $71, $87, $97, $AA
PUYO_MEL_HI:
    DB 0, 0, 0, 0, 0, 0, 0, 0
    DB 0, 0, 0, 0, 0, 0, 0, 0
PUYO_BASS_LO:
    DB $55, $2B, $40, $7E, $55, $2B, $1F, $55

; Live 5-Color Showcase on Title Screen (rows 6..11 -> 36 bytes: all 5 colors + Ojama!)
TITLE_SHOWCASE:
    DB 0, 0, 0, 0, 0, 0     ; Row 6
    DB 0, 5, 0, 0, 4, 0     ; Row 7: Purple + Yellow tops
    DB 0, 5, 5, 0, 4, 6     ; Row 8: Purple L-blob + Yellow + Ojama!
    DB 3, 3, 0, 2, 4, 4     ; Row 9: Blue pair + Green + Yellow L-blob!
    DB 1, 2, 2, 2, 3, 5     ; Row 10: Red + Green L-blob + Blue + Purple
    DB 1, 1, 2, 3, 3, 5     ; Row 11: Red L-blob + Green + Blue L-blob + Purple pair

STR_TITLE:  DB "PUYO PUYO 16X16", 0
STR_FPS:    DB "[60FPS]", 0
STR_HISCORE:DB "HI-SCORE", 0
STR_BESTC:  DB "BEST", 0
STR_MODESEL:DB "MODE SELECT", 0
STR_ARROW:  DB ">", 0
STR_OPT_C3: DB "COLORS: 3 (LAB)", 0
STR_OPT_C4: DB "COLORS: 4 (STD)", 0
STR_OPT_C5: DB "COLORS: 5 (HARD)", 0
STR_OPT_S1: DB "SPEED : LV1 EASY", 0
STR_OPT_S3: DB "SPEED : LV3 NORM", 0
STR_OPT_S5: DB "SPEED : LV5 FAST", 0
STR_OPT_O0: DB "OJAMA : OFF", 0
STR_OPT_O1: DB "OJAMA : ON", 0
STR_START:  DB "[Z/SPACE] START!", 0

STR_NEXT:   DB "NEXT", 0
STR_NEXT2:  DB "NEXT2", 0
STR_SCORE:  DB "SCORE", 0
STR_POPPED: DB "POPPED", 0
STR_MAXCHN: DB "MAX CHN", 0
STR_CHNX:   DB " CHN", 0
STR_STAGE:  DB "STG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[Z]CW [C]CCW [X]DRP", 0
STR_K2:     DB "[P]PAUSE [ESC]TITLE", 0
STR_LOGHDR: DB "PUYO LOG", 0

MSG_T1:     DB "> 5 COLORS + SLENDER", 0
MSG_T2:     DB "> [U/D]SEL [L/R]CHG", 0
MSG_T3:     DB "> PRESS [Z] TO PLAY!", 0

MSG_B1:     DB "> 6X12 COMPLETE ED!", 0
MSG_B2:     DB "> LINK 4 SAME COLOR!", 0
MSG_B3:     DB "> CHAIN FOR BIG PTS!", 0
MSG_CH1:    DB "> 1 CHAIN! EI!!", 0
MSG_CH2:    DB "> 2 CHAIN! FIRE!!", 0
MSG_CH3:    DB "> 3 CHAIN! ICE STORM!", 0
MSG_CH4:    DB "> 4+ CHAIN! BAYOEN!!", 0
MSG_ALLCLR: DB "> ALL CLEAR!! +2100!", 0
MSG_OJAMA:  DB "> OJAMA INCOMING!!", 0
MSG_PAUSE:  DB "> PAUSED [P] RESUME", 0
MSG_RESUME: DB "> GAME RESUMED!", 0
MSG_OVER1:  DB "> BATANKYU! OVER!!", 0
MSG_OVER2:  DB "> [Z/SPACE] RETRY", 0
MSG_OVER3:  DB "> [X/ESC] MODE SEL", 0

    ORG $6E00
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/col_gun_assets/puyo_pgt.bin"
DATA_PCT:
    INCBIN "build/col_gun_assets/puyo_pct.bin"
