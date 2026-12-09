#!/usr/bin/env python3
"""
PJ06 MSX1 32KB Flat ROM Builder
Builds BOTH comparable editions from a unified Z80 Action RPG codebase:
  1) build/pj06_edA_slide.rom     — Edition A: Room-Lock + Smooth Slide Transition
  2) build/pj06_edC_smooth2px.rom — Edition C: Continuous 2px (4-Phase) Axis Smooth Scroll

Features in both ROMs:
  - MSX1 TMS9918A SCREEN 2 (C-BIOS & Real MSX1 compatible, 32KB Flat ROM with MAP_ROM_PAGE2)
  - Bank 0+1 (32x16 = 256x128px): Real 8x8 QwaukStak/BITRogue monotone+accent playfield
  - Bank 2 (32x8 = 256x64px): 1:1 256-tile Bitmap HUD with 3..5px x 6px Proportional Slim Font
  - Typewriter 3-line Message Log (1 char / 2 frames + PSG click)
  - Smooth 1px-resolution HP / EXP / Enemy HP bars
  - Half-Character Off-Center Bump Combat (Hydlide/Ys style), [Z] DEF stance, [X] Potion, standing [REGEN]
  - Overworld (Ashen Graveyard 64x32) <-> Underground (B1F Hollow Crypt 64x32) via Crypt Stairs
  - PSG 3-channel sound effects & subtle dark-fantasy BGM
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_z80_source(scroll_mode):
    """scroll_mode: 0 = Edition A (Room-Lock + Slide), 1 = Edition C (Continuous 2px 4-Phase Smooth Scroll)"""
    ed_tag = "ED.A SLIDE" if scroll_mode == 0 else "ED.C 2PX"
    return f"""; ============================================================================
; PJ06: ASHEN CRYPT — MSX1 SCREEN 2 ACTION RPG ({ed_tag})
; 32KB Flat ROM ($4000-$BFFF), C-BIOS & Real MSX1 Compatible
; ============================================================================

SCROLL_MODE EQU {scroll_mode}

; --- MSX1 BIOS Entry Points ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- VDP & PSG Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM Map (SCREEN 2, 16KB) ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

; --- RAM Layout ($C000-$D3FF, 5KB total) ---
RAM_HUD_PGT EQU $C000       ; 2048 bytes (Bank 2 bitmap mirror: 32x8 tiles x 8 bytes)
RAM_MAP     EQU $C800       ; 2048 bytes (Mutable 64x32 current world map)
RAM_PNT_BUF EQU $D000       ; 512 bytes  (32x16 playfield PNT buffer for fast VBlank blit)

; --- Game Variables ($D200-$D3FF) ---
VAR_BASE    EQU $D200
V_FRAME     EQU $D200       ; 1B frame counter
V_WORLD     EQU $D201       ; 0 = Overworld, 1 = Crypt
V_KEY_DIR   EQU $D202       ; bits: 0=R, 1=L, 2=D, 3=U
V_KEY_Z     EQU $D203       ; DEF stance held
V_KEY_X     EQU $D204       ; Potion pressed
V_KEY_X_OLD EQU $D205       ; Prev X state

; Player (16-bit world pixel coords: X in 0..504, Y in 0..248)
PL_X        EQU $D210       ; 2B
PL_Y        EQU $D212       ; 2B
PL_DIR      EQU $D214       ; 0=R, 1=L, 2=D, 3=U
PL_HP       EQU $D215
PL_MAXHP    EQU $D216
PL_LV       EQU $D217
PL_EXP      EQU $D218       ; 1B (0..255)
PL_NEXT     EQU $D219
PL_ATK      EQU $D21A
PL_DEF      EQU $D21B
PL_GOLD     EQU $D21C       ; 2B
PL_KEYS     EQU $D21E
PL_POTS     EQU $D21F
PL_INV      EQU $D220       ; invulnerability frames
PL_STILL    EQU $D221       ; standing still counter for REGEN
PL_REGEN    EQU $D222       ; 0/1 regen active
PL_SWORD    EQU $D223       ; 0=IRON BLADE +4, 1=SILVER BLADE +8
PL_WALK_ANI EQU $D224
PL_MOVED    EQU $D225

; Camera (world pixels: CAM_X in 0..256, CAM_Y in 0..128)
CAM_X       EQU $D230       ; 2B
CAM_Y       EQU $D232       ; 2B
CAM_AXIS    EQU $D234       ; Ed.C: 0=aligned, 1=H-scrolling, 2=V-scrolling
CAM_DIRTY   EQU $D235       ; 1 = redraw PNT on VBlank
HUD_DIRTY   EQU $D236       ; 1 = refresh status HUD

; Combat / Target Display
TGT_TIMER   EQU $D238       ; frames remaining to show enemy card in HUD
TGT_TYPE    EQU $D239
TGT_HP      EQU $D23A
TGT_MAXHP   EQU $D23B
SPARK_TMR   EQU $D23C
SPARK_X     EQU $D23D       ; screen X
SPARK_Y     EQU $D23E       ; screen Y

; PSG Sound Engine
SFX_TMR     EQU $D240
SFX_TYPE    EQU $D241
BGM_TMR     EQU $D242
BGM_IDX     EQU $D243

; Typewriter Message Log
TW_ACTIVE   EQU $D248
TW_IDX      EQU $D249
TW_X        EQU $D24A
TW_TMR      EQU $D24B
LOG_BUF_0   EQU $D250       ; 52 bytes
LOG_BUF_1   EQU $D284       ; 52 bytes
LOG_BUF_2   EQU $D2B8       ; 52 bytes

; Enemy Table: 6 enemies x 12 bytes = 72 bytes ($D300..$D347)
; +0: type (0=dead, 1=Skel, 2=Slime, 3=Bat, 4=SkullKnight)
; +1..2: X (2B)
; +3..4: Y (2B)
; +5: HP
; +6: MAXHP
; +7: DIR (0..3)
; +8: AI_TMR
; +9: HURT_TMR
; +10: ATK
; +11: EXP
ENEMY_TAB   EQU $D300
NUM_ENEMIES EQU 6

; Scratch vars
TMP_0       EQU $D350
TMP_1       EQU $D351
TMP_2       EQU $D352
TMP_3       EQU $D353
TMP_HL      EQU $D354       ; 2B
TMP_DE      EQU $D356       ; 2B
TMP_BC      EQU $D358       ; 2B
TMP_LUT_HI  EQU $D35A
TMP_TX      EQU $D35B
TMP_TY      EQU $D35C
NUM_STR     EQU $D360       ; 8 bytes decimal conversion buffer

; ============================================================================
; ROM HEADER ($4000)
; ============================================================================
    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

; ============================================================================
; STARTUP & PAGE 2 SLOT MAPPING (C-BIOS + MSX1 Hardware Safe)
; ============================================================================
START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI

    ; Switch to SCREEN 2 via MSX BIOS
    LD A, 2
    CALL CHGMOD

    ; Configure VDP SCREEN 2 registers cleanly (8x8 sprites, black border)
    DI
    LD B, $02
    LD C, 0
    CALL VDP_WR_REG         ; R#0: M3=1 (SCREEN 2)
    LD B, $E0
    LD C, 1
    CALL VDP_WR_REG         ; R#1: 16KB, Display ON, VBlank IRQ ON, 8x8 sprites
    LD B, $06
    LD C, 2
    CALL VDP_WR_REG         ; R#2: PNT = $1800
    LD B, $FF
    LD C, 3
    CALL VDP_WR_REG         ; R#3: PCT = $2000 (3 banks)
    LD B, $03
    LD C, 4
    CALL VDP_WR_REG         ; R#4: PGT = $0000 (3 banks)
    LD B, $36
    LD C, 5
    CALL VDP_WR_REG         ; R#5: SAT = $1B00
    LD B, $07
    LD C, 6
    CALL VDP_WR_REG         ; R#6: SGT = $3800
    LD B, $01
    LD C, 7
    CALL VDP_WR_REG         ; R#7: Black border

    ; Load 8x8 Sprites into VRAM SGT ($3800)
    LD HL, DATA_SPRITES
    LD DE, VRAM_SGT
    LD BC, 136              ; 17 sprites x 8 bytes
    CALL VDP_LDIRVM

    ; Initialize Bank 2 PNT ($1A00..$1AFF) to 0..255 (1:1 bitmap canvas!)
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2_pnt_loop:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2_pnt_loop

    ; Silence PSG initially
    CALL PSG_INIT
    EI

    ; Initialize Game State
    CALL INIT_GAME

; ============================================================================
; MAIN 60FPS GAME LOOP
; ============================================================================
MAIN_LOOP:
    HALT                    ; Sync to VBlank (60Hz / 50Hz)

    ; Increment frame counter
    LD HL, V_FRAME
    INC (HL)

    ; 1. VBlank VRAM Updates: SAT FIRST (zero sprite flicker!), then fast OTIR PNT blit!
    DI
    CALL UPDATE_SAT
    LD A, (CAM_DIRTY)
    OR A
    JR Z, .skip_pnt
    XOR A
    LD (CAM_DIRTY), A
    CALL BLIT_PNT_PLAYFIELD
.skip_pnt:
    EI

    ; 2. Typewriter tick (1 char every 2 frames -> tiny 8-16B VRAM write!)
    CALL LOG_TICK

    ; 3. Refresh HUD status if dirty
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .skip_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.skip_hud:

    ; 4. Read Inputs (Keyboard SNSMAT + Joystick GTSTCK/GTTRIG)
    CALL READ_INPUT

    ; 5. Update Player Movement, Tile Interactions & Scroll Camera
    CALL UPDATE_PLAYER

    ; 6. Update Enemies & Half-Character Off-Center Bump Combat
    CALL UPDATE_ENEMIES

    ; 7. Update Timers (Spark, Enemy Target Card, PSG Sound/BGM)
    CALL UPDATE_TIMERS
    CALL PSG_UPDATE

    JP MAIN_LOOP

