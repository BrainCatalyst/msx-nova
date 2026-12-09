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
SCR_PGT     EQU $C000       ; 4096B ($C000..$CFFF): 256x128 Periscope Viewport PGT
SCR_PCT     EQU $D000       ; 4096B ($D000..$DFFF): 256x128 Periscope Viewport PCT
RAM_PNT     EQU $E000       ; 768B  ($E000..$E2FF)
RAM_SAT     EQU $E300       ; 32B
RAD_PGT     EQU $E600       ; 288B  (36 tiles x 8B = 48x48px Live 360-deg Radar PGT!)
RAD_PCT     EQU $E720       ; 288B  (36 tiles x 8B = Live Radar PCT!)

; Enemy Tank Structs (4 x 8B = 32B at $E340):
;   +0: alive, +1..2: X (signed 16b), +3..4: Z (signed 16b), +5: fire_cd, +6: ai_phase, +7: spare
EN_TBL      EQU $E340

; Player 3D Ballistic 105mm Shell (with true vertical parabolic height & gravity!)
SH_ACT      EQU $E370
SH_X        EQU $E371       ; 2B signed world X
SH_Z        EQU $E373       ; 2B signed world Z
SH_VX       EQU $E375       ; 1B signed horizontal vx
SH_VZ       EQU $E376       ; 1B signed horizontal vz
SH_Y        EQU $E377       ; 2B signed height x4 (muzzle = 32, ground = 0!)
SH_VY       EQU $E379       ; 2B signed vertical vel x4 (+ = rising, gravity = -5/frame!)
SH_DIST     EQU $E37B       ; 1B distance traveled (for impact spotting)

; Enemy Incoming Shell
ESH_ACT     EQU $E37C
ESH_X       EQU $E37D       ; 2B
ESH_Z       EQU $E37F       ; 2B
ESH_VX      EQU $E381       ; 1B
ESH_VZ      EQU $E382       ; 1B
ESH_LIFE    EQU $E383

V_FRAME     EQU $E400
TK_MODE     EQU $E402       ; 0=COMBAT, 1=DESTROYED
PL_X        EQU $E404       ; 2B signed
PL_Z        EQU $E406       ; 2B signed
PL_HDG      EQU $E408       ; 1B unsigned (0..255 = 360 deg)
PL_ARMOR    EQU $E409       ; 0..100%
PL_SCORE    EQU $E40A       ; 2B
PL_KILLS    EQU $E40C       ; 1B
WAVE_NUM    EQU $E40D       ; 1..99
EN_ALIVE    EQU $E40E       ; 0..4
GUN_ELEV    EQU $E40F       ; 1B (0..20 degrees! Adjusted via [W/S]!)
RELOAD_TMR  EQU $E410
FLASH_TMR   EQU $E411
EXP_TMR     EQU $E412       ; 3D Hit Explosion / Dirt Plume Splash timer
EXP_TYPE    EQU $E413       ; 1=DIRECT HIT (Amber/Red), 2=GROUND SPLASH (White/Gray)
EXP_WX      EQU $E414       ; 2B impact world X
EXP_WZ      EQU $E416       ; 2B impact world Z
LOCK_ON     EQU $E418       ; 1 = enemy tank aligned in periscope!
NEAR_DIST   EQU $E419       ; laser rangefinder distance to locked/nearest tank (units)
MSG_ID      EQU $E41A       ; 0=PATROL, 1=LOCKED, 2=HIT!, 3=WAVE!, 4=HULL HIT, 5=DEAD, 6=SHORT, 7=OVER
MSG_TMR     EQU $E41B
GND_PH      EQU $E41C
WIND_X      EQU $E41D       ; signed crosswind (+2 m/s East -> drifts shell right!)

SFX_TMR     EQU $E41E
SFX_TYPE    EQU $E41F

K_L         EQU $E420
K_R         EQU $E421
K_U         EQU $E422
K_D         EQU $E423
K_FIRE      EQU $E424       ; Z / SPACE
K_RST       EQU $E425       ; R
K_ELU       EQU $E426       ; W / Q (Elevate Barrel +1 deg)
K_ELD       EQU $E427       ; S / A (Depress Barrel -1 deg)
OLD_FIRE    EQU $E428
OLD_RST     EQU $E429
OLD_ELU     EQU $E42A
OLD_ELD     EQU $E42B

TMP_0       EQU $E430
TMP_1       EQU $E431
TMP_2       EQU $E432
TMP_3       EQU $E433
TMP_4       EQU $E434
TMP_5       EQU $E435
CAM_RX      EQU $E436
CAM_RZ      EQU $E437
CUR_SIN     EQU $E438
CUR_COS     EQU $E439
OBJ_SX      EQU $E43A
OBJ_SY      EQU $E43B
OBJ_SZ      EQU $E43C
OBJ_COL     EQU $E43D
T4_TID      EQU $E440
T4_COL      EQU $E441
T4_ROW      EQU $E442
T4_ATTR     EQU $E443
T4_BUF      EQU $E448       ; 8B
LINE_STR    EQU $E460       ; 64B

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

    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 128
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL INIT_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL RENDER_PERISCOPE
    CALL UPLOAD_VIEWPORT
    CALL RENDER_RADAR_360
    CALL RENDER_CONSOLE
    CALL BLIT_PNT_FULL
    CALL UPDATE_SAT
    CALL BLIT_SAT
    EI

    CALL READ_INPUTS
    CALL TANK_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    XOR A
    LD (TK_MODE), A
    LD (PL_HDG), A
    LD (PL_KILLS), A
    LD (RELOAD_TMR), A
    LD (FLASH_TMR), A
    LD (EXP_TMR), A
    LD (LOCK_ON), A
    LD (MSG_ID), A
    LD (MSG_TMR), A
    LD (GND_PH), A
    LD (SH_ACT), A
    LD (ESH_ACT), A
    LD HL, 0
    LD (PL_X), HL
    LD (PL_Z), HL
    LD (PL_SCORE), HL
    LD A, 100
    LD (PL_ARMOR), A
    LD A, 1
    LD (WAVE_NUM), A
    LD A, 4                 ; Start barrel at +04 deg (short for 240m -> player calculates & dials +09!)
    LD (GUN_ELEV), A
    LD A, 2                 ; +2 m/s East crosswind!
    LD (WIND_X), A
    CALL SPAWN_WAVE
    RET

SPAWN_WAVE:
    LD HL, WAVE_SPAWNS
    LD DE, EN_TBL
    LD BC, 32
    LDIR
    LD A, 4
    LD (EN_ALIVE), A
    RET

; ============================================================================
; 360-DEG TANK MOVEMENT, TRUE 3D PARABOLIC BALLISTICS & ENEMY AI
; ============================================================================
TANK_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .tu_md
    CALL INIT_GAME
    LD A, 1
    CALL PLAY_SFX
    RET
