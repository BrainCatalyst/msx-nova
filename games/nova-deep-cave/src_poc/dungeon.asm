; ============================================================================
; NOVA: DEEP CAVE (PoC) - 1-Screen (21x19) Procedural Dungeon Generator
; ============================================================================

; Helper: HL = &ROOM_GRID[E * 21 + D] (preserves DE, BC)
GET_GRID_PTR:
        PUSH DE
        PUSH DE
        LD A, E
        CALL MUL21
        POP DE
        LD E, D
        LD D, 0
        ADD HL, DE
        LD DE, ROOM_GRID
        ADD HL, DE
        POP DE
        RET

; Carve rectangle (x0..x1, y0..y1) inclusive with T_FLOOR
; Inputs: GEN_SCRATCH+0=x0, +1=x1, +2=y0, +3=y1
CARVE_RECT:
        LD A, (GEN_SCRATCH+2)
        LD E, A ; y = y0
.CR_Y:
        LD A, (GEN_SCRATCH+0)
        LD D, A ; x = x0
.CR_X:
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        INC D
        LD A, (GEN_SCRATCH+1)
        CP D
        JR NC, .CR_X
        INC E
        LD A, (GEN_SCRATCH+3)
        CP E
        JR NC, .CR_Y
        RET

; Main Floor Generator (reads P_FLOOR: 0..8 = normal floors, 9 = B10F Boss Arena)
GEN_FLOOR:
        ; Clear ENEMY_POOL
        LD HL, ENEMY_POOL
        LD DE, ENEMY_POOL + 1
        LD BC, (MAX_ENEMIES * 16) - 1
        LD (HL), 0
        LDIR

        ; Fill ROOM_GRID with T_WALL (0x80)
        LD HL, ROOM_GRID
        LD DE, ROOM_GRID + 1
        LD BC, PF_SIZE - 1
        LD (HL), T_WALL
        LDIR

        ; B10F (P_FLOOR == 9) -> Dedicated Boss Arena!
        LD A, (P_FLOOR)
        CP 9
        JP Z, GEN_BOSS_ARENA

        ; --- Normal Floor (B1F..B9F): 4 Quadrant Rooms + Wide Corridors ---
        ; Room 0 (TL): x=1..8, y=1..7
        LD A, 1
        LD (GEN_SCRATCH+0), A
        CALL RNG_NEXT
        AND 1
        ADD A, 7
        LD (GEN_SCRATCH+1), A ; x1 = 7..8
        LD A, 1
        LD (GEN_SCRATCH+2), A
        CALL RNG_NEXT
        AND 1
        ADD A, 6
        LD (GEN_SCRATCH+3), A ; y1 = 6..7
        CALL CARVE_RECT

        ; Room 1 (TR): x=12..19, y=1..7
        CALL RNG_NEXT
        AND 1
        ADD A, 12
        LD (GEN_SCRATCH+0), A ; x0 = 12..13
        LD A, 19
        LD (GEN_SCRATCH+1), A
        LD A, 1
        LD (GEN_SCRATCH+2), A
        CALL RNG_NEXT
        AND 1
        ADD A, 6
        LD (GEN_SCRATCH+3), A ; y1 = 6..7
        CALL CARVE_RECT

        ; Room 2 (BL): x=1..8, y=11..17
        LD A, 1
        LD (GEN_SCRATCH+0), A
        CALL RNG_NEXT
        AND 1
        ADD A, 7
        LD (GEN_SCRATCH+1), A
        CALL RNG_NEXT
        AND 1
        ADD A, 11
        LD (GEN_SCRATCH+2), A
        LD A, 17
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Room 3 (BR): x=12..19, y=11..17
        CALL RNG_NEXT
        AND 1
        ADD A, 12
        LD (GEN_SCRATCH+0), A
        LD A, 19
        LD (GEN_SCRATCH+1), A
        CALL RNG_NEXT
        AND 1
        ADD A, 11
        LD (GEN_SCRATCH+2), A
        LD A, 17
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Wide Corridors connecting all 4 quadrants (100% reachability guaranteed!)
        ; Top H-corridor: x=4..16, y=3..4
        LD A, 4
        LD (GEN_SCRATCH+0), A
        LD A, 16
        LD (GEN_SCRATCH+1), A
        LD A, 3
        LD (GEN_SCRATCH+2), A
        LD A, 4
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Bottom H-corridor: x=4..16, y=14..15
        LD A, 4
        LD (GEN_SCRATCH+0), A
        LD A, 16
        LD (GEN_SCRATCH+1), A
        LD A, 14
        LD (GEN_SCRATCH+2), A
        LD A, 15
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Left V-corridor: x=4..5, y=4..14
        LD A, 4
        LD (GEN_SCRATCH+0), A
        LD A, 5
        LD (GEN_SCRATCH+1), A
        LD A, 4
        LD (GEN_SCRATCH+2), A
        LD A, 14
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Right V-corridor: x=15..16, y=4..14
        LD A, 15
        LD (GEN_SCRATCH+0), A
        LD A, 16
        LD (GEN_SCRATCH+1), A
        LD A, 4
        LD (GEN_SCRATCH+2), A
        LD A, 14
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; Optional central hub room (50% chance) for extra tactical variety
        CALL RNG_NEXT
        BIT 0, A
        JR Z, .GF_DECO
        LD A, 8
        LD (GEN_SCRATCH+0), A
        LD A, 12
        LD (GEN_SCRATCH+1), A
        LD A, 7
        LD (GEN_SCRATCH+2), A
        LD A, 11
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT
        ; Connect center to left/right
        LD A, 5
        LD (GEN_SCRATCH+0), A
        LD A, 15
        LD (GEN_SCRATCH+1), A
        LD A, 9
        LD (GEN_SCRATCH+2), A
        LD A, 9
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

