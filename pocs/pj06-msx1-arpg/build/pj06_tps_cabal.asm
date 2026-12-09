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
BG_MAP      EQU $C400       ; 512B (32x16 persistent destructible battlefield tiles!)

; 2 Enemy Soldiers (8B each at $C600 & $C608):
;   +0: active, +1: x, +2: y, +3: vx, +4: hp, +5: fire_cd, +6: timer, +7: spare
EN0         EQU $C600
EN1         EQU $C608

V_FRAME     EQU $C640
CB_MODE     EQU $C642       ; 0=COMBAT, 1=STAGE_CLR, 2=KIA
STAGE_NUM   EQU $C643       ; 1..99
PL_X        EQU $C644       ; Commando foreground X (24..232)
AIM_X       EQU $C645       ; Crosshair X (16..240)
AIM_Y       EQU $C646       ; Crosshair Y (24..96)
ROLL_TMR    EQU $C647       ; >0 = invulnerable combat dodge roll!
ROLL_DIR    EQU $C648       ; -4 or +4
FIRE_CD     EQU $C649
PL_ARMOR    EQU $C64A       ; 0..100%
GRENADES    EQU $C64B       ; 0..9
EN_GAUGE    EQU $C64C       ; remaining enemy gauge (10 -> 0 clears stage!)
COMBO_CNT   EQU $C64D
CB_SCORE    EQU $C64E       ; 2B
STATE_TMR   EQU $C650
MSG_ID      EQU $C651       ; 0..6
BG_DIRTY    EQU $C652       ; 1 = battlefield/tank PNT needs VBlank 2x OTIR upload!
HUD_DIRTY   EQU $C653       ; bitmask: b0=Row17, b1=Row18, b2=Row19, b3=Row21!

; Armored Enemy Tank patrolling rows 9..10 (3x2 tiles)
TK_ACT      EQU $C654
TK_COL      EQU $C655       ; tile col (1..28)
TK_DIR      EQU $C656       ; +1 or -1
TK_HP       EQU $C657

; Player Arcing Hand Grenade (parabolic flight from commando -> crosshair!)
GR_ACT      EQU $C658
GR_X        EQU $C659
GR_Y        EQU $C65A
GR_TX       EQU $C65B       ; target X
GR_TY       EQU $C65C       ; target Y
GR_TMR      EQU $C65D       ; flight frames remaining (16 -> 0 BOOM!)

; Incoming Enemy Shot (travels from soldier -> player cover line!)
EB_ACT      EQU $C660
EB_X        EQU $C661
EB_Y        EQU $C662
EB_VX       EQU $C663       ; s8

; Impact / Explosion Sprite
BL_TMR      EQU $C666
BL_X        EQU $C667
BL_Y        EQU $C668
BL_COL      EQU $C669

SFX_TMR     EQU $C66A
SFX_TYPE    EQU $C66B

K_L         EQU $C670
K_R         EQU $C671
K_U         EQU $C672
K_D         EQU $C673
K_FIRE      EQU $C674       ; Z / SPACE
K_GREN      EQU $C675       ; X
K_ROLL      EQU $C676       ; C
K_RST       EQU $C677       ; R
OLD_GREN    EQU $C678
OLD_ROLL    EQU $C679
OLD_RST     EQU $C67A

T4_TID      EQU $C690
LINE_STR    EQU $C6B0       ; 64B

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

    ; Load shared Battlefield Tileset into Banks 0 & 1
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

    ; Bank 2 Base & HW Sprites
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
    LD BC, 192
    CALL VDP_LDIRVM

    ; Pre-initialize Bank 2 HUD Static Layout, Colors & Tile Slots ONCE!
    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_GAME

; ============================================================================
; LOCKED 60.0 FPS MAIN LOOP (VBLANK-FIRST SAT + DIRTY-ONLY BG & HUD!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    ; 1) ALWAYS upload 28B SAT right inside VBlank (~900 T-states -> silky 60fps sprites!)
    CALL UPDATE_SAT
    CALL BLIT_SAT

    ; 2) ONLY upload Battlefield rows 0..15 (512B = 2x OTIR!) when tank/bricks/sandbags changed!
    LD A, (BG_DIRTY)
    OR A
    JR Z, .chk_hud
    XOR A
    LD (BG_DIRTY), A
    CALL COMPOSITE_BATTLEFIELD
    CALL BLIT_PNT_TOP

