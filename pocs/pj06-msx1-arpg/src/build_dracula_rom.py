#!/usr/bin/env python3
"""
PJ06 #1 Side-Scrolling Action (Castlevania / Dracula-style) MSX1 SCREEN 2 32KB Flat ROM Builder
Builds build/pj06_dracula_1px.rom:
  - LOCKED-60FPS TRUE 1px (8-phase) horizontal scroll (37 T-states/tile, 8x unrolled Phase LUT + Pair Map!)
  - 128x16 Gothic Castle Stage: Moonlit Courtyard -> Grand Hall (Pillars & Stained Glass) -> Vampire Boss Chamber
  - Extended 16px/24px Vampire Killer Whip [X] (2-3 sprite segments, LV1 Leather -> LV2 Morning Star Chain!)
  - Sub-Weapon Silver Dagger [UP + X] (costs 1 Heart!)
  - Breakable Flickering Candles -> Hearts (+5) & Whip Upgrade, Diagonal Stone Stairs [UP/DOWN]
  - Zombies, Swooping Bats, Skeletons, and Vampire Lord Boss!
  - Bank 2 Proportional Slim HUD + 16-byte zero-drop OTIR Typewriter Log + PSG!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_dracula_z80():
    return """
; PJ06 VAMPIRE 8x8 — LOCKED-60FPS TRUE 1px Gothic Action (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_DAGGER  EQU $CB00       ; 2 sub-weapon daggers x 6B (ACT, SX, Y, VX, VY, PAD)
RAM_EBUL    EQU $CB20       ; 3 enemy projectiles x 6B
RAM_ENT     EQU $CB60       ; 8 active entities x 8B (ACT, WX_LO, WX_HI, Y, VX, TYPE, HP, TMR)
                            ; TYPE: 0=Zombie, 1=Bat, 2=Skeleton, 3=Candle, 4=Heart, 5=VampireBoss

VAR_BASE    EQU $CC00
V_FRAME     EQU $CC00
V_RNG       EQU $CC01
V_KEY_L     EQU $CC02
V_KEY_R     EQU $CC03
V_KEY_U     EQU $CC04
V_KEY_D     EQU $CC05
V_KEY_JMP   EQU $CC06
V_KEY_JMP_O EQU $CC07
V_KEY_ATK   EQU $CC08
V_KEY_ATK_O EQU $CC09

CAM_X_LO    EQU $CC10
CAM_X_HI    EQU $CC11
CAM_DIRTY   EQU $CC12
PL_WX_LO    EQU $CC14
PL_WX_HI    EQU $CC15
PL_SX       EQU $CC16
PL_Y        EQU $CC17
PL_VY       EQU $CC18
PL_DIR      EQU $CC19       ; 0=Right, 1=Left
PL_ON_GND   EQU $CC1A
PL_WHIP_TMR EQU $CC1B       ; >0 active whip swing
PL_WHIP_LV  EQU $CC1C       ; 1=Leather (16px), 2=Morning Star (24px!)
PL_INV      EQU $CC1D
PL_HP       EQU $CC1E       ; 8 HP

G_SCORE     EQU $CC20       ; 2B (units of 10 pts)
G_STAGE     EQU $CC22
G_HEARTS    EQU $CC23
HUD_DIRTY   EQU $CC24
WAVE_IDX    EQU $CC25
CANDLE_CNT  EQU $CC26       ; 2nd broken candle drops Whip LV2!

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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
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

    CALL DRAC_INIT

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
    CALL DRAC_RENDER_PNT
    DI
    CALL BLIT_PNT_PLAYFIELD
    EI
.no_scr:
    CALL DRAC_BUILD_SAT
    DI
    CALL DRAC_BLIT_SAT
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
    CALL DRAC_UPDATE_PLAYER
    CALL DRAC_SPAWN_WAVES
    CALL DRAC_UPDATE_DAGGERS
    CALL DRAC_UPDATE_ENTITIES
    CALL DRAC_UPDATE_EBUL
    CALL PSG_UPDATE
    JP MAIN_LOOP

DRAC_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $B3
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD (PL_WHIP_LV), A
    LD A, 10
    LD (G_HEARTS), A
    CALL DRAC_RESET_STAGE
    CALL HUD_INIT_STATIC
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

DRAC_RESET_STAGE:
    LD HL, RAM_DAGGER
    LD DE, RAM_DAGGER + 1
    LD BC, 159
    LD (HL), 0
    LDIR
    XOR A
    LD (CAM_X_LO), A
    LD (CAM_X_HI), A
    LD (PL_WX_HI), A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD (PL_WHIP_TMR), A
    LD (WAVE_IDX), A
    LD (CANDLE_CNT), A
    LD A, 28
    LD (PL_WX_LO), A
    LD (PL_SX), A
    LD A, 96                ; Standing on row 13 castle floor (13*8 - 8 = 96)
    LD (PL_Y), A
    LD A, 8
    LD (PL_HP), A
    LD A, 1
    LD (PL_ON_GND), A
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    LD A, 35
    LD (PL_INV), A
    RET

; ============================================================================
; LOCKED-60FPS TRUE 1px (8-PHASE) HORIZONTAL SCROLL RENDERER (~37 T-states/tile!)
; ============================================================================
DRAC_RENDER_PNT:
    LD HL, (CAM_X_LO)
    LD A, L
    AND 7
    ADD A, DATA_PHASE_LUT / 256
    LD B, A                 ; B = phase page ($80..$87), constant!
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD H, DATA_PAIR_MAP / 256
    LD DE, RAM_PNT_BUF
    LD A, 16
.rp_row:
    LD (TMP_2), A
    LD A, 4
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

; Get logical tile at (HL = world_x 0..1023, C = screen_y 0..127) -> A
GET_MAP_TILE:
    LD A, C
    CP 128
    JR NC, .gm_z
    RRCA
    RRCA
    RRCA
    AND $0F
    LD B, A
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    AND $7F
    LD E, A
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

DRAC_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    LD A, (PL_WHIP_TMR)
    OR A
    JR Z, .nw
    DEC A
    LD (PL_WHIP_TMR), A
    ; While whip is extended (frames 3..11), check whip hitbox against entities!
    CP 3
    JR C, .nw
    CP 12
    JR NC, .nw
    CALL DRAC_WHIP_HITBOX
.nw:
    ; Attack edge [X]: UP+X = Silver Dagger (if Hearts > 0), else Vampire Killer Whip!
    LD A, (V_KEY_ATK)
    LD B, A
    LD A, (V_KEY_ATK_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ATK_O), A
    LD A, C
    OR A
    JR Z, .chk_stair
    LD A, (V_KEY_U)
    OR A
    JR Z, .do_whip
    LD A, (G_HEARTS)
    OR A
    JR Z, .do_whip
    ; Throw Silver Dagger!
    DEC A
    LD (G_HEARTS), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL SPAWN_DAGGER
    LD A, 1
    CALL PLAY_SFX
    JR .chk_stair
.do_whip:
    LD A, (PL_WHIP_TMR)
    OR A
    JR NZ, .chk_stair
    LD A, 14
    LD (PL_WHIP_TMR), A
    LD A, 2
    CALL PLAY_SFX

.chk_stair:
    ; Diagonal Stair Climb [UP/DOWN] when touching T_STAIR (tile 6)!
    LD A, (V_KEY_U)
    OR A
    JR Z, .chk_sdn
    LD HL, (PL_WX_LO)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL GET_MAP_TILE
    CP 6
    JR NZ, .chk_sdn
    ; Climb diagonally up-right!
    LD HL, (PL_WX_LO)
    INC HL
    LD (PL_WX_LO), HL
    LD HL, PL_Y
    DEC (HL)
    XOR A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD A, 1
    LD (PL_ON_GND), A
    JP .upd_cam

.chk_sdn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .mv_lr
    LD HL, (PL_WX_LO)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, 9
    LD C, A
    CALL GET_MAP_TILE
    CP 6
    JR NZ, .mv_lr
    ; Descend diagonally down-left!
    LD HL, (PL_WX_LO)
    DEC HL
    LD (PL_WX_LO), HL
    LD HL, PL_Y
    INC (HL)
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_DIR), A
    LD (PL_ON_GND), A
    JP .upd_cam

