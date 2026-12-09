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

; 24 3D Perspective Stars (24 x 6B = 144B @ $C300..$C38F):
;   +0: wx (signed -96..+95)
;   +1: wy (signed -52..+51)
;   +2: wz (20..255, decreases every frame!)
;   +3: old_sx (0..255, 255=none)
;   +4: old_sy (0..127)
;   +5: pad
STAR_TBL    EQU $C300
NUM_STARS   EQU 24

; 4 Active 3D Enemy Interceptors (4 x 10B = 40B @ $C3A0..$C3C7):
;   +0: state (0=dead, 1=alive, 2=exploding)
;   +1: wx (signed -96..+95)
;   +2: wy (signed -64..+63)
;   +3: wz (24..250)
;   +4: vx (signed lateral drift)
;   +5: vy (signed vertical drift)
;   +6: hp (1..3)
;   +7: sx (projected 0..255, $FF=offscreen)
;   +8: sy (projected 0..127)
;   +9: timer (explosion frames or fire cooldown)
EN_TBL      EQU $C3A0
NUM_EN      EQU 4

; 2 Active 3D Enemy Plasma Bolts (2 x 6B = 12B @ $C3D0..$C3DB):
;   +0: active, +1: wx, +2: wy, +3: wz, +4: sx, +5: sy
BOLT_TBL    EQU $C3D0
NUM_BOLTS   EQU 2

; Live 3D Radar Dynamic Tile Buffers (6x5 = 30 tiles x 8B = 240B each!)
RAD_PGT     EQU $C400       ; 240B ($C400..$C4EF)
RAD_PCT     EQU $C500       ; 240B ($C500..$C5EF)

V_FRAME     EQU $C600
G_MODE      EQU $C602       ; 0=TITLE, 1=PLAY, 2=GAMEOVER
G_WAVE      EQU $C603
G_KILLS     EQU $C604
G_SCORE     EQU $C606       ; 2B
PL_SHD      EQU $C608       ; 0..8
PL_ENG      EQU $C609       ; 0..64 (8 LEDs = eng >> 3)
PL_SPD      EQU $C60A       ; 1..4 (warp speed / afterburner!)
LASER_TMR   EQU $C60B       ; >0 -> twin converging beams visible on bitmap!
LASER_ON    EQU $C60C       ; 1 -> currently drawn in VRAM (needs erase when timer hits 0)
LOCK_FLAG   EQU $C60D       ; 1 -> enemy inside center gunsight!
HURT_TMR    EQU $C60E       ; cockpit damage flash timer
RET_DX      EQU $C60F       ; subtle inertial gunsight drift X (-6..+6)
RET_DY      EQU $C610       ; subtle inertial gunsight drift Y (-4..+4)
RNG_SEED    EQU $C612       ; 2B

G_DIRTY     EQU $C620
SFX_TMR     EQU $C621
SFX_TYPE    EQU $C622

K_L         EQU $C630
K_R         EQU $C631
K_U         EQU $C632
K_D         EQU $C633
K_A         EQU $C634       ; SPACE / Z (Fire Lasers / Start)
K_B         EQU $C635       ; X (Afterburner Boost!)
K_ESC       EQU $C636
OLD_A       EQU $C638
OLD_ESC     EQU $C639

TMP_0       EQU $C640
TMP_1       EQU $C641
TMP_2       EQU $C642
TMP_3       EQU $C643
TMP_4       EQU $C644
TMP_5       EQU $C645
NUM_STR     EQU $C650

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

    ; Clear Bank 0 & Bank 1 PGT (4096B) = pure space black, set PCT0/PCT1 = $F1 (White stars on Black)!
    CALL CLEAR_VIEWPORT_VRAM

    ; Load Bank 2 Cockpit Dashboard PGT/PCT & 16x16 Sprites!
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256              ; 8 x 32B 16x16 sprites
    CALL VDP_LDIRVM

    ; Draw static angled upper-left & upper-right cockpit canopy frame struts into Bank 0!
    CALL DRAW_CANOPY_STRUTS

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR
    LD HL, $7C35
    LD (RNG_SEED), HL
    CALL INIT_STARS
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    ; 1) Always animate 3D Perspective Starfield (even on Title!) & Laser Beam Erase/Draw!
    DI
    CALL UPDATE_STARS_VRAM
    CALL UPDATE_LASER_VRAM
    ; Update Live 3D Radar every 4 frames!
    LD A, (V_FRAME)
    AND 3
    JR NZ, .no_rad
    CALL UPDATE_RADAR_BUF
    CALL UPLOAD_RADAR_VRAM
.no_rad:
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_DASH_PNT
    CALL BLIT_PNT_FULL
.no_hud:
    ; Cockpit shield-hit border flash (VDP Reg 7 = Red $08 while HURT_TMR > 0 else Black $01!)
    LD A, (HURT_TMR)
    OR A
    JR Z, .no_fl
    DEC A
    LD (HURT_TMR), A
    OR A
    LD B, $08
    JR NZ, .wr_r7
    LD B, $01
.wr_r7:
    LD C, 7
    CALL VDP_WR_REG
.no_fl:
    EI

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
    CALL OVER_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; VIEWPORT 1-TO-1 BITMAP INIT + FAST PIXEL PLOT / ERASE + CONVERGING LASERS!
; In Bank 0 & Bank 1 (rows 0..15, 256x128px):
;   PNT[ty*32 + tx] = (ty & 7)*32 + tx  -> 1-to-1 pixel framebuffer!
;   VRAM_PGT(x, y): H = y >> 3, L = (x & $F8) | (y & 7)!
; ============================================================================
CLEAR_VIEWPORT_VRAM:
    ; Zero 4096B of VRAM_PGT0..VRAM_PGT1 ($0000..$0FFF)
    LD HL, VRAM_PGT0
    CALL VDP_SET_WR
    LD DE, 4096
