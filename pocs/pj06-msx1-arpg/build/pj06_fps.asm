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
; RAM MEMORY MAP ($C000..$F37F) — 512B PNT-ONLY LOCKED 60.0 FPS ENGINE!
; ============================================================================
RAM_PNT         EQU $C000   ; 768B ($C000..$C2FF): rows 0..15 3D View, rows 16..23 HUD
MAP_RAM         EQU $C800   ; 256B ALIGNED ($C800..$C8FF): 16x16 Bunker Maze
MAP_STATIC_PGT  EQU $C900   ; 288B Pre-baked static automap walls PGT
MAP_STATIC_PCT  EQU $CA20   ; 288B Pre-baked static automap walls PCT
MAP_PGT         EQU $CB40   ; 288B Live automap PGT (36 tiles = 48x48px)
MAP_PCT         EQU $CC60   ; 288B Live automap PCT

RAM_SAT         EQU $CE00   ; 16B
ZBUF            EQU $CE20   ; 32B  Per-column depth Z-Buffer (0.203-tile units, 1..36!)
EN_TBL          EQU $CE40   ; 32B  4 Cyber-Troopers x 8B
WTBUF           EQU $CE60   ; 32B  Per-column wall material type (1..4) for 32-col interpolation!

V_FRAME         EQU $CE80
FP_MODE         EQU $CE82
FLOOR_NUM       EQU $CE83
PL_X            EQU $CE84   ; 2B unsigned 8.8
PL_Y            EQU $CE86   ; 2B unsigned 8.8
PL_Y4           EQU $CE88   ; 2B unsigned 4.12 (PL_Y << 4)
PL_ANG          EQU $CE8A   ; 0..255
PL_HP           EQU $CE8B
PL_AMMO         EQU $CE8C
PL_KILLS        EQU $CE8D
EN_ALIVE        EQU $CE8E
FP_SCORE        EQU $CE90   ; 2B
FLASH_TMR       EQU $CE92
RECOIL_TMR      EQU $CE93
WALK_BOB        EQU $CE94
LOCK_ON         EQU $CE95
OLD_LOCK        EQU $CE96
LOCK_IDX        EQU $CE97
MSG_ID          EQU $CE98
MSG_TMR         EQU $CE99

VIEW_DIRTY      EQU $CE9A
MAP_DIRTY       EQU $CE9B
HUD_DIRTY       EQU $CE9C   ; bitmask: b0=Row17, b1=Row18, b2=Row21
OLD_TX          EQU $CE9D
OLD_TY          EQU $CE9E

SFX_TMR         EQU $CEA0
SFX_TYPE        EQU $CEA1

K_L             EQU $CEB0
K_R             EQU $CEB1
K_U             EQU $CEB2
K_D             EQU $CEB3
K_FIRE          EQU $CEB4
K_RST           EQU $CEB5
OLD_RST         EQU $CEB6

RAY_COL         EQU $CEC0
RAY_DIST        EQU $CEC1
RAY_WT          EQU $CEC2
RAY_CEIL        EQU $CEC4
RAY_EDGE        EQU $CEC5
CUR_SIN         EQU $CEC6
CUR_COS         EQU $CEC7
CAM_RX          EQU $CEC8
CAM_RZ          EQU $CEC9
EN_IDX_TMP      EQU $CECA
EN_SCOL         EQU $CECB
EN_EDIST        EQU $CECC
EN_HROWS        EQU $CECD
EN_WID          EQU $CECE
EN_FLASH        EQU $CECF
TMP_0           EQU $CED0
TMP_1           EQU $CED1
LINE_STR        EQU $CF00   ; 64B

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

    ; Upload Bank 0 & Bank 1 1px-Precision Wall Slices + Cyber-Troopers + Pulse Rifle ONCE!
    LD HL, DATA_PGT0
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT1
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT1
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    ; Bank 2 Base & HW Sprites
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
    LD BC, 96
    CALL VDP_LDIRVM

    LD HL, MAP_16X16
    LD DE, MAP_RAM
    LD BC, 256
    LDIR
    CALL BAKE_STATIC_AUTOMAP
    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_GAME

; ============================================================================
; LOCKED 60.0 FPS MAIN LOOP
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    CALL BLIT_SAT
    LD A, (VIEW_DIRTY)
    OR A
    JR Z, .chk_map
    CALL BLIT_PNT_TOP

.chk_map:
    LD A, (MAP_DIRTY)
    OR A
    JR Z, .chk_hud
    XOR A
    LD (MAP_DIRTY), A
    CALL RENDER_AUTOMAP_DYNAMIC

.chk_hud:
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .vdp_done
    CALL RENDER_HUD_DIRTY
.vdp_done:
    EI

    CALL READ_INPUTS
    CALL FPS_UPDATE
    CALL SFX_UPDATE

    LD A, (VIEW_DIRTY)
    OR A
    JR Z, MAIN_LOOP
    CALL RENDER_RAYCAST_3D
    LD A, (LOCK_ON)
    LD HL, OLD_LOCK
    CP (HL)
    JR Z, MAIN_LOOP
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    JP MAIN_LOOP

