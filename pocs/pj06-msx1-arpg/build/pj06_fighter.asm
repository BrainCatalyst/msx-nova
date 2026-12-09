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
RAM_PNT     EQU $C000       ; 768B
RAM_SAT     EQU $C300       ; 32B

; Fighter Structs (16B each: P1 at $C400, P2 at $C410):
;   +0: x (24..216)          +1: y (ground = 66, top of 16x32 body!)
;   +2: vy (signed)          +3: face (0=right, 1=left)
;   +4: state (0=IDLE,1=PUNCH,2=KICK,3=WAVE,4=GUARD,5=HURT,6=CROUCH)
;   +5: st_tmr (frames left) +6: hit_done (1 = current attack already landed!)
;   +7: hp (0..100)          +8: super (0..100)
;   +9: wins (0..2)          +10: combo (0..99)
;   +11: ai_cd               +12: hurt_fl (flash timer)
P1          EQU $C400
P2          EQU $C410

; Energy Waves (8B each: W1 at $C420 for P1, W2 at $C428 for P2):
;   +0: active, +1: x, +2: y, +3: vx (+4 or -4), +4: dmg, +5: col (7=Cyan / 11=Gold Super)
W1          EQU $C420
W2          EQU $C428

V_FRAME     EQU $C440
FT_MODE     EQU $C442       ; 0=FIGHT, 1=ROUND_KO, 2=MATCH_OVER
ROUND_NUM   EQU $C443       ; 1..3
TIMER_SEC   EQU $C444       ; 99..0
TIMER_SUB   EQU $C445       ; 60..0
STATE_TMR   EQU $C446
MSG_ID      EQU $C447       ; 0..8
HUD_DIRTY   EQU $C448       ; bitmask: b0=Row17 (HP/Time), b1=Row18 (Wins/Combo/Super), b2=Row20 (Msg)

; Impact / Guard Spark Sprite
SP_TMR      EQU $C44A
SP_X        EQU $C44B
SP_Y        EQU $C44C
SP_COL      EQU $C44D

SFX_TMR     EQU $C450
SFX_TYPE    EQU $C451

K_L         EQU $C460
K_R         EQU $C461
K_U         EQU $C462
K_D         EQU $C463
K_PUNCH     EQU $C464       ; Z
K_KICK      EQU $C465       ; X
K_WAVE      EQU $C466       ; C / SPACE
K_RST       EQU $C467       ; R
OLD_U       EQU $C468
OLD_PUNCH   EQU $C469
OLD_KICK    EQU $C46A
OLD_WAVE    EQU $C46B
OLD_RST     EQU $C46C

LINE_STR    EQU $C480       ; 64B

GROUND_Y    EQU 64          ; Upper body Y=64..79, Lower body Y=80..95 standing on wooden floor (row 12 = y=96)!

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

    ; Upload Sunset Mt. Fuji Dojo Arena Tileset into Banks 0 & 1 ONCE!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 192
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 192
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 192
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 192
    CALL VDP_LDIRVM

    ; Bank 2 Base & 13x 16x16 Martial Artist HW Sprites (416B!)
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
    LD BC, 416
    CALL VDP_LDIRVM

    ; Build Sunset Mt. Fuji Dojo Arena + Pre-baked Bank 2 HUD ONCE!
    CALL BUILD_DOJO_ARENA
    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_MATCH

