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
CITY_MAP    EQU $C300       ; 500B ($C300..$C4F3): 25x20 tiles!

V_FRAME     EQU $C500
CUR_X       EQU $C502       ; 0..24
CUR_Y       EQU $C503       ; 0..19
SEL_TOOL    EQU $C504       ; 0=RES, 1=COM, 2=IND, 3=ROD, 4=PWR, 5=PRK, 6=DOZ
CITY_FUNDS  EQU $C506       ; 2B ($0000..$9999)
CITY_POP    EQU $C508       ; 2B (Population)
CITY_YEAR   EQU $C50A       ; 2B (1986..)
CITY_MONTH  EQU $C50C       ; 0..11
SIM_SUB     EQU $C50D       ; frames until next sim month (20 frames/month)
TAX_RATE    EQU $C50E       ; 5..12 (%)
PWR_OK      EQU $C50F       ; 1=sufficient power
PWR_CNT     EQU $C510       ; # of power plants
PWR_CAP     EQU $C511       ; PWR_CNT * 24 (clamped 99)
ZONE_CNT    EQU $C512       ; total R/C/I zones
RES_CNT     EQU $C513
COM_CNT     EQU $C514
IND_CNT     EQU $C515
PRK_CNT     EQU $C516
DEM_R       EQU $C517       ; 1..5 pips
DEM_C       EQU $C518       ; 1..5 pips
DEM_I       EQU $C519       ; 1..5 pips
TICKER_ID   EQU $C51A       ; 0..5 news message
G_DIRTY     EQU $C51B
REP_TMR     EQU $C51C
EST_TAX     EQU $C51E       ; 2B estimated annual tax

SFX_TMR     EQU $C520
SFX_TYPE    EQU $C521

K_L         EQU $C530
K_R         EQU $C531
K_U         EQU $C532
K_D         EQU $C533
K_A         EQU $C534       ; SPACE / Z (Build)
K_B         EQU $C535       ; X (Cycle Tool)
K_T         EQU $C536       ; T (Cycle Tax Rate 5..12%)
K_RKEY      EQU $C537       ; R (New City)
K_1         EQU $C538
K_2         EQU $C539
K_3         EQU $C53A
K_4         EQU $C53B
K_5         EQU $C53C
K_6         EQU $C53D
K_7         EQU $C53E
OLD_A       EQU $C540
OLD_B       EQU $C541
OLD_T       EQU $C542
OLD_R       EQU $C543

TMP_0       EQU $C550
TMP_1       EQU $C551
TMP_2       EQU $C552
T4_BANK     EQU $C554
T4_TID      EQU $C555
T4_COL      EQU $C556
T4_ROW      EQU $C557
T4_ATTR     EQU $C558
T4_BUF      EQU $C560       ; 8B tile scratch
LINE_STR    EQU $C570       ; 64B formatted string buffer

; Tile Constants (0..25 loaded to all 3 banks; 32..255 dynamic 4x8 HD font!)
T_GRASS     EQU 1
T_TREE      EQU 2
T_WATER     EQU 3
T_ROAD      EQU 4
T_BRIDGE    EQU 5
T_RES0      EQU 6
T_RES1      EQU 7
T_RES2      EQU 8
T_COM0      EQU 9
T_COM1      EQU 10
T_COM2      EQU 11
T_IND0      EQU 12
T_IND1      EQU 13
T_IND2      EQU 14
T_PWR       EQU 15
T_PARK      EQU 16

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
    LD B, $E0               ; SCREEN 2, 8x8 Cursor Sprite!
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

    ; Load base terrain/building tiles (0..25 = 208B) into ALL 3 SCREEN 2 Banks!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 208
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 208
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 8
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL INIT_CITY

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_bl
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_ALL_PNT
    CALL BLIT_PNT_FULL
.no_bl:
    EI

    CALL READ_INPUTS
    CALL HANDLE_INPUTS

    ; Advance City Simulation every 20 frames (= 1 month)
    LD HL, SIM_SUB
    INC (HL)
    LD A, (HL)
    CP 20
    JR C, .no_sm
    LD (HL), 0
    CALL SIM_MONTH_TICK
.no_sm:
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; CITY INITIALIZATION (25x20 = 500 TILES!)
; ============================================================================
INIT_CITY:
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR

    LD HL, INIT_CITY_MAP
    LD DE, CITY_MAP
    LD BC, 500
    LDIR

    LD A, 10
    LD (CUR_X), A
    LD A, 9
    LD (CUR_Y), A
    LD HL, 1200             ; Starter Municipal Budget = $1200!
    LD (CITY_FUNDS), HL
    LD HL, 1986
    LD (CITY_YEAR), HL
    LD A, 7                 ; Default Tax Rate = 7%
    LD (TAX_RATE), A
    LD A, 4
    LD (DEM_R), A
    LD A, 3
    LD (DEM_C), A
    LD A, 4
    LD (DEM_I), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; MONTHLY & ANNUAL CITY SIMULATION (25x20 = 500 TILES!)
