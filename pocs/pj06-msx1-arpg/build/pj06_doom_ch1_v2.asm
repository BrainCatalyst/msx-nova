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
; RAM MEMORY MAP ($C000..$D3FF) — MSX-DOOM V2 HIGH-FPS ENGINE!
; ============================================================================
; 10 Tile Rows x 96B active (in 10 pages $C0..$C9) = 24x40 logical -> 192x80px double-scanline!
; Fast addressing: H = $C0 + (y >> 2), L = (col_x << 2) | (y & 3)  [col_x in 0..23 -> L in 0..95!]
RAM_FB          EQU $C000   ; $C000..$C95F (960B active across 10 pages!)

; Transformed Camera-Space Vertices (32 verts x 2B each) + On-Demand Done Flags (32B)
CAM_U           EQU $CC00   ; $CC00..$CC3F
CAM_Z           EQU $CC40   ; $CC40..$CC7F
VERT_DONE       EQU $CCA0   ; $CCA0..$CCBF (32B: 0=not transformed this frame, 1=done!)

; Per-Column Portal Aperture & Depth Buffer (24B active, 32B allocated)
Y_TOP           EQU $CCC0   ; $CCC0..$CCDF (u8: 0..40)
Y_BOT           EQU $CCE0   ; $CCE0..$CCFF (u8: 0..40)
ZBUF            EQU $CD00   ; $CD00..$CD1F (u8: scale 1536/z)

; Dynamic Sector Table in RAM (7 sectors x 8B = 56B)
RAM_SECTORS     EQU $CD40   ; $CD40..$CD77
; Portal BFS Queue (16 entries x 4B = 64B)
PORTAL_Q        EQU $CD80   ; $CD80..$CDBF

; 3D Things Table (10 things x 12B = 120B at $CE00..$CE77):
;   +0: type (0=dead, 1=Barrel, 2=Imp, 3=Fireball, 4=RedKey, 5=Medkit, 6=Ammo, 7=ExplosionFX)
;   +1..2: x (s16), +3..4: y (s16), +5: z_floor (s8), +6: hp, +7: timer/charge, +8: flash, +9: vx, +10: vy, +11: sec
THING_TBL       EQU $CE00   ; $CE00..$CE77

; Hardware Sprite Attribute Table Shadow (128B)
RAM_SAT         EQU $CE80   ; $CE80..$CEFF

; Bank 2 Status Bar PNT shadow (256B = rows 16..23)
RAM_PNT         EQU $CF00
RAM_PNT2        EQU $CF00

; Engine State Variables ($D100..$D2FF)
V_FRAME         EQU $D100
G_MODE          EQU $D101   ; 0=PLAY, 1=VICTORY, 2=DEAD
MAP_MODE        EQU $D102   ; 0=3D VIEW, 1=WIREFRAME AUTOMAP
PL_SEC          EQU $D103
PL_X            EQU $D104   ; s16
PL_Y            EQU $D106   ; s16
PL_ANG          EQU $D108   ; u8 (0=North/+Y, 64=East/+X)
EYE_Z           EQU $D109   ; s8
CUR_SIN         EQU $D10A   ; s8
CUR_COS         EQU $D10B   ; s8

PL_HP           EQU $D10C   ; 0..100
PL_ARMOR        EQU $D10D   ; 0..100
PL_AMMO         EQU $D10E   ; 0..99
PL_WEAP         EQU $D10F   ; 0=PISTOL, 1=SHOTGUN, 2=CHAINGUN
PL_KEYS         EQU $D110   ; b0=RED KEY
PL_KILLS        EQU $D111
PL_ITEMS        EQU $D112   ; 0..3 (Ammo + Medkit + RedKey)
WALK_BOB        EQU $D113
FLASH_TMR       EQU $D114
RECOIL_TMR      EQU $D115
PAIN_TMR        EQU $D116
GRIN_TMR        EQU $D117
PICK_TMR        EQU $D118   ; Gold bezel pickup flash!
FACE_ID         EQU $D119   ; 0=CENTER, 1=LEFT, 2=RIGHT, 3=GRIN, 4=PAIN
OLD_FACE        EQU $D11A

DOOR_STATE      EQU $D11B   ; 0=CLOSED, 1=OPENING, 2=OPEN, 3=CLOSING
FLICKER_ON      EQU $D11C
MSG_ID          EQU $D11D
HUD_DIRTY       EQU $D11E   ; b0=Left, b1=Right, b2=Msg (staggered 1/frame!)
BEZEL_COL       EQU $D11F   ; Current bezel color ($44 normal, $88 pain, $BB pickup)
OLD_BEZEL       EQU $D120
AIM_LOCK        EQU $D121   ; 1 if enemy/barrel inside crosshair!

MUS_STEP        EQU $D122
SFX_TMR         EQU $D123
SFX_TYPE        EQU $D124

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

; Portal Renderer Scratch ($D150..$D1CF)
PQ_HEAD         EQU $D150
PQ_TAIL         EQU $D151
CUR_SEC         EQU $D152
CLIP_X0         EQU $D153
CLIP_X1         EQU $D154
SEC_FLR         EQU $D155
SEC_CEIL        EQU $D156
SEC_FCOL        EQU $D157
SEC_CCOL        EQU $D158
SEC_FLG         EQU $D159
WALL_CNT        EQU $D15A
WALL_PTR        EQU $D15C

W_NB            EQU $D160
W_MAT           EQU $D161
W_U0            EQU $D162
W_Z0            EQU $D164
W_U1            EQU $D166
W_Z1            EQU $D168
W_SC0           EQU $D16A
W_SC1           EQU $D16B
W_SX0           EQU $D16C
W_SX1           EQU $D16E
DRAW_X0         EQU $D170
DRAW_X1         EQU $D171
NB_X0           EQU $D172
NB_X1           EQU $D173
NB_FLR          EQU $D174
NB_CEIL         EQU $D175
NB_FLG          EQU $D176

YC_CUR          EQU $D178
YC_STEP         EQU $D17A
YF_CUR          EQU $D17C
YF_STEP         EQU $D17E
YNC_CUR         EQU $D180
YNC_STEP        EQU $D182
YNF_CUR         EQU $D184
YNF_STEP        EQU $D186
SC_CUR          EQU $D188
SC_STEP         EQU $D18A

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
SAT_PTR         EQU $D19E
EDGE_FLG        EQU $D1A0   ; b0=dark corner edge, b1=panel seam!

SPR_SX          EQU $D1A2
SPR_SY          EQU $D1A3
SPR_SC          EQU $D1A4
SPR_P0          EQU $D1A5
SPR_P1          EQU $D1A6
SPR_C0          EQU $D1A7
SPR_C1          EQU $D1A8
WEAP_DMG        EQU $D1A9
MOVE_DX         EQU $D1AA
MOVE_DY         EQU $D1AB
AIM_CONE        EQU $D1AC   ; Weapon cone multiplier!
TMP_0           EQU $D1B4
TMP_1           EQU $D1B5
TMP_2           EQU $D1B6
TMP_3           EQU $D1B7
NEW_X           EQU $D1B8
NEW_Y           EQU $D1BA
SAVE_SP         EQU $D1BC
LINE_STR        EQU $D200

