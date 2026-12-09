#!/usr/bin/env python3
"""
PJ06 #1 Exploration Castlevania (Metroidvania) MSX1 SCREEN 2 32KB Flat ROM Builder
Builds build/pj06_castlevania_mv.rom:
  - 3x3 = 9 Interconnected Gothic Castle Rooms (Instant 60fps 512B OTIR room transitions: L/R/U/D!)
  - Live 3x3 Fog-of-War Castle Minimap in Bank 2 HUD (SotN-style glowing Cyan map!)
  - True Metroidvania Relic Progression:
      * Room 5 (Chapel):      MORNING STAR WHIP [WHIP2] (24px 3-segment glowing chain whip!)
      * Room 6 (Catacombs):   WINGED BOOTS [DJMP] (Unlocks Mid-Air Double Jump!)
      * Room 0 (Clock Tower): SILVER KEY [KEY] (Breaks the Crimson Seal to Room 2 Throne Room!)
      * Room 8 (Alchemy Lab): ELIXIR [HP+] (+4 Max HP & Full Heal!)
      * Room 2 (Throne Room): DRACULA LORD BOSS (10 HP -> Castle Conquered!)
  - Breakable Candles -> Hearts (+5), Sub-Weapon Silver Dagger [UP+X], Ladder Shafts [UP/DOWN]
  - Bank 2 Proportional Slim HUD + 16-byte zero-drop OTIR Typewriter Log + PSG!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_metroidvania_z80():
    return """
