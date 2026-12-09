; PJ06 DONKEY KONG 8x8 — Full-Height 22x24 Playfield + Right 10x24 Side Panel!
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

; 3-bank mirror for right 10-col side panel (tiles 32..111 = +$0100..+$037F per bank)
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (Bank0=$C000, Bank1=$C800, Bank2=$D000)
RAM_SAT_BUF EQU $D800       ; 128B SAT shadow
RAM_BARRELS EQU $D900       ; 6 barrels x 8B (ACTIVE, X, Y, VX, VY, JUMPED, TMR, PAD)

VAR_BASE    EQU $DA00
V_FRAME     EQU $DA00
V_RNG       EQU $DA01
V_KEY_L     EQU $DA02
V_KEY_R     EQU $DA03
V_KEY_U     EQU $DA04
V_KEY_D     EQU $DA05
V_KEY_JMP   EQU $DA06
V_KEY_JMP_O EQU $DA07

PL_X        EQU $DA10       ; pixel X (8..160)
PL_Y        EQU $DA11       ; pixel Y (0..184)
PL_VY       EQU $DA12       ; signed jump/fall velocity
PL_DIR      EQU $DA13       ; 0=R, 1=L
PL_ON_GND   EQU $DA14       ; 1=on girder
PL_CLIMB    EQU $DA15       ; 1=climbing ladder
PL_HAMMER   EQU $DA16       ; hammer timer (>0 active)
PL_INV      EQU $DA17
HAMMER_TAKEN EQU $DA18

G_SCORE     EQU $DA20       ; 2B (units of 10 pts)
G_STAGE     EQU $DA22
G_LIVES     EQU $DA23
G_BONUS     EQU $DA24       ; 50 -> 5000 pts countdown
BRL_SPAWN_T EQU $DA25
HUD_DIRTY   EQU $DA26

SFX_TMR     EQU $DA28
SFX_TYPE    EQU $DA29
TW_ACTIVE   EQU $DA30
TW_IDX      EQU $DA31
TW_X        EQU $DA32
TW_Y        EQU $DA33
TW_TMR      EQU $DA34
LOG_BUF_0   EQU $DA40       ; 24B
LOG_BUF_1   EQU $DA58       ; 24B
LOG_BUF_2   EQU $DA70       ; 24B

TMP_0       EQU $DB00
TMP_1       EQU $DB01
TMP_2       EQU $DB02
TMP_3       EQU $DB03
TMP_5       EQU $DB05
NUM_STR     EQU $DB10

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

    ; Load playfield tiles 0..31 into ALL 3 BANKS!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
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
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM
    ; Load Sprites (128B)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load full 32x24 PNT (768B)
    LD HL, DATA_STAGE_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL DK_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL DK_BUILD_SAT
    DI
    CALL DK_BLIT_SAT
    EI

    CALL DK_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL DK_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL DK_UPDATE_PLAYER
    CALL DK_UPDATE_BARRELS
    CALL PSG_UPDATE
    JP MAIN_LOOP

DK_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $63
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD A, 3
    LD (G_LIVES), A
    CALL DK_RESET_STAGE
    CALL DK_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL DK_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL DK_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL DK_LOG_PUSH
    RET

DK_RESET_STAGE:
    LD HL, RAM_BARRELS
    LD DE, RAM_BARRELS + 1
    LD BC, 47
    LD (HL), 0
    LDIR
    LD A, 28                ; Start on Ground Floor left-center (col 3.5, row 21)
    LD (PL_X), A
    LD A, 168               ; Standing on row 22 girder (22*8 - 8 = 168)
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD (PL_CLIMB), A
    LD (PL_HAMMER), A
    LD (HAMMER_TAKEN), A
    LD A, 1
    LD (PL_ON_GND), A
    LD A, 30
    LD (PL_INV), A
    LD A, 50
    LD (G_BONUS), A
    LD A, 25
    LD (BRL_SPAWN_T), A
    ; Restore hammer tile in VRAM PNT (row 12, col 4)
    LD HL, VRAM_PNT + 12*32 + 4
    DI
    CALL VDP_SET_WR
    LD A, 11
    OUT (VDP_DATA), A
    EI
    ; Pre-spawn 2 active barrels mid-stage so action starts immediately!
    LD IX, RAM_BARRELS
    LD (IX+0), 1
    LD (IX+1), 88
    LD (IX+2), 40           ; Top floor rolling right
    LD (IX+3), 1
    LD (IX+4), 0
    LD IX, RAM_BARRELS + 8
    LD (IX+0), 1
    LD (IX+1), 112
    LD (IX+2), 104          ; Floor 3 rolling right
    LD (IX+3), 1
    LD (IX+4), 0
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Lookup tile at pixel (B=x, C=y) in DATA_STAGE_PNT -> A
DK_GET_TILE:
    LD A, C
    CP 192
    JR NC, .gt_z
    RRCA
    RRCA
    RRCA
    AND $1F                 ; row 0..23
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
    LD DE, DATA_STAGE_PNT
    ADD HL, DE
    LD A, (HL)
    RET
