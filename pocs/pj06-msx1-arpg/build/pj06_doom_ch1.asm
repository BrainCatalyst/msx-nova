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
; RAM MEMORY MAP ($C000..$D2FF) — HYBRID HIGH-FPS 2.5D MSX1 DOOM ENGINE!
; ============================================================================
; 12 Tile Rows x 128B active (in 12 pages $C0..$CB) = 64x48 logical -> 256x96px double-scanline!
; Fast addressing: H = $C0 + (y >> 2), L = ((x & $FE) << 1) | (y & 3)  [L in 0..127!]
RAM_FB          EQU $C000   ; $C000..$CB7F (1,536B active across 12 pages)

; Transformed Camera-Space Vertices (32 verts x 2B each)
CAM_U           EQU $CC00   ; $CC00..$CC3F (32 x s16)
CAM_Z           EQU $CC40   ; $CC40..$CC7F (32 x s16)

; Per-Column Portal Aperture & Depth Buffer (64B each, Y in 0..48!)
Y_TOP           EQU $CC80   ; $CC80..$CCBF (u8: 0..48)
Y_BOT           EQU $CCC0   ; $CCC0..$CCFF (u8: 0..48)
ZBUF            EQU $CD00   ; $CD00..$CD3F (u8: scale 2048/z, higher = closer!)

; Dynamic Sector Table in RAM (7 sectors x 8B = 56B)
RAM_SECTORS     EQU $CD40   ; $CD40..$CD77
; Portal BFS Queue (16 entries x 4B = 64B)
PORTAL_Q        EQU $CD80   ; $CD80..$CDBF

; 3D Things Table (8 things x 12B = 96B at $CE00..$CE5F):
;   +0: type (0=dead, 1=Barrel, 2=Imp, 3=Fireball, 4=RedKey)
;   +1..2: x (s16), +3..4: y (s16), +5: z_floor (s8), +6: hp, +7: timer, +8: flash, +9: vx, +10: vy, +11: sec
THING_TBL       EQU $CE00   ; $CE00..$CE5F

; Hardware Sprite Attribute Table Shadow (128B = 32 sprites x 4B)
RAM_SAT         EQU $CE80   ; $CE80..$CEFF

; Bank 2 Status Bar PNT shadow (256B = rows 16..23)
RAM_PNT         EQU $CF00   ; alias for COMMON_TAIL
RAM_PNT2        EQU $CF00   ; $CF00..$CFFF

; Engine State Variables ($D100..$D2FF)
V_FRAME         EQU $D100
G_MODE          EQU $D101   ; 0=PLAY, 1=VICTORY, 2=DEAD
MAP_MODE        EQU $D102   ; 0=3D VIEW, 1=WIREFRAME AUTOMAP!
PL_SEC          EQU $D103   ; Current player convex sector (0..6)
PL_X            EQU $D104   ; s16
PL_Y            EQU $D106   ; s16
PL_ANG          EQU $D108   ; u8 (0=North/+Y, 64=East/+X)
EYE_Z           EQU $D109   ; s8 (smoothly tracks sector.floor + 28)
CUR_SIN         EQU $D10A   ; s8
CUR_COS         EQU $D10B   ; s8

PL_HP           EQU $D10C   ; 0..100
PL_ARMOR        EQU $D10D   ; 0..100
PL_AMMO         EQU $D10E   ; 0..99
PL_WEAP         EQU $D10F   ; 0=PISTOL, 1=SHOTGUN, 2=CHAINGUN
PL_KEYS         EQU $D110   ; b0=RED KEY
PL_KILLS        EQU $D111
WALK_BOB        EQU $D112
FLASH_TMR       EQU $D113
RECOIL_TMR      EQU $D114
PAIN_TMR        EQU $D115
GRIN_TMR        EQU $D116
FACE_ID         EQU $D117   ; 0=CENTER, 1=LEFT, 2=RIGHT, 3=GRIN, 4=PAIN
OLD_FACE        EQU $D118

DOOR_STATE      EQU $D119   ; 0=CLOSED, 1=OPENING, 2=OPEN, 3=CLOSING
FLICKER_ON      EQU $D11A   ; 0=bright, 1=dim flicker
MSG_ID          EQU $D11B
HUD_DIRTY       EQU $D11C   ; b0=LeftStats, b1=RightStats, b2=MsgRow

MUS_STEP        EQU $D120
MUS_TICK        EQU $D121
SFX_TMR         EQU $D122
SFX_TYPE        EQU $D123

K_L             EQU $D130
K_R             EQU $D131
K_U             EQU $D132
K_D             EQU $D133
K_SL            EQU $D134   ; A / Q Strafe Left
K_SR            EQU $D135   ; D / E Strafe Right
K_FIRE          EQU $D136   ; Z / SPACE
K_USE           EQU $D137   ; X (Door / Switch)
K_WEAP          EQU $D138   ; C (Cycle Weapon)
K_MAP           EQU $D139   ; M (Toggle Automap)
K_RST           EQU $D13A   ; R (Restart)
OLD_USE         EQU $D13B
OLD_WEAP        EQU $D13C
OLD_MAP         EQU $D13D
OLD_RST         EQU $D13E

; Portal Renderer Working Scratch ($D150..$D1CF)
PQ_HEAD         EQU $D150
PQ_TAIL         EQU $D151
CUR_SEC         EQU $D152
CLIP_X0         EQU $D153
CLIP_X1         EQU $D154
SEC_FLR         EQU $D155   ; s8
SEC_CEIL        EQU $D156   ; s8
SEC_FCOL        EQU $D157
SEC_CCOL        EQU $D158
SEC_FLG         EQU $D159
WALL_CNT        EQU $D15A
WALL_PTR        EQU $D15C   ; 2B

W_NB            EQU $D160
W_MAT           EQU $D161
W_U0            EQU $D162   ; s16
W_Z0            EQU $D164   ; s16
W_U1            EQU $D166   ; s16
W_Z1            EQU $D168   ; s16
W_SC0           EQU $D16A   ; u8
W_SC1           EQU $D16B   ; u8
W_SX0           EQU $D16C   ; s16
W_SX1           EQU $D16E   ; s16
DRAW_X0         EQU $D170   ; u8
DRAW_X1         EQU $D171   ; u8
NB_X0           EQU $D172   ; u8
NB_X1           EQU $D173   ; u8
NB_FLR          EQU $D174   ; s8
NB_CEIL         EQU $D175   ; s8
NB_FLG          EQU $D176   ; u8

; 8.8 Fixed-Point Vertical Interpolators (logical Y = 0..48!)
YC_CUR          EQU $D178   ; s16 (8.8)
YC_STEP         EQU $D17A   ; s16 (8.8)
YF_CUR          EQU $D17C   ; s16 (8.8)
YF_STEP         EQU $D17E   ; s16 (8.8)
YNC_CUR         EQU $D180   ; s16 (8.8)
YNC_STEP        EQU $D182   ; s16 (8.8)
YNF_CUR         EQU $D184   ; s16 (8.8)
YNF_STEP        EQU $D186   ; s16 (8.8)
SC_CUR          EQU $D188   ; s16 (8.8)
SC_STEP         EQU $D18A   ; s16 (8.8)

; Span Drawer & Sprite Scratch
COL_X           EQU $D190
SPAN_Y0         EQU $D191
SPAN_Y1         EQU $D192
SPAN_CEV        EQU $D193
SPAN_COD        EQU $D194
CUR_YT          EQU $D195
CUR_YB          EQU $D196
CUR_YC          EQU $D197
CUR_YF          EQU $D198
CUR_YNC         EQU $D199
CUR_YNF         EQU $D19A
SPAN_W          EQU $D19B
ADV_N           EQU $D19C
SAT_CNT         EQU $D19D
SAT_PTR         EQU $D19E   ; 2B

SPR_SX          EQU $D1A0
SPR_SY          EQU $D1A1
SPR_SC          EQU $D1A4
SPR_P0          EQU $D1A5
SPR_P1          EQU $D1A6
SPR_C0          EQU $D1A7
SPR_C1          EQU $D1A8
WEAP_DMG        EQU $D1A9
MOVE_DX         EQU $D1AA
MOVE_DY         EQU $D1AB
TMP_0           EQU $D1B4
TMP_1           EQU $D1B5
TMP_2           EQU $D1B6
TMP_3           EQU $D1B7
NEW_X           EQU $D1B8   ; 2B
NEW_Y           EQU $D1BA   ; 2B
SAVE_SP         EQU $D1BC   ; 2B
LINE_STR        EQU $D200   ; 64B

; Page-Aligned Fast Math LUT Base High Bytes ($8000..$86FF!)
PG_SIN          EQU $80
PG_COS          EQU $81
PG_RECIP        EQU $82
PG_SQ_LO        EQU $84
PG_SQ_HI        EQU $85
PG_RECIP_W      EQU $86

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
    LD B, $E2               ; SCREEN 2 + 16x16 CRISP 1px HARDWARE SPRITES ENABLED!!
    LD C, 1
    CALL VDP_WR_REG
    LD B, $06               ; PNT = $1800
    LD C, 2
    CALL VDP_WR_REG
    LD B, $FF               ; PCT = $2000
    LD C, 3
    CALL VDP_WR_REG
    LD B, $03               ; PGT = $0000
    LD C, 4
    CALL VDP_WR_REG
    LD B, $36               ; SAT = $1B00
    LD C, 5
    CALL VDP_WR_REG
    LD B, $07               ; SGT = $3800
    LD C, 6
    CALL VDP_WR_REG
    LD B, $01               ; Black backdrop
    LD C, 7
    CALL VDP_WR_REG

    CALL INIT_CHUNKY_VDP
    CALL INIT_BANK2_STATUS_BAR
    CALL PSG_INIT
    EI

    CALL INIT_LEVEL

; ============================================================================
; MAIN LOOP — HIGH-FPS 2.5D PORTAL RENDER + CRISP 1px HW SPRITES + METAL BGM!
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    CALL READ_INPUTS
    CALL GAME_UPDATE
    CALL AUDIO_UPDATE

    LD A, (MAP_MODE)
    OR A
    JR NZ, .do_map
    CALL RENDER_DOOM_3D
    CALL RENDER_HW_SPRITES
    JR .do_blit
.do_map:
    CALL RENDER_AUTOMAP_2D
    LD A, $D0               ; Hide HW sprites during clean Wireframe Automap
    LD (RAM_SAT), A
.do_blit:
    CALL BLIT_FB_AND_SAT
    CALL UPDATE_BANK2_HUD
    JP MAIN_LOOP

; ============================================================================
; ONE-TIME VDP SETUP: PGT=$F0 15-COLOR CHUNKY + 16x16 HARDWARE SPRITES (SGT)!
; ============================================================================
INIT_CHUNKY_VDP:
    ; 1) Upload 2,048B 16x16 Hardware Sprite Sheet -> VRAM_SGT ($3800)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 2048
    CALL VDP_LDIRVM

    ; Hide SAT initially
    LD A, $D0
    LD (RAM_SAT), A
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    OUT (VDP_DATA), A

    ; 2) Fill PNT Rows 0..15 with 1-to-1 identity tiles (0..255 in Bank 0 & Bank 1!)
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    XOR A
    LD B, 0
