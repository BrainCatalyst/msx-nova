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
; RAM MEMORY MAP ($C000..$CFFF)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
ROOM_BASE   EQU $C300       ; 128B (16x8 metatiles of current room without vision cones)
ROOM_LIVE   EQU $C380       ; 128B (16x8 metatiles WITH real-time vision cones & lasers!)

; 2 Guards per room (2 x 12B = 24B @ $C400..$C417):
;   +0: state (0=OFF, 1=PATROL, 2=STUNNED)
;   +1: x     (px 16..224)
;   +2: y     (px 16..96)
;   +3: dir   (0=R, 1=L, 2=D, 3=U)
;   +4: pmin  (patrol min coord px)
;   +5: pmax  (patrol max coord px)
;   +6: axis  (0=horiz, 1=vert)
;   +7: stun_tmr (frames stunned, 0=awake)
;   +8: fire_cd  (alert rifle fire cooldown)
;   +9: anim
GRD_TBL     EQU $C400
NUM_GRD     EQU 2

; Enemy Alert Rifle Shot (6B @ $C420..$C425):
;   +0: active, +1: x, +2: y, +3: vx (signed), +4: vy (signed)
SHOT_TBL    EQU $C420

V_FRAME     EQU $C500
G_MODE      EQU $C502       ; 0=PLAY, 1=WIN (MISSION CLEAR), 2=DEAD (GAME OVER)
CUR_ROOM    EQU $C503       ; 0..3 (2x2 Fortress: 2|3 top, 0|1 bottom)
PL_X        EQU $C504       ; 0..240
PL_Y        EQU $C505       ; 0..112
PL_DIR      EQU $C506       ; 0=R, 1=L, 2=D, 3=U
PL_LIFE     EQU $C507       ; 0..8
PL_ANIM     EQU $C508
PL_BOX      EQU $C509       ; 1=hiding inside CARDBOARD BOX [X]!
PL_PUNCH    EQU $C50A       ; >0 = CQC punch active frames!
PL_INV      EQU $C50B       ; invulnerability frames after bullet/laser hit

; Inventory flags (bitmask):
;   INV_FLAGS: bit0=CARD1, bit1=CARD2, bit2=C4, bit3=RAT1_TAKEN, bit4=RAT2_TAKEN, bit5=CORE_ARMED
INV_FLAGS   EQU $C50C
PL_RATS     EQU $C50D       ; carried Field Rations (auto-heal on fatal hit!)

ALERT_TMR   EQU $C510       ; 0=STEALTH, 1..99=ALERT countdown!
ALERT_SUB   EQU $C511       ; sub-frame divider for ALERT countdown
EXCL_TMR    EQU $C512       ; >0 = show iconic Crimson [!] above spotting guard!
EXCL_X      EQU $C513
EXCL_Y      EQU $C514
LASER_ON    EQU $C515       ; 0=OFF (safe), 1=ON (triggers alert!)
LASER_TMR   EQU $C516
CODEC_ID    EQU $C517       ; current Codec 140.85 message index (0..9)
CORE_TMR    EQU $C518       ; countdown after planting C4 -> MISSION CLEAR!

G_DIRTY     EQU $C520       ; bit0=redraw playfield, bit1=redraw HUD
SFX_TMR     EQU $C521
SFX_TYPE    EQU $C522

K_L         EQU $C530
K_R         EQU $C531
K_U         EQU $C532
K_D         EQU $C533
K_A         EQU $C534       ; SPACE / Z (CQC Punch / Plant C4 / Restart)
K_B         EQU $C535       ; X (Toggle CARDBOARD BOX Stealth!)
K_C         EQU $C536       ; C (Call CODEC 140.85 HQ!)
K_RKEY      EQU $C537       ; R (Restart Mission)
OLD_A       EQU $C538
OLD_B       EQU $C539
OLD_C       EQU $C53A
OLD_R       EQU $C53B

TMP_0       EQU $C540
TMP_1       EQU $C541
TMP_2       EQU $C542
TMP_3       EQU $C543
TMP_4       EQU $C544
NUM_STR     EQU $C550

