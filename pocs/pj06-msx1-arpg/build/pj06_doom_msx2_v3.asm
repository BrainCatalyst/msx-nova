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

; --- MSX2 V9938 Palette Port ---
VDP_PAL     EQU $9A

; ============================================================================
; RAM MEMORY MAP ($C200..$D2FF) — MSX2 SCREEN 4 V3 DEPTH EDITION!
; ============================================================================
RAM_PNT         EQU $C200   ; $C200..$C3BF = Rows 1..14 (448B), $C3C0..$C3DF = Row 15 Bezel (32B)
RAM_BEZEL       EQU $C3C0
RAM_SAT         EQU $C400   ; $C400..$C47F (128B -> VRAM $1E00)
RAM_SCT         EQU $C500   ; $C500..$C6FF (512B -> VRAM $1C00)
WEAP_SCT_RAM    EQU $C700   ; $C700..$C77F (128B active 32x32 weapon SCT!)

RAM_MAP         EQU $C800   ; $C800..$C8FF (page-aligned 16x16 E1M1 grid)
PG_MAP          EQU $C8
ZBUF            EQU $C900   ; $C900..$C91F (32B perpendicular Z-buffer)
TXT_PGT_BUF     EQU $CA00   ; $CA00..$CAEF (240B Bank 2 4x8 text buffer)
THING_TBL       EQU $CE00   ; $CE00..$CE77 (10 things x 12B)

; Engine State Variables ($D100..$D2FF)
V_FRAME         EQU $D100
G_MODE          EQU $D101
MAP_MODE        EQU $D102
PL_SEC          EQU $D103
PL_X            EQU $D104   ; u16 (8.8)
PL_Y            EQU $D106   ; u16 (8.8)
PL_ANG          EQU $D108   ; u8
CUR_SIN         EQU $D10A
CUR_COS         EQU $D10B

PL_HP           EQU $D10C
PL_AMMO         EQU $D10E
PL_WEAP         EQU $D10F
PL_KEYS         EQU $D110
PL_KILLS        EQU $D111
PL_ITEMS        EQU $D112
WALK_BOB        EQU $D113
FLASH_TMR       EQU $D114
RECOIL_TMR      EQU $D115
PAIN_TMR        EQU $D116
GRIN_TMR        EQU $D117
PICK_TMR        EQU $D118
FACE_ID         EQU $D119
FACE_OLD        EQU $D11A

DOOR_STATE      EQU $D11C
FLICKER_ON      EQU $D11D
MSG_ID          EQU $D11E
BACK_PAGE       EQU $D11F
HUD_DIRTY       EQU $D120
AIM_LOCK        EQU $D122
MUS_STEP        EQU $D123
SFX_TMR         EQU $D124
SFX_TYPE        EQU $D125
WALK_PHASE      EQU $D126   ; 0..3 optic-flow perspective ceiling/floor scroll phase!

K_L             EQU $D130
K_R             EQU $D131
K_U             EQU $D132
K_D             EQU $D133
K_SL            EQU $D134
K_SR            EQU $D135
K_FIRE          EQU $D136
K_USE           EQU $D137
K_WEAP          EQU $D138
K_MAP           EQU $D139
K_RST           EQU $D13A
OLD_USE         EQU $D13B
OLD_WEAP        EQU $D13C
OLD_MAP         EQU $D13D
OLD_RST         EQU $D13E

; 32-Column 8-Bit DDA + 4-Stage Depth Light + Corner Edge Scratch
COL_X           EQU $D150
RAY_DX          EQU $D151
RAY_DY          EQU $D152
STEP_X          EQU $D153
STEP_Y          EQU $D154
DD_X            EQU $D156
DD_Y            EQU $D157
SIDE_X          EQU $D158
SIDE_Y          EQU $D159
HIT_DIST        EQU $D15A
HIT_CELL        EQU $D160
HIT_SIDE        EQU $D161
D_PERP          EQU $D163
HALF_H          EQU $D164
FULL_R          EQU $D165
HAS_HALF        EQU $D166
MAT_U           EQU $D167   ; 0..21 (11 materials x 2 phases!)
START_POS       EQU $D168
START_FLR       EQU $D169
SKY_COL         EQU $D16A
MOON_COL        EQU $D16B
PREV_DPERP      EQU $D16C   ; previous column depth (for corner silhouette detection!)
PREV_SIDE       EQU $D16D   ; previous column side
DEPTH_STEP      EQU $D16E   ; 0=Close, 1=Mid, 2=Far Dim, 3=Void Fog

; Sprite Mode 2 + 32x32 Close LOD + Fog Scratch
SPR_CNT         EQU $D180
SPR_PASS        EQU $D181   ; 0=Close (z<30 -> 32x32!), 1=Mid/Far (z>=30 -> 16x16 / Dimmed!)
SPR_SX          EQU $D182
SPR_SY          EQU $D183
SPR_Z           EQU $D184
SPR_PAT         EQU $D185
SPR_DIM         EQU $D186   ; 0=Full Bright, 1=Far Distance Fog Dimmed!
WEAP_DMG        EQU $D189
MOVE_DX         EQU $D18A
MOVE_DY         EQU $D18B
AIM_CONE        EQU $D18C
TXT_TILE        EQU $D190
TXT_CNT         EQU $D191
TXT_COL         EQU $D192
TMP_0           EQU $D1B4
TMP_1           EQU $D1B5
TMP_2           EQU $D1B6
TMP_3           EQU $D1B7
NEW_X           EQU $D1B8
NEW_Y           EQU $D1BA
LINE_STR        EQU $D200

; Page-Aligned Fast Math LUTs ($8000..$89FF)
PG_SIN          EQU $80
PG_COS          EQU $81
PG_DD8          EQU $82
PG_SQ_LO        EQU $84
PG_SQ_HI        EQU $86
PG_HALFH        EQU $88
PG_SPR_RECIP    EQU $89

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI
    LD A, 4
    CALL CHGMOD
    DI
    LD B, $04               ; R#0 = Graphic 3 (SCREEN 4!)
    LD C, 0
    CALL VDP_WR_REG
    LD B, $62               ; R#1 = Display ON, VBLANK INT ON, 16x16 Sprites
    LD C, 1
    CALL VDP_WR_REG
    LD B, $06               ; R#2 = PNT Page 0 ($1800)
    LD C, 2
    CALL VDP_WR_REG
    LD B, $FF               ; R#3 = CT at $2000..$37FF
    LD C, 3
    CALL VDP_WR_REG
    LD B, $03               ; R#4 = PGT at $0000..$17FF
    LD C, 4
    CALL VDP_WR_REG
    LD B, $3F               ; R#5 = BIOS Sprite Mode 2 SAT=$1E00, SCT=$1C00
    LD C, 5
    CALL VDP_WR_REG
    LD B, $07               ; R#6 = SPG at $3800..$3FFF
    LD C, 6
    CALL VDP_WR_REG
    LD B, $00               ; R#7 = Black backdrop
    LD C, 7
    CALL VDP_WR_REG
    LD B, $08               ; R#8 = Sprites ON, Color 0 transparent, 64K/128K VRAM
    LD C, 8
    CALL VDP_WR_REG
    LD B, $00               ; R#9 = 192 lines, NTSC 60Hz
    LD C, 9
    CALL VDP_WR_REG
    LD B, $00
    LD C, 10
    CALL VDP_WR_REG
    LD B, $00
    LD C, 11
    CALL VDP_WR_REG
    LD B, $00
    LD C, 14
    CALL VDP_WR_REG
    LD B, $00
    LD C, 15
    CALL VDP_WR_REG

    ; Upload Custom 16-Color 9-Bit RGB DOOM Palette!
    LD B, 0
    LD C, 16
    CALL VDP_WR_REG
    LD HL, DATA_PAL32
    LD C, VDP_PAL
    LD B, 32
    OTIR

    ; Bank 0 PGT ($0000) & CT ($2000): 175 tiles = 1400B each!
    LD DE, $0000
    LD HL, DATA_B0_PGT
    LD BC, 1400
    CALL VRAM_COPY_FAST
    LD DE, $2000
    LD HL, DATA_B0_CT
    LD BC, 1400
    CALL VRAM_COPY_FAST

    ; Bank 1 PGT ($0800) & CT ($2800): 187 tiles = 1496B each!
    LD DE, $0800
    LD HL, DATA_B1_PGT
    LD BC, 1496
    CALL VRAM_COPY_FAST
    LD DE, $2800
    LD HL, DATA_B1_CT
    LD BC, 1496
    CALL VRAM_COPY_FAST

    ; Bank 2 Frame PGT ($1000) & CT ($3000): 16 tiles = 128B each!
    LD DE, $1000
    LD HL, DATA_B2_FPGT
    LD BC, 128
    CALL VRAM_COPY_FAST
    LD DE, $3000
    LD HL, DATA_B2_FCT
    LD BC, 128
    CALL VRAM_COPY_FAST

    ; Sprite Mode 2 SPG ($3800): 59 x 16x16 patterns (incl. 32x32 Close LOD!) = 1888B!
    LD DE, $3800
    LD HL, DATA_SPG
    LD BC, 1888
    CALL VRAM_COPY_FAST

    ; Initialize Static Header + STBAR on BOTH PNT Page 0 ($1800) & Page 1 ($4000)!
    LD B, 0
    LD C, 14
    CALL VDP_WR_REG
    LD DE, $1800
    CALL INIT_PNT_STATIC_DE
    LD B, 1
    LD C, 14
    CALL VDP_WR_REG
    LD DE, $0000
    CALL INIT_PNT_STATIC_DE
    LD B, 0
    LD C, 14
    CALL VDP_WR_REG

    ; Static Controls Legend -> Bank 2 tiles 158..187
    LD A, 158
    LD (TXT_TILE), A
    LD A, 30
    LD (TXT_CNT), A
    LD A, $F1
    LD (TXT_COL), A
    LD HL, STR_CTRL
    CALL RENDER_STR4_B2

    XOR A
    CALL UPLOAD_DOOMGUY_A
    EI

    CALL PSG_INIT
    CALL INIT_LEVEL

; ============================================================================
; MAIN LOOP — MSX2 SCREEN 4 V3 (DEPTH LIGHT + OPTIC FLOW + 32x32 LOD!)
; ============================================================================
MAIN_LOOP:
    LD HL, V_FRAME
    INC (HL)

    CALL READ_INPUTS
    CALL GAME_UPDATE
    CALL AUDIO_UPDATE

    LD A, (MAP_MODE)
    OR A
    JR NZ, .do_map
    CALL RENDER_DDA_SC4
    CALL RENDER_SPRITES_SC4
    JR .do_blit