.gt_z:
    XOR A
    RET

DK_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    LD A, (PL_HAMMER)
    OR A
    JR Z, .nh
    DEC A
    LD (PL_HAMMER), A
.nh:
    ; Check Ladder climb entry [UP/DOWN]
    LD A, (V_KEY_U)
    OR A
    JR Z, .chk_dn
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL DK_GET_TILE
    CP 2                    ; Ladder!
    JR NZ, .chk_dn
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD HL, PL_Y
    DEC (HL)
    ; Snap X softly to ladder column
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    JP .chk_goal

.chk_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_cl_exit
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 9
    LD C, A
    CALL DK_GET_TILE
    CP 2
    JR NZ, .chk_cl_exit
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD HL, PL_Y
    INC (HL)
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    JP .chk_goal

.chk_cl_exit:
    ; If climbing and not pressing U/D, check if L/R pressed to step off onto girder
    LD A, (PL_CLIMB)
    OR A
    JR Z, .walk_lr
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    JP Z, .chk_goal
    ; Can step off if girder is right under feet!
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped girder tiles 12..16!
    JP C, .chk_goal
    XOR A
    LD (PL_CLIMB), A

.walk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .wr
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 10
    JR C, .chk_jmp
    DEC A
    LD (PL_X), A
    JR .chk_jmp
.wr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_jmp
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 160
    JR NC, .chk_jmp
    INC A
    LD (PL_X), A

.chk_jmp:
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
    JR Z, .grav
    LD A, (PL_ON_GND)
    OR A
    JR Z, .grav
    LD A, $ED               ; -19 authentic Donkey Kong jump arc (~15px peak height)
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    ; Apply vertical velocity (PL_VY / 8 pixels per frame, gravity +2)
    LD A, (PL_VY)
    ADD A, 2
    BIT 7, A
    JR NZ, .sv_g
    CP 24
    JR C, .sv_g
    LD A, 24
.sv_g:
    LD (PL_VY), A
    ; dy = arithmetic shift right by 3 (PL_VY / 8)
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_Y)
    ADD A, B
    CP 168
    JR C, .y_ok
    LD A, 168
.y_ok:
    LD (PL_Y), A

    ; Ground check when PL_VY >= 0
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped steel girder (tiles 12..16 -> dy = tile - 12)!
    JR NC, .land_slope
    CP 2                    ; Top of ladder counts as floor!
    JR NZ, .in_air
    ; Ladder top: snap cleanly to tile top
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    JR .land_fin
.land_slope:
    SUB 12                  ; dy = 0..4px slope offset!
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    ADD A, B
    SUB 8                   ; exact pixel Y on sloped girder!
    LD (PL_Y), A
.land_fin:
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    JR .chk_hammer
.in_air:
    XOR A
    LD (PL_ON_GND), A

.chk_hammer:
    LD A, (HAMMER_TAKEN)
    OR A
    JR NZ, .chk_goal
    LD A, (PL_X)
    SUB 32                  ; Hammer at col 4 (x=32)
    JR NC, .h1
    NEG
.h1:
    CP 8
    JR NC, .chk_goal
    LD A, (PL_Y)
    SUB 96                  ; Hammer at row 12 (y=96)
    JR NC, .h2
    NEG
