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
; RAM MEMORY MAP ($C000..$C7FF)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = Pool Table, rows 16..23 = HUD + Ball Tray)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

; 7 Pool Balls (12B each at $C500..$C553):
;   +0: active, +1: hw_col, +2: bg_tile, +3: is_hw
;   +4..5: x (8.8), +6..7: y (8.8), +8..9: vx (8.8), +10..11: vy (8.8)
BALL_CNT    EQU 7
BALL_SZ     EQU 12
BALL_TBL    EQU $C500

V_FRAME     EQU $C580
G_MODE      EQU $C581       ; 0=AIM, 1=POWER, 2=ROLLING, 3=RACK_CLEAR
AIM_ANG     EQU $C582       ; 0..31
SHOT_PWR    EQU $C583       ; 0..100
PWR_DIR     EQU $C584
SHOTS       EQU $C585
POCKETED    EQU $C586       ; 0..6
RACK_NUM    EQU $C587
SCORE       EQU $C588       ; 2B
ANY_MOVING  EQU $C58A
SCRATCH_FLG EQU $C58B

; Cue Ball Spin / English Controls!
SPIN_FB     EQU $C58C       ; signed (-2=DRW2, -1=DRW1, 0=CNTR, +1=PSH1, +2=PSH2)
SPIN_LR     EQU $C58D       ; signed (-2=L2, -1=L1, 0=0, +1=R1, +2=R2)
CUE_FB_ACT  EQU $C58E       ; live spin remaining until first ball impact!
CUE_LR_ACT  EQU $C58F       ; live curve/english spin remaining!
CUE_DIR_X   EQU $C590       ; signed unit cos32 (-64..+64) at strike!
CUE_DIR_Y   EQU $C591       ; signed unit sin32 (-64..+64) at strike!

MSG_ID      EQU $C592
BG_DIRTY    EQU $C593
BG_READY    EQU $C594
TRAY_DIRTY  EQU $C595       ; 1 = blit Row 19 Ball Color/Number Tray (32B OTIR!)
HUD_DIRTY   EQU $C596       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C597
HUD_JOB_OFF EQU $C598       ; 2B

SFX_TMR     EQU $C59A
SFX_TYPE    EQU $C59B

K_L         EQU $C59E
K_R         EQU $C59F
K_U         EQU $C5A0       ; Push / Follow spin (+)
K_D         EQU $C5A1       ; Draw / Backspin (-)
K_CL        EQU $C5A2       ; X = Left curve/english (-)
K_CR        EQU $C5A3       ; C = Right curve/english (+)
K_HIT       EQU $C5A4       ; Z / SPACE
K_RST       EQU $C5A5       ; R
OLD_U       EQU $C5A6
OLD_D       EQU $C5A7
OLD_CL      EQU $C5A8
OLD_CR      EQU $C5A9
OLD_HIT     EQU $C5AA
OLD_RST     EQU $C5AB

TMP_0       EQU $C5B0
TMP_1       EQU $C5B1
DVX         EQU $C5B2       ; 2B
DVY         EQU $C5B4       ; 2B
LINE_STR    EQU $C5C0       ; 64B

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

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM

    ; Upload 128B (16 tiles: divider + 6 Color Ball Icons + Empty Ring + Numbers 1..5,9) to Bank 2!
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

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_NEW_MATCH

