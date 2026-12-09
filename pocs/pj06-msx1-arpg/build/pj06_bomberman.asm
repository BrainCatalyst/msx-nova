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
RAM_GRID    EQU $C300       ; 165B (15x11 live arena: 0=FLOOR,1=STEEL,2=BRICK,3=BOMB,4=FIRE,5=BOMB+,6=DOOR,10..12=HIDDEN)
RAM_FLAME   EQU $C3B0       ; 165B (bits 0..4=timer 0..20, bits 5..6: 1=CENTER, 2=HORIZ, 3=VERT)

V_FRAME     EQU $C460
V_RNG       EQU $C462       ; 2B
G_MODE      EQU $C464       ; 0=TITLE, 1=PLAY, 2=HIT_WAIT, 3=STAGE_CLR, 4=GAMEOVER
G_STAGE     EQU $C465       ; 0..2
G_LIVES     EQU $C466
G_SCORE     EQU $C468       ; 2B
G_ENEMIES   EQU $C46A       ; remaining alive enemies
WAIT_TMR    EQU $C46B

PL_X        EQU $C470       ; 0..224 (tile 1,1 -> px 16,16)
PL_Y        EQU $C471       ; 0..160
PL_DIR      EQU $C472
PL_MOVED    EQU $C473
PL_MAX_B    EQU $C474       ; max simultaneous bombs (starts 1, up to 5)
PL_RANGE    EQU $C475       ; blast radius (starts 2, up to 5)
PL_ACT_B    EQU $C476       ; currently placed bombs
PL_PASS_B   EQU $C477       ; cell index (0..164, $FF=none) of freshly planted bomb player can walk off!

; 6 Bomb Slots (6 x 6B = 36B @ $C480..$C4A3): +0:act, +1:gx, +2:gy, +3:tmr, +4:rng, +5:pad
BOMB_TBL    EQU $C480
; 6 Enemy Slots (6 x 8B = 48B @ $C4B0..$C4DF): +0:act, +1:x, +2:y, +3:dir, +4:type(0=Bal,1=Min), +5:col, +6:pad, +7:pad
ENEMY_TBL   EQU $C4B0

G_DIRTY     EQU $C4E4
SFX_TMR     EQU $C4E5
SFX_TYPE    EQU $C4E6
SAT_ROT     EQU $C4E7

K_L         EQU $C4F0
K_R         EQU $C4F1
K_U         EQU $C4F2
K_D         EQU $C4F3
K_A         EQU $C4F4
K_ESC       EQU $C4F5
OLD_A       EQU $C4F6
OLD_ESC     EQU $C4F7
TMP_0       EQU $C500
TMP_1       EQU $C501
TMP_2       EQU $C502
TMP_3       EQU $C503
TMP_4       EQU $C504
TMP_5       EQU $C505
NUM_STR     EQU $C510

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
    LD BC, 160
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $B8
    LD (HL), 0
    LDIR
    LD HL, $5A17
    LD (V_RNG), HL
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    ; Pulse active bombs every 8 frames
    LD A, (PL_ACT_B)
    OR A
    JR Z, .chk_drt
    LD A, (V_FRAME)
    AND 7
    JR NZ, .chk_drt
    LD A, 1
    LD (G_DIRTY), A
.chk_drt:
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_BMB_PNT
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
    JR Z, .mp
    CP 2
    JR Z, .mw
    CP 3
    JR Z, .mc
    CALL OVER_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
    JR .sn
.mw:
    CALL HIT_WAIT_UPDATE
    JR .sn
.mc:
    CALL CLR_WAIT_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

NEXT_RNG:
    LD HL, (V_RNG)
    LD A, H
    RRA
    LD A, L
    RRA
    XOR H
    LD H, A
    LD A, L
    RRA
    LD A, H
    RRA
    XOR L
    LD L, A
    LD (V_RNG), HL
    LD A, L
    RET

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 1
    LD (PL_MAX_B), A
    LD A, 2
    LD (PL_RANGE), A
    CALL LOAD_STAGE
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    XOR A
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 1
    LD (PL_MAX_B), A
    LD A, 2
    LD (PL_RANGE), A
    CALL LOAD_STAGE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