.GF_DECO:
        CALL AUTOTILE_WALLS
        CALL SCATTER_FLOOR_DOTS

        ; Place NOVA in TL room (3, 3)
        LD A, 3
        LD (P_X), A
        LD (P_Y), A
        LD A, 1 ; facing right
        LD (P_DIR), A

        ; Place STAIRS in BR room (17, 15)
        LD D, 17
        LD E, 15
        CALL GET_GRID_PTR
        LD (HL), T_STAIRS

        ; Place CHEST (+15 SHARDS) in BL room (3, 15)
        LD D, 3
        LD E, 15
        CALL GET_GRID_PTR
        LD (HL), T_CHEST_C

        ; Place loose SHARD (+8 SHARDS) in TR room (17, 2)
        LD D, 17
        LD E, 2
        CALL GET_GRID_PTR
        LD (HL), T_SHARD

        ; Place ALTAR on B3F (2), B6F (5), B9F (8) at TR room (15, 3)
        LD A, (P_FLOOR)
        CP 2
        JR Z, .GF_ALT
        CP 5
        JR Z, .GF_ALT
        CP 8
        JR NZ, .GF_SPAWN
.GF_ALT:
        LD D, 15
        LD E, 3
        CALL GET_GRID_PTR
        LD (HL), T_ALTAR

.GF_SPAWN:
        ; Determine normal enemy tier from P_FLOOR (0..2=SLIME, 3..5=GOBLIN, 6..8=KNIGHT)
        LD A, (P_FLOOR)
        CP 3
        JR C, .GF_T0
        CP 6
        JR C, .GF_T1
        LD C, ET_KNIGHT
        JR .GF_SP3
.GF_T0:
        LD C, ET_SLIME
        JR .GF_SP3
.GF_T1:
        LD C, ET_GOBLIN