.mv_lr:
    ; Pause horizontal walk briefly during grounded whip wind-up (authentic Castlevania feel!)
    LD A, (PL_ON_GND)
    OR A
    JR Z, .mv_go
    LD A, (PL_WHIP_TMR)
    CP 6
    JR NC, .upd_cam
.mv_go:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_SX)
    CP 6
    JR C, .upd_cam
    LD HL, (PL_WX_LO)
    DEC HL
    LD (PL_WX_LO), HL
    JR .upd_cam
.mv_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .upd_cam
    XOR A
    LD (PL_DIR), A
    LD HL, (PL_WX_LO)
    LD DE, 1004
    OR A
    SBC HL, DE
    JR NC, .upd_cam
    LD HL, (PL_WX_LO)
    INC HL
    LD (PL_WX_LO), HL

.upd_cam:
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
    LD HL, (PL_WX_LO)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, L
    LD (PL_SX), A

.chk_jmp:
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
    LD A, $E0               ; -32 deliberate Castlevania jump arc!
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
    CP 26
    JR C, .sv_g
    LD A, 26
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
    CP 96
    JR C, .y2
    LD A, 96
.y2:
    LD (PL_Y), A

    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD HL, (PL_WX_LO)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL GET_MAP_TILE
    CP 1                    ; Castle stone floor
    JR Z, .land
    CP 3                    ; Upper stone balcony ledge
    JR Z, .land
    CP 6                    ; Stair step
    JR Z, .land
