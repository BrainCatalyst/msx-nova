; PJ06 ARABIAN 8x8 — Full-Height 22x24 Playfield + Right 10x24 Side Panel!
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

RAM_PGT_MIR EQU $C000       ; 3-bank mirror for right 10-col panel (tiles 32..111)
RAM_SAT_BUF EQU $D800       ; 128B SAT shadow
RAM_ENEMIES EQU $D900       ; 4 enemies x 8B (ACTIVE, X, Y, VX, MINX, MAXX, COL, TYPE)
RAM_POTS    EQU $D940       ; 6 pots x 3B (ACTIVE, COL, ROW)

VAR_BASE    EQU $DA00
V_FRAME     EQU $DA00
V_RNG       EQU $DA01
V_KEY_L     EQU $DA02
V_KEY_R     EQU $DA03
V_KEY_U     EQU $DA04
V_KEY_D     EQU $DA05
V_KEY_JMP   EQU $DA06
V_KEY_JMP_O EQU $DA07
V_KEY_KICK  EQU $DA08
V_KEY_KCK_O EQU $DA09

PL_X        EQU $DA10
PL_Y        EQU $DA11
PL_VY       EQU $DA12
PL_DIR      EQU $DA13
PL_ON_GND   EQU $DA14
PL_CLIMB    EQU $DA15
PL_KICK_TMR EQU $DA16
PL_INV      EQU $DA17

G_SCORE     EQU $DA20
G_STAGE     EQU $DA22
G_LIVES     EQU $DA23
G_POTS      EQU $DA24       ; 0..6 collected
HUD_DIRTY   EQU $DA25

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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    LD HL, DATA_STAGE_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL AR_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL AR_BUILD_SAT
    DI
    CALL AR_BLIT_SAT
    EI

    CALL AR_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL AR_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL AR_UPDATE_PLAYER
    CALL AR_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

AR_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $71
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD A, 3
    LD (G_LIVES), A
    CALL AR_RESET_STAGE
    CALL AR_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL AR_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL AR_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL AR_LOG_PUSH
    RET

AR_RESET_STAGE:
    XOR A
    LD (G_POTS), A
    ; Restore all 6 Golden Pots in RAM and VRAM PNT!
    LD HL, POT_INIT_TBL
    LD DE, RAM_POTS
    LD BC, 18
    LDIR
    LD HL, DATA_STAGE_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    DI
    CALL VDP_LDIRVM
    EI
    ; Init 4 Palace Guards & Swooping Birds
    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 32
    LDIR
    CALL AR_RESPAWN_PLAYER
    LD A, 1
    LD (HUD_DIRTY), A
    RET

AR_RESPAWN_PLAYER:
    LD A, 20
    LD (PL_X), A
    LD A, 168               ; Ground floor row 22 -> y=168
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD (PL_CLIMB), A
    LD (PL_KICK_TMR), A
    LD A, 1
    LD (PL_ON_GND), A
    LD A, 40
    LD (PL_INV), A
    RET

POT_INIT_TBL:
    DB 1, 18, 21
    DB 1, 2, 16
    DB 1, 19, 16
    DB 1, 11, 11
    DB 1, 2, 6
    DB 1, 19, 6

; 4 Enemies x 8B: ACTIVE, X, Y, VX, MINX, MAXX, COL, TYPE(0=Guard, 1=Bird)
EN_INIT_TBL:
    DB 1, 100, 168,  1,  48, 152, $08, 0    ; Ground Palace Guard
    DB 1,  40, 128,  1,  12,  76, $0D, 0    ; Tier 2 Left Guard
    DB 1,  88,  88, $FF, 28, 140, $08, 0    ; Tier 3 Center Guard
    DB 1,  96,  48,  1,  16, 152, $0B, 1    ; Swooping Golden Bird!

AR_GET_TILE:
    LD A, C
    CP 192
    JR NC, .gt_z
    RRCA
    RRCA
    RRCA
    AND $1F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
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

AR_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    LD A, (PL_KICK_TMR)
    OR A
    JR Z, .nk
    DEC A
    LD (PL_KICK_TMR), A
.nk:
    ; Flying Kick edge trigger [X]
    LD A, (V_KEY_KICK)
    LD B, A
    LD A, (V_KEY_KCK_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_KCK_O), A
    LD A, C
    OR A
    JR Z, .chk_rope
    LD A, 16
    LD (PL_KICK_TMR), A
    LD A, 1
    CALL PLAY_SFX