.cp_lp:
    XOR A
    OUT (VDP_DATA), A
    DEC DE
    LD A, D
    OR E
    JR NZ, .cp_lp
    ; Fill 4096B of VRAM_PCT0..VRAM_PCT1 ($2000..$2FFF) with $F1 (White FG on Black BG)
    LD HL, VRAM_PCT0
    CALL VDP_SET_WR
    LD DE, 4096
.cc_lp:
    LD A, $F1
    OUT (VDP_DATA), A
    DEC DE
    LD A, D
    OR E
    JR NZ, .cc_lp
    RET

; Draw subtle angled metallic canopy struts at upper-left & upper-right corners (Bank 0!)
DRAW_CANOPY_STRUTS:
    ; Upper-left diagonal strut from (0, 28) up-right to (28, 0) & mirror on right (255-x, y)!
    ; Color those corner tiles Soft Gray $E1 so canopy frame looks crisp metallic!
    LD B, 0                 ; y = 0..27
.cs_lp:
    LD A, 27
    SUB B
    LD C, A                 ; x_left = 27 - y
    ; Plot 2px thick strut at (x_left, y) and (255 - x_left, y) in Gray $E1!
    PUSH BC
    LD A, B
    LD E, C
    CALL PLOT_STRUT_PX
    POP BC
    PUSH BC
    LD A, 255
    SUB C
    LD E, A
    LD A, B
    CALL PLOT_STRUT_PX
    POP BC
    INC B
    LD A, B
    CP 28
    JR C, .cs_lp
    RET

; Input: A=y (0..127), E=x (0..255) -> sets 2px strut byte + Soft Gray $E1 color
PLOT_STRUT_PX:
    LD D, A                 ; D = y
    SRL A
    SRL A
    SRL A
    LD H, A                 ; H = y >> 3
    LD A, E
    AND $F8
    LD L, A
    LD A, D
    AND 7
    OR L
    LD L, A                 ; HL = PGT addr
    PUSH HL
    CALL VDP_SET_WR
    LD A, E
    AND 7
    LD C, A
    LD B, 0
    LD HL, MASK2_TBL
    ADD HL, BC
    LD A, (HL)
    OUT (VDP_DATA), A
    POP HL
    LD DE, $2000
    ADD HL, DE              ; PCT addr
    CALL VDP_SET_WR
    LD A, $E1               ; Soft Gray metallic canopy strut!
    OUT (VDP_DATA), A
    RET

; Fast VRAM pixel write for Star/Laser: B=x (0..255), C=y (0..127), A=byte_val ($00=erase, mask=plot)
; (Protected against overwriting top-corner canopy struts y<28 & x<32 or x>=224!)
VRAM_WRITE_PX:
    LD (TMP_5), A
    LD A, C
    CP 128
    RET NC
    CP 28
    JR NC, .vw_go
    LD A, B
    CP 32
    RET C
    CP 224
    RET NC
.vw_go:
    LD A, C
    SRL A
    SRL A
    SRL A
    LD H, A                 ; H = y >> 3
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    CALL VDP_SET_WR
    LD A, (TMP_5)
    OUT (VDP_DATA), A
    RET

; Same as above but also sets PCT color E (e.g. $71 Cyan for lasers, $F1 White for stars!)
VRAM_WRITE_PX_COL:
    LD (TMP_5), A
    LD A, C
    CP 128
    RET NC
    CP 28
    JR NC, .vc_go
    LD A, B
    CP 32
    RET C
    CP 224
    RET NC
.vc_go:
    LD A, C
    SRL A
    SRL A
    SRL A
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    PUSH HL
    CALL VDP_SET_WR
    LD A, (TMP_5)
    OUT (VDP_DATA), A
    POP HL
    LD A, H
    ADD A, $20
    LD H, A
    CALL VDP_SET_WR
    LD A, E
    OUT (VDP_DATA), A
    RET

; ============================================================================
; 16-STAR REAL 3D PERSPECTIVE STARFIELD (60FPS RADIAL WARP + PITCH/YAW!)
; ============================================================================
INIT_STARS:
    LD IX, STAR_TBL
    LD B, NUM_STARS
    LD C, 28                ; spread initial Z evenly 28..235 across full depth tunnel!
.is_lp:
    PUSH BC
    CALL RESPAWN_STAR_IX
    POP BC
    LD (IX+2), C            ; staggered Z depth!
    LD (IX+3), $FF          ; no old pixel to erase
    LD A, C
    ADD A, 9
    LD C, A
    LD DE, 6
    ADD IX, DE
    DJNZ .is_lp
    RET

RESPAWN_STAR_IX:
    CALL RAND8
    AND $7F
    LD C, A
    CALL RAND8
    AND $3F
    ADD A, C                ; 0..190
    SUB 95                  ; wx in -95..+95 (full wide canopy!)
    JR NZ, .rs_x
    LD A, 18
.rs_x:
    LD (IX+0), A
    CALL RAND8
    AND $3F
    LD C, A
    CALL RAND8
    AND $1F
    ADD A, C                ; 0..94
    SUB 47                  ; wy in -47..+47
    JR NZ, .rs_y
    LD A, 11
.rs_y:
    LD (IX+1), A
    CALL RAND8
    AND $7F
    ADD A, 120              ; wz in 120..247 (deep space!)
    LD (IX+2), A
    RET

UPDATE_STARS_VRAM:
    LD IX, STAR_TBL
    LD B, NUM_STARS
.us_lp:
    PUSH BC
    ; 1) Erase old star pixel if valid (old_sx != $FF)
    LD A, (IX+3)
    CP $FF
    JR Z, .us_mv
    LD B, A
    LD C, (IX+4)
    XOR A
    CALL VRAM_WRITE_PX

.us_mv:
    ; 2) Move star closer (wz -= PL_SPD * 3) + apply player yaw/pitch banking!
    LD A, (PL_SPD)
    OR A
    JR NZ, .us_s
    LD A, 1
