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

RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
RAM_GRID    EQU $C300       ; 49B (7x7 cell types: 0=FLR,1=PED12,2=PED24,3=SW,4=GATE)

V_FRAME     EQU $C400
G_MODE      EQU $C402       ; 0=TITLE, 1=PLAY, 2=WIN
CUR_ROOM    EQU $C403       ; 0, 1, 2
GEMS_GOT    EQU $C404       ; 0..3
GATE_OPEN   EQU $C405       ; 0=LOCKED, 1=OPEN
SW_TOTAL    EQU $C406
SW_LIT      EQU $C407

; Player 3D Isometric State (16 subpixels = 1 cell, 0..96 = cells 0..6):
PL_GX       EQU $C410       ; 0..96
PL_GY       EQU $C411       ; 0..96
PL_Z        EQU $C412       ; 0..48 px elevation
PL_VZ       EQU $C413       ; signed vertical velocity (-6..+6)
PL_GNDZ     EQU $C414       ; floor/crate height directly under player
PL_INV      EQU $C415       ; brief hit invulnerability timer

; 2 Pushable Crates (stored in subpixels 0..96, snapped to 16px cells):
CR0_GX      EQU $C420
CR0_GY      EQU $C421
CR0_ONSW    EQU $C422
CR1_GX      EQU $C424
CR1_GY      EQU $C425
CR1_ONSW    EQU $C426

; Room Crystal Relic:
CRYS_ACT    EQU $C430
CRYS_GX     EQU $C431
CRYS_GY     EQU $C432
CRYS_Z      EQU $C433

; Patrolling Sentinel Orb:
SENT_GX     EQU $C438
SENT_GY     EQU $C439
SENT_DIR    EQU $C43A       ; +1 or $FF (-1)

; Depth-Sort Table for 5 Dynamic 3D Entities (5 x 6B = 30B @ $C450..$C46D):
;   +0: sort_key (higher = closer to camera = drawn first / ON TOP in TMS9918A SAT!)
;   +1: sx (pixel X)
;   +2: sy (pixel Y)
;   +3: pat (0, 12, 16, 20)
;   +4: col
;   +5: flags (bit0 = is_knight -> also emit White Helm pat 4 right before body!)
SORT_TBL    EQU $C450
SORT_CNT    EQU $C470

G_DIRTY     EQU $C480
SFX_TMR     EQU $C481
SFX_TYPE    EQU $C482

K_L         EQU $C490
K_R         EQU $C491
K_U         EQU $C492
K_D         EQU $C493
K_A         EQU $C494       ; SPACE / Z (Jump / Start)
K_RST       EQU $C495       ; R (Reset Room)
K_ESC       EQU $C496
OLD_A       EQU $C498
OLD_RST     EQU $C499
OLD_ESC     EQU $C49A

TMP_0       EQU $C4A0
TMP_1       EQU $C4A1
TMP_2       EQU $C4A2
TMP_3       EQU $C4A3
TMP_4       EQU $C4A4
TMP_5       EQU $C4A5
NUM_STR     EQU $C4B0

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites!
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

    ; Load 3 Independent Isometric Banks (PGT0/1/2 + PCT0/1/2) & 16x16 Sprites!
    LD HL, DATA_PGT0
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT1
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT1
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 224              ; 7 x 32B 16x16 sprites
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $A8
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SORTED_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_HUD_PNT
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
    CALL WIN_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (CUR_ROOM), A
    LD (GEMS_GOT), A
    CALL LOAD_ROOM
    RET

START_GAME:
    XOR A
    LD (CUR_ROOM), A
    LD (GEMS_GOT), A
    LD A, 1
    LD (G_MODE), A
    CALL LOAD_ROOM
    RET

; Load room CUR_ROOM (0, 1, 2): copies PNT rows 2..19 + 49B grid + entity spawns!
LOAD_ROOM:
    ; 1) Clear RAM_PNT, then copy 576B isometric room artwork into rows 2..19 ($C040..$C27F)!
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    LD A, (CUR_ROOM)
    LD HL, DATA_ROOMS
    LD DE, 576
    OR A
    JR Z, .lr_p
    LD B, A
.lr_pa:
    ADD HL, DE
    DJNZ .lr_pa
