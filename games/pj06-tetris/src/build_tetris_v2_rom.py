#!/usr/bin/env python3
"""
PJ06-TETRIS MSX1 32KB Flat ROM Builder — Phase 4 (PSG 3ch BGM, PINCH Tempo-Up, Enhanced SFX, NEXT Centering)
Features:
  - Phase 1 Core: 10x24 Buffer, 7-Bag, Full SRS Wall Kicks, Dual Rot, HOLD, NEXT x3,
    30F Lock Delay + Move Reset (15 max), WS-tuned DAS/ARR, Block/Lock Out + Instant Retry
  - Phase 2 Mechanics: 24-bit 7-digit Score, Lv.1..15 (20G), T-Spin 3-Corner (Normal/Mini),
    B2B 1.5x, REN Combo, Perfect Clear, 12F Line Clear Flash
  - Phase 3 Modes & UI:
      * Sleek Title Screen with 7-color Tetromino mosaic emblem, Mode Select, Options, Best Records
      * 3 Modes: MARATHON (Lv.1-15 / Endless), 40 LINES (Sprint TA), ULTRA (2:00 Score Attack)
      * Options: DAS Speed (STD 9F/2F vs FAST 7F/1F), Ghost Piece (ON/OFF), BGM (TYPE-A/B/C/OFF)
      * Pause (ESC / F1) with anti-cheat hidden well, Resume / Quit to Title (Q)
      * Result Screen (GAME OVER / 40L CLEAR! / TIME UP!) with session Best Records & 1-btn Retry
      * Live MM:SS Timer on Left Panel HUD
  - Phase 4 Audio & Final Polish:
      * AY-3-8910 PSG 3ch Sound Engine: Ch.A Melody + Ch.B Octave/Walking Bass + Ch.C Priority SFX
      * 3 Original Chiptune BGM Tracks (TYPE-A Classic / TYPE-B WS Pulse / TYPE-C Baroque) + OFF
      * PINCH Tempo-Up (stack height >= 15 rows -> 9F/step to 6F/step + DANGER log)
      * 9 Multi-Frame Envelope SFX (Move tick, Rotate chirp, Hard Drop thud, Hold chime, REN-rising Clear, Fanfare)
      * Pixel-perfect +4px centered 3-wide (T/S/Z/J/L) & vertically centered I-piece in NEXT 3 & HOLD boxes
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

COMMON_HEADER = """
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

; --- RAM ($C000-$DFFF) ---
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (6144B)
RAM_PNT_BUF EQU $D800       ; 768B full 32x24 PNT buffer ($D800-$DAFF)
RAM_BOARD   EQU $DB00       ; 240B board grid (10x24: rows 0..3 hidden, 4..23 visible)

; --- Persistent Session Config & High Scores ($DC00-$DC3F, survives restarts!) ---
PERS_BASE   EQU $DC00
CFG_MODE    EQU $DC00       ; 0=MARATHON, 1=40 LINES, 2=ULTRA
CFG_DAS_OPT EQU $DC01       ; 0=STD (9F/2F), 1=FAST (7F/1F)
CFG_GHOST   EQU $DC02       ; 1=ON, 0=OFF
MENU_CUR    EQU $DC03       ; 0..4 title menu cursor
HI_MARA     EQU $DC04       ; 3B 24-bit best Marathon score
HI_ULTRA    EQU $DC07       ; 3B 24-bit best Ultra score
HI_SPRINT_F EQU $DC0A       ; 2B best 40L Sprint frames ($FFFF = unset)
HI_SPRINT_M EQU $DC0C       ; 1B best Sprint minutes
HI_SPRINT_S EQU $DC0D       ; 1B best Sprint seconds
CFG_BGM     EQU $DC0E       ; 0=TYPE-A, 1=TYPE-B, 2=TYPE-C, 3=OFF

; --- Volatile Game Variables ($DD00-$DDF0) ---
VAR_BASE    EQU $DD00
V_FRAME     EQU $DD00
V_RNG       EQU $DD01
V_KEY_L     EQU $DD02
V_KEY_L_O   EQU $DD03
V_KEY_R     EQU $DD04
V_KEY_R_O   EQU $DD05
V_KEY_D     EQU $DD06
V_KEY_D_O   EQU $DD07
V_KEY_U     EQU $DD08       ; Pure UP (for menu & hard drop)
V_KEY_U_O   EQU $DD09
V_KEY_SP    EQU $DD0A       ; SPACE / RETURN (menu start & hard drop)
V_KEY_SP_O  EQU $DD0B
V_KEY_CW    EQU $DD0C       ; Rotate CW (X / Trig B)
V_KEY_CW_O  EQU $DD0D
V_KEY_CCW   EQU $DD0E       ; Rotate CCW (Z / Trig A)
V_KEY_CCW_O EQU $DD0F
V_KEY_HLD   EQU $DD10       ; Hold (C / SHIFT)
V_KEY_HLD_O EQU $DD11
V_KEY_PSE   EQU $DD12       ; Pause (ESC / F1)
V_KEY_PSE_O EQU $DD13
V_KEY_Q     EQU $DD14       ; Quit to Title (Q)
V_KEY_Q_O   EQU $DD15
V_DAS_L     EQU $DD16
V_DAS_R     EQU $DD17

CFG_DAS     EQU $DD18       ; Active DAS (9 or 7)
CFG_ARR     EQU $DD19       ; Active ARR (2 or 1)

G_STATE     EQU $DD1A       ; 0=TITLE, 1=PLAYING, 2=PAUSED, 3=RESULT
G_RESULT    EQU $DD1B       ; 0=GAME OVER, 1=40L CLEAR, 2=TIME UP
G_NEW_REC   EQU $DD1C       ; 1=New Best Record achieved
G_SCORE     EQU $DD1D       ; 3B 24-bit unsigned score ($DD1D..$DD1F)
G_LINES     EQU $DD20       ; 2B 16-bit lines cleared
G_LEVEL     EQU $DD22       ; 1..15
G_DROP_TMR  EQU $DD23
G_DROP_SPD  EQU $DD24       ; frames/row (0 = 20G)
G_DIRTY     EQU $DD25
HUD_DIRTY   EQU $DD26

; Game Clock (MM:SS + 60fps sub-frames)
G_SEC_F     EQU $DD27       ; 0..59 frames
G_SEC       EQU $DD28       ; 0..59 seconds
G_MIN       EQU $DD29       ; 0..99 minutes
G_TOTAL_F   EQU $DD2A       ; 2B total elapsed frames (for 40L best-time comparison)

; Lock Delay, Line Clear Flash & ARE
G_LOCK_TMR  EQU $DD2C
G_LOCK_RST  EQU $DD2D
G_LOCK_ON   EQU $DD2E
G_ARE_TMR   EQU $DD2F
G_CLR_TMR   EQU $DD30
CLR_CNT     EQU $DD31
CLR_ROWS    EQU $DD32       ; 4B ($DD32..$DD35)

; Scoring & Stats
G_TSPIN     EQU $DD36       ; 0=none, 1=Mini, 2=Normal
G_B2B       EQU $DD37       ; 0=off, 1=active
G_REN       EQU $DD38       ; $FF=none, 0=1st clear, 1+=REN
G_MAX_REN   EQU $DD39
G_TSPIN_CNT EQU $DD3A

; Active Piece & Hold
P_TYPE      EQU $DD3B
P_ROT       EQU $DD3C
P_X         EQU $DD3D
P_Y         EQU $DD3E
P_GHOST_Y   EQU $DD3F
P_LOWEST_Y  EQU $DD40
P_HOLD      EQU $DD41
P_HOLD_USED EQU $DD42
P_LAST_ROT  EQU $DD43
P_KICK_IDX  EQU $DD44

; PSG
SFX_TMR     EQU $DD45
SFX_TYPE    EQU $DD46
BGM_TMR     EQU $DD47
BGM_IDX     EQU $DD48

; 16-Byte Zero-Drop Typewriter Log
TW_ACTIVE   EQU $DD49
TW_IDX      EQU $DD4A
TW_X        EQU $DD4B
TW_Y        EQU $DD4C
TW_TMR      EQU $DD4D
LOG_BUF_0   EQU $DD50       ; 24B
LOG_BUF_1   EQU $DD68       ; 24B
LOG_BUF_2   EQU $DD80       ; 24B

; Contiguous 14-byte Double 7-Bag ($DD98..$DDA5)
BAG_CUR     EQU $DD98       ; 7B
BAG_NXT     EQU $DD9F       ; 7B
BAG_IDX     EQU $DDA6       ; 0..6
G_PINCH     EQU $DDA7       ; 0=Normal, 1=Pinch (stack >= 15 rows -> BGM speedup)
BGM_VOL_A   EQU $DDA8       ; Ch.A melody envelope volume
BGM_VOL_B   EQU $DDA9       ; Ch.B bass envelope volume
SFX_STEP    EQU $DDAA       ; Ch.C SFX frame counter

; Temp & Formatting ($DE00-$DE4F)
TMP_0       EQU $DE00
TMP_1       EQU $DE01
TMP_2       EQU $DE02
TMP_3       EQU $DE03
TMP_4       EQU $DE04
TMP_5       EQU $DE05
TMP_6       EQU $DE06
TMP_7       EQU $DE07
SC_TMP      EQU $DE08       ; 3B
NUM_STR     EQU $DE10       ; 12B
TIME_STR    EQU $DE20       ; 8B "MM:SS", 0
"""

COMMON_SUBS = """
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

VDP_DISP_OFF:
    LD B, $A0               ; Display OFF, 16KB, VBlank IRQ ON
    LD C, 1
    JP VDP_WR_REG

VDP_DISP_ON:
    LD B, $E0               ; Display ON, 16KB, VBlank IRQ ON
    LD C, 1
    JP VDP_WR_REG

; TMS9918A-safe 37 T-state/byte VRAM block copy (HL=src, B=count, 0=256)
VDP_OUT_BLOCK:
    LD A, (HL)              ;  7T
    OUT (VDP_DATA), A       ; 11T
    INC HL                  ;  6T
    DJNZ VDP_OUT_BLOCK      ; 13T -> 37 T-states/byte (strictly > 29T TMS9918A limit!)
    RET

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD B, 0
    CALL VDP_OUT_BLOCK
    LD B, 0
    CALL VDP_OUT_BLOCK
    LD B, 0
    CALL VDP_OUT_BLOCK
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

; ============================================================================
; INPUT: Keyboard + Joypad 1
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_D), A
    LD (V_KEY_U), A
    LD (V_KEY_SP), A
    LD (V_KEY_CW), A
    LD (V_KEY_CCW), A
    LD (V_KEY_HLD), A
    LD (V_KEY_PSE), A
    LD (V_KEY_Q), A

    ; Row 8: bit7=RIGHT, bit6=DOWN, bit5=UP, bit4=LEFT, bit0=SPACE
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
    LD (V_KEY_SP), A
.ns:
    ; Row 7: bit2=ESC (Pause), bit7=RET (Confirm)
    LD A, 7
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .nesc
    LD A, 1
    LD (V_KEY_PSE), A
.nesc:
    BIT 7, B
    JR NZ, .nret
    LD A, 1
    LD (V_KEY_SP), A
.nret:
    ; Row 6: bit0=SHIFT (HOLD), bit5=F1 (Pause)
    LD A, 6
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .nsh
    LD A, 1
    LD (V_KEY_HLD), A
.nsh:
    BIT 5, B
    JR NZ, .nf1
    LD A, 1
    LD (V_KEY_PSE), A
.nf1:
    ; Row 5: bit7=Z (CCW), bit5=X (CW)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_CCW), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_CW), A
.nx:
    ; Row 4: bit6=Q (Quit to Title)
    LD A, 4
    CALL SNSMAT
    BIT 6, A
    JR NZ, .nq
    LD A, 1
    LD (V_KEY_Q), A
.nq:
    ; Row 3: bit0=C (HOLD)
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .nc
    LD A, 1
    LD (V_KEY_HLD), A
.nc:
    ; Joypad 1 Stick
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
    LD (V_KEY_CCW), A
.jt2:
    LD A, 3
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_CW), A
    RET

; Debounce all edge-triggered keys across state transitions
DEBOUNCE_ALL_KEYS:
    LD A, 1
    LD (V_KEY_L_O), A
    LD (V_KEY_R_O), A
    LD (V_KEY_D_O), A
    LD (V_KEY_U_O), A
    LD (V_KEY_SP_O), A
    LD (V_KEY_CW_O), A
    LD (V_KEY_CCW_O), A
    LD (V_KEY_HLD_O), A
    LD (V_KEY_PSE_O), A
    LD (V_KEY_Q_O), A
    RET

; Helper: edge check for key at HL (curr at HL, prev at HL+1) -> A=1 on rising edge, else 0
CHECK_EDGE:
    LD A, (HL)
    LD B, A
    INC HL
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    OR A
    RET