.in_air:
    XOR A
    LD (PL_ON_GND), A
    RET
.land:
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    RET

; Check Whip Hitbox (16px LV1 or 24px LV2 in front of Hunter!) against all active entities
DRAC_WHIP_HITBOX:
    ; Whip X range in screen coords: [TMP_0 .. TMP_1]
    LD A, (PL_WHIP_LV)
    CP 2
    LD C, 18                ; LV1 reach = 18px
    JR C, .wh_r
    LD C, 26                ; LV2 Morning Star reach = 26px!
.wh_r:
    LD A, (PL_DIR)
    OR A
    JR NZ, .wh_l
    LD A, (PL_SX)
    ADD A, 4
    LD (TMP_0), A           ; min_x
    ADD A, C
    LD (TMP_1), A           ; max_x
    JR .wh_scan
.wh_l:
    LD A, (PL_SX)
    ADD A, 4
    LD (TMP_1), A           ; max_x
    SUB C
    JR NC, .wh_l2
    XOR A
.wh_l2:
    LD (TMP_0), A           ; min_x

.wh_scan:
    LD IX, RAM_ENT
    LD B, 8
.ws_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ws_n
    LD A, (IX+5)
    CP 4                    ; Skip Heart pickup!
    JR Z, .ws_n
    ; Compute entity screen X
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .ws_n
    LD A, L
    ADD A, 4
    LD C, A                 ; entity center sx
    LD A, (TMP_0)
    CP C
    JR NC, .ws_n
    LD A, (TMP_1)
    CP C
    JR C, .ws_n
    ; Vertical overlap (|PL_Y - ENT_Y| < 10)
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .wdy
    NEG
.wdy:
    CP 10
    JR NC, .ws_n
    ; HIT ENTITY WITH WHIP!
    CALL DAMAGE_ENTITY_IX
    ; Prevent multi-hit on same swing by setting whip timer to 2
    LD A, 2
    LD (PL_WHIP_TMR), A
.ws_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ws_lp
    RET

