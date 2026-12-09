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
SCR_PGT     EQU $C000       ; 4096B ($C000..$CFFF): 256x128 Bridge Window PGT
SCR_PCT     EQU $D000       ; 4096B ($D000..$DFFF): 256x128 Bridge Window PCT
RAM_PNT     EQU $E000       ; 768B  ($E000..$E2FF)
RAM_SAT     EQU $E300       ; 32B

V_FRAME     EQU $E400
SH_MODE     EQU $E402       ; 0=SAILING, 1=BERTHED!, 2=GROUNDED/HARD DOCK!
SH_Z        EQU $E404       ; 2B unsigned (0 -> 1180 berth!)
SH_X        EQU $E406       ; 2B signed (0 = channel center)
SH_HDG      EQU $E408       ; 1B unsigned (0 = North toward berth, signed -128..+127)
SH_RUD      EQU $E409       ; 1B signed (-16=PORT .. +16=STBD)
ENG_ORD     EQU $E40A       ; 0=FULL AST, 1=HALF AST, 2=STOP, 3=SLOW, 4=HALF, 5=FULL AHD
SH_SPD      EQU $E40B       ; 1B signed (knots x 10: -40..+100 -> -4.0..+10.0 KT!)
BUOYS_CLR   EQU $E40C       ; 0..5 gates passed cleanly
NEXT_GATE   EQU $E40D       ; 0..5
WAVE_PH     EQU $E40E       ; animated ocean wave phase
HORN_TMR    EQU $E40F       ; foghorn blast timer

SFX_TMR     EQU $E414
SFX_TYPE    EQU $E415

K_L         EQU $E420
K_R         EQU $E421
K_U         EQU $E422       ; Up / Z (Telegraph Ahead +1)
K_D         EQU $E423       ; Down / X (Telegraph Astern -1)
K_H         EQU $E424       ; H / SPACE (Foghorn!)
K_RST       EQU $E425       ; R (Restart Harbor Channel)
OLD_U       EQU $E428
OLD_D       EQU $E429
OLD_H       EQU $E42A
OLD_RST     EQU $E42B

TMP_0       EQU $E430
TMP_1       EQU $E431
TMP_2       EQU $E432
TMP_3       EQU $E433
TMP_4       EQU $E434
TMP_5       EQU $E435
OBJ_X       EQU $E436
OBJ_Y       EQU $E437
OBJ_SZ      EQU $E438
OBJ_COL     EQU $E439
T4_TID      EQU $E440
T4_COL      EQU $E441
T4_ROW      EQU $E442
T4_ATTR     EQU $E443
T4_BUF      EQU $E448       ; 8B
LINE_STR    EQU $E460       ; 64B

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

    CALL PSG_INIT
    EI

    CALL INIT_VOYAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL RENDER_BRIDGE
    CALL UPLOAD_VIEWPORT
    CALL RENDER_CONSOLE
    CALL BLIT_PNT_FULL
    CALL UPDATE_SAT
    CALL BLIT_SAT
    EI

    CALL READ_INPUTS
    CALL SHIP_PHYSICS
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_VOYAGE:
    XOR A
    LD (SH_MODE), A
    LD (SH_HDG), A
    LD (SH_RUD), A
    LD (BUOYS_CLR), A
    LD (NEXT_GATE), A
    LD (WAVE_PH), A
    LD (HORN_TMR), A
    LD HL, 40               ; Start at outer harbor entrance
    LD (SH_Z), HL
    LD HL, 0
    LD (SH_X), HL
    LD A, 4                 ; Start at HALF AHEAD (+6.0 KT target)
    LD (ENG_ORD), A
    LD A, 48                ; Initial headway +4.8 KT
    LD (SH_SPD), A
    RET

; ============================================================================
; HEAVY MARITIME INERTIA PHYSICS, BUOY GATES & HARBOR BERTHING
; ============================================================================
SHIP_PHYSICS:
    ; [R] Reset voyage
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .sp_h
    CALL INIT_VOYAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.sp_h:
    ; [H] / SPACE: Deep Ship Foghorn Blast!
    LD A, (K_H)
    LD HL, OLD_H
    CALL EDGE_KEY
    OR A
    JR Z, .sp_md
    LD A, 28
    LD (HORN_TMR), A
.sp_md:
    LD A, (SH_MODE)
    OR A
    RET NZ

    ; Engine Order Telegraph: [U/Z] step ahead, [D/X] step astern!
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .tg_d
    LD A, (ENG_ORD)
    CP 5
    JR NC, .rud_c
    INC A
    LD (ENG_ORD), A
    LD A, 1                 ; Engine telegraph brass ring!
    CALL PLAY_SFX
    JR .rud_c