.do_map:
    CALL RENDER_MINIMAP_SC4
    LD A, $D8
    LD (RAM_SAT), A
    XOR A
    LD (SPR_CNT), A

.do_blit:
    CALL UPDATE_BEZEL_BUF
    CALL BLIT_BACK_PNT_SC4
    CALL UPDATE_STBAR_HUD_B2

    HALT
    DI
    CALL FLIP_PNT_AND_SPRITES_VBLANK
    EI
    JP MAIN_LOOP

; ============================================================================
; V9938 SCREEN 4 VRAM HELPERS, DYNAMIC WEAPON SWAP & VBLANK LOCKSTEP
; ============================================================================
VDP_SET_WR_DE:
    LD A, E
    OUT (VDP_CTRL), A
    LD A, D
    AND $3F
    OR $40
    OUT (VDP_CTRL), A
    RET

VRAM_COPY_FAST:
    CALL VDP_SET_WR_DE
    LD A, B
    OR A
    JR Z, .vc_rem
.vc_pg:
    PUSH BC
    LD C, VDP_DATA
    LD B, 0
    OTIR
    POP BC
    DEC B
    JR NZ, .vc_pg
.vc_rem:
    LD A, C
    OR A
    RET Z
    LD B, C
    LD C, VDP_DATA
    OTIR
    RET

; Swap Active 32x32 Weapon A (0=Pistol, 1=Shotgun, 2=Chaingun) into SPG slots 3..10 ($3860) & WEAP_SCT_RAM!
UPLOAD_WEAPON_A:
    ; 1) Copy 256B SPG -> VRAM $3860!
    LD H, A
    LD L, 0                 ; HL = A * 256!
    PUSH HL
    LD DE, DATA_WEAP3_SPG
    ADD HL, DE
    DI
    LD DE, $3860            ; SPG slot 3 ($3800 + 3*32)!
    CALL VDP_SET_WR_DE
    LD C, VDP_DATA
    LD B, 0                 ; 256 bytes!
    OTIR
    EI
    ; 2) Copy 128B SCT -> WEAP_SCT_RAM!
    POP HL
    SRL H
    RR L                    ; HL = A * 128!
    LD DE, DATA_WEAP3_SCT
    ADD HL, DE
    LD DE, WEAP_SCT_RAM
    LD BC, 128
    LDIR
    RET

INIT_PNT_STATIC_DE:
    CALL VDP_SET_WR_DE
    XOR A
    LD B, 32
.ip_r0:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_r0
    LD HL, 448
.ip_vp:
    LD A, 43                ; Pure black horizon void
    OUT (VDP_DATA), A
    DEC HL
    LD A, H
    OR L
    JR NZ, .ip_vp
    XOR A
    LD B, 32
.ip_r15:
    OUT (VDP_DATA), A
    DJNZ .ip_r15
    LD A, 2
    LD B, 32
.ip_r16:
    OUT (VDP_DATA), A
    DJNZ .ip_r16
    LD D, 0
.ip_hud:
    LD A, 3
    OUT (VDP_DATA), A
    LD A, D
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD B, 12
.ip_lh:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_lh
    LD A, 5
    OUT (VDP_DATA), A
    LD A, E
    ADD A, 16
    LD B, 4
.ip_dg:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_dg
    LD A, 5
    OUT (VDP_DATA), A
    LD A, E
    ADD A, E
    ADD A, E
    ADD A, 80
    LD B, 12
.ip_rh:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_rh
    LD A, 4
    OUT (VDP_DATA), A
    INC D
    LD A, D
    CP 4
    JR NZ, .ip_hud
    LD A, 6
    LD B, 32
.ip_r21:
    OUT (VDP_DATA), A
    DJNZ .ip_r21
    LD A, 3
    OUT (VDP_DATA), A
    LD A, 128
    LD B, 30
.ip_r22:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_r22
    LD A, 4
    OUT (VDP_DATA), A
    LD A, 3
    OUT (VDP_DATA), A
    LD A, 158
    LD B, 30
.ip_r23:
    OUT (VDP_DATA), A
    INC A
    DJNZ .ip_r23
    LD A, 4
    OUT (VDP_DATA), A
    RET

UPDATE_BEZEL_BUF:
    LD A, (PAIN_TMR)
    OR A
    JR Z, .ub_pk
    LD A, 1
    JR .ub_fl
.ub_pk:
    LD A, (PICK_TMR)
    OR A
    JR Z, .ub_nm
    LD A, 2
    JR .ub_fl
.ub_nm:
    XOR A
.ub_fl:
    LD HL, RAM_BEZEL
    LD DE, RAM_BEZEL + 1
    LD BC, 31
    LD (HL), A
    LDIR
    RET

BLIT_BACK_PNT_SC4:
    DI
    LD A, (BACK_PAGE)
    OR A
    JR NZ, .bp_p1
    LD B, 0
    LD C, 14
    CALL VDP_WR_REG
    LD DE, $1820
    JR .bp_go
.bp_p1:
    LD B, 1
    LD C, 14
    CALL VDP_WR_REG
    LD DE, $0020
.bp_go:
    CALL VDP_SET_WR_DE
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    LD B, 224
    OTIR
    LD B, 0
    LD C, 14
    CALL VDP_WR_REG
    EI
    RET

FLIP_PNT_AND_SPRITES_VBLANK:
    LD A, (BACK_PAGE)
    OR A
    LD B, $06
    JR Z, .fp_wr
    LD B, $10
.fp_wr:
    LD C, 2
    CALL VDP_WR_REG
    LD A, (BACK_PAGE)
    XOR 1
    LD (BACK_PAGE), A

    LD A, (SPR_CNT)
    OR A
    JR Z, .bs_sat
    LD DE, $1C00
    CALL VDP_SET_WR_DE
    LD HL, RAM_SCT
    LD A, (SPR_CNT)
    LD D, A
    LD C, VDP_DATA
.bs_sct:
    LD B, 16
    OTIR
    DEC D
    JR NZ, .bs_sct

.bs_sat:
    LD DE, $1E00
    CALL VDP_SET_WR_DE
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 128
    OTIR
    RET

UPLOAD_DOOMGUY_A:
    LD L, 0
    LD H, A
    SRL H
    RR L
    PUSH HL
    LD DE, DATA_DG5_PGT
    ADD HL, DE
    DI
    LD DE, $1080
    CALL VDP_SET_WR_DE
    LD C, VDP_DATA
    LD B, 128
    OTIR
    POP HL
    LD DE, DATA_DG5_CT
    ADD HL, DE
    LD DE, $3080
    CALL VDP_SET_WR_DE
    LD C, VDP_DATA
    LD B, 128
    OTIR
    EI
    RET

RENDER_STR4_B2:
    PUSH IX
    PUSH HL
    POP IX
    LD DE, TXT_PGT_BUF
    LD A, (TXT_CNT)
    LD B, A
.rs_tl:
    PUSH BC
    LD A, (IX+0)
    INC IX
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, (IX+0)
    INC IX
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    POP BC

    LD A, 8
    LD (TMP_0), A
.rs_r8:
    LD A, (HL)
    SRL A
    SRL A
    SRL A
    SRL A
    LD (TMP_1), A
    LD A, (BC)
    AND $F0
    PUSH HL
    LD HL, TMP_1
    OR (HL)
    POP HL
    LD (DE), A
    INC DE
    INC BC
    INC HL
    LD A, (TMP_0)
    DEC A
    LD (TMP_0), A
    JR NZ, .rs_r8

    POP BC
    DJNZ .rs_tl

    LD A, (TXT_TILE)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, $1000
    ADD HL, DE
    EX DE, HL
    LD A, (TXT_CNT)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_0), A

    DI
    PUSH DE
    CALL VDP_SET_WR_DE
    LD HL, TXT_PGT_BUF
    LD A, (TMP_0)
    LD B, A
    LD C, VDP_DATA
    OTIR
    POP HL
    LD DE, $2000
    ADD HL, DE
    EX DE, HL
    CALL VDP_SET_WR_DE
    LD A, (TMP_0)
    LD B, A
    LD A, (TXT_COL)
.rs_ct:
    OUT (VDP_DATA), A
    DJNZ .rs_ct
    EI
    POP IX
    RET

; ============================================================================
; INIT LEVEL — E1M1: HANGAR 86 MSX2 SCREEN 4 V3 (DEPTH EDITION!)
; ============================================================================
INIT_LEVEL:
    LD HL, DATA_MAP256
    LD DE, RAM_MAP
    LD BC, 256
    LDIR

    LD HL, INIT_THINGS
    LD DE, THING_TBL
    LD BC, 120
    LDIR

    XOR A
    LD (G_MODE), A
    LD (MAP_MODE), A
    LD (PL_SEC), A
    LD (PL_KEYS), A
    LD (PL_KILLS), A
    LD (PL_ITEMS), A
    LD (WALK_BOB), A
    LD (FLASH_TMR), A
    LD (RECOIL_TMR), A
    LD (PAIN_TMR), A
    LD (GRIN_TMR), A
    LD (PICK_TMR), A
    LD (FACE_ID), A
    LD (FACE_OLD), A
    LD (DOOR_STATE), A
    LD (FLICKER_ON), A
    LD (MSG_ID), A
    LD (MUS_STEP), A
    LD (SFX_TMR), A
    LD (AIM_LOCK), A
    LD (SPR_CNT), A
    LD (WALK_PHASE), A
    LD A, 1
    LD (BACK_PAGE), A

    LD HL, $0780
    LD (PL_X), HL
    LD HL, $0200
    LD (PL_Y), HL
    LD A, 240
    LD (PL_ANG), A
    LD A, 100
    LD (PL_HP), A
    LD A, 36
    LD (PL_AMMO), A
    LD A, 1                 ; Start with Pump Shotgun!
    LD (PL_WEAP), A
    CALL UPLOAD_WEAPON_A

    LD A, $07
    LD (HUD_DIRTY), A
    RET

MARK_HUD:
    LD HL, HUD_DIRTY
    OR (HL)
    LD (HL), A
    RET

; ============================================================================
; GAME UPDATE — SMOOTH CONTROLS, 4-CORNER COLLISION, KEYCARD DOOR & IMP AI!
; ============================================================================
GAME_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .gu_m
    JP INIT_LEVEL

.gu_m:
    LD A, (K_MAP)
    LD HL, OLD_MAP
    CALL EDGE_KEY
    OR A
    JR Z, .gu_chk
    LD A, (MAP_MODE)
    XOR 1
    LD (MAP_MODE), A
    LD A, 1
    CALL PLAY_SFX