.GF_SP3:
        ; Spawn 3 normal enemies:
        ; Slot 0: near top corridor (10, 3) so player meets 1st enemy quickly!
        PUSH BC
        LD A, 0
        LD D, 10
        LD E, 3
        CALL SPAWN_ENEMY_SLOT
        POP BC
        ; Slot 1: BL room (6, 14)
        PUSH BC
        LD A, 1
        LD D, 6
        LD E, 14
        CALL SPAWN_ENEMY_SLOT
        POP BC
        ; Slot 2: BR room (15, 13)
        PUSH BC
        LD A, 2
        LD D, 15
        LD E, 13
        CALL SPAWN_ENEMY_SLOT
        POP BC

        ; Spawn ELITE WARDEN on B4F (P_FLOOR==3) and B8F (P_FLOOR==7) at TR room (15, 5)!
        LD A, (P_FLOOR)
        CP 3
        JR Z, .GF_ELITE
        CP 7
        RET NZ
.GF_ELITE:
        LD A, 3
        LD C, ET_ELITE
        LD D, 15
        LD E, 5
        CALL SPAWN_ENEMY_SLOT
        RET

; ============================================================================
; B10F Boss Arena (Grand Open Crypt + 4 Pillars + 2x2 DREAD LORD HP 70)
; ============================================================================
GEN_BOSS_ARENA:
        ; Carve open chamber x=2..18, y=2..16
        LD A, 2
        LD (GEN_SCRATCH+0), A
        LD A, 18
        LD (GEN_SCRATCH+1), A
        LD A, 2
        LD (GEN_SCRATCH+2), A
        LD A, 16
        LD (GEN_SCRATCH+3), A
        CALL CARVE_RECT

        ; 4 symmetrical pillars
        LD D, 5
        LD E, 5
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR
        LD D, 15
        LD E, 5
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR
        LD D, 5
        LD E, 13
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR
        LD D, 15
        LD E, 13
        CALL GET_GRID_PTR
        LD (HL), T_PILLAR

        CALL AUTOTILE_WALLS
        CALL SCATTER_FLOOR_DOTS

        ; Place NOVA at (10, 14) facing Up
        LD A, 10
        LD (P_X), A
        LD A, 14
        LD (P_Y), A
        XOR A
        LD (P_DIR), A

        ; Spawn B10F DREAD LORD (2x2 at 9,5) in Slot 0!
        LD A, 0
        LD C, ET_BOSS
        LD D, 9
        LD E, 5
        CALL SPAWN_ENEMY_SLOT
        RET

; ============================================================================
; Auto-tile all T_WALL cells using 4-bit N/S/W/E floor-edge mask (0x80..0x8F)
; ============================================================================
AUTOTILE_WALLS:
        LD E, 0 ; y = 0..18
.AW_Y:
        LD D, 0 ; x = 0..20
.AW_X:
        CALL GET_GRID_PTR
        LD A, (HL)
        AND 0xF0
        CP 0x80
        JR NZ, .AW_NX
        LD B, 0 ; bitmask: b0=N, b1=S, b2=W, b3=E
        ; Check North (y-1)
        LD A, E
        OR A
        JR Z, .AW_S
        DEC E
        CALL GET_GRID_PTR
        LD A, (HL)
        INC E
        CALL IS_FLOOR_LIKE
        JR NC, .AW_S
        SET 0, B
.AW_S:
        LD A, E
        CP PF_H - 1
        JR NC, .AW_W
        INC E
        CALL GET_GRID_PTR
        LD A, (HL)
        DEC E
        CALL IS_FLOOR_LIKE
        JR NC, .AW_W
        SET 1, B
.AW_W:
        LD A, D
        OR A
        JR Z, .AW_E
        DEC D
        CALL GET_GRID_PTR
        LD A, (HL)
        INC D
        CALL IS_FLOOR_LIKE
        JR NC, .AW_E
        SET 2, B
.AW_E:
        LD A, D
        CP PF_W - 1
        JR NC, .AW_WR
        INC D
        CALL GET_GRID_PTR
        LD A, (HL)
        DEC D
        CALL IS_FLOOR_LIKE
        JR NC, .AW_WR
        SET 3, B
.AW_WR:
        CALL GET_GRID_PTR
        LD A, T_WALL
        OR B
        LD (HL), A