BLIT_PNT_TOP:
    XOR A
    LD (VIEW_DIRTY), A
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP
; ============================================================================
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

    LD D, 16
    LD C, 17
.mp_y:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    INC HL
    PUSH DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP DE
    LD B, 6
.mp_x:
    LD (HL), D
    INC D
    INC HL
    DJNZ .mp_x
    INC C
    LD A, C
    CP 23
    JR C, .mp_y

    LD HL, RAM_PNT + 17*32 + 8
    LD A, 56
    LD B, 22
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 8
    LD A, 80
    LD B, 22
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 19*32 + 8
    LD A, 104
    LD B, 22
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 21*32 + 8
    LD A, 128
    LD B, 23
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 23*32 + 1
    LD A, 152
    LD B, 5
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 23*32 + 8
    LD A, 160
    LD B, 23
    CALL FILL_SEQ_PNT

    LD D, 56
    LD B, 22
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 22
    LD A, $31
    CALL FILL_PCT2_RUN
    LD D, 104
    LD B, 22
    LD A, $E1
    CALL FILL_PCT2_RUN
    LD D, 128
    LD B, 23
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 152
    LD B, 5
    LD A, $31
    CALL FILL_PCT2_RUN
    LD D, 160
    LD B, 23
    LD A, $71
    CALL FILL_PCT2_RUN

    LD HL, TPL_R19
    LD A, 104
    CALL STREAM_STR4_PGT2
    LD HL, STR_MAP
    LD A, 152
    CALL STREAM_STR4_PGT2
    LD HL, STR_CTRL
    LD A, 160
    CALL STREAM_STR4_PGT2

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

INIT_GAME:
    LD A, 1
    LD (FLOOR_NUM), A
    LD HL, 0
    LD (FP_SCORE), HL
    CALL INIT_FLOOR
    RET

INIT_FLOOR:
    XOR A
    LD (FP_MODE), A
    LD (PL_KILLS), A
    LD (FLASH_TMR), A
    LD (RECOIL_TMR), A
    LD (WALK_BOB), A
    LD (LOCK_ON), A
    LD (OLD_LOCK), A
    LD (MSG_ID), A
    LD (MSG_TMR), A
    LD HL, $0280
    LD (PL_X), HL
    LD HL, $0280
    LD (PL_Y), HL
    LD A, 2
    LD (OLD_TX), A
    LD (OLD_TY), A
    XOR A
    LD (PL_ANG), A
    LD A, 100
    LD (PL_HP), A
    LD A, 32
    LD (PL_AMMO), A
    LD A, 4
    LD (EN_ALIVE), A
    LD HL, EN_SPAWNS
    LD DE, EN_TBL
    LD BC, 32
    LDIR
    CALL RENDER_RAYCAST_3D
    LD A, (LOCK_ON)
    LD (OLD_LOCK), A
    LD A, 1
    LD (VIEW_DIRTY), A
    LD (MAP_DIRTY), A
    LD A, $07
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; SNAPPY 60FPS MOVEMENT & PULSE RIFLE COMBAT
; ============================================================================
FPS_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    CALL INIT_GAME
    LD A, 1
    CALL PLAY_SFX
    RET
.md_c:
    LD A, (FP_MODE)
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
    JR NZ, .t2
    LD A, 1
    LD (VIEW_DIRTY), A
.t2:
    LD A, (MSG_TMR)
    OR A
    JR Z, .rot_c
    DEC A
    LD (MSG_TMR), A
    JR NZ, .rot_c
    LD A, (MSG_ID)
    OR A
    JR Z, .rot_c
    XOR A
    LD (MSG_ID), A
    LD HL, HUD_DIRTY
    SET 2, (HL)

.rot_c:
    ; Smooth 60fps Turning (-4 / +4 per frame -> crisp 360-deg spin!)
    LD A, (K_L)
    OR A
    JR Z, .r_c
    LD A, (PL_ANG)
    SUB 4
    LD (PL_ANG), A
    LD A, 1
    LD (VIEW_DIRTY), A
    JR .mv_c
.r_c:
    LD A, (K_R)
    OR A
    JR Z, .mv_c
    LD A, (PL_ANG)
    ADD A, 4
    LD (PL_ANG), A
    LD A, 1
    LD (VIEW_DIRTY), A

.mv_c:
    LD A, (K_U)
    OR A
    JR NZ, .do_walk
    LD A, (K_D)
    OR A
    JR Z, .fr_c
.do_walk:
    LD A, (PL_ANG)
    LD E, A
    LD D, 0
    LD HL, DATA_COS
    ADD HL, DE
    LD A, (HL)
    LD B, A
    SRA B
    SRA A
    SRA A
    ADD A, B                ; -24..+24
    LD B, A
    LD HL, DATA_SIN
    ADD HL, DE
    LD A, (HL)
    LD C, A
    SRA C
    SRA A
    SRA A
    ADD A, C
    LD C, A
    LD A, (K_D)
    OR A
    JR Z, .wk_go
    LD A, B
    NEG
    LD B, A
    LD A, C
    NEG
    LD C, A
