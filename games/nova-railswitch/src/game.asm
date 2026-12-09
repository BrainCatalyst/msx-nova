; =============================================================================
; game.asm - Train Classes (Local/Express/Cargo), Station Request & Combo,
;            Close Call Near-Miss Bonus, Red Signal Hold, & Shift 90s Mode
; =============================================================================

START_NEW_GAME:
        ; Load selected map (grid 160B + switches 48B + spawns 24B + stations 13B = 245B)
        LD A, (SELECTED_MAP)
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, MAP_PTRS
        ADD HL, DE
        LD E, (HL)
        INC HL
        LD D, (HL)
        EX DE, HL               ; HL = MAP_i_DATA
        LD DE, CUR_GRID
        LD BC, 245
        LDIR

        ; Clear trains
        LD HL, TRAINS
        LD DE, TRAINS + 1
        LD BC, (MAX_TRAINS * TRAIN_SIZE) - 1
        LD (HL), 0
        LDIR

        ; Reset gameplay counters
        XOR A
        LD (CURSOR_SW), A
        LD (TICK_60), A
        LD (TIME_SEC), A
        LD (TIME_MIN), A
        LD (SCORE_LO), A
        LD (SCORE_HI), A
        LD (STATIONS_HIT), A
        LD (HOLD_TIMER), A
        LD (HOLD_COOLDOWN), A
        LD (SPAWN_WARN_TM), A
        LD (BONUS_FLASH), A
        LD (REQ_STN_IDX), A
        LD (CLOSE_CALLS), A
        LD (TOAST_ID), A
        LD (TOAST_TIMER), A
        LD (SHIFT_CLEAR), A

        LD A, 1
        LD (LEVEL), A
        LD (COMBO), A
        LD (MAX_COMBO), A
        LD (GAME_STATE), A
        LD (HUD_DIRTY), A
        LD A, 20                ; 20 seconds per station request
        LD (REQ_TIMER), A
        LD A, 48                ; Base speed (~0.19 px/frame for LOCAL)
        LD (TRAIN_SPEED), A
        LD A, $FF
        LD (HOLD_SW), A
        LD (SPAWN_WARN_ID), A
        LD A, 15                ; First extra train warning at 15 seconds
        LD (SPAWN_TIMER), A

        ; Spawn initial 2 trains: Slot 0 = LOCAL (1.0x), Slot 1 = EXPRESS (1.5x)
        LD A, 0
        CALL SPAWN_TRAIN_SLOT
        LD A, 1
        CALL SPAWN_TRAIN_SLOT
        LD A, 2
        LD (ACTIVE_TRAINS), A

        CALL START_BGM
        CALL DRAW_PLAYFIELD
        CALL RENDER_SPRITES
        RET

; Train class table per spawn slot: 0=LOCAL(1.0x), 1=EXPRESS(1.5x), 2=CARGO(0.75x)
SPAWN_TYPE_TBL:
        DB 0, 1, 2, 0, 1, 2

; Spawn train into slot A (0..5) using CUR_SPAWNS[A]
SPAWN_TRAIN_SLOT:
        LD (TMP_A), A
        ; Source spawn record = CUR_SPAWNS + A*4
        ADD A, A
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, CUR_SPAWNS
        ADD HL, BC
        EX DE, HL               ; DE = spawn record

        ; Target train struct = TRAINS + A*16
        LD A, (TMP_A)
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, TRAINS
        ADD HL, BC
        PUSH HL
        POP IX                  ; IX = train struct

        LD (IX+TR_ACTIVE), 1
        LD A, (DE)              ; gx
        LD (IX+TR_GX), A
        INC DE
        LD A, (DE)              ; gy
        LD (IX+TR_GY), A
        INC DE
        LD A, (DE)              ; dir
        LD (IX+TR_DIR), A
        INC DE
        LD A, (DE)              ; color
        LD (IX+TR_COL), A

        ; Set train speed class from SPAWN_TYPE_TBL[slot]
        LD A, (TMP_A)
        LD L, A
        LD H, 0
        LD BC, SPAWN_TYPE_TBL
        ADD HL, BC
        LD A, (HL)
        LD (IX+TR_TYPE), A

        LD (IX+TR_SUB), 0
        LD (IX+TR_ACC), 0
        LD (IX+TR_HOLD), 0
        LD (IX+TR_SCORED), 0
        LD (IX+TR_NM_CD), 60    ; brief spawn grace period for near-miss
        CALL UPDATE_TRAIN_PIXEL
        RET

