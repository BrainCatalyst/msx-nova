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
DEC_BUF     EQU $C000       ; 4096B ($C000..$CFFF): RLE Decompression scratch for PGT/PCT
RAM_PNT     EQU $D000       ; 768B  ($D000..$D2FF)
RAM_SAT     EQU $D300       ; 32B
CUR_PHYS    EQU $D340       ; 102B  Active course 7x7x2 physics + spawn + par

V_FRAME     EQU $D400
MB_MODE     EQU $D402       ; 0=PLAY, 1=FALLING, 2=GOAL_CLR, 3=TIME_UP
STAGE_IDX   EQU $D403       ; 0..2
MB_X        EQU $D404       ; 2B unsigned 8.8 fixed-point (H=gx 0..6, L=fx 0..255)
MB_Y        EQU $D406       ; 2B unsigned 8.8 fixed-point (H=gy 0..6, L=fy 0..255)
MB_VX       EQU $D408       ; 1B signed (-44..+44)
MB_VY       EQU $D409       ; 1B signed (-44..+44)
SAFE_X      EQU $D40A       ; 2B last safe checkpoint X
SAFE_Y      EQU $D40C       ; 2B last safe checkpoint Y
ELEV_PX     EQU $D40E       ; 1B current interpolated height in pixels (0..28)
CUR_TTYPE   EQU $D40F       ; 1B tile type under marble (0..7)
CUR_BH      EQU $D410       ; 1B base height (0..3)
FALL_DY     EQU $D411       ; 1B extra drop pixels during abyss fall
FALL_VY     EQU $D412       ; 1B fall velocity
STATE_TMR   EQU $D413       ; timer for fall / goal clear celebration
TIME_SEC    EQU $D414       ; remaining seconds (0..99)
SEC_CNT     EQU $D415       ; 60-frame sub-second counter
MB_SCORE    EQU $D416       ; 2B score
MB_BEST     EQU $D418       ; 2B best score
FALL_CNT    EQU $D41A       ; 1B falls count
MB_SPD      EQU $D41B       ; 1B scalar speed readout (0..99)
MB_SX       EQU $D41C       ; 1B projected marble screen X
MB_SY       EQU $D41D       ; 1B projected marble screen Y
SH_SY       EQU $D41E       ; 1B shadow screen Y
MSG_ID      EQU $D41F       ; 0..5

SFX_TMR     EQU $D420
SFX_TYPE    EQU $D421

K_L         EQU $D424
K_R         EQU $D425
K_U         EQU $D426
K_D         EQU $D427
K_BRK       EQU $D428       ; Z / SPACE (Friction Brake)
K_NXT       EQU $D429       ; N (Skip/Next Course)
K_RST       EQU $D42A       ; R (Restart)
OLD_NXT     EQU $D42B
OLD_RST     EQU $D42C

T4_TID      EQU $D430
T4_COL      EQU $D431
T4_ROW      EQU $D432
T4_ATTR     EQU $D433
T4_BUF      EQU $D438       ; 8B
LINE_STR    EQU $D450       ; 64B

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

    ; Load Bank 2 Base Tiles & 16x16 Sprites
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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    XOR A
    LD (STAGE_IDX), A
    LD HL, 0
    LD (MB_SCORE), HL
    LD (MB_BEST), HL
    CALL LOAD_STAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    CALL BLIT_SAT
    CALL RENDER_CONSOLE
    CALL BLIT_PNT_FULL
    EI

    CALL READ_INPUTS
    CALL MARBLE_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; STAGE LOADER (RLE DECOMPRESS 256x128 ISOMETRIC COURSE -> VRAM BANKS 0 & 1!)
; ============================================================================
LOAD_STAGE:
    DI
    ; 1) Copy 76B (6x6x2 + 4B meta) course physics table -> CUR_PHYS
    LD A, (STAGE_IDX)
    LD DE, 76
    OR A
    LD HL, 0
    JR Z, .ph_0
    LD B, A
.ph_m:
    ADD HL, DE
    DJNZ .ph_m