; ============================================================================
; MAP_ROM_PAGE2: Maps same slot as Page 1 ($4000) into Page 2 ($8000)
; ============================================================================
MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A                 ; C = primary slot of Page 1
    LD HL, EXPTBL
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    BIT 7, C
    JR Z, .do_enaslt
    ; Expanded slot: read subslot from SLTTBL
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
.do_enaslt:
    LD A, C
    LD H, $80
    CALL ENASLT
    RET

; ============================================================================
; LOW-LEVEL VDP HELPERS
; ============================================================================
VDP_WR_REG:
    ; B = value, C = register
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

VDP_SET_WR:
    ; HL = VRAM address (0..$3FFF)
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    OR $40
    OUT (VDP_CTRL), A
    RET

VDP_LDIRVM:
    ; HL = RAM/ROM src, DE = VRAM dst, BC = len
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
.loop:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .loop
    RET

VDP_FILLVM:
    ; A = fill byte, HL = VRAM dst, BC = len
    LD D, A
    CALL VDP_SET_WR
.loop:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .loop
    RET

; ============================================================================
; INITIALIZE GAME & LOAD WORLD
; ============================================================================
INIT_GAME:
    ; Clear variables
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0150
    LD (HL), 0
    LDIR

    ; Initial player stats
    LD A, 40
    LD (PL_HP), A
    LD A, 50
    LD (PL_MAXHP), A
    LD A, 1
    LD (PL_LV), A
    LD A, 40
    LD (PL_NEXT), A
    LD A, 8
    LD (PL_ATK), A
    LD A, 4
    LD (PL_DEF), A
    LD A, 2
    LD (PL_POTS), A

    ; Clear log buffers
    XOR A
    LD (LOG_BUF_0), A
    LD (LOG_BUF_1), A
    LD (LOG_BUF_2), A

    ; Build Bank 2 HUD Frame & Colors
    CALL HUD_INIT_STATIC

    ; Load Overworld (World 0) at Chapel Road (15*8, 8*8)
    XOR A
    LD (V_WORLD), A
    LD HL, 120
    LD (PL_X), HL
    LD HL, 64
    LD (PL_Y), HL
    CALL LOAD_WORLD

    ; Welcome typewriter messages
    LD HL, MSG_BOOT_1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_BOOT_2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_BOOT_3
    CALL LOG_PUSH
    RET

; ============================================================================
; LOAD_WORLD: Loads Bank 0+1 PGT/PCT, copies 64x32 map to RAM_MAP, spawns enemies
; ============================================================================
LOAD_WORLD:
    DI
    LD A, (V_WORLD)
    OR A
    JR NZ, .load_crypt

    ; --- Overworld (Ashen Graveyard) ---
    LD HL, DATA_OW_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_OW_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_OW_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_OW_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, DATA_MAP_OW
    LD DE, RAM_MAP
    LD BC, 2048
    LDIR
    JR .world_loaded

.load_crypt:
    ; --- Underground (B1F Hollow Crypt) ---
    LD HL, DATA_CR_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_CR_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_CR_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_CR_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, DATA_MAP_CR
    LD DE, RAM_MAP
    LD BC, 2048
    LDIR

.world_loaded:
    EI
    ; Spawn enemies for this world
    CALL SPAWN_ENEMIES

    ; Snap camera to player
    CALL SNAP_CAMERA
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_HEADER
    RET

; ============================================================================
; SPAWN ENEMIES FOR CURRENT WORLD
; ============================================================================
SPAWN_ENEMIES:
    LD A, (V_WORLD)
    OR A
    JR NZ, .crypt_en
    LD HL, ENEMY_INIT_OW
    JR .copy_en
.crypt_en:
    LD HL, ENEMY_INIT_CR
.copy_en:
    LD DE, ENEMY_TAB
    LD BC, 72
    LDIR
    RET

; ============================================================================
; READ INPUTS (MSX Keyboard SNSMAT + Joystick 1)
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_DIR), A
    LD (V_KEY_Z), A
    LD (V_KEY_X), A

    ; Row 8: Bit7=R, Bit6=D, Bit5=U, Bit4=L, Bit0=SPACE (Active LOW)
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .no_r
    LD A, (V_KEY_DIR)
    OR $01
    LD (V_KEY_DIR), A
.no_r:
    BIT 4, B
    JR NZ, .no_l
    LD A, (V_KEY_DIR)
    OR $02
    LD (V_KEY_DIR), A
.no_l:
    BIT 6, B
    JR NZ, .no_d
    LD A, (V_KEY_DIR)
    OR $04
    LD (V_KEY_DIR), A
.no_d:
    BIT 5, B
    JR NZ, .no_u
    LD A, (V_KEY_DIR)
    OR $08
    LD (V_KEY_DIR), A
.no_u:
    BIT 0, B
    JR NZ, .no_spc
    LD A, 1
    LD (V_KEY_Z), A
.no_spc:

    ; Row 5: Bit7=Z (DEF), Bit5=X (POTION) (Active LOW)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .no_z
    LD A, 1
    LD (V_KEY_Z), A
.no_z:
    BIT 5, B
    JR NZ, .no_x
    LD A, 1
    LD (V_KEY_X), A
.no_x:

    ; Also check Joystick 1 via GTSTCK(1) & GTTRIG(1)
    LD A, 1
    CALL GTSTCK
    OR A
    JR Z, .joy_trig
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    JR .joy_trig
.jr: LD A, (V_KEY_DIR)
    OR $01
    LD (V_KEY_DIR), A
    JR .joy_trig
.jl: LD A, (V_KEY_DIR)
    OR $02
    LD (V_KEY_DIR), A
    JR .joy_trig
.jd: LD A, (V_KEY_DIR)
    OR $04
    LD (V_KEY_DIR), A
    JR .joy_trig
.ju: LD A, (V_KEY_DIR)
    OR $08
    LD (V_KEY_DIR), A
.joy_trig:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_Z), A
    RET

; ============================================================================
; UPDATE PLAYER MOVEMENT, CORNER SLIDE, INTERACTIONS & CAMERA
; ============================================================================
UPDATE_PLAYER:
    ; Check [X] Potion edge trigger
    LD A, (V_KEY_X)
    LD B, A
    LD A, (V_KEY_X_OLD)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_X_OLD), A
    LD A, C
    OR A
    CALL NZ, USE_POTION

    ; Movement speed: 2px/frame normally, 1px/frame in DEF stance
    LD A, (V_KEY_Z)
    OR A
    JR Z, .spd2
    LD A, (V_FRAME)
    AND 1
    JR NZ, .no_move_step    ; 1px/2frames when DEF held -> ~1px/f feel
.spd2:
    XOR A
    LD (PL_MOVED), A

    LD A, (V_KEY_DIR)
    OR A
    JR Z, .check_regen

    ; Reset standing regen timer on movement
    XOR A
    LD (PL_STILL), A
    LD A, (PL_REGEN)
    OR A
    JR Z, .do_move
    XOR A
    LD (PL_REGEN), A
    CALL HUD_DRAW_HEADER

.do_move:
    ; Ed.C: constant 1px/frame at 60fps (identical speed whether scrolling or fixed!)
    ; Ed.A: 2px/frame normal, 1px/frame in DEF stance
    LD A, SCROLL_MODE
    OR A
    LD B, 1
    JR NZ, .step_loop
    LD A, (V_KEY_Z)
    OR A
    LD B, 2
    JR Z, .step_loop
    LD B, 1
.step_loop:
    PUSH BC
    CALL TRY_MOVE_1PX
    POP BC
    DJNZ .step_loop

    LD A, (PL_MOVED)
    OR A
    JR Z, .after_move
    LD HL, PL_WALK_ANI
    INC (HL)
    JR .after_move

.check_regen:
    ; Standing still -> REGEN after 60 frames if HP < MAXHP
    LD A, (PL_HP)
    LD B, A
    LD A, (PL_MAXHP)
    CP B
    JR Z, .after_move
    LD HL, PL_STILL
    INC (HL)
    LD A, (HL)
    CP 50
    JR C, .after_move
    LD (HL), 15             ; Heal every 35 frames once active!
    LD HL, PL_HP
    INC (HL)
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, (PL_REGEN)
    OR A
    JR NZ, .after_move
    LD A, 1
    LD (PL_REGEN), A
    CALL HUD_DRAW_HEADER
    LD HL, MSG_REGEN
    CALL LOG_PUSH
    JR .after_move

.no_move_step:
.after_move:
    ; Update Camera according to Edition A vs Edition C!
    CALL UPDATE_CAMERA
    RET

; Try moving player by 1 pixel in pressed direction (with 2px corner slide!)
TRY_MOVE_1PX:
    LD A, (V_KEY_DIR)
    BIT 0, A
    JR NZ, .try_r
    BIT 1, A
    JR NZ, .try_l
    BIT 2, A
    JR NZ, .try_d
    BIT 3, A
    JR NZ, .try_u
    RET

.try_r:
    XOR A
    LD (PL_DIR), A
    LD HL, (PL_X)
    INC HL
    LD DE, (PL_Y)
    CALL CHECK_BOX_WALKABLE
    RET NZ
    LD (PL_X), HL
    LD A, 1
    LD (PL_MOVED), A
    RET

.try_l:
    LD A, 1
    LD (PL_DIR), A
    LD HL, (PL_X)
    LD A, H
    OR L
    RET Z
    DEC HL
    LD DE, (PL_Y)
    CALL CHECK_BOX_WALKABLE
    RET NZ
    LD (PL_X), HL
    LD A, 1
    LD (PL_MOVED), A
    RET

.try_d:
    LD A, 2
    LD (PL_DIR), A
    LD HL, (PL_X)
    LD DE, (PL_Y)
    INC DE
    CALL CHECK_BOX_WALKABLE
    RET NZ
    LD (PL_Y), DE
    LD A, 1
    LD (PL_MOVED), A
    RET

