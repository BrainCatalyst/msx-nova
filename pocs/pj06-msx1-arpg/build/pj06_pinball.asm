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

RAM_PNT     EQU $C000       ; 768B

V_FRAME     EQU $C400
G_MODE      EQU $C402       ; 0=TITLE, 1=PLUNGE, 2=PLAY, 3=GAMEOVER
G_BALLS     EQU $C403       ; remaining balls (starts 3)
G_MULT      EQU $C404       ; score multiplier (1..4)
G_SCORE     EQU $C406       ; 2B
G_HISCORE   EQU $C408       ; 2B

; 8.8 Fixed-Point Ball State (little-endian: LO then HI)
BX_LO       EQU $C410
BX_HI       EQU $C411       ; 8..167
BY_LO       EQU $C412
BY_HI       EQU $C413       ; 8..188
VX_LO       EQU $C414
VX_HI       EQU $C415       ; signed 8.8
VY_LO       EQU $C416
VY_HI       EQU $C417       ; signed 8.8
OLD_BX      EQU $C418       ; 2B
OLD_BY      EQU $C41A       ; 2B

PLUNGE_PWR  EQU $C41C       ; 0..64 spring charge
PLUNGE_HELD EQU $C41D

FLIP_L      EQU $C420       ; 0=DOWN, 1=UP
FLIP_R      EQU $C421       ; 0=DOWN, 1=UP
FLIP_L_RISE EQU $C422       ; 6-frame active kick impulse window on rising edge!
FLIP_R_RISE EQU $C423
PREV_FL     EQU $C424
PREV_FR     EQU $C425

BMP_LIT     EQU $C428       ; 3B bumper flash timers (0..10)
DROP_ST     EQU $C42C       ; 3B drop targets (1=UP, 0=DOWN)
LANE_ST     EQU $C430       ; 3B top A/B/C rollover lanes (0=unlit, 1=lit)
BUMP_CD     EQU $C434       ; short anti-retrigger cooldown
NUDGE_CD    EQU $C435

G_DIRTY     EQU $C438
SFX_TMR     EQU $C439
SFX_TYPE    EQU $C43A

K_L         EQU $C440
K_R         EQU $C441
K_U         EQU $C442
K_A         EQU $C443       ; SPACE (Plunger)
K_ESC       EQU $C444
OLD_A       EQU $C445
OLD_ESC     EQU $C446
TMP_0       EQU $C450
TMP_1       EQU $C451
NUM_STR     EQU $C460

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites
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
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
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
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 32
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $60
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_PIN_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.nd:
    CALL READ_INPUTS
    LD A, (K_ESC)
    LD HL, OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .dp
    CALL ENTER_TITLE
    JR .sn
.dp:
    LD A, (G_MODE)
    OR A
    JR Z, .mt
    CP 1
    JR Z, .ml
    CP 2
    JR Z, .mp
    CALL OVER_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.ml:
    CALL PLUNGE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_BALLS), A
    LD A, 1
    LD (G_MULT), A
    CALL RESET_TARGETS
    CALL RESET_BALL_SHOOTER
    XOR A
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_BALLS), A
    LD A, 1
    LD (G_MULT), A
    CALL RESET_TARGETS
    CALL RESET_BALL_SHOOTER
    RET

RESET_TARGETS:
    LD A, 1
    LD (DROP_ST), A
    LD (DROP_ST + 1), A
    LD (DROP_ST + 2), A
    XOR A
    LD (LANE_ST), A
    LD (LANE_ST + 1), A
    LD (LANE_ST + 2), A
    LD (BMP_LIT), A
    LD (BMP_LIT + 1), A
    LD (BMP_LIT + 2), A
    RET

RESET_BALL_SHOOTER:
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    LD HL, 161 * 256        ; X = 161 (centered inside shooter lane col 20!)
    LD (BX_LO), HL
    LD HL, 169 * 256        ; Y = 169 (resting on plunger spring!)
    LD (BY_LO), HL
    LD HL, 0
    LD (VX_LO), HL
    LD (VY_LO), HL
    XOR A
    LD (PLUNGE_PWR), A
    LD (PLUNGE_HELD), A
    LD (FLIP_L), A
    LD (FLIP_R), A
    LD (FLIP_L_RISE), A
    LD (FLIP_R_RISE), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_GAME
    RET