.tg_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .rud_c
    LD A, (ENG_ORD)
    OR A
    JR Z, .rud_c
    DEC A
    LD (ENG_ORD), A
    LD A, 1
    CALL PLAY_SFX

.rud_c:
    ; Rudder Helm (Left = Port -, Right = Starboard +; holds position like real ship helm!)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .inertia
    LD A, (K_L)
    OR A
    JR Z, .rud_r
    LD A, (SH_RUD)
    CP -16 & $FF
    JP M, .inertia
    DEC A
    LD (SH_RUD), A
    JR .inertia
.rud_r:
    LD A, (K_R)
    OR A
    JR Z, .inertia
    LD A, (SH_RUD)
    CP 16
    JP P, .inertia
    INC A
    LD (SH_RUD), A

.inertia:
    ; Heavy Vessel Momentum: SH_SPD creeps toward ENG_TARGET[ENG_ORD] by +-1 every 5 frames!
    LD A, (V_FRAME)
    AND 3
    JR NZ, .yaw_u
    LD A, (ENG_ORD)
    LD E, A
    LD D, 0
    LD HL, ENG_TARGETS
    ADD HL, DE
    LD B, (HL)              ; signed target speed (-40..+100)
    LD A, (SH_SPD)
    CP B
    JR Z, .yaw_u
    ; Signed compare A vs B: A - B
    SUB B
    JP M, .sp_inc
    LD A, (SH_SPD)
    DEC A
    LD (SH_SPD), A
    JR .yaw_u
.sp_inc:
    LD A, (SH_SPD)
    INC A
    LD (SH_SPD), A

.yaw_u:
    ; Hydrodynamic Turning: Heading changes every 6 frames proportional to Rudder (if moving!)
    LD A, (V_FRAME)
    AND 7
    JR NZ, .move_sh
    LD A, (SH_SPD)
    OR A
    JR Z, .move_sh          ; No steerageway at 0.0 KT!
    LD A, (SH_RUD)
    SRA A
    SRA A                   ; -4..+4
    LD B, A
    LD A, (SH_HDG)
    ADD A, B
    LD (SH_HDG), A

.move_sh:
    ; Forward progress every 2 frames: SH_Z += SH_SPD >> 4
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, (SH_SPD)
    SRA A
    SRA A
    SRA A
    SRA A                   ; -3..+6 units/tick
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .dz_p
    LD D, $FF
.dz_p:
    LD HL, WAVE_PH
    ADD A, (HL)
    LD (HL), A

    LD HL, (SH_Z)
    ADD HL, DE
    BIT 7, H
    JR Z, .z_ok
    LD HL, 0
.z_ok:
    LD (SH_Z), HL

    ; Lateral movement from Heading + subtle East cross-current (+1 every 32 frames)!
    LD A, (SH_HDG)
    SRA A
    SRA A
    SRA A
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .dx_p
    LD D, $FF
.dx_p:
    LD A, (V_FRAME)
    AND 31
    JR NZ, .no_cur
    INC DE                  ; Subtle East harbor current!
.no_cur:
    LD HL, (SH_X)
    ADD HL, DE
    LD (SH_X), HL

    ; Check Channel Buoy Gate passage (NEXT_GATE < 5)!
    LD A, (NEXT_GATE)
    CP 5
    JR NC, .chk_berth
    ; GATE_TBL[NEXT_GATE] (stride 3: DW z, DB cx)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, GATE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)              ; DE = gate Z
    INC HL
    LD B, (HL)              ; B = gate signed center X
    LD HL, (SH_Z)
    OR A
    SBC HL, DE
    JR C, .chk_berth        ; Not yet reached gate
    ; Passed gate Z! Advance NEXT_GATE & check if inside Red/Green channel (|SH_X - cx| <= 44)!
    LD HL, NEXT_GATE
    INC (HL)
    LD A, (SH_X)
    SUB B
    BIT 7, A
    JR Z, .ga_p
    NEG
.ga_p:
    CP 46
    JR NC, .chk_berth
    LD HL, BUOYS_CLR
    INC (HL)
    LD A, 2                 ; Nautical buoy bell chime!
    CALL PLAY_SFX