.try_u:
    LD A, 3
    LD (PL_DIR), A
    LD DE, (PL_Y)
    LD A, D
    OR E
    RET Z
    DEC DE
    LD HL, (PL_X)
    CALL CHECK_BOX_WALKABLE
    RET NZ
    LD (PL_Y), DE
    LD A, 1
    LD (PL_MOVED), A
    RET

; Check 6x6 inner hitbox of 8x8 hero at (HL=x, DE=y): checks 4 corners (x+1,y+1)..(x+6,y+6)
; Returns Z if walkable, NZ if blocked. Preserves HL, DE.
CHECK_BOX_WALKABLE:
    PUSH HL
    PUSH DE
    ; Corner 1: (x+1, y+1)
    INC HL
    INC DE
    CALL CHECK_PT_TILE
    JR NZ, .blocked
    ; Corner 2: (x+6, y+1)
    LD BC, 5
    ADD HL, BC
    CALL CHECK_PT_TILE
    JR NZ, .blocked
    ; Corner 3: (x+6, y+6)
    EX DE, HL
    LD BC, 5
    ADD HL, BC
    EX DE, HL
    CALL CHECK_PT_TILE
    JR NZ, .blocked
    ; Corner 4: (x+1, y+6)
    OR A
    LD BC, 5
    SBC HL, BC
    CALL CHECK_PT_TILE
    JR NZ, .blocked
    POP DE
    POP HL
    XOR A                   ; Z = walkable
    RET
.blocked:
    POP DE
    POP HL
    OR 1                    ; NZ = blocked
    RET

; Check single pixel (HL=x, DE=y) against RAM_MAP (64x32 tiles)
; Also handles interactive tiles (9=chest, 10=key, 11=door, 12=stairs, 13=shrine)!
CHECK_PT_TILE:
    PUSH HL
    PUSH DE
    PUSH BC
    ; tx = HL >> 3 (0..63), ty = DE >> 3 (0..31)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 64
    JR NC, .solid
    LD C, A                 ; C = tx (0..63)

    SRL D
    RR E
    SRL D
    RR E
    SRL D
    RR E
    LD A, E
    CP 32
    JR NC, .solid
    ; Offset = ty * 64 + tx
    LD H, 0
    LD L, A
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    LD B, 0
    ADD HL, BC
    LD BC, RAM_MAP
    ADD HL, BC
    LD A, (HL)              ; A = tile ID (0..15)

    ; Walkable tiles: 0, 1, 2, 14
    OR A
    JP Z, .ok
    CP 1
    JP Z, .ok
    CP 2
    JP Z, .ok
    CP 14
    JP Z, .ok

    ; Interactive tiles: 9=Chest, 10=Key, 11=Locked Door, 12=Stairs, 13=Shrine
    CP 9
    JR Z, .hit_chest
    CP 10
    JR Z, .hit_key
    CP 11
    JP Z, .hit_door
    CP 12
    JP Z, .hit_stairs
    CP 13
    JP Z, .hit_shrine

.solid:
    POP BC
    POP DE
    POP HL
    OR 1
    RET
.ok:
    POP BC
    POP DE
    POP HL
    XOR A
    RET

.hit_chest:
    LD (HL), 0              ; Open chest!
    LD A, (PL_SWORD)
    OR A
    JR NZ, .chest_pot
    LD A, 1
    LD (PL_SWORD), A
    LD A, (PL_ATK)
    ADD A, 4
    LD (PL_ATK), A
    LD HL, MSG_CHEST_SWD
    JR .chest_done
.chest_pot:
    LD HL, PL_POTS
    INC (HL)
    LD HL, MSG_CHEST_POT
.chest_done:
    CALL LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    JP .ok

.hit_key:
    LD (HL), 0
    LD HL, PL_KEYS
    INC (HL)
    LD HL, MSG_KEY_GET
    CALL LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    JP .ok

.hit_door:
    LD A, (PL_KEYS)
    OR A
    JR Z, .door_locked
    DEC A
    LD (PL_KEYS), A
    LD (HL), 0              ; Unlock!
    LD HL, MSG_DOOR_OPEN
    CALL LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    JP .ok
.door_locked:
    LD A, (TW_ACTIVE)
    OR A
    JP NZ, .solid
    LD HL, MSG_DOOR_LOCK
    CALL LOG_PUSH
    JP .solid

.hit_shrine:
    LD A, (PL_HP)
    LD B, A
    LD A, (PL_MAXHP)
    CP B
    JP Z, .solid
    LD (PL_HP), A
    LD HL, MSG_SHRINE
    CALL LOG_PUSH
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    JP .solid

.hit_stairs:
    ; Toggle World 0 <-> World 1!
    POP BC
    POP DE
    POP HL
    LD A, (V_WORLD)
    XOR 1
    LD (V_WORLD), A
    OR A
    JR NZ, .to_crypt
    ; Back to Overworld near stairs
    LD HL, 47*8
    LD (PL_X), HL
    LD HL, 5*8
    LD (PL_Y), HL
    CALL LOAD_WORLD
    LD HL, MSG_WARP_OW
    CALL LOG_PUSH
    JR .warp_ret
.to_crypt:
    LD HL, 4*8
    LD (PL_X), HL
    LD HL, 3*8
    LD (PL_Y), HL
    CALL LOAD_WORLD
    LD HL, MSG_WARP_CR
    CALL LOG_PUSH
.warp_ret:
    LD A, 4
    CALL PLAY_SFX
    OR 1                    ; Stop current 1px step
    RET

; Use Potion [X]
USE_POTION:
    LD A, (PL_POTS)
    OR A
    RET Z
    LD A, (PL_HP)
    LD B, A
    LD A, (PL_MAXHP)
    CP B
    RET Z
    LD HL, PL_POTS
    DEC (HL)
    LD A, (PL_HP)
    ADD A, 20
    LD B, A
    LD A, (PL_MAXHP)
    CP B
    JR NC, .pot_ok
    LD B, A
.pot_ok:
    LD A, B
    LD (PL_HP), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 5
    CALL PLAY_SFX
    LD HL, MSG_POTION
    CALL LOG_PUSH
    RET

; ============================================================================
; CAMERA SYSTEM — EDITION A (ROOM-LOCK + SLIDE) vs EDITION C (CONTINUOUS 2PX)
; ============================================================================
SNAP_CAMERA:
    LD A, SCROLL_MODE
    OR A
    JR NZ, .snap_c
    ; Ed.A: Snap to 2x2 room (0 or 256 in X, 0 or 128 in Y)
    LD HL, (PL_X)
    LD A, H
    OR A
    LD HL, 0
    JR Z, .sx_ok
    LD HL, 256
.sx_ok:
    LD (CAM_X), HL
    LD HL, (PL_Y)
    LD A, L
    CP 128
    LD HL, 0
    JR C, .sy_ok
    LD HL, 128
.sy_ok:
    LD (CAM_Y), HL
    RET

.snap_c:
    ; Ed.C: Center on player, clamped to 0..256 (X) and 0..128 (Y), 8px aligned initially
    LD HL, (PL_X)
    LD DE, 124
    OR A
    SBC HL, DE
    JR NC, .cx_pos
    LD HL, 0
.cx_pos:
    LD A, H
    OR A
    JR Z, .cx_ok
    LD HL, 256
.cx_ok:
    LD A, L
    AND $F8
    LD L, A
    LD (CAM_X), HL

    LD HL, (PL_Y)
    LD DE, 60
    OR A
    SBC HL, DE
    JR NC, .cy_pos
    LD HL, 0
.cy_pos:
    LD A, L
    CP 128
    JR C, .cy_ok
    LD HL, 128
.cy_ok:
    LD A, L
    AND $F8
    LD L, A
    LD (CAM_Y), HL
    XOR A
    LD (CAM_AXIS), A
    RET

UPDATE_CAMERA:
    LD A, SCROLL_MODE
    OR A
    JP NZ, UPDATE_CAMERA_EDC

    ; --- EDITION A: Room-Lock + Smooth Slide Transition! ---
    LD HL, (PL_X)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    ; Check Right edge (>= 248) when CAM_X == 0
    LD A, H
    OR A
    JR NZ, .slide_r
    LD A, L
    CP 248
    JR C, .chk_l
.slide_r:
    LD A, (CAM_X+1)
    OR A
    JR NZ, .chk_v           ; Already in East room
    ; Smooth slide East: 32 steps x 8px = 256px!
    LD B, 32
.sr_lp:
    PUSH BC
    LD HL, (CAM_X)
    LD DE, 8
    ADD HL, DE
    LD (CAM_X), HL
    CALL BUILD_PNT_BUFFER
    HALT
    DI
    CALL BLIT_PNT_PLAYFIELD
    CALL UPDATE_SAT
    EI
    POP BC
    DJNZ .sr_lp
    LD HL, 258
    LD (PL_X), HL
    CALL HUD_DRAW_HEADER
    RET

.chk_l:
    ; Check Left edge (< 2) when CAM_X == 256
    LD A, (CAM_X+1)
    OR A
    JR Z, .chk_v
    LD HL, (PL_X)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    JR C, .do_slide_l
    LD A, H
    OR A
    JR NZ, .chk_v
    LD A, L
    CP 2
    JR NC, .chk_v
.do_slide_l:
    LD B, 32
.sl_lp:
    PUSH BC
    LD HL, (CAM_X)
    LD DE, 8
    OR A
    SBC HL, DE
    LD (CAM_X), HL
    CALL BUILD_PNT_BUFFER
    HALT
    DI
    CALL BLIT_PNT_PLAYFIELD
    CALL UPDATE_SAT
    EI
    POP BC
    DJNZ .sl_lp
    LD HL, 246
    LD (PL_X), HL
    CALL HUD_DRAW_HEADER
    RET