.us_s:
    ADD A, A
    ADD A, A                ; *4 warp speed!
    LD C, A
    LD A, (IX+2)
    SUB C
    CP 20
    JR C, .us_rsp
    LD (IX+2), A

    ; Apply subtle Yaw/Pitch parallax when in PLAY mode
    LD A, (G_MODE)
    CP 1
    JR NZ, .us_prj
    LD A, (K_L)
    OR A
    JR Z, .sy_r
    LD A, (IX+0)
    ADD A, 2
    LD (IX+0), A
.sy_r:
    LD A, (K_R)
    OR A
    JR Z, .sy_u
    LD A, (IX+0)
    SUB 2
    LD (IX+0), A
.sy_u:
    LD A, (K_U)
    OR A
    JR Z, .sy_d
    LD A, (IX+1)
    ADD A, 2
    LD (IX+1), A
.sy_d:
    LD A, (K_D)
    OR A
    JR Z, .us_prj
    LD A, (IX+1)
    SUB 2
    LD (IX+1), A

.us_prj:
    ; 3) Project 3D star (wx, wy, wz) -> (sx, sy)!
    LD B, (IX+0)
    LD C, (IX+1)
    LD D, (IX+2)
    CALL PROJECT_3D         ; returns Carry=1 if clipped offscreen, else B=sx(0..255), C=sy(0..127)!
    JR C, .us_rsp
    LD (IX+3), B
    LD (IX+4), C
    ; Depth-graded 3D stars: far(>=150)=1px Soft Gray $E1, mid=1px White $F1, close(<80)=2px Bright White $F1!
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    LD A, (IX+2)
    CP 80
    LD HL, MASK1_TBL
    JR NC, .us_m
    LD HL, MASK2_TBL
.us_m:
    ADD HL, DE
    LD A, (HL)
    LD D, A                 ; save pixel mask
    LD A, (IX+2)
    CP 150
    LD E, $F1               ; Bright White
    JR C, .us_c
    LD E, $E1               ; Distant Soft Gray!
.us_c:
    LD A, D
    CALL VRAM_WRITE_PX_COL
    JR .us_nx

.us_rsp:
    CALL RESPAWN_STAR_IX
    LD (IX+3), $FF
.us_nx:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .us_lp
    RET

; ============================================================================
; TWIN CONVERGING ELECTRIC-CYAN PERSPECTIVE WINGTIP LASERS!
; Draws two diagonal beams from (24,127) & (231,127) converging to (128+RET_DX, 64+RET_DY)!
; ============================================================================
UPDATE_LASER_VRAM:
    LD A, (LASER_TMR)
    OR A
    JR Z, .ul_chk_er
    DEC A
    LD (LASER_TMR), A
    LD A, 1
    LD (LASER_ON), A
    LD A, $FF               ; Plot Electric Cyan beam every active frame!
    LD E, $71
    CALL DRAW_TWIN_LASERS
    RET
.ul_chk_er:
    LD A, (LASER_ON)
    OR A
    RET Z
    XOR A
    LD (LASER_ON), A
    LD E, $F1               ; Restore White star color & erase laser pixels!
    CALL DRAW_TWIN_LASERS
    RET

; Draws or erases (A=$FF plot, A=0 erase; E=color) 50-step solid twin converging Cyan beams!
DRAW_TWIN_LASERS:
    LD (TMP_0), A           ; 0=erase, $FF=plot
    LD A, E
    LD (TMP_1), A           ; true color byte ($71 Electric Cyan or $F1 restore)
    ; Left beam:  x goes 24 -> 122 (step +2), y goes 122 -> 73 (step -1)!
    ; Right beam: x goes 231 -> 133 (step -2), y goes 122 -> 73 (step -1)!
    LD B, 24                ; left x
    LD C, 122               ; y
    LD D, 231               ; right x
    LD H, 50                ; 50 continuous solid steps converging to center crosshair!
.dl_lp:
    PUSH HL
    PUSH BC
    PUSH DE
    ; Left beam pixel (solid 2px width, true color from TMP_1!)
    LD A, (TMP_0)
    OR A
    JR Z, .dl_l0
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    LD HL, MASK2_TBL
    ADD HL, DE
    LD A, (HL)
.dl_l0:
    LD D, A                 ; save pixel mask in D
    LD A, (TMP_1)
    LD E, A                 ; E = true PCT color ($71 Cyan!)
    LD A, D
    CALL VRAM_WRITE_PX_COL

    ; Right beam pixel
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    LD B, D                 ; right x
    LD A, (TMP_0)
    OR A
    JR Z, .dl_r0
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    LD HL, MASK2_TBL
    ADD HL, DE
    LD A, (HL)
.dl_r0:
    LD D, A
    LD A, (TMP_1)
    LD E, A
    LD A, D
    CALL VRAM_WRITE_PX_COL

    POP DE
    POP BC
    POP HL
    INC B
    INC B
    DEC D
    DEC D
    DEC C
    DEC H
    JR NZ, .dl_lp
    RET

; ============================================================================
; 3D PERSPECTIVE PROJECTOR: B=wx(signed), C=wy(signed), D=wz(16..255)
; Uses DATA_INVZ[D]: screen_off = (coord * inv_z) >> 6!
; Returns Carry=1 if offscreen (outside x:4..251, y:4..123), else B=sx, C=sy, Carry=0!
; ============================================================================
PROJECT_3D:
    LD E, D
    LD D, 0
    LD HL, DATA_INVZ
    ADD HL, DE
    LD A, (HL)              ; inv_z (7..160)
    LD (TMP_2), A

    ; Project X: sx = 128 + signed_mul_shr6(wx, inv_z)
    LD A, B
    PUSH BC
    CALL MUL_S8_U8_SHR6     ; returns signed offset in A, Carry=1 if overflow > 120
    POP BC
    RET C
    ADD A, 128
    CP 6
    RET C
    CP 250
    CCF
    RET C
    LD B, A                 ; B = sx!

    ; Project Y: sy = 64 + signed_mul_shr6(wy, inv_z)
    LD A, C
    PUSH BC
    CALL MUL_S8_U8_SHR6
    POP BC
    RET C
    ADD A, 64
    CP 6
    RET C
    CP 122
    CCF
    RET C
    LD C, A                 ; C = sy!
    OR A                    ; clear Carry = visible!
    RET