; ============================================================================
SIM_MONTH_TICK:
    XOR A
    LD (PWR_CNT), A
    LD (ZONE_CNT), A
    LD (RES_CNT), A
    LD (COM_CNT), A
    LD (IND_CNT), A
    LD (PRK_CNT), A
    LD HL, 0
    LD (CITY_POP), HL

    LD HL, CITY_MAP
    LD BC, 500
.sm_c:
    LD A, (HL)
    CP T_PWR
    JR NZ, .c_pk
    LD A, (PWR_CNT)
    INC A
    LD (PWR_CNT), A
    JP .c_nx
.c_pk:
    CP T_PARK
    JR NZ, .c_r
    LD A, (PRK_CNT)
    INC A
    LD (PRK_CNT), A
    JP .c_nx
.c_r:
    CP T_RES0
    JP C, .c_nx
    CP T_RES2 + 1
    JR NC, .c_co
    LD A, (ZONE_CNT)
    INC A
    LD (ZONE_CNT), A
    LD A, (RES_CNT)
    INC A
    LD (RES_CNT), A
    LD A, (HL)
    CP T_RES1
    JR Z, .p20
    CP T_RES2
    JR Z, .p65
    JR .c_nx
.c_co:
    CP T_COM2 + 1
    JR NC, .c_in
    LD A, (ZONE_CNT)
    INC A
    LD (ZONE_CNT), A
    LD A, (COM_CNT)
    INC A
    LD (COM_CNT), A
    LD A, (HL)
    CP T_COM1
    JR Z, .p15
    CP T_COM2
    JR Z, .p50
    JR .c_nx
.c_in:
    CP T_IND2 + 1
    JR NC, .c_nx
    LD A, (ZONE_CNT)
    INC A
    LD (ZONE_CNT), A
    LD A, (IND_CNT)
    INC A
    LD (IND_CNT), A
    LD A, (HL)
    CP T_IND1
    JR Z, .p15
    CP T_IND2
    JR Z, .p45
    JR .c_nx
.p20: LD DE, 20
      JR .p_ad
.p15: LD DE, 15
      JR .p_ad
.p45: LD DE, 45
      JR .p_ad
.p50: LD DE, 50
      JR .p_ad
.p65: LD DE, 65
.p_ad:
    PUSH HL
    LD HL, (CITY_POP)
    ADD HL, DE
    LD (CITY_POP), HL
    POP HL
.c_nx:
    INC HL
    DEC BC
    LD A, B
    OR C
    JP NZ, .sm_c

    ; Compute Power Capacity = min(99, PWR_CNT * 24)
    LD A, (PWR_CNT)
    OR A
    JR Z, .pw_z
    LD B, A
    XOR A
.pw_m:
    ADD A, 24
    JR C, .pw_99
    CP 99
    JR C, .pw_c
.pw_99:
    LD A, 99
    JR .pw_st
.pw_c:
    DJNZ .pw_m
    JR .pw_st
.pw_z:
    XOR A
.pw_st:
    LD (PWR_CAP), A
    OR A
    JR Z, .pw_no
    LD HL, ZONE_CNT
    CP (HL)
    JR C, .pw_no
    LD A, 1
    LD (PWR_OK), A
    JR .calc_tx
.pw_no:
    XOR A
    LD (PWR_OK), A
    LD A, (ZONE_CNT)
    OR A
    JR Z, .calc_tx
    LD A, 1
    LD (TICKER_ID), A

.calc_tx:
    ; Estimated annual tax revenue = (ZONE_CNT * TAX_RATE) + (IND_CNT * 8)
    LD A, (ZONE_CNT)
    OR A
    JR Z, .et_0
    LD B, A
    LD A, (TAX_RATE)
    LD E, A
    LD D, 0
    LD HL, 0
.et_m:
    ADD HL, DE
    DJNZ .et_m
    LD A, (IND_CNT)
    LD E, A
    LD D, 0
    EX DE, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    LD (EST_TAX), HL
    JR .sim_gr
.et_0:
    LD HL, 0
    LD (EST_TAX), HL

.sim_gr:
    LD A, (PWR_OK)
    OR A
    JP Z, .sim_dm
    LD A, (TAX_RATE)
    CP 11
    JP NC, .sim_dm

    ; Evolve Powered & Road-Connected Zones across all 25x20 tiles!
    XOR A
    LD (TMP_0), A           ; y = 0..19
.gy_lp:
    XOR A
    LD (TMP_1), A           ; x = 0..24