; -----------------------------------------------------------------------------
; Main Per-Frame Gameplay Update
; -----------------------------------------------------------------------------
UPDATE_PLAY:
        ; 1. System controls (Pause, Mute)
        CALL CHECK_PAUSE_EDGE
        OR A
        JR Z, .up_mute
        LD A, 2
        LD (GAME_STATE), A
        CALL DRAW_PAUSE_BAR
        RET
.up_mute:
        CALL CHECK_MUTE_EDGE
        OR A
        JR Z, .up_input
        LD A, (BGM_MUTE)
        XOR 1
        LD (BGM_MUTE), A
        OR A
        CALL NZ, SILENCE_BGM_CH

.up_input:
        ; 2. Hybrid Switch Controls
        CALL CHECK_NUM_KEYS_EDGE
        CP $FF
        JR Z, .up_stick
        LD (CURSOR_SW), A
        CALL TOGGLE_SWITCH_A
        JR .up_hold_chk

.up_stick:
        CALL CHECK_STICK_EDGE
        OR A
        JR Z, .up_triga
        CALL MOVE_CURSOR_SPATIAL

.up_triga:
        CALL CHECK_TRIG_A_EDGE
        OR A
        JR Z, .up_hold_chk
        LD A, (CURSOR_SW)
        CALL TOGGLE_SWITCH_A

.up_hold_chk:
        CALL CHECK_TRIG_B_EDGE
        OR A
        JR Z, .up_timers
        CALL TOGGLE_SIGNAL_HOLD

.up_timers:
        ; 3. Update Signal Hold, Cooldown & Bottom Toast timers
        CALL UPDATE_HOLD_TIMERS
        LD A, (TOAST_TIMER)
        OR A
        JR Z, .up_clock
        DEC A
        LD (TOAST_TIMER), A
        OR A
        JR NZ, .up_clock
        XOR A
        LD (TOAST_ID), A
        CALL DRAW_BOTTOM_BAR

.up_clock:
        ; 4. Update 1-Second Clock, Station Request Timer, Shift 90s Check & Spawner
        CALL UPDATE_CLOCK_AND_SPAWN
        LD A, (GAME_STATE)
        CP 1
        RET NZ                  ; Shift Complete triggered!

        ; 5. Advance all active trains (with Local/Express/Cargo speed classes)
        CALL UPDATE_ALL_TRAINS

        ; 6. Collision & Close Call (Near-Miss) Detection
        CALL CHECK_TRAIN_COLLISIONS
        LD A, (GAME_STATE)
        CP 3
        RET Z

        ; 7. Refresh HUD if dirty & Render Sprites
        LD A, (HUD_DIRTY)
        OR A
        CALL NZ, UPDATE_HUD
        CALL RENDER_SPRITES
        RET

; -----------------------------------------------------------------------------
; Toggle Switch A (0..7)
; -----------------------------------------------------------------------------
TOGGLE_SWITCH_A:
        LD (TMP_D), A
        LD L, A
        LD H, 0
        ADD HL, HL
        LD B, H
        LD C, L
        ADD HL, HL
        ADD HL, BC
        LD BC, CUR_SWITCHES
        ADD HL, BC
        LD DE, 5
        ADD HL, DE
        LD A, (HL)
        XOR 1
        LD (HL), A

        LD A, (TMP_D)
        CALL DRAW_SWITCH_BY_ID
        LD A, 1
        CALL PLAY_SFX
        RET

; -----------------------------------------------------------------------------
; Red Signal Hold Gimmick (X / Button B)
; -----------------------------------------------------------------------------
TOGGLE_SIGNAL_HOLD:
        LD A, (HOLD_SW)
        CP $FF
        JR NZ, .release_hold
        LD A, (HOLD_COOLDOWN)
        OR A
        RET NZ
        LD A, (CURSOR_SW)
        LD (HOLD_SW), A
        LD A, 180
        LD (HOLD_TIMER), A
        LD A, 1
        LD (HUD_DIRTY), A
        LD A, (HOLD_SW)
        CALL DRAW_SWITCH_BY_ID
        LD A, 4
        CALL PLAY_SFX
        RET

.release_hold:
        LD B, A
        LD A, $FF
        LD (HOLD_SW), A
        XOR A
        LD (HOLD_TIMER), A
        LD A, 60
        LD (HOLD_COOLDOWN), A
        LD A, 1
        LD (HUD_DIRTY), A
        LD A, B
        CALL DRAW_SWITCH_BY_ID
        CALL RELEASE_HELD_TRAINS
        RET

