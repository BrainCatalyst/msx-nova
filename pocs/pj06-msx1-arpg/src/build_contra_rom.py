#!/usr/bin/env python3
"""
PJ06 #1 Run & Gun (Contra-style) MSX1 SCREEN 2 32KB Flat ROM Builder
Builds build/pj06_contra_1px.rom:
  - TRUE 1px (8-phase) smooth horizontal scrolling at locked 60fps across 128x16 Jungle -> Bridge -> Fortress!
  - 8-Way Aiming (L/R, UP, Diagonal UP+L/R, Diagonal DN+L/R, Prone/Crouch Shoot on ground!)
  - Somersault Jump [Z/SPACE], Drop-through platforms [DOWN+JUMP], Rapid Fire [X]
  - Flying Red Capsule -> [S] SPREAD GUN (3-way fan spread shot!)
  - Jungle Runners, Aimed Turret Bunkers, and Fortress Red Core Boss (BG wall + destructible core!)
  - Lower Bank 2 Proportional Slim HUD + 16-byte zero-drop OTIR Typewriter Log + PSG SFX!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_contra_z80():
    return """
; PJ06 CONTRA 8x8 — TRUE 1px 8-Phase Run & Gun (MSX1 SCREEN 2 32KB Flat ROM)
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

; --- RAM ($C000-$D3FF) ---
RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 HUD mirror
RAM_PNT_BUF EQU $C800       ; 512B 32x16 playfield PNT buffer
RAM_SAT_BUF EQU $CA00       ; 128B SAT shadow
RAM_PBUL    EQU $CB00       ; 6 player bullets x 6B (ACT, X, Y, VX, VY, PAD)
RAM_EBUL    EQU $CB40       ; 4 enemy bullets x 6B (ACT, X, Y, VX, VY, PAD)
RAM_ENEMIES EQU $CB80       ; 6 active enemies x 8B (ACT, WX_LO, WX_HI, Y, VX, TYPE, HP, TMR)
                            ; TYPE: 0=Runner, 1=Turret, 2=FlyingCapsule, 3=SpreadPickup

VAR_BASE    EQU $CC00
V_FRAME     EQU $CC00
V_RNG       EQU $CC01
V_KEY_L     EQU $CC02
V_KEY_R     EQU $CC03
V_KEY_U     EQU $CC04
V_KEY_D     EQU $CC05
V_KEY_JMP   EQU $CC06
V_KEY_JMP_O EQU $CC07
V_KEY_FIRE  EQU $CC08

CAM_X_LO    EQU $CC10       ; 16-bit camera X (0..768)
CAM_X_HI    EQU $CC11
CAM_DIRTY   EQU $CC12
PL_WX_LO    EQU $CC14       ; 16-bit player world X (0..1000)
PL_WX_HI    EQU $CC15
PL_SX       EQU $CC16       ; player screen X (PL_WX - CAM_X)
PL_Y        EQU $CC17       ; player screen Y (0..120)
PL_VY       EQU $CC18       ; signed vertical vel (8x subpixel)
PL_DIR      EQU $CC19       ; 0=Right, 1=Left
PL_ON_GND   EQU $CC1A
PL_PRONE    EQU $CC1B       ; 1=crouching prone
PL_INV      EQU $CC1C
PL_FIRE_CD  EQU $CC1D
PL_WEAPON   EQU $CC1E       ; 0=RIFLE, 1=SPREAD!
PL_DROP_T   EQU $CC1F       ; drop-through timer

G_SCORE     EQU $CC20       ; 2B (units of 10 pts)
G_STAGE     EQU $CC22
G_LIVES     EQU $CC23
G_BOSS_HP   EQU $CC24       ; Fortress Core HP (16 -> 0 = Stage Clear!)
HUD_DIRTY   EQU $CC25
EN_SPAWN_I  EQU $CC26       ; Next wave index in EN_WAVE_TBL

SFX_TMR     EQU $CC28
SFX_TYPE    EQU $CC29
TW_ACTIVE   EQU $CC30
TW_IDX      EQU $CC31
TW_X        EQU $CC32
TW_TMR      EQU $CC33
LOG_BUF_0   EQU $CC40       ; 52B
LOG_BUF_1   EQU $CC74       ; 52B
LOG_BUF_2   EQU $CCA8       ; 52B

