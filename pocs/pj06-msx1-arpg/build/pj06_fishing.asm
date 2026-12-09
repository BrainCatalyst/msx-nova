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
; RAM MEMORY MAP ($C000..$C7FF) — LAKE ANGLER FISHING ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Lake View, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
F_STATE     EQU $C502       ; 0=DOCK, 1=CAST_GAUGE, 2=WAITING, 3=BITE!, 4=REEL_FIGHT!
ANG_X       EQU $C503       ; Angler pixel X on dock (52..196)
CAST_PWR    EQU $C504       ; 0..100
CAST_DIR    EQU $C505       ; 0=up, 1=down
BOB_X       EQU $C506       ; Bobber pixel X
BOB_Y       EQU $C507       ; Bobber pixel Y (40..118)
HOOK_IDX    EQU $C508       ; Which fish (0..2) bit!
BITE_TMR    EQU $C509       ; Window to press [Z] on bite!
TENSION     EQU $C50A       ; Line tension 0..100 (>=100 SNAPS LINE!)
THRASH_TMR  EQU $C50B       ; >0 -> fish is thrashing (stop reeling!)
CAUGHT_CNT  EQU $C50C
BEST_CM     EQU $C50D       ; Largest fish landed (cm)
SCORE       EQU $C50E       ; 2B

; 2 Swimming Fish Shadows (8B each at $C510..$C51F -> Angler+Bobber+2Fish = 4 sprites MAX!):
;   +0: x, +1: y, +2: vx(signed), +3: species(0=Trout, 1=Bass, 2=GiantPike),
;   +4: cm_size, +5: color, +6: base_y, +7: pad
FISH_TBL    EQU $C510

MSG_ID      EQU $C524
BG_READY    EQU $C525
HUD_DIRTY   EQU $C526       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C527
HUD_JOB_OFF EQU $C528       ; 2B

SFX_TMR     EQU $C52A
SFX_TYPE    EQU $C52B

K_L         EQU $C52C
K_R         EQU $C52D
K_ACT       EQU $C52E       ; Z / SPACE
K_RST       EQU $C52F       ; R
OLD_ACT     EQU $C530
OLD_RST     EQU $C531

LINE_STR    EQU $C560       ; 64B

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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    LD A, $47
    LD (RNG_SEED), A
    CALL INIT_LAKE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 20B OTIR (~450T)
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T — boot only!)
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL FISH_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET

INIT_CONSOLE_STATIC:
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

    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT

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

STREAM_STR4_BOOT:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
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
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l

; ============================================================================
; INIT LAKE & SWIMMING FISH SHADOWS
; ============================================================================
INIT_LAKE:
    LD HL, DATA_LAKE
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    XOR A
    LD (F_STATE), A
    LD (CAST_PWR), A
    LD (CAST_DIR), A
    LD (TENSION), A
    LD (THRASH_TMR), A
    LD (CAUGHT_CNT), A
    LD (BEST_CM), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (SCORE), HL

    LD A, 120
    LD (ANG_X), A
    LD (BOB_X), A
    LD A, 40
    LD (BOB_Y), A

    LD HL, INIT_FISH
    LD DE, FISH_TBL
    LD BC, 16
    LDIR

    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; ============================================================================
; CAST / BITE / LINE-TENSION FISHING ENGINE
; ============================================================================
FISH_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .fu_sw
    JP INIT_LAKE

.fu_sw:
    ; Always swim the 2 underwater lake fish smoothly!
    CALL SWIM_FISH

    LD A, (F_STATE)
    OR A
    JP Z, .st_dock
    CP 1
    JP Z, .st_gauge
    CP 2
    JP Z, .st_wait
    CP 3
    JP Z, .st_bite
    JP .st_reel

    ; --- STATE 0: WALK ALONG WOODEN DOCK & PREPARE CAST ---
.st_dock:
    LD A, (K_L)
    OR A
    JR Z, .dk_r
    LD A, (ANG_X)
    CP 54
    JR C, .dk_a
    DEC A
    DEC A
    LD (ANG_X), A
    JR .dk_a