.chk_v:
    LD HL, (PL_Y)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .slide_d
    LD A, L
    CP 120
    JR C, .chk_u
.slide_d:
    LD A, (CAM_Y)
    CP 128
    RET Z
    LD B, 16
.sd_lp:
    PUSH BC
    LD HL, (CAM_Y)
    LD DE, 8
    ADD HL, DE
    LD (CAM_Y), HL
    CALL BUILD_PNT_BUFFER
    HALT
    DI
    CALL BLIT_PNT_PLAYFIELD
    CALL UPDATE_SAT
    EI
    POP BC
    DJNZ .sd_lp
    LD HL, 130
    LD (PL_Y), HL
    CALL HUD_DRAW_HEADER
    RET

.chk_u:
    LD A, (CAM_Y)
    OR A
    RET Z
    LD HL, (PL_Y)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    JR C, .do_slide_u
    LD A, L
    CP 2
    RET NC
.do_slide_u:
    LD B, 16
.su_lp:
    PUSH BC
    LD HL, (CAM_Y)
    LD DE, 8
    OR A
    SBC HL, DE
    LD (CAM_Y), HL
    CALL BUILD_PNT_BUFFER
    HALT
    DI
    CALL BLIT_PNT_PLAYFIELD
    CALL UPDATE_SAT
    EI
    POP BC
    DJNZ .su_lp
    LD HL, 118
    LD (PL_Y), HL
    CALL HUD_DRAW_HEADER
    RET

; --- EDITION C: Continuous 2px (4-Phase) Axis Smooth Scroll! ---
UPDATE_CAMERA_EDC:
    ; Compute target_x = clamp(PL_X - 124, 0, 256) & ~1
    LD HL, (PL_X)
    LD DE, 124
    OR A
    SBC HL, DE
    JR NC, .tx_p
    LD HL, 0
.tx_p:
    LD A, H
    OR A
    JR Z, .tx_ok
    LD HL, 256
.tx_ok:
    RES 0, L                ; 2px step alignment
    LD (TMP_HL), HL         ; TMP_HL = target_x

    ; Compute target_y = clamp(PL_Y - 60, 0, 128) & ~1
    LD HL, (PL_Y)
    LD DE, 60
    OR A
    SBC HL, DE
    JR NC, .ty_p
    LD HL, 0
.ty_p:
    LD A, L
    CP 128
    JR C, .ty_ok
    LD HL, 128
.ty_ok:
    RES 0, L
    LD (TMP_DE), HL         ; TMP_DE = target_y

    ; Determine desired axis: if player moving H (dir 0/1) prefer X; if moving V (dir 2/3) prefer Y!
    LD A, (PL_DIR)
    CP 2
    JR NC, .want_y

.want_x:
    ; If CAM_Y is mid-tile (CAM_Y & 7 != 0), finish snapping CAM_Y to 8px boundary (2px/f) first
    LD A, (CAM_Y)
    AND 7
    JR Z, .step_x_only
    CP 4
    JR NC, .snap_y_up
    LD HL, (CAM_Y)
    DEC HL
    DEC HL
    LD (CAM_Y), HL
    JP .cam_rebuild
.snap_y_up:
    LD HL, (CAM_Y)
    INC HL
    INC HL
    LD (CAM_Y), HL
    JP .cam_rebuild

.want_y:
    ; If CAM_X is mid-tile (CAM_X & 7 != 0), finish snapping CAM_X to 8px boundary (2px/f) first
    LD A, (CAM_X)
    AND 7
    JR Z, .step_y_only
    CP 4
    JR NC, .snap_x_up
    LD HL, (CAM_X)
    DEC HL
    DEC HL
    LD (CAM_X), HL
    JP .cam_rebuild
.snap_x_up:
    LD HL, (CAM_X)
    INC HL
    INC HL
    LD (CAM_X), HL
    JP .cam_rebuild

.step_x_only:
    LD HL, (TMP_HL)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    RET Z
    JR C, .cam_x_dec
    ; CAM_X += 2
    LD HL, (CAM_X)
    INC HL
    INC HL
    LD (CAM_X), HL
    JR .cam_rebuild
.cam_x_dec:
    LD HL, (CAM_X)
    DEC HL
    DEC HL
    LD (CAM_X), HL
    JR .cam_rebuild

.step_y_only:
    LD HL, (TMP_DE)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    RET Z
    JR C, .cam_y_dec
    LD HL, (CAM_Y)
    INC HL
    INC HL
    LD (CAM_Y), HL
    JR .cam_rebuild
.cam_y_dec:
    LD HL, (CAM_Y)
    DEC HL
    DEC HL
    LD (CAM_Y), HL

.cam_rebuild:
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    RET