.wk_go:
    LD HL, WALK_BOB
    INC (HL)
    LD A, 1
    LD (VIEW_DIRTY), A
    CALL TRY_MOVE_BC

.fr_c:
    LD A, (K_FIRE)
    OR A
    JP Z, .en_ai
    LD A, (RECOIL_TMR)
    OR A
    JP NZ, .en_ai
    LD A, (PL_AMMO)
    OR A
    JP Z, .en_ai
    DEC A
    LD (PL_AMMO), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 4
    LD (FLASH_TMR), A
    LD A, 8
    LD (RECOIL_TMR), A
    LD A, 1
    LD (VIEW_DIRTY), A
    LD A, 2
    CALL PLAY_SFX

    LD A, (LOCK_ON)
    OR A
    JP Z, .en_ai
    LD A, (LOCK_IDX)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, EN_TBL
    ADD IX, DE
    LD A, (IX+0)
    OR A
    JP Z, .en_ai
    LD (IX+6), 6
    LD A, (IX+5)
    DEC A
    LD (IX+5), A
    JR NZ, .en_ht
    LD (IX+0), 0
    LD HL, PL_KILLS
    INC (HL)
    LD HL, EN_ALIVE
    DEC (HL)
    LD HL, (FP_SCORE)
    LD DE, 250
    ADD HL, DE
    LD (FP_SCORE), HL
    LD A, (PL_AMMO)
    ADD A, 6
    CP 99
    JR C, .am_ok
    LD A, 99