.dk_r:
    LD A, (K_R)
    OR A
    JR Z, .dk_a
    LD A, (ANG_X)
    CP 194
    JR NC, .dk_a
    INC A
    INC A
    LD (ANG_X), A
.dk_a:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (F_STATE), A
    LD A, 15
    LD (CAST_PWR), A
    XOR A
    LD (CAST_DIR), A
    LD A, 1                 ; "CAST GAUGE MOVING!! PRESS [Z] TO CAST BOBBER!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

    ; --- STATE 1: SWINGING CAST POWER GAUGE ---
.st_gauge:
    LD A, (CAST_DIR)
    OR A
    JR NZ, .cg_dn
    LD A, (CAST_PWR)
    ADD A, 4
    CP 98
    JR C, .cg_s
    LD A, 1
    LD (CAST_DIR), A
    LD A, 96
    JR .cg_s
.cg_dn:
    LD A, (CAST_PWR)
    SUB 4
    CP 12
    JR NC, .cg_s
    XOR A
    LD (CAST_DIR), A
    LD A, 12
.cg_s:
    LD (CAST_PWR), A
    LD A, (V_FRAME)
    AND 3
    JR NZ, .cg_k
    LD HL, HUD_DIRTY
    SET 1, (HL)
.cg_k:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    ; LAUNCH BOBBER INTO LAKE! BOB_Y = 50 + (CAST_PWR * 5 / 8) -> 57..110px!
    LD A, (ANG_X)
    ADD A, 4
    LD (BOB_X), A
    LD A, (CAST_PWR)
    SRL A                   ; /2 (0..48)
    LD B, A
    SRL A                   ; /4 (0..24)
    SRL A                   ; /8 (0..12)
    ADD A, B                ; *5/8 (0..60)
    ADD A, 52
    LD (BOB_Y), A
    LD A, 2
    LD (F_STATE), A
    LD A, 2                 ; "SPLASH!! WAIT FOR A FISH TO SPOT & BITE YOUR BOBBER!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
    RET

    ; --- STATE 2: WAITING FOR BITE (Fish actively drawn to nearby bobber!) ---
.st_wait:
    ; Allow slow jigging/reeling in with [Z] tap or wait for strike!
    LD A, (K_ACT)
    OR A
    JR Z, .wt_chk
    LD A, (V_FRAME)
    AND 3
    JR NZ, .wt_chk
    LD A, (BOB_Y)
    DEC A
    LD (BOB_Y), A
    CP 44
    JR NC, .wt_chk
    ; Reeled all the way back to dock without catch
    XOR A
    LD (F_STATE), A
    LD A, 0
    CALL SET_MSG_A
    RET

.wt_chk:
    ; Check if either Fish 0 or Fish 1 is within 14px of Bobber!
    LD IX, FISH_TBL
    LD B, 0
.wc_l:
    LD A, (IX+0)
    LD HL, BOB_X
    SUB (HL)
    BIT 7, A
    JR Z, .wx_p
    NEG
.wx_p:
    CP 16
    JR NC, .wc_n
    LD A, (IX+1)
    LD HL, BOB_Y
    SUB (HL)
    BIT 7, A
    JR Z, .wy_p
    NEG
.wy_p:
    CP 14
    JR C, .got_bite
.wc_n:
    LD DE, 8
    ADD IX, DE
    INC B
    LD A, B
    CP 2
    JR C, .wc_l
    RET

.got_bite:
    LD A, B
    LD (HOOK_IDX), A
    LD A, 3
    LD (F_STATE), A
    LD A, 48                ; 0.8s reflex hook window!
    LD (BITE_TMR), A
    LD A, 3                 ; "BITE!! BITE!! PRESS [Z/SPACE] NOW TO SET THE HOOK!!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

    ; --- STATE 3: BITE! SET THE HOOK WINDOW! ---
.st_bite:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR NZ, .hooked
    LD HL, BITE_TMR
    DEC (HL)
    RET NZ
    ; Missed the bite! Back to waiting
    LD A, 2
    LD (F_STATE), A
    LD A, 2
    CALL SET_MSG_A
    RET