OVER_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_GAME
    RET

; ============================================================================
; SPRING PLUNGER LAUNCH (HOLD SPACE TO CHARGE -> RELEASE TO FIRE!)
; ============================================================================
PLUNGE_UPDATE:
    CALL UPDATE_FLIPPERS
    LD A, (K_A)
    OR A
    JR Z, .pl_rel
    LD A, 1
    LD (PLUNGE_HELD), A
    LD A, (PLUNGE_PWR)
    CP 64
    JR NC, .pl_c
    ADD A, 2
    LD (PLUNGE_PWR), A
    LD A, 1
    LD (G_DIRTY), A
.pl_c:
    RET
.pl_rel:
    LD A, (PLUNGE_HELD)
    OR A
    RET Z
    ; LAUNCH BALL UP SHOOTER LANE! VY = -($0220 + PLUNGE_PWR * 4)
    XOR A
    LD (PLUNGE_HELD), A
    LD A, (PLUNGE_PWR)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL              ; *4 (0..256)
    LD DE, $0290            ; brisk spring launch 2.56..3.56 px/substep!
    ADD HL, DE
    ; Negate HL -> VY
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
    LD (VY_LO), HL
    LD HL, 0
    LD (VX_LO), HL
    XOR A
    LD (PLUNGE_PWR), A
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET

; ============================================================================
; FLIPPERS STATE & RISING-EDGE IMPULSE WINDOW
; ============================================================================
UPDATE_FLIPPERS:
    ; Left Flipper
    LD A, (K_L)
    LD B, A
    LD A, (PREV_FL)
    CP B
    JR Z, .ufl_s
    LD A, B
    LD (PREV_FL), A
    LD (FLIP_L), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, B
    OR A
    JR Z, .ufl_s
    LD A, 7                 ; 7-frame active upward kick window!
    LD (FLIP_L_RISE), A
    LD A, 1
    CALL PLAY_SFX
.ufl_s:
    LD A, (FLIP_L_RISE)
    OR A
    JR Z, .ufr
    DEC A
    LD (FLIP_L_RISE), A

.ufr:
    ; Right Flipper
    LD A, (K_R)
    LD B, A
    LD A, (PREV_FR)
    CP B
    JR Z, .ufr_s
    LD A, B
    LD (PREV_FR), A
    LD (FLIP_R), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, B
    OR A
    JR Z, .ufr_s
    LD A, 7
    LD (FLIP_R_RISE), A
    LD A, 1
    CALL PLAY_SFX
.ufr_s:
    LD A, (FLIP_R_RISE)
    OR A
    RET Z
    DEC A
    LD (FLIP_R_RISE), A
    RET

; ============================================================================
; MAIN PLAY LOOP (2 SUB-STEPS/FRAME TRUE 8.8 FIXED-POINT PINBALL PHYSICS!)
; ============================================================================
PLAY_UPDATE:
    CALL UPDATE_FLIPPERS

    ; Decay bumper flash timers
    LD HL, BMP_LIT
    LD B, 3
.bl_lp:
    LD A, (HL)
    OR A
    JR Z, .bl_n
    DEC (HL)
    JR NZ, .bl_n
    LD A, 1
    LD (G_DIRTY), A
.bl_n:
    INC HL
    DJNZ .bl_lp

    LD A, (BUMP_CD)
    OR A
    JR Z, .ndg
    DEC A
    LD (BUMP_CD), A
.ndg:
    LD A, (NUDGE_CD)
    OR A
    JR Z, .ndg_k
    DEC A
    LD (NUDGE_CD), A
    JR .sub_go
.ndg_k:
    LD A, (K_U)
    OR A
    JR Z, .sub_go
    ; Gentle Table Nudge!
    LD A, 25
    LD (NUDGE_CD), A
    LD HL, (VY_LO)
    LD DE, -$00C0
    ADD HL, DE
    LD (VY_LO), HL

.sub_go:
    CALL PHYSICS_SUBSTEP
    LD A, (G_MODE)
    CP 2
    RET NZ
    CALL PHYSICS_SUBSTEP
    RET

