; PJ06 OUTRUN 8x8 — Curving 60fps Pseudo-3D Racing (MSX1 SCREEN 2 32KB Flat ROM)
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

RAM_HUD_PGT EQU $C000
RAM_ROAD    EQU $C800
RAM_SAT_BUF EQU $C900
RAM_RIVALS  EQU $C980
RAM_RCENT   EQU $C9C0
RAM_LX      EQU $C9D0
RAM_RX      EQU $C9E0
RAM_SKY_BUF EQU $CC00

VAR_BASE    EQU $CA00
V_FRAME     EQU $CA00
V_RNG       EQU $CA01
V_KEY_L     EQU $CA02
V_KEY_R     EQU $CA03
V_KEY_GAS   EQU $CA04
V_KEY_BRK   EQU $CA05

CAR_X       EQU $CA10
CAR_SPEED   EQU $CA11
Z_POS_LO    EQU $CA12
Z_POS_HI    EQU $CA13
CURVE       EQU $CA14
CURVE_TGT   EQU $CA15
SEG_TMR     EQU $CA16
SKY_PAN_LO  EQU $CA17
SKY_PAN_OLD EQU $CA18

G_SCORE     EQU $CA20
G_TIME      EQU $CA22
G_STAGE     EQU $CA23
G_PASS      EQU $CA24
HUD_DIRTY   EQU $CA25
HUD_TMR     EQU $CA26

SFX_TMR     EQU $CA28
SFX_TYPE    EQU $CA29
TW_ACTIVE   EQU $CA30
TW_IDX      EQU $CA31
TW_X        EQU $CA32
TW_TMR      EQU $CA33
LOG_BUF_0   EQU $CA40
LOG_BUF_1   EQU $CA74
LOG_BUF_2   EQU $CAA8

TMP_0       EQU $CB00
TMP_1       EQU $CB01
TMP_2       EQU $CB02
TMP_3       EQU $CB03
TMP_4       EQU $CB04
TMP_5       EQU $CB05
NUM_STR     EQU $CB10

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
    LD B, $01
    LD C, 7
    CALL VDP_WR_REG

    LD HL, DATA_PGT0
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT1
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT1
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, DATA_SKY_PNT
    LD DE, VRAM_PNT
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL OUT_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL OUT_RENDER_ROAD
    CALL OUT_UPDATE_SKY
    DI
    LD HL, VRAM_PNT + 256
    CALL VDP_SET_WR
    LD HL, RAM_ROAD
    LD C, VDP_DATA
    LD B, 0
    OTIR
    CALL OUT_BLIT_SAT
    EI

    CALL LOG_TICK
    LD HL, HUD_TMR
    INC (HL)
    LD A, (HL)
    AND 15
    JR NZ, .no_hud
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL OUT_UPDATE_CAR
    CALL OUT_UPDATE_RIVALS
    CALL OUT_BUILD_SAT
    CALL OUT_PSG_ENGINE
    JP MAIN_LOOP

OUT_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $47
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD A, 60
    LD (G_TIME), A
    LD A, 120
    LD (CAR_SPEED), A
    LD A, 6
    LD (CURVE), A
    LD (CURVE_TGT), A
    LD A, 90
    LD (SEG_TMR), A
    LD A, $FF
    LD (SKY_PAN_OLD), A

    LD HL, RIV_INIT_TBL
    LD DE, RAM_RIVALS
    LD BC, 32
    LDIR

    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    CALL HUD_UPDATE_NUMS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

RIV_INIT_TBL:
    DB 1, $EC, 20, 0, $0B, 120, 80, 1
    DB 1,  20, 40, 0, $07, 140, 96, 1
    DB 1, $94, 14, 1, $02,  40, 76, 0
    DB 1, 108, 48, 1, $02, 216,104, 0

