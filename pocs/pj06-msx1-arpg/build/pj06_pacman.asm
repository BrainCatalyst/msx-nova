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
RAM_MAZE    EQU $C300       ; 441B (21x21 live maze: 0=empty, 1=wall, 2=dot, 3=pellet, 4=gate, 5=pen)

V_FRAME     EQU $C500
V_RNG       EQU $C502       ; 2B
G_MODE      EQU $C504       ; 0=TITLE, 1=READY, 2=PLAY, 3=CAUGHT, 4=CLEAR, 5=GAMEOVER
G_STAGE     EQU $C505
G_LIVES     EQU $C506
G_SCORE     EQU $C508       ; 2B
G_HISCORE   EQU $C50A       ; 2B
G_DOTS      EQU $C50C       ; 0..190 remaining!
G_FRIGHT    EQU $C50D       ; 0..255 frightened timer (frames/2)
G_EAT_COMBO EQU $C50E       ; 0..3 -> 200, 400, 800, 1600!
G_CHERRY    EQU $C50F       ; 1=Bonus Cherry active at (10,11)!
WAIT_TMR    EQU $C510

; Pac-Man Position (pixel coords inside 21x21 maze: x = tx*8 = 0..160, y = ty*8 = 0..160)
PAC_X       EQU $C512
PAC_Y       EQU $C513
PAC_DIR     EQU $C514       ; 0=RIGHT, 1=LEFT, 2=UP, 3=DOWN
PAC_WANT    EQU $C515       ; Buffered next turn direction!
PAC_MOVED   EQU $C516       ; 1=moved this frame (drives chomp animation)

; 4 Ghosts (4 x 8B = 32B @ $C520..$C53F):
;   +0: x (0..160), +1: y (0..160), +2: dir (0..3), +3: state (0=ACTIVE, 1=FRIGHT, 2=EATEN, 3=PEN_WAIT)
;   +4: color ($08 Red, $0D Pink, $07 Cyan, $09 Amber), +5: release_tmr, +6: personality (0..3), +7: pad
GHOST_TBL   EQU $C520

G_DIRTY     EQU $C544
SFX_TMR     EQU $C545
SFX_TYPE    EQU $C546
WAKA_TOG    EQU $C547
SAT_ROT     EQU $C548

K_L         EQU $C550
K_R         EQU $C551
K_U         EQU $C552
K_D         EQU $C553
K_A         EQU $C554
K_ESC       EQU $C555
OLD_A       EQU $C556
OLD_ESC     EQU $C557
TMP_0       EQU $C560
TMP_1       EQU $C561
TMP_2       EQU $C562
TMP_3       EQU $C563
TMP_4       EQU $C564
NUM_STR     EQU $C570

; Maze screen origin: Col 1 (X=8), Row 2 (Y=16) -> 21x21 fills cols 1..21, rows 2..22!
MAZE_OX     EQU 8
MAZE_OY     EQU 16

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
    LD BC, 288
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $68
    LD (HL), 0
    LDIR
    LD HL, $3D59
    LD (V_RNG), HL
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    ; Blink Power Pellets smoothly every 16 frames
    LD A, (V_FRAME)
    AND 15
    JR NZ, .no_bl
    LD A, 1
    LD (G_DIRTY), A
.no_bl:
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_PAC_PNT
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
    JR Z, .mr
    CP 2
    JR Z, .mp
    CP 3
    JR Z, .mc
    CP 4
    JR Z, .mw
    CALL OVER_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mr:
    CALL READY_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
    JR .sn
.mc:
    CALL CAUGHT_UPDATE
    JR .sn
.mw:
    CALL CLEAR_UPDATE
.sn:
    CALL SOUND_UPDATE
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
    CALL LOAD_MAZE
    CALL RESET_ACTORS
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
    CALL LOAD_MAZE
    CALL RESET_ACTORS
    LD A, 1
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET

LOAD_MAZE:
    LD HL, DATA_MAZE
    LD DE, RAM_MAZE
    LD BC, 441
    LDIR
    LD A, 190
    LD (G_DOTS), A
    XOR A
    LD (G_CHERRY), A
    LD (G_FRIGHT), A
    RET