; ============================================================================
; BUILD_PNT_BUFFER: Fills 512B RAM_PNT_BUF (32x16) using base or 4-phase LUT!
; ============================================================================
BUILD_PNT_BUFFER:
    ; Base tile coords: tx0 = CAM_X >> 3, ty0 = CAM_Y >> 3
    LD HL, (CAM_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    LD (TMP_TX), A

    LD A, (CAM_Y)
    RRCA
    RRCA
    RRCA
    AND $1F
    LD (TMP_TY), A

    ; Compute start ptr in RAM_MAP: RAM_MAP + ty0*64 + tx0
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *64
    LD A, (TMP_TX)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_MAP
    ADD HL, DE              ; HL = map src ptr
    LD DE, RAM_PNT_BUF      ; DE = PNT dst ptr

    ; Check sub-pixel phases (only non-zero in Ed.C!)
    LD A, (CAM_X)
    AND 6
    JR NZ, .build_h_shift
    LD A, (CAM_Y)
    AND 6
    JR NZ, .build_v_shift

    ; --- Phase 0 (Aligned): straight 32x16 copy ---
    LD B, 16
.p0_row:
    PUSH BC
    LD BC, 32
    LDIR
    LD BC, 32               ; advance map ptr by 64-32 = 32
    ADD HL, BC
    POP BC
    DJNZ .p0_row
    RET

.build_h_shift:
    ; A = 2, 4, or 6 -> phase_idx = (A>>1)-1 (0, 1, or 2)
    RRCA
    DEC A                   ; 0, 1, 2
    LD C, A
    LD A, (V_WORLD)
    OR A
    LD A, DATA_OW_HLUT / 256
    JR Z, .hlut_ok
    LD A, DATA_CR_HLUT / 256
.hlut_ok:
    ADD A, C
    LD (TMP_LUT_HI), A      ; 256-byte aligned LUT page!

    EXX
    LD A, (TMP_LUT_HI)
    LD H, A                 ; H' = 256-byte aligned LUT page!
    EXX
    LD B, 16
.ph_row:
    PUSH BC
    LD B, 32
.ph_col:
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    INC HL
    OR (HL)
    EXX
    LD L, A
    LD A, (HL)              ; Fast O(1) LUT lookup via shadow HL'!
    EXX
    LD (DE), A
    INC DE
    DJNZ .ph_col
    LD BC, 32
    ADD HL, BC
    POP BC
    DJNZ .ph_row
    RET

.build_v_shift:
    ; A = 2, 4, or 6 -> phase_idx = (A>>1)-1
    RRCA
    DEC A
    LD C, A
    LD A, (V_WORLD)
    OR A
    LD A, DATA_OW_VLUT / 256
    JR Z, .vlut_ok
    LD A, DATA_CR_VLUT / 256
.vlut_ok:
    ADD A, C
    LD (TMP_LUT_HI), A

    EXX
    LD A, (TMP_LUT_HI)
    LD H, A                 ; H' = V-LUT page
    EXX
    PUSH HL
    POP IX                  ; IX = map[y][x]
    LD BC, 64
    ADD HL, BC              ; HL = map[y+1][x]
    LD B, 16
.pv_row:
    PUSH BC
    LD B, 32
.pv_col:
    LD A, (IX+0)
    RLCA
    RLCA
    RLCA
    RLCA
    OR (HL)
    EXX
    LD L, A
    LD A, (HL)
    EXX
    LD (DE), A
    INC IX
    INC HL
    INC DE
    DJNZ .pv_col
    LD BC, 32
    ADD IX, BC
    ADD HL, BC
    POP BC
    DJNZ .pv_row
    RET

BLIT_PNT_PLAYFIELD:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR                    ; Fast 256B VBlank burst!
    OTIR                    ; Fast 256B VBlank burst (512B total in ~10.7k T-states!)
    RET

; ============================================================================
; UPDATE ENEMIES & HALF-CHARACTER OFF-CENTER BUMP COMBAT
; ============================================================================
UPDATE_ENEMIES:
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.en_loop:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .en_next

    ; Decrement hurt flash timer
    LD A, (IX+9)
    OR A
    JR Z, .en_ai
    DEC (IX+9)

.en_ai:
    ; Move enemy every 3 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .en_col

    ; AI timer: change direction occasionally
    INC (IX+8)
    LD A, (IX+8)
    AND $1F
    JR NZ, .en_move
    ; Pick new dir loosely toward player or pseudo-random
    LD A, (V_FRAME)
    XOR (IX+1)
    AND 3
    LD (IX+7), A

.en_move:
    LD L, (IX+1)
    LD H, (IX+2)
    LD E, (IX+3)
    LD D, (IX+4)
    LD A, (IX+7)
    OR A
    JR Z, .em_r
    CP 1
    JR Z, .em_l
    CP 2
    JR Z, .em_d
    DEC DE
    JR .em_chk
.em_r: INC HL
    JR .em_chk
.em_l: DEC HL
    JR .em_chk
.em_d: INC DE
.em_chk:
    CALL CHECK_ENEMY_WALKABLE
    JR NZ, .em_turn
    LD (IX+1), L
    LD (IX+2), H
    LD (IX+3), E
    LD (IX+4), D
    JR .en_col
.em_turn:
    LD A, (IX+7)
    XOR 1
    LD (IX+7), A

.en_col:
    ; --- Check Collision with Player (8x8 AABB) ---
    ; dx = |PL_X - EN_X|
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    JR NC, .dx_pos
    ; Negate HL
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.dx_pos:
    LD A, H
    OR A
    JP NZ, .en_next
    LD A, L
    CP 8
    JP NC, .en_next
    LD (TMP_0), A           ; TMP_0 = dx (0..7)

    ; dy = |PL_Y - EN_Y|
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    JR NC, .dy_pos
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.dy_pos:
    LD A, H
    OR A
    JP NZ, .en_next
    LD A, L
    CP 8
    JP NC, .en_next
    LD (TMP_1), A           ; TMP_1 = dy (0..7)

    ; Skip if enemy already in hurt cooldown
    LD A, (IX+9)
    OR A
    JP NZ, .en_next

    ; === HALF-CHARACTER OFF-CENTER BUMP CHECK! ===
    ; If moving H (DIR 0/1): offset = dy (TMP_1). If moving V (DIR 2/3): offset = dx (TMP_0).
    LD A, (PL_DIR)
    CP 2
    JR C, .off_h
    LD A, (TMP_0)
    JR .off_eval
.off_h:
    LD A, (TMP_1)
.off_eval:
    CP 3                    ; >= 3px off-center -> CLEAN HALF-CHAR SIDE BUMP!
    JR NC, .side_bump

    ; --- HEAD-ON CLASH (offset 0..2px) ---
    ; Enemy takes half ATK (or full if ATK<=4)
    LD A, (PL_ATK)
    SRL A
    OR A
    JR NZ, .ho_edmg
    LD A, 1
.ho_edmg:
    CALL DAMAGE_ENEMY
    ; Player takes damage unless invulnerable
    LD A, (PL_INV)
    OR A
    JR NZ, .en_next
    LD A, (IX+10)           ; enemy ATK
    LD B, A
    LD A, (PL_DEF)
    SRL A
    LD C, A
    LD A, B
    SUB C
    JR NC, .ho_pd1
    LD A, 1
.ho_pd1:
    OR A
    JR NZ, .ho_pd2
    LD A, 1
.ho_pd2:
    ; If [Z] DEF held, halve damage!
    LD B, A
    LD A, (V_KEY_Z)
    OR A
    LD A, B
    JR Z, .ho_apply
    SRL A
    OR A
    JR NZ, .ho_apply
    LD A, 1
.ho_apply:
    LD B, A
    LD A, (PL_HP)
    SUB B
    JR NC, .hp_alive
    LD A, (PL_MAXHP)        ; Respawn at chapel with full HP on KO in prototype
    LD (PL_HP), A
    LD HL, 120
    LD (PL_X), HL
    LD HL, 64
    LD (PL_Y), HL
    LD HL, MSG_KO_RESPAWN
    CALL LOG_PUSH
    JR .ho_fin
.hp_alive:
    LD (PL_HP), A
    LD HL, MSG_HEAD_ON
    CALL LOG_PUSH
.ho_fin:
    LD A, 25
    LD (PL_INV), A
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    JR .en_next

.side_bump:
    ; --- CLEAN HALF-CHARACTER SIDE BUMP! (0 DMG TO PLAYER!) ---
    LD A, (PL_ATK)
    CALL DAMAGE_ENEMY
    LD A, 1
    CALL PLAY_SFX
    LD A, (IX+0)
    OR A
    JR Z, .en_next          ; Already logged defeat
    LD HL, MSG_SIDE_BUMP
    CALL LOG_PUSH

.en_next:
    LD DE, 12
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .en_loop
    RET

; Apply A damage to enemy at IX, knock back, spark, update HUD target, handle defeat/level up
DAMAGE_ENEMY:
    LD B, A
    LD A, (IX+5)
    SUB B
    JP C, .en_dead
    JP Z, .en_dead
    LD (IX+5), A
    LD (IX+9), 18           ; hurt flash + invuln
    ; Update HUD Target Card
    LD A, (IX+0)
    LD (TGT_TYPE), A
    LD A, (IX+5)
    LD (TGT_HP), A
    LD A, (IX+6)
    LD (TGT_MAXHP), A
    LD A, 180
    LD (TGT_TIMER), A
    LD A, 1
    LD (HUD_DIRTY), A

    ; Spawn Yellow Spark sprite at enemy screen pos
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    LD A, L
    LD (SPARK_X), A
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    LD A, L
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A

    ; Knockback enemy 4px in player's facing direction
    LD L, (IX+1)
    LD H, (IX+2)
    LD E, (IX+3)
    LD D, (IX+4)
    LD A, (PL_DIR)
    OR A
    JR Z, .kb_r
    CP 1
    JR Z, .kb_l
    CP 2
    JR Z, .kb_d
    DEC DE
    DEC DE
    DEC DE
    DEC DE
    JR .kb_chk
.kb_r: INC HL
    INC HL
    INC HL
    INC HL
    JR .kb_chk
.kb_l: DEC HL
    DEC HL
    DEC HL
    DEC HL
    JR .kb_chk
.kb_d: INC DE
    INC DE
    INC DE
    INC DE
.kb_chk:
    CALL CHECK_ENEMY_WALKABLE
    RET NZ
    LD (IX+1), L
    LD (IX+2), H
    LD (IX+3), E
    LD (IX+4), D
    RET

.en_dead:
    LD (IX+0), 0
    XOR A
    LD (TGT_TIMER), A
    ; Grant EXP + Gold
    LD A, (PL_EXP)
    ADD A, (IX+11)
    LD (PL_EXP), A
    LD HL, (PL_GOLD)
    LD E, (IX+11)
    LD D, 0
    ADD HL, DE
    LD (PL_GOLD), HL
    LD A, 3
    CALL PLAY_SFX
    ; Check Level Up!
    LD A, (PL_EXP)
    LD B, A
    LD A, (PL_NEXT)
    CP B
    JR Z, .lv_up
    JR C, .lv_up
    LD HL, MSG_EN_DEFEAT
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.lv_up:
    LD A, (PL_EXP)
    LD B, A
    LD A, (PL_NEXT)
    LD C, A
    LD A, B
    SUB C
    LD (PL_EXP), A
    LD A, (PL_NEXT)
    ADD A, 25
    LD (PL_NEXT), A
    LD HL, PL_LV
    INC (HL)
    LD A, (PL_MAXHP)
    ADD A, 10
    LD (PL_MAXHP), A
    LD (PL_HP), A
    LD A, (PL_ATK)
    ADD A, 2
    LD (PL_ATK), A
    LD A, (PL_DEF)
    INC A
    LD (PL_DEF), A
    LD A, 5
    CALL PLAY_SFX
    LD HL, MSG_LEVEL_UP
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Simple 1-point center walkable check for enemy (tiles 0, 1, 2, 14)
CHECK_ENEMY_WALKABLE:
    PUSH HL
    PUSH DE
    PUSH BC
    INC HL
    INC HL
    INC HL
    INC HL
    INC DE
    INC DE
    INC DE
    INC DE
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 64
    JR NC, .ew_no
    LD C, A
    SRL D
    RR E
    SRL D
    RR E
    SRL D
    RR E
    LD A, E
    CP 32
    JR NC, .ew_no
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD B, 0
    ADD HL, BC
    LD BC, RAM_MAP
    ADD HL, BC
    LD A, (HL)
    OR A
    JR Z, .ew_ok
    CP 1
    JR Z, .ew_ok
    CP 2
    JR Z, .ew_ok
    CP 14
    JR Z, .ew_ok
.ew_no:
    POP BC
    POP DE
    POP HL
    OR 1
    RET
.ew_ok:
    POP BC
    POP DE
    POP HL
    XOR A
    RET

; ============================================================================
; UPDATE_SAT: Writes Hero, Spark, and visible Enemies to VRAM SAT ($1B00)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; --- Sprite 0: Hero ---
    LD HL, (PL_Y)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    LD A, L
    DEC A                   ; TMS9918A Y is -1
    OUT (VDP_DATA), A
    LD HL, (PL_X)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    LD A, L
    OUT (VDP_DATA), A
    ; Pattern: DEF stance=2, else walk toggle 0/1
    LD A, (V_KEY_Z)
    OR A
    JR Z, .h_walk
    LD A, 2
    JR .h_pat
.h_walk:
    LD A, (PL_WALK_ANI)
    RRCA
    RRCA
    AND 1
.h_pat:
    OUT (VDP_DATA), A
    ; Color: flash white if invuln, else Light Green (#3)
    LD A, (PL_INV)
    AND 2
    LD A, 3
    JR Z, .h_col
    LD A, 15
.h_col:
    OUT (VDP_DATA), A

    ; --- Sprite 1: Hit Spark ---
    LD A, (SPARK_TMR)
    OR A
    JR Z, .no_spark
    LD A, (SPARK_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (SPARK_X)
    OUT (VDP_DATA), A
    LD A, 10                ; SPR_SPARK
    OUT (VDP_DATA), A
    LD A, 11                ; Light Yellow
    OUT (VDP_DATA), A
    JR .en_sats
.no_spark:
    LD A, 200               ; Offscreen (below playfield? Hide at Y=209!)
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.en_sats:
    ; --- Sprites 2..7: Up to 6 Enemies ---
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.sat_loop:
    LD A, (IX+0)
    OR A
    JR Z, .sat_hide
    ; Check screen X = EN_X - CAM_X in 0..248
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    JR C, .sat_hide
    LD A, H
    OR A
    JR NZ, .sat_hide
    LD A, L
    CP 249
    JR NC, .sat_hide
    LD C, A                 ; C = screen X

    ; Check screen Y = EN_Y - CAM_Y in 0..120
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (CAM_Y)
    OR A
    SBC HL, DE
    JR C, .sat_hide
    LD A, H
    OR A
    JR NZ, .sat_hide
    LD A, L
    CP 121
    JR NC, .sat_hide

    ; Emit visible enemy sprite!
    DEC A
    OUT (VDP_DATA), A       ; Y
    LD A, C
    OUT (VDP_DATA), A       ; X
    ; Pattern by type
    LD A, (IX+0)
    CP 1
    JR Z, .pt_skel
    CP 2
    JR Z, .pt_slime
    CP 3
    JR Z, .pt_bat
    LD A, 9                 ; Skull Knight
    LD E, 11
    JR .pt_out
.pt_skel:
    LD A, (V_FRAME)
    RRCA
    RRCA
    RRCA
    AND 1
    ADD A, 3                ; 3 or 4
    LD E, 15                ; White
    JR .pt_out
.pt_slime:
    LD A, 5
    LD E, 7                 ; Cyan
    JR .pt_out
.pt_bat:
    LD A, (V_FRAME)
    RRCA
    RRCA
    AND 1
    ADD A, 7                ; 7 or 8
    LD E, 13                ; Magenta
.pt_out:
    OUT (VDP_DATA), A
    ; Flash Red (#9) if hurt!
    LD A, (IX+9)
    OR A
    LD A, E
    JR Z, .col_out
    LD A, 9
.col_out:
    OUT (VDP_DATA), A
    JR .sat_next

.sat_hide:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
.sat_next:
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .sat_loop

    ; End of SAT sentinel ($D0)
    LD A, $D0
    OUT (VDP_DATA), A
    RET

UPDATE_TIMERS:
    LD A, (PL_INV)
    OR A
    JR Z, .t1
    DEC A
    LD (PL_INV), A
.t1:
    LD A, (SPARK_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (SPARK_TMR), A
.t2:
    LD A, (TGT_TIMER)
    OR A
    RET Z
    DEC A
    LD (TGT_TIMER), A
    RET NZ
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; BANK 2 (256x64px) PROPORTIONAL SLIM FONT HUD & TYPEWRITER ENGINE
; ============================================================================
HUD_INIT_STATIC:
    ; Clear RAM_HUD_PGT (2048B)
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR

    ; Set Bank 2 PCT ($3000..$37FF) with clean block colors!
    DI
    ; Default Gray #14 on Black #1 ($E1)
    LD A, $E1
    LD HL, VRAM_PCT2
    LD BC, 2048
    CALL VDP_FILLVM

    ; Row 0 of Bank 2 (Header, y=0..7): Cols 1..15 White ($F1), Cols 25..30 Green/Red set dynamically
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 15*8
    CALL VDP_FILLVM

    ; Row 1 of Bank 2 (y=8..15): Col 1 Heart Red ($81), Cols 2..7 White ($F1), Cols 8..15 Red HP bar ($81)
    LD A, $81
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 256 + 16
    LD BC, 6*8
    CALL VDP_FILLVM
    LD A, $81
    LD HL, VRAM_PCT2 + 256 + 64
    LD BC, 8*8
    CALL VDP_FILLVM
    ; Right side Row 1 (Cols 18..30): Cyan ($71) for weapon / Red ($91) for enemy
    LD A, $71
    LD HL, VRAM_PCT2 + 256 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM

    ; Row 2 of Bank 2 (y=16..23): Left Yellow ($B1) for LV/EXP + bar
    LD A, $B1
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    ; Right side Row 2: Cyan ($71) for shield / Red ($91) for enemy HP bar
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM

    ; Row 3 of Bank 2 (y=24..31): Left Gray ($E1), Col 18 Key Yellow ($B1), Col 19..22 White ($F1), Col 24 Pot Green ($31), Col 25..29 White ($F1)
    LD A, $B1
    LD HL, VRAM_PCT2 + 768 + 18*8
    LD BC, 8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 768 + 19*8
    LD BC, 5*8
    CALL VDP_FILLVM
    LD A, $31
    LD HL, VRAM_PCT2 + 768 + 24*8
    LD BC, 8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 768 + 25*8
    LD BC, 6*8
    CALL VDP_FILLVM

    ; Row 6 of Bank 2 (y=48..55): Newest Typewriter Log line = Bright White ($F1)!
    LD A, $F1
    LD HL, VRAM_PCT2 + 6*256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM

    ; Draw static outer horizontal lines at y=0, y=33 (divider), y=56 (guide divider), y=63 (bottom)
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

    ; Draw static key guide at y=57 (Row 7 of Bank 2)
    LD HL, STR_KEY_GUIDE
    LD B, 8
    LD C, 57
    CALL HUD_DRAW_STR

    ; Upload full initial RAM_HUD_PGT to VRAM_PGT2
    LD HL, RAM_HUD_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

; Draw horizontal line across all 32 tiles at Bank2 local Y = C (0..63), byte pattern A
HUD_DRAW_HLINE:
    PUSH AF
    LD A, C
    AND $38                 ; (y>>3)*8 -> multiply by 32 = (y>>3)*256
    RRCA
    RRCA
    RRCA                    ; tile_row (0..7)
    LD H, A
    LD A, C
    AND 7
    LD L, A                 ; HL = tile_row*256 + ly
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD B, 32
.hl_lp:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    DJNZ .hl_lp
    RET

; Clear pixel rows y_start=C for count=B rows inside RAM_HUD_PGT & VRAM_PGT2 (cols 1..30)
HUD_CLEAR_STRIP:
    ; C = start y (0..63), B = num scanlines
.cs_row:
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
.cs_col:
    LD (HL), 0
    LD DE, 8
    ADD HL, DE
    DJNZ .cs_col
    POP BC
    INC C
    DJNZ .cs_row
    RET

; Upload rows [tile_row_start = A, num_tile_rows = B] from RAM_HUD_PGT to VRAM_PGT2
HUD_UPLOAD_ROWS:
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    LD C, 0                 ; BC = B * 256
    DI
    CALL VDP_LDIRVM
    EI
    RET

; Draw Header Bar (Row 0 of Bank 2: Area Name + Edition Tag + Stance Badge)
HUD_DRAW_HEADER:
    LD C, 1
    LD B, 7
    CALL HUD_CLEAR_STRIP

    LD A, (V_WORLD)
    OR A
    LD HL, STR_AREA_OW
    JR Z, .ha_ok
    LD HL, STR_AREA_CR
.ha_ok:
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR

    LD HL, STR_ED_TAG
    LD B, 136
    LD C, 1
    CALL HUD_DRAW_STR

    ; Stance badge at X=208 (col 26..30)
    LD A, (PL_REGEN)
    OR A
    JR NZ, .st_reg
    LD A, (V_KEY_Z)
    OR A
    JR NZ, .st_def
    LD HL, STR_ST_ATK
    LD E, $91               ; Light Red
    JR .st_draw
.st_def:
    LD HL, STR_ST_DEF
    LD E, $71               ; Cyan
    JR .st_draw
.st_reg:
    LD HL, STR_ST_REG
    LD E, $31               ; Light Green
.st_draw:
    PUSH HL
    DI
    LD A, E
    LD HL, VRAM_PCT2 + 25*8
    LD BC, 6*8
    CALL VDP_FILLVM
    EI
    POP HL
    LD B, 208
    LD C, 1
    CALL HUD_DRAW_STR

    LD A, 0
    LD B, 1
    CALL HUD_UPLOAD_ROWS
    RET

; Draw Status Block (Rows 1..3 of Bank 2: HP, LV/EXP, ATK/DEF/GOLD, Equip or Enemy Card, Keys/Pots)
HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP

    ; Icons: Heart at col 1, y=9
    LD HL, DATA_SPRITES + 12*8
    LD B, 1
    LD C, 9
    CALL HUD_DRAW_ICON

    ; "HP XX/XX" at x=16, y=10
    LD HL, STR_HP
    LD B, 16
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 28
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    LD B, 38
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_MAXHP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 43
    LD C, 10
    CALL HUD_DRAW_STR

    ; Smooth 1px HP Bar at col 8..15 (64px wide!), y=10
    LD A, (PL_HP)
    LD B, A
    LD A, (PL_MAXHP)
    LD C, A
    LD D, 8                 ; start col
    LD E, 10                ; y
    CALL HUD_DRAW_BAR64

    ; Row 2: "LV XX  EXP XXX/XXX" at x=8, y=18
    LD HL, STR_LV
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_LV)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 20
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_EXP
    LD B, 36
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_EXP)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 56
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    LD B, 72
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_NEXT)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 77
    LD C, 18
    CALL HUD_DRAW_STR

    ; Row 3: "ATK XX  DEF XX  G:XXXX" at x=8, y=25
    LD HL, STR_ATK
    LD B, 8
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_ATK)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 26
    LD C, 25
    CALL HUD_DRAW_STR
    LD HL, STR_DEF
    LD B, 44
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_DEF)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 62
    LD C, 25
    CALL HUD_DRAW_STR
    LD HL, STR_GOLD
    LD B, 80
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_GOLD)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 92
    LD C, 25
    CALL HUD_DRAW_STR

    ; Right Column: Active Enemy Card OR Equipment!
    LD A, (TGT_TIMER)
    OR A
    JR NZ, .draw_enemy_card

    ; Equipment colors (Cyan $71)
    DI
    LD A, $71
    LD HL, VRAM_PCT2 + 256 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    EI

    LD HL, DATA_SPRITES + 14*8  ; Sword icon
    LD B, 18
    LD C, 9
    CALL HUD_DRAW_ICON
    LD A, (PL_SWORD)
    OR A
    LD HL, STR_SWD_1
    JR Z, .sw_ok
    LD HL, STR_SWD_2
