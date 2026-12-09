# Top-Down 16 Chars Starter
**Version 0.1** - by SpriteFoundry

Three animated characters for 16x16 top-down games, each one animated in
**all four facing directions** (down, left, right, up) for **every**
animated state. PNG frames and PNG sheets - never GIF-only.

* **3 archetypes**: Hero, Villager, Rogue
* **2 states**: `idle`, `walk`
* **4 directions per state**: down, left, right, up - no state is missing
* every frame is exactly **16x16 px**, RGBA, hard-edged (no anti-aliasing,
  no semi-transparent pixels)
* every colour in every frame is one of the **45 colours of Pack 1's
  palette** (Top-Down 16 Starter) - not a similar palette, the same one,
  so these characters drop straight into Pack 1 maps
* **120 frame PNGs** in `chars/`, plus 6 per-animation sheets, one combined
  sheet with a CSV index, and a labelled zoom contact sheet

## Contents

| Folder | Files | What it is |
|---|---|---|
| `chars/` | 120 | one PNG per frame: `chars/<archetype>/<state>/<direction>/frame_NN.png` |
| `sheets/` | 9 | one sheet per archetype+state (a row per direction), the combined sheet + CSV, the palette chart |
| `preview/` | 3 | itch cover, hero image, labelled zoom contact sheet |
| `tools/` | 3 | `build_pack.py` (regenerates every frame and sheet), `verify_pack.py` (re-checks every file), `palette_reference.txt` |
| root | 2 | `README.md`, `LICENSE.txt` |

## States, directions, frame counts and playback FPS

Every state ships all four directions. This is the whole point of the pack:

| State | Frames per direction | Playback FPS | Directions shipped | Coverage |
|---|---|---|---|---|
| `idle` | 4 | 4 | `down`, `left`, `right`, `up` | 4 of 4 |
| `walk` | 6 | 8 | `down`, `left`, `right`, `up` | 4 of 4 |

Frame 1 is the first file in each folder (`frame_01.png`). Play the
frames in order and repeat: frame 1 follows the last frame. A 6-frame walk
at 8 fps is 0.75 s per cycle.

## Archetypes

| Archetype | Folder | States | Frames per direction | Frame PNGs |
|---|---|---|---|---|
| `hero` (Hero) | `chars/hero/` | `idle`, `walk` | 10 | 40 |
| `villager` (Villager) | `chars/villager/` | `idle`, `walk` | 10 | 40 |
| `rogue` (Rogue) | `chars/rogue/` | `idle`, `walk` | 10 | 40 |

## Slicing geometry, in numbers

* **Every frame is exactly 16x16 px**, RGBA. No padding, no margin, no spacing.
* Each frame is its own file, so no slicing is needed for the frame folders.
* **Per-animation sheets** (`sheets/<archetype>_<state>_sheet.png`):
  one column per frame, **one row per direction**, no margin, no spacing,
  cell = 16x16. **Row order is always down, left, right, up** (row 1 = down).
  A walk sheet is therefore 6 columns x 4 rows = 96x64 px.
* **Combined sheet** `sheets/combined_chars_sheet.png`: **6 columns x 24 rows
  = 96x384 px**, cell 16x16, pitch 16 px both ways, no margin. Rows run
  archetype by archetype, and inside an archetype one row per state, and
  inside a state one row per direction in the order down, left, right, up.
  A row of a shorter state (idle, 4 frames) uses the first 4 of the 6
  columns; the rest of that row is empty. Every populated cell is listed
  with its exact `x, y, width, height` in `sheets/combined_chars_sheet.csv`,
  columns `index,file,col,row,x,y,width,height` (`file` is the frame PNG
  this cell duplicates, relative to the pack root).
* The frame PNGs are the source of truth: every sheet is pasted from them,
  and `tools/verify_pack.py` re-checks every sheet cell against its frame
  file pixel by pixel, so the sheets and the per-frame folders cannot
  disagree.

## File index - what each file is, and where you can see it

* `preview/contact_sheet_zoom.png` shows every frame of every animation at
  5x, with the archetype, state, FPS, direction and frame number printed
  on it. Any filename below can be found on that one image.
* `preview/hero_1280x720.png` and `preview/cover_630x500.png` show the
  characters standing on a crop of Pack 1's demo map.

