#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Phase 5 PSG 3ch (AY-3-8910) BGM Music Table Generator
=====================================================================
Generates `assets/dq1_bgm_data.inc` (placed in ROM Bank 15) containing 8 original
DQ1-inspired 3-channel (Lead + Harmony/Arp + Bass) compositions tuned precisely
to MSX PSG clock (1,789,772.5 Hz / 16 / freq):
  0: Title Overture (Heroic C-major march, 32 steps)
  1: Tantegel Castle (Baroque G-major royal minuet, 32 steps)
  2: Town & Village (Warm F-major pastoral theme, 32 steps)
  3: Alefgard Overworld (Sweeping D-minor/F-major field adventure, 64 steps)
  4: Dark Dungeon & Charlock (Ominous C-minor chromatic descent, 32 steps)
  5: Normal Battle (Fast driving A-minor combat, 32 steps)
  6: Boss / Dragonlord Battle (Intense E-minor final clash, 32 steps)
  7: Ending Theme (Triumphant C-major grand finale, 64 steps)
"""
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT_DIR, "assets", "dq1_bgm_data.inc")

PSG_CLOCK = 1789772.5

NOTE_SEMITONES = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10, "B": 11,
}


def note_to_period(name):
    """Convert note name (e.g. 'A4', 'F#3', 'R' for rest, '-' for tie/sustain) to 12-bit PSG period."""
    if name == "R":
        return 0x0000
    if name == "-":
        return 0xFFFF  # sustain previous note
    if len(name) >= 2 and name[1] in ("#", "b"):
        pitch, octave = name[:2], int(name[2:])
    else:
        pitch, octave = name[0], int(name[1:])
    midi = (octave + 1) * 12 + NOTE_SEMITONES[pitch]
    freq = 440.0 * (2.0 ** ((midi - 69) / 12.0))
    period = int(round(PSG_CLOCK / (16.0 * freq)))
    return max(1, min(0x0FFF, period))


SONGS = [
    # 0: Title Overture (Heroic C-major fanfare & march, tempo=11 frames/step)
    {
        "name": "Bgm0_Title",
        "tempo": 11,
        "vol": (11, 8, 9),
        "chA": [
            "G4", "C5", "-", "E5", "G5", "-", "E5", "C5",
            "A4", "D5", "-", "F5", "E5", "-", "D5", "R",
            "G4", "C5", "D5", "E5", "G5", "-", "A5", "G5",
            "F5", "E5", "D5", "B4", "C5", "-", "-", "R",
        ],
        "chB": [
            "E4", "G4", "-", "C5", "E5", "-", "C5", "G4",
            "F4", "A4", "-", "D5", "C5", "-", "B4", "R",
            "E4", "G4", "B4", "C5", "E5", "-", "F5", "E5",
            "D5", "C5", "B4", "G4", "E4", "G4", "C5", "R",
        ],
        "chC": [
            "C3", "G2", "C3", "G2", "C3", "G2", "C3", "E3",
            "F3", "C3", "D3", "A2", "G2", "B2", "D3", "G2",
            "C3", "G2", "E3", "C3", "G2", "C3", "F3", "C3",
            "D3", "F3", "G2", "B2", "C3", "G2", "C3", "R",
        ],
    },
    # 1: Tantegel Castle (Baroque G-major royal minuet, tempo=12)
    {
        "name": "Bgm1_Castle",
        "tempo": 12,
        "vol": (10, 7, 8),
        "chA": [
            "D5", "G4", "A4", "B4", "C5", "D5", "G4", "-",
            "E5", "C5", "D5", "E5", "F#5", "G5", "D5", "-",
            "C5", "D5", "C5", "B4", "A4", "B4", "A4", "G4",
            "F#4", "G4", "A4", "D4", "G4", "-", "-", "R",
        ],
        "chB": [
            "B4", "D4", "F#4", "G4", "A4", "B4", "D4", "B4",
            "C5", "E4", "G4", "C5", "A4", "D5", "B4", "G4",
            "A4", "F#4", "A4", "G4", "F#4", "G4", "E4", "D4",
            "D4", "E4", "F#4", "C4", "B3", "D4", "G4", "R",
        ],
        "chC": [
            "G2", "D3", "B2", "G2", "A2", "D3", "G2", "B2",
            "C3", "G2", "E3", "C3", "D3", "A2", "G2", "B2",
            "A2", "D3", "F#2", "G2", "D3", "G2", "C3", "B2",
            "A2", "B2", "C3", "D3", "G2", "D3", "G2", "R",
        ],
    },
    # 2: Town & Village (Warm F-major pastoral melody, tempo=11)
    {
        "name": "Bgm2_Town",
        "tempo": 11,
        "vol": (10, 7, 8),
        "chA": [
            "C5", "A4", "F4", "A4", "Bb4", "C5", "D5", "-",
            "C5", "A4", "G4", "F4", "G4", "-", "A4", "R",
            "C5", "D5", "E5", "F5", "D5", "C5", "A4", "G4",
            "A4", "Bb4", "A4", "G4", "F4", "-", "-", "R",
        ],
        "chB": [
            "A4", "F4", "C4", "F4", "G4", "A4", "Bb4", "F4",
            "A4", "F4", "E4", "D4", "E4", "G4", "F4", "R",
            "A4", "Bb4", "C5", "A4", "Bb4", "A4", "F4", "E4",
            "F4", "G4", "F4", "E4", "C4", "A4", "F4", "R",
        ],
        "chC": [
            "F2", "C3", "A2", "C3", "Bb2", "F3", "Bb2", "D3",
            "F2", "C3", "C3", "G2", "C3", "E3", "F2", "C3",
            "F2", "C3", "A2", "F2", "Bb2", "F2", "C3", "G2",
            "F2", "Bb2", "C3", "C3", "F2", "C3", "F2", "R",
        ],
    },
    # 3: Alefgard Overworld (Sweeping 64-step heroic field theme, tempo=11)
    {
        "name": "Bgm3_Field",
        "tempo": 11,
        "vol": (11, 8, 9),
        "chA": [
            # Section A (D minor heroic)
            "A4", "D5", "-", "E5", "F5", "-", "E5", "D5",
            "C5", "A4", "-", "G4", "A4", "-", "-", "R",
            "A4", "D5", "E5", "F5", "G5", "-", "F5", "E5",
            "D5", "C5", "E5", "D5", "A4", "-", "-", "R",
            # Section B (F major bright adventure -> back to D minor)
            "F5", "-", "E5", "D5", "C5", "-", "A4", "C5",
            "D5", "E5", "F5", "G5", "A5", "-", "G5", "R",
            "F5", "E5", "D5", "C5", "Bb4", "A4", "G4", "A4",
            "E5", "-", "C#5", "E5", "D5", "-", "-", "R",
        ],
        "chB": [
            "F4", "A4", "-", "C5", "D5", "-", "C5", "A4",
            "G4", "E4", "-", "E4", "F4", "E4", "D4", "R",
            "F4", "A4", "C5", "D5", "E5", "-", "D5", "C5",
            "Bb4", "A4", "G4", "F4", "E4", "G4", "E4", "R",
            "C5", "A4", "C5", "Bb4", "A4", "F4", "C4", "A4",
            "Bb4", "C5", "D5", "E5", "F5", "C5", "E5", "R",
            "D5", "C5", "Bb4", "A4", "G4", "F4", "E4", "F4",
            "G4", "A4", "A4", "G4", "F4", "A4", "D5", "R",
        ],
        "chC": [
            "D3", "A2", "D3", "A2", "Bb2", "F2", "Bb2", "F2",
            "C3", "G2", "C3", "G2", "D3", "A2", "D3", "A2",
            "D3", "A2", "F2", "D3", "G2", "D3", "C3", "G2",
            "Bb2", "F2", "A2", "E2", "A2", "E2", "A2", "R",
            "F2", "C3", "F2", "C3", "F2", "C3", "A2", "F2",
            "Bb2", "F2", "G2", "D3", "C3", "G2", "C3", "E3",
            "D3", "A2", "Bb2", "F2", "G2", "D3", "A2", "E2",
            "A2", "E2", "A2", "C#3", "D3", "A2", "D3", "R",
        ],
    },
    # 4: Dark Dungeon & Charlock (Ominous C-minor chromatic descent, tempo=13)
    {
        "name": "Bgm4_Dungeon",
        "tempo": 13,
        "vol": (10, 7, 9),
        "chA": [
            "C4", "Eb4", "G4", "F#4", "F4", "-", "Eb4", "R",
            "D4", "F4", "Ab4", "G4", "F#4", "-", "G4", "R",
            "C5", "B4", "Bb4", "A4", "Ab4", "G4", "F#4", "G4",
            "Eb4", "D4", "C4", "B3", "C4", "-", "-", "R",
        ],
        "chB": [
            "G3", "C4", "Eb4", "D4", "D4", "-", "C4", "R",
            "B3", "D4", "F4", "Eb4", "D4", "-", "D4", "R",
            "Eb4", "D4", "Db4", "C4", "B3", "Bb3", "A3", "B3",
            "C4", "Ab3", "G3", "F3", "Eb3", "G3", "C4", "R",
        ],
        "chC": [
            "C2", "G2", "C2", "G2", "Ab2", "Eb2", "G2", "D2",
            "G2", "D2", "F2", "C2", "D2", "A2", "G2", "B2",
            "C2", "C3", "Bb2", "A2", "Ab2", "G2", "F#2", "G2",
            "Ab2", "F2", "G2", "G2", "C2", "G2", "C2", "R",
        ],
    },
    # 5: Normal Battle (Fast driving A-minor combat, tempo=7)
    {
        "name": "Bgm5_Battle",
        "tempo": 7,
        "vol": (12, 9, 10),
        "chA": [
            "E5", "E5", "F5", "E5", "D5", "C5", "B4", "A4",
            "C5", "D5", "E5", "-", "G5", "F5", "E5", "R",
            "A5", "G5", "F5", "E5", "D5", "E5", "F5", "D5",
            "E5", "D5", "C5", "B4", "A4", "-", "E5", "R",
        ],
        "chB": [
            "C5", "C5", "D5", "C5", "B4", "A4", "G#4", "E4",
            "A4", "B4", "C5", "-", "E5", "D5", "C5", "R",
            "F5", "E5", "D5", "C5", "B4", "C5", "D5", "B4",
            "C5", "B4", "A4", "G#4", "E4", "A4", "C5", "R",
        ],
        "chC": [
            "A2", "A3", "A2", "A3", "G2", "G3", "F2", "E2",
            "A2", "E3", "A2", "E3", "C3", "G2", "C3", "G2",
            "D3", "A2", "D3", "A2", "G2", "D3", "G2", "D3",
            "E2", "B2", "E3", "G#2", "A2", "E2", "A2", "E2",
        ],
    },
    # 6: Boss / Dragonlord Battle (Intense E-minor clash, tempo=6)
    {
        "name": "Bgm6_Boss",
        "tempo": 6,
        "vol": (12, 9, 11),
        "chA": [
            "E5", "G5", "F#5", "E5", "B5", "-", "Bb5", "A5",
            "G5", "F#5", "E5", "D#5", "E5", "B4", "E5", "R",
            "C6", "B5", "A5", "G5", "F#5", "G5", "A5", "F#5",
            "G5", "F#5", "E5", "D#5", "E5", "-", "B5", "R",
        ],
        "chB": [
            "B4", "E5", "D#5", "B4", "G5", "-", "F#5", "E5",
            "E5", "D#5", "B4", "A4", "B4", "G4", "B4", "R",
            "A5", "G5", "F#5", "E5", "D#5", "E5", "F#5", "D#5",
            "E5", "D#5", "B4", "A4", "G4", "B4", "E5", "R",
        ],
        "chC": [
            "E2", "E3", "E2", "E3", "E2", "E3", "D2", "D3",
            "C2", "C3", "B2", "F#2", "E2", "B2", "E2", "B2",
            "A2", "E3", "A2", "E3", "B2", "F#3", "B2", "F#3",
            "C3", "B2", "A2", "B2", "E2", "B2", "E2", "E3",
        ],
    },
    # 7: Ending Theme (Triumphant 64-step C-major finale, tempo=12)
    {
        "name": "Bgm7_Ending",
        "tempo": 12,
        "vol": (11, 8, 9),
        "chA": [
            "G4", "C5", "-", "D5", "E5", "-", "F5", "G5",
            "A5", "-", "G5", "F5", "E5", "-", "-", "R",
            "F5", "-", "E5", "D5", "C5", "-", "B4", "A4",
            "G4", "A4", "B4", "C5", "D5", "-", "-", "R",
            "G4", "C5", "-", "E5", "G5", "-", "A5", "B5",
            "C6", "-", "B5", "A5", "G5", "-", "E5", "R",
            "F5", "G5", "A5", "F5", "E5", "G5", "D5", "B4",
            "C5", "-", "-", "-", "C6", "-", "-", "R",
        ],
        "chB": [
            "E4", "G4", "-", "B4", "C5", "-", "D5", "E5",
            "F5", "-", "E5", "D5", "C5", "G4", "C5", "R",
            "D5", "A4", "C5", "B4", "A4", "E4", "G4", "F4",
            "E4", "F4", "G4", "A4", "B4", "G4", "B4", "R",
            "E4", "G4", "-", "C5", "E5", "-", "F5", "G5",
            "E5", "G5", "F5", "E5", "E5", "C5", "G4", "R",
            "D5", "E5", "F5", "D5", "C5", "E5", "B4", "G4",
            "E4", "G4", "C5", "E5", "G5", "E5", "C5", "R",
        ],
        "chC": [
            "C3", "G2", "C3", "G2", "C3", "G2", "E3", "C3",
            "F3", "C3", "G3", "G2", "C3", "G2", "C3", "E3",
            "D3", "A2", "G2", "B2", "A2", "E3", "F2", "C3",
            "C3", "E3", "G2", "A2", "G2", "D3", "G2", "B2",
            "C3", "G2", "C3", "G2", "E3", "C3", "F3", "D3",
            "C3", "G2", "F3", "C3", "C3", "G2", "C3", "E3",
            "F3", "C3", "D3", "A2", "G2", "C3", "G2", "B2",
            "C3", "G2", "E3", "G2", "C3", "G2", "C3", "R",
        ],
    },
]


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    total_bytes = 0
    with open(OUT_PATH, "w") as f:
        f.write("; Auto-generated by tools/gen_dq1_bgm.py (Bank 15)\n")
        f.write("; 8 Original DQ1-Inspired PSG 3ch Compositions (Lead + Harmony + Bass)\n")
        f.write("; Song Header (8 bytes): db TEMPO, LEN_MASK, VOL_A, VOL_B, VOL_C, 0 : dw PTR_A (followed by PTR_B, PTR_C)\n\n")
        f.write("BgmSongTable:\n")
        for s in SONGS:
            f.write(f"    dw {s['name']}_Hdr\n")
        f.write("\n")
        total_bytes += len(SONGS) * 2

        for s in SONGS:
            n = len(s["chA"])
            assert len(s["chB"]) == n and len(s["chC"]) == n
            assert n in (32, 64), "Length must be power of 2 (32 or 64)"
            mask = n - 1
            va, vb, vc = s["vol"]
            f.write(f"{s['name']}_Hdr:\n")
            f.write(f"    db {s['tempo']}, {mask}, {va}, {vb}, {vc}\n")
            f.write(f"    dw {s['name']}_A, {s['name']}_B, {s['name']}_C\n")
            total_bytes += 11
            for ch_key, suffix in [("chA", "A"), ("chB", "B"), ("chC", "C")]:
                periods = [note_to_period(nt) for nt in s[ch_key]]
                f.write(f"{s['name']}_{suffix}:\n")
                for i in range(0, len(periods), 8):
                    chunk = ", ".join(f"0x{p:04X}" for p in periods[i : i + 8])
                    f.write(f"    dw {chunk}\n")
                total_bytes += len(periods) * 2
            f.write("\n")
    print(f"Generated {OUT_PATH} ({len(SONGS)} 3ch songs, {total_bytes} bytes)")


if __name__ == "__main__":
    main()