PHYSICS_SUBSTEP:
    ; 1) Apply Table Slope Gravity: VY += 5 (0.0195 px/substep -> realistic pinball roll!)
    LD HL, (VY_LO)
    LD DE, 5
    ADD HL, DE
    CALL CLAMP_VEL_HL
    LD (VY_LO), HL
    LD HL, (VX_LO)
    CALL CLAMP_VEL_HL
    LD (VX_LO), HL

    ; 2) X-Axis Sweep + Collision
    LD HL, (BX_LO)
    LD (OLD_BX), HL
    LD DE, (VX_LO)
    ADD HL, DE
    LD (BX_LO), HL
    CALL CHECK_WALL_COL
    OR A
    JR Z, .sub_y
    CP 2
    JP NC, HANDLE_SLOPE_A
    ; Solid X wall bounce -> restore X & flip VX with slight damping!
    LD HL, (OLD_BX)
    LD (BX_LO), HL
    LD HL, (VX_LO)
    CALL NEG_DAMP_HL
    LD (VX_LO), HL

.sub_y:
    ; 3) Y-Axis Sweep + Collision
    LD HL, (BY_LO)
    LD (OLD_BY), HL
    LD DE, (VY_LO)
    ADD HL, DE
    LD (BY_LO), HL
    CALL CHECK_WALL_COL
    OR A
    JR Z, .sub_obj
    CP 2
    JP NC, HANDLE_SLOPE_A
    ; Solid Y wall bounce -> restore Y & flip VY with slight damping!
    LD HL, (OLD_BY)
    LD (BY_LO), HL
    LD HL, (VY_LO)
    CALL NEG_DAMP_HL
    LD (VY_LO), HL

.sub_obj:
    CALL CHECK_BUMPERS
    CALL CHECK_TARGETS_LANES
    CALL CHECK_FLIPPERS
    ; If weak launch fell back onto shooter spring (BX>=158, BY>=168, VY>=0) -> return to PLUNGE!
    LD A, (BX_HI)
    CP 158
    JR C, .chk_drn
    LD A, (BY_HI)
    CP 168
    JR C, .chk_drn
    LD A, (VY_HI)
    BIT 7, A
    JR NZ, .chk_drn
    CALL RESET_BALL_SHOOTER
    RET
.chk_drn:
    ; Check Drain at bottom (BY_HI >= 184)
    LD A, (BY_HI)
    CP 184
    RET C
    ; Ball Drained!
    LD A, 5
    CALL PLAY_SFX
    LD HL, G_BALLS
    DEC (HL)
    JR Z, .dr_ov
    CALL RESET_BALL_SHOOTER
    RET
.dr_ov:
    LD A, 3
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; Clamp signed 16-bit velocity HL to [-$0380 .. +$0380]
CLAMP_VEL_HL:
    BIT 7, H
    JR NZ, .cv_neg
    LD A, H
    CP 4
    RET C
    LD HL, $0380
    RET
.cv_neg:
    LD A, H
    CP $FC
    RET NC
    LD HL, -$0380
    RET

; Negate signed HL with ~7/8 restitution (HL = -(HL - HL/8))
NEG_DAMP_HL:
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
    ; Subtract 1/8 toward zero if |H| >= 1
    LD A, H
    OR A
    RET Z
    BIT 7, A
    JR Z, .nd_p
    LD DE, $0018
    ADD HL, DE
    RET
.nd_p:
    LD DE, -$0018
    ADD HL, DE
    RET

; Check 4 corners of 6x6 ball [BX_HI..BX_HI+5] x [BY_HI..BY_HI+5] against 22x24 PIN_COL!
CHECK_WALL_COL:
    LD A, (BX_HI)
    LD B, A
    LD A, (BY_HI)
    LD C, A
    CALL PROBE_COL_BC
    OR A
    RET NZ
    LD A, (BX_HI)
    ADD A, 5
    LD B, A
    LD A, (BY_HI)
    LD C, A
    CALL PROBE_COL_BC
    OR A
    RET NZ
    LD A, (BX_HI)
    LD B, A
    LD A, (BY_HI)
    ADD A, 5
    LD C, A
    CALL PROBE_COL_BC
    OR A
    RET NZ
    LD A, (BX_HI)
    ADD A, 5
    LD B, A
    LD A, (BY_HI)
    ADD A, 5
    LD C, A
    CALL PROBE_COL_BC
    RET