.h2:
    CP 10
    JR NC, .chk_goal
    ; Grabbed Hammer!
    LD A, 1
    LD (HAMMER_TAKEN), A
    LD A, 240
    LD (PL_HAMMER), A
    LD HL, VRAM_PNT + 12*32 + 4
    DI
    CALL VDP_SET_WR
    XOR A
    OUT (VDP_DATA), A
    EI
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_HAMMER
    CALL DK_LOG_PUSH

.chk_goal:
    ; Reached Princess platform (PL_Y <= 20)?
    LD A, (PL_Y)
    CP 21
    RET NC
    LD HL, (G_SCORE)
    LD DE, 100              ; +1000 Stage Clear Bonus!
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_STAGE
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CLEAR
    CALL DK_LOG_PUSH
    CALL DK_RESET_STAGE
    RET

DK_UPDATE_BARRELS:
    ; Periodic Barrel Spawn from Kong (x=36, y=40, rolling right)
    LD HL, BRL_SPAWN_T
    DEC (HL)
    JR NZ, .ub_loop
    LD (HL), 85
    LD IX, RAM_BARRELS
    LD B, 6
.sp_b:
    LD A, (IX+0)
    OR A
    JR Z, .sp_do
    LD DE, 8
    ADD IX, DE
    DJNZ .sp_b
    JR .ub_loop
.sp_do:
    LD (IX+0), 1
    LD (IX+1), 36
    LD (IX+2), 40
    LD (IX+3), 1
    LD (IX+4), 0
    LD (IX+5), 0

.ub_loop:
    LD IX, RAM_BARRELS
    LD B, 6
.bl_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .bl_next

    ; Check girder beneath barrel center
    LD A, (IX+1)
    ADD A, 4
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped steel girder (tiles 12..16)?
    JR NC, .bl_roll_s
    CP 2                    ; Rolling across top of a ladder?
    JR Z, .bl_roll_l
    ; Falling down gap!
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    LD (IX+4), 1            ; mark falling
    JR .bl_col

.bl_roll_s:
    ; Smoothly follow the 1px slope of girder tile (dy = A - 12)!
    SUB 12
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    ADD A, B
    SUB 8
    LD (IX+2), A
.bl_roll_l:
    ; If just landed from a fall, reverse roll direction!
    LD A, (IX+4)
    OR A
    JR Z, .bl_mvx
    LD (IX+4), 0
    LD A, (IX+3)
    NEG
    LD (IX+3), A
.bl_mvx:
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    ; Reached Oil Drum at bottom-left (y >= 164 && x <= 20)? Despawn!
    LD A, (IX+2)
    CP 164
    JR C, .bl_col
    LD A, (IX+1)
    CP 22
    JR NC, .bl_col
    LD (IX+0), 0
    JP .bl_next

.bl_col:
    ; Check Jump-Over Bonus (+100 pts)!
    LD A, (IX+5)
    OR A
    JR NZ, .bl_hit
    LD A, (PL_ON_GND)
    OR A
    JR NZ, .bl_hit
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .jdx
    NEG
.jdx:
    CP 6
    JR NC, .bl_hit
    LD A, (IX+2)
    SUB (PL_Y)
    CP 8
    JR C, .bl_hit
    CP 20
    JR NC, .bl_hit
    LD (IX+5), 1
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_JUMP
    CALL DK_LOG_PUSH

.bl_hit:
    ; Direct collision with Jumpman (|dx| < 6 && |dy| < 6)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .hdx
    NEG
.hdx:
    CP 6
    JR NC, .bl_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .hdy
    NEG
.hdy:
    CP 6
    JR NC, .bl_next
    ; Hammer smash?!
    LD A, (PL_HAMMER)
    OR A
    JR Z, .pl_die
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_SMASH
    CALL DK_LOG_PUSH
    JR .bl_next

.pl_die:
    LD A, (PL_INV)
    OR A
    JR NZ, .bl_next
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_ok
    LD A, 3
.pd_ok:
    LD (G_LIVES), A
    LD HL, MSG_HIT
    CALL DK_LOG_PUSH
    CALL DK_RESET_STAGE
    POP BC
    RET

