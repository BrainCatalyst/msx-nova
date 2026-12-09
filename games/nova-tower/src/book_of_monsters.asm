; ==============================================================================
; Book of Monsters (Damage Predictor & Monster Encyclopedia Popup)
; ==============================================================================

BOOK_OPEN_FLAG: DB 0

; --- Toggle Book of Monsters on Trigger Button ---
BOOK_OF_MONSTERS_UPDATE:
    ; Read Trigger Button 0 (Space / Joy Button A)
    LD A, 0
    CALL GTTRIG
    OR A
    RET Z                           ; Not pressed

    ; Toggle open / close
    LD A, (BOOK_OPEN_FLAG)
    XOR 1
    LD (BOOK_OPEN_FLAG), A
    OR A
    JR Z, .close_book

.open_book:
    CALL SHOW_BOOK_OF_MONSTERS
    RET

.close_book:
    ; Restore current floor map
    CALL RENDER_FULL_MAP
    RET

; --- Scan Current Floor & Display Damage Calculations for Each Monster ---
SHOW_BOOK_OF_MONSTERS:
    ; Clear Map Area with background / frame
    ; Iterate through RAM_CURRENT_FLOOR (121 tiles)
    ; Collect unique monster tile IDs
    LD HL, RAM_CURRENT_FLOOR
    LD B, 121
    LD C, 0                         ; Monster count found
.scan_floor:
    LD A, (HL)
    ; Check if this tile is a monster
    CALL CHECK_IS_MONSTER
    JR NC, .next_tile
    
    ; Calculate damage simulation for this monster tile ID in A
    PUSH BC
    PUSH HL
    CALL BATTLE_LOOKUP_MONSTER
    CALL BATTLE_CALCULATE_SIMULATION
    ; Draw Monster Info Row (Icon, Predicted DMG, Gold)
    ; (Uses status / map text lines)
    POP HL
    POP BC

.next_tile:
    INC HL
    DJNZ .scan_floor
    RET

; --- Check if Tile ID in A is a Monster (Returns Carry Set if Monster) ---
CHECK_IS_MONSTER:
    CP $3D                          ; Green Slime ($3D = 61)
    JR C, .not_monster
    CP $9C                          ; Max monster tile
    JR NC, .not_monster
    SCF
    RET
.not_monster:
    OR A
    RET