; ============================================================================
; 3-BANK SIDE-PANEL BITMAP CANVAS (160x192px = 20 cols x 24 rows, tiles 32..191)
; ============================================================================
SIDE_CALC_ADDR:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    ADD A, E
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

SIDE_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0100
    LD DE, RAM_PGT_MIR + $0101
    LD BC, 1279
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0900
    LD DE, RAM_PGT_MIR + $0901
    LD BC, 1279
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1100
    LD DE, RAM_PGT_MIR + $1101
    LD BC, 1279
    LD (HL), 0
    LDIR
    RET

SIDE_UPLOAD_ALL:
    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

SIDE_UPLOAD_BANK:
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    INC A
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 1
    LD H, A
    LD L, 0
    LD D, 5
.ub_lp:
    LD B, 0
    CALL VDP_OUT_BLOCK
    DEC D
    JR NZ, .ub_lp
    EI
    RET

SIDE_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE_CALC_ADDR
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

SIDE_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl_lp:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl_lp
    RET

SIDE_SET_ROW_COL:
    LD (TMP_4), A
    PUSH DE
    PUSH BC
    AND 7
    ADD A, A
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L
    ADD A, 32
    POP BC
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_4)
    AND $18
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A
    POP DE
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD B, 0
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

SIDE_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE_DRAW_STR

SIDE_PLOT_CHAR:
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
    CP 154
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
    CALL SIDE_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 152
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

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 24
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 24
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 23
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

SIDE_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE_CALC_ADDR
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    POP HL
    LD B, 16
    CALL VDP_OUT_BLOCK
    EI
    RET

; ============================================================================
; 24-BIT SCORE ARITHMETIC & FORMATTING
; ============================================================================
ADD_SCORE_DE:
    LD HL, G_SCORE
    LD A, (HL)
    ADD A, E
    LD (HL), A
    INC HL
    LD A, (HL)
    ADC A, D
    LD (HL), A
    INC HL
    LD A, (HL)
    ADC A, 0
    LD (HL), A
    RET

ADD_SCORE_DE_X_LVL:
    LD A, (G_LEVEL)
    OR A
    RET Z
    LD B, A
.asl_lp:
    PUSH BC
    CALL ADD_SCORE_DE
    POP BC
    DJNZ .asl_lp
    RET

; Format 24-bit integer at HL into 7 ASCII digits in NUM_STR
FMT_DEC7_AT_HL:
    LD DE, SC_TMP
    LD BC, 3
    LDIR
    LD IX, POW10_24
    LD DE, NUM_STR
    LD B, 7
.f7_dig:
    PUSH BC
    LD C, '0'
.f7_sub:
    LD A, (SC_TMP)
    SUB (IX+0)
    LD L, A
    LD A, (SC_TMP+1)
    SBC A, (IX+1)
    LD H, A
    LD A, (SC_TMP+2)
    SBC A, (IX+2)
    JR C, .f7_done_d
    LD (SC_TMP+2), A
    LD A, H
    LD (SC_TMP+1), A
    LD A, L
    LD (SC_TMP), A
    INC C
    JR .f7_sub
.f7_done_d:
    LD A, C
    LD (DE), A
    INC DE
    INC IX
    INC IX
    INC IX
    POP BC
    DJNZ .f7_dig
    XOR A
    LD (DE), A
    RET

; Compare 24-bit G_SCORE > 24-bit at HL -> Carry set if G_SCORE > (HL)
CMP_SCORE_GT_HL:
    INC HL
    INC HL
    LD A, (G_SCORE+2)
    CP (HL)
    JR NZ, .cs_d
    DEC HL
    LD A, (G_SCORE+1)
    CP (HL)
    JR NZ, .cs_d
    DEC HL
    LD A, (G_SCORE)
    CP (HL)
    JR Z, .cs_no
.cs_d:
    ; If NC, G_SCORE > (HL)
    CCF
    RET
.cs_no:
    OR A                    ; clear carry (equal -> not greater)
    RET

POW10_24:
    DB $40, $42, $0F        ; 1,000,000
    DB $A0, $86, $01        ;   100,000
    DB $10, $27, $00        ;    10,000
    DB $E8, $03, $00        ;     1,000
    DB $64, $00, $00        ;       100
    DB $0A, $00, $00        ;        10
    DB $01, $00, $00        ;         1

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

; Format (B=min, C=sec) into TIME_STR ("MM:SS", 0)
FMT_TIME_BC:
    PUSH BC
    LD A, B
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+1), A
    LD A, ':'
    LD (TIME_STR+2), A
    POP BC
    LD A, C
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR+3), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+4), A
    XOR A
    LD (TIME_STR+5), A
    RET

FMT_DEC3_16B:
    LD B, '0'
    LD DE, 100
.f3h:
    OR A
    SBC HL, DE
    JR C, .f3ha
    INC B
    JR .f3h
.f3ha:
    ADD HL, DE
    LD A, L
    LD C, '0'
.f3t:
    CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t
.f3o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
    RET

; ============================================================================
; PSG AUDIO ENGINE (AY-3-8910 3ch: Ch.A Melody + Ch.B Bass + Ch.C Priority SFX)
; ============================================================================
PSG_OUT:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8               ; Tone A/B/C enabled, Noise disabled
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

; PLAY_SFX: A = 1..9
;   1=Rotate/Cursor, 2=SoftLock, 3=LineClear(REN), 4=Hold/Toggle,
;   5=GameOver, 6=Typewriter, 7=Fanfare, 8=MoveTick, 9=HardDropThud
PLAY_SFX:
    CP 6
    JR Z, .chk_quiet
    CP 8
    JR Z, .chk_quiet
    JR .set_sfx
.chk_quiet:
    ; Do not interrupt louder active SFX with typewriter/move ticks
    LD B, A
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, B
.set_sfx:
    LD (SFX_TYPE), A
    XOR A
    LD (SFX_STEP), A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .t1
    CP 2
    JR Z, .t2
    CP 3
    JR Z, .t3
    CP 4
    JR Z, .t4
    CP 5
    JR Z, .t5
    CP 6
    JR Z, .t6
    CP 7
    JR Z, .t7
    CP 8
    JR Z, .t8
    ; Type 9: Hard Drop Thud (6F)
    LD A, 6
    LD (SFX_TMR), A
    RET
.t1: LD A, 4
    LD (SFX_TMR), A
    RET
.t2: LD A, 3
    LD (SFX_TMR), A
    RET
.t3: LD A, 12
    LD (SFX_TMR), A
    RET
.t4: LD A, 6
    LD (SFX_TMR), A
    RET
.t5: LD A, 28
    LD (SFX_TMR), A
    RET
.t6: LD A, 1
    LD (SFX_TMR), A
    RET
.t7: LD A, 20
    LD (SFX_TMR), A
    RET
.t8: LD A, 2
    LD (SFX_TMR), A
    RET

; Helper: Load 12-bit tone period for note index A (1..48) into DE (0=rest)
PSG_GET_NOTE_DE:
    OR A
    JR Z, .gn_rest
    DEC A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PSG_NOTE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    RET
.gn_rest:
    LD DE, 0
    RET

PSG_UPDATE:
    ; Play 2-channel BGM (Ch.A + Ch.B) only during active gameplay (G_STATE == 1) and CFG_BGM < 3
    LD A, (G_STATE)
    CP 1
    JR NZ, .bgm_mute
    LD A, (CFG_BGM)
    CP 3
    JR C, .bgm_active
.bgm_mute:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    JP .sfx_upd

.bgm_active:
    ; Step duration: 9F normal, 6F during PINCH (stack >= 15 rows)!
    LD A, (G_PINCH)
    OR A
    LD B, 9
    JR Z, .bg_spd_ok
    LD B, 6
.bg_spd_ok:
    LD A, (BGM_TMR)
    OR A
    JR NZ, .bg_env

    ; Trigger new 64-step note on Ch.A & Ch.B
    LD A, (CFG_BGM)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BGM_TRACK_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)              ; DE = base of track (64B mel + 64B bass)
    LD A, (BGM_IDX)
    AND 63
    LD L, A
    LD H, 0
    ADD HL, DE
    PUSH HL
    LD A, (HL)              ; Ch.A Melody note index
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .cha_rest
    LD A, 0
    CALL PSG_OUT            ; Reg 0 = E (fine)
    LD A, 1
    LD E, D
    CALL PSG_OUT            ; Reg 1 = D (coarse)
    LD A, 10
    LD (BGM_VOL_A), A
    JR .cha_done
.cha_rest:
    XOR A
    LD (BGM_VOL_A), A
.cha_done:
    POP HL
    LD DE, 64
    ADD HL, DE
    LD A, (HL)              ; Ch.B Bass note index
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .chb_rest
    LD A, 2
    CALL PSG_OUT            ; Reg 2 = E (fine)
    LD A, 3
    LD E, D
    CALL PSG_OUT            ; Reg 3 = D (coarse)
    LD A, 8
    LD (BGM_VOL_B), A
    JR .chb_done
.chb_rest:
    XOR A
    LD (BGM_VOL_B), A
.chb_done:
    ; Advance step index (0..63)
    LD A, (BGM_IDX)
    INC A
    AND 63
    LD (BGM_IDX), A
    JR .bg_tick

.bg_env:
    ; Gentle decay on Ch.A (every 2 frames, floor 4) & staccato decay on Ch.B
    LD A, (BGM_TMR)
    AND 1
    JR Z, .env_b
    LD A, (BGM_VOL_A)
    CP 5
    JR C, .env_b
    DEC A
    LD (BGM_VOL_A), A
.env_b:
    LD A, (BGM_TMR)
    CP 3
    JR C, .bg_tick
    LD A, (BGM_VOL_B)
    OR A
    JR Z, .bg_tick
    SUB 2
    JR NC, .eb_st
    XOR A
.eb_st:
    LD (BGM_VOL_B), A

.bg_tick:
    ; Write Ch.A & Ch.B volumes
    LD A, (BGM_VOL_A)
    LD E, A
    LD A, 8
    CALL PSG_OUT
    LD A, (BGM_VOL_B)
    LD E, A
    LD A, 9
    CALL PSG_OUT

    ; Increment BGM_TMR and wrap at step_len (B)
    LD A, (BGM_TMR)
    INC A
    CP B
    JR C, .bt_st
    XOR A
.bt_st:
    LD (BGM_TMR), A

.sfx_upd:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD HL, SFX_STEP
    LD C, (HL)              ; C = current SFX frame (0, 1, 2...)
    INC (HL)
    LD A, (SFX_TYPE)
    CP 9
    JP Z, .s9
    CP 8
    JP Z, .s8
    CP 7
    JP Z, .s7
    CP 6
    JP Z, .s6
    CP 5
    JP Z, .s5
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 2
    JP Z, .s2
    ; SFX 1: Rotate / Cursor (4F crisp upward chirp)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; C * 16
    LD B, A
    LD A, $70
    SUB B
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s2:
    ; SFX 2: Soft Lock (3F low click)
    LD A, 4
    LD E, $50
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 9
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s3:
    ; SFX 3: Line Clear (12F bright 2-note rising arpeggio, pitch scales with G_REN!)
    LD A, (G_REN)
    CP $FF
    JR NZ, .s3_r
    XOR A
.s3_r:
    CP 8
    JR C, .s3_c
    LD A, 8
.s3_c:
    LD B, A
    ADD A, A
    ADD A, B                ; REN * 3
    LD B, A
    LD A, C
    CP 5
    JR C, .s3_p1
    LD A, $50               ; 2nd higher harmonic note
    JR .s3_p2
.s3_p1:
    LD A, $68
.s3_p2:
    SUB B
    SUB B
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 12
    SUB C
    CP 4
    JR NC, .s3_v
    LD A, 4
.s3_v:
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s4:
    ; SFX 4: HOLD / Option Toggle (6F two-tone chime: $90 -> $60)
    LD A, C
    CP 3
    LD E, $90
    JR C, .s4_o
    LD E, $60
.s4_o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET

.s5:
    ; SFX 5: Game Over (28F descending chromatic slide)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD A, C
    SRL A
    SRL A
    SRL A
    INC A
    LD E, A
    LD A, 5
    CALL PSG_OUT
    LD A, (SFX_TMR)
    SRL A
    INC A
    CP 13
    JR C, .s5_v
    LD A, 12
.s5_v:
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s6:
    ; SFX 6: Typewriter Tick (1F subtle pip)
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 3
    CALL PSG_OUT
    RET

.s7:
    ; SFX 7: Fanfare (20F triumphant 4-note rising arpeggio C5->E5->G5->C6)
    LD A, C
    SRL A
    SRL A                   ; 0..4
    CP 3
    JR C, .s7_idx
    LD A, 3