.tu_md:
    LD A, (TK_MODE)
    OR A
    RET NZ

    LD A, (RELOAD_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (RELOAD_TMR), A
.t1:
    LD A, (FLASH_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (FLASH_TMR), A
.t2:
    LD A, (EXP_TMR)
    OR A
    JR Z, .t3
    DEC A
    LD (EXP_TMR), A
.t3:
    LD A, (MSG_TMR)
    OR A
    JR Z, .el_ctl
    DEC A
    LD (MSG_TMR), A

.el_ctl:
    ; 0) Gun Barrel Elevation Control [W/Q]: +1 deg, [S/A]: -1 deg (0..20 deg)!
    LD A, (K_ELU)
    LD HL, OLD_ELU
    CALL EDGE_KEY
    OR A
    JR Z, .el_dn
    LD A, (GUN_ELEV)
    CP 20
    JR NC, .t_ctl
    INC A
    LD (GUN_ELEV), A
    LD A, 1                 ; Crisp mechanical elevation click!
    CALL PLAY_SFX
    JR .t_ctl
.el_dn:
    LD A, (K_ELD)
    LD HL, OLD_ELD
    CALL EDGE_KEY
    OR A
    JR Z, .t_ctl
    LD A, (GUN_ELEV)
    OR A
    JR Z, .t_ctl
    DEC A
    LD (GUN_ELEV), A
    LD A, 1
    CALL PLAY_SFX

.t_ctl:
    ; 1) Rotate Hull/Turret 360 deg (Left = -2, Right = +2)
    LD A, (K_L)
    OR A
    JR Z, .r_chk
    LD A, (PL_HDG)
    SUB 2
    LD (PL_HDG), A
    JR .drv_chk
.r_chk:
    LD A, (K_R)
    OR A
    JR Z, .drv_chk
    LD A, (PL_HDG)
    ADD A, 2
    LD (PL_HDG), A

.drv_chk:
    LD A, (PL_HDG)
    LD E, A
    LD D, 0
    LD HL, DATA_SIN
    ADD HL, DE
    LD A, (HL)
    LD (CUR_SIN), A
    LD HL, DATA_COS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_COS), A

    ; 2) Drive Forward / Reverse along exact 360-deg heading vector
    LD A, (K_U)
    OR A
    JR Z, .d_rev
    LD HL, GND_PH
    INC (HL)
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A
    SRA A
    CALL ADD_PLX_S8
    LD A, (CUR_COS)
    SRA A
    SRA A
    SRA A
    SRA A
    CALL ADD_PLZ_S8
    JR .fire_chk
.d_rev:
    LD A, (K_D)
    OR A
    JR Z, .fire_chk
    LD HL, GND_PH
    DEC (HL)
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A
    SRA A
    NEG
    CALL ADD_PLX_S8
    LD A, (CUR_COS)
    SRA A
    SRA A
    SRA A
    SRA A
    NEG
    CALL ADD_PLZ_S8

.fire_chk:
    ; 3) [Z / SPACE] Fire 105mm Main Cannon strictly from CENTER MUZZLE with Parabolic Elevation!
    LD A, (K_FIRE)
    LD HL, OLD_FIRE
    CALL EDGE_KEY
    OR A
    JR Z, .upd_sh
    LD A, (RELOAD_TMR)
    OR A
    JR NZ, .upd_sh
    LD A, (SH_ACT)
    OR A
    JR NZ, .upd_sh
    ; Launch 105mm ballistic shell from muzzle at (PL_X + vx*2, PL_Z + vz*2, Y = 32)!
    LD A, 1
    LD (SH_ACT), A
    XOR A
    LD (SH_DIST), A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    SRA A                   ; vx = -8..+8 units/frame
    LD (SH_VX), A
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .m_x
    LD D, $FF
.m_x:
    LD HL, (PL_X)
    ADD HL, DE
    ADD HL, DE              ; Start 2 steps ahead at muzzle tip (centered!)
    LD (SH_X), HL

    LD A, (CUR_COS)
    SRA A
    SRA A
    SRA A                   ; vz = -8..+8 units/frame
    LD (SH_VZ), A
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .m_z
    LD D, $FF
.m_z:
    LD HL, (PL_Z)
    ADD HL, DE
    ADD HL, DE
    LD (SH_Z), HL

    ; Parabolic Initial Height Y = 32, Initial Vertical Velocity VY = GUN_ELEV * 4!
    LD HL, 32
    LD (SH_Y), HL
    LD A, (GUN_ELEV)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL              ; GUN_ELEV * 4 (0..80)
    LD (SH_VY), HL

    LD A, 22                ; Breech reload
    LD (RELOAD_TMR), A
    LD A, 5                 ; Centered muzzle flash!
    LD (FLASH_TMR), A
    LD A, 2                 ; 105mm cannon boom!
    CALL PLAY_SFX

.upd_sh:
    ; 4) Step True 3D Parabolic Ballistics (Velocity + Crosswind + Gravity Drop!)
    LD A, (SH_ACT)
    OR A
    JP Z, .upd_en

    ; Track forward distance (+8 units/frame)
    LD A, (SH_DIST)
    ADD A, 8
    JR NC, .sd_ok
    LD A, 255
.sd_ok:
    LD (SH_DIST), A

    ; X += SH_VX + Crosswind (every 4 frames: +1 East when WIND_X=2)
    LD A, (SH_VX)
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .sx_p
    LD D, $FF
.sx_p:
    LD HL, (SH_X)
    ADD HL, DE
    LD A, (V_FRAME)
    AND 3
    JR NZ, .no_wd
    INC HL                  ; Crosswind drift (+1 East)!
.no_wd:
    LD (SH_X), HL

    ; Z += SH_VZ
    LD A, (SH_VZ)
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .sz_p
    LD D, $FF
.sz_p:
    LD HL, (SH_Z)
    ADD HL, DE
    LD (SH_Z), HL

    ; True Parabolic Gravity: SH_Y += SH_VY; SH_VY -= 5!
    LD HL, (SH_Y)
    LD DE, (SH_VY)
    ADD HL, DE
    LD (SH_Y), HL
    LD HL, (SH_VY)
    LD DE, 5                ; Gravity = 5 units/frame^2!
    OR A
    SBC HL, DE
    LD (SH_VY), HL

    ; Check Direct Impact ONLY when shell is near tank armor height (SH_Y <= 96, i.e. <= 24 units high!)
    LD HL, (SH_Y)
    BIT 7, H
    JR NZ, .chk_hit         ; Hit ground -> check impact!
    LD A, H
    OR A
    JP NZ, .upd_en          ; Still arcing high overhead above tanks!
    LD A, L
    CP 88
    JP NC, .upd_en          ; Still high in parabolic arc!