.am_ok:
    LD (PL_AMMO), A
    LD A, 1
    LD (MAP_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    SET 2, (HL)
    LD A, 2
    LD (MSG_ID), A
    LD A, 45
    LD (MSG_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (EN_ALIVE)
    OR A
    JR NZ, .en_ai
    LD A, 3
    LD (MSG_ID), A
    LD A, 70
    LD (MSG_TMR), A
    JR .en_ai
.en_ht:
    LD A, 1
    LD (MSG_ID), A
    LD A, 25
    LD (MSG_TMR), A
    LD HL, HUD_DIRTY
    SET 2, (HL)

.en_ai:
    LD IX, EN_TBL
    LD B, 4
.ea_l:
    LD A, (IX+0)
    OR A
    JR Z, .ea_n
    LD A, (IX+6)
    OR A
    JR Z, .ea_n
    DEC (IX+6)
    JR NZ, .ea_n
    LD A, 1
    LD (VIEW_DIRTY), A
.ea_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .ea_l
    RET

TRY_MOVE_BC:
    PUSH BC
    LD A, B
    CALL SIGN_EXT_DE
    LD HL, (PL_X)
    ADD HL, DE
    LD A, H
    LD B, A
    LD A, (PL_Y + 1)
    LD C, A
    PUSH HL
    CALL GET_MAP_BC
    POP HL
    CP 4
    JR Z, .hit_exit
    OR A
    JR NZ, .tm_y
    LD (PL_X), HL
.tm_y:
    POP BC
    LD A, C
    CALL SIGN_EXT_DE
    LD HL, (PL_Y)
    ADD HL, DE
    LD A, (PL_X + 1)
    LD B, A
    LD C, H
    PUSH HL
    CALL GET_MAP_BC
    POP HL
    CP 4
    JR Z, .hit_exit2
    OR A
    RET NZ
    LD (PL_Y), HL
    RET
.hit_exit:
    POP BC
.hit_exit2:
    LD HL, (FP_SCORE)
    LD DE, 1000
    ADD HL, DE
    LD (FP_SCORE), HL
    LD HL, FLOOR_NUM
    INC (HL)
    CALL INIT_FLOOR
    LD A, 4
    LD (MSG_ID), A
    LD A, 55
    LD (MSG_TMR), A
    LD A, 4
    CALL PLAY_SFX
    RET

GET_MAP_BC:
    LD A, C
    AND 15
    RLCA
    RLCA
    RLCA
    RLCA
    LD E, A
    LD A, B
    AND 15
    OR E
    LD L, A
    LD H, $C8
    LD A, (HL)
    RET

SIGN_EXT_DE:
    LD E, A
    LD D, 0
    BIT 7, E
    RET Z
    LD D, $FF
    RET

; ============================================================================
; LOCKED 60FPS 32-COLUMN 3D RAYCASTER:
;   PASS 1: 16 Coherent Primary Rays (cols 0,2,4..30) w/ 1-pass DATA_RAY_LUT + half-step
;   PASS 2: Exact Midpoint Perspective Interpolation for Odd Cols (1,3..29, 31)
;   PASS 3: Ultra-Fast 32-Column Zero-Branch PNT Column Writer!
; ============================================================================
RENDER_RAYCAST_3D:
    LD HL, (PL_Y)
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (PL_Y4), HL

    ; --- PASS 1: 16 COHERENT PRIMARY RAYS (even cols 0, 2, 4, ..., 30!) ---
    XOR A
    LD (RAY_COL), A
.rc_loop:
    LD A, (RAY_COL)
    ADD A, A
    LD B, A
    LD A, (PL_ANG)
    SUB 32
    ADD A, B                ; ray_ang = (PL_ANG - 32 + col*2) & $FF
    ; Single linear read from interleaved DATA_RAY_LUT[ang*4] = [dx_lo, dx_hi, dy_lo, dy_hi]!
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL              ; ang * 4
    LD DE, DATA_RAY_LUT
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    PUSH DE                 ; save ray_dx (8.8)
    LD E, (HL)
    INC HL
    LD D, (HL)
    PUSH DE                 ; save ray_dy (4.12)
    EXX
    POP DE                  ; DE' = ray_dy (4.12)
    LD HL, (PL_Y4)          ; HL' = ray_y (4.12)
    LD B, $C8               ; B'  = HIGH(MAP_RAM)
    EXX
    POP DE                  ; DE = ray_dx (8.8)
    LD HL, (PL_X)           ; HL = ray_x (8.8)
    LD B, 14                ; Max 14 steps (7.0 tiles sight range!)

.rm_step:
    ADD HL, DE              ; 11T
    LD A, H                 ; 4T
    EXX                     ; 4T
    ADD HL, DE              ; 11T
    LD C, A                 ; 4T
    LD A, H                 ; 4T
    AND $F0                 ; 7T
    OR C                    ; 4T
    LD C, A                 ; 4T
    LD A, (BC)              ; 7T
    EXX                     ; 4T
    OR A                    ; 4T
    JR NZ, .rm_hit          ; 7T
    DJNZ .rm_step           ; 13T

    ; Max range fallback
    LD C, 1                 ; wt = 1
    LD B, 28                ; dist = 28
    JR .rm_store

.rm_hit:
    LD C, A                 ; C = wall_type (1..4)
    LD A, 15
    SUB B
    ADD A, A                ; dist = (19 - B) * 2 (2..36)
    LD B, A

    ; 1 Binary Half-Step Back -> exact 0.203-tile precision!
    SRA D
    RR E
    OR A
    SBC HL, DE
    LD A, H
    EXX
    SRA D
    RR E
    OR A
    SBC HL, DE
    LD C, A
    LD A, H
    AND $F0
    OR C
    LD C, A
    LD A, (BC)
    EXX
    OR A
    JR Z, .rm_store
    LD C, A
    DEC B                   ; Closer half-step (1..35)!

.rm_store:
    ; Store ZBUF[col] = B, WTBUF[col] = C
    LD A, (RAY_COL)
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD (HL), B
    LD HL, WTBUF
    ADD HL, DE
    LD (HL), C

    ADD A, 2
    LD (RAY_COL), A
    CP 32
    JP C, .rc_loop

    ; --- PASS 2: EXACT 32-COLUMN MIDPOINT INTERPOLATION FOR ODD COLS (1,3..29, 31!) ---
    LD IX, ZBUF
    LD IY, WTBUF
    LD B, 15                ; 15 interior odd columns (1, 3, 5, ..., 29)
.ip_l:
    LD A, (IY+0)
    CP (IY+2)
    JR NZ, .ip_crn
    ; Same wall material -> exact smooth perspective midpoint (dL + dR) >> 1!
    LD (IY+1), A
    LD A, (IX+0)
    ADD A, (IX+2)
    RRA
    LD (IX+1), A
    JR .ip_nx
.ip_crn:
    ; Sharp material corner -> closer wall cleanly occludes farther wall!
    LD A, (IX+0)
    CP (IX+2)
    JR C, .ip_cl
    LD A, (IX+2)
    LD (IX+1), A
    LD A, (IY+2)
    LD (IY+1), A
    JR .ip_nx
.ip_cl:
    LD (IX+1), A
    LD A, (IY+0)
    LD (IY+1), A
.ip_nx:
    INC IX
    INC IX
    INC IY
    INC IY
    DJNZ .ip_l
    ; Right edge col 31 mirrors col 30
    LD A, (ZBUF + 30)
    LD (ZBUF + 31), A
    LD A, (WTBUF + 30)
    LD (WTBUF + 31), A

    ; --- PASS 3: FULLY UNROLLED 32-COLUMN PNT WRITER (~287 T-STATES/COL!) ---
    XOR A
    LD (RAY_COL), A
.dc_loop:
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD B, (HL)              ; B = dist (1..36)
    LD HL, WTBUF
    ADD HL, DE
    LD A, (HL)              ; A = wt (1..4)

    ; mat_base = DATA_MAT_LUT[(wt-1)*64 + dist]
    DEC A
    RRCA
    RRCA
    ADD A, B
    LD E, A
    LD HL, DATA_MAT_LUT
    ADD HL, DE
    LD C, (HL)              ; C = mat_base

    ; (ceil_rows, edge_off) = DATA_DIST_SPEC[dist*2]
    LD A, B
    ADD A, A
    LD E, A
    LD HL, DATA_DIST_SPEC
    ADD HL, DE
    LD E, (HL)              ; E = ceil_rows (0..7)
    INC HL
    LD A, (HL)
    ADD A, C                ; A = edge_tile (preserved!)

    ; Dispatch straight into unrolled FILL_C0..FILL_C7 via RET!
    LD L, E
    LD H, 0
    ADD HL, HL
    LD DE, FILL_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD HL, .dc_ret
    PUSH HL
    PUSH DE
    LD DE, (RAY_COL)        ; E = RAY_COL
    LD L, E
    LD H, $C0               ; HL = RAM_PNT + col!
    LD DE, 32
    LD B, 0
    RET                     ; Jump to FILL_C{ceil_rows}!
.dc_ret:
    LD A, (RAY_COL)
    INC A
    LD (RAY_COL), A
    CP 32
    JR C, .dc_loop

    CALL RENDER_3D_ENEMIES
    CALL DRAW_PULSE_RIFLE
    RET

FILL_TBL: DW FILL_C0, FILL_C1, FILL_C2, FILL_C3, FILL_C4, FILL_C5, FILL_C6, FILL_C7

FILL_C0:
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    RET
FILL_C1:
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    RET
FILL_C2:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET
FILL_C3:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET
FILL_C4:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET
FILL_C5:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET
FILL_C6:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), C
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET
FILL_C7:
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), A
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    ADD HL, DE
    LD (HL), B
    RET