.chk_berth:
    ; Reached Harbor Berth Pier at SH_Z >= 1140?
    LD HL, (SH_Z)
    LD DE, 1140
    OR A
    SBC HL, DE
    RET C
    ; Evaluate Safe Docking: |SH_X| <= 48 AND SH_SPD <= 35 (<= 3.5 KT)!
    LD HL, (SH_X)
    BIT 7, H
    JR Z, .bx_p
    LD A, H
    CPL
    LD H, A
    LD A, L
    CPL
    LD L, A
    INC HL
.bx_p:
    LD DE, 48
    OR A
    SBC HL, DE
    JR NC, .hard_dock
    LD A, (SH_SPD)
    CP 36                   ; <= 3.5 KT?
    JR NC, .hard_dock
    ; PERFECT HARBOR BERTHING!!
    LD A, 1
    LD (SH_MODE), A
    XOR A
    LD (SH_SPD), A
    LD A, 2
    LD (ENG_ORD), A         ; ALL STOP!
    LD A, 4                 ; Victory bell fanfare!
    CALL PLAY_SFX
    RET
.hard_dock:
    LD A, 2
    LD (SH_MODE), A
    XOR A
    LD (SH_SPD), A
    LD A, 3                 ; Hull impact boom!
    CALL PLAY_SFX
    RET

; ============================================================================
; 3D MARITIME BRIDGE WINDOW RENDERER (SKY + COAST + WAVES + BUOYS + PIER + BOW!)
; ============================================================================
RENDER_BRIDGE:
    ; Clear SCR_PGT (4096B) = 0
    LD HL, SCR_PGT
    LD DE, SCR_PGT + 1
    LD BC, 4095
    LD (HL), 0
    LDIR

    ; 1) Fill 32 Columns of Sky (y=0..49) + Coastal Headlands + Animated Ocean Waves (y=50..103) + Ship Bow (y=104..127)!
    XOR A
    LD (TMP_0), A           ; bx = 0..31
.sc_col:
    ; Coastal hill height at (bx + (SH_HDG>>2)) & 63
    LD A, (SH_HDG)
    SRL A
    SRL A
    LD HL, TMP_0
    ADD A, (HL)
    AND 63
    LD E, A
    LD D, 0
    LD HL, DATA_COAST
    ADD HL, DE
    LD B, (HL)              ; 2..11px headland
    LD A, 50
    SUB B
    LD (TMP_1), A           ; coast_top (39..48)

    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_2), A           ; bx * 8

    XOR A
    LD (TMP_3), A           ; tile row tr = 0..15
.sc_tr:
    LD A, (TMP_3)
    ADD A, $D0
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD A, (TMP_3)
    CP 4
    JR NC, .tr_chk4
    ; Rows 0..3 (y=0..31): Crisp Light-Blue Maritime Sky ($55)!
    LD A, $55
    LD B, 8
.f_s1: LD (HL), A
       INC HL
       DJNZ .f_s1
    JP .tr_nx

.tr_chk4:
    CP 6
    JR NC, .tr_sea
    ; Rows 4..5 (y=32..47): Sky -> Sea Mist ($77) -> Coastal Headland ($22)!
    LD A, (TMP_3)
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A                 ; y
    LD B, 8
.f_co:
    LD A, C
    LD DE, TMP_1
    EX DE, HL
    CP (HL)                 ; y < coast_top?
    EX DE, HL
    JR NC, .co_gr
    LD A, C
    CP 38
    LD A, $55
    JR C, .co_w
    LD A, $77               ; Sea-mist horizon glow
    JR .co_w
.co_gr:
    LD A, $22               ; Dark-Green Coastal Headland
.co_w:
    LD (HL), A
    INC HL
    INC C
    DJNZ .f_co
    JP .tr_nx

.tr_sea:
    CP 13
    JR NC, .tr_bow
    ; Rows 6..12 (y=48..103): Shimmering Deep Cobalt Sea ($44) + Animated Cyan Wave Crests ($74)!
    LD A, (TMP_3)
    LD B, A
    LD A, (WAVE_PH)
    SRL A
    SRL A
    SRL A
    ADD A, B
    AND 3
    JR Z, .sea_wv
    LD A, $44
    LD B, 8
.f_s2: LD (HL), A
       INC HL
       DJNZ .f_s2
    JP .tr_nx
