==============================================================================
  ADVENTURES OF NOVA: ARCADIA RUINS  -  MSXdev2026 Submission Readme / Manual
==============================================================================

  Title     : ADVENTURES OF NOVA: ARCADIA RUINS
  Author    : TAK.H / MSX-MAGAZINE.COM
  Copyright : (C) 2022,2026 MSX-MAGAZINE.COM
  Format    : 32KB Cartridge ROM (arcadia.rom)
  Hardware  : MSX1 or higher, 16KB RAM minimum, TMS9918A (SCREEN 2), PSG
  Stages    : 12 Curated Stages (2 x 5 Areas + 2 Final) x EASY / HARD

------------------------------------------------------------------------------
1. OBJECTIVE
------------------------------------------------------------------------------
Outsmart deterministic enemy formations on a 9x5 grid and defeat every
REAPER (Enemy General) within the stage's PAR turns.
If NOVA (your green-hooded summoner) is defeated, the stage fails.

------------------------------------------------------------------------------
2. CONTROLS
------------------------------------------------------------------------------
[Title Screen]
  UP / DOWN         : Select STAGE or MODE row
  LEFT / RIGHT      : Change Stage (01-12) or Mode (EASY / HARD)
  SPACE / ENTER     : Start Game

[In-Game (Keyboard)]
  Cursor Keys       : Move Cursor
  SPACE / Z         : Select Ally / Confirm Move (Cyan) or Attack (Red)
  ESC               : Open Command Menu (SWAP / WAIT / CANCEL / END TRN / RESET)

------------------------------------------------------------------------------
3. EASY vs HARD MODE
------------------------------------------------------------------------------
  EASY MODE :
    - Continue playing even after exceeding PAR turns (OVER PAR)
    - Evolved beasts devolve back to Normal when hit (1 extra hit buffer)
    - Enemy-adjacent threat tiles are highlighted in red when idle
  HARD MODE :
    - Game Over (TIME UP!) if you exceed PAR turns
    - Evolved beasts are defeated in 1 hit
    - No threat-tile highlights

------------------------------------------------------------------------------
4. ALLY UNITS & YELLOW ORB EVOLUTION
------------------------------------------------------------------------------
Landing on a Yellow ORB evolves a [NORMAL] beast into its [EVOLVED] form AND
immediately resets its action flag (grants an instant EXTRA ACTION)!

  NOVA     : Move 2 | Non-combat | SWAP with adjacent Ally or Orb (1/turn)
  WOLF     : Move 3 | Melee 1   -->  FENRIR  : Move 4 | LEAP over 1 obstacle
  HAWK    : Move 3 | Flies Pit -->  PHOENIX : Move 3 | Flies Pit & Wall
  LIZARD   : Move 2 | +X Breath 2 -> DRAGON  : Move 2 | +X Piercing Breath 3
             (Lizard & Dragon use Melee 1 when attacking Up, Down, or Behind)

------------------------------------------------------------------------------
5. ENEMY UNITS & DETERMINISTIC AI (All enemies move 1 tile/turn)
------------------------------------------------------------------------------
  GOBLIN   : Attacks adjacent ally; else advances 1 tile toward nearest ally.
  GARGOYLE : Blocks unevolved frontal (+X) attacks! Guards Reaper's front.
  GHOST    : Phases through Walls & Pits; advances toward nearest ally.
  REAPER   : Boss. Blocks unevolved frontal (+X) attacks. Holds position.

------------------------------------------------------------------------------
6. AREAS & 3-VOICE PSG MUSIC
------------------------------------------------------------------------------
  Stages 01-02 : Area 1 Persia  (Hijaz Kar)          - Cyan enemies
  Stages 03-04 : Area 2 Egypt   (Double Harmonic)    - Gold enemies
  Stages 05-06 : Area 3 China   (Gong Pentatonic)    - Magenta enemies
  Stages 07-08 : Area 4 Japan   (In-sen Pentatonic)  - Dark Red enemies
  Stages 09-10 : Area 5 Celtic  (G Dorian)           - Green enemies
  Stages 11-12 : FINAL  Arcadia (D Harm. Minor)      - White enemies
==============================================================================