.s7_idx:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SFX_FANFARE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, D
    CALL PSG_OUT
    LD A, 13
    LD B, C
    SRL B
    SRL B
    SUB B
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s8:
    ; SFX 8: Horizontal Move Tick (2F crisp tactile WS tick)
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 6
    SUB C
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.s9:
    ; SFX 9: Hard Drop Thud (6F punchy downward bass thump)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; C * 32
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 13
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET

.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

SFX_FANFARE_TBL:
    DW 214, 170, 143, 107   ; C5, E5, G5, C6
"""

def _build_psg_music_asm():
    # AY-3-8910 tone periods (MSX1 1.7897725 MHz / 16 = 111860.78 Hz)
    note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    name_to_idx = {"R": 0}
    periods = []
    idx = 1
    for octv in range(2, 6):  # C2..B5 (48 notes)
        for semi, nm in enumerate(note_names):
            midi = (octv + 1) * 12 + semi
            freq = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            tp = max(1, min(4095, int(round(111860.78 / freq))))
            name_to_idx[f"{nm}{octv}"] = idx
            periods.append(tp)
            idx += 1

    def enc_track(mel, bas):
        assert len(mel) == 64 and len(bas) == 64, (len(mel), len(bas))
        m_bytes = [name_to_idx[n] for n in mel]
        b_bytes = [name_to_idx[n] for n in bas]
        lines = []
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in m_bytes[i:i+16]))
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in b_bytes[i:i+16]))
        return "\n".join(lines)

    # Track 0 (TYPE-A): Iconic A-minor Russian folk arcade groove (64 steps)
    a_mel = [
        "E5","R","B4","C5","D5","R","C5","B4", "A4","R","A4","C5","E5","R","D5","C5",
        "B4","R","B4","C5","D5","R","E5","R",  "C5","R","A4","R","A4","R","R","R",
        "R","D5","R","F5","A5","R","G5","F5",  "E5","R","R","C5","E5","R","D5","C5",
        "B4","R","B4","C5","D5","R","E5","R",  "C5","R","A4","R","A4","R","R","R",
    ]
    a_bas = [
        "E2","E3","E2","E3","E2","E3","E2","E3", "A2","A3","A2","A3","A2","A3","A2","A3",
        "G#2","E3","G#2","E3","E2","E3","G#2","E3", "A2","A3","A2","A3","A2","B2","C3","R",
        "D2","D3","D2","D3","D2","D3","D2","D3", "A2","A3","A2","A3","A2","A3","A2","A3",
        "G#2","E3","G#2","E3","E2","E3","G#2","E3", "A2","A3","A2","A3","A2","E2","A2","R",
    ]

    # Track 1 (TYPE-B): WonderSwan / Neo-Retro Synth-Pop Pulse in E-minor (64 steps)
    b_mel = [
        "E5","R","B4","E5","G5","R","F#5","E5", "D5","R","B4","D5","F#5","R","E5","D5",
        "C5","R","G4","C5","E5","R","D5","C5",  "B4","R","F#4","B4","D#5","R","B4","R",
        "E5","G5","B5","G5","E5","G5","B5","G5","D5","F#5","A5","F#5","D5","F#5","A5","F#5",
        "C5","E5","G5","E5","D5","F#5","A5","F#5","E5","R","B4","R","E5","R","R","R",
    ]
    b_bas = [
        "E2","E3","E2","E3","E2","E3","E2","E3", "D2","D3","D2","D3","D2","D3","D2","D3",
        "C2","C3","C2","C3","C2","C3","C2","C3", "B2","B3","B2","B3","B2","F#2","B2","R",
        "E2","E3","E2","E3","E2","E3","E2","E3", "D2","D3","D2","D3","D2","D3","D2","D3",
        "C2","C3","C2","C3","D2","D3","D2","D3", "E2","E3","B2","E3","E2","R","R","R",
    ]

    # Track 2 (TYPE-C): Tetris DS / Baroque Chiptune in D-minor (64 steps)
    c_mel = [
        "D5","A4","F4","A4","D5","F5","E5","D5", "C#5","A4","E4","A4","C#5","E5","G5","E5",
        "F5","D5","A4","D5","F5","A5","G5","F5", "E5","C#5","A4","C#5","E5","G5","F5","E5",
        "A#4","D5","F5","D5","A#4","D5","F5","D5","A4","D5","F5","D5","A4","D5","F5","D5",
        "G4","A#4","D5","E5","A4","C#5","E5","G5","F5","E5","D5","C#5","D5","R","R","R",
    ]
    c_bas = [
        "D2","R","D3","R","F2","R","A2","R",  "A2","R","A3","R","G2","R","E2","R",
        "D2","R","F2","R","A2","R","D3","R",  "A2","R","E2","R","A2","R","C#3","R",
        "A#2","R","F2","R","A#2","R","D3","R","A2","R","F2","R","D2","R","A2","R",
        "G2","R","A#2","R","A2","R","E2","R", "D2","R","A2","R","D2","R","R","R",
    ]

    note_lines = []
    for i in range(0, len(periods), 8):
        note_lines.append("    DW " + ",".join(str(x) for x in periods[i:i+8]))
    return (
        "PSG_NOTE_TBL:\n" + "\n".join(note_lines) + "\n"
        "BGM_TRACK_PTRS:\n    DW BGM_TRK_A, BGM_TRK_B, BGM_TRK_C\n"
        "BGM_TRK_A:\n" + enc_track(a_mel, a_bas) + "\n"
        "BGM_TRK_B:\n" + enc_track(b_mel, b_bas) + "\n"
        "BGM_TRK_C:\n" + enc_track(c_mel, c_bas) + "\n"
    )

def _signed_byte(v):
    return v & 0xFF

def _format_kick_table(table):
    lines = []
    for trans in table:
        vals = []
        for dx, dy in trans:
            vals.append(f"${_signed_byte(dx):02X}")
            vals.append(f"${_signed_byte(dy):02X}")
        lines.append("    DB " + ", ".join(vals))
    return "\n".join(lines)

def _build_title_mosaic():
    # 10x13 vibrant 3D-shaded 7-Tetromino Jewel Cascade for V2 Title Screen center showcase (rows 9..21)
    # 0=empty(dot), 3=I(Cyn), 4=O(Yel), 5=T(Mag), 6=S(Grn), 7=Z(Red), 8=J(Blu), 9=L(Org)
    art = [
        "..........",
        "...3333...",
        "..........",
        ".77..5..66",
        "..7755566.",
        "..........",
        ".8..44..9.",
        ".88844999.",
        "..........",
        "..555.77..",
        "...5..77..",
        ".66..88.44",
        "66.3333844",
    ]
    grid = [[0 if ch == '.' else int(ch) for ch in row] for row in art]
    return "\n".join("    DB " + ",".join(str(v) for v in row) for row in grid)

def make_tetris_phase3_z80():
    SHAPES = [
        [[(0,1),(1,1),(2,1),(3,1)], [(2,0),(2,1),(2,2),(2,3)], [(0,2),(1,2),(2,2),(3,2)], [(1,0),(1,1),(1,2),(1,3)]],
        [[(1,0),(2,0),(1,1),(2,1)]]*4,
        [[(1,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(2,1),(1,2)], [(1,0),(0,1),(1,1),(1,2)]],
        [[(1,0),(2,0),(0,1),(1,1)], [(1,0),(1,1),(2,1),(2,2)], [(1,1),(2,1),(0,2),(1,2)], [(0,0),(0,1),(1,1),(1,2)]],
        [[(0,0),(1,0),(1,1),(2,1)], [(2,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(1,2),(2,2)], [(1,0),(0,1),(1,1),(0,2)]],
        [[(0,0),(0,1),(1,1),(2,1)], [(1,0),(2,0),(1,1),(1,2)], [(0,1),(1,1),(2,1),(2,2)], [(1,0),(1,1),(0,2),(1,2)]],
        [[(2,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(1,2),(2,2)], [(0,1),(1,1),(2,1),(0,2)], [(0,0),(1,0),(1,1),(1,2)]],
    ]
    shape_asm = "\n".join(
        "    DB " + ",".join(f"{x},{y}" for x, y in cells)
        for rots in SHAPES for cells in rots
    )

    KICK_JLSTZ = [
        [(0,0), (-1,0), (-1,-1), (0,+2), (-1,+2)],
        [(0,0), (+1,0), (+1,-1), (0,+2), (+1,+2)],
        [(0,0), (+1,0), (+1,+1), (0,-2), (+1,-2)],
        [(0,0), (+1,0), (+1,+1), (0,-2), (+1,-2)],
        [(0,0), (+1,0), (+1,-1), (0,+2), (+1,+2)],
        [(0,0), (-1,0), (-1,-1), (0,+2), (-1,+2)],
        [(0,0), (-1,0), (-1,+1), (0,-2), (-1,-2)],
        [(0,0), (-1,0), (-1,+1), (0,-2), (-1,-2)],
    ]
    KICK_I = [
        [(0,0), (-2,0), (+1,0), (-2,+1), (+1,-2)],
        [(0,0), (-1,0), (+2,0), (-1,-2), (+2,+1)],
        [(0,0), (-1,0), (+2,0), (-1,-2), (+2,+1)],
        [(0,0), (+2,0), (-1,0), (+2,-1), (-1,+2)],
        [(0,0), (+2,0), (-1,0), (+2,-1), (-1,+2)],
        [(0,0), (+1,0), (-2,0), (+1,+2), (-2,-1)],
        [(0,0), (+1,0), (-2,0), (+1,+2), (-2,-1)],
        [(0,0), (-2,0), (+1,0), (-2,+1), (+1,-2)],
    ]
    kick_jlstz_asm = _format_kick_table(KICK_JLSTZ)
    kick_i_asm = _format_kick_table(KICK_I)
    title_mosaic_asm = _build_title_mosaic()
    psg_music_asm = _build_psg_music_asm()

    return f"""; PJ06-TETRIS PHASE 4 (PSG 3ch BGM, PINCH Tempo-Up, Enhanced SFX, NEXT Centering)
{COMMON_HEADER}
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
    LD B, $E0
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
    LD B, $04
    LD C, 7
    CALL VDP_WR_REG
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    ; Upload V2 3D-shaded tiles (0..31 = 256B, 192..219 = 224B) to Banks 0, 1, 2
    CALL LOAD_GAME_TILES_ALL
    CALL PSG_INIT
    EI

    ; Initialize persistent session config & high scores ONCE at boot
    LD HL, PERS_BASE
    LD DE, PERS_BASE + 1
    LD BC, 15
    LD (HL), 0
    LDIR
    LD A, 1
    LD (CFG_GHOST), A       ; Ghost ON by default
    LD A, $FF
    LD (HI_SPRINT_F), A
    LD (HI_SPRINT_F+1), A   ; Unset best 40L time = $FFFF
    LD A, $53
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
    CALL RENDER_CURRENT_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    CALL TET_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    LD A, (G_STATE)
    OR A
    JR Z, .hud_title
    CALL TET_DRAW_HUD_STATS
    JR .no_hud
.hud_title:
    CALL TITLE_DRAW_PANELS
.no_hud:

    CALL READ_INPUT
    LD A, (G_STATE)
    OR A
    JR Z, .st_title
    CP 1
    JR Z, .st_play
    CP 2
    JR Z, .st_pause
    CALL RESULT_UPDATE
    JR .after_upd
.st_title:
    CALL TITLE_UPDATE
    JR .after_upd
.st_play:
    CALL TET_UPDATE
    JR .after_upd
.st_pause:
    CALL PAUSE_UPDATE
.after_upd:
    CALL PSG_UPDATE
    JP MAIN_LOOP

LOAD_GAME_TILES_BANK0:
    DI
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT + 1536
    LD DE, VRAM_PGT0 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    LD HL, DATA_PCT + 1536
    LD DE, VRAM_PCT0 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    EI
    RET

LOAD_GAME_TILES_ALL:
    CALL LOAD_GAME_TILES_BANK0
    DI
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT + 1536
    LD DE, VRAM_PGT1 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    LD HL, DATA_PGT + 1536
    LD DE, VRAM_PGT2 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    LD HL, DATA_PCT + 1536
    LD DE, VRAM_PCT1 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    LD HL, DATA_PCT + 1536
    LD DE, VRAM_PCT2 + 1536
    LD BC, 264
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; STATE 0: V2 ORNATE TITLE SCREEN (Bank-0 256x64px 3D Banner + Banks 1-2 Menu)
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_STATE), A
    LD (TW_ACTIVE), A
    CALL DEBOUNCE_ALL_KEYS
    ; Blank display during bulk VRAM upload (100% glitch-free on real TMS9918A / C-BIOS MSX1!)
    DI
    CALL VDP_DISP_OFF
    LD HL, DATA_TITLE_PGT0
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_TITLE_PCT0
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    CALL TITLE_INIT_COLORS
    CALL TITLE_DRAW_PANELS
    CALL RENDER_CURRENT_PNT
    DI
    CALL BLIT_PNT_FULL
    CALL VDP_DISP_ON
    EI
    XOR A
    LD (G_DIRTY), A
    RET

