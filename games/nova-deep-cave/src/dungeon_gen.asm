; ============================================================================
; NOVA: BLACK LANTERN - 8x4 Floor Graph, F1+F2 Mix Thick-Wall Maze Generator,
;                       Go-Liberty ("呼吸点") Breathability Check & Repair,
;                       Passable Secret Walls, Interior Locked Doors,
;                       Dummy Rooms, 2.5D Wall Front Faces & 99F Abyss Mode
; ============================================================================

; 16-bit Galois LFSR PRNG (2 steps per call -> zero adjacent-call bit correlation!)
; Returns random byte in A (and 16-bit in HL; preserves DE, BC)
RNG_NEXT:
        PUSH DE
        PUSH BC
        LD HL, (RNG_SEED)
        LD A, H
        OR L
        JR NZ, .RNG_OK
        LD HL, 0xACE1
.RNG_OK:
        LD B, 2
.RNG_LP:
        SRL H
        RR L
        JR NC, .NO_XOR
        LD A, H
        XOR 0xB4
        LD H, A
.NO_XOR:
        DJNZ .RNG_LP
        LD (RNG_SEED), HL
        LD A, L
        XOR H
        POP BC
        POP DE
        RET

; ============================================================================
; 4F CRYPT MODE: Generate 8x4 Room Graph (16..25 rooms, guaranteed solvable)
; ============================================================================
GEN_FLOOR:
        ; Clear FLOOR_GRAPH (32 rooms x 8B = 256B)
        LD HL, FLOOR_GRAPH
        LD DE, FLOOR_GRAPH + 1
        LD BC, 255
        LD (HL), 0
        LDIR

        ; Reset Altar Stock: [2, 2, 2, 1, 1]
        LD HL, ALTAR_STOCK
        LD (HL), 2
        INC HL
        LD (HL), 2
        INC HL
        LD (HL), 2
        INC HL
        LD (HL), 1
        INC HL
        LD (HL), 1

        ; Pick random START room (0..31 in 8x4 grid)
        CALL RNG_NEXT
        AND 0x1F
        LD (P_ROOM), A
        LD (GEN_LIST), A
        LD A, 1
        LD (GEN_COUNT), A

        ; Mark START room type & visited & cleared & random seed
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_START
        INC HL
        LD (HL), 0x03 ; visited + cleared
        INC HL
        CALL RNG_NEXT
        LD (HL), A
        INC HL
        LD (HL), 0
        INC HL
        CALL RNG_NEXT
        LD (HL), A

        ; Target room count = 16 + P_FLOOR*3 (16, 19, 22, 25)
        LD A, (P_FLOOR)
        LD B, A
        ADD A, A
        ADD A, B
        ADD A, 16
        LD (TEMP_D), A

.GROW_LOOP:
        LD A, (GEN_COUNT)
        LD B, A
        LD A, (TEMP_D)
        CP B
        JP Z, .GROW_DONE
        JP C, .GROW_DONE

        CALL RNG_NEXT
        LD C, A
        LD A, (GEN_COUNT)
        LD B, A
        LD A, C
.MOD_LP:
        CP B
        JR C, .MOD_OK
        SUB B
        JR .MOD_LP
.MOD_OK:
        LD E, A
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A

        CALL RNG_NEXT
        AND 0x03
        LD (TEMP_B), A
        LD B, 4 ; try all 4 directions from this room so we never stall!
.TRY_4DIRS:
        PUSH BC
        LD A, (TEMP_B)
        CALL TRY_STEP_ROOM
        JR NC, .NEXT_DIR

        LD (TEMP_C), A
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        OR A
        JR Z, .FOUND_DIR
.NEXT_DIR:
        LD A, (TEMP_B)
        INC A
        AND 0x03
        LD (TEMP_B), A
        POP BC
        DJNZ .TRY_4DIRS
        JR .GROW_LOOP
.FOUND_DIR:
        POP BC

        CALL CONNECT_ROOMS

        LD A, (TEMP_C)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_NORMAL
        INC HL
        LD (HL), 0
        INC HL
        CALL RNG_NEXT
        AND 0x07
        LD (HL), A
        INC HL
        LD (HL), 0
        INC HL
        CALL RNG_NEXT
        LD (HL), A ; unique room_seed

        LD A, (GEN_COUNT)
        LD E, A
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (TEMP_C)
        LD (HL), A
        LD HL, GEN_COUNT
        INC (HL)
        JP .GROW_LOOP

.GROW_DONE:
        ; Last room -> EXIT (Mid-Boss on B1F-B3F, Final Boss on B4F)
        LD A, (GEN_COUNT)
        DEC A
        LD E, A
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_EXIT

        LD A, (TEMP_A)
        CALL LOCK_ROOM_ENTRANCE

        ; Second-to-last -> VAULT
        LD A, (GEN_COUNT)
        SUB 2
        LD E, A
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_VAULT

        ; Guaranteed reachable Key rooms & Altar
        LD A, (GEN_LIST + 1)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_KEY

        LD A, (GEN_LIST + 2)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_KEY

        LD A, (GEN_LIST + 3)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_ALTAR

        LD A, (GEN_LIST + 5)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_KEY

        ; On B4F, place BOSS_KEY in room 4
        LD A, (P_FLOOR)
        CP 3
        JR NZ, .GEN_FINISH
        LD A, (GEN_LIST + 4)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD (HL), RT_BOSSKEY

.GEN_FINISH:
        ; Add 3-4 floor loops & assign 1 (B1-B2) or 2 (B3-B4) Split Rooms (A/B divided chambers!)
        CALL ADD_FLOOR_LOOPS
        CALL ASSIGN_SPLIT_ROOMS
        LD A, DOOR_X
        LD (P_X), A
        LD A, DOOR_Y
        LD (P_Y), A
        XOR A
        LD (P_DIR), A
        RET

TRY_STEP_ROOM:
        LD B, A
        LD A, (TEMP_A)
        CP 32
        JR NC, .INVALID
        LD C, A
        LD A, B
        CP 0
        JR NZ, .CHK_S
        LD A, C
        CP 8
        JR C, .INVALID
        SUB 8
        SCF
        RET
.CHK_S:
        CP 1
        JR NZ, .CHK_W
        LD A, C
        CP 24
        JR NC, .INVALID
        ADD A, 8
        SCF
        RET
.CHK_W:
        CP 2
        JR NZ, .CHK_E
        LD A, C
        AND 0x07
        JR Z, .INVALID
        LD A, C
        DEC A
        SCF
        RET
.CHK_E:
        LD A, C
        AND 0x07
        CP 7
        JR Z, .INVALID
        LD A, C
        INC A
        SCF
        RET
.INVALID:
        OR A
        RET

CONNECT_ROOMS:
        LD A, (TEMP_B)
        CP 0
        JR NZ, .CS
        LD D, BIT_N
        LD E, BIT_S
        JR .DO_CON
.CS:
        CP 1
        JR NZ, .CW
        LD D, BIT_S
        LD E, BIT_N
        JR .DO_CON
.CW:
        CP 2
        JR NZ, .CE
        LD D, BIT_W
        LD E, BIT_E
        JR .DO_CON
.CE:
        LD D, BIT_E
        LD E, BIT_W
.DO_CON:
        LD A, (TEMP_A)
        CALL GET_ROOM_PTR
        LD A, (HL)
        OR D
        LD (HL), A
        LD A, (TEMP_C)
        CALL GET_ROOM_PTR
        LD A, (HL)
        OR E
        LD (HL), A
        RET

LOCK_ROOM_ENTRANCE:
        LD (TEMP_A), A
        CALL GET_ROOM_PTR
        LD B, (HL)
        BIT 0, B
        JR Z, .L_S
        LD A, (TEMP_A)
        SUB 8
        LD C, BIT_S
        CALL SET_ROOM_LOCK
.L_S:
        BIT 1, B
        JR Z, .L_W
        LD A, (TEMP_A)
        ADD A, 8
        LD C, BIT_N
        CALL SET_ROOM_LOCK
.L_W:
        BIT 2, B
        JR Z, .L_E
        LD A, (TEMP_A)
        DEC A
        LD C, BIT_E
        CALL SET_ROOM_LOCK
.L_E:
        BIT 3, B
        RET Z
        LD A, (TEMP_A)
        INC A
        LD C, BIT_W
        CALL SET_ROOM_LOCK
        RET

SET_ROOM_LOCK:
        PUSH BC
        CALL GET_ROOM_PTR
        INC HL
        LD A, (P_FLOOR)
        CP 3
        JR NZ, .DO_LOCK
        INC HL
.DO_LOCK:
        LD A, (HL)
        OR C
        LD (HL), A
        POP BC
        RET

; ============================================================================
; F1+F2 MIX THICK-WALL MAZE + GO-LIBERTY ("呼吸点") GENERATOR
; Shared by BOTH 4F CRYPT rooms and 99F ABYSS single-screen floors!
;   1. Fill 21x19 grid with solid T_WALL
;   2. Coarse 7x6 node grid (stride 3 -> natural 2-tile-thick stone walls!)
;   3. Randomized DFS carving ~35/42 nodes with mixed 1-tile & 2-tile lanes
;   4. Carve 5 extra loops (some bridged by passable Secret Walls T_CRACK!)
;   5. F1/F2 Mix: widen 0..3 junctions into 3x3 small alcoves (F1=0-1, F2=2-3)
;   6. Carve 2 isolated pockets at unvisited nodes -> Go-Liberty check decides:
;      connect via T_DOOR_KEY / T_CRACK / T_FLOOR, or leave as Dummy Room!
;   7. Guarantee 4F doorways connect cleanly to breathing maze
;   8. Apply 2.5D south-facing wall face auto-tiling (T_WALL_FACE)
; ============================================================================
MAZE_XS: DB 1, 4, 7, 10, 13, 16, 18
MAZE_YS: DB 1, 4, 7, 10, 13, 16

; Convert node index A (0..41) -> B=nx (0..6), C=ny (0..5), D=grid_x, E=grid_y
NODE_TO_XY:
        LD C, 0
.N2X_DIV:
        CP 7
        JR C, .N2X_OK
        SUB 7
        INC C
        JR .N2X_DIV
.N2X_OK:
        LD B, A ; B = nx, C = ny
        PUSH BC
        LD E, B
        LD D, 0
        LD HL, MAZE_XS
        ADD HL, DE
        LD D, (HL) ; D = grid_x
        LD A, C
        LD E, A
        LD A, 0
        LD HL, MAZE_YS
        PUSH DE
        LD D, 0
        ADD HL, DE
        LD A, (HL) ; A = grid_y
        POP DE
        LD E, A    ; E = grid_y
        POP BC
        RET

; Input: B = doors_mask (0 in 99F mode), C = room_seed
CARVE_THICK_MAZE:
        LD A, B
        LD (MAZE_DOORS), A

        ; Save global RNG_SEED and reseed deterministically in 4F mode
        LD HL, (RNG_SEED)
        PUSH HL
        LD A, (GAME_MODE)
        OR A
        JR NZ, .CTM_NO_RESEED
        LD L, C
        LD A, (P_FLOOR)
        ADD A, 0x37
        XOR C
        LD H, A
        LD (RNG_SEED), HL
.CTM_NO_RESEED:

        ; 1. Fill ROOM_GRID with solid T_WALL
        LD HL, ROOM_GRID
        LD DE, ROOM_GRID + 1
        LD BC, PF_SIZE - 1
        LD (HL), T_WALL
        LDIR

        ; 2. Clear MAZE_VIS (42 bytes)
        LD HL, MAZE_VIS
        LD DE, MAZE_VIS + 1
        LD BC, 41
        LD (HL), 0
        LDIR

        ; 3. Seed DFS at central node 24 (nx=3, ny=3 -> x=10, y=10)
        ;    In 99F normal floors, pick a random start node 0..41!
        LD A, (GAME_MODE)
        OR A
        JR Z, .CTM_CENTER_START
        CALL RNG_NEXT