; ============================================================================
; LOCKED 60.0 FPS ZERO-LAG MAIN LOOP (VBlank DI <= 10,500T STRICTLY!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 20B OTIR (~450T)
    LD A, (BG_READY)
    OR A
    JR Z, .vb_tray
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_INNER     ; 448B OTIR (~9,500T)
    JR .vb_done
.vb_tray:
    LD A, (TRAY_DIRTY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (TRAY_DIRTY), A
    CALL BLIT_BALL_TRAY     ; 32B OTIR (~680T) -> Updates Row 19 Color+Number Ball Tray!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)
.vb_done:
    EI

    CALL READ_INPUTS
    CALL POOL_UPDATE
    CALL ASSIGN_BALL_SPRITES
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

BLIT_PNT_INNER:
    LD HL, VRAM_PNT + 32
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 32
    LD C, VDP_DATA
    LD B, 0
    OTIR
    LD B, 192
    OTIR
    RET

BLIT_BALL_TRAY:
    LD HL, VRAM_PNT + 19*32
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 19*32
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET

; ============================================================================
; ONE-TIME BANK 2 CONSOLE + OFF-TABLE BALL TRAY SETUP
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
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    ; Row 19 = OFF-TABLE COLOR & NUMBER BALL TRAY (tiles 2..14!)
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT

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

STREAM_STR4_BOOT:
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
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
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
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l

; Build Row 19 Off-Table Ball Color + Number Tray in RAM_PNT + 19*32!
; Displays: [Ball1Icon][1]  [Ball2Icon][2]  [Ball3Icon][3]  [Ball4Icon][4]  [Ball5Icon][5]  [Ball9Icon][9]
UPDATE_BALL_TRAY_RAM:
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 0
    LDIR

    LD IX, BALL_TBL + BALL_SZ ; Start at Object Ball #1 (slot 1..6)
    LD HL, RAM_PNT + 19*32 + 4
    LD B, 6
    LD C, 0                 ; 0..5 -> icon tile (2+C), num tile (9+C)
.ut_l:
    LD A, (IX+0)
    OR A
    JR Z, .ut_off
    ; Active on table -> show bright Color Ball Icon + matching Number!
    LD A, C
    ADD A, 2
    LD (HL), A
    INC HL
    LD A, C
    ADD A, 9
    LD (HL), A
    JR .ut_n
.ut_off:
    ; Pocketed -> show dim empty ring (tile 8) + blank
    LD (HL), 8
    INC HL
    LD (HL), 0
.ut_n:
    INC HL
    INC HL
    INC HL                  ; 4-tile spacing across Row 19!
    LD DE, BALL_SZ
    ADD IX, DE
    INC C
    DJNZ .ut_l
    LD A, 1
    LD (TRAY_DIRTY), A
    RET

; ============================================================================
; INIT MATCH & RACK SETUP
; ============================================================================
INIT_NEW_MATCH:
    LD HL, 0
    LD (SCORE), HL
    LD A, 1
    LD (RACK_NUM), A
    JP SETUP_RACK

SETUP_RACK:
    CALL BUILD_TABLE_FRAME
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    EI

    LD HL, INIT_BALLS_DATA
    LD DE, BALL_TBL
    LD BC, BALL_CNT * BALL_SZ
    LDIR

    XOR A
    LD (G_MODE), A
    LD (AIM_ANG), A
    LD (SHOT_PWR), A
    LD (PWR_DIR), A
    LD (SHOTS), A
    LD (POCKETED), A
    LD (SCRATCH_FLG), A
    LD (SPIN_FB), A
    LD (SPIN_LR), A
    LD (CUE_FB_ACT), A
    LD (CUE_LR_ACT), A
    LD (MSG_ID), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A

    CALL UPDATE_BALL_TRAY_RAM
    CALL ASSIGN_BALL_SPRITES
    CALL RENDER_TABLE_BG
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

BUILD_TABLE_FRAME:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT
    LD B, 32
.rt: LD (HL), 1
     INC HL
     DJNZ .rt
    LD HL, RAM_PNT + 15*32
    LD B, 32
.rb: LD (HL), 1
     INC HL
     DJNZ .rb
    LD HL, RAM_PNT + 32
    LD DE, 31
    LD B, 14
.rs: LD (HL), 2
     ADD HL, DE
     LD (HL), 2
     INC HL
     DJNZ .rs
    LD A, 3
    LD (RAM_PNT + 0), A
    LD (RAM_PNT + 1), A
    LD (RAM_PNT + 15), A
    LD (RAM_PNT + 16), A
    LD (RAM_PNT + 30), A
    LD (RAM_PNT + 31), A
    LD (RAM_PNT + 15*32 + 0), A
    LD (RAM_PNT + 15*32 + 1), A
    LD (RAM_PNT + 15*32 + 15), A
    LD (RAM_PNT + 15*32 + 16), A
    LD (RAM_PNT + 15*32 + 30), A
    LD (RAM_PNT + 15*32 + 31), A
    LD (RAM_PNT + 32), A
    LD (RAM_PNT + 32 + 31), A
    LD (RAM_PNT + 14*32), A
    LD (RAM_PNT + 14*32 + 31), A
    LD A, 5
    LD (RAM_PNT + 8), A
    LD (RAM_PNT + 23), A
    LD (RAM_PNT + 15*32 + 8), A
    LD (RAM_PNT + 15*32 + 23), A
    LD A, 4
    LD (RAM_PNT + 7*32 + 8), A
    LD (RAM_PNT + 7*32 + 22), A
    RET

; ============================================================================
; BILLIARDS GAMEPLAY + FOLLOW/DRAW/CURVE SPIN PHYSICS
; ============================================================================
POOL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .pu_m
    CALL INIT_NEW_MATCH
    LD A, 1
    CALL PLAY_SFX
    RET

.pu_m:
    LD A, (G_MODE)
    OR A
    JR Z, .m_aim
    CP 1
    JP Z, POOL_POWER
    CP 2
    JP Z, POOL_PHYSICS
    ; MODE 3: RACK CLEAR -> [Z/SPACE] for next rack!
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    LD HL, RACK_NUM
    INC (HL)
    LD A, 2
    CALL PLAY_SFX
    JP SETUP_RACK

    ; --- MODE 0: 32-DIR AIM + PUSH/DRAW ([U/D]) + LEFT/RIGHT CURVE ([X/C]) ---
.m_aim:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .ma_sp
    LD A, (K_L)
    OR A
    JR Z, .ma_r
    LD A, (AIM_ANG)
    DEC A
    AND 31
    LD (AIM_ANG), A
    JR .ma_sp
.ma_r:
    LD A, (K_R)
    OR A
    JR Z, .ma_sp
    LD A, (AIM_ANG)
    INC A
    AND 31
    LD (AIM_ANG), A

.ma_sp:
    ; [UP] = Push / Follow spin (+1 up to +2)
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ma_dn
    LD A, (SPIN_FB)
    CP 2
    JR Z, .ma_dn
    INC A
    LD (SPIN_FB), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
.ma_dn:
    ; [DOWN] = Draw / Backspin (-1 down to -2)
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .ma_cl
    LD A, (SPIN_FB)
    CP -2 & $FF
    JR Z, .ma_cl
    DEC A
    LD (SPIN_FB), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
.ma_cl:
    ; [X] = Left Curve English (-1 down to -2)
    LD A, (K_CL)
    LD HL, OLD_CL
    CALL EDGE_KEY
    OR A
    JR Z, .ma_cr
    LD A, (SPIN_LR)
    CP -2 & $FF
    JR Z, .ma_cr
    DEC A
    LD (SPIN_LR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
.ma_cr:
    ; [C] = Right Curve English (+1 up to +2)
    LD A, (K_CR)
    LD HL, OLD_CR
    CALL EDGE_KEY
    OR A
    JR Z, .ma_h
    LD A, (SPIN_LR)
    CP 2
    JR Z, .ma_h
    INC A
    LD (SPIN_LR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX

.ma_h:
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (G_MODE), A
    XOR A
    LD (SHOT_PWR), A
    LD (PWR_DIR), A
    LD A, 1
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

    ; --- MODE 1: POWER GAUGE ---
POOL_POWER:
    LD A, (PWR_DIR)
    OR A
    JR NZ, .mp_d
    LD A, (SHOT_PWR)
    ADD A, 4
    CP 100
    JR C, .mp_s
    LD A, 100
    LD (SHOT_PWR), A
    LD A, 1
    LD (PWR_DIR), A
    JR .mp_u
.mp_d:
    LD A, (SHOT_PWR)
    SUB 4
    JR NC, .mp_s
    XOR A
    LD (SHOT_PWR), A
    LD (PWR_DIR), A
    JR .mp_u
.mp_s:
    LD (SHOT_PWR), A
.mp_u:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .mp_k
    LD HL, HUD_DIRTY
    SET 1, (HL)
.mp_k:
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    ; STRIKE CUE BALL WITH FULL FOLLOW/DRAW/CURVE ENGLISH!!
    LD A, (SHOT_PWR)
    CP 16
    JR NC, .sk_p
    LD A, 16
.sk_p:
    SRL A
    SRL A
    SRL A
    ADD A, 3                ; smooth pro speed (5..15)
    LD B, A
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    LD HL, COS32_TBL
    ADD HL, DE
    LD A, (HL)
    LD (CUE_DIR_X), A       ; Save shot heading cos32 for Follow/Draw/Curve!
    PUSH BC
    CALL MUL_S8_U8
    LD (BALL_TBL + 8), HL
    POP BC
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    LD HL, SIN32_TBL
    ADD HL, DE
    LD A, (HL)
    LD (CUE_DIR_Y), A       ; Save shot heading sin32!
    CALL MUL_S8_U8
    LD (BALL_TBL + 10), HL

    ; Arm live cue ball spin!
    LD A, (SPIN_FB)
    LD (CUE_FB_ACT), A
    LD A, (SPIN_LR)
    LD (CUE_LR_ACT), A

    LD HL, SHOTS
    INC (HL)
    XOR A
    LD (SCRATCH_FLG), A
    LD A, 2                 ; ROLLING!
    LD (G_MODE), A
    LD A, 2
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; 2D RIGID-BODY + LOW-FRICTION CLOTH + CURVE / FOLLOW / DRAW PHYSICS!
; ============================================================================
POOL_PHYSICS:
    ; 0) Apply Live Curve / Masse English (CUE_LR_ACT) to Cue Ball in flight!
    ;    Perpendicular normal to (CUE_DIR_X, CUE_DIR_Y) is (-CUE_DIR_Y, +CUE_DIR_X)!
    LD A, (CUE_LR_ACT)
    OR A
    JR Z, .pp_start
    LD A, (BALL_TBL + 0)
    OR A
    JR Z, .pp_start
    LD A, (V_FRAME)
    AND 3                   ; Apply smooth curve impulse every 4 frames!
    JR NZ, .pp_start
    ; Compute perpendicular kick scaled by CUE_LR_ACT (-2..+2)!
    ; If CUE_LR_ACT > 0 (Right curve): vx += (-CUE_DIR_Y >> 2), vy += (+CUE_DIR_X >> 2)
    ; Multiply by |CUE_LR_ACT| (1 or 2)
    LD A, (CUE_LR_ACT)
    BIT 7, A
    JR NZ, .cv_neg
    LD B, A                 ; 1 or 2 (Right curve)
    LD A, (CUE_DIR_Y)
    NEG                     ; -dy
    SRA A
    SRA A                   ; -dy/4 (-16..+16)
    PUSH BC
    CALL MUL_S8_U8          ; HL = (-dy/4) * |LR|
    LD DE, (BALL_TBL + 8)
    ADD HL, DE
    LD (BALL_TBL + 8), HL
    POP BC
    LD A, (CUE_DIR_X)
    SRA A
    SRA A
    CALL MUL_S8_U8
    LD DE, (BALL_TBL + 10)
    ADD HL, DE
    LD (BALL_TBL + 10), HL
    JR .pp_start
.cv_neg:
    NEG
    LD B, A                 ; 1 or 2 (Left curve -> opposite normal!)
    LD A, (CUE_DIR_Y)
    SRA A
    SRA A
    PUSH BC
    CALL MUL_S8_U8
    LD DE, (BALL_TBL + 8)
    ADD HL, DE
    LD (BALL_TBL + 8), HL
    POP BC
    LD A, (CUE_DIR_X)
    NEG
    SRA A
    SRA A
    CALL MUL_S8_U8
    LD DE, (BALL_TBL + 10)
    ADD HL, DE
    LD (BALL_TBL + 10), HL

.pp_start:
    XOR A
    LD (ANY_MOVING), A

    LD IX, BALL_TBL
    LD B, BALL_CNT
.pp_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .pp_nx
    LD L, (IX+8)
    LD H, (IX+9)
    LD A, H
    OR L
    JR NZ, .pp_mv
    LD L, (IX+10)
    LD H, (IX+11)
    LD A, H
    OR L
    JP Z, .pp_nx
.pp_mv:
    LD A, 1
    LD (ANY_MOVING), A
    ; X += VX
    LD L, (IX+4)
    LD H, (IX+5)
    LD E, (IX+8)
    LD D, (IX+9)
    ADD HL, DE
    LD A, H
    CP 9
    JR C, .bx_lo
    CP 241
    JR NC, .bx_hi
    LD (IX+4), L
    LD (IX+5), H
    JR .pp_y
.bx_lo:
    LD (IX+4), 0
    LD (IX+5), 9
    JR .bx_fl
.bx_hi:
    LD (IX+4), 0
    LD (IX+5), 240
.bx_fl:
    LD L, (IX+8)
    LD H, (IX+9)
    CALL NEG_HL
    CALL DAMP_94_HL         ; Lively pro rubber cushions (94% rebound!)
    LD (IX+8), L
    LD (IX+9), H
    ; If Cue Ball (bg_tile==6) hits side cushion with English, add side-spin deflection to VY!
    LD A, (IX+2)
    CP 6
    JR NZ, .bx_sf
    LD A, (CUE_LR_ACT)
    OR A
    JR Z, .bx_sf
    LD B, 32
    CALL MUL_S8_U8
    LD E, (IX+10)
    LD D, (IX+11)
    ADD HL, DE
    LD (IX+10), L
    LD (IX+11), H
    XOR A
    LD (CUE_LR_ACT), A
.bx_sf:
    LD A, 1
    CALL PLAY_SFX

.pp_y:
    ; Y += VY
    LD L, (IX+6)
    LD H, (IX+7)
    LD E, (IX+10)
    LD D, (IX+11)
    ADD HL, DE
    LD A, H
    CP 9
    JR C, .by_lo
    CP 115
    JR NC, .by_hi
    LD (IX+6), L
    LD (IX+7), H
    JR .pp_pkt
.by_lo:
    LD (IX+6), 0
    LD (IX+7), 9
    JR .by_fl
.by_hi:
    LD (IX+6), 0
    LD (IX+7), 114
.by_fl:
    LD L, (IX+10)
    LD H, (IX+11)
    CALL NEG_HL
    CALL DAMP_94_HL
    LD (IX+10), L
    LD (IX+11), H
    LD A, (IX+2)
    CP 6
    JR NZ, .by_sf
    LD A, (CUE_LR_ACT)
    OR A
    JR Z, .by_sf
    LD B, 32
    CALL MUL_S8_U8
    LD E, (IX+8)
    LD D, (IX+9)
    ADD HL, DE
    LD (IX+8), L
    LD (IX+9), H
    XOR A
    LD (CUE_LR_ACT), A
.by_sf:
    LD A, 1
    CALL PLAY_SFX

.pp_pkt:
    CALL CHECK_POCKET_IX
    OR A
    JR NZ, .pp_nx

    ; LOW-FRICTION PRO CLOTH GLIDE: 94% damping ONLY every 8 frames (effective 99.2%/frame!)
    LD A, (V_FRAME)
    AND 7
    JR NZ, .pp_nx
    LD L, (IX+8)
    LD H, (IX+9)
    CALL DAMP_94_HL
    LD (IX+8), L
    LD (IX+9), H
    LD L, (IX+10)
    LD H, (IX+11)
    CALL DAMP_94_HL
    LD (IX+10), L
    LD (IX+11), H
    CALL ABS_HL
    LD A, H
    OR A
    JR NZ, .pp_nx
    LD A, L
    CP $0B                  ; Glides cleanly to a gentle halt!
    JR NC, .pp_nx
    LD L, (IX+8)
    LD H, (IX+9)
    CALL ABS_HL
    LD A, H
    OR A
    JR NZ, .pp_nx
    LD A, L
    CP $0B
    JR NC, .pp_nx
    XOR A
    LD (IX+8), A
    LD (IX+9), A
    LD (IX+10), A
    LD (IX+11), A

.pp_nx:
    LD DE, BALL_SZ
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .pp_l

    CALL COLLIDE_ALL_PAIRS

    LD A, 1
    LD (BG_DIRTY), A

    LD A, (ANY_MOVING)
    OR A
    RET NZ

    ; ALL BALLS STOPPED!
    XOR A
    LD (CUE_FB_ACT), A
    LD (CUE_LR_ACT), A

    LD A, (BALL_TBL + 0)
    OR A
    JR NZ, .chk_clr
    LD A, 1
    LD (BALL_TBL + 0), A
    XOR A
    LD (BALL_TBL + 4), A
    LD (BALL_TBL + 6), A
    LD A, 64
    LD (BALL_TBL + 5), A
    LD A, 58
    LD (BALL_TBL + 7), A
    LD A, 4
    CALL SET_MSG_A
    JR .back_aim

.chk_clr:
    LD A, (BALL_TBL + 6*BALL_SZ)
    OR A
    JR Z, .rack_win
    LD A, (POCKETED)
    CP 6
    JR C, .back_aim
.rack_win:
    LD A, 3
    LD (G_MODE), A
    LD HL, (SCORE)
    LD DE, 500
    ADD HL, DE
    LD (SCORE), HL
    LD A, 5
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    RET

.back_aim:
    XOR A
    LD (G_MODE), A
    LD (SHOT_PWR), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

CHECK_POCKET_IX:
    LD HL, POCKET_COORDS
    LD C, 6
.pk_l:
    LD A, (IX+5)
    SUB (HL)
    JR NC, .p1
    NEG
.p1:
    INC HL
    CP 10
    JR NC, .pk_n
    LD A, (IX+7)
    SUB (HL)
    JR NC, .p2
    NEG
.p2:
    CP 10
    JR NC, .pk_n
    LD (IX+0), 0
    XOR A
    LD (IX+8), A
    LD (IX+9), A
    LD (IX+10), A
    LD (IX+11), A
    LD A, (IX+2)
    CP 6
    JR Z, .pk_scr
    LD HL, POCKETED
    INC (HL)
    LD HL, (SCORE)
    LD DE, 100
    ADD HL, DE
    LD (SCORE), HL
    ; Immediately dim the sunk ball in the Off-Table Ball Tray (Row 19)!
    PUSH IX
    CALL UPDATE_BALL_TRAY_RAM
    POP IX
    LD A, 3
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    RET
.pk_scr:
    LD A, 1
    LD (SCRATCH_FLG), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET
.pk_n:
    INC HL
    DEC C
    JR NZ, .pk_l
    XOR A
    RET

; Pairwise 2D Elastic Collision + FOLLOW/DRAW SPIN TRIGGER ON CUE IMPACT!
COLLIDE_ALL_PAIRS:
    LD IX, BALL_TBL
    LD B, BALL_CNT - 1
.ci_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ci_nx
    PUSH IX
    POP IY
    LD DE, BALL_SZ
    ADD IY, DE
    LD C, B
.cj_l:
    PUSH BC
    LD A, (IY+0)
    OR A
    JP Z, .cj_nx
    LD A, (IY+5)
    SUB (IX+5)
    LD D, A
    CALL ABS_A
    CP 7
    JP NC, .cj_nx
    LD A, (IY+7)
    SUB (IX+7)
    LD E, A
    CALL ABS_A
    CP 7
    JP NC, .cj_nx
    LD B, A
    LD A, D
    CALL ABS_A
    ADD A, B
    CP 9
    JP NC, .cj_nx

    ; Separate overlap
    LD A, D
    OR A
    JR Z, .sep_y
    BIT 7, A
    JR NZ, .sep_xn
    INC (IY+5)
    DEC (IX+5)
    JR .sep_y
.sep_xn:
    DEC (IY+5)
    INC (IX+5)
.sep_y:
    LD A, E
    OR A
    JR Z, .do_imp
    BIT 7, A
    JR NZ, .sep_yn
    INC (IY+7)
    DEC (IX+7)
    JR .do_imp
.sep_yn:
    DEC (IY+7)
    INC (IX+7)

.do_imp:
    ; Elastic momentum transfer
    LD L, (IX+8)
    LD H, (IX+9)
    LD C, (IY+8)
    LD B, (IY+9)
    OR A
    SBC HL, BC
    LD (DVX), HL
    LD L, (IX+10)
    LD H, (IX+11)
    LD C, (IY+10)
    LD B, (IY+11)
    OR A
    SBC HL, BC
    LD (DVY), HL

    LD HL, (DVX)
    CALL DAMP_87_HL
    EX DE, HL
    LD L, (IX+8)
    LD H, (IX+9)
    OR A
    SBC HL, DE
    LD (IX+8), L
    LD (IX+9), H
    LD L, (IY+8)
    LD H, (IY+9)
    ADD HL, DE
    LD (IY+8), L
    LD (IY+9), H

    LD HL, (DVY)
    CALL DAMP_87_HL
    EX DE, HL
    LD L, (IX+10)
    LD H, (IX+11)
    OR A
    SBC HL, DE
    LD (IX+10), L
    LD (IX+11), H
    LD L, (IY+10)
    LD H, (IY+11)
    ADD HL, DE
    LD (IY+10), L
    LD (IY+11), H

    ; Cut-shot normal deflection
    LD A, (IY+5)
    SUB (IX+5)
    LD B, 32
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IY+8)
    LD H, (IY+9)
    ADD HL, DE
    LD (IY+8), L
    LD (IY+9), H
    LD L, (IX+8)
    LD H, (IX+9)
    OR A
    SBC HL, DE
    LD (IX+8), L
    LD (IX+9), H

    LD A, (IY+7)
    SUB (IX+7)
    LD B, 32
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IY+10)
    LD H, (IY+11)
    ADD HL, DE
    LD (IY+10), L
    LD (IY+11), H
    LD L, (IX+10)
    LD H, (IX+11)
    OR A
    SBC HL, DE
    LD (IX+10), L
    LD (IX+11), H

    ; *** AUTHENTIC FOLLOW (PUSH) / DRAW (BACKSPIN) TRIGGER ON CUE BALL IMPACT!! ***
    LD A, (IX+2)
    CP 6                    ; Is IX the White Cue Ball?
    JR NZ, .imp_sfx
    LD A, (CUE_FB_ACT)
    OR A
    JR Z, .imp_sfx
    ; Apply follow (+dir) or draw (-dir) impulse to Cue Ball & consume spin!
    LD B, A                 ; signed -2..+2
    XOR A
    LD (CUE_FB_ACT), A
    LD (CUE_LR_ACT), A      ; curve spin also discharges on object ball contact!
    LD A, B
    BIT 7, A
    JR NZ, .do_draw
    ; FOLLOW / PUSH (+1 or +2): surge forward along shot heading!
    ADD A, A
    ADD A, A                ; scale = 4 or 8
    LD B, A
    LD A, (CUE_DIR_X)
    PUSH BC
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IX+8)
    LD H, (IX+9)
    ADD HL, DE
    LD (IX+8), L
    LD (IX+9), H
    POP BC
    LD A, (CUE_DIR_Y)
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IX+10)
    LD H, (IX+11)
    ADD HL, DE
    LD (IX+10), L
    LD (IX+11), H
    JR .imp_sfx