UPDATE_HOLD_TIMERS:
        LD A, (HOLD_SW)
        CP $FF
        JR Z, .uht_cd
        LD HL, HOLD_TIMER
        DEC (HL)
        RET NZ
        LD B, A
        LD A, $FF
        LD (HOLD_SW), A
        LD A, 90
        LD (HOLD_COOLDOWN), A
        LD A, 1
        LD (HUD_DIRTY), A
        LD A, B
        CALL DRAW_SWITCH_BY_ID
        CALL RELEASE_HELD_TRAINS
        RET
.uht_cd:
        LD A, (HOLD_COOLDOWN)
        OR A
        RET Z
        DEC A
        LD (HOLD_COOLDOWN), A
        OR A
        RET NZ
        LD A, 1
        LD (HUD_DIRTY), A
        RET

RELEASE_HELD_TRAINS:
        LD IX, TRAINS
        LD B, MAX_TRAINS
.rht_lp:
        LD A, (IX+TR_ACTIVE)
        CP 2
        JR NZ, .rht_nx
        LD (IX+TR_ACTIVE), 1
        LD (IX+TR_HOLD), 0
.rht_nx:
        PUSH BC
        LD BC, TRAIN_SIZE
        ADD IX, BC
        POP BC
        DJNZ .rht_lp
        RET

; -----------------------------------------------------------------------------
; 1-Second Clock, Station Request Timer, Shift 90s Win, & Spawner
; -----------------------------------------------------------------------------
UPDATE_CLOCK_AND_SPAWN:
        LD A, (SPAWN_WARN_ID)
        CP $FF
        JR Z, .ucs_tick
        LD HL, SPAWN_WARN_TM
        DEC (HL)
        JR NZ, .ucs_tick
        LD A, (SPAWN_WARN_ID)
        CALL SPAWN_TRAIN_SLOT
        LD A, $FF
        LD (SPAWN_WARN_ID), A
        LD HL, ACTIVE_TRAINS
        INC (HL)
        LD A, 1
        LD (HUD_DIRTY), A
        LD A, 3
        CALL PLAY_SFX

.ucs_tick:
        LD HL, TICK_60
        INC (HL)
        LD A, (HL)
        CP 60
        RET C
        LD (HL), 0

        LD A, 1
        LD (HUD_DIRTY), A

        ; Survival score += ACTIVE_TRAINS
        LD A, (ACTIVE_TRAINS)
        LD E, A
        LD D, 0
        CALL ADD_SCORE_DE

        ; Increment MM:SS
        LD HL, TIME_SEC
        INC (HL)
        LD A, (HL)
        CP 60
        JR C, .ucs_shift_chk
        LD (HL), 0
        LD HL, TIME_MIN
        INC (HL)

.ucs_shift_chk:
        ; Check SHIFT 90S mode completion (01:30)
        LD A, (GAME_MODE)
        OR A
        JR Z, .ucs_req_tm
        LD A, (TIME_MIN)
        CP 1
        JR C, .ucs_req_tm
        LD A, (TIME_SEC)
        CP 30
        JR C, .ucs_req_tm
        ; SHIFT COMPLETE!
        LD A, 1
        LD (SHIFT_CLEAR), A
        LD A, 4
        LD (GAME_STATE), A
        CALL STOP_BGM
        LD A, 6                 ; Victory / Near-miss bright chime
        CALL PLAY_SFX
        CALL CHECK_UPDATE_HISCORE
        CALL UPDATE_HUD
        CALL DRAW_GAMEOVER_OVERLAY
        RET

.ucs_req_tm:
        ; Station request countdown (if expires, reset combo to x1 & rotate request)
        LD HL, REQ_TIMER
        DEC (HL)
        JR NZ, .ucs_lv
        LD (HL), 20
        LD A, 1
        LD (COMBO), A
        CALL ADVANCE_REQ_STATION

.ucs_lv:
        LD HL, SPAWN_TIMER
        DEC (HL)
        RET NZ
        LD (HL), 18

        LD A, (LEVEL)
        CP 9
        JR NC, .ucs_spd
        INC A
        LD (LEVEL), A
.ucs_spd:
        LD A, (TRAIN_SPEED)
        ADD A, 8
        CP 116
        JR C, .ucs_setspd
        LD A, 116