.CTM_MOD42:
        CP 42
        JR C, .CTM_GOT_START
        SUB 42
        JR .CTM_MOD42
.CTM_CENTER_START:
        LD A, 24
.CTM_GOT_START:
        LD (MAZE_STACK), A
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD (HL), 1
        ; Record start grid coords for Go-Liberty BFS anchor
        CALL NODE_TO_XY
        LD A, D
        LD (MAZE_START_X), A
        LD A, E
        LD (MAZE_START_Y), A
        ; Carve start node tile
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR

        LD A, 1
        LD (MAZE_SP), A
        ; Pick Macro Silhouette Archetype (0..3) so every stage feels structurally distinct!
        CALL RNG_NEXT
        AND 0x03
        LD (GEN_DIST), A ; store archetype (0=Maze, 1=GrandHall+Maze, 2=OuterRing, 3=HeavyWallZigzag)
        CP 0
        LD B, 34
        JR Z, .ARCH_TSET
        CP 1
        LD B, 26
        JR Z, .ARCH_TSET
        CP 2
        LD B, 24
        JR Z, .ARCH_TSET
        LD B, 22
.ARCH_TSET:
        LD A, B
        LD (GEN_DIST + 1), A ; DFS node target

        LD A, 1
        LD (TEMP_D), A ; vis_cnt = 1

        ; 4. Randomized DFS loop (coarse 7x6 maze)
.DFS_LP:
        LD A, (MAZE_SP)
        OR A
        JP Z, .DFS_DONE
        LD A, (GEN_DIST + 1)
        LD B, A
        LD A, (TEMP_D)
        CP B
        JP NC, .DFS_DONE

        ; Peek top of MAZE_STACK -> cur_node
        LD A, (MAZE_SP)
        DEC A
        LD E, A
        LD D, 0
        LD HL, MAZE_STACK
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A ; cur_node

        ; Pick random starting direction 0..3 and try all 4 directions
        CALL RNG_NEXT
        AND 0x03
        LD (TEMP_B), A ; dir
        LD B, 4        ; tries
.DFS_TRY_DIR:
        PUSH BC
        LD A, (TEMP_A)
        CALL NODE_TO_XY ; B=nx, C=ny
        LD A, (TEMP_B)
        CP 0
        JR NZ, .DT_D
        ; Up: ny > 0 -> node - 7
        LD A, C
        OR A
        JR Z, .DT_NEXT
        LD A, (TEMP_A)
        SUB 7
        JR .DT_CHK_VIS
.DT_D:
        CP 1
        JR NZ, .DT_L
        ; Down: ny < 5 -> node + 7
        LD A, C
        CP 5
        JR NC, .DT_NEXT
        LD A, (TEMP_A)
        ADD A, 7
        JR .DT_CHK_VIS
.DT_L:
        CP 2
        JR NZ, .DT_R
        ; Left: nx > 0 -> node - 1
        LD A, B
        OR A
        JR Z, .DT_NEXT
        LD A, (TEMP_A)
        DEC A
        JR .DT_CHK_VIS
.DT_R:
        ; Right: nx < 6 -> node + 1
        LD A, B
        CP 6
        JR NC, .DT_NEXT
        LD A, (TEMP_A)
        INC A
.DT_CHK_VIS:
        LD (TEMP_C), A ; next_node
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JR Z, .DT_FOUND
.DT_NEXT:
        LD A, (TEMP_B)
        INC A
        AND 0x03
        LD (TEMP_B), A
        POP BC
        DJNZ .DFS_TRY_DIR
        ; No unvisited neighbor -> pop stack
        LD HL, MAZE_SP
        DEC (HL)
        JP .DFS_LP

.DT_FOUND:
        POP BC ; discard dir try counter
        ; Mark next_node visited
        LD A, (TEMP_C)
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD (HL), 1
        ; Push next_node onto MAZE_STACK
        LD A, (MAZE_SP)
        LD E, A
        LD D, 0
        LD HL, MAZE_STACK
        ADD HL, DE
        LD A, (TEMP_C)
        LD (HL), A
        LD HL, MAZE_SP
        INC (HL)
        LD HL, TEMP_D
        INC (HL)

        ; Carve corridor between cur_node (TEMP_A) and next_node (TEMP_C)
        ; Mix 1-tile and 2-tile width (~43% wide)
        CALL RNG_NEXT
        AND 0x07
        CP 3
        LD A, 0
        JR NC, .DFS_WSET
        LD A, 1 ; wide!
.DFS_WSET:
        CALL CARVE_NODE_EDGE
        JP .DFS_LP

.DFS_DONE:
        ; 5. Carve 5 extra loop connections (with ~38% becoming passable Secret Wall T_CRACK!)
        LD B, 5
.LOOP_LP:
        PUSH BC
        CALL RNG_NEXT
.LP_M35:
        CP 35
        JR C, .LP_N_OK
        SUB 35
        JR .LP_M35
.LP_N_OK:
        ; Check node is visited
        LD (TEMP_A), A
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JR Z, .LP_SKIP
        ; Try right (+1 if nx < 6) or down (+7 if ny < 5)
        LD A, (TEMP_A)
        CALL NODE_TO_XY ; B=nx, C=ny
        CALL RNG_NEXT
        BIT 0, A
        JR Z, .LP_TRY_DN
        LD A, B
        CP 6
        JR NC, .LP_TRY_DN
        LD A, (TEMP_A)
        INC A
        JR .LP_CHK2
.LP_TRY_DN:
        LD A, C
        CP 5
        JR NC, .LP_SKIP
        LD A, (TEMP_A)
        ADD A, 7
.LP_CHK2:
        LD (TEMP_C), A
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JR Z, .LP_SKIP
        ; Carve edge (narrow), then 38% chance turn middle tile into passable Secret Wall T_CRACK!
        XOR A
        CALL CARVE_NODE_EDGE
        CALL RNG_NEXT
        AND 0x07
        CP 3
        JR NC, .LP_SKIP
        CALL PLACE_MID_SECRET
.LP_SKIP:
        POP BC
        DJNZ .LOOP_LP

        ; 6. F1 + F2 MIX: Widen 0..3 random visited nodes into 3x3 small alcoves!
        ;    (0-1 = F1 Classic Maze feel, 2-3 = F2 Small Alcoves feel)
        CALL RNG_NEXT
        AND 0x03 ; 0..3 alcoves
        OR A
        JR Z, .NO_ALCOVES
        LD B, A
.ALC_LP:
        PUSH BC
        CALL RNG_NEXT
.ALC_M42:
        CP 42
        JR C, .ALC_OK
        SUB 42
        JR .ALC_M42
.ALC_OK:
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JR Z, .ALC_NX
        LD A, E
        CALL NODE_TO_XY ; D=x, E=y
        ; Clamp to interior 2..18, 2..16 so 3x3 stays inside perimeter
        LD A, D
        CP 2
        JR NC, .AX1
        LD D, 2
.AX1:
        CP 19
        JR C, .AX2
        LD D, 18
.AX2:
        LD A, E
        CP 2
        JR NC, .AY1
        LD E, 2
.AY1:
        CP 17
        JR C, .AY2
        LD E, 16
.AY2:
        DEC D
        DEC E
        CALL CLEAR_3X3_AT
.ALC_NX:
        POP BC
        DJNZ .ALC_LP
.NO_ALCOVES:
        ; 6b. Apply Macro Silhouette Archetype (Type 1: Grand Hall + Pillars, Type 2: Outer Ring!)
        LD A, (GEN_DIST)
        CP 1
        JR Z, .ARCH_HALL
        CP 2
        JR Z, .ARCH_RING
        JP .ARCH_DONE

.ARCH_HALL:
        ; Carve a dramatic 8x7 Grand Hall in one of 4 quadrants + 2 decorative pillars!
        CALL RNG_NEXT
        AND 0x03
        CP 0
        JR Z, .AH_TL
        CP 1
        JR Z, .AH_TR
        CP 2
        JR Z, .AH_BL
        LD D, 11 ; BR: x=11..18, y=10..16
        LD E, 10
        JR .AH_CARVE
.AH_TL:
        LD D, 2  ; TL: x=2..9, y=2..8
        LD E, 2
        JR .AH_CARVE
.AH_TR:
        LD D, 11 ; TR: x=11..18, y=2..8
        LD E, 2
        JR .AH_CARVE
.AH_BL:
        LD D, 2  ; BL: x=2..9, y=10..16
        LD E, 10
.AH_CARVE:
        PUSH DE
        LD B, 7 ; height 7
.AH_Y:
        PUSH BC
        PUSH DE
        LD B, 8 ; width 8
.AH_X:
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        DJNZ .AH_X
        POP DE
        INC E
        POP BC
        DJNZ .AH_Y
        POP DE
        ; Add 2 symmetric pillars inside the Grand Hall (offset +2,+2 and +5,+4)
        INC D
        INC D
        INC E
        INC E
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR
        INC D
        INC D
        INC D
        INC E
        INC E
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR
        JP .ARCH_DONE

.ARCH_RING:
        ; Carve outer ring perimeter corridors (y=2, y=16, x=2, x=18) for cloister loop feel!
        LD D, 2
        LD E, 2
        LD H, 18
        LD L, 2
        CALL CARVE_CORRIDOR
        LD D, 2
        LD E, 16
        LD H, 18
        LD L, 16
        CALL CARVE_CORRIDOR
        LD D, 2
        LD E, 2
        LD H, 2
        LD L, 16
        CALL CARVE_CORRIDOR
        LD D, 18
        LD E, 2
        LD H, 18
        LD L, 16
        CALL CARVE_CORRIDOR

.ARCH_DONE:
        ; 7. Carve up to 2 isolated 2x2 pockets at unvisited nodes -> Go-Liberty Repair!
        LD B, 42
        LD C, 0  ; node index
        LD A, 2
        LD (TEMP_D), A ; max 2 pockets
.PKT_LP:
        LD A, (TEMP_D)
        OR A
        JR Z, .PKT_DONE
        PUSH BC
        LD E, C
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JR NZ, .PKT_NX
        ; Carve 2x2 pocket at node C
        LD A, C
        CALL NODE_TO_XY ; D=x, E=y
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        LD A, D
        CP 20
        JR NC, .PKT_Y2
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
.PKT_Y2:
        DEC D
        INC E
        LD A, E
        CP 18
        JR NC, .PKT_DEC
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        LD A, D
        CP 20
        JR NC, .PKT_DEC
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
.PKT_DEC:
        LD HL, TEMP_D
        DEC (HL)
.PKT_NX:
        POP BC
        INC C
        DJNZ .PKT_LP
.PKT_DONE:

        ; 8. In 4F mode, clear center 3x3 (9..11, 8..10) & connect active N/S/W/E doorways!
        LD A, (GAME_MODE)
        OR A
        JR NZ, .CTM_BREATH_REPAIR
        LD D, 9
        LD E, 8
        CALL CLEAR_3X3_AT
        ; Connect center (10,9) to node 24 (10,10) -> guaranteed linked to DFS!
        LD A, T_FLOOR
        LD (ROOM_GRID + 10*PF_W + 10), A
        LD A, 10
        LD (MAZE_START_X), A
        LD A, 9
        LD (MAZE_START_Y), A

        LD A, (MAZE_DOORS)
        LD B, A
        BIT 0, B ; North (10,1) -> (10,4)
        JR Z, .CD_S
        LD D, 10
        LD E, 1
        LD H, 10
        LD L, 9
        CALL CARVE_CORRIDOR