.pn0:
    OUT (VDP_DATA), A
    INC A
    DJNZ .pn0
    XOR A
    LD B, 0
.pn1:
    OUT (VDP_DATA), A
    INC A
    DJNZ .pn1

    ; 3) Fill PGT0 ($0000..$07FF) & PGT1 ($0800..$0FFF) with $F0 (Left 4px=FG, Right 4px=BG!)
    LD HL, VRAM_PGT0
    CALL VDP_SET_WR
    LD A, $F0
    LD C, 16
.pg_o:
    LD B, 0
.pg_i:
    OUT (VDP_DATA), A
    DJNZ .pg_i
    DEC C
    JR NZ, .pg_o

    ; 4) Paint sleek DOOM Bezel on Rows 0..1 ($2000..$21FF) & Rows 14..15 ($2E00..$2FFF)
    LD HL, VRAM_PCT0
    CALL VDP_SET_WR
    LD C, 2
    CALL FILL_BEZEL_256
    LD HL, VRAM_PCT1 + $0600
    CALL VDP_SET_WR
    LD C, 2
    CALL FILL_BEZEL_256
    RET

FILL_BEZEL_256:
.fb_o:
    LD B, 0
.fb_i:
    LD A, B
    AND 7
    CP 6
    LD A, $11
    JR C, .fb_w
    CP 6
    LD A, $44
    JR Z, .fb_w
    LD A, $EE
.fb_w:
    OUT (VDP_DATA), A
    DJNZ .fb_i
    DEC C
    JR NZ, .fb_o
    RET

; ============================================================================
; ONE-TIME BANK 2 ICONIC DOOM STATUS BAR (MONOCHROME STIPPLE DOOMGUY + 4x8 HUD)
; ============================================================================
INIT_BANK2_STATUS_BAR:
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 640
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 640
    CALL VDP_LDIRVM

    LD HL, RAM_PNT2
    LD DE, RAM_PNT2 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    LD HL, RAM_PNT2
    LD B, 32
.r16:
    LD (HL), 1
    INC HL
    DJNZ .r16

    LD HL, RAM_PNT2 + 1*32 + 13
    LD DE, 32
    LD B, 5
.dv1:
    LD (HL), 3
    ADD HL, DE
    DJNZ .dv1
    LD HL, RAM_PNT2 + 1*32 + 18
    LD B, 5
.dv2:
    LD (HL), 3
    ADD HL, DE
    DJNZ .dv2

    ; Left Stats 4x8 Dynamic Slots (Cols 1..12)
    LD HL, RAM_PNT2 + 1*32 + 1
    LD A, 80
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 2*32 + 1
    LD A, 92
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 3*32 + 1
    LD A, 104
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 4*32 + 1
    LD A, 116
    LD B, 12
    CALL FILL_SEQ_PNT

    ; Right Stats 4x8 Dynamic Slots (Cols 19..30)
    LD HL, RAM_PNT2 + 1*32 + 19
    LD A, 128
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 2*32 + 19
    LD A, 140
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 3*32 + 19
    LD A, 152
    LD B, 12
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 4*32 + 19
    LD A, 164
    LD B, 12
    CALL FILL_SEQ_PNT

    ; Row 22 Message & Row 23 Controls
    LD HL, RAM_PNT2 + 6*32 + 1
    LD A, 176
    LD B, 30
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 7*32 + 1
    LD A, 206
    LD B, 30
    CALL FILL_SEQ_PNT

    ; Color Bank 2 Dynamic Text Rows
    LD D, 80
    LD B, 12
    LD A, $81
    CALL FILL_PCT2_RUN
    LD D, 92
    LD B, 12
    LD A, $31
    CALL FILL_PCT2_RUN
    LD D, 104
    LD B, 12
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 116
    LD B, 12
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 128
    LD B, 12
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 140
    LD B, 12
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 152
    LD B, 12
    LD A, $91
    CALL FILL_PCT2_RUN
    LD D, 164
    LD B, 12
    LD A, $E1
    CALL FILL_PCT2_RUN
    LD D, 176
    LD B, 30
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 206
    LD B, 30
    LD A, $71
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 206
    CALL STREAM_STR4_VRAM

    XOR A
    CALL STAMP_FACE_PNT2
    CALL BLIT_PNT2
    RET

STAMP_FACE_PNT2:
    LD (OLD_FACE), A
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, 16
    LD HL, RAM_PNT2 + 1*32 + 14
    LD DE, 29
    LD C, 4
.sf_r:
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    INC HL
    ADD HL, DE
    DEC C
    JR NZ, .sf_r
    RET

BLIT_PNT2:
    DI
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    LD HL, RAM_PNT2
    LD C, VDP_DATA
    LD B, 0
    OTIR
    EI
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

STREAM_STR4_VRAM:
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

; ============================================================================
; INIT LEVEL — E1M1: HANGAR 86
; ============================================================================
INIT_LEVEL:
    LD HL, DATA_SECTORS
    LD DE, RAM_SECTORS
    LD BC, 56
    LDIR
    LD HL, INIT_THINGS
    LD DE, THING_TBL
    LD BC, 96
    LDIR

    XOR A
    LD (G_MODE), A
    LD (MAP_MODE), A
    LD (PL_SEC), A
    LD (PL_KEYS), A
    LD (PL_KILLS), A
    LD (WALK_BOB), A
    LD (FLASH_TMR), A
    LD (RECOIL_TMR), A
    LD (PAIN_TMR), A
    LD (GRIN_TMR), A
    LD (FACE_ID), A
    LD (DOOR_STATE), A
    LD (FLICKER_ON), A
    LD (MSG_ID), A
    LD (MUS_STEP), A
    LD (MUS_TICK), A
    LD (SFX_TMR), A

    LD HL, 10
    LD (PL_X), HL
    LD HL, -18
    LD (PL_Y), HL
    LD A, 240
    LD (PL_ANG), A
    LD A, 28
    LD (EYE_Z), A
    LD A, 100
    LD (PL_HP), A
    LD A, 50
    LD (PL_ARMOR), A
    LD A, 48
    LD (PL_AMMO), A
    LD A, 1                 ; Start with Iconic PUMP SHOTGUN!
    LD (PL_WEAP), A

    LD A, $07
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; GAME UPDATE — MOVEMENT, AIRTIGHT RADIUS COLLISION + WALL SLIDE, COMBAT & AI!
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
    LD A, (V_FRAME)
    AND 15
    CP 2
    JR Z, .fl_on
    CP 5
    JR Z, .fl_on
    CP 11
    JR Z, .fl_on
    XOR A
    JR .fl_st
.fl_on:
    LD A, 1
.fl_st:
    LD (FLICKER_ON), A

    ; Update Sliding Airlock Door (Sector 4 ceil -24 <-> +24)
    LD A, (DOOR_STATE)
    CP 1
    JR NZ, .dr_c
    LD A, (RAM_SECTORS + 4*8 + 1)
    ADD A, 4
    CP 24
    JR C, .dr_w
    LD A, 24
    LD (RAM_SECTORS + 4*8 + 1), A
    LD A, 2
    LD (DOOR_STATE), A
    JR .dr_done
.dr_w:
    LD (RAM_SECTORS + 4*8 + 1), A
    JR .dr_done
.dr_c:
    CP 3
    JR NZ, .dr_done
    LD A, (RAM_SECTORS + 4*8 + 1)
    SUB 4
    CP $E8
    JR NC, .dr_w2
    LD A, $E8
    LD (RAM_SECTORS + 4*8 + 1), A
    XOR A
    LD (DOOR_STATE), A
    JR .dr_done
.dr_w2:
    LD (RAM_SECTORS + 4*8 + 1), A
.dr_done:

    ; Smoothly track EYE_Z -> current sector floor + 28
    LD A, (PL_SEC)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_SECTORS
    ADD HL, DE
    LD A, (HL)
    ADD A, 28
    LD B, A
    LD A, (EYE_Z)
    CP B
    JR Z, .ez_ok
    LD C, A
    LD A, B
    SUB C
    BIT 7, A
    JR NZ, .ez_dn
    LD A, C
    ADD A, 2
    LD (EYE_Z), A
    JR .ez_ok
.ez_dn:
    LD A, C
    SUB 2
    LD (EYE_Z), A
.ez_ok:

    ; Turning [LEFT / RIGHT]
    LD A, (K_L)
    OR A
    JR Z, .tr_r
    LD A, (PL_ANG)
    SUB 6
    LD (PL_ANG), A
    JR .mv_go
.tr_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_go
    LD A, (PL_ANG)
    ADD A, 6
    LD (PL_ANG), A

.mv_go:
    ; Page-aligned sin/cos fetch!
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    LD BC, 0                ; B=dx, C=dy
    LD A, (K_U)
    OR A
    JR Z, .mv_bk
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    SRA A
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
    SRA A
    SRA A
    SRA A
    NEG
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    SRA A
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
    SRA A
    SRA A
    SRA A
    NEG
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A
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
    SRA A
    SRA A
    SRA A
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A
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
    LD HL, HUD_DIRTY
    SET 0, (HL)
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

; ============================================================================
; AIRTIGHT COLLISION ENGINE: SOLID-WALL RADIUS (R>=6) + 45-DEG SLIDE + BARRELS
; ============================================================================
; Try full (B=dx, C=dy); if blocked, smoothly slide along X-only, then Y-only!
MOVE_WITH_SLIDE_BC:
    LD A, B
    LD (MOVE_DX), A
    LD A, C
    LD (MOVE_DY), A
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z                   ; Full move succeeded!
    ; Slide X-only
    LD A, (MOVE_DX)
    OR A
    JR Z, .sl_y
    LD B, A
    LD C, 0
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z
.sl_y:
    ; Slide Y-only
    LD A, (MOVE_DY)
    OR A
    RET Z
    LD B, 0
    LD C, A
    JP TRY_MOVE_PLAYER_BC

; Try moving by (B=dx, C=dy). Returns A=0 if moved, A=1 if blocked!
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

    ; 1) Block walking through solid Barrels (type 1) or living Imps (type 2) within +-7 units!
    CALL CHECK_SOLID_THINGS
    OR A
    RET NZ                  ; Blocked by solid barrel or demon!

    ; 2) Check if (NEW_X, NEW_Y) is safely inside PL_SEC (with R>=6 margin on ALL solid walls!)
    LD A, (PL_SEC)
    CALL CHECK_POINT_SAFE_IN_SEC
    OR A
    JR Z, .tm_ok

    ; 3) Outside PL_SEC (or crossed a portal): test EVERY walkable open neighbor sector!
    LD A, (PL_SEC)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_SECTORS + 5
    ADD HL, DE
    LD A, (HL)              ; wall_start
    INC HL
    LD B, (HL)              ; wall_count
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, DATA_WALLS
    ADD HL, DE
