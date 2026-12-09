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
STAGE_NO    EQU $C501       ; 0..2
F_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=RENDER
CUR_X       EQU $C503       ; 0..4
CUR_Y       EQU $C504       ; 0..4
LIT_CNT     EQU $C505       ; 0..25
MOVES       EQU $C506       ; u16

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_U         EQU $C528
K_D         EQU $C529
K_L         EQU $C52A
K_R         EQU $C52B
K_ACT       EQU $C52C
K_RST       EQU $C52D
OLD_U       EQU $C52E
OLD_D       EQU $C52F
OLD_L       EQU $C530
OLD_R       EQU $C531
OLD_ACT     EQU $C532
OLD_RST     EQU $C533

GRID        EQU $C540       ; 25B (0=OFF, 1=ON)
LINE_STR    EQU $C580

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

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 72
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 72
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 72
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 72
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
    LD BC, 32
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
    XOR A
    LD (STAGE_NO), A
    CALL INIT_STAGE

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
    CALL FL_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_STAGE:
    LD A, (STAGE_NO)
    LD B, A
    LD HL, DATA_LEVELS
    OR A
    JR Z, .is_cp
    LD DE, 25
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, GRID
    LD BC, 25
    LDIR

    XOR A
    LD (F_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (MOVES), HL
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL COUNT_LIT
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

COUNT_LIT:
    LD HL, GRID
    LD B, 25
    LD C, 0
.cl_l:
    LD A, (HL)
    OR A
    JR Z, .cl_n
    INC C
.cl_n:
    INC HL
    DJNZ .cl_l
    LD A, C
    LD (LIT_CNT), A
    RET

; Render 5x5 16x16px grid at cols 11..20, rows 3..12!
RENDER_BOARD:
    LD IX, RAM_PNT + 3*32 + 11
    LD DE, 0
    LD B, 5
.rb_y:
    PUSH BC
    LD B, 5
.rb_x:
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 1
    JR Z, .wr4
    LD A, 5
.wr4:
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    INC DE
    INC IX
    INC IX
    DJNZ .rb_x
    PUSH DE
    LD DE, 54
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

FL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .fl_s
    JP INIT_STAGE
.fl_s:
    LD A, (F_STATE)
    CP 2
    JR Z, .st_rn
    OR A
    JR Z, .play
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (STAGE_NO)
    INC A
    CP 3
    JR C, .ns
    XOR A
.ns:
    LD (STAGE_NO), A
    JP INIT_STAGE

.st_rn:
    CALL COUNT_LIT
    CALL RENDER_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (LIT_CNT)
    OR A
    JR Z, .win
    XOR A
    LD (F_STATE), A
    RET
.win:
    LD A, 1
    LD (F_STATE), A
    LD A, 1                 ; "ALL LIGHTS OUT!! [Z]:NEXT STAGE [R]:RETRY"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

.play:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, (CUR_X)
    OR A
    JR Z, .ck_r
    DEC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_u
    LD A, (CUR_X)
    CP 4
    JR NC, .ck_u
    INC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_d
    LD A, (CUR_Y)
    OR A
    JR Z, .ck_d
    DEC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .ck_act
    LD A, (CUR_Y)
    CP 4
    JR NC, .ck_act
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX

.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z

    ; Flip (CUR_X, CUR_Y) and up to 4 neighbors!
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL TOGGLE_BC

    LD A, B
    OR A
    JR Z, .t_r
    DEC B
    CALL TOGGLE_BC
    INC B
.t_r:
    LD A, B
    CP 4
    JR NC, .t_u
    INC B
    CALL TOGGLE_BC
    DEC B
.t_u:
    LD A, C
    OR A
    JR Z, .t_d
    DEC C
    CALL TOGGLE_BC
    INC C
.t_d:
    LD A, C
    CP 4
    JR NC, .t_done
    INC C
    CALL TOGGLE_BC
.t_done:
    LD HL, (MOVES)
    INC HL
    LD (MOVES), HL
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (F_STATE), A
    RET

TOGGLE_BC:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, C
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    XOR 1
    LD (HL), A
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (F_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 11
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 8
    LD (IY+4), $D0
    RET
.off:
    LD (IY+0), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 8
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
    JP NZ, FL_R17
    BIT 1, (HL)
    JP NZ, FL_R18
    BIT 2, (HL)
    JP NZ, FL_R20L
    BIT 3, (HL)
    JP NZ, FL_R20R
    RET
FL_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (LIT_CNT)
    LD HL, LINE_STR + 12
    CALL FMT2_A_HL
    LD HL, (MOVES)
    LD DE, LINE_STR + 21
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
FL_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
FL_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
FL_R20R:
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
FMT2_A_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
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
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_ACT), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_U), A
.r3: BIT 6, B
     JR NZ, .r4
     LD A, 1
     LD (K_D), A
.r4: BIT 7, B
     JR NZ, .r5
     LD A, 1
     LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r6
    LD A, 1
    LD (K_ACT), A
.r6:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET
PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 7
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

STR_R17_STATIC: DB "FLIP    STG:1/3 LIT:00/25 MV:000                        ", 0
STR_R18_STATIC: DB "LIGHTS: TURN ALL YELLOW CELLS OFF [5X5]                 ", 0
TPL_R17_DYN:    DB "STG:1/3 LIT:00/25 MV:000        ", 0
TPL_R18_DYN:    DB "TURN ALL YELLOW CELLS OFF [5X5] ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:FLIP CROSS  [R]:RESET STAGE            ", 0

MSG_PTRS:       DW M_0, M_1
M_0:            DB "PRESS [Z] TO FLIP CELL + 4 NEIGHBORS! TURN ALL OFF!     ", 0
M_1:            DB "ALL LIGHTS OUT!! [Z]:NEXT STAGE [R]:RETRY               ", 0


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
DATA_PGT:       INCBIN "build/puzzle5_assets/fl_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle5_assets/fl_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle5_assets/fl_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle5_assets/fl_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle5_assets/fl_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle5_assets/fl_levels.bin"
