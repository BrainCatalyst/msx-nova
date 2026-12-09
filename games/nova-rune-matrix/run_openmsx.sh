#!/bin/zsh
# Launch NOVA: RUNE MATRIX (MSX1 SCREEN 1 Edition) in openMSX
cd "$(dirname "$0")"
/Applications/openMSX.app/Contents/MacOS/openmsx -machine C-BIOS_MSX1_JP -cart nova_rune_matrix.rom