.lr_p:
    LD DE, RAM_PNT + 64     ; row 2 col 0
    LD BC, 576
    LDIR

    ; 2) Copy 64B room metadata -> RAM_GRID (49B) + spawn positions (cell * 16)!
    LD A, (CUR_ROOM)
    LD HL, DATA_META
    LD DE, 64
    OR A
    JR Z, .lr_m
    LD B, A
.lr_ma:
    ADD HL, DE
    DJNZ .lr_ma
.lr_m:
    PUSH HL
    LD DE, RAM_GRID
    LD BC, 49
    LDIR
    POP IX                  ; IX = room meta base

    ; Player spawn (cell * 16)
    LD A, (IX+49)
    CALL MUL16
    LD (PL_GX), A
    LD A, (IX+50)
    CALL MUL16
    LD (PL_GY), A
    XOR A
    LD (PL_Z), A
    LD (PL_VZ), A
    LD (PL_GNDZ), A
    LD (PL_INV), A

    ; Crates 0 & 1
    LD A, (IX+51)
    CALL MUL16
    LD (CR0_GX), A
    LD A, (IX+52)
    CALL MUL16
    LD (CR0_GY), A
    LD A, (IX+53)
    CALL MUL16
    LD (CR1_GX), A
    LD A, (IX+54)
    CALL MUL16
    LD (CR1_GY), A

    ; Crystal Relic
    LD A, 1
    LD (CRYS_ACT), A
    LD A, (IX+55)
    CALL MUL16
    LD (CRYS_GX), A
    LD A, (IX+56)
    CALL MUL16
    LD (CRYS_GY), A
    LD A, (IX+57)
    LD (CRYS_Z), A

    ; Patrolling Sentinel Orb
    LD A, (IX+58)
    CALL MUL16
    LD (SENT_GX), A
    LD A, (IX+59)
    CALL MUL16
    LD (SENT_GY), A
    LD A, (IX+60)
    LD (SENT_DIR), A

    CALL CHECK_SWITCHES
    LD A, 1
    LD (G_DIRTY), A
    RET

MUL16:
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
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

WIN_UPDATE:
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
; 3D ISOMETRIC GAMEPLAY UPDATE (60FPS MOVE, PUSH CRATES, JUMP, SWITCH, GATE!)
; ============================================================================
PLAY_UPDATE:
    ; [R] Reset current room?
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .pu_inv
    LD A, 2
    CALL PLAY_SFX
    CALL LOAD_ROOM
    RET

.pu_inv:
    LD A, (PL_INV)
    OR A
    JR Z, .pu_mv
    DEC A
    LD (PL_INV), A

.pu_mv:
    ; 1) 4-Way Isometric Movement (Speed = 2 subpixels/frame -> crisp 8 frames per cell!)
    LD D, 0                 ; dgx
    LD E, 0                 ; dgy
    LD A, (K_R)
    OR A
    JR Z, .m_l
    LD D, 2                 ; SE (+gx)
    JR .m_try
.m_l:
    LD A, (K_L)
    OR A
    JR Z, .m_d
    LD D, $FE               ; NW (-gx = -2)
    JR .m_try
.m_d:
    LD A, (K_D)
    OR A
    JR Z, .m_u
    LD E, 2                 ; SW (+gy)
    JR .m_try
.m_u:
    LD A, (K_U)
    OR A
    JR Z, .m_jmp
    LD E, $FE               ; NE (-gy = -2)

.m_try:
    ; Candidate (new_gx, new_gy) clamped to [0..96]
    LD A, (PL_GX)
    ADD A, D
    BIT 7, A
    JR NZ, .m_jmp           ; < 0
    CP 97
    JR NC, .m_jmp           ; > 96
    LD B, A                 ; B = cand_gx
    LD A, (PL_GY)
    ADD A, E
    BIT 7, A
    JR NZ, .m_jmp
    CP 97
    JR NC, .m_jmp
    LD C, A                 ; C = cand_gy

    ; Check 3D height at candidate footprint (B, C) using center cell ((B+8)>>4, (C+8)>>4)!
    PUSH BC
    PUSH DE
    CALL GET_SUPPORT_Z_FP   ; returns A = support_z (0/12/24), L = crate_hit ($FF or 0/1)
    POP DE
    POP BC
    LD H, A                 ; H = target_z
    LD A, (PL_Z)
    CP H
    JR NC, .mv_ok           ; PL_Z >= target_z -> walk/glide smoothly over it!

    ; Blocked by higher surface! If it's a Pushable Crate (L = 0 or 1) and PL_Z == 0 -> PUSH IT!
    LD A, (PL_Z)
    OR A
    JR NZ, .m_jmp
    LD A, L
    CP 2
    JR NC, .m_jmp
    CALL TRY_PUSH_CRATE     ; A=crate idx (0/1), D=dgx, E=dgy -> pushes crate by 16 if free!
    JR .m_jmp

