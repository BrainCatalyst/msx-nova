#!/usr/bin/env python3
"""
PJ06 Side-Scroller MSX1 32KB Flat ROM Builder
Builds 3 comparable MSX1 SCREEN 2 Side-Scrolling Action ROMs sharing the exact same
Bank 2 Proportional Slim Font HUD + Typewriter Message Log + PSG Sound engine:
  1) build/pj06_wagyan_2px.rom — Wagyan Land style, 2px (4-phase) smooth H-scroll
  2) build/pj06_wagyan_1px.rom — Wagyan Land style, 1px (8-phase) TRUE 1px smooth H-scroll!
  3) build/pj06_smb_2px.rom    — Super Mario Bros style, 2px (4-phase) smooth H-scroll
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_side_z80(mode):
    """
    mode 0: WAGYAN 2PX (4-phase H-scroll)
    mode 1: WAGYAN 1PX (8-phase H-scroll, true 1px!)
    mode 2: SMB 2PX    (4-phase H-scroll)
    """
    is_smb = 1 if mode == 2 else 0
    is_1px = 1 if mode == 1 else 0
    if mode == 0:
        area = "WAGYAN LAND 1-1"
        ed_tag = "2PX 4-PH"
        pgt_file = "build/side_assets/wag2_pgt.bin"
        pct_file = "build/side_assets/wag2_pct.bin"
        lut_file = "build/side_assets/wag2_hlut.bin"
        map_file = "build/side_assets/map_wagyan.bin"
        key_guide = "[L/R]MOVE  [Z/UP]JUMP  [X]SONIC WAVE  [STAND]AIM"
        b1 = "> WAGYAN 2PX (4-PHASE) SIDE-SCROLLER READY."
        b2 = "> PRESS [X] TO STUN ENEMIES & USE AS PLATFORMS!"
        b3 = "> REACH THE CYAN FLAGPOLE AT THE FAR EAST!"
    elif mode == 1:
        area = "WAGYAN LAND 1-1"
        ed_tag = "1PX 8-PH"
        pgt_file = "build/side_assets/wag1_pgt.bin"
        pct_file = "build/side_assets/wag1_pct.bin"
        lut_file = "build/side_assets/wag1_hlut.bin"
        map_file = "build/side_assets/map_wagyan.bin"
        key_guide = "[L/R]MOVE  [Z/UP]JUMP  [X]SONIC WAVE  [1PX MODE]"
        b1 = "> WAGYAN 1PX (8-PHASE) TRUE 1-PIXEL SCROLL!"
        b2 = "> PRESS [X] TO STUN ENEMIES & JUMP ON THEM!"
        b3 = "> COMPARE 1PX VS 2PX SMOOTHNESS ON MSX1!"
    else:
        area = "SUPER NOVA 1-1"
        ed_tag = "SMB 2PX"
        pgt_file = "build/side_assets/smb2_pgt.bin"
        pct_file = "build/side_assets/smb2_pct.bin"
        lut_file = "build/side_assets/smb2_hlut.bin"
        map_file = "build/side_assets/map_smb.bin"
        key_guide = "[L/R]MOVE  [Z/UP]JUMP  [X]RUN DASH  [HEADBUTT ?]"
        b1 = "> SUPER NOVA 1-1 (SMB 2PX) SIDE-SCROLLER READY."
        b2 = "> STOMP ENEMIES FROM ABOVE & HEADBUTT ? BLOCKS!"
        b3 = "> HOLD [X] TO SPRINT! REACH THE FLAGPOLE!"

    return f"""; ============================================================================
; PJ06 SIDE-SCROLLER: {area} ({ed_tag})
; MSX1 32KB Flat ROM ($4000-$BFFF), C-BIOS & Real MSX1 Compatible
; ============================================================================

IS_SMB      EQU {is_smb}
IS_1PX      EQU {is_1px}

; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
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
RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 bitmap mirror
RAM_MAP     EQU $C800       ; 2048B mutable 128x16 stage map
RAM_PNT_BUF EQU $D000       ; 512B 32x16 PNT buffer
RAM_PAIR_MAP EQU $D400      ; 2048B pre-packed (tile_L<<4)|tile_R for 3x faster 60fps 1px scroll!

; --- Variables ($D200-$D3FF) ---
VAR_BASE    EQU $D200
V_FRAME     EQU $D200
V_KEY_L     EQU $D201
V_KEY_R     EQU $D202
V_KEY_JMP   EQU $D203
V_KEY_JMP_O EQU $D204
V_KEY_ACT   EQU $D205       ; [X]: Sonic Wave (Wagyan) or Dash (SMB)
V_KEY_ACT_O EQU $D206

; Player (16-bit world X: 0..1016, 8-bit Y: 0..127, 8-bit frac Y)
PL_X        EQU $D210       ; 2B
PL_Y        EQU $D212       ; 1B (pixel Y)
PL_Y_FRAC   EQU $D213       ; 1B (0..3 quarter-pixels)
PL_VY       EQU $D214       ; signed 8-bit (quarter-pixels/frame)
PL_GROUND   EQU $D215       ; 1 if on ground/platform/stunned enemy
PL_FACING   EQU $D216       ; 0=Right, 1=Left
PL_WALK     EQU $D217
PL_LIFE     EQU $D218
PL_COINS    EQU $D219
PL_WAG_PWR  EQU $D21A       ; Wagyanizers (0..4) / SMB Power
PL_SCORE    EQU $D21B       ; 2B (in units of 10 pts -> 0..9990)
PL_TIME     EQU $D21D       ; 1B (0..200)
PL_TIME_SUB EQU $D21E
PL_INV      EQU $D21F       ; invuln frames
PL_CLEAR    EQU $D220       ; 1 = stage cleared!

