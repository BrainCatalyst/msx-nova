; =============================================================================
; SOLARIS OVERDRIVE - MSX1 DANMAKU BOSS RUSH (HARD ROCK & LASER EDITION)
; Target: MSX1 (TMS9918A VDP SCREEN 2, Z80A @ 3.58MHz, AY-3-8910 PSG)
; Format: 32KB Standard ROM Cartridge (0x4000 - 0xBFFF)
;
; Key Features:
; 1. Starfield & Battle Visibility:
;    - Scrolling Starfield active during Opening/Title Menu & Boss Warning Intro.
;    - Pitch-Black Arena background during active Danmaku Battle for 100% bullet
;      visibility and maximum contrast!
; 2. Hard Rock PSG Sound Engine & Built-in SOUND TEST Mode:
;    - Ch A: Distorted Power-Chord Arpeggio & Lead Guitar with pick attack envelope
;    - Ch B: 16th-note Driving Octave Gallop Bass with punchy decay
;    - Ch C: Real-time Rock Drum Kit (Kick, Snare, Hi-Hat, Crash) + 8 Priority SFX!
;    - 6 High-Octane Hard Rock BGM Tracks + 8 Arcade SFX selectable in SOUND TEST!
; 3. Dual Ship Types (Default: Anti-Boss Focused LASER STRIKER):
;    - TYPE-A: LASER STRIKER (High-speed, high-DPS concentrated piercing plasma
;      beam built specifically for melting bosses!)
;    - TYPE-B: WIDE VIPER (5-way wide spread formation)
; 4. Difficulty Selection (NORMAL / HARD / LUNATIC) & Boss Practice Selector
; 5. 4 Giant 64x32 Multi-Color Bosses x 3 Phases Each (12 Unique Danmaku Spells!)
;    including True EX Boss 4: OMEGA NEMESIS!
; =============================================================================

VDP_DATA        EQU $98
VDP_CTRL        EQU $99
PSG_REG         EQU $A0
PSG_WR          EQU $A1
PSG_RD          EQU $A2

; BIOS Entry Points
RSLREG          EQU $0138
ENASLT          EQU $0024
SNSMAT          EQU $0141
GTSTCK          EQU $00D5
GTTRIG          EQU $00D8

; VRAM Layout (SCREEN 2, 16KB VRAM)
VRAM_PGT0       EQU $0000
VRAM_PGT1       EQU $0800
VRAM_PGT2       EQU $1000
VRAM_NAMETBL    EQU $1800
VRAM_SAT        EQU $1B00
VRAM_CT0        EQU $2000
VRAM_CT1        EQU $2800
VRAM_CT2        EQU $3000
VRAM_SPT        EQU $3800

; Game Constants
MAX_BG_BULLETS  EQU 96          ; Upgraded from 64 -> 96 simultaneous flicker-free BG bullets!
MAX_P_SHOTS     EQU 8          ; 10 simultaneous player shots for Forward + Wide coverage!
MAX_E_SPRITES   EQU 5
PLAYFIELD_W     EQU 192
PLAYFIELD_H     EQU 192

; Game States
STATE_TITLE     EQU 0
STATE_INTRO     EQU 1
STATE_BATTLE    EQU 2
STATE_EXPLODE   EQU 3
STATE_VICTORY   EQU 4
STATE_GAMEOVER  EQU 5
STATE_SNDTEST   EQU 6
STATE_STAGE     EQU 7           ; Mid-Stage (道中: Flying Zakos + Fixed Turrets + Tanks!)

MAX_ZAKOS       EQU 6           ; Simultaneous airborne flying enemies (Sprites 8..13)
MAX_GROUND      EQU 4           ; Simultaneous ground turrets / tanks (2x2 BG tiles)

; =============================================================================
; RAM Workspace in Page 3 ($C000 - $D7FF)
; =============================================================================
RAM_NAMETBL     EQU $C000       ; 768 bytes ($C000..$C2FF): Double-buffered Name Table
RAM_SAT         EQU $C300       ; 128 bytes ($C300..$C37F): Shadow Sprite Attribute Table
RAM_BULLETS     EQU $C800       ; 96 * 8 = 768 bytes ($C800..$CAFF) — 256-byte aligned!
RAM_BUL_VY      EQU $CB00       ; 96 * 2 = 192 bytes ($CB00..$CBBF) — 256-byte aligned!
RAM_PSHOTS      EQU $C7B0       ; 10 * 4 = 40 bytes ($C7B0..$C7D7)
RAM_ESPRITES    EQU $C6A0       ; 8 * 6 = 48 bytes ($C6A0..$C6CF)

; Scalar Game Variables ($C700+)
VAR_STATE       EQU $C700
VAR_FRAME       EQU $C701
VAR_STATE_TMR   EQU $C702
VAR_RNG_SEED    EQU $C703       ; 16-bit ($C703..$C704)
VAR_INPUT       EQU $C705
VAR_INPUT_EDGE  EQU $C706

VAR_PL_X        EQU $C708
VAR_PL_Y        EQU $C709
VAR_PL_LIVES    EQU $C70A
VAR_PL_BOMBS    EQU $C70B
VAR_PL_INVINC   EQU $C70C
VAR_PL_SHOT_TMR EQU $C70D
VAR_PL_BOMB_TMR EQU $C70E
VAR_PL_POWER    EQU $C70F

VAR_BOSS_ID     EQU $C710       ; 0=SERAPH, 1=IGNIS, 2=SOLARIS, 3=NEMESIS (EX)
VAR_BOSS_PHASE  EQU $C711       ; 0..2
VAR_BOSS_HP     EQU $C712
VAR_BOSS_MAXHP  EQU $C713
VAR_BOSS_COL    EQU $C714
VAR_BOSS_ROW    EQU $C715
VAR_BOSS_CX     EQU $C716
VAR_BOSS_CY     EQU $C717
VAR_BOSS_ANG1   EQU $C718
VAR_BOSS_ANG2   EQU $C719
VAR_BOSS_TMR    EQU $C71A
VAR_BOSS_FLASH  EQU $C71B
VAR_LASER_STATE EQU $C71C
VAR_LASER_COL1  EQU $C71D
VAR_LASER_COL2  EQU $C71E
VAR_SHAKE_TMR   EQU $C71F

VAR_SCORE       EQU $C720       ; 6 digits ($C720..$C725)
VAR_HISCORE     EQU $C726       ; 6 digits ($C726..$C72B)
VAR_GRAZE_BCD   EQU $C72C       ; 4 digits ($C72C..$C72F)
VAR_GRAZE_CNT   EQU $C730

VAR_SPR_ROT     EQU $C732
VAR_NEXT_BUL    EQU $C733
VAR_BGM_PTR     EQU $C734       ; 16-bit BGM pointer
VAR_BGM_POS     EQU $C736
VAR_BGM_TICK    EQU $C737
VAR_SFX_ID      EQU $C738       ; Priority SFX ID (0=none, 1..8)
VAR_SFX_TMR     EQU $C739
VAR_STAR_SCROLL EQU $C73A

; Menu, Ship, Difficulty, Practice & Hard Rock PSG State ($C740+)
VAR_MENU_ROW    EQU $C740       ; Title menu cursor row (0..5)
VAR_SHIP_TYPE   EQU $C741       ; 0=LASER STRIKER (Focus default!), 1=WIDE VIPER
VAR_DIFFICULTY  EQU $C742       ; 0=NORMAL, 1=HARD, 2=LUNATIC
VAR_GAME_MODE   EQU $C743       ; 0=ALL RUSH, 1=PRAC SERAPH, 2=PRAC IGNIS, 3=PRAC SOLARIS, 4=PRAC NEMESIS
VAR_SND_BGM_ID  EQU $C744       ; Sound Test selected BGM (0..5)
VAR_SND_SE_ID   EQU $C745       ; Sound Test selected SE (0..7)
VAR_SND_CURSOR  EQU $C746       ; Sound Test row cursor (0=BGM, 1=SE, 2=EXIT)
VAR_INVINC_MODE EQU $C747       ; 0=OFF (Normal Play), 1=ON (Invincible Appreciation Mode!)

; Hard Rock PSG Envelope / Arpeggio / Drum Registers ($C748+)
VAR_ARP_NOTE    EQU $C748       ; Base note for Ch A power-chord arpeggio (bit 7 = chord active)
VAR_CHA_VOL     EQU $C749       ; Ch A current volume (0..15)
VAR_CHB_VOL     EQU $C74A       ; Ch B current volume (0..15)
VAR_CHC_VOL     EQU $C74B       ; Ch C current volume (0..15)
VAR_DRUM_ID     EQU $C74C       ; Active BGM Drum ID (1=Kick, 2=Snare, 3=HiHat, 4=Crash)
VAR_DRUM_TMR    EQU $C74D       ; Active BGM Drum timer
VAR_PL_RESPAWN  EQU $C74E       ; Respawn sequence timer (60..31=explosion pause, 30..1=bottom-center slide-in!)
VAR_STAGE_PROG  EQU $C74F       ; Mid-stage progress (0..240, shown on HUD bar; at 240 -> Boss Intro!)
VAR_STAGE_TICK  EQU $C750       ; Sub-tick counter (0..5) for stage progress (2x length!)
VAR_DECK_SCROLL EQU $C751       ; Fortress deck vertical scroll offset
VAR_BOSS_MV_TMR EQU $C752       ; Boss horizontal/vertical movement phase timer (pauses during Mega-Laser!)
VAR_MB_ACTIVE   EQU $C753       ; Mid-Boss state: 0=none, 1=descending, 2=active combat!
VAR_MB_HP       EQU $C754       ; Mid-Boss HP
VAR_MB_COL      EQU $C755       ; Mid-Boss BG top-left col (2..14)
VAR_MB_ROW      EQU $C756       ; Mid-Boss BG top-left row (0..2)
VAR_MB_TMR      EQU $C757       ; Mid-Boss attack & movement timer
VAR_MB_FLASH    EQU $C758       ; Mid-Boss hit flash timer
VAR_BOSS_ARMOR  EQU $C759       ; Boss sub-HP armor accumulator (prevents 2-second laser melt!)

; Airborne Zako Pool: 6 * 8 = 48 bytes ($C760..$C78F)
;   +0: type (0=off, 1=Interceptor, 2=Spinner Drone, 3=Heavy Gunship)
;   +1: X pixel
;   +2: Y pixel
;   +3: VX signed
;   +4: VY signed
;   +5: HP
;   +6: timer
;   +7: hit flash
RAM_ZAKOS       EQU $C760

; Ground Turret / Tank Pool: 4 * 8 = 32 bytes ($C790..$C7AF)
;   +0: type (0=off, 1=Fixed Turret 固定砲台, 2=Heavy Tank 戦車, 3=Destroyed Crater 破壊跡)
;   +1: col (1..21)
;   +2: row (0..22)
;   +3: move_tmr / dir
;   +4: HP
;   +5: fire_tmr
;   +6: center X pixel
;   +7: center Y pixel
RAM_GROUND      EQU $C790

; =============================================================================
; ROM Header at $4000
; =============================================================================
    ORG $4000
    DB "AB"
    DW rom_init
    DW 0, 0, 0, 0, 0, 0

; =============================================================================
; Boot & Hardware Initialization
; =============================================================================
rom_init:
    DI
    LD SP, $F380

    ; Map Page 2 ($8000-$BFFF) to the same slot as Page 1 ($4000-$7FFF)
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD B, 0
    LD HL, $FCC1
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    INC HL
    INC HL
    INC HL
    INC HL
    LD A, (HL)
    AND $0C
    OR C
    LD H, $80
    CALL ENASLT

    DI
    CALL psg_Silence
    CALL vdp_InitScreen2

    ; Clear RAM workspace ($C000..$CBFF)
    LD HL, $C000
    LD DE, $C001
    LD BC, $0BFF
    LD (HL), 0
    LDIR

    LD HL, $A55A
    LD (VAR_RNG_SEED), HL

    ; Default Hi-Score = 010000
    LD A, 1
    LD (VAR_HISCORE + 1), A

    ; Default Ship = 0 (LASER STRIKER - Anti-Boss Focus Type!)
    XOR A
    LD (VAR_SHIP_TYPE), A
    LD (VAR_DIFFICULTY), A
    LD (VAR_GAME_MODE), A

    CALL enter_TitleState
    EI

; =============================================================================
; Main 60Hz Frame Loop
; =============================================================================
main_loop:
    EI
    HALT
    DI                          ; Run entire frame logic with interrupts disabled so VBlank never interrupts VDP/PSG writes!

    ; 1. Flush Shadow SAT & Double-Buffered Name Table to VRAM
    CALL vdp_FlushFrame

    ; 2. Handle Screen Shake / VDP Backdrop Flash
    CALL vdp_UpdateBackdrop

    ; 3. Increment Frame Counter & RNG
    LD HL, VAR_FRAME
    INC (HL)
    CALL rng_Next

    ; 4. Read Controls (Keyboard + Joystick 1)
    CALL input_Read

    ; 5. Update Hard Rock PSG Driver (Lead Guitar + Gallop Bass + Drums + SFX)
    CALL sound_Update

    ; 6. Dispatch Game State
    LD A, (VAR_STATE)
    CP STATE_TITLE
    JP Z, update_TitleState
    CP STATE_INTRO
    JP Z, update_IntroState
    CP STATE_BATTLE
    JP Z, update_BattleState
    CP STATE_EXPLODE
    JP Z, update_ExplodeState
    CP STATE_VICTORY
    JP Z, update_VictoryState
    CP STATE_SNDTEST
    JP Z, update_SndTestState
    JP update_GameOverState

; =============================================================================
; VDP Initialization & Fast Hardware-Safe VBlank Flush
; =============================================================================
vdp_InitScreen2:
    LD B, $02
    LD C, 0
    CALL vdp_SetReg
    LD B, $E2
    LD C, 1
    CALL vdp_SetReg
    LD B, $06
    LD C, 2
    CALL vdp_SetReg
    LD B, $FF
    LD C, 3
    CALL vdp_SetReg
    LD B, $03
    LD C, 4
    CALL vdp_SetReg
    LD B, $36
    LD C, 5
    CALL vdp_SetReg
    LD B, $07
    LD C, 6
    CALL vdp_SetReg
    LD B, $01
    LD C, 7
    CALL vdp_SetReg

    ; Clear 16KB VRAM
    LD HL, $0000
    CALL vdp_SetWriteAddr
    LD DE, $4000
    XOR A
.clr_loop:
    OUT (VDP_DATA), A
    DEC DE
    LD A, D
    OR E
    LD A, 0
    JR NZ, .clr_loop

    CALL vdp_LoadAllBanks

    ; Load 20 16x16 Hardware Sprite Patterns into $3800
    LD HL, VRAM_SPT
    CALL vdp_SetWriteAddr
    LD HL, data_sprite_patterns
    LD BC, 37 * 32
    CALL vdp_WriteBlock
    RET

vdp_SetReg:
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

vdp_SetWriteAddr:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    AND $3F
    OR $40
    OUT (VDP_CTRL), A
    RET

vdp_WriteBlock:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, vdp_WriteBlock
    RET

vdp_LoadAllBanks:
    LD HL, VRAM_PGT0
    CALL vdp_LoadPatternBank
    LD HL, VRAM_PGT1
    CALL vdp_LoadPatternBank
    LD HL, VRAM_PGT2
    CALL vdp_LoadPatternBank

    LD HL, VRAM_CT0
    CALL vdp_LoadColorBank
    LD HL, VRAM_CT1
    CALL vdp_LoadColorBank
    LD HL, VRAM_CT2
    CALL vdp_LoadColorBank
    RET

vdp_LoadPatternBank:
    CALL vdp_SetWriteAddr
    LD HL, data_special_pat
    LD BC, 32 * 8
    CALL vdp_WriteBlock
    LD HL, data_font_pat
    LD BC, 64 * 8
    CALL vdp_WriteBlock
    LD HL, data_boss0_pat
    LD BC, 32 * 8
    CALL vdp_WriteBlock
    LD HL, data_bullet_pat
    LD BC, 64 * 8
    CALL vdp_WriteBlock
    RET

vdp_LoadColorBank:
    CALL vdp_SetWriteAddr
    LD HL, data_special_col
    LD BC, 32 * 8
    CALL vdp_WriteBlock
    LD HL, data_font_col
    LD BC, 64 * 8
    CALL vdp_WriteBlock
    LD HL, data_boss0_col
    LD BC, 32 * 8
    CALL vdp_WriteBlock
    LD HL, data_bullet_col
    LD BC, 64 * 8
    CALL vdp_WriteBlock
    RET

vdp_LoadBossTileset:
    DI
    LD HL, VRAM_PGT0 + $0300
    CALL .load_pat
    LD HL, VRAM_CT0 + $0300
    CALL .load_col
    EI
    RET
.load_pat:
    CALL vdp_SetWriteAddr
    LD A, (VAR_BOSS_ID)
    OR A
    LD HL, data_boss0_pat
    JR Z, .do_pat
    DEC A
    LD HL, data_boss1_pat
    JR Z, .do_pat
    DEC A
    LD HL, data_boss2_pat
    JR Z, .do_pat
    LD HL, data_boss3_pat
.do_pat:
    LD BC, 32 * 8
    JP vdp_WriteBlock
.load_col:
    CALL vdp_SetWriteAddr
    LD A, (VAR_BOSS_ID)
    OR A
    LD HL, data_boss0_col
    JR Z, .do_col
    DEC A
    LD HL, data_boss1_col
    JR Z, .do_col
    DEC A
    LD HL, data_boss2_col
    JR Z, .do_col
    LD HL, data_boss3_col
.do_col:
    LD BC, 32 * 8
    JP vdp_WriteBlock


; Load 32x48 Front-View Portrait ($C0..$D7, 24 tiles) into Bank 0 & Bank 1 for Title Screen!
vdp_LoadPlayerFrontTileset:
    DI
    LD HL, VRAM_PGT0 + $0600
    CALL .lf_pat
    LD HL, VRAM_PGT1 + $0600
    CALL .lf_pat
    LD HL, VRAM_CT0 + $0600
    CALL .lf_col
    LD HL, VRAM_CT1 + $0600
    CALL .lf_col
    EI
    RET
.lf_pat:
    CALL vdp_SetWriteAddr
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD HL, data_nora_front_pat
    JR Z, .lf_do_p
    LD HL, data_nova_front_pat
.lf_do_p:
    LD BC, 24 * 8
    JP vdp_WriteBlock
.lf_col:
    CALL vdp_SetWriteAddr
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD HL, data_nora_front_col
    JR Z, .lf_do_c
    LD HL, data_nova_front_col
.lf_do_c:
    LD BC, 24 * 8
    JP vdp_WriteBlock

vdp_FlushFrame:
    IN A, (VDP_CTRL)

    ; 1. Upload Sprite Attribute Table ($1B00, 128 bytes) with Rotating Multiplexer
    LD HL, VRAM_SAT
    CALL vdp_SetWriteAddr

    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 8
    OTIR

    LD A, (VAR_SPR_ROT)
    ADD A, 4
    CP 30
    JR C, .rot_ok
    SUB 30
.rot_ok:
    LD (VAR_SPR_ROT), A
    LD E, A
    LD D, 30
.mux_loop:
    LD A, E
    ADD A, 2
    ADD A, A
    ADD A, A
    LD L, A
    LD H, $C3
    LD C, VDP_DATA
    OUTI
    OUTI
    OUTI
    OUTI
    LD A, E
    ADD A, 7
    CP 30
    JR C, .next_e
    SUB 30
.next_e:
    LD E, A
    DEC D
    JR NZ, .mux_loop

    ; 2. Upload Double-Buffered Name Table ($1800, 768 bytes) at 30 T-states/byte
    LD HL, VRAM_NAMETBL
    CALL vdp_SetWriteAddr
    LD HL, RAM_NAMETBL
    LD C, VDP_DATA
    LD D, 3
    LD B, 0
.nt_page_lp:
    OUTI
    NOP
    JP NZ, .nt_page_lp
    DEC D
    JR NZ, .nt_page_lp
    RET

vdp_UpdateBackdrop:
    LD A, (VAR_SHAKE_TMR)
    OR A
    JR Z, .normal_bg
    DEC A
    LD (VAR_SHAKE_TMR), A
    AND $03
    JR Z, .normal_bg
    LD B, $06
    CP 2
    JR NZ, .set_b
    LD B, $0F
.set_b:
    LD C, 7
    JP vdp_SetReg
.normal_bg:
    LD B, $01
    LD C, 7
    JP vdp_SetReg

; =============================================================================
; Random Number Generator (16-bit Galois LFSR)
; =============================================================================
rng_Next:
    LD HL, (VAR_RNG_SEED)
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
    OR H
    JR NZ, .ok
    LD HL, $A55A
.ok:
    LD (VAR_RNG_SEED), HL
    LD A, L
    RET

; =============================================================================
; Input Reader (Keyboard Cursor + Space/Z/X/Shift + Joystick Port 1)
; =============================================================================
input_Read:
    LD E, 0
    LD A, 8
    CALL SNSMAT
    CPL
    LD D, A
    BIT 5, D
    JR Z, .no_up
    SET 0, E
.no_up:
    BIT 6, D
    JR Z, .no_dn
    SET 1, E
.no_dn:
    BIT 4, D
    JR Z, .no_lt
    SET 2, E
.no_lt:
    BIT 7, D
    JR Z, .no_rt
    SET 3, E
.no_rt:
    BIT 0, D
    JR Z, .no_sp
    SET 4, E
.no_sp:

    LD A, 5
    CALL SNSMAT
    CPL
    LD D, A
    BIT 7, D
    JR Z, .no_z
    SET 4, E
.no_z:
    BIT 5, D
    JR Z, .no_x
    SET 5, E
.no_x:

    LD A, 4
    CALL SNSMAT
    CPL
    BIT 2, A
    JR Z, .no_m
    SET 5, E
.no_m:

    LD A, 6
    CALL SNSMAT
    CPL
    BIT 0, A
    JR Z, .no_sh
    SET 6, E
.no_sh:

    PUSH DE
    LD A, 1
    CALL GTSTCK
    POP DE
    OR A
    JR Z, .joy_trig
    CP 1
    JR NZ, .j2
    SET 0, E
    JR .joy_trig
.j2:
    CP 2
    JR NZ, .j3
    SET 0, E
    SET 3, E
    JR .joy_trig
.j3:
    CP 3
    JR NZ, .j4
    SET 3, E
    JR .joy_trig
.j4:
    CP 4
    JR NZ, .j5
    SET 1, E
    SET 3, E
    JR .joy_trig
.j5:
    CP 5
    JR NZ, .j6
    SET 1, E
    JR .joy_trig
.j6:
    CP 6
    JR NZ, .j7
    SET 1, E
    SET 2, E
    JR .joy_trig
.j7:
    CP 7
    JR NZ, .j8
    SET 2, E
    JR .joy_trig
.j8:
    CP 8
    JR NZ, .joy_trig
    SET 0, E
    SET 2, E

.joy_trig:
    PUSH DE
    LD A, 1
    CALL GTTRIG
    POP DE
    OR A
    JR Z, .joy_trig2
    SET 4, E
.joy_trig2:
    PUSH DE
    LD A, 3
    CALL GTTRIG
    POP DE
    OR A
    JR Z, .store_in
    SET 5, E

.store_in:
    LD A, (VAR_INPUT)
    CPL
    AND E
    LD (VAR_INPUT_EDGE), A
    LD A, E
    LD (VAR_INPUT), A
    RET

; =============================================================================
; RAM Name Table Helpers:
;   - nametbl_ClearFullWithStars: Used in OPENING / TITLE / SOUND TEST (32x24 stars!)
;   - nametbl_ClearPlayfieldWithStars: Used in BOSS WARNING INTRO (24x24 stars!)
;   - nametbl_ClearPlayfieldBlack: Used in DANMAKU BATTLE (Pitch-Black 0x00!)
; =============================================================================
nametbl_ClearAll:
    LD HL, RAM_NAMETBL
    LD DE, RAM_NAMETBL + 1
    LD BC, 767
    LD (HL), 0
    LDIR
    RET

; Used during OPENING (Title Screen & Sound Test): Full 32x24 scrolling starfield!
nametbl_ClearFullWithStars:
    CALL nametbl_ClearAll
    LD A, (VAR_FRAME)
    AND 1
    JR NZ, .no_adv
    LD HL, VAR_STAR_SCROLL
    INC (HL)
.no_adv:
    LD A, (VAR_STAR_SCROLL)
    LD B, A
    LD C, 0
    LD HL, RAM_NAMETBL
.star_lp:
    LD A, C
    SUB B
    AND 31
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, data_star_cols32
    ADD HL, DE
    LD A, (HL)
    POP HL
    PUSH HL
    LD E, A
    ADD HL, DE
    LD A, C
    XOR B
    AND 3
    JR NZ, .st_ok
    INC A
.st_ok:
    LD (HL), A
    POP HL
    LD DE, 32
    ADD HL, DE
    INC C
    LD A, C
    CP 24
    JR C, .star_lp
    RET

; Used during BOSS WARNING INTRO (State 1): Scrolling stars in 24x24 arena
nametbl_ClearPlayfieldWithStars:
    LD A, (VAR_FRAME)
    AND 1
    JR NZ, .no_adv
    LD HL, VAR_STAR_SCROLL
    INC (HL)
.no_adv:
    CALL nametbl_ClearPlayfieldBlack
    LD A, (VAR_STAR_SCROLL)
    LD B, A
    LD C, 0
    LD HL, RAM_NAMETBL
.star_loop:
    LD A, C
    SUB B
    AND 31
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, data_star_cols
    ADD HL, DE
    LD A, (HL)
    POP HL
    PUSH HL
    LD E, A
    ADD HL, DE
    LD A, C
    XOR B
    AND 3
    JR NZ, .st_ok
    INC A
.st_ok:
    LD (HL), A
    POP HL
    LD DE, 32
    ADD HL, DE
    INC C
    LD A, C
    CP 24
    JR C, .star_loop
    RET

; Used during DANMAKU BATTLE (State 2 & State 3): Pitch-Black Playfield (NO stars!)
nametbl_ClearPlayfieldBlack:
    LD HL, RAM_NAMETBL
    LD DE, 8
    LD C, 24
    XOR A
.row_loop:
    LD B, 24
.col_clr:
    LD (HL), A
    INC HL
    DJNZ .col_clr
    ADD HL, DE
    DEC C
    JR NZ, .row_loop
    RET

data_star_cols:
    DB 3, 17, 9, 21, 5, 14, 1, 19, 11, 22, 7, 15, 2, 18, 12, 20
    DB 6, 16, 4, 23, 10, 13, 8, 0, 15, 4, 19, 7, 21, 11, 2, 16

data_star_cols32:
    DB 3, 27, 11, 21, 5, 29, 1, 19, 14, 25, 7, 15, 2, 30, 12, 22
    DB 6, 18, 4, 28, 10, 24, 8, 1, 17, 4, 26, 9, 21, 13, 2, 20

nametbl_DrawStr:
    LD A, (DE)
    OR A
    RET Z
    LD (HL), A
    INC HL
    INC DE
    JR nametbl_DrawStr

sat_ClearAll:
    LD HL, RAM_SAT
    LD B, 32
    LD DE, 4
.lp:
    LD (HL), $D1
    ADD HL, DE
    DJNZ .lp
    RET

; =============================================================================
; Right-Side Arcade Status Panel (Cols 24..31, Rows 0..23)
; =============================================================================
hud_InitStatic:
    LD HL, RAM_NAMETBL + 24
    LD DE, 32
    LD B, 24
.wall_lp:
    LD (HL), $04
    ADD HL, DE
    DJNZ .wall_lp

    LD HL, RAM_NAMETBL + 0 * 32 + 25
    LD DE, str_hud_boss
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 4 * 32 + 26
    LD DE, str_hud_phase
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 7 * 32 + 25
    LD DE, str_hud_hiscore
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 10 * 32 + 25
    LD DE, str_hud_score
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 13 * 32 + 26
    LD DE, str_hud_graze
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 19 * 32 + 25
    LD DE, str_hud_ship
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 21 * 32 + 25
    LD DE, str_hud_bomb
    CALL nametbl_DrawStr
    RET

hud_UpdateDynamic:
    ; 1. Boss Name or "STAGE 1/2/3" on Row 1, Col 25
    LD HL, RAM_NAMETBL + 1 * 32 + 25
    LD A, (VAR_STATE)
    CP STATE_STAGE
    JR NZ, .hud_boss_name
    LD DE, str_stage_short
    CALL nametbl_DrawStr
    LD A, (VAR_BOSS_ID)
    ADD A, '1'
    LD (RAM_NAMETBL + 1 * 32 + 31), A
    JR .hud_bar
.hud_boss_name:
    LD A, (VAR_BOSS_ID)
    OR A
    LD DE, str_boss0_short
    JR Z, .draw_bname
    DEC A
    LD DE, str_boss1_short
    JR Z, .draw_bname
    DEC A
    LD DE, str_boss2_short
    JR Z, .draw_bname
    LD DE, str_boss3_short
.draw_bname:
    CALL nametbl_DrawStr

.hud_bar:
    ; 2. Boss HP Bar (or Stage Progress Bar during STATE_STAGE) on Row 2, Cols 25..31
    LD HL, RAM_NAMETBL + 2 * 32 + 25
    LD A, (VAR_BOSS_HP)
    LD C, A
    LD B, 7
.hp_lp:
    LD A, C
    CP 28
    JR NC, .hp_full
    CP 12
    JR NC, .hp_half
    LD (HL), $07
    JR .hp_next
.hp_half:
    LD (HL), $06
    LD C, 0
    JR .hp_next
.hp_full:
    LD (HL), $05
    LD A, C
    SUB 34
    JR NC, .sub_ok
    XOR A
.sub_ok:
    LD C, A