.mv_ok:
    LD A, B
    LD (PL_GX), A
    LD A, C
    LD (PL_GY), A

.m_jmp:
    ; 2) Jump Physics [SPACE / Z]
    LD A, (PL_GX)
    LD B, A
    LD A, (PL_GY)
    LD C, A
    CALL GET_SUPPORT_Z_FP
    LD (PL_GNDZ), A         ; live ground height directly below player!

    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .z_phys
    ; Can jump if standing on ground/pedestal/crate (PL_Z == PL_GNDZ)!
    LD A, (PL_Z)
    LD HL, PL_GNDZ
    CP (HL)
    JR NZ, .z_phys
    LD A, 5                 ; Brisk upward jump velocity (+5 -> peak +20px above floor/crate!)
    LD (PL_VZ), A
    LD A, 1
    CALL PLAY_SFX

.z_phys:
    ; Integrate Z += VZ; every 2 frames VZ -= 1 (gravity); clamp landing at PL_GNDZ!
    LD A, (PL_VZ)
    LD B, A
    LD A, (PL_Z)
    ADD A, B
    BIT 7, A
    JR Z, .z_pos
    XOR A
.z_pos:
    ; Land on PL_GNDZ if falling (VZ <= 0) and new_z <= PL_GNDZ
    LD HL, PL_GNDZ
    CP (HL)
    JR NC, .z_air
    LD A, (HL)
    LD (PL_Z), A
    XOR A
    LD (PL_VZ), A
    JR .pu_ent
.z_air:
    LD (PL_Z), A
    ; Apply gravity every 2 frames when airborne (PL_Z > PL_GNDZ or VZ > 0)
    LD HL, PL_GNDZ
    CP (HL)
    JR NZ, .do_grav
    LD A, (PL_VZ)
    OR A
    JR Z, .pu_ent
.do_grav:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .pu_ent
    LD A, (PL_VZ)
    DEC A
    CP $FA                  ; terminal fall speed -6
    JR NZ, .g_s
    LD A, $FB
.g_s:
    LD (PL_VZ), A

.pu_ent:
    ; 3) Update Patrolling Sentinel Orb (moves every 2 frames along gx in [16..80]!)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .chk_col
    LD A, (SENT_DIR)
    LD B, A
    LD A, (SENT_GX)
    ADD A, B
    CP 81
    JR C, .sn_lo
    LD A, 80
    LD (SENT_GX), A
    LD A, $FF
    LD (SENT_DIR), A
    JR .chk_col
.sn_lo:
    CP 16
    JR NC, .sn_st
    LD A, 16
    LD (SENT_GX), A
    LD A, 1
    LD (SENT_DIR), A
    JR .chk_col
.sn_st:
    LD (SENT_GX), A

.chk_col:
    ; 4) Check Crystal Relic Collection (within 10 subpixels X/Y and |PL_Z - CRYS_Z| <= 12!)
    LD A, (CRYS_ACT)
    OR A
    JR Z, .chk_sent
    LD A, (PL_GX)
    LD HL, CRYS_GX
    SUB (HL)
    JR NC, .cxp
    NEG
.cxp:
    CP 11
    JR NC, .chk_sent
    LD A, (PL_GY)
    LD HL, CRYS_GY
    SUB (HL)
    JR NC, .cyp
    NEG
.cyp:
    CP 11
    JR NC, .chk_sent
    LD A, (PL_Z)
    LD HL, CRYS_Z
    SUB (HL)
    JR NC, .czp
    NEG
.czp:
    CP 14
    JR NC, .chk_sent
    ; COLLECTED CRYSTAL RELIC!!
    XOR A
    LD (CRYS_ACT), A
    LD HL, GEMS_GOT
    INC (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A

.chk_sent:
    ; 5) Check Sentinel Collision (only when PL_Z < 10 — you can JUMP OVER IT!)
    LD A, (PL_INV)
    OR A
    JR NZ, .chk_gate
    LD A, (PL_Z)
    CP 10
    JR NC, .chk_gate        ; Safely jumped over Sentinel!
    LD A, (PL_GX)
    LD HL, SENT_GX
    SUB (HL)
    JR NC, .sxp
    NEG