.do_draw:
    ; DRAW / BACKSPIN (-1 or -2): snap cue ball backward opposite shot heading!
    NEG
    ADD A, A
    ADD A, A                ; scale = 4 or 8
    LD B, A
    LD A, (CUE_DIR_X)
    NEG
    PUSH BC
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IX+8)
    LD H, (IX+9)
    ADD HL, DE
    LD (IX+8), L
    LD (IX+9), H
    POP BC
    LD A, (CUE_DIR_Y)
    NEG
    CALL MUL_S8_U8
    EX DE, HL
    LD L, (IX+10)
    LD H, (IX+11)
    ADD HL, DE
    LD (IX+10), L
    LD (IX+11), H

.imp_sfx:
    LD A, 2
    CALL PLAY_SFX

.cj_nx:
    LD DE, BALL_SZ
    ADD IY, DE
    POP BC
    DEC C
    JP NZ, .cj_l

.ci_nx:
    LD DE, BALL_SZ
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ci_l
    RET

; ============================================================================
; HYBRID BG + HW SPRITE BALL ASSIGNER (Strictly <= 4 HW Sprites!)
; ============================================================================
ASSIGN_BALL_SPRITES:
    LD HL, RAM_SAT
    LD C, 0
    LD IX, BALL_TBL
    LD B, BALL_CNT