.sea_wv:
    ; Write Cyan-on-Cobalt ($74) wave crest on scanlines 3..4!
    LD (HL), $44
    INC HL
    LD (HL), $44
    INC HL
    LD (HL), $44
    INC HL
    LD (HL), $74
    INC HL
    LD (HL), $74
    INC HL
    LD (HL), $44
    INC HL
    LD (HL), $44
    INC HL
    LD (HL), $44
    ; Write wavy shimmer bits into SCR_PGT!
    LD A, (TMP_3)
    ADD A, $C0
    LD H, A
    LD A, (TMP_2)
    ADD A, 3
    LD L, A
    LD A, (TMP_0)
    LD B, A
    LD A, (V_FRAME)
    SRL A
    SRL A
    ADD A, B
    AND 1
    LD A, $3C
    JR Z, .wv_p
    LD A, $C3
.wv_p:
    LD (HL), A
    INC HL
    LD (HL), $18
    JR .tr_nx

.tr_bow:
    ; Rows 13..15 (y=104..127): Vessel Steel Bow Deck ($E1) framing bottom of bridge window!
    ; Trapezoid deck narrows slightly toward prow at y=104 (cols 6..25 at row 13, cols 3..28 at row 14, cols 0..31 at row 15)!
    LD A, 15
    LD HL, TMP_3
    SUB (HL)                ; 2, 1, 0
    LD B, A
    ADD A, A
    ADD A, B                ; margin = 6, 3, 0!
    LD C, A
    LD A, (TMP_0)
    CP C
    JR C, .bow_sea
    LD A, 31
    SUB C
    LD HL, TMP_0
    CP (HL)
    JR C, .bow_sea
    ; Inside Ship Steel Foredeck!
    LD A, (TMP_3)
    ADD A, $D0
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD A, $F1               ; White prow trim on Black/Slate steel deck!
    LD B, 8
.f_bw: LD (HL), A
       INC HL
       DJNZ .f_bw
    ; Crisp white guardrail on top scanline of bow row 13!
    LD A, (TMP_3)
    CP 13
    JR NZ, .tr_nx
    LD A, $CD               ; $C0 + 13
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD (HL), $FF            ; White bow railing!
    INC HL
    LD (HL), $81            ; Railing stanchions!
    JR .tr_nx

.bow_sea:
    LD A, (TMP_3)
    ADD A, $D0
    LD H, A
    LD A, (TMP_2)
    LD L, A
    LD A, $44               ; Deep sea flanking the ship's bow!
    LD B, 8
.f_bs: LD (HL), A
       INC HL
       DJNZ .f_bs

.tr_nx:
    LD HL, TMP_3
    INC (HL)
    LD A, (HL)
    CP 16
    JP C, .sc_tr

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 32
    JP C, .sc_col

    ; 2) Draw Harbor Pier, Red/White Striped Lighthouse & Berth Gate (at z = 1200, x = 0)!
    CALL DRAW_PIER_AND_LIGHTHOUSE

    ; 3) Draw all 5 Pairs of 3D Perspective Port (Crimson) & Starboard (Emerald) Channel Buoys!
    CALL DRAW_CHANNEL_BUOYS
    RET

; ============================================================================
; 3D PERSPECTIVE HARBOR PIER & LIGHTHOUSE (z = 1200, x = 0)
; ============================================================================
DRAW_PIER_AND_LIGHTHOUSE:
    LD HL, 1200
    LD DE, (SH_Z)
    OR A
    SBC HL, DE
    RET C                   ; Passed pier
    ; dz_sc = clamp(dz >> 2, 12, 240)
    SRL H
    RR L
    SRL H
    RR L
    LD A, H
    OR A
    LD A, L
    JR Z, .dz1
    LD A, 240
.dz1:
    CP 12
    JR NC, .dz2
    LD A, 12
.dz2:
    LD E, A
    LD D, 0
    LD HL, DATA_INVZ
    ADD HL, DE
    LD A, (HL)              ; inv_z (10..200)
    LD (TMP_5), A

    ; Project Berth Center X: sx = 128 - (SH_X * inv_z >> 6) - (SH_HDG * 3)
    LD A, (SH_X)
    LD B, A
    LD A, (TMP_5)
    CALL MUL_S8_U8_SHR6
    LD C, A
    LD A, (SH_HDG)
    LD B, A
    ADD A, A
    ADD A, B                ; hdg*3
    ADD A, C
    LD B, A
    LD A, 128
    SUB B                   ; sx (check visible 20..235)
    CP 20
    RET C
    CP 236
    RET NC
    LD (OBJ_X), A

    ; Pier baseline Y = 50 + (inv_z >> 2) (clamped 52..100)
    LD A, (TMP_5)
    SRL A
    SRL A
    ADD A, 50
    CP 101
    JR C, .py1
    LD A, 100