; ============================================================================
; LOCKED 60.0 FPS MAIN LOOP (~5,000 T-STATES AVG, < 20,000T PEAK!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    CALL BLIT_SAT
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .vdp_ok
    CALL RENDER_HUD_DIRTY
.vdp_ok:
    EI

    CALL READ_INPUTS
    CALL FIGHTER_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; SUNSET MT. FUJI DOJO ARENA (STATIC BANKS 0-1, UPLOADED ONCE!)
; ============================================================================
BUILD_DOJO_ARENA:
    LD HL, RAM_PNT
    ; Row 0: Starry Twilight Sky
    LD B, 32
.r0: LD A, B
     AND 3
     LD A, 0
     JR NZ, .r0s
     LD A, 1
.r0s: LD (HL), A
      INC HL
      DJNZ .r0
    ; Row 1: Twilight Sky
    LD BC, 32
    LD A, 0
    CALL FILL_HL_BC_A
    ; Row 2: Crimson Sunset Horizon
    LD BC, 32
    LD A, 2
    CALL FILL_HL_BC_A
    ; Rows 3..5: Golden Sunset Glow (tile 13) + Centered Mt. Fuji Snow-Peak!
    LD BC, 96
    LD A, 13
    CALL FILL_HL_BC_A
    ; Row 6: Golden Sunset Band (13)
    LD BC, 32
    LD A, 13
    CALL FILL_HL_BC_A
    ; Row 7: Dojo Lattice Back Rail (10)
    LD BC, 32
    LD A, 10
    CALL FILL_HL_BC_A
    ; Rows 8..10: Dark Dojo Backdrop (14) for crisp fighter silhouette contrast!
    LD BC, 96
    LD A, 14
    CALL FILL_HL_BC_A
    ; Row 11: Wooden Dojo Floor Rim (11)
    LD BC, 32
    LD A, 11
    CALL FILL_HL_BC_A
    ; Rows 12..15: Wooden Dojo Floor Planks (12)
    LD BC, 128
    LD A, 12
    CALL FILL_HL_BC_A

    ; Stamp Centered Mt. Fuji Silhouette across Rows 3..5!
    ; Row 3: cols 15=Snow-L(3), 16=Snow-R(4)
    LD A, 3
    LD (RAM_PNT + 3*32 + 15), A
    LD A, 4
    LD (RAM_PNT + 3*32 + 16), A
    ; Row 4: col 14=SlopeL(5), 15..16=Body(7), 17=SlopeR(6)
    LD A, 5
    LD (RAM_PNT + 4*32 + 14), A
    LD A, 7
    LD (RAM_PNT + 4*32 + 15), A
    LD (RAM_PNT + 4*32 + 16), A
    LD A, 6
    LD (RAM_PNT + 4*32 + 17), A
    ; Row 5: col 13=SlopeL(5), 14..17=Body(7), 18=SlopeR(6)
    LD A, 5
    LD (RAM_PNT + 5*32 + 13), A
    LD A, 7
    LD (RAM_PNT + 5*32 + 14), A
    LD (RAM_PNT + 5*32 + 15), A
    LD (RAM_PNT + 5*32 + 16), A
    LD (RAM_PNT + 5*32 + 17), A
    LD A, 6
    LD (RAM_PNT + 5*32 + 18), A

    ; Stamp Wooden Dojo Pillars (8) on cols 2 & 29 (rows 0..10) + Hanging Red Lanterns (9) on row 3 cols 4 & 27!
    LD HL, RAM_PNT + 2
    LD DE, 32
    LD B, 11
.pl_l:
    LD (HL), 8
    ADD HL, DE
    DJNZ .pl_l
    LD HL, RAM_PNT + 29
    LD B, 11
.pl_r:
    LD (HL), 8
    ADD HL, DE
    DJNZ .pl_r
    LD A, 9
    LD (RAM_PNT + 3*32 + 4), A
    LD (RAM_PNT + 3*32 + 27), A

    ; Upload Arena Rows 0..15 (512B) ONCE!
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

FILL_HL_BC_A:
.fl: LD (HL), A
     INC HL
     DEC BC
     LD A, B
     OR C
     RET Z
     DEC HL
     LD A, (HL)
     INC HL
     JR .fl

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP (DUAL LIFE-BARS + SUPER + ROUND + CONTROLS!)
;   Row 17 (cols 1..29): tiles  48..76  ($F1 Bright White - Dual HP Bars & Timer!)
;   Row 18 (cols 1..29): tiles  80..108 ($B1 Bright Gold  - Wins, Combo, Super, Round!)
;   Row 20 (cols 1..29): tiles 112..140 ($31 Emerald      - Live Battle Feed!)
;   Row 22 (cols 1..30): tiles  16..45  ($71 Bright Cyan  - STATIC Controls drawn ONCE!)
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

    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 30
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 30
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 29
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 29
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 29
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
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

INIT_MATCH:
    XOR A
    LD (P1 + 9), A          ; P1 wins = 0
    LD (P2 + 9), A          ; P2 wins = 0
    LD (P1 + 8), A          ; P1 super = 0
    LD (P2 + 8), A          ; P2 super = 0
    LD A, 1
    LD (ROUND_NUM), A
    CALL INIT_ROUND
    RET

INIT_ROUND:
    XOR A
    LD (FT_MODE), A
    LD (W1 + 0), A
    LD (W2 + 0), A
    LD (SP_TMR), A
    LD (MSG_ID), A
    LD A, 99
    LD (TIMER_SEC), A
    LD A, 60
    LD (TIMER_SUB), A

    ; Init P1 RYUJI (left side x=68, facing right)
    LD A, 68
    LD (P1 + 0), A
    LD A, GROUND_Y
    LD (P1 + 1), A
    XOR A
    LD (P1 + 2), A
    LD (P1 + 3), A          ; face right
    LD (P1 + 4), A          ; IDLE
    LD (P1 + 5), A
    LD (P1 + 6), A
    LD (P1 + 10), A         ; combo = 0
    LD (P1 + 12), A
    LD A, 100
    LD (P1 + 7), A          ; HP = 100

    ; Init P2 KAZE (right side x=172, facing left)
    LD A, 172
    LD (P2 + 0), A
    LD A, GROUND_Y
    LD (P2 + 1), A
    XOR A
    LD (P2 + 2), A
    LD A, 1
    LD (P2 + 3), A          ; face left
    XOR A
    LD (P2 + 4), A
    LD (P2 + 5), A
    LD (P2 + 6), A
    LD (P2 + 10), A
    LD (P2 + 12), A
    LD A, 28
    LD (P2 + 11), A         ; initial AI delay
    LD A, 100
    LD (P2 + 7), A

    LD A, $07
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; 60FPS 1v1 FIGHTING GAME ENGINE (INPUTS, AI, HITBOXES, WAVES, GUARD, K.O.!)
; ============================================================================
FIGHTER_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    CALL INIT_MATCH
    LD A, 1
    CALL PLAY_SFX
    RET

.md_c:
    LD A, (SP_TMR)
    OR A
    JR Z, .m_chk
    DEC A
    LD (SP_TMR), A

.m_chk:
    LD A, (FT_MODE)
    OR A
    JR Z, .f_play
    CP 1
    RET NZ                  ; MATCH_OVER -> press R!
    LD HL, STATE_TMR
    DEC (HL)
    RET NZ
    ; Advance to next round!
    LD HL, ROUND_NUM
    INC (HL)
    CALL INIT_ROUND
    RET

.f_play:
    ; 1) 99-second Round Countdown Timer
    LD HL, TIMER_SUB
    DEC (HL)
    JR NZ, .p1_ctl
    LD (HL), 60
    LD A, (TIMER_SEC)
    OR A
    JR Z, .time_up
    DEC A
    LD (TIMER_SEC), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    JR .p1_ctl