.gu_chk:
    LD A, (G_MODE)
    OR A
    RET NZ

    LD A, (FLASH_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (FLASH_TMR), A
.t1:
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (RECOIL_TMR), A
.t2:
    LD A, (PAIN_TMR)
    OR A
    JR Z, .t3
    DEC A
    LD (PAIN_TMR), A
.t3:
    LD A, (GRIN_TMR)
    OR A
    JR Z, .t4
    DEC A
    LD (GRIN_TMR), A
.t4:
    LD A, (PICK_TMR)
    OR A
    JR Z, .t5
    DEC A
    LD (PICK_TMR), A
.t5:
    LD A, (V_FRAME)
    AND 31
    CP 4
    JR Z, .fl_on
    CP 5
    JR Z, .fl_on
    CP 14
    JR Z, .fl_on
    CP 23
    JR Z, .fl_on
    XOR A
    JR .fl_st
.fl_on:
    LD A, 1
.fl_st:
    LD (FLICKER_ON), A

    LD A, (K_L)
    OR A
    JR Z, .tr_r
    LD A, (PL_ANG)
    SUB 5
    LD (PL_ANG), A
    JR .mv_go
.tr_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_go
    LD A, (PL_ANG)
    ADD A, 5
    LD (PL_ANG), A

.mv_go:
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    LD BC, 0
    LD A, (K_U)
    OR A
    JR Z, .mv_bk
    LD A, (CUR_SIN)
    SRA A
    SRA A
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    LD C, A
    JR .mv_st
.mv_bk:
    LD A, (K_D)
    OR A
    JR Z, .mv_st
    LD A, (CUR_SIN)
    SRA A
    SRA A
    NEG
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    NEG
    LD C, A

.mv_st:
    LD A, (K_SL)
    OR A
    JR Z, .mv_sr
    LD A, (CUR_COS)
    SRA A
    SRA A
    NEG
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    ADD A, C
    LD C, A
    JR .mv_ap
.mv_sr:
    LD A, (K_SR)
    OR A
    JR Z, .mv_ap
    LD A, (CUR_COS)
    SRA A
    SRA A
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    NEG
    ADD A, C
    LD C, A

.mv_ap:
    LD A, B
    OR C
    JR Z, .act_keys
    LD HL, WALK_BOB
    INC (HL)
    CALL MOVE_WITH_SLIDE_BC
    CALL UPDATE_SECTOR_ID

.act_keys:
    LD A, (K_WEAP)
    LD HL, OLD_WEAP
    CALL EDGE_KEY
    OR A
    JR Z, .ak_use
    LD A, (PL_WEAP)
    INC A
    CP 3
    JR C, .wp_s
    XOR A
.wp_s:
    LD (PL_WEAP), A
    CALL UPLOAD_WEAPON_A    ; Instant 256B OTIR swap into SPG slot 3..10!
    LD A, 1
    CALL MARK_HUD
    LD A, 1
    CALL PLAY_SFX

.ak_use:
    LD A, (K_USE)
    LD HL, OLD_USE
    CALL EDGE_KEY
    OR A
    JR Z, .ak_fire
    CALL TRY_USE_ACTION

.ak_fire:
    LD A, (K_FIRE)
    OR A
    JR Z, .upd_th
    LD A, (RECOIL_TMR)
    OR A
    JR NZ, .upd_th
    LD A, (PL_AMMO)
    OR A
    JR Z, .upd_th
    CALL FIRE_WEAPON

.upd_th:
    CALL UPDATE_THINGS_AI
    CALL UPDATE_DOOMGUY_FACE
    RET

UPDATE_SECTOR_ID:
    LD A, (PL_Y + 1)
    CP 5
    JR C, .us_0
    CP 8
    JR C, .us_1
    LD A, (PL_X + 1)
    CP 5
    JR C, .us_3
    CP 11
    JR Z, .us_4
    JR NC, .us_5
    LD A, 2
    JR .us_wr
.us_0:
    XOR A
    JR .us_wr
.us_1:
    LD A, 1
    JR .us_wr
.us_3:
    LD A, 3
    JR .us_wr
.us_4:
    LD A, 4
    JR .us_wr
.us_5:
    LD A, 5
.us_wr:
    LD HL, PL_SEC
    CP (HL)
    RET Z
    LD (HL), A
    LD A, 2
    JP MARK_HUD

; ============================================================================
; AIRTIGHT 4-CORNER GRID COLLISION (R = 0.25 CELL) + X/Y WALL SLIDING!
; ============================================================================
MOVE_WITH_SLIDE_BC:
    LD A, B
    LD (MOVE_DX), A
    LD A, C
    LD (MOVE_DY), A
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z
    LD A, (MOVE_DX)
    OR A
    JR Z, .sl_y
    LD B, A
    LD C, 0
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z
.sl_y:
    LD A, (MOVE_DY)
    OR A
    RET Z
    LD B, 0
    LD C, A
    JP TRY_MOVE_PLAYER_BC

TRY_MOVE_PLAYER_BC:
    LD A, B
    CALL SIGN_EXT_DE
    LD HL, (PL_X)
    ADD HL, DE
    LD (NEW_X), HL
    LD A, C
    CALL SIGN_EXT_DE
    LD HL, (PL_Y)
    ADD HL, DE
    LD (NEW_Y), HL

    LD HL, (NEW_X)
    LD DE, 64
    ADD HL, DE
    LD B, H
    LD HL, (NEW_X)
    OR A
    SBC HL, DE
    LD C, H

    LD HL, (NEW_Y)
    ADD HL, DE
    LD D, H
    LD HL, (NEW_Y)
    LD A, L
    SUB 64
    LD A, H
    SBC A, 0
    LD E, A

    LD A, E
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR C
    LD L, A
    LD H, PG_MAP
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, E
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR B
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR C
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR B
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    CALL CHECK_SOLID_THINGS
    OR A
    JR NZ, .tm_blk

    LD HL, (NEW_X)
    LD (PL_X), HL
    LD HL, (NEW_Y)
    LD (PL_Y), HL
    XOR A
    RET
.tm_blk:
    LD A, 1
    RET

CHECK_SOLID_THINGS:
    LD IX, THING_TBL
    LD B, 10
.cs_l:
    LD A, (IX+0)
    CP 1
    JR Z, .cs_t
    CP 2
    JR NZ, .cs_n
.cs_t:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (NEW_X)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cs_xp
    CP $FF
    JR NZ, .cs_n
    LD A, L
    NEG
    JR .cs_xc
.cs_xp:
    LD A, L
.cs_xc:
    CP 88
    JR NC, .cs_n
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (NEW_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cs_yp
    CP $FF
    JR NZ, .cs_n
    LD A, L
    NEG
    JR .cs_yc
.cs_yp:
    LD A, L
.cs_yc:
    CP 88
    JR NC, .cs_n
    LD A, 1
    RET
.cs_n:
    LD DE, 12
    ADD IX, DE
    DJNZ .cs_l
    XOR A
    RET

; ============================================================================
; [X] USE, WEAPONS & DYNAMIC IMP AI
; ============================================================================
TRY_USE_ACTION:
    LD A, (PL_SEC)
    CP 5
    JR NZ, .tu_dr
    LD A, 1
    LD (G_MODE), A
    LD A, 5
    LD (MSG_ID), A
    LD A, 40
    LD (GRIN_TMR), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 4
    CALL MARK_HUD
    LD A, 4
    CALL PLAY_SFX
    RET
.tu_dr:
    CP 2
    JR Z, .tu_do
    CP 4
    JR Z, .tu_do
    LD A, 1
    LD (MSG_ID), A
    LD A, 4
    JP MARK_HUD
.tu_do:
    LD A, (PL_KEYS)
    OR A
    JR NZ, .tu_ul
    LD A, 7
    LD (MSG_ID), A
    LD A, 4
    CALL MARK_HUD
    LD A, 3
    CALL PLAY_SFX
    RET
.tu_ul:
    LD A, (DOOR_STATE)
    OR A
    RET NZ
    XOR A
    LD (RAM_MAP + 10*16 + 11), A
    LD (RAM_MAP + 11*16 + 11), A
    LD A, 2
    LD (DOOR_STATE), A
    LD A, 2
    LD (MSG_ID), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 4
    CALL MARK_HUD
    LD A, 3
    CALL PLAY_SFX
    RET

FIRE_WEAPON:
    LD HL, PL_AMMO
    DEC (HL)
    LD A, 1
    CALL MARK_HUD
    LD A, 3
    LD (FLASH_TMR), A
    LD A, (PL_WEAP)
    CP 1
    JR Z, .fw_sg
    CP 2
    JR Z, .fw_cg
    LD A, 6
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 2
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_sg:
    LD A, 12
    LD (RECOIL_TMR), A
    LD A, 5
    LD (WEAP_DMG), A
    LD A, 1
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_cg:
    LD A, 3
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 2
    LD (AIM_CONE), A
.fw_sfx:
    LD A, 2
    CALL PLAY_SFX

    LD IX, THING_TBL
    LD B, 10
.fh_l:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JR Z, .fh_chk
    CP 2
    JP NZ, .fh_nx
.fh_chk:
    CALL TRANSFORM_IX_TO_UZ
    BIT 7, D
    JP NZ, .fh_nx
    LD A, D
    OR A
    JP NZ, .fh_nx
    LD A, E
    CP 5
    JP C, .fh_nx
    LD A, (ZBUF + 16)
    ADD A, 4
    JR NC, .fh_z1
    LD A, 255
.fh_z1:
    CP E
    JP C, .fh_nx
    LD A, H
    BIT 7, A
    JR Z, .fh_p
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.fh_p:
    LD A, H
    OR A
    JP NZ, .fh_nx
    LD A, (AIM_CONE)
    CP 1
    JR Z, .fh_wd
    LD A, L
    CP E
    JR NC, .fh_nx
    JR .fh_hit
.fh_wd:
    LD A, E
    ADD A, A
    JR C, .fh_hit
    CP L
    JR C, .fh_nx
.fh_hit:
    LD (IX+8), 6
    LD A, (WEAP_DMG)
    LD C, A
    LD A, (IX+6)
    SUB C
    JR C, .fh_kill
    JR Z, .fh_kill
    LD (IX+6), A
    JR .fh_nx
.fh_kill:
    CALL SPAWN_EXPLOSION_AT_IX
    LD A, (IX+0)
    LD (IX+0), 0
    CP 1
    JR Z, .fh_boom
    LD HL, PL_KILLS
    INC (HL)
    LD A, 24
    LD (GRIN_TMR), A
    LD A, 3
    LD (MSG_ID), A
    LD A, 6
    CALL MARK_HUD
    LD A, 4
    CALL PLAY_SFX
    JR .fh_nx
.fh_boom:
    LD A, 4
    LD (MSG_ID), A
    LD A, 28
    LD (GRIN_TMR), A
    LD A, 6
    CALL MARK_HUD
    LD A, 4
    CALL PLAY_SFX
    CALL SPLASH_BLAST_FROM_IX
.fh_nx:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .fh_l
    RET

SPAWN_EXPLOSION_AT_IX:
    LD IY, THING_TBL + 9*12
    LD (IY+0), 7
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD (IY+7), 8
    RET

SPLASH_BLAST_FROM_IX:
    LD IY, THING_TBL
    LD B, 10
.sb_l:
    LD A, (IY+0)
    CP 2
    JR NZ, .sb_n
    LD L, (IY+1)
    LD H, (IY+2)
    LD E, (IX+1)
    LD D, (IX+2)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .sb_x
    NEG
.sb_x:
    CP 3
    JR NC, .sb_n
    LD L, (IY+3)
    LD H, (IY+4)
    LD E, (IX+3)
    LD D, (IX+4)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .sb_y
    NEG
.sb_y:
    CP 3
    JR NC, .sb_n
    LD (IY+0), 0
    LD HL, PL_KILLS
    INC (HL)
.sb_n:
    LD DE, 12
    ADD IY, DE
    DJNZ .sb_l
    RET

UPDATE_THINGS_AI:
    LD IX, THING_TBL
    LD B, 10
.ut_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ut_n
    LD A, (IX+8)
    OR A
    JR Z, .ut_ty
    DEC (IX+8)
.ut_ty:
    LD A, (IX+0)
    CP 2
    JR Z, .ai_imp
    CP 3
    JP Z, .ai_fb
    CP 4
    JP Z, .ai_key
    CP 5
    JP Z, .ai_med
    CP 6
    JP Z, .ai_amo
    CP 7
    JP Z, .ai_exp
    JP .ut_n

.ai_imp:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .imp_tm
    LD A, (V_FRAME)
    AND 64
    LD DE, 6
    JR Z, .imp_mv
    LD DE, $FFFA
.imp_mv:
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
.imp_tm:
    INC (IX+7)
    LD A, (IX+7)
    CP 56
    JP C, .ut_n
    LD (IX+7), 0
    LD A, (THING_TBL + 8*12)
    OR A
    JP NZ, .ut_n
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .if_x
    NEG
.if_x:
    CP 5
    JP NC, .ut_n
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .if_y
    NEG
.if_y:
    CP 5
    JP NC, .ut_n

    LD IY, THING_TBL + 8*12
    LD (IY+0), 3
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD (IY+7), 32
    LD HL, (PL_X)
    LD E, (IX+1)
    LD D, (IX+2)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD (IY+9), L
    LD HL, (PL_Y)
    LD E, (IX+3)
    LD D, (IX+4)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD (IY+10), L
    JP .ut_n

.ai_fb:
    LD A, (IX+9)
    CALL SIGN_EXT_DE
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
    LD A, (IX+10)
    CALL SIGN_EXT_DE
    LD L, (IX+3)
    LD H, (IX+4)
    ADD HL, DE
    LD (IX+3), L
    LD (IX+4), H
    DEC (IX+7)
    JR Z, .fb_die
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 10
    LD (PAIN_TMR), A
    LD A, (PL_HP)
    SUB 10
    JR C, .pl_dead
    JR Z, .pl_dead
    LD (PL_HP), A
    LD A, 1
    CALL MARK_HUD
    LD A, 4
    CALL PLAY_SFX
    JP .ut_n
.pl_dead:
    XOR A
    LD (PL_HP), A
    LD A, 2
    LD (G_MODE), A
    LD A, 9
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD
    JP .ut_n
.fb_die:
    LD (IX+0), 0
    JP .ut_n

.ai_key:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 1
    LD (PL_KEYS), A
    LD HL, PL_ITEMS
    INC (HL)
    LD A, 28
    LD (GRIN_TMR), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 6
    LD (MSG_ID), A
    LD A, 6
    CALL MARK_HUD
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_med:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD HL, PL_ITEMS
    INC (HL)
    LD A, (PL_HP)
    ADD A, 30
    CP 100
    JR C, .md_s
    LD A, 100
.md_s:
    LD (PL_HP), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 8
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_amo:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD HL, PL_ITEMS
    INC (HL)
    LD A, (PL_AMMO)
    ADD A, 16
    CP 99
    JR C, .am_s
    LD A, 99
.am_s:
    LD (PL_AMMO), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 10
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_exp:
    DEC (IX+7)
    JP NZ, .ut_n
    LD (IX+0), 0
.ut_n:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .ut_l
    RET

CHECK_NEAR_PLAYER_HALF:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cn_xp
    CP $FF
    JR NZ, .cn_no
    LD A, L
    NEG
    JR .cn_xc
.cn_xp:
    LD A, L
.cn_xc:
    CP 160
    JR NC, .cn_no
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cn_yp
    CP $FF
    JR NZ, .cn_no
    LD A, L
    NEG
    JR .cn_yc
.cn_yp:
    LD A, L
.cn_yc:
    CP 160
    JR NC, .cn_no
    LD A, 1
    RET
.cn_no:
    XOR A
    RET

UPDATE_DOOMGUY_FACE:
    LD A, (PAIN_TMR)
    OR A
    JR NZ, .uf_pain
    LD A, (PL_HP)
    CP 35
    JR C, .uf_pain
    LD A, (GRIN_TMR)
    OR A
    JR NZ, .uf_grin
    LD A, (V_FRAME)
    AND 127
    CP 40
    JR C, .uf_c
    CP 72
    JR C, .uf_l
    CP 100
    JR C, .uf_c
    LD A, 2
    JR .uf_set
.uf_l:
    LD A, 1
    JR .uf_set
.uf_c:
    XOR A
    JR .uf_set
.uf_grin:
    LD A, 3
    JR .uf_set
.uf_pain:
    LD A, 4
.uf_set:
    LD (FACE_ID), A
    RET

; ============================================================================
; 32-COL 8-BIT DDA + 4-STAGE DEPTH LIGHTING + OPTIC-FLOW FLOOR/CEILING!!
; ============================================================================
RENDER_DDA_SC4:
    LD A, (PL_Y + 1)
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    LD HL, PL_X + 1
    OR (HL)
    LD (START_POS), A
    LD L, A
    LD H, PG_MAP
    LD A, (HL)
    AND 1
    LD (START_FLR), A

    ; Optic-Flow Walk Phase (0..3) driven smoothly by player world coordinates (PL_X_lo + PL_Y_lo)!
    LD A, (PL_X)
    LD HL, PL_Y
    ADD A, (HL)
    RLCA
    RLCA
    RLCA
    AND 3                   ; (frac_sum >> 5) & 3!
    LD (WALK_PHASE), A
    LD B, A

    ; 4-Phase Perspective-Scrolling Ceiling & Floor Pre-Fill (~9.5kT total!)
    ; Ceiling Rows 1..2 (Near Dark Steel w/ scrolling ribs: 32..35)
    LD A, 32
    ADD A, B
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 63
    LD (HL), A
    LDIR
    ; Ceiling Rows 3..4 (Mid Gunmetal w/ scrolling ribs: 36..39)
    LD A, (WALK_PHASE)
    ADD A, 36
    LD HL, RAM_PNT + 64
    LD DE, RAM_PNT + 65
    LD BC, 63
    LD (HL), A
    LDIR
    ; Ceiling Rows 5..6 (Far Shadow Shimmer: 40..42) + Row 7 (Pure Black Void: 43!)
    LD A, (WALK_PHASE)
    AND 1
    ADD A, 40
    LD HL, RAM_PNT + 128
    LD DE, RAM_PNT + 129
    LD BC, 63
    LD (HL), A
    LDIR
    LD HL, RAM_PNT + 192
    LD DE, RAM_PNT + 193
    LD BC, 31
    LD (HL), 43             ; Row 7 horizon void!
    LDIR
    ; Floor Rows 8..9 (Far Horizon Shadow: 4..7)
    LD A, (WALK_PHASE)
    ADD A, 4
    LD HL, RAM_PNT + 224
    LD DE, RAM_PNT + 225
    LD BC, 63
    LD (HL), A
    LDIR
    ; Floor Rows 10..11 (Mid Blue 8..11 / Mid Nukage 16..19) & Rows 12..14 (Near Blue 12..15 / Near Nukage 20..23)!
    LD A, (START_FLR)
    OR A
    LD A, 8                 ; Mid Blue base
    JR Z, .pf_m
    LD A, 16                ; Mid Nukage base
.pf_m:
    LD HL, WALK_PHASE
    ADD A, (HL)
    LD HL, RAM_PNT + 288
    LD DE, RAM_PNT + 289
    LD BC, 63
    LD (HL), A
    LDIR
    ADD A, 4                ; Near Blue (12..15) or Near Nukage (20..23)!
    LD HL, RAM_PNT + 352
    LD DE, RAM_PNT + 353
    LD BC, 95
    LD (HL), A
    LDIR

    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    XOR A
    LD (COL_X), A

.col_loop:
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, DATA_COL_ANG32
    ADD HL, DE
    LD A, (PL_ANG)
    ADD A, (HL)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (RAY_DX), A
    LD H, PG_COS
    LD A, (HL)
    LD (RAY_DY), A

    ; --- Setup 8-Bit X Axis ---
    LD A, (RAY_DX)
    OR A
    JR Z, .rx_zero
    BIT 7, A
    JR NZ, .rx_neg
    LD L, A
    LD A, 1
    LD (STEP_X), A
    LD A, (PL_X)
    CPL
    JR .rx_calc
.rx_neg:
    NEG
    LD L, A
    LD A, $FF
    LD (STEP_X), A
    LD A, (PL_X)
.rx_calc:
    LD E, A
    LD H, PG_DD8
    LD A, (HL)
    LD (DD_X), A
    CALL MUL_U8_U8_HL
    LD A, H
    LD (SIDE_X), A
    JR .ry_setup
.rx_zero:
    LD A, 255
    LD (SIDE_X), A
    LD (DD_X), A
    XOR A
    LD (STEP_X), A

.ry_setup:
    ; --- Setup 8-Bit Y Axis ---
    LD A, (RAY_DY)
    OR A
    JR Z, .ry_zero
    BIT 7, A
    JR NZ, .ry_neg
    LD L, A
    LD A, 16
    LD (STEP_Y), A
    LD A, (PL_Y)
    CPL
    JR .ry_calc
.ry_neg:
    NEG
    LD L, A
    LD A, $F0
    LD (STEP_Y), A
    LD A, (PL_Y)
.ry_calc:
    LD E, A
    LD H, PG_DD8
    LD A, (HL)
    LD (DD_Y), A
    CALL MUL_U8_U8_HL
    LD A, H
    LD (SIDE_Y), A
    JR .dda_start
.ry_zero:
    LD A, 255
    LD (SIDE_Y), A
    LD (DD_Y), A
    XOR A
    LD (STEP_Y), A

.dda_start:
    LD A, (SIDE_X)
    LD D, A
    LD A, (SIDE_Y)
    LD E, A
    LD A, (DD_X)
    LD B, A
    LD A, (DD_Y)
    LD C, A
    LD H, PG_MAP
    LD A, (START_POS)
    LD L, A

.dda_loop:
    LD A, D
    CP E
    JR NC, .dda_sy
    LD (HIT_DIST), A
    ADD A, B
    JR NC, .sx_ok
    LD A, 255
.sx_ok:
    LD D, A
    LD A, (STEP_X)
    ADD A, L
    LD L, A
    LD A, (HL)
    CP 4
    JR C, .dda_loop
    LD (HIT_CELL), A
    XOR A
    LD (HIT_SIDE), A
    JR .dda_tex

.dda_sy:
    LD A, E
    LD (HIT_DIST), A
    ADD A, C
    JR NC, .sy_ok
    LD A, 255
.sy_ok:
    LD E, A
    LD A, (STEP_Y)
    ADD A, L
    LD L, A
    LD A, (HL)
    CP 4
    JR C, .dda_loop
    LD (HIT_CELL), A
    LD A, 1
    LD (HIT_SIDE), A

.dda_tex:
    ; Compute 2-phase horizontal texture u (0=seam, 1=panel body)
    LD A, (HIT_SIDE)
    OR A
    JR NZ, .tu_y
    LD A, (RAY_DY)
    CALL CALC_TEX_DELTA
    LD B, A
    LD A, (PL_Y)
    JR .tu_fin
.tu_y:
    LD A, (RAY_DX)
    CALL CALC_TEX_DELTA
    LD B, A
    LD A, (PL_X)
.tu_fin:
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, B
    SRL A
    AND 1
    LD C, A

    ; Fisheye correction: D_PERP = (HIT_DIST * cos_fix32[COL_X]) >> 8
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, DATA_COS_FIX32
    ADD HL, DE
    LD E, (HL)
    LD A, (HIT_DIST)
    OR A
    JR NZ, .dp_m
    LD A, 1
.dp_m:
    PUSH BC
    CALL MUL_U8_U8_HL
    POP BC
    LD A, H
    OR A
    JR NZ, .dp_s
    LD A, 1
.dp_s:
    LD (D_PERP), A

    ; Automatic 3D Corner / Doorway Silhouette Edge Detection!
    ; If |D_PERP - PREV_DPERP| >= 10 OR HIT_SIDE != PREV_SIDE -> force seam phase C=0!
    LD A, (COL_X)
    OR A
    JR Z, .no_edge
    LD A, (HIT_SIDE)
    LD HL, PREV_SIDE
    CP (HL)
    JR NZ, .force_edge
    LD A, (D_PERP)
    LD HL, PREV_DPERP
    SUB (HL)
    JR NC, .ed_pos
    NEG
.ed_pos:
    CP 10
    JR C, .no_edge
.force_edge:
    LD C, 0
.no_edge:
    LD A, (D_PERP)
    LD (PREV_DPERP), A
    LD A, (HIT_SIDE)
    LD (PREV_SIDE), A

    ; Store ZBUF[COL_X] = D_PERP
    LD HL, ZBUF
    LD A, (COL_X)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (D_PERP)
    LD (HL), A

    ; Half-height in 4px half-tile units (1..14)
    LD L, A
    LD H, PG_HALFH
    LD A, (HL)
    LD (HALF_H), A
    LD B, A
    SRL A
    LD (FULL_R), A
    LD A, B
    AND 1
    LD (HAS_HALF), A

    ; Compute 4-Stage DOOM Distance Light Tier:
    ;   <26 -> 0 (Close Bright), 26..47 -> 1 (Mid), 48..71 -> 2 (Far Dim), >=72 -> 3 (Void Fog!)
    LD A, (D_PERP)
    CP 26
    JR C, .ds_0
    CP 48
    JR C, .ds_1
    CP 72
    JR C, .ds_2
    LD A, 3
    JR .ds_st
.ds_0:
    XOR A
    JR .ds_st
.ds_1:
    LD A, 1
    JR .ds_st
.ds_2:
    LD A, 2
.ds_st:
    LD (DEPTH_STEP), A

    ; Select 4-Stage Depth-Lit Wall Material (0..10 -> MAT_U = 0..21!)
    LD A, (HIT_CELL)
    CP 7
    JR Z, .mt_exit          ; EXIT always glows bright emerald (7)!
    CP 9
    JR Z, .mt_sky           ; Outdoor Skybox window sill (STARTAN 3/4)
    CP 6
    JR Z, .mt_door          ; BIGDOOR Hazard (6, fog > 88)
    LD A, (DEPTH_STEP)
    CP 3
    JR Z, .mt_fog           ; Distant Void Fog (10)!
    LD A, (HIT_CELL)
    CP 4
    JR Z, .mt_stgr
    CP 5
    JR Z, .mt_stan
    ; Cell 8: RED-KEY Hell Crimson Corridor (Close 8 / Mid-Far 9 / Flicker 10)!
    LD A, (FLICKER_ON)
    OR A
    JR NZ, .mt_fog
    LD A, (DEPTH_STEP)
    LD HL, HIT_SIDE
    OR (HL)
    JR Z, .mt_rk0
    LD A, 9                 ; Dim Crimson Bricks
    JR .mt_st
.mt_rk0:
    LD A, 8                 ; Close Bright Crimson Bricks!
    JR .mt_st
.mt_stgr:
    ; STARGR: min(2, DEPTH_STEP + HIT_SIDE) -> 0, 1, 2!
    LD A, (DEPTH_STEP)
    LD HL, HIT_SIDE
    ADD A, (HL)
    CP 3
    JR C, .mt_st
    LD A, 2
    JR .mt_st
.mt_stan:
    ; STARTAN: 3 + min(2, DEPTH_STEP + HIT_SIDE) -> 3, 4, 5!
    LD A, (DEPTH_STEP)
    LD HL, HIT_SIDE
    ADD A, (HL)
    CP 3
    JR C, .ms_ok
    LD A, 2
.ms_ok:
    ADD A, 3
    JR .mt_st
.mt_door:
    LD A, (D_PERP)
    CP 88
    JR NC, .mt_fog
    LD A, 6
    JR .mt_st
.mt_exit:
    LD A, 7
    JR .mt_st
.mt_sky:
    LD A, (DEPTH_STEP)
    OR A
    LD A, 3                 ; Close Bright STARTAN sill
    JR Z, .mt_st
    LD A, 4                 ; Mid STARTAN sill
    JR .mt_st
.mt_fog:
    LD A, 10                ; Deep Void Fog Silhouette!
.mt_st:
    ADD A, A
    OR C                    ; MAT_U = mat*2 + phase_u (0..21)!
    LD (MAT_U), A

    ; --- FAST OUTWARD-FROM-HORIZON WALL STAMP (Bank 0: Body=56, Hor=78, Caps=100/122/144) ---
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 192
    ADD HL, DE
    LD DE, $FFE0            ; -32!

    LD A, (HIT_CELL)
    CP 9
    JR Z, .upper_sky

    LD A, (FULL_R)
    OR A
    JR Z, .up_cap_only
    LD B, A
    LD A, (MAT_U)
    ADD A, 78               ; Row 7: Horizon Detail Top!
    LD (HL), A
    ADD HL, DE
    DEC B
    JR Z, .up_cap_only
    LD A, (MAT_U)
    ADD A, 56               ; Full Body Top!
.up_flp:
    LD (HL), A
    ADD HL, DE
    DJNZ .up_flp

.up_cap_only:
    LD A, (HAS_HALF)
    OR A
    JR Z, .lower_start
    LD A, (FULL_R)
    CP 5
    JR NC, .uc_0
    CP 3
    JR NC, .uc_1
    LD A, (MAT_U)
    ADD A, 144              ; Far $00 Cap + AO!
    JR .uc_wr
.uc_0:
    LD A, (MAT_U)
    ADD A, 100              ; Near $22 Cap + AO!
    JR .uc_wr
.uc_1:
    LD A, (MAT_U)
    ADD A, 122              ; Mid $11 Cap + AO!
.uc_wr:
    LD (HL), A
    JR .lower_start

.upper_sky:
    ; Panoramic Phobos Skybox (44=Indigo, 45=Mid, 46=Hor, 47=Moon, 48..55=Mountains!)
    LD A, (PL_ANG)
    SRL A
    SRL A
    LD C, A
    LD A, (COL_X)
    ADD A, C
    LD C, A
    AND 7
    LD (SKY_COL), A
    LD A, C
    AND 15
    LD (MOON_COL), A
    LD A, (FULL_R)
    LD C, A
    LD A, (HAS_HALF)
    ADD A, C
    LD B, A
    LD C, 0
.sk_lp:
    LD A, C
    OR A
    JR Z, .sk_mtn
    CP 1
    JR Z, .sk_hor
    CP 2
    JR Z, .sk_mid
    CP 3
    JR Z, .sk_m2
    LD A, 44
    JR .sk_wr
.sk_mtn:
    LD A, (SKY_COL)
    ADD A, 48
    JR .sk_wr
.sk_hor:
    LD A, 46
    JR .sk_wr
.sk_mid:
    LD A, (MOON_COL)
    CP 5
    LD A, 47
    JR Z, .sk_wr
.sk_m2:
    LD A, 45
.sk_wr:
    LD (HL), A
    ADD HL, DE
    INC C
    DJNZ .sk_lp

    ; --- Lower Half (Bank 1: Body=24, Hor=46, Caps=68/90/112/134/156) ---
.lower_start:
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 224
    ADD HL, DE
    LD DE, 32

    LD A, (FULL_R)
    OR A
    JR Z, .lo_cap_only
    LD B, A
    LD A, (MAT_U)
    ADD A, 46               ; Row 8: Horizon Detail Bot!
    LD (HL), A
    ADD HL, DE
    DEC B
    JR Z, .lo_cap_only
    LD A, (MAT_U)
    ADD A, 24               ; Full Body Bot!
.lo_flp:
    LD (HL), A
    ADD HL, DE
    DJNZ .lo_flp

.lo_cap_only:
    LD A, (HAS_HALF)
    OR A
    JR Z, .col_done
    LD A, (FULL_R)
    CP 2
    JR C, .lc_sh
    LD A, (START_FLR)
    OR A
    JR NZ, .lc_nk
    LD A, (FULL_R)
    CP 4
    LD A, (MAT_U)
    JR C, .lc_bm
    ADD A, 112              ; Near Blue Cap + AO!
    JR .lc_wr
.lc_bm:
    ADD A, 90               ; Mid Blue Cap + AO!
    JR .lc_wr
.lc_nk:
    LD A, (FULL_R)
    CP 4
    LD A, (MAT_U)
    JR C, .lc_nm
    ADD A, 156              ; Near Nukage Cap + AO!
    JR .lc_wr
.lc_nm:
    ADD A, 134              ; Mid Nukage Cap + AO!
    JR .lc_wr
.lc_sh:
    LD A, (MAT_U)
    ADD A, 68               ; Far Shadow Cap + AO!
.lc_wr:
    LD (HL), A
.col_done:
    LD HL, COL_X
    INC (HL)
    LD A, (HL)
    CP 32
    JP NZ, .col_loop
    RET

CALC_TEX_DELTA:
    LD C, 0
    BIT 7, A
    JR Z, .ct_p
    NEG
    INC C
.ct_p:
    LD E, A
    LD A, (HIT_DIST)
    CALL MUL_U8_U8_HL
    ADD HL, HL
    LD A, H
    BIT 0, C
    RET Z
    NEG
    RET

; ============================================================================
; V9938 SPRITE MODE 2: 32x32 CLOSE LOD + 16x16 MID + FAR FOG DIMMING!!
; ============================================================================
RENDER_SPRITES_SC4:
    XOR A
    LD (SPR_CNT), A
    LD (AIM_LOCK), A
    LD (SPR_DIM), A

    ; 1) Sprite 0: Target-Lock Crosshair at (120, 56)
    LD A, 0
    LD B, 120
    LD C, 56
    CALL EMIT_SPRITE_M2

    ; 2) Muzzle Flash (16x16 2-layer at X=120, Y=70)
    LD A, (FLASH_TMR)
    OR A
    JR Z, .rs_wp
    LD A, 1
    LD B, 120
    LD C, 70
    CALL EMIT_SPRITE_M2
    LD A, 2
    LD B, 120
    LD C, 70
    CALL EMIT_SPRITE_M2

