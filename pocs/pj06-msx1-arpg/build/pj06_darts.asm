; --- MSX1 BIOS & Hardware Ports ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
D_STATE     EQU $C502       ; 0=AIM_X, 1=AIM_Y, 2=RESULT_PAUSE, 3=CPU_TURN, 4=GAME_OVER
TURN_WHO    EQU $C503       ; 0=YOU, 1=CPU
DART_NUM    EQU $C504       ; 0, 1, 2 (3 darts per round!)
AIM_X       EQU $C505       ; 64..191 (board spans X=64..191, Y=0..127!)
AIM_Y       EQU $C506       ; 4..120
AIM_DIR     EQU $C507
PAUSE_TMR   EQU $C508
LAST_HIT    EQU $C509       ; last dart score (0..60)
P1_SCR      EQU $C50A       ; u16 (starts at 301!)
CPU_SCR     EQU $C50C       ; u16 (starts at 301!)
ROUND_START EQU $C50E       ; u16 (score at start of 3-dart turn for Bust restore!)
DART_X0     EQU $C510       ; 3 stuck dart coords (X, Y) x 3
DART_Y0     EQU $C511
DART_X1     EQU $C512
DART_Y1     EQU $C513
DART_X2     EQU $C514
DART_Y2     EQU $C515
DART_CNT    EQU $C516       ; 0..3 stuck darts visible

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_ACT       EQU $C528
K_RST       EQU $C529
OLD_ACT     EQU $C52A
OLD_RST     EQU $C52B
LINE_STR    EQU $C560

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
    LD B, $E2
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

    LD HL, DATA_PGT0
    LD DE, VRAM_PGT0
    LD BC, 1152
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 1152
    CALL VDP_LDIRVM
    LD HL, DATA_PGT1
    LD DE, VRAM_PGT1
    LD BC, 1152
    CALL VDP_LDIRVM
    LD HL, DATA_PCT1
    LD DE, VRAM_PCT1
    LD BC, 1152
    CALL VDP_LDIRVM
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    LD A, $53
    LD (RNG_SEED), A
    CALL INIT_MATCH

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    DI
    CALL BLIT_SAT
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL DARTS_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_MATCH:
    LD HL, DATA_BG
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    XOR A
    LD (D_STATE), A
    LD (TURN_WHO), A
    LD (DART_NUM), A
    LD (AIM_DIR), A
    LD (LAST_HIT), A
    LD (DART_CNT), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 128
    LD (AIM_X), A
    LD A, 64
    LD (AIM_Y), A
    LD HL, 301
    LD (P1_SCR), HL
    LD (CPU_SCR), HL
    LD (ROUND_START), HL
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

DARTS_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .du_s
    JP INIT_MATCH
.du_s:
    LD A, (D_STATE)
    OR A
    JR Z, .st_x
    CP 1
    JR Z, .st_y
    CP 2
    JP Z, DU_ST_PAUSE
    CP 3
    JP Z, DU_ST_CPU
    RET                     ; 4 = GAME OVER

.st_x:
    ; Sweep Crosshair Horizontally across Dartboard (X = 72..184)!
    LD A, (AIM_DIR)
    OR A
    JR NZ, .xl
    LD A, (AIM_X)
    ADD A, 3
    CP 184
    JR C, .xs
    LD A, 1
    LD (AIM_DIR), A
    LD A, 184
    JR .xs
.xl:
    LD A, (AIM_X)
    SUB 3
    CP 72
    JR NC, .xs
    XOR A
    LD (AIM_DIR), A
    LD A, 72
.xs:
    LD (AIM_X), A
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (D_STATE), A
    XOR A
    LD (AIM_DIR), A
    LD A, 1                 ; "X LOCKED!! NOW PRESS [Z] TO LOCK VERTICAL & THROW!"
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.st_y:
    ; Sweep Crosshair Vertically across Dartboard (Y = 8..120)!
    LD A, (AIM_DIR)
    OR A
    JR NZ, .yu
    LD A, (AIM_Y)
    ADD A, 3
    CP 118
    JR C, .ys
    LD A, 1
    LD (AIM_DIR), A
    LD A, 118
    JR .ys