.time_up:
    ; Higher HP wins round on timeout!
    LD A, (P1 + 7)
    LD HL, P2 + 7
    CP (HL)
    JP NC, P1_WINS_ROUND
    JP P2_WINS_ROUND

.p1_ctl:
    ; 2) Auto-face both fighters when grounded & not mid-attack
    CALL UPDATE_AUTO_FACE

    ; 3) Step P1 RYUJI controls & physics
    CALL UPDATE_P1_CONTROLS
    LD IX, P1
    CALL STEP_FIGHTER_PHYS

    ; 4) Step P2 KAZE reactive CPU AI & physics
    CALL UPDATE_P2_AI
    LD IX, P2
    CALL STEP_FIGHTER_PHYS

    ; 5) Prevent fighters from overlapping through each other on ground
    CALL PUSH_APART_FIGHTERS

    ; 6) Resolve Melee Hitboxes (P1 -> P2 and P2 -> P1)!
    LD IX, P1
    LD IY, P2
    CALL CHECK_MELEE_HIT
    LD IX, P2
    LD IY, P1
    CALL CHECK_MELEE_HIT

    ; 7) Step Energy Waves (W1 -> P2, W2 -> P1) + Wave-vs-Wave Clash!
    CALL STEP_WAVES
    RET

UPDATE_AUTO_FACE:
    LD A, (P1 + 0)
    LD HL, P2 + 0
    CP (HL)
    JR C, .uf_lr
    ; P1 is right of P2 -> P1 faces left (1), P2 faces right (0)
    LD A, (P1 + 4)
    OR A
    JR NZ, .uf_r2
    LD A, 1
    LD (P1 + 3), A
.uf_r2:
    LD A, (P2 + 4)
    OR A
    RET NZ
    XOR A
    LD (P2 + 3), A
    RET
.uf_lr:
    LD A, (P1 + 4)
    OR A
    JR NZ, .uf_l2
    XOR A
    LD (P1 + 3), A
.uf_l2:
    LD A, (P2 + 4)
    OR A
    RET NZ
    LD A, 1
    LD (P2 + 3), A
    RET

UPDATE_P1_CONTROLS:
    ; Can't act while in attack/hurt/guard lock timer > 0
    LD A, (P1 + 5)
    OR A
    RET NZ

    ; Reset state to IDLE (or CROUCH if holding DOWN on ground)
    XOR A
    LD (P1 + 4), A
    LD A, (K_D)
    OR A
    JR Z, .p1_atk
    LD A, (P1 + 1)
    CP GROUND_Y
    JR NZ, .p1_atk
    LD A, 6                 ; CROUCH
    LD (P1 + 4), A

.p1_atk:
    ; [C / SPACE]: HADOUKEN Energy Wave!
    LD A, (K_WAVE)
    LD HL, OLD_WAVE
    CALL EDGE_KEY
    OR A
    JR Z, .p1_k
    LD A, (W1 + 0)
    OR A
    JR NZ, .p1_k            ; 1 active wave at a time
    LD A, 3                 ; WAVE pose
    LD (P1 + 4), A
    LD A, 16
    LD (P1 + 5), A
    LD IX, P1
    LD IY, W1
    CALL LAUNCH_WAVE
    LD A, 1                 ; "HADOUKEN!! ENERGY WAVE LAUNCHED!"
    CALL SET_MSG_A
    RET

.p1_k:
    ; [X]: Heavy Roundhouse Kick (long reach + knockback!)
    LD A, (K_KICK)
    LD HL, OLD_KICK
    CALL EDGE_KEY
    OR A
    JR Z, .p1_p
    LD A, 2                 ; KICK
    LD (P1 + 4), A
    LD A, 16
    LD (P1 + 5), A
    XOR A
    LD (P1 + 6), A
    LD A, 1
    CALL PLAY_SFX
    RET

.p1_p:
    ; [Z]: Fast Jab Punch!
    LD A, (K_PUNCH)
    LD HL, OLD_PUNCH
    CALL EDGE_KEY
    OR A
    JR Z, .p1_mv
    LD A, 1                 ; PUNCH
    LD (P1 + 4), A
    LD A, 11
    LD (P1 + 5), A
    XOR A
    LD (P1 + 6), A
    LD A, 1
    CALL PLAY_SFX
    RET