.rs_wp:
    ; 3) Active 32x32 1st-Person Weapon (ALWAYS SPG slots 3..10, SCT from WEAP_SCT_RAM!)
    LD A, (WALK_BOB)
    AND 4
    SRL A
    LD C, A
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .wp_ny
    LD A, C
    ADD A, 3
    LD C, A
.wp_ny:
    LD A, 84
    ADD A, C
    CP 89
    JR C, .wp_yc
    LD A, 88
.wp_yc:
    LD (TMP_0), A           ; Y_top (84..88)

    ; Emit 4 quadrants x 2 layers (SPG 3..10, SCT WEAP_SCT_RAM + (0..7)*16!)
    LD A, (TMP_0)
    LD C, A
    LD B, 112
    LD A, 3
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    LD C, A
    LD B, 112
    LD A, 4
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    LD C, A
    LD B, 128
    LD A, 5
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    LD C, A
    LD B, 128
    LD A, 6
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    ADD A, 16
    LD C, A
    LD B, 112
    LD A, 7
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    ADD A, 16
    LD C, A
    LD B, 112
    LD A, 8
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    ADD A, 16
    LD C, A
    LD B, 128
    LD A, 9
    CALL EMIT_WEAP_SP
    LD A, (TMP_0)
    ADD A, 16
    LD C, A
    LD B, 128
    LD A, 10
    CALL EMIT_WEAP_SP

    ; 4) 2-Pass Depth-Ordered 3D Things: Pass 0 = Close (z<30 -> 32x32!), Pass 1 = Mid/Far (z>=30 -> 16x16/Fog!)
    XOR A
    LD (SPR_PASS), A
    CALL RENDER_SPR_PASS_SC4
    LD A, 1
    LD (SPR_PASS), A
    CALL RENDER_SPR_PASS_SC4

    ; Patch Crosshair (Sprite 0) color: Red (9) on AIM_LOCK else Cyan-White (15)
    LD A, (AIM_LOCK)
    OR A
    LD A, 15
    JR Z, .xh_c
    LD A, 9