ROAD_HW:    DB 2, 3, 4, 5, 6, 7, 8, 9, 10
CURVE_WT:   DB 12, 9, 6, 4, 2, 1, 0, 0, 0
DEPTH_LUT:  DB 7, 5, 4, 3, 2, 1, 1, 0

; Scrolling 64x8 Coconut Beach Scenic Panorama in Bank 0
OUT_UPDATE_SKY:
    LD A, (SKY_PAN_LO)
    RRCA
    RRCA
    AND 63
    LD B, A
    LD A, (SKY_PAN_OLD)
    CP B
    RET Z
    LD A, B
    LD (SKY_PAN_OLD), A
    LD (TMP_0), A
    LD IX, RAM_SKY_BUF
    LD HL, DATA_SKY_PANO
    LD B, 8
.sk_r:
    PUSH BC
    PUSH HL
    LD A, (TMP_0)
    LD C, 32
.sk_c:
    PUSH HL
    LD E, A
    LD D, 0
    ADD HL, DE
    LD E, (HL)
    LD (IX+0), E
    INC IX
    POP HL
    INC A
    AND 63
    DEC C
    JR NZ, .sk_c
    POP HL
    LD DE, 64
    ADD HL, DE
    POP BC
    DJNZ .sk_r
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_SKY_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    EI
    RET

OUT_RENDER_ROAD:
    ; Pass 1: Compute center, LX, RX for rows 0..8
    XOR A
.p1_lp:
    LD (TMP_0), A
    LD C, A
    LD B, 0
    LD HL, CURVE_WT
    ADD HL, BC
    LD B, (HL)
    LD A, (CURVE)
    CALL MUL_SIGNED_SCALE
    LD C, A
    LD A, (CAR_X)
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, 16
    SUB B
    ADD A, C
    CP 10
    JR NC, .p1_c1
    LD A, 10
.p1_c1:
    CP 22
    JR C, .p1_c2
    LD A, 22
.p1_c2:
    LD (TMP_1), A
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_RCENT
    ADD HL, DE
    LD A, (TMP_1)
    LD (HL), A
    LD HL, ROAD_HW
    ADD HL, DE
    LD B, (HL)
    LD A, (TMP_1)
    SUB B
    JR NC, .p1_lx
    XOR A
.p1_lx:
    CP 2
    JR NC, .p1_lx2
    LD A, 2
.p1_lx2:
    LD HL, RAM_LX
    ADD HL, DE
    LD (HL), A
    LD A, (TMP_1)
    ADD A, B
    CP 29
    JR C, .p1_rx
    LD A, 29
.p1_rx:
    LD HL, RAM_RX
    ADD HL, DE
    LD (HL), A
    LD A, (TMP_0)
    INC A
    CP 9
    JR C, .p1_lp

    ; Pass 2: Render 8 rows into RAM_ROAD with pixel-continuous diagonal edges!
    LD IX, RAM_ROAD
    XOR A
.p2_lp:
    LD (TMP_0), A
    LD E, A
    LD D, 0
    LD HL, DEPTH_LUT
    ADD HL, DE
    LD A, (Z_POS_HI)
    ADD A, (HL)
    AND 1
    LD A, 0
    JR Z, .p2_b0
    LD A, 16
.p2_b0:
    LD (TMP_2), A
    ; 1) Fill 32 cols with Tropical Grass (base + 0)
    PUSH IX
    POP HL
    LD (HL), A
    LD D, H
    LD E, L
    INC DE
    LD BC, 31
    LDIR
    ; Fetch lx0, lx1, rx0, rx1
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_LX
    ADD HL, DE
    LD A, (HL)
    LD (TMP_3), A
    INC HL
    LD A, (HL)
    LD (TMP_4), A
    LD HL, RAM_RX
    ADD HL, DE
    LD A, (HL)
    LD (TMP_5), A
    INC HL
    LD A, (HL)
    LD (TMP_1), A

    ; 2) Draw 2-tile Sandy Beach Shoulder outside left (lx1-2..lx1-1) & right (rx1..rx1+1)
    LD A, (TMP_2)
    INC A
    LD B, A
    LD A, (TMP_4)
    OR A
    JR Z, .sd_r
    DEC A
    LD E, A
    LD D, 0
    PUSH IX
    POP HL
    ADD HL, DE
    LD (HL), B
    OR A
    JR Z, .sd_r
    DEC HL
    LD (HL), B