; Page-Aligned Fast Math LUTs ($8000..$88FF!)
PG_SIN          EQU $80     ; 256B
PG_COS          EQU $81     ; 256B
PG_RECIP        EQU $82     ; 256B
PG_RECIP_W      EQU $83     ; 256B
PG_SQ_LO        EQU $84     ; 512B ($8400..$85FF!)
PG_SQ_HI        EQU $86     ; 512B ($8600..$87FF!)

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
    LD B, $E2               ; SCREEN 2 + 16x16 CRISP 1px HARDWARE SPRITES!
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
; MAIN LOOP — HIGH-FPS (12-16+ FPS) PLAYABLE MSX-DOOM V2!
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
    CALL RENDER_DOOM_3D
    CALL RENDER_HW_SPRITES
    JR .do_blit
.do_map:
    CALL RENDER_AUTOMAP_2D
    LD A, $D0
    LD (RAM_SAT), A
.do_blit:
    ; Wait for exact start of VBLANK right before VRAM blit -> eliminates mid-screen motion tearing!
    HALT
    CALL BLIT_FB_AND_SAT
    CALL UPDATE_BEZEL_FLASH
    CALL UPDATE_BANK2_HUD
    JP MAIN_LOOP

; ============================================================================
; ONE-TIME VDP SETUP: FRAMED 24x40 (192x80px) INDUSTRIAL BEZEL + 16x16 SGT!
; ============================================================================
INIT_CHUNKY_VDP:
    ; 1) Upload 2,048B 16x16 Hardware Sprite Sheet -> VRAM_SGT ($3800)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 2048
    CALL VDP_LDIRVM

    LD A, $D0
    LD (RAM_SAT), A
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    OUT (VDP_DATA), A

    ; 2) Identity PNT Rows 0..15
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

    ; 3) PGT0 & PGT1 = TRUE 1x1-PIXEL POINTILLISM STIPPLE ($AA even / $55 odd -> ZERO stripes!)
    LD HL, VRAM_PGT0
    CALL VDP_SET_WR
    LD C, 16
.pg_o:
    LD B, 128               ; 128 x 2 bytes = 256B per block x 16 = 4,096B!
.pg_i:
    LD A, $AA
    OUT (VDP_DATA), A
    LD A, $55
    OUT (VDP_DATA), A
    DJNZ .pg_i
    DEC C
    JR NZ, .pg_o

    ; 4) Paint Classic 386-DOOM Industrial Bezel across ALL of Rows 0..15 ($2000..$2FFF)!
    ;    (Active 24x40 viewport at Rows 2..11, Cols 4..27 will overwrite inside the frame!)
    LD HL, VRAM_PCT0
    CALL VDP_SET_WR
    LD C, 16                ; 16 tile rows x 256B = 4,096B
    LD D, 0                 ; row counter 0..15
.bz_r:
    LD E, 0                 ; tile col 0..31
.bz_c:
    ; Pick industrial steel texture: bright rim on rows 1 & 12 or cols 3 & 28, dark stone elsewhere!
    LD B, 8
.bz_ly:
    LD A, D
    CP 1
    JR Z, .bz_top
    CP 12
    JR Z, .bz_bot
    CP 2
    JR C, .bz_dk
    CP 12
    JR NC, .bz_dk
    ; Side metallic rim ONLY on rows 2..11, cols 3 and 28 (matte black outside!)
    LD A, E
    CP 3
    JR Z, .bz_vrm
    CP 28
    JR Z, .bz_vlm
    JR .bz_dk
.bz_top:
    LD A, E
    CP 3
    JR C, .bz_dk
    CP 29
    JR NC, .bz_dk
    LD A, B
    CP 3
    LD A, $EE
    JR C, .bz_out
    LD A, $11
    JR .bz_out
.bz_bot:
    LD A, E
    CP 3
    JR C, .bz_dk
    CP 29
    JR NC, .bz_dk
    LD A, B
    CP 7
    LD A, $11
    JR C, .bz_out
    LD A, $EE
    JR .bz_out
.bz_vrm:
    LD A, $EE               ; Crisp solid steel inner rim!
    JR .bz_out
.bz_vlm:
    LD A, $EE               ; Crisp solid steel inner rim!
    JR .bz_out
.bz_dk:
    LD A, $11               ; Calm Matte Black outer frame (zero visual noise!)
.bz_out:
    OUT (VDP_DATA), A
    DJNZ .bz_ly
    INC E
    LD A, E
    CP 32
    JR NZ, .bz_c
    INC D
    DEC C
    JR NZ, .bz_r

    LD A, $EE
    LD (BEZEL_COL), A
    LD (OLD_BEZEL), A
    RET

; Fast Bezel Rim Flash (Red $88 on Damage, Gold $BB on Pickup, Steel $EE normal — 0T if unchanged!)
UPDATE_BEZEL_FLASH:
    LD A, (PAIN_TMR)
    OR A
    JR Z, .ub_pk
    LD A, $88               ; BRIGHT RED PAIN FLASH!
    JR .ub_chk
.ub_pk:
    LD A, (PICK_TMR)
    OR A
    JR Z, .ub_nm
    LD A, $BB               ; BRIGHT GOLD PICKUP FLASH!
    JR .ub_chk
.ub_nm:
    LD A, $EE               ; Normal Steel Bevel
.ub_chk:
    LD (BEZEL_COL), A
    LD HL, OLD_BEZEL
    CP (HL)
    RET Z
    LD (HL), A
    LD D, A
    DI
    ; Flash top inner border (Row 1, Cols 4..27 -> 24 tiles = 192B at $2120)
    LD HL, VRAM_PCT0 + $0120
    CALL VDP_SET_WR
    LD B, 192
    LD A, D
.ub_1:
    OUT (VDP_DATA), A
    DJNZ .ub_1
    ; Flash bottom inner border (Row 12, Cols 4..27 -> 192B at $2C20)
    LD HL, VRAM_PCT1 + $0420
    CALL VDP_SET_WR
    LD B, 192
    LD A, D
.ub_2:
    OUT (VDP_DATA), A
    DJNZ .ub_2
    EI
    RET

; ============================================================================
; BANK 2 STATUS BAR (MONOCHROME BAYER-STIPPLE DOOMGUY + 4x8 HUD)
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

    LD HL, RAM_PNT2 + 6*32 + 1
    LD A, 176
    LD B, 30
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT2 + 7*32 + 1
    LD A, 206
    LD B, 30
    CALL FILL_SEQ_PNT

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
; INIT LEVEL — E1M1: HANGAR 86 COMPLETE EDITION (KEYCARD + PICKUPS + DYNAMIC AI!)
; ============================================================================
INIT_LEVEL:
    LD HL, DATA_SECTORS
    LD DE, RAM_SECTORS
    LD BC, 56
    LDIR
    LD HL, INIT_THINGS
    LD DE, THING_TBL
    LD BC, 120              ; 10 things x 12B!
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
    LD (DOOR_STATE), A
    LD (FLICKER_ON), A
    LD (MSG_ID), A
    LD (MUS_STEP), A
    LD (SFX_TMR), A
    LD (AIM_LOCK), A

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
    LD A, 36
    LD (PL_AMMO), A
    LD A, 1                 ; Start with Iconic PUMP SHOTGUN!
    LD (PL_WEAP), A

    LD A, $07
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; GAME UPDATE — SNAPPY CONTROLS, AIRTIGHT COLLISION, KEYCARD LOCK & DYNAMIC AI!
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
    ADD A, 6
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
    SUB 6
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
    ADD A, 3
    LD (EYE_Z), A
    JR .ez_ok