PROBE_COL_BC:
    ; tx = B >> 3 (0..21), ty = C >> 3 (0..23)
    LD A, C
    SRL A
    SRL A
    SRL A
    CP 24
    JR NC, .pc_0
    LD E, A
    LD A, B
    SRL A
    SRL A
    SRL A
    CP 22
    JR NC, .pc_1
    ; offset = ty * 22 + tx (22 = 16 + 4 + 2)
    LD L, E
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L                 ; DE = *2
    ADD HL, HL              ; *4
    PUSH HL
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    POP BC
    ADD HL, BC              ; *20
    ADD HL, DE              ; *22
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_TABLE + 528 ; PIN_COL starts right after 528B tile map!
    ADD HL, DE
    LD A, (HL)
    CP 6                    ; ONE-WAY GATE at top of shooter lane!
    RET NZ
    ; Allow moving LEFT (VX < 0), block moving RIGHT (VX >= 0)!
    LD A, (VX_HI)
    BIT 7, A
    JR NZ, .pc_0
    LD A, 1
    RET
.pc_1:
    LD A, 1
    RET
.pc_0:
    XOR A
    RET

; Handle angled slopes (A = 2:TL arch, 3:TR arch, 4:BL funnel/slingshot, 5:BR funnel/slingshot)
HANDLE_SLOPE_A:
    CP 2
    JR Z, .hs_tl
    CP 3
    JR Z, .hs_tr
    CP 4
    JR Z, .hs_bl
    ; 5 = BR funnel / right slingshot -> deflect LEFT/UP-LEFT!
    LD HL, (OLD_BX)
    LD (BX_LO), HL
    LD HL, (OLD_BY)
    LD (BY_LO), HL
    LD A, (BY_HI)
    CP 144                  ; Above row 18 = Active Cyan Slingshot Kicker!
    JR NC, .hs_br_f
    LD HL, -$0220
    LD (VX_LO), HL
    LD HL, -$01C0
    LD (VY_LO), HL
    LD DE, 50
    CALL ADD_SCORE_MULT
    LD A, 2
    CALL PLAY_SFX
    RET
.hs_br_f:
    ; Lower funnel rail -> smoothly guide ball down-left onto Right Flipper!
    LD HL, -$0100
    LD (VX_LO), HL
    LD HL, $00B0
    LD (VY_LO), HL
    RET

.hs_tl:
    ; Top-left curved arch -> deflect down-right!
    LD HL, (OLD_BX)
    LD (BX_LO), HL
    LD HL, (OLD_BY)
    LD (BY_LO), HL
    LD HL, $01B0
    LD (VX_LO), HL
    LD HL, $00D0
    LD (VY_LO), HL
    RET

.hs_tr:
    ; Top-right curved arch -> smoothly sweep shooter-lane ball LEFT through 16px one-way gate!
    LD HL, 158 * 256
    LD (BX_LO), HL
    LD HL, 16 * 256
    LD (BY_LO), HL
    LD HL, -$0280
    LD (VX_LO), HL
    LD HL, $0020
    LD (VY_LO), HL
    RET

.hs_bl:
    ; BL funnel / left slingshot -> deflect RIGHT/UP-RIGHT!
    LD HL, (OLD_BX)
    LD (BX_LO), HL
    LD HL, (OLD_BY)
    LD (BY_LO), HL
    LD A, (BY_HI)
    CP 144
    JR NC, .hs_bl_f
    LD HL, $0220
    LD (VX_LO), HL
    LD HL, -$01C0
    LD (VY_LO), HL
    LD DE, 50
    CALL ADD_SCORE_MULT
    LD A, 2
    CALL PLAY_SFX
    RET
.hs_bl_f:
    LD HL, $0100
    LD (VX_LO), HL
    LD HL, $00B0
    LD (VY_LO), HL
    RET

; ============================================================================
; 3 CIRCULAR POP BUMPERS + DROP TARGETS + ROLLOVER LANES + DUAL FLIPPERS!
; ============================================================================
CHECK_BUMPERS:
    LD A, (BUMP_CD)
    OR A
    RET NZ
    LD IX, BUMPER_POS_TBL
    LD HL, BMP_LIT
    LD B, 3
.cb_lp:
    PUSH BC
    PUSH HL
    ; dx = (BX_HI+3) - cx, dy = (BY_HI+3) - cy
    LD A, (BX_HI)
    ADD A, 3
    SUB (IX+0)
    LD D, A                 ; signed dx
    JR NC, .dxp
    NEG