TITLE_INIT_COLORS:
    ; Only touch Banks 1 & 2 (Bank 0 holds the 256x64px Title Banner!)
    LD A, $E4
    LD HL, VRAM_PCT1 + 256
    LD BC, 1280
    DI
    CALL VDP_FILLVM
    LD A, $E4
    LD HL, VRAM_PCT2 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    EI
    ; Row 9: MODE SELECT (Left Cyan), BEST RECORD (Right Cyan)
    LD A, 9
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 9
    LD B, 10
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    ; Rows 10..13 Left: Mode items Yellow ($B4)
    LD A, 10
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 12
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 14..15 Left: OPTIONS Cyan ($74), Rows 16..19 Yellow ($B4)
    LD A, 14
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 15
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 16
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 18
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 19
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 21..22 Left: START prompt Light Green ($34)
    LD A, 21
    LD B, 0
    LD D, 10
    LD E, $34
    CALL SIDE_SET_ROW_COL
    LD A, 22
    LD B, 0
    LD D, 10
    LD E, $34
    CALL SIDE_SET_ROW_COL
    ; Right panel Best Records values Yellow ($B4): rows 11, 13, 16
    LD A, 11
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 16
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Right panel CONTROLS header Cyan ($74): row 18
    LD A, 18
    LD B, 10
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    RET

TITLE_DRAW_PANELS:
    CALL SIDE_CLEAR_ALL

    ; Dividers (Left & Right, Banks 1 & 2)
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 114
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 161
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 11
    LD D, 8
    LD C, 140
    CALL SIDE_DRAW_HLINE

    ; Left Panel: Modes + Options (below Bank-0 Banner)
    LD HL, STR_T_MODE
    LD B, 8
    LD C, 73
    CALL SIDE_DRAW_STR

    ; Mode 0..2
    LD HL, STR_M_MARA
    LD B, 16
    LD C, 83
    CALL SIDE_DRAW_STR
    LD HL, STR_M_40L
    LD B, 16
    LD C, 93
    CALL SIDE_DRAW_STR
    LD HL, STR_M_ULT
    LD B, 16
    LD C, 103
    CALL SIDE_DRAW_STR

    ; Options header & items
    LD HL, STR_T_OPT
    LD B, 8
    LD C, 119
    CALL SIDE_DRAW_STR
    LD A, (CFG_DAS_OPT)
    OR A
    LD HL, STR_O_DAS_S
    JR Z, .td_d
    LD HL, STR_O_DAS_F
.td_d:
    LD B, 16
    LD C, 129
    CALL SIDE_DRAW_STR

    LD A, (CFG_GHOST)
    OR A
    LD HL, STR_O_GH_ON
    JR NZ, .td_g
    LD HL, STR_O_GH_OF
.td_g:
    LD B, 16
    LD C, 139
    CALL SIDE_DRAW_STR

    ; BGM Option (TYPE-A / TYPE-B / TYPE-C / OFF)
    LD A, (CFG_BGM)
    OR A
    JR Z, .td_ba
    CP 1
    JR Z, .td_bb
    CP 2
    JR Z, .td_bc
    LD HL, STR_O_BGM_O
    JR .td_bd
.td_ba: LD HL, STR_O_BGM_A
    JR .td_bd
.td_bb: LD HL, STR_O_BGM_B
    JR .td_bd
.td_bc: LD HL, STR_O_BGM_C
.td_bd:
    LD B, 16
    LD C, 149
    CALL SIDE_DRAW_STR

    ; Draw '>' cursor at MENU_CUR (0..5)
    LD A, (MENU_CUR)
    LD E, A
    LD D, 0
    LD HL, MENU_CUR_Y
    ADD HL, DE
    LD C, (HL)
    LD B, 8
    LD HL, STR_CUR
    CALL SIDE_DRAW_STR

    ; Start prompt
    LD HL, STR_T_GO1
    LD B, 8
    LD C, 168
    CALL SIDE_DRAW_STR
    LD HL, STR_T_GO2
    LD B, 8
    LD C, 177
    CALL SIDE_DRAW_STR

    ; Right Panel: Best Records + Controls
    LD HL, STR_T_BEST
    LD B, 88
    LD C, 73
    CALL SIDE_DRAW_STR

    LD HL, STR_M_MARA
    LD B, 88
    LD C, 82
    CALL SIDE_DRAW_STR
    LD HL, HI_MARA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 92
    LD C, 90
    CALL SIDE_DRAW_STR

    LD HL, STR_M_40L
    LD B, 88
    LD C, 100
    CALL SIDE_DRAW_STR
    LD HL, (HI_SPRINT_F)
    LD A, H
    AND L
    CP $FF
    JR NZ, .has_sp
    LD HL, STR_NO_TIME
    JR .dr_sp
.has_sp:
    LD A, (HI_SPRINT_M)
    LD B, A
    LD A, (HI_SPRINT_S)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
.dr_sp:
    LD B, 92
    LD C, 108
    CALL SIDE_DRAW_STR

    LD HL, STR_M_ULT
    LD B, 88
    LD C, 118
    CALL SIDE_DRAW_STR
    LD HL, HI_ULTRA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 92
    LD C, 128
    CALL SIDE_DRAW_STR

    LD HL, STR_T_CTRL
    LD B, 88
    LD C, 145
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 86
    LD C, 155
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 86
    LD C, 163
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 86
    LD C, 171
    CALL SIDE_DRAW_STR
    LD HL, STR_K4
    LD B, 86
    LD C, 179
    CALL SIDE_DRAW_STR

    ; Upload ONLY Banks 1 & 2 so Bank-0 3D Title Banner stays untouched!
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

MENU_CUR_Y:
    DB 83, 93, 103, 129, 139, 149

TITLE_UPDATE:
    ; UP edge -> cursor - 1
    LD HL, V_KEY_U
    CALL CHECK_EDGE
    JR Z, .tu_dn
    LD A, (MENU_CUR)
    OR A
    JR NZ, .tu_u1
    LD A, 6
.tu_u1:
    DEC A
    LD (MENU_CUR), A
    CP 3
    JR NC, .tu_u2
    LD (CFG_MODE), A
.tu_u2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_dn:
    ; DOWN edge -> cursor + 1
    LD HL, V_KEY_D
    CALL CHECK_EDGE
    JR Z, .tu_lr
    LD A, (MENU_CUR)
    INC A
    CP 6
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD (MENU_CUR), A
    CP 3
    JR NC, .tu_d2
    LD (CFG_MODE), A
.tu_d2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET

.tu_lr:
    ; LEFT or RIGHT edge -> toggle option if cursor on row 3, 4, or 5
    LD HL, V_KEY_L
    CALL CHECK_EDGE
    JR NZ, .tu_tog_l
    LD HL, V_KEY_R
    CALL CHECK_EDGE
    JR Z, .tu_st
.tu_tog_r:
    LD A, (MENU_CUR)
    CP 3
    JR Z, .tog_das
    CP 4
    JR Z, .tog_gh
    CP 5
    JR Z, .tog_bgm_r
    RET
.tu_tog_l:
    LD A, (MENU_CUR)
    CP 3
    JR Z, .tog_das
    CP 4
    JR Z, .tog_gh
    CP 5
    JR Z, .tog_bgm_l
    RET
.tog_das:
    LD A, (CFG_DAS_OPT)
    XOR 1
    LD (CFG_DAS_OPT), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET
.tog_gh:
    LD A, (CFG_GHOST)
    XOR 1
    LD (CFG_GHOST), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET
.tog_bgm_r:
    LD A, (CFG_BGM)
    INC A
    AND 3
    LD (CFG_BGM), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET
.tog_bgm_l:
    LD A, (CFG_BGM)
    DEC A
    AND 3
    LD (CFG_BGM), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

.tu_st:
    ; SPACE / RET / Z / X -> toggle if on option row, else START GAME!
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .tu_act
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR NZ, .tu_act
    LD HL, V_KEY_CW
    CALL CHECK_EDGE
    RET Z
.tu_act:
    LD A, (MENU_CUR)
    CP 3
    JR Z, .tog_das
    CP 4
    JR Z, .tog_gh
    CP 5
    JR Z, .tog_bgm_r
    LD (CFG_MODE), A
    CALL TET_START_GAME
    RET

; ============================================================================
; START GAME (Initializes Selected Mode: MARATHON / 40 LINES / ULTRA)
; ============================================================================
TET_START_GAME:
    LD A, (V_RNG)
    PUSH AF
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00B8
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    POP AF
    OR A
    JR NZ, .rng_ok
    LD A, $53
.rng_ok:
    LD (V_RNG), A

    ; Apply selected DAS/ARR option (STD 9F/2F vs FAST 7F/1F)
    LD A, (CFG_DAS_OPT)
    OR A
    JR NZ, .das_fast
    LD A, 9
    LD (CFG_DAS), A
    LD A, 2
    LD (CFG_ARR), A
    JR .das_set
.das_fast:
    LD A, 7
    LD (CFG_DAS), A
    LD A, 1
    LD (CFG_ARR), A
.das_set:

    LD A, 1
    LD (G_STATE), A         ; STATE = PLAYING
    LD (G_LEVEL), A
    CALL TET_SYNC_DROP_SPD
    LD A, $FF
    LD (P_HOLD), A
    LD (G_REN), A

    ; Mode-specific timer init (ULTRA starts at 02:00)
    LD A, (CFG_MODE)
    CP 2
    JR NZ, .tm_up
    LD A, 2
    LD (G_MIN), A
    XOR A
    LD (G_SEC), A
    LD (G_SEC_F), A
.tm_up:
    CALL BAG_INIT
    CALL TET_SPAWN_NEXT

    DI
    CALL VDP_DISP_OFF
    EI
    CALL LOAD_GAME_TILES_BANK0
    CALL TET_INIT_SIDE_PANELS
    CALL TET_DRAW_HUD_STATS
    CALL RENDER_CURRENT_PNT
    DI
    CALL BLIT_PNT_FULL
    CALL VDP_DISP_ON
    EI
    CALL DEBOUNCE_ALL_KEYS
    XOR A
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A

    ; Mode-specific boot callout
    LD A, (CFG_MODE)
    OR A
    JR Z, .lb_m
    CP 1
    JR Z, .lb_s
    LD HL, MSG_M_ULT
    JR .lb_go
.lb_m:
    LD HL, MSG_M_MARA
    JR .lb_go
.lb_s:
    LD HL, MSG_M_40L
.lb_go:
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
    RET

; ============================================================================
; STATE 2: PAUSE (Anti-cheat hidden well, ESC/F1/SPACE resume, Q title)
; ============================================================================
PAUSE_UPDATE:
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    JR NZ, .p_res
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .p_res
    LD HL, V_KEY_Q
    CALL CHECK_EDGE
    RET Z
    CALL ENTER_TITLE
    RET