.gx_lp:
    LD A, (TMP_0)
    LD HL, TMP_1
    ADD A, (HL)
    LD HL, CITY_MONTH
    ADD A, (HL)
    AND 1
    JR NZ, .gx_nx

    CALL GET_CITY_HL
    LD A, (HL)
    CP T_RES0
    JR Z, .try_up1
    CP T_COM0
    JR Z, .try_up1
    CP T_IND0
    JR Z, .try_up1
    CP T_RES1
    JR Z, .try_up2
    CP T_COM1
    JR Z, .try_up2
    CP T_IND1
    JR Z, .try_up2
    JR .gx_nx

.try_up1:
    PUSH HL
    CALL HAS_ADJ_ROAD
    POP HL
    JR Z, .gx_nx
    INC (HL)
    LD A, 2
    LD (TICKER_ID), A
    JR .gx_nx

.try_up2:
    PUSH HL
    CALL HAS_ADJ_ROAD
    POP HL
    JR Z, .gx_nx
    PUSH HL
    CALL HAS_ADJ_BOOST
    POP HL
    JR Z, .gx_nx
    INC (HL)
    LD A, 2
    LD (TICKER_ID), A

.gx_nx:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 25
    JP C, .gx_lp
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 20
    JP C, .gy_lp

.sim_dm:
    LD A, 12
    LD HL, TAX_RATE
    SUB (HL)
    CP 5
    JR C, .dm_r
    LD A, 5
.dm_r:
    OR A
    JR NZ, .dm_rs
    LD A, 1
.dm_rs:
    LD (DEM_R), A
    LD B, A
    LD A, (RES_CNT)
    LD HL, COM_CNT
    CP (HL)
    LD A, B
    JR NC, .dm_c
    DEC A
    JR NZ, .dm_c
    LD A, 1
.dm_c:
    LD (DEM_C), A
    LD A, (PWR_OK)
    OR A
    LD A, B
    JR NZ, .dm_i
    LD A, 1
.dm_i:
    LD (DEM_I), A

    LD HL, CITY_MONTH
    INC (HL)
    LD A, (HL)
    CP 12
    JR C, .sm_dn
    LD (HL), 0
    LD HL, (CITY_YEAR)
    INC HL
    LD (CITY_YEAR), HL

    LD DE, (EST_TAX)
    LD A, D
    OR E
    JR Z, .sm_dn
    LD HL, (CITY_FUNDS)
    ADD HL, DE
    LD DE, 9999
    OR A
    SBC HL, DE
    JR C, .tx_ok
    LD HL, 9999
    JR .tx_st
.tx_ok:
    ADD HL, DE
.tx_st:
    LD (CITY_FUNDS), HL
    LD A, 3
    LD (TICKER_ID), A
    LD A, 4
    CALL PLAY_SFX

.sm_dn:
    LD HL, (CITY_POP)
    LD DE, 500
    OR A
    SBC HL, DE
    JR C, .sm_rt
    LD A, (TICKER_ID)
    CP 3
    JR Z, .sm_rt
    LD A, 4
    LD (TICKER_ID), A
.sm_rt:
    LD A, 1
    LD (G_DIRTY), A
    RET

; Helper: HL = CITY_MAP + TMP_0*25 + TMP_1
GET_CITY_HL:
    LD A, (TMP_0)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L                 ; DE = y
    ADD HL, HL              ; *2
    ADD HL, DE              ; *3
    ADD HL, HL              ; *6
    ADD HL, HL              ; *12
    ADD HL, HL              ; *24
    ADD HL, DE              ; *25!!
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, CITY_MAP
    ADD HL, DE
    RET

PEEK_CITY_BC:
    LD L, C
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, DE              ; *3
    ADD HL, HL              ; *6
    ADD HL, HL              ; *12
    ADD HL, HL              ; *24
    ADD HL, DE              ; *25!!
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, CITY_MAP
    ADD HL, DE
    LD A, (HL)
    RET

HAS_ADJ_ROAD:
    LD A, (TMP_1)
    OR A
    JR Z, .hr_r
    DEC A
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL PEEK_CITY_BC
    CP T_ROAD
    JR Z, .hr_y
    CP T_BRIDGE
    JR Z, .hr_y
.hr_r:
    LD A, (TMP_1)
    CP 24
    JR NC, .hr_u
    INC A
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL PEEK_CITY_BC
    CP T_ROAD
    JR Z, .hr_y
    CP T_BRIDGE
    JR Z, .hr_y
.hr_u:
    LD A, (TMP_0)
    OR A
    JR Z, .hr_d
    DEC A
    LD C, A
    LD A, (TMP_1)
    LD B, A
    CALL PEEK_CITY_BC
    CP T_ROAD
    JR Z, .hr_y
    CP T_BRIDGE
    JR Z, .hr_y