.dxp:
    CP 12
    JR NC, .cb_nx
    LD A, (BY_HI)
    ADD A, 3
    SUB (IX+1)
    LD E, A                 ; signed dy
    JR NC, .dyp
    NEG
.dyp:
    CP 12
    JR NC, .cb_nx
    ; POP BUMPER HIT!! Dynamic radial kick (breaks any vertical loop using V_FRAME parity!)
    POP HL
    LD (HL), 12             ; Flash White for 12 frames!
    POP BC
    LD A, 7
    LD (BUMP_CD), A
    LD A, D
    BIT 7, A
    JR Z, .bdx_a
    NEG
.bdx_a:
    CP 4
    JR NC, .bdx_s
    LD A, (V_FRAME)
    AND 1
    LD HL, -$0260
    JR Z, .bk_x
    LD HL, $0200
    JR .bk_x
.bdx_s:
    BIT 7, D
    LD HL, $0220
    JR Z, .bk_x
    LD HL, -$0250
.bk_x:
    LD (VX_LO), HL
    BIT 7, E
    LD HL, $01D0
    JR Z, .bk_y
    LD HL, -$0190
.bk_y:
    LD (VY_LO), HL
    LD DE, 100
    CALL ADD_SCORE_MULT
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.cb_nx:
    POP HL
    INC HL
    INC IX
    INC IX
    POP BC
    DJNZ .cb_lp
    RET

CHECK_TARGETS_LANES:
    ; 1) 3 Top Rollover Lanes A/B/C (Y = 18..28, X in [40..55], [64..79], [88..103])
    LD A, (BY_HI)
    CP 16
    JR C, .ctl_dr
    CP 30
    JR NC, .ctl_dr
    LD A, (BX_HI)
    CP 40
    JR C, .ctl_dr
    CP 56
    LD B, 0
    JR C, .hit_ln
    CP 64
    JR C, .ctl_dr
    CP 80
    LD B, 1
    JR C, .hit_ln
    CP 88
    JR C, .ctl_dr
    CP 104
    JR NC, .ctl_dr
    LD B, 2
.hit_ln:
    LD E, B
    LD D, 0
    LD HL, LANE_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .ctl_dr
    LD (HL), 1
    LD DE, 50
    CALL ADD_SCORE_MULT
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    ; All 3 lanes lit -> MULT++ (up to 4X) + 300pt + reset lanes!
    LD A, (LANE_ST)
    LD B, A
    LD A, (LANE_ST + 1)
    AND B
    LD B, A
    LD A, (LANE_ST + 2)
    AND B
    JR Z, .ctl_dr
    XOR A
    LD (LANE_ST), A
    LD (LANE_ST + 1), A
    LD (LANE_ST + 2), A
    LD A, (G_MULT)
    CP 4
    JR NC, .hl_sc
    INC A
    LD (G_MULT), A
.hl_sc:
    LD DE, 300
    CALL ADD_SCORE_MULT
    LD A, 4
    CALL PLAY_SFX

.ctl_dr:
    ; 2) Left Bank of 3 Emerald Drop Targets (X = 12..24, Y = 78..88, 94..104, 110..120)
    LD A, (BX_HI)
    CP 10
    RET C
    CP 25
    RET NC
    LD A, (BY_HI)
    CP 76
    RET C
    CP 90
    LD B, 0
    JR C, .hit_dr
    CP 92
    RET C
    CP 106
    LD B, 1
    JR C, .hit_dr
    CP 108
    RET C
    CP 122
    RET NC
    LD B, 2
.hit_dr:
    LD E, B
    LD D, 0
    LD HL, DROP_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD (HL), 0
    LD HL, $0220            ; Bounce cleanly right off drop target!
    LD (VX_LO), HL
    LD DE, 150
    CALL ADD_SCORE_MULT
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    ; All 3 drop targets down -> +500 BONUS & reset bank!
    LD A, (DROP_ST)
    LD B, A
    LD A, (DROP_ST + 1)
    OR B
    LD B, A
    LD A, (DROP_ST + 2)
    OR B
    RET NZ
    LD A, 1
    LD (DROP_ST), A
    LD (DROP_ST + 1), A
    LD (DROP_ST + 2), A
    LD DE, 500
    CALL ADD_SCORE_MULT
    LD A, 4
    CALL PLAY_SFX
    RET