.ab_c:
    LD (IX+3), 0
    LD DE, BALL_SZ
    ADD IX, DE
    DJNZ .ab_c

    LD A, (G_MODE)
    CP 2
    JR Z, .ab_roll

    LD A, (BALL_TBL + 0)
    OR A
    JR Z, .ab_end
    LD A, 1
    LD (BALL_TBL + 3), A
    LD A, (BALL_TBL + 7)
    LD (HL), A
    INC HL
    LD A, (BALL_TBL + 5)
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 15
    INC HL

    LD A, (G_MODE)
    CP 2
    JR NC, .ab_end
    LD B, 1
    CALL EMIT_AIM_DOT
    LD B, 2
    CALL EMIT_AIM_DOT
    JR .ab_end

.ab_roll:
    LD IX, BALL_TBL
    LD B, BALL_CNT
.ar_l:
    LD A, C
    CP 4
    JR NC, .ab_end
    LD A, (IX+0)
    OR A
    JR Z, .ar_n
    LD A, (IX+8)
    OR (IX+9)
    OR (IX+10)
    OR (IX+11)
    JR Z, .ar_n
    LD (IX+3), 1
    LD A, (IX+7)
    LD (HL), A
    INC HL
    LD A, (IX+5)
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    INC C
.ar_n:
    LD DE, BALL_SZ
    ADD IX, DE
    DJNZ .ar_l

