# ADVENTURES OF NOVA: ARCADIA RUINS — Official Manual (MSXdev2026 Edition)

**Title**: ADVENTURES OF NOVA: ARCADIA RUINS  
**Author / Copyright**: TAK.H / MSX-MAGAZINE.COM (`(C) 2022,2026 MSX-MAGAZINE.COM`)  
**Target Hardware**: MSX1 / MSX2 / MSX2+ / turboR  
**Media / Format**: 32KB Cartridge ROM (`arcadia.rom`, 0x4000–0xBFFF)  
**Minimum Requirements**: 16KB RAM, TMS9918A VDP (SCREEN 2), AY-3-8910 PSG  
**Input**: Keyboard  
**Genre**: Asymmetric Puzzle-Tactics (12 Curated Stages × EASY / HARD = 24 Challenges)

---

## 1. Story
Long ago, the idyllic realm of **Arcadia** fell into ruin and was seized by the **Reaper** and its monstrous legions.  
You guide **Nova**, a young summoner armed only with a staff of transposition (`SWAP`) and three loyal beasts.  
Using terrain, movement asymmetry, and ancient **Yellow Orbs** of evolution, outsmart the enemy formations and defeat every Reaper to reclaim the Arcadia Ruins!

---

## 2. Controls

### Title Screen
- **UP / DOWN**: Switch between `STAGE` (`01`–`12`) and `MODE` (`EASY` / `HARD`)
- **LEFT / RIGHT**: Change starting stage number or toggle difficulty
- **SPACE / ENTER**: Start game

### In-Game (Keyboard Controls)
- **Cursor Keys**: Move cursor on the 9×5 board
- **SPACE / Z**: Select ally unit / Confirm move (Cyan) or attack (Red)
- **ESC**: Open Context Command Menu (`SWAP`, `WAIT`, `CANCEL`, `END TRN`, `RESET`)
  - **SWAP**: Swap Nova's position with an adjacent Ally or Orb (once per turn)
  - **WAIT**: End selected unit's action in place
  - **CANCEL**: Deselect unit
  - **END TRN**: End Player Turn and begin Enemy Turn
  - **RESET**: Restart the current stage

---

## 3. Difficulty Modes (`EASY` / `HARD`)

| Feature | EASY MODE | HARD MODE |
| :--- | :--- | :--- |
| **PAR Turn Limit** | Continue even if you exceed PAR (`OVER PAR`) | **Strict limit** — exceeding PAR causes `TIME UP!` Game Over |
| **Evolved Beast Hit** | **Devolves back to Normal** (absorbs 1 hit) | **Defeated in 1 hit** |
| **Threat Warning** | Highlights enemy-adjacent danger tiles in red (when no unit is selected) | **No warning highlights** |

---

## 4. Ally Units & Orb Evolution

Landing on a **Yellow Orb (`ORB`)** (via movement or melee advance) immediately evolves a `[NORMAL]` Beast into its `[EVOLVED]` form **and grants an instant EXTRA ACTION** in the same turn.

| Role | Unit | Move | Attack & Special Ability |
| :--- | :--- | :---: | :--- |
| **Leader** | **NOVA** | 2 | Non-combat. Can **SWAP** positions with 1 orthogonally adjacent Ally or Orb (once per turn). Game Over if Nova falls. |
| **Normal** | **WOLF** | 3 | Adjacent melee attack (1 tile). |
| **Evolved** | **FENRIR** | **4** | **LEAP**: Jumps over 1 adjacent Wall, Pit, or unit onto open Floor (or onto an enemy to attack). |
| **Normal** | **HAWK** | 3 | **Water Flight**: Can move over and land on **Pits (`O`)**. |
| **Evolved** | **PHOENIX** | 3 | **Wall Flight**: Flies over **Pits (`O`) and Walls (`#`, `-`, `L`, `J`, `r`, `7`)** (cannot land on Walls). |
| **Normal** | **LIZARD** | 2 | **Forward Breath**: Ranged attack **2 tiles straight ahead (`+X`)**; melee (1 tile) if attacking Up, Down, or Behind. |
| **Evolved** | **DRAGON** | 2 | **Piercing Breath**: Ranged attack **3 tiles straight ahead (`+X`)**, piercing through all enemies in the row; melee (1 tile) Up/Down/Behind. |

---

## 5. Enemy Units & Deterministic AI

All enemies move **1 tile per turn** and act in fixed roster order. Enemy AI is 100% deterministic—read their moves ahead like a chess puzzle!

| Enemy | Defense Trait | Deterministic AI Behavior |
| :--- | :--- | :--- |
| **GOBLIN** | None (vulnerable from front) | Attacks adjacent ally; otherwise steps 1 tile closer to nearest ally (avoids Walls & Pits). |
| **GARGOYLE** | **Blocks unevolved frontal (`+X`) attacks** | Attacks adjacent ally; otherwise steps toward the front tile `(Reaper.x - 1, Reaper.y)` to shield the Boss. |
| **GHOST** | **Phases through Walls & Pits** | Attacks adjacent ally; otherwise steps 1 tile closer to nearest ally ignoring Walls & Pits. |
| **REAPER (Boss)** | **Blocks unevolved frontal (`+X`) attacks** | **Holds Position**: Never advances; only counter-attacks if an ally ends adjacent to it. |

---

## 6. Terrain & Areas

- **FLOOR**: Open to all units.
- **PIT (`O`)**: Passable only by `HAWK`, `PHOENIX`, and `GHOST` (`FENRIR` can leap over).
- **SLIM WALLS (`#`, `-`, `L`, `J`, `r`, `7`)**: Impassable on foot; `PHOENIX` and `GHOST` can pass over (`FENRIR` can leap over). Ranged breath shoots over slim walls along the same horizontal row.

| Stages | Area | 3-Voice PSG BGM Scale | Enemy Color |
| :--- | :--- | :--- | :--- |
| **01–02** | Area 1: Persia | Hijaz Kar | Cyan |
| **03–04** | Area 2: Egypt | Double Harmonic | Dark Yellow |
| **05–06** | Area 3: China | Gong / Yo Pentatonic | Magenta |
| **07–08** | Area 4: Japan | In-sen Pentatonic | Dark Red |
| **09–10** | Area 5: Celtic | G Dorian | Green |
| **11–12 (FINAL)** | **Final: Arcadia** | **D Harmonic Minor Finale** | **White** |

---

## 7. Credits
- **Design, Code, Pixel Art, Music**: TAK.H / MSX-MAGAZINE.COM
- **MSXdev2026 Entry** — Built with SDCC (Z80) for 16KB RAM / 32KB ROM MSX1.