.chk_rope:
    ; Rope climb UP
    LD A, (V_KEY_U)
    OR A
    JR Z, .chk_dn
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL AR_GET_TILE
    CP 2                    ; Golden Rope!
    JR NZ, .chk_dn
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD HL, PL_Y
    DEC (HL)
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    JP .chk_pots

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
    CALL AR_GET_TILE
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
    JP .chk_pots

.chk_cl_exit:
    LD A, (PL_CLIMB)
    OR A
    JR Z, .walk_lr
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    JP Z, .chk_pots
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
    LD A, $E6               ; -26 agile Arabian jump (~24px arc!)
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 14                ; Auto flying-kick pose on jump!
    LD (PL_KICK_TMR), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    LD A, (PL_VY)
    ADD A, 2
    BIT 7, A
    JR NZ, .sv_g
    CP 24
    JR C, .sv_g
    LD A, 24
.sv_g:
    LD (PL_VY), A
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

    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL AR_GET_TILE
    CP 1
    JR Z, .land
    CP 2
    JR NZ, .in_air
.land:
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    JR .chk_pots
.in_air:
    XOR A
    LD (PL_ON_GND), A

.chk_pots:
    ; Check collection of the 6 Golden Pots!
    LD IX, RAM_POTS
    LD B, 6
.cp_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .cp_n
    LD A, (IX+1)
    ADD A, A
    ADD A, A
    ADD A, A                ; pot_x = col * 8
    LD C, A
    LD A, (PL_X)
    SUB C
    JR NC, .pdx
    NEG
.pdx:
    CP 8
    JR NC, .cp_n
    LD A, (IX+2)
    ADD A, A
    ADD A, A
    ADD A, A                ; pot_y = row * 8
    LD C, A
    LD A, (PL_Y)
    SUB C
    JR NC, .pdy
    NEG
.pdy:
    CP 8
    JR NC, .cp_n
    ; COLLECTED GOLDEN POT!
    LD (IX+0), 0
    ; Erase pot tile from VRAM PNT!
    LD L, (IX+2)
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, (IX+1)
    LD D, 0
    ADD HL, DE
    LD DE, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    XOR A
    OUT (VDP_DATA), A
    EI
    LD HL, (G_SCORE)
    LD DE, 50               ; +500 pts!
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_POTS
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, (G_POTS)
    CP 6
    JR Z, .all_pots
    LD HL, MSG_POT
    CALL AR_LOG_PUSH
    JR .cp_n
.all_pots:
    LD HL, G_STAGE
    INC (HL)
    LD HL, MSG_CLEAR
    CALL AR_LOG_PUSH
    CALL AR_RESET_STAGE
    POP BC
    RET
.cp_n:
    LD DE, 3
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .cp_lp
    RET

AR_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 4
.ae_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ae_next
    ; Move every 2 frames
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ae_col
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    CP (IX+4)               ; MINX
    JR C, .ae_rev
    CP (IX+5)               ; MAXX
    JR C, .ae_col
.ae_rev:
    LD A, (IX+3)
    NEG
    LD (IX+3), A

.ae_col:
    ; Collision with Prince (|dx| < 8 && |dy| < 8)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .adx
    NEG
.adx:
    CP 8
    JR NC, .ae_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .ady
    NEG
.ady:
    CP 8
    JR NC, .ae_next

    ; If Prince is Flying-Kicking -> Defeat enemy for +300!
    LD A, (PL_KICK_TMR)
    OR A
    JR Z, .pr_hurt
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_KICK
    CALL AR_LOG_PUSH
    JR .ae_next

.pr_hurt:
    LD A, (PL_INV)
    OR A
    JR NZ, .ae_next
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .ah_ok
    LD A, 3
.ah_ok:
    LD (G_LIVES), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL AR_RESPAWN_PLAYER
    LD HL, MSG_HIT
    CALL AR_LOG_PUSH

.ae_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ae_lp
    RET

AR_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_p
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_CLIMB)
    OR A
    JR Z, .pr_w
    LD (HL), 4
    JR .pr_c
.pr_w:
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (PL_KICK_TMR)
    OR A
    JR Z, .pr_s
    INC B
.pr_s:
    LD (HL), B
.pr_c:
    INC HL
    LD (HL), $0F            ; Bright White Turban Prince!
    INC HL
.sk_p:
    LD IX, RAM_ENEMIES
    LD B, 4
.as_lp:
    LD A, (IX+0)
    OR A
    JR Z, .as_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+7)
    OR A
    JR NZ, .as_bd
    LD A, (IX+3)
    BIT 7, A
    LD A, 5
    JR Z, .as_p
    LD A, 6
    JR .as_p
.as_bd:
    LD A, 7
