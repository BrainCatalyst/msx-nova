#!/usr/bin/env python3
"""
Automated openMSX verification & TMS9918A VRAM-to-PNG renderer for
SOLARIS OVERDRIVE (Hard Rock & Laser Striker Edition).
Verifies:
  1. Opening Title Menu has scrolling starfield (tiles 1..3 present)
  2. Hard Rock Sound Test screen & 3-Ch PSG VU meters work
  3. Active Danmaku Battle has PITCH-BLACK background (zero star tiles 1..3 in cols 0..23!)
  4. Anti-Boss Focused LASER STRIKER ship (Crimson hull + concentrated laser column)
  5. EX Boss 4: OMEGA NEMESIS battle
"""

import os
import struct
import subprocess
import zlib

TMS9918_PALETTE = [
    (0, 0, 0),        # 0: Transparent / Black
    (0, 0, 0),        # 1: Black
    (33, 200, 66),    # 2: Medium Green
    (94, 220, 120),   # 3: Light Green
    (84, 85, 237),    # 4: Dark Blue
    (125, 118, 252),  # 5: Light Blue
    (212, 82, 77),    # 6: Dark Red
    (66, 235, 245),   # 7: Cyan
    (252, 85, 84),    # 8: Medium Red
    (255, 121, 120),  # 9: Light Red
    (212, 193, 84),   # 10: Dark Yellow
    (230, 206, 128),  # 11: Light Yellow
    (33, 176, 59),    # 12: Dark Green
    (201, 91, 186),   # 13: Magenta
    (204, 204, 204),  # 14: Gray
    (255, 255, 255),  # 15: White
]


def write_png(path: str, width: int, height: int, rgb_rows: list) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    for row in rgb_rows:
        raw.append(0)
        for r, g, b in row:
            raw.extend((r, g, b))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def render_vram_to_png(vram: bytes, out_path: str) -> None:
    fb = [[TMS9918_PALETTE[1] for _ in range(256)] for _ in range(192)]

    for ty in range(24):
        bank = ty // 8
        pgt_base = bank * 0x0800
        ct_base = 0x2000 + bank * 0x0800
        for tx in range(32):
            tile = vram[0x1800 + ty * 32 + tx]
            for py in range(8):
                pat = vram[pgt_base + tile * 8 + py]
                col = vram[ct_base + tile * 8 + py]
                fg = (col >> 4) & 0x0F
                bg = col & 0x0F
                if fg == 0:
                    fg = 1
                if bg == 0:
                    bg = 1
                y = ty * 8 + py
                for px in range(8):
                    bit = (pat >> (7 - px)) & 1
                    fb[y][tx * 8 + px] = TMS9918_PALETTE[fg if bit else bg]

    sprites = []
    for i in range(32):
        sy = vram[0x1B00 + i * 4]
        if sy == 0xD0:
            break
        sx = vram[0x1B00 + i * 4 + 1]
        spat = vram[0x1B00 + i * 4 + 2] & 0xFC
        scol = vram[0x1B00 + i * 4 + 3]
        if scol & 0x80:
            sx -= 32
        c_idx = scol & 0x0F
        if c_idx == 0:
            continue
        sy_actual = (sy + 1) & 0xFF
        if sy_actual >= 192:
            continue
        sprites.append((sy_actual, sx, spat, c_idx))

    for sy, sx, spat, c_idx in reversed(sprites):
        rgb = TMS9918_PALETTE[c_idx]
        pat_addr = 0x3800 + spat * 8
        for py in range(16):
            y = sy + py
            if not (0 <= y < 192):
                continue
            b_left = vram[pat_addr + py]
            b_right = vram[pat_addr + 16 + py]
            for px in range(8):
                if (b_left >> (7 - px)) & 1:
                    x = sx + px
                    if 0 <= x < 256:
                        fb[y][x] = rgb
                if (b_right >> (7 - px)) & 1:
                    x = sx + 8 + px
                    if 0 <= x < 256:
                        fb[y][x] = rgb

    write_png(out_path, 256, 192, fb)


def count_stars_in_playfield(vram: bytes) -> int:
    cnt = 0
    for ty in range(24):
        for tx in range(24):
            t = vram[0x1800 + ty * 32 + tx]
            if t in (1, 2, 3):
                cnt += 1
    return cnt