.nb_l:
    PUSH BC
    PUSH HL
    INC HL
    INC HL
    LD A, (HL)              ; neighbor sector id
    CP 255
    JR Z, .nb_nx
    CP 6                    ; Waist-high Outdoor Courtyard Window — solid barrier!
    JR Z, .nb_nx
    LD C, A                 ; save neighbor id in C
    ; Check door clearance (ceil - floor >= 24)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, RAM_SECTORS
    ADD IX, DE
    LD A, (IX+1)
    SUB (IX+0)
    CP 24
    JR C, .nb_nx            ; Closed airlock door!
    ; Verify (NEW_X, NEW_Y) is safely inside neighbor C (with R>=6 margin on C's solid walls too!)
    LD A, C
    PUSH BC
    CALL CHECK_POINT_SAFE_IN_SEC
    POP BC
    OR A
    JR NZ, .nb_nx
    ; Clean transition into Neighbor Sector C! (Read C BEFORE POP BC!)
    LD A, C
    LD (PL_SEC), A
    POP HL
    POP BC
    LD HL, HUD_DIRTY
    SET 1, (HL)
    JR .tm_ok
.nb_nx:
    POP HL
    POP BC
    LD DE, 4
    ADD HL, DE
    DJNZ .nb_l
    LD A, 1                 ; Blocked!
    RET

.tm_ok:
    LD HL, (NEW_X)
    LD (PL_X), HL
    LD HL, (NEW_Y)
    LD (PL_Y), HL
    XOR A                   ; Success!
    RET

; Check if (NEW_X, NEW_Y) collides with any live Barrel (1) or Imp (2) within +-7 units -> A=1 if blocked!
CHECK_SOLID_THINGS:
    LD IX, THING_TBL
    LD B, 8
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
    CP 7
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
    CP 7
    JR NC, .cs_n
    LD A, 1                 ; Blocked by Barrel / Imp!
    RET
.cs_n:
    LD DE, 12
    ADD IX, DE
    DJNZ .cs_l
    XOR A
    RET

; Airtight convex sector test for (NEW_X, NEW_Y) in sector A:
;   - Open walkable portal edges: cross <= 0 (effortless doorway crossing!)
;   - Solid walls (nb==255, nb==6 window, or closed door): cross + (|edx|+|edy|)*3 <= 0 (strict R>=6 clearance!)
; Returns A=0 if safe/inside, A=1 if outside or too close to a solid wall!
CHECK_POINT_SAFE_IN_SEC:
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_SECTORS + 5
    ADD HL, DE
    LD A, (HL)
    INC HL
    LD B, (HL)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, DATA_WALLS
    ADD IX, DE
.cp_l:
    PUSH BC
    LD A, (IX+0)
    CALL GET_VERT_HL_DE     ; HL=x0, DE=y0
    PUSH HL
    PUSH DE
    LD A, (IX+1)
    CALL GET_VERT_HL_DE     ; HL=x1, DE=y1
    ; edy = (y1 - y0) >> 1
    POP BC                  ; BC = y0
    EX DE, HL               ; DE=x1, HL=y1
    OR A
    SBC HL, BC
    SRA H
    RR L
    LD A, L
    LD (TMP_1), A
    ; edx = (x1 - x0) >> 1
    POP HL                  ; HL = x0
    PUSH BC                 ; save y0
    PUSH HL                 ; save x0
    EX DE, HL               ; HL=x1, DE=x0
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A
    ; pdx = (NEW_X - x0) >> 1
    POP DE
    LD HL, (NEW_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_2), A
    ; pdy = (NEW_Y - y0) >> 1
    POP DE
    LD HL, (NEW_Y)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_3), A

    ; cross = edx*pdy - edy*pdx (strictly negative inside clockwise polygon!)
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_3)
    CALL MUL_S8_S8_HL
    PUSH HL
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_2)
    CALL MUL_S8_S8_HL
    POP DE
    EX DE, HL
    OR A
    SBC HL, DE              ; HL = cross!

    ; Determine if edge IX is SOLID (nb==255, nb==6 window, or closed door) vs OPEN PORTAL!
    LD A, (IX+2)
    CP 255
    JR Z, .cp_sol
    CP 6
    JR Z, .cp_sol
    ; Check if neighbor sector door is closed (ceil - floor < 24)
    PUSH HL
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IY, RAM_SECTORS
    ADD IY, DE
    LD A, (IY+1)
    SUB (IY+0)
    POP HL
    CP 24
    JR C, .cp_sol

    ; Open walkable portal: require cross <= 0!
    POP BC
    BIT 7, H
    JR NZ, .cp_ok
    LD A, H
    OR L
    JR NZ, .cp_out
    JR .cp_ok

.cp_sol:
    ; Segment-bounded solid wall margin: only apply R>=6 margin if point lies near this segment!
    ; Check pdx in [min(0,edx)-3 .. max(0,edx)+3] and pdy in [min(0,edy)-3 .. max(0,edy)+3]
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_2)
    CALL IN_SEG_RANGE_S8
    JR C, .cp_nom
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_3)
    CALL IN_SEG_RANGE_S8
    JR C, .cp_nom
    ; Inside solid segment bbox -> enforce strict R >= 6 world units clearance!
    LD A, (TMP_0)
    BIT 7, A
    JR Z, .ma_x
    NEG
.ma_x:
    LD E, A
    LD A, (TMP_1)
    BIT 7, A
    JR Z, .ma_y
    NEG
.ma_y:
    ADD A, E                ; A = |edx| + |edy|
    LD E, A
    LD D, 0
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
.cp_nom:
    POP BC
    BIT 7, H
    JR NZ, .cp_ok
    LD A, H
    OR L
    JR NZ, .cp_out
.cp_ok:
    LD DE, 4
    ADD IX, DE
    DEC B
    JP NZ, .cp_l
    XOR A                   ; Safe & inside!
    RET
.cp_out:
    LD A, 1                 ; Blocked!
    RET

; Helper: Check if signed A is within [min(0, signed B)-3 .. max(0, signed B)+3]
; Returns Carry=0 if inside range, Carry=1 if outside!
IN_SEG_RANGE_S8:
    ; If B < 0: negate both A and B so B >= 0!
    BIT 7, B
    JR Z, .isr_p
    NEG
    LD E, A
    LD A, B
    NEG
    LD B, A
    LD A, E
.isr_p:
    ; Now B >= 0! Require -3 <= A <= B + 3 -> equivalently (A + 3) unsigned <= B + 6!
    ADD A, 3
    LD E, A
    LD A, B
    ADD A, 6
    CP E                    ; Carry set iff (B+6) < (A+3) (outside!)
    RET

GET_VERT_HL_DE:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_VERTS + 1
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    PUSH DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    POP HL
    RET

; [X] USE Action: Open/Close Airlock Door (S4) OR Flip Exit Switch (S5)!
TRY_USE_ACTION:
    LD A, (PL_SEC)
    CP 5
    JR NZ, .tu_dr
    LD A, 1
    LD (G_MODE), A
    LD A, 5
    LD (MSG_ID), A
    LD A, 30
    LD (GRIN_TMR), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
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
    LD HL, HUD_DIRTY
    SET 2, (HL)
    RET
.tu_do:
    LD A, (DOOR_STATE)
    OR A
    JR Z, .dr_op
    CP 2
    RET NZ
    LD A, 3
    LD (DOOR_STATE), A
    LD A, 3
    CALL PLAY_SFX
    RET
.dr_op:
    LD A, 1
    LD (DOOR_STATE), A
    LD A, 2
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    LD A, 3
    CALL PLAY_SFX
    RET

; Fire Active Weapon (fixed WEAP_DMG variable so TRANSFORM_IX_TO_UZ never clobbers damage!)
FIRE_WEAPON:
    LD HL, PL_AMMO
    DEC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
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
    JR .fw_sfx
.fw_sg:
    LD A, 10
    LD (RECOIL_TMR), A
    LD A, 5                 ; Heavy Pump Shotgun 5 dmg!
    LD (WEAP_DMG), A
    JR .fw_sfx
.fw_cg:
    LD A, 3
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
.fw_sfx:
    LD A, 2
    CALL PLAY_SFX

    LD IX, THING_TBL
    LD B, 8
.fh_l:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JR Z, .fh_chk
    CP 2
    JR NZ, .fh_nx
.fh_chk:
    CALL TRANSFORM_IX_TO_UZ ; HL=u, DE=z
    BIT 7, D
    JR NZ, .fh_nx
    LD A, D
    OR A
    JR NZ, .fh_nx
    LD A, E
    CP 5
    JR C, .fh_nx
    ; Check |u| * 2 < z (within central aiming cone!)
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
    JR NZ, .fh_nx
    LD A, L
    ADD A, A
    CP E
    JR NC, .fh_nx
    ; HIT!!
    LD (IX+8), 5
    LD A, (WEAP_DMG)
    LD C, A
    LD A, (IX+6)
    SUB C
    JR C, .fh_kill
    JR Z, .fh_kill
    LD (IX+6), A
    JR .fh_nx
.fh_kill:
    LD A, (IX+0)
    LD (IX+0), 0
    CP 1
    JR Z, .fh_boom
    LD HL, PL_KILLS
    INC (HL)
    LD A, 18
    LD (GRIN_TMR), A
    LD A, 3
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    SET 2, (HL)
    LD A, 4
    CALL PLAY_SFX
    JR .fh_nx
.fh_boom:
    LD A, 4
    LD (MSG_ID), A
    LD A, 22
    LD (GRIN_TMR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    SET 2, (HL)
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

SPLASH_BLAST_FROM_IX:
    LD IY, THING_TBL
    LD B, 8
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
    LD A, L
    BIT 7, H
    JR Z, .sb_x
    NEG
.sb_x:
    CP 54
    JR NC, .sb_n
    LD L, (IY+3)
    LD H, (IY+4)
    LD E, (IX+3)
    LD D, (IX+4)
    OR A
    SBC HL, DE
    LD A, L
    BIT 7, H
    JR Z, .sb_y
    NEG
.sb_y:
    CP 54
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
    LD B, 8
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
    JP .ut_n

.ai_imp:
    INC (IX+7)
    LD A, (IX+7)
    CP 36
    JP C, .ut_n
    LD (IX+7), 0
    LD A, (THING_TBL + 6*12)
    OR A
    JP NZ, .ut_n
    LD IY, THING_TBL + 6*12
    LD (IY+0), 3
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD A, (IX+5)
    ADD A, 12
    LD (IY+5), A
    LD (IY+7), 24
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
    CALL CHECK_NEAR_PLAYER_14
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 12
    LD (PAIN_TMR), A
    LD A, (PL_HP)
    SUB 8
    JR C, .pl_dead
    JR Z, .pl_dead
    LD (PL_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    JP .ut_n
.pl_dead:
    XOR A
    LD (PL_HP), A
    LD A, 2
    LD (G_MODE), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    JP .ut_n
.fb_die:
    LD (IX+0), 0
    JP .ut_n

.ai_key:
    CALL CHECK_NEAR_PLAYER_14
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 1
    LD (PL_KEYS), A
    LD A, 20
    LD (GRIN_TMR), A
    LD A, 6
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    SET 2, (HL)
    LD A, 1
    CALL PLAY_SFX
.ut_n:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .ut_l
    RET

CHECK_NEAR_PLAYER_14:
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
    CP 14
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
    CP 14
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
    AND 63
    CP 20
    JR C, .uf_c
    CP 36
    JR C, .uf_l
    CP 50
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
; HIGH-FPS 2.5D SECTOR-PORTAL ENGINE (64x48 DOUBLE-SCANLINE -> 256x96px!)
; ============================================================================
RENDER_DOOM_3D:
    ; 1) Ultra-fast 12-page Stack Clear (12 x 128B = 1,536B in ~11,500T!!)
    DI
    LD (SAVE_SP), SP
    LD DE, 0
    LD HL, RAM_FB + 128
    LD C, 12
.clr_pg:
    LD SP, HL
    LD B, 8                 ; 8 x 8 PUSH DE = 64 words = 128B!
.clr_in:
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    DJNZ .clr_in
    INC H                   ; next page ($C0..$CB)
    DEC C
    JR NZ, .clr_pg
    LD SP, (SAVE_SP)
    EI

    ; 2) Reset Y_TOP=0, Y_BOT=48, ZBUF=0 across all 32 full-byte checkerboard columns!
    LD HL, Y_TOP
    LD DE, Y_TOP + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, Y_BOT
    LD DE, Y_BOT + 1
    LD BC, 31
    LD (HL), 48
    LDIR
    LD HL, ZBUF
    LD DE, ZBUF + 1
    LD BC, 31
    LD (HL), 0
    LDIR

    ; 3) Transform all 32 vertices using Quarter-Square LUT Multiply!
    CALL TRANSFORM_ALL_VERTS

    ; 4) Portal BFS Queue starting with (PL_SEC, 0, 31)
    XOR A
    LD (PQ_HEAD), A
    LD A, 1
    LD (PQ_TAIL), A
    LD A, (PL_SEC)
    LD (PORTAL_Q + 0), A
    XOR A
    LD (PORTAL_Q + 1), A
    LD A, 31
    LD (PORTAL_Q + 2), A