.hooked:
    LD A, 4                 ; REEL TENSION BATTLE!!
    LD (F_STATE), A
    LD A, 25
    LD (TENSION), A
    XOR A
    LD (THRASH_TMR), A
    LD A, 4                 ; "FISH ON!! HOLD [Z] TO REEL — EASE OFF WHEN THRASHING!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 2
    CALL PLAY_SFX
    RET

    ; --- STATE 4: LINE-TENSION REEL BATTLE! ---
.st_reel:
    ; Fish periodically thrashes (red alert! stop reeling briefly!)
    LD A, (THRASH_TMR)
    OR A
    JR Z, .rl_roll
    DEC A
    LD (THRASH_TMR), A
    JR .rl_inp
.rl_roll:
    CALL NEXT_RNG
    AND 63
    CP 2
    JR NZ, .rl_inp
    LD A, 28
    LD (THRASH_TMR), A
    LD A, 5                 ; "FISH THRASHING!! EASE OFF [Z] OR THE LINE SNAPS!!"
    CALL SET_MSG_A

.rl_inp:
    LD A, (K_ACT)
    OR A
    JR Z, .rl_ease
    ; REELING IN! Pull bobber/fish North toward dock (Y=42)!
    LD A, (V_FRAME)
    AND 1
    JR NZ, .rl_ten
    LD HL, BOB_Y
    DEC (HL)
.rl_ten:
    ; Tension increases faster (+3/f) if fish is thrashing, else +1/f!
    LD A, (THRASH_TMR)
    OR A
    LD B, 1
    JR Z, .rt_a
    LD B, 3
.rt_a:
    LD A, (TENSION)
    ADD A, B
    CP 98
    JR C, .rt_s
    ; LINE SNAPPED!!
    XOR A
    LD (F_STATE), A
    LD (TENSION), A
    LD A, 6                 ; "LINE SNAPPED!! TOO MUCH TENSION! CAST AGAIN!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 3
    CALL PLAY_SFX
    RET
.rt_s:
    LD (TENSION), A
    JR .rl_sync

.rl_ease:
    ; Easing off -> tension drops cleanly (-2/f), fish drifts slightly deeper every 6f
    LD A, (TENSION)
    SUB 2
    JR NC, .re_s
    XOR A
.re_s:
    LD (TENSION), A
    LD A, (V_FRAME)
    AND 7
    JR NZ, .rl_sync
    LD A, (BOB_Y)
    CP 112
    JR NC, .rl_sync
    INC A
    LD (BOB_Y), A

.rl_sync:
    ; Keep hooked fish attached to Bobber!
    LD A, (HOOK_IDX)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, FISH_TBL
    ADD IX, DE
    LD A, (BOB_X)
    LD (IX+0), A
    LD A, (BOB_Y)
    LD (IX+1), A

    LD A, (V_FRAME)
    AND 3
    JR NZ, .chk_land
    LD HL, HUD_DIRTY
    SET 1, (HL)

.chk_land:
    LD A, (BOB_Y)
    CP 45
    RET NC
    ; LANDED THE FISH!!
    LD HL, CAUGHT_CNT
    INC (HL)
    ; Award size (cm) & Score based on hooked fish!
    LD A, (IX+4)            ; cm size
    LD HL, BEST_CM
    CP (HL)
    JR C, .sc_aw
    LD (HL), A
.sc_aw:
    LD A, (IX+3)            ; species 0=100, 1=250, 2=600
    OR A
    LD DE, 100
    JR Z, .sc_p
    CP 1
    LD DE, 250
    JR Z, .sc_p
    LD DE, 600
.sc_p:
    LD HL, (SCORE)
    ADD HL, DE
    LD (SCORE), HL
    ; Respawn caught fish back in its lake zone!
    LD A, (IX+6)
    LD (IX+1), A
    CALL NEXT_RNG
    AND 127
    ADD A, 48
    LD (IX+0), A
    XOR A
    LD (F_STATE), A
    LD (TENSION), A
    LD A, 7                 ; "BIG CATCH LANDED!! CHECK YOUR TROPHY RECORD!!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX
    RET

; Swim 2 Underwater Lake Fish Shadows (actively approach bobber when F_STATE == 2!)
SWIM_FISH:
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD IX, FISH_TBL
    LD B, 2