.ucs_setspd:
        LD (TRAIN_SPEED), A

        LD A, (ACTIVE_TRAINS)
        CP MAX_TRAINS
        RET NC
        LD (SPAWN_WARN_ID), A
        LD A, 120
        LD (SPAWN_WARN_TM), A
        LD A, 4
        CALL PLAY_SFX
        RET

ADVANCE_REQ_STATION:
        LD A, (REQ_STN_IDX)
        INC A
        LD HL, CUR_STN_CNT
        CP (HL)
        JR C, .ars_ok
        XOR A
.ars_ok:
        LD (REQ_STN_IDX), A
        RET

ADD_SCORE_DE:
        LD HL, (SCORE_LO)
        ADD HL, DE
        JR NC, .asd_ok
        LD HL, 65535
.asd_ok:
        LD (SCORE_LO), HL
        LD A, 1
        LD (HUD_DIRTY), A
        RET

; -----------------------------------------------------------------------------
; Train Movement (with Local 1.0x / Express 1.5x / Cargo 0.75x Speed Classes)
; -----------------------------------------------------------------------------
UPDATE_ALL_TRAINS:
        LD IX, TRAINS
        LD B, MAX_TRAINS
.uat_loop:
        PUSH BC
        LD A, (IX+TR_ACTIVE)
        OR A
        JR Z, .uat_next
        ; Decrement near-miss cooldown if active
        LD A, (IX+TR_NM_CD)
        OR A
        JR Z, .uat_chk_held
        DEC A
        LD (IX+TR_NM_CD), A
.uat_chk_held:
        LD A, (IX+TR_ACTIVE)
        CP 2
        JR Z, .uat_next
        CALL STEP_ONE_TRAIN
.uat_next:
        LD BC, TRAIN_SIZE
        ADD IX, BC
        POP BC
        DJNZ .uat_loop
        RET

STEP_ONE_TRAIN:
        ; Compute class-adjusted speed in A
        LD A, (TRAIN_SPEED)
        LD B, A
        LD A, (IX+TR_TYPE)
        OR A
        JR Z, .sot_use_b        ; 0 = LOCAL (1.0x)
        CP 1
        JR Z, .sot_express
        ; 2 = CARGO (0.75x = spd - spd/4)
        LD A, B
        SRL A
        SRL A
        LD C, A
        LD A, B
        SUB C
        JR .sot_acc
.sot_express:
        ; 1 = EXPRESS (1.5x = spd + spd/2, capped at 185)
        LD A, B
        SRL A
        ADD A, B
        CP 185
        JR C, .sot_acc
        LD A, 185
        JR .sot_acc
.sot_use_b:
        LD A, B
.sot_acc:
        ADD A, (IX+TR_ACC)
        LD (IX+TR_ACC), A
        RET NC

        LD A, (IX+TR_SUB)
        INC A
        CP 16
        JR C, .sot_same_cell

        ; Entered next logical cell
        LD A, (IX+TR_DIR)
        LD B, (IX+TR_GX)
        LD C, (IX+TR_GY)
        OR A
        JR Z, .mv_n
        CP 1
        JR Z, .mv_e
        CP 2
        JR Z, .mv_s
        DEC B
        JR .chk_hold_enter
.mv_n:
        DEC C
        JR .chk_hold_enter
.mv_e:
        INC B
        JR .chk_hold_enter
.mv_s:
        INC C

.chk_hold_enter:
        LD A, (HOLD_SW)
        CP $FF
        JR Z, .do_enter
        PUSH BC
        CALL GET_GRID_BC
        POP BC
        BIT 7, A
        JR Z, .do_enter
        AND 7
        LD HL, HOLD_SW
        CP (HL)
        JR NZ, .do_enter
        LD (IX+TR_ACTIVE), 2
        RET

.do_enter:
        LD (IX+TR_GX), B
        LD (IX+TR_GY), C
        LD (IX+TR_SUB), 0
        LD (IX+TR_SCORED), 0

        CALL ROUTE_TRAIN_IN_CELL
        CALL UPDATE_TRAIN_PIXEL
        RET

.sot_same_cell:
        LD (IX+TR_SUB), A
        CP 8
        CALL Z, CHECK_STATION_BONUS
        CALL UPDATE_TRAIN_PIXEL
        RET

GET_GRID_BC:
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, B
        LD L, A
        LD H, 0
        LD DE, CUR_GRID
        ADD HL, DE
        LD A, (HL)
        RET