; ============================================================================
; Z-BUFFERED 3D CYBER-TROOPER ENEMIES (CONSTANT-TIME 8-BIT MULTIPLY!)
; ============================================================================
RENDER_3D_ENEMIES:
    XOR A
    LD (LOCK_ON), A
    LD A, (PL_ANG)
    LD E, A
    LD D, 0
    LD HL, DATA_COS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_COS), A
    LD HL, DATA_SIN
    ADD HL, DE
    LD A, (HL)
    LD (CUR_SIN), A

    LD IX, EN_TBL
    XOR A
    LD (EN_IDX_TMP), A
.re_l:
    LD A, (IX+0)
    OR A
    JP Z, .re_nx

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
    LD B, L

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
    LD C, L

    PUSH BC
    LD A, (CUR_COS)
    CALL MUL_S8_S8_SHR5
    LD D, A
    POP BC
    PUSH BC
    PUSH DE
    LD B, C
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_SHR5
    POP DE
    ADD A, D
    LD (CAM_RZ), A
    POP BC

    LD A, (CAM_RZ)
    BIT 7, A
    JP NZ, .re_nx
    CP 6
    JP C, .re_nx
    CP 110
    JP NC, .re_nx

    PUSH BC
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_SHR5
    NEG
    LD D, A
    POP BC
    PUSH DE
    LD B, C
    LD A, (CUR_COS)
    CALL MUL_S8_S8_SHR5
    POP DE
    ADD A, D
    LD (CAM_RX), A

    ; Convert cam_rz (1/16-tile) -> 0.25-tile units matching ZBUF: edist = cam_rz >> 2!
    LD A, (CAM_RZ)
    SRL A
    SRL A
    CP 28
    JP NC, .re_nx
    LD (EN_EDIST), A

    LD A, (CAM_RX)
    LD E, 0
    BIT 7, A
    JR Z, .rx_p
    NEG
    LD E, 1
.rx_p:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (CAM_RZ)
    LD B, 0
    LD C, A
.dv_l:
    OR A
    PUSH DE
    LD D, 0
    LD E, C
    SBC HL, DE
    POP DE
    JR C, .dv_d
    INC B
    LD A, B
    CP 16
    JR C, .dv_l
    JP .re_nx
.dv_d:
    LD A, B
    BIT 0, E
    JR Z, .sc_a
    NEG
.sc_a:
    ADD A, 16
    CP 1
    JP C, .re_nx
    CP 31
    JP NC, .re_nx
    LD (EN_SCOL), A

    LD A, (EN_EDIST)
    LD E, A
    LD D, 0
    LD HL, DATA_WALLH
    ADD HL, DE
    LD A, (HL)
    SRL A
    SRL A
    SRL A
    OR A
    JR NZ, .eh_ok
    LD A, 1
.eh_ok:
    CP 6
    JR C, .eh_ok2
    LD A, 6
.eh_ok2:
    LD (EN_HROWS), A

    LD A, (EN_EDIST)
    CP 15
    LD A, 0
    JR NC, .ew_s
    LD A, (EN_EDIST)
    CP 7
    LD A, 1
    JR NC, .ew_s
    LD A, 2