.sd_r:
    LD A, (TMP_1)
    CP 32
    JR NC, .asph
    LD E, A
    LD D, 0
    PUSH IX
    POP HL
    ADD HL, DE
    LD (HL), B
    INC A
    CP 32
    JR NC, .asph
    INC HL
    LD (HL), B

    ; 3) Fill Dark Asphalt (base + 2) from lx0 to rx0 - 1
.asph:
    LD A, (TMP_5)
    LD B, A
    LD A, (TMP_3)
    LD E, A
    LD A, B
    SUB E
    JR Z, .edges
    JR C, .edges
    LD B, A
    LD D, 0
    PUSH IX
    POP HL
    ADD HL, DE
    LD A, (TMP_2)
    ADD A, 2
.af_lp:
    LD (HL), A
    INC HL
    DJNZ .af_lp
    ; Center dashed white line (base + 3) at RAM_RCENT[r]
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_RCENT
    ADD HL, DE
    LD E, (HL)
    PUSH IX
    POP HL
    ADD HL, DE
    LD A, (TMP_2)
    ADD A, 3
    LD (HL), A

    ; 4) Pixel-Continuous Left Edge Connector (dl = lx0 - lx1 in 0..2)
.edges:
    LD A, (TMP_3)
    LD E, A
    LD D, 0
    PUSH IX
    POP HL
    ADD HL, DE
    LD A, (TMP_4)
    LD B, A
    LD A, (TMP_3)
    SUB B
    JR Z, .le_0
    CP 1
    JR Z, .le_1
    DEC HL
    LD A, (TMP_2)
    ADD A, 7
    LD (HL), A
    DEC HL
    DEC A
    LD (HL), A
    JR .re_chk
.le_1:
    DEC HL
    LD A, (TMP_2)
    ADD A, 5
    LD (HL), A
    JR .re_chk
.le_0:
    LD A, (TMP_2)
    ADD A, 4
    LD (HL), A

    ; 5) Pixel-Continuous Right Edge Connector (dr = rx1 - rx0 in 0..2)
.re_chk:
    LD A, (TMP_5)
    LD E, A
    LD D, 0
    PUSH IX
    POP HL
    ADD HL, DE
    LD A, (TMP_5)
    LD B, A
    LD A, (TMP_1)
    SUB B
    JR Z, .re_0
    CP 1
    JR Z, .re_1
    LD A, (TMP_2)
    ADD A, 10
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    JR .p2_nxt
.re_1:
    LD A, (TMP_2)
    ADD A, 9
    LD (HL), A
    JR .p2_nxt
.re_0:
    DEC HL
    LD A, (TMP_2)
    ADD A, 8
    LD (HL), A

.p2_nxt:
    LD DE, 32
    ADD IX, DE
    LD A, (TMP_0)
    INC A
    CP 8
    JP C, .p2_lp
    RET

OUT_UPDATE_CAR:
    LD A, (V_KEY_GAS)
    OR A
    JR Z, .no_gas
    LD A, (CAR_SPEED)
    ADD A, 3
    CP 240
    JR C, .sp_s
    LD A, 240
    JR .sp_s
.no_gas:
    LD A, (V_KEY_BRK)
    OR A
    JR Z, .coast
    LD A, (CAR_SPEED)
    SUB 6
    JR NC, .sp_s
    XOR A
    JR .sp_s
.coast:
    LD A, (CAR_SPEED)
    OR A
    JR Z, .sp_s
    DEC A
