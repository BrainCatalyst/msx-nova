SJASM = ./tools/sjasmplus
PYTHON = python3
TARGET = build/dq1_msx2_proto.rom

SRCS = src/dq1_main.asm src/vdp.asm src/dq1_ui.asm src/dq1_map.asm \
       src/dq1_menu.asm src/dq1_battle.asm src/dq1_password.asm src/sound.asm
ASSETS = assets/dq1_palette.inc assets/dq1_font8x8.bin assets/dq1_strings.inc \
         assets/dq1_font10x10.bin assets/dq1_font10_map.inc \
         assets/dq1_tiles10x10.bin assets/dq1_hero_pat.bin assets/dq1_hero_col.bin \
         assets/dq1_alefgard120.bin assets/dq1_maps_p1.bin assets/dq1_maps_p2.bin \
         assets/dq1_mon_luts.inc assets/dq1_bg_field.bin assets/dq1_bg_cave.bin \
         assets/dq1_mon_slime.bin assets/dq1_mon_drakee.bin assets/dq1_mon_ghost.bin \
         assets/dq1_mon_wizard.bin assets/dq1_mon_scorpion.bin assets/dq1_mon_meda.bin \
         assets/dq1_mon_droll.bin assets/dq1_mon_skel.bin assets/dq1_mon_wolf.bin \
         assets/dq1_mon_golem.bin assets/dq1_mon_chimera.bin assets/dq1_mon_knight.bin \
         assets/dq1_mon_dragon.bin assets/dq1_mon_boss.bin assets/dq1_mon_truedl.bin \
         assets/dq1_bgm_data.inc \
         assets/dq1_battle_strings.inc assets/dq1_shop_strings.inc \
         assets/dq1_pw_strings.inc assets/dq1_pw_tables.inc

.PHONY: all clean assets test

all: $(TARGET)

assets:
	$(PYTHON) tools/gen_dq1_assets.py
	$(PYTHON) tools/gen_dq1_font10.py
	$(PYTHON) tools/gen_dq1_maps.py
	$(PYTHON) tools/gen_dq1_battle_assets.py
	$(PYTHON) tools/gen_dq1_p2_strings.py
	$(PYTHON) tools/gen_dq1_bgm.py

test:
	$(PYTHON) tools/test_dq1_password.py
	$(PYTHON) tools/dq1_asset_pipeline.py --self-test --out-dir assets

$(TARGET): $(SRCS) $(ASSETS)
	@mkdir -p build
	$(SJASM) --lst=build/dq1_listing.lst src/dq1_main.asm
	$(PYTHON) -c "p='$(TARGET)'; d=open(p,'rb').read(); open(p,'wb').write(d + b'\xff'*(262144-len(d))) if len(d)<262144 else None"

clean:
	rm -rf build/*