.xh_c:
    LD HL, RAM_SCT
    LD B, 16
.xh_lp:
    LD (HL), A
    INC HL
    DJNZ .xh_lp

    ; Terminate Sprite Mode 2 SAT with $D8
    LD A, (SPR_CNT)
    CP 32
    RET NC
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_SAT
    ADD HL, DE
    LD (HL), $D8
    RET

; Emit 1 Active Weapon Sprite: A=pat (3..10), B=X, C=Y (SCT from WEAP_SCT_RAM + (A-3)*16!)
EMIT_WEAP_SP:
    LD E, A
    LD A, (SPR_CNT)
    CP 32
    RET NC
    PUSH HL
    PUSH DE
    PUSH BC
    ADD A, A
    ADD A, A
    LD L, A
    LD H, 0
    LD DE, RAM_SAT
    ADD HL, DE
    LD A, C
    DEC A
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    POP BC
    POP DE
    PUSH DE
    LD A, E
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 0

    LD A, E
    SUB 3
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, WEAP_SCT_RAM
    ADD HL, DE
    PUSH HL
    LD A, (SPR_CNT)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_SCT
    ADD HL, DE
    EX DE, HL
    POP HL
    LD BC, 16
    LDIR
    LD HL, SPR_CNT
    INC (HL)
    POP DE
    POP HL
    RET