.sxp:
    CP 9
    JR NC, .chk_gate
    LD A, (PL_GY)
    LD HL, SENT_GY
    SUB (HL)
    JR NC, .syp
    NEG
.syp:
    CP 9
    JR NC, .chk_gate
    ; Hit Sentinel -> bounce back to room start with brief invuln!
    LD A, 3
    CALL PLAY_SFX
    LD A, 45
    LD (PL_INV), A
    CALL LOAD_ROOM
    RET

.chk_gate:
    ; 6) Check Open NE Exit Gate at cell (3, 0) -> (gx in 40..56, gy <= 6)!
    LD A, (GATE_OPEN)
    OR A
    RET Z
    LD A, (PL_GY)
    CP 7
    RET NC
    LD A, (PL_GX)
    SUB 48
    JR NC, .gxp
    NEG
.gxp:
    CP 10
    RET NC
    ; ENTERED OPEN GATE -> NEXT ROOM OR VICTORY!!
    LD A, 4
    CALL PLAY_SFX
    LD A, (CUR_ROOM)
    INC A
    CP 3
    JR NC, .all_win
    LD (CUR_ROOM), A
    CALL LOAD_ROOM
    RET
.all_win:
    LD A, 2
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; GET SUPPORT HEIGHT Z AT SUBPIXEL COORD (B=gx_fp, C=gy_fp)
; Returns A = height Z (0, 12, or 24), L = crate index hit (0/1, or $FF)
; ============================================================================
GET_SUPPORT_Z_FP:
    ; First check overlap with Pushable Crates 0 & 1 (within 11 subpixels!)
    LD L, $FF
    LD A, B
    LD HL, CR0_GX
    SUB (HL)
    JR NC, .c0x
    NEG
.c0x:
    CP 11
    JR NC, .chk_c1
    LD A, C
    LD HL, CR0_GY
    SUB (HL)
    JR NC, .c0y
    NEG
.c0y:
    CP 11
    JR NC, .chk_c1
    LD A, 12                ; Crate 0 top is at Z=12!
    LD L, 0
    RET
.chk_c1:
    LD A, B
    LD HL, CR1_GX
    SUB (HL)
    JR NC, .c1x
    NEG
.c1x:
    CP 11
    JR NC, .chk_grd
    LD A, C
    LD HL, CR1_GY
    SUB (HL)
    JR NC, .c1y
    NEG
.c1y:
    CP 11
    JR NC, .chk_grd
    LD A, 12                ; Crate 1 top is at Z=12!
    LD L, 1
    RET

.chk_grd:
    ; Convert center (B+8)>>4, (C+8)>>4 -> cell (0..6, 0..6)
    LD A, B
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    CP 7
    JR C, .gx_c
    LD A, 6
.gx_c:
    LD D, A
    LD A, C
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    CP 7
    JR C, .gy_c
    LD A, 6
.gy_c:
    ; idx = gy * 7 + gx
    LD E, A
    ADD A, A                ; *2
    ADD A, A                ; *4
    ADD A, A                ; *8
    SUB E                   ; *7
    ADD A, D
    LD E, A
    LD D, 0
    LD HL, RAM_GRID
    ADD HL, DE
    LD A, (HL)
    LD L, $FF
    CP 1
    LD A, 12
    RET Z
    LD A, (HL)
    CP 2
    LD A, 24
    RET Z
    XOR A
    RET

; ============================================================================
; PUSH CRATE A (0 or 1) IN DIRECTION (D=dgx +/-2, E=dgy +/-2) BY 2 SUBPIXELS!
; ============================================================================
TRY_PUSH_CRATE:
    PUSH DE                 ; save push vector (D=dgx, E=dgy)
    OR A
    LD IX, CR0_GX
    LD IY, CR1_GX
    JR Z, .tp_g
    LD IX, CR1_GX
    LD IY, CR0_GX
.tp_g:
    LD A, (IX+0)
    ADD A, D
    BIT 7, A
    JR NZ, .tp_fail
    CP 97
    JR NC, .tp_fail
    LD B, A                 ; new crate gx
    LD A, (IX+1)
    ADD A, E
    BIT 7, A
    JR NZ, .tp_fail
    CP 97
    JR NC, .tp_fail
    LD C, A                 ; new crate gy

    ; Check other crate IY collision (< 14 subpixels!)
    LD A, B
    SUB (IY+0)
    JR NC, .ocx
    NEG
