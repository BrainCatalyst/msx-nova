# RUNUP (Working Title) — MSX1 Game Design Specification

- **Project Folder**: `/Users/tk/Desktop/MSX-NOVA/NOVA_RUNUP`
- **Target Hardware**: MSX1 (Z80A 3.58MHz / TMS9918A `SCREEN 2` / AY-3-8910 PSG)
- **Format**: 32KB Flat ROM (`0x4000–0xBFFF`, C-BIOS compatible)
- **In-Game UI**: English only (international release)
- **Status**: v0.2 — Core Spec Locked (Ready for Implementation)

---

## 1. Concept Overview

A split-screen vertical auto-runner where you control **two runners simultaneously** across twin parallel courses (Puyo Puyo-style left/right split):

- **Left Field (`MAIN`)**: Primary runner.
- **Right Field (`ECHO`)**: Subordinate runner that follows or mirrors your inputs with a dynamic **time lag (`LAG`)**.
- Both runners sprint upward continuously while obstacles scroll downward.
- Your goal is to maximize **Distance (`DIST` = Score)** as speed escalates in discrete stages.
- If **either** runner's HP reaches `0%`, the game ends immediately.

### Core Hook: Bidirectional Lag (Delay & Lead)
Starting from `LAG = 0 PT` (perfect sync), **HP difference and items** shift the timing offset in both directions:
- **Delay (`+LAG` / 遅れ)**: `MAIN` reacts immediately; `ECHO` executes the same input `N` frames later.
- **Lead (`-LAG` / 進み)**: `ECHO` reacts immediately; `MAIN` executes the same input `|N|` frames later (the subordinate runner effectively reacts *ahead* of the main runner).

---

## 2. Screen Layout (TMS9918A `SCREEN 2` — 32×24 Tiles / 256×192 px)

The 32-column tile grid is divided symmetrically around a 6-column central HUD divider:

```text
Col: 0  1          12 13    18 19         30 31
    ┌──┬────────────┬────────┬────────────┬──┐
  0 │##│            │  DIST  │            │##│
  1 │##│   LEFT     │ 00420m │   RIGHT    │##│
  2 │##│   TRACK    │        │   TRACK    │##│
  3 │##│   (MAIN)   │  SPD   │   (ECHO)   │##│
  4 │##│            │  LV 3  │            │##│
  5 │##│  12 tiles  │        │  12 tiles  │##│
  6 │##│   (96px)   │  MODE  │   (96px)   │##│
  7 │##│            │  MIRR  │            │##│
  8 │##│            │        │            │##│
  9 │##│            │  LAG   │            │##│
 10 │##│            │  +2 PT │            │##│
 11 │##│            │ [==| ] │            │##│
 12 │##│            │        │            │##│
 13 │##│            │  MAIN  │            │##│
 14 │##│            │  100%  │            │##│
 15 │##│            │        │            │##│
 16 │##│            │  ECHO  │            │##│
 17 │##│            │   80%  │            │##│
 18 │##│   [RUN]    │        │   [RUN]    │##│
 19 │##│            │  HI    │            │##│
 20 │##│            │ 01250m │            │##│
 21 │##│            │        │            │##│
 22 │##│            │  [M]   │            │##│
 23 │##└────────────┴────────┴────────────┴──┘
```

### Column Allocation
| Columns | Width | Role |
| :--- | :--- | :--- |
| `0` | 8 px | Left frame border |
| `1–12` | 96 px | **Left Track (`MAIN`)** — 4 logical lanes × 24 px (3 tiles/lane) |
| `13–18` | 48 px | **Center HUD Divider** — Distance, Speed LV, Stage Mode, Lag Points & Meter, Left/Right HP% |
| `19–30` | 96 px | **Right Track (`ECHO`)** — 4 logical lanes × 24 px (3 tiles/lane) |
| `31` | 8 px | Right frame border |

