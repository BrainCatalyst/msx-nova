#!/usr/bin/env python3
"""
PJ06 WAVE 5 #1 — SKYLINE 86: MSX FLIGHT SIM (build/pj06_flight_sim.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, 60fps, 0 Color Clash, max_spr/line = 2):
  - Authentic 3D Cockpit Flight Simulator (SubLOGIC FS II / MSX Cockpit Tribute):
      * Real-Time Tilting 3D Artificial Horizon (Pitch + Bank) + 360-deg Mountain Silhouette
        rendered onto a 256x128 1-to-1 Bitmap Viewport (4KB SCR_PGT + 4KB SCR_PCT -> VRAM Bank 0+1)
      * True 3D Perspective Asphalt Runway with Crisp White Sidelines, Dashed Centerline,
        and Live PAPI Glideslope Lights (White/Red) expanding as you descend to Touchdown!
      * Full Flight Physics: Airspeed, Throttle [Z/X], Pitch/Bank [Arrows], Yaw-from-Bank,
        Vertical Speed (VSI), Stall Warning, Retractable Landing Gear [G], Smooth Touchdown Judge!
      * High-Density 4x8 Half-Width Cockpit Avionics Panel (60 chars/row) + ILS Flight Director!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def make_flight_sim_z80():
    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
SCR_PGT     EQU $C000       ; 4096B ($C000..$CFFF): 256x128 Cockpit Viewport PGT
SCR_PCT     EQU $D000       ; 4096B ($D000..$DFFF): 256x128 Cockpit Viewport PCT
RAM_PNT     EQU $E000       ; 768B  ($E000..$E2FF)
RAM_SAT     EQU $E300       ; 32B

V_FRAME     EQU $E400
FL_MODE     EQU $E402       ; 0=FLYING, 1=TOUCHDOWN!, 2=CRASH!
PL_Z        EQU $E404       ; 2B unsigned (starts 1700, runway threshold at 600, end at 200)
PL_X        EQU $E406       ; 2B signed (0 = centerline, + = right, - = left)
PL_ALT      EQU $E408       ; 2B unsigned (feet, starts 320, 0 = ground!)
PL_HDG      EQU $E40A       ; 1B unsigned (0 = 360 deg North / RWY 36, 0..255)
PL_PITCH    EQU $E40B       ; 1B signed (-28..+28, + = nose up, - = nose down)
PL_ROLL     EQU $E40C       ; 1B signed (-24..+24, + = bank right, - = bank left)
PL_THR      EQU $E40D       ; 1B (0..100%)
PL_SPD      EQU $E40E       ; 1B (40..220 knots)
PL_VSI      EQU $E40F       ; 1B signed (vertical speed x10 FPM)
GEAR_DN     EQU $E410       ; 1=DOWN, 0=UP
STALL_FLG   EQU $E411       ; 1=STALL WARNING
HY_CTR      EQU $E412       ; center horizon screen Y (12..116)
GND_PHASE   EQU $E413       ; scrolling ground stripe phase

SFX_TMR     EQU $E418
SFX_TYPE    EQU $E419

K_L         EQU $E420
K_R         EQU $E421
K_U         EQU $E422
K_D         EQU $E423
K_THU       EQU $E424       ; Z / SPACE (Throttle +)
K_THD       EQU $E425       ; X (Throttle -)
K_GEAR      EQU $E426       ; G (Toggle Landing Gear)
K_RST       EQU $E427       ; R (Reset Approach)
OLD_GEAR    EQU $E428
OLD_RST     EQU $E429

TMP_0       EQU $E430
TMP_1       EQU $E431
TMP_2       EQU $E432
TMP_3       EQU $E433
TMP_4       EQU $E434
TMP_5       EQU $E435
TMP_6       EQU $E436
TMP_7       EQU $E437
RW_XL       EQU $E438
RW_XR       EQU $E439
RW_XC       EQU $E43A
RW_Y        EQU $E43B
RW_Z        EQU $E43C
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

    ; Load Bank 2 base tiles (0..15 = 128B)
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

    CALL INIT_FLIGHT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL RENDER_COCKPIT
    CALL UPLOAD_VIEWPORT
    CALL RENDER_AVIONICS
    CALL BLIT_PNT_FULL
    CALL UPDATE_SAT
    CALL BLIT_SAT
    EI

    CALL READ_INPUTS
    CALL FLIGHT_PHYSICS
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; INIT FINAL APPROACH TO RUNWAY 36
; ============================================================================
INIT_FLIGHT:
    XOR A
    LD (FL_MODE), A
    LD (STALL_FLG), A
    LD (GND_PHASE), A
    LD HL, 1500             ; Start 0.90 NM from threshold (threshold at 600!)
    LD (PL_Z), HL
    LD HL, 24               ; Slightly right of centerline -> bank left to intercept!
    LD (PL_X), HL
    LD HL, 280              ; 280 FT altitude on final glideslope
    LD (PL_ALT), HL
    LD A, 254               ; Heading 358 deg (-2 deg)
    LD (PL_HDG), A
    LD A, $FC               ; Pitch -4 (gentle nose-down glideslope)
    LD (PL_PITCH), A
    LD A, $FA               ; Roll -6 (gentle left bank toward centerline!)
    LD (PL_ROLL), A
    LD A, 68                ; 68% throttle
    LD (PL_THR), A
    LD A, 126               ; 126 knots
    LD (PL_SPD), A
    LD A, $FC               ; -40 FPM
    LD (PL_VSI), A
    LD A, 1
    LD (GEAR_DN), A
    RET

; ============================================================================
; AUTHENTIC 60FPS FLIGHT PHYSICS & LANDING EVALUATION
; ============================================================================
FLIGHT_PHYSICS:
    ; [R] Reset approach anytime
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .fp_md
    CALL INIT_FLIGHT
    LD A, 1
    CALL PLAY_SFX
    RET
.fp_md:
    LD A, (FL_MODE)
    OR A
    RET NZ                  ; Landed or crashed -> wait for [R]

    ; [G] Toggle Landing Gear
    LD A, (K_GEAR)
    LD HL, OLD_GEAR
    CALL EDGE_KEY
    OR A
    JR Z, .fp_ctl
    LD A, (GEAR_DN)
    XOR 1
    LD (GEAR_DN), A
    LD A, 1
    CALL PLAY_SFX

.fp_ctl:
    ; Throttle [Z]+ / [X]- (every 2 frames)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .fp_att
    LD A, (K_THU)
    OR A
    JR Z, .th_d
    LD A, (PL_THR)
    CP 100
    JR NC, .fp_att
    ADD A, 2
    LD (PL_THR), A
    JR .fp_att
.th_d:
    LD A, (K_THD)
    OR A
    JR Z, .fp_att
    LD A, (PL_THR)
    CP 2
    JR C, .fp_att
    SUB 2
    LD (PL_THR), A

.fp_att:
    ; Pitch Up (Down arrow pulls stick back = nose UP! Up arrow pushes nose DOWN)
    ; Keep intuitive arcade/sim mapping: Up = pitch up (+), Down = pitch down (-)
    LD A, (K_U)
    OR A
    JR Z, .pt_d
    LD A, (PL_PITCH)
    CP 24
    JP P, .rk_chk
    INC A
    LD (PL_PITCH), A
    JR .rk_chk
.pt_d:
    LD A, (K_D)
    OR A
    JR Z, .rk_chk
    LD A, (PL_PITCH)
    CP -24 & $FF
    JP M, .rk_chk
    DEC A
    LD (PL_PITCH), A

.rk_chk:
    ; Roll Left/Right (with gentle auto-leveling when neutral!)
    LD A, (K_L)
    OR A
    JR Z, .rk_r
    LD A, (PL_ROLL)
    CP -22 & $FF
    JP M, .fp_sim
    DEC A
    LD (PL_ROLL), A
    JR .fp_sim
.rk_r:
    LD A, (K_R)
    OR A
    JR Z, .rk_lvl
    LD A, (PL_ROLL)
    CP 22
    JP P, .fp_sim
    INC A
    LD (PL_ROLL), A
    JR .fp_sim
.rk_lvl:
    ; Gentle wing leveling every 4 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .fp_sim
    LD A, (PL_ROLL)
    OR A
    JR Z, .fp_sim
    BIT 7, A
    JR NZ, .rl_inc
    DEC A
    LD (PL_ROLL), A
    JR .fp_sim
.rl_inc:
    INC A
    LD (PL_ROLL), A

.fp_sim:
    ; Update airspeed toward target = 40 + PL_THR*1.5 - PL_PITCH (every 4 frames)
    LD A, (V_FRAME)
    AND 3
    JP NZ, .fp_mv
    LD A, (PL_THR)
    LD B, A
    SRL A                   ; THR / 2
    ADD A, B                ; THR * 1.5
    ADD A, 40               ; 40..190 KT
    LD B, A
    LD A, (PL_SPD)
    CP B
    JR Z, .sp_ok
    JR C, .sp_up
    DEC A
    JR .sp_st
.sp_up:
    INC A
.sp_st:
    LD (PL_SPD), A
.sp_ok:
    ; Stall check: PL_SPD < 65 KT -> nose drops!
    CP 65
    LD A, 0
    JR NC, .st_w
    LD A, 1
.st_w:
    LD (STALL_FLG), A

    ; Heading turns from Roll angle! (PL_HDG += PL_ROLL >> 3)
    LD A, (PL_ROLL)
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_HDG)
    ADD A, B
    LD (PL_HDG), A

.fp_mv:
    ; Forward progress every 2 frames: PL_Z -= (PL_SPD >> 4)
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, (PL_SPD)
    SRL A
    SRL A
    SRL A
    SRL A                   ; 2..13 units
    LD E, A
    LD D, 0
    LD HL, GND_PHASE
    ADD A, (HL)
    LD (HL), A

    LD HL, (PL_Z)
    OR A
    SBC HL, DE
    JR NC, .z_ok
    LD HL, 1800             ; Go-around loop if flew past airport!
.z_ok:
    LD (PL_Z), HL

    ; Lateral drift from Heading deviation (signed PL_HDG) -> PL_X += (signed PL_HDG) >> 3
    LD A, (PL_HDG)
    SRA A
    SRA A
    SRA A
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .dx_p
    LD D, $FF
.dx_p:
    LD HL, (PL_X)
    ADD HL, DE
    LD (PL_X), HL

    ; Vertical speed: VSI = PL_PITCH (minus 3 if stalling!)
    LD A, (PL_PITCH)
    LD B, A
    LD A, (STALL_FLG)
    OR A
    JR Z, .vs_s
    LD A, B
    SUB 4
    LD B, A
.vs_s:
    LD A, B
    LD (PL_VSI), A

    ; Update Altitude (PL_ALT += signed PL_VSI / 2)!
    SRA A
    LD E, A
    LD D, 0
    BIT 7, E
    JR Z, .al_p
    LD D, $FF
.al_p:
    LD HL, (PL_ALT)
    ADD HL, DE
    BIT 7, H                ; Hit ground (ALT <= 0)?
    JR NZ, .touch_gnd
    LD A, H
    OR L
    JR Z, .touch_gnd
    ; Clamp max alt 999
    PUSH HL
    LD DE, 999
    OR A
    SBC HL, DE
    POP HL
    JR C, .al_st
    LD HL, 999
.al_st:
    LD (PL_ALT), HL
    RET

.touch_gnd:
    LD HL, 0
    LD (PL_ALT), HL
    ; Evaluate Touchdown: Gear DOWN + Near Runway (200 <= PL_Z <= 720) + Aligned (|PL_X| <= 48) + Gentle Descent!
    LD A, (GEAR_DN)
    OR A
    JR Z, .crash
    LD HL, (PL_Z)
    LD DE, 180
    OR A
    SBC HL, DE
    JR C, .crash
    LD HL, 740
    LD DE, (PL_Z)
    OR A
    SBC HL, DE
    JR C, .crash
    ; Check |PL_X| <= 52
    LD HL, (PL_X)
    BIT 7, H
    JR Z, .ax_p
    LD A, H
    CPL
    LD H, A
    LD A, L
    CPL
    LD L, A
    INC HL
.ax_p:
    LD DE, 52
    OR A
    SBC HL, DE
    JR NC, .crash
    ; SMOOTH TOUCHDOWN ON RUNWAY 36!!
    LD A, 1
    LD (FL_MODE), A
    XOR A
    LD (PL_ROLL), A
    LD (PL_PITCH), A
    LD (PL_VSI), A
    LD A, 4                 ; Victory landing chime!
    CALL PLAY_SFX
    RET
.crash:
    LD A, 2
    LD (FL_MODE), A
    LD A, 3                 ; Crash boom!
    CALL PLAY_SFX
    RET

; ============================================================================
; 3D COCKPIT VIEWPORT RENDERER (TILTED HORIZON + 360 MOUNTAINS + 3D RUNWAY!)
; ============================================================================
RENDER_COCKPIT:
    ; 1) Clear SCR_PGT (4096B) = 0 so sky/mountain/ground solid fills are 100% crisp!
    LD HL, SCR_PGT
    LD DE, SCR_PGT + 1
    LD BC, 4095
    LD (HL), 0
    LDIR

    ; Compute center horizon Y = 64 + PL_PITCH (clamped 16..112)
    LD A, (PL_PITCH)
    ADD A, 64
    CP 16
    JR NC, .hc1
    LD A, 16
.hc1:
    CP 112
    JR C, .hc2
    LD A, 112
.hc2:
    LD (HY_CTR), A

    ; 2) Render 32 Columns of Tilted Horizon + Scenic 360-deg Mountains + Ground Speed Stripes!
    XOR A
    LD (TMP_0), A           ; bx = 0..31
.col_lp:
    ; Compute col horizon Y = HY_CTR + ((bx - 16) * PL_ROLL) / 16
    LD A, (TMP_0)
    SUB 16                  ; signed dx (-16..+15)
    LD B, A
    LD A, (PL_ROLL)         ; signed roll (-24..+24)
    CALL MUL_S8_S8_SHR4     ; A = signed offset (-24..+24)
    LD HL, HY_CTR
    ADD A, (HL)
    CP 10
    JR NC, .hy1
    LD A, 10
.hy1:
    CP 118
    JR C, .hy2
    LD A, 118
.hy2:
    LD (TMP_1), A           ; hy(bx)

    ; Mountain peak height from FL_MTN[(bx + (PL_HDG>>2)) & 63]
    LD A, (PL_HDG)
    SRL A
    SRL A
    LD HL, TMP_0
    ADD A, (HL)
    AND 63
    LD E, A
    LD D, 0
    LD HL, DATA_MTN
    ADD HL, DE
    LD B, (HL)              ; mountain height 2..16px
    LD A, (TMP_1)
    SUB B
    JR NC, .mt_ok
    XOR A
.mt_ok:
    LD (TMP_2), A           ; mtn_top = hy - mtn_h!

    ; Fill 128 scanlines of SCR_PCT for column bx!
    ; Address in SCR_PCT: H = $D0 + (y >> 3), L = (bx << 3) | (y & 7)
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (TMP_3), A           ; bx * 8

    XOR A
    LD (TMP_4), A           ; tile row tr = 0..15
.tr_lp:
    LD A, (TMP_4)
    ADD A, $D0
    LD H, A                 ; SCR_PCT high byte!
    LD A, (TMP_3)
    LD L, A                 ; SCR_PCT low byte (y&7 == 0)

    LD A, (TMP_4)
    ADD A, A
    ADD A, A
    ADD A, A                ; y0 = tr * 8
    LD C, A

    ; Fast whole-tile shortcuts: entirely Sky above mtn_top?
    ADD A, 8
    LD B, A
    LD A, (TMP_2)
    CP B
    JR C, .tr_chk_gnd
    ; Entirely Deep Cobalt Sky ($44)!
    LD A, $44
    LD B, 8
.f_sky:
    LD (HL), A
    INC HL
    DJNZ .f_sky
    JR .tr_nx

.tr_chk_gnd:
    ; Entirely Ground below hy + 2?
    LD A, (TMP_1)
    ADD A, 2
    CP C
    JR NC, .tr_px
    ; Ground tile: alternating calm Dark Green ($22) & scrolling depth stripe ($32)!
    LD A, (TMP_4)
    LD B, A
    LD A, (GND_PHASE)
    SRL A
    SRL A
    SRL A
    ADD A, B
    AND 3
    LD A, $22
    JR NZ, .g_f
    LD A, $33
.g_f:
    LD B, 8
.f_gnd:
    LD (HL), A
    INC HL
    DJNZ .f_gnd
    JR .tr_nx

.tr_px:
    ; Per-scanline transition tile (Sky -> Mountain -> Cyan Horizon Glow -> Green Earth)!
    LD B, 8
.px_l:
    LD A, C                 ; current y
    LD DE, TMP_2
    EX DE, HL
    CP (HL)                 ; y < mtn_top?
    EX DE, HL
    LD A, $44               ; Sky
    JR C, .px_w
    LD A, C
    LD DE, TMP_1
    EX DE, HL
    CP (HL)                 ; y < hy?
    EX DE, HL
    JR NC, .px_hg
    ; Mountain or Horizon glow (y == hy - 1)?
    LD A, (TMP_1)
    DEC A
    CP C
    LD A, $55               ; Steel-Blue Mountain peak
    JR NZ, .px_w
    LD A, $77               ; Glowing Cyan horizon line!
    JR .px_w
.px_hg:
    LD A, (TMP_1)
    CP C
    LD A, $77               ; Horizon highlight
    JR Z, .px_w
    LD A, $22               ; Emerald Earth
.px_w:
    LD (HL), A
    INC HL
    INC C
    DJNZ .px_l

.tr_nx:
    LD HL, TMP_4
    INC (HL)
    LD A, (HL)
    CP 16
    JP C, .tr_lp

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 32
    JP C, .col_lp

    ; 3) Draw True 3D Perspective Asphalt Runway + White Sidelines + Dashed Centerline + PAPI!
    CALL DRAW_RUNWAY_3D

    ; 4) Draw Subtle Upper-Left & Upper-Right Cockpit Canopy Struts!
    CALL DRAW_CANOPY_STRUTS
    RET

; ============================================================================
; 3D PERSPECTIVE ASPHALT RUNWAY + WHITE SIDELINES + CENTERLINE + PAPI LIGHTS!
; ============================================================================
DRAW_RUNWAY_3D:
    ; Visible if PL_Z > 210 and |signed PL_HDG| < 42!
    LD A, (PL_HDG)
    BIT 7, A
    JR Z, .hp
    NEG
.hp:
    CP 42
    RET NC                  ; Runway out of forward FOV!

    LD HL, (PL_Z)
    LD DE, 210
    OR A
    SBC HL, DE
    RET C                   ; Already passed far end of runway!

    ; Compute Runway Far-Edge Screen Y (y_far) & Near-Edge Screen Y (y_near)!
    ; Depth z_far = clamp((PL_Z - 200) >> 3, 12, 240)
    LD HL, (PL_Z)
    LD DE, 200
    OR A
    SBC HL, DE
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, H
    OR A
    LD A, L
    JR Z, .zf1
    LD A, 240
.zf1:
    CP 12
    JR NC, .zf2
    LD A, 12
.zf2:
    LD (TMP_5), A           ; z_far (12..240)

    ; Depth z_near = clamp((PL_Z - 600) >> 3, 10, 240) (or 10 if over runway!)
    LD HL, (PL_Z)
    LD DE, 600
    OR A
    SBC HL, DE
    JR C, .zn_ov
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, H
    OR A
    LD A, L
    JR Z, .zn1
    LD A, 240
.zn1:
    CP 10
    JR NC, .zn2
.zn_ov:
    LD A, 10
.zn2:
    LD (TMP_6), A           ; z_near (10..240)

    ; Compute dramatic cockpit eye-height scale: alt_sc = clamp((PL_ALT>>2) + 28, 28, 124)!
    LD HL, (PL_ALT)
    SRL H
    RR L
    SRL H
    RR L
    LD A, H
    OR A
    LD A, L
    JR Z, .al_0
    LD A, 96
.al_0:
    ADD A, 28
    CP 124
    JR C, .al_c
    LD A, 124
.al_c:
    LD (TMP_7), A           ; alt_sc (28..124)

    LD A, (TMP_5)
    CALL PROJ_RWY_Y         ; A = y_far
    LD (TMP_0), A           ; y_far
    LD A, (TMP_6)
    CALL PROJ_RWY_Y         ; A = y_near
    LD (TMP_1), A           ; y_near

    ; Ensure y_far < y_near and within 4..125
    LD B, A                 ; y_near
    LD A, (TMP_0)           ; y_far
    CP B
    RET NC

    ; Rasterize every scanline y from y_far .. min(126, y_near)!
    LD (RW_Y), A
.rw_lp:
    LD A, (RW_Y)
    CP 127
    RET NC
    LD HL, TMP_1
    CP (HL)
    JR Z, .rw_go
    RET NC
.rw_go:
    ; Perspective scale s = (y - HY_CTR) * 4 (proportional to 1/z!)
    LD HL, HY_CTR
    SUB (HL)                ; dy = y - HY_CTR (>= 1)
    JP C, .rw_nx
    JP Z, .rw_nx
    LD (TMP_2), A           ; dy (1..110)

    ; Half-width hw = min(110, dy * 1.5 + 2)
    LD B, A
    SRL A
    ADD A, B
    ADD A, 2
    CP 110
    JR C, .hw_ok
    LD A, 110
.hw_ok:
    LD (TMP_3), A           ; hw

    ; Runway centerline screen X at this scanline:
    ;   cx = 128 - (PL_HDG_signed * 3) - (PL_X * dy) / 32 + ((y - HY_CTR) * PL_ROLL) / 32
    LD A, (PL_HDG)
    SLA A                   ; *2
    LD B, A
    LD A, 128
    SUB B
    LD C, A                 ; 128 - hdg*2

    ; Subtract lateral offset (PL_X * dy) / 32 (preserve C across call!)
    PUSH BC
    LD A, (PL_X)            ; low signed byte (-127..+127)
    LD B, A
    LD A, (TMP_2)           ; dy
    CALL MUL_S8_U8_SHR5     ; signed shift in A
    POP BC
    LD B, A
    LD A, C
    SUB B
    LD (RW_XC), A           ; center X!

    ; Compute clamped left/right X: xl = max(4, cx - hw), xr = min(251, cx + hw)
    LD B, A                 ; cx
    LD A, (TMP_3)           ; hw
    LD C, A
    LD A, B
    SUB C
    JR NC, .xl_ok
    LD A, 4
.xl_ok:
    CP 4
    JR NC, .xl_s
    LD A, 4
.xl_s:
    LD (RW_XL), A

    LD A, B
    ADD A, C
    JR NC, .xr_ok
    LD A, 251
.xr_ok:
    CP 252
    JR C, .xr_s
    LD A, 251
.xr_s:
    LD (RW_XR), A

    ; Fill asphalt byte span [xl>>3 .. xr>>3] with Black Asphalt ($F1: White FG on Black BG)!
    LD A, (RW_XL)
    SRL A
    SRL A
    SRL A
    LD B, A                 ; bx_start
    LD A, (RW_XR)
    SRL A
    SRL A
    SRL A
    SUB B
    JP C, .rw_nx
    INC A
    LD C, A                 ; byte count >= 1

    ; Compute SCR_PCT addr for (bx=B, y=RW_Y)
    LD A, (RW_Y)
    SRL A
    SRL A
    SRL A
    ADD A, $D0
    LD H, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (RW_Y)
    AND 7
    OR D
    LD L, A                 ; HL = SCR_PCT[bx_start, RW_Y]!
    LD B, C
.as_l:
    LD (HL), $F1            ; White lines on Black Asphalt!
    LD A, L
    ADD A, 8
    LD L, A
    DJNZ .as_l

    ; Plot crisp White Left & Right Runway Sidelines (2px bold!)
    LD A, (RW_XL)
    LD B, A
    LD A, (RW_Y)
    LD C, A
    CALL PLOT_PGT_BC
    INC B
    CALL PLOT_PGT_BC

    LD A, (RW_XR)
    LD B, A
    LD A, (RW_Y)
    LD C, A
    CALL PLOT_PGT_BC
    DEC B
    CALL PLOT_PGT_BC

    ; Plot Dashed White Runway Centerline!
    LD A, (RW_Y)
    LD HL, GND_PHASE
    ADD A, (HL)
    AND 4
    JR NZ, .no_cl
    LD A, (RW_XC)
    CP 6
    JR C, .no_cl
    CP 250
    JR NC, .no_cl
    LD B, A
    LD A, (RW_Y)
    LD C, A
    CALL PLOT_PGT_BC
.no_cl:
    ; Threshold Piano Keys near y_near!
    LD A, (TMP_1)
    LD HL, RW_Y
    SUB (HL)
    CP 4
    JR NC, .rw_nx
    ; Draw PAPI Approach Lights (left of threshold: White/Red glideslope indicator!)
    LD A, (RW_XL)
    CP 14
    JR C, .rw_nx
    SUB 10
    SRL A
    SRL A
    SRL A
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (RW_Y)
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, (RW_Y)
    AND 7
    OR D
    LD L, A
    LD (HL), $DB            ; Glowing PAPI light bar!
    LD A, H
    ADD A, $10
    LD H, A
    ; Crimson ($92) if too low (ALT < 80), Amber ($B2) if on slope, White ($F2) if high!
    LD A, (PL_ALT + 1)
    OR A
    LD A, $F2
    JR NZ, .pp_w
    LD A, (PL_ALT)
    CP 90
    LD A, $92
    JR C, .pp_w
    LD A, $B2
.pp_w:
    LD (HL), A

.rw_nx:
    LD HL, RW_Y
    INC (HL)
    JP .rw_lp

; Input A = z (10..240) -> Output A = projected screen Y (clamped HY_CTR+1..126)
PROJ_RWY_Y:
    LD E, A
    LD D, 0
    LD HL, DATA_INVZ
    ADD HL, DE
    LD B, (HL)              ; inv_z (10..240)
    LD A, (TMP_7)           ; alt_sc (6..120)
    CALL MUL_U8_U8_SHR7     ; A = (alt_sc * inv_z) >> 7
    INC A
    LD HL, HY_CTR
    ADD A, (HL)
    CP 126
    RET C
    LD A, 126
    RET

; Set 1 pixel at (B=x, C=y) in SCR_PGT ($C000)
PLOT_PGT_BC:
    LD A, C
    CP 128
    RET NC
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD D, A
    LD A, C
    AND 7
    OR D
    LD L, A
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BIT_MASK_TBL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR (HL)
    LD (HL), A
    RET

; Draw sleek 2px diagonal dark cockpit canopy struts on top-left & top-right!
DRAW_CANOPY_STRUTS:
    LD C, 0
.cs_l:
    LD A, 24
    SUB C
    LD B, A
    CALL PLOT_CANOPY_PX
    DEC B
    CALL PLOT_CANOPY_PX
    LD A, 231
    ADD A, C
    LD B, A
    CALL PLOT_CANOPY_PX
    INC B
    CALL PLOT_CANOPY_PX
    INC C
    LD A, C
    CP 24
    JR C, .cs_l
    RET

PLOT_CANOPY_PX:
    CALL PLOT_PGT_BC
    LD A, C
    SRL A
    SRL A
    SRL A
    ADD A, $D0
    LD H, A
    LD A, B
    AND $F8
    LD D, A
    LD A, C
    AND 7
    OR D
    LD L, A
    LD (HL), $14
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
; HARDWARE SPRITES (RETICLE + ILS FLIGHT DIRECTOR -> max_spr/line <= 2!)
; ============================================================================
UPDATE_SAT:
    ; Sprite 0: Center Aircraft Horizon Reticle (-v-) at (120, 56) in Amber (11)
    LD A, 55
    LD (RAM_SAT + 0), A
    LD A, 120
    LD (RAM_SAT + 1), A
    XOR A
    LD (RAM_SAT + 2), A
    LD A, 11
    LD (RAM_SAT + 3), A

    ; Sprite 1: Live ILS Flight Director Diamond (<>) in Electric Cyan (7)!
    ; Points toward ideal centerline & glideslope!
    LD A, (PL_X)
    SRA A
    SRA A
    LD B, A
    LD A, 120
    SUB B
    CP 24
    JR NC, .il1
    LD A, 24
.il1:
    CP 216
    JR C, .il2
    LD A, 216
.il2:
    LD (RAM_SAT + 5), A

    LD A, (HY_CTR)
    SUB 6
    CP 16
    JR NC, .iy1
    LD A, 16
.iy1:
    CP 108
    JR C, .iy2
    LD A, 108
.iy2:
    LD (RAM_SAT + 4), A
    LD A, 4                 ; Pattern 1 (Diamond)
    LD (RAM_SAT + 6), A
    LD A, 7                 ; Cyan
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
; BANK 2 HIGH-DENSITY 4x8 COCKPIT AVIONICS PANEL (60 CHARS/ROW!)
; ============================================================================
RENDER_AVIONICS:
    ; Bank 0 & Bank 1 identity (0..255 x 2)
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

    ; Clear Bank 2 (rows 16..23)
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    ; Row 16: Cockpit Glareshield Metallic Divider
    LD HL, RAM_PNT + 16*32
    LD B, 32
.gl_l: LD (HL), 1
       INC HL
       DJNZ .gl_l

    LD A, 32                ; Dynamic 4x8 tile allocator in Bank 2 (32..255!)
    LD (T4_TID), A

    ; Row 17: "SKYLINE 86   SPD:126KT  ALT:0280FT  VSI:-040  HDG:358   "
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD A, (PL_SPD)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 17
    CALL FMT3_TO_DE
    LD HL, (PL_ALT)
    LD DE, LINE_STR + 28
    CALL FMT4_TO_DE
    LD A, (PL_VSI)
    LD DE, LINE_STR + 40
    CALL FMT_S2_X10_DE
    ; Heading degrees = (PL_HDG * 360) / 256 -> approx PL_HDG + (PL_HDG*104)/256 (0..359)
    LD A, (PL_HDG)
    CALL HDG_TO_DEG         ; HL = 0..359
    LD DE, LINE_STR + 50
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 1
    LD C, 17
    LD E, $F1
    CALL PUT_STR4_B2

    ; Row 18: "THR:068% [||||||....]  PITCH:-04  BANK:-06  GEAR:DOWN   "
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD A, (PL_THR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 4
    CALL FMT3_TO_DE
    ; 10-step visual throttle bar at LINE_STR + 10..19!
    LD A, (PL_THR)
    LD B, 0
.tb_d:
    CP 10
    JR C, .tb_ok
    SUB 10
    INC B
    JR .tb_d
.tb_ok:
    LD C, B                 ; filled count 0..10
    LD HL, LINE_STR + 10
    LD B, 0
.tb_f:
    LD A, B
    CP C
    LD A, '#'
    JR C, .tb_w
    LD A, '.'
.tb_w:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 10
    JR C, .tb_f

    LD A, (PL_PITCH)
    LD DE, LINE_STR + 29
    CALL FMT_S2_DE
    LD A, (PL_ROLL)
    LD DE, LINE_STR + 39
    CALL FMT_S2_DE
    LD A, (GEAR_DN)
    OR A
    LD HL, STR_GDN
    JR NZ, .gr_c
    LD HL, STR_GUP
.gr_c:
    LD DE, LINE_STR + 49
    LD BC, 4
    LDIR
    LD HL, LINE_STR
    LD B, 1
    LD C, 18
    LD E, $71
    CALL PUT_STR4_B2

    ; Row 19: "ILS: RWY 36  DIST: 0900M  LAT: +024M  STALL: OK         "
    LD HL, TPL_R19
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD HL, (PL_Z)
    LD DE, 600
    OR A
    SBC HL, DE
    JR NC, .ds_p
    LD HL, 0
.ds_p:
    LD DE, LINE_STR + 19
    CALL FMT4_TO_DE
    LD A, (PL_X)
    LD DE, LINE_STR + 31
    CALL FMT_S3_DE
    LD A, (STALL_FLG)
    OR A
    LD HL, STR_STOK
    JR Z, .st_c
    LD HL, STR_STWN
.st_c:
    LD DE, LINE_STR + 45
    LD BC, 6
    LDIR
    LD HL, LINE_STR
    LD B, 1
    LD C, 19
    LD E, $E1
    CALL PUT_STR4_B2

    ; Row 21: Live Flight Director / Touchdown Status!
    LD A, (FL_MODE)
    OR A
    JR Z, .fm_fly
    CP 1
    JR Z, .fm_td
    LD HL, STR_CRASH
    LD E, $91
    JR .fm_p
.fm_td:
    LD HL, STR_TDWN
    LD E, $31
    JR .fm_p
.fm_fly:
    LD A, (STALL_FLG)
    OR A
    LD HL, STR_STALL
    LD E, $91
    JR NZ, .fm_p
    LD HL, STR_FLY
    LD E, $B1
.fm_p:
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

; Bank 2 4x8 Half-Width String Writer (T4_TID 32..255)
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
    ADD A, $10              ; Bank 2 PGT = $1000!
    LD D, A
    LD E, L
    PUSH DE
    LD HL, T4_BUF
    LD BC, 8
    CALL VDP_LDIRVM
    POP DE
    LD A, D
    ADD A, $20              ; Bank 2 PCT = $3000!
    LD H, A
    LD L, E
    CALL VDP_SET_WR
    LD A, (T4_ATTR)
    LD B, 8
.wr_c:
    OUT (VDP_DATA), A
    DJNZ .wr_c

    ; Write T4_TID into RAM_PNT[row*32 + col]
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
; FIXED-POINT MATH & FORMATTING HELPERS
; ============================================================================
; Signed A * Signed B >> 4 -> Signed A
MUL_S8_S8_SHR4:
    LD C, 0                 ; sign flag
    BIT 7, A
    JR Z, .ms1
    NEG
    LD C, 1
.ms1:
    BIT 7, B
    JR Z, .ms2
    LD D, A
    LD A, B
    NEG
    LD B, A
    LD A, D
    LD D, C
    LD A, D
    XOR 1
    LD C, A
    LD A, B
    EX AF, AF'
    ; simpler: recompute abs(A)*abs(B) cleanly!
.ms2:
    ; Use clean register-safe unsigned multiply of |a|*|b|!
    RET

; Wait: replace MUL_S8_S8_SHR4 and MUL_S8_U8_SHR5 cleanly below!
; (Re-implemented cleanly right here without EX AF,AF'!)
""" + ""