.chk_hit:
    ; Check Direct Hit vs all 4 Enemy Tanks (|SH_X - EN_X| < 22 && |SH_Z - EN_Z| < 22)!
    LD IX, EN_TBL
    LD B, 4
.ht_l:
    LD A, (IX+0)
    OR A
    JP Z, .ht_nx
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (SH_X)
    OR A
    SBC HL, DE
    CALL ABS_HL
    LD A, H
    OR A
    JP NZ, .ht_nx
    LD A, L
    CP 22
    JP NC, .ht_nx
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (SH_Z)
    OR A
    SBC HL, DE
    CALL ABS_HL
    LD A, H
    OR A
    JP NZ, .ht_nx
    LD A, L
    CP 22
    JP NC, .ht_nx

    ; DIRECT BALLISTIC HIT!! ENEMY PANZER DESTROYED!!
    LD (IX+0), 0
    XOR A
    LD (SH_ACT), A
    LD A, 18
    LD (EXP_TMR), A
    LD A, 1                 ; 1 = Fiery Direct Hit Explosion!
    LD (EXP_TYPE), A
    LD L, (IX+1)
    LD H, (IX+2)
    LD (EXP_WX), HL
    LD L, (IX+3)
    LD H, (IX+4)
    LD (EXP_WZ), HL
    LD HL, (PL_SCORE)
    LD DE, 200
    ADD HL, DE
    LD (PL_SCORE), HL
    LD HL, PL_KILLS
    INC (HL)
    LD HL, EN_ALIVE
    DEC (HL)
    LD A, 2                 ; "DIRECT HIT!! ENEMY PANZER DESTROYED!!"
    LD (MSG_ID), A
    LD A, 45
    LD (MSG_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (EN_ALIVE)
    OR A
    JP NZ, .upd_en
    LD HL, WAVE_NUM
    INC (HL)
    LD HL, (PL_SCORE)
    LD DE, 500
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 3
    LD (MSG_ID), A
    LD A, 50
    LD (MSG_TMR), A
    CALL SPAWN_WAVE
    JP .upd_en

.ht_nx:
    LD DE, 8
    ADD IX, DE
    DEC B
    JP NZ, .ht_l

    ; Did shell impact the ground (SH_Y <= 0)?
    LD HL, (SH_Y)
    BIT 7, H
    JR NZ, .gnd_hit
    LD A, H
    OR L
    JR NZ, .upd_en

.gnd_hit:
    ; GROUND IMPACT SPLASH + REAL GUNNER SPOTTING FEEDBACK (SHORT vs OVER)!
    XOR A
    LD (SH_ACT), A
    LD A, 14
    LD (EXP_TMR), A
    LD A, 2                 ; 2 = White/Gray Ground Dirt Plume Splash!
    LD (EXP_TYPE), A
    LD HL, (SH_X)
    LD (EXP_WX), HL
    LD HL, (SH_Z)
    LD (EXP_WZ), HL
    ; Compare shell impact distance (SH_DIST/2) against NEAR_DIST (in 2-unit steps -> SH_DIST vs NEAR_DIST*2)!
    LD A, (NEAR_DIST)
    ADD A, A                ; target world dist
    JR NC, .gd_c
    LD A, 255
.gd_c:
    LD B, A
    LD A, (SH_DIST)
    CP B
    LD A, 6                 ; 6 = "SHOT SHORT! RAISE ELEVATION [W]!"
    JR C, .gd_m
    LD A, 7                 ; 7 = "SHOT OVER! LOWER ELEVATION [S]!"
.gd_m:
    LD (MSG_ID), A
    LD A, 42
    LD (MSG_TMR), A
    LD A, 3                 ; Earth thud SFX
    CALL PLAY_SFX

.upd_en:
    ; 5) Autonomous Enemy Tank AI (gentle flanking + enemy shells)
    LD A, (V_FRAME)
    AND 3
    JP NZ, .upd_esh
    LD IX, EN_TBL
    LD B, 4
.ai_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ai_nx
    ; Subtle lateral patrol oscillation so tanks aren't stationary targets
    LD A, (V_FRAME)
    AND 32
    LD E, (IX+1)
    LD D, (IX+2)
    JR Z, .ax_p
    DEC DE
    JR .ax_s
.ax_p:
    INC DE
.ax_s:
    LD (IX+1), E
    LD (IX+2), D

    LD A, (IX+5)
    OR A
    JR Z, .ai_fr
    DEC (IX+5)
    JR .ai_nx
.ai_fr:
    LD (IX+5), 75
    LD A, (ESH_ACT)
    OR A
    JR NZ, .ai_nx
    LD A, 1
    LD (ESH_ACT), A
    LD L, (IX+1)
    LD H, (IX+2)
    LD (ESH_X), HL
    LD L, (IX+3)
    LD H, (IX+4)
    LD (ESH_Z), HL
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
    LD A, L
    LD (ESH_VX), A
    LD HL, (PL_Z)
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
    LD A, L
    LD (ESH_VZ), A
    LD A, 45
    LD (ESH_LIFE), A
.ai_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ai_l

.upd_esh:
    LD A, (ESH_ACT)
    OR A
    RET Z
    LD A, (ESH_VX)
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .esx
    LD D, $FF
.esx:
    LD HL, (ESH_X)
    ADD HL, DE
    LD (ESH_X), HL
    LD A, (ESH_VZ)
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .esz
    LD D, $FF
.esz:
    LD HL, (ESH_Z)
    ADD HL, DE
    LD (ESH_Z), HL

    LD HL, (ESH_X)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    CALL ABS_HL
    LD A, H
    OR A
    JR NZ, .esh_lf
    LD A, L
    CP 14
    JR NC, .esh_lf
    LD HL, (ESH_Z)
    LD DE, (PL_Z)
    OR A
    SBC HL, DE
    CALL ABS_HL
    LD A, H
    OR A
    JR NZ, .esh_lf
    LD A, L
    CP 14
    JR NC, .esh_lf
    XOR A
    LD (ESH_ACT), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_ARMOR)
    SUB 20
    JR NC, .ar_ok
    XOR A
.ar_ok:
    LD (PL_ARMOR), A
    OR A
    JR NZ, .ar_ht
    LD A, 1
    LD (TK_MODE), A
    LD A, 5
    LD (MSG_ID), A
    LD A, 99
    LD (MSG_TMR), A
    RET
.ar_ht:
    LD A, 4
    LD (MSG_ID), A
    LD A, 32
    LD (MSG_TMR), A
    RET
.esh_lf:
    LD HL, ESH_LIFE
    DEC (HL)
    RET NZ
    XOR A
    LD (ESH_ACT), A
    RET

ADD_PLX_S8:
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .apx
    LD D, $FF
.apx:
    LD HL, (PL_X)
    ADD HL, DE
    LD (PL_X), HL
    RET

