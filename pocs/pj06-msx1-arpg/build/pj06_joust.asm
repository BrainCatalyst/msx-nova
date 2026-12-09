; PJ06 JOUST 8x8 — MSX1 SCREEN 2 32KB Flat ROM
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

RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 HUD mirror
RAM_SAT_BUF EQU $C800       ; 128B SAT shadow
RAM_ENEMIES EQU $C900       ; 4 enemies x 8B (STATE, X, Y, VX, VY, TMR, COL, DIR)

VAR_BASE    EQU $CA00
V_FRAME     EQU $CA00
V_RNG       EQU $CA01
V_KEY_L     EQU $CA02
V_KEY_R     EQU $CA03
V_KEY_FLAP  EQU $CA04
V_KEY_FLP_O EQU $CA05
V_KEY_AUTO  EQU $CA06
V_AUTO_TMR  EQU $CA07

PL_X_LO     EQU $CA10
PL_X        EQU $CA11       ; pixel X (0..255, wraps!)
PL_Y_LO     EQU $CA12
PL_Y        EQU $CA13       ; pixel Y (0..120)
PL_VX       EQU $CA14       ; signed -96..+96
PL_VY       EQU $CA15       ; signed -64..+64
PL_DIR      EQU $CA16       ; 0=Right, 1=Left
PL_FLAP_TMR EQU $CA17
PL_INV      EQU $CA18

G_SCORE     EQU $CA20       ; 2B (units of 10 pts)
G_WAVE      EQU $CA22
G_LIVES     EQU $CA23
G_EGGS      EQU $CA24
HUD_DIRTY   EQU $CA25

SFX_TMR     EQU $CA28
SFX_TYPE    EQU $CA29
BGM_TMR     EQU $CA2A
BGM_IDX     EQU $CA2B

TW_ACTIVE   EQU $CA30
TW_IDX      EQU $CA31
TW_X        EQU $CA32
TW_TMR      EQU $CA33
LOG_BUF_0   EQU $CA40       ; 52B
LOG_BUF_1   EQU $CA74       ; 52B
LOG_BUF_2   EQU $CAA8       ; 52B

TMP_0       EQU $CB00
TMP_1       EQU $CB01
TMP_2       EQU $CB02
TMP_3       EQU $CB03
NUM_STR     EQU $CB10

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
    LD B, $E0               ; 8x8 sprites, 16KB VRAM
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

    ; Load BG tiles 0..31 (256B) into Bank 0 & Bank 1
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
    ; Load Sprites (128B) into VRAM_SGT ($3800)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load Static 32x16 Arena into VRAM_PNT ($1800)
    LD HL, DATA_ARENA
    LD DE, VRAM_PNT
    LD BC, 512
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

    CALL JOUST_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL BUILD_SAT
    DI
    CALL BLIT_SAT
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
    CALL JOUST_UPDATE_PLAYER
    CALL JOUST_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

JOUST_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $4B
    LD (V_RNG), A
    LD A, 1
    LD (G_WAVE), A
    LD A, 3
    LD (G_LIVES), A
    CALL JOUST_RESPAWN_PLAYER
    CALL JOUST_SPAWN_WAVE
    CALL HUD_INIT_STATIC
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

JOUST_RESPAWN_PLAYER:
    LD A, 124
    LD (PL_X), A
    LD A, 112
    LD (PL_Y), A
    XOR A
    LD (PL_X_LO), A
    LD (PL_Y_LO), A
    LD (PL_VX), A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD A, 45
    LD (PL_INV), A
    RET

JOUST_SPAWN_WAVE:
    ; Spawn 4 Buzzard Knights at distinct ledges!
    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 32
    LDIR
    RET

; 4 Enemies x 8B: STATE(1=fly), X, Y, VX(signed), VY(signed), TMR, COL, DIR
EN_INIT_TBL:
    DB 1,  24,  24,  1,  0,  0, $08, 0   ; Red Bounder top-left
    DB 1, 224,  24, $FF, 0,  8, $0D, 1   ; Magenta Hunter top-right
    DB 1, 120,  48,  1,  0, 16, $0A, 0   ; Yellow Bounder upper-center
    DB 1,  36,  80, $FF, 0, 24, $08, 1   ; Red Bounder mid-left