LOAD_STAGE:
    LD A, (G_STAGE)
.ls_m:
    CP 3
    JR C, .ls_ok
    SUB 3
    JR .ls_m
.ls_ok:
    ; offset = stage * 165 (165 = 128 + 32 + 4 + 1)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L                 ; *1
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    PUSH HL
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    PUSH HL
    ADD HL, HL              ; *64
    ADD HL, HL              ; *128
    POP BC
    ADD HL, BC              ; *160
    POP BC
    ADD HL, BC              ; *164
    ADD HL, DE              ; *165
    LD DE, DATA_STAGES
    ADD HL, DE
    LD DE, RAM_GRID
    LD BC, 165
    LDIR

    ; Clear flames & bombs
    LD HL, RAM_FLAME
    LD DE, RAM_FLAME + 1
    LD BC, 164
    LD (HL), 0
    LDIR
    LD HL, BOMB_TBL
    LD DE, BOMB_TBL + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    XOR A
    LD (PL_ACT_B), A
    LD A, $FF
    LD (PL_PASS_B), A

    ; Reset Player at cell (1,1) -> px (16,16)
    LD A, 16
    LD (PL_X), A
    LD (PL_Y), A

    ; Spawn Stage Enemies from template!
    LD HL, ENEMY_INIT_TBL
    LD DE, ENEMY_TBL
    LD BC, 48
    LDIR
    LD A, (G_STAGE)
    ADD A, 4
    CP 7
    JR C, .ec_ok
    LD A, 6
.ec_ok:
    LD (G_ENEMIES), A
    ; Deactivate slots >= G_ENEMIES
    LD B, A
    LD IX, ENEMY_TBL
    LD C, 0
.ec_lp:
    LD A, C
    CP B
    JR C, .ec_k
    LD (IX+0), 0
.ec_k:
    LD DE, 8
    ADD IX, DE
    INC C
    LD A, C
    CP 6
    JR C, .ec_lp
    LD A, 1
    LD (G_DIRTY), A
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

HIT_WAIT_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_LIVES
    DEC (HL)
    JR Z, .hw_ov
    ; Respawn player at (1,1), clear flames/bombs cleanly
    LD A, 16
    LD (PL_X), A
    LD (PL_Y), A
    LD HL, RAM_FLAME
    LD DE, RAM_FLAME + 1
    LD BC, 164
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET
.hw_ov:
    LD A, 4
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

CLR_WAIT_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_STAGE
    INC (HL)
    CALL LOAD_STAGE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

; ============================================================================
; GRID CELL LOOKUP: (B=gx 0..14, C=gy 0..10) -> HL=RAM_GRID ptr, A=cell, E=idx
; ============================================================================
GRID_IDX_BC:
    ; idx = C*15 + B = C*16 - C + B
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB C
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RAM_GRID
    ADD HL, DE
    LD A, (HL)
    RET

; Check if player can occupy cell (B=gx, C=gy). Returns A=1 if passable, 0 if blocked.
CAN_PLAYER_ENTER:
    CALL GRID_IDX_BC
    OR A
    JR Z, .cpe_ok           ; FLOOR
    CP 4
    JR Z, .cpe_ok           ; ITEM_FIRE
    CP 5
    JR Z, .cpe_ok           ; ITEM_BOMB
    CP 6
    JR Z, .cpe_ok           ; EXIT DOOR
    CP 3
    JR NZ, .cpe_no          ; STEEL/BRICK/HIDDEN -> blocked
    ; BOMB: passable ONLY if E == PL_PASS_B (freshly planted bomb!)
    LD A, (PL_PASS_B)
    CP E
    JR Z, .cpe_ok
.cpe_no:
    XOR A
    RET
.cpe_ok:
    LD A, 1
    RET