; Apply 1 hit to entity at IX
DAMAGE_ENTITY_IX:
    LD A, (IX+5)
    CP 3                    ; Flickering Candle?
    JR NZ, .de_en
    ; Shatter Candle -> Drop Heart (TYPE=4)! And on 2nd candle, upgrade Whip to LV2!
    LD (IX+5), 4
    LD (IX+4), 0
    LD A, 3
    CALL PLAY_SFX
    LD HL, CANDLE_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    RET NZ
    LD A, 2
    LD (PL_WHIP_LV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WHIP2
    CALL LOG_PUSH
    RET
.de_en:
    DEC (IX+6)
    LD A, 3
    CALL PLAY_SFX
    RET NZ
    ; Destroyed! Was it Vampire Lord Boss (TYPE=5)?
    LD A, (IX+5)
    CP 5
    JR NZ, .de_norm
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 200
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_STAGE
    INC (HL)
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL DRAC_RESET_STAGE
    RET
.de_norm:
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 15
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

SPAWN_DAGGER:
    LD IX, RAM_DAGGER
    LD B, 2
.sd_f:
    LD A, (IX+0)
    OR A
    JR Z, .sd_do
    LD DE, 6
    ADD IX, DE
    DJNZ .sd_f
    RET
.sd_do:
    LD (IX+0), 1
    LD A, (PL_SX)
    ADD A, 4
    LD (IX+1), A
    LD A, (PL_Y)
    ADD A, 1
    LD (IX+2), A
    LD A, (PL_DIR)
    OR A
    LD A, 4
    JR Z, .sd_v
    LD A, $FC               ; -4 left
.sd_v:
    LD (IX+3), A
    RET

DRAC_UPDATE_DAGGERS:
    LD IX, RAM_DAGGER
    LD B, 2
.ud_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ud_n
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 248
    JR NC, .ud_k
    LD (IX+1), A
    ; Hit any entity?
    LD IY, RAM_ENT
    LD C, 8
.de_lp:
    LD A, (IY+0)
    OR A
    JR Z, .de_n
    LD A, (IY+5)
    CP 4
    JR Z, .de_n
    LD L, (IY+1)
    LD H, (IY+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .de_n
    LD A, (IX+1)
    SUB L
    JR NC, .ddx
    NEG
.ddx:
    CP 8
    JR NC, .de_n
    LD A, (IX+2)
    SUB (IY+3)
    JR NC, .ddy
    NEG
.ddy:
    CP 8
    JR NC, .de_n
    LD (IX+0), 0
    PUSH IX
    PUSH IY
    POP IX
    CALL DAMAGE_ENTITY_IX
    POP IX
    JR .ud_n
.de_n:
    LD DE, 8
    ADD IY, DE
    DEC C
    JR NZ, .de_lp
    JR .ud_n
.ud_k:
    LD (IX+0), 0
.ud_n:
    LD DE, 6
    ADD IX, DE
    POP BC
    DJNZ .ud_lp
    RET

; Wave Spawn Table: (TRIG_CAM_LO, TRIG_CAM_HI, SCREEN_Y, TYPE)
; TYPE: 0=Zombie, 1=Bat, 2=Skeleton, 3=Candle, 5=VampireBoss
EN_WAVE_TBL:
    DB   0, 0,  96, 3       ; Candle 1 right in courtyard!
    DB   0, 0,  96, 0       ; Zombie 1 shambling in courtyard!
    DB  40, 0,  48, 1       ; Swooping Bat 1
    DB  80, 0,  96, 3       ; Candle 2 (drops Morning Star LV2 Whip!)
    DB 160, 0,  96, 0       ; Zombie 2 in Grand Hall
    DB 240, 0,  64, 2       ; Skeleton on upper balcony
    DB 320, 0,  44, 1       ; Swooping Bat 2
    DB 440, 0,  96, 3       ; Candle 3 (+5 Hearts)
    DB 540, 0,  64, 2       ; Skeleton 2
    DB 720, 0,  64, 5       ; VAMPIRE LORD BOSS!
    DB $FF, $FF, 0, 0

DRAC_SPAWN_WAVES:
    LD A, (WAVE_IDX)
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
    PUSH HL
    LD HL, (CAM_X_LO)
    OR A
    SBC HL, DE
    POP HL
    RET C
    INC HL
    LD B, (HL)              ; Y
    INC HL
    LD C, (HL)              ; TYPE
    LD HL, WAVE_IDX
    INC (HL)
    LD IX, RAM_ENT
    LD D, 8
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
    LD DE, 210
    LD A, (WAVE_IDX)
    CP 1
    JR NZ, .sw_x1
    LD DE, 108              ; Candle 1 visible right ahead!
    JR .sw_x
.sw_x1:
    CP 2
    JR NZ, .sw_x
    LD DE, 184              ; Zombie 1 visible immediately!
.sw_x:
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
    LD (IX+3), B
    LD (IX+4), $FF
    LD (IX+5), C
    LD A, C
    CP 5
    LD A, 8                 ; Vampire Boss HP=8!
    JR Z, .sw_hp
    CP 2
    LD A, 2                 ; Skeleton HP=2
    JR Z, .sw_hp
    LD A, 1
.sw_hp:
    LD (IX+6), A
    LD (IX+7), 50
    RET

DRAC_UPDATE_ENTITIES:
    LD IX, RAM_ENT
    LD B, 8
.ue_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ue_n
    LD A, (IX+5)
    CP 3                    ; Candle (stationary)
    JP Z, .ue_chk_off
    CP 4                    ; Heart (falls to floor)
    JR Z, .ue_hrt
    CP 1                    ; Swooping Bat
    JR Z, .ue_bat
    CP 2                    ; Skeleton
    JR Z, .ue_skel
    CP 5                    ; Vampire Lord Boss
    JR Z, .ue_boss

    ; TYPE 0: Shambling Zombie (moves left every 3 frames)
    LD A, (V_FRAME)
    AND 3
    JP NZ, .ue_col
    LD L, (IX+1)
    LD H, (IX+2)
    DEC HL
    LD (IX+1), L
    LD (IX+2), H
    JP .ue_col

.ue_hrt:
    LD A, (IX+3)
    CP 96
    JP NC, .ue_col
    INC A
    LD (IX+3), A
    JP .ue_col

.ue_bat:
    ; Swoops left + sine wave Y!
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ue_col
    LD L, (IX+1)
    LD H, (IX+2)
    DEC HL
    LD (IX+1), L
    LD (IX+2), H
    LD A, (V_FRAME)
    AND 16
    LD A, 1
    JR Z, .bt_y
    LD A, $FF
.bt_y:
    ADD A, (IX+3)
    LD (IX+3), A
    JR .ue_col

.ue_skel:
    ; Skeleton fires bone periodically
    DEC (IX+7)
    JR NZ, .ue_col
    LD (IX+7), 85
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
    JR .ue_col

.ue_boss:
    ; Vampire Lord hovers & fires fireballs!
    LD A, (V_FRAME)
    AND 32
    LD A, 1
    JR Z, .bs_y
    LD A, $FF
.bs_y:
    LD C, A
    LD A, (V_FRAME)
    AND 3
    JR NZ, .bs_f
    LD A, (IX+3)
    ADD A, C
    LD (IX+3), A
.bs_f:
    DEC (IX+7)
    JR NZ, .ue_col
    LD (IX+7), 60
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
    ; Screen X & collision with Hunter
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .ue_hit
    BIT 7, H
    JR Z, .ue_n
    LD (IX+0), 0
    JR .ue_n

.ue_hit:
    LD A, (PL_SX)
    SUB L
    JR NC, .hdx
    NEG
.hdx:
    CP 7
    JR NC, .ue_n
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .hdy
    NEG
.hdy:
    CP 7
    JR NC, .ue_n
    ; Is it a Heart pickup (TYPE=4)?
    LD A, (IX+5)
    CP 4
    JR NZ, .pl_dmg
    LD (IX+0), 0
    LD A, (G_HEARTS)
    ADD A, 5
    LD (G_HEARTS), A
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HEART
    CALL LOG_PUSH
    JR .ue_n

.pl_dmg:
    LD A, (PL_INV)
    OR A
    JR NZ, .ue_n
    CALL PLAYER_DAMAGE
    JR .ue_n

.ue_chk_off:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X_LO)
    OR A
    SBC HL, DE
    BIT 7, H
    JR Z, .ue_n
    LD (IX+0), 0

.ue_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ue_lp
    RET

SPAWN_EBUL:
    LD IY, RAM_EBUL
    LD D, 3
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
    LD (IY+3), $FE
    RET

DRAC_UPDATE_EBUL:
    LD IX, RAM_EBUL
    LD B, 3
.eb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .eb_n
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 250
    JR NC, .eb_k
    LD (IX+1), A
    LD A, (PL_SX)
    SUB (IX+1)
    JR NC, .ex1
    NEG
.ex1:
    CP 6
    JR NC, .eb_n
    LD A, (PL_Y)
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
    LD A, (PL_HP)
    DEC A
    JR NZ, .pd_ok
    LD A, 8
.pd_ok:
    LD (PL_HP), A
    LD A, 50
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

DRAC_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Vampire Hunter (Crisp White/Ochre $0F!)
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
    LD A, (PL_WHIP_TMR)
    CP 3
    JR C, .p_wlk
    LD A, (PL_DIR)
    ADD A, 4                ; Whip pose!
    JR .p_sp
.p_wlk:
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (V_FRAME)
    AND 8
    JR Z, .p_w0
    INC B
.p_w0:
    LD A, B
.p_sp:
    LD (HL), A
    INC HL
    LD (HL), $0F            ; Crisp White Vampire Hunter!
    INC HL
.sk_pl:
    ; Extended Whip Sprites (2 segments LV1, 3 segments LV2!)
    LD A, (PL_WHIP_TMR)
    CP 3
    JR C, .no_whip
    CP 12
    JR NC, .no_whip
    ; Segment 1: +8px (or -8px)
    LD A, (PL_DIR)
    OR A
    LD C, 8
    JR Z, .w_d
    LD C, $F8               ; -8
.w_d:
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_SX)
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 6              ; Whip chain
    INC HL
    LD (HL), $0B            ; Golden Whip!
    INC HL
    ; Segment 2: +16px (or -16px)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_SX)
    ADD A, C
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 7              ; Whip tip
    INC HL
    LD (HL), $0F            ; Glowing White Tip!
    INC HL
    ; Segment 3 if Morning Star LV2!
    LD A, (PL_WHIP_LV)
    CP 2
    JR C, .no_whip
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_SX)
    ADD A, C
    ADD A, C
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $07            ; Cyan Holy Tip!
    INC HL