; PJ06 CASTLEVANIA MV 8x8 — 9-Room Exploration Metroidvania (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 HUD + 3x3 Minimap mirror
RAM_ROOM    EQU $C800       ; 512B Active room 32x16 tile buffer
RAM_SAT_BUF EQU $CA00       ; 128B SAT shadow
RAM_DAGGER  EQU $CB00       ; 2 daggers x 6B (ACT, X, Y, VX, VY, PAD)
RAM_EBUL    EQU $CB20       ; 3 enemy fireballs x 6B
RAM_ENT     EQU $CB60       ; 6 room entities x 8B (ACT, X, Y, VX, TYPE, HP, TMR, PARAM)
                            ; TYPE: 0=Zombie, 1=Bat, 2=Skeleton, 3=Candle, 4=Heart, 5=DraculaBoss, 6=Relic!
RAM_VISITED EQU $CBC0       ; 9B Fog-of-War visited room flags (0..8)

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

CUR_ROOM    EQU $CC10       ; 0..8 (row*3 + col)
PL_X        EQU $CC11       ; 0..248
PL_Y        EQU $CC12       ; 0..120
PL_VY       EQU $CC13       ; signed jump velocity (8x subpixel)
PL_DIR      EQU $CC14       ; 0=Right, 1=Left
PL_ON_GND   EQU $CC15
PL_CLIMB    EQU $CC16
PL_DJMP_OK  EQU $CC17       ; 1=double jump still available this leap
PL_WHIP_TMR EQU $CC18
PL_INV      EQU $CC19
PL_HP       EQU $CC1A
PL_MAX_HP   EQU $CC1B

; Relics bitmask (bit0=WHIP2, bit1=DJMP, bit2=KEY, bit3=HP+)
G_RELICS    EQU $CC1C
G_SCORE     EQU $CC20       ; 2B (units of 10 pts)
G_HEARTS    EQU $CC22
G_BOSS_DEAD EQU $CC23
HUD_DIRTY   EQU $CC24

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

    ; Load gothic BG tiles 0..31 into Bank 0 & Bank 1
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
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

    CALL MV_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL MV_BUILD_SAT
    DI
    CALL MV_BLIT_SAT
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
    CALL MV_UPDATE_PLAYER
    CALL MV_UPDATE_DAGGERS
    CALL MV_UPDATE_ENTITIES
    CALL MV_UPDATE_EBUL
    CALL PSG_UPDATE
    JP MAIN_LOOP

MV_INIT:
    LD HL, RAM_VISITED
    LD DE, RAM_VISITED + 1
    LD BC, $0150
    LD (HL), 0
    LDIR
    LD A, $C7
    LD (V_RNG), A
    LD A, 8
    LD (PL_HP), A
    LD (PL_MAX_HP), A
    LD A, 10
    LD (G_HEARTS), A
    LD A, 112
    LD (PL_X), A
    LD A, 104               ; Standing on row 14 floor (14*8 - 8 = 104)
    LD (PL_Y), A
    LD A, 1
    LD (PL_ON_GND), A

    CALL HUD_INIT_STATIC
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    ; Enter Room 4 (Entrance Hall!)
    LD A, 4
    CALL MV_LOAD_ROOM
    RET

; ============================================================================
; LOAD ROOM A (0..8): Copy 512B room to RAM_ROOM, unlock Seal if [KEY],
; blit 512B to VRAM_PNT, mark visited for 3x3 Minimap, spawn room entities!
; ============================================================================
MV_LOAD_ROOM:
    LD (CUR_ROOM), A
    ; Mark visited in RAM_VISITED[A]
    LD E, A
    LD D, 0
    LD HL, RAM_VISITED
    ADD HL, DE
    LD (HL), 1

    ; Copy 512B from DATA_ROOMS + room*512 -> RAM_ROOM
    LD A, (CUR_ROOM)
    ADD A, A                ; room * 2 = high byte offset ($00, $02, ..., $10)
    ADD A, DATA_ROOMS / 256
    LD H, A
    LD L, 0
    LD DE, RAM_ROOM
    LD BC, 512
    LDIR

    ; If Room 2 (Throne Room) and player holds [KEY] (bit 2 of G_RELICS), break Crimson Seal!
    LD A, (CUR_ROOM)
    CP 2
    JR NZ, .no_seal
    LD A, (G_RELICS)
    BIT 2, A
    JR Z, .no_seal
    XOR A
    LD (RAM_ROOM + 10*32 + 2), A
    LD (RAM_ROOM + 11*32 + 2), A
    LD (RAM_ROOM + 12*32 + 2), A
    LD (RAM_ROOM + 13*32 + 2), A
.no_seal:
    ; Blit 512B room to VRAM_PNT ($1800) via OTIR; OTIR
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_ROOM
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    EI

    ; Clear active daggers, enemy bullets, and room entities
    LD HL, RAM_DAGGER
    LD DE, RAM_DAGGER + 1
    LD BC, 143
    LD (HL), 0
    LDIR

    ; Populate Room Entities from ROOM_ENT_PTRS[CUR_ROOM]
    LD A, (CUR_ROOM)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, ROOM_ENT_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL               ; HL = entity list for this room
    LD IX, RAM_ENT
.sp_lp:
    LD A, (HL)              ; TYPE ($FF = end)
    CP $FF
    JR Z, .sp_done
    LD B, A                 ; TYPE
    INC HL
    LD C, (HL)              ; X
    INC HL
    LD D, (HL)              ; Y
    INC HL
    LD E, (HL)              ; PARAM (for Relic: bitmask 1/2/4/8)
    INC HL
    ; Skip Relic if already collected!
    LD A, B
    CP 6
    JR NZ, .sp_chk_b
    LD A, (G_RELICS)
    AND E
    JR NZ, .sp_lp
    JR .sp_put
.sp_chk_b:
    ; Skip Dracula Boss if already defeated!
    CP 5
    JR NZ, .sp_put
    LD A, (G_BOSS_DEAD)
    OR A
    JR NZ, .sp_lp
.sp_put:
    LD (IX+0), 1            ; ACT
    LD (IX+1), C            ; X
    LD (IX+2), D            ; Y
    LD (IX+3), $FF          ; VX
    LD (IX+4), B            ; TYPE
    LD A, B
    CP 5
    LD A, 10                ; Dracula Boss = 10 HP!
    JR Z, .sp_hp
    CP 2
    LD A, 2                 ; Skeleton = 2 HP
    JR Z, .sp_hp
    LD A, 1
.sp_hp:
    LD (IX+5), A            ; HP
    LD (IX+6), 45           ; TMR
    LD (IX+7), E            ; PARAM
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    JR .sp_lp

.sp_done:
    ; Push Room Name into Typewriter Log!
    LD A, (CUR_ROOM)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, ROOM_MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Room Entity Definitions: DB TYPE, X, Y, PARAM ... DB $FF
; TYPE: 0=Zombie, 1=Bat, 2=Skeleton, 3=Candle, 5=DraculaBoss, 6=Relic(param: 1=WHIP2, 2=DJMP, 4=KEY, 8=HP+)
ROOM_ENT_PTRS:
    DW ENT_R0, ENT_R1, ENT_R2, ENT_R3, ENT_R4, ENT_R5, ENT_R6, ENT_R7, ENT_R8
ENT_R0: ; Clock Tower (SILVER KEY on high left balcony!)
    DB 6,  40,  36, 4       ; Relic: SILVER KEY (bit 2)
    DB 1, 140,  44, 0       ; Bat
    DB 2, 128,  72, 0       ; Skeleton
    DB 3, 200, 104, 0       ; Candle
    DB $FF
ENT_R1: ; Grand Library
    DB 2, 100,  72, 0       ; Skeleton
    DB 1, 160,  40, 0       ; Bat
    DB 3,  64, 104, 0       ; Candle
    DB 3, 192, 104, 0       ; Candle
    DB $FF
ENT_R2: ; Throne Room (DRACULA LORD BOSS!)
    DB 5, 188,  64, 0       ; Dracula Boss!
    DB 3,  64, 104, 0       ; Candle
    DB $FF
ENT_R3: ; West Gallery
    DB 0, 160, 104, 0       ; Zombie
    DB 1, 120,  48, 0       ; Bat
    DB 3, 104,  72, 0       ; Candle
    DB $FF
ENT_R4: ; Entrance Hall (START!)
    DB 3,  80, 104, 0       ; Candle Left
    DB 3, 176, 104, 0       ; Candle Right
    DB 0, 204, 104, 0       ; Zombie patrolling
    DB $FF
ENT_R5: ; Chapel (MORNING STAR WHIP LV2!)
    DB 6, 192,  52, 1       ; Relic: MORNING STAR WHIP LV2 (bit 0)
    DB 2, 104,  72, 0       ; Skeleton
    DB 3,  72, 104, 0       ; Candle
    DB $FF
ENT_R6: ; Catacombs (WINGED BOOTS = DOUBLE JUMP!)
    DB 6,  32,  60, 2       ; Relic: WINGED BOOTS [DJMP] (bit 1)
    DB 0, 148, 104, 0       ; Zombie
    DB 1, 128,  48, 0       ; Bat
    DB $FF
ENT_R7: ; Underground Crypt
    DB 0,  84, 104, 0       ; Zombie
    DB 2, 176,  72, 0       ; Skeleton
    DB 3, 160, 104, 0       ; Candle
    DB $FF
ENT_R8: ; Alchemy Lab (ELIXIR MAX HP+!)
    DB 6, 176,  68, 8       ; Relic: ELIXIR [HP+] (bit 3)
    DB 1, 112,  48, 0       ; Bat
    DB 3,  88, 104, 0       ; Candle
    DB $FF

; Lookup tile in RAM_ROOM at pixel (B=x, C=y) -> A
GET_ROOM_TILE:
    LD A, C
    CP 128
    JR NC, .gr_z
    RRCA
    RRCA
    RRCA
    AND $0F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_ROOM
    ADD HL, DE
    LD A, (HL)
    RET
.gr_z:
    XOR A
    RET

; Is tile A solid wall/floor (1=STONE, 2=BRICK, 9=SEAL)? -> Z if solid
IS_SOLID_WALL:
    CP 1
    RET Z
    CP 2
    RET Z
    CP 9
    RET

MV_UPDATE_PLAYER:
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
    CP 3
    JR C, .nw
    CP 12
    JR NC, .nw
    CALL MV_WHIP_HITBOX
.nw:
    ; Attack [X]: UP+X = Silver Dagger, else Vampire Killer Whip!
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
    JR Z, .chk_lad
    LD A, (V_KEY_U)
    OR A
    JR Z, .do_whip
    LD A, (G_HEARTS)
    OR A
    JR Z, .do_whip
    DEC A
    LD (G_HEARTS), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL SPAWN_DAGGER
    LD A, 1
    CALL PLAY_SFX
    JR .chk_lad
.do_whip:
    LD A, (PL_WHIP_TMR)
    OR A
    JR NZ, .chk_lad
    LD A, 14
    LD (PL_WHIP_TMR), A
    LD A, 2
    CALL PLAY_SFX

.chk_lad:
    ; Ladder Climbing [UP / DOWN] on tile 6 (T_LADDER)!
    LD A, (V_KEY_U)
    OR A
    JR Z, .chk_ldn
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL GET_ROOM_TILE
    CP 6
    JR NZ, .chk_ldn
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD A, (PL_Y)
    CP 3
    JR NC, .lu_m
    ; Transition UP to room - 3!
    LD A, (CUR_ROOM)
    CP 3
    JP C, .chk_room_exit
    SUB 3
    LD B, A
    LD A, 110
    LD (PL_Y), A
    LD A, B
    CALL MV_LOAD_ROOM
    RET
.lu_m:
    DEC A
    DEC A
    LD (PL_Y), A
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    RET

.chk_ldn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_cl_ex
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 9
    LD C, A
    CALL GET_ROOM_TILE
    CP 6
    JR NZ, .chk_cl_ex
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD A, (PL_Y)
    CP 116
    JR C, .ld_m
    ; Transition DOWN to room + 3!
    LD A, (CUR_ROOM)
    CP 6
    JP NC, .chk_room_exit
    ADD A, 3
    LD B, A
    LD A, 8
    LD (PL_Y), A
    LD A, B
    CALL MV_LOAD_ROOM
    RET
.ld_m:
    INC A
    INC A
    LD (PL_Y), A
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    RET

.chk_cl_ex:
    LD A, (PL_CLIMB)
    OR A
    JR Z, .mv_lr
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    RET Z
    XOR A
    LD (PL_CLIMB), A

.mv_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 3
    JR C, .tr_left
    ; Wall collision left
    DEC A
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL GET_ROOM_TILE
    CALL IS_SOLID_WALL
    JR Z, .chk_jmp
    LD HL, PL_X
    DEC (HL)
    JR .chk_jmp
.tr_left:
    ; Transition LEFT to CUR_ROOM - 1!
    LD A, (CUR_ROOM)
    LD B, A
    DEC A
    LD C, A
    LD A, 240
    LD (PL_X), A
    LD A, C
    CALL MV_LOAD_ROOM
    RET

.mv_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_jmp
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 245
    JR NC, .tr_right
    ADD A, 8
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL GET_ROOM_TILE
    CALL IS_SOLID_WALL
    JR Z, .chk_jmp
    LD HL, PL_X
    INC (HL)
    JR .chk_jmp
.tr_right:
    ; Transition RIGHT to CUR_ROOM + 1!
    LD A, (CUR_ROOM)
    INC A
    LD C, A
    LD A, 8
    LD (PL_X), A
    LD A, C
    CALL MV_LOAD_ROOM
    RET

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
    JR NZ, .do_jmp
    ; Mid-air Double Jump if player holds WINGED BOOTS (bit 1 of G_RELICS)!
    LD A, (G_RELICS)
    BIT 1, A
    JR Z, .grav
    LD A, (PL_DJMP_OK)
    OR A
    JR Z, .grav
    XOR A
    LD (PL_DJMP_OK), A
    LD A, $E2               ; Crisp 2nd mid-air leap!
    LD (PL_VY), A
    LD A, 1
    CALL PLAY_SFX
    JR .grav
.do_jmp:
    LD A, $DF               ; -33 jump arc
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 1
    LD (PL_DJMP_OK), A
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
    LD (PL_Y), A

    ; Falling down an open floor shaft (PL_Y >= 120)? Transition DOWN!
    CP 120
    JR C, .chk_land
    LD A, (CUR_ROOM)
    CP 6
    JR NC, .clamp_y
    ADD A, 3
    LD B, A
    LD A, 8
    LD (PL_Y), A
    LD A, B
    CALL MV_LOAD_ROOM
    RET
.clamp_y:
    LD A, 104
    LD (PL_Y), A

.chk_land:
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL GET_ROOM_TILE
    CP 1                    ; Stone floor
    JR Z, .land
    CP 2                    ; Brick
    JR Z, .land
    CP 3                    ; One-way upper balcony ledge!
    JR Z, .land
    CP 6                    ; Ladder top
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
    LD (PL_DJMP_OK), A
.chk_room_exit:
    RET

; Whip Hitbox (18px LV1, 26px LV2 Morning Star!)
MV_WHIP_HITBOX:
    LD A, (G_RELICS)
    BIT 0, A
    LD C, 18
    JR Z, .wh_r
    LD C, 26
.wh_r:
    LD A, (PL_DIR)
    OR A
    JR NZ, .wh_l
    LD A, (PL_X)
    ADD A, 4
    LD (TMP_0), A
    ADD A, C
    LD (TMP_1), A
    JR .wh_scan
.wh_l:
    LD A, (PL_X)
    ADD A, 4
    LD (TMP_1), A
    SUB C
    JR NC, .wh_l2
    XOR A
.wh_l2:
    LD (TMP_0), A

.wh_scan:
    LD IX, RAM_ENT
    LD B, 6
.ws_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ws_n
    LD A, (IX+4)
    CP 4                    ; Skip Heart
    JR Z, .ws_n
    CP 6                    ; Skip Relic
    JR Z, .ws_n
    LD A, (IX+1)
    ADD A, 4
    LD C, A
    LD A, (TMP_0)
    CP C
    JR NC, .ws_n
    LD A, (TMP_1)
    CP C
    JR C, .ws_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .wdy
    NEG
.wdy:
    CP 10
    JR NC, .ws_n
    CALL DAMAGE_ENTITY_IX
    LD A, 2
    LD (PL_WHIP_TMR), A
.ws_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ws_lp
    RET

DAMAGE_ENTITY_IX:
    LD A, (IX+4)
    CP 3                    ; Candle?
    JR NZ, .de_en
    LD (IX+4), 4            ; Drop Heart!
    LD (IX+3), 0
    LD A, 3
    CALL PLAY_SFX
    RET
.de_en:
    DEC (IX+5)
    LD A, 3
    CALL PLAY_SFX
    RET NZ
    LD A, (IX+4)
    CP 5                    ; Dracula Boss defeated!
    JR NZ, .de_norm
    LD (IX+0), 0
    LD A, 1
    LD (G_BOSS_DEAD), A
    LD HL, (G_SCORE)
    LD DE, 200
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WIN
    CALL LOG_PUSH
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
    LD A, (PL_X)
    ADD A, 4
    LD (IX+1), A
    LD A, (PL_Y)
    ADD A, 1
    LD (IX+2), A
    LD A, (PL_DIR)
    OR A
    LD A, 4
    JR Z, .sd_v
    LD A, $FC
.sd_v:
    LD (IX+3), A
    RET

MV_UPDATE_DAGGERS:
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
    LD IY, RAM_ENT
    LD C, 6
.de_lp:
    LD A, (IY+0)
    OR A
    JR Z, .de_n
    LD A, (IY+4)
    CP 4
    JR Z, .de_n
    CP 6
    JR Z, .de_n
    LD A, (IX+1)
    SUB (IY+1)
    JR NC, .ddx
    NEG
.ddx:
    CP 8
    JR NC, .de_n
    LD A, (IX+2)
    SUB (IY+2)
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

MV_UPDATE_ENTITIES:
    LD IX, RAM_ENT
    LD B, 6
.ue_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ue_n
    LD A, (IX+4)
    CP 3                    ; Candle (stationary)
    JP Z, .ue_n
    CP 6                    ; Relic (stationary collectible!)
    JP Z, .ue_col
    CP 4                    ; Heart (falls to floor)
    JR Z, .ue_hrt
    CP 1                    ; Bat
    JR Z, .ue_bat
    CP 2                    ; Skeleton
    JR Z, .ue_skl
    CP 5                    ; Dracula Boss
    JR Z, .ue_bos

    ; TYPE 0: Zombie patrol (bounces between x=24..224)
    LD A, (V_FRAME)
    AND 3
    JP NZ, .ue_col
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 24
    JR C, .zr
    CP 224
    JR C, .zm
.zr:
    LD A, (IX+3)
    NEG
    LD (IX+3), A
    JP .ue_col
.zm:
    LD (IX+1), A
    JP .ue_col

.ue_hrt:
    LD A, (IX+2)
    CP 104
    JR NC, .ue_col
    INC A
    LD (IX+2), A
    JR .ue_col

.ue_bat:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ue_col
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 24
    JR C, .br
    CP 224
    JR C, .bm
.br:
    LD A, (IX+3)
    NEG
    LD (IX+3), A
    JR .ue_col
.bm:
    LD (IX+1), A
    LD A, (V_FRAME)
    AND 16
    LD A, 1
    JR Z, .by
    LD A, $FF
.by:
    ADD A, (IX+2)
    LD (IX+2), A
    JR .ue_col

.ue_skl:
    DEC (IX+6)
    JR NZ, .ue_col
    LD (IX+6), 85
    LD B, (IX+1)
    LD C, (IX+2)
    CALL SPAWN_EBUL
    JR .ue_col

.ue_bos:
    ; Dracula Lord floats & fires crimson orbs!
    LD A, (V_FRAME)
    AND 32
    LD A, 1
    JR Z, .bsy
    LD A, $FF
.bsy:
    LD C, A
    LD A, (V_FRAME)
    AND 3
    JR NZ, .bsf
    LD A, (IX+2)
    ADD A, C
    LD (IX+2), A
.bsf:
    DEC (IX+6)
    JR NZ, .ue_col
    LD (IX+6), 55
    LD B, (IX+1)
    LD C, (IX+2)
    CALL SPAWN_EBUL

.ue_col:
    ; Collision with Player (|dx| < 8 && |dy| < 8)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .hdx
    NEG
.hdx:
    CP 8
    JP NC, .ue_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .hdy
    NEG
.hdy:
    CP 8
    JP NC, .ue_n

    LD A, (IX+4)
    CP 4                    ; Heart!
    JR Z, .get_hrt
    CP 6                    ; RELIC!
    JR Z, .get_rel
    ; Enemy hit Player!
    LD A, (PL_INV)
    OR A
    JP NZ, .ue_n
    CALL PLAYER_DAMAGE
    JP .ue_n

.get_hrt:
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

.get_rel:
    ; Acquire Metroidvania Relic (bitmask in IX+7)!
    LD (IX+0), 0
    LD A, (G_RELICS)
    OR (IX+7)
    LD (G_RELICS), A
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, (IX+7)
    CP 1
    LD HL, MSG_R_WHIP
    JR Z, .rm_p
    CP 2
    LD HL, MSG_R_DJMP
    JR Z, .rm_p
    CP 4
    LD HL, MSG_R_KEY
    JR Z, .rm_p
    ; Bit 3: ELIXIR (+4 Max HP & Full Heal!)
    LD A, 12
    LD (PL_MAX_HP), A
    LD (PL_HP), A
    LD HL, MSG_R_HP
.rm_p:
    CALL LOG_PUSH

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
    LD A, (PL_X)
    CP B
    LD A, $FE
    JR C, .sev
    LD A, 2
.sev:
    LD (IY+3), A
    RET

MV_UPDATE_EBUL:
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
    LD A, (PL_X)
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
    LD A, (PL_MAX_HP)       ; PoC loop: restore full HP
.pd_ok:
    LD (PL_HP), A
    LD A, 50
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

MV_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_pl
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_WHIP_TMR)
    CP 3
    JR C, .p_wlk
    LD A, (PL_DIR)
    ADD A, 4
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
    ; Whip segments
    LD A, (PL_WHIP_TMR)
    CP 3
    JR C, .no_whip
    CP 12
    JR NC, .no_whip
    LD A, (PL_DIR)
    OR A
    LD C, 8
    JR Z, .w_d
    LD C, $F8