ROUTE_TRAIN_IN_CELL:
        LD B, (IX+TR_GX)
        LD C, (IX+TR_GY)
        CALL GET_GRID_BC

        BIT 7, A
        JR NZ, .rt_switch
        BIT 6, A
        RET NZ
        CP 1
        RET Z
        CP 2
        RET Z
        CP 7
        RET Z

        LD B, A
        LD A, (IX+TR_DIR)
        XOR 2
        LD C, A
        LD A, B
        CP 3
        JR Z, .c_ne
        CP 4
        JR Z, .c_nw
        CP 5
        JR Z, .c_se
        LD A, C
        CP 2
        LD A, 3
        JR Z, .set_dir
        LD A, 2
        JR .set_dir
.c_ne:
        LD A, C
        OR A
        LD A, 1
        JR Z, .set_dir
        XOR A
        JR .set_dir
.c_nw:
        LD A, C
        OR A
        LD A, 3
        JR Z, .set_dir
        XOR A
        JR .set_dir
.c_se:
        LD A, C
        CP 2
        LD A, 1
        JR Z, .set_dir
        LD A, 2
        JR .set_dir

.rt_switch:
        AND 7
        LD L, A
        LD H, 0
        ADD HL, HL
        LD B, H
        LD C, L
        ADD HL, HL
        ADD HL, BC
        LD BC, CUR_SWITCHES + 2
        ADD HL, BC

        LD B, (HL)              ; trunk
        INC HL
        LD C, (HL)              ; b0
        INC HL
        LD D, (HL)              ; b1
        INC HL
        LD E, (HL)              ; state

        LD A, (IX+TR_DIR)
        XOR 2
        CP B
        JR Z, .sw_from_trunk
        LD A, B
        JR .set_dir
.sw_from_trunk:
        LD A, E
        OR A
        JR Z, .sw_b0
        LD A, D
        JR .set_dir
.sw_b0:
        LD A, C
.set_dir:
        LD (IX+TR_DIR), A
        RET

; -----------------------------------------------------------------------------
; Station Matching + Active Station Request & Combo Multiplier (x1..x5)
; -----------------------------------------------------------------------------
CHECK_STATION_BONUS:
        LD A, (IX+TR_SCORED)
        OR A
        RET NZ
        LD B, (IX+TR_GX)
        LD C, (IX+TR_GY)
        CALL GET_GRID_BC
        BIT 6, A
        RET Z
        SRL A
        AND 3
        CP (IX+TR_COL)
        RET NZ                  ; wrong color passes safely

        LD (IX+TR_SCORED), 1
        LD HL, STATIONS_HIT
        INC (HL)

        ; Check if this station is the currently REQUESTED station!
        LD A, (REQ_STN_IDX)
        LD D, A
        ADD A, A
        ADD A, D                ; *3
        LD L, A
        LD H, 0
        LD DE, CUR_STATIONS
        ADD HL, DE
        LD A, (HL)              ; req_gx
        CP (IX+TR_GX)
        JR NZ, .csb_normal
        INC HL
        LD A, (HL)              ; req_gy
        CP (IX+TR_GY)
        JR NZ, .csb_normal

        ; REQUESTED STATION HIT! Increment Combo up to 5 & double reward!
        LD A, (COMBO)
        CP 5
        JR NC, .csb_maxc
        INC A
        LD (COMBO), A
.csb_maxc:
        LD HL, MAX_COMBO
        CP (HL)
        JR C, .csb_rot
        LD (HL), A
.csb_rot:
        LD A, 20
        LD (REQ_TIMER), A
        CALL ADVANCE_REQ_STATION

        ; Trigger bottom toast: ** STATION COMBO xN! **
        LD A, 1
        LD (TOAST_ID), A
        LD A, 90
        LD (TOAST_TIMER), A
        CALL DRAW_TOAST_BAR

        ; Score += 20 * LEVEL * COMBO (displayed x10)
        LD A, (COMBO)
        LD B, A
        LD A, (LEVEL)
        LD C, A
        LD DE, 0
.csb_req_mul:
        PUSH BC
        LD B, C
.csb_req_inner:
        LD HL, 20
        ADD HL, DE
        EX DE, HL
        DJNZ .csb_req_inner
        POP BC
        DJNZ .csb_req_mul
        CALL ADD_SCORE_DE
        LD A, 2
        CALL PLAY_SFX
        RET

.csb_normal:
        ; Normal matching station: Score += 10 * LEVEL * COMBO
        LD A, (COMBO)
        LD B, A
        LD A, (LEVEL)
        LD C, A
        LD DE, 0
.csb_n_mul:
        PUSH BC
        LD B, C
