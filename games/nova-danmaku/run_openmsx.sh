#!/bin/zsh
# Launch SOLARIS OVERDRIVE (msx1_danmaku.rom) in openMSX
cd "$(dirname "$0")"
/Applications/openMSX.app/Contents/MacOS/openmsx -machine C-BIOS_MSX1_JP -cart msx1_danmaku.rom