.hp_next:
    INC HL
    DJNZ .hp_lp

    ; 3. Boss Phase Stars centered on Row 5, Cols 27..29 (under centered "PHASE" on Cols 26..30):
    ;    - During STATE_STAGE (mid-stage): ☆☆☆ (0 lit stars)
    ;    - Phase 1 (VAR_BOSS_PHASE == 0): ★☆☆ (1 lit star)
    ;    - Phase 2 (VAR_BOSS_PHASE == 1): ★★☆ (2 lit stars)
    ;    - Phase 3 (VAR_BOSS_PHASE == 2): ★★★ (3 lit stars = Final Form!)
    LD HL, RAM_NAMETBL + 5 * 32 + 27
    LD A, (VAR_STATE)
    CP STATE_STAGE
    JR NZ, .ph_boss_stars
    LD A, $0B
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    JR .ph_done
.ph_boss_stars:
    LD A, (VAR_BOSS_PHASE)
    LD C, A                     ; C = 0, 1, or 2
    LD B, 0                     ; B = star index 0, 1, 2
.ph_lp:
    LD A, C
    CP B                        ; Carry clear iff C >= B (i.e. star index <= VAR_BOSS_PHASE)
    LD A, $0A                   ; Active Gold Star (★)
    JR NC, .ph_set
    LD A, $0B                   ; Inactive Star (☆)
.ph_set:
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 3
    JR C, .ph_lp
.ph_done:

    ; 4. Hi-Score (Row 8, Col 25..30)
    LD HL, RAM_NAMETBL + 8 * 32 + 25
    LD DE, VAR_HISCORE
    LD B, 6
    CALL hud_DrawDigits

    ; 5. Score (Row 11, Col 25..30)
    LD HL, RAM_NAMETBL + 11 * 32 + 25
    LD DE, VAR_SCORE
    LD B, 6
    CALL hud_DrawDigits

    ; 6. Graze X4 Multiplier Gauge (Row 13 Label + Row 14 7-segment bar = 14 half-steps!)
    ;    - Normal (0..13): Row 13 shows " GRAZE ", Row 14 shows progress bar
    ;    - MAX    (== 14): Row 13 shows "GRZ X4!", Row 14 flashes full glowing segments!
    LD A, (VAR_GRAZE_CNT)
    CP 14
    JR NC, .gr_show_x4
    LD HL, RAM_NAMETBL + 13 * 32 + 25
    LD DE, str_hud_grz_nrm
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 14 * 32 + 25
    LD A, (VAR_GRAZE_CNT)       ; 0..13 half-steps
    LD C, A
    LD B, 7
.gr_bar_lp:
    LD A, C
    CP 2
    JR NC, .gr_seg_full
    CP 1
    JR Z, .gr_seg_half
    LD (HL), $07                ; Empty bar segment
    JR .gr_seg_nx
.gr_seg_half:
    LD (HL), $06                ; Half bar segment
    LD C, 0
    JR .gr_seg_nx
.gr_seg_full:
    LD (HL), $05                ; Full bar segment
    LD A, C
    SUB 2
    LD C, A
.gr_seg_nx:
    INC HL
    DJNZ .gr_bar_lp
    JR .draw_power_crowns

.gr_show_x4:
    LD HL, RAM_NAMETBL + 13 * 32 + 25
    LD DE, str_hud_grz_x4
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 14 * 32 + 25
    LD A, (VAR_FRAME)
    AND 4
    LD A, $05                   ; Full glowing bar
    JR Z, .gr_x4_fill
    LD A, $06                   ; Shimmering pulse while X4 Score Bonus is active!
.gr_x4_fill:
    LD B, 7
.gr_x4_lp:
    LD (HL), A
    INC HL
    DJNZ .gr_x4_lp

.draw_power_crowns:
.draw_lives:
    ; Show active character name ("NORA   " or "NOVA   ") on Row 19, Col 25!
    LD HL, RAM_NAMETBL + 19 * 32 + 25
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD DE, str_hud_nora
    JR Z, .dr_hud_chr
    LD DE, str_hud_nova
.dr_hud_chr:
    CALL nametbl_DrawStr

    ; 7. Lives Icons (Row 20, Col 25..30) - or "GODMOD" if VAR_INVINC_MODE == 1!
    LD HL, RAM_NAMETBL + 20 * 32 + 25
    LD A, (VAR_INVINC_MODE)
    OR A
    JR Z, .norm_lives
    LD DE, str_hud_god
    CALL nametbl_DrawStr
    JR .draw_bombs
.norm_lives:
    LD A, (VAR_PL_LIVES)
    LD C, A
    LD B, 6
.lv_lp:
    LD A, C
    OR A
    JR Z, .lv_empty
    DEC C
    LD (HL), $08
    JR .lv_nx
.lv_empty:
    LD (HL), ' '
.lv_nx:
    INC HL
    DJNZ .lv_lp

.draw_bombs:
    ; 9. Bomb Icons (Row 22, Col 25..30)
    LD HL, RAM_NAMETBL + 22 * 32 + 25
    LD A, (VAR_PL_BOMBS)
    LD C, A
    LD B, 6
.bm_lp:
    LD A, C
    OR A
    JR Z, .bm_empty
    DEC C
    LD (HL), $09
    JR .bm_nx
.bm_empty:
    LD (HL), ' '
.bm_nx:
    INC HL
    DJNZ .bm_lp
    RET

hud_DrawDigits:
    LD A, (DE)
    ADD A, '0'
    LD (HL), A
    INC HL
    INC DE
    DJNZ hud_DrawDigits
    RET

; =============================================================================
; Score & Graze Math Routines
; =============================================================================
; Add A * 10 points to VAR_SCORE!
; - When Graze Gauge is MAX (VAR_GRAZE_CNT >= 14), ALL score gains are MULTIPLIED BY 4x!
; - Every 100,000 points (10万点エブリ): awards 1UP Extend (up to 5 lives) + Fanfare SE!
score_AddTens:
    PUSH BC
    PUSH DE
    PUSH HL
    LD D, A                     ; Save base tens amount in D
    LD A, (VAR_SCORE)           ; Remember 100,000s digit BEFORE adding (for 100k Every Extend!)
    PUSH AF
    LD E, 1                     ; Default multiplier = 1x
    LD A, (VAR_GRAZE_CNT)
    CP 14
    JR C, .sc_mult_lp
    LD E, 4                     ; GRAZE MAX ACTIVE -> 4x SCORE BONUS!
.sc_mult_lp:
    LD A, D
    LD HL, VAR_SCORE + 4
    ADD A, (HL)
.carry_lp:
    LD B, 0
.div10_lp:
    CP 10
    JR C, .rem_ok
    SUB 10
    INC B
    JR .div10_lp
.rem_ok:
    LD (HL), A
    LD A, B
    OR A
    JR Z, .next_mult
    DEC HL
    LD A, L
    CP (VAR_SCORE - 1) & $FF
    JR Z, .next_mult
    LD A, (HL)
    ADD A, B
    JR .carry_lp
.next_mult:
    DEC E
    JR NZ, .sc_mult_lp

    ; Check 100,000 pts EVERY EXTEND (10万点エブリ 1UP)!
    POP AF                      ; A = previous 100,000s digit
    LD HL, VAR_SCORE
    CP (HL)                     ; Did the 100,000s digit roll over?
    JR Z, .check_hi
    ; Awarded 1UP! (Max 5 lives so HUD icons stay clean)
    LD HL, VAR_PL_LIVES
    LD A, (HL)
    CP 5
    JR NC, .ext_sfx
    INC (HL)
.ext_sfx:
    LD A, 6                     ; SE 06: 1UP Extend Fanfare!
    CALL sfx_Trigger
.check_hi:
    LD HL, VAR_SCORE
    LD DE, VAR_HISCORE
    LD B, 6
.cmp_lp:
    LD A, (DE)
    CP (HL)
    JR C, .copy_hi
    JR NZ, .exit_sc
    INC HL
    INC DE
    DJNZ .cmp_lp
    JR .exit_sc
.copy_hi:
    LD HL, VAR_SCORE
    LD DE, VAR_HISCORE
    LD BC, 6
    LDIR
.exit_sc:
    POP HL
    POP DE
    POP BC
    RET

graze_Increment:
    PUSH HL
    LD HL, VAR_GRAZE_BCD + 3
    LD B, 4
.gr_lp:
    LD A, (HL)
    INC A
    CP 10
    JR C, .gr_ok
    LD (HL), 0
    DEC HL
    DJNZ .gr_lp
    JR .gr_pow
.gr_ok:
    LD (HL), A
.gr_pow:
    ; Graze X4 Multiplier Gauge (0..14):
    ;   - Fills +1 half-step per graze up to MAX (14)
    ;   - Once MAX (14), stays MAX and multiplies ALL score gains by 4x!
    ;   - Resets to 0 on BOM usage or Player Hit (Miss)!
    LD HL, VAR_GRAZE_CNT
    LD A, (HL)
    CP 14
    JR NC, .done_gr             ; Already at MAX (X4 active)!
    INC A
    LD (HL), A
    CP 14
    JR C, .done_gr
    LD A, 6                     ; SE 06: X4 Score Bonus Activated Fanfare!
    CALL sfx_Trigger
.done_gr:
    POP HL
    LD A, 5                     ; +50 pts (+200 pts while X4 active!)
    JP score_AddTens

; =============================================================================
; State 0: Opening Title Screen & Interactive Arcade Menu (With Starfield!)
; =============================================================================
enter_TitleState:
    LD A, STATE_TITLE
    LD (VAR_STATE), A
    XOR A
    LD (VAR_MENU_ROW), A
    CALL sat_ClearAll

    ; Load Boss preview graphic & Selected Character 32x48 Front Portrait!
    LD A, (VAR_GAME_MODE)
    OR A
    JR Z, .init_b0
    DEC A
.init_b0:
    LD (VAR_BOSS_ID), A
    CALL vdp_LoadBossTileset
    CALL vdp_LoadPlayerFrontTileset

    ; Start Hard Rock Title Overture BGM 01!
    LD HL, bgm_track_01
    CALL sound_PlayBGM
    RET

update_TitleState:
    ; 1. Render Scrolling Starfield across the entire 32x24 Opening Screen!
    CALL nametbl_ClearFullWithStars

    ; 2. Draw Top & Bottom Decorative Borders
    LD HL, RAM_NAMETBL + 0 * 32 + 2
    LD B, 28
.tb1:
    LD (HL), $12
    INC HL
    DJNZ .tb1
    LD HL, RAM_NAMETBL + 23 * 32 + 2
    LD B, 28
.tb2:
    LD (HL), $12
    INC HL
    DJNZ .tb2

    ; 3. Draw Title Banner ("=== DANMAKU ===")
    LD HL, RAM_NAMETBL + 1 * 32 + 7
    LD DE, str_title_1
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 2 * 32 + 4
    LD DE, str_title_2
    CALL nametbl_DrawStr

    ; 4A. Draw Selected Player 32x48 Front-View Portrait on Left (Rows 3..8, Cols 5..8, Tiles $C0..$D7 + 6 Overlay Sprites $7C..$90!)
    LD HL, RAM_NAMETBL + 3 * 32 + 5
    LD A, $C0
    LD C, 6
.t_prow:
    LD B, 4
.t_pcol:
    LD (HL), A
    INC HL
    INC A
    DJNZ .t_pcol
    LD DE, 28
    ADD HL, DE
    DEC C
    JR NZ, .t_prow

    ; Place 6 Front-View Skin/Gold Overlay Sprites ($7C..$90, Color 11) at X=40 (Col 5), Y=24 (Row 3 -> SAT_Y=23)
    LD HL, RAM_SAT
    LD B, 23                    ; SAT_Y = 24 - 1
    LD D, $7C                   ; First Front Overlay Sprite Pattern ($7C)
    LD C, 3                     ; 3 vertical bands of 16px
.tf_spr_row:
    ; Left 16x16 (X = 40)
    LD (HL), B
    INC HL
    LD (HL), 40
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 11                 ; Color 11 (Light Yellow / Face Skin / Bright Gold)
    INC HL
    LD A, D
    ADD A, 4
    LD D, A
    ; Right 16x16 (X = 56)
    LD (HL), B
    INC HL
    LD (HL), 56
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 11
    INC HL
    LD A, D
    ADD A, 4
    LD D, A
    LD A, B
    ADD A, 16
    LD B, A
    DEC C
    JR NZ, .tf_spr_row

    ; "VS" emblem between Player Portrait and Giant Boss (Row 5, Col 11)
    LD HL, RAM_NAMETBL + 5 * 32 + 11
    LD (HL), $56
    INC HL
    LD (HL), $53

    ; 4B. Draw Giant Boss Graphic on Right (Rows 4..7, Cols 15..22, Tiles $60..$7F)
    LD HL, RAM_NAMETBL + 4 * 32 + 15
    LD A, $60
    LD C, 4
.t_brow:
    LD B, 8
.t_bcol:
    LD (HL), A
    INC HL
    INC A
    DJNZ .t_bcol
    LD DE, 24
    ADD HL, DE
    DEC C
    JR NZ, .t_brow

    ; 5. Draw 6-Row Menu Options (Rows 10, 12, 14, 16, 18, 20)
    ; Row 10 (0): START DANMAKU BATTLE!
    LD HL, RAM_NAMETBL + 10 * 32 + 6
    LD DE, str_menu_start
    CALL nametbl_DrawStr

    ; Row 12 (1): PLAYER (<NORA (RED)> / <NOVA (GRN)>)
    LD HL, RAM_NAMETBL + 12 * 32 + 4
    LD DE, str_menu_ship
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 12 * 32 + 15
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD DE, str_ship_laser
    JR Z, .dr_sh
    LD DE, str_ship_wide
.dr_sh:
    CALL nametbl_DrawStr

    ; Row 14 (2): DIFFICULTY (< NOVICE  > / < NORMAL  > / <  HELL   >)
    LD HL, RAM_NAMETBL + 14 * 32 + 4
    LD DE, str_menu_diff
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 14 * 32 + 15
    LD A, (VAR_DIFFICULTY)
    OR A
    LD DE, str_diff_norm
    JR Z, .dr_df
    DEC A
    LD DE, str_diff_hard
    JR Z, .dr_df
    LD DE, str_diff_luna
.dr_df:
    CALL nametbl_DrawStr

    ; Row 16 (3): BOSS MODE (<BOSS RUSH> / <1:SERAPH > .. <4:VESPA  >)
    LD HL, RAM_NAMETBL + 16 * 32 + 4
    LD DE, str_menu_mode
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 16 * 32 + 15
    LD A, (VAR_GAME_MODE)
    OR A
    LD DE, str_mode_rush
    JR Z, .dr_md
    DEC A
    LD DE, str_mode_b1
    JR Z, .dr_md
    DEC A
    LD DE, str_mode_b2
    JR Z, .dr_md
    DEC A
    LD DE, str_mode_b3
    JR Z, .dr_md
    LD DE, str_mode_b4
.dr_md:
    CALL nametbl_DrawStr

    ; Row 18 (4): INVINCIBLE (<  OFF    > / <ON(VIEW) >)
    LD HL, RAM_NAMETBL + 18 * 32 + 4
    LD DE, str_menu_inv
    CALL nametbl_DrawStr
    LD HL, RAM_NAMETBL + 18 * 32 + 15
    LD A, (VAR_INVINC_MODE)
    OR A
    LD DE, str_inv_off
    JR Z, .dr_inv
    LD DE, str_inv_on
.dr_inv:
    CALL nametbl_DrawStr

    ; Row 20 (5): SOUND TEST
    LD HL, RAM_NAMETBL + 20 * 32 + 11
    LD DE, str_menu_snd
    CALL nametbl_DrawStr

    ; Row 22: Controls guide
    LD HL, RAM_NAMETBL + 22 * 32 + 3
    LD DE, str_title_ctrl
    CALL nametbl_DrawStr

    ; 6. Draw Menu Cursor ($13) at Row (10 + VAR_MENU_ROW * 2), Col 2
    LD A, (VAR_MENU_ROW)
    ADD A, A
    ADD A, 10
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_NAMETBL + 2
    ADD HL, DE
    LD (HL), $13

    ; 7. Handle Menu Navigation (UP / DOWN / LEFT / RIGHT / FIRE)
    LD A, (VAR_INPUT_EDGE)
    LD D, A
    BIT 0, D                    ; UP
    JR Z, .chk_mdn
    LD A, (VAR_MENU_ROW)
    OR A
    JR NZ, .m_up_ok
    LD A, 6
.m_up_ok:
    DEC A
    LD (VAR_MENU_ROW), A
    LD A, 3
    CALL sfx_Trigger
    JP main_loop

.chk_mdn:
    BIT 1, D                    ; DOWN
    JR Z, .chk_mlr
    LD A, (VAR_MENU_ROW)
    INC A
    CP 6
    JR C, .m_dn_ok
    XOR A
.m_dn_ok:
    LD (VAR_MENU_ROW), A
    LD A, 3
    CALL sfx_Trigger
    JP main_loop

.chk_mlr:
    ; Check LEFT (Bit 2) or RIGHT (Bit 3)
    LD A, D
    AND $0C
    JP Z, .chk_mfire
    LD C, 1
    BIT 2, D
    JR Z, .dir_ok
    LD C, $FF                   ; -1 for LEFT
.dir_ok:
    LD A, (VAR_MENU_ROW)
    CP 1
    JR Z, .chg_ship
    CP 2
    JR Z, .chg_diff
    CP 3
    JR Z, .chg_mode
    CP 4
    JR Z, .chg_inv
    JP .chk_mfire

.chg_ship:
    LD A, (VAR_SHIP_TYPE)
    XOR 1
    LD (VAR_SHIP_TYPE), A
    CALL vdp_LoadPlayerFrontTileset
    LD A, 6
    CALL sfx_Trigger
    JP main_loop

.chg_inv:
    LD A, (VAR_INVINC_MODE)
    XOR 1
    LD (VAR_INVINC_MODE), A
    LD A, 6
    CALL sfx_Trigger
    JP main_loop

.chg_diff:
    LD A, (VAR_DIFFICULTY)
    ADD A, C
    CP 3
    JR C, .df_set
    BIT 7, A
    LD A, 2
    JR NZ, .df_set
    XOR A
.df_set:
    LD (VAR_DIFFICULTY), A
    LD A, 3
    CALL sfx_Trigger
    JP main_loop

.chg_mode:
    LD A, (VAR_GAME_MODE)
    ADD A, C
    CP 5
    JR C, .md_set
    BIT 7, A
    LD A, 4
    JR NZ, .md_set
    XOR A
.md_set:
    LD (VAR_GAME_MODE), A
    ; Update preview Boss graphic on Title Screen when switching practice target!
    OR A
    JR Z, .prev_b0
    DEC A
    JR .load_prev
.prev_b0:
    XOR A
.load_prev:
    LD (VAR_BOSS_ID), A
    CALL vdp_LoadBossTileset
    LD A, 3
    CALL sfx_Trigger
    JP main_loop

.chk_mfire:
    LD A, D
    AND $30                     ; FIRE or BOMB pressed
    JP Z, main_loop

    ; If cursor is on Row 5 (SOUND TEST), enter Sound Test State!
    LD A, (VAR_MENU_ROW)
    CP 5
    JR NZ, .start_new_game
    CALL enter_SndTestState
    JP main_loop

.start_new_game:
    ; Start Boss Rush / Boss Practice ALWAYS AT FULL POWER (LV.3)!
    LD A, 3
    LD (VAR_PL_LIVES), A
    LD A, 3
    LD (VAR_PL_BOMBS), A
    LD A, 3                     ; Always Full Power (no power-up items needed)!
    LD (VAR_PL_POWER), A
    XOR A
    LD (VAR_GRAZE_CNT), A

    ; Zero Score and Graze BCD
    LD HL, VAR_SCORE
    LD B, 6
.z_sc:
    LD (HL), 0
    INC HL
    DJNZ .z_sc
    LD HL, VAR_GRAZE_BCD
    LD B, 4
.z_gr:
    LD (HL), 0
    INC HL
    DJNZ .z_gr

    ; Dispatch by VAR_GAME_MODE (0 = <BOSS RUSH>, 1..4 = Individual Boss 0..3):
    LD A, (VAR_GAME_MODE)
    OR A
    JR Z, .mode_rush
    DEC A
    LD (VAR_BOSS_ID), A
    CALL enter_IntroState
    JP main_loop
.mode_rush:
    XOR A
    LD (VAR_BOSS_ID), A
    CALL enter_IntroState
    JP main_loop

; =============================================================================
; State 6: SOUND TEST Mode (With Live 3-Ch VU Level Meters & Pure SE Isolation!)
; =============================================================================
enter_SndTestState:
    LD A, STATE_SNDTEST
    LD (VAR_STATE), A
    XOR A
    LD (VAR_SND_CURSOR), A
    LD (VAR_SND_BGM_ID), A
    LD (VAR_SND_SE_ID), A
    CALL sat_ClearAll
    ; Stop Title BGM on entry so Sound Test starts silent!
    JP sound_StopBGM

update_SndTestState:
    ; Keep scrolling starfield in Sound Test too!
    CALL nametbl_ClearFullWithStars

    ; Draw Borders & Header
    LD HL, RAM_NAMETBL + 1 * 32 + 2
    LD B, 28
.sb1:
    LD (HL), $12
    INC HL
    DJNZ .sb1
    LD HL, RAM_NAMETBL + 22 * 32 + 2
    LD B, 28