TMP_0       EQU $CD00
TMP_1       EQU $CD01
TMP_2       EQU $CD02
TMP_3       EQU $CD03
TMP_4       EQU $CD04
NUM_STR     EQU $CD10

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

    ; Load 1px 8-phase BG PGT & PCT into Bank 0 and Bank 1!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    ; Load Sprites (256B)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    ; Bank 2 PNT 1:1 identity
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL CONTRA_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (CAM_DIRTY)
    OR A
    JR Z, .no_scr
    XOR A
    LD (CAM_DIRTY), A
    CALL CONTRA_RENDER_PNT
    DI
    CALL BLIT_PNT_PLAYFIELD
    EI
.no_scr:
    CALL CONTRA_BUILD_SAT
    DI
    CALL CONTRA_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    CALL READ_INPUT
    CALL CONTRA_UPDATE_PLAYER
    CALL CONTRA_SPAWN_WAVES
    CALL CONTRA_UPDATE_PBUL
    CALL CONTRA_UPDATE_ENEMIES
    CALL CONTRA_UPDATE_EBUL
    CALL PSG_UPDATE
    JP MAIN_LOOP

CONTRA_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $95
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD A, 3
    LD (G_LIVES), A
    CALL CONTRA_RESET_STAGE
    CALL HUD_INIT_STATIC
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

CONTRA_RESET_STAGE:
    LD HL, RAM_PBUL
    LD DE, RAM_PBUL + 1
    LD BC, 191
    LD (HL), 0
    LDIR
    XOR A
    LD (CAM_X_LO), A
    LD (CAM_X_HI), A
    LD (PL_WX_HI), A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD (PL_PRONE), A
    LD (EN_SPAWN_I), A
    LD A, 32
    LD (PL_WX_LO), A
    LD (PL_SX), A
    LD A, 96                ; Standing on row 13 ground (13*8 - 8 = 96)
    LD (PL_Y), A
    LD A, 1
    LD (PL_ON_GND), A
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    LD A, 40
    LD (PL_INV), A
    LD A, 16
    LD (G_BOSS_HP), A
    RET

; ============================================================================
; LOCKED-60FPS TRUE 1px (8-PHASE) HORIZONTAL SCROLL RENDERER (~37 T-states/tile!)
; B = (DATA_PHASE_LUT / 256) + phase, C = pair_id from DATA_PAIR_MAP -> (BC) = tile_id!
; 16 rows x 32 cols (8x unrolled x 4) = ~19.5k T-states (~33% of 1 frame)!
; ============================================================================
CONTRA_RENDER_PNT:
    LD HL, (CAM_X_LO)
    LD A, L
    AND 7
    ADD A, DATA_PHASE_LUT / 256
    LD B, A                 ; B = phase page ($80..$87), kept constant!
    ; cam_col = CAM_X >> 3 (0..96)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD H, DATA_PAIR_MAP / 256
    ; HL = &DATA_PAIR_MAP[0][cam_col]
    LD DE, RAM_PNT_BUF
    LD A, 16                ; 16 rows
.rp_row:
    LD (TMP_2), A
    LD A, 4                 ; 4 chunks x 8 tiles = 32 cols!
.rp_chk:
    LD (TMP_3), A
    ; --- 8x Unrolled 37 T-states/tile ---
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (BC)
    LD (DE), A
    INC DE
    LD A, (TMP_3)
    DEC A
    JP NZ, .rp_chk

    ; Advance HL by +96 (128 - 32) to next map row!
    LD A, L
    ADD A, 96
    LD L, A
    JR NC, .rp_nc
    INC H
.rp_nc:
    LD A, (TMP_2)
    DEC A
    JP NZ, .rp_row
    RET

BLIT_PNT_PLAYFIELD:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; Get logical map tile at (HL = world_x 0..1023, C = screen_y 0..127) -> A
GET_MAP_TILE:
    LD A, C
    CP 128
    JR NC, .gm_z
    RRCA
    RRCA
    RRCA
    AND $0F                 ; row 0..15
    LD B, A
    ; col = HL >> 3 (0..127)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    AND $7F
    LD E, A                 ; col 0..127
    LD A, B
    SRL A
    ADD A, DATA_MAP / 256
    LD H, A
    LD A, B
    AND 1
    RRCA
    OR E
    LD L, A
    LD A, (HL)
    RET
.gm_z:
    XOR A
    RET

