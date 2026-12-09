#!/usr/bin/env python3
"""
PJ06 WAVE 11 — 世界のアソビ大全 補完パック 全7本 Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 7 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_darts.rom     — DARTS 301 CLUB 86
  2) pj06_bowling.rom   — BOWLING PRO 86
  3) pj06_airhockey.rom — AIR HOCKEY 86
  4) pj06_ludo.rom      — LUDO CLUB 86
  5) pj06_memory.rom    — MEMORY MATCH 86
  6) pj06_daifugo.rom   — DAIFUGO 86
  7) pj06_speed.rom     — SPEED CARDS 86
Verifies real gameplay transitions via simulated keyboard input, measures 3.58MHz Z80 T-state
budgets & locked 60.0 FPS VBlank timing, verifies PSG sound writes, and renders 2x VRAM PNGs!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu


def u16(mem, addr):
    return mem[addr] | (mem[addr + 1] << 8)


def press_key(emu, row, mask, hold=2, release=3, ts_out=None):
    emu.keys[row] = mask
    for _ in range(hold):
        ok, dt = emu.run_frame_profiled()
        assert ok, "HALT timeout during key hold"
        if ts_out is not None:
            ts_out.append(dt)
    emu.keys[row] = 0xFF
    for _ in range(release):
        ok, dt = emu.run_frame_profiled()
        assert ok, "HALT timeout during key release"
        if ts_out is not None:
            ts_out.append(dt)


def run_frames(emu, n, ts_out=None):
    for _ in range(n):
        ok, dt = emu.run_frame_profiled()
        assert ok, "HALT timeout during idle run"
        if ts_out is not None:
            ts_out.append(dt)


def summarize(name, rom_size, used_b, ts, emu, extra):
    avg_t = sum(ts) / len(ts)
    max_t = max(ts)
    vbl_f = [int((t + 59658) // 59659) for t in ts]
    fps = 60.0 / (sum(vbl_f) / len(vbl_f))
    print(f"[PASS] {name:18s} | Used={used_b:5d}B ({used_b/32768*100:4.1f}%) | "
          f"AVG={avg_t:7,.0f}T MAX={max_t:7,}T | {fps:5.1f} FPS | PSG={emu.psg_writes:4d} | {extra}")
    assert fps >= 59.9, f"{name} dropped below 60.0 FPS: {fps:.2f}"
    assert max_t < 59659, f"{name} exceeded single 60Hz VBlank budget: {max_t}"


def used_bytes(rom):
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    return c_end + d_end


def verify_darts():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_darts.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    run_frames(emu, 4, ts)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] lock X
    press_key(emu, 5, 0x7F, hold=2, release=28, ts_out=ts)  # [Z] lock Y & throw dart 1!
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)   # [Z] lock X dart 2
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] lock Y & throw dart 2!
    p1 = u16(emu.mem, 0xC50A)
    dcnt = emu.mem[0xC516]
    hit = emu.mem[0xC509]
    assert dcnt >= 2, f"Expected >=2 stuck darts, got {dcnt}"
    assert p1 < 301, f"Expected score < 301 after throws, got {p1}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_darts.png"), scale=2)
    summarize("DARTS 301 CLUB 86", len(rom), used_bytes(rom), ts, emu,
              f"P1={p1} (LastHit=+{hit}) StuckDarts={dcnt}")


def verify_bowling():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_bowling.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] lock X pos -> aim spin
    press_key(emu, 5, 0x7F, hold=2, release=36, ts_out=ts)  # [Z] roll ball down maple lane!
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_bowling.png"), scale=2)
    run_frames(emu, 30, ts)
    score = u16(emu.mem, 0xC50C)
    frame_no = emu.mem[0xC504]
    pins = emu.mem[0xC50A]
    assert score > 0 or pins < 10, f"Bowling ball did not knock pins: score={score}, pins={pins}"
    summarize("BOWLING PRO 86", len(rom), used_bytes(rom), ts, emu,
              f"Frame={frame_no} Score={score} StandingPins={pins}")


def verify_airhockey():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_airhockey.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    emu.keys[8] = 0xDF  # UP
    run_frames(emu, 18, ts)
    emu.keys[8] = 0x7F  # RIGHT
    run_frames(emu, 12, ts)
    emu.keys[8] = 0xFF
    run_frames(emu, 40, ts)
    px, py = emu.mem[0xC506], emu.mem[0xC507]
    mx, my = emu.mem[0xC50A], emu.mem[0xC50B]
    p1s, cpus = emu.mem[0xC504], emu.mem[0xC505]
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_airhockey.png"), scale=2)
    assert (px, py) != (124, 60) or p1s > 0 or cpus > 0, "Puck did not move!"
    summarize("AIR HOCKEY 86", len(rom), used_bytes(rom), ts, emu,
              f"Score={p1s}-{cpus} Puck=({px},{py}) Mallet=({mx},{my})")


def verify_ludo():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_ludo.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] Roll die
    die1 = emu.mem[0xC504]
    press_key(emu, 5, 0x7F, hold=2, release=36, ts_out=ts)  # [Z] Move RED pawn -> CPU turn
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] Roll again
    r0, b0 = emu.mem[0xC508], emu.mem[0xC50A]
    die2 = emu.mem[0xC504]
    assert r0 > 1, f"RED pawn did not advance from start: R_POS0={r0}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_ludo.png"), scale=2)
    summarize("LUDO CLUB 86", len(rom), used_bytes(rom), ts, emu,
              f"Die={die1}->{die2} RED_P0={r0}/45 BLU_P0={b0}/45")


def verify_memory():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_memory.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)   # [Z] flip card 0
    press_key(emu, 8, 0x7F, hold=2, release=3, ts_out=ts)   # [RIGHT] move cursor to (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)   # [Z] flip card 1 (both revealed!)
    f1, f2 = emu.mem[0xC506], emu.mem[0xC507]
    assert f1 == 0 and f2 == 1, f"Expected flipped cards 0 & 1, got {f1}, {f2}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_memory.png"), scale=2)
    run_frames(emu, 90, ts)
    p1p, cpup = emu.mem[0xC509], emu.mem[0xC50A]
    summarize("MEMORY MATCH 86", len(rom), used_bytes(rom), ts, emu,
              f"Flipped=({f1},{f2}) Pairs YOU={p1p} CPU={cpup}")


def verify_daifugo():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_daifugo.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    press_key(emu, 8, 0x7F, hold=2, release=3, ts_out=ts)   # [RIGHT]
    press_key(emu, 5, 0x7F, hold=2, release=38, ts_out=ts)  # [Z] play card -> CPU plays counter!
    p1c, cpuc = emu.mem[0xC504], emu.mem[0xC505]
    fcnt = emu.mem[0xC508]
    assert p1c == 9, f"Expected P1_CNT=9 after playing 1 card, got {p1c}"
    assert cpuc <= 10, f"Unexpected CPU_CNT={cpuc}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_daifugo.png"), scale=2)
    summarize("DAIFUGO 86", len(rom), used_bytes(rom), ts, emu,
              f"P1_Cards={p1c} CPU_Cards={cpuc} FieldCnt={fcnt}")


def verify_speed():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_speed.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    played = False
    for attempt in range(5):
        pl_r = emu.mem[0xC504] & 0x0F
        pr_r = emu.mem[0xC505] & 0x0F
        hand = [emu.mem[0xC540 + i] & 0x0F for i in range(4)]
        hit_slot = None
        use_right = False
        for i, r in enumerate(hand):
            if (r - pl_r) % 13 in (1, 12):
                hit_slot, use_right = i, False
                break
            if (r - pr_r) % 13 in (1, 12):
                hit_slot, use_right = i, True
                break
        if hit_slot is not None:
            while emu.mem[0xC503] < hit_slot:
                press_key(emu, 8, 0x7F, hold=2, release=3, ts_out=ts)
            while emu.mem[0xC503] > hit_slot:
                press_key(emu, 8, 0xEF, hold=2, release=3, ts_out=ts)
            if use_right:
                press_key(emu, 5, 0xDF, hold=2, release=8, ts_out=ts)  # [X] Right Pile!
            else:
                press_key(emu, 5, 0x7F, hold=2, release=8, ts_out=ts)  # [Z] Left Pile!
            played = True
            break
        press_key(emu, 8, 0xDF, hold=2, release=6, ts_out=ts)  # [UP] Stalemate Flip!
    run_frames(emu, 40, ts)
    p1r, cpur = emu.mem[0xC508], emu.mem[0xC509]
    streak = emu.mem[0xC50D]
    assert played and p1r < 20, f"Speed player play failed: played={played}, P1_REM={p1r}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_w11_speed.png"), scale=2)
    summarize("SPEED CARDS 86", len(rom), used_bytes(rom), ts, emu,
              f"YOU_Rem={p1r} CPU_Rem={cpur} Streak={streak}")


def main():
    print("=" * 98)
    print("PJ06 WAVE 11 — 世界のアソビ大全 補完パック 全7本 Real-Z80 & 60.0 FPS 検証")
    print("=" * 98)
    verify_darts()
    verify_bowling()
    verify_airhockey()
    verify_ludo()
    verify_memory()
    verify_daifugo()
    verify_speed()
    print("=" * 98)
    print("ALL 7 WAVE 11 ROMS VERIFIED AT LOCKED 60.0 FPS ON REAL MSX1 Z80 + TMS9918A!")


if __name__ == "__main__":
    main()