.csb_n_inner:
        LD HL, 10
        ADD HL, DE
        EX DE, HL
        DJNZ .csb_n_inner
        POP BC
        DJNZ .csb_n_mul
        CALL ADD_SCORE_DE
        LD A, 2
        CALL PLAY_SFX
        RET

UPDATE_TRAIN_PIXEL:
        LD A, (IX+TR_GX)
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD B, A
        LD A, (IX+TR_GY)
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 16
        LD C, A

        LD A, (IX+TR_SUB)
        SUB 8
        LD D, A
        LD A, (IX+TR_DIR)
        OR A
        JR Z, .utp_n
        CP 1
        JR Z, .utp_e
        CP 2
        JR Z, .utp_s
        LD A, B
        SUB D
        LD B, A
        JR .utp_save
.utp_n:
        LD A, C
        SUB D
        LD C, A
        JR .utp_save
.utp_e:
        LD A, B
        ADD A, D
        LD B, A
        JR .utp_save
.utp_s:
        LD A, C
        ADD A, D
        LD C, A
.utp_save:
        LD (IX+TR_PX), B
        LD (IX+TR_PY), C
        RET

; -----------------------------------------------------------------------------
; Train-to-Train Collision (<=10px) & Close Call Near-Miss (11..19px) Detection
; -----------------------------------------------------------------------------
CHECK_TRAIN_COLLISIONS:
        LD IX, TRAINS
        LD B, MAX_TRAINS - 1
.ctc_outer:
        LD A, (IX+TR_ACTIVE)
        OR A
        JP Z, .ctc_next_i

        PUSH BC
        PUSH IX
        POP IY
        LD DE, TRAIN_SIZE
        ADD IY, DE
.ctc_inner:
        LD A, (IY+TR_ACTIVE)
        OR A
        JR Z, .ctc_next_j

        ; Compute |dx| -> D
        LD A, (IX+TR_PX)
        SUB (IY+TR_PX)
        JR NC, .dx_pos
        NEG
.dx_pos:
        CP 20
        JR NC, .ctc_next_j
        LD D, A

        ; Compute |dy| -> E
        LD A, (IX+TR_PY)
        SUB (IY+TR_PY)
        JR NC, .dy_pos
        NEG
.dy_pos:
        CP 20
        JR NC, .ctc_next_j
        LD E, A

        ; Check hard collision: |dx| < 11 AND |dy| < 11
        LD A, D
        CP 11
        JR NC, .chk_nearmiss
        LD A, E
        CP 11
        JR NC, .chk_nearmiss

        ; COLLISION DETECTED!
        POP BC
        LD A, (IX+TR_PX)
        LD (CRASH_X), A
        LD A, (IX+TR_PY)
        LD (CRASH_Y), A
        LD A, 3
        LD (GAME_STATE), A
        LD A, 75
        LD (CRASH_TIMER), A
        CALL STOP_BGM
        LD A, 5
        CALL PLAY_SFX
        CALL RENDER_SPRITES
        RET

.chk_nearmiss:
        ; Both trains within 19px box without crashing -> CLOSE CALL!
        LD A, (IX+TR_NM_CD)
        OR (IY+TR_NM_CD)
        JR NZ, .ctc_next_j

        LD (IX+TR_NM_CD), 90
        LD (IY+TR_NM_CD), 90
        LD HL, CLOSE_CALLS
        INC (HL)
        PUSH BC
        LD DE, 25               ; +250 displayed bonus!
        CALL ADD_SCORE_DE
        LD A, 2
        LD (TOAST_ID), A
        LD A, 75
        LD (TOAST_TIMER), A
        CALL DRAW_TOAST_BAR
        LD A, 6                 ; Close Call zing SFX
        CALL PLAY_SFX
        POP BC

.ctc_next_j:
        LD DE, TRAIN_SIZE
        ADD IY, DE
        DEC B
        JP NZ, .ctc_inner
        POP BC

.ctc_next_i:
        LD DE, TRAIN_SIZE
        ADD IX, DE
        DEC B
        JP NZ, .ctc_outer
        RET

CHECK_UPDATE_HISCORE:
        LD A, (SELECTED_MAP)
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, HISCORE_TBL
        ADD HL, DE
        PUSH HL
        LD E, (HL)
        INC HL
        LD D, (HL)
        LD HL, (SCORE_LO)
        OR A
        SBC HL, DE
        POP HL
        RET C
        RET Z
        LD DE, (SCORE_LO)
        LD (HL), E
        INC HL
        LD (HL), D
        RET