.ocx:
    CP 14
    JR NC, .tp_grd
    LD A, C
    SUB (IY+1)
    JR NC, .ocy
    NEG
.ocy:
    CP 14
    JR C, .tp_fail          ; Hits other crate!

.tp_grd:
    ; Check static pedestal at crate center ((B+8)>>4, (C+8)>>4) -> must be Z==0 (not pedestal 1 or 2)!
    LD A, B
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD H, A
    LD A, C
    ADD A, 8
    SRL A
    SRL A
    SRL A
    SRL A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB L
    ADD A, H
    LD E, A
    LD D, 0
    LD HL, RAM_GRID
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .tp_fail          ; Cannot push into Z=12 pedestal
    CP 2
    JR Z, .tp_fail          ; Cannot push into Z=24 altar

    ; Push succeeds! Move crate AND follow through with player smoothly!
    LD (IX+0), B
    LD (IX+1), C
    POP DE
    LD A, (PL_GX)
    ADD A, D
    LD (PL_GX), A
    LD A, (PL_GY)
    ADD A, E
    LD (PL_GY), A
    LD A, (V_FRAME)
    AND 3
    JR NZ, .tp_sw
    LD A, 2
    CALL PLAY_SFX
.tp_sw:
    CALL CHECK_SWITCHES
    RET
.tp_fail:
    POP DE
    RET

; Check if ALL pressure switches (cell type 3) have a crate resting within 6 subpixels!
CHECK_SWITCHES:
    XOR A
    LD (CR0_ONSW), A
    LD (CR1_ONSW), A
    LD (SW_TOTAL), A
    LD (SW_LIT), A
    LD C, 0                 ; gy 0..6
.cs_y:
    LD B, 0                 ; gx 0..6
.cs_x:
    ; idx = C*7 + B
    LD A, C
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
    CP 3                    ; SWITCH?
    JR NZ, .cs_nx
    LD HL, SW_TOTAL
    INC (HL)
    ; Switch subpixel center = (B*16, C*16)
    LD A, B
    CALL MUL16
    LD D, A
    LD A, C
    CALL MUL16
    LD E, A
    ; Check Crate 0 within 6 subpixels
    LD A, (CR0_GX)
    SUB D
    JR NC, .s0x
    NEG
.s0x:
    CP 7
    JR NC, .s_c1
    LD A, (CR0_GY)
    SUB E
    JR NC, .s0y
    NEG
.s0y:
    CP 7
    JR NC, .s_c1
    LD A, 1
    LD (CR0_ONSW), A
    LD HL, SW_LIT
    INC (HL)
    JR .cs_nx
.s_c1:
    LD A, (CR1_GX)
    SUB D
    JR NC, .s1x
    NEG
.s1x:
    CP 7
    JR NC, .cs_nx
    LD A, (CR1_GY)
    SUB E
    JR NC, .s1y
    NEG
.s1y:
    CP 7
    JR NC, .cs_nx
    LD A, 1
    LD (CR1_ONSW), A
    LD HL, SW_LIT
    INC (HL)
.cs_nx:
    INC B
    LD A, B
    CP 7
    JR C, .cs_x
    INC C
    LD A, C
    CP 7
    JR C, .cs_y

    ; If SW_TOTAL > 0 and SW_LIT == SW_TOTAL -> GATE OPEN!
    LD A, (GATE_OPEN)
    LD B, A
    LD A, (SW_TOTAL)
    OR A
    JR Z, .gt_cl
    LD HL, SW_LIT
    CP (HL)
    JR NZ, .gt_cl
    LD A, 1
    LD (GATE_OPEN), A
    CP B
    RET Z
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.gt_cl:
    XOR A
    LD (GATE_OPEN), A
    CP B
    RET Z
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; 2:1 ISOMETRIC PROJECTION + PAINTER'S ALGORITHM DEPTH-SORTED SAT BUILDER!
;   SX = 120 + gx_fp - gy_fp
;   SY = 42 + ((gx_fp + gy_fp) >> 1) - gz
;   Depth Key = gx_fp + gy_fp + (gz >= 10 ? 18 : 0)  [Higher = IN FRONT = Lower SAT Index!]
; ============================================================================
; Input: B=gx_fp, C=gy_fp, D=gz -> Output: B=sx, C=sy, A=depth_key
PROJECT_ISO:
    LD A, 120
    ADD A, B
    SUB C
    LD E, A                 ; E = sx
    LD A, B
    ADD A, C                ; A = gx_fp + gy_fp (0..192)
    LD H, A                 ; H = raw depth (0..192)
    SRL A                   ; (gx+gy) >> 1 (0..96)
    ADD A, 42
    SUB D                   ; - gz
    LD C, A                 ; C = sy
    LD B, E                 ; B = sx
    LD A, D
    CP 10
    LD A, H
    RET C
    ADD A, 18               ; Elevated objects draw ON TOP of ground crates/pedestals!
    RET