.bl_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .bl_lp
    RET

DK_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Jumpman (White/Light Red!)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_CLIMB)
    OR A
    JR Z, .jm_w
    LD (HL), 4              ; Climbing sprite
    JR .jm_c
.jm_w:
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (PL_ON_GND)
    OR A
    JR Z, .jm_j
    LD A, (V_FRAME)
    AND 8
    JR Z, .jm_s
.jm_j:
    INC B
.jm_s:
    LD (HL), B
.jm_c:
    INC HL
    LD (HL), $0F            ; Crisp White Jumpman!
    INC HL

    ; Optional Sprite 1: Swinging Hammer above Jumpman!
    LD A, (PL_HAMMER)
    OR A
    JR Z, .no_hs
    LD A, (PL_Y)
    SUB 9
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $0B            ; Bright Yellow Hammer!
    INC HL
.no_hs:
    ; Rolling Barrels (Yellow-Ochre $0A)
    LD IX, RAM_BARRELS
    LD B, 6
.sb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sb_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, 5
    JR Z, .sb_p
    LD A, 6
.sb_p:
    LD (HL), A
    INC HL
    LD (HL), $0A            ; Warm Barrel Yellow-Brown!
    INC HL
.sb_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sb_lp
    LD (HL), $D0
    RET

DK_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

; ============================================================================
; RIGHT 10-COL (80x192px) 3-BANK SIDE PANEL CANVAS (tiles 32..111 per bank)
; ============================================================================
SIDE_CALC_ADDR:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7                   ; row_in_bank 0..7
    ADD A, A                ; *2
    LD E, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, E                ; *10 (0..70)
    ADD A, 32               ; +32 (32..102)
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F                 ; tile_col 0..9
    ADD A, E                ; tile_id 32..111
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0100..$0378)
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA                    ; (C>>6) * 8 = 0, 8, 16
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

SIDE_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0100
    LD DE, RAM_PGT_MIR + $0101
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0900
    LD DE, RAM_PGT_MIR + $0901
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1100
    LD DE, RAM_PGT_MIR + $1101
    LD BC, 639
    LD (HL), 0
    LDIR
    RET

SIDE_UPLOAD_BANK:
    ; Upload 640B (80 tiles: 32..111) for bank A (0..2)
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    INC A
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 1
    LD H, A
    LD L, 0
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    LD B, 128
    OTIR
    EI
    RET

SIDE_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
.scr_x:
    LD (HL), 0
    ADD HL, DE
    DJNZ .scr_x
    POP DE
    POP BC
    INC C
    DEC E
    JR NZ, .scr_y
    RET

SIDE_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl
    RET

SIDE_SET_ROW_COL:
    ; A = row (0..23), E = color byte (applies to all 10 cols of right panel)
    PUSH DE
    LD C, A
    AND 7
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L                ; row_in_bank * 10
    ADD A, 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND $18
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A
    POP DE
    LD A, E
    LD BC, 80               ; 10 tiles * 8B
    DI
    CALL VDP_FILLVM
    EI
    RET

SIDE_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE_DRAW_STR

SIDE_PLOT_CHAR:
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
    CP 74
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
    CALL SIDE_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 72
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

SIDE_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE_CALC_ADDR
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    POP HL
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

DK_INIT_SIDE_PANEL:
    CALL SIDE_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 640
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 640
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 640
    CALL VDP_FILLVM
    EI

    LD A, 1
    LD E, $91               ; Red title!
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD E, $71               ; Cyan [60FPS]
    CALL SIDE_SET_ROW_COL
    LD A, 4
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 5
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 7
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 19
    LD E, $71
    CALL SIDE_SET_ROW_COL

    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 24
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 98
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 148
    CALL SIDE_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 4
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 4
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_STAGE
    LD B, 4
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_LIVES
    LD B, 4
    LD C, 81
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 4
    LD C, 105
    CALL SIDE_DRAW_STR

    LD HL, STR_CTRL
    LD B, 4
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 4
    LD C, 163
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 4
    LD C, 172
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 4
    LD C, 181
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DK_DRAW_HUD_STATS:
    LD B, 0
    LD D, 9
    LD C, 40
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 64
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 88
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 41
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_STAGE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 89
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    RET

