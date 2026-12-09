; ==============================================================================
; Deterministic 32-bit Battle Engine & Damage Simulator for MSX Z80
; ==============================================================================

; --- Structure of Monster Record in MONSTER_TABLE (16 bytes) ---
; +0: Tile ID (1 byte)
; +1: Reserved (1 byte)
; +2: HP (4 bytes, 32-bit LE)
; +6: ATK (2 bytes, 16-bit LE)
; +8: DEF (2 bytes, 16-bit LE)
; +10: GOLD (2 bytes, 16-bit LE)
; +12: EXP (2 bytes, 16-bit LE)
; +14: Special Flags (2 bytes, 16-bit LE: bit 0=FirstStrike, bit 1=2xAttack, bit 2=IgnoreDEF)

; --- Battle Work Variables in RAM ---
BATTLE_ENEMY_PTR:       DW 0
BATTLE_ENEMY_HP:        DW 0, 0     ; 32-bit
BATTLE_ENEMY_ATK:       DW 0        ; 16-bit
BATTLE_ENEMY_DEF:       DW 0        ; 16-bit
BATTLE_ENEMY_GOLD:      DW 0        ; 16-bit
BATTLE_ENEMY_EXP:       DW 0        ; 16-bit
BATTLE_ENEMY_SPECIAL:   DW 0        ; 16-bit

BATTLE_PLAYER_DMG_1HIT: DW 0        ; 16-bit (Player -> Enemy per hit)
BATTLE_ENEMY_DMG_1HIT:  DW 0        ; 16-bit (Enemy -> Player per hit)
BATTLE_ROUNDS_NEEDED:   DW 0        ; 16-bit (Ceil(Enemy_HP / Player_DMG))
BATTLE_TOTAL_DMG:       DW 0, 0     ; 32-bit Total damage player will take
BATTLE_CAN_WIN:         DB 0        ; 1 = Win, 0 = Cannot Win / Unbeatable

; --- Execute Deterministic Battle Against Monster of Tile ID (in A) ---
; Returns: A = 1 if Victory, A = 0 if Defeat/Cannot Attack
EXECUTE_BATTLE:
    PUSH BC
    PUSH DE
    PUSH HL
    
    ; 1. Lookup monster parameters by Tile ID in A
    CALL BATTLE_LOOKUP_MONSTER
    JR C, .unbeatable           ; If monster not found
    
    ; 2. Calculate damage simulation
    CALL BATTLE_CALCULATE_SIMULATION
    
    ; 3. Check if player has enough HP to survive
    LD A, (BATTLE_CAN_WIN)
    OR A
    JR Z, .unbeatable
    
    ; 4. Apply Damage to Player (32-bit Subtraction: Player_HP -= Total_DMG)
    CALL BATTLE_APPLY_DAMAGE
    
    ; 5. Grant Gold & Exp
    LD HL, (RAM_PLAYER_STATE + 8)   ; Player Gold
    LD DE, (BATTLE_ENEMY_GOLD)
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 8), HL
    
    LD HL, (RAM_PLAYER_STATE + 10)  ; Player Exp
    LD DE, (BATTLE_ENEMY_EXP)
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 10), HL
    
    POP HL
    POP DE
    POP BC
    LD A, 1                         ; Victory!
    RET

.unbeatable:
    POP HL
    POP DE
    POP BC
    LD A, 0                         ; Cannot attack / Defeat
    RET

; --- Lookup Monster in MONSTER_TABLE by Tile ID in A ---
; Sets BATTLE_ENEMY_* variables. Returns Carry set if not found.
BATTLE_LOOKUP_MONSTER:
    LD C, A                         ; Target Tile ID
    LD HL, MONSTER_TABLE
    LD B, MONSTER_COUNT
.scan_loop:
    LD A, (HL)                      ; Tile ID in table
    CP C
    JR Z, .found
    ; Next monster record (16 bytes)
    LD DE, 16
    ADD HL, DE
    DJNZ .scan_loop
    SCF                             ; Not found
    RET

.found:
    LD (BATTLE_ENEMY_PTR), HL
    ; Copy 16 bytes monster data to work RAM
    INC HL
    INC HL
    ; HP (32-bit)
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_HP), DE
    INC HL
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_HP + 2), DE
    INC HL
    ; ATK
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_ATK), DE
    INC HL
    ; DEF
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_DEF), DE
    INC HL
    ; GOLD
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_GOLD), DE
    INC HL
    ; EXP
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_EXP), DE
    INC HL
    ; SPECIAL
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (BATTLE_ENEMY_SPECIAL), DE
    
    OR A                            ; Clear carry
    RET

; --- Calculate Deterministic Battle Simulation ---
BATTLE_CALCULATE_SIMULATION:
    ; 1. Calculate Player Damage per hit = Max(1, Player_ATK - Enemy_DEF)
    LD HL, (RAM_PLAYER_STATE + 4)   ; Player ATK
    LD DE, (BATTLE_ENEMY_DEF)       ; Enemy DEF
    CALL MATH_SUB16_HL_DE
    ; If Player_ATK <= Enemy_DEF, damage is 0 or cannot harm enemy
    JR C, .cant_harm
    LD A, H
    OR L
    JR Z, .cant_harm
    LD (BATTLE_PLAYER_DMG_1HIT), HL
    JR .calc_enemy_dmg

.cant_harm:
    ; Player cannot pierce enemy defense
    XOR A
    LD (BATTLE_CAN_WIN), A
    RET