ADD_PLZ_S8:
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .apz
    LD D, $FF
.apz:
    LD HL, (PL_Z)
    ADD HL, DE
    LD (PL_Z), HL
    RET

ABS_HL:
    BIT 7, H
    RET Z
    LD A, H
    CPL
    LD H, A
    LD A, L
    CPL
    LD L, A
    INC HL
    RET

; ============================================================================
; 3D ARMORED PERISCOPE RENDERER (SKYLINE + BUNKERS + TANKS + 3D ARCING SHELL + CENTER CANNON!)
; ============================================================================
RENDER_PERISCOPE:
    LD HL, SCR_PGT
    LD DE, SCR_PGT + 1
    LD BC, 4095
    LD (HL), 0
    LDIR

    LD A, (PL_HDG)
    LD E, A
    LD D, 0
    LD HL, DATA_SIN
    ADD HL, DE
    LD A, (HL)
    LD (CUR_SIN), A
    LD HL, DATA_COS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_COS), A

    ; 1) Fill 32 Columns of Midnight Tactical Sky + Jagged Emerald Battlezone Ridge + Grid Ground!
    XOR A
    LD (TMP_0), A
.tk_col:
    LD A, (PL_HDG)
    SRL A
    SRL A
    LD HL, TMP_0
    ADD A, (HL)
    AND 63
    LD E, A
    LD D, 0
    LD HL, DATA_RIDGE
    ADD HL, DE
    LD B, (HL)
    LD A, 56
    SUB B
    LD (TMP_1), A

    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_2), A

    XOR A
    LD (TMP_3), A
.tk_tr:
    LD A, (TMP_3)
    ADD A, $D0
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD A, (TMP_3)
    CP 4
    JR NC, .tk_mid
    LD A, $11
    LD B, 8
.f_ns: LD (HL), A
       INC HL
       DJNZ .f_ns
    JR .tk_tn

.tk_mid:
    CP 7
    JR NC, .tk_gnd
    LD A, (TMP_3)
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD B, 8
.f_rg:
    LD A, C
    LD DE, TMP_1
    EX DE, HL
    CP (HL)
    EX DE, HL
    LD A, $11
    JR C, .rg_w
    LD A, (TMP_1)
    CP C
    LD A, $33
    JR Z, .rg_w
    LD A, C
    CP 55
    LD A, $33
    JR Z, .rg_w
    LD A, $22
.rg_w:
    LD (HL), A
    INC HL
    INC C
    DJNZ .f_rg
    JR .tk_tn

.tk_gnd:
    LD A, (TMP_3)
    LD B, A
    LD A, (GND_PH)
    SRL A
    SRL A
    ADD A, B
    AND 3
    LD A, $11
    JR NZ, .gn_f
    LD A, $21
.gn_f:
    LD B, 8
.f_gf: LD (HL), A
       INC HL
       DJNZ .f_gf
    LD A, (TMP_3)
    LD B, A
    LD A, (GND_PH)
    SRL A
    SRL A
    ADD A, B
    AND 3
    JR NZ, .tk_tn
    LD A, (TMP_3)
    ADD A, $C0
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD (HL), $AA

.tk_tn:
    LD HL, TMP_3
    INC (HL)
    LD A, (HL)
    CP 16
    JP C, .tk_tr

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 32
    JP C, .tk_col

    ; 2) Draw 4 3D Armored Bunkers
    LD HL, BUNKER_TBL
    LD B, 4
.bk_l:
    PUSH BC
    PUSH HL
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD C, (HL)
    INC HL
    LD B, (HL)
    CALL WORLD_TO_CAM
    LD A, (CAM_RZ)
    CP 14
    JR C, .bk_nx
    CP 127
    JR NC, .bk_nx
    CALL DRAW_3D_BUNKER
.bk_nx:
    POP HL
    LD DE, 4
    ADD HL, DE
    POP BC
    DJNZ .bk_l

    ; 3) Draw 4 Autonomous 3D Enemy Tanks + Laser Rangefinder & Gun-Sight [LOCK]!
    XOR A
    LD (LOCK_ON), A
    LD A, 255
    LD (NEAR_DIST), A
    LD IX, EN_TBL
    LD B, 4
.en_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .en_nx
    LD E, (IX+1)
    LD D, (IX+2)
    LD C, (IX+3)
    LD B, (IX+4)
    CALL WORLD_TO_CAM
    LD A, (CAM_RZ)
    CP 10
    JR C, .en_nx
    CP 127
    JR NC, .en_nx
    CALL DRAW_3D_ENEMY_TANK
.en_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .en_l

    ; 4) Draw 3D Parabolic Outgoing 105mm Tracer Shell (strictly projected with SH_Y height!)
    LD A, (SH_ACT)
    OR A
    JR Z, .dr_esh
    LD DE, (SH_X)
    LD BC, (SH_Z)
    CALL WORLD_TO_CAM
    LD A, (CAM_RZ)
    CP 4
    JR C, .dr_esh
    CP 127
    JR NC, .dr_esh
    CALL DRAW_3D_BALLISTIC_SHELL

.dr_esh:
    ; Incoming Enemy Shell
    LD A, (ESH_ACT)
    OR A
    JR Z, .dr_exp
    LD DE, (ESH_X)
    LD BC, (ESH_Z)
    CALL WORLD_TO_CAM
    LD A, (CAM_RZ)
    CP 8
    JR C, .dr_exp
    CP 127
    JR NC, .dr_exp
    LD A, $91
    CALL DRAW_3D_FLAT_SHELL

.dr_exp:
    ; 5) 3D Hit Explosion OR Ground Dirt-Plume Splash at exact world impact (EXP_WX, EXP_WZ)!
    LD A, (EXP_TMR)
    OR A
    JR Z, .dr_gun
    LD DE, (EXP_WX)
    LD BC, (EXP_WZ)
    CALL WORLD_TO_CAM
    LD A, (CAM_RZ)
    CP 6
    JR C, .dr_gun
    CP 127
    JR NC, .dr_gun
    CALL PROJECT_CAM
    JR C, .dr_gun
    LD A, (EXP_TYPE)
    CP 1
    JR Z, .ex_hit
    ; Ground Dirt Plume Splash (tall White/Gray column so gunner can spot SHORT vs OVER!)
    LD A, (OBJ_SX)
    SUB 4
    LD B, A
    LD C, 8
    LD A, (OBJ_SY)
    SUB 18
    LD D, A
    LD E, 18
    LD A, $E1               ; Bright Silver/White Earth Plume!
    CALL FILL_3D_BOX
    JR .dr_gun
.ex_hit:
    LD A, (OBJ_SX)
    SUB 8
    LD B, A
    LD C, 16
    LD A, (OBJ_SY)
    SUB 16
    LD D, A
    LD E, 16
    LD A, $B1               ; Fiery Amber Direct Hit Explosion!
    CALL FILL_3D_BOX