; Check if enemy can occupy cell (B=gx, C=gy).
CAN_ENEMY_ENTER:
    CALL GRID_IDX_BC
    OR A
    JR Z, .cee_ok
    CP 4
    JR Z, .cee_ok
    CP 5
    JR Z, .cee_ok
    CP 6
    JR Z, .cee_ok
    XOR A
    RET
.cee_ok:
    LD A, 1
    RET

; ============================================================================
; MAIN PLAY LOOP
; ============================================================================
PLAY_UPDATE:
    CALL UPDATE_PLAYER
    CALL UPDATE_BOMBS
    CALL UPDATE_FLAMES
    CALL UPDATE_ENEMIES
    CALL CHECK_HAZARDS
    RET

UPDATE_PLAYER:
    XOR A
    LD (PL_MOVED), A

    ; Update PL_PASS_B: once player center leaves the planted bomb cell, solidify it!
    LD A, (PL_PASS_B)
    CP $FF
    JR Z, .up_mv
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD A, (PL_PASS_B)
    CP E
    JR Z, .up_mv
    LD A, $FF
    LD (PL_PASS_B), A

.up_mv:
    ; Horizontal movement (with smooth Y corner-assist!)
    LD A, (K_L)
    OR A
    JR Z, .chk_r
    LD A, (PL_Y)
    AND 15
    JR Z, .go_l
    CP 8
    JR C, .nu_l
    LD HL, PL_Y
    INC (HL)
    JP .up_done_mv
.nu_l:
    LD HL, PL_Y
    DEC (HL)
    JP .up_done_mv
.go_l:
    LD A, (PL_X)
    DEC A
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .chk_u
    LD HL, PL_X
    DEC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done_mv

.chk_r:
    LD A, (K_R)
    OR A
    JR Z, .chk_u
    LD A, (PL_Y)
    AND 15
    JR Z, .go_r
    CP 8
    JR C, .nu_r
    LD HL, PL_Y
    INC (HL)
    JP .up_done_mv
.nu_r:
    LD HL, PL_Y
    DEC (HL)
    JP .up_done_mv
.go_r:
    LD A, (PL_X)
    ADD A, 16
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .chk_u
    LD HL, PL_X
    INC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done_mv

.chk_u:
    LD A, (K_U)
    OR A
    JR Z, .chk_d
    LD A, (PL_X)
    AND 15
    JR Z, .go_u
    CP 8
    JR C, .nu_u
    LD HL, PL_X
    INC (HL)
    JP .up_done_mv
.nu_u:
    LD HL, PL_X
    DEC (HL)
    JP .up_done_mv
.go_u:
    LD A, (PL_X)
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    DEC A
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .up_done_mv
    LD HL, PL_Y
    DEC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done_mv

.chk_d:
    LD A, (K_D)
    OR A
    JR Z, .up_done_mv
    LD A, (PL_X)
    AND 15
    JR Z, .go_d
    CP 8
    JR C, .nu_d
    LD HL, PL_X
    INC (HL)
    JR .up_done_mv
.nu_d:
    LD HL, PL_X
    DEC (HL)
    JR .up_done_mv
.go_d:
    LD A, (PL_X)
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 16
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .up_done_mv
    LD HL, PL_Y
    INC (HL)
    LD A, 1
    LD (PL_MOVED), A

.up_done_mv:
    ; Check pickup / exit at player center cell!
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    PUSH BC
    CALL GRID_IDX_BC
    POP BC
    CP 4                    ; FIRE UP!
    JR Z, .pk_fire
    CP 5                    ; BOMB UP!
    JR Z, .pk_bomb
    CP 6                    ; EXIT DOOR!
    JR Z, .chk_exit
    JR .chk_plant

.pk_fire:
    LD (HL), 0
    LD A, (PL_RANGE)
    CP 5
    JR NC, .pf_s
    INC A
    LD (PL_RANGE), A
.pf_s:
    LD DE, 100
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_plant