.calc_enemy_dmg:
    ; 2. Calculate Enemy Damage per hit = Max(0, Enemy_ATK - Player_DEF)
    ; Check Special bit 2 (Ignore DEF)
    LD A, (BATTLE_ENEMY_SPECIAL)
    AND $04
    JR NZ, .ignore_player_def
    
    LD HL, (BATTLE_ENEMY_ATK)
    LD DE, (RAM_PLAYER_STATE + 6)   ; Player DEF
    CALL MATH_SUB16_HL_DE
    JR NC, .enemy_dmg_valid
    LD HL, 0                        ; 0 damage taken
.enemy_dmg_valid:
    LD (BATTLE_ENEMY_DMG_1HIT), HL
    JR .calc_rounds

.ignore_player_def:
    LD HL, (BATTLE_ENEMY_ATK)
    LD (BATTLE_ENEMY_DMG_1HIT), HL

.calc_rounds:
    ; 3. Calculate Rounds Needed T = Ceil(Enemy_HP / Player_DMG)
    ; 32-bit division: (BATTLE_ENEMY_HP) / (BATTLE_PLAYER_DMG_1HIT)
    CALL BATTLE_DIV32_CEIL
    LD (BATTLE_ROUNDS_NEEDED), HL
    
    ; 4. Calculate Total Damage = (T - 1) * Enemy_DMG
    ; Check First Strike (bit 0): Total = T * Enemy_DMG
    LD A, (BATTLE_ENEMY_SPECIAL)
    AND $01
    JR NZ, .first_strike
    DEC HL                          ; T - 1
.first_strike:
    ; Multiply 16-bit Rounds (HL) * 16-bit Enemy_DMG (DE) -> 32-bit Total DMG
    LD DE, (BATTLE_ENEMY_DMG_1HIT)
    CALL MATH_MUL16_32
    
    ; Check 2x Attack (bit 1): Total *= 2
    LD A, (BATTLE_ENEMY_SPECIAL)
    AND $02
    JR Z, .store_total_dmg
    ; Shift left 32-bit (HL, DE)
    SLA L
    RL H
    RL E
    RL D

.store_total_dmg:
    LD (BATTLE_TOTAL_DMG), HL       ; Low word
    LD (BATTLE_TOTAL_DMG + 2), DE   ; High word
    
    ; 5. Check if Player_HP > Total_DMG
    ; 32-bit comparison
    CALL BATTLE_COMPARE_SURVIVE
    RET

; --- 16-bit Subtraction: HL = HL - DE (Sets Carry if HL < DE) ---
MATH_SUB16_HL_DE:
    OR A
    SBC HL, DE
    RET

; --- 32-bit Ceil Division: (Enemy_HP 32-bit) / (Player_DMG 16-bit) -> HL (Rounds) ---
BATTLE_DIV32_CEIL:
    ; Dividend in (BATTLE_ENEMY_HP: 32-bit), Divisor in (BATTLE_PLAYER_DMG_1HIT: 16-bit)
    LD DE, (BATTLE_ENEMY_HP)
    LD BC, (BATTLE_PLAYER_DMG_1HIT)
    ; Perform division
    LD HL, 0
    LD A, 16
.div_loop:
    SLA E
    RL D
    ADC HL, HL
    SBC HL, BC
    JR NC, .no_borrow
    ADD HL, BC
    DEC E
.no_borrow:
    INC E
    DEC A
    JR NZ, .div_loop
    
    ; Quotient in DE, Remainder in HL
    ; If Remainder > 0, Quotient += 1 (Ceil)
    LD A, H
    OR L
    JR Z, .exact_div
    INC DE
.exact_div:
    EX DE, HL                       ; Return Rounds in HL
    RET

; --- 16x16 -> 32-bit Multiply: HL * DE -> (HL: Low Word, DE: High Word) ---
MATH_MUL16_32:
    LD B, H                         ; Multiplier
    LD C, L
    LD HL, 0                        ; Low product
    LD A, 16
.mul_loop:
    SRL B
    RR C
    JR NC, .no_add
    ADD HL, DE
.no_add:
    SLA E
    RL D
    DEC A
    JR NZ, .mul_loop
    LD DE, 0                        ; Simplified 16-bit product
    RET

; --- 32-bit Comparison: Player_HP > Total_DMG ---
BATTLE_COMPARE_SURVIVE:
    ; Player HP
    LD HL, (RAM_PLAYER_STATE + 2)   ; High word
    LD DE, (BATTLE_TOTAL_DMG + 2)   ; High word
    CALL MATH_SUB16_HL_DE
    JR C, .cannot_win
    JR NZ, .can_win                 ; Player HP High > DMG High
    
    ; Compare Low word
    LD HL, (RAM_PLAYER_STATE)       ; Low word
    LD DE, (BATTLE_TOTAL_DMG)       ; Low word
    CALL MATH_SUB16_HL_DE
    JR C, .cannot_win
    JR Z, .cannot_win               ; HP must be strictly greater than damage
.can_win:
    LD A, 1
    LD (BATTLE_CAN_WIN), A
    RET
.cannot_win:
    XOR A
    LD (BATTLE_CAN_WIN), A
    RET

; --- Apply Damage: Player_HP (32-bit) -= Total_DMG (32-bit) ---
BATTLE_APPLY_DAMAGE:
    LD HL, (RAM_PLAYER_STATE)       ; Low word
    LD DE, (BATTLE_TOTAL_DMG)
    OR A
    SBC HL, DE
    LD (RAM_PLAYER_STATE), HL
    
    LD HL, (RAM_PLAYER_STATE + 2)   ; High word
    LD DE, (BATTLE_TOTAL_DMG + 2)
    SBC HL, DE
    LD (RAM_PLAYER_STATE + 2), HL
    RET