.hr_d:
    LD A, (TMP_0)
    CP 19
    JR NC, .hr_n
    INC A
    LD C, A
    LD A, (TMP_1)
    LD B, A
    CALL PEEK_CITY_BC
    CP T_ROAD
    JR Z, .hr_y
    CP T_BRIDGE
    JR Z, .hr_y
.hr_n:
    XOR A
    RET
.hr_y:
    OR 1
    RET

HAS_ADJ_BOOST:
    LD A, (TMP_1)
    OR A
    JR Z, .hb_r
    DEC A
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL PEEK_CITY_BC
    CALL IS_BOOST_A
    RET NZ
.hb_r:
    LD A, (TMP_1)
    CP 24
    JR NC, .hb_u
    INC A
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL PEEK_CITY_BC
    CALL IS_BOOST_A
    RET NZ
.hb_u:
    LD A, (TMP_0)
    OR A
    JR Z, .hb_d
    DEC A
    LD C, A
    LD A, (TMP_1)
    LD B, A
    CALL PEEK_CITY_BC
    CALL IS_BOOST_A
    RET NZ
.hb_d:
    LD A, (TMP_0)
    CP 19
    JR NC, .hb_n
    INC A
    LD C, A
    LD A, (TMP_1)
    LD B, A
    CALL PEEK_CITY_BC
    CALL IS_BOOST_A
    RET NZ
.hb_n:
    XOR A
    RET

IS_BOOST_A:
    CP T_PARK
    JR Z, .ib_y
    CP T_RES1
    JR Z, .ib_y
    CP T_RES2
    JR Z, .ib_y
    CP T_COM1
    JR Z, .ib_y
    CP T_COM2
    JR Z, .ib_y
    CP T_IND1
    JR Z, .ib_y
    CP T_IND2
    JR Z, .ib_y
    XOR A
    RET
.ib_y:
    OR 1
    RET

; ============================================================================
; BUILD TOOLS & INPUTS
; ============================================================================
HANDLE_INPUTS:
    LD A, (K_RKEY)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .hi_t
    CALL INIT_CITY
    LD A, 1
    CALL PLAY_SFX
    RET
.hi_t:
    LD A, (K_T)
    LD HL, OLD_T
    CALL EDGE_KEY
    OR A
    JR Z, .hi_tl
    LD A, (TAX_RATE)
    INC A
    CP 13
    JR C, .tx_s
    LD A, 5
.tx_s:
    LD (TAX_RATE), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
.hi_tl:
    LD A, (K_1)
    OR A
    JR Z, .t2
    XOR A
    JR .tset
.t2: LD A, (K_2)
     OR A
     JR Z, .t3
     LD A, 1
     JR .tset
.t3: LD A, (K_3)
     OR A
     JR Z, .t4
     LD A, 2
     JR .tset
.t4: LD A, (K_4)
     OR A
     JR Z, .t5
     LD A, 3
     JR .tset
.t5: LD A, (K_5)
     OR A
     JR Z, .t6
     LD A, 4
     JR .tset
.t6: LD A, (K_6)
     OR A
     JR Z, .t7
     LD A, 5
     JR .tset
.t7: LD A, (K_7)
     OR A
     JR Z, .t_x
     LD A, 6
.tset:
    LD HL, SEL_TOOL
    CP (HL)
    JR Z, .t_x
    LD (HL), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
.t_x:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .hi_mv
    LD A, (SEL_TOOL)
    INC A
    CP 7
    JR C, .ts2
    XOR A
.ts2:
    LD (SEL_TOOL), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.hi_mv:
    LD A, (K_L)
    LD HL, K_R
    OR (HL)
    LD HL, K_U
    OR (HL)
    LD HL, K_D
    OR (HL)
    OR A
    JR NZ, .mv_dn
    XOR A
    LD (REP_TMR), A
    JR .hi_bd
.mv_dn:
    LD A, (REP_TMR)
    OR A
    JR Z, .mv_go
    DEC A
    LD (REP_TMR), A
    JR .hi_bd
.mv_go:
    LD A, 4
    LD (REP_TMR), A
    LD A, (K_L)
    OR A
    JR Z, .mv_r
    LD A, (CUR_X)
    OR A
    JR Z, .mv_u
    DEC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
    JR .mv_u
.mv_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_u
    LD A, (CUR_X)
    CP 24
    JR NC, .mv_u
    INC A
    LD (CUR_X), A
    LD A, 1
    LD (G_DIRTY), A
.mv_u:
    LD A, (K_U)
    OR A
    JR Z, .mv_d
    LD A, (CUR_Y)
    OR A
    JR Z, .hi_bd
    DEC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A
    JR .hi_bd
.mv_d:
    LD A, (K_D)
    OR A
    JR Z, .hi_bd
    LD A, (CUR_Y)
    CP 19
    JR NC, .hi_bd
    INC A
    LD (CUR_Y), A
    LD A, 1
    LD (G_DIRTY), A