.w_d:
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), $0B
    INC HL
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    ADD A, C
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $0F
    INC HL
    LD A, (G_RELICS)
    BIT 0, A
    JR Z, .no_whip
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    ADD A, C
    ADD A, C
    ADD A, C
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $07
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
    LD (HL), $07
    INC HL
.sdg_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .sdg

    ; Room Entities
    LD IX, RAM_ENT
    LD B, 6
.sen:
    LD A, (IX+0)
    OR A
    JR Z, .sen_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+4)
    CP 3
    JR Z, .et_cnd
    CP 4
    JR Z, .et_hrt
    CP 6
    JR Z, .et_rel
    CP 1
    JR Z, .et_bat
    CP 2
    JR Z, .et_skl
    CP 5
    JR Z, .et_bos
    LD (HL), 11
    INC HL
    LD (HL), $03            ; Green Zombie
    INC HL
    JR .sen_n
.et_cnd:
    LD (HL), 9
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, $0B
    JR Z, .ec1
    LD A, $09
.ec1:
    LD (HL), A
    INC HL
    JR .sen_n
.et_hrt:
    LD (HL), 10
    INC HL
    LD (HL), $08
    INC HL
    JR .sen_n
.et_rel:
    LD (HL), 16             ; Glowing Relic!
    INC HL
    LD A, (V_FRAME)
    AND 8
    LD A, $07               ; Shimmering Cyan/Yellow!
    JR Z, .er1
    LD A, $0B