RESET_ACTORS:
    ; Pac-Man at tile (10, 15) -> px (80, 120) facing LEFT (1)
    LD A, 80
    LD (PAC_X), A
    LD A, 120
    LD (PAC_Y), A
    LD A, 1
    LD (PAC_DIR), A
    LD (PAC_WANT), A
    XOR A
    LD (G_FRIGHT), A
    LD (G_EAT_COMBO), A

    ; Initialize 4 Ghosts from ROM template!
    LD HL, GHOST_INIT_TBL
    LD DE, GHOST_TBL
    LD BC, 32
    LDIR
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

READY_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

CAUGHT_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_LIVES
    DEC (HL)
    JR Z, .cu_ov
    CALL RESET_ACTORS
    LD A, 1
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.cu_ov:
    LD A, 5
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

CLEAR_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_STAGE
    INC (HL)
    CALL LOAD_MAZE
    CALL RESET_ACTORS
    LD A, 1
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; MAZE CELL LOOKUP: (B=tx 0..20, C=ty 0..20) -> HL=RAM_MAZE ptr, A=cell value
; ============================================================================
MAZE_PTR:
    ; Wrap tx around 0..20 for Warp Tunnel!
    LD A, B
    CP 250
    JR C, .mp_w1
    LD B, 20
    JR .mp_y
.mp_w1:
    CP 21
    JR C, .mp_y
    LD B, 0
.mp_y:
    ; offset = C * 21 + B  (21 = 16 + 4 + 1)
    LD L, C
    LD H, 0
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    LD D, H
    LD E, L                 ; DE = *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, DE              ; *20
    LD E, C
    LD D, 0
    ADD HL, DE              ; *21
    LD E, B
    ADD HL, DE              ; +B
    LD DE, RAM_MAZE
    ADD HL, DE
    LD A, (HL)
    RET

; Can Pac-Man enter tile (B, C)? Returns A=1 if passable (0, 2, 3), else 0
CAN_PAC_ENTER:
    CALL MAZE_PTR
    CP 16                   ; THIN AUTO-TILED WALL (16..31)
    JR NC, .cp_no
    CP 4                    ; GATE
    JR Z, .cp_no
    CP 5                    ; GHOST PEN
    JR Z, .cp_no
    LD A, 1
    RET
.cp_no:
    XOR A
    RET

; Can Ghost enter tile (B, C)? (Eaten/exiting ghosts can cross Gate 4 & Pen 5!)
CAN_GHOST_ENTER:
    CALL MAZE_PTR
    CP 16
    JR NC, .cg_no
    LD A, 1
    RET
.cg_no:
    XOR A
    RET

; Direction delta for dir A (0=R, 1=L, 2=U, 3=D) -> B=dx (-1/0/+1), C=dy (-1/0/+1)
DIR_DELTA:
    OR A
    JR NZ, .dd1
    LD B, 1
    LD C, 0
    RET
.dd1:
    CP 1
    JR NZ, .dd2
    LD B, $FF
    LD C, 0
    RET
.dd2:
    CP 2
    JR NZ, .dd3
    LD B, 0
    LD C, $FF
    RET
.dd3:
    LD B, 0
    LD C, 1
    RET

; ============================================================================
; MAIN PLAY LOOP (PAC-MAN + DOTS/PELLETS + 4 GHOSTS AI + COLLISIONS)
; ============================================================================
PLAY_UPDATE:
    ; Capture buffered desired turn direction anytime!
    LD A, (K_R)
    OR A
    JR Z, .kb1
    XOR A
    LD (PAC_WANT), A
.kb1:
    LD A, (K_L)
    OR A
    JR Z, .kb2
    LD A, 1
    LD (PAC_WANT), A
.kb2:
    LD A, (K_U)
    OR A
    JR Z, .kb3
    LD A, 2
    LD (PAC_WANT), A
.kb3:
    LD A, (K_D)
    OR A
    JR Z, .pu_fr
    LD A, 3
    LD (PAC_WANT), A