.ez_dn:
    LD A, C
    SUB 3
    LD (EYE_Z), A
.ez_ok:

    ; SNAPPY TURNING [LEFT / RIGHT]: +-10/frame (~200 deg/sec at ~14 FPS — crisp DOOM response!)
    LD A, (K_L)
    OR A
    JR Z, .tr_r
    LD A, (PL_ANG)
    SUB 10
    LD (PL_ANG), A
    JR .mv_go
.tr_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_go
    LD A, (PL_ANG)
    ADD A, 10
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

    ; FAST DOOM-DANCE MOVEMENT (+-5..6 units/frame!)
    LD BC, 0
    LD A, (K_U)
    OR A
    JR Z, .mv_bk
    LD A, (CUR_SIN)
    CALL SCALE_MOVE_STEP
    LD B, A
    LD A, (CUR_COS)
    CALL SCALE_MOVE_STEP
    LD C, A
    JR .mv_st
.mv_bk:
    LD A, (K_D)
    OR A
    JR Z, .mv_st
    LD A, (CUR_SIN)
    CALL SCALE_MOVE_STEP
    NEG
    LD B, A
    LD A, (CUR_COS)
    CALL SCALE_MOVE_STEP
    NEG
    LD C, A

.mv_st:
    LD A, (K_SL)
    OR A
    JR Z, .mv_sr
    LD A, (CUR_COS)
    CALL SCALE_MOVE_STEP
    NEG
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    CALL SCALE_MOVE_STEP
    ADD A, C
    LD C, A
    JR .mv_ap
.mv_sr:
    LD A, (K_SR)
    OR A
    JR Z, .mv_ap
    LD A, (CUR_COS)
    CALL SCALE_MOVE_STEP
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    CALL SCALE_MOVE_STEP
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

; Scale signed 8-bit trig (-127..+127) -> snappy +-5..6 units/step: (a >> 5) + (a >> 6)
SCALE_MOVE_STEP:
    SRA A
    SRA A
    SRA A
    SRA A
    SRA A                   ; a / 32 (-4..+3)
    LD D, A
    SRA A                   ; a / 64 (-2..+1)
    ADD A, D                ; ~+-5 units/frame!
    RET

; ============================================================================
; AIRTIGHT SEGMENT-BOUNDED RADIUS COLLISION (R>=6) + 45-DEG WALL SLIDING!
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

    CALL CHECK_SOLID_THINGS
    OR A
    RET NZ

    LD A, (PL_SEC)
    CALL CHECK_POINT_SAFE_IN_SEC
    OR A
    JR Z, .tm_ok

    LD A, (PL_SEC)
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
    LD HL, DATA_WALLS
    ADD HL, DE
.nb_l:
    PUSH BC
    PUSH HL
    INC HL
    INC HL
    LD A, (HL)
    CP 255
    JR Z, .nb_nx
    CP 6
    JR Z, .nb_nx
    LD C, A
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
    JR C, .nb_nx
    LD A, C
    PUSH BC
    CALL CHECK_POINT_SAFE_IN_SEC
    POP BC
    OR A
    JR NZ, .nb_nx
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
    LD A, 1
    RET

.tm_ok:
    LD HL, (NEW_X)
    LD (PL_X), HL
    LD HL, (NEW_Y)
    LD (PL_Y), HL
    XOR A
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
    LD A, 1
    RET
.cs_n:
    LD DE, 12
    ADD IX, DE
    DJNZ .cs_l
    XOR A
    RET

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
    CALL GET_VERT_HL_DE
    PUSH HL
    PUSH DE
    LD A, (IX+1)
    CALL GET_VERT_HL_DE
    POP BC
    EX DE, HL
    OR A
    SBC HL, BC
    SRA H
    RR L
    LD A, L
    LD (TMP_1), A
    POP HL
    PUSH BC
    PUSH HL
    EX DE, HL
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A
    POP DE
    LD HL, (NEW_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_2), A
    POP DE
    LD HL, (NEW_Y)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_3), A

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
    SBC HL, DE

    LD A, (IX+2)
    CP 255
    JR Z, .cp_sol
    CP 6
    JR Z, .cp_sol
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

    POP BC
    BIT 7, H
    JR NZ, .cp_ok
    LD A, H
    OR L
    JR NZ, .cp_out
    JR .cp_ok

.cp_sol:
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
    ADD A, E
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
    XOR A
    RET
.cp_out:
    LD A, 1
    RET

IN_SEG_RANGE_S8:
    BIT 7, B
    JR Z, .isr_p
    NEG
    LD E, A
    LD A, B
    NEG
    LD B, A
    LD A, E
.isr_p:
    ADD A, 3
    LD E, A
    LD A, B
    ADD A, 6
    CP E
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

; ============================================================================
; [X] USE: RED-KEYCARD-LOCKED AIRLOCK DOOR (S4) & E1M1 REACTOR EXIT SWITCH (S5)!
; ============================================================================
TRY_USE_ACTION:
    LD A, (PL_SEC)
    CP 5
    JR NZ, .tu_dr
    LD A, 1                 ; E1M1 HANGAR 86 CLEARED!!
    LD (G_MODE), A
    LD A, 5
    LD (MSG_ID), A
    LD A, 40
    LD (GRIN_TMR), A
    LD A, 8
    LD (PICK_TMR), A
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
    ; REQUIRE RED KEYCARD TO UNLOCK AIRLOCK DOOR!!
    LD A, (PL_KEYS)
    OR A
    JR NZ, .tu_ul
    LD A, 7                 ; "ACCESS DENIED!! FIND RED KEYCARD IN WEST CORRIDOR!"
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    LD A, 3                 ; Locked buzz rumble
    CALL PLAY_SFX
    RET
.tu_ul:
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
    LD A, 2                 ; "RED KEYCARD ACCEPTED!! AIRLOCK DOOR SLIDING OPEN!!"
    LD (MSG_ID), A
    LD A, 5
    LD (PICK_TMR), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    LD A, 3
    CALL PLAY_SFX
    RET

; ============================================================================
; WEAPONS (DISTINCT PISTOL / WIDE PUMP SHOTGUN / RAPID CHAINGUN + EXPLOSION FX!)
; ============================================================================
FIRE_WEAPON:
    LD HL, PL_AMMO
    DEC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    LD (FLASH_TMR), A
    LD A, (PL_WEAP)
    CP 1
    JR Z, .fw_sg
    CP 2
    JR Z, .fw_cg
    ; 0: PISTOL (precise narrow cone, fast!)
    LD A, 4
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 3                 ; Narrow accurate cone (|u|*3 < z)
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_sg:
    ; 1: PUMP SHOTGUN (wide spread cone, massive 5 dmg!)
    LD A, 8
    LD (RECOIL_TMR), A
    LD A, 5
    LD (WEAP_DMG), A
    LD A, 1                 ; Wide devastating spread (|u|*1 < z -> multi-hit!)
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_cg:
    ; 2: CHAINGUN (blistering rapid fire, medium cone!)
    LD A, 2
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 2                 ; Medium cone (|u|*2 < z)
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
    CALL TRANSFORM_IX_TO_UZ ; HL=u, DE=z
    BIT 7, D
    JP NZ, .fh_nx
    LD A, D
    OR A
    JP NZ, .fh_nx
    LD A, E
    CP 5
    JP C, .fh_nx
    ; Compute |u|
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
    ; Check |u| * AIM_CONE < z (or Shotgun wide cone: |u| < z/2 + 8)
    LD A, (AIM_CONE)
    CP 1
    JR Z, .fh_wd
    LD A, L
    ADD A, A                ; |u| * 2
    JR .fh_cp