.ab_end:
    LD (HL), $D0
    RET

EMIT_AIM_DOT:
    PUSH HL
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    LD HL, SIN32_TBL
    ADD HL, DE
    LD A, (HL)
    SRA A
    SRA A
    LD C, A
    LD A, B
    CP 2
    LD A, C
    JR NZ, .ed1
    ADD A, A
.ed1:
    LD C, A
    LD A, (BALL_TBL + 7)
    ADD A, 2
    ADD A, C
    CP 9
    JR C, .ed_no
    CP 118
    JR NC, .ed_no
    LD (TMP_0), A

    LD HL, COS32_TBL
    ADD HL, DE
    LD A, (HL)
    SRA A
    SRA A
    LD C, A
    LD A, B
    CP 2
    LD A, C
    JR NZ, .ed2
    ADD A, A
.ed2:
    LD C, A
    LD A, (BALL_TBL + 5)
    ADD A, 2
    ADD A, C
    CP 9
    JR C, .ed_no
    CP 245
    JR NC, .ed_no
    POP HL
    LD C, A
    LD A, (TMP_0)
    LD (HL), A
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), 15
    INC HL
    RET
.ed_no:
    POP HL
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; EI-SIDE VDP SCHEDULER
; ============================================================================
PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    LD A, (V_FRAME)
    AND 1
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    CALL RENDER_TABLE_BG
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, BL_R17
    BIT 1, (HL)
    JP NZ, BL_R18
    BIT 2, (HL)
    JP NZ, BL_R20L
    BIT 3, (HL)
    JP NZ, BL_R20R
    RET