.chk_hud:
    ; 3) ONLY stream changed HUD rows (direct PGT2 writes, 0 PCT/PNT overhead!)
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .vdp_done
    CALL RENDER_HUD_DIRTY
.vdp_done:
    EI

    CALL READ_INPUTS
    CALL CABAL_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

; Upload ONLY rows 0..15 (512 bytes) via 2x OTIR (~10,800 T-states, 100% inside VBlank!)
BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP (FIXED TILE SLOTS + PRE-BAKED COLORS!)
;   Row 17 (cols 1..25): tiles  48..72  ($F1 Bright White)
;   Row 18 (cols 1..25): tiles  74..98  ($31 Emerald)
;   Row 19 (cols 1..26): tiles 100..125 ($E1 Metallic Silver)
;   Row 21 (cols 1..29): tiles 126..154 ($B1 Bright Gold)
;   Row 23 (cols 1..29): tiles  16..44  ($71 Bright Cyan - STATIC, drawn ONCE!)
; ============================================================================
INIT_CONSOLE_STATIC:
    ; Clear Bank 2 PNT & stamp divider bezel on row 16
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

    ; Stamp fixed tile slots into Bank 2 PNT!
    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 25
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 74
    LD B, 25
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 19*32 + 1
    LD A, 100
    LD B, 26
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 21*32 + 1
    LD A, 126
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 23*32 + 1
    LD A, 16
    LD B, 29
    CALL FILL_SEQ_PNT

    ; Pre-fill Bank 2 PCT colors ONCE (never touched again during gameplay!)
    LD D, 16
    LD B, 29
    LD A, $71               ; Row 23: Bright Cyan
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 25
    LD A, $F1               ; Row 17: Bright White
    CALL FILL_PCT2_RUN
    LD D, 74
    LD B, 25
    LD A, $31               ; Row 18: Emerald
    CALL FILL_PCT2_RUN
    LD D, 100
    LD B, 26
    LD A, $E1               ; Row 19: Silver
    CALL FILL_PCT2_RUN
    LD D, 126
    LD B, 29
    LD A, $B1               ; Row 21: Gold
    CALL FILL_PCT2_RUN

    ; Draw Static Row 23 Controls ONCE!
    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_PGT2

    ; Upload Bank 2 PNT (256B) ONCE!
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

; Fill B tiles starting at Bank 2 tile ID D with color attribute A!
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

INIT_GAME:
    LD A, 1
    LD (STAGE_NUM), A
    LD HL, 0
    LD (CB_SCORE), HL
    LD A, 100
    LD (PL_ARMOR), A
    CALL INIT_STAGE
    RET