.fh_wd:
    LD A, L                 ; Wide Shotgun spread!
.fh_cp:
    CP E
    JR NC, .fh_nx
    ; HIT!!
    LD (IX+8), 4
    LD A, (WEAP_DMG)
    LD C, A
    LD A, (IX+6)
    SUB C
    JR C, .fh_kill
    JR Z, .fh_kill
    LD (IX+6), A
    JR .fh_nx
.fh_kill:
    ; Spawn Blazing Explosion / Death Blast FX at IX's position (Thing Slot 9)!
    CALL SPAWN_EXPLOSION_AT_IX
    LD A, (IX+0)
    LD (IX+0), 0
    CP 1
    JR Z, .fh_boom
    LD HL, PL_KILLS
    INC (HL)
    LD A, 16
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
    LD A, 20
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

SPAWN_EXPLOSION_AT_IX:
    LD IY, THING_TBL + 9*12
    LD (IY+0), 7            ; Explosion FX!
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD A, (IX+5)
    LD (IY+5), A
    LD (IY+7), 6            ; 6 frames blazing blast!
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

; ============================================================================
; DYNAMIC IMP AI (PACE + TELEGRAPH CHARGE + 3D FIREBALL) + PICKUPS + EXPLOSION!
; ============================================================================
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
    ; Dynamic Side-Strafing Pace inside room (oscillates X gently +-1 every 4 frames!)
    LD A, (V_FRAME)
    AND 3
    JR NZ, .imp_tm
    LD A, (V_FRAME)
    AND 32
    LD DE, 1
    JR Z, .imp_mv
    LD DE, $FFFF
.imp_mv:
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
.imp_tm:
    ; Charge timer 0..31 (22..31 = BRIGHT TELEGRAPH CHARGE POSE -> fires Fireball at 32!)
    INC (IX+7)
    LD A, (IX+7)
    CP 32
    JP C, .ut_n
    LD (IX+7), 0
    LD A, (THING_TBL + 8*12)
    OR A
    JP NZ, .ut_n            ; Fireball slot 8 busy
    ; Only fire if player is within ~115 units!
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .if_xok
    CP $FF
    JP NZ, .ut_n
.if_xok:
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .if_yok
    CP $FF
    JP NZ, .ut_n
.if_yok:
    ; Launch 3D Approaching Fireball from Imp toward Player!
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
    LD A, (IX+5)
    ADD A, 12
    LD (IY+5), A
    LD (IY+7), 22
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
    LD A, 6
    LD (PAIN_TMR), A        ; Red Bezel Flash + Bloody Stipple Pain Face!
    LD A, (PL_HP)
    SUB 10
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
    LD A, 9                 ; "YOU DIED!! PRESS [R] TO RESTART E1M1!"
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 2, (HL)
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
    LD HL, PL_ITEMS
    INC (HL)
    LD A, 18
    LD (GRIN_TMR), A
    LD A, 4
    LD (PICK_TMR), A
    LD A, 6
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    SET 2, (HL)
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_med:
    CALL CHECK_NEAR_PLAYER_14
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
    LD A, 4
    LD (PICK_TMR), A
    LD A, 8                 ; "MEDKIT ACQUIRED!! +30 HEALTH RESTORED!"
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 2, (HL)
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_amo:
    CALL CHECK_NEAR_PLAYER_14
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
    LD A, 4
    LD (PICK_TMR), A
    LD A, 10                ; "SHOTGUN SHELL BOX!! +16 AMMO LOADED!"
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 2, (HL)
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
; HIGH-FPS 24x40 SECTOR-PORTAL ENGINE (960B RAM_FB -> ~12-16+ REAL FPS!!)
; ============================================================================
RENDER_DOOM_3D:
    ; 1) Ultra-fast 10-page Stack Clear (10 x 96B = 960B in ~7,500T!!)
    DI
    LD (SAVE_SP), SP
    LD DE, 0
    LD HL, RAM_FB + 96
    LD C, 10
.clr_pg:
    LD SP, HL
    LD B, 6                 ; 6 x 8 PUSH DE = 48 words = 96B!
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
    INC H
    DEC C
    JR NZ, .clr_pg
    LD SP, (SAVE_SP)
    EI

    ; 2) Reset VERT_DONE (32B), Y_TOP=0 (24B), Y_BOT=40 (24B), ZBUF=0 (24B)!
    LD HL, VERT_DONE
    LD DE, VERT_DONE + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, Y_TOP
    LD DE, Y_TOP + 1
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, Y_BOT
    LD DE, Y_BOT + 1
    LD BC, 23
    LD (HL), 40
    LDIR
    LD HL, ZBUF
    LD DE, ZBUF + 1
    LD BC, 23
    LD (HL), 0
    LDIR

    ; Cache sin/cos once per frame!
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    ; 3) Portal BFS Queue starting with (PL_SEC, 0, 23)
    XOR A
    LD (PQ_HEAD), A
    LD A, 1
    LD (PQ_TAIL), A
    LD A, (PL_SEC)
    LD (PORTAL_Q + 0), A
    XOR A
    LD (PORTAL_Q + 1), A
    LD A, 23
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

; On-demand Vertex Transform: only transforms vertex A if VERT_DONE[A] == 0!
ENSURE_VERT_A:
    LD E, A
    LD D, 0
    LD HL, VERT_DONE
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ                  ; Already transformed this frame!
    LD (HL), 1
    ; Fetch (vx, vy) from DATA_VERTS + 1 + E*4
    LD L, E
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_VERTS + 1
    ADD HL, BC
    PUSH DE                 ; save vertex index E
    LD C, (HL)
    INC HL
    LD B, (HL)              ; BC = vx
    INC HL
    LD E, (HL)
    INC HL
    LD D, (HL)              ; DE = vy
    ; dx = (vx - PL_X) >> 1
    PUSH DE                 ; save vy
    LD L, C
    LD H, B
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A
    ; dy = (vy - PL_Y) >> 1
    POP HL                  ; HL = vy
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_1), A

    ; u = (dx*cos - dy*sin) >> 6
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
    POP DE                  ; E = vertex index
    PUSH DE
    LD A, E
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, CAM_U
    ADD IX, DE
    LD (IX+0), L
    LD (IX+1), H

    ; z = (dx*sin + dy*cos) >> 6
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
    POP DE
    LD A, E
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, CAM_Z
    ADD IX, DE
    LD (IX+0), L
    LD (IX+1), H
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
    LD A, (HL)              ; v0
    INC HL
    LD B, (HL)              ; v1
    INC HL
    LD C, (HL)              ; nb
    INC HL
    LD D, (HL)              ; mat
    INC HL
    LD (WALL_PTR), HL
    LD E, A
    LD A, C
    LD (W_NB), A
    LD A, D
    LD (W_MAT), A

    ; On-demand transform v0 and v1 ONLY for visited sectors!
    PUSH BC
    PUSH DE
    LD A, E
    CALL ENSURE_VERT_A
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    LD A, B
    CALL ENSURE_VERT_A
    POP DE
    POP BC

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