.p1_mv:
    ; Jump [UP] when grounded
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .p1_lr
    LD A, (P1 + 1)
    CP GROUND_Y
    JR NZ, .p1_lr
    LD A, -7 & $FF
    LD (P1 + 2), A
    LD A, 1
    CALL PLAY_SFX

.p1_lr:
    ; Don't walk while crouching
    LD A, (P1 + 4)
    CP 6
    RET Z
    LD A, (K_L)
    OR A
    JR Z, .p1_r
    LD A, (P1 + 0)
    SUB 3
    CP 24
    RET C
    LD (P1 + 0), A
    RET
.p1_r:
    LD A, (K_R)
    OR A
    RET Z
    LD A, (P1 + 0)
    ADD A, 3
    CP 216
    RET NC
    LD (P1 + 0), A
    RET

; ============================================================================
; REACTIVE CPU AI (KAZE): SPACING, GUARDING, PUNCHES, KICKS & COUNTER-WAVES!
; ============================================================================
UPDATE_P2_AI:
    LD A, (P2 + 5)
    OR A
    RET NZ
    XOR A
    LD (P2 + 4), A

    ; Distance dx = P2.x - P1.x (abs in B)
    LD A, (P2 + 0)
    LD HL, P1 + 0
    SUB (HL)
    BIT 7, A
    JR Z, .ai_d
    NEG
.ai_d:
    LD B, A                 ; B = |P2.x - P1.x|

    ; Cooldown tick
    LD A, (P2 + 11)
    OR A
    JR Z, .ai_act
    DEC A
    LD (P2 + 11), A
    ; While cooling down, smoothly close distance if far (>48px)
    LD A, B
    CP 46
    RET C
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, (P2 + 3)          ; face (1=left -> move left toward P1)
    OR A
    JR Z, .ai_mr
    LD A, (P2 + 0)
    SUB 2
    CP 24
    RET C
    LD (P2 + 0), A
    RET
.ai_mr:
    LD A, (P2 + 0)
    ADD A, 2
    CP 216
    RET NC
    LD (P2 + 0), A
    RET

.ai_act:
    ; If P1 is attacking close (<36px), 35% chance to Guard!
    LD A, B
    CP 36
    JR NC, .ai_far
    LD A, (P1 + 4)
    CP 1
    JR Z, .ai_cg
    CP 2
    JR NZ, .ai_melee
.ai_cg:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .ai_melee
    LD A, 4                 ; GUARD!
    LD (P2 + 4), A
    LD A, 16
    LD (P2 + 5), A
    LD A, 18
    LD (P2 + 11), A
    RET

.ai_melee:
    ; Close range: Punch or Heavy Kick!
    LD A, (V_FRAME)
    AND 1
    JR Z, .ai_k
    LD A, 1                 ; PUNCH
    LD (P2 + 4), A
    LD A, 13
    LD (P2 + 5), A
    XOR A
    LD (P2 + 6), A
    LD A, 26
    LD (P2 + 11), A
    LD A, 1
    CALL PLAY_SFX
    RET
.ai_k:
    LD A, 2                 ; KICK
    LD (P2 + 4), A
    LD A, 18
    LD (P2 + 5), A
    XOR A
    LD (P2 + 6), A
    LD A, 32
    LD (P2 + 11), A
    LD A, 1
    CALL PLAY_SFX
    RET

.ai_far:
    ; Mid/Far range: fire counter-wave OR walk in!
    LD A, (W2 + 0)
    OR A
    JR NZ, .ai_step
    LD A, (V_FRAME)
    AND 3
    JR NZ, .ai_step
    LD A, 3
    LD (P2 + 4), A
    LD A, 18
    LD (P2 + 5), A
    LD A, 45
    LD (P2 + 11), A
    LD IX, P2
    LD IY, W2
    CALL LAUNCH_WAVE
    RET
.ai_step:
    LD A, 14
    LD (P2 + 11), A
    RET

; Step fighter gravity & timers (IX = P1 or P2)
STEP_FIGHTER_PHYS:
    LD A, (IX+5)
    OR A
    JR Z, .sf_fl
    DEC A
    LD (IX+5), A
    JR NZ, .sf_fl
    LD (IX+4), 0            ; Return to IDLE when timer finishes
.sf_fl:
    LD A, (IX+12)
    OR A
    JR Z, .sf_gr
    DEC (IX+12)
.sf_gr:
    ; Jump / Gravity physics
    LD A, (IX+1)
    LD B, A
    LD A, (IX+2)
    OR A
    JR NZ, .sf_mv
    LD A, B
    CP GROUND_Y
    RET Z
.sf_mv:
    LD A, (IX+1)
    ADD A, (IX+2)
    CP GROUND_Y
    JR C, .sf_air
    ; Landed on dojo floor!
    LD (IX+1), GROUND_Y
    LD (IX+2), 0
    RET
.sf_air:
    LD (IX+1), A
    LD A, (V_FRAME)
    AND 1
    RET NZ
    INC (IX+2)              ; Gravity +1 every 2 frames!
    RET

PUSH_APART_FIGHTERS:
    ; Only push apart if both near same height
    LD A, (P1 + 1)
    LD HL, P2 + 1
    SUB (HL)
    BIT 7, A
    JR Z, .pa_y
    NEG