; Metatile IDs (16x16 blocks = 4 8x8 tiles each)
MT_FLOOR    EQU 0
MT_CONE_AMB EQU 1
MT_CONE_RED EQU 2
MT_WALL     EQU 3
MT_CRATE    EQU 4
MT_DOOR_L1  EQU 5           ; Locked Door (needs CARD 1)
MT_DOOR_OP  EQU 6
MT_LASER_ON EQU 7
MT_LASER_OF EQU 8
MT_ITEM_C1  EQU 9           ; CARD 1 pickup
MT_ITEM_C4  EQU 10          ; C4 pickup
MT_ITEM_RAT EQU 11          ; Ration pickup
MT_CORE     EQU 12          ; Mainframe Core
MT_CORE_ARM EQU 13          ; Armed C4 Core
MT_EXIT_PAD EQU 14
MT_DOOR_L2  EQU 15          ; Locked Door (needs CARD 2)
MT_ITEM_C2  EQU 16          ; CARD 2 pickup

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites!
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

    ; Load Fortress Tileset into BOTH Bank 0 and Bank 1 (rows 0..15)!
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

    ; Load Bank 2 Tactical Codec Dashboard PGT/PCT & 16x16 Sprites!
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
    LD BC, 288              ; 9 x 32B 16x16 sprites
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL INIT_MISSION

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    ; 1) 60fps Hardware Sprite Update & Conditional PNT Blit!
    DI
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_bl
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_ROOM_PNT
    CALL RENDER_HUD_PNT
    CALL BLIT_PNT_FULL
.no_bl:
    EI

    ; 2) Read Inputs & Run Tactical Stealth Update
    CALL READ_INPUTS
    CALL UPDATE_GAME
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; MISSION INITIALIZATION & FLIP-SCREEN ROOM LOADER
; ============================================================================
INIT_MISSION:
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR

    LD A, 8
    LD (PL_LIFE), A
    LD A, 32                ; Start bottom-left of Room 0 (tx=2, ty=6)
    LD (PL_X), A
    LD A, 96
    LD (PL_Y), A
    XOR A
    LD (PL_DIR), A
    LD (CUR_ROOM), A
    LD (CODEC_ID), A        ; Msg 0: "FIND CARD1. USE CRATES"
    LD A, 1
    LD (LASER_ON), A
    LD A, 48
    LD (LASER_TMR), A
    CALL LOAD_CUR_ROOM
    RET

LOAD_CUR_ROOM:
    ; Copy 128B room blueprint ROOM_MAPS[CUR_ROOM] -> ROOM_BASE
    LD A, (CUR_ROOM)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; * 128
    LD DE, ROOM_MAPS
    ADD HL, DE
    LD DE, ROOM_BASE
    LD BC, 128
    LDIR

    ; Load 2 room guards from ROOM_GUARDS[CUR_ROOM] (2 x 12B = 24B)
    LD A, (CUR_ROOM)
    LD E, A
    ADD A, A
    ADD A, E                ; *3
    ADD A, A
    ADD A, A
    ADD A, A                ; *24
    LD E, A
    LD D, 0
    LD HL, ROOM_GUARDS
    ADD HL, DE
    LD DE, GRD_TBL
    LD BC, 24
    LDIR

    XOR A
    LD (SHOT_TBL), A
    LD (EXCL_TMR), A

    CALL REBUILD_LIVE_ROOM
    LD A, 3
    LD (G_DIRTY), A
    RET

; ============================================================================
; MAIN GAME UPDATE (STEALTH MOVEMENT, BOX, CQC, LASERS, PATROLS, VISION RAYCAST)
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
    LD A, 8                 ; Codec Msg 8: "CORE DESTROYED! CLEAR!"
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A
    RET

.ug_tm:
    ; 1) Blinking Infrared Laser Gate Timer (toggles every 48 frames!)
    LD HL, LASER_TMR
    DEC (HL)
    JR NZ, .ug_ex
    LD (HL), 48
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
    ; Alert 99 -> 00 Evasion Countdown (1 tick every 6 frames!)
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
    XOR A                   ; Returned to STEALTH!
    LD (CODEC_ID), A
    LD A, 3
    LD (G_DIRTY), A