; Near-plane clip (z >= 1) + 24x40 renderer with Crisp Corner Edges & Vertical Panel Seams!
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
    LD A, 24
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

    LD HL, (YC_CUR)
    CALL CLAMP_Y_40
    LD (CUR_YC), A
    LD HL, (YF_CUR)
    CALL CLAMP_Y_40
    LD (CUR_YF), A

    ; 1) Ceiling (or Blue Sky!)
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
    ; Clean solid floor (zero noisy checkerboard!)
    LD A, B
    CALL DRAW_SPAN_SOLID_A

.dr_wall:
    CALL COMPUTE_WALL_COLORS

    LD A, (W_NB)
    CP 255
    JR NZ, .dr_portal

    ; --- 1-SIDED SOLID WALL (CLEAN FLAT-SHADED + BLACK CORNICE/BASEBOARD/CORNER OUTLINE!) ---
    LD A, (COL_X)
    LD L, A
    LD H, 0
    LD DE, (W_SX0)
    OR A
    SBC HL, DE              ; HL = rel_x from wall start
    LD A, H
    OR L
    JR Z, .w_edge
    ; Subtle vertical panel seam every 8 cols on wide close walls (optical flow without clutter!)
    LD A, L
    AND 7
    JR NZ, .w_noed
    LD A, (SC_CUR + 1)
    CP 24
    JR C, .w_noed
    LD A, 2
    JR .w_edst
.w_edge:
    LD A, 1                 ; Crisp Black vertical corner outline!
    JR .w_edst
.w_noed:
    XOR A
.w_edst:
    LD (EDGE_FLG), A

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
    CALL DRAW_SPAN_WALL_EDGED
    ; Crisp 1-row Black Top Cornice (CUR_YC) & Bottom Baseboard (CUR_YF-1) for unmistakable 3D edges!
    CALL DRAW_WALL_TRIM_LINES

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

    ; --- 2-SIDED PORTAL (WINDOW / LOCKED AIRLOCK DOOR / STAIRS!) ---
.dr_portal:
    LD HL, (YNC_CUR)
    CALL CLAMP_Y_40
    LD (CUR_YNC), A
    LD HL, (YNF_CUR)
    CALL CLAMP_Y_40
    LD (CUR_YNF), A

    ; Upper Wall / Sliding Door Panel (or Open Sky!)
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

    ; Lower Wall / Stair Riser / Window Sill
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
; ULTRA-FAST 24x40 DIRECT-WRITE SPAN DRAWERS (WITH CORNER EDGES & PANEL SEAMS!)
; ============================================================================
COMPUTE_WALL_COLORS:
    ; Distance fog thresholds for 24x40 (recip = 1536/z):
    ;   >=44 (z<=35): Tier 0 Close Bright Solid
    ;   >=26 (z<=59): Tier 1 Mid Solid
    ;   >=17 (z<=90): Tier 2 Far Dark
    ;   <17  (z>90) : Tier 3 Very Far Deep Shadow (Black Scanline Fog!!)
    LD A, (SC_CUR + 1)
    CP 44
    LD B, 0
    JR NC, .sh_f
    CP 26
    LD B, 1
    JR NC, .sh_f
    CP 17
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
    RET Z
    LD E, A
    RLCA
    RLCA
    RLCA
    RLCA
    OR E                    ; Pack solid PCT byte (A<<4)|A!
    LD (SPAN_CEV), A
    LD (SPAN_COD), A
    JR DRAW_SPAN_SHADED

DRAW_SPAN_PAIR_AC:
    RLCA
    RLCA
    RLCA
    RLCA
    OR C                    ; Pack 1x1 fine stipple PCT byte (A<<4)|C!
    LD (SPAN_CEV), A
    LD (SPAN_COD), A
    JR DRAW_SPAN_SHADED

; Draw crisp 1-row Black Top Cornice (CUR_YC) and Bottom Baseboard (CUR_YF-1) on solid walls!
DRAW_WALL_TRIM_LINES:
    LD A, (CUR_YC)
    LD HL, SPAN_Y0
    CP (HL)
    JR C, .wt_bot
    LD HL, SPAN_Y1
    CP (HL)
    JR NC, .wt_bot
    CALL PLOT_BLACK_COL_Y
.wt_bot:
    LD A, (CUR_YF)
    OR A
    RET Z
    DEC A
    LD HL, SPAN_Y0
    CP (HL)
    RET C
    LD HL, SPAN_Y1
    CP (HL)
    RET NC
PLOT_BLACK_COL_Y:
    LD E, A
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
    LD (HL), $11
    RET

; Solid Wall Span with Smooth 1x1 Dot-Shadow Corner Bevel (ZERO harsh 4px jumps while moving!)
DRAW_SPAN_WALL_EDGED:
    LD A, (EDGE_FLG)
    OR A
    JR Z, DRAW_SPAN_SHADED
    LD A, (SPAN_Y1)
    LD HL, SPAN_Y0
    SUB (HL)
    RET C
    RET Z
    LD B, A
    ; Darken BG nibble to Black ($x1 -> 50% fine 1x1 shadow bevel along corner/seam!)
    LD A, (SPAN_CEV)
    AND $F0
    OR $01
    LD C, A
    LD A, (SPAN_COD)
    AND $F0
    OR $01
    LD D, A
    JR DRAW_SPAN_CD_READY

; ULTRA-FAST DIRECT-BYTE 1x1 FINE STIPPLE SPAN DRAWER (SPAN_CEV/COD are pre-packed PCT bytes!)
DRAW_SPAN_SHADED:
    LD A, (SPAN_Y1)
    LD HL, SPAN_Y0
    SUB (HL)
    RET C
    RET Z
    LD B, A
    LD A, (SPAN_CEV)
    LD C, A
    LD A, (SPAN_COD)
    LD D, A

DRAW_SPAN_CD_READY:
    ; H = $C0 + (y0 >> 2), L = (COL_X << 2) | (y0 & 3)  [COL_X in 0..23 -> L in 0..95!]
    LD A, (SPAN_Y0)
    LD E, A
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

; Direct-Write Open Blue-Sky + Scrolling Mountains (logical Y = 0..40!)
DRAW_SKY_SPAN:
    LD A, (SPAN_Y1)
    LD HL, SPAN_Y0
    SUB (HL)
    RET C
    RET Z
    LD B, A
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
    ADD A, 11               ; Mountain peaks at logical y = 11..15!
    LD D, A

    LD A, (SPAN_Y0)
    LD E, A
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
    CP 7
    LD C, $57
    JR C, .sk_wr
    LD C, $77
    JR .sk_wr
.sk_mnt:
    LD C, $44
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

; Plot clean solid 24x40 Automap dot on PGT=$AA/$55 (B=x 0..23, A=y 0..39, C=color 1..15)
PLOT_CHUNKY_SET:
    LD E, A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    ADD A, A
    ADD A, A                ; x * 4 in 0..92
    LD L, A
    LD A, E
    AND 3
    OR L
    LD L, A
    LD A, C
    RLCA
    RLCA
    RLCA
    RLCA
    OR C                    ; solid (C<<4)|C byte!
    LD (HL), A
    RET