.pk_bomb:
    LD (HL), 0
    LD A, (PL_MAX_B)
    CP 5
    JR NC, .pb_s
    INC A
    LD (PL_MAX_B), A
.pb_s:
    LD DE, 100
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_plant

.chk_exit:
    LD A, (G_ENEMIES)
    OR A
    JR NZ, .chk_plant       ; Exit opens only after ALL enemies cleared!
    LD DE, 500
    CALL ADD_SCORE_DE
    LD A, 3
    LD (G_MODE), A
    LD A, 75
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

.chk_plant:
    PUSH BC
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    POP BC
    OR A
    RET Z
    LD A, (PL_ACT_B)
    LD D, A
    LD A, (PL_MAX_B)
    CP D
    RET Z                   ; At max bombs
    RET C
    ; Plant bomb at player center cell (B, C) if FLOOR (0)
    PUSH BC
    CALL GRID_IDX_BC
    POP BC
    OR A
    RET NZ
    ; Find free bomb slot
    LD IX, BOMB_TBL
    LD D, 6
.pb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .pb_ok
    PUSH DE
    LD DE, 6
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .pb_lp
    RET
.pb_ok:
    LD (IX+0), 1
    LD (IX+1), B
    LD (IX+2), C
    LD (IX+3), 100          ; ~1.67 seconds fuse
    LD A, (PL_RANGE)
    LD (IX+4), A
    LD (HL), 3              ; CELL_BOMB
    LD A, E
    LD (PL_PASS_B), A       ; Allow player to step off freshly planted bomb!
    LD HL, PL_ACT_B
    INC (HL)
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET

; ============================================================================
; TIMED BOMBS + CROSS-BLAST + CHAIN REACTION DETONATION!
; ============================================================================
UPDATE_BOMBS:
    LD IX, BOMB_TBL
    LD B, 6
.ub_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ub_nx
    DEC (IX+3)
    JR NZ, .ub_nx
    ; DETONATE THIS BOMB!
    PUSH IX
    CALL DETONATE_IX
    POP IX
.ub_nx:
    LD DE, 6
    ADD IX, DE
    POP BC
    DJNZ .ub_lp
    RET

DETONATE_IX:
    LD (IX+0), 0
    LD HL, PL_ACT_B
    LD A, (HL)
    OR A
    JR Z, .dt_c
    DEC (HL)
.dt_c:
    LD B, (IX+1)            ; gx
    LD C, (IX+2)            ; gy
    LD A, (IX+4)            ; range
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A           ; center gx
    LD A, C
    LD (TMP_2), A           ; center gy

    ; Clear bomb cell & ignite center flame!
    CALL GRID_IDX_BC
    LD (HL), 0
    LD A, (PL_PASS_B)
    CP E
    JR NZ, .dt_f0
    LD A, $FF
    LD (PL_PASS_B), A
.dt_f0:
    LD D, 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD (HL), $20 + 22       ; Center flame (type 1, 22 frames!)

    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A

    ; Cast 4 blast rays: (1,0), (-1,0), (0,1), (0,-1)
    LD A, 1
    LD (TMP_3), A
    XOR A
    LD (TMP_4), A
    LD A, $40               ; Horiz flame
    LD (TMP_5), A
    CALL CAST_RAY

    LD A, $FF
    LD (TMP_3), A
    XOR A
    LD (TMP_4), A
    LD A, $40
    LD (TMP_5), A
    CALL CAST_RAY

    XOR A
    LD (TMP_3), A
    LD A, 1
    LD (TMP_4), A
    LD A, $60               ; Vert flame
    LD (TMP_5), A
    CALL CAST_RAY

    XOR A
    LD (TMP_3), A
    LD A, $FF
    LD (TMP_4), A
    LD A, $60
    LD (TMP_5), A
    CALL CAST_RAY
    RET

CAST_RAY:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_2)
    LD C, A
    LD A, (TMP_0)           ; steps = range