.CD_S:
        BIT 1, B ; South (10,17) -> (10,9)
        JR Z, .CD_W
        LD D, 10
        LD E, 17
        LD H, 10
        LD L, 9
        CALL CARVE_CORRIDOR
.CD_W:
        BIT 2, B ; West (1,9) -> (10,9)
        JR Z, .CD_E
        LD D, 1
        LD E, 9
        LD H, 10
        LD L, 9
        CALL CARVE_CORRIDOR
.CD_E:
        BIT 3, B ; East (19,9) -> (10,9)
        JR Z, .CTM_BREATH_REPAIR
        LD D, 19
        LD E, 9
        LD H, 10
        LD L, 9
        CALL CARVE_CORRIDOR

.CTM_BREATH_REPAIR:
        ; 9. GO-LIBERTY ("呼吸点") CHECK & REPAIR!
        ;    Run BFS from (MAZE_START_X, MAZE_START_Y) with Floor + Secret + LockedDoor breathing.
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS

        ; Inspect unvisited 2x2 pockets: if not breathing (REACH_MAP==0), either:
        ;   - 35% chance: keep as Dummy Room (never holds key items / stairs / enemies!)
        ;   - 65% chance: bridge to an adjacent breathing node via T_DOOR_KEY, T_CRACK, or T_FLOOR!
        LD B, 42
        LD C, 0
.REP_LP:
        PUSH BC
        LD E, C
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD A, (HL)
        OR A
        JP NZ, .REP_NX
        ; Check if node C was carved (T_FLOOR) and is currently non-breathing (REACH_MAP == 0)
        LD A, C
        CALL NODE_TO_XY ; D=x, E=y, B=nx, C=ny
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_FLOOR
        JP NZ, .REP_NX
        LD A, H
        ADD A, 0x08
        LD H, A
        LD A, (HL)
        OR A
        JP NZ, .REP_NX ; already breathing!

        ; Dead-area policy (Option 3, reward-leaning balance):
        ;   25% (<64)    : leave disconnected -> pruned into solid wall block!
        ;   25% (64..127): open 1 entrance as empty decoy room (torch-drain trap!)
        ;   50% (>=128)  : open 1 entrance as REWARD room (Oil / Potion / Shard / Chest!)
        CALL RNG_NEXT
        CP 64
        JP C, .REP_NX
        LD (GEN_DIST + 2), A ; >=128 means place reward inside pocket!

        ; Bridge node C to an adjacent visited node (try R, L, D, U)
        POP BC
        PUSH BC ; C = node index
        LD A, C
        LD (TEMP_A), A
        CALL NODE_TO_XY ; B=nx, C=ny
        ; Try Right
        LD A, B
        CP 6
        JR NC, .RP_L
        LD A, (TEMP_A)
        INC A
        CALL CHK_NODE_VIS
        JR NZ, .RP_BRIDGE
.RP_L:
        LD A, B
        OR A
        JR Z, .RP_D
        LD A, (TEMP_A)
        DEC A
        CALL CHK_NODE_VIS
        JR NZ, .RP_BRIDGE
.RP_D:
        LD A, C
        CP 5
        JR NC, .RP_U
        LD A, (TEMP_A)
        ADD A, 7
        CALL CHK_NODE_VIS
        JR NZ, .RP_BRIDGE
.RP_U:
        LD A, C
        OR A
        JP Z, .REP_NX
        LD A, (TEMP_A)
        SUB 7
        CALL CHK_NODE_VIS
        JP Z, .REP_NX
.RP_BRIDGE:
        LD (TEMP_C), A
        XOR A
        CALL CARVE_NODE_EDGE
        ; Decide doorway type: if reward room (>=128), 25% Locked Door, 50% Secret Wall, 25% Open!
        ; If decoy empty room (64..127), 50% Secret Wall, 50% Open (never waste player key on empty!)
        LD A, (GEN_DIST + 2)
        CP 128
        JR C, .RP_DECOY_DOOR
        ; Reward room doorway + place guaranteed reward inside pocket (node TEMP_A)!
        CALL RNG_NEXT
        CP 64
        JR C, .RP_PUT_LOCK
        CP 192
        JR NC, .RP_PUT_REWARD
        CALL PLACE_MID_SECRET
        JR .RP_PUT_REWARD
.RP_PUT_LOCK:
        CALL PLACE_MID_LOCK
.RP_PUT_REWARD:
        ; Place Oil / Potion / Shard / Chest inside pocket node (TEMP_A)
        LD A, (TEMP_A)
        CALL NODE_TO_XY ; D=x, E=y
        LD A, E
        CALL GET_GRID_PTR
        PUSH HL
        CALL RNG_NEXT
        POP HL
        AND 0x03
        CP 0
        JR Z, .RPR_OIL
        CP 1
        JR Z, .RPR_POT
        CP 2
        JR Z, .RPR_SHD
        LD (HL), T_CHEST_C
        JP .REP_NX
.RPR_OIL:
        LD (HL), T_OIL
        JP .REP_NX
.RPR_POT:
        LD (HL), T_POTION
        JP .REP_NX
.RPR_SHD:
        LD (HL), T_SHARD
        JP .REP_NX
.RP_DECOY_DOOR:
        CALL RNG_NEXT
        BIT 0, A
        JP Z, .REP_NX
        CALL PLACE_MID_SECRET
.REP_NX:
        POP BC
        INC C
        DEC B
        JP NZ, .REP_LP

        ; 10. Restore global RNG_SEED (4F mode)
        POP HL
        LD A, (GAME_MODE)
        OR A
        JR NZ, .CTM_POST
        LD (RNG_SEED), HL
.CTM_POST:
        ; 11. Final Go-Liberty BFS (with Locked Doors breathing) to record REACH_MAP & farthest tile
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS


        ; Prune any remaining non-breathing dead pockets into solid walls (zero sealed rooms!)
        CALL PRUNE_DEAD_FLOORS
        ; 12. Apply crisp 1px rounded-corner floor-facing edges to all walls (0x80..0x8F)
        CALL APPLY_WALL_AUTOTILE

        ; 13. Scatter sparse 1-bit floor dots & grass on reachable T_FLOOR tiles
        LD B, 10
.CTM_DEC_LP:
        PUSH BC
        CALL PICK_REACHABLE_FLOOR
        PUSH HL
        CALL RNG_NEXT
        POP HL
        AND 0x03
        ADD A, T_DOT1
        LD (HL), A
        POP BC
        DJNZ .CTM_DEC_LP
        RET

; Helper: check MAZE_VIS[A] != 0 (preserves A, BC)
CHK_NODE_VIS:
        PUSH BC
        LD E, A
        LD D, 0
        LD HL, MAZE_VIS
        ADD HL, DE
        LD B, (HL)
        LD A, B
        OR A
        LD A, E
        POP BC
        RET

; Carve corridor between node (TEMP_A) and node (TEMP_C); A=1 for 2-tile wide, 0 for 1-tile
CARVE_NODE_EDGE:
        PUSH AF
        LD A, (TEMP_A)
        CALL NODE_TO_XY ; D=x1, E=y1
        PUSH DE
        LD A, (TEMP_C)
        CALL NODE_TO_XY ; D=x2, E=y2
        LD H, D
        LD L, E
        POP DE ; D=x1, E=y1, H=x2, L=y2
        POP AF
        OR A
        JR Z, .CNE_NARROW
        ; Wide (2-tile): carve main line + parallel offset line (+1 y if horiz, +1 x if vert)
        PUSH DE
        PUSH HL
        CALL CARVE_CORRIDOR
        POP HL
        POP DE
        LD A, E
        CP L
        JR NZ, .CNE_WVERT
        ; Horizontal -> shift y+1 if < 17
        LD A, E
        CP 17
        RET NC
        INC E
        INC L
        JP CARVE_CORRIDOR
.CNE_WVERT:
        ; Vertical -> shift x+1 if < 19
        LD A, D
        CP 19
        RET NC
        INC D
        INC H
        JP CARVE_CORRIDOR
.CNE_NARROW:
        JP CARVE_CORRIDOR

; Put T_CRACK at midpoint between node (TEMP_A) and node (TEMP_C)
PLACE_MID_SECRET:
        LD B, T_CRACK
        JR PLACE_MID_TILE
PLACE_MID_LOCK:
        LD B, T_DOOR_KEY
PLACE_MID_TILE:
        PUSH BC
        LD A, (TEMP_A)
        CALL NODE_TO_XY ; D=x1, E=y1
        PUSH DE
        LD A, (TEMP_C)
        CALL NODE_TO_XY ; D=x2, E=y2
        POP HL ; H=x1, L=y1
        ; mx = (x1 + x2) / 2, my = (y1 + y2) / 2
        LD A, H
        ADD A, D
        SRL A
        LD D, A
        LD A, L
        ADD A, E
        SRL A
        LD E, A
        ; Never overwrite player start or center
        LD A, (MAZE_START_X)
        CP D
        JR NZ, .PMT_WR
        LD A, (MAZE_START_Y)
        CP E
        JR Z, .PMT_ABORT
.PMT_WR:
        LD A, E
        CALL GET_GRID_PTR
        POP BC
        LD (HL), B
        RET
.PMT_ABORT:
        POP BC
        RET

; 2.5D Wall Front Face Auto-Tiler:
; Any T_WALL at (x, y) whose south neighbor (x, y+1) is NOT a wall becomes T_WALL_FACE!
PRUNE_DEAD_FLOORS:
        ; Turn any unreachable (REACH_MAP==0) floor tile into solid T_WALL so zero sealed dead rooms remain!
        LD HL, ROOM_GRID
        LD DE, REACH_MAP
        LD BC, PF_SIZE
.PDF_LP:
        LD A, (HL)
        CP T_FLOOR
        JR NZ, .PDF_NX
        LD A, (DE)
        OR A
        JR NZ, .PDF_NX
        LD (HL), T_WALL
.PDF_NX:
        INC HL
        INC DE
        DEC BC
        LD A, B
        OR C
        JR NZ, .PDF_LP
        RET

APPLY_WALL_AUTOTILE:
        ; For every wall tile (0x80..0x8F) in 21x19 ROOM_GRID, set bits 0..3 (N,S,W,E)
        ; wherever an adjacent in-bounds tile is NOT a wall -> crisp 1px edges!
        LD E, 0 ; y = 0..18
.AWA_Y:
        LD D, 0 ; x = 0..20
.AWA_X:
        LD A, E
        CALL GET_GRID_PTR ; HL = &ROOM_GRID[y*21+x]
        LD A, (HL)
        AND 0xF0
        CP 0x80
        JR NZ, .AWA_NX

        LD C, 0 ; edge mask
        ; North (y > 0): check (HL - 21)
        LD A, E
        OR A
        JR Z, .AWA_S
        PUSH HL
        PUSH DE
        LD DE, PF_W
        OR A
        SBC HL, DE
        LD A, (HL)
        POP DE
        POP HL
        AND 0xF0
        CP 0x80
        JR Z, .AWA_S
        SET 0, C
.AWA_S:
        ; South (y < 18): check (HL + 21)
        LD A, E
        CP PF_H - 1
        JR NC, .AWA_W
        PUSH HL
        PUSH DE
        LD DE, PF_W
        ADD HL, DE
        LD A, (HL)
        POP DE
        POP HL
        AND 0xF0
        CP 0x80
        JR Z, .AWA_W
        SET 1, C
.AWA_W:
        ; West (x > 0): check (HL - 1)
        LD A, D
        OR A
        JR Z, .AWA_E
        DEC HL
        LD A, (HL)
        INC HL
        AND 0xF0
        CP 0x80
        JR Z, .AWA_E
        SET 2, C