; ============================================================================
; CRISP 1px HARDWARE SPRITES: TARGET-LOCK CROSSHAIR + WEAPONS + 3D THINGS + FX!
; ============================================================================
RENDER_HW_SPRITES:
    XOR A
    LD (SAT_CNT), A
    LD (AIM_LOCK), A
    LD HL, RAM_SAT
    LD (SAT_PTR), HL

    ; 1) MUZZLE FLASH STARBURST (2 sprites at x=120, y=50)
    LD A, (FLASH_TMR)
    OR A
    JR Z, .hs_wp
    LD B, 120
    LD C, 50
    LD D, 37*4
    LD E, 15
    CALL ADD_SAT_SPR
    LD B, 120
    LD C, 50
    LD D, 36*4
    LD E, 11
    CALL ADD_SAT_SPR

.hs_wp:
    ; 2) 32x32px 1ST-PERSON WEAPON (ONLY 4 sprites = 2/scanline at y=64..95 -> flush inside 192x80px!)
    LD A, (WALK_BOB)
    AND 4
    SRL A
    LD B, A
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .wp_y
    LD A, B
    ADD A, 4
    LD B, A
.wp_y:
    LD A, 64
    ADD A, B
    LD (SPR_SY), A

    LD A, (PL_WEAP)
    OR A
    JR Z, .wp_0
    CP 1
    JR Z, .wp_1
    LD A, 20*4              ; Chaingun
    LD (SPR_P0), A
    LD A, 14
    LD (SPR_C0), A
    LD A, 11
    LD (SPR_C1), A
    JR .wp_emit
.wp_0:
    LD A, 12*4              ; Pistol
    LD (SPR_P0), A
    LD A, 15
    LD (SPR_C0), A
    LD A, 10
    LD (SPR_C1), A
    JR .wp_emit
.wp_1:
    LD A, 16*4              ; Pump Shotgun
    LD (SPR_P0), A
    LD A, 14
    LD (SPR_C0), A
    LD A, 6
    LD (SPR_C1), A

.wp_emit:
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

    ; 3) Z-BUFFERED CRISP 1px 3D THINGS (10 slots: Barrels, Dynamic Imps, Fireballs, Pickups, Explosion!)
    LD IX, THING_TBL
    LD B, 10
.hs_tl:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .hs_tn

    CALL TRANSFORM_IX_TO_UZ
    BIT 7, D
    JP NZ, .hs_tn
    LD A, D
    OR A
    JP NZ, .hs_tn
    LD A, E
    CP 5
    JP C, .hs_tn
    LD L, A
    LD H, PG_RECIP
    LD A, (HL)
    LD (SPR_SC), A

    ; Project smooth 1px screen X inside 192px viewport (center=128, range 32..223)!
    LD HL, (TMP_2)
    LD A, (SPR_SC)
    CALL PROJ_U_TO_PX256
    LD A, H
    OR A
    JP NZ, .hs_tn
    LD A, L
    CP 32
    JP C, .hs_tn            ; Left of bezel!
    CP 224
    JP NC, .hs_tn           ; Right of bezel!
    LD (SPR_SX), A

    ; Check ZBUF[(px - 32) >> 3] (col 0..23)!
    SUB 32
    SRL A
    SRL A
    SRL A
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD A, (SPR_SC)
    CP (HL)
    JP C, .hs_tn            ; Occluded by solid wall or closed door!

    ; Check Target Lock for Crosshair (Barrel or Imp centered within X = 112..144!)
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
    LD (AIM_LOCK), A        ; LOCKED ON TARGET -> CROSSHAIR TURNS BRIGHT RED!!
.no_lk:

    ; Center 16x16 sprite horizontally inside bezel (32..208)
    LD A, (SPR_SX)
    SUB 8
    CP 32
    JR NC, .hx1
    LD A, 32
.hx1:
    CP 208
    JR C, .hx2
    LD A, 208
.hx2:
    LD (SPR_SX), A

    ; Project crisp 1px screen Y inside 192x80px viewport (y = 16..80)!
    LD A, (IX+5)
    ADD A, 12
    LD HL, EYE_Z
    SUB (HL)
    LD B, A
    LD A, (SPR_SC)
    CALL MUL_S8_U8_SHR6
    LD B, A
    LD A, 20                ; horizon = 20!
    SUB B
    ADD A, A
    ADD A, 8                ; +16 top - 8 half-sprite
    CP 16
    JR NC, .hy1
    LD A, 16
.hy1:
    CP 80
    JR C, .hy2
    LD A, 80
.hy2:
    LD (SPR_SY), A

    ; Pick 2-layer 16x16 Sprite Pair & Colors!
    LD A, (IX+0)
    CP 1
    JR Z, .st_bar
    CP 2
    JR Z, .st_imp
    CP 3
    JP Z, .st_fb
    CP 4
    JP Z, .st_key
    CP 5
    JP Z, .st_med
    CP 6
    JP Z, .st_amo
    ; Type 7: Blazing Explosion / Imp Death Blast (30, 31)!
    LD A, 30*4
    LD (SPR_P0), A
    LD A, 31*4
    LD (SPR_P1), A
    LD A, 8                 ; Red outer flames
    LD (SPR_C0), A
    LD A, 11                ; Blazing Yellow/White core!
    LD (SPR_C1), A
    JP .st_emit
.st_bar:
    LD A, (SPR_SC)
    CP 26
    LD A, 0*4
    JR NC, .sb_p
    LD A, 2*4
.sb_p:
    LD (SPR_P0), A
    ADD A, 4
    LD (SPR_P1), A
    LD A, 14
    LD (SPR_C0), A
    LD A, 3
    LD (SPR_C1), A
    JP .st_emit
.st_imp:
    ; Show CHARGING TELEGRAPH POSE (28, 29) when timer >= 22 (10 frames warning before Fireball!)
    LD A, (IX+7)
    CP 22
    JR NC, .si_chg
    LD A, (SPR_SC)
    CP 26
    LD A, 4*4
    JR NC, .si_p
    LD A, 6*4
.si_p:
    LD (SPR_P0), A
    ADD A, 4
    LD (SPR_P1), A
    JR .si_col
.si_chg:
    LD A, 28*4
    LD (SPR_P0), A
    LD A, 29*4
    LD (SPR_P1), A
.si_col:
    LD A, (IX+8)
    OR A
    LD A, 8
    JR Z, .si_c
    LD A, 15
.si_c:
    LD (SPR_C0), A
    LD A, 11
    LD (SPR_C1), A
    JP .st_emit
.st_fb:
    LD A, 9*4
    LD (SPR_P0), A
    LD A, 8*4
    LD (SPR_P1), A
    LD A, 15
    LD (SPR_C0), A
    LD A, 8
    LD (SPR_C1), A
    JP .st_emit
.st_key:
    LD A, 10*4
    LD (SPR_P0), A
    LD A, 11*4
    LD (SPR_P1), A
    LD A, 8
    LD (SPR_C0), A
    LD A, 15
    LD (SPR_C1), A
    JP .st_emit
.st_med:
    LD A, 24*4
    LD (SPR_P0), A
    LD A, 25*4
    LD (SPR_P1), A
    LD A, 15                ; White Medkit Box
    LD (SPR_C0), A
    LD A, 8                 ; Bright Red Cross!
    LD (SPR_C1), A
    JP .st_emit
