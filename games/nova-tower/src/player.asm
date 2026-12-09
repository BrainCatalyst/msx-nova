; ==============================================================================
; Player Input, Movement & Tile Interaction Handler
; ==============================================================================

; --- Player Update Step (Called every frame / game tick) ---
PLAYER_UPDATE:
    ; Read Joystick / Cursor Key Status (0 = Space/Cursor, 1 = Joy1)
    LD A, 0
    CALL GTSTCK
    OR A
    RET Z                           ; 0 = No direction pressed

    ; Direction Codes:
    ; 1 = Up, 2 = Up-Right, 3 = Right, 4 = Down-Right
    ; 5 = Down, 6 = Down-Left, 7 = Left, 8 = Up-Left
    LD C, A
    
    ; Determine delta X, delta Y
    LD D, 0                         ; Delta X
    LD E, 0                         ; Delta Y
    
    CP 1                            ; Up
    JR Z, .move_up
    CP 3                            ; Right
    JR Z, .move_right
    CP 5                            ; Down
    JR Z, .move_down
    CP 7                            ; Left
    JR Z, .move_left
    RET

.move_up:
    LD E, -1
    LD A, 3
    LD (RAM_PLAYER_STATE + 18), A   ; Direction = Up
    JR .try_move
.move_right:
    LD D, 1
    LD A, 2
    LD (RAM_PLAYER_STATE + 18), A   ; Direction = Right
    JR .try_move
.move_down:
    LD E, 1
    LD A, 0
    LD (RAM_PLAYER_STATE + 18), A   ; Direction = Down
    JR .try_move
.move_left:
    LD D, -1
    LD A, 1
    LD (RAM_PLAYER_STATE + 18), A   ; Direction = Left

.try_move:
    ; Current Pos: PosX in (RAM_PLAYER_STATE + 16), PosY in (RAM_PLAYER_STATE + 17)
    LD A, (RAM_PLAYER_STATE + 16)
    ADD A, D
    ; Bounds check X (0..10)
    CP 11
    RET NC
    LD H, A                         ; Target X

    LD A, (RAM_PLAYER_STATE + 17)
    ADD A, E
    ; Bounds check Y (0..10)
    CP 11
    RET NC
    LD L, A                         ; Target Y

    ; Target Tile Index = TargetY * 11 + TargetX
    PUSH HL
    LD A, L                         ; Target Y
    LD D, 0
    LD E, 11
    LD H, 0
    LD L, A
    CALL MATH_MUL_HL_DE
    POP AF                          ; A = Target X
    PUSH AF
    LD D, 0
    LD E, A
    ADD HL, DE                      ; HL = Index in RAM_CURRENT_FLOOR
    LD DE, RAM_CURRENT_FLOOR
    ADD HL, DE
    LD A, (HL)                      ; A = Target Tile ID
    POP BC                          ; B = Target Y, C = Target X
    
    ; Process interaction with Target Tile ID in A at (C = TargetX, B = TargetY)
    CALL PROCESS_TILE_INTERACTION
    RET

; --- Process Tile Interaction (A = Tile ID, C = TargetX, B = TargetY) ---
PROCESS_TILE_INTERACTION:
    ; 1. Floor Tile ($08, $09) -> Move Player
    CP $08
    JR Z, .do_walk
    CP $09
    JR Z, .do_walk
    
    ; 2. Wall Tile ($06, $07) -> Block
    CP $06
    RET Z
    CP $07
    RET Z

    ; 3. Yellow Door ($01)
    CP $01
    JR Z, .handle_yellow_door
    
    ; 4. Blue Door ($02)
    CP $02
    JR Z, .handle_blue_door

    ; 5. Red Door ($03)
    CP $03
    JR Z, .handle_red_door

    ; 6. Yellow Key ($29)
    CP $29
    JR Z, .handle_yellow_key
    
    ; 7. Blue Key ($30)
    CP $30
    JR Z, .handle_blue_key

    ; 8. Red Key ($31)
    CP $31
    JR Z, .handle_red_key

    ; 9. Red Potion ($32: HP+200)
    CP $32
    JR Z, .handle_red_potion

    ; 10. Blue Potion ($33: HP+500)
    CP $33
    JR Z, .handle_blue_potion

    ; 11. Red Gem ($34: ATK+3)
    CP $34
    JR Z, .handle_red_gem

    ; 12. Blue Gem ($35: DEF+3)
    CP $35
    JR Z, .handle_blue_gem

    ; 13. Knight Sword ($19: ATK+10)
    CP $19
    JR Z, .handle_knight_sword

    ; 14. Knight Shield ($20: DEF+10)
    CP $20
    JR Z, .handle_knight_shield

    ; 15. Holy Sword ($21: ATK+40)
    CP $21
    JR Z, .handle_holy_sword

    ; 16. Holy Shield ($22: DEF+40)
    CP $22
    JR Z, .handle_holy_shield

    ; 17. Stairs Up ($11)
    CP $11
    JR Z, .handle_stairs_up

    ; 18. Stairs Down ($10)
    CP $10
    JR Z, .handle_stairs_down

    ; 19. Monster Tiles ($61..$9B, $89..$9B)
    ; Check if it is a monster
    CALL EXECUTE_BATTLE
    OR A
    RET Z                           ; Cannot defeat monster -> Stay in place
    
    ; Monster Defeated! Clear tile, grant rewards, and move player
    JR .clear_tile_and_walk