.AWA_E:
        ; East (x < 20): check (HL + 1)
        LD A, D
        CP PF_W - 1
        JR NC, .AWA_WR
        INC HL
        LD A, (HL)
        DEC HL
        AND 0xF0
        CP 0x80
        JR Z, .AWA_WR
        SET 3, C
.AWA_WR:
        LD A, 0x80
        OR C
        LD (HL), A
.AWA_NX:
        INC D
        LD A, D
        CP PF_W
        JR C, .AWA_X
        INC E
        LD A, E
        CP PF_H
        JR C, .AWA_Y
        RET

; Clear 3x3 area starting at top-left (D=x, E=y) to T_FLOOR
CLEAR_3X3_AT:
        LD B, 3
.C3_Y:
        PUSH BC
        PUSH DE
        LD B, 3
.C3_X:
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        DJNZ .C3_X
        POP DE
        INC E
        POP BC
        DJNZ .C3_Y
        RET

; ============================================================================
; GO-LIBERTY ("呼吸点") BFS from (MAZE_START_X, MAZE_START_Y)
; Writes distance (1..255, 0=non-breathing) into REACH_MAP (0xCA00).
; Breathable tiles: T_FLOOR, T_DOT1..T_PEBBLE, T_CRACK, and (if MAZE_ALLOW_LOCK!=0) T_DOOR_KEY.
; Also tracks farthest T_FLOOR coordinate in (MAZE_FAR_X, MAZE_FAR_Y)!
; ============================================================================
RUN_GO_BREATH_BFS:
        ; Clear REACH_MAP (399 bytes)
        LD HL, REACH_MAP
        LD DE, REACH_MAP + 1
        LD BC, PF_SIZE - 1
        LD (HL), 0
        LDIR

        LD A, (MAZE_START_X)
        LD D, A
        LD (MAZE_FAR_X), A
        LD A, (MAZE_START_Y)
        LD E, A
        LD (MAZE_FAR_Y), A
        LD A, 1
        LD (MAZE_FAR_D), A

        ; Mark start distance = 1 in REACH_MAP
        LD A, E
        CALL GET_GRID_PTR
        LD A, H
        ADD A, 0x08
        LD H, A
        LD (HL), 1

        ; Enqueue start at BFS_QUEUE[0]
        LD HL, BFS_QUEUE
        LD (HL), D
        INC HL
        LD (HL), E
        XOR A
        LD (TEMP_A), A ; head = 0
        LD A, 1
        LD (TEMP_B), A ; tail = 1

.GBFS_LP:
        LD A, (TEMP_A)
        LD B, A
        LD A, (TEMP_B)
        CP B
        RET Z

        ; Pop (D=x, E=y)
        LD L, B
        LD H, 0
        ADD HL, HL
        LD DE, BFS_QUEUE
        ADD HL, DE
        LD D, (HL)
        INC HL
        LD E, (HL)
        LD HL, TEMP_A
        INC (HL)

        ; Read current distance from REACH_MAP -> TEMP_C (cap at 254 so +1 <= 255)
        LD A, E
        CALL GET_GRID_PTR
        LD A, H
        ADD A, 0x08
        LD H, A
        LD A, (HL)
        CP 254
        JR C, .GBFS_DOK
        LD A, 254
.GBFS_DOK:
        INC A
        LD (TEMP_C), A ; next_dist

        ; Expand 4 cardinal neighbors
        PUSH DE
        DEC E
        CALL .GBFS_TRY
        POP DE
        PUSH DE
        INC E
        CALL .GBFS_TRY
        POP DE
        PUSH DE
        DEC D
        CALL .GBFS_TRY
        POP DE
        INC D
        CALL .GBFS_TRY
        JR .GBFS_LP

.GBFS_TRY:
        ; Interior bounds: 1 <= D <= 19, 1 <= E <= 17
        LD A, D
        CP 1
        RET C
        CP PF_W - 1
        RET NC
        LD A, E
        CP 1
        RET C
        CP PF_H - 1
        RET NC

        ; Check if tile is breathable!
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_FLOOR
        JR Z, .GB_IS_FLOOR
        CP T_DOT1
        JR Z, .GB_IS_FLOOR
        CP T_DOT2
        JR Z, .GB_IS_FLOOR
        CP T_GRASS
        JR Z, .GB_IS_FLOOR
        CP T_PEBBLE
        JR Z, .GB_IS_FLOOR
        CP T_CRACK
        JR Z, .GB_BREATH_NONFLOOR
        CP T_STAIRS
        JR Z, .GB_BREATH_NONFLOOR
        CP T_BRAZ_ON
        JR Z, .GB_BREATH_NONFLOOR
        CP T_BRAZ_OFF
        JR Z, .GB_BREATH_NONFLOOR
        CP T_CHEST_C
        JR Z, .GB_BREATH_NONFLOOR
        CP T_CHEST_O
        JR Z, .GB_BREATH_NONFLOOR
        CP T_KEY
        JR Z, .GB_BREATH_NONFLOOR
        CP T_BOSSKEY
        JR Z, .GB_BREATH_NONFLOOR
        CP T_POTION
        JR Z, .GB_BREATH_NONFLOOR
        CP T_OIL
        JR Z, .GB_BREATH_NONFLOOR
        CP T_SHARD
        JR Z, .GB_BREATH_NONFLOOR
        CP T_DOOR_KEY
        RET NZ
        LD A, (MAZE_ALLOW_LOCK)
        OR A
        RET Z
.GB_BREATH_NONFLOOR:
        LD C, 0 ; not a floor tile for farthest-goal candidate
        JR .GB_CHK_VIS
.GB_IS_FLOOR:
        LD C, 1 ; valid floor tile for farthest-goal candidate
.GB_CHK_VIS:
        LD A, H
        ADD A, 0x08
        LD H, A
        LD A, (HL)
        OR A
        RET NZ ; already visited

        ; Record distance = TEMP_C
        LD A, (TEMP_C)
        LD (HL), A

        ; Update farthest breathing floor tile!
        LD A, C
        OR A
        JR Z, .GB_ENQ
        LD A, (MAZE_FAR_D)
        LD B, A
        LD A, (TEMP_C)
        CP B
        JR C, .GB_ENQ
        LD (MAZE_FAR_D), A
        LD A, D
        LD (MAZE_FAR_X), A
        LD A, E
        LD (MAZE_FAR_Y), A

.GB_ENQ:
        LD A, (TEMP_B)
        LD L, A
        LD H, 0
        ADD HL, HL
        LD BC, BFS_QUEUE
        ADD HL, BC
        LD (HL), D
        INC HL
        LD (HL), E
        LD HL, TEMP_B
        INC (HL)
        RET

; Pick a guaranteed breathing empty T_FLOOR tile (REACH_MAP > 0, never Dummy Room!)
; Returns: D=x, E=y, HL=&ROOM_GRID[y*21+x]
PICK_REACHABLE_FLOOR:
        LD B, 40
.PRF_TRY:
        PUSH BC
        CALL RNG_NEXT
        AND 0x0F
        ADD A, 2 ; x = 2..17
        LD D, A
        CALL RNG_NEXT
        AND 0x0F
        CP 15
        JR C, .PRF_YOK
        SUB 4
.PRF_YOK:
        ADD A, 2 ; y = 2..16
        LD E, A
        ; Avoid start position
        LD A, (MAZE_START_X)
        CP D
        JR NZ, .PRF_CHK
        LD A, (MAZE_START_Y)
        CP E
        JR Z, .PRF_NX
.PRF_CHK:
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_FLOOR
        JR NZ, .PRF_NX
        ; Verify REACH_MAP > 0 (breathing!)
        PUSH HL
        LD A, H
        ADD A, 0x08
        LD H, A
        LD A, (HL)
        POP HL
        OR A
        JR Z, .PRF_NX
        POP BC
        RET
.PRF_NX:
        POP BC
        DJNZ .PRF_TRY
        ; Deterministic fallback: return farthest breathing floor tile!
        LD A, (MAZE_FAR_X)
        LD D, A
        LD A, (MAZE_FAR_Y)
        LD E, A
        CALL GET_GRID_PTR
        RET

; ============================================================================
; 4F CRYPT MODE: Load Room into ROOM_GRID (21x19) & ENEMY_POOL
; ============================================================================

; ============================================================================

; ============================================================================
; 4F FLOOR GRAPH LOOPS + PROVEN-SOLVABLE A/B SPLIT ROOMS
;   - Adds 3-4 cycle edges between adjacent non-EXIT rooms so loops exist.
;   - Picks 1 (B1F-B2F) or 2 (B3F-B4F) rooms on cycles as A/B Split Rooms.
;   - Uses a 32-room BFS verifier (excluding locked doors & split room transit)
;     to GUARANTEE both Side A and Side B are 100% reachable via alternate paths!
; ============================================================================
ADD_FLOOR_LOOPS:
        LD B, 4 ; try to add up to 4 loop connections
.AFL_LP:
        PUSH BC
        LD B, 16 ; up to 16 attempts per loop
.AFL_TRY:
        PUSH BC
        ; Pick random room from GEN_LIST[0..GEN_COUNT-1]
        CALL RNG_NEXT
        LD C, A
        LD A, (GEN_COUNT)
        LD B, A
        LD A, C
.AFL_MOD:
        CP B
        JR C, .AFL_MOK
        SUB B
        JR .AFL_MOD
.AFL_MOK:
        LD E, A
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A
        ; Skip EXIT room (never bypass its locked door!)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        CP RT_EXIT
        JR Z, .AFL_NX

        ; Try random direction 0..3
        CALL RNG_NEXT
        AND 0x03
        LD (TEMP_B), A
        CALL TRY_STEP_ROOM
        JR NC, .AFL_NX
        LD (TEMP_C), A

        ; Neighbor must exist (room_type != 0) and not be RT_EXIT
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        OR A
        JR Z, .AFL_NX
        CP RT_EXIT
        JR Z, .AFL_NX

        ; Check not already connected in direction TEMP_B
        LD A, (TEMP_A)
        CALL GET_ROOM_PTR
        LD C, (HL) ; doors_mask
        LD A, (TEMP_B)
        LD B, 1
        OR A
        JR Z, .AFL_BIT
.AFL_SH:
        SLA B
        DEC A
        JR NZ, .AFL_SH
.AFL_BIT:
        LD A, C
        AND B
        JR NZ, .AFL_NX ; already connected!

        ; Connect the loop edge!
        CALL CONNECT_ROOMS
        POP BC
        JR .AFL_DONE_ONE
.AFL_NX:
        POP BC
        DJNZ .AFL_TRY
.AFL_DONE_ONE:
        POP BC
        DJNZ .AFL_LP
        RET

; Assign 1 (B1F-B2F) or 2 (B3F-B4F) A/B Split Rooms on verified floor cycles!
ASSIGN_SPLIT_ROOMS:
        ; Target count: 1 if P_FLOOR < 2, else 2
        LD A, (P_FLOOR)
        CP 2
        LD A, 1
        JR C, .ASR_CNT
        LD A, 2
.ASR_CNT:
        LD (TEMP_D), A ; remaining split rooms to assign

        ; Scan all rooms in GEN_LIST (prefer KEY/VAULT/BOSSKEY first, then NORMAL)
        LD A, (GEN_COUNT)
        LD B, A
        LD C, 1 ; skip GEN_LIST[0] (RT_START)