.hi_bd:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    CALL TRY_BUILD_CUR
    RET

TRY_BUILD_CUR:
    LD A, (CUR_Y)
    LD (TMP_0), A
    LD A, (CUR_X)
    LD (TMP_1), A
    CALL GET_CITY_HL
    PUSH HL

    LD A, (SEL_TOOL)
    LD E, A
    LD D, 0
    LD HL, TOOL_COSTS
    ADD HL, DE
    LD E, (HL)
    LD D, 0

    LD HL, (CITY_FUNDS)
    OR A
    SBC HL, DE
    JR NC, .tb_fn
    POP HL
    LD A, 5
    LD (TICKER_ID), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.tb_fn:
    EX DE, HL
    POP HL
    LD A, (SEL_TOOL)
    CP 6
    JR Z, .tb_dz
    CP 3
    JR Z, .tb_rd
    LD A, (HL)
    CP T_GRASS
    JR Z, .tb_pl
    CP T_TREE
    JR Z, .tb_pl
    LD A, 3
    CALL PLAY_SFX
    RET
.tb_pl:
    LD A, (SEL_TOOL)
    LD C, A
    LD B, 0
    PUSH HL
    LD HL, TOOL_TILES
    ADD HL, BC
    LD A, (HL)
    POP HL
    LD (HL), A
    JR .tb_ok
.tb_rd:
    LD A, (HL)
    CP T_WATER
    JR Z, .tb_br
    CP T_GRASS
    JR Z, .tb_r1
    CP T_TREE
    JR Z, .tb_r1
    LD A, 3
    CALL PLAY_SFX
    RET
.tb_br:
    LD (HL), T_BRIDGE
    JR .tb_ok
.tb_r1:
    LD (HL), T_ROAD
    JR .tb_ok
.tb_dz:
    LD A, (HL)
    CP T_WATER
    RET Z
    CP T_GRASS
    RET Z
    LD (HL), T_GRASS
.tb_ok:
    LD (CITY_FUNDS), DE
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; 8x8 HARDWARE BUILD CURSOR SPRITE (max_spr/line = 1!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 8
    LD A, 15
    JR Z, .uc_w
    LD A, 11
.uc_w:
    OUT (VDP_DATA), A
    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; FULL 32x24 PNT + HIGH-DENSITY 4x8 HALF-WIDTH TELEMETRY RENDERER
;   - 25x20 City Map (cols 0..24, rows 0..19)
;   - 6-Tile Right Sidebar (cols 26..31, rows 0..19 -> 12 chars/row!)
;   - 3-Row Bottom Telemetry Bar (rows 21..23 -> 60 chars/row!)
; ============================================================================
RENDER_ALL_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Copy 25x20 CITY_MAP -> RAM_PNT rows 0..19, cols 0..24 + Brass divider col 25!
    LD HL, CITY_MAP
    LD DE, RAM_PNT
    LD B, 20
.rc_y:
    PUSH BC
    LD BC, 25
    LDIR
    LD A, 18                ; Brass vertical divider at col 25!
    LD (DE), A
    LD A, E
    ADD A, 7
    LD E, A
    JR NC, .rc_n
    INC D
.rc_n:
    POP BC
    DJNZ .rc_y

    ; Row 20: Full-width Brass Horizontal Divider!
    LD HL, RAM_PNT + 20*32
    LD B, 32
.mb_l:
    LD (HL), 19
    INC HL
    DJNZ .mb_l

    ; 2) BANK 0 RIGHT SIDEBAR (rows 0..7, cols 26..31 -> 12 half-width chars/row!)
    LD A, 32
    LD (T4_TID), A
    XOR A
    LD (T4_BANK), A

    LD HL, STR_TITLE
    LD B, 26
    LD C, 0
    LD E, $71               ; Cyan Header
    CALL PUT_STR4

    ; Row 1: City Tier Badge
    LD HL, (CITY_POP)
    LD DE, 1000
    OR A
    SBC HL, DE
    LD HL, STR_T3
    JR NC, .tr_w
    LD HL, (CITY_POP)
    LD DE, 500
    OR A
    SBC HL, DE
    LD HL, STR_T2
    JR NC, .tr_w
    LD HL, (CITY_POP)
    LD DE, 200
    OR A
    SBC HL, DE
    LD HL, STR_T1
    JR NC, .tr_w
    LD HL, STR_T0