.no_whip:
    ; Silver Daggers
    LD IX, RAM_DAGGER
    LD B, 2
.sdg:
    LD A, (IX+0)
    OR A
    JR Z, .sdg_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), $07            ; Silver-Cyan Dagger!
    INC HL
.sdg_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .sdg

    ; Entities (Candles, Hearts, Zombies, Bats, Skeletons, Vampire Boss)
    LD IX, RAM_ENT
    LD B, 8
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
    LD C, A
    LD A, (IX+3)
    DEC A
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    LD A, (IX+5)
    CP 3
    JR Z, .et_cnd
    CP 4
    JR Z, .et_hrt
    CP 1
    JR Z, .et_bat
    CP 2
    JR Z, .et_skl
    CP 5
    JR Z, .et_bos
    LD (HL), 11             ; Zombie
    INC HL
    LD (HL), $03            ; Ghoul Green!
    INC HL
    JR .sen_n
.et_cnd:
    LD (HL), 9              ; Flickering Candle
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, $0B               ; Yellow/Orange flicker!
    JR Z, .et_cc
    LD A, $09
.et_cc:
    LD (HL), A
    INC HL
    JR .sen_n
.et_hrt:
    LD (HL), 10             ; Crimson Heart
    INC HL
    LD (HL), $08
    INC HL
    JR .sen_n