.sb2:
    LD (HL), $12
    INC HL
    DJNZ .sb2

    LD HL, RAM_NAMETBL + 3 * 32 + 8
    LD DE, str_snd_hdr
    CALL nametbl_DrawStr

    ; Row 7: BGM Track Selector (01..06)
    LD HL, RAM_NAMETBL + 7 * 32 + 4
    LD DE, str_snd_bgm
    CALL nametbl_DrawStr
    LD A, (VAR_SND_BGM_ID)
    ADD A, '1'
    LD (RAM_NAMETBL + 7 * 32 + 17), A

    ; Row 9: BGM Title Name
    LD HL, RAM_NAMETBL + 9 * 32 + 5
    LD A, (VAR_SND_BGM_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, tbl_bgm_names
    ADD IX, DE
    LD E, (IX + 0)
    LD D, (IX + 1)
    CALL nametbl_DrawStr

    ; Row 12: SE Selector (01..08)
    LD HL, RAM_NAMETBL + 12 * 32 + 4
    LD DE, str_snd_se
    CALL nametbl_DrawStr
    LD A, (VAR_SND_SE_ID)
    ADD A, '1'
    LD (RAM_NAMETBL + 12 * 32 + 17), A

    ; Row 14: SE Name
    LD HL, RAM_NAMETBL + 14 * 32 + 5
    LD A, (VAR_SND_SE_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, tbl_se_names
    ADD IX, DE
    LD E, (IX + 0)
    LD D, (IX + 1)
    CALL nametbl_DrawStr

    ; Rows 16..18: Live 3-Channel PSG VU Level Meters!
    LD HL, RAM_NAMETBL + 16 * 32 + 5
    LD DE, str_vu_cha
    CALL nametbl_DrawStr
    LD A, (VAR_CHA_VOL)
    LD HL, RAM_NAMETBL + 16 * 32 + 14
    CALL snd_DrawVUBar

    LD HL, RAM_NAMETBL + 17 * 32 + 5
    LD DE, str_vu_chb
    CALL nametbl_DrawStr
    LD A, (VAR_CHB_VOL)
    LD HL, RAM_NAMETBL + 17 * 32 + 14
    CALL snd_DrawVUBar

    LD HL, RAM_NAMETBL + 18 * 32 + 5
    LD DE, str_vu_chc
    CALL nametbl_DrawStr
    LD A, (VAR_CHC_VOL)
    LD HL, RAM_NAMETBL + 18 * 32 + 14
    CALL snd_DrawVUBar

    ; Row 20: EXIT TO TITLE
    LD HL, RAM_NAMETBL + 20 * 32 + 6
    LD DE, str_snd_exit
    CALL nametbl_DrawStr

    ; Draw Cursor ($13) at Row 7, 12, or 20
    LD A, (VAR_SND_CURSOR)
    OR A
    LD L, 7
    JR Z, .sc_row
    DEC A
    LD L, 12
    JR Z, .sc_row
    LD L, 20
.sc_row:
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_NAMETBL + 2
    ADD HL, DE
    LD (HL), $13

    ; Handle Input in Sound Test
    LD A, (VAR_INPUT_EDGE)
    LD D, A
    BIT 5, D                    ; BOMB button -> quick exit to Title
    JR Z, .st_chk_up
    CALL enter_TitleState
    JP main_loop
.st_chk_up:
    BIT 0, D                    ; UP
    JR Z, .st_dn
    LD A, (VAR_SND_CURSOR)
    OR A
    JR NZ, .st_uok
    LD A, 3
.st_uok:
    DEC A
    LD (VAR_SND_CURSOR), A
    CP 1
    CALL Z, sound_StopBGM
    JP main_loop

.st_dn:
    BIT 1, D                    ; DOWN
    JR Z, .st_lr
    LD A, (VAR_SND_CURSOR)
    INC A
    CP 3
    JR C, .st_dok
    XOR A
.st_dok:
    LD (VAR_SND_CURSOR), A
    CP 1
    CALL Z, sound_StopBGM
    JP main_loop

.st_lr:
    LD A, D
    AND $0C
    JR Z, .st_fire
    LD C, 1
    BIT 2, D
    JR Z, .st_dir
    LD C, $FF
.st_dir:
    LD A, (VAR_SND_CURSOR)
    OR A
    JR Z, .st_chg_bgm
    CP 1
    JR Z, .st_chg_se
    JR .st_fire

.st_chg_bgm:
    LD A, (VAR_SND_BGM_ID)
    ADD A, C
    CP 7
    JR C, .sbgm_ok
    BIT 7, A
    LD A, 6
    JR NZ, .sbgm_ok
    XOR A
.sbgm_ok:
    LD (VAR_SND_BGM_ID), A
    CALL snd_PlaySelectedBGM
    JP main_loop

.st_chg_se:
    LD A, (VAR_SND_SE_ID)
    ADD A, C
    CP 8
    JR C, .sse_ok
    BIT 7, A
    LD A, 7
    JR NZ, .sse_ok
    XOR A
.sse_ok:
    LD (VAR_SND_SE_ID), A
    ; Stop BGM when testing SE so only the SE is heard!
    CALL sound_StopBGM
    LD A, (VAR_SND_SE_ID)
    INC A
    CALL sfx_Trigger
    JP main_loop

.st_fire:
    BIT 4, D
    JP Z, main_loop
    LD A, (VAR_SND_CURSOR)
    OR A
    JR Z, .play_b
    DEC A
    JR Z, .play_s
    CALL enter_TitleState
    JP main_loop
.play_b:
    CALL snd_PlaySelectedBGM
    JP main_loop
.play_s:
    ; Stop BGM when triggering SE so only the SE is heard!
    CALL sound_StopBGM
    LD A, (VAR_SND_SE_ID)
    INC A
    CALL sfx_Trigger
    JP main_loop

snd_PlaySelectedBGM:
    LD A, (VAR_SND_BGM_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, tbl_bgm_ptrs
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    JP sound_PlayBGM

snd_DrawVUBar:
    ; A = volume (0..15), HL = RAM_NAMETBL dest (draws 8 segments)
    SRL A                       ; 0..7
    LD C, A
    LD B, 8
.vu_lp:
    LD A, C
    OR A
    JR Z, .vu_emp
    DEC C
    LD (HL), $05                ; Glowing bar segment
    JR .vu_nx
.vu_emp:
    LD (HL), $07                ; Empty bar segment
.vu_nx:
    INC HL
    DJNZ .vu_lp
    RET

; =============================================================================
; State 1: Boss Stage Intro Banner (Starfield still ON during Intro!)
; =============================================================================
enter_IntroState:
    LD A, STATE_INTRO
    LD (VAR_STATE), A
    LD A, 90
    LD (VAR_STATE_TMR), A

    CALL sat_ClearAll
    CALL nametbl_ClearAll
    CALL hud_InitStatic
    CALL vdp_LoadBossTileset

    ; Center Player 32x48 Pure-Sprite Deka-Chara (Head Core at 96, 136; range Y=74..172)
    LD A, (VAR_PL_Y)
    CP 74
    JR C, .reset_pl_pos
    CP 173
    JR C, .keep_pl_pos
.reset_pl_pos:
    LD A, 96
    LD (VAR_PL_X), A
    LD A, 136
    LD (VAR_PL_Y), A
.keep_pl_pos:
    XOR A
    LD (VAR_PL_INVINC), A
    LD (VAR_PL_RESPAWN), A
    LD (VAR_PL_BOMB_TMR), A
    LD (VAR_BOSS_PHASE), A
    LD (VAR_BOSS_ANG1), A
    LD (VAR_BOSS_ANG2), A
    LD (VAR_BOSS_TMR), A
    LD (VAR_BOSS_MV_TMR), A
    LD (VAR_LASER_STATE), A
    LD A, 240
    LD (VAR_BOSS_HP), A
    LD (VAR_BOSS_MAXHP), A
    LD A, 8
    LD (VAR_BOSS_COL), A
    LD A, 96
    LD (VAR_BOSS_CX), A
    LD A, 0
    LD (VAR_BOSS_ROW), A
    LD A, 22
    LD (VAR_BOSS_CY), A

    CALL bullets_ClearAll
    CALL pshots_ClearAll
    CALL esprites_ClearAll

    ; Silence Stage BGM during Warning Intro so the "BEEP! BEEP! BEEEEEEEP!" alarm cuts through!
    CALL sound_StopBGM
    RET

update_IntroState:
    ; Keep scrolling starfield during Intro before Danmaku starts!
    CALL nametbl_ClearPlayfieldWithStars
    CALL sat_ClearAll

    ; Dramatic Boss Entrance Sequence:
    ;   TMR 90..39: Empty starfield + flashing WARNING banner & first two klaxon beeps!
    ;   TMR 38..1 : Boss descends from top of screen (ROW 0 -> ROW 1 -> ROW 2) during long klaxon!
    LD A, (VAR_STATE_TMR)
    CP 39
    JR NC, .boss_not_yet
    LD B, 0
    LD C, 22
    CP 26
    JR NC, .set_intro_row
    LD B, 1
    LD C, 30
    CP 13
    JR NC, .set_intro_row
    LD B, 2
    LD C, 38
.set_intro_row:
    LD A, B
    LD (VAR_BOSS_ROW), A
    LD A, C
    LD (VAR_BOSS_CY), A
    CALL boss_DrawBGBody
    CALL boss_DrawOverlaySprites
.boss_not_yet:
    CALL hud_UpdateDynamic

    ; Arcade Warning Klaxon Rhythm ("ビーッ！ ビーッ！ ビーーーーーッ！！")
    ;   TMR 88: Short Beep 1 (14 frames)
    ;   TMR 62: Short Beep 2 (14 frames)
    ;   TMR 38, 28, 18: Long sustained Beep 3 (36 frames!)
    LD A, (VAR_STATE_TMR)
    CP 88
    JR Z, .trig_warn_beep
    CP 62
    JR Z, .trig_warn_beep
    CP 38
    JR Z, .trig_warn_beep
    CP 28
    JR Z, .trig_warn_beep
    CP 18
    JR NZ, .no_warn_beep
.trig_warn_beep:
    LD A, 5                     ; SE 05: Piercing Warning Klaxon!
    CALL sfx_Trigger
.no_warn_beep:

    LD A, (VAR_FRAME)
    AND $08
    JR NZ, .skip_warn
    LD HL, RAM_NAMETBL + 10 * 32 + 2
    LD DE, str_warning
    CALL nametbl_DrawStr
.skip_warn:
    LD HL, RAM_NAMETBL + 12 * 32 + 1
    LD A, (VAR_BOSS_ID)
    OR A
    LD DE, str_title_b1
    JR Z, .dr_bn
    DEC A
    LD DE, str_title_b2
    JR Z, .dr_bn
    DEC A
    LD DE, str_intro_b3
    JR Z, .dr_bn
    LD DE, str_intro_b4
.dr_bn:
    CALL nametbl_DrawStr

    CALL player_DrawSprites

    LD HL, VAR_STATE_TMR
    DEC (HL)
    JP NZ, main_loop

    ; Transition to Active Danmaku Battle -> Start Boss BGM & Pitch-Black Background!
    LD A, (VAR_BOSS_ID)
    OR A
    LD HL, bgm_track_02
    JR Z, .set_boss_bgm
    DEC A
    LD HL, bgm_track_03
    JR Z, .set_boss_bgm
    LD HL, bgm_track_04
.set_boss_bgm:
    CALL sound_PlayBGM
    CALL hud_InitStatic
    LD A, STATE_BATTLE
    LD (VAR_STATE), A
    JP main_loop

; =============================================================================
; State 2: Active Danmaku Boss Battle (PITCH-BLACK BACKGROUND - NO STARS!)
; =============================================================================
update_BattleState:
    ; 1. Clear 24x24 Playfield to Pitch Black ($00) - Zero Stars for Pure Bullet Visibility!
    CALL nametbl_ClearPlayfieldBlack
    CALL sat_ClearAll

    ; 2. Update Player Movement, Shooting (Laser Focus / Wide), & Hyper-Nova Bomb
    CALL player_Update

    ; 3. Update Boss Movement & Danmaku Pattern Spawners
    CALL boss_Update

    ; 4. Render Giant 64x32 Boss Body (Top 1/3) & Player 32x48 Deka-Chara Body (Bottom 2/3) into RAM_NAMETBL
    CALL boss_DrawBGBody

    ; 5. Render Boss Mega-Laser Warning Sight / Active Beam
    CALL boss_UpdateAndDrawLaser

    ; 6. Update & Plot all 64 BG Danmaku Bullets
    CALL bullets_UpdateAndPlot

    ; 7. Draw Active Hyper-Nova Bomb Shockwave Ring
    CALL bomb_DrawBGShockwave

    ; 8. Update & Draw Player Shots (Hardware Sprites 2..7)
    CALL pshots_UpdateAndDraw

    ; 9. Update & Draw Boss Hardware Sprite Overlays (Core + Orbiting Bit Pods: Sprites 8..13)
    CALL boss_DrawOverlaySprites

    ; 10. Update & Draw Large 16x16 Enemy Sprite Projectiles & Explosions (Sprites 14..21)
    CALL esprites_UpdateAndDraw

    ; 11. Draw Player Ship & Glowing 2x2 Hitbox Core (Sprites 0 & 1)
    CALL player_DrawSprites

    ; 12. Update Right-Side Arcade HUD Panel
    CALL hud_UpdateDynamic

    ; 13. If player lost their last life during this frame, enter Game Over cleanly!
    LD A, (VAR_PL_LIVES)
    OR A
    CALL Z, enter_GameOverState

    JP main_loop

; =============================================================================
; Player Ship Update, Bottom-Center Respawn Entry, Dual Weapons & Bomb
; =============================================================================
player_Update:
    ; 1. Check if Player is in Respawn Sequence (VAR_PL_RESPAWN > 0):
    ;    - 60..31 (30 frames = 0.5s): Explosion pause (hidden, bullets kept clear!)
    ;    - 30..1  (30 frames = 0.5s): 32x48 Sorceress slides up from Bottom Center (Y=164 -> 150)!
    LD A, (VAR_PL_RESPAWN)
    OR A
    JR Z, .normal_active
    DEC A
    LD (VAR_PL_RESPAWN), A
    CP 30
    JR NC, .respawn_wait
    ; Frames 29..0: Slide up from Bottom-Center (X = 96, Y = 150 + (A >> 1))
    SRL A
    LD B, A
    LD A, 96
    LD (VAR_PL_X), A
    LD A, 150
    ADD A, B
    LD (VAR_PL_Y), A
    RET
.respawn_wait:
    ; Keep bullets clear during the 0.5s death pause so player never spawns into a wall!
    CALL bullets_ClearAll
    RET

.normal_active:
    LD A, (VAR_PL_INVINC)
    OR A
    JR Z, .no_inv
    DEC A
    LD (VAR_PL_INVINC), A
.no_inv:

    ; Character-Distinct Walk Speed in Bottom 2/3 Arena (Y = 88..164, X = 20..171):
    ;   - NORA (RED, VAR_SHIP_TYPE == 0): Standard 2 px/f walk (1 px/f while holding Focus Laser!)
    ;   - NOVA (GRN, VAR_SHIP_TYPE == 1): Fast     3 px/f walk (1..2 px/f while holding Focus Laser!)
    LD A, (VAR_INPUT)
    LD D, A
    LD A, (VAR_SHIP_TYPE)
    OR A
    JR NZ, .nova_spd
    ; NORA (RED): 2 px/f normal, 1 px/f focus
    LD C, 2
    LD A, D
    AND $50
    JR Z, .spd_ok
    LD C, 1
    JR .spd_ok
.nova_spd:
    ; NOVA (GRN): 3 px/f normal, 1..2 px/f focus
    LD C, 3
    LD A, D
    AND $50
    JR Z, .spd_ok
    LD A, (VAR_FRAME)
    AND 1
    INC A
    LD C, A
.spd_ok:
    BIT 0, D
    JR Z, .chk_dn
    LD A, (VAR_PL_Y)
    SUB C
    CP 74                       ; Top of Bottom 2/3 (Head Core Y = 74 -> Y_top = 64!)
    JR NC, .set_up
    LD A, 74
.set_up:
    LD (VAR_PL_Y), A
.chk_dn:
    BIT 1, D
    JR Z, .chk_lt
    LD A, (VAR_PL_Y)
    ADD A, C
    CP 172                      ; Bottom of arena (Head Core Y = 172!)
    JR C, .set_dn
    LD A, 172
.set_dn:
    LD (VAR_PL_Y), A
.chk_lt:
    BIT 2, D
    JR Z, .chk_rt
    LD A, (VAR_PL_X)
    SUB C
    CP 16                       ; Left wall for 32x48 sprite body (X_core = 16 -> X_left = 2)
    JR NC, .set_lt
    LD A, 16
.set_lt:
    LD (VAR_PL_X), A
.chk_rt:
    BIT 3, D
    JR Z, .chk_bomb
    LD A, (VAR_PL_X)
    ADD A, C
    CP 173                      ; Right wall for 32x48 sprite body (X_core = 172 -> X_left = 158)
    JR C, .set_rt
    LD A, 172
.set_rt:
    LD (VAR_PL_X), A

.chk_bomb:
    LD A, (VAR_PL_BOMB_TMR)
    OR A
    JR Z, .try_new_bomb
    DEC A
    LD (VAR_PL_BOMB_TMR), A
    CALL bullets_ClearAll
    RET                         ; Cannot fire Focus Laser while BOM shockwave is active (no BOM+Laser brute-forcing!)

.try_new_bomb:
    LD A, (VAR_INPUT_EDGE)
    BIT 5, A
    JR Z, .chk_fire
    LD A, (VAR_PL_BOMBS)
    OR A
    JR Z, .chk_fire
    ; In Invincible Appreciation Mode, bombs are infinite!
    LD B, A
    LD A, (VAR_INVINC_MODE)
    OR A
    LD A, B
    JR NZ, .keep_bombs
    DEC A
    LD (VAR_PL_BOMBS), A
.keep_bombs:
    LD A, 40
    LD (VAR_PL_BOMB_TMR), A
    LD A, 60                    ; 1.0s defensive BOM invincibility (prevents free phase-skip!)
    LD (VAR_PL_INVINC), A
    LD A, 25
    LD (VAR_SHAKE_TMR), A
    CALL bomb_VaporizeBullets
    LD A, 45                    ; 45 raw armor pts (~15..22 HP defensive chip damage, not a free phase kill!)
    CALL boss_ApplyDamage
    LD A, 7                     ; SE 07: Mega Explosion
    JP sfx_Trigger

.chk_fire:
    LD A, (VAR_PL_SHOT_TMR)
    OR A
    JR Z, .can_fire
    DEC A
    LD (VAR_PL_SHOT_TMR), A
    RET
.can_fire:
    ; Hold SPACE/Z -> Seamless Connected Vertical Laser Beam (2-frame cd @ 8 px/f = exact 16px pitch!)
    ; Released     -> Character-Distinct Auto-Fire Wide Volley (5-frame cd)!
    LD A, (VAR_INPUT)
    BIT 4, A
    JR Z, .auto_wide
    LD A, 1                     ; TMR=1 -> fires every 2nd frame (2 * 8 px/f = exact 16px seamless beam!)
    LD (VAR_PL_SHOT_TMR), A
    CALL pshots_SpawnLaserFocus
    LD A, 2                     ; SE 02: Focus Laser Pulse
    JP sfx_Trigger
.auto_wide:
    LD A, 5
    LD (VAR_PL_SHOT_TMR), A
    CALL pshots_SpawnWideVolley
    LD A, 1                     ; SE 01: Wide Plasma Shot
    JP sfx_Trigger

player_Hit:
    ; In Invincible Appreciation Mode (VAR_INVINC_MODE == 1), never die, never blink,
    ; and DO NOT clear bullets so the player can watch the full danmaku pattern undisturbed!
    LD A, (VAR_INVINC_MODE)
    OR A
    RET NZ

    ; Also ignore hit if currently in Respawn Sequence or Flashing Invincibility!
    LD A, (VAR_PL_RESPAWN)
    OR A
    RET NZ
    LD A, (VAR_PL_INVINC)
    OR A
    RET NZ

    ; Save IX, IY, BC, DE, HL so caller loops (bullets_UpdateAndPlot / esprites_UpdateAndDraw)
    ; NEVER have their index pointers corrupted!
    PUSH IX
    PUSH IY
    PUSH HL
    PUSH DE
    PUSH BC

    ; Check NORVICE Mode (VAR_DIFFICULTY == 0) AUTO-BOMB!
    ; On NORVICE: if the player has >= 1 bomb when hit, automatically trigger HYPER NOVA BOMB
    ; instead of losing a life!
    ; On HARD (1) & LUNATIC (2): getting hit ALWAYS costs a life even if you have bombs!
    LD A, (VAR_DIFFICULTY)
    OR A
    JR NZ, .no_autobomb
    LD A, (VAR_PL_BOMBS)
    OR A
    JR Z, .no_autobomb
    ; Trigger AUTO-BOMB!
    DEC A
    LD (VAR_PL_BOMBS), A
    LD A, 40
    LD (VAR_PL_BOMB_TMR), A
    LD A, 60
    LD (VAR_PL_INVINC), A
    LD A, 25
    LD (VAR_SHAKE_TMR), A
    XOR A
    LD (VAR_LASER_STATE), A
    CALL bomb_VaporizeBullets
    LD A, 45
    CALL boss_ApplyDamage
    LD A, 7                     ; SE 07: Auto-Bomb Mega Explosion!
    CALL sfx_Trigger
    JR .hit_exit

.no_autobomb:
    ; Clear enemy bullets, enemy sprite projectiles, and cancel any active Boss Mega-Laser!
    CALL bullets_ClearAll
    CALL esprites_ClearAll
    XOR A
    LD (VAR_LASER_STATE), A

    ; Spawn explosion at the exact position where the player was hit
    LD A, (VAR_PL_X)
    LD B, A
    LD A, (VAR_PL_Y)
    LD C, A
    CALL esprites_SpawnExplosion

    LD A, 25
    LD (VAR_SHAKE_TMR), A
    LD A, 8                     ; SE 08: Player Crash
    CALL sfx_Trigger

    LD HL, VAR_PL_LIVES
    DEC (HL)
    JR Z, .hit_exit

    ; Refill bomb stock to at least 3 for the new ship (classic arcade rule)
    LD A, (VAR_PL_BOMBS)
    CP 3
    JR NC, .bombs_ok
    LD A, 3
    LD (VAR_PL_BOMBS), A
.bombs_ok:
    ; Miss ALWAYS resets the Graze X4 Multiplier Gauge to 0 on all difficulties!
    ; Player Ship ALWAYS stays at FULL POWER (LV.3) in Boss Rush Edition!
    XOR A
    LD (VAR_GRAZE_CNT), A
    LD A, 3
    LD (VAR_PL_POWER), A
.pw_pen_done:
    ; Start 60-frame (1.0s) Respawn Sequence:
    ;   - 30 frames death pause (ship off-screen)
    ;   - 30 frames automatic slide-in from Bottom Center (X=96, Y=192 -> 162)
    ; Followed by 180 frames (3.0 full seconds!) of Flashing Barrier Invincibility!
    LD A, 60
    LD (VAR_PL_RESPAWN), A
    LD A, 105                   ; 30f slide-in + 75f (1.25s) active invincibility (no brute-force tanking!)
    LD (VAR_PL_INVINC), A
    LD A, 96
    LD (VAR_PL_X), A
    LD A, 164
    LD (VAR_PL_Y), A

.hit_exit:
    POP BC
    POP DE
    POP HL
    POP IY
    POP IX
    RET

player_DrawSprites:
    ; Hide player during the first 30 frames of respawn (explosion pause: 60..31)
    LD A, (VAR_PL_RESPAWN)
    CP 31
    RET NC
    OR A
    JR NZ, .respawn_blink

    ; Blink clearly when in 3-second post-respawn invincibility (VAR_PL_INVINC > 0)
    LD A, (VAR_PL_INVINC)
    OR A
    JR Z, .draw_normal_ship
.respawn_blink:
    LD A, (VAR_FRAME)
    AND $02
    RET NZ
.draw_normal_ship:
    ; =========================================================================
    ; 100% PURE-SPRITE 32x48 NORA/NOVA RENDERER (1-Pixel Precision, Max 4/Line!)
    ;   Head-Centered 2x2 Core is at (VAR_PL_X, VAR_PL_Y) = (X_left + 14, Y_top + 10)
    ;   -> X_left    = VAR_PL_X - 14
    ;   -> SAT_Y_top = (VAR_PL_Y - 10) - 1 = VAR_PL_Y - 11
    ; =========================================================================
    ; 1. Slot 0 (Highest Priority): Glowing Head-Centered 2x2 Hitbox Core (Pattern $04)
    LD HL, RAM_SAT
    LD A, (VAR_PL_Y)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (VAR_PL_X)
    SUB 8
    LD (HL), A
    INC HL
    LD (HL), $04
    INC HL
    LD A, (VAR_FRAME)
    AND 4
    LD A, 15                    ; Pure White Core flash
    JR Z, .c0_ok
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD A, 7                     ; Cyan core pulse for NORA
    JR Z, .c0_ok
    LD A, 3                     ; Light Emerald core pulse for NOVA
.c0_ok:
    LD (HL), A
    INC HL

    ; Compute B = SAT_Y_top (VAR_PL_Y - 11), C = X_left (VAR_PL_X - 14)
    LD A, (VAR_PL_Y)
    SUB 11
    LD B, A
    LD A, (VAR_PL_X)
    SUB 14
    LD C, A

    ; Determine D = Gold Color (10 for Hair/Staff Frame, 15 on invinc flash)
    ;           E = Cloak/Gem Color (8 Red for NORA, 2 Green for NOVA, 15 on invinc flash)
    LD D, 10
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD E, 8                     ; NORA = Medium Crimson Red (8)
    JR Z, .col_selected
    LD E, 2                     ; NOVA = Medium Emerald Green (2)
.col_selected:
    LD A, (VAR_PL_INVINC)
    OR A
    JR Z, .cols_ready
    LD A, (VAR_FRAME)
    AND 4
    JR Z, .cols_ready
    LD D, 15
    LD E, 15
.cols_ready:

    ; --- TOP BAND (Y_top + 0..15): 4 Sprites on Scanline (Slot 0 Core + Slot 1 Q0 Gold + Slot 21 Q1 Gold + Slot 22 Q1 Gem) ---
    ; Slot 1: Q0 Top-Left Gold Hair (X_left, SAT_Y_top, Pattern $50, Color D=10)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), $50
    INC HL
    LD (HL), D

    ; Jump to Slots 21..30 for the remaining 10 sprites of the 32x48 Pure-Sprite Body!
    LD HL, RAM_SAT + 21 * 4

    ; Slot 21: Q1 Top-Right Gold Hair & Staff Frame (X_left + 16, SAT_Y_top, Pattern $54, Color D=10)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $54
    INC HL
    LD (HL), D
    INC HL

    ; Slot 22: Q1 Top-Right Staff Gem (X_left + 16, SAT_Y_top, Pattern $68, Color E=8/2)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $68
    INC HL
    LD (HL), E
    INC HL

    ; --- MIDDLE BAND (Y_top + 16..31): 4 Sprites on Scanline (Slots 23..26) ---
    LD A, B
    ADD A, 16
    LD B, A

    ; Slot 23: Q2 Mid-Left Gold Hair (X_left, SAT_Y_top + 16, Pattern $58, Color D=10)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), $58
    INC HL
    LD (HL), D
    INC HL

    ; Slot 24: Q3 Mid-Right Gold Hair & Hand (X_left + 16, SAT_Y_top + 16, Pattern $5C, Color D=10)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $5C
    INC HL
    LD (HL), D
    INC HL

    ; Slot 25: Q2 Mid-Left Cloak Shoulder (X_left, SAT_Y_top + 16, Pattern $6C, Color E=8/2)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), $6C
    INC HL
    LD (HL), E
    INC HL

    ; Slot 26: Q3 Mid-Right Cloak Sleeve & Staff (X_left + 16, SAT_Y_top + 16, Pattern $70, Color E=8/2)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $70
    INC HL
    LD (HL), E
    INC HL

    ; --- BOTTOM BAND (Y_top + 32..47): 4 Sprites on Scanline (Slots 27..30) ---
    LD A, B
    ADD A, 16
    LD B, A
    ; Use Light Gold (11) for Bottom Cloak Hem unless flashing White (15)
    LD A, D
    CP 10
    JR NZ, .hem_c_ok
    LD D, 11
.hem_c_ok:

    ; Slot 27: Q4 Bot-Left Gold Hem (X_left, SAT_Y_top + 32, Pattern $60, Color D=11)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), $60
    INC HL
    LD (HL), D
    INC HL

    ; Slot 28: Q5 Bot-Right Gold Hem (X_left + 16, SAT_Y_top + 32, Pattern $64, Color D=11)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $64
    INC HL
    LD (HL), D
    INC HL

    ; Slot 29: Q4 Bot-Left Cloak Skirt (X_left, SAT_Y_top + 32, Pattern $74, Color E=8/2)
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), $74
    INC HL
    LD (HL), E
    INC HL

    ; Slot 30: Q5 Bot-Right Cloak Skirt & Staff (X_left + 16, SAT_Y_top + 32, Pattern $78, Color E=8/2)
    LD (HL), B
    INC HL
    LD A, C
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), $78
    INC HL
    LD (HL), E
    RET

; =============================================================================
; Player Shots Pool (10 Hardware Sprites: Slots 2..11)
;   - NORA (RED, VAR_SHIP_TYPE == 0):
;       * Focus Laser: 1.5x High-Power Thick Crimson/White Connected Laser Pillar (Type 4, 4 HP/hit!)
;       * Auto-Shot  : Focused 3-Way Ruby Lance (VX = 0, -1, +1)
;   - NOVA (GRN, VAR_SHIP_TYPE == 1):
;       * Focus Laser: High-Speed Emerald/Cyan Connected Laser Pillar (Type 5, 3 HP/hit!)
;       * Auto-Shot  : Wide 5-Way Emerald/Cyan Plasma Diamond Spread (VX = 0, -2, +2, -4, +4)
; =============================================================================
pshots_ClearAll:
    LD HL, RAM_PSHOTS
    LD B, MAX_P_SHOTS * 4
    XOR A
.lp:
    LD (HL), A
    INC HL
    DJNZ .lp
    RET

; Spawn Seamless Connected Vertical Laser Beam (spawned every 2 frames @ 8 px/f = exact 16px pitch!)
pshots_SpawnLaserFocus:
    LD A, (VAR_SHIP_TYPE)
    OR A
    JR NZ, .nova_laser
    ; NORA (RED): High-Power Crimson Laser Pillar (Type 4)
    LD A, 4
    LD D, 0
    LD E, 0
    JP pshots_SpawnWithOffset
.nova_laser:
    ; NOVA (GRN): High-Speed Emerald/Cyan Laser Pillar (Type 5)
    LD A, 5
    LD D, 0
    LD E, 0
    JP pshots_SpawnWithOffset

; Spawn Character-Distinct Auto-Fire Wide Volley!
pshots_SpawnWideVolley:
    ; Always spawn Forward Center Twin Needle Shot (Type 1, VX=0)
    LD A, 1
    LD D, 0
    LD E, 0
    CALL pshots_SpawnWithOffset

    LD A, (VAR_SHIP_TYPE)
    OR A
    JR NZ, .nova_wide5
    ; NORA (RED): Focused 3-Way Ruby Lance (Tightly aimed VX = -1 and +1)
    LD A, 2
    LD D, $FF                   ; VX = -1 (Tight Left Lance)
    LD E, $FC                   ; X offset -4
    CALL pshots_SpawnWithOffset
    LD A, 3
    LD D, 1                     ; VX = +1 (Tight Right Lance)
    LD E, 4                     ; X offset +4
    JP pshots_SpawnWithOffset

.nova_wide5:
    ; NOVA (GRN): Full 5-Way Wide Emerald/Cyan Diamond Spread (VX = ±2 and ±4)!
    LD A, 2
    LD D, $FE                   ; VX = -2
    LD E, $FC                   ; X offset -4
    CALL pshots_SpawnWithOffset
    LD A, 3
    LD D, 2                     ; VX = +2
    LD E, 4                     ; X offset +4
    CALL pshots_SpawnWithOffset
    LD A, 2
    LD D, $FC                   ; VX = -4 (Wide Outer Left)
    LD E, $F8                   ; X offset -8
    CALL pshots_SpawnWithOffset
    LD A, 3
    LD D, 4                     ; VX = +4 (Wide Outer Right)
    LD E, 8                     ; X offset +8
    ; Fall through to pshots_SpawnWithOffset

pshots_SpawnWithOffset:
    ; A = shot type (1..5), D = VX, E = spawn X offset from VAR_PL_X
    LD HL, RAM_PSHOTS
    LD B, MAX_P_SHOTS
.find_lp:
    LD C, (HL)
    INC C
    DEC C
    JR Z, .found
    INC HL
    INC HL
    INC HL
    INC HL
    DJNZ .find_lp
    RET
.found:
    LD (HL), A
    INC HL
    LD A, (VAR_PL_X)
    ADD A, E
    LD (HL), A
    INC HL
    ; Spawn at Y_core - 18 (bottom of 16x16 shot sprite sits at Y_core - 10 = Y_top, zero scanline overlap with head!)
    LD A, (VAR_PL_Y)
    SUB 18
    LD (HL), A
    INC HL
    LD (HL), D
    RET

pshots_UpdateAndDraw:
    LD IX, RAM_PSHOTS
    LD HL, RAM_SAT + 2 * 4
    LD B, MAX_P_SHOTS
.loop:
    LD A, (IX + 0)
    OR A
    JP Z, .inactive

    ; All shots & seamless laser segments travel upward at exact 8 px/frame
    ; (8 px/frame * 2-frame spawn interval = exact 16.0 px spacing for 16px tall $30 laser sprites!)
    LD C, 8
.move_y:
    LD A, (IX + 2)
    SUB C
    CP 10
    JR C, .kill_shot
    LD (IX + 2), A

    LD A, (IX + 1)
    ADD A, (IX + 3)
    CP 8
    JR C, .kill_shot
    CP 184
    JR NC, .kill_shot
    LD (IX + 1), A

.chk_boss_hit:
    ; Check collision against Boss Body bounding box!
    ; Giant Bosses 0..2: half-width = 28 px, height = CY + 16
    ; Final Boss 3 (VESPA): small hurtbox half-width = 11 px, height = CY + 10!
    LD A, (VAR_BOSS_ID)
    CP 3
    LD D, 28
    LD E, 16
    JR C, .hb_set
    LD D, 11
    LD E, 10
.hb_set:
    LD A, (VAR_BOSS_CY)
    ADD A, E
    CP (IX + 2)
    JR C, .draw_shot
    LD A, (VAR_BOSS_CX)
    SUB D
    CP (IX + 1)
    JR NC, .draw_shot
    LD A, (VAR_BOSS_CX)
    ADD A, D
    CP (IX + 1)
    JR C, .draw_shot

    ; HIT BOSS!
    ;   - Type 4 (NORA High-Power Crimson Laser): 3 raw armor pts (1.5x power!)
    ;   - Type 5 (NOVA High-Speed Emerald Laser): 2 raw armor pts
    ;   - Types 1..3 (Wide / Lance Shots):        1 raw armor pt
    PUSH BC
    PUSH HL
    LD A, (IX + 0)
    CP 4
    LD A, 3
    JR Z, .dmg_ok
    JR NC, .dmg_nova_lsr
    LD A, 1
    JR .dmg_ok
.dmg_nova_lsr:
    LD A, 2
.dmg_ok:
    CALL boss_ApplyDamage
    LD A, 2
    LD (VAR_BOSS_FLASH), A
    CALL sfx_TriggerBossHit
    LD A, 1
    CALL score_AddTens
    POP HL
    POP BC

.kill_shot:
    LD (IX + 0), 0
.inactive:
    LD (HL), $D1
    INC HL
    INC HL
    INC HL
    INC HL
    JR .next

.draw_shot:
    LD A, (IX + 2)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 1)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 0)
    CP 4
    JR NC, .pat_laser
    CP 1
    JR Z, .pat_twin
    ; Wide Shot: Angle-neutral Hollow Plasma Diamond ($0C)
    ; Color = Light Red (9) for NORA 3-Way Ruby Lance, Light Green (3) / Cyan (5) for NOVA 5-Way Spread!
    LD (HL), $0C
    INC HL
    LD A, (VAR_SHIP_TYPE)
    OR A
    LD A, 9                     ; NORA: Crimson Ruby Diamond
    JR Z, .w_col_set
    LD A, 3                     ; NOVA: Emerald Green Diamond
.w_col_set:
    LD (HL), A
    INC HL
    JR .next
.pat_twin:
    LD (HL), $08                ; Pattern 2 ($08): Sharp Upward Hollow Twin Needle
    INC HL
    LD (HL), 15                 ; Pure White / Ice Needle
    INC HL
    JR .next
.pat_laser:
    ; Pattern 12 ($30): Seamless 16px Connected Vertical Laser Pillar!
    LD (HL), $30
    INC HL
    ; Alternate consecutive connected segments between Blinding White (15) and Character Theme Color
    ; (Crimson Red 8 for NORA Type 4, Emerald Green 3 for NOVA Type 5) for a blazing energy beam!
    CP 4
    JR Z, .nora_lsr_c
    ; NOVA Emerald/White Laser
    BIT 4, (IX + 2)
    LD A, 15
    JR Z, .lsr_col
    LD A, 3                     ; Light Emerald Green (3)
    JR .lsr_col
.nora_lsr_c:
    ; NORA Crimson/White Laser
    BIT 4, (IX + 2)
    LD A, 15
    JR Z, .lsr_col
    LD A, 8                     ; Bright Crimson Red (8)
.lsr_col:
    LD (HL), A
    INC HL

.next:
    LD DE, 4
    ADD IX, DE
    DEC B
    JP NZ, .loop
    RET

; =============================================================================
; 64x48 Sub-Tile 4-Palette Quadrant BG Bullet Engine (64 Bullets)
;   With Difficulty Speed Scaling (NORMAL / HARD / LUNATIC)
; =============================================================================
bullets_ClearAll:
    LD HL, RAM_BULLETS
    LD DE, RAM_BULLETS + 1
    LD BC, MAX_BG_BULLETS * 8 - 1
    LD (HL), 0
    LDIR
    RET

bullets_Spawn:
    PUSH HL
    PUSH DE
    PUSH BC
    PUSH DE
    PUSH BC
    AND 63
    LD D, A

    ; Difficulty Speed Scaling:
    ;   - NOVICE (0) & NORMAL (1): Preserve EXACT pattern speed so rings/spirals never break apart!
    ;   - HELL   (2): Uniformly bump all bullet speeds +1 (max 2) while keeping formations intact!
    LD A, (VAR_DIFFICULTY)
    CP 2
    JR C, .spd_scaled
    ; HELL: uniform speed +1 (max 2)
    LD A, B
    CP 2
    JR NC, .spd_scaled
    INC B