.ph_0:
    LD DE, DATA_PHYS
    ADD HL, DE
    LD DE, CUR_PHYS
    LD BC, 76
    LDIR

    ; 2) Decompress Course PGT -> DEC_BUF (4096B) -> VRAM_PGT0
    LD A, (STAGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, COURSE_PGT_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, DEC_BUF
    CALL RLE_DECODE_4K
    LD HL, DEC_BUF
    LD DE, VRAM_PGT0
    LD BC, 4096
    CALL VDP_LDIRVM

    ; 3) Decompress Course PCT -> DEC_BUF (4096B) -> VRAM_PCT0
    LD A, (STAGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, COURSE_PCT_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, DEC_BUF
    CALL RLE_DECODE_4K
    LD HL, DEC_BUF
    LD DE, VRAM_PCT0
    LD BC, 4096
    CALL VDP_LDIRVM
    EI

    ; 4) Spawn Marble at course start (CUR_PHYS + 72 = spawn_u, +73 = spawn_v, +74 = par_sec)
    LD A, (CUR_PHYS + 72)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (MB_X), HL
    LD (SAFE_X), HL

    LD A, (CUR_PHYS + 73)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (MB_Y), HL
    LD (SAFE_Y), HL

    LD A, (CUR_PHYS + 74)
    LD (TIME_SEC), A
    LD A, 60
    LD (SEC_CNT), A

    XOR A
    LD (MB_MODE), A
    LD (MB_VX), A
    LD (MB_VY), A
    LD (FALL_DY), A
    LD (FALL_VY), A
    LD (FALL_CNT), A
    LD (MB_SPD), A
    LD (MSG_ID), A
    CALL SAMPLE_TERRAIN
    CALL PROJECT_MARBLE
    RET

; Fast Z80 RLE Decoder: HL = src, DE = dst (stops once DE reaches $D000 = DEC_BUF + 4096!)
RLE_DECODE_4K:
.rl_lp:
    LD A, D
    CP $D0
    RET NC
    LD A, (HL)
    INC HL
    BIT 7, A
    JR NZ, .rl_rep
    ; Literal run of (A + 1) bytes
    INC A
    LD B, A
.rl_lit:
    LD A, (HL)
    INC HL
    LD (DE), A
    INC DE
    DJNZ .rl_lit
    JR .rl_lp
.rl_rep:
    AND $7F
    ADD A, 2
    LD B, A
    LD A, (HL)
    INC HL
.rl_fill:
    LD (DE), A
    INC DE
    DJNZ .rl_fill
    JR .rl_lp

; ============================================================================
; 2.5D ISOMETRIC ROLLING INERTIA, SLOPE GRAVITY, BUMPERS & GOAL PHYSICS
; ============================================================================
MARBLE_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .chk_nx
    CALL LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.chk_nx:
    LD A, (K_NXT)
    LD HL, OLD_NXT
    CALL EDGE_KEY
    OR A
    JR Z, .md_chk
    LD A, (STAGE_IDX)
    INC A
    CP 3
    JR C, .nx_ok
    XOR A
.nx_ok:
    LD (STAGE_IDX), A
    CALL LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET

.md_chk:
    LD A, (MB_MODE)
    OR A
    JP Z, .mode_play
    CP 1
    JP Z, .mode_fall
    CP 2
    JP Z, .mode_goal
    RET                     ; Mode 3: TIME UP (press R to retry)

.mode_fall:
    LD A, (FALL_VY)
    INC A
    LD (FALL_VY), A
    LD B, A
    LD A, (FALL_DY)
    ADD A, B
    CP 80
    JR C, .fl_s
    LD A, 80
.fl_s:
    LD (FALL_DY), A
    CALL PROJECT_MARBLE
    LD HL, STATE_TMR
    DEC (HL)
    RET NZ
    ; Respawn marble cleanly at last safe tile!
    LD HL, (SAFE_X)
    LD (MB_X), HL
    LD HL, (SAFE_Y)
    LD (MB_Y), HL
    XOR A
    LD (MB_VX), A
    LD (MB_VY), A
    LD (FALL_DY), A
    LD (FALL_VY), A
    LD (MB_MODE), A
    LD (MSG_ID), A
    CALL SAMPLE_TERRAIN
    CALL PROJECT_MARBLE
    RET