.sp_s:
    LD (CAR_SPEED), A

    LD A, (CAR_X)
    BIT 7, A
    JR Z, .oxp
    NEG
.oxp:
    CP 48
    JR C, .steer
    LD A, (CAR_SPEED)
    CP 110
    JR C, .steer
    SUB 4
    LD (CAR_SPEED), A

.steer:
    LD A, (CAR_SPEED)
    CP 10
    JR C, .adv_z
    LD A, (V_KEY_L)
    OR A
    JR Z, .st_r
    LD A, (CAR_X)
    SUB 2
    BIT 7, A
    JR Z, .st_sv
    CP $BC
    JR NC, .st_sv
    LD A, $BC
    JR .st_sv
.st_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .centrif
    LD A, (CAR_X)
    ADD A, 2
    BIT 7, A
    JR NZ, .st_sv
    CP 68
    JR C, .st_sv
    LD A, 68
.st_sv:
    LD (CAR_X), A

.centrif:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .adv_z
    LD A, (CURVE)
    OR A
    JR Z, .adv_z
    BIT 7, A
    JR Z, .cf_r
    LD HL, CAR_X
    INC (HL)
    JR .adv_z
.cf_r:
    LD HL, CAR_X
    DEC (HL)

.adv_z:
    LD A, (CAR_SPEED)
    SRL A
    LD E, A
    LD D, 0
    LD HL, (Z_POS_LO)
    ADD HL, DE
    LD (Z_POS_LO), HL
    ; Scroll Coconut Beach Horizon Panorama with Curve!
    LD A, (CAR_SPEED)
    CP 24
    JR C, .no_sky
    LD A, (V_FRAME)
    AND 3
    JR NZ, .no_sky
    LD A, (CURVE)
    OR A
    JR Z, .no_sky
    BIT 7, A
    JR Z, .sk_r
    LD HL, SKY_PAN_LO
    DEC (HL)
    JR .no_sky
.sk_r:
    LD HL, SKY_PAN_LO
    INC (HL)
.no_sky:

    LD A, (V_FRAME)
    AND 3
    JR NZ, .chk_seg
    LD A, (CURVE)
    LD B, A
    LD A, (CURVE_TGT)
    CP B
    JR Z, .chk_seg
    SUB B
    BIT 7, A
    JR Z, .ci
    DEC B
    JR .cs
.ci: INC B
.cs: LD A, B
    LD (CURVE), A

.chk_seg:
    LD HL, SEG_TMR
    DEC (HL)
    RET NZ
    LD (HL), 110
    CALL NEXT_RNG
    AND 3
    LD A, 0
    JR Z, .st_c
    DEC A
    JR Z, .st_c
    CALL NEXT_RNG
    BIT 0, A
    LD A, 8
    JR Z, .st_c
    LD A, $F8
.st_c:
    LD (CURVE_TGT), A
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    RET

OUT_UPDATE_RIVALS:
    LD IX, RAM_RIVALS
    LD B, 4
.ur_lp:
    PUSH BC
    LD A, (IX+3)
    OR A
    JR NZ, .ur_palm
    LD A, (V_FRAME)
    AND 1
    LD A, 0
    JR NZ, .dz_o
    LD A, (CAR_SPEED)
    RRCA
    RRCA
    RRCA
    RRCA
    RRCA
    AND 7
    SUB 2
    JR NC, .dz_o
    XOR A
    JR .dz_o
.ur_palm:
    LD A, (CAR_SPEED)
    RRCA
    RRCA
    RRCA
    RRCA
    RRCA
    AND 7
.dz_o:
    ADD A, (IX+2)
    CP 64
    JR C, .z_ok
    LD A, (IX+3)
    OR A
    JR NZ, .rs_p
    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_PASS
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, (G_PASS)
    AND 3
    JR NZ, .rs_p
    LD HL, MSG_PASS
    CALL LOG_PUSH
.rs_p:
    LD A, 4