; Compute signed (A * TMP_2) >> 6. Returns signed result in A, Carry=1 if magnitude >= 120.
MUL_S8_U8_SHR6:
    LD D, 0                 ; sign flag (0=pos, 1=neg)
    BIT 7, A
    JR Z, .ms_pos
    NEG
    LD D, 1
.ms_pos:
    ; Unsigned 8x8 multiply: HL = A * (TMP_2)
    LD E, A
    LD A, (TMP_2)
    LD B, A
    LD HL, 0
    LD A, E
    OR A
    JR Z, .ms_z
    PUSH DE
    LD D, 0
    LD E, B
    LD C, 8
.m8_lp:
    ADD HL, HL
    RLCA
    JR NC, .m8_n
    ADD HL, DE
.m8_n:
    DEC C
    JR NZ, .m8_lp
    POP DE
    ; Divide HL by 64 (shift right 6 = shift left 2 then take H!):
    ADD HL, HL
    ADD HL, HL
    LD A, H
    CP 120
    JR NC, .ms_ovf
    BIT 0, D
    JR Z, .ms_ok
    NEG
.ms_ok:
    OR A                    ; clear Carry
    RET
.ms_z:
    XOR A
    RET
.ms_ovf:
    SCF
    RET

; ============================================================================
; LIVE 3D TACTICAL SPACE RADAR SCOPE (BANK 2 TILES 200..229 = 48x40px!)
; Maps enemy (wx: -96..+95 -> rx: 2..45, wz: 0..255 -> ry: 36..3 [far=top, near=bottom!])
; ============================================================================
UPDATE_RADAR_BUF:
    ; Clear RAD_PGT (240B) = 0, RAD_PCT (240B) = $31 (Emerald Scope Grid on Black!)
    LD HL, RAD_PGT
    LD DE, RAD_PGT + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    LD HL, RAD_PCT
    LD DE, RAD_PCT + 1
    LD BC, 239
    LD (HL), $21            ; Calm Medium Green ($02) radar scope grid!
    LDIR

    ; Draw subtle Radar Crosshair + Forward Cone + Center Ship Dot (24, 37)!
    ; Vertical center line at x=24 (tile col 3, bit 7 = $80) on odd rows y=1,5,9..37
    LD C, 2
.rv_lp:
    LD B, 24
    LD A, $21
    CALL RAD_PLOT_BC
    LD A, C
    ADD A, 4
    LD C, A
    CP 38
    JR C, .rv_lp
    ; Horizontal midline at y=20 (x=4,8..44)
    LD B, 4
.rh_lp:
    LD C, 20
    LD A, $21
    CALL RAD_PLOT_BC
    LD A, B
    ADD A, 4
    LD B, A
    CP 46
    JR C, .rh_lp
    ; Player fighter nose marker at bottom-center (24, 36) in Bright Cyan ($71)!
    LD B, 24
    LD C, 36
    LD A, $71
    CALL RAD_PLOT_BC
    LD B, 23
    LD C, 37
    LD A, $71
    CALL RAD_PLOT_BC
    LD B, 25
    LD C, 37
    LD A, $71
    CALL RAD_PLOT_BC

    ; Plot all Alive 3D Enemy Fighters as Bright Red ($81) or White ($F1) Blips!
    LD IX, EN_TBL
    LD B, NUM_EN
.re_lp:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JR NZ, .re_nx
    ; rx = clamp(24 + (wx >> 2), 2..45)
    LD A, (IX+1)
    SRA A
    SRA A
    ADD A, 24
    CP 2
    JR NC, .rx_l
    LD A, 2
.rx_l:
    CP 46
    JR C, .rx_ok
    LD A, 45
.rx_ok:
    LD B, A
    ; ry = 36 - (wz >> 3) -> 4..36!
    LD A, (IX+3)
    SRL A
    SRL A
    SRL A
    LD C, A
    LD A, 36
    SUB C
    CP 3
    JR NC, .ry_ok
    LD A, 3
.ry_ok:
    LD C, A
    ; Plot 2x2 bright Crimson ($81) blip!
    PUSH BC
    LD A, $81
    CALL RAD_PLOT_BC
    POP BC
    INC B
    PUSH BC
    LD A, $81
    CALL RAD_PLOT_BC
    POP BC
    INC C
    LD A, $81
    CALL RAD_PLOT_BC
.re_nx:
    LD DE, 10
    ADD IX, DE
    POP BC
    DJNZ .re_lp
    RET

; Plot pixel (B=x 0..47, C=y 0..39) with PCT color A into RAD_PGT / RAD_PCT
RAD_PLOT_BC:
    PUSH BC
    LD (TMP_4), A
    LD A, C
    SRL A
    SRL A
    SRL A                   ; ty = 0..4
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, A                ; ty * 6
    LD D, A
    LD A, B
    SRL A
    SRL A
    SRL A                   ; tx = 0..5
    ADD A, D                ; tid = ty*6 + tx (0..29)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tid * 8
    LD A, C
    AND 7
    LD E, A
    LD D, 0
    ADD HL, DE
    EX DE, HL               ; DE = byte offset 0..239
    LD A, B
    AND 7
    LD C, A
    LD B, 0
    LD HL, MASK1_TBL
    ADD HL, BC
    LD A, (HL)
    LD HL, RAD_PGT
    ADD HL, DE
    OR (HL)
    LD (HL), A
    LD HL, RAD_PCT
    ADD HL, DE
    LD A, (TMP_4)
    LD (HL), A
    POP BC
    RET

UPLOAD_RADAR_VRAM:
    LD HL, RAD_PGT
    LD DE, VRAM_PGT2 + 200*8
    LD BC, 240
    CALL VDP_LDIRVM
    LD HL, RAD_PCT
    LD DE, VRAM_PCT2 + 200*8
    LD BC, 240
    CALL VDP_LDIRVM
    RET