.as_p:
    LD (HL), A
    INC HL
    LD A, (IX+6)
    LD (HL), A
    INC HL
.as_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .as_lp
    LD (HL), $D0
    RET

AR_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

; --- Right 10-Col (80x192px) 3-Bank Side Panel Canvas ---
SIDE_CALC_ADDR:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, E
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA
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
    PUSH DE
    LD C, A
    AND 7
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L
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
    LD BC, 80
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

AR_INIT_SIDE_PANEL:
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
    LD E, $B1               ; Golden title!
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD E, $71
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
    LD HL, STR_POTS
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

AR_DRAW_HUD_STATS:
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

    LD A, (G_POTS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR
    LD HL, STR_OF6
    LD B, 20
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

AR_LOG_SHIFT_IN:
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

AR_LOG_PUSH_INSTANT:
    CALL AR_LOG_SHIFT_IN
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

AR_LOG_PUSH:
    CALL AR_LOG_SHIFT_IN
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

AR_LOG_TICK:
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
    LD (V_KEY_KICK), A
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
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_JMP), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_KICK), A
.nx:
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
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_JMP), A
.jt2:
    LD A, 3
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_KICK), A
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
.s1:
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $1E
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

STR_TITLE:  DB "ARABIAN 8X8", 0
STR_BADGE:  DB "[60FPS]", 0
STR_SCORE:  DB "SCORE", 0
STR_POTS:   DB "POTS", 0
STR_OF6:    DB "/06", 0
STR_LIVES:  DB "LIVES", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "PALACE LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R] WALK", 0
STR_K2:     DB "[U/D] ROPE", 0
STR_K3:     DB "[Z]JMP [X]KIK", 0

MSG_B1:     DB "> PALACE 8X8", 0
MSG_B2:     DB "> GET 6 POTS!", 0
MSG_B3:     DB "> KICK GUARDS!", 0
MSG_POT:    DB "> POT +500!", 0
MSG_KICK:   DB "> KICK +300!", 0
MSG_HIT:    DB "> HIT! RETRY", 0
MSG_CLEAR:  DB "> STAGE CLEAR!", 0

DATA_STAGE_PNT:
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,32,33,34,35,36,37,38,39,40,41
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,42,43,44,45,46,47,48,49,50,51
    DB 0,0,0,5,0,0,0,0,0,6,6,6,6,0,0,0,0,0,5,0,0,0,52,53,54,55,56,57,58,59,60,61
    DB 0,0,0,0,0,0,0,1,1,1,1,2,1,1,1,0,0,0,0,0,0,0,62,63,64,65,66,67,68,69,70,71
    DB 3,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,3,72,73,74,75,76,77,78,79,80,81
    DB 3,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,3,82,83,84,85,86,87,88,89,90,91
    DB 3,0,4,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,4,0,3,92,93,94,95,96,97,98,99,100,101
    DB 0,1,1,1,1,2,1,1,1,1,0,0,1,1,1,1,2,1,1,1,1,0,102,103,104,105,106,107,108,109,110,111
    DB 0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,32,33,34,35,36,37,38,39,40,41
    DB 3,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,3,42,43,44,45,46,47,48,49,50,51
    DB 3,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,3,52,53,54,55,56,57,58,59,60,61
    DB 3,0,0,0,0,2,0,0,0,0,0,4,0,0,0,0,2,0,0,0,0,3,62,63,64,65,66,67,68,69,70,71
    DB 0,0,0,1,1,1,1,1,2,1,1,1,1,1,1,2,1,1,1,0,0,0,72,73,74,75,76,77,78,79,80,81
    DB 0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,0,82,83,84,85,86,87,88,89,90,91
    DB 3,0,0,0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,3,92,93,94,95,96,97,98,99,100,101
    DB 3,0,0,0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,0,0,3,102,103,104,105,106,107,108,109,110,111
    DB 3,0,4,0,0,0,0,0,2,0,0,0,0,0,0,2,0,0,0,4,0,3,32,33,34,35,36,37,38,39,40,41
    DB 0,1,1,1,2,1,1,1,1,1,1,0,0,1,1,1,1,2,1,1,1,0,42,43,44,45,46,47,48,49,50,51
    DB 0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,52,53,54,55,56,57,58,59,60,61
    DB 3,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,3,62,63,64,65,66,67,68,69,70,71
    DB 3,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,3,72,73,74,75,76,77,78,79,80,81
    DB 3,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,2,4,0,0,3,82,83,84,85,86,87,88,89,90,91
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,92,93,94,95,96,97,98,99,100,101
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,102,103,104,105,106,107,108,109,110,111

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/arab_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/arab_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/arab_sgt.bin"
