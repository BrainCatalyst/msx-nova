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

; ============================================================================
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B
RAM_SAT     EQU $C300       ; 32B
LAB_MAP     EQU $C340       ; 128B (16x8 metatiles for active lab stage!)

; 2 Independent Liquid Mercury Blobs (16B each at $C400 & $C410):
;   +0: active (0/1), +1..2: X (8.8 px), +3..4: Y (8.8 px),
;   +5: vx (s8), +6: vy (s8), +7: vol (50/100), +8: color (14=SLV,8=RED,7=CYN,13=MAG), +9: split_cd
BLOBS       EQU $C400
BLOB0       EQU $C400
BLOB1       EQU $C410

V_FRAME     EQU $C440
MC_MODE     EQU $C442       ; 0=PLAY, 1=STAGE_CLR, 2=FAIL
STAGE_IDX   EQU $C443       ; 0..2
TILT_X      EQU $C444       ; s8 (-16..+16)
TILT_Y      EQU $C445       ; s8 (-16..+16)
GATE_OPEN   EQU $C446       ; 0=LOCKED, 1=OPEN
REQ_COLOR   EQU $C447       ; required goal color (8=RED, 13=MAGENTA)
TOT_VOL     EQU $C448       ; total active volume %
BLOB_CNT    EQU $C449       ; 1 or 2
STATE_TMR   EQU $C44A
TIME_SEC    EQU $C44B
SEC_CNT     EQU $C44C
MC_SCORE    EQU $C44D       ; 2B
MSG_ID      EQU $C44F       ; 0..7
MAP_DIRTY   EQU $C450

SFX_TMR     EQU $C452
SFX_TYPE    EQU $C453

K_L         EQU $C454
K_R         EQU $C455
K_U         EQU $C456
K_D         EQU $C457
K_NXT       EQU $C458
K_RST       EQU $C459
K_LVL       EQU $C45A       ; Z / SPACE (Instant Table Level & Precision Brake!)
OLD_NXT     EQU $C45B
OLD_RST     EQU $C45C

TMP_0       EQU $C460
TMP_1       EQU $C461
TMP_2       EQU $C462
T4_TID      EQU $C470
T4_COL      EQU $C471
T4_ROW      EQU $C472
T4_ATTR     EQU $C473
T4_BUF      EQU $C478       ; 8B
LINE_STR    EQU $C490       ; 64B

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
    LD B, $E2               ; SCREEN 2 + 16x16 HW Sprites!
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

    ; Load shared Lab Tileset into BOTH Bank 0 and Bank 1!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 384
    CALL VDP_LDIRVM

    ; Bank 2 Base Tiles & Sprites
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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    XOR A
    LD (STAGE_IDX), A
    LD HL, 0
    LD (MC_SCORE), HL
    CALL LOAD_LAB

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    LD A, (MAP_DIRTY)
    OR A
    JR Z, .no_md
    CALL BUILD_LAB_PNT
    XOR A
    LD (MAP_DIRTY), A
.no_md:
    CALL UPDATE_SAT
    CALL BLIT_SAT
    CALL RENDER_CONSOLE
    CALL BLIT_PNT_FULL
    EI

    CALL READ_INPUTS
    CALL MERCURY_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