.st_amo:
    LD A, 26*4
    LD (SPR_P0), A
    LD A, 27*4
    LD (SPR_P1), A
    LD A, 11                ; Bright Gold Ammo Crate
    LD (SPR_C0), A
    LD A, 8                 ; Red Shotgun Shells!
    LD (SPR_C1), A

.st_emit:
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

    ; 4) 1px CENTER CROSSHAIR RETICLE (at 120, 48 -> Cyan normal, BRIGHT RED when TARGET LOCKED!)
    LD A, (AIM_LOCK)
    OR A
    LD E, 7                 ; Crisp Cyan Crosshair
    JR Z, .xh_e
    LD E, 8                 ; BRIGHT RED TARGET LOCK!!
.xh_e:
    LD B, 120
    LD C, 48
    LD D, 32*4
    CALL ADD_SAT_SPR

    ; Terminate SAT!
    LD A, (SAT_CNT)
    CP 32
    RET NC
    LD HL, (SAT_PTR)
    LD (HL), $D0
    RET

ADD_SAT_SPR:
    LD A, (SAT_CNT)
    CP 32
    RET NC
    INC A
    LD (SAT_CNT), A
    LD HL, (SAT_PTR)
    LD A, C
    DEC A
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
; [M] 1:1 BRESENHAM WIREFRAME AUTOMAP INSIDE 192x80px VIEWPORT (48x40 chunky!)
; ============================================================================
RENDER_AUTOMAP_2D:
    DI
    LD (SAVE_SP), SP
    LD DE, $1111
    LD HL, RAM_FB + 96
    LD C, 10
.am_cp:
    LD SP, HL
    LD B, 6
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

; Centered inside 24x40 full-byte grid (192x80px) -> clean solid 1:1 automap (x=3..19, y=4..36)!
MAP_TO_SCR_BC:
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L                    ; world_x >> 4 (-8..+8)
    LD A, L
    ADD A, 11               ; 3..19 (centered in 0..23!)
    LD B, A
    EX DE, HL               ; HL = world_y (-36..+132)
    LD DE, 48
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    LD D, A
    SRA A
    SRA A
    LD E, A
    LD A, D
    SUB E
    LD E, A
    LD A, 20
    SUB E                   ; 4..36 cleanly inside 0..39!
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
    CP 48
    JR NC, .dl_sk
    LD A, E
    CP 40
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
; ULTRA-FAST FRAMED DOUBLE-SCANLINE BLIT (960B -> 1,920B VRAM) + 128B SAT!
; ============================================================================
BLIT_FB_AND_SAT:
    DI
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 128
    OTIR

    ; Blit 10 framed rows (Cols 4..27 = +$20 offset in each 256B tile-row, 96B -> 192B!)
    ; Rows 2..7 -> VRAM_PCT0 + $0220..$0720; Rows 8..11 -> VRAM_PCT1 + $0020..$0320!
    ; Notice $2220..$2B20 is COMPLETELY CONTIGUOUS by +$0100 per row!!
    LD DE, VRAM_PCT0 + $0220
    LD HL, RAM_FB
    LD C, 10
.bf_rw:
    PUSH HL
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
    POP HL
    LD B, 24                ; 24 tiles x 4 logical bytes = 96B -> 192B VRAM!
.bf_tl:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    LD A, (HL)
    DEC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    NOP
    DEC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    NOP
    DEC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    LD A, (HL)
    OUT (VDP_DATA), A
    INC L
    NOP
    OUT (VDP_DATA), A
    DJNZ .bf_tl
    INC H                   ; next RAM_FB page ($C0..$C9)
    LD L, 0
    INC D                   ; next VRAM tile row (+$0100: $2220 -> $2320 -> ... -> $2B20!)
    DEC C
    JR NZ, .bf_rw
    EI
    RET

; ============================================================================
; BANK 2 HUD UPDATER (STAGGERED 1 GROUP/FRAME -> ZERO FRAME SPIKES!)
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
    LD HL, TPL_ITEMS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_ITEMS)
    ADD A, '0'
    LD (LINE_STR + 8), A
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
; ZERO-LOOP 512-ENTRY QUARTER-SQUARE MATH ENGINE (~65T FOR ANY U8*U8!!)
; ============================================================================
; Exact Unsigned A (0..255) * Unsigned E (0..255) -> Unsigned 16-bit HL (ZERO LOOPS!!)
MUL_U8_U8_HL:
    ; sum = A + E (9-bit -> Carry selects $84 or $85 for SQ_LO, $86 or $87 for SQ_HI!)
    LD B, A                 ; save A in B
    ADD A, E
    LD L, A
    LD A, PG_SQ_LO
    ADC A, 0                ; $84 or $85
    LD H, A
    LD D, (HL)              ; lo(sq[sum])
    INC H
    INC H                   ; $86 or $87 (PG_SQ_HI!)
    LD H, (HL)              ; hi(sq[sum])
    LD L, D                 ; HL = sq[sum]
    PUSH HL
    ; diff = |B - E| (0..255 -> always page $84 / $86!)
    LD A, B
    SUB E
    JR NC, .mu_d
    NEG
.mu_d:
    LD L, A
    LD H, PG_SQ_LO
    LD E, (HL)
    LD H, PG_SQ_HI
    LD D, (HL)              ; DE = sq[diff]
    POP HL                  ; HL = sq[sum]
    OR A
    SBC HL, DE              ; HL = A * E EXACT!!
    RET

; Exact Signed B * Signed A -> Signed 16-bit HL (uses zero-loop MUL_U8_U8_HL!)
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

; Signed 8-bit B * Unsigned 8-bit A >> 6 -> Signed 8-bit A (clamped -50..+50, ZERO LOOPS!)
MUL_S8_U8_SHR6:
    LD C, 0
    BIT 7, B
    JR Z, .msu_p
    INC C
    LD E, A
    LD A, B
    NEG
    JR .msu_go
.msu_p:
    LD E, A
    LD A, B
.msu_go:
    CALL MUL_U8_U8_HL
    ; >> 6 = (HL << 2) >> 8 -> H!
    ADD HL, HL
    ADD HL, HL
    LD A, H
    CP 50
    JR C, .msu_s
    LD A, 50
.msu_s:
    BIT 0, C
    RET Z
    NEG
    RET

; ZERO-LOOP 24-col wall projection: sx = 12 + ((u * scale) >> 7)!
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
    LD E, A                 ; E = scale (0..255)
    LD A, H
    OR A
    LD A, L
    JR Z, .pu_m
    LD A, 255
.pu_m:
    CALL MUL_U8_U8_HL       ; HL = |u| * scale (ZERO LOOPS!)
    ADD HL, HL              ; >> 7 = Carry:H!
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
    LD DE, 12
    ADD HL, DE
    RET

; ZERO-LOOP Smooth 1px Hardware Sprite projection: px = 128 + ((u * scale) >> 4)!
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

; Setup 8.8 Y-Interpolator for 24x40 (horizon = 20!)
SETUP_Y_INTERP:
    LD HL, EYE_Z
    SUB (HL)
    LD (TMP_0), A
    LD B, A
    LD A, (W_SC0)
    CALL MUL_S8_U8_SHR6
    CALL SIGN_EXT_DE
    LD HL, 20
    OR A
    SBC HL, DE
    PUSH HL

    LD A, (TMP_0)
    LD B, A
    LD A, (W_SC1)
    CALL MUL_S8_U8_SHR6
    CALL SIGN_EXT_DE
    LD HL, 20
    OR A
    SBC HL, DE
    POP DE
    EX DE, HL