.p_res:
    LD A, 1
    LD (G_STATE), A
    LD (G_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS
    LD HL, MSG_RES
    CALL TET_LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    RET

; ============================================================================
; STATE 3: RESULT / GAME OVER (Session Best Records + 1-Button Retry / Q Title)
; ============================================================================
TRIGGER_RESULT:
    ; Input: A = G_RESULT (0=GAME OVER, 1=40L CLEAR, 2=TIME UP)
    LD (G_RESULT), A
    LD A, 3
    LD (G_STATE), A
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS

    ; Check & update session Best Records
    XOR A
    LD (G_NEW_REC), A
    LD A, (CFG_MODE)
    OR A
    JR Z, .rec_mara
    CP 1
    JR Z, .rec_40l
    ; Ultra Best Score
    LD HL, HI_ULTRA
    CALL CMP_SCORE_GT_HL
    JR NC, .rec_done
    LD HL, G_SCORE
    LD DE, HI_ULTRA
    LD BC, 3
    LDIR
    LD A, 1
    LD (G_NEW_REC), A
    JR .rec_done
.rec_mara:
    LD HL, HI_MARA
    CALL CMP_SCORE_GT_HL
    JR NC, .rec_done
    LD HL, G_SCORE
    LD DE, HI_MARA
    LD BC, 3
    LDIR
    LD A, 1
    LD (G_NEW_REC), A
    JR .rec_done
.rec_40l:
    ; Only record 40L best time if actually cleared (G_RESULT == 1)
    LD A, (G_RESULT)
    CP 1
    JR NZ, .rec_done
    LD HL, (G_TOTAL_F)
    LD DE, (HI_SPRINT_F)
    OR A
    SBC HL, DE
    JR NC, .rec_done
    LD HL, (G_TOTAL_F)
    LD (HI_SPRINT_F), HL
    LD A, (G_MIN)
    LD (HI_SPRINT_M), A
    LD A, (G_SEC)
    LD (HI_SPRINT_S), A
    LD A, 1
    LD (G_NEW_REC), A

.rec_done:
    LD A, (G_RESULT)
    OR A
    JR Z, .res_go
    CP 1
    JR Z, .res_40
    LD HL, MSG_TIMEUP
    LD A, 7
    JR .res_log
.res_40:
    LD HL, MSG_40CLR
    LD A, 7
    JR .res_log
.res_go:
    LD HL, MSG_GO1
    LD A, 5
.res_log:
    CALL PLAY_SFX
    CALL TET_LOG_PUSH_INSTANT
    LD A, (G_NEW_REC)
    OR A
    JR Z, .res_no_nr
    LD HL, MSG_NEWREC
    CALL TET_LOG_PUSH_INSTANT
    JR .res_p2
.res_no_nr:
    LD HL, MSG_RETRY_H
    CALL TET_LOG_PUSH_INSTANT
.res_p2:
    LD HL, MSG_GO2
    CALL TET_LOG_PUSH
    RET

RESULT_UPDATE:
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .ru_retry
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR NZ, .ru_retry
    LD HL, V_KEY_Q
    CALL CHECK_EDGE
    JR NZ, .ru_title
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    RET Z
.ru_title:
    CALL ENTER_TITLE
    RET
.ru_retry:
    CALL TET_START_GAME
    RET

; ============================================================================
; GAMEPLAY HELPERS (Gravity Sync, 7-Bag, Side Panel HUD)
; ============================================================================
TET_SYNC_DROP_SPD:
    LD A, (G_LEVEL)
    OR A
    JR NZ, .ts1
    LD A, 1
.ts1:
    CP 16
    JR C, .ts2
    LD A, 15
.ts2:
    DEC A
    LD E, A
    LD D, 0
    LD HL, GRAV_TABLE
    ADD HL, DE
    LD A, (HL)
    LD (G_DROP_SPD), A
    RET

BAG_INIT:
    CALL BAG_FILL_NEXT
    LD HL, BAG_NXT
    LD DE, BAG_CUR
    LD BC, 7
    LDIR
    CALL BAG_FILL_NEXT
    XOR A
    LD (BAG_IDX), A
    RET

BAG_FILL_NEXT:
    LD HL, BAG_NXT
    XOR A
    LD B, 7
.bf_f:
    LD (HL), A
    INC HL
    INC A
    DJNZ .bf_f
    LD B, 6
.bf_sh:
    PUSH BC
    CALL NEXT_RNG
    LD C, B
    INC C
.bf_mod:
    CP C
    JR C, .bf_md
    SUB C
    JR .bf_mod
.bf_md:
    LD E, A
    LD D, 0
    LD HL, BAG_NXT
    ADD HL, DE
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, BAG_NXT
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    POP BC
    DJNZ .bf_sh
    RET

BAG_POP:
    LD A, (BAG_IDX)
    LD E, A
    LD D, 0
    LD HL, BAG_CUR
    ADD HL, DE
    LD A, (HL)
    PUSH AF
    LD A, (BAG_IDX)
    INC A
    CP 7
    JR C, .bp_ok
    LD HL, BAG_NXT
    LD DE, BAG_CUR
    LD BC, 7
    LDIR
    CALL BAG_FILL_NEXT
    XOR A
.bp_ok:
    LD (BAG_IDX), A
    POP AF
    RET

TET_INIT_SIDE_PANELS:
    CALL SIDE_CLEAR_ALL
    LD A, $E4
    LD HL, VRAM_PCT0 + 256
    LD BC, 1280
    DI
    CALL VDP_FILLVM
    LD A, $E4
    LD HL, VRAM_PCT1 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    LD A, $E4
    LD HL, VRAM_PCT2 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    EI

    ; Row 1: Left mode title White ($F4), Right badge Cyan ($74)
    LD A, 1
    LD B, 0
    LD D, 10
    LD E, $F4
    CALL SIDE_SET_ROW_COL
    LD A, 1
    LD B, 10
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    ; Row 2: HOLD / NEXT Yellow ($B4)
    LD A, 2
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Left labels Cyan ($74): Row 8 SCORE, Row 11 LINES, Row 14 LEVEL, Row 17 TIME
    LD A, 8
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 14
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    ; Left values Yellow ($B4): Row 9, 12, 15, 18
    LD A, 9
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 12
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 15
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 18
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 20 Left: B2B / REN Status Light Green ($34)
    LD A, 20
    LD B, 0
    LD D, 10
    LD E, $34
    CALL SIDE_SET_ROW_COL
    ; Row 16 Right: LOG Cyan ($74), Row 21 Active White ($F4)
    LD A, 16
    LD B, 10
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 21
    LD B, 10
    LD D, 10
    LD E, $F4
    CALL SIDE_SET_ROW_COL

    ; Double-bevel dividers on side panels
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 59
    CALL SIDE_DRAW_HLINE
    LD A, $AA
    LD B, 1
    LD D, 8
    LD C, 61
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 156
    CALL SIDE_DRAW_HLINE
    LD A, $AA
    LD B, 1
    LD D, 8
    LD C, 158
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 11
    LD D, 8
    LD C, 123
    CALL SIDE_DRAW_HLINE
    LD A, $AA
    LD B, 11
    LD D, 8
    LD C, 125
    CALL SIDE_DRAW_HLINE

    ; Left Panel Mode Header
    LD A, (CFG_MODE)
    OR A
    JR Z, .hd_m
    CP 1
    JR Z, .hd_s
    LD HL, STR_M_ULT
    JR .hd_d
.hd_m:
    LD HL, STR_M_MARA
    JR .hd_d
.hd_s:
    LD HL, STR_M_40L
.hd_d:
    LD B, 8
    LD C, 9
    CALL SIDE_DRAW_STR
    ; Centered HOLD header above HOLD box (cols 2..7 = px 16..63 -> center x=28)
    LD HL, STR_HOLD
    LD B, 28
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR
    LD A, (CFG_MODE)
    CP 1
    LD HL, STR_LINES
    JR NZ, .hd_l
    LD HL, STR_LEFT
.hd_l:
    LD B, 8
    LD C, 89
    CALL SIDE_DRAW_STR
    LD HL, STR_LEVEL
    LD B, 8
    LD C, 113
    CALL SIDE_DRAW_STR
    LD HL, STR_TIME
    LD B, 8
    LD C, 137
    CALL SIDE_DRAW_STR

    ; Compact footer hint
    LD HL, STR_ESC_P
    LD B, 6
    LD C, 177
    CALL SIDE_DRAW_STR

    ; Right Panel Static Text
    LD HL, STR_BADGE
    LD B, 92
    LD C, 9
    CALL SIDE_DRAW_STR
    ; Centered NEXT header above NEXT boxes (cols 23..28 = side px 88..135 -> center x=100)
    LD HL, STR_NEXT
    LD B, 100
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 88
    LD C, 129
    CALL SIDE_DRAW_STR

    CALL SIDE_UPLOAD_ALL
    RET

TET_DRAW_HUD_STATS:
    LD B, 1
    LD D, 8
    LD C, 72
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 1
    LD D, 8
    LD C, 96
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 1
    LD D, 8
    LD C, 120
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 1
    LD D, 8
    LD C, 144
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 10
    LD C, 160
    LD E, 8
    CALL SIDE_CLEAR_RECT

    ; 7-digit 24-bit Score
    LD HL, G_SCORE
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 8
    LD C, 73
    CALL SIDE_DRAW_STR

    ; Lines (or Remaining Lines in 40L Sprint!)
    LD A, (CFG_MODE)
    CP 1
    JR NZ, .dr_ln_n
    LD A, (G_LINES)
    CP 40
    JR C, .dr_ln_r
    LD A, 40
.dr_ln_r:
    LD B, A
    LD A, 40
    SUB B
    LD L, A
    LD H, 0
    JR .dr_ln_go
.dr_ln_n:
    LD HL, (G_LINES)
.dr_ln_go:
    CALL FMT_DEC3_16B
    LD HL, NUM_STR
    LD B, 12
    LD C, 97
    CALL SIDE_DRAW_STR

    ; Level (+ 20G tag at Lv.15)
    LD A, (G_LEVEL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 12
    LD C, 121
    CALL SIDE_DRAW_STR
    LD A, (G_DROP_SPD)
    OR A
    JR NZ, .no_20g_tag
    LD HL, STR_20G
    LD B, 32
    LD C, 121
    CALL SIDE_DRAW_STR
.no_20g_tag:

    ; Live Timer MM:SS (row 18, y=145)
    LD A, (G_MIN)
    LD B, A
    LD A, (G_SEC)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
    LD B, 12
    LD C, 145
    CALL SIDE_DRAW_STR

    ; B2B & REN live badge (row 20, y=161)
    LD A, (G_B2B)
    OR A
    JR Z, .chk_ren_b
    LD HL, STR_B2B_TAG
    LD B, 6
    LD C, 161
    CALL SIDE_DRAW_STR
.chk_ren_b:
    LD A, (G_REN)
    CP $FF
    JR Z, .up_hud
    OR A
    JR Z, .up_hud
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 32
    LD C, 161
    CALL SIDE_DRAW_STR
    LD HL, STR_REN_TAG
    LD B, 46
    LD C, 161
    CALL SIDE_DRAW_STR
.up_hud:
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

TET_LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 10
    LD D, 10
    LD C, 142
    LD E, 38
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 84
    LD C, 144
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 84
    LD C, 156
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 84
    LD C, 169
    CALL SIDE_DRAW_STR
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

TET_LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD B, 10
    LD D, 10
    LD C, 142
    LD E, 38
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 84
    LD C, 144
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 84
    LD C, 156
    CALL SIDE_DRAW_STR
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 84
    LD (TW_X), A
    LD A, 169
    LD (TW_Y), A
    RET

TET_LOG_TICK:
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
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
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

; ============================================================================
; SPAWN, HOLD & LOCK RESET
; ============================================================================
TET_SPAWN_NEXT:
    CALL BAG_POP
    LD (P_TYPE), A
    XOR A
    LD (P_HOLD_USED), A
    JR TET_SPAWN_CURRENT

TET_SPAWN_CURRENT:
    XOR A
    LD (P_ROT), A
    LD (G_LOCK_TMR), A
    LD (G_LOCK_RST), A
    LD (G_LOCK_ON), A
    LD (G_DROP_TMR), A
    LD (P_LAST_ROT), A
    LD (P_KICK_IDX), A
    LD A, 3
    LD (P_X), A
    LD A, 4
    LD (P_Y), A
    LD (P_LOWEST_Y), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    LD A, 3
    LD (P_Y), A
    LD (P_LOWEST_Y), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    ; Block Out -> Result (GAME OVER)
    XOR A
    CALL TRIGGER_RESULT
    RET
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

TET_DO_HOLD:
    LD A, (P_HOLD_USED)
    OR A
    RET NZ
    LD A, 1
    LD (P_HOLD_USED), A
    LD A, (P_HOLD)
    CP $FF
    JR NZ, .h_swap
    LD A, (P_TYPE)
    LD (P_HOLD), A
    CALL BAG_POP
    LD (P_TYPE), A
    JR .h_fin
.h_swap:
    LD B, A
    LD A, (P_TYPE)
    LD (P_HOLD), A
    LD A, B
    LD (P_TYPE), A
.h_fin:
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_HOLD
    CALL TET_LOG_PUSH
    CALL TET_SPAWN_CURRENT
    RET

TET_ON_LOCK_RESET:
    LD A, (G_LOCK_ON)
    OR A
    RET Z
    LD A, (G_LOCK_RST)
    CP 15
    RET NC
    INC A
    LD (G_LOCK_RST), A
    XOR A
    LD (G_LOCK_TMR), A
    RET

; ============================================================================
; SRS ROTATION WITH FULL 5-TEST WALL KICK TABLE
; ============================================================================
TET_TRY_ROTATE:
    LD (TMP_6), A
    LD A, (P_TYPE)
    CP 1
    RET Z

    LD A, (P_X)
    LD (TMP_1), A
    LD A, (P_Y)
    LD (TMP_2), A
    LD A, (P_ROT)
    LD (TMP_3), A

    ADD A, A
    LD B, A
    LD A, (TMP_6)
    ADD A, B
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0

    LD A, (P_TYPE)
    OR A
    JR NZ, .use_jlstz
    LD HL, KICK_I
    JR .got_tbl
.use_jlstz:
    LD HL, KICK_JLSTZ
.got_tbl:
    ADD HL, DE

    LD A, (TMP_6)
    OR A
    JR NZ, .do_ccw
    LD A, (TMP_3)
    INC A
    AND 3
    JR .set_nr
.do_ccw:
    LD A, (TMP_3)
    DEC A
    AND 3
.set_nr:
    LD (P_ROT), A

    XOR A
    LD (P_KICK_IDX), A
    LD B, 5
.kick_lp:
    PUSH BC
    PUSH HL
    LD A, (HL)
    LD B, A
    LD A, (TMP_1)
    ADD A, B
    LD (P_X), A
    INC HL
    LD A, (HL)
    LD B, A
    LD A, (TMP_2)
    ADD A, B
    LD (P_Y), A
    CALL TET_CHECK_FIT
    POP HL
    POP BC
    JR Z, .rot_ok
    INC HL
    INC HL
    LD A, (P_KICK_IDX)
    INC A
    LD (P_KICK_IDX), A
    DJNZ .kick_lp

    LD A, (TMP_1)
    LD (P_X), A
    LD A, (TMP_2)
    LD (P_Y), A
    LD A, (TMP_3)
    LD (P_ROT), A
    RET

.rot_ok:
    LD A, 1
    LD (P_LAST_ROT), A
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 1
    CALL PLAY_SFX
    RET

; ============================================================================
; GAME CLOCK TICK (Counts UP for Marathon/40L, DOWN from 02:00 for Ultra)
; ============================================================================
TET_TICK_CLOCK:
    LD HL, (G_TOTAL_F)
    INC HL
    LD (G_TOTAL_F), HL

    LD A, (CFG_MODE)
    CP 2
    JR Z, .clk_down

    ; Count UP
    LD HL, G_SEC_F
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, G_SEC
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    LD HL, G_MIN
    LD A, (HL)
    CP 99
    RET NC
    INC (HL)
    RET

.clk_down:
    ; Count DOWN from 02:00 (Ultra mode)
    LD A, (G_SEC_F)
    OR A
    JR NZ, .cd_f
    LD A, (G_SEC)
    OR A
    JR NZ, .cd_s
    LD A, (G_MIN)
    OR A
    JR Z, .cd_zero
    DEC A
    LD (G_MIN), A
    LD A, 59
    LD (G_SEC), A
    LD (G_SEC_F), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.cd_s:
    DEC A
    LD (G_SEC), A
    LD A, 59
    LD (G_SEC_F), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.cd_f:
    DEC A
    LD (G_SEC_F), A
    RET
.cd_zero:
    ; TIME UP!
    LD A, 2
    CALL TRIGGER_RESULT
    RET

; ============================================================================
; STATE 1: MAIN GAMEPLAY UPDATE (60fps)
; ============================================================================
TET_UPDATE:
    ; Check Pause edge (ESC / F1)
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    JR Z, .no_pse
    LD A, 2
    LD (G_STATE), A
    LD A, 1
    LD (G_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS
    LD HL, MSG_PAUSED
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_P_HINT1
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_P_HINT2
    CALL TET_LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    RET
.no_pse:

    ; Tick Game Clock (may trigger Ultra TIME UP!)
    CALL TET_TICK_CLOCK
    LD A, (G_STATE)
    CP 1
    RET NZ

    ; Keep DAS charge alive across Clear Flash & ARE
    CALL TET_TICK_DAS_ONLY

    ; 0a. 12F Line Clear Flash
    LD A, (G_CLR_TMR)
    OR A
    JR Z, .no_clr_anim
    DEC A
    LD (G_CLR_TMR), A
    JR Z, .fin_clr_anim
    AND 1
    RET NZ
    LD A, 1
    LD (G_DIRTY), A
    RET
.fin_clr_anim:
    CALL TET_FINISH_LINE_CLEAR
    RET
.no_clr_anim:

    ; 0b. 2F ARE delay
    LD A, (G_ARE_TMR)
    OR A
    JR Z, .no_are
    DEC A
    LD (G_ARE_TMR), A
    RET NZ
    CALL TET_SPAWN_NEXT
    RET
.no_are:

    ; 1. HOLD edge
    LD HL, V_KEY_HLD
    CALL CHECK_EDGE
    JR Z, .chk_cw
    CALL TET_DO_HOLD
    RET

.chk_cw:
    ; 2. Rotate CW edge
    LD HL, V_KEY_CW
    CALL CHECK_EDGE
    JR Z, .chk_ccw
    XOR A
    CALL TET_TRY_ROTATE

.chk_ccw:
    ; 3. Rotate CCW edge
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR Z, .chk_drp
    LD A, 1
    CALL TET_TRY_ROTATE

.chk_drp:
    ; 4. Hard Drop edge (UP or SPACE)
    LD HL, V_KEY_U
    CALL CHECK_EDGE
    JR NZ, .do_hd
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR Z, .chk_lr
.do_hd:
    XOR A
    LD (TMP_7), A
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR NZ, .hd_done
    LD HL, TMP_7
    INC (HL)
    JR .hd_lp
.hd_done:
    LD HL, P_Y
    DEC (HL)
    LD A, (TMP_7)
    OR A
    JR Z, .hd_lock
    ADD A, A
    LD E, A
    LD D, 0
    CALL ADD_SCORE_DE
    LD A, 1
    LD (HUD_DIRTY), A
    XOR A
    LD (P_LAST_ROT), A
.hd_lock:
    LD A, 9
    CALL PLAY_SFX
    CALL TET_LOCK_AND_CLEAR
    RET

.chk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, (V_DAS_L)
    CP 1
    JR Z, .mv_l
    LD B, A
    LD A, (CFG_DAS)
    CP B
    JR NC, .chk_r
    LD A, B
    LD HL, CFG_DAS
    SUB (HL)
    LD C, A
    LD A, (CFG_ARR)
    CP 1
    JR Z, .mv_l
    LD A, C
    AND 1
    JR NZ, .chk_r
.mv_l:
    LD HL, P_X
    DEC (HL)
    CALL TET_CHECK_FIT
    JR Z, .ml_ok
    LD HL, P_X
    INC (HL)
    JR .chk_r
.ml_ok:
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 8
    CALL PLAY_SFX

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_grav
    LD A, (V_DAS_R)
    CP 1
    JR Z, .mv_r
    LD B, A
    LD A, (CFG_DAS)
    CP B
    JR NC, .chk_grav
    LD A, B
    LD HL, CFG_DAS
    SUB (HL)
    LD C, A
    LD A, (CFG_ARR)
    CP 1
    JR Z, .mv_r
    LD A, C
    AND 1
    JR NZ, .chk_grav
.mv_r:
    LD HL, P_X
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .mr_ok
    LD HL, P_X
    DEC (HL)
    JR .chk_grav
.mr_ok:
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 8
    CALL PLAY_SFX

.chk_grav:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    PUSH AF
    LD HL, P_Y
    DEC (HL)
    POP AF
    JR NZ, .is_grounded

    XOR A
    LD (G_LOCK_ON), A
    LD A, (G_DROP_SPD)
    OR A
    JR NZ, .grav_norm

    ; 20G Instant Ground Drop!
.g20_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .g20_lp
    LD HL, P_Y
    DEC (HL)
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_UPDATE_LOWEST_Y
    RET

.grav_norm:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .cg_c
    CP 2
    JR C, .cg_c
    LD A, 2
.cg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, (V_KEY_D)
    OR A
    JR Z, .no_sd_pts
    LD DE, 1
    CALL ADD_SCORE_DE
    LD A, 1
    LD (HUD_DIRTY), A
.no_sd_pts:
    CALL TET_UPDATE_LOWEST_Y
    RET

.is_grounded:
    LD A, 1
    LD (G_LOCK_ON), A
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 30
    JR NC, .do_lock
    CP 18
    RET C
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, 1
    LD (G_DIRTY), A
    RET
.do_lock:
    CALL TET_LOCK_AND_CLEAR
    RET

TET_UPDATE_LOWEST_Y:
    LD A, (P_Y)
    LD HL, P_LOWEST_Y
    CP (HL)
    RET C
    RET Z
    LD (HL), A
    XOR A
    LD (G_LOCK_RST), A
    LD (G_LOCK_TMR), A
    RET

TET_TICK_DAS_ONLY:
    LD A, (V_KEY_L)
    OR A
    JR Z, .td_nl
    LD HL, V_DAS_L
    LD A, (HL)
    CP 200
    JR NC, .td_r
    INC (HL)
    JR .td_r
.td_nl:
    XOR A
    LD (V_DAS_L), A
.td_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .td_nr
    LD HL, V_DAS_R
    LD A, (HL)
    CP 200
    RET NC
    INC (HL)
    RET
.td_nr:
    XOR A
    LD (V_DAS_R), A
    RET

; ============================================================================
; SHAPE LOOKUP, COLLISION & T-SPIN 3-CORNER DETECTION
; ============================================================================
GET_SHAPE_IX:
    LD A, (P_TYPE)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (P_ROT)
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, TET_SHAPES
    ADD HL, DE
    PUSH HL
    POP IX
    RET

TET_CHECK_FIT:
    CALL GET_SHAPE_IX
    LD B, 4
.cf_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    CP 10
    JR NC, .cf_no
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    CP 24
    JR NC, .cf_no
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .cf_no
    INC IX
    INC IX
    DJNZ .cf_lp
    XOR A
    RET
.cf_no:
    OR 1
    RET

IS_CELL_SOLID:
    LD A, B
    CP 10
    JR NC, .ics_yes
    LD A, C
    CP 24
    JR NC, .ics_yes
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .ics_no
.ics_yes:
    LD A, 1
    RET
.ics_no:
    XOR A
    RET

DETECT_TSPIN:
    XOR A
    LD (G_TSPIN), A
    LD A, (P_TYPE)
    CP 2
    RET NZ
    LD A, (P_LAST_ROT)
    OR A
    RET Z

    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_0), A

    LD A, (P_X)
    ADD A, 2
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_1), A

    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    ADD A, 2
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_2), A

    LD A, (P_X)
    ADD A, 2
    LD B, A
    LD A, (P_Y)
    ADD A, 2
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_3), A

    LD A, (TMP_0)
    LD HL, TMP_1
    ADD A, (HL)
    INC HL
    ADD A, (HL)
    INC HL
    ADD A, (HL)
    CP 3
    RET C

    LD A, (P_KICK_IDX)
    CP 4
    JR Z, .ts_norm

    LD A, (P_ROT)
    OR A
    JR Z, .fr0
    CP 1
    JR Z, .fr1
    CP 2
    JR Z, .fr2
    LD A, (TMP_0)
    LD HL, TMP_2
    ADD A, (HL)
    JR .chk_fr