; Check if tile A is standable (2=PLAT, 3=GROUND, 6=BRIDGE, 8=WALL) -> Z if solid
IS_STANDABLE:
    CP 2
    RET Z
    CP 3
    RET Z
    CP 6
    RET Z
    CP 8
    RET

CONTRA_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    LD A, (PL_DROP_T)
    OR A
    JR Z, .nd
    DEC A
    LD (PL_DROP_T), A
.nd:
    LD A, (PL_FIRE_CD)
    OR A
    JR Z, .nf
    DEC A
    LD (PL_FIRE_CD), A
.nf:
    ; Prone / Crouch check: DOWN held while on ground and not moving L/R
    XOR A
    LD (PL_PRONE), A
    LD A, (PL_ON_GND)
    OR A
    JR Z, .mv_lr
    LD A, (V_KEY_D)
    OR A
    JR Z, .mv_lr
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    JR NZ, .mv_lr
    LD A, 1
    LD (PL_PRONE), A
    JR .chk_jmp

.mv_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, 1
    LD (PL_DIR), A
    ; Don't walk left past CAM_X + 4
    LD A, (PL_SX)
    CP 6
    JR C, .chk_jmp
    LD HL, (PL_WX_LO)
    DEC HL
    LD (PL_WX_LO), HL
    JR .upd_cam
.mv_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_jmp
    XOR A
    LD (PL_DIR), A
    ; Stop before fortress wall at world X = 932 (col 116.5)
    LD HL, (PL_WX_LO)
    LD DE, 932
    OR A
    SBC HL, DE
    JR NC, .chk_jmp
    LD HL, (PL_WX_LO)
    INC HL
    LD (PL_WX_LO), HL

.upd_cam:
    ; Scroll camera right when PL_WX - CAM_X > 104 (and CAM_X < 768)
    LD HL, (PL_WX_LO)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, L
    LD (PL_SX), A
    CP 105
    JR C, .chk_jmp
    LD HL, (CAM_X_LO)
    LD DE, 768
    OR A
    SBC HL, DE
    JR NC, .chk_jmp
    LD HL, (CAM_X_LO)
    INC HL
    LD (CAM_X_LO), HL
    LD A, 1
    LD (CAM_DIRTY), A
    ; Recompute PL_SX
    LD HL, (PL_WX_LO)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, L
    LD (PL_SX), A

.chk_jmp:
    ; Refresh PL_SX always
    LD HL, (PL_WX_LO)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, L
    LD (PL_SX), A

    LD A, (V_KEY_JMP)
    LD B, A
    LD A, (V_KEY_JMP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_JMP_O), A
    LD A, C
    OR A
    JR Z, .grav
    LD A, (PL_ON_GND)
    OR A
    JR Z, .grav
    ; DOWN + JUMP on a mid platform (y < 92) -> Drop through!
    LD A, (V_KEY_D)
    OR A
    JR Z, .do_jmp
    LD A, (PL_Y)
    CP 92
    JR NC, .do_jmp
    LD A, 10
    LD (PL_DROP_T), A
    LD A, (PL_Y)
    ADD A, 4
    LD (PL_Y), A
    XOR A
    LD (PL_ON_GND), A
    JR .grav
.do_jmp:
    LD A, $DE               ; -34 high Contra somersault jump!
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    LD A, (PL_VY)
    ADD A, 2
    BIT 7, A
    JR NZ, .sv_g
    CP 28
    JR C, .sv_g
    LD A, 28
.sv_g:
    LD (PL_VY), A
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_Y)
    ADD A, B
    CP 4
    JR NC, .y1
    LD A, 4
.y1:
    CP 118
    JR C, .y2
    ; Fell into jungle river gorge -> respawn on safe bridge/ground!
    LD A, 80
    LD (PL_Y), A
    LD A, $E8
    LD (PL_VY), A
    JR .chk_fire
.y2:
    LD (PL_Y), A

    ; Ground / Platform landing check (only when falling and not dropping through)
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD A, (PL_DROP_T)
    OR A
    JR NZ, .in_air
    LD HL, (PL_WX_LO)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_STANDABLE
    JR NZ, .in_air
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    JR .chk_fire
.in_air:
    XOR A
    LD (PL_ON_GND), A