.sf_l:
    LD A, (F_STATE)
    CP 4                    ; If hooked, skip free swimming for hooked fish!
    JR NZ, .sf_mv
    LD A, 2
    SUB B                   ; current idx (0 or 1)
    LD HL, HOOK_IDX
    CP (HL)
    JR Z, .sf_nx
.sf_mv:
    ; If Bobber is in water (F_STATE == 2) and within 36px vertically -> steer toward Bobber!
    LD A, (F_STATE)
    CP 2
    JR NZ, .sf_pat
    LD A, (IX+1)
    LD HL, BOB_Y
    SUB (HL)
    BIT 7, A
    JR Z, .dy_p
    NEG
.dy_p:
    CP 36
    JR NC, .sf_pat
    ; Steer X & Y toward Bobber!
    LD A, (IX+0)
    LD HL, BOB_X
    CP (HL)
    JR Z, .st_fy
    JR C, .fx_r
    DEC (IX+0)
    JR .st_fy
.fx_r:
    INC (IX+0)
.st_fy:
    LD A, (IX+1)
    LD HL, BOB_Y
    CP (HL)
    JR Z, .sf_nx
    JR C, .fy_d
    DEC (IX+1)
    JR .sf_nx
.fy_d:
    INC (IX+1)
    JR .sf_nx

.sf_pat:
    LD A, (IX+0)
    ADD A, (IX+2)
    CP 20
    JR C, .sf_flp
    CP 224
    JR NC, .sf_flp
    LD (IX+0), A
    JR .sf_nx
.sf_flp:
    LD A, (IX+2)
    NEG
    LD (IX+2), A
.sf_nx:
    LD DE, 8
    ADD IX, DE
    DJNZ .sf_l
    RET