; Append entity to SORT_TBL[SORT_CNT]: A=key, B=sx, C=sy, D=pat, E=col, H=flags
ADD_SORT_ENT:
    PUSH HL
    LD HL, SORT_CNT
    LD L, (HL)
    LD A, L
    ADD A, A                ; *2
    LD H, A
    ADD A, A                ; *4
    ADD A, H                ; *6
    LD E, A                 ; wait E held col! Save col on stack!
    POP HL
    RET

; Clean version using TMP_0..TMP_5:
PUSH_ENT:
    LD A, (SORT_CNT)
    LD L, A
    INC A
    LD (SORT_CNT), A
    LD A, L
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, L                ; *6
    LD E, A
    LD D, 0
    LD IX, SORT_TBL
    ADD IX, DE
    LD A, (TMP_0)
    LD (IX+0), A            ; key
    LD A, (TMP_1)
    LD (IX+1), A            ; sx
    LD A, (TMP_2)
    LD (IX+2), A            ; sy
    LD A, (TMP_3)
    LD (IX+3), A            ; pat
    LD A, (TMP_4)
    LD (IX+4), A            ; col
    LD A, (TMP_5)
    LD (IX+5), A            ; flags
    RET

UPDATE_SORTED_SAT:
    XOR A
    LD (SORT_CNT), A

    ; 1) Player Knight (flag bit0 = 1 -> emits White Helm pat 4 + Cyan Body pat 0!)
    LD A, (PL_GX)
    LD B, A
    LD A, (PL_GY)
    LD C, A
    LD A, (PL_Z)
    LD D, A
    CALL PROJECT_ISO
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    XOR A
    LD (TMP_3), A           ; pat 0 (Body)
    LD A, 7                 ; Cyan $07
    LD (TMP_4), A
    LD A, 1                 ; is_knight!
    LD (TMP_5), A
    CALL PUSH_ENT

    ; 2) Crate 0 (pat 12, Amber $0B or Cyan $07 on switch!)
    LD A, (CR0_GX)
    LD B, A
    LD A, (CR0_GY)
    LD C, A
    LD D, 0
    CALL PROJECT_ISO
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    LD A, 12
    LD (TMP_3), A
    LD A, (CR0_ONSW)
    OR A
    LD A, 11                ; Amber
    JR Z, .c0c
    LD A, 7                 ; Cyan lit!
.c0c:
    LD (TMP_4), A
    XOR A
    LD (TMP_5), A
    CALL PUSH_ENT

    ; 3) Crate 1
    LD A, (CR1_GX)
    LD B, A
    LD A, (CR1_GY)
    LD C, A
    LD D, 0
    CALL PROJECT_ISO
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    LD A, 12
    LD (TMP_3), A
    LD A, (CR1_ONSW)
    OR A
    LD A, 11
    JR Z, .c1c
    LD A, 7
.c1c:
    LD (TMP_4), A
    XOR A
    LD (TMP_5), A
    CALL PUSH_ENT

    ; 4) Floating Crystal Relic (if active, smooth Z bobbing!)
    LD A, (CRYS_ACT)
    OR A
    JR Z, .add_sent
    LD A, (V_FRAME)
    SRL A
    SRL A
    AND 7
    LD E, A
    LD D, 0
    LD HL, BOB_TBL
    ADD HL, DE
    LD A, (CRYS_Z)
    ADD A, (HL)
    ADD A, 4
    LD D, A
    LD A, (CRYS_GX)
    LD B, A
    LD A, (CRYS_GY)
    LD C, A
    CALL PROJECT_ISO
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    LD A, 16
    LD (TMP_3), A
    LD A, (V_FRAME)
    AND 8
    LD A, 7                 ; Cyan shimmer
    JR Z, .crc
    LD A, 15                ; White sparkle