.tr_w:
    LD B, 26
    LD C, 1
    LD E, $B1               ; Amber Tier
    CALL PUT_STR4

    ; Row 2: "YR:1986 M:01"
    LD HL, TPL_YR
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD HL, (CITY_YEAR)
    LD DE, LINE_STR + 3
    CALL FMT4_TO_DE
    LD A, (CITY_MONTH)
    INC A
    LD HL, LINE_STR + 10
    CALL FMT2_TO_HL
    LD HL, LINE_STR
    LD B, 26
    LD C, 2
    LD E, $F1
    CALL PUT_STR4

    ; Row 3: "POP : 00475 "
    LD HL, TPL_POP
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD HL, (CITY_POP)
    LD DE, LINE_STR + 6
    CALL FMT4_TO_DE
    LD HL, LINE_STR
    LD B, 26
    LD C, 3
    LD E, $31               ; Emerald Pop!
    CALL PUT_STR4

    ; Row 4: "CASH: $0950 "
    LD HL, TPL_CASH
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD HL, (CITY_FUNDS)
    LD DE, LINE_STR + 7
    CALL FMT4_TO_DE
    LD HL, LINE_STR
    LD B, 26
    LD C, 4
    LD E, $F1
    CALL PUT_STR4

    ; Row 5: "TAX:07% +000"
    LD HL, TPL_TAX
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD A, (TAX_RATE)
    LD HL, LINE_STR + 4
    CALL FMT2_TO_HL
    LD HL, (EST_TAX)
    LD DE, LINE_STR + 9
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 26
    LD C, 5
    LD E, $E1
    CALL PUT_STR4

    ; Row 6: "PWR: 00 / 24" (Cyan if OK, Crimson if overloaded!)
    LD HL, TPL_PWR
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD A, (ZONE_CNT)
    LD HL, LINE_STR + 5
    CALL FMT2_TO_HL
    LD A, (PWR_CAP)
    LD HL, LINE_STR + 10
    CALL FMT2_TO_HL
    LD A, (PWR_OK)
    OR A
    LD E, $71
    JR NZ, .pw_c
    LD E, $91
.pw_c:
    LD HL, LINE_STR
    LD B, 26
    LD C, 6
    CALL PUT_STR4

    ; Row 7: "R:00C:00I:00"
    LD HL, TPL_RCI
    LD DE, LINE_STR
    LD BC, 13
    LDIR
    LD A, (RES_CNT)
    LD HL, LINE_STR + 2
    CALL FMT2_TO_HL
    LD A, (COM_CNT)
    LD HL, LINE_STR + 6
    CALL FMT2_TO_HL
    LD A, (IND_CNT)
    LD HL, LINE_STR + 10
    CALL FMT2_TO_HL
    LD HL, LINE_STR
    LD B, 26
    LD C, 7
    LD E, $E1
    CALL PUT_STR4

    ; 3) BANK 1 RIGHT SIDEBAR (rows 8..15: Demand Bars + Tools 1..4!)
    LD A, 32
    LD (T4_TID), A
    LD A, 1
    LD (T4_BANK), A

    ; Rows 8..10: Live 5-pip R / C / I Demand Bars!
    LD HL, STR_DR
    LD B, 26
    LD C, 8
    LD E, $31
    CALL PUT_STR4
    LD A, (DEM_R)
    LD C, 22
    LD HL, RAM_PNT + 8*32 + 27
    CALL DRAW_DEM_BAR

    LD HL, STR_DC
    LD B, 26
    LD C, 9
    LD E, $71
    CALL PUT_STR4
    LD A, (DEM_C)
    LD C, 23
    LD HL, RAM_PNT + 9*32 + 27
    CALL DRAW_DEM_BAR

    LD HL, STR_DI
    LD B, 26
    LD C, 10
    LD E, $B1
    CALL PUT_STR4
    LD A, (DEM_I)
    LD C, 24
    LD HL, RAM_PNT + 10*32 + 27
    CALL DRAW_DEM_BAR

    LD HL, STR_TLHDR
    LD B, 26
    LD C, 11
    LD E, $B1
    CALL PUT_STR4

    ; Tools 0..3 on rows 12..15 (Bank 1)!
    LD B, 0
.tl1_l:
    PUSH BC
    LD A, B
    ADD A, 12               ; row 12..15
    LD C, A
    CALL DRAW_TOOL_ROW
    POP BC
    INC B
    LD A, B
    CP 4
    JR C, .tl1_l

    ; 4) BANK 2 RIGHT SIDEBAR (rows 16..19: Tools 4..6 + Quick Hint!) & BOTTOM TELEMETRY (rows 21..23)!
    LD A, 32
    LD (T4_TID), A
    LD A, 2
    LD (T4_BANK), A

    LD B, 4