.dr_gun:
    ; 6) Draw Centered Tapered 105mm Tank Cannon Barrel (rises with GUN_ELEV!)
    ;    Sits dead-center at x = 120..135 (cols 15..16), rising from y = 127 up to (106 - GUN_ELEV/2)!
    LD A, (GUN_ELEV)
    SRL A
    LD B, A
    LD A, 106
    SUB B                   ; muzzle tip Y (96..106!)
    LD D, A
    LD A, 128
    SUB D                   ; barrel height (22..32px!)
    LD E, A
    CALL FILL_GUN_BARREL
    RET

; Draw tapered centered 105mm Tank Barrel (muzzle brake + tapered tube + wide mantlet base!)
FILL_GUN_BARREL:
    LD A, D
    LD (TMP_3), A
    XOR A
    LD (TMP_4), A           ; dy from muzzle tip (0..31)
.gb_y:
    LD A, (TMP_3)
    CP 128
    RET NC
    LD A, (TMP_4)
    CP 2
    JR NC, .gb_m1
    LD B, $0C               ; Muzzle rim left (dark bore center!)
    LD C, $30               ; Muzzle rim right
    JR .gb_dr
.gb_m1:
    CP 5
    JR NC, .gb_m2
    LD B, $1F               ; Muzzle brake
    LD C, $F8
    JR .gb_dr
.gb_m2:
    CP 15
    JR NC, .gb_m3
    LD B, $0F               ; Sleek 105mm tube
    LD C, $F0
    JR .gb_dr
.gb_m3:
    CP 22
    JR NC, .gb_m4
    LD B, $1F               ; Bore evacuator
    LD C, $F8
    JR .gb_dr
.gb_m4:
    LD B, $3F               ; Armored mantlet base
    LD C, $FC
.gb_dr:
    LD A, (TMP_3)
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (TMP_3)
    AND 7
    OR 15*8                 ; col 15 (x = 120..127)
    LD L, A
    LD (HL), B
    LD A, H
    ADD A, $10
    LD H, A
    LD (HL), $E1            ; Shaded Steel Gray left half
    LD A, H
    SUB $10
    LD H, A
    LD A, L
    ADD A, 8                ; col 16 (x = 128..135)
    LD L, A
    LD (HL), C
    LD A, H
    ADD A, $10
    LD H, A
    LD (HL), $F1            ; Sunlit White right highlight!
    LD HL, TMP_3
    INC (HL)
    LD HL, TMP_4
    INC (HL)
    DEC E
    JR NZ, .gb_y
    RET

; Project & Draw Player's 3D Parabolic Arcing Tracer Shell (centered from barrel, rising & dropping with SH_Y!)
DRAW_3D_BALLISTIC_SHELL:
    CALL PROJECT_CAM        ; -> OBJ_SX, OBJ_SY (ground Y at shell's Z), TMP_5 = inv_z!
    RET C
    ; Subtract projected height: dy_h = ((SH_Y >> 2) * inv_z) >> 6!
    LD HL, (SH_Y)
    BIT 7, H
    JR NZ, .sh_gnd
    SRL H
    RR L
    SRL H
    RR L                    ; world height H_u = SH_Y >> 2 (0..255)
    LD A, H
    OR A
    LD A, L
    JR Z, .sh_h0
    LD A, 255
.sh_h0:
    LD B, A                 ; height (0..255)
    LD A, (TMP_5)           ; inv_z
    CALL MUL_U8_U8_SHR6     ; screen pixels above ground!
    LD B, A
    LD A, (OBJ_SY)
    SUB B
    JR NC, .sh_yok
    LD A, 4                 ; clamp top of viewport
    JR .sh_yok
.sh_gnd:
    LD A, (OBJ_SY)
.sh_yok:
    CP 4
    JR NC, .sh_yc
    LD A, 4
.sh_yc:
    LD D, A                 ; exact parabolic shell screen Y!
    LD A, (OBJ_SX)          ; EXACT projected screen X (FIXED: never uses invalid LD B,(addr)!)
    SUB 2
    JR NC, .sh_xc
    LD A, 4
.sh_xc:
    LD B, A
    LD C, 4                 ; compact crisp glowing tracer shell!
    LD E, 4
    LD A, $71               ; Bright Electric Cyan 105mm Tracer Shell!
    JP FILL_3D_BOX

DRAW_3D_FLAT_SHELL:
    PUSH AF
    CALL PROJECT_CAM
    JR NC, .fs_ok
    POP AF
    RET
.fs_ok:
    POP AF
    LD (OBJ_COL), A
    LD A, (OBJ_SX)
    SUB 2
    LD B, A
    LD C, 4
    LD A, (OBJ_SY)
    SUB 5
    LD D, A
    LD E, 4
    LD A, (OBJ_COL)
    JP FILL_3D_BOX

; Transform world (DE=X, BC=Z) relative to (PL_X, PL_Z, PL_HDG) -> signed (CAM_RX, CAM_RZ)!
WORLD_TO_CAM:
    EX DE, HL
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_4), A

    LD H, B
    LD L, C
    LD DE, (PL_Z)
    OR A
    SBC HL, DE
    SRA H
    RR L
    LD A, L
    LD (TMP_5), A

    LD A, (TMP_4)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_SHR6
    LD C, A
    PUSH BC
    LD A, (TMP_5)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_SHR6
    POP BC
    LD B, A
    LD A, C
    SUB B
    LD (CAM_RX), A

    LD A, (TMP_4)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_SHR6
    LD C, A
    PUSH BC
    LD A, (TMP_5)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_SHR6
    POP BC
    ADD A, C
    LD (CAM_RZ), A
    RET

DRAW_3D_BUNKER:
    CALL PROJECT_CAM
    RET C
    LD A, (OBJ_SX)
    LD HL, OBJ_SZ
    SUB (HL)
    JR NC, .b1
    LD A, 4
.b1:
    LD B, A
    LD A, (OBJ_SZ)
    ADD A, A
    LD C, A
    LD A, (OBJ_SY)
    LD HL, OBJ_SZ
    SUB (HL)
    LD D, A
    LD E, (HL)
    LD A, $51
    JP FILL_3D_BOX

DRAW_3D_ENEMY_TANK:
    CALL PROJECT_CAM
    RET C
    ; Update NEAR_DIST only if not yet locked on (closest on-screen visible tank!)
    LD A, (LOCK_ON)
    OR A
    JR NZ, .chk_lk
    LD A, (CAM_RZ)
    LD HL, NEAR_DIST
    CP (HL)
    JR NC, .chk_lk
    LD (HL), A
.chk_lk:
    LD A, (OBJ_SX)
    SUB 128
    BIT 7, A
    JR Z, .lk_p
    NEG