.sw_ok:
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, DATA_SPRITES + 16*8  ; Shield icon
    LD B, 18
    LD C, 17
    CALL HUD_DRAW_ICON
    LD HL, STR_SHLD_1
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR
    JR .draw_items

.draw_enemy_card:
    ; Enemy Card colors (Light Red $91)
    DI
    LD A, $91
    LD HL, VRAM_PCT2 + 256 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    LD A, $91
    LD HL, VRAM_PCT2 + 512 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    EI

    LD HL, DATA_SPRITES + 9*8   ; Skull icon
    LD B, 18
    LD C, 9
    CALL HUD_DRAW_ICON
    LD A, (TGT_TYPE)
    CP 1
    LD HL, STR_EN_SKEL
    JR Z, .en_nm
    CP 2
    LD HL, STR_EN_SLIME
    JR Z, .en_nm
    CP 3
    LD HL, STR_EN_BAT
    JR Z, .en_nm
    LD HL, STR_EN_KNIGHT
.en_nm:
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    ; Enemy HP bar at col 22..29 (64px!), y=18
    LD A, (TGT_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 144
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (TGT_HP)
    LD B, A
    LD A, (TGT_MAXHP)
    LD C, A
    LD D, 22
    LD E, 18
    CALL HUD_DRAW_BAR64

.draw_items:
    ; Key & Potion icons + counts (Row 3 Right)
    LD HL, DATA_SPRITES + 13*8
    LD B, 18
    LD C, 24
    CALL HUD_DRAW_ICON
    LD HL, STR_KEY_X
    LD B, 152
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_KEYS)
    ADD A, '0'
    LD B, 174
    LD C, 25
    CALL PLOT_SLIM_CHAR

    LD HL, DATA_SPRITES + 15*8
    LD B, 24
    LD C, 24
    CALL HUD_DRAW_ICON
    LD HL, STR_POT_X
    LD B, 200
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_POTS)
    ADD A, '0'
    LD B, 222
    LD C, 25
    CALL PLOT_SLIM_CHAR

    ; Upload Bank 2 Rows 1..3 (3 x 256 = 768 bytes)
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