.pq_loop:
    LD A, (PQ_HEAD)
    LD HL, PQ_TAIL
    CP (HL)
    RET Z
    LD B, A
    INC A
    LD (PQ_HEAD), A
    LD A, B
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PORTAL_Q
    ADD HL, DE
    LD A, (HL)
    LD (CUR_SEC), A
    INC HL
    LD A, (HL)
    LD (CLIP_X0), A
    INC HL
    LD A, (HL)
    LD (CLIP_X1), A

    CALL RENDER_ONE_SECTOR
    JR .pq_loop

; Transform all 32 vertices -> CAM_U[i], CAM_Z[i]
TRANSFORM_ALL_VERTS:
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    LD A, (DATA_VERTS)
    LD B, A
    LD IX, DATA_VERTS + 1
    LD IY, CAM_U
.tv_l:
    PUSH BC
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A
    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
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
    LD (IY+0), L
    LD (IY+1), H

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
    CALL ASR_HL_6
    LD (IY+64), L
    LD (IY+65), H

    LD DE, 4
    ADD IX, DE
    INC IY
    INC IY
    POP BC
    DJNZ .tv_l
    RET

RENDER_ONE_SECTOR:
    LD A, (CUR_SEC)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, RAM_SECTORS
    ADD IX, DE
    LD A, (IX+0)
    LD (SEC_FLR), A
    LD A, (IX+1)
    LD (SEC_CEIL), A
    LD A, (IX+2)
    LD (SEC_FCOL), A
    LD A, (IX+3)
    LD (SEC_CCOL), A
    LD A, (IX+4)
    LD (SEC_FLG), A
    LD A, (IX+5)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_WALLS
    ADD HL, DE
    LD (WALL_PTR), HL
    LD A, (IX+6)
    LD (WALL_CNT), A

.rw_loop:
    LD HL, (WALL_PTR)
    LD A, (HL)
    INC HL
    LD B, (HL)
    INC HL
    LD C, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD (WALL_PTR), HL
    LD E, A
    LD A, C
    LD (W_NB), A
    LD A, D
    LD (W_MAT), A

    PUSH BC
    LD A, E
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CAM_U
    ADD HL, DE
    LD A, (HL)
    LD (W_U0), A
    INC HL
    LD A, (HL)
    LD (W_U0+1), A
    LD HL, CAM_Z
    ADD HL, DE
    LD A, (HL)
    LD (W_Z0), A
    INC HL
    LD A, (HL)
    LD (W_Z0+1), A
    POP BC

    LD A, B
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CAM_U
    ADD HL, DE
    LD A, (HL)
    LD (W_U1), A
    INC HL
    LD A, (HL)
    LD (W_U1+1), A
    LD HL, CAM_Z
    ADD HL, DE
    LD A, (HL)
    LD (W_Z1), A
    INC HL
    LD A, (HL)
    LD (W_Z1+1), A

    CALL DRAW_CLIPPED_WALL

    LD HL, WALL_CNT
    DEC (HL)
    JP NZ, .rw_loop
    RET

; Near-plane clip (z >= 1) + zero-black-frame near-portal passthrough + 64x48 renderer!
DRAW_CLIPPED_WALL:
    LD HL, (W_Z0)
    LD DE, 1
    CALL CMP_S16_HL_DE
    JR C, .z0_beh
    LD HL, (W_Z1)
    LD DE, 1
    CALL CMP_S16_HL_DE
    JR NC, .clip_done
    CALL CLIP_RIGHT_NEAR
    JR .clip_done
.z0_beh:
    LD HL, (W_Z1)
    LD DE, 1
    CALL CMP_S16_HL_DE
    JR NC, .z0_cl
    ; Both z0,z1 < 1: if 2-sided portal right at nose (z>=-3, u0<0<=u1), passthrough!
    LD A, (W_NB)
    CP 255
    RET Z
    LD HL, (W_Z0)
    LD DE, $FFFD
    CALL CMP_S16_HL_DE
    RET C
    LD HL, (W_Z1)
    LD DE, $FFFD
    CALL CMP_S16_HL_DE
    RET C
    LD A, (W_U0 + 1)
    BIT 7, A
    RET Z
    LD A, (W_U1 + 1)
    BIT 7, A
    RET NZ
    LD A, (CLIP_X0)
    LD (NB_X0), A
    LD A, (CLIP_X1)
    LD (NB_X1), A
    JP .enq_ok
.z0_cl:
    CALL CLIP_LEFT_NEAR

.clip_done:
    LD HL, (W_Z0)
    CALL GET_RECIP_HL
    LD (W_SC0), A
    LD HL, (W_Z1)
    CALL GET_RECIP_HL
    LD (W_SC1), A

    LD HL, (W_U0)
    LD A, (W_SC0)
    CALL PROJ_U_TO_SX
    LD (W_SX0), HL
    LD HL, (W_U1)
    LD A, (W_SC1)
    CALL PROJ_U_TO_SX
    LD (W_SX1), HL

    LD HL, (W_SX0)
    LD DE, (W_SX1)
    CALL CMP_S16_HL_DE
    RET NC

    LD A, (CLIP_X0)
    LD E, A
    LD D, 0
    LD HL, (W_SX1)
    CALL CMP_S16_HL_DE
    RET C
    RET Z
    LD A, (CLIP_X1)
    LD E, A
    LD D, 0
    LD HL, (W_SX0)
    EX DE, HL
    CALL CMP_S16_HL_DE
    RET C

    LD A, (CLIP_X0)
    LD E, A
    LD D, 0
    LD HL, (W_SX0)
    CALL CMP_S16_HL_DE
    JR C, .dx0_c
    LD A, L
    JR .dx0_s
.dx0_c:
    LD A, (CLIP_X0)
.dx0_s:
    LD (DRAW_X0), A

    LD HL, (W_SX1)
    DEC HL
    LD A, (CLIP_X1)
    LD E, A
    LD D, 0
    CALL CMP_S16_HL_DE
    JR C, .dx1_w
    LD A, (CLIP_X1)
    JR .dx1_s
.dx1_w:
    LD A, L
.dx1_s:
    LD (DRAW_X1), A
    LD HL, DRAW_X0
    CP (HL)
    RET C

    LD HL, (W_SX1)
    LD DE, (W_SX0)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .sw_ok
    LD L, 255
.sw_ok:
    LD A, L
    OR A
    RET Z
    LD (SPAN_W), A

    LD A, (DRAW_X0)
    LD L, A
    LD H, 0
    LD DE, (W_SX0)
    OR A
    SBC HL, DE
    LD A, L
    LD (ADV_N), A

    ; Setup division-free 8.8 Interpolators (Y in 0..48!)
    LD A, (SEC_CEIL)
    LD IX, YC_CUR
    CALL SETUP_Y_INTERP
    LD A, (SEC_FLR)
    LD IX, YF_CUR
    CALL SETUP_Y_INTERP

    LD A, (W_SC0)
    LD L, A
    LD H, 0
    LD A, (W_SC1)
    LD E, A
    LD D, 0
    LD IX, SC_CUR
    CALL SETUP_S16_INTERP

    LD A, (W_NB)
    CP 255
    JR Z, .prep_sw
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, RAM_SECTORS
    ADD HL, DE
    LD A, (HL)
    LD (NB_FLR), A
    INC HL
    LD A, (HL)
    LD (NB_CEIL), A
    INC HL
    INC HL
    INC HL
    LD A, (HL)
    LD (NB_FLG), A
    LD A, (NB_CEIL)
    LD IX, YNC_CUR
    CALL SETUP_Y_INTERP
    LD A, (NB_FLR)
    LD IX, YNF_CUR
    CALL SETUP_Y_INTERP
    LD A, 32
    LD (NB_X0), A
    XOR A
    LD (NB_X1), A

.prep_sw:
    LD A, (DRAW_X0)
    LD (COL_X), A

.col_loop:
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, Y_TOP
    ADD HL, DE
    LD A, (HL)
    LD (CUR_YT), A
    LD HL, Y_BOT
    ADD HL, DE
    LD A, (HL)
    LD (CUR_YB), A
    LD HL, CUR_YT
    CP (HL)
    JP C, .col_step
    JP Z, .col_step

    ; Clamp YC_CUR & YF_CUR integer parts to 0..48!
    LD HL, (YC_CUR)
    CALL CLAMP_Y_48
    LD (CUR_YC), A
    LD HL, (YF_CUR)
    CALL CLAMP_Y_48
    LD (CUR_YF), A

    ; 1) Ceiling (or Sky if SEC_FLG & 1!)
    LD A, (CUR_YT)
    LD (SPAN_Y0), A
    LD A, (CUR_YC)
    LD HL, CUR_YB
    CP (HL)
    JR C, .c_y1
    LD A, (HL)
.c_y1:
    LD (SPAN_Y1), A
    LD A, (SEC_FLG)
    BIT 0, A
    JR NZ, .c_sky
    LD A, (SEC_CCOL)
    LD B, A
    CALL APPLY_FLICKER_B
    LD A, B
    CALL DRAW_SPAN_SOLID_A
    JR .dr_flr
.c_sky:
    CALL DRAW_SKY_SPAN

.dr_flr:
    ; 2) Floor
    LD A, (CUR_YF)
    LD HL, CUR_YT
    CP (HL)
    JR NC, .f_y0
    LD A, (HL)
.f_y0:
    LD (SPAN_Y0), A
    LD A, (CUR_YB)
    LD (SPAN_Y1), A
    LD A, (SEC_FCOL)
    LD B, A
    CALL APPLY_FLICKER_B
    LD A, (SEC_FLG)
    BIT 3, A
    JR Z, .f_sol
    LD A, 2
    LD C, 3
    CALL DRAW_SPAN_PAIR_AC
    JR .dr_wall
.f_sol:
    LD A, B
    CALL DRAW_SPAN_SOLID_A

