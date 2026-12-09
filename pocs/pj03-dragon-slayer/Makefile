# PJ03 - Dragon Slayer (PC-88 LEVEL 2.0 -> MSX 4-Edition Unified Port) Makefile
# Strictly versioned builds: NEVER overwrites previous build/vXX/ releases!
# Usage: make VER=v01  (or make VER=v02, etc.)

VER ?= v01
OUTDIR = build/$(VER)
ASM = ./tools/sjasmplus
PAD = python3 -c "import sys; p=sys.argv[1]; d=open(p,'rb').read(); open(p,'wb').write(d + b'\xff'*(262144-len(d))) if len(d)<262144 else None"

SHARED = src/ram_defs.asm src/boot_loop.asm src/sound_input.asm src/core_game.asm src/strings.asm src/maze_banks.asm

ROM_SC2 = $(OUTDIR)/ds_sc2_$(VER).rom
ROM_SC4 = $(OUTDIR)/ds_sc4_$(VER).rom
ROM_SC5 = $(OUTDIR)/ds_sc5_$(VER).rom
ROM_SC7 = $(OUTDIR)/ds_sc7_$(VER).rom

.PHONY: all assets sc2 sc4 sc5 sc7

all: $(ROM_SC2) $(ROM_SC4) $(ROM_SC5) $(ROM_SC7)

sc2: $(ROM_SC2)
sc4: $(ROM_SC4)
sc5: $(ROM_SC5)
sc7: $(ROM_SC7)

assets: DS20.d88 tools/extract_ds20.py
	python3 tools/extract_ds20.py

$(OUTDIR):
	mkdir -p $(OUTDIR)

$(ROM_SC2): $(OUTDIR) src/main_sc2.asm src/vdp_sc2.asm $(SHARED)
	$(ASM) -DOUT_ROM='"$(ROM_SC2)"' --lst=$(OUTDIR)/ds_sc2_$(VER).lst src/main_sc2.asm
	$(PAD) $(ROM_SC2)

$(ROM_SC4): $(OUTDIR) src/main_sc4.asm src/vdp_sc4.asm $(SHARED)
	$(ASM) -DOUT_ROM='"$(ROM_SC4)"' --lst=$(OUTDIR)/ds_sc4_$(VER).lst src/main_sc4.asm
	$(PAD) $(ROM_SC4)

$(ROM_SC5): $(OUTDIR) src/main_sc5.asm src/vdp_sc5.asm $(SHARED)
	$(ASM) -DOUT_ROM='"$(ROM_SC5)"' --lst=$(OUTDIR)/ds_sc5_$(VER).lst src/main_sc5.asm
	$(PAD) $(ROM_SC5)

$(ROM_SC7): $(OUTDIR) src/main_sc7.asm src/vdp_sc7.asm $(SHARED)
	$(ASM) -DOUT_ROM='"$(ROM_SC7)"' --lst=$(OUTDIR)/ds_sc7_$(VER).lst src/main_sc7.asm
	$(PAD) $(ROM_SC7)