; Draw 8x8 icon from HL into RAM_HUD_PGT at tile col B, local Y = C
HUD_DRAW_ICON:
    LD D, 8
.ic_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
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
    ; + col*8
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, L
    LD L, A
    JR NC, .ic_nc
    INC H
.ic_nc:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD (HL), A
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .ic_lp
    RET

; Draw 64px (8-cell) 5px-tall pixel-accurate bar: B=val, C=max, D=start_col, E=y_px
HUD_DRAW_BAR64:
    ; Compute filled pixels (0..62): approx (B * 62) / C via repeated add/div
    LD A, C
    OR A
    RET Z
    PUSH DE
    ; Multiply B * 62 in HL
    LD L, B
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L                 ; DE = B*2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    OR A
    SBC HL, DE              ; HL = B*62
    ; Divide HL by C -> A = fill_px (0..62)
    LD E, C
    LD D, 0
    XOR A
.div_lp:
    OR A
    SBC HL, DE
    JR C, .div_dn
    INC A
    JR .div_lp
.div_dn:
    CP 63
    JR C, .f_ok
    LD A, 62
.f_ok:
    LD (TMP_0), A           ; TMP_0 = fill_px
    POP DE                  ; D = start_col, E = y_px

    ; Draw 5 scanlines (dy = 0..4) across 8 cells
    LD B, 5
.bar_y:
    PUSH BC
    PUSH DE
    LD A, 5
    SUB B                   ; dy = 0..4
    LD (TMP_1), A

    ; Compute RAM_HUD_PGT addr for (col=D, y=E)
    LD A, E
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, E
    AND 7
    LD L, A
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, L
    LD L, A
    JR NC, .b_nc
    INC H
.b_nc:
    LD BC, RAM_HUD_PGT
    ADD HL, BC              ; HL = cell ptr

    LD C, 0                 ; cell_idx = 0..7
.bar_x:
    LD A, (TMP_1)
    OR A
    JR Z, .b_full_edge
    CP 4
    JR Z, .b_full_edge
    ; Interior row: compute fill bits for this cell (pixels c*8..c*8+7)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A                ; start_px = c*8
    LD B, A
    LD A, (TMP_0)
    INC A                   ; +1 for left border
    SUB B
    JR C, .b_empty
    JR Z, .b_empty
    CP 8
    JR NC, .b_solid
    ; Partial cell: A = 1..7 filled pixels from MSB
    PUSH HL
    LD HL, BAR_MASK_TAB
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    POP HL
    JR .b_borders
.b_empty:
    XOR A
    JR .b_borders
.b_solid:
    LD A, $FF
.b_borders:
    ; Enforce left border on cell 0, right border on cell 7
    LD B, A
    LD A, C
    OR A
    JR NZ, .nb_l
    SET 7, B
.nb_l:
    CP 7
    JR NZ, .nb_r
    SET 0, B
.nb_r:
    LD A, B
    JR .b_store
.b_full_edge:
    LD A, $FF
.b_store:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    INC C
    LD A, C
    CP 8
    JR C, .bar_x

    POP DE
    INC E
    POP BC
    DJNZ .bar_y
    RET

BAR_MASK_TAB:
    DB $00, $80, $C0, $E0, $F0, $F8, $FC, $FE

; ============================================================================
; PROPORTIONAL SLIM FONT PLOTTER (RAM_HUD_PGT + optional live VRAM write)
; ============================================================================
; Draw null-terminated string at HL starting at pixel (B=x, C=y) into RAM_HUD_PGT
HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL PLOT_SLIM_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

; Plot 1 proportional char A at (B=x, C=y) into RAM_HUD_PGT; returns B = next x!
; Preserves C.
PLOT_SLIM_CHAR:
    SUB 32
    JR NC, .sc_ok
    XOR A
.sc_ok:
    CP 64
    JR C, .sc_ok2
    XOR A
.sc_ok2:
    ; Glyph ptr = DATA_FONT_SLIM + A*8
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)              ; width (2..5)
    LD (TMP_2), A
    INC HL                  ; HL -> 6 glyph rows

    LD A, B
    CP 248
    JR NC, .sc_done         ; Clip right edge

    PUSH BC                 ; save B=x, C=y
    LD A, B
    AND 7
    LD (TMP_3), A           ; lx = x & 7

    LD D, 6                 ; 6 rows
.sc_row:
    PUSH DE
    PUSH HL
    LD A, (HL)              ; glyph row byte (left-aligned in bits 7..3)
    ; Shift right by lx into (H=left_byte, L=right_byte)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .sh_done
    LD E, A
.sh_lp:
    SRL H
    RR L
    DEC E
    JR NZ, .sh_lp
.sh_done:
    PUSH HL                 ; save shifted (H=left, L=right)

    ; Compute RAM_HUD_PGT address for (col=B>>3, y=C)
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
    AND $F8                 ; col*8
    ADD A, L
    LD L, A
    JR NC, .p_nc
    INC H
.p_nc:
    LD DE, RAM_HUD_PGT
    ADD HL, DE              ; HL = left cell ptr
    POP DE                  ; D = left_byte, E = right_byte

    LD A, (HL)
    OR D
    LD (HL), A

    LD A, E
    OR A
    JR Z, .no_right
    LD A, B
    CP 248
    JR NC, .no_right
    LD DE, 8
    ADD HL, DE
    LD A, (HL)
    OR E                    ; wait: E was overwritten by LD DE,8! Let's fix cleanly!
    NOP
.no_right:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .sc_row
    POP BC

.sc_done:
    LD A, (TMP_2)
    INC A                   ; +1px kerning
    ADD A, B
    LD B, A
    RET

; ============================================================================
; TYPEWRITER 3-LINE MESSAGE LOG (Lines at y=35, 42, 49 in Bank 2)
; ============================================================================
; Push message instantly (used at boot)
LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    CALL LOG_REDRAW_ALL
    RET

; Push new message HL with live typewriter animation on Line 3!
LOG_PUSH:
    CALL LOG_SHIFT_IN
    ; Redraw Lines 0 & 1 immediately, clear Line 2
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
    ; Upload Bank 2 Rows 4..6 (3 rows)
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS

    ; Start Typewriter on Line 2 (y=49)!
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
.ls_cp:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .ls_cp
    XOR A
    LD (DE), A
    RET

LOG_REDRAW_ALL:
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

; Called every frame: types 1 char every 2 frames + PSG micro-tick!
LOG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ                  ; Type every 2 frames (30 chars/sec)

    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_2
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .tw_end

    ; Plot char A at (TW_X, y=49)
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)

    ; Upload Row 6 of Bank 2 (256B -> fast!)
    LD A, 6
    LD B, 1
    CALL HUD_UPLOAD_ROWS

    ; Subtle PSG typewriter tick on non-space chars
    POP AF
    CP ' '
    RET Z
    LD A, (SFX_TMR)
    OR A
    RET NZ                  ; Don't interrupt combat SFX
    LD A, 6
    CALL PLAY_SFX
    RET

.tw_end:
    XOR A
    LD (TW_ACTIVE), A
    RET

; ============================================================================
; DECIMAL FORMATTERS (2-digit and 3-digit into NUM_STR)
; ============================================================================
FMT_DEC2:
    LD B, '0'
.d2_10:
    CP 10
    JR C, .d2_1
    SUB 10
    INC B
    JR .d2_10
.d2_1:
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
.d3_100:
    CP 100
    JR C, .d3_10s
    SUB 100
    INC B
    JR .d3_100
.d3_10s:
    LD C, '0'
.d3_10:
    CP 10
    JR C, .d3_1
    SUB 10
    INC C
    JR .d3_10
.d3_1:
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

; ============================================================================
; PSG AY-3-8910 SOUND ENGINE (BGM + Combat/Item/Typewriter SFX)
; ============================================================================
PSG_OUT:
    ; A = reg, E = value
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8               ; Enable Tone A, B, C; Noise off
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
    ; A = 1:SideBump, 2:HeadOn, 3:Defeat, 4:Chest/Key, 5:Heal/LvUp, 6:TypewriterTick
    LD (SFX_TYPE), A
    CP 6
    JR Z, .sfx_tw
    LD A, 12
    LD (SFX_TMR), A
    RET