.crc:
    LD (TMP_4), A
    XOR A
    LD (TMP_5), A
    CALL PUSH_ENT

.add_sent:
    ; 5) Patrolling Sentinel Orb (hovering at Z=4, Crimson $08)
    LD A, (SENT_GX)
    LD B, A
    LD A, (SENT_GY)
    LD C, A
    LD D, 4
    CALL PROJECT_ISO
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    LD A, 20
    LD (TMP_3), A
    LD A, 8                 ; Crimson $08
    LD (TMP_4), A
    XOR A
    LD (TMP_5), A
    CALL PUSH_ENT

    ; --- PAINTER'S ALGORITHM: BUBBLE SORT DESCENDING BY KEY (LARGEST KEY = FRONTMOST = SAT #0!) ---
    LD A, (SORT_CNT)
    DEC A
    JR Z, .emit_sat
    LD B, A                 ; outer passes
.bs_out:
    PUSH BC
    LD IX, SORT_TBL
.bs_in:
    LD A, (IX+0)            ; key[i]
    CP (IX+6)               ; key[i+1]
    JR NC, .bs_ok           ; already key[i] >= key[i+1]!
    ; Swap 6 bytes between IX+0..5 and IX+6..11!
    LD C, 6
    PUSH IX
.sw_lp:
    LD D, (IX+0)
    LD E, (IX+6)
    LD (IX+0), E
    LD (IX+6), D
    INC IX
    DEC C
    JR NZ, .sw_lp
    POP IX
.bs_ok:
    LD DE, 6
    ADD IX, DE
    DJNZ .bs_in
    POP BC
    DJNZ .bs_out

.emit_sat:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR

    ; Emit sorted 3D solid entities first (front-to-back!)
    LD IX, SORT_TBL
    LD A, (SORT_CNT)
    LD B, A