.ASR_LP:
        LD A, (TEMP_D)
        OR A
        RET Z
        LD A, C
        LD HL, GEN_COUNT
        CP (HL)
        RET NC

        PUSH BC
        LD E, C
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_A), A ; candidate room ID

        ; Must be RT_NORMAL, RT_KEY, RT_VAULT, or RT_BOSSKEY (never START/ALTAR/EXIT)
        CALL GET_ROOM_PTR
        PUSH HL
        POP IX
        LD A, (IX+3)
        CP RT_START
        JP Z, .ASR_NX
        CP RT_ALTAR
        JP Z, .ASR_NX
        CP RT_EXIT
        JP Z, .ASR_NX
        ; Must have >= 2 doors and no locks on this room
        LD A, (IX+1)
        OR (IX+2)
        JP NZ, .ASR_NX
        LD A, (IX+0)
        CP 3
        JP C, .ASR_NX ; 0,1,2 -> need >= 2 doors (3=N+S, 5=N+W, 6=S+W, etc.)
        CP 4
        JP Z, .ASR_NX
        CP 8
        JP Z, .ASR_NX

        ; Run 32-room BFS from START room (GEN_LIST[0]) treating TEMP_A as impassable
        ; AND ignoring locked doors! Returns in GEN_DIST[0..31] (1=reachable).
        CALL RUN_32ROOM_BFS_BLOCKED

        ; Verify all other non-EXIT rooms are still reachable (removing TEMP_A did not break floor!)
        LD A, (GEN_COUNT)
        LD B, A
        LD E, 0
.ASR_VLP:
        LD D, 0
        LD HL, GEN_LIST
        ADD HL, DE
        LD A, (HL)
        LD HL, TEMP_A
        CP (HL)
        JR Z, .ASR_VNX ; skip blocked room itself
        ; Skip EXIT room (behind locked door)
        PUSH DE
        PUSH AF
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        CP RT_EXIT
        POP HL ; H = room id
        POP DE
        JR Z, .ASR_VNX
        ; Check GEN_DIST[room_id] == 1
        PUSH DE
        LD E, H
        LD D, 0
        LD HL, GEN_DIST
        ADD HL, DE
        LD A, (HL)
        POP DE
        OR A
        JP Z, .ASR_NX ; disconnecting TEMP_A would isolate a room -> abort!
.ASR_VNX:
        INC E
        DJNZ .ASR_VLP

        ; Now check which doors of TEMP_A lead to reachable neighbors -> build mask in D!
        ; bit0=N, bit1=S, bit2=W, bit3=E
        LD D, 0
        LD A, (TEMP_A)
        CALL GET_ROOM_PTR
        LD E, (HL) ; doors_mask
        BIT 0, E
        JR Z, .ASR_CS
        LD A, (TEMP_A)
        SUB 8
        CALL CHK_GENDIST
        JR Z, .ASR_CS
        SET 0, D
.ASR_CS:
        BIT 1, E
        JR Z, .ASR_CW
        LD A, (TEMP_A)
        ADD A, 8
        CALL CHK_GENDIST
        JR Z, .ASR_CW
        SET 1, D
.ASR_CW:
        BIT 2, E
        JR Z, .ASR_CE
        LD A, (TEMP_A)
        DEC A
        CALL CHK_GENDIST
        JR Z, .ASR_CE
        SET 2, D
.ASR_CE:
        BIT 3, E
        JR Z, .ASR_PICK
        LD A, (TEMP_A)
        INC A
        CALL CHK_GENDIST
        JR Z, .ASR_PICK
        SET 3, D

.ASR_PICK:
        ; Pick a split_mode (1=/, 2=\, 3=-, 4=|) that puts at least 1 reachable door in Side A
        ; AND at least 1 reachable door in Side B!
        ; Mode 1 (/): A={N(1),W(4)} mask=0x05, B={S(2),E(8)} mask=0x0A
        LD A, D
        AND 0x05
        JR Z, .ASR_M2
        LD A, D
        AND 0x0A
        JR Z, .ASR_M2
        LD A, 1
        JR .ASR_APPLY
.ASR_M2:
        ; Mode 2 (\): A={N(1),E(8)} mask=0x09, B={S(2),W(4)} mask=0x06
        LD A, D
        AND 0x09
        JR Z, .ASR_M3
        LD A, D
        AND 0x06
        JR Z, .ASR_M3
        LD A, 2
        JR .ASR_APPLY
.ASR_M3:
        ; Mode 3 (-): A={N(1)}, B={S(2)}
        LD A, D
        AND 0x01
        JR Z, .ASR_M4
        LD A, D
        AND 0x02
        JR Z, .ASR_M4
        LD A, 3
        JR .ASR_APPLY
.ASR_M4:
        ; Mode 4 (|): A={W(4)}, B={E(8)}
        LD A, D
        AND 0x04
        JR Z, .ASR_NX
        LD A, D
        AND 0x08
        JR Z, .ASR_NX
        LD A, 4

.ASR_APPLY:
        ; ~35% chance set bit7 (0x80) = subtle passable Secret Wall shortcut on one end of divider!
        LD B, A
        CALL RNG_NEXT
        CP 90
        JR NC, .ASR_WR
        LD A, B
        OR 0x80
        LD B, A
.ASR_WR:
        LD A, (TEMP_A)
        CALL GET_ROOM_PTR
        PUSH HL
        POP IX
        LD (IX+6), B ; store split_mode!
        ; If it was RT_NORMAL, upgrade to RT_VAULT so Side B holds a visible high-value chest!
        LD A, (IX+3)
        CP RT_NORMAL
        JR NZ, .ASR_DEC
        LD (IX+3), RT_VAULT
.ASR_DEC:
        LD HL, TEMP_D
        DEC (HL)

.ASR_NX:
        POP BC
        INC C
        JP .ASR_LP

; Helper: Z=0 if GEN_DIST[A] != 0 (preserves DE)
CHK_GENDIST:
        PUSH DE
        LD E, A
        LD D, 0
        LD HL, GEN_DIST
        ADD HL, DE
        LD A, (HL)
        OR A
        POP DE
        RET

; 32-room BFS from GEN_LIST[0] (START), blocking room (TEMP_A) and locked doors!
; Writes 0/1 to GEN_DIST[0..31], uses GEN_QUEUE[0..31].
RUN_32ROOM_BFS_BLOCKED:
        LD HL, GEN_DIST
        LD DE, GEN_DIST + 1
        LD BC, 31
        LD (HL), 0
        LDIR

        LD A, (GEN_LIST) ; start room
        LD E, A
        LD D, 0
        LD HL, GEN_DIST
        ADD HL, DE
        LD (HL), 1
        LD (GEN_QUEUE), A
        LD B, 0 ; head
        LD C, 1 ; tail

.R32_LP:
        LD A, B
        CP C
        RET Z
        ; Pop room r = GEN_QUEUE[head]
        LD E, B
        LD D, 0
        LD HL, GEN_QUEUE
        ADD HL, DE
        LD A, (HL)
        INC B
        PUSH BC ; save head/tail

        ; Inspect doors & locks of room A
        LD (TEMP_C), A
        CALL GET_ROOM_PTR
        LD D, (HL) ; doors_mask
        INC HL
        LD A, (HL) ; locks_mask
        INC HL
        OR (HL)    ; combined lock mask
        CPL
        AND D      ; E = unlocked doors mask
        LD E, A
        POP BC

        ; North (BIT 0) -> r - 8
        BIT 0, E
        JR Z, .R32_S
        LD A, (TEMP_C)
        SUB 8
        CALL .R32_ENQ
.R32_S:
        BIT 1, E
        JR Z, .R32_W
        LD A, (TEMP_C)
        ADD A, 8
        CALL .R32_ENQ
.R32_W:
        BIT 2, E
        JR Z, .R32_E
        LD A, (TEMP_C)
        DEC A
        CALL .R32_ENQ
.R32_E:
        BIT 3, E
        JR Z, .R32_LP
        LD A, (TEMP_C)
        INC A
        CALL .R32_ENQ
        JR .R32_LP

.R32_ENQ:
        CP 32
        RET NC
        LD HL, TEMP_A
        CP (HL)
        RET Z ; blocked candidate room!
        PUSH DE
        LD E, A
        LD D, 0
        LD HL, GEN_DIST
        ADD HL, DE
        LD A, (HL)
        OR A
        JR NZ, .R32_EDN
        LD (HL), 1
        LD A, E
        LD E, C
        LD D, 0
        LD HL, GEN_QUEUE
        ADD HL, DE
        LD (HL), A
        INC C
.R32_EDN:
        POP DE
        RET

; ============================================================================
; Carve a Complex Labyrinth A/B Split Chamber ("いけそうだけど行けない・彷徨い感")
;   1. Generates a real complex maze via CARVE_THICK_MAZE (B=0, no cross-center bridges)
;   2. Clears any stray maze pickups back to T_FLOOR so Side A/B loot stays clean
;   3. Stamps a subtle 1-tile-thick dividing wall (/ \ - |) that blends into the maze!
;   4. Connects active Side A doors -> Anchor A and Side B doors -> Anchor B (never crosses!)
;   5. Runs 2-seed BFS from Anchor A & Anchor B -> prunes tiny isolated pockets into walls
;   6. If split_mode bit7 (0x80) is set, places 1 subtle passable Secret Wall (T_CRACK)
; Input: IX = room record (+0=doors, +3=type, +4=flags, +6=split_mode, +7=seed)
; ============================================================================
CARVE_SPLIT_ROOM:
        ; 1. Build a genuine complex maze inside the room first!
        PUSH IX
        LD B, 0       ; doors_mask = 0 so CARVE_THICK_MAZE does not bridge across the divider
        LD C, (IX+7)  ; deterministic room_seed
        CALL CARVE_THICK_MAZE
        POP IX

        ; 2. Normalize any maze-generated interior pickups/locks/walls back to T_FLOOR / T_WALL
        LD HL, ROOM_GRID
        LD BC, PF_SIZE
.CSR_NORM:
        LD A, (HL)
        LD D, A
        AND 0xF0
        CP 0x80
        JR NZ, .CSR_NCHK
        LD (HL), T_WALL
        JR .CSR_NNX
.CSR_NCHK:
        LD A, D
        CP T_PILLAR
        JR Z, .CSR_NNX
        CP T_DOT1
        JR Z, .CSR_NNX
        CP T_DOT2
        JR Z, .CSR_NNX
        CP T_GRASS
        JR Z, .CSR_NNX
        CP T_PEBBLE
        JR Z, .CSR_NNX
        LD (HL), T_FLOOR
.CSR_NNX:
        INC HL
        DEC BC
        LD A, B
        OR C
        JR NZ, .CSR_NORM

        ; 3. Stamp subtle 1-tile-thick dividing wall (blends naturally into maze walls!)
        LD A, (IX+6)
        AND 0x0F
        CP 1
        JR Z, .CSR_DIAG1 ; / : x + y == 19
        CP 2
        JR Z, .CSR_DIAG2 ; \ : x == y + 1
        CP 3
        JR Z, .CSR_HORIZ ; - : y == 9
        ; Mode 4: Vertical | at x == 10, y = 1..17
        LD E, 1
.CSR_VLP:
        LD D, 10
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_WALL
        INC E
        LD A, E
        CP 18
        JR C, .CSR_VLP
        JR .CSR_CONNECT

.CSR_HORIZ:
        LD D, 1
.CSR_HLP:
        LD A, 9
        CALL GET_GRID_PTR
        LD (HL), T_WALL
        INC D
        LD A, D
        CP 20
        JR C, .CSR_HLP
        JR .CSR_CONNECT

.CSR_DIAG1:
        ; 1-tile diagonal / (x + y == 19, impassable in 4-way movement!)
        LD E, 1
.CSR_D1Y:
        LD D, 1
.CSR_D1X:
        LD A, D
        ADD A, E
        CP 19
        JR NZ, .CSR_D1NX
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_WALL
.CSR_D1NX:
        INC D
        LD A, D
        CP 20
        JR C, .CSR_D1X
        INC E
        LD A, E
        CP 18
        JR C, .CSR_D1Y
        JR .CSR_CONNECT

