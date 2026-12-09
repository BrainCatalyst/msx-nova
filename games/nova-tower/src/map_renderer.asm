; ==============================================================================
; Map Renderer Engine for MSX SCREEN 2 (11x11 Grid / 16x16 Tiles)
; ==============================================================================

; --- Render Full Current Floor (11x11 = 121 Tiles) ---
; Reads RAM_CURRENT_FLOOR and draws 22x22 characters on left side of screen
RENDER_FULL_MAP:
    LD IX, RAM_CURRENT_FLOOR
    LD B, 0                 ; Tile Y: 0..10
.row_loop:
    LD C, 0                 ; Tile X: 0..10
.col_loop:
    PUSH BC
    ; Tile Index = Y * 11 + X
    LD A, B
    LD H, 0
    LD L, A
    LD D, 0
    LD E, 11
    ; HL = Y * 11
    CALL MATH_MUL_HL_DE
    LD D, 0
    LD E, C
    ADD HL, DE              ; HL = offset in RAM_CURRENT_FLOOR
    
    LD DE, RAM_CURRENT_FLOOR
    ADD HL, DE
    LD A, (HL)              ; A = Tile ID
    
    ; Render single 16x16 tile at (C, B)
    CALL RENDER_TILE_AT_GRID
    
    POP BC
    INC C
    LD A, C
    CP 11
    JR C, .col_loop
    INC B
    LD A, B
    CP 11
    JR C, .row_loop
    RET

; --- Render Single Tile at Grid Position (C = TileX 0..10, B = TileY 0..10, A = TileID) ---
RENDER_TILE_AT_GRID:
    PUSH AF
    PUSH BC
    ; Screen Char X = C * 2 (0..20)
    ; Screen Char Y = B * 2 (0..20)
    LD A, C
    ADD A, A
    LD (TILE_DRAW_CHAR_X), A
    LD A, B
    ADD A, A
    LD (TILE_DRAW_CHAR_Y), A
    
    POP BC
    POP AF
    ; Draw 4 sub-characters (TL, TR, BL, BR) to VRAM
    CALL DRAW_TILE_4CHARS
    RET

; --- Helper: Multiply HL = HL * DE ---
MATH_MUL_HL_DE:
    ; Simple 8-bit / 16-bit multiply
    LD B, 11
    LD HL, 0
.mul_loop:
    ADD HL, DE
    DJNZ .mul_loop
    RET

; --- Draw 4 Sub-Characters of Tile A at Screen Pos (X, Y) ---
DRAW_TILE_4CHARS:
    ; Tile ID in A (0..219)
    ; Each tile has 4 characters: ID*4, ID*4+1, ID*4+2, ID*4+3
    ; We write these character indices to VRAM Pattern Name Table at:
    ;   (CharX, CharY)         -> TL = ID*4
    ;   (CharX+1, CharY)       -> TR = ID*4+1
    ;   (CharX, CharY+1)       -> BL = ID*4+2
    ;   (CharX+1, CharY+1)     -> BR = ID*4+3
    
    PUSH AF
    LD A, (TILE_DRAW_CHAR_Y)
    LD H, 0
    LD L, A
    ; Name table offset = CharY * 32 + CharX
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, HL              ; *32
    LD A, (TILE_DRAW_CHAR_X)
    LD E, A
    LD D, 0
    ADD HL, DE              ; HL = Name Table Offset
    LD DE, VRAM_PAT_NAME
    ADD HL, DE              ; HL = VRAM Address
    POP AF
    
    ; Base Char Code = (TileID * 4) & 0xFF
    ADD A, A
    ADD A, A
    LD C, A                 ; C = base char code
    
    ; 1. Top-Left Char
    LD A, C
    CALL VDP_POKE
    
    ; 2. Top-Right Char
    INC HL
    INC C
    LD A, C
    CALL VDP_POKE
    
    ; 3. Bottom-Left Char (HL + 31)
    LD DE, 31
    ADD HL, DE
    INC C
    LD A, C
    CALL VDP_POKE
    
    ; 4. Bottom-Right Char
    INC HL
    INC C
    LD A, C
    CALL VDP_POKE
    RET

TILE_DRAW_CHAR_X: DB 0
TILE_DRAW_CHAR_Y: DB 0