; Camera (16-bit world X: 0..768)
CAM_X       EQU $D224       ; 2B
CAM_DIRTY   EQU $D226
HUD_DIRTY   EQU $D227

; Wagyan Sonic Wave Projectile
WAVE_ACT    EQU $D228       ; 0=off, >0=frames left
WAVE_X      EQU $D229       ; 2B world X
WAVE_Y      EQU $D22B       ; 1B Y
WAVE_DIR    EQU $D22C       ; 0=R, 1=L

; FX Spark
SPARK_TMR   EQU $D22E
SPARK_X     EQU $D22F       ; screen X
SPARK_Y     EQU $D230       ; screen Y

; PSG
SFX_TMR     EQU $D232
SFX_TYPE    EQU $D233
BGM_TMR     EQU $D234
BGM_IDX     EQU $D235

; Typewriter Log
TW_ACTIVE   EQU $D238
TW_IDX      EQU $D239
TW_X        EQU $D23A
TW_TMR      EQU $D23B
LOG_BUF_0   EQU $D240       ; 52B
LOG_BUF_1   EQU $D274       ; 52B
LOG_BUF_2   EQU $D2A8       ; 52B

; Enemies: 6 slots x 10 bytes = 60 bytes ($D300..$D33B)
; +0: state (0=dead, 1=active, 2=stunned platform!)
; +1: type (0=Walker, 1=Flyer, 2=Skel)
; +2..3: X (2B world)
; +4: Y (1B)
; +5: dir (0=R, 1=L)
; +6: stun_tmr
; +7: ai_tmr
; +8: min_tx (patrol bound / 8)
; +9: max_tx (patrol bound / 8)
ENEMY_TAB   EQU $D300
NUM_ENEMIES EQU 6

TMP_0       EQU $D340
TMP_1       EQU $D341
TMP_2       EQU $D342
TMP_3       EQU $D343
TMP_LUT_HI  EQU $D344
NUM_STR     EQU $D350

; ============================================================================
; ROM HEADER ($4000)
; ============================================================================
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

    ; Load 8x8 Sprites ($3800)
    LD HL, DATA_SPRITES
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load Bank 0+1 PGT & PCT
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

    ; Map Bank 2 PNT ($1A00..$1AFF) 1:1 to 0..255
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2_pnt:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2_pnt

    CALL PSG_INIT
    EI

    CALL INIT_STAGE

; ============================================================================
; MAIN 60FPS GAME LOOP (SAT FIRST -> FAST OTIR PNT -> LOGIC)
; ============================================================================
MAIN_LOOP:
    HALT

    LD HL, V_FRAME
    INC (HL)

    ; 1. VBlank Priority: SAT FIRST (zero sprite flicker!), then OTIR PNT!
    DI
    CALL UPDATE_SAT
    LD A, (CAM_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (CAM_DIRTY), A
    CALL BLIT_PNT_PLAYFIELD
.no_pnt:
    EI

    ; 2. Typewriter log tick & HUD status refresh
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    ; 3. Read Inputs
    CALL READ_INPUT

    ; 4. Update Player Physics, Jump, Headbutt, Collectibles, Camera
    CALL UPDATE_PLAYER

    ; 5. Update Sonic Wave (Wagyan mode)
    LD A, IS_SMB
    OR A
    CALL Z, UPDATE_WAVE

    ; 6. Update Enemies (Patrol, Stun-Platform, Stomp/Hit)
    CALL UPDATE_ENEMIES

    ; 7. Update Timers & PSG Sound
    CALL UPDATE_TIMERS
    CALL PSG_UPDATE

    JP MAIN_LOOP

; ============================================================================
; MAP_ROM_PAGE2 & VDP LOW-LEVEL
; ============================================================================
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
    JR Z, .do_e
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
.do_e:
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

BLIT_PNT_PLAYFIELD:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; ============================================================================
; INIT STAGE
; ============================================================================
INIT_STAGE:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0150
    LD (HL), 0
    LDIR

    ; Copy 128x16 map to RAM_MAP
    LD HL, DATA_MAP
    LD DE, RAM_MAP
    LD BC, 2048
    LDIR

    ; Copy enemies
    LD HL, ENEMY_INIT
    LD DE, ENEMY_TAB
    LD BC, 60
    LDIR

    ; Initial player state
    LD HL, 24
    LD (PL_X), HL
    LD A, 104               ; Standing on row 14 (y=112 -> hero top=104)
    LD (PL_Y), A
    LD A, 3
    LD (PL_LIFE), A
    LD A, 200
    LD (PL_TIME), A

    CALL BUILD_PAIR_MAP
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_HEADER
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A

    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

; ============================================================================
; INPUTS (SNSMAT + JOYSTICK 1)
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_JMP), A
    LD (V_KEY_ACT), A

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
    BIT 5, B                ; UP = Jump
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_JMP), A
.nu:
    BIT 0, B                ; SPACE = Jump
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
    BIT 5, B                ; X = Sonic Wave / Run Dash
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
.nx:
    ; Joystick 1
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_JMP), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_JMP), A
    RET

; ============================================================================
; PLAYER PHYSICS, JUMP, HEADBUTT, SONIC WAVE FIRE & CAMERA
; ============================================================================
UPDATE_PLAYER:
    ; Check [X] edge trigger (Wagyan Sonic Wave!)
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_KEY_ACT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ACT_O), A
    LD A, IS_SMB
    OR A
    JR NZ, .skip_fire
    LD A, C
    OR A
    CALL NZ, FIRE_WAVE
.skip_fire:

    ; --- Horizontal Movement (1px/frame constant at 60fps; 2px when SMB [X] Sprint!) ---
    LD B, 1
    LD A, IS_SMB
    OR A
    JR Z, .h_steps
    LD A, (V_KEY_ACT)
    OR A
    JR Z, .h_steps
    LD B, 2                 ; SMB Run Dash!