.mode_goal:
    LD HL, STATE_TMR
    DEC (HL)
    RET NZ
    LD A, (STAGE_IDX)
    INC A
    CP 3
    JR C, .mg_n
    XOR A
.mg_n:
    LD (STAGE_IDX), A
    CALL LOAD_STAGE
    RET

.mode_play:
    ; 1) Countdown Timer (60Hz -> 1s)
    LD HL, SEC_CNT
    DEC (HL)
    JR NZ, .in_ctl
    LD (HL), 60
    LD A, (TIME_SEC)
    OR A
    JR Z, .t_out
    DEC A
    LD (TIME_SEC), A
    JR NZ, .in_ctl
.t_out:
    LD A, 3
    LD (MB_MODE), A
    LD A, 5                 ; "TIME EXPIRED! PRESS [R] TO RETRY COURSE!"
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    RET

.in_ctl:
    ; 2) Snappy, High-Responsiveness Isometric Rolling Acceleration!
    LD A, (K_R)
    OR A
    JR Z, .in_l
    LD B, 5
    CALL ADD_VX
    LD B, -5
    CALL ADD_VY
.in_l:
    LD A, (K_L)
    OR A
    JR Z, .in_d
    LD B, -5
    CALL ADD_VX
    LD B, 5
    CALL ADD_VY
.in_d:
    LD A, (K_D)
    OR A
    JR Z, .in_u
    LD B, 5
    CALL ADD_VX
    LD B, 5
    CALL ADD_VY
.in_u:
    LD A, (K_U)
    OR A
    JR Z, .slope_g
    LD B, -5
    CALL ADD_VX
    LD B, -5
    CALL ADD_VY

.slope_g:
    ; 3) Balanced Isometric Slope Gravity
    LD A, (CUR_TTYPE)
    CP 2
    JR NZ, .sg_s
    LD B, 2
    CALL ADD_VX
    JR .fric
.sg_s:
    CP 3
    JR NZ, .sg_w
    LD B, 2
    CALL ADD_VY
    JR .fric
.sg_w:
    CP 4
    JR NZ, .sg_n
    LD B, -2
    CALL ADD_VX
    JR .fric
.sg_n:
    CP 5
    JR NZ, .fric
    LD B, -2
    CALL ADD_VY

.fric:
    ; 4) Crisp Rolling Grip + Instant 50% Precision Brake [Z/SPACE]!
    LD A, (K_BRK)
    OR A
    JR Z, .fr_nrm
    LD A, (MB_VX)
    SRA A
    LD (MB_VX), A
    LD A, (MB_VY)
    SRA A
    LD (MB_VY), A
    JR .step_p
.fr_nrm:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .step_p
    LD HL, MB_VX
    CALL DECAY_VEL_HL
    LD HL, MB_VY
    CALL DECAY_VEL_HL

.step_p:
    ; 5) Save previous pos for Bumper rebound, then integrate MB_X += MB_VX, MB_Y += MB_VY!
    LD HL, (MB_X)
    PUSH HL
    LD HL, (MB_Y)
    PUSH HL

    LD A, (MB_VX)
    CALL SIGN_EXT_DE
    LD HL, (MB_X)
    ADD HL, DE
    LD (MB_X), HL

    LD A, (MB_VY)
    CALL SIGN_EXT_DE
    LD HL, (MB_Y)
    ADD HL, DE
    LD (MB_Y), HL

    ; Compute scalar speed readout (|VX| + |VY|)
    LD A, (MB_VX)
    BIT 7, A
    JR Z, .sp1
    NEG
.sp1:
    LD B, A
    LD A, (MB_VY)
    BIT 7, A
    JR Z, .sp2
    NEG