INIT_STAGE:
    XOR A
    LD (CB_MODE), A
    LD (ROLL_TMR), A
    LD (FIRE_CD), A
    LD (GR_ACT), A
    LD (EB_ACT), A
    LD (BL_TMR), A
    LD (COMBO_CNT), A
    LD (MSG_ID), A
    LD A, 128
    LD (PL_X), A
    LD (AIM_X), A
    LD A, 52
    LD (AIM_Y), A
    LD A, 4
    LD (GRENADES), A
    LD A, 10
    LD (EN_GAUGE), A

    ; Build 32x16 Destructible Battlefield into BG_MAP!
    LD HL, BG_MAP
    LD BC, 64
    LD A, 0
    CALL FILL_HL_BC_A
    LD BC, 32
    LD A, 1
    CALL FILL_HL_BC_A
    LD BC, 32
    LD A, 2
    CALL FILL_HL_BC_A
    LD BC, 128
    LD A, 3
    CALL FILL_HL_BC_A
    LD BC, 32
    LD A, 4
    CALL FILL_HL_BC_A
    LD BC, 224
    LD A, 3
    CALL FILL_HL_BC_A

    ; Stamp 3 Destructible Brick Fortress Bunkers
    LD B, 3
    CALL STAMP_BUNKER_COL
    LD B, 13
    CALL STAMP_BUNKER_COL
    LD B, 23
    CALL STAMP_BUNKER_COL

    ; Stamp 4 Destructible Foreground Sandbag Cover Walls
    LD HL, BG_MAP + 12*32 + 3
    LD A, 9
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    LD HL, BG_MAP + 12*32 + 10
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    LD HL, BG_MAP + 12*32 + 18
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    LD HL, BG_MAP + 12*32 + 25
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A

    ; Spawn Armored Enemy Tank patrolling rows 9..10
    LD A, 1
    LD (TK_ACT), A
    LD A, 6
    LD (TK_COL), A
    LD A, 1
    LD (TK_DIR), A
    LD A, 6
    LD (TK_HP), A

    ; Spawn 2 Active Enemy Soldiers
    LD A, 1
    LD (EN0 + 0), A
    LD A, 72
    LD (EN0 + 1), A
    LD A, 52
    LD (EN0 + 2), A
    LD A, 1
    LD (EN0 + 3), A
    LD A, 2
    LD (EN0 + 4), A
    LD A, 45
    LD (EN0 + 5), A

    LD A, 1
    LD (EN1 + 0), A
    LD A, 184
    LD (EN1 + 1), A
    LD A, 66
    LD (EN1 + 2), A
    LD A, -1 & $FF
    LD (EN1 + 3), A
    LD A, 2
    LD (EN1 + 4), A
    LD A, 70
    LD (EN1 + 5), A

    ; Trigger initial battlefield + full HUD refresh!
    LD A, 1
    LD (BG_DIRTY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

FILL_HL_BC_A:
.f_l:
    LD (HL), A
    INC HL
    DEC BC
    LD A, B
    OR C
    RET Z
    DEC HL
    LD A, (HL)
    INC HL
    JR .f_l

STAMP_BUNKER_COL:
    LD E, B
    LD D, 0
    LD HL, BG_MAP + 4*32
    ADD HL, DE
    LD C, 4
.sb_r:
    PUSH HL
    LD A, C
    CP 4
    LD A, 6
    JR Z, .sb_f
    LD A, 5
.sb_f:
    LD B, 6
.sb_x:
    LD (HL), A
    INC HL
    DJNZ .sb_x
    POP HL
    LD DE, 32
    ADD HL, DE
    DEC C
    JR NZ, .sb_r
    RET

COMPOSITE_BATTLEFIELD:
    LD HL, BG_MAP
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD A, (TK_ACT)
    OR A
    RET Z
    LD A, (TK_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 9*32
    ADD HL, DE
    LD (HL), 11
    INC HL
    LD (HL), 12
    INC HL
    LD (HL), 13
    LD DE, 30
    ADD HL, DE
    LD (HL), 14
    INC HL
    LD (HL), 15
    INC HL
    LD (HL), 16
    RET

; ============================================================================
; SNAPPY 60FPS CABAL GAMEPLAY (4px CROSSHAIR, 3px TRACKING, 4f MG, 4px ROLL!)
; ============================================================================
CABAL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    CALL INIT_GAME
    LD A, 1
    CALL PLAY_SFX
    RET

.md_c:
    LD A, (CB_MODE)
    OR A
    JR Z, .cb_play
    CP 1
    RET NZ
    LD HL, STATE_TMR
    DEC (HL)
    RET NZ
    LD HL, STAGE_NUM
    INC (HL)
    CALL INIT_STAGE
    RET

.cb_play:
    LD A, (FIRE_CD)
    OR A
    JR Z, .t1
    DEC A
    LD (FIRE_CD), A
.t1:
    LD A, (BL_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (BL_TMR), A
.t2:
    ; 1) Snappy Combat Dodge Roll [C] (4px/frame invulnerable dash!)
    LD A, (ROLL_TMR)
    OR A
    JR Z, .chk_rl
    DEC A
    LD (ROLL_TMR), A
    LD A, (ROLL_DIR)
    LD B, A
    LD A, (PL_X)
    ADD A, B
    CP 24
    JR C, .aim_ctl
    CP 232
    JR NC, .aim_ctl
    LD (PL_X), A
    JR .aim_ctl

.chk_rl:
    LD A, (K_ROLL)
    LD HL, OLD_ROLL
    CALL EDGE_KEY
    OR A
    JR Z, .aim_ctl
    LD A, 14
    LD (ROLL_TMR), A
    LD A, (K_L)
    OR A
    LD A, 4
    JR Z, .rl_d
    LD A, -4 & $FF
.rl_d:
    LD (ROLL_DIR), A
    LD A, 5
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX

.aim_ctl:
    ; 2) Ultra-Responsive 4px/frame Free-Aim Crosshair Sight!
    LD A, (K_L)
    OR A
    JR Z, .a_r
    LD A, (AIM_X)
    SUB 4
    CP 16
    JR C, .a_r
    LD (AIM_X), A
.a_r:
    LD A, (K_R)
    OR A
    JR Z, .a_u
    LD A, (AIM_X)
    ADD A, 4
    CP 240
    JR NC, .a_u
    LD (AIM_X), A
.a_u:
    LD A, (K_U)
    OR A
    JR Z, .a_d
    LD A, (AIM_Y)
    SUB 4
    CP 24
    JR C, .a_d
    LD (AIM_Y), A
.a_d:
    LD A, (K_D)
    OR A
    JR Z, .pl_trk
    LD A, (AIM_Y)
    ADD A, 4
    CP 92
    JR NC, .pl_trk
    LD (AIM_Y), A

.pl_trk:
    ; Commando tracks crosshair X at crisp 3px/frame when not firing/rolling!
    LD A, (K_FIRE)
    OR A
    JR NZ, .do_fire
    LD A, (ROLL_TMR)
    OR A
    JR NZ, .do_gren
    LD A, (AIM_X)
    LD B, A
    LD A, (PL_X)
    SUB B
    JR Z, .do_gren
    JR C, .pt_r
    CP 3
    JR C, .pt_eq
    LD A, (PL_X)
    SUB 3
    LD (PL_X), A
    JR .do_gren
.pt_r:
    NEG
    CP 3
    JR C, .pt_eq
    LD A, (PL_X)
    ADD A, 3
    LD (PL_X), A
    JR .do_gren
.pt_eq:
    LD A, B
    LD (PL_X), A
    JR .do_gren

.do_fire:
    ; 3) [Z/SPACE]: Rapid MG-55 Machine Gun (4-frame cadence!)
    LD A, (FIRE_CD)
    OR A
    JR NZ, .do_gren
    LD A, 4
    LD (FIRE_CD), A
    LD A, (AIM_X)
    LD (BL_X), A
    LD A, (AIM_Y)
    LD (BL_Y), A
    LD A, 3
    LD (BL_TMR), A
    LD A, 15
    LD (BL_COL), A
    LD A, 2
    CALL PLAY_SFX

    LD A, (AIM_X)
    LD B, A
    LD A, (AIM_Y)
    LD C, A
    LD D, 1
    CALL APPLY_IMPACT_BCD