.cr_lp:
    PUSH AF
    LD A, (TMP_3)
    ADD A, B
    LD B, A
    LD A, (TMP_4)
    ADD A, C
    LD C, A
    PUSH BC
    CALL GRID_IDX_BC        ; A=cell, HL=RAM_GRID, E=idx
    POP BC
    CP 1                    ; STEEL -> stop!
    JR Z, .cr_stop
    CP 2                    ; Plain SOFT BRICK -> destroy & stop!
    JR Z, .cr_brk
    CP 10                   ; Hidden FIRE brick -> reveal FIRE & stop!
    JR Z, .cr_h1
    CP 11                   ; Hidden BOMB brick -> reveal BOMB & stop!
    JR Z, .cr_h2
    CP 12                   ; Hidden DOOR brick -> reveal DOOR & stop!
    JR Z, .cr_h3
    CP 3                    ; ANOTHER BOMB -> CHAIN REACTION DETONATE!!
    JR Z, .cr_chain
    ; Open floor / item / door -> stamp flame & continue ray!
    LD D, 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (TMP_5)
    ADD A, 22
    LD (HL), A
    POP AF
    DEC A
    JR NZ, .cr_lp
    RET

.cr_brk:
    LD (HL), 0
    LD D, 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (TMP_5)
    ADD A, 22
    LD (HL), A
    LD DE, 10
    CALL ADD_SCORE_DE
.cr_stop:
    POP AF
    RET

.cr_h1:
    LD (HL), 4              ; Reveal FIRE+!
    LD DE, 20
    CALL ADD_SCORE_DE
    POP AF
    RET
.cr_h2:
    LD (HL), 5              ; Reveal BOMB+!
    LD DE, 20
    CALL ADD_SCORE_DE
    POP AF
    RET
.cr_h3:
    LD (HL), 6              ; Reveal EXIT DOOR!
    LD DE, 50
    CALL ADD_SCORE_DE
    POP AF
    RET

.cr_chain:
    ; Trigger chain reaction on bomb at (B, C) on next frame!
    PUSH BC
    LD IX, BOMB_TBL
    LD D, 6
.cc_lp:
    LD A, (IX+0)
    OR A
    JR Z, .cc_n
    LD A, (IX+1)
    CP B
    JR NZ, .cc_n
    LD A, (IX+2)
    CP C
    JR NZ, .cc_n
    LD (IX+3), 1            ; Explode immediately next frame!
.cc_n:
    PUSH DE
    LD DE, 6
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .cc_lp
    POP BC
    POP AF
    RET

UPDATE_FLAMES:
    LD HL, RAM_FLAME
    LD B, 165
    LD C, 0                 ; dirty flag if any flame expired
.uf_lp:
    LD A, (HL)
    OR A
    JR Z, .uf_n
    LD D, A
    AND $1F
    DEC A
    JR NZ, .uf_s
    LD (HL), 0
    LD C, 1
    JR .uf_n
.uf_s:
    LD E, A
    LD A, D
    AND $E0
    OR E
    LD (HL), A
.uf_n:
    INC HL
    DJNZ .uf_lp
    LD A, C
    OR A
    RET Z
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; ENEMY AI (BALLOOM WANDERER + MINVO CHASER) & HAZARD CHECKS
; ============================================================================
UPDATE_ENEMIES:
    LD IX, ENEMY_TBL
    LD B, 6
.ue_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ue_nx
    ; Speed throttle: Balloom moves every 2nd frame; Minvo skips 1 of 4 frames
    LD A, (IX+4)
    OR A
    JR NZ, .ue_m
    LD A, (V_FRAME)
    AND 1
    JP NZ, .ue_nx
    JR .ue_go
.ue_m:
    LD A, (V_FRAME)
    AND 3
    JP Z, .ue_nx

.ue_go:
    ; On exact 16px tile center, decide/validate direction
    LD A, (IX+1)
    AND 15
    LD C, A
    LD A, (IX+2)
    AND 15
    OR C
    JR NZ, .ue_stp
    CALL ENEMY_PICK_DIR
    OR A
    JP Z, .ue_nx            ; Trapped by bombs/bricks -> pause in place