.dr_wall:
    CALL COMPUTE_WALL_COLORS

    LD A, (W_NB)
    CP 255
    JR NZ, .dr_portal

    ; --- 1-SIDED SOLID WALL ---
    LD A, (CUR_YC)
    LD HL, CUR_YT
    CP (HL)
    JR NC, .w_y0
    LD A, (HL)
.w_y0:
    LD (SPAN_Y0), A
    LD A, (CUR_YF)
    LD HL, CUR_YB
    CP (HL)
    JR C, .w_y1
    LD A, (HL)
.w_y1:
    LD (SPAN_Y1), A
    CALL DRAW_SPAN_SHADED

    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, Y_TOP
    ADD HL, DE
    LD A, (CUR_YB)
    LD (HL), A
    LD HL, ZBUF
    ADD HL, DE
    LD A, (SC_CUR + 1)
    LD (HL), A
    JP .col_step

    ; --- 2-SIDED PORTAL (WINDOW / DOOR / STAIR STEP!) ---
.dr_portal:
    LD HL, (YNC_CUR)
    CALL CLAMP_Y_48
    LD (CUR_YNC), A
    LD HL, (YNF_CUR)
    CALL CLAMP_Y_48
    LD (CUR_YNF), A

    ; Upper Wall Step / Sliding Door Panel (OR Open Blue Sky if neighbor has SKY_CEIL!)
    LD A, (CUR_YC)
    LD HL, CUR_YT
    CP (HL)
    JR NC, .pu_0
    LD A, (HL)
.pu_0:
    LD (SPAN_Y0), A
    LD A, (CUR_YNC)
    LD HL, CUR_YB
    CP (HL)
    JR C, .pu_1
    LD A, (HL)
.pu_1:
    LD (SPAN_Y1), A
    LD A, (NB_FLG)
    BIT 0, A
    JR NZ, .pu_sky
    CALL DRAW_SPAN_SHADED
    JR .pu_dn
.pu_sky:
    CALL DRAW_SKY_SPAN
.pu_dn:

    ; Lower Wall Step / Stair Riser / Window Sill
    LD A, (CUR_YNF)
    LD HL, CUR_YT
    CP (HL)
    JR NC, .pl_0
    LD A, (HL)
.pl_0:
    LD (SPAN_Y0), A
    LD A, (CUR_YF)
    LD HL, CUR_YB
    CP (HL)
    JR C, .pl_1
    LD A, (HL)
.pl_1:
    LD (SPAN_Y1), A
    CALL DRAW_SPAN_SHADED

    ; Shrink open portal window
    LD A, (CUR_YT)
    LD HL, CUR_YC
    CP (HL)
    JR NC, .ny1
    LD A, (HL)
.ny1:
    LD HL, CUR_YNC
    CP (HL)
    JR NC, .ny2
    LD A, (HL)
.ny2:
    LD B, A

    LD A, (CUR_YB)
    LD HL, CUR_YF
    CP (HL)
    JR C, .nb1
    LD A, (HL)
.nb1:
    LD HL, CUR_YNF
    CP (HL)
    JR C, .nb2
    LD A, (HL)
.nb2:
    LD C, A

    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, Y_TOP
    ADD HL, DE
    LD (HL), B
    LD HL, Y_BOT
    ADD HL, DE
    LD (HL), C

    LD A, B
    CP C
    JR NC, .pt_closed
    LD A, (COL_X)
    LD HL, NB_X0
    CP (HL)
    JR NC, .nx1
    LD (HL), A
.nx1:
    LD HL, NB_X1
    CP (HL)
    JR C, .col_step
    LD (HL), A
    JR .col_step
.pt_closed:
    LD HL, ZBUF
    ADD HL, DE
    LD A, (SC_CUR + 1)
    LD (HL), A

.col_step:
    LD HL, (YC_CUR)
    LD DE, (YC_STEP)
    ADD HL, DE
    LD (YC_CUR), HL
    LD HL, (YF_CUR)
    LD DE, (YF_STEP)
    ADD HL, DE
    LD (YF_CUR), HL
    LD HL, (SC_CUR)
    LD DE, (SC_STEP)
    ADD HL, DE
    LD (SC_CUR), HL

    LD A, (W_NB)
    CP 255
    JR Z, .cs_nx
    LD HL, (YNC_CUR)
    LD DE, (YNC_STEP)
    ADD HL, DE
    LD (YNC_CUR), HL
    LD HL, (YNF_CUR)
    LD DE, (YNF_STEP)
    ADD HL, DE
    LD (YNF_CUR), HL

.cs_nx:
    LD A, (COL_X)
    LD HL, DRAW_X1
    CP (HL)
    JR Z, .col_done
    INC A
    LD (COL_X), A
    JP .col_loop

.col_done:
    LD A, (W_NB)
    CP 255
    RET Z
    LD A, (NB_X0)
    LD HL, NB_X1
    CP (HL)
    JR Z, .enq_ok
    RET NC
.enq_ok:
    LD A, (PQ_TAIL)
    CP 14
    RET NC
    LD B, A
    INC A
    LD (PQ_TAIL), A
    LD A, B
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PORTAL_Q
    ADD HL, DE
    LD A, (W_NB)
    LD (HL), A
    INC HL
    LD A, (NB_X0)
    LD (HL), A
    INC HL
    LD A, (NB_X1)
    LD (HL), A
    RET

; ============================================================================
; ULTRA-FAST 64x48 DOUBLE-SCANLINE CHUNKY SPAN DRAWERS (14T / SCREEN SCANLINE!)
; ============================================================================
COMPUTE_WALL_COLORS:
    LD A, (SC_CUR + 1)
    CP 44
    LD B, 0
    JR NC, .sh_f
    CP 26
    LD B, 1
    JR NC, .sh_f
    CP 15
    LD B, 2
    JR NC, .sh_f
    LD B, 3
.sh_f:
    LD A, (SEC_FLG)
    BIT 1, A
    JR Z, .sh_lu
    LD A, (FLICKER_ON)
    OR A
    JR Z, .sh_lu
    LD A, B
    ADD A, 2
    CP 4
    JR C, .sh_ok
    LD A, 3
.sh_ok:
    LD B, A
.sh_lu:
    LD A, (W_MAT)
    ADD A, A
    ADD A, A
    ADD A, B
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, DATA_MAT_LUT
    ADD HL, DE
    LD A, (HL)
    LD (SPAN_CEV), A
    INC HL
    LD A, (HL)
    LD (SPAN_COD), A
    RET

APPLY_FLICKER_B:
    LD A, (SEC_FLG)
    BIT 1, A
    RET Z
    LD A, (FLICKER_ON)
    OR A
    RET Z
    LD B, 1
    RET

DRAW_SPAN_SOLID_A:
    CP 1
    RET Z                   ; $00 in RAM_FB already renders as TMS9918A Black backdrop!
    LD (SPAN_CEV), A
    LD (SPAN_COD), A
    JR DRAW_SPAN_SHADED

DRAW_SPAN_PAIR_AC:
    LD (SPAN_CEV), A
    LD A, C
    LD (SPAN_COD), A

; BLAZING-FAST 32-COL DIRECT-WRITE 4x2 CHECKERBOARD SPAN DRAWER (5.5T / SCREEN SCANLINE!!)
DRAW_SPAN_SHADED:
    LD A, (SPAN_Y1)
    LD HL, SPAN_Y0
    SUB (HL)
    RET C
    RET Z
    LD B, A                 ; B = logical rows (1..48)

    ; Build 4x2 Checkerboard Pair: C = (CEV<<4)|COD (even rows), D = (COD<<4)|CEV (odd rows)!
    LD A, (SPAN_CEV)
    LD E, A
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, SPAN_COD
    OR (HL)
    LD C, A                 ; C = (CEV << 4) | COD
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    OR E
    LD D, A                 ; D = (COD << 4) | CEV

    ; Direct Tile Address: H = $C0 + (y0 >> 2), L = (COL_X << 2) | (y0 & 3)  [COL_X in 0..31!]
    LD A, (SPAN_Y0)
    LD E, A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (COL_X)
    ADD A, A
    ADD A, A                ; COL_X * 4 in 0..124!
    LD L, A
    LD A, E
    AND 3
    OR L
    LD L, A

; Phase A: Unaligned head rows until L & 3 == 0
.ds_hd:
    LD A, L
    AND 3
    JR Z, .ds_mid
    BIT 0, L
    JR NZ, .ds_h1
    LD (HL), C
    JR .ds_h2
.ds_h1:
    LD (HL), D
.ds_h2:
    INC L
    LD A, L
    AND 3
    JR NZ, .ds_h3
    INC H
    LD A, L
    SUB 4
    LD L, A
.ds_h3:
    DJNZ .ds_hd
    RET

; Phase B: ULTRA-FAST 4-ROW DIRECT BURST (LD (HL),C/D -> 44T for 8 scanlines = 5.5T/scanline!!)
.ds_mid:
    LD A, B
    CP 4
    JR C, .ds_tl
    SUB 4
    LD B, A
    LD (HL), C
    INC L
    LD (HL), D
    INC L
    LD (HL), C
    INC L
    LD (HL), D
    INC H
    LD A, L
    SUB 3
    LD L, A
    JR .ds_mid

; Phase C: Remaining 0..3 tail rows
.ds_tl:
    LD A, B
    OR A
    RET Z
.ds_t1:
    BIT 0, L
    JR NZ, .ds_t2
    LD (HL), C
    JR .ds_t3
.ds_t2:
    LD (HL), D
.ds_t3:
    INC L
    DJNZ .ds_t1
    RET

; Direct-Write Open Blue-Sky + Scrolling Mountain Silhouette (32 cols, ZERO subroutine calls!)
DRAW_SKY_SPAN:
    LD A, (SPAN_Y1)
    LD HL, SPAN_Y0
    SUB (HL)
    RET C
    RET Z
    LD B, A
    ; Mountain peak height in 14..18 (logical Y)
    LD A, (PL_ANG)
    SRL A
    SRL A
    LD HL, COL_X
    ADD A, (HL)
    AND 15
    CP 8
    JR C, .mk_ok
    NEG
    ADD A, 15
.mk_ok:
    SRL A
    ADD A, 14
    LD D, A                 ; D = mountain top y

    LD A, (SPAN_Y0)
    LD E, A                 ; E = cur_y
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (COL_X)
    ADD A, A
    ADD A, A
    LD L, A
    LD A, E
    AND 3
    OR L
    LD L, A
.sk_lp:
    LD A, E
    CP D
    JR NC, .sk_mnt
    CP 9
    LD C, $57               ; Dithered LtBlue/Cyan upper sky!
    JR C, .sk_wr
    LD C, $77               ; Bright Cyan horizon sky!
    JR .sk_wr
.sk_mnt:
    LD C, $44               ; Dark Blue scrolling mountain silhouette!
.sk_wr:
    LD (HL), C
    INC E
    INC L
    LD A, L
    AND 3
    JR NZ, .sk_nx
    INC H
    LD A, L
    SUB 4
    LD L, A
.sk_nx:
    DJNZ .sk_lp
    RET

; Plot 15-color chunky pixel at (B=x 0..63, A=y 0..47) in OR mode
PLOT_CHUNKY_OR:
    LD E, A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $FE
    ADD A, A
    LD L, A
    LD A, E
    AND 3
    OR L
    LD L, A
    LD A, C
    BIT 0, B
    JR NZ, .po_od
    RLCA
    RLCA
    RLCA
    RLCA