.pa_y:
    CP 20
    RET NC
    LD A, (P1 + 0)
    LD HL, P2 + 0
    SUB (HL)
    LD B, A
    BIT 7, A
    JR Z, .pa_a
    NEG
.pa_a:
    CP 16
    RET NC
    ; Push 2px apart!
    BIT 7, B
    JR NZ, .pa_l
    LD A, (P1 + 0)
    ADD A, 2
    CP 216
    JR NC, .pa_1
    LD (P1 + 0), A
.pa_1:
    LD A, (P2 + 0)
    SUB 2
    CP 24
    RET C
    LD (P2 + 0), A
    RET
.pa_l:
    LD A, (P1 + 0)
    SUB 2
    CP 24
    JR C, .pa_2
    LD (P1 + 0), A
.pa_2:
    LD A, (P2 + 0)
    ADD A, 2
    CP 216
    RET NC
    LD (P2 + 0), A
    RET

; Launch Energy Wave from fighter IX into wave slot IY!
LAUNCH_WAVE:
    LD (IY+0), 1
    LD A, (IX+1)
    ADD A, 4
    LD (IY+2), A
    LD A, (IX+3)            ; face (0=right, 1=left)
    OR A
    JR Z, .lw_r
    LD A, (IX+0)
    SUB 14
    LD (IY+1), A
    LD A, -4 & $FF
    LD (IY+3), A
    JR .lw_p
.lw_r:
    LD A, (IX+0)
    ADD A, 14
    LD (IY+1), A
    LD A, 4
    LD (IY+3), A
.lw_p:
    ; If Super Meter == 100%, unleash GOLD SUPER WAVE (22 DMG)!
    LD A, (IX+8)
    CP 100
    JR C, .lw_n
    LD (IX+8), 0
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD (IY+4), 22           ; SUPER DMG!
    LD (IY+5), 11           ; Bright Gold!
    LD A, 4
    CALL PLAY_SFX
    RET
.lw_n:
    LD (IY+4), 12           ; Standard Hadouken DMG!
    LD (IY+5), 7            ; Bright Cyan!
    LD A, 2
    CALL PLAY_SFX
    RET

; Check melee hit from attacker IX onto defender IY!
CHECK_MELEE_HIT:
    LD A, (IX+4)
    CP 1
    JR Z, .cm_p
    CP 2
    RET NZ
    ; Kick active frames: reach = 30px, dmg = 14, knockback = 12px!
    LD D, 30
    LD E, 14
    LD C, 12
    JR .cm_chk
.cm_p:
    ; Punch active frames: reach = 24px, dmg = 8, knockback = 6px!
    LD D, 24
    LD E, 8
    LD C, 6
.cm_chk:
    LD A, (IX+6)
    OR A
    RET NZ                  ; Already connected on this swing!
    ; Vertical overlap check (|ay - dy| < 22)
    LD A, (IX+1)
    SUB (IY+1)
    BIT 7, A
    JR Z, .cm_y
    NEG
.cm_y:
    CP 22
    RET NC
    ; Horizontal reach check in facing direction
    LD A, (IX+3)
    OR A
    JR Z, .cm_r
    ; Facing left: defender must be left of attacker within D px
    LD A, (IX+0)
    SUB (IY+0)
    JR C, .cm_no
    CP D
    RET NC
    JR .cm_hit
.cm_r:
    LD A, (IY+0)
    SUB (IX+0)
    JR C, .cm_no
    CP D
    RET NC
.cm_hit:
    LD (IX+6), 1            ; Mark swing connected!
    CALL APPLY_FIGHT_HIT
.cm_no:
    RET

; Apply hit from IX -> defender IY (E=dmg, C=knockback)!
APPLY_FIGHT_HIT:
    ; Check if defender is Guarding!
    ; P2 guards if state==4; P1 auto-guards if holding Back (away from P2) & grounded & idle!
    LD A, (IY+4)
    CP 4
    JR Z, .af_grd
    ; Check if IY == P1 (address low byte == $00)
    PUSH IY
    POP HL
    LD A, L
    OR A
    JR NZ, .af_clean
    ; P1 auto-guard: state==0, grounded, holding away from P2!
    LD A, (P1 + 4)
    OR A
    JR NZ, .af_clean
    LD A, (P1 + 1)
    CP GROUND_Y
    JR NZ, .af_clean
    LD A, (P1 + 3)          ; face (0=right -> back is K_L; 1=left -> back is K_R)
    OR A
    JR Z, .af_gl
    LD A, (K_R)
    OR A
    JR NZ, .af_grd
    JR .af_clean
.af_gl:
    LD A, (K_L)
    OR A
    JR Z, .af_clean

.af_grd:
    ; GUARDED! Chip damage = 2, Cyan shield spark, small pushback!
    LD (IY+4), 4
    LD (IY+5), 10
    LD A, 2
    LD E, A
    LD A, 7                 ; Cyan Guard Spark!
    LD (SP_COL), A
    LD A, 4                 ; "GUARDED!! BLOCKED INCOMING STRIKE!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX
    JR .af_dmg