.do_gren:
    ; 4) [X]: Launch High-Arcing 3D Hand Grenade!
    LD A, (K_GREN)
    LD HL, OLD_GREN
    CALL EDGE_KEY
    OR A
    JR Z, .step_gr
    LD A, (GR_ACT)
    OR A
    JR NZ, .step_gr
    LD A, (GRENADES)
    OR A
    JR Z, .step_gr
    DEC A
    LD (GRENADES), A
    LD HL, HUD_DIRTY
    SET 1, (HL)             ; Refresh Row 18 grenades count!
    LD A, 1
    LD (GR_ACT), A
    LD A, (PL_X)
    LD (GR_X), A
    LD A, 104
    LD (GR_Y), A
    LD A, (AIM_X)
    LD (GR_TX), A
    LD A, (AIM_Y)
    LD (GR_TY), A
    LD A, 16
    LD (GR_TMR), A
    LD A, 1
    CALL PLAY_SFX

.step_gr:
    LD A, (GR_ACT)
    OR A
    JR Z, .step_tk
    LD A, (GR_X)
    LD HL, GR_TX
    SUB (HL)
    SRA A
    SRA A
    LD B, A
    LD A, (GR_X)
    SUB B
    LD (GR_X), A

    LD A, (GR_Y)
    LD HL, GR_TY
    SUB (HL)
    SRA A
    SRA A
    LD B, A
    LD A, (GR_Y)
    SUB B
    LD (GR_Y), A

    LD HL, GR_TMR
    DEC (HL)
    JR NZ, .step_tk
    ; GRENADE DETONATION!!
    XOR A
    LD (GR_ACT), A
    LD A, (GR_TX)
    LD (BL_X), A
    LD B, A
    LD A, (GR_TY)
    LD (BL_Y), A
    LD C, A
    LD A, 14
    LD (BL_TMR), A
    LD A, 11
    LD (BL_COL), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 2
    CALL SET_MSG_A
    LD D, 4
    PUSH BC
    CALL APPLY_IMPACT_BCD
    POP BC
    PUSH BC
    LD A, B
    SUB 12
    LD B, A
    LD D, 3
    CALL APPLY_IMPACT_BCD
    POP BC
    LD A, B
    ADD A, 12
    LD B, A
    LD D, 3
    CALL APPLY_IMPACT_BCD