.spd_scaled:

    ; Find a free slot (0..95) in RAM_BULLETS ($C800..$CAFF)
    LD A, (VAR_NEXT_BUL)
    LD E, A
    LD C, MAX_BG_BULLETS
.find_free:
    INC E
    LD A, E
    CP MAX_BG_BULLETS
    JR C, .slot_wrap_ok
    XOR A
    LD E, A
.slot_wrap_ok:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    ADD A, $C8                  ; RAM_BULLETS = $C800 (256-byte aligned!)
    LD H, A
    LD A, (HL)
    OR A
    JR Z, .found_free
    DEC C
    JR NZ, .find_free
.found_free:
    LD A, E
    LD (VAR_NEXT_BUL), A
    LD L, E
    LD H, D

    ; Compute velocity table pointer = data_vel_spd0 + B*256 + angle*4
    LD A, H
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, data_vel_spd0
    INC B
    DEC B
    JR Z, .vel_base_ok
    LD HL, data_vel_spd1
    DEC B
    JR Z, .vel_base_ok
    LD HL, data_vel_spd2
.vel_base_ok:
    ADD HL, DE
    EX DE, HL
    POP HL

    ; Store VY in RAM_BUL_VY ($CB00) + slot*2 (96 * 2 = 192 bytes fits inside $CB00..$CBBF!)
    PUSH DE
    LD A, L
    ADD A, A
    LD L, A
    LD H, $CB                   ; RAM_BUL_VY = $CB00
    INC DE
    INC DE
    LD A, (DE)
    LD (HL), A
    INC DE
    INC HL
    LD A, (DE)
    LD (HL), A
    POP DE

    ; Compute bullet struct pointer HL = $C800 + slot*8
    LD A, (VAR_NEXT_BUL)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_BULLETS
    ADD HL, BC

    POP BC
    LD (HL), C                  ; +0: active & palette
    INC HL
    LD (HL), 0                  ; +1: graze_flag = 0
    INC HL

    POP BC
    LD (HL), $80
    INC HL
    LD (HL), B
    INC HL
    LD (HL), $80
    INC HL
    LD (HL), C
    INC HL

    LD A, (DE)
    LD (HL), A
    INC DE
    INC HL
    LD A, (DE)
    LD (HL), A

    POP BC
    POP DE
    POP HL
    RET

bullets_SpawnBossCenter:
    PUSH DE
    LD D, A
    LD A, (VAR_BOSS_CX)
    LD E, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD L, A
    LD A, D
    LD D, E
    LD E, L
    CALL bullets_Spawn
    POP DE
    RET

; =============================================================================
; Ultra-Fast 96-Bullet EXX Update & Quadrant Plotter (Zero IX/IY in hot path!)
;   Shadow Regs: HL' = RAM_BULLETS (+0), DE' = RAM_BUL_VY (+0), B' = count (96..1), C' = palette
;   Saves ~140 T-states per bullet vs IX/IY -> Full 96 bullets at rock-solid 60 FPS!
; =============================================================================
bullets_UpdateAndPlot:
    EXX
    LD HL, RAM_BULLETS
    LD DE, RAM_BUL_VY
    LD B, MAX_BG_BULLETS
.bul_loop:
    LD A, (HL)                  ; 7T: +0 active & palette
    OR A                        ; 4T
    JP Z, .skip_inactive        ; 10T: ultra-fast inactive skip!
    LD C, A                     ; 4T: C' = palette

    ; Copy bullet pointer (HL') and VY pointer (DE') to main regs via stack
    PUSH HL                     ; &bullet[0]
    LD A, (DE)                  ; vy_lo (7T!)
    INC DE
    LD L, A
    LD A, (DE)                  ; vy_hi (7T!)
    DEC DE
    LD H, A
    EX (SP), HL                 ; Stack top = VY (16-bit), HL = &bullet[0]!
    PUSH HL                     ; Stack: [ &bullet[0], VY ]
    EXX                         ; Switch to MAIN regs!

    POP HL                      ; HL = &bullet[0]
    INC HL                      ; +1: graze
    INC HL                      ; +2: x_lo
    LD C, (HL)                  ; x_lo (7T)
    INC HL                      ; +3: x_hi
    LD B, (HL)                  ; x_hi (7T)
    INC HL                      ; +4: y_lo
    INC HL                      ; +5: y_hi
    INC HL                      ; +6: vx_lo
    LD E, (HL)                  ; vx_lo (7T)
    INC HL                      ; +7: vx_hi
    LD D, (HL)                  ; vx_hi (7T)

    ; X += VX (16-bit 8.8 fixed point)
    LD L, C
    LD H, B
    ADD HL, DE
    LD A, H
    CP PLAYFIELD_W
    JP NC, .kill_bul_pop1
    LD C, H                     ; C = new X pixel!
    EX DE, HL                   ; DE = new X (8.8)

    ; Store new X and read old Y via shadow HL' (+0)
    EXX
    PUSH HL                     ; &bullet[0]
    EXX
    POP HL                      ; HL = &bullet[0]
    INC HL
    INC HL                      ; +2: x_lo
    LD (HL), E
    INC HL                      ; +3: x_hi
    LD (HL), D
    INC HL                      ; +4: y_lo
    LD E, (HL)
    INC HL                      ; +5: y_hi
    LD D, (HL)
    POP HL                      ; HL = VY (16-bit from stack!)
    ADD HL, DE                  ; HL = new Y (8.8)
    LD A, H
    CP PLAYFIELD_H
    JP NC, .kill_bul_nopop
    LD D, H                     ; D = new Y pixel!
    EX DE, HL                   ; DE = new Y (8.8), keep D in H -> wait, save D!
    LD A, D                     ; A = new Y pixel
    EXX
    PUSH HL                     ; &bullet[0]
    EXX
    POP HL
    LD B, A                     ; B = new Y pixel (temporary!)
    INC HL
    INC HL
    INC HL
    INC HL                      ; +4: y_lo
    LD (HL), E
    INC HL                      ; +5: y_hi
    LD (HL), D
    LD D, B                     ; D = new Y pixel, C = new X pixel!

    ; Fast Hitbox (2x2 Head Core!) & 32x48 Body Graze (Y in [Y_core-10 .. Y_core+33], |dx|<14) Check!
    LD A, (VAR_PL_Y)
    LD E, A
    LD A, D
    SUB E                       ; A = bullet_Y - core_Y (signed)
    ADD A, 10                   ; Map [-10 .. +33] -> [0 .. 43]
    CP 44
    JR NC, .plot_bul
    SUB 10                      ; Restore signed dy = bullet_Y - core_Y
    JR NC, .dy_pos
    NEG
.dy_pos:
    LD E, A                     ; E = |bullet_Y - core_Y|
    LD A, (VAR_PL_RESPAWN)
    CP 31
    JR NC, .plot_bul
    LD A, (VAR_PL_X)
    SUB C
    JR NC, .dx_pos
    NEG
.dx_pos:
    CP 14
    JR NC, .plot_bul

    CP 3
    JR NC, .check_graze
    LD A, E
    CP 3
    JR NC, .check_graze

    ; In Invincible Appreciation Mode, do not despawn bullet!
    LD A, (VAR_INVINC_MODE)
    OR A
    JR NZ, .check_graze

    ; Direct Hit on Player 2x2 Core!
    EXX
    LD (HL), 0                  ; Deactivate bullet!
    EXX
    CALL player_Hit
    EXX
    JP .skip_inactive

.check_graze:
    EXX
    INC HL                      ; +1: graze_flag
    LD A, (HL)
    OR A
    JR NZ, .gr_already
    LD (HL), 1
    DEC HL
    EXX
    PUSH BC
    PUSH DE
    CALL graze_Increment
    LD A, 3                     ; SE 03: Graze Spark
    CALL sfx_Trigger
    POP DE
    POP BC
    JR .plot_bul
.gr_already:
    DEC HL
    EXX

.plot_bul:
    ; Plot into 64x48 Quadrant Name Table ($C000..$C2FF):
    ; D = Y (0..191), C = X (0..191)
    LD A, D
    AND $F8
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD A, C
    RRCA
    RRCA
    RRCA
    AND $1F
    ADD A, L
    LD L, A
    LD A, H
    OR $C0
    LD H, A

    LD E, 1
    BIT 2, C
    JR Z, .x_quad_ok
    LD E, 2
.x_quad_ok:
    BIT 2, D
    JR Z, .y_quad_ok
    SLA E
    SLA E
.y_quad_ok:
    EXX
    LD A, C                     ; A = palette ($80/$90/$A0/$B0) from C'
    EXX
    LD B, A                     ; B = palette
    LD A, (HL)
    CP $80
    JR C, .set_new_quad
    CP $C0
    JR C, .merge_quad
.set_new_quad:
    LD A, B
    OR E
    LD (HL), A
    EXX
    JP .skip_inactive

.merge_quad:
    AND $0F
    OR E
    OR B
    LD (HL), A
    EXX
    JP .skip_inactive

.kill_bul_pop1:
    POP HL                      ; Discard VY from stack
.kill_bul_nopop:
    EXX
    LD (HL), 0                  ; Deactivate bullet!
.skip_inactive:
    ; Shadow regs active: advance HL' += 8, DE' += 2, DEC B'
    LD A, L
    ADD A, 8
    LD L, A
    JR NC, .no_hl_c
    INC H
.no_hl_c:
    INC DE
    INC DE
    DEC B
    JP NZ, .bul_loop
    EXX                         ; Restore MAIN regs before returning!
    RET

bomb_VaporizeBullets:
    ; Using a BOM (manual or auto-bomb) ALWAYS resets the Graze X4 Multiplier Gauge to 0!
    XOR A
    LD (VAR_GRAZE_CNT), A
    PUSH IX
    PUSH DE
    PUSH BC
    LD IX, RAM_BULLETS
    LD DE, 8
    LD B, MAX_BG_BULLETS
.vp_lp:
    LD A, (IX + 0)
    OR A
    JR Z, .vp_nx
    LD (IX + 0), 0
    LD A, 5
    CALL score_AddTens
.vp_nx:
    ADD IX, DE
    DJNZ .vp_lp
    CALL esprites_ClearHostiles
    POP BC
    POP DE
    POP IX
    RET

bomb_DrawBGShockwave:
    LD A, (VAR_PL_BOMB_TMR)
    OR A
    RET Z
    LD A, (VAR_PL_Y)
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
    LD DE, RAM_NAMETBL
    ADD HL, DE
    LD B, 24
.sw_lp:
    LD A, (VAR_FRAME)
    AND 1
    ADD A, $10
    LD (HL), A
    INC HL
    DJNZ .sw_lp
    RET

; =============================================================================
; Large 16x16 Hardware Sprite Projectiles & Explosions (Slots 14..21)
; =============================================================================
esprites_ClearAll:
    LD HL, RAM_ESPRITES
    LD B, MAX_E_SPRITES * 6
    XOR A
.lp:
    LD (HL), A
    INC HL
    DJNZ .lp
    RET

; Clear only hostile enemy sprite projectiles (types 1 & 2) while PRESERVING Power-Up [P] items (type 4)!
esprites_ClearHostiles:
    PUSH IX
    PUSH DE
    PUSH BC
    LD IX, RAM_ESPRITES
    LD DE, 6
    LD B, MAX_E_SPRITES
.ch_lp:
    LD A, (IX + 0)
    CP 1
    JR Z, .ch_clr
    CP 2
    JR NZ, .ch_nx
.ch_clr:
    LD (IX + 0), 0
.ch_nx:
    ADD IX, DE
    DJNZ .ch_lp
    POP BC
    POP DE
    POP IX
    RET

; Spawn a collectible item on Boss Phase Clear (Always Full Power -> Only [★] Score Star or [B] BOM!):
;   0..13 (14/16 = 87.5%): [★] Score Star Medal (type 6, +500 pts / +2000 pts during GRZ X4!)
;   14..15 (2/16 = 12.5%): [B] BOM Stock        (type 5, downgraded to [★] if another [B] is on screen!)
esprites_SpawnPowerItem:
    PUSH IX
    PUSH DE
    PUSH HL
    LD IX, RAM_ESPRITES
    LD DE, 6
    LD L, MAX_E_SPRITES
.find_p:
    LD A, (IX + 0)
    OR A
    JR Z, .found_p
    ADD IX, DE
    DEC L
    JR NZ, .find_p
    LD IX, RAM_ESPRITES + (MAX_E_SPRITES - 1) * 6
.found_p:
    CALL rng_Next
    AND 15
    CP 14
    JR C, .drop_medal           ; 0..13 -> 87.5% Score Star Medal [★]
    LD A, 5                     ; 14..15 -> 12.5% BOM [B]
.chk_dup_item:
    PUSH IX
    PUSH BC
    LD C, A
    LD IX, RAM_ESPRITES
    LD B, MAX_E_SPRITES
.dup_lp:
    LD A, (IX + 0)
    CP C
    JR Z, .dup_found
    ADD IX, DE
    DJNZ .dup_lp
    LD A, C
    POP BC
    POP IX
    JR .drop_store
.dup_found:
    POP BC
    POP IX
.drop_medal:
    LD A, 6                     ; type 6 = Score Star Medal [★]
.drop_store:
    LD (IX + 0), A
    LD (IX + 1), B              ; X
    LD (IX + 2), C              ; Y
    LD (IX + 3), 0              ; VX = 0
    LD (IX + 4), 1              ; VY = +1 (drifts gently downward)
    LD (IX + 5), 0              ; anim timer
    POP HL
    POP DE
    POP IX
    RET

esprites_SpawnFromBoss:
    PUSH IX
    LD IX, RAM_ESPRITES
    LD DE, 6
    LD L, MAX_E_SPRITES
.find:
    LD H, (IX + 0)
    INC H
    DEC H
    JR Z, .found
    ADD IX, DE
    DEC L
    JR NZ, .find
    POP IX
    RET
.found:
    LD (IX + 0), A
    LD A, (VAR_BOSS_CX)
    LD (IX + 1), A
    LD A, (VAR_BOSS_CY)
    ADD A, 10
    LD (IX + 2), A
    LD (IX + 3), B
    LD (IX + 4), C
    LD (IX + 5), 9
    POP IX
    RET

esprites_SpawnExplosion:
    PUSH IX
    LD IX, RAM_ESPRITES
    LD DE, 6
    LD L, MAX_E_SPRITES
.find:
    LD A, (IX + 0)
    OR A
    JR Z, .found
    ADD IX, DE
    DEC L
    JR NZ, .find
    LD IX, RAM_ESPRITES
.found:
    LD (IX + 0), 3
    LD (IX + 1), B
    LD (IX + 2), C
    LD (IX + 3), 0
    LD (IX + 4), 0
    LD (IX + 5), 18
    POP IX
    RET

esprites_UpdateAndDraw:
    LD IX, RAM_ESPRITES
    LD HL, RAM_SAT + 16 * 4     ; Hardware Sprite slots 16..20
    LD B, MAX_E_SPRITES
.loop:
    LD A, (IX + 0)
    OR A
    JP Z, .inactive
    CP 3
    JP Z, .upd_explosion
    CP 4
    JP NC, .upd_power_item      ; Types 4=[P], 5=[B], 6=[★] Score Medal!

    LD A, (IX + 1)
    ADD A, (IX + 3)
    CP 8
    JP C, .kill
    CP 184
    JP NC, .kill
    LD (IX + 1), A
    LD C, A

    LD A, (IX + 2)
    ADD A, (IX + 4)
    CP 8
    JP C, .kill
    CP 186
    JP NC, .kill
    LD (IX + 2), A
    LD D, A

    LD A, (VAR_PL_Y)
    SUB D
    JR NC, .edy_p
    NEG
.edy_p:
    CP 6
    JR NC, .draw_proj
    LD A, (VAR_PL_X)
    SUB C
    JR NC, .edx_p
    NEG
.edx_p:
    CP 6
    JR NC, .draw_proj

    ; In Invincible Appreciation Mode, keep drawing the 16x16 projectile undisturbed!
    LD A, (VAR_INVINC_MODE)
    OR A
    JR NZ, .draw_proj

    LD (IX + 0), 0
    PUSH BC
    PUSH HL
    CALL player_Hit
    POP HL
    POP BC
    JP .inactive

.draw_proj:
    LD A, (IX + 2)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 1)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 0)
    CP 1
    LD A, $1C
    JR Z, .set_p
    LD A, $20
.set_p:
    LD (HL), A
    INC HL
    LD A, (VAR_FRAME)
    AND 2
    LD A, 9
    JR Z, .set_c
    LD A, 11
.set_c:
    LD (HL), A
    INC HL
    JP .next

.upd_explosion:
    DEC (IX + 5)
    JP Z, .kill
    LD A, (IX + 2)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 1)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 5)
    CP 12
    LD C, $24
    LD D, 15
    JR NC, .exp_set
    CP 6
    LD C, $28
    LD D, 11
    JR NC, .exp_set
    LD C, $2C
    LD D, 8
.exp_set:
    LD (HL), C
    INC HL
    LD (HL), D
    INC HL
    JP .next

.upd_power_item:
    ; Collectible [P] Power-Up Item: drifts gently downward (1 px every 2 frames)
    LD A, (VAR_FRAME)
    AND 1
    JR NZ, .p_no_mv
    LD A, (IX + 2)
    INC A
    CP 186
    JP NC, .kill
    LD (IX + 2), A
.p_no_mv:
    ; Generous ±14px pickup radius against Player Ship!
    LD A, (VAR_PL_Y)
    SUB (IX + 2)
    JR NC, .pdy_p
    NEG
.pdy_p:
    CP 14
    JR NC, .draw_p_item
    LD A, (VAR_PL_X)
    SUB (IX + 1)
    JR NC, .pdx_p
    NEG
.pdx_p:
    CP 14
    JR NC, .draw_p_item

    ; COLLECTED ITEM (Type 4=[P], Type 5=[B], Type 6=[★] Score Medal)!
    LD A, (IX + 0)
    LD (IX + 0), 0
    PUSH BC
    PUSH HL
    CP 6
    JR Z, .got_medal
    CP 5
    JR Z, .got_bom
    ; Type 4: [P] Power-Up Item! (VAR_PL_POWER = 1, 2, 3)
    LD A, (VAR_PL_POWER)
    CP 3
    JR NC, .p_already_max
    INC A
    LD (VAR_PL_POWER), A        ; Instant Power Rank Up (LV.1->LV.2->LV.3)!
    LD A, 50                    ; +500 points!
    CALL score_AddTens
    JR .p_sfx_up
.got_bom:
    ; Type 5: [B] BOM Stock Item! (Max 5 BOMs)
    LD A, (VAR_PL_BOMBS)
    CP 5
    JR NC, .p_already_max
    INC A
    LD (VAR_PL_BOMBS), A        ; +1 BOM!
    LD A, 50                    ; +500 points!
    CALL score_AddTens
    JR .p_sfx_up
.got_medal:
    ; Type 6: [★] Score Medal (+500 points + crisp pickup chime!)
    LD A, 50
    CALL score_AddTens
    LD A, 3                     ; Crisp medal chime
    CALL sfx_Trigger
    JR .p_done
.p_already_max:
    LD A, 100                   ; +1,000 MAX Power / MAX BOM Bonus!
    CALL score_AddTens
.p_sfx_up:
    LD A, 6                     ; SE 06: Power-Up / BOM Fanfare!
    CALL sfx_Trigger
.p_done:
    POP HL
    POP BC
    JP .inactive

.draw_p_item:
    LD A, (IX + 2)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (IX + 1)
    SUB 8
    LD (HL), A
    INC HL
    ; Choose Sprite Pattern & Color by Item Type:
    ;   Type 4 ([P] Power): $44, Red/White shimmer (9 / 15)
    ;   Type 5 ([B] BOM):   $48, Cyan/White shimmer (7 / 15)
    ;   Type 6 ([★] Medal): $4C, Gold/White shimmer (11 / 15)
    LD A, (IX + 0)
    CP 5
    JR Z, .it_bom
    CP 6
    JR Z, .it_medal
    ; Type 4: [P] Power-Up
    LD (HL), $44
    INC HL
    LD C, 9                     ; Bright Red-Orange
    JR .it_shimmer
.it_bom:
    LD (HL), $48
    INC HL
    LD C, 7                     ; Bright Cyan
    JR .it_shimmer
.it_medal:
    LD (HL), $4C
    INC HL
    LD C, 11                    ; Bright Gold
.it_shimmer:
    LD A, (VAR_FRAME)
    AND 4
    JR Z, .p_col
    LD C, 15                    ; Periodic crisp white glint!
.p_col:
    LD (HL), C
    INC HL
    JP .next

.kill:
    LD (IX + 0), 0
.inactive:
    LD (HL), $D1
    INC HL
    INC HL
    INC HL
    INC HL
.next:
    LD DE, 6
    ADD IX, DE
    DEC B
    JP NZ, .loop
    RET

; =============================================================================
; Boss AI, Multi-Phase Transformations, Mega-Laser & 12 Danmaku Patterns!
; =============================================================================
boss_DrawBGBody:
    LD A, (VAR_BOSS_ROW)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (VAR_BOSS_COL)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_NAMETBL
    ADD HL, DE

    LD A, $60
    LD C, 4
.r_lp:
    LD B, 8
.c_lp:
    LD (HL), A
    INC HL
    INC A
    DJNZ .c_lp
    LD DE, 24
    ADD HL, DE
    DEC C
    JR NZ, .r_lp
    RET

boss_DrawOverlaySprites:
    LD HL, RAM_SAT + 10 * 4     ; Hardware Sprite slots 10..15

    ; Sprite 8: Boss Inner Core ($10)
    LD A, (VAR_BOSS_CY)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (VAR_BOSS_CX)
    SUB 8
    LD (HL), A
    INC HL
    LD (HL), $10
    INC HL
    LD A, (VAR_BOSS_FLASH)
    OR A
    JR Z, .no_fl
    DEC A
    LD (VAR_BOSS_FLASH), A
    LD A, 15
    JR .set_c8
.no_fl:
    LD A, (VAR_FRAME)
    AND 4
    LD A, 11
    JR Z, .set_c8
    LD A, 15
.set_c8:
    LD (HL), A
    INC HL

    ; Sprite 9: Boss Outer Cross Aura ($14)
    LD A, (VAR_BOSS_CY)
    SUB 8
    LD (HL), A
    INC HL
    LD A, (VAR_BOSS_CX)
    SUB 8
    LD (HL), A
    INC HL
    LD (HL), $14
    INC HL
    LD A, (VAR_BOSS_PHASE)
    OR A
    LD C, 7
    JR Z, .set_c9
    DEC A
    LD C, 13
    JR Z, .set_c9
    LD C, 9
.set_c9:
    LD (HL), C
    INC HL

    ; Sprites 10..13: 4 Orbiting Bit Pods (hidden on Final Boss 3 VESPA so it stays a compact small craft!)
    ;   BOSS METAMORPHOSIS (変態):
    ;   - Phase 0 (◆◇◇): Normal orbit speed (1x), base pod color
    ;   - Phase 1 (◆◆◇): 2x Orbit speed + Magenta/Gold awakened pod glow!
    ;   - Phase 2 (◆◆◆): 4x Frenzied Orbit speed + Crimson/White overheat flash!
    LD A, (VAR_BOSS_ID)
    CP 3
    RET NC
    LD B, 4
    LD A, (VAR_BOSS_PHASE)
    OR A
    LD A, (VAR_FRAME)
    JR Z, .pod_spd_ok
    ADD A, A                    ; Phase 2: 2x orbit speed!
    LD C, A
    LD A, (VAR_BOSS_PHASE)
    CP 2
    LD A, C
    JR C, .pod_spd_ok
    ADD A, A                    ; Phase 3: 4x overdrive orbit speed!
.pod_spd_ok:
    LD C, A
.pod_lp:
    PUSH BC
    LD A, C
    AND 63
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, data_orbit_dy
    ADD HL, DE
    LD A, (VAR_BOSS_CY)
    ADD A, (HL)
    SUB 8
    LD B, A

    LD HL, data_orbit_dx
    ADD HL, DE
    LD A, (VAR_BOSS_CX)
    ADD A, (HL)
    SUB 8
    LD C, A
    POP HL

    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    ; Morph pod sprite between $18 (Pod) and $14 (Cross Blade) in Phase 3!
    LD A, (VAR_BOSS_PHASE)
    CP 2
    LD A, $18
    JR C, .pod_pat_ok
    LD A, (VAR_FRAME)
    BIT 2, A
    LD A, $18
    JR Z, .pod_pat_ok
    LD A, $14
.pod_pat_ok:
    LD (HL), A
    INC HL
    LD A, (VAR_BOSS_PHASE)
    OR A
    JR Z, .pod_col_p1
    DEC A
    LD A, 13                    ; Phase 2: Awakened Magenta pods
    JR Z, .pod_col_set
    LD A, (VAR_FRAME)
    AND 2
    LD A, 9                     ; Phase 3: Crimson/White flashing overheat pods!
    JR Z, .pod_col_set
    LD A, 15
    JR .pod_col_set
.pod_col_p1:
    LD A, (VAR_BOSS_ID)
    ADD A, 10
.pod_col_set:
    LD (HL), A
    INC HL

    POP BC
    LD A, C
    ADD A, 16
    LD C, A
    DJNZ .pod_lp
    RET

; Transform Boss VRAM Color Table ($60..$7F in CT0 & CT1) when entering Phase 2 or Phase 3 (ボス変態演出)!
vdp_TransformBossPhase:
    LD A, (VAR_BOSS_PHASE)
    OR A
    RET Z
    CP 1
    LD DE, data_boss_phase2_col8
    JR Z, .do_tf
    LD DE, data_boss_phase3_col8
.do_tf:
    LD HL, VRAM_CT0 + $0300
.write_32_tiles:
    CALL vdp_SetWriteAddr
    LD C, 32                    ; 32 tiles ($60..$7F)
.tf_tile_lp:
    LD H, D
    LD L, E
    LD B, 8
.tf_byte_lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    NOP
    INC HL
    DJNZ .tf_byte_lp
    DEC C
    JR NZ, .tf_tile_lp
    RET

; Phase 2 Awakened Metamorphosis Palette (Electric Magenta / Gold / White / Violet)
data_boss_phase2_col8:
    DB $F1, $D1, $B1, $D1, $F1, $D1, $91, $61
; Phase 3 Final Overdrive Metamorphosis Palette (Blazing White-Hot Crimson / Gold / Fire)
data_boss_phase3_col8:
    DB $F1, $91, $F1, $B1, $91, $F1, $81, $61

boss_ApplyDamage:
    LD B, A
    ; Only apply damage during active Battle State (prevents double-trigger after phase/boss defeat!)
    LD A, (VAR_STATE)
    CP STATE_BATTLE
    RET NZ

    ; Difficulty-Scaled Boss Armor Accumulator (prevents 2-second laser phase melt!):
    ;   Threshold C = VAR_DIFFICULTY + 2  (NOVICE=2, NORMAL=3, HELL=4)
    LD A, (VAR_DIFFICULTY)
    ADD A, 2
    LD C, A
    LD A, (VAR_BOSS_ARMOR)
    ADD A, B
    LD B, 0                     ; B = actual HP points to subtract from VAR_BOSS_HP (0..240)
.arm_div_lp:
    CP C
    JR C, .arm_rem_ok
    SUB C
    INC B
    JR .arm_div_lp
.arm_rem_ok:
    LD (VAR_BOSS_ARMOR), A
    LD A, B
    OR A
    RET Z

    LD HL, VAR_BOSS_HP
    LD A, (HL)
    SUB B
    JR C, .phase_cleared
    JR Z, .phase_cleared
    LD (HL), A
    RET

.phase_cleared:
    XOR A
    LD (VAR_BOSS_HP), A
    CALL bullets_ClearAll
    CALL esprites_ClearAll
    LD A, 25
    LD (VAR_SHAKE_TMR), A
    LD A, 7                     ; SE 07: Phase Explosion
    CALL sfx_Trigger

    LD A, (VAR_BOSS_CX)
    SUB 16
    LD B, A
    LD A, (VAR_BOSS_CY)
    LD C, A
    CALL esprites_SpawnExplosion
    LD A, (VAR_BOSS_CX)
    ADD A, 16
    LD B, A
    LD A, (VAR_BOSS_CY)
    LD C, A
    CALL esprites_SpawnExplosion

    ; Drop a [P] Power-Up Item from the Boss Center on Phase Clear!
    LD A, (VAR_BOSS_CX)
    LD B, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD C, A
    CALL esprites_SpawnPowerItem

    LD A, 100
    CALL score_AddTens

    LD A, (VAR_BOSS_PHASE)
    INC A
    CP 3
    JR NC, .boss_defeated
    LD (VAR_BOSS_PHASE), A
    LD A, 240
    LD (VAR_BOSS_HP), A
    XOR A
    LD (VAR_BOSS_TMR), A
    LD (VAR_LASER_STATE), A
    ; Trigger Boss Metamorphosis (変態: armor color shift + center shockwave explosion)!
    LD A, (VAR_BOSS_CX)
    LD B, A
    LD A, (VAR_BOSS_CY)
    LD C, A
    CALL esprites_SpawnExplosion
    JP vdp_TransformBossPhase

.boss_defeated:
    LD A, STATE_EXPLODE
    LD (VAR_STATE), A
    LD A, 90
    LD (VAR_STATE_TMR), A
    RET

; =============================================================================
; Boss Movement & 12 Distinct Danmaku Pattern Generators (4 Bosses x 3 Phases)
; =============================================================================
boss_Update:
    ; STOP-AND-FIRE WAVE ARCHITECTURE (移動 → 停止 → 波状攻撃!):
    ;   - During Mega-Laser (VAR_LASER_STATE != 0): FREEZE completely!
    ;   - During Wave Burst ((VAR_BOSS_TMR & 63) < 46): FREEZE on the spot so all wave rings,
    ;     multi-burst fans, and 4-arm spirals emit from ONE rock-solid point!
    ;   - During Reposition ((VAR_BOSS_TMR & 63) >= 46): Cruise briskly to the next firing spot!
    LD A, (VAR_LASER_STATE)
    OR A
    JR NZ, .boss_pos_from_tmr
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 46
    JR C, .boss_pos_from_tmr
    LD HL, VAR_BOSS_MV_TMR
    INC (HL)