.lk_p:
    CP 22
    JR NC, .tk_dr
    LD A, 1
    LD (LOCK_ON), A
    ; Locked target ALWAYS takes priority on the Laser Rangefinder (LRF)!
    LD A, (CAM_RZ)
    LD (NEAR_DIST), A

.tk_dr:
    LD A, (OBJ_SZ)
    CP 4
    JR NC, .sz_ok
    LD A, 4
.sz_ok:
    LD (OBJ_SZ), A
    LD B, A
    LD A, (OBJ_SX)
    SUB B
    JR NC, .tx1
    LD A, 4
.tx1:
    LD B, A
    LD A, (OBJ_SZ)
    ADD A, A
    LD C, A
    LD A, (OBJ_SZ)
    SRL A
    INC A
    LD E, A
    LD A, (OBJ_SY)
    SUB E
    LD D, A
    LD A, $B1               ; Warm Amber Armored Hull!
    CALL FILL_3D_BOX

    LD A, (OBJ_SZ)
    SRL A
    INC A
    LD B, A
    LD A, (OBJ_SX)
    SUB B
    JR NC, .tu1
    LD A, 4
.tu1:
    LD B, A
    LD A, (OBJ_SZ)
    LD C, A
    LD A, (OBJ_SZ)
    SRL A
    INC A
    LD E, A
    LD A, (OBJ_SY)
    SUB E
    SUB E
    INC A
    LD D, A
    LD A, $91               ; Crimson Armored Turret!
    CALL FILL_3D_BOX

    LD A, (OBJ_SX)
    SUB 2
    LD B, A
    LD C, 4
    LD A, (OBJ_SY)
    LD HL, OBJ_SZ
    SUB (HL)
    LD D, A
    LD E, 3
    LD A, $F1               ; White Cannon Muzzle Glint!
    JP FILL_3D_BOX

PROJECT_CAM:
    LD A, (CAM_RZ)
    LD E, A
    LD D, 0
    LD HL, DATA_INVZ
    ADD HL, DE
    LD A, (HL)
    LD (TMP_5), A

    LD A, (CAM_RX)
    LD B, A
    LD A, (TMP_5)
    CALL MUL_S8_U8_SHR5
    ADD A, 128
    LD C, A
    LD A, (CAM_RX)
    BIT 7, A
    JR NZ, .pc_neg
    LD A, C
    CP 128
    JR C, .pc_clip
    CP 244
    JR NC, .pc_clip
    JR .pc_ok
.pc_neg:
    LD A, C
    CP 128
    JR NC, .pc_clip
    CP 12
    JR C, .pc_clip
.pc_ok:
    LD (OBJ_SX), A
    LD A, (TMP_5)
    SRL A
    SRL A
    ADD A, 56
    CP 122
    JR C, .sy_ok
    LD A, 122
.sy_ok:
    LD (OBJ_SY), A
    LD A, (TMP_5)
    SRL A
    SRL A
    SRL A
    ADD A, 2
    CP 26
    JR C, .sz_s
    LD A, 26
.sz_s:
    LD (OBJ_SZ), A
    OR A
    RET
.pc_clip:
    SCF
    RET

FILL_3D_BOX:
    LD (OBJ_COL), A
    LD A, B
    SRL A
    SRL A
    SRL A
    LD (TMP_1), A
    LD A, C
    SRL A
    SRL A
    SRL A
    INC A
    LD (TMP_2), A
    LD A, D
    LD (TMP_3), A
.fb_y:
    LD A, (TMP_3)
    CP 126
    RET NC
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (TMP_1)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (TMP_3)
    AND 7
    OR B
    LD L, A
    LD A, (TMP_2)
    LD B, A
.fb_x:
    LD (HL), $7E
    LD A, H
    ADD A, $10
    LD H, A
    LD A, (OBJ_COL)
    LD (HL), A
    LD A, H
    SUB $10
    LD H, A
    LD A, L
    ADD A, 8
    LD L, A
    DJNZ .fb_x
    LD HL, TMP_3
    INC (HL)
    DEC E
    JR NZ, .fb_y
    RET

UPLOAD_VIEWPORT:
    LD HL, SCR_PGT
    LD DE, VRAM_PGT0
    LD BC, 4096
    CALL VDP_LDIRVM
    LD HL, SCR_PCT
    LD DE, VRAM_PCT0
    LD BC, 4096
    CALL VDP_LDIRVM
    RET

; ============================================================================
; LIVE 48x48px 360-DEG HEADING-UP TACTICAL RADAR SCOPE (BANK 2 TILES 16..51!)
; ============================================================================
RENDER_RADAR_360:
    LD HL, RAD_PGT
    LD DE, RAD_PGT + 1
    LD BC, 287
    LD (HL), 0
    LDIR
    LD HL, RAD_PCT
    LD DE, RAD_PCT + 1
    LD BC, 287
    LD (HL), $31
    LDIR

    LD B, 1
.rf_h:
    LD C, 1
    CALL RAD_PLOT_BC_EM
    LD C, 46
    CALL RAD_PLOT_BC_EM
    INC B
    LD A, B
    CP 47
    JR C, .rf_h
    LD C, 1
.rf_v:
    LD B, 1
    CALL RAD_PLOT_BC_EM
    LD B, 46
    CALL RAD_PLOT_BC_EM
    INC C
    LD A, C
    CP 47
    JR C, .rf_v

    XOR A
    LD (TMP_0), A
.fv_l:
    LD A, (TMP_0)
    LD D, A
    LD A, 24
    SUB D
    LD C, A
    LD A, 24
    SUB D
    LD B, A
    CALL RAD_PLOT_BC_EM
    LD A, (TMP_0)
    LD D, A
    LD A, 24
    SUB D
    LD C, A
    LD A, 24
    ADD A, D
    LD B, A
    CALL RAD_PLOT_BC_EM
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 18
    JR C, .fv_l

    LD B, 24
    LD C, 24
    LD A, $F1
    CALL RAD_PLOT_BC_COL

    LD IX, EN_TBL
    LD B, 4
.re_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .re_nx
    LD E, (IX+1)
    LD D, (IX+2)
    LD C, (IX+3)
    LD B, (IX+4)
    CALL WORLD_TO_CAM
    LD A, (CAM_RX)
    SRA A
    SRA A
    ADD A, 24
    CP 4
    JR C, .re_nx
    CP 44
    JR NC, .re_nx
    LD B, A
    LD A, (CAM_RZ)
    SRA A
    SRA A
    LD C, A
    LD A, 24
    SUB C
    CP 4
    JR C, .re_nx
    CP 44
    JR NC, .re_nx
    LD C, A
    LD A, $91
    CALL RAD_PLOT_BC_COL
    INC B
    LD A, $91
    CALL RAD_PLOT_BC_COL
    INC C
    LD A, $91
    CALL RAD_PLOT_BC_COL
    DEC B
    LD A, $91
    CALL RAD_PLOT_BC_COL