; ============================================================================
; GAME MODES & 3D DOGFIGHT LOGIC
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (LASER_TMR), A
    LD (LOCK_FLAG), A
    LD (HURT_TMR), A
    LD A, 1
    LD (PL_SPD), A
    LD A, 8
    LD (PL_SHD), A
    LD A, 64
    LD (PL_ENG), A
    ; Clear enemies & bolts
    LD HL, EN_TBL
    LD DE, EN_TBL + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_DIRTY), A
    RET

START_MISSION:
    LD A, 1
    LD (G_MODE), A
    LD (G_WAVE), A
    LD (PL_SPD), A
    XOR A
    LD (G_KILLS), A
    LD (LASER_TMR), A
    LD (LOCK_FLAG), A
    LD (HURT_TMR), A
    LD (RET_DX), A
    LD (RET_DY), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 8
    LD (PL_SHD), A
    LD A, 64
    LD (PL_ENG), A
    ; Clear bolts
    LD HL, BOLT_TBL
    LD DE, BOLT_TBL + 1
    LD BC, 11
    LD (HL), 0
    LDIR
    ; Spawn 4 staggered 3D Enemy Interceptors across distinct quadrants & depths!
    LD IX, EN_TBL
    LD B, NUM_EN
.sm_e:
    PUSH BC
    CALL SPAWN_ENEMY_IX
    LD DE, 10
    ADD IX, DE
    POP BC
    DJNZ .sm_e
    ; Stagger initial squadron formation so all 4 LOD scales & radar blips read cleanly!
    LD A, $F4               ; en0: slight left-upper, mid-close (wz=118)
    LD (EN_TBL+1), A
    LD A, $FA
    LD (EN_TBL+2), A
    LD A, 118
    LD (EN_TBL+3), A
    LD A, 46                ; en1: right flank, mid-far (wz=162)
    LD (EN_TBL+11), A
    LD A, $EC
    LD (EN_TBL+12), A
    LD A, 162
    LD (EN_TBL+13), A
    LD A, $CC               ; en2: left flank, far (wz=204)
    LD (EN_TBL+21), A
    LD A, 22
    LD (EN_TBL+22), A
    LD A, 204
    LD (EN_TBL+23), A
    LD A, 34                ; en3: high right distant bogey (wz=236)
    LD (EN_TBL+31), A
    LD A, 18
    LD (EN_TBL+32), A
    LD A, 236
    LD (EN_TBL+33), A
    LD A, 1
    LD (G_DIRTY), A
    RET

SPAWN_ENEMY_IX:
    LD (IX+0), 1            ; alive
    CALL RAND8
    AND $7F
    SUB 64                  ; wx in -64..+63
    LD (IX+1), A
    CALL RAND8
    AND $3F
    SUB 32                  ; wy in -32..+31
    LD (IX+2), A
    CALL RAND8
    AND $3F
    ADD A, 185              ; wz in 185..248 (approaching from far space!)
    LD (IX+3), A
    CALL RAND8
    AND 1
    LD A, 1
    JR Z, .svx
    LD A, $FF
.svx:
    LD (IX+4), A            ; lateral vx
    LD (IX+5), 0
    LD A, (G_WAVE)
    CP 3
    LD A, 1
    JR C, .shp
    LD A, 2
.shp:
    LD (IX+6), A            ; HP
    LD (IX+7), $FF
    LD (IX+9), 50           ; fire cooldown
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_MISSION
    RET

OVER_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_MISSION
    RET

PLAY_UPDATE:
    ; 1) Afterburner Boost [X] (increases warp speed 1 -> 3!) & Laser Energy Recharge
    LD A, (K_B)
    OR A
    LD A, 1
    JR Z, .sp_s
    LD A, 3
.sp_s:
    LD (PL_SPD), A

    LD A, (V_FRAME)
    AND 3
    JR NZ, .no_ec
    LD A, (PL_ENG)
    CP 64
    JR NC, .no_ec
    ADD A, 2
    CP 65
    JR C, .ec_s
    LD A, 64
.ec_s:
    LD (PL_ENG), A
    LD A, 1
    LD (G_DIRTY), A
.no_ec:

    ; Subtle inertial gunsight drift when steering
    XOR A
    LD (RET_DX), A
    LD (RET_DY), A
    LD A, (K_L)
    OR A
    JR Z, .dr_r
    LD A, $FC               ; -4
    LD (RET_DX), A
.dr_r:
    LD A, (K_R)
    OR A
    JR Z, .dr_u
    LD A, 4
    LD (RET_DX), A
.dr_u:
    LD A, (K_U)
    OR A
    JR Z, .dr_d
    LD A, $FC
    LD (RET_DY), A
.dr_d:
    LD A, (K_D)
    OR A
    JR Z, .up_en
    LD A, 4
    LD (RET_DY), A

.up_en:
    ; 2) Update all 4 3D Enemy Interceptors (Banking, Approach, Projection, Target Lock-On!)
    XOR A
    LD (TMP_3), A           ; new LOCK_FLAG
    LD IX, EN_TBL
    LD B, NUM_EN
.en_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR NZ, .en_st
    ; Respawn dead slot
    CALL SPAWN_ENEMY_IX
    JP .en_nx
.en_st:
    CP 2
    JR NZ, .en_al
    ; Exploding animation countdown!
    DEC (IX+9)
    JP NZ, .en_nx
    LD (IX+0), 0
    JP .en_nx

.en_al:
    ; Apply Player Yaw/Pitch steering (shifts enemy smoothly toward center crosshair!)
    LD A, (K_L)
    OR A
    JR Z, .ey_r
    LD A, (IX+1)
    ADD A, 3
    LD (IX+1), A
.ey_r:
    LD A, (K_R)
    OR A
    JR Z, .ey_u
    LD A, (IX+1)
    SUB 3
    LD (IX+1), A
.ey_u:
    LD A, (K_U)
    OR A
    JR Z, .ey_d
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
.ey_d:
    LD A, (K_D)
    OR A
    JR Z, .en_mv
    LD A, (IX+2)
    SUB 2
    LD (IX+2), A