.py1:
    LD (OBJ_Y), A

    ; Draw Wide Steel Pier Deck + Glowing Cyan Berth Gate + Red/White Lighthouse Tower!
    LD A, (TMP_5)
    SRL A
    SRL A
    SRL A
    ADD A, 4                ; half-width 5..28px
    LD (OBJ_SZ), A

    ; Pier horizontal seawall (Gray $E4)
    LD A, (OBJ_X)
    LD HL, OBJ_SZ
    SUB (HL)
    JR NC, .px1
    LD A, 4
.px1:
    LD B, A
    LD A, (OBJ_SZ)
    ADD A, A                ; width = 2*sz
    LD C, A
    LD A, (OBJ_Y)
    SUB 3
    LD D, A                 ; y0
    LD E, 5                 ; height 5px
    LD A, $E1               ; Gray concrete pier!
    CALL FILL_RECT_ATTR

    ; Glowing Cyan Berth Entry Marker (center of pier!)
    LD A, (OBJ_X)
    SUB 4
    LD B, A
    LD C, 8
    LD A, (OBJ_Y)
    SUB 6
    LD D, A
    LD E, 5
    LD A, $71               ; Bright Cyan Berth Dock Gate!
    CALL FILL_RECT_ATTR

    ; Iconic Red & White Striped Harbor Lighthouse on right edge of pier!
    LD A, (OBJ_X)
    LD HL, OBJ_SZ
    ADD A, (HL)
    CP 244
    RET NC
    LD B, A
    LD C, 6
    LD A, (OBJ_Y)
    SUB 22
    LD D, A
    LD E, 20
    LD A, $F9               ; White & Crimson Striped Lighthouse!
    CALL FILL_RECT_LH
    RET

; ============================================================================
; 3D PERSPECTIVE RED (PORT) & GREEN (STARBOARD) CHANNEL BUOYS!
; ============================================================================
DRAW_CHANNEL_BUOYS:
    LD A, 4                 ; Draw far-to-near (gate 4 down to 0) for proper painter's order!
    LD (TMP_0), A
.bg_lp:
    LD A, (TMP_0)
    LD B, A
    ADD A, A
    ADD A, B                ; *3
    LD E, A
    LD D, 0
    LD HL, GATE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)              ; DE = gate_z
    INC HL
    LD A, (HL)
    LD (TMP_4), A           ; gate center_x (signed)

    ; dz = gate_z - SH_Z (draw only if 16 <= dz <= 700!)
    EX DE, HL
    LD DE, (SH_Z)
    OR A
    SBC HL, DE
    JP C, .bg_nx
    LD A, H
    CP 3
    JP NC, .bg_nx
    ; dz_sc = clamp(dz >> 2, 10, 220)
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 10
    JP C, .bg_nx
    LD E, A
    LD D, 0
    LD HL, DATA_INVZ
    ADD HL, DE
    LD A, (HL)              ; inv_z (10..240)
    LD (TMP_5), A

    ; Screen Y = 50 + (inv_z >> 2) (clamped 51..101)
    SRL A
    SRL A
    ADD A, 50
    CP 102
    JP NC, .bg_nx
    LD (OBJ_Y), A

    ; Buoy size = max(3, inv_z >> 4) (3..15px!)
    LD A, (TMP_5)
    SRL A
    SRL A
    SRL A
    SRL A
    ADD A, 2
    LD (OBJ_SZ), A

    ; Draw LEFT (PORT = CRIMSON $94) Buoy at world x = center_x - 38!
    LD A, (TMP_4)
    SUB 38
    LD HL, SH_X
    SUB (HL)                ; rel_x = buoy_x - SH_X
    LD B, A
    LD A, (TMP_5)
    CALL MUL_S8_U8_SHR6
    LD C, A
    LD A, (SH_HDG)
    LD B, A
    ADD A, A
    ADD A, B
    LD B, A
    LD A, 128
    ADD A, C
    SUB B                   ; sx_port
    CP 8
    JR C, .do_stbd
    CP 244
    JR NC, .do_stbd
    LD B, A
    LD A, (OBJ_SZ)
    LD C, A
    LD E, A
    LD A, (OBJ_Y)
    SUB E
    LD D, A
    LD A, $94               ; Port Red Buoy on Sea!
    CALL FILL_RECT_ATTR