; Emit 1 Sprite Mode 2 entry: A=pat (0..58), B=X, C=Y; applies DATA_DARK_LUT16 if SPR_DIM != 0!
EMIT_SPRITE_M2:
    LD E, A
    LD A, (SPR_CNT)
    CP 32
    RET NC
    PUSH HL
    PUSH DE
    PUSH BC

    ADD A, A
    ADD A, A
    LD L, A
    LD H, 0
    LD DE, RAM_SAT
    ADD HL, DE
    LD A, C
    DEC A
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    POP BC
    POP DE
    PUSH DE
    LD A, E
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 0

    ; Src SCT = DATA_SCT + pat*16
    LD L, E
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_SCT
    ADD HL, DE
    PUSH HL
    ; Dst SCT = RAM_SCT + SPR_CNT*16
    LD A, (SPR_CNT)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_SCT
    ADD HL, DE
    EX DE, HL
    POP HL

    LD A, (SPR_DIM)
    OR A
    JR NZ, .es_dim
    LD BC, 16
    LDIR
    JR .es_inc

.es_dim:
    ; Map all 16 per-scanline colors through DATA_DARK_LUT16 (True Far Corridor Fog!)
    LD B, 16
.ed_lp:
    PUSH HL
    LD A, (HL)
    AND 15
    LD L, A
    LD H, 0
    LD A, L
    LD HL, DATA_DARK_LUT16
    ADD A, L
    LD L, A
    JR NC, .ed_nc
    INC H
.ed_nc:
    LD A, (HL)
    LD (DE), A
    POP HL
    INC HL
    INC DE
    DJNZ .ed_lp

.es_inc:
    LD HL, SPR_CNT
    INC (HL)
    POP DE
    POP HL
    RET

; Helper: Emit 32x32 2-Layer Close Towering Sprite (base pat A, top-left X=SPR_SX, Y=SPR_SY)!
EMIT_32X32_THING:
    LD (SPR_PAT), A
    XOR A
    LD (SPR_DIM), A
    ; TL (X, Y): pat+0, pat+1
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    CALL EMIT_SPRITE_M2
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 1
    CALL EMIT_SPRITE_M2
    ; TR (X+16, Y): pat+2, pat+3
    LD A, (SPR_SX)
    ADD A, 16
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 2
    CALL EMIT_SPRITE_M2
    LD A, (SPR_SX)
    ADD A, 16
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 3
    CALL EMIT_SPRITE_M2
    ; BL (X, Y+16): pat+4, pat+5
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 4
    CALL EMIT_SPRITE_M2
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 5
    CALL EMIT_SPRITE_M2
    ; BR (X+16, Y+16): pat+6, pat+7
    LD A, (SPR_SX)
    ADD A, 16
    LD B, A
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 6
    CALL EMIT_SPRITE_M2
    LD A, (SPR_SX)
    ADD A, 16
    LD B, A
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_PAT)
    ADD A, 7
    JP EMIT_SPRITE_M2

RENDER_SPR_PASS_SC4:
    LD IX, THING_TBL
    LD B, 10
.sp_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .sp_n

    LD A, (PL_X + 1)
    SUB (IX+2)
    JR NC, .bbx
    NEG
.bbx:
    CP 7
    JP NC, .sp_n
    LD A, (PL_Y + 1)
    SUB (IX+4)
    JR NC, .bby
    NEG
.bby:
    CP 7
    JP NC, .sp_n

    CALL TRANSFORM_IX_TO_UZ
    BIT 7, D
    JP NZ, .sp_n
    LD A, D
    OR A
    JP NZ, .sp_n
    LD A, E
    CP 5
    JP C, .sp_n
    LD (SPR_Z), A

    ; Pass 0 = Close (z < 30), Pass 1 = Mid/Far (z >= 30)
    LD A, (SPR_PASS)
    OR A
    LD A, (SPR_Z)
    JR NZ, .ps_far
    CP 30
    JP NC, .sp_n
    JR .sp_proj
.ps_far:
    CP 30
    JP C, .sp_n

.sp_proj:
    LD A, (SPR_Z)
    LD L, A
    LD H, PG_SPR_RECIP
    LD A, (HL)
    LD HL, (TMP_2)
    CALL PROJ_U_TO_PX256
    LD A, H
    OR A
    JP NZ, .sp_n
    LD A, L
    LD (SPR_SX), A

    ; 32-col Z-buffer occlusion check
    SRL A
    SRL A
    SRL A
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD A, (HL)
    ADD A, 3
    JR NC, .zb_ok
    LD A, 255
.zb_ok:
    LD HL, SPR_Z
    CP (HL)
    JP C, .sp_n

    ; Target-Lock Check (Barrel or Imp in X=110..146)
    LD A, (IX+0)
    CP 1
    JR Z, .chk_lk
    CP 2
    JR NZ, .no_lk
.chk_lk:
    LD A, (SPR_SX)
    CP 110
    JR C, .no_lk
    CP 146
    JR NC, .no_lk
    LD A, 1
    LD (AIM_LOCK), A
.no_lk:

    ; Check if this Thing gets TRUE 32x32 CLOSE TOWERING LOD (Pass 0 + Barrel/Imp/Explosion!)
    LD A, (SPR_PASS)
    OR A
    JR NZ, .do_16x16
    LD A, (IX+0)
    CP 1
    JR Z, .close_bar
    CP 2
    JR Z, .close_imp
    CP 7
    JR Z, .close_exp
    JR .do_16x16