.pu_fr:
    ; Frightened timer countdown (every 2 frames)
    LD A, (G_FRIGHT)
    OR A
    JR Z, .pu_pac
    LD A, (V_FRAME)
    AND 1
    JR NZ, .pu_pac
    LD HL, G_FRIGHT
    DEC (HL)
    JR NZ, .pu_pac
    ; Frightened expired -> return scared ghosts to ACTIVE!
    LD IX, GHOST_TBL
    LD B, 4
.fr_ex:
    LD A, (IX+3)
    CP 1
    JR NZ, .fr_n
    LD (IX+3), 0
.fr_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .fr_ex
    LD A, 1
    LD (G_DIRTY), A

.pu_pac:
    ; Move Pac-Man 1px per frame (60px/s = crisp arcade feel; check turns on 8px tile centers!)
    XOR A
    LD (PAC_MOVED), A
    LD A, (PAC_X)
    AND 7
    LD B, A
    LD A, (PAC_Y)
    AND 7
    OR B
    JR NZ, .pm_step         ; Not on tile center -> keep moving smoothly

    ; On exact tile center! Try buffered PAC_WANT first!
    LD A, (PAC_WANT)
    CALL DIR_DELTA
    LD A, (PAC_X)
    SRL A
    SRL A
    SRL A
    ADD A, B
    LD B, A
    LD A, (PAC_Y)
    SRL A
    SRL A
    SRL A
    ADD A, C
    LD C, A
    CALL CAN_PAC_ENTER
    OR A
    JR Z, .pm_chk_cur
    LD A, (PAC_WANT)
    LD (PAC_DIR), A
    JR .pm_step

.pm_chk_cur:
    ; Check if current PAC_DIR is clear
    LD A, (PAC_DIR)
    CALL DIR_DELTA
    LD A, (PAC_X)
    SRL A
    SRL A
    SRL A
    ADD A, B
    LD B, A
    LD A, (PAC_Y)
    SRL A
    SRL A
    SRL A
    ADD A, C
    LD C, A
    CALL CAN_PAC_ENTER
    OR A
    JR Z, .pu_ghosts        ; Stopped against wall

.pm_step:
    LD A, 1
    LD (PAC_MOVED), A
    LD A, (PAC_DIR)
    CALL DIR_DELTA
    LD A, (PAC_X)
    ADD A, B
    ; Warp Tunnel wrap at X=0 <-> X=160!
    CP 250
    JR C, .pw1
    LD A, 160
    JR .pw2
.pw1:
    CP 161
    JR C, .pw2
    XOR A
.pw2:
    LD (PAC_X), A
    LD A, (PAC_Y)
    ADD A, C
    LD (PAC_Y), A

    ; Eat Dot / Power Pellet / Cherry on exact tile center!
    LD A, (PAC_X)
    AND 7
    LD B, A
    LD A, (PAC_Y)
    AND 7
    OR B
    JR NZ, .pu_ghosts
    CALL CHECK_EAT_TILE

.pu_ghosts:
    CALL UPDATE_GHOSTS
    CALL CHECK_GHOST_COLLISIONS
    RET

CHECK_EAT_TILE:
    LD A, (PAC_X)
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PAC_Y)
    SRL A
    SRL A
    SRL A
    LD C, A
    ; Check Bonus Cherry at (10, 11)!
    LD A, (G_CHERRY)
    OR A
    JR Z, .ce_dot
    LD A, B
    CP 10
    JR NZ, .ce_dot
    LD A, C
    CP 11
    JR NZ, .ce_dot
    XOR A
    LD (G_CHERRY), A
    LD DE, 200
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
.ce_dot:
    CALL MAZE_PTR
    CP 2                    ; Edible Dot (10 PTS)
    JR Z, .ce_d1
    CP 3                    ; Power Pellet (50 PTS + Frighten Ghosts!)
    RET NZ

    ; EAT POWER PELLET!!
    LD (HL), 0
    LD DE, 50
    CALL ADD_SCORE_DE
    LD A, 220               ; ~7.3 seconds of Frightened Mode!
    LD (G_FRIGHT), A
    XOR A
    LD (G_EAT_COMBO), A
    ; Set all ACTIVE ghosts to FRIGHTENED (1) and reverse their direction!
    LD IX, GHOST_TBL
    LD B, 4