.CSR_DIAG2:
        ; 1-tile diagonal \ (x == y + 1, impassable in 4-way movement!)
        LD E, 1
.CSR_D2Y:
        LD D, 1
.CSR_D2X:
        LD A, E
        INC A
        CP D
        JR NZ, .CSR_D2NX
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_WALL
.CSR_D2NX:
        INC D
        LD A, D
        CP 20
        JR C, .CSR_D2X
        INC E
        LD A, E
        CP 18
        JR C, .CSR_D2Y

.CSR_CONNECT:
        ; 4. Connect each active door to its own side anchor (guaranteed never to cross barrier!)
        ;    Store Anchor A in (MAZE_START_X, MAZE_START_Y), Anchor B in (MAZE_FAR_X, MAZE_FAR_Y)
        LD A, (IX+6)
        AND 0x0F
        CP 1
        JP Z, .CSC_M1
        CP 2
        JP Z, .CSC_M2
        CP 3
        JP Z, .CSC_M3
        ; Mode 4 (|): A=(5,9) W, B=(15,9) E
        LD A, 5
        LD (MAZE_START_X), A
        LD A, 9
        LD (MAZE_START_Y), A
        LD A, 15
        LD (GEN_DIST + 4), A
        LD A, 9
        LD (GEN_DIST + 5), A
        BIT 2, (IX+0)
        JR Z, .CSC_M4E
        LD D, 1
        LD E, 9
        LD H, 5
        LD L, 9
        CALL CARVE_CORRIDOR
.CSC_M4E:
        BIT 3, (IX+0)
        JP Z, .CSR_PRUNE2
        LD D, 19
        LD E, 9
        LD H, 15
        LD L, 9
        CALL CARVE_CORRIDOR
        JP .CSR_PRUNE2

.CSC_M1: ; / : A=(5,4) {N,W}, B=(15,14) {S,E}
        LD A, 5
        LD (MAZE_START_X), A
        LD A, 4
        LD (MAZE_START_Y), A
        LD A, 15
        LD (GEN_DIST + 4), A
        LD A, 14
        LD (GEN_DIST + 5), A
        BIT 0, (IX+0)
        JR Z, .CM1_W
        LD D, 10
        LD E, 1
        LD H, 5
        LD L, 4
        CALL CARVE_CORRIDOR
.CM1_W:
        BIT 2, (IX+0)
        JR Z, .CM1_S
        LD D, 1
        LD E, 9
        LD H, 5
        LD L, 4
        CALL CARVE_CORRIDOR
.CM1_S:
        BIT 1, (IX+0)
        JR Z, .CM1_E
        LD D, 10
        LD E, 17
        LD H, 15
        LD L, 14
        CALL CARVE_CORRIDOR
.CM1_E:
        BIT 3, (IX+0)
        JP Z, .CSR_PRUNE2
        LD D, 19
        LD E, 9
        LD H, 15
        LD L, 14
        CALL CARVE_CORRIDOR
        JP .CSR_PRUNE2

.CSC_M2: ; \ : A=(15,4) {N,E}, B=(5,14) {S,W}
        LD A, 15
        LD (MAZE_START_X), A
        LD A, 4
        LD (MAZE_START_Y), A
        LD A, 5
        LD (GEN_DIST + 4), A
        LD A, 14
        LD (GEN_DIST + 5), A
        BIT 0, (IX+0)
        JR Z, .CM2_E
        LD D, 10
        LD E, 1
        LD H, 15
        LD L, 4
        CALL CARVE_CORRIDOR
.CM2_E:
        BIT 3, (IX+0)
        JR Z, .CM2_S
        LD D, 19
        LD E, 9
        LD H, 15
        LD L, 4
        CALL CARVE_CORRIDOR
.CM2_S:
        BIT 1, (IX+0)
        JR Z, .CM2_W
        LD D, 10
        LD E, 17
        LD H, 5
        LD L, 14
        CALL CARVE_CORRIDOR
.CM2_W:
        BIT 2, (IX+0)
        JP Z, .CSR_PRUNE2
        LD D, 1
        LD E, 9
        LD H, 5
        LD L, 14
        CALL CARVE_CORRIDOR
        JP .CSR_PRUNE2

.CSC_M3: ; - : A=(10,4) {N}, B=(10,14) {S}
        LD A, 10
        LD (MAZE_START_X), A
        LD A, 4
        LD (MAZE_START_Y), A
        LD A, 10
        LD (GEN_DIST + 4), A
        LD A, 14
        LD (GEN_DIST + 5), A
        BIT 0, (IX+0)
        JR Z, .CM3_S
        LD D, 10
        LD E, 1
        LD H, 10
        LD L, 4
        CALL CARVE_CORRIDOR
.CM3_S:
        BIT 1, (IX+0)
        JP Z, .CSR_PRUNE2
        LD D, 10
        LD E, 17
        LD H, 10
        LD L, 14
        CALL CARVE_CORRIDOR

.CSR_PRUNE2:
        ; 5. 2-Seed BFS from BOTH Anchor A and Anchor B -> prune any tiny pocket isolated from both!
        ;    First run BFS from Anchor A (writes REACH_MAP), then mark Anchor B side in REACH_MAP too!
        PUSH IX
        XOR A
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS ; fills REACH_MAP for Side A
        ; Now run a second additive BFS from Anchor B (MAZE_FAR_X, MAZE_FAR_Y) WITHOUT clearing REACH_MAP!
        CALL RUN_ADDITIVE_BFS_FROM_B
        CALL PRUNE_DEAD_FLOORS
        POP IX

        ; 6. Optional rare hidden passable shortcut (when split_mode bit7 is set!)
        BIT 7, (IX+6)
        JR Z, .CSR_FINISH
        LD A, (IX+6)
        AND 0x0F
        CP 1
        JR Z, .CSS_D1
        CP 2
        JR Z, .CSS_D2
        CP 3
        JR Z, .CSS_H
        ; Vert (|): T_CRACK at (10,13) with floor on (9,13) and (11,13)
        LD A, T_FLOOR
        LD (ROOM_GRID + 13*PF_W + 9), A
        LD (ROOM_GRID + 13*PF_W + 11), A
        LD A, T_CRACK
        LD (ROOM_GRID + 13*PF_W + 10), A
        JR .CSR_FINISH
.CSS_H: ; Horiz (-): T_CRACK at (14,9) with floor on (14,8) and (14,10)
        LD A, T_FLOOR
        LD (ROOM_GRID + 8*PF_W + 14), A
        LD (ROOM_GRID + 10*PF_W + 14), A
        LD A, T_CRACK
        LD (ROOM_GRID + 9*PF_W + 14), A
        JR .CSR_FINISH
.CSS_D1: ; Diag (/): T_CRACK at (14,5) (14+5=19), clear (13,5) and (15,5)
        LD A, T_FLOOR
        LD (ROOM_GRID + 5*PF_W + 13), A
        LD (ROOM_GRID + 5*PF_W + 15), A
        LD A, T_CRACK
        LD (ROOM_GRID + 5*PF_W + 14), A
        JR .CSR_FINISH
.CSS_D2: ; Diag (\): T_CRACK at (6,5) (6==5+1), clear (5,5) and (7,5)
        LD A, T_FLOOR
        LD (ROOM_GRID + 5*PF_W + 5), A
        LD (ROOM_GRID + 5*PF_W + 7), A
        LD A, T_CRACK
        LD (ROOM_GRID + 5*PF_W + 6), A

.CSR_FINISH:
        CALL APPLY_WALL_AUTOTILE
        RET

; Additive BFS from Side B anchor (stored in TEMP_HL_B -> actually saved in MAZE_FAR_X/Y?
; Note: RUN_GO_BREATH_BFS overwrites MAZE_FAR_X/Y, so we compute Anchor B directly from IX+6!)
RUN_ADDITIVE_BFS_FROM_B:
        ; Restore IX from caller stack? Easier: save Anchor B in GEN_DIST+4/+5 before RUN_GO_BREATH_BFS!
        LD A, (GEN_DIST + 4)
        LD D, A
        LD A, (GEN_DIST + 5)
        LD E, A
        LD A, E
        CALL GET_GRID_PTR
        LD A, H
        ADD A, 0x08
        LD H, A
        LD (HL), 1
        LD HL, BFS_QUEUE
        LD (HL), D
        INC HL
        LD (HL), E
        XOR A
        LD (TEMP_A), A ; head = 0
        LD A, 1
        LD (TEMP_B), A ; tail = 1
.RAB_LP:
        LD A, (TEMP_A)
        LD B, A
        LD A, (TEMP_B)
        CP B
        RET Z
        LD L, B
        LD H, 0
        ADD HL, HL
        LD DE, BFS_QUEUE
        ADD HL, DE
        LD D, (HL)
        INC HL
        LD E, (HL)
        LD HL, TEMP_A
        INC (HL)
        PUSH DE
        DEC E
        CALL .RAB_TRY
        POP DE
        PUSH DE
        INC E
        CALL .RAB_TRY
        POP DE
        PUSH DE
        DEC D
        CALL .RAB_TRY
        POP DE
        INC D
        CALL .RAB_TRY
        JR .RAB_LP
.RAB_TRY:
        LD A, D
        CP 1
        RET C
        CP PF_W - 1
        RET NC
        LD A, E
        CP 1
        RET C
        CP PF_H - 1
        RET NC
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_FLOOR
        JR Z, .RAB_OK
        CP T_DOT1
        JR Z, .RAB_OK
        CP T_DOT2
        JR Z, .RAB_OK
        CP T_GRASS
        JR Z, .RAB_OK
        CP T_PEBBLE
        JR Z, .RAB_OK
        RET
.RAB_OK:
        LD A, H
        ADD A, 0x08
        LD H, A
        LD A, (HL)
        OR A
        RET NZ
        LD (HL), 1
        LD A, (TEMP_B)
        LD L, A
        LD H, 0
        ADD HL, HL
        LD BC, BFS_QUEUE
        ADD HL, BC
        LD (HL), D
        INC HL
        LD (HL), E
        LD HL, TEMP_B
        INC (HL)
        RET

; Populate Side A (normal loot + enemy) & Side B (KEY / BOSSKEY / CHEST + enemy) of Split Room!
POPULATE_SPLIT_ROOM:
        ; Determine Side A (D,E) and Side B (H,L) anchor coordinates by split_mode
        LD A, (IX+6)
        AND 0x0F
        CP 1
        JR Z, .PSR_M1
        CP 2
        JR Z, .PSR_M2
        CP 3
        JR Z, .PSR_M3
        ; Mode 4 (|): A=(5,9), B=(15,9)
        LD D, 5
        LD E, 9
        LD H, 15
        LD L, 9
        JR .PSR_PLACE
.PSR_M1: ; / -> A=(5,4), B=(15,14)
        LD D, 5
        LD E, 4
        LD H, 15
        LD L, 14
        JR .PSR_PLACE
.PSR_M2: ; \ -> A=(15,4), B=(5,14)
        LD D, 15
        LD E, 4
        LD H, 5
        LD L, 14
        JR .PSR_PLACE
.PSR_M3: ; - -> A=(10,4), B=(10,14)
        LD D, 10
        LD E, 4
        LD H, 10
        LD L, 14

.PSR_PLACE:
        PUSH HL ; save Side B coords
        ; Place normal item in Side A (D,E) if not yet taken
        BIT 3, (IX+4)
        JR NZ, .PSR_SIDEB
        LD A, E
        CALL GET_GRID_PTR
        LD A, (IX+7)
        BIT 0, A
        LD A, T_OIL
        JR Z, .PSR_WA
        LD A, T_POTION