CHECK_FLIPPERS:
    ; Left Flipper: X in [40..72], Y in [156..176]
    LD A, (BY_HI)
    CP 156
    RET C
    CP 176
    RET NC
    LD A, (BX_HI)
    ADD A, 3                ; ball center X
    CP 40
    JR C, .cf_r
    CP 73
    JR NC, .cf_r
    ; Compute Left Flipper blade Y at offset d = cx - 40 (0..32)
    SUB 40
    LD D, A                 ; d = 0..32
    SRL A
    SRL A                   ; d/4 = 0..8
    LD B, A
    LD A, (FLIP_L)
    OR A
    JR NZ, .cfl_u
    LD A, 162
    ADD A, B                ; Down slope: 162..170
    JR .cfl_chk
.cfl_u:
    LD A, 168
    SUB B                   ; Up slope: 168..160
.cfl_chk:
    LD C, A                 ; surface Y
    LD A, (BY_HI)
    ADD A, 5                ; ball bottom
    CP C
    RET C
    SUB C
    CP 10
    RET NC
    ; CONTACT WITH LEFT FLIPPER!!
    LD A, C
    SUB 6
    LD (BY_HI), A
    XOR A
    LD (BY_LO), A
    LD A, (FLIP_L_RISE)
    OR A
    JR NZ, .cfl_kick
    ; Resting/Held -> roll ball cleanly down toward tip (rightward)
    LD HL, $0120
    LD (VX_LO), HL
    LD HL, $0040
    LD (VY_LO), HL
    RET
.cfl_kick:
    ; Active Flip Kick! Aim angle based on strike offset D (0..32):
    ; Near pivot -> steep up-left/center, near tip -> sharp up-right cross shot!
    LD HL, -$0300           ; Strong upward velocity!
    LD (VY_LO), HL
    LD A, D
    SUB 12                  ; signed (-12..+20)
    ; Scale by 24 -> VX
    LD L, A
    LD H, 0
    BIT 7, A
    JR Z, .klp
    LD H, $FF
.klp:
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    LD (VX_LO), HL
    LD A, 2
    CALL PLAY_SFX
    RET

.cf_r:
    ; Right Flipper: X in [87..119]
    CP 87
    RET C
    CP 120
    RET NC
    ; d = 119 - cx (0..32, 0 at right pivot, 32 at left tip!)
    LD B, A
    LD A, 119
    SUB B
    LD D, A
    SRL A
    SRL A
    LD B, A
    LD A, (FLIP_R)
    OR A
    JR NZ, .cfr_u
    LD A, 162
    ADD A, B
    JR .cfr_chk
.cfr_u:
    LD A, 168
    SUB B
.cfr_chk:
    LD C, A
    LD A, (BY_HI)
    ADD A, 5
    CP C
    RET C
    SUB C
    CP 10
    RET NC
    ; CONTACT WITH RIGHT FLIPPER!!
    LD A, C
    SUB 6
    LD (BY_HI), A
    XOR A
    LD (BY_LO), A
    LD A, (FLIP_R_RISE)
    OR A
    JR NZ, .cfr_kick
    LD HL, -$0120
    LD (VX_LO), HL
    LD HL, $0040
    LD (VY_LO), HL
    RET
.cfr_kick:
    LD HL, -$0300
    LD (VY_LO), HL
    LD A, 12
    SUB D                   ; signed (-20..+12) -> near tip shoots sharp LEFT!
    LD L, A
    LD H, 0
    BIT 7, A
    JR Z, .krp
    LD H, $FF
.krp:
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (VX_LO), HL
    LD A, 2
    CALL PLAY_SFX
    RET

ADD_SCORE_MULT:
    LD A, (G_MULT)
    LD B, A
    LD HL, (G_SCORE)
.asm_lp:
    ADD HL, DE
    DJNZ .asm_lp
    LD (G_SCORE), HL
    LD DE, (G_HISCORE)
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    RET C
    LD (G_HISCORE), HL
    RET

; ============================================================================
; PINBALL TABLE + DYNAMIC BUMPERS/TARGETS/FLIPPERS + RIGHT HUD RENDERER
; ============================================================================
RENDER_PIN_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Copy static 22x24 table layout into cols 0..21 of RAM_PNT!
    LD HL, DATA_TABLE
    LD DE, RAM_PNT
    LD C, 24