.h_steps:
    PUSH BC
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_l
    XOR A
    LD (PL_FACING), A
    LD HL, (PL_X)
    INC HL
    ; Clamp right edge (1014)
    LD A, H
    CP 3
    JR C, .tr_ok
    LD A, L
    CP 246
    JR NC, .h_done_step
.tr_ok:
    LD A, (PL_Y)
    CALL CHECK_SOLID_BOX
    JR NZ, .h_done_step
    LD (PL_X), HL
    LD HL, PL_WALK
    INC (HL)
    JR .h_done_step

.chk_l:
    LD A, (V_KEY_L)
    OR A
    JR Z, .h_done_step
    LD A, 1
    LD (PL_FACING), A
    LD HL, (PL_X)
    LD A, H
    OR L
    JR Z, .h_done_step
    DEC HL
    LD A, (PL_Y)
    CALL CHECK_SOLID_BOX
    JR NZ, .h_done_step
    LD (PL_X), HL
    LD HL, PL_WALK
    INC (HL)
.h_done_step:
    POP BC
    DJNZ .h_steps

    ; --- Jump Input (Edge trigger + Variable height cut!) ---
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
    JR Z, .chk_var_jmp
    LD A, (PL_GROUND)
    OR A
    JR Z, .chk_var_jmp
    ; Launch Jump! VY = -14 (-3.5 px/frame)
    LD A, $F2               ; -14 signed
    LD (PL_VY), A
    XOR A
    LD (PL_GROUND), A
    LD A, 1
    CALL PLAY_SFX
    JR .apply_grav

.chk_var_jmp:
    ; If jump button released while ascending fast (VY < -5), cut upward velocity
    LD A, (V_KEY_JMP)
    OR A
    JR NZ, .apply_grav
    LD A, (PL_VY)
    BIT 7, A
    JR Z, .apply_grav
    CP $FB                  ; -5
    JR NC, .apply_grav
    LD A, $FB
    LD (PL_VY), A

.apply_grav:
    ; Gravity: VY += 1, clamp max +12
    LD A, (PL_VY)
    INC A
    BIT 7, A
    JR NZ, .vy_ok
    CP 13
    JR C, .vy_ok
    LD A, 12
.vy_ok:
    LD (PL_VY), A

    ; Integrate Y (signed VY in quarter-pixels -> pixel delta)
    LD B, A                 ; B = VY
    BIT 7, B
    JR NZ, .move_up

    ; --- Moving Down / Standing ---
    LD A, (PL_Y_FRAC)
    ADD A, B
    LD C, A
    AND 3
    LD (PL_Y_FRAC), A
    LD A, C
    RRCA
    RRCA
    AND $3F                 ; A = whole pixels down (0..3)
    OR A
    JR Z, .chk_ground_still
    LD B, A
    XOR A
    LD (PL_GROUND), A
.dn_lp:
    PUSH BC
    LD A, (PL_Y)
    INC A
    CP 122                  ; Pit fall!
    JP NC, .pit_fall
    LD HL, (PL_X)
    CALL CHECK_SOLID_BOX
    JR NZ, .hit_floor
    ; Also check standing on a STUNNED ENEMY (Wagyan platform mechanic!)
    CALL CHECK_STUNNED_FLOOR
    JR NZ, .hit_floor
    LD HL, PL_Y
    INC (HL)
    POP BC
    DJNZ .dn_lp
    JP .after_vert

.hit_floor:
    POP BC
    LD A, 1
    LD (PL_GROUND), A
    XOR A
    LD (PL_VY), A
    LD (PL_Y_FRAC), A
    JP .after_vert

.chk_ground_still:
    ; Verify still supported below
    LD A, (PL_Y)
    INC A
    LD HL, (PL_X)
    CALL CHECK_SOLID_BOX
    JR NZ, .still_on
    CALL CHECK_STUNNED_FLOOR
    JR NZ, .still_on
    XOR A
    LD (PL_GROUND), A
    JP .after_vert
.still_on:
    LD A, 1
    LD (PL_GROUND), A
    JP .after_vert

.move_up:
    ; Negative VY -> abs pixels up = (-VY + 3) >> 2
    XOR A
    SUB B                   ; A = -VY (1..14)
    LD C, A
    LD A, (PL_Y_FRAC)
    SUB C
    JR NC, .up_0
    NEG
    LD C, A
    AND 3
    LD (PL_Y_FRAC), A
    LD A, C
    ADD A, 3
    RRCA
    RRCA
    AND $3F
    OR A
    JP Z, .after_vert
    LD B, A
.up_lp:
    PUSH BC
    LD A, (PL_Y)
    OR A
    JR Z, .hit_ceil
    DEC A
    LD HL, (PL_X)
    CALL CHECK_SOLID_BOX
    JR NZ, .hit_ceil_bump
    LD HL, PL_Y
    DEC (HL)
    POP BC
    DJNZ .up_lp
    JP .after_vert
.up_0:
    LD (PL_Y_FRAC), A
    JP .after_vert

.hit_ceil_bump:
    ; Check if we headbutted a ? Box (tile 5) right above Hero!
    PUSH AF
    CALL TRY_HEADBUTT_QBOX
    POP AF
.hit_ceil:
    POP BC
    XOR A
    LD (PL_VY), A
    JP .after_vert

.pit_fall:
    POP BC
    CALL PLAYER_HURT_RESPAWN
    RET

.after_vert:
    ; Check collectibles (Coins=6, Spikes=7, Goal=9) at Hero center
    CALL CHECK_HERO_OVERLAP

    ; --- Update Horizontal Camera (1px in WAGYAN 1PX, 2px in 2PX modes!) ---
    LD HL, (PL_X)
    LD DE, 100
    OR A
    SBC HL, DE
    JR NC, .cx_p
    LD HL, 0