| Path | What it is | Appears in |
|---|---|---|
| `chars/hero/idle/down/frame_01.png` ... `frame_04.png` | Hero, idle, facing down - 4 frames | contact sheet: "HERO - IDLE" block, DOWN row |
| `chars/hero/idle/left/frame_01.png` ... `frame_04.png` | Hero, idle, facing left - 4 frames | contact sheet: "HERO - IDLE" block, LEFT row |
| `chars/hero/idle/right/frame_01.png` ... `frame_04.png` | Hero, idle, facing right - 4 frames | contact sheet: "HERO - IDLE" block, RIGHT row |
| `chars/hero/idle/up/frame_01.png` ... `frame_04.png` | Hero, idle, facing up - 4 frames | contact sheet: "HERO - IDLE" block, UP row |
| `chars/hero/walk/down/frame_01.png` ... `frame_06.png` | Hero, walk, facing down - 6 frames | contact sheet: "HERO - WALK" block, DOWN row |
| `chars/hero/walk/left/frame_01.png` ... `frame_06.png` | Hero, walk, facing left - 6 frames | contact sheet: "HERO - WALK" block, LEFT row |
| `chars/hero/walk/right/frame_01.png` ... `frame_06.png` | Hero, walk, facing right - 6 frames | contact sheet: "HERO - WALK" block, RIGHT row |
| `chars/hero/walk/up/frame_01.png` ... `frame_06.png` | Hero, walk, facing up - 6 frames | contact sheet: "HERO - WALK" block, UP row |
| `chars/villager/idle/down/frame_01.png` ... `frame_04.png` | Villager, idle, facing down - 4 frames | contact sheet: "VILLAGER - IDLE" block, DOWN row |
| `chars/villager/idle/left/frame_01.png` ... `frame_04.png` | Villager, idle, facing left - 4 frames | contact sheet: "VILLAGER - IDLE" block, LEFT row |
| `chars/villager/idle/right/frame_01.png` ... `frame_04.png` | Villager, idle, facing right - 4 frames | contact sheet: "VILLAGER - IDLE" block, RIGHT row |
| `chars/villager/idle/up/frame_01.png` ... `frame_04.png` | Villager, idle, facing up - 4 frames | contact sheet: "VILLAGER - IDLE" block, UP row |
| `chars/villager/walk/down/frame_01.png` ... `frame_06.png` | Villager, walk, facing down - 6 frames | contact sheet: "VILLAGER - WALK" block, DOWN row |
| `chars/villager/walk/left/frame_01.png` ... `frame_06.png` | Villager, walk, facing left - 6 frames | contact sheet: "VILLAGER - WALK" block, LEFT row |
| `chars/villager/walk/right/frame_01.png` ... `frame_06.png` | Villager, walk, facing right - 6 frames | contact sheet: "VILLAGER - WALK" block, RIGHT row |
| `chars/villager/walk/up/frame_01.png` ... `frame_06.png` | Villager, walk, facing up - 6 frames | contact sheet: "VILLAGER - WALK" block, UP row |
| `chars/rogue/idle/down/frame_01.png` ... `frame_04.png` | Rogue, idle, facing down - 4 frames | contact sheet: "ROGUE - IDLE" block, DOWN row |
| `chars/rogue/idle/left/frame_01.png` ... `frame_04.png` | Rogue, idle, facing left - 4 frames | contact sheet: "ROGUE - IDLE" block, LEFT row |
| `chars/rogue/idle/right/frame_01.png` ... `frame_04.png` | Rogue, idle, facing right - 4 frames | contact sheet: "ROGUE - IDLE" block, RIGHT row |
| `chars/rogue/idle/up/frame_01.png` ... `frame_04.png` | Rogue, idle, facing up - 4 frames | contact sheet: "ROGUE - IDLE" block, UP row |
| `chars/rogue/walk/down/frame_01.png` ... `frame_06.png` | Rogue, walk, facing down - 6 frames | contact sheet: "ROGUE - WALK" block, DOWN row |
| `chars/rogue/walk/left/frame_01.png` ... `frame_06.png` | Rogue, walk, facing left - 6 frames | contact sheet: "ROGUE - WALK" block, LEFT row |
| `chars/rogue/walk/right/frame_01.png` ... `frame_06.png` | Rogue, walk, facing right - 6 frames | contact sheet: "ROGUE - WALK" block, RIGHT row |
| `chars/rogue/walk/up/frame_01.png` ... `frame_06.png` | Rogue, walk, facing up - 6 frames | contact sheet: "ROGUE - WALK" block, UP row |
| `sheets/hero_idle_sheet.png` | hero idle sheet - 4 columns x 4 rows, row order down, left, right, up, 64x64 px | contact sheet: "HERO - IDLE" block |
| `sheets/hero_walk_sheet.png` | hero walk sheet - 6 columns x 4 rows, row order down, left, right, up, 96x64 px | contact sheet: "HERO - WALK" block |
| `sheets/villager_idle_sheet.png` | villager idle sheet - 4 columns x 4 rows, row order down, left, right, up, 64x64 px | contact sheet: "VILLAGER - IDLE" block |
| `sheets/villager_walk_sheet.png` | villager walk sheet - 6 columns x 4 rows, row order down, left, right, up, 96x64 px | contact sheet: "VILLAGER - WALK" block |
| `sheets/rogue_idle_sheet.png` | rogue idle sheet - 4 columns x 4 rows, row order down, left, right, up, 64x64 px | contact sheet: "ROGUE - IDLE" block |
| `sheets/rogue_walk_sheet.png` | rogue walk sheet - 6 columns x 4 rows, row order down, left, right, up, 96x64 px | contact sheet: "ROGUE - WALK" block |
| `sheets/combined_chars_sheet.png` | all 120 frames on one sheet, 6 columns x 24 rows | not shown in a preview; documented above and in the CSV |
| `sheets/combined_chars_sheet.csv` | the exact `x, y, width, height` of every cell in the combined sheet | - |
| `sheets/palette.png` | the 45-colour palette chart, 128x96 px | - |
| `preview/cover_630x500.png` | itch cover image (Pack 1 map backdrop) | is a preview image |
| `preview/hero_1280x720.png` | hero image, 3 archetypes x 4 directions at 8x (Pack 1 map backdrop) | is a preview image |
| `preview/contact_sheet_zoom.png` | every animation, frame by frame, labelled (756x2756) | is a preview image |
| `tools/build_pack.py` | regenerates every frame, sheet and preview from code | - |
| `tools/verify_pack.py` | re-checks size, palette, alpha, coverage, sheets vs frames, README vs disk | - |
| `tools/palette_reference.txt` | the palette Pack 1 uses, frozen from Pack 1's own builder | - |
| `README.md` | this file | - |
| `LICENSE.txt` | the SpriteFoundry asset licence | - |