.rt_y:
    PUSH BC
    LD BC, 22
    LDIR
    LD A, E
    ADD A, 10
    LD E, A
    JR NC, .rt_nc
    INC D
.rt_nc:
    POP BC
    DEC C
    JR NZ, .rt_y

    ; 2) Draw 3 Top Rollover Lanes A/B/C (row 2, cols 5, 8, 11)
    LD A, (LANE_ST)
    ADD A, 9
    LD (RAM_PNT + 2*32 + 5), A
    LD A, (LANE_ST + 1)
    ADD A, 9
    LD (RAM_PNT + 2*32 + 8), A
    LD A, (LANE_ST + 2)
    ADD A, 9
    LD (RAM_PNT + 2*32 + 11), A

    ; 3) Draw 3 Pop Bumpers (2x2 tiles each at (6,7), (12,7), (9,11))
    LD A, (BMP_LIT)
    OR A
    LD A, 192               ; Red Bumper
    JR Z, .b0
    LD A, 204               ; White Flash!
.b0:
    LD HL, RAM_PNT + 7*32 + 6
    CALL STAMP_2X2_HL

    LD A, (BMP_LIT + 1)
    OR A
    LD A, 196               ; Amber Bumper
    JR Z, .b1
    LD A, 204
.b1:
    LD HL, RAM_PNT + 7*32 + 12
    CALL STAMP_2X2_HL

    LD A, (BMP_LIT + 2)
    OR A
    LD A, 200               ; Cyan Bumper
    JR Z, .b2
    LD A, 204
.b2:
    LD HL, RAM_PNT + 11*32 + 9
    CALL STAMP_2X2_HL

    ; 4) Draw 3 Left-Bank Emerald Drop Targets (col 2, rows 10, 12, 14)
    LD A, (DROP_ST)
    OR A
    LD A, 12
    JR Z, .d0
    LD A, 11
.d0:
    LD (RAM_PNT + 10*32 + 2), A
    LD A, (DROP_ST + 1)
    OR A
    LD A, 12
    JR Z, .d1
    LD A, 11
.d1:
    LD (RAM_PNT + 12*32 + 2), A
    LD A, (DROP_ST + 2)
    OR A
    LD A, 12
    JR Z, .d2
    LD A, 11
.d2:
    LD (RAM_PNT + 14*32 + 2), A

    ; 5) Draw Dual Flippers (4x2 tiles each at cols 5..8 & 11..14, rows 20..21!)
    LD A, (FLIP_L)
    OR A
    LD A, 208               ; Left DOWN
    JR Z, .fl_s
    LD A, 216               ; Left UP!
.fl_s:
    LD HL, RAM_PNT + 20*32 + 5
    CALL STAMP_4X2_HL

    LD A, (FLIP_R)
    OR A
    LD A, 224               ; Right DOWN
    JR Z, .fr_s
    LD A, 232               ; Right UP!
.fr_s:
    LD HL, RAM_PNT + 20*32 + 11
    CALL STAMP_4X2_HL

    ; 6) Right Arcade Scoreboard & Power Gauge (cols 23..31)
    LD HL, STR_PIN
    LD B, 23
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_1UP
    LD B, 23
    LD C, 3
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC5
    LD HL, NUM_STR
    LD B, 23
    LD C, 4
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HI
    LD B, 23
    LD C, 6
    LD D, 96
    CALL PNT_STR
    LD HL, (G_HISCORE)
    CALL FMT_DEC5
    LD HL, NUM_STR
    LD B, 23
    LD C, 7
    LD D, 0
    CALL PNT_STR

    LD HL, STR_BAL
    LD B, 23
    LD C, 9
    LD D, 96
    CALL PNT_STR
    LD A, (G_BALLS)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 29
    LD C, 9
    LD D, 0
    CALL PNT_STR

    LD HL, STR_MLT
    LD B, 23
    LD C, 11
    LD D, 96
    CALL PNT_STR
    LD A, (G_MULT)
    ADD A, '0'
    LD (NUM_STR), A
    LD A, 'X'
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 11
    LD D, 0
    CALL PNT_STR

    ; Live Spring Plunger Power Gauge (rows 13..18, col 23..29)
    LD HL, STR_PWR
    LD B, 23
    LD C, 13
    LD D, 96
    CALL PNT_STR
    LD A, (PLUNGE_PWR)
    SRL A
    SRL A
    SRL A                   ; 0..8 filled bars!
    LD C, A
    LD B, 0
    LD HL, RAM_PNT + 14*32 + 23
