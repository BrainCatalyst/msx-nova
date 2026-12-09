; ==============================================================================
; Floor State & 880-byte Progress Manager (16 bytes/floor x 55 floors)
; ==============================================================================

; --- Load Floor (Floor Number in A: 1..50) ---
; Unpacks ROM map for floor into RAM_CURRENT_FLOOR and applies progress bitmask
LOAD_FLOOR:
    PUSH AF
    PUSH BC
    PUSH DE
    PUSH HL
    
    ; Store current floor number in player state
    LD (RAM_PLAYER_STATE + 15), A
    
    ; 1. Calculate ROM Source Address for Floor A (1..50 -> Index 0..49)
    ; Address = MAP_DATA_START + (Floor - 1) * 121
    DEC A                           ; 1..50 -> 0..49
    LD H, 0
    LD L, A
    LD DE, 121
    CALL MATH_MUL_HL_DE             ; HL = (Floor - 1) * 121
    LD DE, MAP_DATA_START
    ADD HL, DE                      ; HL = Source in ROM
    
    ; 2. Copy 121 bytes to RAM_CURRENT_FLOOR
    LD DE, RAM_CURRENT_FLOOR
    LD BC, 121
    LDIR
    
    ; 3. Apply 16-byte Progress Bitmask for Current Floor
    ; Flag offset = (Floor - 1) * 16
    LD A, (RAM_PLAYER_STATE + 15)
    DEC A                           ; 1..50 -> 0..49
    LD H, 0
    LD L, A
    ADD HL, HL                      ; *2
    ADD HL, HL                      ; *4
    ADD HL, HL                      ; *8
    ADD HL, HL                      ; *16
    LD DE, RAM_PROGRESS_FLAGS
    ADD HL, DE                      ; HL = Pointer to 16 bytes flags
    
    ; Iterate 121 tiles (B = 0..120)
    LD DE, RAM_CURRENT_FLOOR
    LD C, 0                         ; Tile index 0..120
.apply_mask_loop:
    ; Bit index = C
    ; Byte index = C / 8, Bit pos = C % 8
    PUSH HL
    LD A, C
    SRL A
    SRL A
    SRL A                           ; A = C / 8 (0..15)
    LD B, 0
    LD C, A
    ADD HL, BC                      ; HL points to byte in flags
    LD A, (HL)
    POP HL
    
    ; Test bit (C % 8)
    PUSH BC
    LD A, C
    AND $07                         ; Bit pos
    LD B, A
    LD A, 1
.shift_loop:
    OR A
    JR Z, .shift_done
    DEC B
    JP M, .shift_done
    RLCA
    JR .shift_loop
.shift_done:
    ; Mask in A. Check if flag bit is set (1 = object collected/defeated/opened)
    ; We need to test against byte in progress flags
    ; (Let us retrieve the flag byte again cleanly)
    PUSH AF                         ; Save bitmask
    LD A, C
    SRL A
    SRL A
    SRL A
    LD B, 0
    LD C, A
    PUSH HL
    ADD HL, BC
    LD A, (HL)                      ; Flag byte
    POP HL
    POP BC                          ; B = bitmask
    AND B
    JR Z, .tile_not_collected
    
    ; Object was cleared! Replace tile with Floor (ID $08)
    ; DE points to current tile in RAM_CURRENT_FLOOR
    LD A, $08                       ; Floor tile ID
    LD (DE), A

.tile_not_collected:
    POP BC                          ; Restore original tile index C
    INC DE                          ; Next tile in RAM
    INC C
    LD A, C
    CP 121
    JR C, .apply_mask_loop

    ; 4. Render the newly loaded floor on SCREEN 2
    CALL RENDER_FULL_MAP

    POP HL
    POP DE
    POP BC
    POP AF
    RET

; --- Mark Tile at (PosX, PosY) as Collected/Cleared in Progress Flags ---
; PosX in C (0..10), PosY in B (0..10)
MARK_TILE_CLEARED:
    PUSH AF
    PUSH BC
    PUSH DE
    PUSH HL
    
    ; Calculate Tile Index = PosY * 11 + PosX (0..120)
    LD A, B
    LD H, 0
    LD L, A
    LD DE, 11
    CALL MATH_MUL_HL_DE
    LD D, 0
    LD E, C
    ADD HL, DE                      ; HL = Tile Index (0..120)
    LD A, L
    LD C, A                         ; C = Tile Index
    
    ; Calculate Flag Byte Address = RAM_PROGRESS_FLAGS + (Floor-1)*16 + (TileIndex / 8)
    LD A, (RAM_PLAYER_STATE + 15)   ; Floor (1..50)
    DEC A                           ; 0..49
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL                      ; HL = (Floor - 1) * 16
    LD DE, RAM_PROGRESS_FLAGS
    ADD HL, DE                      ; HL = Base of floor flags
    
    LD A, C
    SRL A
    SRL A
    SRL A                           ; A = TileIndex / 8
    LD E, A
    LD D, 0
    ADD HL, DE                      ; HL = exact byte address in RAM
    
    ; Generate Bitmask: 1 << (TileIndex % 8)
    LD A, C
    AND $07
    LD B, A
    LD A, 1
.bit_shift:
    DEC B
    JP M, .bit_shift_done
    RLCA
    JR .bit_shift
.bit_shift_done:
    ; Set bit in RAM flag byte
    OR (HL)
    LD (HL), A
    
    POP HL
    POP DE
    POP BC
    POP AF
    RET