.af_clean:
    ; CLEAN HIT!! Hit-stun + Bright White/Gold Spark + Combo + Super Meter!
    LD (IY+4), 5            ; HURT state
    LD (IY+5), 14           ; Hit-stun frames
    LD (IY+12), 10          ; Flash timer!
    LD (IY+10), 0           ; Reset defender combo
    INC (IX+10)             ; Increment attacker combo!
    ; Charge attacker Super Meter (+16, cap 100!)
    LD A, (IX+8)
    ADD A, 16
    CP 100
    JR C, .af_sm
    LD A, 100
.af_sm:
    LD (IX+8), A
    LD HL, HUD_DIRTY
    SET 1, (HL)             ; Refresh Combo & Super!
    LD A, 11                ; Bright Gold Hit Spark!
    LD (SP_COL), A
    ; Message depending on Punch (E=8), Kick (E=14), or Wave (E>=12)
    LD A, E
    CP 14
    LD A, 2                 ; "HEAVY KICK IMPACT!! KNOCKBACK + COMBO!"
    JR Z, .af_m
    LD A, 3                 ; "DIRECT STRIKE!! COMBO CHAIN BUILDING!"
.af_m:
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX

.af_dmg:
    ; Spawn Impact/Guard Spark halfway between IX and IY
    LD A, (IY+0)
    LD (SP_X), A
    LD A, (IY+1)
    ADD A, 6
    LD (SP_Y), A
    LD A, 8
    LD (SP_TMR), A

    ; Apply Knockback C in attacker's facing direction!
    LD A, (IX+3)
    OR A
    JR Z, .kb_r
    LD A, (IY+0)
    SUB C
    CP 24
    JR NC, .kb_s
    LD A, 24
    JR .kb_s
.kb_r:
    LD A, (IY+0)
    ADD A, C
    CP 216
    JR C, .kb_s
    LD A, 216
.kb_s:
    LD (IY+0), A

    ; Subtract Damage E from defender HP!
    LD HL, HUD_DIRTY
    SET 0, (HL)             ; Refresh Dual Life-Bars!
    LD A, (IY+7)
    SUB E
    JR Z, .ko_now
    JR C, .ko_now
    LD (IY+7), A
    RET
.ko_now:
    LD (IY+7), 0
    ; Determine who was KO'd!
    PUSH IY
    POP HL
    LD A, L
    OR A
    JP Z, P2_WINS_ROUND
    JP P1_WINS_ROUND

STEP_WAVES:
    ; Wave-vs-Wave mid-air clash!
    LD A, (W1 + 0)
    OR A
    JR Z, .sw1
    LD A, (W2 + 0)
    OR A
    JR Z, .sw1
    LD A, (W1 + 1)
    LD HL, W2 + 1
    SUB (HL)
    BIT 7, A
    JR Z, .wc_a
    NEG
.wc_a:
    CP 14
    JR NC, .sw1
    ; BOTH WAVES CANCEL IN MID-AIR WITH GOLD SPARK!
    XOR A
    LD (W1 + 0), A
    LD (W2 + 0), A
    LD A, (W1 + 1)
    LD (SP_X), A
    LD A, (W1 + 2)
    LD (SP_Y), A
    LD A, 11
    LD (SP_COL), A
    LD A, 10
    LD (SP_TMR), A
    LD A, 4
    CALL PLAY_SFX
    RET

.sw1:
    LD IX, P1
    LD IY, P2
    LD HL, W1
    CALL STEP_ONE_WAVE
    LD IX, P2
    LD IY, P1
    LD HL, W2
    CALL STEP_ONE_WAVE
    RET

; Step wave at HL (owner IX, target IY)
STEP_ONE_WAVE:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    INC HL                  ; +1: x
    LD A, (HL)
    INC HL
    INC HL                  ; +3: vx
    ADD A, (HL)
    DEC HL
    DEC HL                  ; +1: x
    CP 8
    JR C, .sow_off
    CP 240
    JR NC, .sow_off
    LD (HL), A
    ; Hit check vs defender IY (|wx - dy_x| < 14 && |wy - dy_y| < 22)
    SUB (IY+0)
    BIT 7, A
    JR Z, .sow_x
    NEG
.sow_x:
    CP 14
    JR NC, .sow_end
    INC HL                  ; +2: y
    LD A, (HL)
    SUB (IY+1)
    BIT 7, A
    JR Z, .sow_y
    NEG
.sow_y:
    CP 24
    JR NC, .sow_end
    ; WAVE HIT!!
    POP HL
    LD (HL), 0              ; deactivate wave
    INC HL
    INC HL
    INC HL
    INC HL                  ; +4: dmg
    LD E, (HL)
    LD C, 10                ; knockback 10px
    CALL APPLY_FIGHT_HIT
    RET
.sow_off:
    POP HL
    LD (HL), 0
    RET
.sow_end:
    POP HL
    RET

P1_WINS_ROUND:
    LD HL, P1 + 9
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, (P1 + 9)
    CP 2
    JR NC, .p1_ch
    LD A, 1                 ; ROUND_KO
    LD (FT_MODE), A
    LD A, 70
    LD (STATE_TMR), A
    LD A, 5                 ; "K.O.!! RYUJI WINS THE ROUND!! NEXT ROUND!"
    CALL SET_MSG_A
    RET