.z_ok:
    LD (IX+2), A

    RRCA
    RRCA
    RRCA
    AND 7
    LD E, A
    LD D, 0
    LD HL, RAM_RCENT
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD A, (IX+2)
    RRCA
    RRCA
    AND $0F
    LD B, A
    LD A, (IX+1)
    PUSH BC
    CALL MUL_SIGNED_SCALE
    POP BC
    ADD A, C
    LD (IX+5), A
    LD A, (IX+2)
    ADD A, 58
    LD (IX+6), A

    LD A, (IX+3)
    OR A
    JR NZ, .ur_n
    LD A, (IX+2)
    CP 52
    JR C, .ur_n
    LD A, (IX+5)
    SUB 124
    JR NC, .rdx
    NEG
.rdx:
    CP 14
    JR NC, .ur_n
    LD A, 70
    LD (CAR_SPEED), A
    LD (IX+2), 4
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_BUMP
    CALL LOG_PUSH

.ur_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ur_lp
    RET

OUT_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, 108
    LD (HL), A
    INC HL
    LD A, 120
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), $08
    INC HL
    LD A, 108
    LD (HL), A
    INC HL
    LD A, 128
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), $08
    INC HL

    LD IX, RAM_RIVALS
    LD B, 4
.sr_lp:
    LD A, (IX+6)
    CP 122
    JR NC, .sr_n
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+5)
    LD (HL), A
    INC HL
    LD A, (IX+2)
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    LD C, A
    LD A, (IX+3)
    OR A
    LD A, 2
    JR Z, .sr_p
    LD A, 6
.sr_p:
    ADD A, C
    LD (HL), A
    INC HL
    LD A, (IX+4)
    LD (HL), A
    INC HL
.sr_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sr_lp

    LD (HL), $D0
    RET

OUT_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SPEED
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_KMH
    LD B, 64
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SCORE
    LD B, 136
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_PASS
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_COURSE
    LD B, 136
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    ; Clear only the 3 small numeric tile spans in RAM_HUD_PGT (72B total)
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 168
    LD DE, RAM_HUD_PGT + 256 + 169
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 56
    LD DE, RAM_HUD_PGT + 512 + 57
    LD BC, 15
    LD (HL), 0
    LDIR
    ; Plot only the 3 numeric fields
    LD A, (CAR_SPEED)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 44
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 172
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 187
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_PASS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 56
    LD C, 18
    CALL HUD_DRAW_STR
    ; Upload only those 72 bytes to VRAM via 3 short OTIRs
    DI
    LD HL, VRAM_PGT2 + 256 + 40
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 40
    LD C, VDP_DATA
    LD B, 24
    OTIR
    LD HL, VRAM_PGT2 + 256 + 168
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 168
    LD C, VDP_DATA
    LD B, 32
    OTIR
    LD HL, VRAM_PGT2 + 512 + 56
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 512 + 56
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_GAS), A
    LD (V_KEY_BRK), A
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
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_GAS), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_BRK), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_GAS), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_GAS), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_BRK), A
.nx:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_GAS), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_BRK), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_GAS), A
    RET

OUT_PSG_ENGINE:
    LD A, (CAR_SPEED)
    CP 10
    JR C, .e_off
    NEG
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 6
    CALL PSG_OUT
    JR .e_sfx
.e_off:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.e_sfx:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 3
    JR Z, .s3
    LD A, 4
    LD E, $A0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s6:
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

; Signed 8-bit A * unsigned 4-bit B (0..15) >> 4 -> signed 8-bit A
MUL_SIGNED_SCALE:
    LD C, 0
    BIT 7, A
    JR Z, .ms_p
    NEG
    LD C, 1
.ms_p:
    LD D, 0
    LD E, A
    LD HL, 0
    LD A, B
    OR A
    JR Z, .ms_z
.ms_lp:
    ADD HL, DE
    DEC A
    JR NZ, .ms_lp