.handle_yellow_door:
    LD A, (RAM_PLAYER_STATE + 12)   ; Yellow Keys
    OR A
    RET Z                           ; No keys
    DEC A
    LD (RAM_PLAYER_STATE + 12), A
    JR .clear_tile_and_walk

.handle_blue_door:
    LD A, (RAM_PLAYER_STATE + 13)   ; Blue Keys
    OR A
    RET Z
    DEC A
    LD (RAM_PLAYER_STATE + 13), A
    JR .clear_tile_and_walk

.handle_red_door:
    LD A, (RAM_PLAYER_STATE + 14)   ; Red Keys
    OR A
    RET Z
    DEC A
    LD (RAM_PLAYER_STATE + 14), A
    JR .clear_tile_and_walk

.handle_yellow_key:
    LD A, (RAM_PLAYER_STATE + 12)
    INC A
    LD (RAM_PLAYER_STATE + 12), A
    JR .clear_tile_and_walk

.handle_blue_key:
    LD A, (RAM_PLAYER_STATE + 13)
    INC A
    LD (RAM_PLAYER_STATE + 13), A
    JR .clear_tile_and_walk

.handle_red_key:
    LD A, (RAM_PLAYER_STATE + 14)
    INC A
    LD (RAM_PLAYER_STATE + 14), A
    JR .clear_tile_and_walk

.handle_red_potion:
    ; HP += 200 (32-bit addition)
    LD HL, (RAM_PLAYER_STATE)
    LD DE, 200
    ADD HL, DE
    LD (RAM_PLAYER_STATE), HL
    JR .clear_tile_and_walk

.handle_blue_potion:
    ; HP += 500
    LD HL, (RAM_PLAYER_STATE)
    LD DE, 500
    ADD HL, DE
    LD (RAM_PLAYER_STATE), HL
    JR .clear_tile_and_walk

.handle_red_gem:
    ; ATK += 3
    LD HL, (RAM_PLAYER_STATE + 4)
    LD DE, 3
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 4), HL
    JR .clear_tile_and_walk

.handle_blue_gem:
    ; DEF += 3
    LD HL, (RAM_PLAYER_STATE + 6)
    LD DE, 3
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 6), HL
    JR .clear_tile_and_walk

.handle_knight_sword:
    ; ATK += 10
    LD HL, (RAM_PLAYER_STATE + 4)
    LD DE, 10
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 4), HL
    JR .clear_tile_and_walk

.handle_knight_shield:
    ; DEF += 10
    LD HL, (RAM_PLAYER_STATE + 6)
    LD DE, 10
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 6), HL
    JR .clear_tile_and_walk

.handle_holy_sword:
    ; ATK += 40
    LD HL, (RAM_PLAYER_STATE + 4)
    LD DE, 40
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 4), HL
    JR .clear_tile_and_walk

.handle_holy_shield:
    ; DEF += 40
    LD HL, (RAM_PLAYER_STATE + 6)
    LD DE, 40
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 6), HL
    JR .clear_tile_and_walk

.handle_stairs_up:
    LD A, (RAM_PLAYER_STATE + 15)   ; Current floor
    INC A
    CP 51
    RET NC
    CALL LOAD_FLOOR
    RET

.handle_stairs_down:
    LD A, (RAM_PLAYER_STATE + 15)
    OR A
    RET Z
    DEC A
    CALL LOAD_FLOOR
    RET

.clear_tile_and_walk:
    ; Mark progress in 880-byte flags
    CALL MARK_TILE_CLEARED
    
    ; Replace tile in RAM_CURRENT_FLOOR with Floor ($08)
    PUSH BC
    LD A, B
    LD H, 0
    LD L, A
    LD DE, 11
    CALL MATH_MUL_HL_DE
    POP BC
    PUSH BC
    LD D, 0
    LD E, C
    ADD HL, DE
    LD DE, RAM_CURRENT_FLOOR
    ADD HL, DE
    LD (HL), $08                    ; Replace with Floor
    
    ; Redraw single tile on screen
    LD A, $08
    CALL RENDER_TILE_AT_GRID
    POP BC

.do_walk:
    ; Update Player Pos: PosX = C, PosY = B
    LD A, C
    LD (RAM_PLAYER_STATE + 16), A
    LD A, B
    LD (RAM_PLAYER_STATE + 17), A
    RET