.re_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .re_l

    LD HL, RAD_PGT
    LD DE, VRAM_PGT2 + 16*8
    LD BC, 288
    CALL VDP_LDIRVM
    LD HL, RAD_PCT
    LD DE, VRAM_PCT2 + 16*8
    LD BC, 288
    CALL VDP_LDIRVM
    RET

RAD_PLOT_BC_EM:
    LD A, $31
RAD_PLOT_BC_COL:
    PUSH AF
    PUSH BC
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
    LD DE, RAD_PGT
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
    POP BC
    POP AF
    LD (HL), A
    RET

; ============================================================================
; HARDWARE SPRITES (BALLISTIC MIL-DOT RETICLE + CENTER MUZZLE FLASH -> max_spr/line <= 2!)
; ============================================================================
UPDATE_SAT:
    ; Sprite 0: Stadiametric Ballistic Drop Reticle shifts slightly UP as GUN_ELEV increases!
    LD A, (GUN_ELEV)
    SRL A
    LD B, A
    LD A, 54
    SUB B                   ; y = 44..54 matching barrel pitch!
    LD (RAM_SAT + 0), A
    LD A, 120               ; Dead-center X!
    LD (RAM_SAT + 1), A
    XOR A
    LD (RAM_SAT + 2), A
    LD A, (LOCK_ON)
    OR A
    LD A, 3                 ; Emerald idle
    JR Z, .us_c
    LD A, 9                 ; Crimson [LOCK]
.us_c:
    LD (RAM_SAT + 3), A

    ; Sprite 1: Centered 105mm Muzzle Flash right at the barrel tip!
    LD A, (FLASH_TMR)
    OR A
    JR Z, .no_fl
    LD A, (GUN_ELEV)
    SRL A
    LD B, A
    LD A, 98
    SUB B                   ; Right at muzzle tip!
    LD (RAM_SAT + 4), A
    LD A, 120               ; Dead-center X!
    LD (RAM_SAT + 5), A
    LD A, 4
    LD (RAM_SAT + 6), A
    LD A, 11                ; Amber Blast!
    LD (RAM_SAT + 7), A
    LD A, $D0
    LD (RAM_SAT + 8), A
    RET
.no_fl:
    LD A, $D0
    LD (RAM_SAT + 4), A
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 12
    JP VDP_LDIRVM

; ============================================================================
; BANK 2 HIGH-DENSITY 4x8 BALLISTIC FIRE-CONTROL CONSOLE + 360 RADAR
; ============================================================================
RENDER_CONSOLE:
    LD HL, RAM_PNT
    XOR A
    LD B, 0
.id0: LD (HL), A
      INC A
      INC HL
      DJNZ .id0
    XOR A
    LD B, 0
.id1: LD (HL), A
      INC A
      INC HL
      DJNZ .id1

    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    LD HL, RAM_PNT + 16*32
    LD B, 32
.bz_l: LD (HL), 1
       INC HL
       DJNZ .bz_l

    ; Place 6x6 Radar Scope (tiles 16..51) at cols 1..6, rows 17..22
    LD D, 16
    LD C, 17
