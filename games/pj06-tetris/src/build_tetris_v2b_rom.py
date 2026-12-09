#!/usr/bin/env python3
"""
PJ06-TETRIS V2b — MSX1 SCREEN 2 Ornate + VS CPU Edition
32KB Flat ROM Builder (leaves V1, V2, V3, V3b untouched!)
Features:
  - Solo Modes (MARATHON / 40 LINES / ULTRA 2M): Identical to V2 Ornate Edition
    (Bank-0 256x64px 3D TETRIS Banner, Deep Blue panels, frameless pure-black HOLD/NEXT windows,
     V1-style flat Tetrominos, pitch-black 10x20 well, zero OTIR)
  - VS CPU Mode: Dual 10x20 pitch-black wells (1P left, CPU right) + 8-tile (64px) Center HUD
    * Red incoming garbage warning bars on cols 0 (1P) & 31 (CPU)
    * 3 CPU Difficulty Levels: EASY / NORM / HARD (frame-distributed Z80 heuristic AI, 60fps smooth)
    * Modern Guideline Garbage Attack, Canceling, and 1-hole Gray Garbage Lines (tile 18)
    * Frameless pure-black HOLD & NEXT 1..3 windows centered in the middle column
    * Session Win Counter (1P vs CPU) + Battle Log callouts + 100% TMS9918A-safe (zero OTIR)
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

; --- RAM ($C000-$E1FF) ---
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (6144B)
RAM_PNT_BUF EQU $D800       ; 768B full 32x24 PNT buffer ($D800-$DAFF)
RAM_BOARD   EQU $DB00       ; 240B 1P board grid (10x24: 0=empty, 3..9=pieces, 18=garbage)

; --- Persistent Session Config & High Scores ($DC00-$DC1F) ---
PERS_BASE   EQU $DC00
CFG_MODE    EQU $DC00       ; 0=MARATHON, 1=40 LINES, 2=ULTRA 2M, 3=VS CPU
CFG_DAS_OPT EQU $DC01       ; 0=STD (9F/2F), 1=FAST (7F/1F)
CFG_GHOST   EQU $DC02       ; 1=ON, 0=OFF
MENU_CUR    EQU $DC03       ; 0..7 title menu cursor
HI_MARA     EQU $DC04       ; 3B 24-bit best Marathon score
HI_ULTRA    EQU $DC07       ; 3B 24-bit best Ultra score
HI_SPRINT_F EQU $DC0A       ; 2B best 40L Sprint frames ($FFFF = unset)
HI_SPRINT_M EQU $DC0C       ; 1B best Sprint minutes
HI_SPRINT_S EQU $DC0D       ; 1B best Sprint seconds
CFG_BGM     EQU $DC0E       ; 0=TYPE-A, 1=TYPE-B, 2=TYPE-C, 3=OFF
CFG_CPU_LV  EQU $DC0F       ; 0=EASY, 1=NORM, 2=HARD
VS_P1_WINS  EQU $DC10       ; 1P session wins
VS_CPU_WINS EQU $DC11       ; CPU session wins

; --- Volatile 1P Game Variables ($DD00-$DDBF) ---
VAR_BASE    EQU $DD00
V_FRAME     EQU $DD00
V_RNG       EQU $DD01
V_KEY_L     EQU $DD02
V_KEY_L_O   EQU $DD03
V_KEY_R     EQU $DD04
V_KEY_R_O   EQU $DD05
V_KEY_D     EQU $DD06
V_KEY_D_O   EQU $DD07
V_KEY_U     EQU $DD08
V_KEY_U_O   EQU $DD09
V_KEY_SP    EQU $DD0A
V_KEY_SP_O  EQU $DD0B
V_KEY_CW    EQU $DD0C
V_KEY_CW_O  EQU $DD0D
V_KEY_CCW   EQU $DD0E
V_KEY_CCW_O EQU $DD0F
V_KEY_HLD   EQU $DD10
V_KEY_HLD_O EQU $DD11
V_KEY_PSE   EQU $DD12
V_KEY_PSE_O EQU $DD13
V_KEY_Q     EQU $DD14
V_KEY_Q_O   EQU $DD15
V_DAS_L     EQU $DD16
V_DAS_R     EQU $DD17

CFG_DAS     EQU $DD18
CFG_ARR     EQU $DD19

G_STATE     EQU $DD1A       ; 0=TITLE, 1=PLAYING, 2=PAUSED, 3=RESULT
G_RESULT    EQU $DD1B       ; 0=GAME OVER, 1=40L CLEAR, 2=TIME UP, 3=YOU WIN, 4=CPU WIN
G_NEW_REC   EQU $DD1C
G_SCORE     EQU $DD1D       ; 3B
G_LINES     EQU $DD20       ; 2B
G_LEVEL     EQU $DD22
G_DROP_TMR  EQU $DD23
G_DROP_SPD  EQU $DD24
G_DIRTY     EQU $DD25
HUD_DIRTY   EQU $DD26

G_SEC_F     EQU $DD27
G_SEC       EQU $DD28
G_MIN       EQU $DD29
G_TOTAL_F   EQU $DD2A       ; 2B

G_LOCK_TMR  EQU $DD2C
G_LOCK_RST  EQU $DD2D
G_LOCK_ON   EQU $DD2E
G_ARE_TMR   EQU $DD2F
G_CLR_TMR   EQU $DD30
CLR_CNT     EQU $DD31
CLR_ROWS    EQU $DD32       ; 4B

G_TSPIN     EQU $DD36
G_B2B       EQU $DD37
G_REN       EQU $DD38
G_MAX_REN   EQU $DD39
G_TSPIN_CNT EQU $DD3A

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

SFX_TMR     EQU $DD45
SFX_TYPE    EQU $DD46
BGM_TMR     EQU $DD47
BGM_IDX     EQU $DD48

TW_ACTIVE   EQU $DD49
TW_IDX      EQU $DD4A
TW_X        EQU $DD4B
TW_Y        EQU $DD4C
TW_TMR      EQU $DD4D
LOG_BUF_0   EQU $DD50       ; 24B
LOG_BUF_1   EQU $DD68       ; 24B
LOG_BUF_2   EQU $DD80       ; 24B

BAG_CUR     EQU $DD98       ; 7B
BAG_NXT     EQU $DD9F       ; 7B
BAG_IDX     EQU $DDA6
G_PINCH     EQU $DDA7
BGM_VOL_A   EQU $DDA8
BGM_VOL_B   EQU $DDA9
SFX_STEP    EQU $DDAA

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
TIME_STR    EQU $DE20       ; 8B "MM:SS" or "00-00"

; --- Volatile VS CPU Variables ($DF00-$DF4F) ---
VS_BASE     EQU $DF00
P1_GARB_Q   EQU $DF00       ; Pending garbage lines for 1P (0..20)
CPU_GARB_Q  EQU $DF01       ; Pending garbage lines for CPU (0..20)
GARB_DIRTY  EQU $DF02
CPU_TYPE    EQU $DF03
CPU_ROT     EQU $DF04
CPU_X       EQU $DF05
CPU_Y       EQU $DF06
CPU_DIRTY   EQU $DF07
CPU_CLR_TMR EQU $DF08
CPU_CLR_CNT EQU $DF09
CPU_CLR_ROWS EQU $DF0A      ; 4B
CPU_ARE_TMR EQU $DF0E
CPU_B2B     EQU $DF0F
CPU_REN     EQU $DF10
CPU_BAG     EQU $DF11       ; 7B
CPU_BAG_IDX EQU $DF18
AI_STATE    EQU $DF19       ; 0=INIT, 1=SEARCHING, 2=MOVING
AI_TRY_ROT  EQU $DF1A
AI_TRY_X    EQU $DF1B       ; signed -2..9
AI_BEST_ROT EQU $DF1C
AI_BEST_X   EQU $DF1D
AI_BEST_SC  EQU $DF1E       ; 2B signed 16-bit
AI_MOVE_TMR EQU $DF20
AI_COL_H    EQU $DF21       ; 10B
AI_SIM_Y    EQU $DF2B
AI_TMP_ROT  EQU $DF2C
AI_TMP_X    EQU $DF2D
AI_LINES    EQU $DF2E
AI_HOLES    EQU $DF2F
AI_AGGH     EQU $DF30       ; 2B
AI_BUMP     EQU $DF32
AI_VALID    EQU $DF33
VS_ATK_TMP  EQU $DF34

; CPU 10x24 Board Grid ($E000-$E0EF, 240B, page $E0, safely below SP=$F380)
CPU_BOARD   EQU $E000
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
    LD B, $A0
    LD C, 1
    JP VDP_WR_REG

VDP_DISP_ON:
    LD B, $E0
    LD C, 1
    JP VDP_WR_REG

; TMS9918A-safe 37 T-state/byte VRAM block copy (ZERO OTIR!)
VDP_OUT_BLOCK:
    LD A, (HL)              ;  7T
    OUT (VDP_DATA), A       ; 11T
    INC HL                  ;  6T
    DJNZ VDP_OUT_BLOCK      ; 13T -> 37 T-states/byte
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
    LD A, 4
    CALL SNSMAT
    BIT 6, A
    JR NZ, .nq
    LD A, 1
    LD (V_KEY_Q), A
.nq:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .nc
    LD A, 1
    LD (V_KEY_HLD), A
.nc:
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
    CCF
    RET
.cs_no:
    OR A
    RET

POW10_24:
    DB $40, $42, $0F
    DB $A0, $86, $01
    DB $10, $27, $00
    DB $E8, $03, $00
    DB $64, $00, $00
    DB $0A, $00, $00
    DB $01, $00, $00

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

FMT_VS_SCORE:
    LD A, (VS_P1_WINS)
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+1), A
    LD A, '-'
    LD (TIME_STR+2), A
    LD A, (VS_CPU_WINS)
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
; PSG AUDIO ENGINE (AY-3-8910 3ch)
; ============================================================================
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

PLAY_SFX:
    CP 6
    JR Z, .chk_quiet
    CP 8
    JR Z, .chk_quiet
    JR .set_sfx
.chk_quiet:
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
    LD A, (G_PINCH)
    OR A
    LD B, 9
    JR Z, .bg_spd_ok
    LD B, 6
.bg_spd_ok:
    LD A, (BGM_TMR)
    OR A
    JR NZ, .bg_env
    LD A, (CFG_BGM)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BGM_TRACK_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, (BGM_IDX)
    AND 63
    LD L, A
    LD H, 0
    ADD HL, DE
    PUSH HL
    LD A, (HL)
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .cha_rest
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, D
    CALL PSG_OUT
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
    LD A, (HL)
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .chb_rest
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, D
    CALL PSG_OUT
    LD A, 8
    LD (BGM_VOL_B), A
    JR .chb_done
.chb_rest:
    XOR A
    LD (BGM_VOL_B), A
.chb_done:
    LD A, (BGM_IDX)
    INC A
    AND 63
    LD (BGM_IDX), A
    JR .bg_tick
.bg_env:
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
    LD A, (BGM_VOL_A)
    LD E, A
    LD A, 8
    CALL PSG_OUT
    LD A, (BGM_VOL_B)
    LD E, A
    LD A, 9
    CALL PSG_OUT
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
    LD C, (HL)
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
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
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
    ADD A, B
    LD B, A
    LD A, C
    CP 5
    JR C, .s3_p1
    LD A, $50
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
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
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
    LD A, C
    SRL A
    SRL A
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
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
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
    DW 214, 170, 143, 107
"""