.fr0:
    LD A, (TMP_0)
    LD HL, TMP_1
    ADD A, (HL)
    JR .chk_fr
.fr1:
    LD A, (TMP_1)
    LD HL, TMP_3
    ADD A, (HL)
    JR .chk_fr
.fr2:
    LD A, (TMP_2)
    LD HL, TMP_3
    ADD A, (HL)
.chk_fr:
    CP 2
    JR Z, .ts_norm
    LD A, 1
    LD (G_TSPIN), A
    RET
.ts_norm:
    LD A, 2
    LD (G_TSPIN), A
    RET

; ============================================================================
; PIECE LOCK, T-SPIN, 12F FLASH & LINE CLEAR COMPLETION
; ============================================================================
TET_LOCK_AND_CLEAR:
    CALL DETECT_TSPIN

    CALL GET_SHAPE_IX
    LD A, (P_TYPE)
    ADD A, 3
    LD (TMP_0), A
    XOR A
    LD (TMP_5), A
    LD B, 4
.lk_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    CP 4
    JR C, .lk_buf
    LD HL, TMP_5
    INC (HL)
.lk_buf:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .lk_lp

    LD A, (TMP_5)
    OR A
    JR NZ, .scan_full
    ; Lock Out -> Game Over!
    XOR A
    CALL TRIGGER_RESULT
    RET

.scan_full:
    XOR A
    LD (CLR_CNT), A
    LD D, 0
.sf_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    LD B, 10
.sf_chk:
    LD A, (HL)
    OR A
    JR Z, .sf_nxt
    INC HL
    DJNZ .sf_chk
    LD A, (CLR_CNT)
    CP 4
    JR NC, .sf_nxt
    LD E, A
    LD HL, CLR_ROWS
    LD B, 0
    LD C, E
    ADD HL, BC
    LD (HL), D
    INC A
    LD (CLR_CNT), A
.sf_nxt:
    INC D
    LD A, D
    CP 24
    JR C, .sf_row

    LD A, (CLR_CNT)
    OR A
    JR NZ, .has_clears

    LD A, $FF
    LD (G_REN), A
    LD A, (G_TSPIN)
    OR A
    JR Z, .no_ts0
    LD HL, G_TSPIN_CNT
    INC (HL)
    CP 2
    JR Z, .ts0_n
    LD DE, 100
    CALL ADD_SCORE_DE_X_LVL
    LD HL, MSG_TS_MINI
    JR .ts0_log