.tl2_l:
    PUSH BC
    LD A, B
    ADD A, 12               ; row 16..18
    LD C, A
    CALL DRAW_TOOL_ROW
    POP BC
    INC B
    LD A, B
    CP 7
    JR C, .tl2_l

    LD HL, STR_TAXH
    LD B, 26
    LD C, 19
    LD E, $E1
    CALL PUT_STR4

    ; Row 21: LIVE CURSOR INSPECTOR (60 chars wide!)
    ; "CUR:(XX,YY) SITE:XXXXXXX  ZONES:XX  PARKS:XX  INCOME:+$XXX/Y"
    CALL BUILD_CUR_INSPECT
    LD HL, LINE_STR
    LD B, 1
    LD C, 21
    LD E, $F1
    CALL PUT_STR4

    ; Row 22: LIVE CITY ADVISOR NEWS TICKER (stride 56)
    LD A, (TICKER_ID)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    PUSH HL
    POP BC                  ; BC = *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    ADD HL, HL              ; *64
    OR A
    SBC HL, BC              ; *56!!
    LD DE, TICKER_MSGS
    ADD HL, DE
    LD B, 1
    LD C, 22
    LD E, $31
    CALL PUT_STR4

    ; Row 23: FULL CONTROLS
    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD E, $71
    CALL PUT_STR4
    RET

; Draw one sidebar tool row: B=tool idx (0..6), C=screen row (12..18)
DRAW_TOOL_ROW:
    PUSH BC
    ; Place iconic building tile at col 26, row C!
    LD E, B
    LD D, 0
    LD HL, TOOL_ICONS
    ADD HL, DE
    LD A, (HL)
    PUSH AF
    LD B, 26
    CALL PNT_ADDR_BC
    POP AF
    LD (HL), A
    POP BC

    ; Draw 10-char 4x8 tool label at col 27..31, row C (Cyan if selected, Silver otherwise!)
    LD A, (SEL_TOOL)
    CP B
    LD E, $E1
    JR NZ, .dt_u
    LD E, $71               ; Highlight active tool in bright Cyan!
.dt_u:
    PUSH DE
    LD A, B
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, DE              ; *5
    ADD HL, HL              ; *10
    ADD HL, DE              ; *11 (10 chars + null!)
    LD DE, TOOL_LABELS
    ADD HL, DE
    POP DE
    LD B, 27
    JP PUT_STR4

; Build Row 21 Cursor Inspector string into LINE_STR!
BUILD_CUR_INSPECT:
    LD HL, TPL_CUR
    LD DE, LINE_STR
    LD BC, 60
    LDIR
    LD A, (CUR_X)
    LD HL, LINE_STR + 5
    CALL FMT2_TO_HL
    LD A, (CUR_Y)
    LD HL, LINE_STR + 8
    CALL FMT2_TO_HL

    ; Look up tile name (8B stride) at (CUR_X, CUR_Y)
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL PEEK_CITY_BC
    DEC A                   ; 0..15
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *8
    LD DE, TILE_NAMES
    ADD HL, DE
    LD DE, LINE_STR + 17
    LD BC, 7
    LDIR

    LD A, (ZONE_CNT)
    LD HL, LINE_STR + 31
    CALL FMT2_TO_HL
    LD A, (PRK_CNT)
    LD HL, LINE_STR + 41
    CALL FMT2_TO_HL
    LD HL, (EST_TAX)
    LD DE, LINE_STR + 51
    CALL FMT3_TO_DE
    RET

DRAW_DEM_BAR:
    LD D, A
    LD B, 0
.dd_l:
    LD A, B
    CP D
    LD A, C
    JR C, .dd_s
    LD A, 25
.dd_s:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 5
    JR C, .dd_l
    RET

; ============================================================================
; SHARED HIGH-DENSITY 4x8 HALF-WIDTH TEXT RENDERER INTO VRAM BANK 0/1/2
; ============================================================================
PUT_STR4:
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
    LD A, (T4_BANK)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, H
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

    LD A, (T4_COL)
    LD B, A
    LD A, (T4_ROW)
    LD C, A
    CALL PNT_ADDR_BC
    LD A, (T4_TID)
    LD (HL), A
    INC A
    LD (T4_TID), A
    LD HL, T4_COL
    INC (HL)
    POP HL
    JP .ps_l

PNT_ADDR_BC:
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
    RET

; Format 16-bit HL as 4 digits at DE (no null)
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

FMT2_TO_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2d
    SUB 10
    INC B
    JR .f2
.f2d:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    RET

; ============================================================================
; INPUTS & PSG SFX
; ============================================================================
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 14
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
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
    BIT 1, B
    JR NZ, .r5x
    LD A, 1
    LD (K_T), A
.r5x:
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_B), A
.r5z:
    BIT 7, B
    JR NZ, .r4r
    LD A, 1
    LD (K_A), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r0n
    LD A, 1
    LD (K_RKEY), A
.r0n:
    XOR A
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (K_1), A
.n2: BIT 2, B
     JR NZ, .n3
     LD A, 1
     LD (K_2), A
.n3: BIT 3, B
     JR NZ, .n4
     LD A, 1
     LD (K_3), A
.n4: BIT 4, B
     JR NZ, .n5
     LD A, 1
     LD (K_4), A