.chk_fire:
    LD A, (V_KEY_FIRE)
    OR A
    RET Z
    LD A, (PL_FIRE_CD)
    OR A
    RET NZ
    LD A, 9                 ; Rapid fire cadence!
    LD (PL_FIRE_CD), A
    LD A, 2
    CALL PLAY_SFX

    ; Determine 8-way aim velocity (D = vx, E = vy)
    LD A, (PL_DIR)
    OR A
    LD D, 3
    JR Z, .af_1
    LD D, $FD               ; -3
.af_1:
    LD E, 0
    LD A, (V_KEY_U)
    OR A
    JR Z, .af_dn
    LD E, $FD               ; -3 UP!
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    JR NZ, .af_go           ; Diagonal UP+L/R!
    LD D, 0                 ; Straight UP!
    JR .af_go
.af_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .af_go
    LD A, (PL_PRONE)
    OR A
    JR NZ, .af_go           ; Prone shoots straight forward!
    LD E, 3                 ; Diagonal DOWN+L/R!
.af_go:
    CALL SPAWN_PBUL
    ; If WEAPON == 1 (SPREAD GUN!), fire 2 extra fan bullets (+1/-1 on perpendicular axis)!
    LD A, (PL_WEAPON)
    OR A
    RET Z
    PUSH DE
    LD A, E
    ADD A, $FF              ; -1 fan up
    LD E, A
    CALL SPAWN_PBUL
    POP DE
    LD A, E
    ADD A, 1                ; +1 fan down
    LD E, A
    CALL SPAWN_PBUL
    RET

; Spawn 1 player bullet with (D=vx, E=vy)
SPAWN_PBUL:
    LD IX, RAM_PBUL
    LD B, 6
.sb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sb_do
    LD HL, 6
    PUSH DE
    EX DE, HL
    ADD IX, DE
    POP DE
    DJNZ .sb_lp
    RET
.sb_do:
    LD (IX+0), 1
    LD A, (PL_SX)
    ADD A, 3
    LD (IX+1), A
    LD A, (PL_Y)
    ADD A, 2
    LD B, A
    LD A, (PL_PRONE)
    OR A
    JR Z, .sb_y
    INC B
    INC B
.sb_y:
    LD (IX+2), B
    LD (IX+3), D
    LD (IX+4), E
    RET

; Enemy Wave Table: 8 entries x 4B (TRIGGER_CAM_LO, TRIGGER_CAM_HI, SCREEN_Y, TYPE)
; TYPE: 0=Runner, 1=Turret, 2=Flying Red Spread Capsule!
EN_WAVE_TBL:
    DB   0, 0,  96, 0       ; Runner 1 on ground immediately!
    DB  24, 0,  64, 1       ; Turret 1 on mid jungle ledge!
    DB  48, 0,  28, 2       ; FLYING RED WEAPON CAPSULE (Shoot for [S] SPREAD GUN!)
    DB 120, 0,  96, 0       ; Runner 2 near bridge
    DB 220, 0,  72, 1       ; Turret 2 on bridge
    DB 340, 0,  64, 0       ; Runner 3 mid jungle
    DB 480, 0,  72, 1       ; Turret 3 second bridge
    DB 680, 0,  64, 1       ; Fortress Guard Turret!
    DB $FF, $FF, 0, 0       ; End sentinel

CONTRA_SPAWN_WAVES:
    LD A, (EN_SPAWN_I)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, EN_WAVE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, E
    AND D
    CP $FF
    RET Z
    ; Trigger when CAM_X >= trigger_x
    PUSH HL
    LD HL, (CAM_X_LO)
    OR A
    SBC HL, DE
    POP HL
    RET C
    ; Spawn enemy at CAM_X + 236 (or CAM_X + 180 for first runner!)
    INC HL
    LD B, (HL)              ; Y
    INC HL
    LD C, (HL)              ; TYPE
    LD HL, EN_SPAWN_I
    INC (HL)
    ; Find free enemy slot
    LD IX, RAM_ENEMIES
    LD D, 6
.sw_f:
    LD A, (IX+0)
    OR A
    JR Z, .sw_do
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .sw_f
    RET
.sw_do:
    LD (IX+0), 1
    LD HL, (CAM_X_LO)
    LD DE, 224
    LD A, (EN_SPAWN_I)
    CP 1
    JR NZ, .sw_x
    LD DE, 180              ; First runner visible right away!
