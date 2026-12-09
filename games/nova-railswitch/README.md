# NOVA: RAILSWITCH (MSX1 SCREEN 2 / 32KB Flat ROM)

An arcade railroad-switching survival game for **MSX1** (TMS9918A `SCREEN 2`, Z80A, AY-3-8910 PSG), built as a **32KB Flat ROM** (`build/nova_railswitch.rom`, 100% C-BIOS compatible) with a zero-dependency Python 3 build & verification toolchain.

## Gameplay Features
- **3 Train Speed Classes (Overtaking & Traffic Control)**:
  - **LOCAL (1.0×)**: Standard steady speed.
  - **EXPRESS (1.5×)**: High-speed train flashing White/Color every 8 frames — overtakes slower trains on shared tracks, forcing bypass routing!
  - **CARGO (0.75×)**: Slow heavy train that creates bottlenecks on mainlines.
- **Station Request & Combo Multiplier (`X1`–`X5`)**:
  - A pulsing white diamond target marks the currently requested station (20s window).
  - Routing a matching-color train through the requested station increments your **Combo (`X1`→`X5`)** and awards **double bonus (`+200 × LV × COMBO`)** with a bottom-bar notification (`** STATION COMBO X2! **`).
- **Close Call (Near-Miss) Bonus**:
  - Threading two trains past each other within `11–19 px` without colliding awards **`CLOSE CALL! +BONUS`** (`+250` points + sparkling PSG arpeggio SFX) and increments your Near-Miss counter.
- **Red Signal Hold Gimmick**:
  - Press `X` / `Z` / Joystick Button B to activate a 3-second **RED SIGNAL HOLD** at the currently selected switch, halting approaching trains at the junction edge so faster trains can clear crossings safely.
- **2 Game Modes & 3 Verified Rail Networks**:
  - **Modes** (toggle with `Left`/`Right` on Title): `ENDLESS` (unlimited survival) and `SHIFT 90S` (survive `01:30` for `SHIFT CLEAR!` with Rank `S`/`A`/`B`/`C`).
  - **Maps**: `1. GRAND LOOP`, `2. METRO CROSS`, `3. CHAOS YARD` (16×10 logical grids, all topology-verified).
- **Hybrid Controls**:
  - **Joystick 1 / Arrow Keys**: Spatial navigation to the nearest switch in that direction (or Map/Mode select on Title).
  - **SPACE / Joystick Button A**: Toggle selected switch.
  - **Keys `1`–`8`**: Direct instant toggle of Switch 1–8 (snaps cursor there).
  - **`X` / `Z` / Joystick Button B**: Toggle Red Signal Hold on the selected switch.
  - **`P` / `ESC`**: Pause / Resume (or return to Title from Result screen).
  - **`M`**: Mute / Unmute 3ch PSG BGM.

## Build & Verify
No external assemblers or SDKs are required (Python 3 only):

```bash
python3 tools/build.py
python3 tools/verify_rom.py
```

- Output ROM: `build/nova_railswitch.rom` (32,768 bytes, Entry `0x4010`, C-BIOS compatible — drag & drop onto **openMSX**).
- Verification screenshots: `build/screenshots/01_title.png` through `06_shift_clear.png`.