.step_tk:
    ; 5) Armored Enemy Tank Patrol (moves every 8 frames -> sets BG_DIRTY!)
    LD A, (TK_ACT)
    OR A
    JR Z, .step_ens
    LD A, (V_FRAME)
    AND 7
    JR NZ, .step_ens
    LD A, 1
    LD (BG_DIRTY), A
    LD A, (TK_COL)
    LD HL, TK_DIR
    ADD A, (HL)
    CP 2
    JR C, .tk_fl
    CP 27
    JR NC, .tk_fl
    LD (TK_COL), A
    JR .step_ens
.tk_fl:
    LD A, (TK_DIR)
    NEG
    LD (TK_DIR), A

.step_ens:
    LD IX, EN0
    CALL STEP_SOLDIER
    LD IX, EN1
    CALL STEP_SOLDIER

    LD A, (EB_ACT)
    OR A
    RET Z
    LD A, (EB_X)
    LD HL, EB_VX
    ADD A, (HL)
    LD (EB_X), A
    LD A, (EB_Y)
    ADD A, 2
    LD (EB_Y), A
    CP 96
    RET C
    LD A, (EB_X)
    SRL A
    SRL A
    SRL A
    LD E, A
    LD D, 0
    LD HL, BG_MAP + 12*32
    ADD HL, DE
    LD A, (HL)
    CP 9
    JR NZ, .eb_c2
    LD (HL), 10
    LD A, 1
    LD (BG_DIRTY), A
    XOR A
    LD (EB_ACT), A
    LD A, 3
    CALL PLAY_SFX
    RET
.eb_c2:
    CP 10
    JR NZ, .eb_pl
    LD (HL), 3
    LD A, 1
    LD (BG_DIRTY), A
    XOR A
    LD (EB_ACT), A
    LD A, 3
    CALL PLAY_SFX
    RET
.eb_pl:
    LD A, (EB_Y)
    CP 106
    RET C
    XOR A
    LD (EB_ACT), A
    LD A, (ROLL_TMR)
    OR A
    RET NZ
    LD A, (EB_X)
    LD HL, PL_X
    SUB (HL)
    BIT 7, A
    JR Z, .ep_d
    NEG
.ep_d:
    CP 14
    RET NC
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_ARMOR)
    SUB 20
    JR NC, .ar_ok
    XOR A
.ar_ok:
    LD (PL_ARMOR), A
    LD HL, HUD_DIRTY
    SET 2, (HL)             ; Refresh Row 19 Armor!
    OR A
    JR NZ, .ar_ht
    LD A, 2
    LD (CB_MODE), A
    LD A, 6
    CALL SET_MSG_A
    RET
.ar_ht:
    LD A, 4
    CALL SET_MSG_A
.eb_end:
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z                   ; Skip redundant HUD redraw if same message!
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 3, (HL)
    RET

STEP_SOLDIER:
    LD A, (IX+0)
    OR A
    JR NZ, .ss_mv
    LD A, (EN_GAUGE)
    OR A
    RET Z
    LD A, (V_FRAME)
    AND 31
    RET NZ
    LD (IX+0), 1
    LD A, (V_FRAME)
    AND 127
    ADD A, 48
    LD (IX+1), A
    LD (IX+4), 2
    LD (IX+5), 55
    RET