def _build_psg_music_asm():
    note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    name_to_idx = {"R": 0}
    periods = []
    idx = 1
    for octv in range(2, 6):
        for semi, nm in enumerate(note_names):
            midi = (octv + 1) * 12 + semi
            freq = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            tp = max(1, min(4095, int(round(111860.78 / freq))))
            name_to_idx[f"{nm}{octv}"] = idx
            periods.append(tp)
            idx += 1

    def enc_track(mel, bas):
        m_bytes = [name_to_idx[n] for n in mel]
        b_bytes = [name_to_idx[n] for n in bas]
        lines = []
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in m_bytes[i:i+16]))
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in b_bytes[i:i+16]))
        return "\n".join(lines)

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
    note_lines = ["    DW " + ",".join(str(x) for x in periods[i:i+8]) for i in range(0, len(periods), 8)]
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
    return "\n".join(
        "    DB " + ", ".join(f"${_signed_byte(dx):02X}, ${_signed_byte(dy):02X}" for dx, dy in trans)
        for trans in table
    )

def _build_title_mosaic():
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

def make_tetris_v2b_z80():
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

    return f"""; PJ06-TETRIS V2b — MSX1 SCREEN 2 Ornate + VS CPU Edition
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

    CALL LOAD_GAME_TILES_ALL
    CALL PSG_INIT
    EI

    ; Zero-clear ALL game RAM ($D800-$E1FF) at cold boot!
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, $09FF
    LD (HL), 0
    LDIR
    LD A, 1
    LD (CFG_GHOST), A
    LD (CFG_CPU_LV), A      ; Default CPU = NORM
    LD A, $FF
    LD (HI_SPRINT_F), A
    LD (HI_SPRINT_F+1), A
    LD A, $53
    LD (V_RNG), A

    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    ; Merge CPU_DIRTY & GARB_DIRTY into G_DIRTY for atomic 1-VBlank PNT blit!
    LD A, (CPU_DIRTY)
    LD HL, GARB_DIRTY
    OR (HL)
    JR Z, .no_vs_d
    XOR A
    LD (CPU_DIRTY), A
    LD (GARB_DIRTY), A
    LD A, 1
    LD (G_DIRTY), A
.no_vs_d:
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
    LD A, (G_STATE)
    CP 1
    JR NZ, .after_upd
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .after_upd
    CALL CPU_UPDATE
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
; STATE 0: V2b ORNATE TITLE SCREEN (4 Modes incl. VS CPU + 4 Options incl. CPU)
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_STATE), A
    LD (TW_ACTIVE), A
    CALL DEBOUNCE_ALL_KEYS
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
    ; Row 8: MODE SELECT (Left Cyan), BEST RECORD (Right Cyan)
    LD A, 8
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD B, 10
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    ; Rows 9..13 Left: Mode items Yellow ($B4)
    LD A, 9
    LD B, 0
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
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
    ; Row 14 Left: OPTIONS Cyan ($74), Rows 15..19 Yellow ($B4)
    LD A, 14
    LD B, 0
    LD D, 10
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 15
    LD B, 0
    LD D, 10
    LD E, $B4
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
    ; Rows 20..22 Left: START prompt Light Green ($34)
    LD A, 20
    LD B, 0
    LD D, 10
    LD E, $34
    CALL SIDE_SET_ROW_COL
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
    ; Right panel Best Record values Yellow ($B4): rows 10, 12, 14, 16
    LD A, 10
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 12
    LD B, 10
    LD D, 10
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 14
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

    ; Dividers
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 111
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 160
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 11
    LD D, 8
    LD C, 139
    CALL SIDE_DRAW_HLINE

    ; Left Panel: 4 Modes + 4 Options
    LD HL, STR_T_MODE
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR

    LD HL, STR_M_MARA
    LD B, 16
    LD C, 75
    CALL SIDE_DRAW_STR
    LD HL, STR_M_40L
    LD B, 16
    LD C, 84
    CALL SIDE_DRAW_STR
    LD HL, STR_M_ULT
    LD B, 16
    LD C, 93
    CALL SIDE_DRAW_STR
    LD HL, STR_M_VS
    LD B, 16
    LD C, 102
    CALL SIDE_DRAW_STR

    LD HL, STR_T_OPT
    LD B, 8
    LD C, 114
    CALL SIDE_DRAW_STR
    LD A, (CFG_DAS_OPT)
    OR A
    LD HL, STR_O_DAS_S
    JR Z, .td_d
    LD HL, STR_O_DAS_F
.td_d:
    LD B, 16
    LD C, 123
    CALL SIDE_DRAW_STR

    LD A, (CFG_GHOST)
    OR A
    LD HL, STR_O_GH_ON
    JR NZ, .td_g
    LD HL, STR_O_GH_OF
.td_g:
    LD B, 16
    LD C, 132
    CALL SIDE_DRAW_STR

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
    LD C, 141
    CALL SIDE_DRAW_STR

    LD A, (CFG_CPU_LV)
    OR A
    JR Z, .td_ce
    CP 1
    JR Z, .td_cn
    LD HL, STR_O_CPU_H
    JR .td_cd
.td_ce: LD HL, STR_O_CPU_E
    JR .td_cd
.td_cn: LD HL, STR_O_CPU_N
.td_cd:
    LD B, 16
    LD C, 150
    CALL SIDE_DRAW_STR

    ; '>' cursor at MENU_CUR (0..7)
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
    LD C, 166
    CALL SIDE_DRAW_STR
    LD HL, STR_T_GO2
    LD B, 8
    LD C, 176
    CALL SIDE_DRAW_STR

    ; Right Panel: Best Records + VS Record + Controls
    LD HL, STR_T_BEST
    LD B, 88
    LD C, 65
    CALL SIDE_DRAW_STR

    LD HL, STR_M_MARA
    LD B, 88
    LD C, 73
    CALL SIDE_DRAW_STR
    LD HL, HI_MARA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 92
    LD C, 81
    CALL SIDE_DRAW_STR

    LD HL, STR_M_40L
    LD B, 88
    LD C, 89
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
    LD C, 97
    CALL SIDE_DRAW_STR

    LD HL, STR_M_ULT
    LD B, 88
    LD C, 105
    CALL SIDE_DRAW_STR
    LD HL, HI_ULTRA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 92
    LD C, 113
    CALL SIDE_DRAW_STR

    LD HL, STR_M_VS
    LD B, 88
    LD C, 121
    CALL SIDE_DRAW_STR
    CALL FMT_VS_SCORE
    LD HL, TIME_STR
    LD B, 92
    LD C, 129
    CALL SIDE_DRAW_STR

    LD HL, STR_T_CTRL
    LD B, 88
    LD C, 145
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 86
    LD C, 154
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 86
    LD C, 162
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 86
    LD C, 170
    CALL SIDE_DRAW_STR
    LD HL, STR_K4
    LD B, 86
    LD C, 178
    CALL SIDE_DRAW_STR

    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

MENU_CUR_Y:
    DB 75, 84, 93, 102, 123, 132, 141, 150

TITLE_UPDATE:
    LD HL, V_KEY_U
    CALL CHECK_EDGE
    JR Z, .tu_dn
    LD A, (MENU_CUR)
    OR A
    JR NZ, .tu_u1
    LD A, 8
.tu_u1:
    DEC A
    LD (MENU_CUR), A
    CP 4
    JR NC, .tu_u2
    LD (CFG_MODE), A
.tu_u2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_dn:
    LD HL, V_KEY_D
    CALL CHECK_EDGE
    JR Z, .tu_lr
    LD A, (MENU_CUR)
    INC A
    CP 8
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD (MENU_CUR), A
    CP 4
    JR NC, .tu_d2
    LD (CFG_MODE), A
.tu_d2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_lr:
    LD HL, V_KEY_L
    CALL CHECK_EDGE
    JR NZ, .tu_tog_l
    LD HL, V_KEY_R
    CALL CHECK_EDGE
    JR Z, .tu_st
.tu_tog_r:
    LD A, (MENU_CUR)
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_r
    CP 7
    JR Z, .tog_cpu_r
    RET
.tu_tog_l:
    LD A, (MENU_CUR)
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_l
    CP 7
    JR Z, .tog_cpu_l
    RET
.tog_das:
    LD A, (CFG_DAS_OPT)
    XOR 1
    LD (CFG_DAS_OPT), A
    JR .tog_fin
.tog_gh:
    LD A, (CFG_GHOST)
    XOR 1
    LD (CFG_GHOST), A
    JR .tog_fin
.tog_bgm_r:
    LD A, (CFG_BGM)
    INC A
    AND 3
    LD (CFG_BGM), A
    JR .tog_fin
.tog_bgm_l:
    LD A, (CFG_BGM)
    DEC A
    AND 3
    LD (CFG_BGM), A
    JR .tog_fin
.tog_cpu_r:
    LD A, (CFG_CPU_LV)
    INC A
    CP 3
    JR C, .tcr_ok
    XOR A
.tcr_ok:
    LD (CFG_CPU_LV), A
    JR .tog_fin
.tog_cpu_l:
    LD A, (CFG_CPU_LV)
    OR A
    JR NZ, .tcl_ok
    LD A, 3
.tcl_ok:
    DEC A
    LD (CFG_CPU_LV), A
.tog_fin:
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET
.tu_st:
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
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_r
    CP 7
    JR Z, .tog_cpu_r
    LD (CFG_MODE), A
    CALL TET_START_GAME
    RET

; ============================================================================
; START GAME (Solo MARATHON/40L/ULTRA or VS CPU)
; ============================================================================
TET_START_GAME:
    LD A, (V_RNG)
    PUSH AF
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00B8
    LD (HL), 0
    LDIR
    LD HL, VS_BASE
    LD DE, VS_BASE + 1
    LD BC, $004F
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    LD HL, CPU_BOARD
    LD DE, CPU_BOARD + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    POP AF
    OR A
    JR NZ, .rng_ok
    LD A, $53
.rng_ok:
    LD (V_RNG), A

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
    LD (G_STATE), A
    LD (G_LEVEL), A
    CALL TET_SYNC_DROP_SPD
    LD A, $FF
    LD (P_HOLD), A
    LD (G_REN), A
    LD (CPU_REN), A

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
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_cpu_init
    CALL CPU_INIT_MATCH
.no_cpu_init:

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
    LD (CPU_DIRTY), A
    LD (GARB_DIRTY), A

    LD A, (CFG_MODE)
    OR A
    JR Z, .lb_m
    CP 1
    JR Z, .lb_s
    CP 2
    JR Z, .lb_u
    LD HL, MSG_M_VS
    JR .lb_go
.lb_m: LD HL, MSG_M_MARA
    JR .lb_go
.lb_s: LD HL, MSG_M_40L
    JR .lb_go
.lb_u: LD HL, MSG_M_ULT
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
; STATE 2: PAUSE & STATE 3: RESULT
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

TRIGGER_RESULT:
    LD (G_RESULT), A
    LD A, 3
    LD (G_STATE), A
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS

    XOR A
    LD (G_NEW_REC), A
    LD A, (CFG_MODE)
    OR A
    JR Z, .rec_mara
    CP 1
    JR Z, .rec_40l
    CP 2
    JR Z, .rec_ult
    ; VS CPU Win counter update
    LD A, (G_RESULT)
    CP 3
    JR NZ, .vs_cpu_w
    LD HL, VS_P1_WINS
    LD A, (HL)
    CP 99
    JR NC, .rec_done
    INC (HL)
    JR .rec_done
.vs_cpu_w:
    LD HL, VS_CPU_WINS
    LD A, (HL)
    CP 99
    JR NC, .rec_done
    INC (HL)
    JR .rec_done
.rec_ult:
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
    CP 2
    JR Z, .res_tu
    CP 3
    JR Z, .res_win
    LD HL, MSG_CPUWIN
    LD A, 5
    JR .res_log
.res_win:
    LD HL, MSG_YOUWIN
    LD A, 7
    JR .res_log
.res_tu:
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
    LD A, (CFG_MODE)
    CP 3
    JR Z, .res_p2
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
; GAMEPLAY HELPERS & DUAL-MODE SIDE PANEL HUD (Solo vs VS Center HUD)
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

    LD A, (CFG_MODE)
    CP 3
    JP Z, TET_INIT_VS_PANELS

    ; --- SOLO SIDE PANELS (identical to V2) ---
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
    LD A, 20
    LD B, 0
    LD D, 10
    LD E, $34
    CALL SIDE_SET_ROW_COL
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

    LD A, (CFG_MODE)
    OR A
    JR Z, .hd_m
    CP 1
    JR Z, .hd_s
    LD HL, STR_M_ULT
    JR .hd_d
.hd_m: LD HL, STR_M_MARA
    JR .hd_d
.hd_s: LD HL, STR_M_40L
.hd_d:
    LD B, 8
    LD C, 9
    CALL SIDE_DRAW_STR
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
    LD HL, STR_ESC_P
    LD B, 6
    LD C, 177
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 92
    LD C, 9
    CALL SIDE_DRAW_STR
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

; --- VS CPU CENTER HUD (side cols 0..7 = PNT cols 12..19; row 1 cols 10..19 = 1P & CPU labels!) ---
TET_INIT_VS_PANELS:
    ; Row 0 cols 0..7: VS CPU Cyan ($74)
    LD A, 0
    LD B, 0
    LD D, 8
    LD E, $74
    CALL SIDE_SET_ROW_COL
    ; Row 1 cols 0..7: Win counter Yellow ($B4); cols 10..14: "1P" White ($F4); cols 15..19: "CPU-X" Orange/Yellow ($B4)
    LD A, 1
    LD B, 0
    LD D, 8
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 1
    LD B, 10
    LD D, 5
    LD E, $F4
    CALL SIDE_SET_ROW_COL
    LD A, 1
    LD B, 15
    LD D, 5
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 2 & Row 6 cols 0..7: HOLD / NEXT Yellow ($B4)
    LD A, 2
    LD B, 0
    LD D, 8
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    LD A, 6
    LD B, 0
    LD D, 8
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 16: TIME Cyan ($74), Row 17: MM:SS Yellow ($B4)
    LD A, 16
    LD B, 0
    LD D, 8
    LD E, $74
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD B, 0
    LD D, 8
    LD E, $B4
    CALL SIDE_SET_ROW_COL
    ; Row 21: Active battle log White ($F4)
    LD A, 21
    LD B, 0
    LD D, 8
    LD E, $F4
    CALL SIDE_SET_ROW_COL

    ; Static VS labels
    LD HL, STR_M_VS
    LD B, 14
    LD C, 1
    CALL SIDE_DRAW_STR
    LD HL, STR_HOLD
    LD B, 20
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_NEXT
    LD B, 20
    LD C, 49
    CALL SIDE_DRAW_STR
    LD HL, STR_TIME
    LD B, 20
    LD C, 129
    CALL SIDE_DRAW_STR
    LD A, $FF
    LD B, 1
    LD D, 6
    LD C, 146
    CALL SIDE_DRAW_HLINE
    LD HL, STR_ESC_VS
    LD B, 16
    LD C, 185
    CALL SIDE_DRAW_STR

    ; Top well headers in Row 1 (cols 10..14 -> PNT 1..5, cols 15..19 -> PNT 21..25)
    LD HL, STR_VS_1P
    LD B, 84
    LD C, 9
    CALL SIDE_DRAW_STR
    LD A, (CFG_CPU_LV)
    OR A
    JR Z, .vl_e
    CP 1
    JR Z, .vl_n
    LD HL, STR_VS_CH
    JR .vl_d
.vl_e: LD HL, STR_VS_CE
    JR .vl_d
.vl_n: LD HL, STR_VS_CN
.vl_d:
    LD B, 122
    LD C, 9
    CALL SIDE_DRAW_STR

    CALL SIDE_UPLOAD_ALL
    RET

TET_DRAW_HUD_STATS:
    LD A, (CFG_MODE)
    CP 3
    JP Z, TET_DRAW_VS_HUD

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

    LD HL, G_SCORE
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 8
    LD C, 73
    CALL SIDE_DRAW_STR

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
    LD A, (G_MIN)
    LD B, A
    LD A, (G_SEC)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
    LD B, 12
    LD C, 145
    CALL SIDE_DRAW_STR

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

TET_DRAW_VS_HUD:
    ; Win Score at Row 1 (cols 0..7, y=8..15)
    LD B, 0
    LD D, 8
    LD C, 8
    LD E, 8
    CALL SIDE_CLEAR_RECT
    CALL FMT_VS_SCORE
    LD HL, TIME_STR
    LD B, 16
    LD C, 9
    CALL SIDE_DRAW_STR
    ; Timer at Row 17 (cols 0..7, y=136..143)
    LD B, 0
    LD D, 8
    LD C, 136
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD A, (G_MIN)
    LD B, A
    LD A, (G_SEC)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
    LD B, 16
    LD C, 137
    CALL SIDE_DRAW_STR
    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

TET_LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD A, (CFG_MODE)
    CP 3
    JR Z, .lpi_vs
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
.lpi_vs:
    LD B, 0
    LD D, 8
    LD C, 152
    LD E, 26
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_1
    LD B, 2
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 2
    LD C, 169
    CALL SIDE_DRAW_STR
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

TET_LOG_PUSH:
    LD A, (CFG_MODE)
    CP 3
    JP Z, TET_LOG_PUSH_INSTANT  ; Instant clean battle log in VS mode (no 64px overflow!)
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
; VS CPU ENGINE: FRAME-DISTRIBUTED Z80 AI + GARBAGE CANCELING & RISING
; ============================================================================
CPU_INIT_MATCH:
    CALL CPU_BAG_REFILL
    XOR A
    LD (CPU_BAG_IDX), A
    CALL CPU_SPAWN_NEXT
    RET

CPU_BAG_REFILL:
    LD HL, CPU_BAG
    XOR A
    LD B, 7
.cbr_f:
    LD (HL), A
    INC HL
    INC A
    DJNZ .cbr_f
    LD B, 6
.cbr_sh:
    PUSH BC
    CALL NEXT_RNG
    LD C, B
    INC C
.cbr_mod:
    CP C
    JR C, .cbr_md
    SUB C
    JR .cbr_mod
.cbr_md:
    LD E, A
    LD D, 0
    LD HL, CPU_BAG
    ADD HL, DE
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, CPU_BAG
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    POP BC
    DJNZ .cbr_sh
    RET

CPU_SPAWN_NEXT:
    LD A, (CPU_BAG_IDX)
    LD E, A
    LD D, 0
    LD HL, CPU_BAG
    ADD HL, DE
    LD A, (HL)
    LD (CPU_TYPE), A
    LD A, (CPU_BAG_IDX)
    INC A
    CP 7
    JR C, .csn_ok
    CALL CPU_BAG_REFILL
    XOR A
.csn_ok:
    LD (CPU_BAG_IDX), A
    XOR A
    LD (CPU_ROT), A
    LD (AI_STATE), A
    LD A, 3
    LD (CPU_X), A
    LD A, 4
    LD (CPU_Y), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    LD D, 3
    LD E, 4
    CALL CPU_CHECK_FIT_BADE
    JR Z, .csn_fit
    LD A, 3                 ; YOU WIN!!
    CALL TRIGGER_RESULT
    RET
.csn_fit:
    LD A, 1
    LD (CPU_DIRTY), A
    RET

CPU_CHECK_FIT_BADE:
    PUSH DE
    CALL GET_SHAPE_IX_BA
    POP DE
    LD B, 4
.ccf_lp:
    LD A, D
    ADD A, (IX+0)
    CP 10
    JR NC, .ccf_no
    LD C, A
    LD A, E
    ADD A, (IX+1)
    CP 24
    JR NC, .ccf_no
    ADD A, A
    LD H, A
    ADD A, A
    ADD A, A
    ADD A, H
    ADD A, C
    LD L, A
    LD H, CPU_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .ccf_no
    INC IX
    INC IX
    DJNZ .ccf_lp
    XOR A
    RET
.ccf_no:
    OR 1
    RET

CPU_UPDATE:
    LD A, (CPU_CLR_TMR)
    OR A
    JR Z, .cu_no_clr
    DEC A
    LD (CPU_CLR_TMR), A
    JR Z, .cu_fin_clr
    AND 1
    RET NZ
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.cu_fin_clr:
    CALL CPU_FINISH_LINE_CLEAR
    RET
.cu_no_clr:
    LD A, (CPU_ARE_TMR)
    OR A
    JR Z, .cu_no_are
    DEC A
    LD (CPU_ARE_TMR), A
    RET NZ
    CALL CPU_SPAWN_NEXT
    RET
.cu_no_are:
    LD A, (AI_STATE)
    OR A
    JR Z, .ai_init
    CP 1
    JR Z, .ai_search
    JP .ai_move

.ai_init:
    XOR A
    LD (AI_TRY_ROT), A
    LD (AI_VALID), A
    LD A, $FE
    LD (AI_TRY_X), A
    LD HL, $8000
    LD (AI_BEST_SC), HL
    LD A, 1
    LD (AI_STATE), A
    RET

.ai_search:
    LD B, 2
.ais_lp:
    PUSH BC
    CALL AI_EVAL_ONE
    LD A, (AI_TRY_X)
    INC A
    LD (AI_TRY_X), A
    CP 10
    JR NZ, .ais_next
    LD A, $FE
    LD (AI_TRY_X), A
    LD A, (AI_TRY_ROT)
    INC A
    LD (AI_TRY_ROT), A
    CP 4
    JR C, .ais_next
    POP BC
    LD A, (AI_VALID)
    OR A
    JR NZ, .ais_go
    LD A, (CPU_ROT)
    LD (AI_BEST_ROT), A
    LD A, (CPU_X)
    LD (AI_BEST_X), A
.ais_go:
    LD A, 2
    LD (AI_STATE), A
    LD A, (CFG_CPU_LV)
    OR A
    LD A, 14
    JR Z, .ais_tm
    LD A, (CFG_CPU_LV)
    CP 1
    LD A, 6
    JR Z, .ais_tm
    LD A, 1
.ais_tm:
    LD (AI_MOVE_TMR), A
    RET
.ais_next:
    POP BC
    DJNZ .ais_lp
    RET

.ai_move:
    LD A, (AI_MOVE_TMR)
    OR A
    JR Z, .aim_act
    DEC A
    LD (AI_MOVE_TMR), A
    RET
.aim_act:
    LD A, (CFG_CPU_LV)
    OR A
    LD A, 8
    JR Z, .aim_st
    LD A, (CFG_CPU_LV)
    CP 1
    LD A, 3
    JR Z, .aim_st
    LD A, 1
.aim_st:
    LD (AI_MOVE_TMR), A

    LD A, (CPU_ROT)
    LD HL, AI_BEST_ROT
    CP (HL)
    JR Z, .aim_x
    LD A, (HL)
    LD (CPU_ROT), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_x:
    LD A, (CPU_X)
    LD HL, AI_BEST_X
    CP (HL)
    JR Z, .aim_drop
    SUB (HL)
    JP M, .aim_right
    LD HL, CPU_X
    DEC (HL)
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_right:
    LD HL, CPU_X
    INC (HL)
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_drop:
    LD A, (CPU_X)
    LD D, A
    LD A, (CPU_Y)
    LD E, A
.aim_dlp:
    INC E
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    JR Z, .aim_dlp
    DEC E
    LD A, E
    LD (CPU_Y), A
    CALL CPU_LOCK_AND_CLEAR
    RET

AI_EVAL_ONE:
    LD A, (AI_TRY_X)
    LD D, A
    LD E, 4
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    RET NZ

.aeo_drp:
    INC E
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    JR Z, .aeo_drp
    DEC E
    LD A, E
    LD (AI_SIM_Y), A

    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.aeo_st:
    LD A, (AI_SIM_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, AI_TRY_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD (HL), $7F
    INC IX
    INC IX
    DJNZ .aeo_st

    XOR A
    LD (AI_LINES), A
    LD HL, CPU_BOARD + 40
    LD C, 20
.aeo_flr:
    LD B, 10
    PUSH HL
.aeo_flc:
    LD A, (HL)
    OR A
    JR Z, .aeo_fln
    INC HL
    DJNZ .aeo_flc
    LD A, (AI_LINES)
    INC A
    LD (AI_LINES), A
.aeo_fln:
    POP HL
    LD DE, 10
    ADD HL, DE
    DEC C
    JR NZ, .aeo_flr

    LD HL, 0
    LD (AI_AGGH), HL
    XOR A
    LD (AI_HOLES), A
    LD C, 0
.aeo_col:
    LD L, C
    LD H, CPU_BOARD / 256
    LD DE, 40
    ADD HL, DE
    LD B, 20
    LD D, 0
    LD E, 0
.aeo_cr:
    LD A, (HL)
    OR A
    JR Z, .aeo_emp
    LD A, D
    OR A
    JR NZ, .aeo_cn
    LD D, 1
    LD E, B
    JR .aeo_cn
.aeo_emp:
    LD A, D
    OR A
    JR Z, .aeo_cn
    LD A, (AI_HOLES)
    INC A
    LD (AI_HOLES), A
.aeo_cn:
    PUSH DE
    LD DE, 10
    ADD HL, DE
    POP DE
    DJNZ .aeo_cr
    LD HL, AI_COL_H
    LD B, 0
    ADD HL, BC
    LD (HL), E
    LD HL, (AI_AGGH)
    LD D, 0
    ADD HL, DE
    LD (AI_AGGH), HL
    INC C
    LD A, C
    CP 10
    JR C, .aeo_col

    XOR A
    LD (AI_BUMP), A
    LD HL, AI_COL_H
    LD B, 9
.aeo_bm:
    LD A, (HL)
    INC HL
    SUB (HL)
    JR NC, .aeo_bp
    NEG
.aeo_bp:
    LD C, A
    LD A, (AI_BUMP)
    ADD A, C
    LD (AI_BUMP), A
    DJNZ .aeo_bm

    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.aeo_un:
    LD A, (AI_SIM_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, AI_TRY_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD (HL), 0
    INC IX
    INC IX
    DJNZ .aeo_un

    LD A, (AI_LINES)
    OR A
    LD HL, 0
    JR Z, .sc_ln_ok
    LD HL, 120
    CP 1
    JR Z, .sc_ln_1
    LD HL, 260
    CP 2
    JR Z, .sc_ln_ok
    LD HL, 420
    CP 3
    JR Z, .sc_ln_ok
    LD HL, 850
    JR .sc_ln_ok
.sc_ln_1:
    LD A, (CFG_CPU_LV)
    CP 2
    JR NZ, .sc_ln_ok
    LD HL, 55
.sc_ln_ok:
    PUSH HL
    LD HL, (AI_AGGH)
    ADD HL, HL
    ADD HL, HL
    EX DE, HL
    POP HL
    OR A
    SBC HL, DE
    PUSH HL
    LD A, (AI_HOLES)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    EX DE, HL
    POP HL
    OR A
    SBC HL, DE
    LD A, (AI_BUMP)
    LD E, A
    LD D, 0
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    LD A, (CFG_CPU_LV)
    OR A
    JR NZ, .sc_cmp
    LD A, (V_RNG)
    AND 63
    SUB 32
    LD E, A
    LD D, 0
    BIT 7, A
    JR Z, .sc_jp
    LD D, $FF
.sc_jp:
    ADD HL, DE
.sc_cmp:
    LD DE, (AI_BEST_SC)
    CALL CMP_HL_GT_DE_SIGNED
    RET NC
    LD (AI_BEST_SC), HL
    LD A, (AI_TRY_ROT)
    LD (AI_BEST_ROT), A
    LD A, (AI_TRY_X)
    LD (AI_BEST_X), A
    LD A, 1
    LD (AI_VALID), A
    RET

CMP_HL_GT_DE_SIGNED:
    LD A, H
    XOR D
    BIT 7, A
    JR NZ, .diff_sgn
    PUSH HL
    EX DE, HL
    OR A
    SBC HL, DE
    EX DE, HL
    POP HL
    RET
.diff_sgn:
    BIT 7, H
    JR Z, .yes_gt
    OR A
    RET
.yes_gt:
    SCF
    RET

CPU_LOCK_AND_CLEAR:
    LD A, (CPU_TYPE)
    ADD A, 3                ; MSX1 SC2 piece tiles = 3..9!
    LD (TMP_0), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.clk_lp:
    LD A, (CPU_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, CPU_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .clk_lp

    XOR A
    LD (CPU_CLR_CNT), A
    LD D, 0
.csf_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, CPU_BOARD / 256
    LD B, 10
.csf_chk:
    LD A, (HL)
    OR A
    JR Z, .csf_nxt
    INC HL
    DJNZ .csf_chk
    LD A, (CPU_CLR_CNT)
    CP 4
    JR NC, .csf_nxt
    LD E, A
    LD HL, CPU_CLR_ROWS
    LD B, 0
    LD C, E
    ADD HL, BC
    LD (HL), D
    INC A
    LD (CPU_CLR_CNT), A
.csf_nxt:
    INC D
    LD A, D
    CP 24
    JR C, .csf_row

    LD A, (CPU_CLR_CNT)
    OR A
    JR NZ, .c_has_clr
    LD A, $FF
    LD (CPU_REN), A
    CALL CPU_APPLY_GARBAGE
    LD A, (G_STATE)
    CP 1
    RET NZ
    LD A, 3
    LD (CPU_ARE_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.c_has_clr:
    LD A, 10
    LD (CPU_CLR_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET

CPU_FINISH_LINE_CLEAR:
    LD A, (CPU_CLR_CNT)
    LD B, A
    LD IX, CPU_CLR_ROWS
.cc_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .cc_top0
    LD E, A
.cc_sh:
    PUSH DE
    LD A, E
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, CPU_BOARD / 256
    SUB 10
    LD L, A
    LD H, CPU_BOARD / 256
    LD BC, 10
    LDIR
    POP DE
    DEC E
    JR NZ, .cc_sh
.cc_top0:
    LD HL, CPU_BOARD
    LD B, 10
.cc_z0:
    LD (HL), 0
    INC HL
    DJNZ .cc_z0
    INC IX
    POP BC
    DJNZ .cc_lp

    LD A, (CPU_CLR_CNT)
    CP 1
    LD B, 0
    JR Z, .ca_b2b_brk
    CP 2
    LD B, 1
    JR Z, .ca_b2b_brk
    CP 3
    LD B, 2
    JR Z, .ca_b2b_brk
    LD B, 4
    LD A, (CPU_B2B)
    OR A
    JR Z, .ca_b2b_s
    INC B
.ca_b2b_s:
    LD A, 1
    LD (CPU_B2B), A
    JR .ca_ren
.ca_b2b_brk:
    XOR A
    LD (CPU_B2B), A
.ca_ren:
    LD HL, CPU_REN
    INC (HL)
    LD A, (HL)
    CP 2
    JR C, .ca_send
    INC B
    CP 4
    JR C, .ca_send
    INC B
.ca_send:
    LD A, B
    OR A
    JR Z, .ca_done
    LD HL, CPU_GARB_Q
    LD C, (HL)
    CP C
    JR C, .ca_part_can
    SUB C
    LD (HL), 0
    LD HL, P1_GARB_Q
    ADD A, (HL)
    CP 20
    JR C, .ca_st_p1
    LD A, 20
.ca_st_p1:
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD HL, MSG_VS_INC
    CALL TET_LOG_PUSH
    JR .ca_done
.ca_part_can:
    LD B, A
    LD A, C
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
.ca_done:
    XOR A
    LD (CPU_CLR_CNT), A
    LD A, 3
    LD (CPU_ARE_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET

VS_P1_SEND_ATTACK:
    OR A
    RET Z
    LD (VS_ATK_TMP), A
    LD HL, P1_GARB_Q
    LD C, (HL)
    CP C
    JR C, .vp_only_can
    SUB C
    LD (HL), 0
    LD B, A
    LD A, C
    OR A
    JR Z, .vp_no_cl
    PUSH BC
    LD HL, MSG_VS_CAN
    CALL TET_LOG_PUSH
    POP BC
.vp_no_cl:
    LD A, B
    OR A
    JR Z, .vp_gdirty
    LD HL, CPU_GARB_Q
    ADD A, (HL)
    CP 20
    JR C, .vp_st_c
    LD A, 20
.vp_st_c:
    LD (HL), A
    LD HL, MSG_VS_SND
    CALL TET_LOG_PUSH
    JR .vp_gdirty
.vp_only_can:
    LD B, A
    LD A, C
    SUB B
    LD (HL), A
    LD HL, MSG_VS_CAN
    CALL TET_LOG_PUSH
.vp_gdirty:
    LD A, 1
    LD (GARB_DIRTY), A
    RET

P1_APPLY_GARBAGE:
    LD A, (P1_GARB_Q)
    OR A
    RET Z
    CP 8
    JR C, .p1g_n
    LD A, 8
.p1g_n:
    LD B, A
    LD HL, P1_GARB_Q
    LD A, (HL)
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD (G_DIRTY), A
    LD H, RAM_BOARD / 256
    CALL BOARD_RISE_GARBAGE
    LD A, 9
    CALL PLAY_SFX
    RET

CPU_APPLY_GARBAGE:
    LD A, (CPU_GARB_Q)
    OR A
    RET Z
    CP 8
    JR C, .cg_n
    LD A, 8
.cg_n:
    LD B, A
    LD HL, CPU_GARB_Q
    LD A, (HL)
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD (CPU_DIRTY), A
    LD H, CPU_BOARD / 256
    CALL BOARD_RISE_GARBAGE
    RET

; Rise B lines of 1-hole gray garbage (tile 18!) on board at page H
BOARD_RISE_GARBAGE:
    PUSH HL
    PUSH BC
    CALL NEXT_RNG
.brg_m:
    CP 10
    JR C, .brg_mok
    SUB 10
    JR .brg_m
.brg_mok:
    LD (TMP_7), A
    POP BC
    POP HL
.brg_lp:
    PUSH BC
    PUSH HL
    LD D, H
    LD E, 0
    LD L, 10
    LD BC, 230
    LDIR
    POP HL
    PUSH HL
    LD L, 230
    LD B, 10
    LD C, 0
.brg_fill:
    LD A, (TMP_7)
    CP C
    LD A, 18                ; MSX1 SC2 Gray Garbage tile = 18!
    JR NZ, .brg_wr
    XOR A
.brg_wr:
    LD (HL), A
    INC HL
    INC C
    DJNZ .brg_fill
    POP HL
    POP BC
    DJNZ .brg_lp
    RET

; ============================================================================
; SPAWN, HOLD, SRS ROTATION & 1P GAMEPLAY UPDATE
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
    LD A, (CFG_MODE)
    CP 3
    LD A, 4                 ; CPU WIN!
    JR Z, .sp_res
    XOR A                   ; GAME OVER!
.sp_res:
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

TET_TICK_CLOCK:
    LD HL, (G_TOTAL_F)
    INC HL
    LD (G_TOTAL_F), HL
    LD A, (CFG_MODE)
    CP 2
    JR Z, .clk_down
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
    LD A, 2
    CALL TRIGGER_RESULT
    RET

TET_UPDATE:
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
    CALL TET_TICK_CLOCK
    LD A, (G_STATE)
    CP 1
    RET NZ
    CALL TET_TICK_DAS_ONLY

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
    LD A, (G_ARE_TMR)
    OR A
    JR Z, .no_are
    DEC A
    LD (G_ARE_TMR), A
    RET NZ
    CALL TET_SPAWN_NEXT
    RET
.no_are:
    LD HL, V_KEY_HLD
    CALL CHECK_EDGE
    JR Z, .chk_cw
    CALL TET_DO_HOLD
    RET
.chk_cw:
    LD HL, V_KEY_CW
    CALL CHECK_EDGE
    JR Z, .chk_ccw
    XOR A
    CALL TET_TRY_ROTATE
.chk_ccw:
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR Z, .chk_drp
    LD A, 1
    CALL TET_TRY_ROTATE
.chk_drp:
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
; SHAPE LOOKUP, COLLISION, T-SPIN & LINE CLEAR
; ============================================================================
GET_SHAPE_IX:
    LD A, (P_TYPE)
    LD B, A
    LD A, (P_ROT)
GET_SHAPE_IX_BA:
    LD C, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, C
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
    LD A, (CFG_MODE)
    CP 3
    LD A, 4
    JR Z, .lk_ov
    XOR A
.lk_ov:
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
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_p1g
    CALL P1_APPLY_GARBAGE
.no_p1g:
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
    LD (VS_ATK_TMP), A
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
    LD A, 4
    LD (VS_ATK_TMP), A
    LD HL, MSG_TETRIS
    JR .sc_got
.sc_1: LD DE, 100
    LD HL, MSG_SINGLE
    JR .sc_got
.sc_2: LD DE, 300
    LD A, 1
    LD (VS_ATK_TMP), A
    LD HL, MSG_DOUBLE
    JR .sc_got
.sc_3: LD DE, 500
    LD A, 2
    LD (VS_ATK_TMP), A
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
    LD A, 6
    LD (VS_ATK_TMP), A
    LD HL, MSG_TST
    JR .sc_got
.tsn1: LD DE, 800
    LD A, 2
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSS
    JR .sc_got
.tsn2: LD DE, 1200
    LD A, 4
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSD
    JR .sc_got
.sc_ts_mini:
    LD A, (CLR_CNT)
    CP 1
    JR Z, .tsm1
    LD DE, 400
    LD A, 1
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSM2
    JR .sc_got
.tsm1: LD DE, 200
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
    LD HL, VS_ATK_TMP
    INC (HL)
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
    LD HL, G_MAX_REN
    CP (HL)
    JR C, .ren_add
    LD (HL), A
.ren_add:
    CP 2
    JR C, .ren_sc
    LD HL, VS_ATK_TMP
    INC (HL)
    CP 4
    JR C, .ren_sc
    INC (HL)
.ren_sc:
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
    LD HL, VS_ATK_TMP
    LD A, (HL)
    ADD A, 10
    LD (HL), A
    LD HL, MSG_PC
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
.no_pc:
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_vs_atk
    LD A, (VS_ATK_TMP)
    CALL VS_P1_SEND_ATTACK
.no_vs_atk:
    LD HL, (G_LINES)
    LD A, (CLR_CNT)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (G_LINES), HL
    LD A, (CFG_MODE)
    CP 1
    JR NZ, .chk_lvup
    LD A, H
    OR A
    JR NZ, .win_40l
    LD A, L
    CP 40
    JR C, .no_lvup
.win_40l:
    XOR A
    LD (CLR_CNT), A
    LD A, 1
    CALL TRIGGER_RESULT
    RET
.chk_lvup:
    LD A, (CFG_MODE)
    CP 3
    JR Z, .no_lvup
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
; V2b PNT RENDER DISPATCH (Title Banner, Solo Well, Dual-Well VS CPU, Pause)
; ============================================================================
RENDER_CURRENT_PNT:
    LD A, (G_STATE)
    OR A
    JP Z, .ren_title

    LD A, (CFG_MODE)
    CP 3
    JP Z, RENDER_VS_PNT

    ; --- SOLO GAMEPLAY / PAUSE / RESULT ---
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
    LD A, 220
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
    LD HL, RAM_PNT_BUF
    XOR A
    LD B, 0
.rt_b0:
    LD (HL), A
    INC HL
    INC A
    DJNZ .rt_b0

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
    LD A, 220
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
    LD HL, RAM_PNT_BUF + 11*32 + 13
    LD A, 214
    LD B, 6
.ps_txt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .ps_txt
    JP DRAW_BOXES_EXT

; ============================================================================
; VS CPU DUAL-WELL PNT RENDERER (32x24: x=0 Bar, 1..10 1P, 12..19 HUD, 21..30 CPU, 31 Bar)
; ============================================================================
RENDER_VS_PNT:
    ; 1. Fill entire 32x24 PNT with dark-blue background (220)
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, 767
    LD (HL), 220
    LDIR

    ; 2. Map Center HUD cols 12..19 on all 24 rows to side-panel cols 0..7!
    LD HL, RAM_PNT_BUF + 12
    LD D, 0
.vs_ch:
    LD A, D
    AND 7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD B, 8
.vs_chc:
    LD (HL), A
    INC HL
    INC A
    DJNZ .vs_chc
    LD BC, 24
    ADD HL, BC
    INC D
    LD A, D
    CP 24
    JR C, .vs_ch

    ; 3. Row 1 top well labels: PNT cols 1..5 -> side cols 10..14 (tiles 62..66), cols 21..25 -> side cols 15..19 (tiles 67..71)
    LD HL, RAM_PNT_BUF + 1*32 + 1
    LD A, 62
    LD B, 5
.vs_l1p:
    LD (HL), A
    INC HL
    INC A
    DJNZ .vs_l1p
    LD HL, RAM_PNT_BUF + 1*32 + 21
    LD A, 67
    LD B, 5
.vs_lcp:
    LD (HL), A
    INC HL
    INC A
    DJNZ .vs_lcp

    ; 4. Row 22 bottom bezel floors for 1P (cols 0..11) and CPU (cols 20..31)
    LD HL, RAM_PNT_BUF + 22*32 + 0
    LD (HL), 21
    INC HL
    LD B, 10
.vs_fl1:
    LD (HL), 20
    INC HL
    DJNZ .vs_fl1
    LD (HL), 22

    LD HL, RAM_PNT_BUF + 22*32 + 20
    LD (HL), 21
    INC HL
    LD B, 10
.vs_fl2:
    LD (HL), 20
    INC HL
    DJNZ .vs_fl2
    LD (HL), 22

    ; 5. Check PAUSE (hide BOTH wells!)
    LD A, (G_STATE)
    CP 2
    JR NZ, .vs_live

    LD DE, RAM_PNT_BUF + 2*32 + 0
    LD B, 20
.vs_psr:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.vs_ps1:
    LD A, 31
    LD (DE), A
    INC DE
    DJNZ .vs_ps1
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 9                ; skip 8 center cols -> land at col 20
    ADD HL, BC
    EX DE, HL
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.vs_ps2:
    LD A, 31
    LD (DE), A
    INC DE
    DJNZ .vs_ps2
    LD A, 19
    LD (DE), A
    INC DE
    POP BC
    DJNZ .vs_psr
    ; Stamp "PAUSED" in both wells (row 11)
    LD HL, RAM_PNT_BUF + 11*32 + 3
    LD A, 214
    LD B, 6
.vs_pt1:
    LD (HL), A
    INC HL
    INC A
    DJNZ .vs_pt1
    LD HL, RAM_PNT_BUF + 11*32 + 23
    LD A, 214
    LD B, 6
.vs_pt2:
    LD (HL), A
    INC HL
    INC A
    DJNZ .vs_pt2
    JP DRAW_VS_BOXES

.vs_live:
    ; 6. Render 1P Well (cols 0..11, rows 2..21)
    LD HL, RAM_BOARD + 40
    LD DE, RAM_PNT_BUF + 2*32 + 0
    LD B, 20
.v1_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.v1_c:
    LD A, (HL)
    OR A
    JR NZ, .v1_b
    LD A, 1
.v1_b:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .v1_c
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .v1_r

    ; 1P Line Clear Flash / Ghost / Active Piece
    LD A, (G_CLR_TMR)
    OR A
    JR Z, .v1_nofl
    AND 2
    LD C, 17
    JR NZ, .v1_flc
    LD C, 0
.v1_flc:
    LD A, (CLR_CNT)
    LD B, A
    LD IX, CLR_ROWS
.v1_fllp:
    PUSH BC
    LD A, (IX+0)
    SUB 4
    JR C, .v1_flsk
    CP 20
    JR NC, .v1_flsk
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT_BUF + 1
    ADD HL, DE
    LD B, 10
.v1_flcc:
    LD (HL), C
    INC HL
    DJNZ .v1_flcc
.v1_flsk:
    INC IX
    POP BC
    DJNZ .v1_fllp
    JR .v_render_cpu

.v1_nofl:
    LD A, (G_STATE)
    CP 1
    JR NZ, .v_render_cpu
    LD A, (G_ARE_TMR)
    OR A
    JR NZ, .v_render_cpu
    LD A, (CFG_GHOST)
    OR A
    JR Z, .v1_nogh
    LD A, (P_Y)
    PUSH AF
.v1_ghlp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .v1_ghlp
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
.v1_nogh:
    LD A, (P_Y)
    LD (TMP_4), A
    LD A, (P_TYPE)
    ADD A, 3
    LD B, A
    LD A, (G_LOCK_ON)
    OR A
    JR Z, .v1_actn
    LD A, (G_LOCK_TMR)
    CP 18
    JR C, .v1_actn
    LD A, (V_FRAME)
    AND 2
    JR Z, .v1_actn
    LD B, 17
.v1_actn:
    LD A, B
    CALL TET_STAMP_PIECE

.v_render_cpu:
    ; 7. Render CPU Well (cols 20..31, rows 2..21)
    LD HL, CPU_BOARD + 40
    LD DE, RAM_PNT_BUF + 2*32 + 20
    LD B, 20
.vc_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.vc_c:
    LD A, (HL)
    OR A
    JR NZ, .vc_b
    LD A, 1
.vc_b:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .vc_c
    LD A, 19
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .vc_r

    ; CPU Line Clear Flash or Active Piece
    LD A, (CPU_CLR_TMR)
    OR A
    JR Z, .vc_nofl
    AND 2
    LD C, 17
    JR NZ, .vc_flc
    LD C, 0
.vc_flc:
    LD A, (CPU_CLR_CNT)
    LD B, A
    LD IX, CPU_CLR_ROWS
.vc_fllp:
    PUSH BC
    LD A, (IX+0)
    SUB 4
    JR C, .vc_flsk
    CP 20
    JR NC, .vc_flsk
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT_BUF + 21
    ADD HL, DE
    LD B, 10
.vc_flcc:
    LD (HL), C
    INC HL
    DJNZ .vc_flcc
.vc_flsk:
    INC IX
    POP BC
    DJNZ .vc_fllp
    JR .v_garb_bars

.vc_nofl:
    LD A, (G_STATE)
    CP 1
    JR NZ, .v_garb_bars
    LD A, (CPU_ARE_TMR)
    OR A
    JR NZ, .v_garb_bars
    ; Stamp active CPU piece at col +21
    LD A, (CPU_TYPE)
    ADD A, 3
    LD (TMP_0), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.vc_stlp:
    LD A, (CPU_Y)
    ADD A, (IX+1)
    SUB 4
    JR C, .vc_stn
    CP 20
    JR NC, .vc_stn
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (CPU_X)
    ADD A, (IX+0)
    ADD A, 21
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.vc_stn:
    INC IX
    INC IX
    DJNZ .vc_stlp

.v_garb_bars:
    ; 8. Overlay Red Incoming Garbage Warning Bars (tile 7) on col 0 (1P) & col 31 (CPU)!
    LD A, (P1_GARB_Q)
    OR A
    JR Z, .vgb_cpu
    CP 20
    JR C, .vgb_p1c
    LD A, 20
.vgb_p1c:
    LD B, A
    LD HL, RAM_PNT_BUF + 21*32 + 0
    LD DE, -32
.vgb_p1lp:
    LD (HL), 7
    ADD HL, DE
    DJNZ .vgb_p1lp
.vgb_cpu:
    LD A, (CPU_GARB_Q)
    OR A
    JR Z, DRAW_VS_BOXES
    CP 20
    JR C, .vgb_c1c
    LD A, 20
.vgb_c1c:
    LD B, A
    LD HL, RAM_PNT_BUF + 21*32 + 31
    LD DE, -32
.vgb_c1lp:
    LD (HL), 7
    ADD HL, DE
    DJNZ .vgb_c1lp

DRAW_VS_BOXES:
    ; Frameless pure-black 4x2 windows in Center HUD cols 14..17!
    ; HOLD (rows 3..4)
    LD HL, RAM_PNT_BUF + 3*32 + 14
    CALL CLEAR_4X2_BLACK
    LD A, (P_HOLD)
    CP $FF
    JR Z, .vs_nx
    LD B, A
    LD A, (P_HOLD_USED)
    LD C, A
    LD A, B
    LD D, 14
    LD E, 3
    CALL STAMP_MINI_PIECE
.vs_nx:
    ; NEXT 1 (rows 7..8)
    LD HL, RAM_PNT_BUF + 7*32 + 14
    CALL CLEAR_4X2_BLACK
    LD A, (BAG_IDX)
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 14
    LD E, 7
    CALL STAMP_MINI_PIECE
    ; NEXT 2 (rows 10..11)
    LD HL, RAM_PNT_BUF + 10*32 + 14
    CALL CLEAR_4X2_BLACK
    LD A, (BAG_IDX)
    INC A
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 14
    LD E, 10
    CALL STAMP_MINI_PIECE
    ; NEXT 3 (rows 13..14)
    LD HL, RAM_PNT_BUF + 13*32 + 14
    CALL CLEAR_4X2_BLACK
    LD A, (BAG_IDX)
    ADD A, 2
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 14
    LD E, 13
    CALL STAMP_MINI_PIECE
    RET

CLEAR_4X2_BLACK:
    LD B, 2
.c4b_r:
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    LD DE, 29
    ADD HL, DE
    DJNZ .c4b_r
    RET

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
    LD HL, RAM_PNT_BUF + 3*32 + 2
    CALL DRAW_4X2_BOX
    LD A, (P_HOLD)
    CP $FF
    JR Z, .draw_nexts
    LD B, A
    LD A, (P_HOLD_USED)
    LD C, A
    LD A, B
    LD D, 3
    LD E, 4
    CALL STAMP_MINI_PIECE

.draw_nexts:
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

STAMP_MINI_PIECE:
    LD (TMP_0), A
    LD A, C
    LD (TMP_1), A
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

    SUB 2
    LD C, A
    LD A, (TMP_1)
    OR A
    JR NZ, .sm_3dim
    LD A, C
    ADD A, A
    ADD A, C
    ADD A, 192
    JR .sm_3base
.sm_3dim:
    LD A, 207
.sm_3base:
    DEC A
    LD (TMP_2), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, MINI_3W_TBL
    ADD IX, DE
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
    DB 0,1,2,0, 1,3,3,2
    DB 0,1,3,2, 1,3,2,0
    DB 1,3,2,0, 0,1,3,2
    DB 1,2,0,0, 1,3,3,2
    DB 0,0,1,2, 1,3,3,2

TET_STAMP_PIECE:
    LD (TMP_0), A
    CALL GET_SHAPE_IX
    LD A, (CFG_MODE)
    CP 3
    LD A, 1
    JR Z, .st_off
    LD A, 11
.st_off:
    LD (TMP_1), A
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
    LD HL, TMP_1
    ADD A, (HL)
    ; Recompute HL = row*32 + col
    LD E, A
    LD D, 0
    LD A, (TMP_4)
    ADD A, (IX+1)
    SUB 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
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
STR_M_VS:    DB "VS CPU", 0
STR_T_OPT:   DB "OPTIONS", 0
STR_O_DAS_S: DB "DAS: STD", 0
STR_O_DAS_F: DB "DAS: FAST", 0
STR_O_GH_ON: DB "GHOST: ON", 0
STR_O_GH_OF: DB "GHOST: OFF", 0
STR_O_BGM_A: DB "BGM: TYPE-A", 0
STR_O_BGM_B: DB "BGM: TYPE-B", 0
STR_O_BGM_C: DB "BGM: TYPE-C", 0
STR_O_BGM_O: DB "BGM: OFF", 0
STR_O_CPU_E: DB "CPU: EASY", 0
STR_O_CPU_N: DB "CPU: NORM", 0
STR_O_CPU_H: DB "CPU: HARD", 0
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
STR_ESC_VS:  DB "ESC:P", 0
STR_VS_1P:   DB "1P", 0
STR_VS_CE:   DB "CPU-E", 0
STR_VS_CN:   DB "CPU-N", 0
STR_VS_CH:   DB "CPU-H", 0
STR_K1:      DB "L/R  MOVE", 0
STR_K2:      DB "Z/X  ROT", 0
STR_K3:      DB "C    HOLD", 0
STR_K4:      DB "U/SP DROP", 0
STR_K5:      DB "ESC  PAUSE", 0

MSG_M_MARA:  DB "> MARATHON", 0
MSG_M_40L:   DB "> 40 LINES!", 0
MSG_M_ULT:   DB "> ULTRA 2:00", 0
MSG_M_VS:    DB "> VS CPU!", 0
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
MSG_YOUWIN:  DB "> YOU WIN!!", 0
MSG_CPUWIN:  DB "> CPU WIN!", 0
MSG_VS_SND:  DB "> ATTACK!!", 0
MSG_VS_CAN:  DB "> CANCEL!!", 0
MSG_VS_INC:  DB "> INCOMING!", 0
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
    src = make_tetris_v2b_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v2b.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v2b.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    code_end = syms["KICK_I"] + 80
    otir_cnt = rom[:code_end - 0x4000].count(b"\xED\xB3")
    actual = (code_end - 0x4000) + 512 + 4096 + 4096
    print(f"Built pj06_tetris_v2b.rom (V2b MSX1 SC2 Ornate + VS CPU): {len(rom)}B "
          f"(code {code_end - 0x4000}B, payload {actual}B / 32768B = {actual/32768*100:.1f}%, OTIR={otir_cnt})")
    assert otir_cnt == 0, f"Found {otir_cnt} OTIR opcodes in V2b code!"

if __name__ == "__main__":
    build()