.po_od:
    OR (HL)
    LD (HL), A
    RET

; Plot 15-color chunky pixel at (B=x 0..63, A=y 0..47) in SET mode (for Automap!)
PLOT_CHUNKY_SET:
    LD E, A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $FE
    ADD A, A
    LD L, A
    LD A, E
    AND 3
    OR L
    LD L, A
    BIT 0, B
    JR NZ, .ps_od
    LD A, C
    RLCA
    RLCA
    RLCA
    RLCA
    LD C, A
    LD A, (HL)
    AND $0F
    OR C
    LD (HL), A
    RET
.ps_od:
    LD A, (HL)
    AND $F0
    OR C
    LD (HL), A
    RET

; ============================================================================
; CRISP 1-PIXEL TMS9918A 16x16 HARDWARE SPRITES (WEAPONS + Z-BUFFERED THINGS!)
; ============================================================================
RENDER_HW_SPRITES:
    XOR A
    LD (SAT_CNT), A
    LD HL, RAM_SAT
    LD (SAT_PTR), HL

    ; 1) MUZZLE FLASH STARBURST (2 sprites at x=120, y=64 -> completely above weapon!)
    LD A, (FLASH_TMR)
    OR A
    JR Z, .hs_wp
    LD B, 120
    LD C, 64
    LD D, 37*4              ; White hot core (highest priority!)
    LD E, 15
    CALL ADD_SAT_SPR
    LD B, 120
    LD C, 64
    LD D, 36*4              ; Yellow outer blast!
    LD E, 11
    CALL ADD_SAT_SPR

.hs_wp:
    ; 2) 32x32px 1ST-PERSON BOBBING WEAPON (ONLY 4 sprites = 2/scanline -> ZERO enemy/barrel dropout!!)
    LD A, (WALK_BOB)
    AND 4
    SRL A
    LD B, A
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .wp_y
    LD A, B
    ADD A, 5
    LD B, A
.wp_y:
    LD A, 79
    ADD A, B
    LD (SPR_SY), A

    ; Base 4-sprite index & Top(Steel)/Bottom(Stock) colors (0=Pistol 12..15, 1=Shotgun 16..19, 2=Chaingun 20..23)
    LD A, (PL_WEAP)
    OR A
    JR Z, .wp_0
    CP 1
    JR Z, .wp_1
    LD A, 20*4              ; Chaingun
    LD (SPR_P0), A
    LD A, 14                ; Steel Barrels
    LD (SPR_C0), A
    LD A, 11                ; Brass Gold Body
    LD (SPR_C1), A
    JR .wp_emit
.wp_0:
    LD A, 12*4              ; Pistol
    LD (SPR_P0), A
    LD A, 15                ; White Steel Slide
    LD (SPR_C0), A
    LD A, 10                ; Tan Grip
    LD (SPR_C1), A
    JR .wp_emit
.wp_1:
    LD A, 16*4              ; Pump Shotgun
    LD (SPR_P0), A
    LD A, 14                ; Silver-Grey Heavy Barrel
    LD (SPR_C0), A
    LD A, 6                 ; Classic Wood Stock/Pump
    LD (SPR_C1), A

.wp_emit:
    ; Emit ONLY 4 sprites total (TL+TR = 2 sprites top, BL+BR = 2 sprites bottom -> 2 free slots/line!!)
    LD B, 112
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_P0)
    LD D, A
    LD A, (SPR_C0)
    LD E, A
    CALL ADD_SAT_SPR
    LD B, 128
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_P0)
    ADD A, 4
    LD D, A
    LD A, (SPR_C0)
    LD E, A
    CALL ADD_SAT_SPR
    LD B, 112
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_P0)
    ADD A, 8
    LD D, A
    LD A, (SPR_C1)
    LD E, A
    CALL ADD_SAT_SPR
    LD B, 128
    LD A, (SPR_SY)
    ADD A, 16
    LD C, A
    LD A, (SPR_P0)
    ADD A, 12
    LD D, A
    LD A, (SPR_C1)
    LD E, A
    CALL ADD_SAT_SPR

    ; 3) Z-BUFFERED CRISP 1px 3D WORLD THINGS (Barrels, Horned Cyber-Imps, Fireballs, Red Keycard!)
    LD IX, THING_TBL
    LD B, 8
.hs_tl:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .hs_tn

    CALL TRANSFORM_IX_TO_UZ ; HL=u (also TMP_2), DE=z
    BIT 7, D
    JP NZ, .hs_tn
    LD A, D
    OR A
    JP NZ, .hs_tn
    LD A, E
    CP 6
    JP C, .hs_tn
    LD L, A
    LD H, PG_RECIP
    LD A, (HL)
    LD (SPR_SC), A

    ; Project smooth 1px screen X: px = 128 + ((u * scale) >> 4) -> ZBUF col = px >> 3 (0..31)!
    LD HL, (TMP_2)
    LD A, (SPR_SC)
    CALL PROJ_U_TO_PX256    ; HL = 1px screen center X (0..255 if visible!)
    LD A, H
    OR A
    JP NZ, .hs_tn
    LD A, L                 ; A = center pixel X (0..255)
    LD (SPR_SX), A

    ; STRICT Z-BUFFER OCCLUSION CHECK against 32-col ZBUF[px >> 3]!
    SRL A
    SRL A
    SRL A
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD A, (SPR_SC)
    CP (HL)
    JP C, .hs_tn            ; Occluded by wall or closed Airlock Door!

    ; Center 16x16 sprite horizontally: px - 8 (clamped 0..240)
    LD A, (SPR_SX)
    SUB 8
    JR NC, .hx_ok
    XOR A
.hx_ok:
    CP 240
    JR C, .hx_ok2
    LD A, 240
.hx_ok2:
    LD (SPR_SX), A

    ; Compute crisp 1px screen Y from z_mid = z_floor + 12 (true 2.5D perspective height!)
    LD A, (IX+5)
    ADD A, 12
    LD HL, EYE_Z
    SUB (HL)                ; dh = (floor+12) - eye_z
    LD B, A
    LD A, (SPR_SC)
    CALL MUL_S8_U8_SHR6     ; logical offset (-24..+24)
    LD B, A
    LD A, 24
    SUB B                   ; logical center y (0..48)
    ADD A, A                ; screen offset 0..96
    ADD A, 8                ; +16 viewport top - 8 half-sprite = +8!
    CP 16
    JR NC, .hy_lo
    LD A, 16
.hy_lo:
    CP 95
    JR C, .hy_ok
    LD A, 95
.hy_ok:
    LD (SPR_SY), A

    ; Select 2-layer 16x16 pattern pair & colors by Thing Type + Distance (Far if scale < 34!)
    LD A, (IX+0)
    CP 1
    JR Z, .st_bar
    CP 2
    JR Z, .st_imp
    CP 3
    JR Z, .st_fb
    ; Type 4: Red Keycard (10, 11)
    LD A, 10*4
    LD (SPR_P0), A
    LD A, 11*4
    LD (SPR_P1), A
    LD A, 8
    LD (SPR_C0), A
    LD A, 15
    LD (SPR_C1), A
    JR .st_emit
.st_bar:
    LD A, (SPR_SC)
    CP 34
    LD A, 0*4               ; Mid/Close Barrel
    JR NC, .sb_p
    LD A, 2*4               ; Far Barrel
.sb_p:
    LD (SPR_P0), A
    ADD A, 4
    LD (SPR_P1), A
    LD A, 14                ; Steel Grey drum
    LD (SPR_C0), A
    LD A, 3                 ; Glowing LtGreen Nukage top!
    LD (SPR_C1), A
    JR .st_emit
.st_imp:
    LD A, (SPR_SC)
    CP 34
    LD A, 4*4               ; Mid/Close Cyber-Imp
    JR NC, .si_p
    LD A, 6*4               ; Far Cyber-Imp
.si_p:
    LD (SPR_P0), A
    ADD A, 4
    LD (SPR_P1), A
    LD A, (IX+8)            ; Hit flash?
    OR A
    LD A, 8                 ; Crimson Demon body
    JR Z, .si_c
    LD A, 15                ; Bright White hit flash!
.si_c:
    LD (SPR_C0), A
    LD A, 11                ; Glowing Yellow eyes/horns/claws!
    LD (SPR_C1), A
    JR .st_emit
.st_fb:
    LD A, 9*4               ; White hot core first (top layer!)
    LD (SPR_P0), A
    LD A, 8*4               ; Red plasma halo
    LD (SPR_P1), A
    LD A, 15
    LD (SPR_C0), A
    LD A, 8
    LD (SPR_C1), A

.st_emit:
    ; Emit Layer 1 (accent/eyes/glow on top!) then Layer 0 (body)
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_P1)
    LD D, A
    LD A, (SPR_C1)
    LD E, A
    CALL ADD_SAT_SPR
    LD A, (SPR_SX)
    LD B, A
    LD A, (SPR_SY)
    LD C, A
    LD A, (SPR_P0)
    LD D, A
    LD A, (SPR_C0)
    LD E, A
    CALL ADD_SAT_SPR

.hs_tn:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .hs_tl

    ; Terminate SAT with $D0!
    LD A, (SAT_CNT)
    CP 32
    RET NC
    LD HL, (SAT_PTR)
    LD (HL), $D0
    RET

EMIT_WEAP_QUAD:
    PUSH BC
    LD A, (SPR_P0)
    LD D, A
    LD A, (SPR_C0)
    LD E, A
    CALL ADD_SAT_SPR
    POP BC
    LD A, (SPR_P0)
    ADD A, 4
    LD D, A
    ADD A, 4
    LD (SPR_P0), A          ; advance SPR_P0 by 8 (next quadrant!)
    LD A, (SPR_C1)
    LD E, A
    JP ADD_SAT_SPR

; Append 1 sprite (B=x, C=y, D=pat, E=col) to RAM_SAT if SAT_CNT < 32
ADD_SAT_SPR:
    LD A, (SAT_CNT)
    CP 32
    RET NC
    INC A
    LD (SAT_CNT), A
    LD HL, (SAT_PTR)
    LD A, C
    DEC A                   ; TMS9918A Y = py - 1!
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (SAT_PTR), HL
    RET

; ============================================================================
; [M] 1:1 BRESENHAM WIREFRAME AUTOMAP (64x48 -> 256x96px!)
; ============================================================================
RENDER_AUTOMAP_2D:
    ; Clear all 12 active pages to $11 (Black)
    DI
    LD (SAVE_SP), SP
    LD DE, $1111
    LD HL, RAM_FB + 128
    LD C, 12
.am_cp:
    LD SP, HL
    LD B, 8
.am_ci:
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    PUSH DE
    DJNZ .am_ci
    INC H
    DEC C
    JR NZ, .am_cp
    LD SP, (SAVE_SP)
    EI

    LD IX, DATA_WALLS
    LD B, 44
.am_wl:
    PUSH BC
    LD A, (IX+0)
    CALL GET_VERT_HL_DE
    CALL MAP_TO_SCR_BC
    LD A, B
    LD (TMP_0), A
    LD A, C
    LD (TMP_1), A
    LD A, (IX+1)
    CALL GET_VERT_HL_DE
    CALL MAP_TO_SCR_BC
    LD A, (IX+2)
    CP 255
    LD A, 3
    JR Z, .am_c
    LD A, 10