.ue_stp:
    LD A, (IX+3)
    OR A
    JR NZ, .es1
    INC (IX+1)              ; 0=RIGHT
    JR .ue_nx
.es1:
    CP 1
    JR NZ, .es2
    DEC (IX+1)              ; 1=LEFT
    JR .ue_nx
.es2:
    CP 2
    JR NZ, .es3
    DEC (IX+2)              ; 2=UP
    JR .ue_nx
.es3:
    INC (IX+2)              ; 3=DOWN

.ue_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ue_lp
    RET

; Choose legal passable direction for Enemy IX. Returns A=1 if movable, 0 if boxed in.
ENEMY_PICK_DIR:
    ; Occasional random turn at intersections (or chase player if Minvo!)
    CALL NEXT_RNG
    AND 3
    JR NZ, .ep_cur
    CALL NEXT_RNG
    AND 3
    LD (IX+3), A
.ep_cur:
    LD D, 4                 ; try up to 4 directions starting at (IX+3)
    LD A, (IX+3)
.ep_lp:
    PUSH DE
    PUSH AF
    LD E, A
    LD A, (IX+1)
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (IX+2)
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    LD A, E
    OR A
    JR NZ, .ed1
    INC B
    JR .ed_t
.ed1:
    CP 1
    JR NZ, .ed2
    DEC B
    JR .ed_t
.ed2:
    CP 2
    JR NZ, .ed3
    DEC C
    JR .ed_t
.ed3:
    INC C
.ed_t:
    CALL CAN_ENEMY_ENTER
    OR A
    JR NZ, .ep_ok
    POP AF
    INC A
    AND 3
    POP DE
    DEC D
    JR NZ, .ep_lp
    XOR A
    RET
.ep_ok:
    POP AF
    LD (IX+3), A
    POP DE
    LD A, 1
    RET

CHECK_HAZARDS:
    ; 1) Check Enemies vs Flames & Enemies vs Player!
    LD IX, ENEMY_TBL
    LD B, 6
.ch_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ch_nx
    ; Enemy center cell flame check
    LD A, (IX+1)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD D, 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ch_pl
    ; ENEMY BLASTED!!
    LD (IX+0), 0
    LD A, (IX+4)
    OR A
    LD DE, 100
    JR Z, .ch_sc
    LD DE, 200
.ch_sc:
    CALL ADD_SCORE_DE
    LD HL, G_ENEMIES
    DEC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .ch_nx

.ch_pl:
    ; Enemy touches Player? |PL_X - ex| < 11 and |PL_Y - ey| < 11
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .cx1
    NEG
.cx1:
    CP 11
    JR NC, .ch_nx
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .cy1
    NEG
.cy1:
    CP 11
    JR NC, .ch_nx
    POP BC
    JR PLAYER_DIED

.ch_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ch_lp

    ; 2) Check Player vs Active Flame!
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD D, 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z

PLAYER_DIED:
    LD A, 2
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

ADD_SCORE_DE:
    LD HL, (G_SCORE)
    ADD HL, DE
    LD (G_SCORE), HL
    RET

; ============================================================================
; 15x11 16x16px ARENA & TOP HUD RENDERER
; ============================================================================
RENDER_BMB_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Top 2-Row HUD (Rows 0..1)
    LD HL, STR_1UP
    LD B, 1
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 1
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_STG
    LD B, 7
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_STAGE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 9
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_BMB
    LD B, 12
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (PL_MAX_B)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 14
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_FIR
    LD B, 17
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (PL_RANGE)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 19
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_FOE
    LD B, 22
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_ENEMIES)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 24
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_MAN
    LD B, 27
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_LIVES)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 29
    LD C, 1
    LD D, 0
    CALL PNT_STR

    ; Stamp 15x11 cells (each 2x2 tiles at col = 1 + gx*2, row = 2 + gy*2)
    LD C, 0                 ; gy = 0..10
    LD HL, RAM_GRID
    LD IX, RAM_FLAME