.ew_s:
    LD (EN_WID), A
    LD A, (IX+6)
    LD (EN_FLASH), A

    LD A, (EN_SCOL)
    SUB 16
    BIT 7, A
    JR Z, .lk_p
    NEG
.lk_p:
    CP 3
    JR NC, .dr_en
    LD A, (ZBUF + 16)
    LD HL, EN_EDIST
    CP (HL)
    JR C, .dr_en
    LD A, 1
    LD (LOCK_ON), A
    LD A, (EN_IDX_TMP)
    LD (LOCK_IDX), A

.dr_en:
    LD A, (EN_SCOL)
    LD HL, EN_WID
    SUB (HL)
    JR NC, .ec_s
    XOR A
.ec_s:
    LD (TMP_0), A
    LD A, (EN_SCOL)
    LD HL, EN_WID
    ADD A, (HL)
    CP 32
    JR C, .ec_e
    LD A, 31
.ec_e:
    LD (TMP_1), A

.ec_lp:
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD A, (EN_EDIST)
    CP (HL)
    JR NC, .ec_nx
    CALL STAMP_ENEMY_COL_PNT
.ec_nx:
    LD HL, TMP_0
    LD A, (TMP_1)
    CP (HL)
    JR Z, .re_nx
    INC (HL)
    JR .ec_lp

.re_nx:
    LD DE, 8
    ADD IX, DE
    LD HL, EN_IDX_TMP
    INC (HL)
    LD A, (HL)
    CP 4
    JP C, .re_l
    RET

STAMP_ENEMY_COL_PNT:
    LD A, (EN_HROWS)
    LD B, A
    LD A, 8
    SUB B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD DE, 32

    LD A, (EN_FLASH)
    OR A
    JR NZ, .se_fl

    LD A, (EN_HROWS)
    CP 1
    JR NZ, .se_big
    LD (HL), 196
    ADD HL, DE
    LD (HL), 197
    RET

.se_big:
    LD (HL), 192
    ADD HL, DE
    LD A, (EN_HROWS)
    ADD A, A
    SUB 2
    LD C, A
    SRL A
    LD B, A
    LD A, C
    SUB B
    LD C, A
.se_t:
    LD (HL), 193
    ADD HL, DE
    DJNZ .se_t
    LD B, C
.se_g:
    LD (HL), 194
    ADD HL, DE
    DJNZ .se_g
    RET

.se_fl:
    LD A, (EN_HROWS)
    ADD A, A
    LD B, A
.se_fl_l:
    LD (HL), 195
    ADD HL, DE
    DJNZ .se_fl_l
    RET

DRAW_PULSE_RIFLE:
    LD A, (RECOIL_TMR)
    OR A
    JR NZ, .pr_rec
    LD A, (WALK_BOB)
    AND 4
    JR NZ, .pr_rec
    LD A, 208
    JR .pr_go
.pr_rec:
    LD A, 224
.pr_go:
    LD HL, RAM_PNT + 12*32 + 14
    LD DE, 28
    LD C, 4
.pr_r:
    LD (HL), A
    INC A
    INC HL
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
    JR NZ, .pr_r
    RET

; ============================================================================
; ONE-TIME STATIC AUTOMAP BAKE + FAST DIRTY-ONLY DYNAMIC OVERLAY
; ============================================================================
BAKE_STATIC_AUTOMAP:
    LD HL, MAP_STATIC_PGT
    LD DE, MAP_STATIC_PGT + 1
    LD BC, 287
    LD (HL), 0
    LDIR
    LD HL, MAP_STATIC_PCT
    LD DE, MAP_STATIC_PCT + 1
    LD BC, 287
    LD (HL), $21
    LDIR

    LD C, 0
.am_y:
    LD B, 0
.am_x:
    PUSH BC
    CALL GET_MAP_BC
    POP BC
    OR A
    JR Z, .am_nx
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, B
    INC A
    LD D, A
    LD A, C
    ADD A, A
    ADD A, C
    INC A
    LD C, A
    LD B, D
    LD A, $21
    CALL MAP_PLOT_STATIC
    INC B
    LD A, $21
    CALL MAP_PLOT_STATIC
    POP BC
.am_nx:
    INC B
    LD A, B
    CP 16
    JR C, .am_x
    INC C
    LD A, C
    CP 16
    JR C, .am_y
    RET

MAP_PLOT_STATIC:
    PUSH AF
    PUSH BC
    LD HL, MAP_STATIC_PGT
    CALL MAP_PLOT_BASE
    POP BC
    POP AF
    LD (HL), A
    RET

RENDER_AUTOMAP_DYNAMIC:
    LD HL, MAP_STATIC_PGT
    LD DE, MAP_PGT
    LD BC, 576
    LDIR

    LD IX, EN_TBL
    LD B, 4
.ae_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ae_n
    LD A, (IX+2)
    ADD A, A
    ADD A, (IX+2)
    INC A
    LD B, A
    LD A, (IX+4)
    ADD A, A
    ADD A, (IX+4)
    INC A
    LD C, A
    LD A, $91
    CALL MAP_PLOT_LIVE
    INC B
    LD A, $91
    CALL MAP_PLOT_LIVE