.in_c:
    ; 2) Manual CODEC 140.85 Radio Call [C]!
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
    ; 3) Toggle CARDBOARD BOX Stealth Disguise [X]!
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
    ; 4) Action Button [Z] / SPACE: Plant C4 on Core OR CQC Knockout Punch!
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

    ; Refresh real-time vision cones & check detection every 4 frames!
    LD A, (V_FRAME)
    AND 3
    RET NZ
    CALL REBUILD_LIVE_ROOM
    CALL CHECK_VISION_DETECTION
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; PLAYER MOVEMENT, WALL/DOOR COLLISION & FLIP-SCREEN ROOM TRANSITIONS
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
    CP 2
    JR C, .flip_w
    SUB 2
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CAN_WALK_PX
    JR NZ, .mp_v
    LD A, (PL_X)
    SUB 2
    LD (PL_X), A
    LD D, 1
    JR .mp_v
.flip_w:
    LD A, (CUR_ROOM)
    BIT 0, A
    JR Z, .mp_v
    DEC A
    LD (CUR_ROOM), A
    LD A, 224
    LD (PL_X), A
    CALL LOAD_CUR_ROOM
    RET

.mp_r:
    LD A, (K_R)
    OR A
    JR Z, .mp_v
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 238
    JR NC, .flip_e
    ADD A, 2
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CAN_WALK_PX
    JR NZ, .mp_v
    LD A, (PL_X)
    ADD A, 2
    LD (PL_X), A
    LD D, 1
    JR .mp_v
.flip_e:
    LD A, (CUR_ROOM)
    BIT 0, A
    JR NZ, .mp_v
    INC A
    LD (CUR_ROOM), A
    LD A, 16
    LD (PL_X), A
    CALL LOAD_CUR_ROOM
    RET

.mp_v:
    LD A, (K_U)
    OR A
    JR Z, .mp_d
    LD A, 3
    LD (PL_DIR), A
    LD A, (PL_Y)
    CP 2
    JR C, .flip_n
    SUB 2
    LD C, A
    LD A, (PL_X)
    LD B, A
    CALL CAN_WALK_PX
    JR NZ, .mp_dn
    LD A, (PL_Y)
    SUB 2
    LD (PL_Y), A
    LD D, 1
    JR .mp_dn
.flip_n:
    LD A, (CUR_ROOM)
    CP 2
    JR NC, .mp_dn
    ADD A, 2
    LD (CUR_ROOM), A
    LD A, 96
    LD (PL_Y), A
    CALL LOAD_CUR_ROOM
    RET

.mp_d:
    LD A, (K_D)
    OR A
    JR Z, .mp_dn
    LD A, 2
    LD (PL_DIR), A
    LD A, (PL_Y)
    CP 110
    JR NC, .flip_s
    ADD A, 2
    LD C, A
    LD A, (PL_X)
    LD B, A
    CALL CAN_WALK_PX
    JR NZ, .mp_dn
    LD A, (PL_Y)
    ADD A, 2
    LD (PL_Y), A
    LD D, 1
    JR .mp_dn
.flip_s:
    LD A, (CUR_ROOM)
    CP 2
    JR C, .mp_dn
    SUB 2
    LD (CUR_ROOM), A
    LD A, 16
    LD (PL_Y), A
    CALL LOAD_CUR_ROOM
    RET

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

CAN_WALK_PX:
    PUSH DE
    PUSH BC
    LD A, B
    ADD A, 3
    LD D, A
    LD A, C
    ADD A, 4
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    ADD A, 12
    LD D, A
    LD A, C
    ADD A, 4
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    ADD A, 3
    LD D, A
    LD A, C
    ADD A, 13
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .cw_no
    POP BC
    PUSH BC
    LD A, B
    ADD A, 12
    LD D, A
    LD A, C
    ADD A, 13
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