.sw_x:
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
    LD (IX+3), B            ; Y
    LD (IX+4), $FF          ; VX = -1 (runs/flies left)
    LD (IX+5), C            ; TYPE
    LD A, C
    CP 1
    LD A, 2                 ; Turret HP=2, others HP=1
    JR Z, .sw_hp
    LD A, 1
.sw_hp:
    LD (IX+6), A
    LD (IX+7), 40           ; Fire timer
    RET

CONTRA_UPDATE_PBUL:
    LD IX, RAM_PBUL
    LD B, 6
.pb_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .pb_n
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 248
    JP NC, .pb_kill
    LD (IX+1), A
    LD A, (IX+2)
    ADD A, (IX+4)
    CP 124
    JP NC, .pb_kill
    LD (IX+2), A

    ; Check hit against Fortress Boss Core (when CAM_X >= 680 and bullet hits col 118..119, rows 9..10)!
    LD HL, (CAM_X_LO)
    LD E, (IX+1)
    LD D, 0
    ADD HL, DE              ; bullet world X
    LD DE, 944              ; col 118 * 8 = 944
    OR A
    SBC HL, DE
    JR C, .pb_en
    LD A, (IX+2)
    CP 68
    JR C, .pb_en
    CP 92
    JR NC, .pb_en
    ; HIT FORTRESS CORE!
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, G_BOSS_HP
    DEC (HL)
    JP NZ, .pb_n
    ; BOSS DESTROYED! STAGE CLEAR!
    LD HL, (G_SCORE)
    LD DE, 200
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_STAGE
    INC (HL)
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL CONTRA_RESET_STAGE
    POP BC
    RET

.pb_en:
    ; Check hit against active enemies (skip TYPE=3 SpreadPickup!)
    LD IY, RAM_ENEMIES
    LD C, 6