.ms_z:
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    BIT 0, C
    RET Z
    NEG
    RET

HUD_INIT_STATIC:
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR
    DI
    LD A, $E1
    LD HL, VRAM_PCT2
    LD BC, 2048
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 6*256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $FF
    LD C, 0
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 33
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 56
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 63
    CALL HUD_DRAW_HLINE
    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 196
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_KEY_GUIDE
    LD B, 8
    LD C, 57
    CALL HUD_DRAW_STR
    LD HL, RAM_HUD_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HLINE:
    PUSH AF
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD B, 32
.hlp:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    DJNZ .hlp
    RET

HUD_CLEAR_STRIP:
.csr:
    PUSH BC
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT + 8
    ADD HL, DE
    LD B, 30
.csc:
    LD (HL), 0
    LD DE, 8
    ADD HL, DE
    DJNZ .csc
    POP BC
    INC C
    DJNZ .csr
    RET

HUD_UPLOAD_ROWS:
    PUSH BC
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    EX DE, HL
    DI
    CALL VDP_SET_WR
    EX DE, HL
    POP AF
    LD C, VDP_DATA
.ur:
    LD B, 0
    OTIR
    DEC A
    JR NZ, .ur
    EI
    RET

HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL PLOT_SLIM_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

PLOT_SLIM_CHAR:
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
    CP 248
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
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD A, B
    AND $F8
    ADD A, L
    LD L, A
    JR NC, .pn
    INC H
.pn:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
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

LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 8
    LD C, 49
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 8
    LD (TW_X), A
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 52
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 52
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 51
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
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    AND $F8
    CP 248
    JR C, .u16
    LD A, 240
.u16:
    LD D, A
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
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

FMT_DEC3:
    LD B, '0'
.f3h: CP 100
    JR C, .f3t
    SUB 100
    INC B
    JR .f3h
.f3t:
    LD C, '0'
.f3t2: CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t2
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
    LD (SFX_TYPE), A
    CP 6
    JR Z, .stw
    LD A, 7
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET


STR_TITLE:     DB "OUTRUN 8X8", 0
STR_BADGE:     DB "[3D/60]", 0
STR_SPEED:     DB "SPEED", 0
STR_KMH:       DB "KM/H", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_PASS:      DB "OVERTAKE", 0
STR_COURSE:    DB "COCONUT BEACH", 0
STR_KEY_GUIDE: DB "[L/R]STEER  [Z/SP/UP]GAS  [X/DN]BRAKE", 0

MSG_B1:        DB "> OUTRUN 8X8 (60FPS CURVING 3D ROAD)!", 0
MSG_B2:        DB "> COUNTER-STEER INTO SWEEPING CURVES!", 0
MSG_B3:        DB "> OVERTAKE RIVALS FOR +200 BONUS!", 0
MSG_PASS:      DB "> CLEAN OVERTAKE! +200 BONUS!", 0
MSG_BUMP:      DB "> BUMPED RIVAL! WATCH YOUR SPEED!", 0

DATA_SKY_PNT:
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,1,1,1,1,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    DB 5,5,5,5,4,4,4,5,5,5,5,5,5,4,4,5,5,5,5,5,5,5,5,5,4,4,4,5,5,5,5,5

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/p3d_assets/outrun_sgt.bin"
    ORG $6400
DATA_PGT0:
    INCBIN "build/p3d_assets/outrun_pgt0.bin"
    ORG $6600
DATA_PCT0:
    INCBIN "build/p3d_assets/outrun_pct0.bin"
    ORG $6800
DATA_PGT1:
    INCBIN "build/p3d_assets/outrun_pgt1.bin"
    ORG $6A00
DATA_PCT1:
    INCBIN "build/p3d_assets/outrun_pct1.bin"
    ORG $6C00
DATA_SKY_PANO:
    INCBIN "build/p3d_assets/outrun_sky_pano.bin"