.boss_pos_from_tmr:
    LD A, (VAR_BOSS_MV_TMR)
    RRCA
    RRCA
    AND 63
    LD E, A
    LD D, 0
    LD HL, data_boss_sine_x
    ADD HL, DE
    LD A, (HL)
    ; Final Boss 3 (VESPA) has a small target hurtbox: restrict movement to hover near center (COL 7..9 = CX 88..104)!
    LD B, A
    LD A, (VAR_BOSS_ID)
    CP 3
    LD A, B
    JR C, .boss_col_ok
    CP 8
    JR Z, .boss_col_ok
    LD A, 7
    JR C, .boss_col_ok
    LD A, 9
.boss_col_ok:
    LD (VAR_BOSS_COL), A
    ADD A, 4
    ADD A, A
    ADD A, A
    ADD A, A
    LD (VAR_BOSS_CX), A

    LD HL, data_boss_sine_y
    ADD HL, DE
    LD A, (HL)
    LD (VAR_BOSS_ROW), A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    LD (VAR_BOSS_CY), A

    LD HL, VAR_BOSS_TMR
    INC (HL)

    ; Difficulty Bonus Attacks (Pillar B & Pillar C):
    ; - NORMAL (1): Every 32 frames, alternate 2-Way EVEN Pincer ($80, Spd 1) & Aimed ODD Sniper ($A0, Spd 2)!
    ; - HELL   (2):
    ;     1) Every 16 frames, alternate High-Speed (Spd 2) Aimed 3-Way ODD ($A0) & 4-Way EVEN ($80)!
    ;     2) During Repositioning (frames 46..63), keep firing Bara-Maki ($B0) every 3 frames (zero dead time!)
    LD A, (VAR_DIFFICULTY)
    OR A
    JR Z, .dispatch_boss
    CP 2
    JR NC, .lunatic_extra

    ; --- NORMAL (1) Bonus Pressure ---
    LD A, (VAR_BOSS_TMR)
    AND 31
    CP 12
    JR Z, .norm_odd1
    CP 28
    JR NZ, .dispatch_boss
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    LD B, 1
    CALL cave_FireEven2Way
    JR .dispatch_boss
.norm_odd1:
    CALL cave_MuzzleFlash
    CALL boss_GetAimedAngle
    LD B, 2
    CALL bullets_SpawnBossCenter
    JR .dispatch_boss

    ; --- HELL (2) Relentless CAVE Pressure ---
.lunatic_extra:
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 45
    JR C, .hell_wave_extra
    ; Repositioning window (45..63): Non-stop Bara-Maki every 3 frames!
    AND 3
    JR NZ, .dispatch_boss
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    CALL cave_FireBaraMaki
    JR .dispatch_boss
.hell_wave_extra:
    AND 15
    CP 7
    JR Z, .hell_odd_burst
    CP 15
    JR NZ, .dispatch_boss
    ; t & 15 == 15 -> High-Speed 4-Way Even Pincer!
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    LD B, 1
    CALL cave_FireEven2Way
    JR .dispatch_boss
.hell_odd_burst:
    ; t & 15 == 7 -> High-Speed 3-Way Aimed Odd Needle Burst!
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    LD B, 2
    CALL cave_FireOdd1Way

.dispatch_boss:
    LD A, (VAR_BOSS_ID)
    OR A
    JP Z, boss0_Patterns
    DEC A
    JP Z, boss1_Patterns
    DEC A
    JP Z, boss2_Patterns
    JP boss3_Patterns

; =============================================================================
; CAVE-STYLE DANMAKU ENGINE:
;   1. True 2D atan2 Aiming from any Emitter (D=X, E=Y) to Player (VAR_PL_X, VAR_PL_Y)
;   2. Odd-Way Fans (奇数弾: 1-Way, 3-Way, 5-Way — center bullet aimed dead-on!)
;   3. Even-Way Fans (偶数弾: 2-Way, 4-Way, 6-Way — straddles player, punishes blind streaming!)
;   4. Multi-Speed Bara-Maki (ばら撒き弾: Random angle & speed 0/1/2 scatter!)
;   5. Spinning Rings & Winder Spirals (クルクル広がる回転弾幕との融合!)
; =============================================================================

; Compute exact 64-direction angle (0..63) from Boss Center to Player
boss_GetAimedAngle:
    PUSH DE
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    CALL boss_GetAimedAngleFromDE
    POP DE
    RET

; Compute exact 64-direction angle (0..63) from Emitter (D=X, E=Y) to Player (VAR_PL_X, VAR_PL_Y)
; Preserves BC and DE! Returns A = angle (0..63, where 0=Down, 16=Right, 32=Up, 48=Left).
boss_GetAimedAngleFromDE:
    PUSH BC
    PUSH DE
    PUSH HL
    LD B, 0                     ; Bit 0 = dx_neg (player left), Bit 1 = dy_neg (player above)

    ; Compute |dx| = |VAR_PL_X - D|
    LD A, (VAR_PL_X)
    SUB D
    JR NC, .dx_pos
    NEG
    SET 0, B
.dx_pos:
    LD C, A                     ; C = |dx|

    ; Compute |dy| = |VAR_PL_Y - E|
    LD A, (VAR_PL_Y)
    SUB E
    JR NC, .dy_pos
    NEG
    SET 1, B
.dy_pos:
    ; Scale (|dx|=C, |dy|=A) down into 3-bit range (0..7) for 64-byte atan2 lookup!
    ; If (|dx| | |dy|) >= 64, shift right 5 times; else shift right 4 times (or loop until < 8)
    LD D, A                     ; D = |dy|
.scale_lp:
    LD A, C
    OR D
    CP 8
    JR C, .scaled_ok
    SRL C
    SRL D
    JR .scale_lp
.scaled_ok:
    ; Lookup index = (D << 3) | C in data_atan2_quad (0..63) -> returns quadrant angle 0..16
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A
    LD D, 0
    LD HL, data_atan2_quad
    ADD HL, DE
    LD A, (HL)                  ; A = angle in 0..16

    ; Apply quadrant signs from B (Bit 1 = dy_neg, Bit 0 = dx_neg)
    BIT 1, B
    JR Z, .chk_dx_sign
    ; Player is above emitter: angle = 32 - angle
    LD C, A
    LD A, 32
    SUB C
.chk_dx_sign:
    BIT 0, B
    JR Z, .atan_done
    ; Player is left of emitter: angle = (64 - angle) & 63
    NEG
    AND 63
.atan_done:
    POP HL
    POP DE
    POP BC
    RET

; -----------------------------------------------------------------------------
; CAVE Emitter 1: 奇数弾 (Odd-Way Aimed Fans: 1-Way, 3-Way, 5-Way, Stacked Odd)
;   Center bullet is ALWAYS aimed dead-on at the player's 2x2 core!
;   Unified Visual Rule: ALWAYS Palette $A0 (Crimson/Orange Downward Kunai Needle ▼)
;   + Brief Muzzle Flash on Boss Core so player sees exact firing timing & origin!
;   Input: D = Spawn X, E = Spawn Y, B = Speed (0..2)
; -----------------------------------------------------------------------------
cave_MuzzleFlash:
    LD C, $A0                   ; Enforce $A0 (Red/Orange Kunai Needle) for ALL Odd-Way Aimed shots!
    LD A, (VAR_BOSS_FLASH)
    OR A
    RET NZ
    LD A, 1
    LD (VAR_BOSS_FLASH), A
    RET

cave_FireOdd1Way:
    CALL cave_MuzzleFlash
    CALL boss_GetAimedAngleFromDE
    JP bullets_Spawn

cave_FireOdd3Way:
    ; On HELL (VAR_DIFFICULTY == 2), automatically upgrade 3-Way Odd -> 5-Way Odd Fan!
    LD A, (VAR_DIFFICULTY)
    CP 2
    JP NC, cave_FireOdd5Way
    CALL cave_MuzzleFlash
    CALL boss_GetAimedAngleFromDE
    LD L, A
    SUB 3
    AND 63
    CALL bullets_Spawn
    LD A, L
    CALL bullets_Spawn
    LD A, L
    ADD A, 3
    AND 63
    JP bullets_Spawn

cave_FireOdd5Way:
    CALL cave_MuzzleFlash
    CALL boss_GetAimedAngleFromDE
    LD L, A
    SUB 6
    AND 63
    CALL bullets_Spawn
    LD A, L
    SUB 3
    AND 63
    CALL bullets_Spawn
    LD A, L
    CALL bullets_Spawn
    LD A, L
    ADD A, 3
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 6
    AND 63
    JP bullets_Spawn

; Helper: Fire Odd 3-Way from Boss Center (B=Speed)
boss_FireAimed3Way:
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireOdd3Way

; Helper: Fire Odd 5-Way from Boss Center (B=Speed)
boss_FireOdd5WayCenter:
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireOdd5Way

; -----------------------------------------------------------------------------
; CAVE Emitter 2: 偶数弾 (Even-Way Aimed Fans: 2-Way, 4-Way, 6-Way)
;   Straddles the player's position with NO center bullet!
;   Unified Visual Rule: ALWAYS Palette $80 (Cyan Hollow Ring 〇)!
;   Input: D = Spawn X, E = Spawn Y, B = Speed (0..2)
; -----------------------------------------------------------------------------
cave_FireEven2Way:
    LD C, $80                   ; Enforce $80 (Cyan Hollow Ring 〇) for ALL Even-Way Fans!
    CALL boss_GetAimedAngleFromDE
    LD L, A
    SUB 2
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 2
    AND 63
    JP bullets_Spawn

cave_FireEven4Way:
    ; On HELL (VAR_DIFFICULTY == 2), automatically upgrade 4-Way Even -> 6-Way Even Pincer!
    LD A, (VAR_DIFFICULTY)
    CP 2
    JP NC, cave_FireEven6Way
    LD C, $80                   ; Enforce $80 (Cyan Hollow Ring 〇) for ALL Even-Way Fans!
    CALL boss_GetAimedAngleFromDE
    LD L, A
    SUB 6
    AND 63
    CALL bullets_Spawn
    LD A, L
    SUB 2
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 2
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 6
    AND 63
    JP bullets_Spawn

cave_FireEven6Way:
    LD C, $80                   ; Enforce $80 (Cyan Hollow Ring 〇) for ALL Even-Way Fans!
    CALL boss_GetAimedAngleFromDE
    LD L, A
    SUB 10
    AND 63
    CALL bullets_Spawn
    LD A, L
    SUB 6
    AND 63
    CALL bullets_Spawn
    LD A, L
    SUB 2
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 2
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 6
    AND 63
    CALL bullets_Spawn
    LD A, L
    ADD A, 10
    AND 63
    JP bullets_Spawn

boss_FireEven4WayCenter:
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireEven4Way

boss_FireEven6WayCenter:
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireEven6Way

; -----------------------------------------------------------------------------
; CAVE Emitter 3: ばら撒き弾 (Multi-Speed Random Scatter Barrage!)
;   Unified Visual Rule: ALWAYS Palette $B0 (Yellow/Lime Cross Star ✦)!
;   Input: D = Spawn X, E = Spawn Y
; -----------------------------------------------------------------------------
cave_FireBaraMaki:
    ; Aimed cone bara-maki: angle = aimed + random(-7..+8), speed = random(0..2)
    LD C, $B0                   ; Enforce $B0 (Yellow/Lime Cross Star ✦) for ALL Bara-Maki!
    CALL boss_GetAimedAngleFromDE
    LD L, A
    CALL rng_Next
    LD H, A
    ; Pick random speed B in 0..2 from bits 4..5
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    CP 3
    JR C, .bm_spd
    LD A, 1
.bm_spd:
    LD B, A
    ; Random angle offset in -7..+8 from bits 0..3
    LD A, H
    AND 15
    SUB 7
    ADD A, L
    AND 63
    JP bullets_Spawn

cave_FireBaraMakiWide:
    ; Wide volcano bara-maki: angle = random(-15..+16), speed = random(0..2)
    LD C, $B0                   ; Enforce $B0 (Yellow/Lime Cross Star ✦) for ALL Bara-Maki!
    CALL rng_Next
    LD H, A
    ; Pick random speed B in 0..2
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    CP 3
    JR C, .bmw_spd
    LD A, 2
.bmw_spd:
    LD B, A
    ; Wide downward cone (-15..+16)
    LD A, H
    AND 31
    SUB 15
    AND 63
    JP bullets_Spawn

; -----------------------------------------------------------------------------
; CAVE Emitter 4: Spinning Ring / Winder Generator
;   Unified Visual Rule: ALWAYS Palette $90 (Magenta Solid Orb ●)!
; -----------------------------------------------------------------------------
boss_FireRing:
    LD C, $90                   ; Enforce $90 (Magenta Solid Orb ●) for ALL Spinning Rings!
    LD E, 0
.ring_lp:
    PUSH AF
    PUSH BC
    PUSH DE
    ADD A, E
    AND 63
    CALL bullets_SpawnBossCenter
    POP DE
    POP BC
    POP AF
    PUSH AF
    LD A, E
    ADD A, D
    LD E, A
    CP 64
    JR C, .cont_ring
    POP AF
    RET
.cont_ring:
    POP AF
    JR .ring_lp

; -----------------------------------------------------------------------------
; Helper: Fire 4-Arm Vortex Spiral (4 symmetric arms 90 deg apart -> 4 solid streams!)
;   Input: A = base angle (0..63), B = speed (0..2)
; -----------------------------------------------------------------------------
boss_Fire4ArmSpiral:
    LD C, $90                   ; Magenta Solid Orb ●
    LD D, 16                    ; 64 / 16 = 4 symmetric arms on NOVICE/NORMAL
    LD H, A
    LD A, (VAR_DIFFICULTY)
    CP 2
    LD A, H
    JR C, .arm4_go
    LD D, 8                     ; On HELL: 64 / 8 = 8-ARM ULTRA VORTEX!!
.arm4_go:
    JP boss_FireRing

; -----------------------------------------------------------------------------
; BOSS 0: CHRONO SERAPH (Concentric Wave Rings + Multi-Burst Fan Waves + 4-Arm Vortex!)
; -----------------------------------------------------------------------------
boss0_Patterns:
    LD A, (VAR_BOSS_PHASE)
    OR A
    JP Z, .b0_p0
    DEC A
    JP Z, .b0_p1
    JP .b0_p2

.b0_p0:
    ; Phase 1 (+1 Tier Thicker):
    ;   - Cycle A (bit 6 == 0): 4-Wave Concentric 16-Way Ring Ripple (frames 4, 15, 26, 37)!
    ;   - Cycle B (bit 6 == 1): 5-Wave Burst of 4-Way EVEN Fan + 3-Wave Burst of 3-Way ODD Fan!
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b0_p0_fans
    AND 63
    CP 4
    JR Z, .b0_p0_ring
    CP 15
    JR Z, .b0_p0_ring
    CP 26
    JR Z, .b0_p0_ring
    CP 37
    RET NZ
.b0_p0_ring:
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0                     ; Slow crisp concentric rings (4 ripples x 16 = 64 bullets!)
    LD D, 4                     ; 16-Way dense ring!
    CALL boss_FireRing
    LD A, 4
    JP sfx_Trigger

.b0_p0_fans:
    AND 63
    CP 4
    JR Z, .b0_p0_ev
    CP 10
    JR Z, .b0_p0_ev
    CP 16
    JR Z, .b0_p0_ev
    CP 22
    JR Z, .b0_p0_ev
    CP 28
    JR Z, .b0_p0_ev
    CP 34
    JR Z, .b0_p0_od
    CP 39
    JR Z, .b0_p0_od
    CP 44
    RET NZ
.b0_p0_od:
    LD B, 1
    JP boss_FireAimed3Way
.b0_p0_ev:
    LD B, 1
    JP boss_FireEven4WayCenter

.b0_p1:
    ; Phase 2 (+1 Tier Thicker): "HIGH-DENSITY 4-ARM VORTEX STREAM + 5-WAVE 6-WAY EVEN WALL"
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b0_p1_wave2
    AND 63
    CP 44
    RET NC
    AND 3
    RET NZ
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    JP boss_Fire4ArmSpiral

.b0_p1_wave2:
    AND 63
    CP 4
    JR Z, .b0_p1_ev
    CP 11
    JR Z, .b0_p1_ev
    CP 18
    JR Z, .b0_p1_ev
    CP 25
    JR Z, .b0_p1_ev
    CP 32
    JR Z, .b0_p1_ev
    CP 39
    RET NZ
    LD B, 2
    JP boss_FireOdd5WayCenter
.b0_p1_ev:
    LD B, 1
    JP boss_FireEven6WayCenter

.b0_p2:
    ; Phase 3 (+1 Tier Thicker): "TWIN MEGA-LASER + 5-WAVE 5-WAY ODD BARRAGE + BARA-MAKI"
    LD A, (VAR_BOSS_TMR)
    AND 127
    JR NZ, .b0_p2_waves
    CALL boss_StartTwinLaser
.b0_p2_waves:
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 4
    JR Z, .b0_p2_odd
    CP 11
    JR Z, .b0_p2_odd
    CP 18
    JR Z, .b0_p2_odd
    CP 25
    JR Z, .b0_p2_odd
    CP 32
    JR Z, .b0_p2_odd
    ; Frames 34..45: dense yellow Bara-Maki sprinkle (every 2 frames)
    CP 34
    RET C
    CP 46
    RET NC
    AND 1
    RET NZ
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireBaraMaki
.b0_p2_odd:
    LD B, 1
    JP boss_FireOdd5WayCenter

; -----------------------------------------------------------------------------
; BOSS 1: IGNIS REX (X-Cross Curtain Waves + 3-Wave 6-Way Wall + 4-Petal Lotus!)
; -----------------------------------------------------------------------------
boss1_Patterns:
    LD A, (VAR_BOSS_PHASE)
    OR A
    JP Z, .b1_p0
    DEC A
    JP Z, .b1_p1
    JP .b1_p2

.b1_p0:
    ; Phase 1 (+1 Tier Thicker):
    ;   - Cycle A (bit 6 == 0): 10-Wave Dense X-Cross Curtain (every 4 frames!) + center 3-Way ODD
    ;   - Cycle B (bit 6 == 1): 4-Wave 6-Way EVEN Wall (〇 $80) + 3-Way Magma Orbs!
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b1_p0_wall
    AND 63
    CP 44
    RET NC
    AND 3
    RET NZ
    LD A, (VAR_BOSS_CX)
    SUB 24
    LD D, A
    LD A, (VAR_BOSS_CY)
    LD E, A
    LD A, 6
    LD B, 1
    LD C, $90
    CALL bullets_Spawn
    LD A, (VAR_BOSS_CX)
    ADD A, 24
    LD D, A
    LD A, (VAR_BOSS_CY)
    LD E, A
    LD A, 58
    LD B, 1
    LD C, $90
    JP bullets_Spawn

.b1_p0_wall:
    AND 63
    CP 4
    JR Z, .b1_p0_ev6
    CP 13
    JR Z, .b1_p0_ev6
    CP 22
    JR Z, .b1_p0_ev6
    CP 31
    JR Z, .b1_p0_ev6
    CP 40
    RET NZ
    LD A, 1
    LD B, $FF
    LD C, 2
    CALL esprites_SpawnFromBoss
    LD A, 1
    LD B, 0
    LD C, 3
    CALL esprites_SpawnFromBoss
    LD A, 1
    LD B, 1
    LD C, 2
    JP esprites_SpawnFromBoss
.b1_p0_ev6:
    LD B, 1
    JP boss_FireEven6WayCenter

.b1_p1:
    ; Phase 2 (+1 Tier Thicker): "3-SPEED STACKED 5-WAY ODD x3 + 4-WAVE 16-WAY CONCENTRIC RINGS"
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b1_p1_rings
    AND 63
    CP 4
    JR Z, .b1_p1_stack
    CP 19
    JR Z, .b1_p1_stack
    CP 34
    RET NZ
.b1_p1_stack:
    LD B, 0
    CALL boss_FireOdd5WayCenter
    LD B, 1
    CALL boss_FireOdd5WayCenter
    LD B, 2
    JP boss_FireOdd5WayCenter
.b1_p1_rings:
    AND 63
    CP 4
    JR Z, .b1_p1_r
    CP 15
    JR Z, .b1_p1_r
    CP 26
    JR Z, .b1_p1_r
    CP 37
    RET NZ
.b1_p1_r:
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    LD D, 4                     ; 16-Way dense ring!
    JP boss_FireRing

.b1_p2:
    ; Phase 3 (+1 Tier Thicker): "DENSE 4-PETAL CRIMSON LOTUS + 4-WAVE 4-WAY EVEN + TWIN LASER"
    LD A, (VAR_BOSS_TMR)
    AND 127
    JR NZ, .b1_p2_mix
    CALL boss_StartTwinLaser
.b1_p2_mix:
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 44
    RET NC
    ; Every 3rd frame? Use bit mask (AND 3 == 0 or 2 -> every 2 frames for ultra-lush petals!)
    AND 3
    CP 0
    JR Z, .b1_p2_lotus
    CP 2
    JR NZ, .b1_p2_ev
.b1_p2_lotus:
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    LD C, $90
    PUSH AF
    CALL bullets_SpawnBossCenter
    POP AF
    PUSH AF
    ADD A, 32
    AND 63
    CALL bullets_SpawnBossCenter
    POP AF
    PUSH AF
    NEG
    AND 63
    CALL bullets_SpawnBossCenter
    POP AF
    NEG
    ADD A, 32
    AND 63
    JP bullets_SpawnBossCenter

.b1_p2_ev:
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 9
    JR Z, .b1_p2_do_ev
    CP 19
    JR Z, .b1_p2_do_ev
    CP 29
    JR Z, .b1_p2_do_ev
    CP 39
    RET NZ
.b1_p2_do_ev:
    LD B, 1
    JP boss_FireEven4WayCenter

; -----------------------------------------------------------------------------
; BOSS 2: SOLARIS OVERLORD (16-Way Geometric Ripple Cage + 4-Arm Vortex + Wave Walls)
; -----------------------------------------------------------------------------
boss2_Patterns:
    LD A, (VAR_BOSS_PHASE)
    OR A
    JP Z, .b2_p0
    DEC A
    JP Z, .b2_p1
    JP .b2_p2

.b2_p0:
    ; Phase 1 (+1 Tier Thicker): 4-Wave 16-Way Concentric Rings <-> 5-Wave ODD & EVEN Bursts!
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b2_p0_bursts
    AND 63
    CP 4
    JR Z, .b2_p0_r
    CP 14
    JR Z, .b2_p0_r
    CP 24
    JR Z, .b2_p0_r
    CP 34
    RET NZ
.b2_p0_r:
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    LD D, 4                     ; 16-Way concentric ripple!
    JP boss_FireRing

.b2_p0_bursts:
    AND 63
    CP 4
    JR Z, .b2_p0_od
    CP 9
    JR Z, .b2_p0_od
    CP 14
    JR Z, .b2_p0_od
    CP 19
    JR Z, .b2_p0_od
    CP 25
    JR Z, .b2_p0_ev
    CP 30
    JR Z, .b2_p0_ev
    CP 35
    JR Z, .b2_p0_ev
    CP 40
    RET NZ
.b2_p0_ev:
    LD B, 1
    JP boss_FireEven6WayCenter
.b2_p0_od:
    LD B, 1
    JP boss_FireOdd5WayCenter

.b2_p1:
    ; Phase 2 (+1 Tier Thicker): "ULTRA-DENSE 4-ARM VORTEX STREAM + 5-WAVE 6-WAY EVEN WALL"
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b2_p1_ev6
    AND 63
    CP 44
    RET NC
    AND 1                       ; Every 2 frames -> ribbon-thick 4-arm vortex!
    RET NZ
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    JP boss_Fire4ArmSpiral

.b2_p1_ev6:
    AND 63
    CP 4
    JR Z, .b2_p1_do_ev
    CP 12
    JR Z, .b2_p1_do_ev
    CP 20
    JR Z, .b2_p1_do_ev
    CP 28
    JR Z, .b2_p1_do_ev
    CP 36
    RET NZ
.b2_p1_do_ev:
    LD B, 1
    JP boss_FireEven6WayCenter

.b2_p2:
    ; Phase 3 (+1 Tier Thicker): "LAST SPELL: RIBBON 4-ARM VORTEX + 5-WAVE 5-WAY ODD + TWIN LASER"
    LD A, (VAR_BOSS_TMR)
    AND 127
    JR NZ, .b2_p2_w
    CALL boss_StartTwinLaser
.b2_p2_w:
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b2_p2_fans
    AND 63
    CP 44
    RET NC
    AND 1
    RET NZ
    LD A, (VAR_BOSS_ANG1)
    ADD A, 3
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    JP boss_Fire4ArmSpiral

.b2_p2_fans:
    AND 63
    CP 4
    JR Z, .b2_p2_od
    CP 10
    JR Z, .b2_p2_od
    CP 16
    JR Z, .b2_p2_od
    CP 22
    JR Z, .b2_p2_od
    CP 29
    JR Z, .b2_p2_ev
    CP 36
    JR Z, .b2_p2_ev
    CP 43
    RET NZ
.b2_p2_ev:
    LD B, 1
    CALL boss_FireEven6WayCenter
    LD A, 1
    LD B, $FF
    LD C, 3
    CALL esprites_SpawnFromBoss
    LD A, 1
    LD B, 1
    LD C, 3
    JP esprites_SpawnFromBoss
.b2_p2_od:
    LD B, 2
    JP boss_FireOdd5WayCenter

; -----------------------------------------------------------------------------
; BOSS 3 (EX TRUE FINAL BOSS): VESPA — DESPAIR-LEVEL +2 TIER 96-BULLET APOCALYPSE!!
;   Inspired by DoDonPachi Hibachi: relentless layered 96-bullet geometric hell!
; -----------------------------------------------------------------------------
boss3_Patterns:
    LD A, (VAR_BOSS_PHASE)
    OR A
    JP Z, .b3_p0
    DEC A
    JP Z, .b3_p1
    JP .b3_p2

.b3_p0:
    ; VESPA Phase 1: "HIVE QUADRUPLE RIPPLE & NEEDLE STORM"
    ;   - Cycle A: 16-Way Concentric Rings EVERY 9 frames (4 full ripples = 64 bullets)
    ;              + Fast 5-Way ODD Aimed bursts slicing right through the rings!
    ;   - Cycle B: Relentless 5-Wave 5-Way Fast ODD + 4-Wave 6-Way EVEN Walls!
    LD A, (VAR_BOSS_TMR)
    BIT 6, A
    JR NZ, .b3_p0_storm
    AND 63
    CP 4
    JR Z, .b3_p0_r
    CP 13
    JR Z, .b3_p0_r
    CP 22
    JR Z, .b3_p0_r
    CP 31
    JR Z, .b3_p0_r
    CP 18
    JR Z, .b3_p0_slice
    CP 36
    RET NZ
.b3_p0_slice:
    LD B, 2
    JP boss_FireOdd5WayCenter
.b3_p0_r:
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    LD D, 4                     ; 16-Way dense concentric ring!
    JP boss_FireRing

.b3_p0_storm:
    AND 63
    CP 4
    JR Z, .b3_p0_od
    CP 9
    JR Z, .b3_p0_od
    CP 14
    JR Z, .b3_p0_od
    CP 19
    JR Z, .b3_p0_od
    CP 24
    JR Z, .b3_p0_od
    CP 29
    JR Z, .b3_p0_ev
    CP 34
    JR Z, .b3_p0_ev
    CP 39
    JR Z, .b3_p0_ev
    CP 44
    RET NZ
.b3_p0_ev:
    LD B, 1
    JP boss_FireEven6WayCenter
.b3_p0_od:
    LD B, 2
    JP boss_FireOdd5WayCenter

.b3_p1:
    ; VESPA Phase 2: "TWIN LASER PRISON + 8-PETAL HELL LOTUS + ODD/EVEN CROSSFIRE"
    LD A, (VAR_BOSS_TMR)
    AND 95
    JR NZ, .b3_p1_lotus
    CALL boss_StartTwinLaser
.b3_p1_lotus:
    ; Every 2 frames during stationary window: 4-Petal Counter-Rotating Hell Lotus!
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 45
    RET NC
    BIT 0, A
    JR NZ, .b3_p1_cross
    LD A, (VAR_BOSS_ANG1)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    LD C, $90
    PUSH AF
    CALL bullets_SpawnBossCenter
    POP AF
    PUSH AF
    ADD A, 32
    AND 63
    CALL bullets_SpawnBossCenter
    POP AF
    PUSH AF
    NEG
    AND 63
    CALL bullets_SpawnBossCenter
    POP AF
    NEG
    ADD A, 32
    AND 63
    JP bullets_SpawnBossCenter

.b3_p1_cross:
    ; Alternating Fast 5-Way ODD & 6-Way EVEN slicing across the Hell Lotus every 10 frames!
    CP 7
    JR Z, .b3_p1_od
    CP 17
    JR Z, .b3_p1_ev
    CP 27
    JR Z, .b3_p1_od
    CP 37
    RET NZ
.b3_p1_ev:
    LD B, 1
    JP boss_FireEven6WayCenter
.b3_p1_od:
    LD B, 2
    JP boss_FireOdd5WayCenter

.b3_p2:
    ; VESPA Phase 3 (TRUE FINAL DESPAIR): "HIBACHI / VESPA 96-BULLET APOCALYPSE!!"
    ;   Combines Ribbon 4-Arm Vortex + 16-Way Concentric Ripples + Fast 5-Way ODD
    ;   + 6-Way EVEN Walls + Multi-Speed Yellow Bara-Maki Storm + Twin Mega-Laser!
    LD A, (VAR_BOSS_TMR)
    AND 95
    JR NZ, .b3_p2_core
    CALL boss_StartTwinLaser