.AW_NX:
        INC D
        LD A, D
        CP PF_W
        JR C, .AW_X
        INC E
        LD A, E
        CP PF_H
        JR C, .AW_Y
        RET

; Carry=1 if tile A is non-wall floor-like
IS_FLOOR_LIKE:
        LD C, A
        AND 0xF0
        CP 0x80
        JR Z, .IFL_NO
        LD A, C
        CP T_PILLAR
        JR Z, .IFL_NO
        SCF
        RET
.IFL_NO:
        OR A
        RET

; Scatter sparse floor dots (T_DOT1 / T_DOT2) on plain T_FLOOR tiles
SCATTER_FLOOR_DOTS:
        LD HL, ROOM_GRID
        LD BC, PF_SIZE
.SFD_LP:
        LD A, (HL)
        CP T_FLOOR
        JR NZ, .SFD_NX
        CALL RNG_NEXT
        AND 0x1F
        CP 0
        JR Z, .SFD_D1
        CP 1
        JR Z, .SFD_D2
        JR .SFD_NX
.SFD_D1:
        LD (HL), T_DOT1
        JR .SFD_NX
.SFD_D2:
        LD (HL), T_DOT2
.SFD_NX:
        INC HL
        DEC BC
        LD A, B
        OR C
        JR NZ, .SFD_LP
        RET

; ============================================================================
; SPAWN_ENEMY_SLOT: A=slot(0..7), C=type(0..4), D=x, E=y
; ============================================================================
SPAWN_ENEMY_SLOT:
        PUSH IX
        ; IX = ENEMY_POOL + A * 16
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD IX, ENEMY_POOL
        PUSH DE
        EX DE, HL
        ADD IX, DE
        POP DE

        LD (IX+0), 1 ; alive
        LD (IX+1), C ; type
        LD (IX+2), D ; x
        LD (IX+3), E ; y
        LD (IX+7), 0 ; cur_def
        LD (IX+10), 0 ; boss_phase
        LD (IX+12), 0 ; flags

        LD A, C
        CP ET_SLIME
        JR Z, .SE_SLIME
        CP ET_GOBLIN
        JR Z, .SE_GOBLIN
        CP ET_KNIGHT
        JR Z, .SE_KNIGHT
        CP ET_ELITE
        JR Z, .SE_ELITE
        ; ET_BOSS (B10F DREAD LORD: HP 70, ATK 10/18)
        LD (IX+4), 70
        LD (IX+5), 70
        LD (IX+6), 10
        LD (IX+11), 50
        LD (IX+12), 0x02 ; boss flag
        LD (IX+13), 10   ; 2x2 boss tile
        JR .SE_INTENT

.SE_SLIME:
        LD (IX+4), 7
        LD (IX+5), 7
        LD (IX+6), 3
        LD (IX+11), 5
        LD (IX+13), 1 ; Slime tile
        JR .SE_INTENT

.SE_GOBLIN:
        LD (IX+4), 14
        LD (IX+5), 14
        LD (IX+6), 5
        LD (IX+11), 8
        LD (IX+13), 2 ; Skeleton/Goblin tile
        JR .SE_INTENT

.SE_KNIGHT:
        LD (IX+4), 24
        LD (IX+5), 24
        LD (IX+6), 8
        LD (IX+11), 12
        LD (IX+13), 7 ; Knight tile
        JR .SE_INTENT

.SE_ELITE:
        LD (IX+12), 0x01 ; elite flag
        LD (IX+11), 15
        LD (IX+13), 9 ; Golem/Elite tile
        LD A, (P_FLOOR)
        CP 6
        JR NC, .SE_EL8
        ; B4F Elite: HP 26, ATK 8
        LD (IX+4), 26
        LD (IX+5), 26
        LD (IX+6), 8
        JR .SE_INTENT
.SE_EL8:
        ; B8F Elite: HP 42, ATK 11
        LD (IX+4), 42
        LD (IX+5), 42
        LD (IX+6), 11

.SE_INTENT:
        CALL ENEMY_PICK_INTENT
        POP IX
        RET