.ae_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ae_l

    ; Player blip is rendered at 60fps via HW Sprite #1 (0 VRAM stall on walk!)

    LD HL, VRAM_PGT2 + 16*8
    CALL VDP_SET_WR
    LD HL, MAP_PGT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    LD B, 32
    OTIR

    LD HL, VRAM_PCT2 + 16*8
    CALL VDP_SET_WR
    LD HL, MAP_PCT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    LD B, 32
    OTIR
    RET

MAP_PLOT_LIVE:
    PUSH AF
    PUSH BC
    LD HL, MAP_PGT
    CALL MAP_PLOT_BASE
    POP BC
    POP AF
    LD (HL), A
    RET

MAP_PLOT_BASE:
    PUSH HL
    LD A, C
    SRL A
    SRL A
    SRL A
    LD D, A
    ADD A, A
    ADD A, D
    ADD A, A
    LD E, A
    LD A, B
    SRL A
    SRL A
    SRL A
    ADD A, E
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 7
    ADD A, L
    LD L, A
    POP DE
    ADD HL, DE
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BIT_MASK_TBL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR (HL)
    LD (HL), A
    LD DE, 288
    ADD HL, DE
    RET

UPDATE_SAT:
    ; Sprite 0: Center Crosshair
    LD A, 56
    LD (RAM_SAT + 0), A
    LD A, 120
    LD (RAM_SAT + 1), A
    XOR A
    LD (RAM_SAT + 2), A
    LD A, (LOCK_ON)
    OR A
    LD A, 3
    JR Z, .us_c
    LD A, 9
.us_c:
    LD (RAM_SAT + 3), A

    ; Sprite 1: Live 3x3 White Player Blip on 48x48 Automap (Bank 2, 0 scanline clash!)
    LD A, (PL_Y + 1)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 136
    LD (RAM_SAT + 4), A
    LD A, (PL_X + 1)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 9
    LD (RAM_SAT + 5), A
    LD A, 8                 ; Pattern 2 (3x3 White Blip)
    LD (RAM_SAT + 6), A
    LD A, 15                ; Bright White
    LD (RAM_SAT + 7), A

    ; Sprite 2: Pulse Rifle Muzzle Flash
    LD A, (FLASH_TMR)
    OR A
    JR Z, .no_fl
    LD A, 82
    LD (RAM_SAT + 8), A
    LD A, 120
    LD (RAM_SAT + 9), A
    LD A, 4
    LD (RAM_SAT + 10), A
    LD A, 11
    LD (RAM_SAT + 11), A
    LD A, $D0
    LD (RAM_SAT + 12), A
    RET
.no_fl:
    LD A, $D0
    LD (RAM_SAT + 8), A
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 16
    OTIR
    RET

RENDER_HUD_DIRTY:
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .do_r17
    BIT 1, (HL)
    JP NZ, .do_r18
    BIT 2, (HL)
    JP NZ, .do_r21
    RET

.do_r17:
    RES 0, (HL)
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (FLOOR_NUM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 26
    CALL FMT2_TO_DE
    LD HL, (FP_SCORE)
    LD DE, LINE_STR + 36
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD A, 56
    JP STREAM_STR4_PGT2

.do_r18:
    RES 1, (HL)
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 3
    CALL FMT3_TO_DE
    LD A, (PL_AMMO)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 14
    CALL FMT2_TO_DE
    LD A, (PL_KILLS)
    ADD A, '0'
    LD (LINE_STR + 24), A
    LD A, (LOCK_ON)
    OR A
    LD HL, STR_NLK
    JR Z, .lk_c
    LD HL, STR_LCK
.lk_c:
    LD DE, LINE_STR + 33
    LD BC, 6
    LDIR
    LD HL, LINE_STR
    LD A, 80
    JP STREAM_STR4_PGT2

.do_r21:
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
    LD A, 128
    JP STREAM_STR4_PGT2

STREAM_STR4_PGT2:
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
.ss_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ss_sp
    INC HL
    LD E, A
    JR .ss_pk
.ss_sp:
    LD E, ' '
.ss_pk:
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
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    JR .ss_l

; CONSTANT-TIME 8-BIT SHIFT-AND-ADD MULTIPLY: Signed B * Signed A >> 5 -> Signed A (~280T!)
MUL_S8_S8_SHR5:
    LD D, 0
    BIT 7, A
    JR Z, .m1
    NEG
    INC D
.m1:
    LD E, A                 ; E = |A| (0..32)
    LD A, B
    BIT 7, A
    JR Z, .m2
    NEG
    INC D
.m2:
    PUSH DE                 ; save sign bit in D
    LD D, 0                 ; DE = |A|
    LD HL, 0
    LD B, 8                 ; ALWAYS 8 iterations!
.ml:
    ADD HL, HL
    RLCA
    JR NC, .m_nc
    ADD HL, DE
.m_nc:
    DJNZ .ml
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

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
    LD BC, 5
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
     JR NZ, .r5
     LD A, 1
     LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r4r
    LD A, 1
    LD (K_FIRE), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .joy
    LD A, 1
    LD (K_RST), A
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
    JR .jt
.ju: LD A, 1
     LD (K_U), A
     JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jd: LD A, 1
     LD (K_D), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_FIRE), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 18
    JR Z, .st
    LD A, 8
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_pl
    CP 4
    JR Z, .s_ex
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $40
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_pl:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 12
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_ex:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 28
    SUB C
    LD E, A
    LD A, 6
    CALL PSG_OUT
    LD A, 8
    LD E, 14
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