.b3_p2_core:
    LD A, (VAR_BOSS_TMR)
    AND 63
    CP 45
    RET NC
    ; Every 2 frames (even): Ultra-Dense 4-Arm Vortex Spiral (● $90)!
    BIT 0, A
    JR NZ, .b3_p2_hell
    LD A, (VAR_BOSS_ANG1)
    ADD A, 3
    AND 63
    LD (VAR_BOSS_ANG1), A
    LD B, 0
    JP boss_Fire4ArmSpiral

.b3_p2_hell:
    ; Odd frames: 16-Way Ripple at 5 & 25, Fast 5-Way ODD at 11 & 31, 6-Way EVEN at 19 & 39,
    ; PLUS Yellow Multi-Speed Bara-Maki Storm on all other odd frames!
    CP 5
    JR Z, .b3_p2_ring
    CP 25
    JR Z, .b3_p2_ring
    CP 11
    JR Z, .b3_p2_od
    CP 31
    JR Z, .b3_p2_od
    CP 19
    JR Z, .b3_p2_ev
    CP 39
    JR Z, .b3_p2_ev
    ; Multi-Speed Yellow Bara-Maki Storm!
    LD A, (VAR_BOSS_CX)
    LD D, A
    LD A, (VAR_BOSS_CY)
    ADD A, 8
    LD E, A
    JP cave_FireBaraMakiWide
.b3_p2_ring:
    LD A, (VAR_BOSS_ANG2)
    ADD A, 2
    AND 63
    LD (VAR_BOSS_ANG2), A
    LD B, 1
    LD D, 4                     ; 16-Way fast ripple!
    JP boss_FireRing
.b3_p2_od:
    LD B, 2
    JP boss_FireOdd5WayCenter
.b3_p2_ev:
    LD B, 1
    JP boss_FireEven6WayCenter

; =============================================================================
; Boss Mega-Laser Warning Sight & Screen-Splitting Beam Engine
; =============================================================================
boss_StartTwinLaser:
    ; Lock Twin Mega-Lasers directly to the Boss's own Left & Right Main Cannons!
    ; While VAR_LASER_STATE != 0, boss_Update freezes the boss on the spot so the
    ; beams ALWAYS fire straight out of the boss's cannons (never empty space)!
    LD A, 1
    LD (VAR_LASER_STATE), A
    LD A, (VAR_BOSS_ID)
    CP 3
    JR NC, .vespa_lsr
    ; Giant Bosses 0..2 (8 tiles wide: COL..COL+7): Left Cannon = COL+1, Right Cannon = COL+6
    LD A, (VAR_BOSS_COL)
    ADD A, 1
    LD (VAR_LASER_COL1), A
    LD A, (VAR_BOSS_COL)
    ADD A, 6
    LD (VAR_LASER_COL2), A
    JR .lsr_sfx
.vespa_lsr:
    ; Compact Boss 3 VESPA (centered at COL+3..COL+4): Left Wing = COL+2, Right Wing = COL+5
    LD A, (VAR_BOSS_COL)
    ADD A, 2
    LD (VAR_LASER_COL1), A
    LD A, (VAR_BOSS_COL)
    ADD A, 5
    LD (VAR_LASER_COL2), A
.lsr_sfx:
    LD A, 5                     ; SE 05: Laser Warning Siren
    JP sfx_Trigger

boss_UpdateAndDrawLaser:
    LD A, (VAR_LASER_STATE)
    OR A
    RET Z
    INC A
    LD (VAR_LASER_STATE), A
    CP 90
    JR C, .active_lsr
    XOR A
    LD (VAR_LASER_STATE), A
    RET

.active_lsr:
    LD B, 45
    LD C, A
    LD A, (VAR_DIFFICULTY)
    CP 2
    LD A, C
    JR C, .lsr_w_chk
    LD B, 25                    ; On HELL: Twin Mega-Laser fires after just 25 frames (0.4s) warning!
.lsr_w_chk:
    CP B
    JR NC, .fire_beam

    LD A, (VAR_FRAME)
    AND 2
    RET Z
    LD A, (VAR_LASER_COL1)
    CALL .draw_warn_col
    LD A, (VAR_LASER_COL2)
    JP .draw_warn_col

.fire_beam:
    JR NZ, .no_fire_sfx
    LD A, 15
    LD (VAR_SHAKE_TMR), A
    LD A, 7                     ; SE 07: Mega-Laser Roar
    CALL sfx_Trigger
.no_fire_sfx:
    LD A, (VAR_LASER_COL1)
    CALL .draw_beam_col
    LD A, (VAR_LASER_COL2)
    JP .draw_beam_col

.draw_warn_col:
    LD E, A
    LD D, 0
    LD HL, RAM_NAMETBL + 6 * 32
    ADD HL, DE
    LD DE, 32
    LD B, 18
.w_lp:
    LD (HL), $0C
    ADD HL, DE
    DJNZ .w_lp
    RET

.draw_beam_col:
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (VAR_PL_X)
    SUB D
    ADD A, 4
    CP 16
    JR NC, .draw_b_tiles
    PUSH BC
    CALL player_Hit
    POP BC

.draw_b_tiles:
    LD A, C
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_NAMETBL + 6 * 32
    ADD HL, DE
    LD DE, 30
    LD B, 18
.b_lp:
    LD (HL), $0E
    INC HL
    LD (HL), $0D
    INC HL
    LD (HL), $0F
    ADD HL, DE
    DJNZ .b_lp
    RET

; =============================================================================
; State 3: Boss Defeated Chain-Explosion Sequence (Pitch-Black Arena)
; =============================================================================
update_ExplodeState:
    CALL nametbl_ClearPlayfieldBlack
    CALL sat_ClearAll

    LD A, (VAR_FRAME)
    AND 2
    CALL Z, boss_DrawBGBody

    LD A, (VAR_STATE_TMR)
    AND 7
    JR NZ, .no_new_exp
    CALL rng_Next
    AND 31
    SUB 16
    LD HL, VAR_BOSS_CX
    ADD A, (HL)
    LD B, A
    CALL rng_Next
    AND 15
    SUB 8
    LD HL, VAR_BOSS_CY
    ADD A, (HL)
    LD C, A
    CALL esprites_SpawnExplosion
    LD A, 6
    LD (VAR_SHAKE_TMR), A
    LD A, 7
    CALL sfx_Trigger
.no_new_exp:
    CALL esprites_UpdateAndDraw
    CALL player_DrawSprites
    CALL hud_UpdateDynamic

    LD HL, VAR_STATE_TMR
    DEC (HL)
    JP NZ, main_loop

    ; If in Single-Boss Practice Mode (VAR_GAME_MODE >= 1), clearing the selected boss wins!
    LD A, (VAR_GAME_MODE)
    OR A
    JR NZ, .all_clear

    ; Award +1 Bonus Bomb
    LD A, (VAR_PL_BOMBS)
    CP 5
    JR NC, .no_b_inc
    INC A
    LD (VAR_PL_BOMBS), A
.no_b_inc:

    ; Advance to Next Boss (0 -> 1 -> 2, and on NORMAL/HELL or INVINCIBLE mode also unlock FINAL BOSS 3: VESPA!)
    LD A, (VAR_DIFFICULTY)
    LD HL, VAR_INVINC_MODE
    OR (HL)
    LD B, 3                     ; 3 Bosses on NOVICE (when Invincible is OFF)
    JR Z, .chk_nb
    LD B, 4                     ; 4 Bosses (includes FINAL BOSS VESPA!) on NORMAL, HELL, or INVINCIBLE!
.chk_nb:
    LD A, (VAR_BOSS_ID)
    INC A
    CP B
    JR NC, .all_clear
    LD (VAR_BOSS_ID), A
    CALL enter_IntroState
    JP main_loop

.all_clear:
    CALL enter_VictoryState
    JP main_loop

; =============================================================================
; State 4: ALL CLEAR / Victory Result Screen
; =============================================================================
enter_VictoryState:
    LD A, STATE_VICTORY
    LD (VAR_STATE), A
    CALL sat_ClearAll
    CALL nametbl_ClearAll
    CALL hud_InitStatic
    CALL hud_UpdateDynamic

    LD A, (VAR_PL_LIVES)
    OR A
    JR Z, .no_l_bon
    LD B, A
.l_bon_lp:
    PUSH BC
    LD A, 200
    CALL score_AddTens
    POP BC
    DJNZ .l_bon_lp
.no_l_bon:
    CALL hud_UpdateDynamic

    LD HL, RAM_NAMETBL + 4 * 32 + 3
    LD DE, str_vic_1
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 7 * 32 + 2
    LD DE, str_vic_2
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 10 * 32 + 2
    LD DE, str_vic_3
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 14 * 32 + 3
    LD DE, str_vic_4
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 19 * 32 + 2
    LD DE, str_press_space
    CALL nametbl_DrawStr

    LD HL, bgm_track_05
    CALL sound_PlayBGM
    RET

update_VictoryState:
    LD A, (VAR_INPUT_EDGE)
    AND $30
    JP Z, main_loop
    CALL enter_TitleState
    JP main_loop

; =============================================================================
; State 5: Game Over / Instant Continue Screen
; =============================================================================
enter_GameOverState:
    LD A, STATE_GAMEOVER
    LD (VAR_STATE), A
    CALL sat_ClearAll
    CALL nametbl_ClearPlayfieldBlack
    CALL hud_UpdateDynamic

    LD HL, RAM_NAMETBL + 7 * 32 + 7
    LD DE, str_gameover
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 11 * 32 + 2
    LD DE, str_continue
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 14 * 32 + 2
    LD DE, str_cont_title
    CALL nametbl_DrawStr

    LD HL, RAM_NAMETBL + 18 * 32 + 2
    LD DE, str_press_space
    CALL nametbl_DrawStr

    LD HL, bgm_track_06
    CALL sound_PlayBGM
    RET

update_GameOverState:
    LD A, (VAR_INPUT_EDGE)
    BIT 4, A
    JR NZ, .do_cont
    BIT 5, A
    JP Z, main_loop
    CALL enter_TitleState
    JP main_loop
.do_cont:
    ; Reset Score & Graze X4 Gauge to 0 on Continue (arcade standard; Hi-Score is preserved!)
    LD HL, VAR_SCORE
    LD B, 6
    XOR A
.clr_cont_scr:
    LD (HL), A
    INC HL
    DJNZ .clr_cont_scr
    LD (VAR_GRAZE_CNT), A
    LD A, 3
    LD (VAR_PL_LIVES), A
    LD A, 3
    LD (VAR_PL_BOMBS), A
    CALL enter_IntroState
    JP main_loop

; =============================================================================
; HARD ROCK AY-3-8910 PSG SOUND ENGINE
;   - Ch A: Distorted Power-Chord Arpeggio & Lead Guitar with pick attack envelope
;   - Ch B: 16th-Note Octave Gallop Bass with punchy decay envelope
;   - Ch C: Real-Time Rock Drum Kit (1=Kick, 2=Snare, 3=HiHat, 4=Crash) + 8 SFX!
; =============================================================================
psg_Write:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

psg_Silence:
    XOR A
    LD (VAR_CHA_VOL), A
    LD (VAR_CHB_VOL), A
    LD (VAR_CHC_VOL), A
    LD (VAR_DRUM_TMR), A
    LD (VAR_SFX_TMR), A
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 8
    LD E, 0
    CALL psg_Write
    LD A, 9
    LD E, 0
    CALL psg_Write
    LD A, 10
    LD E, 0
    JP psg_Write

sound_PlayBGM:
    LD (VAR_BGM_PTR), HL
    XOR A
    LD (VAR_BGM_POS), A
    LD A, 1
    LD (VAR_BGM_TICK), A
    RET

; Stop BGM completely (mutes Ch A, Ch B, and BGM drums while allowing Ch C SFX!)
sound_StopBGM:
    LD HL, bgm_silent
    CALL sound_PlayBGM
    XOR A
    LD (VAR_ARP_NOTE), A
    LD (VAR_CHA_VOL), A
    LD (VAR_CHB_VOL), A
    LD (VAR_DRUM_TMR), A
    LD A, 8
    LD E, 0
    CALL psg_Write
    LD A, 9
    LD E, 0
    JP psg_Write

bgm_silent:
    DB 60, 0, 0, 0,  0

; Trigger Priority Sound Effect (1..8) on Channel C:
;   1 = Wide Plasma Shot
;   2 = Focus Laser Pulse
;   3 = Graze Metallic Spark
;   4 = Enemy Danmaku Burst
;   5 = Warning Siren / Laser Lock
;   6 = Hyper Power-Up Guitar Tapping Arpeggio
;   7 = Mega Explosion / Nova Bomb / Mega-Laser Roar
;   8 = Player Ship Crash Explosion
sfx_Trigger:
    LD HL, VAR_SFX_ID
    CP (HL)
    JR C, .check_tmr
    JR .set_sfx
.check_tmr:
    LD B, A
    LD A, (VAR_SFX_TMR)
    OR A
    LD A, B
    RET NZ
.set_sfx:
    LD (VAR_SFX_ID), A
    LD A, 14
    LD (VAR_SFX_TMR), A
    RET

; Short, punchy 4-frame metallic armor impact SE when Player Shots hit a Boss or Mid-Boss!
; Only triggers if no higher-priority SE (graze/warning/powerup/explosion) is currently playing.
sfx_TriggerBossHit:
    LD A, (VAR_SFX_TMR)
    OR A
    JR Z, .do_bhit
    LD A, (VAR_SFX_ID)
    CP 3
    RET NC                      ; Do not interrupt Graze (3), Danmaku (4), Warning (5), PowerUp (6), Explosion (7/8)!
.do_bhit:
    LD A, 2                     ; SE 2: Punchy Low-Mid Armor Impact Pulse
    LD (VAR_SFX_ID), A
    LD A, 4                     ; Short 4-frame thud so rapid hits sound like "BAP-BAP-BAP!"
    LD (VAR_SFX_TMR), A
    RET

sound_Update:
    ; 1. Check if current BGM note tick expired
    LD HL, VAR_BGM_TICK
    DEC (HL)
    JP NZ, .sustain_frame

    ; Load next 4-byte step from (VAR_BGM_PTR) + VAR_BGM_POS * 4:
    ;   +0: Duration (0 = loop)
    ;   +1: Lead Guitar Note A (bit 7 = Power-Chord Arpeggio flag!)
    ;   +2: Bass Guitar Note B
    ;   +3: Rock Drum Trigger (0=none, 1=Kick, 2=Snare, 3=HiHat, 4=Crash)
    LD HL, (VAR_BGM_PTR)
    LD A, (VAR_BGM_POS)
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .note_ok
    XOR A
    LD (VAR_BGM_POS), A
    LD HL, (VAR_BGM_PTR)
    LD A, (HL)
.note_ok:
    LD (VAR_BGM_TICK), A
    INC HL
    LD B, (HL)                  ; B = Lead Note A (with optional $80 power-chord bit)
    INC HL
    LD C, (HL)                  ; C = Bass Note B
    INC HL
    LD D, (HL)                  ; D = Drum Trigger (0..4)

    ; Advance BGM position
    LD HL, VAR_BGM_POS
    INC (HL)

    ; Trigger Rock Drum if D != 0
    LD A, D
    OR A
    JR Z, .set_lead
    LD (VAR_DRUM_ID), A
    LD A, 5
    LD (VAR_DRUM_TMR), A

.set_lead:
    ; Save Lead Note (including $80 power-chord flag) for per-frame arpeggiator
    LD A, B
    LD (VAR_ARP_NOTE), A
    AND $7F
    JR Z, .mute_a
    CALL .set_cha_pitch
    ; Pick Attack Volume = 13!
    LD A, 13
    LD (VAR_CHA_VOL), A
    LD E, A
    LD A, 8
    CALL psg_Write
    JR .set_bass
.mute_a:
    XOR A
    LD (VAR_CHA_VOL), A
    LD E, 0
    LD A, 8
    CALL psg_Write

.set_bass:
    LD A, C
    OR A
    JR Z, .mute_b
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, data_psg_notes
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, 2
    CALL psg_Write
    LD A, 3
    LD E, D
    CALL psg_Write
    ; Gallop Bass Pick Attack Volume = 12!
    LD A, 12
    LD (VAR_CHB_VOL), A
    LD E, A
    LD A, 9
    CALL psg_Write
    JR .update_ch_c
.mute_b:
    XOR A
    LD (VAR_CHB_VOL), A
    LD E, 0
    LD A, 9
    CALL psg_Write
    JR .update_ch_c

.sustain_frame:
    ; Per-frame Hard Rock Guitar Distortion / Power-Chord Arpeggio & Envelope Decay!
    LD A, (VAR_ARP_NOTE)
    OR A
    JR Z, .decay_bass
    BIT 7, A
    JR Z, .lead_vibrato
    ; Power-Chord Arpeggio ($80 flag): alternate every frame between Root and Fifth (+7 semitones)!
    AND $7F
    LD B, A
    LD A, (VAR_FRAME)
    AND 1
    LD A, B
    JR Z, .arp_set
    ADD A, 7                    ; +7 semitones = Perfect 5th Power Chord!
.arp_set:
    CALL .set_cha_pitch
    JR .decay_lead

.lead_vibrato:
    ; Subtle rock guitar vibrato on sustain ticks
    AND $7F
    CALL .set_cha_pitch

.decay_lead:
    LD A, (VAR_CHA_VOL)
    CP 11
    JR C, .decay_bass
    DEC A
    LD (VAR_CHA_VOL), A
    LD E, A
    LD A, 8
    CALL psg_Write

.decay_bass:
    ; Decay Gallop Bass from 12 -> 10 -> 9 for tight 16th-note separation!
    LD A, (VAR_CHB_VOL)
    CP 10
    JR C, .update_ch_c
    DEC A
    LD (VAR_CHB_VOL), A
    LD E, A
    LD A, 9
    CALL psg_Write

.update_ch_c:
    ; 2. Priority Gameplay SFX on Channel C overrides Rock Drums when active
    LD A, (VAR_SFX_TMR)
    OR A
    JP NZ, .run_sfx

    ; Otherwise run Hard Rock Drum Kit on Channel C!
    LD A, (VAR_DRUM_TMR)
    OR A
    JP Z, .chc_silent
    DEC A
    LD (VAR_DRUM_TMR), A
    JP Z, .chc_silent

    LD B, A                     ; B = drum tick (4..1)
    LD A, (VAR_DRUM_ID)
    CP 1
    JR Z, .drum_kick
    CP 2
    JR Z, .drum_snare
    CP 3
    JR Z, .drum_hihat
    ; 4 = Crash Cymbal
    LD A, 6
    LD E, 8
    CALL psg_Write
    LD A, 7
    LD E, $9C                   ; Noise on Ch C, Tone on A & B
    CALL psg_Write
    LD A, B
    ADD A, 9
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.drum_kick:
    ; Heavy Rock Kick Drum: low pitch drop + punchy volume
    LD A, 5
    SUB B
    ADD A, A
    ADD A, 1
    LD E, A
    LD A, 5                     ; Coarse period 1..2 (deep sub-bass punch)
    CALL psg_Write
    LD A, 4
    LD E, $70
    CALL psg_Write
    LD A, 7
    LD E, $B8                   ; Pure low tone kick
    CALL psg_Write
    LD A, B
    ADD A, 10
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.drum_snare:
    ; Explosive Rock Snare: mid-tone snap + white noise burst!
    LD A, 6
    LD E, 14
    CALL psg_Write
    LD A, 4
    LD E, 160
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $98                   ; Tone C + Noise C together!
    CALL psg_Write
    LD A, B
    ADD A, 10
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.drum_hihat:
    ; Crisp 16th-note Metallic Hi-Hat
    LD A, 6
    LD E, 3
    CALL psg_Write
    LD A, 7
    LD E, $9C                   ; Noise-only on Ch C
    CALL psg_Write
    LD A, B
    ADD A, 7
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.run_sfx:
    DEC A
    LD (VAR_SFX_TMR), A
    JP Z, .chc_silent
    LD B, A                     ; B = remaining timer (13..1)
    LD A, (VAR_SFX_ID)
    CP 1
    JP Z, .sfx_shot
    CP 2
    JP Z, .sfx_laser
    CP 3
    JP Z, .sfx_graze
    CP 4
    JP Z, .sfx_spawn
    CP 5
    JP Z, .sfx_siren
    CP 6
    JP Z, .sfx_powerup
    ; 7 or 8: Mega Explosion / Crash Roar
    LD A, 6
    LD E, 26
    CALL psg_Write
    LD A, 4
    LD E, 220
    CALL psg_Write
    LD A, 5
    LD E, 2
    CALL psg_Write
    LD A, 7
    LD E, $98
    CALL psg_Write
    LD A, B
    LD (VAR_CHC_VOL), A
    LD E, B
    LD A, 10
    JP psg_Write

.sfx_shot:
    LD A, 16
    SUB B
    ADD A, A
    ADD A, A
    ADD A, 40
    LD E, A
    LD A, 4
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 11
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.sfx_laser:
    ; Rapid high-energy focused plasma beam pulse
    LD A, 16
    SUB B
    ADD A, A
    ADD A, 22
    LD E, A
    LD A, 4
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 12
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.sfx_graze:
    LD A, 6
    LD E, 4
    CALL psg_Write
    LD A, 4
    LD E, 28
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $98
    CALL psg_Write
    LD A, 12
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.sfx_spawn:
    LD A, B
    ADD A, A
    ADD A, 75
    LD E, A
    LD A, 4
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 10
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.sfx_siren:
    ; Piercing Arcade Warning Klaxon ("ビーッ！" sharp dual-tone alarm buzz)
    LD A, (VAR_FRAME)
    AND 1
    LD E, 130                   ; ~860 Hz sharp klaxon fundamental
    JR Z, .sr_set
    LD E, 138                   ; Slight detuned buzz for authentic arcade warning feel!
.sr_set:
    LD A, 4
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 14
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.sfx_powerup:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 30
    LD E, A
    LD A, 4
    CALL psg_Write
    LD A, 5
    LD E, 0
    CALL psg_Write
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 13
    LD (VAR_CHC_VOL), A
    LD E, A
    LD A, 10
    JP psg_Write

.chc_silent:
    XOR A
    LD (VAR_SFX_ID), A
    LD (VAR_CHC_VOL), A
    LD A, 7
    LD E, $B8
    CALL psg_Write
    LD A, 10
    LD E, 0
    JP psg_Write

.set_cha_pitch:
    ; A = note index (1..48)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, data_psg_notes
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    XOR A
    CALL psg_Write
    LD A, 1
    LD E, D
    JP psg_Write

; =============================================================================
; PSG Note Frequency Table & 6 Hard Rock BGM Tracks!
;   Note indices (12 notes/octave):
;     Octave 2 (C2..B2): 1..12   (1=C2, 3=D2, 5=E2, 6=F2, 8=G2, 10=A2, 12=B2)
;     Octave 3 (C3..B3): 13..24  (13=C3, 15=D3, 17=E3, 18=F3, 20=G3, 22=A3, 24=B3)
;     Octave 4 (C4..B4): 25..36  (25=C4, 27=D4, 29=E4, 30=F4, 32=G4, 34=A4, 36=B4)
;     Octave 5 (C5..B5): 37..48  (37=C5, 39=D5, 41=E5, 42=F5, 44=G5, 46=A5, 48=B5)
;   Adding $80 to LeadNote_A enables Power-Chord Distortion Arpeggio (+7 semitones)!
;   Drum codes: 1=Kick, 2=Snare, 3=HiHat, 4=Crash
; =============================================================================
data_psg_notes:
    DW 0
    DW 855, 807, 762, 719, 679, 641, 605, 571, 539, 509, 480, 453 ; 1..12: C2..B2
    DW 428, 404, 381, 360, 339, 320, 302, 285, 269, 254, 240, 226 ; 13..24: C3..B3
    DW 214, 202, 190, 180, 170, 160, 151, 143, 135, 127, 120, 113 ; 25..36: C4..B4
    DW 107, 101, 95,  90,  85,  80,  76,  71,  67,  64,  60,  57  ; 37..48: C5..B5
    DW 53,  50,  47,  45,  42,  40,  38,  35,  33,  32,  30,  28  ; 49..60: C6..B6 (for high power-chord +7 arpeggios!)

tbl_bgm_ptrs:
    DW bgm_track_01, bgm_track_02, bgm_track_03, bgm_track_04, bgm_track_05, bgm_track_06, bgm_track_07

; BGM 01: "OVERDRIVE OVERTURE" (Title & Menu - Heavy E-Minor Power-Chord Hard Rock)
bgm_track_01:
    DB 6, $80+17, 5, 4,   6, 29, 17, 3,   6, $80+20, 5, 2,   6, 32, 17, 3
    DB 6, $80+22, 10,1,   6, 34, 22, 3,   6, $80+24, 12,2,   6, 36, 24, 3
    DB 6, $80+25, 1, 1,   6, 37, 13, 3,   6, 36,     1, 2,   6, 32, 13, 3
    DB 6, $80+27, 3, 1,   6, 39, 15, 3,   6, $80+29, 5, 2,   6, 41, 17, 4
    DB 0

; BGM 02: "CYBER VALKYRIE" (Boss 1 Chrono Seraph - Fast A-Minor Gallop Hard Rock!)
bgm_track_02:
    DB 4, $80+22, 10, 4,  4, 34, 10, 3,   4, 36, 22, 2,   4, 37, 10, 3
    DB 4, 39,     10, 1,  4, 37, 22, 3,   4, 36, 10, 2,   4, 34, 22, 3
    DB 4, $80+18, 6,  1,  4, 30, 6,  3,   4, 32, 18, 2,   4, 34, 6,  3
    DB 4, $80+20, 8,  1,  4, 32, 8,  3,   4, 36, 20, 2,   4, 39, 8,  3
    DB 4, $80+34, 10, 1,  4, 41, 22, 3,   4, 44, 10, 2,   4, 41, 22, 3
    DB 4, 39,     8,  1,  4, 37, 20, 3,   4, 36, 7,  2,   4, 32, 19, 3
    DB 0

; BGM 03: "CRIMSON STORM" (Boss 2 Ignis Rex - Aggressive D-Minor Heavy Metal Riff!)
bgm_track_03:
    DB 4, $80+15, 3,  4,  4, 27, 15, 1,   4, 30, 3,  2,   4, 27, 15, 1
    DB 4, $80+33, 3,  1,  4, 32, 15, 3,   4, 30, 3,  2,   4, 29, 15, 1
    DB 4, $80+18, 6,  1,  4, 30, 18, 3,   4, 34, 6,  2,   4, 38, 18, 1
    DB 4, $80+37, 5,  1,  4, 34, 17, 3,   4, 33, 10, 2,   4, 29, 22, 4
    DB 4, 39,     3,  1,  4, 38, 15, 3,   4, 34, 3,  2,   4, 30, 15, 1
    DB 4, 32,     8,  1,  4, 34, 20, 3,   4, 37, 10, 2,   4, 39, 22, 4
    DB 0

; BGM 04: "SOLARIS APOCALYPSE" (Boss 3 & 4 Final - High-Speed Neo-Classical Speed Metal!)
bgm_track_04:
    DB 3, $80+24, 12, 4,  3, 36, 24, 1,   3, 39, 12, 2,   3, 42, 24, 1
    DB 3, 44,     12, 1,  3, 42, 24, 3,   3, 39, 12, 2,   3, 36, 24, 1
    DB 3, $80+25, 1,  1,  3, 37, 13, 3,   3, 41, 1,  2,   3, 44, 13, 1
    DB 3, 46,     1,  1,  3, 44, 13, 3,   3, 41, 1,  2,   3, 37, 13, 1
    DB 3, $80+27, 3,  1,  3, 39, 15, 3,   3, 42, 3,  2,   3, 46, 15, 1
    DB 3, $80+47, 11, 4,  3, 46, 23, 1,   3, 42, 11, 2,   3, 39, 23, 1
    DB 0

; BGM 05: "TRIUMPH OF STEEL" (Victory Fanfare - Hard Rock Anthem)
bgm_track_05:
    DB 6, $80+25, 1,  4,  6, 29, 13, 3,   6, 32, 1,  2,   12,$80+37, 13, 4
    DB 6, $80+34, 10, 1,  6, 37, 22, 3,   12,$80+39, 15, 2,   12,$80+37, 13, 4
    DB 0

; BGM 06: "FALLEN WINGS" (Game Over - Melancholic Rock Ballad)
bgm_track_06:
    DB 10,$80+29, 5,  4,  10,28, 4,  3,   10,27, 3,  2,   20,$80+25, 1,  1
    DB 20,0,      0,  0,  0

; BGM 07: "FRONTLINE ASSAULT" (Mid-Stage 1..3 道中 - Driving E-Minor Gallop Stage Anthem!)
bgm_track_07:
    DB 4, $80+29, 5,  4,  4, 29, 17, 3,   4, 32, 5,  2,   4, 34, 17, 3
    DB 4, $80+36, 5,  1,  4, 34, 17, 3,   4, 32, 5,  2,   4, 29, 17, 3
    DB 4, $80+25, 1,  1,  4, 29, 13, 3,   4, 32, 1,  2,   4, 37, 13, 3
    DB 4, $80+39, 3,  1,  4, 37, 15, 3,   4, 34, 3,  2,   4, 36, 15, 4
    DB 4, $80+41, 5,  1,  4, 39, 17, 3,   4, 36, 5,  2,   4, 34, 17, 3
    DB 4, $80+32, 8,  1,  4, 34, 20, 3,   4, 36, 12, 2,   4, 39, 24, 3
    DB 0

; =============================================================================
; Text Strings & Lookup Tables
; =============================================================================
str_hud_boss:       DB "BOSS HP", 0
str_hud_phase:      DB "PHASE", 0
str_hud_hiscore:    DB "HI-SCR ", 0
str_hud_score:      DB "SCORE  ", 0
str_hud_graze:      DB "GRAZE", 0
str_hud_grz_nrm:    DB " GRAZE ", 0
str_hud_grz_x4:     DB "GRZ X4!", 0
str_hud_power:      DB "POWER", 0
str_hud_ship:       DB "PLAYER ", 0
str_hud_nora:       DB "NORA   ", 0
str_hud_nova:       DB "NOVA   ", 0
str_hud_god:        DB "GODMOD", 0
str_hud_bomb:       DB "  BOM  ", 0
str_stg_start_1:    DB "STAGE 01 START!", 0
str_stg_start_2:    DB "STAGE 02 START!", 0
str_stg_start_3:    DB "STAGE 03 START!", 0
str_get_ready:      DB "GET READY!!", 0
str_pw_max:         DB "MAX!", 0