.am_c:
    LD (TMP_2), A
    CALL DRAW_AM_LINE
    LD DE, 4
    ADD IX, DE
    POP BC
    DJNZ .am_wl

    ; Bright White 3x3 Player Crosshair
    LD HL, (PL_X)
    LD DE, (PL_Y)
    CALL MAP_TO_SCR_BC
    LD A, B
    LD (TMP_0), A
    LD A, C
    LD (TMP_1), A
    LD C, 15
    CALL PLOT_CHUNKY_SET
    LD A, (TMP_0)
    INC A
    LD B, A
    LD A, (TMP_1)
    LD C, 15
    CALL PLOT_CHUNKY_SET
    LD A, (TMP_0)
    DEC A
    LD B, A
    LD A, (TMP_1)
    LD C, 15
    CALL PLOT_CHUNKY_SET
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    INC A
    LD C, 15
    CALL PLOT_CHUNKY_SET
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    DEC A
    LD C, 15
    CALL PLOT_CHUNKY_SET
    RET

; 1:1 Screen Aspect Ratio for 64x48 (4x2px chunky -> X>>3, Y>>2 -> 128px x 84px!)
MAP_TO_SCR_BC:
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    ADD A, 30               ; 15..47
    LD B, A
    EX DE, HL
    SRA H
    RR L
    SRA H
    RR L
    LD A, 37
    SUB L                   ; 46..4 (centered in 0..47!)
    LD C, A
    RET

DRAW_AM_LINE:
    LD A, (TMP_0)
    LD D, A
    LD A, B
    SUB D
    JR NC, .am_xp
    NEG
    LD (TMP_0), A
    LD A, $FF
    JR .am_sx
.am_xp:
    LD (TMP_0), A
    LD A, 1
.am_sx:
    LD (NEW_X), A

    LD A, (TMP_1)
    LD E, A
    LD A, C
    SUB E
    JR NC, .am_yp
    NEG
    LD (TMP_1), A
    LD A, $FF
    JR .am_sy
.am_yp:
    LD (TMP_1), A
    LD A, 1
.am_sy:
    LD (NEW_X+1), A

    LD A, (TMP_0)
    LD L, A
    LD H, 0
    LD A, (TMP_1)
    PUSH DE
    LD E, A
    LD D, 0
    OR A
    SBC HL, DE
    LD (NEW_Y), HL
    POP DE

    LD A, 64
    LD (ADV_N), A
.dl_l:
    PUSH BC
    PUSH DE
    LD A, D
    CP 64
    JR NC, .dl_sk
    LD A, E
    CP 48
    JR NC, .dl_sk
    LD B, D
    LD A, (TMP_2)
    LD C, A
    LD A, E
    CALL PLOT_CHUNKY_SET
.dl_sk:
    POP DE
    POP BC
    LD A, D
    CP B
    JR NZ, .dl_st
    LD A, E
    CP C
    RET Z
.dl_st:
    LD HL, (NEW_Y)
    ADD HL, HL
    PUSH HL
    PUSH DE
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    ADD HL, DE
    POP DE
    BIT 7, H
    JR NZ, .dl_cy
    LD HL, (NEW_Y)
    PUSH DE
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    OR A
    SBC HL, DE
    LD (NEW_Y), HL
    POP DE
    LD A, (NEW_X)
    ADD A, D
    LD D, A
.dl_cy:
    POP HL
    PUSH DE
    EX DE, HL
    LD A, (TMP_0)
    LD L, A
    LD H, 0
    OR A
    SBC HL, DE
    POP DE
    BIT 7, H
    JR NZ, .dl_nx
    LD HL, (NEW_Y)
    PUSH DE
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (NEW_Y), HL
    POP DE
    LD A, (NEW_X+1)
    ADD A, E
    LD E, A
.dl_nx:
    LD HL, ADV_N
    DEC (HL)
    JP NZ, .dl_l
    RET

; ============================================================================
; FAST DOUBLE-SCANLINE BLIT (1,536B -> 3,072B VRAM) + 128B HARDWARE SAT BLIT!
; ============================================================================
BLIT_FB_AND_SAT:
    DI
    ; 1) Upload 128B Hardware Sprite Attribute Table (VRAM_SAT = $1B00)
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 128
    OTIR

    ; 2) Double-scanline blit Rows 2..7 (6 pages $C0..$C5 -> VRAM_PCT0 + $0200)
    LD HL, VRAM_PCT0 + $0200
    CALL VDP_SET_WR
    LD HL, RAM_FB
    LD C, 6
    CALL BLIT_C_PAGES_DOUBLE

    ; 3) Double-scanline blit Rows 8..13 (6 pages $C6..$CB -> VRAM_PCT1)
    LD HL, VRAM_PCT1
    CALL VDP_SET_WR
    LD HL, RAM_FB + $0600
    LD C, 6
    CALL BLIT_C_PAGES_DOUBLE
    EI
    RET

; Blit C pages (each 128B -> 256B double-scanline, real MSX1 TMS9918A VDP timing safe!)
BLIT_C_PAGES_DOUBLE:
.bp_pg:
    LD B, 32                ; 32 tiles x 4 logical bytes = 128B -> 256B VRAM!
.bp_tl:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    LD D, (HL)
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    INC L
    LD D, (HL)
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    INC L
    LD D, (HL)
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    INC L
    NOP
    OUT (VDP_DATA), A
    DJNZ .bp_tl
    INC H
    LD L, 0
    DEC C
    JR NZ, .bp_pg
    RET

; ============================================================================
; BANK 2 STATUS BAR UPDATER (MONOCHROME STIPPLE DOOMGUY + 4x8 STATS)
; ============================================================================
UPDATE_BANK2_HUD:
    LD A, (FACE_ID)
    LD HL, OLD_FACE
    CP (HL)
    JR Z, .uh_txt
    CALL STAMP_FACE_PNT2
    CALL BLIT_PNT2

.uh_txt:
    LD HL, HUD_DIRTY
    LD A, (HL)
    OR A
    RET Z
    BIT 0, (HL)
    JR NZ, .uh_left
    BIT 1, (HL)
    JR NZ, .uh_right
    BIT 2, (HL)
    JP NZ, .uh_msg
    RET

.uh_left:
    RES 0, (HL)
    LD HL, TPL_AMMO
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_AMMO)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD A, 80
    CALL STREAM_STR4_DI

    LD HL, TPL_HP
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD A, 92
    CALL STREAM_STR4_DI

    LD HL, TPL_ARMS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD HL, LINE_STR
    LD A, 104
    CALL STREAM_STR4_DI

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
    LD A, 116
    JP STREAM_STR4_DI

.uh_right:
    RES 1, (HL)
    LD HL, TPL_ARMOR
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_ARMOR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD A, 128
    CALL STREAM_STR4_DI

    LD HL, TPL_KILLS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_KILLS)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD HL, LINE_STR
    LD A, 140
    CALL STREAM_STR4_DI

    LD A, (PL_KEYS)
    OR A
    LD HL, STR_KEY_NO
    JR Z, .k_wr
    LD HL, STR_KEY_RD
.k_wr:
    LD A, 152
    CALL STREAM_STR4_DI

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
    LD A, 164
    JP STREAM_STR4_DI

.uh_msg:
    RES 2, (HL)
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
    LD A, 176
    JP STREAM_STR4_DI

STREAM_STR4_DI:
    DI
    CALL STREAM_STR4_VRAM
    EI
    RET

; ============================================================================
; FAST MATH ENGINE (QUARTER-SQUARE LUT MUL + DIVISION-FREE INTERPOLATORS!)
; ============================================================================
TRANSFORM_IX_TO_UZ:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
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
    CALL ASR_HL_6
    EX DE, HL
    LD HL, (TMP_2)
    RET

CLIP_LEFT_NEAR:
    LD HL, 1
    LD DE, (W_Z0)
    OR A
    SBC HL, DE
    LD A, L
    LD HL, (W_Z1)
    LD DE, (W_Z0)
    OR A
    SBC HL, DE
    CALL COMPUTE_CLIP_T
    PUSH AF
    LD HL, (W_U1)
    LD DE, (W_U0)
    OR A
    SBC HL, DE
    POP AF
    CALL MUL_S16_U7_SHR7
    LD DE, (W_U0)
    ADD HL, DE
    LD (W_U0), HL
    LD HL, 1
    LD (W_Z0), HL
    RET

CLIP_RIGHT_NEAR:
    LD HL, 1
    LD DE, (W_Z1)
    OR A
    SBC HL, DE
    LD A, L
    LD HL, (W_Z0)
    LD DE, (W_Z1)
    OR A
    SBC HL, DE
    CALL COMPUTE_CLIP_T
    PUSH AF
    LD HL, (W_U0)
    LD DE, (W_U1)
    OR A
    SBC HL, DE
    POP AF
    CALL MUL_S16_U7_SHR7
    LD DE, (W_U1)
    ADD HL, DE
    LD (W_U1), HL
    LD HL, 1
    LD (W_Z1), HL
    RET

COMPUTE_CLIP_T:
    EX DE, HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD B, 0
.ct_l:
    OR A
    SBC HL, DE
    JR C, .ct_d
    INC B
    LD A, B
    CP 127
    JR C, .ct_l
.ct_d:
    LD A, B
    RET

MUL_S16_U7_SHR7:
    LD C, 0
    BIT 7, H
    JR Z, .ms_p
    INC C
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.ms_p:
    EX DE, HL
    LD HL, 0
    LD B, 7
.ms_l:
    RRCA
    JR NC, .ms_nc
    ADD HL, DE
.ms_nc:
    SRL H
    RR L
    DJNZ .ms_l
    BIT 0, C
    RET Z
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
    RET

GET_RECIP_HL:
    LD A, H
    OR A
    JR Z, .gr_lo
    LD A, 8
    RET
.gr_lo:
    LD H, PG_RECIP
    LD A, (HL)
    RET

; ULTRA-FAST 32-col projection: sx = 16 + ((u * scale) >> 7)  [>>7 is just ADD HL,HL -> H!!]
PROJ_U_TO_SX:
    LD C, 0
    BIT 7, H
    JR Z, .pu_p
    INC C
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pu_p:
    LD D, 0
    LD E, A
    LD A, H
    OR A
    LD A, L
    JR Z, .pu_m
    LD A, 255
.pu_m:
    LD HL, 0
    LD B, 8
.pu_l:
    ADD HL, HL
    RLCA
    JR NC, .pu_nc
    ADD HL, DE
.pu_nc:
    DJNZ .pu_l
    ; >> 7 = (HL << 1) >> 8 = Carry:H!
    ADD HL, HL
    LD L, H
    LD H, 0
    JR NC, .pu_s
    INC H
.pu_s:
    BIT 0, C
    JR Z, .pu_a
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pu_a:
    LD DE, 16
    ADD HL, DE
    RET

; Smooth 1px Hardware Sprite projection: px = 128 + ((u * scale) >> 4) in HL!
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
    LD D, 0
    LD E, A
    LD A, H
    OR A
    LD A, L
    JR Z, .pp_m
    LD A, 255