LOAD_LAB:
    LD A, (STAGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, LAB_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LAB_MAP
    LD BC, 128
    LDIR

    LD A, (STAGE_IDX)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, LAB_META
    ADD HL, DE
    LD B, (HL)
    INC HL
    LD C, (HL)
    INC HL
    LD A, (HL)
    LD (REQ_COLOR), A

    PUSH BC
    LD HL, BLOBS
    LD DE, BLOBS + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    POP BC

    LD A, 1
    LD (BLOB0 + 0), A
    XOR A
    LD (BLOB0 + 1), A
    LD A, B
    LD (BLOB0 + 2), A
    XOR A
    LD (BLOB0 + 3), A
    LD A, C
    LD (BLOB0 + 4), A
    LD A, 100
    LD (BLOB0 + 7), A
    LD A, 14
    LD (BLOB0 + 8), A

    XOR A
    LD (MC_MODE), A
    LD (TILT_X), A
    LD (TILT_Y), A
    LD (GATE_OPEN), A
    LD (MSG_ID), A
    LD A, 60
    LD (TIME_SEC), A
    LD (SEC_CNT), A
    LD A, 100
    LD (TOT_VOL), A
    LD A, 1
    LD (BLOB_CNT), A
    LD (MAP_DIRTY), A
    RET

BUILD_LAB_PNT:
    LD C, 0
.bp_y:
    LD B, 0
.bp_x:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, LAB_MAP
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    LD (TMP_0), A

    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE

    LD A, (TMP_0)
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    INC B
    LD A, B
    CP 16
    JR C, .bp_x
    INC C
    LD A, C
    CP 8
    JR C, .bp_y
    RET

MERCURY_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .chk_nx
    CALL LOAD_LAB
    LD A, 1
    CALL PLAY_SFX
    RET
.chk_nx:
    LD A, (K_NXT)
    LD HL, OLD_NXT
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    LD A, (STAGE_IDX)
    INC A
    CP 3
    JR C, .nx_ok
    XOR A
.nx_ok:
    LD (STAGE_IDX), A
    CALL LOAD_LAB
    LD A, 1
    CALL PLAY_SFX
    RET

.md_c:
    LD A, (MC_MODE)
    OR A
    JR Z, .m_play
    CP 1
    RET NZ
    LD HL, STATE_TMR
    DEC (HL)
    RET NZ
    LD A, (STAGE_IDX)
    INC A
    CP 3
    JR C, .mc_n
    XOR A
.mc_n:
    LD (STAGE_IDX), A
    CALL LOAD_LAB
    RET

.m_play:
    LD HL, SEC_CNT
    DEC (HL)
    JR NZ, .tilt_ctl
    LD (HL), 60
    LD A, (TIME_SEC)
    OR A
    JR Z, .tilt_ctl
    DEC A
    LD (TIME_SEC), A

.tilt_ctl:
    ; [Z/SPACE]: Instant Table Level & Precision Liquid Brake!
    LD A, (K_LVL)
    OR A
    JR Z, .tl_r
    XOR A
    LD (TILT_X), A
    LD (TILT_Y), A
    LD A, (BLOB0 + 5)
    SRA A
    LD (BLOB0 + 5), A
    LD A, (BLOB0 + 6)
    SRA A
    LD (BLOB0 + 6), A
    LD A, (BLOB1 + 5)
    SRA A
    LD (BLOB1 + 5), A
    LD A, (BLOB1 + 6)
    SRA A
    LD (BLOB1 + 6), A
    JR .step_b
.tl_r:
    LD A, (K_R)
    OR A
    JR Z, .tl_l
    LD A, (TILT_X)
    ADD A, 4
    CALL CLAMP_TILT
    LD (TILT_X), A
    JR .tl_y
.tl_l:
    LD A, (K_L)
    OR A
    JR Z, .tl_x0
    LD A, (TILT_X)
    SUB 4
    CALL CLAMP_TILT
    LD (TILT_X), A
    JR .tl_y
.tl_x0:
    LD HL, TILT_X
    CALL DECAY_HL
    CALL DECAY_HL
    CALL DECAY_HL

.tl_y:
    LD A, (K_D)
    OR A
    JR Z, .tl_u
    LD A, (TILT_Y)
    ADD A, 4
    CALL CLAMP_TILT
    LD (TILT_Y), A
    JR .step_b
.tl_u:
    LD A, (K_U)
    OR A
    JR Z, .tl_y0
    LD A, (TILT_Y)
    SUB 4
    CALL CLAMP_TILT
    LD (TILT_Y), A
    JR .step_b
.tl_y0:
    LD HL, TILT_Y
    CALL DECAY_HL
    CALL DECAY_HL
    CALL DECAY_HL

.step_b:
    LD IX, BLOB0
    CALL UPDATE_ONE_BLOB
    LD IX, BLOB1
    CALL UPDATE_ONE_BLOB

    ; Check RE-MERGE + COLOR MIXING (RED + CYAN = MAGENTA)
    LD A, (BLOB0 + 0)
    OR A
    JR Z, .sum_v
    LD A, (BLOB1 + 0)
    OR A
    JR Z, .sum_v
    LD A, (BLOB0 + 9)
    OR A
    JR NZ, .sum_v
    LD A, (BLOB1 + 9)
    OR A
    JR NZ, .sum_v
    LD A, (BLOB0 + 2)
    LD HL, BLOB1 + 2
    SUB (HL)
    BIT 7, A
    JR Z, .m_dx
    NEG
.m_dx:
    CP 14
    JR NC, .sum_v
    LD A, (BLOB0 + 4)
    LD HL, BLOB1 + 4
    SUB (HL)
    BIT 7, A
    JR Z, .m_dy
    NEG
.m_dy:
    CP 14
    JR NC, .sum_v

    ; MERGE BLOB 1 INTO BLOB 0 WITH COLOR MIXING!!
    XOR A
    LD (BLOB1 + 0), A
    LD A, (BLOB0 + 7)
    LD HL, BLOB1 + 7
    ADD A, (HL)
    CP 100
    JR C, .mv_ok
    LD A, 100
.mv_ok:
    LD (BLOB0 + 7), A
    LD A, (BLOB0 + 8)
    LD B, A
    LD A, (BLOB1 + 8)
    LD C, A
    CP B
    JR Z, .mc_same
    LD A, B
    ADD A, C
    CP 15                   ; RED (8) + CYAN (7) == 15 -> MAGENTA (13)!!
    JR NZ, .mc_ov
    LD A, 13
    LD (BLOB0 + 8), A
    LD A, 4
    LD (MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    JR .sum_v
.mc_ov:
    LD A, B
    CP 14
    JR NZ, .mc_same
    LD A, C
    LD (BLOB0 + 8), A
.mc_same:
    LD A, 3
    LD (MSG_ID), A
    LD A, 2
    CALL PLAY_SFX

.sum_v:
    LD A, (BLOB0 + 0)
    OR A
    JR NZ, .sv_c
    LD A, (BLOB1 + 0)
    OR A
    JR Z, .sv_fail
    LD HL, BLOB1
    LD DE, BLOB0
    LD BC, 16
    LDIR
    XOR A
    LD (BLOB1 + 0), A
.sv_c:
    XOR A
    LD B, A
    LD C, A
    LD A, (BLOB0 + 0)
    OR A
    JR Z, .sv_1
    INC B
    LD A, (BLOB0 + 7)
    ADD A, C
    LD C, A
.sv_1:
    LD A, (BLOB1 + 0)
    OR A
    JR Z, .sv_2
    INC B
    LD A, (BLOB1 + 7)
    ADD A, C
    LD C, A
.sv_2:
    LD A, B
    LD (BLOB_CNT), A
    LD A, C
    LD (TOT_VOL), A
    CP 50
    RET NC
.sv_fail:
    LD A, 2
    LD (MC_MODE), A
    LD A, 7
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    RET

UPDATE_ONE_BLOB:
    LD A, (IX+0)
    OR A
    RET Z
    LD A, (IX+9)
    OR A
    JR Z, .ub_acc
    DEC (IX+9)

.ub_acc:
    LD A, (TILT_X)
    SRA A
    ADD A, (IX+5)
    CALL CLAMP_BVEL
    LD (IX+5), A

    LD A, (TILT_Y)
    SRA A
    ADD A, (IX+6)
    CALL CLAMP_BVEL
    LD (IX+6), A

    LD A, (V_FRAME)
    AND 1
    JR NZ, .ub_mx
    LD A, (IX+5)
    CALL DECAY_A
    LD (IX+5), A
    LD A, (IX+6)
    CALL DECAY_A
    LD (IX+6), A

.ub_mx:
    LD L, (IX+1)
    LD H, (IX+2)
    PUSH HL
    LD A, (IX+5)
    CALL SIGN_EXT_DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD A, H
    CP 8
    JR C, .ub_xb
    CP 248
    JR NC, .ub_xb
    PUSH HL
    LD B, H
    LD C, (IX+4)
    CALL GET_LAB_CELL
    POP HL
    CP 2
    JR Z, .ub_xb
    CP 7
    JR Z, .ub_xb
    POP DE
    LD (IX+1), L
    LD (IX+2), H
    JR .ub_my
.ub_xb:
    POP HL
    LD (IX+1), L
    LD (IX+2), H
    LD A, (IX+5)
    SRA A
    NEG
    LD (IX+5), A

.ub_my:
    LD L, (IX+3)
    LD H, (IX+4)
    PUSH HL
    LD A, (IX+6)
    CALL SIGN_EXT_DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD A, H
    CP 8
    JR C, .ub_yb
    CP 120
    JR NC, .ub_yb
    PUSH HL
    LD B, (IX+2)
    LD C, H
    CALL GET_LAB_CELL
    POP HL
    CP 2
    JR Z, .ub_yb
    CP 7
    JR Z, .ub_yb
    POP DE
    LD (IX+3), L
    LD (IX+4), H
    JR .ub_tile
.ub_yb:
    POP HL
    LD (IX+3), L
    LD (IX+4), H
    LD A, (IX+6)
    SRA A
    NEG
    LD (IX+6), A

.ub_tile:
    LD B, (IX+2)
    LD C, (IX+4)
    CALL GET_LAB_CELL
    OR A
    JR NZ, .ut_sp
    LD (IX+0), 0
    LD A, 6
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    RET

.ut_sp:
    CP 3
    JR NZ, .ut_pr
    LD A, (BLOB1 + 0)
    OR A
    RET NZ
    LD A, (IX+9)
    OR A
    RET NZ
    ; SPLIT INTO TWO 50% LIQUID BLOBS!
    LD A, 50
    LD (BLOB0 + 7), A
    LD HL, BLOB0
    LD DE, BLOB1
    LD BC, 16
    LDIR
    LD A, 30
    LD (BLOB0 + 9), A
    LD (BLOB1 + 9), A
    LD A, (BLOB0 + 4)
    SUB 22
    LD (BLOB0 + 4), A
    LD A, (BLOB1 + 4)
    ADD A, 22
    LD (BLOB1 + 4), A
    LD A, -18 & $FF
    LD (BLOB0 + 6), A
    LD A, 18
    LD (BLOB1 + 6), A
    LD A, 1
    LD (MSG_ID), A
    LD A, 2
    CALL PLAY_SFX
    RET

.ut_pr:
    CP 4
    JR NZ, .ut_pc
    LD A, (IX+8)
    CP 8
    RET Z
    LD (IX+8), 8
    LD A, 2
    LD (MSG_ID), A
    LD A, 1
    CALL PLAY_SFX
    RET

.ut_pc:
    CP 5
    JR NZ, .ut_sw
    LD A, (IX+8)
    CP 7
    RET Z
    LD (IX+8), 7
    LD A, 2
    LD (MSG_ID), A
    LD A, 1
    CALL PLAY_SFX
    RET

.ut_sw:
    CP 6
    JR NZ, .ut_gl
    LD A, (GATE_OPEN)
    OR A
    RET NZ
    LD A, (IX+8)
    CP 8
    JR Z, .open_g
    CP 13
    RET NZ
.open_g:
    LD A, 1
    LD (GATE_OPEN), A
    LD (MAP_DIRTY), A
    LD HL, LAB_MAP
    LD B, 128
.og_l:
    LD A, (HL)
    CP 7
    JR NZ, .og_n
    LD (HL), 9
.og_n:
    INC HL
    DJNZ .og_l
    LD A, 5
    LD (MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    RET

.ut_gl:
    CP 8
    RET NZ
    LD A, (REQ_COLOR)
    CP (IX+8)
    RET NZ
    LD A, (IX+7)
    CP 50
    RET C
    LD A, 1
    LD (MC_MODE), A
    LD A, 60
    LD (STATE_TMR), A
    LD HL, (MC_SCORE)
    LD DE, 1000
    ADD HL, DE
    LD (MC_SCORE), HL
    LD A, 6
    LD (MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    RET

GET_LAB_CELL:
    LD A, C
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, B
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, LAB_MAP
    ADD HL, DE
    LD A, (HL)
    RET

CLAMP_TILT:
    BIT 7, A
    JR NZ, .ct_n
    CP 16
    RET C
    LD A, 16
    RET
.ct_n:
    CP -16 & $FF
    RET NC
    LD A, -16 & $FF
    RET

CLAMP_BVEL:
    BIT 7, A
    JR NZ, .cb_n
    CP 96
    RET C
    LD A, 96
    RET
.cb_n:
    CP -96 & $FF
    RET NC
    LD A, -96 & $FF
    RET

DECAY_HL:
    LD A, (HL)
    CALL DECAY_A
    LD (HL), A
    RET

DECAY_A:
    OR A
    RET Z
    BIT 7, A
    JR NZ, .da_n
    DEC A
    RET
.da_n:
    INC A
    RET

SIGN_EXT_DE:
    LD E, A
    LD D, 0
    BIT 7, E
    RET Z
    LD D, $FF
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD IX, BLOB0
    CALL EMIT_BLOB_SPR
    LD IX, BLOB1
    CALL EMIT_BLOB_SPR
    LD (IY+0), $D0
    RET

EMIT_BLOB_SPR:
    LD A, (IX+0)
    OR A
    RET Z
    LD A, (IX+4)
    SUB 8
    LD (IY+0), A
    LD A, (IX+2)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 12
    LD (IY+3), 15
    LD A, (IX+4)
    SUB 8
    LD (IY+4), A
    LD A, (IX+2)
    SUB 8
    LD (IY+5), A
    LD A, (IX+7)
    CP 75
    JR C, .eb_sm
    LD A, (V_FRAME)
    AND 8
    LD A, 0
    JR Z, .eb_p
    LD A, 4
    JR .eb_p
.eb_sm:
    LD A, 8
.eb_p:
    LD (IY+6), A
    LD A, (IX+8)
    LD (IY+7), A
    LD DE, 8
    ADD IY, DE
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 20
    JP VDP_LDIRVM

RENDER_CONSOLE:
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

    LD A, 16
    LD (T4_TID), A

    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (STAGE_IDX)
    ADD A, '1'
    LD (LINE_STR + 19), A
    LD A, (STAGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, LAB_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR + 24
    LD BC, 14
    LDIR
    LD HL, (MC_SCORE)
    LD DE, LINE_STR + 45
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 17
    LD E, $F1
    CALL PUT_STR4_B2

    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (TOT_VOL)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 4
    CALL FMT3_TO_DE
    LD A, (BLOB_CNT)
    ADD A, '0'
    LD (LINE_STR + 16), A
    LD A, (BLOB0 + 8)
    CALL COL_STR_HL
    LD DE, LINE_STR + 24
    LD BC, 7
    LDIR
    LD A, (REQ_COLOR)
    CALL COL_STR_HL
    LD DE, LINE_STR + 38
    LD BC, 7
    LDIR
    LD HL, LINE_STR
    LD B, 1
    LD C, 18
    LD E, $31
    CALL PUT_STR4_B2

    LD HL, TPL_R19
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (TILT_X)
    LD DE, LINE_STR + 7
    CALL FMT_S8_CLEAN
    LD A, (TILT_Y)
    LD DE, LINE_STR + 13
    CALL FMT_S8_CLEAN
    LD A, (GATE_OPEN)
    OR A
    LD HL, STR_G_LCK
    JR Z, .g_cp
    LD HL, STR_G_OPN
.g_cp:
    LD DE, LINE_STR + 24
    LD BC, 6
    LDIR
    LD A, (TIME_SEC)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 39
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 19
    LD E, $E1
    CALL PUT_STR4_B2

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
    LD B, 1
    LD C, 21
    LD E, $B1
    CALL PUT_STR4_B2

    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD E, $71
    CALL PUT_STR4_B2
    RET

COL_STR_HL:
    CP 8
    LD HL, C_RED
    RET Z
    CP 7
    LD HL, C_CYN
    RET Z
    CP 13
    LD HL, C_MAG
    RET Z
    LD HL, C_SLV
    RET

FMT_S8_CLEAN:
    PUSH AF
    BIT 7, A
    JR Z, .fp
    LD A, '-'
    LD (DE), A
    INC DE
    POP AF
    NEG
    JR .fd
.fp:
    LD A, '+'
    LD (DE), A
    INC DE
    POP AF
.fd:
    LD L, A
    LD H, 0
    JP FMT2_TO_DE

PUT_STR4_B2:
    LD A, B
    LD (T4_COL), A
    LD A, C
    LD (T4_ROW), A
    LD A, E
    LD (T4_ATTR), A
.ps_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ps_sp
    INC HL
    LD E, A
    JR .ps_pk
.ps_sp:
    LD E, ' '
.ps_pk:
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
    POP IX
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    POP IY
    LD HL, T4_BUF
    LD B, 8
.pk_r:
    LD A, (IY+0)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    OR (IX+0)
    LD (HL), A
    INC HL
    INC IX
    INC IY
    DJNZ .pk_r
    LD A, (T4_TID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    ADD A, $10
    LD D, A
    LD E, L
    PUSH DE
    LD HL, T4_BUF
    LD BC, 8
    CALL VDP_LDIRVM
    POP DE
    LD A, D
    ADD A, $20
    LD H, A
    LD L, E
    CALL VDP_SET_WR
    LD A, (T4_ATTR)
    LD B, 8
.wr_c:
    OUT (VDP_DATA), A
    DJNZ .wr_c
    LD A, (T4_ROW)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (T4_COL)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (T4_TID)
    LD (HL), A
    INC A
    LD (T4_TID), A
    LD HL, T4_COL
    INC (HL)
    POP HL
    JP .ps_l

FMT5_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10000
    CALL FMT_DIV_DE
    LD DE, 1000
    CALL FMT_DIV_DE
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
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
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 6
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_LVL), A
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
    JR NZ, .r4m
    LD A, 1
    LD (K_LVL), A
.r4m:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r4n
    LD A, 1
    LD (K_RST), A
.r4n:
    BIT 3, B
    JR NZ, .joy
    LD A, 1
    LD (K_NXT), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    RET
.ju: LD A, 1
     LD (K_U), A
     RET
.jr: LD A, 1
     LD (K_R), A
     RET
.jd: LD A, 1
     LD (K_D), A
     RET
.jl: LD A, 1
     LD (K_L), A
     RET

PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 12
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
    LD A, (SFX_TYPE)
    CP 4
    JR Z, .sf_hi
    CP 3
    JR Z, .sf_lo
    LD A, $48
    JR .sf_o
.sf_hi:
    LD A, C
    ADD A, A
    ADD A, $24
    JR .sf_o
.sf_lo:
    LD A, $E0
.sf_o:
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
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

LAB_PTRS:   DW LAB_1, LAB_2, LAB_3
LAB_NAMES:  DW LN_1, LN_2, LN_3
LN_1:       DB "RED GATE      "
LN_2:       DB "SPLIT & MIX   "
LN_3:       DB "TWIN CHANNELS "

LAB_META:
    DB 40, 64, 8, 0         ; Stage 1: spawn (40,64), Goal requires RED (8)
    DB 32, 64, 13, 0        ; Stage 2: spawn (32,64), Goal requires MAGENTA (13 = RED+CYAN!)
    DB 32, 64, 13, 0        ; Stage 3: spawn (32,64), Goal requires MAGENTA (13)

LAB_1:
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 2,1,1,1,1,1,4,1,1,2,1,1,1,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,1,1,1,0,0,1,1,1,7,1,1,0,1,8,2
    DB 2,1,1,1,0,0,1,1,1,7,1,1,0,1,1,2
    DB 2,1,1,1,1,1,1,6,1,2,1,1,1,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2

LAB_2:
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 2,1,1,1,1,4,1,1,6,2,1,1,1,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,1,1,1,2,2,2,1,1,7,1,1,1,1,8,2
    DB 2,1,1,3,2,2,2,1,1,7,1,1,1,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,1,1,1,1,5,1,1,1,2,1,1,1,1,1,2
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2

LAB_3:
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 2,1,1,1,1,4,0,1,6,2,1,1,0,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,1,1,3,0,0,0,1,1,7,1,1,1,1,8,2
    DB 2,1,1,1,0,0,0,1,1,7,1,1,1,1,1,2
    DB 2,1,1,1,1,1,1,1,1,2,1,1,1,1,1,2
    DB 2,1,1,1,1,5,0,1,1,2,1,1,0,1,1,2
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2

TPL_R17:    DB "MERCURY LAB  STAGE 1/3: RED GATE       SCORE:00000          ", 0
TPL_R18:    DB "VOL:100%  BLOBS:1  DROP:SILVER   GOAL:RED                   ", 0
TPL_R19:    DB "TILT X:+00 Y:+00   GATE:LOCKED    TIME:60S                  ", 0
C_SLV:      DB "SILVER "
C_RED:      DB "RED    "
C_CYN:      DB "CYAN   "
C_MAG:      DB "MAGENTA"
STR_G_LCK:  DB "LOCKED"
STR_G_OPN:  DB "OPEN! "
STR_CTRL:   DB "ARROWS:TILT  [Z/SPC]:LEVEL BRAKE  [N]:NEXT  [R]:RESET       ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:        DB "TILT TABLE TO DYE MERCURY, UNLOCK GATES & REACH GOAL!       ", 0
M_1:        DB "SPLIT INTO 2 LIQUID DROPS!! DYE BOTH & RE-MERGE!            ", 0
M_2:        DB "MERCURY DYED!! ROLL ONTO MATCHING SWITCH OR RE-MERGE!       ", 0
M_3:        DB "DROPS RE-MERGED!! 100% UNIFIED LIQUID MERCURY!              ", 0
M_4:        DB "COLOR MIXED!! RED + CYAN = MAGENTA MERCURY!!                ", 0
M_5:        DB "RED SWITCH TRIGGERED!! LASER BARRIER OPENED!!               ", 0
M_6:        DB "EXPERIMENT COMPLETE!! +1000 PTS! LOADING NEXT LAB!          ", 0
M_7:        DB "MERCURY LOST BELOW 50%!! PRESS [R] TO RETRY LAB!            ", 0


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
DATA_PGT:
    INCBIN "build/wave6_assets/mc_pgt.bin"
DATA_PCT:
    INCBIN "build/wave6_assets/mc_pct.bin"
DATA_PGT2:
    INCBIN "build/wave6_assets/mc_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave6_assets/mc_pct2.bin"
DATA_SGT:
    INCBIN "build/wave6_assets/mc_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave6_assets/font4x8.bin"