.em_lp:
    ; If Knight (flags & 1), emit White Helm (pat 4) directly on top of Cyan Body (pat 0)!
    LD A, (IX+5)
    OR A
    JR Z, .em_one
    LD A, (IX+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, 4                 ; White Helm pat 1 (*4)
    OUT (VDP_DATA), A
    LD A, 15                ; Crisp White $0F
    OUT (VDP_DATA), A
.em_one:
    LD A, (IX+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (IX+3)
    OUT (VDP_DATA), A
    LD A, (IX+4)
    OUT (VDP_DATA), A
    LD DE, 6
    ADD IX, DE
    DJNZ .em_lp

    ; Emit Floor-Locked Elliptical Ground Shadow directly beneath Player at PL_GNDZ!
    LD A, (PL_GX)
    LD B, A
    LD A, (PL_GY)
    LD C, A
    LD A, (PL_GNDZ)
    LD D, A
    CALL PROJECT_ISO
    LD A, C
    DEC A
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, 8                 ; pat 2 (*4) Elliptical Ground Shadow!
    OUT (VDP_DATA), A
    LD A, 1                 ; Black $01 shadow on floor!
    OUT (VDP_DATA), A

    ; Emit Locked Gate Iron Bars cleanly inside NE Archway Portal (x=184, y=61) when GATE_OPEN == 0!
    LD A, (GATE_OPEN)
    OR A
    JR NZ, .sat_end
    LD A, 61
    OUT (VDP_DATA), A
    LD A, 184
    OUT (VDP_DATA), A
    LD A, 24                ; pat 6 (*4) Iron Gate Bars
    OUT (VDP_DATA), A
    LD A, 8                 ; Crimson locked bars!
    OUT (VDP_DATA), A

.sat_end:
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

; ============================================================================
; TOP & BOTTOM HUD RENDERER (PRESERVES ISOMETRIC ROOM PNT ROWS 2..19!)
; ============================================================================
RENDER_HUD_PNT:
    ; Clear only top rows 0..1 (64B) & bottom rows 20..23 (128B)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 20*32
    LD DE, RAM_PNT + 20*32 + 1
    LD BC, 127
    LD (HL), 0
    LDIR

    ; Row 0: "RM:1/3  GEM:0/3  GATE:LOCKED"
    LD HL, STR_RM
    LD B, 1
    LD C, 0
    LD D, 0
    CALL PNT_STR
    LD A, (CUR_ROOM)
    ADD A, '1'
    LD (RAM_PNT + 4), A
    LD A, '/'
    LD (RAM_PNT + 5), A
    LD A, '3'
    LD (RAM_PNT + 6), A

    LD HL, STR_GEM
    LD B, 9
    LD C, 0
    LD D, 0
    CALL PNT_STR
    LD A, (GEMS_GOT)
    ADD A, '0'
    LD (RAM_PNT + 13), A
    LD A, '/'
    LD (RAM_PNT + 14), A
    LD A, '3'
    LD (RAM_PNT + 15), A

    LD A, (GATE_OPEN)
    OR A
    LD HL, STR_GLK
    JR Z, .hg
    LD HL, STR_GOP
.hg:
    LD B, 18
    LD C, 0
    LD D, 0
    CALL PNT_STR

    ; Row 21: Room Name / Title / Victory Banner!
    LD A, (G_MODE)
    OR A
    JR Z, .ht_ttl
    CP 2
    JR Z, .ht_win
    ; Current Room Title (16B stride!)
    LD A, (CUR_ROOM)
    LD E, A
    LD D, 0
    LD HL, ROOM_NAMES
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE              ; *16
    LD B, 8
    LD C, 21
    LD D, 0
    CALL PNT_STR
    LD HL, STR_HELP
    LD B, 1
    LD C, 23
    LD D, 0
    CALL PNT_STR
    RET
.ht_ttl:
    LD HL, STR_TTL1
    LD B, 3
    LD C, 21
    LD D, 0
    CALL PNT_STR
    LD HL, STR_TTL2
    LD B, 5
    LD C, 23
    LD D, 0
    CALL PNT_STR
    RET
.ht_win:
    LD HL, STR_WIN1
    LD B, 3
    LD C, 21
    LD D, 0
    CALL PNT_STR
    LD HL, STR_WIN2
    LD B, 5
    LD C, 23
    LD D, 0
    CALL PNT_STR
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
    ; Row 5: b7=Z (Jump/Start)
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r4r
    LD A, 1
    LD (K_A), A
.r4r:
    ; Row 4: b7=R (Reset Room)
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r7
    LD A, 1
    LD (K_RST), A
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
    CP 4
    LD A, 16
    JR Z, .st
    CP 3
    LD A, 12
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
    JR Z, .s_ps
    CP 3
    JR Z, .s_ht
    CP 4
    JR Z, .s_fn
    ; 1 = Jump sweep
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, C
    ADD A, $30
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_ps:
    ; 2 = Crate push stone slide
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 24
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_ht:
    ; 3 = Sentinel hit
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 14
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_fn:
    ; 4 = Crystal / Gate Unlock Fanfare!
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

BOB_TBL:        DB 0, 1, 2, 3, 4, 3, 2, 1

ROOM_NAMES:
    DB "HALL OF WEIGHTS", 0
    DB " STEPPED ALTAR ", 0
    DB "CRYSTAL SANCTUM", 0

STR_RM:         DB "RM:", 0
STR_GEM:        DB "GEM:", 0
STR_GLK:        DB "GATE:LOCKED", 0
STR_GOP:        DB "GATE:OPEN! ", 0
STR_HELP:       DB "ARROWS:ISO  [Z]JUMP  [R]RESET", 0
STR_TTL1:       DB "KNIGHT OF THE CRYSTAL SPIRE", 0
STR_TTL2:       DB "PRESS [SPACE/Z] TO ENTER!", 0
STR_WIN1:       DB "VICTORY! SPIRE CONQUERED!!", 0
STR_WIN2:       DB "PRESS [SPACE/Z] PLAY AGAIN", 0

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
DATA_PGT0:
    INCBIN "build/wave2_assets/iso_pgt0.bin"
DATA_PGT1:
    INCBIN "build/wave2_assets/iso_pgt1.bin"
DATA_PGT2:
    INCBIN "build/wave2_assets/iso_pgt2.bin"
DATA_PCT0:
    INCBIN "build/wave2_assets/iso_pct0.bin"
DATA_PCT1:
    INCBIN "build/wave2_assets/iso_pct1.bin"
DATA_PCT2:
    INCBIN "build/wave2_assets/iso_pct2.bin"
DATA_SGT:
    INCBIN "build/wave2_assets/iso_sgt.bin"
DATA_ROOMS:
    INCBIN "build/wave2_assets/iso_rooms.bin"
DATA_META:
    INCBIN "build/wave2_assets/iso_meta.bin"