.pw_lp:
    LD A, B
    CP C
    LD A, 16                ; Filled Amber bar
    JR C, .pw_w
    LD A, 17                ; Empty slot
.pw_w:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 8
    JR C, .pw_lp

    ; Controls Mini Legend
    LD HL, STR_C1
    LD B, 23
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD HL, STR_C2
    LD B, 23
    LD C, 18
    LD D, 96
    CALL PNT_STR
    LD HL, STR_C3
    LD B, 23
    LD C, 20
    LD D, 96
    CALL PNT_STR

    ; Mode Banners inside Table
    LD A, (G_MODE)
    OR A
    JR Z, .pm_t
    CP 3
    JR Z, .pm_o
    RET
.pm_t:
    LD HL, STR_START
    LD B, 3
    LD C, 15
    LD D, 0
    CALL PNT_STR
    RET
.pm_o:
    LD HL, STR_OVER
    LD B, 5
    LD C, 15
    LD D, 0
    CALL PNT_STR
    RET

STAMP_2X2_HL:
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    RET

STAMP_4X2_HL:
    LD B, 4
.s4_1:
    LD (HL), A
    INC A
    INC HL
    DJNZ .s4_1
    LD DE, 28
    ADD HL, DE
    LD B, 4
.s4_2:
    LD (HL), A
    INC A
    INC HL
    DJNZ .s4_2
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    LD A, (BY_HI)
    DEC A
    OUT (VDP_DATA), A
    LD A, (BX_HI)
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, 15                ; Bright Silver-White Pinball!
    OUT (VDP_DATA), A
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 4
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
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    ; Z (row 5 bit 7) = Left Flipper, X (row 5 bit 5) = Right Flipper!
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_L), A
.r5x:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_R), A
.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (K_ESC), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
     LD (K_R), A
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
    CP 4
    LD A, 18
    JR Z, .st
    CP 5
    LD A, 16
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
    JR Z, .s_bmp            ; Crisp Bumper Bell!
    CP 3
    JR Z, .s_tgt            ; Target chime
    CP 4
    JR Z, .s_bon            ; Bonus fanfare
    CP 5
    JR Z, .s_drn            ; Drain slide
    ; Flipper solenoid clack
    LD A, 0
    LD E, $B0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_bmp:
    LD A, 0
    LD E, $34
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_tgt:
    LD A, 0
    LD E, $48
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_bon:
    LD A, C
    ADD A, $18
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
.s_drn:
    LD A, 16
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $70
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.so:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

FMT_DEC5:
    LD IX, NUM_STR
    LD DE, 10000
    CALL .fd
    LD DE, 1000
    CALL .fd
    LD DE, 100
    CALL .fd
    LD DE, 10
    CALL .fd
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    RET
.fd:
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

; 3 Pop Bumper Centers (cx, cy): (6*8+8=56, 7*8+8=64), (12*8+8=104, 64), (9*8+8=80, 11*8+8=96)
BUMPER_POS_TBL:
    DB 56, 64
    DB 104, 64
    DB 80, 96

STR_PIN:        DB "PINBALL!", 0
STR_1UP:        DB "1UP", 0
STR_HI:         DB "HIGH", 0
STR_BAL:        DB "BALL", 0
STR_MLT:        DB "MULT", 0
STR_PWR:        DB "PLUNGER", 0
STR_C1:         DB "L/Z:L-FL", 0
STR_C2:         DB "R/X:R-FL", 0
STR_C3:         DB "SPC:SHOT", 0
STR_START:      DB "[SPACE] PLAY!", 0
STR_OVER:       DB "GAME OVER", 0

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
    INCBIN "build/wave1_assets/pin_pgt.bin"
DATA_PCT:
    INCBIN "build/wave1_assets/pin_pct.bin"
DATA_SGT:
    INCBIN "build/wave1_assets/pin_sgt.bin"
DATA_TABLE:
    INCBIN "build/wave1_assets/pin_table.bin"