.close_bar:
    LD A, 43                ; 32x32 Close Heavy Barrel!
    JR .go_32
.close_imp:
    LD A, (IX+7)
    CP 40
    LD A, 27                ; 32x32 Close Imp Idle!
    JR C, .go_32
    LD A, 35                ; 32x32 Close Imp Charging!
    JR .go_32
.close_exp:
    LD A, 51                ; 32x32 Close Massive Explosion!
.go_32:
    PUSH AF
    ; Clamp 32x32 top-left X = clamp(SPR_SX - 16, 0..224)
    LD A, (SPR_SX)
    SUB 16
    JR NC, .cx1
    XOR A
.cx1:
    CP 225
    JR C, .cx2
    LD A, 224
.cx2:
    LD (SPR_SX), A
    ; Floor-resting 32x32 Y = clamp(64 + half_h*4 - 32, 12..88) (Explosion floats at 48!)
    LD A, (IX+0)
    CP 7
    LD A, 48
    JR Z, .cy_s
    LD A, (SPR_Z)
    LD L, A
    LD H, PG_HALFH
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, 32               ; 64 - 32 = 32 -> Y = 36..88!
    CP 89
    JR C, .cy_s
    LD A, 88
.cy_s:
    LD (SPR_SY), A
    POP AF
    CALL EMIT_32X32_THING
    JP .sp_n

.do_16x16:
    ; Set Far Corridor Fog Dimming if z >= 52 (except Fireball/Explosion which glow in the dark!)
    XOR A
    LD (SPR_DIM), A
    LD A, (IX+0)
    CP 3
    JR Z, .nodim
    CP 7
    JR Z, .nodim
    LD A, (SPR_Z)
    CP 52
    JR C, .nodim
    LD A, 1
    LD (SPR_DIM), A
.nodim:
    LD A, (SPR_SX)
    SUB 8
    JR NC, .sx1
    XOR A
.sx1:
    CP 241
    JR C, .sx2
    LD A, 240
.sx2:
    LD (SPR_SX), A

    LD A, (IX+0)
    CP 3
    JR Z, .sy_mid
    CP 7
    JR Z, .sy_mid
    LD A, (SPR_Z)
    LD L, A
    LD H, PG_HALFH
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, 48
    JR .sy_cl
.sy_mid:
    LD A, 56
.sy_cl:
    CP 12
    JR NC, .sy1
    LD A, 12
.sy1:
    CP 105
    JR C, .sy2
    LD A, 104
.sy2:
    LD (SPR_SY), A

    ; 16x16 Mid/Far Base Pattern (11..26):
    ;   11=Imp, 13=ImpCharge, 15=Barrel, 17=Explosion, 19=Medkit, 21=Ammo, 23=RedKey, 25=Fireball!
    LD A, (IX+0)
    CP 1
    JR Z, .id_bar
    CP 2
    JR Z, .id_imp
    CP 3
    JR Z, .id_fb
    CP 4
    JR Z, .id_key
    CP 5
    JR Z, .id_med
    CP 6
    JR Z, .id_amo
    LD A, 17
    JR .id_go
.id_bar:
    LD A, 15
    JR .id_go
.id_imp:
    LD A, (IX+7)
    CP 40
    LD A, 11
    JR C, .id_go
    LD A, 13
    JR .id_go
.id_fb:
    LD A, 25
    JR .id_go
.id_key:
    LD A, 23
    JR .id_go
.id_med:
    LD A, 19
    JR .id_go
.id_amo:
    LD A, 21
.id_go:
    LD (SPR_PAT), A
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    CALL EMIT_SPRITE_M2
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_PAT)
    INC A
    CALL EMIT_SPRITE_M2

.sp_n:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .sp_l
    RET

; ============================================================================
; [M] 16-COLOR 14x16 E1M1 MINIMAP (Bank 0 tiles 166..174, Bank 1 tiles 178..186!)
; ============================================================================
RENDER_MINIMAP_SC4:
    ; Fill Rows 1..7 (Bank 0) with Black tile 166, Rows 8..14 (Bank 1) with Black tile 178!
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 223
    LD (HL), 166
    LDIR
    LD HL, RAM_PNT + 224
    LD DE, RAM_PNT + 225
    LD BC, 223
    LD (HL), 178
    LDIR

    ; Plot rows y=14 down to 1 (rows 0..6 -> base 166, rows 7..13 -> base 178!)
    LD HL, RAM_PNT + 8
    LD C, 14
.mm_y:
    PUSH HL
    LD A, C
    CP 8
    LD A, 166               ; Bank 0 (y=14..8 -> screen rows 1..7)
    JR NC, .mm_b
    LD A, 178               ; Bank 1 (y=7..1 -> screen rows 8..14)
.mm_b:
    LD (TMP_0), A
    LD A, C
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    LD E, A
    LD D, PG_MAP
    LD B, 16
.mm_x:
    LD A, (DE)
    CP 0
    JR Z, .mc_bl
    CP 1
    JR Z, .mc_nk
    CP 6
    JR Z, .mc_dr
    CP 7
    JR Z, .mc_ex
    CP 8
    JR Z, .mc_rd
    CP 9
    JR Z, .mc_sk
    LD A, 3
    JR .mc_wr
.mc_bl:
    LD A, 1
    JR .mc_wr
.mc_nk:
    LD A, 2
    JR .mc_wr
.mc_dr:
    LD A, 4
    JR .mc_wr
.mc_ex:
    LD A, 5
    JR .mc_wr
.mc_rd:
    LD A, 6
    JR .mc_wr
.mc_sk:
    LD A, 7
.mc_wr:
    PUSH HL
    LD HL, TMP_0
    ADD A, (HL)
    POP HL
    LD (HL), A
    INC HL
    INC DE
    DJNZ .mm_x
    POP HL
    LD DE, 32
    ADD HL, DE
    DEC C
    JR NZ, .mm_y

    ; Player Dot (offset +8 -> 174 in Bank 0 or 186 in Bank 1!)
    LD A, (PL_Y + 1)
    CP 15
    JR C, .mp_y1
    LD A, 14
.mp_y1:
    OR A
    JR NZ, .mp_y2
    LD A, 1
.mp_y2:
    LD B, A
    LD A, 14
    SUB B                   ; row 0..13
    LD C, 174               ; Bank 0 player dot
    CP 7
    JR C, .mp_b
    LD C, 186               ; Bank 1 player dot
.mp_b:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (PL_X + 1)
    ADD A, 8
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD (HL), C
    RET

; ============================================================================
; SHARED BANK 2 STBAR HUD UPDATER
; ============================================================================
UPDATE_STBAR_HUD_B2:
    LD A, (FACE_ID)
    LD HL, FACE_OLD
    CP (HL)
    JR Z, .uh_txt
    LD (HL), A
    CALL UPLOAD_DOOMGUY_A

.uh_txt:
    LD A, (HUD_DIRTY)
    OR A
    RET Z
    BIT 0, A
    JR NZ, .uh_left
    BIT 1, A
    JP NZ, .uh_right
    BIT 2, A
    JP NZ, .uh_msg
    RET

.uh_left:
    AND $FE
    LD (HUD_DIRTY), A
    LD A, 12
    LD (TXT_CNT), A

    LD HL, TPL_AMMO
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_AMMO)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT2_TO_DE
    LD A, 32
    LD (TXT_TILE), A
    LD A, $91
    LD (TXT_COL), A
    LD HL, LINE_STR
    CALL RENDER_STR4_B2

    LD HL, TPL_HP
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT3_TO_DE
    LD A, 44
    LD (TXT_TILE), A
    LD A, $C1
    LD (TXT_COL), A
    LD HL, LINE_STR
    CALL RENDER_STR4_B2

    LD A, 56
    LD (TXT_TILE), A
    LD A, $A1
    LD (TXT_COL), A
    LD HL, TPL_ARMS
    CALL RENDER_STR4_B2

    LD A, 68
    LD (TXT_TILE), A
    LD A, $41
    LD (TXT_COL), A
    LD A, (PL_WEAP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, WEAP_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    JP RENDER_STR4_B2

.uh_right:
    AND $FD
    LD (HUD_DIRTY), A
    LD A, 12
    LD (TXT_CNT), A

    LD HL, TPL_ITEMS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_ITEMS)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD A, 80
    LD (TXT_TILE), A
    LD A, $F1
    LD (TXT_COL), A
    LD HL, LINE_STR
    CALL RENDER_STR4_B2

    LD HL, TPL_KILLS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_KILLS)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD A, 92
    LD (TXT_TILE), A
    LD A, $41
    LD (TXT_COL), A
    LD HL, LINE_STR
    CALL RENDER_STR4_B2

    LD A, 104
    LD (TXT_TILE), A
    LD A, $91
    LD (TXT_COL), A
    LD A, (PL_KEYS)
    OR A
    LD HL, STR_KEY_NO
    JR Z, .kw
    LD HL, STR_KEY_RD
.kw:
    CALL RENDER_STR4_B2

    LD A, 116
    LD (TXT_TILE), A
    LD A, $71
    LD (TXT_COL), A
    LD A, (PL_SEC)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SEC_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    JP RENDER_STR4_B2

.uh_msg:
    AND $FB
    LD (HUD_DIRTY), A
    LD A, 128
    LD (TXT_TILE), A
    LD A, 30
    LD (TXT_CNT), A
    LD A, $A1
    LD (TXT_COL), A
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
    JP RENDER_STR4_B2

; ============================================================================
; ZERO-LOOP QUARTER-SQUARE MATH, INPUTS & PSG E1M1 METAL RIFF
; ============================================================================
MUL_U8_U8_HL:
    LD B, A
    ADD A, E
    LD L, A
    LD A, PG_SQ_LO
    ADC A, 0
    LD H, A
    LD D, (HL)
    INC H
    INC H
    LD H, (HL)
    LD L, D
    PUSH HL
    LD A, B
    SUB E
    JR NC, .mu_d
    NEG
.mu_d:
    LD L, A
    LD H, PG_SQ_LO
    LD E, (HL)
    LD H, PG_SQ_HI
    LD D, (HL)
    POP HL
    OR A
    SBC HL, DE
    RET

MUL_S8_S8_HL:
    LD C, 0
    BIT 7, A
    JR Z, .m1
    NEG
    INC C
.m1:
    LD E, A
    LD A, B
    BIT 7, A
    JR Z, .m2
    NEG
    INC C
.m2:
    CALL MUL_U8_U8_HL
    BIT 0, C
    RET Z
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
    RET