; Check if pixel (B=x, C=y) is on solid ledge (tile 2, 3, 4) -> NZ if solid, Z if air/lava
CHECK_LEDGE:
    LD A, C
    CP 128
    JR NC, .cl_air
    RRCA
    RRCA
    RRCA
    AND $0F                 ; row 0..15
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row*32
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F                 ; col 0..31
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_ARENA
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, .cl_air
    CP 5
    JR NC, .cl_air
    OR 1                    ; NZ = solid ledge!
    RET
.cl_air:
    XOR A
    RET

JOUST_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .no_inv
    DEC A
    LD (PL_INV), A
.no_inv:
    LD A, (PL_FLAP_TMR)
    OR A
    JR Z, .no_ft
    DEC A
    LD (PL_FLAP_TMR), A
.no_ft:
    ; Single-Flap edge trigger [Z/SPACE/UP] OR Auto-Flap hold [X]!
    LD A, (V_KEY_FLAP)
    LD B, A
    LD A, (V_KEY_FLP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_FLP_O), A
    LD A, C
    OR A
    JR NZ, .do_flap
    ; Auto-Flap [X]: fire every 7 frames while held!
    LD A, (V_KEY_AUTO)
    OR A
    JR Z, .rst_auto
    LD HL, V_AUTO_TMR
    LD A, (HL)
    OR A
    JR Z, .auto_fire
    DEC (HL)
    JR .no_flap
.auto_fire:
    LD (HL), 6
    JR .do_flap
.rst_auto:
    XOR A
    LD (V_AUTO_TMR), A
    JR .no_flap
.do_flap:
    LD A, $CC               ; -52 upward impulse!
    LD (PL_VY), A
    LD A, 8
    LD (PL_FLAP_TMR), A
    LD A, 1
    CALL PLAY_SFX
.no_flap:
    ; Horizontal thrust Left/Right
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_VX)
    SUB 4
    BIT 7, A
    JR Z, .sv_vl
    CP $A0                  ; clamp >= -96
    JR NC, .sv_vl
    LD A, $A0
.sv_vl:
    LD (PL_VX), A
    JR .apply_phys
.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .drag
    XOR A
    LD (PL_DIR), A
    LD A, (PL_VX)
    ADD A, 4
    BIT 7, A
    JR NZ, .sv_vr
    CP 97                   ; clamp <= +96
    JR C, .sv_vr
    LD A, 96
.sv_vr:
    LD (PL_VX), A
    JR .apply_phys
.drag:
    ; Gentle inertia drag every 4 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .apply_phys
    LD A, (PL_VX)
    OR A
    JR Z, .apply_phys
    BIT 7, A
    JR NZ, .dr_n
    DEC A
    JR .dr_s
.dr_n:
    INC A
.dr_s:
    LD (PL_VX), A

.apply_phys:
    ; Gravity: PL_VY += 3 (clamped <= +56)
    LD A, (PL_VY)
    ADD A, 3
    BIT 7, A
    JR NZ, .sv_vy
    CP 57
    JR C, .sv_vy
    LD A, 56
.sv_vy:
    LD (PL_VY), A

    ; Integrate X: PL_X_FP += sign_ext(PL_VX) * 4 (wraps naturally mod 256!)
    LD HL, (PL_X_LO)
    LD A, (PL_VX)
    CALL ADD_VEL_FP
    LD (PL_X_LO), HL

    ; Integrate Y: PL_Y_FP += sign_ext(PL_VY) * 4
    LD HL, (PL_Y_LO)
    LD A, (PL_VY)
    CALL ADD_VEL_FP
    ; Ceiling clamp (y >= 4)
    LD A, H
    CP 4
    JR NC, .yc_ok
    LD H, 4
    LD L, 0
    LD A, 8
    LD (PL_VY), A
.yc_ok:
    LD (PL_Y_LO), HL

    ; Platform landing check (only when falling: PL_VY >= 0)
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .chk_lava
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .chk_lava
    ; Land on top of ledge!
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_Y_LO), A
    LD (PL_VY), A
    RET

.chk_lava:
    LD A, (PL_Y)
    CP 112
    RET C
    ; Hit molten lava!
    LD A, (PL_INV)
    OR A
    JR NZ, .lv_bnc
    CALL PLAYER_HIT
    RET