.sfx_tw:
    LD A, 2
    LD (SFX_TMR), A
    RET

PSG_UPDATE:
    ; --- Channel A: Quiet atmospheric dark-fantasy bass pulse ---
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0F
    JR NZ, .bgm_decay
    LD A, (BGM_IDX)
    INC A
    AND $07
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD A, (HL)
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 3
    CALL PSG_OUT
    LD A, 8
    LD E, 6                 ; Subtle low volume
    CALL PSG_OUT
    JR .sfx_upd
.bgm_decay:
    CP 10
    JR NZ, .sfx_upd
    LD A, 8
    LD E, 0
    CALL PSG_OUT

.sfx_upd:
    ; --- Channel C: Sound Effects ---
    LD A, (SFX_TMR)
    OR A
    JP Z, .sfx_off
    DEC A
    LD (SFX_TMR), A
    LD B, A                 ; B = remaining frames

    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s_tw
    CP 1
    JR Z, .s_bump
    CP 2
    JR Z, .s_hurt
    CP 3
    JR Z, .s_dead
    CP 4
    JR Z, .s_item
    ; 5 = Heal/LvUp arpeggio
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD A, B
    RRCA
    RRCA
    AND 3
    LD E, A
    LD A, 5
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s_tw:
    LD A, 4
    LD E, $30
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 5                 ; Crisp soft click
    CALL PSG_OUT
    RET
.s_bump:
    LD A, 4
    LD E, $60
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s_hurt:
    LD A, 4
    LD E, $E0
    CALL PSG_OUT
    LD A, 5
    LD E, 4
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s_dead:
    LD A, 4
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s_item:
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
.sfx_off:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

BGM_NOTES:
    DB $D5, $B2, $A0, $B2, $D5, $7E, $8E, $B2

; ============================================================================
; STRINGS & INITIAL ENEMY TABLES
; ============================================================================
STR_AREA_OW:    DB "ASHEN GRAVEYARD", 0
STR_AREA_CR:    DB "B1F HOLLOW CRYPT", 0
STR_ED_TAG:     DB "{ed_tag}", 0
STR_ST_ATK:     DB "[ATK]", 0
STR_ST_DEF:     DB "[DEF]", 0
STR_ST_REG:     DB "[REGEN]", 0
STR_HP:         DB "HP", 0
STR_SLASH:      DB "/", 0
STR_LV:         DB "LV", 0
STR_EXP:        DB "EXP", 0
STR_ATK:        DB "ATK", 0
STR_DEF:        DB "DEF", 0
STR_GOLD:       DB "G:", 0
STR_SWD_1:      DB "IRON BLADE +4", 0
STR_SWD_2:      DB "SILVER BLADE +8", 0
STR_SHLD_1:     DB "OAK SHIELD +2", 0
STR_KEY_X:      DB "KEY X", 0
STR_POT_X:      DB "POT X", 0
STR_EN_SKEL:    DB "SKELETON", 0
STR_EN_SLIME:   DB "OOZE SLIME", 0
STR_EN_BAT:     DB "CRYPT BAT", 0
STR_EN_KNIGHT:  DB "SKEL KNIGHT", 0
STR_KEY_GUIDE:  DB "[ARROWS]MOVE  [Z]DEF STANCE  [X]POTION  [STAND]REGEN", 0

MSG_BOOT_1:     DB "> ASHEN CRYPT ({ed_tag}) INITIALIZED.", 0
MSG_BOOT_2:     DB "> HALF-CHAR SIDE BUMP DEALS DMG WITH 0 HIT!", 0
MSG_BOOT_3:     DB "> FIND THE IRON KEY SOUTH TO UNLOCK THE CRYPT.", 0
MSG_SIDE_BUMP:  DB "> SIDE BUMP! CLEAN HIT! (0 DMG TAKEN!)", 0
MSG_HEAD_ON:    DB "> HEAD-ON CLASH! HOLD [Z] TO GUARD!", 0
MSG_EN_DEFEAT:  DB "> ENEMY DEFEATED! GAINED EXP & GOLD.", 0
MSG_LEVEL_UP:   DB "> LEVEL UP! MAX HP+10, ATK+2, FULL HEAL!", 0
MSG_CHEST_SWD:  DB "> OPENED CHEST! FOUND SILVER BLADE (+4 ATK)!", 0
MSG_CHEST_POT:  DB "> OPENED CHEST! FOUND HEALING POTION!", 0
MSG_KEY_GET:    DB "> PICKED UP AN IRON KEY! TRY THE NE GATE.", 0
MSG_DOOR_OPEN:  DB "> UNLOCKED GOLDEN GATE WITH IRON KEY!", 0
MSG_DOOR_LOCK:  DB "> GATE IS LOCKED. FIND AN IRON KEY FIRST.", 0
MSG_SHRINE:     DB "> SANCTUARY BLESSING! HP FULLY RESTORED.", 0
MSG_POTION:     DB "> DRANK POTION! RECOVERED +20 HP.", 0
MSG_REGEN:      DB "> STANDING STILL... NATURAL HP REGEN ACTIVE.", 0
MSG_WARP_CR:    DB "> DESCENDED INTO B1F HOLLOW CRYPT...", 0
MSG_WARP_OW:    DB "> RETURNED TO ASHEN GRAVEYARD.", 0
MSG_KO_RESPAWN: DB "> FALLEN! REVIVED AT THE CHAPEL SHRINE.", 0

; Enemy Init Tables: 6 x 12 bytes (type, x_lo, x_hi, y_lo, y_hi, hp, maxhp, dir, ai, hurt, atk, exp)
ENEMY_INIT_OW:
    DB 1, 180, 0,  64, 0, 18, 18, 1, 0, 0, 5, 12   ; NW Skel
    DB 3,  80, 0,  96, 0, 14, 14, 0, 5, 0, 4, 10   ; NW Bat
    DB 1, 120, 1,  72, 0, 22, 22, 1, 2, 0, 6, 15   ; NE Skel (x=376)
    DB 2,  90, 0, 190, 0, 16, 16, 2, 7, 0, 5, 12   ; SW Slime
    DB 3, 180, 0, 210, 0, 14, 14, 3, 3, 0, 5, 12   ; SW Bat
    DB 4, 150, 1, 200, 0, 32, 32, 0, 1, 0, 8, 25   ; SE Skel Knight (x=406)

ENEMY_INIT_CR:
    DB 2, 160, 0,  48, 0, 22, 22, 1, 0, 0, 6, 16   ; NW Slime
    DB 3, 190, 0,  92, 0, 18, 18, 2, 4, 0, 6, 15   ; NW Bat
    DB 4, 120, 1,  64, 0, 35, 35, 1, 2, 0, 8, 25   ; NE Skel Knight
    DB 1,  96, 0, 192, 0, 24, 24, 0, 6, 0, 7, 18   ; SW Skel
    DB 3, 160, 0, 210, 0, 20, 20, 3, 3, 0, 7, 18   ; SW Bat
    DB 4, 180, 1, 196, 0, 48, 48, 1, 0, 0, 10, 40  ; SE Crypt Guardian

; ============================================================================
; BINARY ASSETS (Page-Aligned LUTs for O(1) 2px Smooth Scroll!)
; ============================================================================
    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"     ; 512 bytes
DATA_SPRITES:
    INCBIN "build/assets/sprites.bin"       ; 136 bytes

    ORG $6400
DATA_OW_HLUT:
    INCBIN "build/assets/ow_hlut.bin"       ; 768 bytes ($6400..$66FF)
DATA_OW_VLUT:
    INCBIN "build/assets/ow_vlut.bin"       ; 768 bytes ($6700..$69FF)
DATA_CR_HLUT:
    INCBIN "build/assets/cr_hlut.bin"       ; 768 bytes ($6A00..$6CFF)
DATA_CR_VLUT:
    INCBIN "build/assets/cr_vlut.bin"       ; 768 bytes ($6D00..$6FFF)

    ORG $7000
DATA_MAP_OW:
    INCBIN "build/assets/map_overworld.bin" ; 2048 bytes ($7000..$77FF)
DATA_MAP_CR:
    INCBIN "build/assets/map_crypt.bin"     ; 2048 bytes ($7800..$7FFF)

    ORG $8000
DATA_OW_PGT:
    INCBIN "build/assets/ow_pgt.bin"        ; 2048 bytes ($8000..$87FF)
DATA_OW_PCT:
    INCBIN "build/assets/ow_pct.bin"        ; 2048 bytes ($8800..$8FFF)
DATA_CR_PGT:
    INCBIN "build/assets/cr_pgt.bin"        ; 2048 bytes ($9000..$97FF)
DATA_CR_PCT:
    INCBIN "build/assets/cr_pct.bin"        ; 2048 bytes ($9800..$9FFF)
"""

def build_all():
    os.makedirs(os.path.join(BASE_DIR, "build"), exist_ok=True)
    for mode, fname in [(0, "pj06_edA_slide.rom"), (1, "pj06_edC_smooth2px.rom")]:
        src = make_z80_source(mode)
        # Fix the tiny right-byte OR in PLOT_SLIM_CHAR cleanly before assembling!
        old_snip = """    LD DE, 8
    ADD HL, DE
    LD A, (HL)
    OR E                    ; wait: E was overwritten by LD DE,8! Let's fix cleanly!
    NOP"""
        new_snip = """    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A"""
        assert old_snip in src
        src = src.replace(old_snip, new_snip)

        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f:
            f.write(src)

        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f:
            f.write(rom)
        code_end = syms["BGM_NOTES"] + 8
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B, code $4000..${code_end:04X})")

if __name__ == "__main__":
    build_all()