.do_stbd:
    ; Draw RIGHT (STARBOARD = EMERALD $34) Buoy at world x = center_x + 38!
    LD A, (TMP_4)
    ADD A, 38
    LD HL, SH_X
    SUB (HL)
    LD B, A
    LD A, (TMP_5)
    CALL MUL_S8_U8_SHR6
    LD C, A
    LD A, (SH_HDG)
    LD B, A
    ADD A, A
    ADD A, B
    LD B, A
    LD A, 128
    ADD A, C
    SUB B                   ; sx_stbd
    CP 8
    JR C, .bg_nx
    CP 244
    JR NC, .bg_nx
    LD B, A
    LD A, (OBJ_SZ)
    LD C, A
    LD E, A
    LD A, (OBJ_Y)
    SUB E
    LD D, A
    LD A, $34               ; Starboard Green Buoy on Sea!
    CALL FILL_RECT_ATTR

.bg_nx:
    LD HL, TMP_0
    LD A, (HL)
    OR A
    RET Z
    DEC (HL)
    JP .bg_lp

; Fast Byte-Aligned Filled Box into SCR_PGT/SCR_PCT: B=x, C=w, D=y, E=h, A=pct_attr ($FG_BG)
FILL_RECT_ATTR:
    LD (OBJ_COL), A
    LD A, B
    SRL A
    SRL A
    SRL A
    LD (TMP_1), A           ; bx0
    LD A, C
    SRL A
    SRL A
    SRL A
    INC A                   ; w_bytes (1..8)
    LD (TMP_2), A
    LD A, D
    LD (TMP_3), A           ; cur_y
.fr_y:
    LD A, (TMP_3)
    CP 104                  ; clip cleanly above ship's steel bow!
    RET NC
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (TMP_1)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (TMP_3)
    AND 7
    OR B
    LD L, A                 ; HL = SCR_PGT
    LD A, (TMP_2)
    LD B, A
.fr_x:
    LD (HL), $7E            ; Solid centered buoy/pier column!
    LD A, H
    ADD A, $10
    LD H, A
    LD A, (OBJ_COL)
    LD (HL), A
    LD A, H
    SUB $10
    LD H, A
    LD A, L
    ADD A, 8
    LD L, A
    DJNZ .fr_x
    LD HL, TMP_3
    INC (HL)
    DEC E
    JR NZ, .fr_y
    RET

; Lighthouse Striped Tower with Flashing Amber Beacon on top!
FILL_RECT_LH:
    LD A, B
    SRL A
    SRL A
    SRL A
    LD (TMP_1), A
    LD A, D
    LD (TMP_3), A
.lh_y:
    LD A, (TMP_3)
    CP 103
    RET NC
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (TMP_1)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (TMP_3)
    AND 7
    OR B
    LD L, A
    LD (HL), $7E
    LD A, H
    ADD A, $10
    LD H, A
    ; Top 3 rows = Flashing Amber Beacon ($B5), alternating Red ($95) & White ($F5) stripes below!
    LD A, E
    CP 18
    JR C, .lh_st
    LD A, (V_FRAME)
    AND 8
    LD A, $B5
    JR Z, .lh_w
    LD A, $F5
    JR .lh_w
.lh_st:
    AND 4
    LD A, $F5
    JR Z, .lh_w
    LD A, $95
.lh_w:
    LD (HL), A
    LD HL, TMP_3
    INC (HL)
    DEC E
    JR NZ, .lh_y
    RET

UPLOAD_VIEWPORT:
    LD HL, SCR_PGT
    LD DE, VRAM_PGT0
    LD BC, 4096
    CALL VDP_LDIRVM
    LD HL, SCR_PCT
    LD DE, VRAM_PCT0
    LD BC, 4096
    CALL VDP_LDIRVM
    RET

; ============================================================================
; HARDWARE SPRITES (BOW SIGHT + BERTH BEARING CARET -> max_spr/line <= 2!)
; ============================================================================
UPDATE_SAT:
    ; Sprite 0: Bow Heading Sight at (120, 42) in Amber (11)
    LD A, 41
    LD (RAM_SAT + 0), A
    LD A, 120
    LD (RAM_SAT + 1), A
    XOR A
    LD (RAM_SAT + 2), A
    LD A, 11
    LD (RAM_SAT + 3), A

    ; Sprite 1: Berth Bearing Caret along horizon in Cyan (7)
    LD A, (SH_HDG)
    LD B, A
    ADD A, A
    LD B, A
    LD A, 120
    SUB B
    CP 16
    JR NC, .b1
    LD A, 16
.b1:
    CP 224
    JR C, .b2
    LD A, 224
.b2:
    LD (RAM_SAT + 5), A
    LD A, 46
    LD (RAM_SAT + 4), A
    LD A, 4
    LD (RAM_SAT + 6), A
    LD A, 7
    LD (RAM_SAT + 7), A
    LD A, $D0
    LD (RAM_SAT + 8), A
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 12
    JP VDP_LDIRVM