.n5: BIT 5, B
     JR NZ, .n6
     LD A, 1
     LD (K_5), A
.n6: BIT 6, B
     JR NZ, .n7
     LD A, 1
     LD (K_6), A
.n7: BIT 7, B
     JR NZ, .joy
     LD A, 1
     LD (K_7), A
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
    LD A, 5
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
    JR Z, .s_bd
    CP 3
    JR Z, .s_er
    CP 4
    JR Z, .s_tx
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $48
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_bd:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 14
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_er:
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
.s_tx:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $1C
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

TOOL_COSTS:     DB 40, 60, 60, 10, 200, 20, 5
TOOL_TILES:     DB T_RES0, T_COM0, T_IND0, T_ROAD, T_PWR, T_PARK, T_GRASS
TOOL_ICONS:     DB T_RES2, T_COM2, T_IND2, T_ROAD, T_PWR, T_PARK, 17

; 10 chars + null = 11B stride
TOOL_LABELS:
    DB "1:RES  $40", 0
    DB "2:COM  $60", 0
    DB "3:IND  $60", 0
    DB "4:ROAD $10", 0
    DB "5:PWR $200", 0
    DB "6:PRK  $20", 0
    DB "7:DOZ   $5", 0

; 8B stride (7 chars + space)
TILE_NAMES:
    DB "GRASS   "
    DB "FOREST  "
    DB "RIVER   "
    DB "ASPHALT "
    DB "BRIDGE  "
    DB "RES-LOT "
    DB "RES-LV1 "
    DB "RES-TWR "
    DB "COM-LOT "
    DB "COM-LV1 "
    DB "COM-TWR "
    DB "IND-LOT "
    DB "IND-LV1 "
    DB "IND-FAC "
    DB "PWR-PLT "
    DB "CTY-PRK "

STR_TITLE:      DB "NOVA CITY HD", 0
STR_T0:         DB "TIER:VILLAGE", 0
STR_T1:         DB "TIER:TOWN!  ", 0
STR_T2:         DB "TIER:CITY!! ", 0
STR_T3:         DB "TIER:METRO!!", 0
TPL_YR:         DB "YR:1986 M:01", 0
TPL_POP:        DB "POP : 0000  ", 0
TPL_CASH:       DB "CASH: $0000 ", 0
TPL_TAX:        DB "TAX:07% +000", 0
TPL_PWR:        DB "PWR: 00 / 00", 0
TPL_RCI:        DB "R:00C:00I:00", 0
STR_DR:         DB "R:", 0
STR_DC:         DB "C:", 0
STR_DI:         DB "I:", 0
STR_TLHDR:      DB "-- TOOLS ---", 0
STR_TAXH:       DB "T:TAX  R:NEW", 0
TPL_CUR:        DB "CUR:(00,00) SITE:GRASS   ZONES:00  PARKS:00  TAX:+$000/YR ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:BUILD  [X/1-7]:TOOL  [T]:TAX%  [R]:NEW   ", 0

; 55 chars + null = 56B stride!
TICKER_MSGS:
    DB "BUILD A POWER PLANT ($200), ROADS & R/C/I ZONES!       ", 0   ; 0
    DB "WARNING: POWER GRID OVERLOADED! BUILD PWR PLANT ($200)!", 0   ; 1
    DB "POWER ONLINE! ROAD-LINKED DISTRICTS GROWING TO LV2!    ", 0   ; 2
    DB "ANNUAL TAX REVENUE COLLECTED INTO MUNICIPAL TREASURY!  ", 0   ; 3
    DB "METROPOLIS BOOMING! 500+ CITIZENS & SKYLINE THRIVING!  ", 0   ; 4
    DB "INSUFFICIENT FUNDS! WAIT FOR ANNUAL TAXES OR RAISE TAX!", 0   ; 5

INIT_CITY_MAP:
    DB 1,1,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1
    DB 1,2,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,2,1,1
    DB 1,1,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,2,2,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,2,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1,1,1
    DB 1,1,1,1,1,1,2,2,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1,1,1
    DB 1,1,1,1,1,1,2,1,1,1,1,1,1,1,3,3,1,1,1,1,2,2,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,2,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1,1,1
    DB 1,1,2,2,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1,1,1
    DB 1,1,1,2,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,2,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,2,2,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1
    DB 1,1,1,1,1,2,2,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1
    DB 1,1,1,1,1,2,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,2,1,1
    DB 1,1,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,1,1,1
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,3,1,1,1,2,2,1,1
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
    INCBIN "build/wave4_assets/sc_pgt.bin"
DATA_PCT:
    INCBIN "build/wave4_assets/sc_pct.bin"
DATA_SGT:
    INCBIN "build/wave4_assets/sc_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave4_assets/font4x8.bin"