.cx_p:
    ; Clamp max CAM_X = 768 ($0300)
    LD A, H
    CP 3
    JR C, .cx_ok
    LD HL, 768
.cx_ok:
    ; If 2px mode (IS_1PX == 0), clear bit 0 so CAM_X steps in 2px increments!
    LD A, IS_1PX
    OR A
    JR NZ, .cx_cmp
    RES 0, L
.cx_cmp:
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    RET Z
    ADD HL, DE
    LD (CAM_X), HL
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    RET

; Check 6x8 hitbox at (HL=x, A=y) against solid tiles (1,2,3,4,5). Preserves HL, A!
CHECK_SOLID_BOX:
    PUSH HL
    PUSH DE
    PUSH BC
    PUSH AF
    LD D, A                 ; D = y
    ; Check 4 corners: (x+1,y+1), (x+6,y+1), (x+1,y+7), (x+6,y+7)
    INC HL
    LD A, D
    INC A
    CALL GET_TILE_AT
    CALL IS_TILE_SOLID
    JR NZ, .cs_blk
    LD BC, 5
    ADD HL, BC
    LD A, D
    INC A
    CALL GET_TILE_AT
    CALL IS_TILE_SOLID
    JR NZ, .cs_blk
    LD A, D
    ADD A, 7
    CALL GET_TILE_AT
    CALL IS_TILE_SOLID
    JR NZ, .cs_blk
    OR A
    LD BC, 5
    SBC HL, BC
    LD A, D
    ADD A, 7
    CALL GET_TILE_AT
    CALL IS_TILE_SOLID
    JR NZ, .cs_blk
    POP AF
    POP BC
    POP DE
    POP HL
    XOR A                   ; Z = free
    RET
.cs_blk:
    POP AF
    POP BC
    POP DE
    POP HL
    OR 1                    ; NZ = blocked
    RET

IS_TILE_SOLID:
    ; Solid tiles: 1 (ground), 2 (brick), 3 (platform), 4 (pipe), 5 (?box)
    CP 1
    JR C, .ns
    CP 6
    JR NC, .ns
    OR 1
    RET
.ns:
    XOR A
    RET

; Returns A = tile ID at world pixel (HL=x, A=y), and sets TMP_0/TMP_1. Preserves HL!
GET_TILE_AT:
    PUSH HL
    PUSH DE
    LD E, A                 ; E = y
    ; ty = E >> 3 (0..15)
    SRL E
    SRL E
    SRL E
    LD A, E
    CP 16
    JR NC, .gt_oob
    ; tx = HL >> 3 (0..127)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 128
    JR NC, .gt_oob
    ; addr = RAM_MAP + ty*128 + tx
    LD D, 0
    LD H, 0
    LD L, E
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    ADD HL, HL              ; *128
    LD E, A
    ADD HL, DE
    LD DE, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    POP DE
    POP HL
    RET
.gt_oob:
    XOR A
    POP DE
    POP HL
    RET

; Headbutt ? Box (tile 5) at (PL_X+4, PL_Y-1)
TRY_HEADBUTT_QBOX:
    LD HL, (PL_X)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    DEC A
    CALL GET_TILE_ADDR
    LD A, (HL)
    CP 5
    RET NZ
    ; Pop ? Box -> Used Brick (2)!
    LD (HL), 2
    CALL BUILD_PAIR_MAP
    LD HL, PL_COINS
    INC (HL)
    LD HL, (PL_SCORE)
    LD DE, 10               ; +100 pts
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, IS_SMB
    OR A
    JR NZ, .hb_smb
    LD HL, PL_WAG_PWR
    INC (HL)
    LD HL, MSG_QBOX_WAG
    JR .hb_log
.hb_smb:
    LD HL, MSG_QBOX_SMB
.hb_log:
    CALL LOG_PUSH
    LD A, 3
    CALL PLAY_SFX
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    RET

; Same as GET_TILE_AT but returns HL = RAM_MAP pointer
GET_TILE_ADDR:
    LD E, A
    SRL E
    SRL E
    SRL E
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    LD H, 0
    LD L, E
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_MAP
    ADD HL, DE
    RET

; Check Coin (6), Spike (7), Goal (9) at Hero center
CHECK_HERO_OVERLAP:
    LD HL, (PL_X)
    LD DE, 4
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, 4
    CALL GET_TILE_ADDR
    LD A, (HL)
    CP 6
    JR Z, .ov_coin
    CP 7
    JR Z, .ov_spike
    CP 9
    JR Z, .ov_goal
    RET
.ov_coin:
    LD (HL), 0
    CALL BUILD_PAIR_MAP
    LD HL, PL_COINS
    INC (HL)
    LD HL, (PL_SCORE)
    LD DE, 5                ; +50 pts
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_COIN
    CALL LOG_PUSH
    RET
.ov_spike:
    LD A, (PL_INV)
    OR A
    RET NZ
    CALL PLAYER_HURT_RESPAWN
    RET
.ov_goal:
    LD A, (PL_CLEAR)
    OR A
    RET NZ
    LD A, 1
    LD (PL_CLEAR), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CLEAR
    CALL LOG_PUSH
    CALL HUD_DRAW_HEADER
    RET

PLAYER_HURT_RESPAWN:
    LD A, 2
    CALL PLAY_SFX
    LD A, (PL_LIFE)
    DEC A
    JR NZ, .pr_ok
    LD A, 3                 ; Reset lives in PoC