### Sprite Budget (TMS9918A 4-Sprites-Per-Scanline Safe)
- **Left Runner**: 2 hardware sprites (16×16 body + 16×16 ground shadow/accent).
- **Right Runner**: 2 hardware sprites (16×16 body + 16×16 ground shadow/accent).
- **Max sprites on runner scanline = 4** → zero 5th-sprite dropout.
- **Obstacles, road markings, and items**: Rendered on the `SCREEN 2` background tile layer using smooth vertical scroll steps so dense obstacle waves never flicker.

---

## 3. Controls & Actions (1-Button + Double-Tap)

Designed to play cleanly on a standard 1-button MSX joystick or keyboard.

| Input | Action | Behavior |
| :--- | :--- | :--- |
| **Left / Right** (Stick or `←` / `→`) | **Run / Steer** | Smooth horizontal movement within the 96px track (`2 px/frame` base). |
| **Button A** (`SPACE` / Trigger A) | **Jump** | Leaps into the air for `22 frames`. Clears **Low Obstacles** (hurdles, laser bars, pits). Runner sprite lifts upward while shadow remains on the track. |
| **Quick Double-Tap `←←` or `→→`** | **Side-Dash (横っ飛び)** | Triggered when the same direction is pressed twice within `10 frames`. Rapidly lunges `24 px` (1 full lane) in `8 frames` with a slight hop arc and brief `6-frame` cooldown. Ideal for dodging tall pillars or compensating for lag. |
| **`P` / `ESC`** | **Pause** | Freezes gameplay and mutes BGM. |
| **`M`** | **Mute Toggle** | Toggles PSG BGM/SFX on/off. |

### Input Ring Buffer Design (Zero Timing Drift)
To ensure double-taps never misfire due to lag, raw input decoding happens **before** entering the delay buffer:
1. Each frame (60 Hz), the input parser reads joystick/keyboard and detects edges + double-tap windows.
2. It writes a single decoded **Action Byte** into a 64-byte circular buffer `input_ring[64]` (`head = (head + 1) & 0x3F`):
   - `bit 0`: `MOVE_LEFT`
   - `bit 1`: `MOVE_RIGHT`
   - `bit 2`: `JUMP_TRIG` (1-frame rising edge)
   - `bit 3`: `DASH_L_TRIG` (1-frame rising edge)
   - `bit 4`: `DASH_R_TRIG` (1-frame rising edge)
3. Both runners consume decoded action bytes from the ring buffer according to `LAG`.

---

## 4. Bidirectional Lag System (`LAG` Points)

- **Lag Unit**: `1 PT = 3 frames` (`0.05s` at 60 Hz).
- **Range**: `-10 PT` to `+10 PT` (`-30` to `+30` frames / `-0.50s` to `+0.50s`), fitting cleanly inside the 64-byte ring buffer.
- **Total Lag Formula**:
  - `hp_lag_pts = (MAIN_HP - ECHO_HP) / 10` *(1 point per 10% HP difference)*
  - `target_lag_pts = clamp(hp_lag_pts + item_lag_pts, -10, +10)`
  - `target_lag_frames = target_lag_pts * 3`
- **Smooth Convergence**: Current `lag_frames` interpolates smoothly (`1 frame` every `4 game frames`) toward `target_lag_frames` so input timing never snaps abruptly.

### Read Index Rules
Let `head` be the current frame index in `input_ring[64]` and `F = lag_frames`:

| State | `LAG` Value | `MAIN` (Left) Reads | `ECHO` (Right) Reads | HUD Color |
| :--- | :--- | :--- | :--- | :--- |
| **SYNC** | `0 PT` (`F == 0`) | `ring[head]` | `ring[head]` | Cyan (`SYNC 0`) |
| **DELAY (遅れ)** | `+1` to `+10 PT` (`F > 0`) | `ring[head]` | `ring[(head - F) & 63]` | Yellow/Amber (`+X PT`) |
| **LEAD (進み)** | `-1` to `-10 PT` (`F < 0`) | `ring[(head - \|F\|) & 63]` | `ring[head]` | Light Red/Magenta (`-X PT`) |