DK_LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 24
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 24
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 23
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

DK_LOG_PUSH_INSTANT:
    CALL DK_LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 4
    LD C, 137
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DK_LOG_PUSH:
    CALL DK_LOG_SHIFT_IN
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 4
    LD (TW_X), A
    LD A, 137
    LD (TW_Y), A
    RET

DK_LOG_TICK:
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
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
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

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_JMP), A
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
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_JMP), A
.ns:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nj
    LD A, 1
    LD (V_KEY_JMP), A
.nj:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_JMP), A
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
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Jump!
    LD A, 4
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3: ; Bonus / Smash / Clear!
    LD A, 4
    LD E, $22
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

STR_TITLE:  DB "DKONG 8X8", 0
STR_BADGE:  DB "[60FPS]", 0
STR_SCORE:  DB "SCORE", 0
STR_STAGE:  DB "STAGE", 0
STR_LIVES:  DB "LIVES", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "25M LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R] WALK", 0
STR_K2:     DB "[U/D] LADDER", 0
STR_K3:     DB "[Z/SP] JUMP", 0

MSG_B1:     DB "> 25M GIRDER", 0
MSG_B2:     DB "> DODGE BARREL", 0
MSG_B3:     DB "> SAVE HER!", 0
MSG_JUMP:   DB "> JUMP +100!", 0
MSG_HAMMER: DB "> HAMMER ON!", 0
MSG_SMASH:  DB "> SMASH +300!", 0
MSG_HIT:    DB "> HIT! RETRY", 0
MSG_CLEAR:  DB "> STAGE CLEAR!", 0

DATA_STAGE_PNT:
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,32,33,34,35,36,37,38,39,40,41
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,42,43,44,45,46,47,48,49,50,51
    DB 0,0,0,0,0,0,0,0,0,0,9,10,0,0,0,0,0,0,0,0,0,0,52,53,54,55,56,57,58,59,60,61
    DB 0,0,0,0,0,0,0,0,12,12,12,12,2,12,0,0,0,0,0,0,0,0,62,63,64,65,66,67,68,69,70,71
    DB 0,4,5,6,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,72,73,74,75,76,77,78,79,80,81
    DB 0,4,7,8,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,82,83,84,85,86,87,88,89,90,91
    DB 0,12,12,12,12,12,2,12,12,12,12,13,13,14,2,15,15,16,16,16,16,0,92,93,94,95,96,97,98,99,100,101
    DB 0,0,0,0,0,0,2,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,102,103,104,105,106,107,108,109,110,111
    DB 0,0,0,0,0,0,2,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,32,33,34,35,36,37,38,39,40,41
    DB 0,0,0,0,0,0,2,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,42,43,44,45,46,47,48,49,50,51
    DB 0,16,16,15,15,15,15,14,14,14,14,13,13,13,13,12,2,12,12,0,0,0,52,53,54,55,56,57,58,59,60,61
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,62,63,64,65,66,67,68,69,70,71
    DB 0,0,0,0,11,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,72,73,74,75,76,77,78,79,80,81
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,82,83,84,85,86,87,88,89,90,91
    DB 0,0,0,12,12,2,12,13,13,13,13,14,2,14,14,15,15,15,15,16,0,0,92,93,94,95,96,97,98,99,100,101
    DB 0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,102,103,104,105,106,107,108,109,110,111
    DB 0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,32,33,34,35,36,37,38,39,40,41
    DB 0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,42,43,44,45,46,47,48,49,50,51
    DB 0,16,16,15,15,15,15,14,14,14,14,13,13,13,13,12,2,12,12,0,0,0,52,53,54,55,56,57,58,59,60,61
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,62,63,64,65,66,67,68,69,70,71
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,72,73,74,75,76,77,78,79,80,81
    DB 0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,82,83,84,85,86,87,88,89,90,91
    DB 0,16,16,16,16,16,16,16,16,16,16,16,15,15,15,14,14,14,13,13,13,12,92,93,94,95,96,97,98,99,100,101
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,102,103,104,105,106,107,108,109,110,111

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/dkong_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/dkong_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/dkong_sgt.bin"