.pr_ok:
    LD (PL_LIFE), A
    LD HL, 24
    LD (PL_X), HL
    LD A, 104
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD HL, 0
    LD (CAM_X), HL
    LD A, 45
    LD (PL_INV), A
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (CAM_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_HURT
    CALL LOG_PUSH
    RET

; Check if Hero at (HL=x, A=y_next) lands on top of a STUNNED ENEMY (state == 2)!
; Returns NZ if supported, Z otherwise. Preserves HL, A!
CHECK_STUNNED_FLOOR:
    PUSH HL
    PUSH DE
    PUSH BC
    PUSH IX
    PUSH AF
    LD B, A                 ; B = hero y_next
    LD IX, ENEMY_TAB
    LD C, NUM_ENEMIES
.sf_lp:
    LD A, (IX+0)
    CP 2                    ; Stunned enemy platform!
    JR NZ, .sf_nxt
    ; Check horizontal overlap: |PL_X - EN_X| < 7
    PUSH HL
    LD E, (IX+2)
    LD D, (IX+3)
    OR A
    SBC HL, DE
    JR NC, .sf_dxp
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.sf_dxp:
    LD A, H
    OR A
    POP HL
    JR NZ, .sf_nxt
    LD A, L
    ; Wait: we popped HL, let's check via TMP_0!
    JR .sf_chk_y
.sf_chk_y:
    ; Simpler exact check: compute |PL_X - EN_X| into A
    PUSH HL
    LD E, (IX+2)
    LD D, (IX+3)
    OR A
    SBC HL, DE
    JR NC, .sf2_p
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.sf2_p:
    LD A, H
    OR A
    LD E, L
    POP HL
    JR NZ, .sf_nxt
    LD A, E
    CP 7
    JR NC, .sf_nxt
    ; Check feet landing on top: hero_y_next + 7 == enemy_y (or +8 == enemy_y)
    LD A, B
    ADD A, 8
    CP (IX+4)
    JR Z, .sf_hit
    DEC A
    CP (IX+4)
    JR Z, .sf_hit
.sf_nxt:
    LD DE, 10
    ADD IX, DE
    DEC C
    JR NZ, .sf_lp
    POP AF
    POP IX
    POP BC
    POP DE
    POP HL
    XOR A
    RET
.sf_hit:
    POP AF
    POP IX
    POP BC
    POP DE
    POP HL
    OR 1
    RET

; ============================================================================
; WAGYAN SONIC WAVE PROJECTILE
; ============================================================================
FIRE_WAVE:
    LD A, (WAVE_ACT)
    OR A
    RET NZ                  ; 1 active wave at a time
    LD A, 26
    LD (WAVE_ACT), A
    LD HL, (PL_X)
    LD A, (PL_FACING)
    LD (WAVE_DIR), A
    OR A
    JR NZ, .fw_l
    LD DE, 6
    ADD HL, DE
    JR .fw_s
.fw_l:
    LD DE, 6
    OR A
    SBC HL, DE
    JR NC, .fw_s
    LD HL, 0
.fw_s:
    LD (WAVE_X), HL
    LD A, (PL_Y)
    LD (WAVE_Y), A
    LD A, 5
    CALL PLAY_SFX
    RET

UPDATE_WAVE:
    LD A, (WAVE_ACT)
    OR A
    RET Z
    DEC A
    LD (WAVE_ACT), A
    LD HL, (WAVE_X)
    LD A, (WAVE_DIR)
    OR A
    JR NZ, .uw_l
    LD DE, 3
    ADD HL, DE
    JR .uw_s
.uw_l:
    LD DE, 3
    OR A
    SBC HL, DE
    JR NC, .uw_s
    XOR A
    LD (WAVE_ACT), A
    RET
.uw_s:
    LD (WAVE_X), HL
    ; Check collision with enemies -> STUN!
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.uw_lp:
    LD A, (IX+0)
    OR A
    JR Z, .uw_nxt
    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, (WAVE_X)
    OR A
    SBC HL, DE
    JR NC, .wdx
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.wdx:
    LD A, H
    OR A
    JR NZ, .uw_nxt
    LD A, L
    CP 8
    JR NC, .uw_nxt
    LD A, (WAVE_Y)
    SUB (IX+4)
    JR NC, .wdy
    NEG
.wdy:
    CP 8
    JR NC, .uw_nxt
    ; HIT! Stun enemy into solid platform for 240 frames (4 sec)!
    LD (IX+0), 2
    LD (IX+6), 240
    XOR A
    LD (WAVE_ACT), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_STUN
    CALL LOG_PUSH
    RET
.uw_nxt:
    LD DE, 10
    ADD IX, DE
    DJNZ .uw_lp
    RET

; ============================================================================
; ENEMIES: PATROL, STUN TIMER, SMB STOMP / WAGYAN HIT
; ============================================================================
UPDATE_ENEMIES:
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.el:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .enxt
    CP 2
    JR NZ, .e_act
    ; Stunned countdown
    DEC (IX+6)
    JP NZ, .enxt
    LD (IX+0), 1            ; Wake up!
    JP .enxt

.e_act:
    ; Patrol every 2 frames
    LD A, (V_FRAME)
    AND 1
    JR NZ, .e_col
    LD L, (IX+2)
    LD H, (IX+3)
    LD A, (IX+5)
    OR A
    JR NZ, .em_l
    INC HL
    ; Check max_tx * 8
    LD E, (IX+9)
    LD D, 0
    SLA E
    RL D
    SLA E
    RL D
    SLA E
    RL D
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR C, .em_sv
    LD (IX+5), 1
    JR .em_sv
.em_l:
    DEC HL
    LD E, (IX+8)
    LD D, 0
    SLA E
    RL D
    SLA E
    RL D
    SLA E
    RL D
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR NC, .em_sv
    LD (IX+5), 0
.em_sv:
    LD (IX+2), L
    LD (IX+3), H

.e_col:
    ; Check collision with Player
    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    JR NC, .edx
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.edx:
    LD A, H
    OR A
    JP NZ, .enxt
    LD A, L
    CP 7
    JR NC, .enxt

    LD A, (PL_Y)
    SUB (IX+4)
    JR NC, .edy
    NEG
.edy:
    CP 7
    JR NC, .enxt

    ; SMB Stomp check: IS_SMB && PL_VY > 0 && PL_Y < EN_Y
    LD A, IS_SMB
    OR A
    JR Z, .e_hurt
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .e_hurt          ; Ascending -> hurt
    LD A, (PL_Y)
    CP (IX+4)
    JR NC, .e_hurt
    ; STOMPED!
    LD (IX+0), 0
    LD A, $F5               ; Bounce up (-11)
    LD (PL_VY), A
    LD HL, (PL_SCORE)
    LD DE, 10               ; +100 pts
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_STOMP
    CALL LOG_PUSH
    JP .enxt

.e_hurt:
    LD A, (PL_INV)
    OR A
    JP NZ, .enxt
    CALL PLAYER_HURT_RESPAWN

.enxt:
    LD DE, 10
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .el
    RET

; ============================================================================
; BUILD_PNT_BUFFER — 1-AXIS HORIZONTAL 4-PHASE (2PX) OR 8-PHASE (1PX) O(1) LUT!
; ============================================================================
BUILD_PNT_BUFFER:
    ; tx0 = CAM_X >> 3 (0..96)
    LD HL, (CAM_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD E, L
    LD D, 0
    LD HL, RAM_MAP
    ADD HL, DE              ; HL = &RAM_MAP[0][tx0]
    LD DE, RAM_PNT_BUF

    ; Sub-pixel offset (0..7)
    LD A, (CAM_X)
    AND 7
    JR NZ, .h_shift

    ; Phase 0: straight 32x16 copy (row stride = 128, so +96 after 32B)
    LD B, 16
.p0_r:
    PUSH BC
    LD BC, 32
    LDIR
    LD BC, 96
    ADD HL, BC
    POP BC
    DJNZ .p0_r
    RET

.h_shift:
    ; Ultra-fast 8x-unrolled 60fps 1px/2px PNT builder using pre-packed RAM_PAIR_MAP!
    ; HL currently = RAM_MAP + tx0 -> switch to RAM_PAIR_MAP + tx0
    LD BC, RAM_PAIR_MAP - RAM_MAP
    ADD HL, BC
    LD C, A
    LD A, IS_1PX
    OR A
    LD A, C
    JR NZ, .p1px
    RRCA
.p1px:
    DEC A
    ADD A, DATA_HLUT / 256
    LD B, A                 ; B = 256-byte aligned LUT page! (BC = LUT ptr!)

    LD A, 16
.hs_r:
    LD (TMP_0), A
    LD A, 4                 ; 4 x 8 unrolled = 32 tiles/row!
.hs_c:
    LD (TMP_1), A
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD A, (TMP_1)
    DEC A
    JR NZ, .hs_c
    ; Advance HL by 96 (128 - 32) without clobbering B!
    PUSH BC
    LD BC, 96
    ADD HL, BC
    POP BC
    LD A, (TMP_0)
    DEC A
    JR NZ, .hs_r
    RET

; Pre-pack RAM_PAIR_MAP[i] = (RAM_MAP[i]<<4) | RAM_MAP[i+1] (2047 bytes)
BUILD_PAIR_MAP:
    PUSH HL
    PUSH DE
    PUSH BC
    LD HL, RAM_MAP
    LD DE, RAM_PAIR_MAP
    LD BC, 2047
.bpm_lp:
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    INC HL
    OR (HL)
    LD (DE), A
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .bpm_lp
    POP BC
    POP DE
    POP HL
    RET

; ============================================================================
; UPDATE_SAT (VBlank FIRST!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Hero
    LD A, (PL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD HL, (PL_X)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    LD A, L
    OUT (VDP_DATA), A
    LD A, (PL_GROUND)
    OR A
    LD A, 2                 ; Jump sprite
    JR Z, .hp_out
    LD A, (PL_WALK)
    RRCA
    RRCA
    AND 1
.hp_out:
    OUT (VDP_DATA), A
    LD A, (PL_INV)
    AND 2
    LD A, 3                 ; Light Green Hero
    JR Z, .hc_out
    LD A, 15
.hc_out:
    OUT (VDP_DATA), A

    ; Sprite 1: Wagyan Sonic Wave
    LD A, (WAVE_ACT)
    OR A
    JR Z, .no_wv
    LD HL, (WAVE_X)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    JR C, .no_wv
    LD A, H
    OR A
    JR NZ, .no_wv
    LD A, L
    CP 249
    JR NC, .no_wv
    LD C, A
    LD A, (WAVE_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, C
    OUT (VDP_DATA), A
    LD A, (WAVE_ACT)
    CP 14
    LD A, 3                 ; SPR_SONIC_S
    JR NC, .wv_p
    LD A, 4                 ; SPR_SONIC_L (grows!)
.wv_p:
    OUT (VDP_DATA), A
    LD A, 7                 ; Bright Cyan Sonic Wave!
    OUT (VDP_DATA), A
    JR .en_sats
.no_wv:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.en_sats:
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.slp:
    LD A, (IX+0)
    OR A
    JR Z, .shide
    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, (CAM_X)
    OR A
    SBC HL, DE
    JR C, .shide
    LD A, H
    OR A
    JR NZ, .shide
    LD A, L
    CP 249
    JR NC, .shide
    LD C, A
    LD A, (IX+4)
    DEC A
    OUT (VDP_DATA), A
    LD A, C
    OUT (VDP_DATA), A
    LD A, (IX+0)
    CP 2                    ; Stunned platform?
    JR NZ, .s_norm
    LD A, 9                 ; SPR_STUNNED
    OUT (VDP_DATA), A
    ; Flash white when about to wake up (< 45 frames)
    LD A, (IX+6)
    CP 45
    JR NC, .st_cy
    AND 4
    LD A, 7
    JR Z, .st_out
    LD A, 15
    JR .st_out
.st_cy:
    LD A, 7                 ; Cyan stunned block!
.st_out:
    OUT (VDP_DATA), A
    JR .snxt
.s_norm:
    LD A, (IX+1)
    OR A
    JR Z, .s_wlk
    CP 1
    JR Z, .s_fly
    LD A, 11                ; Skel
    LD E, 15
    JR .s_po
.s_wlk:
    LD A, 5                 ; Slime/Goomba
    LD E, 9                 ; Light Red
    JR .s_po
.s_fly:
    LD A, (V_FRAME)
    RRCA
    RRCA
    AND 1
    ADD A, 7                ; Bat 7/8
    LD E, 13                ; Magenta
.s_po:
    OUT (VDP_DATA), A
    LD A, E
    OUT (VDP_DATA), A
    JR .snxt
.shide:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
.snxt:
    LD DE, 10
    ADD IX, DE
    DEC B
    JP NZ, .slp
    LD A, $D0
    OUT (VDP_DATA), A
    RET

UPDATE_TIMERS:
    LD A, (PL_INV)
    OR A
    JR Z, .ut1
    DEC A
    LD (PL_INV), A
.ut1:
    LD A, (PL_CLEAR)
    OR A
    RET NZ
    LD HL, PL_TIME_SUB
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    LD A, (PL_TIME)
    OR A
    RET Z
    DEC A
    LD (PL_TIME), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; BANK 2 (256x64px) PROPORTIONAL SLIM FONT HUD & TYPEWRITER LOG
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
    ; Row 0: White header
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    ; Row 1: Red Hearts (cols 1..7), Cyan Time Bar (cols 8..15), Yellow Score/Coins (cols 18..30)
    LD A, $81
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 7*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 256 + 64
    LD BC, 8*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    ; Row 2: Yellow Score (left), Cyan Ability (right)
    LD A, $B1
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    ; Row 6: Bright White Typewriter Log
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
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    LD C, 0
    DI
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HEADER:
    LD C, 1
    LD B, 7
    CALL HUD_CLEAR_STRIP
    LD HL, STR_AREA
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_ED_TAG
    LD B, 136
    LD C, 1
    CALL HUD_DRAW_STR
    LD A, (PL_CLEAR)
    OR A
    JR NZ, .hd_clr
    LD A, IS_SMB
    OR A
    LD HL, STR_BADGE_WAG
    LD E, $71
    JR Z, .hd_b
    LD HL, STR_BADGE_SMB
    LD E, $91
    JR .hd_b
.hd_clr:
    LD HL, STR_BADGE_CLR
    LD E, $31
.hd_b:
    PUSH HL
    DI
    LD A, E
    LD HL, VRAM_PCT2 + 25*8
    LD BC, 6*8
    CALL VDP_FILLVM
    EI
    POP HL
    LD B, 200
    LD C, 1
    CALL HUD_DRAW_STR
    LD A, 0
    LD B, 1
    CALL HUD_UPLOAD_ROWS
    RET

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP

    ; Hearts (PL_LIFE)
    LD HL, DATA_SPRITES + 12*8
    LD B, 1
    LD C, 9
    CALL HUD_DRAW_ICON
    LD HL, STR_LIFE
    LD B, 16
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_LIFE)
    ADD A, '0'
    LD B, 40
    LD C, 10
    CALL PLOT_SLIM_CHAR

    ; Time bar (col 8..15, 64px!)
    LD A, (PL_TIME)
    LD B, A
    LD C, 200
    LD D, 8
    LD E, 10
    CALL HUD_DRAW_BAR64

    ; Coins (right top)
    LD HL, DATA_SPRITES + 13*8
    LD B, 18
    LD C, 9
    CALL HUD_DRAW_ICON
    LD HL, STR_COINS
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_COINS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 182
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: SCORE + Ability
    LD HL, STR_SCORE
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, IS_SMB
    OR A
    JR NZ, .st_smb
    LD HL, DATA_SPRITES + 14*8
    LD B, 18
    LD C, 17
    CALL HUD_DRAW_ICON
    LD HL, STR_SONIC_RDY
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR
    JR .st_r3
.st_smb:
    LD HL, DATA_SPRITES + 15*8
    LD B, 18
    LD C, 17
    CALL HUD_DRAW_ICON
    LD HL, STR_SMB_RDY
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR

.st_r3:
    ; Row 3: TIME numeric + Scroll resolution badge
    LD HL, STR_TIME
    LD B, 8
    LD C, 25
    CALL HUD_DRAW_STR
    LD A, (PL_TIME)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 32
    LD C, 25
    CALL HUD_DRAW_STR
    LD HL, STR_SCROLL_INFO
    LD B, 144
    LD C, 25
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_DRAW_ICON:
    LD D, 8
.ic:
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
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, L
    LD L, A
    JR NC, .inc2
    INC H
.inc2:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD (HL), A
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .ic
    RET

HUD_DRAW_BAR64:
    LD A, C
    OR A
    RET Z
    PUSH DE
    LD L, B
    LD H, 0
    ADD HL, HL
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    OR A
    SBC HL, DE
    LD E, C
    LD D, 0
    XOR A
.dv:
    OR A
    SBC HL, DE
    JR C, .dv_d
    INC A
    JR .dv
.dv_d:
    CP 63
    JR C, .fo
    LD A, 62
.fo:
    LD (TMP_0), A
    POP DE
    LD B, 5
.by:
    PUSH BC
    PUSH DE
    LD A, 5
    SUB B
    LD (TMP_1), A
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
    JR NC, .bn
    INC H
.bn:
    LD BC, RAM_HUD_PGT
    ADD HL, BC
    LD C, 0
.bx:
    LD A, (TMP_1)
    OR A
    JR Z, .bfe
    CP 4
    JR Z, .bfe
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (TMP_0)
    INC A
    SUB B
    JR C, .be
    JR Z, .be
    CP 8
    JR NC, .bs
    PUSH HL
    LD HL, BAR_MASK_TAB
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    POP HL
    JR .bb
.be: XOR A
    JR .bb
.bs: LD A, $FF
.bb:
    LD B, A
    LD A, C
    OR A
    JR NZ, .nbl
    SET 7, B
.nbl:
    CP 7
    JR NZ, .nbr
    SET 0, B
.nbr:
    LD A, B
    JR .bst
.bfe: LD A, $FF
.bst:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    INC C
    LD A, C
    CP 8
    JR C, .bx
    POP DE
    INC E
    POP BC
    DJNZ .by
    RET

BAR_MASK_TAB:
    DB $00, $80, $C0, $E0, $F0, $F8, $FC, $FE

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

; ============================================================================
; TYPEWRITER LOG
; ============================================================================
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
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, 6
    LD B, 1
    CALL HUD_UPLOAD_ROWS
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

; ============================================================================
; PSG SOUND ENGINE
; ============================================================================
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
    LD A, 10
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

PSG_UPDATE:
    ; Upbeat retro platformer bassline on Ch.A
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0B
    JR NZ, .bdec
    LD A, (BGM_IDX)
    INC A
    AND 7
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 6
    CALL PSG_OUT
    JR .su
.bdec:
    CP 7
    JR NZ, .su
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.su:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD B, A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 2
    JR Z, .s2
    CP 5
    JR Z, .s5
    ; 3/4 = Coin / Stomp / Clear chime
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
.s1: ; Jump rising sweep
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, $60
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s2: ; Hurt low
    LD A, 4
    LD E, $E0
    CALL PSG_OUT
    LD A, 5
    LD E, 3
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s5: ; Wagyan Sonic Wave!
    LD A, 4
    LD E, $90
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s6: ; Typewriter click
    LD A, 4
    LD E, $30
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 5
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

BGM_NOTES:
    DB $AA, $8E, $7E, $8E, $AA, $71, $7E, $97

; ============================================================================
; STRINGS & ENEMY TABLES
; ============================================================================
STR_AREA:        DB "{area}", 0
STR_ED_TAG:      DB "{ed_tag}", 0
STR_BADGE_WAG:   DB "[SONIC]", 0
STR_BADGE_SMB:   DB "[JUMP]", 0
STR_BADGE_CLR:   DB "[CLEAR!]", 0
STR_LIFE:        DB "LIFE", 0
STR_COINS:       DB "COIN", 0
STR_SCORE:       DB "SCORE", 0
STR_ZERO:        DB "0", 0
STR_TIME:        DB "TIME", 0
STR_SONIC_RDY:   DB "SONIC WAVE READY", 0
STR_SMB_RDY:     DB "DASH & STOMP!", 0
STR_SCROLL_INFO: DB "SCROLL: {ed_tag}", 0
STR_KEY_GUIDE:   DB "{key_guide}", 0

MSG_B1:          DB "{b1}", 0
MSG_B2:          DB "{b2}", 0
MSG_B3:          DB "{b3}", 0
MSG_STUN:        DB "> SONIC HIT! ENEMY STUNNED — JUMP ON IT!", 0
MSG_STOMP:       DB "> STOMPED ENEMY! +100 PTS!", 0
MSG_QBOX_WAG:    DB "> OPENED WAGYANIZER BOX! +100 PTS!", 0
MSG_QBOX_SMB:    DB "> HIT ? BLOCK! GOT COIN & +100 PTS!", 0
MSG_COIN:        DB "> COLLECTED GOLD COIN! +50 PTS!", 0
MSG_HURT:        DB "> OUCH! WATCH OUT FOR ENEMIES & PITS!", 0
MSG_CLEAR:       DB "> STAGE 1-1 CLEAR! CONGRATULATIONS!", 0

; 6 enemies x 10B: state, type(0=walk,1=fly,2=skel), x_lo, x_hi, y, dir, stun, ai, min_tx, max_tx
ENEMY_INIT:
    DB 1, 0, 144, 0, 104, 1, 0, 0,  12,  24   ; Patrol 1 (x=144)
    DB 1, 0,  56, 1, 104, 1, 0, 0,  34,  46   ; Patrol 2 (x=312, near mid tower!)
    DB 1, 1, 140, 1,  72, 0, 0, 0,  46,  55   ; Flyer 1  (x=396)
    DB 1, 2,  24, 2, 104, 1, 0, 0,  62,  72   ; Skel 1   (x=536)
    DB 1, 1, 170, 2,  64, 1, 0, 0,  80,  94   ; Flyer 2  (x=682)
    DB 1, 0,  80, 3, 104, 1, 0, 0, 102, 114   ; Patrol 3 (x=848)

; ============================================================================
; BINARY ASSETS (256B-Aligned H-LUTs for 1-Cycle O(1) Lookup!)
; ============================================================================
    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"         ; 512B
DATA_SPRITES:
    INCBIN "build/side_assets/side_sprites.bin" ; 128B

    ORG $6400
DATA_HLUT:
    INCBIN "{lut_file}"                         ; 768B (2px) or 1792B (1px)

    ORG $7000
DATA_MAP:
    INCBIN "{map_file}"                         ; 2048B (128x16)

    ORG $8000
DATA_PGT:
    INCBIN "{pgt_file}"                         ; 2048B
DATA_PCT:
    INCBIN "{pct_file}"                         ; 2048B
"""

def build_side_all():
    specs = [
        (0, "pj06_wagyan_2px.rom"),
        (1, "pj06_wagyan_1px.rom"),
        (2, "pj06_smb_2px.rom"),
    ]
    for mode, fname in specs:
        src = make_side_z80(mode)
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f:
            f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f:
            f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B, code $4000..${syms['BGM_NOTES']+8:04X})")

if __name__ == "__main__":
    build_side_all()