### How HP Affects Lag (HP差10%ごとに1ポイントズレ)
Whichever runner has lower HP responds more slowly:
- **Max HP**: `100%` per runner (`MAIN` and `ECHO` tracked independently in `10%` steps).
- **Obstacle Damage**: `-10% HP` per hit (with `45 frames` of invulnerability blinking on the hit runner).
- **1:1 Lag Shift**:
  - If `MAIN = 100%`, `ECHO = 80%` → HP diff = `+20%` → **`+2 PT` Delay** (`ECHO` lags by `6 frames`).
  - If `MAIN = 70%`, `ECHO = 100%` → HP diff = `-30%` → **`-3 PT` Lead** (`MAIN` lags by `9 frames`, so `ECHO` reacts first).
  - Equal HP (`diff = 0%`) → `hp_lag_pts = 0`.

### How Items Affect Lag & HP
Items spawn on the tracks and take effect immediately when collected by either runner:

| Item | Visual | Effect |
| :--- | :--- | :--- |
| **SYNC CORE** | Cyan Diamond | Resets `item_lag_pts = 0` (clears item-induced drift). |
| **LAG WEIGHT (`+`)** | Amber Hourglass | Adds **`+2 PT`** to `item_lag_pts` (more Delay on `ECHO`). |
| **PHASE SPARK (`-`)** | Magenta Bolt | Adds **`-2 PT`** to `item_lag_pts` (more Lead on `ECHO` / Delay on `MAIN`). |
| **MED KIT (`+HP`)** | Green Cross | Restores **`+10% HP`** to the runner that picks it up (up to `100%`), also shifting `hp_lag_pts` by `1 PT` back toward balance. |

---

## 5. Stage Modes (Title Screen Select)

Selectable directly on the Title Screen (`←` / `→` or `↑` / `↓`):

1. **`NORMAL` (Non-Mirrored / Same Stage)**
   - Left and Right tracks spawn **identical** obstacle and item layouts.
   - `ECHO` executes the same directional inputs as `MAIN` (shifted by `LAG`).
   - At `LAG = 0 PT`, both tracks clear cleanly in lockstep; as HP differences or items shift `LAG`, you must manage staggered timings.

2. **`MIRROR` (Mirrored Stage)**
   - Right track layout is **horizontally mirrored** (`lane_right = 3 - lane_left`).
   - `ECHO`'s horizontal inputs are mirrored (`LEFT ↔ RIGHT`, `DASH_L ↔ DASH_R`) so `LAG = 0 PT` remains a clean sync baseline, while non-zero `LAG` challenges both spatial mirroring and timing offset.

---

## 6. Obstacles & Course Generation

Each track is 4 lanes wide (`L0, L1, L2, L3`), allowing clear visual readability on MSX1:

| Obstacle | Width | Clear Method | Visual |
| :--- | :--- | :--- | :--- |
| **LOW BARRIER / HURDLE** | 2–3 lanes | **Jump (Btn A)** or steer around | Yellow/Black striped low rail |
| **TALL PILLAR** | 1–2 lanes | **Steer** or **Side-Dash (`←←`/`→→`)** (cannot jump over) | Solid gray/red vertical block |
| **WIDE GATE** | 3 lanes (1-lane gap) | **Side-Dash** into the open lane | Twin pillars + open gap |
| **CRACKED PIT** | 1–2 lanes | **Jump** or steer around | Dark floor chasm |

### Fairness Guarantees (Procedural Generator)
- Every spawned obstacle row leaves at least **1 fully open lane** (or a jumpable low barrier across all lanes).
- Minimum vertical spacing between consecutive obstacle waves scales with `SPD` level so that even at `|LAG| = 10 PT` (`0.50s`), a player can physically react and clear both tracks.
- **No Unavoidable Combos**: Tall Pillars never spawn directly adjacent to an unavoidable opposite-side wall within the recovery window of a Jump or Side-Dash.