.ss_mv:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ss_fr
    LD A, (IX+1)
    ADD A, (IX+3)
    CP 24
    JR C, .ss_fl
    CP 232
    JR NC, .ss_fl
    LD (IX+1), A
    JR .ss_fr
.ss_fl:
    LD A, (IX+3)
    NEG
    LD (IX+3), A
.ss_fr:
    LD A, (IX+5)
    OR A
    JR Z, .ss_sh
    DEC (IX+5)
    RET
.ss_sh:
    LD (IX+5), 68
    LD A, (EB_ACT)
    OR A
    RET NZ
    LD A, 1
    LD (EB_ACT), A
    LD A, (IX+1)
    LD (EB_X), A
    LD A, (IX+2)
    LD (EB_Y), A
    LD HL, PL_X
    LD A, (HL)
    SUB (IX+1)
    SRA A
    SRA A
    SRA A
    SRA A
    SRA A
    LD (EB_VX), A
    RET

APPLY_IMPACT_BCD:
    LD A, (EB_ACT)
    OR A
    JR Z, .ai_e0
    LD A, (EB_X)
    SUB B
    CALL ABS_A
    CP 14
    JR NC, .ai_e0
    LD A, (EB_Y)
    SUB C
    CALL ABS_A
    CP 14
    JR NC, .ai_e0
    XOR A
    LD (EB_ACT), A