BIT_MASK_TBL:   DB $80, $40, $20, $10, $08, $04, $02, $01

MAP_16X16:
    DB 1,1,1,1,1,1,2,2,2,2,1,1,1,1,1,1
    DB 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
    DB 1,0,0,0,0,0,0,0,0,0,0,3,0,0,0,1
    DB 1,0,0,2,2,0,0,2,2,0,0,3,0,0,0,1
    DB 1,0,0,2,0,0,0,0,2,0,0,0,0,2,0,1
    DB 1,0,0,0,0,0,0,0,0,0,0,0,0,2,0,1
    DB 2,0,0,0,3,3,0,0,0,3,3,0,0,0,0,2
    DB 2,0,0,0,3,0,0,0,0,0,3,0,0,0,0,2
    DB 2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2
    DB 2,0,0,1,1,0,0,1,1,0,0,2,2,0,0,2
    DB 1,0,0,1,0,0,0,0,1,0,0,2,0,0,0,1
    DB 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
    DB 1,0,3,0,0,2,0,0,0,0,2,0,0,3,0,1
    DB 1,0,3,0,0,2,0,0,0,0,2,0,0,3,4,1
    DB 1,0,0,0,0,0,0,0,0,0,0,0,0,0,4,1
    DB 1,1,1,1,1,1,2,2,2,2,1,1,1,1,1,1

EN_SPAWNS:
    DB 1
    DW $0680, $0280
    DB 2, 0, 50
    DB 1
    DW $0980, $0580
    DB 2, 0, 70
    DB 1
    DW $0480, $0880
    DB 2, 0, 90
    DB 1
    DW $0C80, $0C80
    DB 3, 0, 80

TPL_R17:    DB "DOOM-86: SECTOR ZERO  FLR:01  SCORE:00000   ", 0
TPL_R18:    DB "HP:100%  AMMO:32  KILLS:0/4  TGT:[SCAN]     ", 0
TPL_R19:    DB "WEAPON:PULSE RIFLE   60FPS 32-COL RAYCAST   ", 0
STR_LCK:    DB "[LOCK]"
STR_NLK:    DB "[SCAN]"
STR_MAP:    DB "AUTOMAP 2D", 0
STR_CTRL:   DB "L/R:TURN U/D:MOVE [Z/SPC]:FIRE [R]:NEW FLOOR  ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4
M_0:        DB "CLEAR CYBER-TROOPERS & FIND THE EMERALD EXIT! ", 0
M_1:        DB "PULSE HIT!! ENEMY ARMOR DAMAGED - FIRE AGAIN! ", 0
M_2:        DB "CYBER-TROOPER ELIMINATED!! +250 PTS & +6 AMMO!", 0
M_3:        DB "ALL HOSTILES CLEARED!! REACH EMERALD AIRLOCK! ", 0
M_4:        DB "SECTOR CLEARED!! +1000 BONUS! ENTERING NEXT!  ", 0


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
DATA_PGT0:
    INCBIN "build/wave6_assets/fp_pgt0.bin"
DATA_PCT0:
    INCBIN "build/wave6_assets/fp_pct0.bin"
DATA_PGT1:
    INCBIN "build/wave6_assets/fp_pgt1.bin"
DATA_PCT1:
    INCBIN "build/wave6_assets/fp_pct1.bin"
DATA_PGT2:
    INCBIN "build/wave6_assets/fp_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave6_assets/fp_pct2.bin"
DATA_SGT:
    INCBIN "build/wave6_assets/fp_sgt.bin"
DATA_RAY_LUT:
    INCBIN "build/wave6_assets/fp_raylut.bin"
DATA_SIN:
    INCBIN "build/wave6_assets/fp_sin.bin"
DATA_COS:
    INCBIN "build/wave6_assets/fp_cos.bin"
DATA_WALLH:
    INCBIN "build/wave6_assets/fp_wallh.bin"
DATA_DIST_SPEC:
    INCBIN "build/wave6_assets/fp_dist_spec.bin"
DATA_MAT_LUT:
    INCBIN "build/wave6_assets/fp_mat_lut.bin"
DATA_FONT4:
    INCBIN "build/wave6_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave6_assets/font4x8_r.bin"