---

## 7. Scoring, Speed Progression & Game Over

- **Score = Distance (`DIST`)**: Increments continuously in meters (`00000m`–`99999m`) directly proportional to forward distance traveled.
- **Speed Tiers (`SPD LV 1` → `LV 8`)**:
  - Every **`200m`**, speed increases by 1 tier (up to `LV 8`).
  - Each tier increases scroll speed and slightly tightens obstacle wave intervals.
  - Tier-up triggers a brief `SPEED UP!` flash in the center HUD and a rising PSG arpeggio.

| Speed Tier | Distance Range | Scroll Rate (px/sec approx.) | Wave Interval |
| :--- | :--- | :--- | :--- |
| `LV 1` | `0–199m` | ~60 px/s | Wide (Intro) |
| `LV 2` | `200–399m` | ~75 px/s | Standard |
| `LV 3` | `400–599m` | ~90 px/s | Standard |
| `LV 4` | `600–799m` | ~105 px/s | Brisk |
| `LV 5` | `800–999m` | ~120 px/s | Brisk |
| `LV 6` | `1000–1199m` | ~135 px/s | Fast |
| `LV 7` | `1200–1399m` | ~150 px/s | Intense |
| `LV 8` | `1400m+` | ~165 px/s | Max Speed |

- **Game Over**:
  - Triggered immediately when `MAIN_HP == 0%` **or** `ECHO_HP == 0%`.
  - Result overlay displays: Which runner fell (`MAIN DOWN` / `ECHO DOWN`), final `DIST`, reached `SPD LV`, mode (`NORMAL` / `MIRROR`), and `HI-SCORE` (session-persistent in RAM).
  - Press `SPACE` / Button A for instant restart (short playtest loop).

---

## 8. Audio Plan (AY-3-8910 PSG)

- **Channel A & B**: Driving, minimalist 2-voice chiptune runner BGM (tempo steps up slightly at each `SPD LV`).
- **Channel C**: Priority SFX channel:
  - Jump (rising pitch sweep)
  - Side-Dash (short noise + crisp high-pitch zip)
  - Left Hit vs. Right Hit (distinct pitch crunch so you can hear *which* side took damage without looking away)
  - Item Pickup (Sync = clear bell chord, Lag Shift = warble, Med = 2-note heal)
  - Speed Up (4-note rising arpeggio)
  - Game Over (descending minor cadence)

---

## 9. Technical & Build Plan (MSX1 32KB Flat ROM)

- **Toolchain**: Zero-dependency Python 3 assembler/builder (`tools/build.py` + `tools/verify_rom.py`), producing `build/runup.rom` (32,768 bytes, `AB` ROM header at `0x4000`, C-BIOS compatible).
- **RAM Budget (`0xC000–0xDFFF`)**:
  - `input_ring[64]`: 64 bytes
  - Left & Right track tile map buffers (12×24 × 2): 576 bytes
  - Runner structs, RNG state, HUD dirty flags, PSG driver state: < 256 bytes
  - Total RAM usage: < 1 KB (safe on 8KB/16KB MSX1).

---

## 10. Confirmed Decisions

- **Working Title**: `RUNUP`
- **Title Screen Select**: `NORMAL` (Non-Mirrored) vs. `MIRROR` (Mirrored)
- **Lag Calculation**: `1 PT` (`3 frames` / `0.05s`) per `10%` HP difference (`(MAIN_HP - ECHO_HP) / 10`), combined with item lag modifiers (`-10 PT` to `+10 PT` clamped)
- **Controls**: 1-button complete (`Button A` = Jump, double-tap `←←` / `→→` = Side-Dash)
- **Next Step**: Build MSX1 32KB Flat ROM prototype (`tools/build.py` → `build/runup.rom`) and verify on openMSX / C-BIOS.