## Licence - the questions buyers actually ask

The full text is `LICENSE.txt`. In plain English:

| Question | Answer |
|---|---|
| Can I use these in a commercial game? | **Yes**, including a game you sell. |
| Can I ship on Google Play / the App Store / Steam / itch.io? | **Yes**, any storefront. |
| Do I have to credit SpriteFoundry? | **No** - credit is appreciated, never required. |
| Can I modify, recolour, edit or slice the art? | **Yes**, and you may mix it with your own art. |
| Can I redistribute or resell the assets, modified or not? | **No** - not on their own, not inside another asset pack, template or asset store upload. |
| Can I build a game that looks like our preview images? | **Yes.** The layouts on `preview/cover_630x500.png`, `preview/hero_1280x720.png` and the contact sheet are demo compositions, and you may recreate them - or anything like them - in a shipped game. |
| Can I use these in an AI/ML training dataset? | **No.** |
| Do the same rights apply to every tier? | **Yes** - identical rights, free or paid. |

## Palette and Pack 1 compatibility

This pack paints with the **same 45 colours as Pack 1, Top-Down 16 Starter** -
not a similar palette, the same one. Every colour in every frame is one of
those 45 values, read from Pack 1's own pack builder at build time (`topdown16-complete/tools/build_pack.py (md5 44f025a197a24bcfa2b50b8ed01ec3f7)`).
This version uses 22 of the 45: the frames are a subset, not the whole set.
`sheets/palette.png` charts all 45, so a colour you need in order to recolour
or extend a character by hand is already in the set.
`tools/verify_pack.py` re-reads Pack 1's palette and fails if a single
pixel is outside it, so a character always reads as part of the same
world: drop these frames onto a Pack 1 grass, dirt, stone or wood map and
nothing clashes.

## Rebuild from source

Standard library only, no pip installs, no image libraries:

```
python3 tools/build_pack.py     # rebuild every frame, sheet and preview
python3 tools/verify_pack.py    # re-check every file, exit 0 = all pass
```

Previews are composited over a crop of Pack 1's demo map when that pack is
next to this one; without it they are composited over a flat background,
and the frames and sheets are byte-identical either way.