.ai_e0:
    LD IX, EN0
    CALL HIT_SOLDIER_BCD
    LD IX, EN1
    CALL HIT_SOLDIER_BCD

    LD A, (TK_ACT)
    OR A
    JR Z, .ai_bk
    LD A, C
    CP 68
    JR C, .ai_bk
    CP 92
    JR NC, .ai_bk
    LD A, (TK_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 12
    SUB B
    CALL ABS_A
    CP 20
    JR NC, .ai_bk
    LD A, (TK_HP)
    SUB D
    JR Z, .tk_kl
    JR C, .tk_kl
    LD (TK_HP), A
    JR .ai_bk
.tk_kl:
    XOR A
    LD (TK_ACT), A
    LD A, 1
    LD (BG_DIRTY), A
    LD DE, 500
    CALL ADD_SCORE_DE
    CALL DEC_EN_GAUGE
    CALL DEC_EN_GAUGE
    LD A, 1
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX

.ai_bk:
    LD A, C
    SRL A
    SRL A
    SRL A
    CP 12
    RET NC
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    SRL A
    SRL A
    SRL A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, BG_MAP
    ADD HL, DE
    LD A, (HL)
    CP 6
    JR Z, .bk_d1
    CP 5
    JR Z, .bk_d1
    CP 7
    RET NZ
    LD (HL), 8
    LD A, 1
    LD (BG_DIRTY), A
    LD DE, 150
    CALL ADD_SCORE_DE
    CALL DEC_EN_GAUGE
    RET
.bk_d1:
    LD A, 1
    LD (BG_DIRTY), A
    LD A, D
    CP 3
    JR NC, .bk_ob
    LD (HL), 7
    RET
.bk_ob:
    LD (HL), 8
    LD DE, 150
    CALL ADD_SCORE_DE
    CALL DEC_EN_GAUGE
    RET

HIT_SOLDIER_BCD:
    LD A, (IX+0)
    OR A
    RET Z
    LD A, (IX+1)
    SUB B
    CALL ABS_A
    CP 14
    RET NC
    LD A, (IX+2)
    SUB C
    CALL ABS_A
    CP 16
    RET NC
    LD A, (IX+4)
    SUB D
    JR Z, .hs_k
    JR C, .hs_k
    LD (IX+4), A
    RET
.hs_k:
    LD (IX+0), 0
    LD HL, COMBO_CNT
    INC (HL)
    LD DE, 200
    CALL ADD_SCORE_DE
    CALL DEC_EN_GAUGE
    LD A, 1
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

DEC_EN_GAUGE:
    LD A, (EN_GAUGE)
    OR A
    RET Z
    DEC A
    LD (EN_GAUGE), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    OR A
    RET NZ
    LD A, 1
    LD (CB_MODE), A
    LD A, 65
    LD (STATE_TMR), A
    LD DE, 1000
    CALL ADD_SCORE_DE
    LD A, 3
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

ADD_SCORE_DE:
    LD HL, (CB_SCORE)
    ADD HL, DE
    LD (CB_SCORE), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

ABS_A:
    BIT 7, A
    RET Z
    NEG
    RET

; ============================================================================
; HARDWARE SPRITES (SILKY 60FPS EVERY FRAME!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    LD A, (AIM_Y)
    SUB 8
    LD (IY+0), A
    LD A, (AIM_X)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 0
    LD A, (K_FIRE)
    OR A
    LD A, 3
    JR Z, .s0_c
    LD A, 9
.s0_c:
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

    LD A, (BL_TMR)
    OR A
    JR Z, .s_e0
    LD A, (BL_Y)
    SUB 8
    LD (IY+0), A
    LD A, (BL_X)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 20
    LD A, (BL_COL)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

.s_e0:
    LD A, (EN0 + 0)
    OR A
    JR Z, .s_e1
    LD A, (EN0 + 2)
    SUB 8
    LD (IY+0), A
    LD A, (EN0 + 1)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 12
    LD (IY+3), 8
    LD DE, 4
    ADD IY, DE

.s_e1:
    LD A, (EN1 + 0)
    OR A
    JR Z, .s_gr
    LD A, (EN1 + 2)
    SUB 8
    LD (IY+0), A
    LD A, (EN1 + 1)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 12
    LD (IY+3), 9
    LD DE, 4
    ADD IY, DE

.s_gr:
    LD A, (GR_ACT)
    OR A
    JR Z, .s_eb
    LD A, (GR_TMR)
    SUB 8
    CALL ABS_A
    LD B, A
    LD A, 8
    SUB B
    ADD A, A
    LD B, A
    LD A, (GR_Y)
    SUB B
    SUB 8
    LD (IY+0), A
    LD A, (GR_X)
    SUB 8
    LD (IY+1), A
    LD (IY+2), 16
    LD (IY+3), 7
    LD DE, 4
    ADD IY, DE
    JR .s_pl
.s_eb:
    LD A, (EB_ACT)
    OR A
    JR Z, .s_pl
    LD A, (EB_Y)
    SUB 6
    LD (IY+0), A
    LD A, (EB_X)
    SUB 6
    LD (IY+1), A
    LD (IY+2), 16
    LD (IY+3), 15
    LD DE, 4
    ADD IY, DE

.s_pl:
    LD (IY+0), 106
    LD A, (PL_X)
    SUB 8
    LD (IY+1), A
    LD A, (ROLL_TMR)
    OR A
    LD A, 4
    JR Z, .sp_p
    LD A, 8
.sp_p:
    LD (IY+2), A
    LD A, (ROLL_TMR)
    OR A
    LD A, 15
    JR Z, .sp_c
    LD A, 7
.sp_c:
    LD (IY+3), A
    LD (IY+4), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 28
    OTIR
    RET

; ============================================================================
; ULTRA-FAST DIRTY-ONLY HUD STREAMER (DIRECT PGT2 STREAMING -> ~380T/TILE!)
; Updates AT MOST 1 dirty row per frame so peak frame time stays < 28,000T!!
; ============================================================================
RENDER_HUD_DIRTY:
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .do_r17
    BIT 1, (HL)
    JP NZ, .do_r18
    BIT 2, (HL)
    JP NZ, .do_r19
    BIT 3, (HL)
    JP NZ, .do_r21
    RET

.do_r17:
    RES 0, (HL)
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 51
    LDIR
    LD A, (STAGE_NUM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 23
    CALL FMT2_TO_DE
    LD HL, (CB_SCORE)
    LD DE, LINE_STR + 33
    CALL FMT5_TO_DE
    LD A, (COMBO_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 46
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD A, 48                ; Row 17 fixed tile slot 48..72
    JP STREAM_STR4_PGT2

.do_r18:
    RES 1, (HL)
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 51
    LDIR
    LD HL, LINE_STR + 13
    LD A, (EN_GAUGE)
    LD C, A
    LD B, 10
.eg_l:
    LD A, C
    OR A
    JR Z, .eg_d
    LD (HL), '#'
    DEC C
    JR .eg_n
.eg_d:
    LD (HL), '-'
.eg_n:
    INC HL
    DJNZ .eg_l
    LD A, (EN_GAUGE)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 25
    CALL FMT2_TO_DE
    LD A, (GRENADES)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 41
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD A, 74                ; Row 18 fixed tile slot 74..98
    JP STREAM_STR4_PGT2

.do_r19:
    RES 2, (HL)
    LD HL, TPL_R19
    LD DE, LINE_STR
    LD BC, 53
    LDIR
    LD A, (PL_ARMOR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 6
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD A, 100               ; Row 19 fixed tile slot 100..125
    JP STREAM_STR4_PGT2

.do_r21:
    RES 3, (HL)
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
    LD A, 126               ; Row 21 fixed tile slot 126..154
    JP STREAM_STR4_PGT2

; Stream null-terminated string HL into sequential Bank 2 PGT tiles starting at tile ID A!
; Sets VDP write address ONCE -> auto-increments across consecutive tiles!
; Uses pre-shifted DATA_FONT4_R -> ONLY ~380 T-states per tile (6.8x faster than old PUT_STR4_B2!)
STREAM_STR4_PGT2:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR         ; Set VRAM write address ONCE for entire string!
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
    PUSH HL                 ; save string pointer
    ; DE_glyph = DATA_FONT4 + (D - 32)*8
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL                 ; save left glyph ptr
    ; HL_glyph = DATA_FONT4_R + (E - 32)*8
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE                  ; DE = left glyph, HL = right glyph (pre-shifted!)
    LD B, 8
.pk_r:
    LD A, (DE)              ; 7T
    OR (HL)                 ; 7T
    OUT (VDP_DATA), A       ; 11T (50T between writes -> 100% TMS9918A active-display safe!)
    INC DE                  ; 6T
    INC HL                  ; 6T
    DJNZ .pk_r              ; 13T
    POP HL
    JR .ss_l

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
    LD (K_FIRE), A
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
    LD (K_FIRE), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_GREN), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_ROLL), A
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
    LD (K_FIRE), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 16
    JR Z, .st
    LD A, 6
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
    JR Z, .s_mg
    CP 4
    JR Z, .s_ex
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $40
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_mg:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 8
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_ex:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 28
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

TPL_R17:    DB "OPERATION CABAL  STAGE:01  SCORE:00000  COMBO:00  ", 0
TPL_R18:    DB "ENEMY GAUGE:[##########] 10/10  GRENADES:04       ", 0
TPL_R19:    DB "ARMOR:100%  WEAPON:MG-55  COVER:SANDBAG  [60FPS-TPS]", 0
STR_CTRL:   DB "ARROWS:AIM/MOVE [Z]:MG-FIRE [X]:GRENADE [C]:ROLL [R]:NEW  ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:        DB "DESTROY ENEMY TROOPS, TANKS & FORTRESS BUNKERS TO CLEAR!  ", 0
M_1:        DB "DIRECT HIT!! HOSTILE TARGET NEUTRALIZED! KEEP FIRING!     ", 0
M_2:        DB "GRENADE DETONATION!! MASSIVE AREA DEMOLITION!!            ", 0
M_3:        DB "STAGE CLEAR!! FORTRESS COLLAPSED! +1000 BONUS! NEXT WAVE! ", 0
M_4:        DB "TAKING ENEMY FIRE!! USE SANDBAG COVER OR [C] DODGE ROLL!  ", 0
M_5:        DB "COMBAT DODGE ROLL!! EVADING INCOMING ENEMY FIRE!          ", 0
M_6:        DB "COMMANDO DOWN!! MISSION FAILED - PRESS [R] TO RETRY!      ", 0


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
    INCBIN "build/wave6_assets/cb_pgt.bin"
DATA_PCT:
    INCBIN "build/wave6_assets/cb_pct.bin"
DATA_PGT2:
    INCBIN "build/wave6_assets/cb_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave6_assets/cb_pct2.bin"
DATA_SGT:
    INCBIN "build/wave6_assets/cb_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave6_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave6_assets/font4x8_r.bin"