.rp_y:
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
.rp_x:
    LD (HL), D
    INC D
    INC HL
    DJNZ .rp_x
    INC C
    LD A, C
    CP 23
    JR C, .rp_y

    LD A, 56
    LD (T4_TID), A

    ; Row 17: "IRON PANZER SIM  WAVE:01  SCORE:00000  KILLS:00"
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 48
    LDIR
    LD A, (WAVE_NUM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 22
    CALL FMT2_TO_DE
    LD HL, (PL_SCORE)
    LD DE, LINE_STR + 32
    CALL FMT5_TO_DE
    LD A, (PL_KILLS)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 45
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 8
    LD C, 17
    LD E, $F1
    CALL PUT_STR4_B2

    ; Row 18: "LRF:0240M  ELEV:+04  SOL:+09  WND:E+2  [LOCK]  "
    ; REAL BALLISTIC FIRE-CONTROL DATA (Range, Current Elevation, Computed Solution, Wind!)
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 48
    LDIR
    ; Laser Rangefinder = NEAR_DIST * 4 meters (since NEAR_DIST = world_dz / 2, 1 unit = 2m -> *4!)
    LD A, (NEAR_DIST)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, LINE_STR + 4
    CALL FMT4_TO_DE
    ; Current Gun Elevation (00..20 deg)
    LD A, (GUN_ELEV)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 17
    CALL FMT2_TO_DE
    ; Ballistic Computer Exact Elevation Solution: SOL = clamp(NEAR_DIST / 7, 1, 20)!
    ; (Matches exact g=5 parabolic impact at tank armor height!)
    LD A, (NEAR_DIST)
    LD B, 0
.sl_d:
    CP 7
    JR C, .sl_ok
    SUB 7
    INC B
    JR .sl_d
.sl_ok:
    LD A, B
    OR A
    JR NZ, .sl_nz
    LD A, 1
.sl_nz:
    CP 20
    JR C, .sl_c
    LD A, 20
.sl_c:
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 26
    CALL FMT2_TO_DE
    LD A, (LOCK_ON)
    OR A
    LD HL, STR_NLK
    JR Z, .lk_c
    LD HL, STR_LCK
.lk_c:
    LD DE, LINE_STR + 39
    LD BC, 6
    LDIR
    LD HL, LINE_STR
    LD B, 8
    LD C, 18
    LD E, $31
    CALL PUT_STR4_B2

    ; Row 19: "ARMOR:100%  HDG:360  105MM:READY   ENEMIES:04  "
    LD HL, TPL_R19
    LD DE, LINE_STR
    LD BC, 48
    LDIR
    LD A, (PL_ARMOR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 6
    CALL FMT3_TO_DE
    LD A, (PL_HDG)
    CALL HDG_TO_DEG
    LD DE, LINE_STR + 16
    CALL FMT3_TO_DE
    LD A, (RELOAD_TMR)
    OR A
    LD HL, STR_RDY
    JR Z, .rd_c
    LD HL, STR_RLD
.rd_c:
    LD DE, LINE_STR + 27
    LD BC, 6
    LDIR
    LD A, (EN_ALIVE)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 43
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 8
    LD C, 19
    LD E, $E1
    CALL PUT_STR4_B2

    ; Row 21: Live Fire-Control / Ballistic Spotting Banner!
    LD A, (MSG_TMR)
    OR A
    JR NZ, .show_msg
    LD A, (LOCK_ON)
    OR A
    LD A, 0
    JR Z, .show_m2
    LD A, 1
    JR .show_m2
.show_msg:
    LD A, (MSG_ID)
.show_m2:
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, DE
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *48!
    LD DE, MSG_TBL
    ADD HL, DE
    LD B, 8
    LD C, 21
    LD E, $B1
    CALL PUT_STR4_B2

    ; Row 23: Radar Label & Ballistic Controls
    LD HL, STR_RAD
    LD B, 1
    LD C, 23
    LD E, $31
    CALL PUT_STR4_B2

    LD HL, STR_CTRL
    LD B, 8
    LD C, 23
    LD E, $71
    CALL PUT_STR4_B2
    RET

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

; ============================================================================
; FIXED-POINT MATH, FORMATTERS, INPUTS & PSG 105MM CANNON SFX
; ============================================================================
MUL_S8_S8_SHR6:
    LD D, 0
    BIT 7, A
    JR Z, .s6_1
    NEG
    INC D
.s6_1:
    LD E, A
    LD A, B
    BIT 7, A
    JR Z, .s6_2
    NEG
    INC D
.s6_2:
    LD B, A
    PUSH DE
    LD HL, 0
    LD D, 0
    LD A, B
    OR A
    JR Z, .s6_0
.s6_l:
    ADD HL, DE
    DJNZ .s6_l
.s6_0:
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

MUL_S8_U8_SHR5:
    LD D, 0
    BIT 7, B
    JR Z, .s5_1
    LD C, A
    LD A, B
    NEG
    LD B, A
    LD A, C
    LD D, 1
.s5_1:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    JR Z, .s5_0
.s5_l:
    ADD HL, DE
    DJNZ .s5_l
.s5_0:
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

; Unsigned B * Unsigned A >> 6 -> Unsigned A
MUL_U8_U8_SHR6:
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    JR Z, .u6_0
.u6_l:
    ADD HL, DE
    DJNZ .u6_l
.u6_0:
    ADD HL, HL
    ADD HL, HL
    LD A, H
    RET

HDG_TO_DEG:
    LD L, A
    LD H, 0
    PUSH HL
    LD B, 104
    LD E, A
    LD D, 0
    LD HL, 0
    OR A
    JR Z, .hd_0
.hd_l:
    ADD HL, DE
    DJNZ .hd_l
.hd_0:
    LD E, H
    LD D, 0
    POP HL
    ADD HL, DE
    LD A, H
    OR L
    RET NZ
    LD HL, 360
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

FMT4_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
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
    LD BC, 7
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
    ; Row 5: bit 7 = Z (Fire), bit 4 = W (Elev +), bit 0 = S (Elev -)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5w
    LD A, 1
    LD (K_FIRE), A
.r5w:
    BIT 4, B
    JR NZ, .r5s
    LD A, 1
    LD (K_ELU), A
.r5s:
    BIT 0, B
    JR NZ, .r4q
    LD A, 1
    LD (K_ELD), A
.r4q:
    ; Row 4: bit 7 = R (Reset), bit 6 = Q (Elev +)
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r4q2
    LD A, 1
    LD (K_RST), A
.r4q2:
    BIT 6, B
    JR NZ, .r2a
    LD A, 1
    LD (K_ELU), A
.r2a:
    ; Row 2: bit 6 = A (Elev -)
    LD A, 2
    CALL SNSMAT
    BIT 6, A
    JR NZ, .joy
    LD A, 1
    LD (K_ELD), A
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
    LD A, 22
    JR Z, .st
    CP 2
    LD A, 14
    JR Z, .st
    LD A, 6
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_cn
    CP 3
    JR Z, .s_ht
    CP 4
    JR Z, .s_ex
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $3C
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_cn:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 18
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_ht:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 28
    CALL PSG_OUT
    LD A, 8
    LD E, 14
    CALL PSG_OUT
    RET
.s_ex:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 26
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

BUNKER_TBL:
    DW -80,  110
    DW  95,  140
    DW -110, -85
    DW  90,  -95

WAVE_SPAWNS:
    DB 1
    DW -6, 128              ; Enemy 0: ~256m directly ahead! Optimal ballistic ELEV = +09 deg!
    DB 58, 0, 0
    DB 1
    DW  56, 165             ; Enemy 1: ~330m forward-right! Optimal ballistic ELEV = +12 deg!
    DB 82, 1, 0
    DB 1
    DW 120,  20             ; Enemy 2: Flanking East (on 360 radar!)
    DB 100, 2, 0
    DB 1
    DW -95, -90             ; Enemy 3: Flanking Rear-West (on 360 radar!)
    DB 115, 3, 0

TPL_R17:    DB "IRON PANZER SIM  WAVE:01  SCORE:00000  KILLS:00", 0
TPL_R18:    DB "LRF:0240M  ELEV:+04  SOL:+09  WND:E+2  [SCAN]  ", 0
TPL_R19:    DB "ARMOR:100%  HDG:360  105MM:READY   ENEMIES:04  ", 0
STR_RDY:    DB "READY "
STR_RLD:    DB "RELOAD"
STR_LCK:    DB "[LOCK]"
STR_NLK:    DB "[SCAN]"
STR_RAD:    DB "RADAR 360 ", 0
STR_CTRL:   DB "L/R:ROT U/D:DRV W/S:ELEV [Z/SPC]:FIRE [R]:NEW  ", 0

; 47 chars + null = 48B stride!
MSG_TBL:
    DB "READ LRF & WIND - DIAL ELEV [W/S] BEFORE FIRE! ", 0   ; 0
    DB "TARGET LOCKED! MATCH ELEV TO SOL & LEAD WIND!  ", 0   ; 1
    DB "DIRECT BALLISTIC HIT!! PANZER DESTROYED! +200  ", 0   ; 2
    DB "WAVE CLEARED!! +500 BONUS! NEW ARMOR INBOUND!  ", 0   ; 3
    DB "WARNING: ENEMY SHELL IMPACT!! ARMOR -20%!!     ", 0   ; 4
    DB "HULL BREACHED!! TANK DESTROYED! [R]:NEW BATTLE ", 0   ; 5
    DB "SHOT SHORT!! DIRT SPLASH! RAISE ELEV [W]!!     ", 0   ; 6
    DB "SHOT OVER!! OVERSHOT TGT! LOWER ELEV [S]!!     ", 0   ; 7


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
DATA_PGT2:
    INCBIN "build/wave5_assets/tk_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave5_assets/tk_pct2.bin"
DATA_SGT:
    INCBIN "build/wave5_assets/tk_sgt.bin"
DATA_INVZ:
    INCBIN "build/wave5_assets/fl_invz.bin"
DATA_SIN:
    INCBIN "build/wave5_assets/tk_sin.bin"
DATA_COS:
    INCBIN "build/wave5_assets/tk_cos.bin"
DATA_RIDGE:
    INCBIN "build/wave5_assets/tk_ridge.bin"
DATA_FONT4:
    INCBIN "build/wave5_assets/font4x8.bin"