.er1:
    LD (HL), A
    INC HL
    JR .sen_n
.et_bat:
    LD (HL), 12
    INC HL
    LD (HL), $0D
    INC HL
    JR .sen_n
.et_skl:
    LD (HL), 13
    INC HL
    LD (HL), $0E
    INC HL
    JR .sen_n
.et_bos:
    LD (HL), 14
    INC HL
    LD (HL), $08
    INC HL
.sen_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sen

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

MV_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 72
    OTIR
    RET

; ============================================================================
; BANK 2 HUD + LIVE 3x3 FOG-OF-WAR CASTLE MINIMAP (cols 26..28, rows 1..3)!
; ============================================================================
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
    LD A, $91               ; Crimson Gothic Title
    LD HL, VRAM_PCT2 + 8
    LD BC, 17*8
    CALL VDP_FILLVM
    LD A, $71               ; Cyan [MAP] header
    LD HL, VRAM_PCT2 + 25*8
    LD BC, 6*8
    CALL VDP_FILLVM
    LD A, $B1               ; Row 1 stats Yellow
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 24*8
    CALL VDP_FILLVM
    LD A, $91               ; Row 2 HP/Hearts Red-Pink
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 24*8
    CALL VDP_FILLVM
    LD A, $71               ; Row 3 Relics Cyan
    LD HL, VRAM_PCT2 + 768 + 8
    LD BC, 24*8
    CALL VDP_FILLVM
    ; 3x3 Minimap tiles (cols 26..28, rows 1..3) -> Glowing Cyan ($71)!
    LD A, $71
    LD HL, VRAM_PCT2 + 1*256 + 26*8
    LD BC, 24
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 2*256 + 26*8
    LD BC, 24
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 3*256 + 26*8
    LD BC, 24
    CALL VDP_FILLVM
    LD A, $F1               ; Active typewriter line White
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
    LD HL, STR_MAPHDR
    LD B, 206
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

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP

    ; Row 1: SCORE & HEARTS
    LD HL, STR_SCORE
    LD B, 8
    LD C, 9
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 38
    LD C, 9
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 53
    LD C, 9
    CALL HUD_DRAW_STR

    LD HL, STR_HEARTS
    LD B, 92
    LD C, 9
    CALL HUD_DRAW_STR
    LD A, (G_HEARTS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 128
    LD C, 9
    CALL HUD_DRAW_STR

    ; Row 2: HP & ROOM COORD
    LD HL, STR_HP
    LD B, 8
    LD C, 17
    CALL HUD_DRAW_STR
    LD A, (PL_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 24
    LD C, 17
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    LD B, 35
    LD C, 17
    CALL HUD_DRAW_STR
    LD A, (PL_MAX_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 41
    LD C, 17
    CALL HUD_DRAW_STR

    ; Row 3: Collected Relics Badges!
    LD HL, STR_RELHDR
    LD B, 8
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (G_RELICS)
    BIT 0, A
    JR Z, .nr0
    LD HL, STR_B_WHIP
    LD B, 44
    LD C, 25
    CALL HUD_DRAW_STR
.nr0:
    LD A, (G_RELICS)
    BIT 1, A
    JR Z, .nr1
    LD HL, STR_B_DJMP
    LD B, 78
    LD C, 25
    CALL HUD_DRAW_STR
.nr1:
    LD A, (G_RELICS)
    BIT 2, A
    JR Z, .nr2
    LD HL, STR_B_KEY
    LD B, 110
    LD C, 25
    CALL HUD_DRAW_STR
.nr2:
    LD A, (G_RELICS)
    BIT 3, A
    JR Z, .nr3
    LD HL, STR_B_HP
    LD B, 138
    LD C, 25
    CALL HUD_DRAW_STR
.nr3:

    ; Draw Live 3x3 Fog-of-War Minimap at Bank 2 tile cols 26..28, rows 1..3!
    XOR A                   ; r = 0..8
.mm_lp:
    PUSH AF
    ; Compute row = r / 3, col = r % 3
    LD B, 0
.m_div:
    CP 3
    JR C, .m_d1
    SUB 3
    INC B
    JR .m_div
.m_d1:
    ; B = row (0..2), A = col (0..2)
    ADD A, 26
    ADD A, A
    ADD A, A
    ADD A, A                ; L = (26+col)*8
    LD E, A
    LD A, B
    INC A                   ; row 1..3
    ADD A, RAM_HUD_PGT / 256
    LD D, A                 ; DE = destination tile in RAM_HUD_PGT!
    POP AF
    PUSH AF
    LD C, A
    ; Is r == CUR_ROOM?
    LD A, (CUR_ROOM)
    CP C
    JR NZ, .mm_vis
    LD HL, MM_TILE_CUR
    JR .mm_cp
.mm_vis:
    LD L, C
    LD H, 0
    LD BC, RAM_VISITED
    ADD HL, BC
    LD A, (HL)
    OR A
    LD HL, MM_TILE_VIS
    JR NZ, .mm_cp
    LD HL, MM_TILE_FOG
.mm_cp:
    LD BC, 8
    LDIR
    POP AF
    INC A
    CP 9
    JR C, .mm_lp

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

MM_TILE_FOG: DB $00, $00, $00, $18, $00, $00, $00, $00   ; Subtle fog dot!
MM_TILE_VIS: DB $00, $7E, $42, $42, $42, $7E, $00, $00   ; Hollow visited room!
MM_TILE_CUR: DB $00, $7E, $7E, $7E, $7E, $7E, $00, $00   ; Solid current room!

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
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_JMP), A
.nz:
    BIT 5, B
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
.s1:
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
.s3:
    LD A, 4
    LD E, $1E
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

ROOM_MSG_PTRS:
    DW MSG_R0, MSG_R1, MSG_R2, MSG_R3, MSG_R4, MSG_R5, MSG_R6, MSG_R7, MSG_R8

STR_TITLE:     DB "CASTLEVANIA MV 8X8", 0
STR_MAPHDR:    DB "[MAP]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_HEARTS:    DB "HEARTS", 0
STR_HP:        DB "HP", 0
STR_SLASH:     DB "/", 0
STR_RELHDR:    DB "RELICS", 0
STR_B_WHIP:    DB "WHIP2", 0
STR_B_DJMP:    DB "DJMP", 0
STR_B_KEY:     DB "KEY", 0
STR_B_HP:      DB "HP+", 0
STR_KEY_GUIDE: DB "[L/R/U/D]EXPLORE [Z]JMP/DJMP [X]WHIP [U+X]DAG", 0

MSG_B1:        DB "> CASTLEVANIA MV 8X8 (9-ROOM CASTLE).", 0
MSG_B2:        DB "> FIND RELICS & SILVER KEY TO FACE DRACULA!", 0
MSG_R0:        DB "> CLOCK TOWER: SILVER KEY ON HIGH BALCONY!", 0
MSG_R1:        DB "> GRAND LIBRARY: PATH TO THE THRONE ROOM.", 0
MSG_R2:        DB "> THRONE ROOM: DRACULA AWAITS BEYOND SEAL!", 0
MSG_R3:        DB "> WEST GALLERY: SHAFT UP NEEDS DOUBLE JUMP!", 0
MSG_R4:        DB "> ENTRANCE HALL: EXPLORE EAST, WEST OR DOWN.", 0
MSG_R5:        DB "> CHAPEL: MORNING STAR WHIP ON THE ALTAR!", 0
MSG_R6:        DB "> CATACOMBS: WINGED BOOTS REST HERE!", 0
MSG_R7:        DB "> UNDERGROUND CRYPT: PATHS LEAD WEST & EAST.", 0
MSG_R8:        DB "> ALCHEMY LAB: ANCIENT ELIXIR OF LIFE!", 0

MSG_R_WHIP:    DB "> RELIC! MORNING STAR WHIP (LV2 CHAIN)!", 0
MSG_R_DJMP:    DB "> RELIC! WINGED BOOTS! DOUBLE JUMP UNLOCKED!", 0
MSG_R_KEY:     DB "> RELIC! SILVER KEY! BOSS SEAL CAN BE BROKEN!", 0
MSG_R_HP:      DB "> RELIC! ELIXIR! MAX HP +4 & FULL HEAL!", 0
MSG_HEART:     DB "> CRIMSON HEART! +5 HEARTS!", 0
MSG_HIT:       DB "> WOUNDED BY THE DARKNESS!", 0
MSG_WIN:       DB "> DRACULA VANQUISHED! CASTLE CONQUERED!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/mv_assets/mv_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/mv_assets/mv_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/mv_assets/mv_pct.bin"

    ORG $8000
DATA_ROOMS:
    INCBIN "build/mv_assets/mv_rooms.bin"
"""

def build_mv():
    src = make_metroidvania_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_castlevania_mv.asm")
    with open(asm_path, "w") as f: f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_castlevania_mv.rom")
    with open(rom_path, "wb") as f: f.write(rom)
    print(f"Built pj06_castlevania_mv.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_mv()