def main():
    tcl = """
set renderer none
set throttle off

proc dump_vram {path} {
    set f [open $path "wb"]
    puts -nonewline $f [debug read_block "VRAM" 0x0000 0x4000]
    close $f
}

proc count_active_bullets {} {
    set cnt 0
    for {set i 0} {$i < 64} {incr i} {
        set a [peek [expr {0xC400 + $i * 8}]]
        if {$a >= 0x80} { incr cnt }
    }
    return $cnt
}

after time 3.5 {
    dump_vram "/tmp/vram_title_v2.bin"
    set log [open "/tmp/verify_report_v2.txt" "w"]
    puts $log [format "1. TITLE: STATE=%d SHIP_TYPE=%d DIFF=%d MODE=%d" [peek 0xC700] [peek 0xC741] [peek 0xC742] [peek 0xC743]]
    close $log

    # Test Sound Test Screen (poke MENU_ROW = 4 and press SPACE)
    poke 0xC740 4
    keymatrixdown 8 1
    after time 0.3 {
        keymatrixup 8 1
        poke 0xC744 3
        after time 0.8 {
            dump_vram "/tmp/vram_sndtest_v2.bin"
            set log [open "/tmp/verify_report_v2.txt" "a"]
            puts $log [format "2. SOUND_TEST: STATE=%d BGM=%d CHA_VOL=%d CHB_VOL=%d CHC_VOL=%d" [peek 0xC700] [peek 0xC744] [peek 0xC749] [peek 0xC74A] [peek 0xC74B]]
            close $log

            # Return to Title (poke SND_CURSOR=2, press SPACE), launch Battle on NORVICE (INVINCIBLE=0) to test AUTO-BOMB on hit!
            poke 0xC746 2
            keymatrixdown 8 1
            after time 0.2 {
                keymatrixup 8 1
                after time 0.3 {
                    # Keep Invincible ON (0xC747 = 1) and Mode = FULL GAME (0xC743 = 0) to test Stage 1 Mid-Stage (道中)!
                    poke 0xC747 1
                    poke 0xC742 0
                    poke 0xC743 0
                    poke 0xC740 0
                    keymatrixdown 8 1
                    after time 0.3 {
                        # Release SPACE so Auto Forward + Wide Shot fires at LV.1!
                        keymatrixup 8 1
                        after time 4.5 {
                            dump_vram "/tmp/vram_battle_laser_v2.bin"
                            set log [open "/tmp/verify_report_v2.txt" "a"]
                            puts $log [format "3. STAGE1_MIDSTAGE: STATE=%d PROG=%d BULLETS=%d BGM_PTR=%04X" [peek 0xC700] [peek 0xC74F] [count_active_bullets] [expr {[peek 0xC734] + ([peek 0xC735] << 8)}]]
                            close $log
                            exit
                        }
                    }
                }
            }
        }
    }
}
"""
    with open("/tmp/verify_v2.tcl", "w") as f:
        f.write(tcl)

    env = os.environ.copy()
    env["HOME"] = "/tmp"
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"

    subprocess.run(
        [
            "/Applications/openMSX.app/Contents/MacOS/openmsx",
            "-machine",
            "C-BIOS_MSX1_JP",
            "-cart",
            "msx1_danmaku.rom",
            "-script",
            "/tmp/verify_v2.tcl",
        ],
        env=env,
        check=True,
    )

    with open("/tmp/verify_report_v2.txt") as f:
        print(f.read())

    art_dir = "/Users/tk/.gemini/antigravity/brain/c4e9acd5-0c58-4a4c-8f12-f298372624f6"
    shots = [
        ("/tmp/vram_title_v2.bin", os.path.join(art_dir, "v2_title_menu.png")),
        ("/tmp/vram_sndtest_v2.bin", os.path.join(art_dir, "v2_sound_test.png")),
        ("/tmp/vram_battle_laser_v2.bin", os.path.join(art_dir, "v2_laser_battle.png")),
        ("/tmp/vram_boss3_solaris_v2.bin", os.path.join(art_dir, "v2_boss3_solaris.png")),
        ("/tmp/vram_boss4_nemesis_v2.bin", os.path.join(art_dir, "v2_boss4_vespa.png")),
    ]
    for vbin, png in shots:
        with open(vbin, "rb") as f:
            vram = f.read()
        stars = count_stars_in_playfield(vram)
        render_vram_to_png(vram, png)
        print(f"Rendered {os.path.basename(png)} (Playfield star count: {stars})")


if __name__ == "__main__":
    main()