str_boss0_short:    DB "SERAPH ", 0
str_boss1_short:    DB "IGNIS  ", 0
str_boss2_short:    DB "SOLARIS", 0
str_boss3_short:    DB "VESPA  ", 0
str_stage_short:    DB "STAGE 1", 0

str_title_1:        DB "===  DANMAKU  ===", 0
str_title_2:        DB "BULLET HELL BOSS RUSH!!", 0

str_menu_start:     DB "START DANMAKU BATTLE!", 0
str_menu_ship:      DB "PLAYER    :", 0
str_ship_laser:     DB "<NORA (RED)> ", 0
str_ship_wide:      DB "<NOVA (GRN)> ", 0

str_menu_diff:      DB "DIFFICULTY:", 0
str_diff_norm:      DB "< NOVICE  >  ", 0
str_diff_hard:      DB "< NORMAL  >  ", 0
str_diff_luna:      DB "<  HELL   >  ", 0

str_menu_mode:      DB "BOSS MODE :", 0
str_mode_rush:      DB "<BOSS RUSH>  ", 0
str_mode_b1:        DB "<1:SERAPH >  ", 0
str_mode_b2:        DB "<2:IGNIS  >  ", 0
str_mode_b3:        DB "<3:SOLARIS>  ", 0
str_mode_b4:        DB "<4:VESPA  >  ", 0

str_menu_inv:       DB "INVINCIBLE:", 0
str_inv_off:        DB "<  OFF    >  ", 0
str_inv_on:         DB "<ON(VIEW) >  ", 0

str_menu_snd:       DB "SOUND TEST", 0
str_title_ctrl:     DB "ARROWS:SELECT  SPC/Z:START", 0

str_title_b1:       DB "BOSS 1: CHRONO SERAPH", 0
str_title_b2:       DB "BOSS 2: IGNIS REX", 0
str_intro_b3:       DB "BOSS 3: SOLARIS CORE", 0
str_intro_b4:       DB "FINAL BOSS: VESPA", 0

str_snd_hdr:        DB "SOUND TEST MODE", 0
str_snd_bgm:        DB "BGM TRACK < 01 >", 0
str_snd_se:         DB "SOUND FX  < 01 >", 0
str_snd_exit:       DB "EXIT TO TITLE MENU", 0
str_vu_cha:         DB "LEAD GTR:", 0
str_vu_chb:         DB "BASS GTR:", 0
str_vu_chc:         DB "DRUM/SFX:", 0

tbl_bgm_names:
    DW str_bgm_1, str_bgm_2, str_bgm_3, str_bgm_4, str_bgm_5, str_bgm_6, str_bgm_7
str_bgm_1:          DB "01:OVERDRIVE OVERTURE ", 0
str_bgm_2:          DB "02:CYBER VALKYRIE     ", 0
str_bgm_3:          DB "03:CRIMSON STORM      ", 0
str_bgm_4:          DB "04:SOLARIS APOCALYPSE ", 0
str_bgm_5:          DB "05:TRIUMPH OF STEEL   ", 0
str_bgm_6:          DB "06:FALLEN WINGS       ", 0
str_bgm_7:          DB "07:FRONTLINE ASSAULT  ", 0

tbl_se_names:
    DW str_se_1, str_se_2, str_se_3, str_se_4, str_se_5, str_se_6, str_se_7, str_se_8
str_se_1:           DB "01:WIDE PLASMA SHOT   ", 0
str_se_2:           DB "02:FOCUS LASER PULSE  ", 0
str_se_3:           DB "03:GRAZE SPARK TICK   ", 0
str_se_4:           DB "04:DANMAKU RING BURST ", 0
str_se_5:           DB "05:WARNING LOCK SIREN ", 0
str_se_6:           DB "06:GUITAR POWERUP ARP ", 0
str_se_7:           DB "07:MEGA BOM EXPLOSION ", 0
str_se_8:           DB "08:PLAYER SHIP CRASH  ", 0

str_warning:        DB "WARNING!! BOSS ALERT", 0
str_vic_1:          DB "CONGRATULATIONS!!", 0
str_vic_2:          DB "ALL BOSSES DESTROYED", 0
str_vic_3:          DB "BULLET HELL MASTER!!", 0
str_vic_4:          DB "LIFE BONUS AWARDED", 0
str_gameover:       DB "GAME OVER", 0
str_continue:       DB "FIRE : CONTINUE GAME", 0
str_cont_title:     DB "BOMB : BACK TO TITLE", 0
str_press_space:    DB "PUSH SPACE OR BUTTON", 0

; =============================================================================
; Precomputed Trigonometry, Orbit & Graphics Pattern Data
; =============================================================================
data_vel_spd0:
    DB $00, $00, $66, $01, $23, $00, $65, $01, $46, $00, $60, $01, $68, $00, $57, $01
    DB $89, $00, $4B, $01, $A9, $00, $3C, $01, $C7, $00, $2A, $01, $E3, $00, $15, $01
    DB $FD, $00, $FD, $00, $15, $01, $E3, $00, $2A, $01, $C7, $00, $3C, $01, $A9, $00
    DB $4B, $01, $89, $00, $57, $01, $68, $00, $60, $01, $46, $00, $65, $01, $23, $00
    DB $66, $01, $00, $00, $65, $01, $DD, $FF, $60, $01, $BA, $FF, $57, $01, $98, $FF
    DB $4B, $01, $77, $FF, $3C, $01, $57, $FF, $2A, $01, $39, $FF, $15, $01, $1D, $FF
    DB $FD, $00, $03, $FF, $E3, $00, $EB, $FE, $C7, $00, $D6, $FE, $A9, $00, $C4, $FE
    DB $89, $00, $B5, $FE, $68, $00, $A9, $FE, $46, $00, $A0, $FE, $23, $00, $9B, $FE
    DB $00, $00, $9A, $FE, $DD, $FF, $9B, $FE, $BA, $FF, $A0, $FE, $98, $FF, $A9, $FE
    DB $77, $FF, $B5, $FE, $57, $FF, $C4, $FE, $39, $FF, $D6, $FE, $1D, $FF, $EB, $FE
    DB $03, $FF, $03, $FF, $EB, $FE, $1D, $FF, $D6, $FE, $39, $FF, $C4, $FE, $57, $FF
    DB $B5, $FE, $77, $FF, $A9, $FE, $98, $FF, $A0, $FE, $BA, $FF, $9B, $FE, $DD, $FF
    DB $9A, $FE, $00, $00, $9B, $FE, $23, $00, $A0, $FE, $46, $00, $A9, $FE, $68, $00
    DB $B5, $FE, $89, $00, $C4, $FE, $A9, $00, $D6, $FE, $C7, $00, $EB, $FE, $E3, $00
    DB $03, $FF, $FD, $00, $1D, $FF, $15, $01, $39, $FF, $2A, $01, $57, $FF, $3C, $01
    DB $77, $FF, $4B, $01, $98, $FF, $57, $01, $BA, $FF, $60, $01, $DD, $FF, $65, $01
data_vel_spd1:
    DB $00, $00, $73, $02, $3D, $00, $70, $02, $7A, $00, $67, $02, $B6, $00, $58, $02
    DB $F0, $00, $43, $02, $28, $01, $29, $02, $5C, $01, $09, $02, $8E, $01, $E5, $01
    DB $BB, $01, $BB, $01, $E5, $01, $8E, $01, $09, $02, $5C, $01, $29, $02, $28, $01
    DB $43, $02, $F0, $00, $58, $02, $B6, $00, $67, $02, $7A, $00, $70, $02, $3D, $00
    DB $73, $02, $00, $00, $70, $02, $C3, $FF, $67, $02, $86, $FF, $58, $02, $4A, $FF
    DB $43, $02, $10, $FF, $29, $02, $D8, $FE, $09, $02, $A4, $FE, $E5, $01, $72, $FE
    DB $BB, $01, $45, $FE, $8E, $01, $1B, $FE, $5C, $01, $F7, $FD, $28, $01, $D7, $FD
    DB $F0, $00, $BD, $FD, $B6, $00, $A8, $FD, $7A, $00, $99, $FD, $3D, $00, $90, $FD
    DB $00, $00, $8D, $FD, $C3, $FF, $90, $FD, $86, $FF, $99, $FD, $4A, $FF, $A8, $FD
    DB $10, $FF, $BD, $FD, $D8, $FE, $D7, $FD, $A4, $FE, $F7, $FD, $72, $FE, $1B, $FE
    DB $45, $FE, $45, $FE, $1B, $FE, $72, $FE, $F7, $FD, $A4, $FE, $D7, $FD, $D8, $FE
    DB $BD, $FD, $10, $FF, $A8, $FD, $4A, $FF, $99, $FD, $86, $FF, $90, $FD, $C3, $FF
    DB $8D, $FD, $00, $00, $90, $FD, $3D, $00, $99, $FD, $7A, $00, $A8, $FD, $B6, $00
    DB $BD, $FD, $F0, $00, $D7, $FD, $28, $01, $F7, $FD, $5C, $01, $1B, $FE, $8E, $01
    DB $45, $FE, $BB, $01, $72, $FE, $E5, $01, $A4, $FE, $09, $02, $D8, $FE, $29, $02
    DB $10, $FF, $43, $02, $4A, $FF, $58, $02, $86, $FF, $67, $02, $C3, $FF, $70, $02
data_vel_spd2:
    DB $00, $00, $B3, $03, $5D, $00, $AF, $03, $B9, $00, $A1, $03, $13, $01, $8A, $03
    DB $6A, $01, $6B, $03, $BF, $01, $43, $03, $0E, $02, $14, $03, $59, $02, $DC, $02
    DB $9E, $02, $9E, $02, $DC, $02, $59, $02, $14, $03, $0E, $02, $43, $03, $BF, $01
    DB $6B, $03, $6A, $01, $8A, $03, $13, $01, $A1, $03, $B9, $00, $AF, $03, $5D, $00
    DB $B3, $03, $00, $00, $AF, $03, $A3, $FF, $A1, $03, $47, $FF, $8A, $03, $ED, $FE
    DB $6B, $03, $96, $FE, $43, $03, $41, $FE, $14, $03, $F2, $FD, $DC, $02, $A7, $FD
    DB $9E, $02, $62, $FD, $59, $02, $24, $FD, $0E, $02, $EC, $FC, $BF, $01, $BD, $FC
    DB $6A, $01, $95, $FC, $13, $01, $76, $FC, $B9, $00, $5F, $FC, $5D, $00, $51, $FC
    DB $00, $00, $4D, $FC, $A3, $FF, $51, $FC, $47, $FF, $5F, $FC, $ED, $FE, $76, $FC
    DB $96, $FE, $95, $FC, $41, $FE, $BD, $FC, $F2, $FD, $EC, $FC, $A7, $FD, $24, $FD
    DB $62, $FD, $62, $FD, $24, $FD, $A7, $FD, $EC, $FC, $F2, $FD, $BD, $FC, $41, $FE
    DB $95, $FC, $96, $FE, $76, $FC, $ED, $FE, $5F, $FC, $47, $FF, $51, $FC, $A3, $FF
    DB $4D, $FC, $00, $00, $51, $FC, $5D, $00, $5F, $FC, $B9, $00, $76, $FC, $13, $01
    DB $95, $FC, $6A, $01, $BD, $FC, $BF, $01, $EC, $FC, $0E, $02, $24, $FD, $59, $02
    DB $62, $FD, $9E, $02, $A7, $FD, $DC, $02, $F2, $FD, $14, $03, $41, $FE, $43, $03
    DB $96, $FE, $6B, $03, $ED, $FE, $8A, $03, $47, $FF, $A1, $03, $A3, $FF, $AF, $03
data_orbit_dx:
    DB $00, $03, $05, $08, $0B, $0D, $10, $12, $14, $16, $17, $19, $1A, $1B, $1B, $1C
    DB $1C, $1C, $1B, $1B, $1A, $19, $17, $16, $14, $12, $10, $0D, $0B, $08, $05, $03
    DB $00, $FD, $FB, $F8, $F5, $F3, $F0, $EE, $EC, $EA, $E9, $E7, $E6, $E5, $E5, $E4
    DB $E4, $E4, $E5, $E5, $E6, $E7, $E9, $EA, $EC, $EE, $F0, $F3, $F5, $F8, $FB, $FD
data_orbit_dy:
    DB $14, $14, $14, $13, $12, $12, $11, $0F, $0E, $0D, $0B, $09, $08, $06, $04, $02
    DB $00, $FE, $FC, $FA, $F8, $F7, $F5, $F3, $F2, $F1, $EF, $EE, $EE, $ED, $EC, $EC
    DB $EC, $EC, $EC, $ED, $EE, $EE, $EF, $F1, $F2, $F3, $F5, $F7, $F8, $FA, $FC, $FE
    DB $00, $02, $04, $06, $08, $09, $0B, $0D, $0E, $0F, $11, $12, $12, $13, $14, $14
data_boss_sine_x:
    DB $08, $09, $09, $0A, $0A, $0B, $0B, $0C, $0C, $0D, $0D, $0D, $0E, $0E, $0E, $0E
    DB $0E, $0E, $0E, $0E, $0E, $0D, $0D, $0D, $0C, $0C, $0B, $0B, $0A, $0A, $09, $09
    DB $08, $07, $07, $06, $06, $05, $05, $04, $04, $03, $03, $03, $02, $02, $02, $02
    DB $02, $02, $02, $02, $02, $03, $03, $03, $04, $04, $05, $05, $06, $06, $07, $07
data_boss_sine_y:
    DB $02, $02, $02, $03, $03, $03, $03, $03, $03, $03, $03, $03, $03, $03, $02, $02
    DB $02, $02, $02, $01, $01, $01, $01, $01, $01, $01, $01, $01, $01, $01, $02, $02
    DB $02, $02, $02, $03, $03, $03, $03, $03, $03, $03, $03, $03, $03, $03, $02, $02
    DB $02, $02, $02, $01, $01, $01, $01, $01, $01, $01, $01, $01, $01, $01, $02, $02
data_atan2_quad:
    DB $00, $10, $10, $10, $10, $10, $10, $10, $00, $08, $0B, $0D, $0E, $0E, $0E, $0F
    DB $00, $05, $08, $0A, $0B, $0C, $0D, $0D, $00, $03, $06, $08, $09, $0A, $0B, $0C
    DB $00, $02, $05, $07, $08, $09, $0A, $0B, $00, $02, $04, $06, $07, $08, $09, $0A
    DB $00, $02, $03, $05, $06, $07, $08, $09, $00, $01, $03, $04, $05, $06, $07, $08

data_special_pat:
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $10, $00, $00, $00, $00
    DB $00, $00, $08, $00, $00, $20, $00, $00, $00, $10, $38, $10, $00, $00, $00, $00
    DB $D6, $D6, $F6, $D6, $D6, $DE, $D6, $D6, $FF, $FE, $FE, $FE, $FE, $FE, $FF, $00
    DB $FF, $F0, $F0, $F0, $F0, $F0, $FF, $00, $FF, $81, $81, $81, $81, $81, $FF, $00
    DB $18, $18, $3C, $7E, $FF, $DB, $99, $00, $18, $5A, $3C, $FF, $FF, $3C, $5A, $18
    DB $18, $3C, $7E, $FF, $7E, $3C, $18, $00, $18, $24, $42, $81, $42, $24, $18, $00
    DB $18, $18, $00, $18, $18, $00, $18, $00, $FF, $E7, $FF, $BD, $FF, $E7, $FF, $BD
    DB $1F, $3F, $7F, $3F, $1F, $3F, $7F, $3F, $F8, $FC, $FE, $FC, $F8, $FC, $FE, $FC
    DB $3C, $42, $99, $A5, $A5, $99, $42, $3C, $7E, $81, $BD, $C3, $C3, $BD, $81, $7E
    DB $00, $00, $FF, $55, $FF, $00, $00, $00, $30, $38, $3C, $FE, $FE, $3C, $38, $30
    DB $00, $99, $BD, $FF, $FF, $7E, $7E, $00, $00, $99, $A5, $C3, $81, $7E, $42, $00
    DB $FF, $AA, $FF, $55, $FF, $AA, $FF, $00, $FF, $AA, $FF, $55, $FF, $AA, $FF, $00
    DB $FF, $AA, $FF, $55, $FF, $AA, $FF, $00, $FF, $AA, $FF, $55, $FF, $AA, $FF, $00
    DB $FF, $AA, $FF, $55, $FF, $AA, $FF, $00, $FF, $AA, $FF, $55, $FF, $AA, $FF, $00
    DB $FF, $AA, $FF, $55, $FF, $AA, $FF, $00, $FF, $AA, $FF, $55, $FF, $AA, $FF, $00
    DB $FF, $AA, $FF, $55, $FF, $AA, $FF, $00, $FF, $AA, $FF, $55, $FF, $AA, $FF, $00
data_special_col:
    DB $F1, $F1, $F1, $F1, $F1, $F1, $F1, $F1, $41, $41, $41, $41, $41, $41, $41, $41
    DB $51, $51, $71, $51, $51, $41, $51, $51, $71, $71, $F1, $71, $51, $51, $51, $51
    DB $54, $74, $F4, $74, $54, $74, $54, $41, $F1, $B8, $F9, $B9, $98, $86, $61, $11
    DB $71, $B1, $91, $91, $81, $61, $41, $11, $51, $41, $41, $41, $41, $41, $51, $11
    DB $F1, $F1, $71, $71, $51, $41, $81, $11, $B1, $B1, $F1, $F9, $B9, $91, $81, $11
    DB $91, $F1, $91, $F1, $81, $81, $61, $11, $41, $51, $51, $41, $41, $41, $41, $11
    DB $81, $91, $11, $B1, $81, $11, $91, $11, $F7, $FB, $F7, $FB, $F7, $FB, $F7, $FB
    DB $74, $F7, $F5, $74, $74, $F7, $F5, $74, $74, $F7, $F5, $74, $74, $F7, $F5, $74
    DB $F1, $71, $B1, $F1, $F1, $B1, $71, $51, $B1, $F1, $71, $D1, $D1, $71, $F1, $B1
    DB $11, $11, $74, $F4, $54, $11, $11, $11, $B1, $F1, $B1, $F9, $F9, $B1, $91, $81
    DB $11, $F1, $B1, $F1, $B1, $A1, $91, $11, $11, $41, $51, $41, $41, $51, $41, $11
    DB $74, $F5, $74, $54, $74, $F5, $41, $11, $74, $F5, $74, $54, $74, $F5, $41, $11
    DB $74, $F5, $74, $54, $74, $F5, $41, $11, $74, $F5, $74, $54, $74, $F5, $41, $11
    DB $74, $F5, $74, $54, $74, $F5, $41, $11, $74, $F5, $74, $54, $74, $F5, $41, $11
    DB $74, $F5, $74, $54, $74, $F5, $41, $11, $74, $F5, $74, $54, $74, $F5, $41, $11
    DB $74, $F5, $74, $54, $74, $F5, $41, $11, $74, $F5, $74, $54, $74, $F5, $41, $11
data_font_pat:
    DB $00, $00, $00, $00, $00, $00, $00, $00, $18, $3C, $3C, $18, $18, $00, $18, $00
    DB $66, $66, $24, $00, $00, $00, $00, $00, $6C, $FE, $6C, $6C, $FE, $6C, $00, $00
    DB $18, $7E, $D8, $7C, $16, $FC, $18, $00, $62, $64, $08, $10, $26, $46, $00, $00
    DB $38, $6C, $38, $76, $DC, $CC, $76, $00, $18, $18, $30, $00, $00, $00, $00, $00
    DB $0C, $18, $30, $30, $30, $18, $0C, $00, $30, $18, $0C, $0C, $0C, $18, $30, $00
    DB $00, $66, $3C, $FF, $3C, $66, $00, $00, $00, $18, $18, $7E, $18, $18, $00, $00
    DB $00, $00, $00, $00, $00, $18, $18, $30, $00, $00, $00, $7E, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $18, $18, $00, $06, $0C, $18, $30, $60, $C0, $00, $00
    DB $7C, $C6, $CE, $D6, $E6, $C6, $7C, $00, $18, $38, $18, $18, $18, $18, $7E, $00
    DB $7C, $C6, $0E, $3C, $70, $C0, $FE, $00, $7C, $C6, $06, $3C, $06, $C6, $7C, $00
    DB $1C, $3C, $6C, $CC, $FE, $0C, $1E, $00, $FE, $C0, $FC, $06, $06, $C6, $7C, $00
    DB $3C, $60, $C0, $FC, $C6, $C6, $7C, $00, $FE, $C6, $0C, $18, $30, $30, $30, $00
    DB $7C, $C6, $C6, $7C, $C6, $C6, $7C, $00, $7C, $C6, $C6, $7E, $06, $0C, $78, $00
    DB $00, $18, $18, $00, $18, $18, $00, $00, $00, $18, $18, $00, $18, $18, $30, $00
    DB $0C, $18, $30, $60, $30, $18, $0C, $00, $00, $00, $7E, $00, $7E, $00, $00, $00
    DB $30, $18, $0C, $06, $0C, $18, $30, $00, $7C, $C6, $0C, $18, $18, $00, $18, $00
    DB $7C, $C6, $DE, $DE, $DC, $C0, $7C, $00, $38, $6C, $C6, $C6, $FE, $C6, $C6, $00
    DB $FC, $C6, $C6, $FC, $C6, $C6, $FC, $00, $7C, $C6, $C0, $C0, $C0, $C6, $7C, $00
    DB $F8, $CC, $C6, $C6, $C6, $CC, $F8, $00, $FE, $C0, $C0, $F8, $C0, $C0, $FE, $00
    DB $FE, $C0, $C0, $F8, $C0, $C0, $C0, $00, $7C, $C6, $C0, $CE, $C6, $C6, $7E, $00
    DB $C6, $C6, $C6, $FE, $C6, $C6, $C6, $00, $7E, $18, $18, $18, $18, $18, $7E, $00
    DB $1E, $06, $06, $06, $C6, $C6, $7C, $00, $C6, $CC, $D8, $F0, $D8, $CC, $C6, $00
    DB $C0, $C0, $C0, $C0, $C0, $C0, $FE, $00, $C6, $EE, $FE, $D6, $C6, $C6, $C6, $00
    DB $C6, $E6, $F6, $DE, $CE, $C6, $C6, $00, $7C, $C6, $C6, $C6, $C6, $C6, $7C, $00
    DB $FC, $C6, $C6, $FC, $C0, $C0, $C0, $00, $7C, $C6, $C6, $C6, $D6, $DE, $7C, $06
    DB $FC, $C6, $C6, $FC, $D8, $CC, $C6, $00, $7C, $C6, $C0, $7C, $06, $C6, $7C, $00
    DB $FE, $18, $18, $18, $18, $18, $18, $00, $C6, $C6, $C6, $C6, $C6, $C6, $7C, $00
    DB $C6, $C6, $C6, $C6, $6C, $38, $10, $00, $C6, $C6, $C6, $D6, $FE, $EE, $C6, $00
    DB $C6, $C6, $6C, $38, $6C, $C6, $C6, $00, $C6, $C6, $6C, $38, $18, $18, $18, $00
    DB $FE, $06, $0C, $18, $30, $60, $FE, $00, $3C, $30, $30, $30, $30, $30, $3C, $00
    DB $C0, $60, $30, $18, $0C, $06, $00, $00, $3C, $0C, $0C, $0C, $0C, $0C, $3C, $00
    DB $10, $38, $6C, $C6, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $FE, $00
data_font_col:
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $B1, $B1, $B1, $F1, $A1, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
    DB $F1, $F1, $71, $71, $71, $F1, $71, $11, $F1, $F1, $71, $71, $71, $F1, $71, $11
data_boss0_pat:
    DB $00, $00, $00, $00, $80, $E0, $F8, $FE, $00, $00, $00, $00, $00, $03, $0F, $3F
    DB $00, $00, $01, $1F, $FF, $FF, $F3, $E1, $0F, $3F, $E7, $C7, $9F, $3F, $7F, $FF
    DB $F0, $FC, $E7, $E3, $F9, $FC, $FE, $FF, $00, $00, $80, $F8, $FF, $FF, $CF, $87
    DB $00, $00, $00, $00, $00, $C0, $F0, $FC, $00, $00, $00, $00, $01, $07, $1F, $7F
    DB $FF, $7F, $7F, $3F, $3F, $1F, $1F, $0F, $9F, $DF, $EF, $EE, $F6, $F4, $F8, $F7
    DB $CC, $9E, $3F, $73, $E1, $E1, $E1, $CC, $FF, $7F, $3F, $9F, $DF, $CF, $CF, $EF
    DB $FF, $FE, $FC, $F9, $FB, $F3, $F3, $F7, $33, $79, $FC, $CE, $87, $87, $87, $33
    DB $F9, $FB, $F7, $77, $6F, $2F, $1F, $EF, $FF, $FE, $FE, $FC, $FC, $F8, $F8, $F0
    DB $0F, $07, $07, $03, $03, $01, $01, $00, $E7, $E7, $C3, $C1, $9C, $9C, $9C, $9C
    DB $E1, $FF, $FF, $FF, $7E, $3C, $18, $00, $E7, $E7, $C3, $83, $3F, $33, $33, $33
    DB $E7, $E7, $C3, $C1, $FC, $CC, $CC, $CC, $87, $FF, $FF, $FF, $7E, $3C, $18, $00
    DB $E7, $E7, $C3, $83, $39, $39, $39, $39, $F0, $E0, $E0, $C0, $C0, $80, $80, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $1C, $08, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $73, $62, $60, $40, $00, $00, $00, $00
    DB $CE, $46, $06, $02, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $38, $10, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
data_boss0_col:
    DB $F1, $71, $71, $51, $F1, $71, $51, $41, $F1, $71, $71, $51, $F1, $71, $51, $41
    DB $F1, $71, $71, $51, $F1, $71, $51, $41, $F1, $71, $71, $51, $F1, $71, $51, $41
    DB $F1, $71, $71, $51, $F1, $71, $51, $41, $F1, $71, $71, $51, $F1, $71, $51, $41
    DB $F1, $71, $71, $51, $F1, $71, $51, $41, $F1, $71, $71, $51, $F1, $71, $51, $41
    DB $F1, $71, $F1, $71, $51, $71, $F1, $51, $F1, $71, $F1, $71, $51, $71, $F1, $51
    DB $F1, $71, $F1, $71, $51, $71, $F1, $51, $F1, $71, $F1, $71, $51, $71, $F1, $51
    DB $F1, $71, $F1, $71, $51, $71, $F1, $51, $F1, $71, $F1, $71, $51, $71, $F1, $51
    DB $F1, $71, $F1, $71, $51, $71, $F1, $51, $F1, $71, $F1, $71, $51, $71, $F1, $51
    DB $71, $F1, $B1, $F1, $71, $51, $71, $41, $71, $F1, $B1, $F1, $71, $51, $71, $41
    DB $71, $F1, $B1, $F1, $71, $51, $71, $41, $71, $F1, $B1, $F1, $71, $51, $71, $41
    DB $71, $F1, $B1, $F1, $71, $51, $71, $41, $71, $F1, $B1, $F1, $71, $51, $71, $41
    DB $71, $F1, $B1, $F1, $71, $51, $71, $41, $71, $F1, $B1, $F1, $71, $51, $71, $41
    DB $B1, $F1, $91, $71, $51, $71, $51, $41, $B1, $F1, $91, $71, $51, $71, $51, $41
    DB $B1, $F1, $91, $71, $51, $71, $51, $41, $B1, $F1, $91, $71, $51, $71, $51, $41
    DB $B1, $F1, $91, $71, $51, $71, $51, $41, $B1, $F1, $91, $71, $51, $71, $51, $41
    DB $B1, $F1, $91, $71, $51, $71, $51, $41, $B1, $F1, $91, $71, $51, $71, $51, $41
data_boss1_pat:
    DB $00, $00, $0C, $1E, $3F, $7F, $F3, $E1, $00, $00, $00, $00, $00, $80, $C1, $E3
    DB $18, $3C, $3E, $3E, $7E, $FE, $FE, $FE, $0F, $1F, $3F, $7F, $FF, $FF, $7F, $7F
    DB $F0, $F8, $FC, $FE, $FF, $FF, $FE, $FE, $18, $3C, $7C, $7C, $7E, $7F, $7F, $7F
    DB $00, $00, $00, $00, $00, $01, $83, $C7, $00, $00, $30, $78, $FC, $FE, $CF, $87
    DB $E0, $F0, $F8, $FC, $F7, $E7, $C7, $87, $FC, $7C, $7C, $F9, $FB, $FB, $F9, $FC
    DB $FE, $3C, $CC, $E1, $F3, $F3, $E3, $C7, $3F, $3F, $FF, $FF, $E7, $C3, $C3, $E7
    DB $FC, $FC, $FF, $FF, $E7, $C3, $C3, $E7, $7F, $3C, $33, $87, $CF, $CF, $C7, $E3
    DB $3F, $3E, $3E, $9F, $DF, $DF, $9F, $3F, $07, $0F, $1F, $3F, $EF, $E7, $E3, $E1
    DB $07, $03, $03, $01, $01, $01, $01, $01, $FC, $F9, $F1, $F1, $E1, $C1, $81, $01
    DB $EF, $FF, $F3, $F1, $E0, $E0, $C0, $80, $EF, $FF, $FF, $FF, $E7, $E7, $63, $62
    DB $F7, $FF, $FF, $FF, $E7, $E7, $C6, $46, $F7, $FF, $CF, $8F, $07, $07, $03, $01
    DB $3F, $9F, $8F, $8F, $87, $83, $81, $80, $E0, $C0, $C0, $80, $80, $80, $80, $80
    DB $00, $00, $00, $00, $00, $00, $00, $00, $01, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $60, $40, $00, $00, $00, $00, $00, $00
    DB $06, $02, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $80, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