.ts0_n:
    LD DE, 400
    CALL ADD_SCORE_DE_X_LVL
    LD HL, MSG_TSPIN
.ts0_log:
    CALL TET_LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 7
    CALL PLAY_SFX
    JR .go_are
.no_ts0:
    LD A, (SFX_TMR)
    OR A
    JR NZ, .go_are
    LD A, 2
    CALL PLAY_SFX
.go_are:
    CALL CHECK_PINCH
    LD A, 2
    LD (G_ARE_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET

.has_clears:
    LD A, 12
    LD (G_CLR_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, (CLR_CNT)
    CP 4
    JR Z, .hc_fan
    LD A, (G_TSPIN)
    OR A
    JR NZ, .hc_fan
    LD A, 3
    CALL PLAY_SFX
    RET
.hc_fan:
    LD A, 7
    CALL PLAY_SFX
    RET

; Check stack height >= 15 rows (any cell in RAM_BOARD rows 0..9 = 100B)
CHECK_PINCH:
    LD HL, RAM_BOARD
    LD B, 100
.cp_lp:
    LD A, (HL)
    OR A
    JR NZ, .cp_hi
    INC HL
    DJNZ .cp_lp
    XOR A
    LD (G_PINCH), A
    RET
.cp_hi:
    LD A, (G_PINCH)
    OR A
    RET NZ
    LD A, 1
    LD (G_PINCH), A
    LD HL, MSG_PINCH
    CALL TET_LOG_PUSH
    RET

TET_FINISH_LINE_CLEAR:
    LD A, (CLR_CNT)
    LD B, A
    LD IX, CLR_ROWS
.col_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .col_top0
    LD E, A
.col_sh:
    PUSH DE
    LD A, E
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, RAM_BOARD / 256
    SUB 10
    LD L, A
    LD H, RAM_BOARD / 256
    LD BC, 10
    LDIR
    POP DE
    DEC E
    JR NZ, .col_sh
.col_top0:
    LD HL, RAM_BOARD
    LD B, 10
.col_z0:
    LD (HL), 0
    INC HL
    DJNZ .col_z0
    INC IX
    POP BC
    DJNZ .col_lp

    XOR A
    LD (TMP_6), A
    LD A, (G_TSPIN)
    OR A
    JR NZ, .sc_tspin

    LD A, (CLR_CNT)
    CP 1
    JR Z, .sc_1
    CP 2
    JR Z, .sc_2
    CP 3
    JR Z, .sc_3
    LD DE, 800
    LD A, 1
    LD (TMP_6), A
    LD HL, MSG_TETRIS
    JR .sc_got
.sc_1:
    LD DE, 100
    LD HL, MSG_SINGLE
    JR .sc_got
.sc_2:
    LD DE, 300
    LD HL, MSG_DOUBLE
    JR .sc_got
.sc_3:
    LD DE, 500
    LD HL, MSG_TRIPLE
    JR .sc_got

.sc_tspin:
    LD HL, G_TSPIN_CNT
    INC (HL)
    LD A, 1
    LD (TMP_6), A
    LD A, (G_TSPIN)
    CP 1
    JR Z, .sc_ts_mini
    LD A, (CLR_CNT)
    CP 1
    JR Z, .tsn1
    CP 2
    JR Z, .tsn2
    LD DE, 1600
    LD HL, MSG_TST
    JR .sc_got
.tsn1:
    LD DE, 800
    LD HL, MSG_TSS
    JR .sc_got
.tsn2:
    LD DE, 1200
    LD HL, MSG_TSD
    JR .sc_got
.sc_ts_mini:
    LD A, (CLR_CNT)
    CP 1
    JR Z, .tsm1
    LD DE, 400
    LD HL, MSG_TSM2
    JR .sc_got
.tsm1:
    LD DE, 200
    LD HL, MSG_TSM1

.sc_got:
    PUSH HL
    LD A, (TMP_6)
    OR A
    JR Z, .b2b_break
    LD A, (G_B2B)
    OR A
    JR Z, .b2b_set
    LD H, D
    LD L, E
    SRL H
    RR L
    ADD HL, DE
    EX DE, HL
    LD A, 1
    LD (TMP_7), A
    JR .b2b_done
.b2b_set:
    LD A, 1
    LD (G_B2B), A
    XOR A
    LD (TMP_7), A
    JR .b2b_done
.b2b_break:
    XOR A
    LD (G_B2B), A
    LD (TMP_7), A
.b2b_done:
    CALL ADD_SCORE_DE_X_LVL
    POP HL
    CALL TET_LOG_PUSH

    LD A, (TMP_7)
    OR A
    JR Z, .chk_ren
    LD HL, MSG_B2B
    CALL TET_LOG_PUSH_INSTANT

.chk_ren:
    LD HL, G_REN
    INC (HL)
    LD A, (HL)
    OR A
    JR Z, .chk_pc
    ; Update G_MAX_REN
    LD HL, G_MAX_REN
    CP (HL)
    JR C, .ren_add
    LD (HL), A
.ren_add:
    LD B, A
    LD DE, 50
.ren_lp:
    PUSH BC
    CALL ADD_SCORE_DE_X_LVL
    POP BC
    DJNZ .ren_lp

.chk_pc:
    LD HL, RAM_BOARD
    LD B, 240
.pc_lp:
    LD A, (HL)
    OR A
    JR NZ, .no_pc
    INC HL
    DJNZ .pc_lp
    LD A, (CLR_CNT)
    CP 1
    JR Z, .pc1
    CP 2
    JR Z, .pc2
    CP 3
    JR Z, .pc3
    LD DE, 2000
    JR .pc_add
.pc1: LD DE, 800
    JR .pc_add
.pc2: LD DE, 1200
    JR .pc_add
.pc3: LD DE, 1800
.pc_add:
    CALL ADD_SCORE_DE_X_LVL
    LD HL, MSG_PC
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX

.no_pc:
    LD HL, (G_LINES)
    LD A, (CLR_CNT)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (G_LINES), HL

    ; Mode 1 (40 LINES SPRINT): check if >= 40 lines cleared!
    LD A, (CFG_MODE)
    CP 1
    JR NZ, .chk_lvup
    LD A, H
    OR A
    JR NZ, .win_40l
    LD A, L
    CP 40
    JR C, .no_lvup          ; Stay Lv.1 in 40L Sprint!
.win_40l:
    XOR A
    LD (CLR_CNT), A
    LD A, 1                 ; G_RESULT = 1 (40L CLEAR!)
    CALL TRIGGER_RESULT
    RET

.chk_lvup:
    ; Marathon / Ultra: level up every 10 lines (max Lv.15)
    LD HL, (G_LINES)
    LD B, 1
    LD DE, 10
.lv_div:
    OR A
    SBC HL, DE
    JR C, .lv_done
    INC B
    LD A, B
    CP 15
    JR C, .lv_div
    LD B, 15
.lv_done:
    LD A, (G_LEVEL)
    CP B
    JR NC, .no_lvup
    LD A, B
    LD (G_LEVEL), A
    CALL TET_SYNC_DROP_SPD
    LD HL, MSG_LVUP
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
.no_lvup:
    CALL CHECK_PINCH
    XOR A
    LD (CLR_CNT), A
    LD A, 2
    LD (G_ARE_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; V2 PNT RENDER DISPATCH (Full-Width Banner Title vs Metallic Bezel Well / Pause)
; ============================================================================
RENDER_CURRENT_PNT:
    ; Dispatch Title Screen first (Bank 0 = full 256x64px 3D Banner tiles 0..255!)
    LD A, (G_STATE)
    OR A
    JP Z, .ren_title

    ; Gameplay / Pause / Result: Fill Left (0..9) & Right (22..31) side-panel tile IDs
    LD HL, RAM_PNT_BUF
    LD D, 0
.fp_r:
    LD A, D
    AND 7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD B, 10
.fp_l:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_l
    PUSH AF
    LD A, 220               ; Dark-blue off-board background for rows 0, 1, 23
    LD B, 12
.fp_m:
    LD (HL), A
    INC HL
    DJNZ .fp_m
    POP AF
    LD B, 10
.fp_rt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_rt
    INC D
    LD A, D
    CP 24
    JR C, .fp_r

    ; V2 Metallic Well Top End-Caps (23, 24) & Bottom Bezel Floor (21, 20x10, 22)
    LD A, 23
    LD (RAM_PNT_BUF + 1*32 + 10), A
    LD A, 24
    LD (RAM_PNT_BUF + 1*32 + 21), A
    LD HL, RAM_PNT_BUF + 22*32 + 10
    LD (HL), 21
    INC HL
    LD B, 10
.flr:
    LD (HL), 20
    INC HL
    DJNZ .flr
    LD (HL), 22

    LD A, (G_STATE)
    CP 2
    JR Z, .ren_paused
    JP TET_RENDER_WELL

.ren_title:
    ; Rows 0..7 (Bank 0): Identity 0..255 for full-width 256x64px 3D "TETRIS" Banner!
    LD HL, RAM_PNT_BUF
    XOR A
    LD B, 0                 ; 256 iterations
.rt_b0:
    LD (HL), A
    INC HL
    INC A
    DJNZ .rt_b0

    ; Rows 8..23 (Banks 1 & 2): Left (0..9) & Right (22..31) side-panel bitmap tiles
    LD D, 8
.rt_sp:
    LD A, D
    AND 7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD B, 10
.rt_l:
    LD (HL), A
    INC HL
    INC A
    DJNZ .rt_l
    PUSH AF
    LD A, 220               ; Dark-blue off-board background for title rows 8 & 23
    LD B, 12
.rt_m:
    LD (HL), A
    INC HL
    DJNZ .rt_m
    POP AF
    LD B, 10
.rt_r:
    LD (HL), A
    INC HL
    INC A
    DJNZ .rt_r
    INC D
    LD A, D
    CP 24
    JR C, .rt_sp

    ; Center Showcase Metallic Frame (Row 8 caps, Rows 9..21 10x13 3D Jewel Cascade, Row 22 floor)
    LD A, 23
    LD (RAM_PNT_BUF + 8*32 + 10), A
    LD A, 24
    LD (RAM_PNT_BUF + 8*32 + 21), A
    LD HL, RAM_PNT_BUF + 22*32 + 10
    LD (HL), 21
    INC HL
    LD B, 10
.rt_flr:
    LD (HL), 20
    INC HL
    DJNZ .rt_flr
    LD (HL), 22

    LD HL, TITLE_MOSAIC
    LD DE, RAM_PNT_BUF + 9*32 + 10
    LD B, 13
.tm_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.tm_c:
    LD A, (HL)
    OR A
    JR NZ, .tm_b
    LD A, 1
.tm_b:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .tm_c
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .tm_r
    RET

.ren_paused:
    ; V2 Anti-cheat hidden well: privacy-curtain lattice (tile 31) + centered "PAUSED" (214..219)!
    LD DE, RAM_PNT_BUF + 2*32 + 10
    LD B, 20
.ps_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.ps_c:
    LD A, 31
    LD (DE), A
    INC DE
    DJNZ .ps_c
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .ps_r
    ; Stamp centered "P A U S E D" across row 11, cols 13..18
    LD HL, RAM_PNT_BUF + 11*32 + 13
    LD A, 214
    LD B, 6
.ps_txt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .ps_txt
    JP DRAW_BOXES_EXT

TET_RENDER_WELL:
    LD HL, RAM_BOARD + 40
    LD DE, RAM_PNT_BUF + 2*32 + 10
    LD B, 20
.rp_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.rp_c:
    LD A, (HL)
    OR A
    JR NZ, .rp_blk
    LD A, 1
.rp_blk:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .rp_c
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .rp_r

    ; Overlay 12F Line Clear Flash rows
    LD A, (G_CLR_TMR)
    OR A
    JR Z, .no_fl_ov
    AND 2
    LD C, 17
    JR NZ, .fl_col
    LD C, 0
.fl_col:
    LD A, (CLR_CNT)
    LD B, A
    LD IX, CLR_ROWS
.fl_lp:
    PUSH BC
    LD A, (IX+0)
    SUB 4
    JR C, .fl_sk
    CP 20
    JR NC, .fl_sk
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT_BUF + 11
    ADD HL, DE
    LD B, 10
.fl_c:
    LD (HL), C
    INC HL
    DJNZ .fl_c
.fl_sk:
    INC IX
    POP BC
    DJNZ .fl_lp
    JP DRAW_BOXES_EXT

.no_fl_ov:
    LD A, (G_STATE)
    CP 1
    JR NZ, DRAW_BOXES_EXT
    LD A, (G_ARE_TMR)
    OR A
    JR NZ, DRAW_BOXES_EXT

    ; Ghost Piece (only if CFG_GHOST != 0!)
    LD A, (CFG_GHOST)
    OR A
    JR Z, .no_ghost
    LD A, (P_Y)
    PUSH AF
.gh_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .gh_lp
    LD HL, P_Y
    DEC (HL)
    LD A, (HL)
    LD (P_GHOST_Y), A
    POP AF
    LD (P_Y), A
    LD A, (P_GHOST_Y)
    LD (TMP_4), A
    LD A, 10
    CALL TET_STAMP_PIECE
.no_ghost:

    ; Active Piece (with Lock-Delay warning blink in final 12F)
    LD A, (P_Y)
    LD (TMP_4), A
    LD A, (P_TYPE)
    ADD A, 3
    LD B, A
    LD A, (G_LOCK_ON)
    OR A
    JR Z, .act_norm
    LD A, (G_LOCK_TMR)
    CP 18
    JR C, .act_norm
    LD A, (V_FRAME)
    AND 2
    JR Z, .act_norm
    LD B, 17
.act_norm:
    LD A, B
    CALL TET_STAMP_PIECE

DRAW_BOXES_EXT:
    ; HOLD Box (cols 2..7, rows 3..6)
    LD HL, RAM_PNT_BUF + 3*32 + 2
    CALL DRAW_4X2_BOX
    LD A, (P_HOLD)
    CP $FF
    JR Z, .draw_nexts
    LD B, A
    LD A, (P_HOLD_USED)
    LD C, A                 ; C=0 normal, 1=dimmed
    LD A, B
    LD D, 3
    LD E, 4
    CALL STAMP_MINI_PIECE

.draw_nexts:
    ; NEXT 1: Highlighted Cyan/White beveled frame (tiles 25..30) for instant visual focus!
    LD HL, RAM_PNT_BUF + 3*32 + 23
    CALL DRAW_4X2_BOX_HI
    LD A, (BAG_IDX)
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 24
    LD E, 4
    CALL STAMP_MINI_PIECE

    LD HL, RAM_PNT_BUF + 7*32 + 23
    CALL DRAW_4X2_BOX
    LD A, (BAG_IDX)
    INC A
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 24
    LD E, 8
    CALL STAMP_MINI_PIECE

    LD HL, RAM_PNT_BUF + 11*32 + 23
    CALL DRAW_4X2_BOX
    LD A, (BAG_IDX)
    ADD A, 2
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 24
    LD E, 12
    CALL STAMP_MINI_PIECE
    RET

GET_BAG_PEEK:
    LD E, A
    LD D, 0
    LD HL, BAG_CUR
    ADD HL, DE
    LD A, (HL)
    RET

DRAW_4X2_BOX_HI:
    LD (HL), 27
    INC HL
    LD (HL), 25
    INC HL
    LD (HL), 25
    INC HL
    LD (HL), 25
    INC HL
    LD (HL), 25
    INC HL
    LD (HL), 28
    LD DE, 27
    ADD HL, DE
    LD B, 2
.bxh_v:
    LD (HL), 26
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 223
    LD DE, 27
    ADD HL, DE
    DJNZ .bxh_v
    LD (HL), 29
    INC HL
    LD (HL), 224
    INC HL
    LD (HL), 224
    INC HL
    LD (HL), 224
    INC HL
    LD (HL), 224
    INC HL
    LD (HL), 30
    RET

DRAW_4X2_BOX:
    LD (HL), 13
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 14
    LD DE, 27
    ADD HL, DE
    LD B, 2
.bx_v:
    LD (HL), 12
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 221
    LD DE, 27
    ADD HL, DE
    DJNZ .bx_v
    LD (HL), 15
    INC HL
    LD (HL), 222
    INC HL
    LD (HL), 222
    INC HL
    LD (HL), 222
    INC HL
    LD (HL), 222
    INC HL
    LD (HL), 16
    RET

; Phase 4 Pixel-Perfect Centered Mini-Piece Renderer inside 4x2 Box
; Input: A = piece type (0..6), C = 0 (normal) or 1 (dimmed), D = col, E = row
STAMP_MINI_PIECE:
    LD (TMP_0), A           ; piece type
    LD A, C
    LD (TMP_1), A           ; dimmed flag
    ; HL = RAM_PNT_BUF + E*32 + D
    LD L, E
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, D
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE

    LD A, (TMP_0)
    OR A
    JR Z, .sm_i
    CP 1
    JR Z, .sm_o

    ; 3-wide pieces (T=2, S=3, Z=4, J=5, L=6): +4px horizontally centered!
    SUB 2
    LD C, A                 ; C = 0..4
    LD A, (TMP_1)
    OR A
    JR NZ, .sm_3dim
    LD A, C
    ADD A, A
    ADD A, C                ; C * 3
    ADD A, 192              ; base tile = 192 + C*3
    JR .sm_3base
.sm_3dim:
    LD A, 207               ; HOLD_DIM base tile
.sm_3base:
    DEC A                   ; so pat (1..3) + (base-1) = base+0..base+2
    LD (TMP_2), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A                ; C * 8
    LD E, A
    LD D, 0
    LD IX, MINI_3W_TBL
    ADD IX, DE
    ; Row 0 (4 tiles)
    LD B, 4
.sm_r0:
    LD A, (IX+0)
    OR A
    JR Z, .sm_r0s
    LD C, A
    LD A, (TMP_2)
    ADD A, C
    LD (HL), A
.sm_r0s:
    INC HL
    INC IX
    DJNZ .sm_r0
    LD DE, 28
    ADD HL, DE
    ; Row 1 (4 tiles)
    LD B, 4
.sm_r1:
    LD A, (IX+0)
    OR A
    JR Z, .sm_r1s
    LD C, A
    LD A, (TMP_2)
    ADD A, C
    LD (HL), A
.sm_r1s:
    INC HL
    INC IX
    DJNZ .sm_r1
    RET

.sm_i:
    ; I-piece: vertically centered (+4px) across 2 rows using tiles 210/211 (or 212/213 dimmed)
    LD A, (TMP_1)
    OR A
    LD B, 210
    LD C, 211
    JR Z, .sm_i_go
    LD B, 212
    LD C, 213
.sm_i_go:
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    LD DE, 29
    ADD HL, DE
    LD (HL), C
    INC HL
    LD (HL), C
    INC HL
    LD (HL), C
    INC HL
    LD (HL), C
    RET

.sm_o:
    ; O-piece: already centered at cols 1..2 of 4-wide box
    LD A, (TMP_1)
    OR A
    LD B, 4
    JR Z, .sm_o_go
    LD B, 18
.sm_o_go:
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    LD DE, 31
    ADD HL, DE
    LD (HL), B
    INC HL
    LD (HL), B
    RET

MINI_3W_TBL:
    ; 0=empty, 1=HALF_R, 2=HALF_L, 3=HALF_BOTH
    DB 0,1,2,0, 1,3,3,2     ; T
    DB 0,1,3,2, 1,3,2,0     ; S
    DB 1,3,2,0, 0,1,3,2     ; Z
    DB 1,2,0,0, 1,3,3,2     ; J
    DB 0,0,1,2, 1,3,3,2     ; L

TET_STAMP_PIECE:
    LD (TMP_0), A
    CALL GET_SHAPE_IX
    LD B, 4
.st_lp:
    LD A, (TMP_4)
    ADD A, (IX+1)
    SUB 4
    JR C, .st_n
    CP 20
    JR NC, .st_n
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (P_X)
    ADD A, (IX+0)
    ADD A, 11
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.st_n:
    INC IX
    INC IX
    DJNZ .st_lp
    RET

{COMMON_SUBS}

GRAV_TABLE:
    DB 48, 43, 38, 33, 28, 23, 18, 13, 8, 6, 4, 3, 2, 1, 0

STR_TITLE:   DB "PJ06 TETRIS", 0
STR_T_BADGE: DB "[GUIDELINE]", 0
STR_T_MODE:  DB "MODE SELECT", 0
STR_M_MARA:  DB "MARATHON", 0
STR_M_40L:   DB "40 LINES", 0
STR_M_ULT:   DB "ULTRA 2M", 0
STR_T_OPT:   DB "OPTIONS", 0
STR_O_DAS_S: DB "DAS: STD", 0
STR_O_DAS_F: DB "DAS: FAST", 0
STR_O_GH_ON: DB "GHOST: ON", 0
STR_O_GH_OF: DB "GHOST: OFF", 0
STR_O_BGM_A: DB "BGM: TYPE-A", 0
STR_O_BGM_B: DB "BGM: TYPE-B", 0
STR_O_BGM_C: DB "BGM: TYPE-C", 0
STR_O_BGM_O: DB "BGM: OFF", 0
STR_CUR:     DB ">", 0
STR_T_GO1:   DB "SPACE / Z", 0
STR_T_GO2:   DB "TO START!", 0
STR_T_BEST:  DB "BEST RECORD", 0
STR_NO_TIME: DB "--:--", 0
STR_T_CTRL:  DB "CONTROLS", 0

STR_HOLD:    DB "HOLD", 0
STR_BADGE:   DB "[60FPS]", 0
STR_SCORE:   DB "SCORE", 0
STR_LINES:   DB "LINES", 0
STR_LEFT:    DB "LEFT", 0
STR_LEVEL:   DB "LEVEL", 0
STR_TIME:    DB "TIME", 0
STR_20G:     DB "20G", 0
STR_B2B_TAG: DB "B2B", 0
STR_REN_TAG: DB "REN", 0
STR_NEXT:    DB "NEXT", 0
STR_LOGHDR:  DB "LOG", 0
STR_ESC_P:   DB "ESC:PAUSE", 0
STR_K1:      DB "L/R  MOVE", 0
STR_K2:      DB "Z/X  ROT", 0
STR_K3:      DB "C    HOLD", 0
STR_K4:      DB "U/SP DROP", 0
STR_K5:      DB "ESC  PAUSE", 0

MSG_M_MARA:  DB "> MARATHON", 0
MSG_M_40L:   DB "> 40 LINES!", 0
MSG_M_ULT:   DB "> ULTRA 2:00", 0
MSG_B2:      DB "> 7-BAG SRS", 0
MSG_B3:      DB "> GO!!", 0
MSG_HOLD:    DB "> HOLD SWAP", 0
MSG_SINGLE:  DB "> SINGLE", 0
MSG_DOUBLE:  DB "> DOUBLE!", 0
MSG_TRIPLE:  DB "> TRIPLE!", 0
MSG_TETRIS:  DB "> TETRIS!!", 0
MSG_TSPIN:   DB "> T-SPIN!", 0
MSG_TS_MINI: DB "> T-SPIN MINI", 0
MSG_TSS:     DB "> T-SPIN SGL!", 0
MSG_TSD:     DB "> T-SPIN DBL!", 0
MSG_TST:     DB "> T-SPIN TPL!", 0
MSG_TSM1:    DB "> MINI SGL!", 0
MSG_TSM2:    DB "> MINI DBL!", 0
MSG_B2B:     DB "> B2B X1.5!", 0
MSG_PC:      DB "> PERFECT!!", 0
MSG_LVUP:    DB "> LEVEL UP!", 0
MSG_PAUSED:  DB "> PAUSED", 0
MSG_P_HINT1: DB "> ESC:RESUME", 0
MSG_P_HINT2: DB "> Q:TITLE", 0
MSG_RES:     DB "> RESUMED!", 0
MSG_GO1:     DB "> GAME OVER!", 0
MSG_40CLR:   DB "> 40L CLEAR!", 0
MSG_TIMEUP:  DB "> TIME UP!", 0
MSG_NEWREC:  DB "> NEW RECORD!", 0
MSG_RETRY_H: DB "> NICE TRY!", 0
MSG_GO2:     DB "> SP:GO Q:MNU", 0
MSG_PINCH:   DB "> DANGER!!", 0

{psg_music_asm}

TITLE_MOSAIC:
{title_mosaic_asm}

TET_SHAPES:
{shape_asm}

KICK_JLSTZ:
{kick_jlstz_asm}

KICK_I:
{kick_i_asm}

    ORG $9000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $9800
DATA_PGT:
    INCBIN "build/assets/tet_v2_pgt.bin"
DATA_PCT:
    INCBIN "build/assets/tet_v2_pct.bin"
    ORG $A800
DATA_TITLE_PGT0:
    INCBIN "build/assets/title_v2_pgt0.bin"
DATA_TITLE_PCT0:
    INCBIN "build/assets/title_v2_pct0.bin"
"""

def build():
    os.makedirs(os.path.join(BASE_DIR, "build"), exist_ok=True)
    src = make_tetris_phase3_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v2.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v2.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_tetris_v2.rom (V2 Ornate Edition): {len(rom)}B (span {used}B / 32768B)")

if __name__ == "__main__":
    build()
