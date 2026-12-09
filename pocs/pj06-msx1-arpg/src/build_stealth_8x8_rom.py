#!/usr/bin/env python3
"""
PJ06 EXTRA — IRON PHANTOM 8X8: GRAND FORTRESS (build/pj06_stealth_8x8.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, 60fps, 0 Color Clash, max_spr/line <= 4):
  - Entire 4-Wing Military Fortress visible on ONE SINGLE SCREEN (32x16 = 512 cells of 8x8px!):
      * SW Courtyard (CARD 1) + NW Armory (CARD 2, Ration) + SE Laser Hall (C4, Ration) + NE Vault (2x2 Core!)
  - 5 Simultaneous Patrolling Guards casting REAL-TIME FAN-SHAPED RAYCAST VISION CONES
    (5-tile forward beam + peripheral side-wings, cleanly blocked by Concrete Walls & Olive Cover Crates!)
  - Iconic Crimson [!] Alert Exclamation Mark + PSG "!!" Sting + ALERT 99 Evasion + Rifle Fire!
  - [X] CARDBOARD BOX Stealth Disguise, [Z] CQC Knockout Punch & C4 Planting, [C] Live CODEC 140.85!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


# Build the 32x16 (512-byte) Grand Fortress single-screen map cleanly in Python!
# Legend:
#   '.'=0 Floor, '#'=3 Wall, 'B'=4 Cover Crate, '1'=5 Card1Door, '2'=15 Card2Door,
#   'D'=6 OpenDoor, 'L'=7 BlinkingLaser, 'K'=9 CARD1, 'Q'=16 CARD2, '4'=10 C4,
#   'R'=11 Ration, 'C'=12 Prototype Core (2x2!)
FORTRESS_ASCII = [
    "################################",  # row 0
    "#..............#...............#",  # row 1  NW Armory | NE Vault
    "#.R..BB...BB.Q.#....L.....CC...#",  # row 2  Ration, CARD2 | Laser, 2x2 Core
    "#..............2....L.....CC...#",  # row 3  CARD2 Blast Door | Laser, 2x2 Core
    "#..............2....L..........#",  # row 4  CARD2 Blast Door | Laser
    "#...BB....BB...#...BB....BB....#",  # row 5  Cover crates
    "#..............#...............#",  # row 6
    "#######11###############22######",  # row 7  Dividing Wall (CARD1 Door W, CARD2 Door E)
    "#..............#...............#",  # row 8  SW Courtyard | SE Security Hall
    "#.K..BB........#.....L.......R.#",  # row 9  CARD1 | Laser, Ration
    "#..............#.....L...BB....#",  # row 10
    "#...BB....BB...D.....L.........#",  # row 11 Open East Passage | Laser
    "#...B.....B....D.....L...BB....#",  # row 12
    "#..............#.............4.#",  # row 13 Spawn(2,13) | C4 Explosive(29,13)
    "#......BB......#...............#",  # row 14
    "################################",  # row 15
]

TILE_LEGEND = {
    ".": 0, "#": 3, "B": 4, "1": 5, "2": 15, "D": 6,
    "L": 7, "K": 9, "Q": 16, "4": 10, "R": 11, "C": 12,
}


def emit_map_db():
    assert len(FORTRESS_ASCII) == 16 and all(len(r) == 32 for r in FORTRESS_ASCII)
    lines = ["FORTRESS_MAP:"]
    for r in FORTRESS_ASCII:
        vals = ",".join(str(TILE_LEGEND[ch]) for ch in r)
        lines.append(f"    DB {vals}")
    return "\n".join(lines)


def make_stealth_8x8_z80():
    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$CFFF)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF) — First 512B = 32x16 Live Fortress Playfield!
MAP_BASE    EQU $C300       ; 512B ($C300..$C4FF) — Pristine 32x16 Fortress Blueprint

; 5 Simultaneous Patrolling Guards (5 x 12B = 60B @ $C500..$C53B):
;   +0: state (0=OFF, 1=PATROL, 2=STUNNED)
;   +1: x     (px 8..240)
;   +2: y     (px 8..112)
;   +3: dir   (0=R, 1=L, 2=D, 3=U)
;   +4: pmin  (patrol min coord px)
;   +5: pmax  (patrol max coord px)
;   +6: axis  (0=horiz, 1=vert)
;   +7: stun_tmr
;   +8: fire_cd
;   +9: anim
GRD_TBL     EQU $C500
NUM_GRD     EQU 5

SHOT_TBL    EQU $C550       ; 6B: active, x, y, vx, vy

V_FRAME     EQU $C560
G_MODE      EQU $C562       ; 0=PLAY, 1=WIN, 2=DEAD
PL_X        EQU $C564
PL_Y        EQU $C565
PL_DIR      EQU $C566
PL_LIFE     EQU $C567       ; 0..8
PL_ANIM     EQU $C568
PL_BOX      EQU $C569       ; 1=CARDBOARD BOX [X]
PL_PUNCH    EQU $C56A
PL_INV      EQU $C56B

; INV_FLAGS: bit0=CARD1, bit1=CARD2, bit2=C4, bit3=RAT_NW, bit4=RAT_SE, bit5=CORE_ARMED
INV_FLAGS   EQU $C56C
PL_RATS     EQU $C56D

ALERT_TMR   EQU $C570       ; 0=STEALTH, 1..99=ALERT!
ALERT_SUB   EQU $C571
EXCL_TMR    EQU $C572
EXCL_X      EQU $C573
EXCL_Y      EQU $C574
LASER_ON    EQU $C575
LASER_TMR   EQU $C576
CODEC_ID    EQU $C577
CORE_TMR    EQU $C578
GRD_AWAKE   EQU $C579

G_DIRTY     EQU $C580
SFX_TMR     EQU $C581
SFX_TYPE    EQU $C582

K_L         EQU $C590
K_R         EQU $C591
K_U         EQU $C592
K_D         EQU $C593
K_A         EQU $C594       ; SPACE / Z (CQC / Plant C4)
K_B         EQU $C595       ; X (CARDBOARD BOX)
K_C         EQU $C596       ; C (CODEC 140.85)
K_RKEY      EQU $C597       ; R (Restart)
OLD_A       EQU $C598
OLD_B       EQU $C599
OLD_C       EQU $C59A
OLD_R       EQU $C59B

TMP_0       EQU $C5A0
TMP_1       EQU $C5A1
TMP_2       EQU $C5A2
TMP_3       EQU $C5A3
TMP_4       EQU $C5A4
NUM_STR     EQU $C5B0

MT_FLOOR    EQU 0
MT_CONE_AMB EQU 1
MT_CONE_RED EQU 2
MT_WALL     EQU 3
MT_CRATE    EQU 4
MT_DOOR_L1  EQU 5
MT_DOOR_OP  EQU 6
MT_LASER_ON EQU 7
MT_LASER_OF EQU 8
MT_ITEM_C1  EQU 9
MT_ITEM_C4  EQU 10
MT_ITEM_RAT EQU 11
MT_CORE     EQU 12
MT_CORE_ARM EQU 13
MT_DOOR_L2  EQU 15
MT_ITEM_C2  EQU 16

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
    LD B, $E0               ; SCREEN 2, 8x8 Sprites ($E0)!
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

    ; Load 8x8 Fortress Tileset into BOTH Bank 0 and Bank 1 (32x16 playfield!)
    LD HL, DATA_PGT0
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT0
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    ; Load Bank 2 Tactical Codec Dashboard PGT/PCT & 8x8 Sprites!
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 72               ; 9 x 8B 8x8 sprites
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL INIT_MISSION

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_bl
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_HUD_PNT
    CALL BLIT_PNT_FULL
.no_bl:
    EI

    CALL READ_INPUTS
    CALL UPDATE_GAME
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; MISSION INITIALIZATION (LOADS FULL 512-CELL COMPOUND & 5 PATROL GUARDS!)
; ============================================================================
INIT_MISSION:
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR

    LD HL, FORTRESS_MAP
    LD DE, MAP_BASE
    LD BC, 512
    LDIR

    LD HL, INIT_GUARDS
    LD DE, GRD_TBL
    LD BC, NUM_GRD * 12
    LDIR

    XOR A
    LD (SHOT_TBL), A
    LD (CODEC_ID), A
    LD A, 8
    LD (PL_LIFE), A
    LD A, 16                ; Spawn SW Courtyard (tx=2, ty=13)
    LD (PL_X), A
    LD A, 104
    LD (PL_Y), A
    LD A, 1
    LD (LASER_ON), A
    LD A, 52
    LD (LASER_TMR), A
    LD A, NUM_GRD
    LD (GRD_AWAKE), A

    CALL REBUILD_LIVE_MAP
    LD A, 3
    LD (G_DIRTY), A
    RET

; ============================================================================
; MAIN GAME UPDATE
; ============================================================================
UPDATE_GAME:
    LD A, (K_RKEY)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ug_m
    CALL INIT_MISSION
    RET
.ug_m:
    LD A, (G_MODE)
    OR A
    JR Z, .ug_pl
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    CALL INIT_MISSION
    RET

.ug_pl:
    ; 0) C4 Armed Core Victory Countdown!
    LD A, (CORE_TMR)
    OR A
    JR Z, .ug_tm
    DEC A
    LD (CORE_TMR), A
    JR NZ, .ug_tm
    LD A, 1                 ; MISSION CLEAR!!
    LD (G_MODE), A
    LD A, 6
    CALL PLAY_SFX
    LD A, 8
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A
    RET

.ug_tm:
    LD HL, LASER_TMR
    DEC (HL)
    JR NZ, .ug_ex
    LD (HL), 52
    LD A, (LASER_ON)
    XOR 1
    LD (LASER_ON), A
    LD A, 1
    LD (G_DIRTY), A

.ug_ex:
    LD A, (EXCL_TMR)
    OR A
    JR Z, .d_pn
    DEC A
    LD (EXCL_TMR), A
.d_pn:
    LD A, (PL_PUNCH)
    OR A
    JR Z, .d_iv
    DEC A
    LD (PL_PUNCH), A
.d_iv:
    LD A, (PL_INV)
    OR A
    JR Z, .d_al
    DEC A
    LD (PL_INV), A
.d_al:
    LD A, (ALERT_TMR)
    OR A
    JR Z, .in_c
    LD HL, ALERT_SUB
    INC (HL)
    LD A, (HL)
    CP 6
    JR C, .in_c
    LD (HL), 0
    LD HL, ALERT_TMR
    DEC (HL)
    LD A, 2
    LD (G_DIRTY), A
    LD A, (HL)
    OR A
    JR NZ, .in_c
    XOR A
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A

.in_c:
    LD A, (K_C)
    LD HL, OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .in_bx
    CALL SELECT_CODEC_HINT
    LD A, 5
    CALL PLAY_SFX
    LD A, 2
    LD (G_DIRTY), A

.in_bx:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .in_ac
    LD A, (PL_BOX)
    XOR 1
    LD (PL_BOX), A
    LD A, 1
    CALL PLAY_SFX
    LD A, 2
    LD (G_DIRTY), A

.in_ac:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .in_mv
    CALL TRY_ACTION_OR_CQC

.in_mv:
    CALL MOVE_PLAYER
    CALL CHECK_PLAYER_TILE_EVENTS
    CALL UPDATE_GUARDS
    CALL UPDATE_ENEMY_SHOT

    ; Refresh all 5 real-time Fan-Shaped Vision Cones every 4 frames!
    LD A, (V_FRAME)
    AND 3
    RET NZ
    CALL REBUILD_LIVE_MAP
    CALL CHECK_VISION_DETECTION
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; SMOOTH 1PX/FRAME 8x8 STEALTH MOVEMENT (5x5 INNER HITBOX FOR CRISP DOORWAYS!)
; ============================================================================
MOVE_PLAYER:
    LD A, (PL_PUNCH)
    OR A
    RET NZ

    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .mp_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    DEC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CAN_WALK_PX
    JR NZ, .mp_v
    LD HL, PL_X
    DEC (HL)
    LD D, 1
    JR .mp_v

.mp_r:
    LD A, (K_R)
    OR A
    JR Z, .mp_v
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    INC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CAN_WALK_PX
    JR NZ, .mp_v
    LD HL, PL_X
    INC (HL)
    LD D, 1

.mp_v:
    LD A, (K_U)
    OR A
    JR Z, .mp_d
    LD A, 3
    LD (PL_DIR), A
    LD A, (PL_Y)
    DEC A
    LD C, A
    LD A, (PL_X)
    LD B, A
    CALL CAN_WALK_PX
    JR NZ, .mp_dn
    LD HL, PL_Y
    DEC (HL)
    LD D, 1
    JR .mp_dn

.mp_d:
    LD A, (K_D)
    OR A
    JR Z, .mp_dn
    LD A, 2
    LD (PL_DIR), A
    LD A, (PL_Y)
    INC A
    LD C, A
    LD A, (PL_X)
    LD B, A
    CALL CAN_WALK_PX
    JR NZ, .mp_dn
    LD HL, PL_Y
    INC (HL)
    LD D, 1

.mp_dn:
    LD A, D
    OR A
    RET Z
    LD A, (PL_BOX)
    OR A
    JR Z, .an_t
    XOR A
    LD (PL_BOX), A
    LD A, 2
    LD (G_DIRTY), A
.an_t:
    LD A, (V_FRAME)
    AND 4
    JR NZ, .an1
    XOR A
    LD (PL_ANIM), A
    RET
.an1:
    LD A, 1
    LD (PL_ANIM), A
    RET

; Check 4 corners of crisp inner 6x6 hitbox (B+1..B+6, C+1..C+6)!
CAN_WALK_PX:
    PUSH DE
    PUSH BC
    LD A, B
    INC A
    LD D, A
    LD A, C
    INC A
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    ADD A, 6
    LD D, A
    LD A, C
    INC A
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    INC A
    LD D, A
    LD A, C
    ADD A, 6
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    ADD A, 6
    LD D, A
    LD A, C
    ADD A, 6
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    POP DE
    XOR A
    RET
.cw_no:
    POP BC
    POP DE
    OR 1
    RET

; Check if 8x8 tile at pixel (D=x, E=y) is solid. Returns Z=1 walkable, NZ solid!
IS_SOLID_PX_DE:
    LD A, E
    SRL A
    SRL A
    SRL A                   ; ty (0..15)
    CP 16
    JR NC, .is_blk
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; ty * 32
    LD A, D
    SRL A
    SRL A
    SRL A                   ; tx (0..31)
    ADD A, L
    LD L, A
    LD BC, MAP_BASE
    ADD HL, BC
    LD A, (HL)
    CP MT_WALL
    JR Z, .is_blk
    CP MT_CRATE
    JR Z, .is_blk
    CP MT_CORE
    JR Z, .is_blk
    CP MT_CORE_ARM
    JR Z, .is_blk
    CP MT_DOOR_L1
    JR Z, .is_d1
    CP MT_DOOR_L2
    JR Z, .is_d2
    XOR A
    RET
.is_d1:
    LD A, (INV_FLAGS)
    BIT 0, A
    JR NZ, .is_ok
    LD A, 3
    LD (CODEC_ID), A
    LD A, 2
    LD (G_DIRTY), A
    JR .is_blk
.is_d2:
    LD A, (INV_FLAGS)
    BIT 1, A
    JR NZ, .is_ok
    LD A, 4
    LD (CODEC_ID), A
    LD A, 2
    LD (G_DIRTY), A
.is_blk:
    OR 1
    RET
.is_ok:
    XOR A
    RET

; ============================================================================
; ITEM PICKUPS & BLINKING INFRARED LASER TRIP CHECK
; ============================================================================
CHECK_PLAYER_TILE_EVENTS:
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A                   ; ty
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; ty * 32
    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A                   ; tx
    ADD A, L
    LD L, A
    LD DE, MAP_BASE
    ADD HL, DE
    LD A, (HL)

    CP MT_ITEM_C1
    JR Z, .pk_c1
    CP MT_ITEM_C2
    JR Z, .pk_c2
    CP MT_ITEM_C4
    JR Z, .pk_c4
    CP MT_ITEM_RAT
    JR Z, .pk_rt
    CP MT_LASER_ON
    JR Z, .tr_ls
    RET

.pk_c1:
    LD A, (INV_FLAGS)
    BIT 0, A
    RET NZ
    SET 0, A
    LD (INV_FLAGS), A
    LD A, 2
    LD (CODEC_ID), A
    JR .pk_fx
.pk_c2:
    LD A, (INV_FLAGS)
    BIT 1, A
    RET NZ
    SET 1, A
    LD (INV_FLAGS), A
    LD A, 5
    LD (CODEC_ID), A
    JR .pk_fx
.pk_c4:
    LD A, (INV_FLAGS)
    BIT 2, A
    RET NZ
    SET 2, A
    LD (INV_FLAGS), A
    LD A, 6
    LD (CODEC_ID), A
    JR .pk_fx
.pk_rt:
    LD A, (PL_X)
    CP 128                  ; Left half = NW ration (bit 3), Right half = SE ration (bit 4)!
    LD A, (INV_FLAGS)
    JR NC, .rt_b4
    BIT 3, A
    RET NZ
    SET 3, A
    JR .rt_ok
.rt_b4:
    BIT 4, A
    RET NZ
    SET 4, A
.rt_ok:
    LD (INV_FLAGS), A
    LD HL, PL_RATS
    INC (HL)
    LD A, 8
    LD (PL_LIFE), A
    LD A, 7
    LD (CODEC_ID), A
.pk_fx:
    LD A, 4
    CALL PLAY_SFX
    CALL REBUILD_LIVE_MAP
    LD A, 3
    LD (G_DIRTY), A
    RET

.tr_ls:
    LD A, (LASER_ON)
    OR A
    RET Z
    LD A, (PL_INV)
    OR A
    RET NZ
    LD A, (PL_X)
    LD (EXCL_X), A
    LD A, (PL_Y)
    LD (EXCL_Y), A
    CALL TRIGGER_ALERT
    CALL DAMAGE_PLAYER
    RET

; ============================================================================
; ACTION [Z]: PLANT C4 ON 2x2 VAULT CORE OR CQC KNOCKOUT PUNCH!
; ============================================================================
TRY_ACTION_OR_CQC:
    ; Check if adjacent to 2x2 Prototype Core (tx=26..29, ty=1..4 -> x>=200, y<=40) with C4!
    LD A, (INV_FLAGS)
    BIT 2, A
    JR Z, .do_cqc
    BIT 5, A
    JR NZ, .do_cqc
    LD A, (PL_X)
    CP 200
    JR C, .do_cqc
    LD A, (PL_Y)
    CP 42
    JR NC, .do_cqc
    ; PLANT C4 ON 2x2 MAINFRAME CORE!!
    LD A, (INV_FLAGS)
    SET 5, A
    LD (INV_FLAGS), A
    LD A, 36
    LD (CORE_TMR), A
    LD A, 8
    LD (CODEC_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL REBUILD_LIVE_MAP
    LD A, 3
    LD (G_DIRTY), A
    RET

.do_cqc:
    XOR A
    LD (PL_BOX), A
    LD A, 10
    LD (PL_PUNCH), A
    LD A, 2
    CALL PLAY_SFX

    LD IX, GRD_TBL
    LD B, NUM_GRD
.cq_lp:
    LD A, (IX+0)
    CP 1
    JR NZ, .cq_nx
    LD A, (IX+1)
    LD HL, PL_X
    SUB (HL)
    JR NC, .cqx
    NEG
.cqx:
    CP 14
    JR NC, .cq_nx
    LD A, (IX+2)
    LD HL, PL_Y
    SUB (HL)
    JR NC, .cqy
    NEG
.cqy:
    CP 14
    JR NC, .cq_nx
    LD (IX+0), 2            ; KNOCKED OUT!
    LD (IX+7), 220
    LD A, 3
    CALL PLAY_SFX
    CALL REBUILD_LIVE_MAP
    LD A, 3
    LD (G_DIRTY), A
.cq_nx:
    LD DE, 12
    ADD IX, DE
    DJNZ .cq_lp
    RET

; ============================================================================
; 5-GUARD PATROL AI, ALERT PURSUIT & RIFLE FIRE
; ============================================================================
UPDATE_GUARDS:
    XOR A
    LD (TMP_0), A           ; count awake guards for HUD
    LD IX, GRD_TBL
    LD B, NUM_GRD
.ug_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ug_nx
    CP 2
    JR NZ, .ug_wk
    DEC (IX+7)
    JP NZ, .ug_nx
    LD (IX+0), 1
    JP .ug_nx

.ug_wk:
    LD HL, TMP_0
    INC (HL)
    ; Patrol cadence: 1px every 3 frames (calm realistic 8x8 patrol pace!)
    LD A, (ALERT_TMR)
    OR A
    JR NZ, .ug_al
    LD A, (V_FRAME)
    AND 3
    JP NZ, .ug_nx
    LD A, (IX+6)
    OR A
    JR NZ, .pt_v
    LD A, (IX+3)
    OR A
    JR NZ, .pt_l
    LD A, (IX+1)
    INC A
    LD (IX+1), A
    CP (IX+5)
    JP C, .ug_nx
    LD (IX+3), 1
    JP .ug_nx
.pt_l:
    LD A, (IX+1)
    DEC A
    LD (IX+1), A
    CP (IX+4)
    JP NC, .ug_nx
    LD (IX+3), 0
    JP .ug_nx
.pt_v:
    LD A, (IX+3)
    CP 2
    JR NZ, .pt_u
    LD A, (IX+2)
    INC A
    LD (IX+2), A
    CP (IX+5)
    JP C, .ug_nx
    LD (IX+3), 3
    JP .ug_nx
.pt_u:
    LD A, (IX+2)
    DEC A
    LD (IX+2), A
    CP (IX+4)
    JP NC, .ug_nx
    LD (IX+3), 2
    JP .ug_nx

.ug_al:
    ; Alert Mode: only guards in same wing (within 72px) face & fire at Operative!
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .adx
    NEG
.adx:
    CP 80
    JP NC, .ug_nx
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .ady
    NEG
.ady:
    CP 56
    JP NC, .ug_nx
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .af_r
    LD (IX+3), 1
    JR .af_f
.af_r:
    LD (IX+3), 0
.af_f:
    LD A, (IX+8)
    OR A
    JR Z, .af_sh
    DEC (IX+8)
    JR .ug_nx
.af_sh:
    LD (IX+8), 52
    LD A, (SHOT_TBL)
    OR A
    JR NZ, .ug_nx
    LD A, 1
    LD (SHOT_TBL), A
    LD A, (IX+1)
    LD (SHOT_TBL+1), A
    LD A, (IX+2)
    LD (SHOT_TBL+2), A
    LD A, (PL_X)
    SUB (IX+1)
    JR Z, .sv_x0
    BIT 7, A
    LD A, 2
    JR Z, .sv_xs
    LD A, $FE
    JR .sv_xs
.sv_x0:
    XOR A
.sv_xs:
    LD (SHOT_TBL+3), A
    LD A, (PL_Y)
    SUB (IX+2)
    JR Z, .sv_y0
    BIT 7, A
    LD A, 2
    JR Z, .sv_ys
    LD A, $FE
    JR .sv_ys
.sv_y0:
    XOR A
.sv_ys:
    LD (SHOT_TBL+4), A

.ug_nx:
    LD DE, 12
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ug_lp
    LD A, (TMP_0)
    LD (GRD_AWAKE), A
    RET

UPDATE_ENEMY_SHOT:
    LD A, (SHOT_TBL)
    OR A
    RET Z
    LD A, (SHOT_TBL+1)
    LD HL, SHOT_TBL+3
    ADD A, (HL)
    CP 8
    JR C, .sh_kl
    CP 246
    JR NC, .sh_kl
    LD (SHOT_TBL+1), A
    LD A, (SHOT_TBL+2)
    LD HL, SHOT_TBL+4
    ADD A, (HL)
    CP 8
    JR C, .sh_kl
    CP 118
    JR NC, .sh_kl
    LD (SHOT_TBL+2), A

    LD A, (SHOT_TBL+1)
    ADD A, 4
    LD D, A
    LD A, (SHOT_TBL+2)
    ADD A, 4
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .sh_kl

    LD A, (SHOT_TBL+1)
    LD HL, PL_X
    SUB (HL)
    JR NC, .shx
    NEG
.shx:
    CP 7
    RET NC
    LD A, (SHOT_TBL+2)
    LD HL, PL_Y
    SUB (HL)
    JR NC, .shy
    NEG
.shy:
    CP 7
    RET NC
    XOR A
    LD (SHOT_TBL), A
    CALL DAMAGE_PLAYER
    RET
.sh_kl:
    XOR A
    LD (SHOT_TBL), A
    RET

DAMAGE_PLAYER:
    LD A, (PL_INV)
    OR A
    RET NZ
    LD A, 28
    LD (PL_INV), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_LIFE)
    OR A
    RET Z
    DEC A
    LD (PL_LIFE), A
    LD C, A
    LD A, 2
    LD (G_DIRTY), A
    LD A, C
    OR A
    RET NZ
    LD A, (PL_RATS)
    OR A
    JR Z, .dp_dd
    DEC A
    LD (PL_RATS), A
    LD A, 8
    LD (PL_LIFE), A
    LD A, 4
    CALL PLAY_SFX
    RET
.dp_dd:
    LD A, 2
    LD (G_MODE), A
    LD A, 9
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A
    RET

; ============================================================================
; REAL-TIME 5-GUARD FAN-SHAPED VISION CONES DIRECTLY INTO RAM_PNT (32x16 = 512B!)
; ============================================================================
REBUILD_LIVE_MAP:
    ; 1) Resolve dynamic Doors, Lasers, Items, Armed 2x2 Core: MAP_BASE -> RAM_PNT (512B)
    LD HL, MAP_BASE
    LD DE, RAM_PNT
    LD BC, 512
.rl_cp:
    LD A, (HL)
    CP MT_DOOR_L1
    JR Z, .rs_d1
    CP MT_DOOR_L2
    JR Z, .rs_d2
    CP MT_LASER_ON
    JR Z, .rs_ls
    CP MT_ITEM_C1
    JR Z, .rs_c1
    CP MT_ITEM_C2
    JR Z, .rs_c2
    CP MT_ITEM_C4
    JR Z, .rs_c4
    CP MT_ITEM_RAT
    JR Z, .rs_rt
    CP MT_CORE
    JR Z, .rs_cr
    JR .rl_st
.rs_d1:
    LD A, (INV_FLAGS)
    BIT 0, A
    LD A, MT_DOOR_L1
    JR Z, .rl_st
    LD A, MT_DOOR_OP
    JR .rl_st
.rs_d2:
    LD A, (INV_FLAGS)
    BIT 1, A
    LD A, MT_DOOR_L1
    JR Z, .rl_st
    LD A, MT_DOOR_OP
    JR .rl_st
.rs_ls:
    LD A, (LASER_ON)
    OR A
    LD A, MT_LASER_ON
    JR NZ, .rl_st
    LD A, MT_LASER_OF
    JR .rl_st
.rs_c1:
    LD A, (INV_FLAGS)
    BIT 0, A
    LD A, MT_ITEM_C1
    JR Z, .rl_st
    XOR A
    JR .rl_st
.rs_c2:
    LD A, (INV_FLAGS)
    BIT 1, A
    LD A, MT_ITEM_C1
    JR Z, .rl_st
    XOR A
    JR .rl_st
.rs_c4:
    LD A, (INV_FLAGS)
    BIT 2, A
    LD A, MT_ITEM_C4
    JR Z, .rl_st
    XOR A
    JR .rl_st
.rs_rt:
    ; Left half (L & 31 < 16) = NW Ration (bit 3), Right half = SE Ration (bit 4)!
    LD A, L
    AND 31
    CP 16
    LD A, (INV_FLAGS)
    JR NC, .rs_r2
    BIT 3, A
    JR .rs_rf
.rs_r2:
    BIT 4, A
.rs_rf:
    LD A, MT_ITEM_RAT
    JR Z, .rl_st
    XOR A
    JR .rl_st
.rs_cr:
    LD A, (INV_FLAGS)
    BIT 5, A
    LD A, MT_CORE
    JR Z, .rl_st
    LD A, MT_CORE_ARM
.rl_st:
    LD (DE), A
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JP NZ, .rl_cp

    ; 2) Cast 5-tile FAN-SHAPED Vision Cones for all 5 Awake Guards!
    LD A, (ALERT_TMR)
    OR A
    LD A, MT_CONE_AMB
    JR Z, .vc_c
    LD A, MT_CONE_RED
.vc_c:
    LD (TMP_4), A

    LD IX, GRD_TBL
    LD B, NUM_GRD
.vc_lp:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JP NZ, .vc_nx
    LD A, (IX+1)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD D, A                 ; tx (0..31)
    LD A, (IX+2)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD E, A                 ; ty (0..15)
    LD C, 1                 ; step s = 1..5
.rc_lp:
    LD A, (IX+3)
    OR A
    JR Z, .rc_r
    CP 1
    JR Z, .rc_l
    CP 2
    JR Z, .rc_d
    ; UP
    LD A, E
    OR A
    JP Z, .vc_nx
    DEC E
    JR .rc_st
.rc_r:
    INC D
    LD A, D
    CP 32
    JP NC, .vc_nx
    JR .rc_st
.rc_l:
    LD A, D
    OR A
    JP Z, .vc_nx
    DEC D
    JR .rc_st
.rc_d:
    INC E
    LD A, E
    CP 16
    JP NC, .vc_nx
.rc_st:
    ; Look up center ray tile RAM_PNT[E*32 + D]
    CALL GET_PNT_HL_DE
    LD A, (HL)
    CALL IS_OPAQUE_TILE_A
    JP NZ, .vc_nx           ; Blocked cleanly by Wall / Crate / Locked Door / Core!
    OR A
    JR NZ, .rc_w
    LD A, (TMP_4)
    LD (HL), A
.rc_w:
    ; At step s = 2..4, fan out +-1 perpendicular side-wing tiles for authentic triangular cone!
    LD A, C
    CP 2
    JR C, .rc_nx
    CP 5
    JR NC, .rc_nx
    LD A, (IX+3)
    CP 2
    JR NC, .fw_x            ; Vertical guard -> fan X-1, X+1
    ; Horizontal guard -> fan Y-1, Y+1
    PUSH DE
    DEC E
    CALL PAINT_CONE_IF_FLOOR
    POP DE
    PUSH DE
    INC E
    CALL PAINT_CONE_IF_FLOOR
    POP DE
    JR .rc_nx
.fw_x:
    PUSH DE
    DEC D
    CALL PAINT_CONE_IF_FLOOR
    POP DE
    PUSH DE
    INC D
    CALL PAINT_CONE_IF_FLOOR
    POP DE
.rc_nx:
    INC C
    LD A, C
    CP 6
    JP C, .rc_lp
.vc_nx:
    LD DE, 12
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .vc_lp
    RET

; Helper: HL = RAM_PNT + E*32 + D (preserves DE, BC, IX!)
GET_PNT_HL_DE:
    LD L, E
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, D
    ADD A, L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    RET

; Helper: Z=1 transparent, NZ opaque (Wall/Crate/LockedDoor/Core)
IS_OPAQUE_TILE_A:
    CP MT_WALL
    JR Z, .op1
    CP MT_CRATE
    JR Z, .op1
    CP MT_DOOR_L1
    JR Z, .op1
    CP MT_CORE
    JR Z, .op1
    CP MT_CORE_ARM
    JR Z, .op1
    XOR A
    RET
.op1:
    OR 1
    RET

; Paint tile (D, E) with TMP_4 if inside bounds & open floor (0)!
PAINT_CONE_IF_FLOOR:
    LD A, D
    CP 32
    RET NC
    LD A, E
    CP 16
    RET NC
    CALL GET_PNT_HL_DE
    LD A, (HL)
    OR A
    RET NZ
    LD A, (TMP_4)
    LD (HL), A
    RET

CHECK_VISION_DETECTION:
    LD A, (PL_BOX)
    OR A
    JR Z, .cv_go
    LD A, (ALERT_TMR)
    OR A
    RET Z                   ; CARDBOARD BOX hides Operative from all 5 Guards!
.cv_go:
    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD D, A
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD E, A
    CALL GET_PNT_HL_DE
    LD A, (HL)
    CP MT_CONE_AMB
    JR Z, .cv_sp
    CP MT_CONE_RED
    RET NZ
    LD A, 99
    LD (ALERT_TMR), A
    RET
.cv_sp:
    ; Find closest awake guard to place iconic Crimson [!] directly above their head!
    LD IX, GRD_TBL
    LD B, NUM_GRD
    LD C, $FF               ; best dist
.fg_lp:
    LD A, (IX+0)
    CP 1
    JR NZ, .fg_nx
    LD A, (IX+1)
    LD HL, PL_X
    SUB (HL)
    JR NC, .fgx
    NEG
.fgx:
    LD D, A
    LD A, (IX+2)
    LD HL, PL_Y
    SUB (HL)
    JR NC, .fgy
    NEG
.fgy:
    ADD A, D
    CP C
    JR NC, .fg_nx
    LD C, A
    LD A, (IX+1)
    LD (EXCL_X), A
    LD A, (IX+2)
    SUB 9
    JR NC, .fgy2
    XOR A
.fgy2:
    LD (EXCL_Y), A
.fg_nx:
    LD DE, 12
    ADD IX, DE
    DJNZ .fg_lp
    CALL TRIGGER_ALERT
    RET

TRIGGER_ALERT:
    LD A, 99
    LD (ALERT_TMR), A
    XOR A
    LD (ALERT_SUB), A
    LD A, 28
    LD (EXCL_TMR), A
    LD A, 7
    LD (SFX_TYPE), A
    LD A, 18
    LD (SFX_TMR), A
    LD A, 1
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A
    RET

SELECT_CODEC_HINT:
    LD A, (INV_FLAGS)
    BIT 0, A
    JR Z, .h0
    BIT 2, A
    JR Z, .h1
    BIT 1, A
    JR Z, .h2
    LD A, 6
    LD (CODEC_ID), A
    RET
.h0:
    XOR A
    LD (CODEC_ID), A
    RET
.h1:
    LD A, 2
    LD (CODEC_ID), A
    RET
.h2:
    LD A, 4
    LD (CODEC_ID), A
    RET

; ============================================================================
; 8x8 HARDWARE SPRITES (OPERATIVE + 5 WING-SEPARATED GUARDS + [!]/SHOT -> <=3/LINE!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Operative (Cyan Stealth / Amber Cardboard Box [X] / White CQC Punch!)
    LD A, (PL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (PL_X)
    OUT (VDP_DATA), A
    LD A, (PL_BOX)
    OR A
    JR NZ, .sp_bx
    LD A, (PL_PUNCH)
    OR A
    JR NZ, .sp_pn
    LD A, (PL_ANIM)         ; pat 0 or 1
    LD E, 7                 ; Electric Cyan
    JR .sp_p0
.sp_bx:
    LD A, 2                 ; Cardboard Box!
    LD E, 11                ; Warm Amber
    JR .sp_p0
.sp_pn:
    LD A, 3                 ; CQC Strike!
    LD E, 15                ; Bright White
.sp_p0:
    OUT (VDP_DATA), A
    LD A, (PL_INV)
    AND 4
    JR Z, .sp_c0
    LD E, 15
.sp_c0:
    LD A, E
    OUT (VDP_DATA), A

    ; Sprites 1..5: 5 Simultaneous Fortress Guards (strictly distinct Y patrol bands!)
    LD IX, GRD_TBL
    LD B, NUM_GRD
.sg_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sg_nx
    LD A, (IX+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (IX+0)
    CP 2
    JR Z, .sg_st
    LD A, (IX+3)
    CP 1
    LD E, 4                 ; Guard R/D
    JR Z, .sg_fl
    CP 3
    JR NZ, .sg_pw
.sg_fl:
    LD E, 5                 ; Guard L/U
.sg_pw:
    LD A, E
    OUT (VDP_DATA), A
    LD A, (ALERT_TMR)
    OR A
    LD A, 14                ; Soft Gray patrol
    JR Z, .sg_cw
    LD A, 8                 ; Crimson Alert!
.sg_cw:
    OUT (VDP_DATA), A
    JR .sg_nx
.sg_st:
    LD A, 6                 ; Stunned!
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 4
    LD A, 11
    JR Z, .sg_sc
    LD A, 14
.sg_sc:
    OUT (VDP_DATA), A
.sg_nx:
    LD DE, 12
    ADD IX, DE
    DJNZ .sg_lp

    ; Sprite 6: Iconic Crimson [!] Exclamation Mark OR Enemy Rifle Shot!
    LD A, (EXCL_TMR)
    OR A
    JR Z, .sp_sh
    LD A, (EXCL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (EXCL_X)
    OUT (VDP_DATA), A
    LD A, 7                 ; [!] Exclamation!
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .ex_c
    LD A, 15
.ex_c:
    OUT (VDP_DATA), A
    JR .sat_end

.sp_sh:
    LD A, (SHOT_TBL)
    OR A
    JR Z, .sat_end
    LD A, (SHOT_TBL+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (SHOT_TBL+1)
    OUT (VDP_DATA), A
    LD A, 8                 ; Rifle Shot
    OUT (VDP_DATA), A
    LD A, 8
    OUT (VDP_DATA), A

.sat_end:
    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; BANK 2 TACTICAL CODEC DASHBOARD RENDERER (ROWS 16..23)
; ============================================================================
RENDER_HUD_PNT:
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    LD HL, RAM_PNT + 16*32
    LD B, 32
.h_b:
    LD (HL), 1
    INC HL
    DJNZ .h_b

    ; Row 17 Left: LIFE 8-pip gauge
    LD HL, STR_LIFE
    LD B, 1
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD HL, RAM_PNT + 17*32 + 6
    LD A, (PL_LIFE)
    LD C, A
    LD B, 0
.lf_l:
    LD A, B
    CP C
    JR NC, .lf_e
    LD A, C
    CP 3
    LD A, 2
    JR NC, .lf_s
    LD A, 3
    JR .lf_s
.lf_e:
    LD A, 4
.lf_s:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 8
    JR C, .lf_l

    ; Row 18 Left: C1 C2 C4 BOX illuminated badges
    LD A, (INV_FLAGS)
    BIT 0, A
    LD D, 96
    JR Z, .i_c1
    LD D, 0
.i_c1:
    LD HL, STR_C1
    LD B, 1
    LD C, 18
    CALL PNT_STR

    LD A, (INV_FLAGS)
    BIT 1, A
    LD D, 96
    JR Z, .i_c2
    LD D, 0
.i_c2:
    LD HL, STR_C2
    LD B, 4
    LD C, 18
    CALL PNT_STR

    LD A, (INV_FLAGS)
    BIT 2, A
    LD D, 96
    JR Z, .i_c4
    LD D, 0
.i_c4:
    LD HL, STR_C4
    LD B, 7
    LD C, 18
    CALL PNT_STR

    LD A, (PL_BOX)
    OR A
    LD D, 96
    JR Z, .i_bx
    LD D, 0
.i_bx:
    LD HL, STR_BOX
    LD B, 10
    LD C, 18
    CALL PNT_STR

    ; Center Divider & Live Awake Guards Counter (cols 14..19)
    LD A, 5
    LD (RAM_PNT + 17*32 + 14), A
    LD (RAM_PNT + 18*32 + 14), A
    LD (RAM_PNT + 17*32 + 19), A
    LD (RAM_PNT + 18*32 + 19), A

    LD HL, STR_GRD
    LD B, 15
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, (GRD_AWAKE)
    ADD A, '0'
    LD (RAM_PNT + 18*32 + 16), A
    LD A, '/' + 96
    LD (RAM_PNT + 18*32 + 17), A
    LD A, '5' + 96
    LD (RAM_PNT + 18*32 + 18), A

    ; Right: STEALTH / ALERT 99 + GRAND BASE 8X8 badge!
    LD A, (ALERT_TMR)
    OR A
    JR NZ, .st_al
    LD A, 10
    LD (RAM_PNT + 17*32 + 21), A
    LD HL, STR_STLH
    LD B, 23
    LD C, 17
    LD D, 0
    CALL PNT_STR
    JR .st_rm
.st_al:
    LD A, 11
    LD (RAM_PNT + 17*32 + 21), A
    LD HL, STR_ALRT
    LD B, 23
    LD C, 17
    LD D, 0
    CALL PNT_STR
    LD A, (ALERT_TMR)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 29
    LD C, 17
    LD D, 0
    CALL PNT_STR
.st_rm:
    LD HL, STR_BASE
    LD B, 21
    LD C, 18
    LD D, 96
    CALL PNT_STR

    ; Row 19: Emerald Codec Divider
    LD HL, RAM_PNT + 19*32 + 1
    LD B, 30
.cd_b:
    LD (HL), 6
    INC HL
    DJNZ .cd_b

    ; Row 20: Live CODEC 140.85 Message
    LD HL, STR_FREQ
    LD B, 1
    LD C, 20
    LD D, 0
    CALL PNT_STR

    LD A, (CODEC_ID)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, DE
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    OR A
    SBC HL, DE
    LD DE, CODEC_MSGS
    ADD HL, DE
    LD B, 9
    LD C, 20
    LD D, 0
    CALL PNT_STR

    ; Row 22: Controls / Victory Banner
    LD A, (G_MODE)
    OR A
    JR Z, .ct_pl
    CP 1
    LD HL, STR_WIN
    JR Z, .ct_w
    LD HL, STR_OVER
    JR .ct_w
.ct_pl:
    LD HL, STR_CTRL
.ct_w:
    LD B, 1
    LD C, 22
    LD D, 96
    CALL PNT_STR
    RET

FMT_DEC2:
    LD B, '0'
.f2_l:
    CP 10
    JR C, .f2_o
    SUB 10
    INC B
    JR .f2_l
.f2_o:
    ADD A, '0'
    LD (NUM_STR + 1), A
    LD A, B
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 2), A
    RET

; ============================================================================
; INPUTS & PSG SFX
; ============================================================================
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
    LD (K_A), A
.r1:
    BIT 4, B
    JR NZ, .r2
    LD A, 1
    LD (K_L), A
.r2:
    BIT 5, B
    JR NZ, .r3
    LD A, 1
    LD (K_U), A
.r3:
    BIT 6, B
    JR NZ, .r4
    LD A, 1
    LD (K_D), A
.r4:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_B), A
.r5z:
    BIT 7, B
    JR NZ, .r3c
    LD A, 1
    LD (K_A), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_C), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .joy
    LD A, 1
    LD (K_RKEY), A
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
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    LD A, 24
    JR Z, .st
    CP 5
    LD A, 12
    JR Z, .st
    CP 4
    LD A, 14
    JR Z, .st
    LD A, 7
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
    JR Z, .s_pn
    CP 3
    JR Z, .s_ht
    CP 4
    JR Z, .s_pk
    CP 5
    JR Z, .s_cd
    CP 6
    JP Z, .s_wn
    CP 7
    JP Z, .s_al
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $55
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_pn:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 10
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_ht:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 24
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_pk:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, C
    ADD A, $1E
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_cd:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    AND 2
    LD E, $18
    JR Z, .sc1
    LD E, $24
.sc1:
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_wn:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $14
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_al:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    CP 10
    LD E, $22
    JR NC, .sa1
    LD E, $14
.sa1:
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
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

; 5 Simultaneous Guards in strictly distinct vertical Y patrol bands (max_spr/line <= 3!)
; (state, x, y, dir, pmin, pmax, axis, stun, firecd, anim, 0, 0)
INIT_GUARDS:
    DB 1,  64,  80, 0,  32, 104, 0, 0, 20, 0, 0, 0   ; G0: SW Courtyard (row 10, y=80)
    DB 1,  48,  32, 0,  24, 104, 0, 0, 20, 0, 0, 0   ; G1: NW Armory    (row 4,  y=32)
    DB 1, 184, 104, 1, 144, 216, 0, 0, 20, 0, 0, 0   ; G2: SE LaserHall (row 13, y=104)
    DB 1, 184,  12, 0, 168, 204, 0, 0, 20, 0, 0, 0   ; G3: NE Vault Top (row 1.5,y=12)
    DB 1, 192,  48, 2,  24,  48, 1, 0, 20, 0, 0, 0   ; G4: NE Vault Mid (col 24 open lane, y=24..48)

""" + emit_map_db() + r"""

STR_LIFE:       DB "LIFE", 0
STR_C1:         DB "C1", 0
STR_C2:         DB "C2", 0
STR_C4:         DB "C4", 0
STR_BOX:        DB "BOX", 0
STR_GRD:        DB "GRD:", 0
STR_STLH:       DB "STEALTH ", 0
STR_ALRT:       DB "ALERT ", 0
STR_BASE:       DB "8X8 BASE  ", 0
STR_FREQ:       DB "140.85:", 0
STR_CTRL:       DB "Z:CQC/C4 X:BOX C:CODEC R:RST", 0
STR_WIN:        DB "MISSION COMPLETE! [Z]:REPLAY", 0
STR_OVER:       DB "MISSION FAILED!   [Z]:RETRY ", 0

CODEC_MSGS:
    DB "512-CELL BASE. GET C1!", 0   ; 0
    DB "SPOTTED! BREAK SIGHT! ", 0   ; 1
    DB "CARD1 OK! ARMORY OPEN.", 0   ; 2
    DB "LOCKED! NEED CARD 1.  ", 0   ; 3
    DB "LOCKED! NEED CARD 2.  ", 0   ; 4
    DB "CARD2 OK! VAULT OPEN! ", 0   ; 5
    DB "GOT C4! GO TO NE CORE!", 0   ; 6
    DB "RATION! LIFE RESTORED.", 0   ; 7
    DB "CORE DESTROYED! CLEAR!", 0   ; 8
    DB "SNAKE?! RESPOND!!     ", 0   ; 9
""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT0:
    INCBIN "build/wave3_assets/s8_pgt0.bin"
DATA_PCT0:
    INCBIN "build/wave3_assets/s8_pct0.bin"
DATA_PGT2:
    INCBIN "build/wave3_assets/s8_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave3_assets/s8_pct2.bin"
DATA_SGT:
    INCBIN "build/wave3_assets/s8_sgt.bin"
"""


def build_stealth_8x8():
    src = make_stealth_8x8_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_stealth_8x8.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_stealth_8x8.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_stealth_8x8.rom: 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_stealth_8x8()