.PSR_WA:
        LD (HL), A

.PSR_SIDEB:
        ; Place HIGH-VALUE visible reward in Side B (H,L)!
        POP DE ; D=Bx, E=By
        PUSH DE
        LD A, (IX+3)
        CP RT_BOSSKEY
        JR Z, .PSR_BK
        CP RT_KEY
        JR Z, .PSR_K
        ; Default (RT_VAULT): Locked Chest in Side B!
        LD A, E
        CALL GET_GRID_PTR
        LD A, T_CHEST_C
        BIT 4, (IX+4)
        JR Z, .PSR_WB
        LD A, T_CHEST_O
.PSR_WB:
        LD (HL), A
        JR .PSR_ENEMIES
.PSR_BK:
        BIT 3, (IX+4)
        JR NZ, .PSR_ENEMIES
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_BOSSKEY
        JR .PSR_ENEMIES
.PSR_K:
        BIT 3, (IX+4)
        JR NZ, .PSR_ENEMIES
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_KEY

.PSR_ENEMIES:
        POP DE ; D=Bx, E=By
        ; Clear ENEMY_POOL; if room not cleared, spawn 1 enemy guarding Side B!
        LD HL, ENEMY_POOL
        LD DE, ENEMY_POOL + 1
        LD BC, 127
        LD (HL), 0
        LDIR
        BIT 1, (IX+4)
        RET NZ
        ; Spawn guard near Side B (offset -1 x)
        LD A, (IX+6)
        AND 0x0F
        CP 2
        LD D, 13
        LD E, 13
        JR NZ, .PSR_ESP
        LD D, 6
        LD E, 13
.PSR_ESP:
        LD A, (P_FLOOR)
        ADD A, A
        INC A
        CP 10
        JR C, .PSR_ETOK
        LD A, 9
.PSR_ETOK:
        LD IY, ENEMY_POOL
        CALL INIT_ENEMY_SLOT
        RET

; Check if room record at IX is a Corridor Room (4F Mode only):
;   Carry=1 if room_type == RT_NORMAL, (room_seed & 7) < 3, AND >= 2 doors!
;   (Dead-end 1-door rooms are ALWAYS full rooms so exploring dead-ends pays off!)
; Preserves IX, BC, DE, HL.
; ============================================================================
IS_CORRIDOR_ROOM:
        LD A, (GAME_MODE)
        OR A
        JR NZ, .ICR_NO
        LD A, (IX+6)
        OR A
        JR NZ, .ICR_NO
        LD A, (IX+3)
        CP RT_NORMAL
        JR NZ, .ICR_NO
        LD A, (IX+7)
        AND 0x07
        CP 3
        JR NC, .ICR_NO
        ; Must have >= 2 doors (i.e. doors_mask not in {0, 1, 2, 4, 8})
        LD A, (IX+0)
        OR A
        JR Z, .ICR_NO
        CP 1
        JR Z, .ICR_NO
        CP 2
        JR Z, .ICR_NO
        CP 4
        JR Z, .ICR_NO
        CP 8
        JR Z, .ICR_NO
        SCF
        RET
.ICR_NO:
        OR A
        RET

; ============================================================================
; Carve a Branching Underground Corridor Stage (4F Corridor Room: no items/enemies)
; Connects active N/S/W/E doors via offset 2-tile-wide corridors + 2 exploratory branches!
; Input: B = doors_mask, C = room_seed
; ============================================================================
CARVE_CORRIDOR_ROOM:
        LD A, B
        LD (MAZE_DOORS), A
        LD HL, (RNG_SEED)
        PUSH HL
        ; Deterministic per-room seed
        LD L, C
        LD A, (P_FLOOR)
        ADD A, 0x5B
        XOR C
        LD H, A
        LD (RNG_SEED), HL

        ; 1. Fill ROOM_GRID with solid T_WALL
        LD HL, ROOM_GRID
        LD DE, ROOM_GRID + 1
        LD BC, PF_SIZE - 1
        LD (HL), T_WALL
        LDIR

        ; 2. IDEA 1: Cross-shaped 1-tile underground corridor!
        ;    All 4 arms (N, S, W, E) extend toward outer walls; arms WITHOUT a connected
        ;    next room end as dead-end walls (super fun to probe in Torch=0 darkness!).
        LD A, 10
        LD (MAZE_START_X), A
        LD A, 9
        LD (MAZE_START_Y), A

        ; Carve full 4-way cross arms (1-tile wide)
        LD D, 10
        LD E, 1
        LD H, 10
        LD L, 17
        CALL CARVE_CORRIDOR
        LD D, 1
        LD E, 9
        LD H, 19
        LD L, 9
        CALL CARVE_CORRIDOR

.CCR_BRANCHES:
        ; Pure clean 1-tile cross corridor (no extra small side dead-ends!)

        ; Restore global RNG_SEED
        POP HL
        LD (RNG_SEED), HL

        ; Run Go-Liberty BFS & apply rounded 1px wall edges + sparse floor pebbles
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        CALL APPLY_WALL_AUTOTILE

        LD B, 6
.CCR_DEC:
        PUSH BC
        CALL PICK_REACHABLE_FLOOR
        PUSH HL
        CALL RNG_NEXT
        POP HL
        AND 0x03
        ADD A, T_DOT1
        LD (HL), A
        POP BC
        DJNZ .CCR_DEC
        RET

; Helper: carve 2x2 T_FLOOR at (D, E) safely inside 1..19, 1..17
CARVE_2X2_AT:
        PUSH DE
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        LD A, D
        CP 20
        JR NC, .C2_Y2
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
.C2_Y2:
        DEC D
        INC E
        LD A, E
        CP 18
        JR NC, .C2_DN
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        LD A, D
        CP 20
        JR NC, .C2_DN
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
.C2_DN:
        POP DE
        RET

; Helper: carve 2-tile-wide L-corridor from (D,E) to (MAZE_START_X, MAZE_START_Y)
CARVE_NARROW_TO_JUNC:
        PUSH BC
        LD A, (MAZE_START_X)
        LD H, A
        LD A, (MAZE_START_Y)
        LD L, A
        CALL CARVE_CORRIDOR
        POP BC
        RET

LOAD_ROOM:
        CALL CLEAR_VIS_MAP
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        LD (TEMP_HL), HL
        INC HL
        INC HL
        INC HL
        INC HL ; +4 flags
        SET 0, (HL)

        ; Corridor room vs Full chamber room (matches 4F minimap 100%!)
        LD IX, (TEMP_HL)
        LD B, (IX+0) ; doors_mask
        LD C, (IX+7) ; room_seed
        LD A, (IX+6) ; split_mode != 0?
        OR A
        JR Z, .LR_NOT_SPLIT
        CALL CARVE_SPLIT_ROOM
        JR .LR_DOORS
.LR_NOT_SPLIT:
        CALL IS_CORRIDOR_ROOM
        JR NC, .LR_FULL
        CALL CARVE_CORRIDOR_ROOM
        JR .LR_DOORS
.LR_FULL:
        CALL CARVE_THICK_MAZE
.LR_DOORS:

        ; Carve N/S/E/W Doorways on outer perimeter
        LD IX, (TEMP_HL)
        BIT 0, (IX+0)
        JR Z, .DOOR_S
        LD A, T_DOOR_N
        BIT 0, (IX+1)
        JR Z, .DN_B
        LD A, T_DOOR_KEY
.DN_B:
        BIT 0, (IX+2)
        JR Z, .DN_W
        LD A, T_DOOR_BOSS
.DN_W:
        LD (ROOM_GRID + DOOR_X), A

.DOOR_S:
        BIT 1, (IX+0)
        JR Z, .DOOR_W
        LD A, T_DOOR_S
        BIT 1, (IX+1)
        JR Z, .DS_B
        LD A, T_DOOR_KEY
.DS_B:
        BIT 1, (IX+2)
        JR Z, .DS_W
        LD A, T_DOOR_BOSS
.DS_W:
        LD (ROOM_GRID + (PF_H - 1)*PF_W + DOOR_X), A

.DOOR_W:
        BIT 2, (IX+0)
        JR Z, .DOOR_E
        LD A, T_DOOR_W
        BIT 2, (IX+1)
        JR Z, .DW_B
        LD A, T_DOOR_KEY
.DW_B:
        BIT 2, (IX+2)
        JR Z, .DW_W
        LD A, T_DOOR_BOSS
.DW_W:
        LD (ROOM_GRID + DOOR_Y * PF_W), A

.DOOR_E:
        BIT 3, (IX+0)
        JR Z, .DO_FEATURES
        LD A, T_DOOR_E
        BIT 3, (IX+1)
        JR Z, .DE_B
        LD A, T_DOOR_KEY
.DE_B:
        BIT 3, (IX+2)
        JR Z, .DE_W
        LD A, T_DOOR_BOSS
.DE_W:
        LD (ROOM_GRID + DOOR_Y * PF_W + (PF_W - 1)), A

.DO_FEATURES:
        CALL APPLY_WALL_AUTOTILE ; refresh perimeter wall edges next to open doorways!
        ; Corridor rooms have NO items, NO braziers, and NO enemies!
        CALL IS_CORRIDOR_ROOM
        JR NC, .DF_NOT_CORR
        LD HL, ENEMY_POOL
        LD DE, ENEMY_POOL + 1
        LD BC, 127
        LD (HL), 0
        LDIR
        RET
.DF_NOT_CORR:
        ; Split Room uses dedicated Side A (normal) / Side B (key/chest) placement!
        LD A, (IX+6)
        OR A
        JR Z, .DF_REGULAR
        CALL POPULATE_SPLIT_ROOM
        RET
.DF_REGULAR:
        ; Place Brazier in ~50% of rooms (on guaranteed breathing tile!)
        LD A, (IX+3)
        CP RT_ALTAR
        JR Z, .PUT_ALTAR
        BIT 0, (IX+7)
        JR Z, .CHECK_LOOT
        CALL PICK_REACHABLE_FLOOR
        LD A, T_BRAZ_ON
        BIT 2, (IX+4)
        JR Z, .PUT_BRAZ
        LD A, T_BRAZ_OFF
.PUT_BRAZ:
        LD (HL), A
        JR .CHECK_LOOT

.PUT_ALTAR:
        LD A, T_ALTAR
        LD (ROOM_GRID + 9*PF_W + 10), A
        LD A, T_BRAZ_ON
        LD (ROOM_GRID + 8*PF_W + 9), A
        LD (ROOM_GRID + 8*PF_W + 11), A

.CHECK_LOOT:
        LD A, (IX+3)
        CP RT_KEY
        JR Z, .PUT_KEY
        CP RT_BOSSKEY
        JR Z, .PUT_BKEY
        CP RT_VAULT
        JR Z, .PUT_VAULT
        CP RT_EXIT
        JR Z, .PUT_EXIT
        CP RT_NORMAL
        JR Z, .PUT_NORMAL_LOOT
        JP .SPAWN_ENEMIES

.PUT_KEY:
        BIT 3, (IX+4)
        JP NZ, .SPAWN_ENEMIES
        ; Key anti-softlock: run key-free Go-Liberty BFS so key never spawns behind locked door!
        XOR A
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_KEY
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        JP .SPAWN_ENEMIES

.PUT_BKEY:
        BIT 3, (IX+4)
        JP NZ, .SPAWN_ENEMIES
        XOR A
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_BOSSKEY
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        JP .SPAWN_ENEMIES

.PUT_VAULT:
        LD A, T_CHEST_C
        BIT 4, (IX+4)
        JR Z, .PV_CH
        LD A, T_CHEST_O