.et_bat:
    LD (HL), 12             ; Vampire Bat
    INC HL
    LD (HL), $0D            ; Magenta Bat!
    INC HL
    JR .sen_n
.et_skl:
    LD (HL), 13             ; Skeleton
    INC HL
    LD (HL), $0E            ; Bone Gray!
    INC HL
    JR .sen_n
.et_bos:
    LD (HL), 14             ; Vampire Lord Boss!
    INC HL
    LD (HL), $08            ; Crimson Lord!
    INC HL
.sen_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sen

    ; Enemy Fireballs/Bones
    LD IX, RAM_EBUL
    LD B, 3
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
    LD (HL), 15
    INC HL
    LD (HL), $09
    INC HL
.seb_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .seb

    LD (HL), $D0
    RET

DRAC_BLIT_SAT:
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
    LD (V_KEY_ATK), A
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
    BIT 5, B                ; X = Whip / Dagger
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ATK), A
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
    LD (V_KEY_ATK), A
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
    LD A, $91               ; Crimson Gothic Title!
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
    LD A, $91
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

    LD HL, STR_WHIP
    LD B, 124
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_WHIP_LV)
    CP 2
    LD HL, STR_W1
    JR C, .hw
    LD HL, STR_W2
.hw:
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_HP
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_HEARTS
    LD B, 124
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_HEARTS)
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
    ; Whip crack!
    LD A, 4
    LD E, $30
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1: ; Jump / Dagger
    LD A, 4
    LD E, $44
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; Candle / Enemy hit!
    LD A, 4
    LD E, $22
    CALL PSG_OUT
    LD A, 5
    LD E, 0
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