.ry:
    LD B, 0                 ; gx = 0..14
.rx:
    PUSH HL
    PUSH BC
    ; Check active flame first!
    LD A, (IX+0)
    OR A
    JR Z, .use_cell
    AND $E0
    CP $20
    LD A, 212               ; Center explosion
    JR Z, .stamp_4
    LD A, (IX+0)
    AND $E0
    CP $40
    LD A, 216               ; Horiz explosion
    JR Z, .stamp_4
    LD A, 220               ; Vert explosion
    JR .stamp_4

.use_cell:
    LD A, (HL)
    OR A
    LD A, 192               ; 0=FLOOR
    JR Z, .stamp_4
    LD A, (HL)
    CP 1
    LD A, 196               ; 1=STEEL
    JR Z, .stamp_4
    LD A, (HL)
    CP 2
    LD A, 200               ; 2=BRICK
    JR Z, .stamp_4
    LD A, (HL)
    CP 10
    JR C, .uc_o
    LD A, 200               ; 10..12 hidden under brick -> looks like BRICK!
    JR .stamp_4
.uc_o:
    CP 3
    JR NZ, .uc_i
    ; Pulsing Bomb tile (204 or 208)
    LD A, (V_FRAME)
    AND 8
    LD A, 204
    JR Z, .stamp_4
    LD A, 208
    JR .stamp_4
.uc_i:
    CP 4
    LD A, 224               ; 4=ITEM_FIRE
    JR Z, .stamp_4
    LD A, (HL)
    CP 5
    LD A, 228               ; 5=ITEM_BOMB
    JR Z, .stamp_4
    LD A, 232               ; 6=EXIT DOOR

.stamp_4:
    ; Stamp 2x2 block (base tile A..A+3) at screen col=(1+B*2), row=(2+C*2)
    PUSH AF
    LD A, C
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    INC A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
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

    POP BC
    POP HL
    INC HL
    INC IX
    INC B
    LD A, B
    CP 15
    JP C, .rx
    INC C
    LD A, C
    CP 11
    JP C, .ry

    ; Mode Banners
    LD A, (G_MODE)
    OR A
    JR Z, .bm_t
    CP 3
    JR Z, .bm_c
    CP 4
    JR Z, .bm_o
    RET
.bm_t:
    LD HL, STR_TITLE
    LD B, 8
    LD C, 11
    LD D, 0
    CALL PNT_STR
    LD HL, STR_START
    LD B, 8
    LD C, 13
    LD D, 96
    CALL PNT_STR
    RET
.bm_c:
    LD HL, STR_CLEAR
    LD B, 10
    LD C, 12
    LD D, 0
    CALL PNT_STR
    RET
.bm_o:
    LD HL, STR_OVER
    LD B, 11
    LD C, 11
    LD D, 0
    CALL PNT_STR
    LD HL, STR_RETRY
    LD B, 9
    LD C, 13
    LD D, 96
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; Player Sprite (White $0F, flashing Red on HIT_WAIT)
    LD A, (PL_Y)
    ADD A, 15               ; 16 - 1
    OUT (VDP_DATA), A
    LD A, (PL_X)
    ADD A, 8
    OUT (VDP_DATA), A
    LD A, (PL_MOVED)
    OR A
    JR Z, .sp_0
    LD A, (V_FRAME)
    AND 4
    JR Z, .sp_0
    LD A, 4                 ; Walk F1
    JR .sp_p
.sp_0:
    XOR A                   ; Walk F0
.sp_p:
    OUT (VDP_DATA), A
    LD A, (G_MODE)
    CP 2
    LD A, 15
    JR NZ, .sp_c
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .sp_c
    LD A, 15
.sp_c:
    OUT (VDP_DATA), A

    ; 6 Enemies with Round-Robin SAT Multiplexing!
    LD HL, SAT_ROT
    INC (HL)
    LD A, (HL)
.sr_m:
    CP 6
    JR C, .sr_ok
    SUB 6
    JR .sr_m