.PV_CH:
        LD (ROOM_GRID + 9*PF_W + 10), A
        BIT 3, (IX+4)
        JP NZ, .SPAWN_ENEMIES
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_POTION
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_OIL
        JP .SPAWN_ENEMIES

.PUT_EXIT:
        ; Stairs appear ONLY after defeating the floor's Mid-Boss / Final Boss!
        BIT 1, (IX+4)
        JR Z, .SPAWN_ENEMIES
        LD A, T_STAIRS
        LD (ROOM_GRID + 9*PF_W + 10), A
        JR .SPAWN_ENEMIES

.PUT_NORMAL_LOOT:
        ; Generous 75% resource placement on random breathing floor tiles!
        BIT 3, (IX+4)
        JR NZ, .SPAWN_ENEMIES
        LD A, (IX+7)
        AND 0x07
        CP 0
        JR Z, .NL_OIL
        CP 1
        JR Z, .NL_SHARD
        CP 2
        JR Z, .NL_POT
        CP 3
        JR Z, .NL_CHEST
        CP 4
        JR Z, .NL_OIL
        CP 5
        JR Z, .NL_SHARD
        JR .SPAWN_ENEMIES
.NL_OIL:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_OIL
        JR .SPAWN_ENEMIES
.NL_POT:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_POTION
        JR .SPAWN_ENEMIES
.NL_SHARD:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_SHARD
        JR .SPAWN_ENEMIES
.NL_CHEST:
        CALL PICK_REACHABLE_FLOOR
        LD A, T_CHEST_C
        BIT 4, (IX+4)
        JR Z, .NLC_W
        LD A, T_CHEST_O
.NLC_W:
        LD (HL), A

.SPAWN_ENEMIES:
        LD HL, ENEMY_POOL
        LD DE, ENEMY_POOL + 1
        LD BC, 127
        LD (HL), 0
        LDIR

        BIT 1, (IX+4)
        RET NZ
        LD A, (IX+3)
        CP RT_START
        RET Z
        CP RT_ALTAR
        RET Z

        ; EXIT room on EVERY floor spawns that floor's Mid-Boss / Final Boss!
        CP RT_EXIT
        JR NZ, .SPAWN_NORM
        LD A, (P_FLOOR)
        CP 3
        JR Z, .SP_FINAL
        ADD A, 11 ; B1F=11(CRYPT GUARD), B2F=12(CAVERN WYRM), B3F=13(KEEP LORD)
        JR .SP_DO_BOSS
.SP_FINAL:
        LD A, 10  ; B4F=10(HOLLOW WARDEN)
.SP_DO_BOSS:
        LD (FMT_ENEMY_ID), A
        LD D, 9
        LD E, 8
        LD IY, ENEMY_POOL
        CALL INIT_ENEMY_SLOT
        LD A, (P_TORCH)
        OR A
        JR Z, .SP_DARK_LOG
        LD HL, STR_LOG_MIDBOSS
        CALL LOG_PUSH_FMT
        RET
.SP_DARK_LOG:
        LD HL, STR_LOG_DARK_BOSS
        CALL LOG_PUSH
        RET

.SPAWN_NORM:
        LD A, (P_FLOOR)
        ADD A, 2
        CP 5
        JR C, .CNT_OK
        LD A, 4
.CNT_OK:
        LD B, A
        LD IY, ENEMY_POOL
        LD C, 0
.SP_LP:
        PUSH BC
        CALL PICK_REACHABLE_FLOOR ; D=x, E=y
        LD A, (P_FLOOR)
        ADD A, A
        ADD A, C
        CP 10
        JR C, .TY_OK
        LD A, 9
.TY_OK:
        CALL INIT_ENEMY_SLOT
        LD DE, 16
        ADD IY, DE
        POP BC
        INC C
        DJNZ .SP_LP
        RET

; ============================================================================
; 99F ABYSS MODE: F1+F2 Mix Thick-Wall Maze + Go-Liberty + Farthest Stairs
;                 + Mid-Boss Every 10th Floor (B10F..B90F) & B99F Final Boss!
; ============================================================================
IS_ABYSS_BOSS_FLOOR:
        LD A, (P_FLOOR)
        CP 98 ; B99F
        JR Z, .IAB_YES
        INC A ; 1..99
.IAB_LP:
        CP 10
        JR C, .IAB_NO
        JR Z, .IAB_YES
        SUB 10
        JR .IAB_LP
.IAB_YES:
        SCF
        RET
.IAB_NO:
        OR A
        RET

GEN_ABYSS_FLOOR:
        CALL CLEAR_VIS_MAP
        ; 1. Carve F1+F2 Mix Thick-Wall Maze with Go-Liberty Check (B=0 -> no outer doors)
        CALL RNG_NEXT
        LD C, A
        LD B, 0
        CALL CARVE_THICK_MAZE

        ; 2. Place NOVA at the Go-Liberty breathing start anchor (MAZE_START_X, MAZE_START_Y)
        LD A, (MAZE_START_X)
        LD (P_X), A
        LD A, (MAZE_START_Y)
        LD (P_Y), A
        XOR A
        LD (P_DIR), A

        ; 3. Clear ENEMY_POOL
        LD HL, ENEMY_POOL
        LD DE, ENEMY_POOL + 1
        LD BC, 127
        LD (HL), 0
        LDIR

        ; 4. Check Boss / Mid-Boss floor (B10F, B20F..B90F, B99F)
        CALL IS_ABYSS_BOSS_FLOOR
        JP NC, .AB_NORM_FLOOR

        ; Boss floor: clear 3x3 arena around (9..11, 8..10) & connect to start!
        LD D, 9
        LD E, 8
        CALL CLEAR_3X3_AT
        LD A, (MAZE_START_X)
        LD D, A
        LD A, (MAZE_START_Y)
        LD E, A
        LD H, 10
        LD L, 9
        CALL CARVE_CORRIDOR
        CALL APPLY_WALL_AUTOTILE
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS

        ; Spawn Boss at (9, 8)
        LD A, (P_FLOOR)
        CP 98
        JR Z, .AB_B99
        CALL GET_BIOME_SAFE
        CP 3
        JR C, .AB_MBOK
        LD A, 2
.AB_MBOK:
        ADD A, 11
        LD (FMT_ENEMY_ID), A
        LD D, 9
        LD E, 8
        LD IY, ENEMY_POOL
        CALL INIT_ENEMY_SLOT
        LD A, (P_TORCH)
        OR A
        JR Z, .AB_MDARK
        LD HL, STR_LOG_MIDBOSS
        CALL LOG_PUSH_FMT
        JR .AB_MITEM
.AB_MDARK:
        LD HL, STR_LOG_DARK_BOSS
        CALL LOG_PUSH
.AB_MITEM:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_POTION
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_OIL
        RET

.AB_B99:
        LD A, 10
        LD D, 9
        LD E, 8
        LD IY, ENEMY_POOL
        CALL INIT_ENEMY_SLOT
        LD A, (P_TORCH)
        OR A
        JR Z, .AB_99DARK
        LD HL, STR_LOG_B99_BOSS
        CALL LOG_PUSH
        RET
.AB_99DARK:
        LD HL, STR_LOG_DARK_BOSS
        CALL LOG_PUSH
        RET

.AB_NORM_FLOOR:
        ; Place Stairs Down at the FARTHEST breathing floor tile (MAZE_FAR_X, MAZE_FAR_Y)!
        LD A, (MAZE_FAR_X)
        LD D, A
        LD (ABYSS_CENTERS+6), A
        LD A, (MAZE_FAR_Y)
        LD E, A
        LD (ABYSS_CENTERS+7), A
        CALL GET_GRID_PTR
        LD (HL), T_STAIRS

        ; Resource 1: Oil Flask or Lit Brazier (Lantern sustainability!)
        CALL PICK_REACHABLE_FLOOR
        PUSH HL
        CALL RNG_NEXT
        POP HL
        BIT 0, A
        JR Z, .AB_R1B
        LD (HL), T_OIL
        JR .AB_R2
.AB_R1B:
        LD (HL), T_BRAZ_ON

.AB_R2:
        ; Resource 2: Potion or Shards
        CALL PICK_REACHABLE_FLOOR
        PUSH HL
        CALL RNG_NEXT
        POP HL
        BIT 0, A
        JR Z, .AB_R2S
        LD (HL), T_POTION
        JR .AB_R3
.AB_R2S:
        LD (HL), T_SHARD

.AB_R3:
        ; Resource 3: Key (anti-softlock!), Locked Chest, or Altar
        CALL RNG_NEXT
        AND 0x03
        CP 0
        JR Z, .AB_R3K
        CP 1
        JR Z, .AB_R3C
        CP 2
        JR Z, .AB_R3P
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_SHARD
        JR .AB_ENEMIES
.AB_R3K:
        ; Key anti-softlock: strictly in door-free breathing space!
        XOR A
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_KEY
        LD A, 1
        LD (MAZE_ALLOW_LOCK), A
        CALL RUN_GO_BREATH_BFS
        JR .AB_ENEMIES
.AB_R3C:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_CHEST_C
        JR .AB_ENEMIES
.AB_R3P:
        CALL PICK_REACHABLE_FLOOR
        LD (HL), T_POTION

.AB_ENEMIES:
        ; Spawn 3 floor-scaled enemies on breathing floor tiles (never in Dummy Rooms!)
        LD A, (P_FLOOR)
        LD B, 0
.AB_DIV:
        CP 10
        JR C, .AB_DEND
        SUB 10
        INC B
        JR .AB_DIV
.AB_DEND:
        LD A, B
        CP 9
        JR C, .AB_TOK
        LD A, 8
.AB_TOK:
        LD (TEMP_A), A ; base enemy type 0..8

        LD B, 3
        LD IY, ENEMY_POOL
        LD C, 0
.AB_ELP:
        PUSH BC
        CALL PICK_REACHABLE_FLOOR ; D=x, E=y
        LD A, (TEMP_A)
        BIT 0, C
        JR Z, .AB_ET
        INC A
.AB_ET:
        CALL INIT_ENEMY_SLOT
        LD DE, 16
        ADD IY, DE
        POP BC
        INC C
        DJNZ .AB_ELP
        RET

; Initialize Enemy Slot at IY: A=type, D=x, E=y
INIT_ENEMY_SLOT:
        LD (IY+0), 1
        LD (IY+1), A
        LD (IY+2), D
        LD (IY+3), E
        ADD A, A
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, ENEMY_STATS
        ADD HL, DE
        LD A, (HL)
        LD (IY+4), A
        LD (IY+5), A
        INC HL
        LD A, (HL)
        LD (IY+6), A
        INC HL
        LD A, (HL)
        LD (IY+7), A
        INC HL
        LD A, (HL)
        LD (IY+8), A
        LD (IY+9), 0
        LD (IY+10), 0
        RET

; Carve L-shaped corridor from (D=x1, E=y1) to (H=x2, L=y2)
CARVE_CORRIDOR:
.CC_X:
        PUSH HL
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        POP HL
        LD A, D
        CP H
        JR Z, .CC_Y
        JR C, .CC_XI
        DEC D
        JR .CC_X
.CC_XI:
        INC D
        JR .CC_X
.CC_Y:
        PUSH HL
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        POP HL
        LD A, E
        CP L
        RET Z
        JR C, .CC_YI
        DEC E
        JR .CC_Y
.CC_YI:
        INC E
        JR .CC_Y

; Helper: HL = &ROOM_GRID[y*21 + x] (input: D=x, A=y; preserves DE!)
GET_GRID_PTR:
        PUSH DE
        PUSH DE
        CALL MUL21
        POP DE
        LD E, D
        LD D, 0
        ADD HL, DE
        LD DE, ROOM_GRID
        ADD HL, DE
        POP DE
        RET