.p1_ch:
    LD A, 2                 ; MATCH_OVER
    LD (FT_MODE), A
    LD A, 7                 ; "CHAMPION!! RYUJI WINS THE MATCH! [R]REMATCH"
    CALL SET_MSG_A
    RET

P2_WINS_ROUND:
    LD HL, P2 + 9
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, (P2 + 9)
    CP 2
    JR NC, .p2_ch
    LD A, 1
    LD (FT_MODE), A
    LD A, 70
    LD (STATE_TMR), A
    LD A, 6                 ; "K.O.!! KAZE TAKES THE ROUND!! GET READY!"
    CALL SET_MSG_A
    RET
.p2_ch:
    LD A, 2
    LD (FT_MODE), A
    LD A, 8                 ; "DEFEAT!! KAZE WINS THE MATCH! PRESS [R]!"
    CALL SET_MSG_A
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    RET

; ============================================================================
; HARDWARE SPRITES (2-PART 16x32px FIGHTERS + WAVES + SPARK -> max_spr <= 4!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; 1) Impact / Guard Spark on top (priority 0!)
    LD A, (SP_TMR)
    OR A
    JR Z, .s_w1
    LD A, (SP_Y)
    LD (IY+0), A
    LD A, (SP_X)
    LD (IY+1), A
    LD (IY+2), 48           ; Pattern 12 (Impact Spark!)
    LD A, (SP_COL)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

.s_w1:
    ; 2) P1 HADOUKEN Wave
    LD A, (W1 + 0)
    OR A
    JR Z, .s_w2
    LD A, (W1 + 2)
    LD (IY+0), A
    LD A, (W1 + 1)
    LD (IY+1), A
    LD (IY+2), 44           ; Pattern 11 (Energy Wave!)
    LD A, (W1 + 5)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

.s_w2:
    ; 3) P2 Counter-Wave
    LD A, (W2 + 0)
    OR A
    JR Z, .s_p1
    LD A, (W2 + 2)
    LD (IY+0), A
    LD A, (W2 + 1)
    LD (IY+1), A
    LD (IY+2), 44
    LD A, (W2 + 5)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

.s_p1:
    ; 4) P1 RYUJI (Upper = Bright White 15, Lower = Crimson 8!)
    LD IX, P1
    LD B, 15                ; Upper color
    LD C, 8                 ; Lower color
    CALL EMIT_FIGHTER_SPR

    ; 5) P2 KAZE (Upper = Bright Cyan 7, Lower = Cobalt 5!)
    LD IX, P2
    LD B, 7
    LD C, 5
    CALL EMIT_FIGHTER_SPR

    LD (IY+0), $D0
    RET

; Emit 2 stacked 16x16 sprites (Upper + Lower) for fighter IX (B=upper col, C=lower col) -> IY!
EMIT_FIGHTER_SPR:
    ; Upper body Y (shifts +6px down if Crouching!)
    LD A, (IX+4)
    CP 6
    LD A, (IX+1)
    JR NZ, .ef_uy
    ADD A, 6
.ef_uy:
    LD (IY+0), A
    LD A, (IX+0)
    LD (IY+1), A
    ; Select upper pattern: IDLE (0/4), PUNCH/WAVE (8/12), GUARD/HURT (16/20)
    LD A, (IX+4)
    CP 1
    JR Z, .ef_up
    CP 3
    JR Z, .ef_up
    CP 4
    JR Z, .ef_ug
    CP 5
    JR Z, .ef_ug
    XOR A                   ; IDLE base 0
    JR .ef_uf
.ef_up:
    LD A, 8                 ; PUNCH/WAVE base 8
    JR .ef_uf
.ef_ug:
    LD A, 16                ; GUARD/HURT base 16
.ef_uf:
    LD D, A
    LD A, (IX+3)            ; face (0=right, 1=left -> +4)
    OR A
    JR Z, .ef_us
    LD A, D
    ADD A, 4
    LD D, A
.ef_us:
    LD (IY+2), D
    ; Hit-flash turns upper Bright White/Gold!
    LD A, (IX+12)
    OR A
    JR Z, .ef_uc
    AND 2
    JR Z, .ef_uc
    LD B, 11                ; Flash Bright Gold on hit!
.ef_uc:
    LD (IY+3), B
    LD DE, 4
    ADD IY, DE

    ; Lower body sprite (Y = IX.y + 16)
    LD A, (IX+1)
    ADD A, 16
    LD (IY+0), A
    LD A, (IX+0)
    LD (IY+1), A
    ; Select lower pattern: CROUCH/AIR (40), KICK (32/36), STANCE (24/28)
    LD A, (IX+4)
    CP 6
    JR Z, .ef_lc
    LD A, (IX+1)
    CP GROUND_Y
    JR C, .ef_lc            ; Jumping pose!
    LD A, (IX+4)
    CP 2
    JR Z, .ef_lk
    LD A, 24                ; STANCE base 24
    JR .ef_lf
.ef_lk:
    LD A, 32                ; KICK base 32
.ef_lf:
    LD D, A
    LD A, (IX+3)
    OR A
    JR Z, .ef_ls
    LD A, D
    ADD A, 4
    LD D, A
.ef_ls:
    LD (IY+2), D
    JR .ef_lcol