RENDER_TABLE_BG:
    LD HL, RAM_PNT + 32 + 1
    LD C, 14
.rt_r:
    PUSH HL
    LD (HL), 0
    LD D, H
    LD E, L
    INC DE
    PUSH BC
    LD BC, 29
    LDIR
    POP BC
    POP HL
    LD DE, 32
    ADD HL, DE
    DEC C
    JR NZ, .rt_r
    LD A, 4
    LD (RAM_PNT + 7*32 + 8), A
    LD (RAM_PNT + 7*32 + 22), A

    LD IX, BALL_TBL
    LD B, BALL_CNT
.rb_l:
    LD A, (IX+0)
    OR A
    JR Z, .rb_n
    LD A, (IX+3)
    OR A
    JR NZ, .rb_n
    LD A, (IX+5)
    SRL A
    SRL A
    SRL A
    CP 1
    JR NC, .rx1
    LD A, 1
.rx1:
    CP 31
    JR C, .rx2
    LD A, 30
.rx2:
    LD E, A
    LD A, (IX+7)
    SRL A
    SRL A
    SRL A
    CP 1
    JR NC, .ry1
    LD A, 1
.ry1:
    CP 15
    JR C, .ry2
    LD A, 14
.ry2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, L
    OR E
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD A, (IX+2)
    LD (HL), A