.lv_bnc:
    LD A, $D0
    LD (PL_VY), A
    RET

; Add signed 8-bit A * 4 to 16-bit HL
ADD_VEL_FP:
    LD E, A
    LD D, 0
    BIT 7, A
    JR Z, .avp
    LD D, $FF
.avp:
    SLA E
    RL D
    SLA E
    RL D
    ADD HL, DE
    RET

PLAYER_HIT:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .ph_ok
    LD A, 3                 ; PoC loop: restore 3 lives
.ph_ok:
    LD (G_LIVES), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL JOUST_RESPAWN_PLAYER
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

JOUST_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 4
    XOR A
    LD (TMP_1), A           ; alive count
.eu_lp:
    PUSH BC
    LD A, (IX+0)            ; STATE
    OR A
    JP Z, .eu_next
    LD HL, TMP_1
    INC (HL)
    CP 2
    JR Z, .eu_egg

    ; --- STATE 1: Flying Buzzard Knight ---
    LD A, (V_FRAME)
    AND 1
    JP NZ, .ef_col
    ; Move X (wraps 0..255!)
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    ; AI Flap cycle
    INC (IX+5)
    LD A, (IX+5)
    AND 31
    JR NZ, .ef_g
    LD (IX+4), $FE          ; upward flap (-2)
    JR .ef_my
.ef_g:
    LD A, (IX+5)
    AND 7
    JR NZ, .ef_my
    LD A, (IX+4)
    INC A
    CP 2
    JR Z, .ef_my
    LD (IX+4), A
.ef_my:
    LD A, (IX+2)
    ADD A, (IX+4)
    CP 8
    JR NC, .ef_y1
    LD A, 8
    LD (IX+4), 1
.ef_y1:
    CP 108
    JR C, .ef_y2
    LD A, 108
    LD (IX+4), $FE
.ef_y2:
    LD (IX+2), A
    ; Ledge landing check
    LD B, (IX+1)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .ef_col
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    SUB 8
    LD (IX+2), A
    LD (IX+4), 0
    JR .ef_col

.eu_egg:
    ; --- STATE 2: Falling / Resting Egg ---
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ef_col
    LD A, (IX+2)
    ADD A, 2
    CP 112
    JR C, .eg_l
    LD A, 112
.eg_l:
    LD (IX+2), A
    LD B, (IX+1)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .ef_col
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    SUB 8
    LD (IX+2), A

.ef_col:
    ; Check collision with Player (|PL_X - EN_X| < 8 && |PL_Y - EN_Y| < 8)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .dxp
    NEG
.dxp:
    CP 8
    JP NC, .eu_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .dyp
    NEG
.dyp:
    CP 8
    JP NC, .eu_next

    ; Collided! Is it an Egg (STATE=2)?
    LD A, (IX+0)
    CP 2
    JR NZ, .joust_duel
    ; Collect Egg! +500 pts!
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_EGGS
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_EGG
    CALL LOG_PUSH
    JR .eu_next

.joust_duel:
    ; Compare Heights: PL_Y vs EN_Y!
    LD A, (PL_Y)
    ADD A, 2
    CP (IX+2)
    JR C, .pl_wins          ; PL_Y + 2 < EN_Y -> Player HIGHER -> WIN!
    LD A, (IX+2)
    ADD A, 2
    CP (IX+2)               ; dummy? no, compare with PL_Y!
    LD A, (IX+2)
    ADD A, 2
    LD C, A
    LD A, (PL_Y)
    CP C
    JR NC, .en_wins         ; EN_Y + 2 <= PL_Y -> Enemy HIGHER!
    ; Same height -> Bounce apart!
    LD A, (PL_VX)
    NEG
    LD (PL_VX), A
    LD A, (IX+3)
    NEG
    LD (IX+3), A
    LD A, 1
    CALL PLAY_SFX
    JR .eu_next

.pl_wins:
    ; Enemy turns into Egg!
    LD (IX+0), 2
    LD (IX+6), $0F          ; White Egg
    LD A, $D8               ; Player slight upward bounce!
    LD (PL_VY), A
    LD HL, (G_SCORE)
    LD DE, 25
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WIN
    CALL LOG_PUSH
    JR .eu_next

.en_wins:
    LD A, (PL_INV)
    OR A
    JR NZ, .eu_next
    CALL PLAYER_HIT