.pe_lp:
    LD A, (IY+0)
    OR A
    JR Z, .pe_n
    LD A, (IY+5)
    CP 3                    ; Pickup is not shootable!
    JR Z, .pe_n
    ; Enemy screen X = EN_WX - CAM_X
    LD L, (IY+1)
    LD H, (IY+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .pe_n
    LD A, (IX+1)
    SUB L
    JR NC, .edx
    NEG
.edx:
    CP 8
    JR NC, .pe_n
    LD A, (IX+2)
    SUB (IY+3)
    JR NC, .edy
    NEG
.edy:
    CP 8
    JR NC, .pe_n
    ; HIT ENEMY!
    LD (IX+0), 0
    DEC (IY+6)
    JR NZ, .pb_n
    ; Destroyed! Was it Flying Weapon Capsule (TYPE=2)?
    LD A, (IY+5)
    CP 2
    JR NZ, .en_die
    ; Drop [S] SPREAD GUN pickup!
    LD (IY+5), 3
    LD (IY+4), 0
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CAP
    CALL LOG_PUSH
    JR .pb_n
.en_die:
    LD (IY+0), 0
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    JR .pb_n
.pe_n:
    LD DE, 8
    ADD IY, DE
    DEC C
    JR NZ, .pe_lp
    JR .pb_n

.pb_kill:
    LD (IX+0), 0
.pb_n:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .pb_lp
    RET

CONTRA_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 6
.ue_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ue_n
    LD A, (IX+5)
    CP 3
    JR Z, .ue_pk
    CP 2
    JR Z, .ue_cap
    CP 1
    JR Z, .ue_tur

    ; TYPE 0: Jungle Runner (runs left every 2 frames)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ue_col
    LD L, (IX+1)
    LD H, (IX+2)
    DEC HL
    LD (IX+1), L
    LD (IX+2), H
    JR .ue_col

.ue_cap:
    ; TYPE 2: Flying Red Capsule (waves across top!)
    LD L, (IX+1)
    LD H, (IX+2)
    DEC HL
    LD (IX+1), L
    LD (IX+2), H
    JR .ue_col

.ue_pk:
    ; TYPE 3: Falling [S] Spread Pickup (lands on ground y=96)
    LD A, (IX+3)
    CP 96
    JR NC, .ue_col
    INC A
    LD (IX+3), A
    JR .ue_col

.ue_tur:
    ; TYPE 1: Bunker Turret (fires bullet toward player periodically)
    DEC (IX+7)
    JR NZ, .ue_col
    LD (IX+7), 75
    ; Compute screen X
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .ue_col
    LD B, L
    LD C, (IX+3)
    CALL SPAWN_EBUL

.ue_col:
    ; Compute screen X; despawn if scrolled off left
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .ue_chk
    BIT 7, H
    JR Z, .ue_n
    LD (IX+0), 0
    JR .ue_n

.ue_chk:
    ; Collision with Player (|PL_SX - en_sx| < 7 && |PL_Y - en_y| < 7)
    LD A, (PL_SX)
    SUB L
    JR NC, .cdx
    NEG
.cdx:
    CP 7
    JR NC, .ue_n
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .cdy
    NEG
.cdy:
    CP 7
    JR NC, .ue_n
    ; Is it [S] Spread Gun pickup?
    LD A, (IX+5)
    CP 3
    JR NZ, .pl_hit
    LD (IX+0), 0
    LD A, 1
    LD (PL_WEAPON), A
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_SPREAD
    CALL LOG_PUSH
    JR .ue_n

.pl_hit:
    LD A, (PL_INV)
    OR A
    JR NZ, .ue_n
    CALL PLAYER_DAMAGE

.ue_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ue_lp
    RET

SPAWN_EBUL:
    ; B=sx, C=sy
    LD IY, RAM_EBUL
    LD D, 4
.se_f:
    LD A, (IY+0)
    OR A
    JR Z, .se_do
    PUSH DE
    LD DE, 6
    ADD IY, DE
    POP DE
    DEC D
    JR NZ, .se_f
    RET
.se_do:
    LD (IY+0), 1
    LD (IY+1), B
    LD (IY+2), C
    ; Aim left/right toward PL_SX
    LD A, (PL_SX)
    CP B
    LD A, $FE               ; -2 left
    JR C, .se_vx
    LD A, 2                 ; +2 right
.se_vx:
    LD (IY+3), A
    LD (IY+4), 0
    RET

CONTRA_UPDATE_EBUL:
    LD IX, RAM_EBUL
    LD B, 4
.eb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .eb_n
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 250
    JR NC, .eb_k
    LD (IX+1), A
    ; Hit player? (if crouching prone, duck under high shots!)
    LD A, (PL_SX)
    SUB (IX+1)
    JR NC, .ex1
    NEG
.ex1:
    CP 6
    JR NC, .eb_n
    LD A, (PL_Y)
    LD C, A
    LD A, (PL_PRONE)
    OR A
    JR Z, .ey_c
    INC C
    INC C
    INC C
.ey_c:
    LD A, C
    SUB (IX+2)
    JR NC, .ey1
    NEG
.ey1:
    CP 6
    JR NC, .eb_n
    LD (IX+0), 0
    LD A, (PL_INV)
    OR A
    JR NZ, .eb_n
    CALL PLAYER_DAMAGE
    JR .eb_n
.eb_k:
    LD (IX+0), 0
.eb_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .eb_lp
    RET

PLAYER_DAMAGE:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_ok
    LD A, 3
.pd_ok:
    LD (G_LIVES), A
    LD A, 60
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

CONTRA_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Commando Hero (Cyan $07!)
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_pl
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_SX)
    LD (HL), A
    INC HL
    ; Choose crisp sprite pattern (Jump=8, Prone=6/7, AimUp=4/5, Run=0..3)
    LD A, (PL_ON_GND)
    OR A
    JR NZ, .ps_g
    LD A, 8                 ; Somersault!
    JR .ps_w
.ps_g:
    LD A, (PL_PRONE)
    OR A
    JR Z, .ps_u
    LD A, (PL_DIR)
    ADD A, 6
    JR .ps_w
.ps_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .ps_r
    LD A, (PL_DIR)
    ADD A, 4
    JR .ps_w
.ps_r:
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (V_FRAME)
    AND 8
    JR Z, .ps_r0
    INC B
.ps_r0:
    LD A, B
.ps_w:
    LD (HL), A
    INC HL
    LD (HL), $07            ; Crisp Cyan Commando!
    INC HL
.sk_pl:
    ; Player Bullets (White/Yellow Spread orbs!)
    LD IX, RAM_PBUL
    LD B, 6
.spb:
    LD A, (IX+0)
    OR A
    JR Z, .spb_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD (HL), 12
    INC HL
    LD A, (PL_WEAPON)
    OR A
    LD A, $0F               ; White Rifle
    JR Z, .spb_c
    LD A, $09               ; Bright Red/Pink Spread Orb!
.spb_c:
    LD (HL), A
    INC HL