; ============================================================================
; BANK 2 HIGH-DENSITY 4x8 NAUTICAL BRIDGE CONSOLE (60 CHARS/ROW!)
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
.bz_l: LD (HL), 1
       INC HL
       DJNZ .bz_l

    LD A, 32
    LD (T4_TID), A

    ; Row 17: "HARBOR MASTER  SPD:+04.8KT  HDG:360  RUD:MID  00  W:E3KT"
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD A, (SH_SPD)
    LD DE, LINE_STR + 19
    CALL FMT_SPD_KT_DE
    LD A, (SH_HDG)
    CALL HDG_TO_DEG
    LD DE, LINE_STR + 32
    CALL FMT3_TO_DE
    ; Rudder label + angle
    LD A, (SH_RUD)
    OR A
    JR Z, .rd_m
    BIT 7, A
    JR NZ, .rd_p
    LD HL, STR_STBD
    JR .rd_c
.rd_p:
    NEG
    LD HL, STR_PORT
    JR .rd_c
.rd_m:
    LD HL, STR_MID
.rd_c:
    PUSH AF
    LD DE, LINE_STR + 41
    LD BC, 4
    LDIR
    POP AF
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 46
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 17
    LD E, $F1
    CALL PUT_STR4_B2

    ; Row 18: "TELEGRAPH:[HALF AHD]  BERTH:1100M  BUOYS:00/05  LAT:+000"
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD A, (ENG_ORD)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *8
    LD DE, ENG_NAMES
    ADD HL, DE
    LD DE, LINE_STR + 11
    LD BC, 8
    LDIR
    LD HL, 1140
    LD DE, (SH_Z)
    OR A
    SBC HL, DE
    JR NC, .bd_p
    LD HL, 0
.bd_p:
    LD DE, LINE_STR + 28
    CALL FMT4_TO_DE
    LD A, (BUOYS_CLR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 41
    CALL FMT2_TO_DE
    LD A, (SH_X)
    LD DE, LINE_STR + 52
    CALL FMT_S3_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 18
    LD E, $71
    CALL PUT_STR4_B2

    ; Row 19: "PORT:RED BUOYS   STBD:GREEN BUOYS   SAFE DOCK: <=3.5KT  "
    LD HL, STR_R19
    LD B, 1
    LD C, 19
    LD E, $E1
    CALL PUT_STR4_B2

    ; Row 21: Live Harbor Pilot Status / Berthing Result!
    LD A, (SH_MODE)
    OR A
    JR Z, .sm_sl
    CP 1
    JR Z, .sm_ok
    LD HL, STR_HARD
    LD E, $91
    JR .sm_p
.sm_ok:
    LD HL, STR_DOCK
    LD E, $31
    JR .sm_p
.sm_sl:
    ; Warn to slow down when within 300m of pier and speed > 3.5 KT!
    LD HL, 1140
    LD DE, (SH_Z)
    OR A
    SBC HL, DE
    JR C, .sm_nm
    LD DE, 300
    OR A
    SBC HL, DE
    JR NC, .sm_nm
    LD A, (SH_SPD)
    CP 36
    JR C, .sm_nm
    LD HL, STR_SLOW
    LD E, $B1
    JR .sm_p
.sm_nm:
    LD HL, STR_SAIL
    LD E, $B1
.sm_p:
    LD B, 1
    LD C, 21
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

; ============================================================================
; MATH, FORMATTERS, INPUTS & PSG FOGHORN SFX
; ============================================================================
; Signed B * Unsigned A >> 6 -> Signed A
MUL_S8_U8_SHR6:
    LD D, 0
    BIT 7, B
    JR Z, .m6_1
    LD C, A
    LD A, B
    NEG
    LD B, A
    LD A, C
    LD D, 1
.m6_1:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    JR Z, .m6_0
.m6_l:
    ADD HL, DE
    DJNZ .m6_l
.m6_0:
    ; >> 6 = (HL << 2) high byte!
    ADD HL, HL
    ADD HL, HL
    LD A, H
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

HDG_TO_DEG:
    LD L, A
    LD H, 0
    PUSH HL
    LD B, 104
    LD E, A
    LD D, 0
    LD HL, 0
    OR A
    JR Z, .hd_0
.hd_l:
    ADD HL, DE
    DJNZ .hd_l
.hd_0:
    LD E, H
    LD D, 0
    POP HL
    ADD HL, DE
    LD A, H
    OR L
    RET NZ
    LD HL, 360
    RET

; Format signed knots*10 in A as "+04.8" at DE
FMT_SPD_KT_DE:
    PUSH IX
    PUSH DE
    POP IX
    BIT 7, A
    JR Z, .sk_p
    NEG
    LD (IX+0), '-'
    JR .sk_n
.sk_p:
    LD (IX+0), '+'
.sk_n:
    INC IX
    LD L, A
    LD H, 0
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD (IX+0), '.'
    INC IX
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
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

FMT_S3_DE:
    PUSH IX
    PUSH DE
    POP IX
    BIT 7, A
    JR Z, .s3p
    NEG
    LD (IX+0), '-'
    JR .s3n
.s3p:
    LD (IX+0), '+'
.s3n:
    INC IX
    LD L, A
    LD H, 0
    LD DE, 100
    CALL FMT_DIV_DE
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
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_H), A             ; SPACE = Foghorn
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
    LD (K_U), A             ; Z = Telegraph Ahead