; ============================================================================
; HARDWARE SPRITES (Angler + Bobber/Bite! + 2 Lake Fish Shadows = STRICTLY 4!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Angler on Wooden Dock (Row 3 -> Y=24)
    LD (IY+0), 22
    LD A, (ANG_X)
    LD (IY+1), A
    LD (IY+2), 0            ; pat 0 = Angler w/ Rod
    LD (IY+3), 15           ; Crisp White!

    ; Sprite 1: Red/White Bobber Float (or Flashing "!" on Bite!)
    LD A, (F_STATE)
    CP 2
    JR NC, .sh_bob
    LD (IY+4), 208          ; Hidden offscreen while on dock
    JR .sh_fish
.sh_bob:
    LD A, (BOB_Y)
    ; Bobber dips rapidly when BITE (state 3) or thrashing!
    LD B, A
    LD A, (F_STATE)
    CP 3
    JR NZ, .nb_b
    LD A, (V_FRAME)
    AND 4
    ADD A, B
    LD B, A
.nb_b:
    LD (IY+4), B
    LD A, (BOB_X)
    LD (IY+5), A
    LD A, (F_STATE)
    CP 3
    LD A, 4                 ; pat 4 = Red Bobber
    JR NZ, .bp_s
    LD A, 12                ; pat 12 = "!" BITE ALERT!!
.bp_s:
    LD (IY+6), A
    LD A, (F_STATE)
    CP 3
    LD A, 8                 ; Bright Red Bobber
    JR NZ, .bc_s
    LD A, 11                ; Flashing Gold "!"
.bc_s:
    LD (IY+7), A

.sh_fish:
    ; Sprite 2: Shallow/Mid Bass Shadow
    LD A, (FISH_TBL + 1)
    LD (IY+8), A
    LD A, (FISH_TBL + 0)
    LD (IY+9), A
    LD (IY+10), 8           ; pat 8 = Fish Shadow
    LD A, (FISH_TBL + 5)
    LD (IY+11), A

    ; Sprite 3: Deep Giant Golden Koi / Pike Shadow
    LD A, (FISH_TBL + 9)
    LD (IY+12), A
    LD A, (FISH_TBL + 8)
    LD (IY+13), A
    LD (IY+14), 8
    LD A, (FISH_TBL + 13)
    LD (IY+15), A

    LD (IY+16), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, FS_R17
    BIT 1, (HL)
    JP NZ, FS_R18
    BIT 2, (HL)
    JP NZ, FS_R20L
    BIT 3, (HL)
    JP NZ, FS_R20R
    RET

; Row 17 Dynamic: "FISH:00 BEST:00CM SCR:00000     "
FS_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (CAUGHT_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 5
    CALL FMT2_TO_DE
    LD A, (BEST_CM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 13
    CALL FMT2_TO_DE
    LD HL, (SCORE)
    LD DE, LINE_STR + 22
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic: Shows CAST POWER during gauge OR LINE TENSION during reel fight!
;   "GAUGE:00% [..........] READY    "
FS_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (F_STATE)
    CP 4
    JR Z, .r18_t
    LD A, (CAST_PWR)
    JR .r18_f
.r18_t:
    LD A, (TENSION)
.r18_f:
    PUSH AF
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 6
    CALL FMT2_TO_DE
    POP AF
    LD B, 0
.gb_d:
    CP 10
    JR C, .gb_o
    SUB 10
    INC B
    JR .gb_d
.gb_o:
    LD A, B
    OR A
    JR Z, .gb_go
    LD HL, LINE_STR + 11
.gb_f:
    LD (HL), '#'
    INC HL
    DJNZ .gb_f
.gb_go:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

FS_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

FS_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

GET_MSG_HL:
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
    RET

PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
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
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.pk_r:
    LD A, (DE)
    OR (HL)
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
    RET

NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 31
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
    RET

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
    LD BC, 3
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_ACT), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 7, B
     JR NZ, .r3
     LD A, 1
     LD (K_R), A
.r3:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r4
    LD A, 1
    LD (K_ACT), A
.r4:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 8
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
    CP 4
    JR Z, .s_win
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $24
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
.s_win:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $14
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

; 2 Lake Fish (8B each: x, y, vx, species, cm_size, color, base_y, pad)
INIT_FISH:
    DB 110,  72, 1, 1, 48,  1,  72, 0   ; Mid-Lake Big Bass (Dark shadow, 48cm!)
    DB 150, 104, -1 & $FF, 2, 82, 11, 104, 0 ; Deep Golden Koi / Pike (82cm!)

STR_R17_STATIC: DB "ANGLER  FISH:00 BEST:00CM SCR:00000                     ", 0
STR_R18_STATIC: DB "LINE  : GAUGE:00% [..........] LAKE                     ", 0
TPL_R17_DYN:    DB "FISH:00 BEST:00CM SCR:00000     ", 0
TPL_R18_DYN:    DB "GAUGE:00% [..........] LAKE     ", 0
STR_CTRL:       DB "L/R:DOCK WALK  [Z/SPC]:CAST/HOOK/REEL  [R]:NEW SESSION  ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:            DB "WALK DOCK & PRESS [Z] TO CAST TOWARD SWIMMING FISH!     ", 0
M_1:            DB "CAST POWER MOVING!! PRESS [Z/SPACE] TO CAST BOBBER!     ", 0
M_2:            DB "SPLASH!! WAIT FOR A LAKE FISH TO SPOT & BITE!           ", 0
M_3:            DB "BITE!! BITE!! PRESS [Z/SPACE] NOW TO SET THE HOOK!!     ", 0
M_4:            DB "FISH ON!! HOLD [Z] TO REEL — WATCH LINE TENSION!        ", 0
M_5:            DB "THRASHING!! EASE OFF [Z] OR YOUR LINE WILL SNAP!!       ", 0
M_6:            DB "LINE SNAPPED!! TOO MUCH TENSION! CAST AGAIN!            ", 0
M_7:            DB "BIG CATCH LANDED!! TROPHY RECORD UPDATED!! CAST AGAIN!  ", 0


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
    INCBIN "build/wave10_assets/fs_pgt.bin"
DATA_PCT:
    INCBIN "build/wave10_assets/fs_pct.bin"
DATA_PGT2:
    INCBIN "build/wave10_assets/fs_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave10_assets/fs_pct2.bin"
DATA_SGT:
    INCBIN "build/wave10_assets/fs_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave10_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave10_assets/font4x8_r.bin"
DATA_LAKE:
    INCBIN "build/wave10_assets/fs_lake.bin"
