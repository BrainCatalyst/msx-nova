; =============================================================================
; input.asm - Hybrid Control (Joystick + Cursor Spatial Nav + Keys 1-8 + Hold)
; =============================================================================

; Read current hardware inputs into edge-detection latches
; Call once per frame before checking edges
READ_INPUT_STATE:
        ; Nothing needed upfront; each CHECK_* compares live state against PREV_*
        RET

; Check Joystick 1 OR Cursor Keys -> returns A = 1(U),3(R),5(D),7(L) on rising edge, else 0
CHECK_STICK_EDGE:
        LD A, 1                 ; Joystick port 1
        CALL GTSTCK
        OR A
        JR NZ, .cse_got
        XOR A                   ; Cursor keys
        CALL GTSTCK
.cse_got:
        LD B, A
        LD A, (PREV_STICK)
        CP B
        JR Z, .cse_none
        LD A, B
        LD (PREV_STICK), A
        RET
.cse_none:
        XOR A
        RET

; Check Space OR Joystick 1 Button A -> returns 1 on rising edge, else 0
CHECK_TRIG_A_EDGE:
        XOR A                   ; Space bar
        CALL GTTRIG
        OR A
        JR NZ, .cta_down
        LD A, 1                 ; Joy 1 Button A
        CALL GTTRIG
        OR A
        JR NZ, .cta_down
        XOR A
        LD (PREV_TRIG_A), A
        RET
.cta_down:
        LD A, (PREV_TRIG_A)
        OR A
        JR NZ, .cta_held
        LD A, 1
        LD (PREV_TRIG_A), A
        RET
.cta_held:
        XOR A
        RET

; Check X/Z key OR Joystick 1 Button B -> returns 1 on rising edge, else 0
CHECK_TRIG_B_EDGE:
        LD A, 3                 ; Joy 1 Button B
        CALL GTTRIG
        OR A
        JR NZ, .ctb_down
        ; Keyboard Row 5: bit 5 = X, bit 7 = Z (active low)
        LD A, 5
        CALL SNSMAT
        CPL
        AND %10100000
        JR NZ, .ctb_down
        XOR A
        LD (PREV_TRIG_B), A
        RET
.ctb_down:
        LD A, (PREV_TRIG_B)
        OR A
        JR NZ, .ctb_held
        LD A, 1
        LD (PREV_TRIG_B), A
        RET
.ctb_held:
        XOR A
        RET

; Check Enter key (Row 7, bit 7) -> 1 on rising edge
CHECK_ENTER_EDGE:
        LD A, 7
        CALL SNSMAT
        CPL
        AND %10000000
        JR Z, .cee_up
        LD A, (PREV_ROW7)
        AND %10000000
        JR NZ, .cee_held
        LD A, (PREV_ROW7)
        OR %10000000
        LD (PREV_ROW7), A
        LD A, 1
        RET
.cee_up:
        LD A, (PREV_ROW7)
        AND %01111111
        LD (PREV_ROW7), A
.cee_held:
        XOR A
        RET

; Check Pause/ESC key (Row 4 bit 5 = P, Row 7 bit 2 = ESC) -> 1 on rising edge
CHECK_PAUSE_EDGE:
        LD A, 4
        CALL SNSMAT
        CPL
        AND %00100000           ; P
        LD B, A
        LD A, 7
        CALL SNSMAT
        CPL
        AND %00000100           ; ESC
        OR B
        JR Z, .cpe_up
        LD A, (PREV_ROW4)
        AND %00100000
        JR NZ, .cpe_held
        LD A, (PREV_ROW4)
        OR %00100000
        LD (PREV_ROW4), A
        LD A, 1
        RET
.cpe_up:
        LD A, (PREV_ROW4)
        AND %11011111
        LD (PREV_ROW4), A
.cpe_held:
        XOR A
        RET

; Check M key for BGM Mute toggle (Row 4 bit 2 = M) -> 1 on rising edge
CHECK_MUTE_EDGE:
        LD A, 4
        CALL SNSMAT
        CPL
        AND %00000100
        JR Z, .cme_up
        LD A, (PREV_ROW4)
        AND %00000100
        JR NZ, .cme_held
        LD A, (PREV_ROW4)
        OR %00000100
        LD (PREV_ROW4), A
        LD A, 1
        RET
.cme_up:
        LD A, (PREV_ROW4)
        AND %11111011
        LD (PREV_ROW4), A
.cme_held:
        XOR A
        RET