PROJ_U_TO_PX256:
    LD C, 0
    BIT 7, H
    JR Z, .pp_p
    INC C
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pp_p:
    LD E, A
    LD A, H
    OR A
    LD A, L
    JR Z, .pp_m
    LD A, 255
.pp_m:
    CALL MUL_U8_U8_HL
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD D, H
    LD E, L
    SRL D
    RR E
    ADD HL, DE
    BIT 0, C
    JR Z, .pp_a
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pp_a:
    LD DE, 128
    ADD HL, DE
    RET

TRANSFORM_IX_TO_UZ:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A

    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    LD (TMP_1), A

    LD A, (TMP_0)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_HL
    PUSH HL
    LD A, (TMP_1)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_HL
    POP DE
    EX DE, HL
    OR A
    SBC HL, DE
    CALL ASR_HL_6
    LD (TMP_2), HL

    LD A, (TMP_0)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_HL
    PUSH HL
    LD A, (TMP_1)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_HL
    POP DE
    ADD HL, DE
    ADD HL, HL
    LD E, H
    SBC A, A
    LD D, A
    LD HL, (TMP_2)
    RET

ASR_HL_6:
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    RET

SIGN_EXT_DE:
    LD E, A
    LD D, 0
    BIT 7, E
    RET Z
    LD D, $FF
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
    LD BC, 10
    LD (HL), 0
    LDIR

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_FIRE), A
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
     JR NZ, .r2k
     LD A, 1
     LD (K_R), A

.r2k:
    LD A, 2
    CALL SNSMAT
    BIT 6, A
    JR NZ, .r3k
    LD A, 1
    LD (K_SL), A
.r3k:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r3d
    LD A, 1
    LD (K_WEAP), A
.r3d:
    BIT 1, B
    JR NZ, .r3e
    LD A, 1
    LD (K_SR), A
.r3e:
    BIT 2, B
    JR NZ, .r4k
    LD A, 1
    LD (K_SR), A
.r4k:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .r4q
    LD A, 1
    LD (K_MAP), A
.r4q:
    BIT 6, B
    JR NZ, .r4r
    LD A, 1
    LD (K_SL), A
.r4r:
    BIT 7, B
    JR NZ, .r5k
    LD A, 1
    LD (K_RST), A
.r5k:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_USE), A
.r5z:
    BIT 7, B
    RET NZ
    LD A, 1
    LD (K_FIRE), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 10
    JR Z, .ps_t
    LD A, 6
.ps_t:
    LD (SFX_TMR), A
    RET

AUDIO_UPDATE:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .au_sfx

    LD A, (MUS_STEP)
    INC A
    AND 15
    LD (MUS_STEP), A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, E1M1_RIFF_A
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    INC HL
    LD E, (HL)
    LD A, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT

    LD A, (MUS_STEP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, E1M1_RIFF_B
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    INC HL
    LD E, (HL)
    LD A, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 7
    CALL PSG_OUT

.au_sfx:
    LD A, (SFX_TMR)
    OR A
    JR Z, .sfx_off
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .s_pick
    LD A, 7
    LD E, $9C
    CALL PSG_OUT
    LD A, (SFX_TYPE)
    CP 3
    LD E, 26
    JR Z, .s_np
    CP 4
    LD E, 22
    JR Z, .s_np
    LD E, 14
.s_np:
    LD A, 6
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s_pick:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.sfx_off:
    LD A, 7
    LD E, $BC
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

E1M1_RIFF_A:
    DW 1357, 1357, 678, 1357, 1357, 761, 1357, 1357
    DW 854,  1357, 960, 1357, 1357, 906, 854,  1357
E1M1_RIFF_B:
    DW 906,  906,  453, 906,  906,  508, 906,  906
    DW 570,  906,  640, 906,  906,  604, 570,  906

INIT_THINGS:
    DB 1
    DW $074D, $0433
    DB 0, 2, 0, 0, 0, 0, 0
    DB 6
    DW $06A6, $0326
    DB 0, 1, 0, 0, 0, 0, 0
    DB 1
    DW $0680, $0B00
    DB 0, 2, 0, 0, 0, 0, 0
    DB 2
    DW $0800, $0B80
    DB 0, 5, 10, 0, 0, 0, 0
    DB 2
    DW $0380, $0A80
    DB 0, 5, 20, 0, 0, 0, 0
    DB 5
    DW $0280, $0A80
    DB 0, 1, 0, 0, 0, 0, 0
    DB 4
    DW $0180, $0A80
    DB 0, 1, 0, 0, 0, 0, 0
    DB 2
    DW $0D80, $0A80
    DB 0, 6, 16, 0, 0, 0, 0
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0

TPL_AMMO:    DB "AMMO  : 36              ", 0
TPL_HP:      DB "HEALTH: 100%            ", 0
TPL_ARMS:    DB "ARMS  : [1] [2] [3]     ", 0
TPL_ITEMS:   DB "ITEMS : 0/3             ", 0
TPL_KILLS:   DB "KILLS : 0/3             ", 0
STR_KEY_NO:  DB "KEY   : [NEED RED KEY]  ", 0
STR_KEY_RD:  DB "KEY   : [RED KEYCARD!]  ", 0
STR_CTRL:    DB "ARROWS:MOVE [A/D]:STRAFE [Z]:FIRE [X]:USE [C]:WEAP [M]:MAP  ", 0

WEAP_PTRS:   DW WP_0, WP_1, WP_2
WP_0:        DB "WEAP  : PISTOL          ", 0
WP_1:        DB "WEAP  : PUMP SHOTGUN    ", 0
WP_2:        DB "WEAP  : CHAINGUN        ", 0

SEC_NAMES:   DW SN_0, SN_1, SN_2, SN_3, SN_4, SN_5
SN_0:        DB "S0:HANGAR  (SC4 DEPTH!) ", 0
SN_1:        DB "S1:PASSAGE (SC4 DEPTH!) ", 0
SN_2:        DB "S2:NUKAGE  (SC4 DEPTH!) ", 0
SN_3:        DB "S3:FLICKER (RED KEY!)   ", 0
SN_4:        DB "S4:AIRLOCK (STEEL DOOR) ", 0
SN_5:        DB "S5:EXIT    (REACTOR!)   ", 0

MSG_PTRS:    DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8, M_9, M_10
M_0:         DB "MSX2 SC4 V3: 4-STAGE DEPTH LIGHT + 32X32 LOD! GET RED KEY!  ", 0
M_1:         DB "HEAD NORTH INTO NUKAGE HALL & WEST RED-KEY CORRIDOR!        ", 0
M_2:         DB "RED KEYCARD ACCEPTED!! AIRLOCK DOOR OPENED!!                ", 0
M_3:         DB "CYBER-IMP FRAGGED!! DOOMGUY GRINS WITH SATISFACTION!!       ", 0
M_4:         DB "NUKAGE BARREL DETONATED!! MASSIVE SPLASH BLAST!!            ", 0
M_5:         DB "E1M1 HANGAR 86 CLEARED!! MSX2 SC4 V3 COMPLETE! [R]:REPLAY   ", 0
M_6:         DB "RED KEYCARD ACQUIRED!! HEAD EAST TO UNLOCK AIRLOCK DOOR!    ", 0
M_7:         DB "ACCESS DENIED!! FIND RED KEYCARD IN WEST FLICKER CORRIDOR!  ", 0
M_8:         DB "MEDKIT ACQUIRED!! +30 HEALTH RESTORED!                      ", 0
M_9:         DB "DOOMGUY FALLEN!! PRESS [R] TO RESTART E1M1 HANGAR 86!       ", 0
M_10:        DB "SHOTGUN SHELL BOX ACQUIRED!! +16 AMMO LOADED!               ", 0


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

; ============================================================================
; PAGE 2 ($8000..$BFFF): PAGE-ALIGNED MATH LUTS + V3 DEPTH TILES & 32x32 LOD!
; ============================================================================
    ORG $8000
DATA_SIN:
    INCBIN "build/doom_msx2_sc4_v3_assets/sin256.bin"
    ORG $8100
DATA_COS:
    INCBIN "build/doom_msx2_sc4_v3_assets/cos256.bin"
    ORG $8200
DATA_DD8:
    INCBIN "build/doom_msx2_sc4_v3_assets/dd_8bit128.bin"
    ORG $8400
DATA_SQ_LO:
    INCBIN "build/doom_msx2_sc4_v3_assets/sq_lo512.bin"
    ORG $8600
DATA_SQ_HI:
    INCBIN "build/doom_msx2_sc4_v3_assets/sq_hi512.bin"
    ORG $8800
DATA_HALFH:
    INCBIN "build/doom_msx2_sc4_v3_assets/half_h256.bin"
    ORG $8900
DATA_SPR_RECIP:
    INCBIN "build/doom_msx2_sc4_v3_assets/spr_recip256.bin"
    ORG $8A00
DATA_COL_ANG32:
    INCBIN "build/doom_msx2_sc4_v3_assets/col_ang32.bin"
DATA_COS_FIX32:
    INCBIN "build/doom_msx2_sc4_v3_assets/cos_fix32.bin"
DATA_PAL32:
    INCBIN "build/doom_msx2_sc4_v3_assets/palette32.bin"
DATA_DARK_LUT16:
    INCBIN "build/doom_msx2_sc4_v3_assets/dark_lut16.bin"
DATA_MAP256:
    INCBIN "build/doom_msx2_sc4_v3_assets/e1m1_map256.bin"
DATA_FONT4:
    INCBIN "build/doom_msx2_sc4_v3_assets/font4x8.bin"
DATA_B0_PGT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank0_pgt.bin"
DATA_B0_CT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank0_ct.bin"
DATA_B1_PGT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank1_pgt.bin"
DATA_B1_CT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank1_ct.bin"
DATA_B2_FPGT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank2_frame_pgt.bin"
DATA_B2_FCT:
    INCBIN "build/doom_msx2_sc4_v3_assets/bank2_frame_ct.bin"
DATA_DG5_PGT:
    INCBIN "build/doom_msx2_sc4_v3_assets/doomguy5_pgt.bin"
DATA_DG5_CT:
    INCBIN "build/doom_msx2_sc4_v3_assets/doomguy5_ct.bin"
DATA_SPG:
    INCBIN "build/doom_msx2_sc4_v3_assets/spg_v3.bin"
DATA_SCT:
    INCBIN "build/doom_msx2_sc4_v3_assets/sct_v3.bin"
DATA_WEAP3_SPG:
    INCBIN "build/doom_msx2_sc4_v3_assets/weap3_spg.bin"
DATA_WEAP3_SCT:
    INCBIN "build/doom_msx2_sc4_v3_assets/weap3_sct.bin"