.eu_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .eu_lp

    ; Check Wave Clear (alive == 0)
    LD A, (TMP_1)
    OR A
    RET NZ
    LD HL, G_WAVE
    INC (HL)
    CALL JOUST_SPAWN_WAVE
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WAVE
    CALL LOG_PUSH
    RET

BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Player Ostrich Knight (blinks when invincible)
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
    LD A, (PL_DIR)
    ADD A, A                ; 0 or 2
    LD B, A
    LD A, (PL_FLAP_TMR)
    OR A
    JR Z, .p_wd
    LD A, B
    JR .p_sp
.p_wd:
    LD A, B
    INC A
.p_sp:
    LD (HL), A
    INC HL
    LD (HL), $07            ; Bright Cyan Player Knight!
    INC HL
.sk_pl:
    ; Sprites 1..4: Enemies / Eggs
    LD IX, RAM_ENEMIES
    LD B, 4
.bs_lp:
    LD A, (IX+0)
    OR A
    JR Z, .bs_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+0)
    CP 2
    JR Z, .bs_eg
    ; Flying buzzard pattern 4..7
    LD A, (IX+3)
    BIT 7, A
    LD A, 4
    JR Z, .bs_f
    LD A, 6
.bs_f:
    LD C, A
    LD A, (V_FRAME)
    AND 8
    JR Z, .bs_p
    INC C
.bs_p:
    LD (HL), C
    JR .bs_c
.bs_eg:
    LD (HL), 8              ; Egg sprite
.bs_c:
    INC HL
    LD A, (IX+6)
    LD (HL), A
    INC HL
.bs_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .bs_lp
    LD (HL), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_FLAP), A
    LD (V_KEY_AUTO), A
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
    BIT 5, B                ; UP = Single Flap
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_FLAP), A
.nu:
    BIT 0, B                ; SPACE = Single Flap
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_FLAP), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z = Single Flap
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_FLAP), A
.nz:
    BIT 5, B                ; X = Auto-Flap!
    JR NZ, .nj
    LD A, 1
    LD (V_KEY_AUTO), A
.nj:
    LD A, 3
    CALL GTTRIG             ; Joypad Button B = Auto-Flap!
    OR A
    JR Z, .nj2
    LD A, 1
    LD (V_KEY_AUTO), A
.nj2:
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
    LD (V_KEY_FLAP), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_FLAP), A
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
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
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
    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 196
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

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SCORE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_WAVE
    LD B, 136
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_WAVE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 168
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_LIVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_EGGS
    LD B, 136
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_EGGS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 168
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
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
    LD A, 8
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
    LD E, $88
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Wing flap!
    LD A, 4
    LD E, $60
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; Joust win / Egg chime!
    LD A, 4
    LD E, $24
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

STR_TITLE:     DB "JOUST 8X8", 0
STR_BADGE:     DB "[60FPS]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_WAVE:      DB "WAVE", 0
STR_LIVES:     DB "LIVES", 0
STR_EGGS:      DB "EGGS", 0
STR_KEY_GUIDE: DB "[L/R]MOVE  [Z/SP/UP]FLAP  [X]AUTO-FLAP", 0

MSG_B1:        DB "> JOUST 8X8 (MSX1 SCREEN 2) READY.", 0
MSG_B2:        DB "> FLY HIGHER THAN RIVALS TO UNHORSE THEM!", 0
MSG_B3:        DB "> COLLECT FALLING EGGS BEFORE THEY HATCH!", 0
MSG_WIN:       DB "> JOUST WIN! +250! SWOOP FOR THE EGG!", 0
MSG_EGG:       DB "> EGG COLLECTED! +500 BONUS!", 0
MSG_HIT:       DB "> UNHORSED! RESPAWNING ON CENTER PAD...", 0
MSG_WAVE:      DB "> WAVE CLEARED! NEW BUZZARDS INCOMING!", 0

DATA_ARENA:
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0
    DB 2,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,2
    DB 0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,2,2,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 2,2,2,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,2,2,2
    DB 0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 5,5,5,5,5,5,5,5,3,3,3,3,3,3,4,4,4,4,3,3,3,3,3,3,5,5,5,5,5,5,5,5

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/joust_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/joust_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/joust_sgt.bin"