; Check Direct Number Keys 1..8 -> returns A = 0..7 if newly pressed, else $FF
; Row 0: bit 1='1', bit 2='2', ..., bit 7='7'
; Row 1: bit 0='8'
CHECK_NUM_KEYS_EDGE:
        LD A, 0
        CALL SNSMAT
        CPL                     ; active high
        LD B, A
        LD A, (PREV_ROW0)
        CPL
        AND B                   ; newly pressed bits in Row 0
        LD C, A
        LD A, B
        LD (PREV_ROW0), A

        ; Check bits 1..7 -> switches 0..6
        LD D, 0                 ; switch id
        SRL C                   ; discard bit 0 ('0')
        LD B, 7
.cnk_loop:
        SRL C
        JR C, .cnk_found
        INC D
        DJNZ .cnk_loop

        ; Check Row 1 bit 0 ('8' -> switch 7)
        LD A, 1
        CALL SNSMAT
        CPL
        AND 1
        LD B, A
        LD A, (PREV_ROW1)
        CPL
        AND B
        LD C, A
        LD A, B
        LD (PREV_ROW1), A
        BIT 0, C
        JR NZ, .cnk_8

        LD A, $FF
        RET
.cnk_8:
        LD A, 7
        RET
.cnk_found:
        LD A, D
        RET

; -----------------------------------------------------------------------------
; Spatial Switch Cursor Navigation
; Input: A = stick direction (1=U, 3=R, 5=D, 7=L)
; Moves CURSOR_SW to nearest switch in that direction
; -----------------------------------------------------------------------------
MOVE_CURSOR_SPATIAL:
        LD (TMP_A), A           ; direction
        ; Get current switch (cx, cy)
        LD A, (CURSOR_SW)
        CALL GET_SWITCH_XY      ; B=cx, C=cy
        LD A, B
        LD (TMP_B), A           ; cx
        LD A, C
        LD (TMP_C), A           ; cy

        LD D, $FF               ; best_id
        LD E, $FF               ; best_score
        LD H, 0                 ; candidate id = 0..7
.mcs_loop:
        LD A, (CURSOR_SW)
        CP H
        JR Z, .mcs_next

        PUSH DE
        PUSH HL
        LD A, H
        CALL GET_SWITCH_XY      ; B=x, C=y
        ; Compute signed dx = B - cx, dy = C - cy
        LD A, (TMP_A)
        CP 1
        JR Z, .dir_up
        CP 3
        JR Z, .dir_rt
        CP 5
        JR Z, .dir_dn
        CP 7
        JR Z, .dir_lt
        JR .mcs_skip

.dir_up:
        ; Need y < cy -> primary = cy - y
        LD A, (TMP_C)
        SUB C
        JR C, .mcs_skip
        JR Z, .mcs_skip
        LD L, A                 ; primary
        LD A, (TMP_B)
        SUB B
        JR NC, .du_abs
        NEG
.du_abs:
        ADD A, A
        ADD A, L
        JR .mcs_eval

.dir_dn:
        ; Need y > cy -> primary = y - cy
        LD A, (TMP_C)
        LD L, A
        LD A, C
        SUB L
        JR C, .mcs_skip
        JR Z, .mcs_skip
        LD L, A
        LD A, (TMP_B)
        SUB B
        JR NC, .dd_abs
        NEG
.dd_abs:
        ADD A, A
        ADD A, L
        JR .mcs_eval

.dir_rt:
        ; Need x > cx -> primary = x - cx
        LD A, (TMP_B)
        LD L, A
        LD A, B
        SUB L
        JR C, .mcs_skip
        JR Z, .mcs_skip
        LD L, A
        LD A, (TMP_C)
        SUB C
        JR NC, .dr_abs
        NEG
.dr_abs:
        ADD A, A
        ADD A, L
        JR .mcs_eval

.dir_lt:
        ; Need x < cx -> primary = cx - x
        LD A, (TMP_B)
        SUB B
        JR C, .mcs_skip
        JR Z, .mcs_skip
        LD L, A
        LD A, (TMP_C)
        SUB C
        JR NC, .dl_abs
        NEG
.dl_abs:
        ADD A, A
        ADD A, L
        JR .mcs_eval

.mcs_eval:
        ; A = score; compare with E (best_score on stack)
        POP HL
        POP DE
        CP E
        JR NC, .mcs_next
        LD E, A
        LD D, H
        JR .mcs_next

.mcs_skip:
        POP HL
        POP DE
.mcs_next:
        INC H
        LD A, H
        CP 8
        JP C, .mcs_loop

        ; Apply best if found
        LD A, D
        CP $FF
        RET Z
        LD (CURSOR_SW), A
        RET

; Helper: Input A = switch_id (0..7) -> B = gx, C = gy
GET_SWITCH_XY:
        LD L, A
        LD H, 0
        ADD HL, HL
        LD B, H
        LD C, L
        ADD HL, HL
        ADD HL, BC
        LD BC, CUR_SWITCHES
        ADD HL, BC
        LD B, (HL)
        INC HL
        LD C, (HL)
        RET