.pp_lp:
    LD A, (IX+3)
    OR A
    JR NZ, .pp_n
    LD (IX+3), 1
    LD A, (IX+2)
    XOR 1                   ; 0<->1, 2<->3 exact reverse!
    LD (IX+2), A
.pp_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .pp_lp
    LD A, 2
    CALL PLAY_SFX
    JR .ce_dec

.ce_d1:
    LD (HL), 0
    LD DE, 10
    CALL ADD_SCORE_DE
    LD A, (WAKA_TOG)
    XOR 1
    LD (WAKA_TOG), A
    LD A, 1
    CALL PLAY_SFX

.ce_dec:
    LD A, 1
    LD (G_DIRTY), A
    LD HL, G_DOTS
    DEC (HL)
    LD A, (HL)
    ; Spawn Bonus Cherry at 120 dots remaining!
    CP 120
    JR NZ, .ce_chk0
    LD A, 1
    LD (G_CHERRY), A
    RET
.ce_chk0:
    OR A
    RET NZ
    ; STAGE CLEAR!! ALL 190 DOTS EATEN!!
    LD A, 4
    LD (G_MODE), A
    LD A, 75
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

; ============================================================================
; 4-GHOST AI (BLINKY / PINKY / INKY / CLYDE: CHASE / FRIGHTENED / EATEN)
; ============================================================================
UPDATE_GHOSTS:
    LD IX, GHOST_TBL
    LD B, 4
.ug_lp:
    PUSH BC
    ; Check pen release timer
    LD A, (IX+3)
    CP 3                    ; PEN_WAIT
    JR NZ, .ug_act
    LD A, (IX+5)
    OR A
    JR Z, .ug_rel
    DEC (IX+5)
    JP .ug_nx
.ug_rel:
    ; Release from pen directly outside gate at (10, 7) -> px (80, 56)!
    LD (IX+0), 80
    LD (IX+1), 56
    LD (IX+2), 1
    LD (IX+3), 0
    JP .ug_nx

.ug_act:
    ; Speed throttle: FRIGHTENED moves half speed, ACTIVE moves 3/4 speed, EATEN moves full speed (2px)!
    CP 1                    ; FRIGHTENED
    JR NZ, .ug_s2
    LD A, (V_FRAME)
    AND 1
    JP NZ, .ug_nx
    JR .ug_go
.ug_s2:
    CP 2                    ; EATEN -> return to home (80, 56) fast!
    JR Z, .ug_eaten
    ; Normal ACTIVE ghost: skip 1 of every 4 frames (45px/s vs Pac-Man 60px/s -> fair & responsive!)
    LD A, (V_FRAME)
    AND 3
    JP Z, .ug_nx
    JR .ug_go

.ug_eaten:
    ; Move eaten eyes straight back to (80, 56) and respawn!
    LD A, (IX+0)
    CP 80
    JR Z, .ue_y
    JR C, .ue_xp
    DEC (IX+0)
    DEC (IX+0)
    JR .ue_y
.ue_xp:
    INC (IX+0)
    INC (IX+0)
.ue_y:
    LD A, (IX+1)
    CP 56
    JR Z, .ue_chk
    JR C, .ue_yp
    DEC (IX+1)
    DEC (IX+1)
    JR .ue_chk
.ue_yp:
    INC (IX+1)
    INC (IX+1)
.ue_chk:
    LD A, (IX+0)
    SUB 80
    CP 3
    JR NC, .ug_nx
    LD A, (IX+1)
    SUB 56
    CP 3
    JR NC, .ug_nx
    LD (IX+0), 80
    LD (IX+1), 56
    LD (IX+3), 0            ; Respawn ACTIVE!
    JP .ug_nx

.ug_go:
    ; Choose direction on exact 8px tile intersections!
    LD A, (IX+0)
    AND 7
    LD C, A
    LD A, (IX+1)
    AND 7
    OR C
    JR NZ, .ug_step
    CALL GHOST_PICK_DIR