.rb_n:
    LD DE, BALL_SZ
    ADD IX, DE
    DJNZ .rb_l
    RET

BL_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (RACK_NUM)
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (SHOTS)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 11
    CALL FMT2_TO_DE
    LD A, (POCKETED)
    ADD A, '0'
    LD (LINE_STR + 19), A
    LD HL, (SCORE)
    LD DE, LINE_STR + 27
    CALL FMT4_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic (32 chars = 16 tiles at tile 80+4 = 84):
;   "CNTR 0  PWR:000% [..........]   "
BL_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    ; Copy 4-char Follow/Draw label from FB_LABELS + (SPIN_FB+2)*4
    LD A, (SPIN_FB)
    ADD A, 2
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, FB_LABELS
    ADD HL, DE
    LD DE, LINE_STR
    LD BC, 4
    LDIR
    ; Copy 2-char Curve English label from LR_LABELS + (SPIN_LR+2)*2
    LD A, (SPIN_LR)
    ADD A, 2
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, LR_LABELS
    ADD HL, DE
    LD DE, LINE_STR + 5
    LD BC, 2
    LDIR
    ; Power %
    LD A, (SHOT_PWR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT3_TO_DE
    LD A, (SHOT_PWR)
    LD B, 0
.pm_d:
    CP 10
    JR C, .pm_ok
    SUB 10
    INC B
    JR .pm_d
.pm_ok:
    LD A, B
    OR A
    JR Z, .pm_go
    LD HL, LINE_STR + 18
.pm_f:
    LD (HL), '#'
    INC HL
    DJNZ .pm_f
.pm_go:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

BL_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

BL_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

GET_MSG_HL:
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
    RET

PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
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
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET

; Math helpers
MUL_S8_U8:
    LD C, 0
    BIT 7, A
    JR Z, .msu_p
    NEG
    LD C, 1
.msu_p:
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    RET Z
.msu_l:
    ADD HL, DE
    DJNZ .msu_l
    LD A, C
    OR A
    RET Z
    JP NEG_HL

NEG_HL:
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
    RET

ABS_HL:
    BIT 7, H
    RET Z
    JP NEG_HL

ABS_A:
    BIT 7, A
    RET Z
    NEG
    RET

ASR_HL:
    SRA H
    RR L
    RET

ASR_HL2:
    SRA H
    RR L
    SRA H
    RR L
    RET

DAMP_87_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    CALL ASR_HL
    EX DE, HL
    OR A
    SBC HL, DE
    RET

DAMP_94_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    CALL ASR_HL2
    EX DE, HL
    OR A
    SBC HL, DE
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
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
    LD (K_HIT), A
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
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_HIT), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_CL), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_CR), A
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
    RET