.en_mv:
    ; Gentle lateral dogfight weaving every 4 frames!
    LD A, (V_FRAME)
    AND 3
    JR NZ, .en_z
    LD A, (IX+1)
    ADD A, (IX+4)
    LD (IX+1), A
    CP 72
    JR Z, .fl_vx
    CP $B8                  ; -72
    JR NZ, .en_z
.fl_vx:
    LD A, (IX+4)
    NEG
    LD (IX+4), A

.en_z:
    ; Approach Z -= PL_SPD (passes behind ship if wz < 24 -> respawn in deep space!)
    LD A, (PL_SPD)
    LD C, A
    LD A, (IX+3)
    SUB C
    CP 24
    JR NC, .ez_ok
    CALL SPAWN_ENEMY_IX
    JP .en_nx
.ez_ok:
    LD (IX+3), A

    ; Project 3D Enemy to screen (sx, sy)!
    LD B, (IX+1)
    LD C, (IX+2)
    LD D, (IX+3)
    CALL PROJECT_3D
    JR NC, .ep_vis
    LD (IX+7), $FF          ; offscreen (still visible on Live 3D Radar!)
    JP .en_nx
.ep_vis:
    LD (IX+7), B
    LD (IX+8), C
    ; Check Target Lock-On inside center gunsight (|sx - 128| <= 20 and |sy - 64| <= 18)!
    LD A, B
    SUB 128
    JR NC, .lx
    NEG
.lx:
    CP 21
    JR NC, .en_fir
    LD A, C
    SUB 64
    JR NC, .ly
    NEG
.ly:
    CP 19
    JR NC, .en_fir
    LD A, 1
    LD (TMP_3), A           ; LOCKED ON!!

.en_fir:
    ; Enemy fires a 3D Plasma Bolt when cooldown expires & wz in 70..160!
    DEC (IX+9)
    JR NZ, .en_nx
    LD (IX+9), 90
    LD A, (IX+3)
    CP 170
    JR NC, .en_nx
    CALL SPAWN_ENEMY_BOLT

.en_nx:
    LD DE, 10
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .en_lp

    ; Update LOCK_FLAG & redraw dashboard LED if changed!
    LD A, (TMP_3)
    LD HL, LOCK_FLAG
    CP (HL)
    JR Z, .up_blt
    LD (HL), A
    LD A, 1
    LD (G_DIRTY), A

.up_blt:
    ; 3) Update 3D Incoming Enemy Plasma Bolts!
    LD IX, BOLT_TBL
    LD B, NUM_BOLTS
.bl_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .bl_nx
    ; Steer bolt with player banking so you can dodge!
    LD A, (K_L)
    OR A
    JR Z, .by_r
    LD A, (IX+1)
    ADD A, 3
    LD (IX+1), A
.by_r:
    LD A, (K_R)
    OR A
    JR Z, .by_u
    LD A, (IX+1)
    SUB 3
    LD (IX+1), A
.by_u:
    LD A, (K_U)
    OR A
    JR Z, .by_d
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
.by_d:
    LD A, (K_D)
    OR A
    JR Z, .bl_z
    LD A, (IX+2)
    SUB 2
    LD (IX+2), A
.bl_z:
    LD A, (IX+3)
    SUB 3
    CP 20
    JR NC, .bl_pr
    ; Reached cockpit plane! Hit shield if near center (|wx| < 22 and |wy| < 18)!
    LD (IX+0), 0
    LD A, (IX+1)
    BIT 7, A
    JR Z, .bxp
    NEG
.bxp:
    CP 22
    JR NC, .bl_nx
    LD A, (IX+2)
    BIT 7, A
    JR Z, .byp
    NEG
.byp:
    CP 18
    JR NC, .bl_nx
    ; SHIELD HIT!!
    LD A, 10
    LD (HURT_TMR), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_SHD)
    OR A
    JP Z, .bl_nx
    DEC A
    LD (PL_SHD), A
    LD C, A
    LD A, 1
    LD (G_DIRTY), A
    LD A, C
    OR A
    JP NZ, .bl_nx
    ; GAME OVER!
    LD A, 2
    LD (G_MODE), A
    LD A, 5
    CALL PLAY_SFX
    POP BC
    RET
.bl_pr:
    LD (IX+3), A
    LD B, (IX+1)
    LD C, (IX+2)
    LD D, A
    CALL PROJECT_3D
    JR C, .bl_off
    LD (IX+4), B
    LD (IX+5), C
    JR .bl_nx
.bl_off:
    LD (IX+4), $FF
.bl_nx:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .bl_lp

    ; 4) Fire Twin Converging Wingtip Lasers [SPACE / Z]!
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (PL_ENG)
    CP 8
    RET C                   ; Overheated!
    SUB 8
    LD (PL_ENG), A
    LD A, 5
    LD (LASER_TMR), A
    LD A, 1
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A

    ; Check laser hit against any enemy fighter inside center gunsight (|sx-128|<=20, |sy-64|<=18)!
    LD IX, EN_TBL
    LD B, NUM_EN
.ht_lp:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JR NZ, .ht_nx
    LD A, (IX+7)
    CP $FF
    JR Z, .ht_nx
    SUB 128
    JR NC, .hx
    NEG
.hx:
    CP 21
    JR NC, .ht_nx
    LD A, (IX+8)
    SUB 64
    JR NC, .hy
    NEG
.hy:
    CP 19
    JR NC, .ht_nx
    ; DIRECT LASER HIT!!
    DEC (IX+6)
    JR NZ, .ht_dmg
    ; ENEMY DESTROYED!!
    LD (IX+0), 2            ; exploding!
    LD (IX+9), 14           ; 14-frame fireball!
    LD HL, G_KILLS
    INC (HL)
    ; Wave up every 5 kills!
    LD A, (HL)
    LD C, A
    LD B, 1
.wv_lp:
    CP 5
    JR C, .wv_ok
    SUB 5
    INC B
    JR .wv_lp