.ug_step:
    LD A, (IX+2)
    CALL DIR_DELTA
    LD A, (IX+0)
    ADD A, B
    CP 250
    JR C, .gw1
    LD A, 160
    JR .gw2
.gw1:
    CP 161
    JR C, .gw2
    XOR A
.gw2:
    LD (IX+0), A
    LD A, (IX+1)
    ADD A, C
    LD (IX+1), A

.ug_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ug_lp
    RET

; Choose best non-reversing legal direction at intersection for Ghost IX!
; Target tile (TMP_2, TMP_3): Pac-Man (or offset for Pinky/Inky/Clyde, or random when frightened)
GHOST_PICK_DIR:
    LD A, (PAC_X)
    SRL A
    SRL A
    SRL A
    LD (TMP_2), A
    LD A, (PAC_Y)
    SRL A
    SRL A
    SRL A
    LD (TMP_3), A

    ; Personality variation: Pinky(+1) aims ahead, Inky(+2) flanks, Clyde(+3) scatters randomly
    LD A, (IX+6)
    OR A
    JR Z, .gp_eval          ; Blinky: direct hunter!
    CP 3
    JR Z, .gp_rand
    CP 1
    JR NZ, .gp_inky
    ; Pinky: aim 3 tiles ahead of Pac-Man!
    LD A, (PAC_DIR)
    CALL DIR_DELTA
    LD A, (TMP_2)
    ADD A, B
    ADD A, B
    LD (TMP_2), A
    LD A, (TMP_3)
    ADD A, C
    ADD A, C
    LD (TMP_3), A
    JR .gp_eval
.gp_inky:
    ; Inky: slight flank offset
    LD A, (TMP_2)
    XOR 3
    LD (TMP_2), A
    JR .gp_eval
.gp_rand:
    CALL NEXT_RNG
    AND 15
    ADD A, 2
    LD (TMP_2), A
    CALL NEXT_RNG
    AND 15
    ADD A, 2
    LD (TMP_3), A

.gp_eval:
    ; If FRIGHTENED (state==1), randomize target so ghosts flee unpredictably!
    LD A, (IX+3)
    CP 1
    JR NZ, .gp_scan
    CALL NEXT_RNG
    AND 15
    LD (TMP_2), A
    CALL NEXT_RNG
    AND 15
    LD (TMP_3), A

.gp_scan:
    LD A, 255
    LD (TMP_0), A           ; best_dist
    LD A, (IX+2)
    LD (TMP_1), A           ; best_dir
    XOR A                   ; test dir D = 0..3
.gp_lp:
    LD (TMP_4), A
    ; Avoid 180-degree reverse unless forced
    LD B, A
    LD A, (IX+2)
    XOR 1
    CP B
    JR Z, .gp_nx

    LD A, B
    CALL DIR_DELTA
    LD A, (IX+0)
    SRL A
    SRL A
    SRL A
    ADD A, B
    LD B, A
    LD A, (IX+1)
    SRL A
    SRL A
    SRL A
    ADD A, C
    LD C, A
    PUSH BC
    CALL CAN_PAC_ENTER      ; stay out of pen once released
    POP BC
    OR A
    JR Z, .gp_nx

    ; Manhattan distance |B - TMP_2| + |C - TMP_3|
    LD A, (TMP_2)
    SUB B
    JR NC, .ga1
    NEG
.ga1:
    LD D, A
    LD A, (TMP_3)
    SUB C
    JR NC, .ga2
    NEG
.ga2:
    ADD A, D
    LD E, A
    LD A, (TMP_0)
    CP E
    JR C, .gp_nx
    LD A, E
    LD (TMP_0), A
    LD A, (TMP_4)
    LD (TMP_1), A

.gp_nx:
    LD A, (TMP_4)
    INC A
    CP 4
    JP C, .gp_lp

    LD A, (TMP_0)
    CP 255
    JR NZ, .gp_set
    ; Dead-end fallback -> reverse
    LD A, (IX+2)
    XOR 1
    LD (IX+2), A
    RET
.gp_set:
    LD A, (TMP_1)
    LD (IX+2), A
    RET

CHECK_GHOST_COLLISIONS:
    LD IX, GHOST_TBL
    LD B, 4