.ef_lc:
    LD (IY+2), 40           ; Pattern 10 (Crouch / Jump!)
.ef_lcol:
    LD (IY+3), C
    LD DE, 4
    ADD IY, DE
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

; ============================================================================
; ULTRA-FAST DIRTY-ONLY DUAL LIFE-BAR HUD STREAMER (1 ROW MAX/FRAME!)
; ============================================================================
RENDER_HUD_DIRTY:
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .do_r17
    BIT 1, (HL)
    JP NZ, .do_r18
    BIT 2, (HL)
    JP NZ, .do_r20
    RET

.do_r17:
    RES 0, (HL)
    ; "RYUJI [##########]  99  [##########] KAZE                 "
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    ; P1 10-segment HP bar at LINE_STR+7..16 (1 bar per 10 HP)
    LD A, (P1 + 7)
    CALL DIV10_CEIL
    LD HL, LINE_STR + 7
    CALL FILL_HPBAR10
    ; Timer at LINE_STR+20..21
    LD A, (TIMER_SEC)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 20
    CALL FMT2_TO_DE
    ; P2 10-segment HP bar at LINE_STR+25..34
    LD A, (P2 + 7)
    CALL DIV10_CEIL
    LD HL, LINE_STR + 25
    CALL FILL_HPBAR10
    LD HL, LINE_STR
    LD A, 48
    JP STREAM_STR4_PGT2

.do_r18:
    RES 1, (HL)
    ; "WINS:0/2  COMBO:00  SUPER:000%  RND:1  KAZE WINS:0/2      "
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    LD A, (P1 + 9)
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (P1 + 10)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 16
    CALL FMT2_TO_DE
    LD A, (P1 + 8)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 26
    CALL FMT3_TO_DE
    LD A, (ROUND_NUM)
    ADD A, '0'
    LD (LINE_STR + 36), A
    LD A, (P2 + 9)
    ADD A, '0'
    LD (LINE_STR + 49), A
    LD HL, LINE_STR
    LD A, 80
    JP STREAM_STR4_PGT2

.do_r20:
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
    LD A, 112
    JP STREAM_STR4_PGT2

; Return ceil(A / 10) in C (0..10)
DIV10_CEIL:
    OR A
    LD C, 0
    RET Z
    ADD A, 9
.d10:
    CP 10
    RET C
    SUB 10
    INC C
    JR .d10

FILL_HPBAR10:
    LD B, 10
.fh_l:
    LD A, C
    OR A
    JR Z, .fh_d
    LD (HL), '#'
    DEC C
    JR .fh_n
.fh_d:
    LD (HL), '-'
.fh_n:
    INC HL
    DJNZ .fh_l
    RET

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
    LD (K_WAVE), A          ; SPACE -> HADOUKEN Wave!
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
    ; Row 5: bit 7 = Z (Punch), bit 5 = X (Kick)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_PUNCH), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_KICK), A
.r3c:
    ; Row 3: bit 0 = C (HADOUKEN Wave!)
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_WAVE), A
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
    LD (K_PUNCH), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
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
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_wv
    CP 4
    JR Z, .s_ht
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $48
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_wv:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $30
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
.s_ht:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 20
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

TPL_R17:    DB "RYUJI [##########]  99  [##########] KAZE                 ", 0
TPL_R18:    DB "WINS:0/2  COMBO:00  SUPER:000%  RND:1  KAZE WINS:0/2      ", 0
STR_CTRL:   DB "L/R:WALK/GRD U:JMP D:CRH [Z]PNCH [X]KICK [C]WAVE [R]NEW   ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8
M_0:        DB "ROUND FIGHT!! [Z]PUNCH [X]KICK [C/SPC]HADOUKEN WAVE!!     ", 0
M_1:        DB "HADOUKEN!! CYAN ENERGY WAVE SURGING ACROSS THE DOJO!!     ", 0
M_2:        DB "HEAVY ROUNDHOUSE KICK!! CRUSHING IMPACT & KNOCKBACK!!     ", 0
M_3:        DB "DIRECT STRIKE!! COMBO CHAIN & SUPER METER RISING!!        ", 0
M_4:        DB "GUARDED!! BLOCKED INCOMING STRIKE WITH MINIMAL CHIP!!     ", 0
M_5:        DB "K.O.!! RYUJI WINS THE ROUND!! PREPARE FOR NEXT ROUND!!    ", 0
M_6:        DB "K.O.!! KAZE TAKES THE ROUND!! FIGHT BACK NEXT ROUND!!     ", 0
M_7:        DB "CHAMPION!! RYUJI WINS THE DOJO MATCH!! PRESS [R] REMATCH! ", 0
M_8:        DB "DEFEAT!! KAZE CLAIMS VICTORY!! PRESS [R] FOR REMATCH!     ", 0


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
DATA_PGT:
    INCBIN "build/wave6_assets/ft_pgt.bin"
DATA_PCT:
    INCBIN "build/wave6_assets/ft_pct.bin"
DATA_PGT2:
    INCBIN "build/wave6_assets/ft_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave6_assets/ft_pct2.bin"
DATA_SGT:
    INCBIN "build/wave6_assets/ft_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave6_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave6_assets/font4x8_r.bin"