.wv_ok:
    LD A, B
    LD (G_WAVE), A
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 2                 ; Crisp explosion boom!
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    POP BC
    RET
.ht_dmg:
    LD A, 3
    CALL PLAY_SFX
    POP BC
    RET
.ht_nx:
    LD DE, 10
    ADD IX, DE
    POP BC
    DJNZ .ht_lp
    RET

SPAWN_ENEMY_BOLT:
    LD IY, BOLT_TBL
    LD A, (IY+0)
    OR A
    JR Z, .sb_ok
    LD DE, 6
    ADD IY, DE
    LD A, (IY+0)
    OR A
    RET NZ
.sb_ok:
    LD (IY+0), 1
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD (IY+4), $FF
    RET

; ============================================================================
; 16x16 HARDWARE SPRITES (RETICLE + 4 LOD-SCALED FIGHTERS + EXPLOSIONS + BOLTS)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Center HUD Gunsight Reticle (Cyan $07 normal, Crimson $08 / White LOCK-ON!)
    LD A, (RET_DY)
    ADD A, 56
    DEC A
    OUT (VDP_DATA), A
    LD A, (RET_DX)
    ADD A, 120
    OUT (VDP_DATA), A
    XOR A                   ; pat 0
    OUT (VDP_DATA), A
    LD A, (LOCK_FLAG)
    OR A
    LD A, 7                 ; Cyan scanning
    JR Z, .rc_w
    LD A, (V_FRAME)
    AND 4
    LD A, 8                 ; Crimson LOCK-ON!
    JR Z, .rc_w
    LD A, 15                ; White flash!
.rc_w:
    OUT (VDP_DATA), A

    ; Sprites 1..4: 4 3D Enemy Fighters (or 2-frame Explosion Fireballs!)
    LD IX, EN_TBL
    LD B, NUM_EN
.se_lp:
    LD A, (IX+0)
    OR A
    JR Z, .se_nx
    LD A, (IX+7)
    CP $FF
    JR Z, .se_nx
    LD C, A                 ; sx
    LD A, (IX+8)
    SUB 8                   ; center 16x16 vertically
    JR NC, .sy_o
    XOR A
.sy_o:
    DEC A
    OUT (VDP_DATA), A
    LD A, C
    SUB 8                   ; center 16x16 horizontally
    JR NC, .sx_o
    XOR A
.sx_o:
    OUT (VDP_DATA), A

    LD A, (IX+0)
    CP 2
    JR Z, .se_exp
    ; Select Distance LOD Pattern (4=tiny, 8=small, 12=med, 16=large close-up!)
    LD A, (IX+3)            ; wz
    CP 180
    LD E, 4
    JR NC, .se_p
    CP 125
    LD E, 8
    JR NC, .se_p
    CP 72
    LD E, 12
    JR NC, .se_p
    LD E, 16
.se_p:
    LD A, E
    OUT (VDP_DATA), A
    ; Color: Distant=Soft Gray $0E, Mid=Amber $0B, Close=Bright White $0F!
    LD A, (IX+3)
    CP 160
    LD A, 14
    JR NC, .se_c
    CP 85
    LD A, 11
    JR NC, .se_c
    LD A, 15
.se_c:
    OUT (VDP_DATA), A
    JR .se_nx

.se_exp:
    LD A, (IX+9)
    CP 8
    LD E, 20                ; Tight fireball
    LD A, 11                ; Amber
    JR NC, .se_ec
    LD E, 24                ; Expanding ring
    LD A, 8                 ; Crimson
.se_ec:
    LD D, A
    LD A, E
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A

.se_nx:
    LD DE, 10
    ADD IX, DE
    DJNZ .se_lp

    ; Sprites 5..6: 3D Incoming Enemy Plasma Bolts!
    LD IX, BOLT_TBL
    LD B, NUM_BOLTS
.sb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sb_nx
    LD A, (IX+4)
    CP $FF
    JR Z, .sb_nx
    LD C, A
    LD A, (IX+5)
    SUB 8
    JR NC, .by_o
    XOR A
.by_o:
    DEC A
    OUT (VDP_DATA), A
    LD A, C
    SUB 8
    JR NC, .bx_o
    XOR A
.bx_o:
    OUT (VDP_DATA), A
    LD A, 28                ; pat 7 (*4) Plasma Bolt
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 2
    LD A, 8                 ; Crimson pulse
    JR Z, .bc_w
    LD A, 11                ; Amber flash
.bc_w:
    OUT (VDP_DATA), A
.sb_nx:
    LD DE, 6
    ADD IX, DE
    DJNZ .sb_lp

    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; PNT RENDERER: 1-TO-1 BITMAP VIEWPORT (ROWS 0..15) + COCKPIT DASHBOARD (ROWS 16..23)
; ============================================================================
RENDER_DASH_PNT:
    ; 1) Fill Bank 0 (rows 0..7) & Bank 1 (rows 8..15) with 1-to-1 identity indices 0..255!
    LD HL, RAM_PNT
    XOR A
    LD B, 0                 ; 256 bytes!
.id0:
    LD (HL), A
    INC A
    INC HL
    DJNZ .id0
    XOR A
    LD B, 0                 ; 256 bytes!
.id1:
    LD (HL), A
    INC A
    INC HL
    DJNZ .id1

    ; 2) Clear Bank 2 Dashboard area (rows 16..23, 256B)
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    ; Row 16: Metallic Cockpit Glare Shield Bezel with angled canopy strut joins!
    LD HL, RAM_PNT + 16*32
    LD (HL), 2
    INC HL
    LD B, 30
.gb_lp:
    LD (HL), 1
    INC HL
    DJNZ .gb_lp
    LD (HL), 3

    ; Vertical dividers flanking Center Radar Scope (cols 12 & 19, rows 17..23)
    LD HL, RAM_PNT + 17*32 + 12
    LD DE, 32
    LD B, 7