.sp2:
    ADD A, B
    CP 99
    JR C, .sp3
    LD A, 99
.sp3:
    LD (MB_SPD), A

    ; 6) Sample Terrain under new position
    CALL SAMPLE_TERRAIN
    LD A, (CUR_TTYPE)
    CP 7                    ; BUMPER curb!
    JR NZ, .chk_vd

    ; Elastic Bumper Bounce! Restore position & invert velocity!
    POP HL
    LD (MB_Y), HL
    POP HL
    LD (MB_X), HL
    LD A, (MB_VX)
    NEG
    LD (MB_VX), A
    LD A, (MB_VY)
    NEG
    LD (MB_VY), A
    LD A, 2                 ; "BUMPER REBOUND! KEEP CONTROL ON CORNERS!"
    LD (MSG_ID), A
    LD A, 2
    CALL PLAY_SFX
    CALL SAMPLE_TERRAIN
    CALL PROJECT_MARBLE
    RET

.chk_vd:
    POP DE                  ; discard saved prev_y
    POP DE                  ; discard saved prev_x
    LD A, (CUR_TTYPE)
    OR A                    ; VOID (0)?
    JR NZ, .chk_gl

    ; FELL OFF THE COURSE INTO THE ABYSS!!
    LD A, 1
    LD (MB_MODE), A
    LD A, 36
    LD (STATE_TMR), A
    XOR A
    LD (FALL_DY), A
    LD A, 1
    LD (FALL_VY), A
    LD HL, FALL_CNT
    INC (HL)
    LD A, (TIME_SEC)
    SUB 3
    JR NC, .tp_ok
    LD A, 1
.tp_ok:
    LD (TIME_SEC), A
    LD A, 3                 ; "FELL INTO ABYSS! -3S PENALTY - RESPAWNING!"
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    CALL PROJECT_MARBLE
    RET

.chk_gl:
    CP 6                    ; CHECKERED GOAL PAD!
    JR NZ, .save_ck

    ; COURSE CLEARED!! AWARD TIME BONUS!
    LD A, 2
    LD (MB_MODE), A
    LD A, 65
    LD (STATE_TMR), A
    XOR A
    LD (MB_VX), A
    LD (MB_VY), A
    ; Score += 500 + TIME_SEC * 50
    LD HL, (MB_SCORE)
    LD DE, 500
    ADD HL, DE
    LD A, (TIME_SEC)
    OR A
    JR Z, .gl_b0
    LD B, A
    LD DE, 50
.gl_bl:
    ADD HL, DE
    DJNZ .gl_bl
.gl_b0:
    LD (MB_SCORE), HL
    LD DE, (MB_BEST)
    OR A
    SBC HL, DE
    JR C, .gl_nb
    LD HL, (MB_SCORE)
    LD (MB_BEST), HL
.gl_nb:
    LD A, 4                 ; "GOAL REACHED!! +TIME BONUS! NEXT COURSE!"
    LD (MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    CALL PROJECT_MARBLE
    RET

.save_ck:
    ; On FLAT terrace -> save safe respawn checkpoint & update slope banner
    CP 1
    JR NZ, .on_sl
    LD HL, (MB_X)
    LD (SAFE_X), HL
    LD HL, (MB_Y)
    LD (SAFE_Y), HL
    XOR A
    LD (MSG_ID), A
    JR .pr_end
.on_sl:
    LD A, 1                 ; "DOWNHILL RAMP! WATCH MOMENTUM & STEER!"
    LD (MSG_ID), A
.pr_end:
    CALL PROJECT_MARBLE
    RET

; Sample cell (gx=MB_X_HI, gy=MB_Y_HI in 6x6 grid) -> CUR_TTYPE, CUR_BH, exact 8px ELEV_PX!
SAMPLE_TERRAIN:
    LD A, (MB_X + 1)
    CP 6
    JR NC, .st_void
    LD B, A
    LD A, (MB_Y + 1)
    CP 6
    JR NC, .st_void
    LD C, A
    ADD A, A
    ADD A, C
    ADD A, A
    ADD A, B
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CUR_PHYS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_TTYPE), A
    INC HL
    LD A, (HL)
    LD (CUR_BH), A
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD A, (CUR_TTYPE)
    CP 2
    JR NZ, .se_s
    LD A, (MB_X)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, C
    SUB B
    LD (ELEV_PX), A
    RET