.sr_ok:
    LD B, 6
.se_lp:
    PUSH BC
    PUSH AF
    ADD A, A
    ADD A, A
    ADD A, A                ; *8
    LD E, A
    LD D, 0
    LD IX, ENEMY_TBL
    ADD IX, DE
    LD A, (IX+0)
    OR A
    JR Z, .se_nx
    LD A, (IX+2)
    ADD A, 15
    OUT (VDP_DATA), A
    LD A, (IX+1)
    ADD A, 8
    OUT (VDP_DATA), A
    LD A, (IX+4)
    OR A
    JR NZ, .se_ch
    LD A, (V_FRAME)
    AND 8
    LD A, 8                 ; Balloom F0
    JR Z, .se_pt
    LD A, 12                ; Balloom F1
    JR .se_pt
.se_ch:
    LD A, 16                ; Minvo Chaser
.se_pt:
    OUT (VDP_DATA), A
    LD A, (IX+5)            ; Red $08 or Cyan $07
    OUT (VDP_DATA), A
.se_nx:
    POP AF
    INC A
    CP 6
    JR C, .se_w
    XOR A
.se_w:
    POP BC
    DJNZ .se_lp

    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 5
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
    BIT 7, A
    JR NZ, .r7
    LD A, 1
    LD (K_A), A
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
    CP 2
    LD A, 20                ; Explosion noise burst!
    JR Z, .st
    CP 4
    LD A, 22
    JR Z, .st
    CP 5
    LD A, 24
    JR Z, .st
    LD A, 8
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
    JR Z, .s_exp            ; White-noise explosion roar!
    CP 3
    JR Z, .s_itm
    CP 4
    JR Z, .s_clr
    CP 5
    JR Z, .s_die
    ; Plant bomb thump
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $C0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_exp:
    ; Enable PSG Ch.A Noise (reg 7 = $B7 -> Ch.A noise on, tone off!)
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 24                ; Deep rumble noise period
    CALL PSG_OUT
    LD A, C
    SRL A
    ADD A, 4
    LD E, A
    LD A, 8
    CALL PSG_OUT
    RET
.s_itm:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 10
    SUB C
    ADD A, A
    ADD A, $20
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
.s_clr:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
.s_die:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 24
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $50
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

FMT_DEC4:
    LD IX, NUM_STR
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

; 6 Enemy Initial Spawns (act, x, y, dir, type[0=Balloom,1=Minvo], color, pad, pad)
; Placed on guaranteed FLOOR corridors of Stages 1..3!
ENEMY_INIT_TBL:
    DB 1, 13*16,  1*16, 1, 0,  8, 0, 0
    DB 1,  1*16,  9*16, 0, 0,  8, 0, 0
    DB 1, 13*16,  5*16, 2, 1,  7, 0, 0
    DB 1, 13*16,  9*16, 1, 1,  7, 0, 0
    DB 1,  7*16,  3*16, 0, 0,  8, 0, 0
    DB 1,  7*16,  7*16, 1, 1,  7, 0, 0

STR_1UP:        DB "1UP", 0
STR_STG:        DB "STG", 0
STR_BMB:        DB "BMB", 0
STR_FIR:        DB "FIR", 0
STR_FOE:        DB "FOE", 0
STR_MAN:        DB "MAN", 0
STR_TITLE:      DB "CLASSIC BOMBERMAN", 0
STR_START:      DB "[SPACE] TO START", 0
STR_CLEAR:      DB "STAGE CLEAR!!", 0
STR_OVER:       DB "GAME OVER", 0
STR_RETRY:      DB "[SPACE] RETRY", 0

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
    INCBIN "build/wave1_assets/bmb_pgt.bin"
DATA_PCT:
    INCBIN "build/wave1_assets/bmb_pct.bin"
DATA_SGT:
    INCBIN "build/wave1_assets/bmb_sgt.bin"
DATA_STAGES:
    INCBIN "build/wave1_assets/bmb_stages.bin"
