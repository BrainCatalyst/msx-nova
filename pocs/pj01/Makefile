SJASM = ./tools/sjasmplus
PYTHON = python3
TARGET = build/shard_of_the_eclipse.rom

SRCS = src/main.asm src/vdp.asm src/ui.asm src/map.asm src/sound.asm src/battle.asm
ASSETS = assets/palette.inc assets/font6x8.bin assets/icons8x8.bin assets/tiles12x12.bin \
         assets/hero_pat.bin assets/hero_col.bin assets/maps_ch1.bin assets/maps_ch2.bin assets/maps_ch3.bin \
         assets/bg_plains.bin assets/bg_dungeon.bin assets/bg_cavern.bin assets/bg_tower.bin assets/bg_citadel.bin \
         assets/mon_slime.bin assets/mon_wolf.bin assets/mon_skel.bin assets/mon_lurker.bin \
         assets/mon_warden.bin assets/mon_bat.bin assets/mon_wisp.bin assets/mon_golem.bin \
         assets/mon_dknight.bin assets/mon_wyrm.bin assets/mon_witch.bin assets/mon_cryptlord.bin \
         assets/mon_fiend.bin assets/mon_wyvern.bin assets/mon_malakor.bin

.PHONY: all clean assets

all: $(TARGET)

assets:
	$(PYTHON) tools/gen_assets.py
	$(PYTHON) tools/gen_battle_assets.py
	$(PYTHON) tools/gen_maps.py

$(TARGET): $(SRCS) $(ASSETS)
	@mkdir -p build
	$(SJASM) --lst=build/listing.lst src/main.asm
	$(PYTHON) -c "p='$(TARGET)'; d=open(p,'rb').read(); open(p,'wb').write(d + b'\\xff'*(262144-len(d))) if len(d)<262144 else None"

clean:
	rm -rf build/*