.cg_lp:
    PUSH BC
    LD A, (IX+3)
    CP 2                    ; EATEN or PEN_WAIT -> no collision
    JR NC, .cg_nx
    ; |PAC_X - gx| < 6 and |PAC_Y - gy| < 6
    LD A, (PAC_X)
    SUB (IX+0)
    JR NC, .cx1
    NEG
.cx1:
    CP 6
    JR NC, .cg_nx
    LD A, (PAC_Y)
    SUB (IX+1)
    JR NC, .cy1
    NEG
.cy1:
    CP 6
    JR NC, .cg_nx

    ; COLLISION!
    LD A, (IX+3)
    CP 1                    ; FRIGHTENED -> EAT GHOST!!
    JR Z, .cg_eat
    ; CAUGHT BY GHOST!
    LD A, 3
    LD (G_MODE), A
    LD A, 50
    LD (WAIT_TMR), A
    LD A, 5
    CALL PLAY_SFX
    POP BC
    RET

.cg_eat:
    LD (IX+3), 2            ; Switch to EATEN eyes!
    ; Escalating 200 -> 400 -> 800 -> 1600 PTS!
    LD A, (G_EAT_COMBO)
    LD HL, 200
    OR A
    JR Z, .ce_sc
    LD B, A
.ce_sh:
    ADD HL, HL
    DJNZ .ce_sh
.ce_sc:
    EX DE, HL
    CALL ADD_SCORE_DE
    LD A, (G_EAT_COMBO)
    CP 3
    JR NC, .ce_s2
    INC A
    LD (G_EAT_COMBO), A
.ce_s2:
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
.cg_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .cg_lp
    RET

ADD_SCORE_DE:
    LD HL, (G_SCORE)
    ADD HL, DE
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
; MAZE + RIGHT ARCADE INFO PANEL RENDERER
; ============================================================================
RENDER_PAC_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Stamp 21x21 Maze at cols 1..21, rows 2..22!
    LD HL, RAM_MAZE
    LD C, 2                 ; screen row 2..22
.rm_y:
    PUSH BC
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 1
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP BC
    ; Restore HL = RAM_MAZE row ptr? Save HL properly!
    JR .rm_fix
.rm_fix:
    ; Redo cleanly without clobbering HL!
    LD HL, RAM_MAZE
    LD C, 2
.ry2:
    PUSH HL
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 1
    ADD HL, DE
    EX DE, HL               ; DE = PNT row start
    POP HL                  ; HL = RAM_MAZE row start
    LD B, 21
.rx2:
    LD A, (HL)
    INC HL
    CP 5                    ; Pen interior -> empty black
    JR Z, .rx_0
    CP 3                    ; Blinking Power Pellet!
    JR NZ, .rx_w
    LD A, (V_FRAME)
    AND 16
    LD A, 3
    JR Z, .rx_w
.rx_0:
    XOR A
.rx_w:
    LD (DE), A
    INC DE
    DJNZ .rx2
    INC C
    LD A, C
    CP 23
    JR C, .ry2

    ; Bonus Cherry at (10, 11) -> screen (11, 13)
    LD A, (G_CHERRY)
    OR A
    JR Z, .rp_hud
    LD A, 5
    LD (RAM_PNT + 13*32 + 11), A