STR_TITLE:     DB "VAMPIRE 8X8", 0
STR_BADGE:     DB "[1PX/60]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_WHIP:      DB "WHIP", 0
STR_W1:        DB "LV1 LEATHER", 0
STR_W2:        DB "LV2 CHAIN!", 0
STR_HP:        DB "HP", 0
STR_HEARTS:    DB "HEARTS", 0
STR_KEY_GUIDE: DB "[L/R/U/D]STAIRS [Z]JUMP [X]WHIP [U+X]DAGGER", 0

MSG_B1:        DB "> VAMPIRE 8X8 (1PX 60FPS SCROLL) READY.", 0
MSG_B2:        DB "> WHIP CANDLES FOR HEARTS & CHAIN WHIP!", 0
MSG_B3:        DB "> PRESS [UP+X] TO THROW SILVER DAGGER!", 0
MSG_WHIP2:     DB "> MORNING STAR CHAIN WHIP ACQUIRED!", 0
MSG_HEART:     DB "> CRIMSON HEART COLLECTED! +5 HEARTS!", 0
MSG_HIT:       DB "> STRUCK BY DARKNESS! WATCH YOUR HP!", 0
MSG_CLEAR:     DB "> VAMPIRE LORD VANQUISHED! STAGE CLEAR!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/dracula_assets/drac_sgt.bin"

    ORG $8000
DATA_PHASE_LUT:
    INCBIN "build/dracula_assets/drac_phase_lut.bin"
    ORG $8800
DATA_PAIR_MAP:
    INCBIN "build/dracula_assets/drac_pair_map.bin"
    ORG $9000
DATA_PGT:
    INCBIN "build/dracula_assets/drac_pgt.bin"
    ORG $9800
DATA_PCT:
    INCBIN "build/dracula_assets/drac_pct.bin"
    ORG $A000
DATA_MAP:
    INCBIN "build/dracula_assets/drac_map.bin"
"""

def build_dracula():
    src = make_dracula_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_dracula_1px.asm")
    with open(asm_path, "w") as f: f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_dracula_1px.rom")
    with open(rom_path, "wb") as f: f.write(rom)
    print(f"Built pj06_dracula_1px.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_dracula()