data_boss1_col:
    DB $B1, $F1, $91, $81, $91, $B1, $81, $61, $B1, $F1, $91, $81, $91, $B1, $81, $61
    DB $B1, $F1, $91, $81, $91, $B1, $81, $61, $B1, $F1, $91, $81, $91, $B1, $81, $61
    DB $B1, $F1, $91, $81, $91, $B1, $81, $61, $B1, $F1, $91, $81, $91, $B1, $81, $61
    DB $B1, $F1, $91, $81, $91, $B1, $81, $61, $B1, $F1, $91, $81, $91, $B1, $81, $61
    DB $F1, $B1, $F1, $91, $81, $91, $B1, $81, $F1, $B1, $F1, $91, $81, $91, $B1, $81
    DB $F1, $B1, $F1, $91, $81, $91, $B1, $81, $F1, $B1, $F1, $91, $81, $91, $B1, $81
    DB $F1, $B1, $F1, $91, $81, $91, $B1, $81, $F1, $B1, $F1, $91, $81, $91, $B1, $81
    DB $F1, $B1, $F1, $91, $81, $91, $B1, $81, $F1, $B1, $F1, $91, $81, $91, $B1, $81
    DB $B1, $F1, $91, $81, $61, $91, $81, $61, $B1, $F1, $91, $81, $61, $91, $81, $61
    DB $B1, $F1, $91, $81, $61, $91, $81, $61, $B1, $F1, $91, $81, $61, $91, $81, $61
    DB $B1, $F1, $91, $81, $61, $91, $81, $61, $B1, $F1, $91, $81, $61, $91, $81, $61
    DB $B1, $F1, $91, $81, $61, $91, $81, $61, $B1, $F1, $91, $81, $61, $91, $81, $61
    DB $F1, $B1, $91, $81, $91, $81, $61, $61, $F1, $B1, $91, $81, $91, $81, $61, $61
    DB $F1, $B1, $91, $81, $91, $81, $61, $61, $F1, $B1, $91, $81, $91, $81, $61, $61
    DB $F1, $B1, $91, $81, $91, $81, $61, $61, $F1, $B1, $91, $81, $91, $81, $61, $61
    DB $F1, $B1, $91, $81, $91, $81, $61, $61, $F1, $B1, $91, $81, $91, $81, $61, $61
data_boss2_pat:
    DB $40, $60, $70, $38, $3C, $3E, $1F, $1F, $00, $00, $00, $00, $00, $18, $3C, $BE
    DB $18, $1C, $3E, $3F, $7F, $7F, $7E, $7C, $0F, $1F, $1F, $3F, $7F, $FF, $FF, $7F
    DB $F0, $F8, $F8, $FC, $FE, $FF, $FF, $FE, $18, $38, $7C, $FC, $FE, $FE, $7E, $3E
    DB $00, $00, $00, $00, $00, $18, $3C, $7D, $02, $06, $0E, $1C, $3C, $7C, $F8, $F8
    DB $1F, $0F, $8F, $CF, $EF, $FF, $7F, $7F, $FF, $FF, $FF, $E7, $E7, $E7, $E7, $FF
    DB $7C, $FC, $FD, $F9, $FB, $FF, $FE, $FE, $7F, $FF, $FF, $C7, $83, $13, $39, $7D
    DB $FE, $FF, $FF, $E3, $C1, $C8, $9C, $BE, $3E, $3F, $BF, $9F, $DF, $FF, $7F, $7F
    DB $FF, $FF, $FF, $E7, $E7, $E7, $E7, $FF, $F8, $F0, $F1, $F3, $F7, $FF, $FE, $FE
    DB $3F, $3F, $1F, $0F, $07, $00, $00, $00, $FF, $EF, $CF, $8F, $0F, $0F, $1F, $1E
    DB $FE, $FE, $FE, $7F, $3F, $3F, $1F, $1F, $7D, $39, $13, $07, $8F, $FF, $FF, $7F
    DB $BE, $9C, $C8, $E0, $F1, $FF, $FF, $FE, $7F, $7F, $7F, $FE, $FC, $FC, $F8, $F8
    DB $FF, $F7, $F3, $F1, $F0, $F0, $F8, $78, $FC, $FC, $F8, $F0, $E0, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $1C, $18, $10, $00, $00, $00, $00, $00
    DB $1E, $1E, $1C, $18, $10, $00, $00, $00, $3F, $3E, $1E, $1C, $0C, $08, $00, $00
    DB $FC, $7C, $78, $38, $30, $10, $00, $00, $78, $78, $38, $18, $08, $00, $00, $00
    DB $38, $18, $08, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
data_boss2_col:
    DB $F1, $71, $F1, $D1, $71, $D1, $B1, $51, $F1, $71, $F1, $D1, $71, $D1, $B1, $51
    DB $F1, $71, $F1, $D1, $71, $D1, $B1, $51, $F1, $71, $F1, $D1, $71, $D1, $B1, $51
    DB $F1, $71, $F1, $D1, $71, $D1, $B1, $51, $F1, $71, $F1, $D1, $71, $D1, $B1, $51
    DB $F1, $71, $F1, $D1, $71, $D1, $B1, $51, $F1, $71, $F1, $D1, $71, $D1, $B1, $51
    DB $F1, $B1, $F1, $71, $D1, $71, $F1, $D1, $F1, $B1, $F1, $71, $D1, $71, $F1, $D1
    DB $F1, $B1, $F1, $71, $D1, $71, $F1, $D1, $F1, $B1, $F1, $71, $D1, $71, $F1, $D1
    DB $F1, $B1, $F1, $71, $D1, $71, $F1, $D1, $F1, $B1, $F1, $71, $D1, $71, $F1, $D1
    DB $F1, $B1, $F1, $71, $D1, $71, $F1, $D1, $F1, $B1, $F1, $71, $D1, $71, $F1, $D1
    DB $B1, $F1, $71, $D1, $71, $D1, $B1, $51, $B1, $F1, $71, $D1, $71, $D1, $B1, $51
    DB $B1, $F1, $71, $D1, $71, $D1, $B1, $51, $B1, $F1, $71, $D1, $71, $D1, $B1, $51
    DB $B1, $F1, $71, $D1, $71, $D1, $B1, $51, $B1, $F1, $71, $D1, $71, $D1, $B1, $51
    DB $B1, $F1, $71, $D1, $71, $D1, $B1, $51, $B1, $F1, $71, $D1, $71, $D1, $B1, $51
    DB $F1, $B1, $91, $D1, $71, $51, $71, $41, $F1, $B1, $91, $D1, $71, $51, $71, $41
    DB $F1, $B1, $91, $D1, $71, $51, $71, $41, $F1, $B1, $91, $D1, $71, $51, $71, $41
    DB $F1, $B1, $91, $D1, $71, $51, $71, $41, $F1, $B1, $91, $D1, $71, $51, $71, $41
    DB $F1, $B1, $91, $D1, $71, $51, $71, $41, $F1, $B1, $91, $D1, $71, $51, $71, $41
data_boss3_pat:
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $0E, $1F, $00, $00, $00, $10, $18, $0C, $1E, $1F
    DB $00, $00, $00, $08, $18, $30, $78, $F8, $00, $00, $00, $00, $00, $00, $70, $F8
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $1F, $0F, $07, $03, $1F, $3F, $3F, $1E, $9B, $EF, $FF, $FF, $FF, $CF, $0F, $0F
    DB $D9, $F7, $FF, $FF, $FF, $F3, $F0, $F0, $F8, $F0, $E0, $C0, $F8, $FC, $FC, $78
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $01, $03, $07, $0C, $00, $00, $00, $0F, $FF, $CF, $0F, $1F, $1F, $0F, $0F
    DB $F0, $FF, $F3, $F0, $F8, $F8, $F0, $F0, $00, $80, $C0, $E0, $30, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $07, $07, $03, $03, $01, $01, $00, $00
    DB $E0, $E0, $C0, $C0, $80, $80, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
data_boss3_col:
    DB $F1, $B1, $B1, $91, $F1, $B1, $91, $81, $F1, $B1, $B1, $91, $F1, $B1, $91, $81
    DB $F1, $B1, $B1, $91, $F1, $B1, $91, $81, $F1, $B1, $B1, $91, $F1, $B1, $91, $81
    DB $F1, $B1, $B1, $91, $F1, $B1, $91, $81, $F1, $B1, $B1, $91, $F1, $B1, $91, $81
    DB $F1, $B1, $B1, $91, $F1, $B1, $91, $81, $F1, $B1, $B1, $91, $F1, $B1, $91, $81
    DB $F1, $91, $B1, $F1, $91, $B1, $F1, $81, $F1, $91, $B1, $F1, $91, $B1, $F1, $81
    DB $F1, $91, $B1, $F1, $91, $B1, $F1, $81, $F1, $91, $B1, $F1, $91, $B1, $F1, $81
    DB $F1, $91, $B1, $F1, $91, $B1, $F1, $81, $F1, $91, $B1, $F1, $91, $B1, $F1, $81
    DB $F1, $91, $B1, $F1, $91, $B1, $F1, $81, $F1, $91, $B1, $F1, $91, $B1, $F1, $81
    DB $91, $F1, $B1, $91, $B1, $91, $81, $61, $91, $F1, $B1, $91, $B1, $91, $81, $61
    DB $91, $F1, $B1, $91, $B1, $91, $81, $61, $91, $F1, $B1, $91, $B1, $91, $81, $61
    DB $91, $F1, $B1, $91, $B1, $91, $81, $61, $91, $F1, $B1, $91, $B1, $91, $81, $61
    DB $91, $F1, $B1, $91, $B1, $91, $81, $61, $91, $F1, $B1, $91, $B1, $91, $81, $61
    DB $F1, $B1, $91, $81, $81, $61, $61, $11, $F1, $B1, $91, $81, $81, $61, $61, $11
    DB $F1, $B1, $91, $81, $81, $61, $61, $11, $F1, $B1, $91, $81, $81, $61, $61, $11
    DB $F1, $B1, $91, $81, $81, $61, $61, $11, $F1, $B1, $91, $81, $81, $61, $61, $11
    DB $F1, $B1, $91, $81, $81, $61, $61, $11, $F1, $B1, $91, $81, $81, $61, $61, $11
data_bullet_pat:
    DB $00, $00, $00, $00, $00, $00, $00, $00, $60, $90, $90, $60, $00, $00, $00, $00
    DB $06, $09, $09, $06, $00, $00, $00, $00, $66, $99, $99, $66, $00, $00, $00, $00
    DB $00, $00, $00, $00, $60, $90, $90, $60, $60, $90, $90, $60, $60, $90, $90, $60
    DB $06, $09, $09, $06, $60, $90, $90, $60, $66, $99, $99, $66, $60, $90, $90, $60
    DB $00, $00, $00, $00, $06, $09, $09, $06, $60, $90, $90, $60, $06, $09, $09, $06
    DB $06, $09, $09, $06, $06, $09, $09, $06, $66, $99, $99, $66, $06, $09, $09, $06
    DB $00, $00, $00, $00, $66, $99, $99, $66, $60, $90, $90, $60, $66, $99, $99, $66
    DB $06, $09, $09, $06, $66, $99, $99, $66, $66, $99, $99, $66, $66, $99, $99, $66
    DB $00, $00, $00, $00, $00, $00, $00, $00, $60, $F0, $F0, $60, $00, $00, $00, $00
    DB $06, $0F, $0F, $06, $00, $00, $00, $00, $66, $FF, $FF, $66, $00, $00, $00, $00
    DB $00, $00, $00, $00, $60, $F0, $F0, $60, $60, $F0, $F0, $60, $60, $F0, $F0, $60
    DB $06, $0F, $0F, $06, $60, $F0, $F0, $60, $66, $FF, $FF, $66, $60, $F0, $F0, $60
    DB $00, $00, $00, $00, $06, $0F, $0F, $06, $60, $F0, $F0, $60, $06, $0F, $0F, $06
    DB $06, $0F, $0F, $06, $06, $0F, $0F, $06, $66, $FF, $FF, $66, $06, $0F, $0F, $06
    DB $00, $00, $00, $00, $66, $FF, $FF, $66, $60, $F0, $F0, $60, $66, $FF, $FF, $66
    DB $06, $0F, $0F, $06, $66, $FF, $FF, $66, $66, $FF, $FF, $66, $66, $FF, $FF, $66
    DB $00, $00, $00, $00, $00, $00, $00, $00, $F0, $F0, $F0, $F0, $00, $00, $00, $00
    DB $0F, $0F, $0F, $0F, $00, $00, $00, $00, $FF, $FF, $FF, $FF, $00, $00, $00, $00
    DB $00, $00, $00, $00, $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0, $F0
    DB $0F, $0F, $0F, $0F, $F0, $F0, $F0, $F0, $FF, $FF, $FF, $FF, $F0, $F0, $F0, $F0
    DB $00, $00, $00, $00, $0F, $0F, $0F, $0F, $F0, $F0, $F0, $F0, $0F, $0F, $0F, $0F
    DB $0F, $0F, $0F, $0F, $0F, $0F, $0F, $0F, $FF, $FF, $FF, $FF, $0F, $0F, $0F, $0F
    DB $00, $00, $00, $00, $FF, $FF, $FF, $FF, $F0, $F0, $F0, $F0, $FF, $FF, $FF, $FF
    DB $0F, $0F, $0F, $0F, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF, $FF
    DB $00, $00, $00, $00, $00, $00, $00, $00, $90, $60, $60, $90, $00, $00, $00, $00
    DB $09, $06, $06, $09, $00, $00, $00, $00, $99, $66, $66, $99, $00, $00, $00, $00
    DB $00, $00, $00, $00, $90, $60, $60, $90, $90, $60, $60, $90, $90, $60, $60, $90
    DB $09, $06, $06, $09, $90, $60, $60, $90, $99, $66, $66, $99, $90, $60, $60, $90
    DB $00, $00, $00, $00, $09, $06, $06, $09, $90, $60, $60, $90, $09, $06, $06, $09
    DB $09, $06, $06, $09, $09, $06, $06, $09, $99, $66, $66, $99, $09, $06, $06, $09
    DB $00, $00, $00, $00, $99, $66, $66, $99, $90, $60, $60, $90, $99, $66, $66, $99
    DB $09, $06, $06, $09, $99, $66, $66, $99, $99, $66, $66, $99, $99, $66, $66, $99
data_bullet_col:
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51, $71, $F1, $71, $51
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61, $D1, $F1, $D1, $61
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81, $81, $F1, $F1, $81
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
    DB $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31, $B1, $F1, $B1, $31
data_sprite_patterns:
    DB $01, $03, $03, $07, $0F, $1C, $3C, $7C, $FC, $FE, $FF, $FB, $F3, $E1, $C0, $80
    DB $80, $C0, $C0, $E0, $F0, $38, $3C, $3E, $3F, $7F, $FF, $DF, $CF, $87, $03, $01
    DB $00, $00, $00, $00, $00, $00, $01, $03, $03, $01, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $80, $C0, $C0, $80, $00, $00, $00, $00, $00, $00
    DB $20, $70, $50, $50, $20, $20, $00, $20, $70, $50, $20, $20, $00, $00, $00, $00
    DB $04, $0E, $0A, $0A, $04, $04, $00, $04, $0E, $0A, $04, $04, $00, $00, $00, $00
    DB $00, $01, $03, $06, $0C, $0C, $06, $03, $01, $00, $00, $00, $00, $00, $00, $00
    DB $00, $80, $C0, $60, $30, $30, $60, $C0, $80, $00, $00, $00, $00, $00, $00, $00
    DB $03, $0F, $1F, $3C, $71, $73, $F7, $F7, $F7, $F7, $73, $71, $3C, $1F, $0F, $03
    DB $C0, $F0, $F8, $3C, $8E, $CE, $EF, $EF, $EF, $EF, $CE, $8E, $3C, $F8, $F0, $C0
    DB $01, $01, $31, $1B, $0F, $07, $1F, $FF, $FF, $1F, $07, $0F, $1B, $31, $01, $01
    DB $80, $80, $8C, $D8, $F0, $E0, $F8, $FF, $FF, $F8, $E0, $F0, $D8, $8C, $80, $80
    DB $03, $0F, $1C, $39, $33, $33, $39, $1C, $0F, $03, $01, $01, $00, $00, $00, $00
    DB $C0, $F0, $38, $9C, $CC, $CC, $9C, $38, $F0, $C0, $80, $80, $00, $00, $00, $00
    DB $07, $1F, $3F, $7C, $78, $F1, $F3, $F3, $F3, $F1, $78, $7C, $3F, $1F, $07, $00
    DB $E0, $F8, $FC, $3E, $1E, $8F, $CF, $CF, $CF, $8F, $1E, $3E, $FC, $F8, $E0, $00
    DB $60, $70, $39, $3D, $1F, $0F, $07, $03, $01, $01, $00, $00, $00, $00, $00, $00
    DB $06, $0E, $9C, $BC, $F8, $F0, $E0, $C0, $80, $80, $00, $00, $00, $00, $00, $00
    DB $00, $01, $07, $0F, $1F, $1F, $3F, $7F, $7F, $3F, $1F, $1F, $0F, $07, $01, $00
    DB $00, $80, $E0, $F0, $F8, $F8, $FC, $FE, $FE, $FC, $F8, $F8, $F0, $E0, $80, $00
    DB $30, $19, $7F, $38, $71, $33, $77, $37, $37, $77, $33, $71, $38, $3F, $19, $30
    DB $0C, $98, $FC, $1C, $8E, $CC, $EE, $EC, $EC, $EE, $CC, $8E, $1C, $FE, $98, $0C
    DB $61, $C1, $18, $0C, $30, $00, $C0, $C0, $C0, $00, $30, $0C, $18, $C1, $61, $00
    DB $86, $83, $18, $30, $0C, $00, $03, $03, $03, $00, $0C, $30, $18, $83, $86, $00
    DB $0F, $1F, $1D, $0F, $0F, $1F, $1D, $0F, $0F, $1F, $1D, $0F, $0F, $1F, $1D, $0F
    DB $F0, $F8, $B8, $F0, $F0, $F8, $B8, $F0, $F0, $F8, $B8, $F0, $F0, $F8, $B8, $F0
    DB $01, $03, $C3, $E7, $FF, $7F, $3F, $1F, $0F, $07, $07, $03, $03, $01, $01, $00
    DB $80, $C0, $C3, $E7, $FF, $FE, $FC, $F8, $F0, $E0, $E0, $C0, $C0, $80, $80, $00
    DB $03, $0F, $3C, $73, $67, $EF, $EE, $EE, $EF, $67, $73, $3C, $0F, $03, $00, $00
    DB $C0, $F0, $3C, $CE, $E6, $F7, $77, $77, $F7, $E6, $CE, $3C, $F0, $C0, $00, $00
    DB $04, $0C, $0C, $8E, $CF, $EF, $FF, $FF, $F6, $77, $37, $07, $03, $01, $00, $00
    DB $20, $30, $30, $71, $F3, $F7, $FF, $FF, $6F, $EE, $EC, $E0, $C0, $80, $00, $00
    DB $00, $00, $01, $03, $06, $0C, $18, $30, $00, $00, $00, $00, $00, $00, $00, $00
    DB $38, $78, $B8, $18, $30, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    DB $0F, $3F, $70, $67, $C7, $C6, $C6, $C7, $C7, $C6, $C6, $C6, $60, $70, $3F, $0F
    DB $F0, $FC, $0E, $E6, $F3, $33, $33, $F3, $E3, $03, $03, $03, $06, $0E, $FC, $F0
    DB $0F, $3F, $70, $67, $C7, $C6, $C7, $C7, $C6, $C6, $C7, $C7, $60, $70, $3F, $0F
    DB $F0, $FC, $0E, $E6, $F3, $33, $E3, $E3, $33, $33, $F3, $E3, $06, $0E, $FC, $F0
    DB $00, $00, $00, $01, $03, $1F, $0F, $07, $07, $0E, $0C, $18, $00, $00, $00, $00
    DB $00, $00, $00, $80, $C0, $F8, $F0, $E0, $E0, $70, $30, $18, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $01, $01, $03, $03, $03, $03, $05, $05, $03
    DB $00, $10, $3B, $7F, $FF, $FF, $DF, $BF, $BF, $BF, $BF, $FF, $FF, $7F, $5F, $5F
    DB $00, $00, $E0, $F0, $B0, $F8, $D8, $78, $74, $74, $54, $54, $D5, $9B, $98, $B4
    DB $00, $00, $10, $3C, $04, $42, $82, $82, $80, $42, $24, $38, $56, $3E, $38, $18
    DB $02, $06, $0C, $09, $09, $09, $05, $06, $02, $00, $00, $00, $00, $00, $00, $00
    DB $DF, $DF, $DF, $B7, $F6, $66, $66, $6C, $2E, $2E, $17, $13, $23, $02, $02, $00
    DB $B4, $B6, $BB, $4B, $79, $A9, $BA, $BA, $F0, $60, $40, $40, $00, $00, $00, $00
    DB $08, $18, $00, $00, $10, $00, $00, $00, $30, $78, $38, $00, $00, $00, $00, $20
    DB $10, $00, $00, $00, $00, $00, $00, $00, $00, $7C, $43, $00, $03, $01, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $FF, $FF, $00, $5F, $6F, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $01, $FE, $F8, $02, $C4, $F0, $00
    DB $20, $20, $00, $00, $00, $00, $00, $00, $00, $F0, $00, $00, $00, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $01, $00
    DB $00, $00, $00, $00, $22, $00, $50, $18, $1A, $18, $02, $00, $20, $00, $00, $00
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $03, $03, $06
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $45, $04, $60
    DB $00, $01, $00, $00, $00, $00, $01, $01, $00, $00, $00, $08, $02, $26, $06, $76
    DB $00, $20, $00, $10, $00, $00, $10, $10, $00, $84, $84, $EC, $E0, $00, $00, $10
    DB $06, $0E, $0C, $0C, $0C, $19, $39, $33, $73, $03, $00, $00, $04, $02, $00, $00
    DB $E1, $EF, $EF, $EF, $EF, $EF, $EF, $FF, $FF, $FF, $00, $00, $00, $A0, $90, $00
    DB $77, $F3, $BB, $B9, $B9, $BD, $FC, $FC, $FC, $FE, $00, $00, $05, $3A, $08, $00
    DB $10, $10, $10, $90, $90, $D0, $D0, $E0, $E0, $00, $10, $00, $00, $10, $10, $00
    DB $00, $00, $00, $00, $60, $40, $40, $50, $00, $02, $04, $08, $50, $26, $00, $18
    DB $00, $03, $0E, $28, $1F, $16, $14, $4D, $7B, $7B, $3D, $70, $E4, $55, $47, $47
    DB $00, $18, $0C, $06, $3E, $8C, $4B, $EE, $B7, $FA, $F3, $E3, $E0, $FC, $F8, $F8
    DB $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $80, $C0, $60, $60, $00
    DB $00, $00, $00, $11, $01, $00, $00, $00, $0C, $36, $22, $15, $01, $01, $01, $00
    DB $03, $21, $E4, $82, $11, $07, $10, $40, $00, $01, $00, $00, $00, $01, $00, $00
    DB $71, $E3, $02, $B0, $C2, $7A, $C0, $C0, $40, $20, $80, $00, $00, $F0, $D8, $00
    DB $00, $00, $20, $60, $00, $00, $10, $80, $00, $00, $00, $00, $00, $00, $00, $30
    DB $02, $02, $06, $00, $02, $04, $04, $04, $00, $00, $00, $00, $19, $00, $00, $00
    DB $08, $10, $01, $01, $03, $02, $02, $02, $06, $04, $04, $0C, $0C, $78, $78, $00
    DB $A0, $80, $20, $30, $30, $10, $18, $18, $18, $0C, $0C, $0C, $04, $07, $07, $00
    DB $F0, $F0, $70, $70, $00, $00, $00, $04, $04, $04, $06, $06, $20, $80, $80, $00
data_nora_front_pat:
    DB $00, $00, $18, $3C, $04, $06, $1A, $08, $00, $04, $01, $17, $00, $09, $03, $30
    DB $00, $E4, $F2, $F9, $C1, $73, $B0, $00, $00, $00, $00, $00, $00, $80, $00, $80
    DB $58, $58, $60, $10, $24, $58, $18, $00, $04, $04, $42, $01, $11, $A0, $B0, $B0
    DB $40, $05, $0C, $10, $01, $02, $05, $05, $80, $80, $C0, $60, $20, $80, $80, $E0
    DB $18, $18, $08, $08, $00, $01, $19, $18, $74, $52, $00, $68, $C8, $E0, $20, $06
    DB $88, $10, $01, $42, $20, $80, $02, $18, $E0, $20, $80, $80, $70, $B0, $60, $20
    DB $00, $01, $19, $28, $14, $08, $18, $18, $46, $A6, $E1, $E0, $C4, $86, $02, $01
    DB $9C, $58, $21, $80, $08, $08, $00, $E0, $40, $80, $C0, $D0, $E0, $E0, $78, $48
    DB $18, $1C, $18, $1A, $18, $18, $18, $18, $03, $07, $0E, $1E, $1C, $3C, $3C, $3C
    DB $1C, $3C, $18, $0E, $0E, $0E, $07, $07, $00, $00, $00, $04, $24, $04, $04, $82
    DB $1C, $1C, $1C, $19, $00, $10, $18, $00, $58, $58, $78, $B0, $F0, $80, $00, $00
    DB $06, $03, $03, $03, $0B, $00, $00, $00, $82, $02, $40, $60, $C0, $60, $00, $00
data_nora_front_col:
    DB $11, $11, $61, $61, $61, $61, $91, $61, $11, $61, $61, $61, $11, $61, $61, $61
    DB $11, $61, $61, $61, $61, $61, $61, $11, $11, $11, $11, $11, $11, $A1, $11, $61
    DB $61, $61, $61, $61, $61, $61, $A1, $11, $61, $61, $61, $61, $61, $61, $61, $61
    DB $96, $61, $61, $61, $61, $61, $91, $61, $A1, $A1, $61, $61, $61, $61, $61, $61
    DB $61, $A1, $61, $61, $11, $61, $61, $61, $61, $61, $11, $61, $61, $61, $61, $61
    DB $61, $61, $61, $91, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61
    DB $11, $61, $61, $61, $91, $61, $61, $61, $61, $61, $61, $61, $61, $61, $A1, $61
    DB $61, $61, $61, $A1, $A1, $61, $11, $61, $A1, $61, $61, $61, $61, $61, $61, $61
    DB $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61, $61
    DB $61, $61, $61, $61, $61, $61, $61, $61, $11, $11, $11, $61, $91, $61, $61, $61
    DB $61, $61, $61, $61, $11, $A1, $61, $11, $61, $61, $61, $61, $61, $61, $11, $11
    DB $61, $61, $61, $61, $61, $11, $11, $11, $61, $61, $61, $61, $61, $61, $11, $11
data_nova_front_pat:
    DB $00, $00, $10, $38, $04, $06, $1A, $08, $00, $04, $01, $17, $00, $08, $03, $30
    DB $00, $E4, $F2, $F8, $C1, $73, $B0, $00, $00, $00, $00, $00, $00, $80, $00, $80
    DB $78, $58, $20, $10, $24, $58, $18, $00, $04, $04, $42, $01, $11, $A0, $B0, $B0
    DB $40, $05, $04, $10, $01, $02, $05, $05, $80, $80, $C0, $60, $20, $80, $80, $E0
    DB $18, $18, $00, $08, $00, $01, $19, $18, $74, $52, $00, $58, $C8, $A0, $60, $06
    DB $88, $10, $01, $42, $21, $80, $02, $18, $E0, $20, $80, $80, $70, $B0, $E0, $20
    DB $00, $01, $1D, $28, $14, $08, $18, $18, $66, $A6, $E1, $E0, $C4, $86, $02, $01
    DB $9C, $58, $21, $A0, $08, $08, $00, $E0, $40, $80, $C0, $F0, $E0, $E0, $F8, $48
    DB $18, $1C, $18, $1A, $18, $18, $18, $18, $03, $07, $0E, $1E, $1C, $3C, $3C, $3C
    DB $1C, $3C, $18, $0E, $0E, $0E, $47, $C7, $00, $00, $00, $04, $24, $06, $06, $82
    DB $1C, $1C, $1C, $19, $00, $10, $18, $00, $78, $59, $79, $B1, $F1, $81, $00, $00
    DB $E0, $E3, $E3, $E3, $6B, $60, $00, $00, $82, $02, $40, $60, $C2, $60, $00, $00
data_nova_front_col:
    DB $11, $11, $61, $61, $61, $C1, $31, $21, $11, $61, $61, $61, $11, $61, $61, $61
    DB $11, $61, $61, $6C, $61, $61, $61, $11, $11, $11, $11, $11, $11, $A1, $11, $61
    DB $21, $61, $61, $61, $61, $61, $A1, $11, $61, $61, $61, $61, $61, $61, $61, $61
    DB $C6, $61, $61, $61, $61, $61, $91, $61, $A1, $A1, $61, $61, $61, $61, $61, $61
    DB $A1, $A1, $11, $61, $11, $61, $61, $61, $61, $61, $11, $61, $61, $61, $21, $21
    DB $61, $61, $61, $91, $C1, $61, $61, $21, $61, $61, $61, $61, $61, $61, $C1, $61
    DB $11, $21, $61, $61, $61, $61, $61, $61, $21, $21, $21, $21, $21, $61, $A1, $61
    DB $21, $21, $C1, $A1, $A1, $61, $11, $61, $A1, $21, $21, $21, $21, $21, $21, $21
    DB $61, $61, $61, $61, $61, $61, $61, $61, $21, $21, $21, $21, $21, $21, $21, $21
    DB $21, $21, $21, $21, $21, $21, $21, $21, $11, $11, $11, $21, $91, $21, $21, $21
    DB $61, $61, $61, $61, $11, $A1, $61, $11, $21, $21, $21, $21, $21, $61, $11, $11
    DB $C2, $C1, $C1, $C1, $C1, $C1, $11, $11, $21, $21, $21, $21, $21, $61, $11, $11