.pp_m:
    LD HL, 0
    LD B, 8
.pp_l:
    ADD HL, HL
    RLCA
    JR NC, .pp_nc
    ADD HL, DE
.pp_nc:
    DJNZ .pp_l
    ; >> 4 (4 shifts)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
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

; Setup 8.8 Y-Interpolator for 64x48 (horizon = 24, dh*scale >> 6!)
SETUP_Y_INTERP:
    LD HL, EYE_Z
    SUB (HL)
    LD (TMP_0), A
    LD B, A
    LD A, (W_SC0)
    CALL MUL_S8_U8_SHR6
    CALL SIGN_EXT_DE
    LD HL, 24
    OR A
    SBC HL, DE
    PUSH HL

    LD A, (TMP_0)
    LD B, A
    LD A, (W_SC1)
    CALL MUL_S8_U8_SHR6
    CALL SIGN_EXT_DE
    LD HL, 24
    OR A
    SBC HL, DE
    POP DE
    EX DE, HL
    ; Fall through to division-free SETUP_S16_INTERP!

; Division-free 8.8 Interpolator Setup: step = (v1 - v0) * RECIP_W[SPAN_W]!
SETUP_S16_INTERP:
    PUSH HL                 ; save v0
    EX DE, HL               ; HL = v1, DE = v0
    OR A
    SBC HL, DE              ; HL = dv (signed!)
    LD C, 0
    BIT 7, H
    JR Z, .si_p
    INC C
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.si_p:
    LD A, H
    OR A
    LD A, L
    JR Z, .si_ok
    LD A, 255
.si_ok:
    ; HL = A * RECIP_W[SPAN_W] (8x8 unsigned -> 16-bit 8.8 step!)
    LD E, A
    LD D, 0
    LD H, PG_RECIP_W
    LD A, (SPAN_W)
    LD L, A
    LD A, (HL)              ; A = round(256 / SPAN_W)
    LD HL, 0
    LD B, 8
.si_ml:
    ADD HL, HL
    RLCA
    JR NC, .si_nc
    ADD HL, DE
.si_nc:
    DJNZ .si_ml
    BIT 0, C
    JR Z, .si_st
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.si_st:
    LD (IX+2), L
    LD (IX+3), H
    EX DE, HL               ; DE = step_8_8
    POP HL                  ; HL = v0
    LD H, L
    LD L, 0
    LD A, (ADV_N)
    OR A
    JR Z, .si_wr
    LD B, A
.si_av:
    ADD HL, DE
    DJNZ .si_av
.si_wr:
    LD (IX+0), L
    LD (IX+1), H
    RET

; Signed 8-bit B * Unsigned 8-bit A >> 6 -> Signed 8-bit A (clamped -60..+60 for 48px viewport!)
MUL_S8_U8_SHR6:
    LD C, 0
    BIT 7, B
    JR Z, .msu_p
    INC C
    LD D, A
    LD A, B
    NEG
    LD B, A
    LD A, D
.msu_p:
    LD D, 0
    LD E, A
    LD A, B
    LD HL, 0
    LD B, 8
.msu_l:
    ADD HL, HL
    RLCA
    JR NC, .msu_nc
    ADD HL, DE
.msu_nc:
    DJNZ .msu_l
    ; >> 6 (same as << 2 then take H!)
    ADD HL, HL
    ADD HL, HL
    LD A, H
    CP 60
    JR C, .msu_s
    LD A, 60
.msu_s:
    BIT 0, C
    RET Z
    NEG
    RET

; 7x-FASTER EXACT QUARTER-SQUARE LUT MULTIPLY: Signed 8-bit B * Signed 8-bit A -> Signed 16-bit HL!
MUL_S8_S8_HL:
    LD C, 0
    BIT 7, A
    JR Z, .m1
    NEG
    INC C
.m1:
    LD E, A                 ; E = |A| (0..127)
    LD A, B
    BIT 7, A
    JR Z, .m2
    NEG
    INC C
.m2:
    ; Now A = |B| (0..127), E = |A| (0..127)
    LD B, A                 ; save |B|
    ADD A, E                ; sum = |A| + |B| (0..254)
    LD L, A
    LD H, PG_SQ_LO
    LD D, (HL)              ; lo(sq[sum]) temporarily in D
    LD H, PG_SQ_HI
    LD H, (HL)              ; hi(sq[sum])
    LD L, D                 ; HL = sq[sum]
    PUSH HL
    ; diff = | |B| - |A| | (0..127)
    LD A, B
    SUB E
    JR NC, .m3
    NEG
.m3:
    LD L, A
    LD H, PG_SQ_LO
    LD E, (HL)
    LD H, PG_SQ_HI
    LD D, (HL)              ; DE = sq[diff]
    POP HL                  ; HL = sq[sum]
    OR A
    SBC HL, DE              ; HL = |A| * |B| EXACT!!
    BIT 0, C
    RET Z
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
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

; Clamp signed 8.8 HL integer part (H) to 0..48 -> A
CLAMP_Y_48:
    LD A, H
    BIT 7, A
    JR Z, .cy_p
    XOR A
    RET
.cy_p:
    CP 48
    RET C
    LD A, 48
    RET

CMP_S16_HL_DE:
    LD A, H
    XOR D
    BIT 7, A
    JR Z, .cs_same
    BIT 7, H
    JR NZ, .cs_lt
    LD A, 1
    OR A
    RET
.cs_lt:
    LD A, 1
    OR A
    SCF
    RET
.cs_same:
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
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

; ============================================================================
; INPUTS & E1M1 3-VOICE PSG METAL RIFF SEQUENCER
; ============================================================================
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
    LD HL, MUS_TICK
    INC (HL)
    LD A, (HL)
    CP 2
    JR C, .au_sfx
    LD (HL), 0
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
    ; 0: Exploding Nukage Barrel in Start Hangar (right side near stairs!)
    DB 1
    DW 20, 18
    DB 0, 2, 0, 0, 0, 0, 0
    ; 1: Exploding Nukage Barrel in Nukage Room (next to Imp #1 for chain-blast!)
    DB 1
    DW -10, 104
    DB $E8, 2, 0, 0, 0, 0, 2
    ; 2: Cyber-Imp #1 in Nukage Room
    DB 2
    DW 12, 110
    DB $E8, 5, 10, 0, 0, 0, 2
    ; 3: Cyber-Imp #2 in Flickering Corridor
    DB 2
    DW -84, 100
    DB $E8, 5, 18, 0, 0, 0, 3
    ; 4: Red Keycard Pickup in Flickering Corridor
    DB 4
    DW -102, 100
    DB $E8, 1, 0, 0, 0, 0, 3
    ; 5: Cyber-Imp #3 in Exit Reactor Chamber (behind Sliding Airlock Door!)
    DB 2
    DW 104, 100
    DB $F2, 6, 15, 0, 0, 0, 5
    ; 6: Dynamic 3D Fireball Slot
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0
    ; 7: Outdoor Courtyard Barrel (visible through Start Room Blue-Sky Window!)
    DB 1
    DW -78, 4
    DB 8, 2, 0, 0, 0, 0, 6

TPL_AMMO:   DB "AMMO  : 48              ", 0
TPL_HP:     DB "HEALTH: 100%            ", 0
TPL_ARMS:   DB "ARMS  : [1] [2] [3]     ", 0
TPL_ARMOR:  DB "ARMOR : 050%            ", 0
TPL_KILLS:  DB "KILLS : 0/3             ", 0
STR_KEY_NO: DB "KEY   : [NONE]          ", 0
STR_KEY_RD: DB "KEY   : [RED KEYCARD!]  ", 0
STR_CTRL:   DB "ARROWS:MOVE/TURN [A/D]:STRAFE [Z]:FIRE [X]:DOOR [C]:WEAP [M] ", 0

WEAP_PTRS:  DW WP_0, WP_1, WP_2
WP_0:       DB "WEAP  : PISTOL          ", 0
WP_1:       DB "WEAP  : PUMP SHOTGUN    ", 0
WP_2:       DB "WEAP  : CHAINGUN        ", 0

SEC_NAMES:  DW SN_0, SN_1, SN_2, SN_3, SN_4, SN_5, SN_6
SN_0:       DB "S0:HANGAR  (H: 00)      ", 0
SN_1:       DB "S1:STAIRS  (H:-12)      ", 0
SN_2:       DB "S2:NUKAGE  (H:-24)      ", 0
SN_3:       DB "S3:FLICKER (H:-24)      ", 0
SN_4:       DB "S4:AIRLOCK (DOOR!)      ", 0
SN_5:       DB "S5:EXIT    (H:-14)      ", 0
SN_6:       DB "S6:SKY     (H:+08)      ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:        DB "E1M1: HANGAR 86 - HYBRID HIGH-FPS 2.5D DOOM ON MSX1!!       ", 0
M_1:        DB "HEAD NORTH DOWN STAIRS TO NUKAGE BRIDGE & AIRLOCK DOOR!     ", 0
M_2:        DB "AIRLOCK DOOR SLIDING OPEN!! ENTER REACTOR EXIT CHAMBER!     ", 0
M_3:        DB "CYBER-IMP FRAGGED!! DOOMGUY GRINS WITH SATISFACTION!!       ", 0
M_4:        DB "NUKAGE BARREL DETONATED!! MASSIVE SPLASH BLAST!!            ", 0
M_5:        DB "E1M1 HANGAR CLEARED!! REACTOR EXIT ACTIVATED!! [R] REPLAY   ", 0
M_6:        DB "RED KEYCARD ACQUIRED!! HEAD EAST TO THE AIRLOCK DOOR!       ", 0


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
; PAGE-ALIGNED FAST MATH LUTS ($8000..$86FF) + GRAPHICS & GEOMETRY ($8700+)
; ============================================================================
    ORG $8000
DATA_SIN:
    INCBIN "build/doom_ch1_assets/sin256.bin"
    ORG $8100
DATA_COS:
    INCBIN "build/doom_ch1_assets/cos256.bin"
    ORG $8200
DATA_RECIP:
    INCBIN "build/doom_ch1_assets/recip256.bin"
    ORG $8300
DATA_MAT_LUT:
    INCBIN "build/doom_ch1_assets/mat_lut.bin"
    ORG $8400
DATA_SQ_LO:
    INCBIN "build/doom_ch1_assets/sq_lo256.bin"
    ORG $8500
DATA_SQ_HI:
    INCBIN "build/doom_ch1_assets/sq_hi256.bin"
    ORG $8600
DATA_RECIP_W:
    INCBIN "build/doom_ch1_assets/recip_w256.bin"
    ORG $8700
DATA_VERTS:
    INCBIN "build/doom_ch1_assets/map_verts.bin"
DATA_SECTORS:
    INCBIN "build/doom_ch1_assets/map_sectors.bin"
DATA_WALLS:
    INCBIN "build/doom_ch1_assets/map_walls.bin"
DATA_PGT2:
    INCBIN "build/doom_ch1_assets/doom_pgt2.bin"
DATA_PCT2:
    INCBIN "build/doom_ch1_assets/doom_pct2.bin"
DATA_SGT:
    INCBIN "build/doom_ch1_assets/doom_sgt.bin"
DATA_FONT4:
    INCBIN "build/doom_ch1_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/doom_ch1_assets/font4x8_r.bin"