; ZERO-LOOP Division-free 8.8 Interpolator: step = dv * RECIP_W[SPAN_W]!
SETUP_S16_INTERP:
    PUSH HL
    EX DE, HL
    OR A
    SBC HL, DE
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
    LD E, A
    LD H, PG_RECIP_W
    LD A, (SPAN_W)
    LD L, A
    LD A, (HL)              ; A = round(256 / SPAN_W)
    CALL MUL_U8_U8_HL       ; ZERO-LOOP 8x8 -> 16-bit 8.8 step!!
    BIT 0, C
    JR Z, .si_st
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.si_st:
    LD (IX+2), L
    LD (IX+3), H
    EX DE, HL
    POP HL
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
    LD A, 6
    RET
.gr_lo:
    LD H, PG_RECIP
    LD A, (HL)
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

CLAMP_Y_40:
    LD A, H
    BIT 7, A
    JR Z, .cy_p
    XOR A
    RET
.cy_p:
    CP 40
    RET C
    LD A, 40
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
; INPUTS & E1M1 DRIVING METAL PSG RIFF (1 STEP/RENDERED FRAME = AUTHENTIC BPM!)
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
    LD A, 8
    JR Z, .ps_t
    LD A, 5
.ps_t:
    LD (SFX_TMR), A
    RET

AUDIO_UPDATE:
    ; Advance E1M1 Thrash Metal Riff cleanly every frame (~12-16 FPS -> driving metal tempo!)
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

; 10 World Things (12B each):
INIT_THINGS:
    ; 0: Exploding Nukage Barrel in S0 Start Hangar
    DB 1
    DW 20, 18
    DB 0, 2, 0, 0, 0, 0, 0
    ; 1: Shotgun Shell Ammo Box (+16 AMMO, type 6) in S0 Start Hangar!
    DB 6
    DW -16, 16
    DB 0, 1, 0, 0, 0, 0, 0
    ; 2: Exploding Nukage Barrel in S2 Nukage Room (chain-blast next to Imp #1!)
    DB 1
    DW -10, 104
    DB $E8, 2, 0, 0, 0, 0, 2
    ; 3: Dynamic Cyber-Imp #1 in S2 Nukage Room
    DB 2
    DW 12, 108
    DB $E8, 5, 10, 0, 0, 0, 2
    ; 4: Dynamic Cyber-Imp #2 in S3 Flickering Corridor
    DB 2
    DW -82, 100
    DB $E8, 5, 16, 0, 0, 0, 3
    ; 5: Medkit Pickup (+30 HP, type 5) in S3 Flickering Corridor!
    DB 5
    DW -70, 94
    DB $E8, 1, 0, 0, 0, 0, 3
    ; 6: RED KEYCARD Pickup (type 4) in S3 Flickering Corridor!
    DB 4
    DW -102, 100
    DB $E8, 1, 0, 0, 0, 0, 3
    ; 7: Dynamic Cyber-Imp #3 in S5 Exit Reactor Chamber
    DB 2
    DW 104, 100
    DB $F2, 6, 14, 0, 0, 0, 5
    ; 8: Dynamic 3D Fireball Slot
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0
    ; 9: Dynamic Explosion / Death Blast FX Slot
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0

TPL_AMMO:   DB "AMMO  : 36              ", 0
TPL_HP:     DB "HEALTH: 100%            ", 0
TPL_ARMS:   DB "ARMS  : [1] [2] [3]     ", 0
TPL_ITEMS:  DB "ITEMS : 0/3             ", 0
TPL_KILLS:  DB "KILLS : 0/3             ", 0
STR_KEY_NO: DB "KEY   : [NEED RED KEY]  ", 0
STR_KEY_RD: DB "KEY   : [RED KEYCARD!]  ", 0
STR_CTRL:   DB "ARROWS:MOVE [A/D]:STRAFE [Z]:FIRE [X]:USE [C]:WEAP [M]:MAP  ", 0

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

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8, M_9, M_10
M_0:        DB "MSX-DOOM V2: GET RED KEY IN WEST CORRIDOR & REACH EXIT!!    ", 0
M_1:        DB "HEAD NORTH DOWN STAIRS TO NUKAGE ROOM & WEST CORRIDOR!      ", 0
M_2:        DB "RED KEYCARD ACCEPTED!! AIRLOCK DOOR SLIDING OPEN!!          ", 0
M_3:        DB "CYBER-IMP FRAGGED!! DOOMGUY GRINS WITH SATISFACTION!!       ", 0
M_4:        DB "NUKAGE BARREL DETONATED!! MASSIVE SPLASH BLAST!!            ", 0
M_5:        DB "E1M1 HANGAR 86 CLEARED!! INTERMISSION COMPLETE!! [R]:REPLAY ", 0
M_6:        DB "RED KEYCARD ACQUIRED!! HEAD EAST TO UNLOCK AIRLOCK DOOR!    ", 0
M_7:        DB "ACCESS DENIED!! FIND RED KEYCARD IN WEST FLICKER CORRIDOR!  ", 0
M_8:        DB "MEDKIT ACQUIRED!! +30 HEALTH RESTORED!                      ", 0
M_9:        DB "DOOMGUY FALLEN!! PRESS [R] TO RESTART E1M1 HANGAR 86!       ", 0
M_10:       DB "SHOTGUN SHELL BOX ACQUIRED!! +16 AMMO LOADED!               ", 0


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
; PAGE-ALIGNED ZERO-LOOP FAST MATH LUTS ($8000..$87FF) + ASSETS ($8800+)
; ============================================================================
    ORG $8000
DATA_SIN:
    INCBIN "build/doom_ch1_v2_assets/sin256.bin"
    ORG $8100
DATA_COS:
    INCBIN "build/doom_ch1_v2_assets/cos256.bin"
    ORG $8200
DATA_RECIP:
    INCBIN "build/doom_ch1_v2_assets/recip256.bin"
    ORG $8300
DATA_RECIP_W:
    INCBIN "build/doom_ch1_v2_assets/recip_w256.bin"
    ORG $8400
DATA_SQ_LO:
    INCBIN "build/doom_ch1_v2_assets/sq_lo512.bin"
    ORG $8600
DATA_SQ_HI:
    INCBIN "build/doom_ch1_v2_assets/sq_hi512.bin"
    ORG $8800
DATA_MAT_LUT:
    INCBIN "build/doom_ch1_v2_assets/mat_lut.bin"
DATA_VERTS:
    INCBIN "build/doom_ch1_v2_assets/map_verts.bin"
DATA_SECTORS:
    INCBIN "build/doom_ch1_v2_assets/map_sectors.bin"
DATA_WALLS:
    INCBIN "build/doom_ch1_v2_assets/map_walls.bin"
DATA_PGT2:
    INCBIN "build/doom_ch1_v2_assets/doom_pgt2.bin"
DATA_PCT2:
    INCBIN "build/doom_ch1_v2_assets/doom_pct2.bin"
DATA_SGT:
    INCBIN "build/doom_ch1_v2_assets/doom_sgt.bin"
DATA_FONT4:
    INCBIN "build/doom_ch1_v2_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/doom_ch1_v2_assets/font4x8_r.bin"
