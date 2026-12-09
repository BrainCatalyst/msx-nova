; ==============================================================================
; Lightweight Event Script Virtual Machine (Bytecode Interpreter)
; ==============================================================================

; --- Bytecode Opcodes ---
; $00: CMD_END
; $01: CMD_SHOW_MSG (str_ptr: DW)
; $02: CMD_SET_TILE (x: DB, y: DB, tile_id: DB)
; $03: CMD_REMOVE_WALLS_EARTHQUAKE
; $04: CMD_ADD_GOLD (amount: DW)
; $05: CMD_ADD_KEYS (yellow: DB, blue: DB, red: DB)
; $06: CMD_OPEN_DOORS_OF_TYPE (door_tile_id: DB)

EVENT_VM_IP: DW 0                   ; Instruction pointer in script

; --- Execute Event Script at HL ---
EVENT_VM_EXECUTE:
    LD (EVENT_VM_IP), HL
.vm_loop:
    LD HL, (EVENT_VM_IP)
    LD A, (HL)                      ; Opcode
    INC HL
    LD (EVENT_VM_IP), HL
    
    OR A                            ; $00 = CMD_END
    RET Z
    
    CP $01
    JR Z, .exec_show_msg
    CP $02
    JR Z, .exec_set_tile
    CP $03
    JR Z, .exec_earthquake
    CP $04
    JR Z, .exec_add_gold
    CP $05
    JR Z, .exec_add_keys
    CP $06
    JR Z, .exec_open_doors
    RET

.exec_show_msg:
    ; Read string pointer
    LD HL, (EVENT_VM_IP)
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD (EVENT_VM_IP), HL
    ; DE points to null-terminated string -> Display in message log
    JR .vm_loop

.exec_set_tile:
    ; Read X, Y, TileID
    LD HL, (EVENT_VM_IP)
    LD C, (HL)                      ; X
    INC HL
    LD B, (HL)                      ; Y
    INC HL
    LD A, (HL)                      ; TileID
    INC HL
    LD (EVENT_VM_IP), HL
    
    ; Replace tile at (C, B) with A
    PUSH AF
    PUSH BC
    CALL RENDER_TILE_AT_GRID
    POP BC
    POP AF
    JR .vm_loop

.exec_earthquake:
    ; Earthquake Scroll: scan current floor and turn all walls ($06, $07) into floor ($08)
    LD HL, RAM_CURRENT_FLOOR
    LD B, 121
.eq_loop:
    LD A, (HL)
    CP $06                          ; Wall
    JR Z, .replace_wall
    CP $07
    JR NZ, .eq_next
.replace_wall:
    LD (HL), $08                    ; Turn into Floor
.eq_next:
    INC HL
    DJNZ .eq_loop
    CALL RENDER_FULL_MAP
    JR .vm_loop

.exec_add_gold:
    LD HL, (EVENT_VM_IP)
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD (EVENT_VM_IP), HL
    LD HL, (RAM_PLAYER_STATE + 8)
    ADD HL, DE
    LD (RAM_PLAYER_STATE + 8), HL
    JR .vm_loop

.exec_add_keys:
    LD HL, (EVENT_VM_IP)
    LD A, (HL)                      ; Yellow
    INC HL
    LD B, (RAM_PLAYER_STATE + 12)
    ADD A, B
    LD (RAM_PLAYER_STATE + 12), A
    
    LD A, (HL)                      ; Blue
    INC HL
    LD B, (RAM_PLAYER_STATE + 13)
    ADD A, B
    LD (RAM_PLAYER_STATE + 13), A
    
    LD A, (HL)                      ; Red
    INC HL
    LD B, (RAM_PLAYER_STATE + 14)
    ADD A, B
    LD (RAM_PLAYER_STATE + 14), A
    
    LD (EVENT_VM_IP), HL
    JR .vm_loop

.exec_open_doors:
    LD HL, (EVENT_VM_IP)
    LD C, (HL)                      ; Door tile ID to open
    INC HL
    LD (EVENT_VM_IP), HL
    
    ; Scan RAM_CURRENT_FLOOR and replace all matching doors with Floor ($08)
    LD HL, RAM_CURRENT_FLOOR
    LD B, 121
.door_loop:
    LD A, (HL)
    CP C
    JR NZ, .door_next
    LD (HL), $08
.door_next:
    INC HL
    DJNZ .door_loop
    CALL RENDER_FULL_MAP
    JR .vm_loop