.rp_hud:
    ; Top Banner above Maze (row 0)
    LD HL, STR_PTITLE
    LD B, 4
    LD C, 0
    LD D, 0
    CALL PNT_STR

    ; Right Arcade Info Panel (cols 23..31)
    LD HL, STR_1UP
    LD B, 24
    LD C, 2
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 24
    LD C, 3
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HI
    LD B, 24
    LD C, 5
    LD D, 96
    CALL PNT_STR
    LD HL, (G_HISCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 24
    LD C, 6
    LD D, 0
    CALL PNT_STR

    LD HL, STR_STG
    LD B, 24
    LD C, 8
    LD D, 96
    CALL PNT_STR
    LD A, (G_STAGE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 24
    LD C, 9
    LD D, 0
    CALL PNT_STR

    LD HL, STR_DOTS
    LD B, 24
    LD C, 11
    LD D, 96
    CALL PNT_STR
    LD A, (G_DOTS)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 1
    LD B, 24
    LD C, 12
    LD D, 0
    CALL PNT_STR

    ; Power Status
    LD A, (G_FRIGHT)
    OR A
    JR Z, .rp_lv
    LD HL, STR_PWR
    LD B, 24
    LD C, 14
    LD D, 0
    CALL PNT_STR

.rp_lv:
    LD HL, STR_LIVES
    LD B, 24
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, (G_LIVES)
    OR A
    JR Z, .rp_st
    LD B, A
    LD HL, RAM_PNT + 18*32 + 24
.pl_lp:
    LD (HL), 6              ; Mini Yellow Pac-Man Icon!
    INC HL
    INC HL
    DJNZ .pl_lp

.rp_st:
    LD A, (G_MODE)
    OR A
    JR Z, .pm_t
    CP 1
    JR Z, .pm_r
    CP 4
    JR Z, .pm_c
    CP 5
    JR Z, .pm_o
    RET
.pm_t:
    LD HL, STR_PSTART
    LD B, 6
    LD C, 13
    LD D, 0
    CALL PNT_STR
    RET
.pm_r:
    LD HL, STR_READY
    LD B, 9
    LD C, 13
    LD D, 0
    CALL PNT_STR
    RET
.pm_c:
    LD HL, STR_PCLR
    LD B, 7
    LD C, 13
    LD D, 0
    CALL PNT_STR
    RET
.pm_o:
    LD HL, STR_POVER
    LD B, 7
    LD C, 13
    LD D, 0
    CALL PNT_STR
    RET

; Round-Robin Multiplexed Hardware Sprites (1 Pac-Man + 4 Ghosts = 5 total, ZERO drop!)
UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR

    ; Emit Pac-Man Sprite (Yellow $0B, centered at MAZE_OX + PAC_X - 4, MAZE_OY + PAC_Y - 5)
    LD A, (PAC_Y)
    ADD A, MAZE_OY - 5
    OUT (VDP_DATA), A
    LD A, (PAC_X)
    ADD A, MAZE_OX - 4
    OUT (VDP_DATA), A
    ; Animated chomp mouth when moving!
    LD A, (V_FRAME)
    AND 4
    JR Z, .sp_op
    XOR A                   ; pat 0 = closed circle
    JR .sp_p
.sp_op:
    LD A, (PAC_DIR)
    INC A                   ; 1=R, 2=L, 3=U, 4=D
    ADD A, A
    ADD A, A                ; *4 for 16x16 sprite pattern index!
.sp_p:
    OUT (VDP_DATA), A
    LD A, 11                ; Classic Arcade Yellow!
    OUT (VDP_DATA), A

    ; Emit 4 Ghosts in round-robin order (SAT_ROT rotates 0..3 every frame!)
    LD HL, SAT_ROT
    INC (HL)
    LD A, (HL)
    AND 3
    LD B, 4
.sg_lp:
    PUSH BC
    PUSH AF
    ADD A, A
    ADD A, A
    ADD A, A                ; *8
    LD E, A
    LD D, 0
    LD IX, GHOST_TBL
    ADD IX, DE

    LD A, (IX+1)
    ADD A, MAZE_OY - 5
    OUT (VDP_DATA), A
    LD A, (IX+0)
    ADD A, MAZE_OX - 4
    OUT (VDP_DATA), A

    ; Pattern & Color by ghost state (0=ACTIVE, 1=FRIGHT, 2=EATEN, 3=PEN)
    LD A, (IX+3)
    CP 2
    JR Z, .sg_ey
    CP 1
    JR Z, .sg_fr
    ; Active/Pen: skirt wiggle between pat 20 (#5) and pat 24 (#6)
    LD A, (V_FRAME)
    AND 8
    LD A, 20
    JR Z, .sg_ap
    LD A, 24
.sg_ap:
    OUT (VDP_DATA), A
    LD A, (IX+4)            ; Blinky Red / Pinky Pink / Inky Cyan / Clyde Amber!
    OUT (VDP_DATA), A
    JR .sg_nx

.sg_fr:
    LD A, 28                ; pat #7 Frightened Ghost!
    OUT (VDP_DATA), A
    ; Flash White/Blue when G_FRIGHT < 50!
    LD A, (G_FRIGHT)
    CP 50
    LD A, 5                 ; Scared Dark/Cobalt Blue!
    JR NC, .sg_fc
    LD A, (V_FRAME)
    AND 8
    LD A, 5
    JR Z, .sg_fc
    LD A, 15                ; Blinking White warning!
.sg_fc:
    OUT (VDP_DATA), A
    JR .sg_nx

.sg_ey:
    LD A, 32                ; pat #8 Eyes Only!
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

.sg_nx:
    POP AF
    INC A
    AND 3
    POP BC
    DJNZ .sg_lp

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
    CP 1
    LD A, 4
    JR Z, .st
    CP 4
    LD A, 20
    JR Z, .st
    CP 5
    LD A, 24
    JR Z, .st
    LD A, 12
.st:
    LD (SFX_TMR), A
    RET

SOUND_UPDATE:
    ; Subtle background siren during PLAY (higher warble when FRIGHTENED!)
    LD A, (G_MODE)
    CP 2
    JR NZ, .sr_o
    LD A, (G_FRIGHT)
    OR A
    JR Z, .sr_n
    LD A, (V_FRAME)
    AND 7
    ADD A, A
    ADD A, A
    ADD A, $50
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 4
    CALL PSG_OUT
    JR .su_sf
.sr_n:
    LD A, (V_FRAME)
    AND 15
    ADD A, A
    ADD A, $80
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 3
    CALL PSG_OUT
    JR .su_sf
.sr_o:
    LD A, 8
    LD E, 0
    CALL PSG_OUT

.su_sf:
    LD A, (SFX_TMR)
    OR A
    JP Z, .sf_o
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .s1               ; Iconic Waka-Waka alternating pitch!
    CP 2
    JR Z, .s2               ; Power Pellet
    CP 3
    JR Z, .s3               ; Eat Ghost / Cherry chime
    CP 4
    JR Z, .s4               ; Start / Clear fanfare
    ; Caught descending slide
    LD A, 24
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1:
    LD A, (WAKA_TOG)
    OR A
    LD E, $60
    JR Z, .s1o
    LD E, $82
.s1o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s2:
    LD A, C
    ADD A, A
    ADD A, $30
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 12
    SUB C
    ADD A, A
    ADD A, $20
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s4:
    LD A, C
    ADD A, $1A
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.sf_o:
    LD A, 10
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

; 4 Ghosts Initial Table: x, y, dir, state, color, release_tmr, personality, pad
GHOST_INIT_TBL:
    DB 80, 56, 1, 0,  8,   0, 0, 0   ; Blinky (Red $08) starts outside gate immediately!
    DB 72, 72, 0, 3, 13,  60, 1, 0   ; Pinky  (Pink $0D) exits after 1s
    DB 80, 72, 1, 3,  7, 130, 2, 0   ; Inky   (Cyan $07) exits after 2.2s
    DB 88, 72, 0, 3,  9, 200, 3, 0   ; Clyde  (Amber $09) exits after 3.3s

STR_PTITLE:     DB "CLASSIC PAC-MAN", 0
STR_1UP:        DB "1UP", 0
STR_HI:         DB "HIGH", 0
STR_STG:        DB "STAGE", 0
STR_DOTS:       DB "DOTS", 0
STR_PWR:        DB "POWER!", 0
STR_LIVES:      DB "LIVES", 0
STR_PSTART:     DB "[SPACE] START", 0
STR_READY:      DB "READY!", 0
STR_PCLR:       DB "STAGE CLEAR!", 0
STR_POVER:      DB "GAME OVER!", 0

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
    INCBIN "build/arcade4_assets/pac_pgt.bin"
DATA_PCT:
    INCBIN "build/arcade4_assets/pac_pct.bin"
DATA_SGT:
    INCBIN "build/arcade4_assets/pac_sgt.bin"
DATA_MAZE:
    INCBIN "build/arcade4_assets/pac_maze.bin"