.r5x:
    BIT 5, B
    JR NZ, .r3h
    LD A, 1
    LD (K_D), A             ; X = Telegraph Astern
.r3h:
    LD A, 3
    CALL SNSMAT
    BIT 5, A                ; H = Foghorn
    JR NZ, .r4r
    LD A, 1
    LD (K_H), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A                ; R = Restart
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
    CP 4
    LD A, 24
    JR Z, .st
    CP 3
    LD A, 18
    JR Z, .st
    LD A, 7
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    ; Deep Low-Frequency Ship Foghorn takes priority!
    LD A, (HORN_TMR)
    OR A
    JR Z, .chk_sf
    DEC A
    LD (HORN_TMR), A
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $60               ; Deep resonant bass ship horn (~105 Hz!)
    CALL PSG_OUT
    LD A, 1
    LD E, 4
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.chk_sf:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_bl
    CP 3
    JR Z, .s_cr
    CP 4
    JR Z, .s_wn
    ; Telegraph metallic click
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $30
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_bl:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $1E
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_cr:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 28
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_wn:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $1A
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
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

; Signed target speeds x10 knots: FULL AST(-4.0), HALF AST(-2.0), STOP(0), SLOW(+3.0), HALF(+6.0), FULL(+9.5)
ENG_TARGETS:    DB -40 & $FF, -20 & $FF, 0, 30, 60, 95
ENG_NAMES:
    DB "FULL AST"
    DB "HALF AST"
    DB "ALL STOP"
    DB "SLOW AHD"
    DB "HALF AHD"
    DB "FULL AHD"

STR_PORT:   DB "PORT"
STR_STBD:   DB "STBD"
STR_MID:    DB "MID "

TPL_R17:    DB "HARBOR MASTER  SPD:+00.0KT  HDG:360  RUD:MID  00  W:E3KT", 0
TPL_R18:    DB "TELEGRAPH:[HALF AHD]  BERTH:1100M  BUOYS:00/05  LAT:+000", 0
STR_R19:    DB "PORT:RED BUOYS   STBD:GREEN BUOYS   SAFE DOCK: <=3.5KT  ", 0
STR_SAIL:   DB "STEER BETWEEN RED & GREEN BUOYS TOWARD THE CYAN BERTH!  ", 0
STR_SLOW:   DB "APPROACHING PIER! CUT ENGINE TO STOP/ASTERN (<=3.5KT)!  ", 0
STR_DOCK:   DB "BERTHED PERFECTLY!! HARBOR PILOT RANK: S! [R]:NEW RUN!  ", 0
STR_HARD:   DB "HARD DOCKING / OFF CHANNEL!! CUT SPEED EARLIER! [R]:RST ", 0
STR_CTRL:   DB "[U/D/Z/X]:TELEGRAPH  [L/R]:RUDDER  [H/SPC]:HORN  [R]:RST", 0

GATE_TBL:
    DW 220
    DB 0
    DW 420
    DB 16
    DW 620
    DB 248
    DW 820
    DB 12
    DW 1000
    DB 0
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
    INCBIN "build/wave5_assets/sh_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave5_assets/sh_pct2.bin"
DATA_SGT:
    INCBIN "build/wave5_assets/sh_sgt.bin"
DATA_INVZ:
    INCBIN "build/wave5_assets/fl_invz.bin"
DATA_COAST:
    INCBIN "build/wave5_assets/sh_coast.bin"
DATA_FONT4:
    INCBIN "build/wave5_assets/font4x8.bin"