.se_s:
    CP 3
    JR NZ, .se_fl
    LD A, (MB_Y)
    SRL A
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, C
    SUB B
    LD (ELEV_PX), A
    RET
.se_fl:
    LD A, C
    LD (ELEV_PX), A
    RET
.st_void:
    XOR A
    LD (CUR_TTYPE), A
    RET

; Ultra-Clean Exact 8px-Aligned Isometric Projection (STEP_X=16, STEP_Y=8, H_STEP=8)!
PROJECT_MARBLE:
    LD HL, (MB_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD B, L
    LD HL, (MB_Y)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD C, L
    LD A, B
    SUB C
    ADD A, 128
    LD (MB_SX), A
    LD A, B
    ADD A, C
    SRL A
    ADD A, 24
    LD HL, ELEV_PX
    SUB (HL)
    LD (SH_SY), A
    LD HL, FALL_DY
    ADD A, (HL)
    CP 120
    JR C, .sy_ok
    LD A, 120
.sy_ok:
    LD (MB_SY), A
    RET

ADD_VX:
    LD A, (MB_VX)
    ADD A, B
    CALL CLAMP_VEL
    LD (MB_VX), A
    RET

ADD_VY:
    LD A, (MB_VY)
    ADD A, B
    CALL CLAMP_VEL
    LD (MB_VY), A
    RET

CLAMP_VEL:
    BIT 7, A
    JR NZ, .cv_n
    CP 34
    RET C
    LD A, 34
    RET
.cv_n:
    CP -34 & $FF
    RET NC
    LD A, -34 & $FF
    RET

DECAY_VEL_HL:
    LD A, (HL)
    OR A
    RET Z
    BIT 7, A
    JR NZ, .dv_n
    DEC (HL)
    RET
.dv_n:
    INC (HL)
    RET

SIGN_EXT_DE:
    LD E, A
    LD D, 0
    BIT 7, E
    RET Z
    LD D, $FF
    RET

; ============================================================================
; HARDWARE SPRITES (2-LAYER GLOSSY MARBLE + CONTACT SHADOW -> max_spr/line <= 3!)
; ============================================================================
UPDATE_SAT:
    ; Sprite 0 (top priority): White Specular Highlight on Marble!
    LD A, (MB_SY)
    SUB 12
    LD (RAM_SAT + 0), A
    LD A, (MB_SX)
    SUB 8
    LD (RAM_SAT + 1), A
    LD A, 4                 ; Pattern 1 (16x16 = pat 4)
    LD (RAM_SAT + 2), A
    LD A, 15                ; Pure White Gloss!
    LD (RAM_SAT + 3), A

    ; Sprite 1: Glossy Cobalt Marble Body
    LD A, (MB_SY)
    SUB 12
    LD (RAM_SAT + 4), A
    LD A, (MB_SX)
    SUB 8
    LD (RAM_SAT + 5), A
    XOR A                   ; Pattern 0
    LD (RAM_SAT + 6), A
    LD A, 5                 ; Electric Cobalt Marble!
    LD (RAM_SAT + 7), A

    ; Sprite 2: Contact Shadow (hidden while falling into abyss!)
    LD A, (MB_MODE)
    CP 1
    JR Z, .no_sh
    LD A, (SH_SY)
    SUB 8
    LD (RAM_SAT + 8), A
    LD A, (MB_SX)
    SUB 8
    LD (RAM_SAT + 9), A
    LD A, 8                 ; Pattern 2
    LD (RAM_SAT + 10), A
    LD A, 1                 ; Dark Shadow!
    LD (RAM_SAT + 11), A
    LD A, $D0
    LD (RAM_SAT + 12), A
    RET
.no_sh:
    LD A, $D0
    LD (RAM_SAT + 8), A
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 16
    JP VDP_LDIRVM

; ============================================================================
; BANK 2 HIGH-DENSITY 4x8 ARCADE MARBLE TELEMETRY CONSOLE
; ============================================================================
RENDER_CONSOLE:
    LD HL, RAM_PNT
    XOR A
    LD B, 0
.id0: LD (HL), A
      INC A
      INC HL
      DJNZ .id0
    XOR A
    LD B, 0
.id1: LD (HL), A
      INC A
      INC HL
      DJNZ .id1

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

    LD A, 16
    LD (T4_TID), A

    ; Row 17: "MARBLE RUSH 86   COURSE 1/3: EMERALD RIDGE      "
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (STAGE_IDX)
    ADD A, '1'
    LD (LINE_STR + 24), A
    LD A, (STAGE_IDX)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, COURSE_NAME_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR + 29
    LD BC, 16
    LDIR
    LD HL, LINE_STR
    LD B, 1
    LD C, 17
    LD E, $F1
    CALL PUT_STR4_B2

    ; Row 18: "SCORE:000000  TIME:45S  SPD:00  SLOPE:FLAT      "
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD HL, (MB_SCORE)
    LD DE, LINE_STR + 6
    CALL FMT5_TO_DE
    LD A, (TIME_SEC)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 19
    CALL FMT2_TO_DE
    LD A, (MB_SPD)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 28
    CALL FMT2_TO_DE
    LD A, (CUR_TTYPE)
    CP 6
    LD HL, STR_SL_GL
    JR Z, .sl_cp
    CP 2
    LD HL, STR_SL_DN
    JR Z, .sl_cp
    CP 3
    JR Z, .sl_cp
    CP 0
    LD HL, STR_SL_VD
    JR Z, .sl_cp
    LD HL, STR_SL_FL
.sl_cp:
    LD DE, LINE_STR + 38
    LD BC, 8
    LDIR
    LD HL, LINE_STR
    LD B, 1
    LD C, 18
    LD E, $31
    CALL PUT_STR4_B2

    ; Row 19: "ELEV:L3   FALLS:00   BEST:00000   [ROLLING]     "
    LD HL, TPL_R19
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (CUR_BH)
    ADD A, '0'
    LD (LINE_STR + 6), A
    LD A, (FALL_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 16
    CALL FMT2_TO_DE
    LD HL, (MB_BEST)
    LD DE, LINE_STR + 26
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 19
    LD E, $E1
    CALL PUT_STR4_B2

    ; Row 21: Dynamic Status Banner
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
    LD B, 1
    LD C, 21
    LD E, $B1
    CALL PUT_STR4_B2

    ; Row 23: Controls
    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD E, $71
    CALL PUT_STR4_B2
    RET

PUT_STR4_B2:
    LD A, B
    LD (T4_COL), A
    LD A, C
    LD (T4_ROW), A
    LD A, E
    LD (T4_ATTR), A
.ps_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ps_sp
    INC HL
    LD E, A
    JR .ps_pk
.ps_sp:
    LD E, ' '
.ps_pk:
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
    POP IX
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    POP IY
    LD HL, T4_BUF
    LD B, 8
.pk_r:
    LD A, (IY+0)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    OR (IX+0)
    LD (HL), A
    INC HL
    INC IX
    INC IY
    DJNZ .pk_r
    LD A, (T4_TID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    ADD A, $10
    LD D, A
    LD E, L
    PUSH DE
    LD HL, T4_BUF
    LD BC, 8
    CALL VDP_LDIRVM
    POP DE
    LD A, D
    ADD A, $20
    LD H, A
    LD L, E
    CALL VDP_SET_WR
    LD A, (T4_ATTR)
    LD B, 8
.wr_c:
    OUT (VDP_DATA), A
    DJNZ .wr_c
    LD A, (T4_ROW)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (T4_COL)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (T4_TID)
    LD (HL), A
    INC A
    LD (T4_TID), A
    LD HL, T4_COL
    INC (HL)
    POP HL
    JP .ps_l

FMT5_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10000
    CALL FMT_DIV_DE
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
    LD BC, 6
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_BRK), A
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
    BIT 7, A
    JR NZ, .r4r
    LD A, 1
    LD (K_BRK), A
.r4r:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r4n
    LD A, 1
    LD (K_RST), A
.r4n:
    BIT 3, B                ; N key (row 4 bit 3)
    JR NZ, .joy
    LD A, 1
    LD (K_NXT), A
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
    CP 3
    LD A, 28
    JR Z, .st
    CP 4
    LD A, 24
    JR Z, .st
    LD A, 8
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
    CP 3
    JR Z, .s_fl
    CP 4
    JR Z, .s_gl
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $60
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_fl:
    ; Falling whistle pitch sweep down!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 32
    SUB C
    ADD A, A
    ADD A, A
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_gl:
    ; Goal fanfare arpeggio!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    AND 6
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

COURSE_PGT_TBL: DW DATA_C0_PGT, DATA_C1_PGT, DATA_C2_PGT
COURSE_PCT_TBL: DW DATA_C0_PCT, DATA_C1_PCT, DATA_C2_PCT
COURSE_NAME_TBL: DW CN_0, CN_1, CN_2

CN_0:       DB "EMERALD RIDGE   "
CN_1:       DB "SKYLINE BRIDGE  "
CN_2:       DB "COBALT CANYON   "

TPL_R17:    DB "MARBLE RUSH 86   COURSE 1/3: EMERALD RIDGE                 ", 0
TPL_R18:    DB "SCORE:00000   TIME:45S  SPD:00  SLOPE:FLAT                 ", 0
TPL_R19:    DB "ELEV:L3   FALLS:00   BEST:00000   [ISOMETRIC 2.5D]         ", 0
STR_SL_FL:  DB "FLAT    "
STR_SL_DN:  DB "DOWNHILL"
STR_SL_GL:  DB "GOAL PAD"
STR_SL_VD:  DB "ABYSS!! "
STR_CTRL:   DB "ARROWS:ROLL(ISO)  [Z/SPC]:BRAKE  [N]:NEXT  [R]:RETRY       ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5
M_0:        DB "ROLL DOWN THE ISOMETRIC COURSE TO THE CHECKERED GOAL!      ", 0
M_1:        DB "DOWNHILL SLOPE! GRAVITY BOOST - CONTROL YOUR MOMENTUM!     ", 0
M_2:        DB "BUMPER REBOUND! STAY CLEAR OF RED CURBS AND LEDGES!        ", 0
M_3:        DB "ABYSS DROP!! -3S PENALTY - RESPAWNING AT CHECKPOINT!       ", 0
M_4:        DB "COURSE CLEARED!! TIME BONUS AWARDED! NEXT STAGE READY!     ", 0
M_5:        DB "TIME EXPIRED!! PRESS [R] TO RETRY THIS COURSE!             ", 0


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
DATA_PGT2:
    INCBIN "build/wave6_assets/mb_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave6_assets/mb_pct2.bin"
DATA_SGT:
    INCBIN "build/wave6_assets/mb_sgt.bin"
DATA_PHYS:
    INCBIN "build/wave6_assets/mb_phys.bin"
DATA_C0_PGT:
    INCBIN "build/wave6_assets/mb_c0_pgt.bin"
DATA_C0_PCT:
    INCBIN "build/wave6_assets/mb_c0_pct.bin"
DATA_C1_PGT:
    INCBIN "build/wave6_assets/mb_c1_pgt.bin"
DATA_C1_PCT:
    INCBIN "build/wave6_assets/mb_c1_pct.bin"
DATA_C2_PGT:
    INCBIN "build/wave6_assets/mb_c2_pgt.bin"
DATA_C2_PCT:
    INCBIN "build/wave6_assets/mb_c2_pct.bin"
DATA_FONT4:
    INCBIN "build/wave6_assets/font4x8.bin"