.spb_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .spb

    ; Active Enemies & Capsules
    LD IX, RAM_ENEMIES
    LD B, 6
.sen:
    LD A, (IX+0)
    OR A
    JR Z, .sen_n
    PUSH HL
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    LD A, L
    POP HL
    JR NZ, .sen_n
    CP 248
    JR NC, .sen_n
    LD C, A                 ; screen X
    LD A, (IX+3)
    DEC A
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    LD A, (IX+5)
    CP 2
    JR NC, .sen_cap
    CP 1
    JR Z, .sen_tur
    LD (HL), 9              ; Runner
    INC HL
    LD (HL), $0D            ; Magenta Runner
    INC HL
    JR .sen_n
.sen_tur:
    LD (HL), 11             ; Turret
    INC HL
    LD (HL), $0B            ; Yellow Turret
    INC HL
    JR .sen_n
.sen_cap:
    LD (HL), 14             ; Red Capsule / [S] Pickup
    INC HL
    LD (HL), $08            ; Bright Red!
    INC HL
.sen_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sen

    ; Enemy Bullets
    LD IX, RAM_EBUL
    LD B, 4
.seb:
    LD A, (IX+0)
    OR A
    JR Z, .seb_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD (HL), 13
    INC HL
    LD (HL), $0B            ; Yellow Enemy Shot
    INC HL
.seb_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .seb

    LD (HL), $D0
    RET

CONTRA_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 72
    OTIR
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_JMP), A
    LD (V_KEY_FIRE), A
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
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_JMP), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z = Jump
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_JMP), A
.nz:
    BIT 5, B                ; X = Fire!
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_FIRE), A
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
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_FIRE), A
.jt2:
    LD A, 3
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_JMP), A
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

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SCORE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_WPN
    LD B, 124
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_WEAPON)
    OR A
    LD HL, STR_RIFLE
    JR Z, .hw
    LD HL, STR_SPREAD
.hw:
    LD B, 162
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_LIVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_STAGE
    LD B, 124
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_STAGE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 162
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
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

PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    ; Rifle / Spread shot punch!
    LD A, 4
    LD E, $50
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Jump
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; Explosion / Spread pickup!
    LD A, 4
    LD E, $A0
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 12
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

STR_TITLE:     DB "CONTRA 8X8", 0
STR_BADGE:     DB "[1PX/60]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_WPN:       DB "WEAPON", 0
STR_RIFLE:     DB "RIFLE", 0
STR_SPREAD:    DB "[S] SPREAD", 0
STR_LIVES:     DB "LIVES", 0
STR_STAGE:     DB "STAGE", 0
STR_KEY_GUIDE: DB "[L/R/U/D]AIM8  [Z/SP]JUMP  [X]FIRE", 0

MSG_B1:        DB "> CONTRA 8X8 (1PX 60FPS SCROLL) READY.", 0
MSG_B2:        DB "> 8-WAY AIM & PRONE DUCK ACTIVE!", 0
MSG_B3:        DB "> SHOOT RED CAPSULE FOR [S] SPREAD GUN!", 0
MSG_CAP:       DB "> WEAPON POD HIT! GRAB [S] SPREAD GUN!", 0
MSG_SPREAD:    DB "> [S] SPREAD GUN EQUIPPED! 3-WAY FIRE!", 0
MSG_HIT:       DB "> TOOK FIRE! KEEP PUSHING TO THE CORE!", 0
MSG_CLEAR:     DB "> BASE CORE DESTROYED! STAGE CLEAR!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/contra_assets/contra_sgt.bin"

    ORG $8000
DATA_PHASE_LUT:
    INCBIN "build/contra_assets/contra_phase_lut.bin"
    ORG $8800
DATA_PAIR_MAP:
    INCBIN "build/contra_assets/contra_pair_map.bin"
    ORG $9000
DATA_PGT:
    INCBIN "build/contra_assets/contra_pgt.bin"
    ORG $9800
DATA_PCT:
    INCBIN "build/contra_assets/contra_pct.bin"
    ORG $A000
DATA_MAP:
    INCBIN "build/contra_assets/contra_map.bin"
"""

def build_contra():
    src = make_contra_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_contra_1px.asm")
    with open(asm_path, "w") as f: f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_contra_1px.rom")
    with open(rom_path, "wb") as f: f.write(rom)
    print(f"Built pj06_contra_1px.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_contra()