.dv1:
    LD (HL), 4
    ADD HL, DE
    DJNZ .dv1
    LD HL, RAM_PNT + 17*32 + 19
    LD B, 7
.dv2:
    LD (HL), 4
    ADD HL, DE
    DJNZ .dv2

    ; Center Live 3D Radar Scope (6x5 tiles 200..229 at cols 13..18, rows 18..22!)
    LD HL, STR_RADAR
    LD B, 13
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, 200
    LD (TMP_0), A
    LD C, 18
.rd_y:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 13
    ADD HL, DE
    LD B, 6
    LD A, (TMP_0)
.rd_x:
    LD (HL), A
    INC A
    INC HL
    DJNZ .rd_x
    LD (TMP_0), A
    INC C
    LD A, C
    CP 23
    JR C, .rd_y

    ; --- LEFT COCKPIT CONSOLE (cols 1..11, rows 17..23) ---
    LD HL, STR_SCR
    LD B, 1
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 7
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD HL, STR_SHD
    LD B, 1
    LD C, 19
    LD D, 96
    CALL PNT_STR
    ; 8-segment Shield Gauge Bar (row 20, cols 1..8)
    LD HL, RAM_PNT + 20*32 + 1
    LD A, (PL_SHD)
    LD C, A
    LD B, 0
.sh_lp:
    LD A, B
    CP C
    JR NC, .sh_em
    LD A, C
    CP 3
    LD A, 5                 ; Cyan healthy
    JR NC, .sh_st
    LD A, 6                 ; Crimson critical!
    JR .sh_st
.sh_em:
    LD A, 8                 ; Empty pip
.sh_st:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 8
    JR C, .sh_lp

    ; Target Lock-On / Scan LED (row 22, cols 1..11)
    LD A, (LOCK_FLAG)
    OR A
    JR Z, .tl_sc
    LD A, 11                ; Red LOCK LED
    LD (RAM_PNT + 22*32 + 1), A
    LD HL, STR_LOCK
    JR .tl_w
.tl_sc:
    LD A, 12                ; Green SCAN LED
    LD (RAM_PNT + 22*32 + 1), A
    LD HL, STR_SCAN
.tl_w:
    LD B, 3
    LD C, 22
    LD D, 0
    CALL PNT_STR

    ; --- RIGHT COCKPIT CONSOLE (cols 21..30, clean 1-tile dark margin at col 20!) ---
    LD HL, STR_WAV
    LD B, 21
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, (G_WAVE)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 24
    LD C, 17
    LD D, 0
    CALL PNT_STR
    LD A, 'K' + 96
    LD (RAM_PNT + 17*32 + 27), A
    LD A, (G_KILLS)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 28
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD HL, STR_ENG
    LD B, 21
    LD C, 19
    LD D, 96
    CALL PNT_STR
    ; 8-segment Laser Energy Bar (row 20, cols 21..28)
    LD HL, RAM_PNT + 20*32 + 21
    LD A, (PL_ENG)
    SRL A
    SRL A
    SRL A                   ; 0..8 segments
    LD C, A
    LD B, 0
.eg_lp:
    LD A, B
    CP C
    LD A, 7                 ; Amber FULL
    JR C, .eg_st
    LD A, 8                 ; Empty
.eg_st:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 8
    JR C, .eg_lp

    ; Status / Mode Prompt on row 22 right (cols 21..30, clean 1-tile margin!)
    LD A, (G_MODE)
    OR A
    JR Z, .md_ttl
    CP 2
    JR Z, .md_ovr
    LD HL, STR_KEYS
    LD B, 21
    LD C, 22
    LD D, 96
    CALL PNT_STR
    RET
.md_ttl:
    LD HL, STR_TTL
    LD B, 21
    LD C, 22
    LD D, 0
    CALL PNT_STR
    LD HL, STR_PRZ
    LD B, 21
    LD C, 23
    LD D, 96
    CALL PNT_STR
    RET
.md_ovr:
    LD HL, STR_OVR
    LD B, 21
    LD C, 22
    LD D, 0
    CALL PNT_STR
    LD HL, STR_PRZ
    LD B, 21
    LD C, 23
    LD D, 96
    CALL PNT_STR
    RET

RAND8:
    PUSH DE
    LD HL, (RNG_SEED)
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    LD DE, $371D
    ADD HL, DE
    LD (RNG_SEED), HL
    LD A, H
    POP DE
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
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_A), A
.r5x:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_B), A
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
    LD A, 16
    JR Z, .st
    CP 4
    LD A, 16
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
    JR Z, .s_exp
    CP 3
    JR Z, .s_hit
    CP 4
    JR Z, .s_fan
    CP 5
    JR Z, .s_ovr
    ; 1 = Twin Laser pew sweep!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 10
    SUB C
    ADD A, A
    ADD A, A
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
.s_exp:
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
.s_hit:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 16
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_fan:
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
    LD E, 12
    CALL PSG_OUT
    RET
.s_ovr:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 30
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

FMT_DEC4:
    PUSH IX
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
    POP IX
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

MASK1_TBL:      DB $80, $40, $20, $10, $08, $04, $02, $01
MASK2_TBL:      DB $C0, $60, $30, $18, $0C, $06, $03, $03

STR_RADAR:      DB "3D RDR", 0
STR_SCR:        DB "SCORE", 0
STR_SHD:        DB "SHIELD", 0
STR_LOCK:       DB "LOCK ON!", 0
STR_SCAN:       DB "SCANNING", 0
STR_WAV:        DB "WV", 0
STR_ENG:        DB "LASER", 0
STR_KEYS:       DB "Z:FIR X:AB", 0
STR_TTL:        DB "VALKYRIE3D", 0
STR_OVR:        DB "SHIP LOST!", 0
STR_PRZ:        DB "PRESS [Z]!", 0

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
    INCBIN "build/wave3_assets/c3_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave3_assets/c3_pct2.bin"
DATA_SGT:
    INCBIN "build/wave3_assets/c3_sgt.bin"
DATA_INVZ:
    INCBIN "build/wave3_assets/c3_invz.bin"