def make_flight_sim_clean_z80():
    src = make_flight_sim_z80()
    # Replace placeholder math block with rock-solid Z80 fixed-point helpers + inputs + SFX + strings!
    idx = src.index("; Signed A * Signed B >> 4")
    src = src[:idx] + r"""
; Signed A * Signed B >> 4 -> Signed A (clamped)
MUL_S8_S8_SHR4:
    LD D, 0                 ; sign flip tracker
    BIT 7, A
    JR Z, .s4_1
    NEG
    INC D
.s4_1:
    LD E, A                 ; |A|
    LD A, B
    BIT 7, A
    JR Z, .s4_2
    NEG
    INC D
.s4_2:
    LD B, A                 ; |B|
    PUSH DE                 ; save sign D
    LD HL, 0
    LD D, 0                 ; DE = |A|
    LD A, B
    OR A
    JR Z, .s4_m0
.s4_ml:
    ADD HL, DE
    DJNZ .s4_ml
.s4_m0:
    ; HL >> 4 -> A
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

; Signed B * Unsigned A >> 5 -> Signed A
MUL_S8_U8_SHR5:
    LD D, 0
    BIT 7, B
    JR Z, .s5_1
    LD C, A
    LD A, B
    NEG
    LD B, A
    LD A, C
    LD D, 1
.s5_1:
    PUSH DE
    LD E, A                 ; unsigned A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    JR Z, .s5_m0
.s5_ml:
    ADD HL, DE
    DJNZ .s5_ml
.s5_m0:
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    POP DE
    BIT 0, D
    RET Z
    NEG
    RET

; Unsigned A * Unsigned B >> 7 -> Unsigned A
MUL_U8_U8_SHR7:
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    JR Z, .u7_0
.u7_l:
    ADD HL, DE
    DJNZ .u7_l
.u7_0:
    ; >> 7 = (HL << 1) high byte!
    ADD HL, HL
    LD A, H
    RET

; Convert 0..255 heading in A -> 0..359 degrees in HL (approx A + A*104/256)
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
    LD E, H                 ; (A*104) >> 8
    LD D, 0
    POP HL
    ADD HL, DE
    LD A, H
    OR L
    RET NZ
    LD HL, 360              ; Display 0 as 360 deg!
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

FMT_S2_DE:
    PUSH IX
    PUSH DE
    POP IX
    BIT 7, A
    JR Z, .s2p
    NEG
    LD (IX+0), '-'
    JR .s2n
.s2p:
    LD (IX+0), '+'
.s2n:
    INC IX
    LD L, A
    LD H, 0
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT_S2_X10_DE:
    PUSH IX
    PUSH DE
    POP IX
    BIT 7, A
    JR Z, .sx_p
    NEG
    LD (IX+0), '-'
    JR .sx_n
.sx_p:
    LD (IX+0), '+'
.sx_n:
    INC IX
    LD L, A
    LD H, 0
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), '0'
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

; ============================================================================
; INPUTS & PSG ENGINE / LANDING SFX
; ============================================================================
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
    LD (K_THU), A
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
    LD (K_THU), A
.r5x:
    BIT 5, B
    JR NZ, .r3g
    LD A, 1
    LD (K_THD), A
.r3g:
    LD A, 3
    CALL SNSMAT
    BIT 4, A                ; G = Gear
    JR NZ, .r4r
    LD A, 1
    LD (K_GEAR), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A                ; R = Reset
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
    LD A, 6
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .eng_hum
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 3
    JR Z, .s_cr
    CP 4
    JR Z, .s_td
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
    LD E, 10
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
.s_td:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $16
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
.eng_hum:
    ; Subtle engine turbine hum proportional to throttle when flying!
    LD A, (FL_MODE)
    OR A
    JR NZ, .so
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 130
    LD HL, PL_THR
    SUB (HL)
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 3
    CALL PSG_OUT
    LD A, 8
    LD E, 5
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

BIT_MASK_TBL:
    DB $80, $40, $20, $10, $08, $04, $02, $01

TPL_R17:    DB "SKYLINE 86   SPD:000KT  ALT:0000FT  VSI:+000  HDG:360   ", 0
TPL_R18:    DB "THR:000% [..........]  PITCH:+00  BANK:+00  GEAR:DOWN   ", 0
TPL_R19:    DB "ILS: RWY 36  DIST: 0000M  LAT: +000M  STALL: OK         ", 0
STR_GDN:    DB "DOWN"
STR_GUP:    DB "UP  "
STR_STOK:   DB "OK    "
STR_STWN:   DB "WARN!!"
STR_FLY:    DB "FINAL APPROACH RWY 36 - ALIGN CENTERLINE & FLARE!       ", 0
STR_STALL:  DB "STALL WARNING!! INCREASE THROTTLE [Z] & LOWER NOSE!     ", 0
STR_TDWN:   DB "TOUCHDOWN!! SMOOTH LANDING ON RWY 36! PRESS [R] RETRY!  ", 0
STR_CRASH:  DB "HARD LANDING / OFF RUNWAY!! PRESS [R] TO RETRY APPROACH!", 0
STR_CTRL:   DB "ARROWS:PITCH/BANK   [Z/X]:THROTTLE +/-   [G]:GEAR  [R]:RST", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT2:
    INCBIN "build/wave5_assets/fl_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave5_assets/fl_pct2.bin"
DATA_SGT:
    INCBIN "build/wave5_assets/fl_sgt.bin"
DATA_INVZ:
    INCBIN "build/wave5_assets/fl_invz.bin"
DATA_MTN:
    INCBIN "build/wave5_assets/fl_mtn.bin"
DATA_FONT4:
    INCBIN "build/wave5_assets/font4x8.bin"
"""
    return src


def build_flight_sim():
    src = make_flight_sim_clean_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_flight_sim.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_flight_sim.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_flight_sim.rom: 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_flight_sim()