.ju: LD A, 1
     LD (K_U), A
     RET
.jr: LD A, 1
     LD (K_R), A
     RET
.jd: LD A, 1
     LD (K_D), A
     RET
.jl: LD A, 1
     LD (K_L), A
     RET

PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 6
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
    JR Z, .s_clk
    CP 4
    JR Z, .s_pkt
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $90
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_clk:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_pkt:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $24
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

INIT_BALLS_DATA:
    DB 1, 15,  6, 1, 0,  64, 0, 58, 0,0,0,0   ; 0: White Cue Ball
    DB 1, 11,  7, 0, 0, 162, 0, 58, 0,0,0,0   ; 1: 1-Ball Yellow
    DB 1,  5,  8, 0, 0, 168, 0, 52, 0,0,0,0   ; 2: 2-Ball Blue
    DB 1,  8,  9, 0, 0, 168, 0, 64, 0,0,0,0   ; 3: 3-Ball Red
    DB 1, 13, 10, 0, 0, 176, 0, 48, 0,0,0,0   ; 4: 4-Ball Magenta
    DB 1,  7, 11, 0, 0, 176, 0, 68, 0,0,0,0   ; 5: 5-Ball Cyan
    DB 1, 10, 12, 0, 0, 176, 0, 58, 0,0,0,0   ; 6: 9-Ball Gold Stripe

POCKET_COORDS:
    DB 12, 12,  126, 10,  240, 12
    DB 12, 112, 126, 114, 240, 112

COS32_TBL:      DB 64, 63, 59, 53, 45, 36, 24, 12, 0, 244, 232, 220, 211, 203, 197, 193, 192, 193, 197, 203, 211, 220, 232, 244, 0, 12, 24, 36, 45, 53, 59, 63
SIN32_TBL:      DB 0, 12, 24, 36, 45, 53, 59, 63, 64, 63, 59, 53, 45, 36, 24, 12, 0, 244, 232, 220, 211, 203, 197, 193, 192, 193, 197, 203, 211, 220, 232, 244

FB_LABELS:      DB "DRW2DRW1CNTRPSH1PSH2"
LR_LABELS:      DB "L2L10 R1R2"

STR_R17_STATIC: DB "9-BALL  RACK:1 SHT:00 SUNK:0/6 SCR:0000                 ", 0
STR_R18_STATIC: DB "SPIN :  CNTR 0  PWR:000% [..........]                   ", 0
TPL_R17_DYN:    DB "RACK:1 SHT:00 SUNK:0/6 SCR:0000 ", 0
TPL_R18_DYN:    DB "CNTR 0  PWR:000% [..........]   ", 0
STR_CTRL:       DB "L/R:AIM U/D:PSH/DRW [X/C]:CURVE [Z]:SHOT [R]:NEW RACK   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5
M_0:            DB "USE U/D FOR PUSH/DRAW & X/C FOR CURVE ENGLISH! [Z]:SHOT ", 0
M_1:            DB "POWER GAUGE MOVING!! PRESS [Z/SPACE] TO STRIKE CUE!     ", 0
M_2:            DB "CRACK!! LOW-FRICTION PRO CLOTH + SPIN PHYSICS LIVE!     ", 0
M_3:            DB "NICE SHOT!! OBJECT BALL POCKETED (+100 PTS)!!           ", 0
M_4:            DB "SCRATCH!! CUE BALL RESPOTTED ON HEAD SPOT!              ", 0
M_5:            DB "9-BALL SUNK!! RACK CLEARED (+500)!! PRESS [Z] NEW RACK! ", 0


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
    INCBIN "build/wave8_assets/bl_pgt.bin"
DATA_PCT:
    INCBIN "build/wave8_assets/bl_pct.bin"
DATA_PGT2:
    INCBIN "build/wave8_assets/bl_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave8_assets/bl_pct2.bin"
DATA_SGT:
    INCBIN "build/wave8_assets/bl_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave8_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave8_assets/font4x8_r.bin"