.yu:
    LD A, (AIM_Y)
    SUB 3
    CP 10
    JR NC, .ys
    XOR A
    LD (AIM_DIR), A
    LD A, 10
.ys:
    LD (AIM_Y), A
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    ; THROW DART AT (AIM_X, AIM_Y)!!
    CALL RESOLVE_THROW
    RET

RESOLVE_THROW:
    ; Record stuck dart pin!
    LD A, (DART_CNT)
    CP 3
    JR NC, .rt_sc
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, DART_X0
    ADD HL, DE
    LD A, (AIM_X)
    LD (HL), A
    INC HL
    LD A, (AIM_Y)
    LD (HL), A
    LD HL, DART_CNT
    INC (HL)
.rt_sc:
    ; Lookup exact dartboard score from 32x32 4px LUT!
    ; gx = (AIM_X - 64) >> 2 (0..31), gy = AIM_Y >> 2 (0..31)
    LD A, (AIM_X)
    SUB 64
    SRL A
    SRL A
    AND 31
    LD E, A
    LD A, (AIM_Y)
    SRL A
    SRL A
    AND 31
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; gy * 32
    LD D, 0
    ADD HL, DE
    LD DE, DATA_SCORE
    ADD HL, DE
    LD A, (HL)              ; 0..60!
    LD (LAST_HIT), A

    ; Apply score to active player (P1_SCR or CPU_SCR) with official 301 BUST check!
    LD E, A
    LD D, 0
    LD A, (TURN_WHO)
    OR A
    JR NZ, .ap_cpu
    LD HL, (P1_SCR)
    OR A
    SBC HL, DE
    JR C, .p1_bust
    LD (P1_SCR), HL
    LD A, H
    OR L
    JR Z, .p1_win
    LD A, 2                 ; "NICE THROW!! CHECK SCORE & READY NEXT DART!"
    CALL SET_MSG_A
    JR .th_fin
.p1_bust:
    LD HL, (ROUND_START)
    LD (P1_SCR), HL
    LD A, 2
    LD (DART_NUM), A        ; End turn immediately on bust!
    LD A, 4                 ; "BUST!! SCORE RESTORED TO START OF ROUND!"
    CALL SET_MSG_A
    JR .th_fin
.p1_win:
    LD A, 4
    LD (D_STATE), A
    LD A, 5                 ; "CHECKOUT 0!! YOU WIN DARTS 301!! PRESS [R]!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX
    RET

.ap_cpu:
    LD HL, (CPU_SCR)
    OR A
    SBC HL, DE
    JR C, .cp_bust
    LD (CPU_SCR), HL
    LD A, H
    OR L
    JR Z, .cp_win
    LD A, 3                 ; "CPU THROWS A DART ON THE BOARD!!"
    CALL SET_MSG_A
    JR .th_fin
.cp_bust:
    LD HL, (ROUND_START)
    LD (CPU_SCR), HL
    LD A, 2
    LD (DART_NUM), A
    LD A, 4
    CALL SET_MSG_A
    JR .th_fin
.cp_win:
    LD A, 4
    LD (D_STATE), A
    LD A, 6                 ; "CPU CHECKOUT 0!! CPU WINS! PRESS [R] TO REMATCH!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 3
    CALL PLAY_SFX
    RET

.th_fin:
    LD A, 2
    LD (D_STATE), A
    LD A, 24
    LD (PAUSE_TMR), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2
    JP PLAY_SFX

DU_ST_PAUSE:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    LD A, (DART_NUM)
    INC A
    CP 3
    JR C, .nx_dart
    ; Switch turn (YOU <-> CPU)!
    XOR A
    LD (DART_NUM), A
    LD (DART_CNT), A
    LD A, (TURN_WHO)
    XOR 1
    LD (TURN_WHO), A
    OR A
    JR NZ, .go_cpu_rn
    LD HL, (P1_SCR)
    LD (ROUND_START), HL
    XOR A
    LD (D_STATE), A
    LD A, 0                 ; "YOUR TURN!! PRESS [Z] TO LOCK HORIZONTAL AIM!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET
.go_cpu_rn:
    LD HL, (CPU_SCR)
    LD (ROUND_START), HL
    LD A, 3
    LD (D_STATE), A
    LD A, 20
    LD (PAUSE_TMR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET
.nx_dart:
    LD (DART_NUM), A
    LD A, (TURN_WHO)
    OR A
    JR NZ, .nx_c
    XOR A
    LD (D_STATE), A
    LD A, 0
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET
.nx_c:
    LD A, 3
    LD (D_STATE), A
    LD A, 20
    LD (PAUSE_TMR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

DU_ST_CPU:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    ; Smart CPU aims near T20 (128, 30) or Bullseye (128, 64) w/ slight scatter!
    CALL NEXT_RNG
    AND 31
    ADD A, 112
    LD (AIM_X), A
    CALL NEXT_RNG
    AND 31
    ADD A, 22
    LD (AIM_Y), A
    JP RESOLVE_THROW

UPDATE_SAT:
    LD IY, RAM_SAT
    ; Sprite 0: Aiming Crosshair (hidden during CPU turn / game over)
    LD A, (D_STATE)
    CP 2
    JR NC, .xh_h
    LD A, (AIM_Y)
    SUB 8
    LD (IY+0), A
    LD A, (AIM_X)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 0
    LD A, (D_STATE)
    OR A
    LD A, 7                 ; Cyan X-aim
    JR Z, .xh_c
    LD A, 11                ; Gold Y-aim!
.xh_c:
    LD (IY+3), A
    JR .st_pins
.xh_h:
    LD (IY+0), 208

.st_pins:
    ; Sprites 1..3: Stuck Dart Pins (strictly 4 sprites total!)
    LD IX, DART_X0
    LD B, 3
    LD HL, RAM_SAT + 4
    LD C, 0
.sp_l:
    LD A, (DART_CNT)
    CP C
    JR Z, .sp_hd
    JR C, .sp_hd
    LD A, (IX+1)            ; Y
    SUB 9
    LD (HL), A
    INC HL
    LD A, (IX+0)            ; X
    SUB 7
    LD (HL), A
    INC HL
    LD (HL), 4              ; pat 4 = Dart Pin
    INC HL
    LD A, (TURN_WHO)
    OR A
    LD A, 15                ; White player dart
    JR Z, .sp_co
    LD A, 13                ; Magenta CPU dart
.sp_co:
    LD (HL), A
    INC HL
    JR .sp_nx
.sp_hd:
    LD (HL), 208
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), 0
    INC HL
.sp_nx:
    INC IX
    INC IX
    INC C
    DJNZ .sp_l
    LD (HL), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX Routines ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET
BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET
BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET
INIT_CONSOLE_STATIC:
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 16*32
    LD B, 32
.bz: LD (HL), 1
     INC HL
     DJNZ .bz
    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT
    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN
    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 512
    LD C, VDP_DATA
    LD B, 0
    OTIR
    RET
FILL_SEQ_PNT:
.fs: LD (HL), A
     INC A
     INC HL
     DJNZ .fs
     RET
FILL_PCT2_RUN:
    PUSH AF
    PUSH BC
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PCT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP BC
    POP AF
.fp_t:
    LD C, 8
.fp_r:
    OUT (VDP_DATA), A
    DEC C
    JR NZ, .fp_r
    DJNZ .fp_t
    RET
STREAM_STR4_BOOT:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, DT_R17
    BIT 1, (HL)
    JP NZ, DT_R18
    BIT 2, (HL)
    JP NZ, DT_R20L
    BIT 3, (HL)
    JP NZ, DT_R20R
    RET
DT_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD HL, (P1_SCR)
    LD DE, LINE_STR + 4
    CALL FMT3_TO_DE
    LD HL, (CPU_SCR)
    LD DE, LINE_STR + 13
    CALL FMT3_TO_DE
    LD A, (LAST_HIT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 23
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
DT_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DART_NUM)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (TURN_WHO)
    OR A
    JR Z, .r18_go
    LD A, 'C'
    LD (LINE_STR + 14), A
    LD A, 'P'
    LD (LINE_STR + 15), A
    LD A, 'U'
    LD (LINE_STR + 16), A
.r18_go:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
DT_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
DT_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
GET_MSG_HL:
    LD A, (MSG_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET
PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.pk_r:
    LD A, (DE)
    OR (HL)
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET
SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
    RET
NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 37
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
    RET
FMT3_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET
FMT2_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET
FMT_DIV_DE:
    LD B, '0'
.fl:
    OR A
    SBC HL, DE
    JR C, .fo
    INC B
    JR .fl
.fo:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET
READ_INPUTS:
    XOR A
    LD (K_ACT), A
    LD (K_RST), A
    LD A, 8
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r1
    LD A, 1
    LD (K_ACT), A
.r1:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r2
    LD A, 1
    LD (K_ACT), A
.r2:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET
PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 8
    LD (SFX_TMR), A
    RET
SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $1E
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

STR_R17_STATIC: DB "DARTS301YOU:301  CPU:301  HIT:+00                       ", 0
STR_R18_STATIC: DB "ROUND : DART 1/3 TURN:YOU  [301 MATCH]                  ", 0
TPL_R17_DYN:    DB "YOU:301  CPU:301  HIT:+00       ", 0
TPL_R18_DYN:    DB "DART 1/3 TURN:YOU  [301 MATCH]  ", 0
STR_CTRL:       DB "[Z/SPACE]:LOCK X -> LOCK Y & THROW   [R]:NEW 301 MATCH  ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "YOUR TURN!! PRESS [Z/SPACE] TO LOCK HORIZONTAL AIM!     ", 0
M_1:            DB "X LOCKED!! PRESS [Z/SPACE] TO LOCK VERTICAL & THROW!    ", 0
M_2:            DB "DART STUCK!! NICE SHOT! GET READY FOR NEXT DART!        ", 0
M_3:            DB "CPU THROWS A DART AT THE BOARD!!                        ", 0
M_4:            DB "BUST!! SCORE EXCEEDED ZERO — RESTORED TO ROUND START!   ", 0
M_5:            DB "CHECKOUT 0!! YOU WIN DARTS 301!! PRESS [R] TO REMATCH!  ", 0
M_6:            DB "CPU CHECKOUT 0!! CPU WINS! PRESS [R] FOR REMATCH!       ", 0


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

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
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

EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Write null-terminated string HL to RAM_PNT at (col=B, row=C), adding tile offset D (0 or 96 or 160)
PNT_STR:
    PUSH DE
    PUSH HL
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
    LD DE, RAM_PNT
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP HL                  ; HL = string
    POP BC                  ; B = tile offset (was D)
.ps_lp:
    LD A, (HL)
    OR A
    RET Z
    CP ' '
    JR Z, .ps_sp
    ADD A, B
    JR .ps_wr
.ps_sp:
    XOR A
.ps_wr:
    LD (DE), A
    INC HL
    INC DE
    JR .ps_lp

    ORG $8000
DATA_PGT0:      INCBIN "build/wave11_assets/dt_pgt0.bin"
DATA_PCT0:      INCBIN "build/wave11_assets/dt_pct0.bin"
DATA_PGT1:      INCBIN "build/wave11_assets/dt_pgt1.bin"
DATA_PCT1:      INCBIN "build/wave11_assets/dt_pct1.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/dt_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/dt_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/dt_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_BG:        INCBIN "build/wave11_assets/dt_bg.bin"
DATA_SCORE:     INCBIN "build/wave11_assets/dt_score1024.bin"