IS_SOLID_PX_DE:
    LD A, E
    SRL A
    SRL A
    SRL A
    SRL A
    CP 8
    JR NC, .is_blk
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD L, A
    LD A, D
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, L
    LD L, A
    LD H, 0
    LD BC, ROOM_BASE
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
; ITEM PICKUPS (CARD 1, CARD 2, C4, RATIONS) & LASER TRIP CHECK
; ============================================================================
CHECK_PLAYER_TILE_EVENTS:
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD L, A
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, L
    LD L, A
    LD H, 0
    LD DE, ROOM_BASE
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
    LD A, (CUR_ROOM)
    CP 1
    LD A, (INV_FLAGS)
    JR NZ, .rt_b4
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
    CALL REBUILD_LIVE_ROOM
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
; ACTION [Z]: PLANT C4 ON VAULT CORE OR CQC KNOCKOUT PUNCH!
; ============================================================================
TRY_ACTION_OR_CQC:
    LD A, (CUR_ROOM)
    CP 3
    JR NZ, .do_cqc
    LD A, (INV_FLAGS)
    BIT 2, A                ; Has C4?
    JR Z, .do_cqc
    BIT 5, A                ; Already armed?
    JR NZ, .do_cqc
    LD A, (PL_X)
    CP 160                  ; near Core bay (tx >= 10)
    JR C, .do_cqc
    LD A, (PL_Y)
    CP 68                   ; near Core bay (ty <= 4)
    JR NC, .do_cqc
    ; PLANT C4 ON MAINFRAME CORE!!
    LD A, (INV_FLAGS)
    SET 5, A
    LD (INV_FLAGS), A
    LD A, 36
    LD (CORE_TMR), A
    LD A, 8
    LD (CODEC_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL REBUILD_LIVE_ROOM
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
    CP 24
    JR NC, .cq_nx
    LD A, (IX+2)
    LD HL, PL_Y
    SUB (HL)
    JR NC, .cqy
    NEG
.cqy:
    CP 24
    JR NC, .cq_nx
    LD (IX+0), 2            ; STUNNED!
    LD (IX+7), 180
    LD A, 3
    CALL PLAY_SFX
    CALL REBUILD_LIVE_ROOM
    LD A, 1
    LD (G_DIRTY), A
.cq_nx:
    LD DE, 12
    ADD IX, DE
    DJNZ .cq_lp
    RET

; ============================================================================
; GUARD PATROL AI, ALERT PURSUIT & RIFLE FIRE
; ============================================================================
UPDATE_GUARDS:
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
    LD A, (ALERT_TMR)
    OR A
    JR NZ, .ug_al
    LD A, (V_FRAME)
    AND 1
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
    LD (IX+8), 48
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
    LD A, 3
    JR Z, .sv_xs
    LD A, $FD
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
    CP 244
    JR NC, .sh_kl
    LD (SHOT_TBL+1), A
    LD A, (SHOT_TBL+2)
    LD HL, SHOT_TBL+4
    ADD A, (HL)
    CP 8
    JR C, .sh_kl
    CP 116
    JR NC, .sh_kl
    LD (SHOT_TBL+2), A

    LD A, (SHOT_TBL+1)
    ADD A, 8
    LD D, A
    LD A, (SHOT_TBL+2)
    ADD A, 8
    LD E, A
    CALL IS_SOLID_PX_DE
    JR NZ, .sh_kl

    LD A, (SHOT_TBL+1)
    LD HL, PL_X
    SUB (HL)
    JR NC, .shx
    NEG
.shx:
    CP 11
    RET NC
    LD A, (SHOT_TBL+2)
    LD HL, PL_Y
    SUB (HL)
    JR NC, .shy
    NEG
.shy:
    CP 11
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
; REAL-TIME RAYCAST GUARD VISION CONES & LINE-OF-SIGHT DETECTION!
; ============================================================================
REBUILD_LIVE_ROOM:
    LD HL, ROOM_BASE
    LD DE, ROOM_LIVE
    LD B, 128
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
    LD A, (CUR_ROOM)
    CP 1
    LD A, (INV_FLAGS)
    JR NZ, .rs_r2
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
    DEC B
    JP NZ, .rl_cp

    ; Cast 4-tile real-time Vision Ray ahead of each Awake Guard (stopped by Walls & Crates!)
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
    JR NZ, .vc_nx
    LD A, (IX+1)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD D, A
    LD A, (IX+2)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD E, A
    LD C, 4
.rc_lp:
    LD A, (IX+3)
    OR A
    JR Z, .rc_r
    CP 1
    JR Z, .rc_l
    CP 2
    JR Z, .rc_d
    LD A, E
    OR A
    JR Z, .vc_nx
    DEC E
    JR .rc_st
.rc_r:
    INC D
    LD A, D
    CP 16
    JR NC, .vc_nx
    JR .rc_st
.rc_l:
    LD A, D
    OR A
    JR Z, .vc_nx
    DEC D
    JR .rc_st
.rc_d:
    INC E
    LD A, E
    CP 8
    JR NC, .vc_nx
.rc_st:
    LD A, E
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, ROOM_LIVE
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP MT_WALL
    JR Z, .vc_nx
    CP MT_CRATE
    JR Z, .vc_nx
    CP MT_DOOR_L1
    JR Z, .vc_nx
    CP MT_CORE
    JR Z, .vc_nx
    CP MT_CORE_ARM
    JR Z, .vc_nx
    OR A
    JR NZ, .rc_nx
    LD A, (TMP_4)
    LD (HL), A
.rc_nx:
    DEC C
    JR NZ, .rc_lp
.vc_nx:
    LD DE, 12
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .vc_lp
    RET

CHECK_VISION_DETECTION:
    LD A, (PL_BOX)
    OR A
    JR Z, .cv_go
    LD A, (ALERT_TMR)
    OR A
    RET Z                   ; CARDBOARD BOX hides Operative during STEALTH!
.cv_go:
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD L, A
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, L
    LD L, A
    LD H, 0
    LD DE, ROOM_LIVE
    ADD HL, DE
    LD A, (HL)
    CP MT_CONE_AMB
    JR Z, .cv_sp
    CP MT_CONE_RED
    RET NZ
    LD A, 99
    LD (ALERT_TMR), A
    RET
.cv_sp:
    LD IX, GRD_TBL
    LD A, (IX+0)
    CP 1
    JR Z, .sp_g
    LD DE, 12
    ADD IX, DE
.sp_g:
    LD A, (IX+1)
    LD (EXCL_X), A
    LD A, (IX+2)
    SUB 14
    JR NC, .sp_y
    XOR A
.sp_y:
    LD (EXCL_Y), A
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
; 16x16 HARDWARE SPRITES (MAX 4 ACTIVE: OPERATIVE + 2 GUARDS + [!]/SHOT -> <=4/LINE!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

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
    LD A, (PL_ANIM)
    ADD A, A
    ADD A, A
    LD E, 7
    JR .sp_p0
.sp_bx:
    LD A, 8
    LD E, 11
    JR .sp_p0
.sp_pn:
    LD A, 12
    LD E, 15
.sp_p0:
    OUT (VDP_DATA), A
    LD A, (PL_INV)
    AND 4
    JR Z, .sp_c0
    LD E, 15
.sp_c0:
    LD A, E
    OUT (VDP_DATA), A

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
    LD E, 16
    JR Z, .sg_fl
    CP 3
    JR NZ, .sg_pw
.sg_fl:
    LD E, 20
.sg_pw:
    LD A, E
    OUT (VDP_DATA), A
    LD A, (ALERT_TMR)
    OR A
    LD A, 14
    JR Z, .sg_cw
    LD A, 8
.sg_cw:
    OUT (VDP_DATA), A
    JR .sg_nx
.sg_st:
    LD A, 24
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

    LD A, (EXCL_TMR)
    OR A
    JR Z, .sp_sh
    LD A, (EXCL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (EXCL_X)
    OUT (VDP_DATA), A
    LD A, 28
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
    LD A, 32
    OUT (VDP_DATA), A
    LD A, 8
    OUT (VDP_DATA), A

.sat_end:
    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; PNT RENDERERS: 16x8 METATILE PLAYFIELD (ROWS 0..15) + BANK 2 CODEC HUD (ROWS 16..23)
; ============================================================================
RENDER_ROOM_PNT:
    LD HL, ROOM_LIVE
    LD C, 0
.rr_y:
    LD A, C
    LD E, A
    LD D, 0
    EX DE, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    PUSH DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP DE
    EX DE, HL
    LD B, 16
.rr_x:
    LD A, (HL)
    INC HL
    ADD A, A
    ADD A, A
    PUSH HL
    LD H, D
    LD L, E
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    PUSH DE
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    POP DE
    POP HL
    INC DE
    INC DE
    DJNZ .rr_x
    INC C
    LD A, C
    CP 8
    JR C, .rr_y
    RET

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

    LD A, 5
    LD (RAM_PNT + 17*32 + 14), A
    LD (RAM_PNT + 18*32 + 14), A
    LD (RAM_PNT + 17*32 + 19), A
    LD (RAM_PNT + 18*32 + 19), A

    LD A, (CUR_ROOM)
    CP 2
    LD E, 7
    JR NZ, .mr2
    LD E, 8
.mr2:
    LD A, E
    LD (RAM_PNT + 17*32 + 16), A
    LD A, (CUR_ROOM)
    CP 3
    LD E, 9
    JR NZ, .mr3
    LD E, 8
.mr3:
    LD A, E
    LD (RAM_PNT + 17*32 + 17), A
    LD A, (CUR_ROOM)
    OR A
    LD E, 7
    JR NZ, .mr0
    LD E, 8
.mr0:
    LD A, E
    LD (RAM_PNT + 18*32 + 16), A
    LD A, (CUR_ROOM)
    CP 1
    LD E, 7
    JR NZ, .mr1
    LD E, 8
.mr1:
    LD A, E
    LD (RAM_PNT + 18*32 + 17), A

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
    LD A, (CUR_ROOM)
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, ROOM_NAMES
    ADD HL, DE
    LD B, 21
    LD C, 18
    LD D, 96
    CALL PNT_STR

    LD HL, RAM_PNT + 19*32 + 1
    LD B, 30
.cd_b:
    LD (HL), 6
    INC HL
    DJNZ .cd_b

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
; INPUTS (ARROWS + SPACE/Z + X + C + R)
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

; ============================================================================
; PSG SOUND EFFECTS (7 = ICONIC 2-NOTE "!!" ALERT STING, 5 = CODEC RING!)
; ============================================================================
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

; ============================================================================
; 4 INTERCONNECTED 16x8 FORTRESS ROOMS (128B EACH) + GUARD PATROL TABLES
; ============================================================================
ROOM_MAPS:
    ; ROOM 0: 01 OUTER YARD — CARD 1 @(2,1), North Card1Door (7..8,0), East Open (15,3..4)
    DB 3,3,3,3,3,3,3,5,5,3,3,3,3,3,3,3
    DB 3,0,9,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,0,0,4,4,0,0,0,4,0,0,0,0,0,0,6
    DB 3,0,0,4,0,0,0,0,4,0,0,0,4,0,0,6
    DB 3,0,0,0,0,0,0,0,0,0,0,0,4,0,0,3
    DB 3,0,0,0,0,4,0,0,0,0,0,0,0,0,0,3
    DB 3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3

    ; ROOM 1: 02 SECURITY HALL — Blinking Laser (6..8,3), C4 @(13,6), Ration @(13,1), North Card2Door
    DB 3,3,3,3,3,3,3,15,15,3,3,3,3,3,3,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,11,0,3
    DB 3,0,0,4,0,0,0,0,0,0,0,4,0,0,0,3
    DB 6,0,0,4,3,3,7,7,7,3,3,4,0,0,0,3
    DB 6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,0,0,0,0,4,0,0,0,4,0,0,0,0,0,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,10,0,3
    DB 3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3

    ; ROOM 2: 03 ARMORY BAY — CARD 2 @(13,1), Ration @(2,6), East Card2Door (15,3..4), South Open
    DB 3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,16,0,3
    DB 3,0,4,4,0,0,4,4,0,0,4,0,0,0,0,3
    DB 3,0,0,0,0,0,0,0,0,0,4,0,0,0,0,15
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,15
    DB 3,0,4,0,0,4,4,0,0,0,0,4,4,0,0,3
    DB 3,0,11,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,3,3,3,3,3,3,6,6,3,3,3,3,3,3,3

    ; ROOM 3: 04 COMMAND VAULT — Prototype Core @(12..13,2), Blinking Laser, West/South Open!
    DB 3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,0,0,4,0,0,0,3,7,0,0,0,12,12,0,3
    DB 6,0,0,4,0,0,0,3,7,0,0,0,0,0,0,3
    DB 6,0,0,0,0,0,0,3,0,0,0,4,0,0,0,3
    DB 3,0,0,0,0,4,0,0,0,0,0,4,0,0,0,3
    DB 3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3
    DB 3,3,3,3,3,3,3,6,6,3,3,3,3,3,3,3

ROOM_GUARDS:
    ; Room 0 Guards
    DB 1, 112, 32, 0,  64, 176, 0, 0, 20, 0, 0, 0
    DB 1, 160, 80, 3,  32,  96, 1, 0, 20, 0, 0, 0
    ; Room 1 Guards
    DB 1,  96, 64, 0,  48, 192, 0, 0, 20, 0, 0, 0
    DB 1, 144, 16, 1,  48, 176, 0, 0, 20, 0, 0, 0
    ; Room 2 Guards
    DB 1,  80, 48, 0,  32, 144, 0, 0, 20, 0, 0, 0
    DB 1, 192, 64, 2,  32,  96, 1, 0, 20, 0, 0, 0
    ; Room 3 Guards
    DB 1, 128, 96, 1,  48, 192, 0, 0, 20, 0, 0, 0
    DB 1, 160, 48, 2,  16,  80, 1, 0, 20, 0, 0, 0

STR_LIFE:       DB "LIFE", 0
STR_C1:         DB "C1", 0
STR_C2:         DB "C2", 0
STR_C4:         DB "C4", 0
STR_BOX:        DB "BOX", 0
STR_STLH:       DB "STEALTH ", 0
STR_ALRT:       DB "ALERT ", 0
STR_FREQ:       DB "140.85:", 0
STR_CTRL:       DB "Z:CQC/C4 X:BOX C:CODEC R:RST", 0
STR_WIN:        DB "MISSION COMPLETE! [Z]:REPLAY", 0
STR_OVER:       DB "MISSION FAILED!   [Z]:RETRY ", 0

ROOM_NAMES:
    DB "01 YARD   ", 0
    DB "02 HALL   ", 0
    DB "03 ARMORY ", 0
    DB "04 VAULT  ", 0

CODEC_MSGS:
    DB "FIND CARD1. USE CRATES", 0   ; 0
    DB "SPOTTED! BREAK SIGHT! ", 0   ; 1
    DB "CARD1 OK! NORTH OPEN. ", 0   ; 2
    DB "LOCKED! NEED CARD 1.  ", 0   ; 3
    DB "LOCKED! NEED CARD 2.  ", 0   ; 4
    DB "CARD2 OK! VAULT OPEN! ", 0   ; 5
    DB "GOT C4! GO TO VAULT!  ", 0   ; 6
    DB "RATION! LIFE RESTORED.", 0   ; 7
    DB "CORE DESTROYED! CLEAR!", 0   ; 8
    DB "SNAKE?! RESPOND!!     ", 0   ; 9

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
    INCBIN "build/wave3_assets/st_pgt0.bin"
DATA_PCT0:
    INCBIN "build/wave3_assets/st_pct0.bin"
DATA_PGT2:
    INCBIN "build/wave3_assets/st_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave3_assets/st_pct2.bin"
DATA_SGT:
    INCBIN "build/wave3_assets/st_sgt.bin"
